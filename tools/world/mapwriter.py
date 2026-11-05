"""Writes a Metin2 outdoor map from code: client area files, server files and a preview.

The formats follow the loaders in this repository:
  client  PRTerrainLib/Terrain.cpp (height 131x131 WORD, tile 258x258 BYTE, attr magic 2634 + 256x256,
          water magic 5426 + 128x128 + long levels), GameLib/AreaTerrain.cpp (shadowmap 256x256 WORD)
  server  game/sectree_manager.cpp LoadAttribute (int32 sectrees w/h, then per sectree uint32 size
          + LZO1X stream of 128x128 DWORD cells of 50 units)
Coordinates are map-local units (0..size), y grows south like the server; the client's
areadata stores -y. Heights are kept in world units and written as raw = z * 2 (HeightScale 0.5).
"""
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "m2dev-client/assets"
AREA = 25600
HCELL, TCELL, ACELL, WCELL = 200, 100, 100, 200
BLOCK, WATER, BANPK = 1, 2, 4
SECTREE, SCELL = 6400, 50


def properties():
    """property name -> (crc, type) for every property file (.prb building, .prt tree, .pre effect...)."""
    out = {}
    for path in (ASSETS / "Property").rglob("*.pr?"):
        lines = path.read_text(encoding="latin-1").splitlines()
        if len(lines) < 2 or not lines[1].strip().isdigit():
            continue
        name = next((l.split('"')[1] for l in lines if l.startswith("propertyname")), path.stem)
        kind = next((l.split('"')[1] for l in lines if l.startswith("propertytype")), "")
        out[name] = (int(lines[1]), kind)
    return out


def lzo1x_literal(data):
    """A valid LZO1X stream holding data as one literal run, then the end marker.

    First instruction 0 = long literal run: length = 18 + 255 * zeros + last byte (lzo1x_d.ch).
    """
    rest = len(data) - 18
    assert rest >= 1, "long literal form needs at least 19 bytes"
    zeros = (rest - 1) // 255
    return bytes([0]) + bytes(zeros) + bytes([rest - 255 * zeros]) + bytes(data) + b"\x11\x00\x00"


def write_dds(path, rgb):
    """Uncompressed 32 bit A8R8G8B8 DDS without mipmaps."""
    h, w, _ = rgb.shape
    bgra = np.dstack([rgb[:, :, 2], rgb[:, :, 1], rgb[:, :, 0], np.full((h, w), 255, np.uint8)]).astype(np.uint8)
    header = struct.pack("<4sIIIIIII44x", b"DDS ", 124, 0x1 | 0x2 | 0x4 | 0x1000 | 0x8, h, w, w * 4, 0, 0)
    pixel = struct.pack("<IIIIIIII", 32, 0x41, 0, 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    caps = struct.pack("<IIII4x", 0x1000, 0, 0, 0)
    path.write_bytes(header + pixel + caps + bgra.tobytes())


class OutdoorMap:
    def __init__(self, name, areas_x, areas_y, base, textureset, environment, ground=15000.0):
        self.name, self.ax, self.ay, self.base = name, areas_x, areas_y, base
        self.textureset, self.environment = textureset, environment
        self.w, self.h = areas_x * AREA, areas_y * AREA
        # Height nodes every 200 units with one extra node before and two after each side.
        self.z = np.full((areas_y * 128 + 3, areas_x * 128 + 3), ground, np.float64)
        self.tile = np.full((areas_y * 256 + 2, areas_x * 256 + 2), 5, np.uint8)
        self.attr = np.zeros((areas_y * 256, areas_x * 256), np.uint8)
        self.water = np.full((areas_y * 128, areas_x * 128), 255, np.uint8)
        self.water_levels = []
        self.objects = []          # (name, x, y, rot, bias)
        self.npcs = []             # (vnum, x, y, dir)
        self.town = (self.w // 2, self.h // 2)
        self.props = properties()

    # ---------------------------------------------------------------- sampling grids
    def node_xy(self):
        ys, xs = np.mgrid[0:self.z.shape[0], 0:self.z.shape[1]]
        return (xs - 1) * HCELL, (ys - 1) * HCELL

    def tile_xy(self):
        ys, xs = np.mgrid[0:self.tile.shape[0], 0:self.tile.shape[1]]
        return (xs - 1) * TCELL + TCELL / 2, (ys - 1) * TCELL + TCELL / 2

    def attr_xy(self):
        ys, xs = np.mgrid[0:self.attr.shape[0], 0:self.attr.shape[1]]
        return xs * ACELL + ACELL / 2, ys * ACELL + ACELL / 2

    def water_xy(self):
        ys, xs = np.mgrid[0:self.water.shape[0], 0:self.water.shape[1]]
        return xs * WCELL + WCELL / 2, ys * WCELL + WCELL / 2

    def height_at(self, x, y):
        fx, fy = x / HCELL + 1, y / HCELL + 1
        x0, y0 = int(math.floor(fx)), int(math.floor(fy))
        x0 = max(0, min(self.z.shape[1] - 2, x0))
        y0 = max(0, min(self.z.shape[0] - 2, y0))
        tx, ty = min(1.0, max(0.0, fx - x0)), min(1.0, max(0.0, fy - y0))
        z = self.z
        return (z[y0, x0] * (1 - tx) * (1 - ty) + z[y0, x0 + 1] * tx * (1 - ty) +
                z[y0 + 1, x0] * (1 - tx) * ty + z[y0 + 1, x0 + 1] * tx * ty)

    # ---------------------------------------------------------------- placement
    def place(self, name, x, y, rot=0.0, bias=0.0, footprint=None, block=True):
        if name not in self.props:
            raise KeyError("no property " + name)
        self.objects.append((name, float(x), float(y), float(rot), float(bias)))
        if block and footprint:
            a = math.radians(rot)
            ca, sa = math.cos(a), math.sin(a)
            gx, gy = x / ACELL, y / ACELL
            for lx, ly in footprint:
                for sx in (-0.25, 0.25):
                    for sy in (-0.25, 0.25):
                        mx = gx + (lx + sx) * ca - (ly + sy) * sa
                        my = gy + (lx + sx) * sa + (ly + sy) * ca
                        cx, cy = int(math.floor(mx)), int(math.floor(my))
                        if 0 <= cx < self.attr.shape[1] and 0 <= cy < self.attr.shape[0]:
                            self.attr[cy, cx] |= BLOCK

    def npc(self, vnum, x, y, direction=1):
        self.npcs.append((vnum, int(x), int(y), direction))

    # ---------------------------------------------------------------- output
    def write_client(self, root):
        base = Path(root) / self.name
        base.mkdir(parents=True, exist_ok=True)
        (base / "setting.txt").write_text(
            "ScriptType\tMapSetting\n\nCellScale\t200\nHeightScale\t0.500000\n\nViewRadius\t128\n\n"
            "MapSize\t%d\t%d\nBasePosition\t%d\t%d\nTextureSet\ttextureset\\%s\nEnvironment\t%s\n"
            % (self.ax, self.ay, self.base[0], self.base[1], self.textureset, self.environment), encoding="latin-1")
        (base / "mapproperty.txt").write_text('ScriptType MapProperty\n\nMapType "Outdoor"\n', encoding="latin-1")
        (base / "monsterareainfo.txt").write_text("", encoding="latin-1")
        colors = self.texture_colors()
        for ay in range(self.ay):
            for ax in range(self.ax):
                d = base / ("%03d%03d" % (ax, ay))
                d.mkdir(exist_ok=True)
                z = self.z[ay * 128:ay * 128 + 131, ax * 128:ax * 128 + 131]
                (d / "height.raw").write_bytes(np.clip(np.rint(z * 2), 0, 65535).astype("<u2").tobytes())
                (d / "tile.raw").write_bytes(self.tile[ay * 256:ay * 256 + 258, ax * 256:ax * 256 + 258].astype(np.uint8).tobytes())
                attr = self.attr[ay * 256:(ay + 1) * 256, ax * 256:(ax + 1) * 256]
                (d / "attr.atr").write_bytes(struct.pack("<HHH", 2634, 256, 256) + attr.astype(np.uint8).tobytes())
                water = self.water[ay * 128:(ay + 1) * 128, ax * 128:(ax + 1) * 128]
                used = sorted(set(int(v) for v in np.unique(water)) - {255})
                layers = len(self.water_levels) if used else 0
                body = struct.pack("<HHHB", 5426, 128, 128, layers) + water.astype(np.uint8).tobytes()
                body += b"".join(struct.pack("<l", int(round(level * 2))) for level in self.water_levels[:layers])
                (d / "water.wtr").write_bytes(body)
                (d / "shadowmap.raw").write_bytes(np.full((256, 256), 32767, "<u2").tobytes())
                write_dds(d / "shadowmap.dds", np.full((256, 256, 3), 255, np.uint8))
                tiles = self.tile[ay * 256 + 1:ay * 256 + 257, ax * 256 + 1:ax * 256 + 257]
                write_dds(d / "minimap.dds", colors[tiles])
                self.write_areadata(d, ax, ay)
                (d / "areaproperty.txt").write_text(
                    'ScriptType AreaProperty\n\nAreaName ""\n\nNumWater %d\n' % layers, encoding="latin-1")
                (d / "areaambiencedata.txt").write_text("AreaAmbienceDataFile\n\n\nObjectCount 0\n", encoding="latin-1")

    def write_areadata(self, d, ax, ay):
        lines = ["AreaDataFile", ""]
        n = 0
        for name, x, y, rot, bias in self.objects:
            if int(x // AREA) != ax or int(y // AREA) != ay:
                continue
            crc = self.props[name][0]
            lines += ["Start Object%03d" % n, "    %f %f %f" % (x, -y, self.height_at(x, y)), "    %d" % crc,
                      "    0.000000#0.000000#%f" % rot, "    %f" % bias, "End Object"]
            n += 1
        lines += ["", "ObjectCount %d" % n, ""]          # Area.cpp __LoadObject needs the count
        (d / "areadata.txt").write_text("\n".join(lines), encoding="latin-1")

    def texture_colors(self):
        """Average colour per texture of the set, for the minimap and the preview."""
        colors = np.full((256, 3), 128, np.uint8)
        path = next(ASSETS.rglob(self.textureset.split("\\")[-1].lower()), None) or next(
            (p for p in ASSETS.rglob("*.txt") if p.name.lower() == self.textureset.lower()), None)
        if not path:
            return colors
        names = [l.split('"')[1] for l in path.read_text(encoding="latin-1").splitlines() if l.strip().startswith('"')]
        for i, name in enumerate(names, 1):
            rel = name.lower().replace("\\", "/").replace("d:/ymir work/", "")
            hit = next((p for p in ASSETS.glob("*/ymir work/" + rel)), None)
            if hit:
                try:
                    img = Image.open(hit).convert("RGB").resize((8, 8))
                    colors[i] = np.asarray(img).reshape(-1, 3).mean(axis=0).astype(np.uint8)
                except Exception:
                    pass
        return colors

    def write_server(self, root, index):
        base = Path(root) / self.name
        base.mkdir(parents=True, exist_ok=True)
        (base / "Setting.txt").write_text(
            "ScriptType\tMapSetting\n\nCellScale\t200\nHeightScale\t0.500000\n\nViewRadius\t128\n\n"
            "MapSize\t%d\t%d\nBasePosition\t%d\t%d\nTextureSet\t%s\nEnvironment\t%s\n"
            % (self.ax, self.ay, self.base[0], self.base[1], self.textureset, self.environment), encoding="latin-1")
        tx, ty = self.town
        (base / "Town.txt").write_text(("%d %d\n" % (tx // 100, ty // 100)) * 4, encoding="latin-1")
        npc = ["//type\tcx\tcy\tsx\tsy\tz\tdir\ttime\tpercent\tcount\tvnum"]
        npc += ["m\t%d\t%d\t0\t0\t0\t%d\t1m\t100\t1\t%d" % (x // 100, y // 100, d, v) for v, x, y, d in self.npcs]
        (base / "npc.txt").write_text("\n".join(npc) + "\n", encoding="latin-1")
        for empty in ("regen.txt", "boss.txt", "stone.txt"):
            (base / empty).write_text("", encoding="latin-1")
        # server_attr: 50 unit cells, each attr cell (100 units) covers 2x2.
        fine = np.repeat(np.repeat(self.attr.astype("<u4"), 2, axis=0), 2, axis=1)
        sw, sh = self.w // SECTREE, self.h // SECTREE
        out = [struct.pack("<ii", sw, sh)]
        n = SECTREE // SCELL
        for sy in range(sh):
            for sx in range(sw):
                block = fine[sy * n:(sy + 1) * n, sx * n:(sx + 1) * n]
                comp = lzo1x_literal(block.astype("<u4").tobytes())
                out.append(struct.pack("<I", len(comp)) + comp)
        (base / "server_attr").write_bytes(b"".join(out))

    def preview(self, path, scale=4):
        """Top view: tiles, water, blocked cells, objects and NPCs (1 px = scale attr cells)."""
        colors = self.texture_colors()
        img = colors[self.tile[1:-1, 1:-1]].astype(np.float32)
        shade = (self.z[1:-2, 1:-2] - self.z.min()) / max(1.0, float(np.ptp(self.z)))
        shade = np.repeat(np.repeat(shade, 2, axis=0), 2, axis=1)[:img.shape[0], :img.shape[1]]
        img *= (0.75 + 0.35 * shade)[:, :, None]
        water = np.repeat(np.repeat(self.water != 255, 2, axis=0), 2, axis=1)
        img[water] = img[water] * 0.4 + np.array([40, 90, 160]) * 0.6
        img[(self.attr & BLOCK) > 0] = img[(self.attr & BLOCK) > 0] * 0.45 + np.array([60, 30, 30]) * 0.55
        img = np.clip(img, 0, 255).astype(np.uint8)
        pic = Image.fromarray(img).resize((img.shape[1] * scale // 2, img.shape[0] * scale // 2), Image.NEAREST)
        from PIL import ImageDraw
        draw = ImageDraw.Draw(pic)
        k = scale / 2 / ACELL
        for name, x, y, rot, bias in self.objects:
            kind = self.props[name][1]
            r = 2 if kind == "Tree" else 3
            draw.ellipse((x * k - r, y * k - r, x * k + r, y * k + r), fill=(30, 120, 40) if kind == "Tree" else (230, 200, 120))
        for vnum, x, y, d in self.npcs:
            draw.rectangle((x * k - 3, y * k - 3, x * k + 3, y * k + 3), fill=(255, 80, 80), outline=(0, 0, 0))
        tx, ty = self.town
        draw.ellipse((tx * k - 6, ty * k - 6, tx * k + 6, ty * k + 6), outline=(255, 255, 255), width=2)
        pic.save(path)
        return pic

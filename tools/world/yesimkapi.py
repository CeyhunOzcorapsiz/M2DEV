"""Yeşim Kapı, the hub city (DUNYA_02_YESIM_KAPI.md), built from code.

    python tools/world/yesimkapi.py --preview out.png      # top view only
    python tools/world/yesimkapi.py --write                # client + server map files

Layout in map units (2x2 areas, 51200 x 51200, y grows south). Everything is deterministic.
"""
import argparse
import json
import math
import re
from pathlib import Path

import numpy as np

from mapwriter import BANPK, BLOCK, WATER, OutdoorMap, ROOT

NAME = "metin2_map_yesimkapi"
INDEX = 400
BASE = (1280000, 1280000)
GROUND = 15000.0
FOOT = json.loads((Path(__file__).with_name("footprints.json")).read_text(encoding="utf-8"))

# Textures of metin2_a1.txt (1-based).
FIELD, GRASS, GRASS2, GRASS3, STONE, STONE2, STONE3, STONE4, TILE1, TILE2, SAND, TILE3 = 1, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 17

WALL = (5000, 5000, 46200, 46200)              # city wall rectangle
TERRACE = (14000, 6000, 37200, 13200)          # raised dungeon terrace (north)
RAMP = (23600, 13200, 27600, 15600)            # stairs down to the plaza
PLAZA = (19600, 15600, 31600, 29000)           # gate plaza
CANAL = (5000, 31800, 46200, 33000)            # west-east canal
BRIDGES = ((12600, 14600), (35600, 37600))     # x spans over the canal
CRAFT = (6400, 15200, 18800, 30600)
MARKET = (32400, 15200, 44800, 30600)
COMPANION = (6400, 34400, 25000, 44800)
DAWN = (26200, 34400, 44800, 44800)
SOUTH_GATE = (34000, 36000)                    # x span in the south wall (two wall pieces)
WEST_GATE = (38000, 40000)                     # y span in the west wall
TERRACE_RISE = 450.0


def inside(x, y, r):
    return (x >= r[0]) & (x < r[2]) & (y >= r[1]) & (y < r[3])


def noise(x, y, seed):
    """Smooth deterministic value noise (sum of sines), about -1..1."""
    return (np.sin(x * 0.00031 + seed) * np.cos(y * 0.00027 + seed * 1.7) +
            0.5 * np.sin(x * 0.0011 + y * 0.0009 + seed * 2.3)) / 1.5


def edge_distance(x, y, r):
    """Distance outside rectangle r (0 inside)."""
    dx = np.maximum(np.maximum(r[0] - x, x - r[2]), 0)
    dy = np.maximum(np.maximum(r[1] - y, y - r[3]), 0)
    return np.hypot(dx, dy)


def build():
    m = OutdoorMap(NAME, 2, 2, BASE, "metin2_a1.txt", "A1.msenv", GROUND)

    # ------------------------------------------------------------ height
    x, y = m.node_xy()
    z = GROUND + 12 * noise(x, y, 1)
    out = edge_distance(x, y, WALL)
    z += np.where(out > 0, np.minimum(out, 4800) / 4800 * 2600 + 260 * noise(x, y, 4) * (out > 1200), 0)
    terrace = inside(x, y, TERRACE)
    z = np.where(terrace, GROUND + TERRACE_RISE, z)
    ramp = inside(x, y, RAMP)
    z = np.where(ramp, GROUND + TERRACE_RISE * (RAMP[3] - y) / (RAMP[3] - RAMP[1]), z)
    canal = inside(x, y, (CANAL[0], CANAL[1] - 200, CANAL[2], CANAL[3] + 200))
    for b0, b1 in BRIDGES:                     # stone causeways stay at street level
        canal &= ~inside(x, y, (b0, CANAL[1] - 400, b1, CANAL[3] + 400))
    z = np.where(canal, GROUND - 260, z)
    m.z = z

    # ------------------------------------------------------------ ground textures
    x, y = m.tile_xy()
    n = noise(x, y, 7)
    t = np.where(n > 0.35, GRASS2, np.where(n < -0.4, GRASS3, GRASS)).astype(np.uint8)
    hill = noise(x, y, 9)
    t = np.where(edge_distance(x, y, WALL) > 600, np.where(hill > 0.45, STONE4, np.where(hill > 0.1, FIELD, GRASS3)), t)
    for r in (CRAFT, MARKET):
        t = np.where(inside(x, y, r) & (n > -0.1), FIELD + 1, t)
    t = np.where(inside(x, y, PLAZA), TILE3, t)
    t = np.where(inside(x, y, TERRACE) | inside(x, y, RAMP), TILE1, t)
    # Roads: plaza crosses, district streets, gates.
    roads = [(24600, 15600, 26600, 46200), (5000, 22000, 46200, 23600), (11800, 15200, 13400, 44800),
             (37800, 15200, 39400, 44800), (SOUTH_GATE[0], 33000, SOUTH_GATE[1], 51200),
             (0, WEST_GATE[0], 13400, WEST_GATE[1]), (6400, 30600, 44800, 31800), (6400, 33000, 44800, 34400)]
    for r in roads:
        t = np.where(inside(x, y, r), TILE2, t)
    t = np.where(inside(x, y, (CANAL[0], CANAL[1] - 300, CANAL[2], CANAL[3] + 300)), SAND, t)
    for b0, b1 in BRIDGES:
        t = np.where(inside(x, y, (b0, CANAL[1] - 300, b1, CANAL[3] + 300)), TILE2, t)
    m.tile = t

    # ------------------------------------------------------------ water (canal)
    m.water_levels = [GROUND - 60]
    wx, wy = m.water_xy()
    channel = inside(wx, wy, CANAL)
    for b0, b1 in BRIDGES:
        channel &= ~inside(wx, wy, (b0, CANAL[1], b1, CANAL[3]))
    m.water[channel] = 0

    # ------------------------------------------------------------ attributes
    ax, ay = m.attr_xy()
    attr = np.zeros(m.attr.shape, np.uint8)
    attr |= np.where(inside(ax, ay, WALL), BANPK, 0).astype(np.uint8)          # safe city
    outside = ~inside(ax, ay, (WALL[0] + 200, WALL[1] + 200, WALL[2] - 200, WALL[3] - 200))
    gate_s = inside(ax, ay, (SOUTH_GATE[0], WALL[3] - 400, SOUTH_GATE[1], WALL[3] + 1800))
    gate_w = inside(ax, ay, (WALL[0] - 1800, WEST_GATE[0], WALL[0] + 400, WEST_GATE[1]))
    attr |= np.where(outside & ~gate_s & ~gate_w, BLOCK, 0).astype(np.uint8)
    water = inside(ax, ay, CANAL)
    bridge = np.zeros_like(water)
    for b0, b1 in BRIDGES:
        bridge |= inside(ax, ay, (b0, CANAL[1], b1, CANAL[3]))
    attr |= np.where(water & ~bridge, BLOCK | WATER, 0).astype(np.uint8)
    # Terrace edges: only the stairs lead up.
    rim = inside(ax, ay, (TERRACE[0] - 100, TERRACE[1], TERRACE[2] + 100, TERRACE[3] + 100)) & ~inside(
        ax, ay, (TERRACE[0] + 100, TERRACE[1], TERRACE[2] - 100, TERRACE[3] - 100))
    attr |= np.where(rim & ~inside(ax, ay, (RAMP[0], TERRACE[3] - 200, RAMP[2], RAMP[3])), BLOCK, 0).astype(np.uint8)
    m.attr = attr

    # ------------------------------------------------------------ buildings
    def put(name, px, py, rot=0.0, bias=0.0):
        m.place(name, px, py, rot, bias, FOOT.get(name, {}).get("cells"))

    # City wall: 1000-unit sections (spacing measured in the c1 village), a gate piece in each opening.
    WALL_STEP = 1000
    for wx_ in range(WALL[0] + WALL_STEP // 2, WALL[2], WALL_STEP):
        put("c1-038-wall-lin2", wx_, WALL[1], 0)
        if not SOUTH_GATE[0] <= wx_ < SOUTH_GATE[1]:
            put("c1-038-wall-lin2", wx_, WALL[3], 180)
    for wy_ in range(WALL[1] + WALL_STEP // 2, WALL[3], WALL_STEP):
        put("c1-038-wall-lin2", WALL[2], wy_, 90)
        if not WEST_GATE[0] <= wy_ < WEST_GATE[1]:
            put("c1-038-wall-lin2", WALL[0], wy_, 270)
    for cx_, cy_, r in ((WALL[0], WALL[1], 0), (WALL[2], WALL[1], 90), (WALL[2], WALL[3], 180), (WALL[0], WALL[3], 270)):
        put("c1-038-wall-corner", cx_, cy_, r)
    # The gate model spans 300..2000 units on its local -x side (learned footprint), so its origin
    # sits just before the opening and the posts close the gap exactly.
    m.place("c1-038-wall-door", SOUTH_GATE[0] - 150, WALL[3], 180)
    m.place("c1-038-wall-door", WALL[0], WEST_GATE[0] - 150, 270)

    # Terrace: three dungeon gates in a row, space left for the rift and boss rooms.
    gates = ((18000, 9000), (25600, 8600), (33200, 9000))
    for gx, gy in gates:
        put("c1-034-stonedoor", gx, gy, 0)
    for lx in range(16000, 36000, 2600):
        put("c1_018-stonelight-1", lx, TERRACE[3] - 500)

    # Plaza: bell house landmark, lanterns ringed around.
    put("c1-landmark-01-bellhouse", 25600, 20200)
    for k in range(10):
        a = 2 * math.pi * k / 10
        put("c1_018-stonelight-1", 25600 + 4200 * math.cos(a), 23600 + 4200 * math.sin(a))

    # Craft quarter (west), market (east), companion garden (south-west), dawn court (south-east).
    put("c1-011-workhouse", 9200, 18200, 90)
    put("c1-032-shamanhouse", 16400, 18400, 0)
    put("c1-016-house9", 9000, 26600, 90)
    put("c1-001-house3", 16400, 26800, 0)
    put("c1-007-itemshop", 35400, 18400, 0)
    put("c1-010-bank", 42200, 18800, 270)
    put("c1-033-guesthouse-01", 35800, 27000, 0)
    put("c1-009-hotel", 43200, 27200, 270)
    put("c1-008-house5", 9400, 41800, 0)
    put("c1-004-house2", 18800, 41600, 0)
    put("c1-033-guesthouse-02", 42200, 41400, 270)
    put("c1-013-6tower", 30400, 40800, 0)
    for b0, b1 in BRIDGES:                     # lanterns mark both ends of each causeway
        for bx in (b0 + 150, b1 - 150):
            for by in (CANAL[1] - 500, CANAL[3] + 500):
                put("c1_018-stonelight-1", bx, by)

    # Trees: along the canal banks, in the companion garden and outside the walls.
    trees = [p for p, (crc, kind) in m.props.items() if kind == "Tree" and p.startswith(("Beech", "MontereyCypress"))]
    rng = np.random.default_rng(400)
    for k in range(70):
        px, py = rng.uniform(1500, 49700), rng.uniform(1500, 49700)
        if inside(px, py, (WALL[0] - 1500, WALL[1] - 1500, WALL[2] + 1500, WALL[3] + 1500)):
            continue
        m.place(trees[k % len(trees)], px, py, rng.uniform(0, 360), footprint=None)
    for k in range(18):
        px = COMPANION[0] + 800 + (COMPANION[2] - COMPANION[0] - 1600) * ((k * 37) % 18) / 17
        py = COMPANION[1] + 1200 + (k % 3) * 2600
        m.place(trees[k % len(trees)], px, py, (k * 53) % 360, footprint=[(0, 0)])

    # ------------------------------------------------------------ dressing
    # Extra houses, inner-wall trees and street lanterns go only where they fit: never on a road,
    # the plaza, the terrace, water, another footprint, outside the safe city or on an NPC spot.
    service = [(11600, 20000), (15000, 20400), (10400, 28800), (15400, 28800), (34200, 20600), (36600, 20600),
               (40200, 20600), (41200, 24200), (37000, 29200), (9600, 34000), (12600, 38800), (22800, 38800),
               (18000, 10600), (33200, 10600)]
    for k in range(8):
        service.append((28600 + (k % 4) * 2400, 37000 + (k // 4) * 2600))
    paved = np.isin(m.tile, (TILE1, TILE2, TILE3, SAND))[1:-1, 1:-1]

    def free(cells):
        for cx, cy in cells:
            if not (0 <= cx < m.attr.shape[1] and 0 <= cy < m.attr.shape[0]):
                return False
            if m.attr[cy, cx] & (BLOCK | WATER) or paved[cy, cx] or not m.attr[cy, cx] & BANPK:
                return False
            if any(abs(cx * 100 - sx) < 900 and abs(cy * 100 - sy) < 900 for sx, sy in service + [(36000, 43000)]):
                return False
        return True

    def footprint_cells(name, px, py, rot, pad=2):
        a = math.radians(rot)
        ca, sa = math.cos(a), math.sin(a)
        out = set()
        for lx, ly in FOOT.get(name, {}).get("cells", [(0, 0)]):
            for ox in range(-pad, pad + 1):
                for oy in range(-pad, pad + 1):
                    out.add((int(px / 100 + (lx + ox) * ca - (ly + oy) * sa), int(py / 100 + (lx + ox) * sa + (ly + oy) * ca)))
        return out

    def try_put(name, px, py, rot=0.0):
        if free(footprint_cells(name, px, py, rot)):
            put(name, px, py, rot)
            return True
        return False

    houses = ("c1-016-house9", "c1-001-house3", "c1-004-house2", "c1-016-house9", "c1-008-house5")
    k = 0
    for district in (CRAFT, MARKET, COMPANION, DAWN):
        for py in range(district[1] + 1200, district[3] - 600, 1700):
            for px in range(district[0] + 1200, district[2] - 600, 2100):
                if try_put(houses[k % len(houses)], px, py, (0, 90, 180, 270)[(px // 2100 + py // 1700) % 4]):
                    k += 1
    trees_in = sorted(p for p, (crc, kind) in m.props.items() if kind == "Tree" and p.startswith("Beech"))
    for i, along in enumerate(range(WALL[0] + 1200, WALL[2] - 1200, 1500)):
        for px, py in ((along, WALL[1] + 900), (along, WALL[3] - 900), (WALL[0] + 900, along), (WALL[2] - 900, along)):
            name = trees_in[i % len(trees_in)]
            if free(footprint_cells(name, px, py, 0, pad=3)):
                m.place(name, px, py, (i * 47) % 360, footprint=[(0, 0)])
    # Lanterns line the main north-south street, outside the plaza and the canal banks.
    for py in range(16800, 46000, 2600):
        for px in (24300, 26900):
            if not inside(px, py, PLAZA) and not inside(px, py, (0, CANAL[1] - 900, 51200, CANAL[3] + 900)):
                try_put("c1_018-stonelight-1", px, py)

    # ------------------------------------------------------------ NPCs (one of each service)
    npcs = [(20016, 11600, 20000, 5), (20001, 15000, 20400, 5), (20084, 10400, 28800, 3), (20018, 15400, 28800, 3),
            (9001, 34200, 20600, 5), (9002, 36600, 20600, 5), (9003, 40200, 20600, 5), (9005, 41200, 24200, 7),
            (20042, 37000, 29200, 1), (9009, 9600, 34000, 1), (20349, 12600, 38800, 3), (20015, 22800, 38800, 3)]
    for vnum, px, py, d in npcs:
        m.npc(vnum, px, py, d)
    # Dungeon guards stand before their terrace gate (left: monkey, right: demon tower; the middle
    # gate waits for the spider dungeon card). Their quests open the difficulty choice.
    m.npc(20350, 18000, 10600, 5)
    m.npc(20348, 33200, 10600, 5)
    # Skill teachers of the eight subclasses in the dawn court (first teacher of each class group).
    for k, vnum in enumerate((20300, 20301, 20302, 20303, 20304, 20305, 20306, 20307)):
        m.npc(vnum, 28600 + (k % 4) * 2400, 37000 + (k // 4) * 2600, 1)
    m.town = (36000, 43000)
    return m


def check_hub(m):
    """common/world_hub.h must name this map and its town (K32 start point)."""
    text = (ROOT / "m2dev-server-src/src/common/world_hub.h").read_text(encoding="utf-8")
    value = lambda key: int(re.search(key + r"=(\d+)", text).group(1))
    assert value("MapIndex") == INDEX and (value("BaseX"), value("BaseY")) == BASE, "world_hub.h map"
    sx, sy = re.search(r"StartX=BaseX\+(\d+),StartY=BaseY\+(\d+)", text).groups()
    assert (int(sx), int(sy)) == m.town, "world_hub.h start point differs from the map town"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    m = build()
    check_hub(m)
    if args.preview:
        m.preview(args.preview)
        print("preview", args.preview, "objects", len(m.objects), "npcs", len(m.npcs))
    if args.write:
        m.write_client(ROOT / "m2dev-client/assets/OutdoorHub")
        m.write_server(ROOT / "m2dev-server/share/locale/english/map", INDEX)
        print("wrote", NAME)


if __name__ == "__main__":
    main()

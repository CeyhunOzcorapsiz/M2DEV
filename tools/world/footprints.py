"""Building footprints learned from the shipped village maps.

    python tools/world/footprints.py            # writes tools/world/footprints.json

Every placed building in a reference map sits on cells its map marks as blocked (attr.atr bit 1).
For each instance the blocked cells around it are rotated back to the building's own frame;
a cell counts as footprint when it is blocked in most instances of that building. The result is
a list of (dx, dy) offsets in 100-unit attr cells per property name, used by build_map.py to
block the same ground under our own placements.
"""
import json
import math
import struct
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "m2dev-client/assets"
OUT = Path(__file__).with_name("footprints.json")
REFERENCE = ["OutdoorA1/metin2_map_a1", "OutdoorC1/metin2_map_c1", "OutdoorB1/metin2_map_b1"]
AREA = 25600
ATTR = 256                      # attr cells per area side (100 units each)
CELL = AREA // ATTR
BLOCK = 1
RADIUS = 20                     # cells searched around a building (2000 units)
QUORUM = 0.6


def properties():
    """CRC -> property name for every .prb file."""
    out = {}
    for path in (ASSETS / "Property").rglob("*.prb"):
        lines = path.read_text(encoding="latin-1").splitlines()
        if len(lines) < 2 or not lines[1].strip().isdigit():
            continue
        name = next((l.split('"')[1] for l in lines if l.startswith("propertyname")), path.stem)
        kind = next((l.split('"')[1] for l in lines if l.startswith("propertytype")), "")
        out[int(lines[1])] = (name, kind)
    return out


def read_attr(path):
    data = path.read_bytes()
    magic, w, h = struct.unpack_from("<HHH", data)
    assert magic == 2634 and w == ATTR and h == ATTR, path
    return data[6:6 + w * h]


def objects(path):
    """(x, y, crc, rotation z) from an areadata.txt; y is stored negated."""
    lines = [l.strip() for l in path.read_text(encoding="latin-1").splitlines()]
    out = []
    for i, line in enumerate(lines):
        if line.startswith("Start Object"):
            x, y, _ = (float(v) for v in lines[i + 1].split())
            crc = int(lines[i + 2])
            rot = float(lines[i + 3].split("#")[2])
            out.append((x, -y, crc, rot))
    return out


def connected(blocked, cx, cy):
    """Blocked cells 8-connected to the building centre (or a blocked cell within 3 of it)."""
    start = next(((cx + dx, cy + dy) for r in range(4) for dy in range(-r, r + 1) for dx in range(-r, r + 1)
                  if (cx + dx, cy + dy) in blocked), None)
    if not start:
        return set()
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                n = (x + dx, y + dy)
                if n in blocked and n not in seen and abs(n[0] - cx) <= RADIUS and abs(n[1] - cy) <= RADIUS:
                    seen.add(n)
                    todo.append(n)
    return seen


def main():
    props = properties()
    hits = defaultdict(lambda: defaultdict(int))
    count = defaultdict(int)
    for ref in REFERENCE:
        base = ASSETS / ref
        if not base.exists():
            continue
        # The whole map's blocked cells in map-local attr coordinates.
        blocked = set()
        areas = sorted(p for p in base.iterdir() if p.is_dir() and p.name.isdigit())
        for area in areas:
            ax, ay = int(area.name[:3]), int(area.name[3:])
            attr = read_attr(area / "attr.atr")
            for cy in range(ATTR):
                row = attr[cy * ATTR:(cy + 1) * ATTR]
                for cx, value in enumerate(row):
                    if value & BLOCK:
                        blocked.add((ax * ATTR + cx, ay * ATTR + cy))
        for area in areas:
            for x, y, crc, rot in objects(area / "areadata.txt"):
                name, kind = props.get(crc, (None, None))
                if kind != "Building":
                    continue
                gx, gy = x / CELL, y / CELL
                component = connected(blocked, int(gx), int(gy))
                if not component:
                    continue
                count[name] += 1
                # Sample back from the building's own frame so rotation leaves no holes.
                a = math.radians(rot)
                ca, sa = math.cos(a), math.sin(a)
                for ly in range(-RADIUS, RADIUS + 1):
                    for lx in range(-RADIUS, RADIUS + 1):
                        mx = gx + lx * ca - ly * sa
                        my = gy + lx * sa + ly * ca
                        if (int(math.floor(mx)), int(math.floor(my))) in component:
                            hits[name][(lx, ly)] += 1
    result = {}
    for name, cells in hits.items():
        n = count[name]
        keep = sorted([c for c, k in cells.items() if k >= max(1, QUORUM * n)])
        if keep:
            result[name] = {"instances": n, "cells": keep}
    OUT.write_text(json.dumps(result, indent=0, sort_keys=True), encoding="utf-8")
    print("footprints for %d buildings -> %s" % (len(result), OUT))
    for name in sorted(result)[:12]:
        print(" ", name, result[name]["instances"], len(result[name]["cells"]))


if __name__ == "__main__":
    main()

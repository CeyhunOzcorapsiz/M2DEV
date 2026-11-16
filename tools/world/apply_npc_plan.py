"""Applies the NPC plan (docs/design/NPC_CATALOG.csv, K30) to the open zones.

    python tools/world/apply_npc_plan.py             # rewrite the zone npc.txt files
    python tools/world/apply_npc_plan.py --check     # fail if a zone still spawns a planned-away NPC

Services now live once in Yeşim Kapı ("hub"), teleporters gave way to the world gates ("gate")
and "remove" NPCs leave the game. Their spawn lines in the zones are commented out with a
"// K30 <class>:" prefix, so the original line stays readable and can be restored; story and
quest NPCs ("zone") stay.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAPS = ROOT / "m2dev-server/share/locale/english/map"
ZONES = ("metin2_map_a3", "map_n_threeway")
LEAVE = ("hub", "gate", "remove")
PREFIX = "// K30 "


def plan():
    with open(ROOT / "docs/design/NPC_CATALOG.csv", encoding="utf-8") as f:
        return {int(r["vnum"]): r["suggest"] for r in csv.DictReader(f) if r["suggest"] in LEAVE}


def rewrite(path, leave):
    raw = path.read_bytes()
    nl = b"\r\n" if b"\r\n" in raw else b"\n"
    out, changed = [], []
    for line in raw.split(nl):
        text = line.decode("latin-1")
        cols = text.split()                  # files mix tabs and spaces
        if cols and cols[0] == "m":
            vnum = cols[-1]
            if vnum.isdigit() and int(vnum) in leave:
                changed.append(int(vnum))
                text = PREFIX + leave[int(vnum)] + ": " + text
        out.append(text.encode("latin-1"))
    return nl.join(out), changed


def main():
    check = "--check" in sys.argv
    leave = plan()
    stale = []
    for zone in ZONES:
        path = MAPS / zone / "npc.txt"
        data, changed = rewrite(path, leave)
        if check:
            stale += ["%s:%d" % (zone, v) for v in changed]
            continue
        path.write_bytes(data)
        print("%s: %d spawn lines planned away %s" % (zone, len(changed), sorted(set(changed))))
    if check and stale:
        sys.exit("zones still spawn planned-away NPCs: " + ", ".join(stale))
    if check:
        print("npc plan ok")


if __name__ == "__main__":
    main()

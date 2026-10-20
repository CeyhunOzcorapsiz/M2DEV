# Checks that every server map has client terrain at the same base position. The client picks terrain by
# position, so a different folder name is only noted (loading names then need an alias in mapinfodata);
# a map our content uses with no client terrain at its base is an error. Read-only.
# Run: python tools/content/check_map_atlas.py [--all]
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SERVER_MAPS = os.path.join(ROOT, "m2dev-server", "share", "locale", "english", "map")
ATLAS = os.path.join(ROOT, "m2dev-client", "assets", "root", "atlasinfo.txt")
# Maps our content sends players to; a mismatch here is an error, the rest are reported only with --all.
USED = {1, 3, 4, 5, 6, 21, 23, 24, 25, 26, 41, 43, 44, 45, 46, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73,
        104, 113, 181, 208, 216, 301, 302, 303, 304}


def base_name(name):
    return name.strip().split("/")[-1].lower()


def load_atlas():
    entries = []
    for line in open(ATLAS, encoding="latin-1"):
        parts = line.split()
        if len(parts) >= 5:
            try:
                entries.append((base_name(parts[0]), int(parts[1]), int(parts[2])))
            except ValueError:
                pass
    return entries


def main():
    show_all = "--all" in sys.argv
    atlas = load_atlas()
    index = {}
    for line in open(os.path.join(SERVER_MAPS, "index"), encoding="latin-1"):
        parts = line.split()
        if len(parts) >= 2 and parts[0].isdigit():
            index[int(parts[0])] = parts[1]
    errors = 0
    for number, name in sorted(index.items()):
        setting = os.path.join(SERVER_MAPS, name, "Setting.txt")
        if not os.path.exists(setting):
            continue
        match = re.search(r"BasePosition\s+(\d+)\s+(\d+)", open(setting, encoding="latin-1").read())
        if not match:
            continue
        base = (int(match.group(1)), int(match.group(2)))
        at_base = sorted({n for n, x, y in atlas if (x, y) == base})
        if base_name(name) in at_base:
            continue
        error = number in USED and not at_base
        if error or show_all or number in USED:
            print("%s %4d %-34s base=%s client draws=%s" % ("ERROR" if error else "note ", number, name, base,
                                                              ",".join(at_base) or "nothing"))
        errors += error
    print("%d used map(s) with no client terrain at their base" % errors)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

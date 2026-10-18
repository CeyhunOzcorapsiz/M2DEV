"""Generate m2dev-client/assets/root/mapinfodata.py from the server's real spawn data.

For every map in share/locale/english/map/index: the level range and the most common regular
monsters come from regen.txt / boss.txt / stone.txt (groups resolved through group.txt and
group_group.txt) and mob_proto.txt. Client windows (loading tips, exploration map, guide) read
this instead of hand-written level bands, so they can never claim content the server lacks.

    python tools/content/gen_map_info.py          # writes the file
    python tools/content/gen_map_info.py --check  # fails if the file is out of date
"""
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHARE = ROOT / "m2dev-server" / "share"
LOCALE = SHARE / "locale" / "english"
OUT = ROOT / "m2dev-client" / "assets" / "root" / "mapinfodata.py"

# Display names (TR, EN) for maps players can visit. Maps not listed are internal (dungeon
# instances, retired or event maps) and are skipped.
NAMES = {
    "metin2_map_a1": ("Yongan Bölgesi", "Yongan District"),
    "metin2_map_b1": ("Joan Bölgesi", "Joan District"),
    "metin2_map_c1": ("Pyungmoo Bölgesi", "Pyungmoo District"),
    "metin2_map_a3": ("Jayang Bölgesi", "Jayang District"),
    "metin2_map_b3": ("Bokjung Bölgesi", "Bokjung District"),
    "metin2_map_c3": ("Bakra Bölgesi", "Bakra District"),
    "map_n_threeway": ("Seungryong Vadisi", "Seungryong Valley"),
    "metin2_map_n_desert_01": ("Yongbi Çölü", "Yongbi Desert"),
    "map_n_snowm_01": ("Sohan Dağı", "Mount Sohan"),
    "metin2_map_n_flame_01": ("Doyyumhwan", "Doyyumhwan"),
    "metin2_map_milgyo": ("Hwang Tapınağı", "Hwang Temple"),
    "metin2_map_trent": ("Hayalet Orman", "Ghost Wood"),
    "metin2_map_trent02": ("Kızıl Orman", "Red Wood"),
    "Metin2_map_CapeDragonHead": ("Ejderha Burnu", "Cape Dragon Head"),
    "metin2_map_dawnmistwood": ("Şafak Sisi Ormanı", "Dawnmist Wood"),
    "metin2_map_BayBlackSand": ("Kara Kum Körfezi", "Bay Black Sand"),
    "metin2_map_Mt_Thunder": ("Yıldırım Dağı", "Mount Thunder"),
    "metin2_map_spiderdungeon": ("Örümcek Zindanı", "Spider Dungeon"),
    "metin2_map_spiderdungeon_02": ("Örümcek Zindanı 2", "Spider Dungeon 2"),
    "metin2_map_spiderdungeon_03": ("Örümcek Zindanı 3", "Spider Dungeon 3"),
    "metin2_map_deviltower1": ("Şeytan Kulesi", "Demon Tower"),
    "metin2_map_devilcatacomb": ("Şeytan Katakombu", "Devil's Catacomb"),
    "metin2_map_skipia_dungeon_01": ("Sürgün Mağarası 1", "Grotto of Exile 1"),
    "metin2_map_skipia_dungeon_02": ("Sürgün Mağarası 2", "Grotto of Exile 2"),
    "metin2_map_n_flame_dungeon_01": ("Alev Zindanı", "Fire Dungeon"),
    "metin2_map_n_snow_dungeon_01": ("Kar Zindanı", "Snow Dungeon"),
    "metin2_map_monkey_dungeon": ("Maymun Zindanı", "Monkey Dungeon"),
    "metin2_map_guild_01": ("Lonca Bölgesi", "Guild Area"),
    "metin2_map_guild_02": ("Lonca Bölgesi", "Guild Area"),
    "metin2_map_guild_03": ("Lonca Bölgesi", "Guild Area"),
}
STONE_RANGE = range(8000, 8100)


def read_mobs():
    header = None
    mobs = {}
    for line in (SHARE / "conf" / "mob_proto.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        cols = line.split("\t")
        if header is None:
            header = {name: i for i, name in enumerate(cols)}
            continue
        if not cols or not cols[0].isdigit():
            continue
        level = cols[header["LEVEL"]]
        mobs[int(cols[0])] = dict(rank=cols[header["RANK"]], type=cols[header["TYPE"]],
                                  level=int(level) if level.isdigit() else 0)
    names = {}
    for line in (SHARE / "conf" / "mob_names_tr.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        cols = line.split("\t")
        if len(cols) >= 2 and cols[0].isdigit():
            names[int(cols[0])] = cols[1].strip()
    return mobs, names


def read_groups(path, member_column):
    """Group vnum -> member vnums. group.txt rows end with the monster vnum (names may contain
    spaces, so the last column is used, leader included); group_group.txt rows are id, group, count."""
    groups, current = {}, None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if line.startswith("Vnum"):
            current = int(line.split()[1])
            leader = groups.get("_leader", {}).pop(0, None)
            groups[current] = [leader] if leader else []
        elif line == "}":
            current = None
        elif line.startswith("Leader"):
            pending = line.split()[-1]
            groups.setdefault("_leader", {})[0] = int(pending) if pending.isdigit() else None
        elif current is not None and line and not line.startswith(("{", "Group")):
            parts = line.split()
            try:
                groups[current].append(int(parts[-1] if member_column < 0 else parts[member_column]))
            except (ValueError, IndexError):
                pass
    groups.pop("_leader", None)
    return groups


def expand(kind, vnum, groups, group_groups, depth=0):
    if kind == "m":
        return [vnum]
    if kind == "g":
        return groups.get(vnum, [])
    if kind == "r" and depth < 2:
        members = []
        for group in group_groups.get(vnum, []):
            members += expand("g", group, groups, group_groups, depth + 1)
        return members
    return []


def map_info(folder, mobs, names, groups, group_groups):
    spawned = Counter()
    for name in ("regen.txt", "boss.txt", "stone.txt"):
        path = LOCALE / "map" / folder / name
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            cols = line.split()
            if len(cols) < 11 or cols[0] not in ("m", "g", "r") or not cols[-1].isdigit():
                continue
            count = int(cols[-2]) if cols[-2].isdigit() else 1
            for vnum in expand(cols[0], int(cols[-1]), groups, group_groups):
                spawned[vnum] += max(1, count)
    regular = Counter()
    for vnum, count in spawned.items():
        mob = mobs.get(vnum)
        if mob and mob["type"] == "MONSTER" and vnum not in STONE_RANGE and mob["rank"] in ("PAWN", "S_PAWN", "KNIGHT", "S_KNIGHT"):
            regular[vnum] += count
    if not regular:
        return None
    levels = sorted(level for vnum, count in regular.items() for level in [mobs[vnum]["level"]] * count)
    low = levels[len(levels) // 10]
    high = levels[min(len(levels) - 1, len(levels) * 9 // 10)]
    common = [names.get(v, str(v)) for v, _ in regular.most_common(4)]
    return low, high, common


def generate():
    mobs, names = read_mobs()
    groups = read_groups(LOCALE / "group.txt", -1)
    group_groups = read_groups(LOCALE / "group_group.txt", 1)
    rows = []
    for line in (LOCALE / "map" / "index").read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) != 2 or parts[1] not in NAMES:
            continue
        info = map_info(parts[1], mobs, names, groups, group_groups)
        if info is None:
            continue
        tr, en = NAMES[parts[1]]
        low, high, common = info
        rows.append((parts[1], int(parts[0]), tr, en, low, high, common))
    lines = ['# -*- coding: utf-8 -*-',
             '"""Generated by tools/content/gen_map_info.py from the server spawn data. Do not edit by hand.',
             '',
             'MAPS[folder] = (map index, name_tr, name_en, typical min level, typical max level, common monsters)',
             '"""', '', 'MAPS = {']
    for folder, index, tr, en, low, high, common in rows:
        lines.append('\t%r: (%d, %r, %r, %d, %d, (%s)),' % (folder, index, tr, en, low, high, ", ".join(repr(c) for c in common) + ("," if len(common) == 1 else "")))
    lines += ['}', '', '',
              'def Lookup(folder):',
              '\t"""(name_tr, name_en, "min-max") for a map folder, or None when the map is not a visitable one."""',
              '\trow = MAPS.get(folder)',
              '\tif not row:',
              '\t\treturn None',
              '\treturn row[1], row[2], "%d-%d" % (row[3], row[4])',
              '']
    return "\n".join(lines)


def main():
    text = generate()
    if "--check" in sys.argv:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            print("mapinfodata.py is out of date; run tools/content/gen_map_info.py")
            return 1
        print("mapinfodata.py matches the server spawn data")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())

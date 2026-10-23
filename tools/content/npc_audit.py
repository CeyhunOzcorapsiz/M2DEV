"""NPC audit (K30): every NPC spawned on an active map with its shops, quests and a suggested place.

    python tools/content/npc_audit.py            writes docs/design/NPC_CATALOG.csv and NPC_AUDIT.md
    python tools/content/npc_audit.py --check    fails if the written files are stale

K30 moves every service NPC into the central city and leaves only quest and story NPCs in the
open zones. Suggestions (applied by hand when the city and zones are built):
  hub       sells something or runs a service (shop, storage, blacksmith, stable, pets...)
  gate      teleporters: replaced by the city's dungeon/zone gate network
  zone      talks in a compiled quest: stays with its quest chain until the chain is rewritten
  remove    no shop, no compiled quest (decor, lore props, retired events)
"""
import csv
import io
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHARE = ROOT / "m2dev-server/share"
LOCALE = SHARE / "locale/english"
CSV_OUT = ROOT / "docs/design/NPC_CATALOG.csv"
MD_OUT = ROOT / "docs/design/NPC_AUDIT.md"
SERVICE = {9005: "storage", 20016: "blacksmith", 20349: "stable", 20084: "biologist", 20001: "alchemist",
           20094: "pet", 20406: "refine", 20018: "cube"}
SERVICE.update({v: "skill_teacher" for base in (20300, 20320, 20340) for v in range(base, base + 8)})
GATE = {9012}
EVENT_WORDS = ("santa", "christmas", "easter", "halloween", "olymp", "ramadan", "valentine", "mystery", "football", "tanaka")


def read(path, encoding="latin-1"):
    return path.read_text(encoding=encoding, errors="replace") if path.exists() else ""


def mobs():
    out = {}
    for line in read(SHARE / "conf/mob_proto.txt").splitlines()[1:]:
        cols = line.split("\t")
        if len(cols) > 3 and cols[0].strip().isdigit():
            out[int(cols[0])] = (cols[1].strip(), cols[3].strip())
    return out


def tr_names():
    out = {}
    for line in read(SHARE / "conf/mob_names_tr.txt", "utf-8").splitlines():
        head, _, name = line.partition("\t")
        if head.strip().isdigit():
            out[int(head)] = name.strip()
    return out


def active_maps():
    maps = []
    for line in read(LOCALE / "map/index").splitlines():
        cols = line.split()
        if len(cols) >= 2 and cols[0].isdigit():
            maps.append((int(cols[0]), cols[1]))
    return maps


def spawns(maps, proto):
    """vnum -> Counter(map name -> NPC count) for NPC-type mobs."""
    out = defaultdict(Counter)
    for _index, name in maps:
        for line in read(LOCALE / "map" / name / "npc.txt").splitlines():
            cols = line.split()
            if len(cols) >= 11 and not line.startswith("//") and cols[-1].isdigit() and cols[-2].isdigit():
                vnum = int(cols[-1])
                if proto.get(vnum, ("", ""))[1] == "NPC":
                    out[vnum][name] += max(1, int(cols[-2]))
    return out


def quest_refs():
    quest_dir = LOCALE / "quest"
    alias = {}
    for line in read(quest_dir / "questnpc.txt").splitlines():
        cols = line.split()
        if len(cols) >= 2 and cols[0].isdigit():
            alias[cols[1]] = int(cols[0])
    compiled = set(read(quest_dir / "locale_list").split())
    out = defaultdict(set)
    for path in sorted(quest_dir.glob("*.quest")):
        if path.name not in compiled and path.stem not in compiled:
            continue
        for who in re.findall(r"\b(?:when|or)\s+([A-Za-z_]\w*|\d+)\.(?:chat|click|take|button|info|letter|kill)\b", read(path)):
            vnum = int(who) if who.isdigit() else alias.get(who)
            if vnum:
                out[vnum].add(path.stem)
    return out


def shops():
    out = defaultdict(list)
    sql = read(ROOT / "m2dev-server/sql/player.sql")
    for block in re.findall(r"INSERT INTO `shop` VALUES (.*?);", sql, re.S):
        for shop, name, npc in re.findall(r"\((\d+),'([^']*)',(\d+)\)", block):
            out[int(npc)].append(name)
    return out


def suggest(vnum, name, shop, quests):
    lower = name.lower()
    if vnum in GATE:
        return "gate"
    if any(word in lower for word in EVENT_WORDS):
        return "remove"
    if shop or vnum in SERVICE:
        return "hub"
    if quests:
        return "zone"
    return "remove"


def build():
    proto, tr, maps = mobs(), tr_names(), active_maps()
    where, quests, shop = spawns(maps, proto), quest_refs(), shops()
    rows = []
    for vnum in sorted(where):
        name = proto.get(vnum, ("", ""))[0]
        decision = suggest(vnum, name, shop.get(vnum), quests.get(vnum))
        rows.append({"vnum": vnum, "name_en": name, "name_tr": tr.get(vnum, ""), "spawns": sum(where[vnum].values()),
                     "maps": len(where[vnum]), "shop": "; ".join(shop.get(vnum, [])), "service": SERVICE.get(vnum, ""),
                     "quests": "; ".join(sorted(quests.get(vnum, ()))), "suggest": decision,
                     "where": "; ".join("%s:%d" % kv for kv in sorted(where[vnum].items()))})
    return rows, maps, where


def write_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def write_md(rows, maps, where):
    counts = Counter(r["suggest"] for r in rows)
    spawn_counts = Counter()
    for r in rows:
        spawn_counts[r["suggest"]] += r["spawns"]
    lines = ["# NPC denetimi (K30)", "",
             "`python tools/content/npc_audit.py` ile üretilir; elle düzenlenmez. Satır satır liste: `NPC_CATALOG.csv`.",
             "Öneri sütunu, merkez şehir ve bölgeler kurulurken elle uygulanır.", "",
             "## Özet (%d etkin harita)" % len(maps), "", "| Öneri | NPC türü | Spawn |", "|---|---:|---:|"]
    for key in ("hub", "gate", "zone", "remove"):
        lines.append("| %s | %d | %d |" % (key, counts[key], spawn_counts[key]))
    lines += ["| **toplam** | **%d** | **%d** |" % (len(rows), sum(spawn_counts.values())), "",
              "## Şehre taşınacak hizmetler (hub)", "", "| vnum | Ad | Mağaza / hizmet | Spawn |", "|---:|---|---|---:|"]
    for r in rows:
        if r["suggest"] == "hub":
            lines.append("| %d | %s | %s | %d |" % (r["vnum"], r["name_tr"] or r["name_en"], r["shop"] or r["service"], r["spawns"]))
    lines += ["", "## Kaldırılacaklar (remove)", "", "| vnum | Ad | Spawn | Haritalar |", "|---:|---|---:|---|"]
    for r in rows:
        if r["suggest"] == "remove":
            lines.append("| %d | %s | %d | %s |" % (r["vnum"], r["name_tr"] or r["name_en"], r["spawns"], r["where"][:80]))
    starters = ("metin2_map_a1", "metin2_map_b1", "metin2_map_c1")
    lines += ["", "## Başlangıç haritaları", "", "| Harita | NPC spawn | hub | gate | zone | remove |", "|---|---:|---:|---:|---:|---:|"]
    by_vnum = {r["vnum"]: r["suggest"] for r in rows}
    for name in starters:
        c = Counter()
        for vnum, places in where.items():
            if name in places:
                c[by_vnum[vnum]] += places[name]
        lines.append("| %s | %d | %d | %d | %d | %d |" % (name, sum(c.values()), c["hub"], c["gate"], c["zone"], c["remove"]))
    return "\n".join(lines) + "\n"


def main():
    rows, maps, where = build()
    outputs = ((CSV_OUT, write_csv(rows)), (MD_OUT, write_md(rows, maps, where)))
    if "--check" in sys.argv:
        stale = [p.name for p, text in outputs if not p.exists() or p.read_text(encoding="utf-8").replace("\r\n", "\n") != text]
        if stale:
            raise SystemExit("stale: %s (run python tools/content/npc_audit.py)" % ", ".join(stale))
        print("npc audit up to date (%d npcs)" % len(rows))
        return
    for path, text in outputs:
        path.write_text(text, encoding="utf-8", newline="\n")
    counts = Counter(r["suggest"] for r in rows)
    print("%d npc kinds on %d maps: %s" % (len(rows), len(maps), ", ".join("%s %d" % kv for kv in sorted(counts.items()))))


if __name__ == "__main__":
    main()

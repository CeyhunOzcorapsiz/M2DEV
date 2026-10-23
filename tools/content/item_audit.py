"""Item catalogue audit (K31): every row of item_proto with its sources and a suggested decision.

    python tools/content/item_audit.py            writes docs/design/ITEM_CATALOG.csv and ITEM_AUDIT.md
    python tools/content/item_audit.py --check    fails if the written files are stale

Sources counted per vnum: NPC shops (player.sql shop_item), monster drops (mob_drop_item,
common_drop_item, drop_item_group, etc_drop_item), chests (special_item_group), cube recipes,
fishing, quests (numbers in .quest files that are item vnums) and refine chains (refined_vnum).
The decision column is a suggestion for the new vnum world (K31), never applied automatically:
  keep      new systems (runes, seals, starter seals) and their materials
  retire    tombstoned, event, Dragon Soul, test/placeholder rows and competitor imports
  reuse     gear and costumes whose model/icon can carry a new item in the new ranges
  review    consumables, materials and quest items to sort by hand
"""
import csv
import io
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONF = ROOT / "m2dev-server/share/conf"
LOCALE = ROOT / "m2dev-server/share/locale/english"
CSV_OUT = ROOT / "docs/design/ITEM_CATALOG.csv"
MD_OUT = ROOT / "docs/design/ITEM_AUDIT.md"

# tools/import_celestial_items.py copied these rows from a competitor's item_proto (initial commit).
CELESTIAL_RANGES = [(810, 10), (2500, 10), (3200, 10), (3230, 10), (8230, 10), (9500, 10), (9540, 10), (14220, 10),
                    (15240, 10), (15260, 10), (91000, 10), (92000, 10), (113120, 10), (114200, 10), (116200, 10),
                    (116210, 10), (117200, 10)]
CELESTIAL_SINGLE = {21973, 30179, 30180, 85069, 85089, 85090, 71020, 71030}
EVENT_WORDS = ("christmas", "xmas", "santa", "reindeer", "easter", "halloween", "pumpkin", "olymp", "football", "soccer",
               "valentine", "ramadan", "mystery", "knut", "new year", "firework", "world cup")
JUNK_WORDS = ("by tmp4", "(test)", " test", "drachen", "unused", "dummy")
GEAR_TYPES = {"ITEM_WEAPON", "ITEM_ARMOR", "ITEM_BELT", "ITEM_RING", "ITEM_COSTUME"}


def celestial(vnum):
    return vnum in CELESTIAL_SINGLE or any(start <= vnum < start + count for start, count in CELESTIAL_RANGES)


def retired_ranges():
    text = (ROOT / "m2dev-server-src/src/game/retired_content_policy.h").read_text(encoding="utf-8")
    block = text.split("Items[] = {", 1)[1].split("};", 1)[0]
    return [(int(a), int(b)) for a, b in re.findall(r"\{(\d+),\s*(\d+)\}", block)]


def read(path, encoding="latin-1"):
    return path.read_text(encoding=encoding, errors="replace") if path.exists() else ""


def proto_rows():
    rows = []
    for line in read(CONF / "item_proto.txt").splitlines():
        cols = line.split("\t")
        head = cols[0].strip().split("~")                # "110000~110099" rows cover a vnum range
        if len(cols) > 12 and len(head) <= 2 and all(part.isdigit() for part in head):
            rows.append({"vnum": int(head[0]), "last": int(head[-1]), "name": cols[1].strip(), "type": cols[2].strip(),
                         "subtype": cols[3].strip(), "refined": int(cols[11]) if cols[11].strip().isdigit() else 0})
    return rows


def names(path):
    out = {}
    for line in read(path, "utf-8").splitlines():
        head, _, name = line.partition("\t")
        if head.strip().isdigit():
            out[int(head)] = name.strip()
    return out


def client_models():
    out = {}
    for line in read(ROOT / "m2dev-client/assets/locale/locale/common/item_list.txt", "utf-8").splitlines():
        cols = line.split("\t")
        if cols and cols[0].strip().isdigit():
            out[int(cols[0])] = (cols[2].strip() if len(cols) > 2 else "", cols[3].strip() if len(cols) > 3 else "")
    return out


def sources(vnums):
    """vnum -> Counter(source -> references)."""
    refs = defaultdict(Counter)

    def add(vnum, source):
        if vnum in vnums:
            refs[vnum][source] += 1

    sql = read(ROOT / "m2dev-server/sql/player.sql")
    for block in re.findall(r"INSERT INTO `shop_item` VALUES (.*?);", sql, re.S):
        for _shop, vnum, _count in re.findall(r"\((\d+),(\d+),(\d+)\)", block):
            add(int(vnum), "shop")
    for name, source in (("mob_drop_item.txt", "drop"), ("drop_item_group.txt", "drop"), ("etc_drop_item.txt", "drop"),
                         ("special_item_group.txt", "chest"), ("fishing.txt", "fishing")):
        for line in read(LOCALE / name).splitlines():
            cols = line.strip().split()
            if len(cols) >= 2 and cols[0].isdigit() and cols[1].isdigit():
                add(int(cols[1]), source)
    for line in read(LOCALE / "common_drop_item.txt").splitlines()[1:]:
        cols = line.split("\t")
        for i in range(4, len(cols), 6):
            if cols[i].strip().isdigit():
                add(int(cols[i]), "drop")
    for kind, vnum in re.findall(r"^\s*(item|reward)\s+(\d+)", read(LOCALE / "cube.txt"), re.M):
        add(int(vnum), "cube")
    quest_dir = LOCALE / "quest"
    compiled = set(read(quest_dir / "locale_list").split())
    for path in sorted(quest_dir.glob("*.quest")):
        if path.name not in compiled and path.stem not in compiled:
            continue
        for number in set(re.findall(r"(?<![\w.])(\d{3,7})(?![\w.])", read(path))):
            add(int(number), "quest")
    return refs


def classify(row, name_tr, refs, retired):
    vnum, typ, en = row["vnum"], row["type"], (row["name"] + " " + name_tr).lower()
    if 300000 <= vnum <= 300999:
        return "rune", "keep"
    if 205000 <= vnum <= 205999 or 1205000 <= vnum <= 1205999 or vnum == 59000:
        return "seal", "keep"
    if any(a <= vnum <= b for a, b in retired):
        return "retired_policy", "retire"
    if celestial(vnum):
        return "competitor_import", "retire"
    if typ in ("ITEM_DS", "ITEM_SPECIAL_DS") or (typ == "ITEM_EXTRACT"):
        return "dragon_soul", "retire"
    if any(word in en for word in EVENT_WORDS):
        return "event", "retire"
    if typ == "ITEM_NONE" or any(word in en for word in JUNK_WORDS):
        return "placeholder", "retire"
    if typ in GEAR_TYPES:
        return "gear", "reuse"
    if typ == "ITEM_UNIQUE":
        return "mall_unique", "retire" if not refs else "review"
    if typ in ("ITEM_USE", "ITEM_MATERIAL", "ITEM_RESOURCE", "ITEM_BLEND", "ITEM_FISH"):
        return "consumable", "review"
    if typ in ("ITEM_GIFTBOX", "ITEM_TREASURE_BOX", "ITEM_TREASURE_KEY"):
        return "chest", "review"
    if typ in ("ITEM_QUEST", "ITEM_SKILLBOOK", "ITEM_SKILLFORGET"):
        return "quest_or_book", "review"
    return "other", "review"


def build():
    rows = proto_rows()
    vnums = {r["vnum"] for r in rows}
    tr, models, retired = names(CONF / "item_names_tr.txt"), client_models(), retired_ranges()
    refs = sources(vnums)
    for r in rows:                                   # a refine chain keeps its target alive
        if r["refined"] in vnums:
            refs[r["refined"]]["refine"] += 1
    out, totals, by_type = [], Counter(), Counter()
    for r in rows:
        name_tr = tr.get(r["vnum"], "")
        cls, decision = classify(r, name_tr, refs.get(r["vnum"]), retired)
        icon, model = models.get(r["vnum"], ("", ""))
        src = refs.get(r["vnum"], Counter())
        out.append({"vnum": r["vnum"] if r["last"] == r["vnum"] else "%d~%d" % (r["vnum"], r["last"]), "name_en": r["name"], "name_tr": name_tr, "type": r["type"], "subtype": r["subtype"],
                    "class": cls, "decision": decision,
                    "shop": src["shop"], "drop": src["drop"], "chest": src["chest"], "cube": src["cube"],
                    "fishing": src["fishing"], "quest": src["quest"], "refine": src["refine"],
                    "orphan": int(not sum(src.values())), "icon": icon, "model": model})
        totals[(cls, decision)] += 1
        by_type[(r["type"], decision)] += 1
    return out, totals, by_type


def write_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def write_md(rows, totals, by_type):
    decisions = Counter(r["decision"] for r in rows)
    lines = ["# Eşya denetimi (K31)", "",
             "`python tools/content/item_audit.py` ile üretilir; elle düzenlenmez. Satır satır liste: `ITEM_CATALOG.csv`.",
             "Karar sütunu öneridir; yeni vnum dünyasına geçerken uygulanır (K31).", "",
             "## Özet", "", "| Karar | Eşya |", "|---|---:|"]
    for decision in ("keep", "reuse", "review", "retire"):
        lines.append("| %s | %d |" % (decision, decisions[decision]))
    lines += ["| **toplam** | **%d** |" % len(rows), "", "## Sınıflar", "", "| Sınıf | Karar | Eşya |", "|---|---|---:|"]
    for (cls, decision), count in sorted(totals.items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append("| %s | %s | %d |" % (cls, decision, count))
    orphans = [r for r in rows if r["orphan"] and r["decision"] in ("reuse", "review")]
    lines += ["", "## Kaynaksız eşyalar", "",
              "Hiçbir mağaza, düşme, sandık, küp, balıkçılık, görev veya arıtma zincirinde geçmeyen ve emekliye ayrılmamış: **%d**." % len(orphans),
              "Bunlar oyunda elde edilemez; yeni dünyada ya bir kaynağa bağlanır ya da emekliye ayrılır.", "",
              "## Rakipten aktarılanlar", "",
              "`tools/import_celestial_items.py` ilk commit'te bir rakibin item_proto'sundan %d satır kopyalamıştı; hepsi `retire`." %
              sum(1 for r in rows if r["class"] == "competitor_import"), "",
              "## Türe göre", "", "| Tür | keep | reuse | review | retire |", "|---|---:|---:|---:|---:|"]
    types = sorted({t for t, _ in by_type})
    for t in types:
        lines.append("| %s | %d | %d | %d | %d |" % (t, by_type[(t, "keep")], by_type[(t, "reuse")], by_type[(t, "review")], by_type[(t, "retire")]))
    return "\n".join(lines) + "\n"


def main():
    rows, totals, by_type = build()
    outputs = ((CSV_OUT, write_csv(rows)), (MD_OUT, write_md(rows, totals, by_type)))
    if "--check" in sys.argv:
        stale = [p.name for p, text in outputs if not p.exists() or p.read_text(encoding="utf-8").replace("\r\n", "\n") != text]
        if stale:
            raise SystemExit("stale: %s (run python tools/content/item_audit.py)" % ", ".join(stale))
        print("item audit up to date (%d items)" % len(rows))
        return
    for path, text in outputs:
        path.write_text(text, encoding="utf-8", newline="\n")
    decisions = Counter(r["decision"] for r in rows)
    print("%d items: %s" % (len(rows), ", ".join("%s %d" % kv for kv in sorted(decisions.items()))))


if __name__ == "__main__":
    main()

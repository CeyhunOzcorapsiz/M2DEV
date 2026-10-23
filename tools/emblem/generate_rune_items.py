"""Rune items (K29) from docs/design/runes/catalog.json.

    python tools/emblem/generate_rune_items.py

Idempotent: removes every 300000-300999 row, then writes the runes in vnum order into server
item_proto/item_names (EN/TR) and client item_list/itemdesc (EN/TR). vnum = 300000 + catalogue id.
Circle runes are ITEM_EMBLEM/SEAL_RUNE, skill runes ITEM_EMBLEM/SEAL_SKILL_RUNE; v0 = catalogue id.
Sockets at runtime: 0 = awakening xp, 1 = bound (K21, set once the rune has fired).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LO, HI = 300000, 300999
SIGNAL_TR = {"spark": "Kıvılcım", "echo": "Yankı", "essence": "Öz", "shadow": "Gölge", "pulse": "Nabız"}
SIGNAL_EN = {"spark": "Spark", "echo": "Echo", "essence": "Essence", "shadow": "Shadow", "pulse": "Pulse"}
ICON_CIRCLE, ICON_SKILL = 150400, 160200   # fallbacks for runes without their own icon (prepare_rune_icons.py)
ICON_DIR = ROOT / "m2dev-client/assets/icon/icon/item"


ICON_DUST = 31077                           # fallback until the dust icon lands
DUST = dict(vnum=LO + 900, tr="Rün Tozu", en="Rune Dust",
            desc_tr="Zaten sahip olduğun bir rün düştüğünde onun yerine gelir. Rün Atölyesi'nde istediğin rünü tasarlamak "
                    "veya takılı bir rüne uyanış deneyimi vermek için harcanır.",
            desc_en="Drops instead of a rune you already own. Spent in the Rune Workshop to design the rune you want "
                    "or to give awakening xp to a worn rune.")


def icon_for(vnum, fallback):
    return vnum if (ICON_DIR / ("%d.tga" % vnum)).exists() else fallback


def rows():
    catalog = json.loads((ROOT / "docs/design/runes/catalog.json").read_text(encoding="utf-8"))
    out = []
    for rune in catalog["runes"]:
        skill = bool(rune.get("skill_rune"))
        desc_tr, desc_en = rune["desc_tr"], rune["desc_en"]
        if not skill:
            if rune["trigger"] == "signal":
                desc_tr = "Girdi: %d %s. %s" % (rune["count"], SIGNAL_TR[rune["need"]], desc_tr)
                desc_en = "Needs: %d %s. %s" % (rune["count"], SIGNAL_EN[rune["need"]], desc_en)
            desc_tr += " Uyanış (Sv5): " + rune["awaken"]["desc_tr"]
            desc_en += " Awakened (Lv5): " + rune["awaken"]["desc_en"]
        out.append(dict(vnum=LO + rune["id"], sub="SEAL_SKILL_RUNE" if skill else "SEAL_RUNE", values=[rune["id"], 0, 0, 0],
                        tr="Rün: " + rune["tr"], en="Rune: " + rune["en"],   # the description says which kind
                        icon=icon_for(LO + rune["id"], ICON_SKILL if skill else ICON_CIRCLE), desc_tr=desc_tr, desc_en=desc_en))
    # Rün Tozu: a stackable material in the same range (rune_rules.h DustVnum).
    out.append(dict(DUST, type="ITEM_MATERIAL", sub="MATERIAL_LEATHER", flag="ITEM_STACKABLE", values=[0, 0, 0, 0],
                    icon=icon_for(DUST["vnum"], ICON_DUST)))
    return out


def rewrite(path, lines_for_vnum, encoding):
    text = path.read_text(encoding=encoding)
    nl = "\r\n" if "\r\n" in text else "\n"
    kept = []
    for line in text.split(nl):
        head = line.split("\t")[0].split("~")[0].strip("﻿")
        if head.isdigit() and LO <= int(head) <= HI:
            continue
        kept.append(line)
    new = sorted(lines_for_vnum, key=lambda pair: pair[0])
    out, i = [], 0
    for line in kept:
        head = line.split("\t")[0].split("~")[0].strip("﻿")
        while i < len(new) and head.isdigit() and int(head) > new[i][0]:
            out.append(new[i][1])
            i += 1
        out.append(line)
    if i < len(new):
        tail = out.pop() if out and out[-1] == "" else None
        out.extend(line for _, line in new[i:])
        if tail is not None:
            out.append(tail)
    path.write_text(nl.join(out), encoding=encoding, newline="")


def main():
    items = rows()
    for it in items:   # item_proto mirrors names into a 24 character column
        if len(it["en"]) > 24 or len(it["tr"].encode("cp1254", "replace")) > 24:
            raise SystemExit("rune name longer than 24 characters: %s / %s" % (it["en"], it["tr"]))
    conf = ROOT / "m2dev-server/share/conf"
    template = next(l for l in (conf / "item_proto.txt").read_text(encoding="latin-1").splitlines() if l.startswith("30000\t")).split("\t")
    proto = []
    for it in items:
        cols = list(template)
        cols[0] = str(it["vnum"]); cols[1] = it["en"].encode("ascii", "replace").decode(); cols[2] = it.get("type", "ITEM_EMBLEM"); cols[3] = it["sub"]
        cols[5] = "NONE"; cols[6] = it.get("flag", "NONE"); cols[9] = "0"; cols[10] = "0"
        for k in range(4):
            cols[24 + k] = str(it["values"][k])
        proto.append((it["vnum"], "\t".join(cols)))
    rewrite(conf / "item_proto.txt", proto, "latin-1")
    rewrite(conf / "item_names.txt", [(it["vnum"], "%d\t%s" % (it["vnum"], it["en"])) for it in items], "utf-8")
    rewrite(conf / "item_names_tr.txt", [(it["vnum"], "%d\t%s" % (it["vnum"], it["tr"])) for it in items], "utf-8")
    loc = ROOT / "m2dev-client/assets/locale/locale"
    rewrite(loc / "common/item_list.txt", [(it["vnum"], "%d\tETC\ticon/item/%d.tga" % (it["vnum"], it["icon"])) for it in items], "utf-8")
    rewrite(loc / "en/itemdesc.txt", [(it["vnum"], "%d\t%s\t%s" % (it["vnum"], it["en"], it["desc_en"])) for it in items], "utf-8")
    rewrite(loc / "tr/itemdesc.txt", [(it["vnum"], "%d\t%s\t%s" % (it["vnum"], it["tr"], it["desc_tr"])) for it in items], "utf-8")
    print("generated %d rune items" % len(items))


if __name__ == "__main__":
    sys.exit(main())

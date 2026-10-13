"""Generate Kadim Mühür (ITEM_EMBLEM) item rows from the design catalogs (K20/K21).

Idempotent: removes every 205000-205999 row, then inserts the generated rows in vnum order into
server item_proto/item_names (EN/TR) and client item_list/itemdesc (EN/TR).

vnum layout:  205000 + school*10 + role  (role 0 = core, 1..5 = support)  -> 96 school seals
              205200 + oath index         (11 oaths, K9)
              205300 + companion role     (4 roles, K11)
values:       school seal: v0=school v1=role(1 core,2 support) v2=job v3=skill group
              oath:        v0=index  v1=heavy(1/0)
              companion:   v0=role index
              205500 + family             (Hüner Damgası drafts, K12/K21: tradable materials)
              205510                      (Hüner Mürekkebi: changing a mark)
              205520                      (Ustalık Yazıtı, K6: +2 effective skill levels per subclass)
Memories (K10) are an account collection, not items.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
LO, HI = 205000, 205999
SCHOOL_EN = ["Crimson Tempo", "Wind Ring", "Fault Line", "Iron Vigil", "Shadow Twin", "Toxin Alchemy",
             "Hunter's Eye", "Trapper", "Phantom Blade", "Debt Seal", "Ember Ring", "Soul Cage",
             "Dragon Breath", "Charm Web", "Storm Charge", "Life Current"]
ROLE_TR = ["Çekirdeği", "Odak", "Akış", "Ufuk", "İvme", "Siper"]
ROLE_EN = ["Core", "Focus", "Flow", "Horizon", "Momentum", "Bulwark"]
OATH_EN = {"ahenk": "Harmony", "olcu": "Measure", "yol": "Road", "sezgi": "Insight", "kardeslik": "Kinship",
           "siper_bagi": "Shield Bond", "saat": "Hour", "sabir": "Patience", "tek_nefes": "Single Breath",
           "oncu": "Vanguard", "kusursuz": "Flawless"}
COMPANION_EN = {"collector": "Collector", "explorer": "Explorer", "guardian": "Guardian", "hunter": "Hunter"}

def rows():
    v2 = json.loads((ROOT / "docs/design/emblem/catalog-v2.json").read_text(encoding="utf-8"))
    schools = [s["name_tr"] for s in v2["schools"]]
    assert len(schools) == 16
    out = []
    for school, name in enumerate(schools):
        job, group = school // 4, (school // 2) % 2 + 1
        for role in range(6):
            vnum = LO + school * 10 + role
            icon = 110000 + job * 10000 + (400 if role == 0 else 200)
            out.append(dict(vnum=vnum, sub="SEAL_SCHOOL", values=[school, 1 if role == 0 else 2, job, group],
                            tr=f"{name} {ROLE_TR[role]}" if role else f"{name} Çekirdeği",
                            en=f"{SCHOOL_EN[school]} {ROLE_EN[role]}", icon=icon,
                            desc_tr=f"{name} ekolünün {'çekirdek' if role == 0 else 'destek (' + ROLE_TR[role] + ')'} mührü. Mühür Kasası'nda Ekol yuvasına takılır.",
                            desc_en=f"{'Core' if role == 0 else ROLE_EN[role] + ' support'} seal of the {SCHOOL_EN[school]} school. Equips into an Ekol slot of the Seal Vault."))
    for index, oath in enumerate(v2["oaths"]):
        heavy = 1 if oath.get("heavy") else 0
        out.append(dict(vnum=LO + 200 + index, sub="SEAL_OATH", values=[index, heavy, 0, 0],
                        tr=f"{'Ağır ' if heavy else ''}Yemin: {oath['name_tr']}", en=f"{'Heavy ' if heavy else ''}Oath: {OATH_EN[oath['key']]}",
                        icon=150400 if heavy else 150000,
                        desc_tr=f"{'Ağır y' if heavy else 'Y'}emin mührü. Koşulu tutuldukça lütfu etkindir; en fazla bir Ağır Yemin takılabilir.",
                        desc_en=f"{'Heavy o' if heavy else 'O'}ath seal. Its boon is active while the vow is kept; at most one Heavy Oath can be worn."))
    for index, role in enumerate(v2["companion_roles"]["roles"]):
        out.append(dict(vnum=LO + 300 + index, sub="SEAL_COMPANION", values=[index, 0, 0, 0],
                        tr=f"Yoldaş Rolü: {role['name_tr']}", en=f"Companion Role: {COMPANION_EN[role['key']]}", icon=160200,
                        desc_tr="Yoldaşın aktif rol yeteneğini belirler. Stat veya EXP çarpanı vermez.",
                        desc_en="Sets the companion's active role ability. Grants no stat or EXP multiplier."))
    drafts = [("Güç", "Power", "Keskin Damga veya Kan Bedeli"), ("Ritim", "Rhythm", "Tasarruf veya Kısa Nefes"),
              ("Alan", "Area", "Çoklu Damga"), ("Odak", "Focus", "Ekol Damgası")]
    for index, (tr, en, options) in enumerate(drafts):
        out.append(dict(vnum=LO + 500 + index, type="ITEM_MATERIAL", sub="MATERIAL_LEATHER", flags="ITEM_STACKABLE", gold=20000,
                        values=[0, 0, 0, 0], tr=f"Damga Taslağı: {tr}", en=f"Mark Draft: {en}", icon=50513,
                        desc_tr=f"Hüner Ağacı'nda {tr} ailesinden bir damga basar ({options}). Basınca tükenir; satılabilir.",
                        desc_en=f"Stamps one {en} family mark in a Skill Tree. Consumed on use; tradable."))
    out.append(dict(vnum=LO + 510, type="ITEM_MATERIAL", sub="MATERIAL_LEATHER", flags="ITEM_STACKABLE", gold=50000,
                    values=[0, 0, 0, 0], tr="Hüner Mürekkebi", en="Mark Ink", icon=50512,
                    desc_tr="Basılmış bir damgayı değiştirmek için gerekir. Eski taslağın yarısı kesin olarak Mühür Tozu olarak döner.",
                    desc_en="Needed to change a stamped mark. Exactly half of the old draft returns as Seal Dust."))
    out.append(dict(vnum=LO + 520, type="ITEM_USE", sub="USE_SPECIAL", flags="ITEM_STACKABLE", gold=0,
                    values=[0, 0, 0, 0], tr="Ustalık Yazıtı", en="Mastery Inscription", icon=50512,
                    desc_tr="Kullanınca alt sınıfının bütün becerileri +2 seviye güçte vurur (etkin tavan 50). Alt sınıf başına bir kez. Kahraman zindanında düşer.",
                    desc_en="Use to give every skill of your subclass +2 effective levels (cap 50). Once per subclass. Drops in heroic dungeons."))
    return out

def rewrite(path, lines_for_vnum, encoding, template_vnum=None):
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
            out.append(new[i][1]); i += 1
        out.append(line)
    if i < len(new):  # append before a trailing empty line
        tail = out.pop() if out and out[-1] == "" else None
        out.extend(line for _, line in new[i:])
        if tail is not None: out.append(tail)
    path.write_text(nl.join(out), encoding=encoding, newline="")

def main():
    items = rows()
    conf = ROOT / "m2dev-server/share/conf"
    template = next(l for l in (conf / "item_proto.txt").read_text(encoding="latin-1").splitlines() if l.startswith("30000\t")).split("\t")
    proto = []
    for it in items:
        cols = list(template)
        cols[0] = str(it["vnum"]); cols[1] = it["en"].encode("ascii", "replace").decode(); cols[2] = it.get("type", "ITEM_EMBLEM"); cols[3] = it["sub"]
        cols[5] = "NONE"; cols[6] = it.get("flags", "NONE"); cols[9] = str(it.get("gold", 0)); cols[10] = "0"
        for k in range(4): cols[24 + k] = str(it["values"][k])
        proto.append((it["vnum"], "\t".join(cols)))
    rewrite(conf / "item_proto.txt", proto, "latin-1")
    rewrite(conf / "item_names.txt", [(it["vnum"], f"{it['vnum']}\t{it['en']}") for it in items], "utf-8")
    rewrite(conf / "item_names_tr.txt", [(it["vnum"], f"{it['vnum']}\t{it['tr']}") for it in items], "utf-8")
    loc = ROOT / "m2dev-client/assets/locale/locale"
    rewrite(loc / "common/item_list.txt", [(it["vnum"], f"{it['vnum']}\tETC\ticon/item/{it['icon']}.tga") for it in items], "utf-8")
    rewrite(loc / "en/itemdesc.txt", [(it["vnum"], f"{it['vnum']}\t{it['en']}\t{it['desc_en']}") for it in items], "utf-8")
    rewrite(loc / "tr/itemdesc.txt", [(it["vnum"], f"{it['vnum']}\t{it['tr']}\t{it['desc_tr']}") for it in items], "utf-8")
    print(f"generated {len(items)} seal items")

if __name__ == "__main__":
    sys.exit(main())

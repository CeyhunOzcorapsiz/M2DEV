#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generates Star Map (Yıldız Haritası) configuration for Server and Client:
- Server: share/locale/english/starmap.txt
- Client: m2dev-client/assets/root/starmapdata.py
"""

import os

CONSTELLATIONS = [
    {
        "id": 0,
        "name": "Kılıç",
        "title": "Kılıç Takımyıldızı (Saldırı)",
        "desc": "Fiziksel ve Büyülü saldırı gücünü, kritik ve delici vuruş potansiyelini artırır.",
        "icon": "sword",
        "primary_applies": [
            ("APPLY_ATT_GRADE_BONUS", 15, 45, "Saldırı Değeri"),
            ("APPLY_MAGIC_ATT_GRADE", 12, 35, "Büyülü Saldırı Değeri"),
            ("APPLY_CRITICAL_PCT", 1, 3, "Kritik Vuruş Şansı"),
            ("APPLY_PENETRATE_PCT", 1, 3, "Delici Vuruş Şansı"),
            ("APPLY_ATT_SPEED", 1, 3, "Saldırı Hızı"),
        ],
        "keystones": [
            {
                "id": 39,
                "name": "Kan Ayini",
                "desc": "+%12 Kritik Hasar, -%6 Max HP",
                "applies": [("APPLY_CRITICAL_PCT", 8), ("APPLY_MAX_HP_PCT", -6)]
            },
            {
                "id": 40,
                "name": "Kusursuz Bıçak",
                "desc": "+%10 Delici Vuruş, -%5 Hareket Hızı",
                "applies": [("APPLY_PENETRATE_PCT", 8), ("APPLY_MOV_SPEED", -5)]
            }
        ]
    },
    {
        "id": 1,
        "name": "Kalkan",
        "title": "Kalkan Takımyıldızı (Savunma)",
        "desc": "Maksimum yaşam puanı, fiziksel/büyü savunması ve hasar bloklama sağlar.",
        "icon": "shield",
        "primary_applies": [
            ("APPLY_MAX_HP", 250, 800, "Maksimum HP"),
            ("APPLY_DEF_GRADE_BONUS", 15, 40, "Savunma Değeri"),
            ("APPLY_MAGIC_DEF_GRADE", 10, 30, "Büyü Savunması"),
            ("APPLY_BLOCK", 1, 3, "Beden Bloklama Şansı"),
            ("APPLY_NORMAL_HIT_DEFEND_BONUS", 1, 2, "Ortalama Zarara Direnç"),
        ],
        "keystones": [
            {
                "id": 79,
                "name": "Çelik İrade",
                "desc": "+%8 Tüm Savunmalar, -%5 Saldırı Gücü",
                "applies": [("APPLY_NORMAL_HIT_DEFEND_BONUS", 6), ("APPLY_ATT_GRADE_BONUS", -50)]
            },
            {
                "id": 80,
                "name": "Dikenli Zırh",
                "desc": "+%15 Hasar Yansıtma, -%5 Büyü Savunması",
                "applies": [("APPLY_REFLECT_MELEE", 15), ("APPLY_MAGIC_DEF_GRADE", -40)]
            }
        ]
    },
    {
        "id": 2,
        "name": "Avcı",
        "title": "Avcı Takımyıldızı (PVE & Farm)",
        "desc": "Canavarlara, metin taşlarına ve zindan patronlarına karşı ek hasar kazandırır.",
        "icon": "hunter",
        "primary_applies": [
            ("APPLY_ATTBONUS_MONSTER", 2, 5, "Canavarlara Karşı Güç"),
            ("APPLY_ATTBONUS_METIN", 2, 5, "Metin Taşlarına Karşı Güç"),
            ("APPLY_ATTBONUS_BOSS", 2, 5, "Patronlara Karşı Güç"),
            ("APPLY_NORMAL_HIT_DAMAGE_BONUS", 1, 2, "Ortalama Hasar"),
            ("APPLY_SKILL_DAMAGE_BONUS", 1, 2, "Beceri Hasarı"),
        ],
        "keystones": [
            {
                "id": 119,
                "name": "Metin Yıkıcı",
                "desc": "+%15 Metin Taşı Hasarı, -%5 Canavar Hasarı",
                "applies": [("APPLY_ATTBONUS_METIN", 15), ("APPLY_ATTBONUS_MONSTER", -5)]
            },
            {
                "id": 120,
                "name": "Patron Avcısı",
                "desc": "+%15 Patron Hasarı, -%5 Metin Taşı Hasarı",
                "applies": [("APPLY_ATTBONUS_BOSS", 15), ("APPLY_ATTBONUS_METIN", -5)]
            }
        ]
    },
    {
        "id": 3,
        "name": "Talih",
        "title": "Talih Takımyıldızı (Ekonomi & Ustalık)",
        "desc": "Yang elde etme şansı, eşya düşürme oranı ve Ustalık EXP kazanımını artırır.",
        "icon": "fortune",
        "primary_applies": [
            ("APPLY_GOLD_DOUBLE_BONUS", 2, 6, "İki Kat Yang Kazanma"),
            ("APPLY_ITEM_DROP_BONUS", 1, 4, "İki Kat Eşya Düşürme"),
            ("APPLY_EXP_DOUBLE_BONUS", 2, 5, "Ekstra Ustalık EXP"),
            ("APPLY_POISON_REDUCE", 1, 3, "Zehre Karşı Koyma"),
            ("APPLY_HP_REGEN", 3, 8, "HP Yenileme"),
        ],
        "keystones": [
            {
                "id": 159,
                "name": "Hazine Avcısı",
                "desc": "+%25 Yang Düşürme, -%5 Toplam Savunma",
                "applies": [("APPLY_GOLD_DOUBLE_BONUS", 25), ("APPLY_DEF_GRADE_BONUS", -40)]
            },
            {
                "id": 160,
                "name": "Yıldız Lütfu",
                "desc": "+%15 Eşya Düşürme Şansı, -%10 Yang Miktarı",
                "applies": [("APPLY_ITEM_DROP_BONUS", 15), ("APPLY_GOLD_DOUBLE_BONUS", -15)]
            }
        ]
    }
]

def build_nodes():
    nodes = []
    # 40 nodes per constellation = 160 nodes (IDs 1 to 160)
    for c_idx, c in enumerate(CONSTELLATIONS):
        base_id = c_idx * 40
        # 38 regular nodes
        for local_id in range(1, 39):
            node_id = base_id + local_id
            tier = 2 if (local_id % 5 == 0) else 1
            cost = 3 if tier == 2 else 1
            parent_id = 0 if local_id == 1 else (base_id + (local_id - 1 if local_id % 2 == 1 else local_id - 2))
            apply_spec = c["primary_applies"][local_id % len(c["primary_applies"])]
            apply_type = apply_spec[0]
            val = apply_spec[2] if tier == 2 else apply_spec[1]
            stat_name = apply_spec[3]
            name = f"{c['name']} Düğümü {local_id}"
            desc = f"+{val} {stat_name}" if val > 0 else f"{val} {stat_name}"

            # Grid coordinates (5 cols x 8 rows per constellation panel)
            col = (local_id - 1) % 5
            row = (local_id - 1) // 5
            pos_x = 80 + col * 90
            pos_y = 60 + row * 45

            nodes.append({
                "id": node_id,
                "constellation": c_idx,
                "tier": tier,
                "cost": cost,
                "parent_id": parent_id,
                "apply_type": apply_type,
                "apply_val": val,
                "apply_type2": "0",
                "apply_val2": 0,
                "name": name,
                "desc": desc,
                "pos_x": pos_x,
                "pos_y": pos_y
            })

        # 2 Keystones (Tier 3: cost 5, exclusive)
        for ks_idx, ks in enumerate(c["keystones"]):
            node_id = ks["id"]
            app1 = ks["applies"][0]
            app2 = ks["applies"][1] if len(ks["applies"]) > 1 else ("0", 0)
            nodes.append({
                "id": node_id,
                "constellation": c_idx,
                "tier": 3,
                "cost": 5,
                "parent_id": base_id + 35,
                "apply_type": app1[0],
                "apply_val": app1[1],
                "apply_type2": app2[0],
                "apply_val2": app2[1],
                "name": ks["name"],
                "desc": ks["desc"],
                "pos_x": 170 + ks_idx * 160,
                "pos_y": 425
            })

    return nodes

def generate_server_txt(nodes, out_path):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# M2DEV Star Map (Yıldız Haritası) Node Configuration\n")
        f.write(f"TotalNodes\t{len(nodes)}\n\n")
        for n in nodes:
            f.write(f"Group Node_{n['id']}\n")
            f.write("{\n")
            f.write(f"\tId\t{n['id']}\n")
            f.write(f"\tConstellation\t{n['constellation']}\n")
            f.write(f"\tTier\t{n['tier']}\n")
            f.write(f"\tCost\t{n['cost']}\n")
            f.write(f"\tParentNode\t{n['parent_id']}\n")
            f.write(f"\tApplyType1\t{n['apply_type']}\n")
            f.write(f"\tApplyValue1\t{n['apply_val']}\n")
            f.write(f"\tApplyType2\t{n['apply_type2']}\n")
            f.write(f"\tApplyValue2\t{n['apply_val2']}\n")
            f.write(f"\tPosX\t{n['pos_x']}\n")
            f.write(f"\tPosY\t{n['pos_y']}\n")
            f.write(f'\tName\t"{n["name"]}"\n')
            f.write(f'\tDesc\t"{n["desc"]}"\n')
            f.write("}\n\n")
    print(f"[+] Wrote server starmap config: {out_path} ({len(nodes)} nodes)")

def generate_client_py(nodes, out_path):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# -*- coding: utf-8 -*-\n")
        f.write("# Auto-generated Star Map client data\n\n")
        f.write("CONSTELLATIONS = [\n")
        for c in CONSTELLATIONS:
            f.write(f"    {{\"id\": {c['id']}, \"name\": \"{c['name']}\", \"title\": \"{c['title']}\", \"desc\": \"{c['desc']}\"}},\n")
        f.write("]\n\n")
        f.write("NODES = {\n")
        for n in nodes:
            f.write(f"    {n['id']}: {{\n")
            f.write(f"        \"id\": {n['id']},\n")
            f.write(f"        \"constellation\": {n['constellation']},\n")
            f.write(f"        \"tier\": {n['tier']},\n")
            f.write(f"        \"cost\": {n['cost']},\n")
            f.write(f"        \"parent_id\": {n['parent_id']},\n")
            f.write(f"        \"apply\": \"{n['apply_type']}\",\n")
            f.write(f"        \"val\": {n['apply_val']},\n")
            f.write(f"        \"name\": \"{n['name']}\",\n")
            f.write(f"        \"desc\": \"{n['desc']}\",\n")
            f.write(f"        \"x\": {n['pos_x']},\n")
            f.write(f"        \"y\": {n['pos_y']},\n")
            f.write("    },\n")
        f.write("}\n")
    print(f"[+] Wrote client starmap module: {out_path} ({len(nodes)} nodes)")

if __name__ == '__main__':
    all_nodes = build_nodes()
    generate_server_txt(all_nodes, r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-server\share\locale\english\starmap.txt")
    generate_client_py(all_nodes, r"c:\Users\Ceyhun\Desktop\M2DEV\m2dev-client\assets\root\starmapdata.py")

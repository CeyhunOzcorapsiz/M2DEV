# -*- coding: utf-8 -*-
"""
Mob Info Data Provider
Extracts elements, weaknesses, resistances, and notable drops for Metin2 monsters.
"""
import nonplayer

ELEMENT_NAMES = {
    (1 << 11): ("Şimşek", (0.35, 0.75, 1.0, 1.0), "⚡"),
    (1 << 12): ("Ateş", (1.0, 0.35, 0.2, 1.0), "🔥"),
    (1 << 13): ("Buz", (0.4, 0.9, 1.0, 1.0), "❄️"),
    (1 << 14): ("Rüzgar", (0.3, 0.9, 0.5, 1.0), "🌪️"),
    (1 << 15): ("Toprak", (0.85, 0.65, 0.3, 1.0), "⛰️"),
    (1 << 16): ("Karanlık", (0.75, 0.3, 0.95, 1.0), "🌑"),
}

RACE_BONUS_NAMES = {
    (1 << 0): ("Hayvanlara Karşı Güçlü", "🐾 Hayvan"),
    (1 << 1): ("Ölümsüzlere Karşı Güçlü", "💀 Ölümsüz"),
    (1 << 2): ("Şeytanlara Karşı Güçlü", "😈 Şeytan"),
    (1 << 3): ("Yarı İnsanlara Karşı Güçlü", "⚔️ Yarı İnsan"),
    (1 << 4): ("Orklara Karşı Güçlü", "👹 Ork"),
    (1 << 5): ("Mistiklere Karşı Güçlü", "🔮 Mistik"),
    (1 << 6): ("Böceklere Karşı Güçlü", "🐛 Böcek"),
    (1 << 10): ("Ağaçlara Karşı Güçlü", "🌲 Ağaç"),
}

RANK_NAMES = {
    0: "1. Sınıf Canavar",
    1: "2. Sınıf Canavar",
    2: "3. Sınıf Canavar",
    3: "4. Sınıf Canavar",
    4: "Patron (Boss)",
    5: "Hükümdar (King)",
}

# Curated notable drops for common mobs, metin stones and bosses
# Format: vnum: [(item_vnum, item_name, rarity_color), ...]
CURATED_DROPS = {
    # Vahşi Uzman (591)
    591: [
        (3210, "Dolunay Kılıcı +0", 0xFF66CCFF),
        (30005, "Paslı Bıçak", 0xFFFFFFFF),
        (27002, "Kırmızı İksir(O)", 0xFFAAAAAA),
        (70038, "Cesaret Pelerini", 0xFF88FF88),
    ],
    # Vahşi Okçu (504)
    504: [
        (3210, "Dolunay Kılıcı +0", 0xFF66CCFF),
        (2140, "Geyik Boynuzu Yay +0", 0xFF66CCFF),
        (30006, "Kırık Porselen", 0xFFFFFFFF),
    ],
    # Vahşi Asker (501)
    501: [
        (3210, "Dolunay Kılıcı +0", 0xFF66CCFF),
        (30006, "Kırık Porselen", 0xFFFFFFFF),
    ],
    # Vahşi Deli (502)
    502: [
        (3210, "Dolunay Kılıcı +0", 0xFF66CCFF),
        (3110, "Kırmızı Demir Pala +0", 0xFF66CCFF),
    ],
    # Vahşi Yüzbaşı (595)
    595: [
        (3210, "Dolunay Kılıcı +0", 0xFF66CCFF),
        (3110, "Kırmızı Demir Pala +0", 0xFF66CCFF),
        (50005, "Liderin Notları", 0xFFFFCC00),
    ],
    # Mistik Arahan Savaşçısı (705)
    705: [
        (3110, "Kırmızı Demir Pala +0", 0xFF66CCFF),
        (30040, "Bilinmeyen İlaç", 0xFFFFFFFF),
    ],
    # Siyah Ork (635)
    635: [
        (30046, "Ork Dişi", 0xFFFFCC00),
        (30047, "Ork Dişi+", 0xFFFF9900),
        (71084, "Efsun Nesnesi", 0xFF66FF66),
    ],
    # Siyah Ork Devi (636)
    636: [
        (30046, "Ork Dişi", 0xFFFFCC00),
        (30047, "Ork Dişi+", 0xFFFF9900),
        (71084, "Efsun Nesnesi", 0xFF66FF66),
        (71085, "Arttırma Kağıdı", 0xFF66FF66),
    ],
    # Ork Reisi (691)
    691: [
        (50070, "Liderin Sandığı", 0xFFFF9900),
        (50513, "Ruh Taşı", 0xFFFF4444),
        (25040, "Kutsama Kağıdı", 0xFF66FF66),
        (71084, "Efsun Nesnesi", 0xFF66FF66),
    ],
    # Kraliçe Örümcek (2091)
    2091: [
        (50073, "Kraliçe Örümcek Sandığı", 0xFFFF9900),
        (50513, "Ruh Taşı", 0xFFFF4444),
        (71095, "Geçit Bileti", 0xFF66CCFF),
        (25040, "Kutsama Kağıdı", 0xFF66FF66),
    ],
    # Örümcek Barones (2092)
    2092: [
        (50186, "Barones Sandığı", 0xFFFF9900),
        (50513, "Ruh Taşı", 0xFFFF4444),
        (71084, "Efsun Nesnesi", 0xFF66FF66),
        (25041, "Büyülü Metal", 0xFFFFCC00),
    ],
    # Çöl Kaplumbağası (2191)
    2191: [
        (50076, "Çöl Sandığı", 0xFFFF9900),
        (50513, "Ruh Taşı", 0xFFFF4444),
        (25040, "Kutsama Kağıdı", 0xFF66FF66),
    ],
    # Dokuz Kuyruk (1901)
    1901: [
        (50077, "Dokuz Kuyruk Sandığı", 0xFFFF9900),
        (50513, "Ruh Taşı", 0xFFFF4444),
        (25040, "Kutsama Kağıdı", 0xFF66FF66),
        (71084, "Efsun Nesnesi", 0xFF66FF66),
    ],
    # Alev Kral (2206)
    2206: [
        (50078, "Alev Kral Sandığı", 0xFFFF9900),
        (50513, "Ruh Taşı", 0xFFFF4444),
        (25040, "Kutsama Kağıdı", 0xFF66FF66),
        (71084, "Efsun Nesnesi", 0xFF66FF66),
    ],
    # Sarı Kaplan Hayaleti (1304)
    1304: [
        (50079, "Sarı Kaplan Sandığı", 0xFFFF9900),
        (50513, "Ruh Taşı", 0xFFFF4444),
        (25040, "Kutsama Kağıdı", 0xFF66FF66),
    ],
    # Azrail (1093)
    1093: [
        (50082, "Azrail Sandığı", 0xFFFF9900),
        (50513, "Ruh Taşı", 0xFFFF4444),
        (25041, "Büyülü Metal", 0xFFFFCC00),
        (71084, "Efsun Nesnesi", 0xFF66FF66),
        (71085, "Arttırma Kağıdı", 0xFF66FF66),
    ],
    # Mavi Ejderha - Beran-Setaou (2493)
    2493: [
        (50124, "Ejderha Sandığı", 0xFFFF9900),
        (50513, "Ruh Taşı", 0xFFFF4444),
        (25041, "Büyülü Metal", 0xFFFFCC00),
        (71123, "Ejderha Pulu", 0xFF66CCFF),
        (71129, "Ejderha Pençesi", 0xFF66CCFF),
    ],
    # General (2492)
    2492: [
        (30179, "Kıvrık Anahtar", 0xFFFFCC00),
        (50513, "Ruh Taşı", 0xFFFF4444),
        (25040, "Kutsama Kağıdı", 0xFF66FF66),
    ],
    # Setaou Lideri (2414)
    2414: [
        (50513, "Ruh Taşı", 0xFFFF4444),
        (71084, "Efsun Nesnesi", 0xFF66FF66),
    ],
}

def GetMobInfo(vnum, vid=0):
    """
    Retrieves full parsed information for a monster by vnum and/or vid.
    """
    if vid > 0 and (vnum == 0 or not vnum):
        if hasattr(nonplayer, "GetVnumByVID"):
            vnum = nonplayer.GetVnumByVID(vid)
    
    if not vnum:
        return None

    mobTable = None
    if hasattr(nonplayer, "GetMobTable"):
        mobTable = nonplayer.GetMobTable(int(vnum))

    name = ""
    level = 1
    rank = 0
    max_hp = 0
    exp = 0
    gold_min = 0
    gold_max = 0
    defense = 0
    race_flag = 0
    immune_flag = 0

    if mobTable:
        name = mobTable.get("name", "")
        level = mobTable.get("level", 1)
        rank = mobTable.get("rank", 0)
        max_hp = mobTable.get("max_hp", 0)
        exp = mobTable.get("exp", 0)
        gold_min = mobTable.get("gold_min", 0)
        gold_max = mobTable.get("gold_max", 0)
        defense = mobTable.get("def", 0)
        race_flag = mobTable.get("race_flag", 0)
        immune_flag = mobTable.get("immune_flag", 0)
    else:
        name = nonplayer.GetMonsterName(int(vnum)) if hasattr(nonplayer, "GetMonsterName") else f"Canavar #{vnum}"
        if vid > 0 and hasattr(nonplayer, "GetLevelByVID"):
            level = nonplayer.GetLevelByVID(vid)
        if vid > 0 and hasattr(nonplayer, "GetGradeByVID"):
            rank = nonplayer.GetGradeByVID(vid)

    # Detect elements
    elements = []
    for mask, (elem_name, color, icon) in ELEMENT_NAMES.items():
        if race_flag & mask:
            elements.append({
                "name": elem_name,
                "color": color,
                "icon": icon,
            })

    # If no elemental flag found, mark as Physical
    if not elements:
        elements.append({
            "name": "Fiziksel / Nötr",
            "color": (0.75, 0.75, 0.75, 1.0),
            "icon": "⚔️",
        })

    # Detect weaknesses / effective bonus types
    weaknesses = []
    for mask, (bonus_desc, tag) in RACE_BONUS_NAMES.items():
        if race_flag & mask:
            weaknesses.append({
                "desc": bonus_desc,
                "tag": tag,
            })

    # Gather drops
    drops = list(CURATED_DROPS.get(int(vnum), []))
    if not drops and mobTable and mobTable.get("drop_vnum", 0) > 0:
        drop_vnum = mobTable["drop_vnum"]
        drops.append((drop_vnum, f"Sandık / Eşya #{drop_vnum}", 0xFF66CCFF))

    # Standard boss drops fallback if rank >= 4
    if not drops and rank >= 4:
        drops = [
            (50513, "Ruh Taşı", 0xFFFF4444),
            (25040, "Kutsama Kağıdı", 0xFF66FF66),
            (71084, "Efsun Nesnesi", 0xFF66FF66),
        ]

    return {
        "vnum": int(vnum),
        "name": name,
        "level": level,
        "rank": rank,
        "rank_name": RANK_NAMES.get(rank, "Normal Canavar"),
        "max_hp": max_hp,
        "defense": defense,
        "exp": exp,
        "gold_range": f"{gold_min:,} - {gold_max:,}".replace(",", ".") if gold_max > 0 else "0",
        "elements": elements,
        "weaknesses": weaknesses,
        "drops": drops,
    }

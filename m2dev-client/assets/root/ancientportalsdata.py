# -*- coding: utf-8 -*-
"""
ancientportalsdata.py — Kadim Geçitler (Ancient Portals) Veri Kataloğu (C2)
Modifikatörlü harita ağı, haftalık mutatörler, infüzyon rünleri ve kademe sistemi.
"""

PORTAL_ZONES = [
    {
        "id": 1,
        "name": "Alevli Yarık (Infernal Rift)",
        "element": "ATEŞ",
        "min_level": 75,
        "boss": "Kadim Alev Kralı",
        "desc": "Kızgın lav ırmaklarının ortasında açılan, ateş yaratıklarının istila ettiği yarık.",
        "icon": "portal_fire",
    },
    {
        "id": 2,
        "name": "Donmuş Uçurum (Glacial Chasm)",
        "element": "BUZ",
        "min_level": 80,
        "boss": "Kadim Buz Cadısı",
        "desc": "Sohan Dağı'nın derinliklerinde ebedi dondurucu fırtınalarla çevrili kadim geçit.",
        "icon": "portal_ice",
    },
    {
        "id": 3,
        "name": "Yıldırım Vadisi (Thunder Hollow)",
        "element": "ŞİMŞEK",
        "min_level": 85,
        "boss": "Beran'ın Sureti",
        "desc": "Gökyüzünden durmaksızın mavi yıldırımların indiği kutsal ejderha mekanı.",
        "icon": "portal_lightning",
    },
    {
        "id": 4,
        "name": "Zehirli Bataklık (Toxic Mire)",
        "element": "RÜZGAR",
        "min_level": 90,
        "boss": "Kadim Dev Kurbağa",
        "desc": "Yeşil asit sularının ve zehirli sarmaşıkların sardığı unutulmuş tapınak.",
        "icon": "portal_wind",
    },
    {
        "id": 5,
        "name": "Karanlık Mahzen (Crypt of Shadows)",
        "element": "KARANLIK",
        "min_level": 95,
        "boss": "Azrail'in Gölgesi",
        "desc": "Ölüler diyarının kapısı; ruhların acı çığlıklarıyla yankılanan kadim zindan.",
        "icon": "portal_dark",
    },
    {
        "id": 6,
        "name": "Kadim Taş Zirvesi (Titan Summit)",
        "element": "TOPRAK",
        "min_level": 105,
        "boss": "Kadim Kaya Lordu",
        "desc": "Depremlerle sarsılan, dev golem muhafızlarının koruduğu en yüksek kadim zirve.",
        "icon": "portal_earth",
    },
]

TIER_CONFIG = {
    1: {"name": "Kademe 1 (Normal)", "hp_mult": 1.0, "atk_mult": 1.0, "drop_bonus": "+%20", "exp_bonus": "+%20", "mutators": 0},
    2: {"name": "Kademe 2 (Zor)", "hp_mult": 1.3, "atk_mult": 1.2, "drop_bonus": "+%40", "exp_bonus": "+%40", "mutators": 0},
    3: {"name": "Kademe 3 (Zorlu)", "hp_mult": 1.7, "atk_mult": 1.4, "drop_bonus": "+%60", "exp_bonus": "+%60", "mutators": 1},
    4: {"name": "Kademe 4 (Kıdemli)", "hp_mult": 2.2, "atk_mult": 1.6, "drop_bonus": "+%80", "exp_bonus": "+%80", "mutators": 1},
    5: {"name": "Kademe 5 (Usta)", "hp_mult": 2.8, "atk_mult": 1.9, "drop_bonus": "+%110", "exp_bonus": "+%100", "mutators": 2},
    6: {"name": "Kademe 6 (Büyük Usta)", "hp_mult": 3.5, "atk_mult": 2.2, "drop_bonus": "+%140", "exp_bonus": "+%130", "mutators": 2},
    7: {"name": "Kademe 7 (Şampiyon)", "hp_mult": 4.2, "atk_mult": 2.5, "drop_bonus": "+%180", "exp_bonus": "+%160", "mutators": 2},
    8: {"name": "Kademe 8 (Destansı)", "hp_mult": 5.0, "atk_mult": 2.9, "drop_bonus": "+%220", "exp_bonus": "+%200", "mutators": 3},
    9: {"name": "Kademe 9 (Efsanevi)", "hp_mult": 6.0, "atk_mult": 3.4, "drop_bonus": "+%270", "exp_bonus": "+%250", "mutators": 3},
    10: {"name": "Kademe 10 (Mitolojik)", "hp_mult": 7.5, "atk_mult": 4.0, "drop_bonus": "+%350", "exp_bonus": "+%320", "mutators": 3},
}

ALL_MUTATORS = [
    {"id": "mut_1", "name": "Zehirli Zemin", "desc": "Her 5 saniyede bir karakterler %4 Max HP zehir hasarı alır."},
    {"id": "mut_2", "name": "Berserk Öfkesi", "desc": "Canavarların saldırı hızı ve hareket hızı %30 artar."},
    {"id": "mut_3", "name": "Dikenli Zırh", "desc": "Canavarlar aldıkları yakın dövüş hasarının %15'ini yansıtır."},
    {"id": "mut_4", "name": "Büyü Bariyeri", "desc": "Canavarlar tüm büyüsel hasarlara karşı %25 ekstra direnç kazanır."},
    {"id": "mut_5", "name": "Karanlık İnfilak", "desc": "Canavarlar öldüğünde 300 birimlik alana patlama hasarı verir."},
    {"id": "mut_6", "name": "Dirençli Boss", "desc": "Geçit bossu her %25 can kaybında 4 saniyelik dokunulmazlık kalkanı açar."},
]

INFUSION_RUNES = [
    {"id": "inf_1", "name": "Bereket Rünü", "desc": "+%50 İlave Kadim Sandık ve Parça Drobu"},
    {"id": "inf_2", "name": "Bilgelik Rünü", "desc": "+%50 İlave Sezon ve Karakter Tecrübesi"},
    {"id": "inf_3", "name": "Çift Sandık Rünü", "desc": "Zindan Sonu Bossu 2 adet Garanti Sandık Bırakır"},
    {"id": "inf_4", "name": "Zaman Sınavı Rünü", "desc": "Geçit tamamlama süresi 8 dakikaya iner, tüm ödüller x1.5 katlanır"},
]

def GetZone(zoneId):
    for z in PORTAL_ZONES:
        if z["id"] == zoneId:
            return z
    return PORTAL_ZONES[0]

def GetTier(tierNumber):
    return TIER_CONFIG.get(tierNumber, TIER_CONFIG[1])

# -*- coding: utf-8 -*-
"""
M2DEV Transmog & Gardırop Veri Kataloğu
Hesap genelinde toplanabilir, denenebilir ve sergilenebilir kozmetik koleksiyon.
Tüm eşyalar tamamen kozmetiktir; kalıcı savaş gücü avantajı sağlamaz.
"""

CAT_ALL = 0
CAT_COSTUME = 1
CAT_HAIR = 2
CAT_WEAPON = 3
CAT_MOUNT = 4
CAT_AURA = 5

CATEGORY_NAMES = {
    CAT_ALL: ("Tümü", "All"),
    CAT_COSTUME: ("Kostümler", "Costumes"),
    CAT_HAIR: ("Saç Stilleri", "Hairstyles"),
    CAT_WEAPON: ("Silah Görünümleri", "Weapon Skins"),
    CAT_MOUNT: ("Binekler", "Mounts"),
    CAT_AURA: ("Auralar & Efektler", "Auras & Effects"),
}

RARITY_COMMON = 1
RARITY_RARE = 2
RARITY_EPIC = 3
RARITY_LEGENDARY = 4
RARITY_MYTHIC = 5

RARITY_INFO = {
    RARITY_COMMON: {
        "name": ("Sıradan", "Common"),
        "color": (0.75, 0.75, 0.75, 1.0),
        "hex": "#c0c0c0",
    },
    RARITY_RARE: {
        "name": ("Nadir", "Rare"),
        "color": (0.30, 0.85, 0.39, 1.0),
        "hex": "#4caf50",
    },
    RARITY_EPIC: {
        "name": ("Destansı", "Epic"),
        "color": (0.24, 0.60, 0.95, 1.0),
        "hex": "#2196f3",
    },
    RARITY_LEGENDARY: {
        "name": ("Efsanevi", "Legendary"),
        "color": (0.75, 0.35, 0.95, 1.0),
        "hex": "#9c27b0",
    },
    RARITY_MYTHIC: {
        "name": ("Mitolojik", "Mythic"),
        "color": (1.00, 0.75, 0.15, 1.0),
        "hex": "#ffa000",
    },
}

WARDROBE_ITEMS = [
    # --- KOSTÜMLER (Costumes) ---
    {
        "id": 1001,
        "vnum": 41001,
        "name": "Çöl Savaşçısı Giysisi",
        "category": CAT_COSTUME,
        "rarity": RARITY_RARE,
        "shape_id": 1,
        "source": "Kule Zindanı (Azrail Sandığı) veya Zanaat",
        "desc": "Kızgın kumların fırtınasına meydan okuyan kadim çöl gezginlerinin hafif ipek ve çelik zırhı.",
        "icon": "icon/item/41001.tga",
    },
    {
        "id": 1002,
        "vnum": 41003,
        "name": "Samuray Zırhı (Siyah)",
        "category": CAT_COSTUME,
        "rarity": RARITY_EPIC,
        "shape_id": 2,
        "source": "Sürgün Mağarası Komutanı Drobu",
        "desc": "Uzak Doğu'nun onurlu kılıç ustalarına ait, ejderha pullarıyla güçlendirilmiş lake kaplama zırh.",
        "icon": "icon/item/41003.tga",
    },
    {
        "id": 1003,
        "vnum": 41011,
        "name": "Ayasofya Muhafız Zırhı",
        "category": CAT_COSTUME,
        "rarity": RARITY_LEGENDARY,
        "shape_id": 3,
        "source": "Ücretsiz Sezon Bileti Seviye 20 Ödülü",
        "desc": "Altın işlemeli omuzlukları ve mermer beyazı kumaşıyla başkentin baş muhafızlarına layık ihtişamlı kostüm.",
        "icon": "icon/item/41011.tga",
    },
    {
        "id": 1004,
        "vnum": 41021,
        "name": "Azrail Lordu Cübbesi",
        "category": CAT_COSTUME,
        "rarity": RARITY_LEGENDARY,
        "shape_id": 4,
        "source": "Karanlık Mabed Kat 9 Başarımı",
        "desc": "Yeraltı dünyasının hükümdarından kopan ruhani ipliklerle dokunmuş karanlık pelerin.",
        "icon": "icon/item/41021.tga",
    },
    {
        "id": 1005,
        "vnum": 41031,
        "name": "Buz Lordu Kostümü",
        "category": CAT_COSTUME,
        "rarity": RARITY_EPIC,
        "shape_id": 5,
        "source": "Nemere Kulesi Zafer Sandığı",
        "desc": "Sohan Dağı'nın ebedi ayazında donmuş kristallerle parıldayan zırh.",
        "icon": "icon/item/41031.tga",
    },
    {
        "id": 1006,
        "vnum": 41041,
        "name": "Kadim Ejder Zırhı",
        "category": CAT_COSTUME,
        "rarity": RARITY_MYTHIC,
        "shape_id": 6,
        "source": "Beran-Setaou 100x Zafer Koleksiyonu",
        "desc": "Gök Tanrısı'nın kutsamasını taşıyan, ejderha kalbi ateşiyle dövülmüş efsanevi transmog zırhı.",
        "icon": "icon/item/41041.tga",
    },
    {
        "id": 1007,
        "vnum": 41051,
        "name": "Orman Muhafızı Kamuflajı",
        "category": CAT_COSTUME,
        "rarity": RARITY_RARE,
        "shape_id": 7,
        "source": "Hayalet Orman Keşif Görevi",
        "desc": "Yeşil yapraklar ve sarmaşıklarla harmanlanmış, doğayla bütünleşen kamuflaj giysisi.",
        "icon": "icon/item/41051.tga",
    },

    # --- SAÇ STİLLERİ (Hairstyles) ---
    {
        "id": 2001,
        "vnum": 45001,
        "name": "Samuray Topuzu (Siyah)",
        "category": CAT_HAIR,
        "rarity": RARITY_RARE,
        "shape_id": 1,
        "source": "Köy Kuaförü veya Görev Sandığı",
        "desc": "Geleneksel savaşçı düğümüyle toplanmış, savaşta gözü örtmeyen pratik ve zarif saç modeli.",
        "icon": "icon/item/45001.tga",
    },
    {
        "id": 2002,
        "vnum": 45005,
        "name": "Çöl Bandanası",
        "category": CAT_HAIR,
        "rarity": RARITY_RARE,
        "shape_id": 2,
        "source": "Yongbi Çölü Zindan Tamamlama",
        "desc": "Kum fırtınalarına karşı başı koruyan, rüzgarda süzülen ipek alın bandanası.",
        "icon": "icon/item/45005.tga",
    },
    {
        "id": 2003,
        "vnum": 45011,
        "name": "Ejderha Boynuzlu Miğfer Başı",
        "category": CAT_HAIR,
        "rarity": RARITY_EPIC,
        "shape_id": 3,
        "source": "Ejderha Odası Fatihi Başarımı",
        "desc": "Kızıl ejderha boynuzlarıyla süslenmiş görkemli miğfer başlığı.",
        "icon": "icon/item/45011.tga",
    },
    {
        "id": 2004,
        "vnum": 45021,
        "name": "Asil Şövalye Başlığı",
        "category": CAT_HAIR,
        "rarity": RARITY_EPIC,
        "shape_id": 4,
        "source": "Krallık Savunma Etkinliği",
        "desc": "Mavi çelik vizörlü ve asil tüylü imparatorluk başlığı.",
        "icon": "icon/item/45021.tga",
    },
    {
        "id": 2005,
        "vnum": 45031,
        "name": "Karanlık İblis Maskesi",
        "category": CAT_HAIR,
        "rarity": RARITY_LEGENDARY,
        "shape_id": 5,
        "source": "Katakomb Zindanı Azrail Drobu",
        "desc": "Yüzü gizleyen ve gözlerinden mor alevler saçan korkutucu iblis maskesi.",
        "icon": "icon/item/45031.tga",
    },

    # --- SİLAH GÖRÜNÜMLERİ (Weapon Skins) ---
    {
        "id": 3001,
        "vnum": 40101,
        "name": "Sirius Kılıcı Fişi",
        "category": CAT_WEAPON,
        "rarity": RARITY_EPIC,
        "shape_id": 1,
        "source": "Zanaat İstasyonu (Epic Silah Dönüşümü)",
        "desc": "Gök kubbenin en parlak yıldızının mavi ışığını yansıtan kadim çift el ve tek el transmogu.",
        "icon": "icon/item/40101.tga",
    },
    {
        "id": 3002,
        "vnum": 40102,
        "name": "Yarı İnsan Kılıcı Fişi",
        "category": CAT_WEAPON,
        "rarity": RARITY_EPIC,
        "shape_id": 2,
        "source": "Kızıl Orman Boss Avı",
        "desc": "Devasa ağzı ve kan oluklarıyla savaş meydanında korku salan efsanevi çift el kılıç.",
        "icon": "icon/item/40102.tga",
    },
    {
        "id": 3003,
        "vnum": 40103,
        "name": "Kutsal Kılıç Fişi",
        "category": CAT_WEAPON,
        "rarity": RARITY_LEGENDARY,
        "shape_id": 3,
        "source": "Sura Ruh Taşı Koleksiyonu",
        "desc": "Işık tapınağının rahipleri tarafından kutsanmış, saf büyülü çelik bıçak.",
        "icon": "icon/item/40103.tga",
    },
    {
        "id": 3004,
        "vnum": 40104,
        "name": "Zehir Kılıcı Fişi",
        "category": CAT_WEAPON,
        "rarity": RARITY_LEGENDARY,
        "shape_id": 4,
        "source": "Kule 75+ Sandık Açılımı",
        "desc": "Zümrüt yeşili zehir pırıltıları saçan, Metin2 tarihinin en ikonik kılıcı.",
        "icon": "icon/item/40104.tga",
    },
    {
        "id": 3005,
        "vnum": 40105,
        "name": "Ejderha Hayaleti Yayı Fişi",
        "category": CAT_WEAPON,
        "rarity": RARITY_LEGENDARY,
        "shape_id": 5,
        "source": "Doyyumhwan Alev Kralı Drobu",
        "desc": "Her gerilişinde gökyüzünde ejderha kükremesi yankılanan mistik kompozit yay.",
        "icon": "icon/item/40105.tga",
    },
    {
        "id": 3006,
        "vnum": 40106,
        "name": "Kadim Çan Fişi",
        "category": CAT_WEAPON,
        "rarity": RARITY_EPIC,
        "shape_id": 6,
        "source": "Tapınak Zindanı Arındırma",
        "desc": "Şamanların kadim dualarını ritmik tınılarla yankılayan kutsal çan fişi.",
        "icon": "icon/item/40106.tga",
    },
    {
        "id": 3007,
        "vnum": 40107,
        "name": "Baron Kılıcı Fişi",
        "category": CAT_WEAPON,
        "rarity": RARITY_MYTHIC,
        "source": "Kadim Geçitler Kademe 10 Zaferi",
        "shape_id": 7,
        "desc": "Soylu lordların hanedan mührüyle dövülmüş, kusursuz dengelenmiş kraliyet kılıcı.",
        "icon": "icon/item/40107.tga",
    },

    # --- BİNEKLER (Mounts) ---
    {
        "id": 4001,
        "vnum": 71114,
        "name": "Beyaz Aslan Mücevheri",
        "category": CAT_MOUNT,
        "rarity": RARITY_EPIC,
        "shape_id": 20110,
        "source": "Çırak Yolculuk Sandığı Seviye 50",
        "desc": "Kraliyet asaletine sahip, altın yeleli ve beyaz kürkleriyle göz kamaştıran binek.",
        "icon": "icon/item/71114.tga",
    },
    {
        "id": 4002,
        "vnum": 71116,
        "name": "Savaş Domuzu Çağrısı",
        "category": CAT_MOUNT,
        "rarity": RARITY_RARE,
        "shape_id": 20111,
        "source": "Dağ Zindanı Yabandomuzu Bossu",
        "desc": "Zırhlı dişleriyle kayaları parçalayabilen, yorulmak bilmez savaş bineği.",
        "icon": "icon/item/71116.tga",
    },
    {
        "id": 4003,
        "vnum": 71118,
        "name": "Vahşi Kurt Mührü",
        "category": CAT_MOUNT,
        "rarity": RARITY_RARE,
        "shape_id": 20112,
        "source": "Bakra Bölgesi Keşif Ödülü",
        "desc": "Bozkırın sessiz avcısı; gece ay ışığında hızla süzülen sadık yoldaş.",
        "icon": "icon/item/71118.tga",
    },
    {
        "id": 4004,
        "vnum": 71120,
        "name": "Kral Kaplan Mührü",
        "category": CAT_MOUNT,
        "rarity": RARITY_LEGENDARY,
        "shape_id": 20113,
        "source": "LFG Zindan Lideri Başarımı",
        "desc": "Kızıl çizgili görkemi ve ölümcül pençeleriyle rakiplerine diz çöktüren yırtıcı.",
        "icon": "icon/item/71120.tga",
    },
    {
        "id": 4005,
        "vnum": 71122,
        "name": "Buz Ejderhası Mührü",
        "category": CAT_MOUNT,
        "rarity": RARITY_MYTHIC,
        "shape_id": 20114,
        "source": "Sezon Bileti Seviye 25 Ödülü",
        "desc": "Buzullar diyarından fırlamış, ayak bastığı yeri donduran efsanevi kanatlı binek.",
        "icon": "icon/item/71122.tga",
    },

    # --- AURALAR VE EFEKTLER (Auras & Effects) ---
    {
        "id": 5001,
        "vnum": 49001,
        "name": "Yıldız Tozu Halesi",
        "category": CAT_AURA,
        "rarity": RARITY_RARE,
        "shape_id": 1,
        "source": "F5 Keşif Haritası 10 Bölge Ziyareti",
        "desc": "Karakterin ayaklarının altında dönen ve etrafa hafif mavi kıvılcımlar saçan aura.",
        "icon": "icon/item/49001.tga",
    },
    {
        "id": 5002,
        "vnum": 49002,
        "name": "Alev Muhafızı Aurası",
        "category": CAT_AURA,
        "rarity": RARITY_EPIC,
        "shape_id": 2,
        "source": "Doyyumhwan Alev Mağarası Görevi",
        "desc": "Sırt bölgesinde dönen köz parçacıkları ve alevli rün halkaları.",
        "icon": "icon/item/49002.tga",
    },
    {
        "id": 5003,
        "vnum": 49003,
        "name": "Kadim Yıldırım Damgası",
        "category": CAT_AURA,
        "rarity": RARITY_LEGENDARY,
        "shape_id": 3,
        "source": "DPS Ölçer Seans Skoru Başarımı",
        "desc": "Gövde çevresinde çakan mor şimşekler ve statik elektrik titreşimleri.",
        "icon": "icon/item/49003.tga",
    },
    {
        "id": 5004,
        "vnum": 49004,
        "name": "Kadim Ejder Kanatları",
        "category": CAT_AURA,
        "rarity": RARITY_MYTHIC,
        "shape_id": 4,
        "source": "Sezon 1 Şampiyonu (Seviye 30)",
        "desc": "Karakterin sırtından yükselen saydam altın ejder kanatları süzülme animasyonu.",
        "icon": "icon/item/49004.tga",
    },
]

def GetCategoryName(catId, lang="tr"):
    info = CATEGORY_NAMES.get(catId, ("Bilinmeyen", "Unknown"))
    return info[0] if lang == "tr" else info[1]

def GetRarityInfo(rarityId):
    return RARITY_INFO.get(rarityId, RARITY_INFO[RARITY_COMMON])

def GetItemsByCategory(catId=CAT_ALL):
    if catId == CAT_ALL:
        return list(WARDROBE_ITEMS)
    return [item for item in WARDROBE_ITEMS if item["category"] == catId]

def SearchItems(query, catId=CAT_ALL):
    query = (query or "").strip().lower()
    items = GetItemsByCategory(catId)
    if not query:
        return items
    return [it for it in items if query in it["name"].lower() or query in it["source"].lower()]

# -*- coding: utf-8 -*-
"""
Loading screen tips and metadata — shown during map loads.
Each tip entry: (TR_TEXT, EN_TEXT)
"""
try:
	import app
except ImportError:
	import random
	class _AppMock(object):
		@staticmethod
		def GetRandom(a, b):
			return random.randint(a, b)
	app = _AppMock()

TIPS = [
	# Every tip describes a system that exists on this server; keep it that way when adding new ones.
	("F5 ile Keşif Haritasını açıp av bölgeleri arasında ücretsiz ışınlanabilirsin.",
	 "Press F5 to open the Exploration Map and teleport between hunting areas for free."),
	("Mühür Kasası U tuşuyla açılır. Aynı ekolden 3 ve 6 mühür Rezonans bonusu verir.",
	 "The Seal Vault opens with U. Three or six seals of one school give a Resonance bonus."),
	("Efsun İnceltme (P) bir efsun satırını iyileştirir; değer asla düşmez.",
	 "Attribute Refinement (P) improves one bonus line; the value never drops."),
	("Yükseltmede eşya kırılmaz. Başarısız her deneme İlerleme Puanı verir, 100 puanda başarı garanti.",
	 "Upgrades never break items. Each failure gives progress; at 100 the next one succeeds."),
	("Pazar Aynası, satılan eşyaların günlük fiyat geçmişini gösterir.",
	 "The market mirror shows the daily price history of sold items."),
	("Rota Sözleşmeleri belirli bir hedefe odaklanır; kör çekiliş yoktur.",
	 "Route Contracts focus on a clear goal; there are no blind draws."),
	("Etkinlik Takviminde sunucunun tecrübe, eşya ve yang bonusu saatlerini görebilirsin.",
	 "The Event Calendar shows the server's experience, item and Yang bonus hours."),
	("Bilgi Yarışması takvimde ilan edilir: Uriel ile katıl, doğruysa O, yanlışsa X tarafına geç.",
	 "The quiz is announced on the calendar: join at Uriel, stand on O for true and X for false."),
	("Sezon Yolculuğu tamamen ücretsizdir; günlük görevler her gün, haftalık görevler pazartesi yenilenir.",
	 "The Season Journey is free; daily missions reset every day, weekly ones on Monday."),
	("Kristal Savunmasında mührün yanında canlı kalan her canavar onu aşındırır; dalgaları hızlı temizle.",
	 "In Seal Defense every monster alive near the seal wears it down; clear waves fast."),
	("Başarımlar unvan kazandırır; seçtiğin unvanı çevrendeki herkes görür.",
	 "Achievements earn titles; everyone around you sees the title you choose."),
	("Parti lideri ganimet kuralını seçer: Sırayla, Serbest veya Rastgele.",
	 "The party leader picks the loot rule: round robin, free for all or random."),
	("K17 zindanlarında anahtar ve kapı avı yok; hedef ve süre HUD'da görünür.",
	 "K17 dungeons have no key or door hunts; the goal and time are on the HUD."),
	("Kuşandığın zırh ve silahların görünümü Görünüm Arşivine eklenir; istediğinde başka eşyada gösterebilirsin.",
	 "Armour and weapons you wear join your Appearance Archive; you can show them on other items."),
]

# Map name -> (TR display name, EN display name, suggested level range)
MAP_DISPLAY_NAMES = {
	# Köyler ve 1. Köyler
	"metin2_map_a1":                      ("Yongan Köyü",             "Yongan Village",          "1-30"),
	"metin2_map_b1":                      ("Joan Köyü",               "Joan Village",            "1-30"),
	"metin2_map_c1":                      ("Pyungmoo Köyü",           "Pyungmoo Village",        "1-30"),
	# 2. Köyler
	"map_a2":                             ("Bakra Ormanı",            "Bakra Forest",            "30-55"),
	"map_b2":                             ("Bokjung Ormanı",          "Bokjung Forest",          "30-55"),
	"map_c2":                             ("Sohan Dağları",            "Sohan Mountains",         "30-55"),
	# Vadiler ve Çöller
	"metin2_map_a3":                      ("Yongbi Çölü",             "Yongbi Desert",           "55-75"),
	"metin2_map_b3":                      ("Hwang Taşlığı",           "Hwang Wasteland",         "55-75"),
	"metin2_map_c3":                      ("Imha Vadisi",             "Imha Valley",             "55-75"),
	"metin2_map_n_desert_01":             ("Kum Çölü",                "Sand Desert",             "100-120"),
	"season2/metin2_map_n_desert_02":     ("Kızgın Çöl",              "Burning Desert",          "120-150"),
	# Karlı ve Ateşli Bölgeler
	"map_n_snowm_01":                     ("Kar Dağı",                "Snow Mountain",           "75-100"),
	"season2/map_n_snowm_02":             ("Buz Vadisi",              "Ice Valley",              "100-120"),
	"metin2_map_n_flame_01":              ("Alev Toprakları",         "Flame Lands",             "90-110"),
	"season2/metin2_map_n_flame_02":      ("Lav Kıyısı",              "Lava Shore",              "110-130"),
	"metin2_map_n_flame_dungeon_01":      ("Araf Katakombu",          "Purgatory Dungeon",       "130-160"),
	"metin2_map_n_snow_dungeon_01":       ("Kar Zindanı",             "Snow Dungeon",            ""),
	# Ormanlar ve Mağaralar
	"metin2_map_milgyo":                  ("Milgyo Mağarası",         "Milgyo Cave",             "80-100"),
	"metin2_map_trent":                   ("Orman Kapısı",            "Forest Gate",             "90-105"),
	"metin2_map_trent02":                 ("Derin Orman",             "Deep Forest",             "105-120"),
	"season2/metin2_map_a2_1":            ("Bakra İç Orman",          "Inner Bakra Forest",      "55-75"),
	# Yüksek Seviye Bölgeler (Dark Dragons)
	"metin2_map_BayBlackSand":            ("Kara Kum Körfezi",        "Black Sand Bay",          "150-200"),
	"metin2_map_Mt_Thunder":              ("Yıldırım Dağları",        "Thunder Mountains",       "200-250"),
	"metin2_map_dawnmistwood":            ("Şafak Ormanı",            "Dawnmist Wood",           "250-300"),
	"Metin2_map_CapeDragonHead":          ("Ejder Burnu",             "Cape Dragon Head",        "250-300"),
	"hightlevel_farm_map":                ("Kadim Vadi",              "Ancient Plateau",         "300+"),
	# Zindanlar
	"metin2_map_spiderdungeon":           ("Örümcek Zindanı",         "Spider Dungeon",          "30-50"),
	"metin2_map_spiderdungeon_02":        ("Örümcek Zindanı 2",       "Spider Dungeon 2",        "50-75"),
	"metin2_map_spiderdungeon_03":        ("Örümcek Zindanı 3",       "Spider Dungeon 3",        "75-100"),
	"metin2_map_deviltower1":             ("Şeytan Kulesi",           "Devil Tower",             "40-90"),
	"metin2_map_devilsCatacomb":          ("Şeytan Katakombu",        "Devil's Catacomb",        "75-100"),
	"metin2_map_monkeydungeon":           ("Maymun Zindanı (Kolay)",  "Monkey Dungeon (Easy)",   "30-50"),
	"metin2_map_monkeydungeon_02":        ("Maymun Zindanı (Normal)", "Monkey Dungeon (Normal)", "50-70"),
	"metin2_map_monkeydungeon_03":        ("Maymun Zindanı (Zor)",    "Monkey Dungeon (Hard)",   "70-90"),
	"season2/metin2_map_skipia_dungeon_01": ("Sürgün Mağarası",       "Grotto of Exile",         "75-90"),
	"season2/metin2_map_skipia_dungeon_02": ("Sürgün Mağarası 2",     "Grotto of Exile 2",       "90-105"),
	"metin2_map_skipia_dungeon_boss":     ("Ejderha Odası",           "Dragon Lair",             "95-115"),
	"metin2_map_skipia_dungeon_boss2":    ("Ejderha Tapınağı",        "Dragon Temple",           "100-120"),
	"metin2_map_zombietower":             ("Zombi Kulesi",            "Zombie Tower",            "100-130"),
}

# Image files per category
CATEGORY_BACKGROUNDS = {
	"base": [
		"d:/ymir work/uiloading/base/background_loading_warrior.sub",
		"d:/ymir work/uiloading/base/background_loading_shaman.sub",
		"d:/ymir work/uiloading/base/background_loading_sura.sub",
		"d:/ymir work/uiloading/base/background_loading_assassin.sub",
		"d:/ymir work/uiloading/base/background_loading_assassin2.sub",
		"d:/ymir work/uiloading/base/background_loading_assassin3.sub",
		"d:/ymir work/uiloading/base/background_loading_sura2.sub",
	],
	"grotto": [
		"d:/ymir work/uiloading/grotto/background_loading_samahi1.sub",
		"d:/ymir work/uiloading/grotto/background_loading_warrior5.sub",
		"d:/ymir work/uiloading/grotto/background_loading_warriorghist1.sub",
	],
	"catacomb": [
		"d:/ymir work/uiloading/catacomb/loading0.sub",
		"d:/ymir work/uiloading/catacomb/loading1.sub",
		"d:/ymir work/uiloading/catacomb/loading2.sub",
		"d:/ymir work/uiloading/catacomb/loading3.sub",
	],
	"dark_dragons": [
		"d:/ymir work/uiloading/dark_dragons/loading0.sub",
		"d:/ymir work/uiloading/dark_dragons/loading1.sub",
		"d:/ymir work/uiloading/dark_dragons/loading2.sub",
		"d:/ymir work/uiloading/dark_dragons/loading3.sub",
	],
	"purgatory": [
		"d:/ymir work/uiloading/purgatory/loading0.sub",
		"d:/ymir work/uiloading/purgatory/loading1.sub",
		"d:/ymir work/uiloading/purgatory/loading2.sub",
		"d:/ymir work/uiloading/purgatory/loading3.sub",
	],
}

ALL_BACKGROUNDS = (
	CATEGORY_BACKGROUNDS["base"] +
	CATEGORY_BACKGROUNDS["grotto"] +
	CATEGORY_BACKGROUNDS["catacomb"] +
	CATEGORY_BACKGROUNDS["dark_dragons"] +
	CATEGORY_BACKGROUNDS["purgatory"]
)

# Map name -> preferred category
MAP_LOADING_BACKGROUNDS = {
	"metin2_map_spiderdungeon":             "grotto",
	"metin2_map_spiderdungeon_02":          "grotto",
	"metin2_map_spiderdungeon_03":          "grotto",
	"metin2_map_monkeydungeon":             "grotto",
	"metin2_map_monkeydungeon_02":          "grotto",
	"metin2_map_monkeydungeon_03":          "grotto",
	"season2/metin2_map_skipia_dungeon_01": "grotto",
	"season2/metin2_map_skipia_dungeon_02": "grotto",
	"metin2_map_skipia_dungeon_boss":       "grotto",
	"metin2_map_skipia_dungeon_boss2":      "grotto",
	"metin2_map_deviltower1":               "catacomb",
	"metin2_map_devilsCatacomb":            "catacomb",
	"metin2_map_zombietower":               "catacomb",
	"metin2_map_n_flame_01":                "purgatory",
	"season2/metin2_map_n_flame_02":        "purgatory",
	"metin2_map_n_flame_dungeon_01":        "purgatory",
	"metin2_map_BayBlackSand":              "dark_dragons",
	"metin2_map_Mt_Thunder":                "dark_dragons",
	"metin2_map_dawnmistwood":              "dark_dragons",
	"Metin2_map_CapeDragonHead":            "dark_dragons",
	"hightlevel_farm_map":                  "dark_dragons",
}

# Step number -> (TR step label, EN step label)
STEP_NAMES = {
	0:   ("Veriler hazirlaniyor...",            "Preparing data..."),
	10:  ("Harita yükleniyor...",               "Loading map..."),
	30:  ("Ses efektleri yükleniyor...",        "Loading sounds..."),
	40:  ("Görsel efektler yükleniyor...",      "Loading effects..."),
	50:  ("Savaşçı modelleri yükleniyor...",    "Loading Warrior assets..."),
	60:  ("Ninja modelleri yükleniyor...",      "Loading Assassin assets..."),
	70:  ("Sura modelleri yükleniyor...",       "Loading Sura assets..."),
	80:  ("Şaman modelleri yükleniyor...",      "Loading Shaman assets..."),
	90:  ("Beceriler yükleniyor...",            "Loading skills..."),
	93:  ("Canavarlar yükleniyor...",           "Loading enemies..."),
	97:  ("NPC'ler yükleniyor...",              "Loading NPCs..."),
	98:  ("Çevre hazırlanıyor...",              "Loading environment..."),
	100: ("Dünyaya giriş yapılıyor...",         "Entering world..."),
}

# Atlasinfo cache
_atlas_maps_cache = None

def _LoadAtlasInfo():
	global _atlas_maps_cache
	if _atlas_maps_cache is not None:
		return _atlas_maps_cache

	_atlas_maps_cache = []
	try:
		with open("atlasinfo.txt", "r") as f:
			for line in f:
				parts = line.strip().split()
				if len(parts) >= 5:
					name = parts[0]
					try:
						bx = int(parts[1])
						by = int(parts[2])
						w = int(parts[3])
						h = int(parts[4])
						_atlas_maps_cache.append((name, bx, by, w, h))
					except ValueError:
						continue
	except:
		pass
	return _atlas_maps_cache

def GetMapNameByPosition(x, y):
	"""Returns map name string matching global coordinate (x, y) or empty string."""
	if not x and not y:
		return ""
	maps = _LoadAtlasInfo()
	for name, bx, by, w, h in maps:
		if bx <= x < (bx + w * 25600) and by <= y < (by + h * 25600):
			return name
	return ""

def GetMapDisplayName(mapName, isTurkish=True):
	"""Returns formatted display name with level recommendation, e.g. 'Yongan Köyü (Seviye 1-30)'."""
	if not mapName:
		return ""
	# Level ranges come from the server's spawn data (mapinfodata); never from a hand-written band.
	try:
		import mapinfodata
		info = mapinfodata.Lookup(mapName.split("/")[-1])
	except ImportError:
		info = None
	if info:
		label = "Seviye" if isTurkish else "Level"
		return "%s (%s %s)" % (info[0] if isTurkish else info[1], label, info[2])
	if mapName in MAP_DISPLAY_NAMES:
		tr_name, en_name, _unverifiedRange = MAP_DISPLAY_NAMES[mapName]
		return tr_name if isTurkish else en_name

	# Fallback: pretty-print the map identifier
	clean = mapName.split("/")[-1].replace("metin2_map_", "").replace("map_", "").replace("_", " ").title()
	return clean

def GetLoadingBackground(mapName=None):
	"""Picks an appropriate loading background image path based on map category or random."""
	category = MAP_LOADING_BACKGROUNDS.get(mapName) if mapName else None
	images = CATEGORY_BACKGROUNDS.get(category) if category else None
	if not images:
		# Open-world maps get class art; dungeon art (catacomb, flames...) only shows for its own map.
		images = CATEGORY_BACKGROUNDS["base"]

	if images:
		try:
			idx = app.GetRandom(0, len(images) - 1)
			return images[idx]
		except:
			return images[0]
	return "d:/ymir work/uiloading/base/background_loading_warrior.sub"

def GetRandomTip(isTurkish=True):
	"""Returns a random tip text string."""
	if not TIPS:
		return ""
	try:
		idx = app.GetRandom(0, len(TIPS) - 1)
		tr_text, en_text = TIPS[idx]
		return tr_text if isTurkish else en_text
	except:
		return TIPS[0][0 if isTurkish else 1]

def GetStepDescription(step, isTurkish=True):
	"""Returns the description of the given loading step."""
	if step in STEP_NAMES:
		tr_desc, en_desc = STEP_NAMES[step]
		return tr_desc if isTurkish else en_desc
	default_tr = "Yukleniyor..."
	default_en = "Loading..."
	return default_tr if isTurkish else default_en

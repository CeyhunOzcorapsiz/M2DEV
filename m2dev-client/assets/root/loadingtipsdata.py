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
	# Temel oynanış & Başlangıç
	("Seviye 300'e kadar ekipman geliştirmenize gerek yok. Güç, seviyenizden ve efsunlarınızdan gelir.",
	 "You don't need to upgrade equipment until level 300. Power comes from your level and enchantments."),
	("F5 tuşuyla Keşif Haritası'nı açabilir, doğrudan haritalar arasında ışınlanabilirsiniz.",
	 "Press F5 to open the Exploration Map and teleport directly between areas."),
	("Shift tuşuna basılı tutarak bir eşyanın üzerine gelirseniz, detaylı formül ve kaynak bilgisini görebilirsiniz.",
	 "Hold Shift while hovering over an item to see detailed formulas and source information."),
	("Başlangıç sandığınızdaki +9 set, 300. seviyeye kadar yeterlidir.",
	 "The +9 set in your starter chest is sufficient until level 300."),
	("Yoldaşınız (pet) otomatik toplama yapabilir. Toplama menzilini Toplayıcı rolüyle artırın.",
	 "Your companion (pet) can auto-loot. Increase pickup range with the Collector role."),

	# Paragon & Gelişim
	("Seviye 300'den sonra tüm tecrübe puanları Paragon barınıza akar. Paragon tavanı 1000'dir.",
	 "After level 300, all experience flows into your Paragon bar. Paragon cap is 1000."),
	("Paragon seviyeniz arttıkça yeni içerikler açılır: P50'de yeni ekipman, P350'de Büyük Portal.",
	 "Higher Paragon unlocks new content: new gear at P50, Great Portal at P350."),
	("Build profillerinizi kaydedip tek tuşla ekipman ve beceri diziliminizi değiştirebilirsiniz.",
	 "Save your build profiles and switch equipment and skill setups with a single key."),
	("İlk 3 Paragon sıfırlamanız ücretsizdir. Farklı build'leri denemekten çekinmeyin!",
	 "Your first 3 Paragon resets are free. Don't hesitate to try different builds!"),

	# Mühürler & Hüner Damgaları
	("Kadim Mühürler, becerilerinizin davranışını tamamen değiştiren güçlü eşyalardır.",
	 "Ancient Seals are powerful items that completely transform your skill behavior."),
	("Aynı ekolden 3 mühür takarsanız Rezonans bonusu kazanırsınız; 6 mühür daha büyük bonus verir.",
	 "Equip 3 seals from the same school for a Resonance bonus; 6 seals grant a larger bonus."),
	("Roll İnceltme ile mühürünüzün tek bir roll satırını yeniden atabilirsiniz. Kötü sonuç çöp olmaz!",
	 "Use Roll Refining to reroll a single stat line on your seal. Bad results are never wasted!"),
	("Hüner Damgaları yetenek ağacınızı şekillendirir. İhtiyacınıza göre dağıtın.",
	 "Talent Sigils shape your skill tree. Allocate them according to your playstyle."),

	# Zanaat ve Ekonomi
	("Zanaat Rotası'nda eşyalar bozulmaz. Her deneme bir İlerleme Puanı verir.",
	 "Items never break in the Craft Route. Every attempt grants a Progress Point."),
	("Pazar Aynası'nda fiyat geçmişini ve piyasa trendlerini takip edebilirsiniz.",
	 "Track price history and market trends in the Market Mirror."),
	("Rota Sözleşmeleri ile belirli ödüllere odaklanabilirsiniz — kör çekiliş yoktur.",
	 "Focus on specific rewards with Route Contracts — no blind draws."),
	("Gereksiz eşyaları parçalayarak Zanaat Tozu elde edebilir, yeni tariflerde kullanabilirsiniz.",
	 "Dismantle unneeded gear for Craft Powder to use in new recipes."),

	# Zindanlar & Savaş
	("Zindanlarda anahtar veya kapı avı yok — hedefleriniz doğrudan HUD'da gösterilir.",
	 "No key or door hunting in dungeons — your objectives are shown directly on HUD."),
	("Boss saldırı uyarılarını (telegraph) takip edin; kırmızı alanlardan zamanında kaçın!",
	 "Watch boss attack telegraphs; dodge out of red zones in time!"),
	("Zindan tamamlandıktan sonra 'Tekrar Gir' düğmesiyle hemen yeni bir tura başlayabilirsiniz.",
	 "After completing a dungeon, press 'Enter Again' to start a new run immediately."),
	("Kadim Geçitler'de mutatörler her hafta değişir — her seferinde farklı bir deneyim.",
	 "Mutators change weekly in the Ancient Passages — a different experience every time."),
	("Grup oluşturarak zindanları daha hızlı temizleyebilir, ek ganimet şansı elde edebilirsiniz.",
	 "Form a party to clear dungeons faster and earn bonus loot chances."),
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
	"metin2_map_n_snow_dungeon_01":       ("Nemere Gözetleme Kulesi", "Nemere Watchtower",       "140-170"),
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
	10:  ("Harita yukleniyor...",               "Loading map..."),
	30:  ("Ses efektleri yukleniyor...",        "Loading sounds..."),
	40:  ("Gorsel efektler yukleniyor...",      "Loading effects..."),
	50:  ("Savasci modelleri yukleniyor...",    "Loading Warrior assets..."),
	60:  ("Ninja modelleri yukleniyor...",      "Loading Assassin assets..."),
	70:  ("Sura modelleri yukleniyor...",       "Loading Sura assets..."),
	80:  ("Saman modelleri yukleniyor...",      "Loading Shaman assets..."),
	90:  ("Beceriler yukleniyor...",            "Loading skills..."),
	93:  ("Canavarlar yukleniyor...",           "Loading enemies..."),
	97:  ("NPC'ler yukleniyor...",              "Loading NPCs..."),
	98:  ("Cevre hazirlaniyor...",              "Loading environment..."),
	100: ("Dunyaya giris yapiliyor...",         "Entering world..."),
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
	if mapName in MAP_DISPLAY_NAMES:
		tr_name, en_name, level_range = MAP_DISPLAY_NAMES[mapName]
		name = tr_name if isTurkish else en_name
		if level_range:
			label = "Seviye" if isTurkish else "Level"
			return "%s (%s %s)" % (name, label, level_range)
		return name

	# Fallback: pretty-print the map identifier
	clean = mapName.split("/")[-1].replace("metin2_map_", "").replace("map_", "").replace("_", " ").title()
	return clean

def GetLoadingBackground(mapName=None):
	"""Picks an appropriate loading background image path based on map category or random."""
	category = MAP_LOADING_BACKGROUNDS.get(mapName) if mapName else None
	images = CATEGORY_BACKGROUNDS.get(category) if category else None
	if not images:
		images = ALL_BACKGROUNDS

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

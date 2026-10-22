# -*- coding: utf-8 -*-
"""Read-only screen catalogue; favourites are client preferences, never authority."""
import json
import os
import uuid

SEARCH_FOLD = str.maketrans("öüşçğâîûáéíóúàèìòùäëï", "ouscgaiuaeiouaeiouaei")

GROUPS = (
    ("build", "Karakter / Build", "Character / Build"),
    ("explore", "Keşif / Görev", "Explore / Quests"),
    ("craft", "Zanaat / Pazar", "Craft / Market"),
    ("collection", "Koleksiyon / Pet", "Collection / Pet"),
)

def entry(key, group, tr, en, tr_info, en_info, action=None, args=(), aliases=""):
    return dict(key=key, group=group, tr=tr, en=en, tr_info=tr_info,
                en_info=en_info, action=action, args=args, aliases=aliases)

ENTRIES = (
    entry("character", "build", "Karakter", "Character", "Mevcut karakter ve stat ekranı.", "Existing character and stats screen.", "ToggleCharacterWindow", ("STATUS",), "stat durum"),
    entry("skills", "build", "Beceriler", "Skills", "Mevcut beceri sayfası. Kısayol: V", "Existing skill page. Shortcut: V", "ToggleCharacterWindow", ("SKILL",), "skill yetenek"),
    entry("inventory", "build", "Envanter", "Inventory", "Mevcut eşya çantası. Kısayol: I", "Existing item inventory. Shortcut: I", "ToggleInventoryWindow", aliases="bag item eşya canta çanta"),
    entry("starmap", "build", "Yıldız Haritası", "Star Map", "Mevcut Yıldız Haritası. Kısayol: F7 / X", "Existing Star Map. Shortcut: F7 / X", "ToggleStarMapWindow", aliases="star yildiz progression"),
    entry("buildstudio", "build", "Build Profilleri", "Build Profiles", "3 bağımsız ekipman ve mühür profili, tek tıkla güvenli değişim. Kısayol: B", "3 independent gear and seal profiles, safe 1-click swap. Shortcut: B", "ToggleBuildProfilesWindow", aliases="build profil profile gear ekipman set loadout swap degisim"),
    entry("dpsmeter", "build", "DPS Ölçer", "DPS Meter", "Anlık ve ortalama DPS, hasar istatistikleri, kritik/delici oranı. Kısayol: Shift+F12", "Live and average DPS, damage statistics, critical/pierce rate. Shortcut: Shift+F12", "ToggleDPSMeterWindow", aliases="dps meter hasar dpsmeter damage olcer ölçer"),
    entry("deathrecap", "build", "Ölüm Analizi", "Death Recap", "Son ölümün detaylı darbe ve hasar analizi.", "Breakdown of the lethal blow and damage timeline.", "OpenDeathRecapWindow", aliases="death recap olum analiz ölüm can"),
    entry("titles", "build", "Unvanlar", "Titles", "Başarımlar ve sunucu etkinlikleriyle kazanılan unvanı seç; ismin üstünde herkese görünür.", "Pick a title earned through achievements and server events; everyone nearby sees it.", "ToggleTitleBadgeWindow", aliases="title unvan rozet badge prestige unvanlar"),
    entry("quests", "explore", "Görevler", "Quests", "Mevcut görev sayfası. Kısayol: N", "Existing quest page. Shortcut: N", "ToggleCharacterWindow", ("QUEST",), "quest görev gorev"),
    entry("dungeons", "explore", "Zindan Rehberi", "Dungeon Guide", "Mevcut zindan bilgi ekranı. Yeni boss günlüğü bu dilimde eklenmez. F9", "Existing dungeon information. The new boss journal is separate. F9", "ToggleDungeonInfoWindow", aliases="boss dungeon zindan"),
    entry("lfg", "explore", "Grup Bulucu", "Group Finder", "Kanalındaki grup ilanlarını gör, ilan ver; kabul edilen başvurular normal parti davetiyle katılır.", "See and post group listings on your channel; accepted applicants join through the normal party invite.", "ToggleLFGWindow", aliases="lfg grup parti party bulucu finder ilan"),
    entry("biologist", "explore", "Biyolog", "Biologist", "Mevcut biyolog görevleri. Kısayol: F8", "Existing biologist quests. Shortcut: F8", "ToggleBiologistWindow", aliases="bio görev quest"),
    entry("exploration", "explore", "Keşif Haritası", "Exploration Map", "Keşif haritası ve hızlı ışınlanma. Kısayol: F5", "Exploration and warp map. Shortcut: F5", "ToggleExplorationMapWindow", aliases="map warp kesif keşif isinlanma ışınlanma teleporter seyahat travel"),
    entry("journey", "explore", "Yolculuk Rehberi", "Journey Guide", "Mevcut seviyene göre en verimli kasılma, farm, biyolog ve zindan rotası. Kısayol: H", "Contextual leveling, farm, biologist, and dungeon recommendations. Shortcut: H", "ToggleJourneyGuideWindow", aliases="journey ne yapmaliyim rehber rota guide rota level"),
    entry("market", "craft", "Pazar Aynası", "Market", "Mevcut Ticaret Merkezi. Bu menü satın alma işlemi başlatmaz. F11", "Existing Trading Centre. This menu does not initiate purchases. F11", "ToggleOfflineShopWindow", aliases="shop trade ticaret pazar"),
    entry("switchbot", "craft", "Efsun Botu", "Switchbot", "Mevcut efsun botu penceresi. Başlatma işlemi kendi ekranındadır. Shift+F5", "Existing switchbot window. Starting it is a separate action there. Shift+F5", "ToggleSwitchbot", aliases="enchant efsun crafting"),
    entry("crafting", "craft", "Zanaat Rotası", "Crafting Route", "Planlı: hedef satır, bütçe ve malzeme kaynağı. FAZ 4 bekleniyor.", "Planned: target slot, budget and material sources. Requires phase 4.", aliases="craft recipe tarif zanaat budget bütçe"),
    entry("loot", "collection", "Loot Analizi", "Loot Analysis", "Mevcut seans/yang analiz ekranı. Kısayol: F12", "Existing session and Yang analysis screen. Shortcut: F12", "ToggleLiveLootWindow", aliases="loot yang seans session drop"),
    entry("lootfilter", "collection", "Toplama Filtresi", "Loot Filter", "Mevcut loot filtresi. Kısayol: F6", "Existing loot filter. Shortcut: F6", "ToggleLootFilter", aliases="pickup filter toplama"),
    entry("companion", "collection", "Yoldaş Merkezi", "Companion Centre", "Planlı: pet rolleri, ekipman ve sefer. FAZ 7/11 bekleniyor.", "Planned: pet roles, equipment and expeditions. Requires phases 7/11.", aliases="pet mastery companion yoldaş yoldas sefer"),
    entry("styles", "collection", "Gardırop & Transmog", "Wardrobe & Transmog", "Kozmetik görünüm koleksiyonu, anlık önizleme ve transmog arşivi.", "Cosmetic appearance collection, live try-on and transmog archive.", "ToggleWardrobeWindow", aliases="costume skin cosmetic kostüm kostum görünüm gorunum transmog gardırop gardirob"),
    entry("wardrobe", "collection", "Gardırop & Transmog", "Wardrobe & Transmog", "Kozmetik görünüm koleksiyonu, anlık önizleme ve transmog arşivi.", "Cosmetic appearance collection, live try-on and transmog archive.", "ToggleWardrobeWindow", aliases="costume skin cosmetic kostüm kostum görünüm gorunum transmog gardırop gardirob"),
    entry("photo", "collection", "Fotoğraf Modu", "Photo Mode", "Sinematik serbest kamera, görsel filtreler ve fotoğraf stüdyosu. Kısayol: Ctrl+F12", "Cinematic free camera, visual filters and photo studio. Shortcut: Ctrl+F12", "TogglePhotoModeWindow", aliases="foto fotoğraf kamera ss screenshot camera deklanşör"),
    entry("season", "explore", "Sezon Yolculuğu", "Season Pass", "Ücretsiz sezon kademeleri, sezon görevleri ve günlük/haftalık görevler. Kısayol: F10", "Free season tiers with season, daily and weekly missions. Shortcut: F10", "ToggleBattlePassWindow", aliases="sezon season pass bilet görev gorev ejder battlepass"),

    entry("calendar", "explore", "Etkinlik Takvimi", "Event Calendar", "Sunucunun haftalık tecrübe, eşya ve yang bonusu programı ile şu an geçerli bonuslar.", "The server's weekly experience, item and Yang bonus schedule and the bonuses in force now.", "ToggleEventCalendarWindow", aliases="etkinlik event takvim bonus exp tecrübe drop yang"),
    entry("quiz", "explore", "Bilgi Yarışması", "OX Quiz", "Sunucunun takvimle başlattığı OX yarışması: Uriel ile katıl, doğruysa O, yanlışsa X tarafına geç.", "The server-run OX event on the calendar: join at Uriel, stand on O for true and X for false.", "ToggleQuizOxWindow", aliases="ox quiz bilgi yarisma yarışma wiki"),
    entry("gathering", "craft", "Yan Meslekler", "Gathering & Fishing", "Balık çekme zamanlamasını ve kazıdaki isabetli vuruş anını sunucudan gösterir.", "Shows the server's fishing pull timing and the precise strike window of each dig.", "ToggleGatheringMinigame", aliases="balık balik maden fish mine balıkçılık madencilik"),

    entry("portals", "explore", "Kadim Geçitler", "Ancient Portals", "Gerçek av bölgelerinin özel kopyalarında 10 kademe; haftalık iki mutatör.", "Ten tiers in private copies of real hunting areas; two weekly mutators.", "ToggleAncientPortalsWindow", aliases="portal geçit gecit kadim kademe mutatör"),
    entry("wavedefense", "explore", "Kristal Savunması", "Seal Defense", "20 dalga boyunca eski mührü koru; günün ilk koşusu Yang ve Mühür Tozu verir.", "Guard the old seal through 20 waves; the first run of the day pays Yang and Seal Dust.", "ToggleWaveDefenseWidget", aliases="savunma dalga arena wave defense kristal mühür"),
)
BY_KEY = dict((item["key"], item) for item in ENTRIES)

def normalise(text):
    if isinstance(text, bytes):
        try:
            text = text.decode("utf-8")
        except UnicodeDecodeError:
            text = text.decode("cp1254", "replace")
    text = str(text or "").replace("ı", "i").replace("İ", "I")
    # The game's static Python runtime has no unicodedata extension: fold the accents by table.
    return "".join(c for c in text.casefold().translate(SEARCH_FOLD) if not 0x0300 <= ord(c) <= 0x036f)

class Catalogue:
    def __init__(self, favourites=()):
        self.favourites = set(key for key in favourites if key in BY_KEY)

    def search(self, query="", group=None, favourites_only=False):
        words = normalise(query)[:96].split()
        results = []
        for item in ENTRIES:
            if group and item["group"] != group:
                continue
            if favourites_only and item["key"] not in self.favourites:
                continue
            haystack = normalise(item["tr"] + " " + item["en"] + " " + item["aliases"])
            if all(word in haystack for word in words):
                results.append(item)
        return results

    def toggle_favourite(self, key):
        if key not in BY_KEY:
            return False
        if key in self.favourites:
            self.favourites.remove(key)
        else:
            self.favourites.add(key)
        return True

    def activate(self, key, interface):
        item = BY_KEY.get(key)
        if not item or not item["action"]:
            return False
        callback = getattr(interface, item["action"], None)
        if not callable(callback):
            return False
        callback(*item["args"])
        return True

def load_favourites(path):
    try:
        with open(path, "rb") as stream:
            data = stream.read(4097)
        if len(data) > 4096:
            return (), False
        values = json.loads(data.decode("utf-8"))
        if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
            return (), False
        return tuple(v for v in values if v in BY_KEY), True
    except IOError:
        return (), not os.path.exists(path)
    except (ValueError, UnicodeError, RecursionError):
        return (), False

def save_favourites(path, favourites):
    temp_path = None
    try:
        temp_path = os.path.join(os.path.dirname(path) or ".", "m2dev-hub-" + uuid.uuid4().hex + ".tmp")
        # Exclusive create fails promptly on read-only client directories (no retry loop).
        with open(temp_path, "x", encoding="utf-8") as stream:
            json.dump(sorted(key for key in favourites if key in BY_KEY), stream)
        os.replace(temp_path, path)
        return True
    except (IOError, OSError):
        return False
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

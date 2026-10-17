# -*- coding: utf-8 -*-
"""
M2DEV — Keşif Haritası ve Hızlı Işınlanma Sistemi (F5) (C1, D4)
Modern Glassmorphism arayüzü, 5 kategori sekmesi, dinamik arama ve sunucu taraflı yetkili ışınlanma.
"""
import app
import ui
import net
import player
import snd
import chat
import uimodern

MAP_CATEGORIES = (
    ("TOWNS", "Şehirler", "Towns"),
    ("LEVEL", "Seviye (1-300)", "Level (1-300)"),
    ("FARM", "Farm Alanları", "Farming Spots"),
    ("DUNGEON", "Zindanlar", "Dungeons"),
    ("SPECIAL", "Özel Alanlar", "Special Zones"),
)

EXPLORATION_ZONES = [
    # --- ŞEHİRLER (TOWNS) ---
    {
        "id": 1,
        "category": "TOWNS",
        "name_tr": "1. Köy (Başkent)",
        "name_en": "Village 1 (Capital)",
        "min_level": 1,
        "max_level": 20,
        "level_range": "Lv 1 - 20",
        "drops_tr": "Temel zırh ve silahlar, Hayvan postları, Temel taşlar",
        "drops_en": "Basic weapons & armours, animal pelts, basic stones",
        "mobs_tr": "Yaban Domuzu, Kurtlar, Kaplanlar, Beyaz Yeminliler",
        "mobs_en": "Wild Boars, Wolves, Tigers, White Oath",
        "tips_tr": "Karakterinizin krallığına göre merkez köy meydanına ışınlanırsınız.",
        "tips_en": "Teleports to your kingdom's first village center square.",
    },
    {
        "id": 2,
        "category": "TOWNS",
        "name_tr": "2. Köy (Pazar ve Gelişim)",
        "name_en": "Village 2 (Market & Growth)",
        "min_level": 10,
        "max_level": 35,
        "level_range": "Lv 10 - 35",
        "drops_tr": "Dolunay Kılıcı, KDP, Siyah Rüzgar Takımı, Paslı Kılıç",
        "drops_en": "Full Moon Sword, Iron Blade, Wind Suit, Rusted Blade",
        "mobs_tr": "Vahşi Uzman, Vahşi Okçu, Yabani Generaller, Siyah Rüzgar",
        "mobs_en": "Savage Specialist, Savage Archer, Wild Generals",
        "tips_tr": "Dolunay ve temel seviye 30 silahlarının düşürüldüğü en popüler farm alanı.",
        "tips_en": "Prime location for Lv30 weapon farming like Full Moon Sword.",
    },
    {
        "id": 3,
        "category": "TOWNS",
        "name_tr": "Lonca Bölgesi",
        "name_en": "Guild Territory",
        "min_level": 20,
        "max_level": 120,
        "level_range": "Lv 20 - 120",
        "drops_tr": "Madenler, İşlenmiş taşlar, Demirci ve fırın hizmetleri",
        "drops_en": "Ores, refined stones, guild blacksmith and furnace services",
        "mobs_tr": "Maden damarları, Lonca korumaları",
        "mobs_en": "Mineral veins, Guild guards",
        "tips_tr": "Lonca arazileri, demirciler, simyacılar ve fırınlar barındırır.",
        "tips_en": "Contains guild lands, special furnaces and blacksmiths.",
    },

    # --- SEVİYE HARİTALARI (LEVEL PROGRESSION 1-300) ---
    {
        "id": 10,
        "category": "LEVEL",
        "name_tr": "Seungryong Vadisi",
        "name_en": "Valley of Seungryong",
        "min_level": 30,
        "max_level": 50,
        "level_range": "Lv 30 - 50",
        "drops_tr": "Ork Dişi, Ruh Taşı, Seviye 30-45 Zırhları, Kutsama Kağıdı",
        "drops_en": "Orc Tooth, Soul Stone, Lv30-45 Armor, Blessing Scroll",
        "mobs_tr": "Siyah Ork, Elit Ork Büyücüsü, Ork Reisi, Mistik Arahan",
        "mobs_en": "Black Orcs, Elite Orc Sorcerers, Chief Orc, Arahan Mystics",
        "tips_tr": "Ork Dişi biyolog görevi ve seviye 30-50 arası parti seviye atlama merkezi.",
        "tips_en": "Orc Tooth biologist quest and mid-level party exp hub.",
    },
    {
        "id": 11,
        "category": "LEVEL",
        "name_tr": "Yongbi Çölü",
        "name_en": "Yongbi Desert",
        "min_level": 40,
        "max_level": 60,
        "level_range": "Lv 40 - 60",
        "drops_tr": "Şirinsin Kuyruğu+, Zehirli İğne, Ruh Taşı, Örümcek Bacakları",
        "drops_en": "Scorpion Tail+, Poison Needle, Soul Stone, Spider Legs",
        "mobs_tr": "Akrep Adamlar, Çöl Haydutları, Dev Çöl Kaplumbağası",
        "mobs_en": "Scorpion Men, Desert Bandits, Giant Desert Tortoise",
        "tips_tr": "Rüzgar ve Toprak direnci önerilir. Çölün ortasında Tapınak girişi bulunur.",
        "tips_en": "Wind and Earth resistance recommended. Temple lies in the center.",
    },
    {
        "id": 12,
        "category": "LEVEL",
        "name_tr": "Hwang Tapınağı",
        "name_en": "Hwang Temple",
        "min_level": 40,
        "max_level": 60,
        "level_range": "Lv 40 - 60",
        "drops_tr": "Lanet Kitabı, Ruh Taşı, 50-55 Silahları, Şeytan Kulesi Geçidi",
        "drops_en": "Curse Book, Soul Stone, Lv50-55 Weapons, Tower Gate",
        "mobs_tr": "Karanlık Fanatik, İşkenceciler, Sarı Kaplan Hayaleti",
        "mobs_en": "Dark Fanatics, Tormentors, Yellow Tiger Ghost",
        "tips_tr": "Mistik efsun gücü ve Karanlık direnci bu haritada üstünlük sağlar.",
        "tips_en": "Strong Against Mystics and Darkness resistance give advantage here.",
    },
    {
        "id": 13,
        "category": "LEVEL",
        "name_tr": "Sohan Dağı (Buz Dağı)",
        "name_en": "Mount Sohan (Ice Mountain)",
        "min_level": 50,
        "max_level": 70,
        "level_range": "Lv 50 - 70",
        "drops_tr": "Buz Küresi, 61 Zırhları, Kutsama Kağıdı, Buz Küresi+",
        "drops_en": "Ice Marble, Lv61 Armors, Blessing Scroll, Ice Marble+",
        "mobs_tr": "Buz Golemi, Buz Büyücüsü, Dokuz Kuyruk (Boss)",
        "mobs_en": "Ice Golem, Ice Sorcerer, Nine Tails (Boss)",
        "tips_tr": "Buz Direnci önerilir. Dokuz Kuyruk boss sandığı ve biyolog küresi verir.",
        "tips_en": "Ice Resistance recommended. Nine Tails drops valuable chests.",
    },
    {
        "id": 14,
        "category": "LEVEL",
        "name_tr": "Doyyumhwan (Ateş Diyarı)",
        "name_en": "Doyyumhwan (Fire Land)",
        "min_level": 60,
        "max_level": 75,
        "level_range": "Lv 60 - 75",
        "drops_tr": "Alev Yelesi, Ruh Taşı, 65 Seviye Silahları (Muharebe, Hortlak)",
        "drops_en": "Flame Mane, Soul Stone, Lv65 Weapons (Battle Sword, etc.)",
        "mobs_tr": "Alev Kral (Boss), Savaş Kaplanı, Alev Ruhu, Alev Golemi",
        "mobs_en": "Flame King (Boss), Fighting Tiger, Flame Spirit, Fire Golem",
        "tips_tr": "Ateş Direnci şarttır. 65 silahları ve 61 kalkanları bolca düşer.",
        "tips_en": "Fire Resistance is mandatory. Lv65 weapons drop frequently.",
    },
    {
        "id": 15,
        "category": "LEVEL",
        "name_tr": "Hayalet Orman",
        "name_en": "Ghost Forest",
        "min_level": 65,
        "max_level": 75,
        "level_range": "Lv 65 - 75",
        "drops_tr": "Zelkova Dalı, Ruh Taşı, Seviye 65 Silahları ve 61 Zırhları",
        "drops_en": "Zelkova Branch, Soul Stone, Lv65 Weapons and Lv61 Armors",
        "mobs_tr": "Hayalet Ağaçlar, Kötü Ağaç Kökleri, Dev Ağaç Söğüt",
        "mobs_en": "Ghost Trees, Evil Tree Roots, Giant Tree Willow",
        "tips_tr": "Rüzgar Direnci ve Büyü Savunması tavsiye edilir. Kızıl Orman geçididir.",
        "tips_en": "Wind Resistance and Magic Defense recommended. Gateway to Red Forest.",
    },
    {
        "id": 16,
        "category": "LEVEL",
        "name_tr": "Kızıl Orman",
        "name_en": "Red Forest",
        "min_level": 75,
        "max_level": 85,
        "level_range": "Lv 75 - 85",
        "drops_tr": "Kırmızı Hayalet Dalı, 66 Zırhları (Çelikler), Ruh Taşı, Efsun",
        "drops_en": "Red Ghost Branch, Lv66 Black Steel Armors, Soul Stone, Enchant",
        "mobs_tr": "Kızıl Hayalet Söğüt, Kırmızı Kötü Ağaç, Dev Hayalet Ağaç",
        "mobs_en": "Red Ghost Willow, Red Evil Tree, Giant Ghost Tree",
        "tips_tr": "Siyah Çelik Zırhları ve Seviye 85-90 metin farmı için en verimli orman.",
        "tips_en": "Prime map for Black Steel armors and Lv85-90 metinstone farming.",
    },
    {
        "id": 17,
        "category": "LEVEL",
        "name_tr": "Sürgün Mağarası 1",
        "name_en": "Grotto of Exile 1",
        "min_level": 75,
        "max_level": 90,
        "level_range": "Lv 75 - 90",
        "drops_tr": "75 Seviye Silahları (Zehir, Kin, Çakram), Şimşek Tılsımı",
        "drops_en": "Lv75 Weapons (Poison Sword, Grudge Sword), Lightning Talisman",
        "mobs_tr": "Yeraltı Buz Adamı, Golemi, Setaou Savaşçısı, Setaou Avcısı",
        "mobs_en": "Underground Ice Man, Setaou Fighter, Setaou Hunter",
        "tips_tr": "Şimşek Direnci ve Şeytanlara Karşı Güç efsunları yüksek hasar sağlar.",
        "tips_en": "Lightning Resistance and Strong Against Devils grant maximum power.",
    },
    {
        "id": 18,
        "category": "LEVEL",
        "name_tr": "Sürgün Mağarası 2",
        "name_en": "Grotto of Exile 2",
        "min_level": 80,
        "max_level": 95,
        "level_range": "Lv 80 - 95",
        "drops_tr": "Kıvrık Anahtar, Zehir Kılıcı, Çelik Zırhlar, Ruh Taşı",
        "drops_en": "Twisted Key, Poison Sword, Steel Armors, Soul Stone",
        "mobs_tr": "Setaou Lideri, Setaou Komutanı, Setaou Yargıcı, General",
        "mobs_en": "Setaou Leader, Setaou Commander, Setaou Magistrate, General",
        "tips_tr": "Komutan ve Generallerden Beran Setaou zindanına giriş için Kıvrık Anahtar düşer.",
        "tips_en": "Generals and Commanders drop Twisted Keys for Dragon Lair.",
    },
    {
        "id": 19,
        "category": "LEVEL",
        "name_tr": "Ejderha Burnu",
        "name_en": "Cape Dragon Head",
        "min_level": 90,
        "max_level": 105,
        "level_range": "Lv 90 - 105",
        "drops_tr": "Triton Dönüşüm Malzemeleri, Seviye 90 Takıları, Titanyum Kalkan",
        "drops_en": "Triton Refine Items, Lv90 Accessories, Titanium Shield",
        "mobs_tr": "Triton Askeri, Mızrakçısı, Kemik Kıran, Triton Büyücüsü",
        "mobs_en": "Triton Soldier, Triton Spearman, Bone Crusher",
        "tips_tr": "Büyü Savunması ve Buz Direnci etkilidir. 90 seviye sonrası başlangıç kapısıdır.",
        "tips_en": "Magic Defense and Ice Resistance effective. Gateway to Yohara.",
    },
    {
        "id": 20,
        "category": "LEVEL",
        "name_tr": "Gautama Uçurumu",
        "name_en": "Dawn Mistwood",
        "min_level": 95,
        "max_level": 105,
        "level_range": "Lv 95 - 105",
        "drops_tr": "Aytaşı, Enerji Parçası, Titan Kalkanı, Zırh Geliştirme Eşyaları",
        "drops_en": "Moonstone, Energy Fragment, Titan Shield, Refine Mats",
        "mobs_tr": "Lemur Askeri, Lemur Reisi, Akrep Okçuları",
        "mobs_en": "Lemur Soldier, Lemur Chief, Scorpion Archers",
        "tips_tr": "Toprak Direnci ve Şeytan efsunları yüksek katkı sağlar.",
        "tips_en": "Earth Resistance and Devil bonuses provide great survival.",
    },
    {
        "id": 21,
        "category": "LEVEL",
        "name_tr": "Yıldırım Dağları",
        "name_en": "Bay Black Sand",
        "min_level": 95,
        "max_level": 105,
        "level_range": "Lv 95 - 105",
        "drops_tr": "Gök Ruhu, Şimşek Taşı, 100 Seviye Kaskları, Aytaşı",
        "drops_en": "Sky Spirit, Lightning Stone, Lv100 Helmets, Moonstone",
        "mobs_tr": "Kiklop Büyücüsü, Kiklop Generali, Dev Savaşçı",
        "mobs_en": "Cyclops Mage, Cyclops General, Giant Warrior",
        "tips_tr": "Şimşek Direnci gereklidir. Yüksek cana sahip elit moblar içerir.",
        "tips_en": "Lightning Resistance required. Contains high-health elite mobs.",
    },
    {
        "id": 22,
        "category": "LEVEL",
        "name_tr": "Nefrit Körfezi",
        "name_en": "Mt. Thunder",
        "min_level": 100,
        "max_level": 120,
        "level_range": "Lv 100 - 120",
        "drops_tr": "Mithril, Zodyak Malzemeleri, 105 Seviye Zırh ve Silah Dönüşümü",
        "drops_en": "Mithril, Zodiac Crafting, Lv105 Equipment Refinement",
        "mobs_tr": "Gnol Savaşçısı, Gnol Okçusu, Yengeç Canavarı",
        "mobs_en": "Gnoll Fighter, Gnoll Archer, Crab Monster",
        "tips_tr": "Karanlık ve Ateş Direnci dengeli olmalıdır.",
        "tips_en": "Balanced Dark and Fire Resistance required.",
    },
    {
        "id": 23,
        "category": "LEVEL",
        "name_tr": "Yüksek Seviye Harita (Paragon)",
        "name_en": "High Level Realm (Paragon)",
        "min_level": 105,
        "max_level": 300,
        "level_range": "Lv 105 - 300",
        "drops_tr": "Paragon Parşömeni, Mühür Tozu, Kadim Ruh Kristalleri, K17 Taşları",
        "drops_en": "Paragon Scroll, Seal Dust, Ancient Soul Crystals, K17 Stones",
        "mobs_tr": "Kadim Gözcüler, Paragon Şampiyonları, Yüksek Kademe Canavarlar",
        "mobs_en": "Ancient Watchers, Paragon Champions, High Tier Mobs",
        "tips_tr": "Mühür kombinasyonları ve alternatif beceri güçlendirmeleri ile kasılınız.",
        "tips_en": "Utilize Seal combinations and alternative arts for high clearing pace.",
    },

    # --- FARM ALANLARI (FARMING) ---
    {
        "id": 2,
        "category": "FARM",
        "name_tr": "Dolunay & KDP Farm Alanı (2. Köy)",
        "name_en": "Full Moon & Blade Farm (Village 2)",
        "min_level": 15,
        "max_level": 35,
        "level_range": "Lv 15 - 35",
        "drops_tr": "Dolunay Kılıcı, KDP, Geyik Boynuzu Yay, Antik Çan",
        "drops_en": "Full Moon Sword, Iron Blade, Horn Bow, Antique Bell",
        "mobs_tr": "Vahşi Uzman, Vahşi Okçu, Vahşi Piyade",
        "mobs_en": "Savage Specialist, Savage Archer, Savage Infantry",
        "tips_tr": "Seviye 30 ortalama hasarlı silahlarınızı burada temin edebilirsiniz.",
        "tips_en": "Acquire your Lv30 average damage weapons here.",
    },
    {
        "id": 11,
        "category": "FARM",
        "name_tr": "Metin & Ruh Taşı Farmı (Çöl)",
        "name_en": "Metinstone & Soul Farm (Desert)",
        "min_level": 40,
        "max_level": 60,
        "level_range": "Lv 40 - 60",
        "drops_tr": "Ruh Taşı, Efsun Nesnesi, Arttırma Kağıdı, Beceri Kitapları",
        "drops_en": "Soul Stone, Enchant Item, Reinforce Item, Skill Books",
        "mobs_tr": "Gölge Metini (Lv 45), Dayanıklılık Metini (Lv 50)",
        "mobs_en": "Metin of Shadow (Lv45), Metin of Toughness (Lv50)",
        "tips_tr": "Hızlı metin turu için bineğinizle vaha etrafını tarayınız.",
        "tips_en": "Scout the oasis ring for quick metinstone respawns.",
    },
    {
        "id": 16,
        "category": "FARM",
        "name_tr": "Efsun & Kutsama Farmı (Kızıl Orman)",
        "name_en": "Enchant & Blessing Farm (Red Forest)",
        "min_level": 75,
        "max_level": 90,
        "level_range": "Lv 75 - 90",
        "drops_tr": "Efsun Nesnesi x5, Kutsama Kağıdı, Ruh Taşı, Seviye 66 Çelikleri",
        "drops_en": "Enchant Item x5, Blessing Scroll, Soul Stone, Black Steels",
        "mobs_tr": "Jeon-Un Metini (Lv 90), Tu-Young Metini (Lv 85)",
        "mobs_en": "Metin of Jeon-Un (Lv90), Metin of Tu-Young (Lv85)",
        "tips_tr": "Ormanın sonundaki Jeon-Un metinleri zengin efsun ve çelik zırh kaynağıdır.",
        "tips_en": "Jeon-Un metinstones at the forest end drop enchants and steels.",
    },

    # --- ZİNDANLAR (DUNGEONS) ---
    {
        "id": 30,
        "category": "DUNGEON",
        "name_tr": "Şeytan Kulesi (Kule Katları)",
        "name_en": "Demon Tower",
        "min_level": 40,
        "max_level": 95,
        "level_range": "Lv 40+",
        "drops_tr": "Azrail Sandığı, Kule Demircisi (Masrafsız Yükseltme), Ruh Taşı",
        "drops_en": "Reaper Chest, Tower Blacksmith (Free Upgrades), Soul Stone",
        "mobs_tr": "Kibirli Şeytan Kralı, Azrail, Şeytan Askerleri",
        "mobs_en": "Proud Demon King, Death Reaper, Demon Soldiers",
        "tips_tr": "Ölümsüzlere Karşı Güç ve Karanlık Direnci kulede hayati önem taşır.",
        "tips_en": "Strong Against Undead and Darkness Resistance are vital.",
    },
    {
        "id": 31,
        "category": "DUNGEON",
        "name_tr": "Örümcek Zindanı 2 (SD2)",
        "name_en": "Spider Dungeon 2",
        "min_level": 50,
        "max_level": 75,
        "level_range": "Lv 50+",
        "drops_tr": "Giriş Bileti ile açılır, Seviye 50-65 arası hızlı EXP ve Yang",
        "drops_en": "Fast Lv50-65 EXP & Yang rush with Passage Ticket",
        "mobs_tr": "Pençe Örümcekleri, Zehirli Asker Örümcekler",
        "mobs_en": "Claw Spiders, Poison Soldier Spiders",
        "tips_tr": "Yoğun canavar çekimleri için Cesaret Pelerini kullanınız.",
        "tips_en": "Use Bravery Capes for massive group pulls.",
    },
    {
        "id": 32,
        "category": "DUNGEON",
        "name_tr": "Örümcek Zindanı 3 & Barones",
        "name_en": "Spider Dungeon 3 & Baroness",
        "min_level": 70,
        "max_level": 85,
        "level_range": "Lv 70+",
        "drops_tr": "Örümcek Barones Sandığı, Titan Kalkanı, Dönüşüm Malzemeleri",
        "drops_en": "Spider Baroness Chest, Titan Shield, Refinement Materials",
        "mobs_tr": "Örümcek Barones, Örümcek Baronu, Çöl Kraliçesi",
        "mobs_en": "Spider Baroness, Spider Baron, Desert Queen",
        "tips_tr": "Zehir Direnci ve Hayvanlara Karşı Güç efsunları gereklidir.",
        "tips_en": "Poison Resistance and Strong Against Animals required.",
    },
    {
        "id": 33,
        "category": "DUNGEON",
        "name_tr": "Şeytan Katakombu",
        "name_en": "Devil's Catacomb",
        "min_level": 75,
        "max_level": 95,
        "level_range": "Lv 75+",
        "drops_tr": "Dr. House Sandığı, Titan Kalkanı, Ruh Kristalleri",
        "drops_en": "Dr. House Chest, Titan Shield, Soul Crystals",
        "mobs_tr": "Tartaros, Kharon, Dr. House (Katakomb Bossu)",
        "mobs_en": "Tartaros, Kharon, Dr. House (Catacomb Boss)",
        "tips_tr": "Karanlık Direnci ve Ölümsüz efsunları ile donanın.",
        "tips_en": "Equip Darkness Resistance and Undead bonuses.",
    },
    {
        "id": 34,
        "category": "DUNGEON",
        "name_tr": "Kristal Oda (Beran-Setaou)",
        "name_en": "Dragon Lair (Beran-Setaou)",
        "min_level": 85,
        "max_level": 105,
        "level_range": "Lv 85+",
        "drops_tr": "Mavi Ejderha Sandığı, Pençe, Pul, Ejderha Kaskları, Ruh Taşı",
        "drops_en": "Blue Dragon Chest, Dragon Scale, Dragon Claw, Dragon Helmets",
        "mobs_tr": "Beran-Setaou (Mavi Ejderha), Setaou Muhafızları",
        "mobs_en": "Beran-Setaou (Blue Dragon), Setaou Guardians",
        "tips_tr": "Şimşek Direnci ve Şeytanlara Karşı Güç. Girişte 3x Kıvrık Anahtar istenir.",
        "tips_en": "Lightning Resistance and Devils. Requires 3x Twisted Key.",
    },

    # --- ÖZEL ALANLAR (SPECIAL) ---
    {
        "id": 40,
        "category": "SPECIAL",
        "name_tr": "Geliştirici Test Laboratuvarı",
        "name_en": "Dev Test Lab",
        "min_level": 1,
        "max_level": 300,
        "level_range": "Lv 1+",
        "drops_tr": "Antrenman kuklaları, DPS ölçümü, beceri test ortamı",
        "drops_en": "Training dummies, DPS measurement, sandbox test environment",
        "mobs_tr": "Dayanıklı Kuklalar, Boss Simülatörleri",
        "mobs_en": "Training Dummies, Boss Simulators",
        "tips_tr": "Hasarınızı, DPS'inizi ve build kombinasyonlarınızı güvenle deneyin.",
        "tips_en": "Safely test your damage, DPS, and build variations here.",
    },
    {
        "id": 41,
        "category": "SPECIAL",
        "name_tr": "OX Bilgi Yarışması Alanı",
        "name_en": "OX Event Arena",
        "min_level": 1,
        "max_level": 300,
        "level_range": "Lv 1+",
        "drops_tr": "Kozmetik ödüller, unvanlar, etkinlik sandıkları",
        "drops_en": "Cosmetic rewards, titles, special event gift boxes",
        "mobs_tr": "Uriel, Yarışma Çiçekleri",
        "mobs_en": "Uriel, Event Flowers",
        "tips_tr": "O / X sorularını doğru cevaplayarak son kalan yarışmacı olun.",
        "tips_en": "Answer trivia questions correctly to be the last survivor.",
    },
]


class ExplorationMapWindow(ui.BoardWithTitleBar):
    WIDTH = 750
    HEIGHT = 520
    ITEMS_PER_PAGE = 5

    def __init__(self, interface=None):
        ui.BoardWithTitleBar.__init__(self)
        self.interface = interface
        self.language = "en" if app.GetLocalePath().replace("\\", "/").rstrip("/").endswith("/en") else "tr"
        self.selectedCategory = "LEVEL"
        self.searchQuery = ""
        self.pageIndex = 0
        self.selectedZoneId = 10
        self.filteredZones = []
        self.children = []
        self.tabButtons = {}

        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName(self.Text("Keşif Haritası ve Hızlı Işınlanma (F5)", "Exploration & Warp Map (F5)"))
        self.SetCloseEvent(self.Close)

        self._BuildUI()
        self._FilterZones()
        self._RenderList()
        self._RenderDetails()
        self.Hide()

    def Text(self, tr, en):
        return tr if self.language == "tr" else en

    def _BuildUI(self):
        # 1. Top Search Bar & Label
        searchLabel = ui.TextLine()
        searchLabel.SetParent(self)
        searchLabel.SetPosition(20, 38)
        searchLabel.SetText(self.Text("Harita / Seviye Ara:", "Search Map / Level:"))
        searchLabel.SetPackedFontColor(0xFF89929F)
        searchLabel.Show()
        self.children.append(searchLabel)

        searchBarBox = ui.Bar()
        searchBarBox.SetParent(self)
        searchBarBox.SetPosition(150, 34)
        searchBarBox.SetSize(220, 24)
        searchBarBox.SetColor(0xFF111722)
        searchBarBox.Show()
        self.children.append(searchBarBox)

        self.searchEdit = ui.EditLine()
        self.searchEdit.SetParent(searchBarBox)
        self.searchEdit.SetPosition(6, 4)
        self.searchEdit.SetSize(208, 18)
        self.searchEdit.SetMax(24)
        self.searchEdit.SetText("")
        self.searchEdit.SetReturnEvent(self._OnSearchReturn)
        self.searchEdit.Show()
        self.children.append(self.searchEdit)

        clearBtn = uimodern.CreateButton("secondary", "compact")
        clearBtn.SetParent(self)
        clearBtn.SetPosition(376, 34)
        clearBtn.SetText(self.Text("Temizle", "Clear"))
        clearBtn.SetEvent(self._OnClearSearch)
        clearBtn.Show()
        self.children.append(clearBtn)

        # 2. Category Tabs (Horizontally aligned)
        tabX = 20
        tabY = 66
        for catKey, trName, enName in MAP_CATEGORIES:
            btn = uimodern.CreateButton("secondary", "tab")
            btn.SetParent(self)
            btn.SetPosition(tabX, tabY)
            btn.SetText(self.Text(trName, enName))
            btn.SetEvent(lambda k=catKey: self._SelectCategory(k))
            btn.Show()
            self.tabButtons[catKey] = btn
            self.children.append(btn)
            tabX += 140

        # 3. Left Panel (Zone List Background)
        listBack = ui.Bar()
        listBack.SetParent(self)
        listBack.SetPosition(20, 102)
        listBack.SetSize(360, 360)
        listBack.SetColor(0xFF151B24)
        listBack.Show()
        self.children.append(listBack)
        self.listBack = listBack

        # Pagination Buttons
        prevBtn = uimodern.CreateButton("secondary", "compact")
        prevBtn.SetParent(self)
        prevBtn.SetPosition(20, 470)
        prevBtn.SetText(self.Text("◀ Önceki", "◀ Prev"))
        prevBtn.SetEvent(self._OnPrevPage)
        prevBtn.Show()
        self.children.append(prevBtn)

        self.pageIndicator = ui.TextLine()
        self.pageIndicator.SetParent(self)
        self.pageIndicator.SetPosition(170, 476)
        self.pageIndicator.SetText("1 / 1")
        self.pageIndicator.SetPackedFontColor(0xFF89929F)
        self.pageIndicator.Show()
        self.children.append(self.pageIndicator)

        nextBtn = uimodern.CreateButton("secondary", "compact")
        nextBtn.SetParent(self)
        nextBtn.SetPosition(280, 470)
        nextBtn.SetText(self.Text("Sonraki ▶", "Next ▶"))
        nextBtn.SetEvent(self._OnNextPage)
        nextBtn.Show()
        self.children.append(nextBtn)

        # 4. Right Panel (Zone Details Background)
        detailBack = ui.Bar()
        detailBack.SetParent(self)
        detailBack.SetPosition(390, 102)
        detailBack.SetSize(340, 400)
        detailBack.SetColor(0xFF18202C)
        detailBack.Show()
        self.children.append(detailBack)
        self.detailBack = detailBack

        self.cardButtons = []
        self.detailWidgets = []

    def _SelectCategory(self, categoryKey):
        self.selectedCategory = categoryKey
        self.pageIndex = 0
        self._FilterZones()
        if self.filteredZones:
            self.selectedZoneId = self.filteredZones[0]["id"]
        self._RenderList()
        self._RenderDetails()

    def _OnClearSearch(self):
        self.searchEdit.SetText("")
        self.searchQuery = ""
        self.pageIndex = 0
        self._FilterZones()
        self._RenderList()
        self._RenderDetails()

    def _OnSearchReturn(self):
        self.searchQuery = self.searchEdit.GetText().strip().lower()
        self.pageIndex = 0
        self._FilterZones()
        if self.filteredZones:
            self.selectedZoneId = self.filteredZones[0]["id"]
        self._RenderList()
        self._RenderDetails()

    def _FilterZones(self):
        query = self.searchEdit.GetText().strip().lower()
        results = []
        for zone in EXPLORATION_ZONES:
            if not query and self.selectedCategory:
                if zone["category"] != self.selectedCategory:
                    continue
            if query:
                haystack = (
                    zone["name_tr"] + " " + zone["name_en"] + " " +
                    zone["level_range"] + " " + zone["drops_tr"] + " " +
                    zone["mobs_tr"]
                ).lower()
                if query not in haystack:
                    continue
            results.append(zone)
        self.filteredZones = results

    def _OnPrevPage(self):
        if self.pageIndex > 0:
            self.pageIndex -= 1
            self._RenderList()

    def _OnNextPage(self):
        maxPages = max(1, (len(self.filteredZones) + self.ITEMS_PER_PAGE - 1) // self.ITEMS_PER_PAGE)
        if self.pageIndex + 1 < maxPages:
            self.pageIndex += 1
            self._RenderList()

    def _RenderList(self):
        # Update tab visual highlights
        for catKey, btn in self.tabButtons.items():
            btn.SetSelected(catKey == self.selectedCategory and not self.searchEdit.GetText().strip())

        # Clear old cards
        for card in self.cardButtons:
            card.Hide()
        self.cardButtons = []

        totalItems = len(self.filteredZones)
        maxPages = max(1, (totalItems + self.ITEMS_PER_PAGE - 1) // self.ITEMS_PER_PAGE)
        self.pageIndicator.SetText(f"{self.pageIndex + 1} / {maxPages}")

        startIndex = self.pageIndex * self.ITEMS_PER_PAGE
        pageItems = self.filteredZones[startIndex : startIndex + self.ITEMS_PER_PAGE]

        cardY = 6
        currentLvl = player.GetStatus(player.LEVEL)

        for zone in pageItems:
            cardBox = ui.Bar()
            cardBox.SetParent(self.listBack)
            cardBox.SetPosition(6, cardY)
            cardBox.SetSize(348, 64)
            isSelected = (zone["id"] == self.selectedZoneId)
            cardBox.SetColor(0xFF242F3E if isSelected else 0xFF1C2430)
            cardBox.Show()
            self.cardButtons.append(cardBox)

            # Name Text
            nameText = ui.TextLine()
            nameText.SetParent(cardBox)
            nameText.SetPosition(12, 10)
            nameText.SetText(self.Text(zone["name_tr"], zone["name_en"]))
            nameText.SetPackedFontColor(0xFFFFFFFF if isSelected else 0xFFE2E8F0)
            nameText.Show()
            self.cardButtons.append(nameText)

            # Level Badge
            eligible = (currentLvl >= zone["min_level"])
            badge = ui.TextLine()
            badge.SetParent(cardBox)
            badge.SetPosition(260, 10)
            badge.SetText(f"[{zone['level_range']}]")
            badge.SetPackedFontColor(0xFF7AE582 if eligible else 0xFFFFAAA6)
            badge.Show()
            self.cardButtons.append(badge)

            # Sub-desc
            descText = ui.TextLine()
            descText.SetParent(cardBox)
            descText.SetPosition(12, 34)
            shortDesc = self.Text(zone["mobs_tr"], zone["mobs_en"])
            if len(shortDesc) > 38:
                shortDesc = shortDesc[:35] + "..."
            descText.SetText(shortDesc)
            descText.SetPackedFontColor(0xFF94A3B8)
            descText.Show()
            self.cardButtons.append(descText)

            # Click selection button over card
            btn = ui.Button()
            btn.SetParent(cardBox)
            btn.SetPosition(0, 0)
            btn.SetSize(348, 64)
            btn.SetEvent(lambda z=zone["id"]: self._OnSelectZone(z))
            btn.Show()
            self.cardButtons.append(btn)

            cardY += 70

    def _OnSelectZone(self, zoneId):
        self.selectedZoneId = zoneId
        self._RenderList()
        self._RenderDetails()

    def _RenderDetails(self):
        for widget in self.detailWidgets:
            widget.Hide()
        self.detailWidgets = []

        curZone = None
        for z in EXPLORATION_ZONES:
            if z["id"] == self.selectedZoneId:
                curZone = z
                break
        if not curZone:
            return

        currentLvl = player.GetStatus(player.LEVEL)
        eligible = (currentLvl >= curZone["min_level"])

        # 1. Header Title
        title = ui.TextLine()
        title.SetParent(self.detailBack)
        title.SetPosition(16, 16)
        title.SetText(self.Text(curZone["name_tr"], curZone["name_en"]))
        title.SetPackedFontColor(0xFFF8FAFC)
        title.Show()
        self.detailWidgets.append(title)

        # 2. Level Requirement / Range Banner
        rangeBadge = ui.TextLine()
        rangeBadge.SetParent(self.detailBack)
        rangeBadge.SetPosition(16, 42)
        rangeBadge.SetText(self.Text(f"Seviye Tavsiyesi: {curZone['level_range']}", f"Recommended Level: {curZone['level_range']}"))
        rangeBadge.SetPackedFontColor(0xFF7AE582 if eligible else 0xFFFFAAA6)
        rangeBadge.Show()
        self.detailWidgets.append(rangeBadge)

        # 3. Status indicator
        statusBox = ui.Bar()
        statusBox.SetParent(self.detailBack)
        statusBox.SetPosition(16, 68)
        statusBox.SetSize(308, 26)
        statusBox.SetColor(0xFF132A13 if eligible else 0xFF3D0C11)
        statusBox.Show()
        self.detailWidgets.append(statusBox)

        statusText = ui.TextLine()
        statusText.SetParent(statusBox)
        statusText.SetPosition(10, 5)
        if eligible:
            statusMsg = self.Text("✔ Giriş Koşulları Karşılanıyor (Işınlanabilir)", "✔ Requirements Met (Ready to Warp)")
        else:
            diff = curZone["min_level"] - currentLvl
            statusMsg = self.Text(f"✖ Seviye Yetersiz (+{diff} Seviye Gerekli)", f"✖ Level Requirement Not Met (+{diff} Lvl Required)")
        statusText.SetText(statusMsg)
        statusText.SetPackedFontColor(0xFF86EFAC if eligible else 0xFFFCA5A5)
        statusText.Show()
        self.detailWidgets.append(statusText)

        # 4. Details Sections:
        # A. Canavarlar (Mobs)
        mobTitle = ui.TextLine()
        mobTitle.SetParent(self.detailBack)
        mobTitle.SetPosition(16, 106)
        mobTitle.SetText(self.Text("Bölge Canavarları & Bosslar:", "Monsters & Bosses:"))
        mobTitle.SetPackedFontColor(0xFFD2B46E)
        mobTitle.Show()
        self.detailWidgets.append(mobTitle)

        mobText = ui.TextLine()
        mobText.SetParent(self.detailBack)
        mobText.SetPosition(16, 126)
        mobText.SetText(self.Text(curZone["mobs_tr"], curZone["mobs_en"]))
        mobText.SetPackedFontColor(0xFFCBD5E1)
        mobText.Show()
        self.detailWidgets.append(mobText)

        # B. Değerli Düşüşler (Drops)
        dropTitle = ui.TextLine()
        dropTitle.SetParent(self.detailBack)
        dropTitle.SetPosition(16, 160)
        dropTitle.SetText(self.Text("Anahtar Düşüşler & Ganimet:", "Key Drops & Loot:"))
        dropTitle.SetPackedFontColor(0xFFD2B46E)
        dropTitle.Show()
        self.detailWidgets.append(dropTitle)

        dropText = ui.TextLine()
        dropText.SetParent(self.detailBack)
        dropText.SetPosition(16, 180)
        dropText.SetText(self.Text(curZone["drops_tr"], curZone["drops_en"]))
        dropText.SetPackedFontColor(0xFFCBD5E1)
        dropText.Show()
        self.detailWidgets.append(dropText)

        # C. Strateji ve İpuçları (Tips)
        tipsTitle = ui.TextLine()
        tipsTitle.SetParent(self.detailBack)
        tipsTitle.SetPosition(16, 216)
        tipsTitle.SetText(self.Text("Strateji ve Öneriler:", "Strategy & Recommendations:"))
        tipsTitle.SetPackedFontColor(0xFF649FD9)
        tipsTitle.Show()
        self.detailWidgets.append(tipsTitle)

        tipsText = ui.TextLine()
        tipsText.SetParent(self.detailBack)
        tipsText.SetPosition(16, 236)
        tipsText.SetText(self.Text(curZone["tips_tr"], curZone["tips_en"]))
        tipsText.SetPackedFontColor(0xFF94A3B8)
        tipsText.Show()
        self.detailWidgets.append(tipsText)

        # 5. Direct Warp Button
        warpBtn = uimodern.CreateButton("primary" if eligible else "secondary", "large")
        warpBtn.SetParent(self.detailBack)
        warpBtn.SetPosition(55, 330)
        if eligible:
            warpBtn.SetText(self.Text("⚡ Şimdi Işınlan (Ücretsiz)", "⚡ Warp Now (Free)"))
            warpBtn.SetEvent(lambda z=curZone["id"]: self._OnWarp(z))
            warpBtn.Enable()
        else:
            warpBtn.SetText(self.Text("Seviye Yetersiz", "Level Too Low"))
            warpBtn.Disable()
        warpBtn.Show()
        self.detailWidgets.append(warpBtn)

    def _OnWarp(self, zoneId):
        snd.PlaySound("sound/ui/click.wav")
        net.SendChatPacket(f"/discovery_warp {zoneId}")
        self.Close()

    def Open(self):
        self._FilterZones()
        self._RenderList()
        self._RenderDetails()
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

    def OnPressExitKey(self):
        self.Close()
        return True

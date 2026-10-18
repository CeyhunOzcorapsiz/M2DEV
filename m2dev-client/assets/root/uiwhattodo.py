# -*- coding: utf-8 -*-
"""
uiwhattodo.py - "Ne Yapmalıyım?" İlerleme ve Yolculuk Rehberi Paneli (D4.3)
Oyuncunun mevcut seviyesine, biyolog ve ekipman durumuna göre en verimli kasılma,
farm, zindan ve güçlenme rotalarını sunan akıllı rehber paneli.
"""
import ui
import player
import net
import wndMgr
import chat

# zone_id is a server discovery_warp zone (cmd_general.cpp); level bands follow the monsters
# the server actually spawns there (mapinfodata). Only systems that exist are suggested.
LEVEL_ROUTES = [
    {
        "min_lvl": 1, "max_lvl": 20,
        "zone_id": 1, "zone_name": "1. Köy çevresi",
        "desc": "Kurtlar, ayılar ve kaplanlar (Sv. 3-21). Köy Gardiyanı başlangıç rehberini verir.",
        "farm": "Çırak setini kuşan; Görünüm Arşivi kuşandıklarını kaydeder.",
        "dungeon": "15. seviyeden sonra Kristal Savunması (Sistem Merkezi) açılır.",
        "tip": "Başarımlar unvan kazandırır; Sistem Merkezi > Unvanlar."
    },
    {
        "min_lvl": 20, "max_lvl": 35,
        "zone_id": 2, "zone_name": "2. Köy çevresi",
        "desc": "Yabani ve Siyah Rüzgar birlikleri (Sv. 26-35).",
        "farm": "Yükseltmede eşya kırılmaz; başarısız denemeler İlerleme Puanı verir.",
        "dungeon": "Maymun Zindanı Normal zorlukla başlar (F9 rehberi).",
        "tip": "Rota Sözleşmeleri (K) günlük hedef verir; kör çekiliş yoktur."
    },
    {
        "min_lvl": 35, "max_lvl": 50,
        "zone_id": 10, "zone_name": "Seungryong Vadisi",
        "desc": "Elit ork birlikleri (Sv. 34-48); Yongbi Çölü 39-50 aralığında ikinci seçenek.",
        "farm": "Mühür Kasası (U) ile ilk mühürlerini besle.",
        "dungeon": "Örümcek Zindanı (Sv. 50-56) ve Şeytan Kulesi girişleri NPC iledir.",
        "tip": "Parti kurunca ganimet kuralını lider seçer."
    },
    {
        "min_lvl": 50, "max_lvl": 65,
        "zone_id": 12, "zone_name": "Hwang Tapınağı / Sohan Dağı",
        "desc": "Hwang Tapınağı 53-59, Sohan Dağı 51-66 seviye canavarlar.",
        "farm": "Efsun İnceltme (P) bir satırı iyileştirir; değer düşmez.",
        "dungeon": "Şeytan Kulesi (Sv. 57-59) ve Örümcek Zindanı 2-3 (Sv. 60-68).",
        "tip": "Grup Bulucu ile kanalında zindan grubu kurabilirsin."
    },
    {
        "min_lvl": 65, "max_lvl": 80,
        "zone_id": 15, "zone_name": "Hayalet Orman / Doyyumhwan",
        "desc": "Hayalet Orman 67-71, Doyyumhwan 69-71, Kızıl Orman 76-82.",
        "farm": "Sezon Yolculuğu görevleri avlanırken kendiliğinden ilerler.",
        "dungeon": "Şeytan Katakombu (Sv. 79-82), giriş NPC'si ile.",
        "tip": "Etkinlik Takvimindeki bonus saatlerinde avlan."
    },
    {
        "min_lvl": 80, "max_lvl": 95,
        "zone_id": 16, "zone_name": "Kızıl Orman / Sürgün Mağarası",
        "desc": "Kızıl Orman 76-82; Sürgün Mağarası 1-2 Setaou birlikleri 81-95 (NPC ile giriş).",
        "farm": "Zindan zorluğunu Usta veya Efsane seçmek ödülü ve zorluğu artırır.",
        "dungeon": "Alev Zindanı (Sv. 97-100) ve Kar Zindanı sonraki hedeflerdir.",
        "tip": "DPS Ölçeri (Shift+F12) farklı dizilimleri karşılaştırmak için kullan."
    },
    {
        "min_lvl": 95, "max_lvl": 105,
        "zone_id": 19, "zone_name": "Ejderha Burnu / Şafak Sisi Ormanı / Yıldırım Dağı",
        "desc": "Ejderha Burnu 95-98, Kara Kum Körfezi 96-98, Şafak Sisi 98-101, Yıldırım Dağı 98-103.",
        "farm": "Mühürleri +5'e kadar besle; dizilimlerini kaydet.",
        "dungeon": "Alev ve Kar Zindanlarının Usta/Efsane zorlukları.",
        "tip": "Bilgi Yarışması Bilge unvanını verir."
    },
    {
        "min_lvl": 105, "max_lvl": 300,
        "zone_id": 21, "zone_name": "Yıldırım Dağı ve zorluk kademeleri",
        "desc": "Sunucudaki en güçlü av canavarları 98-105 seviyededir; ilerleme zorluk kademelerindedir.",
        "farm": "Kristal Savunması 105 üstünde Usta, 200 üstünde Efsane ölçeğiyle çalışır.",
        "dungeon": "Zindanların Efsane zorluğu ve Kadim Geçitler.",
        "tip": "Sezonun son kademesi sezon unvanını verir."
    },
]

class JourneyGuideWindow(ui.Window):
    def __init__(self, interface=None):
        ui.Window.__init__(self)
        self.interface = interface
        self.__BuildUI()

    def __del__(self):
        ui.Window.__del__(self)

    def Destroy(self):
        self.Hide()

    def __BuildUI(self):
        WIDTH = 620
        HEIGHT = 500
        self.SetSize(WIDTH, HEIGHT)
        self.SetPosition((wndMgr.GetScreenWidth() - WIDTH) // 2, (wndMgr.GetScreenHeight() - HEIGHT) // 2)
        self.AddFlag("movable")
        self.AddFlag("float")

        # Main Board
        self.board = ui.Bar()
        self.board.SetParent(self)
        self.board.SetPosition(0, 0)
        self.board.SetSize(WIDTH, HEIGHT)
        self.board.SetColor(0xF00D121B)
        self.board.Show()

        # Header Bar
        self.headerBar = ui.Bar()
        self.headerBar.SetParent(self)
        self.headerBar.SetPosition(2, 2)
        self.headerBar.SetSize(WIDTH - 4, 36)
        self.headerBar.SetColor(0xCC1A233A)
        self.headerBar.Show()

        self.titleText = ui.TextLine()
        self.titleText.SetParent(self.headerBar)
        self.titleText.SetPosition(16, 9)
        self.titleText.SetText("YOLCULUK REHBERİ — NE YAPMALIYIM?")
        self.titleText.SetFontColor(0.95, 0.8, 0.3)
        self.titleText.Show()

        self.btnClose = ui.Button()
        self.btnClose.SetParent(self.headerBar)
        self.btnClose.SetPosition(WIDTH - 32, 9)
        self.btnClose.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
        self.btnClose.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
        self.btnClose.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
        self.btnClose.SetEvent(self.Close)
        self.btnClose.Show()

        # Player Status Strip
        self.statusStrip = ui.Bar()
        self.statusStrip.SetParent(self)
        self.statusStrip.SetPosition(12, 44)
        self.statusStrip.SetSize(WIDTH - 24, 36)
        self.statusStrip.SetColor(0x88182236)
        self.statusStrip.Show()

        self.statusText = ui.TextLine()
        self.statusText.SetParent(self.statusStrip)
        self.statusText.SetPosition(14, 10)
        self.statusText.SetText("Karakter Seviyesi: --")
        self.statusText.SetFontColor(0.8, 0.9, 1.0)
        self.statusText.Show()

        # Card 1: Leveling & Exp
        self.cardExp = ui.Bar()
        self.cardExp.SetParent(self)
        self.cardExp.SetPosition(12, 88)
        self.cardExp.SetSize(WIDTH - 24, 88)
        self.cardExp.SetColor(0x88141C2B)
        self.cardExp.Show()

        self.lblCardExpTitle = ui.TextLine()
        self.lblCardExpTitle.SetParent(self.cardExp)
        self.lblCardExpTitle.SetPosition(14, 8)
        self.lblCardExpTitle.SetText("EN VERİMLİ KASILMA ALANI")
        self.lblCardExpTitle.SetFontColor(0.4, 0.9, 0.5)
        self.lblCardExpTitle.Show()

        self.valCardExpZone = ui.TextLine()
        self.valCardExpZone.SetParent(self.cardExp)
        self.valCardExpZone.SetPosition(14, 28)
        self.valCardExpZone.SetText("Bölge Adı")
        self.valCardExpZone.SetFontColor(1.0, 1.0, 1.0)
        self.valCardExpZone.Show()

        self.valCardExpDesc = ui.TextLine()
        self.valCardExpDesc.SetParent(self.cardExp)
        self.valCardExpDesc.SetPosition(14, 48)
        self.valCardExpDesc.SetText("Açıklama...")
        self.valCardExpDesc.SetFontColor(0.7, 0.75, 0.85)
        self.valCardExpDesc.Show()

        self.btnWarpZone = ui.Button()
        self.btnWarpZone.SetParent(self.cardExp)
        self.btnWarpZone.SetPosition(WIDTH - 160, 26)
        self.btnWarpZone.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnWarpZone.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnWarpZone.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnWarpZone.SetText("Oraya Işınlan")
        self.btnWarpZone.SetEvent(self.__OnClickWarpToZone)
        self.btnWarpZone.Show()

        # Card 2: Gear & Power Up
        self.cardFarm = ui.Bar()
        self.cardFarm.SetParent(self)
        self.cardFarm.SetPosition(12, 184)
        self.cardFarm.SetSize(WIDTH - 24, 76)
        self.cardFarm.SetColor(0x88141C2B)
        self.cardFarm.Show()

        self.lblCardFarmTitle = ui.TextLine()
        self.lblCardFarmTitle.SetParent(self.cardFarm)
        self.lblCardFarmTitle.SetPosition(14, 8)
        self.lblCardFarmTitle.SetText("ÖNCELİKLİ GÜÇLENME & FARM HEDEFİ")
        self.lblCardFarmTitle.SetFontColor(1.0, 0.65, 0.3)
        self.lblCardFarmTitle.Show()

        self.valCardFarmDesc = ui.TextLine()
        self.valCardFarmDesc.SetParent(self.cardFarm)
        self.valCardFarmDesc.SetPosition(14, 32)
        self.valCardFarmDesc.SetText("Farm açıklaması...")
        self.valCardFarmDesc.SetFontColor(0.85, 0.85, 0.9)
        self.valCardFarmDesc.Show()

        # Card 3: Dungeon Target
        self.cardDungeon = ui.Bar()
        self.cardDungeon.SetParent(self)
        self.cardDungeon.SetPosition(12, 268)
        self.cardDungeon.SetSize(WIDTH - 24, 76)
        self.cardDungeon.SetColor(0x88141C2B)
        self.cardDungeon.Show()

        self.lblCardDungTitle = ui.TextLine()
        self.lblCardDungTitle.SetParent(self.cardDungeon)
        self.lblCardDungTitle.SetPosition(14, 8)
        self.lblCardDungTitle.SetText("ÖNERİLEN ZİNDAN & BOSS HEDEFİ")
        self.lblCardDungTitle.SetFontColor(0.4, 0.8, 1.0)
        self.lblCardDungTitle.Show()

        self.valCardDungDesc = ui.TextLine()
        self.valCardDungDesc.SetParent(self.cardDungeon)
        self.valCardDungDesc.SetPosition(14, 32)
        self.valCardDungDesc.SetText("Zindan açıklaması...")
        self.valCardDungDesc.SetFontColor(0.85, 0.85, 0.9)
        self.valCardDungDesc.Show()

        # Card 4: Tactical Tip
        self.cardTip = ui.Bar()
        self.cardTip.SetParent(self)
        self.cardTip.SetPosition(12, 352)
        self.cardTip.SetSize(WIDTH - 24, 76)
        self.cardTip.SetColor(0x88141C2B)
        self.cardTip.Show()

        self.lblCardTipTitle = ui.TextLine()
        self.lblCardTipTitle.SetParent(self.cardTip)
        self.lblCardTipTitle.SetPosition(14, 8)
        self.lblCardTipTitle.SetText("TAKTİKSEL TAVSİYE & İPUCU")
        self.lblCardTipTitle.SetFontColor(0.95, 0.85, 0.35)
        self.lblCardTipTitle.Show()

        self.valCardTipDesc = ui.TextLine()
        self.valCardTipDesc.SetParent(self.cardTip)
        self.valCardTipDesc.SetPosition(14, 32)
        self.valCardTipDesc.SetText("İpucu metni...")
        self.valCardTipDesc.SetFontColor(0.85, 0.85, 0.9)
        self.valCardTipDesc.Show()

        # Bottom Shortcut Bar
        self.btnOpenMap = ui.Button()
        self.btnOpenMap.SetParent(self)
        self.btnOpenMap.SetPosition(12, 444)
        self.btnOpenMap.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnOpenMap.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnOpenMap.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnOpenMap.SetText("Keşif Haritası (F5)")
        self.btnOpenMap.SetEvent(self.__OnClickOpenMap)
        self.btnOpenMap.Show()

        self.btnOpenBuild = ui.Button()
        self.btnOpenBuild.SetParent(self)
        self.btnOpenBuild.SetPosition(165, 444)
        self.btnOpenBuild.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnOpenBuild.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnOpenBuild.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnOpenBuild.SetText("Build Profilleri (B)")
        self.btnOpenBuild.SetEvent(self.__OnClickOpenBuild)
        self.btnOpenBuild.Show()

        self.btnOpenDPS = ui.Button()
        self.btnOpenDPS.SetParent(self)
        self.btnOpenDPS.SetPosition(318, 444)
        self.btnOpenDPS.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnOpenDPS.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnOpenDPS.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnOpenDPS.SetText("DPS Ölçer")
        self.btnOpenDPS.SetEvent(self.__OnClickOpenDPS)
        self.btnOpenDPS.Show()

        self.btnDismiss = ui.Button()
        self.btnDismiss.SetParent(self)
        self.btnDismiss.SetPosition(WIDTH - 145, 444)
        self.btnDismiss.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
        self.btnDismiss.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
        self.btnDismiss.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
        self.btnDismiss.SetText("Kapat")
        self.btnDismiss.SetEvent(self.Close)
        self.btnDismiss.Show()

        self.curZoneId = 1

    def Open(self):
        self.RefreshRecommendations()
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def RefreshRecommendations(self):
        lvl = player.GetStatus(player.LEVEL) if hasattr(player, "GetStatus") else 1
        name = player.GetName() if hasattr(player, "GetName") else "Karakter"

        self.statusText.SetText(f"Karakter: {name} | Seviye: {lvl} | Önerilen İlerleme Durumu: Güncel")

        # Find matching level route
        matched = LEVEL_ROUTES[0]
        for r in LEVEL_ROUTES:
            if r["min_lvl"] <= lvl <= r["max_lvl"]:
                matched = r
                break

        self.curZoneId = matched["zone_id"]
        self.valCardExpZone.SetText(f"{matched['zone_name']} (Seviye {matched['min_lvl']}-{matched['max_lvl']})")
        self.valCardExpDesc.SetText(matched["desc"])
        self.valCardFarmDesc.SetText(matched["farm"])
        self.valCardDungDesc.SetText(matched["dungeon"])
        self.valCardTipDesc.SetText(matched["tip"])

    def __OnClickWarpToZone(self):
        if self.curZoneId > 0:
            net.SendChatPacket(f"/discovery_warp {self.curZoneId}")
            chat.AppendChat(chat.CHAT_TYPE_INFO, f"[Rehber] Önerilen bölgeye ışınlanılıyor...")
            self.Close()

    def __OnClickOpenMap(self):
        if self.interface and hasattr(self.interface, "ToggleExplorationMapWindow"):
            self.interface.ToggleExplorationMapWindow()

    def __OnClickOpenBuild(self):
        if self.interface and hasattr(self.interface, "ToggleBuildProfilesWindow"):
            self.interface.ToggleBuildProfilesWindow()

    def __OnClickOpenDPS(self):
        if self.interface and hasattr(self.interface, "ToggleDPSMeterWindow"):
            self.interface.ToggleDPSMeterWindow()

    def OnPressEscapeKey(self):
        self.Close()
        return True

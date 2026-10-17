# -*- coding: utf-8 -*-
"""
uititlebadge.py - Unvan ve Rozet Sistemi (D2.1)
Karakterin kazandığı veya açtığı unvan ve rozetleri yönetmesini ve isim üstünde sergilemesini sağlayan prestij arayüzü.
"""
import ui
import player
import wndMgr
import chat
import os
import json

TITLE_CATALOGUE = [
    # PvE & Boss
    {
        "id": "dragon_slayer", "name": "Ejderha Katili", "badge": "🐉",
        "category": "PvE & Zindan", "color": 0xFFFFD700, "r": 1.0, "g": 0.84, "b": 0.0,
        "req_lvl": 75, "desc": "Beran-Setaou ve Kristal Oda ejderha zaferleri."
    },
    {
        "id": "death_conqueror", "name": "Azrail'in Sonu", "badge": "💀",
        "category": "PvE & Zindan", "color": 0xFFFF4444, "r": 1.0, "g": 0.27, "b": 0.27,
        "req_lvl": 75, "desc": "Şeytan Kulesi 9. Kat Azrail tırmanış zaferi."
    },
    {
        "id": "baroness_hunter", "name": "Barones Avcısı", "badge": "🕷️",
        "category": "PvE & Zindan", "color": 0xFFCC66FF, "r": 0.8, "g": 0.4, "b": 1.0,
        "req_lvl": 50, "desc": "Örümcek Zindanı Barones ininde kazanılan zafer."
    },
    {
        "id": "dungeon_master", "name": "Zindan Fatihi", "badge": "🏰",
        "category": "PvE & Zindan", "color": 0xFF66CCFF, "r": 0.4, "g": 0.8, "b": 1.0,
        "req_lvl": 60, "desc": "Tüm klasik ve kadim zindanları başarıyla tamamlama."
    },
    # Keşif & Seviye
    {
        "id": "ancient_explorer", "name": "Kadim Kaşif", "badge": "🧭",
        "category": "Keşif & Yolculuk", "color": 0xFF66FF99, "r": 0.4, "g": 1.0, "b": 0.6,
        "req_lvl": 1, "desc": "Keşif Haritasındaki tüm temel bölgeleri ziyaret etme."
    },
    {
        "id": "exile_wanderer", "name": "Sürgün Yolcusu", "badge": "⚡",
        "category": "Keşif & Yolculuk", "color": 0xFF55DDFF, "r": 0.33, "g": 0.86, "b": 1.0,
        "req_lvl": 75, "desc": "Sürgün Mağarasının derinliklerini keşfetme."
    },
    {
        "id": "grandmaster", "name": "Büyük Usta", "badge": "🌟",
        "category": "Keşif & Yolculuk", "color": 0xFFFFB300, "r": 1.0, "g": 0.7, "b": 0.0,
        "req_lvl": 90, "desc": "90. seviyeyi aşan kıdemli savaşçılar."
    },
    {
        "id": "star_champion", "name": "Yıldızların Efendisi", "badge": "✨",
        "category": "Keşif & Yolculuk", "color": 0xFFE066FF, "r": 0.88, "g": 0.4, "b": 1.0,
        "req_lvl": 105, "desc": "Paragon Yıldız Haritası ustalık kademeleri."
    },
    # Zanaat & Gelişim
    {
        "id": "master_biologist", "name": "Usta Biyolog", "badge": "🌿",
        "category": "Zanaat & Gelişim", "color": 0xFF44FF44, "r": 0.27, "g": 1.0, "b": 0.27,
        "req_lvl": 30, "desc": "Biyolog Chaegirab araştırmalarını eksiksiz yürütme."
    },
    {
        "id": "blacksmith_friend", "name": "Demirci Dostu", "badge": "🔨",
        "category": "Zanaat & Gelişim", "color": 0xFFFF8844, "r": 1.0, "g": 0.53, "b": 0.27,
        "req_lvl": 40, "desc": "+9 seviyesine ulaştırılan şanlı ekipmanlar."
    },
    {
        "id": "enchant_architect", "name": "Efsun Mimarı", "badge": "🔮",
        "category": "Zanaat & Gelişim", "color": 0xFF9966FF, "r": 0.6, "g": 0.4, "b": 1.0,
        "req_lvl": 50, "desc": "5 efsunlu mükemmel PvE dizilimleri tamamlama."
    },
    {
        "id": "alchemist", "name": "Kadim Simyager", "badge": "💎",
        "category": "Zanaat & Gelişim", "color": 0xFF00FFCC, "r": 0.0, "g": 1.0, "b": 0.8,
        "req_lvl": 65, "desc": "Mühür Kasası ve kadim ekol harmonisi ustası."
    },
    # Topluluk & Prestij
    {
        "id": "market_baron", "name": "Pazar Baronu", "badge": "💰",
        "category": "Topluluk", "color": 0xFFFFE066, "r": 1.0, "g": 0.88, "b": 0.4,
        "req_lvl": 30, "desc": "Pazar Aynası ve ticaret merkezinde aktif ticaret."
    },
    {
        "id": "generous_leader", "name": "Şanlı Lider", "badge": "👑",
        "category": "Topluluk", "color": 0xFFFFCC33, "r": 1.0, "g": 0.8, "b": 0.2,
        "req_lvl": 50, "desc": "Parti ve lonca kurucusu olan saygın liderler."
    },
]

CONFIG_FILE = "config/title_data.json"

def LoadActiveTitles():
    if not os.path.exists("config"):
        try:
            os.makedirs("config")
        except:
            pass
    if not os.path.exists(CONFIG_FILE):
        return {}
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def SaveActiveTitle(charName, titleId):
    data = LoadActiveTitles()
    if titleId:
        data[charName] = titleId
    else:
        if charName in data:
            del data[charName]
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except:
        pass

def GetActiveTitle(charName):
    data = LoadActiveTitles()
    titleId = data.get(charName)
    if not titleId:
        return None
    for t in TITLE_CATALOGUE:
        if t["id"] == titleId:
            return t
    return None

class TitleBadgeWindow(ui.Window):
    def __init__(self, interface=None):
        ui.Window.__init__(self)
        self.interface = interface
        self.selectedTitleIndex = 0
        self.filteredTitles = list(TITLE_CATALOGUE)
        self.selectedCategory = "Tümü"
        self.__BuildUI()

    def __del__(self):
        ui.Window.__del__(self)

    def Destroy(self):
        self.Hide()

    def __BuildUI(self):
        WIDTH = 580
        HEIGHT = 440
        self.SetSize(WIDTH, HEIGHT)
        self.SetPosition((wndMgr.GetScreenWidth() - WIDTH) // 2, (wndMgr.GetScreenHeight() - HEIGHT) // 2)
        self.AddFlag("movable")
        self.AddFlag("float")

        # Board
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
        self.headerBar.SetSize(WIDTH - 4, 34)
        self.headerBar.SetColor(0xCC1A233A)
        self.headerBar.Show()

        self.titleText = ui.TextLine()
        self.titleText.SetParent(self.headerBar)
        self.titleText.SetPosition(14, 8)
        self.titleText.SetText("UNVAN VE ROZET MERKEZİ")
        self.titleText.SetFontColor(0.95, 0.8, 0.25)
        self.titleText.Show()

        self.btnClose = ui.Button()
        self.btnClose.SetParent(self.headerBar)
        self.btnClose.SetPosition(WIDTH - 30, 8)
        self.btnClose.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
        self.btnClose.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
        self.btnClose.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
        self.btnClose.SetEvent(self.Close)
        self.btnClose.Show()

        # Category Buttons Strip
        self.catStrip = ui.Bar()
        self.catStrip.SetParent(self)
        self.catStrip.SetPosition(12, 42)
        self.catStrip.SetSize(WIDTH - 24, 30)
        self.catStrip.SetColor(0x88182236)
        self.catStrip.Show()

        self.categories = ["Tümü", "PvE & Zindan", "Keşif & Yolculuk", "Zanaat & Gelişim", "Topluluk"]
        self.catButtons = []
        for i, cat in enumerate(self.categories):
            btn = ui.Button()
            btn.SetParent(self.catStrip)
            btn.SetPosition(8 + (i * 108), 4)
            btn.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
            btn.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
            btn.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
            btn.SetText(cat)
            btn.SetEvent(lambda c=cat: self.__SelectCategory(c))
            btn.Show()
            self.catButtons.append(btn)

        # Left: Titles List Box
        self.listBox = ui.Bar()
        self.listBox.SetParent(self)
        self.listBox.SetPosition(12, 80)
        self.listBox.SetSize(280, 290)
        self.listBox.SetColor(0x88141C2B)
        self.listBox.Show()

        self.titleButtons = []
        for i in range(8):
            btn = ui.Button()
            btn.SetParent(self.listBox)
            btn.SetPosition(6, 6 + (i * 35))
            btn.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
            btn.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
            btn.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
            btn.SetText("")
            btn.SetEvent(lambda idx=i: self.__SelectTitleIndex(idx))
            btn.Hide()
            self.titleButtons.append(btn)

        # Right: Detail & Live Preview Card
        self.detailBox = ui.Bar()
        self.detailBox.SetParent(self)
        self.detailBox.SetPosition(302, 80)
        self.detailBox.SetSize(266, 290)
        self.detailBox.SetColor(0x88141C2B)
        self.detailBox.Show()

        self.lblPreviewHeader = ui.TextLine()
        self.lblPreviewHeader.SetParent(self.detailBox)
        self.lblPreviewHeader.SetPosition(14, 10)
        self.lblPreviewHeader.SetText("CANLI İSİM ÖNİZLEMESİ")
        self.lblPreviewHeader.SetFontColor(0.8, 0.85, 0.95)
        self.lblPreviewHeader.Show()

        # Visual preview pill
        self.previewPill = ui.Bar()
        self.previewPill.SetParent(self.detailBox)
        self.previewPill.SetPosition(12, 34)
        self.previewPill.SetSize(242, 44)
        self.previewPill.SetColor(0xCC0B1017)
        self.previewPill.Show()

        self.valPreview = ui.TextLine()
        self.valPreview.SetParent(self.previewPill)
        self.valPreview.SetPosition(12, 12)
        self.valPreview.SetText("[ 🌟 Unvan ] Karakter")
        self.valPreview.SetFontColor(1.0, 0.84, 0.0)
        self.valPreview.Show()

        # Requirements and info
        self.lblReq = ui.TextLine()
        self.lblReq.SetParent(self.detailBox)
        self.lblReq.SetPosition(14, 90)
        self.lblReq.SetText("Gereksinim:")
        self.lblReq.SetFontColor(0.65, 0.7, 0.8)
        self.lblReq.Show()

        self.valReq = ui.TextLine()
        self.valReq.SetParent(self.detailBox)
        self.valReq.SetPosition(14, 110)
        self.valReq.SetText("Seviye 75+...")
        self.valReq.SetFontColor(0.3, 0.9, 0.5)
        self.valReq.Show()

        self.lblDesc = ui.TextLine()
        self.lblDesc.SetParent(self.detailBox)
        self.lblDesc.SetPosition(14, 140)
        self.lblDesc.SetText("Başarım Hikayesi:")
        self.lblDesc.SetFontColor(0.65, 0.7, 0.8)
        self.lblDesc.Show()

        self.valDesc = ui.TextLine()
        self.valDesc.SetParent(self.detailBox)
        self.valDesc.SetPosition(14, 160)
        self.valDesc.SetText("Açıklama...")
        self.valDesc.SetFontColor(0.85, 0.85, 0.85)
        self.valDesc.Show()

        self.valStatus = ui.TextLine()
        self.valStatus.SetParent(self.detailBox)
        self.valStatus.SetPosition(14, 210)
        self.valStatus.SetText("Durum: KULLANILABİLİR")
        self.valStatus.SetFontColor(0.4, 1.0, 0.5)
        self.valStatus.Show()

        # Action Buttons
        self.btnEquip = ui.Button()
        self.btnEquip.SetParent(self.detailBox)
        self.btnEquip.SetPosition(12, 245)
        self.btnEquip.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnEquip.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnEquip.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnEquip.SetText("Unvanı Kuşan")
        self.btnEquip.SetEvent(self.__OnClickEquip)
        self.btnEquip.Show()

        self.btnUnequip = ui.Button()
        self.btnUnequip.SetParent(self.detailBox)
        self.btnUnequip.SetPosition(140, 245)
        self.btnUnequip.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
        self.btnUnequip.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
        self.btnUnequip.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
        self.btnUnequip.SetText("Kaldır")
        self.btnUnequip.SetEvent(self.__OnClickUnequip)
        self.btnUnequip.Show()

        # Footer Strip
        self.footerStrip = ui.Bar()
        self.footerStrip.SetParent(self)
        self.footerStrip.SetPosition(12, 380)
        self.footerStrip.SetSize(WIDTH - 24, 46)
        self.footerStrip.SetColor(0x88141C2B)
        self.footerStrip.Show()

        self.lblCurrentActive = ui.TextLine()
        self.lblCurrentActive.SetParent(self.footerStrip)
        self.lblCurrentActive.SetPosition(14, 14)
        self.lblCurrentActive.SetText("Aktif Unvan: Yok")
        self.lblCurrentActive.SetFontColor(0.95, 0.85, 0.4)
        self.lblCurrentActive.Show()

        self.btnDismiss = ui.Button()
        self.btnDismiss.SetParent(self.footerStrip)
        self.btnDismiss.SetPosition(WIDTH - 150, 10)
        self.btnDismiss.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnDismiss.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnDismiss.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnDismiss.SetText("Kapat")
        self.btnDismiss.SetEvent(self.Close)
        self.btnDismiss.Show()

    def Open(self):
        self.__RefreshTitles()
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def __SelectCategory(self, cat):
        self.selectedCategory = cat
        if cat == "Tümü":
            self.filteredTitles = list(TITLE_CATALOGUE)
        else:
            self.filteredTitles = [t for t in TITLE_CATALOGUE if t["category"] == cat]
        self.selectedTitleIndex = 0
        self.__RefreshTitles()

    def __SelectTitleIndex(self, idx):
        if idx < len(self.filteredTitles):
            self.selectedTitleIndex = idx
            self.__UpdateDetailCard()

    def __RefreshTitles(self):
        charLvl = player.GetStatus(player.LEVEL) if hasattr(player, "GetStatus") else 1
        charName = player.GetName() if hasattr(player, "GetName") else "Karakter"
        active = GetActiveTitle(charName)

        if active:
            self.lblCurrentActive.SetText(f"Aktif Unvan: {active['badge']} {active['name']}")
            self.lblCurrentActive.SetFontColor(active["r"], active["g"], active["b"])
        else:
            self.lblCurrentActive.SetText("Aktif Unvan: Yok (Standart İsim)")
            self.lblCurrentActive.SetFontColor(0.7, 0.7, 0.7)

        for i, btn in enumerate(self.titleButtons):
            if i < len(self.filteredTitles):
                t = self.filteredTitles[i]
                isUnlocked = charLvl >= t["req_lvl"]
                lockIcon = "✓ " if isUnlocked else "🔒 "
                btn.SetText(f"{lockIcon}{t['badge']} {t['name']}")
                btn.Show()
            else:
                btn.Hide()

        self.__UpdateDetailCard()

    def __UpdateDetailCard(self):
        if not self.filteredTitles:
            return

        idx = max(0, min(self.selectedTitleIndex, len(self.filteredTitles) - 1))
        t = self.filteredTitles[idx]
        charName = player.GetName() if hasattr(player, "GetName") else "Karakter"
        charLvl = player.GetStatus(player.LEVEL) if hasattr(player, "GetStatus") else 1

        self.valPreview.SetText(f"[ {t['badge']} {t['name']} ] {charName}")
        self.valPreview.SetFontColor(t["r"], t["g"], t["b"])

        self.valReq.SetText(f"Gerekli Seviye: {t['req_lvl']}+")
        self.valDesc.SetText(t["desc"])

        isUnlocked = charLvl >= t["req_lvl"]
        if isUnlocked:
            self.valStatus.SetText("Durum: KULLANILABİLİR (Açık)")
            self.valStatus.SetFontColor(0.3, 1.0, 0.4)
            self.btnEquip.Enable()
        else:
            self.valStatus.SetText(f"Durum: KİLİTLİ (Seviye {t['req_lvl']} Gerekir)")
            self.valStatus.SetFontColor(1.0, 0.35, 0.35)
            self.btnEquip.Disable()

    def __OnClickEquip(self):
        if not self.filteredTitles:
            return
        idx = max(0, min(self.selectedTitleIndex, len(self.filteredTitles) - 1))
        t = self.filteredTitles[idx]
        charName = player.GetName() if hasattr(player, "GetName") else "Karakter"

        SaveActiveTitle(charName, t["id"])
        chat.AppendChat(chat.CHAT_TYPE_INFO, f"[Unvan] '{t['badge']} {t['name']}' unvanı başarıyla kuşandı.")
        self.__RefreshTitles()

    def __OnClickUnequip(self):
        charName = player.GetName() if hasattr(player, "GetName") else "Karakter"
        SaveActiveTitle(charName, None)
        chat.AppendChat(chat.CHAT_TYPE_INFO, "[Unvan] Unvan kaldırıldı, varsayılan isim aktif.")
        self.__RefreshTitles()

    def OnPressEscapeKey(self):
        self.Close()
        return True

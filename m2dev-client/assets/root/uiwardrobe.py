# -*- coding: utf-8 -*-
"""
uiwardrobe.py — Gardırop ve Transmog Önizleme Penceresi (D5.1)
Hesap genelinde toplanabilir, denenebilir ve sergilenebilir kozmetik koleksiyon.
Tüm eşyalar tamamen kozmetiktir; kalıcı savaş gücü sağlamaz.
"""

import os
import json
import ui
import grp
import app
import chr
import chat
import player
import wndMgr
import localeInfo
import wardrobedata
from uimodern import ModernBoardWithTitleBar, ModernButton, ModernScrollbar, COLORS

CONFIG_FILE = "config/wardrobe_unlocked.json"
ACTIVE_CONFIG_FILE = "config/wardrobe_active.json"

DEFAULT_UNLOCKED = [1001, 2001, 3001, 4001, 5001]

class WardrobeWindow(ModernBoardWithTitleBar):
    WIDTH = 640
    HEIGHT = 480
    PAGE_SIZE = 7

    def __init__(self):
        ModernBoardWithTitleBar.__init__(self)
        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitle("Gardırop & Transmog Arşivi")

        self.currentCategory = wardrobedata.CAT_ALL
        self.searchQuery = ""
        self.selectedItem = None
        self.scrollPos = 0
        self.unlockedIds = set(DEFAULT_UNLOCKED)
        self.activeTransmogs = {}
        self.previewActive = False

        self.__LoadConfig()
        self.__BuildUI()
        self.__RefreshList()

    def __del__(self):
        ModernBoardWithTitleBar.__del__(self)

    def __LoadConfig(self):
        try:
            if not os.path.exists("config"):
                os.makedirs("config")
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    self.unlockedIds = set(data.get("unlocked", DEFAULT_UNLOCKED))
            else:
                self.__SaveConfig()

            if os.path.exists(ACTIVE_CONFIG_FILE):
                with open(ACTIVE_CONFIG_FILE, "r") as f:
                    self.activeTransmogs = json.load(f)
        except Exception:
            self.unlockedIds = set(DEFAULT_UNLOCKED)
            self.activeTransmogs = {}

    def __SaveConfig(self):
        try:
            if not os.path.exists("config"):
                os.makedirs("config")
            with open(CONFIG_FILE, "w") as f:
                json.dump({"unlocked": list(self.unlockedIds)}, f, indent=2)
            with open(ACTIVE_CONFIG_FILE, "w") as f:
                json.dump(self.activeTransmogs, f, indent=2)
        except Exception:
            pass

    def __BuildUI(self):
        # Header / Stats Bar
        self.statsBar = ui.Bar()
        self.statsBar.SetParent(self)
        self.statsBar.SetPosition(16, 36)
        self.statsBar.SetSize(self.WIDTH - 32, 28)
        self.statsBar.SetColor(0x33101826)
        self.statsBar.Show()

        self.statsText = ui.TextLine()
        self.statsText.SetParent(self.statsBar)
        self.statsText.SetPosition(10, 6)
        self.statsText.SetText("Koleksiyon İlerlemesi: 0 / 0 (%0)")
        self.statsText.Show()

        # Category Tabs
        self.catButtons = []
        categories = [
            (wardrobedata.CAT_ALL, "Tümü"),
            (wardrobedata.CAT_COSTUME, "Kostüm"),
            (wardrobedata.CAT_HAIR, "Saç"),
            (wardrobedata.CAT_WEAPON, "Silah"),
            (wardrobedata.CAT_MOUNT, "Binek"),
            (wardrobedata.CAT_AURA, "Aura"),
        ]
        btnWidth = 98
        btnHeight = 24
        startX = 16
        startY = 70
        for i, (catId, label) in enumerate(categories):
            btn = ModernButton()
            btn.SetParent(self)
            btn.SetPosition(startX + i * (btnWidth + 4), startY)
            btn.SetSize(btnWidth, btnHeight)
            btn.SetText(label)
            btn.SetEvent(lambda cid=catId: self.__SelectCategory(cid))
            btn.Show()
            self.catButtons.append((catId, btn))

        # Search Bar
        searchBox = ui.Bar()
        searchBox.SetParent(self)
        searchBox.SetPosition(16, 102)
        searchBox.SetSize(280, 24)
        searchBox.SetColor(0x4408101a)
        searchBox.Show()
        self.searchBox = searchBox

        searchLbl = ui.TextLine()
        searchLbl.SetParent(searchBox)
        searchLbl.SetPosition(8, 4)
        searchLbl.SetText("Ara:")
        searchLbl.Show()

        editLine = ui.EditLine()
        editLine.SetParent(searchBox)
        editLine.SetPosition(40, 4)
        editLine.SetSize(230, 16)
        editLine.SetMax(32)
        editLine.SetEscapeEvent(ui.__mem_func__(self.Close))
        editLine.Show()
        self.editLine = editLine

        # Items List Panel (Left Side)
        self.listBoard = ui.Bar()
        self.listBoard.SetParent(self)
        self.listBoard.SetPosition(16, 132)
        self.listBoard.SetSize(310, 330)
        self.listBoard.SetColor(0x330d131f)
        self.listBoard.Show()

        # Item Rows
        self.itemRows = []
        for i in range(self.PAGE_SIZE):
            rowBar = ui.Bar()
            rowBar.SetParent(self.listBoard)
            rowBar.SetPosition(6, 6 + i * 46)
            rowBar.SetSize(284, 42)
            rowBar.SetColor(0x221c2538)
            rowBar.Show()

            nameText = ui.TextLine()
            nameText.SetParent(rowBar)
            nameText.SetPosition(8, 4)
            nameText.Show()

            metaText = ui.TextLine()
            metaText.SetParent(rowBar)
            metaText.SetPosition(8, 22)
            metaText.Show()

            statusBadge = ui.TextLine()
            statusBadge.SetParent(rowBar)
            statusBadge.SetPosition(225, 12)
            statusBadge.Show()

            rowBtn = ModernButton()
            rowBtn.SetParent(rowBar)
            rowBtn.SetPosition(0, 0)
            rowBtn.SetSize(284, 42)
            rowBtn.SetText("")
            rowBtn.SetEvent(lambda idx=i: self.__OnSelectRow(idx))
            rowBtn.Show()

            self.itemRows.append({
                "bar": rowBar,
                "name": nameText,
                "meta": metaText,
                "badge": statusBadge,
                "btn": rowBtn,
                "item": None,
            })

        # Scrollbar
        self.scrollbar = ModernScrollbar()
        self.scrollbar.SetParent(self.listBoard)
        self.scrollbar.SetPosition(294, 6)
        self.scrollbar.SetScrollBarSize(318)
        self.scrollbar.SetScrollEvent(ui.__mem_func__(self.__OnScroll))
        self.scrollbar.Show()

        # Inspection / Details Card (Right Side)
        self.cardBoard = ui.Bar()
        self.cardBoard.SetParent(self)
        self.cardBoard.SetPosition(336, 102)
        self.cardBoard.SetSize(288, 360)
        self.cardBoard.SetColor(0x440e1624)
        self.cardBoard.Show()

        self.cardTitle = ui.TextLine()
        self.cardTitle.SetParent(self.cardBoard)
        self.cardTitle.SetPosition(14, 12)
        self.cardTitle.Show()

        self.cardRarity = ui.TextLine()
        self.cardRarity.SetParent(self.cardBoard)
        self.cardRarity.SetPosition(14, 34)
        self.cardRarity.Show()

        self.cardCategory = ui.TextLine()
        self.cardCategory.SetParent(self.cardBoard)
        self.cardCategory.SetPosition(14, 54)
        self.cardCategory.Show()

        # Desc box
        descBox = ui.Bar()
        descBox.SetParent(self.cardBoard)
        descBox.SetPosition(14, 80)
        descBox.SetSize(260, 80)
        descBox.SetColor(0x33000000)
        descBox.Show()

        self.cardDesc = ui.TextLine()
        self.cardDesc.SetParent(descBox)
        self.cardDesc.SetPosition(8, 8)
        self.cardDesc.Show()

        self.cardDesc2 = ui.TextLine()
        self.cardDesc2.SetParent(descBox)
        self.cardDesc2.SetPosition(8, 28)
        self.cardDesc2.Show()

        self.cardDesc3 = ui.TextLine()
        self.cardDesc3.SetParent(descBox)
        self.cardDesc3.SetPosition(8, 48)
        self.cardDesc3.Show()

        # Source Box
        srcBox = ui.Bar()
        srcBox.SetParent(self.cardBoard)
        srcBox.SetPosition(14, 168)
        srcBox.SetSize(260, 52)
        srcBox.SetColor(0x33142236)
        srcBox.Show()

        srcTitle = ui.TextLine()
        srcTitle.SetParent(srcBox)
        srcTitle.SetPosition(8, 6)
        srcTitle.SetText("Kazanım Yolu / Kaynak:")
        srcTitle.Show()

        self.cardSource = ui.TextLine()
        self.cardSource.SetParent(srcBox)
        self.cardSource.SetPosition(8, 26)
        self.cardSource.Show()

        # Status text
        self.cardStatus = ui.TextLine()
        self.cardStatus.SetParent(self.cardBoard)
        self.cardStatus.SetPosition(14, 230)
        self.cardStatus.Show()

        # Action Buttons
        self.btnTryOn = ModernButton()
        self.btnTryOn.SetParent(self.cardBoard)
        self.btnTryOn.SetPosition(14, 260)
        self.btnTryOn.SetSize(126, 28)
        self.btnTryOn.SetText("Önizle / Dene")
        self.btnTryOn.SetEvent(ui.__mem_func__(self.__OnTryOn))
        self.btnTryOn.Show()

        self.btnReset = ModernButton()
        self.btnReset.SetParent(self.cardBoard)
        self.btnReset.SetPosition(148, 260)
        self.btnReset.SetSize(126, 28)
        self.btnReset.SetText("Görünümü Sıfırla")
        self.btnReset.SetEvent(ui.__mem_func__(self.__OnResetPreview))
        self.btnReset.Show()

        self.btnApply = ModernButton()
        self.btnApply.SetParent(self.cardBoard)
        self.btnApply.SetPosition(14, 296)
        self.btnApply.SetSize(260, 30)
        self.btnApply.SetText("Transmog Olarak Uygula")
        self.btnApply.SetEvent(ui.__mem_func__(self.__OnApplyTransmog))
        self.btnApply.Show()

        self.unlockNote = ui.TextLine()
        self.unlockNote.SetParent(self.cardBoard)
        self.unlockNote.SetPosition(14, 334)
        self.unlockNote.SetText("* Önizleme anlıktır; karakterine zarar vermez.")
        self.unlockNote.Show()

    def __SelectCategory(self, catId):
        self.currentCategory = catId
        self.scrollPos = 0
        self.scrollbar.SetPos(0.0)
        self.__RefreshList()

    def __OnScroll(self):
        pos = self.scrollbar.GetPos()
        filtered = self.__GetFilteredItems()
        maxScroll = max(0, len(filtered) - self.PAGE_SIZE)
        self.scrollPos = int(pos * maxScroll)
        self.__UpdateRowData()

    def __GetFilteredItems(self):
        query = self.editLine.GetText() if self.editLine else ""
        return wardrobedata.SearchItems(query, self.currentCategory)

    def __RefreshList(self):
        # Update progress stats
        total = len(wardrobedata.WARDROBE_ITEMS)
        unlocked = sum(1 for it in wardrobedata.WARDROBE_ITEMS if it["id"] in self.unlockedIds)
        pct = (unlocked * 100) // max(1, total)
        self.statsText.SetText("Koleksiyon İlerlemesi: %d / %d (%%%d) Açıldı" % (unlocked, total, pct))

        filtered = self.__GetFilteredItems()
        if filtered and (not self.selectedItem or self.selectedItem not in filtered):
            self.selectedItem = filtered[0]

        self.__UpdateRowData()
        self.__UpdateCardData()

    def __UpdateRowData(self):
        filtered = self.__GetFilteredItems()
        totalCount = len(filtered)

        for i in range(self.PAGE_SIZE):
            idx = self.scrollPos + i
            row = self.itemRows[i]
            if idx < totalCount:
                it = filtered[idx]
                row["item"] = it
                rarity = wardrobedata.GetRarityInfo(it["rarity"])
                isUnlocked = it["id"] in self.unlockedIds
                isActive = self.activeTransmogs.get(str(it["category"])) == it["id"]

                row["name"].SetText(it["name"])
                row["meta"].SetText("[%s] %s" % (rarity["name"][0], wardrobedata.GetCategoryName(it["category"])))

                if isActive:
                    row["badge"].SetText("[AKTİF]")
                elif isUnlocked:
                    row["badge"].SetText("Açıldı")
                else:
                    row["badge"].SetText("Kilitli")

                # Highlight if selected
                if self.selectedItem and self.selectedItem["id"] == it["id"]:
                    row["bar"].SetColor(0x552c4166)
                else:
                    row["bar"].SetColor(0x221c2538)

                row["bar"].Show()
            else:
                row["item"] = None
                row["bar"].Hide()

    def __OnSelectRow(self, rowIdx):
        row = self.itemRows[rowIdx]
        if row and row["item"]:
            self.selectedItem = row["item"]
            self.__UpdateRowData()
            self.__UpdateCardData()

    def __UpdateCardData(self):
        it = self.selectedItem
        if not it:
            self.cardTitle.SetText("Bir eşya seçin")
            self.cardRarity.SetText("")
            self.cardCategory.SetText("")
            self.cardDesc.SetText("")
            self.cardDesc2.SetText("")
            self.cardDesc3.SetText("")
            self.cardSource.SetText("")
            self.cardStatus.SetText("")
            return

        rarity = wardrobedata.GetRarityInfo(it["rarity"])
        isUnlocked = it["id"] in self.unlockedIds
        isActive = self.activeTransmogs.get(str(it["category"])) == it["id"]

        self.cardTitle.SetText(it["name"])
        self.cardRarity.SetText("Nadirlik: %s" % rarity["name"][0])
        self.cardCategory.SetText("Kategori: %s" % wardrobedata.GetCategoryName(it["category"]))

        # Word wrap description
        desc = it.get("desc", "")
        self.cardDesc.SetText(desc[:38])
        self.cardDesc2.SetText(desc[38:76])
        self.cardDesc3.SetText(desc[76:114])

        self.cardSource.SetText(it.get("source", "Bilinmiyor")[:36])

        if isActive:
            self.cardStatus.SetText("Durum: Şu an transmog olarak aktif!")
        elif isUnlocked:
            self.cardStatus.SetText("Durum: Koleksiyonunda açıldı (Uygulanabilir)")
        else:
            self.cardStatus.SetText("Durum: Henüz kilitli (Kaynak üzerinden aç)")

    def __OnTryOn(self):
        if not self.selectedItem:
            return
        it = self.selectedItem
        try:
            vid = player.GetMainCharacterIndex()
            chr.SelectInstance(vid)
            cat = it["category"]
            sid = it["shape_id"]

            if cat == wardrobedata.CAT_COSTUME:
                chr.SetArmor(sid)
            elif cat == wardrobedata.CAT_HAIR:
                chr.ChangeHair(sid)
            elif cat == wardrobedata.CAT_WEAPON:
                chr.SetWeapon(sid)

            self.previewActive = True
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Gardırop] '%s' görünümü mankende önizleniyor." % it["name"])
        except Exception as e:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Gardırop Hatası] " + str(e))

    def __OnResetPreview(self):
        try:
            vid = player.GetMainCharacterIndex()
            chr.SelectInstance(vid)
            chr.Refresh()
            self.previewActive = False
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Gardırop] Önizleme sıfırlandı; orijinal görünüm yüklendi.")
        except Exception as e:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Gardırop Hatası] " + str(e))

    def __OnApplyTransmog(self):
        if not self.selectedItem:
            return
        it = self.selectedItem
        if it["id"] not in self.unlockedIds:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Gardırop] Bu görünüm henüz kilitli! Önce kaynağını tamamla.")
            return

        catKey = str(it["category"])
        self.activeTransmogs[catKey] = it["id"]
        self.__SaveConfig()
        self.__UpdateRowData()
        self.__UpdateCardData()

        # Apply visibly
        self.__OnTryOn()
        chat.AppendChat(chat.CHAT_TYPE_INFO, "[Gardırop] '%s' aktif transmog olarak ayarlandı." % it["name"])

    def OnUpdate(self):
        query = self.editLine.GetText() if self.editLine else ""
        if query != self.searchQuery:
            self.searchQuery = query
            self.scrollPos = 0
            self.__RefreshList()

    def Open(self):
        self.Show()
        self.SetTop()
        self.__RefreshList()

    def Close(self):
        if self.previewActive:
            self.__OnResetPreview()
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

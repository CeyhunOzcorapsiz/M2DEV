# -*- coding: utf-8 -*-
# ============================================================================
# M2DEV — Modern Server-Side Switchbot Window (Sunucu Tabanli Efsun Botu)
# Pure Python 3 & Server-Engine Driven (C++20 x64)
# ============================================================================
import ui
import net
import item
import player
import chat
import app
import snd
import localeInfo
import mouseModule
import wndMgr

SWITCHBOT_SLOT_COUNT = 5
SWITCHBOT_ATTR_COUNT = 5
SWITCHBOT_ALTERNATIVE_COUNT = 2

# Bonus listesi: (Apply ID, Turkce Isim, Varsayilan Max Deger)
SWITCHBOT_BONUS_LIST = [
    (0, "--- Efsun Secin ---", 0),
    (1, "Max HP", 3000),
    (2, "Max SP", 1000),
    (3, "Canlilik (VIT)", 15),
    (4, "Zeka (INT)", 15),
    (5, "Guc (STR)", 15),
    (6, "Ceviklik (DEX)", 15),
    (7, "Saldiri Hizi", 15),
    (8, "Hareket Hizi", 20),
    (9, "Buyu Hizi", 20),
    (10, "HP Uretimi", 30),
    (11, "SP Uretimi", 30),
    (12, "Zehirleme Degisimi", 10),
    (13, "Sersemletme Sansi", 10),
    (14, "Yavaslatma Sansi", 10),
    (15, "Kritik Vurus Sansi", 15),
    (16, "Delici Vurus Sansi", 15),
    (17, "Yari Insanlara Karsi Guclu", 15),
    (18, "Hayvanlara Karsi Guclu", 20),
    (19, "Orklara Karsi Guclu", 20),
    (20, "Mistiklere Karsi Guclu", 20),
    (21, "Olumsuzlere Karsi Guclu", 20),
    (22, "Seytanlara Karsi Guclu", 20),
    (23, "Hasar HP Tarafindan Absorbe", 10),
    (24, "Hasar SP Tarafindan Absorbe", 10),
    (27, "Beden Bloklama Sansi", 15),
    (28, "Oklardan Korunma Sansi", 15),
    (29, "Kilic Savunmasi", 15),
    (30, "Ciftel Savunmasi", 15),
    (31, "Bicak Savunmasi", 15),
    (32, "Can Savunmasi", 15),
    (33, "Yelpaze Savunmasi", 15),
    (34, "Ok Savunmasi", 15),
    (35, "Ates Savunmasi", 15),
    (36, "Simsek Savunmasi", 15),
    (37, "Buyu Savunmasi", 15),
    (38, "Ruzgar Savunmasi", 15),
    (43, "EXP Bonusu", 20),
    (44, "Iki Kat Yang Sansi", 20),
    (45, "Iki Kat Esya Dusurme", 20),
    (53, "Saldiri Degeri", 50),
    (63, "Canavarlara Karsi Guclu", 15),
    (71, "Beceri Hasari", 25),
    (72, "Ortalama Zarar", 55),
    (92, "Metin Taslarina Guclu", 20),
    (93, "Patronlara Karsi Guclu", 20),
]

BONUS_DICT = {item[0]: (item[1], item[2]) for item in SWITCHBOT_BONUS_LIST}

def GetBonusName(bType):
    return BONUS_DICT.get(bType, ("Bilinmeyen Efsun", 0))[0]

def GetBonusMax(bType):
    return BONUS_DICT.get(bType, ("", 0))[1]

class SwitchbotWindow(ui.BoardWithTitleBar):
    def __init__(self):
        ui.BoardWithTitleBar.__init__(self)
        self.SetTitleName("Sunucu Tabanli Hizli Efsun Botu")
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetCloseEvent(ui.__mem_func__(self.Close))

        self.curSlot = 0
        self.curAlt = 0
        self.wndDropDown = None

        # 5 slot state data
        self.slots = []
        for _ in range(SWITCHBOT_SLOT_COUNT):
            self.slots.append({
                "item_window": -1,
                "item_cell": -1,
                "item_vnum": 0,
                "active": False,
                "switch_count": 0,
                "cur_attrs": [(0, 0)] * 5,
                "alternatives": [
                    [(0, 0)] * 5,
                    [(0, 0)] * 5
                ]
            })

        self.__BuildUI()
        self.SelectSlot(0)

    def __del__(self):
        ui.BoardWithTitleBar.__del__(self)

    def __BuildUI(self):
        WIDTH = 480
        HEIGHT = 440
        self.SetSize(WIDTH, HEIGHT)
        self.SetPosition((wndMgr.GetScreenWidth() - WIDTH) // 2, (wndMgr.GetScreenHeight() - HEIGHT) // 2)

        # Tab Buttons (Slot 1..5)
        self.tabButtons = []
        tabW = 86
        for i in range(SWITCHBOT_SLOT_COUNT):
            btn = ui.Button()
            btn.SetParent(self)
            btn.SetUpVisual("d:/ymir work/ui/public/Middle_Button_01.sub")
            btn.SetOverVisual("d:/ymir work/ui/public/Middle_Button_02.sub")
            btn.SetDownVisual("d:/ymir work/ui/public/Middle_Button_03.sub")
            btn.SetPosition(18 + i * (tabW + 4), 38)
            btn.SetText("Slot %d" % (i + 1))
            btn.SetEvent(ui.__mem_func__(self.__MakeSelectSlotFunc(i)))
            btn.Show()
            self.tabButtons.append(btn)

        # Item Card Background
        self.itemCard = ui.Bar()
        self.itemCard.SetParent(self)
        self.itemCard.SetPosition(18, 70)
        self.itemCard.SetSize(444, 56)
        self.itemCard.SetColor(0xC0101824)
        self.itemCard.Show()

        # Item Slot
        self.itemSlot = ui.GridSlotWindow()
        self.itemSlot.SetParent(self.itemCard)
        self.itemSlot.SetPosition(10, 10)
        self.itemSlot.ArrangeGrid(1, 1, 32, 32)
        self.itemSlot.SetSelectEmptySlotEvent(ui.__mem_func__(self.__OnSelectEmptySlot))
        self.itemSlot.SetSelectItemSlotEvent(ui.__mem_func__(self.__OnSelectItemSlot))
        self.itemSlot.SetUnselectItemSlotEvent(ui.__mem_func__(self.__OnUnselectItemSlot))
        self.itemSlot.Show()

        # Item Name Text
        self.txtItemName = ui.TextLine()
        self.txtItemName.SetParent(self.itemCard)
        self.txtItemName.SetPosition(55, 10)
        self.txtItemName.SetFontColor(1.0, 0.85, 0.4)
        self.txtItemName.SetText("Eşya Seçilmedi (Envanterden tıklayın)")
        self.txtItemName.Show()

        # Current Item Attributes Summary
        self.txtItemAttrs = ui.TextLine()
        self.txtItemAttrs.SetParent(self.itemCard)
        self.txtItemAttrs.SetPosition(55, 30)
        self.txtItemAttrs.SetFontColor(0.7, 0.75, 0.8)
        self.txtItemAttrs.SetText("Mevcut: -")
        self.txtItemAttrs.Show()

        # Alternative Selection Bar
        self.altBar = ui.Bar()
        self.altBar.SetParent(self)
        self.altBar.SetPosition(18, 132)
        self.altBar.SetSize(444, 30)
        self.altBar.SetColor(0x900A101C)
        self.altBar.Show()

        self.btnAlt1 = ui.Button()
        self.btnAlt1.SetParent(self.altBar)
        self.btnAlt1.SetUpVisual("d:/ymir work/ui/public/Middle_Button_01.sub")
        self.btnAlt1.SetOverVisual("d:/ymir work/ui/public/Middle_Button_02.sub")
        self.btnAlt1.SetDownVisual("d:/ymir work/ui/public/Middle_Button_03.sub")
        self.btnAlt1.SetPosition(10, 4)
        self.btnAlt1.SetText("Alternatif 1")
        self.btnAlt1.SetEvent(ui.__mem_func__(self.__SelectAlt1))
        self.btnAlt1.Show()

        self.btnAlt2 = ui.Button()
        self.btnAlt2.SetParent(self.altBar)
        self.btnAlt2.SetUpVisual("d:/ymir work/ui/public/Middle_Button_01.sub")
        self.btnAlt2.SetOverVisual("d:/ymir work/ui/public/Middle_Button_02.sub")
        self.btnAlt2.SetDownVisual("d:/ymir work/ui/public/Middle_Button_03.sub")
        self.btnAlt2.SetPosition(105, 4)
        self.btnAlt2.SetText("Alternatif 2")
        self.btnAlt2.SetEvent(ui.__mem_func__(self.__SelectAlt2))
        self.btnAlt2.Show()

        self.txtAltDesc = ui.TextLine()
        self.txtAltDesc.SetParent(self.altBar)
        self.txtAltDesc.SetPosition(210, 8)
        self.txtAltDesc.SetFontColor(0.5, 0.8, 1.0)
        self.txtAltDesc.SetText("(Iki kombinasyondan biri tutarsa durur)")
        self.txtAltDesc.Show()

        # 5 Target Attribute Rows
        self.attrRows = []
        startY = 168
        rowH = 34
        for r in range(SWITCHBOT_ATTR_COUNT):
            rowBg = ui.Bar()
            rowBg.SetParent(self)
            rowBg.SetPosition(18, startY + r * rowH)
            rowBg.SetSize(444, 30)
            rowBg.SetColor(0x60121A28)
            rowBg.Show()

            lblNum = ui.TextLine()
            lblNum.SetParent(rowBg)
            lblNum.SetPosition(8, 7)
            lblNum.SetFontColor(1.0, 0.8, 0.3)
            lblNum.SetText("%d." % (r + 1))
            lblNum.Show()

            # Dropdown button (shows selected bonus)
            btnSelect = ui.Button()
            btnSelect.SetParent(rowBg)
            btnSelect.SetUpVisual("d:/ymir work/ui/public/large_Button_01.sub")
            btnSelect.SetOverVisual("d:/ymir work/ui/public/large_Button_02.sub")
            btnSelect.SetDownVisual("d:/ymir work/ui/public/large_Button_03.sub")
            btnSelect.SetPosition(28, 4)
            btnSelect.SetText("--- Efsun Secin ---")
            btnSelect.SetEvent(ui.__mem_func__(self.__MakeOpenDropDownFunc(r)))
            btnSelect.Show()

            # Min Value EditLine
            editBg = ui.Bar()
            editBg.SetParent(rowBg)
            editBg.SetPosition(240, 5)
            editBg.SetSize(70, 20)
            editBg.SetColor(0xC0000000)
            editBg.Show()

            editVal = ui.EditLine()
            editVal.SetParent(editBg)
            editVal.SetPosition(4, 3)
            editVal.SetSize(62, 16)
            editVal.SetMax(6)
            editVal.SetNumberMode()
            editVal.SetText("0")
            editVal.Show()

            # Max Button (Auto-fill max value)
            btnMax = ui.Button()
            btnMax.SetParent(rowBg)
            btnMax.SetUpVisual("d:/ymir work/ui/public/small_Button_01.sub")
            btnMax.SetOverVisual("d:/ymir work/ui/public/small_Button_02.sub")
            btnMax.SetDownVisual("d:/ymir work/ui/public/small_Button_03.sub")
            btnMax.SetPosition(316, 4)
            btnMax.SetText("MAX")
            btnMax.SetEvent(ui.__mem_func__(self.__MakeSetMaxValFunc(r)))
            btnMax.Show()

            # Clear Row Button
            btnClear = ui.Button()
            btnClear.SetParent(rowBg)
            btnClear.SetUpVisual("d:/ymir work/ui/public/small_Button_01.sub")
            btnClear.SetOverVisual("d:/ymir work/ui/public/small_Button_02.sub")
            btnClear.SetDownVisual("d:/ymir work/ui/public/small_Button_03.sub")
            btnClear.SetPosition(370, 4)
            btnClear.SetText("Sil")
            btnClear.SetEvent(ui.__mem_func__(self.__MakeClearRowFunc(r)))
            btnClear.Show()

            self.attrRows.append({
                "bg": rowBg,
                "btnSelect": btnSelect,
                "editVal": editVal,
                "btnMax": btnMax,
                "selectedType": 0
            })

        # Footer Panel
        self.footer = ui.Bar()
        self.footer.SetParent(self)
        self.footer.SetPosition(18, 345)
        self.footer.SetSize(444, 82)
        self.footer.SetColor(0xC00C1420)
        self.footer.Show()

        # Switch Counter & Switcher Count
        self.txtSwitchCount = ui.TextLine()
        self.txtSwitchCount.SetParent(self.footer)
        self.txtSwitchCount.SetPosition(12, 10)
        self.txtSwitchCount.SetFontColor(1.0, 1.0, 1.0)
        self.txtSwitchCount.SetText("Kullanilan Efsun: 0")
        self.txtSwitchCount.Show()

        self.txtSwitcherStock = ui.TextLine()
        self.txtSwitcherStock.SetParent(self.footer)
        self.txtSwitcherStock.SetPosition(12, 28)
        self.txtSwitcherStock.SetFontColor(0.6, 0.9, 0.6)
        self.txtSwitcherStock.SetText("Envanterdeki Efsun: 0")
        self.txtSwitcherStock.Show()

        self.txtStatus = ui.TextLine()
        self.txtStatus.SetParent(self.footer)
        self.txtStatus.SetPosition(12, 50)
        self.txtStatus.SetFontColor(0.8, 0.8, 0.8)
        self.txtStatus.SetText("Durum: Beklemede")
        self.txtStatus.Show()

        # Action Buttons
        self.btnStart = ui.Button()
        self.btnStart.SetParent(self.footer)
        self.btnStart.SetUpVisual("d:/ymir work/ui/public/large_Button_01.sub")
        self.btnStart.SetOverVisual("d:/ymir work/ui/public/large_Button_02.sub")
        self.btnStart.SetDownVisual("d:/ymir work/ui/public/large_Button_03.sub")
        self.btnStart.SetPosition(240, 15)
        self.btnStart.SetText("Baslat")
        self.btnStart.SetEvent(ui.__mem_func__(self.StartCurrentSlot))
        self.btnStart.Show()

        self.btnStop = ui.Button()
        self.btnStop.SetParent(self.footer)
        self.btnStop.SetUpVisual("d:/ymir work/ui/public/large_Button_01.sub")
        self.btnStop.SetOverVisual("d:/ymir work/ui/public/large_Button_02.sub")
        self.btnStop.SetDownVisual("d:/ymir work/ui/public/large_Button_03.sub")
        self.btnStop.SetPosition(340, 15)
        self.btnStop.SetText("Durdur")
        self.btnStop.SetEvent(ui.__mem_func__(self.StopCurrentSlot))
        self.btnStop.Show()

        self.btnResetConfig = ui.Button()
        self.btnResetConfig.SetParent(self.footer)
        self.btnResetConfig.SetUpVisual("d:/ymir work/ui/public/middle_Button_01.sub")
        self.btnResetConfig.SetOverVisual("d:/ymir work/ui/public/middle_Button_02.sub")
        self.btnResetConfig.SetDownVisual("d:/ymir work/ui/public/middle_Button_03.sub")
        self.btnResetConfig.SetPosition(285, 48)
        self.btnResetConfig.SetText("Formu Temizle")
        self.btnResetConfig.SetEvent(ui.__mem_func__(self.ResetCurrentSlotConfig))
        self.btnResetConfig.Show()

    def __MakeSelectSlotFunc(self, slot):
        return lambda: self.SelectSlot(slot)

    def __MakeOpenDropDownFunc(self, row):
        return lambda: self.OpenDropDown(row)

    def __MakeSetMaxValFunc(self, row):
        return lambda: self.SetMaxVal(row)

    def __MakeClearRowFunc(self, row):
        return lambda: self.ClearRow(row)

    def __SelectAlt1(self):
        self.__SaveCurrentInputsToState()
        self.curAlt = 0
        self.__RefreshAltVisual()
        self.__LoadInputsFromState()

    def __SelectAlt2(self):
        self.__SaveCurrentInputsToState()
        self.curAlt = 1
        self.__RefreshAltVisual()
        self.__LoadInputsFromState()

    def __RefreshAltVisual(self):
        if self.curAlt == 0:
            self.btnAlt1.Down()
            self.btnAlt2.SetUp()
        else:
            self.btnAlt1.SetUp()
            self.btnAlt2.Down()

    def SelectSlot(self, slot):
        if slot < 0 or slot >= SWITCHBOT_SLOT_COUNT:
            return
        self.__SaveCurrentInputsToState()
        self.curSlot = slot

        # Refresh tab visual
        for i, btn in enumerate(self.tabButtons):
            if i == slot:
                btn.Down()
            else:
                btn.SetUp()

        slotData = self.slots[self.curSlot]
        self.__RefreshItemVisual(slotData)
        self.__RefreshAltVisual()
        self.__LoadInputsFromState()
        self.__UpdateFooterVisual(slotData)

    def __SaveCurrentInputsToState(self):
        slotData = self.slots[self.curSlot]
        altList = slotData["alternatives"][self.curAlt]
        for r in range(SWITCHBOT_ATTR_COUNT):
            row = self.attrRows[r]
            bType = row["selectedType"]
            try:
                sVal = int(row["editVal"].GetText())
            except:
                sVal = 0
            altList[r] = (bType, sVal)

    def __LoadInputsFromState(self):
        slotData = self.slots[self.curSlot]
        altList = slotData["alternatives"][self.curAlt]
        for r in range(SWITCHBOT_ATTR_COUNT):
            bType, sVal = altList[r]
            row = self.attrRows[r]
            row["selectedType"] = bType
            row["btnSelect"].SetText(GetBonusName(bType))
            row["editVal"].SetText(str(sVal))

    def __RefreshItemVisual(self, slotData):
        vnum = slotData["item_vnum"]
        if vnum > 0:
            item.SelectItem(vnum)
            self.itemSlot.SetItemSlot(0, vnum, 1)
            self.txtItemName.SetText(item.GetItemName())
            self.txtItemName.SetFontColor(1.0, 0.85, 0.4)
            # Update attributes summary
            attrs = slotData["cur_attrs"]
            attrTxt = []
            for t, v in attrs:
                if t != 0:
                    attrTxt.append("%s +%d" % (GetBonusName(t), v))
            if attrTxt:
                self.txtItemAttrs.SetText(", ".join(attrTxt[:3]))
            else:
                self.txtItemAttrs.SetText("Efsunlar aliniyor...")
        else:
            self.itemSlot.ClearSlot(0)
            self.txtItemName.SetText("Eşya Seçilmedi (Envanterden tıklayın)")
            self.txtItemName.SetFontColor(0.7, 0.7, 0.7)
            self.txtItemAttrs.SetText("Mevcut: -")

    def __UpdateFooterVisual(self, slotData):
        self.txtSwitchCount.SetText("Kullanilan Efsun: %d" % slotData["switch_count"])
        
        # Count available switchers in inventory (71084 + 71052 + 76014)
        stock = player.GetItemCountByVnum(71084) + player.GetItemCountByVnum(71052) + player.GetItemCountByVnum(76014)
        self.txtSwitcherStock.SetText("Envanterdeki Efsun: %d" % stock)

        if slotData["active"]:
            self.txtStatus.SetText("Durum: Hizli Efsun Atiliyor...")
            self.txtStatus.SetFontColor(0.2, 0.8, 1.0)
            self.btnStart.Disable()
            self.btnStop.Enable()
        else:
            self.txtStatus.SetText("Durum: Beklemede")
            self.txtStatus.SetFontColor(0.8, 0.8, 0.8)
            self.btnStart.Enable()
            self.btnStop.Disable()

    def __OnSelectEmptySlot(self, slotIndex):
        if mouseModule.mouseController.isAttached():
            attachedSlotType = mouseModule.mouseController.GetAttachedType()
            attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
            mouseModule.mouseController.DeattachObject()
            if attachedSlotType == player.SLOT_TYPE_INVENTORY:
                self.AttachItemByPos(attachedSlotPos)

    def __OnSelectItemSlot(self, slotIndex):
        pass

    def __OnUnselectItemSlot(self, slotIndex):
        if not self.slots[self.curSlot]["active"]:
            self.slots[self.curSlot]["item_window"] = -1
            self.slots[self.curSlot]["item_cell"] = -1
            self.slots[self.curSlot]["item_vnum"] = 0
            self.slots[self.curSlot]["cur_attrs"] = [(0, 0)] * 5
            self.__RefreshItemVisual(self.slots[self.curSlot])

    def AttachItemByPos(self, cell):
        if self.slots[self.curSlot]["active"]:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "Slot su anda calisiyor. Once durdurmalisiniz.")
            return

        vnum = player.GetItemIndex(cell)
        if vnum == 0:
            return

        # Check if already in another slot
        for s in range(SWITCHBOT_SLOT_COUNT):
            if s != self.curSlot and self.slots[s]["item_cell"] == cell and self.slots[s]["active"]:
                chat.AppendChat(chat.CHAT_TYPE_INFO, "Bu esya zaten baska bir slotta calisiyor.")
                return

        item.SelectItem(vnum)
        self.slots[self.curSlot]["item_window"] = player.INVENTORY
        self.slots[self.curSlot]["item_cell"] = cell
        self.slots[self.curSlot]["item_vnum"] = vnum

        # Read current attributes from inventory
        curAttrs = []
        for i in range(5):
            curAttrs.append(player.GetItemAttribute(cell, i))
        self.slots[self.curSlot]["cur_attrs"] = curAttrs

        self.__RefreshItemVisual(self.slots[self.curSlot])
        snd.PlaySound("sound/ui/drop.wav")

    def OpenDropDown(self, row):
        if self.wndDropDown:
            self.wndDropDown.Hide()
            self.wndDropDown = None

        # Build dropdown list
        wnd = ui.ThinBoard()
        wnd.SetParent(self)
        wnd.SetPosition(46, 70)
        wnd.SetSize(380, 310)
        wnd.AddFlag("float")

        title = ui.TextLine()
        title.SetParent(wnd)
        title.SetPosition(12, 8)
        title.SetFontColor(1.0, 0.8, 0.3)
        title.SetText("Efsun Secin (%d. Efsun)" % (row + 1))
        title.Show()
        wnd.title = title

        closeBtn = ui.Button()
        closeBtn.SetParent(wnd)
        closeBtn.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
        closeBtn.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
        closeBtn.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
        closeBtn.SetPosition(355, 6)
        closeBtn.SetEvent(ui.__mem_func__(self.__CloseDropDown))
        closeBtn.Show()
        wnd.closeBtn = closeBtn

        scroll = ui.ScrollBar()
        scroll.SetParent(wnd)
        scroll.SetPosition(356, 32)
        scroll.SetScrollBarSize(265)
        scroll.Show()
        wnd.scroll = scroll

        listbox = ui.ListBoxEx()
        listbox.SetParent(wnd)
        listbox.SetPosition(10, 32)
        listbox.SetSize(340, 265)
        listbox.SetScrollBar(scroll)
        listbox.SetViewItemCount(10)
        listbox.SetItemSize(340, 26)
        listbox.SetItemStep(26)
        listbox.Show()
        wnd.listbox = listbox

        wnd.itemButtons = []
        for bType, name, maxVal in SWITCHBOT_BONUS_LIST:
            btn = ui.Button()
            btn.SetUpVisual("d:/ymir work/ui/public/large_Button_01.sub")
            btn.SetOverVisual("d:/ymir work/ui/public/large_Button_02.sub")
            btn.SetDownVisual("d:/ymir work/ui/public/large_Button_03.sub")
            btn.SetText("%s (Max: %d)" % (name, maxVal) if maxVal > 0 else name)
            btn.SetEvent(ui.__mem_func__(self.__MakeSelectBonusFunc(row, bType)))
            listbox.AppendItem(btn)
            wnd.itemButtons.append(btn)

        wnd.Show()
        self.wndDropDown = wnd

    def __CloseDropDown(self):
        if self.wndDropDown:
            self.wndDropDown.Hide()
            self.wndDropDown = None

    def __MakeSelectBonusFunc(self, row, bType):
        def SelectBonus():
            self.attrRows[row]["selectedType"] = bType
            self.attrRows[row]["btnSelect"].SetText(GetBonusName(bType))
            if bType > 0:
                self.attrRows[row]["editVal"].SetText(str(GetBonusMax(bType)))
            else:
                self.attrRows[row]["editVal"].SetText("0")
            self.__CloseDropDown()
        return SelectBonus

    def SetMaxVal(self, row):
        bType = self.attrRows[row]["selectedType"]
        if bType > 0:
            self.attrRows[row]["editVal"].SetText(str(GetBonusMax(bType)))

    def ClearRow(self, row):
        self.attrRows[row]["selectedType"] = 0
        self.attrRows[row]["btnSelect"].SetText("--- Efsun Secin ---")
        self.attrRows[row]["editVal"].SetText("0")

    def ResetCurrentSlotConfig(self):
        slotData = self.slots[self.curSlot]
        slotData["alternatives"][0] = [(0, 0)] * 5
        slotData["alternatives"][1] = [(0, 0)] * 5
        self.__LoadInputsFromState()

    def StartCurrentSlot(self):
        slotData = self.slots[self.curSlot]
        if slotData["item_cell"] < 0:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "Lutfen once efsun atilacak esyayi secin.")
            return

        self.__SaveCurrentInputsToState()

        # Validate that at least 1 attribute is selected
        hasCriteria = False
        for a in range(SWITCHBOT_ALTERNATIVE_COUNT):
            for bType, sVal in slotData["alternatives"][a]:
                if bType > 0:
                    hasCriteria = True
                    break
            if hasCriteria:
                break

        if not hasCriteria:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "Lutfen en az 1 efsun secin.")
            return

        # Send packet to server
        net.SendSwitchbotStart(
            self.curSlot,
            slotData["item_window"],
            slotData["item_cell"],
            slotData["alternatives"]
        )

        slotData["active"] = True
        self.__UpdateFooterVisual(slotData)
        snd.PlaySound("sound/ui/button_click.wav")

    def StopCurrentSlot(self):
        net.SendSwitchbotStop(self.curSlot)
        self.slots[self.curSlot]["active"] = False
        self.__UpdateFooterVisual(self.slots[self.curSlot])
        snd.PlaySound("sound/ui/close.wav")

    def OnServerUpdate(self, subheader, slot_index, active, reason, switch_count, cur_attrs):
        if slot_index < 0 or slot_index >= SWITCHBOT_SLOT_COUNT:
            return

        slotData = self.slots[slot_index]
        slotData["active"] = bool(active)
        slotData["switch_count"] = switch_count
        slotData["cur_attrs"] = cur_attrs

        if slot_index == self.curSlot:
            self.__RefreshItemVisual(slotData)
            self.__UpdateFooterVisual(slotData)

        # Success sound
        if reason == 1: # SWITCHBOT_STOP_REASON_SUCCESS
            snd.PlaySound("sound/ui/money.wav")

    def Close(self):
        self.__CloseDropDown()
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

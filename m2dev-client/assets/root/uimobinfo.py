# -*- coding: utf-8 -*-
"""
uimobinfo.py - Canavar ve Boss Bilgi Kartı (D4.2)
Target tahtasından veya Keşif Haritasından açılan detaylı element, zayıflık ve drop bilgi penceresi.
"""
import ui
import wndMgr
import app
import mobinfodata

class MobInfoWindow(ui.Window):
    def __init__(self, interface=None):
        ui.Window.__init__(self)
        self.interface = interface
        self.curMobInfo = None
        self.__BuildUI()

    def __del__(self):
        ui.Window.__del__(self)

    def Destroy(self):
        self.Hide()
        self.curMobInfo = None

    def __BuildUI(self):
        self.SetSize(360, 420)
        self.SetPosition((wndMgr.GetScreenWidth() - 360) // 2, (wndMgr.GetScreenHeight() - 420) // 2)
        self.AddFlag("movable")
        self.AddFlag("float")

        # Background Board
        self.board = ui.Bar()
        self.board.SetParent(self)
        self.board.SetPosition(0, 0)
        self.board.SetSize(360, 420)
        self.board.SetColor(0xE60D121B)
        self.board.Show()

        # Header Bar
        self.headerBar = ui.Bar()
        self.headerBar.SetParent(self)
        self.headerBar.SetPosition(2, 2)
        self.headerBar.SetSize(356, 32)
        self.headerBar.SetColor(0xCC1A233A)
        self.headerBar.Show()

        self.titleText = ui.TextLine()
        self.titleText.SetParent(self.headerBar)
        self.titleText.SetPosition(12, 8)
        self.titleText.SetText("CANAVAR BİLGİ KARTI")
        self.titleText.SetFontColor(0.9, 0.75, 0.25)
        self.titleText.Show()

        self.btnClose = ui.Button()
        self.btnClose.SetParent(self.headerBar)
        self.btnClose.SetPosition(330, 8)
        self.btnClose.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
        self.btnClose.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
        self.btnClose.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
        self.btnClose.SetEvent(self.Close)
        self.btnClose.Show()

        # Mob Name & Rank Header Box
        self.infoBox = ui.Bar()
        self.infoBox.SetParent(self)
        self.infoBox.SetPosition(10, 40)
        self.infoBox.SetSize(340, 56)
        self.infoBox.SetColor(0x88141C2B)
        self.infoBox.Show()

        self.mobNameText = ui.TextLine()
        self.mobNameText.SetParent(self.infoBox)
        self.mobNameText.SetPosition(12, 8)
        self.mobNameText.SetText("Canavar Adı")
        self.mobNameText.SetFontColor(1.0, 1.0, 1.0)
        self.mobNameText.Show()

        self.mobRankText = ui.TextLine()
        self.mobRankText.SetParent(self.infoBox)
        self.mobRankText.SetPosition(12, 30)
        self.mobRankText.SetText("Seviye -- | Derece --")
        self.mobRankText.SetFontColor(0.7, 0.8, 0.9)
        self.mobRankText.Show()

        # Stats Section
        self.statsBox = ui.Bar()
        self.statsBox.SetParent(self)
        self.statsBox.SetPosition(10, 102)
        self.statsBox.SetSize(340, 68)
        self.statsBox.SetColor(0x88141C2B)
        self.statsBox.Show()

        self.lblHp = ui.TextLine()
        self.lblHp.SetParent(self.statsBox)
        self.lblHp.SetPosition(12, 8)
        self.lblHp.SetText("Maksimum HP:")
        self.lblHp.SetFontColor(0.65, 0.7, 0.8)
        self.lblHp.Show()

        self.valHp = ui.TextLine()
        self.valHp.SetParent(self.statsBox)
        self.valHp.SetPosition(120, 8)
        self.valHp.SetText("--")
        self.valHp.SetFontColor(0.2, 0.9, 0.4)
        self.valHp.Show()

        self.lblDef = ui.TextLine()
        self.lblDef.SetParent(self.statsBox)
        self.lblDef.SetPosition(12, 26)
        self.lblDef.SetText("Savunma:")
        self.lblDef.SetFontColor(0.65, 0.7, 0.8)
        self.lblDef.Show()

        self.valDef = ui.TextLine()
        self.valDef.SetParent(self.statsBox)
        self.valDef.SetPosition(120, 26)
        self.valDef.SetText("--")
        self.valDef.SetFontColor(1.0, 1.0, 1.0)
        self.valDef.Show()

        self.lblExp = ui.TextLine()
        self.lblExp.SetParent(self.statsBox)
        self.lblExp.SetPosition(12, 44)
        self.lblExp.SetText("Taban EXP / Yang:")
        self.lblExp.SetFontColor(0.65, 0.7, 0.8)
        self.lblExp.Show()

        self.valExp = ui.TextLine()
        self.valExp.SetParent(self.statsBox)
        self.valExp.SetPosition(120, 44)
        self.valExp.SetText("--")
        self.valExp.SetFontColor(1.0, 0.85, 0.3)
        self.valExp.Show()

        # Elements & Weaknesses Section
        self.elemBox = ui.Bar()
        self.elemBox.SetParent(self)
        self.elemBox.SetPosition(10, 176)
        self.elemBox.SetSize(340, 68)
        self.elemBox.SetColor(0x88141C2B)
        self.elemBox.Show()

        self.lblElem = ui.TextLine()
        self.lblElem.SetParent(self.elemBox)
        self.lblElem.SetPosition(12, 8)
        self.lblElem.SetText("Element Tipi:")
        self.lblElem.SetFontColor(0.65, 0.7, 0.8)
        self.lblElem.Show()

        self.valElem = ui.TextLine()
        self.valElem.SetParent(self.elemBox)
        self.valElem.SetPosition(110, 8)
        self.valElem.SetText("--")
        self.valElem.SetFontColor(0.4, 0.85, 1.0)
        self.valElem.Show()

        self.lblWeak = ui.TextLine()
        self.lblWeak.SetParent(self.elemBox)
        self.lblWeak.SetPosition(12, 34)
        self.lblWeak.SetText("Etkili Efsun:")
        self.lblWeak.SetFontColor(0.65, 0.7, 0.8)
        self.lblWeak.Show()

        self.valWeak = ui.TextLine()
        self.valWeak.SetParent(self.elemBox)
        self.valWeak.SetPosition(110, 34)
        self.valWeak.SetText("--")
        self.valWeak.SetFontColor(1.0, 0.6, 0.2)
        self.valWeak.Show()

        # Drops Section
        self.dropsBox = ui.Bar()
        self.dropsBox.SetParent(self)
        self.dropsBox.SetPosition(10, 250)
        self.dropsBox.SetSize(340, 120)
        self.dropsBox.SetColor(0x88141C2B)
        self.dropsBox.Show()

        self.lblDrops = ui.TextLine()
        self.lblDrops.SetParent(self.dropsBox)
        self.lblDrops.SetPosition(12, 6)
        self.lblDrops.SetText("ÖNEMLİ VE DEĞERLİ GANİMETLER")
        self.lblDrops.SetFontColor(0.85, 0.75, 0.3)
        self.lblDrops.Show()

        self.dropLines = []
        for i in range(4):
            line = ui.TextLine()
            line.SetParent(self.dropsBox)
            line.SetPosition(16, 28 + (i * 22))
            line.SetText("")
            line.Show()
            self.dropLines.append(line)

        # Footer Actions
        self.btnMap = ui.Button()
        self.btnMap.SetParent(self)
        self.btnMap.SetPosition(10, 378)
        self.btnMap.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnMap.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnMap.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnMap.SetText("Keşif Haritası (F5)")
        self.btnMap.SetEvent(self.__OnClickOpenMap)
        self.btnMap.Show()

        self.btnDismiss = ui.Button()
        self.btnDismiss.SetParent(self)
        self.btnDismiss.SetPosition(190, 378)
        self.btnDismiss.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
        self.btnDismiss.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
        self.btnDismiss.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
        self.btnDismiss.SetText("Kapat")
        self.btnDismiss.SetEvent(self.Close)
        self.btnDismiss.Show()

    def OpenForVID(self, vid):
        info = mobinfodata.GetMobInfo(0, vid)
        if not info:
            return
        self.DisplayMob(info)
        self.Show()
        self.SetTop()

    def OpenForVnum(self, vnum):
        info = mobinfodata.GetMobInfo(vnum)
        if not info:
            return
        self.DisplayMob(info)
        self.Show()
        self.SetTop()

    def DisplayMob(self, info):
        self.curMobInfo = info
        self.mobNameText.SetText(f"{info['name']} (Lv. {info['level']})")
        
        # Colorize boss vs mob
        if info['rank'] >= 4:
            self.mobNameText.SetFontColor(1.0, 0.8, 0.2)
        else:
            self.mobNameText.SetFontColor(1.0, 1.0, 1.0)

        self.mobRankText.SetText(f"Derece: {info['rank_name']} | Vnum: #{info['vnum']}")

        # Stats
        hpStr = f"{info['max_hp']:,} HP".replace(",", ".") if info['max_hp'] > 0 else "Bilinmiyor"
        self.valHp.SetText(hpStr)
        self.valDef.SetText(f"{info['defense']} Savunma")
        self.valExp.SetText(f"{info['exp']:,} EXP / {info['gold_range']} Yang".replace(",", "."))

        # Elements
        elemTexts = [f"{e['icon']} {e['name']}" for e in info['elements']]
        self.valElem.SetText("  |  ".join(elemTexts))

        # Weaknesses
        if info['weaknesses']:
            weakTexts = [w['tag'] for w in info['weaknesses']]
            self.valWeak.SetText("  |  ".join(weakTexts))
        else:
            self.valWeak.SetText("Genel / Belirli Zayıflık Yok")

        # Drops
        for i, line in enumerate(self.dropLines):
            if i < len(info['drops']):
                vnum, name, color = info['drops'][i]
                line.SetText(f"• {name}")
                # Extract RGB from 0xAARRGGBB
                r = ((color >> 16) & 0xFF) / 255.0
                g = ((color >> 8) & 0xFF) / 255.0
                b = (color & 0xFF) / 255.0
                line.SetFontColor(r, g, b)
                line.Show()
            else:
                line.SetText("")
                line.Hide()

    def __OnClickOpenMap(self):
        if self.interface and hasattr(self.interface, "ToggleExplorationMapWindow"):
            self.interface.ToggleExplorationMapWindow()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

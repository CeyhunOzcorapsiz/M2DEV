# -*- coding: utf-8 -*-
"""
M2DEV — Ölüm Analizi ve Savaş Kayıt Paneli (D3.3)
Oyuncu öldüğünde ölümcül darbeyi, katili ve son saniyelerdeki hasar zaman çizelgesini gösterir.
"""
import app
import ui
import chrmgr
import uimodern


class DeathRecapWindow(ui.BoardWithTitleBar):
    WIDTH = 480
    HEIGHT = 400

    def __init__(self, interface=None):
        ui.BoardWithTitleBar.__init__(self)
        self.interface = interface
        self.language = "en" if app.GetLocalePath().replace("\\", "/").rstrip("/").endswith("/en") else "tr"
        self.children = []
        self.timelineRows = []

        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName(self.Text("Ölüm Analizi (Combat Death Recap)", "Death Recap & Combat Analysis"))
        self.SetCloseEvent(self.Close)

        self._BuildUI()
        self.Hide()

    def Text(self, tr, en):
        return tr if self.language == "tr" else en

    def _BuildUI(self):
        # 1. Lethal Hit Box (Red-tinted dark glass banner)
        fatalBox = ui.Bar()
        fatalBox.SetParent(self)
        fatalBox.SetPosition(16, 36)
        fatalBox.SetSize(448, 80)
        fatalBox.SetColor(0xFF2C1217)
        fatalBox.Show()
        self.children.append(fatalBox)

        self.killerLabel = ui.TextLine()
        self.killerLabel.SetParent(fatalBox)
        self.killerLabel.SetPosition(14, 10)
        self.killerLabel.SetText(self.Text("Katil: Bilinmeyen Düşman", "Killer: Unknown Enemy"))
        self.killerLabel.SetPackedFontColor(0xFFF87171) # light red
        self.killerLabel.Show()
        self.children.append(self.killerLabel)

        self.fatalDmgLabel = ui.TextLine()
        self.fatalDmgLabel.SetParent(fatalBox)
        self.fatalDmgLabel.SetPosition(14, 32)
        self.fatalDmgLabel.SetText(self.Text("Ölümcül Darbe: 0 Hasar", "Fatal Hit: 0 Damage"))
        self.fatalDmgLabel.SetPackedFontColor(0xFFFCA5A5)
        self.fatalDmgLabel.Show()
        self.children.append(self.fatalDmgLabel)

        self.recentTotalLabel = ui.TextLine()
        self.recentTotalLabel.SetParent(fatalBox)
        self.recentTotalLabel.SetPosition(14, 54)
        self.recentTotalLabel.SetText(self.Text("Son 5 saniyede alınan hasar: 0", "Recent 5s Damage Taken: 0"))
        self.recentTotalLabel.SetPackedFontColor(0xFFCBD5E1)
        self.recentTotalLabel.Show()
        self.children.append(self.recentTotalLabel)

        # 2. Timeline Header
        tableHeader = ui.Bar()
        tableHeader.SetParent(self)
        tableHeader.SetPosition(16, 124)
        tableHeader.SetSize(448, 22)
        tableHeader.SetColor(0xFF1E2634)
        tableHeader.Show()
        self.children.append(tableHeader)

        h1 = ui.TextLine()
        h1.SetParent(tableHeader)
        h1.SetPosition(10, 3)
        h1.SetText(self.Text("Saldırgan", "Attacker"))
        h1.SetPackedFontColor(0xFF94A3B8)
        h1.Show()
        self.children.append(h1)

        h2 = ui.TextLine()
        h2.SetParent(tableHeader)
        h2.SetPosition(210, 3)
        h2.SetText(self.Text("Hasar / Tür", "Damage / Type"))
        h2.SetPackedFontColor(0xFF94A3B8)
        h2.Show()
        self.children.append(h2)

        h3 = ui.TextLine()
        h3.SetParent(tableHeader)
        h3.SetPosition(350, 3)
        h3.SetText(self.Text("Zaman", "Time"))
        h3.SetPackedFontColor(0xFF94A3B8)
        h3.Show()
        self.children.append(h3)

        # 3. Timeline Container (Scrollable or list of hits)
        self.timelineContainer = ui.Bar()
        self.timelineContainer.SetParent(self)
        self.timelineContainer.SetPosition(16, 148)
        self.timelineContainer.SetSize(448, 196)
        self.timelineContainer.SetColor(0xFF141A23)
        self.timelineContainer.Show()
        self.children.append(self.timelineContainer)

        # 4. Bottom Advice & Close Button
        self.adviceLabel = ui.TextLine()
        self.adviceLabel.SetParent(self)
        self.adviceLabel.SetPosition(20, 358)
        self.adviceLabel.SetText(self.Text("Tavsiye: Elementer direnç ve HP absorbe efsunlarınızı artırınız.", "Advice: Increase elemental resistance and HP absorption."))
        self.adviceLabel.SetPackedFontColor(0xFF5B9BD5)
        self.adviceLabel.Show()
        self.children.append(self.adviceLabel)

        closeBtn = uimodern.CreateButton("secondary", "compact")
        closeBtn.SetParent(self)
        closeBtn.SetPosition(364, 354)
        closeBtn.SetText(self.Text("Kapat", "Close"))
        closeBtn.SetEvent(self.Close)
        closeBtn.Show()
        self.children.append(closeBtn)

    def RefreshRecap(self):
        for widget in self.timelineRows:
            widget.Hide()
        self.timelineRows = []

        if not hasattr(chrmgr, "GetDeathRecap"):
            return

        recap = chrmgr.GetDeathRecap()
        if not recap or len(recap) < 5:
            return

        killerName, fatalDmg, fatalFlag, recentTotal, hits = recap[:5]

        # Flag format
        flagStr = ""
        if fatalFlag & (1 << 5): # CRITICAL
            flagStr = " [Kritik]" if self.language == "tr" else " [Critical]"
        elif fatalFlag & (1 << 4): # PENETRATE
            flagStr = " [Delici]" if self.language == "tr" else " [Pierce]"
        elif fatalFlag & (1 << 1): # POISON
            flagStr = " [Zehir]" if self.language == "tr" else " [Poison]"

        self.killerLabel.SetText(self.Text(f"Katil: {killerName}", f"Killer: {killerName}"))
        self.fatalDmgLabel.SetText(self.Text(f"Ölümcül Darbe: {fatalDmg:,} Hasar{flagStr}", f"Fatal Blow: {fatalDmg:,} Damage{flagStr}"))
        self.recentTotalLabel.SetText(self.Text(f"Son 5 saniyede alınan toplam hasar: {recentTotal:,}", f"Recent 5s Damage Taken: {recentTotal:,}"))

        # Render rows
        rowY = 4
        for hit in hits[:8]:
            if len(hit) < 4:
                continue
            attacker, dam, flag, timeAgoMs = hit[:4]
            hFlagStr = ""
            if flag & (1 << 5):
                hFlagStr = " (Kritik)" if self.language == "tr" else " (Crit)"
            elif flag & (1 << 4):
                hFlagStr = " (Delici)" if self.language == "tr" else " (Pierce)"
            elif flag & (1 << 1):
                hFlagStr = " (Zehir)" if self.language == "tr" else " (Poison)"

            rowBar = ui.Bar()
            rowBar.SetParent(self.timelineContainer)
            rowBar.SetPosition(4, rowY)
            rowBar.SetSize(440, 20)
            rowBar.SetColor(0xFF1B2330 if (len(self.timelineRows) % 2 == 0) else 0xFF171D27)
            rowBar.Show()
            self.timelineRows.append(rowBar)

            c1 = ui.TextLine()
            c1.SetParent(rowBar)
            c1.SetPosition(6, 2)
            c1.SetText(attacker)
            c1.SetPackedFontColor(0xFFE2E8F0)
            c1.Show()
            self.timelineRows.append(c1)

            c2 = ui.TextLine()
            c2.SetParent(rowBar)
            c2.SetPosition(206, 2)
            c2.SetText(f"-{dam:,}{hFlagStr}")
            c2.SetPackedFontColor(0xFFF87171 if (flag & (1 << 5)) else 0xFFFCA5A5)
            c2.Show()
            self.timelineRows.append(c2)

            c3 = ui.TextLine()
            c3.SetParent(rowBar)
            c3.SetPosition(346, 2)
            secAgo = timeAgoMs / 1000.0
            c3.SetText(f"-{secAgo:.1f}s")
            c3.SetPackedFontColor(0xFF94A3B8)
            c3.Show()
            self.timelineRows.append(c3)

            rowY += 24

    def Open(self):
        self.RefreshRecap()
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

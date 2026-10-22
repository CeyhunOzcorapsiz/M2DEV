# -*- coding: utf-8 -*-
"""
M2DEV — Anlık DPS Ölçer ve Seans Analiz Paneli (D3.2)
Antrenman kuklası, boss ve açık dünya farmında gerçek zamanlı DPS, pik DPS ve kritik oranı ölçümü.
"""
import app
import ui
import chrmgr
import uimodern
import wndMgr


class DPSMeterWindow(ui.BoardWithTitleBar):
    WIDTH = 340
    HEIGHT = 220

    def __init__(self, interface=None):
        ui.BoardWithTitleBar.__init__(self)
        self.interface = interface
        self.language = "en" if app.GetLocalePath().replace("\\", "/").rstrip("/").endswith("/en") else "tr"
        self.lastUpdate = 0
        self.isPaused = False
        self.children = []

        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetPosition(wndMgr.GetScreenWidth() - self.WIDTH - 20, 180)
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName(self.Text("DPS Ölçer & Seans Analizi", "DPS Meter & Combat Tracker"))
        self.SetCloseEvent(self.Close)

        self._BuildUI()
        self.Hide()

    def Text(self, tr, en):
        return tr if self.language == "tr" else en

    def _BuildUI(self):
        # 1. Main Stats Box (Glassmorphic dark background)
        statBox = ui.Bar()
        statBox.SetParent(self)
        statBox.SetPosition(12, 36)
        statBox.SetSize(316, 126)
        statBox.SetColor(0xFF141A23)
        statBox.Show()
        self.children.append(statBox)

        # A. Large Live DPS text
        self.dpsLabel = ui.TextLine()
        self.dpsLabel.SetParent(statBox)
        self.dpsLabel.SetPosition(14, 10)
        self.dpsLabel.SetText("DPS: 0")
        self.dpsLabel.SetPackedFontColor(0xFFF6C343) # vibrant gold
        self.dpsLabel.Show()
        self.children.append(self.dpsLabel)

        # B. Peak DPS
        self.peakDpsLabel = ui.TextLine()
        self.peakDpsLabel.SetParent(statBox)
        self.peakDpsLabel.SetPosition(180, 10)
        self.peakDpsLabel.SetText(self.Text("Zirve: 0", "Peak: 0"))
        self.peakDpsLabel.SetPackedFontColor(0xFF38BDF8) # sky blue
        self.peakDpsLabel.Show()
        self.children.append(self.peakDpsLabel)

        # C. Total Damage & Time
        self.totalDmgLabel = ui.TextLine()
        self.totalDmgLabel.SetParent(statBox)
        self.totalDmgLabel.SetPosition(14, 38)
        self.totalDmgLabel.SetText(self.Text("Toplam Hasar: 0", "Total Damage: 0"))
        self.totalDmgLabel.SetPackedFontColor(0xFFE2E8F0)
        self.totalDmgLabel.Show()
        self.children.append(self.totalDmgLabel)

        self.timeLabel = ui.TextLine()
        self.timeLabel.SetParent(statBox)
        self.timeLabel.SetPosition(180, 38)
        self.timeLabel.SetText(self.Text("Süre: 00:00", "Time: 00:00"))
        self.timeLabel.SetPackedFontColor(0xFF94A3B8)
        self.timeLabel.Show()
        self.children.append(self.timeLabel)

        # D. Average DPS
        self.avgDpsLabel = ui.TextLine()
        self.avgDpsLabel.SetParent(statBox)
        self.avgDpsLabel.SetPosition(14, 66)
        self.avgDpsLabel.SetText(self.Text("Ortalama DPS: 0", "Average DPS: 0"))
        self.avgDpsLabel.SetPackedFontColor(0xFFCBD5E1)
        self.avgDpsLabel.Show()
        self.children.append(self.avgDpsLabel)

        # E. Hit breakdown (Hits, Crits, Pierces)
        self.hitBreakdownLabel = ui.TextLine()
        self.hitBreakdownLabel.SetParent(statBox)
        self.hitBreakdownLabel.SetPosition(14, 94)
        self.hitBreakdownLabel.SetText(self.Text("Vuruş: 0 (Kritik: %0 | Delici: %0)", "Hits: 0 (Crit: 0% | Pierce: 0%)"))
        self.hitBreakdownLabel.SetPackedFontColor(0xFF86EFAC) # soft green
        self.hitBreakdownLabel.Show()
        self.children.append(self.hitBreakdownLabel)

        # 2. Control Buttons
        resetBtn = uimodern.CreateButton("secondary", "compact")
        resetBtn.SetParent(self)
        resetBtn.SetPosition(14, 172)
        resetBtn.SetText(self.Text("Sıfırla", "Reset"))
        resetBtn.SetEvent(self._OnReset)
        resetBtn.Show()
        self.children.append(resetBtn)

        self.pauseBtn = uimodern.CreateButton("secondary", "compact")
        self.pauseBtn.SetParent(self)
        self.pauseBtn.SetPosition(120, 172)
        self.pauseBtn.SetText(self.Text("Durdur", "Pause"))
        self.pauseBtn.SetEvent(self._OnTogglePause)
        self.pauseBtn.Show()
        self.children.append(self.pauseBtn)

        closeBtn = uimodern.CreateButton("secondary", "compact")
        closeBtn.SetParent(self)
        closeBtn.SetPosition(226, 172)
        closeBtn.SetText(self.Text("Kapat", "Close"))
        closeBtn.SetEvent(self.Close)
        closeBtn.Show()
        self.children.append(closeBtn)

    def _OnReset(self):
        if hasattr(chrmgr, "ResetDPSSession"):
            chrmgr.ResetDPSSession()
        self.isPaused = False
        self.pauseBtn.SetText(self.Text("Durdur", "Pause"))
        self._RefreshLabels(0, 0, 0, 0, 0, 0, 0, 0)

    def _OnTogglePause(self):
        self.isPaused = not self.isPaused
        if hasattr(chrmgr, "ToggleDPSSession"):
            chrmgr.ToggleDPSSession(not self.isPaused)
        self.pauseBtn.SetText(self.Text("Devam Et", "Resume") if self.isPaused else self.Text("Durdur", "Pause"))

    def _RefreshLabels(self, totalDmg, elapsedSec, curDPS, avgDPS, peakDPS, hits, crits, pierces):
        critPct = int((crits * 100.0) / hits) if hits > 0 else 0
        piercePct = int((pierces * 100.0) / hits) if hits > 0 else 0
        mins = elapsedSec // 60
        secs = elapsedSec % 60

        self.dpsLabel.SetText(f"DPS: {curDPS:,}")
        self.peakDpsLabel.SetText(self.Text(f"Zirve: {peakDPS:,}", f"Peak: {peakDPS:,}"))
        self.totalDmgLabel.SetText(self.Text(f"Toplam Hasar: {totalDmg:,}", f"Total Damage: {totalDmg:,}"))
        self.timeLabel.SetText(self.Text(f"Süre: {mins:02d}:{secs:02d}", f"Time: {mins:02d}:{secs:02d}"))
        self.avgDpsLabel.SetText(self.Text(f"Ortalama DPS: {avgDPS:,}", f"Average DPS: {avgDPS:,}"))
        self.hitBreakdownLabel.SetText(
            self.Text(
                f"Vuruş: {hits} (Kritik: %{critPct} | Delici: %{piercePct})",
                f"Hits: {hits} (Crit: {critPct}% | Pierce: {piercePct}%)",
            )
        )

    def OnUpdate(self):
        curTime = app.GetTime()
        if curTime - self.lastUpdate < 0.2:
            return
        self.lastUpdate = curTime

        if hasattr(chrmgr, "GetDPSStats"):
            stats = chrmgr.GetDPSStats()
            if stats and len(stats) >= 8:
                self._RefreshLabels(*stats[:8])

    def Open(self):
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

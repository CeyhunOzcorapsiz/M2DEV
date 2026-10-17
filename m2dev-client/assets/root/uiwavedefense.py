# -*- coding: utf-8 -*-
"""
uiwavedefense.py — Kristal Savunma Dalgası ve Grup Arenası HUD Widget'ı (C3)
Merkezdeki kutsal kristali koruma, dalga sayacı, canavar takipçisi ve parti koordinasyonu.
"""

import ui
import app
import snd
import chat
import wndMgr
import localeInfo
from uimodern import ModernBoardWithTitleBar, ModernButton, COLORS

MAX_WAVES = 20

WAVE_LORE = {
    1: "Dalga 1: Çırak Canavarların Hücumu",
    5: "Dalga 5: Mini-Boss — Ork Komutanı Baskını!",
    10: "Dalga 10: Zindan Bossu — Ateş Lordu Yaklaşıyor!",
    15: "Dalga 15: Kaos Golemleri ve Zehirli Yaratıklar!",
    20: "Dalga 20: FİNAL — Kadim Ejderha İstilası!",
}

class WaveDefenseWidget(ui.Window):
    WIDTH = 340
    HEIGHT = 146

    def __init__(self):
        ui.Window.__init__(self)
        self.SetSize(self.WIDTH, self.HEIGHT)
        # Position at top right under minimap
        sw = wndMgr.GetScreenWidth()
        self.SetPosition(sw - self.WIDTH - 20, 180)
        self.AddFlag("movable")
        self.AddFlag("float")

        self.currentWave = 1
        self.crystalHp = 100
        self.maxCrystalHp = 100
        self.remainingMonsters = 25
        self.totalMonsters = 25
        self.waveStartTime = 0.0

        self.__BuildUI()

    def __del__(self):
        ui.Window.__del__(self)

    def __BuildUI(self):
        # Background Panel
        self.bg = ui.Bar()
        self.bg.SetParent(self)
        self.bg.SetPosition(0, 0)
        self.bg.SetSize(self.WIDTH, self.HEIGHT)
        self.bg.SetColor(0xcc0b1320)
        self.bg.Show()

        # Title bar
        title = ui.TextLine()
        title.SetParent(self.bg)
        title.SetPosition(10, 6)
        title.SetText("KRİSTAL SAVUNMA ARENASI")
        title.Show()

        # Close btn
        self.btnClose = ModernButton()
        self.btnClose.SetParent(self.bg)
        self.btnClose.SetPosition(self.WIDTH - 24, 6)
        self.btnClose.SetSize(16, 16)
        self.btnClose.SetText("X")
        self.btnClose.SetEvent(ui.__mem_func__(self.Close))
        self.btnClose.Show()

        # Wave and Monster text
        self.lblWave = ui.TextLine()
        self.lblWave.SetParent(self.bg)
        self.lblWave.SetPosition(10, 26)
        self.lblWave.Show()

        self.lblMonsters = ui.TextLine()
        self.lblMonsters.SetParent(self.bg)
        self.lblMonsters.SetPosition(200, 26)
        self.lblMonsters.Show()

        # Crystal HP Bar Label & Gauge
        lblCrystal = ui.TextLine()
        lblCrystal.SetParent(self.bg)
        lblCrystal.SetPosition(10, 48)
        lblCrystal.SetText("Kutsal Kristal Dayanıklılığı:")
        lblCrystal.Show()

        gaugeBg = ui.Bar()
        gaugeBg.SetParent(self.bg)
        gaugeBg.SetPosition(10, 66)
        gaugeBg.SetSize(self.WIDTH - 20, 14)
        gaugeBg.SetColor(0x66000000)
        gaugeBg.Show()
        self.gaugeBg = gaugeBg

        self.gaugeFill = ui.Bar()
        self.gaugeFill.SetParent(gaugeBg)
        self.gaugeFill.SetPosition(0, 0)
        self.gaugeFill.SetSize(self.WIDTH - 20, 14)
        self.gaugeFill.SetColor(0xff2e7d32)  # Healthy Green
        self.gaugeFill.Show()

        self.lblHpText = ui.TextLine()
        self.lblHpText.SetParent(gaugeBg)
        self.lblHpText.SetPosition(130, 0)
        self.lblHpText.Show()

        # Threat announcement
        self.lblThreat = ui.TextLine()
        self.lblThreat.SetParent(self.bg)
        self.lblThreat.SetPosition(10, 86)
        self.lblThreat.Show()

        # Bottom Action Buttons
        self.btnStartNext = ModernButton()
        self.btnStartNext.SetParent(self.bg)
        self.btnStartNext.SetPosition(10, 110)
        self.btnStartNext.SetSize(155, 24)
        self.btnStartNext.SetText("Erken Dalga (+EXP)")
        self.btnStartNext.SetEvent(ui.__mem_func__(self.TriggerNextWave))
        self.btnStartNext.Show()

        self.btnTactics = ModernButton()
        self.btnTactics.SetParent(self.bg)
        self.btnTactics.SetPosition(175, 110)
        self.btnTactics.SetSize(155, 24)
        self.btnTactics.SetText("Savunma Taktikleri")
        self.btnTactics.SetEvent(ui.__mem_func__(self.ShowTactics))
        self.btnTactics.Show()

        self.__RefreshWidget()

    def TriggerNextWave(self):
        if self.currentWave < MAX_WAVES:
            self.currentWave += 1
            self.totalMonsters = 20 + self.currentWave * 5
            self.remainingMonsters = self.totalMonsters
            self.waveStartTime = app.GetTime()
            try:
                snd.PlaySound("sound/ui/pickup.wav")
            except Exception:
                pass
            lore = WAVE_LORE.get(self.currentWave, "Dalga %d Başladı! Kristali Koru!" % self.currentWave)
            chat.AppendChat(chat.CHAT_TYPE_NOTICE, "[Savunma Dalgası] " + lore)
            self.__RefreshWidget()
        else:
            chat.AppendChat(chat.CHAT_TYPE_NOTICE, "[Savunma Dalgası] Tüm 20 dalga tamamlandı! Savunma zaferle bitti!")

    def ShowTactics(self):
        chat.AppendChat(chat.CHAT_TYPE_INFO, "[Taktik] Tanklar canavarları kristalden uzaklaştırmalı; şamanlar koruma kalkanı sağlamalıdır.")

    def DamageCrystal(self, damage):
        self.crystalHp = max(0, self.crystalHp - damage)
        self.__RefreshWidget()
        if self.crystalHp <= 0:
            chat.AppendChat(chat.CHAT_TYPE_NOTICE, "[Savunma Dalgası] Kutsal Kristal yıkıldı! Savunma başarısız oldu!")

    def DefeatMonster(self):
        if self.remainingMonsters > 0:
            self.remainingMonsters -= 1
            self.__RefreshWidget()
            if self.remainingMonsters <= 0:
                chat.AppendChat(chat.CHAT_TYPE_INFO, "[Savunma Dalgası] Dalga %d canavarları temizlendi!" % self.currentWave)

    def __RefreshWidget(self):
        self.lblWave.SetText("Dalga: %d / %d" % (self.currentWave, MAX_WAVES))
        self.lblMonsters.SetText("Canavarlar: %d / %d" % (self.remainingMonsters, self.totalMonsters))

        # Crystal HP Gauge
        pct = (self.crystalHp * 100) // max(1, self.maxCrystalHp)
        self.lblHpText.SetText("%%%d HP" % pct)
        fillW = ((self.WIDTH - 20) * pct) // 100
        self.gaugeFill.SetSize(fillW, 14)

        if pct > 50:
            self.gaugeFill.SetColor(0xff2e7d32)  # Green
        elif pct > 25:
            self.gaugeFill.SetColor(0xffff9800)  # Orange
        else:
            self.gaugeFill.SetColor(0xffe53935)  # Red

        lore = WAVE_LORE.get(self.currentWave, "Dalga %d Devam Ediyor..." % self.currentWave)
        self.lblThreat.SetText(lore[:38])

    def Open(self):
        self.Show()
        self.SetTop()
        self.__RefreshWidget()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

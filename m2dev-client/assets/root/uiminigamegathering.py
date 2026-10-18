# -*- coding: utf-8 -*-
"""
uiminigamegathering.py — Balıkçılık ve Madencilik Yan Meslek Mini-Oyunu (C4.3)
Zamanlama ve beceri odaklı gösterge çubuğu, kusursuz vuruş (perfect hit)
ve ustalık seviyesi ilerlemesi ile aktif yan meslek deneyimi.
"""

import os
import json
import math
import ui
import app
import snd
import chat
import wndMgr
import localeInfo
from uimodern import ModernBoardWithTitleBar, CreateButton, COLORS

CONFIG_FILE = "config/gathering_mastery.json"

MODE_FISHING = 1
MODE_MINING = 2

REWARDS_FISHING = {
    "perfect": ("Altın Sudak & Beyaz İnci", 50),
    "good": ("Taze Sudak Balığı", 20),
    "miss": ("Balık misinadan kurtuldu!", 5),
}

REWARDS_MINING = {
    "perfect": ("Kusursuz Saf Kristal Cevheri", 50),
    "good": ("İşlenmemiş Bakır / Demir Cevheri", 20),
    "miss": ("Damardan taş koptu, cevher çıkmadı!", 5),
}

class GatheringMinigameWindow(ModernBoardWithTitleBar):
    WIDTH = 500
    HEIGHT = 320
    BAR_WIDTH = 380
    BAR_HEIGHT = 24

    def __init__(self):
        ModernBoardWithTitleBar.__init__(self)
        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")

        self.mode = MODE_FISHING
        self.isPlaying = True
        self.indicatorPos = 0.0  # 0.0 to 1.0
        self.indicatorSpeed = 1.6  # cycles per second
        self.fishingMastery = 1
        self.fishingExp = 0
        self.miningMastery = 1
        self.miningExp = 0

        self.__LoadConfig()
        self.__BuildUI()
        self.SetCloseEvent(self.Close)
        self.StartGame(MODE_FISHING)

    def __del__(self):
        ModernBoardWithTitleBar.__del__(self)

    def __LoadConfig(self):
        try:
            if not os.path.exists("config"):
                os.makedirs("config")
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    self.fishingMastery = data.get("fishing_level", 1)
                    self.fishingExp = data.get("fishing_exp", 0)
                    self.miningMastery = data.get("mining_level", 1)
                    self.miningExp = data.get("mining_exp", 0)
        except Exception:
            pass

    def __SaveConfig(self):
        try:
            if not os.path.exists("config"):
                os.makedirs("config")
            data = {
                "fishing_level": self.fishingMastery,
                "fishing_exp": self.fishingExp,
                "mining_level": self.miningMastery,
                "mining_exp": self.miningExp,
            }
            with open(CONFIG_FILE, "w") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def __BuildUI(self):
        # Header / Mastery Bar
        self.masteryBar = ui.Bar()
        self.masteryBar.SetParent(self)
        self.masteryBar.SetPosition(16, 36)
        self.masteryBar.SetSize(self.WIDTH - 32, 28)
        self.masteryBar.SetColor(0x33101c2e)
        self.masteryBar.Show()

        self.lblMastery = ui.TextLine()
        self.lblMastery.SetParent(self.masteryBar)
        self.lblMastery.SetPosition(12, 6)
        self.lblMastery.Show()

        # Instruction text
        self.lblInstruction = ui.TextLine()
        self.lblInstruction.SetParent(self)
        self.lblInstruction.SetPosition(self.WIDTH // 2 - 120, 74)
        self.lblInstruction.SetText("İbre yeşil ve altın bölgedeyken SPACE'e bas!")
        self.lblInstruction.Show()

        # Rhythm / Timing Bar Container
        bx = (self.WIDTH - self.BAR_WIDTH) // 2
        by = 100

        self.barContainer = ui.Bar()
        self.barContainer.SetParent(self)
        self.barContainer.SetPosition(bx, by)
        self.barContainer.SetSize(self.BAR_WIDTH, self.BAR_HEIGHT)
        self.barContainer.SetColor(0x66111a26)
        self.barContainer.Show()

        # Target Zone: Green (35% to 65% of BAR_WIDTH)
        # width = 30% of 380 = 114
        greenW = int(self.BAR_WIDTH * 0.30)
        greenX = int(self.BAR_WIDTH * 0.35)
        self.zoneGreen = ui.Bar()
        self.zoneGreen.SetParent(self.barContainer)
        self.zoneGreen.SetPosition(greenX, 0)
        self.zoneGreen.SetSize(greenW, self.BAR_HEIGHT)
        self.zoneGreen.SetColor(0x882e7d32)  # Green
        self.zoneGreen.Show()

        # Perfect Zone: Gold (46% to 54% of BAR_WIDTH)
        # width = 8% of 380 = ~30
        goldW = int(self.BAR_WIDTH * 0.08)
        goldX = int(self.BAR_WIDTH * 0.46)
        self.zoneGold = ui.Bar()
        self.zoneGold.SetParent(self.barContainer)
        self.zoneGold.SetPosition(goldX, 0)
        self.zoneGold.SetSize(goldW, self.BAR_HEIGHT)
        self.zoneGold.SetColor(0xccfbc02d)  # Gold
        self.zoneGold.Show()

        # Moving Pointer Needle
        self.pointer = ui.Bar()
        self.pointer.SetParent(self.barContainer)
        self.pointer.SetPosition(0, -3)
        self.pointer.SetSize(6, self.BAR_HEIGHT + 6)
        self.pointer.SetColor(0xffffffff)  # Bright White Needle
        self.pointer.Show()

        # Big Strike / Catch Button
        self.btnAction = CreateButton()
        self.btnAction.SetParent(self)
        self.btnAction.SetPosition(bx, 138)
        self.btnAction.SetSize(self.BAR_WIDTH, 42)
        self.btnAction.SetText("YAKALA / VUR (SPACE)")
        self.btnAction.SetEvent(ui.__mem_func__(self.__PerformAction))
        self.btnAction.Show()

        # Result Card Box
        self.resultCard = ui.Bar()
        self.resultCard.SetParent(self)
        self.resultCard.SetPosition(16, 192)
        self.resultCard.SetSize(self.WIDTH - 32, 70)
        self.resultCard.SetColor(0x33000000)
        self.resultCard.Show()

        self.lblOutcome = ui.TextLine()
        self.lblOutcome.SetParent(self.resultCard)
        self.lblOutcome.SetPosition(14, 10)
        self.lblOutcome.SetText("Hazır! Bekleniyor...")
        self.lblOutcome.Show()

        self.lblReward = ui.TextLine()
        self.lblReward.SetParent(self.resultCard)
        self.lblReward.SetPosition(14, 34)
        self.lblReward.Show()

        # Bottom retry / mode button
        self.btnRetry = CreateButton()
        self.btnRetry.SetParent(self)
        self.btnRetry.SetPosition(16, 274)
        self.btnRetry.SetSize(self.WIDTH - 32, 28)
        self.btnRetry.SetText("Yeniden Başlat")
        self.btnRetry.SetEvent(ui.__mem_func__(self.__RestartRound))
        self.btnRetry.Show()

    def StartGame(self, mode):
        self.mode = mode
        if mode == MODE_FISHING:
            self.SetTitleName("Balıkçılık Alıştırması (Eşya Vermez)")
            lvl = self.fishingMastery
            exp = self.fishingExp
            titleName = "Balıkçılık"
        else:
            self.SetTitleName("Madencilik Alıştırması (Eşya Vermez)")
            lvl = self.miningMastery
            exp = self.miningExp
            titleName = "Madencilik"

        self.lblMastery.SetText("%s Ustalığı: Seviye %d | Yerel alıştırma puanı: %d / %d DP" % (titleName, lvl, exp, lvl * 200))
        self.__RestartRound()

    def __RestartRound(self):
        self.isPlaying = True
        self.btnAction.Enable()
        self.resultCard.SetColor(0x33000000)
        self.lblOutcome.SetText("Odaklan... İbre yeşil veya altın bölgeye girdiğinde butona bas!")
        self.lblReward.SetText("")

    def __PerformAction(self):
        if not self.isPlaying:
            return

        self.isPlaying = False
        self.btnAction.Disable()

        # Determine accuracy
        # 0.46 to 0.54 is Perfect, 0.35 to 0.65 is Good, else Miss
        pos = self.indicatorPos
        rewards = REWARDS_FISHING if self.mode == MODE_FISHING else REWARDS_MINING

        if 0.46 <= pos <= 0.54:
            # PERFECT!
            itemReward, expGain = rewards["perfect"]
            self.resultCard.SetColor(0x442e7d32)  # Green
            self.lblOutcome.SetText("★ KUSURSUZ VURUŞ! (PERFECT) ★")
            self.lblReward.SetText("Örnek: %s (+%d Alıştırma Puanı)" % (itemReward, expGain))
            self.__AddExp(expGain)
            try:
                snd.PlaySound("sound/ui/pickup.wav")
            except Exception:
                pass
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Yan Meslek] Kusursuz başarı! %s örneği; gerçek eşya verilmedi." % itemReward)
        elif 0.35 <= pos <= 0.65:
            # GOOD!
            itemReward, expGain = rewards["good"]
            self.resultCard.SetColor(0x441b4d2e)  # Medium Green
            self.lblOutcome.SetText("BAŞARILI AV!")
            self.lblReward.SetText("Örnek: %s (+%d Alıştırma Puanı)" % (itemReward, expGain))
            self.__AddExp(expGain)
            try:
                snd.PlaySound("sound/ui/pickup.wav")
            except Exception:
                pass
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Yan Meslek] Başarılı! %s örneği; gerçek eşya verilmedi." % itemReward)
        else:
            # MISS!
            itemReward, expGain = rewards["miss"]
            self.resultCard.SetColor(0x444d1b1b)  # Red
            self.lblOutcome.SetText("ISKA! ZAMANLAMA KAÇTI!")
            self.lblReward.SetText(itemReward)
            self.__AddExp(expGain)
            try:
                snd.PlaySound("sound/ui/loginfailure.wav")
            except Exception:
                pass
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Yan Meslek] Iskaladın! " + itemReward)

    def __AddExp(self, amount):
        if self.mode == MODE_FISHING:
            self.fishingExp += amount
            req = self.fishingMastery * 200
            if self.fishingExp >= req and self.fishingMastery < 10:
                self.fishingMastery += 1
                self.fishingExp -= req
                chat.AppendChat(chat.CHAT_TYPE_NOTICE, "[Yan Meslek] Tebrikler! Balıkçılık Ustalığın Seviye %d oldu!" % self.fishingMastery)
            title = "Balıkçılık"
            lvl = self.fishingMastery
            exp = self.fishingExp
        else:
            self.miningExp += amount
            req = self.miningMastery * 200
            if self.miningExp >= req and self.miningMastery < 10:
                self.miningMastery += 1
                self.miningExp -= req
                chat.AppendChat(chat.CHAT_TYPE_NOTICE, "[Yan Meslek] Tebrikler! Madencilik Ustalığın Seviye %d oldu!" % self.miningMastery)
            title = "Madencilik"
            lvl = self.miningMastery
            exp = self.miningExp

        self.lblMastery.SetText("%s Ustalığı: Seviye %d | Yerel alıştırma puanı: %d / %d DP" % (title, lvl, exp, lvl * 200))
        self.__SaveConfig()

    def OnUpdate(self):
        if self.isPlaying:
            t = app.GetTime() * self.indicatorSpeed
            # Sine wave oscillation between 0.0 and 1.0
            self.indicatorPos = (math.sin(t * 3.14159) + 1.0) * 0.5
            px = int(self.indicatorPos * (self.BAR_WIDTH - 6))
            self.pointer.SetPosition(px, -3)

    def Open(self, mode=MODE_FISHING):
        self.StartGame(mode)
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def OnKeyDown(self, key):
        if key == app.DIK_SPACE:
            self.__PerformAction()
            return True
        return False

    def OnPressEscapeKey(self):
        self.Close()
        return True

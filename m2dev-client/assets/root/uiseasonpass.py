# -*- coding: utf-8 -*-
"""
uiseasonpass.py — Ücretsiz Sezon Yolculuğu ve Görevler Arayüzü (D5.3)
30 Seviyeli tamamen ücretsiz, PvE ve zindan/içerik tamamlama odaklı sezon bileti.
"""

import os
import json
import ui
import app
import snd
import chat
import wndMgr
import localeInfo
import seasondata
from uimodern import ModernBoardWithTitleBar, ModernButton, ModernScrollbar, COLORS

CONFIG_FILE = "config/season_progress.json"

DEFAULT_PROGRESS = {
    "tier": 4,
    "exp": 650,
    "claimed": [1, 2],
    "missions": {
        "d1": 32,
        "d2": 1,
        "d3": 2,
        "d4": 0,
        "d5": 14,
        "d6": 1,
        "w1": 180,
        "w2": 4,
        "w3": 7,
        "w4": 3,
    }
}

class SeasonPassWindow(ModernBoardWithTitleBar):
    WIDTH = 640
    HEIGHT = 480
    TIER_PAGE_SIZE = 6
    MISSION_PAGE_SIZE = 5

    TAB_REWARDS = 1
    TAB_MISSIONS = 2

    def __init__(self):
        ModernBoardWithTitleBar.__init__(self)
        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitle("Sezon Yolculuğu: %s" % seasondata.SEASON_TITLE)

        self.currentTab = self.TAB_REWARDS
        self.curTier = 1
        self.curExp = 0
        self.claimedTiers = set()
        self.missions = {}
        self.scrollPos = 0

        self.__LoadConfig()
        self.__BuildUI()
        self.__RefreshView()

    def __del__(self):
        ModernBoardWithTitleBar.__del__(self)

    def __LoadConfig(self):
        try:
            if not os.path.exists("config"):
                os.makedirs("config")
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    self.curTier = data.get("tier", 1)
                    self.curExp = data.get("exp", 0)
                    self.claimedTiers = set(data.get("claimed", []))
                    self.missions = data.get("missions", DEFAULT_PROGRESS["missions"])
            else:
                self.curTier = DEFAULT_PROGRESS["tier"]
                self.curExp = DEFAULT_PROGRESS["exp"]
                self.claimedTiers = set(DEFAULT_PROGRESS["claimed"])
                self.missions = dict(DEFAULT_PROGRESS["missions"])
                self.__SaveConfig()
        except Exception:
            self.curTier = 1
            self.curExp = 0
            self.claimedTiers = set()
            self.missions = {}

    def __SaveConfig(self):
        try:
            if not os.path.exists("config"):
                os.makedirs("config")
            data = {
                "tier": self.curTier,
                "exp": self.curExp,
                "claimed": list(self.claimedTiers),
                "missions": self.missions,
            }
            with open(CONFIG_FILE, "w") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def __BuildUI(self):
        # Header / Status Card (Top)
        self.headerBar = ui.Bar()
        self.headerBar.SetParent(self)
        self.headerBar.SetPosition(16, 36)
        self.headerBar.SetSize(self.WIDTH - 32, 54)
        self.headerBar.SetColor(0x33101c2e)
        self.headerBar.Show()

        self.lblCurrentLevel = ui.TextLine()
        self.lblCurrentLevel.SetParent(self.headerBar)
        self.lblCurrentLevel.SetPosition(14, 8)
        self.lblCurrentLevel.Show()

        self.lblRemaining = ui.TextLine()
        self.lblRemaining.SetParent(self.headerBar)
        self.lblRemaining.SetPosition(self.WIDTH - 180, 8)
        self.lblRemaining.SetText("Kalan Süre: %d Gün" % seasondata.SEASON_DURATION_DAYS)
        self.lblRemaining.Show()

        # Gauge Bar
        gaugeBg = ui.Bar()
        gaugeBg.SetParent(self.headerBar)
        gaugeBg.SetPosition(14, 28)
        gaugeBg.SetSize(self.WIDTH - 60, 16)
        gaugeBg.SetColor(0x55000000)
        gaugeBg.Show()
        self.gaugeBg = gaugeBg

        self.gaugeFill = ui.Bar()
        self.gaugeFill.SetParent(gaugeBg)
        self.gaugeFill.SetPosition(0, 0)
        self.gaugeFill.SetSize(100, 16)
        self.gaugeFill.SetColor(0x992471a3)
        self.gaugeFill.Show()

        self.lblGaugeText = ui.TextLine()
        self.lblGaugeText.SetParent(gaugeBg)
        self.lblGaugeText.SetPosition(220, 1)
        self.lblGaugeText.Show()

        # Navigation Tabs
        self.btnTabRewards = ModernButton()
        self.btnTabRewards.SetParent(self)
        self.btnTabRewards.SetPosition(16, 98)
        self.btnTabRewards.SetSize(150, 26)
        self.btnTabRewards.SetText("Sezon Ödülleri (30)")
        self.btnTabRewards.SetEvent(lambda: self.__SwitchTab(self.TAB_REWARDS))
        self.btnTabRewards.Show()

        self.btnTabMissions = ModernButton()
        self.btnTabMissions.SetParent(self)
        self.btnTabMissions.SetPosition(172, 98)
        self.btnTabMissions.SetSize(150, 26)
        self.btnTabMissions.SetText("Sezon Görevleri")
        self.btnTabMissions.SetEvent(lambda: self.__SwitchTab(self.TAB_MISSIONS))
        self.btnTabMissions.Show()

        # Content Panel
        self.contentPanel = ui.Bar()
        self.contentPanel.SetParent(self)
        self.contentPanel.SetPosition(16, 130)
        self.contentPanel.SetSize(self.WIDTH - 32, 332)
        self.contentPanel.SetColor(0x330b1320)
        self.contentPanel.Show()

        # Build Reward Rows
        self.rewardRows = []
        for i in range(self.TIER_PAGE_SIZE):
            rowBar = ui.Bar()
            rowBar.SetParent(self.contentPanel)
            rowBar.SetPosition(8, 8 + i * 52)
            rowBar.SetSize(self.WIDTH - 64, 46)
            rowBar.SetColor(0x22182234)
            rowBar.Show()

            tierBadge = ui.TextLine()
            tierBadge.SetParent(rowBar)
            tierBadge.SetPosition(12, 14)
            tierBadge.Show()

            nameText = ui.TextLine()
            nameText.SetParent(rowBar)
            nameText.SetPosition(90, 6)
            nameText.Show()

            descText = ui.TextLine()
            descText.SetParent(rowBar)
            descText.SetPosition(90, 24)
            descText.Show()

            btnClaim = ModernButton()
            btnClaim.SetParent(rowBar)
            btnClaim.SetPosition(440, 10)
            btnClaim.SetSize(100, 26)
            btnClaim.SetText("Ödülü Al")
            btnClaim.SetEvent(lambda idx=i: self.__ClaimRewardByRow(idx))
            btnClaim.Show()

            self.rewardRows.append({
                "bar": rowBar,
                "tier": tierBadge,
                "name": nameText,
                "desc": descText,
                "btn": btnClaim,
                "tierIndex": None,
            })

        # Build Mission Rows
        self.missionRows = []
        for i in range(self.MISSION_PAGE_SIZE):
            rowBar = ui.Bar()
            rowBar.SetParent(self.contentPanel)
            rowBar.SetPosition(8, 8 + i * 62)
            rowBar.SetSize(self.WIDTH - 64, 56)
            rowBar.SetColor(0x22182234)
            rowBar.Hide()

            tagBadge = ui.TextLine()
            tagBadge.SetParent(rowBar)
            tagBadge.SetPosition(12, 10)
            tagBadge.Show()

            nameText = ui.TextLine()
            nameText.SetParent(rowBar)
            nameText.SetPosition(90, 8)
            nameText.Show()

            descText = ui.TextLine()
            descText.SetParent(rowBar)
            descText.SetPosition(90, 28)
            descText.Show()

            progText = ui.TextLine()
            progText.SetParent(rowBar)
            progText.SetPosition(440, 12)
            progText.Show()

            expText = ui.TextLine()
            expText.SetParent(rowBar)
            expText.SetPosition(440, 30)
            expText.Show()

            self.missionRows.append({
                "bar": rowBar,
                "tag": tagBadge,
                "name": nameText,
                "desc": descText,
                "prog": progText,
                "exp": expText,
            })

        # Scrollbar
        self.scrollbar = ModernScrollbar()
        self.scrollbar.SetParent(self.contentPanel)
        self.scrollbar.SetPosition(self.WIDTH - 52, 8)
        self.scrollbar.SetScrollBarSize(316)
        self.scrollbar.SetScrollEvent(ui.__mem_func__(self.__OnScroll))
        self.scrollbar.Show()

    def __SwitchTab(self, tab):
        self.currentTab = tab
        self.scrollPos = 0
        self.scrollbar.SetPos(0.0)
        self.__RefreshView()

    def __OnScroll(self):
        pos = self.scrollbar.GetPos()
        if self.currentTab == self.TAB_REWARDS:
            maxScroll = max(0, seasondata.MAX_TIER - self.TIER_PAGE_SIZE)
        else:
            allMissions = seasondata.DAILY_MISSIONS + seasondata.WEEKLY_MISSIONS
            maxScroll = max(0, len(allMissions) - self.MISSION_PAGE_SIZE)
        self.scrollPos = int(pos * maxScroll)
        self.__RefreshView()

    def __RefreshView(self):
        # Update Header
        self.lblCurrentLevel.SetText("Mevcut Sezon Kademesi: Seviye %d / %d" % (self.curTier, seasondata.MAX_TIER))
        pct = (self.curExp * 100) // seasondata.EXP_PER_TIER
        self.lblGaugeText.SetText("%d / %d DP (%%%d)" % (self.curExp, seasondata.EXP_PER_TIER, pct))

        barWidth = self.WIDTH - 60
        fillW = max(4, (barWidth * pct) // 100)
        self.gaugeFill.SetSize(fillW, 16)

        if self.currentTab == self.TAB_REWARDS:
            for r in self.missionRows:
                r["bar"].Hide()
            self.__RefreshRewards()
        else:
            for r in self.rewardRows:
                r["bar"].Hide()
            self.__RefreshMissions()

    def __RefreshRewards(self):
        for i in range(self.TIER_PAGE_SIZE):
            tierIdx = self.scrollPos + i + 1
            row = self.rewardRows[i]
            if tierIdx <= seasondata.MAX_TIER:
                data = seasondata.GetTierData(tierIdx)
                row["tierIndex"] = tierIdx
                row["tier"].SetText("SEVİYE %d" % tierIdx)
                row["name"].SetText(data["name"])
                row["desc"].SetText(data["desc"][:56])

                if tierIdx in self.claimedTiers:
                    row["btn"].SetText("Alındı")
                    row["btn"].Disable()
                    row["bar"].SetColor(0x1812202c)
                elif tierIdx <= self.curTier:
                    row["btn"].SetText("ÖDÜLÜ AL")
                    row["btn"].Enable()
                    row["bar"].SetColor(0x35284462)
                else:
                    row["btn"].SetText("Kilitli")
                    row["btn"].Disable()
                    row["bar"].SetColor(0x1812202c)

                row["bar"].Show()
            else:
                row["tierIndex"] = None
                row["bar"].Hide()

    def __RefreshMissions(self):
        allMissions = []
        for m in seasondata.DAILY_MISSIONS:
            allMissions.append(("GÜNLÜK", m))
        for m in seasondata.WEEKLY_MISSIONS:
            allMissions.append(("HAFTALIK", m))

        for i in range(self.MISSION_PAGE_SIZE):
            idx = self.scrollPos + i
            row = self.missionRows[i]
            if idx < len(allMissions):
                tag, m = allMissions[idx]
                curVal = self.missions.get(m["id"], 0)
                isDone = curVal >= m["target"]

                row["tag"].SetText("[%s]" % tag)
                row["name"].SetText(m["name"])
                row["desc"].SetText(m["desc"])
                row["prog"].SetText("%d / %d" % (min(m["target"], curVal), m["target"]))
                row["exp"].SetText("+%d Sezon DP" % m["exp"])

                if isDone:
                    row["bar"].SetColor(0x28183624)
                else:
                    row["bar"].SetColor(0x22182234)

                row["bar"].Show()
            else:
                row["bar"].Hide()

    def __ClaimRewardByRow(self, rowIdx):
        row = self.rewardRows[rowIdx]
        tier = row.get("tierIndex")
        if not tier:
            return

        if tier in self.claimedTiers:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Sezon] Bu ödül zaten teslim alındı.")
            return

        if tier > self.curTier:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Sezon] Bu seviyeye henüz ulaşmadın.")
            return

        self.claimedTiers.add(tier)
        self.__SaveConfig()

        data = seasondata.GetTierData(tier)
        try:
            snd.PlaySound("sound/ui/pickup.wav")
        except Exception:
            pass

        # If it's a cosmetic/transmog, unlock in wardrobe
        if data["type"] == "KOZMETİK":
            try:
                import wardrobedata
                wConfig = "config/wardrobe_unlocked.json"
                unlocked = set()
                if os.path.exists(wConfig):
                    with open(wConfig, "r") as f:
                        unlocked = set(json.load(f).get("unlocked", []))
                # Map tier 15 -> 2002 (45005), tier 20 -> 1003 (41011)
                if tier == 15:
                    unlocked.add(2002)
                elif tier == 20:
                    unlocked.add(1003)
                with open(wConfig, "w") as f:
                    json.dump({"unlocked": list(unlocked)}, f, indent=2)
            except Exception:
                pass

        chat.AppendChat(chat.CHAT_TYPE_INFO, "[Sezon] Seviye %d ödülü teslim alındı: %s" % (tier, data["name"]))
        self.__RefreshView()

    def Open(self):
        self.Show()
        self.SetTop()
        self.__RefreshView()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

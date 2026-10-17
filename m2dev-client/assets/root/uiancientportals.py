# -*- coding: utf-8 -*-
"""
uiancientportals.py — Kadim Geçitler (Ancient Portals) Atlas ve Giriş Arayüzü (C2)
Modifikatörlü harita ağı, 10 zorluk kademesi, aktif mutatörler ve infüzyon rünleri.
"""

import os
import json
import ui
import app
import snd
import chat
import player
import wndMgr
import localeInfo
import ancientportalsdata
from uimodern import ModernBoardWithTitleBar, ModernButton, ModernScrollbar, COLORS

CONFIG_FILE = "config/ancient_portals.json"

class AncientPortalsWindow(ModernBoardWithTitleBar):
    WIDTH = 660
    HEIGHT = 490

    def __init__(self):
        ModernBoardWithTitleBar.__init__(self)
        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitle("Kadim Geçitler: Atlas Ağı & Zorluk Kademeleri")

        self.selectedZoneId = 1
        self.selectedTier = 1
        self.activeInfusions = set()
        self.bestTiers = {}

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
                    self.bestTiers = data.get("best_tiers", {})
        except Exception:
            self.bestTiers = {}

    def __SaveConfig(self):
        try:
            if not os.path.exists("config"):
                os.makedirs("config")
            with open(CONFIG_FILE, "w") as f:
                json.dump({"best_tiers": self.bestTiers}, f, indent=2)
        except Exception:
            pass

    def __BuildUI(self):
        # Header Info Banner
        self.infoBar = ui.Bar()
        self.infoBar.SetParent(self)
        self.infoBar.SetPosition(16, 36)
        self.infoBar.SetSize(self.WIDTH - 32, 28)
        self.infoBar.SetColor(0x33101c2e)
        self.infoBar.Show()

        self.lblHeader = ui.TextLine()
        self.lblHeader.SetParent(self.infoBar)
        self.lblHeader.SetPosition(12, 6)
        self.lblHeader.SetText("Kadim Geçitler: Haritayı ve kademeni seç; mutatörlere meydan oku!")
        self.lblHeader.Show()

        # Left Side: 6 Portal Zone Cards
        self.zonesPanel = ui.Bar()
        self.zonesPanel.SetParent(self)
        self.zonesPanel.SetPosition(16, 70)
        self.zonesPanel.SetSize(270, 404)
        self.zonesPanel.SetColor(0x330b1320)
        self.zonesPanel.Show()

        self.zoneButtons = []
        for i, z in enumerate(ancientportalsdata.PORTAL_ZONES):
            cardBar = ui.Bar()
            cardBar.SetParent(self.zonesPanel)
            cardBar.SetPosition(8, 8 + i * 65)
            cardBar.SetSize(254, 58)
            cardBar.SetColor(0x22182234)
            cardBar.Show()

            zName = ui.TextLine()
            zName.SetParent(cardBar)
            zName.SetPosition(10, 8)
            zName.SetText(z["name"][:24])
            zName.Show()

            zElem = ui.TextLine()
            zElem.SetParent(cardBar)
            zElem.SetPosition(10, 30)
            zElem.SetText("[%s] Min Lv: %d" % (z["element"], z["min_level"]))
            zElem.Show()

            zBtn = ModernButton()
            zBtn.SetParent(cardBar)
            zBtn.SetPosition(0, 0)
            zBtn.SetSize(254, 58)
            zBtn.SetText("")
            zBtn.SetEvent(lambda zid=z["id"]: self.__SelectZone(zid))
            zBtn.Show()

            self.zoneButtons.append({
                "bar": cardBar,
                "name": zName,
                "meta": zElem,
                "btn": zBtn,
                "id": z["id"],
            })

        # Right Side: Configuration & Entry Card
        self.configPanel = ui.Bar()
        self.configPanel.SetParent(self)
        self.configPanel.SetPosition(296, 70)
        self.configPanel.SetSize(348, 404)
        self.configPanel.SetColor(0x440e1624)
        self.configPanel.Show()

        self.lblZoneTitle = ui.TextLine()
        self.lblZoneTitle.SetParent(self.configPanel)
        self.lblZoneTitle.SetPosition(14, 12)
        self.lblZoneTitle.Show()

        self.lblBossMeta = ui.TextLine()
        self.lblBossMeta.SetParent(self.configPanel)
        self.lblBossMeta.SetPosition(14, 34)
        self.lblBossMeta.Show()

        # Tier Selector Bar
        tierBox = ui.Bar()
        tierBox.SetParent(self.configPanel)
        tierBox.SetPosition(14, 60)
        tierBox.SetSize(320, 48)
        tierBox.SetColor(0x33101f30)
        tierBox.Show()

        self.btnPrevTier = ModernButton()
        self.btnPrevTier.SetParent(tierBox)
        self.btnPrevTier.SetPosition(8, 10)
        self.btnPrevTier.SetSize(32, 28)
        self.btnPrevTier.SetText("<")
        self.btnPrevTier.SetEvent(self.__PrevTier)
        self.btnPrevTier.Show()

        self.lblTierName = ui.TextLine()
        self.lblTierName.SetParent(tierBox)
        self.lblTierName.SetPosition(50, 8)
        self.lblTierName.Show()

        self.lblTierStats = ui.TextLine()
        self.lblTierStats.SetParent(tierBox)
        self.lblTierStats.SetPosition(50, 26)
        self.lblTierStats.Show()

        self.btnNextTier = ModernButton()
        self.btnNextTier.SetParent(tierBox)
        self.btnNextTier.SetPosition(280, 10)
        self.btnNextTier.SetSize(32, 28)
        self.btnNextTier.SetText(">")
        self.btnNextTier.SetEvent(self.__NextTier)
        self.btnNextTier.Show()

        # Mutators Box
        mutBox = ui.Bar()
        mutBox.SetParent(self.configPanel)
        mutBox.SetPosition(14, 116)
        mutBox.SetSize(320, 95)
        mutBox.SetColor(0x33000000)
        mutBox.Show()

        mutTitle = ui.TextLine()
        mutTitle.SetParent(mutBox)
        mutTitle.SetPosition(8, 6)
        mutTitle.SetText("Aktif Mutatörler (Zorluk Etkileri):")
        mutTitle.Show()

        self.lblMut1 = ui.TextLine()
        self.lblMut1.SetParent(mutBox)
        self.lblMut1.SetPosition(8, 28)
        self.lblMut1.Show()

        self.lblMut2 = ui.TextLine()
        self.lblMut2.SetParent(mutBox)
        self.lblMut2.SetPosition(8, 50)
        self.lblMut2.Show()

        self.lblMut3 = ui.TextLine()
        self.lblMut3.SetParent(mutBox)
        self.lblMut3.SetPosition(8, 72)
        self.lblMut3.Show()

        # Infusions (Rune modifiers)
        infBox = ui.Bar()
        infBox.SetParent(self.configPanel)
        infBox.SetPosition(14, 218)
        infBox.SetSize(320, 100)
        infBox.SetColor(0x33142236)
        infBox.Show()

        infTitle = ui.TextLine()
        infTitle.SetParent(infBox)
        infTitle.SetPosition(8, 6)
        infTitle.SetText("İnfüzyon Rünleri (Ödül Güçlendiriciler):")
        infTitle.Show()

        self.infButtons = []
        for i, inf in enumerate(ancientportalsdata.INFUSION_RUNES):
            btn = ModernButton()
            btn.SetParent(infBox)
            btn.SetPosition(8 + (i % 2) * 154, 28 + (i // 2) * 32)
            btn.SetSize(148, 26)
            btn.SetText(inf["name"][:16])
            btn.SetEvent(lambda iid=inf["id"]: self.__ToggleInfusion(iid))
            btn.Show()
            self.infButtons.append((inf["id"], btn))

        # Enter Portal Button
        self.btnEnter = ModernButton()
        self.btnEnter.SetParent(self.configPanel)
        self.btnEnter.SetPosition(14, 326)
        self.btnEnter.SetSize(320, 38)
        self.btnEnter.SetText("KADİM GEÇİDE GİRİŞ YAP")
        self.btnEnter.SetEvent(ui.__mem_func__(self.__EnterPortal))
        self.btnEnter.Show()

        # Entry Note
        self.lblNote = ui.TextLine()
        self.lblNote.SetParent(self.configPanel)
        self.lblNote.SetPosition(14, 372)
        self.lblNote.SetText("* Parti lideri veya solo oyuncu geçidi başlatabilir.")
        self.lblNote.Show()

    def __SelectZone(self, zid):
        self.selectedZoneId = zid
        self.__RefreshView()

    def __PrevTier(self):
        if self.selectedTier > 1:
            self.selectedTier -= 1
            self.__RefreshView()

    def __NextTier(self):
        if self.selectedTier < 10:
            self.selectedTier += 1
            self.__RefreshView()

    def __ToggleInfusion(self, infId):
        if infId in self.activeInfusions:
            self.activeInfusions.remove(infId)
        else:
            self.activeInfusions.add(infId)
        self.__RefreshView()

    def __RefreshView(self):
        # Update left zone buttons
        for zb in self.zoneButtons:
            if zb["id"] == self.selectedZoneId:
                zb["bar"].SetColor(0x552c4166)
            else:
                zb["bar"].SetColor(0x22182234)

        zone = ancientportalsdata.GetZone(self.selectedZoneId)
        tier = ancientportalsdata.GetTier(self.selectedTier)

        self.lblZoneTitle.SetText(zone["name"])
        self.lblBossMeta.SetText("Boss: %s  |  Element: %s  |  Min Lv: %d" % (zone["boss"], zone["element"], zone["min_level"]))

        self.lblTierName.SetText(tier["name"])
        self.lblTierStats.SetText("Canavar Gücü: x%.1f HP/ATK  |  Drop/EXP: %s" % (tier["hp_mult"], tier["drop_bonus"]))

        # Mutators
        mutCount = tier["mutators"]
        allMuts = ancientportalsdata.ALL_MUTATORS
        mutLabels = [self.lblMut1, self.lblMut2, self.lblMut3]

        for i in range(3):
            if i < mutCount and i < len(allMuts):
                m = allMuts[i]
                mutLabels[i].SetText("• %s: %s" % (m["name"], m["desc"][:26]))
            else:
                mutLabels[i].SetText("- (Bu kademede ek mutatör yok)" if i == 0 and mutCount == 0 else "")

        # Infusions button state
        for infId, btn in self.infButtons:
            if infId in self.activeInfusions:
                btn.SetText("[X] " + btn.GetText().replace("[X] ", "").replace("[ ] ", ""))
            else:
                btn.SetText("[ ] " + btn.GetText().replace("[X] ", "").replace("[ ] ", ""))

    def __EnterPortal(self):
        zone = ancientportalsdata.GetZone(self.selectedZoneId)
        myLevel = player.GetStatus(player.LEVEL) if hasattr(player, "LEVEL") else 75

        if myLevel < zone["min_level"]:
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Kadim Geçit] Seviyen yetersiz! Gereken minimum seviye: %d" % zone["min_level"])
            return

        try:
            snd.PlaySound("sound/ui/pickup.wav")
        except Exception:
            pass

        tier = self.selectedTier
        chat.AppendChat(chat.CHAT_TYPE_NOTICE, "[Kadim Geçit] '%s' (Kademe %d) zindanına giriş yapılıyor..." % (zone["name"], tier))
        # Record best attempt
        self.bestTiers[str(self.selectedZoneId)] = max(self.bestTiers.get(str(self.selectedZoneId), 1), tier)
        self.__SaveConfig()
        self.Close()

    def Open(self):
        self.Show()
        self.SetTop()
        self.__RefreshView()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

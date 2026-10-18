# -*- coding: utf-8 -*-
"""
M2DEV — Keşif Haritası ve Hızlı Işınlanma Sistemi (F5) (C1, D4)
Modern Glassmorphism arayüzü, 5 kategori sekmesi, dinamik arama ve sunucu taraflı yetkili ışınlanma.
"""
import app
import ui
import net
import player
import snd
import chat
import uimodern

MAP_CATEGORIES = (
    ("TOWNS", "Şehirler", "Towns"),
    ("LEVEL", "Av Bölgeleri", "Hunting Areas"),
    ("DUNGEON", "Zindanlar", "Dungeons"),
)

# Zones match the server's discovery_warp table (cmd_general.cpp); names, level ranges and
# monsters come from mapinfodata (generated from the server spawn data), so nothing here can
# promise content the server does not have. Dungeons are entered through their NPCs.
import mapinfodata

_ZONE_SPECS = (
    # id, category, map folder, name_tr, name_en, warpable
    (1, "TOWNS", "metin2_map_a1", "1. Köy", "Village 1", True),
    (2, "TOWNS", "metin2_map_a3", "2. Köy", "Village 2", True),
    (3, "TOWNS", "metin2_map_guild_01", "Lonca Bölgesi", "Guild Area", True),
    (10, "LEVEL", "map_n_threeway", None, None, True),
    (11, "LEVEL", "metin2_map_n_desert_01", None, None, True),
    (12, "LEVEL", "metin2_map_milgyo", None, None, True),
    (13, "LEVEL", "map_n_snowm_01", None, None, True),
    (14, "LEVEL", "metin2_map_n_flame_01", None, None, True),
    (15, "LEVEL", "metin2_map_trent", None, None, True),
    (16, "LEVEL", "metin2_map_trent02", None, None, True),
    (19, "LEVEL", "Metin2_map_CapeDragonHead", None, None, True),
    (20, "LEVEL", "metin2_map_dawnmistwood", None, None, True),
    (21, "LEVEL", "metin2_map_Mt_Thunder", None, None, True),
    (22, "LEVEL", "metin2_map_BayBlackSand", None, None, True),
    (17, "DUNGEON", "metin2_map_skipia_dungeon_01", None, None, False),
    (18, "DUNGEON", "metin2_map_skipia_dungeon_02", None, None, False),
    (30, "DUNGEON", "metin2_map_deviltower1", None, None, False),
    (31, "DUNGEON", "metin2_map_spiderdungeon_02", None, None, False),
    (32, "DUNGEON", "metin2_map_spiderdungeon_03", None, None, False),
    (33, "DUNGEON", "metin2_map_devilcatacomb", None, None, False),
)


def _BuildZones():
    zones = []
    for zoneId, category, folder, nameTr, nameEn, warpable in _ZONE_SPECS:
        row = mapinfodata.MAPS.get(folder)
        if not row:
            continue
        _index, mapTr, mapEn, low, high, mobs = row
        if category == "TOWNS":
            low = 1
        zones.append({
            "id": zoneId,
            "category": category,
            "warpable": warpable,
            "name_tr": nameTr or mapTr,
            "name_en": nameEn or mapEn,
            "min_level": low,
            "max_level": high,
            "level_range": "Lv %d - %d" % (low, high),
            "drops_tr": "Düşen eşyalar: canavarı seçip bilgi kartından bak.",
            "drops_en": "Drops: select a monster and open its info card.",
            "mobs_tr": ", ".join(mobs),
            "mobs_en": ", ".join(mobs),
            "tips_tr": "Işınlanma Keşif Haritasından yapılır." if warpable else "Giriş, bölgenin giriş NPC'si üzerindendir.",
            "tips_en": "Teleport from the Exploration Map." if warpable else "Enter through the area's entrance NPC.",
        })
    return zones


EXPLORATION_ZONES = _BuildZones()


class ExplorationMapWindow(ui.BoardWithTitleBar):
    WIDTH = 750
    HEIGHT = 520
    ITEMS_PER_PAGE = 5

    def __init__(self, interface=None):
        ui.BoardWithTitleBar.__init__(self)
        self.interface = interface
        self.language = "en" if app.GetLocalePath().replace("\\", "/").rstrip("/").endswith("/en") else "tr"
        self.selectedCategory = "LEVEL"
        self.searchQuery = ""
        self.pageIndex = 0
        self.selectedZoneId = 10
        self.filteredZones = []
        self.children = []
        self.tabButtons = {}

        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName(self.Text("Keşif Haritası ve Hızlı Işınlanma (F5)", "Exploration & Warp Map (F5)"))
        self.SetCloseEvent(self.Close)

        self._BuildUI()
        self._FilterZones()
        self._RenderList()
        self._RenderDetails()
        self.Hide()

    def Text(self, tr, en):
        return tr if self.language == "tr" else en

    def _BuildUI(self):
        # 1. Top Search Bar & Label
        searchLabel = ui.TextLine()
        searchLabel.SetParent(self)
        searchLabel.SetPosition(20, 38)
        searchLabel.SetText(self.Text("Harita / Seviye Ara:", "Search Map / Level:"))
        searchLabel.SetPackedFontColor(0xFF89929F)
        searchLabel.Show()
        self.children.append(searchLabel)

        searchBarBox = ui.Bar()
        searchBarBox.SetParent(self)
        searchBarBox.SetPosition(150, 34)
        searchBarBox.SetSize(220, 24)
        searchBarBox.SetColor(0xFF111722)
        searchBarBox.Show()
        self.children.append(searchBarBox)

        self.searchEdit = ui.EditLine()
        self.searchEdit.SetParent(searchBarBox)
        self.searchEdit.SetPosition(6, 4)
        self.searchEdit.SetSize(208, 18)
        self.searchEdit.SetMax(24)
        self.searchEdit.SetText("")
        self.searchEdit.SetReturnEvent(self._OnSearchReturn)
        self.searchEdit.Show()
        self.children.append(self.searchEdit)

        clearBtn = uimodern.CreateButton("secondary", "compact")
        clearBtn.SetParent(self)
        clearBtn.SetPosition(376, 34)
        clearBtn.SetText(self.Text("Temizle", "Clear"))
        clearBtn.SetEvent(self._OnClearSearch)
        clearBtn.Show()
        self.children.append(clearBtn)

        # 2. Category Tabs (Horizontally aligned)
        tabX = 20
        tabY = 66
        for catKey, trName, enName in MAP_CATEGORIES:
            btn = uimodern.CreateButton("secondary", "tab")
            btn.SetParent(self)
            btn.SetPosition(tabX, tabY)
            btn.SetText(self.Text(trName, enName))
            btn.SetEvent(lambda k=catKey: self._SelectCategory(k))
            btn.Show()
            self.tabButtons[catKey] = btn
            self.children.append(btn)
            tabX += 140

        # 3. Left Panel (Zone List Background)
        listBack = ui.Bar()
        listBack.SetParent(self)
        listBack.SetPosition(20, 102)
        listBack.SetSize(360, 360)
        listBack.SetColor(0xFF151B24)
        listBack.Show()
        self.children.append(listBack)
        self.listBack = listBack

        # Pagination Buttons
        prevBtn = uimodern.CreateButton("secondary", "compact")
        prevBtn.SetParent(self)
        prevBtn.SetPosition(20, 470)
        prevBtn.SetText(self.Text("◀ Önceki", "◀ Prev"))
        prevBtn.SetEvent(self._OnPrevPage)
        prevBtn.Show()
        self.children.append(prevBtn)

        self.pageIndicator = ui.TextLine()
        self.pageIndicator.SetParent(self)
        self.pageIndicator.SetPosition(170, 476)
        self.pageIndicator.SetText("1 / 1")
        self.pageIndicator.SetPackedFontColor(0xFF89929F)
        self.pageIndicator.Show()
        self.children.append(self.pageIndicator)

        nextBtn = uimodern.CreateButton("secondary", "compact")
        nextBtn.SetParent(self)
        nextBtn.SetPosition(280, 470)
        nextBtn.SetText(self.Text("Sonraki ▶", "Next ▶"))
        nextBtn.SetEvent(self._OnNextPage)
        nextBtn.Show()
        self.children.append(nextBtn)

        # 4. Right Panel (Zone Details Background)
        detailBack = ui.Bar()
        detailBack.SetParent(self)
        detailBack.SetPosition(390, 102)
        detailBack.SetSize(340, 400)
        detailBack.SetColor(0xFF18202C)
        detailBack.Show()
        self.children.append(detailBack)
        self.detailBack = detailBack

        self.cardButtons = []
        self.detailWidgets = []

    def _SelectCategory(self, categoryKey):
        self.selectedCategory = categoryKey
        self.pageIndex = 0
        self._FilterZones()
        if self.filteredZones:
            self.selectedZoneId = self.filteredZones[0]["id"]
        self._RenderList()
        self._RenderDetails()

    def _OnClearSearch(self):
        self.searchEdit.SetText("")
        self.searchQuery = ""
        self.pageIndex = 0
        self._FilterZones()
        self._RenderList()
        self._RenderDetails()

    def _OnSearchReturn(self):
        self.searchQuery = self.searchEdit.GetText().strip().lower()
        self.pageIndex = 0
        self._FilterZones()
        if self.filteredZones:
            self.selectedZoneId = self.filteredZones[0]["id"]
        self._RenderList()
        self._RenderDetails()

    def _FilterZones(self):
        query = self.searchEdit.GetText().strip().lower()
        results = []
        for zone in EXPLORATION_ZONES:
            if not query and self.selectedCategory:
                if zone["category"] != self.selectedCategory:
                    continue
            if query:
                haystack = (
                    zone["name_tr"] + " " + zone["name_en"] + " " +
                    zone["level_range"] + " " + zone["drops_tr"] + " " +
                    zone["mobs_tr"]
                ).lower()
                if query not in haystack:
                    continue
            results.append(zone)
        self.filteredZones = results

    def _OnPrevPage(self):
        if self.pageIndex > 0:
            self.pageIndex -= 1
            self._RenderList()

    def _OnNextPage(self):
        maxPages = max(1, (len(self.filteredZones) + self.ITEMS_PER_PAGE - 1) // self.ITEMS_PER_PAGE)
        if self.pageIndex + 1 < maxPages:
            self.pageIndex += 1
            self._RenderList()

    def _RenderList(self):
        # Update tab visual highlights
        for catKey, btn in self.tabButtons.items():
            btn.SetSelected(catKey == self.selectedCategory and not self.searchEdit.GetText().strip())

        # Clear old cards
        for card in self.cardButtons:
            card.Hide()
        self.cardButtons = []

        totalItems = len(self.filteredZones)
        maxPages = max(1, (totalItems + self.ITEMS_PER_PAGE - 1) // self.ITEMS_PER_PAGE)
        self.pageIndicator.SetText(f"{self.pageIndex + 1} / {maxPages}")

        startIndex = self.pageIndex * self.ITEMS_PER_PAGE
        pageItems = self.filteredZones[startIndex : startIndex + self.ITEMS_PER_PAGE]

        cardY = 6
        currentLvl = player.GetStatus(player.LEVEL)

        for zone in pageItems:
            cardBox = ui.Bar()
            cardBox.SetParent(self.listBack)
            cardBox.SetPosition(6, cardY)
            cardBox.SetSize(348, 64)
            isSelected = (zone["id"] == self.selectedZoneId)
            cardBox.SetColor(0xFF242F3E if isSelected else 0xFF1C2430)
            cardBox.Show()
            self.cardButtons.append(cardBox)

            # Name Text
            nameText = ui.TextLine()
            nameText.SetParent(cardBox)
            nameText.SetPosition(12, 10)
            nameText.SetText(self.Text(zone["name_tr"], zone["name_en"]))
            nameText.SetPackedFontColor(0xFFFFFFFF if isSelected else 0xFFE2E8F0)
            nameText.Show()
            self.cardButtons.append(nameText)

            # Level Badge
            eligible = (currentLvl >= zone["min_level"])
            badge = ui.TextLine()
            badge.SetParent(cardBox)
            badge.SetPosition(260, 10)
            badge.SetText(f"[{zone['level_range']}]")
            badge.SetPackedFontColor(0xFF7AE582 if eligible else 0xFFFFAAA6)
            badge.Show()
            self.cardButtons.append(badge)

            # Sub-desc
            descText = ui.TextLine()
            descText.SetParent(cardBox)
            descText.SetPosition(12, 34)
            shortDesc = self.Text(zone["mobs_tr"], zone["mobs_en"])
            if len(shortDesc) > 38:
                shortDesc = shortDesc[:35] + "..."
            descText.SetText(shortDesc)
            descText.SetPackedFontColor(0xFF94A3B8)
            descText.Show()
            self.cardButtons.append(descText)

            # Click selection button over card
            btn = ui.Button()
            btn.SetParent(cardBox)
            btn.SetPosition(0, 0)
            btn.SetSize(348, 64)
            btn.SetEvent(lambda z=zone["id"]: self._OnSelectZone(z))
            btn.Show()
            self.cardButtons.append(btn)

            cardY += 70

    def _OnSelectZone(self, zoneId):
        self.selectedZoneId = zoneId
        self._RenderList()
        self._RenderDetails()

    def _RenderDetails(self):
        for widget in self.detailWidgets:
            widget.Hide()
        self.detailWidgets = []

        curZone = None
        for z in EXPLORATION_ZONES:
            if z["id"] == self.selectedZoneId:
                curZone = z
                break
        if not curZone:
            return

        currentLvl = player.GetStatus(player.LEVEL)
        eligible = (currentLvl >= curZone["min_level"])

        # 1. Header Title
        title = ui.TextLine()
        title.SetParent(self.detailBack)
        title.SetPosition(16, 16)
        title.SetText(self.Text(curZone["name_tr"], curZone["name_en"]))
        title.SetPackedFontColor(0xFFF8FAFC)
        title.Show()
        self.detailWidgets.append(title)

        # 2. Level Requirement / Range Banner
        rangeBadge = ui.TextLine()
        rangeBadge.SetParent(self.detailBack)
        rangeBadge.SetPosition(16, 42)
        rangeBadge.SetText(self.Text(f"Seviye Tavsiyesi: {curZone['level_range']}", f"Recommended Level: {curZone['level_range']}"))
        rangeBadge.SetPackedFontColor(0xFF7AE582 if eligible else 0xFFFFAAA6)
        rangeBadge.Show()
        self.detailWidgets.append(rangeBadge)

        # 3. Status indicator
        statusBox = ui.Bar()
        statusBox.SetParent(self.detailBack)
        statusBox.SetPosition(16, 68)
        statusBox.SetSize(308, 26)
        statusBox.SetColor(0xFF132A13 if eligible else 0xFF3D0C11)
        statusBox.Show()
        self.detailWidgets.append(statusBox)

        statusText = ui.TextLine()
        statusText.SetParent(statusBox)
        statusText.SetPosition(10, 5)
        if eligible:
            statusMsg = self.Text("Giriş Koşulları Karşılanıyor (Işınlanabilir)", "Requirements Met (Ready to Warp)")
        else:
            diff = curZone["min_level"] - currentLvl
            statusMsg = self.Text(f"Seviye Yetersiz (+{diff} Seviye Gerekli)", f"Level Requirement Not Met (+{diff} Lvl Required)")
        statusText.SetText(statusMsg)
        statusText.SetPackedFontColor(0xFF86EFAC if eligible else 0xFFFCA5A5)
        statusText.Show()
        self.detailWidgets.append(statusText)

        # 4. Details Sections:
        # A. Canavarlar (Mobs)
        mobTitle = ui.TextLine()
        mobTitle.SetParent(self.detailBack)
        mobTitle.SetPosition(16, 106)
        mobTitle.SetText(self.Text("Bölge Canavarları & Bosslar:", "Monsters & Bosses:"))
        mobTitle.SetPackedFontColor(0xFFD2B46E)
        mobTitle.Show()
        self.detailWidgets.append(mobTitle)

        mobText = ui.TextLine()
        mobText.SetParent(self.detailBack)
        mobText.SetPosition(16, 126)
        mobText.SetText(self.Text(curZone["mobs_tr"], curZone["mobs_en"]))
        mobText.SetPackedFontColor(0xFFCBD5E1)
        mobText.Show()
        self.detailWidgets.append(mobText)

        # B. Değerli Düşüşler (Drops)
        dropTitle = ui.TextLine()
        dropTitle.SetParent(self.detailBack)
        dropTitle.SetPosition(16, 160)
        dropTitle.SetText(self.Text("Anahtar Düşüşler & Ganimet:", "Key Drops & Loot:"))
        dropTitle.SetPackedFontColor(0xFFD2B46E)
        dropTitle.Show()
        self.detailWidgets.append(dropTitle)

        dropText = ui.TextLine()
        dropText.SetParent(self.detailBack)
        dropText.SetPosition(16, 180)
        dropText.SetText(self.Text(curZone["drops_tr"], curZone["drops_en"]))
        dropText.SetPackedFontColor(0xFFCBD5E1)
        dropText.Show()
        self.detailWidgets.append(dropText)

        # C. Strateji ve İpuçları (Tips)
        tipsTitle = ui.TextLine()
        tipsTitle.SetParent(self.detailBack)
        tipsTitle.SetPosition(16, 216)
        tipsTitle.SetText(self.Text("Strateji ve Öneriler:", "Strategy & Recommendations:"))
        tipsTitle.SetPackedFontColor(0xFF649FD9)
        tipsTitle.Show()
        self.detailWidgets.append(tipsTitle)

        tipsText = ui.TextLine()
        tipsText.SetParent(self.detailBack)
        tipsText.SetPosition(16, 236)
        tipsText.SetText(self.Text(curZone["tips_tr"], curZone["tips_en"]))
        tipsText.SetPackedFontColor(0xFF94A3B8)
        tipsText.Show()
        self.detailWidgets.append(tipsText)

        # 5. Direct Warp Button
        warpBtn = uimodern.CreateButton("primary" if eligible else "secondary", "large")
        warpBtn.SetParent(self.detailBack)
        warpBtn.SetPosition(55, 330)
        if not curZone.get("warpable", True):
            warpBtn.SetText(self.Text("Giriş NPC'si ile", "Enter via its NPC"))
            warpBtn.Disable()
        elif eligible:
            warpBtn.SetText(self.Text("Işınlan (ücretsiz)", "Warp (free)"))
            warpBtn.SetEvent(lambda z=curZone["id"]: self._OnWarp(z))
            warpBtn.Enable()
        else:
            warpBtn.SetText(self.Text("Seviye Yetersiz", "Level Too Low"))
            warpBtn.Disable()
        warpBtn.Show()
        self.detailWidgets.append(warpBtn)

    def _OnWarp(self, zoneId):
        snd.PlaySound("sound/ui/click.wav")
        net.SendChatPacket(f"/discovery_warp {zoneId}")
        self.Close()

    def Open(self):
        self._FilterZones()
        self._RenderList()
        self._RenderDetails()
        self.Show()
        self.SetTop()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

    def OnPressExitKey(self):
        self.Close()
        return True

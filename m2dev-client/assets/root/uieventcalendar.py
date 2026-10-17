# -*- coding: utf-8 -*-
"""
uieventcalendar.py — Haftalık ve Özel Etkinlik Takvimi Arayüzü (C4.1)
Sunucu geneli aktif ve yaklaşan etkinlikleri, saatleri ve ödülleri gösterir.
"""

import time
import ui
import app
import chat
import wndMgr
import localeInfo
import eventcalendardata
from uimodern import ModernBoardWithTitleBar, CreateButton, COLORS

class EventCalendarWindow(ModernBoardWithTitleBar):
    WIDTH = 640
    HEIGHT = 480
    PAGE_SIZE = 4

    def __init__(self):
        ModernBoardWithTitleBar.__init__(self)
        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName("Etkinlik Takvimi Taslağı (Canlı Değil)")

        lt = time.localtime()
        self.selectedDay = lt.tm_wday  # Default to current day
        self.today = lt.tm_wday
        self.selectedEvent = None
        self.scrollPos = 0

        self.__BuildUI()
        self.SetCloseEvent(self.Close)
        self.__RefreshView()

    def __del__(self):
        ModernBoardWithTitleBar.__del__(self)

    def __BuildUI(self):
        # Top Live Status Banner
        self.statusBanner = ui.Bar()
        self.statusBanner.SetParent(self)
        self.statusBanner.SetPosition(16, 36)
        self.statusBanner.SetSize(self.WIDTH - 32, 34)
        self.statusBanner.SetColor(0x33102436)
        self.statusBanner.Show()

        self.statusDot = ui.Bar()
        self.statusDot.SetParent(self.statusBanner)
        self.statusDot.SetPosition(12, 11)
        self.statusDot.SetSize(12, 12)
        self.statusDot.SetColor(0xff4caf50)
        self.statusDot.Show()

        self.statusText = ui.TextLine()
        self.statusText.SetParent(self.statusBanner)
        self.statusText.SetPosition(32, 9)
        self.statusText.Show()

        # Day Tabs (7 Days)
        self.dayButtons = []
        tabW = 84
        tabH = 26
        startX = 16
        startY = 78

        for i, (trName, enName) in enumerate(eventcalendardata.WEEKDAY_NAMES):
            btn = CreateButton()
            btn.SetParent(self)
            btn.SetPosition(startX + i * (tabW + 3), startY)
            btn.SetSize(tabW, tabH)
            label = trName[:3]
            if i == self.today:
                label += " (Bugün)"
            btn.SetText(label)
            btn.SetEvent(lambda d=i: self.__SelectDay(d))
            btn.Show()
            self.dayButtons.append((i, btn))

        # Events List Panel (Left Side)
        self.listBoard = ui.Bar()
        self.listBoard.SetParent(self)
        self.listBoard.SetPosition(16, 112)
        self.listBoard.SetSize(330, 350)
        self.listBoard.SetColor(0x330b1320)
        self.listBoard.Show()

        self.eventRows = []
        for i in range(self.PAGE_SIZE):
            rowBar = ui.Bar()
            rowBar.SetParent(self.listBoard)
            rowBar.SetPosition(8, 8 + i * 82)
            rowBar.SetSize(300, 74)
            rowBar.SetColor(0x22182436)
            rowBar.Show()

            titleText = ui.TextLine()
            titleText.SetParent(rowBar)
            titleText.SetPosition(10, 8)
            titleText.Show()

            timeBadge = ui.TextLine()
            timeBadge.SetParent(rowBar)
            timeBadge.SetPosition(10, 28)
            timeBadge.Show()

            typeBadge = ui.TextLine()
            typeBadge.SetParent(rowBar)
            typeBadge.SetPosition(220, 8)
            typeBadge.Show()

            descSnippet = ui.TextLine()
            descSnippet.SetParent(rowBar)
            descSnippet.SetPosition(10, 48)
            descSnippet.Show()

            rowBtn = CreateButton()
            rowBtn.SetParent(rowBar)
            rowBtn.SetPosition(0, 0)
            rowBtn.SetSize(300, 74)
            rowBtn.SetText("")
            rowBtn.SetEvent(lambda idx=i: self.__OnSelectRow(idx))
            rowBtn.Show()

            self.eventRows.append({
                "bar": rowBar,
                "title": titleText,
                "time": timeBadge,
                "type": typeBadge,
                "desc": descSnippet,
                "btn": rowBtn,
                "event": None,
            })

        # Scrollbar
        self.scrollbar = ModernScrollbar()
        self.scrollbar.SetParent(self.listBoard)
        self.scrollbar.SetPosition(312, 8)
        self.scrollbar.SetScrollBarSize(334)
        self.scrollbar.SetScrollEvent(ui.__mem_func__(self.__OnScroll))
        self.scrollbar.Show()

        # Detailed Card (Right Side)
        self.cardBoard = ui.Bar()
        self.cardBoard.SetParent(self)
        self.cardBoard.SetPosition(354, 112)
        self.cardBoard.SetSize(270, 350)
        self.cardBoard.SetColor(0x440e1624)
        self.cardBoard.Show()

        self.cardTitle = ui.TextLine()
        self.cardTitle.SetParent(self.cardBoard)
        self.cardTitle.SetPosition(14, 14)
        self.cardTitle.Show()

        self.cardTime = ui.TextLine()
        self.cardTime.SetParent(self.cardBoard)
        self.cardTime.SetPosition(14, 38)
        self.cardTime.Show()

        self.cardType = ui.TextLine()
        self.cardType.SetParent(self.cardBoard)
        self.cardType.SetPosition(14, 58)
        self.cardType.Show()

        # Description Box
        descBox = ui.Bar()
        descBox.SetParent(self.cardBoard)
        descBox.SetPosition(14, 86)
        descBox.SetSize(242, 90)
        descBox.SetColor(0x33000000)
        descBox.Show()

        self.cardDesc1 = ui.TextLine()
        self.cardDesc1.SetParent(descBox)
        self.cardDesc1.SetPosition(8, 8)
        self.cardDesc1.Show()

        self.cardDesc2 = ui.TextLine()
        self.cardDesc2.SetParent(descBox)
        self.cardDesc2.SetPosition(8, 28)
        self.cardDesc2.Show()

        self.cardDesc3 = ui.TextLine()
        self.cardDesc3.SetParent(descBox)
        self.cardDesc3.SetPosition(8, 48)
        self.cardDesc3.Show()

        # Rewards Box
        rewBox = ui.Bar()
        rewBox.SetParent(self.cardBoard)
        rewBox.SetPosition(14, 186)
        rewBox.SetSize(242, 60)
        rewBox.SetColor(0x33142236)
        rewBox.Show()

        rewTitle = ui.TextLine()
        rewTitle.SetParent(rewBox)
        rewTitle.SetPosition(8, 6)
        rewTitle.SetText("Ganimetler & Droplar:")
        rewTitle.Show()

        self.cardRewards = ui.TextLine()
        self.cardRewards.SetParent(rewBox)
        self.cardRewards.SetPosition(8, 28)
        self.cardRewards.Show()

        # Action Buttons
        self.btnRemind = CreateButton()
        self.btnRemind.SetParent(self.cardBoard)
        self.btnRemind.SetPosition(14, 260)
        self.btnRemind.SetSize(242, 28)
        self.btnRemind.SetText("Sohbette Paylaş")
        self.btnRemind.SetEvent(ui.__mem_func__(self.__ShareInChat))
        self.btnRemind.Show()

        self.btnDiscovery = CreateButton()
        self.btnDiscovery.SetParent(self.cardBoard)
        self.btnDiscovery.SetPosition(14, 296)
        self.btnDiscovery.SetSize(242, 28)
        self.btnDiscovery.SetText("Keşif Haritasını Aç (F5)")
        self.btnDiscovery.SetEvent(ui.__mem_func__(self.__OpenDiscoveryMap))
        self.btnDiscovery.Show()

    def __SelectDay(self, dayIndex):
        self.selectedDay = dayIndex
        self.scrollPos = 0
        self.scrollbar.SetPos(0.0)
        self.__RefreshView()

    def __OnScroll(self):
        events = eventcalendardata.GetEventsForDay(self.selectedDay)
        maxScroll = max(0, len(events) - self.PAGE_SIZE)
        self.scrollPos = int(self.scrollbar.GetPos() * maxScroll)
        self.__UpdateRows()

    def __RefreshView(self):
        # Update live status banner
        active, nextEv = eventcalendardata.GetActiveAndNextEvent()
        if active:
            self.statusDot.SetColor(0xff4caf50)  # Green
            self.statusText.SetText("TASLAK SAATİ: %s (%s - %s)" % (active["title"], active["start"], active["end"]))
        elif nextEv:
            self.statusDot.SetColor(0xffff9800)  # Orange
            self.statusText.SetText("YAKLAŞAN: %s (Bugün %s)" % (nextEv["title"], nextEv["start"]))
        else:
            self.statusDot.SetColor(0xff9e9e9e)  # Gray
            self.statusText.SetText("Bugün için başka aktif etkinlik bulunmuyor.")

        events = eventcalendardata.GetEventsForDay(self.selectedDay)
        if events and (not self.selectedEvent or self.selectedEvent not in events):
            self.selectedEvent = events[0]

        self.__UpdateRows()
        self.__UpdateCard()

    def __UpdateRows(self):
        events = eventcalendardata.GetEventsForDay(self.selectedDay)
        total = len(events)

        for i in range(self.PAGE_SIZE):
            idx = self.scrollPos + i
            row = self.eventRows[i]
            if idx < total:
                ev = events[idx]
                row["event"] = ev
                row["title"].SetText(ev["title"][:26])
                row["time"].SetText("Saat: %s - %s" % (ev["start"], ev["end"]))
                row["type"].SetText("[%s]" % ev["type"])
                row["desc"].SetText(ev["desc"][:34] + "...")

                if self.selectedEvent and self.selectedEvent["id"] == ev["id"]:
                    row["bar"].SetColor(0x552c4166)
                else:
                    row["bar"].SetColor(0x22182436)

                row["bar"].Show()
            else:
                row["event"] = None
                row["bar"].Hide()

    def __OnSelectRow(self, rowIdx):
        row = self.eventRows[rowIdx]
        if row and row["event"]:
            self.selectedEvent = row["event"]
            self.__UpdateRows()
            self.__UpdateCard()

    def __UpdateCard(self):
        ev = self.selectedEvent
        if not ev:
            self.cardTitle.SetText("Etkinlik seçin")
            self.cardTime.SetText("")
            self.cardType.SetText("")
            self.cardDesc1.SetText("")
            self.cardDesc2.SetText("")
            self.cardDesc3.SetText("")
            self.cardRewards.SetText("")
            return

        self.cardTitle.SetText(ev["title"])
        self.cardTime.SetText("Zaman Aralığı: %s - %s" % (ev["start"], ev["end"]))
        self.cardType.SetText("Kategori: %s" % ev["type"])

        desc = ev.get("desc", "")
        self.cardDesc1.SetText(desc[:34])
        self.cardDesc2.SetText(desc[34:68])
        self.cardDesc3.SetText(desc[68:102])

        self.cardRewards.SetText(ev.get("rewards", "")[:32])

    def __ShareInChat(self):
        if not self.selectedEvent:
            return
        ev = self.selectedEvent
        dayName = eventcalendardata.WEEKDAY_NAMES[self.selectedDay][0]
        chat.AppendChat(chat.CHAT_TYPE_INFO, "[Takvim] %s günü: %s (%s - %s)" % (dayName, ev["title"], ev["start"], ev["end"]))

    def __OpenDiscoveryMap(self):
        # Trigger discovery map if available
        chat.AppendChat(chat.CHAT_TYPE_INFO, "[Takvim] Keşif Haritası (F5) ile etkinlik alanına hızlı ışınlanabilirsin.")

    def Open(self):
        self.Show()
        self.SetTop()
        self.__RefreshView()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

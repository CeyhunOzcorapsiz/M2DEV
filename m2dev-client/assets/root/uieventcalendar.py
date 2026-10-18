# -*- coding: utf-8 -*-
"""C4.1 Etkinlik Takvimi window: shows the server's weekly schedule and the bonuses in force."""

import app
import net
import ui
import eventcalendardata
from uimodern import ModernBoardWithTitleBar, CreateButton, COLORS

ROW_COUNT = 8
REFRESH_SECONDS = 60.0
COLOR_ACTIVE = 0xff7bd88f
COLOR_IDLE = 0xffb8c2d1
COLOR_MUTED = 0xff8a94a6


class EventCalendarWindow(ModernBoardWithTitleBar):
	WIDTH = 520
	HEIGHT = 400

	def __init__(self):
		ModernBoardWithTitleBar.__init__(self)
		self.SetSize(self.WIDTH, self.HEIGHT)
		self.AddFlag("movable")
		self.AddFlag("float")
		self.SetTitleName("Etkinlik Takvimi")
		self.SetCloseEvent(ui.__mem_func__(self.Close))
		self.snapshot = None
		self.sequence = 0
		self.selectedDay = None
		self.lastRequest = -REFRESH_SECONDS
		self.__Build()
		self.SetCenterPosition()

	def __del__(self):
		ModernBoardWithTitleBar.__del__(self)

	def __Text(self, x, y, color=COLOR_IDLE):
		line = ui.TextLine()
		line.SetParent(self)
		line.SetPosition(x, y)
		line.SetPackedFontColor(color)
		line.Show()
		return line

	def __Build(self):
		self.bonusLine = self.__Text(20, 40, COLOR_ACTIVE)
		self.nextLine = self.__Text(20, 60)
		self.dayButtons = []
		for day, (trName, _) in enumerate(eventcalendardata.WEEKDAY_NAMES):
			button = CreateButton()
			button.SetParent(self)
			button.SetPosition(20 + day * 69, 86)
			button.SetSize(66, 24)
			button.SetText(trName[:3])
			button.SetEvent(ui.__mem_func__(self.__SelectDay), day)
			button.Show()
			self.dayButtons.append(button)
		self.dayTitle = self.__Text(20, 122, COLORS.get("text", COLOR_IDLE))
		self.rows = [self.__Text(28, 146 + i * 22) for i in range(ROW_COUNT)]
		self.footer = self.__Text(20, self.HEIGHT - 58, COLOR_MUTED)
		self.footer.SetText("Bonuslar sunucuda uygulanır; saatler sunucu saatidir.")
		self.refreshButton = CreateButton()
		self.refreshButton.SetParent(self)
		self.refreshButton.SetPosition(self.WIDTH - 130, self.HEIGHT - 40)
		self.refreshButton.SetSize(110, 26)
		self.refreshButton.SetText("Yenile")
		self.refreshButton.SetEvent(ui.__mem_func__(self.Request))
		self.refreshButton.Show()

	def Request(self):
		if not app.ENABLE_EVENT_CALENDAR:
			self.bonusLine.SetText("Etkinlik takvimi bu sürümde kapalı.")
			return
		self.sequence = (self.sequence % 0x7fffffff) + 1
		self.lastRequest = app.GetTime()
		if not net.SendEventCalendar(self.sequence):
			self.bonusLine.SetText("Sunucuya ulaşılamadı.")

	def OnServerResult(self, sequence, serverTime, utcOffsetMin, activeExp, activeDrop, activeGold, rows):
		if sequence != self.sequence:
			return
		self.snapshot = eventcalendardata.Snapshot(serverTime, utcOffsetMin, activeExp, activeDrop, activeGold,
			rows, app.GetTime())
		if self.selectedDay is None:
			self.selectedDay = self.snapshot.ServerLocal(app.GetTime())[0]
		self.__Refresh()

	def __SelectDay(self, day):
		self.selectedDay = day
		self.__Refresh()

	def __Refresh(self):
		snap = self.snapshot
		if not snap:
			self.bonusLine.SetText("Takvim yükleniyor...")
			self.nextLine.SetText("")
			for row in self.rows:
				row.SetText("")
			return
		now = app.GetTime()
		bonuses = []
		for kind in (eventcalendardata.KIND_EXP, eventcalendardata.KIND_DROP, eventcalendardata.KIND_GOLD):
			value = snap.ActiveBonus(kind)
			if value > 0:
				bonuses.append("+%d%% %s" % (value, eventcalendardata.KindName(kind)))
		if bonuses:
			self.bonusLine.SetPackedFontColor(COLOR_ACTIVE)
			self.bonusLine.SetText("Şu an geçerli: " + ", ".join(bonuses))
		else:
			self.bonusLine.SetPackedFontColor(COLOR_IDLE)
			self.bonusLine.SetText("Şu an geçerli bir etkinlik bonusu yok.")
		upcoming = snap.Next(now)
		if upcoming:
			entry, minutes = upcoming
			when = "%d sa %02d dk sonra" % (minutes // 60, minutes % 60) if minutes < 24 * 60 else \
				eventcalendardata.WEEKDAY_NAMES[entry["weekday"]][0] + " " + eventcalendardata.ClockText(entry["start"])
			self.nextLine.SetText("Sıradaki: %s (%s)" % (entry["titleTr"], when))
		else:
			self.nextLine.SetText("Takvimde planlı etkinlik yok.")

		today = snap.ServerLocal(now)[0]
		day = today if self.selectedDay is None else self.selectedDay
		label = eventcalendardata.WEEKDAY_NAMES[day][0]
		self.dayTitle.SetText(label + (" (bugün)" if day == today else ""))
		running = set(e["id"] for e in snap.Running(now))
		entries = snap.EntriesOn(day)
		for index, row in enumerate(self.rows):
			if index < len(entries):
				e = entries[index]
				text = "%s - %s   +%d%% %s   %s" % (eventcalendardata.ClockText(e["start"]),
					eventcalendardata.ClockText(e["end"]), e["value"], eventcalendardata.KindName(e["kind"]), e["titleTr"])
				if e["id"] in running:
					text += "   [şimdi]"
				row.SetPackedFontColor(COLOR_ACTIVE if e["id"] in running else COLOR_IDLE)
				row.SetText(text)
			elif index == 0:
				row.SetPackedFontColor(COLOR_MUTED)
				row.SetText("Bu gün için etkinlik yok.")
			else:
				row.SetText("")

	def OnUpdate(self):
		if self.IsShow() and app.GetTime() - self.lastRequest >= REFRESH_SECONDS:
			self.Request()

	def Open(self):
		self.Show()
		self.SetTop()
		self.__Refresh()
		self.Request()

	def Close(self):
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

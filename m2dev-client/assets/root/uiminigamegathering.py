# -*- coding: utf-8 -*-
"""C4.3 Yan meslekler HUD: draws the timing the server uses; it never decides anything itself.

Fishing: when a fish bites the server sends the fish's pull-time profile. The bar shows how likely
a pull is to land it at each moment; pull with the usual fishing key (Space) as before.
Mining: the server picks one short window inside each dig. "Vur" sends one strike; a strike inside
the window raises that dig's ore chance on the server.
"""

import app
import net
import ui
from uimodern import ModernBoardWithTitleBar, CreateButton, COLORS

KIND_FISHING, KIND_MINING = 1, 2
NO_FISH = 0xFF
BAR_X, BAR_Y, BAR_W, BAR_H = 18, 70, 364, 18
COLOR_TRACK = 0x66202838
COLOR_ZONE = 0xcc4caf50
COLOR_MARKER = 0xffffffff
COLOR_TEXT = 0xffe8edf5
COLOR_HINT = 0xffb8c2d1


def SegmentColor(percent):
	"""Green that grows stronger with the chance to land the fish."""
	alpha = 0x22 + int(0xbb * max(0, min(100, percent)) / 100)
	return (alpha << 24) | 0x4caf50


class GatheringMinigameWindow(ModernBoardWithTitleBar):
	WIDTH = 400
	HEIGHT = 150

	def __init__(self):
		ModernBoardWithTitleBar.__init__(self)
		self.SetSize(self.WIDTH, self.HEIGHT)
		self.AddFlag("movable")
		self.AddFlag("float")
		self.SetTitleName("Yan Meslek")
		self.SetCloseEvent(ui.__mem_func__(self.Hide))
		self.kind = 0
		self.sequence = 0
		self.windowMs = 0
		self.startedAt = 0.0
		self.struck = False
		self.statusLine = self.__Line(18, 38, COLORS.get("text", COLOR_TEXT))
		self.track = self.__Bar(BAR_X, BAR_Y, BAR_W, BAR_H, COLOR_TRACK)
		self.segments = [self.__Bar(BAR_X, BAR_Y, 1, BAR_H, 0) for _ in range(31)]
		self.zone = self.__Bar(BAR_X, BAR_Y, 1, BAR_H, COLOR_ZONE)
		self.marker = self.__Bar(BAR_X, BAR_Y - 3, 2, BAR_H + 6, COLOR_MARKER)
		self.hintLine = self.__Line(18, 98, COLOR_HINT)
		self.strikeButton = CreateButton("primary")
		self.strikeButton.SetParent(self)
		self.strikeButton.SetPosition(self.WIDTH - 118, self.HEIGHT - 40)
		self.strikeButton.SetSize(100, 26)
		self.strikeButton.SetText("Vur")
		self.strikeButton.SetEvent(ui.__mem_func__(self.__Strike))
		self.SetCenterPosition()

	def __del__(self):
		ModernBoardWithTitleBar.__del__(self)

	def __Line(self, x, y, color):
		line = ui.TextLine()
		line.SetParent(self)
		line.SetPosition(x, y)
		line.SetPackedFontColor(color)
		line.Show()
		return line

	def __Bar(self, x, y, w, h, color):
		bar = ui.Bar()
		bar.SetParent(self)
		bar.SetPosition(x, y)
		bar.SetSize(w, h)
		bar.SetColor(color)
		bar.Hide()
		return bar

	def __HideBars(self):
		for bar in [self.track, self.zone, self.marker] + self.segments:
			bar.Hide()
		self.strikeButton.Hide()

	def OnServerHook(self, kind, timeType, toolLevel, sequence, windowMs, strikeStartMs, strikeLenMs, profile):
		self.kind, self.sequence, self.windowMs = kind, sequence, max(1, windowMs)
		self.startedAt = app.GetTime()
		self.struck = False
		self.__HideBars()
		self.track.Show()
		if kind == KIND_FISHING:
			self.SetTitleName("Balıkçılık")
			self.statusLine.SetText("Oltaya bir şey takıldı!   Olta seviyesi: %d" % toolLevel)
			if timeType == NO_FISH or not profile:
				self.hintLine.SetText("Bu sefer çekilecek bir şey yok gibi.")
			else:
				width = BAR_W / float(len(profile))
				for index, percent in enumerate(profile):
					segment = self.segments[index]
					segment.SetPosition(BAR_X + int(index * width), BAR_Y)
					segment.SetSize(max(1, int(width) + 1), BAR_H)
					segment.SetColor(SegmentColor(percent))
					segment.Show()
				self.hintLine.SetText("Boşluk ile çek. Koyu yeşil bölgede çekmek şansı artırır.")
		else:
			self.SetTitleName("Madencilik")
			self.statusLine.SetText("Kazı sürüyor.   Madencilik seviyesi: %d" % toolLevel)
			self.zone.SetPosition(BAR_X + int(BAR_W * strikeStartMs / float(self.windowMs)), BAR_Y)
			self.zone.SetSize(max(3, int(BAR_W * strikeLenMs / float(self.windowMs))), BAR_H)
			self.zone.Show()
			self.strikeButton.Show()
			self.hintLine.SetText("İşaret yeşil bölgedeyken bir kez \"Vur\": cevher şansı artar.")
		self.marker.Show()
		self.Show()
		self.SetTop()

	def __Strike(self):
		if self.kind != KIND_MINING or self.struck or not self.sequence:
			return
		self.struck = True
		self.strikeButton.Hide()
		net.SendGatheringStrike(self.sequence)
		self.hintLine.SetText("Vuruşun gönderildi; sonucu sunucu belirler.")

	def OnFishingResult(self):
		if self.kind == KIND_FISHING:
			self.Hide()

	def OnUpdate(self):
		if not self.kind:
			return
		elapsed = (app.GetTime() - self.startedAt) * 1000.0
		fraction = min(1.0, elapsed / float(self.windowMs))
		self.marker.SetPosition(BAR_X + int(BAR_W * fraction) - 1, BAR_Y - 3)
		if elapsed > self.windowMs + 1500:
			self.kind = 0
			self.Hide()

	def Open(self, mode=1):
		# From the system menu: explain where the timing comes from.
		if not self.kind:
			self.__HideBars()
			self.SetTitleName("Yan Meslekler")
			self.statusLine.SetText("Olta veya kazma ile çalışınca bu pencere kendiliğinden açılır.")
			self.hintLine.SetText("Zamanlamayı ve sonucu sunucu belirler; ustalık aletinin seviyesidir.")
		self.Show()
		self.SetTop()

	def Close(self):
		self.Hide()

	def OnPressEscapeKey(self):
		self.Hide()
		return True

# -*- coding: utf-8 -*-
"""D2.1 Unvanlar: titles earned on the server, shown above the name to everyone nearby.

The catalog comes from the shared C++ table (net.GetTitleCatalog); which titles the character owns
and which one is selected come from the server. Selecting only sends a request.
"""

import app
import net
import ui
from uimodern import ModernBoardWithTitleBar, CreateButton, COLORS

ROWS = 14
COLOR_OWNED = 0xffe8edf5
COLOR_LOCKED = 0xff7d8696
COLOR_HINT = 0xffb8c2d1


def SourceText(achievementIndex, flag):
	if achievementIndex >= 0:
		try:
			import uiachievement
			counter, target, _points, _vnum, _count, name = uiachievement.TABLE[achievementIndex]
			return "Başarım: %s (%d %s)" % (name, target, uiachievement.COUNTERS[counter].lower())
		except (ImportError, AttributeError, IndexError, ValueError):
			return "Başarım"
	if flag == "title.ox":
		return "Bilgi Yarışmasını kazan"
	if flag.startswith("title.season"):
		return "Sezon %s son kademesine ulaş" % flag[len("title.season"):]
	return ""


class TitleBadgeWindow(ModernBoardWithTitleBar):
	WIDTH = 520
	HEIGHT = 470

	def __init__(self, interface=None):
		ModernBoardWithTitleBar.__init__(self)
		self.SetSize(self.WIDTH, self.HEIGHT)
		self.AddFlag("movable")
		self.AddFlag("float")
		self.SetTitleName("Unvanlar")
		self.SetCloseEvent(ui.__mem_func__(self.Close))
		self.sequence = 0
		self.owned = 0
		self.selected = 0
		try:
			self.catalog = list(net.GetTitleCatalog()) if app.ENABLE_TITLES else []
		except AttributeError:
			self.catalog = []
		self.header = self.__Text(18, 38, COLORS.get("text", COLOR_OWNED))
		self.rows = []
		for index in range(ROWS):
			y = 64 + index * 26
			name = self.__Text(24, y + 4, COLOR_OWNED)
			source = self.__Text(180, y + 4, COLOR_HINT)
			button = CreateButton()
			button.SetParent(self)
			button.SetPosition(self.WIDTH - 104, y)
			button.SetSize(84, 22)
			button.Hide()
			self.rows.append((name, source, button))
		self.clearButton = CreateButton()
		self.clearButton.SetParent(self)
		self.clearButton.SetPosition(18, self.HEIGHT - 38)
		self.clearButton.SetSize(150, 26)
		self.clearButton.SetText("Unvanı gizle")
		self.clearButton.SetEvent(ui.__mem_func__(self.__Select), 0)
		self.clearButton.Show()
		self.SetCenterPosition()

	def __del__(self):
		ModernBoardWithTitleBar.__del__(self)

	def __Text(self, x, y, color):
		line = ui.TextLine()
		line.SetParent(self)
		line.SetPosition(x, y)
		line.SetPackedFontColor(color)
		line.Show()
		return line

	def __Request(self, action, title=0):
		self.sequence = (self.sequence % 0x7fffffff) + 1
		if not net.SendTitleRequest(self.sequence, action, title):
			self.header.SetText("Sunucuya ulaşılamadı.")

	def __Select(self, title):
		self.__Request(2, title)

	def OnServerList(self, sequence, owned, selected):
		if sequence and sequence != self.sequence:
			return
		self.owned, self.selected = owned, selected
		self.__Refresh()

	def __Refresh(self):
		if not self.catalog:
			self.header.SetText("Unvanlar bu sürümde kapalı.")
			return
		count = sum(1 for row in self.catalog if self.owned & (1 << row[0]))
		current = next((row[1] for row in self.catalog if row[0] == self.selected), "yok")
		self.header.SetText("Kazanılan: %d / %d   |   Seçili: %s" % (count, len(self.catalog), current))
		for index, (name, source, button) in enumerate(self.rows):
			if index >= len(self.catalog):
				name.SetText("")
				source.SetText("")
				button.Hide()
				continue
			titleId, titleName, color, achievementIndex, flag = self.catalog[index]
			owned = bool(self.owned & (1 << titleId))
			name.SetPackedFontColor(color if owned else COLOR_LOCKED)
			name.SetText(titleName)
			source.SetText(SourceText(achievementIndex, flag))
			if titleId == self.selected:
				button.SetText("Seçili")
				button.Disable()
				button.Show()
			elif owned:
				button.SetText("Seç")
				button.Enable()
				button.SetEvent(ui.__mem_func__(self.__Select), titleId)
				button.Show()
			else:
				button.Hide()

	def Open(self):
		self.Show()
		self.SetTop()
		self.__Refresh()
		if self.catalog:
			self.__Request(1)

	def Close(self):
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

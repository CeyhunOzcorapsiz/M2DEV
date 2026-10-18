# -*- coding: utf-8 -*-
"""C2 Kadim Geçitler: pick a region and tier; the server runs the instance.

Regions, weekly mutators, cleared tiers, costs and rewards all come from the server (the shared
table in common/ancient_portals.h). The run itself shows the K17 stage HUD.
"""

import app
import net
import ui
from uimodern import ModernBoardWithTitleBar, CreateButton, COLORS

ACTION_LIST, ACTION_START = 1, 2
MAX_TIER = 10
MUTATORS = (
	("Kalabalık", "Canavar sayısı %40 fazla."),
	("Acele", "Süre %25 kısa."),
	("Ağır Darbe", "Zorluk bir kademe yukarıda."),
	("Bereket", "Ödül %50 fazla."),
	("Uzun Nefes", "Süre %30 uzun."),
)
STATUS = ("", "İstek geçersiz.", "Bu bölge için seviyen düşük.", "Grubu yalnız parti lideri başlatabilir.",
	"Bir zindanın içindeyken başlatılamaz.", "Önce önceki kademeyi temizlemelisin.", "Çantanda yeterli Mühür Tozu yok.",
	"Yeterli Yang yok.", "Bu kanalda bölge haritası yok; başka bir kanala geç.", "Yeni bir geçit için biraz bekle.",
	"Geçit açılamadı, bedel iade edildi.")
COLOR_TEXT = 0xffe8edf5
COLOR_HINT = 0xffb8c2d1
COLOR_DONE = 0xff7bd88f
COLOR_SELECTED = 0xffffd54f


def CostText(tier):
	return "Bedel: %d Mühür Tozu + %d Yang" % (5 * tier, 25000 * tier)


class AncientPortalsWindow(ModernBoardWithTitleBar):
	WIDTH = 520
	HEIGHT = 420

	def __init__(self):
		ModernBoardWithTitleBar.__init__(self)
		self.SetSize(self.WIDTH, self.HEIGHT)
		self.AddFlag("movable")
		self.AddFlag("float")
		self.SetTitleName("Kadim Geçitler")
		self.SetCloseEvent(ui.__mem_func__(self.Close))
		self.sequence = 0
		self.region = 0
		self.tier = 1
		self.cleared = ()
		self.mutators = ()
		try:
			self.regions = list(net.GetPortalRegions()) if app.ENABLE_ANCIENT_PORTALS else []
		except AttributeError:
			self.regions = []
		self.mutatorLines = [self.__Text(18, 38 + i * 18, "", COLOR_HINT) for i in range(2)]
		self.regionRows = []
		for index in range(len(self.regions)):
			y = 84 + index * 30
			button = CreateButton()
			button.SetParent(self)
			button.SetPosition(18, y)
			button.SetSize(220, 24)
			button.SetEvent(ui.__mem_func__(self.__SelectRegion), index)
			button.Show()
			info = self.__Text(250, y + 5, "", COLOR_HINT)
			self.regionRows.append((button, info))
		y = 100 + len(self.regions) * 30
		self.tierLine = self.__Text(18, y, "", COLORS.get("text", COLOR_TEXT))
		self.__Button(250, y - 4, 40, "-", self.__Tier, -1)
		self.__Button(296, y - 4, 40, "+", self.__Tier, 1)
		self.costLine = self.__Text(18, y + 26, "", COLOR_HINT)
		self.rewardLine = self.__Text(18, y + 46, "", COLOR_HINT)
		self.status = self.__Text(18, self.HEIGHT - 32, "", COLOR_HINT)
		self.startButton = self.__Button(self.WIDTH - 150, self.HEIGHT - 40, 130, "Geçidi aç", self.__Start)
		self.SetCenterPosition()

	def __del__(self):
		ModernBoardWithTitleBar.__del__(self)

	def __Text(self, x, y, text, color=COLOR_TEXT):
		line = ui.TextLine()
		line.SetParent(self)
		line.SetPosition(x, y)
		line.SetPackedFontColor(color)
		line.SetText(text)
		line.Show()
		return line

	def __Button(self, x, y, w, text, event, *args):
		button = CreateButton()
		button.SetParent(self)
		button.SetPosition(x, y)
		button.SetSize(w, 24)
		button.SetText(text)
		button.SetEvent(ui.__mem_func__(event), *args)
		button.Show()
		return button

	def __Request(self, action):
		if not app.ENABLE_ANCIENT_PORTALS:
			self.status.SetText("Kadim Geçitler bu sürümde kapalı.")
			return
		self.sequence = (self.sequence % 0x7fffffff) + 1
		if not net.SendAncientPortal(self.sequence, action, self.region if action == ACTION_START else 0,
				self.tier if action == ACTION_START else 1):
			self.status.SetText("Sunucuya ulaşılamadı.")

	def __SelectRegion(self, index):
		self.region = index
		self.tier = min(MAX_TIER, (self.cleared[index] if index < len(self.cleared) else 0) + 1)
		self.__Refresh()

	def __Tier(self, step):
		unlocked = (self.cleared[self.region] if self.region < len(self.cleared) else 0) + 1
		self.tier = max(1, min(min(MAX_TIER, unlocked), self.tier + step))
		self.__Refresh()

	def __Start(self):
		self.__Request(ACTION_START)

	def OnServerInfo(self, sequence, action, status, mutatorA, mutatorB, cleared):
		if sequence != self.sequence:
			return
		self.cleared = tuple(cleared)
		self.mutators = (mutatorA, mutatorB)
		if status:
			self.status.SetText(STATUS[status] if status < len(STATUS) else "İstek reddedildi.")
		elif action == ACTION_START:
			self.status.SetText("Geçit açıldı. Hedef ve süre ekranın üstünde.")
		else:
			self.status.SetText("")
		self.__Refresh()

	def __Refresh(self):
		for slot, line in enumerate(self.mutatorLines):
			if slot < len(self.mutators) and self.mutators[slot] < len(MUTATORS):
				name, text = MUTATORS[self.mutators[slot]]
				line.SetText("Bu haftanın mutatörü: %s - %s" % (name, text))
			else:
				line.SetText("")
		for index, (button, info) in enumerate(self.regionRows):
			name, minLevel = self.regions[index]
			done = self.cleared[index] if index < len(self.cleared) else 0
			button.SetText(name)
			info.SetPackedFontColor(COLOR_SELECTED if index == self.region else (COLOR_DONE if done else COLOR_HINT))
			info.SetText("Sv. %d+   Temizlenen: %d/%d" % (minLevel, done, MAX_TIER))
		if not self.regions:
			self.tierLine.SetText("Kadim Geçitler bu sürümde kapalı.")
			return
		self.tierLine.SetText("%s - Kademe %d" % (self.regions[self.region][0], self.tier))
		self.costLine.SetText(CostText(self.tier))
		bounty = 3 in self.mutators
		yang = 30000 * self.tier * (3 if bounty else 2) // 2
		self.rewardLine.SetText("Başlatana ödül: %d Yang + %d Mühür Tozu (ilk temizlemede iki kat toz)" %
			(yang, 10 * self.tier * (3 if bounty else 2) // 2))

	def Open(self):
		self.Show()
		self.SetTop()
		self.__Refresh()
		self.__Request(ACTION_LIST)

	def Close(self):
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

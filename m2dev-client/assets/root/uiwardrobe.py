# -*- coding: utf-8 -*-
"""D5.1 Görünüm Arşivi: looks collected by the account, kept by the server.

Every body armour and weapon a character equips joins the account's archive. A collected look
can be shown over the equipped item of the same kind (weapon looks only within the same weapon
type); the item and its stats never change. The server checks everything and charges the fee.
"""

import app
import item
import net
import player
import ui
from uimodern import ModernBoardWithTitleBar, CreateButton, COLORS

ACTION_LIST, ACTION_APPLY, ACTION_CLEAR = 1, 2, 3
SLOT_BODY, SLOT_WEAPON = 0, 1
SLOT_NAMES = ("Zırh", "Silah")
STATUS = ("", "İstek geçersiz.", "Arşiv yükleniyor, birazdan tekrar dene.", "Bu görünüm arşivinde yok.",
	"Bu bölmede kuşanılmış bir eşya yok.", "Bu görünüm kuşandığın eşyaya uymuyor.", "Yeterli Yang yok (50.000).",
	"Biraz yavaş: tekrar dene.")
ROWS = 10
COLOR_TEXT = 0xffe8edf5
COLOR_HINT = 0xffb8c2d1
COLOR_ACTIVE = 0xff7bd88f


def SlotOfVnum(vnum):
	item.SelectItem(vnum)
	itemType, subType = item.GetItemType(), item.GetItemSubType()
	if itemType == item.ITEM_TYPE_ARMOR and subType == item.ARMOR_BODY:
		return SLOT_BODY
	if itemType == item.ITEM_TYPE_WEAPON:
		return SLOT_WEAPON
	return -1


class WardrobeWindow(ModernBoardWithTitleBar):
	WIDTH = 520
	HEIGHT = 450

	def __init__(self):
		ModernBoardWithTitleBar.__init__(self)
		self.SetSize(self.WIDTH, self.HEIGHT)
		self.AddFlag("movable")
		self.AddFlag("float")
		self.SetTitleName("Görünüm Arşivi")
		self.SetCloseEvent(ui.__mem_func__(self.Close))
		self.sequence = 0
		self.slot = SLOT_BODY
		self.page = 0
		self.looks = []
		self.current = [0, 0]
		self.__Build()
		self.SetCenterPosition()

	def __del__(self):
		ModernBoardWithTitleBar.__del__(self)

	def __Text(self, x, y, text="", color=COLOR_TEXT):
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
		button.SetSize(w, 22)
		button.SetText(text)
		button.SetEvent(ui.__mem_func__(event), *args)
		button.Show()
		return button

	def __Build(self):
		self.__Button(18, 34, 100, "Zırh", self.__SetSlot, SLOT_BODY)
		self.__Button(124, 34, 100, "Silah", self.__SetSlot, SLOT_WEAPON)
		self.currentLine = self.__Text(18, 64, "", COLORS.get("text", COLOR_TEXT))
		self.rows = []
		for index in range(ROWS):
			y = 90 + index * 28
			name = self.__Text(24, y + 4)
			button = self.__Button(self.WIDTH - 130, y, 110, "Göster", self.__Apply, index)
			self.rows.append((name, button))
		self.__Button(18, self.HEIGHT - 70, 90, "< Önceki", self.__Page, -1)
		self.__Button(114, self.HEIGHT - 70, 90, "Sonraki >", self.__Page, 1)
		self.__Button(self.WIDTH - 190, self.HEIGHT - 70, 170, "Kendi görünümüne dön", self.__Clear)
		self.status = self.__Text(18, self.HEIGHT - 38, "Görünüm değiştirmek 50.000 Yang; geri dönmek ücretsiz.", COLOR_HINT)

	def __Request(self, action, vnum=0):
		if not app.ENABLE_WARDROBE:
			self.status.SetText("Görünüm Arşivi bu sürümde kapalı.")
			return
		self.sequence = (self.sequence % 0x7fffffff) + 1
		if not net.SendWardrobeRequest(self.sequence, action, self.slot, vnum):
			self.status.SetText("Sunucuya ulaşılamadı.")

	def __SetSlot(self, slot):
		self.slot, self.page = slot, 0
		self.__Refresh()

	def __Page(self, step):
		pages = max(1, (len(self.__Looks()) + ROWS - 1) // ROWS)
		self.page = (self.page + step) % pages
		self.__Refresh()

	def __Looks(self):
		return [vnum for vnum in self.looks if SlotOfVnum(vnum) == self.slot]

	def __Apply(self, index):
		looks = self.__Looks()
		position = self.page * ROWS + index
		if position < len(looks):
			self.__Request(ACTION_APPLY, looks[position])

	def __Clear(self):
		self.__Request(ACTION_CLEAR)

	def OnServerResult(self, sequence, action, status, bodyLook, weaponLook, looks):
		if sequence != self.sequence:
			return
		self.looks = sorted(looks)
		self.current = [bodyLook, weaponLook]
		if status:
			self.status.SetText(STATUS[status] if status < len(STATUS) else "İstek reddedildi.")
		elif action == ACTION_APPLY:
			self.status.SetText("Görünüm uygulandı; çevrendekiler de görüyor.")
		elif action == ACTION_CLEAR:
			self.status.SetText("Eşyanın kendi görünümüne dönüldü.")
		else:
			self.status.SetText("Arşivde %d görünüm var." % len(self.looks))
		self.__Refresh()

	def __Refresh(self):
		current = self.current[self.slot]
		if current:
			item.SelectItem(current)
			self.currentLine.SetText("%s görünümü: %s" % (SLOT_NAMES[self.slot], item.GetItemName()))
		else:
			self.currentLine.SetText("%s görünümü: eşyanın kendisi" % SLOT_NAMES[self.slot])
		looks = self.__Looks()
		for index, (name, button) in enumerate(self.rows):
			position = self.page * ROWS + index
			if position >= len(looks):
				name.SetText("" if position or looks else "Bu bölmede henüz görünüm yok; eşya kuşandıkça arşive eklenir.")
				button.Hide()
				continue
			vnum = looks[position]
			item.SelectItem(vnum)
			name.SetPackedFontColor(COLOR_ACTIVE if vnum == current else COLOR_TEXT)
			name.SetText(item.GetItemName())
			if vnum == current:
				button.SetText("Gösteriliyor")
				button.Disable()
			else:
				button.SetText("Göster")
				button.Enable()
			button.Show()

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

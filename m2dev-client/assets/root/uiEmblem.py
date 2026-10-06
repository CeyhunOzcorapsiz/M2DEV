# -*- coding: utf-8 -*-
import ui
import app
import chat
import player
import localeInfo
import uiToolTip

COLOR_GOLD = 0xFFFFD700
COLOR_GOLD_LIGHT = 0xFFFBE07A
COLOR_WHITE = 0xFFFFFFFF
COLOR_GREEN = 0xFF22C55E
COLOR_CYAN = 0xFF38BDF8
COLOR_PURPLE = 0xFFA855F7
COLOR_ORANGE = 0xFFFB923C
COLOR_DARK_BG = 0xF00D121C
COLOR_CARD_BG = 0xFF141C2B

class EmblemWindow(ui.ScriptWindow):
	"""
	M2DEV Emblem Inventory & Customization Window
	4 Categories:
	1. Sınıf Amblemleri (Class Emblems - 6 slot)
	2. Pasif Hayalet Rünler (Ghost Emblems - 4 slot)
	3. Aura Amblemleri (Aura Emblems - 3 slot)
	4. Ruh Amblemleri (Spirit Emblems - 3 slot)
	"""
	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.SetPosition((app.GetScreenWidth() - 360) / 2, (app.GetScreenHeight() - 420) / 2)
		self.SetSize(360, 420)
		self.AddFlag("movable")
		self.AddFlag("float")

		self.curTab = 0 # 0: Class, 1: Ghost, 2: Aura, 3: Spirit
		self.slots = {}
		self.tabButtons = []
		self.tooltip = uiToolTip.ItemToolTip()
		self.tooltip.HideToolTip()

		self.InitUI()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def InitUI(self):
		# Window board
		self.board = ui.Bar()
		self.board.SetParent(self)
		self.board.SetPosition(0, 0)
		self.board.SetSize(360, 420)
		self.board.SetColor(COLOR_DARK_BG)
		self.board.Show()

		# Header
		self.header = ui.Bar()
		self.header.SetParent(self.board)
		self.header.SetPosition(0, 0)
		self.header.SetSize(360, 32)
		self.header.SetColor(0xFF182236)
		self.header.Show()

		self.title = ui.TextLine()
		self.title.SetParent(self.header)
		self.title.SetPosition(14, 8)
		self.title.SetFontColor(COLOR_GOLD_LIGHT)
		self.title.SetText("🛡️ AMBLEM & RÜN ENVANTERİ (M2DEV)")
		self.title.Show()

		# Close button
		self.btnClose = ui.Button()
		self.btnClose.SetParent(self.header)
		self.btnClose.SetPosition(334, 8)
		self.btnClose.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
		self.btnClose.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
		self.btnClose.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
		self.btnClose.SetEvent(ui.__mem_func__(self.Close))
		self.btnClose.Show()

		# 4 Tabs bar
		tabs = ["Sınıf (6)", "Hayalet (4)", "Aura (3)", "Ruh (3)"]
		for i, tabName in enumerate(tabs):
			btn = ui.Bar()
			btn.SetParent(self.board)
			btn.SetPosition(12 + i * 84, 38)
			btn.SetSize(80, 24)
			btn.SetColor(0xFF202B3E if i == 0 else 0xFF141A26)
			btn.Show()

			lbl = ui.TextLine()
			lbl.SetParent(btn)
			lbl.SetPosition(10, 4)
			lbl.SetFontColor(COLOR_GOLD_LIGHT if i == 0 else COLOR_WHITE)
			lbl.SetText(tabName)
			lbl.Show()

			btn.SetMouseLeftButtonDownEvent(lambda idx=i: self.SelectTab(idx))
			self.tabButtons.append((btn, lbl))

		# Content Area
		self.contentArea = ui.Window()
		self.contentArea.SetParent(self.board)
		self.contentArea.SetPosition(12, 70)
		self.contentArea.SetSize(336, 338)
		self.contentArea.Show()

		self.RenderTabContent()

	def SelectTab(self, idx):
		self.curTab = idx
		for i, (btn, lbl) in enumerate(self.tabButtons):
			if i == idx:
				btn.SetColor(0xFF202B3E)
				lbl.SetFontColor(COLOR_GOLD_LIGHT)
			else:
				btn.SetColor(0xFF141A26)
				lbl.SetFontColor(COLOR_WHITE)
		self.RenderTabContent()

	def RenderTabContent(self):
		self.contentArea.Hide()
		self.contentArea = ui.Window()
		self.contentArea.SetParent(self.board)
		self.contentArea.SetPosition(12, 70)
		self.contentArea.SetSize(336, 338)
		self.contentArea.Show()

		tabConfigs = [
			("SINIF AMBLEMLERİ (CLASS EMBLEMS)", 6, [
				("1. Dread Reaper / Cyclone Art", "Ana Yetenek Dönüşümü", COLOR_GOLD),
				("2. Raging Fury / Int. Cyclone", "Hız & Menzil Çarpanı", COLOR_ORANGE),
				("3. Distant Strikes / Rush", "360° Alan & Tetik Hızı", COLOR_CYAN),
				("4. Expanding 3-Way / Devil", "Ek Dalga & Şeytani Kasırga", COLOR_PURPLE),
				("5. Mighty Aura", "Kılıç Çevirme & Beceri Ölçeği", COLOR_RED),
				("6. Piercing Strikes", "Zırh Kırma & Direnç Azaltma", COLOR_GREEN),
			]),
			("PASİF HAYALET RÜNLER (GHOST EMBLEMS)", 4, [
				("1. Hayalet Kritik Hasar", "+%2 ~ %5 Kritik Hasar", COLOR_PURPLE),
				("2. Hayalet Canavar Gücü", "+%5 ~ %10 Canavarlara Güç", COLOR_GREEN),
				("3. Hayalet Beceri Hasarı", "+%5 ~ %10 Beceri Hasarı", COLOR_CYAN),
				("4. Hayalet Evrensellik", "+5 ~ +15 Tüm Statüler", COLOR_GOLD),
			]),
			("AURA AMBLEMLERİ (AURA EMBLEMS)", 3, [
				("1. Master of Abilities", "+%20 ~ %60 Yetenek Gücü", COLOR_CYAN),
				("2. Sign of Bravery", "+150m ~ +350m Çekme Menzili", COLOR_ORANGE),
				("3. Seal of Decay", "Vuruşta MP & Zehir Patlaması", COLOR_PURPLE),
			]),
			("RUH AMBLEMLERİ (SPIRIT EMBLEMS)", 3, [
				("1. Spirit of Force", "Kritik Hasar Çarpanı", COLOR_RED),
				("2. Spirit of Power", "Doğrudan Saldırı Değeri (+AV)", COLOR_GOLD),
				("3. Spirit of Wisdom", "Beceri Hasarı & Büyü Gücü", COLOR_CYAN),
			]),
		]

		titleStr, slotCount, slotData = tabConfigs[self.curTab]

		# Subheader
		secTitle = ui.TextLine()
		secTitle.SetParent(self.contentArea)
		secTitle.SetPosition(6, 4)
		secTitle.SetFontColor(COLOR_GOLD)
		secTitle.SetText(titleStr)
		secTitle.Show()

		# Render Slot Cards
		for i in range(slotCount):
			card = ui.Bar()
			card.SetParent(self.contentArea)
			card.SetPosition(4, 26 + i * 50)
			card.SetSize(328, 44)
			card.SetColor(COLOR_CARD_BG)
			card.Show()

			# Slot icon box
			iconBox = ui.Bar()
			iconBox.SetParent(card)
			iconBox.SetPosition(6, 6)
			iconBox.SetSize(32, 32)
			iconBox.SetColor(0xFF0A0E18)
			iconBox.Show()

			iconText = ui.TextLine()
			iconText.SetParent(iconBox)
			iconText.SetPosition(10, 8)
			iconText.SetFontColor(COLOR_GOLD_LIGHT)
			iconText.SetText("%d" % (i + 1))
			iconText.Show()

			name, desc, col = slotData[i]

			nameLbl = ui.TextLine()
			nameLbl.SetParent(card)
			nameLbl.SetPosition(46, 6)
			nameLbl.SetFontColor(col)
			nameLbl.SetText(name)
			nameLbl.Show()

			descLbl = ui.TextLine()
			descLbl.SetParent(card)
			descLbl.SetPosition(46, 22)
			descLbl.SetFontColor(0xFF94A3B8)
			descLbl.SetText(desc)
			descLbl.Show()

	def Open(self):
		self.Show()

	def Close(self):
		self.Hide()

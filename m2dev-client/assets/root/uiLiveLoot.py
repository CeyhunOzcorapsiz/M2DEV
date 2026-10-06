# -*- coding: utf-8 -*-
import ui
import app
import chat
import player
import localeInfo
import wndMgr

COLOR_GOLD = 0xFFFFD700
COLOR_GOLD_LIGHT = 0xFFFBE07A
COLOR_WHITE = 0xFFFFFFFF
COLOR_GREEN = 0xFF22C55E
COLOR_CYAN = 0xFF38BDF8
COLOR_PURPLE = 0xFFA855F7
COLOR_ORANGE = 0xFFFB923C
COLOR_RED = 0xFFEF4444
COLOR_GRAY = 0xFF94A3B8
COLOR_DARK_BG = 0xEE0B0F17

def FormatYang(val):
	if val >= 1000000000:
		return "%.2f kkk" % (val / 1000000000.0)
	elif val >= 1000000:
		return "%.2f kk" % (val / 1000000.0)
	elif val >= 1000:
		return "%.1f k" % (val / 1000.0)
	return "%d" % val

class LiveLootAnalyzer(ui.Window):
	"""
	M2DEV Live Loot & Yang/Hour Analyzer HUD
	Surpasses Nihor2's manual root log export and web upload.
	Provides 100% in-game live financial & drop telemetry.
	"""
	def __init__(self):
		ui.Window.__init__(self)
		self.SetPosition(wndMgr.GetScreenWidth() - 250, 200)
		self.SetSize(240, 280)
		self.AddFlag("movable")
		self.AddFlag("float")

		self.isMinimized = False
		self.sessionStartTime = app.GetTime()
		self.totalYangGained = 0
		self.metinCount = 0
		self.bossCount = 0
		self.dropCounters = {
			"Shard": 0,
			"Energy Fragment": 0,
			"Soulstone": 0,
			"Green Gem": 0,
			"Blue Gem": 0,
			"Chaos Orb": 0,
			"Divine Orb": 0,
			"Exalted Orb": 0,
		}

		self.InitUI()

	def __del__(self):
		ui.Window.__del__(self)

	def InitUI(self):
		self.board = ui.Bar()
		self.board.SetParent(self)
		self.board.SetPosition(0, 0)
		self.board.SetSize(240, 280)
		self.board.SetColor(COLOR_DARK_BG)
		self.board.Show()

		# Top header bar
		self.header = ui.Bar()
		self.header.SetParent(self.board)
		self.header.SetPosition(0, 0)
		self.header.SetSize(240, 26)
		self.header.SetColor(0xFF141A28)
		self.header.Show()

		self.title = ui.TextLine()
		self.title.SetParent(self.header)
		self.title.SetPosition(8, 5)
		self.title.SetPackedFontColor(COLOR_GOLD_LIGHT)
		self.title.SetText("📊 CANLI LOOT & YANG ANALİZİ")
		self.title.Show()

		# Min/Max button
		self.btnToggle = ui.Button()
		self.btnToggle.SetParent(self.header)
		self.btnToggle.SetPosition(218, 5)
		self.btnToggle.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
		self.btnToggle.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
		self.btnToggle.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
		self.btnToggle.SetEvent(ui.__mem_func__(self.ToggleMinimize))
		self.btnToggle.Show()

		# Body area
		self.body = ui.Window()
		self.body.SetParent(self.board)
		self.body.SetPosition(0, 28)
		self.body.SetSize(240, 250)
		self.body.Show()

		# Timer & Yang
		self.timerText = ui.TextLine()
		self.timerText.SetParent(self.body)
		self.timerText.SetPosition(12, 6)
		self.timerText.SetPackedFontColor(COLOR_GRAY)
		self.timerText.SetText("Oturum: 00:00:00")
		self.timerText.Show()

		self.yangTotalText = ui.TextLine()
		self.yangTotalText.SetParent(self.body)
		self.yangTotalText.SetPosition(12, 24)
		self.yangTotalText.SetPackedFontColor(COLOR_GOLD)
		self.yangTotalText.SetText("Toplam Yang: 0")
		self.yangTotalText.Show()

		self.yangPerHourText = ui.TextLine()
		self.yangPerHourText.SetParent(self.body)
		self.yangPerHourText.SetPosition(12, 42)
		self.yangPerHourText.SetPackedFontColor(COLOR_GREEN)
		self.yangPerHourText.SetText("Yang / Saat: 0 Yang/h")
		self.yangPerHourText.Show()

		# Divider
		div1 = ui.Bar()
		div1.SetParent(self.body)
		div1.SetPosition(10, 62)
		div1.SetSize(220, 1)
		div1.SetColor(0x44D4AF37)
		div1.Show()

		# Metin & Boss stats
		self.metinText = ui.TextLine()
		self.metinText.SetParent(self.body)
		self.metinText.SetPosition(12, 68)
		self.metinText.SetPackedFontColor(COLOR_ORANGE)
		self.metinText.SetText("Kesilen Metin: 0")
		self.metinText.Show()

		self.bossText = ui.TextLine()
		self.bossText.SetParent(self.body)
		self.bossText.SetPosition(120, 68)
		self.bossText.SetPackedFontColor(COLOR_RED)
		self.bossText.SetText("Kesilen Boss: 0")
		self.bossText.Show()

		# Drops title
		dropTitle = ui.TextLine()
		dropTitle.SetParent(self.body)
		dropTitle.SetPosition(12, 88)
		dropTitle.SetPackedFontColor(COLOR_CYAN)
		dropTitle.SetText("Düşen Özel Eşyalar:")
		dropTitle.Show()

		# Drop labels
		self.dropLabels = {}
		items = [
			("Shard", COLOR_CYAN),
			("Energy Fragment", COLOR_GREEN),
			("Soulstone", COLOR_PURPLE),
			("Green Gem", COLOR_GREEN),
			("Blue Gem", COLOR_CYAN),
			("Chaos Orb", COLOR_ORANGE),
			("Divine Orb", COLOR_GOLD),
			("Exalted Orb", COLOR_PURPLE)
		]
		for idx, (itemName, col) in enumerate(items):
			yPos = 108 + (idx * 15)
			lbl = ui.TextLine()
			lbl.SetParent(self.body)
			lbl.SetPosition(16, yPos)
			lbl.SetPackedFontColor(col)
			lbl.SetText("• %s: 0" % itemName)
			lbl.Show()
			self.dropLabels[itemName] = lbl

		# Reset button
		self.btnReset = ui.Button()
		self.btnReset.SetParent(self.body)
		self.btnReset.SetPosition(12, 226)
		self.btnReset.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
		self.btnReset.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
		self.btnReset.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
		self.btnReset.SetText("🔄 Oturumu Sıfırla")
		self.btnReset.SetEvent(ui.__mem_func__(self.ResetSession))
		self.btnReset.Show()

	def ToggleMinimize(self):
		self.isMinimized = not self.isMinimized
		if self.isMinimized:
			self.SetSize(240, 26)
			self.board.SetSize(240, 26)
			self.body.Hide()
		else:
			self.SetSize(240, 280)
			self.board.SetSize(240, 280)
			self.body.Show()

	def ResetSession(self):
		self.sessionStartTime = app.GetTime()
		self.totalYangGained = 0
		self.metinCount = 0
		self.bossCount = 0
		for k in self.dropCounters:
			self.dropCounters[k] = 0
			if k in self.dropLabels:
				self.dropLabels[k].SetText("• %s: 0" % k)
		self.UpdateDisplay()
		chat.AppendChat(chat.CHAT_TYPE_INFO, "<M2DEV> Canlı Loot oturumu sıfırlandı.")

	def RecordYang(self, amount):
		if amount > 0:
			self.totalYangGained += amount
			self.UpdateDisplay()

	def RecordDrop(self, itemName, count=1):
		if itemName in self.dropCounters:
			self.dropCounters[itemName] += count
			if itemName in self.dropLabels:
				self.dropLabels[itemName].SetText("• %s: %d" % (itemName, self.dropCounters[itemName]))
		self.UpdateDisplay()

	def RecordMetinKill(self):
		self.metinCount += 1
		self.metinText.SetText("Kesilen Metin: %d" % self.metinCount)

	def RecordBossKill(self):
		self.bossCount += 1
		self.bossText.SetText("Kesilen Boss: %d" % self.bossCount)

	def UpdateDisplay(self):
		elapsed = max(1.0, app.GetTime() - self.sessionStartTime)
		hrs = int(elapsed // 3600)
		mins = int((elapsed % 3600) // 60)
		secs = int(elapsed % 60)
		self.timerText.SetText("Oturum: %02d:%02d:%02d" % (hrs, mins, secs))

		self.yangTotalText.SetText("Toplam Yang: %s" % FormatYang(self.totalYangGained))
		yangPerHour = (self.totalYangGained / elapsed) * 3600.0
		self.yangPerHourText.SetText("Yang / Saat: %s/h" % FormatYang(yangPerHour))

	def OnUpdate(self):
		self.UpdateDisplay()

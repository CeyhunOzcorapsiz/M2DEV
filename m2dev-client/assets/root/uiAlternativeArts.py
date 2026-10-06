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
COLOR_BG = 0xEE0D121C

class AlternativeArtsHUD(ui.Window):
	"""
	Alternative Arts HUD (M2DEV)
	Real-time combat art indicators for all 8 PoE-style specializations:
	- Shadow Momentum & Flicker Strike (Ninja)
	- Cyclone & Frenzy (Body Warrior)
	- Earthshaker & Repeating Stomp (Mental Warrior)
	- Void Blade & Dark Curse (Weapon Sura)
	- Abyssal Nova & Flame Split (Black Magic Sura)
	- Solar Flare & Star Shower (Dragon Shaman)
	- Chain Conductor & Lightning (Healer / Archer)
	- Cavalry Charge (Mounted Combat - M2DEV Unique Innovation)
	"""
	def __init__(self):
		ui.Window.__init__(self)
		self.SetPosition(20, 160)
		self.SetSize(210, 165)
		self.AddFlag("movable")
		self.AddFlag("float")

		self.artType = "CYCLONE"
		self.stacks = 0
		self.maxStacks = 5
		self.charges = 0
		self.maxCharges = 6
		self.durationRemain = 0.0
		self.maxDuration = 7.0
		self.isActive = False

		self.InitUI()

	def __del__(self):
		ui.Window.__del__(self)

	def InitUI(self):
		# Background panel
		self.board = ui.Bar()
		self.board.SetParent(self)
		self.board.SetPosition(0, 0)
		self.board.SetSize(210, 165)
		self.board.SetColor(COLOR_BG)
		self.board.Show()

		# Border decoration
		self.topBorder = ui.Bar()
		self.topBorder.SetParent(self)
		self.topBorder.SetPosition(0, 0)
		self.topBorder.SetSize(210, 2)
		self.topBorder.SetColor(COLOR_GOLD)
		self.topBorder.Show()

		# Title
		self.titleText = ui.TextLine()
		self.titleText.SetParent(self.board)
		self.titleText.SetPosition(10, 8)
		self.titleText.SetPackedFontColor(COLOR_GOLD_LIGHT)
		self.titleText.SetText("⚔ ALTERNATIVE ARTS")
		self.titleText.Show()

		# Close button
		self.btnClose = ui.Button()
		self.btnClose.SetParent(self.board)
		self.btnClose.SetPosition(186, 6)
		self.btnClose.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
		self.btnClose.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
		self.btnClose.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
		self.btnClose.SetEvent(ui.__mem_func__(self.Hide))
		self.btnClose.Show()

		# Subtitle / Current Art Name
		self.artNameText = ui.TextLine()
		self.artNameText.SetParent(self.board)
		self.artNameText.SetPosition(10, 26)
		self.artNameText.SetPackedFontColor(COLOR_CYAN)
		self.artNameText.SetText("Bedensel: Kasırga Modu")
		self.artNameText.Show()

		# Stack Counter text
		self.stackText = ui.TextLine()
		self.stackText.SetParent(self.board)
		self.stackText.SetPosition(10, 48)
		self.stackText.SetPackedFontColor(COLOR_WHITE)
		self.stackText.SetText("Yük / Seviye: 0 / 5 (+0% Bonus)")
		self.stackText.Show()

		# Stack Pips / Visual indicators (5 boxes)
		self.pipBars = []
		for i in range(5):
			pip = ui.Bar()
			pip.SetParent(self.board)
			pip.SetPosition(10 + i * 38, 68)
			pip.SetSize(34, 8)
			pip.SetColor(0xFF222834)
			pip.Show()
			self.pipBars.append(pip)

		# Duration progress bar (back)
		self.durationBack = ui.Bar()
		self.durationBack.SetParent(self.board)
		self.durationBack.SetPosition(10, 84)
		self.durationBack.SetSize(190, 6)
		self.durationBack.SetColor(0xFF1E2430)
		self.durationBack.Show()

		# Duration progress bar (fill)
		self.durationFill = ui.Bar()
		self.durationFill.SetParent(self.board)
		self.durationFill.SetPosition(10, 84)
		self.durationFill.SetSize(0, 6)
		self.durationFill.SetColor(COLOR_GOLD)
		self.durationFill.Show()

		# Flicker / Secondary charge indicators
		self.chargeText = ui.TextLine()
		self.chargeText.SetParent(self.board)
		self.chargeText.SetPosition(10, 96)
		self.chargeText.SetPackedFontColor(COLOR_PURPLE)
		self.chargeText.SetText("Flicker Şarjı: 6 / 6 [HAZIR]")
		self.chargeText.Show()

		# Mount Surge Indicator (M2DEV Innovation)
		self.mountSurgeText = ui.TextLine()
		self.mountSurgeText.SetParent(self.board)
		self.mountSurgeText.SetPosition(10, 114)
		self.mountSurgeText.SetPackedFontColor(COLOR_GREEN)
		self.mountSurgeText.SetText("Süvari Şarjı: Aktif (+35% Hasar)")
		self.mountSurgeText.Show()

		# Quick Preview / Test buttons row (8 classes switcher)
		self.btnCycle = ui.Button()
		self.btnCycle.SetParent(self.board)
		self.btnCycle.SetPosition(10, 134)
		self.btnCycle.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
		self.btnCycle.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
		self.btnCycle.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
		self.btnCycle.SetText("Sınıf Değiştir 🔁")
		self.btnCycle.SetEvent(ui.__mem_func__(self.CycleNextArt))
		self.btnCycle.Show()

		self.btnStack = ui.Button()
		self.btnStack.SetParent(self.board)
		self.btnStack.SetPosition(110, 134)
		self.btnStack.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
		self.btnStack.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
		self.btnStack.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
		self.btnStack.SetText("Yük Ekle ⚡")
		self.btnStack.SetEvent(ui.__mem_func__(self.TestAddStack))
		self.btnStack.Show()

		self.artList = [
			("CYCLONE", "Bedensel: Kasırga Modu", COLOR_GOLD),
			("FRENZY", "Bedensel: Hiddet Yükü (3-Way)", COLOR_RED),
			("SHADOW_MOMENTUM", "Bıçakçı: Gölge Momentumu", COLOR_PURPLE),
			("FLICKER", "Bıçakçı: Flicker Strike", COLOR_CYAN),
			("EARTHSHAKER", "Zihinsel: Yere Vurma Titreşimi", COLOR_ORANGE),
			("VOID_BLADE", "Büyülü Sura: Kara Lanet", COLOR_CYAN),
			("ABYSSAL_NOVA", "Kara Büyü: Alev Patlaması", COLOR_RED),
			("SOLAR_FLARE", "Ejderha Şaman: Güneş Parıltısı", COLOR_GOLD_LIGHT),
			("CHAIN", "Okçu / İyileştirme: Yıldırım Ağı", COLOR_GREEN),
			("MOUNT_CHARGE", "Süvari Sanatı: Atlı Akın", COLOR_GREEN),
		]
		self.curArtIdx = 0

	def CycleNextArt(self):
		self.curArtIdx = (self.curArtIdx + 1) % len(self.artList)
		artType, name, col = self.artList[self.curArtIdx]
		self.UpdateArtStatus(artType, 3, 5, 4, 6, 5.0, 7.0)
		chat.AppendChat(chat.CHAT_TYPE_INFO, "<M2DEV Arts HUD> Seçilen Sanat: " + name)

	def TestAddStack(self):
		newStack = (self.stacks + 1) % (self.maxStacks + 1)
		artType, name, col = self.artList[self.curArtIdx]
		self.UpdateArtStatus(artType, newStack, 5, min(6, newStack + 1), 6, 6.0, 7.0)

	def UpdateArtStatus(self, artType, stacks, maxStacks, charges, maxCharges, durationRemain, maxDuration):
		self.artType = artType
		self.stacks = int(stacks)
		self.maxStacks = max(1, int(maxStacks))
		self.charges = int(charges)
		self.maxCharges = max(1, int(maxCharges))
		self.durationRemain = float(durationRemain)
		self.maxDuration = max(0.1, float(maxDuration))
		self.isActive = (self.stacks > 0 or self.charges > 0 or self.durationRemain > 0)

		# Titles & names
		names = {
			"SHADOW_MOMENTUM": "Bıçakçı: Gölge Momentumu",
			"FLICKER": "Bıçakçı: Flicker Strike",
			"CYCLONE": "Bedensel: Kasırga Modu",
			"FRENZY": "Bedensel: Hiddet Yükü (3-Way)",
			"EARTHSHAKER": "Zihinsel: Yere Vurma Titreşimi",
			"VOID_BLADE": "Büyülü Sura: Kara Lanet",
			"ABYSSAL_NOVA": "Kara Büyü: Alev Patlaması",
			"SOLAR_FLARE": "Ejderha Şaman: Güneş Parıltısı",
			"CHAIN": "Okçu / İyileştirme: Yıldırım Ağı",
			"MOUNT_CHARGE": "Süvari Sanatı: Atlı Akın",
		}
		self.artNameText.SetText(names.get(artType, artType))

		# Colors based on art
		colors = {
			"SHADOW_MOMENTUM": COLOR_PURPLE,
			"FLICKER": COLOR_CYAN,
			"CYCLONE": COLOR_GOLD,
			"FRENZY": COLOR_RED,
			"EARTHSHAKER": COLOR_ORANGE,
			"VOID_BLADE": COLOR_CYAN,
			"ABYSSAL_NOVA": COLOR_RED,
			"SOLAR_FLARE": COLOR_GOLD_LIGHT,
			"CHAIN": COLOR_GREEN,
			"MOUNT_CHARGE": COLOR_GREEN,
		}
		currentColor = colors.get(artType, COLOR_GOLD)
		self.durationFill.SetColor(currentColor)

		# Stacks
		self.stackText.SetText("Yük / Seviye: %d / %d (+%d%% Bonus)" % (self.stacks, self.maxStacks, self.stacks * 13))

		# Update pip bars
		for i in range(5):
			if i < self.stacks:
				self.pipBars[i].SetColor(currentColor)
			else:
				self.pipBars[i].SetColor(0xFF222834)

		# Duration bar
		if self.maxDuration > 0:
			pct = max(0.0, min(1.0, self.durationRemain / self.maxDuration))
			self.durationFill.SetSize(int(190 * pct), 6)

		# Charges
		if self.maxCharges > 0:
			self.chargeText.SetText("Flicker Şarjı: %d / %d" % (self.charges, self.maxCharges))
			if self.charges == self.maxCharges:
				self.chargeText.SetPackedFontColor(COLOR_GREEN)
			elif self.charges > 0:
				self.chargeText.SetPackedFontColor(COLOR_CYAN)
			else:
				self.chargeText.SetPackedFontColor(COLOR_GRAY)

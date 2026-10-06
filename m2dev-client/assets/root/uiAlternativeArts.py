# -*- coding: utf-8 -*-
import ui
import app
import chat
import player
import localeInfo

COLOR_GOLD = 0xFFFFD700
COLOR_GOLD_LIGHT = 0xFFFBE07A
COLOR_WHITE = 0xFFFFFFFF
COLOR_GREEN = 0xFF55FF55
COLOR_CYAN = 0xFF38BDF8
COLOR_PURPLE = 0xFFA855F7
COLOR_ORANGE = 0xFFFB923C
COLOR_RED = 0xFFFF5555
COLOR_GRAY = 0xFF888888
COLOR_BG = 0xCC0D121C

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
	- Chain Conductor (Archer Ninja)
	- Cavalry Charge (Mounted Combat - M2DEV Unique Innovation)
	"""
	def __init__(self):
		ui.Window.__init__(self)
		self.SetPosition(20, 160)
		self.SetSize(190, 140)
		self.AddFlag("movable")
		self.AddFlag("float")

		self.artType = "NONE"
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
		self.board.SetSize(190, 140)
		self.board.SetColor(COLOR_BG)
		self.board.Show()

		# Border decoration
		self.topBorder = ui.Bar()
		self.topBorder.SetParent(self)
		self.topBorder.SetPosition(0, 0)
		self.topBorder.SetSize(190, 2)
		self.topBorder.SetColor(COLOR_GOLD)
		self.topBorder.Show()

		# Title
		self.titleText = ui.TextLine()
		self.titleText.SetParent(self.board)
		self.titleText.SetPosition(10, 8)
		self.titleText.SetFontColor(COLOR_GOLD_LIGHT)
		self.titleText.SetText("⚔ ALTERNATIVE ARTS")
		self.titleText.Show()

		# Subtitle / Current Art Name
		self.artNameText = ui.TextLine()
		self.artNameText.SetParent(self.board)
		self.artNameText.SetPosition(10, 26)
		self.artNameText.SetFontColor(COLOR_CYAN)
		self.artNameText.SetText("Sistem Hazır")
		self.artNameText.Show()

		# Stack Counter text
		self.stackText = ui.TextLine()
		self.stackText.SetParent(self.board)
		self.stackText.SetPosition(10, 48)
		self.stackText.SetFontColor(COLOR_WHITE)
		self.stackText.SetText("Momentum: 0 / 5")
		self.stackText.Show()

		# Stack Pips / Visual indicators (5 boxes)
		self.pipBars = []
		for i in range(5):
			pip = ui.Bar()
			pip.SetParent(self.board)
			pip.SetPosition(10 + i * 34, 68)
			pip.SetSize(30, 8)
			pip.SetColor(0xFF222834)
			pip.Show()
			self.pipBars.append(pip)

		# Duration progress bar (back)
		self.durationBack = ui.Bar()
		self.durationBack.SetParent(self.board)
		self.durationBack.SetPosition(10, 84)
		self.durationBack.SetSize(170, 6)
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
		self.chargeText.SetFontColor(COLOR_PURPLE)
		self.chargeText.SetText("Flicker Şarjı: 6 / 6 [HAZIR]")
		self.chargeText.Show()

		# Mount Surge Indicator (M2DEV Innovation)
		self.mountSurgeText = ui.TextLine()
		self.mountSurgeText.SetParent(self.board)
		self.mountSurgeText.SetPosition(10, 114)
		self.mountSurgeText.SetFontColor(COLOR_GREEN)
		self.mountSurgeText.SetText("Süvari Şarjı: Aktif (+35% Hasar)")
		self.mountSurgeText.Show()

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
			"CHAIN": "Okçu Ninja: Yıldırım Ağı",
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
			self.durationFill.SetSize(int(170 * pct), 6)

		# Charges
		if self.maxCharges > 0:
			self.chargeText.SetText("Flicker Şarjı: %d / %d" % (self.charges, self.maxCharges))
			if self.charges == self.maxCharges:
				self.chargeText.SetFontColor(COLOR_GREEN)
			elif self.charges > 0:
				self.chargeText.SetFontColor(COLOR_CYAN)
			else:
				self.chargeText.SetFontColor(COLOR_RED)

		# Mount status
		if player.IsMountingHorse():
			self.mountSurgeText.SetText("🐎 Süvari: Aktif (+35% Darbe)")
			self.mountSurgeText.SetFontColor(COLOR_GREEN)
		else:
			self.mountSurgeText.SetText("Yaya Dövüş: Normal Hız")
			self.mountSurgeText.SetFontColor(COLOR_GRAY)

		if not self.IsShow():
			self.Show()

	def HideHUD(self):
		self.Hide()

	def OnUpdate(self):
		if self.durationRemain > 0:
			self.durationRemain = max(0.0, self.durationRemain - 0.05)
			if self.maxDuration > 0:
				pct = max(0.0, min(1.0, self.durationRemain / self.maxDuration))
				self.durationFill.SetSize(int(170 * pct), 6)

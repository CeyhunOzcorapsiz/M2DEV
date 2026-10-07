# -*- coding: utf-8 -*-
import ui
import uimodern as uimodern
import app
import chat
import player
import net
import snd
import localeInfo
import uiToolTip
import wndMgr

COLOR_GOLD = 0xFFFFD700
COLOR_GOLD_LIGHT = 0xFFFBE07A
COLOR_WHITE = 0xFFFFFFFF
COLOR_GREEN = 0xFF22C55E
COLOR_CYAN = 0xFF38BDF8
COLOR_PURPLE = 0xFFA855F7
COLOR_ORANGE = 0xFFFB923C
COLOR_RED = 0xFFEF4444
COLOR_DARK_BG = 0xFA0B0F18
COLOR_HEADER_BG = 0xFF141C2B
COLOR_CARD_BG = 0xFF121824
COLOR_CARD_BORDER = 0xFF222E42

COLOR_DARK_BG = uimodern.PanelColor("canvas", COLOR_DARK_BG)
COLOR_HEADER_BG = uimodern.PanelColor("raised", COLOR_HEADER_BG)
COLOR_CARD_BG = uimodern.PanelColor("panel", COLOR_CARD_BG)

class EmblemWindow(ui.Window):
	"""
	M2DEV 96-Emblem & Celestial Rune Sanctuary
	Complete ARPG Skill Transformation & Rune Socketing Engine:
	1. Sınıf Amblemleri (Class Emblems - 6 Yuva)
	2. Göksel Pasif Rünler (Celestial Runes - 4 Yuva)
	3. Aura Amblemleri (Aura Emblems - 3 Yuva)
	4. Ruh Amblemleri (Spirit Emblems - 3 Yuva)
	"""
	def __init__(self):
		ui.Window.__init__(self)
		self.SetPosition((wndMgr.GetScreenWidth() - 440) // 2, (wndMgr.GetScreenHeight() - 520) // 2)
		self.SetSize(440, 520)
		self.AddFlag("movable")
		self.AddFlag("float")

		self.curTab = 0 # 0: Sınıf, 1: Rünler, 2: Aura, 3: Ruh
		self.classFilter = 0 # 0: Tümü, 1: Savaşçı, 2: Ninja, 3: Sura, 4: Şaman
		self.tabButtons = []
		self.classButtons = []
		self.equippedSlots = {
			0: [True, True, True, True, True, True],
			1: [True, True, True, True],
			2: [True, True, True],
			3: [True, True, True],
		}

		self.InitUI()

	def __del__(self):
		ui.Window.__del__(self)

	def InitUI(self):
		# Window base
		self.board = ui.Bar()
		self.board.SetParent(self)
		self.board.SetPosition(0, 0)
		self.board.SetSize(440, 520)
		self.board.SetColor(COLOR_DARK_BG)
		self.board.Show()

		# Golden Top Border
		self.topLine = ui.Bar()
		self.topLine.SetParent(self.board)
		self.topLine.SetPosition(0, 0)
		self.topLine.SetSize(440, 2)
		self.topLine.SetColor(COLOR_GOLD)
		self.topLine.Show()

		# Header Bar
		self.header = ui.Bar()
		self.header.SetParent(self.board)
		self.header.SetPosition(0, 2)
		self.header.SetSize(440, 32)
		self.header.SetColor(COLOR_HEADER_BG)
		self.header.Show()

		self.title = ui.TextLine()
		self.title.SetParent(self.header)
		self.title.SetPosition(14, 8)
		self.title.SetPackedFontColor(COLOR_GOLD_LIGHT)
		self.title.SetText("🛡️ AMBLEM & GÖKSEL RÜN TAPINAĞI (M2DEV)")
		self.title.Show()

		# Close button
		self.btnClose = ui.Button()
		self.btnClose.SetParent(self.header)
		self.btnClose.SetPosition(414, 8)
		self.btnClose.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/close_button_01.sub"))
		self.btnClose.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/close_button_02.sub"))
		self.btnClose.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/close_button_03.sub"))
		uimodern.SetSystemDisabledVisual(self.btnClose, "d:/ymir work/ui/public/close_button_03.sub")
		self.btnClose.SetEvent(ui.__mem_func__(self.Close))
		self.btnClose.Show()

		# 4 Main Tabs
		tabs = ["Sınıf (6)", "Göksel Rün (4)", "Aura (3)", "Ruh (3)"]
		for i, tabName in enumerate(tabs):
			btn = ui.Button()
			btn.SetParent(self.board)
			btn.SetPosition(12 + i * 104, 38)
			btn.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_01.sub"))
			btn.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_02.sub"))
			btn.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_03.sub"))
			uimodern.SetSystemDisabledVisual(btn, "d:/ymir work/ui/public/middle_button_03.sub")
			btn.SetText(tabName)
			btn.SetEvent(lambda idx=i: self.SelectTab(idx))
			btn.Show()
			self.tabButtons.append(btn)

		# Class Filters Row (only for Class tab)
		self.filterBar = ui.Window()
		self.filterBar.SetParent(self.board)
		self.filterBar.SetPosition(12, 68)
		self.filterBar.SetSize(416, 24)
		self.filterBar.Show()

		filterNames = ["Tümü", "Savaşçı", "Ninja", "Sura", "Şaman"]
		for j, fName in enumerate(filterNames):
			fBtn = ui.Button()
			fBtn.SetParent(self.filterBar)
			fBtn.SetPosition(j * 82, 0)
			fBtn.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
			fBtn.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
			fBtn.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
			uimodern.SetSystemDisabledVisual(fBtn, "d:/ymir work/ui/public/small_button_03.sub")
			fBtn.SetText(fName)
			fBtn.SetEvent(lambda fIdx=j: self.SelectClassFilter(fIdx))
			fBtn.Show()
			self.classButtons.append(fBtn)

		# Content Area Container
		self.contentArea = ui.Window()
		self.contentArea.SetParent(self.board)
		self.contentArea.SetPosition(12, 96)
		self.contentArea.SetSize(416, 360)
		self.contentArea.Show()

		# Bottom Action Bar
		self.bottomBar = ui.Bar()
		self.bottomBar.SetParent(self.board)
		self.bottomBar.SetPosition(12, 462)
		self.bottomBar.SetSize(416, 48)
		self.bottomBar.SetColor(uimodern.PanelColor("panel", 0x88141C2B))
		self.bottomBar.Show()

		# Action 1: Test Environment Setup
		self.btnTestEnv = ui.Button()
		self.btnTestEnv.SetParent(self.bottomBar)
		self.btnTestEnv.SetPosition(8, 10)
		self.btnTestEnv.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_01.sub"))
		self.btnTestEnv.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_02.sub"))
		self.btnTestEnv.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_03.sub"))
		uimodern.SetSystemDisabledVisual(self.btnTestEnv, "d:/ymir work/ui/public/middle_button_03.sub")
		self.btnTestEnv.SetText("🧪 Test Becerileri")
		self.btnTestEnv.SetToolTipText("Tüm sınıf becerilerini P seviyesine ayarlar ve test metini çağırır")
		self.btnTestEnv.SetEvent(ui.__mem_func__(self.SetupTestEnvironment))
		self.btnTestEnv.Show()

		# Action 2: Give Test Items
		self.btnGiveItems = ui.Button()
		self.btnGiveItems.SetParent(self.bottomBar)
		self.btnGiveItems.SetPosition(110, 10)
		self.btnGiveItems.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_01.sub"))
		self.btnGiveItems.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_02.sub"))
		self.btnGiveItems.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_03.sub"))
		uimodern.SetSystemDisabledVisual(self.btnGiveItems, "d:/ymir work/ui/public/middle_button_03.sub")
		self.btnGiveItems.SetText("🎒 Test Eşyaları")
		self.btnGiveItems.SetToolTipText("Envantere test silahı, zırhı ve efsun nesneleri verir")
		self.btnGiveItems.SetEvent(ui.__mem_func__(self.GiveTestItems))
		self.btnGiveItems.Show()

		# Action 3: Equip All Emblems
		self.btnEquipAll = ui.Button()
		self.btnEquipAll.SetParent(self.bottomBar)
		self.btnEquipAll.SetPosition(212, 10)
		self.btnEquipAll.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_01.sub"))
		self.btnEquipAll.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_02.sub"))
		self.btnEquipAll.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_03.sub"))
		uimodern.SetSystemDisabledVisual(self.btnEquipAll, "d:/ymir work/ui/public/large_button_03.sub")
		self.btnEquipAll.SetText("⚡ Tümünü Kuşan")
		self.btnEquipAll.SetToolTipText("Tüm aktif yuvalara Mistik/Efsanevi amblemleri kuşanır")
		self.btnEquipAll.SetEvent(ui.__mem_func__(self.EquipAll))
		self.btnEquipAll.Show()

		self.RenderContent()

	def SelectTab(self, idx):
		self.curTab = idx
		if idx == 0:
			self.filterBar.Show()
		else:
			self.filterBar.Hide()
		self.RenderContent()

	def SelectClassFilter(self, fIdx):
		self.classFilter = fIdx
		self.RenderContent()

	def ToggleEquipSlot(self, slotIdx):
		if self.curTab in self.equippedSlots:
			self.equippedSlots[self.curTab][slotIdx] = not self.equippedSlots[self.curTab][slotIdx]
			self.RenderContent()

	def EquipAll(self):
		for tabIdx in self.equippedSlots:
			for s in range(len(self.equippedSlots[tabIdx])):
				self.equippedSlots[tabIdx][s] = True
		self.RenderContent()
		chat.AppendChat(chat.CHAT_TYPE_NOTICE, "<M2DEV Amblem> Tüm 96 amblem ve göksel rünler tam güçle kuşandı!")

	def SetupTestEnvironment(self):
		snd.PlaySound("sound/ui/click.wav")
		# Give GM skills and spawn test dummy / metin
		net.SendChatPacket("/setsk 1 59")  # Üç Yönlü P
		net.SendChatPacket("/setsk 2 59")  # Kılıç Çevirme P (Cyclone)
		net.SendChatPacket("/setsk 3 59")  # Öfke P (Frenzy)
		net.SendChatPacket("/setsk 4 59")  # Hava Kılıcı P
		net.SendChatPacket("/setsk 5 59")  # Hamle P
		net.SendChatPacket("/setsk 16 59") # Ruh Vuruşu P
		net.SendChatPacket("/setsk 17 59") # Güçlü Vuruş P
		net.SendChatPacket("/setsk 18 59") # Şiddetli Vuruş P (Earthshaker)
		net.SendChatPacket("/setsk 31 59") # Suikast P
		net.SendChatPacket("/setsk 32 59") # Hızlı Saldırı P (Flicker)
		net.SendChatPacket("/setsk 33 59") # Bıçak Çevirme P (Flicker Chain)
		net.SendChatPacket("/setsk 61 59") # Parmak Darbesi P (Void Blade)
		net.SendChatPacket("/setsk 76 59") # Karanlık Vuruş P
		net.SendChatPacket("/setsk 77 59") # Ateş Vuruş P (Abyssal Nova)
		net.SendChatPacket("/setsk 93 59") # Ejderha Kükremesi P (Solar Flare)
		net.SendChatPacket("/setsk 106 59") # Şimşek Atma P (Chain Lightning)
		net.SendChatPacket("/horse_level 30")
		net.SendChatPacket("/m 8027 1")   # Spawn Jeon-Un Metin
		chat.AppendChat(chat.CHAT_TYPE_NOTICE, "<M2DEV Test> Tüm 8 sınıf yetenekleri P59 yapıldı ve 105 Lv Metin çağrıldı!")

	def GiveTestItems(self):
		snd.PlaySound("sound/ui/money.wav")
		net.SendChatPacket("/item 3159 1")   # Güneş Kılıcı+9
		net.SendChatPacket("/item 189 1")    # Zehir Kılıcı+9
		net.SendChatPacket("/item 11299 1")  # Siyah Çelik Zırh+9
		net.SendChatPacket("/item 71084 200")# Efsun Nesnesi
		net.SendChatPacket("/item 71085 200")# Arttırma Kağıdı
		net.SendChatPacket("/item 72726 1")  # Otomatik Pot (Büyük)
		net.SendChatPacket("/item 72730 1")  # Otomatik Mavi Pot
		chat.AppendChat(chat.CHAT_TYPE_NOTICE, "<M2DEV Envanter> Test ekipmanları, potlar ve efsun nesneleri envanterinize verildi!")

	def RenderContent(self):
		self.contentArea.Hide()
		self.contentArea = ui.Window()
		self.contentArea.SetParent(self.board)
		self.contentArea.SetPosition(12, 96)
		self.contentArea.SetSize(416, 360)
		self.contentArea.Show()

		if self.curTab == 0:
			self.RenderClassEmblems()
		elif self.curTab == 1:
			self.RenderCelestialRunes()
		elif self.curTab == 2:
			self.RenderAuraEmblems()
		elif self.curTab == 3:
			self.RenderSpiritEmblems()

	def RenderClassEmblems(self):
		classData = [
			# (Sınıf, İsim, Alt Başlık, Renk, Seviye, Etki)
			(1, "Dread Reaper (Kasırga Sanatı)", "Savaşçı (Bedensel)", COLOR_GOLD, "Mistik 10", "%59 Şansla 360° Üç Yönlü Kesme & Kasırga Vakumu"),
			(1, "Repeating Eruption (Yere Vurma)", "Savaşçı (Zihinsel)", COLOR_ORANGE, "Mistik 10", "Yere Vurma alanında 10 ardışık deprem patlaması"),
			(2, "Art of Unique Combo (Flicker)", "Ninja (Bıçakçı)", COLOR_PURPLE, "Mistik 10", "24m Menzilli Anlık Flicker Strike & 5x Momentum (+%65)"),
			(2, "Tactical Implosion (Gölge Ağı)", "Ninja (Okçu)", COLOR_CYAN, "Mistik 10", "Ok vuruşlarında 8 hedefe seken Yıldırım Ağı"),
			(3, "Void Blade (Kara Lanet)", "Sura (Büyülü Silah)", COLOR_CYAN, "Mistik 10", "Parmak Darbesi büyülü yankı ile SP emen kara bıçak fırlatır"),
			(3, "Black Flame Aura & Nova", "Sura (Kara Büyü)", COLOR_RED, "Mistik 10", "130m çapında alev halkası & Ateş Hayaleti öldürünce 14x Nova"),
			(4, "Falling Stars (Ejderha Fırtınası)", "Şaman (Ejderha)", COLOR_GOLD_LIGHT, "Mistik 10", "Ejderha Kükremesi gökten 15 alev meteoru yağdırır"),
			(4, "Spirit of Thunder (Yıldırım Ağı)", "Şaman (İyileştirme)", COLOR_GREEN, "Mistik 10", "Yıldırım Atma hedefler arasında 8 kez seker & felç eder"),
		]

		filtered = []
		for entry in classData:
			if self.classFilter == 0 or entry[0] == self.classFilter:
				filtered.append(entry)

		for i, entry in enumerate(filtered[:6]):
			clsId, name, sub, col, rank, effect = entry
			isEquipped = self.equippedSlots[0][i] if i < len(self.equippedSlots[0]) else True

			card = ui.Bar()
			card.SetParent(self.contentArea)
			card.SetPosition(0, i * 58)
			card.SetSize(416, 52)
			card.SetColor(COLOR_CARD_BG)
			card.Show()

			# Glow indicator
			glow = ui.Bar()
			glow.SetParent(card)
			glow.SetPosition(0, 0)
			glow.SetSize(4, 52)
			glow.SetColor(col if isEquipped else 0xFF475569)
			glow.Show()

			# Name and Class
			lbl = ui.TextLine()
			lbl.SetParent(card)
			lbl.SetPosition(12, 6)
			lbl.SetPackedFontColor(col if isEquipped else 0xFF94A3B8)
			uimodern.SetBoundedLabel(lbl, name, 306)
			lbl.Show()

			subLbl = ui.TextLine()
			subLbl.SetParent(card)
			subLbl.SetPosition(12, 22)
			subLbl.SetPackedFontColor(0xFF64748B)
			subLbl.SetText("%s • %s" % (sub, rank))
			subLbl.Show()

			effLbl = ui.TextLine()
			effLbl.SetParent(card)
			effLbl.SetPosition(12, 36)
			effLbl.SetPackedFontColor(COLOR_GREEN if isEquipped else 0xFF64748B)
			uimodern.SetBoundedLabel(effLbl, effect, 306)
			effLbl.Show()

			# Equip toggle button
			eqBtn = ui.Button()
			eqBtn.SetParent(card)
			eqBtn.SetPosition(336, 14)
			eqBtn.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
			eqBtn.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
			eqBtn.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
			uimodern.SetSystemDisabledVisual(eqBtn, "d:/ymir work/ui/public/small_button_03.sub")
			eqBtn.SetText("Kuşanılı" if isEquipped else "Kuşan")
			if uimodern.ENABLED:
				eqBtn.SetToolTipText(name + "\n" + effect)
			eqBtn.SetEvent(lambda sIdx=i: self.ToggleEquipSlot(sIdx))
			eqBtn.Show()

	def RenderCelestialRunes(self):
		runes = [
			("1. Skill Cap Overdrive Rünü", "+10 Beceri Tavan Seviyesi", "Tüm aktif yeteneklerin maksimum seviyesini P59 üzerine taşır", COLOR_GOLD),
			("2. Multi-Strike Echo Rünü", "Becerilere +1 Ekstra Vuruş", "Kılıç Çevirme, Suikast ve Parmak Darbesi iki kat hasar verir", COLOR_PURPLE),
			("3. Cooldown Storing Rünü", "+2 Depolanan Şarj Sayısı", "Bekleme süresi yerine 2 adet hazır şarj biriktirir", COLOR_CYAN),
			("4. Blood Price (Kan Bedeli)", "SP Yerine HP Tüketimi (+%15)", "Beceri kullanımında mana yerine can harcar, ekstra hasar sağlar", COLOR_RED),
		]

		for i, (name, title, desc, col) in enumerate(runes):
			isEquipped = self.equippedSlots[1][i]

			card = ui.Bar()
			card.SetParent(self.contentArea)
			card.SetPosition(0, i * 78)
			card.SetSize(416, 70)
			card.SetColor(COLOR_CARD_BG)
			card.Show()

			# Rune Socket Icon Box
			sBox = ui.Bar()
			sBox.SetParent(card)
			sBox.SetPosition(8, 8)
			sBox.SetSize(36, 36)
			sBox.SetColor(0xFF1E283D)
			sBox.Show()

			sNum = ui.TextLine()
			sNum.SetParent(sBox)
			sNum.SetPosition(12, 10)
			sNum.SetPackedFontColor(col)
			sNum.SetText("R%d" % (i + 1))
			sNum.Show()

			rName = ui.TextLine()
			rName.SetParent(card)
			rName.SetPosition(52, 6)
			rName.SetPackedFontColor(col)
			uimodern.SetBoundedLabel(rName, name, 270)
			rName.Show()

			rTitle = ui.TextLine()
			rTitle.SetParent(card)
			rTitle.SetPosition(52, 22)
			rTitle.SetPackedFontColor(COLOR_GOLD_LIGHT)
			uimodern.SetBoundedLabel(rTitle, title, 270)
			rTitle.Show()

			rDesc = ui.TextLine()
			rDesc.SetParent(card)
			rDesc.SetPosition(52, 38)
			rDesc.SetPackedFontColor(0xFF94A3B8)
			uimodern.SetBoundedLabel(rDesc, desc, 270)
			rDesc.Show()

			# Status text
			statusLbl = ui.TextLine()
			statusLbl.SetParent(card)
			statusLbl.SetPosition(52, 52)
			statusLbl.SetPackedFontColor(COLOR_GREEN if isEquipped else COLOR_RED)
			statusLbl.SetText("Soket Durumu: AKTİF (Kuşanıldı)" if isEquipped else "Soket Durumu: BOŞ (Çıkarıldı)")
			statusLbl.Show()

			# Toggle button
			btn = ui.Button()
			btn.SetParent(card)
			btn.SetPosition(336, 22)
			btn.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
			btn.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
			btn.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
			uimodern.SetSystemDisabledVisual(btn, "d:/ymir work/ui/public/small_button_03.sub")
			btn.SetText("Çıkar" if isEquipped else "Soketle")
			if uimodern.ENABLED:
				btn.SetToolTipText(name + "\n" + title + "\n" + desc)
			btn.SetEvent(lambda sIdx=i: self.ToggleEquipSlot(sIdx))
			btn.Show()

	def RenderAuraEmblems(self):
		auras = [
			("Mana Illusion (Mind Over Matter)", "+%14 SP Hasar Soğurma", "Alınan hasarın %14'ü can yerine SP barından düşülür", COLOR_CYAN),
			("Executioner (İnfaz Aurası)", "+%23 Canavar İnfazı", "Canı %28'in altına inen tüm yaratıklara doğrudan infaz hasarı", COLOR_ORANGE),
			("Seal of Decay (Çürüme Mührü)", "Vuruşta Zehir & Kanama Patlaması", "Her 3 normal vuruşta etraftaki canavarları eriten veba saçar", COLOR_PURPLE),
		]

		for i, (name, title, desc, col) in enumerate(auras):
			isEquipped = self.equippedSlots[2][i]

			card = ui.Bar()
			card.SetParent(self.contentArea)
			card.SetPosition(0, i * 90)
			card.SetSize(416, 80)
			card.SetColor(COLOR_CARD_BG)
			card.Show()

			glow = ui.Bar()
			glow.SetParent(card)
			glow.SetPosition(0, 0)
			glow.SetSize(4, 80)
			glow.SetColor(col if isEquipped else 0xFF475569)
			glow.Show()

			lbl1 = ui.TextLine()
			lbl1.SetParent(card)
			lbl1.SetPosition(14, 8)
			lbl1.SetPackedFontColor(col)
			uimodern.SetBoundedLabel(lbl1, name, 306)
			lbl1.Show()

			lbl2 = ui.TextLine()
			lbl2.SetParent(card)
			lbl2.SetPosition(14, 26)
			lbl2.SetPackedFontColor(COLOR_GOLD_LIGHT)
			uimodern.SetBoundedLabel(lbl2, title, 306)
			lbl2.Show()

			lbl3 = ui.TextLine()
			lbl3.SetParent(card)
			lbl3.SetPosition(14, 44)
			lbl3.SetPackedFontColor(0xFF94A3B8)
			uimodern.SetBoundedLabel(lbl3, desc, 306)
			lbl3.Show()

			btn = ui.Button()
			btn.SetParent(card)
			btn.SetPosition(336, 26)
			btn.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
			btn.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
			btn.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
			uimodern.SetSystemDisabledVisual(btn, "d:/ymir work/ui/public/small_button_03.sub")
			btn.SetText("Aktif" if isEquipped else "Aç")
			if uimodern.ENABLED:
				btn.SetToolTipText(name + "\n" + title + "\n" + desc)
			btn.SetEvent(lambda sIdx=i: self.ToggleEquipSlot(sIdx))
			btn.Show()

	def RenderSpiritEmblems(self):
		spirits = [
			("Spirit of Force (Kuvvet Ruhu)", "+%20 Kritik Hasar Çarpanı", "Kritik vuruşların nihai hasarını %150'den %170'e yükseltir", COLOR_RED),
			("Spirit of Power (Güç Ruhu)", "+300 Saf Saldırı Değeri", "Silah ve karakterin temel saldırı değerine +300 ekler", COLOR_GOLD),
			("Spirit of Wisdom (Bilgelik Ruhu)", "+%20 Beceri & Büyü Hasarı", "Tüm sınıf becerilerinin baz hasarını %20 artırır", COLOR_CYAN),
		]

		for i, (name, title, desc, col) in enumerate(spirits):
			isEquipped = self.equippedSlots[3][i]

			card = ui.Bar()
			card.SetParent(self.contentArea)
			card.SetPosition(0, i * 90)
			card.SetSize(416, 80)
			card.SetColor(COLOR_CARD_BG)
			card.Show()

			glow = ui.Bar()
			glow.SetParent(card)
			glow.SetPosition(0, 0)
			glow.SetSize(4, 80)
			glow.SetColor(col if isEquipped else 0xFF475569)
			glow.Show()

			lbl1 = ui.TextLine()
			lbl1.SetParent(card)
			lbl1.SetPosition(14, 8)
			lbl1.SetPackedFontColor(col)
			uimodern.SetBoundedLabel(lbl1, name, 306)
			lbl1.Show()

			lbl2 = ui.TextLine()
			lbl2.SetParent(card)
			lbl2.SetPosition(14, 26)
			lbl2.SetPackedFontColor(COLOR_GOLD_LIGHT)
			uimodern.SetBoundedLabel(lbl2, title, 306)
			lbl2.Show()

			lbl3 = ui.TextLine()
			lbl3.SetParent(card)
			lbl3.SetPosition(14, 44)
			lbl3.SetPackedFontColor(0xFF94A3B8)
			uimodern.SetBoundedLabel(lbl3, desc, 306)
			lbl3.Show()

			btn = ui.Button()
			btn.SetParent(card)
			btn.SetPosition(336, 26)
			btn.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
			btn.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
			btn.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
			uimodern.SetSystemDisabledVisual(btn, "d:/ymir work/ui/public/small_button_03.sub")
			btn.SetText("Aktif" if isEquipped else "Aç")
			if uimodern.ENABLED:
				btn.SetToolTipText(name + "\n" + title + "\n" + desc)
			btn.SetEvent(lambda sIdx=i: self.ToggleEquipSlot(sIdx))
			btn.Show()

	def Open(self):
		self.Show()

	def Close(self):
		self.Hide()

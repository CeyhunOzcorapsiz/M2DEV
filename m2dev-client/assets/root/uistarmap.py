# -*- coding: utf-8 -*-
import ui
import uimodern as uimodern
import net
import app
import chat
import localeInfo
import uiToolTip
import uiCommon
import starmapdata

COLOR_GOLD = 0xFFFFD700
COLOR_TITLE = 0xFFFFE8A3
COLOR_SUBTITLE = 0xFF8AE0FF
COLOR_WHITE = 0xFFFFFFFF
COLOR_GREEN = 0xFF55FF55
COLOR_RED = 0xFFFF5555
COLOR_GRAY = 0xFF888888
COLOR_KEYSTONE = 0xFFFF9900

class StarMapWindow(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.isLoaded = False
		self.tooltip = None
		self.confirmDialog = None

		self.curConstellation = 0
		self.masteryLevel = 0
		self.masteryExp = 0
		self.masteryNextExp = 0
		self.starPoints = 0
		self.respecCount = 0
		self.activeNodes = [0] * 20
		self.buildSlots = [[0] * 20 for _ in range(3)]

		self.nodeButtons = {}
		self.tabButtons = []
		self.buildSlotButtons = []

		self.InitWindow()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def InitWindow(self):
		self.SetSize(760, 560)
		self.SetCenterPosition()
		self.AddFlag("movable")
		self.AddFlag("float")

		# Background Board
		self.board = uimodern.SystemBoardClass()()
		self.board.SetParent(self)
		self.board.SetSize(760, 560)
		self.board.SetPosition(0, 0)
		self.board.SetTitleName("YILDIZ HARİTASI (STAR MAP) - USTALIK SİSTEMİ")
		self.board.SetCloseEvent(ui.__mem_func__(self.Close))
		self.board.Show()

		# Constellation Tabs
		tabNames = ["Kılıç (Saldırı)", "Kalkan (Savunma)", "Avcı (PVE/Boss)", "Talih (Ekonomi)"]
		tabWidth = 175
		for idx, name in enumerate(tabNames):
			btn = ui.Button()
			btn.SetParent(self.board)
			btn.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_01.sub"))
			btn.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_02.sub"))
			btn.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_03.sub"))
			uimodern.SetSystemDisabledVisual(btn, "d:/ymir work/ui/public/large_button_03.sub")
			btn.SetPosition(20 + idx * 180, 36)
			btn.SetText(name)
			btn.SetEvent(lambda i=idx: self.SelectConstellation(i))
			btn.Show()
			self.tabButtons.append(btn)

		# Constellation Info Box
		self.infoBox = ui.Bar()
		self.infoBox.SetParent(self.board)
		self.infoBox.SetPosition(20, 68)
		self.infoBox.SetSize(720, 36)
		self.infoBox.SetColor(0x77000000)
		self.infoBox.Show()

		self.txtConstTitle = ui.TextLine()
		self.txtConstTitle.SetParent(self.infoBox)
		self.txtConstTitle.SetPosition(10, 4)
		self.txtConstTitle.SetFontColor(1.0, 0.85, 0.3)
		self.txtConstTitle.SetText("Takımyıldızı")
		self.txtConstTitle.Show()

		self.txtConstDesc = ui.TextLine()
		self.txtConstDesc.SetParent(self.infoBox)
		self.txtConstDesc.SetPosition(10, 18)
		self.txtConstDesc.SetFontColor(0.8, 0.8, 0.8)
		self.txtConstDesc.SetText("")
		self.txtConstDesc.Show()

		# Main Tree Canvas Area
		self.canvas = ui.Bar()
		self.canvas.SetParent(self.board)
		self.canvas.SetPosition(20, 110)
		self.canvas.SetSize(720, 370)
		self.canvas.SetColor(0x990A0E17)
		self.canvas.Show()

		# Bottom Mastery Bar & Actions Panel
		self.bottomPanel = ui.Bar()
		self.bottomPanel.SetParent(self.board)
		self.bottomPanel.SetPosition(20, 486)
		self.bottomPanel.SetSize(720, 60)
		self.bottomPanel.SetColor(0x77000000)
		self.bottomPanel.Show()

		# Mastery Level & Exp Text
		self.txtMastery = ui.TextLine()
		self.txtMastery.SetParent(self.bottomPanel)
		self.txtMastery.SetPosition(12, 8)
		self.txtMastery.SetFontColor(0.4, 0.9, 1.0)
		self.txtMastery.SetText("Ustalık Seviyesi: 0 / 150")
		self.txtMastery.Show()

		self.txtExp = ui.TextLine()
		self.txtExp.SetParent(self.bottomPanel)
		self.txtExp.SetPosition(12, 24)
		self.txtExp.SetFontColor(0.8, 0.8, 0.8)
		self.txtExp.SetText("Ustalık Deneyimi: 0 / 0")
		self.txtExp.Show()

		# Available Points
		self.txtPoints = ui.TextLine()
		self.txtPoints.SetParent(self.bottomPanel)
		self.txtPoints.SetPosition(12, 40)
		self.txtPoints.SetFontColor(1.0, 0.85, 0.0)
		self.txtPoints.SetText("Yıldız Puanı: 0")
		self.txtPoints.Show()

		# Build Slot Buttons (Save & Load)
		startSlotX = 260
		for slot in range(3):
			lbl = ui.TextLine()
			lbl.SetParent(self.bottomPanel)
			lbl.SetPosition(startSlotX + slot * 115, 8)
			lbl.SetFontColor(0.9, 0.9, 0.9)
			lbl.SetText("Dizilim %d" % (slot + 1))
			lbl.Show()

			btnSave = ui.Button()
			btnSave.SetParent(self.bottomPanel)
			btnSave.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
			btnSave.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
			btnSave.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
			uimodern.SetSystemDisabledVisual(btnSave, "d:/ymir work/ui/public/small_button_03.sub")
			btnSave.SetPosition(startSlotX + slot * 115, 26)
			btnSave.SetText("Kaydet")
			btnSave.SetEvent(lambda s=slot: self.SaveBuild(s))
			btnSave.Show()

			btnLoad = ui.Button()
			btnLoad.SetParent(self.bottomPanel)
			btnLoad.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
			btnLoad.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
			btnLoad.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
			uimodern.SetSystemDisabledVisual(btnLoad, "d:/ymir work/ui/public/small_button_03.sub")
			btnLoad.SetPosition(startSlotX + slot * 115 + 50, 26)
			btnLoad.SetText("Yükle")
			btnLoad.SetEvent(lambda s=slot: self.LoadBuild(s))
			btnLoad.Show()

			self.buildSlotButtons.append((lbl, btnSave, btnLoad))

		# Respec Button
		self.btnRespec = ui.Button()
		self.btnRespec.SetParent(self.bottomPanel)
		self.btnRespec.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_01.sub"))
		self.btnRespec.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_02.sub"))
		self.btnRespec.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_03.sub"))
		uimodern.SetSystemDisabledVisual(self.btnRespec, "d:/ymir work/ui/public/large_button_03.sub")
		self.btnRespec.SetPosition(610, 14)
		self.btnRespec.SetText("Sıfırla")
		self.btnRespec.SetEvent(ui.__mem_func__(self.OnRespecClicked))
		self.btnRespec.Show()

		self.txtRespecCost = ui.TextLine()
		self.txtRespecCost.SetParent(self.bottomPanel)
		self.txtRespecCost.SetPosition(612, 38)
		self.txtRespecCost.SetFontColor(0.8, 0.8, 0.4)
		self.txtRespecCost.SetText("Kalan: 3 Ücretsiz")
		self.txtRespecCost.Show()

		# ToolTip
		self.tooltip = uiToolTip.ToolTip()
		self.tooltip.Hide()

		# Build node buttons
		self.CreateNodeButtons()
		self.SelectConstellation(0)
		self.isLoaded = True

	def CreateNodeButtons(self):
		for node_id, data in starmapdata.NODES.items():
			btn = ui.Button()
			btn.SetParent(self.canvas)

			# Visual style based on tier
			tier = data["tier"]
			if tier == 3: # Keystone
				btn.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_01.sub"))
				btn.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_02.sub"))
				btn.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/large_button_03.sub"))
				uimodern.SetSystemDisabledVisual(btn, "d:/ymir work/ui/public/large_button_03.sub")
			elif tier == 2: # Major
				btn.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_01.sub"))
				btn.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_02.sub"))
				btn.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/middle_button_03.sub"))
				uimodern.SetSystemDisabledVisual(btn, "d:/ymir work/ui/public/middle_button_03.sub")
			else: # Minor
				btn.SetUpVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_01.sub"))
				btn.SetOverVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_02.sub"))
				btn.SetDownVisual(uimodern.SystemImage("d:/ymir work/ui/public/small_button_03.sub"))
				uimodern.SetSystemDisabledVisual(btn, "d:/ymir work/ui/public/small_button_03.sub")

			btn.SetPosition(data["x"], data["y"])
			btn.SetText(str(data["id"]))
			btn.SetEvent(lambda nid=node_id: self.OnNodeClick(nid))
			btn.SetToolTipWindow(self.tooltip)
			btn.Hide()

			self.nodeButtons[node_id] = btn

	def SelectConstellation(self, index):
		self.curConstellation = index

		constData = starmapdata.CONSTELLATIONS[index]
		self.txtConstTitle.SetText(constData["title"])
		self.txtConstDesc.SetText(constData["desc"])

		# Show only nodes for this constellation
		for node_id, btn in self.nodeButtons.items():
			data = starmapdata.NODES[node_id]
			if data["constellation"] == index:
				btn.Show()
			else:
				btn.Hide()

		self.RefreshNodeVisuals()

	def IsNodeUnlocked(self, node_id):
		if node_id < 1 or node_id > 160:
			return False
		idx = node_id - 1
		byte_idx = idx // 8
		bit_idx = idx % 8
		if byte_idx < len(self.activeNodes):
			return bool(self.activeNodes[byte_idx] & (1 << bit_idx))
		return False

	def CanUnlockNode(self, node_id):
		if self.IsNodeUnlocked(node_id):
			return False

		data = starmapdata.NODES.get(node_id)
		if not data:
			return False

		if self.starPoints < data["cost"]:
			return False

		parent_id = data["parent_id"]
		if parent_id > 0 and not self.IsNodeUnlocked(parent_id):
			return False

		# Keystone exclusion check
		if data["tier"] == 3:
			if node_id == 39 and self.IsNodeUnlocked(40): return False
			if node_id == 40 and self.IsNodeUnlocked(39): return False
			if node_id == 79 and self.IsNodeUnlocked(80): return False
			if node_id == 80 and self.IsNodeUnlocked(79): return False
			if node_id == 119 and self.IsNodeUnlocked(120): return False
			if node_id == 120 and self.IsNodeUnlocked(119): return False
			if node_id == 159 and self.IsNodeUnlocked(160): return False
			if node_id == 160 and self.IsNodeUnlocked(159): return False

		return True

	def RefreshNodeVisuals(self):
		for node_id, btn in self.nodeButtons.items():
			data = starmapdata.NODES[node_id]
			if data["constellation"] != self.curConstellation:
				continue

			unlocked = self.IsNodeUnlocked(node_id)
			canUnlock = self.CanUnlockNode(node_id)

			tier = data["tier"]
			prefix = "[K] " if tier == 3 else ("[B] " if tier == 2 else "")
			btnText = prefix + str(node_id)
			btn.SetText(btnText)

			if unlocked:
				btn.SetTextColor(COLOR_GOLD)
			elif canUnlock:
				btn.SetTextColor(COLOR_GREEN)
			else:
				btn.SetTextColor(COLOR_GRAY)

	def OnNodeClick(self, node_id):
		if self.IsNodeUnlocked(node_id):
			chat.AppendChat(chat.CHAT_TYPE_INFO, "[Yıldız Haritası] Bu düğüm zaten açık.")
			return

		if not self.CanUnlockNode(node_id):
			data = starmapdata.NODES.get(node_id, {})
			cost = data.get("cost", 1)
			if self.starPoints < cost:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Yıldız Haritası] Yeterli Yıldız Puanınız yok (Gereken: %d, Mevcut: %d)." % (cost, self.starPoints))
			else:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Yıldız Haritası] Bu düğümü açmak için önceki düğümü açmalısınız.")
			return

		net.SendStarMapUnlock(node_id)

	def OnRespecClicked(self):
		if self.respecCount < 3:
			msg = "Yıldız Haritasını sıfırlamak istiyor musunuz?\n(Kalan Ücretsiz Hak: %d)" % (3 - self.respecCount)
		else:
			msg = "Yıldız Haritasını sıfırlamak istiyor musunuz?\n(Maliyet: 50.000.000 Yang)"

		dialog = uiCommon.QuestionDialog()
		dialog.SetText(msg)
		dialog.SetAcceptEvent(ui.__mem_func__(self.DoRespec))
		dialog.SetCancelEvent(ui.__mem_func__(self.CloseConfirmDialog))
		dialog.Open()
		self.confirmDialog = dialog

	def DoRespec(self):
		self.CloseConfirmDialog()
		net.SendStarMapRespec()

	def CloseConfirmDialog(self):
		if self.confirmDialog:
			self.confirmDialog.Close()
			self.confirmDialog = None

	def SaveBuild(self, slot):
		dialog = uiCommon.QuestionDialog()
		dialog.SetText("Mevcut düğüm dizilimini Slot %d'e kaydetmek istiyor musunuz?" % (slot + 1))
		dialog.SetAcceptEvent(lambda s=slot: self.DoSaveBuild(s))
		dialog.SetCancelEvent(ui.__mem_func__(self.CloseConfirmDialog))
		dialog.Open()
		self.confirmDialog = dialog

	def DoSaveBuild(self, slot):
		self.CloseConfirmDialog()
		net.SendStarMapSaveBuild(slot)

	def LoadBuild(self, slot):
		dialog = uiCommon.QuestionDialog()
		dialog.SetText("Slot %d dizilimini yüklemek istiyor musunuz?" % (slot + 1))
		dialog.SetAcceptEvent(lambda s=slot: self.DoLoadBuild(s))
		dialog.SetCancelEvent(ui.__mem_func__(self.CloseConfirmDialog))
		dialog.Open()
		self.confirmDialog = dialog

	def DoLoadBuild(self, slot):
		self.CloseConfirmDialog()
		net.SendStarMapLoadBuild(slot)

	def UpdateData(self, mastery_level, mastery_exp, mastery_next_exp, star_points, respec_count, active_nodes, build_slots):
		self.masteryLevel = mastery_level
		self.masteryExp = mastery_exp
		self.masteryNextExp = mastery_next_exp
		self.starPoints = star_points
		self.respecCount = respec_count
		self.activeNodes = list(active_nodes)
		self.buildSlots = [list(slot) for slot in build_slots]

		self.txtMastery.SetText("Ustalık Seviyesi: %d / 150" % self.masteryLevel)
		self.txtExp.SetText("Ustalık Deneyimi: %s / %s" % (localeInfo.NumberToMoneyString(self.masteryExp), localeInfo.NumberToMoneyString(self.masteryNextExp)))
		self.txtPoints.SetText("Kullanılabilir Yıldız Puanı: %d" % self.starPoints)

		if self.respecCount < 3:
			self.txtRespecCost.SetText("Kalan: %d Ücretsiz" % (3 - self.respecCount))
			self.txtRespecCost.SetFontColor(0.4, 1.0, 0.4)
		else:
			self.txtRespecCost.SetText("Maliyet: 50M Yang")
			self.txtRespecCost.SetFontColor(1.0, 0.85, 0.3)

		self.RefreshNodeVisuals()

	def Show(self):
		ui.ScriptWindow.Show(self)
		self.RefreshNodeVisuals()

	def Close(self):
		self.CloseConfirmDialog()
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

# -*- coding: utf-8 -*-
"""D2.2 Grup Bulucu: group listings on this channel, kept by the server.

Applying only asks; the leader accepts, and the applicant then joins through the normal party
invite, so every party rule still applies. Nothing here is decided by the client.
"""

import app
import net
import ui
from uimodern import ModernBoardWithTitleBar, CreateButton, COLORS

ACTION_LIST, ACTION_CREATE, ACTION_REMOVE, ACTION_APPLY, ACTION_ACCEPT, ACTION_DECLINE = range(1, 7)
GOALS = ("Serbest av", "Maymun Zindanı", "Alev Zindanı", "Kar Zindanı", "Şeytan Katakombu", "Şeytan Kulesi", "Metin avı")
JOBS = ("Savaşçı", "Ninja", "Sura", "Şaman")
STATUS = ("", "İstek geçersiz.", "Biraz yavaş: tekrar dene.", "İlan veya başvuru artık yok.", "Parti dolu.",
	"Seviyen ilan için düşük.", "Sınıfın bu ilanda aranmıyor.", "Zaten bir ilanın var.", "Bunu yalnız parti lideri yapabilir.",
	"Zaten bir partidesin.", "Bu ilana zaten başvurdun.", "İlanın başvuru sınırı dolu.", "Kanalda ilan sınırı dolu.")
ROWS = 9
APPLICANT_ROWS = 6
REFRESH_SECONDS = 15.0
COLOR_TEXT = 0xffe8edf5
COLOR_HINT = 0xffb8c2d1
COLOR_MINE = 0xff7bd88f


def ClassText(mask):
	if not mask:
		return "Herkes"
	return ", ".join(name for bit, name in enumerate(JOBS) if mask & (1 << bit))


class LFGWindow(ModernBoardWithTitleBar):
	WIDTH = 640
	HEIGHT = 470

	def __init__(self, interface=None):
		ModernBoardWithTitleBar.__init__(self)
		self.interface = interface
		self.SetSize(self.WIDTH, self.HEIGHT)
		self.AddFlag("movable")
		self.AddFlag("float")
		self.SetTitleName("Grup Bulucu")
		self.SetCloseEvent(ui.__mem_func__(self.Close))
		self.sequence = 0
		self.entries = []
		self.applicants = []
		self.goal = 0
		self.classes = 0
		self.tab = 0
		self.lastRequest = -REFRESH_SECONDS
		self.__Build()
		self.SetCenterPosition()

	def __del__(self):
		ModernBoardWithTitleBar.__del__(self)

	def Destroy(self):
		self.Hide()

	# --- widgets -------------------------------------------------------------------------------
	def __Text(self, parent, x, y, text="", color=COLOR_TEXT):
		line = ui.TextLine()
		line.SetParent(parent)
		line.SetPosition(x, y)
		line.SetPackedFontColor(color)
		line.SetText(text)
		line.Show()
		return line

	def __Button(self, parent, x, y, w, text, event, *args):
		button = CreateButton()
		button.SetParent(parent)
		button.SetPosition(x, y)
		button.SetSize(w, 22)
		button.SetText(text)
		button.SetEvent(ui.__mem_func__(event), *args)
		button.Show()
		return button

	def __Build(self):
		self.status = self.__Text(self, 18, self.HEIGHT - 30, "", COLOR_HINT)
		self.__Button(self, 18, 34, 120, "İlanlar", self.__SetTab, 0)
		self.__Button(self, 144, 34, 120, "İlanım", self.__SetTab, 1)
		self.__Button(self, self.WIDTH - 118, 34, 100, "Yenile", self.Request, ACTION_LIST)

		self.listPage = ui.Window()
		self.listPage.SetParent(self)
		self.listPage.SetPosition(14, 64)
		self.listPage.SetSize(self.WIDTH - 28, 360)
		self.listPage.Show()
		self.__Text(self.listPage, 6, 0, "Hedef / Lider / Not", COLOR_HINT)
		self.__Text(self.listPage, 330, 0, "Sv.  Üye  Sınıf", COLOR_HINT)
		self.rows = []
		for index in range(ROWS):
			y = 22 + index * 36
			title = self.__Text(self.listPage, 6, y)
			note = self.__Text(self.listPage, 6, y + 16, "", COLOR_HINT)
			info = self.__Text(self.listPage, 330, y)
			button = self.__Button(self.listPage, self.WIDTH - 130, y + 4, 96, "Başvur", self.__Apply, index)
			self.rows.append((title, note, info, button))

		self.minePage = ui.Window()
		self.minePage.SetParent(self)
		self.minePage.SetPosition(14, 64)
		self.minePage.SetSize(self.WIDTH - 28, 360)
		self.minePage.Hide()
		self.goalButton = self.__Button(self.minePage, 6, 4, 200, "", self.__NextGoal)
		self.__Text(self.minePage, 220, 8, "En düşük seviye:", COLOR_HINT)
		levelBar = ui.SlotBar()
		levelBar.SetParent(self.minePage)
		levelBar.SetPosition(330, 4)
		levelBar.SetSize(50, 20)
		levelBar.Show()
		self.levelEdit = ui.EditLine()
		self.levelEdit.SetParent(levelBar)
		self.levelEdit.SetPosition(4, 3)
		self.levelEdit.SetSize(44, 16)
		self.levelEdit.SetMax(3)
		self.levelEdit.SetNumberMode()
		self.levelEdit.SetText("1")
		self.levelEdit.Show()
		self.levelBar = levelBar
		self.jobButtons = [self.__Button(self.minePage, 6 + i * 96, 34, 90, name, self.__ToggleJob, i) for i, name in enumerate(JOBS)]
		self.__Text(self.minePage, 6, 66, "Not:", COLOR_HINT)
		noteBar = ui.SlotBar()
		noteBar.SetParent(self.minePage)
		noteBar.SetPosition(40, 62)
		noteBar.SetSize(300, 20)
		noteBar.Show()
		self.noteEdit = ui.EditLine()
		self.noteEdit.SetParent(noteBar)
		self.noteEdit.SetPosition(4, 3)
		self.noteEdit.SetSize(292, 16)
		self.noteEdit.SetMax(30)
		self.noteEdit.Show()
		self.noteBar = noteBar
		self.__Button(self.minePage, 352, 60, 110, "İlanı yayınla", self.__Create)
		self.__Button(self.minePage, 470, 60, 110, "İlanı kaldır", self.Request, ACTION_REMOVE)
		self.mineInfo = self.__Text(self.minePage, 6, 96, "", COLOR_MINE)
		self.__Text(self.minePage, 6, 122, "Başvuranlar", COLOR_HINT)
		self.applicantRows = []
		for index in range(APPLICANT_ROWS):
			y = 144 + index * 30
			text = self.__Text(self.minePage, 6, y + 4)
			accept = self.__Button(self.minePage, 330, y, 100, "Davet et", self.__Answer, index, ACTION_ACCEPT)
			decline = self.__Button(self.minePage, 438, y, 100, "Reddet", self.__Answer, index, ACTION_DECLINE)
			self.applicantRows.append((text, accept, decline))
		self.__RefreshForm()

	# --- requests ------------------------------------------------------------------------------
	def Request(self, action, listing=0, applicant=0):
		if not app.ENABLE_LFG:
			self.status.SetText("Grup Bulucu bu sürümde kapalı.")
			return
		self.sequence = (self.sequence % 0x7fffffff) + 1
		self.lastRequest = app.GetTime()
		level = int(self.levelEdit.GetText() or "1")
		note = self.noteEdit.GetText()[:30]
		if not net.SendLfgRequest(self.sequence, action, listing, applicant, self.goal, self.classes,
				max(1, min(300, level)), note):
			self.status.SetText("Sunucuya ulaşılamadı.")

	def __Create(self):
		self.Request(ACTION_CREATE)

	def __Apply(self, index):
		if index < len(self.entries):
			self.Request(ACTION_APPLY, listing=self.entries[index][0])

	def __Answer(self, index, action):
		if index < len(self.applicants):
			self.Request(action, applicant=self.applicants[index][0])

	def OnServerResult(self, sequence, action, status, entries, applicants):
		if sequence != self.sequence:
			return
		self.entries = list(entries)
		self.applicants = list(applicants)
		if status:
			self.status.SetText(STATUS[status] if status < len(STATUS) else "İstek reddedildi.")
		elif action == ACTION_APPLY:
			self.status.SetText("Başvurun lidere iletildi; kabul ederse parti daveti gelecek.")
		elif action == ACTION_ACCEPT:
			self.status.SetText("Parti daveti gönderildi.")
		elif action == ACTION_CREATE:
			self.status.SetText("İlanın 30 dakika boyunca yayında.")
		elif action == ACTION_REMOVE:
			self.status.SetText("İlanın kaldırıldı.")
		else:
			self.status.SetText("%d ilan" % len(self.entries))
		self.__RefreshList()
		self.__RefreshMine()

	# --- views ---------------------------------------------------------------------------------
	def __SetTab(self, tab):
		self.tab = tab
		if tab == 0:
			self.listPage.Show()
			self.minePage.Hide()
		else:
			self.listPage.Hide()
			self.minePage.Show()

	def __NextGoal(self):
		self.goal = (self.goal + 1) % len(GOALS)
		self.__RefreshForm()

	def __ToggleJob(self, job):
		self.classes ^= 1 << job
		self.__RefreshForm()

	def __RefreshForm(self):
		self.goalButton.SetText("Hedef: " + GOALS[self.goal])
		for job, button in enumerate(self.jobButtons):
			button.SetText(("[x] " if self.classes & (1 << job) else "[ ] ") + JOBS[job])

	def __RefreshList(self):
		for index, (title, note, info, button) in enumerate(self.rows):
			if index >= len(self.entries):
				title.SetText("")
				note.SetText("")
				info.SetText("")
				button.Hide()
				continue
			entryId, leaderPid, leaderName, leaderLevel, minLevel, goal, classes, members, applied, mine, minutes, text = self.entries[index]
			goalName = GOALS[goal] if goal < len(GOALS) else "?"
			title.SetPackedFontColor(COLOR_MINE if mine else COLOR_TEXT)
			title.SetText("%s  -  %s (Sv. %d)" % (goalName, leaderName, leaderLevel))
			note.SetText(text if text else "%d dk kaldı" % minutes)
			info.SetText("%d+   %d/8   %s" % (minLevel, members, ClassText(classes)))
			if mine:
				button.Hide()
			elif applied:
				button.SetText("Başvuruldu")
				button.Disable()
				button.Show()
			else:
				button.SetText("Başvur")
				button.Enable()
				button.Show()
		if not self.entries:
			self.rows[0][0].SetText("Bu kanalda açık ilan yok. 'İlanım' sekmesinden ilan verebilirsin.")

	def __RefreshMine(self):
		mine = next((entry for entry in self.entries if entry[9]), None)
		if mine:
			self.mineInfo.SetText("Yayında: %s, %d dk kaldı, %d başvuru." % (GOALS[mine[5]] if mine[5] < len(GOALS) else "?", mine[10], len(self.applicants)))
		else:
			self.mineInfo.SetText("Şu an yayında bir ilanın yok.")
		for index, (text, accept, decline) in enumerate(self.applicantRows):
			if index < len(self.applicants):
				pid, name, level, job = self.applicants[index]
				text.SetText("%s  Sv. %d  %s" % (name, level, JOBS[job] if job < len(JOBS) else ""))
				accept.Show()
				decline.Show()
			else:
				text.SetText("")
				accept.Hide()
				decline.Hide()

	def OnUpdate(self):
		if self.IsShow() and app.GetTime() - self.lastRequest >= REFRESH_SECONDS:
			self.Request(ACTION_LIST)

	def Open(self):
		self.Show()
		self.SetTop()
		self.Request(ACTION_LIST)

	def Close(self):
		self.levelEdit.KillFocus()
		self.noteEdit.KillFocus()
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

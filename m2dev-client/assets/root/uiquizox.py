# -*- coding: utf-8 -*-
"""C4.2 Bilgi Yarışması HUD. The server runs the OX event; this only shows its state.

Answering is the classic OX rule: stand on the O side (east) when the statement is true and on
the X side (west) when it is false. The server judges by position when the time runs out.
"""

import app
import ui
from uimodern import ModernBoardWithTitleBar, COLORS

PHASE_IDLE, PHASE_JOIN, PHASE_QUESTION, PHASE_REVEAL, PHASE_RESULT, PHASE_CANCELLED = range(6)
ANSWER_UNKNOWN, ANSWER_O, ANSWER_X = range(3)
PHASE_TITLES = {
	PHASE_JOIN: "Katılım açık",
	PHASE_QUESTION: "Soru",
	PHASE_REVEAL: "Cevap",
	PHASE_RESULT: "Yarışma bitti",
	PHASE_CANCELLED: "Yarışma iptal",
}
LINE_WIDTH = 46
COLOR_TEXT = 0xffe8edf5
COLOR_HINT = 0xffb8c2d1
COLOR_O = 0xff7bd88f
COLOR_X = 0xffe57373


def WrapText(text, width=LINE_WIDTH, lines=3):
	words, rows, current = text.split(), [], ""
	for word in words:
		candidate = (current + " " + word).strip()
		if len(candidate) > width and current:
			rows.append(current)
			current = word
		else:
			current = candidate
	if current:
		rows.append(current)
	if len(rows) > lines:
		rows = rows[:lines]
		rows[-1] = rows[-1][:width - 3] + "..."
	return rows + [""] * (lines - len(rows))


class QuizOxWindow(ModernBoardWithTitleBar):
	WIDTH = 400
	HEIGHT = 168

	def __init__(self):
		ModernBoardWithTitleBar.__init__(self)
		self.SetSize(self.WIDTH, self.HEIGHT)
		self.AddFlag("movable")
		self.AddFlag("float")
		self.SetTitleName("Bilgi Yarışması")
		self.SetCloseEvent(ui.__mem_func__(self.Hide))
		self.phase = PHASE_IDLE
		self.deadline = 0.0
		self.statusLine = self.__Line(18, 38, COLORS.get("text", COLOR_TEXT))
		self.questionLines = [self.__Line(18, 62 + i * 18, COLOR_TEXT) for i in range(3)]
		self.hintLine = self.__Line(18, 122, COLOR_HINT)
		self.timerLine = self.__Line(18, 142, COLOR_HINT)
		self.SetPosition((wndWidth() - self.WIDTH) // 2, 70)

	def __del__(self):
		ModernBoardWithTitleBar.__del__(self)

	def __Line(self, x, y, color):
		line = ui.TextLine()
		line.SetParent(self)
		line.SetPosition(x, y)
		line.SetPackedFontColor(color)
		line.Show()
		return line

	def OnServerState(self, phase, round, maxRounds, answer, attenders, secondsLeft, question):
		self.phase = phase
		if phase == PHASE_IDLE:
			self.Hide()
			return
		self.deadline = app.GetTime() + secondsLeft
		title = PHASE_TITLES.get(phase, "")
		if phase in (PHASE_QUESTION, PHASE_REVEAL):
			title += " %d/%d" % (round, maxRounds)
		self.statusLine.SetText("%s   |   Yarışmacı: %d" % (title, attenders))
		for line, text in zip(self.questionLines, WrapText(question if phase != PHASE_JOIN else
				"Uriel ile katıl. Soru gelince doğruysa O (doğu), yanlışsa X (batı) tarafına geç.")):
			line.SetText(text)
		if phase == PHASE_QUESTION:
			self.hintLine.SetPackedFontColor(COLOR_HINT)
			self.hintLine.SetText("Doğru: O tarafı (doğu)   Yanlış: X tarafı (batı)")
		elif phase == PHASE_REVEAL:
			self.hintLine.SetPackedFontColor(COLOR_O if answer == ANSWER_O else COLOR_X)
			self.hintLine.SetText("Doğru cevap: " + ("O" if answer == ANSWER_O else "X"))
		elif phase == PHASE_RESULT:
			self.hintLine.SetPackedFontColor(COLOR_O)
			self.hintLine.SetText("Ödüller kazananlara verildi. Birazdan köye dönersin.")
		else:
			self.hintLine.SetText("")
		self.__UpdateTimer()
		self.Show()
		self.SetTop()

	def __UpdateTimer(self):
		left = max(0, int(self.deadline - app.GetTime() + 0.999))
		self.timerLine.SetText("Kalan süre: %d sn" % left if self.phase != PHASE_IDLE else "")

	def OnUpdate(self):
		self.__UpdateTimer()

	def Open(self):
		# Only the server opens the HUD; the menu entry explains where the event happens.
		if self.phase == PHASE_IDLE:
			self.statusLine.SetText("Şu an yarışma yok.")
			for line, text in zip(self.questionLines, WrapText(
					"Yarışma saatlerini Etkinlik Takviminde görebilirsin. Başlayınca köydeki Uriel ile katılırsın.")):
				line.SetText(text)
			self.hintLine.SetText("")
			self.timerLine.SetText("")
		self.Show()
		self.SetTop()

	def Close(self):
		self.Hide()

	def OnPressEscapeKey(self):
		self.Hide()
		return True


def wndWidth():
	import wndMgr
	return wndMgr.GetScreenWidth()

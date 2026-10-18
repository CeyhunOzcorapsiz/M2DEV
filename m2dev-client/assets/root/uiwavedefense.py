# -*- coding: utf-8 -*-
"""C3 Kristal Savunması: start window and HUD. The server runs the arena; this only shows it."""

import app
import net
import ui
from uimodern import ModernBoardWithTitleBar, CreateButton, COLORS

PHASE_IDLE, PHASE_PREPARE, PHASE_WAVE, PHASE_PAUSE, PHASE_VICTORY, PHASE_DEFEAT = range(6)
PHASE_TEXT = {PHASE_PREPARE: "Hazırlık", PHASE_WAVE: "Dalga", PHASE_PAUSE: "Mola",
	PHASE_VICTORY: "Zafer", PHASE_DEFEAT: "Mühür düştü"}
STATUS = ("", "İstek geçersiz.", "En az 15. seviye olmalısın.", "Grubu yalnız parti lideri başlatabilir.",
	"Bir zindanın içindeyken başlatılamaz.", "Bu kanalda arena yok; başka bir kanala geç.",
	"Yeni bir savunma için biraz bekle (10 dk).", "Arena açılamadı, tekrar dene.")
BAR_W = 300
COLOR_SEAL = 0xff4fc3f7
COLOR_LOW = 0xffe57373
COLOR_HINT = 0xffb8c2d1


class WaveDefenseWidget(ModernBoardWithTitleBar):
	WIDTH = 340
	HEIGHT = 170

	def __init__(self):
		ModernBoardWithTitleBar.__init__(self)
		self.SetSize(self.WIDTH, self.HEIGHT)
		self.AddFlag("movable")
		self.AddFlag("float")
		self.SetTitleName("Kristal Savunması")
		self.SetCloseEvent(ui.__mem_func__(self.Close))
		self.sequence = 0
		self.phase = PHASE_IDLE
		self.deadline = 0.0
		self.line = self.__Text(18, 38, "", COLORS.get("text", 0xffe8edf5))
		self.sealBack = self.__Bar(18, 62, BAR_W, 14, 0x66202838)
		self.sealBar = self.__Bar(18, 62, 0, 14, COLOR_SEAL)
		self.sealText = self.__Text(20, 61, "")
		self.detail = self.__Text(18, 86, "", COLOR_HINT)
		self.hint = self.__Text(18, 106, "", COLOR_HINT)
		self.startButton = CreateButton("primary")
		self.startButton.SetParent(self)
		self.startButton.SetPosition(self.WIDTH - 140, self.HEIGHT - 40)
		self.startButton.SetSize(122, 26)
		self.startButton.SetText("Savunmayı başlat")
		self.startButton.SetEvent(ui.__mem_func__(self.__Start))
		self.startButton.Show()
		self.SetPosition(20, 160)
		self.__ShowIntro()

	def __del__(self):
		ModernBoardWithTitleBar.__del__(self)

	def __Text(self, x, y, text, color=0xffe8edf5):
		line = ui.TextLine()
		line.SetParent(self)
		line.SetPosition(x, y)
		line.SetPackedFontColor(color)
		line.SetText(text)
		line.Show()
		return line

	def __Bar(self, x, y, w, h, color):
		bar = ui.Bar()
		bar.SetParent(self)
		bar.SetPosition(x, y)
		bar.SetSize(w, h)
		bar.SetColor(color)
		bar.Show()
		return bar

	def __ShowIntro(self):
		self.line.SetText("20 dalga boyunca eski mührü koru.")
		self.detail.SetText("Mührün yanında canlı kalan her canavar onu aşındırır.")
		self.hint.SetText("Günün ilk koşusu ödüllü: Yang ve Mühür Tozu.")
		self.sealBar.SetSize(BAR_W, 14)
		self.sealText.SetText("")

	def __Start(self):
		if not app.ENABLE_WAVE_DEFENSE:
			self.hint.SetText("Kristal Savunması bu sürümde kapalı.")
			return
		self.sequence = (self.sequence % 0x7fffffff) + 1
		if not net.SendWaveDefenseStart(self.sequence):
			self.hint.SetText("Sunucuya ulaşılamadı.")

	def OnServerState(self, sequence, status, phase, wave, maxWave, seal, alive, secondsLeft):
		if sequence and sequence != self.sequence:
			return
		if status:
			self.hint.SetText(STATUS[status] if status < len(STATUS) else "İstek reddedildi.")
			self.Show()
			return
		if phase == PHASE_IDLE:
			return
		self.phase = phase
		self.deadline = app.GetTime() + secondsLeft
		self.startButton.Hide()
		title = PHASE_TEXT.get(phase, "")
		if phase in (PHASE_WAVE, PHASE_PAUSE):
			title += " %d/%d" % (wave, maxWave)
		self.line.SetText(title)
		fraction = max(0.0, min(1.0, seal / 10000.0))
		self.sealBar.SetSize(int(BAR_W * fraction), 14)
		self.sealBar.SetColor(COLOR_SEAL if fraction > 0.3 else COLOR_LOW)
		self.sealText.SetText("Mühür %%%d" % int(fraction * 100 + 0.5))
		self.detail.SetText("Kalan canavar: %d" % alive)
		if phase in (PHASE_VICTORY, PHASE_DEFEAT):
			self.hint.SetText("Birazdan arenadan çıkarılacaksın.")
		self.__UpdateTimer()
		self.Show()

	def __UpdateTimer(self):
		if self.phase in (PHASE_PREPARE, PHASE_WAVE, PHASE_PAUSE):
			self.hint.SetText("Süre: %d sn" % max(0, int(self.deadline - app.GetTime() + 0.999)))

	def OnUpdate(self):
		self.__UpdateTimer()

	def Open(self):
		if self.phase in (PHASE_IDLE, PHASE_VICTORY, PHASE_DEFEAT):
			self.phase = PHASE_IDLE
			self.startButton.Show()
			self.__ShowIntro()
		self.Show()
		self.SetTop()

	def Close(self):
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

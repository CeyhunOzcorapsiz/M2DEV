# -*- coding: utf-8 -*-
"""
uiquizox.py — Metin2 Wiki ve Genel Kültür Bilgi Yarışması (OX) Arayüzü (C4.2)
15 saniyelik zamanlayıcı, büyük O/X seçim butonları, doğru seri sayacı ve skor takibi.
"""

import time
import ui
import app
import snd
import chat
import wndMgr
import localeInfo
import quizdata
from uimodern import ModernBoardWithTitleBar, CreateButton, COLORS

QUESTION_TIMEOUT = 15.0

class QuizOxWindow(ModernBoardWithTitleBar):
    WIDTH = 580
    HEIGHT = 400

    def __init__(self):
        ModernBoardWithTitleBar.__init__(self)
        self.SetSize(self.WIDTH, self.HEIGHT)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName("Bilgi Alıştırması (Sunucu OX Yarışması Değil)")

        self.curQuestion = None
        self.answered = False
        self.streak = 0
        self.score = 0
        self.questionCount = 0
        self.usedQuestionIds = set()
        self.questionStartTime = 0.0

        self.__BuildUI()
        self.SetCloseEvent(self.Close)
        self.NextQuestion()

    def __del__(self):
        ModernBoardWithTitleBar.__del__(self)

    def __BuildUI(self):
        # Stats & Streak Bar
        self.statsBar = ui.Bar()
        self.statsBar.SetParent(self)
        self.statsBar.SetPosition(16, 36)
        self.statsBar.SetSize(self.WIDTH - 32, 28)
        self.statsBar.SetColor(0x33101c2e)
        self.statsBar.Show()

        self.lblStats = ui.TextLine()
        self.lblStats.SetParent(self.statsBar)
        self.lblStats.SetPosition(12, 6)
        self.lblStats.SetText("Soru: 1 | Doğru Serisi: 0 | Skor: 0")
        self.lblStats.Show()

        # Timer Countdown Bar
        timerBg = ui.Bar()
        timerBg.SetParent(self)
        timerBg.SetPosition(16, 68)
        timerBg.SetSize(self.WIDTH - 32, 8)
        timerBg.SetColor(0x44000000)
        timerBg.Show()
        self.timerBg = timerBg

        self.timerFill = ui.Bar()
        self.timerFill.SetParent(timerBg)
        self.timerFill.SetPosition(0, 0)
        self.timerFill.SetSize(self.WIDTH - 32, 8)
        self.timerFill.SetColor(0xff4caf50)
        self.timerFill.Show()

        # Question Box
        self.qBox = ui.Bar()
        self.qBox.SetParent(self)
        self.qBox.SetPosition(16, 82)
        self.qBox.SetSize(self.WIDTH - 32, 110)
        self.qBox.SetColor(0x440b1320)
        self.qBox.Show()

        self.lblCategory = ui.TextLine()
        self.lblCategory.SetParent(self.qBox)
        self.lblCategory.SetPosition(12, 10)
        self.lblCategory.Show()

        self.lblQuestion1 = ui.TextLine()
        self.lblQuestion1.SetParent(self.qBox)
        self.lblQuestion1.SetPosition(12, 34)
        self.lblQuestion1.Show()

        self.lblQuestion2 = ui.TextLine()
        self.lblQuestion2.SetParent(self.qBox)
        self.lblQuestion2.SetPosition(12, 56)
        self.lblQuestion2.Show()

        self.lblQuestion3 = ui.TextLine()
        self.lblQuestion3.SetParent(self.qBox)
        self.lblQuestion3.SetPosition(12, 78)
        self.lblQuestion3.Show()

        # Big O and X Buttons
        btnW = 266
        btnH = 54
        yBtns = 200

        self.btnO = CreateButton()
        self.btnO.SetParent(self)
        self.btnO.SetPosition(16, yBtns)
        self.btnO.SetSize(btnW, btnH)
        self.btnO.SetText("O  —  DOĞRU")
        self.btnO.SetEvent(lambda: self.__SubmitAnswer(True))
        self.btnO.Show()

        self.btnX = CreateButton()
        self.btnX.SetParent(self)
        self.btnX.SetPosition(298, yBtns)
        self.btnX.SetSize(btnW, btnH)
        self.btnX.SetText("X  —  YANLIŞ")
        self.btnX.SetEvent(lambda: self.__SubmitAnswer(False))
        self.btnX.Show()

        # Result / Explanation Box
        self.resultBox = ui.Bar()
        self.resultBox.SetParent(self)
        self.resultBox.SetPosition(16, 262)
        self.resultBox.SetSize(self.WIDTH - 32, 82)
        self.resultBox.SetColor(0x33121a28)
        self.resultBox.Hide()

        self.lblResultTitle = ui.TextLine()
        self.lblResultTitle.SetParent(self.resultBox)
        self.lblResultTitle.SetPosition(12, 8)
        self.lblResultTitle.Show()

        self.lblExplanation1 = ui.TextLine()
        self.lblExplanation1.SetParent(self.resultBox)
        self.lblExplanation1.SetPosition(12, 30)
        self.lblExplanation1.Show()

        self.lblExplanation2 = ui.TextLine()
        self.lblExplanation2.SetParent(self.resultBox)
        self.lblExplanation2.SetPosition(12, 50)
        self.lblExplanation2.Show()

        # Next Question Button
        self.btnNext = CreateButton()
        self.btnNext.SetParent(self)
        self.btnNext.SetPosition(16, 352)
        self.btnNext.SetSize(self.WIDTH - 32, 30)
        self.btnNext.SetText("Sıradaki Soruya Geç ->")
        self.btnNext.SetEvent(ui.__mem_func__(self.NextQuestion))
        self.btnNext.Hide()

    def NextQuestion(self):
        self.curQuestion = quizdata.GetRandomQuestion(self.usedQuestionIds)
        self.usedQuestionIds.add(self.curQuestion["id"])
        self.answered = False
        self.questionCount += 1
        self.questionStartTime = app.GetTime()

        self.resultBox.Hide()
        self.btnNext.Hide()
        self.btnO.Enable()
        self.btnX.Enable()

        self.lblStats.SetText("Soru: %d | Doğru Cevap Serisi: %d | Toplam Skor: %d Puan" % (self.questionCount, self.streak, self.score))
        self.lblCategory.SetText("[ Kategori: %s ]" % self.curQuestion["cat"])

        # Word wrap question text
        qText = self.curQuestion["q"]
        self.lblQuestion1.SetText(qText[:48])
        self.lblQuestion2.SetText(qText[48:96])
        self.lblQuestion3.SetText(qText[96:144])

    def __SubmitAnswer(self, userAns):
        if self.answered or not self.curQuestion:
            return

        self.answered = True
        self.btnO.Disable()
        self.btnX.Disable()

        isCorrect = (userAns == self.curQuestion["a"])
        if isCorrect:
            self.streak += 1
            pts = 100 + self.streak * 20
            self.score += pts
            self.resultBox.SetColor(0x441b4d2e)  # Green
            self.lblResultTitle.SetText("TEBRİKLER! DOĞRU CEVAP! (+%d Puan)" % pts)
            try:
                snd.PlaySound("sound/ui/pickup.wav")
            except Exception:
                pass
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[OX Yarışması] Doğru bildin! Seri: %d" % self.streak)
        else:
            self.streak = 0
            self.resultBox.SetColor(0x444d1b1b)  # Red
            self.lblResultTitle.SetText("MAALESEF YANLIŞ CEVAP!")
            try:
                snd.PlaySound("sound/ui/loginfailure.wav")
            except Exception:
                pass
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[OX Yarışması] Yanlış cevap!")

        expText = self.curQuestion.get("exp", "")
        self.lblExplanation1.SetText(expText[:52])
        self.lblExplanation2.SetText(expText[52:104])

        self.resultBox.Show()
        self.btnNext.Show()
        self.lblStats.SetText("Soru: %d | Doğru Cevap Serisi: %d | Toplam Skor: %d Puan" % (self.questionCount, self.streak, self.score))

    def OnUpdate(self):
        if not self.answered and self.curQuestion:
            elapsed = app.GetTime() - self.questionStartTime
            remaining = max(0.0, QUESTION_TIMEOUT - elapsed)
            ratio = remaining / QUESTION_TIMEOUT

            maxW = self.WIDTH - 32
            fillW = int(maxW * ratio)
            self.timerFill.SetSize(fillW, 8)

            if remaining <= 0.0:
                # Time's up!
                self.__SubmitAnswer(None)

    def Open(self):
        self.Show()
        self.SetTop()
        self.NextQuestion()

    def Close(self):
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

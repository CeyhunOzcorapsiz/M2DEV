# -*- coding: utf-8 -*-
"""Login screen: saved accounts, sign-in card, world/channel strip and news over the key art.

The whole screen is built in code from the current screen size (Layout), so a window resize or a
language change rebuilds it in place. Protocol callbacks (OnConnectFailure, OnLoginFailure,
NotifyChannelState, ...) keep the names the network stream calls.
"""

import dbg
import app
import net
import ui
import ime
import snd
import wndMgr
import musicInfo
import serverInfo
import systemSetting
import ServerStateChecker
import localeInfo
import time
import uiCommon
import uiScriptLocale
import debugInfo

import accountstore
from uilocaleselector import LocaleSelector

LOGIN_DELAY_SEC = 0.0
SKIP_LOGIN_PHASE = False
SKIP_LOGIN_PHASE_SUPPORT_CHANNEL = False

ID_LIMIT_COUNT = 19
PW_LIMIT_COUNT = 16
CHANNEL_FILE = "config/channel.inf"
MODERN = "d:/ymir work/ui/modern/"

# Yeşim identity (docs/design/modern-ui-tokens.json).
C_CANVAS = 0xFF0F1715
C_PANEL = 0xEB0F1715
C_CARD = 0xFF1D2B27
C_RAISED = 0xFF26372F
C_INPUT = 0xFF0A110F
C_EDGE = 0xFF34483F
C_EDGE_HOVER = 0xFF4A635A
C_BRASS = 0xFFC9A45C
C_BRASS_LIGHT = 0xFFDDBB76
C_OLIVE = 0xFF4E5A2C
C_OLIVE_HOVER = 0xFF5E6B36
C_TEXT = 0xFFEEF2EC
C_MUTED = 0xFFA9BAB2
C_DISABLED = 0xFF7D8A84
C_JADE = 0xFF3FA38A
C_JADE_TEXT = 0xFF7FD3B6
C_DIM = 0xB80B110F

# Channel state as the checker reports it -> (label key, gauge share, gauge colour, text colour).
STATE_LOOK = {
	"NORM": ("LOGIN_V3_STATE_NORM", 0.45, C_JADE, C_JADE_TEXT),
	"BUSY": ("LOGIN_V3_STATE_BUSY", 0.8, C_BRASS, C_BRASS_LIGHT),
	"FULL": ("LOGIN_V3_STATE_FULL", 1.0, 0xFFC9706B, 0xFFE09591),
}
STATE_LOOK["...."] = ("LOGIN_V3_STATE_OFF", 0.0, C_EDGE, C_DISABLED)   # the server answered: channel down
STATE_UNKNOWN = ("LOGIN_V3_STATE_NONE", 0.0, C_EDGE, C_MUTED)          # no answer yet
STATE_REFRESH_SEC = 10.0


def T(key, fallback=""):
	return getattr(uiScriptLocale, key, fallback)


def Font(kind):
	body = getattr(localeInfo, "UI_DEF_FONT", "Nunito Sans:13")
	family = body.split(":")[0]
	title = getattr(localeInfo, "UI_TITLE_FONT", "Philosopher Bold:15").split(":")[0]
	return {
		"body": body,
		"small": family + ":11",
		"bold": family + " Bold:13",
		"strong": family + " Bold:15",
		"title": title + ":24",
		"brand": title + ":20",
	}[kind]


def IsLoginDelay():
	return LOGIN_DELAY_SEC > 0.0


def GetLoginDelay():
	return LOGIN_DELAY_SEC


app.SetGuildMarkPath("test")


###############################################################################
# Building blocks
###############################################################################

def Text(parent, text, x, y, font="body", color=C_TEXT):
	line = ui.TextLine()
	line.SetParent(parent)
	line.AddFlag("not_pick")
	line.SetFontName(Font(font))
	line.SetPackedFontColor(color)
	line.SetPosition(x, y)
	line.SetText(text)
	line.Show()
	return line


def Rect(parent, x, y, w, h, color):
	bar = ui.Bar()
	bar.SetParent(parent)
	bar.AddFlag("not_pick")
	bar.SetPosition(x, y)
	bar.SetSize(w, h)
	bar.SetColor(color)
	bar.Show()
	return bar


class Frame(ui.Window):
	"""Filled rectangle with a 1 px border; optionally clickable with hover and selected looks."""

	def __init__(self, parent, fill=C_CARD, edge=C_EDGE, clickable=False):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.fill, self.edge = fill, edge
		self.hoverFill, self.hoverEdge = fill, C_EDGE_HOVER
		self.selectFill, self.selectEdge = C_RAISED, C_BRASS
		self.clickable, self.selected, self.hover, self.enabled = clickable, False, False, True
		self.event = None
		self.bg = Rect(self, 0, 0, 1, 1, fill)
		self.border = ui.Box()
		self.border.SetParent(self)
		self.border.AddFlag("not_pick")
		self.border.Show()
		if not clickable:
			self.AddFlag("not_pick")
		self.Show()
		self.__Paint()

	def SetSize(self, w, h):
		ui.Window.SetSize(self, w, h)
		self.bg.SetSize(w, h)
		self.border.SetSize(w, h)

	def SetEvent(self, event):
		self.event = event

	def SetLook(self, fill, edge, hoverFill=None, hoverEdge=None):
		self.fill, self.edge = fill, edge
		self.hoverFill = hoverFill if hoverFill is not None else fill
		self.hoverEdge = hoverEdge if hoverEdge is not None else C_EDGE_HOVER
		self.__Paint()

	def SetSelected(self, selected):
		self.selected = selected
		self.__Paint()

	def SetEnabled(self, enabled):
		self.enabled = enabled
		self.__Paint()

	def __Paint(self):
		if not self.enabled:
			fill, edge = 0xFF141C1A, C_RAISED
		elif self.selected:
			fill, edge = self.selectFill, self.selectEdge
		elif self.hover and self.clickable:
			fill, edge = self.hoverFill, self.hoverEdge
		else:
			fill, edge = self.fill, self.edge
		self.bg.SetColor(fill)
		self.border.SetColor(edge)

	def OnMouseOverIn(self):
		self.hover = True
		self.__Paint()

	def OnMouseOverOut(self):
		self.hover = False
		self.__Paint()

	def OnMouseLeftButtonUp(self):
		if self.clickable and self.enabled and self.event:
			snd.PlaySound("sound/ui/click.wav")
			self.event()
		return True


class TextButton(Frame):
	"""Solid button with a centred caption (primary: olive with brass border)."""

	def __init__(self, parent, text, primary=False, font="bold"):
		Frame.__init__(self, parent, clickable=True)
		if primary:
			self.SetLook(C_OLIVE, C_BRASS, C_OLIVE_HOVER, C_BRASS_LIGHT)
		else:
			self.SetLook(C_RAISED, C_EDGE_HOVER, 0xFF2E433B, C_BRASS)
		self.caption = Text(self, text, 0, 0, font)
		self.caption.SetHorizontalAlignCenter()
		self.caption.SetVerticalAlignCenter()

	def SetSize(self, w, h):
		Frame.SetSize(self, w, h)
		self.caption.SetPosition(w // 2, h // 2)

	def SetText(self, text):
		self.caption.SetText(text)


class Gauge(ui.Window):
	def __init__(self, parent):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("not_pick")
		self.back = Rect(self, 0, 0, 1, 1, C_INPUT)
		self.fillBar = Rect(self, 0, 0, 0, 1, C_JADE)
		self.share = 0.0
		self.Show()

	def SetSize(self, w, h):
		ui.Window.SetSize(self, w, h)
		self.back.SetSize(w, h)
		self.SetShare(self.share)

	def SetShare(self, share, color=None):
		self.share = max(0.0, min(1.0, share))
		self.fillBar.SetSize(int(self.GetWidth() * self.share), self.GetHeight())
		if color is not None:
			self.fillBar.SetColor(color)


class CheckRow(ui.Window):
	def __init__(self, parent, text, checked):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.checked = checked
		self.event = None
		self.box = Frame(self, C_INPUT, C_EDGE_HOVER)
		self.box.SetPosition(0, 2)
		self.box.SetSize(16, 16)
		self.mark = Rect(self, 4, 6, 8, 8, C_BRASS)
		self.label = Text(self, text, 26, 2)
		self.SetSize(26 + self.label.GetTextSize()[0], 20)
		self.Refresh()
		self.Show()

	def Refresh(self):
		if self.checked:
			self.mark.Show()
		else:
			self.mark.Hide()

	def SetChecked(self, checked):
		self.checked = checked
		self.Refresh()

	def OnMouseLeftButtonUp(self):
		self.checked = not self.checked
		self.Refresh()
		if self.event:
			self.event(self.checked)
		return True


class Corners(ui.Window):
	"""Brass corner brackets and a small top lozenge: the frame of important panels."""

	def __init__(self, parent):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("not_pick")
		self.pieces = [Rect(self, 0, 0, 1, 1, C_BRASS) for _ in range(8)]
		self.mark = Rect(self, 0, -3, 6, 6, C_BRASS)
		self.Show()

	def Fit(self, w, h, arm=22):
		self.SetPosition(0, 0)
		self.SetSize(w, h)
		boxes = ((0, 0, arm, 2), (0, 0, 2, arm), (w - arm, 0, arm, 2), (w - 2, 0, 2, arm),
			(0, h - 2, arm, 2), (0, h - arm, 2, arm), (w - arm, h - 2, arm, 2), (w - 2, h - arm, 2, arm))
		for piece, (x, y, bw, bh) in zip(self.pieces, boxes):
			piece.SetPosition(x, y)
			piece.SetSize(bw, bh)
		self.mark.SetPosition(w // 2 - 3, -3)


class InputField(Frame):
	"""Dark input box; a click anywhere in it focuses the edit line."""

	def __init__(self, parent, limit, secret=False):
		Frame.__init__(self, parent, C_INPUT, C_EDGE, clickable=True)
		self.edit = ui.EditLine()
		self.edit.SetParent(self)
		self.edit.SetMax(limit)
		self.edit.SetFontName(Font("body"))
		self.edit.SetPackedFontColor(C_TEXT)
		if secret:
			self.edit.SetSecret()
		self.edit.Show()
		self.SetEvent(self.edit.SetFocus)
		self.rightInset = 12

	def SetSize(self, w, h):
		Frame.SetSize(self, w, h)
		self.edit.SetPosition(12, h // 2 - 8)
		self.edit.SetSize(w - 12 - self.rightInset, 18)

	def SetFocusLook(self, focused):
		self.SetLook(C_INPUT, C_BRASS if focused else C_EDGE, C_INPUT, C_BRASS if focused else C_EDGE_HOVER)


class AccountChip(Frame):
	def __init__(self, parent, entry, index):
		Frame.__init__(self, parent, C_CARD, C_EDGE, clickable=True)
		self.entry = entry
		self.avatar = Rect(self, 8, 12, 28, 28, 0xFF2E433B)
		self.letter = Text(self.avatar, entry["id"][:1].upper(), 14, 14, "bold")
		self.letter.SetHorizontalAlignCenter()
		self.letter.SetVerticalAlignCenter()
		self.name = Text(self, entry["id"], 44, 10, "bold")
		detail = "F%d" % (index + 1)
		if entry.get("level"):
			detail += "  ·  Lv %d" % entry["level"]
		self.detail = Text(self, detail, 44, 28, "small", C_MUTED)
		self.forget = Frame(self, 0x00000000, 0x00000000, clickable=True)
		self.forget.SetLook(0x00000000, 0x00000000, C_RAISED, C_EDGE_HOVER)
		self.forget.SetSize(18, 18)
		self.forgetMark = Text(self.forget, "x", 9, 9, "small", C_MUTED)
		self.forgetMark.SetHorizontalAlignCenter()
		self.forgetMark.SetVerticalAlignCenter()
		self.forget.Hide()

	def SetSize(self, w, h):
		Frame.SetSize(self, w, h)
		self.forget.SetPosition(w - 20, 2)
		self.name.SetText(FitText(self.entry["id"], w - 66, Font("bold")))

	def SetSelected(self, selected):
		Frame.SetSelected(self, selected)
		self.avatar.SetColor(C_OLIVE if selected else 0xFF2E433B)
		if selected:
			self.forget.Show()
		else:
			self.forget.Hide()


class ChannelChip(Frame):
	def __init__(self, parent, channelID):
		Frame.__init__(self, parent, C_CARD, C_EDGE, clickable=True)
		self.channelID = channelID
		self.name = Text(self, T("LOGIN_V3_CHANNEL_NAME", "Channel %d") % channelID, 12, 7, "bold")
		self.badge = Text(self, T("LOGIN_V3_RECOMMENDED", "RECOMMENDED"), 0, 9, "small", C_BRASS)
		self.badge.Hide()
		self.recommended = False
		self.state = Text(self, "", 0, 7, "bold", C_MUTED)
		self.state.SetHorizontalAlignRight()
		self.gauge = Gauge(self)

	def SetSize(self, w, h):
		Frame.SetSize(self, w, h)
		self.state.SetPosition(w - 12, 7)
		self.badge.SetPosition(18 + self.name.GetTextSize()[0], 9)
		self.gauge.SetPosition(12, h - 12)
		self.gauge.SetSize(w - 24, 4)
		self.__FitBadge()

	def __FitBadge(self):
		# The tag only shows when it fits between the name and the state.
		used = 18 + self.name.GetTextSize()[0] + self.badge.GetTextSize()[0] + 10 + self.state.GetTextSize()[0] + 12
		if self.recommended and used <= self.GetWidth():
			self.badge.Show()
		else:
			self.badge.Hide()

	def SetState(self, stateName, recommended):
		label, share, color, textColor = STATE_LOOK.get(stateName, STATE_UNKNOWN)
		self.state.SetText(T(label, stateName))
		self.state.SetPackedFontColor(textColor)
		self.gauge.SetShare(share, color)
		self.SetEnabled(stateName not in ("FULL", "...."))
		self.recommended = recommended
		self.__FitBadge()


def FitText(text, width, fontName):
	try:
		import uimodern
		return uimodern.FitText(text, width, fontName)
	except Exception:
		return text


###############################################################################
# Login window
###############################################################################

class ConnectingDialog(ui.ScriptWindow):

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.__LoadDialog()
		self.eventTimeOver = lambda *arg: None
		self.eventExit = lambda *arg: None

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __LoadDialog(self):
		try:
			PythonScriptLoader = ui.PythonScriptLoader()
			PythonScriptLoader.LoadScriptFile(self, "UIScript/ConnectingDialog.py")
			self.board = self.GetChild("board")
			self.message = self.GetChild("message")
			self.countdownMessage = self.GetChild("countdown_message")
		except:
			import exception
			exception.Abort("ConnectingDialog.LoadDialog.BindObject")

	def Open(self, waitTime):
		self.endTime = time.time() + waitTime
		self.Lock()
		self.SetCenterPosition()
		self.SetTop()
		self.Show()

	def Close(self):
		self.Unlock()
		self.Hide()

	def Destroy(self):
		self.Hide()
		self.ClearDictionary()

	def SetText(self, text):
		self.message.SetText(text)

	def SetCountDownMessage(self, waitTime):
		self.countdownMessage.SetText("%.0f%s" % (waitTime, localeInfo.SECOND))

	def SAFE_SetTimeOverEvent(self, event):
		self.eventTimeOver = ui.__mem_func__(event)

	def SAFE_SetExitEvent(self, event):
		self.eventExit = ui.__mem_func__(event)

	def OnUpdate(self):
		lastTime = max(0, self.endTime - time.time())
		if 0 == lastTime:
			self.Close()
			self.eventTimeOver()
		else:
			self.SetCountDownMessage(self.endTime - time.time())

	def OnPressExitKey(self):
		return True


class LoginWindow(ui.Window):
	CARD_W = 392
	MARGIN = 64

	def __init__(self, stream):
		ui.Window.__init__(self)
		net.SetPhaseWindow(net.PHASE_WINDOW_LOGIN, self)
		net.SetAccountConnectorHandler(self)

		self.stream = stream
		self.connectingDialog = None
		self.questionDialog = None
		self.worldSheet = None
		self.localeSelector = None
		self.isNowCountDown = False
		self.isStartError = False
		self.timeOutMsg = False
		self.loginInfo = None
		self.ui = {}
		self.chips = []
		self.channelChips = []

		self.accounts = accountstore.Load()
		self.options = accountstore.LoadOptions()
		self.selectedAccount = -1
		self.passwordVisible = False
		self.serverID, self.channelID = self.__InitialChannel()
		self.artTime = 0.0
		self.dust = []

	def __del__(self):
		net.ClearPhaseWindow(net.PHASE_WINDOW_LOGIN, self)
		net.SetAccountConnectorHandler(0)
		ui.Window.__del__(self)

	# ------------------------------------------------------------------ lifecycle

	def Open(self):
		ServerStateChecker.Create(self)
		self.__BuildFailureMessages()
		self.loginFailureFuncDict = {
			"WRONGPWD": self.__DisconnectAndInputPassword,
			"QUIT": app.Exit,
		}

		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.SetWindowName("LoginWindow")
		self.__Build()

		self.__LoadLoginInfo("loginInfo.py")
		if app.loggined:
			self.loginFailureFuncDict = {"WRONGPWD": app.Exit, "WRONGMAT": app.Exit, "QUIT": app.Exit}

		if musicInfo.loginMusic != "":
			snd.SetMusicVolume(systemSetting.GetMusicVolume())
			snd.FadeInMusic("BGM/" + musicInfo.loginMusic)
		snd.SetSoundVolume(systemSetting.GetSoundVolume())

		ime.AddExceptKey(91)
		ime.AddExceptKey(93)
		self.Show()

		self.__ApplyChannel(self.serverID, self.channelID, save=False)
		self.__RequestServerStates()
		if self.accounts:
			self.__SelectAccount(self.__LastUsedAccount())
		else:
			self.ui["id"].edit.SetFocus()

		if SKIP_LOGIN_PHASE and self.isStartError:
			self.PopupNotifyMessage(localeInfo.LOGIN_CONNECT_FAILURE, self.__ExitGame)
		app.ShowCursor()

	def Close(self):
		if self.connectingDialog:
			self.connectingDialog.Close()
		self.connectingDialog = None
		ServerStateChecker.Initialize(self)

		if musicInfo.loginMusic != "" and musicInfo.selectMusic != "":
			snd.FadeOutMusic("BGM/" + musicInfo.loginMusic)

		self.__Clear()
		self.KillFocus()
		self.Hide()
		self.stream.popupWindow.Close()
		self.loginFailureFuncDict = None
		ime.ClearExceptKey()
		app.HideCursor()

	def __Clear(self):
		for edit in (self.ui.get("id"), self.ui.get("pwd")):
			if edit:
				edit.edit.SetReturnEvent(0)
				edit.edit.SetTabEvent(0)
		if self.questionDialog:
			self.questionDialog.Close()
			self.questionDialog = None
		if self.worldSheet:
			self.worldSheet.Destroy()
			self.worldSheet = None
		if self.localeSelector:
			self.localeSelector.Destroy()
			self.localeSelector = None
		for window in list(self.ui.values()) + self.chips + self.channelChips + self.dust + getattr(self, "newsCards", []):
			try:
				window.Hide()
			except Exception:
				pass
		self.ui, self.chips, self.channelChips, self.dust, self.newsCards = {}, [], [], [], []

	# ------------------------------------------------------------------ building

	def __Build(self):
		u = self.ui
		u["art"] = ui.ExpandedImageBox()
		u["art"].SetParent(self)
		u["art"].AddFlag("not_pick")
		u["art"].LoadImage(MODERN + "art/login_key.jpg")
		u["art"].Show()
		# Native size, read before any scaling: a scaled image box reports its scaled size.
		self.artSize = (max(1, u["art"].GetWidth()), max(1, u["art"].GetHeight()))
		for name in ("shade_left", "shade_bottom"):
			shade = ui.ExpandedImageBox()
			shade.SetParent(self)
			shade.AddFlag("not_pick")
			shade.LoadImage(MODERN + name + ".tga")
			shade.Show()
			u[name] = shade
		for index in range(14):
			mote = ui.ExpandedImageBox()
			mote.SetParent(self)
			mote.AddFlag("not_pick")
			mote.LoadImage(MODERN + "dust.tga")
			mote.Show()
			self.dust.append(mote)

		# Brand
		u["logo"] = ui.ImageBox()
		u["logo"].SetParent(self)
		u["logo"].AddFlag("not_pick")
		u["logo"].LoadImage(MODERN + "rokin2_logo.tga")
		u["logo"].Show()
		u["brand"] = Text(self, "ROKIN2", 0, 0, "brand", C_BRASS)

		# Sign-in card
		card = u["card"] = Frame(self, C_PANEL, C_EDGE)
		u["cardCorners"] = Corners(card)
		u["accountsCaption"] = Text(card, T("LOGIN_V3_ACCOUNTS", "SAVED ACCOUNTS"), 0, 0, "small", C_MUTED)
		u["accountsHint"] = Text(card, T("LOGIN_V3_ACCOUNTS_HINT", "F1-F4"), 0, 0, "small", C_MUTED)
		u["accountsHint"].SetHorizontalAlignRight()
		u["addAccount"] = TextButton(card, "+", font="strong")
		u["addAccount"].SetLook(0x00000000, C_EDGE_HOVER, C_CARD, C_BRASS)
		u["addAccount"].SetEvent(ui.__mem_func__(self.__NewAccount))
		u["emptyAccounts"] = Text(card, T("LOGIN_V3_NO_ACCOUNTS", ""), 0, 0, "small", C_MUTED)

		u["idLabel"] = Text(card, uiScriptLocale.LOGIN_ID, 0, 0, "small", C_MUTED)
		u["id"] = InputField(card, ID_LIMIT_COUNT)
		u["pwdLabel"] = Text(card, uiScriptLocale.LOGIN_PASSWORD, 0, 0, "small", C_MUTED)
		u["pwd"] = InputField(card, PW_LIMIT_COUNT, secret=True)
		u["pwd"].rightInset = 84
		u["showPwd"] = TextButton(u["pwd"], T("LOGIN_MODERN_SHOW", "Show"), font="bold")
		u["showPwd"].SetLook(0x00000000, 0x00000000, C_RAISED, C_EDGE_HOVER)
		u["showPwd"].caption.SetPackedFontColor(C_BRASS)
		u["showPwd"].SetEvent(ui.__mem_func__(self.__TogglePasswordVisible))
		u["caps"] = Text(card, T("LOGIN_V3_CAPS", "Caps Lock is on"), 0, 0, "small", C_BRASS_LIGHT)
		u["caps"].SetHorizontalAlignRight()
		u["caps"].Hide()

		u["saveAccount"] = CheckRow(card, T("LOGIN_V3_SAVE_ACCOUNT", "Save account"), self.options["saveAccount"])
		u["saveAccount"].event = ui.__mem_func__(self.__OnSaveAccountChanged)
		u["savePassword"] = CheckRow(card, T("LOGIN_V3_SAVE_PASSWORD", "Keep password"), False)
		u["savePassword"].event = ui.__mem_func__(self.__OnSavePasswordChanged)
		if not accountstore.CanProtect():
			u["savePassword"].Hide()
		u["directEnter"] = CheckRow(card, T("LOGIN_V3_DIRECT_ENTER", "Enter with last character"), self.options["directEnter"])
		u["directEnter"].event = ui.__mem_func__(self.__OnDirectEnterChanged)

		u["signIn"] = TextButton(card, T("LOGIN_V3_SIGN_IN", "SIGN IN"), primary=True, font="strong")
		u["signIn"].SetEvent(ui.__mem_func__(self.__OnClickLoginButton))
		u["hint"] = Text(card, T("LOGIN_V3_HINT", ""), 0, 0, "small", C_MUTED)
		u["quit"] = TextButton(card, T("LOGIN_V3_QUIT", "Quit"), font="small")
		u["quit"].SetLook(0x00000000, 0x00000000, C_RAISED, C_EDGE_HOVER)
		u["quit"].caption.SetPackedFontColor(C_MUTED)
		u["quit"].SetEvent(ui.__mem_func__(self.__OnClickExitButton))

		idEdit, pwdEdit = u["id"].edit, u["pwd"].edit
		idEdit.SetReturnEvent(ui.__mem_func__(pwdEdit.SetFocus))
		idEdit.SetTabEvent(ui.__mem_func__(pwdEdit.SetFocus))
		pwdEdit.SetReturnEvent(ui.__mem_func__(self.__OnClickLoginButton))
		pwdEdit.SetTabEvent(ui.__mem_func__(idEdit.SetFocus))

		# World and channel strip
		strip = u["strip"] = Frame(self, C_PANEL, C_EDGE)
		u["worldButton"] = Frame(strip, C_CARD, C_EDGE_HOVER, clickable=True)
		u["worldButton"].SetEvent(ui.__mem_func__(self.__OpenWorldSheet))
		u["worldCaption"] = Text(u["worldButton"], T("LOGIN_V3_WORLD", "WORLD"), 14, 12, "small", C_MUTED)
		u["worldName"] = Text(u["worldButton"], "", 14, 30, "strong")
		u["worldChange"] = Text(u["worldButton"], T("LOGIN_MODERN_CHANGE", "Change"), 0, 22, "small", C_BRASS)
		u["worldChange"].SetHorizontalAlignRight()
		u["stripDivider"] = Rect(strip, 0, 0, 1, 1, C_EDGE)
		u["channelCaption"] = Text(strip, T("LOGIN_V3_CHANNEL", "CHANNEL"), 0, 0, "small", C_MUTED)
		u["lastChannel"] = Text(strip, "", 0, 0, "small", C_MUTED)
		u["lastChannel"].SetHorizontalAlignRight()

		# News
		# The caption sits on bright sky: a small dark tab keeps it readable.
		u["newsCaption"] = Frame(self, C_PANEL, C_EDGE)
		u["newsCaptionText"] = Text(u["newsCaption"], T("LOGIN_V3_NEWS", "NEWS"), 10, 4, "small", C_BRASS)
		u["newsCaption"].SetSize(u["newsCaptionText"].GetTextSize()[0] + 20, 22)
		self.news = self.__LoadNews()
		self.newsCards = []
		for tag, date, title, body in self.news[:2]:
			newsCard = Frame(self, C_PANEL, C_EDGE)
			newsCard.tag = Text(newsCard, tag, 16, 14, "small", C_JADE_TEXT if tag == self.news[0][0] else C_BRASS_LIGHT)
			newsCard.date = Text(newsCard, date, 0, 14, "small", C_MUTED)
			newsCard.date.SetHorizontalAlignRight()
			newsCard.title = Text(newsCard, title, 16, 34, "strong")
			newsCard.body = Text(newsCard, body, 16, 58, "body", C_MUTED)
			newsCard.fullBody = body
			self.newsCards.append(newsCard)
		if not self.news:
			u["newsCaption"].Hide()

		self.localeSelector = LocaleSelector()
		self.localeSelector.Create(self)
		self.localeSelector.SetLocaleChangedEvent(ui.__mem_func__(self.__OnLocaleChanged))

		self.__BuildAccountChips()
		self.__BuildChannelChips()
		self.__Layout()

	def __BuildAccountChips(self):
		for chip in self.chips:
			chip.Hide()
		self.chips = []
		card = self.ui["card"]
		for index, entry in enumerate(self.accounts):
			chip = AccountChip(card, entry, index)
			chip.SetEvent(lambda i=index: self.__SelectAccount(i))
			chip.forget.SetEvent(lambda i=index: self.__AskForget(i))
			self.chips.append(chip)
		if len(self.accounts) >= accountstore.MAX_ACCOUNTS:
			self.ui["addAccount"].Hide()
		else:
			self.ui["addAccount"].Show()
		if self.accounts:
			self.ui["emptyAccounts"].Hide()
		else:
			self.ui["emptyAccounts"].Show()

	def __BuildChannelChips(self):
		for chip in self.channelChips:
			chip.Hide()
		self.channelChips = []
		for channelID in sorted(self.__Channels(self.serverID).keys()):
			chip = ChannelChip(self.ui["strip"], channelID)
			chip.SetEvent(lambda c=channelID: self.__ApplyChannel(self.serverID, c))
			self.channelChips.append(chip)
		self.__RefreshChannelChips()

	# ------------------------------------------------------------------ layout

	def OnScreenResize(self, width, height, oldW=0, oldH=0):
		self.SetSize(width, height)
		if self.ui:
			self.__Layout()
		if self.worldSheet:
			self.worldSheet.Layout()
		ui.RelayoutTopLevel(oldW or width, oldH or height, width, height, exclude=(self,))

	def __Layout(self):
		u = self.ui
		W, H = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		M = self.MARGIN if W >= 1000 else 32

		# Key art covers the screen; the Ken Burns drift adds up to 6% on top.
		art = u["art"]
		self.artBase = max(float(W) / self.artSize[0], float(H) / self.artSize[1])
		self.__UpdateArt()
		u["shade_left"].SetPosition(0, 0)
		u["shade_left"].SetScale(float(min(W, 1100)) / 512.0, float(H) / 4.0)
		u["shade_bottom"].SetPosition(0, H - 256)
		u["shade_bottom"].SetScale(float(W) / 4.0, 1.0)

		u["logo"].SetPosition(M - 12, 14)
		u["brand"].SetPosition(M + 60, 32)

		# Sign-in card
		cardW = min(self.CARD_W, W - 2 * M)
		pad = 24
		inner = cardW - 2 * pad
		y = 22
		u["accountsCaption"].SetPosition(pad, y)
		u["accountsHint"].SetPosition(cardW - pad, y)
		y += 20
		u["emptyAccounts"].SetPosition(pad, y + 18)
		u["addAccount"].SetPosition(pad + inner - 44, y)
		u["addAccount"].SetSize(44, 52)
		self.__LayoutChipRow(pad, inner, y)
		y += 52 + 18

		u["idLabel"].SetPosition(pad, y)
		y += 18
		u["id"].SetPosition(pad, y)
		u["id"].SetSize(inner, 42)
		y += 42 + 12
		u["pwdLabel"].SetPosition(pad, y)
		u["caps"].SetPosition(cardW - pad, y)
		y += 18
		u["pwd"].SetPosition(pad, y)
		u["pwd"].SetSize(inner, 42)
		u["showPwd"].SetPosition(inner - 76, 5)
		u["showPwd"].SetSize(70, 32)
		y += 42 + 14
		for name in ("saveAccount", "savePassword", "directEnter"):
			if name == "savePassword" and not accountstore.CanProtect():
				continue
			u[name].SetPosition(pad, y)
			y += 26
		y += 6
		u["signIn"].SetPosition(pad, y)
		u["signIn"].SetSize(inner, 46)
		y += 46 + 12
		u["hint"].SetPosition(pad, y + 4)
		u["quit"].SetSize(u["quit"].caption.GetTextSize()[0] + 16, 24)
		u["quit"].SetPosition(cardW - pad - u["quit"].GetWidth() + 8, y)
		cardH = y + 24 + 16
		card = u["card"]
		card.SetSize(cardW, cardH)
		u["cardCorners"].Fit(cardW, cardH)

		# The strip runs along the bottom when there is room under the card; otherwise beside it.
		stripH = 92
		cardTop = max(84, min(110, (H - stripH - 32 - cardH) // 2 + 40))
		if cardTop + cardH + 24 + stripH + 24 <= H:
			card.SetPosition(M, cardTop)
			self.__LayoutStrip(M, H - stripH - 28, W - 2 * M, stripH, row=True)
			newsTop, newsBottom = cardTop, H - stripH - 52
		else:
			card.SetPosition(M, max(72, (H - cardH) // 2))
			left = M + cardW + 24
			self.__LayoutStrip(left, H - 220 - 24, max(260, W - left - 24), 220, row=False)
			newsTop, newsBottom = 72, H - 220 - 48

		# News column (hidden when it would collide with the card)
		newsW = 320
		newsX = W - M - newsW
		room = newsX >= M + cardW + 40
		y = newsTop
		u["newsCaption"].SetPosition(newsX, y)
		y += 30
		for newsCard in self.newsCards:
			newsCard.SetPosition(newsX, y)
			newsCard.SetSize(newsW, 92)
			newsCard.date.SetPosition(newsW - 16, 14)
			newsCard.body.SetText(FitText(newsCard.fullBody, newsW - 32, Font("body")))
			visible = room and y + 92 <= newsBottom
			if visible:
				newsCard.Show()
			else:
				newsCard.Hide()
			y += 92 + 12
		if room and self.news:
			u["newsCaption"].Show()
		else:
			u["newsCaption"].Hide()

		if self.localeSelector:
			self.localeSelector.SetPosition(W - self.localeSelector.GetWidth() - M + 12, 22)
			self.localeSelector.SetTop()

		self.__PlaceDust(W, H)

	def __LayoutChipRow(self, pad, inner, y):
		count = len(self.chips)
		if count == 0:
			return
		slots = count if count >= accountstore.MAX_ACCOUNTS else count + 1   # + the "add" button
		gap = 8
		addW = 44
		if count >= accountstore.MAX_ACCOUNTS:
			chipW = (inner - gap * (count - 1)) // count
		else:
			chipW = (inner - addW - gap * (slots - 1)) // max(1, count)
			chipW = min(chipW, 150)
		x = pad
		for chip in self.chips:
			chip.SetPosition(x, y)
			chip.SetSize(chipW, 52)
			x += chipW + gap

	def __LayoutStrip(self, x, y, w, h, row):
		u = self.ui
		strip = u["strip"]
		strip.SetPosition(x, y)
		strip.SetSize(w, h)
		count = max(1, len(self.channelChips))
		if row:
			worldW = 210
			u["worldButton"].SetPosition(16, (h - 60) // 2)
			u["worldButton"].SetSize(worldW, 60)
			u["worldChange"].SetPosition(worldW - 14, 22)
			u["stripDivider"].SetPosition(16 + worldW + 20, 16)
			u["stripDivider"].SetSize(1, h - 32)
			left = 16 + worldW + 41
			gridW = w - left - 16
			u["channelCaption"].SetPosition(left, 14)
			u["lastChannel"].SetPosition(left + gridW, 14)
			chipW = (gridW - 10 * (count - 1)) // count
			for index, chip in enumerate(self.channelChips):
				chip.SetPosition(left + index * (chipW + 10), 36)
				chip.SetSize(chipW, 42)
		else:
			worldW = w - 32
			u["worldButton"].SetPosition(16, 14)
			u["worldButton"].SetSize(worldW, 56)
			u["worldChange"].SetPosition(worldW - 14, 20)
			u["stripDivider"].SetPosition(16, 80)
			u["stripDivider"].SetSize(worldW, 1)
			u["channelCaption"].SetPosition(16, 90)
			u["lastChannel"].SetPosition(w - 16, 90)
			columns = 2
			chipW = (worldW - 10) // columns
			for index, chip in enumerate(self.channelChips):
				chip.SetPosition(16 + (index % columns) * (chipW + 10), 110 + (index // columns) * 50)
				chip.SetSize(chipW, 42)

	def __PlaceDust(self, W, H):
		import random
		self.dustState = []
		for mote in self.dust:
			size = random.uniform(0.25, 0.6)
			self.dustState.append([random.uniform(W * 0.35, W), random.uniform(0, H), random.uniform(6, 18),
				random.uniform(-14, -4), size, random.uniform(0, 6.28)])
			mote.SetScale(size, size)

	def __UpdateArt(self):
		import math
		art = self.ui.get("art")
		if not art:
			return
		W, H = self.GetWidth(), self.GetHeight()
		# Slow drift: 1.03-1.06 zoom and a few pixels of pan over about 40 seconds.
		phase = self.artTime / 40.0 * 2 * math.pi
		scale = self.artBase * (1.045 + 0.015 * math.sin(phase))
		art.SetScale(scale, scale)
		w, h = self.artSize[0] * scale, self.artSize[1] * scale
		x = (W - w) / 2.0 + math.sin(phase * 0.5) * (w - W) * 0.3
		y = (H - h) / 2.0 + math.cos(phase * 0.5) * (h - H) * 0.3
		art.SetPosition(int(x), int(y))

	# ------------------------------------------------------------------ accounts

	def __LastUsedAccount(self):
		if not self.accounts:
			return -1
		return max(range(len(self.accounts)), key=lambda i: self.accounts[i]["used"])

	def __SelectAccount(self, index):
		if index < 0 or index >= len(self.accounts):
			return
		self.selectedAccount = index
		for i, chip in enumerate(self.chips):
			chip.SetSelected(i == index)
		entry = self.accounts[index]
		self.ui["id"].edit.SetText(entry["id"])
		password = accountstore.Password(entry)
		self.ui["pwd"].edit.SetText(password)
		self.ui["savePassword"].SetChecked(bool(password))
		self.ui["pwd"].edit.SetFocus()

	def __NewAccount(self):
		self.selectedAccount = -1
		for chip in self.chips:
			chip.SetSelected(False)
		self.ui["id"].edit.SetText("")
		self.ui["pwd"].edit.SetText("")
		self.ui["savePassword"].SetChecked(False)
		self.ui["id"].edit.SetFocus()

	def __AskForget(self, index):
		if index < 0 or index >= len(self.accounts):
			return
		dialog = uiCommon.QuestionDialog()
		dialog.SetText(T("LOGIN_V3_FORGET_Q", "Remove %s?") % self.accounts[index]["id"])
		dialog.SetAcceptEvent(lambda i=index: self.__Forget(i))
		dialog.SetCancelEvent(ui.__mem_func__(self.__CloseQuestion))
		dialog.Open()
		self.questionDialog = dialog

	def __CloseQuestion(self):
		if self.questionDialog:
			self.questionDialog.Close()
		self.questionDialog = None

	def __Forget(self, index):
		self.__CloseQuestion()
		if index < 0 or index >= len(self.accounts):
			return
		self.accounts = accountstore.Forget(self.accounts[index]["id"])
		self.__BuildAccountChips()
		self.__Layout()
		self.__NewAccount()

	def __OnSaveAccountChanged(self, checked):
		self.options["saveAccount"] = checked
		accountstore.SaveOptions(self.options)
		if not checked:
			self.ui["savePassword"].SetChecked(False)

	def __OnSavePasswordChanged(self, checked):
		if checked and not self.ui["saveAccount"].checked:
			self.ui["saveAccount"].SetChecked(True)
			self.__OnSaveAccountChanged(True)

	def __OnDirectEnterChanged(self, checked):
		self.options["directEnter"] = checked
		accountstore.SaveOptions(self.options)

	def __TogglePasswordVisible(self):
		self.passwordVisible = not self.passwordVisible
		edit = self.ui["pwd"].edit
		edit.SetSecret(not self.passwordVisible)
		edit.SetSecretMode(not self.passwordVisible)
		self.ui["showPwd"].SetText(T("LOGIN_MODERN_HIDE" if self.passwordVisible else "LOGIN_MODERN_SHOW", ""))
		edit.SetFocus()

	def OnKeyDown(self, key):
		if self.worldSheet and self.worldSheet.IsShow():
			return self.worldSheet.OnKeyDown(key)
		fKeys = (app.DIK_F1, app.DIK_F2, app.DIK_F3, app.DIK_F4)
		if key in fKeys:
			self.__SelectAccount(fKeys.index(key))
			return True
		return False

	# ------------------------------------------------------------------ worlds and channels

	def __Servers(self):
		return serverInfo.REGION_DICT.get(0, {})

	def __Channels(self, serverID):
		return self.__Servers().get(serverID, {}).get("channel", {})

	def __InitialChannel(self):
		servers = serverInfo.REGION_DICT.get(0, {})
		try:
			with open(CHANNEL_FILE, "r") as f:
				tokens = f.read().split()
			serverID, channelID = int(tokens[0]), int(tokens[1])
			if channelID in servers.get(serverID, {}).get("channel", {}):
				return serverID, channelID
		except Exception:
			pass
		serverID = min(servers.keys()) if servers else 1
		channels = servers.get(serverID, {}).get("channel", {})
		return serverID, (min(channels.keys()) if channels else 1)

	def __RecommendedChannel(self, serverID):
		channels = self.__Channels(serverID)
		for wanted in ("NORM", "BUSY"):
			for channelID in sorted(channels.keys()):
				if channels[channelID].get("state") == wanted:
					return channelID
		return -1

	def __ApplyChannel(self, serverID, channelID, save=True):
		channels = self.__Channels(serverID)
		if channelID not in channels:
			return False
		channel = channels[channelID]
		if channel.get("state") == serverInfo.STATE_DICT[3]:
			self.PopupNotifyMessage(localeInfo.CHANNEL_NOTIFY_FULL)
			return False
		changedServer = serverID != self.serverID
		self.serverID, self.channelID = serverID, channelID
		serverName = self.__Servers()[serverID].get("name", "")
		net.SetServerInfo(("%s, %s" % (serverName, channel["name"])).strip())

		try:
			account = serverInfo.REGION_AUTH_SERVER_DICT[0][serverID]
			accountIP, accountPort = account["ip"], account["port"]
		except KeyError:
			accountIP, accountPort = 0, 0
		try:
			mark = serverInfo.MARKADDR_DICT[serverID * 10]
			net.SetMarkServer(mark["ip"], mark["tcp_port"])
			app.SetGuildMarkPath(mark["mark"])
			app.SetGuildSymbolPath(mark["symbol_path"])
		except KeyError:
			pass
		self.stream.SetConnectInfo(channel["ip"], channel["tcp_port"], accountIP, accountPort)
		if hasattr(net, "SendChannelTransfer"):
			self.stream.channelRealm = (0, serverID)
			self.stream.channelID = channelID
		if save:
			try:
				with open(CHANNEL_FILE, "w") as f:
					f.write("%d %d %d" % (serverID, channelID, 0))
			except Exception:
				pass

		if self.ui:
			self.ui["worldName"].SetText(serverName)
			if changedServer:
				self.__BuildChannelChips()
				self.__Layout()
			self.__RefreshChannelChips()
		return True

	def __MarkSilentChannels(self):
		"""The reply lists only running channels: once it has come in, the others are down."""
		self.answeredAt = 0
		for server in self.__Servers().values():
			for channel in server.get("channel", {}).values():
				if (channel["ip"], channel["udp_port"]) not in self.answered:
					channel["state"] = serverInfo.STATE_DICT[0]
		self.__RefreshChannelChips()
		if self.worldSheet:
			self.worldSheet.Refresh()

	def __RequestServerStates(self):
		self.answered, self.answeredAt = set(), 0
		self.lastStateRequest = app.GetTime()
		ServerStateChecker.Initialize()
		for serverID, server in self.__Servers().items():
			for channelID, channel in server.get("channel", {}).items():
				ServerStateChecker.AddChannel(channel["key"], channel["ip"], channel["udp_port"])
		ServerStateChecker.Request()

	def NotifyChannelState(self, addrKey, state):
		# The checker answers per port and reports only the first matching key; worlds that share an
		# address and port are the same channel process, so they all take the state.
		stateName = serverInfo.STATE_DICT.get(state, serverInfo.STATE_NONE)
		source = None
		for server in self.__Servers().values():
			for channel in server.get("channel", {}).values():
				if channel["key"] == addrKey:
					source = (channel["ip"], channel["udp_port"])
		for server in self.__Servers().values():
			for channel in server.get("channel", {}).values():
				if (channel["ip"], channel["udp_port"]) == source:
					channel["state"] = stateName
		self.answered.add(source)
		self.answeredAt = app.GetTime()
		self.__RefreshChannelChips()
		if self.worldSheet:
			self.worldSheet.Refresh()

	def __RefreshChannelChips(self):
		if not self.ui:
			return
		channels = self.__Channels(self.serverID)
		recommended = self.__RecommendedChannel(self.serverID)
		for chip in self.channelChips:
			channel = channels.get(chip.channelID, {})
			chip.SetState(channel.get("state", ""), chip.channelID == recommended)
			chip.SetSelected(chip.channelID == self.channelID)
			chip.SetSize(chip.GetWidth(), chip.GetHeight())
		lastName = T("LOGIN_V3_CHANNEL_NAME", "Channel %d") % self.channelID
		self.ui["lastChannel"].SetText(T("LOGIN_V3_LAST_CHANNEL", "%s") % lastName)
		self.ui["worldName"].SetText(self.__Servers().get(self.serverID, {}).get("name", ""))

	def __OpenWorldSheet(self):
		if not self.worldSheet:
			self.worldSheet = WorldSheet(self)
		self.worldSheet.Open(self.serverID, self.channelID)

	def SelectFromSheet(self, serverID, channelID):
		if self.__ApplyChannel(serverID, channelID):
			self.worldSheet.Close()
			self.ui["pwd"].edit.SetFocus()

	def GetServers(self):
		return self.__Servers()

	def GetRecommendedChannel(self, serverID):
		return self.__RecommendedChannel(serverID)

	# ------------------------------------------------------------------ sign-in

	def __OnClickLoginButton(self):
		id = self.ui["id"].edit.GetText()
		pwd = self.ui["pwd"].edit.GetText()
		if len(id) == 0:
			self.PopupNotifyMessage(localeInfo.LOGIN_INPUT_ID, self.SetIDEditLineFocus)
			return
		if len(pwd) == 0:
			self.PopupNotifyMessage(localeInfo.LOGIN_INPUT_PASSWORD, self.SetPasswordEditLineFocus)
			return

		if self.ui["saveAccount"].checked:
			accountstore.SetPending(id, pwd, self.ui["savePassword"].checked)
		else:
			accountstore.ClearPending()
		entry = None
		index = accountstore.Find(self.accounts, id)
		if index >= 0:
			entry = self.accounts[index]
		# Straight into the last played character: the selection screen picks it and starts.
		if self.options["directEnter"] and entry and entry.get("slot", -1) >= 0:
			self.stream.SetCharacterSlot(entry["slot"])
			self.stream.isAutoSelect = 1
		else:
			self.stream.isAutoSelect = 0
		self.Connect(id, pwd)

	def Connect(self, id, pwd):
		if IsLoginDelay():
			self.connectingDialog = ConnectingDialog()
			self.connectingDialog.Open(GetLoginDelay())
			self.connectingDialog.SAFE_SetTimeOverEvent(self.OnEndCountDown)
			self.connectingDialog.SAFE_SetExitEvent(self.OnPressExitKey)
			self.isNowCountDown = True
		else:
			self.stream.popupWindow.Close()
			self.stream.popupWindow.Open(localeInfo.LOGIN_CONNETING, self.SetPasswordEditLineFocus, localeInfo.UI_CANCEL)
		self.stream.SetLoginInfo(id, pwd)
		self.stream.Connect()

	def SetIDEditLineFocus(self):
		if self.ui.get("id"):
			self.ui["id"].edit.SetFocus()

	def SetPasswordEditLineFocus(self):
		if self.ui.get("pwd"):
			self.ui["pwd"].edit.SetFocus()

	def __OnClickExitButton(self):
		self.stream.SetPhaseWindow(0)

	def __ExitGame(self):
		app.Exit()

	def __DisconnectAndInputPassword(self):
		if self.connectingDialog:
			self.connectingDialog.Close()
		self.connectingDialog = None
		self.SetPasswordEditLineFocus()
		net.Disconnect()

	# ------------------------------------------------------------------ network callbacks

	def __BuildFailureMessages(self):
		keys = {
			"ALREADY": "LOGIN_FAILURE_ALREAY", "NOID": "LOGIN_FAILURE_NOT_EXIST_ID",
			"WRONGPWD": "LOGIN_FAILURE_WRONG_PASSWORD", "FULL": "LOGIN_FAILURE_TOO_MANY_USER",
			"SHUTDOWN": "LOGIN_FAILURE_SHUTDOWN", "REPAIR": "LOGIN_FAILURE_REPAIR_ID",
			"BLOCK": "LOGIN_FAILURE_BLOCK_ID", "BESAMEKEY": "LOGIN_FAILURE_BE_SAME_KEY",
			"NOTAVAIL": "LOGIN_FAILURE_NOT_AVAIL", "NOBILL": "LOGIN_FAILURE_NOBILL",
			"BLKLOGIN": "LOGIN_FAILURE_BLOCK_LOGIN", "WEBBLK": "LOGIN_FAILURE_WEB_BLOCK",
			"BADSCLID": "LOGIN_FAILURE_WRONG_SOCIALID", "AGELIMIT": "LOGIN_FAILURE_SHUTDOWN_TIME",
		}
		self.loginFailureMsgDict = dict((code, getattr(localeInfo, key, key)) for code, key in keys.items())

	def OnEndCountDown(self):
		self.isNowCountDown = False
		self.timeOutMsg = False
		self.OnConnectFailure()

	def OnConnectFailure(self):
		accountstore.ClearPending()
		if self.stream.ReconnectFailure():
			return
		if self.isNowCountDown:
			return
		snd.PlaySound("sound/ui/loginfail.wav")
		if self.connectingDialog:
			self.connectingDialog.Close()
		self.connectingDialog = None
		if app.loggined:
			self.PopupNotifyMessage(localeInfo.LOGIN_CONNECT_FAILURE, self.__ExitGame)
		elif self.timeOutMsg:
			self.PopupNotifyMessage(localeInfo.LOGIN_FAILURE_TIMEOUT, self.SetPasswordEditLineFocus)
		else:
			self.PopupNotifyMessage(localeInfo.LOGIN_CONNECT_FAILURE, self.SetPasswordEditLineFocus)

	def OnHandShake(self):
		if self.stream.ReconnectActive():
			return
		if not IsLoginDelay():
			snd.PlaySound("sound/ui/loginok.wav")
			self.PopupDisplayMessage(localeInfo.LOGIN_CONNECT_SUCCESS)

	def OnLoginStart(self):
		if self.stream.ReconnectActive():
			return
		if not IsLoginDelay():
			self.PopupDisplayMessage(localeInfo.LOGIN_PROCESSING)

	def OnLoginFailure(self, error):
		accountstore.ClearPending()
		if self.stream.ReconnectFailure(fatal=True):
			return
		if self.connectingDialog:
			self.connectingDialog.Close()
		self.connectingDialog = None
		message = self.loginFailureMsgDict.get(error, localeInfo.LOGIN_FAILURE_UNKNOWN + error)
		func = self.loginFailureFuncDict.get(error, self.SetPasswordEditLineFocus)
		if app.loggined:
			self.PopupNotifyMessage(message, self.__ExitGame)
		else:
			self.PopupNotifyMessage(message, func)
		snd.PlaySound("sound/ui/loginfail.wav")

	def SameLogin_OpenUI(self):
		self.stream.popupWindow.Close()
		self.stream.popupWindow.Open(localeInfo.LOGIN_FAILURE_SAMELOGIN, 0, localeInfo.UI_OK)

	def PopupDisplayMessage(self, msg):
		self.stream.popupWindow.Close()
		self.stream.popupWindow.Open(msg)

	def PopupNotifyMessage(self, msg, func=0):
		if not func:
			func = self.EmptyFunc
		self.stream.popupWindow.Close()
		self.stream.popupWindow.Open(msg, func, localeInfo.UI_OK)

	def EmptyFunc(self):
		pass

	def OnPressExitKey(self):
		if self.worldSheet and self.worldSheet.IsShow():
			self.worldSheet.Close()
			return True
		self.stream.popupWindow.Close()
		self.stream.SetPhaseWindow(0)
		return True

	def OnExit(self):
		self.stream.popupWindow.Close()

	def OnUpdate(self):
		ServerStateChecker.Update()
		now = app.GetTime()
		last = getattr(self, "lastUpdate", now)
		self.lastUpdate = now
		step = max(0.0, min(0.1, now - last))
		self.artTime += step
		if not self.ui:
			return
		if now - getattr(self, "lastStateRequest", now) > STATE_REFRESH_SEC:
			self.__RequestServerStates()
		elif getattr(self, "answeredAt", 0) and now - self.answeredAt > 1.0:
			self.__MarkSilentChannels()
		self.__UpdateArt()
		self.__UpdateDust(step)
		if hasattr(app, "IsCapsLockOn"):
			focused = self.ui["pwd"].edit.IsFocus() or self.ui["id"].edit.IsFocus()
			if focused and app.IsCapsLockOn():
				self.ui["caps"].Show()
			else:
				self.ui["caps"].Hide()
		self.ui["id"].SetFocusLook(self.ui["id"].edit.IsFocus())
		self.ui["pwd"].SetFocusLook(self.ui["pwd"].edit.IsFocus())

	def __UpdateDust(self, step):
		import math
		W, H = self.GetWidth(), self.GetHeight()
		for mote, state in zip(self.dust, getattr(self, "dustState", [])):
			state[0] += state[2] * step
			state[1] += state[3] * step
			state[5] += step * 0.8
			if state[1] < -20 or state[0] > W + 20:
				state[0], state[1] = W * 0.35 + (state[5] * 97) % (W * 0.65), H + 10
			mote.SetPosition(int(state[0] + math.sin(state[5]) * 6), int(state[1]))
			mote.SetAlpha(0.35 + 0.35 * math.sin(state[5] * 0.7) ** 2)

	# ------------------------------------------------------------------ news and locale

	def __LoadNews(self):
		"""News cards: locale/<code>/news.txt, one "TAG<tab>DATE<tab>TITLE<tab>TEXT" line each."""
		import pack
		news = []
		try:
			path = app.GetLocalePath() + "/news.txt"
			if pack.Exist(path):
				data = pack.Get(path)
				if isinstance(data, bytes):
					data = data.decode("utf-8", "ignore")
				for line in data.splitlines():
					parts = line.split("\t")
					if len(parts) == 4 and not line.startswith("#"):
						news.append(tuple(part.strip() for part in parts))
		except Exception:
			pass
		return news

	def __OnLocaleChanged(self, newLocaleCode):
		try:
			import os
			if not os.path.exists("config"):
				os.makedirs("config")
			with open("config/locale.cfg", "w") as f:
				f.write(newLocaleCode)
		except Exception as e:
			dbg.TraceError("Failed to save locale.cfg: %s" % str(e))
			return
		if not app.ReloadLocale():
			dbg.TraceError("app.ReloadLocale() failed")
			return
		# Rebuild in the new language; typed text and the chosen account survive.
		idText = self.ui["id"].edit.GetText()
		pwdText = self.ui["pwd"].edit.GetText()
		selected = self.selectedAccount
		self.__BuildFailureMessages()
		self.__Clear()
		self.__Build()
		self.__ApplyChannel(self.serverID, self.channelID, save=False)
		if selected >= 0:
			self.__SelectAccount(selected)
		self.ui["id"].edit.SetText(idText)
		self.ui["pwd"].edit.SetText(pwdText)

	def __LoadLoginInfo(self, loginInfoFileName):
		# Developer auto-login (debug builds only).
		if not debugInfo.IsDebugMode():
			app.loggined = False
			return
		try:
			loginInfo = {}
			exec(compile(open(loginInfoFileName, "rb").read(), loginInfoFileName, "exec"), loginInfo)
		except IOError:
			return
		addr, port = loginInfo.get("addr", ""), loginInfo.get("port", 0)
		if addr and port:
			net.SetMarkServer(addr, port)
			net.SetServerInfo(addr + ":" + str(port))
		self.stream.SetCharacterSlot(loginInfo.get("slot", 0))
		self.stream.SetConnectInfo(addr, port, loginInfo.get("account_addr", addr), loginInfo.get("account_port", port))
		self.stream.isAutoLogin = loginInfo.get("autoLogin", 0)
		self.stream.isAutoSelect = loginInfo.get("autoSelect", 0)
		app.loggined = False
		self.loginInfo = loginInfo
		if self.stream.isAutoLogin:
			self.Connect(loginInfo.get("id", ""), loginInfo.get("pwd", ""))


###############################################################################
# World and channel sheet
###############################################################################

class WorldSheet(ui.Window):
	"""Modal two-step picker: world cards on the left, channel rows on the right."""

	def __init__(self, owner):
		ui.Window.__init__(self)
		self.owner = owner
		self.SetParent(owner)
		self.dim = ui.Bar()   # pickable: clicks outside the panel must not reach the login screen
		self.dim.SetParent(self)
		self.dim.SetColor(C_DIM)
		self.dim.Show()
		self.panel = Frame(self, C_CANVAS, C_EDGE)
		self.corners = Corners(self.panel)
		self.side = Frame(self.panel, 0xFF131D1A, C_EDGE)
		self.step1 = Text(self.side, T("LOGIN_V3_STEP1", "STEP 1"), 24, 24, "small", C_BRASS)
		self.title1 = Text(self.side, T("LOGIN_V3_WORLD_TITLE", "Choose a world"), 24, 42, "title")
		self.note = Text(self.side, T("LOGIN_V3_WORLD_NOTE", ""), 24, 0, "small", C_MUTED)
		self.step2 = Text(self.panel, T("LOGIN_V3_STEP2", "STEP 2"), 0, 24, "small", C_BRASS)
		self.title2 = Text(self.panel, T("LOGIN_V3_CHANNEL_TITLE", "Choose a channel"), 0, 42, "title")
		self.headers = [Text(self.panel, T(key, key), 0, 0, "small", C_MUTED)
			for key in ("LOGIN_V3_COL_CHANNEL", "LOGIN_V3_COL_LOAD", "LOGIN_V3_COL_STATE")]
		self.footRule = Rect(self.panel, 0, 0, 1, 1, C_EDGE)
		self.selectedText = Text(self.panel, "", 0, 0, "body", C_MUTED)
		self.cancel = TextButton(self.panel, T("LOGIN_V3_CANCEL", "Cancel"))
		self.cancel.SetEvent(ui.__mem_func__(self.Close))
		self.accept = TextButton(self.panel, T("LOGIN_V3_USE_CHANNEL", "Use this channel"), primary=True)
		self.accept.SetEvent(ui.__mem_func__(self.__Accept))
		self.serverCards, self.rows = [], []
		self.serverID, self.channelID = 0, 0

	def Destroy(self):
		self.Hide()
		self.owner = None
		self.serverCards, self.rows = [], []

	def Open(self, serverID, channelID):
		self.serverID, self.channelID = serverID, channelID
		self.__BuildServers()
		self.__BuildRows()
		self.Layout()
		self.Show()
		self.SetTop()
		self.SetFocus()

	def Close(self):
		self.Hide()

	def __BuildServers(self):
		for card in self.serverCards:
			card.Hide()
		self.serverCards = []
		recommendedID = min(self.owner.GetServers().keys()) if self.owner.GetServers() else -1
		for serverID, server in sorted(self.owner.GetServers().items()):
			card = Frame(self.side, C_CARD, C_EDGE, clickable=True)
			card.serverID = serverID
			card.name = Text(card, server.get("name", ""), 16, 14, "strong")
			card.desc = Text(card, T("LOGIN_V3_CHANNEL_COUNT", "%d") % len(server.get("channel", {})), 16, 38, "small", C_MUTED)
			card.badge = Text(card, T("LOGIN_V3_RECOMMENDED", "") if serverID == recommendedID else "", 0, 16, "small", C_BRASS)
			card.badge.SetHorizontalAlignRight()
			card.gauge = Gauge(card)
			card.SetEvent(lambda s=serverID: self.__PickServer(s))
			self.serverCards.append(card)

	def __BuildRows(self):
		for row in self.rows:
			row.Hide()
		self.rows = []
		channels = self.owner.GetServers().get(self.serverID, {}).get("channel", {})
		for channelID in sorted(channels.keys()):
			row = Frame(self.panel, C_CARD, C_EDGE, clickable=True)
			row.channelID = channelID
			row.name = Text(row, T("LOGIN_V3_CHANNEL_NAME", "Channel %d") % channelID, 18, 0, "strong")
			row.gauge = Gauge(row)
			row.state = Text(row, "", 0, 0, "bold")
			row.badge = Text(row, T("LOGIN_V3_RECOMMENDED", ""), 0, 0, "small", C_BRASS)
			row.SetEvent(lambda c=channelID: self.__PickChannel(c))
			self.rows.append(row)
		if self.channelID not in channels:
			recommended = self.owner.GetRecommendedChannel(self.serverID)
			self.channelID = recommended if recommended > 0 else (min(channels.keys()) if channels else 0)

	def Layout(self):
		W, H = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		self.SetPosition(0, 0)
		self.SetSize(W, H)
		self.dim.SetSize(W, H)
		pw, ph = min(900, W - 48), min(540, H - 48)
		self.panel.SetPosition((W - pw) // 2, (H - ph) // 2)
		self.panel.SetSize(pw, ph)
		self.corners.Fit(pw, ph, 26)
		sideW = min(300, pw // 3)
		self.side.SetPosition(0, 0)
		self.side.SetSize(sideW, ph)
		y = 92
		for card in self.serverCards:
			card.SetPosition(20, y)
			card.SetSize(sideW - 40, 84)
			card.badge.SetPosition(sideW - 56, 16)
			card.gauge.SetPosition(16, 62)
			card.gauge.SetSize(sideW - 72, 4)
			y += 96
		self.note.SetPosition(24, ph - 40)

		left = sideW + 28
		right = pw - 28
		self.step2.SetPosition(left, 24)
		self.title2.SetPosition(left, 42)
		columns = (left + 16, left + int((right - left) * 0.32), left + int((right - left) * 0.78))
		for header, x in zip(self.headers, columns):
			header.SetPosition(x, 90)
		y = 112
		rowH = 50 if ph < 520 else 54
		for row in self.rows:
			row.SetPosition(left, y)
			row.SetSize(right - left, rowH)
			row.name.SetPosition(18, rowH // 2 - 15)
			row.badge.SetPosition(18, rowH // 2 + 4)
			row.gauge.SetPosition(columns[1] - left, rowH // 2 - 3)
			row.gauge.SetSize(int((right - left) * 0.38), 6)
			row.state.SetPosition(columns[2] - left, rowH // 2 - 9)
			y += rowH + 8
		self.footRule.SetPosition(left, ph - 76)
		self.footRule.SetSize(right - left, 1)
		self.selectedText.SetPosition(left, ph - 50)
		self.accept.SetSize(max(160, self.accept.caption.GetTextSize()[0] + 40), 44)
		self.accept.SetPosition(right - self.accept.GetWidth(), ph - 62)
		self.cancel.SetSize(max(100, self.cancel.caption.GetTextSize()[0] + 32), 44)
		self.cancel.SetPosition(self.accept.GetLocalPosition()[0] - 10 - self.cancel.GetWidth(), ph - 62)
		self.Refresh()

	def Refresh(self):
		if not self.IsShow() and not self.rows:
			return
		servers = self.owner.GetServers()
		for card in self.serverCards:
			card.SetSelected(card.serverID == self.serverID)
			states = [c.get("state") for c in servers.get(card.serverID, {}).get("channel", {}).values()]
			busy = [STATE_LOOK.get(s, STATE_UNKNOWN)[1] for s in states if s in STATE_LOOK]
			card.gauge.SetShare(sum(busy) / len(busy) if busy else 0.0)
		channels = servers.get(self.serverID, {}).get("channel", {})
		recommended = self.owner.GetRecommendedChannel(self.serverID)
		for row in self.rows:
			state = channels.get(row.channelID, {}).get("state", "")
			label, share, color, textColor = STATE_LOOK.get(state, STATE_UNKNOWN)
			row.gauge.SetShare(share, color)
			row.state.SetText(T(label, state))
			row.state.SetPackedFontColor(textColor)
			row.SetEnabled(state not in ("FULL", "...."))
			row.SetSelected(row.channelID == self.channelID)
			rowH = row.GetHeight()
			if row.channelID == recommended:
				row.name.SetPosition(18, rowH // 2 - 15)
				row.badge.Show()
			else:
				row.name.SetPosition(18, rowH // 2 - 9)
				row.badge.Hide()
		name = servers.get(self.serverID, {}).get("name", "")
		channelName = T("LOGIN_V3_CHANNEL_NAME", "Channel %d") % self.channelID
		self.selectedText.SetText(T("LOGIN_V3_SELECTED", "%s") % ("%s  ·  %s" % (name, channelName)))

	def __PickServer(self, serverID):
		if serverID == self.serverID:
			return
		self.serverID = serverID
		self.channelID = 0
		self.__BuildRows()
		self.Layout()

	def __PickChannel(self, channelID):
		self.channelID = channelID
		self.Refresh()

	def __Accept(self):
		if self.owner and self.channelID:
			self.owner.SelectFromSheet(self.serverID, self.channelID)

	def OnKeyDown(self, key):
		if key == app.DIK_RETURN:
			self.__Accept()
			return True
		if key == app.DIK_ESCAPE:
			self.Close()
			return True
		return True

	def OnPressEscapeKey(self):
		self.Close()
		return True

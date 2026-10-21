# -*- coding: utf-8 -*-
"""Yeşim building blocks for screens built in code (login, loading): colours, fonts and simple
widgets drawn from bars and boxes, so they follow docs/design/modern-ui-tokens.json without textures."""

import localeInfo
import snd
import ui
import uiScriptLocale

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
		"display": title + ":44",
	}[kind]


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


def FitText(text, width, fontName):
	try:
		import uimodern
		return uimodern.FitText(text, width, fontName)
	except Exception:
		return text


def Wrap(text, width, fontName):
	"""Splits text into lines that fit width pixels in the given font."""
	measure = ui.TextLine()
	measure.SetFontName(fontName)
	lines, line = [], ""
	for word in text.split():
		candidate = (line + " " + word).strip()
		measure.SetText(candidate)
		if line and measure.GetTextSize()[0] > width:
			lines.append(line)
			line = word
		else:
			line = candidate
	if line:
		lines.append(line)
	return lines


class CoverArt(ui.Window):
	"""Full-screen key art with a slow zoom-and-pan drift and the soft left/bottom shades."""

	PERIOD = 40.0   # seconds for one drift cycle

	def __init__(self, parent, image, leftShade=True, bottomShade=True):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("not_pick")
		self.art = ui.ExpandedImageBox()
		self.art.SetParent(self)
		self.art.AddFlag("not_pick")
		self.art.LoadImage(image)
		self.art.Show()
		# Native size, read before any scaling: a scaled image box reports its scaled size.
		self.size = (max(1, self.art.GetWidth()), max(1, self.art.GetHeight()))
		self.shades = []
		for name, wanted in (("shade_left", leftShade), ("shade_bottom", bottomShade)):
			if wanted:
				shade = ui.ExpandedImageBox()
				shade.SetParent(self)
				shade.AddFlag("not_pick")
				shade.LoadImage(MODERN + name + ".tga")
				shade.Show()
				shade.kind = name
				self.shades.append(shade)
		self.time = 0.0
		self.base = 1.0
		self.Show()

	def Fit(self, width, height):
		self.SetPosition(0, 0)
		self.SetSize(width, height)
		self.base = max(float(width) / self.size[0], float(height) / self.size[1])
		for shade in self.shades:
			if shade.kind == "shade_left":
				shade.SetPosition(0, 0)
				shade.SetScale(float(min(width, 1100)) / 512.0, float(height) / 4.0)
			else:
				shade.SetPosition(0, height - 256)
				shade.SetScale(float(width) / 4.0, 1.0)
		self.Advance(0.0)

	def Advance(self, seconds):
		import math
		self.time += seconds
		width, height = self.GetWidth(), self.GetHeight()
		phase = self.time / self.PERIOD * 2 * math.pi
		scale = self.base * (1.045 + 0.015 * math.sin(phase))
		self.art.SetScale(scale, scale)
		w, h = self.size[0] * scale, self.size[1] * scale
		x = (width - w) / 2.0 + math.sin(phase * 0.5) * (w - width) * 0.3
		y = (height - h) / 2.0 + math.cos(phase * 0.5) * (h - height) * 0.3
		self.art.SetPosition(int(x), int(y))


# Old artwork pieces of the intro layouts that the key art replaces.
LEGACY_SHADES = ("Alpha", "BackdropShade", "Shade")


def ApplyBackdrop(board, image):
	"""Puts our key art (art/<image>, else the login art) into an intro layout's BackGround, scaled to
	cover the screen. The 3D character renderer is a child of BackGround, so it stays shown."""
	import pack
	import wndMgr
	path = MODERN + "art/" + image
	if not pack.Exist(path):
		path = MODERN + "art/login_key.jpg"
	lookup = getattr(board, "GetChild2", None)
	art = lookup("BackGround") if lookup else None
	if not art:
		return False
	art.LoadImage(path)
	# Native size, read before scaling: a scaled image box reports its scaled size.
	imageW, imageH = max(1, art.GetWidth()), max(1, art.GetHeight())
	width, height = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
	scale = max(float(width) / imageW, float(height) / imageH)
	art.SetScale(scale, scale)
	art.SetPosition(int((width - imageW * scale) / 2), int((height - imageH * scale) / 2))
	art.SetAlpha(1.0)
	art.Show()
	for name in LEGACY_SHADES:
		piece = lookup(name)
		if piece:
			piece.Hide()
	return True


class SummonCircle(ui.Window):
	"""Glowing circle on the ground under the character of the selection and creation screens.
	It breathes slowly, flares when a character is chosen (Burst) and sends light motes upward."""

	FEET = (0.5, 0.828)    # feet of the shown character, as a share of the screen
	WIDTH = 0.36           # circle width as a share of the screen width
	TILT = 0.30            # ground perspective: height / width
	MOTES = 10

	def __init__(self, parent):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("not_pick")
		self.circle = ui.ExpandedImageBox()
		self.circle.SetParent(self)
		self.circle.AddFlag("not_pick")
		self.circle.LoadImage(MODERN + "select_circle.tga")
		self.circle.Show()
		self.size = (max(1, self.circle.GetWidth()), max(1, self.circle.GetHeight()))
		self.motes = []
		for index in range(self.MOTES):
			mote = ui.ExpandedImageBox()
			mote.SetParent(self)
			mote.AddFlag("not_pick")
			mote.LoadImage(MODERN + "dust.tga")
			mote.Show()
			self.motes.append([mote, index / float(self.MOTES)])
		self.burst = 0.0
		self.shown = 0.0
		self.presence = 1.0
		self.last = None
		self.Show()

	def Fit(self, width, height, origin=(0, 0)):
		"""origin: local position of the parent (the key art is offset to cover the screen)."""
		self.SetPosition(-origin[0], -origin[1])
		self.SetSize(width, height)
		self.Advance(0.0)

	def Burst(self):
		self.burst = 1.0

	def SetPresence(self, presence):
		"""1 while the chosen character stands at the front; 0 while the carousel turns it there."""
		self.presence = max(0.0, min(1.0, presence))

	def OnUpdate(self):
		import app
		now = app.GetTime()
		step = 0.0 if self.last is None else max(0.0, min(0.1, now - self.last))
		self.last = now
		self.Advance(step)

	def Advance(self, step):
		import math
		import app
		width, height = self.GetWidth(), self.GetHeight()
		if not width:
			return
		self.shown = min(1.0, self.shown + step / 1.2)          # fades in when the screen opens
		self.burst = max(0.0, self.burst - step / 0.9)
		breathe = 0.5 + 0.5 * math.sin(app.GetTime() * 1.6)
		grow = 1.0 + 0.18 * self.burst * self.burst
		w = width * self.WIDTH * grow
		h = w * self.TILT
		cx, cy = width * self.FEET[0], height * self.FEET[1]
		self.circle.SetScale(w / self.size[0], h / self.size[1])
		self.circle.SetPosition(int(cx - w / 2), int(cy - h / 2))
		self.circle.SetAlpha(self.shown * self.presence * min(1.0, 0.55 + 0.25 * breathe + 0.6 * self.burst))
		for state in self.motes:
			mote, phase = state
			phase = (phase + step / (2.8 - 1.4 * self.burst)) % 1.0
			state[1] = phase
			angle = phase * 9.0 + self.motes.index(state) * 2.3
			mx = cx + math.cos(angle) * w * 0.38
			my = cy + math.sin(angle) * h * 0.38 - phase * height * 0.32
			mote.SetScale(0.45, 0.45)
			mote.SetPosition(int(mx), int(my))
			mote.SetAlpha(self.shown * self.presence * (1.0 - phase) * 0.85)

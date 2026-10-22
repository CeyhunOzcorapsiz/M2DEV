# -*- coding: utf-8 -*-
"""Area title shown when the player enters a map: the map name large in the upper middle of the
screen with brass rules, the recommended level (or the floor of a tower) under it. It fades in,
stays a few seconds and fades out. Names come from the same data as the loading poster."""

import app
import ui
import wndMgr

import loadingtipsdata
from uiyesim import *

FADE_IN, HOLD, FADE_OUT = 0.7, 4.0, 1.2
DELAY = 0.6                       # let the first frame of the map settle before the title appears
BAND_H = 112
BAND_SLICES = 32
BAND_EDGE = 16                    # soft top and bottom: an inner band is laid over the outer one


def _WithAlpha(color, alpha):
	return (int(((color >> 24) & 0xFF) * alpha) << 24) | (color & 0xFFFFFF)


class MapNameShower(ui.Window):

	def __init__(self):
		ui.Window.__init__(self, "TOP_MOST")
		self.AddFlag("not_pick")
		self.parts = {}
		self.band = []
		self.startTime = 0.0
		self.alpha = 0.0
		self.Hide()

	def __del__(self):
		ui.Window.__del__(self)

	# Tower floors by local position (the maps are split into floor areas).
	def __GetDevilTowerFloor(self, x, y):
		for floor, (x0, y0, x1, y1) in enumerate((
				(10000, 58000, 25000, 72000), (10000, 35000, 25000, 50000), (10000, 10000, 25000, 25000),
				(35000, 61000, 43500, 70500), (35000, 38000, 43500, 48000), (14000, 14000, 43500, 24500),
				(56000, 60000, 68000, 73000), (56000, 38000, 68000, 49000), (56000, 13000, 68000, 23000)), 1):
			if x0 < x < x1 and y0 < y < y1:
				return floor
		return 0

	def __GetDevilBase(self, x, y):
		for floor, (x0, y0, x1, y1) in enumerate((
				(3000, 4500, 45000, 45000), (54000, 3900, 100000, 46200), (104800, 3500, 145500, 45800),
				(3100, 54100, 56400, 105800), (65000, 54000, 105000, 95500), (117500, 57600, 142000, 81000),
				(5000, 104900, 15000, 122000)), 1):
			if x0 < x < x1 and y0 < y < y1:
				return floor
		return 0

	def __IsTurkish(self):
		try:
			return not app.GetLocalePath().replace("\\", "/").rstrip("/").endswith("/en")
		except:
			return True

	def __Build(self):
		if self.parts:
			return
		for k in range(BAND_SLICES * 4):
			self.band.append(Rect(self, 0, 0, 1, BAND_H, C_CANVAS))
		p = self.parts
		p["kicker"] = Text(self, "", 0, 0, "small", C_BRASS)
		p["title"] = Text(self, "", 0, 0, "display", C_TEXT)
		p["sub"] = Text(self, "", 0, 0, "body", C_MUTED)
		for side in ("ruleLeft", "ruleRight"):
			p[side] = Rect(self, 0, 0, 1, 1, C_BRASS)
		p["markLeft"] = Rect(self, 0, 0, 5, 5, C_BRASS)
		p["markRight"] = Rect(self, 0, 0, 5, 5, C_BRASS)
		for name in ("kicker", "title", "sub"):
			p[name].SetHorizontalAlignCenter()

	def ShowMapName(self, mapName, x, y):
		self.__Build()
		turkish = self.__IsTurkish()
		title = loadingtipsdata.GetMapTitle(mapName, turkish)
		if not title:
			return
		sub = ""
		baseName = mapName.split("/")[-1].lower()
		if baseName == "metin2_map_deviltower1":
			floor = self.__GetDevilTowerFloor(x, y)
		elif baseName == "metin2_map_devilscatacomb":
			floor = self.__GetDevilBase(x, y)
		else:
			floor = 0
		if floor:
			sub = T("AREA_V3_FLOOR", "Floor %d") % floor
		else:
			level = loadingtipsdata.GetMapLevel(mapName)
			if level:
				sub = T("AREA_V3_LEVEL", "Recommended level %s") % level

		p = self.parts
		p["kicker"].SetText(T("AREA_V3_REGION", "REGION"))
		p["title"].SetText(title)
		p["sub"].SetText(sub)
		self.__Layout()
		self.startTime = app.GetTime() + DELAY
		self.alpha = -1.0
		self.__Apply(0.0, 0.0)
		self.Show()

	def __Layout(self):
		p = self.parts
		W, H = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		titleW = p["title"].GetTextSize()[0]
		width = max(420, titleW + 220)
		self.SetSize(width, BAND_H)
		self.SetPosition((W - width) // 2, int(H * 0.17))
		cx = width // 2
		p["kicker"].SetPosition(cx, 10)
		p["title"].SetPosition(cx, 26)
		p["sub"].SetPosition(cx, 82)
		ruleW = max(40, (width - titleW) // 2 - 70)
		p["ruleLeft"].SetPosition(cx - titleW // 2 - 24 - ruleW, 52)
		p["ruleLeft"].SetSize(ruleW, 1)
		p["ruleRight"].SetPosition(cx + titleW // 2 + 24, 52)
		p["ruleRight"].SetSize(ruleW, 1)
		p["markLeft"].SetPosition(cx - titleW // 2 - 24, 50)
		p["markRight"].SetPosition(cx + titleW // 2 + 19, 50)
		# Dark band behind the text, fading out towards both ends.
		slice_w = max(1, (width // 2) // BAND_SLICES + 1)
		self.bandShape = []
		for k in range(BAND_SLICES):
			t = k / float(BAND_SLICES - 1)
			fall = 1.0 - t * t * (3 - 2 * t)
			for layer, (top, height) in enumerate(((0, BAND_H), (BAND_EDGE, BAND_H - 2 * BAND_EDGE))):
				for side in (-1, 1):
					bar = self.band[(k * 2 + layer) * 2 + (side > 0)]
					x = cx + k * slice_w if side > 0 else cx - (k + 1) * slice_w
					bar.SetPosition(x, top)
					bar.SetSize(slice_w, height)
					self.bandShape.append((bar, 0.36 * fall))

	def __Apply(self, alpha, rise):
		p = self.parts
		for bar, strength in getattr(self, "bandShape", ()):
			bar.SetColor(_WithAlpha(0xFF0B110F, alpha * strength))
		p["kicker"].SetPackedFontColor(_WithAlpha(C_BRASS, alpha))
		p["title"].SetPackedFontColor(_WithAlpha(C_TEXT, alpha))
		p["sub"].SetPackedFontColor(_WithAlpha(C_MUTED, alpha))
		for name in ("ruleLeft", "ruleRight", "markLeft", "markRight"):
			p[name].SetColor(_WithAlpha(C_BRASS, alpha * 0.9))
		cx = self.GetWidth() // 2
		p["title"].SetPosition(cx, 26 + int(rise))

	def Update(self):
		if not self.parts:
			return
		elapsed = app.GetTime() - self.startTime
		if elapsed < 0:
			return
		if elapsed < FADE_IN:
			t = elapsed / FADE_IN
			alpha = t * t * (3 - 2 * t)
			rise = 10 * (1.0 - alpha)
		elif elapsed < FADE_IN + HOLD:
			alpha, rise = 1.0, 0.0
		elif elapsed < FADE_IN + HOLD + FADE_OUT:
			t = (elapsed - FADE_IN - HOLD) / FADE_OUT
			alpha, rise = 1.0 - t * t * (3 - 2 * t), 0.0
		else:
			self.Hide()
			return
		if alpha != self.alpha:
			self.alpha = alpha
			self.__Apply(alpha, rise)

	def OnScreenResize(self, width, height, oldW=0, oldH=0):
		if self.parts and self.IsShow():
			self.__Layout()
			self.__Apply(max(0.0, self.alpha), 0.0)

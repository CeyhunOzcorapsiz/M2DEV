# -*- coding: utf-8 -*-
"""Rün Çemberi savaş göstergesi (K29): the six circle runes in ring order above the skill bar.
Each cell shows the signals collected towards its trigger, the internal cooldown as a draining
veil and a flash when the rune fires. Values come from GC 0x0422 (at most 4/s); the cooldown is
interpolated locally between packets. Draw only: the server owns every value."""

import app
import ui
import wndMgr

import runedata
from uiyesim import *

CIRCLE = 6
CELL = 30
GAP = 6
FLASH = 0.35
LEVEL_MAX = 5
SIGNAL_COLOR = {"spark": 0xFFE8B04A, "echo": 0xFF7FD3B6, "essence": 0xFF9ED36A, "shadow": 0xFFA48BD8, "pulse": 0xFFE88A7A}


def Icon(vnum):
	try:
		import item
		item.SelectItem(vnum)
		return item.GetIconImageFileName()
	except Exception:
		return ""


class RuneCell(ui.Window):
	def __init__(self, parent):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("not_pick")
		self.SetSize(CELL, CELL)
		self.edge = Rect(self, 0, 0, CELL, CELL, C_EDGE)
		self.back = Rect(self, 1, 1, CELL - 2, CELL - 2, C_INPUT)
		self.icon = ui.ExpandedImageBox()
		self.icon.SetParent(self)
		self.icon.AddFlag("not_pick")
		self.icon.SetPosition(3, 3)
		self.veil = Rect(self, 1, 1, CELL - 2, 0, 0xA8000000)
		self.flash = Rect(self, 1, 1, CELL - 2, CELL - 2, 0x00FFFFFF)
		self.counter = Text(self, "", 2, CELL - 13, "small", C_TEXT)
		self.rune = 0
		self.cooldownEnd = 0.0
		self.icd = 0
		self.flashEnd = 0.0
		self.Show()

	def SetRune(self, rune, level, counter, cooldown):
		if rune != self.rune:
			self.rune = rune
			path = Icon(runedata.VNUM_BASE + rune) if rune else ""
			if path:
				self.icon.LoadImage(path)
				self.icon.SetScale(24.0 / 32, 24.0 / 32)
				self.icon.Show()
			else:
				self.icon.Hide()
		data = runedata.RUNES.get(rune)
		self.icd = data["icd"] if data else 0
		self.cooldownEnd = app.GetTime() + cooldown / 1000.0 if cooldown else 0.0
		need = data["count"] if data and data["trigger"] == "signal" else 0
		self.counter.SetText("%d/%d" % (counter, need) if need else "")
		if data and data["trigger"] == "signal":
			self.counter.SetPackedFontColor(SIGNAL_COLOR.get(data["need"], C_TEXT))
		self.edge.SetColor(C_BRASS if level >= LEVEL_MAX else C_EDGE)

	def Fire(self):
		self.flashEnd = app.GetTime() + FLASH

	def Tick(self, now):
		left = self.cooldownEnd - now
		share = left * 1000.0 / self.icd if self.icd and left > 0 else 0.0
		self.veil.SetSize(CELL - 2, int((CELL - 2) * max(0.0, min(1.0, share))))
		glow = self.flashEnd - now
		alpha = int(0xB0 * glow / FLASH) if glow > 0 else 0
		self.flash.SetColor((alpha << 24) | 0xF4E2B0)


class RuneHud(ui.Window):
	def __init__(self):
		ui.Window.__init__(self)
		self.AddFlag("float")
		self.AddFlag("not_pick")
		width = CIRCLE * CELL + (CIRCLE - 1) * GAP
		self.SetSize(width, CELL)
		self.links = [Rect(self, i * (CELL + GAP) + CELL, CELL // 2 - 1, GAP, 2, C_EDGE) for i in range(CIRCLE - 1)]
		self.cells = []
		for i in range(CIRCLE):
			cell = RuneCell(self)
			cell.SetPosition(i * (CELL + GAP), 0)
			self.cells.append(cell)
		self.Place()
		self.Hide()

	def Place(self):
		self.SetPosition((wndMgr.GetScreenWidth() - self.GetWidth()) // 2, wndMgr.GetScreenHeight() - 92)

	def Destroy(self):
		self.Hide()
		self.cells = []
		self.links = []

	def SetState(self, slots):
		worn = 0
		for i, cell in enumerate(self.cells):
			rune, level, counter, cooldown = slots[i] if i < len(slots) else (0, 0, 0, 0)
			cell.SetRune(rune, level, counter, cooldown)
			worn += 1 if rune else 0
		# A link lights in the signal colour when one neighbour feeds the other (ring order, 5-0 not drawn).
		for i, link in enumerate(self.links):
			a, b = runedata.RUNES.get(self.cells[i].rune), runedata.RUNES.get(self.cells[i + 1].rune)
			color = C_EDGE
			for src, dst in ((a, b), (b, a)):
				if src and dst and src["emit"] != "none" and src["emit"] == dst["need"]:
					color = SIGNAL_COLOR.get(src["emit"], C_EDGE)
			link.SetColor(color)
		self.Show() if worn else self.Hide()

	def OnFire(self, slot):
		if 0 <= slot < len(self.cells):
			self.cells[slot].Fire()

	def OnUpdate(self):
		now = app.GetTime()
		for cell in self.cells:
			cell.Tick(now)

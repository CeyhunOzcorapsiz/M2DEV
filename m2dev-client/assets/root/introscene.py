# -*- coding: utf-8 -*-
"""Live 3D backdrop for the login, empire, selection and creation screens.

The game's own map is drawn behind the intro panels with a slow camera drift, replacing the
official artwork. It lives in the UI_BOTTOM layer so every intro panel draws over it. The
map is loaded once (WarpTest); entering the game warps to the real map and replaces it.
"""

import math

import app
import background
import grp
import ui
import wndMgr

# Global position (game units) the camera circles, the map is chosen from it by the atlas.
SCENE = {
	"center": (460800, 960000),   # Yongan district
	"radius": 600.0,             # orbit radius around the center
	"distance": 5200.0,          # camera distance from its target
	"pitch": 9.0,                # degrees looking down; low enough to show the horizon
	"height": 350.0,             # target this far above the highest ground around it
	"speed": 2.4,                # degrees of orbit per second
}

__scene = None
# Old artwork in the intro layouts; hidden while the live map is shown.
ARTWORK = ("bg1", "Shade", "BackGround", "BackdropShade", "Alpha")


def Attach(board):
	"""Shows the live map behind an intro screen and hides that screen's artwork. False keeps the art."""
	if not Get().Open():
		return False
	lookup = getattr(board, "GetChild2", None)
	for name in ARTWORK:
		art = lookup(name) if lookup else None
		if not art:
			continue
		# Images become see-through instead of hidden: the 3D character renderer is their child.
		if isinstance(art, ui.ImageBox):
			art.SetAlpha(0.0)
		else:
			art.Hide()
	return True


def Get():
	"""The shared scene window; intro screens show it while they are open."""
	global __scene
	if __scene is None:
		__scene = IntroScene()
	return __scene


class IntroScene(ui.Window):
	def __init__(self):
		ui.Window.__init__(self, "UI_BOTTOM")
		self.AddFlag("not_pick")
		self.SetPosition(0, 0)
		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.loaded = False
		self.mapName = ""
		self.base = (0, 0)
		self.angle = 0.0
		self.lastTime = app.GetTime()

	def __del__(self):
		ui.Window.__del__(self)

	def Open(self):
		# Coming back from the game the background holds the game's map: load the scene again.
		if not self.loaded or background.GetCurrentMapName() != self.mapName:
			self.loaded = False
			self.__Load()
		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.lastTime = app.GetTime()
		self.Show()
		return self.loaded

	def Close(self):
		self.Hide()

	def __Load(self):
		gx, gy = SCENE["center"]
		if not hasattr(background, "Create"):
			return   # older client binary: keep the static artwork
		try:
			background.Destroy()
			background.Create()   # same order the game uses when it warps
			background.WarpTest(gx // 100, gy // 100)
			info = background.GlobalPositionToMapInfo(gx, gy)
		except Exception:
			return
		if not info or not info[0]:
			return
		self.base = (info[1], info[2])
		self.mapName = background.GetCurrentMapName()
		self.loaded = True

	def OnUpdate(self):
		now = app.GetTime()
		self.angle = (self.angle + (now - self.lastTime) * SCENE["speed"]) % 360.0
		self.lastTime = now

	def __ClearHeight(self, x, y):
		"""Target height that keeps the orbiting eye above every hill between it and the target."""
		top = background.GetHeight(x, y)
		reach = SCENE["distance"]
		for step in range(8):
			a = math.radians(step * 45.0)
			for share in (0.35, 0.7, 1.0):
				top = max(top, background.GetHeight(x + math.cos(a) * reach * share, y + math.sin(a) * reach * share))
		return top + SCENE["height"]

	def OnRender(self):
		if not self.loaded:
			return
		gx, gy = SCENE["center"]
		radians = math.radians(self.angle)
		x = gx - self.base[0] + math.cos(radians) * SCENE["radius"]
		y = gy - self.base[1] + math.sin(radians) * SCENE["radius"]
		z = self.__ClearHeight(x, y)
		width, height = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()

		saved = app.GetCamera()   # (distance, pitch, rotation, target height) of the screen's own camera
		grp.ClearDepthBuffer()
		background.RenderCharacterShadowToTexture()   # the terrain samples this; unrendered it turns the ground black
		grp.SetGameRenderState()
		grp.PushState()
		# app.SetCamera keeps the camera's old target (the game loop moves it); set the target here.
		# World y runs opposite to the map's pixel y.
		grp.SetPositionCamera(x, -y, z, SCENE["distance"], SCENE["pitch"], self.angle + 90.0)
		grp.SetPerspective(30.0, float(width) / max(1, height), 100.0, background.GetFarClip())
		background.Update(x, y, z)
		background.RenderSky()
		background.RenderBeforeLensFlare()
		background.RenderCloud()
		background.BeginEnvironment()
		background.Render()
		background.SetBackgroundDirLight()
		background.RenderWater()
		background.RenderEffect()
		background.EndEnvironment()
		background.RenderAfterLensFlare()
		grp.PopState()
		# Selection/creation draw their characters with app.SetCamera, which orbits the current target:
		# give the camera back exactly as the screen left it (target at the origin, same height).
		grp.SetPositionCamera(0.0, 0.0, saved[3], saved[0], saved[1], saved[2])
		grp.SetInterfaceRenderState()

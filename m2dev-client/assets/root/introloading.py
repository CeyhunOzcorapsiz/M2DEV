# -*- coding: utf-8 -*-
import ui
import uiScriptLocale
import net
import app
import dbg
import player
import background
import wndMgr

import localeInfo
import chrmgr
import colorInfo
import constInfo

import playerSettingModule
import stringCommander
import emotion
import loadingtipsdata
from uiyesim import MODERN, C_PANEL, C_EDGE, C_BRASS, C_BRASS_LIGHT, C_MUTED, T, Font, Text, Rect, Frame, FitText, Wrap, CoverArt

####################################
# Fast module preloading
####################################
import uiRefine
import uiToolTip
import uiAttachMetin
import uiPickMoney
import uiChat
import uiMessenger
import uiHelp
import uiWhisper
import uiPointReset
import uiShop
import uiExchange
import uiSystem
import uiOption
import uiRestart
####################################

class LoadingWindow(ui.Window):
	"""Loading poster: region art, the map's name and level band, its common monsters, a tip and a thin
	brass progress line. Built in code (uiyesim) so it follows the screen size."""

	MARGIN = 72

	def __init__(self, stream):
		ui.Window.__init__(self)
		net.SetPhaseWindow(net.PHASE_WINDOW_LOAD, self)

		self.stream = stream
		self.isTurkish = True
		self.parts = {}
		self.progress = 0
		self.mapName = ""
		self.monsters = []
		self.tip = ""
		self.tipLines = []

		self.update = 0
		self.playerX = 0
		self.playerY = 0
		self.loadStepList = []

	def __del__(self):
		net.SetPhaseWindow(net.PHASE_WINDOW_LOAD, 0)
		ui.Window.__del__(self)

	def Open(self):
		try:
			localePath = app.GetLocalePath().replace("\\", "/").rstrip("/")
			self.isTurkish = not localePath.endswith("/en")
		except:
			self.isTurkish = True

		self.tip = loadingtipsdata.GetRandomTip(self.isTurkish)
		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.__Build(loadingtipsdata.GetLoadingBackground())

		# Coordinates set before Open() (e.g. SetTestGamePhase) already name the map.
		if self.playerX or self.playerY:
			self.__UpdateMapInfo(self.playerX, self.playerY)

		self.__SetProgress(0)
		self.Show()

		chrSlot = self.stream.GetCharacterSlot()
		net.SendSelectCharacterPacket(chrSlot)

		app.SetFrameSkip(0)

	def Close(self):
		app.SetFrameSkip(1)
		self.loadStepList = []
		for part in list(self.parts.values()):
			part.Hide()
		self.parts = {}
		self.Hide()

	def OnPressEscapeKey(self):
		app.SetFrameSkip(1)
		self.stream.SetLoginPhase()
		return True

	def OnScreenResize(self, width, height, oldW=0, oldH=0):
		self.SetSize(width, height)
		if self.parts:
			self.__Layout()
		ui.RelayoutTopLevel(oldW or width, oldH or height, width, height, exclude=(self,))

	# ------------------------------------------------------------------ poster

	def __Build(self, image):
		for part in list(self.parts.values()):
			part.Hide()
		self.tipLines = []
		p = self.parts = {}
		p["art"] = CoverArt(self, image)
		p["logo"] = ui.ImageBox()
		p["logo"].SetParent(self)
		p["logo"].AddFlag("not_pick")
		p["logo"].LoadImage(MODERN + "rokin2_logo.tga")
		p["logo"].Show()
		p["brand"] = Text(self, "ROKIN2", 0, 0, "brand", C_BRASS)

		p["kicker"] = Text(self, T("LOADING_V3_ENTERING", "ENTERING"), 0, 0, "small", C_BRASS)
		p["title"] = Text(self, "", 0, 0, "display")
		p["rule"] = Rect(self, 0, 0, 1, 1, C_BRASS)
		p["ruleRight"] = Rect(self, 0, 0, 1, 1, C_BRASS)
		p["ruleMark"] = Rect(self, 0, 0, 8, 8, C_BRASS)
		p["levelCard"] = Frame(self, C_PANEL, C_EDGE)
		p["levelCaption"] = Text(p["levelCard"], T("LOADING_V3_LEVEL", "LEVEL"), 14, 10, "small", C_MUTED)
		p["levelValue"] = Text(p["levelCard"], "", 14, 28, "strong")
		p["monsterCard"] = Frame(self, C_PANEL, C_EDGE)
		p["monsterCaption"] = Text(p["monsterCard"], T("LOADING_V3_MONSTERS", "MONSTERS"), 14, 10, "small", C_MUTED)
		p["monsterValue"] = Text(p["monsterCard"], "", 14, 28, "bold")
		p["monsterCard"].Hide()

		p["tipCard"] = Frame(self, C_PANEL, C_EDGE)
		p["tipCaption"] = Text(p["tipCard"], T("LOADING_V3_TIP", "TIP"), 18, 16, "small", C_BRASS)

		p["step"] = Text(self, "", 0, 0, "body", C_MUTED)
		p["percent"] = Text(self, "", 0, 0, "bold")
		p["percent"].SetHorizontalAlignRight()
		p["track"] = Rect(self, 0, 0, 1, 2, C_EDGE)
		p["fill"] = Rect(self, 0, 0, 1, 2, C_BRASS)
		p["marker"] = Rect(self, 0, 0, 8, 8, C_BRASS_LIGHT)
		p["error"] = Text(self, uiScriptLocale.LOAD_ERROR, 0, 0, "strong", 0xFFE09591)
		p["error"].Hide()
		self.__Layout()

	def __Layout(self):
		p = self.parts
		W, H = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		M = self.MARGIN if W >= 1000 else 36
		p["art"].Fit(W, H)
		p["logo"].SetPosition(M - 12, 22)
		p["brand"].SetPosition(M + 60, 40)

		y = max(130, int(H * 0.24))
		p["kicker"].SetPosition(M, y)
		p["title"].SetPosition(M, y + 22)
		y += 22 + 58
		p["rule"].SetPosition(M, y + 3)
		p["rule"].SetSize(110, 1)
		p["ruleMark"].SetPosition(M + 118, y)
		p["ruleRight"].SetPosition(M + 134, y + 3)
		p["ruleRight"].SetSize(110, 1)
		y += 26
		levelW = 170
		monsterW = max(240, min(420, W - 2 * M - levelW - 12))
		p["levelCard"].SetPosition(M, y)
		p["levelCard"].SetSize(levelW, 56)
		p["monsterCard"].SetPosition(M + levelW + 12, y)
		p["monsterCard"].SetSize(monsterW, 56)
		p["monsterValue"].SetText(FitText(", ".join(self.monsters), monsterW - 28, Font("bold")))

		tipW = min(400, W - 2 * M)
		lines = Wrap(self.tip, tipW - 36, Font("body"))[:3]
		tipH = 44 + 20 * len(lines) + 10
		p["tipCard"].SetPosition(W - M - tipW, H - 96 - tipH)
		p["tipCard"].SetSize(tipW, tipH)
		for line in self.tipLines:
			line.Hide()
		self.tipLines = [Text(p["tipCard"], line, 18, 38 + index * 20, "body") for index, line in enumerate(lines)]

		p["step"].SetPosition(M, H - 74)
		p["percent"].SetPosition(W - M, H - 74)
		p["track"].SetPosition(M, H - 46)
		p["track"].SetSize(W - 2 * M, 2)
		p["error"].SetPosition(M, H - 110)
		self.__SetProgress(self.progress)

	def __SetProgress(self, progress):
		self.progress = progress
		p = self.parts
		if not p:
			return
		W, H = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		M = self.MARGIN if W >= 1000 else 36
		length = int((W - 2 * M) * max(0, min(100, progress)) / 100.0)
		p["fill"].SetPosition(M, H - 46)
		p["fill"].SetSize(max(1, length), 2)
		p["marker"].SetPosition(M + length - 4, H - 49)
		p["percent"].SetText("%d%%" % progress)
		p["step"].SetText(loadingtipsdata.GetStepDescription(progress, self.isTurkish))

	def __UpdateMapInfo(self, playerX, playerY):
		mapName = loadingtipsdata.GetMapNameByPosition(playerX, playerY)
		if not mapName:
			try:
				mapName = background.GetCurrentMapName()
			except:
				mapName = ""
		self.__ShowMap(mapName)

	def __ShowMap(self, mapName):
		if not mapName or not self.parts:
			return
		if mapName != self.mapName:
			image = loadingtipsdata.GetLoadingBackground(mapName)
			if image != loadingtipsdata.GetLoadingBackground(self.mapName):
				self.__Build(image)
			self.mapName = mapName
		p = self.parts
		p["title"].SetText(loadingtipsdata.GetMapTitle(mapName, self.isTurkish))
		level = loadingtipsdata.GetMapLevel(mapName)
		p["levelValue"].SetText(level.replace("-", " - ") if level else "-")
		# Monster names in the spawn data are Turkish only.
		self.monsters = loadingtipsdata.GetMapMonsters(mapName) if self.isTurkish else []
		if self.monsters:
			p["monsterCard"].Show()
		else:
			p["monsterCard"].Hide()
		self.__Layout()

	def DEBUG_LoadData(self, playerX, playerY):
		self.playerX = playerX
		self.playerY = playerY

		self.__RegisterSkill()
		self.__RegisterTitleName()
		self.__RegisterColor()
		self.__InitData()
		self.__LoadMap()
		self.__LoadSound()
		self.__LoadEffect()
		self.__LoadWarrior()
		self.__LoadAssassin()
		self.__LoadSura()
		self.__LoadShaman()
		self.__LoadSkill()
		self.__LoadEnemy()
		self.__LoadNPC()
		self.__StartGame()

	def LoadData(self, playerX, playerY):
		self.playerX = playerX
		self.playerY = playerY

		self.__UpdateMapInfo(playerX, playerY)

		self.__RegisterDungeonMapName()
		self.__RegisterSkill()
		self.__RegisterTitleName()
		self.__RegisterColor()
		self.__RegisterEmotionIcon()

		self.loadStepList = [
			(0, ui.__mem_func__(self.__InitData)),
			(10, ui.__mem_func__(self.__LoadMap)),
			(30, ui.__mem_func__(self.__LoadSound)),
			(40, ui.__mem_func__(self.__LoadEffect)),
			(50, ui.__mem_func__(self.__LoadWarrior)),
			(60, ui.__mem_func__(self.__LoadAssassin)),
			(70, ui.__mem_func__(self.__LoadSura)),
			(80, ui.__mem_func__(self.__LoadShaman)),
			(90, ui.__mem_func__(self.__LoadSkill)),
			(93, ui.__mem_func__(self.__LoadEnemy)),
			(97, ui.__mem_func__(self.__LoadNPC)),

			# GUILD_BUILDING
			(98, ui.__mem_func__(self.__LoadGuildBuilding)),
			# END_OF_GUILD_BUILDING

			(100, ui.__mem_func__(self.__StartGame)),
		]

		self.__SetProgress(0)

	def OnUpdate(self):
		if len(self.loadStepList) > 0:
			(progress, runFunc) = self.loadStepList[0]

			try:
				runFunc()
			except:
				if self.parts:
					self.parts["error"].Show()
				self.loadStepList = []

				import dbg
				dbg.TraceError(" !!! Failed to load game data : STEP [%d]" % (progress))

				app.Exit()
				return

			self.loadStepList.pop(0)

			self.__SetProgress(progress)

			# The map is loaded at step 10: its real name replaces the guess from coordinates.
			if progress == 10:
				try:
					self.__ShowMap(background.GetCurrentMapName())
				except:
					pass

	def __InitData(self):
		playerSettingModule.LoadGameData("INIT")

	def __RegisterDungeonMapName(self):
		background.RegisterDungeonMapName("metin2_map_spiderdungeon")
		background.RegisterDungeonMapName("metin2_map_monkeydungeon")
		background.RegisterDungeonMapName("metin2_map_monkeydungeon_02")
		background.RegisterDungeonMapName("metin2_map_monkeydungeon_03")
		background.RegisterDungeonMapName("metin2_map_deviltower1")

	def __RegisterSkill(self):
		race = net.GetMainActorRace()
		group = net.GetMainActorSkillGroup()
		empire = net.GetMainActorEmpire()

		playerSettingModule.RegisterSkill(race, group, empire)

	def __RegisterTitleName(self):
		for i in range(len(localeInfo.TITLE_NAME_LIST)):
			chrmgr.RegisterTitleName(i, localeInfo.TITLE_NAME_LIST[i])

	def __RegisterColor(self):
		NAME_COLOR_DICT = {
			chrmgr.NAMECOLOR_PC : colorInfo.CHR_NAME_RGB_PC,
			chrmgr.NAMECOLOR_NPC : colorInfo.CHR_NAME_RGB_NPC,
			chrmgr.NAMECOLOR_MOB : colorInfo.CHR_NAME_RGB_MOB,
			chrmgr.NAMECOLOR_PVP : colorInfo.CHR_NAME_RGB_PVP,
			chrmgr.NAMECOLOR_PK : colorInfo.CHR_NAME_RGB_PK,
			chrmgr.NAMECOLOR_PARTY : colorInfo.CHR_NAME_RGB_PARTY,
			chrmgr.NAMECOLOR_WARP : colorInfo.CHR_NAME_RGB_WARP,
			chrmgr.NAMECOLOR_WAYPOINT : colorInfo.CHR_NAME_RGB_WAYPOINT,

			chrmgr.NAMECOLOR_EMPIRE_MOB : colorInfo.CHR_NAME_RGB_EMPIRE_MOB,
			chrmgr.NAMECOLOR_EMPIRE_NPC : colorInfo.CHR_NAME_RGB_EMPIRE_NPC,
			chrmgr.NAMECOLOR_EMPIRE_PC+1 : colorInfo.CHR_NAME_RGB_EMPIRE_PC_A,
			chrmgr.NAMECOLOR_EMPIRE_PC+2 : colorInfo.CHR_NAME_RGB_EMPIRE_PC_B,
			chrmgr.NAMECOLOR_EMPIRE_PC+3 : colorInfo.CHR_NAME_RGB_EMPIRE_PC_C,
		}
		for name, rgb in list(NAME_COLOR_DICT.items()):
			chrmgr.RegisterNameColor(name, rgb[0], rgb[1], rgb[2])

		TITLE_COLOR_DICT = (	colorInfo.TITLE_RGB_GOOD_4,
								colorInfo.TITLE_RGB_GOOD_3,
								colorInfo.TITLE_RGB_GOOD_2,
								colorInfo.TITLE_RGB_GOOD_1,
								colorInfo.TITLE_RGB_NORMAL,
								colorInfo.TITLE_RGB_EVIL_1,
								colorInfo.TITLE_RGB_EVIL_2,
								colorInfo.TITLE_RGB_EVIL_3,
								colorInfo.TITLE_RGB_EVIL_4,	)
		count = 0
		for rgb in TITLE_COLOR_DICT:
			chrmgr.RegisterTitleColor(count, rgb[0], rgb[1], rgb[2])
			count += 1

	def __RegisterEmotionIcon(self):
		emotion.RegisterEmotionIcons()

	def __LoadMap(self):
		net.Warp(self.playerX, self.playerY)

	def __LoadSound(self):
		playerSettingModule.LoadGameData("SOUND")

	def __LoadEffect(self):
		playerSettingModule.LoadGameData("EFFECT")

	def __LoadWarrior(self):
		playerSettingModule.LoadGameData("WARRIOR")

	def __LoadAssassin(self):
		playerSettingModule.LoadGameData("ASSASSIN")

	def __LoadSura(self):
		playerSettingModule.LoadGameData("SURA")

	def __LoadShaman(self):
		playerSettingModule.LoadGameData("SHAMAN")

	def __LoadSkill(self):
		playerSettingModule.LoadGameData("SKILL")

	def __LoadEnemy(self):
		playerSettingModule.LoadGameData("ENEMY")

	def __LoadNPC(self):
		playerSettingModule.LoadGameData("NPC")

	# GUILD_BUILDING
	def __LoadGuildBuilding(self):
		playerSettingModule.LoadGuildBuildingList(localeInfo.GUILD_BUILDING_LIST_TXT)
	# END_OF_GUILD_BUILDING

	def __StartGame(self):
		background.SetViewDistanceSet(background.DISTANCE0, 25600)
		background.SelectViewDistanceNum(background.DISTANCE0)

		app.SetGlobalCenterPosition(self.playerX, self.playerY)

		net.StartGame()

def _ReloadTitleNames():
	for i in range(len(localeInfo.TITLE_NAME_LIST)):
		chrmgr.RegisterTitleName(i, localeInfo.TITLE_NAME_LIST[i])
	chrmgr.RefreshAllPCTextTail()

localeInfo.RegisterReloadCallback(_ReloadTitleNames)

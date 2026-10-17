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

class LoadingWindow(ui.ScriptWindow):
	def __init__(self, stream):
		print("NEW LOADING WINDOW -------------------------------------------------------------------------------")
		ui.Window.__init__(self)
		net.SetPhaseWindow(net.PHASE_WINDOW_LOAD, self)

		self.stream = stream
		self.loadingImage = 0
		self.loadingGage = 0
		self.errMsg = 0
		self.mapNameText = 0
		self.tipTitle = 0
		self.tipText = 0
		self.progressStepText = 0
		self.progressPercentText = 0
		self.isTurkish = True

		self.update = 0
		self.playerX = 0
		self.playerY = 0
		self.loadStepList = []

	def __del__(self):
		print("---------------------------------------------------------------------------- DELETE LOADING WINDOW")
		net.SetPhaseWindow(net.PHASE_WINDOW_LOAD, 0)
		ui.Window.__del__(self)

	def Open(self):
		print("OPEN LOADING WINDOW -------------------------------------------------------------------------------")

		#app.HideCursor()

		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/LoadingWindow.py")
		except:
			import exception
			exception.Abort("LoadingWindow.Open - LoadScriptFile Error")

		try:
			self.loadingImage = self.GetChild("BackGround")
			self.errMsg = self.GetChild("ErrorMessage")
			self.loadingGage = self.GetChild("FullGage")
		except:
			import exception
			exception.Abort("LoadingWindow.Open - GetChild Error")

		self.errMsg.Hide()

		# Modern elements (gracefully optional)
		self.mapNameText = self.GetChild2("MapNameText")
		self.tipTitle = self.GetChild2("TipTitle")
		self.tipText = self.GetChild2("TipText")
		self.progressStepText = self.GetChild2("ProgressStepText")
		self.progressPercentText = self.GetChild2("ProgressPercentText")

		# Determine language
		try:
			localePath = app.GetLocalePath().replace("\\", "/").rstrip("/")
			self.isTurkish = not localePath.endswith("/en")
		except:
			self.isTurkish = True

		# Initialize tips
		if self.tipTitle:
			self.tipTitle.SetText("[ İPUCU ]" if self.isTurkish else "[ TIP ]")
		if self.tipText:
			tip = loadingtipsdata.GetRandomTip(self.isTurkish)
			self.tipText.SetText(tip)

		# Initial background
		imgFileName = loadingtipsdata.GetLoadingBackground()
		try:
			self.loadingImage.LoadImage(imgFileName)
		except:
			print(("LoadingWindow.Open.LoadImage - %s File Load Error" % (imgFileName)))
			self.loadingImage.Hide()

		width = float(wndMgr.GetScreenWidth()) / max(1.0, float(self.loadingImage.GetWidth()))
		height = float(wndMgr.GetScreenHeight()) / max(1.0, float(self.loadingImage.GetHeight()))
		self.loadingImage.SetScale(width, height)

		# If coordinates were set prior to Open() (e.g. SetTestGamePhase), update map info
		if self.playerX or self.playerY:
			self.__UpdateMapInfo(self.playerX, self.playerY)

		self.__SetProgress(0)

		self.Show()

		chrSlot = self.stream.GetCharacterSlot()
		net.SendSelectCharacterPacket(chrSlot)

		app.SetFrameSkip(0)

	def Close(self):
		print("---------------------------------------------------------------------------- CLOSE LOADING WINDOW")

		app.SetFrameSkip(1)

		self.loadStepList = []
		self.loadingImage = 0
		self.loadingGage = 0
		self.errMsg = 0
		self.mapNameText = 0
		self.tipTitle = 0
		self.tipText = 0
		self.progressStepText = 0
		self.progressPercentText = 0
		self.ClearDictionary()
		self.Hide()

	def OnPressEscapeKey(self):
		app.SetFrameSkip(1)
		self.stream.SetLoginPhase()
		return True

	def __SetNext(self, next):
		if next:
			self.update = ui.__mem_func__(next)
		else:
			self.update = 0

	def __SetProgress(self, p):
		if self.loadingGage:
			self.loadingGage.SetPercentage(2 + 98 * p / 100, 100)
		if self.progressPercentText:
			self.progressPercentText.SetText("%d%%" % p)
		if self.progressStepText:
			desc = loadingtipsdata.GetStepDescription(p, self.isTurkish)
			self.progressStepText.SetText(desc)

	def __UpdateMapInfo(self, playerX, playerY):
		mapName = loadingtipsdata.GetMapNameByPosition(playerX, playerY)
		if not mapName:
			try:
				mapName = background.GetCurrentMapName()
			except:
				mapName = ""

		if self.mapNameText and mapName:
			displayName = loadingtipsdata.GetMapDisplayName(mapName, self.isTurkish)
			self.mapNameText.SetText(displayName)

		targetBg = loadingtipsdata.GetLoadingBackground(mapName)
		if targetBg and self.loadingImage:
			try:
				self.loadingImage.LoadImage(targetBg)
				width = float(wndMgr.GetScreenWidth()) / float(self.loadingImage.GetWidth())
				height = float(wndMgr.GetScreenHeight()) / float(self.loadingImage.GetHeight())
				self.loadingImage.SetScale(width, height)
			except:
				pass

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
				self.errMsg.Show()
				self.loadStepList = []

				import dbg
				dbg.TraceError(" !!! Failed to load game data : STEP [%d]" % (progress))

				app.Exit()
				return

			self.loadStepList.pop(0)

			self.__SetProgress(progress)

			# After map is loaded at step 10, re-check map name if not yet displayed
			if progress == 10 and self.mapNameText:
				try:
					currentMap = background.GetCurrentMapName()
					if currentMap:
						displayName = loadingtipsdata.GetMapDisplayName(currentMap, self.isTurkish)
						if displayName:
							self.mapNameText.SetText(displayName)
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

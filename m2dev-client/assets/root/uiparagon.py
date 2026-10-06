# -*- coding: latin-1 -*-
import ui
import uiScriptLocale
import app
import net
import dbg
import snd
import item
import itemConstants
import cw_player
import localeInfo
try:
	import uiToolTip
except:
	import uitooltip as uiToolTip
import uiCommon
import chat
import constInfo
import os



PARAGON_ATTR = (
					(cw_player.PARAGON_POINT0,	"HTH_Value",		"HTH_RealValue",	0.2,		localeInfo.TOOLTIP_CON (0) [:-2]),
					(cw_player.PARAGON_POINT1,	"INT_Value",		"INT_RealValue",	0.2,		localeInfo.TOOLTIP_INT (0) [:-2]),
					(cw_player.PARAGON_POINT2,	"STR_Value",		"STR_RealValue",	0.2,		localeInfo.TOOLTIP_STR (0) [:-2]),
					(cw_player.PARAGON_POINT3,	"DEX_Value",		"DEX_RealValue",	0.2,		localeInfo.TOOLTIP_DEX (0) [:-2]),
					(cw_player.PARAGON_POINT4,	"AW_Value",		"AW_RealValue",	2,		localeInfo.MOUNT_SYSTEM_ATTR2),
					(cw_player.PARAGON_POINT5,	"MK_Value",		"MK_RealValue",	0.1,		localeInfo.TOOLTIP_MAGIC_POWER (0) [:-2]),
					(cw_player.PARAGON_POINT6,	"CRIT_Value",		"CRIT_RealValue",	0.2,		localeInfo.TOOLTIP_APPLY_CRITICAL_PCT (0) [:-4]),
					(cw_player.PARAGON_POINT7,	"DB_Value",		"DB_RealValue",	0.2,		localeInfo.ATTR_BOARD_PENETRATE_PCT),
					(cw_player.PARAGON_POINT8,	"_DEF_Value",		"DEF_RealValue",	2,		localeInfo.TOOLTIP_DEF_GRADE (0) [:-2]),
					(cw_player.PARAGON_POINT9,	"TP_Value",		"TP_RealValue",	50,		localeInfo.TOOLTIP_MAX_HP (0) [:-2]),
					(cw_player.PARAGON_POINT10,	"MDEF_Value",		"MDEF_RealValue",	0.05,	localeInfo.TOOLTIP_RESIST_MONSTER (0) [:-4]),
					(cw_player.PARAGON_POINT11,	"TPR_Value",		"TPR_RealValue",	0.2,		localeInfo.TOOLTIP_HP_REGEN (0) [:-4]),
					(cw_player.PARAGON_POINT12,	"LGS_Value",		"LGS_RealValue",	0.2,		localeInfo.ATTR_BOARD_LIGHT_SPEED),
					(cw_player.PARAGON_POINT13,	"EXP_Value",		"EXP_RealValue",	0.2,		localeInfo.MOUNT_EXP_BONUS),
					(cw_player.PARAGON_POINT14,	"YANG_Value",		"YANG_RealValue",	0.2,		localeInfo.GOLD_BONUS),
					(cw_player.PARAGON_POINT15,	"DROP_Value",		"DROP_RealValue",	0.2,		localeInfo.ITEM_BONUS)
)

class ParagonWindow(ui.ScriptWindow):

	STAT_DESCRIPTION =	{
		0 : localeInfo.STAT_TOOLTIP_CON,
		1 : localeInfo.STAT_TOOLTIP_INT,
		2 : localeInfo.STAT_TOOLTIP_STR,
		3 : localeInfo.STAT_TOOLTIP_DEX,
		4 : localeInfo.STAT_TOOLTIP_AW,
		5 : localeInfo.STAT_TOOLTIP_MK,
		6 : localeInfo.STAT_TOOLTIP_CRIT,
		7 : localeInfo.STAT_TOOLTIP_DB,
		8 : localeInfo.STAT_TOOLTIP_DEF,
		9 : localeInfo.STAT_TOOLTIP_TP,
		10 : localeInfo.STAT_TOOLTIP_MDEF,
		11 : localeInfo.STAT_TOOLTIP_TPR,
		12 : localeInfo.STAT_TOOLTIP_LGS,
		13 : localeInfo.STAT_TOOLTIP_EXP,
		14 : localeInfo.STAT_TOOLTIP_YANG,
		15 : localeInfo.STAT_TOOLTIP_DROP,
	}


	STAT_MINUS_DESCRIPTION = localeInfo.STAT_MINUS_DESCRIPTION

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.state = "BASE"
		self.isLoaded = 0
				
		self.__Initialize()
		self.__LoadWindow()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __Initialize(self):
		self.refreshToolTip = 0

		self.toolTip = None

		self.statusPlusLabel = None
		self.statusPlusValue = None
		self.activeSlot = None
		self.tabDict = None
		self.tabButtonDict = None
		self.pageDict = None
		self.titleBarDict = None
		self.statusPlusButtonDictPage0 = None
		self.statusPlusButtonDictPage1 = None
		self.statusPlusButtonDictPage2 = None
		self.statusPlusButtonDictPage3 = None
		self.statusMinusButtonDict = None	

	def Show(self):
		self.__LoadWindow()

		ui.ScriptWindow.Show(self)

	def __LoadScript(self, fileName):
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self, fileName)	
		
	def __BindObject(self):
		self.toolTip = uiToolTip.ToolTip()

		self.statusPlusLabel = self.GetChild("Status_Plus_Label")

		self.tabDict = {
			"BASE"	: self.GetChild("Tab_01"),
			"OFFENSIVE"		: self.GetChild("Tab_02"),
			"DEFENSIVE"	: self.GetChild("Tab_03"),
			"SPECIAL"		: self.GetChild("Tab_04"),
		}

		self.tabButtonDict = {
			"BASE"	: self.GetChild("Tab_Button_01"),
			"OFFENSIVE"		: self.GetChild("Tab_Button_02"),
			"DEFENSIVE"	: self.GetChild("Tab_Button_03"),
			"SPECIAL"		: self.GetChild("Tab_Button_04")
		}

		self.pageDict = {
			"BASE"	: self.GetChild("Base_Page"),
			"OFFENSIVE"		: self.GetChild("Offensive_Page"),
			"DEFENSIVE"	: self.GetChild("Defensive_Page"),
			"SPECIAL"		: self.GetChild("Special_Page")
		}

		self.titleBarDict = {
			"BASE"	: self.GetChild("Base_TitleBar"),
			"OFFENSIVE"		: self.GetChild("Offensive_TitleBar"),
			"DEFENSIVE"	: self.GetChild("Defensive_TitleBar"),
			"SPECIAL"		: self.GetChild("Special_TitleBar")
		}

		self.statusPlusButtonDictPage0 = {
			0		: self.GetChild("HTH_Plus"),
			1		: self.GetChild("INT_Plus"),
			2		: self.GetChild("STR_Plus"),
			3		: self.GetChild("DEX_Plus"),
		}
		
		self.statusPlusButtonDictPage1 = {
			4		: self.GetChild("AW_Plus"),
			5		: self.GetChild("MK_Plus"),
			6		: self.GetChild("CRIT_Plus"),
			7		: self.GetChild("DB_Plus"),
		}
		
		self.statusPlusButtonDictPage2 = {
			8		: self.GetChild("_DEF_Plus"),
			9		: self.GetChild("TP_Plus"),
			10		: self.GetChild("MDEF_Plus"),
			11		: self.GetChild("TPR_Plus"),
		}
		
		self.statusPlusButtonDictPage3 = {
			12		: self.GetChild("LGS_Plus"),
			13		: self.GetChild("EXP_Plus"),
			14		: self.GetChild("YANG_Plus"),
			15		: self.GetChild("DROP_Plus"),
		}

		self.statusMinusButtonDict = {
			0		: self.GetChild("HTH_Minus"),
			1		: self.GetChild("INT_Minus"),
			2		: self.GetChild("STR_Minus"),
			3		: self.GetChild("DEX_Minus"),
			4		: self.GetChild("AW_Minus"),
			5		: self.GetChild("MK_Minus"),
			6		: self.GetChild("CRIT_Minus"),
			7		: self.GetChild("DB_Minus"),
			8		: self.GetChild("_DEF_Minus"),
			9		: self.GetChild("TP_Minus"),
			10		: self.GetChild("MDEF_Minus"),
			11		: self.GetChild("TPR_Minus"),
			12		: self.GetChild("LGS_Minus"),
			13		: self.GetChild("EXP_Minus"),
			14		: self.GetChild("YANG_Minus"),
			15		: self.GetChild("DROP_Minus"),
		}

	def __BindEvent(self):
		self.BuildListDialog = BuildListDialog()
		for (tabKey, tabButton) in self.tabButtonDict.items():
			tabButton.SetEvent(ui.__mem_func__(self.__OnClickTabButton), tabKey)

		for (statusPlusKey, statusPlusButton) in self.statusPlusButtonDictPage0.items():
			statusPlusButton.SAFE_SetEvent(self.__OnClickStatusPlusButton, statusPlusKey)
			statusPlusButton.ShowToolTip = lambda arg=statusPlusKey: self.__OverInStatButton(arg)
			statusPlusButton.HideToolTip = lambda arg=statusPlusKey: self.__OverOutStatButton()
		
		for (statusPlusKey, statusPlusButton) in self.statusPlusButtonDictPage1.items():
			statusPlusButton.SAFE_SetEvent(self.__OnClickStatusPlusButton, statusPlusKey)
			statusPlusButton.ShowToolTip = lambda arg=statusPlusKey: self.__OverInStatButton(arg)
			statusPlusButton.HideToolTip = lambda arg=statusPlusKey: self.__OverOutStatButton()
			
		for (statusPlusKey, statusPlusButton) in self.statusPlusButtonDictPage2.items():
			statusPlusButton.SAFE_SetEvent(self.__OnClickStatusPlusButton, statusPlusKey)
			statusPlusButton.ShowToolTip = lambda arg=statusPlusKey: self.__OverInStatButton(arg)
			statusPlusButton.HideToolTip = lambda arg=statusPlusKey: self.__OverOutStatButton()
		
		for (statusPlusKey, statusPlusButton) in self.statusPlusButtonDictPage3.items():
			statusPlusButton.SAFE_SetEvent(self.__OnClickStatusPlusButton, statusPlusKey)
			statusPlusButton.ShowToolTip = lambda arg=statusPlusKey: self.__OverInStatButton(arg)
			statusPlusButton.HideToolTip = lambda arg=statusPlusKey: self.__OverOutStatButton()
						
		for (statusMinusKey, statusMinusButton) in self.statusMinusButtonDict.items():
			statusMinusButton.SAFE_SetEvent(self.__OnClickStatusMinusButton, statusMinusKey)
			statusMinusButton.ShowToolTip = lambda arg=statusMinusKey: self.__OverInStatMinusButton(arg)
			statusMinusButton.HideToolTip = lambda arg=statusMinusKey: self.__OverOutStatMinusButton()
			
		
		self.GetChild("load_build").SetEvent(ui.__mem_func__(self.LoadBuild))
		self.GetChild("save_build").SetEvent(ui.__mem_func__(self.OnPressSaveBuildButton))
		

		for titleBarValue in self.titleBarDict.itervalues():
			titleBarValue.SetCloseEvent(ui.__mem_func__(self.Hide))


	def __LoadWindow(self):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			if localeInfo.IsARABIC() or localeInfo.IsVIETNAM() or localeInfo.IsJAPAN():
				self.__LoadScript(uiScriptLocale.LOCALE_UISCRIPT_PATH + "paragonwindow.py")
			else:
				self.__LoadScript("UIScript/paragonwindow.py")
				
			self.__BindObject()
			self.__BindEvent()
		except:
			import exception
			exception.Abort("ParagonWindow.__LoadWindow")

		self.SetState("BASE")

	def Destroy(self):
		self.ClearDictionary()
		self.saveBuildBoard = None
		self.BuildListDialog = None

		self.__Initialize()

	def Close(self):
		self.Hide()

	def __OnClickStatusPlusButton(self, statusKey):
		try:
			amount = 1
			if app.IsPressed(app.DIK_LSHIFT):
				amount = 10
			net.SendChatPacket("/upgrade_paragon_point %s %s" %(str(statusKey),str(amount)))
		except KeyError, msg:
			dbg.TraceError("ParagonWindow.__OnClickStatusPlusButton KeyError: %s", msg)

	def __OnClickStatusMinusButton(self, statusKey):
		try:
			amount = 1
			if app.IsPressed(app.DIK_LSHIFT):
				amount = 10
			net.SendChatPacket("/reset_paragon_point %s %s" %(str(statusKey),str(amount)))
		except KeyError, msg:
			dbg.TraceError("CharacterWindow.__OnClickStatusMinusButton KeyError: %s", msg)


	def __OnClickTabButton(self, stateKey):
		self.SetState(stateKey)

	def SetState(self, stateKey):
		
		self.state = stateKey

		for (tabKey, tabButton) in self.tabButtonDict.items():
			if stateKey!=tabKey:
				tabButton.SetUp()

		for tabValue in self.tabDict.itervalues():
			tabValue.Hide()

		for pageValue in self.pageDict.itervalues():
			pageValue.Hide()

		for titleBarValue in self.titleBarDict.itervalues():
			titleBarValue.Hide()

		self.titleBarDict[stateKey].Show()
		self.tabDict[stateKey].Show()
		self.pageDict[stateKey].Show()
		

	def GetState(self):
		return self.state

	
	def RefreshStatus(self):
		if self.isLoaded==0:
			return

		

		try:
			self.GetChild("ParagonSkillPoint0").SetText(str(cw_player.GetStatus(cw_player.PARAGON_SKILL_POINT0)))
			self.GetChild("ParagonSkillPoint1").SetText(str(cw_player.GetStatus(cw_player.PARAGON_SKILL_POINT1)))
			self.GetChild("ParagonSkillPoint2").SetText(str(cw_player.GetStatus(cw_player.PARAGON_SKILL_POINT2)))
			self.GetChild("ParagonSkillPoint3").SetText(str(cw_player.GetStatus(cw_player.PARAGON_SKILL_POINT3)))

			(attrIndex, attrType, refineGrade) = cw_player.GetRune(84508)
			alternativePoints = 1000
			if not attrIndex:
				(attrIndex, attrType, refineGrade) = cw_player.GetRune(84718)
				if attrIndex:
					alternativePoints += itemConstants.GetAntiqueRuneAttrValue(84718, refineGrade)

			i = 1
			for t in PARAGON_ATTR:
				points = cw_player.GetStatus(t[0])
				self.GetChild(t[1]).SetText(str(points))

				if attrIndex and attrIndex == i:
					points -= min(points, alternativePoints)

				self.GetChild(t[2]).SetText(str(int(points * t[3])))

				i += 1

		except:
			#import exception
			#exception.Abort("CharacterWindow.RefreshStatus.BindObject")
			## °ÔÀÓÀÌ Æ¨°Ü ¹ö¸²
			pass

		self.__RefreshStatusPlusButtonList()
		self.__RefreshStatusMinusButtonList()

		if self.refreshToolTip:
			self.refreshToolTip()

	def __RefreshStatusPlusButtonList(self):
		if self.isLoaded==0:
			return

		if cw_player.GetStatus(cw_player.PARAGON_SKILL_POINT0)>0:
			self.ShowStatusPlusButtonList(0)
		else:
			self.HideStatusPlusButtonList(0)
			
		if cw_player.GetStatus(cw_player.PARAGON_SKILL_POINT1)>0:
			self.ShowStatusPlusButtonList(1)
		else:
			self.HideStatusPlusButtonList(1)

		if cw_player.GetStatus(cw_player.PARAGON_SKILL_POINT2)>0:
			self.ShowStatusPlusButtonList(2)
		else:
			self.HideStatusPlusButtonList(2)

		if cw_player.GetStatus(cw_player.PARAGON_SKILL_POINT3)>0:
			self.ShowStatusPlusButtonList(3)
		else:
			self.HideStatusPlusButtonList(3)
	
			

	def __RefreshStatusMinusButtonList(self):
		if self.isLoaded==0:
			return

		statusMinusPoint=cw_player.GetStatus(cw_player.PARAGON_RESET_POINT)

		if statusMinusPoint>0:
			self.__ShowStatusMinusButtonList()
		else:
			self.__HideStatusMinusButtonList()

	
	def __ShowStatusMinusButtonList(self):
		for (stateMinusKey, statusMinusButton) in self.statusMinusButtonDict.items():
			statusMinusButton.Show()

	def __HideStatusMinusButtonList(self):
		for (stateMinusKey, statusMinusButton) in self.statusMinusButtonDict.items():
			statusMinusButton.Hide()

	def ShowStatusPlusButtonList(self,page):
		if page == 0:
			for (statePlusKey, statusPlusButton) in self.statusPlusButtonDictPage0.items():
				statusPlusButton.Show()
		elif page == 1:
			for (statePlusKey, statusPlusButton) in self.statusPlusButtonDictPage1.items():
				statusPlusButton.Show()
		elif page == 2:
			for (statePlusKey, statusPlusButton) in self.statusPlusButtonDictPage2.items():
				statusPlusButton.Show()
		elif page == 3:
			for (statePlusKey, statusPlusButton) in self.statusPlusButtonDictPage3.items():
				statusPlusButton.Show()

	def HideStatusPlusButtonList(self,page):
		if page == 0:
			for (statePlusKey, statusPlusButton) in self.statusPlusButtonDictPage0.items():
				statusPlusButton.Hide()
		elif page == 1:
			for (statePlusKey, statusPlusButton) in self.statusPlusButtonDictPage1.items():
				statusPlusButton.Hide()
		elif page == 2:
			for (statePlusKey, statusPlusButton) in self.statusPlusButtonDictPage2.items():
				statusPlusButton.Hide()
		elif page == 3:
			for (statePlusKey, statusPlusButton) in self.statusPlusButtonDictPage3.items():
				statusPlusButton.Hide()

	def __OverInStatMinusButton(self, stat):
		try:
			self.__ShowStatToolTip(self.STAT_DESCRIPTION[stat])
		except KeyError:
			pass

	def __OverOutStatMinusButton(self):
		self.__HideStatToolTip()

	def __OverInStatButton(self, stat):	
		try:
			self.__ShowStatToolTip(self.STAT_DESCRIPTION[stat])
		except KeyError:
			pass

	def __OverOutStatButton(self):
		self.__HideStatToolTip()

	def __ShowStatToolTip(self, statDesc):
		self.toolTip.ClearToolTip()
		self.toolTip.AppendTextLine(statDesc)
		self.toolTip.Show()

	def __HideStatToolTip(self):
		self.toolTip.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return TRUE
		
	def LoadBuild(self):
		if not os.path.exists('settings/builds.cw'):
			data=file('settings/builds.cw','w+')
			data.close()
		import chat
		self.BuildListDialog.Open()
		
	def OnPressSaveBuildButton(self):
		saveBuildBoard = uiCommon.InputDialog()
		saveBuildBoard.SetTitle(localeInfo.BUILD_SAVE_BOARD_NAME)
		saveBuildBoard.SetAcceptEvent(ui.__mem_func__(self.OnSaveBuild))
		saveBuildBoard.SetCancelEvent(ui.__mem_func__(self.OnCancelSaveBuild))
		saveBuildBoard.Open()
		self.saveBuildBoard = saveBuildBoard
		
	def OnCancelSaveBuild(self):
		self.saveBuildBoard.Close()
		self.saveBuildBoard = None
		return TRUE
		
	def OnSaveBuild(self):
		name = self.saveBuildBoard.GetText()
		
		if name:
			sL = [cw_player.PARAGON_POINT0,cw_player.PARAGON_POINT1,cw_player.PARAGON_POINT2,cw_player.PARAGON_POINT3,cw_player.PARAGON_POINT4,
						cw_player.PARAGON_POINT5,cw_player.PARAGON_POINT6,cw_player.PARAGON_POINT7,cw_player.PARAGON_POINT8,cw_player.PARAGON_POINT9,
						cw_player.PARAGON_POINT10,cw_player.PARAGON_POINT11,cw_player.PARAGON_POINT12,cw_player.PARAGON_POINT13,cw_player.PARAGON_POINT14,
						cw_player.PARAGON_POINT15]
			g = cw_player.GetStatus
			with open('settings/builds.cw', 'ab') as file:
				file.write('%s:%d:%d:%d:%d:%d:%d:%d:%d:%d:%d:%d:%d:%d:%d:%d:%d:\n' % (name,g(sL[0]),g(sL[1]),g(sL[2]),g(sL[3]),g(sL[4]),g(sL[5]),g(sL[6]),g(sL[7]),g(sL[8]),g(sL[9]),g(sL[10]),g(sL[11]),g(sL[12]),g(sL[13]),g(sL[14]),g(sL[15])))
			chat.AppendChat(chat.CHAT_TYPE_INFO,localeInfo.BUILD_SAVE_SAVED)
			if self.BuildListDialog.IsShow():
				self.BuildListDialog.RefreshBuildList()
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO,localeInfo.BUILD_SAVE_CANT_SAVE)
		self.saveBuildBoard.Close()
		self.saveBuildBoard = None
		return TRUE
		

class BuildListDialog(ui.ScriptWindow):
	def __init__(self):
		print("NEW TITLE LIST WINDOW   ----------------------------------------------------------------------------")
		ui.ScriptWindow.__init__(self)

		self.buildListBox = None
		self.selectEvent=None
		self.isLoaded=0

	def __del__(self):
		ui.ScriptWindow.__del__(self)
		print("---------------------------------------------------------------------------- DELETE TITLE LIST WINDOW")

	def Show(self):
		if self.isLoaded==0:
			self.isLoaded=1

			self.__Load()

		ui.ScriptWindow.Show(self)

	def Open(self):
		self.Show()
		self.SetCenterPosition()
		self.SetTop()
		self.RefreshBuildList()

	def Close(self):
		self.popupDialog.Hide()
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return TRUE

	def SAFE_SetSelectEvent(self, event):
		self.selectEvent=ui.__mem_func__(event)

	def __CreateBuildListBox(self):
		self.buildListBox=ui.ListBoxEx()
		self.buildListBox.SetParent(self)
		self.buildListBox.SetPosition(15, 50)
		self.buildListBox.Show()
		return self.buildListBox

	def __Load(self):
		import uiUploadMark
		self.popupDialog=uiUploadMark.PopupDialog(self)

		try:
			pyScrLoader = ui.PythonScriptLoader()
			if localeInfo.IsVIETNAM():
				pyScrLoader.LoadScriptFile(self, uiScriptLocale.LOCALE_UISCRIPT_PATH + "buildlistwindow.py")
			else:
				pyScrLoader.LoadScriptFile(self, "UIScript/buildlistwindow.py")
		except:
			import exception
			exception.Abort("BuildList.__Load")

		try:
			self.buildListBox=self.__CreateBuildListBox()
			self.buildListBox.SetScrollBar(self.GetChild("ScrollBar"))

			self.popupText = self.popupDialog.GetChild("message")
			self.popupDialog.GetChild("accept").SetEvent(ui.__mem_func__(self.popupDialog.Hide))

			self.board=self.GetChild("board")
			self.loadButton=self.GetChild("load")
			self.deleteButton=self.GetChild("delete")
			self.shareButton=self.GetChild("share")

		except:
			import exception
			exception.Abort("BuildList.__Bind")

		self.loadButton.SetEvent(ui.__mem_func__(self.__LoadBuild))
		self.deleteButton.SetEvent(ui.__mem_func__(self.__DeleteBuild))
		self.shareButton.SetEvent(ui.__mem_func__(self.__ShareBuild))
		self.board.SetCloseEvent(ui.__mem_func__(self.__OnCancel))
		self.UpdateRect()
		self.RefreshBuildList()
		

	def __PopupMessage(self, msg):
		self.popupDialog.Open(msg)

	def __ShareBuild(self):
		import ime
		selItem=self.buildListBox.GetSelectedItem()
		if selItem:
			with open('settings/builds.cw') as fp:
				for i, line in enumerate(fp):
					if i == selItem.GetValue():
						line = line.split(":")
						link = 'build:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s' % (line[0],line[1],line[2],line[3],line[4],line[5],line[6],line[7],line[8],line[9],line[10],line[11],line[12],line[13],line[14],line[15],line[16])	
						ime.PasteString("|cfff1e6c0|H%s|h[%s's Build (%s)]|h|r" % (link,cw_player.GetName(),line[0]))
						break
		else:
			self.__PopupMessage(localeInfo.BUILD_LIST_SELECT_ERROR)
			
	def __LoadBuild(self):
		selItem=self.buildListBox.GetSelectedItem()
		if selItem:
			with open('settings/builds.cw') as fp:
				for i, line in enumerate(fp):
					if i == selItem.GetValue():
						line = line.split(":")
						for i in xrange(len(line)-3):
							net.SendChatPacket("/upgrade_paragon_point %d %s 0" % (i,line[i+1]))
						net.SendChatPacket("/upgrade_paragon_point 15 %s 1" % (line[16]))
						chat.AppendChat(chat.CHAT_TYPE_INFO,localeInfo.BUILD_LOAD_LOADED)
						break
				
		else:
			self.__PopupMessage(localeInfo.BUILD_LIST_SELECT_ERROR)

	def __DeleteBuild(self):
		if not os.path.exists('settings/builds.cw'):
			data=file('settings/builds.cw','w+')
			data.close()
		selItem=self.buildListBox.GetSelectedItem()
		if selItem:
			with open('settings/builds.cw') as fp:
				for i, line in enumerate(fp):
					if i != selItem.GetValue():
						line = line.split(":")
						with open('settings/builds_new.cw', 'ab') as file:
							file.write('%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:\n' % (line[0],line[1],line[2],line[3],line[4],line[5],line[6],line[7],line[8],line[9],line[10],line[11],line[12],line[13],line[14],line[15],line[16]))
			
			if os.path.exists('settings/builds.cw'):
				os.remove('settings/builds.cw')		
				if os.path.exists('settings/builds_new.cw'):	
					os.rename('settings/builds_new.cw', 'settings/builds.cw')	
			self.RefreshBuildList()
		else:
			self.__PopupMessage(localeInfo.BUILD_LIST_SELECT_ERROR)
			
	def __OnCancel(self):
		self.Hide()

	def RefreshBuildList(self):
		self.__ClearBuildList()
		self.__AppendBuildList()

	def __ClearBuildList(self):
		self.buildListBox.RemoveAllItems()

	def __AppendBuildList(self):
		if not os.path.exists('settings/builds.cw'):
			data=file('settings/builds.cw','w+')
			data.close()
		with open('settings/builds.cw') as f:
			content = f.readlines()
			content = [x.strip() for x in content] 
		
		for i in xrange(len(content)):
			buildName = content[i].split(":")
			self.buildListBox.AppendItem(BuildListItem(buildName[0],i))
			
class BuildListItem(ui.ListBoxEx.Item):
	def __init__(self, build_name, position):
		ui.ListBoxEx.Item.__init__(self)
		self.textLine=self.__CreateTextLine(build_name, position)

	def __del__(self):
		ui.ListBoxEx.Item.__del__(self)

	def GetValue(self):
		return self.textLine.GetValue()

	def SetSize(self, width, height):
		ui.ListBoxEx.Item.SetSize(self, 20 + 6*len(self.textLine.GetText()) + 4, height)

	def __CreateTextLine(self, build_name, position):
		textLine=ui.TextLine()
		textLine.SetParent(self)
		textLine.SetPosition(20, 0)
		textLine.SetText(build_name)
		textLine.SetValue(position)
		textLine.SetPackedFontColor(0xffFFFFFF)
		textLine.Show()
		return textLine
		
class ShareWindow(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.state = "BASE"
		self.isLoaded = 0
		self.attr = "empty:empty:0:0:0:0:0:0:0:0:0:0:0:0:0:0:0:0"		
		# self.attr = attr		
		self.__Initialize()
		self.__LoadWindow(self.attr)

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __Initialize(self):
		self.refreshToolTip = 0

		self.toolTip = None

		self.activeSlot = None
		self.tabDict = None
		self.tabButtonDict = None
		self.pageDict = None
		self.titleBarDict = None
		self.BuildListDialog = None

	def __LoadScript(self, fileName):
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self, fileName)	
		
	def __BindObject(self):
		self.toolTip = uiToolTip.ToolTip()

		self.tabDict = {
			"BASE"	: self.GetChild("Tab_01"),
			"OFFENSIVE"		: self.GetChild("Tab_02"),
			"DEFENSIVE"	: self.GetChild("Tab_03"),
			"SPECIAL"		: self.GetChild("Tab_04"),
		}

		self.tabButtonDict = {
			"BASE"	: self.GetChild("Tab_Button_01"),
			"OFFENSIVE"		: self.GetChild("Tab_Button_02"),
			"DEFENSIVE"	: self.GetChild("Tab_Button_03"),
			"SPECIAL"		: self.GetChild("Tab_Button_04")
		}

		self.pageDict = {
			"BASE"	: self.GetChild("Base_Page"),
			"OFFENSIVE"		: self.GetChild("Offensive_Page"),
			"DEFENSIVE"	: self.GetChild("Defensive_Page"),
			"SPECIAL"		: self.GetChild("Special_Page")
		}

		self.titleBarDict = {
			"BASE"	: self.GetChild("Base_TitleBar"),
			"OFFENSIVE"		: self.GetChild("Offensive_TitleBar"),
			"DEFENSIVE"	: self.GetChild("Defensive_TitleBar"),
			"SPECIAL"		: self.GetChild("Special_TitleBar")
		}


	def __BindEvent(self,attr):
		self.attr = attr.split(":")
		for (tabKey, tabButton) in self.tabButtonDict.items():
			tabButton.SetEvent(ui.__mem_func__(self.__OnClickTabButton), tabKey)			
		
		self.GetChild("load_build").Hide()
		self.GetChild("save_build").SetEvent(ui.__mem_func__(self.OnPressSaveBuildButton))
		self.GetChild("HTH_Value").SetText(self.attr[2])
		self.GetChild("INT_Value").SetText(self.attr[3])
		self.GetChild("STR_Value").SetText(self.attr[4])
		self.GetChild("DEX_Value").SetText(self.attr[5])
		self.GetChild("AW_Value").SetText(self.attr[6])
		self.GetChild("MK_Value").SetText(self.attr[7])
		self.GetChild("CRIT_Value").SetText(self.attr[8])
		self.GetChild("DB_Value").SetText(self.attr[9])
		self.GetChild("_DEF_Value").SetText(self.attr[10])
		self.GetChild("TP_Value").SetText(self.attr[11])
		self.GetChild("MDEF_Value").SetText(self.attr[12])
		self.GetChild("TPR_Value").SetText(self.attr[13])
		self.GetChild("LGS_Value").SetText(self.attr[14])
		self.GetChild("EXP_Value").SetText(self.attr[15])
		self.GetChild("YANG_Value").SetText(self.attr[16])
		self.GetChild("DROP_Value").SetText(self.attr[17])
		self.GetChild("HTH_RealValue").SetText(str(int(int(self.attr[2])*0.2)))
		self.GetChild("INT_RealValue").SetText(str(int(int(self.attr[3])*0.2)))
		self.GetChild("STR_RealValue").SetText(str(int(int(self.attr[4])*0.2)))
		self.GetChild("DEX_RealValue").SetText(str(int(int(self.attr[5])*0.2)))
		self.GetChild("AW_RealValue").SetText(str(int(int(self.attr[6])*2)))
		self.GetChild("MK_RealValue").SetText(str(int(int(self.attr[7])*0.1)))
		self.GetChild("CRIT_RealValue").SetText(str(int(int(self.attr[8])*0.2)))
		self.GetChild("DB_RealValue").SetText(str(int(int(self.attr[9])*0.2)))
		self.GetChild("DEF_RealValue").SetText(str(int(int(self.attr[10])*2)))
		self.GetChild("TP_RealValue").SetText(str(int(int(self.attr[11])*50)))
		self.GetChild("MDEF_RealValue").SetText(str(int(int(self.attr[12])*0.05)))
		self.GetChild("TPR_RealValue").SetText(str(int(int(self.attr[13]))))
		self.GetChild("LGS_RealValue").SetText(str(int(int(self.attr[14]))))
		self.GetChild("EXP_RealValue").SetText(str(int(int(self.attr[15]))))
		self.GetChild("YANG_RealValue").SetText(str(int(int(self.attr[16]))))
		self.GetChild("DROP_RealValue").SetText(str(int(int(self.attr[17]))))
		self.GetChild("ParagonSkillPoint0").SetText(str(0))
		self.GetChild("ParagonSkillPoint1").SetText(str(0))
		self.GetChild("ParagonSkillPoint2").SetText(str(0))
		self.GetChild("ParagonSkillPoint3").SetText(str(0))
		self.GetChild("HTH_Plus").Hide()
		self.GetChild("INT_Plus").Hide()
		self.GetChild("STR_Plus").Hide()
		self.GetChild("DEX_Plus").Hide()
		self.GetChild("AW_Plus").Hide()
		self.GetChild("MK_Plus").Hide()
		self.GetChild("CRIT_Plus").Hide()
		self.GetChild("DB_Plus").Hide()	
		self.GetChild("_DEF_Plus").Hide()
		self.GetChild("TP_Plus").Hide()
		self.GetChild("MDEF_Plus").Hide()
		self.GetChild("TPR_Plus").Hide()	
		self.GetChild("LGS_Plus").Hide()
		self.GetChild("EXP_Plus").Hide()
		self.GetChild("YANG_Plus").Hide()
		self.GetChild("DROP_Plus").Hide()
		self.GetChild("HTH_Minus").Hide()
		self.GetChild("INT_Minus").Hide()
		self.GetChild("STR_Minus").Hide()
		self.GetChild("DEX_Minus").Hide()
		self.GetChild("AW_Minus").Hide()
		self.GetChild("MK_Minus").Hide()
		self.GetChild("CRIT_Minus").Hide()
		self.GetChild("DB_Minus").Hide()
		self.GetChild("_DEF_Minus").Hide()
		self.GetChild("TP_Minus").Hide()
		self.GetChild("MDEF_Minus").Hide()
		self.GetChild("TPR_Minus").Hide()
		self.GetChild("LGS_Minus").Hide()
		self.GetChild("EXP_Minus").Hide()
		self.GetChild("YANG_Minus").Hide()
		self.GetChild("DROP_Minus").Hide()
		

		for titleBarValue in self.titleBarDict.itervalues():
			titleBarValue.SetCloseEvent(ui.__mem_func__(self.Hide))


	def SetBuild(self,attr):
		self.attr = attr.split(":")	
		self.BuildListDialog = BuildListDialog()	
		self.GetChild("load_build").Hide()
		self.GetChild("save_build").SetEvent(ui.__mem_func__(self.OnPressSaveBuildButton))
		self.GetChild("HTH_Value").SetText(self.attr[2])
		self.GetChild("INT_Value").SetText(self.attr[3])
		self.GetChild("STR_Value").SetText(self.attr[4])
		self.GetChild("DEX_Value").SetText(self.attr[5])
		self.GetChild("AW_Value").SetText(self.attr[6])
		self.GetChild("MK_Value").SetText(self.attr[7])
		self.GetChild("CRIT_Value").SetText(self.attr[8])
		self.GetChild("DB_Value").SetText(self.attr[9])
		self.GetChild("_DEF_Value").SetText(self.attr[10])
		self.GetChild("TP_Value").SetText(self.attr[11])
		self.GetChild("MDEF_Value").SetText(self.attr[12])
		self.GetChild("TPR_Value").SetText(self.attr[13])
		self.GetChild("LGS_Value").SetText(self.attr[14])
		self.GetChild("EXP_Value").SetText(self.attr[15])
		self.GetChild("YANG_Value").SetText(self.attr[16])
		self.GetChild("DROP_Value").SetText(self.attr[17])
		self.GetChild("HTH_RealValue").SetText(str(int(int(self.attr[2])*0.2)))
		self.GetChild("INT_RealValue").SetText(str(int(int(self.attr[3])*0.2)))
		self.GetChild("STR_RealValue").SetText(str(int(int(self.attr[4])*0.2)))
		self.GetChild("DEX_RealValue").SetText(str(int(int(self.attr[5])*0.2)))
		self.GetChild("AW_RealValue").SetText(str(int(int(self.attr[6])*2)))
		self.GetChild("MK_RealValue").SetText(str(int(int(self.attr[7])*0.1)))
		self.GetChild("CRIT_RealValue").SetText(str(int(int(self.attr[8])*0.2)))
		self.GetChild("DB_RealValue").SetText(str(int(int(self.attr[9])*0.2)))
		self.GetChild("DEF_RealValue").SetText(str(int(int(self.attr[10])*2)))
		self.GetChild("TP_RealValue").SetText(str(int(int(self.attr[11])*50)))
		self.GetChild("MDEF_RealValue").SetText(str(int(int(self.attr[12])*0.05)))
		self.GetChild("TPR_RealValue").SetText(str(int(int(self.attr[13]))))
		self.GetChild("LGS_RealValue").SetText(str(int(int(self.attr[14]))))
		self.GetChild("EXP_RealValue").SetText(str(int(int(self.attr[15]))))
		self.GetChild("YANG_RealValue").SetText(str(int(int(self.attr[16]))))
		self.GetChild("DROP_RealValue").SetText(str(int(int(self.attr[17]))))
		self.GetChild("ParagonSkillPoint0").SetText(str(0))
		self.GetChild("ParagonSkillPoint1").SetText(str(0))
		self.GetChild("ParagonSkillPoint2").SetText(str(0))
		self.GetChild("ParagonSkillPoint3").SetText(str(0))
		self.GetChild("HTH_Plus").Hide()
		self.GetChild("INT_Plus").Hide()
		self.GetChild("STR_Plus").Hide()
		self.GetChild("DEX_Plus").Hide()
		self.GetChild("AW_Plus").Hide()
		self.GetChild("MK_Plus").Hide()
		self.GetChild("CRIT_Plus").Hide()
		self.GetChild("DB_Plus").Hide()	
		self.GetChild("_DEF_Plus").Hide()
		self.GetChild("TP_Plus").Hide()
		self.GetChild("MDEF_Plus").Hide()
		self.GetChild("TPR_Plus").Hide()	
		self.GetChild("LGS_Plus").Hide()
		self.GetChild("EXP_Plus").Hide()
		self.GetChild("YANG_Plus").Hide()
		self.GetChild("DROP_Plus").Hide()
		self.GetChild("HTH_Minus").Hide()
		self.GetChild("INT_Minus").Hide()
		self.GetChild("STR_Minus").Hide()
		self.GetChild("DEX_Minus").Hide()
		self.GetChild("AW_Minus").Hide()
		self.GetChild("MK_Minus").Hide()
		self.GetChild("CRIT_Minus").Hide()
		self.GetChild("DB_Minus").Hide()
		self.GetChild("_DEF_Minus").Hide()
		self.GetChild("TP_Minus").Hide()
		self.GetChild("MDEF_Minus").Hide()
		self.GetChild("TPR_Minus").Hide()
		self.GetChild("LGS_Minus").Hide()
		self.GetChild("EXP_Minus").Hide()
		self.GetChild("YANG_Minus").Hide()
		self.GetChild("DROP_Minus").Hide()
		self.Show()
		
	def __LoadWindow(self,attr):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			if localeInfo.IsARABIC() or localeInfo.IsVIETNAM() or localeInfo.IsJAPAN():
				self.__LoadScript(uiScriptLocale.LOCALE_UISCRIPT_PATH + "paragonwindow.py")
			else:
				self.__LoadScript("UIScript/paragonwindow.py")
				
			self.__BindObject()
			self.attr = attr
			self.__BindEvent(self.attr)
		except:
			import exception
			exception.Abort("ParagonWindow.__LoadWindow")

		#self.tabButtonDict["EMOTICON"].Disable()
		self.SetState("BASE")

	def Destroy(self):
		self.ClearDictionary()
		self.saveBuildBoard = None
		self.BuildListDialog = None

		self.__Initialize()

	def Close(self):
		self.Hide()

	def __OnClickTabButton(self, stateKey):
		self.SetState(stateKey)

	def SetState(self, stateKey):
		
		self.state = stateKey

		for (tabKey, tabButton) in self.tabButtonDict.items():
			if stateKey!=tabKey:
				tabButton.SetUp()

		for tabValue in self.tabDict.itervalues():
			tabValue.Hide()

		for pageValue in self.pageDict.itervalues():
			pageValue.Hide()

		for titleBarValue in self.titleBarDict.itervalues():
			titleBarValue.Hide()

		self.titleBarDict[stateKey].Show()
		# self.GetChild("TitleName").SetText("%s's Build" % (self.attr[0]))
		self.tabDict[stateKey].Show()
		self.pageDict[stateKey].Show()
		

	def GetState(self):
		return self.state


	def OnPressEscapeKey(self):
		self.Close()
		return TRUE
		
	def OnPressSaveBuildButton(self):
		saveBuildBoard = uiCommon.InputDialog()
		saveBuildBoard.SetTitle(localeInfo.BUILD_SAVE_BOARD_NAME)
		saveBuildBoard.SetAcceptEvent(ui.__mem_func__(self.OnSaveBuild))
		saveBuildBoard.SetCancelEvent(ui.__mem_func__(self.OnCancelSaveBuild))
		saveBuildBoard.Open()
		self.saveBuildBoard = saveBuildBoard
		
	def OnCancelSaveBuild(self):
		self.saveBuildBoard.Close()
		self.saveBuildBoard = None
		return TRUE
		
	def OnSaveBuild(self):
		name = self.saveBuildBoard.GetText()
		
		if name:
			with open('settings/builds.cw', 'ab') as file:
				file.write('%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:%s:\n' % (name,self.attr[2],self.attr[3],self.attr[4],self.attr[5],self.attr[6],self.attr[7],self.attr[8],self.attr[9],self.attr[10],self.attr[11],self.attr[12],self.attr[13],self.attr[14],self.attr[15],self.attr[16],self.attr[17]))
			chat.AppendChat(chat.CHAT_TYPE_INFO,localeInfo.BUILD_SAVE_SAVED)
			if self.BuildListDialog.IsShow():
				self.BuildListDialog.RefreshBuildList()
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO,localeInfo.BUILD_SAVE_CANT_SAVE)
		self.saveBuildBoard.Close()
		self.saveBuildBoard = None
		return TRUE

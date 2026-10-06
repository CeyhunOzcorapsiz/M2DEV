# -*- coding: latin-1 -*-
import item
import cw_player
import chat
import json
import os
import ui
import localeInfo
try:
	import uiToolTip
except:
	import uitooltip as uiToolTip
import constInfo
import time
import net
import uiCommon
from _weakref import proxy

LOOTFILTER_ATTR = [1,2,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,39,41,47,53,54,58,63,69,70,71,72,73,74,90,91,93,94,95,96,97,101,102,106,151,158,159,161]
def CreateBaseStruct():
	if os.path.exists("config/pa_filter.json"):
		with open("config/pa_filter.json",'w') as pa:
			baseStruct = { 
					"filters" : []
			}
			json.dump(baseStruct,pa,sort_keys=False,indent=4)
			
class LootFilter:
	def __init__(self):
		self.filterLoaded = False
		self.filterSent = False
		self.lootFilter = []
		
	def LoadFilter(self):
		if os.path.exists("config/pa_filter.json"):
			with open("config/pa_filter.json") as pa:
				self.lootFilter = json.load(pa)
				cw_player.ClearLootFilter()
				for filter in self.lootFilter["filters"]:
					status = 1
					if "status" in filter:
						status = filter["status"]
						
					if status > 0:
						cw_player.AppendLootFilter(filter["attr"],filter["min"],filter["max"])
						
				self.filterLoaded = True
	
	def LootFilterPacket(self):
		if self.filterLoaded and not self.filterSent:
			cw_player.LootFilterPacket()
			self.filterSent = True
		
class LootFilterWindow(ui.ScriptWindow):

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.isLoaded = 0
		self.lootfilterList = None
		self.lootfilterListScrollbar = None
		self.addButton = None
		self.startButton = None
		self.saveButton = None
		self.board = None
		self.chooseNameDialog = None
		self.saveChanges = False
		self.__LoadWindow()

	def __del__(self):
		self.lootfilterList = None
		self.startButton = None
		self.addButton = None
		self.saveButton = None
		self.lootfilterListScrollbar = None
		self.board = None
		self.chooseNameDialog = None
		self.saveChanges = False
		self.ClearDictionary()
		ui.ScriptWindow.__del__(self)
		
	def Destroy(self):
		self.__del__()
		
	def __LoadScript(self, fileName):
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self, fileName)	
		
	def __LoadWindow(self):
		if self.isLoaded:
			return

		self.isLoaded = 1

		try:
			self.__LoadScript("UIScript/lootfilterwindow.py")
			self.__BindObject()
		except:
			import exception
			exception.Abort("LootFilterWindow.__LoadWindow")
			
	def __BindObject(self):
		self.board = self.GetChild("board")
		self.board.SetCloseEvent(ui.__mem_func__(self.Close))
		
		lootfilterListScrollbar = ui.ScrollBar()
		lootfilterListScrollbar.SetParent(self)
		lootfilterListScrollbar.SetPosition(213,40)
		lootfilterListScrollbar.SetPos(0.0)
		lootfilterListScrollbar.SetScrollBarSize(270)
		lootfilterListScrollbar.Show()
		self.lootfilterListScrollbar = lootfilterListScrollbar

		lootfilterList = ui.ListBoxNoSelect()
		lootfilterList.SetParent(self)
		lootfilterList.SetPosition(0,25)
		lootfilterList.SetScrollBar(self.lootfilterListScrollbar)
		lootfilterList.SetViewItemCount(2)
		lootfilterList.SetTop()
		lootfilterList.SetItemSize(205,150)
		lootfilterList.SetItemStep(140)
		lootfilterList.Show()
		self.lootfilterList = lootfilterList
		
		startButton = ui.Button()
		startButton.SetParent(self)
		startButton.SetUpVisual("d:/ymir work/ui/public/Xlarge_button_01.sub")
		startButton.SetOverVisual("d:/ymir work/ui/public/Xlarge_button_02.sub")
		startButton.SetDownVisual("d:/ymir work/ui/public/Xlarge_button_03.sub")
		startButton.SetText(localeInfo.LOOTFILTER_START_FILTER)
		startButton.SetPosition(27, 310)
		startButton.Show()
		startButton.SetEvent(ui.__mem_func__(self.StartLootfilter))
		self.startButton = startButton
		
		addButton = ui.Button()
		addButton.SetParent(self)
		addButton.SetUpVisual("d:/ymir work/ui/public/Xlarge_button_01.sub")
		addButton.SetOverVisual("d:/ymir work/ui/public/Xlarge_button_02.sub")
		addButton.SetDownVisual("d:/ymir work/ui/public/Xlarge_button_03.sub")
		addButton.SetText(localeInfo.LOOTFILTER_ADD_FILTER)
		addButton.SetPosition(27, 337)
		addButton.Show()
		addButton.SetEvent(ui.__mem_func__(self.AddFilter))
		self.addButton = addButton
		
		saveButton = ui.Button()
		saveButton.SetParent(self)
		saveButton.SetUpVisual("d:/ymir work/ui/public/Xlarge_button_01.sub")
		saveButton.SetOverVisual("d:/ymir work/ui/public/Xlarge_button_02.sub")
		saveButton.SetDownVisual("d:/ymir work/ui/public/Xlarge_button_03.sub")
		saveButton.SetText(localeInfo.LOOTFILTER_SAVE)
		saveButton.SetPosition(27, 364)
		saveButton.Hide()
		saveButton.SetEvent(ui.__mem_func__(self.Save))
		self.saveButton = saveButton
		
		self.LoadLootFilter()
	
	def Close(self):
		self.Hide()
		
	def Show(self):
		ui.ScriptWindow.Show(self)
		net.SendChatPacket("/get_lootfilter_time")
		
	def AppendLootFilterItem(self,id,name,min,max,attr,status):
		self.lootfilterList.AppendItem(LootFilterItem(id,name,min,max,attr,status,proxy(self)))
		self.lootfilterListScrollbar.Show()
		if self.lootfilterList.GetItemCount() > 2:
			self.lootfilterListScrollbar.SetMiddleBarSize(float(self.lootfilterList.GetViewItemCount())/self.lootfilterList.GetItemCount())
		else:
			self.lootfilterListScrollbar.SetMiddleBarSize(1)

	def LoadLootFilter(self):
		activeCount = 0
		self.lootfilterList.RemoveAllItems()
		if os.path.exists("config/pa_filter.json"):
			with open("config/pa_filter.json") as pa:
				try:
					self.lootFilter = json.load(pa)
				except:
					CreateBaseStruct()
					self.lootFilter = json.load(pa)
					
				count = 0
				for filter in self.lootFilter["filters"]:
					name = "Filter: %d" % (count)
					status = 1
					
					if "name" in filter:
						name = str(filter["name"])
					
					if "status" in filter:
						status = filter["status"]
						
					if status > 0:
						activeCount += 1
						
					self.AppendLootFilterItem(count,name,filter["min"],filter["max"],filter["attr"],status)
					count += 1
					
		self.board.SetTitleName(localeInfo.LOOTFILTER_TITLE % activeCount)
			
	def ReloadFilter(self):
		pLootFilter = LootFilter()
		pLootFilter.LoadFilter()
		cw_player.LootFilterPacket()
		
	def AddFilter(self):
		chooseNameDialog = ChooseNameDialog(self)
		chooseNameDialog.SetParent(self)
		chooseNameDialog.Show()
		self.chooseNameDialog = chooseNameDialog
		
	def AppendFilter(self, name = localeInfo.LOOTFILTER_NEW):
		if os.path.exists("config/pa_filter.json"):
			with open("config/pa_filter.json","w") as pa:
				filter = {
					"name": str(name),
					"min" : 0,
					"max" : 0,
					"attr" : [],
					"status" : 1
				}	
				
				self.lootFilter["filters"].append(filter)
				json.dump(self.lootFilter,pa,sort_keys=False,indent=4)
				self.AppendLootFilterItem(0,str(name),0,0,[],1)
				self.lootfilterListScrollbar.SetPos(1.0)
				
	
	def Save(self):
		filterDict = { 
					"filters" : []
			}
		for i in xrange(self.lootfilterList.GetItemCount()):
			item = self.lootfilterList.GetItemByIndex(i)
			filter = {
					"name": item.GetFilterName(),
					"min" : int(item.GetFilterMin()),
					"max" : int(item.GetFilterMax()),
					"attr" : item.GetFilterAttr(),
					"status" : int(item.GetFilterStatus())
				}	
			filterDict["filters"].append(filter)
		
		if os.path.exists("config/pa_filter.json"):
			with open("config/pa_filter.json","w") as pa:
				json.dump(filterDict,pa,sort_keys=False,indent=4)
			
		self.saveChanges = False
		self.LoadLootFilter()
		self.ReloadFilter()
		chat.AppendChat(chat.CHAT_TYPE_INFO,localeInfo.LOOTFILTER_CHANGES_SAVED)
				
	def RemoveFilter(self,filterID):
		filterDict = { 
					"filters" : []
			}
		for i in xrange(self.lootfilterList.GetItemCount()):
		
			if i == filterID:
				continue
				
			item = self.lootfilterList.GetItemByIndex(i)
			filter = {
					"name": item.GetFilterName(),
					"min" : int(item.GetFilterMin()),
					"max" : int(item.GetFilterMax()),
					"attr" : item.GetFilterAttr(),
					"status" : int(item.GetFilterStatus())
				}	
			filterDict["filters"].append(filter)
		
		if os.path.exists("config/pa_filter.json"):
			with open("config/pa_filter.json","w") as pa:
				json.dump(filterDict,pa,sort_keys=False,indent=4)
				
		self.ReloadFilter()
		self.LoadLootFilter()
		
	def StartLootfilter(self):
		net.SendChatPacket("/lootfilter")
		
	def OnUpdate(self):
		if self.saveChanges:
			self.SetSize(235,395)
			self.board.SetSize(235,395)
			self.saveButton.Show()
		else:
			self.SetSize(235,370)
			self.board.SetSize(235,370)
			self.saveButton.Hide()
			
		if int(time.time()) < constInfo.LOOTFILTER_TIME:
			self.startButton.SetText(localeInfo.LOOTFILTER_REMAINING % (str((constInfo.LOOTFILTER_TIME - int(time.time())) / 60)))
		else:
			if int(time.time()) < constInfo.LOOTFILTER_LAST_USE:
				self.startButton.SetText(localeInfo.LOOTFILTER_NEXT_USE % ((constInfo.LOOTFILTER_LAST_USE - int(time.time())) / 60))
				
		
class LootFilterItem(ui.ListBoxNoSelect.Item): 
	def __init__(self,id,name,min,max,attr,status,parent):
		ui.ListBoxNoSelect.Item.__init__(self)
		self.id = id
		self.attrList = None
		self.attrListBG = None
		self.attrListScrollbar = None
		self.addButton = None
		self.removeButton = None
		self.removeFilterButton = None
		self.addAttrDialog = None
		self.attr = []
		self.rParent = parent
		self.status = status
		self.bg = self.CreateBG()
		self.titleBar = self.CreateBar()
		self.CreateList()
		self.CreateButtons()
		self.titleLine = self.CreateTextLine(name, -85, 6)
		self.minDesc = self.CreateTextLine("Min:", 72, 30,localeInfo.LOOTFILTER_MIN_DESC);
		self.minLine, self.minBar = self.CreateEditLine(190,30)
		self.minLine.SetText(str(min));
		self.maxDesc = self.CreateTextLine("Max:", 72, 50,localeInfo.LOOTFILTER_MAX_DESC);
		self.maxLine, self.maxBar = self.CreateEditLine(190,50)
		self.maxLine.SetText(str(max));
		for i in attr:
			self.AppendAttr(i)
			
		
	def __del__(self):
		self.id = 0
		self.titleLine = None
		self.attrList = None
		self.attrListBG = None
		self.attrListScrollbar = None
		self.addButton = None
		self.removeButton = None
		self.removeFilterButton = None
		self.minDesc = None
		self.minLine = None
		self.minBar = None
		self.maxDesc = None
		self.maxLine = None
		self.maxBar = None
		self.titleBar = None
		self.removeFilterQuestionDialog = None
		self.bg = None
		self.status = 0
		self.attr = []
		ui.ListBoxNoSelect.Item.__del__(self)
		
	def CreateList(self):
		attrListBG = ui.ThinBoard()
		attrListBG.SetParent(self)
		attrListBG.SetSize(140,80)
		attrListBG.SetPosition(10,30)
		attrListBG.Show()
		self.attrListBG = attrListBG
		
		attrListScrollbar = ui.SmallThinScrollBar()
		attrListScrollbar.SetParent(self)
		attrListScrollbar.SetPosition(150,35)
		attrListScrollbar.SetScrollBarSize(70)
		attrListScrollbar.Hide()
		self.attrListScrollbar = attrListScrollbar

		attrList = ui.ListBoxEx()
		attrList.SetParent(self)
		attrList.SetPosition(3,40)
		attrList.SetScrollBar(self.attrListScrollbar)
		attrList.SetViewItemCount(4)
		attrList.SetItemSize(135,12)
		attrList.SetSelectBarPos(8,2)
		attrList.SetItemStep(14)
		attrList.SetTop
		attrList.Show()
		self.attrList = attrList
		
	def CreateButtons(self):
		addButton = ui.Button()
		addButton.SetParent(self)
		addButton.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
		addButton.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
		addButton.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
		addButton.SetText(localeInfo.LOOTFILTER_ADD_ATTR)
		addButton.SetEvent(ui.__mem_func__(self.OpenAddAttrDialog))
		addButton.SetPosition(15, 110)
		addButton.Show()
		self.addButton = addButton
		
		removeButton = ui.Button()
		removeButton.SetParent(self)
		removeButton.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
		removeButton.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
		removeButton.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
		removeButton.SetText(localeInfo.LOOTFILTER_REMOVE_ATTR)
		removeButton.SetEvent(ui.__mem_func__(self.RemoveAttr))
		removeButton.SetPosition(84, 110)
		removeButton.Show()
		self.removeButton = removeButton
		
		enableButton = ui.ToggleButton()
		enableButton.SetParent(self)
		enableButton.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
		enableButton.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
		enableButton.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
		enableButton.SetText(localeInfo.LOOTFILTER_ENABLE)
		enableButton.SetToggleUpEvent(ui.__mem_func__(self.Disable))
		enableButton.SetToggleDownEvent(ui.__mem_func__(self.Enable))
		enableButton.SetPosition(150, 110)
		enableButton.Show()
		self.enableButton = enableButton
		
		removeFilterButton = ui.Button()
		removeFilterButton.SetParent(self)
		removeFilterButton.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
		removeFilterButton.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
		removeFilterButton.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
		removeFilterButton.SetPosition(196, 8)
		removeFilterButton.SetEvent(ui.__mem_func__(self.AskRemoveFilter))
		removeFilterButton.Show()
		self.removeFilterButton = removeFilterButton
		
		if self.status:
			self.enableButton.Down()
		else:
			self.enableButton.SetUp()
		
	def CreateTextLine(self,text, x , y, desc = ""):
		class filterTextLine(ui.TextLine):
			def __init__(self,text,x,y,desc=""):
				ui.TextLine.__init__(self)
				self.SetWindowHorizontalAlignCenter()
				self.SetFontName(localeInfo.UI_DEF_FONT_LARGE)
				self.SetPosition(x,y)
				self.SetTop()
				self.SetText(text)
				self.Show()
				self.OnMouseOverIn = ui.__mem_func__(self.OnMouseOverIn)
				self.OnMouseOverOut = ui.__mem_func__(self.OnMouseOverOut)
				
				if len(desc) > 0:
					self.SetSize(20,20)
					self.toolTip = self.CreateToolTipText(desc,165,-10)
				else:
					self.toolTip = None
				
			def __del__(self):
				self.toolTip = None
				ui.TextLine.__del__(self)
				
			def CreateToolTipText(self,text, x = 0, y = 0):
				toolTip=uiToolTip.ToolTip()
				toolTip.SetParent(self)
				toolTip.Hide()
				toolTip.AppendDescription(text,26)
				toolTip.ResizeToolTip()
				toolTip.SetToolTipPosition(x,y)
				return toolTip
				
			def OnMouseOverIn(self):
				if self.toolTip:
					self.toolTip.ShowToolTip()
			
			def OnMouseOverOut(self):
				if self.toolTip:
					self.toolTip.HideToolTip()
				
		textLine = filterTextLine(text,x,y,desc)
		textLine.SetParent(self)
		return textLine
			
		
	def CreateEditLine(self,x,y):
		editBar = ui.SlotBar()
		editBar.SetParent(self)	
		editBar.SetSize(20,15)
		editBar.SetPosition(x,y)
		editBar.Show()
		
		editLine = ui.EditLine()
		editLine.SetParent(self)
		editLine.SetPosition(x+2, y+2)
		editLine.SetSize(20, 15)
		editLine.SetTop
		editLine.SetMax(3)
		editLine.SetTypeEvent(ui.__mem_func__(self.EnableSave))
		editLine.Show()
		
		return editLine, editBar
	
	def CreateBar(self):
		hBar = ui.HorizontalBar()
		hBar.SetParent(self)
		hBar.SetPosition(9, 6)
		hBar.Create(203)
		hBar.Show()
		return hBar
	
	def CreateBG(self):
		BG = ui.ExpandedImageBox()
		BG.SetParent(self)
		BG.SetPosition(8, 5)
		BG.LoadImage("d:/ymir work/ui/game/lootfilter_bg.sub")
		BG.Show()
		return BG
		
	def AppendAttr(self,attr):
		if attr in self.attr:
			return
			
		if len(self.attr) >= 16:
			return
			
		self.attr.append(attr)
		self.attrList.AppendItem(AttrItem(attr))
		if self.attrList.GetItemCount() > 4:
			self.attrListScrollbar.Show()
		else:
			self.attrListScrollbar.Hide()
		
	def GetFilterName(self):
		return self.titleLine.GetText()
		
	def GetFilterMin(self):
		if len(self.minLine.GetText()) > 0:
			return self.minLine.GetText()
		else:
			return 0
		
	def GetFilterMax(self):
		if len(self.maxLine.GetText()) > 0:
			return self.maxLine.GetText()
		else:
			return 0
		
	def GetFilterAttr(self):
		return self.attr
		
	def GetFilterStatus(self):
		return self.status
		
	def AskRemoveFilter(self):
		removeFilterQuestionDialog = uiCommon.QuestionDialog()
		removeFilterQuestionDialog.SetText(localeInfo.LOOTFILTER_ASK_REMOVE)
		removeFilterQuestionDialog.SetAcceptEvent(ui.__mem_func__(self.RemoveFilter))
		removeFilterQuestionDialog.SetCancelEvent(ui.__mem_func__(removeFilterQuestionDialog.Close))
		removeFilterQuestionDialog.Open()
		self.removeFilterQuestionDialog = removeFilterQuestionDialog
		
	def RemoveFilter(self):
		self.rParent.RemoveFilter(self.id)
		
	def OpenAddAttrDialog(self):
		addAttrDialog = AttrSelectWindow(self)
		addAttrDialog.SetParent(self.rParent)
		(x,y) = self.rParent.GetGlobalPosition()
		addAttrDialog.SetBoardPosition(x-addAttrDialog.board.GetWidth(),y)
		addAttrDialog.Show()
		self.addAttrDialog = addAttrDialog
			
	def RemoveAttr(self):
		selItem = self.attrList.GetSelectedItem()
		if selItem:
			self.attrList.RemoveItem(selItem)
			self.attr.remove(selItem.GetAttr())
			self.attrListScrollbar.SetPos(0)
			if self.attrList.GetItemCount() > 4:
				self.attrListScrollbar.Show()
			else:
				self.attrListScrollbar.Hide()
			
			self.EnableSave()
				
	def Enable(self):
		self.status = 1
		self.EnableSave()
		
	def Disable(self):
		self.status = 0
		self.EnableSave()
		
	def EnableSave(self):
		self.rParent.saveChanges = True
	
		
class AttrItem(ui.ListBoxEx.Item): 
	def __init__(self,attr):
		ui.ListBoxEx.Item.__init__(self)
		self.titleLine = self.CreateTextLine(uiToolTip.ItemToolTip().GetAffectString(attr,0,38))
		self.attr = attr
	
	def __del__(self):
		self.titleLine = None
		ui.ListBoxEx.Item.__del__(self)
		
	def GetAttr(self):
		return self.attr
		
	def CreateTextLine(self,text):
		if len(text) > 23:
			text = text[0:23] + "..."
			
		textLine = ui.TextLine()
		textLine.SetParent(self)
		textLine.SetWindowHorizontalAlignCenter()
		textLine.SetFontName(localeInfo.UI_DEF_FONT)
		textLine.SetPosition(-50,0)
		textLine.SetTop()
		textLine.SetText(text)
		textLine.Show()
		return textLine
		
class AttrSelectWindow(ui.ScriptWindow):
	class AttrListItem(ui.ListBoxEx.Item):
		def __init__(self, attr,position):
			ui.ListBoxEx.Item.__init__(self)
			self.textLine=self.__CreateTextLine(uiToolTip.ItemToolTip().GetAffectString(attr,0,38),position)

		def __del__(self):
			ui.ListBoxEx.Item.__del__(self)

		def GetValue(self):
			return self.textLine.GetValue()

		def SetSize(self, width, height):
			ui.ListBoxEx.Item.SetSize(self, 20 + 6*len(self.textLine.GetText()) + 4, height)

		def __CreateTextLine(self, attrName,position):
			if len(attrName) > 19:
				attrName = attrName[0:19] + "..."
				
			textLine=ui.TextLine()
			textLine.SetParent(self)
			textLine.SetPosition(20, 0)
			textLine.SetText(attrName)
			textLine.SetValue(position)
			textLine.SetPackedFontColor(0xffFFFFFF)
			textLine.Show()
			return textLine
		
	def __init__(self,parent):
		ui.ScriptWindow.__init__(self)
		self.rParent = parent
		self.board = None
		self.attrList = None
		self.attrListScrollbar = None
		self.addButton = None
		self.isLoaded = False
		self.LoadWindow()

	def __del__(self):
		self.board = None
		self.rParent = None
		self.attrList = None
		self.attrListScrollbar = None
		self.addButton = None
		ui.ScriptWindow.__del__(self)
		
	def Destroy(self):
		self.__del__()
		
	def LoadWindow(self):
		if self.isLoaded:
			return 
			
		board = ui.BoardWithTitleBar()
		board.SetSize(150,280)
		board.AddFlag("movable")
		board.AddFlag("float")
		board.SetTitleName(localeInfo.LOOTFILTER_ADD_ATTR_LIST_TITLE)
		board.SetCloseEvent(ui.__mem_func__(self.Close))
		board.Show()
		self.board = board
		
		attrListScrollbar = ui.ScrollBar()
		attrListScrollbar.SetParent(self.board)
		attrListScrollbar.SetPosition(127,40)
		attrListScrollbar.SetScrollBarSize(200)
		attrListScrollbar.Show()
		self.attrListScrollbar = attrListScrollbar
		
		attrList = ui.ListBoxEx()
		attrList.SetParent(self.board)
		attrList.SetPosition(0,35)
		attrList.SetScrollBar(self.attrListScrollbar)
		attrList.SetSelectBarPos(20,0)
		attrList.SetSelectBarSize(-30,0)
		attrList.SetViewItemCount(10)
		attrList.SetTop()
		attrList.Show()
		self.attrList = attrList
		
		for i in LOOTFILTER_ATTR:
			self.attrList.AppendItem(self.AttrListItem(i,i))
			
		self.attrListScrollbar.SetMiddleBarSize(float(self.attrList.GetViewItemCount())/self.attrList.GetItemCount())
			
		addButton = ui.Button()
		addButton.SetParent(self.board)
		addButton.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
		addButton.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
		addButton.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
		addButton.SetText(localeInfo.LOOTFILTER_ADD_ATTR)
		addButton.SetEvent(ui.__mem_func__(self.AddAttr))
		addButton.SetPosition(30, 250)
		addButton.Show()
		self.addButton = addButton
		
		self.isLoaded = True
			
	def SetBoardPosition(self, x, y):
		self.board.SetPosition(x,y)
		
	def Close(self):
		self.board.Hide()	
		
	def Show(self):
		ui.ScriptWindow.Show(self)
		
	def AddAttr(self):
		selItem = self.attrList.GetSelectedItem()
		if selItem:
			self.rParent.AppendAttr(selItem.GetValue())
			self.rParent.attrListScrollbar.SetPos(1.0)
			self.rParent.rParent.saveChanges = True
			
class ChooseNameDialog(ui.ScriptWindow):		
	def __init__(self,parent):
		ui.ScriptWindow.__init__(self)
		self.rParent = parent
		self.board = None
		self.submitButton = None
		self.editBar = None
		self.editLine = None
		self.textLine = None
		self.LoadWindow()

	def __del__(self):
		self.board = None
		self.rParent = None
		self.submitButton = None
		self.editBar = None
		self.editLine = None
		self.textLine = None
		ui.ScriptWindow.__del__(self)
		
	def Destroy(self):
		self.__del__()
		
	def LoadWindow(self):
		board = ui.BoardWithTitleBar()
		board.SetSize(240,100)
		board.SetCenterPosition()
		board.AddFlag("movable")
		board.AddFlag("float")
		board.SetTitleName(localeInfo.LOOTFILTER_ADD_FILTER)
		board.SetCloseEvent(ui.__mem_func__(self.Close))
		board.Show()
		self.board = board
		
		textLine = ui.TextLine()
		textLine.SetParent(self.board)
		textLine.SetFontName(localeInfo.UI_DEF_FONT)
		textLine.SetTop()
		textLine.SetText(localeInfo.LOOTFILTER_CHOOSE_NAME)
		textLine.SetWindowHorizontalAlignCenter()
		textLine.SetHorizontalAlignCenter()
		textLine.SetPosition(0,32)
		textLine.Show()
		self.textLine = textLine
		
		submitButton = ui.Button()
		submitButton.SetParent(self.board)
		submitButton.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
		submitButton.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
		submitButton.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
		submitButton.SetText(localeInfo.LOOTFILTER_ADD_ATTR)
		submitButton.SetWindowHorizontalAlignCenter()
		submitButton.SetPosition(0, 70)
		submitButton.SetEvent(ui.__mem_func__(self.AddFilter))
		submitButton.Show()
		self.submitButton = submitButton
		
		editBar = ui.SlotBar()
		editBar.SetParent(self.board)	
		editBar.SetSize(200,12)
		editBar.SetWindowHorizontalAlignCenter()
		editBar.SetPosition(0, 50)
		editBar.Show()
		self.editBar = editBar
		
		editLine = ui.EditLine()
		editLine.SetParent(self.board)
		editLine.SetSize(200, 12)
		editLine.SetWindowHorizontalAlignCenter()
		editLine.SetPosition(0, 50)
		editLine.SetTop()
		editLine.SetMax(30)
		editLine.Show()
		self.editLine = editLine
		
	def Close(self):
		self.board.Hide()	
		
	def Show(self):
		ui.ScriptWindow.Show(self)
		self.board.Show()
		self.editLine.SetFocus()
		
	def AddFilter(self):
		self.rParent.AppendFilter(self.editLine.GetText())
		self.Close()
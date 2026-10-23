##
## Interface
##
import constInfo
import systemSetting
import wndMgr
import chat
import app
import player
import uiTaskBar
import uiCharacter
import uiInventory
import uiDragonSoul
import uiChat
import uiMessenger
import guild

import ui
import uiHelp
import uiWhisper
import uiPointReset
import uiShop
import uiExchange
import uiSystem
import uiRestart
import uiToolTip
import uiMiniMap
import uiParty
import uiSafebox
import uiGuild
import uiQuest
import uiPrivateShopBuilder
import uiCommon
import uiRefine
import uiEquipmentDialog
import uiGameButton
import uiTip
import uiCube
import miniMap
# ACCESSORY_REFINE_ADD_METIN_STONE
import uiselectitem
# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE
import uiScriptLocale

import event
import localeInfo
import uimodern

IsQBHide = 0
class Interface(object):
	CHARACTER_STATUS_TAB = 1
	CHARACTER_SKILL_TAB = 2
	
	def __init__(self):
		systemSetting.SetInterfaceHandler(self)
		self.wndSwitchbot = None
		self.wndLootFilter = None
		self.wndParagon = None
		self.wndStarMap = None
		self.wndBiologist = None
		self.wndDungeonInfo = None
		self.wndBattlePass = None
		self.wndOfflineShop = None
		self.wndAlternativeArtsHUD = None
		self.wndLiveLoot = None
		self.wndSystemHub = None
		self.wndExplorationMap = None
		self.wndDPSMeter = None
		self.wndDeathRecap = None
		self.wndBuildProfiles = None
		self.wndMobInfo = None
		self.wndJourneyGuide = None
		self.wndTitleBadge = None
		self.wndLFG = None
		self.windowOpenPosition = 0
		self.dlgWhisperWithoutTarget = None
		self.inputDialog = None
		self.tipBoard = None
		self.bigBoard = None
		# MR-11: Suppress quest button when quest dialog is open to prevent quest button flashing
		self.questButtonSuppressed = False
		# MR-11: -- END OF -- Suppress quest button when quest dialog is open to prevent quest button flashing

		# ITEM_MALL
		self.mallPageDlg = None
		# END_OF_ITEM_MALL

		self.wndWeb = None
		self.wndTaskBar = None
		self.wndCharacter = None
		self.wndInventory = None
		self.wndExpandedTaskBar = None
		self.wndDragonSoul = None
		self.wndDragonSoulRefine = None
		self.wndChat = None
		self.wndMessenger = None
		self.wndMiniMap = None
		self.wndGuild = None
		self.wndGuildBuilding = None

		self.listGMName = {}
		self.wndQuestWindow = {}
		self.wndQuestWindowNewKey = 0
		self.privateShopAdvertisementBoardDict = {}
		self.guildScoreBoardDict = {}
		self.equipmentDialogDict = {}
		event.SetInterfaceWindow(self)

	def __del__(self):
		systemSetting.DestroyInterfaceHandler()
		event.SetInterfaceWindow(None)

	################################
	## Make Windows & Dialogs
	def __MakeUICurtain(self):
		wndUICurtain = ui.Bar("TOP_MOST")
		wndUICurtain.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		wndUICurtain.SetColor(0x77000000)
		wndUICurtain.Hide()
		self.wndUICurtain = wndUICurtain

	def __MakeMessengerWindow(self):
		self.wndMessenger = uiMessenger.MessengerWindow()

		from _weakref import proxy
		self.wndMessenger.SetWhisperButtonEvent(lambda n,i=proxy(self):i.OpenWhisperDialog(n))
		self.wndMessenger.SetGuildButtonEvent(ui.__mem_func__(self.ToggleGuildWindow))

	def __MakeGuildWindow(self):
		self.wndGuild = uiGuild.GuildWindow()

	def __MakeChatWindow(self):
		wndChat = uiChat.ChatWindow()
		
		wndChat.SetSize(wndChat.CHAT_WINDOW_WIDTH, 0)
		wndChat.SetPosition(wndMgr.GetScreenWidth() // 2 - wndChat.CHAT_WINDOW_WIDTH // 2, wndMgr.GetScreenHeight() - wndChat.EDIT_LINE_HEIGHT - 37)
		wndChat.SetHeight(200)
		wndChat.Refresh()
		wndChat.Show()

		self.wndChat = wndChat
		self.wndChat.BindInterface(self)
		self.wndChat.SetSendWhisperEvent(ui.__mem_func__(self.OpenWhisperDialogWithoutTarget))
		self.wndChat.SetOpenChatLogEvent(ui.__mem_func__(self.ToggleChatLogWindow))

	def __MakeTaskBar(self):
		wndTaskBar = uiTaskBar.TaskBar()
		wndTaskBar.LoadWindow()
		self.wndTaskBar = wndTaskBar
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_CHARACTER, ui.__mem_func__(self.ToggleCharacterWindowStatusPage))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_INVENTORY, ui.__mem_func__(self.ToggleInventoryWindow))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_MESSENGER, ui.__mem_func__(self.ToggleMessenger))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_SYSTEM, ui.__mem_func__(self.ToggleSystemDialog))
		if uiTaskBar.TaskBar.IS_EXPANDED:
			self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_EXPAND, ui.__mem_func__(self.ToggleExpandedButton))
			self.wndExpandedTaskBar = uiTaskBar.ExpandedTaskBar()
			self.wndExpandedTaskBar.LoadWindow()
			self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_DRAGON_SOUL, ui.__mem_func__(self.ToggleDragonSoulWindow))

		else:
			self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_CHAT, ui.__mem_func__(self.ToggleChat))
		
		self.wndEnergyBar = None
		import app
		if app.ENABLE_ENERGY_SYSTEM:
			wndEnergyBar = uiTaskBar.EnergyBar()
			wndEnergyBar.LoadWindow()
			self.wndEnergyBar = wndEnergyBar	

	def __MakeParty(self):
		wndParty = uiParty.PartyWindow()
		wndParty.Hide()
		self.wndParty = wndParty

	def __MakeGameButtonWindow(self):
		wndGameButton = uiGameButton.GameButtonWindow()
		wndGameButton.SetTop()
		wndGameButton.Show()
		wndGameButton.SetButtonEvent("STATUS", ui.__mem_func__(self.__OnClickStatusPlusButton))
		wndGameButton.SetButtonEvent("SKILL", ui.__mem_func__(self.__OnClickSkillPlusButton))
		wndGameButton.SetButtonEvent("QUEST", ui.__mem_func__(self.__OnClickQuestButton))
		wndGameButton.SetButtonEvent("HELP", ui.__mem_func__(self.__OnClickHelpButton))
		wndGameButton.SetButtonEvent("BUILD", ui.__mem_func__(self.__OnClickBuildButton))

		self.wndGameButton = wndGameButton

	def __IsChatOpen(self):
		return True
		
	def __MakeWindows(self):
		wndCharacter = uiCharacter.CharacterWindow()
		wndInventory = uiInventory.InventoryWindow()
		wndInventory.BindInterfaceClass(self)
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			wndDragonSoul = uiDragonSoul.DragonSoulWindow()	
			wndDragonSoul.BindInterfaceClass(self)
			wndDragonSoulRefine = uiDragonSoul.DragonSoulRefineWindow()
		else:
			wndDragonSoul = None
			wndDragonSoulRefine = None
 
		wndMiniMap = uiMiniMap.MiniMap()
		wndSafebox = uiSafebox.SafeboxWindow()
		
		# ITEM_MALL
		wndMall = uiSafebox.MallWindow()
		self.wndMall = wndMall
		# END_OF_ITEM_MALL

		wndChatLog = uiChat.ChatLogWindow()
		wndChatLog.BindInterface(self)
		
		self.wndCharacter = wndCharacter
		self.wndInventory = wndInventory
		self.wndDragonSoul = wndDragonSoul
		self.wndDragonSoulRefine = wndDragonSoulRefine
		self.wndMiniMap = wndMiniMap
		self.wndSafebox = wndSafebox
		self.wndChatLog = wndChatLog
		
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.SetDragonSoulRefineWindow(self.wndDragonSoulRefine)
			self.wndDragonSoulRefine.SetInventoryWindows(self.wndInventory, self.wndDragonSoul)
			self.wndInventory.SetDragonSoulRefineWindow(self.wndDragonSoulRefine)

	def __MakeDialogs(self):
		self.dlgExchange = uiExchange.ExchangeDialog()
		self.dlgExchange.LoadDialog()
		self.dlgExchange.SetCenterPosition()
		self.dlgExchange.Hide()

		self.dlgPointReset = uiPointReset.PointResetDialog()
		self.dlgPointReset.LoadDialog()
		self.dlgPointReset.Hide()

		self.dlgShop = uiShop.ShopDialog()
		self.dlgShop.LoadDialog()
		self.dlgShop.Hide()

		self.dlgRestart = uiRestart.RestartDialog()
		self.dlgRestart.LoadDialog()
		self.dlgRestart.SetInterface(self)
		self.dlgRestart.Hide()

		self.dlgSystem = uiSystem.SystemDialog()
		self.dlgSystem.LoadDialog()
		self.dlgSystem.SetOpenHelpWindowEvent(ui.__mem_func__(self.OpenHelpWindow))

		self.dlgSystem.Hide()

		self.dlgPassword = uiSafebox.PasswordDialog()
		self.dlgPassword.Hide()

		self.hyperlinkItemTooltip = uiToolTip.HyperlinkItemToolTip()
		self.hyperlinkItemTooltip.Hide()

		self.tooltipItem = uiToolTip.ItemToolTip()
		self.tooltipItem.Hide()

		self.tooltipSkill = uiToolTip.SkillToolTip()
		self.tooltipSkill.Hide()

		self.privateShopBuilder = uiPrivateShopBuilder.PrivateShopBuilder()
		self.privateShopBuilder.Hide()

		self.dlgRefineNew = uiRefine.RefineDialogNew()
		self.dlgRefineNew.Hide()

	def __MakeHelpWindow(self):
		self.wndHelp = uiHelp.HelpWindow()
		self.wndHelp.LoadDialog()
		self.wndHelp.SetCloseEvent(ui.__mem_func__(self.CloseHelpWindow))
		self.wndHelp.Hide()

	def __MakeTipBoard(self):
		self.tipBoard = uiTip.TipBoard()
		self.tipBoard.Hide()

		self.bigBoard = uiTip.BigBoard()
		self.bigBoard.Hide()

	def __MakeWebWindow(self):
		import uiWeb
		self.wndWeb = uiWeb.WebWindow()
		self.wndWeb.LoadWindow()
		self.wndWeb.Hide()

	def __MakeCubeWindow(self):
		self.wndCube = uiCube.CubeWindow()
		self.wndCube.LoadWindow()
		self.wndCube.Hide()

	def __MakeCubeResultWindow(self):
		self.wndCubeResult = uiCube.CubeResultWindow()
		self.wndCubeResult.LoadWindow()
		self.wndCubeResult.Hide()

	# ACCESSORY_REFINE_ADD_METIN_STONE
	def __MakeItemSelectWindow(self):
		self.wndItemSelect = uiselectitem.SelectItemWindow()
		self.wndItemSelect.Hide()
	# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE
				
	def MakeInterface(self):
		self.__MakeMessengerWindow()
		self.__MakeGuildWindow()
		self.__MakeChatWindow()
		self.__MakeParty()
		self.__MakeWindows()
		self.__MakeDialogs()

		self.__MakeUICurtain()
		self.__MakeTaskBar()
		self.__MakeGameButtonWindow()
		self.__MakeHelpWindow()
		self.__MakeTipBoard()
		self.__MakeWebWindow()
		self.__MakeCubeWindow()
		self.__MakeCubeResultWindow()
		
		
		# ACCESSORY_REFINE_ADD_METIN_STONE
		self.__MakeItemSelectWindow()
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		self.questButtonList = []
		self.whisperButtonList = []
		self.whisperDialogDict = {}
		self.privateShopAdvertisementBoardDict = {}

		self.wndMessenger.InitializeHandler()

		self.wndInventory.SetItemToolTip(self.tooltipItem)

		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.SetItemToolTip(self.tooltipItem)
			self.wndDragonSoulRefine.SetItemToolTip(self.tooltipItem)

		self.wndSafebox.SetItemToolTip(self.tooltipItem)
		self.wndCube.SetItemToolTip(self.tooltipItem)
		self.wndCubeResult.SetItemToolTip(self.tooltipItem)

		# ITEM_MALL
		self.wndMall.SetItemToolTip(self.tooltipItem)
		# END_OF_ITEM_MALL

		self.wndCharacter.SetSkillToolTip(self.tooltipSkill)
		self.wndTaskBar.SetItemToolTip(self.tooltipItem)
		self.wndTaskBar.SetSkillToolTip(self.tooltipSkill)
		self.wndGuild.SetSkillToolTip(self.tooltipSkill)

		# ACCESSORY_REFINE_ADD_METIN_STONE
		self.wndItemSelect.SetItemToolTip(self.tooltipItem)
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		self.dlgShop.SetItemToolTip(self.tooltipItem)
		self.dlgExchange.SetItemToolTip(self.tooltipItem)
		self.privateShopBuilder.SetItemToolTip(self.tooltipItem)

		self.__InitWhisper()
		self.DRAGON_SOUL_IS_QUALIFIED = False

	def MakeHyperlinkTooltip(self, hyperlink):
		tokens = hyperlink.split(":")
		if tokens and len(tokens):
			type = tokens[0]
			if "item" == type:
				self.hyperlinkItemTooltip.SetHyperlinkItem(tokens)

	## Make Windows & Dialogs
	################################

	def Close(self):
		window = getattr(self, "wndDevTestLab", None)
		if window:
			window.Close()
		self.wndDevTestLab = None
		if getattr(self,"wndSealVault",None):
			self.wndSealVault.Destroy()
			self.wndSealVault=None
		if getattr(self,"wndRuneCircle",None):
			self.wndRuneCircle.Hide()
			self.wndRuneCircle=None
		if getattr(self,"wndRuneHud",None):
			self.wndRuneHud.Destroy()
			self.wndRuneHud=None
		if getattr(self,"wndAchievement",None):
			self.wndAchievement.Destroy()
			self.wndAchievement=None
		if getattr(self,"wndMemory",None):
			self.wndMemory.Destroy()
			self.wndMemory=None
		if getattr(self,"wndAttrRefine",None):
			self.wndAttrRefine.Destroy()
			self.wndAttrRefine=None
		if getattr(self,"wndDungeonHud",None):
			self.wndDungeonHud.Destroy()
			self.wndDungeonHud=None
		if getattr(self,"wndEmblemHud",None):
			self.wndEmblemHud.Destroy()
			self.wndEmblemHud=None
		if getattr(self,"wndSkillMark",None):
			self.wndSkillMark.Destroy()
			self.wndSkillMark=None
		if getattr(self,"wndContract",None):
			self.wndContract.Destroy()
			self.wndContract=None
		if getattr(self,"wndMailbox",None):
			self.wndMailbox.Destroy()
			self.wndMailbox=None
		if getattr(self,"wndAccountStorage",None):
			self.wndAccountStorage.Destroy()
			self.wndAccountStorage=None
		if getattr(self,"wndMaterialStorage",None):
			self.wndMaterialStorage.Destroy()
			self.wndMaterialStorage = None
		if self.wndSystemHub:
			self.wndSystemHub.Destroy()
			self.wndSystemHub = None
		if getattr(self, "wndExplorationMap", None):
			self.wndExplorationMap.Destroy()
			self.wndExplorationMap = None
		if getattr(self, "wndDPSMeter", None):
			self.wndDPSMeter.Destroy()
			self.wndDPSMeter = None
		if getattr(self, "wndDeathRecap", None):
			self.wndDeathRecap.Destroy()
			self.wndDeathRecap = None
		if getattr(self, "wndBuildProfiles", None):
			self.wndBuildProfiles.Destroy()
			self.wndBuildProfiles = None
		if getattr(self, "wndMobInfo", None):
			self.wndMobInfo.Destroy()
			self.wndMobInfo = None
		if getattr(self, "wndJourneyGuide", None):
			self.wndJourneyGuide.Destroy()
			self.wndJourneyGuide = None
		if getattr(self, "wndTitleBadge", None):
			self.wndTitleBadge.Destroy()
			self.wndTitleBadge = None
		if getattr(self, "wndLFG", None):
			self.wndLFG.Destroy()
			self.wndLFG = None
		if self.dlgWhisperWithoutTarget:
			self.dlgWhisperWithoutTarget.Destroy()
			del self.dlgWhisperWithoutTarget

		if "QuestCurtain" in uiQuest.QuestDialog.__dict__:
			uiQuest.QuestDialog.QuestCurtain.Close()

		if self.wndQuestWindow:
			for key, eachQuestWindow in list(self.wndQuestWindow.items()):
				eachQuestWindow.nextCurtainMode = -1
				eachQuestWindow.CloseSelf()
				eachQuestWindow = None
		self.wndQuestWindow = {}

		if self.wndChat:
			self.wndChat.Destroy()

		if self.wndTaskBar:
			self.wndTaskBar.Destroy()
		
		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Destroy()
			
		if self.wndEnergyBar:
			self.wndEnergyBar.Destroy()

		if self.wndCharacter:
			self.wndCharacter.Destroy()

		if self.wndInventory:
			self.wndInventory.Destroy()
			
		if self.wndDragonSoul:
			self.wndDragonSoul.Destroy()

		if self.wndDragonSoulRefine:
			self.wndDragonSoulRefine.Destroy()

		if self.dlgExchange:
			self.dlgExchange.Destroy()

		if self.dlgPointReset:
			self.dlgPointReset.Destroy()

		if self.dlgShop:
			self.dlgShop.Destroy()

		if self.dlgRestart:
			self.dlgRestart.Destroy()

		if self.dlgSystem:
			self.dlgSystem.Destroy()

		if self.dlgPassword:
			self.dlgPassword.Destroy()

		if self.wndMiniMap:
			self.wndMiniMap.Destroy()

		if self.wndSafebox:
			self.wndSafebox.Destroy()

		if self.wndWeb:
			self.wndWeb.Destroy()
			self.wndWeb = None

		if self.wndMall:
			self.wndMall.Destroy()

		if self.wndParty:
			self.wndParty.Destroy()

		if self.wndHelp:
			self.wndHelp.Destroy()

		if self.wndCube:
			self.wndCube.Destroy()
			
		if self.wndCubeResult:
			self.wndCubeResult.Destroy()

		if self.wndMessenger:
			self.wndMessenger.Destroy()

		if self.wndGuild:
			self.wndGuild.Destroy()

		if self.privateShopBuilder:
			self.privateShopBuilder.Destroy()

		if self.dlgRefineNew:
			self.dlgRefineNew.Destroy()

		if self.wndGuildBuilding:
			self.wndGuildBuilding.Destroy()

		if self.wndGameButton:
			self.wndGameButton.Destroy()

		# ITEM_MALL
		if self.mallPageDlg:
			self.mallPageDlg.Destroy()
		# END_OF_ITEM_MALL

		if self.wndSwitchbot:
			self.wndSwitchbot.Destroy()
			self.wndSwitchbot = None
		if self.wndLootFilter:
			self.wndLootFilter.Destroy()
			self.wndLootFilter = None
		if self.wndStarMap:
			self.wndStarMap.Destroy()
			self.wndStarMap = None
		if self.wndBiologist:
			self.wndBiologist.Destroy()
			self.wndBiologist = None
		if self.wndDungeonInfo:
			self.wndDungeonInfo.Destroy()
			self.wndDungeonInfo = None
		if self.wndBattlePass:
			self.wndBattlePass.Destroy()
			self.wndBattlePass = None
		if self.wndOfflineShop:
			self.wndOfflineShop.Destroy()
			self.wndOfflineShop = None
		if self.wndAlternativeArtsHUD:
			self.wndAlternativeArtsHUD.Destroy()
			self.wndAlternativeArtsHUD = None
		if self.wndLiveLoot:
			self.wndLiveLoot.Destroy()
			self.wndLiveLoot = None

		self.wndChatLog.Destroy()
		for btn in self.questButtonList:
			btn.SetEvent(0)
		for btn in self.whisperButtonList:
			btn.SetEvent(0)
		for dlg in list(self.whisperDialogDict.values()):
			dlg.Destroy()
		for brd in list(self.guildScoreBoardDict.values()):
			brd.Destroy()
		for dlg in list(self.equipmentDialogDict.values()):
			dlg.Destroy()

		# ITEM_MALL
		del self.mallPageDlg
		# END_OF_ITEM_MALL

		del self.wndGuild
		del self.wndMessenger
		del self.wndUICurtain
		del self.wndChat
		del self.wndTaskBar
		if self.wndExpandedTaskBar:
			del self.wndExpandedTaskBar
		del self.wndEnergyBar
		del self.wndCharacter
		del self.wndInventory
		if self.wndDragonSoul:
			del self.wndDragonSoul
		if self.wndDragonSoulRefine:
			del self.wndDragonSoulRefine
		del self.dlgExchange
		del self.dlgPointReset
		del self.dlgShop
		del self.dlgRestart
		del self.dlgSystem
		del self.dlgPassword
		del self.hyperlinkItemTooltip
		del self.tooltipItem
		del self.tooltipSkill
		del self.wndMiniMap
		del self.wndSafebox
		del self.wndMall
		del self.wndParty
		del self.wndHelp
		del self.wndCube
		del self.wndCubeResult
		del self.privateShopBuilder
		del self.inputDialog
		del self.wndChatLog
		del self.dlgRefineNew
		del self.wndGuildBuilding
		del self.wndGameButton
		del self.tipBoard
		del self.bigBoard
		del self.wndItemSelect

		self.questButtonList = []
		self.whisperButtonList = []
		self.whisperDialogDict = {}
		self.privateShopAdvertisementBoardDict = {}
		self.guildScoreBoardDict = {}
		self.equipmentDialogDict = {}

		uiChat.DestroyChatInputSetWindow()

	## Skill
	def OnUseSkill(self, slotIndex, coolTime):
		self.wndCharacter.OnUseSkill(slotIndex, coolTime)
		self.wndTaskBar.OnUseSkill(slotIndex, coolTime)
		self.wndGuild.OnUseSkill(slotIndex, coolTime)

	def OnActivateSkill(self, slotIndex):
		self.wndCharacter.OnActivateSkill(slotIndex)
		self.wndTaskBar.OnActivateSkill(slotIndex)

	def OnDeactivateSkill(self, slotIndex):
		self.wndCharacter.OnDeactivateSkill(slotIndex)
		self.wndTaskBar.OnDeactivateSkill(slotIndex)

	def OnChangeCurrentSkill(self, skillSlotNumber):
		self.wndTaskBar.OnChangeCurrentSkill(skillSlotNumber)

	def	SkillClearCoolTime(self, slotIndex):
		self.wndCharacter.SkillClearCoolTime(slotIndex)
		self.wndTaskBar.SkillClearCoolTime(slotIndex)

	def SelectMouseButtonEvent(self, dir, event):
		self.wndTaskBar.SelectMouseButtonEvent(dir, event)

	## Refresh
	def RefreshAlignment(self):
		self.wndCharacter.RefreshAlignment()

	def RefreshStatus(self):
		self.wndTaskBar.RefreshStatus()
		self.wndCharacter.RefreshStatus()
		self.wndInventory.RefreshStatus()
		if self.wndEnergyBar:
			self.wndEnergyBar.RefreshStatus()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.RefreshStatus()

	def RefreshStamina(self):
		self.wndTaskBar.RefreshStamina()

	def RefreshSkill(self):
		self.wndCharacter.RefreshSkill()
		self.wndTaskBar.RefreshSkill()

	def RefreshInventory(self):
		self.wndTaskBar.RefreshQuickSlot()
		self.wndInventory.RefreshItemSlot()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.RefreshItemSlot()

	def RefreshCharacter(self): ## Refresh character face in Character page, full body in Inventory page, etc.
		self.wndCharacter.RefreshCharacter()
		self.wndTaskBar.RefreshQuickSlot()

	def RefreshQuest(self):
		self.wndCharacter.RefreshQuest()

	def RefreshSafebox(self):
		self.wndSafebox.RefreshSafebox()

	# ITEM_MALL
	def RefreshMall(self):
		self.wndMall.RefreshMall()

	def OpenItemMall(self):
		if not self.mallPageDlg:
			self.mallPageDlg = uiShop.MallPageDialog()

		self.mallPageDlg.Open()
	# END_OF_ITEM_MALL

	def RefreshMessenger(self):
		self.wndMessenger.RefreshMessenger()

	def RefreshGuildInfoPage(self):
		self.wndGuild.RefreshGuildInfoPage()

	def RefreshGuildBoardPage(self):
		self.wndGuild.RefreshGuildBoardPage()

	def RefreshGuildMemberPage(self):
		self.wndGuild.RefreshGuildMemberPage()

	def RefreshGuildMemberPageGradeComboBox(self):
		self.wndGuild.RefreshGuildMemberPageGradeComboBox()

	def RefreshGuildSkillPage(self):
		self.wndGuild.RefreshGuildSkillPage()

	def RefreshGuildGradePage(self):
		self.wndGuild.RefreshGuildGradePage()

	def DeleteGuild(self):
		self.wndMessenger.ClearGuildMember()
		self.wndGuild.DeleteGuild()

	def OnBlockMode(self, mode):
		self.dlgSystem.OnBlockMode(mode)

	## Calling Functions
	# PointReset
	def OpenPointResetDialog(self):
		self.dlgPointReset.Show()
		self.dlgPointReset.SetTop()

	def ClosePointResetDialog(self):
		self.dlgPointReset.Close()

	# Shop
	def OpenShopDialog(self, vid):
		self.wndInventory.Show()
		self.wndInventory.SetTop()
		self.dlgShop.Open(vid)
		self.dlgShop.SetTop()

	def CloseShopDialog(self):
		self.dlgShop.Close()

	def RefreshShopDialog(self):
		self.dlgShop.Refresh()

	## Quest
	def OpenCharacterWindowQuestPage(self):
		self.wndCharacter.Show()
		self.wndCharacter.SetState("QUEST")

	def OpenQuestWindow(self, skin, idx):

		wnds = ()

		q = uiQuest.QuestDialog(skin, idx)
		q.SetWindowName("QuestWindow" + str(idx))
		q.Show()
		if skin:
			q.Lock()
			wnds = self.__HideWindows()

			# UNKNOWN_UPDATE
			q.AddOnDoneEvent(lambda tmp_self, args=wnds: self.__ShowWindows(args))
			# END_OF_UNKNOWN_UPDATE

		if skin:
			q.AddOnCloseEvent(q.Unlock)
		q.AddOnCloseEvent(lambda key = self.wndQuestWindowNewKey:ui.__mem_func__(self.RemoveQuestDialog)(key))
		self.wndQuestWindow[self.wndQuestWindowNewKey] = q

		self.wndQuestWindowNewKey = self.wndQuestWindowNewKey + 1

		# END_OF_UNKNOWN_UPDATE
		
	def RemoveQuestDialog(self, key):
		del self.wndQuestWindow[key]

	## Exchange
	def StartExchange(self):
		self.dlgExchange.OpenDialog()
		self.dlgExchange.Refresh()

	def EndExchange(self):
		self.dlgExchange.CloseDialog()

	def RefreshExchange(self):
		self.dlgExchange.Refresh()

	## Party
	def AddPartyMember(self, pid, name):
		self.wndParty.AddPartyMember(pid, name)

		self.__ArrangeQuestButton()

	def UpdatePartyMemberInfo(self, pid):
		self.wndParty.UpdatePartyMemberInfo(pid)

	def RemovePartyMember(self, pid):
		self.wndParty.RemovePartyMember(pid)

		## Quest position adjustment
		self.__ArrangeQuestButton()

	def LinkPartyMember(self, pid, vid):
		self.wndParty.LinkPartyMember(pid, vid)

	def UnlinkPartyMember(self, pid):
		self.wndParty.UnlinkPartyMember(pid)

	def UnlinkAllPartyMember(self):
		self.wndParty.UnlinkAllPartyMember()

	def ExitParty(self):
		self.wndParty.ExitParty()

		## Quest position adjustment
		self.__ArrangeQuestButton()

	def PartyHealReady(self):
		self.wndParty.PartyHealReady()

	def ChangePartyParameter(self, distributionMode):
		self.wndParty.ChangePartyParameter(distributionMode)

	def ChangePartyLootMode(self, mode):
		if self.wndParty:
			self.wndParty.ChangePartyLootMode(mode)

	## Safebox
	def AskSafeboxPassword(self):
		if self.wndSafebox.IsShow():
			return

		# SAFEBOX_PASSWORD
		self.dlgPassword.SetTitle(localeInfo.PASSWORD_TITLE)
		self.dlgPassword.SetSendMessage("/safebox_password ")
		# END_OF_SAFEBOX_PASSWORD

		self.dlgPassword.ShowDialog()

	def OpenSafeboxWindow(self, size):
		self.dlgPassword.CloseDialog()
		self.wndSafebox.ShowWindow(size)

	def RefreshSafeboxMoney(self):
		self.wndSafebox.RefreshSafeboxMoney()

	def CommandCloseSafebox(self):
		self.wndSafebox.CommandCloseSafebox()

	# ITEM_MALL
	def AskMallPassword(self):
		if self.wndMall.IsShow():
			return
		self.dlgPassword.SetTitle(localeInfo.MALL_PASSWORD_TITLE)
		self.dlgPassword.SetSendMessage("/mall_password ")
		self.dlgPassword.ShowDialog()

	def OpenMallWindow(self, size):
		self.dlgPassword.CloseDialog()
		self.wndMall.ShowWindow(size)

	def CommandCloseMall(self):
		self.wndMall.CommandCloseMall()
	# END_OF_ITEM_MALL

	## Guild
	def OnStartGuildWar(self, guildSelf, guildOpp):
		self.wndGuild.OnStartGuildWar(guildSelf, guildOpp)

		guildWarScoreBoard = uiGuild.GuildWarScoreBoard()
		guildWarScoreBoard.Open(guildSelf, guildOpp)
		guildWarScoreBoard.Show()
		self.guildScoreBoardDict[uiGuild.GetGVGKey(guildSelf, guildOpp)] = guildWarScoreBoard

	def OnEndGuildWar(self, guildSelf, guildOpp):
		self.wndGuild.OnEndGuildWar(guildSelf, guildOpp)

		key = uiGuild.GetGVGKey(guildSelf, guildOpp)

		if key not in self.guildScoreBoardDict:
			return

		self.guildScoreBoardDict[key].Destroy()
		del self.guildScoreBoardDict[key]

	# GUILDWAR_MEMBER_COUNT
	def UpdateMemberCount(self, gulidID1, memberCount1, guildID2, memberCount2):
		key = uiGuild.GetGVGKey(gulidID1, guildID2)

		if key not in self.guildScoreBoardDict:
			return

		self.guildScoreBoardDict[key].UpdateMemberCount(gulidID1, memberCount1, guildID2, memberCount2)
	# END_OF_GUILDWAR_MEMBER_COUNT

	def OnRecvGuildWarPoint(self, gainGuildID, opponentGuildID, point):
		key = uiGuild.GetGVGKey(gainGuildID, opponentGuildID)
		if key not in self.guildScoreBoardDict:
			return

		guildBoard = self.guildScoreBoardDict[key]
		guildBoard.SetScore(gainGuildID, opponentGuildID, point)

	## PK Mode
	def OnChangePKMode(self):
		self.wndCharacter.RefreshAlignment()
		self.dlgSystem.OnChangePKMode()

	## Refine
	def OpenRefineDialog(self, targetItemPos, nextGradeItemVnum, cost, prob, type):
		self.dlgRefineNew.Open(targetItemPos, nextGradeItemVnum, cost, prob, type)

	def AppendMaterialToRefineDialog(self, vnum, count):
		self.dlgRefineNew.AppendMaterial(vnum, count)

	## Show & Hide
	def ShowDefaultWindows(self):
		self.wndTaskBar.Show()
		self.wndMiniMap.Show()
		self.wndMiniMap.ShowMiniMap()
		if self.wndEnergyBar:
			self.wndEnergyBar.Show()

	def ShowAllWindows(self):
		self.wndTaskBar.Show()
		self.wndCharacter.Show()
		self.wndInventory.Show()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.Show()
			self.wndDragonSoulRefine.Show()
		self.wndChat.Show()
		self.wndMiniMap.Show()
		if self.wndEnergyBar:
			self.wndEnergyBar.Show()
		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Show()
			self.wndExpandedTaskBar.SetTop()

	def HideAllWindows(self):
		if getattr(self, "wndExplorationMap", None):
			self.wndExplorationMap.Close()
		if self.wndSystemHub:
			self.wndSystemHub.Close()
		if self.wndTaskBar:
			self.wndTaskBar.Hide()
		
		if self.wndEnergyBar:
			self.wndEnergyBar.Hide()

		if self.wndCharacter:
			self.wndCharacter.Hide()

		if self.wndInventory:
			self.wndInventory.Hide()
			
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.Hide()
			self.wndDragonSoulRefine.Hide()

		if self.wndChat:
			self.wndChat.Hide()

		if self.wndMiniMap:
			self.wndMiniMap.Hide()

		if self.wndMessenger:
			self.wndMessenger.Hide()

		if self.wndGuild:
			self.wndGuild.Hide()
			
		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Hide()
 

	def ShowMouseImage(self):
		self.wndTaskBar.ShowMouseImage()

	def HideMouseImage(self):
		self.wndTaskBar.HideMouseImage()

	def ToggleChat(self):
		if True == self.wndChat.IsEditMode():
			self.wndChat.CloseChat()
		else:
			# Chat input disabled when webpage is open
			if self.wndWeb and self.wndWeb.IsShow():
				pass
			else:
				self.wndChat.OpenChat()

	def IsOpenChat(self):
		return self.wndChat.IsEditMode()

	def SetChatFocus(self):
		self.wndChat.SetChatFocus()

	def OpenRestartDialog(self):
		self.dlgRestart.OpenDialog()
		self.dlgRestart.SetTop()

	def CloseRestartDialog(self):
		self.dlgRestart.Close()

	def ToggleSystemDialog(self):
		if False == self.dlgSystem.IsShow():
			self.dlgSystem.OpenDialog()
			self.dlgSystem.SetTop()
		else:
			self.dlgSystem.Close()

	def OpenSystemDialog(self):
		self.dlgSystem.OpenDialog()
		self.dlgSystem.SetTop()

	def ToggleMessenger(self):
		if self.wndMessenger.IsShow():
			self.wndMessenger.Hide()
		else:
			self.wndMessenger.SetTop()
			self.wndMessenger.Show()

	def ToggleMiniMap(self):
		if app.IsPressed(app.DIK_LSHIFT) or app.IsPressed(app.DIK_RSHIFT):
			if False == self.wndMiniMap.isShowMiniMap():
				self.wndMiniMap.ShowMiniMap()
				self.wndMiniMap.SetTop()
			else:
				self.wndMiniMap.HideMiniMap()

		else:
			self.wndMiniMap.ToggleAtlasWindow()

	def PressMKey(self):
		if app.IsPressed(app.DIK_LALT) or app.IsPressed(app.DIK_RALT):
			self.ToggleMessenger()

		else:
			self.ToggleMiniMap()

	def SetMapName(self, mapName):
		self.wndMiniMap.SetMapName(mapName)

	def MiniMapScaleUp(self):
		self.wndMiniMap.ScaleUp()

	def MiniMapScaleDown(self):
		self.wndMiniMap.ScaleDown()

	def ToggleCharacterWindow(self, state):
		if False == player.IsObserverMode():
			if False == self.wndCharacter.IsShow():
				self.OpenCharacterWindowWithState(state)
			else:
				if state == self.wndCharacter.GetState():
					self.wndCharacter.OverOutItem()
					self.wndCharacter.Hide()
				else:
					self.wndCharacter.SetState(state)

	def OpenCharacterWindowWithState(self, state):
		if False == player.IsObserverMode():
			self.wndCharacter.SetState(state)
			self.wndCharacter.Show()
			self.wndCharacter.SetTop()

	def ToggleCharacterWindowStatusPage(self):
		self.ToggleCharacterWindow("STATUS")

	def ToggleMailboxWindow(self):
		if not getattr(app,"ENABLE_MAILBOX",False):return
		if not getattr(self,"wndMailbox",None):
			import uimailbox
			self.wndMailbox=uimailbox.MailboxWindow()
		if self.wndMailbox.IsShow():self.wndMailbox.Close()
		else:self.wndMailbox.Open()

	def OnMailbox(self,*args):
		if getattr(self,"wndMailbox",None):self.wndMailbox.Receive(*args)

	def ToggleAccountStorageWindow(self):
		if not getattr(app,"ENABLE_ACCOUNT_STORAGE",False):return
		if not getattr(self,"wndAccountStorage",None):
			import uiaccountstorage
			self.wndAccountStorage=uiaccountstorage.AccountWindow()
		if self.wndAccountStorage.IsShow():self.wndAccountStorage.Close()
		else:self.wndAccountStorage.Open()

	def OnAccountStorage(self,*args):
		if getattr(self,"wndAccountStorage",None):self.wndAccountStorage.Receive(*args)

	def ToggleMaterialStorageWindow(self):
		if not getattr(app,"ENABLE_MATERIAL_STORAGE",False): return
		if not getattr(self,"wndMaterialStorage",None):
			import uimaterialstorage
			self.wndMaterialStorage = uimaterialstorage.MaterialWindow()
		if self.wndMaterialStorage.IsShow(): self.wndMaterialStorage.Close()
		else: self.wndMaterialStorage.Open()

	def OnMaterialStorage(self,*args):
		if getattr(self,"wndMaterialStorage",None): self.wndMaterialStorage.Receive(*args)

	def ToggleInventoryWindow(self):
		if False == player.IsObserverMode():
			if False == self.wndInventory.IsShow():
				self.wndInventory.Show()
				self.wndInventory.SetTop()
			else:
				self.wndInventory.OverOutItem()
				self.wndInventory.Close()
	
	def ToggleExpandedButton(self):
		if False == player.IsObserverMode():
			if False == self.wndExpandedTaskBar.IsShow():
				self.wndExpandedTaskBar.Show()
				self.wndExpandedTaskBar.SetTop()
			else:
				self.wndExpandedTaskBar.Close()
	
	# Dragon soul
	def DragonSoulActivate(self, deck):
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.ActivateDragonSoulByExtern(deck)

	def DragonSoulDeactivate(self):
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.DeactivateDragonSoul()

	def Highligt_Item(self, inven_type, inven_pos):
		if player.DRAGON_SOUL_INVENTORY == inven_type:
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				self.wndDragonSoul.HighlightSlot(inven_pos)

	def DragonSoulGiveQuilification(self):
		self.DRAGON_SOUL_IS_QUALIFIED = True
		self.wndExpandedTaskBar.SetToolTipText(uiTaskBar.ExpandedTaskBar.BUTTON_DRAGON_SOUL, uiScriptLocale.TASKBAR_DRAGON_SOUL)

	def ToggleSealVaultWindow(self):
		if not getattr(app,"ENABLE_SEAL_VAULT",False) or player.IsObserverMode():return
		if not getattr(self,"wndSealVault",None):
			import uisealvault
			self.wndSealVault=uisealvault.SealVaultWindow()
			self.wndSealVault.SetMemoryEvent(ui.__mem_func__(self.ToggleMemoryWindow))
			if getattr(self,"wndMemory",None):self.wndSealVault.SetMemoryState(self.wndMemory.tiers,self.wndMemory.slots)
		if self.wndSealVault.IsShow():self.wndSealVault.Close()
		else:self.wndSealVault.Open()

	def OnSealVault(self,*args):
		if getattr(self,"wndSealVault",None):self.wndSealVault.Receive(*args)

	# Rün Çemberi (K29)
	def ToggleRuneCircleWindow(self):
		if not getattr(app,"ENABLE_RUNE_CIRCLE",False) or player.IsObserverMode():return
		if not getattr(self,"wndRuneCircle",None):
			import uirunecircle
			self.wndRuneCircle=uirunecircle.RuneCircleWindow()
			if getattr(self,"runeState",None):self.wndRuneCircle.OnState(self.runeState)
		if self.wndRuneCircle.IsShow():self.wndRuneCircle.Close()
		else:self.wndRuneCircle.Open()

	def OnRuneResult(self,*args):
		if getattr(self,"wndRuneCircle",None):self.wndRuneCircle.OnResult(*args)

	def OnRuneState(self,slots):
		self.runeState=slots
		if getattr(self,"wndRuneCircle",None):self.wndRuneCircle.OnState(slots)
		if not getattr(self,"wndRuneHud",None):
			import uirunehud
			self.wndRuneHud=uirunehud.RuneHud()
		self.wndRuneHud.SetState(slots)

	def OnRuneFx(self,action,slot,vid,x,y,radius):
		# The client core already drew the world effect (vfx_profile.txt "rune" lines); the HUD flashes the rune.
		if getattr(self,"wndRuneHud",None):self.wndRuneHud.OnFire(slot)

	def _AchievementWindow(self):
		if not getattr(self,"wndAchievement",None):
			import uiachievement
			self.wndAchievement=uiachievement.AchievementWindow()
		return self.wndAchievement

	def ToggleAchievementWindow(self):
		if not getattr(app,"ENABLE_ACHIEVEMENTS",False) or player.IsObserverMode():return
		window=self._AchievementWindow()
		if window.IsShow():window.Close()
		else:window.Open()

	def OnAchievement(self,*args):
		if getattr(app,"ENABLE_ACHIEVEMENTS",False):self._AchievementWindow().Receive(*args)

	def _MemoryWindow(self):
		if not getattr(self,"wndMemory",None):
			import uimemory
			self.wndMemory=uimemory.MemoryWindow()
		return self.wndMemory

	def ToggleMemoryWindow(self):
		if not getattr(app,"ENABLE_MEMORIES",False) or player.IsObserverMode():return
		window=self._MemoryWindow()
		if window.IsShow():window.Close()
		else:window.Open()

	def OnMemory(self,*args):
		if not getattr(app,"ENABLE_MEMORIES",False):return
		self._MemoryWindow().Receive(*args)
		if len(args)>=7 and getattr(self,"wndSealVault",None):self.wndSealVault.SetMemoryState(args[2],args[3:7])

	def _AttrRefineWindow(self):
		if not getattr(self,"wndAttrRefine",None):
			import uiattrrefine
			self.wndAttrRefine=uiattrrefine.AttrRefineWindow()
		return self.wndAttrRefine

	def ToggleAttrRefineWindow(self):
		if not getattr(app,"ENABLE_ATTR_REFINE",False) or player.IsObserverMode():return
		window=self._AttrRefineWindow()
		if window.IsShow():window.Close()
		else:window.Open()

	def OnAttrRefine(self,*args):
		if getattr(app,"ENABLE_ATTR_REFINE",False):self._AttrRefineWindow().Receive(*args)

	def OnDungeonHud(self,*args):
		if not getattr(app,"ENABLE_DUNGEON_FLOW",False):return
		if not getattr(self,"wndDungeonHud",None):
			import uidungeonhud
			self.wndDungeonHud=uidungeonhud.DungeonHud()
		self.wndDungeonHud.SetState(*args)

	def OnEmblemState(self,*args):
		if not getattr(app,"ENABLE_EMBLEM_V2",False):return
		if not getattr(self,"wndEmblemHud",None):
			import uiemblemhud
			self.wndEmblemHud=uiemblemhud.EmblemHud()
		self.wndEmblemHud.SetState(*args)

	def _SkillMarkWindow(self):
		if not getattr(self,"wndSkillMark",None):
			import uiskillmark
			self.wndSkillMark=uiskillmark.SkillMarkWindow()
		return self.wndSkillMark

	def ToggleSkillMarkWindow(self):
		if not getattr(app,"ENABLE_SKILL_MARKS",False) or player.IsObserverMode():return
		window=self._SkillMarkWindow()
		if window.IsShow():window.Close()
		else:window.Open()

	def OnSkillMark(self,*args):
		if getattr(app,"ENABLE_SKILL_MARKS",False):self._SkillMarkWindow().Receive(*args)

	def _ContractWindow(self):
		if not getattr(self,"wndContract",None):
			import uicontract
			self.wndContract=uicontract.ContractWindow()
			self.wndContract.SetAchievementEvent(ui.__mem_func__(self.ToggleAchievementWindow))
		return self.wndContract

	def ToggleContractWindow(self):
		if not getattr(app,"ENABLE_CONTRACTS",False) or player.IsObserverMode():return
		window=self._ContractWindow()
		if window.IsShow():window.Close()
		else:window.Open()

	def OnContract(self,*args):
		if getattr(app,"ENABLE_CONTRACTS",False):self._ContractWindow().Receive(*args)

	def TryEmblemTempo(self,localSlot):
		hud=getattr(self,"wndEmblemHud",None)
		return bool(hud) and hud.TryTempo(localSlot)

	def ToggleDragonSoulWindow(self):
		# K20: the Dragon Soul button opens the Seal Vault once Dragon Souls are retired.
		if getattr(app,"ENABLE_SEAL_VAULT",False):
			self.ToggleSealVaultWindow()
			return
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoul.IsShow():
					if self.DRAGON_SOUL_IS_QUALIFIED:
						self.wndDragonSoul.Show()
					else:
						try:
							self.wndPopupDialog.SetText(localeInfo.DRAGON_SOUL_UNQUALIFIED)
							self.wndPopupDialog.Open()
						except:
							self.wndPopupDialog = uiCommon.PopupDialog()
							self.wndPopupDialog.SetText(localeInfo.DRAGON_SOUL_UNQUALIFIED)
							self.wndPopupDialog.Open()
				else:
					self.wndDragonSoul.Close()
		
	def ToggleDragonSoulWindowWithNoInfo(self):
		if getattr(app,"ENABLE_SEAL_VAULT",False):
			self.ToggleSealVaultWindow()
			return
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoul.IsShow():
					if self.DRAGON_SOUL_IS_QUALIFIED:
						self.wndDragonSoul.Show()
				else:
					self.wndDragonSoul.Close()
				
	def FailDragonSoulRefine(self, reason, inven_type, inven_pos):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.RefineFail(reason, inven_type, inven_pos)
 
	def SucceedDragonSoulRefine(self, inven_type, inven_pos):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.RefineSucceed(inven_type, inven_pos)
 
	def OpenDragonSoulRefineWindow(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.Show()
					if None != self.wndDragonSoul:
						if False == self.wndDragonSoul.IsShow():
							self.wndDragonSoul.Show()

	def CloseDragonSoulRefineWindow(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.Close()

	# Dragon soul end
	
	def ToggleGuildWindow(self):
		if not self.wndGuild.IsShow():
			if self.wndGuild.CanOpen():
				self.wndGuild.Open()
			else:
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GUILD_YOU_DO_NOT_JOIN)
		else:
			self.wndGuild.OverOutItem()
			self.wndGuild.Hide()

	def ToggleChatLogWindow(self):
		if self.wndChatLog.IsShow():
			self.wndChatLog.Hide()
		else:
			self.wndChatLog.Show()

	def CheckGameButton(self):
		if self.wndGameButton:
			self.wndGameButton.CheckGameButton()

	def __OnClickStatusPlusButton(self):
		self.ToggleCharacterWindow("STATUS")

	def __OnClickSkillPlusButton(self):
		self.ToggleCharacterWindow("SKILL")

	def __OnClickQuestButton(self):
		self.ToggleCharacterWindow("QUEST")

	def __OnClickHelpButton(self):
		player.SetPlayTime(1)
		self.CheckGameButton()
		self.OpenHelpWindow()

	def __OnClickBuildButton(self):
		self.BUILD_OpenWindow()

	def OpenHelpWindow(self):
		self.wndUICurtain.Show()
		self.wndHelp.Open()

	def CloseHelpWindow(self):
		self.wndUICurtain.Hide()
		self.wndHelp.Close()

	def OpenWebWindow(self, url):
		self.wndWeb.Open(url)

		# Close chat when opening webpage
		self.wndChat.CloseChat()

	# show GIFT
	def ShowGift(self):
		self.wndTaskBar.ShowGift()
	    	
	def CloseWbWindow(self):
		self.wndWeb.Close()

	def OpenCubeWindow(self):
		self.wndCube.Open()

		if FALSE == self.wndInventory.IsShow():
			self.wndInventory.Show()

	def UpdateCubeInfo(self, gold, itemVnum, count):
		self.wndCube.UpdateInfo(gold, itemVnum, count)

	def CloseCubeWindow(self):
		self.wndCube.Close()

	def FailedCubeWork(self):
		self.wndCube.Refresh()

	def SucceedCubeWork(self, itemVnum, count):
		self.wndCube.Clear()

		print(("Cube crafting successful! [%d:%d]" % (itemVnum, count)))

		if 0: # Skip showing result message
			self.wndCubeResult.SetPosition(*self.wndCube.GetGlobalPosition())
			self.wndCubeResult.SetCubeResultItem(itemVnum, count)
			self.wndCubeResult.Open()
			self.wndCubeResult.SetTop()

	def __HideWindows(self):
		hideWindows = self.wndTaskBar,\
						self.wndCharacter,\
						self.wndInventory,\
						self.wndMiniMap,\
						self.wndGuild,\
						self.wndMessenger,\
						self.wndChat,\
						self.wndParty,\
						self.wndGameButton,

		if self.wndEnergyBar:
			hideWindows += self.wndEnergyBar,
 			
		if self.wndExpandedTaskBar:
			hideWindows += self.wndExpandedTaskBar,
 			
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			hideWindows += self.wndDragonSoul,\
						self.wndDragonSoulRefine,

		hideWindows = [x for x in hideWindows if x.IsShow()]

		list([x.Hide() for x in hideWindows])

		import sys

		# MR-11: Suppress quest button when quest dialog is open to prevent quest button flashing
		self.questButtonSuppressed = True
		# MR-11: -- END OF -- Suppress quest button when quest dialog is open to prevent quest button flashing

		self.HideAllQuestButton()
		self.HideAllWhisperButton()

		if self.wndChat.IsEditMode():
			self.wndChat.CloseChat()

		return hideWindows

	def __ShowWindows(self, wnds):
		import sys

		list([x.Show() for x in wnds])

		# MR-11: Suppress quest button when quest dialog is open to prevent quest button flashing
		self.questButtonSuppressed = False
		# MR-11: -- END OF -- Suppress quest button when quest dialog is open to prevent quest button flashing

		global IsQBHide

		if not IsQBHide:
			self.ShowAllQuestButton()
		else:
			self.HideAllQuestButton()

		self.ShowAllWhisperButton()

	def BINARY_OpenAtlasWindow(self):
		# The engine calls this whenever a quest marks a target, including every target restored at
		# sign-in. The area map no longer pops up; a short chat line points to it instead.
		now = app.GetTime()
		first = getattr(self, "atlasNoticeStart", None)
		if first is None:
			self.atlasNoticeStart = first = now
		if now - first < 15.0 or now - getattr(self, "atlasNoticeAt", -999.0) < 30.0:
			return
		self.atlasNoticeAt = now
		chat.AppendChat(chat.CHAT_TYPE_INFO, getattr(localeInfo, "ATLAS_NEW_TARGET", "A new target is marked on the area map."))

	def BINARY_SetObserverMode(self, flag):
		self.wndGameButton.SetObserverMode(flag)

	# ACCESSORY_REFINE_ADD_METIN_STONE
	def BINARY_OpenSelectItemWindow(self):
		self.wndItemSelect.Open()
	# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

	#####################################################################################
	### Private Shop ###

	def OpenPrivateShopInputNameDialog(self):
		#if player.IsInSafeArea():
		#	chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.CANNOT_OPEN_PRIVATE_SHOP_IN_SAFE_AREA)
		#	return

		inputDialog = uiCommon.InputDialog()
		inputDialog.SetTitle(localeInfo.PRIVATE_SHOP_INPUT_NAME_DIALOG_TITLE)
		inputDialog.SetMaxLength(32)
		inputDialog.SetAcceptEvent(ui.__mem_func__(self.OpenPrivateShopBuilder))
		inputDialog.SetCancelEvent(ui.__mem_func__(self.ClosePrivateShopInputNameDialog))
		inputDialog.Open()
		self.inputDialog = inputDialog

	def ClosePrivateShopInputNameDialog(self):
		self.inputDialog = None
		return True

	def OpenPrivateShopBuilder(self):

		if not self.inputDialog:
			return True

		if not len(self.inputDialog.GetText()):
			return True

		self.privateShopBuilder.Open(self.inputDialog.GetText())
		self.ClosePrivateShopInputNameDialog()
		return True

	def AppearPrivateShop(self, vid, text):

		board = uiPrivateShopBuilder.PrivateShopAdvertisementBoard()
		board.Open(vid, text)

		self.privateShopAdvertisementBoardDict[vid] = board

	def DisappearPrivateShop(self, vid):

		if vid not in self.privateShopAdvertisementBoardDict:
			return

		del self.privateShopAdvertisementBoardDict[vid]
		uiPrivateShopBuilder.DeleteADBoard(vid)

	#####################################################################################
	### Equipment ###

	def OpenEquipmentDialog(self, vid):
		dlg = uiEquipmentDialog.EquipmentDialog()
		dlg.SetItemToolTip(self.tooltipItem)
		dlg.SetCloseEvent(ui.__mem_func__(self.CloseEquipmentDialog))
		dlg.Open(vid)

		self.equipmentDialogDict[vid] = dlg

	def SetEquipmentDialogItem(self, vid, slotIndex, vnum, count):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogItem(slotIndex, vnum, count)

	def SetEquipmentDialogSocket(self, vid, slotIndex, socketIndex, value):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogSocket(slotIndex, socketIndex, value)

	def SetEquipmentDialogAttr(self, vid, slotIndex, attrIndex, type, value):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogAttr(slotIndex, attrIndex, type, value)

	def CloseEquipmentDialog(self, vid):
		if not vid in self.equipmentDialogDict:
			return
		del self.equipmentDialogDict[vid]

	#####################################################################################

	#####################################################################################
	### Quest ###	
	def BINARY_ClearQuest(self, index):
		btn = self.__FindQuestButton(index)

		if 0 != btn:
			self.__DestroyQuestButton(btn)		
	
	def RecvQuest(self, index, name):
		# QUEST_LETTER_IMAGE
		self.BINARY_RecvQuest(index, name, "file", localeInfo.GetLetterImageName())
		# END_OF_QUEST_LETTER_IMAGE

	def BINARY_RecvQuest(self, index, name, iconType, iconName):

		btn = self.__FindQuestButton(index)
		if 0 != btn:
			self.__DestroyQuestButton(btn)

		btn = uiWhisper.QuestButton()

		# QUEST_LETTER_IMAGE
		## Quest image replacement
		import item

		# MR-7: Fix quest letter icon flashing
		if "item" == iconType:
			item.SelectItem(int(iconName))
			buttonImageFileName = item.GetIconImageFileName()
		else:
			buttonImageFileName = iconName

		if "highlight" == iconType:
			btn.SetUpVisual("locale/ymir_ui/highlighted_quest.tga")
			btn.SetOverVisual("locale/ymir_ui/highlighted_quest_r.tga")
			btn.SetDownVisual("locale/ymir_ui/highlighted_quest_r.tga")
		elif uimodern.ENABLED:
			# Quest scroll medallion of the Yeşim icon set instead of the old letter.
			btn.SetUpVisual("d:/ymir work/ui/modern/menu_quest_default.tga")
			btn.SetOverVisual("d:/ymir work/ui/modern/menu_quest_hover.tga")
			btn.SetDownVisual("d:/ymir work/ui/modern/menu_quest_pressed.tga")
			btn._modernTextButton = False   # an icon, not a text button: keep the quest name label under it
		else:
			btn.SetUpVisual(localeInfo.GetLetterCloseImageName())
			btn.SetOverVisual(localeInfo.GetLetterOpenImageName())
			btn.SetDownVisual(localeInfo.GetLetterOpenImageName())

		if "highlight" != iconType:
			btn.Flash()
		# MR-7: -- END OF -- Fix quest letter icon flashing
		# END_OF_QUEST_LETTER_IMAGE

		if app.IsRTL():
			btn.SetToolTipText(name, 0, 35)
			btn.ToolTipText.SetHorizontalAlignCenter()
		else:
			btn.SetToolTipText(name, -20, 35)
			btn.ToolTipText.SetHorizontalAlignLeft()

		btn.SetEvent(ui.__mem_func__(self.__StartQuest), btn)

		# MR-1: Hide quest button when quest dialog is open to prevent quest button flashing
		if IsQBHide or self.questButtonSuppressed:
			btn.Hide()
		else:
			btn.Show()
		# MR-1: -- END OF -- Hide quest button when quest dialog is open to prevent quest button flashing

		btn.index = index
		btn.name = name

		self.questButtonList.insert(0, btn)
		self.__ArrangeQuestButton()

		#chat.AppendChat(chat.CHAT_TYPE_NOTICE, localeInfo.QUEST_APPEND)

	def __ArrangeQuestButton(self):
		screenWidth = wndMgr.GetScreenWidth()
		screenHeight = wndMgr.GetScreenHeight()

		## Quest position adjustment
		if self.wndParty.IsShow():
			xPos = 100 + 30
		else:
			xPos = 20

		if app.IsRTL():
			xPos = xPos + 15

		yPos = 170 * screenHeight // 600
		yCount = (screenHeight - 330) // 63
		count = 0

		for btn in self.questButtonList:
			btn.SetPosition(xPos + (int(count // yCount) * 100), yPos + (count % yCount * 63))
	
			count += 1

			global IsQBHide

			# MR-1: Hide quest button when quest dialog is open to prevent quest button flashing
			if IsQBHide or self.questButtonSuppressed:
				btn.Hide()
			else:
				btn.Show()
			# MR-1: -- END OF -- Hide quest button when quest dialog is open to prevent quest button flashing

	def __StartQuest(self, btn):
		event.QuestButtonClick(btn.index)
		self.__DestroyQuestButton(btn)

	def __FindQuestButton(self, index):
		for btn in self.questButtonList:
			if btn.index == index:
				return btn

		return 0

	def __DestroyQuestButton(self, btn):
		btn.SetEvent(0)
		self.questButtonList.remove(btn)
		self.__ArrangeQuestButton()

	def HideAllQuestButton(self):
		for btn in self.questButtonList:
			btn.Hide()

	def ShowAllQuestButton(self):
		for btn in self.questButtonList:
			btn.Show()
	#####################################################################################

	#####################################################################################
	### Whisper ###

	def __InitWhisper(self):
		chat.InitWhisper(self)

	## Opens unnamed whisper dialog when "Send Message" is clicked in chat window
	## Managed separately from WhisperDialogDict because it has no name
	def OpenWhisperDialogWithoutTarget(self):
		if not self.dlgWhisperWithoutTarget:
			dlgWhisper = uiWhisper.WhisperDialog(self.MinimizeWhisperDialog, self.CloseWhisperDialog)
			dlgWhisper.BindInterface(self)
			dlgWhisper.LoadDialog()
			dlgWhisper.OpenWithoutTarget(self.RegisterTemporaryWhisperDialog)
			dlgWhisper.SetPosition(self.windowOpenPosition*30,self.windowOpenPosition*30)
			dlgWhisper.Show()
			self.dlgWhisperWithoutTarget = dlgWhisper

			self.windowOpenPosition = (self.windowOpenPosition+1) % 5

		else:
			self.dlgWhisperWithoutTarget.SetTop()
			self.dlgWhisperWithoutTarget.OpenWithoutTarget(self.RegisterTemporaryWhisperDialog)

	## Adds window to WhisperDialogDict when name is determined in unnamed dialog
	def RegisterTemporaryWhisperDialog(self, name):
		if not self.dlgWhisperWithoutTarget:
			return

		btn = self.__FindWhisperButton(name)
		if 0 != btn:
			self.__DestroyWhisperButton(btn)

		elif name in self.whisperDialogDict:
			oldDialog = self.whisperDialogDict[name]
			oldDialog.Destroy()
			del self.whisperDialogDict[name]

		self.whisperDialogDict[name] = self.dlgWhisperWithoutTarget
		self.dlgWhisperWithoutTarget.OpenWithTarget(name)
		self.dlgWhisperWithoutTarget = None
		self.__CheckGameMaster(name)

	## Opens whisper window directly with name when "1:1 Chat" is clicked in character menu
	def OpenWhisperDialog(self, name):
		if name not in self.whisperDialogDict:
			dlg = self.__MakeWhisperDialog(name)
			dlg.OpenWithTarget(name)
			dlg.chatLine.SetFocus()
			dlg.Show()

			self.__CheckGameMaster(name)
			btn = self.__FindWhisperButton(name)
			if 0 != btn:
				self.__DestroyWhisperButton(btn)

	## Shows button when receiving message from another character
	def RecvWhisper(self, name):
		if name not in self.whisperDialogDict:
			btn = self.__FindWhisperButton(name)
			if 0 == btn:
				btn = self.__MakeWhisperButton(name)
				btn.Flash()

				chat.AppendChat(chat.CHAT_TYPE_NOTICE, localeInfo.RECEIVE_MESSAGE % (name))

			else:
				btn.Flash()
		elif self.IsGameMasterName(name):
			dlg = self.whisperDialogDict[name]
			dlg.SetGameMasterLook()

	def MakeWhisperButton(self, name):
		self.__MakeWhisperButton(name)

	## Opens window when button is clicked
	def ShowWhisperDialog(self, btn):
		try:
			self.__MakeWhisperDialog(btn.name)
			dlgWhisper = self.whisperDialogDict[btn.name]
			dlgWhisper.OpenWithTarget(btn.name)
			dlgWhisper.Show()
			self.__CheckGameMaster(btn.name)
		except:
			import dbg
			dbg.TraceError("interface.ShowWhisperDialog - Failed to find key")

		## Reset button
		self.__DestroyWhisperButton(btn)

	## Called when minimize command is executed in WhisperDialog window
	## Minimizes the window
	def MinimizeWhisperDialog(self, name):

		if 0 != name:
			self.__MakeWhisperButton(name)

		self.CloseWhisperDialog(name)

	## Called when close command is executed in WhisperDialog window
	## Destroys the window
	def CloseWhisperDialog(self, name):

		if 0 == name:

			if self.dlgWhisperWithoutTarget:
				self.dlgWhisperWithoutTarget.Destroy()
				self.dlgWhisperWithoutTarget = None

			return

		try:
			dlgWhisper = self.whisperDialogDict[name]
			dlgWhisper.Destroy()
			del self.whisperDialogDict[name]
		except:
			import dbg
			dbg.TraceError("interface.CloseWhisperDialog - Failed to find key")

	## Rearranges buttons when button count changes
	def __ArrangeWhisperButton(self):
		screenWidth = wndMgr.GetScreenWidth()
		screenHeight = wndMgr.GetScreenHeight()
	
		xPos = screenWidth - 70
		yPos = 170 * screenHeight // 600
		yCount = (screenHeight - 330) // 63
		#yCount = (screenHeight - 285) // 63

		count = 0

		for button in self.whisperButtonList:
			button.SetPosition(xPos + (int(count // yCount) * -50), yPos + (count % yCount * 63))

			count += 1

	## Finds and returns Whisper button by name
	## Buttons are not stored in dictionary because sorting would lose order
	## This prevents tooltips from being covered by other buttons
	def __FindWhisperButton(self, name):
		for button in self.whisperButtonList:
			if button.name == name:
				return button

		return 0

	## Creates window
	def __MakeWhisperDialog(self, name):
		dlgWhisper = uiWhisper.WhisperDialog(self.MinimizeWhisperDialog, self.CloseWhisperDialog)
		dlgWhisper.BindInterface(self)
		dlgWhisper.LoadDialog()
		dlgWhisper.SetPosition(self.windowOpenPosition*30,self.windowOpenPosition*30)
		self.whisperDialogDict[name] = dlgWhisper

		self.windowOpenPosition = (self.windowOpenPosition+1) % 5

		return dlgWhisper

	## Creates button
	def __MakeWhisperButton(self, name):
		whisperButton = uiWhisper.WhisperButton()
		whisperButton.SetUpVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		whisperButton.SetOverVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		whisperButton.SetDownVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		if self.IsGameMasterName(name):
			whisperButton.SetToolTipTextWithColor(name, 0xffffa200)
		else:
			whisperButton.SetToolTipText(name)
		whisperButton.ToolTipText.SetHorizontalAlignCenter()
		whisperButton.SetEvent(ui.__mem_func__(self.ShowWhisperDialog), whisperButton)
		whisperButton.Show()
		whisperButton.name = name

		self.whisperButtonList.insert(0, whisperButton)
		self.__ArrangeWhisperButton()

		return whisperButton

	def __DestroyWhisperButton(self, button):
		button.SetEvent(0)
		self.whisperButtonList.remove(button)
		self.__ArrangeWhisperButton()

	def HideAllWhisperButton(self):
		for btn in self.whisperButtonList:
			btn.Hide()

	def ShowAllWhisperButton(self):
		for btn in self.whisperButtonList:
			btn.Show()

	def __CheckGameMaster(self, name):
		if name not in self.listGMName:
			return
		if name in self.whisperDialogDict:
			dlg = self.whisperDialogDict[name]
			dlg.SetGameMasterLook()

	def RegisterGameMasterName(self, name):
		if name in self.listGMName:
			return
		self.listGMName[name] = "GM"

	def IsGameMasterName(self, name):
		if name in self.listGMName:
			return True
		else:
			return False

	#####################################################################################

	#####################################################################################
	### Guild Building ###

	def BUILD_OpenWindow(self):
		self.wndGuildBuilding = uiGuild.BuildGuildBuildingWindow()
		self.wndGuildBuilding.Open()
		self.wndGuildBuilding.wnds = self.__HideWindows()
		self.wndGuildBuilding.SetCloseEvent(ui.__mem_func__(self.BUILD_CloseWindow))

	def BUILD_CloseWindow(self):
		self.__ShowWindows(self.wndGuildBuilding.wnds)
		self.wndGuildBuilding = None

	def BUILD_OnUpdate(self):
		if not self.wndGuildBuilding:
			return

		if self.wndGuildBuilding.IsPositioningMode():
			import background
			x, y, z = background.GetPickingPoint()
			self.wndGuildBuilding.SetBuildingPosition(x, y, z)

	def BUILD_OnMouseLeftButtonDown(self):
		if not self.wndGuildBuilding:
			return

		# GUILD_BUILDING
		if self.wndGuildBuilding.IsPositioningMode():
			self.wndGuildBuilding.SettleCurrentPosition()
			return True
		elif self.wndGuildBuilding.IsPreviewMode():
			pass
		else:
			return True
		# END_OF_GUILD_BUILDING
		return False

	def BUILD_OnMouseLeftButtonUp(self):
		if not self.wndGuildBuilding:
			return

		if not self.wndGuildBuilding.IsPreviewMode():
			return True

		return False

	def BULID_EnterGuildArea(self, areaID):
		# GUILD_BUILDING
		mainCharacterName = player.GetMainCharacterName()
		masterName = guild.GetGuildMasterName()

		if mainCharacterName != masterName:
			return

		if areaID != player.GetGuildID():
			return
		# END_OF_GUILD_BUILDING

		self.wndGameButton.ShowBuildButton()

	def BULID_ExitGuildArea(self, areaID):
		self.wndGameButton.HideBuildButton()

	#####################################################################################

	def IsEditLineFocus(self):
		if self.ChatWindow.chatLine.IsFocus():
			return 1

		if self.ChatWindow.chatToLine.IsFocus():
			return 1

		return 0

	def EmptyFunction(self):
		pass

	def UseDSSButtonEffect(self, enable):
		if self.wndInventory:
			self.wndInventory.UseDSSButtonEffect(enable)

	def ToggleSystemHub(self):
		if not getattr(app, "ENABLE_MODERN_UI", False):
			return
		if not self.wndSystemHub:
			try:
				import uisystemhub
				self.wndSystemHub = uisystemhub.SystemHub(self)
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[System Hub Error] " + str(e))
				return
		if self.wndSystemHub.IsShow():
			self.wndSystemHub.Close()
		else:
			self.wndSystemHub.Open()

	def ToggleExplorationMapWindow(self):
		if not self.wndExplorationMap:
			try:
				import uiexplorationmap
				self.wndExplorationMap = uiexplorationmap.ExplorationMapWindow(self)
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Keşif Haritası Hatası] " + str(e))
				return
		if self.wndExplorationMap.IsShow():
			self.wndExplorationMap.Close()
		else:
			self.wndExplorationMap.Open()

	def ToggleDPSMeterWindow(self):
		import chrmgr
		if not hasattr(chrmgr, "GetDPSStats"):
			return
		if not self.wndDPSMeter:
			try:
				import uidpsmeter
				self.wndDPSMeter = uidpsmeter.DPSMeterWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[DPS Ölçer Hatası] " + str(e))
				return
		if self.wndDPSMeter.IsShow():
			self.wndDPSMeter.Close()
		else:
			self.wndDPSMeter.Open()

	def OpenDeathRecapWindow(self):
		import chrmgr
		if not hasattr(chrmgr, "GetDeathRecap"):
			return
		if not self.wndDeathRecap:
			try:
				import uideathrecap
				self.wndDeathRecap = uideathrecap.DeathRecapWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Ölüm Analizi Hatası] " + str(e))
				return
		self.wndDeathRecap.Open()

	def ToggleBuildProfilesWindow(self):
		if not self.wndBuildProfiles:
			try:
				import uibuildprofiles
				self.wndBuildProfiles = uibuildprofiles.BuildProfilesWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Build Profilleri Hatası] " + str(e))
				return
		if self.wndBuildProfiles.IsShow():
			self.wndBuildProfiles.Close()
		else:
			self.wndBuildProfiles.Open()

	def OpenMobInfoWindow(self, vid=0, vnum=0):
		if not self.wndMobInfo:
			try:
				import uimobinfo
				self.wndMobInfo = uimobinfo.MobInfoWindow(self)
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Canavar Bilgisi Hatası] " + str(e))
				return
		if vid > 0:
			self.wndMobInfo.OpenForVID(vid)
		elif vnum > 0:
			self.wndMobInfo.OpenForVnum(vnum)

	def ToggleJourneyGuideWindow(self):
		if not self.wndJourneyGuide:
			try:
				import uiwhattodo
				self.wndJourneyGuide = uiwhattodo.JourneyGuideWindow(self)
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Yolculuk Rehberi Hatası] " + str(e))
				return
		if self.wndJourneyGuide.IsShow():
			self.wndJourneyGuide.Close()
		else:
			self.wndJourneyGuide.Open()

	def OnTitleList(self, sequence, owned, selected):
		if self.wndTitleBadge:
			self.wndTitleBadge.OnServerList(sequence, owned, selected)

	def ToggleTitleBadgeWindow(self):
		if not self.wndTitleBadge:
			try:
				import uititlebadge
				self.wndTitleBadge = uititlebadge.TitleBadgeWindow(self)
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Unvan Penceresi Hatası] " + str(e))
				return
		if self.wndTitleBadge.IsShow():
			self.wndTitleBadge.Close()
		else:
			self.wndTitleBadge.Open()

	def OnLfgResult(self, sequence, action, status, entries, applicants):
		if self.wndLFG:
			self.wndLFG.OnServerResult(sequence, action, status, entries, applicants)

	def ToggleLFGWindow(self):
		if not self.wndLFG:
			try:
				import uilfg
				self.wndLFG = uilfg.LFGWindow(self)
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Grup Bulucu Hatası] " + str(e))
				return
		if self.wndLFG.IsShow():
			self.wndLFG.Close()
		else:
			self.wndLFG.Open()

	def ToggleSwitchbot(self):
		if not self.wndSwitchbot:
			try:
				import uiswitchbot
				self.wndSwitchbot = uiswitchbot.SwitchbotWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Switchbot Error] " + str(e))
				return
		if self.wndSwitchbot.IsShow():
			self.wndSwitchbot.Close()
		else:
			self.wndSwitchbot.Show()

	def OnSwitchbotUpdate(self, subheader, slot_index, active, reason, switch_count, cur_attrs):
		if self.wndSwitchbot:
			self.wndSwitchbot.OnServerUpdate(subheader, slot_index, active, reason, switch_count, cur_attrs)

	def ToggleLootFilter(self):
		if not self.wndLootFilter:
			try:
				import uilootfilter
				self.wndLootFilter = uilootfilter.LootFilterWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[LootFilter Error] " + str(e))
				return
		if self.wndLootFilter.IsShow():
			self.wndLootFilter.Close()
		else:
			self.wndLootFilter.Show()

	def ToggleStarMapWindow(self):
		if not self.wndStarMap:
			try:
				import uistarmap
				self.wndStarMap = uistarmap.StarMapWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[StarMap Error] " + str(e))
				return
		if self.wndStarMap.IsShow():
			self.wndStarMap.Close()
		else:
			self.wndStarMap.Show()

	def ToggleParagonWindow(self, state="BASE"):
		self.ToggleStarMapWindow()

	def OnStarMapUpdate(self, mastery_level, mastery_exp, mastery_next_exp, star_points, respec_count, active_nodes, build_slots):
		if not self.wndStarMap:
			try:
				import uistarmap
				self.wndStarMap = uistarmap.StarMapWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[StarMap Error] " + str(e))
				return
		self.wndStarMap.UpdateData(mastery_level, mastery_exp, mastery_next_exp, star_points, respec_count, active_nodes, build_slots)

	def ToggleBiologistWindow(self):
		if not self.wndBiologist:
			try:
				import uibiologist
				self.wndBiologist = uibiologist.BiologistWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Biologist Error] " + str(e))
				return
		if self.wndBiologist.IsShow():
			self.wndBiologist.Close()
		else:
			self.wndBiologist.Open()

	def OnBiologistUpdate(self, missionId, curCount, maxCount, remainSec, itemVnum, soulStoneVnum, hasElixir, inSoulStonePhase, needChoice, reqLevel):
		if not self.wndBiologist:
			try:
				import uibiologist
				self.wndBiologist = uibiologist.BiologistWindow()
			except Exception as e:
				return
		self.wndBiologist.UpdateData(missionId, curCount, maxCount, remainSec, itemVnum, soulStoneVnum, hasElixir, inSoulStonePhase, needChoice, reqLevel)

	def ToggleDungeonInfoWindow(self):
		if not self.wndDungeonInfo:
			try:
				import uidungeoninfo
				self.wndDungeonInfo = uidungeoninfo.DungeonInfoWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[DungeonInfo Error] " + str(e))
				return
		if self.wndDungeonInfo.IsShow():
			self.wndDungeonInfo.Close()
		else:
			self.wndDungeonInfo.Open()

	def OnDungeonInfoUpdate(self, dIndex, minLv, maxLv, partyType, ticketVnum, ticketCount, remainCd, bossVnum, isAvail):
		if not self.wndDungeonInfo:
			try:
				import uidungeoninfo
				self.wndDungeonInfo = uidungeoninfo.DungeonInfoWindow()
			except Exception as e:
				return
		self.wndDungeonInfo.UpdateDungeon(dIndex, minLv, maxLv, partyType, ticketVnum, ticketCount, remainCd, bossVnum, isAvail)

	def OnDungeonJournalResult(self, operation, sequence, status, rows):
		if self.wndDungeonInfo and hasattr(self.wndDungeonInfo, "OnJournalResult"):
			self.wndDungeonInfo.OnJournalResult(operation, sequence, status, rows)

	def ToggleBattlePassWindow(self):
		if not self.wndBattlePass:
			try:
				import uibattlepass
				self.wndBattlePass = uibattlepass.BattlePassWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[BattlePass Error] " + str(e))
				return
		if self.wndBattlePass.IsShow():
			self.wndBattlePass.Close()
		else:
			self.wndBattlePass.Open()

	def OnBattlePassSummary(self, curTier, curExp, isPremium, maskFree, maskPrem):
		if not self.wndBattlePass:
			try:
				import uibattlepass
				self.wndBattlePass = uibattlepass.BattlePassWindow()
			except Exception as e:
				return
		self.wndBattlePass.UpdateSummary(curTier, curExp, isPremium, maskFree, maskPrem)

	def OnBattlePassMission(self, mId, curProg, maxCount, expReward, period=0, name=""):
		if not self.wndBattlePass:
			try:
				import uibattlepass
				self.wndBattlePass = uibattlepass.BattlePassWindow()
			except Exception as e:
				return
		self.wndBattlePass.UpdateMission(mId, curProg, maxCount, expReward, period, name)

	def OnBattlePassSeason(self, seasonId, active, daysLeft):
		if not self.wndBattlePass:
			import uibattlepass
			self.wndBattlePass = uibattlepass.BattlePassWindow()
		self.wndBattlePass.UpdateSeason(seasonId, active, daysLeft)

	def OnBattlePassTier(self, tier, reqExp, vnum, count):
		if not self.wndBattlePass:
			import uibattlepass
			self.wndBattlePass = uibattlepass.BattlePassWindow()
		self.wndBattlePass.UpdateTier(tier, reqExp, vnum, count)

	def ToggleOfflineShopWindow(self):
		if not self.wndOfflineShop:
			try:
				import uiofflineshop
				self.wndOfflineShop = uiofflineshop.OfflineShopWindow()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[OfflineShop Error] " + str(e))
				return
		if self.wndOfflineShop.IsShow():
			self.wndOfflineShop.Close()
		else:
			self.wndOfflineShop.Open()

	def OnOfflineShopMyInfo(self, hasShop, earnedGold, remainSec, shopTitle):
		if not self.wndOfflineShop:
			try:
				import uiofflineshop
				self.wndOfflineShop = uiofflineshop.OfflineShopWindow()
			except Exception as e:
				return
		self.wndOfflineShop.SetMyInfo(hasShop, earnedGold, remainSec, shopTitle)

	def OnOfflineShopMyItem(self, itemId, vnum, count, price):
		if not self.wndOfflineShop:
			try:
				import uiofflineshop
				self.wndOfflineShop = uiofflineshop.OfflineShopWindow()
			except Exception as e:
				return
		self.wndOfflineShop.AddMyItem(itemId, vnum, count, price)

	def OnOfflineShopClearSearch(self):
		if not self.wndOfflineShop:
			try:
				import uiofflineshop
				self.wndOfflineShop = uiofflineshop.OfflineShopWindow()
			except Exception as e:
				return
		self.wndOfflineShop.ClearSearchResults()

	def OnMarketHistory(self, vnum, days, entries):
		window = getattr(self, "wndOfflineShop", None)
		if window and hasattr(window, "SetMarketHistory"):
			window.SetMarketHistory(vnum, days, entries)

	def OnOfflineShopSearchResult(self, itemId, ownerId, ownerName, shopName, vnum, count, price):
		if not self.wndOfflineShop:
			try:
				import uiofflineshop
				self.wndOfflineShop = uiofflineshop.OfflineShopWindow()
			except Exception as e:
				return
		self.wndOfflineShop.AddSearchResult(itemId, ownerId, ownerName, shopName, vnum, count, price)

	def ToggleAlternativeArtsHUD(self):
		# With the seal engine the old Arts HUD is gone; the key opens the Hüner Damgaları window.
		if getattr(app,"ENABLE_SKILL_MARKS",False):
			self.ToggleSkillMarkWindow()
			return
		if not hasattr(self, 'wndAlternativeArtsHUD') or not self.wndAlternativeArtsHUD:
			try:
				import uiAlternativeArts
				self.wndAlternativeArtsHUD = uiAlternativeArts.AlternativeArtsHUD()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Arts HUD Error] " + str(e))
				return
		if self.wndAlternativeArtsHUD.IsShow():
			self.wndAlternativeArtsHUD.Hide()
		else:
			self.wndAlternativeArtsHUD.Show()

	def UpdateAlternativeArtStatus(self, artType, stacks, maxStacks, charges, maxCharges, durationRemain, maxDuration):
		if not hasattr(self, 'wndAlternativeArtsHUD') or not self.wndAlternativeArtsHUD:
			try:
				import uiAlternativeArts
				self.wndAlternativeArtsHUD = uiAlternativeArts.AlternativeArtsHUD()
			except Exception as e:
				return
		self.wndAlternativeArtsHUD.UpdateArtStatus(artType, stacks, maxStacks, charges, maxCharges, durationRemain, maxDuration)

	def ToggleLiveLootWindow(self):
		if not hasattr(self, 'wndLiveLoot') or not self.wndLiveLoot:
			try:
				import uiLiveLoot
				self.wndLiveLoot = uiLiveLoot.LiveLootAnalyzer()
			except Exception as e:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[LiveLoot Error] " + str(e))
				return
		if self.wndLiveLoot.IsShow():
			self.wndLiveLoot.Hide()
		else:
			self.wndLiveLoot.Show()

	def RecordLootDrop(self, itemName, count=1):
		if hasattr(self, 'wndLiveLoot') and self.wndLiveLoot:
			self.wndLiveLoot.RecordDrop(itemName, count)

	def RecordLootYang(self, amount):
		if hasattr(self, 'wndLiveLoot') and self.wndLiveLoot:
			self.wndLiveLoot.RecordYang(amount)

	def ToggleDevTestLabWindow(self):
		import net
		if not hasattr(net, "SendDevTestLab"):
			return
		window = getattr(self, "wndDevTestLab", None)
		if window is None:
			import uidevtestlab
			window = self.wndDevTestLab = uidevtestlab.DevTestLabWindow()
		if window.IsShow():
			window.Close()
		else:
			window.Open()

	def UpdateDevTestLab(self, status, *args):
		window = getattr(self, "wndDevTestLab", None)
		if window is None:
			import uidevtestlab
			window = self.wndDevTestLab = uidevtestlab.DevTestLabWindow()
		window.UpdateInfo(*args)
		if status:
			import chat
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Test laboratuvari istegi reddedildi (durum %d)." % status)

	def ToggleEmblemWindow(self):
		# Emblems live in the Seal Vault; the old client-only emblem mock is gone.
		if getattr(app,"ENABLE_SEAL_VAULT",False):
			self.ToggleSealVaultWindow()

	def OnWardrobeResult(self, sequence, action, status, bodyLook, weaponLook, looks):
		if getattr(self, "wndWardrobe", None):
			self.wndWardrobe.OnServerResult(sequence, action, status, bodyLook, weaponLook, looks)

	def ToggleWardrobeWindow(self):
		if not hasattr(self, 'wndWardrobe') or not self.wndWardrobe:
			try:
				import uiwardrobe
				self.wndWardrobe = uiwardrobe.WardrobeWindow()
			except Exception as e:
				import chat
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Gardırop Hatası] " + str(e))
				return
		if self.wndWardrobe.IsShow():
			self.wndWardrobe.Close()
		else:
			self.wndWardrobe.Open()

	def TogglePhotoModeWindow(self):
		if not hasattr(self, 'wndPhotoMode') or not self.wndPhotoMode:
			try:
				import uiphotomode
				self.wndPhotoMode = uiphotomode.PhotoModeWindow()
				self.wndPhotoMode.BindInterface(self)
			except Exception as e:
				import chat
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Fotoğraf Modu Hatası] " + str(e))
				return
		if self.wndPhotoMode.IsShow():
			self.wndPhotoMode.Close()
		else:
			self.wndPhotoMode.Open(self)

	def ToggleSeasonPassWindow(self):
		self.ToggleBattlePassWindow()

	def OnEventCalendarResult(self, sequence, serverTime, utcOffsetMin, activeExp, activeDrop, activeGold, rows):
		if getattr(self, "wndEventCalendar", None):
			self.wndEventCalendar.OnServerResult(sequence, serverTime, utcOffsetMin, activeExp, activeDrop, activeGold, rows)

	def ToggleEventCalendarWindow(self):
		if not hasattr(self, 'wndEventCalendar') or not self.wndEventCalendar:
			try:
				import uieventcalendar
				self.wndEventCalendar = uieventcalendar.EventCalendarWindow()
			except Exception as e:
				import chat
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Takvim Hatası] " + str(e))
				return
		if self.wndEventCalendar.IsShow():
			self.wndEventCalendar.Close()
		else:
			self.wndEventCalendar.Open()

	def OnGatheringHook(self, kind, timeType, toolLevel, sequence, windowMs, strikeStartMs, strikeLenMs, profile):
		if not getattr(self, "wndGathering", None):
			import uiminigamegathering
			self.wndGathering = uiminigamegathering.GatheringMinigameWindow()
		self.wndGathering.OnServerHook(kind, timeType, toolLevel, sequence, windowMs, strikeStartMs, strikeLenMs, profile)

	def OnFishingResult(self):
		if getattr(self, "wndGathering", None):
			self.wndGathering.OnFishingResult()

	def OnOxState(self, phase, round, maxRounds, answer, attenders, secondsLeft, question):
		if not getattr(self, "wndQuizOx", None):
			if phase == 0:
				return
			import uiquizox
			self.wndQuizOx = uiquizox.QuizOxWindow()
		self.wndQuizOx.OnServerState(phase, round, maxRounds, answer, attenders, secondsLeft, question)

	def ToggleQuizOxWindow(self):
		if not hasattr(self, 'wndQuizOx') or not self.wndQuizOx:
			try:
				import uiquizox
				self.wndQuizOx = uiquizox.QuizOxWindow()
			except Exception as e:
				import chat
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[OX Hatası] " + str(e))
				return
		if self.wndQuizOx.IsShow():
			self.wndQuizOx.Close()
		else:
			self.wndQuizOx.Open()

	def ToggleGatheringMinigame(self, mode=1):
		if not hasattr(self, 'wndGathering') or not self.wndGathering:
			try:
				import uiminigamegathering
				self.wndGathering = uiminigamegathering.GatheringMinigameWindow()
			except Exception as e:
				import chat
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Yan Meslek Hatası] " + str(e))
				return
		if self.wndGathering.IsShow():
			self.wndGathering.Close()
		else:
			self.wndGathering.Open(mode)

	def OnAncientPortal(self, sequence, action, status, mutatorA, mutatorB, cleared):
		if getattr(self, "wndAncientPortals", None):
			self.wndAncientPortals.OnServerInfo(sequence, action, status, mutatorA, mutatorB, cleared)

	def ToggleAncientPortalsWindow(self):
		if not hasattr(self, 'wndAncientPortals') or not self.wndAncientPortals:
			try:
				import uiancientportals
				self.wndAncientPortals = uiancientportals.AncientPortalsWindow()
			except Exception as e:
				import chat
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Geçit Hatası] " + str(e))
				return
		if self.wndAncientPortals.IsShow():
			self.wndAncientPortals.Close()
		else:
			self.wndAncientPortals.Open()

	def OnWaveDefense(self, sequence, status, phase, wave, maxWave, seal, alive, secondsLeft):
		if not getattr(self, "wndWaveDefense", None):
			if not phase:
				return
			import uiwavedefense
			self.wndWaveDefense = uiwavedefense.WaveDefenseWidget()
		self.wndWaveDefense.OnServerState(sequence, status, phase, wave, maxWave, seal, alive, secondsLeft)

	def ToggleWaveDefenseWidget(self):
		if not hasattr(self, 'wndWaveDefense') or not self.wndWaveDefense:
			try:
				import uiwavedefense
				self.wndWaveDefense = uiwavedefense.WaveDefenseWidget()
			except Exception as e:
				import chat
				chat.AppendChat(chat.CHAT_TYPE_INFO, "[Savunma Hatası] " + str(e))
				return
		if self.wndWaveDefense.IsShow():
			self.wndWaveDefense.Close()
		else:
			self.wndWaveDefense.Open()


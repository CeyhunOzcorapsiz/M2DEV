###################################################################################################
# Network

import app
import chr
import dbg
import net
import snd

import chr
import chrmgr
import background
import player
import playerSettingModule

import ui
import uiPhaseCurtain

import localeInfo

class PopupDialog(ui.ScriptWindow):
	# MR-15: Multiline dialog messages
	BASE_HEIGHT = 105
	BASE_WIDTH = 280
	BUTTON_Y = 63
	LINE_HEIGHT = 12
	# MR-15: -- END OF -- Multiline dialog messages

	def __init__(self):
		print("NEW POPUP DIALOG ----------------------------------------------------------------------------")
		ui.ScriptWindow.__init__(self)
		self.CloseEvent = 0

	def __del__(self):
		print("---------------------------------------------------------------------------- DELETE POPUP DIALOG ")
		ui.ScriptWindow.__del__(self)

	def LoadDialog(self):
		PythonScriptLoader = ui.PythonScriptLoader()
		PythonScriptLoader.LoadScriptFile(self, "UIScript/PopupDialog.py")

	def Open(self, Message, event = 0, ButtonName = None):
		if ButtonName is None:
			ButtonName = localeInfo.UI_CANCEL

		if True == self.IsShow():
			self.Close()

		self.Lock()
		self.SetTop()
		self.CloseEvent = event

		AcceptButton = self.GetChild("accept")
		AcceptButton.SetText(ButtonName)
		AcceptButton.SetEvent(ui.__mem_func__(self.Close))

		# MR-15: Multiline dialog messages
		messageWidget = self.GetChild("message")
		messageWidget.SetText(Message)

		extraH = len(messageWidget.extraLines) * self.LINE_HEIGHT + 2
		newH = self.BASE_HEIGHT + extraH
		self.SetSize(self.BASE_WIDTH, newH)
		self.GetChild("board").SetSize(self.BASE_WIDTH, newH)
		AcceptButton.SetPosition(0, self.BUTTON_Y + extraH)

		self.SetCenterPosition()
		self.UpdateRect()
		# MR-15: -- END OF -- Multiline dialog messages
		self.Show()

	def Close(self):

		if False == self.IsShow():
			self.CloseEvent = 0
			return

		self.Unlock()
		self.Hide()

		if 0 != self.CloseEvent:
			self.CloseEvent()
			self.CloseEvent = 0

	def Destroy(self):
		self.Close()
		self.ClearDictionary()

	def OnPressEscapeKey(self):
		self.Close()
		return True

	def OnIMEReturn(self):
		self.Close()
		return True

##
## Main Stream
##
class MainStream(object):
	isChrData=0	

	def __init__(self):
		print("NEWMAIN STREAM ----------------------------------------------------------------------------")
		net.SetHandler(self)
		net.SetTCPRecvBufferSize(128*1024)
		net.SetTCPSendBufferSize(4096)

		self.id=""
		self.pwd=""
		self.addr=""
		self.port=0
		self.account_addr=0
		self.account_port=0
		self.slot=0
		self.isAutoSelect=0
		self.isAutoLogin=0
		self.reconnector = None
		self.gamePID = 0
		self.gameAddress = ""
		self.gamePort = 0
		self.reconnectTableStage = None
		self.channelRealm = None
		self.channelID = 0
		self.channelPending = None
		self.channelSequence = 0
		self.channelMessage = ""

		self.curtain = 0
		self.curPhaseWindow = 0
		self.newPhaseWindow = 0

	def __del__(self):
		print("---------------------------------------------------------------------------- DELETE MAIN STREAM ")

	def Destroy(self):
		if self.reconnector:
			self.reconnector.Finish()
			self.reconnector = None
		if self.curPhaseWindow:
			self.curPhaseWindow.Close()
			self.curPhaseWindow = 0

		if self.newPhaseWindow:
			self.newPhaseWindow.Close()
			self.newPhaseWindow = 0

		self.popupWindow.Destroy()
		self.popupWindow = 0

		self.curtain = 0

	def Create(self):
		self.CreatePopupDialog()

		self.curtain = uiPhaseCurtain.PhaseCurtain()

	def SetPhaseWindow(self, newPhaseWindow):
		if self.newPhaseWindow:
			#print "Already in the process of changing to a new phase, skip", newPhaseWindow
			self.__ChangePhaseWindow()

		self.newPhaseWindow=newPhaseWindow

		if self.curPhaseWindow:
			#print "Change after fade out"
			self.curtain.FadeOut(self.__ChangePhaseWindow)
		else:
			#print "Change immediately if there's no current phase"
			self.__ChangePhaseWindow()

	def __ChangePhaseWindow(self):
		oldPhaseWindow=self.curPhaseWindow
		newPhaseWindow=self.newPhaseWindow
		self.curPhaseWindow=0
		self.newPhaseWindow=0

		if oldPhaseWindow:
			oldPhaseWindow.Close()

		if newPhaseWindow:
			newPhaseWindow.Open()

		self.curPhaseWindow=newPhaseWindow
		
		if self.curPhaseWindow:
			self.curtain.FadeIn()
		else:
			app.Exit()

	def CreatePopupDialog(self):
		self.popupWindow = PopupDialog()
		self.popupWindow.LoadDialog()
		self.popupWindow.SetCenterPosition()
		self.popupWindow.Hide()


	## SelectPhase
	##########################################################################################	
	def SetLoginPhase(self, recovering=False):
		self.channelPending = None
		if self.reconnector and not recovering:
			if self.ReconnectActive():
				net.CancelReconnectLogin()
			self.reconnector.Finish()
		net.Disconnect()

		import introLogin
		self.SetPhaseWindow(introLogin.LoginWindow(self))

	def OnNetworkDisconnect(self, wasGame):
		self.channelPending = None
		if self.ReconnectActive():
			self.reconnector.Failed()
			return
		import systemSetting
		if (wasGame and hasattr(net, "CancelReconnectLogin") and
				systemSetting.GetAutoReconnect() and self.gamePID and self.id and self.pwd and
				self.account_addr and self.account_port):
			import uireconnect
			self.SetLoginPhase(recovering=True)
			self.reconnector = uireconnect.ReconnectOverlay(self, self.gamePID)
		else:
			self.SetLoginPhase()

	def ReconnectActive(self):
		return self.reconnector is not None and self.reconnector.state.active

	def ChannelTargets(self):
		import channelsettings, serverInfo
		return channelsettings.Targets(self,serverInfo)

	def RequestChannelChange(self, channel):
		if not hasattr(net,"SendChannelTransfer") or self.ReconnectActive() or not self.gamePID or not self.id or not self.pwd:
			return False
		if not self.account_addr or not self.account_port or self.channelPending:
			return False
		targets=[row for row in self.ChannelTargets() if row[0]==channel]
		if len(targets)!=1: return False
		self.channelSequence=self.channelSequence%0xffffffff+1
		self.channelPending=(self.channelSequence,targets[0],app.GetTime()+3)
		if not net.SendChannelTransfer(channel,self.channelSequence):
			self.channelPending=None
			return False
		self.channelMessage="Sunucu onayı bekleniyor…"
		return True

	def CheckChannelTimeout(self):
		if self.channelPending and app.GetTime()>=self.channelPending[2]:
			self.channelPending=None
			self.channelMessage="Kanal onayı alınamadı. Bağlantını kontrol et."

	def OnChannelTransfer(self, sequence, channel, status):
		self.CheckChannelTimeout()
		pending=self.channelPending
		if not pending or (sequence,channel)!=(pending[0],pending[1][0]): return
		self.channelPending=None
		import channelsettings
		if not 0<=status<len(channelsettings.MESSAGES): return
		self.channelMessage=channelsettings.MESSAGES[status]
		if status!=0: return
		pid=self.gamePID
		self.addr,self.port=pending[1][2:4]
		import uireconnect
		self.SetLoginPhase(recovering=True)
		self.reconnector=uireconnect.ReconnectOverlay(self,pid)
		self.reconnector.channelTransfer=True
		self.reconnector.targetChannel=channel
		self.reconnector.SetTitleName("Kanal değiştiriliyor")

	def ReconnectFailure(self, fatal=False):
		if self.ReconnectActive():
			self.reconnector.Failed(fatal)
			return True
		return False

	def OnGameConnectFailure(self):
		if not self.ReconnectFailure():
			self.SetLoginPhase()

	def SameLogin_SetLoginPhase(self):
		self.channelPending = None
		if self.reconnector:
			if self.ReconnectActive():
				net.CancelReconnectLogin()
			self.reconnector.Finish()
		self.gamePID = 0
		net.Disconnect()
        
		import introLogin
		introInst = introLogin.LoginWindow(self)
		self.SetPhaseWindow(introInst)
		introInst.SameLogin_OpenUI()
		
	def SetSelectEmpirePhase(self):
		try:
			import introEmpire	
			self.SetPhaseWindow(introEmpire.SelectEmpireWindow(self))
		except:
			import exception
			exception.Abort("networkModule.SetSelectEmpirePhase")


	def SetReselectEmpirePhase(self):
		try:
			import introEmpire
			self.SetPhaseWindow(introEmpire.ReselectEmpireWindow(self))
		except:
			import exception
			exception.Abort("networkModule.SetReselectEmpirePhase")

	def SetSelectCharacterPhase(self):
		if self.ReconnectActive():
			# Server sends PHASE_SELECT before LOGIN_SUCCESS. Wait for its fresh table.
			self.reconnectTableStage = "select"
			return
		try:
			localeInfo.LoadLocaleData()
			import introSelect
			self.popupWindow.Close()
			self.SetPhaseWindow(introSelect.SelectCharacterWindow(self))
		except:
			import exception
			exception.Abort("networkModule.SetSelectCharacterPhase")

	def SetCreateCharacterPhase(self):
		try:
			import introCreate
			self.SetPhaseWindow(introCreate.CreateCharacterWindow(self))
		except:
			import exception
			exception.Abort("networkModule.SetCreateCharacterPhase")

	def SetTestGamePhase(self, x, y):
		try:
			import introLoading
			loadingPhaseWindow=introLoading.LoadingWindow(self)
			loadingPhaseWindow.LoadData(x, y)
			self.SetPhaseWindow(loadingPhaseWindow)
		except:
			import exception
			exception.Abort("networkModule.SetLoadingPhase")



	def SetLoadingPhase(self, verified=False):
		if self.ReconnectActive() and not verified:
			self.reconnectTableStage = "loading"
			return
		try:
			import introLoading
			self.SetPhaseWindow(introLoading.LoadingWindow(self))
		except:
			import exception
			exception.Abort("networkModule.SetLoadingPhase")

	def SetGamePhase(self):
		self.gamePID = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_ID)
		if hasattr(net, "GetGameConnectionAddress"):
			self.gameAddress, self.gamePort = net.GetGameConnectionAddress()
		if self.reconnector:
			if self.ReconnectActive() and getattr(self.reconnector,"channelTransfer",False):
				self.channelID=self.reconnector.targetChannel
				import serverInfo
				try:
					region,server=self.channelRealm
					net.SetServerInfo("%s, %s" % (serverInfo.REGION_DICT[region][server]["name"],
						next(row[1] for row in self.ChannelTargets() if row[0]==self.channelID)))
				except (KeyError,TypeError,StopIteration):
					pass # A changed local catalog must not abort an authenticated game entry.
			self.reconnector.Finish()
		try:
			import game
			self.popupWindow.Close()
			self.SetPhaseWindow(game.GameWindow(self))
		except:
			raise
			import exception
			exception.Abort("networkModule.SetGamePhase")

	def OnAccountCharacterTable(self):
		if not self.ReconnectActive():
			return
		stage = self.reconnectTableStage
		self.reconnectTableStage = None
		if stage == "select":
			matches = [slot for slot in range(4) if net.GetAccountCharacterSlotDataInteger(
				slot, net.ACCOUNT_CHARACTER_SLOT_ID) == self.reconnector.pid]
			if len(matches) != 1:
				self.reconnector.Failed(fatal=True)
				return
			self.slot = matches[0]
			if getattr(self.reconnector,"channelTransfer",False):
				# Route from this target channel's fresh table, including multi-core maps.
				self.gameAddress=net.GetAccountCharacterSlotDataString(self.slot,net.ACCOUNT_CHARACTER_SLOT_ADDR)
				self.gamePort=net.GetAccountCharacterSlotDataInteger(self.slot,net.ACCOUNT_CHARACTER_SLOT_PORT)
				if not self.gameAddress or not 1<=self.gamePort<=65535:
					self.reconnector.Failed(fatal=True)
					return
			# Disconnect recovery retains its original core; channel transfer uses the fresh target table.
			if not net.ConnectReconnectGameServer(self.slot, self.reconnector.pid, self.gameAddress, self.gamePort):
				self.reconnector.Failed()
		elif stage == "loading":
			if net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_ID) != self.reconnector.pid:
				self.reconnector.Failed(fatal=True)
				return
			# Authentication has finished. Asset/map loading is not an auth timeout.
			self.reconnector.state.deadline = app.GetTime() + 45
			self.SetLoadingPhase(verified=True)

	################################
	# Functions used in python

	## Login
	def Connect(self):		
		import constInfo
		if constInfo.KEEP_ACCOUNT_CONNETION_ENABLE:
			net.ConnectToAccountServer(self.addr, self.port, self.account_addr, self.account_port)
		else:
			net.ConnectTCP(self.addr, self.port)

		#net.ConnectUDP(IP, Port)

	def SetConnectInfo(self, addr, port, account_addr=0, account_port=0):
		self.addr = addr
		self.port = port
		self.account_addr = account_addr
		self.account_port = account_port

	def GetConnectAddr(self):
		return self.addr

	def SetLoginInfo(self, id, pwd):
		self.gamePID = 0
		self.id = id
		self.pwd = pwd
		net.SetLoginInfo(id, pwd)

	def CancelEnterGame(self):
		pass

	## Select
	def SetCharacterSlot(self, slot):
		self.slot=slot

	def GetCharacterSlot(self):
		return self.slot

	## Empty
	def EmptyFunction(self):
		pass

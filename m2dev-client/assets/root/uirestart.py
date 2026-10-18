import dbg
import app
import net

import ui

###################################################################################################
## Restart
class RestartDialog(ui.ScriptWindow):

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.interface = None

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def SetInterface(self, interface):
		# The death recap button asks the interface to open its window.
		from _weakref import proxy
		self.interface = proxy(interface)

	def LoadDialog(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "uiscript/restartdialog.py")
		except Exception as msg:
			import sys
			(type, msg, tb)=sys.exc_info()
			dbg.TraceError("RestartDialog.LoadDialog - %s:%s" % (type, msg))
			app.Abort()
			return 0

		try:
			self.restartHereButton=self.GetChild("restart_here_button")
			self.restartTownButton=self.GetChild("restart_town_button")
		except:
			import sys
			(type, msg, tb)=sys.exc_info()
			dbg.TraceError("RestartDialog.LoadDialog - %s:%s" % (type, msg))
			app.Abort()
			return 0

		self.restartHereButton.SetEvent(ui.__mem_func__(self.RestartHere))
		self.restartTownButton.SetEvent(ui.__mem_func__(self.RestartTown))

		return 1

	def Destroy(self):
		self.restartHereButton=0
		self.restartTownButton=0
		self.ClearDictionary()

	def OpenDialog(self):
		self.Show()
		if not hasattr(self, "btnDeathRecap") or not self.btnDeathRecap:
			try:
				import uimodern
				btn = uimodern.CreateButton("secondary", "middle")
				btn.SetParent(self)
				btn.SetPosition(self.GetWidth() // 2 - 45, self.GetHeight() + 6)
				btn.SetText("Ölüm Analizi")
				btn.SetEvent(ui.__mem_func__(self._OnClickDeathRecap))
				btn.Show()
				self.btnDeathRecap = btn
			except Exception:
				pass
		else:
			self.btnDeathRecap.Show()

	def _OnClickDeathRecap(self):
		if getattr(self, "interface", None):
			self.interface.OpenDeathRecapWindow()

	def Close(self):
		if hasattr(self, "btnDeathRecap") and self.btnDeathRecap:
			self.btnDeathRecap.Hide()
		self.Hide()
		return True

	def RestartHere(self):
		net.SendChatPacket("/restart_here")

	def RestartTown(self):
		net.SendChatPacket("/restart_town")

	def OnPressExitKey(self):
		return True

	def OnPressEscapeKey(self):
		return True

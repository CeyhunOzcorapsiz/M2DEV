# -*- coding: utf-8 -*-
"""
Locale Selector UI Component
=============================

A reusable UI component for selecting and changing the client language.
Can be added to any window (login, game settings, etc.).

Usage:
    from uilocaleselector import LocaleSelector

    # In your window class:
    self.localeSelector = LocaleSelector()
    self.localeSelector.Create(self)
    self.localeSelector.SetLocaleChangedEvent(ui.__mem_func__(self.__OnLocaleChanged))

    # Implement the callback:
    def __OnLocaleChanged(self, newLocaleCode):
        # Handle UI recreation here
        pass
"""

import ui
import uiCommon
import localeInfo
import wndMgr


# Available locales configuration
AVAILABLE_LOCALES = [
	{"code": "en", "name": "English", "flag": "en"},
	{"code": "tr", "name": "Türkçe", "flag": "tr"},
]

# Flag image path template
FLAG_IMAGE_PATH = "d:/ymir work/ui/intro/login/server_flag_%s.sub"


class LocaleSelector(ui.Window):
	"""
	UI component for selecting and changing client language.

	Features:
	- Displays flag buttons for all available locales
	- Shows confirmation dialog before changing
	- Triggers callback when locale is confirmed
	- Self-contained and reusable
	"""

	def __init__(self):
		ui.Window.__init__(self)
		self.background = None
		self.flagButtons = []
		self.confirmDialog = None
		self.selectedLocaleCode = None
		self.eventLocaleChanged = None

	def __del__(self):
		ui.Window.__del__(self)

	def Destroy(self):
		"""Clean up resources when destroying the selector."""
		self.eventLocaleChanged = None
		self.selectedLocaleCode = None

		if self.confirmDialog:
			self.confirmDialog.Close()
			self.confirmDialog = None

		for btn in self.flagButtons:
			btn.SetEvent(None)
			btn.Hide()
		self.flagButtons = []

		if self.background:
			self.background.Hide()
			self.background = None

	def Create(self, parent):
		"""
		Create and display the locale selector UI: compact language buttons at the top right.

		Args:
			parent: The parent window to attach to
		"""
		count = max(1, len(AVAILABLE_LOCALES))
		width = count * 76 - 4
		self.SetParent(parent)
		self.SetSize(width, 26)
		self.SetPosition(wndMgr.GetScreenWidth() - width - 24, 20)
		self.background = None

		self._CreateFlagButtons()

		self.Show()

	def _CreateFlagButtons(self):
		"""One small button per locale; the active language is the highlighted one."""
		import app
		import uimodern
		current = app.GetLocalePath().replace("\\", "/").split("/")[-1].lower()
		xPosition = 0
		for locale in AVAILABLE_LOCALES:
			role = "primary" if locale["code"] == current else "secondary"
			button = uimodern.CreateButton(role, "compact")
			button.SetParent(self)
			button.SetPosition(xPosition, 0)
			button.SetText(locale["code"].upper())
			button.SetToolTipText(locale["name"])
			button.SetEvent(ui.__mem_func__(self._OnClickFlag), locale["code"])
			button.Show()

			self.flagButtons.append(button)
			xPosition += 76

	def _OnClickFlag(self, localeCode):
		"""
		Handle flag button click - show confirmation dialog.

		Args:
			localeCode: The locale code that was clicked
		"""
		self.selectedLocaleCode = localeCode

		# Get locale name for display
		localeName = "Unknown"
		for locale in AVAILABLE_LOCALES:
			if locale["code"] == localeCode:
				localeName = locale["name"]
				break

		# Show confirmation dialog
		if not self.confirmDialog:
			self.confirmDialog = uiCommon.QuestionDialog()

		self.confirmDialog.SetText(localeInfo.LOCALE_CHANGE_CONFIRM % localeName)
		self.confirmDialog.SetAcceptEvent(ui.__mem_func__(self._OnConfirmLocaleChange))
		self.confirmDialog.SetCancelEvent(ui.__mem_func__(self._OnCancelLocaleChange))
		self.confirmDialog.Open()

	def _OnConfirmLocaleChange(self):
		"""User confirmed locale change - trigger the callback."""
		if self.confirmDialog:
			self.confirmDialog.Close()

		if not self.selectedLocaleCode:
			return

		# Notify parent window to handle the locale change
		if self.eventLocaleChanged:
			self.eventLocaleChanged(self.selectedLocaleCode)

	def _OnCancelLocaleChange(self):
		"""User cancelled locale change."""
		if self.confirmDialog:
			self.confirmDialog.Close()
		self.selectedLocaleCode = None

	def SetLocaleChangedEvent(self, event):
		"""
		Set callback function to be called when locale is confirmed.

		Args:
			event: Callback function(localeCode) to handle locale change
		"""
		self.eventLocaleChanged = event

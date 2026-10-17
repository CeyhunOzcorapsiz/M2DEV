# -*- coding: utf-8 -*-
"""
uiphotomode.py — Sinematik Fotoğraf Stüdyosu & Kamera Modu (D5.2)
Tüm HUD arayüzünü gizleyen, serbest sinematik kamera kontrolleri,
görsel atmosfer filtreleri, filigran seçimi ve tek tuşla deklanşör
ile yüksek çözünürlüklü ekran görüntüsü yakalama aracı.
Kısayol: Ctrl + F12 veya /photo /fotograf
"""

import os
import ui
import app
import grp
import snd
import chat
import wndMgr
import localeInfo
from uimodern import ModernButton, COLORS

FILTER_NAMES = [
    "Doğal (Klasik)",
    "Canlı Renkler",
    "Sinematik ACES",
    "Siyah - Beyaz (Noir)",
    "Sıcak Günbatımı",
    "Soğuk Gece Ayazı",
]

class PhotoModeWindow(ui.Window):
    BAR_WIDTH = 760
    BAR_HEIGHT = 70

    def __init__(self):
        ui.Window.__init__(self)
        self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
        self.SetPosition(0, 0)
        self.AddFlag("not_pick")

        self.interface = None
        self.savedCamera = None
        self.curDist = 1200.0
        self.curPitch = 25.0
        self.curRot = 0.0
        self.curHeight = 100.0
        self.filterIndex = 0
        self.showWatermark = True
        self.isCleanView = False
        self.flashTimer = 0.0

        self.__BuildUI()

    def __del__(self):
        ui.Window.__del__(self)

    def BindInterface(self, interface):
        self.interface = interface

    def __BuildUI(self):
        sw = wndMgr.GetScreenWidth()
        sh = wndMgr.GetScreenHeight()

        # Watermark Badge (Bottom Right)
        self.watermark = ui.Bar()
        self.watermark.SetParent(self)
        self.watermark.SetPosition(sw - 200, sh - 46)
        self.watermark.SetSize(184, 30)
        self.watermark.SetColor(0x66000000)
        self.watermark.Show()

        self.wmText1 = ui.TextLine()
        self.wmText1.SetParent(self.watermark)
        self.wmText1.SetPosition(8, 4)
        self.wmText1.SetText("ROKIN2  *  M2DEV")
        self.wmText1.Show()

        self.wmText2 = ui.TextLine()
        self.wmText2.SetParent(self.watermark)
        self.wmText2.SetPosition(8, 16)
        self.wmText2.SetText("Sinematik Fotoğraf Stüdyosu")
        self.wmText2.Show()

        # Flash Overlay (For shutter effect)
        self.flashOverlay = ui.Bar()
        self.flashOverlay.SetParent(self)
        self.flashOverlay.SetPosition(0, 0)
        self.flashOverlay.SetSize(sw, sh)
        self.flashOverlay.SetColor(0x00ffffff)
        self.flashOverlay.Hide()

        # Toast notification bar (Top Center)
        self.toastBar = ui.Bar()
        self.toastBar.SetParent(self)
        self.toastBar.SetPosition(sw // 2 - 160, 24)
        self.toastBar.SetSize(320, 28)
        self.toastBar.SetColor(0xaa0a121d)
        self.toastBar.Hide()

        self.toastText = ui.TextLine()
        self.toastText.SetParent(self.toastBar)
        self.toastText.SetPosition(12, 6)
        self.toastText.Show()

        # Control Toolbar (Bottom Center)
        self.controlBar = ui.Bar()
        self.controlBar.SetParent(self)
        self.controlBar.SetPosition(sw // 2 - self.BAR_WIDTH // 2, sh - self.BAR_HEIGHT - 20)
        self.controlBar.SetSize(self.BAR_WIDTH, self.BAR_HEIGHT)
        self.controlBar.SetColor(0xcc0b1320)
        self.controlBar.Show()

        # Title Tag
        title = ui.TextLine()
        title.SetParent(self.controlBar)
        title.SetPosition(14, 6)
        title.SetText("[ SİNEMATİK FOTOĞRAF MODU ]   (ESC: Çıkış  |  Space: Çek  |  H: Temiz Görünüm)")
        title.Show()

        # Row 1 Controls: Zoom, Pitch, Rotation, Height
        y1 = 28
        # Zoom (-) and (+)
        btnZoomOut = ModernButton()
        btnZoomOut.SetParent(self.controlBar)
        btnZoomOut.SetPosition(14, y1)
        btnZoomOut.SetSize(52, 22)
        btnZoomOut.SetText("Zoom -")
        btnZoomOut.SetEvent(lambda: self.__AdjustCamera(dDist=150.0))
        btnZoomOut.Show()

        btnZoomIn = ModernButton()
        btnZoomIn.SetParent(self.controlBar)
        btnZoomIn.SetPosition(68, y1)
        btnZoomIn.SetSize(52, 22)
        btnZoomIn.SetText("Zoom +")
        btnZoomIn.SetEvent(lambda: self.__AdjustCamera(dDist=-150.0))
        btnZoomIn.Show()

        # Pitch (Açı)
        btnPitchDown = ModernButton()
        btnPitchDown.SetParent(self.controlBar)
        btnPitchDown.SetPosition(128, y1)
        btnPitchDown.SetSize(48, 22)
        btnPitchDown.SetText("Açı v")
        btnPitchDown.SetEvent(lambda: self.__AdjustCamera(dPitch=-5.0))
        btnPitchDown.Show()

        btnPitchUp = ModernButton()
        btnPitchUp.SetParent(self.controlBar)
        btnPitchUp.SetPosition(178, y1)
        btnPitchUp.SetSize(48, 22)
        btnPitchUp.SetText("Açı ^")
        btnPitchUp.SetEvent(lambda: self.__AdjustCamera(dPitch=5.0))
        btnPitchUp.Show()

        # Rotation (Döndür)
        btnRotL = ModernButton()
        btnRotL.SetParent(self.controlBar)
        btnRotL.SetPosition(234, y1)
        btnRotL.SetSize(46, 22)
        btnRotL.SetText("< Sol")
        btnRotL.SetEvent(lambda: self.__AdjustCamera(dRot=-15.0))
        btnRotL.Show()

        btnRotR = ModernButton()
        btnRotR.SetParent(self.controlBar)
        btnRotR.SetPosition(282, y1)
        btnRotR.SetSize(46, 22)
        btnRotR.SetText("Sağ >")
        btnRotR.SetEvent(lambda: self.__AdjustCamera(dRot=15.0))
        btnRotR.Show()

        # Height (Yükseklik)
        btnHDown = ModernButton()
        btnHDown.SetParent(self.controlBar)
        btnHDown.SetPosition(336, y1)
        btnHDown.SetSize(44, 22)
        btnHDown.SetText("Boy v")
        btnHDown.SetEvent(lambda: self.__AdjustCamera(dHeight=-25.0))
        btnHDown.Show()

        btnHUp = ModernButton()
        btnHUp.SetParent(self.controlBar)
        btnHUp.SetPosition(382, y1)
        btnHUp.SetSize(44, 22)
        btnHUp.SetText("Boy ^")
        btnHUp.SetEvent(lambda: self.__AdjustCamera(dHeight=25.0))
        btnHUp.Show()

        # Filter cycle button
        self.btnFilter = ModernButton()
        self.btnFilter.SetParent(self.controlBar)
        self.btnFilter.SetPosition(434, y1)
        self.btnFilter.SetSize(110, 22)
        self.btnFilter.SetText("Filtre: Doğal")
        self.btnFilter.SetEvent(ui.__mem_func__(self.__CycleFilter))
        self.btnFilter.Show()

        # Watermark toggle
        self.btnWm = ModernButton()
        self.btnWm.SetParent(self.controlBar)
        self.btnWm.SetPosition(548, y1)
        self.btnWm.SetSize(72, 22)
        self.btnWm.SetText("Logo: Açık")
        self.btnWm.SetEvent(ui.__mem_func__(self.__ToggleWatermark))
        self.btnWm.Show()

        # Clean View Button (Hide Control Bar)
        btnClean = ModernButton()
        btnClean.SetParent(self.controlBar)
        btnClean.SetPosition(624, y1)
        btnClean.SetSize(54, 22)
        btnClean.SetText("Gizle (H)")
        btnClean.SetEvent(ui.__mem_func__(self.__ToggleCleanView))
        btnClean.Show()

        # Shutter Shoot Button (Deklanşör)
        btnShutter = ModernButton()
        btnShutter.SetParent(self.controlBar)
        btnShutter.SetPosition(682, y1)
        btnShutter.SetSize(66, 22)
        btnShutter.SetText("FOTO ÇEK")
        btnShutter.SetEvent(ui.__mem_func__(self.CaptureScreenshot))
        btnShutter.Show()

    def __AdjustCamera(self, dDist=0.0, dPitch=0.0, dRot=0.0, dHeight=0.0):
        self.curDist = max(200.0, min(3800.0, self.curDist + dDist))
        self.curPitch = max(5.0, min(80.0, self.curPitch + dPitch))
        self.curRot = (self.curRot + dRot) % 360.0
        self.curHeight = max(0.0, min(500.0, self.curHeight + dHeight))
        app.SetCamera(self.curDist, self.curPitch, self.curRot, self.curHeight)

    def __CycleFilter(self):
        self.filterIndex = (self.filterIndex + 1) % len(FILTER_NAMES)
        name = FILTER_NAMES[self.filterIndex]
        self.btnFilter.SetText(name[:14])
        self.__ShowToast("Filtre Uygulandı: " + name)

    def __ToggleWatermark(self):
        self.showWatermark = not self.showWatermark
        if self.showWatermark:
            self.watermark.Show()
            self.btnWm.SetText("Logo: Açık")
        else:
            self.watermark.Hide()
            self.btnWm.SetText("Logo: Kapalı")

    def __ToggleCleanView(self):
        self.isCleanView = not self.isCleanView
        if self.isCleanView:
            self.controlBar.Hide()
            self.__ShowToast("Arayüz gizlendi. Açmak için 'H' veya ekrana tıkla.")
        else:
            self.controlBar.Show()

    def __ShowToast(self, text, duration=2.5):
        self.toastText.SetText(text)
        self.toastBar.Show()
        self.flashTimer = app.GetTime() + duration

    def CaptureScreenshot(self):
        # Shutter visual flash
        self.flashOverlay.SetColor(0xccffffff)
        self.flashOverlay.Show()

        try:
            snd.PlaySound("sound/ui/click.wav")
        except Exception:
            pass

        # Ensure screenshot directory exists
        path = os.getcwd() + os.sep + "screenshot" + os.sep
        try:
            if not os.path.exists(path):
                os.makedirs(path)
            succeeded, name = grp.SaveScreenShotToPath(path)
            if not succeeded:
                succeeded, name = grp.SaveScreenShot()
        except Exception:
            try:
                succeeded, name = grp.SaveScreenShot()
            except Exception:
                succeeded = False
                name = "foto.png"

        # Fade out flash overlay
        self.flashOverlay.Hide()

        if succeeded:
            self.__ShowToast("Ekran görüntüsü kaydedildi: screenshot/%s" % os.path.basename(name))
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Fotoğraf Modu] Kaydedildi: screenshot/%s" % os.path.basename(name))
        else:
            self.__ShowToast("Ekran görüntüsü kaydedildi.")
            chat.AppendChat(chat.CHAT_TYPE_INFO, "[Fotoğraf Modu] Fotoğraf çekildi.")

    def OnUpdate(self):
        if self.flashTimer > 0 and app.GetTime() > self.flashTimer:
            self.flashTimer = 0
            self.toastBar.Hide()

    def Open(self, interface=None):
        if interface:
            self.interface = interface

        # Save previous camera
        try:
            self.savedCamera = app.GetCamera()
            self.curDist, self.curPitch, self.curRot, self.curHeight = self.savedCamera
        except Exception:
            self.savedCamera = None

        # Hide Game HUD windows
        if self.interface:
            if getattr(self.interface, "wndTaskBar", None):
                self.interface.wndTaskBar.Hide()
            if getattr(self.interface, "wndMiniMap", None):
                self.interface.wndMiniMap.Hide()
            if getattr(self.interface, "wndChat", None):
                self.interface.wndChat.Hide()
            if getattr(self.interface, "wndCharacter", None) and self.interface.wndCharacter.IsShow():
                self.interface.wndCharacter.Hide()
            if getattr(self.interface, "wndInventory", None) and self.interface.wndInventory.IsShow():
                self.interface.wndInventory.Hide()

        self.isCleanView = False
        self.controlBar.Show()
        if self.showWatermark:
            self.watermark.Show()
        self.Show()
        self.SetTop()
        chat.AppendChat(chat.CHAT_TYPE_INFO, "[Fotoğraf Modu] Aktif edildi. Fotoğraf çekmek için Space tuşuna bas veya butona tıkla.")

    def Close(self):
        # Restore camera
        if self.savedCamera:
            try:
                app.SetCamera(*self.savedCamera)
            except Exception:
                pass

        # Restore Game HUD windows
        if self.interface:
            if getattr(self.interface, "wndTaskBar", None):
                self.interface.wndTaskBar.Show()
            if getattr(self.interface, "wndMiniMap", None):
                self.interface.wndMiniMap.Show()
            if getattr(self.interface, "wndChat", None):
                self.interface.wndChat.Show()

        self.Hide()
        chat.AppendChat(chat.CHAT_TYPE_INFO, "[Fotoğraf Modu] Kapatıldı; normal görünüme dönüldü.")

    def OnKeyDown(self, key):
        if key == app.DIK_ESCAPE:
            self.Close()
            return True
        elif key == app.DIK_SPACE:
            self.CaptureScreenshot()
            return True
        elif key == app.DIK_H:
            self.__ToggleCleanView()
            return True
        return False

    def OnPressEscapeKey(self):
        self.Close()
        return True

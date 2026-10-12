"""Staged local settings with explicit save and reversible scene preview."""
import math
import app
import ui
import snd
import systemSetting
import background
import constInfo
import uimodern

PROFILES = {"Düşük": (0, 0, 0), "Orta": (3, 1, 0), "Yüksek": (4, 2, 1)}
DISPLAY = hasattr(app, "PreviewDisplay")
FLAGS = (("chat", "Sohbet", "IsViewChat", "SetViewChatFlag"),
         ("names", "Oyuncu adları", "IsAlwaysShowName", "SetAlwaysShowNameFlag"),
         ("damage", "Hasar sayıları", "IsShowDamage", "SetShowDamageFlag"),
         ("sales", "Pazar yazıları", "IsShowSalesText", "SetShowSalesTextFlag"))

def Volume(value):
    value = float(value)
    return min(1.0, max(0.0, value)) if math.isfinite(value) else 0.0

def ReadSettings():
    rawTiling = (systemSetting.GetSoftwareTilingSetting() if hasattr(systemSetting, "GetSoftwareTilingSetting")
                 else (1 if background.IsSoftwareTiling() else 2))
    camera = (systemSetting.GetCameraDistanceIndex() if hasattr(systemSetting, "GetCameraDistanceIndex")
              else constInfo.GET_CAMERA_MAX_DISTANCE_INDEX())
    values = {"shadow": min(5, max(0, int(systemSetting.GetShadowLevel()))),
              "fog": min(2, max(0, int(systemSetting.GetFogLevel()))),
              "camera": 1 if camera == 1 else 0,
              "music": Volume(systemSetting.GetMusicVolume()),
              "sound": Volume(systemSetting.GetSoundVolume()),
              "tiling": (0 if rawTiling == 1 else 1) if rawTiling else (0 if background.IsSoftwareTiling() else 1),
              "_tilingRaw": rawTiling}
    for key, label, getter, setter in FLAGS:
        values[key] = bool(getattr(systemSetting, getter)())
    if DISPLAY:
        mode, monitor, centered = app.GetDisplaySettings()
        values.update(displayMode=mode, displayMonitor=monitor, displayCentered=centered, _displayDirty=False)
    return values

def SetSettings(values, includeTiling=False):
    systemSetting.SetShadowLevel(values["shadow"])
    systemSetting.SetFogLevel(values["fog"])
    constInfo.SET_CAMERA_MAX_DISTANCE_INDEX(values["camera"])
    if hasattr(systemSetting, "SetCameraDistanceIndex"):
        systemSetting.SetCameraDistanceIndex(values["camera"])
    systemSetting.SetMusicVolume(values["music"])
    systemSetting.SetSoundVolume(values["sound"])
    snd.SetMusicVolume(values["music"])
    snd.SetSoundVolume(values["sound"])
    for key, label, getter, setter in FLAGS:
        getattr(systemSetting, setter)(values[key])
    import uiPrivateShopBuilder
    uiPrivateShopBuilder.UpdateADBoard()
    if includeTiling:
        background.EnableSoftwareTiling(1 if values["tiling"] == 0 else 0)
        if hasattr(systemSetting, "SetSoftwareTilingSetting"):
            systemSetting.SetSoftwareTilingSetting(values["_tilingRaw"])

class SettingsDialog(uimodern.ModernBoardWithTitleBar):
    def __init__(self):
        uimodern.ModernBoardWithTitleBar.__init__(self)
        self.SetSize(600, 520)
        self.displayPreview = False
        self.displayRestart = False
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName("Ayarlar")
        self.SetCloseEvent(self.Close)
        self.SetCenterPosition()
        self.saved = ReadSettings()
        self.pending = dict(self.saved)
        self.deadline = None
        self.musicListDlg = None
        self.choices = {}
        self.tabs = []
        self.panels = []
        for index, name in enumerate(("Grafik", "Ses", "Oyun", "Ekran") if DISPLAY else ("Grafik", "Ses", "Oyun")):
            self.tabs.append(self.Button(self, 16 + index * (140 if DISPLAY else 174), 36, name,
                lambda index=index: self.SelectTab(index), size="middle" if DISPLAY else "tab"))
            panel = uimodern.ModernPanel()
            panel.SetParent(self)
            panel.SetPosition(16, 74)
            panel.SetSize(568, 320)
            self.panels.append(panel)
        graphic, sound, game = self.panels[:3]
        if DISPLAY:
            screen = self.panels[3]
            self.Choice(screen, "displayMode", "Pencere modu", ("Pencereli", "Kenarlıksız", "Tam ekran*"), 20)
            self.Choice(screen, "displayCentered", "Konum", ("Mevcut konum", "Ortala"), 65)
            self.monitorLabel = self.Text(screen, 140, 117, "")
            self.Button(screen, 140, 145, "Önceki ekran", lambda: self.CycleMonitor(-1))
            self.Button(screen, 260, 145, "Sonraki ekran", lambda: self.CycleMonitor(1))
            self.Button(screen, 380, 145, "Konumu kaydet", self.SavePosition)
            self.Text(screen, 12, 200, "Pencereli / kenarlıksız: 15 saniye dene, sonra Uygula ile onayla.")
            self.Text(screen, 12, 228, "* Tam ekran ve tam ekrandan çıkış yeniden başlatma gerektirir.")
            self.Text(screen, 12, 256, "Eski tam ekran yalnız birincil monitörde kullanılabilir.")
            self.Text(screen, 12, 284, "Mevcut konum seçimi pencerenin konumunu kaydeder.")
        self.Text(graphic, 12, 17, "Kalite profili")
        self.profileButtons = []
        for index, name in enumerate(PROFILES):
            self.profileButtons.append(self.Button(graphic, 140 + 120 * index, 12, name,
                lambda name=name: self.Profile(name)))
        self.Choice(graphic, "shadow", "Gölge", ("Kapalı", "Zemin", "Oyuncu", "Tümü", "1024", "2048"), 52, compact=True)
        self.Choice(graphic, "fog", "Sis mesafesi", ("Yakın", "Orta", "Uzak"), 132)
        self.Choice(graphic, "camera", "Kamera", ("Yakın", "Uzak"), 176)
        self.Choice(graphic, "tiling", "Zemin işleme", ("CPU", "GPU"), 220)
        self.Text(graphic, 12, 254, "CPU/GPU değişikliği yeniden giriş gerektirir; önizlemeye dahil değildir.")
        resolution = systemSetting.GetCurrentResolution()
        self.Text(graphic, 12, 278, ("Ekran: %s × %s; pencereli boyutu kenarlardan sürükleyerek değiştir." if DISPLAY else "Ekran: %s × %s; çözünürlüğü oyun dışındaki yapılandırmadan değiştir.") % tuple(resolution[:2]))
        self.sliders = {}
        self.percent = {}
        for key, name, y in (("music", "Müzik", 38), ("sound", "Efektler", 82)):
            self.Text(sound, 12, y, name)
            slider = ui.SliderBar()
            slider.SetParent(sound)
            slider.SetPosition(180, y)
            slider.SetEvent(lambda key=key: self.Change(key, Volume(self.sliders[key].GetSliderPos())))
            slider.Show()
            self.sliders[key] = slider
            self.percent[key] = self.Text(sound, 354, y, "")
        self.musicButton = self.Button(sound, 140, 126, "Müzik seç", self.SelectMusic)
        self.trackLabel = self.Text(sound, 264, 131, "")
        self.RefreshMusic()
        self.Text(sound, 12, 170, "Parça seçimi ayrı bir işlemdir ve hemen kaydedilir.")
        self.Text(sound, 12, 198, "Ses düzeylerini denemek için Önizle; saklamak için Uygula.")
        for index, (key, name, getter, setter) in enumerate(FLAGS):
            self.Choice(game, key, name, ("Kapalı", "Açık"), 36 + index * 48)
        self.Text(game, 12, 258, "Bu sekme yerel görünümü değiştirir.")
        self.Text(game, 12, 282, "Sosyal davet izinleri mevcut Oyun Seçenekleri ekranındadır.")
        self.status = self.Text(self, 16, 410, "")
        self.Button(self, 16, 446, "Uygula", self.Apply, role="primary")
        self.Button(self, 136, 446, "Önizle", self.Preview)
        self.Button(self, 256, 446, "Geri al", self.Revert)
        self.Button(self, 376, 446, "Kapat", self.Close)
        self.Text(self, 16, 488, "Önizleme 15 saniye sürer. ESC veya kapatma kaydedilmemiş ayarları geri alır.")
        self.SelectTab(0)
        self.Render()
        self.Hide()

    def Text(self, parent, x, y, text):
        label = ui.TextLine()
        label.SetParent(parent)
        label.SetPosition(x, y)
        label.SetDefaultFontName()
        label.SetPackedFontColor(uimodern.COLORS["text"])
        label.AddFlag("not_pick")
        label.SetText(text)
        label.Show()
        return label

    def Button(self, parent, x, y, text, event, size="middle", role="secondary"):
        button = uimodern.CreateButton(role, size)
        button.SetParent(parent)
        button.SetPosition(x, y)
        button.SetText(text)
        button.SetEvent(event)
        button.Show()
        return button

    def Choice(self, panel, key, name, names, y, compact=False):
        self.Text(panel, 12, y + 5, name)
        buttons = []
        for index, text in enumerate(names):
            x = 140 + (80 * (index % 3) if compact else 120 * index)
            rowY = y + (index // 3) * 30 if compact else y
            buttons.append(self.Button(panel, x, rowY, text,
                lambda key=key, index=index: self.Change(key, index),
                "compact" if compact else "middle"))
        self.choices[key] = buttons

    def SelectTab(self, index):
        for i, panel in enumerate(self.panels):
            self.tabs[i].SetSelected(i == index)
            panel.Show() if i == index else panel.Hide()

    def CycleMonitor(self, delta):
        monitors = app.GetDisplayMonitors()
        if monitors:
            self.Change("displayMonitor", (self.pending["displayMonitor"] + delta) % len(monitors))

    def SavePosition(self):
        self.pending["_displayDirty"] = True
        self.Change("displayCentered", 0)

    def DisplayChanged(self):
        return DISPLAY and (self.pending.get("_displayDirty", False) or any(self.pending[key] != self.saved[key]
            for key in ("displayMode", "displayMonitor", "displayCentered")))

    def StopPreview(self):
        if DISPLAY and self.displayPreview:
            app.CancelDisplay()
            self.SetCenterPosition()
            self.displayPreview = False
        if self.deadline is not None:
            SetSettings(self.saved)
            self.deadline = None

    def Change(self, key, value):
        self.StopPreview()
        self.pending[key] = value
        if key == "tiling":
            self.pending["_tilingRaw"] = self.saved["_tilingRaw"] if value == self.saved["tiling"] else value + 1
        self.Render()

    def Profile(self, name):
        self.StopPreview()
        for key, value in zip(("shadow", "fog", "camera"), PROFILES[name]):
            self.pending[key] = value
        self.Render()

    def Render(self):
        if DISPLAY:
            monitors = app.GetDisplayMonitors()
            index = self.pending["displayMonitor"]
            if not monitors or index >= len(monitors):
                self.monitorLabel.SetText("Monitör değişti; pencereyi kapatıp yeniden aç.")
            else:
                name, width, height, primary = monitors[index]
                self.monitorLabel.SetText("%d: %s × %s%s" %
                    (index+1, width, height, " (birincil)" if primary else ""))
        for key, buttons in self.choices.items():
            for index, button in enumerate(buttons):
                button.SetSelected(index == self.pending[key])
        for key, slider in self.sliders.items():
            slider.SetSliderPos(self.pending[key])
            self.percent[key].SetText("%d%%" % round(self.pending[key] * 100))
        for name, button in zip(PROFILES, self.profileButtons):
            button.SetSelected(tuple(self.pending[key] for key in ("shadow", "fog", "camera")) == PROFILES[name])
        self.status.SetText("Kaydedilmemiş değişiklikler var." if self.pending != self.saved else "Mevcut ayarlar.")

    def Preview(self):
        self.StopPreview()
        if self.DisplayChanged():
            result = app.PreviewDisplay(self.pending["displayMode"], self.pending["displayMonitor"],
                                        self.pending["displayCentered"])
            if not result:
                self.status.SetText("Ekran değiştirilemedi; tam ekran için birincil monitörü seç.")
                return
            self.displayPreview = True
            self.displayRestart = result == 2
            self.SetCenterPosition()
        SetSettings(self.pending)
        self.deadline = app.GetTime() + 15
        self.OnUpdate()

    def Apply(self):
        if self.DisplayChanged() and not self.displayPreview:
            self.Preview()
            return # first click tests; a separate click confirms while countdown is active
        if self.displayPreview and not app.DisplayPreviewActive():
            self.StopPreview()
            self.status.SetText("Ekran onayı süresi doldu; yeniden Önizle.")
            return
        restarting = self.displayPreview and self.displayRestart
        if not self.displayPreview:
            self.StopPreview()
        tilingChanged = self.pending["tiling"] != self.saved["tiling"]
        SetSettings(self.pending, tilingChanged)
        wasDisplay = self.displayPreview
        saved = app.ConfirmDisplay() if wasDisplay else systemSetting.SaveConfig()
        if wasDisplay:
            self.SetCenterPosition()
        self.displayPreview = False
        self.deadline = None
        if not saved:
            SetSettings(self.saved, tilingChanged)
            self.status.SetText("Kaydedilemedi. Önceki ayarlar korundu; dosya yazma iznini kontrol et.")
            return
        if DISPLAY:
            self.pending["_displayDirty"] = False
        self.saved = dict(self.pending)
        self.Render()
        self.status.SetText("Kaydedildi. Ekran modu için oyunu yeniden başlat." if restarting else
            "Kaydedildi. Zemin işleme için yeniden giriş yap." if tilingChanged else "Ayarlar kaydedildi.")

    def Revert(self):
        self.StopPreview()
        self.pending = dict(self.saved)
        self.Render()

    def OnUpdate(self):
        if self.deadline is not None:
            remaining = self.deadline - app.GetTime()
            if remaining <= 0 or (self.displayPreview and not app.DisplayPreviewActive()):
                self.StopPreview()
                self.status.SetText("Önizleme bitti; önceki ayarlar geri geldi. Seçimlerin hâlâ bekliyor.")
            else:
                self.status.SetText(("Yeniden başlatma ayarı: %d sn. Kaydetmek için Uygula." if self.displayPreview and self.displayRestart else "Önizleme: %d sn. Saklamak için Uygula.") % math.ceil(remaining))

    def SelectMusic(self):
        import uiSelectMusic
        if self.musicListDlg is None:
            self.musicListDlg = uiSelectMusic.FileListDialog()
            self.musicListDlg.SAFE_SetSelectEvent(self.ChangeMusic)
        self.musicListDlg.Open()

    def RefreshMusic(self):
        import musicInfo
        self.trackLabel.SetText(uimodern.FitText(musicInfo.fieldMusic or "Parça seçilmedi", 284))
        self.musicButton.SetToolTipText(musicInfo.fieldMusic or "Parça seçilmedi")

    def ChangeMusic(self, name):
        import musicInfo
        import uiSelectMusic
        previous = musicInfo.fieldMusic
        musicInfo.fieldMusic = musicInfo.METIN2THEMA if name == uiSelectMusic.DEFAULT_THEMA else name
        if not musicInfo.SaveLastPlayFieldMusic():
            musicInfo.fieldMusic = previous
            self.status.SetText("Müzik parçası kaydedilemedi; önceki parça korundu.")
            return
        if previous:
            snd.FadeOutMusic("BGM/" + previous)
        if musicInfo.fieldMusic:
            snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)
        self.RefreshMusic()
        self.status.SetText("Müzik parçası kaydedildi (ayar önizlemesinden bağımsız).")

    def Show(self):
        if not self.IsShow():
            self.saved = ReadSettings()
            self.pending = dict(self.saved)
            self.Render()
            self.RefreshMusic()
        uimodern.ModernBoardWithTitleBar.Show(self)
        self.SetTop()

    def Close(self):
        self.Revert()
        if self.musicListDlg is not None:
            self.musicListDlg.Hide()
        self.Hide()

    def Destroy(self):
        self.Close()
        self.musicListDlg = None

    def OnPressEscapeKey(self):
        self.Close()
        return True

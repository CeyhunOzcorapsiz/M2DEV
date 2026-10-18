"""Staged local settings with explicit save and reversible scene preview."""
import math
import app
import net
import ui
import snd
import systemSetting
import background
import constInfo
import uimodern

PROFILES = {"Düşük": (0, 0, 0, 0, 0, 0), "Orta": (3, 1, 0, 1, 1, 0), "Yüksek": (4, 2, 1, 2, 1, 0)}
DISPLAY = hasattr(app, "PreviewDisplay")
RESOLUTIONS = DISPLAY and hasattr(app, "GetDisplayResolutions")
CONTROLS = hasattr(app, "GetGamepadState")
CHANNEL = hasattr(net, "SendChannelTransfer")
CHANNEL_TAB = 4 if DISPLAY else 3
SCALE = hasattr(systemSetting, "GetUIScale")
RECONNECT = hasattr(systemSetting, "GetAutoReconnect")
PERF_CROWD = hasattr(systemSetting, "GetVisiblePlayerLimit")
READABILITY = hasattr(systemSetting, "GetDamageStyle")
SEARCH_OPTIONS = (("Kalite profili grafik düşük orta yüksek", 0), ("Gölge shadow", 0),
    ("Sis mesafesi fog", 0), ("Görüntü kalitesi post-process bloom efekt", 0),
    ("Kenar yumuşatma fxaa anti-aliasing", 0), ("Atmosfer gün gece hava durumu", 0),
    ("Kamera mesafesi", 0), ("Zemin işleme CPU GPU", 0),
    ("Müzik ses parça", 1), ("Efektler ses", 1), ("Sohbet chat", 2),
    ("Oyuncu adları isim", 2), ("Hasar sayıları", 2), ("Pazar yazıları", 2))
SEARCH_FOLD = str.maketrans("ıöüşçğâîûáéíóú", "iouscgaiuaeiou")

def SearchSettings(query):
    def fold(value):
        # The game's static Python runtime has no unicodedata extension.
        return "".join(c for c in value.casefold().translate(SEARCH_FOLD)
                       if not 0x0300 <= ord(c) <= 0x036f)
    words = fold(query[:80]).split()
    catalog = list(SEARCH_OPTIONS)
    if SCALE:
        catalog.append(("UI ölçeği arayüz 100 125 150", 2))
    if RECONNECT:
        catalog.append(("Otomatik yeniden bağlanma bağlantı reconnect", CHANNEL_TAB if CHANNEL else 2))
    if CHANNEL:
        catalog.append(("Kanal değişimi bağlantı channel",CHANNEL_TAB))
    if PERF_CROWD:
        catalog.extend((("Oyuncu sınırı kalabalık fps", 2), ("Pet gösterimi yoldaş", 2),
                        ("Efekt lod detay", 2)))
    if READABILITY:
        catalog.extend((("Hasar stili agregasyon k16 birleşik kritik", 2),
                        ("Efekt öncelik telegraph parti kendi", 2)))
    if DISPLAY:
        catalog.extend((("Pencere modu kenarlıksız tam ekran", 3), ("Monitör ekran seçimi", 3),
                        ("Pencere konumu ortala kaydet", 3)))
    if RESOLUTIONS:
        catalog.append(("Çözünürlük ekran boyutu piksel", 3))
    if CONTROLS:
        catalog.append(("Kısayol tuş çakışması gamepad kontroller", 2))
    return [(name, tab) for name, tab in catalog if all(word in fold(name) for word in words)] if words else []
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
    postprocess = (systemSetting.IsPostProcess() if hasattr(systemSetting, "IsPostProcess")
                   else (app.GetPostProcess() if hasattr(app, "GetPostProcess") else 1))
    bloom = (systemSetting.IsBloom() if hasattr(systemSetting, "IsBloom") else 1)
    values["postprocess"] = 0 if not postprocess else (2 if bloom else 1)
    values["fxaa"] = 1 if (systemSetting.IsFXAA() if hasattr(systemSetting, "IsFXAA") else True) else 0
    values["atmosphere"] = min(2, max(0, int(systemSetting.GetAtmosphereMode()))) if hasattr(systemSetting, "GetAtmosphereMode") else 0
    if SCALE:
        values["uiScale"] = (100, 125, 150).index(systemSetting.GetUIScale())
    if RECONNECT:
        values["reconnect"] = int(systemSetting.GetAutoReconnect())
    if DISPLAY:
        mode, monitor, centered = app.GetDisplaySettings()
        values.update(displayMode=mode, displayMonitor=monitor, displayCentered=centered, _displayDirty=False)
    if RESOLUTIONS:
        width, height = systemSetting.GetCurrentResolution()[:2]
        values.update(displayWidth=width, displayHeight=height, _resolutionDirty=False)
    if PERF_CROWD:
        limit = systemSetting.GetVisiblePlayerLimit()
        limitIndex = 0 if limit == 0 else (1 if limit == 32 else (2 if limit == 64 else 3))
        values["playerLimit"] = limitIndex
        values["petVisibility"] = min(2, max(0, int(systemSetting.GetPetVisibility())))
        values["effectLOD"] = min(2, max(0, int(systemSetting.GetEffectLOD())))
    if READABILITY:
        values["damageStyle"] = min(3, max(0, int(systemSetting.GetDamageStyle())))
        values["otherEffectLevel"] = min(2, max(0, int(systemSetting.GetOtherEffectLevel())))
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
    if PERF_CROWD:
        if "playerLimit" in values:
            limitMap = (0, 32, 64, 128)
            systemSetting.SetVisiblePlayerLimit(limitMap[values["playerLimit"] % len(limitMap)])
        if "petVisibility" in values:
            systemSetting.SetPetVisibility(values["petVisibility"])
        if "effectLOD" in values:
            systemSetting.SetEffectLOD(values["effectLOD"])
    if READABILITY:
        if "damageStyle" in values:
            systemSetting.SetDamageStyle(values["damageStyle"])
        if "otherEffectLevel" in values:
            systemSetting.SetOtherEffectLevel(values["otherEffectLevel"])
    import uiPrivateShopBuilder
    uiPrivateShopBuilder.UpdateADBoard()
    if includeTiling:
        background.EnableSoftwareTiling(1 if values["tiling"] == 0 else 0)
        if hasattr(systemSetting, "SetSoftwareTilingSetting"):
            systemSetting.SetSoftwareTilingSetting(values["_tilingRaw"])
    ppMode = values.get("postprocess", 1)
    bPostProcess = ppMode > 0
    bBloom = ppMode == 2
    bFXAA = bool(values.get("fxaa", 1))
    iAtmosphere = values.get("atmosphere", 0)
    if hasattr(systemSetting, "SetPostProcess"):
        systemSetting.SetPostProcess(bPostProcess)
    if hasattr(app, "SetPostProcess"):
        app.SetPostProcess(bPostProcess)
    if hasattr(systemSetting, "SetBloom"):
        systemSetting.SetBloom(bBloom)
    if hasattr(app, "SetBloom"):
        app.SetBloom(bBloom)
    if hasattr(systemSetting, "SetFXAA"):
        systemSetting.SetFXAA(bFXAA)
    if hasattr(app, "SetFXAA"):
        app.SetFXAA(bFXAA)
    if hasattr(systemSetting, "SetAtmosphereMode"):
        systemSetting.SetAtmosphereMode(iAtmosphere)
    try:
        import atmosphere
        atmosphere.ApplyMapAtmosphere(background.GetCurrentMapName() if hasattr(background, "GetCurrentMapName") else "")
    except:
        pass

def SetLocalPreferences(values):
    # Scale is staged until save and applies on restart; never mutate a live layout.
    if SCALE:
        systemSetting.SetUIScale((100, 125, 150)[values["uiScale"]])
    if RECONNECT:
        systemSetting.SetAutoReconnect(values["reconnect"])

class SettingsDialog(uimodern.ModernBoardWithTitleBar):
    def __init__(self):
        uimodern.ModernBoardWithTitleBar.__init__(self)
        self.SetSize(600, 550)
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
        self.controlsDlg = None
        self.channelStream = None
        self.channelIndex = 0
        self.choices = {}
        self.tabs = []
        self.panels = []
        names = ("Grafik", "Ses", "Oyun") + (("Ekran",) if DISPLAY else ()) + (("Bağlantı",) if CHANNEL else ())
        for index, name in enumerate(names):
            self.tabs.append(self.Button(self, 16 + index * (114 if len(names)==5 else 140 if len(names)==4 else 174), 36, name,
                lambda index=index: self.SelectTab(index), size="middle" if len(names)>3 else "tab"))
            panel = uimodern.ModernPanel()
            panel.SetParent(self)
            panel.SetPosition(16, 104)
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
            if RESOLUTIONS:
                self.Text(screen, 12, 188, "Çözünürlük")
                self.resolutionLabel = self.Text(screen, 140, 188, "")
                self.Button(screen, 140, 214, "Önceki boyut", lambda: self.CycleResolution(-1))
                self.Button(screen, 260, 214, "Sonraki boyut", lambda: self.CycleResolution(1))
            self.Text(screen, 12, 256, "15 saniye dene; Uygula onaylar. İptal önceki ekranı geri getirir.")
            self.Text(screen, 12, 284, "* Tam ekran: yalnız birincil monitör; yeniden başlatma gerekir.")
        self.Text(graphic, 12, 17, "Kalite profili")
        self.profileButtons = []
        for index, name in enumerate(PROFILES):
            self.profileButtons.append(self.Button(graphic, 140 + 120 * index, 12, name,
                lambda name=name: self.Profile(name)))
        self.Choice(graphic, "shadow", "Gölge", ("Kapalı", "Zemin", "Oyuncu", "Tümü", "1024", "2048"), 44, compact=True)
        self.Choice(graphic, "fog", "Sis mesafesi", ("Yakın", "Orta", "Uzak"), 104)
        self.Choice(graphic, "postprocess", "Görüntü kalitesi", ("Kapalı", "Sade", "Sinematik"), 136)
        self.Choice(graphic, "fxaa", "Kenar yumuşatma", ("Kapalı", "FXAA"), 168)
        self.Choice(graphic, "atmosphere", "Atmosfer (Gece)", ("Otomatik", "Gündüz", "Gece"), 200)
        self.Choice(graphic, "camera", "Kamera", ("Yakın", "Uzak"), 232)
        self.Choice(graphic, "tiling", "Zemin işleme", ("CPU", "GPU"), 264)
        self.Text(graphic, 12, 296, "CPU/GPU yeniden başlatma gerektirir; efektler anında uygulanır.")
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
        if PERF_CROWD:
            for index, (key, name, getter, setter) in enumerate(FLAGS):
                xOff = 0 if index < 2 else 260
                yPos = 14 + (index % 2) * 36
                self.Choice(game, key, name, ("Kapalı", "Açık"), yPos, compact=True, xOffset=xOff)
            self.Choice(game, "playerLimit", "Oyuncu sınırı", ("Sınırsız", "32", "64", "128"), 86, compact=True)
            self.Choice(game, "petVisibility", "Pet gösterimi", ("Tümü", "Benim", "Gizle"), 122, compact=True)
            self.Choice(game, "effectLOD", "Efekt detayı", ("Düşük", "Orta", "Yüksek"), 158, compact=True)
            if READABILITY:
                self.Choice(game, "damageStyle", "Hasar stili", ("Klasik", "Birleşik", "Kritik", "Gizli"), 194, compact=True)
                self.Choice(game, "otherEffectLevel", "Diğer efekt", ("Tümü", "Parti", "Kendi"), 230, compact=True)
            if SCALE:
                self.Choice(game, "uiScale", "UI ölçeği*", ("%100", "%125", "%150"), 266, compact=True)
            if RECONNECT and not CHANNEL:
                self.Choice(game, "reconnect", "Yeniden bağlan", ("Kapalı", "Açık"), 294, compact=True)
        else:
            for index, (key, name, getter, setter) in enumerate(FLAGS):
                self.Choice(game, key, name, ("Kapalı", "Açık"), 36 + index * 48)
            if SCALE:
                self.Choice(game, "uiScale", "UI ölçeği*", ("%100", "%125", "%150"), 232)
                self.Text(game, 12, 266, "* Yeniden başlatılır. Küçük pencerelerde güvenli %100 kullanılır.")
            if RECONNECT:
                connection = self.panels[CHANNEL_TAB] if CHANNEL else game
                self.Choice(connection, "reconnect", "Yeniden bağlan", ("Kapalı", "Açık"), 20 if CHANNEL else 286)
        if CHANNEL:
            connection=self.panels[CHANNEL_TAB]
            self.channelLabel=self.Text(connection,12,80,"")
            self.Button(connection,12,116,"Önceki kanal",lambda:self.CycleChannel(-1))
            self.Button(connection,140,116,"Sonraki kanal",lambda:self.CycleChannel(1))
            self.Button(connection,268,116,"Kanala geç",self.ChangeChannel)
            self.channelStatus=self.Text(connection,12,162,"")
            self.Text(connection,12,206,"Zindanda veya partide geçiş yapılamaz; açık işlemleri kapat.")
            self.Text(connection,12,234,"Geçiş için sunucu onayı ve yeni giriş doğrulaması gerekir.")
            self.Text(connection,12,262,"Kanal düğmesi ayrı işlemdir; kaydedilmemiş ayarları kaydetmez.")
        self.searchFrame = uimodern.ModernPanel()
        self.searchFrame.SetParent(self)
        self.searchFrame.SetPosition(146, 74)
        self.searchFrame.SetSize(292, 26)
        self.searchFrame.Show()
        self.search = ui.EditLine()
        self.search.SetParent(self.searchFrame)
        self.search.SetPosition(8, 4)
        self.search.SetSize(276, 18)
        self.search.SetText("")
        self.search.SetMax(80)
        self.search.SetReturnEvent(self.UpdateSearch)
        self.search.SetEscapeEvent(self.Close)
        self.search.Show()
        self.Text(self, 16, 78, "Ayarlarda ara:")
        self.Button(self, 456, 74, "Temizle", self.ClearSearch)
        self.searchQuery = ""
        self.searchPage = 0
        self.searchPanel = uimodern.ModernPanel()
        self.searchPanel.SetParent(self)
        self.searchPanel.SetPosition(16, 104)
        self.searchPanel.SetSize(568, 320)
        self.searchResults = []
        self.searchLabel = self.Text(self.searchPanel, 12, 12, "")
        for index in range(6):
            self.searchResults.append(self.Button(self.searchPanel, 12, 44 + index*36, "",
                lambda index=index: self.OpenSearchResult(index), size="tab"))
        self.Button(self.searchPanel, 12, 276, "Önceki", lambda: self.SearchPage(-1))
        self.Button(self.searchPanel, 140, 276, "Sonraki", lambda: self.SearchPage(1))
        self.searchPanel.Hide()
        self.status = self.Text(self, 16, 440, "")
        self.Button(self, 16, 476, "Uygula", self.Apply, role="primary")
        self.Button(self, 136, 476, "Önizle", self.Preview)
        self.Button(self, 256, 476, "Geri al", self.Revert)
        self.Button(self, 376, 476, "Varsayılan", self.Defaults)
        if CONTROLS:
            self.Button(self, 500, 476, "Kontroller", self.OpenControls, size="compact")
        self.Text(self, 16, 518, "Önizleme: 15 saniye. ESC/kapatma kaydedilmemiş ayarları geri alır.")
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

    def OpenControls(self):
        if self.controlsDlg is None:
            from uicontrolsettings import ControlsDialog
            self.controlsDlg = ControlsDialog()
        self.controlsDlg.Show()
        self.controlsDlg.SetTop()

    def BindChannelStream(self, stream):
        self.channelStream=stream
        self.RenderChannel()

    def ChannelTargets(self):
        return self.channelStream.ChannelTargets() if self.channelStream is not None else []

    def RenderChannel(self):
        if not CHANNEL: return
        targets=self.ChannelTargets()
        if not targets:
            self.channelLabel.SetText("Kanal listesi için sunucu listesinden giriş yap.")
            return
        self.channelIndex %= len(targets)
        channel,name,ip,port=targets[self.channelIndex]
        current=self.channelStream.channelID
        self.channelLabel.SetText("Mevcut: CH%d — Hedef: %s%s" % (current,name," (mevcut)" if current==channel else ""))

    def CycleChannel(self, delta):
        targets=self.ChannelTargets()
        if targets:
            self.channelIndex=(self.channelIndex+delta)%len(targets)
            self.RenderChannel()

    def ChangeChannel(self):
        targets=self.ChannelTargets()
        if not targets: return
        self.StopPreview()
        if not self.channelStream.RequestChannelChange(targets[self.channelIndex%len(targets)][0]):
            self.channelStatus.SetText("Geçiş başlatılamadı; giriş bilgisi ve açık isteği kontrol et.")

    def Button(self, parent, x, y, text, event, size="middle", role="secondary"):
        button = uimodern.CreateButton(role, size)
        button.SetParent(parent)
        button.SetPosition(x, y)
        button.SetText(text)
        button.SetEvent(event)
        button.Show()
        return button

    def Choice(self, panel, key, name, names, y, compact=False, xOffset=0):
        self.Text(panel, 12 + xOffset, y + 5, name)
        buttons = []
        for index, text in enumerate(names):
            x = 140 + xOffset + (80 * (index % 3) if compact else 120 * index)
            rowY = y + (index // 3) * 30 if compact else y
            buttons.append(self.Button(panel, x, rowY, text,
                lambda key=key, index=index: self.Change(key, index),
                "compact" if compact else "middle"))
        self.choices[key] = buttons

    def SelectTab(self, index):
        self.currentTab = index
        if hasattr(self, "searchPanel"):
            self.ClearSearch()
        for i, panel in enumerate(self.panels):
            self.tabs[i].SetSelected(i == index)
            panel.Show() if i == index else panel.Hide()

    def ClearSearch(self):
        self.search.SetText("")
        self.searchQuery = ""
        self.searchPanel.Hide()
        self.panels[self.currentTab].Show()

    def SearchPage(self, delta):
        self.searchPage = min(max(0, (len(SearchSettings(self.searchQuery))-1)//6),
                              max(0, self.searchPage+delta))
        self.UpdateSearch()

    def UpdateSearch(self):
        query = self.search.GetText().strip()[:80]
        if query != self.searchQuery:
            self.searchPage = 0
        self.searchQuery = query
        if not query:
            self.ClearSearch()
            return
        matches = SearchSettings(query)
        for panel in self.panels:
            panel.Hide()
        self.searchPanel.Show()
        self.searchLabel.SetText("%d sonuç — sayfa %d" % (len(matches), self.searchPage+1)
                                 if matches else "Sonuç bulunamadı. Başka bir sözcük dene.")
        for index, button in enumerate(self.searchResults):
            item = self.searchPage*6+index
            if item < len(matches):
                button.SetText(uimodern.FitText(matches[item][0], 162))
                button.SetToolTipText(matches[item][0])
                button.Show()
            else:
                button.Hide()

    def OpenSearchResult(self, index):
        matches = SearchSettings(self.searchQuery)
        item = self.searchPage*6+index
        if 0 <= item < len(matches):
            name, tab = matches[item]
            self.SelectTab(tab)
            self.status.SetText("Seçenek: " + name)

    def Defaults(self):
        self.StopPreview()
        self.pending.update(shadow=3, fog=1, camera=0, music=1.0, sound=1.0,
                            chat=True, names=True, damage=True, sales=True)
        # Display/CPU/GPU choices are deliberately explicit, no hidden restart/reset.
        if SCALE:
            self.pending["uiScale"] = 0
        if RECONNECT:
            self.pending["reconnect"] = 0
        if READABILITY:
            self.pending["damageStyle"] = 1
            self.pending["otherEffectLevel"] = 0
        self.Render()
        self.status.SetText("Varsayılan görünüm hazır; kaydetmek için Uygula.")

    def CycleMonitor(self, delta):
        monitors = app.GetDisplayMonitors()
        if monitors:
            self.Change("displayMonitor", (self.pending["displayMonitor"] + delta) % len(monitors))

    def SavePosition(self):
        self.pending["_displayDirty"] = True
        self.Change("displayCentered", 0)

    def DisplayChanged(self):
        return DISPLAY and (self.pending.get("_resolutionDirty", False) or self.pending.get("_displayDirty", False) or any(self.pending[key] != self.saved[key]
            for key in ("displayMode", "displayMonitor", "displayCentered")))

    def ResolutionList(self):
        try:
            return app.GetDisplayResolutions(self.pending["displayMode"], self.pending["displayMonitor"])
        except ValueError:
            return [] # monitor disappeared; native Preview also rejects stale topology

    def CycleResolution(self, delta):
        sizes = self.ResolutionList()
        if not sizes or self.pending["displayMode"] == 1:
            self.status.SetText("Kenarlıksız mod monitörün doğal boyutunu kullanır." if sizes else "Monitör için boyut bulunamadı.")
            return
        self.StopPreview()
        current = (self.pending["displayWidth"], self.pending["displayHeight"])
        index = sizes.index(current) if current in sizes else (-1 if delta > 0 else 0)
        width, height = sizes[(index + delta) % len(sizes)]
        self.pending.update(displayWidth=width, displayHeight=height, _resolutionDirty=True)
        self.Render()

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
        if RESOLUTIONS and key in ("displayMode", "displayMonitor"):
            # Size choices belong to the selected monitor/mode; do not carry a stale mode.
            self.pending["_resolutionDirty"] = False
            self.pending["displayWidth"] = self.saved["displayWidth"]
            self.pending["displayHeight"] = self.saved["displayHeight"]
        if key == "tiling":
            self.pending["_tilingRaw"] = self.saved["_tilingRaw"] if value == self.saved["tiling"] else value + 1
        self.Render()

    def Profile(self, name):
        self.StopPreview()
        profileKeys = ("shadow", "fog", "camera", "postprocess", "fxaa", "atmosphere")
        for key, value in zip(profileKeys, PROFILES[name]):
            self.pending[key] = value
        if PERF_CROWD:
            if name == "Düşük":
                self.pending["playerLimit"] = 1
                self.pending["petVisibility"] = 2
                self.pending["effectLOD"] = 0
            elif name == "Orta":
                self.pending["playerLimit"] = 2
                self.pending["petVisibility"] = 1
                self.pending["effectLOD"] = 1
            elif name == "Yüksek":
                self.pending["playerLimit"] = 0
                self.pending["petVisibility"] = 0
                self.pending["effectLOD"] = 2
        self.Render()

    def Render(self):
        if RESOLUTIONS:
            sizes = self.ResolutionList()
            size = sizes[0] if sizes and self.pending["displayMode"] == 1 else (
                self.pending["displayWidth"], self.pending["displayHeight"])
            self.resolutionLabel.SetText("%d × %d%s" % (*size, " (doğal)" if self.pending["displayMode"] == 1 else ""))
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
            args = (self.pending["displayMode"], self.pending["displayMonitor"], self.pending["displayCentered"])
            if RESOLUTIONS and self.pending["_resolutionDirty"]:
                args += (self.pending["displayWidth"], self.pending["displayHeight"])
            result = app.PreviewDisplay(*args)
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
        scaleChanged = SCALE and self.pending["uiScale"] != self.saved["uiScale"]
        SetSettings(self.pending, tilingChanged)
        SetLocalPreferences(self.pending)
        wasDisplay = self.displayPreview
        saved = app.ConfirmDisplay() if wasDisplay else systemSetting.SaveConfig()
        if wasDisplay:
            self.SetCenterPosition()
        self.displayPreview = False
        self.deadline = None
        if not saved:
            SetSettings(self.saved, tilingChanged)
            SetLocalPreferences(self.saved)
            self.status.SetText("Kaydedilemedi. Önceki ayarlar korundu; dosya yazma iznini kontrol et.")
            return
        if DISPLAY:
            self.pending["_displayDirty"] = False
        if RESOLUTIONS:
            self.pending["_resolutionDirty"] = False
            width, height = systemSetting.GetCurrentResolution()[:2]
            self.pending.update(displayWidth=width, displayHeight=height)
        self.saved = dict(self.pending)
        self.Render()
        self.status.SetText("Kaydedildi. Ekran modu için oyunu yeniden başlat." if restarting else
            "Kaydedildi. UI ölçeği için oyunu yeniden başlat." if scaleChanged else
            "Kaydedildi. Zemin işleme için yeniden giriş yap." if tilingChanged else "Ayarlar kaydedildi.")

    def Revert(self):
        self.StopPreview()
        self.pending = dict(self.saved)
        self.Render()

    def OnUpdate(self):
        if CHANNEL and self.channelStream is not None:
            self.channelStream.CheckChannelTimeout()
            self.channelStatus.SetText(self.channelStream.channelMessage)
        if hasattr(self, "search") and self.search.GetText().strip()[:80] != self.searchQuery:
            self.UpdateSearch()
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
        if getattr(self, "controlsDlg", None) is not None:
            self.controlsDlg.Close()
        if hasattr(self, "search"):
            self.search.KillFocus() # hidden EditLine must release IME/game keyboard capture
        if self.musicListDlg is not None:
            self.musicListDlg.Hide()
        self.Hide()

    def Destroy(self):
        self.Close()
        self.musicListDlg = None
        self.controlsDlg = None

    def OnPressEscapeKey(self):
        self.Close()
        return True

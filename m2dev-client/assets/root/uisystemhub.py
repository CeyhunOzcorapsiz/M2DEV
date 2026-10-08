# -*- coding: utf-8 -*-
"""NAV-01: browse existing screens, never invent network actions."""
import os
from _weakref import proxy
import app
import ui
import uimodern
import systemhubmodel as model

PREFERENCE_FILE = "m2dev_system_hub_favourites.json"

class SearchEdit(ui.EditLine):
    def OnIMEUpdate(self):
        ui.EditLine.OnIMEUpdate(self)
        self.changed()

class SystemHub(ui.BoardWithTitleBar):
    PAGE_SIZE = 6

    def __init__(self, interface):
        ui.BoardWithTitleBar.__init__(self)
        self.interface = proxy(interface)
        self.language = "en" if app.GetLocalePath().replace("\\", "/").rstrip("/").endswith("/en") else "tr"
        self.preferencePath = os.path.abspath(PREFERENCE_FILE)
        favourites, self.preferenceOK = model.load_favourites(self.preferencePath)
        self.catalogue = model.Catalogue(favourites)
        self.group = None
        self.favouritesOnly = False
        self.page = 0
        self.selected = None
        self.children = []
        self.SetSize(720, 520)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName(self.Text("Sistem Merkezi", "System Hub"))
        self.SetCloseEvent(self.Close)
        self._Build()
        self.Refresh()
        self.Hide()

    def Text(self, tr, en):
        return tr if self.language == "tr" else en

    def _Label(self, text, x, y):
        widget = ui.TextLine()
        widget.SetParent(self)
        widget.SetPosition(x, y)
        widget.SetText(text)
        widget.SetPackedFontColor(uimodern.COLORS["text"])
        widget.Show()
        self.children.append(widget)
        return widget

    def _Button(self, text, x, y, callback, size="tab"):
        widget = uimodern.CreateButton("secondary", size)
        widget.SetParent(self)
        widget.SetPosition(x, y)
        widget.SetText(text)
        widget.SetEvent(callback)
        widget.Show()
        self.children.append(widget)
        return widget

    def _Build(self):
        background = ui.Bar()
        background.SetParent(self)
        background.SetPosition(12, 36)
        background.SetSize(696, 472)
        background.SetColor(uimodern.COLORS["canvas"])
        background.AddFlag("not_pick")
        background.Show()
        self.children.append(background)
        self._Label(self.Text("Sistem ara (TR / EN)", "Search systems (TR / EN)"), 22, 47)
        searchBg = ui.Bar()
        searchBg.SetParent(self)
        searchBg.SetPosition(22, 68)
        searchBg.SetSize(500, 24)
        searchBg.SetColor(uimodern.COLORS["input"])
        searchBg.Show()
        self.children.append(searchBg)
        self.search = SearchEdit()
        self.search.SetParent(searchBg)
        self.search.SetPosition(6, 4)
        self.search.SetSize(488, 18)
        self.search.SetMax(96)
        self.search.SetText("")
        self.search.changed = ui.__mem_func__(self.SearchChanged)
        self.search.SetReturnEvent(ui.__mem_func__(self.SearchChanged))
        self.search.SetEscapeEvent(ui.__mem_func__(self.Close))
        self.search.Show()
        self.children.append(self.search)
        self._Button(self.Text("Temizle", "Clear"), 550, 68, self.ClearSearch)
        self.groupButtons = []
        groups = [(None, self.Text("Tümü", "All"), False),
                  (None, self.Text("Favoriler", "Favourites"), True)]
        groups += [(key, self.Text(tr, en), False) for key, tr, en in model.GROUPS]
        for i, (key, label, favourite) in enumerate(groups):
            button = self._Button(label, 22, 112 + i * 38,
                                  lambda k=key, f=favourite: self.SelectGroup(k, f))
            self.groupButtons.append((key, favourite, button))
        self._Label(self.Text("Sistem seç", "Select a system"), 212, 110)
        self.rows = [self._Button("", 212, 142 + i * 38, lambda n=i: self.SelectRow(n))
                     for i in range(self.PAGE_SIZE)]
        self.countLabel = self._Label("", 212, 388)
        self.previous = self._Button("<", 212, 416, lambda: self.ChangePage(-1), "compact")
        self.next = self._Button(">", 292, 416, lambda: self.ChangePage(1), "compact")
        self.detailTitle = self._Label("", 398, 112)
        self.stateLabel = self._Label("", 398, 146)
        self.description = [self._Label("", 398, 178 + i * 22) for i in range(6)]
        self.openButton = self._Button(self.Text("Ekranı Aç", "Open Screen"), 398, 332, self.Activate)
        self.favouriteButton = self._Button(self.Text("Favoriye Ekle", "Add Favourite"), 398, 370, self.ToggleFavourite)
        self.status = [self._Label("", 22, 468), self._Label("", 22, 488)]

    def Open(self):
        self.Refresh()
        self.Show()
        self.SetTop()
        self.search.SetFocus()

    def Close(self):
        self.search.KillFocus()
        self.Hide()

    def OnPressEscapeKey(self):
        self.Close()
        return True

    def Destroy(self):
        self.Close()
        self.SetCloseEvent(None)
        self.search.changed = lambda: None
        self.search.SetReturnEvent(None)
        self.search.SetEscapeEvent(None)
        for child in self.children:
            if isinstance(child, ui.Button):
                child.SetEvent(None)
            child.Hide()
        self.children = []
        self.rows = []
        self.groupButtons = []
        self.interface = None

    def SearchChanged(self):
        self.page = 0
        self.selected = None
        self.Refresh()

    def ClearSearch(self):
        self.search.SetText("")
        self.SearchChanged()
        self.search.SetFocus()

    def SelectGroup(self, group, favourites):
        self.group = group
        self.favouritesOnly = favourites
        self.SearchChanged()

    def ChangePage(self, delta):
        self.page = max(0, min(self.pages - 1, self.page + delta))
        self.selected = None
        self.Refresh()

    def SelectRow(self, index):
        if index < len(self.visible):
            self.selected = self.visible[index]["key"]
            self.Refresh()

    def _DetailLines(self, text):
        lines = []
        current = ""
        measure = self.description[0]
        for word in text.split():
            candidate = (current + " " + word).strip()
            measure.SetText(candidate)
            if current and measure.GetTextSize()[0] > 292:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines

    def Refresh(self):
        results = self.catalogue.search(self.search.GetText(), self.group, self.favouritesOnly)
        self.pages = max(1, (len(results) + self.PAGE_SIZE - 1) // self.PAGE_SIZE)
        self.page = min(self.page, self.pages - 1)
        self.visible = results[self.page * self.PAGE_SIZE:(self.page + 1) * self.PAGE_SIZE]
        if self.selected not in [row["key"] for row in self.visible]:
            self.selected = None
        for index, button in enumerate(self.rows):
            if index < len(self.visible):
                item = self.visible[index]
                button.SetText(item[self.language])
                button.SetSelected(item["key"] == self.selected)
                button.Show()
            else:
                button.Hide()
        for key, favourites, button in self.groupButtons:
            button.SetSelected(key == self.group and favourites == self.favouritesOnly)
        self.countLabel.SetText("%d / %d (%d)" % (self.page + 1, self.pages, len(results)))
        self.previous.Enable() if self.page > 0 else self.previous.Disable()
        self.next.Enable() if self.page + 1 < self.pages else self.next.Disable()
        item = model.BY_KEY.get(self.selected)
        self.detailTitle.SetText(item[self.language] if item else self.Text("Bir sistem seç", "Choose a system"))
        available = bool(item and item["action"] and callable(getattr(self.interface, item["action"], None)))
        self.stateLabel.SetText(self.Text("Mevcut ekran", "Existing screen") if available else
                               (self.Text("Planlı / açılamıyor", "Planned / unavailable") if item else ""))
        detail = item[self.language + "_info"] if item else self.Text(
            "Soldan bir grup veya arama sonucu seç. Planlı özellikler bu menüden başlatılmaz.",
            "Choose a group or search result. Planned features cannot be started here.")
        if not results:
            detail = self.Text("Sonuç yok. Aramayı temizle veya başka bir grup seç.",
                               "No results. Clear the search or choose another group.")
        lines = self._DetailLines(detail)
        for index, label in enumerate(self.description):
            label.SetText(lines[index] if index < len(lines) else "")
        self.openButton.Enable() if available else self.openButton.Disable()
        self.favouriteButton.Enable() if item else self.favouriteButton.Disable()
        self.favouriteButton.SetText(self.Text("Favoriden Çıkar", "Remove Favourite") if
                                     self.selected in self.catalogue.favourites else self.Text("Favoriye Ekle", "Add Favourite"))
        self.status[0].SetText(self.Text("Mevcut kısayollar korunur. Favoriler bu istemcide ortak saklanır.",
                                         "Existing shortcuts are preserved. Favourites are shared on this client."))
        self.status[1].SetText("" if self.preferenceOK else self.Text(
            "Favori dosyası okunamadı/kaydedilemedi; seçimler bu oturumda geçerli.",
            "Favourites could not be read/saved; changes remain in this session."))

    def ToggleFavourite(self):
        if self.catalogue.toggle_favourite(self.selected):
            self.preferenceOK = model.save_favourites(self.preferencePath, self.catalogue.favourites)
            self.Refresh()

    def Activate(self):
        # Opening a window is explicit. No auto-activation when filtering or pressing Enter.
        try:
            opened = self.catalogue.activate(self.selected, self.interface)
        except Exception:
            self.status[1].SetText(self.Text("Ekran açılamadı. Mevcut kısayoldan tekrar deneyebilirsin.",
                                           "Could not open the screen. Try its existing shortcut."))
            return
        if opened:
            self.Close()

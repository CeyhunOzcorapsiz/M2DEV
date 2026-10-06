"""Server-backed PvE dungeon and boss reference; no invented rewards/history."""
import app
import ui
import net
import item
import nonplayer
import uimodern
import uiToolTip

STATE_TEXT = {0: "Hazır", 1: "Seviye uygun değil", 2: "Beklemede", 3: "Parti koşulu",
              4: "Bilet eksik", 5: "İşlem engeli", 6: "Harita kullanılamıyor",
              7: "Çok hızlı istek", 8: "Geçersiz seçim"}
ROW_KEYS = ("index", "name", "minimum", "maximum", "partyType", "ticket", "ticketCount",
            "cooldown", "remaining", "boss", "state")

def SearchKey(text):
    return text.translate(str.maketrans("İıŞşĞğÜüÖöÇç", "IiSsGgUuOoCc")).casefold()

def Remaining(row, now):
    return max(0, row["remaining"] - int(max(0, now - row["received"])))

def IsFresh(row, now):
    return now - row["received"] < 30 and not (row["state"] == 2 and Remaining(row, now) == 0)

def Duration(seconds):
    minutes, seconds = divmod(max(0, int(seconds)), 60)
    hours, minutes = divmod(minutes, 60)
    return "%02d:%02d:%02d" % (hours, minutes, seconds)

class DungeonInfoWindow(uimodern.ModernBoardWithTitleBar):
    PAGE_SIZE = 10

    def __init__(self):
        uimodern.ModernBoardWithTitleBar.__init__(self)
        self.rows = {}
        self.loaded = False
        self.selectedDungeon = None
        self.sequence = 0
        self.pending = None
        self.view = "dungeon"
        self.filter = "all"
        self.page = 0
        self.visibleIds = []
        self.lastTime = 0
        self.lastTicket = None
        self.SetSize(840, 600)
        self.SetCenterPosition()
        self.AddFlag("movable")
        self.AddFlag("float")
        self.SetTitleName("Zindan ve Boss Rehberi — F9")
        self.SetCloseEvent(self.Close)
        self.tabs = {}
        for x, key, title in ((12, "dungeon", "Zindanlar"), (180, "boss", "Boss Rehberi")):
            self.tabs[key] = self.__Button(self, x, 35, title, lambda key=key: self.__SetView(key), "tab")
        self.btnRefresh = self.__Button(self, 716, 35, "Yenile", self.Refresh)
        self.serviceLabel = self.__Text(self, 356, 41, "Sunucu bilgisi bekleniyor")
        self.listPanel = self.__Panel(12, 76, 260, 510)
        self.cardPanel = self.__Panel(282, 76, 546, 510)
        self.__Text(self.listPanel, 10, 10, "İsim ara (Enter)")
        self.searchEdit = ui.EditLine()
        self.searchEdit.SetParent(self.listPanel)
        self.searchEdit.SetPosition(10, 30)
        self.searchEdit.SetSize(236, 18)
        self.searchEdit.SetMax(64)
        self.searchEdit.SetText("")
        self.searchEdit.SetReturnEvent(self.__FilterChanged)
        self.searchEdit.Show()
        self.filters = {}
        for x, key, title in ((10, "all", "Tümü"), (86, "ready", "Hazır"), (162, "locked", "Kilitli")):
            self.filters[key] = self.__Button(self.listPanel, x, 58, title,
                lambda key=key: self.__SetFilter(key), "compact")
        self.listStatus = self.__Text(self.listPanel, 10, 96, "Liste yüklenmedi")
        self.entryButtons = []
        for slot in range(self.PAGE_SIZE):
            button = self.__Button(self.listPanel, 10, 128 + slot * 32, "",
                lambda slot=slot: self.__SelectVisible(slot), "tab")
            badge = self.__Text(self.listPanel, 178, 133 + slot * 32, "")
            self.entryButtons.append((button, badge))
        self.btnPrevious = self.__Button(self.listPanel, 10, 472, "Önceki", lambda: self.__Page(-1), "compact")
        self.btnNext = self.__Button(self.listPanel, 178, 472, "Sonraki", lambda: self.__Page(1), "compact")
        self.pageLabel = self.__Text(self.listPanel, 109, 479, "1 / 1")
        self.titleLabel = self.__Text(self.cardPanel, 18, 16, "Zindan seç")
        self.bossLabel = self.__Text(self.cardPanel, 18, 48, "Boss bilgisi sunucudan gelir")
        self.levelLabel = self.__Text(self.cardPanel, 18, 88, "Seviye: —")
        self.partyLabel = self.__Text(self.cardPanel, 18, 114, "Giriş türü: —")
        self.cooldownLabel = self.__Text(self.cardPanel, 18, 140, "Bekleme süresi: —")
        self.statusLabel = self.__Text(self.cardPanel, 18, 174, "Durum: bilgi bekleniyor")
        self.__Text(self.cardPanel, 18, 218, "Giriş bileti / gerekli adet")
        self.ticketSlot = ui.GridSlotWindow()
        self.ticketSlot.SetParent(self.cardPanel)
        self.ticketSlot.SetPosition(18, 244)
        self.ticketSlot.ArrangeSlot(0, 1, 1, 32, 32, 0, 0)
        self.ticketSlot.SetSlotBaseImage(uimodern.ASSET_ROOT + "slot_base.tga", 1, 1, 1, 1)
        self.ticketSlot.Show()
        self.ticketLabel = self.__Text(self.cardPanel, 62, 251, "Bilgi bekleniyor")
        self.tooltip = uiToolTip.ItemToolTip()
        self.ticketSlot.SetOverInItemEvent(self.__TicketOver)
        self.ticketSlot.SetOverOutItemEvent(self.tooltip.HideToolTip)
        self.__Text(self.cardPanel, 18, 302, "Ödüller: sunucu ödül listesi sağlamıyor.")
        self.__Text(self.cardPanel, 18, 328, "Boss rehberi, mevcut zindanların boss kimliğini gösterir.")
        self.__Text(self.cardPanel, 18, 352, "Kesim geçmişi ve yeni zindan içerikleri henüz eklenmedi.")
        self.btnWarp = self.__Button(self.cardPanel, 18, 397, "Geçiş yap", self.__Travel, role="primary")
        self.__Text(self.cardPanel, 18, 438, "Geçiş, mevcut sunucu ışınlanma noktasına gider.")
        self.__Text(self.cardPanel, 18, 462, "Bilet ve bekleme süresi sunucuda tekrar kontrol edilir.")
        self.__Render()
        self.Hide()

    def __Text(self, parent, x, y, text):
        label = ui.TextLine()
        label.SetParent(parent)
        label.SetPosition(x, y)
        label.SetDefaultFontName()
        label.SetPackedFontColor(uimodern.COLORS["text"])
        label.AddFlag("not_pick")
        label.SetText(text)
        label.Show()
        return label

    def __Button(self, parent, x, y, title, event, size="large", role="secondary"):
        button = uimodern.CreateButton(role, size)
        button.SetParent(parent)
        button.SetPosition(x, y)
        button.SetText(title)
        button.SetEvent(event)
        button.Show()
        return button

    def __Panel(self, x, y, width, height):
        panel = uimodern.ModernPanel()
        panel.SetParent(self)
        panel.SetPosition(x, y)
        panel.SetSize(width, height)
        panel.Show()
        return panel

    def __BossName(self, row):
        return nonplayer.GetMonsterName(row["boss"]) or "Boss #%d" % row["boss"]

    def __SetView(self, view):
        self.view = view
        self.page = 0
        self.__Render()

    def __SetFilter(self, mode):
        self.filter = mode
        self.__FilterChanged()

    def __FilterChanged(self):
        self.page = 0
        self.__Render()

    def __Page(self, step):
        self.page += step
        self.__Render()

    def __SelectVisible(self, slot):
        if slot < len(self.visibleIds):
            self.selectedDungeon = self.visibleIds[slot]
            self.tooltip.HideToolTip()
            self.__Render()

    def __Request(self, operation, index):
        if self.pending:
            return
        if not getattr(app, "ENABLE_DUNGEON_INFO", False) or not hasattr(net, "SendDungeonJournal"):
            self.serviceLabel.SetText("Uyumlu zindan protokolü olan istemci gerekli")
            self.btnWarp.Disable()
            return
        self.sequence = self.sequence % 0xFFFFFFFF + 1
        self.pending = (operation, self.sequence, app.GetTime() + 10)
        self.serviceLabel.SetText("Liste bekleniyor..." if operation == 0 else "Geçiş doğrulanıyor...")
        self.btnRefresh.Disable()
        self.__Render()
        if not net.SendDungeonJournal(operation, index, self.sequence):
            self.pending = None
            self.serviceLabel.SetText("İstek gönderilemedi. Yenile ile tekrar dene.")
            self.btnRefresh.Enable()
            self.__Render()

    def Refresh(self):
        if self.pending:
            return
        self.rows = {}
        self.loaded = False
        self.__Request(0, 0)
        self.__Render()

    def __Travel(self):
        row = self.rows.get(self.selectedDungeon)
        if row and row["state"] == 0 and IsFresh(row, app.GetTime()) and not self.pending:
            self.__Request(1, row["index"])

    def OnJournalResult(self, operation, sequence, status, rows):
        if not self.pending or self.pending[:2] != (operation, sequence):
            return  # Ignore stale replies, including replies after Close/reopen.
        self.pending = None
        self.btnRefresh.Enable()
        if status:
            self.serviceLabel.SetText(STATE_TEXT.get(status, "Sunucu isteği reddetti") + ". Yenile ile tekrar dene.")
            if operation == 1:
                self.rows = {}  # Never keep an old ready state after a rejected travel.
        elif operation == 0:
            now = app.GetTime()
            updated = {}
            for values in rows:
                if len(values) != len(ROW_KEYS):
                    self.serviceLabel.SetText("Geçersiz sunucu listesi")
                    self.rows = {}
                    self.__Render()
                    return
                row = dict(zip(ROW_KEYS, values))
                if row["index"] <= 0 or row["index"] > 255 or row["index"] in updated or len(updated) >= 16:
                    self.serviceLabel.SetText("Geçersiz sunucu listesi")
                    self.rows = {}
                    self.__Render()
                    return
                row["received"] = now
                updated[row["index"]] = row
            self.rows = updated
            self.loaded = True
            self.serviceLabel.SetText("Sunucu bilgisi güncel" if updated else "Sunucuda kayıtlı zindan yok")
        else:
            self.serviceLabel.SetText("Geçiş sunucu tarafından başlatıldı")
            self.rows = {}
        self.__Render()

    def UpdateDungeon(self, *args):
        pass  # Modern view accepts only correlated, typed responses.

    def __Render(self):
        now = app.GetTime()
        for key, button in self.tabs.items(): button.SetSelected(key == self.view)
        for key, button in self.filters.items(): button.SetSelected(key == self.filter)
        needle = SearchKey(self.searchEdit.GetText().strip())
        ids = []
        for index, row in sorted(self.rows.items()):
            ready = row["state"] == 0 and IsFresh(row, now)
            if self.filter == "ready" and not ready or self.filter == "locked" and ready:
                continue
            if needle and needle not in SearchKey(row["name"] + " " + self.__BossName(row)):
                continue
            ids.append(index)
        pages = max(1, (len(ids) + self.PAGE_SIZE - 1) // self.PAGE_SIZE)
        self.page = max(0, min(self.page, pages - 1))
        self.visibleIds = ids[self.page * self.PAGE_SIZE:(self.page + 1) * self.PAGE_SIZE]
        if self.selectedDungeon not in self.visibleIds:
            self.selectedDungeon = self.visibleIds[0] if self.visibleIds else None
        self.pageLabel.SetText("%d / %d" % (self.page + 1, pages))
        (self.btnPrevious.Enable if self.page else self.btnPrevious.Disable)()
        (self.btnNext.Enable if self.page + 1 < pages else self.btnNext.Disable)()
        self.listStatus.SetText("%d kayıt" % len(ids) if ids else ("Sonuç bulunamadı" if self.rows else
            ("Zindan kaydı yok" if self.loaded else "Sunucu bilgisi bekleniyor")))
        for slot, (button, badge) in enumerate(self.entryButtons):
            if slot >= len(self.visibleIds):
                button.Hide(); badge.Hide(); continue
            row = self.rows[self.visibleIds[slot]]
            title = self.__BossName(row) if self.view == "boss" else row["name"]
            button.SetText(uimodern.FitText(title, 142))
            button.SetSelected(row["index"] == self.selectedDungeon)
            button.Show(); badge.Show()
            badge.SetText(uimodern.FitText(STATE_TEXT.get(row["state"], "Bilinmiyor") if IsFresh(row, now) else "Yenile", 72))
        row = self.rows.get(self.selectedDungeon)
        self.btnWarp.Disable()
        if not row:
            self.titleLabel.SetText("Zindan seç")
            for label in (self.bossLabel, self.levelLabel, self.partyLabel, self.cooldownLabel, self.statusLabel): label.SetText("—")
            self.ticketSlot.ClearSlot(0)
            self.lastTicket = None
            self.ticketLabel.SetText("Bilgi bekleniyor")
            return
        self.titleLabel.SetText(uimodern.FitText(row["name"], 510))
        self.bossLabel.SetText(uimodern.FitText("Boss: " + self.__BossName(row), 510))
        self.levelLabel.SetText("Seviye: %d – %d" % (row["minimum"], row["maximum"]))
        self.partyLabel.SetText("Giriş türü: " + {0: "Solo veya parti", 1: "Yalnız solo", 2: "Parti gerekli"}.get(row["partyType"], "Bilinmiyor"))
        remaining = Remaining(row, now)
        self.cooldownLabel.SetText("Kalan: " + Duration(remaining) if remaining else "Bekleme süresi: " + Duration(row["cooldown"]))
        state = STATE_TEXT.get(row["state"], "Bilinmiyor") if IsFresh(row, now) else "Güncel bilgi için Yenile"
        self.statusLabel.SetText("Durum: " + state)
        if not self.pending and row["state"] == 0 and IsFresh(row, now): self.btnWarp.Enable()
        key = row["ticket"], row["ticketCount"]
        if key != self.lastTicket:
            if row["ticket"]:
                self.ticketSlot.SetItemSlot(0, row["ticket"], row["ticketCount"])
                item.SelectItem(row["ticket"])
                self.ticketLabel.SetText(uimodern.FitText("%s × %d" % (item.GetItemName(), row["ticketCount"]), 460))
            else:
                self.ticketSlot.ClearSlot(0)
                self.ticketLabel.SetText("Bilet gerekmiyor")
            self.lastTicket = key

    def __TicketOver(self, slot):
        row = self.rows.get(self.selectedDungeon)
        if row and row["ticket"]:
            self.tooltip.SetItemToolTip(row["ticket"])

    def OnUpdate(self):
        now = app.GetTime()
        if self.pending and now >= self.pending[2]:
            self.pending = None
            self.rows = {}
            self.btnRefresh.Enable()
            self.serviceLabel.SetText("Sunucu yanıt vermedi. Yenile ile tekrar dene.")
        if now - self.lastTime >= 1:
            self.lastTime = now
            self.__Render()

    def Open(self):
        self.Show()
        self.SetTop()
        self.Refresh()

    def Close(self):
        self.pending = None
        self.rows = {}
        self.btnRefresh.Enable()
        self.tooltip.HideToolTip()
        self.searchEdit.KillFocus()
        self.Hide()

    def Destroy(self):
        self.Close()

    def OnPressEscapeKey(self):
        self.Close()
        return True

if not uimodern.ENABLED:
    from uidungeoninfo_legacy import DungeonInfoWindow

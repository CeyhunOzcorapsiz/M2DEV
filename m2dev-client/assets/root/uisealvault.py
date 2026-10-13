"""Mühür Kasası (K20): 14 seal slots + searchable vault (old Dragon Soul window). The server validates every change."""
import app
import ui
import item
import net
import player
import uimodern
import uitooltip
import wndMgr

SLOT_COUNT = 14
VAULT_CELLS = 960
GROUPS = (("Ekol", 0, 6), ("Yemin", 6, 9), ("Hatıra", 9, 13), ("Yoldaş", 13, 14))
CATEGORY_OF_SLOT = [0] * 6 + [1] * 3 + [2] * 4 + [3]
CATEGORY_NAMES = ("Ekol", "Yemin", "Hatıra", "Yoldaş")
STATUS = ("Tamamlandı.", "Savaş, ticaret, depo veya bekleyen bir aktarım varken mühür değiştirilemez.",
          "İstek geçersiz; kasayı yenileyin.", "Bu mühür bu yuvaya takılamaz.",
          "Bu mühür sınıfına veya alt sınıfına ait değil.", "Aynı mühür iki kez takılamaz.",
          "Yalnız bir çekirdek mühür takılabilir.", "Yalnız bir Ağır Yemin takılabilir.",
          "Hatıra yuvaları Hatıra sistemiyle açılacak.", "Kasada boş yer yok.")
SCHOOL_NAMES = ("Kızıl Tempo", "Rüzgâr Çemberi", "Fay Hattı", "Demir Nöbet", "Gölge Eş", "Toksin Simyası",
                "Avcı Gözü", "Tuzakçı", "Hayalet Kılıç", "Borç Mührü", "Kor Halkası", "Ruh Kafesi",
                "Ejderha Nefesi", "Muska Ağı", "Fırtına Yükü", "Yaşam Akımı")

def SlotCell(slot):
    return player.DRAGON_SOUL_EQUIPMENT_SLOT_START + slot

def Describe(vnum):
    item.SelectItem(vnum)
    return item.GetItemName() or str(vnum), item.GetItemSubType(), [item.GetValue(i) for i in range(4)]

class SealVaultWindow(uimodern.SystemBoardClass()):
    def __init__(self):
        uimodern.SystemBoardClass().__init__(self)
        self._width = max(320, min(600, wndMgr.GetScreenWidth() - 20))
        self._height = max(300, min(470, wndMgr.GetScreenHeight() - 20))
        self._narrow = self._width < 560
        self.SetSize(self._width, self._height)
        self.SetTitleName("Mühür Kasası")
        self.SetCloseEvent(ui.__mem_func__(self.Close))
        self.AddFlag("movable")
        self.SetPosition(max(0, (wndMgr.GetScreenWidth() - self._width) // 2), max(0, (wndMgr.GetScreenHeight() - self._height) // 2))
        self._children, self._buttons, self._slotButtons, self._vaultButtons = [], [], [], []
        self._sequence = 0
        self._busy = False
        self._selectedSlot = None
        self._selectedCell = None
        self._page = 0
        self._filter = None
        self._rows = max(1, min(9, (self._height - 190) // 28))
        y = 34
        for title, first, last in GROUPS:
            self._text(15, y, title + (" (yakında)" if title == "Hatıra" else ""))
            y += 18
            for slot in range(first, last):
                column = (slot - first) % 2
                button = self._button(15 + column * 118, y, "", lambda s=slot: self.SelectSlot(s), "large")
                self._slotButtons.append((slot, button))
                if column == 1 or slot == last - 1:
                    y += 26
        right = 15 if self._narrow else 260
        top = y + 6 if self._narrow else 34
        self.search = ui.EditLine()
        self.search.SetParent(self)
        self.search.SetPosition(right, top)
        self.search.SetSize(self._width - right - 110, 20)
        self.search.SetMax(40)
        self.search.SetText("")
        self.search.SetReturnEvent(ui.__mem_func__(self.Refresh))
        self.search.Show()
        self._button(self._width - 94, top - 2, "Ara", self.Refresh, "compact")
        filters = (("Hepsi", None), ("Ekol", 0), ("Yemin", 1), ("Yoldaş", 3))
        for index, (caption, value) in enumerate(filters):
            self._button(right + index * 72, top + 26, caption, lambda v=value: self.SetFilter(v), "middle")
        for row in range(self._rows):
            self._vaultButtons.append(self._button(right, top + 56 + row * 28, "", lambda r=row: self.SelectVault(r), "large"))
        paging = top + 60 + self._rows * 28
        self._button(right, paging, "Önceki", lambda: self.Page(-1), "middle")
        self._button(right + 107, paging, "Sonraki", lambda: self.Page(1), "middle")
        self.equip = self._button(15, self._height - 72, "Tak", self.Equip, "large", role="primary")
        self.unequip = self._button(135, self._height - 72, "Çıkar", self.Unequip, "large")
        self.resonance = self._text(15, self._height - 44, "")
        self.status = self._text(15, self._height - 26, "Mühür seçin; takma kurallarını sunucu doğrular.")
        self.tooltip = uitooltip.ItemToolTip()
        self.tooltip.HideToolTip()
        self.Hide()

    def _text(self, x, y, caption):
        label = ui.TextLine(); label.SetParent(self); label.SetPosition(x, y); label.SetText(caption)
        label.AddFlag("not_pick"); label.Show(); self._children.append(label); return label

    def _button(self, x, y, caption, event, size, role="secondary"):
        button = uimodern.CreateButton(role=role, size=size); button.SetParent(self); button.SetPosition(x, y)
        button.SetText(caption); button.SetEvent(event); button.Show(); self._buttons.append(button); return button

    def _equipped(self, slot):
        return player.GetItemIndex(player.INVENTORY, SlotCell(slot))

    def _vault(self):
        search = self.search.GetText().strip().casefold()
        rows = []
        for cell in range(VAULT_CELLS):
            try:
                vnum = player.GetItemIndex(player.DRAGON_SOUL_INVENTORY, cell)
            except Exception:
                break
            if not vnum:
                continue
            name, category, values = Describe(vnum)
            if item.GetItemType() != getattr(item, "ITEM_TYPE_EMBLEM", 35):
                continue
            if self._filter is not None and category != self._filter:
                continue
            if search and search not in name.casefold():
                continue
            rows.append((cell, vnum, name, category, values))
        rows.sort(key=lambda row: (row[3], row[2].casefold(), row[0]))
        return rows

    def _draw(self):
        counts = [0] * 16
        for slot, button in self._slotButtons:
            vnum = self._equipped(slot)
            if vnum:
                name, category, values = Describe(vnum)
                button.SetText(uimodern.FitText(name, 106)); button.SetToolTipText(name)
                if category == 0 and 0 <= values[0] < 16:
                    counts[values[0]] += 1
            else:
                button.SetText("Boş" if CATEGORY_OF_SLOT[slot] != 2 else "Kilitli")
            if hasattr(button, "SetSelected"):
                button.SetSelected(slot == self._selectedSlot)
        rows = self._vault()
        self._page = min(self._page, max(0, (len(rows) - 1) // self._rows))
        for index, button in enumerate(self._vaultButtons):
            offset = self._page * self._rows + index
            if offset >= len(rows):
                button.Hide(); continue
            cell, vnum, name, category, values = rows[offset]
            button.SetText(uimodern.FitText("%s · %s" % (CATEGORY_NAMES[category] if category < 4 else "?", name), 106))
            button.SetToolTipText(name)
            if hasattr(button, "SetSelected"):
                button.SetSelected(cell == self._selectedCell)
            button.Show()
        active = ["%s %d/6%s" % (SCHOOL_NAMES[i], c, " (ustalık)" if c >= 6 else " (rezonans)" if c >= 3 else "") for i, c in enumerate(counts) if c]
        uimodern.SetBoundedLabel(self.resonance, "Rezonans: " + (", ".join(active) if active else "yok"), self._width - 30)
        for button in self._buttons:
            if self._busy: button.Disable()
            else: button.Enable()
        if self._selectedCell is None or self._selectedSlot is None: self.equip.Disable()
        if self._selectedSlot is None or not self._equipped(self._selectedSlot): self.unequip.Disable()

    def _send(self, action, cell, slot):
        if self._busy or self._sequence >= 0xFFFFFFFF:
            return
        self._sequence += 1
        self._busy = True
        if not hasattr(net, "SendSealVault") or not net.SendSealVault(action, self._sequence, cell, slot):
            self._busy = False
            uimodern.SetBoundedLabel(self.status, "Oyun bağlantısı hazır değil.", self._width - 30)
        self._draw()

    def Open(self):
        self.Show(); self.SetTop(); self.Refresh()

    def Close(self):
        if self.tooltip: self.tooltip.HideToolTip()
        self.Hide()

    def Destroy(self):
        self.Close(); self.tooltip = None
        self._children, self._buttons, self._slotButtons, self._vaultButtons = [], [], [], []

    def Refresh(self):
        self._page = 0; self._draw()

    def SetFilter(self, value):
        self._filter = value; self._page = 0; self._draw()

    def Page(self, delta):
        self._page = max(0, self._page + delta); self._draw()

    def SelectSlot(self, slot):
        self._selectedSlot = slot
        vnum = self._equipped(slot)
        if vnum:
            self.tooltip.ClearToolTip(); self.tooltip.AddItemData(vnum, [0, 0, 0]); self.tooltip.ShowToolTip()
        self._draw()

    def SelectVault(self, row):
        rows = self._vault()
        offset = self._page * self._rows + row
        if offset >= len(rows):
            return
        cell, vnum, name, category, values = rows[offset]
        self._selectedCell = cell
        # Suggest the first empty slot of the seal's category when none fits the current choice.
        if self._selectedSlot is None or CATEGORY_OF_SLOT[self._selectedSlot] != category:
            fitting = [s for s in range(SLOT_COUNT) if CATEGORY_OF_SLOT[s] == category]
            empty = [s for s in fitting if not self._equipped(s)]
            self._selectedSlot = (empty or fitting or [None])[0]
        self.tooltip.ClearToolTip()
        sockets = [player.GetItemMetinSocket(player.DRAGON_SOUL_INVENTORY, cell, i) for i in range(3)]
        self.tooltip.AddItemData(vnum, sockets); self.tooltip.ShowToolTip()
        self._draw()

    def Equip(self):
        if self._selectedCell is not None and self._selectedSlot is not None:
            self._send(1, self._selectedCell, self._selectedSlot)

    def Unequip(self):
        if self._selectedSlot is not None:
            self._send(2, 0xFFFF, self._selectedSlot)

    def Receive(self, sequence, action, status, slot):
        if sequence != self._sequence or not self._busy:
            return
        self._busy = False
        uimodern.SetBoundedLabel(self.status, STATUS[status] if 0 <= status < len(STATUS) else "İşlem doğrulanamadı.", self._width - 30)
        if status == 0:
            self._selectedCell = None
        self._draw()

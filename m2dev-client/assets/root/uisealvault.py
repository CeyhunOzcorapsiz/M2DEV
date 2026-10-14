"""Mühür Kasası (K20): 14 seal slots + searchable vault (old Dragon Soul window). The server validates every change."""
import app
import json
import os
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
          "Hatıra yuvaları Hatıra sistemiyle açılacak.", "Kasada boş yer yok.",
          "Mühür en yüksek seviyede (+5).", "Çantada yeterli Mühür Tozu yok (önce Malzeme Deposu'ndan çekin).",
          "Yeterli yang yok.", "Kilitli mühür arındırılamaz; önce kilidi açın.")
# Mirrors SealVault::FeedDust/FeedYang/SalvageDust (common/seal_vault.h); the server recomputes everything.
FEED_DUST = (10, 25, 50, 100, 200)
FEED_YANG = (50000, 150000, 400000, 1000000, 2500000)
NO_SLOT = 0xFF
CRAFT_FEED, CRAFT_SALVAGE, CRAFT_LOCK, CRAFT_UNLOCK = 1, 2, 3, 4
LOADOUT_SAVE, LOADOUT_APPLY, LOADOUT_COUNT = 1, 2, 3
LOADOUT_NAMES_FILE = "config/seal_loadouts.json"

def LoadLoadoutNames(character):
    """Loadout names are a local convenience; the seals themselves are stored on the server."""
    try:
        with open(LOADOUT_NAMES_FILE, "r", encoding="utf-8") as handle:
            text = handle.read(16385)
        data = json.loads(text) if len(text) <= 16384 else {}
        names = data.get(character) if isinstance(data, dict) else None
        if isinstance(names, list) and len(names) == LOADOUT_COUNT and all(isinstance(n, str) and len(n) <= 24 for n in names):
            return names
    except (OSError, ValueError):
        pass
    return ["Dizilim %d" % (i + 1) for i in range(LOADOUT_COUNT)]

def SaveLoadoutNames(character, names):
    try:
        data = {}
        try:
            with open(LOADOUT_NAMES_FILE, "r", encoding="utf-8") as handle:
                data = json.loads(handle.read(16385))
        except (OSError, ValueError):
            pass
        if not isinstance(data, dict):
            data = {}
        data[character] = names
        if not os.path.isdir("config"):
            os.makedirs("config")
        temporary = LOADOUT_NAMES_FILE + ".tmp"
        with open(temporary, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False)
        os.replace(temporary, LOADOUT_NAMES_FILE)
    except OSError:
        pass

def SalvageDust(category, v1, feed, bound):
    base = (40 if v1 == 1 else 20) if category == 0 else (60 if v1 == 1 else 30) if category == 1 else 25
    base += sum(d // 2 for d in FEED_DUST[:max(0, min(5, feed))])
    return base // 2 if bound else base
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
        self._rows = max(1, min(8, (self._height - 218) // 28))
        self._loadout = 0
        self._loadoutNames = None
        y = 34
        for title, first, last in GROUPS:
            if title == "Hatıra" and getattr(app, "ENABLE_MEMORIES", 0):
                self._button(15, y - 2, "Hatıralar paneli", self.OpenMemories, "middle")
            else:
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
        loadoutY = paging + 28
        self._button(right, loadoutY, "<", lambda: self.SelectLoadout(-1), "compact")
        self.loadoutName = ui.EditLine()
        self.loadoutName.SetParent(self)
        self.loadoutName.SetPosition(right + 34, loadoutY + 3)
        self.loadoutName.SetSize(110, 20)
        self.loadoutName.SetMax(24)
        self.loadoutName.SetReturnEvent(ui.__mem_func__(self.RenameLoadout))
        self.loadoutName.Show()
        self._button(right + 148, loadoutY, ">", lambda: self.SelectLoadout(1), "compact")
        self.saveLoadout = self._button(right + 182, loadoutY, "Kaydet", self.SaveLoadout, "compact")
        self.applyLoadout = self._button(right + 240, loadoutY, "Uygula", self.ApplyLoadout, "compact", role="primary")
        self.equip = self._button(15, self._height - 72, "Tak", self.Equip, "large", role="primary")
        self.unequip = self._button(135, self._height - 72, "Çıkar", self.Unequip, "large")
        craftX = 255 if self._width >= 520 else 15
        craftY = self._height - 72 if self._width >= 520 else self._height - 98
        self.feed = self._button(craftX, craftY, "Besle (+1)", self.Feed, "middle")
        self.salvage = self._button(craftX + 82, craftY, "Arındır", self.Salvage, "middle")
        self.lock = self._button(craftX + 164, craftY, "Kilitle", self.ToggleLock, "middle")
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
            elif CATEGORY_OF_SLOT[slot] == 2:
                # Memory slots show the worn Hatıra (account-wide, server-owned); clicking opens the panel.
                name, tip = self._memoryText(slot - CATEGORY_OF_SLOT.index(2))
                button.SetText(uimodern.FitText(name, 106)); button.SetToolTipText(tip)
            else:
                button.SetText("Boş")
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
        target = self._target()
        if target is None:
            self.feed.Disable(); self.salvage.Disable(); self.lock.Disable()
        else:
            level, bound, locked = target[2]
            self.lock.SetText("Kilidi Aç" if locked else "Kilitle")
            if level >= 5: self.feed.Disable()
            if locked or target[1] != NO_SLOT: self.salvage.Disable()

    def _sockets(self, window, cell):
        return [player.GetItemMetinSocket(window, cell, i) for i in range(3)]

    def _target(self):
        """(cell, slot, (level, bound, locked), vnum) of the selected vault seal, else the selected equipped seal."""
        if self._selectedCell is not None:
            vnum = player.GetItemIndex(player.DRAGON_SOUL_INVENTORY, self._selectedCell)
            if vnum:
                return self._selectedCell, NO_SLOT, tuple(self._sockets(player.DRAGON_SOUL_INVENTORY, self._selectedCell)), vnum
        if self._selectedSlot is not None:
            vnum = self._equipped(self._selectedSlot)
            if vnum:
                return 0, self._selectedSlot, tuple(self._sockets(player.INVENTORY, SlotCell(self._selectedSlot))), vnum
        return None

    def _send(self, action, cell, slot, craft=False, loadout=False):
        if self._busy or self._sequence >= 0xFFFFFFFF:
            return
        self._sequence += 1
        self._busy = True
        sender = getattr(net, "SendSealLoadout" if loadout else "SendSealCraft" if craft else "SendSealVault", None)
        sent = sender and (sender(action, self._sequence, slot) if loadout else sender(action, self._sequence, cell, slot))
        if not sent:
            self._busy = False
            uimodern.SetBoundedLabel(self.status, "Oyun bağlantısı hazır değil.", self._width - 30)
        self._draw()

    def SetMemoryEvent(self, event):
        self.memoryEvent = event

    def SetMemoryState(self, tiers, slots):
        self._memoryTiers, self._memorySlots = tiers, list(slots)
        if self.IsShow():
            self._draw()

    def _memoryText(self, index):
        import uimemory
        slots = getattr(self, "_memorySlots", None)
        if slots is None:
            return "Hatıra", "Hatıralar paneli için tıkla."
        memory = slots[index] if index < len(slots) else uimemory.NO_MEMORY
        if memory == uimemory.NO_MEMORY or memory >= len(uimemory.MEMORIES):
            return "Boş Hatıra", "Takmak için tıkla: Hatıralar paneli açılır."
        tier = uimemory.Tier(self._memoryTiers, memory)
        return uimemory.MEMORIES[memory][0], "%s (%s)" % (uimemory.Describe(memory, tier), uimemory.TIERS[tier])

    def OpenMemories(self):
        event = getattr(self, "memoryEvent", None)
        if event:
            event()

    def Open(self):
        if self._loadoutNames is None:
            self._loadoutNames = LoadLoadoutNames(player.GetName())
            self.loadoutName.SetText(self._loadoutNames[self._loadout])
        self.Show(); self.SetTop(); self.Refresh()

    def SelectLoadout(self, delta):
        self._loadout = (self._loadout + delta) % LOADOUT_COUNT
        self.loadoutName.SetText(self._loadoutNames[self._loadout] if self._loadoutNames else "Dizilim %d" % (self._loadout + 1))

    def RenameLoadout(self):
        if self._loadoutNames is None:
            return
        name = self.loadoutName.GetText().strip()[:24] or "Dizilim %d" % (self._loadout + 1)
        self._loadoutNames[self._loadout] = name
        self.loadoutName.SetText(name)
        SaveLoadoutNames(player.GetName(), self._loadoutNames)
        self.loadoutName.KillFocus()

    def SaveLoadout(self):
        self.RenameLoadout()
        self._send(LOADOUT_SAVE, 0, self._loadout, loadout=True)

    def ApplyLoadout(self):
        self._send(LOADOUT_APPLY, 0, self._loadout, loadout=True)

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
        if CATEGORY_OF_SLOT[slot] == 2:
            self.OpenMemories()
            return
        self._selectedSlot = slot
        vnum = self._equipped(slot)
        if vnum:
            sockets = self._sockets(player.INVENTORY, SlotCell(slot))
            self.tooltip.ClearToolTip(); self.tooltip.AddItemData(vnum, sockets); self._describeSockets(vnum, sockets); self.tooltip.ShowToolTip()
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
        sockets = self._sockets(player.DRAGON_SOUL_INVENTORY, cell)
        self.tooltip.AddItemData(vnum, sockets); self._describeSockets(vnum, sockets); self.tooltip.ShowToolTip()
        self._draw()

    def Equip(self):
        if self._selectedCell is not None and self._selectedSlot is not None:
            self._send(1, self._selectedCell, self._selectedSlot)

    def Unequip(self):
        if self._selectedSlot is not None:
            self._send(2, 0xFFFF, self._selectedSlot)

    def Feed(self):
        target = self._target()
        if target is None or target[2][0] >= 5:
            return
        level = max(0, target[2][0])
        uimodern.SetBoundedLabel(self.status, "+%d besleme: %d Mühür Tozu, %s yang%s" % (level + 1, FEED_DUST[level], "{:,}".format(FEED_YANG[level]).replace(",", "."),
                                 "" if target[2][1] else " — mühür bağlanır"), self._width - 30)
        self._send(CRAFT_FEED, target[0], target[1], True)

    def Salvage(self):
        target = self._target()
        if target is None or target[1] != NO_SLOT or target[2][2]:
            return
        self._send(CRAFT_SALVAGE, target[0], NO_SLOT, True)

    def ToggleLock(self):
        target = self._target()
        if target is not None:
            self._send(CRAFT_UNLOCK if target[2][2] else CRAFT_LOCK, target[0], target[1], True)

    def _describeSockets(self, vnum, sockets):
        level, bound, locked = sockets
        self.tooltip.AppendSpace(4)
        self.tooltip.AppendTextLine("Besleme: +%d / +5" % max(0, level), self.tooltip.POSITIVE_COLOR)
        if bound: self.tooltip.AppendTextLine("Karaktere bağlı (satılamaz, takas edilemez)", self.tooltip.NEGATIVE_COLOR)
        else: self.tooltip.AppendTextLine("Satılabilir; beslenince veya yemin/yoldaş takılınca bağlanır")
        if locked: self.tooltip.AppendTextLine("Kilitli: arındırılamaz, satılamaz")
        name, category, values = Describe(vnum)
        self.tooltip.AppendTextLine("Arındırma: %d Mühür Tozu" % SalvageDust(category, values[1], level, bool(bound)))
        self.tooltip.ResizeToolTip()

    def Receive(self, sequence, action, status, slot):
        if sequence != self._sequence or not self._busy:
            return
        self._busy = False
        message = STATUS[status] if 0 <= status < len(STATUS) else "İşlem doğrulanamadı."
        if status == 0 and action == 20 + LOADOUT_SAVE:
            message = "Takılı mühürler '%s' dizilimine kaydedildi." % self.loadoutName.GetText()
        elif status == 0 and action == 20 + LOADOUT_APPLY:
            missing = (slot >> 4) & 0x0F
            message = "'%s' dizilimi takıldı." % self.loadoutName.GetText() + (" %d mühür artık sizde değil; yuvası boş kaldı." % missing if missing else "")
        uimodern.SetBoundedLabel(self.status, message, self._width - 30)
        if status == 0 and action in (1, 10 + CRAFT_SALVAGE):
            self._selectedCell = None
        self._draw()

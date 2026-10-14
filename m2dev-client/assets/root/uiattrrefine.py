"""Efsun inceltme (Revizyon 07, K14): pick a weapon or armor in the bag, preview one bonus line's
range and refine it. A worse roll keeps the old value; the server decides and charges."""
import item
import net
import player
import ui
import uimodern
import uitooltip
import wndMgr

STATUS = ("", "Savaş, ticaret, depo veya bekleyen bir işlem varken inceltme yapılamaz.", "Eşya değişti veya bulunamadı; tekrar seç.",
          "Bu satırda efsun yok.", "Bu efsun inceltilemez.", "Bu eşyanın inceltme bütçesi bitti.",
          "Çantada yeterli Mühür Tozu yok.", "Yeterli yang yok.", "İnceltme tuttu: değer yükseldi!",
          "Daha düşük geldi; eski değer korundu (bütçe kullanıldı).",
          "Veritabanı sonucu doğrulanamadı. Hiçbir bedel alınmadı; tekrar dene.",
          "Bu eşyanın bütçe kaydı geçersiz. Yetkiliye bildir; tekrar denemek sorunu çözmez.")
PREVIEW, REFINE = 1, 2
ROWS = 8

def Money(value):
    return "{:,}".format(value).replace(",", ".")

def AffectText(kind, value):
    try:
        return uitooltip.ItemToolTip.AFFECT_DICT[kind](value)
    except Exception:
        return "Efsun %d: %d" % (kind, value)

class AttrRefineWindow(uimodern.SystemBoardClass()):
    def __init__(self):
        uimodern.SystemBoardClass().__init__(self)
        self._width = max(320, min(560, wndMgr.GetScreenWidth() - 20))
        self._height = 380
        self.SetSize(self._width, self._height)
        self.SetTitleName("Efsun İnceltme")
        self.SetCloseEvent(ui.__mem_func__(self.Close))
        self.AddFlag("movable")
        self.SetPosition(max(0, (wndMgr.GetScreenWidth() - self._width) // 2), max(0, (wndMgr.GetScreenHeight() - self._height) // 2))
        self._children, self._buttons = [], []
        self.sequence = 0
        self.cell = None
        self.line = None
        self.page = 0
        self.items = []
        self._text(15, 34, "Çantadaki silah ve zırhlar")
        self.itemButtons = [self._button(15, 54 + i * 28, "", lambda r=i: self.SelectItem(r), "large") for i in range(ROWS)]
        self._button(15, 54 + ROWS * 28, "Önceki", lambda: self.Page(-1), "middle")
        self._button(100, 54 + ROWS * 28, "Sonraki", lambda: self.Page(1), "middle")
        right = 150 if self._width >= 480 else 15
        top = 34 if self._width >= 480 else 54 + (ROWS + 1) * 28
        self.title = self._text(right, top, "Bir eşya seç.")
        self.lineButtons = [self._button(right, top + 22 + i * 28, "", lambda l=i: self.SelectLine(l), "large") for i in range(5)]
        self.range = self._text(right, top + 170, "")
        self.cost = self._text(right, top + 188, "")
        self.refine = self._button(right, top + 210, "İncelt", self.Refine, "large")
        self.status = self._text(15, self._height - 26, "Sonuç aralığı önce gösterilir; değer asla düşmez.")
        self.Hide()

    def _text(self, x, y, caption):
        label = ui.TextLine(); label.SetParent(self); label.SetPosition(x, y); label.SetText(caption)
        label.AddFlag("not_pick"); label.Show(); self._children.append(label); return label

    def _button(self, x, y, caption, event, size):
        button = uimodern.CreateButton(role="secondary", size=size); button.SetParent(self); button.SetPosition(x, y)
        button.SetText(caption); button.SetEvent(event); button.Show(); self._buttons.append(button); return button

    def _scan(self):
        rows = []
        for cell in range(player.INVENTORY_PAGE_SIZE * player.INVENTORY_PAGE_COUNT):
            vnum = player.GetItemIndex(cell)
            if not vnum:
                continue
            item.SelectItem(vnum)
            if item.GetItemType() not in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR):
                continue
            if any(player.GetItemAttribute(cell, i)[0] for i in range(5)):
                rows.append((cell, vnum, item.GetItemName()))
        return rows

    def Open(self):
        self.Show(); self.SetTop(); self.Refresh()

    def Close(self):
        self.Hide()

    def Destroy(self):
        self.Hide(); self._children, self._buttons = [], []

    def Page(self, delta):
        self.page = max(0, self.page + delta); self.Refresh()

    def Refresh(self):
        self.items = self._scan()
        self.page = min(self.page, max(0, (len(self.items) - 1) // ROWS))
        for i, button in enumerate(self.itemButtons):
            index = self.page * ROWS + i
            if index < len(self.items):
                cell, vnum, name = self.items[index]
                button.SetText(uimodern.FitText(name, 120)); button.Show()
            else:
                button.Hide()
        self.DrawLines()

    def SelectItem(self, row):
        index = self.page * ROWS + row
        if index < len(self.items):
            self.cell = self.items[index][0]
            self.line = None
            self.title.SetText(self.items[index][2])
            self.range.SetText(""); self.cost.SetText("")
        self.DrawLines()

    def DrawLines(self):
        for i, button in enumerate(self.lineButtons):
            if self.cell is None:
                button.Hide(); continue
            kind, value = player.GetItemAttribute(self.cell, i)
            if not kind:
                button.Hide(); continue
            button.SetText(uimodern.FitText(("● " if i == self.line else "") + AffectText(kind, value), 180)); button.Show()
        if self.cell is None or self.line is None: self.refine.Disable()
        else: self.refine.Enable()

    def _send(self, action):
        if self.cell is None or self.line is None or not hasattr(net, "SendAttrRefine") or self.sequence >= 0xFFFFFFFF:
            return
        self.sequence += 1
        if not net.SendAttrRefine(self.sequence, action, self.cell, self.line):
            uimodern.SetBoundedLabel(self.status, "Oyun bağlantısı hazır değil.", self._width - 30)

    def SelectLine(self, line):
        self.line = line
        self.DrawLines()
        self._send(PREVIEW)

    def Refine(self):
        self._send(REFINE)

    def Receive(self, sequence, status, line, kind, current, low, high, used, budget, dust, yang):
        if sequence != self.sequence:
            return
        if kind:
            self.range.SetText("Aralık %d – %d · şu an %d" % (low, high, current))
            self.cost.SetText("Bedel: %d Mühür Tozu + %s yang · bütçe %d/%d" % (dust, Money(yang), used, budget))
        if status:
            uimodern.SetBoundedLabel(self.status, STATUS[status] if status < len(STATUS) else "İşlem doğrulanamadı.", self._width - 30)
        self.DrawLines()

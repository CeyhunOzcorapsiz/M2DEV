"""Hatıralar (K10/K22): account-wide boss Memories, four worn per character. The server unlocks
them on the first kill of a boss family and owns every value; this panel only selects."""
import net
import ui
import uimodern
import wndMgr

# Mirrors common/memories.h Table (names, passives and Normal/Usta/Efsane values).
MEMORIES = (
    ("Ork Reisi", "Orklara karşı +%{a}", "Normal vuruş hasarı −%{b}", (4, 6, 8), (1, 2, 3)),
    ("Gölge Lideri", "Mistiklere karşı +%{a}", "Karanlık direnci +%{b}", (4, 6, 8), (3, 5, 8)),
    ("Veba Taşıyıcı", "Böceklere karşı +%{a}", "Zehir hasarı −%{b}", (4, 6, 8), (10, 15, 20)),
    ("Şeytan Kral", "Şeytanlara karşı +%{a}", "Karanlık direnci +%{b}", (4, 6, 8), (3, 5, 8)),
    ("Buz Cadısı", "Buz canlılarına karşı +%{a}", "Buz direnci +%{b}", (4, 6, 8), (3, 5, 8)),
    ("Kaplan Hayaleti", "Ölümsüzlere karşı +%{a}", "Rüzgâr direnci +%{b}", (4, 6, 8), (3, 5, 8)),
    ("Dokuz Kuyruk", "Hayvanlara karşı +%{a}", "Büyü direnci +%{b}", (4, 6, 8), (2, 3, 5)),
    ("Örümcek Kraliçe", "Böceklere karşı +%{a}", "Zehir hasarı −%{b}", (4, 6, 8), (10, 15, 20)),
    ("Dev Kaplumbağa", "Çöl canlılarına karşı +%{a}", "Toprak direnci +%{b}", (4, 6, 8), (3, 5, 8)),
    ("Alev Kral", "Ateş canlılarına karşı +%{a}", "Ateş direnci +%{b}", (4, 6, 8), (3, 5, 8)),
    ("Kızıl Ejderha", "Canavarlara karşı +%{a}", "Kritik direnci +%{b}", (2, 3, 4), (2, 3, 5)),
    ("Hayalet Ağaç", "Ölümsüzlere karşı +%{a}", "Şimşek direnci +%{b}", (4, 6, 8), (3, 5, 8)),
    ("Generaller", "Canavarlara karşı +%{a}", "Delici vuruş direnci +%{b}", (2, 3, 4), (2, 3, 5)),
    ("Azrael", "Şeytanlara karşı +%{a}", "Şimşek direnci +%{b}", (4, 6, 8), (3, 5, 8)),
    ("Gnoll Lordu", "Hayvanlara karşı +%{a}", "Normal vuruş hasarı −%{b}", (4, 6, 8), (1, 2, 3)),
    ("Devler", "Canavarlara karşı +%{a}", "Büyü direnci +%{b}", (2, 3, 4), (2, 3, 5)),
)
TIERS = ("Kilitli", "Normal", "Usta", "Efsane")
STATUS = ("", "Savaşta veya bir işlem sırasında Hatıra değiştirilemez.", "İstek geçersiz.",
          "Bu Hatıra henüz açılmadı: ilgili boss'u kes.", "Aynı Hatıra iki yuvaya takılamaz.", "Hatıralar yükleniyor.")
NO_MEMORY = 0xFF
LIST, EQUIP, UNEQUIP = 1, 2, 3
ROWS = 8

def Tier(tiers, index):
    return (tiers >> (index * 2)) & 3

def Describe(index, tier):
    name, a, b, va, vb = MEMORIES[index]
    t = max(1, tier) - 1
    return "%s: %s, %s" % (name, a.replace("{a}", str(va[t])), b.replace("{b}", str(vb[t])))

class MemoryWindow(uimodern.SystemBoardClass()):
    def __init__(self):
        uimodern.SystemBoardClass().__init__(self)
        self._width = max(320, min(600, wndMgr.GetScreenWidth() - 20))
        self._height = 400
        self.SetSize(self._width, self._height)
        self.SetTitleName("Hatıralar")
        self.SetCloseEvent(ui.__mem_func__(self.Close))
        self.AddFlag("movable")
        self.SetPosition(max(0, (wndMgr.GetScreenWidth() - self._width) // 2), max(0, (wndMgr.GetScreenHeight() - self._height) // 2))
        self._children, self._buttons = [], []
        self.sequence = 0
        self.tiers = 0
        self.slots = [NO_MEMORY] * 4
        self.selected = None
        self.page = 0
        self._text(15, 34, "Takılı Hatıralar (hesabın bütün karakterleri koleksiyonu paylaşır)")
        self.slotButtons = [self._button(15 + (i % 2) * 280, 54 + (i // 2) * 28, "", lambda s=i: self.ClickSlot(s), "large") for i in range(4)]
        self._text(15, 116, "Koleksiyon")
        self.rows = [self._button(15, 136 + i * 28, "", lambda r=i: self.Select(r), "large") for i in range(ROWS)]
        self._button(15, 136 + ROWS * 28, "Önceki", lambda: self.Page(-1), "middle")
        self._button(100, 136 + ROWS * 28, "Sonraki", lambda: self.Page(1), "middle")
        self.status = self._text(15, self._height - 26, "Bir Hatıra seç, sonra bir yuvaya tıkla. Dolu yuvaya tıklamak çıkarır.")
        self.Hide()

    def _text(self, x, y, caption):
        label = ui.TextLine(); label.SetParent(self); label.SetPosition(x, y); label.SetText(caption)
        label.AddFlag("not_pick"); label.Show(); self._children.append(label); return label

    def _button(self, x, y, caption, event, size):
        button = uimodern.CreateButton(role="secondary", size=size); button.SetParent(self); button.SetPosition(x, y)
        button.SetText(caption); button.SetEvent(event); button.Show(); self._buttons.append(button); return button

    def _send(self, action, slot=0, memory=NO_MEMORY):
        if not hasattr(net, "SendMemory") or self.sequence >= 0xFFFFFFFF:
            return
        self.sequence += 1
        net.SendMemory(self.sequence, action, slot, memory)

    def Open(self):
        self.Show(); self.SetTop(); self._send(LIST); self.Draw()

    def Close(self):
        self.Hide()

    def Destroy(self):
        self.Hide(); self._children, self._buttons = [], []

    def Page(self, delta):
        self.page = max(0, min((len(MEMORIES) - 1) // ROWS, self.page + delta)); self.Draw()

    def Select(self, row):
        index = self.page * ROWS + row
        if index < len(MEMORIES):
            self.selected = index
        self.Draw()

    def ClickSlot(self, slot):
        if self.slots[slot] != NO_MEMORY and (self.selected is None or self.selected == self.slots[slot]):
            self._send(UNEQUIP, slot)
        elif self.selected is not None:
            self._send(EQUIP, slot, self.selected)

    def Draw(self):
        width = (self._width - 50) // 2
        for i, button in enumerate(self.slotButtons):
            m = self.slots[i]
            text = Describe(m, Tier(self.tiers, m)) if m != NO_MEMORY and m < len(MEMORIES) else "Boş yuva"
            button.SetText(uimodern.FitText(text, width))
        for r, button in enumerate(self.rows):
            index = self.page * ROWS + r
            if index >= len(MEMORIES):
                button.Hide(); continue
            tier = Tier(self.tiers, index)
            mark = "● " if index == self.selected else ""
            button.SetText(uimodern.FitText("%s%s · %s" % (mark, TIERS[tier], Describe(index, tier)), self._width - 40))
            button.Show()

    def Receive(self, sequence, status, tiers, s0, s1, s2, s3):
        self.tiers = tiers
        self.slots = [s0, s1, s2, s3]
        if sequence and sequence == self.sequence and 0 < status < len(STATUS):
            uimodern.SetBoundedLabel(self.status, STATUS[status], self._width - 30)
        if self.IsShow():
            self.Draw()

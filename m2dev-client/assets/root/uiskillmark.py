"""Hüner Damgaları (Revizyon 06, K12/K21): three stages of two deterministic marks per attack skill.
The window only shows choices and costs; the server checks drafts, ink, yang and stage gates."""
import net
import player
import skill
import ui
import uimodern
import wndMgr

# Mirrors common/skill_marks.h.
ATTACK_SKILLS = (1, 2, 5, 16, 17, 18, 20, 31, 32, 33, 35, 46, 47, 48, 50, 61, 62, 66, 76, 77, 78, 80, 81, 91, 92, 93, 106, 107, 108)
STAGE_LEVEL = (20, 30, 40)
STAGE_NAME = ("1. Kademe (M1)", "2. Kademe (G1)", "3. Kademe (P)")
OPTIONS = (
    (("Keskin Damga", "Güç", "Bu becerinin hasarı +%8."), ("Tasarruf", "Ritim", "Bu becerinin SP maliyeti −%15 (desteklerle birlikte en fazla %50).")),
    (("Kısa Nefes", "Ritim", "Bekleme süresi −%10 (taban 1 sn)."), ("Çoklu Damga", "Alan", "Hedef sınırı +1; ekol etkilerinde de +1 hedef.")),
    (("Kan Bedeli", "Güç", "SP yerine HP harcar, hasar +%12. Cast seni %20 HP'nin altına indiremez."),
     ("Ekol Damgası", "Odak", "Bu becerinin ekolü çekirdekse ana kaynak sınırı +1; değilse etkisizdir.")),
)
SELECT_YANG = (100000, 250000, 500000)
CHANGE_YANG = (500000, 1000000, 2000000)
STATUS = ("Damga basıldı.", "Savaş, ticaret, depo veya bekleyen bir aktarım varken damga basılamaz.", "İstek geçersiz.",
          "Yalnız saldırı becerilerine damga basılır.", "Bu kademe için beceri seviyesi yetersiz.",
          "Çantada bu ailenin Damga Taslağı yok.", "Damgayı değiştirmek için Hüner Mürekkebi gerekir.", "Yeterli yang yok.",
          "Bu damga zaten basılı.", "Damgalar yükleniyor; birazdan tekrar deneyin.")

def Choice(choices, stage):
    return (choices >> (stage * 2)) & 3

def Money(value):
    return "{:,}".format(value).replace(",", ".")

class SkillMarkWindow(uimodern.SystemBoardClass()):
    def __init__(self):
        uimodern.SystemBoardClass().__init__(self)
        self._width = max(320, min(560, wndMgr.GetScreenWidth() - 20))
        self._height = max(300, min(420, wndMgr.GetScreenHeight() - 20))
        self.SetSize(self._width, self._height)
        self.SetTitleName("Hüner Damgaları")
        self.SetCloseEvent(ui.__mem_func__(self.Close))
        self.AddFlag("movable")
        self.SetPosition(max(0, (wndMgr.GetScreenWidth() - self._width) // 2), max(0, (wndMgr.GetScreenHeight() - self._height) // 2))
        self.marks = {}
        self.sequence = 0
        self.busy = False
        self.selected = None
        self._children, self._buttons, self._skillButtons, self._optionButtons = [], [], [], []
        self.list = self._text(15, 34, "Beceriler")
        for row in range(8):
            self._skillButtons.append(self._button(15, 54 + row * 28, "", lambda r=row: self.SelectRow(r), "large"))
        right = 150 if self._width >= 480 else 15
        top = 34 if self._width >= 480 else 54 + 8 * 28
        self.title = self._text(right, top, "Bir beceri seçin.")
        for stage in range(3):
            y = top + 22 + stage * 72
            self._text(right, y, STAGE_NAME[stage])
            pair = []
            for choice in range(2):
                pair.append(self._button(right + choice * 190, y + 18, OPTIONS[stage][choice][0], lambda s=stage, c=choice: self.Pick(s, c + 1), "large"))
            self._optionButtons.append(pair)
        self.detail = self._text(right, top + 240, "")
        self.cost = self._text(right, top + 258, "")
        self.status = self._text(15, self._height - 26, "Taslaklar zindanlarda düşer, Zanaat Rotası'nda üretilir ve pazarda satılır.")
        self.page = 0
        self.Hide()

    def _text(self, x, y, caption):
        label = ui.TextLine(); label.SetParent(self); label.SetPosition(x, y); label.SetText(caption)
        label.AddFlag("not_pick"); label.Show(); self._children.append(label); return label

    def _button(self, x, y, caption, event, size):
        button = uimodern.CreateButton(role="secondary", size=size); button.SetParent(self); button.SetPosition(x, y)
        button.SetText(caption); button.SetEvent(event); button.Show(); self._buttons.append(button); return button

    def _skills(self):
        rows = []
        for vnum in ATTACK_SKILLS:
            try:
                slot = player.GetSkillSlotIndex(vnum)
                level = player.GetSkillLevel(slot) if slot else 0
            except Exception:
                level = 0
            if level > 0:
                rows.append((vnum, level))
        return rows

    def Open(self):
        self.Show(); self.SetTop(); self.Refresh()

    def Close(self):
        self.Hide()

    def Destroy(self):
        self.Hide()
        self._children, self._buttons, self._skillButtons, self._optionButtons = [], [], [], []

    def SelectRow(self, row):
        rows = self._skills()
        if row < len(rows):
            self.selected = rows[row]
        self.Refresh()

    def Refresh(self):
        rows = self._skills()
        for index, button in enumerate(self._skillButtons):
            if index >= len(rows):
                button.Hide(); continue
            vnum, level = rows[index]
            name = skill.GetSkillName(vnum) or str(vnum)
            marks = sum(1 for s in range(3) if Choice(self.marks.get(vnum, 0), s))
            button.SetText(uimodern.FitText("%s (%d/3)" % (name, marks), 120)); button.Show()
            if hasattr(button, "SetSelected"):
                button.SetSelected(bool(self.selected) and self.selected[0] == vnum)
        if not self.selected:
            for pair in self._optionButtons:
                for button in pair: button.Disable()
            return
        vnum, level = self.selected
        choices = self.marks.get(vnum, 0)
        self.title.SetText("%s · seviye %d" % (skill.GetSkillName(vnum) or vnum, level))
        for stage, pair in enumerate(self._optionButtons):
            current = Choice(choices, stage)
            for choice, button in enumerate(pair):
                name = OPTIONS[stage][choice][0]
                button.SetText(("● " if current == choice + 1 else "") + name)
                if self.busy or level < STAGE_LEVEL[stage] or current == choice + 1: button.Disable()
                else: button.Enable()

    def Pick(self, stage, choice):
        if not self.selected or self.busy:
            return
        vnum, level = self.selected
        option = OPTIONS[stage][choice - 1]
        current = Choice(self.marks.get(vnum, 0), stage)
        cost = "1 %s Taslağı + %s yang" % (option[1], Money(SELECT_YANG[stage]))
        if current:
            cost = "1 %s Taslağı + 1 Hüner Mürekkebi + %s yang (eski taslağın yarısı toz olarak döner)" % (option[1], Money(CHANGE_YANG[stage]))
        uimodern.SetBoundedLabel(self.detail, option[2], self._width - 30)
        uimodern.SetBoundedLabel(self.cost, "Bedel: " + cost, self._width - 30)
        if not hasattr(net, "SendSkillMark") or self.sequence >= 0xFFFFFFFF:
            return
        self.sequence += 1
        self.busy = True
        if not net.SendSkillMark(self.sequence, vnum, stage, choice):
            self.busy = False
            uimodern.SetBoundedLabel(self.status, "Oyun bağlantısı hazır değil.", self._width - 30)
        self.Refresh()

    def Receive(self, sequence, status, skillVnum, choices):
        self.marks[skillVnum] = choices
        if sequence and sequence == self.sequence:
            self.busy = False
            uimodern.SetBoundedLabel(self.status, STATUS[status] if 0 <= status < len(STATUS) else "İşlem doğrulanamadı.", self._width - 30)
        if self.IsShow():
            self.Refresh()

"""Başarımlar (K26): server-counted goals with power-free rewards (points, dust, drafts)."""
import item
import net
import ui
import uimodern
import wndMgr

# Mirrors common/achievements.h Table: (counter, target, points, reward vnum, count, title).
COUNTERS = ("Canavar", "Boss", "Metin", "Zindan aşaması", "Mühür besleme", "Hüner damgası", "Yükseltme", "Sözleşme", "Hatıra")
TABLE = (
    (0, 1000, 5, 59000, 20, "Avcı I"), (0, 10000, 10, 59000, 60, "Avcı II"), (0, 100000, 25, 205500, 2, "Avcı III"),
    (1, 10, 5, 59000, 30, "Boss Avcısı I"), (1, 100, 15, 205503, 1, "Boss Avcısı II"), (1, 1000, 30, 205510, 2, "Boss Avcısı III"),
    (2, 50, 5, 59000, 20, "Taş Kıran I"), (2, 500, 10, 59000, 60, "Taş Kıran II"), (2, 5000, 25, 205502, 2, "Taş Kıran III"),
    (3, 10, 5, 59000, 30, "Zindancı I"), (3, 100, 15, 205501, 1, "Zindancı II"), (3, 1000, 30, 205510, 2, "Zindancı III"),
    (4, 5, 5, 59000, 30, "Mühürcü I"), (4, 50, 15, 205503, 1, "Mühürcü II"),
    (5, 3, 5, 59000, 30, "Damgacı I"), (5, 30, 15, 205510, 1, "Damgacı II"),
    (6, 10, 5, 59000, 20, "Demirci I"), (6, 200, 15, 59000, 100, "Demirci II"),
    (7, 5, 5, 59000, 30, "Rota Ustası I"), (7, 100, 20, 205500, 1, "Rota Ustası II"),
    (8, 1, 5, 59000, 30, "Anı Toplayıcı I"), (8, 8, 15, 205502, 1, "Anı Toplayıcı II"), (8, 16, 40, 205510, 3, "Anı Toplayıcı III"),
)
STATUS = ("", "İstek geçersiz.", "Bu başarım henüz tamamlanmadı.", "Bu ödül zaten alındı.")
LIST, CLAIM = 1, 2
ROWS = 9

class AchievementWindow(uimodern.SystemBoardClass()):
    def __init__(self):
        uimodern.SystemBoardClass().__init__(self)
        self._width = max(320, min(560, wndMgr.GetScreenWidth() - 20))
        self._height = 390
        self.SetSize(self._width, self._height)
        self.SetTitleName("Başarımlar")
        self.SetCloseEvent(ui.__mem_func__(self.Close))
        self.AddFlag("movable")
        self.SetPosition(max(0, (wndMgr.GetScreenWidth() - self._width) // 2), max(0, (wndMgr.GetScreenHeight() - self._height) // 2))
        self._children, self._buttons = [], []
        self.sequence = 0
        self.claimed = 0
        self.counters = (0,) * len(COUNTERS)
        self.page = 0
        self.points = self._text(15, 34, "")
        self.rows = []
        for i in range(ROWS):
            label = self._text(15, 58 + i * 28, "")
            button = self._button(self._width - 100, 54 + i * 28, "Al", lambda r=i: self.Claim(r), "compact")
            self.rows.append((label, button))
        self._button(15, 58 + ROWS * 28, "Önceki", lambda: self.Page(-1), "middle")
        self._button(100, 58 + ROWS * 28, "Sonraki", lambda: self.Page(1), "middle")
        self.status = self._text(15, self._height - 26, "Ödüller güç vermez: toz, taslak ve başarım puanı.")
        self.Hide()

    def _text(self, x, y, caption):
        label = ui.TextLine(); label.SetParent(self); label.SetPosition(x, y); label.SetText(caption)
        label.AddFlag("not_pick"); label.Show(); self._children.append(label); return label

    def _button(self, x, y, caption, event, size):
        button = uimodern.CreateButton(role="secondary", size=size); button.SetParent(self); button.SetPosition(x, y)
        button.SetText(caption); button.SetEvent(event); button.Show(); self._buttons.append(button); return button

    def _send(self, action, index=0):
        if hasattr(net, "SendAchievement") and self.sequence < 0xFFFFFFFF:
            self.sequence += 1
            net.SendAchievement(self.sequence, action, index)

    def Open(self):
        self.Show(); self.SetTop(); self._send(LIST); self.Draw()

    def Close(self):
        self.Hide()

    def Destroy(self):
        self.Hide(); self._children, self._buttons = [], []

    def Page(self, delta):
        self.page = max(0, min((len(TABLE) - 1) // ROWS, self.page + delta)); self.Draw()

    def Claim(self, row):
        index = self.page * ROWS + row
        if index < len(TABLE):
            self._send(CLAIM, index)

    def Draw(self):
        total = sum(TABLE[i][2] for i in range(len(TABLE)) if self.claimed & (1 << i))
        self.points.SetText("Başarım puanı: %d" % total)
        for r, (label, button) in enumerate(self.rows):
            index = self.page * ROWS + r
            if index >= len(TABLE):
                label.SetText(""); button.Hide(); continue
            counter, target, points, vnum, count, title = TABLE[index]
            value = min(self.counters[counter] if counter < len(self.counters) else 0, target)
            item.SelectItem(vnum)
            reward = "%s x%d" % (item.GetItemName(), count)
            done = self.claimed & (1 << index)
            label.SetText(uimodern.FitText("%s · %s %d/%d · %s · %d puan%s" % (title, COUNTERS[counter], value, target, reward, points,
                                                                                  " · alındı" if done else ""), self._width - 130))
            if done or value < target: button.Disable()
            else: button.Enable()
            button.Show()

    def Receive(self, sequence, status, claimed, counters):
        self.claimed = claimed
        self.counters = tuple(counters)
        if sequence and sequence == self.sequence and 0 < status < len(STATUS):
            uimodern.SetBoundedLabel(self.status, STATUS[status], self._width - 30)
        if self.IsShow():
            self.Draw()

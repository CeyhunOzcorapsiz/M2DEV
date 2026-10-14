"""Rota Sözleşmeleri (Revizyon 08): two clear contracts per family, no blind draw.
The server builds the offers and counts progress; this window only shows them."""
import item
import net
import ui
import uimodern
import wndMgr

FAMILIES = ("Av", "Zanaat", "Gelişim", "Ganimet", "Demircilik", "Zindan")
GOALS = {1: "%d canavar kes (seviyen −15 ve üstü)", 2: "%d metin taşı kır", 3: "%d kez mühür besle veya arındır",
         4: "Seviyene ±5 yakın %d canavar kes", 5: "%d malzeme topla", 6: "%d yükseltme denemesi yap", 7: "%d boss kes"}
STATUS = ("", "Savaş, ticaret veya dükkân sırasında sözleşme işlenemez.", "İstek geçersiz.",
          "Önce aktif sözleşmeni bitir veya bırak.", "Aktif sözleşme yok.", "Bu teklifi bugün zaten aldın.",
          "Hedef henüz tamamlanmadı.", "Sözleşmenin süresi doldu; bırakıp yenisini alabilirsin.", "Çanta dolu.")
LIST, ACCEPT, CLAIM, ABANDON = 1, 2, 3, 4
ACTIVE = 0xFF

def Goal(kind, target):
    return GOALS.get(kind, "?") % target if kind in GOALS else "—"

def Reward(vnum, count):
    item.SelectItem(vnum)
    name = item.GetItemName() or str(vnum)
    return "%s x%d" % (name, count) if count > 1 else name

def Clock(seconds):
    return "%d sa %02d dk" % (seconds // 3600, (seconds % 3600) // 60)

class ContractWindow(uimodern.SystemBoardClass()):
    def __init__(self):
        uimodern.SystemBoardClass().__init__(self)
        self._width = max(320, min(560, wndMgr.GetScreenWidth() - 20))
        self._height = 360
        self.SetSize(self._width, self._height)
        self.SetTitleName("Rota Sözleşmeleri")
        self.SetCloseEvent(ui.__mem_func__(self.Close))
        self.AddFlag("movable")
        self.SetPosition(max(0, (wndMgr.GetScreenWidth() - self._width) // 2), max(0, (wndMgr.GetScreenHeight() - self._height) // 2))
        self._children, self._buttons = [], []
        self.family = 0
        self.sequence = 0
        self.offers = {}
        self.active = None
        columns = 3 if self._width < 480 else 6
        for index, name in enumerate(FAMILIES):
            x = 15 + (index % columns) * 86
            y = 34 + (index // columns) * 28
            self._button(x, y, name, lambda f=index: self.SetFamily(f), "middle")
        top = 34 + ((len(FAMILIES) + columns - 1) // columns) * 28 + 8
        self.rows = []
        for slot in range(2):
            y = top + slot * 64
            goal = self._text(15, y, "")
            reward = self._text(15, y + 18, "")
            button = self._button(self._width - 110, y + 4, "Kabul et", lambda s=slot: self.Accept(s), "middle")
            self.rows.append((goal, reward, button))
        y = top + 140
        self._text(15, y, "Aktif sözleşme")
        self.activeGoal = self._text(15, y + 20, "")
        self.activeInfo = self._text(15, y + 38, "")
        self.claim = self._button(self._width - 200, y + 18, "Ödülü al", self.Claim, "middle")
        self.abandon = self._button(self._width - 110, y + 18, "Bırak", self.Abandon, "middle")
        self.status = self._text(15, self._height - 26, "Teklifler her gün yenilenir; aynı gün tekrar girmek teklifi değiştirmez.")
        import app
        if getattr(app, "ENABLE_ACHIEVEMENTS", 0):
            self._button(self._width - 110, self._height - 56, "Başarımlar", self.OpenAchievements, "middle")
        self.Hide()

    def _text(self, x, y, caption):
        label = ui.TextLine(); label.SetParent(self); label.SetPosition(x, y); label.SetText(caption)
        label.AddFlag("not_pick"); label.Show(); self._children.append(label); return label

    def _button(self, x, y, caption, event, size):
        button = uimodern.CreateButton(role="secondary", size=size); button.SetParent(self); button.SetPosition(x, y)
        button.SetText(caption); button.SetEvent(event); button.Show(); self._buttons.append(button); return button

    def SetAchievementEvent(self, event):
        self.achievementEvent = event

    def OpenAchievements(self):
        event = getattr(self, "achievementEvent", None)
        if event:
            event()

    def _send(self, action, family=0, slot=0):
        if not hasattr(net, "SendContract") or self.sequence >= 0xFFFFFFFF:
            return
        self.sequence += 1
        if not net.SendContract(self.sequence, action, family, slot):
            uimodern.SetBoundedLabel(self.status, "Oyun bağlantısı hazır değil.", self._width - 30)

    def Open(self):
        self.Show(); self.SetTop(); self.SetFamily(self.family)

    def Close(self):
        self.Hide()

    def Destroy(self):
        self.Hide(); self._children, self._buttons = [], []

    def SetFamily(self, family):
        self.family = family
        self.offers = {}
        self._send(LIST, family, 0)
        self.Draw()

    def Accept(self, slot):
        self._send(ACCEPT, self.family, slot)

    def Claim(self):
        self._send(CLAIM)

    def Abandon(self):
        self._send(ABANDON)

    def Receive(self, sequence, status, family, slot, kind, target, progress, rewardVnum, rewardCount, remaining, done):
        if slot == ACTIVE:
            self.active = (family, kind, target, progress, rewardVnum, rewardCount, remaining) if kind else None
        elif family == self.family:
            self.offers[slot] = (kind, target, rewardVnum, rewardCount, done)
        if sequence == self.sequence and 0 < status < len(STATUS):
            uimodern.SetBoundedLabel(self.status, STATUS[status], self._width - 30)
        if self.IsShow():
            self.Draw()

    def Draw(self):
        for slot, (goal, reward, button) in enumerate(self.rows):
            offer = self.offers.get(slot)
            if not offer:
                goal.SetText(""); reward.SetText(""); button.Disable(); continue
            kind, target, vnum, count, done = offer
            goal.SetText(("Kolay · " if slot == 0 else "Zor · ") + Goal(kind, target) + " (3 saat)")
            reward.SetText("Ödül: " + Reward(vnum, count) + ("  · bugün alındı" if done else ""))
            if done or self.active: button.Disable()
            else: button.Enable()
        if self.active:
            family, kind, target, progress, vnum, count, remaining = self.active
            self.activeGoal.SetText("%s · %s" % (FAMILIES[family] if family < len(FAMILIES) else "?", Goal(kind, target)))
            self.activeInfo.SetText("İlerleme %d/%d · kalan %s · ödül %s" % (progress, target, Clock(remaining), Reward(vnum, count)))
            if progress >= target: self.claim.Enable()
            else: self.claim.Disable()
            self.abandon.Enable()
        else:
            self.activeGoal.SetText("Yok — bir aile seç ve teklif kabul et.")
            self.activeInfo.SetText("")
            self.claim.Disable(); self.abandon.Disable()

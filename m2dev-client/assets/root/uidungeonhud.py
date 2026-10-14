"""K17 dungeon stage HUD: goal counter, elapsed time and the 1.5 s auto advance notice.
Every value comes from the server (GC 0x03A0); the HUD hides when the dungeon clears its goal."""
import app
import ui
import wndMgr

KIND = {1: "Canavar", 2: "Metin", 3: "Boss"}

def Clock(seconds):
    return "%02d:%02d" % (seconds // 60, seconds % 60)

class DungeonHud(ui.Window):
    def __init__(self):
        ui.Window.__init__(self)
        self.AddFlag("float")
        self.AddFlag("not_pick")
        self.SetSize(260, 46)
        self.SetPosition(wndMgr.GetScreenWidth() // 2 - 130, 90)
        self.bar = ui.Bar(); self.bar.SetParent(self); self.bar.SetPosition(0, 0); self.bar.SetSize(260, 46)
        self.bar.SetColor(0xA00D121C); self.bar.AddFlag("not_pick"); self.bar.Show()
        self.goal = self._line(10, 6)
        self.info = self._line(10, 24)
        self.state = None
        self.receivedAt = 0.0
        self.Hide()

    def _line(self, x, y):
        line = ui.TextLine(); line.SetParent(self); line.SetPosition(x, y); line.SetOutline(); line.AddFlag("not_pick"); line.Show()
        return line

    def Destroy(self):
        self.Hide()

    def SetState(self, stage, kind, progress, target, elapsed, limit, cleared):
        if not kind:
            self.state = None
            self.Hide()
            return
        self.state = (stage, kind, progress, target, elapsed, limit, cleared)
        self.receivedAt = app.GetTime()
        self.goal.SetText("Aşama %d · %s %d/%d" % (stage, KIND.get(kind, "Hedef"), progress, target))
        self.Show()
        self.OnUpdate()

    def OnUpdate(self):
        if not self.state:
            return
        stage, kind, progress, target, elapsed, limit, cleared = self.state
        now = elapsed + int(app.GetTime() - self.receivedAt)
        if cleared:
            self.info.SetText("Temizlendi! Sıradaki aşama birazdan başlıyor.")
            return
        text = "Süre " + Clock(now)
        if limit:
            text += " / " + Clock(limit)
        self.info.SetText(text)

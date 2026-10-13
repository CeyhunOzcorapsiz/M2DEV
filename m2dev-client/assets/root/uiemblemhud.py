"""Mühür motoru HUD (K3): core resource, fields, resonance and oath state from GC::EMBLEM_STATE.
The server owns every value; this window only draws them and forwards the Tempo press."""
import app
import net
import player
import ui
import wndMgr

SCHOOLS = ("Kızıl Tempo", "Rüzgâr Çemberi", "Fay Hattı", "Demir Nöbet", "Gölge Eş", "Toksin Simyası",
           "Avcı Gözü", "Tuzakçı", "Hayalet Kılıç", "Borç Mührü", "Kor Halkası", "Ruh Kafesi",
           "Ejderha Nefesi", "Muska Ağı", "Fırtına Yükü", "Yaşam Akımı")
RESOURCE = ("Tempo", "Halka", "Çatlak", "Nöbet", "Gölge", "Reaktif", "Odak", "Tuzak", "Kopya", "Borç",
            "Kor", "Ruh", "Kor", "Muska", "Yük", "Akım")
# Mirrors Emblem::TempoWindowStart / TempoWindowMs (common/emblem_rules.h).
TEMPO_WINDOWS = (300, 650, 1000)
TEMPO_WINDOW_MS = 250
FLAG_WINDOW, FLAG_MASTERY, FLAG_SMALL, FLAG_SHIELD, FLAG_OATH = 1, 2, 4, 8, 16
INPUT_TEMPO, INPUT_SHIELD = 1, 2
TEMPO_SKILL = 1

class EmblemHud(ui.Window):
    def __init__(self):
        ui.Window.__init__(self)
        self.AddFlag("float")
        self.AddFlag("movable")
        self.SetSize(220, 74)
        self.SetPosition(wndMgr.GetScreenWidth() // 2 - 110, wndMgr.GetScreenHeight() - 190)
        self.state = (0, 0, 0, 0, 0, 0, 0, 0)
        self.tempoStart = 0
        self.sequence = 0
        self.bar = ui.Bar()
        self.bar.SetParent(self); self.bar.SetPosition(0, 0); self.bar.SetSize(220, 74)
        self.bar.SetColor(0xB00D121C); self.bar.AddFlag("not_pick"); self.bar.Show()
        self.title = self._line(8, 4)
        self.resource = self._line(8, 22)
        self.oaths = self._line(8, 40)
        self.window = ui.Bar()
        self.window.SetParent(self); self.window.SetPosition(8, 60); self.window.SetSize(0, 6)
        self.window.SetColor(0xFFEF4444); self.window.AddFlag("not_pick"); self.window.Show()
        self.shield = ui.Button()
        self.shield.SetParent(self)
        self.shield.SetPosition(150, 20)
        self.shield.SetUpVisual("d:/ymir work/ui/public/small_button_01.sub")
        self.shield.SetOverVisual("d:/ymir work/ui/public/small_button_02.sub")
        self.shield.SetDownVisual("d:/ymir work/ui/public/small_button_03.sub")
        self.shield.SetText("Kalkan")
        self.shield.SetEvent(ui.__mem_func__(self.ToggleShield))
        self.shield.Hide()
        self.Hide()

    def _line(self, x, y):
        line = ui.TextLine()
        line.SetParent(self); line.SetPosition(x, y); line.SetOutline(); line.AddFlag("not_pick"); line.Show()
        return line

    def Destroy(self):
        self.Hide()

    def SetState(self, resourceType, stacks, maxStacks, charges, maxCharges, flags, remainingMs, totalMs):
        self.state = (resourceType, stacks, maxStacks, charges, maxCharges, flags, remainingMs, totalMs)
        if flags & FLAG_WINDOW:
            self.tempoStart = app.GetTime() - (totalMs - remainingMs) / 1000.0
        if not resourceType and not (flags & (FLAG_OATH | FLAG_OATH << 1 | FLAG_OATH << 2)):
            self.Hide()
            return
        school = resourceType - 1
        name = SCHOOLS[school] if 0 <= school < len(SCHOOLS) else "Mühür"
        resonance = " · Ustalık" if flags & FLAG_MASTERY else " · Rezonans" if flags & FLAG_SMALL else ""
        self.title.SetText(name + resonance)
        text = "%s %d/%d" % (RESOURCE[school] if 0 <= school < len(RESOURCE) else "", stacks, maxStacks) if resourceType else ""
        if maxCharges:
            text += "   Alan %d/%d" % (charges, maxCharges)
        self.resource.SetText(text)
        kept = [("tutuluyor" if flags & (FLAG_OATH << i) else "bozuk") for i in range(3)]
        self.oaths.SetText("Yeminler: " + " · ".join(kept))
        if school == 15:
            self.shield.SetText("Kalkan" if not flags & FLAG_SHIELD else "Hasar")
            self.shield.Show()
        else:
            self.shield.Hide()
        self.Show()

    def OnUpdate(self):
        if self.state[0] != 1 or not self.tempoStart:
            self.window.SetSize(0, 6)
            return
        elapsed = int((app.GetTime() - self.tempoStart) * 1000)
        open_ = any(start <= elapsed < start + TEMPO_WINDOW_MS for start in TEMPO_WINDOWS)
        self.window.SetSize(204 if open_ else max(0, 204 - elapsed * 204 // 1250), 6)
        self.window.SetColor(0xFFEF4444 if open_ else 0x80FFFFFF)
        if elapsed > 1300:
            self.tempoStart = 0

    def _send(self, action):
        if not hasattr(net, "SendEmblemInput") or self.sequence >= 0xFFFFFFFF:
            return False
        self.sequence += 1
        return net.SendEmblemInput(action, self.sequence)

    def ToggleShield(self):
        self._send(INPUT_SHIELD)

    def TryTempo(self, localSlot):
        """A press of the Üç Yönlü Kesme slot during the cast timeline is a Tempo strike; the server judges the window."""
        if self.state[0] != 1 or not self.tempoStart or (app.GetTime() - self.tempoStart) > 1.3:
            return False
        try:
            slotType, position = player.GetLocalQuickSlot(localSlot)
        except Exception:
            return False
        if slotType != player.SLOT_TYPE_SKILL or player.GetSkillIndex(position) != TEMPO_SKILL:
            return False
        return self._send(INPUT_TEMPO)

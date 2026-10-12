"""Explicit collision swap, staged save/cancel, controller status and button legend."""
import app
import ui
import uimodern
import controlsettings as controls

class ControlsDialog(uimodern.ModernBoardWithTitleBar):
    def __init__(self):
        super().__init__()
        self.SetSize(560,500)
        self.AddFlag("movable"); self.AddFlag("float")
        self.SetTitleName("Kontroller")
        self.SetCloseEvent(self.Close)
        self.SetCenterPosition()
        self.labels=[]; self.buttons=[]; self.conflict=None
        self.pending=dict(controls.store.value,keys=list(controls.store.value["keys"]))
        for index,(name,key) in enumerate(controls.ACTIONS):
            self.Text(16,48+index*38,name)
            self.labels.append(self.Text(180,48+index*38,""))
            self.Button(264,44+index*38,"Önceki",lambda i=index:self.Cycle(i,-1))
            self.Button(392,44+index*38,"Sonraki",lambda i=index:self.Cycle(i,1))
        self.gamepad=self.Button(16,286,"",self.TogglePad)
        self.device=self.Text(264,292,"")
        self.Text(16,332,"Sol kol / yön tuşları: hareket; A: saldırı; X: toplama.")
        self.Text(16,356,"LB / RB / B / Y: hızlı yuva 1–4; Start: envanter; Back: harita.")
        self.status=self.Text(16,392,"")
        self.swap=self.Button(392,384,"Takas yap",self.Swap)
        self.Button(16,438,"Uygula",self.Apply)
        self.Button(144,438,"İptal",self.Close)
        self.Button(272,438,"Varsayılan",self.Defaults)
        self.Refresh(); self.Hide()

    def Text(self,x,y,text):
        label=ui.TextLine(); label.SetParent(self); label.SetPosition(x,y)
        label.SetDefaultFontName(); label.SetText(text); label.Show()
        return label

    def Button(self,x,y,text,event):
        button=uimodern.CreateButton("secondary","middle")
        button.SetParent(self); button.SetPosition(x,y); button.SetText(text)
        button.SetEvent(event); button.Show(); self.buttons.append(button)
        return button

    def Refresh(self):
        names=dict(controls.KEYS)
        for index,label in enumerate(self.labels): label.SetText(names[self.pending["keys"][index]])
        self.gamepad.SetText("Gamepad: " + ("Açık" if self.pending["gamepad"] else "Kapalı"))
        self.swap.Show() if self.conflict else self.swap.Hide()

    def Cycle(self,index,delta):
        pool=[key for key,name in controls.KEYS]
        key=pool[(pool.index(self.pending["keys"][index])+delta)%len(pool)]
        if controls.Assign(self.pending,index,key):
            self.conflict=None; self.status.SetText("Hazır; kaydetmek için Uygula.")
        else:
            self.conflict=(index,key)
            self.status.SetText("Tuş kullanımda. İstersen iki eylemin tuşunu takas et.")
        self.Refresh()

    def Swap(self):
        if self.conflict:
            controls.Assign(self.pending,*self.conflict,swap=True)
            self.conflict=None; self.status.SetText("Takas hazır; Uygula ile kaydet.")
            self.Refresh()

    def TogglePad(self):
        self.pending["gamepad"]=not self.pending["gamepad"]
        self.Refresh()

    def Defaults(self):
        self.pending=dict(controls.DEFAULTS,keys=list(controls.DEFAULTS["keys"]))
        self.conflict=None; self.Refresh()

    def Apply(self):
        if self.conflict:
            self.status.SetText("Önce tuş çakışmasını çöz."); return
        self.status.SetText("Kontroller kaydedildi." if controls.store.Save(self.pending) else
                            "Kaydedilemedi; önceki kontroller korundu.")

    def OnUpdate(self):
        self.device.SetText("Gamepad bağlı" if app.GetGamepadConnected() else "Gamepad bulunamadı")

    def Close(self):
        self.pending=dict(controls.store.value,keys=list(controls.store.value["keys"]))
        self.conflict=None; self.Refresh(); self.KillFocus(); self.Unlock(); self.Hide()

    def Show(self):
        super().Show(); self.Lock(); self.SetFocus()

    def OnPressEscapeKey(self): self.Close(); return True

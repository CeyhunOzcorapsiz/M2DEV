"""Bounded reconnect. Only fresh authentication and character selection are sent.

No gameplay/economy packet queue is retained or replayed.
"""
import app
import net
import ui
import uimodern

class RetryState:
    DELAYS = (2, 4, 8)
    TIMEOUT = 10

    def __init__(self, now):
        self.active = True
        self.attempts = 0
        self.waiting = False
        self.nextTry = now + self.DELAYS[0]
        self.deadline = 0

    def Tick(self, now):
        if not self.active:
            return "stop"
        if self.waiting:
            if now >= self.deadline:
                return self.Fail(now)
            return "wait"
        if now < self.nextTry:
            return "wait"
        self.attempts += 1
        self.waiting = True
        self.deadline = now + self.TIMEOUT
        return "connect"

    def Fail(self, now):
        if self.attempts >= len(self.DELAYS):
            self.active = False
            return "stop"
        # Multiple failure callbacks for one attempt cannot consume another retry.
        if self.waiting:
            self.waiting = False
            self.nextTry = now + self.DELAYS[self.attempts]
        return "retry"

class ReconnectOverlay(uimodern.ModernBoardWithTitleBar):
    def __init__(self, stream, pid):
        uimodern.ModernBoardWithTitleBar.__init__(self)
        self.stream = stream
        self.pid = pid
        self.state = RetryState(app.GetTime())
        self.SetSize(460, 144)
        self.SetTitleName("Bağlantı koptu")
        self.SetCloseEvent(self.Cancel)
        self.SetCenterPosition()
        self.label = ui.TextLine()
        self.label.SetParent(self)
        self.label.SetPosition(16, 48)
        self.label.SetText("Güvenli yeniden bağlantı hazırlanıyor…")
        self.label.Show()
        self.cancelButton = uimodern.CreateButton("secondary", "middle")
        self.cancelButton.SetParent(self)
        self.cancelButton.SetPosition(16, 88)
        self.cancelButton.SetText("İptal")
        self.cancelButton.SetEvent(self.Cancel)
        self.cancelButton.Show()
        self.Show()
        self.SetTop()
        self.Lock()
        self.locked = True

    def Finish(self):
        self.state.active = False
        if self.locked:
            self.Unlock()
            self.locked = False
        self.Hide()

    def Cancel(self):
        self.Finish()
        net.CancelReconnectLogin()
        self.stream.SetLoginPhase()

    def Failed(self, fatal=False):
        if not self.state.active:
            return
        net.CancelReconnectLogin()
        if fatal or self.state.Fail(app.GetTime()) == "stop":
            self.Cancel()
            self.stream.popupWindow.Open("Yeniden bağlantı durduruldu. Yeniden giriş yap.")

    def OnUpdate(self):
        self.SetTop()
        action = self.state.Tick(app.GetTime())
        if action == "retry":
            net.CancelReconnectLogin()
        if action == "stop":
            self.Cancel()
            return
        if action == "connect":
            # Recreate login handlers even if a previous attempt reached Loading.
            self.stream.SetLoginPhase(recovering=True)
            self.stream.reconnectTableStage = None
            net.CancelReconnectLogin()
            net.SetLoginInfo(self.stream.id, self.stream.pwd)
            net.ConnectToAccountServer(self.stream.addr, self.stream.port,
                                       self.stream.account_addr, self.stream.account_port)
            self.SetTop()
            self.label.SetText("Yeniden bağlanıyor… %d / 3" % self.state.attempts)
        elif not self.state.waiting:
            self.label.SetText("Bağlantı bekleniyor… %d sn" % max(0, int(self.state.nextTry-app.GetTime())+1))

    def OnPressEscapeKey(self):
        self.Cancel()
        return True

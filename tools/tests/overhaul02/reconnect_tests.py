"""Production retry/controller tests with deterministic clock and transport."""
import ast
from pathlib import Path
import runpy
import sys
import types
import unittest

ROOT = Path(__file__).resolve().parents[3]
for name in ("app", "net", "ui", "uimodern"):
    sys.modules[name] = types.ModuleType(name)
sys.modules["uimodern"].ModernBoardWithTitleBar = object
app = sys.modules["app"]
net = sys.modules["net"]
ns = runpy.run_path(str(ROOT / "m2dev-client/assets/root/uireconnect.py"))
State = ns["RetryState"]
Overlay = ns["ReconnectOverlay"]

# Compile the real stream coordination methods without importing game resources.
tree = ast.parse((ROOT / "m2dev-client/assets/root/networkmodule.py").read_text(encoding="utf-8"))
stream_class = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "MainStream")
selected = {"ReconnectActive", "OnAccountCharacterTable", "SetSelectCharacterPhase", "SetLoadingPhase"}
stream_class.body = [n for n in stream_class.body if isinstance(n, ast.FunctionDef) and n.name in selected]
module = ast.Module(body=[stream_class], type_ignores=[])
scope = {"net": net, "app": app}
exec(compile(ast.fix_missing_locations(module), "production_stream", "exec"), scope)
Stream = scope["MainStream"]

class Tests(unittest.TestCase):
    def test_three_retries_and_duplicate_failure(self):
        s = State(100)
        self.assertEqual(s.Tick(101), "wait")
        self.assertEqual(s.Tick(102), "connect")
        s.Fail(103); deadline = s.nextTry
        s.Fail(104)
        self.assertEqual(s.nextTry, deadline)
        self.assertEqual(s.Tick(107), "connect")
        self.assertEqual(s.Tick(117), "retry")
        self.assertEqual(s.Tick(125), "connect")
        self.assertEqual(s.Tick(135), "stop")
        self.assertFalse(s.active)
        self.assertEqual(s.attempts, 3)

    def setup_stream(self, table):
        stream = Stream()
        stream.slot = 0
        stream.reconnectTableStage = None
        stream.gameAddress = "127.0.0.1"
        stream.gamePort = 13000
        self.failures = []
        self.connects = []
        stream.reconnector = types.SimpleNamespace(pid=72, state=State(0),
            Failed=lambda **kwargs: self.failures.append(kwargs))
        net.ACCOUNT_CHARACTER_SLOT_ID = 1
        net.GetAccountCharacterSlotDataInteger = lambda slot, field: table[slot]
        net.ConnectReconnectGameServer = lambda *args: (self.connects.append(args) or True)
        return stream

    def test_phase_before_table_no_stale_slot_entry(self):
        table = [0, 0, 0, 0]
        stream = self.setup_stream(table)
        stream.SetSelectCharacterPhase()
        self.assertEqual(self.connects, [])
        table[2] = 72 # same character moved to another slot
        stream.OnAccountCharacterTable()
        self.assertEqual(self.connects, [(2, 72, "127.0.0.1", 13000)])
        self.assertEqual(stream.slot, 2)

    def test_missing_or_duplicate_pid_never_enters(self):
        for table in ([73, 0, 0, 0], [72, 72, 0, 0]):
            stream = self.setup_stream(table)
            stream.SetSelectCharacterPhase(); stream.OnAccountCharacterTable()
            self.assertEqual(self.connects, [])
            self.assertEqual(self.failures, [{"fatal": True}])

    def test_second_table_checks_identity_before_loading(self):
        table = [72, 0, 0, 0]
        stream = self.setup_stream(table)
        stream.SetLoadingPhase()
        self.assertEqual(stream.reconnectTableStage, "loading")
        table[0] = 91 # deleted/recreated while game-core login was in flight
        stream.OnAccountCharacterTable()
        self.assertEqual(self.failures, [{"fatal": True}])

    def test_second_valid_table_enters_once(self):
        app.GetTime = lambda: 20
        stream = self.setup_stream([72, 0, 0, 0])
        stream.SetLoadingPhase()
        loading = []
        stream.SetLoadingPhase = lambda **kwargs: loading.append(kwargs)
        stream.OnAccountCharacterTable(); stream.OnAccountCharacterTable()
        self.assertEqual(loading, [{"verified": True}])
        self.assertEqual(stream.reconnector.state.deadline, 65)

    def test_overlay_timeout_clears_transport_and_key(self):
        overlay = Overlay.__new__(Overlay)
        overlay.state = State(0)
        overlay.state.Tick(2)
        app.GetTime = lambda: 12
        calls = []
        net.CancelReconnectLogin = lambda: calls.append("clear")
        overlay.label = types.SimpleNamespace(SetText=lambda value: None)
        overlay.SetTop = lambda: None
        overlay.OnUpdate()
        self.assertEqual(calls, ["clear"])
        self.assertFalse(overlay.state.waiting)

    def test_cancel_disables_callbacks_and_unlocks_once(self):
        overlay = Overlay.__new__(Overlay)
        overlay.state = State(0); overlay.locked = True
        calls = []
        overlay.Unlock = lambda: calls.append("unlock")
        overlay.Hide = lambda: None
        overlay.stream = types.SimpleNamespace(SetLoginPhase=lambda: calls.append("login"))
        net.CancelReconnectLogin = lambda: calls.append("clear")
        overlay.Cancel(); overlay.Finish(); overlay.Failed()
        self.assertEqual(calls, ["unlock", "clear", "login"])
        self.assertFalse(overlay.state.active)

    def test_retry_only_fresh_auth_never_replays_gameplay(self):
        overlay = Overlay.__new__(Overlay)
        overlay.state = State(0)
        app.GetTime = lambda: 2
        calls = []
        overlay.stream = types.SimpleNamespace(id="test",pwd="memory-only",addr="127.0.0.1",
            port=13000,account_addr="127.0.0.1",account_port=11002,
            SetLoginPhase=lambda **kwargs: calls.append("login"))
        overlay.label = types.SimpleNamespace(SetText=lambda value: None)
        overlay.SetTop = lambda: None
        net.CancelReconnectLogin = lambda: calls.append("clear")
        net.SetLoginInfo = lambda *args: calls.append("credentials")
        net.ConnectToAccountServer = lambda *args: calls.append("fresh_auth")
        overlay.OnUpdate(); overlay.OnUpdate()
        self.assertEqual(calls, ["login","clear","credentials","fresh_auth"])

if __name__ == "__main__":
    unittest.main()

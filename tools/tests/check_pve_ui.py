"""Run production UI methods with controlled engine objects, flag on and off."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[2] / "m2dev-client/assets/root"

def method(file, name, env):
    module = ast.parse((ROOT / file).read_text(encoding="utf-8"))
    node = next(node for node in ast.walk(module) if isinstance(node, ast.FunctionDef) and node.name == name)
    exec(compile(ast.Module(body=[node], type_ignores=[]), file, "exec"), env)
    return env[name]

class Button:
    def __init__(self): self.disabled = False; self.shown = False; self.hidden = False
    def Disable(self): self.disabled = True
    def Show(self): self.shown = True
    def Hide(self): self.hidden = True

class PvEUI(unittest.TestCase):
    def test_actual_target_actions(self):
        for enabled in (False, True):
            sent = []
            env = {"app": SimpleNamespace(ENABLE_PVE_ONLY=enabled), "net": SimpleNamespace(SendChatPacket=sent.append)}
            buttons = {name: Button() for name in ("fight", "accept", "avenge", "party", "trade")}
            board = SimpleNamespace(BTN_FIGHT="fight", BTN_ACCEPT_FIGHT="accept", BTN_AVENGE="avenge", buttonDict=buttons, showingButtonList=[], vid=7)
            show = method("uitarget.py", "__ShowButton", env)
            for name in buttons: show(board, name)
            for name in ("fight", "accept", "avenge"): self.assertEqual(buttons[name].shown, not enabled)
            self.assertTrue(buttons["party"].shown and buttons["trade"].shown)
            method("uitarget.py", "OnPVP", env)(board)
            self.assertEqual(sent, [] if enabled else ["/pvp 7"])

    def test_actual_option_policy_and_status(self):
        for enabled in (False, True):
            selected = []
            env = {"app": SimpleNamespace(ENABLE_PVE_ONLY=enabled), "player": SimpleNamespace(PK_MODE_PEACE=0, GetPKMode=lambda: 3)}
            label = Button()
            board = SimpleNamespace(pvpModeButtonDict={i: Button() for i in range(4)},
                                    IsChild=lambda name: name == "pvp_mode", GetChild=lambda name: label)
            setattr(board, "__SetPKMode", selected.append)
            method("uigameoption.py", "__ApplyPvEPolicy", env)(board)
            for button in board.pvpModeButtonDict.values():
                self.assertEqual(button.disabled, enabled)
                self.assertEqual(button.hidden, enabled)
            self.assertEqual(label.hidden, enabled)
            method("uigameoption.py", "__RefreshPVPButtonList", env)(board)
            self.assertEqual(selected, [0 if enabled else 3])

    def test_pve_shortcuts_and_alignment_cannot_open_pvp(self):
        env = {"app": SimpleNamespace(ENABLE_PVE_ONLY=True)}
        # Accessing player/net/interface would fail: the policy must return first.
        for file, name in (("game.py", "ChangePKMode"), ("game.py", "OnChangePKMode"),
                           ("uicharacter.py", "__ShowAlignmentToolTip")):
            method(file, name, env)(SimpleNamespace())
        self.assertEqual(method("uioption.py", "__CheckPvPProtectedLevelPlayer", env)(SimpleNamespace()), 1)

    def test_hotkey_policy_legacy_compatibility(self):
        tree = ast.parse((ROOT / "constinfo.py").read_text(encoding="utf-8"))
        assignments = [n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in {"PVPMODE_ENABLE", "PVPMODE_ACCELKEY_ENABLE"} for t in n.targets)]
        for app, expected in [(SimpleNamespace(ENABLE_PVE_ONLY=True), 0), (SimpleNamespace(ENABLE_PVE_ONLY=False), 1), (SimpleNamespace(), 1)]:
            env = {"app": app}
            exec(compile(ast.Module(body=assignments, type_ignores=[]), "constinfo.py", "exec"), env)
            self.assertEqual(env["PVPMODE_ENABLE"], expected)
            self.assertEqual(env["PVPMODE_ACCELKEY_ENABLE"], expected)

    def test_actual_guild_war_dialog(self):
        for enabled in (False, True):
            sent = []; closed = []
            env = {"app": SimpleNamespace(ENABLE_PVE_ONLY=enabled), "net": SimpleNamespace(SendChatPacket=sent.append)}
            board = SimpleNamespace(GetText=lambda: "TestGuild", GetType=lambda: 0, Close=lambda: closed.append(True))
            method("uiguild.py", "__OnOK", env)(board)
            self.assertEqual(sent, [] if enabled else ["/war TestGuild 0"])
            self.assertEqual(closed, [True])

if __name__ == "__main__": unittest.main()

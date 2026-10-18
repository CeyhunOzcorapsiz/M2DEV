"""Exercise committed handlers on their own branches; no game/database writes."""
import ast
import subprocess
import unittest
from types import SimpleNamespace
from unittest.mock import Mock


def tree(branch, filename):
    data = subprocess.check_output(["git", "show", "codex/" + branch +
                                   ":m2dev-client/assets/root/" + filename])
    return ast.parse(data.decode("utf-8-sig"))


def method(branch, filename, name, **env):
    node = next(n for n in ast.walk(tree(branch, filename))
                if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(compile(ast.Module(body=[node], type_ignores=[]), filename, "exec"), env)
    return env[name]


class LocalPackageTests(unittest.TestCase):
    def test_portal_does_not_fabricate_progress(self):
        state = SimpleNamespace(bestTiers={}, selectedTier=10, selectedZoneId=1)
        method("content-portals-wave-defense", "uiancientportals.py", "__EnterPortal",
               chat=Mock())(state)
        self.assertEqual(state.bestTiers, {})

    def test_wave_button_does_not_advance_server_state(self):
        state = SimpleNamespace(currentWave=1, totalMonsters=25, remainingMonsters=25)
        method("content-portals-wave-defense", "uiwavedefense.py", "TriggerNextWave",
               chat=Mock())(state)
        self.assertEqual((state.currentWave, state.remainingMonsters), (1, 25))

    def test_lfg_has_no_fictitious_players(self):
        node = next(n for n in tree("community-titles-lfg", "uilfg.py").body
                    if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and
                    t.id == "ACTIVE_LOBBIES" for t in n.targets))
        self.assertEqual(ast.literal_eval(node.value), [])

    def test_lfg_submit_does_not_fake_registration(self):
        lobbies = []
        method("community-titles-lfg", "uilfg.py", "__OnClickSubmitLobby",
               ACTIVE_LOBBIES=lobbies, chat=Mock())(SimpleNamespace())
        self.assertEqual(lobbies, [])

    def test_delete_revalidates_character_identity(self):
        net = Mock()
        validate = method("intro-select-screen", "introselect.py", "IsDeleteTargetCurrent", net=net)
        for slot, pid, name, valid in [(0, 100, "Alpha", True), (1, 100, "Alpha", False),
                                       (0, 101, "Alpha", False), (0, 100, "Beta", False)]:
            net.GetAccountCharacterSlotDataString.return_value = name
            state = SimpleNamespace(confirmedDeleteTarget=(0, 100, "Alpha"), slot=slot,
                                    GetCharacterSlotID=lambda s: pid, PopupMessage=Mock())
            self.assertEqual(validate(state), valid)

    def test_general_chat_is_created_alongside_other_tabs(self):
        source = tree("overhaul-10-chat-tabs", "uichat.py")
        loop = next(n for n in ast.walk(source) if isinstance(n, ast.For)
                    and isinstance(n.target, ast.Tuple)
                    and [getattr(t, "id", "") for t in n.target.elts] == ["tabIdx", "cid"])
        chat = Mock()
        state = SimpleNamespace(tabChatIDs=[0, 2, 3, 4, 5], TAB_MODES=[(0,)] * 5)
        exec(compile(ast.Module(body=[loop], type_ignores=[]), "uichat.py", "exec"),
             {"self": state, "chat": chat, "ALL_MODES": [0, 1]})
        self.assertEqual([call.args[0] for call in chat.CreateChatSet.call_args_list], [0, 2, 3, 4, 5])


if __name__ == "__main__":
    unittest.main()

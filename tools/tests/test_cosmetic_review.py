"""Execute production handlers without requiring the native game renderer."""
import ast
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[2] / "m2dev-client/assets/root"


def handler(file, name, **globals_):
    tree = ast.parse((ROOT / file).read_text(encoding="utf-8-sig"))
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    module = ast.Module(body=[node], type_ignores=[])
    exec(compile(module, file, "exec"), globals_)
    return globals_[name]


class CosmeticReviewTests(unittest.TestCase):
    def test_reward_request_does_not_consume_or_claim_anything(self):
        state = SimpleNamespace(claimedTiers=set(), curTier=30, rewardRows=[{"tierIndex": 15}])
        before = dict(vars(state))
        handler("uiseasonpass.py", "__ClaimRewardByRow", chat=Mock())(state, 0)
        self.assertEqual(vars(state), before)
        self.assertEqual(state.claimedTiers, set())

    def test_local_progress_is_not_account_authority(self):
        state = SimpleNamespace(curTier=30, curExp=900, claimedTiers={1}, missions={"d1": 999})
        handler("uiseasonpass.py", "__LoadConfig")(state)
        self.assertEqual((state.curTier, state.curExp, state.claimedTiers, state.missions),
                         (0, 0, set(), {}))

    def test_transmog_does_not_claim_local_ownership(self):
        state = SimpleNamespace(unlockedIds={1001}, activeTransmogs={"1": 1001})
        handler("uiwardrobe.py", "__LoadConfig")(state)
        self.assertEqual((state.unlockedIds, state.activeTransmogs), (set(), {}))

    def test_preview_does_not_mutate_live_character(self):
        native = Mock()
        handler("uiwardrobe.py", "__OnTryOn", chat=Mock(), chr=native)(SimpleNamespace())
        self.assertEqual(native.mock_calls, [])

    def test_photo_restores_only_previously_visible_windows(self):
        class Window:
            def __init__(self, visible): self.visible = visible
            def IsShow(self): return self.visible
            def Show(self): self.visible = True
            def Hide(self): self.visible = False
        windows = [Window(v) for v in (True, False, True, True, False)]
        interface = SimpleNamespace(**dict(zip(
            ("wndTaskBar", "wndMiniMap", "wndChat", "wndCharacter", "wndInventory"), windows)))
        state = SimpleNamespace(interface=interface, IsShow=lambda: False, controlBar=Mock(),
                                watermark=Mock(), showWatermark=True, Show=Mock(), SetTop=Mock(), Hide=Mock())
        app = Mock()
        app.GetCamera.return_value = (1200, 25, 0, 100)
        handler("uiphotomode.py", "Open", app=app, chat=Mock())(state)
        self.assertTrue(all(not w.visible for w in windows))
        handler("uiphotomode.py", "Close", app=app, chat=Mock())(state)
        self.assertEqual([w.visible for w in windows], [True, False, True, True, False])
        app.SetCamera.assert_called_once_with(1200, 25, 0, 100)

    def test_failed_screenshot_reports_failure(self):
        import os
        state = SimpleNamespace(flashOverlay=Mock())
        toast = Mock()
        state._PhotoModeWindow__ShowToast = toast
        # Extracted method is not class-name mangled.
        setattr(state, "__ShowToast", toast)
        grp = Mock()
        grp.SaveScreenShotToPath.return_value = (False, "")
        grp.SaveScreenShot.return_value = (False, "")
        handler("uiphotomode.py", "CaptureScreenshot", os=SimpleNamespace(getcwd=lambda: "test", sep="/",
                path=SimpleNamespace(exists=lambda p: True, basename=os.path.basename)),
                grp=grp, snd=Mock(), chat=Mock())(state)
        self.assertIn("kaydedilemedi", toast.call_args.args[0])


if __name__ == "__main__":
    unittest.main()

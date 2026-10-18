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
    def test_wardrobe_is_server_authority(self):
        # The archive window may only ask the server: no local files, no live character edits.
        tree = ast.parse((ROOT / "uiwardrobe.py").read_text(encoding="utf-8-sig"))
        imports = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
        self.assertFalse(imports & {"chr", "json", "os", "player_settings"}, imports)
        calls = {node.func.attr for node in ast.walk(tree)
                 if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                 and isinstance(node.func.value, ast.Name) and node.func.value.id == "net"}
        self.assertEqual(calls, {"SendWardrobeRequest"})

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

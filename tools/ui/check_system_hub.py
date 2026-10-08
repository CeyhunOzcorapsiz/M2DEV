"""NAV-01 regression: real modules, isolated preferences, no live rendering claim."""
import ast
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "m2dev-client/assets/root"
SCRATCH = ROOT / "m2dev-server-src/build/system-hub-tests"
SCRATCH.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ASSETS))
import systemhubmodel as model

def require(condition, message):
    if not condition:
        raise AssertionError(message)

class ModelTests(unittest.TestCase):
    def test_turkish_english_and_encoded_search(self):
        catalogue = model.Catalogue()
        for query in ("YILDIZ", "yıldız", "YİLDİZ", "STAR", "Yıldız".encode("cp1254")):
            self.assertEqual([e["key"] for e in catalogue.search(query)], ["starmap"])
        self.assertIn("styles", [e["key"] for e in catalogue.search("kostum")])
        self.assertIn("buildstudio", [e["key"] for e in catalogue.search("rün")])
        self.assertEqual(catalogue.search("not-a-system"), [])

    def test_groups_favourites_and_unknown_ids(self):
        catalogue = model.Catalogue(["market", "../bad"])
        self.assertEqual([e["key"] for e in catalogue.search(favourites_only=True)], ["market"])
        self.assertEqual(catalogue.search(group="build", favourites_only=True), [])
        self.assertFalse(catalogue.toggle_favourite("../bad"))
        catalogue.toggle_favourite("market")
        self.assertEqual(catalogue.search(favourites_only=True), [])

    def test_explicit_routes_and_planned_entries(self):
        calls = []
        interface = types.SimpleNamespace(ToggleCharacterWindow=lambda *a: calls.append(a))
        catalogue = model.Catalogue()
        self.assertFalse(catalogue.activate("buildstudio", interface))
        self.assertFalse(catalogue.activate("unknown", interface))
        self.assertFalse(catalogue.activate("market", interface))
        self.assertEqual(calls, [])
        self.assertTrue(catalogue.activate("skills", interface))
        self.assertEqual(calls, [("SKILL",)])

    def test_persistence_corruption_size_and_write_failure(self):
        with tempfile.TemporaryDirectory(dir=SCRATCH) as folder:
            path = os.path.join(folder, "favourites.json")
            self.assertEqual(model.load_favourites(path), ((), True))
            self.assertTrue(model.save_favourites(path, {"market", "unknown"}))
            self.assertEqual(model.load_favourites(path), (("market",), True))
            self.assertEqual(len(list(Path(folder).glob("*.tmp"))), 0)
            for payload in (b"{bad", b"[123]", b"{}", b"[" * 1500 + b"]" * 1500, b" " * 4097):
                Path(path).write_bytes(payload)
                self.assertEqual(model.load_favourites(path), ((), False))
            self.assertFalse(model.save_favourites(os.path.join(folder, "missing", "x.json"), {"market"}))
            with patch("builtins.open", side_effect=PermissionError("read-only client directory")):
                self.assertFalse(model.save_favourites(path, {"market"}))

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def ui_checks():
    # Reuse the texture-reading stub, so actual modern assets and sizes are checked.
    pilot = load("hub_pilot_stub", ROOT / "tools/ui/check_modern_ui.py")

    class Widget(pilot.Window):
        def __init__(self, *a):
            super().__init__(*a)
            self.visible = False
            self.focus = False
        def Show(self): self.visible = True
        def Hide(self): self.visible = False
        def IsShow(self): return self.visible
        def SetFocus(self): self.focus = True
        def KillFocus(self): self.focus = False
        def SetEscapeEvent(self, event): self.escapeEvent = event
        def SetCloseEvent(self, event): self.closeEvent = event
        def OnIMEUpdate(self): pass
        def GetTextSize(self): return (len(getattr(self, "text", "")) * 8, 12)

    class FakeInterface:
        def __init__(self):
            self.calls = []
            for e in model.ENTRIES:
                if e["action"]:
                    setattr(self, e["action"], lambda *a, name=e["action"]: self.calls.append((name, a)))

    saved_cwd = os.getcwd()
    try:
        with tempfile.TemporaryDirectory(dir=SCRATCH) as folder:
            for locale in ("tr", "en"):
                sys.modules["app"] = types.SimpleNamespace(ENABLE_MODERN_UI=True, GetLocalePath=lambda: "locale/" + locale)
                sys.modules["ui"] = types.SimpleNamespace(**{n: Widget for n in ("Button", "Window", "Bar", "TextLine", "EditLine", "BoardWithTitleBar")}, __mem_func__=lambda callback: callback)
                load("uimodern", ASSETS / "uimodern.py")
                hubmod = load("uisystemhub", ASSETS / "uisystemhub.py")
                hubmod.PREFERENCE_FILE = os.path.join(folder, locale + "-favourites.json")
                interface = FakeInterface()
                hub = hubmod.SystemHub(interface)
                require(not interface.calls, "construction must not dispatch screen actions")
                hub.Open()
                hub.search.SetText("pazar")
                hub.search.OnIMEUpdate()
                require([e["key"] for e in hub.visible] == ["market"], "IME search route")
                require(not hub.openButton.enabled, "search must not auto-select/activate")
                hub.SelectRow(0)
                hub.ToggleFavourite()
                require("market" in hub.catalogue.favourites, "save favourite")
                hub.SelectGroup(None, True)
                require([e["key"] for e in hub.visible] == ["market"], "favourite group uses registry IDs")
                hub.SelectRow(0)
                require(hub.openButton.enabled, "existing callback route enabled")
                hub.Activate()
                require(interface.calls == [("ToggleOfflineShopWindow", ())], "one explicit screen route")
                require(not hub.IsShow() and not hub.search.focus, "close releases input focus")
                hub.Open()
                hub.search.SetText("pet")
                hub.SearchChanged()
                hub.SelectRow(0)
                require(not hub.openButton.enabled, "planned pet route cannot activate")
                hub.Activate()
                require(len(interface.calls) == 1, "planned route must not dispatch")
                hub.ClearSearch()
                hub.SelectGroup(None, False)
                hub.ChangePage(1)
                require(hub.page == 1 and hub.selected is None, "pagination clears stale selection")
                for child in hub.children:
                    if child.visuals:
                        x, y = child.position
                        w, h = child.size
                        require(x >= 0 and y >= 0 and x + w <= 720 and y + h <= 520, "button within hub bounds")
                hub.OnPressEscapeKey()
                require(not hub.IsShow() and not hub.search.focus, "ESC focus")
                reopened = hubmod.SystemHub(interface)
                # Disk data must exactly match the state, independent of labels.
                require(reopened.catalogue.favourites == hub.catalogue.favourites, "persisted favourites on reopen")
                reopened.Destroy()
                hub.ClearSearch()
                hub.SelectGroup(None, False)
                hub.search.SetText("market")
                hub.SearchChanged()
                hub.SelectRow(0)
                interface.ToggleOfflineShopWindow = lambda: (_ for _ in ()).throw(RuntimeError("test route failure"))
                hub.Open()
                hub.Activate()
                require(hub.IsShow() and hub.status[1].text, "failed route leaves a usable hub and status")
                hub.Destroy()
                require(hub.interface is None and not hub.children, "destroy clears owner and callbacks")

            # Exercise actual toolbar class and Interface flag guard without loading the whole game.
            inventory_ast = ast.parse((ASSETS / "uiinventory.py").read_text(encoding="utf-8"))
            toolbar_ast = next(n for n in inventory_ast.body if isinstance(n, ast.ClassDef) and n.name == "QuickSystemToolbar")
            interface_ast = ast.parse((ASSETS / "interfaceModule.py").read_text(encoding="utf-8"))
            interface_class = next(n for n in interface_ast.body if isinstance(n, ast.ClassDef) and n.name == "Interface")
            toggle_ast = next(n for n in interface_class.body if isinstance(n, ast.FunctionDef) and n.name == "ToggleSystemHub")
            for enabled in (False, True):
                app = types.SimpleNamespace(ENABLE_MODERN_UI=enabled)
                env = dict(ui=sys.modules["ui"], app=app)
                exec(compile(ast.Module(body=[toolbar_ast], type_ignores=[]), "actual_toolbar", "exec"), env)
                fake = FakeInterface()
                fake.ToggleSystemHub = lambda: fake.calls.append(("hub", ()))
                toolbar = env["QuickSystemToolbar"](types.SimpleNamespace(interface=fake))
                require(len(toolbar.buttons) == (11 if enabled else 10), "toolbar flag fallback")
                if enabled:
                    toolbar.buttons[0].event()
                    require(fake.calls == [("hub", ())], "menu entry callback")
                else:
                    exec(compile(ast.Module(body=[toggle_ast], type_ignores=[]), "actual_flag_guard", "exec"), env)
                    env["ToggleSystemHub"](None)  # Must return before accessing self/importing hub.
                    require(not fake.calls and toolbar.size == (44, 268), "legacy toolbar unchanged")
    finally:
        os.chdir(saved_cwd)
    print("Real hub UI: TR/EN, IME, explicit routing, planned states, favourites, paging, focus, bounds and flag fallback passed.")

if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ModelTests))
    if not result.wasSuccessful():
        raise SystemExit(1)
    ui_checks()

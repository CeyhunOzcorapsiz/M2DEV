"""Construct the real pilot UI in both flag modes with a native-window stub.

Checks asset loading, control bounds and event routes without claiming a live
game rendering test. Uses the actual production Python modules.
"""
import importlib.util
import json
from pathlib import Path
import struct
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "m2dev-client/assets"
TOKENS = json.loads((ROOT / "docs/design/modern-ui-tokens.json").read_text())
windows = []

class Window:
    def __init__(self, *args):
        self.parent = None
        self.position = (0, 0)
        self.size = (0, 0)
        self.event = None
        self.visuals = {}
        self.enabled = True
        windows.append(self)

    def SetParent(self, parent): self.parent = parent
    def SetPosition(self, x, y): self.position = (x, y)
    def SetSize(self, w, h): self.size = (w, h)
    def SetEvent(self, event, *args): self.event = lambda: event(*args)
    def SetReturnEvent(self, event): self.returnEvent = event
    def SetText(self, text, *args): self.text = text
    def SetTextColor(self, color): self.textColor = color
    def GetText(self): return self.text
    def Enable(self): self.enabled = True
    def Disable(self): self.enabled = False
    def Down(self): self.down = True
    def SetUp(self): self.down = False
    def __del__(self): pass
    def _visual(self, state, path):
        self.visuals[state] = path
        if path.endswith(".tga"):
            file = ASSETS / "ETC" / path.removeprefix("d:/")
            data = file.read_bytes()
            width, height = struct.unpack_from("<HH", data, 12)
            assert data[2] == 2 and data[16:18] == bytes((32, 0x28))
            assert len(data) == 18 + width * height * 4
            self.size = (width, height)
        else:
            self.size = (88 if "large" in path else 61, 21)
    def SetUpVisual(self, path): self._visual("default", path)
    def SetOverVisual(self, path): self._visual("hover", path)
    def SetDownVisual(self, path): self._visual("pressed", path)
    def SetDisableVisual(self, path): self._visual("disabled", path)
    def __getattr__(self, name):
        if name.startswith(("Set", "Show", "Hide", "AddFlag")):
            return lambda *args: None
        raise AttributeError(name)

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def run(flag):
    windows.clear()
    sent = []
    sys.modules["app"] = types.SimpleNamespace(ENABLE_MODERN_UI=flag)
    sys.modules["ui"] = types.SimpleNamespace(**{n: Window for n in
        ("Button", "Window", "Bar", "TextLine", "EditLine", "BoardWithTitleBar")})
    sys.modules["net"] = types.SimpleNamespace(SendChatPacket=sent.append,
        SendOfflineShopSearch=lambda keyword: sent.append(("search", keyword)))
    for n in ("item", "player", "chat"):
        sys.modules[n] = types.SimpleNamespace()
    modern = load("uimodern", ASSETS / "root/uimodern.py")
    shop = load("uiofflineshop", ASSETS / "root/uiofflineshop.py").OfflineShopWindow()
    buttons = [w for w in windows if w.visuals]
    assert len(buttons) in (15, 22)  # Eight controls plus seven purchase rows (and optional history buttons).
    for button in buttons:
        assert len(button.visuals) == (4 if flag else 3)
        x, y = button.position
        w, h = button.size
        pw, ph = button.parent.size
        assert x >= 0 and y >= 0 and x + w <= pw and y + h <= ph, (button.position, button.size, button.parent.size)
    shop.searchEdit.SetText("Kılıç")
    shop.searchEdit.returnEvent()
    assert sent[-1] == ("search", "Kılıç")
    shop.tabBtnMarket.event()
    assert shop.activeTab == 1 and sent[-1] == ("search", "")
    if flag:
        shop.tabBtnMarket.SetUp()  # Native mouse-out must not clear selection.
        assert "/primary_tab_default.tga" in shop.tabBtnMarket.visuals["default"]
        assert "/secondary_tab_default.tga" in shop.tabBtnMyShop.visuals["default"]
        button = shop.btnWithdraw
        button.Disable()
        button.SetText("Yang Çek")
        assert not button.enabled and button.textColor == modern.COLORS["disabled"]
        button.Enable()
        assert button.enabled and button.textColor == modern.COLORS["text"]
    assert modern.PanelColor("canvas", 123) == (modern.COLORS["canvas"] if flag else 123)

if __name__ == "__main__":
    for value in (False, True):
        run(value)
    print("Both flag modes: texture loading, 15 control bounds, Enter/search/tab routes and disabled text passed.")

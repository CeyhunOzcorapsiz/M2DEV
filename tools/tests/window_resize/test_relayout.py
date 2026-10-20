# Checks ui.RelayoutScreen/RelayoutWindow: after a window resize every piece stays on the edge it was
# laid out against, full-width pieces stretch and full-screen art is rescaled.
# Run: python tools/tests/window_resize/test_relayout.py
import os
import sys
import types

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "m2dev-client", "assets", "root"))


class FakeWndMgr(types.ModuleType):
    """Stores window geometry by handle, the way the engine does."""
    def __init__(self):
        types.ModuleType.__init__(self, "wndMgr")
        self.rects, self.scales, self.next = {}, {}, 1

    def _register(self, *args):
        handle, self.next = self.next, self.next + 1
        self.rects[handle] = [0, 0, 0, 0]
        return handle

    def __getattr__(self, name):
        if name.startswith("Register"):
            return self._register
        return lambda *args, **kwargs: 0

    def SetWindowPosition(self, h, x, y): self.rects[h][0:2] = [x, y]
    def SetWindowSize(self, h, w, hh): self.rects[h][2:4] = [w, hh]
    def GetWindowLocalPosition(self, h): return tuple(self.rects[h][0:2])
    def GetWindowWidth(self, h): return self.rects[h][2]
    def GetWindowHeight(self, h): return self.rects[h][3]
    def SetScale(self, h, x, y): self.scales[h] = (x, y)


def stub(name, module=None):
    module = module or types.ModuleType(name)
    if not isinstance(module, FakeWndMgr):
        module.__getattr__ = lambda attr: (lambda *a, **k: 0)
    sys.modules[name] = module
    return module


wnd = stub("wndMgr", FakeWndMgr())
for name in ("app", "ime", "grp", "snd", "item", "skill", "localeInfo", "dbg", "guild", "player", "chr",
             "chrmgr", "net", "systemSetting", "uiScriptLocale", "pack", "nonplayer", "constInfo", "mouseModule",
             "background", "event", "quest", "messenger", "safebox", "shop", "exchange", "textTail"):
    stub(name)
sys.modules["app"].IsRTL = lambda: False

import builtins  # noqa: E402
builtins.TRUE, builtins.FALSE = True, False   # the client defines these globally
import ui  # noqa: E402

failures = []


def check(label, got, want):
    if got != want:
        failures.append("%s: got %r, want %r" % (label, got, want))


def make(cls, x, y, w, h, parent=None):
    window = cls()
    if parent is not None:
        window.SetParent(parent)
        parent.Children.append(window)
    window.SetPosition(x, y)
    window.SetSize(w, h)
    return window


screen = make(ui.ScriptWindow, 0, 0, 1024, 768)
left = make(ui.Window, 24, 104, 300, 560, screen)            # left panel, vertically centred
right = make(ui.Window, 700, 104, 300, 560, screen)          # right panel
center = make(ui.Window, 412, 334, 200, 100, screen)         # centered dialog
bottom = make(ui.Window, 462, 708, 100, 40, screen)          # bottom-centre arrows
arrow_l = make(ui.Window, 442, 708, 35, 40, screen)          # pair of arrows either side of the middle
arrow_r = make(ui.Window, 547, 708, 35, 40, screen)
header = make(ui.ScriptWindow, 0, 0, 1024, 54, screen)       # full-width header bar
header_right = make(ui.Window, 900, 10, 100, 20, header)     # right end of the header
art = make(ui.ExpandedImageBox, 0, 0, 1024, 768, screen)     # full-screen background art
art.SetScale(1.0, 1.0)
# Built in code (SetParent only, not in Children), like the language bar on the login screen.
langbar = ui.Window()
langbar.SetParent(screen)
langbar.SetPosition(0, 20)
langbar.SetSize(1024, 35)

ui.RelayoutScreen(screen, 1400, 840)

check("screen size", (screen.GetWidth(), screen.GetHeight()), (1400, 840))
check("left panel stays left and centred", left.GetLocalPosition(), (24, 140))
check("right panel keeps distance to right edge", right.GetLocalPosition(), (1076, 140))
check("centered dialog stays centered", center.GetLocalPosition(), (600, 370))
check("bottom arrows stay at bottom centre", bottom.GetLocalPosition(), (650, 780))
check("arrow pair keeps its spacing", (arrow_l.GetLocalPosition(), arrow_r.GetLocalPosition()), ((630, 780), (735, 780)))
check("header stretches", (header.GetWidth(), header.GetHeight()), (1400, 54))
check("header child follows right edge", header_right.GetLocalPosition(), (1276, 10))
check("code-built full-width bar stretches", (langbar.GetWidth(), langbar.GetLocalPosition()), (1400, (0, 20)))
check("code-built child knows its parent", langbar.HasLayoutParent(), True)
check("art rescaled", wnd.scales[art.hWnd], (1400 / 1024.0, 840 / 768.0))

ui.RelayoutScreen(screen, 1024, 768)
check("right panel back", right.GetLocalPosition(), (700, 104))
check("header child height axis untouched", header_right.GetLocalPosition(), (900, 10))
check("centered back", center.GetLocalPosition(), (412, 334))
check("header back", header.GetWidth(), 1024)
check("art back", wnd.scales[art.hWnd], (1.0, 1.0))

# Interface-style top-level window (no parent), e.g. the minimap at the top right.
minimap = make(ui.Window, 880, 0, 136, 160)
ui.RelayoutWindow(minimap, 1024, 768, 1920, 1080)
check("top-level minimap follows right edge", minimap.GetLocalPosition(), (1776, 0))

# Top-level sweep: every live window without a parent; runs once per size change.
parked = make(ui.Window, 0, 768, 1024, 60)      # cinematic bar parked just below the screen
parked_top = make(ui.Window, 0, -60, 1024, 60)  # and its twin above it
quest_list = [make(ui.Window, 20, y, 120, 20) for y in (250, 340, 400, 470)]   # stacked list, left side
panel = make(ui.Window, 900, 700, 100, 50)       # bottom-right panel
ui.RelayoutTopLevel(1024, 768, 1280, 800)
ui.RelayoutTopLevel(1024, 768, 1280, 800)        # a second phase window repeating the call changes nothing
check("parked bar stays below the screen", parked.GetLocalPosition()[1] >= 800, True)
check("parked top bar stays above", parked_top.GetLocalPosition(), (0, -60))
check("stacked list stays together", [w.GetLocalPosition()[1] for w in quest_list], [250, 340, 400, 470])
check("bottom-right panel follows both edges once", panel.GetLocalPosition(), (1156, 732))

# Tiled taskbar background: starts at x=263 and repeats a 256px image to the right edge.
bar = make(ui.ScriptWindow, 0, 731, 1024, 37)
tile = make(ui.ExpandedImageBox, 263, 0, 256, 37, bar)
tile.SetRenderingRect(0.0, 0.0, (1024 - 263 - 256) / 256.0, 0.0)
ui.RelayoutWindow(bar, 1024, 768, 1424, 768)
check("tiled strip keeps its start", tile.GetLocalPosition(), (263, 0))
check("tiled strip reaches the new right edge", round(263 + 256 * (1 + tile.renderingRect[2])), 1424)

if failures:
    print("\n".join(failures))
    sys.exit(1)
print("window resize relayout: all checks passed")

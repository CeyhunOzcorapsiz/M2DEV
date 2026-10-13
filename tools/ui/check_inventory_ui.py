"""Real layout preservation and tooltip text/edge regressions in both modes."""
import ast
import copy
from pathlib import Path
import sys
import struct
import types
from PIL import ImageFont
from check_modern_ui import Window, load, ASSETS, ROOT, windows

FONT = ImageFont.truetype("C:/Windows/Fonts/tahoma.ttf", 12)
asset_sizes = {"slot_base": (32, 32), "equipment_base": (155, 187)}
for prefix, size in (("inventory_tab", (78, 19)), ("equipment_tab", (32, 19)), ("close", (18, 18))):
    for state in ("default", "hover", "pressed"):
        asset_sizes[prefix + "_" + state] = size
for name, size in asset_sizes.items():
    data = (ASSETS / "ETC/ymir work/ui/modern" / (name + ".tga")).read_bytes()
    assert struct.unpack_from("<HH", data, 12) == size
    assert data[2] == 2 and data[16:18] == bytes((32, 0x28))
    assert len(data) == 18 + size[0] * size[1] * 4
class NativeStub(Window):
    def GetWidth(self): return self.size[0]
    def GetHeight(self): return self.size[1]
    def GetTextSize(self): return (int(FONT.getlength(getattr(self, "text", "")) + 0.5), 14)
    def GetParentProxy(self): return self.parent
    def AddFlag(self, flag):
        self.flags = getattr(self, "flags", []) + [flag]
    def UpdateRect(self): pass
    def IsRTL(self): return "rtl" in getattr(self, "flags", [])
    def MakeTitleBar(self, width, color): self.SetSize(width, 23)

class Constants(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__"): raise AttributeError(name)
        if self.__name__ == "item":
            return 113 if name == "EQUIPMENT_BELT" else 120
        return name

def flattened(node):
    yield node
    for child in node.get("children", ()):
        yield from flattened(child)

def geometry(node):
    result = copy.deepcopy(node)
    for child in flattened(result):
        for key in ("type", "image", "default_image", "over_image", "down_image"):
            child.pop(key, None)
    return result

paths = [ASSETS / "uiscript/uiscript" / name for name in
         ("inventorywindow.py", "equipmentdialog.py", "costumewindow.py", "beltinventorywindow.py")]
old = {}
for flag in (False, True):
    sys.modules["app"] = types.SimpleNamespace(ENABLE_MODERN_UI=flag, IsRTL=lambda: False)
    sys.modules["ui"] = types.SimpleNamespace(**{name: NativeStub for name in
        ("Window", "Button", "Bar", "TextLine", "ThinBoard", "Line")})
    sys.modules["uiScriptLocale"] = Constants("uiScriptLocale")
    sys.modules["item"] = Constants("item")
    sys.modules["player"] = types.SimpleNamespace(INVENTORY_PAGE_COUNT=2,EQUIPMENT_SLOT_START=90)
    modern = load("uimodern", ASSETS / "root/uimodern.py")
    for path in paths:
        namespace = {"SCREEN_WIDTH": 1280, "SCREEN_HEIGHT": 720}
        exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), namespace)
        layout = namespace["window"]
        if not flag:
            old[path] = geometry(layout)
        else:
            assert geometry(layout) == old[path], path
            for node in flattened(layout):
                for key in ("image", "default_image", "over_image", "down_image"):
                    image = node.get(key, "")
                    if image.startswith(modern.ASSET_ROOT):
                        assert (ASSETS / "ETC" / image.removeprefix("d:/")).is_file(), image

    tree = ast.parse((ASSETS / "root/uitooltip.py").read_text(encoding="utf-8"))
    nodes = [node for node in tree.body if
        isinstance(node, ast.FunctionDef) and node.name == "SplitDescriptionByPixelWidth" or
        isinstance(node, ast.ClassDef) and node.name == "ToolTip"]
    screen = types.SimpleNamespace(GetScreenWidth=lambda: 800, GetScreenHeight=lambda: 600,
                                   GetMousePosition=lambda: (790, 590))
    loader_tree = ast.parse((ASSETS / "root/ui.py").read_text(encoding="utf-8"))
    loader_node = next(n for n in loader_tree.body if isinstance(n, ast.ClassDef)
                       and n.name == "PythonScriptLoader")
    loader_ns = {"app": sys.modules["app"], "wndMgr": screen,
                 "Board": NativeStub, "BoardWithTitleBar": NativeStub,
                 "TitleBar": NativeStub}
    exec(compile(ast.Module(body=[loader_node], type_ignores=[]), "ui-production", "exec"), loader_ns)
    for rtl in (False, True):
        sys.modules["app"].IsRTL = lambda: rtl
        loader = loader_ns["PythonScriptLoader"]()
        registered = {}
        loader.InsertFunction = lambda name, child: registered.update({name: child})
        root = NativeStub()
        root.SetSize(800, 600)
        loader.LoadChildren(root, {"children": (
            {"name": "panel", "type": "modern_board", "x": 5, "y": 5,
             "width": 176, "height": 565, "children": (
                 {"name": "title", "type": "modern_titlebar", "x": 8, "y": 7,
                  "width": 161},)},
            {"name": "dialog", "type": "modern_board_with_titlebar", "x": 10,
             "y": 10, "width": 180, "height": 230, "title": "Ekipman"},)})
        assert registered["panel"].GetWidth() == 176
        assert isinstance(registered["dialog"], modern.ModernBoardWithTitleBar if flag else NativeStub)
        if flag:
            closed = []
            registered["title"].SetCloseEvent(lambda: closed.append(True))
            registered["title"].btnClose.event()
            assert closed == [True]
            assert registered["title"].btnClose.position == (3 if rtl else 140, 2)
    sys.modules["app"].IsRTL = lambda: False
    namespace = {"ui": sys.modules["ui"], "uimodern": modern, "wndMgr": screen,
                 "grp": types.SimpleNamespace(GenerateColor=lambda *args: 0xffffffff),
                 "localeInfo": types.SimpleNamespace(UI_DEF_FONT="Tahoma:12"),
                 "ToolTipBoard": modern.ModernPanel if flag else NativeStub}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "tooltip-production", "exec"), namespace)
    split = namespace["SplitDescriptionByPixelWidth"]
    word = "UzunTürkçeEşyaAçıklaması" * 8
    lines = split(word, 140, "Tahoma:12", flag)
    assert "".join(lines) == word
    if flag:
        assert all(FONT.getlength(line) <= 141 for line in lines)
        panel = modern.ModernBoardWithTitleBar()
        panel.SetSize(180, 230)
        assert panel.titleBar.btnClose.position[0] + 18 <= panel.titleBar.GetWidth()
        assert all("not_pick" in edge.flags for edge in panel._edges)
    tooltip = namespace["ToolTip"]()
    # The public single-line API must retain tags and the object updated by timers.
    for text in (word, "|cff00ff00|Hitem:1|h" + word + "|h|r", "  " + word + "  "):
        tooltip.ClearToolTip()
        before = len(windows)
        line = tooltip.AppendTextLine(text)
        assert len(tooltip.childrenList) == 1 and line is tooltip.childrenList[0]
        assert line.text == text
        if not flag:
            assert tooltip._descriptionMeasure is None
        # Modern ResizeToolTip may create decorations, but must never add a measurer.
        assert sum(type(w) is NativeStub for w in windows[before:]) == 1
        line.SetText("Güncel kalan süre")
        assert tooltip.childrenList[0].text == "Güncel kalan süre"
    tooltip.ClearToolTip()
    tooltip.toolTipWidth = 190
    tooltip.AppendDescription(word)
    cached_measure = tooltip._descriptionMeasure
    tooltip.ClearToolTip()
    tooltip.AppendDescription(word)
    assert tooltip._descriptionMeasure is cached_measure
    tooltip.SetDefaultFontName("Tahoma:14")
    tooltip.AppendDescription("Kısa açıklama")
    tooltip.SetDefaultFontName("Tahoma:12")
    tooltip.OnUpdate()
    if flag:
        assert len(tooltip.childrenList) > 1
        x, y = tooltip.position
        assert x >= 0 and y >= 0
        assert x + tooltip.GetWidth() <= 800 and y + tooltip.GetHeight() <= 600
        for width, height in ((190, 180), (400, 580), (900, 800)):
            for x, y in ((-20,-40),(790,590),(0,0)):
                nx, ny = modern.ClampTooltipPosition(x, y, width, height, 800, 600)
                assert nx >= 0 and ny >= 0
                if width <= 800: assert nx + width <= 800
                if height <= 600: assert ny + height <= 600
print("Four shipped layouts preserve all slot IDs/geometry; tooltip long words, screen edges, native panels and both flag modes passed.")

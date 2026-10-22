"""Shared native visuals; clients without the feature retain legacy textures."""
import app
import ui
import localeInfo

ENABLED = bool(getattr(app, "ENABLE_MODERN_UI", False))
ASSET_ROOT = "d:/ymir work/ui/modern/"
COLORS = {"canvas": 0xFF0F1715, "panel": 0xFF1D2B27,
          "raised": 0xFF26372F, "input": 0xFF0A110F,
          "text": 0xFFEEF2EC, "disabled": 0xFF7D8A84}
GAUGE_COLORS = {"red": 0xFFD45F6B, "blue": 0xFF5B9BD5,
                "yellow": 0xFFC9A45C, "jade": 0xFF3FA38A}

class ModernButton(ui.Button):
    def __init__(self, role, size):
        ui.Button.__init__(self)
        self._role = role
        self._size = size
        self._enabled = True
        self._LoadVisuals(role)

    def _LoadVisuals(self, role):
        prefix = ASSET_ROOT + role + "_" + self._size + "_"
        self.SetUpVisual(prefix + "default.tga")
        self.SetOverVisual(prefix + "hover.tga")
        self.SetDownVisual(prefix + "pressed.tga")
        self.SetDisableVisual(prefix + "disabled.tga")

    def SetSelected(self, selected):
        # Native mouse-out resets a pressed button. Selection instead changes
        # all enabled textures so it remains visible after the pointer leaves.
        self._LoadVisuals("primary" if selected else self._role)
        if not self._enabled:
            ui.Button.Disable(self)

    def SetText(self, text, height=4):
        ui.Button.SetText(self, text, height)
        self.SetTextColor(COLORS["text"] if self._enabled else COLORS["disabled"])

    def Enable(self):
        ui.Button.Enable(self)
        self._enabled = True
        self.SetTextColor(COLORS["text"])

    def Disable(self):
        ui.Button.Disable(self)
        self._enabled = False
        self.SetTextColor(COLORS["disabled"])

def CreateButton(role="secondary", size="large"):
    if role not in ("primary", "secondary", "danger"):
        raise ValueError("Unknown modern button role: " + role)
    if size not in ("large", "middle", "compact", "tab"):
        raise ValueError("Unknown modern button size: " + size)
    if ENABLED:
        return ModernButton(role, size)
    button = ui.Button()
    legacySize = "large" if size in ("large", "tab") else "middle"
    prefix = "d:/ymir work/ui/public/" + legacySize + "_button_"
    button.SetUpVisual(prefix + "01.sub")
    button.SetOverVisual(prefix + "02.sub")
    button.SetDownVisual(prefix + "03.sub")
    return button

def PanelColor(name, legacyColor):
    return COLORS[name] if ENABLED else legacyColor

class ModernPanel(ui.Window):
    """Resizable native panel; background children never intercept slot input."""
    def __init__(self, layer="UI"):
        ui.Window.__init__(self, layer)
        self._surface = ui.Bar()
        self._surface.SetParent(self)
        self._surface.AddFlag("not_pick")
        self._surface.SetColor(COLORS["canvas"])
        self._surface.Show()
        self._edges = []
        for _ in range(4):
            edge = ui.Bar()
            edge.SetParent(self)
            edge.AddFlag("not_pick")
            edge.SetColor(0xFF4A635A)
            edge.Show()
            self._edges.append(edge)

    def SetSize(self, width, height):
        width, height = max(2, int(width)), max(2, int(height))
        ui.Window.SetSize(self, width, height)
        self._surface.SetSize(width, height)
        for edge, rect in zip(self._edges, ((0, 0, width, 1),
                (0, height - 1, width, 1), (0, 0, 1, height),
                (width - 1, 0, 1, height))):
            edge.SetPosition(rect[0], rect[1])
            edge.SetSize(rect[2], rect[3])

    def SetColor(self, color):
        self._surface.SetColor(color)

    def MakeBase(self):
        pass

    def MakeBoard(self, width, height):
        self.SetSize(width, height)

    def ShowInternal(self):
        self._surface.Show()
        for edge in self._edges:
            edge.Show()

    def HideInternal(self):
        self._surface.Hide()
        for edge in self._edges:
            edge.Hide()

class ModernTitleBar(ui.Window):
    def __init__(self):
        ui.Window.__init__(self)
        self._surface = ui.Bar()
        self._surface.SetParent(self)
        self._surface.AddFlag("not_pick")
        self._surface.SetColor(COLORS["raised"])
        self._surface.Show()
        self.btnClose = ui.Button()
        self.btnClose.SetParent(self)
        self.btnClose.SetUpVisual(ASSET_ROOT + "close_default.tga")
        self.btnClose.SetOverVisual(ASSET_ROOT + "close_hover.tga")
        self.btnClose.SetDownVisual(ASSET_ROOT + "close_pressed.tga")
        try:
            import localeInfo
            self.btnClose.SetToolTipText(localeInfo.UI_CLOSE, 0, -23)
        except:
            pass
        self.btnClose.Show()

    def MakeTitleBar(self, width, color):
        self.SetWidth(width)

    def SetWidth(self, width):
        width = max(64, int(width))
        self.SetSize(width, 23)
        self._surface.SetSize(width, 23)
        self.btnClose.SetPosition(3 if app.IsRTL() else width - 21, 2)

    def SetCloseEvent(self, event):
        self.btnClose.SetEvent(event)

class ModernBoardWithTitleBar(ModernPanel):
    def __init__(self):
        ModernPanel.__init__(self)
        self.titleBar = ModernTitleBar()
        self.titleBar.SetParent(self)
        self.titleBar.SetPosition(8, 7)
        self.titleBar.Show()
        self.titleName = ui.TextLine()
        self.titleName.SetParent(self.titleBar)
        self.titleName.SetPosition(0, 4)
        self.titleName.SetWindowHorizontalAlignCenter()
        self.titleName.SetHorizontalAlignCenter()
        self.titleName.SetFontName(getattr(localeInfo, "UI_TITLE_FONT", localeInfo.UI_DEF_FONT_LARGE))
        self.titleName.SetPackedFontColor(COLORS["text"])
        self.titleName.Show()
        self.SetCloseEvent(self.Hide)

    def SetSize(self, width, height):
        ModernPanel.SetSize(self, width, height)
        self.titleBar.SetWidth(width - 15)
        self.titleName.UpdateRect()

    def SetTitleName(self, name):
        self.titleName.SetText(name)

    def SetTitle(self, name):
        self.SetTitleName(name)

    def SetTitleColor(self, color):
        self.titleName.SetPackedFontColor(color)

    def SetCloseEvent(self, event):
        self.titleBar.SetCloseEvent(event)

def ModernizeInventoryLayout(window):
    """Change visuals only. Slot geometry, names and native widget types stay."""
    if not ENABLED:
        return
    types = {"board": "modern_board", "board_with_titlebar": "modern_board_with_titlebar",
             "titlebar": "modern_titlebar"}
    def visit(node):
        kind = node.get("type")
        if kind in types:
            node["type"] = types[kind]
        if node.get("name") in ("Equipment_Base", "EquipmentBaseImage"):
            node["image"] = ASSET_ROOT + "equipment_base.tga"
        if kind in ("slot", "grid_table"):
            node["image"] = ASSET_ROOT + "slot_base.tga"
        name = node.get("name", "")
        if name.startswith(("Inventory_Tab_", "Equipment_Tab_")) and kind == "radio_button":
            size = "inventory" if name.startswith("Inventory_") else "equipment"
            for prop, state in (("default_image", "default"), ("over_image", "hover"), ("down_image", "pressed")):
                node[prop] = ASSET_ROOT + size + "_tab_" + state + ".tga"
        for child in node.get("children", ()):
            visit(child)
    visit(window)

def ClampTooltipPosition(x, y, width, height, screenWidth, screenHeight):
    # Oversized content is anchored at zero rather than a negative coordinate.
    return (max(0, min(int(x), max(0, screenWidth - width))),
            max(0, min(int(y), max(0, screenHeight - height))))

def SystemBoardClass():
    return ModernBoardWithTitleBar if ENABLED else ui.BoardWithTitleBar

def SystemImage(path, role="secondary"):
    if not ENABLED or not path.lower().startswith("d:/ymir work/ui/public/"):
        return path
    from uimodernsystemdata import BUTTON_IMAGES
    record = BUTTON_IMAGES.get(path.rsplit("/", 1)[-1].lower())
    if record is None:
        return path  # Icon-only buttons keep their original glyphs.
    width, height, state = record
    return ASSET_ROOT + "system_%dx%d_%s_%s.tga" % (width, height, role, state)

def ModernizeSystemLayout(window):
    """Style existing widgets without changing IDs, positions, input types or data."""
    if not ENABLED:
        return
    types = {"board": "modern_board", "thinboard": "modern_board",
             "board_with_titlebar": "modern_board_with_titlebar", "titlebar": "modern_titlebar"}
    def visit(node):
        kind = node.get("type")
        if kind in types:
            node["type"] = types[kind]
        if kind in ("slot", "grid_table"):
            node["image"] = ASSET_ROOT + "slot_base.tga"
        if kind in ("button", "radio_button", "toggle_button"):
            name = node.get("name", "").lower().replace("_", "")
            role = "danger" if name in ("deletebutton", "resetbutton", "destroybutton") else "secondary"
            for prop in ("default_image", "over_image", "down_image"):
                if prop in node:
                    node[prop] = SystemImage(node[prop], role)
            image = node.get("default_image", "")
            if image.startswith(ASSET_ROOT + "system_"):
                node["disable_image"] = image.replace("_default.tga", "_disabled.tga")
                node.setdefault("text_color", COLORS["text"])
        if kind in ("text", "editline") and "color" not in node:
            node["color"] = COLORS["text"]
        for child in node.get("children", ()):
            if isinstance(child, dict):
                visit(child)
    visit(window)

def SetSystemDisabledVisual(button, pressedPath):
    image = SystemImage(pressedPath)
    if ENABLED and image.startswith(ASSET_ROOT + "system_"):
        button.SetDisableVisual(image.replace("_pressed.tga", "_disabled.tga"))

def SetBoundedLabel(label, text, width):
    """Preserve the source for tooltip/disclosure; fit only the rendered label."""
    label._fullText = text
    label.SetText(FitText(text, width) if ENABLED else text)

def WrapDialogMessage(text, width):
    """Measure with the native font, preserving explicit paragraphs and long words."""
    measure = ui.TextLine()
    measure.SetDefaultFontName()
    result = []
    for paragraph in text.replace("\\n", "\n").split("\n"):
        if not paragraph:
            result.append("")
        while paragraph:
            measure.SetText(paragraph)
            if measure.GetTextSize()[0] <= width:
                result.append(paragraph)
                break
            low, high = 1, len(paragraph)
            while low < high:
                middle = (low + high + 1) // 2
                measure.SetText(paragraph[:middle])
                if measure.GetTextSize()[0] <= width:
                    low = middle
                else:
                    high = middle - 1
            boundary = paragraph.rfind(" ", 0, low + 1)
            end = boundary if boundary > 0 else low
            result.append(paragraph[:end])
            paragraph = paragraph[end:]
            if boundary > 0:
                paragraph = paragraph[1:]
    return result or [""]

class DialogMessage:
    """Bounded popup/question text, with navigation separate from action buttons."""
    def __init__(self, owner, label, buttons):
        self.owner, self.label, self.buttons = owner, label, buttons
        self.buttonX = [button.GetLocalPosition()[0] for button in buttons]
        self.previous = CreateButton(size="compact")
        self.next = CreateButton(size="compact")
        self.counter = ui.TextLine()
        for widget in (self.previous, self.next, self.counter):
            widget.SetParent(owner.board)
        self.previous.SetText("Önceki")
        self.next.SetText("Sonraki")
        self.previous.SetEvent(self.Turn, -1)
        self.next.SetEvent(self.Turn, 1)
        self.counter.SetHorizontalAlignCenter()
        self.counter.SetPackedFontColor(COLORS["text"])

    def SetText(self, text, width):
        import wndMgr
        self.source = text
        self.width = max(240, min(int(width), wndMgr.GetScreenWidth() - 40))
        lines = WrapDialogMessage(text, self.width - 40)
        # Native TextLine extra lines are 20 px apart. Reserve footer/navigation
        # space and cap the page height so the controls stay on screen.
        capacity = max(1, min(12, (wndMgr.GetScreenHeight() - 197) // 20 + 1))
        self.pages = [lines[i:i + capacity] for i in range(0, len(lines), capacity)]
        self.page = 0
        self.Render()

    def Turn(self, direction):
        self.page = max(0, min(len(self.pages) - 1, self.page + direction))
        self.Render()

    def Render(self):
        lines = self.pages[self.page]
        self.label.SetText("\\n".join(lines))
        extra = (len(lines) - 1) * 20
        paged = len(self.pages) > 1
        navigation = 32 if paged else 0
        height = 105 + extra + navigation
        self.owner.SetSize(self.width, height)
        self.owner.board.SetSize(self.width, height)
        for x, button in zip(self.buttonX, self.buttons):
            button.SetPosition(x, 63 + extra + navigation)
        self.previous.SetPosition(16, 56 + extra)
        self.next.SetPosition(self.width - 88, 56 + extra)
        self.counter.SetPosition(self.width // 2, 60 + extra)
        self.counter.SetText("%d / %d" % (self.page + 1, len(self.pages)))
        for widget in (self.previous, self.next, self.counter):
            widget.Show() if paged else widget.Hide()
        self.previous.Enable() if self.page else self.previous.Disable()
        self.next.Enable() if self.page + 1 < len(self.pages) else self.next.Disable()
        self.owner.SetCenterPosition()
        self.owner.UpdateRect()

def SetDialogMessage(owner, label, buttons, text, width):
    if not hasattr(owner, "_modernMessage"):
        owner._modernMessage = DialogMessage(owner, label, buttons)
    owner._modernMessage.SetText(text, width)

class ModernGauge(ui.Window):
    """Native bars with bounded fill; keeps the standard Gauge interface."""
    def __init__(self):
        ui.Window.__init__(self)
        self._track = ui.Bar()
        self._fill = ui.Bar()
        for bar in (self._track, self._fill):
            bar.SetParent(self)
            bar.AddFlag("not_pick")
        self._track.SetColor(COLORS["raised"])
        self._track.Show()
        self.width = 0
        self.percentage = 0.0

    def MakeGauge(self, width, color):
        self.width = max(48, int(width))
        self.SetSize(self.width, 7)
        self._track.SetSize(self.width, 7)
        self._fill.SetColor(GAUGE_COLORS.get(color, GAUGE_COLORS["red"]))
        self.SetPercentage(self.percentage, 1)

    def SetPercentage(self, current, maximum):
        self.percentage = max(0.0, min(1.0, float(current) / float(maximum))) if maximum > 0 else 0.0
        width = int(self.width * self.percentage)
        self._fill.SetSize(width, 7)
        if width:
            self._fill.Show()
        else:
            self._fill.Hide()

class StatGauge(ui.Window):
    """Character-screen stat bar: recessed track in a brass rim, two-tone fill with a bright tip,
    tick marks every tenth and a slow light sweep. Same interface as Gauge (MakeGauge/SetPercentage)."""
    HEIGHT = 10
    RIM = 0xFF6B5A33
    TRACK = 0xFF0A110F
    TICK = 0x40000000
    SHEEN = 0x38FFFFFF

    def __init__(self):
        ui.Window.__init__(self)
        self.width = 0
        self.percentage = 0.0
        self.sweep = 0.0
        self._rim = self._Bar(self.RIM)
        self._track = self._Bar(self.TRACK)
        self._fill = self._Bar(0)
        self._light = self._Bar(0)      # upper half, lighter
        self._shade = self._Bar(0)      # bottom line, darker
        self._tip = self._Bar(0xFFFFF4D6)
        self._sheen = self._Bar(self.SHEEN)
        self._ticks = []

    def _Bar(self, color):
        bar = ui.Bar()
        bar.SetParent(self)
        bar.AddFlag("not_pick")
        bar.SetColor(color)
        bar.Show()
        return bar

    @staticmethod
    def _Mix(color, target, share):
        a = color >> 24 & 255
        rgb = [color >> shift & 255 for shift in (16, 8, 0)]
        tr = [target >> shift & 255 for shift in (16, 8, 0)]
        r, g, b = [int(c + (t - c) * share) for c, t in zip(rgb, tr)]
        return a << 24 | r << 16 | g << 8 | b

    def MakeGauge(self, width, color):
        self.width = max(48, int(width))
        base = GAUGE_COLORS.get(color, GAUGE_COLORS["red"])
        self.SetSize(self.width, self.HEIGHT)
        self._rim.SetSize(self.width, self.HEIGHT)
        self._track.SetPosition(1, 1)
        self._track.SetSize(self.width - 2, self.HEIGHT - 2)
        self._fill.SetColor(base)
        self._light.SetColor(self._Mix(base, 0xFFFFFFFF, 0.28))
        self._shade.SetColor(self._Mix(base, 0xFF000000, 0.35))
        for tick in self._ticks:
            tick.Hide()
        self._ticks = []
        for index in range(1, 10):
            tick = self._Bar(self.TICK)
            tick.SetPosition(1 + (self.width - 2) * index // 10, 1)
            tick.SetSize(1, self.HEIGHT - 2)
            self._ticks.append(tick)
        self.SetPercentage(self.percentage, 1)

    def SetPercentage(self, current, maximum):
        self.percentage = max(0.0, min(1.0, float(current) / float(maximum))) if maximum > 0 else 0.0
        inner = self.width - 2
        length = int(inner * self.percentage)
        for bar in (self._fill, self._light, self._shade, self._tip, self._sheen):
            if length > 1:
                bar.Show()
            else:
                bar.Hide()
        if length <= 1:
            return
        self._fill.SetPosition(1, 1)
        self._fill.SetSize(length, self.HEIGHT - 2)
        self._light.SetPosition(1, 1)
        self._light.SetSize(length, (self.HEIGHT - 2) // 2)
        self._shade.SetPosition(1, self.HEIGHT - 2)
        self._shade.SetSize(length, 1)
        self._tip.SetPosition(1 + length - 2, 1)
        self._tip.SetSize(2, self.HEIGHT - 2)
        self._PlaceSheen(length)

    def _PlaceSheen(self, length):
        # A 14 px light band crossing the fill once every few seconds.
        x = int(self.sweep * (length + 40)) - 20
        left, right = max(0, x), min(length - 2, x + 14)
        if right <= left:
            self._sheen.Hide()
            return
        self._sheen.Show()
        self._sheen.SetPosition(1 + left, 1)
        self._sheen.SetSize(right - left, self.HEIGHT - 2)

    def OnUpdate(self):
        import app
        self.sweep = (app.GetTime() / 3.2) % 1.0
        length = int((self.width - 2) * self.percentage)
        if length > 1:
            self._PlaceSheen(length)


def CreateGauge():
    return ModernGauge() if ENABLED else ui.Gauge()

def FitText(text, maxWidth, fontName=None):
    measure = ui.TextLine()
    if fontName:
        measure.SetFontName(fontName)
    else:
        measure.SetDefaultFontName()
    measure.SetText(text)
    if measure.GetTextSize()[0] <= maxWidth:
        return text
    suffix = "..."
    # Binary search avoids repeated measurement for very long target names.
    low, high = 0, len(text)
    while low < high:
        middle = (low + high + 1) // 2
        measure.SetText(text[:middle] + suffix)
        if measure.GetTextSize()[0] <= maxWidth:
            low = middle
        else:
            high = middle - 1
    measure.SetText(suffix)
    return text[:low] + suffix if measure.GetTextSize()[0] <= maxWidth else ""

def ModernizeHudLayout(window):
    if not ENABLED:
        return
    images = {"Base_Board_01": "hud_base.tga", "Gauge_Board": "hud_vitals_board.tga",
              "OpenWindowBGI": "minimap_frame.tga", "EnergyGauge_Board": "hud_energy_base.tga",
              "EnergyGauge_Empty": "hud_energy_empty.tga", "EnergyGauge_Hungry": "hud_energy_hungry.tga",
              "EnergyGauge_Full": "hud_energy_full.tga"}
    gauges = {"HPGauge": "hud_vitals_hp.tga", "SPGauge": "hud_vitals_sp.tga", "STGauge": "hud_vitals_st.tga",
              "RampageGauge": "hud_vitals_medal.tga", "RampageGauge2": "hud_vitals_medal_over.tga"}
    # Gauge rows of the vitals board (tools/ui/generate_hud_parts.py VITALS_ROWS).
    rows = {"HPGauge_Board": 12, "SPGauge_Board": 25, "STGauge_Board": 39}
    # Minimap buttons -> glyph of tools/ui/generate_hud_parts.py
    buttons = {"ScaleUpButton": "plus", "ScaleDownButton": "minus", "MiniMapHideButton": "close",
               "AtlasShowButton": "map", "MiniMapShowButton": "compass"}
    def visit(node):
        kind = node.get("type")
        name = node.get("name", "")
        if kind == "board_with_titlebar":
            node["type"] = "modern_board_with_titlebar"
        elif kind == "thinboard":
            node["type"] = "modern_board"
        elif kind == "gauge":
            node["type"] = "modern_gauge"
        elif kind == "window" and name in ("quickslot_board", "ExpanedTaskBar_Board"):
            node["type"] = "modern_board"
        if name in images and "image" in node:
            node["image"] = ASSET_ROOT + images[name]
        if name in buttons and "default_image" in node:
            for key, state in (("default_image", "default"), ("over_image", "over"), ("down_image", "down")):
                node[key] = ASSET_ROOT + "hud_btn_%s_%s.tga" % (buttons[name], state)
        if name in gauges and "images" in node:
            node["images"] = (ASSET_ROOT + gauges[name],)
        if name in rows:
            node["y"] = rows[name]
        if name in ("HPRecoveryGaugeBar", "SPRecoveryGaugeBar"):
            node["height"] = 11
            node["color"] = 0x40FFFFFF
        if kind == "grid_table":
            node["image"] = ASSET_ROOT + "slot_base.tga"
        if name == "NameSlot" and kind == "bar":
            node["color"] = COLORS["panel"]
        if kind == "text" and name in ("ServerInfo", "PositionInfo", "ObserverCount", "NamePrint"):
            node["color"] = COLORS["text"]
        for child in node.get("children", ()):
            visit(child)
    visit(window)

"""Shared native visuals; clients without the feature retain legacy textures."""
import app
import ui

ENABLED = bool(getattr(app, "ENABLE_MODERN_UI", False))
ASSET_ROOT = "d:/ymir work/ui/modern/"
COLORS = {"canvas": 0xFF10141C, "panel": 0xFF1A202B,
          "raised": 0xFF242D3B, "input": 0xFF111722,
          "text": 0xFFF2EDE3, "disabled": 0xFF89929F}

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

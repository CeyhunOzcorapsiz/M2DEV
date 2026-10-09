"""Generate new native HUD textures; preserve engine image dimensions."""
import json
import math
from pathlib import Path
import struct
from generate_modern_buttons import rgb, texture

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "m2dev-client/assets/ETC/ymir work/ui/modern"

def main():
    tokens = json.loads((ROOT / "docs/design/modern-ui-tokens.json").read_text())
    OUTPUT.mkdir(parents=True, exist_ok=True)
    border = rgb(tokens["buttons"]["secondary"]["default"]["border"])
    panel = rgb(tokens["surface"]["panel"])
    canvas = rgb(tokens["surface"]["canvas"])
    for name, width, height, fill in (
        ("hud_base", 256, 37, canvas), ("hud_gauge_board", 158, 47, panel),
        ("hud_hp", 95, 11, rgb(tokens["gauges"]["hp"])),
        ("hud_sp", 95, 11, rgb(tokens["gauges"]["sp"])),
        ("hud_st", 95, 6, rgb(tokens["gauges"]["st"]))):
        data = bytearray(texture(width, height, 0 if name == "hud_base" else 2, fill, border))
        if name == "hud_gauge_board":
            track = rgb(tokens["surface"]["input"])
            for x, y, w, h in ((59, 14, 95, 11), (59, 24, 95, 11), (59, 38, 95, 6)):
                for row in range(h):
                    for col in range(w):
                        offset = 18 + ((y + row) * width + x + col) * 4
                        color = border if col in (0, w - 1) or row in (0, h - 1) else track
                        data[offset:offset + 4] = bytes((color[2], color[1], color[0], 255))
        (OUTPUT / (name + ".tga")).write_bytes(data)
    width, height = 136, 137
    pixels = bytearray()
    gold = rgb(tokens["buttons"]["primary"]["default"]["border"])
    for y in range(height):
        for x in range(width):
            radius = math.hypot(x + 0.5 - 68, y + 0.5 - 69)
            alpha = round(255 * max(0, min(1, radius - 63.5, 68.5 - radius)))
            color = gold if radius >= 67 else panel
            pixels.extend((color[2], color[1], color[0], alpha))
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, width, height, 32, 0x28)
    (OUTPUT / "minimap_frame.tga").write_bytes(header + pixels)
    print("Generated six native HUD/minimap textures.")

if __name__ == "__main__":
    main()

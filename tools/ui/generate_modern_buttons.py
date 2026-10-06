"""Reproduce native TGA geometry from tokens without external dependencies."""
import json
import math
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]
TOKENS = ROOT / "docs/design/modern-ui-tokens.json"
OUTPUT = ROOT / "m2dev-client/assets/ETC/ymir work/ui/modern"

def rgb(value):
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))

def coverage(x, y, width, height, radius, inset=0):
    qx = abs(x + 0.5 - width / 2) - (width / 2 - inset - radius)
    qy = abs(y + 0.5 - height / 2) - (height / 2 - inset - radius)
    distance = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - radius
    return max(0.0, min(1.0, 0.5 - distance))

def texture(width, height, radius, fill, border):
    data = bytearray()
    for y in range(height):
        for x in range(width):
            outer = coverage(x, y, width, height, radius)
            inner = coverage(x, y, width, height, max(0, radius - 1), 1)
            mix = inner / outer if outer else 0
            color = [round(border[i] * (1 - mix) + fill[i] * mix) for i in range(3)]
            data.extend((color[2], color[1], color[0], round(outer * 255)))
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, width, height, 32, 0x28)
    return header + data

def main():
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for role, states in tokens["buttons"].items():
        for size, width in tokens["widths"].items():
            for state, colors in states.items():
                path = OUTPUT / (role + "_" + size + "_" + state + ".tga")
                path.write_bytes(texture(width, tokens["height"], tokens["radius"], rgb(colors["fill"]), rgb(colors["border"])))
    print("Generated 48 native button textures.")

if __name__ == "__main__":
    main()

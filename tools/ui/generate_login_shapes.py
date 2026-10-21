"""Soft shapes the login screen layers over its key art (gradients cannot be drawn by the UI itself).

    python tools/ui/generate_login_shapes.py

shade_left.tga   horizontal fade from the canvas colour (left) to clear; stretched to the screen.
shade_bottom.tga vertical fade from clear to the canvas colour at the bottom.
dust.tga         soft brass light mote for the drifting particles.
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
TOKENS = ROOT / "docs/design/modern-ui-tokens.json"
OUTPUT = ROOT / "m2dev-client/assets/ETC/ymir work/ui/modern"


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def main():
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    canvas = hex_rgb(tokens["surface"]["canvas"])
    brass = hex_rgb(tokens["accent"]["brass"])

    left = Image.new("RGBA", (512, 4))
    for x in range(512):
        # Opaque enough under the sign-in card, gone by 70% of the width.
        alpha = int(235 * (1 - smooth(x / (512 * 0.7))))
        for y in range(4):
            left.putpixel((x, y), canvas + (alpha,))
    left.save(OUTPUT / "shade_left.tga")

    bottom = Image.new("RGBA", (4, 256))
    for y in range(256):
        alpha = int(215 * smooth((y - 256 * 0.35) / (256 * 0.65)))
        for x in range(4):
            bottom.putpixel((x, y), canvas + (alpha,))
    bottom.save(OUTPUT / "shade_bottom.tga")

    dust = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5 / 7.5
            dust.putpixel((x, y), brass + (int(255 * (1 - smooth(d))),))
    dust.save(OUTPUT / "dust.tga")
    print("wrote shade_left.tga, shade_bottom.tga, dust.tga")


if __name__ == "__main__":
    main()

"""Turns the generated key art into client images: Yeşim tone, fixed width, JPEG.

    python tools/ui/prepare_key_art.py C:/m2wt/gemini_art

Source images stay outside the repository; their origin is recorded in docs/design/ASSET_SOURCES.md.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parents[2]
TOKENS = ROOT / "docs/design/modern-ui-tokens.json"
OUTPUT = ROOT / "m2dev-client/assets/ETC/ymir work/ui/modern/art"
# Output name -> source file name (without extension) and output width.
ART = {
    "login_key": ("login_pagoda", 1920),
    "select_key": ("select_terrace", 1920),
    "create_key": ("create_courtyard", 1920),
    "empire_key": ("empire_vista", 1920),
    "region_valley": ("region_valley", 1600),
    "region_desert": ("region_desert", 1600),
    "region_snow": ("region_snow", 1600),
    "region_volcano": ("region_volcano", 1600),
}
TINT = 0.12          # share of the canvas colour mixed in: lifts shadows toward jade
SATURATION = 0.9


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = Path(sys.argv[1])
    canvas = hex_rgb(json.loads(TOKENS.read_text(encoding="utf-8"))["surface"]["canvas"])
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, (stem, width) in ART.items():
        path = source / (stem + ".jpg")
        if not path.exists():
            print("missing", path)
            continue
        image = Image.open(path).convert("RGB")
        image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
        image = ImageEnhance.Color(image).enhance(SATURATION)
        image = Image.blend(image, Image.new("RGB", image.size, canvas), TINT)
        image.save(OUTPUT / (name + ".jpg"), quality=88, optimize=True)
        print("wrote", OUTPUT / (name + ".jpg"), image.size)


if __name__ == "__main__":
    main()

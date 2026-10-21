"""Turns the generated key art into client images: Yeşim tone, fixed width, JPEG.

    python tools/ui/prepare_key_art.py C:/m2wt/gemini_art

Source images stay outside the repository; their origin is recorded in docs/design/ASSET_SOURCES.md.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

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
# Medallions drawn on black (crests, stat icons): cut round, saved as TGA at these sizes.
MODERN = OUTPUT.parent
MEDALLIONS = {
# inner: share of the medallion kept (stat icons drop the brass rim so the symbol reads at 28 px).
    "kingdom_a": ("crest_dragon", None, (40, 128), 1.0),   # Shinsoo: red dragon
    "kingdom_b": ("crest_hawk", None, (40, 128), 1.0),     # Chunjo: golden hawk
    "kingdom_c": ("crest_tiger", None, (40, 128), 1.0),    # Jinno: blue tiger
    "stat_hth": ("stat_icons", (0, 0), (28,), 0.66),       # 2x2 sheet: heart, lotus, fist, feather
    "stat_int": ("stat_icons", (1, 0), (28,), 0.66),
    "stat_str": ("stat_icons", (0, 1), (28,), 0.66),
    "stat_dex": ("stat_icons", (1, 1), (28,), 0.66),
}
# Menu button icons: sheet -> 2x2 cells (left-right, top-bottom); each gets default/hover/pressed.
MENU_ICONS = {
    "icons_menu_a": ("hub", "emblem", "loot", "arts"),
    "icons_menu_b": ("starmap", "switchbot", "filter", "pass"),
    "icons_menu_c": ("market", "biologist", "dungeon", "quest"),
}
MENU_ICON_SIZE = 34
# Light drawn on black (the summoning circle): brightness becomes alpha.
GLOWS = {"select_circle": ("magic_circle", 512)}
TINT = 0.12          # share of the canvas colour mixed in: lifts shadows toward jade
SATURATION = 0.9


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def cut_medallion(image, size, inner=1.0):
    """Crops the lit round medallion out of a black field and fades its edge into transparency."""
    lit = image.convert("L").point(lambda v: 255 if v > 28 else 0)
    box = lit.getbbox() or (0, 0) + image.size
    side = max(box[2] - box[0], box[3] - box[1]) * inner
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    crop = image.crop((int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2))).convert("RGBA")
    mask = Image.new("L", crop.size, 0)
    ImageDraw.Draw(mask).ellipse((2, 2, crop.size[0] - 3, crop.size[1] - 3), fill=255)
    crop.putalpha(mask.filter(ImageFilter.GaussianBlur(crop.size[0] / 300)))
    return crop.resize((size, size), Image.LANCZOS)


def glow_to_alpha(image, size):
    """Light on black: alpha is the brightest channel, colour is the light divided by it."""
    image = image.convert("RGB").resize((size, size), Image.LANCZOS)
    alpha = ImageChops.lighter(ImageChops.lighter(*image.split()[:2]), image.split()[2])
    pixels = []
    for (r, g, b), a in zip(image.getdata(), alpha.getdata()):
        k = 255.0 / a if a else 0
        pixels.append((min(255, int(r * k)), min(255, int(g * k)), min(255, int(b * k)), a))
    out = Image.new("RGBA", image.size)
    out.putdata(pixels)
    return out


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
    for name, (stem, cell, sizes, inner) in MEDALLIONS.items():
        path = source / (stem + ".jpg")
        if not path.exists():
            print("missing", path)
            continue
        image = Image.open(path).convert("RGB")
        if cell:
            half = image.size[0] // 2
            image = image.crop((cell[0] * half, cell[1] * half, cell[0] * half + half, cell[1] * half + half))
        for index, size in enumerate(sizes):
            target = MODERN / ("%s%s.tga" % (name, "_large" if index else ""))
            cut_medallion(image, size, inner).save(target)
            print("wrote", target, size)
    for stem, names in MENU_ICONS.items():
        path = source / (stem + ".jpg")
        if not path.exists():
            print("missing", path)
            continue
        sheet = Image.open(path).convert("RGB")
        half = sheet.size[0] // 2
        for index, name in enumerate(names):
            cx, cy = index % 2, index // 2
            icon = cut_medallion(sheet.crop((cx * half, cy * half, cx * half + half, cy * half + half)), MENU_ICON_SIZE)
            rgb, alpha = icon.convert("RGB"), icon.getchannel("A")
            for state, light in (("default", 1.0), ("hover", 1.25), ("pressed", 0.8)):
                image = ImageEnhance.Brightness(rgb).enhance(light).convert("RGBA")
                image.putalpha(alpha)
                image.save(MODERN / ("menu_%s_%s.tga" % (name, state)))
        print("wrote menu icons", ", ".join(names))
    for name, (stem, size) in GLOWS.items():
        path = source / (stem + ".jpg")
        if path.exists():
            glow_to_alpha(Image.open(path), size).save(MODERN / (name + ".tga"))
            print("wrote", MODERN / (name + ".tga"), size)


if __name__ == "__main__":
    main()

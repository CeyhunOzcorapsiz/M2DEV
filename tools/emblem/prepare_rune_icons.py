"""Rune item icons (K29) from the generated 2x2 rune sheets.

    python tools/emblem/prepare_rune_icons.py C:/m2wt/gemini_art

Each sheet holds four rune stones on black (left-right, top-bottom). Every stone is cut round,
sharpened for 32 px and written as icon/item/<vnum>.tga; generate_rune_items.py then points the
rune at its own icon. Sources stay outside the repository (docs/design/ASSET_SOURCES.md).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ui"))
from prepare_key_art import cut_medallion  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "m2dev-client/assets/icon/icon/item"
VNUM_BASE = 300000
SHEETS = {
    "runes_a": ("flint", "chain_striker", "echo_stone", "harvest"),
    "runes_b": ("essence_burst", "mist_step", "shadow_dagger", "pull_stone"),
    "runes_c": ("pulse_shield", "broken_mirror", "flood", "seal_ring"),
}
SIZE = 32


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = Path(sys.argv[1])
    ids = {r["key"]: r["id"] for r in json.loads((ROOT / "docs/design/runes/catalog.json").read_text(encoding="utf-8"))["runes"]}
    assert sorted(k for keys in SHEETS.values() for k in keys) == sorted(ids), "every catalogue rune needs one sheet cell"
    for stem, keys in SHEETS.items():
        path = next((p for p in (source / (stem + ext) for ext in (".png", ".jpg")) if p.exists()), None)
        if not path:
            print("missing", stem)
            continue
        sheet = Image.open(path).convert("RGB")
        half_w, half_h = sheet.size[0] // 2, sheet.size[1] // 2
        for index, key in enumerate(keys):
            cx, cy = index % 2, index // 2
            cell = sheet.crop((cx * half_w, cy * half_h, cx * half_w + half_w, cy * half_h + half_h))
            # Cut large, then sharpen and lift contrast so the symbol survives the 32 px step.
            icon = cut_medallion(cell, SIZE * 4)
            alpha = icon.getchannel("A")
            rgb = ImageEnhance.Contrast(icon.convert("RGB")).enhance(1.15)
            rgb = rgb.resize((SIZE, SIZE), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 60, 2))
            out = rgb.convert("RGBA")
            out.putalpha(alpha.resize((SIZE, SIZE), Image.LANCZOS))
            target = OUTPUT / ("%d.tga" % (VNUM_BASE + ids[key]))
            out.save(target)
            print("wrote", target.name, key)


if __name__ == "__main__":
    main()

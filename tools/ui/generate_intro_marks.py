"""Our own marks for the character screens: class-name captions per language and the kingdom card highlight.

    python tools/ui/generate_intro_marks.py

Class names come from each locale's JOB_* strings and are drawn in Philosopher (OFL), the title face.
The kingdom crests themselves are key art (tools/ui/prepare_key_art.py).
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "m2dev-client/assets"
TOKENS = ROOT / "docs/design/modern-ui-tokens.json"
FONT = ROOT / "m2dev-client/fonts/philosopher bold.ttf"
JOBS = ("WARRIOR", "ASSASSIN", "SURA", "SHAMAN")
SCALE = 4


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def locale_strings(code):
    strings = {}
    for line in (ASSETS / "locale/locale" / code / "locale_game.txt").read_text(encoding="utf-8").splitlines():
        key, _, value = line.partition("\t")
        strings[key.strip()] = value.strip()
    return strings


def class_caption(text, brass, path):
    size = 30 * SCALE
    font = ImageFont.truetype(str(FONT), size)
    box = font.getbbox(text)
    w, h = box[2] - box[0] + 8 * SCALE, box[3] - box[1] + 10 * SCALE
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.text((4 * SCALE - box[0] + SCALE, 4 * SCALE - box[1] + SCALE), text, font=font, fill=(0, 0, 0, 140))   # soft shadow
    draw.text((4 * SCALE - box[0], 4 * SCALE - box[1]), text, font=font, fill=brass)
    image = image.resize((w // SCALE, h // SCALE), Image.LANCZOS)
    image.save(path)


def card_glow(brass, path, size=(250, 390)):
    """Highlight of a kingdom card: a brass inner frame that fades inward. Its size is the card's
    click area, so it matches CARD_W x CARD_H of selectempirewindow.py."""
    w, h = size
    image = Image.new("RGBA", size, (0, 0, 0, 0))
    for inset in range(10):
        alpha = int(200 * (1 - inset / 10.0) ** 2)
        ImageDraw.Draw(image).rectangle((inset, inset, w - 1 - inset, h - 1 - inset), outline=brass + (alpha,))
    image.save(path)


def main():
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    brass = hex_rgb(tokens["accent"]["brass"])
    for code in ("tr", "en"):
        strings = locale_strings(code)
        folder = ASSETS / "locale/locale" / code / "ui/select"
        for job in JOBS:
            class_caption(strings.get("JOB_" + job, job.title()), brass, folder / ("class_%s.tga" % job.lower()))
    modern = ASSETS / "ETC/ymir work/ui/modern"
    card_glow(brass, modern / "kingdom_card_glow.tga")
    Image.new("RGBA", (1, 1), (0, 0, 0, 0)).save(modern / "blank.tga")
    print("wrote class captions (tr, en) and the card highlight")


if __name__ == "__main__":
    main()

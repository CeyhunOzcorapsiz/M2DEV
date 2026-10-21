"""Draw the Rokin2 emblem (jade disc, brass ring and lozenge, Philosopher "R") as the client's logo TGA.

Colours come from docs/design/modern-ui-tokens.json and the letter from the font the client ships, so
the logo follows the identity when either changes.

    python tools/ui/generate_brand_logo.py
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
TOKENS = ROOT / "docs/design/modern-ui-tokens.json"
FONT = ROOT / "m2dev-client/fonts/philosopher bold.ttf"
OUTPUT = ROOT / "m2dev-client/assets/ETC/ymir work/ui/modern/rokin2_logo.tga"
SIZE = 64
SCALE = 8   # draw large, then downsample for smooth edges


def main():
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    disc = tokens["surface"]["panel"]
    brass = tokens["accent"]["brass"]
    text = tokens["text"]["normal"]
    big = SIZE * SCALE
    image = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    center = big / 2
    radius = big / 2 - SCALE
    ring = 3 * SCALE
    draw.ellipse((center - radius, center - radius, center + radius, center + radius), fill=disc, outline=brass, width=ring)
    lozenge = radius * 0.62
    points = [(center + math.cos(math.radians(a)) * lozenge, center + math.sin(math.radians(a)) * lozenge) for a in (0, 90, 180, 270)]
    draw.polygon(points, outline=brass, width=2 * SCALE)
    font = ImageFont.truetype(str(FONT), int(big * 0.5))
    box = draw.textbbox((0, 0), "R", font=font)
    draw.text((center - (box[0] + box[2]) / 2, center - (box[1] + box[3]) / 2), "R", font=font, fill=text)
    image = image.resize((SIZE, SIZE), Image.LANCZOS)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT)
    print("wrote", OUTPUT)


if __name__ == "__main__":
    main()

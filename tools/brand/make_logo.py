"""Rokin2 brand assets: window/taskbar icon (.ico) and the login-screen logo (.tga).

    python tools/brand/make_logo.py

Draws a gold seal ring with an "R2" monogram on a dark rounded tile, at every icon size
separately so small sizes stay crisp (16/24 px drop the ring detail and the "2").
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ICON = ROOT / "m2dev-client-src/src/UserInterface/metin2.ico"
LOGO = ROOT / "m2dev-client/assets/ETC/ymir work/ui/modern/rokin2_logo.tga"
PREVIEW = ROOT / "tools/brand/rokin2_logo_preview.png"
FONT = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "segoeuib.ttf")

BG_TOP, BG_BOTTOM = (34, 43, 59), (12, 16, 24)
GOLD, GOLD_DARK, GOLD_LIGHT = (210, 180, 110), (150, 118, 58), (240, 222, 170)


def gradient(size, top, bottom):
    img = Image.new("RGB", (size, size))
    draw = ImageDraw.Draw(img)
    for y in range(size):
        t = y / max(1, size - 1)
        draw.line([(0, y), (size, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return img


def render(size):
    # Draw at 4x and downsample for clean anti-aliasing.
    s = size * 4
    tile = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), fill=255)
    tile.paste(gradient(s, BG_TOP, BG_BOTTOM), (0, 0), mask)
    draw = ImageDraw.Draw(tile)
    small = size <= 24
    # Seal ring: outer gold ring plus eight small notches (omitted at tiny sizes).
    pad = int(s * (0.10 if small else 0.12))
    width = max(4, int(s * (0.07 if small else 0.045)))
    if small:
        # A ring around an R reads as the ® sign at 16/24 px; a gold edge line is used instead.
        draw.rounded_rectangle([width // 2, width // 2, s - 1 - width // 2, s - 1 - width // 2],
                               radius=int(s * 0.2), outline=GOLD_DARK, width=width // 2)
    else:
        draw.ellipse([pad, pad, s - pad, s - pad], outline=GOLD, width=width)
    if not small:
        inner = pad + int(s * 0.07)
        draw.ellipse([inner, inner, s - inner, s - inner], outline=GOLD_DARK, width=max(2, width // 3))
        c, r = s / 2, s / 2 - pad - width / 2
        for i in range(8):
            import math
            a = math.radians(i * 45 + 22.5)
            x, y = c + r * math.cos(a), c + r * math.sin(a)
            d = width * 0.9
            draw.polygon([(x, y - d), (x + d, y), (x, y + d), (x - d, y)], fill=GOLD_LIGHT)
    # Monogram.
    font = ImageFont.truetype(FONT, int(s * (0.62 if small else 0.46)))
    text = "R"
    box = draw.textbbox((0, 0), text, font=font)
    w, h = box[2] - box[0], box[3] - box[1]
    x = (s - w) / 2 - box[0] - (0 if small else s * 0.07)
    y = (s - h) / 2 - box[1]
    shadow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((x + s * 0.012, y + s * 0.02), text, font=font, fill=(0, 0, 0, 170))
    tile.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(s * 0.01)))
    draw.text((x, y), text, font=font, fill=GOLD_LIGHT)
    if not small:
        # "2" sits beside the R's leg, on the R's baseline, inside the inner ring.
        f2 = ImageFont.truetype(FONT, int(s * 0.20))
        b2 = draw.textbbox((0, 0), "2", font=f2)
        h2 = b2[3] - b2[1]
        draw.text((x + box[0] + w + s * 0.02 - b2[0], y + box[1] + h - h2 - b2[1]), "2", font=f2, fill=GOLD)
    return tile.resize((size, size), Image.LANCZOS)


def main():
    sizes = [16, 24, 32, 48, 64, 128, 256]
    images = [render(n) for n in sizes]
    images[-1].save(ICON, format="ICO", sizes=[(n, n) for n in sizes], append_images=images[:-1])
    LOGO.parent.mkdir(parents=True, exist_ok=True)
    render(64).save(LOGO)
    render(256).save(PREVIEW)
    print("wrote", ICON.relative_to(ROOT), LOGO.relative_to(ROOT), PREVIEW.relative_to(ROOT))


if __name__ == "__main__":
    main()

"""In-game HUD pieces drawn in the Yeşim style: the minimap ring and its small round buttons.

    python tools/ui/generate_hud_parts.py

Everything is drawn 8x larger and scaled down so the thin brass lines stay smooth.
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
TOKENS = ROOT / "docs/design/modern-ui-tokens.json"
OUTPUT = ROOT / "m2dev-client/assets/ETC/ymir work/ui/modern"
S = 8


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def shade(rgb, k):
    return tuple(max(0, min(255, int(c * k))) for c in rgb)


def minimap_ring(canvas, panel, brass, size=(136, 137)):
    """Ring around the 128 px minimap: dark jade band between two brass lines, compass ticks, north mark."""
    w, h = size[0] * S, size[1] * S
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    cx, cy = w / 2, h / 2
    outer = min(w, h) / 2 - 1 * S
    inner = outer - 6 * S
    draw.ellipse((cx - outer, cy - outer, cx + outer, cy + outer), fill=panel + (240,))
    draw.ellipse((cx - inner, cy - inner, cx + inner, cy + inner), fill=(0, 0, 0, 0))
    draw.ellipse((cx - outer, cy - outer, cx + outer, cy + outer), outline=brass + (255,), width=int(1.2 * S))
    draw.ellipse((cx - inner, cy - inner, cx + inner, cy + inner), outline=shade(brass, 0.85) + (255,), width=S)
    for step in range(24):
        a = math.radians(step * 15)
        long_tick = step % 6 == 0
        r1 = outer - (1.5 if long_tick else 2.5) * S
        r2 = inner + (1.5 if long_tick else 2.5) * S
        draw.line((cx + math.cos(a) * r1, cy + math.sin(a) * r1, cx + math.cos(a) * r2, cy + math.sin(a) * r2),
                  fill=(brass if long_tick else shade(brass, 0.7)) + (255,), width=int((0.9 if long_tick else 0.6) * S))
    # North: a brass lozenge riding on the ring.
    top = cy - outer + 3 * S
    d = 4.5 * S
    draw.polygon([(cx, top - d), (cx + d * 0.75, top), (cx, top + d), (cx - d * 0.75, top)], fill=brass + (255,),
                 outline=shade(brass, 0.6) + (255,))
    return image.resize(size, Image.LANCZOS)


def round_button(glyph, panel, brass, text, size=18):
    """Small round button in three states; glyph is drawn in the light text colour."""
    states = {}
    for state, fill_k, ring_k, glyph_k in (("default", 1.0, 0.9, 0.95), ("over", 1.35, 1.1, 1.05), ("down", 0.75, 0.75, 0.85)):
        big = size * S
        image = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        c, r = big / 2, big / 2 - 0.6 * S
        draw.ellipse((c - r, c - r, c + r, c + r), fill=shade(panel, fill_k) + (245,), outline=shade(brass, ring_k) + (255,), width=int(1.1 * S))
        ink = shade(text, glyph_k) + (255,)
        g = r * 0.48
        line = int(1.6 * S)
        if glyph in ("plus", "minus"):
            draw.line((c - g, c, c + g, c), fill=ink, width=line)
            if glyph == "plus":
                draw.line((c, c - g, c, c + g), fill=ink, width=line)
        elif glyph == "close":
            k = g * 0.8
            draw.line((c - k, c - k, c + k, c + k), fill=ink, width=line)
            draw.line((c - k, c + k, c + k, c - k), fill=ink, width=line)
        elif glyph == "map":
            # Folded map: three panels with a zig-zag top and bottom.
            xs = [c - g, c - g / 3, c + g / 3, c + g]
            top = [c - g * 0.8, c - g * 0.55, c - g * 0.8, c - g * 0.55]
            bottom = [y + g * 1.5 for y in top]
            draw.polygon(list(zip(xs, top)) + list(zip(reversed(xs), reversed(bottom))), outline=ink, width=int(1.2 * S))
            for i in (1, 2):
                draw.line((xs[i], top[i], xs[i], bottom[i]), fill=ink, width=int(1.0 * S))
        elif glyph == "compass":
            k = g * 1.05
            draw.polygon([(c, c - k), (c + k * 0.35, c), (c, c + k), (c - k * 0.35, c)], fill=ink)
            draw.polygon([(c - k, c), (c, c - k * 0.35), (c + k, c), (c, c + k * 0.35)], outline=ink, width=int(0.9 * S))
        states[state] = image.resize((size, size), Image.LANCZOS)
    return states


def main():
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    canvas = hex_rgb(tokens["surface"]["canvas"])
    panel = hex_rgb(tokens["surface"]["panel"])
    brass = hex_rgb(tokens["accent"]["brass"])
    text = hex_rgb(tokens["text"]["normal"])
    minimap_ring(canvas, panel, brass).save(OUTPUT / "minimap_frame.tga")
    for glyph, size in (("plus", 18), ("minus", 18), ("close", 18), ("map", 20), ("compass", 22)):
        for state, image in round_button(glyph, panel, brass, text, size).items():
            image.save(OUTPUT / ("hud_btn_%s_%s.tga" % (glyph, state)))
    print("wrote minimap_frame.tga and hud_btn_* (plus, minus, close, map, compass)")


if __name__ == "__main__":
    main()

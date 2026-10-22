"""In-game HUD pieces drawn in the Yeşim style: the minimap ring, round buttons and the taskbar set.

    python tools/ui/generate_hud_parts.py

Everything is drawn 8x larger and scaled down so the thin brass lines stay smooth. The taskbar
sprites (ui/game/taskbar/*.sub) are pointed at the new images, so every code path that swaps them
(mouse modes, pressed states) shows the new art without code changes.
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


TASKBAR = ROOT / "m2dev-client/assets/ETC/ymir work/ui/game/taskbar"
STATES = (("01", "default"), ("02", "over"), ("03", "down"))


def glyph_paths(draw, glyph, c, r, ink):
    """Taskbar glyphs drawn inside a round button of radius r around (c, c)."""
    w = int(1.7 * S)
    g = r * 0.55
    if glyph == "bust":
        draw.ellipse((c - g * 0.42, c - g * 0.95, c + g * 0.42, c - g * 0.11), fill=ink)
        draw.pieslice((c - g * 0.85, c, c + g * 0.85, c + g * 1.6), 180, 360, fill=ink)
    elif glyph == "bag":
        draw.rounded_rectangle((c - g * 0.85, c - g * 0.35, c + g * 0.85, c + g * 0.95), radius=g * 0.3, outline=ink, width=w)
        draw.arc((c - g * 0.45, c - g * 0.95, c + g * 0.45, c - g * 0.05), 180, 360, fill=ink, width=w)
        draw.line((c - g * 0.85, c + g * 0.2, c + g * 0.85, c + g * 0.2), fill=ink, width=w)
    elif glyph == "people":
        for dx in (-0.42, 0.42):
            hx = c + g * dx
            draw.ellipse((hx - g * 0.28, c - g * 0.75, hx + g * 0.28, c - g * 0.19), fill=ink)
            draw.pieslice((hx - g * 0.5, c - g * 0.05, hx + g * 0.5, c + g * 0.95), 180, 360, fill=ink)
    elif glyph == "gear":
        for step in range(8):
            a = math.radians(step * 45)
            draw.line((c + math.cos(a) * g * 0.55, c + math.sin(a) * g * 0.55, c + math.cos(a) * g, c + math.sin(a) * g), fill=ink, width=int(2.4 * S))
        draw.ellipse((c - g * 0.7, c - g * 0.7, c + g * 0.7, c + g * 0.7), fill=ink)
        draw.ellipse((c - g * 0.3, c - g * 0.3, c + g * 0.3, c + g * 0.3), fill=(0, 0, 0, 0))
    elif glyph in ("move", "move_and_attack"):
        draw.polygon([(c - g * 0.7, c - g * 0.7), (c + g * 0.55, c - g * 0.15), (c, c), (c - g * 0.15, c + g * 0.55)], fill=ink)
        draw.line((c, c, c + g * 0.7, c + g * 0.7), fill=ink, width=w)
        if glyph == "move_and_attack":
            draw.line((c + g * 0.2, c + g * 0.95, c + g * 0.95, c + g * 0.2), fill=ink, width=int(1.2 * S))
    elif glyph in ("attack", "auto_attack"):
        draw.line((c - g * 0.8, c + g * 0.8, c + g * 0.7, c - g * 0.7), fill=ink, width=int(2.0 * S))
        draw.polygon([(c + g * 0.95, c - g * 0.95), (c + g * 0.45, c - g * 0.75), (c + g * 0.75, c - g * 0.45)], fill=ink)
        draw.line((c - g * 0.55, c + g * 0.2, c - g * 0.2, c + g * 0.55), fill=ink, width=int(2.0 * S))
        if glyph == "auto_attack":
            draw.arc((c - g * 1.05, c - g * 1.05, c + g * 1.05, c + g * 1.05), 200, 340, fill=ink, width=int(1.1 * S))
    elif glyph == "camera":
        draw.ellipse((c - g, c - g * 0.55, c + g, c + g * 0.55), outline=ink, width=w)
        draw.ellipse((c - g * 0.32, c - g * 0.32, c + g * 0.32, c + g * 0.32), fill=ink)
    elif glyph == "skill":
        points = []
        for step in range(10):
            a = math.radians(step * 36 - 90)
            rr = g if step % 2 == 0 else g * 0.42
            points.append((c + math.cos(a) * rr, c + math.sin(a) * rr))
        draw.polygon(points, fill=ink)


def taskbar_button(glyph, panel, brass, text, size=32):
    images = {}
    for state, fill_k, ring_k, ink_k in (("default", 1.0, 0.9, 0.92), ("over", 1.35, 1.12, 1.05), ("down", 0.72, 0.75, 0.8)):
        big = size * S
        image = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        c, r = big / 2, big / 2 - 1.2 * S
        draw.ellipse((c - r, c - r, c + r, c + r), fill=shade(panel, fill_k) + (248,), outline=shade(brass, ring_k) + (255,), width=int(1.4 * S))
        draw.ellipse((c - r + 2.2 * S, c - r + 2.2 * S, c + r - 2.2 * S, c + r - 2.2 * S), outline=shade(brass, ring_k * 0.55) + (200,), width=int(0.6 * S))
        glyph_paths(draw, glyph, c, r, shade(brass if state != "down" else text, ink_k) + (255,))
        images[state] = image.resize((size, size), Image.LANCZOS)
    return images


def small_button(glyph, panel, brass, text, size=(20, 18), disabled=False):
    """Chat bar and messenger buttons: rounded rectangle with a small glyph."""
    images = {}
    looks = [("default", 1.0, 0.9), ("over", 1.35, 1.05), ("down", 0.75, 0.8)]
    if disabled:
        looks.append(("disabled", 0.8, 0.45))
    for state, fill_k, ink_k in looks:
        w, h = size[0] * S, size[1] * S
        image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((S * 0.5, S * 0.5, w - S * 0.5, h - S * 0.5), radius=3 * S, fill=shade(panel, fill_k) + (245,), outline=shade(brass, 0.8 * fill_k) + (255,), width=S)
        ink = shade(text, ink_k) + (255,)
        cx, cy, g = w / 2, h / 2, h * 0.28
        lw = int(1.4 * S)
        if glyph == "send":
            draw.polygon([(cx - g, cy - g), (cx + g * 1.1, cy), (cx - g, cy + g), (cx - g * 0.5, cy)], fill=ink)
        elif glyph == "whisper":
            draw.rounded_rectangle((cx - g * 1.2, cy - g * 0.9, cx + g * 1.2, cy + g * 0.6), radius=g * 0.5, outline=ink, width=lw)
            draw.polygon([(cx - g * 0.5, cy + g * 0.55), (cx - g * 0.9, cy + g * 1.1), (cx - g * 0.05, cy + g * 0.55)], fill=ink)
        elif glyph == "log":
            for k in (-0.6, 0.0, 0.6):
                draw.line((cx - g * 1.1, cy + g * k, cx + g * 1.1, cy + g * k), fill=ink, width=lw)
        elif glyph in ("add_friend", "remove_friend"):
            hx = cx - g * 0.45
            draw.ellipse((hx - g * 0.42, cy - g * 1.05, hx + g * 0.42, cy - g * 0.2), fill=ink)
            draw.pieslice((hx - g * 0.8, cy - g * 0.05, hx + g * 0.8, cy + g * 1.5), 180, 360, fill=ink)
            mx, my, m = cx + g * 0.85, cy - g * 0.2, g * 0.45
            if glyph == "add_friend":
                draw.line((mx - m, my, mx + m, my), fill=ink, width=lw)
                draw.line((mx, my - m, mx, my + m), fill=ink, width=lw)
            else:
                draw.line((mx - m, my - m, mx + m, my + m), fill=ink, width=lw)
                draw.line((mx - m, my + m, mx + m, my - m), fill=ink, width=lw)
        elif glyph == "guild":
            draw.line((cx - g * 0.8, cy - g * 1.1, cx - g * 0.8, cy + g * 1.1), fill=ink, width=lw)
            draw.polygon([(cx - g * 0.8, cy - g * 1.0), (cx + g * 1.0, cy - g * 1.0), (cx + g * 0.55, cy - g * 0.45),
                          (cx + g * 1.0, cy + g * 0.1), (cx - g * 0.8, cy + g * 0.1)], fill=ink)
        elif glyph == "ignore":
            draw.ellipse((cx - g, cy - g, cx + g, cy + g), outline=ink, width=lw)
            draw.line((cx - g * 0.7, cy + g * 0.7, cx + g * 0.7, cy - g * 0.7), fill=ink, width=lw)
        images[state] = image.resize(size, Image.LANCZOS)
    return images


def expand_tab(panel, brass, size=(14, 35)):
    """Narrow tab that opens the extra quick-slot bar."""
    images = {}
    for state, fill_k in (("default", 1.0), ("over", 1.35), ("down", 0.75)):
        w, h = size[0] * S, size[1] * S
        image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((S * 0.5, S * 0.5, w - S * 0.5, h - S * 0.5), radius=4 * S, fill=shade(panel, fill_k) + (245,), outline=shade(brass, 0.85) + (255,), width=S)
        cx, cy, g = w / 2, h / 2, w * 0.22
        draw.line((cx + g * 0.4, cy - g * 1.6, cx - g * 0.8, cy, cx + g * 0.4, cy + g * 1.6), fill=brass + (255,), width=int(1.6 * S), joint="curve")
        images[state] = image.resize(size, Image.LANCZOS)
    return images


def exp_board(canvas, brass, size=(105, 37), sockets=(5, 30, 55, 80), top=9, orb=19):
    """Experience board with four sockets at the positions taskbar.py gives the orbs."""
    w, h = size[0] * S, size[1] * S
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, S * 4, w - 1, h - S * 4), radius=6 * S, fill=canvas + (235,), outline=shade(brass, 0.55) + (255,), width=S)
    for x in sockets:
        x0, y0 = x * S, top * S
        draw.ellipse((x0 - S, y0 - S, x0 + (orb + 1) * S, y0 + (orb + 1) * S), fill=(5, 10, 9, 255), outline=shade(brass, 0.85) + (255,), width=int(1.2 * S))
    return image.resize(size, Image.LANCZOS)


def exp_orb(size=19):
    """Filled experience orb: jade glass with a bright highlight (the taskbar crops it from the top)."""
    big = size * S
    image = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    c = big / 2
    for k in range(12, 0, -1):
        r = c * k / 12
        t = k / 12.0
        color = (int(30 + 60 * (1 - t)), int(110 + 110 * (1 - t)), int(90 + 80 * (1 - t)), 255)
        draw.ellipse((c - r, c - r + (1 - t) * c * 0.25, c + r, c + r + (1 - t) * c * 0.25), fill=color)
    draw.ellipse((c - c * 0.45, c - c * 0.75, c + c * 0.15, c - c * 0.3), fill=(235, 255, 245, 170))
    return image.resize((size, size), Image.LANCZOS)


# Vitals block at the left of the taskbar (158x47; its top 10 px rise above the bar). The rows are
# where uimodern.ModernizeHudLayout puts the HP, SP and stamina gauges.
VITALS_SIZE = (158, 47)
VITALS_MEDAL = (28, 24, 22.5)                       # centre and radius of the item mall medallion socket
VITALS_ROWS = {"hp": (59, 12, 95, 11), "sp": (59, 25, 95, 11), "st": (59, 39, 95, 6)}
VITALS_FILLS = {"hp": ((236, 104, 96), (168, 40, 44), (96, 20, 26)),
                "sp": ((112, 176, 236), (44, 102, 184), (22, 52, 108)),
                "st": ((232, 204, 130), (201, 164, 92), (120, 92, 44))}


def vitals_board(canvas, panel, brass):
    w, h = VITALS_SIZE[0] * S, VITALS_SIZE[1] * S
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    top = 10 * S
    # Body: canvas fading to panel, a brass hairline on top and a notched right edge.
    for y in range(top, h):
        t = (y - top) / float(h - top)
        draw.line((0, y, w - 4 * S, y), fill=tuple(int(a + (b - a) * t) for a, b in zip(panel, canvas)) + (240,))
    draw.polygon([(w - 4 * S, top), (w, top + 4 * S), (w, h), (w - 4 * S, h)], fill=canvas + (240,))
    draw.line((0, top, w - 4 * S, top, w, top + 4 * S), fill=brass + (220,), width=S)
    # Medallion socket rising above the body.
    cx, cy, r = (v * S for v in VITALS_MEDAL)
    draw.ellipse((cx - r - 1.5 * S, cy - r - 1.5 * S, cx + r + 1.5 * S, cy + r + 1.5 * S), fill=canvas + (250,))
    draw.ellipse((cx - r - 1.5 * S, cy - r - 1.5 * S, cx + r + 1.5 * S, cy + r + 1.5 * S), outline=brass + (255,), width=int(1.2 * S))
    draw.ellipse((cx - r + 0.5 * S, cy - r + 0.5 * S, cx + r - 0.5 * S, cy + r - 0.5 * S), outline=shade(brass, 0.5) + (255,), width=S)
    for step in range(8):
        a = math.radians(step * 45 + 22.5)
        p = (cx + math.cos(a) * (r + 1.6 * S), cy + math.sin(a) * (r + 1.6 * S))
        draw.ellipse((p[0] - 0.9 * S, p[1] - 0.9 * S, p[0] + 0.9 * S, p[1] + 0.9 * S), fill=brass + (255,))
    # Gauge wells: inset tracks with a dark top edge and a faint brass lower lip.
    for x, y, gw, gh in VITALS_ROWS.values():
        x0, y0, x1, y1 = (x - 1) * S, (y - 1) * S, (x + gw + 1) * S, (y + gh + 1) * S
        draw.rounded_rectangle((x0, y0, x1, y1), radius=2.5 * S, fill=(6, 10, 9, 255), outline=shade(brass, 0.42) + (255,), width=S)
        draw.line((x0 + 2 * S, y0 + S, x1 - 2 * S, y0 + S), fill=(0, 0, 0, 200), width=S)
    # Quarter ticks under the HP and SP wells.
    for key in ("hp", "sp"):
        x, y, gw, gh = VITALS_ROWS[key]
        for q in (1, 2, 3):
            tx = (x + gw * q / 4.0) * S
            draw.line((tx, (y + gh - 2) * S, tx, (y + gh) * S), fill=shade(brass, 0.55) + (200,), width=S)
    return image.resize(VITALS_SIZE, Image.LANCZOS)


def vitals_fill(key):
    """Gauge fill: light top band, mid body, dark bottom, a soft sheen and a bright leading edge."""
    _, _, gw, gh = VITALS_ROWS[key]
    light, mid, dark = VITALS_FILLS[key]
    w, h = gw * S, gh * S
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for y in range(h):
        t = y / float(h - 1)
        if t < 0.45:
            k = t / 0.45
            color = tuple(int(a + (b - a) * k) for a, b in zip(light, mid))
        else:
            k = (t - 0.45) / 0.55
            color = tuple(int(a + (b - a) * k) for a, b in zip(mid, dark))
        draw.line((0, y, w, y), fill=color + (255,))
    # Translucent strokes go on their own layer: ImageDraw replaces pixels instead of blending.
    sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glaze = ImageDraw.Draw(sheen)
    glaze.line((0, S * 0.6, w, S * 0.6), fill=(255, 255, 255, 80), width=S)
    # Diagonal sheen stripes, faint, so a full bar still reads as a texture.
    for x in range(-h, w, 9 * S):
        glaze.line((x, h, x + h, 0), fill=(255, 255, 255, 22), width=3 * S)
    image = Image.alpha_composite(image, sheen)
    ImageDraw.Draw(image).line((w - S, 0, w - S, h), fill=light + (255,), width=S)
    return image.resize((gw, gh), Image.LANCZOS)


def vitals_medal(brass, over=False):
    """Item mall medallion: jade disc with a brass lotus-cut gem; brighter with a halo when hovered."""
    size = 40
    big = size * S
    image = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    c = big / 2.0
    k = 1.25 if over else 1.0
    r = 18.5 * S
    for step in range(16, 0, -1):
        t = step / 16.0
        rr = r * t
        color = shade((22 + int(40 * (1 - t)), 70 + int(80 * (1 - t)), 60 + int(60 * (1 - t))), k)
        draw.ellipse((c - rr, c - rr - (1 - t) * 2 * S, c + rr, c + rr - (1 - t) * 2 * S), fill=color + (255,))
    draw.ellipse((c - r, c - r, c + r, c + r), outline=shade(brass, k) + (255,), width=int(1.4 * S))
    # Eight lotus petals around a cut gem.
    for step in range(8):
        a = math.radians(step * 45)
        tip = (c + math.cos(a) * 13 * S, c + math.sin(a) * 13 * S)
        left = (c + math.cos(a - 0.38) * 6 * S, c + math.sin(a - 0.38) * 6 * S)
        right = (c + math.cos(a + 0.38) * 6 * S, c + math.sin(a + 0.38) * 6 * S)
        draw.polygon([left, tip, right, (c, c)], fill=shade(brass, 0.8 * k) + (255,), outline=shade(brass, 0.45) + (255,))
    g = 6.5 * S
    draw.polygon([(c, c - g), (c + g, c), (c, c + g), (c - g, c)], fill=shade((96, 214, 176), k) + (255,), outline=shade(brass, 1.1 * k) + (255,))
    facet = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(facet).polygon([(c, c - g), (c + g * 0.5, c - g * 0.5), (c, c), (c - g * 0.5, c - g * 0.5)], fill=(225, 255, 240, 110))
    image = Image.alpha_composite(image, facet)
    if over:
        glow = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((c - r - 1.5 * S, c - r - 1.5 * S, c + r + 1.5 * S, c + r + 1.5 * S), outline=brass + (140,), width=2 * S)
        image = Image.alpha_composite(glow, image)
    return image.resize((size, size), Image.LANCZOS)


# Energy crystal crown (EnergyBar.py): a band arching over the medallion. The base is 68x40 and its
# window images 46x17 sit at (5, 8); the medallion centre is at (28, 42) in the base's frame.
ENERGY_CENTRE = (28, 42)
ENERGY_BAND = (26.5, 34.0)
ENERGY_WINDOW = (5, 8, 46, 17)


def energy_band_mask(size, offset, inner, outer):
    w, h = size[0] * S, size[1] * S
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    cx, cy = (ENERGY_CENTRE[0] - offset[0]) * S, (ENERGY_CENTRE[1] - offset[1]) * S
    draw.ellipse((cx - outer * S, cy - outer * S, cx + outer * S, cy + outer * S), fill=255)
    draw.ellipse((cx - inner * S, cy - inner * S, cx + inner * S, cy + inner * S), fill=0)
    return mask


def energy_base(canvas, brass):
    size = (68, 40)
    w, h = size[0] * S, size[1] * S
    inner, outer = ENERGY_BAND
    x0, y0, ww, wh = ENERGY_WINDOW
    # Only the part of the ring above the window bottom is drawn; below it the medallion takes over.
    clip = Image.new("L", (w, h), 0)
    ImageDraw.Draw(clip).rectangle((x0 * S - 2 * S, 0, (x0 + ww) * S + 2 * S, (y0 + wh) * S), fill=255)
    rim = energy_band_mask(size, (0, 0), inner - 1.3, outer + 1.3)
    well = energy_band_mask(size, (0, 0), inner, outer)
    image = Image.new("RGBA", (w, h), brass + (0,))
    image.paste(Image.new("RGBA", (w, h), brass + (255,)), (0, 0), Image.composite(rim, Image.new("L", (w, h), 0), clip))
    image.paste(Image.new("RGBA", (w, h), (6, 10, 9, 255)), (0, 0), Image.composite(well, Image.new("L", (w, h), 0), clip))
    # A brass stud at the crown and one at each end.
    draw = ImageDraw.Draw(image)
    cx, cy = ENERGY_CENTRE[0] * S, ENERGY_CENTRE[1] * S
    top = cy - (outer + 1.6) * S
    d = 2.6 * S
    draw.polygon([(cx, top - d), (cx + d * 0.8, top), (cx, top + d), (cx - d * 0.8, top)], fill=brass + (255,), outline=shade(brass, 0.55) + (255,))
    return image.resize(size, Image.LANCZOS)


def energy_fill(state):
    x0, y0, ww, wh = ENERGY_WINDOW
    inner, outer = ENERGY_BAND
    w, h = ww * S, wh * S
    colors = {"empty": ((20, 30, 27), (12, 18, 16)), "hungry": ((236, 190, 104), (150, 96, 36)),
              "full": ((140, 236, 200), (36, 140, 112))}[state]
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for y in range(h):
        t = y / float(h - 1)
        draw.line((0, y, w, y), fill=tuple(int(a + (b - a) * t) for a, b in zip(*colors)) + (255,))
    if state != "empty":
        sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        glaze = ImageDraw.Draw(sheen)
        cx, cy = (ENERGY_CENTRE[0] - x0) * S, (ENERGY_CENTRE[1] - y0) * S
        r = (outer - 1.2) * S
        glaze.arc((cx - r, cy - r, cx + r, cy + r), 200, 340, fill=(255, 255, 255, 110), width=S)
        image = Image.alpha_composite(image, sheen)
    mask = energy_band_mask((ww, wh), (x0, y0), inner, outer)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(image, (0, 0), mask)
    return out.resize((ww, wh), Image.LANCZOS)


def vitals_set(canvas, panel, brass):
    energy_base(canvas, brass).save(OUTPUT / "hud_energy_base.tga")
    for state in ("empty", "hungry", "full"):
        energy_fill(state).save(OUTPUT / ("hud_energy_%s.tga" % state))
    vitals_board(canvas, panel, brass).save(OUTPUT / "hud_vitals_board.tga")
    for key in VITALS_ROWS:
        vitals_fill(key).save(OUTPUT / ("hud_vitals_%s.tga" % key))
    vitals_medal(brass).save(OUTPUT / "hud_vitals_medal.tga")
    vitals_medal(brass, over=True).save(OUTPUT / "hud_vitals_medal_over.tga")


def point_sub(sub_name, image_name, size, folder="taskbar"):
    """Points a legacy sprite definition at our image (the whole image, no atlas offsets).
    Version 1.0 sprites resolve their image from d:/ymir work/ui/."""
    (TASKBAR.parent / folder / sub_name).write_text('title subImage\nversion 1.0\nimage "game/%s/%s"\nleft 0\ntop 0\nright %d\nbottom %d\n' % (folder, image_name, size[0], size[1]), encoding="latin-1")


def list_mark(kind, brass, text, size):
    """Messenger list markers: online / offline dots, open / closed group chevrons."""
    w, h = size[0] * S, size[1] * S
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    cx, cy, g = w / 2.0, h / 2.0, min(w, h) * 0.24
    if kind == "online":
        draw.ellipse((cx - g * 1.25, cy - g * 1.25, cx + g * 1.25, cy + g * 1.25), fill=(30, 70, 60, 255))
        draw.ellipse((cx - g, cy - g, cx + g, cy + g), fill=(110, 220, 180, 255))
    elif kind == "offline":
        draw.ellipse((cx - g, cy - g, cx + g, cy + g), outline=shade(text, 0.5) + (255,), width=int(1.3 * S))
    elif kind == "open":
        draw.polygon([(cx - g * 1.2, cy - g * 0.6), (cx + g * 1.2, cy - g * 0.6), (cx, cy + g * 0.9)], fill=brass + (255,))
    else:
        draw.polygon([(cx - g * 0.6, cy - g * 1.2), (cx + g * 0.9, cy), (cx - g * 0.6, cy + g * 1.2)], fill=brass + (255,))
    return image.resize(size, Image.LANCZOS)


def messenger_set(panel, brass, text):
    for name, glyph in (("add_friend", "add_friend"), ("whisper", "whisper"), ("delete", "remove_friend"), ("guild", "guild")):
        images = small_button(glyph, panel, brass, text, size=(21, 18), disabled=True)
        for number, state in STATES + (("04", "disabled"),):
            image_name = "v3_messenger_%s_%s.tga" % (name, number)
            images[state].save(TASKBAR.parent / "windows" / image_name)
            point_sub("messenger_%s_%s.sub" % (name, number), image_name, (21, 18), folder="windows")
    for kind, size in (("online", (15, 16)), ("offline", (15, 16)), ("open", (15, 15)), ("close", (15, 15))):
        image_name = "v3_messenger_list_%s.tga" % kind
        list_mark(kind, brass, text, size).save(TASKBAR.parent / "windows" / image_name)
        point_sub("messenger_list_%s.sub" % kind, image_name, size, folder="windows")


def taskbar_base(canvas, brass, size=(256, 37)):
    """Tile behind the whole taskbar: canvas colour with a brass hairline on top."""
    image = Image.new("RGBA", size, canvas + (238,))
    draw = ImageDraw.Draw(image)
    draw.line((0, 0, size[0], 0), fill=brass + (190,))
    draw.line((0, 1, size[0], 1), fill=shade(brass, 0.45) + (120,))
    return image


def taskbar_set(canvas, panel, brass, text):
    taskbar_base(canvas, brass).save(OUTPUT / "hud_base.tga")
    buttons = {"character_button": "bust", "inventory_button": "bag", "community_button": "people", "system_button": "gear",
               "mouse_button_move": "move", "mouse_button_attack": "attack", "mouse_button_auto_attack": "auto_attack",
               "mouse_button_camera": "camera", "mouse_button_move_and_attack": "move_and_attack", "mouse_button_skill": "skill"}
    for sub, glyph in buttons.items():
        images = taskbar_button(glyph, panel, brass, text)
        for number, state in STATES:
            name = "v3_%s_%s.tga" % (sub, number)
            images[state].save(TASKBAR / name)
            point_sub("%s_%s.sub" % (sub, number), name, (32, 32))
    for sub, glyph in (("send_chat_button", "send"), ("send_whisper_button", "whisper"), ("open_chat_log_button", "log"), ("ignore_button", "ignore")):
        images = small_button(glyph, panel, brass, text)
        for number, state in STATES:
            name = "v3_%s_%s.tga" % (sub, number)
            images[state].save(TASKBAR / name)
            point_sub("%s_%s.sub" % (sub, number), name, (20, 18))
    images = expand_tab(panel, brass)
    for number, state in STATES:
        images[state].save(TASKBAR / ("v3_chat_button_%s.tga" % number))
        point_sub("chat_button_%s.sub" % number, "v3_chat_button_%s.tga" % number, (14, 35))
    exp_board(canvas, brass).save(TASKBAR / "v3_exp_gauge.tga")
    point_sub("exp_gauge.sub", "v3_exp_gauge.tga", (105, 37))
    exp_orb().save(TASKBAR / "v3_exp_gauge_point.tga")
    point_sub("exp_gauge_point.sub", "v3_exp_gauge_point.tga", (19, 19))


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
    taskbar_set(canvas, panel, brass, text)
    vitals_set(canvas, panel, brass)
    messenger_set(panel, brass, text)
    print("wrote minimap_frame.tga, hud_btn_*, hud_vitals_* and the taskbar set (ui/game/taskbar/v3_*)")


if __name__ == "__main__":
    main()

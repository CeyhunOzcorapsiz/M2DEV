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


def small_button(glyph, panel, brass, text, size=(20, 18)):
    """Chat bar buttons: rounded rectangle with a small glyph."""
    images = {}
    for state, fill_k, ink_k in (("default", 1.0, 0.9), ("over", 1.35, 1.05), ("down", 0.75, 0.8)):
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


def point_sub(sub_name, image_name, size):
    """Points a legacy sprite definition at our image (the whole image, no atlas offsets).
    Version 1.0 sprites resolve their image from d:/ymir work/ui/."""
    (TASKBAR / sub_name).write_text('title subImage\nversion 1.0\nimage "game/taskbar/%s"\nleft 0\ntop 0\nright %d\nbottom %d\n' % (image_name, size[0], size[1]), encoding="latin-1")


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
    print("wrote minimap_frame.tga, hud_btn_* and the taskbar set (ui/game/taskbar/v3_*)")


if __name__ == "__main__":
    main()

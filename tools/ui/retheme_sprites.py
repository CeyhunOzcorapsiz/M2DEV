"""Yeşim versions of legacy window sprites, so every window that uses them changes at once.

    python tools/ui/retheme_sprites.py

Each legacy sprite definition (.sub) is pointed at a new image of the same size: value boxes,
the face frame, +/- buttons, the horizontal header bar and the character window's baked-in
labels and tabs (drawn per language with our fonts, at the rows the window places its values).
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "m2dev-client/assets"
UI = ASSETS / "ETC/ymir work/ui"
TOKENS = ROOT / "docs/design/modern-ui-tokens.json"
FONTS = ROOT / "m2dev-client/fonts"
S = 4

# Character window texts per language, in the order the legacy images showed them.
LABELS = {
    "tr": {"level": "Seviye", "cur_exp": "EXP", "last_exp": "Gerekli EXP", "std": "Karakter Durumu", "ext": "Nitelikler",
           "uppt": "Puan", "std1": ("VIT", "INT", "STR", "DEX"), "std2": ("HP", "SP", "Saldırı|Hasarı", "Savunma"),
           "ext1": ("Hareket|Hızı", "Saldırı|Hızı", "Büyü|Hızı"), "ext2": ("Büyü|Hasarı", "Büyü|Savunması", "Savuşturma"),
           "tabs": ("Durum", "Yetenekler", "Duygular", "Görevler")},
    "en": {"level": "Level", "cur_exp": "EXP", "last_exp": "Required EXP", "std": "Character Status", "ext": "Attributes",
           "uppt": "Points", "std1": ("VIT", "INT", "STR", "DEX"), "std2": ("HP", "SP", "Attack|Damage", "Defence"),
           "ext1": ("Moving|Speed", "Attack|Speed", "Casting|Speed"), "ext2": ("Magic|Damage", "Magic|Defence", "Evading"),
           "tabs": ("Status", "Abilities", "Emotions", "Missions")},
}
STD_ROWS = (14, 35, 56, 75)     # centres of the four stat rows in label_std_item*.sub
EXT_ROWS = (9, 30, 53)          # centres of the three attribute rows in label_ext_item*.sub
TAB_EDGES = (0, 62, 127, 189, 253)


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def shade(rgb, k):
    return tuple(max(0, min(255, int(c * k))) for c in rgb)


class Palette:
    def __init__(self):
        tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
        self.canvas = hex_rgb(tokens["surface"]["canvas"])
        self.panel = hex_rgb(tokens["surface"]["panel"])
        self.raised = hex_rgb(tokens["surface"]["raised"])
        self.input = hex_rgb(tokens["surface"]["input"])
        self.edge = hex_rgb("#34483F")
        self.brass = hex_rgb(tokens["accent"]["brass"])
        self.text = hex_rgb(tokens["text"]["normal"])
        self.muted = hex_rgb("#A9BAB2")


def font(size, bold=True):
    return ImageFont.truetype(str(FONTS / ("nunito sans bold.ttf" if bold else "nunito sans semibold.ttf")), size * S)


def canvas_of(size):
    image = Image.new("RGBA", (size[0] * S, size[1] * S), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)


def finish(image, size):
    return image.resize(size, Image.LANCZOS)


def text_at(draw, text, x, y, f, fill, anchor="mm"):
    draw.text((x * S, y * S), text, font=f, fill=fill, anchor=anchor)


def lines_at(draw, text, x, cy, f, fill, anchor_x="l", gap=9):
    parts = text.split("|")
    top = cy - gap * (len(parts) - 1) / 2.0
    for index, part in enumerate(parts):
        text_at(draw, part, x, top + gap * index, f, fill, anchor_x + "m")


def value_box(p, size):
    image, draw = canvas_of(size)
    draw.rounded_rectangle((0, 0, size[0] * S - 1, size[1] * S - 1), radius=3 * S, fill=p.input + (255,), outline=p.edge + (255,), width=S)
    return finish(image, size)


def caption_box(p, size, caption):
    """Value box with a small brass caption on top (level / EXP boxes; the value is drawn by code)."""
    image, draw = canvas_of(size)
    draw.rounded_rectangle((0, 0, size[0] * S - 1, size[1] * S - 1), radius=4 * S, fill=p.input + (255,), outline=p.edge + (255,), width=S)
    f = font(9)
    while f.getlength(caption) > (size[0] - 6) * S and f.size > 6 * S:
        f = ImageFont.truetype(f.path, f.size - S)
    text_at(draw, caption, size[0] / 2.0, 8, f, p.brass + (255,))
    return finish(image, size)


def header(p, size, caption):
    image, draw = canvas_of(size)
    text_at(draw, caption, 2, size[1] / 2.0, font(11), p.brass + (255,), "lm")
    return finish(image, size)


def points_label(p, size, caption):
    image, draw = canvas_of(size)
    text_at(draw, caption, 2, size[1] / 2.0, font(10), p.muted + (255,), "lm")
    draw.rounded_rectangle((50 * S, 0, size[0] * S - 1, size[1] * S - 1), radius=3 * S, fill=p.input + (255,), outline=p.brass + (255,), width=S)
    return finish(image, size)


def row_labels(p, size, rows, centres, gap=9):
    image, draw = canvas_of(size)
    f = font(9)
    for caption, cy in zip(rows, centres):
        lines_at(draw, caption, 2, cy, f, p.muted + (255,), gap=gap)
    return finish(image, size)


def tab_strip(p, size, captions, active):
    image, draw = canvas_of(size)
    h = size[1] * S
    draw.rectangle((0, h - 2 * S, size[0] * S, h), fill=p.brass + (150,))
    for index, caption in enumerate(captions):
        x0, x1 = TAB_EDGES[index] * S + S, TAB_EDGES[index + 1] * S - S
        on = index == active
        draw.rounded_rectangle((x0, 5 * S, x1, h - 2 * S), radius=5 * S, fill=(p.raised if on else p.canvas) + (250,),
                               outline=(p.brass if on else p.edge) + (255,), width=S)
        text_at(draw, caption, (TAB_EDGES[index] + TAB_EDGES[index + 1]) / 2.0, 20, font(10), (p.brass if on else p.muted) + (255,))
    return finish(image, size)


def face_frame(p, size):
    image, draw = canvas_of(size)
    draw.rounded_rectangle((S, S, size[0] * S - S, size[1] * S - S), radius=6 * S, outline=p.brass + (255,), width=2 * S)
    draw.rounded_rectangle((4 * S, 4 * S, size[0] * S - 4 * S, size[1] * S - 4 * S), radius=4 * S, outline=p.edge + (255,), width=S)
    return finish(image, size)


def small_button(p, size, glyph, state):
    k = {"up": 1.0, "over": 1.4, "down": 0.7}[state]
    image, draw = canvas_of(size)
    draw.rounded_rectangle((0, 0, size[0] * S - 1, size[1] * S - 1), radius=3 * S, fill=shade(p.raised, k) + (255,), outline=shade(p.brass, 0.9 * k) + (255,), width=S)
    c, g = size[0] * S / 2.0, size[0] * S * 0.27
    draw.line((c - g, c, c + g, c), fill=p.text + (255,), width=int(1.6 * S))
    if glyph == "plus":
        draw.line((c, c - g, c, c + g), fill=p.text + (255,), width=int(1.6 * S))
    return finish(image, size)


def header_bar(p, part):
    """32x32 tiles of the horizontal header bar (17 px high): raised band with a brass underline."""
    image = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    left = 2 if part == "left" else 0
    right = 29 if part == "right" else 31
    draw.rectangle((left, 0, right, 16), fill=p.raised + (235,))
    draw.line((left, 16, right, 16), fill=p.brass + (210,))
    if part == "left":
        draw.line((left, 0, left, 16), fill=p.brass + (210,))
    return image


def slot_well(p, size=32):
    """Item/skill slot: dark jade well with an inner shadow, a thin edge and brass corner ticks."""
    w = size * S
    image = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, w - 1, w - 1), radius=3 * S, fill=p.edge + (255,))
    inner = (S, S, w - 1 - S, w - 1 - S)
    for y in range(inner[1], inner[3] + 1):
        t = (y - inner[1]) / float(inner[3] - inner[1])
        color = tuple(int(a + (b - a) * t) for a, b in zip((7, 12, 11), (20, 31, 28)))
        draw.line((inner[0], y, inner[2], y), fill=color + (255,))
    shadow = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle((S, S, w - 1 - S, 3 * S), fill=(0, 0, 0, 110))
    image = Image.alpha_composite(image, shadow)
    draw = ImageDraw.Draw(image)
    tick = 5 * S
    for cx, cy, dx, dy in ((0, 0, 1, 1), (w - 1, 0, -1, 1), (0, w - 1, 1, -1), (w - 1, w - 1, -1, -1)):
        draw.line((cx, cy + dy * S * 0.5, cx + dx * tick, cy + dy * S * 0.5), fill=shade(p.brass, 0.75) + (255,), width=S)
        draw.line((cx + dx * S * 0.5, cy, cx + dx * S * 0.5, cy + dy * tick), fill=shade(p.brass, 0.75) + (255,), width=S)
    return finish(image, (size, size))


SKILL_COLUMNS = (4, 41, 78, 116, 153, 190)   # slot x on skill_board.sub (characterwindow.py slot x + 3)
SKILL_ROWS = (4, 40, 76, 112)


def skill_board(p, well, size=(227, 152)):
    """Skill page backdrop: wells under the 24 skill slots, brass chevrons from grade to grade and a
    divider between the two skill groups."""
    w, h = size[0] * S, size[1] * S
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=5 * S, fill=p.canvas + (200,), outline=p.edge + (255,), width=S)
    middle = (SKILL_COLUMNS[2] + 32 + SKILL_COLUMNS[3]) / 2.0 * S
    draw.line((middle, 6 * S, middle, h - 6 * S), fill=shade(p.brass, 0.5) + (255,), width=S)
    for row in SKILL_ROWS:
        cy = (row + 16) * S
        for left, right in ((0, 1), (1, 2), (3, 4), (4, 5)):
            x0 = (SKILL_COLUMNS[left] + 32) * S
            x1 = SKILL_COLUMNS[right] * S
            cx = (x0 + x1) / 2.0
            d = 2.2 * S
            draw.polygon([(cx - d * 0.6, cy - d), (cx + d * 0.8, cy), (cx - d * 0.6, cy + d)], fill=shade(p.brass, 0.85) + (255,))
    image = image.resize(size, Image.LANCZOS)
    for row in SKILL_ROWS:
        for col in SKILL_COLUMNS:
            image.alpha_composite(well, (col, row))
    return image


def pill_tab(p, size, state):
    """Small group tab (skill groups): 01 resting, 02 hover, 03 selected."""
    image, draw = canvas_of(size)
    fill = {"01": p.canvas, "02": p.raised, "03": p.raised}[state]
    edge = {"01": p.edge, "02": shade(p.brass, 0.7), "03": p.brass}[state]
    draw.rounded_rectangle((0, 0, size[0] * S - 1, size[1] * S - 1), radius=size[1] * S / 2.0, fill=fill + (245,), outline=edge + (255,), width=S)
    return finish(image, size)


def page_tab(p, size, state):
    """Page tabs (storage pages, shop tabs): 01 resting, 02 hover, 03 selected with a brass underline."""
    image, draw = canvas_of(size)
    w, h = size[0] * S, size[1] * S
    fill = {"01": p.canvas, "02": p.raised, "03": p.raised}[state]
    edge = {"01": p.edge, "02": shade(p.brass, 0.6), "03": shade(p.brass, 0.8)}[state]
    draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=4 * S, fill=fill + (245,), outline=edge + (255,), width=S)
    if state == "03":
        draw.line((4 * S, h - 2.5 * S, w - 4 * S, h - 2.5 * S), fill=p.brass + (255,), width=int(1.5 * S))
    return finish(image, size)


def accept_lamp(p, on, size=(20, 20)):
    """Trade acceptance lamp: dark socket when waiting, jade with a tick once a side accepted."""
    image, draw = canvas_of(size)
    w = size[0] * S
    c, r = w / 2.0, w / 2.0 - S
    draw.ellipse((c - r, c - r, c + r, c + r), fill=(6, 10, 9, 255), outline=(p.brass if on else p.edge) + (255,), width=int(1.2 * S))
    if on:
        g = r - 2.5 * S
        draw.ellipse((c - g, c - g, c + g, c + g), fill=(63, 163, 138, 255))
        draw.line((c - g * 0.5, c, c - g * 0.1, c + g * 0.42, c + g * 0.55, c - g * 0.4), fill=p.text + (255,), width=int(1.8 * S), joint="curve")
    return finish(image, size)


def middle_bar(p, size=(4, 129)):
    image = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.line((1, 0, 1, size[1]), fill=shade(p.brass, 0.55) + (230,))
    draw.line((2, 0, 2, size[1]), fill=(0, 0, 0, 120))
    return image


def chat_bar(p, part):
    """Drag bar on top of the chat (64x32 tiles, 22 px used): raised band, brass hairline, and a
    grip at the right end that shows the bar can be dragged to resize the chat."""
    w, h = 64 * S, 22 * S
    image = Image.new("RGBA", (64 * S, 32 * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if part == "left":
        draw.rounded_rectangle((0, 0, w + 8 * S, h - 1), radius=5 * S, fill=p.raised + (235,))
        draw.line((5 * S, 0, w, 0), fill=p.brass + (220,), width=S)
        draw.arc((0, 0, 10 * S, 10 * S), 180, 270, fill=p.brass + (220,), width=S)
    elif part == "right":
        draw.rounded_rectangle((-8 * S, 0, w - 1, h - 1), radius=5 * S, fill=p.raised + (235,))
        draw.line((0, 0, w - 5 * S, 0), fill=p.brass + (220,), width=S)
        draw.arc((w - 10 * S, 0, w, 10 * S), 270, 360, fill=p.brass + (220,), width=S)
        for k in range(3):
            x = w - (10 + k * 4) * S
            draw.line((x, 7 * S, x, h - 7 * S), fill=shade(p.brass, 0.75) + (255,), width=S)
    else:
        draw.rectangle((0, 0, w, h - 1), fill=p.raised + (235,))
        draw.line((0, 0, w, 0), fill=p.brass + (220,), width=S)
    draw.line((0, h - S, w, h - S), fill=(0, 0, 0, 140), width=S)
    return image.resize((64, 32), Image.LANCZOS)


def chatlog_titlebar(p, part):
    """Chat log window header (32x64 tiles, 45 px used): title band over the dark body (the close
    button is a separate widget drawn over the right tile)."""
    w, h, band = 32 * S, 45 * S, 23 * S
    image = Image.new("RGBA", (32 * S, 64 * S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, w, h), fill=p.canvas + (235,))
    draw.rectangle((0, 0, w, band), fill=p.raised + (245,))
    draw.line((0, band, w, band), fill=p.brass + (220,), width=S)
    if part == "left":
        draw.line((0, 0, 0, h), fill=p.edge + (255,), width=S)
    if part == "right":
        draw.line((w - S, 0, w - S, h), fill=p.edge + (255,), width=S)
    draw.line((0, 0, w, 0), fill=p.edge + (255,), width=S)
    return image.resize((32, 64), Image.LANCZOS)


def scroll_arrow(p, size, up, state):
    """Scrollbar end button: dark square, thin edge, brass chevron (brighter on hover)."""
    image, draw = canvas_of(size)
    w, h = size[0] * S, size[1] * S
    k = {"01": 1.0, "02": 1.3, "03": 0.75}[state]
    draw.rounded_rectangle((0, 0, w - 1, h - 1), radius=3 * S, fill=shade(p.canvas, k) + (240,), outline=shade(p.edge, k) + (255,), width=S)
    cx, cy, g = w / 2.0, h / 2.0, min(w, h) * 0.2
    tip, base = (cy - g * 0.8, cy + g * 0.6) if up else (cy + g * 0.8, cy - g * 0.6)
    draw.line((cx - g * 1.3, base, cx, tip, cx + g * 1.3, base), fill=shade(p.brass, k) + (255,), width=int(1.5 * S), joint="curve")
    return finish(image, size)


def scroll_thumb(p, size, state):
    image, draw = canvas_of(size)
    w, h = size[0] * S, size[1] * S
    k = {"01": 1.0, "02": 1.25, "03": 0.85}[state]
    draw.rounded_rectangle((S, 0, w - 1 - S, h - 1), radius=min(w, h) / 2.5, fill=shade(p.raised, k) + (255,), outline=shade(p.brass, 0.8 * k) + (255,), width=S)
    return finish(image, size)


def scroll_thumb_piece(p, part):
    """Pieces of the stretched thumb of the large scrollbar (10 px wide inside a 16x4 tile)."""
    image = Image.new("RGBA", (16, 4), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    edge, fill = shade(p.brass, 0.8) + (255,), p.raised + (255,)
    if part == "top":
        draw.rectangle((1, 1, 8, 3), fill=fill)
        draw.line((2, 0, 7, 0), fill=edge)
        draw.point([(1, 1), (8, 1)], fill=edge)
        draw.line((0, 2, 0, 3), fill=edge)
        draw.line((9, 2, 9, 3), fill=edge)
    elif part == "bottom":
        draw.rectangle((1, 0, 8, 2), fill=fill)
        draw.line((2, 3, 7, 3), fill=edge)
        draw.point([(1, 2), (8, 2)], fill=edge)
        draw.line((0, 0, 0, 1), fill=edge)
        draw.line((9, 0, 9, 1), fill=edge)
    else:
        draw.rectangle((1, 0, 8, 3), fill=fill)
        draw.line((0, 0, 0, 3), fill=edge)
        draw.line((9, 0, 9, 3), fill=edge)
    return image


def close_button(p, state, size=(15, 15)):
    """Generic close button: dark square with a muted red edge and a light cross."""
    image, draw = canvas_of(size)
    w = size[0] * S
    k = {"01": 1.0, "02": 1.3, "03": 0.75}[state]
    red = (201, 112, 107)
    draw.rounded_rectangle((0, 0, w - 1, w - 1), radius=3 * S, fill=shade(p.canvas, k) + (250,), outline=shade(red, k) + (255,), width=S)
    c, g = w / 2.0, w * 0.2
    draw.line((c - g, c - g, c + g, c + g), fill=shade(p.text, k) + (255,), width=int(1.4 * S))
    draw.line((c - g, c + g, c + g, c - g), fill=shade(p.text, k) + (255,), width=int(1.4 * S))
    return finish(image, size)


def tinted(atlas, box, color):
    """A legacy glyph cut from its atlas and recoloured (alpha kept, brightness becomes the tint)."""
    piece = Image.open(atlas).convert("RGBA").crop(box)
    out = Image.new("RGBA", piece.size, (0, 0, 0, 0))
    for y in range(piece.size[1]):
        for x in range(piece.size[0]):
            r, g, b, a = piece.getpixel((x, y))
            k = max(r, g, b) / 255.0
            out.putpixel((x, y), (int(color[0] * k), int(color[1] * k), int(color[2] * k), a))
    return out


def sub_box(sub):
    import re
    text = sub.read_text(encoding="latin-1")
    v = dict((k, int(n)) for k, n in re.findall(r"(left|top|right|bottom)\s+(\d+)", text))
    return re.search(r'image\s+"([^"]+)"', text).group(1), (v["left"], v["top"], v["right"], v["bottom"])


def point(sub, image_name, size, version="1.0", image_path=None):
    sub.write_text('title subImage\nversion %s\nimage "%s"\nleft 0\ntop 0\nright %d\nbottom %d\n' % (version, image_path or image_name, size[0], size[1]), encoding="latin-1")


def find_ci(path):
    if path.exists():
        return path
    for child in path.parent.iterdir():
        if child.name.lower() == path.name.lower():
            return child
    raise SystemExit("missing " + str(path))


def main():
    p = Palette()
    # Shared pieces under d:/ymir work/ui (version 1.0: the image path is relative to ui/).
    for name, size in (("Parameter_Slot_00", (39, 18)), ("Parameter_Slot_01", (52, 18)), ("Parameter_Slot_02", (61, 18)),
                       ("Parameter_Slot_03", (90, 18)), ("Parameter_Slot_04", (115, 18)), ("Parameter_Slot_05", (130, 18)),
                       ("Parameter_Slot_06", (220, 18))):
        value_box(p, size).save(UI / "public" / ("v3_%s.tga" % name.lower()))
        point(find_ci(UI / "public" / (name + ".sub")), None, size, image_path="public/v3_%s.tga" % name.lower())
    face_frame(p, (53, 53)).save(UI / "game/windows/v3_box_face.tga")
    point(find_ci(UI / "game/windows/box_face.sub"), None, (53, 53), image_path="game/windows/v3_box_face.tga")
    for glyph in ("plus", "minus"):
        for state in ("up", "over", "down"):
            name = "btn_%s_%s" % (glyph, state)
            small_button(p, (13, 13), glyph, state).save(UI / "game/windows" / ("v3_%s.tga" % name))
            point(find_ci(UI / "game/windows" / (name + ".sub")), None, (13, 13), image_path="game/windows/v3_%s.tga" % name)
    for part in ("left", "center", "right"):
        header_bar(p, part).save(UI / "pattern" / ("horizontalbar_%s.tga" % part))
    for state in ("01", "02", "03"):
        close_button(p, state).save(UI / "public" / ("v3_close_button_%s.tga" % state))
        point(find_ci(UI / "public" / ("close_button_%s.sub" % state)), None, (15, 15), image_path="public/v3_close_button_%s.tga" % state)
    for part in ("top", "middle", "bottom"):
        scroll_thumb_piece(p, part).save(find_ci(UI / "pattern" / ("scrollbar_%s.tga" % part)))
    for kind, size in (("", (15, 16)), ("thin_", (17, 17)), ("small_thin_", (13, 13))):
        for direction in ("up", "down"):
            for state in ("01", "02", "03"):
                name = "scrollbar_%s%s_button_%s" % (kind, direction, state)
                scroll_arrow(p, size, direction == "up", state).save(UI / "public" / ("v3_%s.tga" % name))
                point(find_ci(UI / "public" / (name + ".sub")), None, size, image_path="public/v3_%s.tga" % name)
    for name, size in (("scrollbar_thin_middle_button_01", (17, 9)), ("scrollbar_thin_middle_button_02", (17, 9)),
                       ("scrollbar_thin_middle_button_03", (17, 9)), ("scrollbar_small_thin_middle_button_01", (13, 18)),
                       ("scrollbar_middle_button_01", (15, 32))):
        scroll_thumb(p, size, name[-2:]).save(UI / "public" / ("v3_%s.tga" % name))
        point(find_ci(UI / "public" / (name + ".sub")), None, size, image_path="public/v3_%s.tga" % name)
    for part in ("left", "middle", "right"):
        chat_bar(p, part).save(UI / "pattern" / ("chat_bar_%s.tga" % part))
        chatlog_titlebar(p, part).save(UI / "pattern" / ("chatlogwindow_titlebar_%s.tga" % part))
    # Slot well for every grid (inventory, quick slots, shops, storage) and the modern layouts.
    well = slot_well(p)
    well.save(UI / "public/v3_slot_base.tga")
    well.save(UI / "modern/slot_base.tga")
    point(find_ci(UI / "public/slot_base.sub"), None, (32, 32), image_path="public/v3_slot_base.tga")
    skill_board(p, well).save(UI / "game/windows/v3_skill_board.tga")
    point(find_ci(UI / "game/windows/skill_board.sub"), None, (227, 152), image_path="game/windows/v3_skill_board.tga")
    for kind, size in (("small", (32, 19)), ("middle", (52, 19)), ("large", (78, 19))):
        for state in ("01", "02", "03"):
            name = "tab_button_%s_%s" % (kind, state)
            page_tab(p, size, state).save(UI / "game/windows" / ("v3_%s.tga" % name))
            point(find_ci(UI / "game/windows" / (name + ".sub")), None, size, image_path="game/windows/v3_%s.tga" % name)
    for state, on in (("off", False), ("on", True)):
        accept_lamp(p, on).save(UI / "game/windows" / ("v3_accept_button_%s.tga" % state))
        point(find_ci(UI / "game/windows" / ("accept_button_%s.sub" % state)), None, (20, 20), image_path="game/windows/v3_accept_button_%s.tga" % state)
    middle_bar(p).save(UI / "game/windows/v3_middlebar.tga")
    point(find_ci(UI / "game/windows/middlebar.sub"), None, (4, 129), image_path="game/windows/v3_middlebar.tga")
    for state in ("01", "02", "03"):
        name = "skill_tab_button_%s" % state
        pill_tab(p, (43, 16), state).save(UI / "game/windows" / ("v3_%s.tga" % name))
        point(find_ci(UI / "game/windows" / (name + ".sub")), None, (43, 16), image_path="game/windows/v3_%s.tga" % name)
    # Quick slot key labels in brass. The legacy cut is read from the atlas until the .sub points at us.
    for key in ("1", "2", "3", "4", "f1", "f2", "f3", "f4"):
        sub = find_ci(UI / "game/taskbar" / (key + ".sub"))
        image_name, box = sub_box(sub)
        target = UI / "game/taskbar" / ("v3_key_%s.tga" % key)
        if not image_name.startswith("game/taskbar/v3_"):
            tinted(find_ci(UI / image_name), box, p.brass).save(target)
        size = Image.open(target).size
        point(sub, None, size, image_path="game/taskbar/v3_key_%s.tga" % key)

    # Character window labels and tabs per language (version 2.0: the image sits next to the .sub).
    for code, texts in LABELS.items():
        folder = ASSETS / "locale/locale" / code / "ui/windows"
        pieces = {
            "label_level": caption_box(p, (37, 42), texts["level"]),
            "label_cur_exp": caption_box(p, (90, 42), texts["cur_exp"]),
            "label_last_exp": caption_box(p, (90, 42), texts["last_exp"]),
            "label_std": header(p, (113, 15), texts["std"]),
            "label_ext": header(p, (113, 15), texts["ext"]),
            "label_uppt": points_label(p, (75, 14), texts["uppt"]),
            "label_std_item1": row_labels(p, (36, 91), texts["std1"], STD_ROWS),
            "label_std_item2": row_labels(p, (46, 91), texts["std2"], STD_ROWS),
            "label_ext_item1": row_labels(p, (53, 65), texts["ext1"], EXT_ROWS),
            "label_ext_item2": row_labels(p, (53, 65), texts["ext2"], EXT_ROWS),
        }
        for index in range(4):
            pieces["tab_%d" % (index + 1)] = tab_strip(p, (253, 37), texts["tabs"], index)
        for name, image in pieces.items():
            image.save(folder / ("v3_%s.tga" % name))
            point(find_ci(folder / (name + ".sub")), "v3_%s.tga" % name, image.size, version="2.0")
    print("rethemed value boxes, face frame, +/- buttons, header bar and character window labels (tr, en)")


if __name__ == "__main__":
    main()

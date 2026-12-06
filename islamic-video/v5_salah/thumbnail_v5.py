"""Обложки для ролика о намазе (яркий стиль), 1280x720.

A «Будильник»: крупный план сонного персонажа в обнимку с подушкой, звенящий будильник 5:12.
B «3 узла»: персонаж и три узла над головой — интрига «что за узлы?».
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

import cairo  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

import draw2 as d2  # noqa: E402
from draw import INK, glow, new_canvas, to_numpy  # noqa: E402

BIG = str(ROOT / "fonts" / "Caveat.ttf")
SMALL = str(ROOT / "fonts" / "Neucha.ttf")


def put_text(img, items, stroke=4):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    for (x, y), t, f, col in items:
        ds.text((x + 4, y + 6), t, font=f, fill=(0, 0, 0, 200))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    for (x, y), t, f, col in items:
        d.text((x, y), t, font=f, fill=col, stroke_width=stroke, stroke_fill=(25, 18, 40))
    return d


def variant_a():
    surf, c = new_canvas(1101)
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.42, 0.36, 0.92); g.add_color_stop_rgb(1, 0.72, 0.55, 0.98)
    c.set_source(g); c.paint()
    for k in range(30):
        c.arc(100 + (k * 137) % 1800, 60 + (k * 71) % 500, 3, 0, 6.3); c.set_source_rgba(1, 1, 0.85, 0.8); c.fill()
    # подушка и одеяло
    c.save(); c.translate(1300, 830); c.scale(1, 0.42); c.arc(0, 0, 560, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # большая голова сонного героя
    d2._head(c, 1280, 640, 270, "sleepy", 0, False, False, 0)
    # рука обнимает подушку
    d2._limb(c, [(980, 900), (1120, 820), (1240, 860)], 70, d2.SHIRT, 1.0)
    d2._hand(c, 1250, 860, 3.4)
    d2.blanket(c, 600, 1960, 900, 960, col=(1.0, 0.72, 0.25))
    # «Z-z-z»
    d2.label(c, "z", 1530, 330, 80, font="Caveat", color=(1, 1, 1))
    d2.label(c, "z", 1580, 250, 110, font="Caveat", color=(1, 1, 1))
    # звенящий будильник
    c.save(); c.translate(1720, 300); c.scale(1.9, 1.9)
    d2.alarm(c, 0, 0, ring=1.0, shake=0.2)
    c.restore()
    d2.label(c, "5:12", 1720, 480, 90, font="Caveat", color=(1, 0.95, 0.4))
    img = Image.fromarray(to_numpy(surf, vignette=0.08, grain=2.0)).resize((1280, 720), Image.LANCZOS).convert("RGBA")
    big = ImageFont.truetype(BIG, 128)
    d = put_text(img, [((36, 50), "ТЯЖЕЛО", big, (255, 255, 255)),
                       ((36, 190), "ВСТАТЬ", big, (255, 255, 255)),
                       ((36, 330), "НА НАМАЗ?", big, (255, 214, 70))])
    d.line([(44, 500), (300, 508), (560, 496)], fill=(255, 214, 70), width=9)
    img.convert("RGB").save(ROOT / "out" / "thumbnail_v5_A_budilnik.jpg", quality=92)


def variant_b():
    surf, c = new_canvas(1102)
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.98, 0.55, 0.25); g.add_color_stop_rgb(1, 0.99, 0.82, 0.4)
    c.set_source(g); c.paint()
    glow(c, 1350, 600, 620, (1, 1, 0.8), 0.45)
    # плечи и большая голова
    d2._limb(c, [(1080, 1180), (1150, 980), (1550, 980), (1620, 1180)], 120, d2.SHIRT, 1.0)
    c.move_to(1110, 1100); c.curve_to(1150, 900, 1550, 900, 1590, 1100); c.line_to(1590, 1200); c.line_to(1110, 1200)
    c.close_path(); c.set_source_rgb(*d2.SHIRT); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    d2._head(c, 1350, 690, 250, "worried", 0, False, False, 0)
    # три крупных узла над головой
    c.save(); c.translate(1350, 330); c.scale(2.2, 2.2); c.translate(-1350, -330)
    d2.rope_knots(c, [(1130, 380), (1240, 300), (1350, 280), (1460, 300), (1570, 380)], [0.15, 0.5, 0.85])
    c.restore()
    img = Image.fromarray(to_numpy(surf, vignette=0.08, grain=2.0)).resize((1280, 720), Image.LANCZOS).convert("RGBA")
    big = ImageFont.truetype(BIG, 160)
    mid = ImageFont.truetype(BIG, 78)
    d = put_text(img, [((36, 60), "3 УЗЛА,", big, (255, 255, 255)),
                       ((44, 260), "которые не дают", mid, (255, 236, 120)),
                       ((44, 345), "тебе молиться", mid, (255, 236, 120))], stroke=4)
    d.line([(48, 460), (300, 468), (520, 456)], fill=(200, 40, 40), width=9)
    img.convert("RGB").save(ROOT / "out" / "thumbnail_v5_B_3_uzla.jpg", quality=92)


if __name__ == "__main__":
    (ROOT / "out").mkdir(exist_ok=True)
    variant_a()
    variant_b()
    print("ok")

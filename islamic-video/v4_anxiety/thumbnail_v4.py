"""Превью для ролика о тревоге (1280x720).

A «Бессонница»: огромное лицо на подушке, глаза широко открыты, над головой вихрь тревог, часы 3:07.
B «Тревога → Покой»: слева гроза и тревоги, справа земной поклон в золотом свете.
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
for p in (ROOT, HERE, ROOT / "v2_night", ROOT / "v3_emptiness"):
    sys.path.insert(0, str(p))

import cairo  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from draw import (CREAM, GOLD, INK, RED, background, circle_pts, cloud, figure, fill_shape, glow, ground,  # noqa: E402
                  hatch, new_canvas, pencil, rug, stars, to_numpy)
from scenes_anxiety import icon, thought  # noqa: E402

BIG = str(ROOT / "fonts" / "Caveat.ttf")
SMALL = str(ROOT / "fonts" / "Neucha.ttf")


def put_text(img, items, stroke=3):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    for (x, y), t, f, col in items:
        ds.text((x + 5, y + 7), t, font=f, fill=(0, 0, 0, 255))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(img)
    for (x, y), t, f, col in items:
        d.text((x, y), t, font=f, fill=col, stroke_width=stroke, stroke_fill=(20, 15, 10))
    return d


def lightning(c, x, y, s=1.0):
    pts = [(x, y), (x - 30 * s, y + 90 * s), (x + 4 * s, y + 90 * s), (x - 26 * s, y + 190 * s), (x + 50 * s, y + 70 * s),
           (x + 14 * s, y + 70 * s), (x + 40 * s, y)]
    glow(c, x, y + 100 * s, 160 * s, (1, 0.95, 0.6), 0.5)
    fill_shape(c, pts, (1, 0.92, 0.45), outline=INK, lw=3, smooth=False)


def variant_a():
    random.seed(21)
    surf, c = new_canvas(701)
    background(c, top=(0.05, 0.08, 0.13), bottom=(0.02, 0.03, 0.05))
    stars(c, 60, (0, 0, 1920, 500))
    # подушка и одеяло
    hx, hy, r = 1420, 760, 280
    pil = circle_pts(1420, 900, 520, 22, 0.03, ry=170)
    fill_shape(c, pil, (0.88, 0.88, 0.84), outline=INK, lw=5)
    hatch(c, pil, spacing=12, alpha=0.12)
    # огромная голова
    head = circle_pts(hx, hy, r, 26, 0.012)
    glow(c, hx, hy - 120, 520, (0.55, 0.7, 1.0), 0.12)
    fill_shape(c, head, CREAM, outline=INK, lw=7)
    c.save(); c.arc(hx, hy, r - 4, 0, 2 * math.pi); c.clip()
    for i in range(14):
        ox = hx + 80 + i * 14
        c.set_source_rgba(0.45, 0.38, 0.28, 0.3); c.set_line_width(2.5)
        c.move_to(ox, hy + r); c.line_to(ox + 90, hy - r * 0.2); c.stroke()
    c.restore()
    # глаза широко открыты, тёмные круги
    for ex in (hx - 105, hx + 95):
        ey = hy - 40
        c.save(); c.translate(ex, ey + 48); c.scale(1, 0.42); c.arc(0, 0, 70, 0, math.pi); c.restore()
        c.set_source_rgba(0.35, 0.3, 0.45, 0.55); c.set_line_width(10); c.stroke()
        c.save(); c.translate(ex, ey); c.scale(1, 1.12); c.arc(0, 0, 56, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.arc(ex + 4, ey - 6, 17, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        c.arc(ex + 9, ey - 12, 5, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
        # красные прожилки
        for k in range(3):
            a = math.pi * (0.1 + 0.3 * k)
            c.move_to(ex + 54 * math.cos(a) * (1 if k % 2 else -1), ey + 40 * math.sin(a))
            c.line_to(ex + 34 * math.cos(a) * (1 if k % 2 else -1), ey + 24 * math.sin(a))
            c.set_source_rgba(*RED, 0.6); c.set_line_width(2); c.stroke()
    # брови домиком
    for sx, ex in ((-1, hx - 105), (1, hx + 95)):  # брови домиком: внутренний край выше
        pencil(c, [(ex - sx * 45, hy - 148), (ex + sx * 45, hy - 118)], lw=9, color=INK, passes=1)
    # рот — неровная линия
    pencil(c, [(hx - 50, hy + 120), (hx - 20, hy + 110), (hx + 10, hy + 122), (hx + 40, hy + 112)], lw=6, color=INK, passes=1)
    # капля пота
    c.move_to(hx + 230, hy - 120); c.curve_to(hx + 210, hy - 80, hx + 250, hy - 80, hx + 230, hy - 120)
    c.set_source_rgba(0.55, 0.8, 1, 0.95); c.fill()
    # одеяло
    bl = [(700, 1090), (760, 960), (1000, 930), (1300, 1000), (1650, 950), (1960, 1000), (1960, 1090)]
    fill_shape(c, bl, (0.28, 0.4, 0.55), outline=INK, lw=5)
    hatch(c, bl, spacing=11, alpha=0.2)
    # вихрь тревог над головой
    c.save(); c.translate(1420, 290); c.rotate(-0.25)
    for i in range(10):
        rr = 140 + i * 30
        c.save(); c.scale(1, 0.33); a0 = random.uniform(0, 6)
        c.arc(0, 0, rr, a0, a0 + random.uniform(2.2, 4.4)); c.restore()
        c.set_source_rgba(0.75, 0.82, 0.9, max(0.08, 0.6 - i * 0.05)); c.set_line_width(4); c.stroke()
    c.restore()
    for (tx, ty, kind, rot) in ((1170, 150, "briefcase", -0.2), (1420, 95, "coins", 0.1), (1660, 150, "cross", 0.2),
                                (1810, 330, "question", 0.15)):
        c.save(); c.translate(tx, ty); c.rotate(rot); c.translate(-tx, -ty)
        thought(c, tx, ty, 95, 70, (1420, 470))
        icon(c, kind, tx, ty, 0.85)
        c.restore()
    # красные часы 3:07
    glow(c, 960, 860, 190, (1, 0.25, 0.2), 0.45)
    fill_shape(c, [(840, 810), (1090, 810), (1090, 920), (840, 920)], (0.08, 0.08, 0.09), outline=INK, lw=5, smooth=False)
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(84); c.set_source_rgb(1, 0.25, 0.2); c.move_to(860, 900); c.show_text("3:07")

    img = Image.fromarray(to_numpy(surf)).resize((1280, 720), Image.LANCZOS).convert("RGBA")
    big = ImageFont.truetype(BIG, 112)
    huge = ImageFont.truetype(BIG, 120)
    d = put_text(img, [((36, 70), "НЕ МОЖЕШЬ", big, (245, 240, 230)),
                       ((36, 190), "УСНУТЬ", big, (245, 240, 230)),
                       ((36, 330), "ОТ ТРЕВОГИ?", huge, (238, 70, 55))])
    d.line([(44, 500), (300, 508), (580, 496)], fill=(238, 70, 55), width=8)
    img.convert("RGB").save(ROOT / "out" / "thumbnail_v4_A_bessonnitsa.jpg", quality=92)


def variant_b():
    random.seed(22)
    surf, c = new_canvas(702)
    background(c, top=(0.1, 0.12, 0.18), bottom=(0.04, 0.05, 0.08))
    c.save(); c.rectangle(960, 0, 960, 1080); c.clip()
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.32, 0.22, 0.1); g.add_color_stop_rgb(1, 0.12, 0.08, 0.05)
    c.set_source(g); c.paint()
    glow(c, 1440, 620, 700, GOLD, 0.65)
    glow(c, 1440, 760, 260, (1, 0.95, 0.75), 0.55)
    c.restore()
    ground(c, 930, color=(0.06, 0.08, 0.1))
    # слева: гроза, молния, тревоги
    cloud(c, 420, 300, 2.0, rain=True)
    lightning(c, 520, 380, 1.1)
    for (tx, ty, kind) in ((150, 540, "briefcase"), (760, 500, "coins"), (170, 760, "cross"), (780, 730, "question")):
        icon(c, kind, tx, ty, 1.0)
    figure(c, 470, 935, 1.55, "sit_hug", "cry")
    # справа: земной поклон в свете
    rug(c, 1440, 990, 460, 100)
    figure(c, 1440, 975, 1.75, "kneel_dua", "peace")
    glow(c, 1440 - 5 * 1.75, 975 - 132 * 1.75, 160, (1, 0.85, 0.6), 0.6)
    for _ in range(60):
        x, y = random.uniform(1100, 1800), random.uniform(150, 800)
        c.set_source_rgba(1, 0.92, 0.7, random.uniform(0.2, 0.8)); c.arc(x, y, random.uniform(1, 3), 0, 6.3); c.fill()
    pts = [(960 + random.uniform(-18, 18), y) for y in range(-20, 1120, 60)]
    pencil(c, pts, lw=10, color=(0.95, 0.9, 0.8), passes=1)
    pencil(c, pts, lw=4, color=INK, passes=1)

    img = Image.fromarray(to_numpy(surf)).resize((1280, 720), Image.LANCZOS).convert("RGBA")
    big = ImageFont.truetype(BIG, 120)
    small = ImageFont.truetype(SMALL, 44)
    d = put_text(img, [((40, 24), "ТРЕВОГА", big, (230, 232, 240)),
                       ((790, 24), "ПОКОЙ", big, (255, 214, 140))])
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    dl.line([(560, 92), (700, 92)], fill=(255, 214, 140), width=12)
    dl.polygon([(700, 70), (742, 92), (700, 114)], fill=(255, 214, 140))
    img.alpha_composite(lay)
    put_text(img, [((815, 170), "7 истин из Корана", small, (255, 240, 215))], stroke=2)
    img.convert("RGB").save(ROOT / "out" / "thumbnail_v4_B_trevoga_pokoy.jpg", quality=92)


if __name__ == "__main__":
    (ROOT / "out").mkdir(exist_ok=True)
    variant_a()
    variant_b()
    print("ok")

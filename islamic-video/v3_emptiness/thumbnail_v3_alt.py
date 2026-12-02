"""Альтернативные превью для ролика о пустоте.

A — «чёрная дыра»: крупный план, вещи затягивает в пустоту в груди.
B — «контраст»: слева «всё есть» и пустота, справа «покой» и свет.
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "v2_night"))

import cairo  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from draw import (CREAM, GOLD, INK, RED, background, box, chest_hole, figure, glow, ground, new_canvas,  # noqa: E402
                  pencil, rug, stars, to_numpy)
from scenes_empty import car, check, coins, cross, money  # noqa: E402
from scenes_night import heart, phone  # noqa: E402

BIG = str(ROOT / "fonts" / "Caveat.ttf")
SMALL = str(ROOT / "fonts" / "Neucha.ttf")


def put_text(img, items):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    for (x, y), t, f, col in items:
        ds.text((x + 5, y + 7), t, font=f, fill=(0, 0, 0, 255))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(img)
    for (x, y), t, f, col in items:
        d.text((x, y), t, font=f, fill=col, stroke_width=3, stroke_fill=(20, 15, 10))
    return d


# ------------------------------------------------------------------ A
def variant_a():
    random.seed(11)
    surf, c = new_canvas(501)
    background(c, top=(0.05, 0.10, 0.15), bottom=(0.02, 0.04, 0.06))
    stars(c, 120, (0, 0, 1920, 1080))
    s = 4.0
    fx, fy = 1360, 1220
    cx, cy = fx - 4, fy - 160 * s  # центр пустоты
    glow(c, cx, cy, 700, (0.95, 0.55, 0.25), 0.25)
    figure(c, fx, fy, s, "stand", "sad", tear=True)
    # аккреционный диск вокруг дыры
    c.save()
    c.translate(cx, cy)
    c.rotate(-0.35)
    for i in range(16):
        r = 175 + i * 26
        c.save()
        c.scale(1, 0.38)
        a0 = random.uniform(0, 2 * math.pi)
        c.arc(0, 0, r, a0, a0 + random.uniform(2.5, 5.0))
        c.restore()
        col = (1.0, 0.75 - i * 0.02, 0.35 - i * 0.012)
        c.set_source_rgba(*col, max(0.08, 0.75 - i * 0.045))
        c.set_line_width(max(1.5, 9 - i * 0.45))
        c.stroke()
    c.restore()
    # вещи затягивает по спирали
    things = [("car", 0.82, 0.55), ("money", 0.9, 1.75), ("phone", 0.75, -0.75), ("box", 0.6, -2.0),
              ("coins", 0.45, 2.3), ("money", 0.32, -0.1)]
    for k, (kind, sc, ang) in enumerate(things):
        r = 640 * sc
        x = cx + r * math.cos(ang)
        y = cy + r * 0.45 * math.sin(ang) - 40
        c.save()
        c.translate(x, y)
        c.rotate(ang + 1.2)
        c.translate(-x, -y)
        if kind == "car":
            car(c, x, y, 1.2 * sc + 0.3)
        elif kind == "money":
            money(c, x, y, 2.2 * sc + 0.3)
        elif kind == "phone":
            phone(c, x, y, 120 * sc, 210 * sc)
        elif kind == "box":
            box(c, x - 80 * sc, y - 70 * sc, 160 * sc, 140 * sc, None, color=(0.75, 0.25, 0.22))
        else:
            coins(c, x, y, 5, 2.2 * sc)
        c.restore()
        # след «затягивания»
        pencil(c, [(x, y), (cx + (x - cx) * 0.5, cy + (y - cy) * 0.5 - 30), (cx, cy)], lw=3,
               color=(1, 0.85, 0.6), alpha=0.35, passes=1)
    chest_hole(c, cx, cy, 165)
    glow(c, cx, cy, 240, (0.4, 0.2, 0.6), 0.25)

    img = Image.fromarray(to_numpy(surf)).resize((1280, 720), Image.LANCZOS).convert("RGBA")
    big = ImageFont.truetype(BIG, 150)
    mid = ImageFont.truetype(BIG, 112)
    d = put_text(img, [((40, 40), "ВСЁ ЕСТЬ,", mid, (255, 222, 160)),
                       ((40, 168), "А ВНУТРИ", mid, (255, 222, 160)),
                       ((40, 300), "ПУСТО?", big, (238, 70, 55))])
    d.line([(48, 478), (260, 486), (440, 474)], fill=(238, 70, 55), width=8)
    img.convert("RGB").save(ROOT / "out" / "thumbnail_v3_A_chernaya_dyra.jpg", quality=92)


# ------------------------------------------------------------------ B
def variant_b():
    random.seed(12)
    surf, c = new_canvas(502)
    # левая половина — холодная
    background(c, top=(0.10, 0.14, 0.20), bottom=(0.05, 0.07, 0.10))
    c.save()
    c.rectangle(960, 0, 960, 1080)
    c.clip()
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.30, 0.20, 0.10)
    g.add_color_stop_rgb(1, 0.12, 0.08, 0.05)
    c.set_source(g)
    c.paint()
    glow(c, 1440, 560, 650, GOLD, 0.65)
    glow(c, 1440, 600, 260, (1, 0.95, 0.75), 0.55)
    c.restore()
    stars(c, 50, (0, 0, 960, 500))
    ground(c, 930, color=(0.06, 0.09, 0.12))
    # слева: гора вещей и пустота
    box(c, 140, 770, 220, 160, None, color=(0.55, 0.45, 0.35))
    box(c, 360, 790, 220, 140, None, color=(0.62, 0.30, 0.28))
    box(c, 240, 640, 200, 140, None, color=(0.58, 0.48, 0.36))
    money(c, 330, 625, 1.6)
    car(c, 700, 925, 1.0)
    coins(c, 100, 925, 6, 1.5)
    phone(c, 520, 720, 70, 120, angle=0.25)
    figure(c, 400, 790, 1.7, "sit_chair", "sad", tear=True)
    chest_hole(c, 396, 790 - 150 * 1.7, 54)
    # справа: коврик, свет, светящееся сердце
    rug(c, 1440, 960, 420, 80)
    figure(c, 1440, 945, 1.75, "kneel_dua", "peace")
    hx, hy = 1440 - 5 * 1.75, 945 - 132 * 1.75
    glow(c, hx, hy, 220, (1, 0.6, 0.45), 0.7)
    heart(c, hx, hy, 1.3)
    # рваная граница посередине
    pts = [(960 + random.uniform(-18, 18), y) for y in range(-20, 1120, 60)]
    pencil(c, pts, lw=10, color=(0.95, 0.9, 0.8), passes=1)
    pencil(c, pts, lw=4, color=INK, passes=1)

    img = Image.fromarray(to_numpy(surf, )).resize((1280, 720), Image.LANCZOS).convert("RGBA")
    big = ImageFont.truetype(BIG, 118)
    d0 = put_text(img, [((40, 30), "ВСЁ ЕСТЬ", big, (230, 230, 235)),
                        ((760, 30), "ПОКОЙ", big, (255, 214, 140))])
    # знаки ✗ и ✓ сразу после слов, с отступом
    xe = 40 + d0.textlength("ВСЁ ЕСТЬ", font=big) + 22
    xp = 760 + d0.textlength("ПОКОЙ", font=big) + 22
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line([(xe, 70), (xe + 66, 140)], fill=(238, 70, 55), width=14)
    d.line([(xe + 66, 70), (xe, 140)], fill=(238, 70, 55), width=14)
    d.line([(xp, 105), (xp + 26, 138), (xp + 84, 64)], fill=(90, 200, 100), width=14, joint="curve")
    img.alpha_composite(lay)
    img.convert("RGB").save(ROOT / "out" / "thumbnail_v3_B_kontrast.jpg", quality=92)


if __name__ == "__main__":
    (ROOT / "out").mkdir(exist_ok=True)
    variant_a()
    variant_b()
    print("ok")

"""Аватарка канала 800x800 в стиле роликов (YouTube обрезает её кругом).

Вариант 1: человечек в дуа под полумесяцем, в золотом луче.
Вариант 2: светящийся Коран на подставке под полумесяцем.
"""
import math
import random
from pathlib import Path

import cairo
import numpy as np
from PIL import Image

import draw
from draw import GOLD, beam, figure, glow, hatch, moon, quran_stand, rug, stars

OUT = Path(__file__).parent / "out"
S = 1600  # рисуем крупно, потом уменьшаем до 800


def canvas(seed):
    random.seed(seed)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(surf)
    c.scale(S / 1000, S / 1000)  # логический холст 1000x1000
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    g = cairo.RadialGradient(500, 420, 50, 500, 500, 720)
    g.add_color_stop_rgb(0, 0.10, 0.22, 0.27)
    g.add_color_stop_rgb(1, 0.03, 0.07, 0.10)
    c.set_source(g)
    c.paint()
    for _ in range(140):  # лёгкая карандашная штриховка фона
        x, y = random.uniform(0, 1000), random.uniform(0, 1000)
        ln = random.uniform(15, 40)
        c.set_source_rgba(0.6, 0.75, 0.78, random.uniform(0.02, 0.05))
        c.set_line_width(1.2)
        c.move_to(x, y); c.line_to(x + ln, y - ln * 0.9); c.stroke()
    return surf, c


def finish(surf, name):
    buf = np.ndarray((S, S, 4), np.uint8, surf.get_data())
    rgb = buf[:, :, [2, 1, 0]].astype(np.float32)
    rgb += np.random.default_rng(3).normal(0, 4, (S, S))[:, :, None]
    yy, xx = np.mgrid[0:S, 0:S]
    v = ((xx - S / 2) ** 2 + (yy - S / 2) ** 2) / (S / 2) ** 2
    rgb *= (1 - 0.35 * np.clip(v, 0, 1.4) / 1.4)[:, :, None]
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((800, 800), Image.LANCZOS)
    img.save(OUT / f"{name}.png")
    # круглый предпросмотр — так аватарку увидят зрители
    mask = Image.new("L", (800, 800), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(mask).ellipse((0, 0, 799, 799), fill=255)
    prev = Image.new("RGB", (800, 800), (15, 15, 15))
    prev.paste(img, (0, 0), mask)
    prev.save(OUT / f"{name}_круг.png")


def ground_arc(c, y):
    pts = [(-20, y + 8), (250, y - 6), (500, y - 14), (750, y - 6), (1020, y + 8), (1020, 1020), (-20, 1020)]
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgb(0.05, 0.10, 0.12)
    c.fill()
    draw.pencil(c, pts[:5], lw=3, color=draw.CHALK, alpha=0.35)
    hatch(c, pts, spacing=12, color=(0, 0, 0), alpha=0.35, smooth=False)


def avatar_dua():
    surf, c = canvas(11)
    stars(c, 35, (120, 80, 880, 450))
    moon(c, 640, 250, 70)
    beam(c, 470, 150, 470, 360, 760, alpha=0.75, top_y=0)
    glow(c, 470, 690, 230, GOLD, 0.55)
    ground_arc(c, 770)
    rug(c, 470, 800, 300, 60)
    figure(c, 470, 785, 1.45, "kneel_dua", "up", flip=False)
    return surf


def avatar_quran():
    surf, c = canvas(12)
    stars(c, 40, (100, 80, 900, 420))
    moon(c, 500, 250, 95)
    glow(c, 500, 600, 300, GOLD, 0.28)
    ground_arc(c, 790)
    quran_stand(c, 500, 790, 3.2, shine=False)
    glow(c, 500, 560, 200, GOLD, 0.35)
    # искры света над книгой
    for _ in range(60):
        a = random.uniform(math.pi * 1.1, math.pi * 1.9)
        r = random.uniform(120, 300)
        x, y = 500 + r * math.cos(a), 560 + r * math.sin(a)
        c.set_source_rgba(1, 0.9, 0.65, random.uniform(0.3, 0.9))
        c.arc(x, y, random.uniform(1.2, 3.2), 0, 2 * math.pi)
        c.fill()
    return surf


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    finish(avatar_dua(), "avatar_1_dua")
    finish(avatar_quran(), "avatar_2_quran")
    print("ok")

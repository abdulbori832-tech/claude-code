"""Аватарка канала Ruhum («моя душа») — без текста.

Вариант 1: человечек в дуа, из груди к полумесяцу поднимается светящийся след души.
Вариант 2: светящееся сердце с полумесяцем внутри — душа, обращённая к Аллаху.
"""
import math
import random

import cairo

import draw
from avatar import OUT, canvas, finish, ground_arc
from draw import CREAM, GOLD, INK, figure, glow, moon, rug, stars


def light_trail(c, pts, n=160):
    """Пунктир из золотых искр вдоль кривой Безье (душа поднимается вверх)."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    for i in range(n):
        t = i / n
        u = 1 - t
        x = u**3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t**3 * x3
        y = u**3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t**3 * y3
        x += random.uniform(-10, 10) * (0.3 + t)
        y += random.uniform(-6, 6)
        r = random.uniform(1.5, 4.5) * (1.1 - 0.6 * t)
        c.set_source_rgba(1, 0.88, 0.6, random.uniform(0.45, 0.95))
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()
    # мягкая светящаяся линия под искрами
    c.move_to(x0, y0)
    c.curve_to(x1, y1, x2, y2, x3, y3)
    c.set_source_rgba(1, 0.82, 0.5, 0.35)
    c.set_line_width(10)
    c.stroke()
    c.move_to(x0, y0)
    c.curve_to(x1, y1, x2, y2, x3, y3)
    c.set_source_rgba(1, 0.92, 0.75, 0.6)
    c.set_line_width(3)
    c.stroke()


def soul_orb(c, x, y, r):
    glow(c, x, y, r * 6, GOLD, 0.55)
    glow(c, x, y, r * 2.5, (1, 0.92, 0.7), 0.8)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source_rgb(1, 0.96, 0.85)
    c.fill()


def ruhum_dua():
    surf, c = canvas(21)
    stars(c, 45, (100, 70, 900, 520))
    moon(c, 680, 220, 70)
    glow(c, 430, 640, 260, GOLD, 0.3)
    ground_arc(c, 800)
    rug(c, 420, 830, 300, 60)
    fx, fy, s = 420, 815, 1.5
    figure(c, fx, fy, s, "kneel_dua", "calm")
    chest = (fx + 4 * s, fy - 140 * s)
    light_trail(c, [chest, (chest[0] + 190, chest[1] - 30), (560, 400), (640, 275)])
    soul_orb(c, *chest, 13)
    return surf


def heart_path(c, cx, cy, s):
    c.move_to(cx, cy + 170 * s)
    c.curve_to(cx - 60 * s, cy + 110 * s, cx - 210 * s, cy + 20 * s, cx - 200 * s, cy - 80 * s)
    c.curve_to(cx - 190 * s, cy - 175 * s, cx - 60 * s, cy - 190 * s, cx, cy - 95 * s)
    c.curve_to(cx + 60 * s, cy - 190 * s, cx + 190 * s, cy - 175 * s, cx + 200 * s, cy - 80 * s)
    c.curve_to(cx + 210 * s, cy + 20 * s, cx + 60 * s, cy + 110 * s, cx, cy + 170 * s)
    c.close_path()


def ruhum_heart():
    surf, c = canvas(23)
    stars(c, 60, (60, 60, 940, 940))
    cx, cy, s = 500, 500, 1.45
    glow(c, cx, cy, 480, GOLD, 0.45)
    # тёплое сердце
    heart_path(c, cx, cy, s)
    g = cairo.RadialGradient(cx, cy - 40, 20, cx, cy, 300)
    g.add_color_stop_rgb(0, 1.0, 0.86, 0.55)
    g.add_color_stop_rgb(1, 0.92, 0.58, 0.25)
    c.set_source(g)
    c.fill()
    # карандашная штриховка и контур «от руки»
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * 14.5 * s / 1.1, cy + y * 14.5 * s / 1.1 - 10))
    c.save(); heart_path(c, cx, cy, s); c.clip()
    draw.hatch(c, [(200, 150), (800, 150), (800, 800), (200, 800)], spacing=10,
               color=(0.55, 0.3, 0.1), alpha=0.25, smooth=False)
    c.restore()
    heart_path(c, cx, cy, s)
    c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    heart_path(c, cx + 2, cy - 2, s)
    c.set_source_rgba(*INK, 0.4); c.set_line_width(2.5); c.stroke()
    # полумесяц внутри сердца — тёмный «вырез» с мягким светом
    c.save()
    c.push_group()
    c.arc(cx - 15, cy - 10, 105, 0, 2 * math.pi)
    c.set_source_rgb(0.06, 0.16, 0.2)
    c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR)
    c.arc(cx + 35, cy - 35, 92, 0, 2 * math.pi)
    c.fill()
    c.pop_group_to_source()
    c.paint()
    c.restore()
    # звёздочка у полумесяца
    sx, sy = cx + 70, cy - 50
    c.set_source_rgb(0.06, 0.16, 0.2)
    c.move_to(sx, sy - 26)
    for k in range(1, 10):
        r = 26 if k % 2 == 0 else 10
        a = -math.pi / 2 + k * math.pi / 5
        c.line_to(sx + r * math.cos(a), sy + r * math.sin(a))
    c.close_path(); c.fill()
    # искры вокруг
    for _ in range(80):
        a = random.uniform(0, 2 * math.pi)
        r = random.uniform(330, 440)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        c.set_source_rgba(1, 0.9, 0.65, random.uniform(0.3, 0.9))
        c.arc(x, y, random.uniform(1.2, 3.5), 0, 2 * math.pi)
        c.fill()
    return surf


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    random.seed(1)
    finish(ruhum_dua(), "ruhum_avatar_1_dua")
    finish(ruhum_heart(), "ruhum_avatar_2_serdce")
    print("ok")

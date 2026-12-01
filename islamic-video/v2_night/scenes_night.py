"""20 сцен к ролику «Что происходит, когда ты просишь Аллаха в последнюю треть ночи?»

Запуск: python3 v2_night/scenes_night.py [номера сцен]
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

import cairo  # noqa: E402
from PIL import Image  # noqa: E402

from draw import (CHALK, CREAM, GOLD, GOLD_DEEP, INK, RED, background, beam, birds, box, cloud,  # noqa: E402
                  circle_pts, figure, fill_shape, glow, ground, hatch, moon, mosque, new_canvas,
                  pencil, quran_stand, rug, stars, to_numpy, window)

OUT = HERE / "scenes"
WALL = (0.07, 0.12, 0.15)
FLOOR = (0.09, 0.08, 0.07)


# ------------------------------------------------------------------ предметы
def building(c, x, w, h, base=900, lit=(), color=(0.08, 0.13, 0.16), win_cols=3):
    pts = [(x, base), (x, base - h), (x + w, base - h), (x + w, base)]
    fill_shape(c, pts, color, outline=(0.02, 0.03, 0.04), lw=3, smooth=False)
    hatch(c, pts, spacing=12, color=(0, 0, 0), alpha=0.25, smooth=False)
    rows = int((h - 40) // 70)
    ww = (w - 20 * (win_cols + 1)) / win_cols
    k = 0
    for r in range(rows):
        for col in range(win_cols):
            wx = x + 20 + col * (ww + 20)
            wy = base - h + 30 + r * 70
            on = k in lit
            if on:
                glow(c, wx + ww / 2, wy + 20, 80, GOLD, 0.45)
            c.rectangle(wx, wy, ww, 40)
            c.set_source_rgb(*((1, 0.82, 0.5) if on else (0.04, 0.07, 0.09)))
            c.fill_preserve()
            c.set_source_rgba(0, 0, 0, 0.8)
            c.set_line_width(2)
            c.stroke()
            k += 1


def bed(c, x, y, w=520, blanket_off=False, no_blanket=False):
    """Кровать: (x, y) — левый край матраса, y — верх матраса."""
    c.set_source_rgb(0.32, 0.21, 0.13)
    c.rectangle(x - 20, y - 120, 26, 220)
    c.fill()
    c.rectangle(x - 20, y + 40, w + 40, 30)
    c.fill()
    c.rectangle(x + w - 6, y - 30, 26, 130)
    c.fill()
    for lx in (x - 10, x + w + 6):
        c.rectangle(lx, y + 70, 12, 30)
        c.fill()
    fill_shape(c, [(x, y), (x + w, y), (x + w, y + 40), (x, y + 40)], (0.85, 0.84, 0.8), outline=INK, lw=3, smooth=False)
    fill_shape(c, circle_pts(x + 70, y - 18, 62, 16, 0.03, ry=26), (0.95, 0.94, 0.9), outline=INK, lw=3)
    if no_blanket:
        return
    if blanket_off:
        bl = [(x + w - 210, y - 4), (x + w - 40, y - 26), (x + w + 10, y + 30), (x + w - 200, y + 38)]
    else:
        bl = [(x + 120, y - 34), (x + w - 30, y - 46), (x + w + 10, y + 34), (x + 110, y + 40)]
    fill_shape(c, bl, (0.30, 0.42, 0.55), outline=INK, lw=3.5)
    hatch(c, bl, spacing=10, color=(0, 0, 0), alpha=0.2)


def clock(c, x, y, r=46, text="3:30"):
    glow(c, x, y, r * 2.2, (0.6, 0.9, 1.0), 0.25)
    fill_shape(c, [(x - r * 1.4, y - r * 0.8), (x + r * 1.4, y - r * 0.8), (x + r * 1.4, y + r * 0.8),
                   (x - r * 1.4, y + r * 0.8)], (0.14, 0.15, 0.16), outline=INK, lw=4, smooth=False)
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(r * 0.95)
    ext = c.text_extents(text)
    c.move_to(x - ext.width / 2 - ext.x_bearing, y - ext.height / 2 - ext.y_bearing)
    c.set_source_rgb(0.55, 0.95, 0.85)
    c.show_text(text)


def nightstand(c, x, y):
    pts = [(x - 80, y), (x + 80, y), (x + 80, y + 140), (x - 80, y + 140)]
    fill_shape(c, pts, (0.30, 0.20, 0.12), outline=INK, lw=3, smooth=False)
    c.set_source_rgba(0, 0, 0, 0.5)
    c.set_line_width(3)
    c.move_to(x - 80, y + 60); c.line_to(x + 80, y + 60); c.stroke()
    c.arc(x, y + 32, 6, 0, 6.3); c.fill()


def phone(c, x, y, w=60, h=110, angle=0.0, screen=True, face_down=False):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.rectangle(-w / 2, -h / 2, w, h)
    c.set_source_rgb(0.12, 0.12, 0.14)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(3)
    c.stroke()
    if screen and not face_down:
        c.rectangle(-w / 2 + 6, -h / 2 + 10, w - 12, h - 20)
        c.set_source_rgb(0.55, 0.8, 0.95)
        c.fill()
    c.restore()


def notif(c, x, y, s=1.0, kind="bell", crossed=True, alpha=1.0):
    c.save()
    c.push_group()
    fill_shape(c, [(x - 34 * s, y - 34 * s), (x + 34 * s, y - 34 * s), (x + 34 * s, y + 34 * s), (x - 34 * s, y + 34 * s)],
               (0.85, 0.82, 0.75), outline=INK, lw=3, smooth=False)
    c.set_source_rgb(*INK)
    c.set_line_width(3.5 * s)
    if kind == "bell":
        c.move_to(x - 16 * s, y + 10 * s)
        c.curve_to(x - 16 * s, y - 24 * s, x + 16 * s, y - 24 * s, x + 16 * s, y + 10 * s)
        c.close_path(); c.stroke()
        c.arc(x, y + 16 * s, 4 * s, 0, 6.3); c.fill()
    elif kind == "chat":
        c.rectangle(x - 20 * s, y - 16 * s, 40 * s, 26 * s); c.stroke()
        c.move_to(x - 10 * s, y + 10 * s); c.line_to(x - 16 * s, y + 20 * s); c.line_to(x, y + 10 * s); c.stroke()
    elif kind == "heart":
        c.move_to(x, y + 16 * s)
        c.curve_to(x - 28 * s, y - 4 * s, x - 12 * s, y - 26 * s, x, y - 8 * s)
        c.curve_to(x + 12 * s, y - 26 * s, x + 28 * s, y - 4 * s, x, y + 16 * s)
        c.set_source_rgb(*RED); c.fill()
    elif kind == "play":
        c.move_to(x - 10 * s, y - 16 * s); c.line_to(x + 16 * s, y); c.line_to(x - 10 * s, y + 16 * s); c.close_path()
        c.set_source_rgb(*RED); c.fill()
    c.set_source_rgb(0.95, 0.25, 0.2)
    c.arc(x + 32 * s, y - 32 * s, 11 * s, 0, 6.3); c.fill()
    if crossed:
        c.set_source_rgba(*RED, 0.95)
        c.set_line_width(7 * s)
        c.move_to(x - 44 * s, y - 44 * s); c.line_to(x + 44 * s, y + 44 * s); c.stroke()
    c.pop_group_to_source()
    c.paint_with_alpha(alpha)
    c.restore()


def heart(c, x, y, s, color=RED):
    c.move_to(x, y + 30 * s)
    c.curve_to(x - 50 * s, y - 2 * s, x - 26 * s, y - 44 * s, x, y - 14 * s)
    c.curve_to(x + 26 * s, y - 44 * s, x + 50 * s, y - 2 * s, x, y + 30 * s)
    c.set_source_rgb(*color)
    c.fill()


def jug(c, x, y, s=1.0):
    """Кувшин для омовения (кумган)."""
    pts = [(x - 40 * s, y), (x - 55 * s, y - 70 * s), (x - 30 * s, y - 120 * s), (x - 18 * s, y - 160 * s),
           (x + 18 * s, y - 160 * s), (x + 30 * s, y - 120 * s), (x + 55 * s, y - 70 * s), (x + 40 * s, y)]
    fill_shape(c, pts, (0.75, 0.55, 0.28), outline=INK, lw=4)
    hatch(c, pts, spacing=8, color=(0.3, 0.2, 0.1), alpha=0.3)
    pencil(c, [(x + 45 * s, y - 80 * s), (x + 95 * s, y - 120 * s), (x + 120 * s, y - 150 * s)], lw=10 * s,
           color=(0.75, 0.55, 0.28), passes=1)
    pencil(c, [(x - 45 * s, y - 110 * s), (x - 85 * s, y - 90 * s), (x - 52 * s, y - 40 * s)], lw=6 * s, color=INK, passes=1)


def water_drops(c, x0, y0, x1, y1, n=10):
    for i in range(n):
        t = i / max(1, n - 1)
        x = x0 + (x1 - x0) * t + random.uniform(-5, 5)
        y = y0 + (y1 - y0) * t
        c.move_to(x, y - 9)
        c.curve_to(x - 7, y + 4, x + 7, y + 4, x, y - 9)
        c.set_source_rgba(0.55, 0.82, 1.0, 0.9)
        c.fill()


def sparks_up(c, x, y, h=500, spread=80, n=90):
    for _ in range(n):
        t = random.random()
        cx = x + random.uniform(-spread, spread) * (0.3 + t)
        cy = y - t * h
        c.set_source_rgba(1, 0.88, 0.6, random.uniform(0.3, 0.95) * (1 - 0.5 * t))
        c.arc(cx, cy, random.uniform(1.2, 4.0) * (1.1 - 0.6 * t), 0, 2 * math.pi)
        c.fill()


def room(c, floor_y=900):
    background(c, top=(0.06, 0.11, 0.14), bottom=(0.04, 0.08, 0.10))
    c.set_source_rgb(*WALL)
    c.rectangle(0, 0, 1920, floor_y)
    c.fill()
    hatch(c, [(0, 0), (1920, 0), (1920, floor_y), (0, floor_y)], spacing=16, color=(0, 0, 0), alpha=0.15, smooth=False)
    c.set_source_rgb(*FLOOR)
    c.rectangle(0, floor_y, 1920, 1080 - floor_y)
    c.fill()
    pencil(c, [(0, floor_y), (1920, floor_y + 2)], lw=3, color=CHALK, alpha=0.3)


def moon_phase(c, x, y, r, phase):
    """phase 0..1: 0 — новолуние, 0.5 — полнолуние."""
    c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source_rgba(0.25, 0.3, 0.32, 0.6)
    c.fill()
    c.save()
    c.arc(x, y, r, 0, 2 * math.pi)
    c.clip()
    k = math.cos(phase * 2 * math.pi)
    c.set_source_rgb(1, 0.88, 0.55)
    c.arc(x, y, r, -math.pi / 2, math.pi / 2) if phase < 0.5 else c.arc(x, y, r, math.pi / 2, 3 * math.pi / 2)
    c.save()
    c.translate(x, y)
    c.scale(abs(k) + 1e-3, 1)
    if (phase < 0.5) == (k > 0):
        c.arc_negative(0, 0, r, math.pi / 2, -math.pi / 2)
    else:
        c.arc(0, 0, r, math.pi / 2, 3 * math.pi / 2)
    c.restore()
    c.fill()
    c.restore()
    glow(c, x, y, r * 2, GOLD, 0.15)


def _hull(pts):
    pts = sorted(set(pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def window_outline(wx, wy, w, h, n=24):
    """Контур арочного окна (как в draw.window), по часовой стрелке."""
    cy = wy - h / 2 + w / 2
    pts = [(wx - w / 2, wy + h / 2), (wx - w / 2, cy)]
    for i in range(1, n):
        a = math.pi + math.pi * i / n
        pts.append((wx + w / 2 * math.cos(a), cy + w / 2 * math.sin(a)))
    pts += [(wx + w / 2, cy), (wx + w / 2, wy + h / 2)]
    return pts


def window_light(c, wx, wy, w, h, land_x=None, alpha=0.6, color=GOLD, floor=900, depth=0.15):
    """Лунный свет через окно, как в жизни.

    Лучи параллельные и идут сверху вниз под углом, к зрителю. Каждая точка окна
    на высоте H над полом даёт пятно на полу: x + lat*H, floor + depth*H.
    Луч — выпуклая оболочка окна и его проекции; на пятне видна тень переплёта.
    land_x — куда по горизонтали падает середина пятна (задаёт боковой наклон лучей).
    """
    hmid = floor - wy
    lat = 0.0 if land_x is None else (land_x - wx) / hmid

    def proj(p):
        H = floor - p[1]
        return (p[0] + lat * H, floor + depth * H)

    inner = window_outline(wx, wy, w - 14, h - 14)
    patch = [proj(p) for p in inner]
    # 1) сам луч в воздухе (пыль) — слабый, ярче у окна
    hull = _hull(inner + patch)
    ys = [p[1] for p in hull]
    g = cairo.LinearGradient(0, min(ys), 0, max(ys))
    g.add_color_stop_rgba(0, *color, alpha * 0.22)
    g.add_color_stop_rgba(1, *color, alpha * 0.10)
    c.move_to(*hull[0])
    for p in hull[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source(g)
    c.fill()
    # пылинки внутри луча
    c.save()
    c.move_to(*hull[0])
    for p in hull[1:]:
        c.line_to(*p)
    c.close_path()
    c.clip()
    xs = [p[0] for p in hull]
    for _ in range(90):
        c.set_source_rgba(1, 0.96, 0.85, random.uniform(0.15, 0.6))
        c.arc(random.uniform(min(xs), max(xs)), random.uniform(min(ys), max(ys)), random.uniform(0.8, 2.0), 0, 2 * math.pi)
        c.fill()
    c.restore()
    # 2) светлое пятно на полу в форме окна
    c.move_to(*patch[0])
    for p in patch[1:]:
        c.line_to(*p)
    c.close_path()
    c.set_source_rgba(*color, alpha * 0.55)
    c.fill()
    pc = (sum(p[0] for p in patch) / len(patch), sum(p[1] for p in patch) / len(patch))
    c.save()
    c.translate(*pc)
    c.scale(1, 0.3)
    glow(c, 0, 0, (max(p[0] for p in patch) - min(p[0] for p in patch)) * 0.75, color, alpha * 0.45)
    c.restore()
    # тень от переплёта (крест) на пятне
    c.set_source_rgba(0.05, 0.05, 0.06, 0.55)
    c.set_line_width(7)
    a, b = proj((wx, wy - h / 2 + 12)), proj((wx, wy + h / 2))
    c.move_to(*a); c.line_to(*b); c.stroke()
    a, b = proj((wx - w / 2 + 7, wy + 30)), proj((wx + w / 2 - 7, wy + 30))
    c.move_to(*a); c.line_to(*b); c.stroke()
    # 3) стекло светится изнутри
    c.save()
    c.move_to(*inner[0])
    for p in inner[1:]:
        c.line_to(*p)
    c.close_path()
    c.clip()
    glow(c, wx, wy, max(w, h) * 0.7, color, alpha * 0.25)
    c.restore()


def blanket_cover(c, x0, x1, y_top, y_bed):
    """Одеяло поверх лежащего человека: от плеч до ног."""
    pts = [(x0, y_bed + 4), (x0 - 6, y_top + 34), (x0 + 30, y_top + 6), (x0 + (x1 - x0) * 0.35, y_top - 10),
           (x0 + (x1 - x0) * 0.7, y_top + 4), (x1 - 20, y_top + 22), (x1 + 14, y_bed - 8), (x1 + 10, y_bed + 40),
           (x0 - 4, y_bed + 40)]
    fill_shape(c, pts, (0.30, 0.42, 0.55), outline=INK, lw=3.5)
    hatch(c, pts, spacing=10, color=(0, 0, 0), alpha=0.2)
    # отворот одеяла у плеч
    pencil(c, [(x0 + 4, y_top + 30), (x0 + 40, y_top + 22), (x0 + 60, y_bed + 10)], lw=3, color=CREAM, alpha=0.6, passes=1)


def sink(c, x, top, floor_y=900):
    """Раковина на ножке, кран и зеркало над ней."""
    # зеркало
    fill_shape(c, [(x - 110, top - 380), (x + 110, top - 380), (x + 110, top - 130), (x - 110, top - 130)],
               (0.55, 0.68, 0.74), outline=(0.35, 0.24, 0.14), lw=10, smooth=False)
    for k in range(3):
        pencil(c, [(x - 70 + k * 40, top - 330), (x - 20 + k * 40, top - 260)], lw=3, color=(1, 1, 1), alpha=0.5, passes=1)
    # ножка
    fill_shape(c, [(x - 34, top + 50), (x + 34, top + 50), (x + 46, floor_y), (x - 46, floor_y)],
               (0.88, 0.89, 0.9), outline=INK, lw=4, smooth=False)
    hatch(c, [(x - 34, top + 50), (x + 34, top + 50), (x + 46, floor_y), (x - 46, floor_y)], spacing=9, alpha=0.18, smooth=False)
    # чаша
    c.move_to(x - 150, top)
    c.line_to(x + 150, top)
    c.curve_to(x + 145, top + 70, x + 60, top + 80, x, top + 80)
    c.curve_to(x - 60, top + 80, x - 145, top + 70, x - 150, top)
    c.close_path()
    c.set_source_rgb(0.93, 0.94, 0.95)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(4)
    c.stroke()
    c.save(); c.translate(x, top); c.scale(1, 0.12)
    c.arc(0, 0, 140, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.75, 0.8, 0.84); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    # кран: стойка и излив над руками
    c.set_source_rgb(0.72, 0.74, 0.78)
    c.rectangle(x + 70, top - 90, 22, 90); c.fill()
    c.set_line_width(18)
    c.move_to(x + 81, top - 82); c.curve_to(x + 81, top - 120, x - 40, top - 125, x - 60, top - 95); c.stroke()
    c.set_source_rgb(*INK); c.set_line_width(3)
    c.rectangle(x + 70, top - 90, 22, 90); c.stroke()
    c.arc(x + 81, top - 100, 10, 0, 2 * math.pi); c.set_source_rgb(0.85, 0.3, 0.25); c.fill()


def water_stream(c, x, y0, y1):
    for k in range(3):
        c.set_source_rgba(0.6, 0.85, 1.0, 0.55 - k * 0.12)
        c.set_line_width(9 - k * 2.5)
        c.move_to(x + k * 2, y0)
        c.curve_to(x + 2, (y0 + y1) / 2, x - 2, (y0 + y1) / 2, x + k, y1)
        c.stroke()
    for _ in range(14):
        dx, dy = random.uniform(-40, 40), random.uniform(-10, 30)
        c.set_source_rgba(0.6, 0.85, 1.0, 0.8)
        c.arc(x + dx, y1 + dy, random.uniform(2, 4), 0, 2 * math.pi)
        c.fill()


# ------------------------------------------------------------------ сцены
def s01_city():
    surf, c = new_canvas(101)
    background(c)
    stars(c, 90, (0, 0, 1920, 500))
    moon(c, 1600, 170, 48)
    mosque(c, 300, 900, 0.9)
    specs = [(80, 200, 420, ()), (300, 230, 560, ()), (560, 180, 380, ()), (770, 260, 620, (13,)),
             (1060, 210, 470, ()), (1300, 240, 540, ()), (1570, 200, 400, ()), (1780, 200, 600, ())]
    for x, w, h, lit in specs:
        building(c, x, w, h, lit=lit)
    ground(c, 900, color=(0.04, 0.08, 0.1))
    return surf


def s02_wake():
    surf, c = new_canvas(102)
    room(c)
    window(c, 1500, 330, 260, 360)
    window_light(c, 1500, 330, 260, 360, land_x=1300, alpha=0.6, color=(0.8, 0.88, 1.0))
    bed(c, 420, 700, 560)
    figure(c, 520, 712, 1.25, "sit_up", "tired")
    nightstand(c, 1130, 760)
    clock(c, 1130, 712, 44, "3:30")
    return surf


def s03_beam_house():
    surf, c = new_canvas(103)
    background(c)
    stars(c, 110, (0, 0, 1920, 700))
    moon(c, 300, 180, 50)
    beam(c, 1150, 140, 980, 420, 760, alpha=0.8, top_y=-80)
    ground(c, 900, hill=(980, 400, 70))
    # дом
    hx, hy = 980, 830
    fill_shape(c, [(hx - 160, hy), (hx - 160, hy - 180), (hx + 160, hy - 180), (hx + 160, hy)], (0.12, 0.16, 0.18),
               outline=INK, lw=4, smooth=False)
    fill_shape(c, [(hx - 200, hy - 175), (hx, hy - 310), (hx + 200, hy - 175)], (0.25, 0.14, 0.12), outline=INK, lw=4,
               smooth=False)
    glow(c, hx + 60, hy - 100, 120, GOLD, 0.7)
    c.rectangle(hx + 25, hy - 135, 70, 70); c.set_source_rgb(1, 0.83, 0.5); c.fill()
    c.rectangle(hx - 110, hy - 135, 70, 70); c.set_source_rgb(0.04, 0.07, 0.09); c.fill()
    c.rectangle(hx - 30, hy - 95, 50, 95); c.set_source_rgb(0.3, 0.2, 0.12); c.fill()
    return surf


def s04_question():
    surf, c = new_canvas(104)
    background(c, top=(0.04, 0.10, 0.16))
    stars(c, 160, (0, 0, 1920, 820))
    glow(c, 960, 120, 520, GOLD, 0.35)
    beam(c, 960, 260, 960, 620, 860, alpha=0.55, top_y=-60)
    ground(c, 880, hill=(960, 300, 40))
    figure(c, 960, 860, 0.9, "look_up", "up")
    return surf


def s05_every_night():
    surf, c = new_canvas(105)
    background(c)
    stars(c, 80, (0, 0, 1920, 600))
    phases = [0.08, 0.17, 0.26, 0.36, 0.5, 0.64, 0.74, 0.83, 0.92]
    for i, ph in enumerate(phases):
        x = 200 + i * 190
        y = 240 + 70 * math.sin(i / (len(phases) - 1) * math.pi) * -1 + 70
        moon_phase(c, x, y, 46, ph)
    for x, w, h in [(120, 220, 300), (380, 180, 220), (600, 260, 340), (900, 200, 260), (1140, 240, 320),
                    (1420, 200, 240), (1660, 220, 300)]:
        building(c, x, w, h, lit=())
    ground(c, 900, color=(0.04, 0.08, 0.1))
    return surf


def s06_closest():
    surf, c = new_canvas(106)
    room(c)
    window(c, 960, 330, 300, 400)
    rug(c, 960, 960, 420, 80)
    window_light(c, 960, 330, 300, 400, land_x=960, alpha=0.85, depth=0.09)
    glow(c, 960, 800, 240, GOLD, 0.3)
    figure(c, 960, 945, 1.45, "kneel_dua", "calm")
    return surf


def s07_day_rush():
    surf, c = new_canvas(107)
    background(c, top=(0.55, 0.62, 0.64), bottom=(0.38, 0.42, 0.43))
    for x, w, h in [(0, 260, 520), (300, 200, 440), (1450, 240, 560), (1720, 220, 460)]:
        building(c, x, w, h, lit=(), color=(0.34, 0.38, 0.40))
    ground(c, 900, color=(0.30, 0.31, 0.31))
    figure(c, 900, 905, 1.35, "run", "tired")
    phone(c, 900 + 62 * 1.35, 905 - 218 * 1.35, 44, 80, angle=0.2)
    for i, (dx, dy, k) in enumerate([(-260, -420, "chat"), (-120, -520, "bell"), (220, -470, "heart"), (330, -330, "play")]):
        notif(c, 900 + dx, 905 + dy, 1.0, k, crossed=False)
    # линии скорости
    for i in range(5):
        y = 700 + i * 32
        pencil(c, [(560, y), (720 - i * 15, y)], lw=4, color=(0.15, 0.15, 0.15), alpha=0.6, passes=1)
    return surf


def s08_alone():
    surf, c = new_canvas(108)
    room(c)
    c.set_source_rgba(0, 0, 0, 0.35)
    c.paint()
    glow(c, 960, 760, 360, GOLD, 0.45)
    rug(c, 960, 960, 380, 76)
    figure(c, 960, 945, 1.35, "kneel_dua", "calm", tear=True)
    # пустые силуэты дверей — никто не смотрит
    fill_shape(c, [(250, 900), (250, 540), (430, 540), (430, 900)], (0.03, 0.05, 0.06), outline=CHALK, lw=2.5, smooth=False)
    return surf


def s09_rise_from_bed():
    surf, c = new_canvas(109)
    room(c)
    window(c, 360, 320, 240, 340)
    bed(c, 640, 700, 560, blanket_off=True)
    glow(c, 1450, 760, 300, GOLD, 0.4)
    figure(c, 1420, 905, 1.3, "walk", "calm")
    nightstand(c, 520, 760)
    clock(c, 520, 712, 40, "3:40")
    return surf


def s10_silence():
    surf, c = new_canvas(110)
    room(c)
    glow(c, 960, 700, 380, GOLD, 0.45)
    rug(c, 960, 960, 400, 80)
    figure(c, 960, 945, 1.4, "kneel_dua", "calm")
    phone(c, 1250, 935, 70, 120, angle=1.4, face_down=True)
    for (x, y, k) in [(420, 260, "bell"), (620, 160, "chat"), (1300, 170, "heart"), (1520, 280, "play")]:
        notif(c, x, y, 1.0, k, crossed=True, alpha=0.55)
    return surf


def s11_honest_heart():
    surf, c = new_canvas(111)
    background(c)
    stars(c, 60, (0, 0, 1920, 500))
    ground(c, 900)
    figure(c, 960, 905, 1.6, "hold_front", "calm")
    hx, hy = 960, 905 - 140 * 1.6
    glow(c, hx, hy, 260, (1, 0.55, 0.45), 0.55)
    heart(c, hx, hy, 1.2)
    # слова-волны идут вверх
    for i in range(4):
        r = 110 + i * 70
        c.set_source_rgba(1, 0.88, 0.6, 0.55 - i * 0.12)
        c.set_line_width(4)
        c.arc(hx, hy - 60, r, math.radians(230), math.radians(310))
        c.stroke()
    return surf


def s12_windows():
    surf, c = new_canvas(112)
    background(c)
    stars(c, 70, (0, 0, 1920, 360))
    moon(c, 1700, 140, 44)
    lit_sets = [(1, 6), (4,), (0, 7, 9), (2, 10), (5,), (3, 8)]
    for i, (x, w, h) in enumerate([(60, 280, 640), (380, 260, 560), (680, 300, 700), (1020, 280, 600),
                                   (1340, 260, 520), (1640, 280, 660)]):
        building(c, x, w, h, lit=lit_sets[i])
    ground(c, 900, color=(0.04, 0.08, 0.1))
    return surf


def s13_rows():
    surf, c = new_canvas(113)
    background(c, top=(0.05, 0.11, 0.15))
    stars(c, 60, (0, 0, 1920, 450))
    glow(c, 960, 600, 800, GOLD, 0.3)
    ground(c, 900)
    for i, x in enumerate([360, 600, 840, 1080, 1320, 1560]):
        rug(c, x, 925, 170, 40)
        glow(c, x, 800, 150, GOLD, 0.5 if i == 3 else 0.22)
        figure(c, x, 910, 0.85, "kneel_dua", "calm")
    return surf


def s14_hands_sparks():
    surf, c = new_canvas(114)
    background(c)
    stars(c, 90, (0, 0, 1920, 700))
    moon(c, 1500, 160, 46)
    ground(c, 900)
    rug(c, 900, 960, 400, 80)
    figure(c, 900, 945, 1.6, "kneel_dua", "up")
    sparks_up(c, 900 + 70 * 1.6, 945 - 170 * 1.6, h=620, spread=60, n=140)
    return surf


def s15_three_answers():
    surf, c = new_canvas(115)
    background(c)
    stars(c, 60, (0, 0, 1920, 400))
    ground(c, 900)
    figure(c, 960, 905, 1.2, "kneel_dua", "calm")
    sparks_up(c, 1040, 700, h=200, spread=40, n=50)
    # три светящихся пути
    for tx, ty in [(420, 330), (960, 220), (1500, 330)]:
        pencil(c, [(1000, 640), ((1000 + tx) / 2, 420), (tx, ty + 90)], lw=5, color=GOLD, alpha=0.7)
        glow(c, tx, ty, 170, GOLD, 0.45)
    # 1 — подарок сейчас
    box(c, 360, 270, 120, 100, None, color=(0.75, 0.25, 0.22))
    c.set_source_rgb(*GOLD); c.set_line_width(8)
    c.move_to(420, 270); c.line_to(420, 370); c.stroke()
    c.move_to(360, 320); c.line_to(480, 320); c.stroke()
    # 2 — сокровище в облаках (Вечная жизнь)
    cloud(c, 960, 260, 1.1, rain=False, dark=False)
    fill_shape(c, [(900, 200), (1020, 200), (1020, 270), (900, 270)], (0.55, 0.35, 0.18), outline=INK, lw=4, smooth=False)
    fill_shape(c, [(900, 200), (910, 160), (1010, 160), (1020, 200)], (0.6, 0.4, 0.2), outline=INK, lw=4, smooth=False)
    glow(c, 960, 190, 90, (1, 0.9, 0.5), 0.8)
    # 3 — щит отводит беду
    sx, sy = 1500, 320
    c.move_to(sx - 60, sy - 70); c.line_to(sx + 60, sy - 70)
    c.curve_to(sx + 60, sy + 20, sx + 30, sy + 60, sx, sy + 85)
    c.curve_to(sx - 30, sy + 60, sx - 60, sy + 20, sx - 60, sy - 70)
    c.set_source_rgb(0.85, 0.7, 0.35); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    rock = circle_pts(1620, 170, 40, 10, 0.25)
    fill_shape(c, rock, (0.35, 0.35, 0.35), outline=INK, lw=3)
    pencil(c, [(1590, 220), (1560, 250)], lw=3, color=CHALK, alpha=0.6, passes=1)
    return surf


def s16_sleep_early():
    surf, c = new_canvas(116)
    room(c)
    window(c, 1480, 330, 260, 360)
    bed(c, 420, 700, 600, no_blanket=True)
    figure(c, 726, 702, 1.15, "lie", "calm")
    blanket_cover(c, 530, 1000, 625, 700)
    nightstand(c, 1180, 760)
    clock(c, 1180, 712, 40, "22:00")
    # «z-z-z»
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for i, (x, y, sz) in enumerate([(500, 580, 34), (540, 530, 44), (590, 470, 56)]):
        c.set_font_size(sz)
        c.move_to(x, y)
        c.set_source_rgba(*CHALK, 0.8)
        c.show_text("z")
    return surf


def s17_wudu():
    surf, c = new_canvas(117)
    room(c)
    glow(c, 1060, 560, 420, (0.6, 0.85, 1.0), 0.22)
    sink(c, 1060, 770)
    water_stream(c, 1000, 680, 735)
    figure(c, 880, 905, 1.4, "wash", "calm")
    water_stream(c, 1000, 745, 790)
    return surf


def s18_two_rakats():
    surf, c = new_canvas(118)
    room(c)
    window(c, 1450, 330, 260, 360)
    rug(c, 900, 960, 300, 90)
    window_light(c, 1450, 330, 260, 360, land_x=930, alpha=0.7, color=(0.85, 0.9, 1.0), depth=0.1)
    glow(c, 900, 760, 300, GOLD, 0.35)
    figure(c, 900, 945, 1.45, "pray_stand", "calm")
    quran_stand(c, 560, 930, 1.1)
    return surf


def s19_window_sky():
    surf, c = new_canvas(119)
    room(c)
    window(c, 1100, 380, 520, 600)
    window_light(c, 1100, 380, 520, 600, land_x=860, alpha=0.7)
    figure(c, 760, 905, 1.45, "look_up", "up", flip=False)
    return surf


def s20_dawn():
    surf, c = new_canvas(120)
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.08, 0.14, 0.24)
    g.add_color_stop_rgb(0.55, 0.30, 0.30, 0.38)
    g.add_color_stop_rgb(0.85, 0.85, 0.55, 0.38)
    c.set_source(g)
    c.paint()
    stars(c, 40, (0, 0, 1920, 300))
    glow(c, 960, 900, 900, GOLD, 0.6)
    glow(c, 960, 900, 320, (1, 0.95, 0.75), 0.8)
    c.save()
    c.push_group()
    moon(c, 1500, 180, 40)
    c.pop_group_to_source()
    c.paint_with_alpha(0.5)
    c.restore()
    birds(c, [(700, 330, 1.3), (790, 290, 1.0), (620, 300, 0.9)])
    ground(c, 900, color=(0.10, 0.11, 0.11), hill=(960, 400, 60))
    mosque(c, 1500, 880, 0.7, color=(0.10, 0.10, 0.12))
    figure(c, 960, 850, 1.3, "proud", "smile")
    return surf


SCENES = [s01_city, s02_wake, s03_beam_house, s04_question, s05_every_night, s06_closest, s07_day_rush,
          s08_alone, s09_rise_from_bed, s10_silence, s11_honest_heart, s12_windows, s13_rows,
          s14_hands_sparks, s15_three_answers, s16_sleep_early, s17_wudu, s18_two_rakats,
          s19_window_sky, s20_dawn]

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    only = {int(a) for a in sys.argv[1:]}
    for i, fn in enumerate(SCENES, 1):
        if only and i not in only:
            continue
        arr = to_numpy(fn())
        Image.fromarray(arr).save(OUT / f"scene_{i:02d}.png")
        Image.fromarray(arr).resize((640, 360), Image.LANCZOS).save(OUT / f"preview_{i:02d}.jpg", quality=85)
        print("ok", i, flush=True)

"""22 сцены к ролику «Почему ты чувствуешь пустоту, даже когда у тебя всё есть?»

Сцены 8, 11, 18, 21 — анимированные: здесь рисуется только фон,
персонаж двигается в animated.py.
Запуск: python3 v3_emptiness/scenes_empty.py [номера]
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "v2_night"))

import cairo  # noqa: E402
from PIL import Image  # noqa: E402

from draw import (CHALK, CREAM, GOLD, INK, RED, background, birds, box, chest_hole, circle_pts,  # noqa: E402
                  figure, fill_shape, glow, ground, hatch, moon, mosque, new_canvas, pencil, rug, stars,
                  to_numpy, window)
from scenes_night import building, heart, phone, room, sparks_up, window_light  # noqa: E402

OUT = HERE / "scenes"
GREEN = (0.35, 0.72, 0.38)


def chest(x, y, s):
    """Где грудь у стоящего человечка (для пустоты)."""
    return x, y - 158 * s


def shelf(c, x, y, w=420):
    fill_shape(c, [(x, y), (x + w, y), (x + w, y + 16), (x, y + 16)], (0.36, 0.24, 0.14), outline=INK, lw=3, smooth=False)
    bx = x + 14
    for i in range(9):
        bw = random.uniform(18, 34)
        bh = random.uniform(60, 96)
        col = random.choice([(0.55, 0.2, 0.18), (0.2, 0.35, 0.5), (0.7, 0.55, 0.25), (0.3, 0.45, 0.3)])
        fill_shape(c, [(bx, y), (bx + bw, y), (bx + bw, y - bh), (bx, y - bh)], col, outline=INK, lw=2, smooth=False)
        bx += bw + 4
        if bx > x + w - 40:
            break


def chair(c, x, y, s=1.0, col=(0.40, 0.27, 0.16)):
    """Стул под человечка в позе sit_chair (лицом вправо). (x, y) — как у figure."""
    seat = y - 92 * s
    wood = dict(lw=9 * s, color=col, passes=1)
    pencil(c, [(x - 46 * s, seat), (x - 50 * s, seat - 135 * s)], **wood)          # спинка
    pencil(c, [(x - 50 * s, seat - 135 * s), (x - 30 * s, seat - 132 * s)], **wood)
    fill_shape(c, [(x - 52 * s, seat), (x + 46 * s, seat), (x + 46 * s, seat + 12 * s), (x - 52 * s, seat + 12 * s)],
               col, outline=INK, lw=3, smooth=False)                                   # сиденье
    for lx in (x - 46 * s, x + 40 * s):                                               # ножки
        pencil(c, [(lx, seat + 12 * s), (lx + (lx - x) * 0.06, y)], **wood)


def table(c, x, y, w=260):
    fill_shape(c, [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + 18), (x - w / 2, y + 18)], (0.42, 0.28, 0.16),
               outline=INK, lw=3, smooth=False)
    for lx in (x - w / 2 + 16, x + w / 2 - 16):
        pencil(c, [(lx, y + 18), (lx, 900)], lw=8, color=(0.35, 0.22, 0.12), passes=1)


def plate(c, x, y):
    c.save(); c.translate(x, y); c.scale(1, 0.3)
    c.arc(0, 0, 50, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.92, 0.92, 0.9); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    for dx, col in ((-14, (0.85, 0.45, 0.2)), (12, (0.4, 0.65, 0.3))):
        c.arc(x + dx, y - 8, 14, math.pi, 2 * math.pi); c.set_source_rgb(*col); c.fill()


def check(c, x, y, s=1.0):
    pencil(c, [(x - 18 * s, y), (x - 4 * s, y + 16 * s), (x + 24 * s, y - 20 * s)], lw=8 * s, color=GREEN, passes=1)


def cross(c, x, y, s=1.0):
    c.set_source_rgba(*RED, 0.95); c.set_line_width(8 * s)
    c.move_to(x - 22 * s, y - 22 * s); c.line_to(x + 22 * s, y + 22 * s)
    c.move_to(x + 22 * s, y - 22 * s); c.line_to(x - 22 * s, y + 22 * s); c.stroke()


def car(c, x, y, s=1.0, col=(0.75, 0.25, 0.22)):
    body = [(x - 90 * s, y), (x - 90 * s, y - 34 * s), (x - 50 * s, y - 40 * s), (x - 30 * s, y - 70 * s),
            (x + 40 * s, y - 70 * s), (x + 62 * s, y - 40 * s), (x + 90 * s, y - 34 * s), (x + 90 * s, y)]
    fill_shape(c, body, col, outline=INK, lw=3.5, smooth=False)
    fill_shape(c, [(x - 22 * s, y - 64 * s), (x + 34 * s, y - 64 * s), (x + 50 * s, y - 42 * s), (x - 38 * s, y - 42 * s)],
               (0.7, 0.85, 0.95), outline=INK, lw=2, smooth=False)
    for wx in (-52, 52):
        c.arc(x + wx * s, y, 18 * s, 0, 2 * math.pi); c.set_source_rgb(0.12, 0.12, 0.12); c.fill()
        c.arc(x + wx * s, y, 7 * s, 0, 2 * math.pi); c.set_source_rgb(0.7, 0.7, 0.7); c.fill()


def money(c, x, y, s=1.0):
    for i in range(3):
        fill_shape(c, [(x - 50 * s, y - i * 10 * s), (x + 50 * s, y - i * 10 * s), (x + 50 * s, y + 26 * s - i * 10 * s),
                       (x - 50 * s, y + 26 * s - i * 10 * s)], (0.55, 0.75, 0.5), outline=INK, lw=2.5, smooth=False)
    c.arc(x, y - 7 * s, 9 * s, 0, 2 * math.pi); c.set_source_rgb(0.3, 0.5, 0.3); c.fill()


def coins(c, x, y, n=6, s=1.0):
    for i in range(n):
        cx, cy = x + random.uniform(-40, 40) * s, y - i * 8 * s
        c.save(); c.translate(cx, cy); c.scale(1, 0.4); c.arc(0, 0, 22 * s, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*GOLD); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2); c.stroke()


def house(c, x, base, w, h, col=(0.16, 0.2, 0.22), lit=True, roof=(0.32, 0.18, 0.14)):
    fill_shape(c, [(x - w / 2, base), (x - w / 2, base - h), (x + w / 2, base - h), (x + w / 2, base)], col,
               outline=INK, lw=4, smooth=False)
    fill_shape(c, [(x - w / 2 - 30, base - h + 4), (x, base - h - w * 0.45), (x + w / 2 + 30, base - h + 4)], roof,
               outline=INK, lw=4, smooth=False)
    if lit:
        glow(c, x, base - h * 0.55, w * 0.5, GOLD, 0.6)
        c.rectangle(x - w * 0.15, base - h * 0.7, w * 0.3, h * 0.3)
        c.set_source_rgb(1, 0.83, 0.5); c.fill()


def notebook(c, x, y, w, h, lines=(), title=None):
    fill_shape(c, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], (0.97, 0.94, 0.85), outline=INK, lw=4, smooth=False)
    c.set_source_rgba(0.6, 0.7, 0.85, 0.5); c.set_line_width(1.5)
    for i in range(1, int(h // 46)):
        c.move_to(x + 16, y + i * 46); c.line_to(x + w - 16, y + i * 46); c.stroke()
    c.select_font_face("Neucha", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_source_rgb(0.15, 0.15, 0.2)
    if title:
        c.set_font_size(36); c.move_to(x + 24, y + 40); c.show_text(title)
    for i, t in enumerate(lines):
        c.set_font_size(32); c.move_to(x + 60, y + 40 + (i + 1) * 46); c.show_text(t)


def tasbih(c, x, y, r=46):
    for i in range(24):
        a = 2 * math.pi * i / 24
        c.arc(x + r * math.cos(a), y + r * 1.25 * math.sin(a), 6, 0, 2 * math.pi)
        c.set_source_rgb(0.45, 0.25, 0.15); c.fill()
    pencil(c, [(x, y + r * 1.25), (x, y + r * 1.25 + 34)], lw=3, color=(0.45, 0.25, 0.15), passes=1)


def cup(c, x, y):
    fill_shape(c, [(x - 26, y - 50), (x + 26, y - 50), (x + 20, y), (x - 20, y)], (0.9, 0.88, 0.84), outline=INK, lw=3,
               smooth=False)
    c.arc(x + 30, y - 28, 12, -math.pi / 2, math.pi / 2); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    for dx in (-8, 8):
        pencil(c, [(x + dx, y - 60), (x + dx + 6, y - 80), (x + dx - 2, y - 100)], lw=2.5, color=CHALK, alpha=0.6, passes=1)


def road(c, vanish=(1500, 760), y=1080, w0=900):
    c.move_to(960 - w0 / 2, y); c.line_to(vanish[0] - 6, vanish[1]); c.line_to(vanish[0] + 6, vanish[1])
    c.line_to(960 + w0 / 2, y); c.close_path()
    c.set_source_rgb(0.20, 0.19, 0.18); c.fill()
    for i in range(8):
        t0, t1 = i / 8, i / 8 + 0.05
        def pt(t):
            return (960 + (vanish[0] - 960) * t, y + (vanish[1] - y) * t)
        a, b = pt(t0), pt(t1)
        c.set_source_rgba(0.9, 0.85, 0.7, 0.7); c.set_line_width(10 * (1 - t0) + 2)
        c.move_to(*a); c.line_to(*b); c.stroke()


# ------------------------------------------------------------------ сцены
def s01_cozy_room():
    surf, c = new_canvas(201)
    room(c)
    window(c, 1500, 330, 240, 330)
    shelf(c, 220, 380)
    shelf(c, 220, 560, 360)
    table(c, 1000, 760)
    plate(c, 960, 752)
    cup(c, 1070, 756)
    phone(c, 1120, 745, 36, 64, angle=1.2)
    glow(c, 760, 560, 260, GOLD, 0.35)
    c.arc(760, 380, 40, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.55); c.fill()  # лампа
    pencil(c, [(760, 420), (760, 640)], lw=5, color=INK, passes=1)
    fill_shape(c, [(700, 600), (762, 600), (772, 900), (700, 900)], (0.40, 0.30, 0.22), outline=INK, lw=3, smooth=False)
    fill_shape(c, [(740, 792), (900, 792), (900, 900), (740, 900)], (0.45, 0.33, 0.24), outline=INK, lw=3, smooth=False)
    figure(c, 830, 905, 1.25, "sit_chair", "calm")
    return surf


def s02_dreams_done():
    surf, c = new_canvas(202)
    background(c)
    stars(c, 40, (0, 0, 1920, 300))
    ground(c, 900)
    notebook(c, 820, 170, 640, 560, title="Мечты год назад:")
    car(c, 980, 390, 0.6)
    house(c, 980, 520, 90, 70)
    phone(c, 980, 610, 40, 70)
    for y in (360, 500, 615):
        check(c, 1300, y, 1.4)
    figure(c, 520, 905, 1.4, "stand", "calm")
    return surf


def s03_evening_void():
    surf, c = new_canvas(203)
    room(c)
    c.set_source_rgba(0, 0, 0, 0.35); c.paint()
    window(c, 1450, 330, 240, 330)
    window_light(c, 1450, 330, 240, 330, land_x=1150, alpha=0.4, color=(0.8, 0.88, 1.0))
    shelf(c, 220, 400)
    fill_shape(c, [(780, 780), (1140, 780), (1140, 900), (780, 900)], (0.25, 0.32, 0.42), outline=INK, lw=3, smooth=False)
    figure(c, 900, 905, 1.35, "sit_chair", "sad")
    chest_hole(c, 900 - 4, 905 - 150 * 1.35, 30)
    return surf


def s04_filling_with_things():
    surf, c = new_canvas(204)
    background(c)
    stars(c, 40, (0, 0, 1920, 400))
    ground(c, 900)
    x, y, s = 960, 905, 1.6
    figure(c, x, y, s, "stand", "tired")
    hx, hy = chest(x, y, s)
    chest_hole(c, hx, hy, 46)
    # вещи летят в пустоту и исчезают
    items = [(330, 300, 1.0), (560, 220, 0.8), (1500, 260, 0.9), (1650, 420, 0.8)]
    for (ix, iy, sc) in items:
        pencil(c, [(ix, iy + 40), ((ix + hx) / 2, min(iy, hy) - 120), (hx, hy)], lw=3, color=CHALK, alpha=0.35)
    box(c, 260, 230, 140, 120, None, color=(0.65, 0.5, 0.3))
    car(c, 600, 270, 1.0)
    money(c, 1500, 270, 1.5)
    phone(c, 1660, 430, 80, 140, angle=0.4)
    for k, a in enumerate((0.6, 0.35, 0.15)):
        sx = hx - 140 + k * 50
        sy = hy - 150 + k * 50
        fill_shape(c, [(sx - 16, sy - 14), (sx + 16, sy - 14), (sx + 16, sy + 14), (sx - 16, sy + 14)], (0.65, 0.5, 0.3),
                   alpha=a, outline=None, smooth=False)
    return surf


def s05_feed():
    surf, c = new_canvas(205)
    room(c)
    c.set_source_rgba(0, 0, 0, 0.5); c.paint()
    x, y, s = 900, 905, 1.45
    glow(c, 1010, 680, 320, (0.5, 0.75, 1.0), 0.45)
    chair(c, x, y, s)
    figure(c, x, y, s, "sit_chair", "tired")
    phone(c, x + 66 * s, y - 132 * s, 44, 80, angle=-0.25)
    # бесконечная лента «окошек»
    for i in range(6):
        fx = 1260 + (i % 2) * 190
        fy = 160 + i * 110
        fill_shape(c, [(fx, fy), (fx + 160, fy), (fx + 160, fy + 90), (fx, fy + 90)], (0.75, 0.82, 0.9), alpha=0.5 - i * 0.05,
                   outline=CHALK, lw=2, smooth=False)
        c.arc(fx + 30, fy + 30, 12, 0, 2 * math.pi); c.set_source_rgba(*RED, 0.6); c.fill()
    return surf


def s06_spike():
    surf, c = new_canvas(206)
    background(c)
    stars(c, 40, (0, 0, 1920, 300))
    ground(c, 900)
    # оси
    pencil(c, [(700, 820), (700, 220)], lw=5, color=CHALK, alpha=0.8)
    pencil(c, [(700, 820), (1720, 820)], lw=5, color=CHALK, alpha=0.8)
    pts = [(700, 640), (850, 640), (930, 300), (1010, 620), (1150, 660), (1230, 330), (1300, 680), (1450, 720),
           (1520, 360), (1590, 740), (1720, 770)]
    pencil(c, pts, lw=7, color=GOLD, passes=2)
    for px, py in ((930, 300), (1230, 330), (1520, 360)):
        box(c, px - 25, py - 70, 50, 42, None, color=(0.75, 0.25, 0.22))
    figure(c, 450, 905, 1.35, "stand", "tired")
    chest_hole(c, *chest(450, 905, 1.35), 30)
    return surf


def s07_wrong_shape():
    surf, c = new_canvas(207)
    background(c)
    stars(c, 50, (0, 0, 1920, 400))
    ground(c, 900)
    # большая пустота в форме сердца
    cx, cy = 960, 470
    c.move_to(cx, cy + 200)
    c.curve_to(cx - 260, cy + 40, cx - 200, cy - 230, cx, cy - 100)
    c.curve_to(cx + 200, cy - 230, cx + 260, cy + 40, cx, cy + 200)
    c.set_source_rgb(0.02, 0.02, 0.03); c.fill_preserve()
    c.set_source_rgb(*CHALK); c.set_line_width(5); c.set_dash([18, 12]); c.stroke(); c.set_dash([])
    for (ix, iy, fn) in ((420, 330, "car"), (480, 640, "money"), (1460, 320, "phone"), (1480, 640, "box")):
        if fn == "car":
            car(c, ix, iy, 0.8)
        elif fn == "money":
            money(c, ix, iy, 1.2)
        elif fn == "phone":
            phone(c, ix, iy, 60, 110)
        else:
            box(c, ix - 55, iy - 50, 110, 90, None, color=(0.65, 0.5, 0.3))
        cross(c, ix + 80, iy - 60, 1.1)
    figure(c, 960, 905, 1.0, "stand", "tired")
    return surf


def s08_bg_dua_room():
    """Фон для анимации 8: комната, окно, свет, коврик (человечек — в animated.py)."""
    surf, c = new_canvas(208)
    room(c)
    window(c, 960, 330, 300, 400)
    rug(c, 960, 960, 420, 80)
    window_light(c, 960, 330, 300, 400, land_x=960, alpha=0.75, depth=0.09)
    return surf


def s09_mood_cycle():
    surf, c = new_canvas(209)
    background(c)
    stars(c, 40, (0, 0, 1920, 300))
    ground(c, 900)
    figure(c, 420, 905, 1.1, "hold_front", "smile")
    box(c, 420 - 36, 905 - 126 * 1.1 - 30, 72, 56, None, color=(0.75, 0.25, 0.22))
    figure(c, 960, 905, 1.1, "stand", "calm")
    figure(c, 1500, 905, 1.1, "give", "tired")
    phone(c, 1500 + 100 * 1.1 + 30, 905 - 160 * 1.1, 40, 70, angle=0.2)
    for x0, x1 in ((560, 820), (1100, 1360)):
        pencil(c, [(x0, 640), ((x0 + x1) / 2, 600), (x1, 640)], lw=6, color=CHALK, alpha=0.7)
        pencil(c, [(x1 - 24, 622), (x1, 640), (x1 - 26, 660)], lw=6, color=CHALK, alpha=0.7)
    pencil(c, [(1500, 520), (960, 380), (420, 520)], lw=4, color=GOLD, alpha=0.6)
    pencil(c, [(440, 494), (420, 520), (452, 528)], lw=4, color=GOLD, alpha=0.6)
    return surf


def s10_valleys():
    surf, c = new_canvas(210)
    background(c, top=(0.07, 0.12, 0.17))
    stars(c, 50, (0, 0, 1920, 400))
    moon(c, 1700, 150, 44)
    ground(c, 900)
    for vx in (380, 820):
        pts = [(vx - 230, 900), (vx - 110, 700), (vx, 640), (vx + 120, 700), (vx + 230, 900)]
        fill_shape(c, pts, (0.95, 0.75, 0.35), outline=(0.5, 0.35, 0.1), lw=4)
        glow(c, vx, 760, 260, GOLD, 0.35)
        coins(c, vx, 880, 5, 1.2)
    pts = [(1480 - 230, 900), (1480 - 110, 700), (1480, 640), (1480 + 120, 700), (1480 + 230, 900)]
    c.set_dash([16, 12]); pencil(c, pts, lw=5, color=GOLD, alpha=0.7, passes=1); c.set_dash([])
    figure(c, 1150, 905, 1.25, "look_up", "up")
    chest_hole(c, *chest(1150, 905, 1.25), 26)
    return surf


def s11_bg_treadmill():
    surf, c = new_canvas(211)
    room(c)
    shelf(c, 1400, 380, 360)
    # беговая дорожка
    fill_shape(c, [(640, 880), (1240, 880), (1260, 910), (620, 910)], (0.18, 0.18, 0.2), outline=INK, lw=4, smooth=False)
    for x in (650, 1230):
        c.arc(x, 896, 14, 0, 2 * math.pi); c.set_source_rgb(0.4, 0.4, 0.42); c.fill()
    pencil(c, [(1220, 880), (1290, 600)], lw=12, color=(0.3, 0.3, 0.33), passes=1)
    fill_shape(c, [(1260, 580), (1340, 580), (1340, 630), (1260, 630)], (0.22, 0.22, 0.25), outline=INK, lw=3, smooth=False)
    c.set_source_rgb(0.5, 0.95, 0.7)
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(22); c.move_to(1268, 614); c.show_text("∞ км")
    return surf


def s12_scale():
    surf, c = new_canvas(212)
    background(c)
    stars(c, 60, (0, 0, 1920, 450))
    ground(c, 900)
    pencil(c, [(960, 880), (960, 320)], lw=14, color=(0.55, 0.42, 0.25), passes=1)
    fill_shape(c, [(880, 900), (1040, 900), (1000, 870), (920, 870)], (0.55, 0.42, 0.25), outline=INK, lw=3, smooth=False)
    ang = math.radians(14)  # чаша с сердцем (справа) ниже
    L = 420
    lx, ly = 960 - L * math.cos(ang), 330 - L * math.sin(ang)
    rx, ry = 960 + L * math.cos(ang), 330 + L * math.sin(ang)
    pencil(c, [(lx, ly), (rx, ry)], lw=10, color=(0.55, 0.42, 0.25), passes=1)
    for px, py in ((lx, ly), (rx, ry)):
        pencil(c, [(px, py), (px - 90, py + 150)], lw=2.5, color=CHALK, alpha=0.8, passes=1)
        pencil(c, [(px, py), (px + 90, py + 150)], lw=2.5, color=CHALK, alpha=0.8, passes=1)
        c.move_to(px - 110, py + 150); c.curve_to(px - 90, py + 200, px + 90, py + 200, px + 110, py + 150)
        c.close_path(); c.set_source_rgb(0.65, 0.5, 0.3); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    for i, dx in enumerate((-60, 0, 60)):
        bx, by = lx + dx, ly + 110 - (i == 1) * 30
        circ = circle_pts(bx, by, 38, 14, 0.08)
        fill_shape(c, circ, (0.6, 0.45, 0.25), outline=INK, lw=3)
        c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(34); c.set_source_rgb(*GOLD); c.move_to(bx - 11, by + 12); c.show_text("$")
    glow(c, rx, ry + 110, 200, (1, 0.6, 0.5), 0.6)
    heart(c, rx, ry + 112, 1.7)
    return surf


def s13_two_houses():
    surf, c = new_canvas(213)
    background(c)
    stars(c, 60, (0, 0, 1920, 400))
    moon(c, 300, 150, 40)
    ground(c, 900)
    pencil(c, [(960, 60), (955, 1040)], lw=4, color=CHALK, alpha=0.4)
    house(c, 480, 900, 260, 200)
    figure(c, 680, 905, 1.1, "stand", "smile", aura=True)
    # особняк
    fill_shape(c, [(1150, 900), (1150, 520), (1750, 520), (1750, 900)], (0.18, 0.2, 0.24), outline=INK, lw=4, smooth=False)
    fill_shape(c, [(1120, 524), (1450, 380), (1780, 524)], (0.25, 0.2, 0.22), outline=INK, lw=4, smooth=False)
    for i in range(3):
        for j in range(2):
            wx, wy = 1210 + i * 180, 580 + j * 140
            c.rectangle(wx, wy, 100, 90); c.set_source_rgb(0.95, 0.85, 0.6); c.fill()
    # мечущаяся тень в окне
    for k, a in enumerate((0.8, 0.45, 0.2)):
        c.set_source_rgba(0.05, 0.05, 0.08, a)
        c.arc(1440 + k * 26, 610, 16, 0, 2 * math.pi); c.fill()
        c.rectangle(1434 + k * 26, 626, 12, 40); c.fill()
    coins(c, 1700, 890, 4, 1.0)
    car(c, 1900, 890, 0.6)
    return surf


def s14_walls_closing():
    surf, c = new_canvas(214)
    room(c)
    window(c, 1600, 300, 220, 300)
    # стены сжимаются
    for d in (-1, 1):
        x0 = 960 + d * 520
        fill_shape(c, [(x0, 120), (x0 + d * 600, 0), (x0 + d * 600, 1080), (x0, 960)], (0.04, 0.07, 0.09),
                   alpha=0.85, outline=CHALK, lw=3, smooth=False)
        for yy in (360, 620):
            ax = 960 + d * 380
            pencil(c, [(ax + d * 90, yy), (ax, yy)], lw=7, color=RED, alpha=0.9, passes=1)
            pencil(c, [(ax + d * 26, yy - 22), (ax, yy), (ax + d * 26, yy + 22)], lw=7, color=RED, alpha=0.9, passes=1)
    figure(c, 960, 905, 1.35, "sit_hug", "sad")
    chest_hole(c, 960 + 6, 905 - 110 * 1.35, 24)
    return surf


def s15_glass_jar():
    surf, c = new_canvas(215)
    background(c)
    stars(c, 40, (0, 0, 1920, 300))
    ground(c, 900)
    for x, f in ((300, "smile"), (470, "smile"), (650, "calm"), (1270, "smile"), (1450, "smile"), (1630, "calm")):
        figure(c, x, 905, 0.95, random.choice(["stand", "hold_front", "give"]), f)
    figure(c, 960, 905, 1.1, "stand", "sad")
    chest_hole(c, *chest(960, 905, 1.1), 22)
    # стеклянная банка вокруг
    c.set_source_rgba(0.75, 0.9, 1.0, 0.12)
    c.rectangle(810, 520, 300, 390); c.fill()
    pencil(c, [(810, 910), (810, 540), (840, 510), (1080, 510), (1110, 540), (1110, 910)], lw=5, color=(0.75, 0.9, 1.0),
           alpha=0.8, passes=2)
    for x in (850, 870):
        pencil(c, [(x, 560), (x, 860)], lw=4, color=(1, 1, 1), alpha=0.35, passes=1)
    return surf


def s16_night_sky():
    surf, c = new_canvas(216)
    background(c, top=(0.03, 0.06, 0.14), bottom=(0.03, 0.07, 0.10))
    stars(c, 320, (0, 0, 1920, 820))
    # млечный путь
    for _ in range(900):
        t = random.random()
        x = 200 + 1500 * t + random.gauss(0, 60)
        y = 650 - 520 * t + random.gauss(0, 60)
        c.set_source_rgba(0.9, 0.9, 1.0, random.uniform(0.05, 0.3))
        c.arc(x, y, random.uniform(0.6, 1.6), 0, 2 * math.pi); c.fill()
    moon(c, 1600, 180, 46)
    ground(c, 900, hill=(960, 320, 70))
    figure(c, 960, 835, 1.0, "look_up", "up")
    return surf


def s17_compass():
    surf, c = new_canvas(217)
    background(c)
    stars(c, 80, (0, 0, 1920, 500))
    glow(c, 960, 60, 500, GOLD, 0.5)
    ground(c, 900)
    figure(c, 700, 905, 1.3, "look_up", "up")
    # большой компас
    cx, cy, r = 1250, 560, 190
    c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgb(0.75, 0.6, 0.35); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.arc(cx, cy, r - 24, 0, 2 * math.pi); c.set_source_rgb(0.97, 0.94, 0.86); c.fill()
    for k in range(16):
        a = 2 * math.pi * k / 16
        r0 = r - 40 if k % 4 == 0 else r - 32
        c.move_to(cx + r0 * math.cos(a), cy + r0 * math.sin(a))
        c.line_to(cx + (r - 26) * math.cos(a), cy + (r - 26) * math.sin(a))
        c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    c.move_to(cx, cy - 140); c.line_to(cx - 22, cy); c.line_to(cx + 22, cy); c.close_path()
    c.set_source_rgb(*RED); c.fill()
    c.move_to(cx, cy + 140); c.line_to(cx - 22, cy); c.line_to(cx + 22, cy); c.close_path()
    c.set_source_rgb(0.3, 0.3, 0.35); c.fill()
    c.arc(cx, cy, 12, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
    pencil(c, [(cx, cy - r - 20), (cx - 10, 240), (960, 80)], lw=4, color=GOLD, alpha=0.7)
    return surf


def s18_bg_road_dawn():
    surf, c = new_canvas(218)
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.09, 0.14, 0.25)
    g.add_color_stop_rgb(0.5, 0.35, 0.32, 0.40)
    g.add_color_stop_rgb(0.72, 0.9, 0.6, 0.4)
    c.set_source(g); c.paint()
    stars(c, 30, (0, 0, 1920, 260))
    glow(c, 1500, 760, 800, GOLD, 0.65)
    glow(c, 1500, 760, 260, (1, 0.95, 0.75), 0.85)
    birds(c, [(1300, 380, 1.3), (1390, 340, 1.0), (1220, 360, 0.9)])
    ground(c, 760, color=(0.14, 0.14, 0.13))
    mosque(c, 1700, 760, 0.55, color=(0.12, 0.11, 0.13))
    road(c, vanish=(1500, 760), y=1080, w0=1300)
    return surf


def s19_morning_dhikr():
    surf, c = new_canvas(219)
    room(c)
    window(c, 1450, 330, 280, 360)
    window_light(c, 1450, 330, 280, 360, land_x=1050, alpha=0.7, color=(1.0, 0.85, 0.6))
    table(c, 1050, 760, 300)
    cup(c, 1120, 756)
    chair(c, 850, 905, 1.3)
    figure(c, 850, 905, 1.3, "sit_chair", "peace")
    tasbih(c, 850 + 66 * 1.3, 905 - 120 * 1.3, 32)
    return surf


def s20_slow_prayer():
    surf, c = new_canvas(220)
    room(c)
    window(c, 1300, 330, 280, 380)
    rug(c, 960, 960, 320, 90)
    window_light(c, 1300, 330, 280, 380, land_x=980, alpha=0.75, color=(1.0, 0.86, 0.62), depth=0.1)
    figure(c, 960, 945, 1.5, "pray_stand", "calm")
    chest_hole(c, 960, 945 - 150 * 1.5, 26, fill=0.55)
    return surf


def s21_bg_street():
    surf, c = new_canvas(221)
    background(c, top=(0.35, 0.45, 0.5), bottom=(0.25, 0.3, 0.32))
    glow(c, 1600, 200, 420, (1, 0.9, 0.6), 0.5)
    for x, w, h in ((0, 260, 520), (290, 220, 420), (1400, 260, 560), (1690, 230, 460)):
        building(c, x, w, h, lit=(), color=(0.32, 0.36, 0.38))
    ground(c, 900, color=(0.28, 0.29, 0.29))
    for x in range(-40, 1960, 160):
        pencil(c, [(x, 960), (x + 80, 960)], lw=5, color=CHALK, alpha=0.4, passes=1)
    return surf


def s22_gratitude_notebook():
    surf, c = new_canvas(222)
    room(c)
    glow(c, 640, 560, 300, GOLD, 0.45)
    c.arc(640, 420, 34, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.55); c.fill()
    pencil(c, [(640, 450), (640, 700)], lw=5, color=INK, passes=1)
    table(c, 760, 740, 420)
    fill_shape(c, [(700, 712), (860, 712), (870, 740), (690, 740)], (0.97, 0.94, 0.85), outline=INK, lw=2.5, smooth=False)
    chair(c, 560, 905, 1.3)
    figure(c, 560, 905, 1.3, "sit_chair", "peace")
    chest_hole(c, 560, 905 - 150 * 1.3, 26, fill=1.0)
    notebook(c, 1080, 200, 560, 420, title="Альхамдулиллях за…",
             lines=("1. маму", "2. утреннюю молитву", "3. чай с другом"))
    for i in range(3):
        check(c, 1110, 284 + i * 46, 0.8)
    return surf


SCENES = [s01_cozy_room, s02_dreams_done, s03_evening_void, s04_filling_with_things, s05_feed, s06_spike,
          s07_wrong_shape, s08_bg_dua_room, s09_mood_cycle, s10_valleys, s11_bg_treadmill, s12_scale,
          s13_two_houses, s14_walls_closing, s15_glass_jar, s16_night_sky, s17_compass, s18_bg_road_dawn,
          s19_morning_dhikr, s20_slow_prayer, s21_bg_street, s22_gratitude_notebook]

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

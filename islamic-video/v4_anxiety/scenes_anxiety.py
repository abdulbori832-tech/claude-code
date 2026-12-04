"""40 сцен к ролику «Тревога за будущее: что делать, когда ты боишься завтрашнего дня».

Анимированные (здесь только фон, персонаж/движение — в animated.py): 3, 11, 13, 16, 25, 29, 37, 39.
Сцены из прошлых роликов копируются (REUSE). Пророков не изображаем — только символы.
Запуск: python3 v4_anxiety/scenes_anxiety.py [номера]
"""
import math
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
for p in (ROOT, ROOT / "v2_night", ROOT / "v3_emptiness"):
    sys.path.insert(0, str(p))

import cairo  # noqa: E402
from PIL import Image  # noqa: E402

from draw import (CHALK, CREAM, GOLD, INK, RED, background, birds, box, chest_hole, circle_pts, cloud,  # noqa: E402
                  figure, fill_shape, glow, ground, hatch, moon, mosque, new_canvas, pencil, rug, stars, to_numpy,
                  window)
from scenes_empty import chair, check, coins, cross, money, notebook, table  # noqa: E402
from scenes_night import bed, blanket_cover, clock, nightstand, phone, room, window_light  # noqa: E402

OUT = HERE / "scenes"

# сцены, взятые из прошлых роликов: номер → файл
REUSE = {
    4: ROOT / "v2_night/scenes/scene_12.png",     # дома с редкими светящимися окнами
    5: ROOT / "scenes/scene_03.png",              # луч света над человечком
    6: ROOT / "v2_night/scenes/scene_14.png",     # поднятые руки, искры в небо
    27: ROOT / "scenes/scene_10.png",             # выход из тоннеля к рассвету
    28: ROOT / "scenes/scene_02.png",             # человечек несёт груз проблем
    30: ROOT / "v2_night/scenes/scene_06.png",    # дуа у окна в лунном свете
    31: ROOT / "v2_night/scenes/scene_20.png",    # рассвет, мечеть
    33: ROOT / "scenes/scene_06.png",             # лестница наверх
    35: ROOT / "v2_night/scenes/scene_10.png",    # телефон экраном вниз, уведомления перечёркнуты
    36: ROOT / "v2_night/scenes/scene_17.png",    # омовение у раковины
    40: ROOT / "v3_emptiness/scenes/scene_16.png",  # звёздное небо, человечек смотрит вверх
}


# ------------------------------------------------------------------ предметы
def thought(c, x, y, rx, ry, from_xy, dashed=False, fill=(0.85, 0.85, 0.82), alpha=0.95):
    """Облачко мыслей с «пузырьками» к голове."""
    pts = []
    n = 14
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + 0.12 * math.sin(i * 2.7)
        pts.append((x + rx * r * math.cos(a), y + ry * r * math.sin(a)))
    from draw import _smooth
    _smooth(c, pts, closed=True)
    c.set_source_rgba(*fill, alpha)
    c.fill_preserve()
    if dashed:
        c.set_dash([14, 10])
    c.set_source_rgb(*INK)
    c.set_line_width(4)
    c.stroke()
    c.set_dash([])
    fx, fy = from_xy
    for k, rr in enumerate((16, 11, 7)):
        t = 0.35 + k * 0.22
        bx = x + (fx - x) * t
        by = y + ry * 0.8 + (fy - y - ry * 0.8) * t
        c.arc(bx, by, rr, 0, 2 * math.pi)
        c.set_source_rgba(*fill, alpha)
        c.fill_preserve()
        c.set_source_rgb(*INK)
        c.set_line_width(3)
        c.stroke()


def icon(c, kind, x, y, s=1.0):
    c.set_line_width(4 * s)
    if kind == "briefcase":
        fill_shape(c, [(x - 40 * s, y - 24 * s), (x + 40 * s, y - 24 * s), (x + 40 * s, y + 30 * s), (x - 40 * s, y + 30 * s)],
                   (0.45, 0.3, 0.18), outline=INK, lw=3, smooth=False)
        c.rectangle(x - 14 * s, y - 36 * s, 28 * s, 12 * s); c.set_source_rgb(*INK); c.stroke()
    elif kind == "cross":  # медицинский крест
        c.set_source_rgb(*RED)
        c.rectangle(x - 10 * s, y - 32 * s, 20 * s, 64 * s); c.fill()
        c.rectangle(x - 32 * s, y - 10 * s, 64 * s, 20 * s); c.fill()
    elif kind == "question":
        c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(80 * s); c.set_source_rgb(*INK)
        c.move_to(x - 22 * s, y + 28 * s); c.show_text("?")
    elif kind == "coins":
        coins(c, x, y + 20 * s, 4, 1.1 * s)
    elif kind == "family":
        for dx, sc in ((-30, 0.32), (0, 0.38), (30, 0.26)):
            figure(c, x + dx * s, y + 40 * s, sc * s, "stand", "calm")
    elif kind == "storm":
        cloud(c, x, y, 0.45 * s, rain=True)


def globe(c, x, y, r):
    glow(c, x, y, r * 1.6, (0.5, 0.75, 1.0), 0.25)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source_rgb(0.25, 0.5, 0.75); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.save(); c.arc(x, y, r - 2, 0, 2 * math.pi); c.clip()
    rnd = random.Random(5)
    for _ in range(5):
        bx, by = x + rnd.uniform(-r, r) * 0.7, y + rnd.uniform(-r, r) * 0.7
        pts = circle_pts(bx, by, r * rnd.uniform(0.18, 0.32), 10, 0.35)
        fill_shape(c, pts, (0.4, 0.65, 0.35), outline=None)
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(2)
    for k in (-0.5, 0, 0.5):
        c.save(); c.translate(x, y); c.scale(abs(k) * 0.9 + 0.1, 1); c.arc(0, 0, r, 0, 2 * math.pi); c.restore(); c.stroke()
    c.restore()


def camel(c, x, y, s=1.0):
    """Верблюдица сбоку, мордой влево. (x, y) — середина между ногами на земле."""
    col = (0.78, 0.6, 0.38)
    for lx in (-70, -40, 50, 80):
        pencil(c, [(x + lx * s, y - 120 * s), (x + (lx + 4) * s, y - 60 * s), (x + lx * s, y)], lw=12 * s, color=col, passes=1)
        pencil(c, [(x + lx * s, y - 120 * s), (x + (lx + 4) * s, y - 60 * s), (x + lx * s, y)], lw=2 * s, color=INK, passes=1)
    body = circle_pts(x, y - 150 * s, 120 * s, 18, 0.03, ry=50 * s)
    fill_shape(c, body, col, outline=INK, lw=4)
    hump = circle_pts(x + 10 * s, y - 195 * s, 60 * s, 14, 0.03, ry=45 * s)
    fill_shape(c, hump, col, outline=INK, lw=4)
    fill_shape(c, body, col, outline=None)
    pencil(c, [(x - 105 * s, y - 165 * s), (x - 150 * s, y - 220 * s), (x - 165 * s, y - 280 * s)], lw=26 * s, color=col, passes=1)
    head = circle_pts(x - 185 * s, y - 290 * s, 34 * s, 12, 0.05, ry=20 * s)
    fill_shape(c, head, col, outline=INK, lw=3)
    c.arc(x - 192 * s, y - 296 * s, 4 * s, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
    pencil(c, [(x + 118 * s, y - 160 * s), (x + 140 * s, y - 110 * s)], lw=4 * s, color=INK, passes=1)
    hatch(c, body, spacing=10, alpha=0.18)


def sea_wall(c, x0, x1, top, bottom, side):
    """Стена воды (side=-1 левая, 1 правая)."""
    pts = [(x0, bottom), (x0, top + 40), (x0 + (x1 - x0) * 0.3, top), (x0 + (x1 - x0) * 0.7, top + 30), (x1, top + 10), (x1, bottom)]
    g = cairo.LinearGradient(0, top, 0, bottom)
    g.add_color_stop_rgb(0, 0.25, 0.5, 0.65)
    g.add_color_stop_rgb(1, 0.06, 0.18, 0.3)
    from draw import _smooth
    _smooth(c, pts, closed=True)
    c.set_source(g); c.fill()
    for k in range(6):
        yy = top + 60 + k * 70
        pencil(c, [(x0 + 20, yy), ((x0 + x1) / 2, yy - 16), (x1 - 20, yy)], lw=3, color=(0.8, 0.92, 1.0), alpha=0.4, passes=1)
    pencil(c, pts[1:5], lw=5, color=(0.9, 0.97, 1.0), alpha=0.8)


def flames(c, x, y, w, h, cool=False):
    rnd = random.Random(9)
    for k in range(7):
        fx = x + rnd.uniform(-w / 2, w / 2)
        fh = h * rnd.uniform(0.6, 1.0)
        fw = w * 0.22
        c.move_to(fx - fw, y)
        c.curve_to(fx - fw, y - fh * 0.5, fx - fw * 0.2, y - fh * 0.6, fx, y - fh)
        c.curve_to(fx + fw * 0.2, y - fh * 0.6, fx + fw, y - fh * 0.5, fx + fw, y)
        c.close_path()
        col = (0.55, 0.85, 1.0) if cool else (1.0, 0.55 + rnd.uniform(0, 0.25), 0.15)
        c.set_source_rgba(*col, 0.8)
        c.fill()


def flower(c, x, y, s=1.0, col=(0.95, 0.6, 0.75)):
    pencil(c, [(x, y), (x + 4 * s, y - 40 * s)], lw=4 * s, color=(0.35, 0.65, 0.3), passes=1)
    for k in range(5):
        a = 2 * math.pi * k / 5
        c.arc(x + 4 * s + 12 * s * math.cos(a), y - 46 * s + 12 * s * math.sin(a), 9 * s, 0, 2 * math.pi)
        c.set_source_rgb(*col); c.fill()
    c.arc(x + 4 * s, y - 46 * s, 7 * s, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.3); c.fill()


def quill_scroll(c, x, y):
    # свиток
    fill_shape(c, [(x - 300, y - 170), (x + 300, y - 170), (x + 300, y + 170), (x - 300, y + 170)], (0.95, 0.9, 0.78),
               outline=INK, lw=4, smooth=False)
    for k in (-1, 1):
        c.save(); c.translate(x + k * 300, y); c.scale(0.35, 1)
        c.arc(0, 0, 175, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.85, 0.78, 0.62); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    for i in range(7):
        yy = y - 120 + i * 38
        pencil(c, [(x - 240, yy), (x - 40 + random.uniform(-40, 120), yy + random.uniform(-3, 3))], lw=4,
               color=(0.25, 0.2, 0.15), alpha=0.7, passes=1)
    # поднятое перо
    glow(c, x + 240, y - 320, 160, GOLD, 0.4)
    pts = [(x + 160, y - 200), (x + 230, y - 300), (x + 300, y - 420), (x + 330, y - 440), (x + 300, y - 360), (x + 250, y - 280)]
    fill_shape(c, pts, (0.95, 0.95, 0.92), outline=INK, lw=3)
    pencil(c, [(x + 160, y - 200), (x + 320, y - 430)], lw=2.5, color=INK, passes=1)


def pie(c, x, y, r, frac, col_a=(0.35, 0.72, 0.38), col_b=(0.85, 0.27, 0.22)):
    c.move_to(x, y); c.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); c.close_path()
    c.set_source_rgb(*col_a); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.move_to(x, y); c.arc(x, y, r, -math.pi / 2 + 2 * math.pi * frac, 3 * math.pi / 2); c.close_path()
    c.set_source_rgb(*col_b); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()


def fog(c, x0, x1, y0, y1, density=40):
    rnd = random.Random(3)
    for _ in range(density):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        glow(c, x, y, rnd.uniform(80, 200), (0.75, 0.8, 0.85), 0.18)


def sack(c, x, y, s=1.0, alpha=1.0):
    pts = [(x - 60 * s, y), (x - 70 * s, y - 70 * s), (x - 30 * s, y - 120 * s), (x + 30 * s, y - 120 * s),
           (x + 70 * s, y - 70 * s), (x + 60 * s, y)]
    fill_shape(c, pts, (0.5, 0.4, 0.28), alpha=alpha, outline=INK, lw=4)
    pencil(c, [(x - 34 * s, y - 112 * s), (x + 34 * s, y - 112 * s)], lw=6 * s, color=INK, alpha=alpha, passes=1)


# ------------------------------------------------------------------ сцены
def s01_awake_bed():
    surf, c = new_canvas(401)
    room(c)
    c.set_source_rgba(0, 0, 0, 0.3); c.paint()
    window(c, 1500, 330, 240, 330)
    window_light(c, 1500, 330, 240, 330, land_x=1250, alpha=0.4, color=(0.8, 0.88, 1.0))
    bed(c, 420, 700, 600, no_blanket=True)
    figure(c, 726, 702, 1.15, "lie", "sad")
    blanket_cover(c, 530, 1000, 625, 700)
    nightstand(c, 1180, 760)
    clock(c, 1180, 712, 40, "3:07")
    return surf


def s02_thoughts():
    surf, c = new_canvas(402)
    room(c)
    c.set_source_rgba(0, 0, 0, 0.35); c.paint()
    bed(c, 420, 760, 600, no_blanket=True)
    figure(c, 726, 762, 1.15, "lie", "sad")
    blanket_cover(c, 530, 1000, 685, 760)
    hx, hy = 726 - 205 * 1.15, 762 - 42 * 1.15
    for (tx, ty, kind) in ((560, 230, "briefcase"), (900, 170, "coins"), (1240, 240, "cross"), (1520, 380, "question")):
        thought(c, tx, ty, 120, 85, (hx + 40, hy - 40))
        icon(c, kind, tx, ty, 1.0)
    return surf


def s03_bg_heartbeat():
    surf, c = new_canvas(403)
    room(c)
    c.set_source_rgba(0, 0, 0, 0.4); c.paint()
    bed(c, 420, 700, 600, no_blanket=True)
    figure(c, 726, 702, 1.15, "lie", "tired")
    blanket_cover(c, 530, 1000, 625, 700)
    return surf


def s07_future_fear():
    surf, c = new_canvas(407)
    background(c)
    stars(c, 40, (0, 0, 1920, 300))
    ground(c, 900)
    figure(c, 520, 905, 1.4, "stand", "sad")
    thought(c, 1180, 400, 420, 250, (560, 905 - 232 * 1.4), dashed=True, fill=(0.2, 0.24, 0.28))
    cloud(c, 1180, 300, 1.2, rain=True)
    figure(c, 1180, 600, 0.7, "sit_hug", "sad")
    box(c, 1300, 520, 100, 80, None, color=(0.55, 0.42, 0.3))
    return surf


def s08_twice():
    surf, c = new_canvas(408)
    background(c)
    pencil(c, [(960, 40), (955, 1040)], lw=4, color=CHALK, alpha=0.5)
    ground(c, 900)
    # слева — в мыслях: под тучей, пунктиром
    cloud(c, 480, 300, 1.2, rain=True)
    c.set_dash([10, 8]); figure(c, 480, 905, 1.3, "sit_hug", "cry"); c.set_dash([])
    # справа — в реальности: тихо, спокойно
    glow(c, 1440, 400, 380, GOLD, 0.4)
    moon(c, 1600, 220, 46)
    figure(c, 1440, 905, 1.3, "stand", "calm")
    return surf


def s09_holding_world():
    surf, c = new_canvas(409)
    background(c)
    stars(c, 60, (0, 0, 1920, 500))
    ground(c, 900)
    figure(c, 960, 905, 1.45, "carry", "tired")
    globe(c, 960 + 30 * 1.45, 905 - 236 * 1.45 - 150, 150)
    for dx, dy in [(150, -260), (165, -230)]:
        c.set_source_rgba(0.6, 0.8, 1, 0.9); c.arc(960 + dx, 905 + dy, 6, 0, 6.3); c.fill()
    for (tx, ty, kind) in ((420, 300, "briefcase"), (1500, 280, "family"), (1560, 560, "coins"), (360, 600, "cross")):
        pencil(c, [(960, 905 - 236 * 1.45 - 150), (tx, ty)], lw=2, color=CHALK, alpha=0.4, passes=1)
        icon(c, kind, tx, ty, 1.0)
    return surf


def s10_quill():
    surf, c = new_canvas(410)
    background(c)
    stars(c, 60, (0, 0, 1920, 1080))
    quill_scroll(c, 900, 620)
    return surf


def s11_bg_release():
    surf, c = new_canvas(411)
    background(c)
    stars(c, 80, (0, 0, 1920, 600))
    glow(c, 960, 0, 600, GOLD, 0.45)
    ground(c, 900)
    return surf


def s12_counting_coins():
    surf, c = new_canvas(412)
    room(c)
    c.set_source_rgba(0, 0, 0, 0.3); c.paint()
    glow(c, 1000, 640, 300, GOLD, 0.35)
    c.arc(1180, 460, 30, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.55); c.fill()
    pencil(c, [(1180, 490), (1180, 740)], lw=5, color=INK, passes=1)
    table(c, 1050, 760, 360)
    coins(c, 1010, 752, 4, 1.0)
    for k in range(3):
        fill_shape(c, [(1080 + k * 30, 748 - k * 4), (1160 + k * 30, 748 - k * 4), (1160 + k * 30, 754 - k * 4),
                       (1080 + k * 30, 754 - k * 4)], (0.97, 0.94, 0.85), outline=INK, lw=2, smooth=False)
    chair(c, 850, 905, 1.3)
    figure(c, 850, 905, 1.3, "sit_chair", "sad")
    return surf


def s13_bg_tree_dawn():
    surf, c = new_canvas(413)
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.25, 0.32, 0.48)
    g.add_color_stop_rgb(0.6, 0.85, 0.6, 0.45)
    g.add_color_stop_rgb(0.85, 1.0, 0.8, 0.5)
    c.set_source(g); c.paint()
    glow(c, 1500, 820, 600, GOLD, 0.6)
    ground(c, 900, color=(0.15, 0.17, 0.14))
    # дерево с гнездом
    pencil(c, [(380, 900), (390, 650), (370, 450)], lw=34, color=(0.3, 0.2, 0.12), passes=1)
    pencil(c, [(385, 560), (520, 470)], lw=16, color=(0.3, 0.2, 0.12), passes=1)
    for (cx, cy, r) in ((370, 380, 170), (520, 420, 130), (250, 430, 120)):
        fill_shape(c, circle_pts(cx, cy, r, 16, 0.12), (0.22, 0.38, 0.22), outline=INK, lw=3)
        hatch(c, circle_pts(cx, cy, r, 16, 0.12), spacing=11, alpha=0.25)
    c.save(); c.translate(520, 470); c.scale(1, 0.45); c.arc(0, 0, 44, 0, math.pi); c.restore()
    c.set_source_rgb(0.5, 0.35, 0.2); c.fill()
    return surf


def s14_door_light():
    surf, c = new_canvas(414)
    background(c)
    stars(c, 40, (0, 0, 1920, 400))
    ground(c, 900)
    # стена с дверью, из неё льётся свет
    fill_shape(c, [(1050, 900), (1050, 300), (1700, 300), (1700, 900)], (0.1, 0.13, 0.16), outline=INK, lw=4, smooth=False)
    glow(c, 1300, 640, 420, GOLD, 0.6)
    c.rectangle(1200, 520, 200, 380); c.set_source_rgb(1, 0.88, 0.6); c.fill()
    fill_shape(c, [(1200, 520), (1290, 500), (1290, 920), (1200, 900)], (0.35, 0.22, 0.12), outline=INK, lw=3, smooth=False)
    c.move_to(1200, 900); c.line_to(1400, 900); c.line_to(1100, 1080); c.line_to(700, 1080); c.close_path()
    c.set_source_rgba(1, 0.85, 0.55, 0.35); c.fill()
    figure(c, 760, 905, 1.35, "look_up", "up")
    return surf


def s15_waiting_idle():
    surf, c = new_canvas(415)
    background(c, top=(0.2, 0.22, 0.24), bottom=(0.1, 0.11, 0.12))
    ground(c, 900)
    pencil(c, [(700, 900), (710, 500)], lw=26, color=(0.3, 0.2, 0.12), passes=1)
    fill_shape(c, circle_pts(705, 430, 200, 16, 0.12), (0.25, 0.3, 0.22), outline=INK, lw=3)
    figure(c, 860, 905, 1.3, "sit_hug", "tired")
    # паутина и «z-z»
    for r in (30, 55, 80):
        c.arc(1000, 560, r, math.pi, 1.5 * math.pi); c.set_source_rgba(*CHALK, 0.6); c.set_line_width(1.5); c.stroke()
    for a in (math.pi, 1.17 * math.pi, 1.33 * math.pi, 1.5 * math.pi):
        c.move_to(1000, 560); c.line_to(1000 + 90 * math.cos(a), 560 + 90 * math.sin(a)); c.stroke()
    cross(c, 1300, 400, 1.6)
    return surf


def s16_bg_camel():
    surf, c = new_canvas(416)
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.85, 0.65, 0.45)
    g.add_color_stop_rgb(0.7, 0.95, 0.8, 0.55)
    c.set_source(g); c.paint()
    glow(c, 1600, 200, 260, (1, 0.95, 0.7), 0.8)
    c.arc(1600, 200, 70, 0, 2 * math.pi); c.set_source_rgb(1, 0.9, 0.6); c.fill()
    ground(c, 900, color=(0.75, 0.6, 0.4), hill=(1300, 400, 40))
    # колышек
    pencil(c, [(800, 905), (800, 770)], lw=16, color=(0.35, 0.22, 0.12), passes=1)
    camel(c, 560, 905, 1.45)
    pencil(c, [(560 - 185 * 1.45, 905 - 280 * 1.45), (660, 860), (800, 790)], lw=4, color=(0.3, 0.2, 0.1), passes=1)  # верёвка
    return surf


def s17_did_my_part():
    surf, c = new_canvas(417)
    background(c)
    stars(c, 40, (0, 0, 1920, 300))
    ground(c, 900)
    notebook(c, 1000, 160, 640, 470, title="Моя часть:", lines=("резюме отправлено", "к экзамену готов", "записался к врачу"))
    for i in range(3):
        check(c, 1030, 244 + i * 46, 0.8)
    figure(c, 640, 905, 1.4, "kneel_dua" if False else "look_up", "peace")
    glow(c, 640, 300, 260, GOLD, 0.45)
    return surf


def s18_fears_list():
    surf, c = new_canvas(418)
    room(c)
    notebook(c, 560, 120, 800, 720, title="Мои страхи на месяц:",
             lines=("уволят", "не хватит денег", "провалю экзамен", "все отвернутся", "заболею", "опоздаю",
                    "не справлюсь", "буду один", "всё рухнет", "потеряю всё"))
    for i in range(10):
        y = 120 + 40 + (i + 1) * 46 - 12
        if i != 4:
            pencil(c, [(610, y), (1000, y - 4)], lw=5, color=RED, alpha=0.85, passes=1)
    return surf


def s19_pie():
    surf, c = new_canvas(419)
    background(c)
    stars(c, 50, (0, 0, 1920, 400))
    ground(c, 900)
    pie(c, 1150, 470, 260, 0.91)
    c.select_font_face("Neucha", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_source_rgb(1, 1, 1); c.set_font_size(110); c.move_to(1040, 540); c.show_text("91%")
    figure(c, 520, 905, 1.4, "stand", "smile")
    return surf


def s20_whisper():
    surf, c = new_canvas(420)
    room(c)
    c.set_source_rgba(0, 0, 0, 0.35); c.paint()
    bed(c, 640, 760, 560, no_blanket=True)
    figure(c, 946, 762, 1.15, "lie", "sad")
    blanket_cover(c, 750, 1180, 685, 760)
    # слева тёмный «шёпот» угроз, справа тёплый свет обещания
    for k in range(4):
        cloud(c, 300 + k * 30, 260 + k * 60, 0.8 - k * 0.1, rain=False)
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_source_rgba(*RED, 0.85); c.set_font_size(70); c.move_to(430, 330); c.show_text("!!")
    glow(c, 1600, 300, 380, GOLD, 0.65)
    stars(c, 30, (1400, 100, 1900, 500))
    return surf


def s21_morning_blessings():
    surf, c = new_canvas(421)
    room(c)
    window(c, 1450, 330, 280, 360)
    window_light(c, 1450, 330, 280, 360, land_x=1000, alpha=0.75, color=(1.0, 0.85, 0.6))
    table(c, 1000, 760, 300)
    from scenes_empty import plate, cup
    plate(c, 970, 752); cup(c, 1080, 756)
    chair(c, 780, 905, 1.3)
    figure(c, 780, 905, 1.3, "sit_chair", "smile")
    for i, (lbl_x, lbl_y) in enumerate(((300, 250), (300, 380), (300, 510))):
        check(c, lbl_x, lbl_y, 1.4)
    c.select_font_face("Neucha", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_source_rgb(*CREAM); c.set_font_size(52)
    for (t, y) in (("в безопасности", 268), ("здоров", 398), ("еда на сегодня", 528)):
        c.move_to(350, y); c.show_text(t)
    return surf


def s22_whole_world():
    surf, c = new_canvas(422)
    background(c)
    stars(c, 90, (0, 0, 1920, 700))
    ground(c, 900)
    figure(c, 960, 905, 1.5, "hold_front", "peace", aura=True)
    globe(c, 960, 905 - 126 * 1.5 - 70, 70)
    return surf


def s23_today():
    surf, c = new_canvas(423)
    background(c)
    stars(c, 40, (0, 0, 1920, 300))
    ground(c, 900)
    fog(c, 1300, 1950, 300, 900, 50)
    glow(c, 960, 700, 300, GOLD, 0.55)
    pencil(c, [(120, 960), (1820, 960)], lw=6, color=CHALK, alpha=0.8)
    pencil(c, [(1790, 940), (1820, 960), (1790, 980)], lw=6, color=CHALK, alpha=0.8)
    c.select_font_face("Neucha", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    for (t, x, col) in (("вчера", 280, (0.6, 0.6, 0.6)), ("сегодня", 880, GOLD), ("завтра", 1520, (0.6, 0.6, 0.6))):
        c.set_source_rgb(*col); c.set_font_size(54); c.move_to(x, 1040); c.show_text(t)
    figure(c, 960, 905, 1.35, "stand", "calm")
    return surf


def s24_sea_and_dust():
    surf, c = new_canvas(424)
    background(c, top=(0.15, 0.15, 0.22), bottom=(0.08, 0.08, 0.1))
    stars(c, 40, (0, 0, 1920, 300))
    # пыль погони слева
    for k in range(14):
        glow(c, random.uniform(-50, 520), random.uniform(620, 900), random.uniform(120, 220), (0.7, 0.6, 0.45), 0.25)
    ground(c, 900, color=(0.35, 0.3, 0.22))
    # море справа
    c.move_to(980, 900)
    for x in range(980, 1960, 40):
        c.line_to(x, 690 + 14 * math.sin(x / 50))
    c.line_to(1960, 1080); c.line_to(980, 1080); c.close_path()
    g = cairo.LinearGradient(0, 680, 0, 1080)
    g.add_color_stop_rgb(0, 0.2, 0.45, 0.6); g.add_color_stop_rgb(1, 0.05, 0.15, 0.25)
    c.set_source(g); c.fill()
    for k in range(5):
        y = 740 + k * 60
        pencil(c, [(1000 + k * 30, y), (1400, y - 10), (1900, y)], lw=3, color=(0.85, 0.95, 1.0), alpha=0.35, passes=1)
    # следы на песке к морю
    for i in range(8):
        x = 560 + i * 55
        c.save(); c.translate(x, 940 + (i % 2) * 18); c.scale(1, 0.5); c.arc(0, 0, 10, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.2, 0.15, 0.1, 0.6); c.fill()
    return surf


def s25_bg_sea_night():
    surf, c = new_canvas(425)
    background(c, top=(0.06, 0.1, 0.18), bottom=(0.03, 0.06, 0.1))
    stars(c, 120, (0, 0, 1920, 500))
    moon(c, 1650, 150, 44)
    return surf


def s26_cave():
    surf, c = new_canvas(426)
    background(c, top=(0.04, 0.07, 0.14))
    stars(c, 160, (0, 0, 1920, 700))
    moon(c, 1600, 170, 40)
    # гора с пещерой
    mt = [(200, 1080), (520, 520), (900, 300), (1280, 480), (1700, 1080)]
    fill_shape(c, mt, (0.18, 0.16, 0.15), outline=INK, lw=4)
    hatch(c, mt, spacing=12, color=(0, 0, 0), alpha=0.35)
    cave = circle_pts(900, 760, 150, 16, 0.08, ry=120)
    fill_shape(c, cave, (0.02, 0.02, 0.03), outline=INK, lw=4)
    glow(c, 900, 780, 200, GOLD, 0.55)
    return surf


def s29_bg_dua_room():
    surf, c = new_canvas(429)
    room(c)
    window(c, 960, 330, 300, 400)
    rug(c, 960, 960, 420, 80)
    window_light(c, 960, 330, 300, 400, land_x=960, alpha=0.75, depth=0.09)
    return surf


def s32_two_columns():
    surf, c = new_canvas(432)
    room(c)
    fill_shape(c, [(700, 120), (1700, 120), (1700, 860), (700, 860)], (0.97, 0.94, 0.85), outline=INK, lw=4, smooth=False)
    pencil(c, [(1200, 140), (1200, 840)], lw=4, color=INK, passes=1)
    pencil(c, [(720, 220), (1680, 220)], lw=3, color=INK, passes=1)
    c.select_font_face("Neucha", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_source_rgb(0.15, 0.15, 0.2); c.set_font_size(40)
    c.move_to(740, 190); c.show_text("Зависит от меня")
    c.move_to(1230, 190); c.show_text("Не зависит")
    c.set_font_size(36)
    for i, t in enumerate(("отправить резюме", "подготовиться", "сделать дуа", "лечь вовремя")):
        c.set_source_rgb(0.15, 0.15, 0.2); c.set_font_size(36)
        c.move_to(790, 290 + i * 70); c.show_text(t); check(c, 755, 280 + i * 70, 0.7)
    for i, t in enumerate(("решение работодателя", "погода", "чужое мнение", "что будет завтра")):
        c.set_source_rgb(0.15, 0.15, 0.2); c.set_font_size(36)
        c.move_to(1240, 290 + i * 70); c.show_text(t)
    glow(c, 1450, 700, 160, GOLD, 0.6)
    c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_source_rgb(0.75, 0.5, 0.1); c.set_font_size(54); c.move_to(1300, 730); c.show_text("— Аллаху")
    figure(c, 460, 905, 1.4, "give", "calm")
    return surf


def s34_cool_fire():
    surf, c = new_canvas(434)
    background(c, top=(0.06, 0.1, 0.14))
    stars(c, 50, (0, 0, 1920, 400))
    ground(c, 900, color=(0.12, 0.16, 0.12))
    glow(c, 960, 700, 420, (0.6, 0.9, 1.0), 0.35)
    flames(c, 960, 900, 620, 420, cool=False)
    flames(c, 960, 900, 520, 300, cool=True)
    for i in range(16):
        flower(c, 650 + i * 42 + random.uniform(-10, 10), 905, random.uniform(0.9, 1.3),
               random.choice([(0.95, 0.6, 0.75), (1, 0.95, 0.95), (0.7, 0.7, 1.0)]))
    return surf


def s37_bg_prayer():
    surf, c = new_canvas(437)
    room(c)
    window(c, 1350, 330, 280, 380)
    rug(c, 960, 960, 420, 90)
    window_light(c, 1350, 330, 280, 380, land_x=980, alpha=0.7, color=(0.85, 0.9, 1.0), depth=0.1)
    return surf


def s38_cliff_fog():
    surf, c = new_canvas(438)
    background(c, top=(0.1, 0.13, 0.2), bottom=(0.05, 0.07, 0.1))
    stars(c, 40, (0, 0, 1920, 300))
    cliff = [(-40, 1080), (-40, 760), (700, 740), (760, 800), (720, 1080)]
    fill_shape(c, cliff, (0.12, 0.13, 0.13), outline=INK, lw=4, smooth=False)
    hatch(c, cliff, spacing=12, color=(0, 0, 0), alpha=0.35, smooth=False)
    fog(c, 760, 1950, 300, 1080, 70)
    # проступающая золотая дорожка
    for i in range(9):
        x0 = 740 + i * 130
        y0 = 760 - i * 22
        fill_shape(c, [(x0, y0), (x0 + 120, y0 - 10), (x0 + 120, y0 + 10), (x0, y0 + 20)], (1, 0.82, 0.45),
                   alpha=max(0.15, 0.95 - i * 0.1), outline=None, smooth=False)
        glow(c, x0 + 60, y0 + 5, 70, GOLD, 0.25 * (1 - i / 9))
    figure(c, 620, 745, 1.2, "look_up", "calm")
    return surf


def s39_bg_storm():
    surf, c = new_canvas(439)
    background(c)
    stars(c, 60, (0, 0, 1920, 500))
    ground(c, 900)
    return surf


SCENES = {1: s01_awake_bed, 2: s02_thoughts, 3: s03_bg_heartbeat, 7: s07_future_fear, 8: s08_twice,
          9: s09_holding_world, 10: s10_quill, 11: s11_bg_release, 12: s12_counting_coins, 13: s13_bg_tree_dawn,
          14: s14_door_light, 15: s15_waiting_idle, 16: s16_bg_camel, 17: s17_did_my_part, 18: s18_fears_list,
          19: s19_pie, 20: s20_whisper, 21: s21_morning_blessings, 22: s22_whole_world, 23: s23_today,
          24: s24_sea_and_dust, 25: s25_bg_sea_night, 26: s26_cave, 29: s29_bg_dua_room, 32: s32_two_columns,
          34: s34_cool_fire, 37: s37_bg_prayer, 38: s38_cliff_fog, 39: s39_bg_storm}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    only = {int(a) for a in sys.argv[1:]}
    for n in range(1, 41):
        if only and n not in only:
            continue
        if n in REUSE:
            shutil.copy(REUSE[n], OUT / f"scene_{n:02d}.png")
            arr = None
        else:
            random.seed(n)
            arr = to_numpy(SCENES[n]())
            Image.fromarray(arr).save(OUT / f"scene_{n:02d}.png")
        Image.open(OUT / f"scene_{n:02d}.png").convert("RGB").resize((640, 360), Image.LANCZOS).save(
            OUT / f"preview_{n:02d}.jpg", quality=85)
        print("ok", n, flush=True)

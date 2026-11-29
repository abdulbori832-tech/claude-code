"""10 сцен к ролику «Почему Аллах испытывает именно тех, кого любит?»"""
import math
import random
import sys
from pathlib import Path

from PIL import Image

from draw import *  # noqa: F401,F403

OUT = Path(__file__).parent / "scenes"


def s01_why_me():
    surf, c = new_canvas(1)
    background(c)
    stars(c, 40, (0, 0, 1920, 450))
    moon(c, 1650, 180, 50)
    # справа — тёплый «счастливый» мир других людей
    glow(c, 1450, 700, 520, GOLD, 0.35)
    ground(c, 880)
    for x, p, f in [(1300, "stand", "smile"), (1430, "hold_front", "smile"), (1580, "stand", "smile")]:
        figure(c, x, 880, 0.75, p, f)
    # слева — одинокий человек под своей тучей
    figure(c, 520, 885, 1.25, "sit_hug", "sad", tear=True)
    cloud(c, 560, 320, 1.15)
    return surf


def s02_burden():
    surf, c = new_canvas(2)
    background(c, glow_at=(960, 500, 700))
    ground(c, 900)
    figure(c, 900, 905, 1.35, "carry", "tired")
    # стопка «проблем» на спине
    icons = ["heart", "coins", "pill", "door"]
    y = 560
    for i, ic in enumerate(icons):
        w = 170 - i * 8
        x = 830 + random.uniform(-10, 10) - w / 2 + i * 6
        box(c, x, y - i * 128, w, 120, ic)
    # пот/капли усталости
    for dx, dy in [(140, -270), (155, -240)]:
        c.set_source_rgba(0.6, 0.8, 1, 0.9)
        c.arc(900 + dx, 905 + dy, 6, 0, 6.3); c.fill()
    return surf


def s03_light():
    surf, c = new_canvas(3)
    background(c)
    stars(c, 70, (0, 0, 1920, 600))
    moon(c, 1600, 170, 55)
    cloud(c, 700, 120, 1.6, rain=False)
    cloud(c, 1180, 140, 1.4, rain=False)
    mosque(c, 330, 820, 0.8)
    ground(c, 900, hill=(960, 380, 90))
    beam(c, 960, 160, 960, 420, 830, alpha=0.75)
    glow(c, 960, 800, 260, GOLD, 0.5)
    figure(c, 960, 815, 1.15, "look_up", "up")
    return surf


def s04_teacher():
    surf, c = new_canvas(4)
    background(c, glow_at=(700, 450, 650))
    # доска
    board = [(260, 200), (1660, 200), (1660, 560), (260, 560)]
    fill_shape(c, board, (0.12, 0.22, 0.2), outline=(0.35, 0.24, 0.14), lw=12, smooth=False)
    c.set_source_rgba(*CHALK, 0.6); c.set_line_width(3)
    for x0, y0, x1, y1 in [(330, 290, 560, 300), (330, 350, 700, 345), (330, 410, 520, 405), (1250, 300, 1550, 470)]:
        pencil(c, [(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 + 6), (x1, y1)], lw=3, color=CHALK, alpha=0.5)
    ground(c, 900, color=(0.08, 0.10, 0.11))
    glow(c, 700, 640, 380, GOLD, 0.5)
    figure(c, 700, 905, 1.35, "give", "smile")
    # лист бумаги в руке учителя
    pts = [(820, 668), (900, 655), (912, 760), (832, 772)]
    fill_shape(c, pts, (0.97, 0.94, 0.86), outline=INK, lw=3, smooth=False)
    # парта и ученик
    figure(c, 1150, 905, 1.0, "sit_chair", "calm", flip=True)
    desk = [(950, 760), (1120, 760), (1120, 780), (950, 780)]
    fill_shape(c, desk, (0.45, 0.30, 0.18), outline=INK, smooth=False)
    pencil(c, [(970, 780), (970, 900)], lw=7, color=(0.35, 0.22, 0.12))
    pencil(c, [(1100, 780), (1100, 900)], lw=7, color=(0.35, 0.22, 0.12))
    pencil(c, [(1185, 812), (1185, 900)], lw=6, color=(0.35, 0.22, 0.12))
    return surf


def s05_cleansing():
    surf, c = new_canvas(5)
    background(c)
    stars(c, 30, (0, 0, 1920, 300))
    ground(c, 900)
    beam(c, 960, 300, 960, 520, 900, alpha=0.6)
    # золотой дождь
    for _ in range(140):
        x = random.uniform(700, 1220); y = random.uniform(0, 860)
        c.set_source_rgba(1, 0.85, 0.5, random.uniform(0.4, 0.9)); c.set_line_width(2.5)
        c.move_to(x, y); c.line_to(x - 3, y + 18); c.stroke()
    figure(c, 960, 905, 1.45, "stand", "peace", tear=True)
    # тёмные чернильные пятна стекают и уходят в землю
    for dx, dy, r in [(-30, -230, 10), (24, -170, 12), (-18, -110, 9), (30, -60, 11)]:
        x, y = 960 + dx * 1.45, 905 + dy * 1.45
        c.set_source_rgba(0.02, 0.02, 0.03, 0.85)
        c.arc(x, y, r, 0, 6.3); c.fill()
        c.set_line_width(4)
        c.move_to(x, y); c.line_to(x + random.uniform(-4, 4), y + 30); c.stroke()
    for dx in (-140, -90, 110, 160):
        pts = circle_pts(960 + dx, 915, 34, 14, 0.25, ry=9)
        fill_shape(c, pts, (0.02, 0.02, 0.03), alpha=0.8, outline=None)
    return surf


def s06_stairs():
    surf, c = new_canvas(6)
    background(c, top=(0.06, 0.12, 0.18))
    stars(c, 60, (0, 0, 1920, 700))
    # дворец света
    glow(c, 1480, 230, 420, GOLD, 0.65)
    cloud(c, 1350, 330, 1.4, rain=False, dark=False)
    cloud(c, 1650, 320, 1.2, rain=False, dark=False)
    mosque(c, 1490, 300, 0.9, color=(1, 0.86, 0.55), alpha=0.95)
    wing(c, 1250, 230, 1.0, flip=True, alpha=0.45)
    wing(c, 1730, 230, 1.0, alpha=0.45)
    ground(c, 940)
    # лестница
    n = 11
    for i in range(n):
        x = 420 + i * 95
        y = 940 - i * 58
        pts = [(x, y), (x + 95, y), (x + 95, y - 58), (x + 105, y - 58), (x + 105, y - 70), (x + 10, y - 70), (x + 10, y - 12), (x, y - 12)]
        a = 0.95 - i * 0.03
        fill_shape(c, [(x, y), (x + 95, y), (x + 95, y + 30), (x, y + 30)], (0.85, 0.6, 0.3), alpha=a * 0.6, outline=None, smooth=False)
        fill_shape(c, [(x, y - 14), (x + 105, y - 14), (x + 105, y), (x, y)], (1, 0.84, 0.5), alpha=a, outline=GOLD_DEEP, lw=2.5, smooth=False)
        glow(c, x + 70, y - 10, 90, GOLD, 0.18)
    figure(c, 380, 945, 1.0, "walk", "up")
    return surf


def s07_dua():
    surf, c = new_canvas(7)
    background(c, top=(0.05, 0.10, 0.15))
    # стена комнаты
    c.set_source_rgba(0.08, 0.14, 0.17, 1); c.rectangle(0, 0, 1920, 900); c.fill()
    hatch(c, [(0, 0), (1920, 0), (1920, 900), (0, 900)], spacing=16, color=(0, 0, 0), alpha=0.18, smooth=False)
    window(c, 1440, 380, 300, 400)
    beam(c, 1440, 220, 1100, 420, 900, alpha=0.35, top_y=420, color=(0.85, 0.9, 1.0))
    c.set_source_rgb(0.10, 0.08, 0.07); c.rectangle(0, 900, 1920, 200); c.fill()
    pencil(c, [(0, 900), (1920, 902)], lw=3, color=CHALK, alpha=0.3)
    rug(c, 860, 960, 420, 90)
    quran_stand(c, 560, 940, 1.3)
    figure(c, 880, 945, 1.4, "kneel_dua", "up", tear=True, flip=True)
    return surf


def s08_growth():
    surf, c = new_canvas(8)
    background(c, top=(0.10, 0.16, 0.22), bottom=(0.05, 0.08, 0.10))
    # рассвет
    glow(c, 1500, 900, 900, GOLD, 0.55)
    glow(c, 1500, 900, 400, (1, 0.9, 0.6), 0.5)
    ground(c, 900)
    # камень с трещиной
    rock = [(420, 900), (450, 740), (560, 660), (720, 650), (840, 720), (880, 900)]
    fill_shape(c, rock, (0.33, 0.35, 0.36), outline=INK, lw=4)
    hatch(c, rock, spacing=8, alpha=0.4)
    pencil(c, [(650, 655), (630, 720), (665, 780), (640, 900)], lw=5, color=INK)
    # росток
    pencil(c, [(648, 700), (655, 620), (650, 560)], lw=7, color=(0.35, 0.65, 0.3), passes=2)
    for d in (-1, 1):
        leaf = [(652, 590), (652 + d * 40, 555), (652 + d * 85, 565), (652 + d * 45, 600)]
        fill_shape(c, leaf, (0.45, 0.75, 0.35), outline=(0.15, 0.3, 0.12), lw=2.5)
    glow(c, 650, 580, 120, (0.7, 1, 0.6), 0.25)
    # уверенный человек со светящимся сердцем
    figure(c, 1200, 905, 1.45, "proud", "smile", aura=True)
    hx, hy = 1200, 905 - 160 * 1.45
    c.move_to(hx, hy + 18)
    c.curve_to(hx - 26, hy, hx - 14, hy - 22, hx, hy - 8)
    c.curve_to(hx + 14, hy - 22, hx + 26, hy, hx, hy + 18)
    c.set_source_rgb(*RED); c.fill()
    glow(c, hx, hy, 60, (1, 0.5, 0.4), 0.5)
    birds(c, [(1450, 300, 1.4), (1530, 260, 1.1), (1380, 250, 1.0)], color=(0.1, 0.1, 0.12))
    return surf


def s09_both_good():
    surf, c = new_canvas(9)
    # левая половина: солнце и радость
    background(c)
    c.save(); c.rectangle(0, 0, 960, 1080); c.clip()
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.30, 0.38, 0.40); g.add_color_stop_rgb(1, 0.12, 0.16, 0.16)
    c.set_source(g); c.paint()
    glow(c, 300, 230, 380, GOLD, 0.7)
    c.arc(300, 230, 70, 0, 6.3); c.set_source_rgb(1, 0.85, 0.5); c.fill()
    c.restore()
    # правая половина: дождь
    c.save(); c.rectangle(960, 0, 960, 1080); c.clip()
    cloud(c, 1350, 170, 1.6, rain=False)
    for _ in range(160):
        x = random.uniform(960, 1920); y = random.uniform(220, 900)
        c.set_source_rgba(0.6, 0.75, 0.85, 0.6); c.set_line_width(2.2)
        c.move_to(x, y); c.line_to(x - 6, y + 26); c.stroke()
    c.restore()
    ground(c, 900)
    pencil(c, [(960, 40), (955, 500), (962, 1050)], lw=4, color=CHALK, alpha=0.5)
    # слева: человек с подарком, благодарит
    figure(c, 560, 905, 1.3, "hold_front", "smile", aura=True)
    box(c, 560 - 45, 905 - 125 * 1.3 - 40, 90, 70, None, color=(0.75, 0.25, 0.22))
    c.set_source_rgb(*GOLD); c.set_line_width(6)
    c.move_to(560, 905 - 125 * 1.3 - 40); c.line_to(560, 905 - 125 * 1.3 + 30); c.stroke()
    # справа: человек с зонтом, терпит
    figure(c, 1380, 905, 1.3, "umbrella", "peace", aura=True)
    ux, uy = 1380 + 30 * 1.3, 905 - 230 * 1.3
    c.move_to(ux - 130, uy - 20)
    c.curve_to(ux - 110, uy - 140, ux + 110, uy - 140, ux + 130, uy - 20)
    c.close_path()
    c.set_source_rgb(0.18, 0.35, 0.45); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    pencil(c, [(ux, uy - 105), (ux, uy + 40)], lw=5, color=INK)
    return surf


def s10_tunnel():
    surf, c = new_canvas(10)
    # справа рассвет
    g = cairo.LinearGradient(0, 0, 1920, 0)
    g.add_color_stop_rgb(0, 0.02, 0.04, 0.05)
    g.add_color_stop_rgb(0.45, 0.10, 0.14, 0.17)
    g.add_color_stop_rgb(1, 0.55, 0.42, 0.25)
    c.set_source(g); c.paint()
    glow(c, 1600, 820, 900, GOLD, 0.7)
    glow(c, 1600, 820, 300, (1, 0.95, 0.75), 0.8)
    moon(c, 1250, 170, 38)
    birds(c, [(1450, 260, 1.5), (1560, 210, 1.2), (1680, 290, 1.0), (1370, 330, 0.9)])
    ground(c, 900, color=(0.12, 0.13, 0.12))
    # тоннель слева
    c.save()
    c.move_to(-50, 1080); c.line_to(-50, -50); c.line_to(820, -50); c.line_to(820, 1080); c.close_path()
    c.move_to(260, 905); c.line_to(260, 520)
    c.arc(500, 520, 240, math.pi, 2 * math.pi)
    c.line_to(740, 905); c.close_path()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.set_source_rgb(0.12, 0.13, 0.14); c.fill_preserve()
    c.clip()
    hatch(c, [(-50, -50), (820, -50), (820, 1080), (-50, 1080)], spacing=9, color=(0, 0, 0), alpha=0.55, smooth=False)
    c.restore()
    c.set_source_rgb(0.01, 0.01, 0.02)
    c.move_to(275, 905); c.line_to(275, 520); c.arc(500, 520, 225, math.pi, 2 * math.pi); c.line_to(725, 905)
    c.close_path(); c.fill()
    pencil(c, [(260, 905), (260, 520)] + [(500 + 240 * math.cos(a), 520 + 240 * math.sin(a)) for a in
                                         [math.pi + i * math.pi / 10 for i in range(11)]] + [(740, 905)],
           lw=5, color=CHALK, alpha=0.5)
    figure(c, 1000, 905, 1.35, "walk", "smile")
    return surf


SCENES = [s01_why_me, s02_burden, s03_light, s04_teacher, s05_cleansing,
          s06_stairs, s07_dua, s08_growth, s09_both_good, s10_tunnel]


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    only = set(int(a) for a in sys.argv[1:])
    for i, fn in enumerate(SCENES, 1):
        if only and i not in only:
            continue
        arr = to_numpy(fn())
        Image.fromarray(arr).save(OUT / f"scene_{i:02d}.png")
        Image.fromarray(arr).resize((960, 540), Image.LANCZOS).save(OUT / f"preview_{i:02d}.jpg", quality=85)
        print("ok", i)

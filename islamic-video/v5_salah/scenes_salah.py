"""44 яркие сцены к ролику «Почему тебе так тяжело встать на намаз?».

Анимированные (здесь только фон, персонаж — в animated.py): 2, 12, 22, 26, 30, 43.
Пророков и сподвижников не изображаем.
Запуск: python3 v5_salah/scenes_salah.py [номера]
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "v3_emptiness"))

import cairo  # noqa: E402
from PIL import Image  # noqa: E402

import draw2 as d2  # noqa: E402
from draw import INK, GOLD, glow, new_canvas, pencil, quran_stand, to_numpy  # noqa: E402
from scenes_empty import check  # noqa: E402

OUT = HERE / "scenes"
H = d2.hero
NIGHT_WALL = (0.66, 0.70, 0.95)
DAY_WALL = (0.99, 0.87, 0.72)
WHITE_SHIRT = dict(shirt=(0.98, 0.98, 0.96), shirt_sh=(0.85, 0.85, 0.82))
ARMS_OPEN = dict(head=(0, -234), neck=(0, -196), hip=(0, -100), le=(-50, -200), lh=(-80, -250), re=(50, -200),
                 rh=(80, -250), lk=(-18, -50), lf=(-28, 0), rk=(18, -50), rf=(28, 0))
HEAD_DOWN = dict(head=(14, -186), neck=(0, -160), hip=(-20, -40), le=(16, -120), lh=(30, -150), re=(24, -116),
                 rh=(36, -146), lk=(36, -96), lf=(56, 0), rk=(46, -92), rf=(66, 0))


def sit_on_bed_room(c, night=True, smile=False):
    d2.bright_room(c, wall=NIGHT_WALL if night else (0.99, 0.92, 0.72))
    d2.day_window(c, 1450, 360, 320, 380, night=night)
    d2.plant(c, 1760, 880, 1.2)
    d2.bed(c, 410, 700, 640)


def s01():
    surf, c = new_canvas(1001)
    sit_on_bed_room(c)
    H(c, 560, 718, 1.35, "sit_up", "sleepy")
    d2.blanket(c, 640, 1050, 655, 700)
    d2.nightstand(c, 1195, 740)
    d2.alarm(c, 1195, 680)
    d2.label(c, "5:12", 1195, 600, 46, color=(0.9, 0.2, 0.2))
    return surf


def s02_bg():
    surf, c = new_canvas(1002)
    sit_on_bed_room(c)
    d2.nightstand(c, 1195, 740)
    return surf


def s03():
    surf, c = new_canvas(1003)
    d2.bright_room(c, wall=(0.85, 0.93, 0.98))
    d2.day_window(c, 1500, 330, 340, 380)
    d2.desk(c, 1050, 720, 460)
    d2.laptop(c, 1080, 720)
    d2.phone(c, 930, 712, 40, 70, angle=1.3, notif=True)
    d2.chair(c, 820, 880, 1.3)
    H(c, 820, 880, 1.3, "sit_chair", "worried")
    d2.bubble(c, 280, 190, 470, 110, "Сейчас доделаю…", tail=(700, 520), size=46)
    d2.bubble(c, 760, 430, 300, 90, "🔔 Азан · Зухр".replace("🔔 ", ""), tail=(930, 690), fill=(0.85, 1.0, 0.88), size=38)
    return surf


def s04():
    surf, c = new_canvas(1004)
    d2.bright_room(c, wall=(0.99, 0.80, 0.62))
    d2.day_window(c, 420, 330, 300, 360)
    c.save(); c.rectangle(270, 150, 300, 360); c.clip()
    g = cairo.LinearGradient(0, 150, 0, 510); g.add_color_stop_rgb(0, 0.95, 0.55, 0.35); g.add_color_stop_rgb(1, 0.98, 0.8, 0.5)
    c.set_source(g); c.paint(); c.restore()
    d2.wall_clock(c, 1300, 300, 110, hour=4.5, minute=35)
    H(c, 1000, 885, 1.6, "look_up", "worried", look=1)
    d2.bubble(c, 1420, 470, 330, 100, "Время прошло…", size=42)
    return surf


def s05():
    surf, c = new_canvas(1005)
    d2.bright_room(c, wall=(0.92, 0.85, 0.98))
    # свёрнутый коврик в углу
    c.save(); c.translate(1600, 850); c.rotate(-0.3)
    d2.outline_rect(c, -30, -150, 60, 170, (0.8, 0.16, 0.22))
    c.restore()
    H(c, 900, 885, 1.7, "stand", "sad")
    return surf


def s06():
    surf, c = new_canvas(1006)
    d2.sky_day(c)
    d2.soft_cloud(c, 300, 180, 1.0)
    hill = [(-40, 1080), (-40, 900), (500, 880), (1300, 300), (1500, 260), (1960, 300), (1960, 1080)]
    from draw import _smooth
    _smooth(c, hill, closed=True); c.set_source_rgb(0.45, 0.72, 0.36); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    d2.bright_rug(c, 1450, 260, 180, 40)
    glow(c, 1450, 230, 120, (1, 0.9, 0.5), 0.5)
    H(c, 420, 900, 1.4, "stand", "worried", look=1)
    return surf


def s07():
    surf, c = new_canvas(1007)
    d2.sky_day(c, sun=None, top=(0.55, 0.78, 0.98))
    d2.grass(c, 880)
    cols = [((0.95, 0.45, 0.3), (0.8, 0.35, 0.2)), ((0.3, 0.55, 0.9), (0.2, 0.42, 0.75)),
            ((0.55, 0.8, 0.35), (0.42, 0.65, 0.25)), ((0.85, 0.4, 0.7), (0.7, 0.3, 0.55))]
    for i, (sh, shs) in enumerate(cols):
        H(c, 420 + i * 360, 885, 1.3, "stand", random.choice(["sleepy", "worried", "sad"]), shirt=sh, shirt_sh=shs)
    return surf


def s08():
    surf, c = new_canvas(1008)
    d2.bright_room(c)
    d2.day_window(c, 1350, 330, 360, 420)
    glow(c, 900, 640, 330, (1, 0.9, 0.55), 0.55)
    quran_stand(c, 900, 840, 2.2, shine=False)
    d2.plant(c, 300, 880, 1.3)
    return surf


def s09():
    surf, c = new_canvas(1009)
    d2.sky_day(c)
    d2.grass(c, 860)
    d2.mosque(c, 1550, 880, 0.9)
    for i in range(3):
        x0 = 380 + i * 330
        d2.outline_rect(c, x0, 900 - i * 20, 260, 40, (1, 0.82, 0.35))
        d2.label(c, str(i + 1), x0 + 130, 935 - i * 20, 40)
    H(c, 260, 900, 1.3, "walk", "happy")
    return surf


def s10():
    surf, c = new_canvas(1010)
    d2.bright_room(c, wall=(0.85, 0.95, 0.85))
    d2.outline_rect(c, 760, 160, 900, 560, (0.18, 0.42, 0.32), lw=10)
    d2.label(c, "7 причин", 1210, 340, 110, color=(1, 1, 1), font="Caveat")
    d2.label(c, "5 шагов", 1210, 520, 110, color=(1, 0.85, 0.35), font="Caveat")
    d2.label(c, "+ дуа в конце", 1210, 640, 56, color=(0.85, 0.95, 1.0))
    H(c, 470, 885, 1.6, "give", "happy")
    return surf


def s11():
    surf, c = new_canvas(1011)
    sit_on_bed_room(c)
    H(c, 410 + 336, 702, 1.2, "lie", "sleep")
    d2.blanket(c, 560, 1050, 640, 700)
    d2.rope_knots(c, [(300, 560), (420, 470), (560, 440), (700, 470)], [0.2, 0.5, 0.8])
    return surf


def s12_bg():
    surf, c = new_canvas(1012)
    d2.bright_room(c, wall=(0.98, 0.88, 0.75))
    d2.day_window(c, 1450, 360, 320, 380)
    d2.plant(c, 1760, 880, 1.2)
    d2.bed(c, 410, 700, 640)
    return surf


def s13():
    surf, c = new_canvas(1013)
    d2.bright_room(c, wall=(0.99, 0.93, 0.7))
    d2.day_window(c, 960, 340, 420, 440)
    glow(c, 960, 500, 500, (1, 0.95, 0.65), 0.5)
    H(c, 960, 890, 1.7, ARMS_OPEN, "happy")
    return surf


def s14():
    surf, c = new_canvas(1014)
    d2.sky_day(c, sun=None, top=(0.98, 0.85, 0.55), bottom=(1, 0.95, 0.8))
    c.translate(0, -130)  # всё выше, чтобы подписи не уходили под субтитры
    for i, (lbl, kind) in enumerate((("зикр", "tasbih"), ("омовение", "drop"), ("намаз", "rug"))):
        x = 420 + i * 540
        glow(c, x, 420, 220, (1, 0.9, 0.5), 0.45)
        # ключ
        c.arc(x, 330, 50, 0, 2 * math.pi); c.set_source_rgb(0.98, 0.78, 0.25); c.set_line_width(22); c.stroke()
        c.move_to(x, 380); c.line_to(x, 560); c.stroke()
        c.move_to(x, 520); c.line_to(x + 40, 520); c.move_to(x, 550); c.line_to(x + 30, 550); c.stroke()
        if kind == "tasbih":
            for k in range(20):
                a = 2 * math.pi * k / 20
                c.arc(x + 70 * math.cos(a), 720 + 70 * math.sin(a), 9, 0, 2 * math.pi); c.set_source_rgb(0.5, 0.28, 0.15); c.fill()
        elif kind == "drop":
            c.move_to(x, 640); c.curve_to(x - 70, 740, x + 70, 740, x, 640)
            c.curve_to(x + 80, 760, x - 80, 800, x, 640)
            c.move_to(x, 640); c.curve_to(x - 75, 760, x - 50, 810, x, 810); c.curve_to(x + 50, 810, x + 75, 760, x, 640)
            c.set_source_rgb(0.35, 0.7, 1.0); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        else:
            d2.bright_rug(c, x, 780, 220, 60)
        d2.label(c, lbl, x, 900, 64, font="Caveat")
    return surf


def s15():
    surf, c = new_canvas(1015)
    d2.bright_room(c, wall=(0.95, 0.92, 0.85))
    d2.outline_rect(c, 900, 140, 640, 620, (1, 0.97, 0.75))
    d2.label(c, "Надо:", 960, 220, 56, font="Caveat", center=False)
    for i, t in enumerate(("работа", "магазин", "звонок", "намаз", "уборка")):
        y = 300 + i * 88
        d2.outline_rect(c, 960, y - 34, 40, 40, (1, 1, 1))
        d2.label(c, t, 1030, y, 46, center=False, color=(0.85, 0.2, 0.2) if t == "намаз" else INK)
    H(c, 560, 885, 1.6, "stand", "worried", look=1)
    return surf


def s16():
    surf, c = new_canvas(1016)
    d2.bright_room(c, wall=(0.99, 0.88, 0.7))
    d2.day_window(c, 1400, 330, 340, 380)
    glow(c, 960, 720, 360, (1, 0.9, 0.55), 0.5)
    d2.bright_rug(c, 960, 990, 480, 100)
    H(c, 960, 975, 1.6, "kneel_dua", "peace", kufi=True, **WHITE_SHIRT)
    d2.outline_rect(c, 380, 790, 160, 110, (0.45, 0.32, 0.2))  # брошенная сумка
    c.arc(460, 790, 40, math.pi, 2 * math.pi); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    return surf


def s17():
    surf, c = new_canvas(1017)
    d2.sky_day(c, top=(0.45, 0.72, 0.98))
    d2.soft_cloud(c, 400, 200, 1.1)
    d2.grass(c, 880)
    d2.mosque(c, 960, 890, 1.2)
    for k in range(4):
        r = 80 + k * 60
        for d in (-1, 1):
            c.arc(960 + d * 276, 330, r, -0.5 if d > 0 else math.pi - 0.5, 0.5 if d > 0 else math.pi + 0.5)
            c.set_source_rgba(1, 1, 1, 0.8 - k * 0.15); c.set_line_width(7); c.stroke()
    return surf


def s18():
    surf, c = new_canvas(1018)
    d2.bright_room(c)
    d2.day_window(c, 1350, 330, 360, 420)
    d2.bright_rug(c, 900, 990, 420, 100)
    glow(c, 900, 640, 320, (1, 0.9, 0.55), 0.55)
    for _ in range(40):
        c.arc(random.uniform(650, 1150), random.uniform(380, 800), random.uniform(2, 5), 0, 6.3)
        c.set_source_rgba(1, 0.95, 0.6, random.uniform(0.4, 0.9)); c.fill()
    H(c, 900, 975, 1.6, "pray_stand", "peace", kufi=True, **WHITE_SHIRT)
    return surf


def s19():
    surf, c = new_canvas(1019)
    g = cairo.LinearGradient(0, 0, 1920, 0)
    for k, col in enumerate(((0.35, 0.3, 0.65), (0.45, 0.75, 0.98), (0.55, 0.8, 0.98), (0.98, 0.6, 0.4), (0.2, 0.18, 0.45))):
        g.add_color_stop_rgb(k / 4, *col)
    c.set_source(g); c.paint()
    d2.grass(c, 900)
    for k, name in enumerate(("Фаджр", "Зухр", "Аср", "Магриб", "Иша")):
        a = math.pi * (0.9 - 0.8 * k / 4)
        x, y = 960 + 760 * math.cos(a), 900 - 600 * math.sin(a)
        glow(c, x, y, 120, (1, 0.92, 0.6), 0.6)
        c.arc(x, y, 45, 0, 2 * math.pi); c.set_source_rgb(1, 0.88, 0.4) if k in (1, 2) else c.set_source_rgb(1, 0.95, 0.8)
        c.fill()
        d2.label(c, name, x, y + 100, 46, color=(1, 1, 1), font="Caveat")
    return surf


def s20():
    surf, c = new_canvas(1020)
    d2.bright_room(c, wall=(0.92, 0.88, 0.98))
    d2.bright_rug(c, 700, 990, 420, 100)
    H(c, 700, 975, 1.6, "pray_stand", "calm", kufi=True, **WHITE_SHIRT)
    from v4_bridge import thought_bubble  # noqa
    return surf


def s21():
    surf, c = new_canvas(1021)
    d2.bright_room(c, wall=(0.98, 0.93, 0.82))
    d2.desk(c, 960, 760, 760)
    d2.book_open(c, 960, 620, 1.6)
    glow(c, 960, 640, 300, (1, 0.92, 0.6), 0.35)
    d2.label(c, "«Аль-Фатиха» — смысл", 960, 300, 84, font="Caveat")
    return surf


def s22_bg():
    surf, c = new_canvas(1022)
    d2.bright_room(c)
    d2.day_window(c, 1450, 330, 340, 400)
    d2.bright_rug(c, 760, 990, 420, 100)
    return surf


def s23():
    surf, c = new_canvas(1023)
    d2.bright_room(c, wall=(0.99, 0.9, 0.78))
    d2.day_window(c, 960, 320, 380, 420)
    c.move_to(790, 530); c.line_to(1130, 530); c.line_to(1250, 1000); c.line_to(670, 1000); c.close_path()
    c.set_source_rgba(1, 0.95, 0.7, 0.35); c.fill()
    d2.bright_rug(c, 960, 1000, 460, 100)
    H(c, 960, 985, 1.6, "kneel_dua", "peace", kufi=True, aura=True, **WHITE_SHIRT)
    return surf


def s24():
    surf, c = new_canvas(1024)
    d2.bright_room(c, wall=(0.8, 0.82, 0.9))
    from draw import cloud
    cloud(c, 900, 300, 1.4, rain=True)
    H(c, 880, 885, 1.6, HEAD_DOWN, "sad")
    d2.bright_rug(c, 1600, 900, 220, 50)
    return surf


def s25():
    surf, c = new_canvas(1025)
    d2.sky_day(c)
    d2.grass(c, 720)
    # дом с дверью
    d2.outline_rect(c, 260, 400, 420, 330, (0.98, 0.92, 0.8))
    c.move_to(220, 405); c.line_to(470, 230); c.line_to(720, 405); c.close_path()
    c.set_source_rgb(0.85, 0.35, 0.3); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    d2.outline_rect(c, 430, 560, 90, 170, (0.55, 0.35, 0.2))
    d2.outline_rect(c, 300, 480, 90, 80, (0.6, 0.85, 1.0))
    # река прямо у двери
    c.move_to(-20, 820); c.curve_to(600, 760, 1200, 880, 1960, 790); c.line_to(1960, 1000)
    c.curve_to(1200, 1080, 600, 960, -20, 1020); c.close_path()
    g = cairo.LinearGradient(0, 780, 0, 1020); g.add_color_stop_rgb(0, 0.45, 0.78, 0.98); g.add_color_stop_rgb(1, 0.2, 0.55, 0.88)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    for k in range(9):
        x = 120 + k * 200
        pencil(c, [(x, 880), (x + 50, 870), (x + 100, 882)], lw=4, color=(1, 1, 1), alpha=0.8, passes=1)
    for k in range(5):
        glow(c, 1150 + k * 150, 600 - 30 * math.sin(k), 50, (1, 0.95, 0.6), 0.9)
        d2.label(c, str(k + 1), 1150 + k * 150, 616 - 30 * math.sin(k), 40, color=(0.6, 0.4, 0.1))
    return surf


def s26_bg():
    surf, c = new_canvas(1026)
    d2.sky_day(c)
    d2.soft_cloud(c, 1400, 180, 1.0)
    d2.grass(c, 760)
    c.move_to(-20, 900); c.curve_to(600, 860, 1200, 940, 1960, 880); c.line_to(1960, 1100); c.line_to(-20, 1100); c.close_path()
    g = cairo.LinearGradient(0, 860, 0, 1080); g.add_color_stop_rgb(0, 0.45, 0.78, 0.98); g.add_color_stop_rgb(1, 0.2, 0.55, 0.88)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    d2.tree(c, 260, 780, 1.0)
    return surf


def s27():
    surf, c = new_canvas(1027)
    d2.bright_room(c)
    d2.day_window(c, 1450, 330, 340, 400)
    d2.bright_rug(c, 1300, 990, 420, 100)
    glow(c, 1300, 760, 300, (1, 0.9, 0.55), 0.55)
    H(c, 620, 885, 1.6, "walk", "happy")
    return surf


def s28():
    surf, c = new_canvas(1028)
    d2.sky_day(c)
    d2.grass(c, 860)
    c.move_to(1250, 860); c.line_to(1550, 260); c.line_to(1850, 860); c.close_path()
    c.set_source_rgb(0.6, 0.62, 0.68); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.move_to(1550, 260); c.line_to(1550, 180); c.set_line_width(5); c.stroke()
    c.move_to(1550, 180); c.line_to(1620, 200); c.line_to(1550, 220); c.close_path(); c.set_source_rgb(0.95, 0.3, 0.3); c.fill()
    d2.label(c, "идеально", 1550, 150, 48, font="Caveat")
    d2.sofa(c, 330, 880, col=(0.6, 0.6, 0.65))
    d2.label(c, "никак", 330, 600, 48, font="Caveat")
    H(c, 900, 885, 1.5, "stand", "worried", look=-1)
    return surf


def s29():
    surf, c = new_canvas(1029)
    d2.bright_room(c, wall=(0.85, 0.93, 0.9))
    stone = [(640, 880), (700, 700), (900, 640), (1150, 660), (1280, 760), (1300, 880)]
    from draw import _smooth, hatch
    _smooth(c, stone, closed=True); c.set_source_rgb(0.65, 0.66, 0.7); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    hatch(c, stone, spacing=10, alpha=0.2)
    c.save(); c.translate(980, 655); c.scale(1, 0.35); c.arc(0, 0, 60, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.4, 0.42, 0.46); c.fill()
    for k in range(5):
        y = 200 + k * 85
        c.move_to(980, y); c.curve_to(965, y + 30, 995, y + 30, 980, y)
        c.move_to(980, y); c.curve_to(962, y + 36, 998, y + 36, 980, y)
        c.set_source_rgb(0.35, 0.7, 1.0); c.fill()
    return surf


def s30_bg():
    surf, c = new_canvas(1030)
    d2.sky_day(c, top=(0.98, 0.85, 0.6), bottom=(1, 0.96, 0.85), sun=None)
    d2.grass(c, 860, col=(0.5, 0.78, 0.38))
    c.move_to(860, 1080); c.line_to(940, 860); c.line_to(980, 860); c.line_to(1100, 1080); c.close_path()
    c.set_source_rgb(0.92, 0.8, 0.55); c.fill()
    return surf


def s31():
    surf, c = new_canvas(1031)
    d2.sky_day(c)
    d2.grass(c, 900)
    for i in range(7):
        x0, y0 = 500 + i * 170, 900 - i * 70
        d2.outline_rect(c, x0, y0 - 70, 170, 70 + i * 70, (1, 0.85, 0.45))
        if i == 0:
            check(c, x0 + 85, y0 - 120, 1.2)
    H(c, 585, 830, 1.2, "stand", "happy")
    return surf


def s32():
    surf, c = new_canvas(1032)
    d2.bright_room(c, wall=(0.98, 0.85, 0.8))
    d2.sofa(c, 600, 880)
    H(c, 600, 790, 1.35, "sit_chair", "calm")
    d2.phone(c, 600 + 66 * 1.35, 790 - 130 * 1.35, 44, 76, angle=-0.2)
    d2.outline_rect(c, 1150, 260, 300, 620, (0.75, 0.55, 0.38))  # шкаф
    pencil(c, [(1300, 260), (1300, 880)], lw=3, color=INK, passes=1)
    c.set_source_rgba(0.8, 0.16, 0.22, 0.25); c.rectangle(1160, 500, 130, 160); c.fill()
    d2.label(c, "коврик в шкафу", 1300, 230, 40, font="Caveat")
    d2.outline_rect(c, 1600, 320, 220, 560, (0.85, 0.9, 0.95))  # дверь в ванную
    d2.label(c, "далеко", 1710, 290, 40, font="Caveat")
    return surf


def s33():
    surf, c = new_canvas(1033)
    d2.bright_room(c, wall=(0.88, 0.85, 0.98))
    H(c, 960, 885, 1.7, "hold_front", "worried")
    d2.phone(c, 960, 885 - 126 * 1.7, 70, 120, notif=True)
    for k in range(8):
        a = 2 * math.pi * k / 8
        x, y = 960 + 420 * math.cos(a), 520 + 260 * math.sin(a)
        d2.outline_rect(c, x - 40, y - 40, 80, 80, (1, 1, 1))
        c.arc(x + 36, y - 36, 12, 0, 2 * math.pi); c.set_source_rgb(0.95, 0.25, 0.2); c.fill()
    return surf


def s34():
    surf, c = new_canvas(1034)
    d2.sky_day(c)
    d2.grass(c, 880)
    d2.tree(c, 960, 880, 1.45)
    d2.bubble(c, 860, 700, 200, 80, "намаз", size=46, font="Caveat", fill=(1, 0.9, 0.5))
    for (t, x, y) in (("характер", 620, 380), ("спокойствие", 960, 260), ("решения", 1300, 380)):
        d2.bubble(c, x - 140, y - 50, 280, 80, t, size=40)
    return surf


def s35():
    surf, c = new_canvas(1035)
    d2.bright_room(c, wall=(0.9, 0.9, 0.95))
    for k in range(10):
        a = 2 * math.pi * k / 10
        c.arc(960 + 520 * math.cos(a), 600 + 330 * math.sin(a), 70, 0, 2 * math.pi)
        c.set_source_rgba(0.35, 0.35, 0.4, 0.35); c.fill()
    c.arc(960, 650, 320, 0, 2 * math.pi); c.set_source_rgba(1, 0.92, 0.55, 0.35); c.fill_preserve()
    c.set_source_rgba(1, 0.8, 0.3, 0.9); c.set_line_width(8); c.stroke()
    d2.bright_rug(c, 960, 960, 380, 90)
    H(c, 960, 945, 1.5, "pray_stand", "peace", kufi=True, **WHITE_SHIRT)
    return surf


def s36():
    surf, c = new_canvas(1036)
    d2.bright_room(c, wall=(0.92, 0.95, 0.88))
    c.move_to(760, 300); c.line_to(760, 860); c.curve_to(760, 900, 1160, 900, 1160, 860); c.line_to(1160, 300)
    c.set_source_rgba(0.8, 0.92, 1.0, 0.45); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.rectangle(766, 520, 388, 360); c.set_source_rgba(0.98, 0.8, 0.3, 0.9); c.fill()
    for k in range(6):
        c.arc(960 + random.uniform(-60, 60), 180 + k * 60, 16, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.3); c.fill()
    d2.label(c, "добровольные молитвы", 960, 140, 50, font="Caveat")
    return surf


def s37():
    surf, c = new_canvas(1037)
    d2.bright_room(c, wall=(0.99, 0.92, 0.72))
    d2.day_window(c, 1450, 360, 320, 380)
    d2.bed(c, 410, 700, 640)
    H(c, 560, 718, 1.35, "sit_up", "happy")
    d2.blanket(c, 640, 1050, 655, 700)
    d2.bubble(c, 520, 280, 520, 110, "Альхамдулиллях!", tail=(600, 470), size=52, font="Caveat")
    return surf


def s38():
    surf, c = new_canvas(1038)
    d2.bright_room(c)
    d2.day_window(c, 1450, 330, 340, 400)
    d2.bright_rug(c, 900, 990, 460, 100)
    d2.outline_rect(c, 200, 600, 300, 20, (0.7, 0.48, 0.3))
    d2.phone(c, 350, 590, 120, 22, screen=(0.1, 0.1, 0.12))
    d2.bubble(c, 160, 360, 380, 110, "Будильник: азан", size=42)
    return surf


def s39():
    surf, c = new_canvas(1039)
    d2.bright_room(c, wall=(0.95, 0.9, 0.98))
    d2.desk(c, 1100, 720, 480)
    d2.book_open(c, 1060, 640, 0.8)
    c.arc(1280, 450, 34, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.4); c.fill()
    pencil(c, [(1280, 484), (1280, 720)], lw=6, color=INK, passes=1)
    glow(c, 1150, 560, 260, (1, 0.9, 0.55), 0.45)
    d2.chair(c, 830, 880, 1.3)
    H(c, 830, 880, 1.3, "sit_chair", "calm")
    return surf


def s40():
    surf, c = new_canvas(1040)
    d2.bright_room(c, wall=(0.9, 0.96, 0.9))
    d2.outline_rect(c, 360, 160, 1200, 640, (1, 1, 1))
    days = ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс")
    prayers = ("Фаджр", "Зухр", "Аср", "Магриб", "Иша")
    for j, dname in enumerate(days):
        d2.label(c, dname, 640 + j * 130, 230, 40)
    for i, p in enumerate(prayers):
        d2.label(c, p, 400, 320 + i * 100, 40, center=False)
        for j in range(7):
            x, y = 640 + j * 130, 305 + i * 100
            d2.outline_rect(c, x - 30, y - 30, 60, 60, (0.95, 0.97, 1.0), lw=2)
            if j < 5 or (j == 5 and i < 3):
                check(c, x, y, 0.8)
    return surf


def s41():
    surf, c = new_canvas(1041)
    d2.sky_day(c, top=(0.98, 0.8, 0.55), bottom=(1, 0.95, 0.8), sun=(960, 150))
    d2.grass(c, 900)
    d2.bright_rug(c, 960, 990, 460, 100)
    H(c, 960, 975, 1.7, "kneel_dua", "peace", kufi=True, aura=True, **WHITE_SHIRT)
    return surf


def s42():
    surf, c = new_canvas(1042)
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.35, 0.3, 0.65); g.add_color_stop_rgb(0.55, 0.98, 0.55, 0.4); g.add_color_stop_rgb(1, 1, 0.85, 0.55)
    c.set_source(g); c.paint()
    glow(c, 960, 700, 600, (1, 0.85, 0.5), 0.6)
    c.set_source_rgb(0.92, 0.88, 0.8); c.rectangle(0, 860, 1920, 220); c.fill()
    d2.kaaba(c, 900, 880, 1.4)
    return surf


def s43_bg():
    surf, c = new_canvas(1043)
    d2.bright_room(c, wall=(0.98, 0.9, 0.78))
    d2.day_window(c, 1560, 330, 380, 400)
    c.save(); c.rectangle(1370, 130, 380, 400); c.clip()
    d2.mosque(c, 1560, 560, 0.5)
    c.restore()
    d2.sofa(c, 420, 880)
    d2.bright_rug(c, 1450, 990, 420, 100)
    return surf


def s44():
    surf, c = new_canvas(1044)
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, 0.4, 0.35, 0.7); g.add_color_stop_rgb(0.6, 0.98, 0.6, 0.45); g.add_color_stop_rgb(1, 1, 0.85, 0.6)
    c.set_source(g); c.paint()
    glow(c, 1500, 700, 500, (1, 0.85, 0.5), 0.6)
    d2.grass(c, 880, col=(0.38, 0.62, 0.32))
    d2.mosque(c, 1500, 890, 0.8)
    d2.bright_rug(c, 700, 990, 420, 100)
    H(c, 700, 975, 1.6, "stand", "happy", kufi=True, **WHITE_SHIRT)
    return surf


def s20_fixed():
    surf, c = new_canvas(1020)
    d2.bright_room(c, wall=(0.92, 0.88, 0.98))
    d2.bright_rug(c, 640, 990, 420, 100)
    H(c, 640, 975, 1.6, "pray_stand", "calm", kufi=True, **WHITE_SHIRT)
    sys.path.insert(0, str(ROOT / "v4_anxiety"))
    from scenes_anxiety import thought
    for (tx, ty, what) in ((1150, 260, "phone"), (1500, 420, "cart"), (1250, 620, "food")):
        thought(c, tx, ty, 140, 100, (700, 560), fill=(1, 1, 1))
        if what == "phone":
            d2.phone(c, tx, ty, 50, 90, notif=True)
        elif what == "cart":
            d2.outline_rect(c, tx - 50, ty - 30, 100, 50, (0.8, 0.8, 0.85))
            for d in (-1, 1):
                c.arc(tx + d * 30, ty + 34, 10, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        else:
            c.arc(tx, ty, 40, 0, math.pi); c.set_source_rgb(0.95, 0.6, 0.3); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
    return surf


SCENES = {1: s01, 2: s02_bg, 3: s03, 4: s04, 5: s05, 6: s06, 7: s07, 8: s08, 9: s09, 10: s10, 11: s11, 12: s12_bg,
          13: s13, 14: s14, 15: s15, 16: s16, 17: s17, 18: s18, 19: s19, 20: s20_fixed, 21: s21, 22: s22_bg,
          23: s23, 24: s24, 25: s25, 26: s26_bg, 27: s27, 28: s28, 29: s29, 30: s30_bg, 31: s31, 32: s32, 33: s33,
          34: s34, 35: s35, 36: s36, 37: s37, 38: s38, 39: s39, 40: s40, 41: s41, 42: s42, 43: s43_bg, 44: s44}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    only = {int(a) for a in sys.argv[1:]}
    for n, fn in SCENES.items():
        if only and n not in only:
            continue
        random.seed(n)
        arr = to_numpy(fn(), vignette=0.1, grain=3.0)
        Image.fromarray(arr).save(OUT / f"scene_{n:02d}.png")
        Image.fromarray(arr).resize((640, 360), Image.LANCZOS).save(OUT / f"preview_{n:02d}.jpg", quality=85)
        print("ok", n, flush=True)

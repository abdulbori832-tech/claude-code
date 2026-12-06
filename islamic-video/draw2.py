"""Яркий стиль: детальный персонаж «Хиро» и красочные фоны.

Персонаж использует те же позы (draw.POSES, lerp_pose, walk_pose…), что и простой человечек,
поэтому все анимации работают и с ним.
"""
import math
import random

import cairo

from draw import INK, POSES, _smooth, glow, pencil

SKIN = (0.97, 0.80, 0.64)
SKIN_SH = (0.88, 0.66, 0.52)
HAIR = (0.22, 0.14, 0.09)
SHIRT = (0.10, 0.62, 0.70)
SHIRT_SH = (0.07, 0.48, 0.56)
PANTS = (0.20, 0.27, 0.48)
PANTS_SH = (0.14, 0.20, 0.38)
SHOES = (0.32, 0.20, 0.13)
IRIS = (0.38, 0.22, 0.10)
BLUSH = (0.98, 0.55, 0.55)
KUFI = (0.98, 0.98, 0.96)


def _limb(c, pts, w, color, s):
    """Толстая конечность с контуром."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, col in ((w + 5 * s, INK), (w, color)):
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.set_source_rgb(*col)
        c.set_line_width(lw)
        c.stroke()


def _hand(c, x, y, s, angle=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(1, 0.85)
    c.arc(0, 0, 10 * s, 0, 2 * math.pi)
    c.restore()
    c.set_source_rgb(*SKIN)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(2.5 * s)
    c.stroke()


def _shoe(c, x, y, s, d):
    c.save()
    c.translate(x + d * 8 * s, y - 4 * s)
    c.scale(1, 0.55)
    c.arc(0, 0, 16 * s, 0, 2 * math.pi)
    c.restore()
    c.set_source_rgb(*SHOES)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(2.5 * s)
    c.stroke()


def hero(c, x, y, s=1.0, pose="stand", face="calm", flip=False, kufi=False, shirt=SHIRT, shirt_sh=SHIRT_SH,
         tear=False, aura=False, look=0.0):
    """Детальный персонаж. look: -1…1 — куда смотрят глаза по горизонтали (0 — прямо)."""
    P = pose if isinstance(pose, dict) else POSES[pose]

    def pt(k):
        px, py = P[k]
        return (x + (-px if flip else px) * s, y + py * s)

    if aura:
        glow(c, x, y - 130 * s, 280 * s, (1, 0.85, 0.45), 0.5)
    neck, hip = pt("neck"), pt("hip")
    vx, vy = hip[0] - neck[0], hip[1] - neck[1]
    ln = math.hypot(vx, vy) or 1
    nx, ny = -vy / ln, vx / ln  # перпендикуляр к корпусу
    sh_l = (neck[0] + nx * 24 * s + vx / ln * 8 * s, neck[1] + ny * 24 * s + vy / ln * 8 * s)
    sh_r = (neck[0] - nx * 24 * s + vx / ln * 8 * s, neck[1] - ny * 24 * s + vy / ln * 8 * s)
    facing = 1 if (P["head"][0] * (-1 if flip else 1)) >= 0 else -1
    # задняя рука и нога — чуть темнее
    _limb(c, [hip, pt("rk"), pt("rf")], 20 * s, PANTS_SH, s)
    _shoe(c, *pt("rf"), s, facing)
    _limb(c, [sh_r, pt("re"), pt("rh")], 15 * s, shirt_sh, s)
    _hand(c, *pt("rh"), s)
    # передняя нога
    _limb(c, [hip, pt("lk"), pt("lf")], 20 * s, PANTS, s)
    _shoe(c, *pt("lf"), s, facing)
    # корпус (рубашка)
    torso = [(neck[0] + nx * 26 * s, neck[1] + ny * 26 * s),
             (hip[0] + nx * 22 * s, hip[1] + ny * 22 * s),
             (hip[0] - nx * 22 * s, hip[1] - ny * 22 * s),
             (neck[0] - nx * 26 * s, neck[1] - ny * 26 * s)]
    _smooth(c, torso, closed=True)
    c.set_source_rgb(*shirt)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(3.5 * s)
    c.stroke()
    # пояс и пуговицы
    c.set_source_rgb(*PANTS)
    c.move_to(hip[0] + nx * 22 * s, hip[1] + ny * 22 * s)
    c.line_to(hip[0] - nx * 22 * s, hip[1] - ny * 22 * s)
    c.set_line_width(9 * s)
    c.stroke()
    for k in (0.3, 0.55, 0.8):
        bx, by = neck[0] + vx * k, neck[1] + vy * k
        c.arc(bx, by, 2.6 * s, 0, 2 * math.pi)
        c.set_source_rgb(0.95, 0.95, 0.9)
        c.fill()
    # шея
    _limb(c, [neck, (neck[0] - vx / ln * 6 * s, neck[1] - vy / ln * 6 * s)], 14 * s, SKIN, s)
    # передняя рука
    _limb(c, [sh_l, pt("le"), pt("lh")], 15 * s, shirt, s)
    _hand(c, *pt("lh"), s)
    _head(c, *pt("head"), 40 * s, face, facing if abs(P["head"][0] - P["neck"][0]) > 8 else 0,
          kufi, tear, look)


def _head(c, hx, hy, r, face, turn, kufi, tear, look):
    s = r / 40
    # уши
    for d in (-1, 1):
        if turn and d != -turn:
            continue
        c.arc(hx + d * r * 0.98, hy + r * 0.05, r * 0.2, 0, 2 * math.pi)
        c.set_source_rgb(*SKIN); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5 * s); c.stroke()
    # голова
    c.save(); c.translate(hx, hy); c.scale(1, 1.06); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
    g = cairo.RadialGradient(hx - r * 0.3, hy - r * 0.3, r * 0.2, hx, hy, r * 1.1)
    g.add_color_stop_rgb(0, *SKIN); g.add_color_stop_rgb(1, SKIN_SH[0] + 0.04, SKIN_SH[1] + 0.06, SKIN_SH[2] + 0.06)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(3.5 * s); c.stroke()
    # волосы или куфия
    c.save(); c.translate(hx, hy); c.scale(1, 1.06); c.arc(0, 0, r, 0, 2 * math.pi); c.restore(); c.save(); c.clip()
    if kufi:
        c.rectangle(hx - r * 1.2, hy - r * 1.3, r * 2.4, r * 0.72)
        c.set_source_rgb(*KUFI); c.fill()
        c.set_source_rgba(0.7, 0.7, 0.68, 0.8); c.set_line_width(1.5 * s)
        for i in range(-4, 5):
            c.move_to(hx + i * r * 0.22, hy - r * 1.2); c.line_to(hx + i * r * 0.22, hy - r * 0.6); c.stroke()
        c.move_to(hx - r * 1.2, hy - r * 0.58); c.line_to(hx + r * 1.2, hy - r * 0.58)
        c.set_source_rgb(*INK); c.set_line_width(2.5 * s); c.stroke()
    else:
        c.move_to(hx - r * 1.2, hy - r * 0.15)
        for i in range(9):
            t = i / 8
            xx = hx - r * 1.0 + 2.0 * r * t
            yy = hy - r * (0.35 + 0.14 * (i % 2)) - (turn * (t - 0.5) * r * 0.2)
            c.line_to(xx, yy)
        c.line_to(hx + r * 1.2, hy - r * 0.15); c.line_to(hx + r * 1.2, hy - r * 1.3); c.line_to(hx - r * 1.2, hy - r * 1.3)
        c.close_path(); c.set_source_rgb(*HAIR); c.fill()
        c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(3 * s)
        c.arc(hx - r * 0.2, hy - r * 0.55, r * 0.5, math.pi * 1.15, math.pi * 1.45); c.stroke()
    c.restore()
    # лицо
    fx = hx + turn * r * 0.22
    ey = hy + r * 0.02
    ex = r * 0.36
    lx = look * r * 0.08
    if face in ("calm", "peace", "sleep"):
        c.set_source_rgb(*INK); c.set_line_width(3 * s)
        for d in (-1, 1):
            c.arc(fx + d * ex, ey, r * 0.15, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
            pencil(c, [(fx + d * ex - r * 0.16, ey - r * 0.08), (fx + d * ex + r * 0.12, ey - r * 0.1)], lw=2 * s,
                   color=INK, passes=1)  # ресницы-линия
    else:
        wide = 1.25 if face in ("tired_open", "shock") else 1.0
        for d in (-1, 1):
            c.save(); c.translate(fx + d * ex, ey); c.scale(1, 1.15 * wide); c.arc(0, 0, r * 0.17, 0, 2 * math.pi); c.restore()
            c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.2 * s); c.stroke()
            ix, iy = fx + d * ex + lx + turn * r * 0.04, ey + (r * 0.03 if face != "up" else -r * 0.07)
            c.arc(ix, iy, r * 0.11, 0, 2 * math.pi); c.set_source_rgb(*IRIS); c.fill()
            c.arc(ix, iy, r * 0.055, 0, 2 * math.pi); c.set_source_rgb(0.05, 0.03, 0.02); c.fill()
            c.arc(ix - r * 0.04, iy - r * 0.05, r * 0.035, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
            if face == "sleepy":  # тяжёлые веки
                c.save(); c.translate(fx + d * ex, ey); c.scale(1, 1.15)
                c.arc(0, 0, r * 0.18, math.pi, 2 * math.pi); c.restore()
                c.set_source_rgb(*SKIN_SH); c.fill()
                c.move_to(fx + d * ex - r * 0.18, ey); c.line_to(fx + d * ex + r * 0.18, ey)
                c.set_source_rgb(*INK); c.set_line_width(2.5 * s); c.stroke()
    # брови
    c.set_source_rgb(*HAIR); c.set_line_width(4 * s)
    for d in (-1, 1):
        if face in ("sad", "cry", "worried", "sleepy"):
            a, b = (fx + d * ex - d * r * 0.16, ey - r * 0.38), (fx + d * ex + d * r * 0.14, ey - r * 0.28)
        elif face in ("happy", "smile", "peace"):
            a, b = (fx + d * ex - d * r * 0.16, ey - r * 0.32), (fx + d * ex + d * r * 0.16, ey - r * 0.36)
        else:
            a, b = (fx + d * ex - d * r * 0.16, ey - r * 0.33), (fx + d * ex + d * r * 0.16, ey - r * 0.33)
        c.move_to(*a); c.line_to(*b); c.stroke()
    # нос
    c.set_source_rgb(*SKIN_SH); c.set_line_width(2.5 * s)
    c.move_to(fx + r * 0.02, ey + r * 0.12); c.curve_to(fx + r * 0.1 * (turn or 1), ey + r * 0.28, fx, ey + r * 0.32,
                                                       fx - r * 0.05, ey + r * 0.3); c.stroke()
    # румянец
    for d in (-1, 1):
        c.arc(fx + d * r * 0.55, ey + r * 0.32, r * 0.12, 0, 2 * math.pi)
        c.set_source_rgba(*BLUSH, 0.45); c.fill()
    # рот
    my = ey + r * 0.52
    c.set_source_rgb(*INK); c.set_line_width(3 * s)
    if face in ("smile", "happy", "peace"):
        c.arc(fx, my - r * 0.12, r * 0.2, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
    elif face in ("sad", "cry", "worried"):
        c.arc(fx, my + r * 0.12, r * 0.16, 1.2 * math.pi, 1.8 * math.pi); c.stroke()
    elif face == "sleepy":
        c.save(); c.translate(fx, my); c.scale(1, 0.7); c.arc(0, 0, r * 0.1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.55, 0.2, 0.2); c.fill()
    elif face == "shock":
        c.arc(fx, my, r * 0.1, 0, 2 * math.pi); c.set_source_rgb(0.55, 0.2, 0.2); c.fill()
    else:
        c.move_to(fx - r * 0.14, my); c.line_to(fx + r * 0.14, my); c.stroke()
    if tear or face == "cry":
        tx, ty = fx + ex + r * 0.05, ey + r * 0.25
        c.move_to(tx, ty); c.curve_to(tx - r * 0.12, ty + r * 0.22, tx + r * 0.12, ty + r * 0.22, tx, ty)
        c.set_source_rgba(0.45, 0.75, 1.0, 0.95); c.fill()


# ------------------------------------------------------------------ яркие фоны
def sky_day(c, top=(0.38, 0.70, 0.97), bottom=(0.82, 0.93, 1.0), sun=(1560, 210)):
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bottom)
    c.set_source(g); c.paint()
    if sun:
        glow(c, sun[0], sun[1], 300, (1, 0.95, 0.6), 0.8)
        c.arc(sun[0], sun[1], 70, 0, 2 * math.pi); c.set_source_rgb(1, 0.88, 0.35); c.fill()


def soft_cloud(c, x, y, s=1.0):
    for dx, dy, r in ((-60, 10, 45), (-15, -15, 60), (45, 0, 50), (90, 15, 35)):
        c.arc(x + dx * s, y + dy * s, r * s, 0, 2 * math.pi); c.new_sub_path()
    c.set_source_rgb(1, 1, 1); c.fill()


def grass(c, y=880, col=(0.42, 0.72, 0.32)):
    c.move_to(-20, y)
    for x in range(0, 1981, 80):
        c.line_to(x, y + 10 * math.sin(x / 140))
    c.line_to(1980, 1100); c.line_to(-20, 1100); c.close_path()
    c.set_source_rgb(*col); c.fill()
    rnd = random.Random(4)
    c.set_source_rgba(0.25, 0.5, 0.2, 0.6); c.set_line_width(3)
    for _ in range(140):
        gx, gy = rnd.uniform(0, 1920), rnd.uniform(y + 20, 1080)
        c.move_to(gx, gy); c.line_to(gx + rnd.uniform(-6, 6), gy - rnd.uniform(10, 22)); c.stroke()


def bright_room(c, wall=(0.99, 0.87, 0.72), floor_y=880, floor=(0.80, 0.56, 0.36)):
    c.set_source_rgb(*wall); c.paint()
    # плинтус и пол из досок
    c.set_source_rgb(*floor); c.rectangle(0, floor_y, 1920, 1080 - floor_y); c.fill()
    c.set_source_rgba(0.55, 0.36, 0.22, 0.6); c.set_line_width(3)
    for k in range(1, 6):
        yy = floor_y + k * 40
        c.move_to(0, yy); c.line_to(1920, yy); c.stroke()
    rnd = random.Random(2)
    for k in range(6):
        for _ in range(4):
            xx = rnd.uniform(0, 1920)
            c.move_to(xx, floor_y + k * 40); c.line_to(xx, floor_y + (k + 1) * 40); c.stroke()
    c.set_source_rgb(0.93, 0.93, 0.9); c.rectangle(0, floor_y - 18, 1920, 18); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(3); c.move_to(0, floor_y); c.line_to(1920, floor_y); c.stroke()


def day_window(c, x, y, w=320, h=380, night=False):
    c.save()
    c.rectangle(x - w / 2, y - h / 2, w, h)
    c.clip()
    if night:
        g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2)
        g.add_color_stop_rgb(0, 0.12, 0.12, 0.38); g.add_color_stop_rgb(1, 0.45, 0.28, 0.55)
        c.set_source(g); c.paint()
        rnd = random.Random(1)
        for _ in range(25):
            c.arc(rnd.uniform(x - w / 2, x + w / 2), rnd.uniform(y - h / 2, y + h / 2), rnd.uniform(1, 2.5), 0, 6.3)
            c.set_source_rgb(1, 1, 0.9); c.fill()
        c.arc(x + w * 0.2, y - h * 0.2, 34, 0, 2 * math.pi); c.set_source_rgb(1, 0.92, 0.6); c.fill()
        c.arc(x + w * 0.2 + 16, y - h * 0.2 - 8, 30, 0, 2 * math.pi); c.set_source_rgb(0.18, 0.15, 0.42); c.fill()
    else:
        g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2)
        g.add_color_stop_rgb(0, 0.45, 0.75, 0.98); g.add_color_stop_rgb(1, 0.85, 0.95, 1.0)
        c.set_source(g); c.paint()
        soft_cloud(c, x - w * 0.15, y - h * 0.15, 0.7)
        c.arc(x + w * 0.25, y - h * 0.28, 34, 0, 2 * math.pi); c.set_source_rgb(1, 0.88, 0.35); c.fill()
    c.restore()
    c.set_source_rgb(0.98, 0.98, 0.96); c.set_line_width(18)
    c.rectangle(x - w / 2, y - h / 2, w, h); c.stroke()
    c.set_line_width(10); c.move_to(x, y - h / 2); c.line_to(x, y + h / 2)
    c.move_to(x - w / 2, y); c.line_to(x + w / 2, y); c.stroke()
    c.set_source_rgb(*INK); c.set_line_width(3); c.rectangle(x - w / 2 - 9, y - h / 2 - 9, w + 18, h + 18); c.stroke()


def plant(c, x, y, s=1.0):
    pot = [(x - 40 * s, y - 80 * s), (x + 40 * s, y - 80 * s), (x + 30 * s, y), (x - 30 * s, y)]
    c.move_to(*pot[0])
    for p in pot[1:]:
        c.line_to(*p)
    c.close_path(); c.set_source_rgb(0.85, 0.45, 0.3); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    rnd = random.Random(int(x))
    for k in range(7):
        a = -math.pi / 2 + rnd.uniform(-0.9, 0.9)
        L = rnd.uniform(80, 140) * s
        tx, ty = x + L * math.cos(a), y - 80 * s + L * math.sin(a)
        c.move_to(x, y - 80 * s)
        c.curve_to(x + (tx - x) * 0.3 - 30 * s, y - 80 * s - L * 0.5, tx, ty + 20 * s, tx, ty)
        c.curve_to(tx + 20 * s, ty + 30 * s, x + (tx - x) * 0.3 + 20 * s, y - 80 * s - L * 0.2, x, y - 80 * s)
        c.set_source_rgb(0.3, 0.68, 0.35); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2); c.stroke()


def bright_rug(c, x, y, w=460, h=96):
    pts = [(x - w / 2 + 34, y - h), (x + w / 2 + 34, y - h), (x + w / 2, y), (x - w / 2, y)]
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path(); c.set_source_rgb(0.80, 0.16, 0.22); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
    ins = [(x - w / 2 + 50, y - h + 12), (x + w / 2 + 18, y - h + 12), (x + w / 2 - 12, y - 12), (x - w / 2 + 18, y - 12)]
    c.move_to(*ins[0])
    for p in ins[1:]:
        c.line_to(*p)
    c.close_path(); c.set_source_rgb(0.98, 0.78, 0.25); c.set_line_width(4); c.stroke()
    # михраб-арка на коврике
    cx = x + w / 2 - 30
    c.move_to(cx - 18, y - 22); c.line_to(cx - 18, y - h + 40); c.curve_to(cx - 18, y - h + 22, cx + 30, y - h + 22, cx + 30, y - h + 40)
    c.line_to(cx + 30, y - 22); c.set_source_rgb(0.15, 0.45, 0.35); c.set_line_width(5); c.stroke()

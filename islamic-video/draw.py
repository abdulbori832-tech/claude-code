"""Рисованные сцены в скетч-стиле: ночной фон, золотой свет, человечки.

Все сцены рисуются кодом (pycairo), без нейросетей.
Холст 2304x1296 (запас 20% для эффекта медленного приближения).
Координаты в коде задаются для 1920x1080 и масштабируются.
"""
import math
import random

import cairo
import numpy as np

W, H = 2304, 1296
K = W / 1920  # масштаб логических координат

INK = (0.07, 0.08, 0.09)
CREAM = (0.95, 0.90, 0.80)
CHALK = (0.85, 0.82, 0.74)
GOLD = (1.0, 0.78, 0.42)
GOLD_DEEP = (0.95, 0.62, 0.22)
RED = (0.85, 0.27, 0.22)


# ---------------------------------------------------------------- базовое
def new_canvas(seed):
    random.seed(seed)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.scale(K, K)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    return surf, ctx


def background(ctx, top=(0.05, 0.13, 0.17), bottom=(0.03, 0.07, 0.10), glow_at=None):
    g = cairo.LinearGradient(0, 0, 0, 1080)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bottom)
    ctx.set_source(g)
    ctx.paint()
    if glow_at:
        x, y, r = glow_at
        glow(ctx, x, y, r, (0.20, 0.38, 0.42), 0.35)
    # лёгкая фоновая штриховка «карандашом»
    for _ in range(260):
        x, y = random.uniform(-50, 1970), random.uniform(-50, 1130)
        ln = random.uniform(20, 60)
        ctx.set_source_rgba(0.6, 0.75, 0.78, random.uniform(0.015, 0.04))
        ctx.set_line_width(random.uniform(0.8, 1.6))
        ctx.move_to(x, y)
        ctx.line_to(x + ln, y - ln * 0.9)
        ctx.stroke()


def stars(ctx, n=60, region=(0, 0, 1920, 600)):
    x0, y0, x1, y1 = region
    for _ in range(n):
        x, y = random.uniform(x0, x1), random.uniform(y0, y1)
        r = random.uniform(1.0, 2.6)
        ctx.set_source_rgba(1, 0.95, 0.8, random.uniform(0.35, 0.9))
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()
        if r > 2.2:
            ctx.set_line_width(1)
            ctx.move_to(x - 7, y); ctx.line_to(x + 7, y)
            ctx.move_to(x, y - 7); ctx.line_to(x, y + 7)
            ctx.stroke()


def glow(ctx, x, y, r, color=GOLD, alpha=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *color, alpha)
    g.add_color_stop_rgba(0.35, *color, alpha * 0.45)
    g.add_color_stop_rgba(1, *color, 0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def beam(ctx, top_x, top_w, bot_x, bot_w, bot_y, alpha=0.5, top_y=-60, color=GOLD):
    """Луч света сверху вниз; несколько слоёв дают мягкие края."""
    for i in range(7):
        f = 1 + i * 0.12
        g = cairo.LinearGradient(0, top_y, 0, bot_y)
        a = alpha / 5
        g.add_color_stop_rgba(0, *color, a)
        g.add_color_stop_rgba(0.6, *color, a * 0.7)
        g.add_color_stop_rgba(1, *color, a * 0.25)
        ctx.set_source(g)
        ctx.move_to(top_x - top_w * f / 2, top_y)
        ctx.line_to(top_x + top_w * f / 2, top_y)
        ctx.line_to(bot_x + bot_w * f / 2, bot_y)
        ctx.line_to(bot_x - bot_w * f / 2, bot_y)
        ctx.close_path()
        ctx.fill()
    # пылинки в луче
    for _ in range(70):
        t = random.random()
        cx = top_x + (bot_x - top_x) * t + random.uniform(-0.5, 0.5) * (top_w + (bot_w - top_w) * t)
        cy = top_y + (bot_y - top_y) * t
        ctx.set_source_rgba(1, 0.92, 0.7, random.uniform(0.2, 0.7))
        ctx.arc(cx, cy, random.uniform(0.8, 2.2), 0, 2 * math.pi)
        ctx.fill()


def _smooth(ctx, pts, closed=False):
    """Кривая Катмулла–Рома через точки."""
    if len(pts) < 3:
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        if closed:
            ctx.close_path()
        return
    P = pts + pts[:3] if closed else [pts[0]] + pts + [pts[-1]]
    n = len(pts) if closed else len(pts) - 1
    ctx.move_to(*P[1])
    for i in range(n):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(*c1, *c2, *p2)
    if closed:
        ctx.close_path()


def pencil(ctx, pts, lw=4, color=INK, alpha=1.0, passes=3, jit=1.6, closed=False, smooth=True):
    """Линия «от руки»: несколько чуть смещённых проходов."""
    for k in range(passes):
        jp = [(x + random.uniform(-jit, jit), y + random.uniform(-jit, jit)) for x, y in pts]
        ctx.set_source_rgba(*color, alpha * (0.95 if k == 0 else 0.45))
        ctx.set_line_width(lw * (1 if k == 0 else random.uniform(0.45, 0.7)))
        if smooth:
            _smooth(ctx, jp, closed)
        else:
            ctx.move_to(*jp[0])
            for q in jp[1:]:
                ctx.line_to(*q)
            if closed:
                ctx.close_path()
        ctx.stroke()


def circle_pts(cx, cy, r, n=18, wob=0.02, ry=None):
    ry = ry or r
    return [(cx + r * math.cos(2 * math.pi * i / n) * (1 + random.uniform(-wob, wob)),
             cy + ry * math.sin(2 * math.pi * i / n) * (1 + random.uniform(-wob, wob))) for i in range(n)]


def fill_shape(ctx, pts, rgb, alpha=1.0, outline=INK, lw=3.5, closed=True, smooth=True):
    if smooth:
        _smooth(ctx, pts, closed=True)
    else:
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
    ctx.set_source_rgba(*rgb, alpha)
    ctx.fill()
    if outline:
        pencil(ctx, pts, lw=lw, color=outline, closed=closed, passes=2, smooth=smooth)


def hatch(ctx, clip_pts, spacing=10, angle=45, color=INK, alpha=0.25, lw=1.2, smooth=True):
    ctx.save()
    if smooth:
        _smooth(ctx, clip_pts, closed=True)
    else:
        ctx.move_to(*clip_pts[0])
        for p in clip_pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
    ctx.clip()
    xs = [p[0] for p in clip_pts]; ys = [p[1] for p in clip_pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    d = (x1 - x0) + (y1 - y0)
    a = math.radians(angle)
    ctx.set_line_width(lw)
    t = -d
    while t < d:
        ctx.set_source_rgba(*color, alpha * random.uniform(0.6, 1.2))
        sx, sy = x0 + t, y1
        ctx.move_to(sx + random.uniform(-2, 2), sy)
        ctx.line_to(sx + d * math.cos(a), sy - d * math.sin(a))
        ctx.stroke()
        t += spacing * random.uniform(0.8, 1.2)
    ctx.restore()


def moon(ctx, x, y, r=48):
    glow(ctx, x, y, r * 4, GOLD, 0.25)
    ctx.save()
    ctx.push_group()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgb(1, 0.88, 0.55)
    ctx.fill()
    ctx.set_operator(cairo.OPERATOR_CLEAR)
    ctx.arc(x + r * 0.45, y - r * 0.2, r * 0.85, 0, 2 * math.pi)
    ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint()
    ctx.restore()


def ground(ctx, y=880, color=(0.06, 0.12, 0.14), hill=None):
    pts = [(-40, y + 10)]
    for x in range(0, 1981, 120):
        yy = y + random.uniform(-8, 8)
        if hill:
            hx, hw, hh = hill
            yy -= hh * math.exp(-((x - hx) / hw) ** 2)
        pts.append((x, yy))
    pts += [(1980, 1140), (-40, 1140)]
    ctx.move_to(*pts[0])
    _smooth(ctx, pts[:-2])
    ctx.line_to(1980, 1140); ctx.line_to(-40, 1140); ctx.close_path()
    ctx.set_source_rgb(*color)
    ctx.fill()
    pencil(ctx, pts[1:-2], lw=3, color=CHALK, alpha=0.35)
    hatch(ctx, pts, spacing=14, color=(0, 0, 0), alpha=0.35, smooth=False)


def mosque(ctx, x, base, s=1.0, color=(0.10, 0.20, 0.24), alpha=0.9):
    ctx.set_source_rgba(*color, alpha)
    w = 220 * s
    ctx.rectangle(x - w / 2, base - 90 * s, w, 90 * s)
    ctx.fill()
    ctx.move_to(x - 85 * s, base - 90 * s)
    ctx.curve_to(x - 85 * s, base - 200 * s, x + 85 * s, base - 200 * s, x + 85 * s, base - 90 * s)
    ctx.fill()
    ctx.move_to(x, base - 175 * s); ctx.line_to(x, base - 215 * s)
    ctx.set_line_width(4 * s); ctx.stroke()
    for mx in (x - 150 * s, x + 150 * s):
        ctx.rectangle(mx - 12 * s, base - 260 * s, 24 * s, 260 * s); ctx.fill()
        ctx.move_to(mx - 16 * s, base - 260 * s); ctx.line_to(mx, base - 300 * s); ctx.line_to(mx + 16 * s, base - 260 * s)
        ctx.fill()


# ---------------------------------------------------------------- человечек
POSES = {
    "stand": dict(head=(0, -232), neck=(0, -196), hip=(0, -100), le=(-28, -150), lh=(-38, -105),
                  re=(28, -150), rh=(38, -105), lk=(-18, -50), lf=(-28, 0), rk=(18, -50), rf=(28, 0)),
    "look_up": dict(head=(4, -234), neck=(0, -196), hip=(0, -100), le=(-28, -150), lh=(-36, -105),
                    re=(28, -150), rh=(36, -105), lk=(-18, -50), lf=(-28, 0), rk=(18, -50), rf=(28, 0)),
    "sit_hug": dict(head=(10, -170), neck=(-4, -136), hip=(-24, -24), le=(30, -112), lh=(44, -78),
                    re=(36, -108), rh=(50, -74), lk=(34, -96), lf=(52, 0), rk=(44, -92), rf=(64, 0)),
    "kneel_dua": dict(head=(4, -200), neck=(0, -164), hip=(-14, -72), le=(26, -128), lh=(58, -158),
                      re=(40, -124), rh=(80, -150), lk=(40, -10), lf=(-42, -4), rk=(46, -8), rf=(-36, -2)),
    "walk": dict(head=(6, -232), neck=(2, -196), hip=(0, -100), le=(-30, -150), lh=(-44, -112),
                 re=(32, -148), rh=(52, -116), lk=(-22, -48), lf=(-46, 0), rk=(24, -52), rf=(36, -2)),
    "carry": dict(head=(62, -196), neck=(36, -170), hip=(0, -96), le=(46, -214), lh=(20, -236),
                  re=(60, -210), rh=(36, -238), lk=(-16, -46), lf=(-36, 0), rk=(26, -52), rf=(30, 0)),
    "give": dict(head=(0, -232), neck=(0, -196), hip=(0, -100), le=(-26, -150), lh=(-34, -104),
                 re=(50, -170), rh=(100, -160), lk=(-18, -50), lf=(-28, 0), rk=(18, -50), rf=(28, 0)),
    "sit_chair": dict(head=(0, -222), neck=(0, -186), hip=(-6, -96), le=(34, -146), lh=(64, -128),
                      re=(40, -142), rh=(70, -124), lk=(50, -96), lf=(54, -4), rk=(56, -94), rf=(62, -2)),
    "umbrella": dict(head=(0, -232), neck=(0, -196), hip=(0, -100), le=(-28, -150), lh=(-38, -105),
                     re=(34, -172), rh=(30, -230), lk=(-18, -50), lf=(-28, 0), rk=(18, -50), rf=(28, 0)),
    "hold_front": dict(head=(0, -232), neck=(0, -196), hip=(0, -100), le=(-34, -150), lh=(-18, -126),
                       re=(34, -150), rh=(18, -126), lk=(-18, -50), lf=(-28, 0), rk=(18, -50), rf=(28, 0)),
    "lie": dict(head=(-205, -42), neck=(-168, -40), hip=(-60, -34), le=(-120, -52), lh=(-80, -58),
                re=(-125, -30), rh=(-85, -26), lk=(-10, -48), lf=(40, -36), rk=(-5, -30), rf=(45, -24)),
    "sit_up": dict(head=(-6, -158), neck=(0, -122), hip=(0, -24), le=(-30, -86), lh=(-12, -142),
                   re=(34, -90), rh=(60, -62), lk=(70, -30), lf=(140, -22), rk=(72, -24), rf=(142, -14)),
    "pray_stand": dict(head=(0, -232), neck=(0, -196), hip=(0, -100), le=(-30, -150), lh=(6, -164),
                       re=(30, -148), rh=(-6, -158), lk=(-16, -50), lf=(-24, 0), rk=(16, -50), rf=(24, 0)),
    "run": dict(head=(26, -226), neck=(18, -190), hip=(0, -100), le=(-22, -150), lh=(-50, -126),
                re=(44, -166), rh=(58, -208), lk=(-30, -54), lf=(-64, -14), rk=(32, -56), rf=(30, 0)),
    "wash": dict(head=(10, -228), neck=(4, -192), hip=(0, -100), le=(34, -146), lh=(74, -124),
                 re=(42, -142), rh=(82, -118), lk=(-16, -50), lf=(-24, 0), rk=(16, -50), rf=(24, 0)),
    "old": dict(head=(26, -206), neck=(16, -172), hip=(0, -94), le=(30, -134), lh=(46, -96),
                re=(22, -136), rh=(30, -100), lk=(-12, -48), lf=(-22, 0), rk=(14, -46), rf=(20, 0)),
    "kneel_rest": dict(head=(4, -198), neck=(0, -162), hip=(-14, -72), le=(10, -118), lh=(30, -74),
                       re=(22, -114), rh=(42, -70), lk=(40, -10), lf=(-42, -4), rk=(46, -8), rf=(-36, -2)),
    "ruku": dict(head=(74, -172), neck=(40, -170), hip=(0, -108), le=(34, -136), lh=(24, -62),
                 re=(44, -134), rh=(32, -60), lk=(-2, -52), lf=(-4, 0), rk=(4, -52), rf=(4, 0)),
    "sujud": dict(head=(112, -38), neck=(78, -54), hip=(0, -72), le=(84, -30), lh=(100, -6),
                  re=(92, -28), rh=(108, -4), lk=(42, -8), lf=(-30, -4), rk=(48, -6), rf=(-24, -2)),
    "hand_heart": dict(head=(0, -232), neck=(0, -196), hip=(0, -100), le=(-28, -150), lh=(-38, -105),
                       re=(30, -146), rh=(4, -166), lk=(-18, -50), lf=(-28, 0), rk=(18, -50), rf=(28, 0)),
    "proud": dict(head=(0, -236), neck=(0, -198), hip=(0, -100), le=(-36, -146), lh=(-14, -112),
                  re=(36, -146), rh=(14, -112), lk=(-22, -50), lf=(-34, 0), rk=(22, -50), rf=(34, 0)),
}


def figure(ctx, x, y, s=1.0, pose="stand", face="calm", flip=False, aura=False, tear=False, ink=None):
    P = pose if isinstance(pose, dict) else POSES[pose]
    def pt(k):
        px, py = P[k]
        return (x + (-px if flip else px) * s, y + py * s)
    if aura:
        glow(ctx, x, y - 130 * s, 260 * s, GOLD, 0.45)
    limbs = [("neck", "hip"), ("neck", "le", "lh"), ("neck", "re", "rh"), ("hip", "lk", "lf"), ("hip", "rk", "rf")]
    for lim in limbs:
        pts = [pt(k) for k in lim]
        pencil(ctx, pts, lw=15 * s, color=INK, passes=1, jit=0.6)
    for lim in limbs:
        pts = [pt(k) for k in lim]
        pencil(ctx, pts, lw=9 * s, color=CREAM, passes=1, jit=0.4)
    # ладони
    for k in ("lh", "rh"):
        hx, hy = pt(k)
        ctx.arc(hx, hy, 7 * s, 0, 2 * math.pi)
        ctx.set_source_rgb(*CREAM); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.set_line_width(2.5 * s); ctx.stroke()
    # голова
    hx, hy = pt("head")
    r = 38 * s
    hp = circle_pts(hx, hy, r, n=20, wob=0.015)
    fill_shape(ctx, hp, CREAM, outline=INK, lw=4 * s)
    # тень на голове
    ctx.save()
    ctx.arc(hx, hy, r - 2, 0, 2 * math.pi); ctx.clip()
    ctx.set_line_width(1.3 * s)
    for i in range(9):
        ox = hx + (r * 0.25 if not flip else -r * 0.25) + i * 5 * s * (1 if not flip else -1)
        ctx.set_source_rgba(0.45, 0.38, 0.28, 0.35)
        ctx.move_to(ox, hy + r); ctx.line_to(ox + 20 * s, hy - r * 0.2); ctx.stroke()
    ctx.restore()
    _face(ctx, hx, hy, r, face, flip, tear)


def _face(ctx, hx, hy, r, face, flip, tear):
    d = -1 if flip else 1
    ctx.set_source_rgb(*INK)
    ex = r * 0.32
    eyy = hy - r * 0.08
    if face == "up":
        eyy = hy - r * 0.32
    if face in ("calm", "peace"):
        ctx.set_line_width(r * 0.07)
        for sx in (-1, 1):
            ctx.arc(hx + sx * ex + d * r * 0.05, eyy, r * 0.13, 0.15 * math.pi, 0.85 * math.pi)
            ctx.stroke()
    else:
        for sx in (-1, 1):
            ctx.arc(hx + sx * ex + d * r * 0.05, eyy, r * 0.09, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(r * 0.07)
    my = hy + r * 0.38
    if face in ("sad", "cry"):
        ctx.arc(hx + d * r * 0.05, my + r * 0.18, r * 0.2, 1.15 * math.pi, 1.85 * math.pi); ctx.stroke()
        for sx in (-1, 1):
            ctx.move_to(hx + sx * ex - sx * r * 0.16, eyy - r * 0.34)
            ctx.line_to(hx + sx * ex + sx * r * 0.14, eyy - r * 0.2)
            ctx.stroke()
    elif face in ("smile", "peace", "calm"):
        w = 0.24 if face == "smile" else 0.16
        ctx.arc(hx + d * r * 0.05, my - r * 0.12, r * w, 0.2 * math.pi, 0.8 * math.pi); ctx.stroke()
    elif face == "up":
        ctx.arc(hx + d * r * 0.05, hy + r * 0.12, r * 0.13, 0.2 * math.pi, 0.8 * math.pi); ctx.stroke()
    elif face == "tired":
        ctx.move_to(hx - r * 0.15, my); ctx.line_to(hx + r * 0.2, my + r * 0.04); ctx.stroke()
        for sx in (-1, 1):
            ctx.move_to(hx + sx * ex - r * 0.14, eyy - r * 0.16)
            ctx.line_to(hx + sx * ex + r * 0.14, eyy - r * 0.12); ctx.stroke()
    if tear or face == "cry":
        tx, ty = hx + ex + r * 0.05, eyy + r * 0.22
        ctx.move_to(tx, ty)
        ctx.curve_to(tx - r * 0.12, ty + r * 0.2, tx + r * 0.12, ty + r * 0.2, tx, ty)
        ctx.set_source_rgba(0.55, 0.8, 1.0, 0.95); ctx.fill()


# ---------------------------------------------------------------- предметы
def cloud(ctx, x, y, s=1.0, rain=True, dark=True):
    col = (0.20, 0.25, 0.28) if dark else (0.75, 0.75, 0.72)
    blobs = [(-90, 10, 55), (-35, -25, 70), (35, -20, 62), (95, 12, 50), (0, 25, 60)]
    ctx.new_path()
    for bx, by, br in blobs:
        ctx.arc(x + bx * s, y + by * s, br * s, 0, 2 * math.pi)
        ctx.new_sub_path()
    ctx.set_source_rgb(*col); ctx.fill()
    for bx, by, br in blobs[:4]:
        pencil(ctx, circle_pts(x + bx * s, y + by * s, br * s, 16)[8:17], lw=3, color=CHALK, alpha=0.5, passes=2)
    if rain:
        for _ in range(28):
            rx = x + random.uniform(-120, 120) * s
            ry = y + random.uniform(60, 380) * s
            ctx.set_source_rgba(0.6, 0.75, 0.85, 0.7)
            ctx.set_line_width(2.5)
            ctx.move_to(rx, ry); ctx.line_to(rx - 6, ry + 26); ctx.stroke()


def box(ctx, x, y, w, h, icon=None, color=(0.62, 0.48, 0.32)):
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    fill_shape(ctx, pts, color, outline=INK, lw=3.5, smooth=False)
    hatch(ctx, pts, spacing=9, alpha=0.22, smooth=False)
    cx, cy = x + w / 2, y + h / 2
    ctx.set_line_width(3.5)
    if icon == "pill":
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.6)
        ctx.rectangle(-26, -11, 52, 22); ctx.set_source_rgb(*CREAM); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.stroke()
        ctx.rectangle(0, -11, 26, 22); ctx.set_source_rgb(*RED); ctx.fill()
        ctx.restore()
    elif icon == "heart":
        ctx.move_to(cx, cy + 22)
        ctx.curve_to(cx - 40, cy - 5, cx - 22, cy - 36, cx, cy - 14)
        ctx.curve_to(cx + 22, cy - 36, cx + 40, cy - 5, cx, cy + 22)
        ctx.set_source_rgb(*RED); ctx.fill()
        ctx.set_source_rgb(*INK)
        ctx.move_to(cx, cy - 14); ctx.line_to(cx - 6, cy - 2); ctx.line_to(cx + 5, cy + 6); ctx.line_to(cx, cy + 20)
        ctx.stroke()
    elif icon == "coins":
        for i, (ox, oy) in enumerate([(-14, 8), (10, 4), (-2, -12)]):
            ctx.arc(cx + ox, cy + oy, 14, 0, 2 * math.pi)
            ctx.set_source_rgb(*GOLD); ctx.fill_preserve(); ctx.set_source_rgb(*INK); ctx.stroke()
        ctx.move_to(cx - 30, cy - 26); ctx.line_to(cx + 30, cy + 28); ctx.set_source_rgb(*RED); ctx.stroke()
    elif icon == "door":
        ctx.rectangle(cx - 16, cy - 26, 32, 50); ctx.set_source_rgb(0.4, 0.27, 0.18); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.stroke()
        ctx.arc(cx + 8, cy, 3, 0, 2 * math.pi); ctx.fill()


def rug(ctx, x, y, w=320, h=70):
    pts = [(x - w / 2 + 30, y - h), (x + w / 2 + 30, y - h), (x + w / 2, y), (x - w / 2, y)]
    fill_shape(ctx, pts, (0.55, 0.16, 0.14), outline=INK, smooth=False)
    ctx.set_source_rgba(*GOLD, 0.7); ctx.set_line_width(2.5)
    ins = [(x - w / 2 + 44, y - h + 10), (x + w / 2 + 16, y - h + 10), (x + w / 2 - 10, y - 10), (x - w / 2 + 16, y - 10)]
    ctx.move_to(*ins[0])
    for p in ins[1:]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.stroke()


def quran_stand(ctx, x, y, s=1.0, shine=True):
    if shine:
        glow(ctx, x, y - 90 * s, 230 * s, GOLD, 0.55)
    pencil(ctx, [(x - 50 * s, y), (x + 40 * s, y - 80 * s)], lw=8 * s, color=(0.4, 0.26, 0.15), passes=2)
    pencil(ctx, [(x + 50 * s, y), (x - 40 * s, y - 80 * s)], lw=8 * s, color=(0.4, 0.26, 0.15), passes=2)
    for d in (-1, 1):
        ctx.move_to(x, y - 70 * s)
        ctx.curve_to(x + d * 30 * s, y - 100 * s, x + d * 70 * s, y - 95 * s, x + d * 90 * s, y - 110 * s)
        ctx.line_to(x + d * 80 * s, y - 60 * s)
        ctx.curve_to(x + d * 60 * s, y - 50 * s, x + d * 25 * s, y - 55 * s, x, y - 40 * s)
        ctx.close_path()
        ctx.set_source_rgb(0.98, 0.93, 0.8); ctx.fill_preserve()
        ctx.set_source_rgb(*INK); ctx.set_line_width(3 * s); ctx.stroke()
        for i in range(4):
            yy = y - (88 - i * 10) * s
            ctx.set_source_rgba(0.3, 0.3, 0.3, 0.6); ctx.set_line_width(1.5)
            ctx.move_to(x + d * 15 * s, yy + 4 * s); ctx.line_to(x + d * 70 * s, yy - 4 * s); ctx.stroke()


def window(ctx, x, y, w=260, h=340):
    ctx.save()
    ctx.move_to(x - w / 2, y + h / 2)
    ctx.line_to(x - w / 2, y - h / 2 + w / 2)
    ctx.arc(x, y - h / 2 + w / 2, w / 2, math.pi, 2 * math.pi)
    ctx.line_to(x + w / 2, y + h / 2)
    ctx.close_path()
    path = ctx.copy_path()
    ctx.set_source_rgb(0.04, 0.10, 0.20); ctx.fill_preserve()
    ctx.clip()
    stars(ctx, 25, (x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    moon(ctx, x + 30, y - 40, 40)
    ctx.restore()
    ctx.append_path(path)
    ctx.set_source_rgb(0.30, 0.20, 0.12); ctx.set_line_width(14); ctx.stroke()
    ctx.move_to(x, y - h / 2 + 10); ctx.line_to(x, y + h / 2)
    ctx.move_to(x - w / 2, y + 30); ctx.line_to(x + w / 2, y + 30)
    ctx.set_line_width(6); ctx.stroke()


def birds(ctx, pts, color=INK):
    ctx.set_source_rgba(*color, 0.8); ctx.set_line_width(3)
    for bx, by, bs in pts:
        ctx.move_to(bx - 14 * bs, by - 6 * bs)
        ctx.curve_to(bx - 8 * bs, by - 10 * bs, bx - 3 * bs, by - 6 * bs, bx, by)
        ctx.curve_to(bx + 3 * bs, by - 6 * bs, bx + 8 * bs, by - 10 * bs, bx + 14 * bs, by - 6 * bs)
        ctx.stroke()


def wing(ctx, x, y, s=1.0, flip=False, alpha=0.5):
    d = -1 if flip else 1
    for i in range(6):
        ctx.move_to(x, y)
        ctx.curve_to(x + d * (40 + i * 25) * s, y - (120 - i * 10) * s,
                     x + d * (120 + i * 20) * s, y - (60 - i * 18) * s,
                     x + d * (90 + i * 22) * s, y + (i * 22) * s)
        ctx.set_source_rgba(1, 0.95, 0.85, alpha * (1 - i * 0.1))
        ctx.set_line_width(3)
        ctx.stroke()


def to_numpy(surf, vignette=0.32, grain=5.0):
    """cairo ARGB32 → RGB uint8 + бумажная текстура + виньетка (для яркого стиля — слабее)."""
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    rgb = buf[:, :, [2, 1, 0]].astype(np.float32)
    rng = np.random.default_rng(7)
    noise = rng.normal(0, grain, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1)[:H, :W]
    rgb += noise[:, :, None]
    yy, xx = np.mgrid[0:H, 0:W]
    v = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
    rgb *= (1 - vignette * np.clip(v, 0, 1.6) / 1.6)[:, :, None]
    return np.clip(rgb, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ анимация
def lerp_pose(a, b, t):
    """Плавный переход между позами (имена или словари), t от 0 до 1."""
    A = a if isinstance(a, dict) else POSES[a]
    B = b if isinstance(b, dict) else POSES[b]
    return {k: (A[k][0] + (B[k][0] - A[k][0]) * t, A[k][1] + (B[k][1] - A[k][1]) * t) for k in A}


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def walk_pose(phase, stride=34, lean=4, carry=None):
    """Цикл шага. phase — радианы. carry: 'bags' — руки опущены с сумками, 'cane' — с тростью."""
    sn, cs = math.sin(phase), math.cos(phase)
    bob = 3 * abs(cs)
    lf = (stride * sn, -10 * max(0.0, -cs))
    rf = (-stride * sn, -10 * max(0.0, cs))
    P = dict(
        head=(lean + 4, -232 + bob), neck=(lean, -196 + bob), hip=(0, -100 + bob),
        lf=lf, rf=rf,
        lk=(lf[0] * 0.5 + 8, -50 + bob - 4 * max(0.0, -cs)), rk=(rf[0] * 0.5 + 8, -50 + bob - 4 * max(0.0, cs)),
        le=(-14 * sn, -150 + bob), lh=(-30 * sn, -108 + bob),
        re=(14 * sn, -150 + bob), rh=(30 * sn, -108 + bob),
    )
    if carry == "bags":
        P.update(le=(-16, -150 + bob), lh=(-20, -100 + bob), re=(18, -150 + bob), rh=(22, -100 + bob))
    return P


def run_pose(phase):
    """Цикл бега на месте (беговая дорожка), наклон вперёд, руки согнуты."""
    sn, cs = math.sin(phase), math.cos(phase)
    bob = 6 * abs(sn)
    lf = (40 * sn, -18 * max(0.0, cs))
    rf = (-40 * sn, -18 * max(0.0, -cs))
    return dict(
        head=(26, -228 + bob), neck=(18, -192 + bob), hip=(0, -100 + bob),
        lf=lf, rf=rf,
        lk=(lf[0] * 0.4 + 18, -54 + bob - 10 * max(0.0, cs)), rk=(rf[0] * 0.4 + 18, -54 + bob - 10 * max(0.0, -cs)),
        le=(-24 * sn + 6, -150 + bob), lh=(-30 * sn + 30, -136 + bob),
        re=(24 * sn + 6, -150 + bob), rh=(30 * sn + 30, -136 + bob),
    )


def chest_hole(ctx, x, y, r, fill=0.0, seed=7):
    """Тёмная пустота в груди; fill 0..1 — насколько её заполнил свет."""
    rnd = random.Random(seed)
    pts = [(x + r * (1 + rnd.uniform(-0.18, 0.12)) * math.cos(2 * math.pi * i / 18),
            y + r * (1 + rnd.uniform(-0.18, 0.12)) * math.sin(2 * math.pi * i / 18)) for i in range(18)]
    _smooth(ctx, pts, closed=True)
    ctx.set_source_rgb(0.02, 0.02, 0.03)
    ctx.fill()
    ctx.save()
    _smooth(ctx, pts, closed=True)
    ctx.clip()
    for i in range(5):  # завихрения пустоты
        ctx.set_source_rgba(0.25, 0.3, 0.35, 0.35)
        ctx.set_line_width(1.5)
        ctx.arc(x + rnd.uniform(-3, 3), y + rnd.uniform(-3, 3), r * (0.25 + i * 0.15), rnd.uniform(0, 6), rnd.uniform(0, 6) + 2.5)
        ctx.stroke()
    if fill > 0:
        glow(ctx, x, y, r * 2.2 * fill + 1, GOLD, 0.95)
        ctx.arc(x, y, r * 1.1 * fill, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.92, 0.7, min(1.0, fill * 1.2))
        ctx.fill()
    ctx.restore()
    if fill > 0.6:
        glow(ctx, x, y, r * 3.5, GOLD, 0.5 * (fill - 0.6) / 0.4)
    # светлый «рваный» край — чтобы читалось как дыра, а не как одежда
    pencil(ctx, pts, lw=5, color=CREAM, closed=True, passes=1)
    pencil(ctx, pts, lw=2, color=INK, closed=True, passes=1)

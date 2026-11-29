"""Фирменный стиль канала Ruhum: аватарки (без названия) и баннеры.

Стили аватарок:
  3 «Михраб»     — арка и фонарь, плоская графика, золото на изумруде
  4 «Геометрия»  — исламский орнамент из 8-конечных звёзд со светом в центре
  5 «Закат»      — градиентное небо, силуэт мечети, огонёк души
  6 «Минимализм» — тонкая золотая линия: полумесяц и пламя
Баннеры 2560x1440 (безопасная зона 1546x423 по центру):
  banner_1 — изумруд и золото, орнамент и фонари
  banner_2 — ночной скетч, как в роликах
"""
import math
import random
from pathlib import Path

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import draw

ROOT = Path(__file__).parent
OUT = ROOT / "out"
FONTS = ROOT / "fonts"

GOLD = (0.93, 0.76, 0.45)
GOLD_L = (1.0, 0.88, 0.62)
EMERALD = (0.04, 0.23, 0.21)
EMERALD_D = (0.01, 0.09, 0.08)


# ------------------------------------------------------------------ общее
def surface(w, h, logical_w):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(surf)
    c.scale(w / logical_w, w / logical_w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    return surf, c


def radial_bg(c, cx, cy, r, inner, outer):
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    g.add_color_stop_rgb(0, *inner)
    g.add_color_stop_rgb(1, *outer)
    c.set_source(g)
    c.paint()


def glow(c, x, y, r, color=GOLD_L, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *color, a)
    g.add_color_stop_rgba(0.3, *color, a * 0.45)
    g.add_color_stop_rgba(1, *color, 0)
    c.set_source(g)
    c.arc(x, y, r, 0, 2 * math.pi)
    c.fill()


def star8(c, x, y, r):
    """Путь 8-конечной звезды (два квадрата)."""
    pts = []
    for k in range(16):
        a = -math.pi / 2 + k * math.pi / 8
        rr = r if k % 2 == 0 else r * 0.76
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()


def pattern(c, x0, y0, x1, y1, step, cx, cy, fade_r, alpha=0.18, lw=1.6):
    """Решётка 8-конечных звёзд с затуханием от центра."""
    for gy in np.arange(y0, y1 + step, step):
        for gx in np.arange(x0, x1 + step, step):
            d = math.hypot(gx - cx, gy - cy)
            a = alpha * max(0.0, 1 - d / fade_r) if fade_r else alpha
            if a <= 0.004:
                continue
            c.set_source_rgba(*GOLD, a)
            c.set_line_width(lw)
            star8(c, gx, gy, step * 0.36)
            c.stroke()
            # связки между звёздами
            for dx, dy in ((step / 2, 0), (0, step / 2)):
                c.move_to(gx + dx * 0.72, gy + dy * 0.72)
                c.line_to(gx + dx * 1.28, gy + dy * 1.28)
                c.stroke()


def crescent(c, x, y, r, color=GOLD_L, cut=(0.42, -0.18, 0.84), with_glow=True):
    if with_glow:
        glow(c, x, y, r * 3.2, color, 0.25)
    c.push_group()
    c.arc(x, y, r, 0, 2 * math.pi)
    c.set_source_rgb(*color)
    c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR)
    c.arc(x + r * cut[0], y + r * cut[1], r * cut[2], 0, 2 * math.pi)
    c.fill()
    c.pop_group_to_source()
    c.paint()


def flame_path(c, x, y, h):
    """Капля-пламя: острый верх, круглый низ. (x, y) — центр низа."""
    w = h * 0.42
    c.move_to(x, y - h)
    c.curve_to(x + w * 0.35, y - h * 0.62, x + w, y - h * 0.45, x + w, y - h * 0.18)
    c.curve_to(x + w, y + h * 0.08, x + w * 0.55, y + h * 0.22, x, y + h * 0.22)
    c.curve_to(x - w * 0.55, y + h * 0.22, x - w, y + h * 0.08, x - w, y - h * 0.18)
    c.curve_to(x - w, y - h * 0.45, x - w * 0.35, y - h * 0.62, x, y - h)
    c.close_path()


def soul_flame(c, x, y, h):
    glow(c, x, y - h * 0.35, h * 3.0, GOLD_L, 0.55)
    flame_path(c, x, y, h)
    g = cairo.LinearGradient(0, y - h, 0, y + h * 0.22)
    g.add_color_stop_rgb(0, 1, 0.97, 0.88)
    g.add_color_stop_rgb(1, 1, 0.80, 0.42)
    c.set_source(g)
    c.fill()
    flame_path(c, x, y + h * 0.05, h * 0.5)
    c.set_source_rgba(1, 1, 1, 0.8)
    c.fill()


def pointed_arch(c, cx, base, w, spring, apex):
    x0, x1 = cx - w / 2, cx + w / 2
    c.move_to(x0, base)
    c.line_to(x0, spring)
    c.curve_to(x0, spring - (spring - apex) * 0.55, cx - w * 0.12, apex + (spring - apex) * 0.2, cx, apex)
    c.curve_to(cx + w * 0.12, apex + (spring - apex) * 0.2, x1, spring - (spring - apex) * 0.55, x1, spring)
    c.line_to(x1, base)


def lantern(c, x, top, s=1.0, chain_from=None):
    """Подвесной фонарь-фанус."""
    if chain_from is not None:
        c.set_source_rgba(*GOLD, 0.9)
        c.set_line_width(2.5 * s)
        c.move_to(x, chain_from)
        c.line_to(x, top)
        c.stroke()
    body_top, body_mid, body_bot = top + 46 * s, top + 120 * s, top + 190 * s
    glow(c, x, body_mid, 230 * s, GOLD_L, 0.6)
    # купол
    c.move_to(x - 34 * s, top + 46 * s)
    c.curve_to(x - 30 * s, top + 14 * s, x - 8 * s, top + 4 * s, x, top)
    c.curve_to(x + 8 * s, top + 4 * s, x + 30 * s, top + 14 * s, x + 34 * s, top + 46 * s)
    c.close_path()
    c.set_source_rgb(*GOLD)
    c.fill()
    # корпус (стекло)
    c.move_to(x - 34 * s, body_top)
    c.line_to(x - 52 * s, body_mid)
    c.line_to(x - 34 * s, body_bot)
    c.line_to(x + 34 * s, body_bot)
    c.line_to(x + 52 * s, body_mid)
    c.line_to(x + 34 * s, body_top)
    c.close_path()
    g = cairo.RadialGradient(x, body_mid, 0, x, body_mid, 60 * s)
    g.add_color_stop_rgb(0, 1, 0.97, 0.85)
    g.add_color_stop_rgb(1, 1, 0.72, 0.32)
    c.set_source(g)
    c.fill_preserve()
    c.set_source_rgb(*GOLD)
    c.set_line_width(4 * s)
    c.stroke()
    # рёбра
    c.set_line_width(2.5 * s)
    for dx in (-17, 0, 17):
        c.move_to(x + dx * s, body_top)
        c.line_to(x + dx * 1.4 * s, body_mid)
        c.line_to(x + dx * s, body_bot)
        c.stroke()
    c.move_to(x - 52 * s, body_mid)
    c.line_to(x + 52 * s, body_mid)
    c.stroke()
    # низ
    c.move_to(x - 34 * s, body_bot)
    c.line_to(x + 34 * s, body_bot)
    c.line_to(x + 10 * s, body_bot + 26 * s)
    c.line_to(x - 10 * s, body_bot + 26 * s)
    c.close_path()
    c.set_source_rgb(*GOLD)
    c.fill()
    c.arc(x, body_bot + 34 * s, 7 * s, 0, 2 * math.pi)
    c.fill()


def mosque_silhouette(c, cx, base, s, color):
    c.set_source_rgb(*color)
    # основной купол
    c.rectangle(cx - 170 * s, base - 120 * s, 340 * s, 120 * s)
    c.fill()
    c.move_to(cx - 125 * s, base - 120 * s)
    c.curve_to(cx - 135 * s, base - 270 * s, cx + 135 * s, base - 270 * s, cx + 125 * s, base - 120 * s)
    c.fill()
    c.move_to(cx, base - 238 * s)
    c.line_to(cx, base - 290 * s)
    c.set_line_width(5 * s)
    c.stroke()
    # малые купола
    for d in (-1, 1):
        bx = cx + d * 230 * s
        c.rectangle(bx - 70 * s, base - 80 * s, 140 * s, 80 * s)
        c.fill()
        c.move_to(bx - 55 * s, base - 80 * s)
        c.curve_to(bx - 60 * s, base - 160 * s, bx + 60 * s, base - 160 * s, bx + 55 * s, base - 80 * s)
        c.fill()
    # минареты
    for d in (-1, 1):
        mx = cx + d * 360 * s
        c.rectangle(mx - 16 * s, base - 380 * s, 32 * s, 380 * s)
        c.fill()
        c.rectangle(mx - 26 * s, base - 300 * s, 52 * s, 14 * s)
        c.fill()
        c.move_to(mx - 20 * s, base - 380 * s)
        c.line_to(mx, base - 440 * s)
        c.line_to(mx + 20 * s, base - 380 * s)
        c.fill()


def sparkles(c, n, x0, y0, x1, y1, color=(1, 0.95, 0.8), amax=0.9, rmax=2.4):
    for _ in range(n):
        x, y = random.uniform(x0, x1), random.uniform(y0, y1)
        r = random.uniform(0.8, rmax)
        c.set_source_rgba(*color, random.uniform(0.25, amax))
        c.arc(x, y, r, 0, 2 * math.pi)
        c.fill()


def to_image(surf, w, h, grain=3.0, vignette=0.3):
    buf = np.ndarray((h, w, 4), np.uint8, surf.get_data())
    rgb = buf[:, :, [2, 1, 0]].astype(np.float32)
    if grain:
        rgb += np.random.default_rng(5).normal(0, grain, (h, w))[:, :, None]
    if vignette:
        yy, xx = np.mgrid[0:h, 0:w]
        v = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
        rgb *= (1 - vignette * np.clip(v, 0, 1.5) / 1.5)[:, :, None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


def save_avatar(surf, name):
    img = to_image(surf, 1600, 1600).resize((800, 800), Image.LANCZOS)
    img.save(OUT / f"{name}.png")
    mask = Image.new("L", (800, 800), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 799, 799), fill=255)
    prev = Image.new("RGB", (800, 800), (15, 15, 15))
    prev.paste(img, (0, 0), mask)
    prev.save(OUT / f"{name}_круг.png")


# ------------------------------------------------------------------ аватарки
def avatar_mihrab():
    random.seed(31)
    surf, c = surface(1600, 1600, 1000)
    radial_bg(c, 500, 430, 760, EMERALD, EMERALD_D)
    pattern(c, -80, -80, 1080, 1080, 125, 500, 470, 620, alpha=0.16)
    # арка: внешняя золотая рамка, внутри тёмная ниша со светом
    pointed_arch(c, 500, 900, 520, 470, 150)
    c.close_path()
    c.set_source_rgb(0.02, 0.11, 0.10)
    c.fill()
    c.save()
    pointed_arch(c, 500, 900, 520, 470, 150)
    c.close_path()
    c.clip()
    glow(c, 500, 520, 420, GOLD_L, 0.35)
    c.restore()
    for w, sp, ap, lw in ((520, 470, 150, 9), (566, 470, 116, 3)):
        pointed_arch(c, 500, 900, w, sp, ap)
        c.set_source_rgb(*GOLD)
        c.set_line_width(lw)
        c.stroke()
    lantern(c, 500, 330, 1.25, chain_from=165)
    # пол
    c.set_source_rgb(*GOLD)
    c.set_line_width(6)
    c.move_to(170, 900)
    c.line_to(830, 900)
    c.stroke()
    return surf


def avatar_geometry():
    random.seed(32)
    surf, c = surface(1600, 1600, 1000)
    radial_bg(c, 500, 500, 720, (0.05, 0.09, 0.20), (0.01, 0.02, 0.06))
    glow(c, 500, 500, 520, GOLD_L, 0.22)
    pattern(c, -70, -70, 1070, 1070, 140, 500, 500, 700, alpha=0.32, lw=2.2)
    # большая звезда в центре
    c.set_source_rgb(0.02, 0.04, 0.10)
    star8(c, 500, 500, 250)
    c.fill()
    for r, lw in ((250, 9), (276, 3)):
        star8(c, 500, 500, r)
        c.set_source_rgb(*GOLD)
        c.set_line_width(lw)
        c.stroke()
    c.arc(500, 500, 165, 0, 2 * math.pi)
    c.set_line_width(2.5)
    c.stroke()
    soul_flame(c, 500, 560, 150)
    return surf


def avatar_sunset():
    random.seed(33)
    surf, c = surface(1600, 1600, 1000)
    g = cairo.LinearGradient(0, 0, 0, 1000)
    g.add_color_stop_rgb(0, 0.07, 0.06, 0.22)
    g.add_color_stop_rgb(0.45, 0.30, 0.13, 0.36)
    g.add_color_stop_rgb(0.72, 0.85, 0.42, 0.33)
    g.add_color_stop_rgb(0.88, 1.0, 0.72, 0.42)
    c.set_source(g)
    c.paint()
    sparkles(c, 70, 0, 0, 1000, 420)
    glow(c, 500, 860, 520, (1, 0.8, 0.5), 0.6)
    crescent(c, 720, 220, 62, (1, 0.93, 0.75))
    # огонёк души поднимается над мечетью
    for i in range(40):
        t = i / 40
        x = 500 + math.sin(t * 5) * 18 * t
        y = 540 - t * 150
        c.set_source_rgba(1, 0.93, 0.75, 0.8 * (1 - t))
        c.arc(x, y + 120, 5 * (1 - t) + 1, 0, 2 * math.pi)
        c.fill()
    soul_flame(c, 500, 470, 70)
    mosque_silhouette(c, 500, 880, 0.78, (0.10, 0.05, 0.14))
    c.set_source_rgb(0.10, 0.05, 0.14)
    c.rectangle(0, 878, 1000, 130)
    c.fill()
    return surf


def avatar_minimal():
    random.seed(34)
    surf, c = surface(1600, 1600, 1000)
    radial_bg(c, 500, 480, 720, (0.05, 0.17, 0.15), (0.01, 0.05, 0.05))
    sparkles(c, 45, 100, 100, 900, 900, color=GOLD_L, amax=0.6, rmax=2.0)
    glow(c, 470, 520, 360, GOLD_L, 0.18)
    c.set_source_rgb(*GOLD_L)
    c.set_line_width(16)
    # полумесяц из одной линии: внешняя дуга и внутренняя дуга
    cx, cy, R = 455, 500, 300
    a0, a1 = math.radians(-48), math.radians(48)
    c.arc_negative(cx, cy, R, a0, a1)
    ox, oy = cx + 150, cy - 40
    p1 = (cx + R * math.cos(a1), cy + R * math.sin(a1))
    p0 = (cx + R * math.cos(a0), cy + R * math.sin(a0))
    r2 = math.hypot(p1[0] - ox, p1[1] - oy)
    b1 = math.atan2(p1[1] - oy, p1[0] - ox)
    b0 = math.atan2(p0[1] - oy, p0[0] - ox)
    c.arc(ox, oy, r2, b1, b0)
    c.close_path()
    c.stroke()
    # пламя-капля в объятиях полумесяца, тоже линией
    glow(c, 600, 470, 190, GOLD_L, 0.5)
    c.set_source_rgb(*GOLD_L)
    flame_path(c, 600, 540, 170)
    c.set_line_width(14)
    c.stroke()
    flame_path(c, 600, 545, 70)
    c.fill()
    return surf


# ------------------------------------------------------------------ баннеры
BW, BH = 2560, 1440
SAFE = (507, 508, 2053, 931)  # видно на всех устройствах


def text_layer(img, items):
    """items: (текст, шрифт, цвет, центр-x, верх-y, тень)."""
    img = img.convert("RGBA")
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds, dl = ImageDraw.Draw(sh), ImageDraw.Draw(lay)
    for text, font, col, cx, y, spacing in items:
        w = dl.textlength(text, font=font) + spacing * (len(text) - 1)
        x = cx - w / 2
        for ch in text:
            ds.text((x + 4, y + 6), ch, font=font, fill=(0, 0, 0, 220))
            dl.text((x, y), ch, font=font, fill=col)
            x += dl.textlength(ch, font=font) + spacing
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(lay)
    return img.convert("RGB")


def banner_emerald():
    random.seed(41)
    surf, c = surface(BW, BH, BW)
    radial_bg(c, BW / 2, BH / 2, 1500, EMERALD, EMERALD_D)
    pattern(c, -100, -100, BW + 100, BH + 100, 150, BW / 2, BH / 2, 1500, alpha=0.13)
    glow(c, BW / 2, BH / 2, 700, GOLD_L, 0.16)
    # тонкие золотые линии сверху и снизу безопасной зоны
    for y in (SAFE[1] + 10, SAFE[3] - 10):
        g = cairo.LinearGradient(SAFE[0], 0, SAFE[2], 0)
        g.add_color_stop_rgba(0, *GOLD, 0)
        g.add_color_stop_rgba(0.5, *GOLD, 0.9)
        g.add_color_stop_rgba(1, *GOLD, 0)
        c.set_source(g)
        c.set_line_width(2.5)
        c.move_to(SAFE[0] + 120, y)
        c.line_to(SAFE[2] - 120, y)
        c.stroke()
    for x in (SAFE[0] + 120, SAFE[2] - 120):
        star8(c, x, SAFE[1] + 10, 12)
        c.set_source_rgb(*GOLD)
        c.fill()
        star8(c, x, SAFE[3] - 10, 12)
        c.fill()
    # фонари на цепях по краям (на ТВ и компьютере)
    for x, top, s in ((330, 420, 1.3), (520, 230, 0.9), (2230, 420, 1.3), (2040, 230, 0.9)):
        lantern(c, x, top, s, chain_from=0)
    crescent(c, BW / 2 - 470, 655, 50, GOLD_L)
    img = to_image(surf, BW, BH, grain=2.5, vignette=0.35)
    f_name = ImageFont.truetype(str(FONTS / "Cinzel-SemiBold.ttf"), 190)
    f_tag = ImageFont.truetype(str(FONTS / "CormorantGaramond-Italic.ttf"), 64)
    return text_layer(img, [
        ("RUHUM", f_name, (242, 205, 130), BW / 2 + 40, 545, 18),
        ("Исламская психология  ·  вера  ·  покой души", f_tag, (236, 226, 204), BW / 2, 795, 1),
    ])


def banner_sketch():
    random.seed(42)
    surf, c = surface(BW, BH, 1920)  # логика в координатах 1920 — как сцены роликов
    draw.background(c)
    draw.stars(c, 120, (0, 0, 1920, 760))
    draw.moon(c, 1450, 450, 40)
    draw.ground(c, 690)
    # человечек в дуа и световой след к луне (левее центра, внутри безопасной зоны)
    fx, fy = 545, 655
    draw.glow(c, fx, fy - 120, 220, draw.GOLD, 0.35)
    draw.rug(c, fx, fy + 14, 200, 38)
    draw.figure(c, fx, fy, 0.85, "kneel_dua", "calm")
    chest = (fx + 4, fy - 120)
    pts = [chest, (chest[0] + 260, chest[1] - 60), (1250, 500), (1418, 462)]
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    for i in range(220):
        t = i / 220
        u = 1 - t
        x = u ** 3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t ** 3 * x3 + random.uniform(-6, 6)
        y = u ** 3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t ** 3 * y3 + random.uniform(-4, 4)
        c.set_source_rgba(1, 0.88, 0.6, random.uniform(0.4, 0.95))
        c.arc(x, y, random.uniform(1.0, 3.0) * (1.1 - 0.5 * t), 0, 2 * math.pi)
        c.fill()
    draw.glow(c, *chest, 40, (1, 0.92, 0.7), 0.9)
    img = to_image(surf, BW, BH, grain=3.5, vignette=0.3)
    f_name = ImageFont.truetype(str(FONTS / "CormorantGaramond-SemiBold.ttf"), 210)
    f_tag = ImageFont.truetype(str(FONTS / "Neucha.ttf"), 58)
    return text_layer(img, [
        ("Ruhum", f_name, (255, 214, 140), 1420, 545, 4),
        ("исламская психология · вера · покой души", f_tag, (240, 232, 214), 1420, 800, 0),
    ])


def save_banner(img, name):
    img.save(OUT / f"{name}.jpg", quality=92)
    # предпросмотр: как баннер выглядит на телефоне (центральная полоса) и на ТВ (весь)
    phone = img.crop(SAFE).resize((1546 // 2, 423 // 2), Image.LANCZOS)
    full = img.resize((1280, 720), Image.LANCZOS)
    d = ImageDraw.Draw(full)
    s = [v / 2 for v in SAFE]
    d.rectangle(s, outline=(255, 80, 80), width=2)
    sheet = Image.new("RGB", (1280, 720 + 240), (20, 20, 20))
    sheet.paste(full, (0, 0))
    sheet.paste(phone, ((1280 - phone.width) // 2, 735))
    sheet.save(OUT / f"{name}_предпросмотр.jpg", quality=85)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    save_avatar(avatar_mihrab(), "ruhum_avatar_3_mihrab")
    save_avatar(avatar_geometry(), "ruhum_avatar_4_geometria")
    save_avatar(avatar_sunset(), "ruhum_avatar_5_zakat")
    save_avatar(avatar_minimal(), "ruhum_avatar_6_minimalizm")
    save_banner(banner_emerald(), "ruhum_banner_1_izumrud")
    save_banner(banner_sketch(), "ruhum_banner_2_sketch")
    print("ok")

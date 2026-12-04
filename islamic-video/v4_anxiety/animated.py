"""Анимации ролика о тревоге. ANIMATED = {номер сцены: функция(ctx, t)}, t от 0 до 1."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

from draw import (CHALK, GOLD, INK, RED, cloud, ease, figure, glow, lerp_pose, pencil, walk_pose)  # noqa: E402
from scenes_anxiety import globe, sack, sea_wall  # noqa: E402


def heartbeat(c, t):
    """3: человечек не спит, сердце колотится, секунды на часах бегут."""
    phase = t * 2 * math.pi * 14  # частый пульс
    beat = max(0.0, math.sin(phase)) ** 6
    x, y = 1180, 360
    r = 70 * (1 + 0.25 * beat)
    glow(c, x, y, r * 2.4, (1, 0.35, 0.3), 0.35 + 0.35 * beat)
    c.move_to(x, y + r * 0.6)
    c.curve_to(x - r * 1.2, y - r * 0.1, x - r * 0.6, y - r, x, y - r * 0.35)
    c.curve_to(x + r * 0.6, y - r, x + r * 1.2, y - r * 0.1, x, y + r * 0.6)
    c.set_source_rgb(*RED)
    c.fill()
    # линия пульса
    pts = []
    for i in range(60):
        px = 1320 + i * 9
        k = (i / 60 + t * 6) % 1
        py = 360 - (90 if 0.45 < k < 0.5 else (-40 if 0.5 < k < 0.55 else 0))
        pts.append((px, py))
    pencil(c, pts, lw=4, color=(1, 0.45, 0.4), alpha=0.9, passes=1, smooth=False)
    # часы с бегущими секундами
    c.select_font_face("DejaVu Sans")
    c.set_font_size(54)
    c.set_source_rgb(0.55, 0.95, 0.85)
    c.move_to(300, 300)
    secs = int(t * 12)
    c.show_text(f"3:{7 + secs // 6:02d}")


def release_world(c, t):
    """11: человечек опускает тяжёлый мир, и тот уходит вверх, в свет; человечек выпрямляется."""
    x, y, s = 960, 905, 1.45
    k = ease((t - 0.15) / 0.5)
    pose = lerp_pose("carry", "proud", k)
    gy = (y - 236 * s - 150) - 560 * ease((t - 0.2) / 0.7)
    gx = x + 30 * s * (1 - k)
    globe(c, gx, gy, 150 * (1 - 0.4 * k))
    if t > 0.3:
        glow(c, gx, gy, 260, GOLD, 0.4 * min(1, (t - 0.3) / 0.3))
    figure(c, x, y, s, pose, "tired" if k < 0.5 else "peace", aura=k > 0.8)


def birds_day(c, t):
    """13: утром птицы вылетают из гнезда, а к вечеру возвращаются (взмахи крыльев)."""
    nest = (520, 470)
    for i in range(4):
        u = (t * 1.0 + i * 0.07) % 1.0
        # туда — первая половина, обратно — вторая
        if u < 0.5:
            p = ease(u / 0.5)
            x = nest[0] + (1500 + i * 60 - nest[0]) * p
            y = nest[1] - 260 * math.sin(math.pi * p) - i * 30
        else:
            p = ease((u - 0.5) / 0.5)
            x = 1500 + i * 60 + (nest[0] - 1500 - i * 60) * p
            y = nest[1] - 180 * math.sin(math.pi * p) - i * 20
        flap = math.sin(t * 2 * math.pi * 18 + i) * 14
        s = 1.6
        c.set_source_rgb(*INK)
        c.set_line_width(4)
        c.move_to(x - 22 * s, y - flap)
        c.curve_to(x - 12 * s, y - 10 - flap * 0.5, x - 4 * s, y - 6, x, y)
        c.curve_to(x + 4 * s, y - 6, x + 12 * s, y - 10 - flap * 0.5, x + 22 * s, y - flap)
        c.stroke()
        if u > 0.5:  # возвращаются сытыми — с веточкой/зерном
            c.arc(x, y + 6, 4, 0, 2 * math.pi)
            c.set_source_rgb(0.9, 0.75, 0.3)
            c.fill()


def tie_camel(c, t):
    """16: человечек привязывает верблюдицу к колышку и спокойно уходит."""
    y, s = 905, 1.3
    if t < 0.4:
        x = 880
        k = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 3)
        pose = lerp_pose("give", "hold_front", k)
        figure(c, x, y, s, pose, "calm", flip=True)
    else:
        u = (t - 0.4) / 0.6
        x = 880 + 760 * ease(u)
        figure(c, x, y, s, walk_pose((t - 0.4) * 2 * math.pi * 7), "peace")


def sea_part(c, t):
    """25: море расступается, посередине появляется светящаяся дорога (без персонажей)."""
    k = ease(t / 0.75)
    gap = 40 + 520 * k
    top = 470
    # светящаяся дорога
    if k > 0.1:
        glow(c, 960, 860, 200 + 300 * k, GOLD, 0.5 * k)
        c.move_to(960 - gap * 0.35, 1080)
        c.line_to(960 - 30, 620)
        c.line_to(960 + 30, 620)
        c.line_to(960 + gap * 0.35, 1080)
        c.close_path()
        c.set_source_rgba(1, 0.85, 0.5, 0.55 * k)
        c.fill()
    sea_wall(c, -40, 960 - gap / 2, top - 60 * k, 1080, -1)
    sea_wall(c, 960 + gap / 2, 1960, top - 60 * k, 1080, 1)
    # брызги у краёв
    rnd = random.Random(int(t * 40))
    for _ in range(30):
        side = rnd.choice((-1, 1))
        x = 960 + side * gap / 2 + rnd.uniform(-20, 20)
        yy = rnd.uniform(top, 1000)
        c.set_source_rgba(0.9, 0.97, 1.0, 0.7)
        c.arc(x, yy, rnd.uniform(2, 5), 0, 2 * math.pi)
        c.fill()


def dua_unload(c, t):
    """29: человечек опускается в дуа — тяжёлый мешок соскальзывает с плеч, сверху льётся свет."""
    x, y, s = 960, 945, 1.45
    k = ease(t / 0.4)
    pose = lerp_pose("kneel_rest", "kneel_dua", k)
    off = ease((t - 0.35) / 0.4)
    glow(c, x, y - 160 * s, 160 + 240 * off, GOLD, 0.45 * off)
    sack(c, x - 70 * s - 220 * off, y - 140 * s + 120 * off, 1.1, alpha=1 - 0.8 * off)
    figure(c, x, y, s, pose, "calm" if off < 0.6 else "peace")


def prayer(c, t):
    """37: намаз: стояние → поясной поклон → земной поклон (и задержка в суджуде)."""
    x, y, s = 960, 945, 1.45
    if t < 0.25:
        pose = "pray_stand"
    elif t < 0.45:
        pose = lerp_pose("pray_stand", "ruku", ease((t - 0.25) / 0.2))
    elif t < 0.55:
        pose = "ruku"
    elif t < 0.75:
        pose = lerp_pose("ruku", "sujud", ease((t - 0.55) / 0.2))
    else:
        pose = "sujud"
    if t > 0.75:
        glow(c, x + 110 * s, y - 40 * s, 220, GOLD, 0.5 * min(1, (t - 0.75) / 0.15))
    figure(c, x, y, s, pose, "peace")


def storm_clears(c, t):
    """39: рука на сердце — тревожные тучи над головой расходятся, становится светло."""
    x, y, s = 960, 905, 1.5
    k = ease((t - 0.2) / 0.6)
    glow(c, x, y - 300, 200 + 500 * k, GOLD, 0.55 * k)
    for i, (dx, dy) in enumerate(((-160, -620), (0, -680), (170, -610), (-60, -560), (90, -540))):
        side = -1 if dx <= 0 else 1
        cx = x + dx + side * 900 * k
        cy = y + dy - 60 * k
        if k < 0.98:
            cloud(c, cx, cy, 0.9, rain=k < 0.3, dark=True)
    pose = lerp_pose("stand", "hand_heart", ease(t / 0.25))
    figure(c, x, y, s, pose, "sad" if k < 0.4 else ("calm" if k < 0.8 else "peace"))
    if k > 0.6:
        glow(c, x + 4, y - 160 * s, 90, (1, 0.75, 0.55), 0.6 * (k - 0.6) / 0.4)


ANIMATED = {3: heartbeat, 11: release_world, 13: birds_day, 16: tie_camel, 25: sea_part, 29: dua_unload,
            37: prayer, 39: storm_clears}

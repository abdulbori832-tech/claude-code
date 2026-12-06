"""Анимации ролика о намазе (яркий стиль). ANIMATED = {сцена: функция(ctx, t)}, t от 0 до 1."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

import draw2 as d2  # noqa: E402
from draw import ease, glow, lerp_pose, walk_pose  # noqa: E402

WHITE = dict(shirt=(0.98, 0.98, 0.96), shirt_sh=(0.85, 0.85, 0.82))
ARMS_OPEN = dict(head=(0, -234), neck=(0, -196), hip=(0, -100), le=(-50, -200), lh=(-80, -250), re=(50, -200),
                 rh=(80, -250), lk=(-18, -50), lf=(-28, 0), rk=(18, -50), rf=(28, 0))


def _lerp(a, b, t):
    return a + (b - a) * t


def back_to_sleep(c, t):
    """2: будильник звенит, персонаж ложится обратно: «Ещё пять минут…»."""
    shake = 0.12 * math.sin(t * 2 * math.pi * 30) if t < 0.85 else 0
    d2.alarm(c, 1195, 680, ring=1.0 if t < 0.85 else 0.0, shake=shake)
    k = ease((t - 0.15) / 0.4)
    pose = lerp_pose("sit_up", "lie", k)
    x, y = _lerp(560, 746, k), _lerp(718, 702, k)
    d2.hero(c, x, y, _lerp(1.35, 1.2, k), pose, "sleepy" if k < 0.7 else "sleep")
    d2.blanket(c, _lerp(640, 560, k), 1050, _lerp(655, 640, k), 700)
    if t > 0.55:
        d2.bubble(c, 460, 380, 470, 110, "Ещё пять минут…", tail=(560, 600), size=46)


def untie_knots(c, t):
    """12: три узла развязываются: проснулся с зикром → омовение → намаз; бодрое утро."""
    untied = [i for i, th in enumerate((0.18, 0.45, 0.72)) if t > th]
    if t < 0.18:
        d2.hero(c, 746, 702, 1.2, "lie", "sleep")
        d2.blanket(c, 560, 1050, 640, 700)
    elif t < 0.45:
        d2.hero(c, 560, 718, 1.35, "sit_up", "calm")
        d2.blanket(c, 640, 1050, 655, 700)
        d2.bubble(c, 380, 230, 470, 100, "Альхамдулиллях", tail=(540, 470), size=46, font="Caveat")
    else:
        d2.blanket(c, 560, 1050, 680, 700)
        k = ease((t - 0.72) / 0.2)
        pose = lerp_pose("pray_stand", ARMS_OPEN, k) if t > 0.72 else "wash"
        d2.hero(c, 1220, 885, 1.5, pose, "happy" if t > 0.72 else "peace", kufi=t > 0.72, **(WHITE if t > 0.72 else {}))
        if t < 0.72:  # капли воды — омовение
            rnd = random.Random(int(t * 50))
            for _ in range(8):
                c.arc(1300 + rnd.uniform(-30, 30), 700 + rnd.uniform(0, 120), 5, 0, 2 * math.pi)
                c.set_source_rgba(0.4, 0.75, 1.0, 0.9); c.fill()
    if t > 0.72:
        glow(c, 1220, 650, 300, (1, 0.9, 0.5), 0.45 * ease((t - 0.72) / 0.2))
    d2.rope_knots(c, [(300, 560), (420, 470), (560, 440), (700, 470)], [0.2, 0.5, 0.8], untied=untied)
    for i, lbl in enumerate(("зикр", "омовение", "намаз")):
        if i in untied:
            x = (330, 560, 700)[i]
            d2.label(c, lbl, x, 400 - (i == 1) * 30, 44, font="Caveat", color=(0.6, 0.35, 0.1))


def dialogue(c, t):
    """22: в молитве — слова раба поднимаются, сверху опускаются ответы."""
    d2.hero(c, 760, 975, 1.6, "pray_stand", "peace", kufi=True, **WHITE)
    lines = [("«Хвала Аллаху, Господу миров»", False), ("«Мой раб восхвалил Меня»", True),
             ("«Милостивому, Милосердному»", False), ("«Мой раб превознёс Меня»", True)]
    for i, (txt, reply) in enumerate(lines):
        t0 = i * 0.24
        if t < t0:
            continue
        k = ease((t - t0) / 0.18)
        alpha_fill = (1, 0.92, 0.6) if reply else (1, 1, 1)
        final_y = (560, 420, 280, 140)[i]
        if reply:
            x, y = 1080, _lerp(-120, final_y, k)
        else:
            x, y = 900, _lerp(720, final_y, k)
        if reply:
            glow(c, x + 330, y + 50, 220, (1, 0.9, 0.5), 0.35 * k)
        d2.bubble(c, x, y, 660, 100, txt, fill=alpha_fill, size=40, font="Caveat")


def wash_river(c, t):
    """26: персонаж умывается у реки — тёмные пятна исчезают, считаем пять раз."""
    x, y, s = 1000, 860, 1.55
    phase = math.sin(t * 2 * math.pi * 5)
    pose = lerp_pose("wash", "hold_front", 0.5 + 0.5 * phase)
    d2.hero(c, x, y, s, pose, "peace")
    times = min(5, int(t * 5.5) + 1)
    rnd = random.Random(7)
    for k in range(9):  # пятна на рубашке исчезают
        sx, sy = x + rnd.uniform(-18, 18) * s, y - rnd.uniform(110, 190) * s
        a = max(0.0, 0.85 - t * 1.1)
        if a > 0:
            c.arc(sx, sy, rnd.uniform(5, 9) * s, 0, 2 * math.pi)
            c.set_source_rgba(0.15, 0.13, 0.12, a); c.fill()
    rnd2 = random.Random(int(t * 40))
    for _ in range(12):  # брызги
        c.arc(x + 110 + rnd2.uniform(-60, 60), y - 120 + rnd2.uniform(-80, 60), rnd2.uniform(3, 7), 0, 2 * math.pi)
        c.set_source_rgba(0.45, 0.78, 1.0, 0.85); c.fill()
    for k in range(times):
        glow(c, 1300 + k * 110, 260, 50, (1, 0.95, 0.6), 0.9)
        d2.label(c, str(k + 1), 1300 + k * 110, 276, 44, color=(0.6, 0.4, 0.1))
    if t > 0.85:
        glow(c, x, y - 150 * s, 260, (1, 1, 0.85), 0.5 * (t - 0.85) / 0.15)


def run_to_you(c, t):
    """30: персонаж делает шаг — а свет мчится к нему навстречу («прихожу бегом»)."""
    hx = _lerp(900, 980, ease(t / 0.45))
    d2.hero(c, hx, 1010, 1.5, walk_pose(t * 2 * math.pi * 1.5) if t < 0.45 else "stand",
            "happy" if t > 0.6 else "calm", look=0)
    k = ease((t - 0.25) / 0.45)
    lx, ly = _lerp(960, hx + 60, k), _lerp(860, 760, k)
    r = _lerp(30, 420, k)
    glow(c, lx, ly, r * 1.6, (1, 0.9, 0.5), 0.75)
    c.arc(lx, ly, r * 0.25, 0, 2 * math.pi)
    c.set_source_rgba(1, 1, 0.9, 0.9); c.fill()
    if t > 0.1:
        d2.label(c, "один шаг", hx - 40, 640, 48, font="Caveat", color=(0.5, 0.3, 0.1))
    if 0.4 < t:
        d2.label(c, "навстречу — бегом", 1350, 560, 56, font="Caveat", color=(0.75, 0.45, 0.05))


def adhan_call(c, t):
    """43: звучит азан — персонаж встаёт с дивана и идёт к коврику."""
    for k in range(4):  # звуковые волны от минарета в окне
        r = 30 + ((t * 3 + k * 0.25) % 1) * 160
        c.arc(1560, 260, r, -0.9, 0.9)
        c.set_source_rgba(1, 1, 1, max(0, 0.8 - r / 220)); c.set_line_width(6); c.stroke()
        c.arc(1560, 260, r, math.pi - 0.9, math.pi + 0.9); c.stroke()
    if t < 0.2:
        d2.hero(c, 420, 790, 1.35, "sit_chair", "calm", look=1)
    elif t < 0.32:
        k = ease((t - 0.2) / 0.12)
        d2.hero(c, _lerp(420, 470, k), _lerp(790, 885, k), _lerp(1.35, 1.45, k), lerp_pose("sit_chair", "stand", k),
                "happy")
    elif t < 0.82:
        k = (t - 0.32) / 0.5
        d2.hero(c, _lerp(470, 1450, k), _lerp(885, 975, k), 1.45, walk_pose(t * 2 * math.pi * 9), "happy")
    else:
        d2.hero(c, 1450, 975, 1.45, "pray_stand", "peace", kufi=True, **WHITE)
        glow(c, 1450, 760, 260, (1, 0.9, 0.55), 0.45 * min(1, (t - 0.82) / 0.1))


ANIMATED = {2: back_to_sleep, 12: untie_knots, 22: dialogue, 26: wash_river, 30: run_to_you, 43: adhan_call}

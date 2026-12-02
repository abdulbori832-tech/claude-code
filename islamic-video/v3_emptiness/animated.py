"""Анимированные персонажи ролика о пустоте.

ANIMATED = {номер сцены: функция(ctx, t)}, t от 0 до 1 — доля длительности сцены.
Фон берётся из scenes/scene_XX.png, персонаж рисуется поверх в каждом кадре.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from draw import (CHALK, CREAM, GOLD, INK, chest_hole, ease, figure, fill_shape, glow, lerp_pose,  # noqa: E402
                  pencil, run_pose, walk_pose)


def dua_fill(c, t):
    """8: человечек на коврике медленно поднимает руки, пустота наполняется светом."""
    x, y, s = 960, 945, 1.45
    k = ease((t - 0.2) / 0.35)
    pose = lerp_pose("kneel_rest", "kneel_dua", k)
    fill = ease((t - 0.45) / 0.5)
    if fill > 0:
        glow(c, x, y - 140 * s, 200 + 260 * fill, GOLD, 0.35 * fill)
    figure(c, x, y, s, pose, "calm" if t < 0.75 else "peace")
    nx, ny = pose["neck"]
    hx, hy = pose["hip"]
    cx, cy = x + (nx + (hx - nx) * 0.35) * s, y + (ny + (hy - ny) * 0.35) * s
    chest_hole(c, cx, cy, 28, fill=fill)


def treadmill(c, t):
    """11: бег на дорожке за морковкой «ещё», которая висит перед носом и не приближается."""
    x, y, s = 930, 880, 1.35
    phase = t * 2 * math.pi * 16
    pose = run_pose(phase)
    # морковка на удочке, закреплённой на голове
    hx, hy = x + pose["head"][0] * s, y + pose["head"][1] * s
    tip = (hx + 230, hy - 70)
    pencil(c, [(hx - 4, hy - 38), (hx + 100, hy - 80), tip], lw=4, color=(0.45, 0.3, 0.15), passes=1)
    sw = 14 * math.sin(phase * 0.5)
    cx, cy = tip[0] + sw, tip[1] + 110
    pencil(c, [tip, (cx, cy - 30)], lw=2, color=CHALK, passes=1)
    c.move_to(cx - 14, cy - 30)
    c.line_to(cx + 14, cy - 30)
    c.line_to(cx + 2, cy + 40)
    c.close_path()
    c.set_source_rgb(0.95, 0.5, 0.15)
    c.fill_preserve()
    c.set_source_rgb(*INK)
    c.set_line_width(2.5)
    c.stroke()
    for dx in (-6, 0, 6):
        pencil(c, [(cx + dx, cy - 30), (cx + dx * 2, cy - 52)], lw=3, color=(0.35, 0.65, 0.3), passes=1)
    figure(c, x, y, s, pose, "tired")
    nx, ny = pose["neck"]
    px, py = pose["hip"]
    chest_hole(c, x + (nx + (px - nx) * 0.35) * s, y + (ny + (py - ny) * 0.35) * s, 22)
    # линии скорости на ленте
    for i in range(4):
        lx = 700 + ((i * 140 - t * 2400) % 520)
        pencil(c, [(lx, 893), (lx + 50, 893)], lw=3, color=CHALK, alpha=0.5, passes=1)


def road_walk(c, t):
    """18: идёт по дороге навстречу рассвету, удаляясь от зрителя."""
    u = ease(t) * 0.9 + t * 0.1
    x = 1010 + 422 * u
    y = 1050 - 250 * u
    s = 1.35 - 0.75 * u
    phase = t * 2 * math.pi * 9
    glow(c, x, y - 120 * s, 200 * s, GOLD, 0.25)
    figure(c, x, y, s, walk_pose(phase), "calm")


def help_old_man(c, t):
    """21: помогает пожилому человеку нести сумки, идут вместе слева направо."""
    x = 250 + 900 * t
    y, s = 905, 1.25
    # пожилой человек с тростью
    ph = t * 2 * math.pi * 7
    old = walk_pose(ph, stride=18, lean=18)
    old["head"] = (old["head"][0] + 14, old["head"][1] + 22)
    old["neck"] = (old["neck"][0] + 10, old["neck"][1] + 20)
    old["re"], old["rh"] = (28, -140), (44, -100)
    ox = x + 190
    cane_top = (ox + 44 * s, y - 100 * s)
    cane_bot = (ox + (56 + 6 * math.sin(ph)) * s, y)
    figure(c, ox, y, s, old, "smile")
    pencil(c, [cane_top, cane_bot], lw=6, color=(0.4, 0.26, 0.14), passes=1)
    c.set_source_rgb(0.85, 0.85, 0.85)  # седая борода
    c.arc(ox + old["head"][0] * s + 6, y + old["head"][1] * s + 34, 16, 0, math.pi)
    c.fill()
    # помощник с сумками
    hp = walk_pose(ph, stride=26, carry="bags")
    figure(c, x, y, s, hp, "smile")
    for hk in ("lh", "rh"):
        bx, by = x + hp[hk][0] * s, y + hp[hk][1] * s
        fill_shape(c, [(bx - 26, by + 8), (bx + 26, by + 8), (bx + 22, by + 78), (bx - 22, by + 78)],
                   (0.85, 0.82, 0.72), outline=INK, lw=3, smooth=False)
        pencil(c, [(bx - 14, by + 10), (bx, by - 4), (bx + 14, by + 10)], lw=3, color=INK, passes=1)
    # сердце светится у помощника
    glow(c, x + 4, y - 150 * s, 110, (1, 0.8, 0.55), 0.4)
    c.arc(x + 4, y - 150 * s, 10, 0, 2 * math.pi)
    c.set_source_rgb(1, 0.92, 0.7)
    c.fill()


ANIMATED = {8: dua_fill, 11: treadmill, 18: road_walk, 21: help_old_man}

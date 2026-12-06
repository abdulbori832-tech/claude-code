"""Пробные кадры яркого стиля для ролика о намазе."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

import cairo  # noqa: E402
from PIL import Image  # noqa: E402

import draw2 as d2  # noqa: E402
from draw import INK, glow, new_canvas, to_numpy  # noqa: E402


def alarm_bed():
    """Утро: будильник на фаджр, персонаж сонно приподнимается в кровати."""
    surf, c = new_canvas(901)
    d2.bright_room(c, wall=(0.72, 0.78, 0.98))
    d2.day_window(c, 1450, 360, 320, 380, night=True)
    d2.plant(c, 1760, 880, 1.2)
    # кровать
    c.set_source_rgb(0.55, 0.35, 0.22); c.rectangle(380, 560, 30, 330); c.fill()
    c.rectangle(380, 760, 680, 40); c.fill()
    c.set_source_rgb(0.98, 0.98, 1.0); c.rectangle(410, 700, 640, 60); c.fill()
    c.save(); c.translate(500, 690); c.scale(1, 0.4); c.arc(0, 0, 80, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    d2.hero(c, 560, 718, 1.35, "sit_up", "sleepy")
    bl = [(640, 700), (700, 660), (1000, 650), (1070, 700), (1070, 770), (640, 770)]
    c.move_to(*bl[0])
    for p in bl[1:]:
        c.line_to(*p)
    c.close_path(); c.set_source_rgb(1.0, 0.72, 0.25); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
    for i in range(5):
        c.arc(720 + i * 70, 720, 10, 0, 2 * math.pi); c.set_source_rgb(0.95, 0.45, 0.35); c.fill()
    # тумбочка и будильник со звоном
    c.set_source_rgb(0.62, 0.42, 0.28); c.rectangle(1110, 740, 170, 140); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(3); c.rectangle(1110, 740, 170, 140); c.stroke()
    glow(c, 1195, 680, 120, (1, 0.4, 0.3), 0.4)
    c.arc(1195, 680, 52, 0, 2 * math.pi); c.set_source_rgb(0.95, 0.3, 0.3); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.arc(1195, 680, 40, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(4)
    c.move_to(1195, 680); c.line_to(1195, 650); c.move_to(1195, 680); c.line_to(1215, 690); c.stroke()
    for d in (-1, 1):
        c.arc(1195 + d * 38, 628, 16, 0, 2 * math.pi); c.set_source_rgb(0.98, 0.8, 0.2); c.fill()
        for k in range(3):
            c.move_to(1195 + d * (70 + k * 6), 640 - k * 18); c.line_to(1195 + d * (95 + k * 8), 630 - k * 22)
            c.set_source_rgb(0.95, 0.3, 0.3); c.set_line_width(4); c.stroke()
    return surf


def wudu_sink():
    surf, c = new_canvas(902)
    d2.bright_room(c, wall=(0.70, 0.90, 0.88), floor=(0.85, 0.85, 0.88))
    for i in range(0, 1920, 80):  # кафель
        c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(2)
        c.move_to(i, 0); c.line_to(i, 860); c.stroke()
    for j in range(0, 860, 80):
        c.move_to(0, j); c.line_to(1920, j); c.stroke()
    # зеркало, раковина, кран
    c.set_source_rgb(0.85, 0.95, 1.0); c.rectangle(900, 230, 300, 330); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(5); c.rectangle(900, 230, 300, 330); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(6)
    c.move_to(950, 300); c.line_to(1010, 240); c.move_to(980, 330); c.line_to(1060, 250); c.stroke()
    c.set_source_rgb(1, 1, 1); c.rectangle(1010, 720, 80, 160); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(3); c.rectangle(1010, 720, 80, 160); c.stroke()
    c.move_to(880, 640); c.line_to(1220, 640); c.curve_to(1210, 730, 890, 730, 880, 640); c.close_path()
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.set_source_rgb(0.75, 0.78, 0.82); c.set_line_width(18)
    c.move_to(1130, 640); c.line_to(1130, 580); c.curve_to(1130, 550, 1000, 550, 990, 585); c.stroke()
    for k in range(3):
        c.set_source_rgba(0.45, 0.78, 1.0, 0.7 - k * 0.15); c.set_line_width(10 - k * 3)
        c.move_to(990 + k * 2, 595); c.line_to(992, 660); c.stroke()
    d2.hero(c, 820, 880, 1.45, "wash", "peace", shirt=(0.98, 0.55, 0.25), shirt_sh=(0.85, 0.42, 0.18))
    d2.plant(c, 1500, 880, 1.0)
    # полотенце
    c.set_source_rgb(0.95, 0.4, 0.5); c.rectangle(1300, 420, 120, 220); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(3); c.rectangle(1300, 420, 120, 220); c.stroke()
    return surf


def sujud_sunny():
    surf, c = new_canvas(903)
    d2.bright_room(c)
    d2.day_window(c, 1350, 330, 360, 420)
    # солнечное пятно от окна
    c.move_to(1180, 540); c.line_to(1520, 540); c.line_to(1260, 1000); c.line_to(820, 1000); c.close_path()
    c.set_source_rgba(1, 0.95, 0.7, 0.35); c.fill()
    d2.plant(c, 300, 880, 1.3)
    d2.bright_rug(c, 960, 990, 520, 110)
    d2.hero(c, 900, 975, 1.55, "sujud", "peace", kufi=True, shirt=(0.98, 0.98, 0.96), shirt_sh=(0.85, 0.85, 0.82))
    return surf


def standing_lineup():
    """Персонаж в разных позах и эмоциях (лист персонажа)."""
    surf, c = new_canvas(904)
    d2.sky_day(c)
    d2.soft_cloud(c, 400, 200, 1.2)
    d2.soft_cloud(c, 1100, 140, 0.9)
    d2.grass(c, 880)
    for x, pose, face, kw in ((260, "stand", "smile", {}), (560, "walk", "happy", {}), (860, "stand", "worried", {}),
                              (1160, "pray_stand", "peace", {"kufi": True}), (1460, "kneel_dua", "peace", {"kufi": True}),
                              (1720, "look_up", "up", {})):
        d2.hero(c, x, 885, 1.15, pose, face, **kw)
    return surf


if __name__ == "__main__":
    out = HERE / "preview"
    out.mkdir(exist_ok=True)
    ims = []
    for i, fn in enumerate((alarm_bed, wudu_sink, sujud_sunny, standing_lineup), 1):
        im = Image.fromarray(to_numpy(fn(), vignette=0.1, grain=3.0))
        im.save(out / f"style_{i}.png")
        ims.append(im.resize((960, 540), Image.LANCZOS))
    g = Image.new("RGB", (1920, 1080))
    for k, im in enumerate(ims):
        g.paste(im, ((k % 2) * 960, (k // 2) * 540))
    g.save(out / "style_preview.jpg", quality=88)
    print("ok")

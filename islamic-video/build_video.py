"""Сборка ролика без озвучки: сцены + текст на экране → MP4 1080p.

Запуск:  python3 build_video.py            (полный ролик)
         python3 build_video.py --preview  (только первые 40 секунд)
"""
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from script import SCRIPT

ROOT = Path(__file__).parent
FONTS = ROOT / "fonts"
OUT = ROOT / "out"
FPS = 25
VW, VH = 1920, 1080
FADE_SCENE = 0.7   # затемнение между сценами, сек
FADE_TEXT = 0.45   # появление текста, сек

F_TEXT = ImageFont.truetype(str(FONTS / "Neucha.ttf"), 62)
F_QUOTE = ImageFont.truetype(str(FONTS / "Caveat.ttf"), 70)
F_SRC = ImageFont.truetype(str(FONTS / "Neucha.ttf"), 40)
F_TITLE = ImageFont.truetype(str(FONTS / "Caveat.ttf"), 118)

CREAM = (246, 238, 220)
GOLD = (255, 205, 120)
RED = (226, 78, 62)


# ------------------------------------------------------------------ тайминг
def seg_duration(kind, text):
    words = len(text.split())
    if kind == "title":
        return max(3.2, 1.8 + 0.35 * words)
    if kind == "quote":
        return min(13.0, max(5.0, 2.4 + 0.42 * words))
    return min(9.0, max(3.2, 1.6 + 0.36 * words))


# ------------------------------------------------------------------ текст
def wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def shadowed_text(img, xy_lines, font, fill, shadow=12):
    """Текст с мягкой тенью для читаемости на любом фоне."""
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    for (x, y), line in xy_lines:
        ds.text((x + 3, y + 4), line, font=font, fill=(0, 0, 0, 230))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow / 2))
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    for (x, y), line in xy_lines:
        d.text((x, y), line, font=font, fill=fill)


def render_caption(kind, text, src=None):
    img = Image.new("RGBA", (VW, VH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "text":
        # тёмная полоса снизу
        band = np.zeros((VH, VW, 4), np.uint8)
        ramp = np.clip((np.arange(VH) - 640) / 300, 0, 1) ** 1.2
        band[:, :, 3] = (ramp * 190)[:, None].astype(np.uint8)
        img.alpha_composite(Image.fromarray(band))
        lines = wrap(d, text, F_TEXT, 1500)
        lh = 78
        y0 = VH - 90 - lh * len(lines)
        xy = [((VW - d.textlength(l, font=F_TEXT)) / 2, y0 + i * lh) for i, l in enumerate(lines)]
        shadowed_text(img, list(zip(xy, lines)), F_TEXT, CREAM)
    elif kind == "quote":
        dim = Image.new("RGBA", (VW, VH), (4, 10, 14, 150))
        img.alpha_composite(dim)
        lines = wrap(d, text, F_QUOTE, 1450)
        lh = 86
        total = lh * len(lines) + (70 if src else 0)
        y0 = (VH - total) / 2 - 10
        xy = [((VW - d.textlength(l, font=F_QUOTE)) / 2, y0 + i * lh) for i, l in enumerate(lines)]
        shadowed_text(img, list(zip(xy, lines)), F_QUOTE, GOLD)
        if src:
            ys = y0 + lh * len(lines) + 26
            s = "— " + src
            sx = (VW - d.textlength(s, font=F_SRC)) / 2
            shadowed_text(img, [((sx, ys), s)], F_SRC, (215, 200, 170))
            # «карандашное» подчёркивание
            d2 = ImageDraw.Draw(img)
            d2.line([(VW / 2 - 90, ys - 14), (VW / 2 + 90, ys - 16)], fill=(*GOLD, 160), width=3)
    elif kind == "title":
        band = np.zeros((VH, VW, 4), np.uint8)
        ramp = np.clip((380 - np.arange(VH)) / 380, 0, 1) ** 1.3
        band[:, :, 3] = (ramp * 200)[:, None].astype(np.uint8)
        img.alpha_composite(Image.fromarray(band))
        lines = wrap(d, text, F_TITLE, 1600)
        lh = 120
        xy = [((VW - d.textlength(l, font=F_TITLE)) / 2, 50 + i * lh) for i, l in enumerate(lines)]
        shadowed_text(img, list(zip(xy, lines)), F_TITLE, GOLD, shadow=16)
        # красное подчёркивание, как на превью канала
        last_w = d.textlength(lines[-1], font=F_TITLE)
        yb = 50 + lh * len(lines) + 18
        x0 = (VW - last_w) / 2
        d3 = ImageDraw.Draw(img)
        d3.line([(x0 + 10, yb), (x0 + last_w * 0.5, yb + 5), (x0 + last_w - 10, yb - 2)], fill=(*RED, 230), width=7)
    return np.asarray(img).astype(np.float32) / 255.0


# ------------------------------------------------------------------ сцена
def render_scene(args):
    idx, scene, part_path = args
    img = Image.open(ROOT / "scenes" / f"scene_{scene['scene']:02d}.png").convert("RGB")
    SW, SH = img.size
    segs = []
    t = 0.6  # короткая пауза перед первым текстом
    for kind, text, *rest in scene["segments"]:
        dur = seg_duration(kind, text)
        segs.append((t, t + dur, render_caption(kind, text, rest[0] if rest else None)))
        t += dur + 0.25
    total = t + 0.6
    n = int(total * FPS)

    # медленное приближение: 1.0 → ~1.12, со сдвигом к центру интереса
    z0, z1 = 1.0, 1.12
    fx, fy = scene.get("focus", (0.5, 0.5))
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", str(part_path)], stdin=subprocess.PIPE)
    for f in range(n):
        tt = f / FPS
        p = tt / total
        e = p * p * (3 - 2 * p)  # плавный старт/финиш
        z = z0 + (z1 - z0) * e
        ch = SH / z
        cw = ch * VW / VH
        cx = SW / 2 + (fx - 0.5) * (SW - cw) * e
        cy = SH / 2 + (fy - 0.5) * (SH - ch) * e
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        frame = np.asarray(img.resize((VW, VH), Image.BILINEAR, box=box)).astype(np.float32) / 255.0
        for a, b, cap in segs:
            if a <= tt <= b:
                al = min(1.0, (tt - a) / FADE_TEXT, (b - tt) / FADE_TEXT)
                al = max(0.0, al)
                ca = cap[:, :, 3:4] * al
                frame = frame * (1 - ca) + cap[:, :, :3] * ca
        fade = min(1.0, tt / FADE_SCENE, (total - tt) / FADE_SCENE)
        frame *= max(0.0, fade)
        ff.stdin.write((frame * 255).clip(0, 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    ff.wait()
    return idx, total


def render_timed_scene(args):
    """Сцена с абсолютными таймингами из timeline.py (режим с озвучкой)."""
    idx, (scene_no, t0, t1, focus), captions, part_path, proj = args
    img = Image.open(proj / "scenes" / f"scene_{scene_no:02d}.png").convert("RGB")
    SW, SH = img.size
    actor = load_actor(proj, scene_no)
    bg = np.asarray(img).astype(np.float32) / 255.0 if actor else None
    segs = [(a - t0, b - t0, render_caption(kind, text, src))
            for kind, text, src, a, b in captions if a < t1 and b > t0]
    total = t1 - t0
    n = round(t1 * FPS) - round(t0 * FPS)
    fx, fy = focus
    z0, z1 = (1.0, 1.12) if idx % 2 == 0 else (1.12, 1.0)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", str(part_path)], stdin=subprocess.PIPE)
    fade_s = 0.35
    for f in range(n):
        tt = f / FPS
        p = tt / total
        e = p * p * (3 - 2 * p)
        z = z0 + (z1 - z0) * e
        ch = SH / z
        cw = ch * VW / VH
        k = e if idx % 2 == 0 else 1 - e  # при отъезде камера уходит от точки интереса
        cx = SW / 2 + (fx - 0.5) * (SW - cw) * k
        cy = SH / 2 + (fy - 0.5) * (SH - ch) * k
        src_img = img
        if actor:  # анимированный персонаж рисуется в каждом кадре поверх фона
            src_img = Image.fromarray(compose_actor(bg, actor, scene_no, p))
        frame = np.asarray(src_img.resize((VW, VH), Image.BILINEAR,
                                          box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
                           ).astype(np.float32) / 255.0
        if GRADE:
            frame = grade_frame(frame, GRADE)
        for a, b, cap in segs:
            if a <= tt <= b:
                al = max(0.0, min(1.0, (tt - a) / 0.3, (b - tt) / 0.3))
                ca = cap[:, :, 3:4] * al
                frame = frame * (1 - ca) + cap[:, :, :3] * ca
        # между сценами — неглубокое затемнение (голос не прерывается), в конце — до чёрного
        dip = 1.0
        if idx > 0:
            dip = min(dip, tt / fade_s)
        if t1 < END_T:
            dip = min(dip, (total - tt) / fade_s)
        dip = 0.15 + 0.85 * max(0.0, dip)
        if t1 >= END_T:
            dip = min(dip, max(0.0, (total - tt) / 1.2))
        frame *= dip
        ff.stdin.write((frame * 255).clip(0, 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    ff.wait()
    return idx, total


END_T = 0.0
GRADE = None  # цветокоррекция проекта (timeline.GRADE), применяется до субтитров


def grade_frame(frame, g):
    """Мягкая цветокоррекция: насыщенность, контраст, подъём теней, тёплый оттенок."""
    lum = frame @ np.array([0.299, 0.587, 0.114], np.float32)
    frame = lum[:, :, None] + (frame - lum[:, :, None]) * g.get("sat", 1.0)
    frame = 0.5 + (frame - 0.5) * g.get("contrast", 1.0)
    lift = g.get("lift", 0.0)
    frame = lift + frame * (1 - lift)
    tint, mix = np.array(g.get("tint", (1, 1, 1)), np.float32), g.get("tint_mix", 0.0)
    frame = frame * (1 - mix) + tint * mix * (0.5 + 0.5 * frame)
    return np.clip(frame, 0, 1)


def load_actor(proj, scene_no):
    """Анимированный персонаж сцены: proj/animated.py → ANIMATED = {номер: функция(ctx, t)}."""
    path = proj / "animated.py"
    if not path.exists():
        return None
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"animated_{proj.name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.ANIMATED.get(scene_no)


def compose_actor(bg, actor, scene_no, t):
    """Рисует персонажа в момент t (0..1) на прозрачном слое и кладёт поверх фона."""
    import random

    import cairo

    import draw
    H, W = bg.shape[:2]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.scale(W / 1920, W / 1920)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    random.seed(scene_no * 1000)  # одинаковое «дрожание» карандаша в каждом кадре
    actor(ctx, t)
    surf.flush()
    buf = np.ndarray((H, W, 4), np.uint8, surf.get_data()).astype(np.float32) / 255.0
    a = buf[:, :, 3:4]
    rgb = buf[:, :, [2, 1, 0]]  # cairo хранит премультиплицированный BGRA
    out = bg * (1 - a) + rgb
    return (out * 255).clip(0, 255).astype(np.uint8)


def main_voice():
    """python3 build_video.py --voice [--project папка]  (по умолчанию — первый ролик в корне)."""
    global END_T
    import importlib.util
    proj = ROOT
    if "--project" in sys.argv:
        proj = (ROOT / sys.argv[sys.argv.index("--project") + 1]).resolve()
    spec = importlib.util.spec_from_file_location("timeline", proj / "timeline.py")
    tl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tl)
    CAPTIONS, END, SCENES = tl.CAPTIONS, tl.END, tl.SCENES
    END_T = END
    global GRADE
    GRADE = getattr(tl, "GRADE", None)
    voice = proj / getattr(tl, "VOICE", "voice.mp3")
    jobs = [(i, sc, CAPTIONS, OUT / f"part_{i:02d}.mp4", proj) for i, sc in enumerate(SCENES)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        results = sorted(ex.map(render_timed_scene, jobs))
    lst = OUT / "parts.txt"
    lst.write_text("".join(f"file 'part_{i:02d}.mp4'\n" for i, _ in results))
    name = getattr(tl, "NAME", "Почему_Аллах_испытывает_тех_кого_любит_озвучка") + ".mp4"
    if voice.exists():
        cmd = ["-i", str(voice), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k"]
    else:
        name = name.replace(".mp4", "_без_звука.mp4")
        cmd = ["-c:v", "copy"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), *cmd,
                    "-movflags", "+faststart", str(OUT / name)], check=True)
    for i, _ in results:
        (OUT / f"part_{i:02d}.mp4").unlink()
    lst.unlink()
    print(f"Готово: out/{name}")


def main():
    if "--voice" in sys.argv:
        return main_voice()
    OUT.mkdir(exist_ok=True)
    preview = "--preview" in sys.argv
    scenes = SCRIPT[:2] if preview else SCRIPT
    jobs = [(i, sc, OUT / f"part_{i:02d}.mp4") for i, sc in enumerate(scenes)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        results = sorted(ex.map(render_scene, jobs))
    lst = OUT / "parts.txt"
    lst.write_text("".join(f"file 'part_{i:02d}.mp4'\n" for i, _ in results))
    name = "preview.mp4" if preview else "Почему_Аллах_испытывает_тех_кого_любит.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", "-movflags", "+faststart", str(OUT / name)], check=True)
    for i, _ in results:
        (OUT / f"part_{i:02d}.mp4").unlink()
    lst.unlink()
    total = sum(t for _, t in results)
    print(f"Готово: out/{name}  ({int(total // 60)}:{int(total % 60):02d})")


if __name__ == "__main__":
    main()

"""Long-form (16:9, 1920x1080) version of 'The reunion in Paradise' lecture video.

Palette restricted to white, black, grey and blue. Text-led: chapter titles, subtitles timed to
the narration, Quran cards in Arabic; abstract animations only (lights, lines, levels).

usage: python3 reunion_long.py AUDIO OUT.mp4 [stills t1,t2,...]
"""
import math, os, sys, subprocess
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "seven_shade"))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render_cinema as RC
from subs import SUBS, CHAPTERS, AYAT

W, H, FPS = 1920, 1080, 30
DUR = 302.5
ease, clamp, lerp, eio = RC.ease, RC.clamp, RC.lerp, RC.eio
WHITE = (255, 255, 255)
SOFT = (236, 242, 250)       # near-white text
GREY = (150, 158, 170)
BLUE = (88, 150, 255)        # accent
LBLUE = (176, 208, 255)      # light blue
INTER = "/usr/share/fonts/opentype/inter/"
F_SUB = ImageFont.truetype(INTER + "Inter-Medium.otf", 46)
F_SMALL = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 24)
F_LABEL = ImageFont.truetype(INTER + "Inter-Medium.otf", 22)
AMIRI = os.path.join(RC.FONTS, "AmiriQuran-Regular.ttf")


def rgba(c, a):
    return (int(c[0]), int(c[1]), int(c[2]), int(clamp(a) * 255))


def put(frame, im, cx, cy, a):
    if a <= 0: return
    if a < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    frame.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


_SPR = {}


def glow(frame, x, y, r, color, strength):
    """Smooth gaussian glow blended onto the RGB frame."""
    if strength <= 0.01 or r < 2: return
    R = int(r * 3)
    key = (R, color)
    if key not in _SPR:
        g = np.exp(-((np.arange(-R, R + 1)[None, :] ** 2 + np.arange(-R, R + 1)[:, None] ** 2) / (2 * r * r)))
        im = Image.new("RGBA", (2 * R + 1, 2 * R + 1), color + (0,))
        im.putalpha(Image.fromarray((g * 255).astype(np.uint8)))
        _SPR[key] = im
    sp = _SPR[key]
    if strength < 1:
        sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * strength)))
    frame.paste(sp, (int(x - R), int(y - R)), sp)


_TXT = {}


def text_img(s, font, color, glow_col=None, glow_a=0.0, direction=None):
    key = (s, id(font), color, glow_col, glow_a, direction)
    if key in _TXT: return _TXT[key]
    bb = font.getbbox(s, direction=direction, language="ar" if direction else None)
    w, h = bb[2] - bb[0] + 80, font.size * 2
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).text((w / 2, h / 2), s, font=font, fill=255, anchor="mm", direction=direction, language="ar" if direction else None)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if glow_col and glow_a > 0:
        g = Image.new("RGBA", (w, h), glow_col + (0,))
        g.putalpha(m.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(min(255, v * glow_a))))
        out.alpha_composite(g)
    t = Image.new("RGBA", (w, h), color + (0,))
    t.putalpha(m)
    out.alpha_composite(t)
    _TXT[key] = out
    return out


def title_font(s, maxw, size):
    while size > 30:
        f = RC.serif(size, 700)
        if f.getlength(s) + 6 * len(s) < maxw: return f
        size -= 4
    return RC.serif(30, 700)


# ---------------------------------------------------------------- backgrounds (black / grey / blue only)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(4)


def grad(top, low, glow_c=None, gx=0.5, gy=0.95, gr=900, glow_k=0.5):
    g = (yy / H)[..., None]
    img = np.array(top, np.float32) * (1 - g) + np.array(low, np.float32) * g
    if glow_c:
        k = np.exp(-(((xx - gx * W) / gr) ** 2 + ((yy - gy * H) / (gr * 0.6)) ** 2))[..., None]
        img = img + (np.array(glow_c, np.float32) - img) * k * glow_k
    vig = np.clip(1 - 0.5 * (((xx - W / 2) / W) ** 2 * 1.6 + ((yy - H / 2) / H) ** 2 * 1.6), 0.45, 1)[..., None]
    img = img * vig
    for _ in range(700):
        x, y = int(rng.uniform(0, W)), int(rng.uniform(0, H * 0.8))
        b = rng.uniform(0.15, 0.7)
        img[y, x] = img[y, x] * (1 - b) + 255 * b
    return np.clip(img, 0, 255).astype(np.uint8)


BG = [
    grad((4, 5, 8), (16, 22, 40), (40, 70, 130), gy=1.0),            # 1 four types: black -> deep navy
    grad((6, 12, 26), (26, 52, 96), (80, 130, 210), gy=0.95),         # 2 reunion: navy -> blue
    grad((14, 15, 18), (40, 44, 52), (90, 100, 120), gy=1.0),         # 3 hotel: charcoal grey
    grad((10, 12, 18), (70, 82, 104), (170, 185, 210), gy=1.05),      # 4 ancestors: grey-blue dawn
    grad((3, 4, 8), (18, 26, 50), (60, 90, 160), gx=0.5, gy=0.55),    # 5 spouses: black with a blue heart-light
    grad((8, 18, 40), (60, 110, 190), (200, 225, 255), gy=0.95, glow_k=0.6),  # 6 descendants: bright blue
]


def chapter_at(t):
    i = 0
    for k, (s, _, _) in enumerate(CHAPTERS):
        if t >= s: i = k
    return i


def background(t):
    i = chapter_at(t)
    base = BG[i]
    if i > 0:
        k = eio((t - CHAPTERS[i][0]) / 1.6)
        if k < 1:
            base = (BG[i - 1].astype(np.float32) * (1 - k) + BG[i].astype(np.float32) * k).astype(np.uint8)
    return Image.fromarray(base), i


DUST = rng.random((80, 4))


def dust(frame, t):
    d = ImageDraw.Draw(frame, "RGBA")
    for x0, y0, sp, ph in DUST:
        y = (y0 * H - t * (6 + 14 * sp)) % H
        x = x0 * W + 30 * math.sin(t * 0.3 + ph * 7)
        r = 1.2 + 2 * sp
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(LBLUE, 0.45 * (0.3 + 0.7 * abs(math.sin(t + ph * 9)))))


def label(frame, s, x, y, a):
    put(frame, text_img(s, F_LABEL, LBLUE), x, y, a)


# ---------------------------------------------------------------- abstract animations (centre band y ~ 230..640)
def anim(frame, t, ch):
    d = ImageDraw.Draw(frame, "RGBA")
    if ch == 0:  # four lights across the frame
        names = [(8.0, "пророки"), (13.9, "правдивые"), (15.7, "мученики"), (16.6, "праведники")]
        for k, (t0, nm) in enumerate(names):
            q = ease((t - t0) / 1.0)
            if q <= 0: continue
            x = 480 + k * 320
            y = 470 - 60 * math.sin(math.pi * k / 3)
            glow(frame, x, y, 60, (150, 190, 255), 0.8 * q * (0.85 + 0.15 * math.sin(t * 2 + k)))
            d = ImageDraw.Draw(frame, "RGBA")
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=rgba(WHITE, q))
            label(frame, nm, x, y + 60, q)
    elif ch == 1:  # garden terraces; lights rise to the upper level
        for k, (y, w) in enumerate(((600, 1200), (480, 940), (360, 680))):
            d.line((W / 2 - w / 2, y, W / 2 + w / 2, y), fill=rgba(LBLUE, 0.6), width=2)
            glow(frame, W / 2, y, 300 - k * 50, (90, 140, 230), 0.16)
            d = ImageDraw.Draw(frame, "RGBA")
        for j in range(7):
            f = ((t - 40) * 0.12 + j / 7) % 1 if t > 40 else 0
            x = W / 2 - 450 + j * 150
            y = 592 - 240 * eio(f)
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=rgba(WHITE, 0.9 * math.sin(f * math.pi) + 0.1))
        glow(frame, W / 2, 330, 90, (200, 225, 255), 0.6)
    elif ch == 2:  # building of floors: you go down (90 s), then they are raised to you (102 s)
        x0, x1, base, fh, floors = 760, 1160, 640, 48, 8
        for k in range(floors + 1):
            d.line((x0, base - k * fh, x1, base - k * fh), fill=rgba(GREY, 0.8), width=2)
        d.line((x0, base, x0, base - floors * fh), fill=rgba(GREY, 0.8), width=2)
        d.line((x1, base, x1, base - floors * fh), fill=rgba(GREY, 0.8), width=2)
        top_y, low_y = base - floors * fh + fh / 2, base - fh / 2
        d.rectangle((x0 + 14, top_y - 18, x1 - 14, top_y + 18), outline=rgba(LBLUE, 0.9), width=2)
        label(frame, "люкс", x1 + 60, top_y, 1)
        label(frame, "эконом", x1 + 70, low_y, 1)
        you = top_y
        if t > 90.4: you = lerp(top_y, low_y, eio((t - 90.4) / 2.0))
        if t > 96.5: you = lerp(low_y, top_y, eio((t - 96.5) / 1.5))
        fam = low_y if t < 102.1 else lerp(low_y, top_y, eio((t - 102.1) / 2.0))
        glow(frame, 860, you, 40, (200, 225, 255), 0.8)
        d = ImageDraw.Draw(frame, "RGBA")
        d.ellipse((852, you - 8, 868, you + 8), fill=rgba(WHITE, 1))
        for j in range(4):
            fx = 960 + j * 40
            glow(frame, fx, fam, 26, (90, 150, 255), 0.7)
            d = ImageDraw.Draw(frame, "RGBA")
            d.ellipse((fx - 6, fam - 6, fx + 6, fam + 6), fill=rgba(LBLUE, 1))
    elif ch == 3:  # lineage, left (past) -> right (you); light flows from the ancestor who accepted Islam
        gens, x0, x1, y = 10, 360, 1560, 470
        step = (x1 - x0) / (gens - 1)
        for k in range(gens):
            x = x0 + k * step
            lit = (k == 0 and t > 162.7) or (t > 167.1 and k <= (gens - 1) * ease((t - 167.1) / 6.0))
            if k < gens - 1:
                d.line((x + 12, y, x + step - 12, y), fill=rgba(GREY, 0.7), width=2)
            r = 12 if k in (0, gens - 1) else 8
            if lit:
                glow(frame, x, y, 30, (150, 190, 255), 0.7)
                d = ImageDraw.Draw(frame, "RGBA")
            d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(WHITE if lit else GREY, 1 if lit else 0.8))
        label(frame, "предок, принявший ислам", x0, y - 55, ease((t - 162.7) / 1.0))
        label(frame, "вы", x1, y + 50, 1)
        label(frame, "← прошлое", x0, y + 50, 0.7)
    elif ch == 4:  # two lights draw together; dark specks of grievance dissolve
        k = ease((t - 186.5) / 20)
        sep = lerp(360, 70, k)
        for s in (-1, 1):
            x = W / 2 + s * sep + 10 * math.sin(t * 0.8 + s)
            glow(frame, x, 450, 70, (150, 190, 255) if s < 0 else (220, 230, 255), 0.75)
            d = ImageDraw.Draw(frame, "RGBA")
            d.ellipse((x - 11, 439, x + 11, 461), fill=rgba(WHITE, 1))
        dis = clamp((t - 213.9) / 5)
        for j in range(36):
            ang = j * 0.6 + t * 0.2
            rr = 170 + 70 * math.sin(j)
            x, y = W / 2 + rr * 1.4 * math.cos(ang), 450 + rr * 0.55 * math.sin(ang)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=rgba((10, 12, 18), 0.85 * (1 - dis)))
        if t > 229.6:
            glow(frame, W / 2, 450, 220, (220, 230, 255), 0.45 * ease((t - 229.6) / 3))
    elif ch == 5:  # descendants: tree branching downward; at the end a crowd of lights
        grow = clamp((t - 251) / 30)
        def branch(x, y, depth, ang, length):
            if depth > 5 or depth / 5 > grow + 0.05: return
            x2, y2 = x + length * math.sin(ang), y + length * math.cos(ang)
            d.line((x, y, x2, y2), fill=rgba(LBLUE, 0.6), width=2)
            d.ellipse((x2 - 5, y2 - 5, x2 + 5, y2 + 5), fill=rgba(WHITE, 0.95))
            branch(x2, y2, depth + 1, ang - 0.45, length * 0.82)
            branch(x2, y2, depth + 1, ang + 0.45, length * 0.82)
        glow(frame, W / 2, 250, 50, (200, 225, 255), 0.7)
        d = ImageDraw.Draw(frame, "RGBA")
        d.ellipse((W / 2 - 11, 239, W / 2 + 11, 261), fill=rgba(WHITE, 1))
        branch(W / 2, 250, 1, 0, 95)
        crowd = ease((t - 290.7) / 4)
        if crowd > 0:
            for j in range(200):
                r_ = np.random.default_rng(j)
                x, y = r_.uniform(80, W - 80), r_.uniform(230, 660)
                tw = 0.5 + 0.5 * math.sin(t * 3 + j)
                d.ellipse((x - 3.5, y - 3.5, x + 3.5, y + 3.5), fill=rgba(WHITE, crowd * (0.4 + 0.6 * tw)))
            glow(frame, W / 2, 450, 480, (220, 235, 255), 0.3 * crowd)


# ---------------------------------------------------------------- text
_LAY = {}


def layout(text):
    if text in _LAY: return _LAY[text]
    words, lines, cur = text.split(), [], []
    for w in words:
        if F_SUB.getlength(" ".join(cur + [w])) > 1560 and cur:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    _LAY[text] = lines
    return lines


def draw_sub(frame, t):
    cur = None
    for s0, s1, text, acc in SUBS:
        if s0 - 0.15 <= t <= s1 + 0.6:
            cur = (s0, s1, text, acc)
    if not cur: return
    s0, s1, text, acc = cur
    a = ease((t - s0 + 0.15) / 0.3) * (1 - ease((t - s1 - 0.3) / 0.3))
    lines = layout(text)
    total = sum(len(w) + 1 for ln in lines for w in ln)
    lh = 62
    y0 = 945 - lh * len(lines) / 2
    d = ImageDraw.Draw(frame, "RGBA")
    # soft band behind the subtitles
    band = Image.new("RGBA", (W, int(lh * len(lines) + 70)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rounded_rectangle((W / 2 - 860, 0, W / 2 + 860, band.height), 28, fill=(0, 0, 0, int(95 * a)))
    frame.paste(band, (0, int(y0 - 30)), band)
    done, sp = 0, F_SUB.getlength(" ")
    for li, ln in enumerate(lines):
        x = W / 2 - F_SUB.getlength(" ".join(ln)) / 2
        y = y0 + li * lh
        for w in ln:
            wt = s0 + (s1 - s0) * 0.95 * done / total
            on = ease((t - wt) / 0.25)
            col = LBLUE if w in acc else SOFT
            d.text((x, y), w, font=F_SUB, fill=rgba(col, a * (0.35 + 0.65 * on)))
            x += F_SUB.getlength(w) + sp
            done += len(w) + 1


def draw_titles(frame, t, ch):
    s, title, kick = CHAPTERS[ch]
    nxt = CHAPTERS[ch + 1][0] if ch + 1 < len(CHAPTERS) else DUR
    a = ease((t - s - 0.3) / 0.8) * (1 - ease((t - (nxt - 0.6)) / 0.5))
    put(frame, text_img(f"{ch + 1:02d} / {len(CHAPTERS):02d}", RC.serif(30, 600), LBLUE), W / 2, 62, a)
    put(frame, text_img(title, title_font(title, 1500, 68), WHITE, BLUE, 1.2), W / 2, 118, a)
    put(frame, text_img(kick, F_SMALL, GREY), W / 2, 172, a)


def draw_ayah(frame, t):
    for s0, s1, ar, ref in AYAT:
        if s0 - 0.3 <= t <= s1 + 0.6:
            a = ease((t - s0 + 0.3) / 0.6) * (1 - ease((t - s1 - 0.1) / 0.5))
            font = ImageFont.truetype(AMIRI, 50 if len(ar) < 60 else 40)
            put(frame, text_img(ar, font, LBLUE, BLUE, 0.6, direction="rtl"), W / 2, 742, a)
            put(frame, text_img(ref, F_SMALL, GREY), W / 2, 800, a)


def frame_at(t):
    frame, ch = background(t)
    dust(frame, t)
    anim(frame, t, ch)
    draw_titles(frame, t, ch)
    draw_ayah(frame, t)
    draw_sub(frame, t)
    put(frame, text_img("s u n n a", RC.serif(26, 600), GREY), W - 120, H - 40, 0.8)
    if t > DUR - 1.2:
        k = eio((t - (DUR - 1.2)) / 1.2)
        frame = Image.blend(frame, Image.new("RGB", (W, H), (0, 0, 0)), k)
    return frame


def chunk(args):
    a0, a1, path = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for fi in range(a0, a1):
        p.stdin.write(frame_at(fi / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    return path


if __name__ == "__main__":
    audio, out = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3] == "stills":
        for tt in [float(x) for x in sys.argv[4].split(",")]:
            frame_at(tt).convert("RGB").save(f"{out}_{tt:06.1f}.jpg", quality=88)
        sys.exit()
    nf = int(DUR * FPS)
    step = math.ceil(nf / 4)
    jobs = [(i * step, min(nf, (i + 1) * step), f"{out}.part{i}.mp4") for i in range(4)]
    with Pool(4) as pool:
        parts = pool.map(chunk, jobs)
    lst = out + ".list.txt"
    with open(lst, "w") as f:
        for p_ in parts: f.write(f"file '{os.path.abspath(p_)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for p_ in parts: os.remove(p_)
    os.remove(lst)
    print("done", out)

"""Long-form (16:9) text-led video for the 'akhdan' lecture, calm muted palette.

Text carries the video; each chapter has its own soft background, with slow bokeh orbs and
gentle wave lines (no characters). Audio: cleaned narration (RNNoise + spectral denoise, EQ, de-esser).

usage: python3 render.py AUDIO OUT.mp4 [stills t1,t2,...]
"""
import math, os, sys, subprocess
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "reunion"))
sys.path.insert(0, os.path.join(HERE, "..", "seven_shade"))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import reunion_long as R
import render_cinema as RC
from akhdan_subs import SUBS, CHAPTERS, AYAT

W, H, FPS = 1920, 1080, 30
LEAD = 0.5                      # the cleaned audio starts with 0.5 s of silence
DUR = 541.0
ease, clamp, lerp, eio = RC.ease, RC.clamp, RC.lerp, RC.eio
rgba, put, glow, text_img, title_font = R.rgba, R.put, R.glow, R.text_img, R.title_font
TEXT = (240, 238, 232)
ACC = (172, 216, 198)           # soft sage-mint for key words
F_SUB = ImageFont.truetype(R.INTER + "Inter-Medium.otf", 42)
F_SMALL = ImageFont.truetype(R.INTER + "Inter-SemiBold.otf", 24)
SUBS = [(a + LEAD, b + LEAD, t, acc) for a, b, t, acc in SUBS]
CHAPTERS = [(a + LEAD, t, k) for a, t, k in CHAPTERS]
AYAT = [(a + LEAD, b + LEAD, ar, ref) for a, b, ar, ref in AYAT]

# calm, muted palette per chapter: (top, bottom, glow)
PAL = [
    ((10, 16, 24), (40, 58, 74), (120, 150, 170)),    # dusty blue
    ((10, 18, 16), (44, 66, 58), (140, 180, 160)),    # sage
    ((16, 14, 22), (58, 52, 72), (150, 140, 180)),    # lavender grey
    ((20, 17, 14), (70, 60, 50), (180, 160, 130)),    # warm taupe
    ((6, 18, 20), (30, 62, 66), (110, 170, 170)),     # deep teal
    ((18, 14, 16), (76, 60, 64), (200, 170, 170)),    # rose-grey dawn
    ((8, 16, 22), (42, 74, 84), (150, 200, 200)),     # calm sea
]
BG = [R.grad(top, low, gl, gy=1.0, gr=1000, glow_k=0.45) for top, low, gl in PAL]


def chapter_at(t):
    i = 0
    for k, (s, _, _) in enumerate(CHAPTERS):
        if t >= s: i = k
    return i


def background(t):
    i = chapter_at(t)
    base = BG[i]
    if i > 0:
        k = eio((t - CHAPTERS[i][0]) / 2.5)
        if k < 1:
            base = (BG[i - 1].astype(np.float32) * (1 - k) + BG[i].astype(np.float32) * k).astype(np.uint8)
    return Image.fromarray(base), i


rng = np.random.default_rng(12)
ORBS = rng.random((14, 5))


def calm_layer(frame, t, ch):
    gl = PAL[ch][2]
    # slow bokeh orbs
    for x0, y0, sz, sp, ph in ORBS:
        x = (x0 * (W + 400) + t * (4 + 6 * sp)) % (W + 400) - 200
        y = y0 * H * 0.75 + 40 * math.sin(t * 0.08 + ph * 6)
        r = 50 + 120 * sz
        a = 0.10 + 0.10 * (0.5 + 0.5 * math.sin(t * 0.25 + ph * 9))
        glow(frame, x, y, r, gl, a)
    # gentle wave lines
    d = ImageDraw.Draw(frame, "RGBA")
    for k in range(3):
        yb = 470 + k * 40
        pts = [(x, yb + 16 * math.sin(x / 260 + t * (0.25 + 0.07 * k) + k)) for x in range(0, W + 20, 20)]
        d.line(pts, fill=rgba(gl, 0.18 - 0.04 * k), width=2, joint="curve")
    # fine dust
    for x0, y0, sp, ph in R.DUST:
        y = (y0 * H - t * (5 + 10 * sp)) % H
        x = x0 * W + 25 * math.sin(t * 0.25 + ph * 7)
        rr = 1 + 1.6 * sp
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=rgba(TEXT, 0.35 * (0.3 + 0.7 * abs(math.sin(t * 0.7 + ph * 9)))))


_LAY = {}


def layout(text):
    if text in _LAY: return _LAY[text]
    words, lines, cur = text.split(), [], []
    for w in words:
        if F_SUB.getlength(" ".join(cur + [w])) > 1640 and cur:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    _LAY[text] = lines
    return lines


def ayah_k(t):
    """0..1 — how much a Quran card is on screen right now."""
    k = 0.0
    for s0, s1, ar, ref in AYAT:
        if s0 - 0.3 <= t <= s1 + 0.6:
            k = max(k, ease((t - s0 + 0.3) / 0.8) * (1 - ease((t - s1 - 0.1) / 0.6)))
    return k


def draw_sub(frame, t, yc=540):
    cur = None
    for s0, s1, text, acc in SUBS:
        if s0 - 0.15 <= t <= s1 + 0.6:
            cur = (s0, s1, text, acc)
    if not cur: return
    s0, s1, text, acc = cur
    a = ease((t - s0 + 0.15) / 0.35) * (1 - ease((t - s1 - 0.25) / 0.35))
    lines = layout(text)
    total = sum(len(w) + 1 for ln in lines for w in ln)
    lh = 58
    y0 = yc - lh * len(lines) / 2
    band = Image.new("RGBA", (W, int(lh * len(lines) + 64)), (0, 0, 0, 0))
    ImageDraw.Draw(band).rounded_rectangle((W / 2 - 880, 0, W / 2 + 880, band.height), 30, fill=(0, 0, 0, int(80 * a)))
    frame.paste(band, (0, int(y0 - 26)), band)
    d = ImageDraw.Draw(frame, "RGBA")
    done, sp = 0, F_SUB.getlength(" ")
    for li, ln in enumerate(lines):
        x = W / 2 - F_SUB.getlength(" ".join(ln)) / 2
        y = y0 + li * lh
        for w in ln:
            wt = s0 + (s1 - s0) * 0.95 * done / total
            on = ease((t - wt) / 0.3)
            col = ACC if w in acc else TEXT
            d.text((x, y), w, font=F_SUB, fill=rgba(col, a * (0.38 + 0.62 * on)))
            x += F_SUB.getlength(w) + sp
            done += len(w) + 1


def draw_titles(frame, t, ch):
    s, title, kick = CHAPTERS[ch]
    nxt = CHAPTERS[ch + 1][0] if ch + 1 < len(CHAPTERS) else DUR
    a = ease((t - s - 0.4) / 1.0) * (1 - ease((t - (nxt - 0.8)) / 0.6))
    gl = PAL[ch][2]
    put(frame, text_img(f"{ch + 1:02d} / {len(CHAPTERS):02d}", RC.serif(30, 600), ACC), W / 2, 70, a)
    put(frame, text_img(title, title_font(title, 1600, 72), TEXT, gl, 1.0), W / 2, 132, a)
    put(frame, text_img(kick, F_SMALL, (190, 196, 196)), W / 2, 190, a * 0.9)


def draw_ayah(frame, t):
    for s0, s1, ar, ref in AYAT:
        if s0 - 0.3 <= t <= s1 + 0.6:
            a = ease((t - s0 + 0.3) / 0.8) * (1 - ease((t - s1 - 0.1) / 0.6))
            put(frame, text_img(ar, ImageFont.truetype(R.AMIRI, 64), (226, 240, 232), PAL[chapter_at(t)][2], 0.8, direction="rtl"), W / 2, 470, a)
            put(frame, text_img(ref, F_SMALL, (190, 200, 196)), W / 2, 560, a)


def frame_at(t):
    frame, ch = background(t)
    calm_layer(frame, t, ch)
    draw_titles(frame, t, ch)
    draw_ayah(frame, t)
    draw_sub(frame, t, yc=lerp(540, 905, ayah_k(t)))  # centre; moves down while a Quran card is shown
    put(frame, text_img("s u n n a", RC.serif(26, 600), (170, 178, 178)), W - 120, H - 40, 0.8)
    if t < 1.0:
        frame = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), frame, eio(t / 1.0))
    if t > DUR - 1.5:
        frame = Image.blend(frame, Image.new("RGB", (W, H), (0, 0, 0)), eio((t - (DUR - 1.5)) / 1.5))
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

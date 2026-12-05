"""Text-led lecture video: 'The reunion in Paradise' (audio: Russian dub of a lecture on 4:69 and 13:23).

Minimal characters: subtitles carry the video; each chapter has its own background and an
abstract animation (lights, lines, levels). Quran quotes appear as Arabic cards.

usage: python3 reunion.py AUDIO OUT.mp4 [stills t1,t2,...]
"""
import math, os, sys, subprocess
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "seven_shade"))
sys.path.insert(0, os.path.join(HERE, "..", "after_death"))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import render_cinema as RC
from soul import soft_glow, put, comp
from subs import SUBS, CHAPTERS, AYAT

W, H, FPS = 1080, 1920, 30
rgba, ease, clamp, lerp, eio = RC.rgba, RC.ease, RC.clamp, RC.lerp, RC.eio
GOLD, CREAM = RC.GOLD, RC.CREAM
LIGHT = (255, 246, 222)
DUR = 302.5
INTER = "/usr/share/fonts/opentype/inter/"
F_SUB = ImageFont.truetype(INTER + "Inter-Medium.otf", 54)
F_AR = ImageFont.truetype(os.path.join(RC.FONTS, "AmiriQuran-Regular.ttf"), 58)
F_REF = ImageFont.truetype(INTER + "Inter-SemiBold.otf", 28)

# ---------------------------------------------------------------- backgrounds per chapter
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(4)


def grad(top, mid, low, glow=None, gx=0.5, gy=0.75, gr=700):
    g = yy / H
    t, m, l = (np.array(c, np.float32) for c in (top, mid, low))
    img = np.where((g < 0.55)[..., None], t + (m - t) * (g / 0.55)[..., None], m + (l - m) * ((g - 0.55) / 0.45)[..., None])
    if glow:
        k = np.exp(-(((xx - gx * W) / gr) ** 2 + ((yy - gy * H) / gr) ** 2))[..., None]
        img = img + (np.array(glow, np.float32) - img) * k * 0.55
    vig = np.clip(1 - 0.35 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2.4, 0.5, 1)[..., None]
    img = img * vig
    for _ in range(500):  # stars
        x, y = int(rng.uniform(0, W)), int(rng.uniform(0, H * 0.7))
        b = rng.uniform(0.2, 0.8)
        img[y, x] = img[y, x] * (1 - b) + 255 * b
    return np.clip(img, 0, 255).astype(np.uint8)


BG = [
    grad((14, 11, 10), (40, 30, 24), (96, 64, 42), glow=(150, 100, 60), gy=0.95),      # four types: sand night
    grad((4, 14, 16), (10, 40, 40), (30, 86, 70), glow=(90, 180, 150), gy=0.9),        # reunion: emerald
    grad((8, 10, 22), (18, 24, 48), (34, 44, 78), glow=(70, 90, 150), gy=0.85),        # hotel: deep blue
    grad((16, 12, 18), (60, 40, 40), (170, 110, 70), glow=(230, 160, 100), gy=1.0),    # ancestors: dawn
    grad((18, 10, 18), (52, 30, 46), (40, 84, 74), glow=(200, 140, 160), gy=0.85),     # spouses: rose dusk
    grad((4, 16, 16), (16, 54, 48), (90, 160, 130), glow=(200, 255, 220), gy=0.9),     # descendants: bright emerald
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


# ---------------------------------------------------------------- chapter animations (abstract, no people)
DUST = rng.random((60, 4))


def dust(frame, t, color=LIGHT, a=0.5):
    d = ImageDraw.Draw(frame, "RGBA")
    for x0, y0, sp, ph in DUST:
        y = (y0 * H - t * (8 + 18 * sp)) % H
        x = x0 * W + 30 * math.sin(t * 0.3 + ph * 7)
        r = 1.5 + 2.5 * sp
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(color, a * (0.3 + 0.7 * abs(math.sin(t + ph * 9)))))


def anim(frame, t, ch):
    d = ImageDraw.Draw(frame, "RGBA")
    if ch == 0:  # four lights in an arc, lit as each group is named
        names = [(8.0, "пророки"), (13.9, "правдивые"), (15.7, "мученики"), (16.6, "праведники")]
        for k, (t0, nm) in enumerate(names):
            q = ease((t - t0) / 1.0)
            if q <= 0: continue
            x = 220 + k * 213
            y = 560 - 70 * math.sin(math.pi * k / 3)
            soft_glow(frame, x, y, 70, (255, 230, 180), 0.75 * q * (0.85 + 0.15 * math.sin(t * 2 + k)))
            d = ImageDraw.Draw(frame, "RGBA")
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=rgba(LIGHT, q))
            put(frame, RC.plain_text(nm, RC.F_SRC, GOLD + (255,)), x, y + 70, q)
    elif ch == 1:  # terraces of gardens; lights rise from the lower to the higher level
        for k, (y, w) in enumerate(((820, 820), (640, 640), (470, 460))):
            d.line((W / 2 - w / 2, y, W / 2 + w / 2, y), fill=rgba((180, 255, 220), 0.55), width=3)
            soft_glow(frame, W / 2, y, 260 - k * 40, (120, 220, 180), 0.18)
            d = ImageDraw.Draw(frame, "RGBA")
        for j in range(5):
            f = ((t - 40) * 0.12 + j / 5) % 1 if t > 40 else 0
            x = W / 2 - 300 + j * 150
            y = 810 - 340 * eio(f)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=rgba(LIGHT, 0.9 * math.sin(f * math.pi) + 0.1))
        soft_glow(frame, W / 2, 440, 90, LIGHT, 0.6)
    elif ch == 2:  # minimal building: floors; your light moves down (90 s), then they are raised up (102 s)
        x0, x1 = 340, 740
        floors = 8
        for k in range(floors + 1):
            y = 980 - k * 70
            d.line((x0, y, x1, y), fill=rgba(GOLD, 0.6), width=2)
        d.line((x0, 980, x0, 420), fill=rgba(GOLD, 0.6), width=2)
        d.line((x1, 980, x1, 420), fill=rgba(GOLD, 0.6), width=2)
        d.rectangle((x0 + 20, 425, x1 - 20, 485), outline=rgba(GOLD, 0.9), width=3)  # suite
        top_y, low_y = 455, 945
        you = top_y
        if t > 90.4: you = lerp(top_y, low_y, eio((t - 90.4) / 2.0))
        if t > 96.5: you = lerp(low_y, top_y, eio((t - 96.5) / 1.5))
        fam_y = low_y if t < 102.1 else lerp(low_y, top_y, eio((t - 102.1) / 2.0))
        soft_glow(frame, 470, you, 50, (255, 220, 160), 0.8)
        d = ImageDraw.Draw(frame, "RGBA")
        d.ellipse((462, you - 8, 478, you + 8), fill=rgba(LIGHT, 1))
        for j in range(4):
            fx = 560 + j * 40
            soft_glow(frame, fx, fam_y, 30, (180, 220, 255), 0.6)
            d = ImageDraw.Draw(frame, "RGBA")
            d.ellipse((fx - 6, fam_y - 6, fx + 6, fam_y + 6), fill=rgba(LIGHT, 0.95))
    elif ch == 3:  # lineage: a vertical line of generations into the past; one ancestor's light flows down
        gens = 9
        xs = W / 2
        for k in range(gens):
            y = 990 - k * 66
            lit = (k == gens - 1 and t > 162.7) or (t > 167.1 and k >= (gens - 1) * (1 - ease((t - 167.1) / 6.0)))
            r = 9 if k else 13
            d.ellipse((xs - r, y - r, xs + r, y + r), fill=rgba(LIGHT if lit else (120, 100, 90), 1 if lit else 0.7))
            if k: d.line((xs, y + r, xs, y + 66 - r), fill=rgba(GOLD, 0.45), width=2)
            if lit:
                soft_glow(frame, xs, y, 34, (255, 220, 150), 0.6)
                d = ImageDraw.Draw(frame, "RGBA")
        put(frame, RC.plain_text("вы", RC.F_SRC, GOLD + (255,)), xs + 60, 990, 1)
        put(frame, RC.plain_text("предок, принявший ислам", RC.F_SRC, GOLD + (255,)), xs, 990 - (gens - 1) * 66 - 50, ease((t - 162.7) / 1.0))
    elif ch == 4:  # two lights draw together; small dark specks (grievances) dissolve
        k = ease((t - 186.5) / 20)
        sep = lerp(260, 60, k)
        for s in (-1, 1):
            x = W / 2 + s * sep + 10 * math.sin(t * 0.8 + s)
            soft_glow(frame, x, 720, 80, (255, 210, 210) if s < 0 else (210, 255, 230), 0.7)
            d = ImageDraw.Draw(frame, "RGBA")
            d.ellipse((x - 12, 708, x + 12, 732), fill=rgba(LIGHT, 1))
        dis = clamp((t - 213.9) / 5)
        for j in range(30):
            ang = j * 0.7 + t * 0.2
            rr = 140 + 60 * math.sin(j)
            x, y = W / 2 + rr * math.cos(ang), 720 + rr * 0.6 * math.sin(ang)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=rgba((40, 20, 30), 0.8 * (1 - dis)))
        if t > 229.6:
            soft_glow(frame, W / 2, 720, 200, (255, 235, 230), 0.5 * ease((t - 229.6) / 3))
    elif ch == 5:  # descendants: a branching tree grows downward; at the end a crowd of lights
        grow = clamp((t - 251) / 30)
        def branch(x, y, depth, ang, length):
            if depth > 5 or (depth / 5) > grow + 0.05: return
            x2, y2 = x + length * math.sin(ang), y + length * math.cos(ang)
            d.line((x, y, x2, y2), fill=rgba(GOLD, 0.55), width=2)
            d.ellipse((x2 - 5, y2 - 5, x2 + 5, y2 + 5), fill=rgba(LIGHT, 0.9))
            branch(x2, y2, depth + 1, ang - 0.38, length * 0.8)
            branch(x2, y2, depth + 1, ang + 0.38, length * 0.8)
        d.ellipse((W / 2 - 12, 380, W / 2 + 12, 404), fill=rgba(LIGHT, 1))
        soft_glow(frame, W / 2, 392, 50, (255, 230, 180), 0.6)
        d = ImageDraw.Draw(frame, "RGBA")
        branch(W / 2, 392, 1, 0, 120)
        crowd = ease((t - 290.7) / 4)
        if crowd > 0:
            for j in range(120):
                r_ = np.random.default_rng(j)
                x, y = r_.uniform(60, W - 60), r_.uniform(300, 1000)
                tw = 0.5 + 0.5 * math.sin(t * 3 + j)
                d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=rgba(LIGHT, crowd * (0.4 + 0.6 * tw)))
            soft_glow(frame, W / 2, 650, 420, (220, 255, 235), 0.35 * crowd)


# ---------------------------------------------------------------- text
_LAY = {}


def layout(text):
    if text in _LAY: return _LAY[text]
    words, lines, cur = text.split(), [], []
    for w in words:
        if F_SUB.getlength(" ".join(cur + [w])) > W - 150 and cur:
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
    lh = 74
    y0 = 1250 - lh * len(lines) / 2
    d = ImageDraw.Draw(frame, "RGBA")
    done = 0
    sp = F_SUB.getlength(" ")
    for li, ln in enumerate(lines):
        x = W / 2 - F_SUB.getlength(" ".join(ln)) / 2
        y = y0 + li * lh
        for w in ln:
            wt = s0 + (s1 - s0) * 0.95 * done / total
            on = ease((t - wt) / 0.25)
            col = GOLD if w in acc else (250, 246, 238)
            # soft dark underlay for legibility on bright backgrounds
            d.text((x + 2, y + 3), w, font=F_SUB, fill=(0, 0, 0, int(110 * a * (0.4 + 0.6 * on))))
            d.text((x, y), w, font=F_SUB, fill=rgba(col, a * (0.35 + 0.65 * on)))
            x += F_SUB.getlength(w) + sp
            done += len(w) + 1


def draw_titles(frame, t, ch):
    s, title, kick = CHAPTERS[ch]
    nxt = CHAPTERS[ch + 1][0] if ch + 1 < len(CHAPTERS) else DUR
    a = ease((t - s - 0.3) / 0.8) * (1 - ease((t - (nxt - 0.6)) / 0.5))
    put(frame, RC.plain_text(f"{ch + 1:02d} / {len(CHAPTERS):02d}", RC.serif(34, 600), GOLD + (255,)), W / 2, 150, a)
    put(frame, RC.gold_text(title, RC.fit_serif(title, W - 160, 76), tracking=4, glow=0.4), W / 2, 215, a)
    put(frame, RC.plain_text(kick, RC.F_SRC, (230, 214, 180, 255)), W / 2, 280, a * 0.9)


def draw_ayah(frame, t):
    for s0, s1, ar, ref in AYAT:
        if s0 - 0.3 <= t <= s1 + 0.6:
            a = ease((t - s0 + 0.3) / 0.6) * (1 - ease((t - s1 - 0.1) / 0.5))
            font = F_AR if len(ar) < 60 else ImageFont.truetype(os.path.join(RC.FONTS, "AmiriQuran-Regular.ttf"), 44)
            words, lines, cur = ar.split(), [], []
            for w in words:
                if font.getlength(" ".join(cur + [w])) > W - 140 and cur:
                    lines.append(cur); cur = [w]
                else:
                    cur.append(w)
            lines.append(cur)
            # Arabic wraps right-to-left: first words on the first line
            y = 1500
            for i, ln in enumerate(lines):
                im = RC.plain_text(" ".join(ln), font, (250, 226, 170, 255), direction="rtl")
                put(frame, im, W / 2, y + i * (font.size * 1.5), a)
            put(frame, RC.plain_text(ref, F_REF, (214, 178, 112, 255)), W / 2, y + len(lines) * font.size * 1.5 + 10, a)


def frame_at(t):
    frame, ch = background(t)
    dust(frame, t)
    anim(frame, t, ch)
    draw_titles(frame, t, ch)
    draw_ayah(frame, t)
    draw_sub(frame, t)
    put(frame, RC.plain_text("s u n n a", RC.serif(34, 600), GOLD + (255,)), W / 2, 1830, 0.7)
    if t > DUR - 1.2:
        comp(frame, Image.new("RGBA", (W, H), (0, 0, 0, int(255 * eio((t - (DUR - 1.2)) / 1.2)))))
    return frame


def chunk(args):
    a0, a1, path = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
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

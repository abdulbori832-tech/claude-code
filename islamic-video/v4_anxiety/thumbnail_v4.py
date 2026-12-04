"""Превью 1280x720: «СТРАШНО ЗАВТРА?» — человечек на краю обрыва, туман, проступающая золотая дорожка."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
for p in (ROOT, HERE, ROOT / "v2_night", ROOT / "v3_emptiness"):
    sys.path.insert(0, str(p))

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from draw import GOLD, INK, background, figure, fill_shape, glow, hatch, new_canvas, stars, to_numpy  # noqa: E402
from scenes_anxiety import fog  # noqa: E402

surf, c = new_canvas(604)
background(c, top=(0.09, 0.12, 0.2), bottom=(0.04, 0.06, 0.1))
stars(c, 60, (0, 0, 1920, 400))
glow(c, 1700, 520, 520, GOLD, 0.45)
cliff = [(660, 1080), (660, 820), (1100, 800), (1150, 860), (1120, 1080)]
fill_shape(c, cliff, (0.12, 0.13, 0.13), outline=INK, lw=4, smooth=False)
hatch(c, cliff, spacing=12, color=(0, 0, 0), alpha=0.35, smooth=False)
fog(c, 1130, 1950, 380, 1080, 70)
import cairo  # noqa: E402
# светящийся мостик-тропа: широкий у обрыва, сужается вдаль и тает в тумане
top = [(1120, 800), (1400, 735), (1700, 660), (1960, 600)]
bot = [(1960, 618), (1700, 690), (1400, 775), (1120, 850)]
g = cairo.LinearGradient(1120, 0, 1960, 0)
g.add_color_stop_rgba(0, 1, 0.86, 0.5, 0.95)
g.add_color_stop_rgba(0.6, 1, 0.82, 0.45, 0.6)
g.add_color_stop_rgba(1, 1, 0.82, 0.45, 0.1)
c.move_to(*top[0])
for p in top[1:] + bot:
    c.line_to(*p)
c.close_path()
c.set_source(g)
c.fill()
for i in range(12):  # доски
    u = i / 12
    xa = 1120 + 840 * u
    ya_t, ya_b = 800 - 200 * u, 850 - 232 * u
    c.set_source_rgba(0.6, 0.4, 0.15, 0.55 * (1 - u))
    c.set_line_width(3)
    c.move_to(xa, ya_t); c.line_to(xa - 6, ya_b); c.stroke()
for i in range(6):
    glow(c, 1150 + i * 150, 820 - i * 38, 160, GOLD, 0.35 * (1 - i / 6))
figure(c, 990, 805, 1.6, "look_up", "sad", tear=True)
img = Image.fromarray(to_numpy(surf)).resize((1280, 720), Image.LANCZOS).convert("RGBA")

big = ImageFont.truetype(str(ROOT / "fonts" / "Caveat.ttf"), 150)
small = ImageFont.truetype(str(ROOT / "fonts" / "Neucha.ttf"), 46)
items = [((40, 60), "СТРАШНО", big, (255, 214, 140)),
         ((40, 225), "ЗАВТРА?", big, (232, 72, 58)),
         ((48, 450), "Аллах уже знает,", small, (246, 238, 220)),
         ((48, 504), "что там", small, (246, 238, 220))]
sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
ds = ImageDraw.Draw(sh)
for (x, y), t, f, col in items:
    ds.text((x + 5, y + 7), t, font=f, fill=(0, 0, 0, 255))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
d = ImageDraw.Draw(img)
for (x, y), t, f, col in items:
    d.text((x, y), t, font=f, fill=col, stroke_width=3, stroke_fill=(20, 15, 10))
d.line([(48, 412), (260, 419), (470, 408)], fill=(232, 72, 58), width=8)
(ROOT / "out").mkdir(exist_ok=True)
img.convert("RGB").save(ROOT / "out" / "thumbnail_v4_anxiety.jpg", quality=92)
print("ok")

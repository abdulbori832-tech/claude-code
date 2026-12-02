"""Превью 1280x720: «ВСЁ ЕСТЬ, НО ПУСТО?» — человечек сидит на горе вещей, в груди пустота."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "v2_night"))

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from draw import (GOLD, background, box, chest_hole, figure, glow, ground, new_canvas, stars,  # noqa: E402
                  to_numpy)
from scenes_empty import car, coins, money  # noqa: E402
from scenes_night import phone  # noqa: E402

surf, c = new_canvas(404)
background(c, top=(0.06, 0.12, 0.17), bottom=(0.03, 0.06, 0.09))
stars(c, 70, (0, 0, 1920, 520))
glow(c, 1390, 560, 620, GOLD, 0.32)
ground(c, 930)

# гора вещей
box(c, 1080, 760, 210, 170, None, color=(0.62, 0.47, 0.30))
box(c, 1300, 790, 240, 140, None, color=(0.75, 0.25, 0.22))
box(c, 1550, 750, 200, 180, None, color=(0.55, 0.42, 0.28))
box(c, 1180, 620, 180, 140, None, color=(0.70, 0.55, 0.32))
box(c, 1370, 640, 200, 150, None, color=(0.62, 0.47, 0.30))
box(c, 1560, 610, 150, 140, None, color=(0.75, 0.25, 0.22))
money(c, 1270, 600, 1.8)
money(c, 1600, 585, 1.5)
coins(c, 1040, 925, 8, 1.8)
coins(c, 1790, 925, 7, 1.6)
car(c, 900, 925, 1.25)
phone(c, 1660, 536, 90, 150, angle=0.18)

# человечек сидит на вершине
x, y, s = 1390, 805, 1.95
figure(c, x, y, s, "sit_chair", "sad", tear=True)
chest_hole(c, x - 6, y - 150 * s, 62)
glow(c, x - 6, y - 150 * s, 160, (0.6, 0.75, 1.0), 0.12)

img = Image.fromarray(to_numpy(surf)).resize((1280, 720), Image.LANCZOS).convert("RGBA")

big = ImageFont.truetype(str(ROOT / "fonts" / "Caveat.ttf"), 158)
small = ImageFont.truetype(str(ROOT / "fonts" / "Neucha.ttf"), 46)
items = [((46, 60), "ВСЁ ЕСТЬ,", big, (255, 214, 140)),
         ((46, 228), "НО ПУСТО?", big, (232, 72, 58)),
         ((56, 470), "Чего на самом деле", small, (246, 238, 220)),
         ((56, 524), "не хватает сердцу", small, (246, 238, 220))]
sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
ds = ImageDraw.Draw(sh)
for (tx, ty), t, f, col in items:
    ds.text((tx + 5, ty + 7), t, font=f, fill=(0, 0, 0, 255))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
d = ImageDraw.Draw(img)
for (tx, ty), t, f, col in items:
    d.text((tx, ty), t, font=f, fill=col, stroke_width=2, stroke_fill=(20, 15, 10))
d.line([(56, 432), (330, 439), (565, 428)], fill=(232, 72, 58), width=7)
(ROOT / "out").mkdir(exist_ok=True)
img.convert("RGB").save(ROOT / "out" / "thumbnail_v3_emptiness.jpg", quality=92)
print("ok")

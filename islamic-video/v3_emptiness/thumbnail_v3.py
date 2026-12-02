"""Превью 1280x720: «ВСЁ ЕСТЬ, НО ПУСТО?» + человечек среди вещей с пустотой в груди."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from draw import GOLD, background, box, chest_hole, figure, glow, ground, new_canvas, stars, to_numpy  # noqa: E402
from scenes_empty import car, coins, money  # noqa: E402
from scenes_night import phone  # noqa: E402

surf, c = new_canvas(303)
background(c)
stars(c, 60, (0, 0, 1920, 500))
ground(c, 900)
glow(c, 1380, 620, 420, GOLD, 0.3)
car(c, 1120, 890, 0.9)
box(c, 1600, 760, 150, 130, None, color=(0.65, 0.5, 0.3))
box(c, 1640, 640, 110, 110, None, color=(0.75, 0.25, 0.22))
money(c, 1180, 700, 1.4)
coins(c, 1700, 895, 6, 1.4)
phone(c, 1560, 540, 70, 120, angle=0.3)
figure(c, 1380, 905, 1.85, "stand", "sad")
chest_hole(c, 1380, 905 - 158 * 1.85, 50)
img = Image.fromarray(to_numpy(surf)).resize((1280, 720), Image.LANCZOS).convert("RGBA")

big = ImageFont.truetype(str(ROOT / "fonts" / "Caveat.ttf"), 150)
items = [((50, 80), "ВСЁ ЕСТЬ,", big, (255, 214, 140)),
         ((50, 245), "НО ПУСТО?", big, (232, 72, 58))]
sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
ds = ImageDraw.Draw(sh)
for (x, y), t, f, col in items:
    ds.text((x + 5, y + 7), t, font=f, fill=(0, 0, 0, 255))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
d = ImageDraw.Draw(img)
for (x, y), t, f, col in items:
    d.text((x, y), t, font=f, fill=col, stroke_width=2, stroke_fill=(20, 15, 10))
d.line([(60, 440), (330, 447), (560, 436)], fill=(232, 72, 58), width=7)
(ROOT / "out").mkdir(exist_ok=True)
img.convert("RGB").save(ROOT / "out" / "thumbnail_v3_emptiness.jpg", quality=92)
print("ok")

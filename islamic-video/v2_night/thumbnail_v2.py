"""Превью 1280x720: «3 ЧАСА НОЧИ» + человечек в дуа у окна под лучом."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from draw import GOLD, beam, figure, glow, new_canvas, rug, to_numpy, window  # noqa: E402
from scenes_night import clock, nightstand, room, window_light  # noqa: E402

surf, c = new_canvas(301)
room(c)
window(c, 1420, 360, 360, 460)
rug(c, 1330, 960, 380, 80)
window_light(c, 1420, 360, 360, 460, land_x=1340, alpha=0.85, depth=0.1)
glow(c, 1330, 780, 260, GOLD, 0.4)
figure(c, 1330, 945, 1.55, "kneel_dua", "up", tear=True)
nightstand(c, 1760, 790)
clock(c, 1760, 745, 40, "3:30")
img = Image.fromarray(to_numpy(surf)).resize((1280, 720), Image.LANCZOS).convert("RGBA")

big = ImageFont.truetype(str(ROOT / "fonts" / "Caveat.ttf"), 170)
small = ImageFont.truetype(str(ROOT / "fonts" / "Neucha.ttf"), 50)
items = [((55, 70), "3 ЧАСА", big, (255, 214, 140)),
         ((55, 235), "НОЧИ", big, (232, 72, 58)),
         ((62, 450), "Аллах спрашивает:", small, (246, 238, 220)),
         ((62, 510), "«Кто просит Меня?»", small, (255, 214, 140))]
sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
ds = ImageDraw.Draw(sh)
for (x, y), t, f, col in items:
    ds.text((x + 5, y + 7), t, font=f, fill=(0, 0, 0, 255))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
d = ImageDraw.Draw(img)
for (x, y), t, f, col in items:
    d.text((x, y), t, font=f, fill=col, stroke_width=2, stroke_fill=(20, 15, 10))
d.line([(62, 585), (300, 591), (470, 581)], fill=(232, 72, 58), width=7)
(ROOT / "out").mkdir(exist_ok=True)
img.convert("RGB").save(ROOT / "out" / "thumbnail_v2_night.jpg", quality=92)
print("ok")

"""Превью 1280x720: «ПОЧЕМУ ИМЕННО Я?» + человечек под дождём и луч света."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from draw import *  # noqa: F401,F403

ROOT = Path(__file__).parent

surf, c = new_canvas(42)
background(c)
stars(c, 50, (0, 0, 1920, 500))
moon(c, 1750, 150, 55)
ground(c, 920)
beam(c, 1350, 200, 1350, 460, 900, alpha=0.8)
cloud(c, 1180, 130, 1.3, rain=False)
cloud(c, 1560, 120, 1.2, rain=False)
glow(c, 1350, 820, 300, GOLD, 0.55)
wing(c, 1150, 520, 1.1, flip=True, alpha=0.4)
wing(c, 1550, 520, 1.1, alpha=0.4)
figure(c, 1350, 905, 1.7, "look_up", "up", tear=True)
img = Image.fromarray(to_numpy(surf)).resize((1280, 720), Image.LANCZOS).convert("RGBA")

big = ImageFont.truetype(str(ROOT / "fonts" / "Caveat.ttf"), 150)
small = ImageFont.truetype(str(ROOT / "fonts" / "Neucha.ttf"), 52)
lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
d = ImageDraw.Draw(lay)
w_pochem = d.textlength("ПОЧЕМ", font=big)
items = [((60, 90), "ПОЧЕМ", big, (255, 214, 140)),
         ((60 + w_pochem - 22, 90), "У", big, (255, 214, 140)),
         ((60, 240), "ИМЕННО Я?", big, (232, 72, 58)),
         ((70, 430), "Аллах испытывает тех,", small, (246, 238, 220)),
         ((70, 492), "кого любит", small, (246, 238, 220))]
sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
ds = ImageDraw.Draw(sh)
for (x, y), t, f, col in items:
    ds.text((x + 5, y + 7), t, font=f, fill=(0, 0, 0, 255))
sh = sh.filter(ImageFilter.GaussianBlur(9))
img.alpha_composite(sh)
for (x, y), t, f, col in items:
    d.text((x, y), t, font=f, fill=col, stroke_width=2, stroke_fill=(20, 15, 10))
d.line([(70, 560), (330, 566), (520, 556)], fill=(232, 72, 58), width=7)
img.alpha_composite(lay)
img.convert("RGB").save(ROOT / "out" / "thumbnail.jpg", quality=92)
print("ok")

"""Build a 2160x2160 (1:1) Instagram highlight cover: one cute symbol on flat pale pink inside a
round scalloped rim in the Beauty footer pink. Instagram shows the circle inscribed in the square,
so the rim's scallops (the footer's scalloped edge bent into a ring, bumps pointing inward) sit just
inside that circle. The symbol is an AI illustration on a flat background (ICON); the disc takes
that background colour. Usage: build_highlight_beauty.py <icon.png> <out.png>"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ICON, OUTPUT = sys.argv[1:3]
W = 2160
SIZE = 1800              # edge of the enlarged illustration
RIM = (216, 80, 133)     # deep pink of the Beauty footer ribbon
DISC_R, BUMPS = 840, 24  # pale disc radius (scallops stay whole in a crop down to 85% of the square) and scallop count
icon = Image.open(ICON).convert('RGB')
edge = np.asarray(icon)[:20].reshape(-1, 3).mean(0).round().astype(int)
canvas = Image.new('RGB', (W, W), tuple(int(v) for v in edge))
big = icon.resize((SIZE, SIZE), Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
mask = Image.new('L', (SIZE, SIZE), 0)
ImageDraw.Draw(mask).rectangle((160, 160, SIZE - 160, SIZE - 160), fill=255)
canvas.paste(big, ((W - SIZE) // 2,) * 2, mask.filter(ImageFilter.GaussianBlur(60)))

# Rim mask at 2x for smooth edges: everything outside the disc, plus one round bump per scallop.
S = 2
rim = Image.new('L', (W * S, W * S), 255)
d = ImageDraw.Draw(rim)
c = W * S / 2
d.ellipse((c - DISC_R * S, c - DISC_R * S, c + DISC_R * S, c + DISC_R * S), fill=0)
r = math.pi * DISC_R / BUMPS * S
for i in range(BUMPS):
    a = 2 * math.pi * i / BUMPS
    x, y = c + DISC_R * S * math.sin(a), c - DISC_R * S * math.cos(a)
    d.ellipse((x - r, y - r, x + r, y + r), fill=255)
canvas.paste(Image.new('RGB', (W, W), RIM), (0, 0), rim.resize((W, W), Image.Resampling.LANCZOS))
canvas.save(OUTPUT, optimize=True)
print(OUTPUT, canvas.size)

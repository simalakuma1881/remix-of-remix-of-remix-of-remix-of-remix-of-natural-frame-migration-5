"""Build a 2160x2160 (1:1) Instagram highlight cover with a pop-out look: a 3D symbol (transparent
AI cutout, ICON) stands in a pale round window with the Beauty footer's scalloped rim, its top
drawn over the rim and its base clipped by it, with a cast shadow, so it seems to come out of the
circle. Instagram shows a circle cut from the square, so everything stays inside SAFE_R of the
centre and the deep pink continues to the edges. Usage: build_highlight_beauty.py <icon.png> <out.png>"""
import math, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ICON, OUTPUT = sys.argv[1:3]
W = 2160
RIM, PALE = (216, 80, 133), (250, 214, 226)   # footer ribbon pink, window pink
CY, DISC_R, BUMPS = 1160, 760, 24             # window centre row, radius, scallop count
ICON_H, ICON_TOP = 1520, 225                  # symbol height and top row
SAFE_R = 918                                  # 85% of the inscribed circle

# Window mask at 2x for smooth edges: the disc minus one round bump per scallop.
S = 2
hole = Image.new('L', (W * S, W * S), 0)
d = ImageDraw.Draw(hole)
cx, cy, R = W * S / 2, CY * S, DISC_R * S
d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
r = math.pi * DISC_R / BUMPS * S
for i in range(BUMPS):
    a = 2 * math.pi * i / BUMPS
    x, y = cx + R * math.sin(a), cy - R * math.cos(a)
    d.ellipse((x - r, y - r, x + r, y + r), fill=0)
hole = hole.resize((W, W), Image.Resampling.LANCZOS)

canvas = Image.new('RGB', (W, W), RIM)
canvas.paste(Image.new('RGB', (W, W), PALE), (0, 0), hole)
# The rim's shadow falls into the window from the top left, so the window reads as recessed.
inner = ImageChops.multiply(ImageChops.offset(ImageChops.invert(hole), 26, 34).filter(ImageFilter.GaussianBlur(30)), hole)
canvas.paste(Image.new('RGB', (W, W), (150, 40, 90)), (0, 0), inner.point(lambda v: v * 0.45))

icon = Image.open(ICON).convert('RGBA')
iw = round(icon.width * ICON_H / icon.height)
icon = icon.resize((iw, ICON_H), Image.Resampling.LANCZOS)
layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
layer.paste(icon, ((W - iw) // 2, ICON_TOP))
# Above the window's centre row the symbol covers the rim; below it only the window shows it.
clip = hole.copy()
ImageDraw.Draw(clip).rectangle((0, 0, W, CY), fill=255)
alpha = ImageChops.multiply(layer.getchannel('A'), clip)
shadow = ImageChops.multiply(ImageChops.offset(alpha, 30, 44).filter(ImageFilter.GaussianBlur(32)), clip)
canvas.paste(Image.new('RGB', (W, W), (120, 25, 70)), (0, 0), shadow.point(lambda v: v * 0.5))
canvas.paste(layer.convert('RGB'), (0, 0), alpha)

a = np.asarray(alpha) > 8
ys, xs = np.where(a)
print('symbol reach', round(float(np.hypot(xs - W / 2, ys - W / 2).max())), 'safe', SAFE_R)
canvas.save(OUTPUT, optimize=True)
print(OUTPUT, canvas.size)

"""Build a 2160x3840 Instagram highlight cover: one cute symbol centred on flat Beauty pink.
The symbol is an AI illustration on a flat background (ICON); the canvas takes that background
colour and the illustration is enlarged and feathered into it, so the symbol sits inside the
central circle Instagram shows for a highlight. Usage: build_highlight_beauty.py <icon.png> <out.png>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ICON, OUTPUT = sys.argv[1:3]
W, H = 2160, 3840
SIZE = 1840        # edge of the enlarged illustration; its symbol then spans about 40% of the width
icon = Image.open(ICON).convert('RGB')
edge = np.asarray(icon)[:20].reshape(-1, 3).mean(0).round().astype(int)
canvas = Image.new('RGB', (W, H), tuple(int(v) for v in edge))
big = icon.resize((SIZE, SIZE), Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
mask = Image.new('L', (SIZE, SIZE), 0)
ImageDraw.Draw(mask).rectangle((160, 160, SIZE - 160, SIZE - 160), fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(60))
canvas.paste(big, ((W - SIZE) // 2, (H - SIZE) // 2), mask)
canvas.save(OUTPUT, optimize=True)
print(OUTPUT, canvas.size)

"""GGS Beauty Christmas "We are open" nail slide, 2160x2880: the full-frame nail identity
(logo, keylined Beauty wordmark, scalloped footer) from build_nail_beauty.py above its
`# --- pages` marker, over the owner's Christmas nail photo (enlarged by perbesar_foto.py and used
untouched), with a Christmas garland hung along the top edge and a few drawn snowflakes by the hours.
Environment: as build_nail_beauty.py (BEAUTY_BASE, NAIL_LOGO_FROM, NAIL_FONTS), plus NATAL_PHOTO
(the enlarged 3:4 photo) and NATAL_GARLAND (AI garland on a flat blue background, keyed out here).
Output directory is argv[1] and must end with a slash."""
import os, math
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_nail_beauty.py')).read()
exec(src.split('# --- pages')[0])

LINES = ('We are open', '09.00\u201321.00')
HOURS_AT = (400, 880)                       # empty marble left of the hand
GARLAND_UP = 95                             # garland lifted past the top edge so it stays a border
FLAKES = [(120, 700, 46), (690, 720, 34), (95, 1120, 30), (700, 1125, 40), (400, 640, 26)]  # x, y, radius
PHOTO = os.environ.get('NATAL_PHOTO', '/tmp/natal/photo-x3.png')
GARLAND = os.environ.get('NATAL_GARLAND', '/tmp/natal/garland.png')

def keyed(path):
    """Blue-screen key with despill; the baubles hanging at both ends are dropped so they do not
    sit under the logo and the wordmark."""
    x = np.asarray(Image.open(path).convert('RGB'), np.float32)
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    other = np.maximum(r, g)
    alpha = np.clip(1 - (b - other - 20) / 90, 0, 1)
    x[..., 2] = np.minimum(b, other)
    h, w = alpha.shape
    yy, xx = np.mgrid[0:h, 0:w]
    ends = (xx < .17 * w) | (xx > .88 * w)
    alpha[ends] *= np.clip((200 - yy[ends]) / 30, 0, 1)   # soft lower edge, no flat cut
    out = Image.fromarray(np.dstack([x, alpha * 255]).astype(np.uint8), 'RGBA')
    return out.resize((W, round(h * W / w)), Image.LANCZOS)

def snowflake(d, cx, cy, r):
    for k in range(6):
        a = math.radians(60 * k)
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line((cx, cy, ex, ey), fill=(255, 255, 255, 235), width=max(3, r // 9))
        for t in (.55, .8):
            px, py = cx + r * t * math.cos(a), cy + r * t * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.radians(55)
                d.line((px, py, px + r * .28 * math.cos(b), py + r * .28 * math.sin(b)), fill=(255, 255, 255, 235), width=max(3, r // 11))

img = ImageOps.fit(Image.open(PHOTO).convert('RGB'), (W, H), Image.LANCZOS, centering=(.5, .5))
y, cb, cr = img.convert('YCbCr').split()
img = Image.merge('YCbCr', (y.filter(ImageFilter.UnsharpMask(radius=.9, percent=100, threshold=2)), cb, cr)).convert('RGB')
garland = keyed(GARLAND)
shadow = Image.new('RGBA', garland.size, (40, 20, 20, 255))
shadow.putalpha(garland.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * .35))
img.paste(shadow, (0, -GARLAND_UP + 14), shadow)
img.paste(garland, (0, -GARLAND_UP), garland)
flakes = Image.new('RGBA', (W, H), (0, 0, 0, 0))
fd = ImageDraw.Draw(flakes)
for fx, fy, fr in FLAKES: snowflake(fd, fx, fy, fr)
glow = Image.new('RGBA', (W, H), INK + (255,))
glow.putalpha(flakes.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * .55))
img.paste(glow, (0, 0), glow); img.paste(flakes, (0, 0), flakes)
img.paste(logo, LOGO_BOX, logo)
img.paste(word_keyline, WORD_POS, word_keyline)
img.paste(word_big, WORD_POS, word_big)
hl = hours_layer(LINES)
img.paste(hl, (0, 0), hl)
img.paste(base, (0, 0), pm)
out = f'{OUT}ggs-beauty-nail-art-natal-we-are-open.png'
img.save(out, optimize=True)
print(out, img.size)

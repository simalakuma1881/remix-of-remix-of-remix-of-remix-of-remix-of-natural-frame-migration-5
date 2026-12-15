"""Customer form for the GGS Beauty admin desk: one A4 portrait sheet at 300 dpi (2480x3508).
Usage: build_formulir_customer_beauty.py NAIL_SLIDE FONTS_DIR OUTDIR
NAIL_SLIDE is a finished nail slide; its HD logo disc is lifted for the header.
Every Beauty treatment from harga_promo.py is printed with a tick box under its section title, in three balanced columns, without prices;
payment methods are tick boxes too, so only the customer details and the total are written by hand. Wording is in the constants below.
"""
import sys
from itertools import combinations
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
from harga_promo import SLIDES

W, H, M, GAP = 2480, 3508, 110, 50
PAPER, ROSE, WINE, GOLD, INK, CARD, SOFT = (255, 252, 250), (194, 24, 91), (84, 16, 46), (176, 132, 56), (40, 30, 34), (255, 255, 255), (250, 236, 240)
LOGO_C, LOGO_R, LOGO_D = (309.55, 297.81), 167.3, 230   # HD logo circle on the nail slide, printed size
FIELDS = (('No. Formulir', 'Tanggal', 'Jam Datang'), ('Nama Customer', 'Nomor HP', 'Ditangani Oleh'))
BAYAR = ('Tunai', 'QRIS', 'Transfer', 'Debit')          # payment methods accepted at the cashier
PROMO = ('Ya', 'Tidak')
CATATAN = 'Layanan lain / catatan'
TTD = ('Admin', 'Customer')
FOOT = 'GGS BEAUTY SALON & SPA  ·  FORMULIR CUSTOMER  ·  CENTANG LAYANAN & CARA BAYAR'
HEAD_U, SEP_U, ROW_MAX = 1.35, 0.45, 60                 # section title height and gap between sections, in rows

def bagian():
    return [(title, [n for n, *_ in rows]) for _, secs in SLIDES for title, rows in secs]

def tinggi(secs):
    return sum(HEAD_U + len(r) for _, r in secs) + SEP_U * (len(secs) - 1)

def kolom(secs):
    """Split the sections, in order, into three columns of the most even height."""
    best = min(combinations(range(1, len(secs)), 2), key=lambda c: max(tinggi(secs[:c[0]]), tinggi(secs[c[0]:c[1]]), tinggi(secs[c[1]:])))
    return secs[:best[0]], secs[best[0]:best[1]], secs[best[1]:]

def main():
    nail_path, fonts_dir, outdir = sys.argv[1:4]
    nail = Image.open(nail_path).convert('RGB')

    def font(size, weight=500, serif=False):
        f = ImageFont.truetype(str(Path(fonts_dir) / ('playfair.ttf' if serif else 'dmsans.ttf')), size)
        f.set_variation_by_axes([weight] if serif else [14, weight])
        return f

    r = int(LOGO_R) + 2; cx, cy = round(LOGO_C[0]), round(LOGO_C[1])
    disc = nail.crop((cx - r, cy - r, cx + r, cy + r)).resize((LOGO_D, LOGO_D), Image.LANCZOS)
    dm = Image.new('L', (LOGO_D * 2, LOGO_D * 2), 0)
    k = LOGO_D * 2 * (LOGO_R - 1.5) / (2 * r)
    ImageDraw.Draw(dm).ellipse((LOGO_D - k, LOGO_D - k, LOGO_D + k, LOGO_D + k), fill=255)
    dm = dm.resize((LOGO_D, LOGO_D), Image.LANCZOS)

    im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)

    def centang(x, yc, s=46):
        d.rounded_rectangle((x, yc - s // 2, x + s, yc + s // 2), radius=8, outline=ROSE, width=4, fill=CARD)

    def pilihan(y, label, items):
        d.text((M + 20, y + 42), label, font=font(42, 700), fill=WINE, anchor='lm')
        x = M + 330
        for t in items:
            centang(x, y + 42, 52)
            d.text((x + 70, y + 42), t, font=font(42, 600), fill=INK, anchor='lm'); x += 70 + d.textlength(t, font=font(42, 600)) + 70

    # header
    im.paste(disc, (M, 80), dm)
    d.text((M + LOGO_D + 46, 172), 'GGS Beauty', font=font(112, 700, True), fill=ROSE, anchor='lm')
    d.text((M + LOGO_D + 50, 266), 'S A L O N   &   S P A', font=font(34, 700), fill=WINE, anchor='lm')
    d.rounded_rectangle((W - M - 640, 140, W - M, 260), radius=60, fill=WINE)
    d.text((W - M - 320, 200), 'FORMULIR CUSTOMER', font=font(50, 800), fill=CARD, anchor='mm')
    d.line((M, 350, W - M, 350), fill=GOLD, width=5)
    # customer details
    y, cw = 390, (W - 2 * M - 2 * GAP) // 3
    for trio in FIELDS:
        for i, label in enumerate(trio):
            x = M + i * (cw + GAP)
            d.text((x, y + 48), label, font=font(38, 700), fill=WINE, anchor='ls')
            d.line((x + d.textlength(label, font=font(38, 700)) + 20, y + 54, x + cw, y + 54), fill=INK, width=3)
        y += 100
    # treatments
    y += 20
    d.rounded_rectangle((M, y, W - M, y + 76), radius=38, fill=WINE)
    d.text((M + 40, y + 38), 'LAYANAN', font=font(36, 800), fill=CARD, anchor='lm')
    d.text((W - M - 40, y + 38), 'centang layanan yang diambil', font=font(32, 600), fill=CARD, anchor='rm')
    top = y + 76 + 24
    bottom = H - 60 - 250 - 40 - 130 - 3 * 88 - 30
    cols = kolom(bagian())
    row_h = min(ROW_MAX, int((bottom - top) / max(tinggi(c) for c in cols)))
    assert row_h >= 48, f'treatment rows too small to tick: {row_h}'
    fs = round(row_h * 0.6)
    for i, secs in enumerate(cols):
        x, yy = M + i * (cw + GAP), top
        for title, names in secs:
            hh = round(HEAD_U * row_h)
            d.rounded_rectangle((x, yy + 6, x + cw, yy + hh - 8), radius=12, fill=SOFT)
            d.text((x + 20, yy + hh // 2 - 1), title.upper(), font=font(round(fs * 0.9), 800), fill=ROSE, anchor='lm')
            yy += hh
            for n in names:
                b = round(row_h * 0.68)
                centang(x + 8, yy + row_h // 2, b)
                f = fs
                while d.textlength(n, font=font(f, 500)) > cw - b - 34: f -= 1
                assert f >= fs - 6, f'treatment name too long for its column: {n}'
                d.text((x + b + 28, yy + row_h // 2), n, font=font(f, 500), fill=INK, anchor='lm')
                yy += row_h
            yy += round(SEP_U * row_h)
        assert yy - round(SEP_U * row_h) <= bottom, f'column {i} runs into the payment block'
    for i in (1, 2):
        x = M + i * (cw + GAP) - GAP // 2
        d.line((x, top, x, bottom - 10), fill=(225, 205, 212), width=2)
    # other treatment, payment, promo, total
    y = bottom + 10
    d.line((M, y, W - M, y), fill=WINE, width=4); y += 20
    d.text((M + 20, y + 42), CATATAN, font=font(42, 700), fill=WINE, anchor='lm')
    d.line((M + 40 + d.textlength(CATATAN, font=font(42, 700)) + 10, y + 62, W - M - 20, y + 62), fill=INK, width=3)
    y += 88; pilihan(y, 'Cara Bayar', BAYAR)
    y += 88; pilihan(y, 'Promo', PROMO)
    y += 96
    d.rounded_rectangle((M, y, W - M, y + 130), radius=32, outline=ROSE, width=6, fill=CARD)
    d.text((M + 44, y + 65), 'TOTAL BAYAR', font=font(52, 800), fill=ROSE, anchor='lm')
    d.text((M + 520, y + 65), 'Rp', font=font(52, 800), fill=INK, anchor='lm')
    y += 130
    # signatures
    sy = H - 60 - 90
    for i, t in enumerate(TTD):
        x = M + 220 + i * (W - 2 * M - 440 - 640)
        d.line((x, sy, x + 640, sy), fill=INK, width=3)
        d.text((x + 320, sy + 38), t, font=font(38, 700), fill=WINE, anchor='mm')
    assert y < sy - 120, f'content runs into the signatures: {y}'
    d.rectangle((0, H - 60, W, H), fill=ROSE)
    d.text((W // 2, H - 30), FOOT, font=font(28, 700), fill=CARD, anchor='mm')

    out = Path(outdir) / 'ggs-beauty-formulir-customer-a4.png'
    im.save(out, dpi=(300, 300), optimize=True); print(out, im.size, 'row', row_h, 'font', fs, 'content ends at', y, 'signatures', sy)
    im.save(Path(outdir) / 'ggs-beauty-formulir-customer-a4.pdf', resolution=300)

if __name__ == '__main__':
    main()

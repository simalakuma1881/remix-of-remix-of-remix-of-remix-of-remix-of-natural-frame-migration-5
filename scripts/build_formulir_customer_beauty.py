"""Customer form for the GGS Beauty admin desk: one A4 portrait sheet at 300 dpi (2480x3508).
Usage: build_formulir_customer_beauty.py NAIL_SLIDE FONTS_DIR OUTDIR
NAIL_SLIDE is a finished nail slide; its HD logo disc is lifted for the header.
The treatments are a blank numbered table (treatment, price, discount percent, amount) that the admin writes by hand, no printed list or prices;
payment methods and promo are tick boxes. Wording is in the constants below.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, M, GAP = 2480, 3508, 110, 50
PAPER, ROSE, WINE, GOLD, INK, CARD, SOFT = (255, 252, 250), (194, 24, 91), (84, 16, 46), (176, 132, 56), (40, 30, 34), (255, 255, 255), (250, 236, 240)
LOGO_C, LOGO_R, LOGO_D = (309.55, 297.81), 167.3, 230   # HD logo circle on the nail slide, printed size
FIELDS = (('No. Formulir', 'Tanggal', 'Jam Datang'), ('Nama Customer', 'Nomor HP', 'Ditangani Oleh'))
BAYAR = ('Tunai', 'QRIS', 'Transfer', 'Debit')          # payment methods accepted at the cashier
PROMO = ('Ya', 'Tidak')
CATATAN = 'Catatan'
TTD = ('Admin', 'Customer')
FOOT = 'GGS BEAUTY SALON & SPA  ·  FORMULIR CUSTOMER  ·  SERAHKAN KE KASIR'
KOLOM = (('NO', 130), ('LAYANAN', 960), ('HARGA (Rp)', 390), ('DISKON', 260), ('JUMLAH (Rp)', 520))   # table columns: heading, width (sum = sheet width minus margins)
BARIS, HEAD_H, GRID = 14, 84, (190, 160, 172)           # blank rows, heading height, grid colour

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
    # blank treatment table, filled in by hand
    y += 20
    top = y
    bottom = H - 60 - 250 - 40 - 130 - 3 * 88 - 30
    row_h = (bottom - top - HEAD_H) // BARIS
    assert row_h >= 100, f'table rows too low to write in: {row_h}'
    xs = [M]
    for _, w in KOLOM: xs.append(xs[-1] + w)
    assert xs[-1] == W - M, f'table columns do not fill the sheet: {xs[-1]}'
    end = top + HEAD_H + BARIS * row_h
    d.rectangle((M, top, W - M, top + HEAD_H), fill=WINE)
    for i, (t, _) in enumerate(KOLOM):
        d.text(((xs[i] + xs[i + 1]) // 2, top + HEAD_H // 2), t, font=font(34, 800), fill=CARD, anchor='mm')
    for n in range(BARIS):
        yy = top + HEAD_H + n * row_h
        if n % 2: d.rectangle((M, yy, W - M, yy + row_h), fill=SOFT)
        d.text(((xs[0] + xs[1]) // 2, yy + row_h // 2), str(n + 1), font=font(38, 600), fill=WINE, anchor='mm')
        d.text((xs[4] - 30, yy + row_h // 2), '%', font=font(36, 600), fill=WINE, anchor='rm')
        d.line((M, yy + row_h, W - M, yy + row_h), fill=GRID, width=2)
    for x in xs[1:-1]: d.line((x, top + HEAD_H, x, end), fill=GRID, width=2)
    d.rectangle((M, top, W - M, end), outline=WINE, width=4)
    bottom = end
    # other treatment, payment, promo, total
    y = bottom + 30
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
    im.save(out, dpi=(300, 300), optimize=True); print(out, im.size, 'row', row_h, 'content ends at', y, 'signatures', sy)
    im.save(Path(outdir) / 'ggs-beauty-formulir-customer-a4.pdf', resolution=300)

if __name__ == '__main__':
    main()

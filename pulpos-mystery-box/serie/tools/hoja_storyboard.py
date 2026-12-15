"""Monta la hoja del storyboard (viñetas + tiempo + cámara + acción + texto en pantalla).
Uso: python3 hoja_storyboard.py <dir_con_paneles> <salida.png>"""
import json, os, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

D, OUTP = sys.argv[1], sys.argv[2]
P = json.load(open(os.path.join(D, 'paneles.json')))
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f_n, f_t, f_c, f_a, f_tt, f_h = (ImageFont.truetype(FB, 30), ImageFont.truetype(FB, 22), ImageFont.truetype(F, 19),
                                 ImageFont.truetype(F, 20), ImageFont.truetype(FB, 26), ImageFont.truetype(FB, 44))
COLS = 4; PW, PH = 405, 720; CAP = 190; GAP = 26; M = 50; HEAD = 120
rows = (len(P) + COLS - 1) // COLS
W = M * 2 + COLS * PW + (COLS - 1) * GAP; H = HEAD + M + rows * (PH + CAP + GAP)
sheet = Image.new('RGB', (W, H), '#FEF3C9'); d = ImageDraw.Draw(sheet)
d.text((M, 36), 'OctoMood · Épisode 1 · «Le petit caillou» · storyboard', font=f_h, fill='#CD575B')
CAMCOL = {'ROJO': '#D9443B', 'MORADO': '#7A55D6', 'DOS': '#2E8FB8', 'DETALLE': '#4F9A6E'}
for i, p in enumerate(P):
    r, c = divmod(i, COLS); x = M + c * (PW + GAP); y = HEAD + r * (PH + CAP + GAP)
    im = Image.open(os.path.join(D, f"panel_{p['n']:02d}.png")).convert('RGB').resize((PW, PH))
    if p['texto']:  # dónde iría el texto en pantalla (francés)
        di = ImageDraw.Draw(im); lines = textwrap.wrap(p['texto'], 22); yy = 70
        for ln in lines:
            w = di.textlength(ln, font=f_tt); di.rectangle((PW / 2 - w / 2 - 10, yy - 4, PW / 2 + w / 2 + 10, yy + 32), fill='#FFFFFF')
            di.text((PW / 2 - w / 2, yy), ln, font=f_tt, fill='#CD575B'); yy += 40
    sheet.paste(im, (x, y)); d.rectangle((x, y, x + PW, y + PH), outline='#5B4A3A', width=3)
    d.ellipse((x + 10, y + 10, x + 58, y + 58), fill='#FFFFFF', outline='#5B4A3A', width=2)
    d.text((x + 34, y + 34), str(p['n']), font=f_n, fill='#5B4A3A', anchor='mm')
    kind = p['cam'].split(' ')[0]; cy = y + PH + 10
    d.rounded_rectangle((x, cy, x + PW, cy + 34), 8, fill=CAMCOL.get(kind, '#666'))
    d.text((x + 10, cy + 6), f"{p['t']}  ·  {p['cam']}", font=f_c, fill='white')
    yy = cy + 44
    for ln in textwrap.wrap(p['accion'], 36)[:5]:
        d.text((x + 2, yy), ln, font=f_a, fill='#3B2F25'); yy += 26
sheet.save(OUTP, optimize=True); print('hoja', OUTP, sheet.size)

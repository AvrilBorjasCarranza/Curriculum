"""Monta el animatic: fotogramas (a los fps del índice) -> MP4 1080x1920 a 30 fps, con los textos en pantalla del guion (indice.json).
Uso: python3 montar_animatic.py <dir_frames> <salida.mp4>"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1], sys.argv[2]; idx = json.load(open(os.path.join(D, 'indice.json')))
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
TEXTOS = {int(k): v for k, v in idx['textos'].items()} if 'textos' in idx else \
    {1: 'Pourquoi il est fâché ?', len(idx['planos']): 'Derrière la colère,\nil y a souvent une raison.'}
tmp = os.path.join(D, 'montaje'); os.makedirs(tmp, exist_ok=True)
for p in idx['planos']:
    for g in range(p['inicio'], p['inicio'] + p['n']):
        im = Image.open(os.path.join(D, f'f_{g:04d}.png')).convert('RGB').resize((1080, 1920), Image.LANCZOS)
        t = TEXTOS.get(p['plano'])
        if t:
            d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 62)
            d.multiline_text((540, 1560), t, font=f, fill='white', anchor='mm', align='center', stroke_width=6, stroke_fill='#3A6E8C')
        im.save(os.path.join(tmp, f's_{g:04d}.png'))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(idx['fps']), '-i', os.path.join(tmp, 's_%04d.png'),
                '-r', '30', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '21', '-movflags', '+faststart', OUT], check=True)
print('ok', OUT)

"""Monta el STORYBOARD como diapositivas: la cabecera (imagen de Avril) y luego cada foto unos segundos, con un
fundido suave entre fotos. Arriba, la nota en español (solo para revisar la historia; no va en el vídeo final);
abajo, los textos en francés del guion. Vertical 1080x1920, 30 fps.
Uso: python3 montar_storyboard.py <dir_fotos> <cabecera.png> <salida.mp4> [segundos_por_foto]"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
D, INTRO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SEG = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
FPS, FUNDIDO, W, H = 30, 0.6, 1080, 1920
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fotos = json.load(open(os.path.join(D, 'fotos.json')))

def cabecera():
    im = Image.open(INTRO).convert('RGB'); fondo = Image.new('RGB', (W, H), im.getpixel((10, 10)))   # su lavanda
    k = W / im.width; im = im.resize((W, round(im.height * k)), Image.LANCZOS); fondo.paste(im, (0, (H - im.height) // 2))
    return fondo

def lamina(f):
    im = Image.open(os.path.join(D, f'foto_{f["foto"]:02d}.png')).convert('RGB').resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im, 'RGBA'); fn = ImageFont.truetype(FONT, 38)
    # nota de revisión (arriba, en una franja)
    palabras, lineas, l = f['nota'].split(), [], ''
    for p in palabras:
        if d.textlength(l + ' ' + p, font=fn) > W - 120: lineas.append(l); l = p
        else: l = (l + ' ' + p).strip()
    lineas.append(l); txt = f'{f["foto"]}. ' + '\n'.join(lineas)
    alto = 60 + 48 * len(lineas)
    d.rectangle((0, 0, W, alto), fill=(30, 40, 60, 150))
    d.multiline_text((50, 30), txt, font=fn, fill='white', spacing=10)
    if f.get('texto'):
        ft = ImageFont.truetype(FONT, 62)
        d.multiline_text((W // 2, 1560), f['texto'], font=ft, fill='white', anchor='mm', align='center', stroke_width=6, stroke_fill='#3A6E8C')
    return im

laminas = [(cabecera(), 3.0)] + [(lamina(f), SEG) for f in fotos]
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                      '-i', '-', '-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', OUT],
                     stdin=subprocess.PIPE)
nf = round(FUNDIDO * FPS)
for j, (im, seg) in enumerate(laminas):
    for _ in range(round(seg * FPS) - nf): p.stdin.write(im.tobytes())
    if j + 1 < len(laminas):
        sig = laminas[j + 1][0]
        for t in range(nf): p.stdin.write(Image.blend(im, sig, (t + 1) / (nf + 1)).tobytes())
    else:
        for _ in range(nf): p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print('ok', OUT)

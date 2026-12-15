"""Ajusta el color base de los pulpos para que, con la luz de cada fondo, el render dé el mismo color
que los renders originales de Avril (diseno/pulpos/morado.png y rojo.png).
Uso: python3 calibrar_color.py <variante> [iteraciones]"""
import colorsys, json, os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); VAR = sys.argv[1]; IT = int(sys.argv[2]) if len(sys.argv) > 2 else 4
REF = os.path.join(HERE, '..', '..', 'diseno', 'pulpos'); CAL = os.path.join(HERE, 'colores_calibrados.json')
TMP = os.environ.get('TMPDIR_CAL', '/tmp')

def lin(c): c /= 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def srgb(x): x = max(0, min(1, x)); return round(255 * (x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055))
def hx(rgb): return '#%02X%02X%02X' % tuple(rgb)
def unhx(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]

def median_hue(im, box, hue, tol=0.04, minv=0.35):
    W, H = im.size; px = []
    for y in range(int(box[1] * H), int(box[3] * H), 2):
        for x in range(int(box[0] * W), int(box[2] * W), 2):
            p = im.getpixel((x, y))
            if len(p) == 4 and p[3] < 250: continue
            h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in p[:3]))
            if v > minv and s > 0.25 and min(abs(h - hue), 1 - abs(h - hue)) < tol: px.append(p[:3])
    px.sort(key=lambda p: sum(p)); return px[len(px) // 2] if px else None

def hue_of(h): return colorsys.rgb_to_hsv(*(c / 255 for c in unhx(h)))[0]
mo, ro = Image.open(os.path.join(REF, 'morado.png')).convert('RGBA'), Image.open(os.path.join(REF, 'rojo.png')).convert('RGBA')
TARGET = {  # mediana de color del cuerpo y de los labios en los renders originales
    'morado': [median_hue(mo, (0.1, 0.25, 0.9, 0.95), hue_of('#9875E8')), median_hue(mo, (0.4, 0.5, 0.6, 0.62), hue_of('#C34864'))],
    'rojo': [median_hue(ro, (0.1, 0.25, 0.9, 0.95), hue_of('#E96459')), median_hue(ro, (0.4, 0.5, 0.62, 0.62), hue_of('#DE779E'))]}
print('objetivo', {k: [hx(c) for c in v] for k, v in TARGET.items()})
# zonas de cada pulpo en el render vertical (fracciones del ancho/alto)
BOX = {'morado': [(0.04, 0.50, 0.47, 0.76), (0.155, 0.625, 0.215, 0.665)],
       'rojo': [(0.53, 0.50, 0.97, 0.76), (0.805, 0.628, 0.865, 0.668)]}
cal = json.load(open(CAL)) if os.path.exists(CAL) else {}
cur = cal.get(VAR, {'morado': ['#8A5CE0', '#C34864'], 'rojo': ['#E5443A', '#DE779E']})
for it in range(IT):
    cal[VAR] = cur; json.dump(cal, open(CAL, 'w'), indent=2)
    subprocess.run(['blender', '-b', '-P', os.path.join(HERE, 'fondos_arrecife.py'), '--', TMP, VAR, '--preview'], capture_output=True)
    im = Image.open(os.path.join(TMP, f'fondo{VAR}_prev.png')).convert('RGB'); err = 0
    for k in ('morado', 'rojo'):
        for j in (0, 1):
            got = median_hue(im, BOX[k][j], hue_of(cur[k][j]), tol=0.06, minv=0.2); tgt = TARGET[k][j]
            if not got: print('sin muestra', k, j); continue
            base = unhx(cur[k][j]); new = []
            for b, g, t in zip(base, got, tgt):
                gain = lin(t) / max(lin(g), 1e-4); new.append(srgb(lin(b) * gain))
            err += sum(abs(a - b) for a, b in zip(got, tgt))
            print(f'it{it} {k} {"cuerpo" if j == 0 else "labio"}: render {hx(got)} objetivo {hx(tgt)} -> base {hx(new)}')
            cur[k][j] = hx(new)
    print('error total', err)
    if err < 24: break
cal[VAR] = cur; json.dump(cal, open(CAL, 'w'), indent=2); print('guardado', cur)

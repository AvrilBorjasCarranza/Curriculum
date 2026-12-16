"""Práctica 1: el pulpo morado parpadeando (plano del morado, fondo 5, 1080x1920, 30 fps).
Solo se mueven los ojos, así que se renderiza una vez cada apertura distinta y el vídeo repite los fotogramas iguales.
Uso: blender -b -P practica_parpadeo.py -- <dir_frames>      y luego ffmpeg (ver montar al final del log)
Curva del parpadeo (fotogramas a 30 fps): cierra rápido (3), cerrado (2), abre más despacio (4): se ve natural.
"""
import bpy, json, os, sys
ARGV = sys.argv[sys.argv.index('--') + 1:]; OUTD = ARGV[0]
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fondos_arrecife.py')
sys.argv = ['blender', '--', OUTD, '5', '--no-render', '--cam=morado']
exec(compile(open(__file__).read(), __file__, 'exec'))
sc.cycles.samples = 48; sc.render.resolution_percentage = 100
boca('morado', 'seria')            # neutra: aún no descubre la alegría
BLINK = [1.0, 0.55, 0.15, 0.08, 0.08, 0.3, 0.6, 0.85, 1.0]
DUR = 120                           # 4 s; parpadeo simple en el 1 s y doble al final (2,8 s y 3,1 s)
timeline = [1.0] * DUR
for start in (30, 84, 94):
    for i, a in enumerate(BLINK): timeline[start + i] = a
os.makedirs(OUTD, exist_ok=True)
sc.render.image_settings.color_mode = 'RGBA'
for a in sorted(set(timeline), reverse=True):
    f = os.path.join(OUTD, f'ojos_{a:.2f}.png')
    if os.path.exists(f): continue
    ojos('morado', a); sc.render.filepath = f
    # fotograma completo solo con los ojos abiertos; el resto, solo la zona de los ojos (se pega encima)
    sc.render.use_border = a < 1.0; sc.render.use_crop_to_border = False
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = 0.12, 0.75, 0.38, 0.58
    bpy.ops.render.render(write_still=True); print('LISTO', f)
json.dump(timeline, open(os.path.join(OUTD, 'timeline.json'), 'w'))

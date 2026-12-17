"""Práctica 5: el morado saluda (fondo 5, BAJA CALIDAD de práctica, 30 fps).
Saluda con un tentáculo del COSTADO (regla: costados para saludar, delanteros para cruzar los brazos).
El tentáculo es una metaball que solo se mueve: para saludar sube más que en otros gestos (TOPE_SALUDO), por el costado, se balancea de lado a lado
tres veces y vuelve a bajar. El cuerpo se inclina un poco hacia el otro lado y bota suave. Boca neutra. Parpadea.
Uso: blender -b -P practica_saludar.py -- <dir_frames> [--frames 0,30,60]
"""
import bpy, json, math, os, sys
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; OUTD = ARGV[0]
ONLY = [int(x) for x in ARGV[ARGV.index('--frames') + 1].split(',')] if '--frames' in ARGV else None
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fondos_arrecife.py')
sys.argv = ['blender', '--', OUTD, '5', '--no-render']
exec(compile(open(__file__).read(), __file__, 'exec'))

sc.render.resolution_percentage = 30; sc.cycles.samples = 8; sc.render.use_persistent_data = True
MO, RO = bpy.data.objects['morado'], bpy.data.objects.get('rojo')
if RO:
    for o in [RO] + list(RO.children_recursive): o.hide_render = True
bpy.data.objects['piedrecita'].hide_render = True
L0, S0, R0 = MO.location.copy(), MO.scale.copy(), MO.rotation_euler.copy()
boca('morado', 'seria')

# plano medio del morado, a la altura de los ojos, fijo (se ve el cuerpo entero y el saludo)
c = link(bpy.data.objects.new('cam_saludo', bpy.data.cameras.new('cam_saludo')))
c.data.lens = 45; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36
c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 4; c.data.dof.focus_object = MO
c.location = (-1.4, -7.2, 1.45); c.rotation_euler = (Vector((-1.5, 0, 0.95)) - c.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = c

K = COSTADOS[1]               # tentáculo del costado que saluda
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(f, a, b): return ease((f - a) / (b - a))

SUBE0, SUBE1, BAJA0, BAJA1, DUR = 12, 24, 66, 78, 96
BLINK = [1.0, 0.55, 0.15, 0.08, 0.08, 0.3, 0.6, 0.85, 1.0]; BLINK_AT = 82

def estado(f):
    up = seg(f, SUBE0, SUBE1) * (1 - seg(f, BAJA0, BAJA1))
    w = math.sin((f - SUBE1) / (BAJA0 - SUBE1) * 3 * 2 * math.pi) if SUBE1 <= f < BAJA0 else 0.0   # 3 vaivenes
    a = BLINK[f - BLINK_AT] if BLINK_AT <= f < BLINK_AT + len(BLINK) else 1.0
    # de frente, el vaivén se ve como sube-baja + abre-cierra hacia fuera (dentro del límite: altura de la boca)
    return dict(lift=up * (90 - 32 * (0.5 + 0.5 * w)), side=14 * w * up, roll=-6 * up, gira=12 * up,
                sq=1 + 0.025 * up * abs(w), ojo=a)

def aplicar(e):
    tentaculos_reset('morado'); tentaculo('morado', K, lift=e['lift'], side=e['side'], tope=TOPE_SALUDO)
    MO.rotation_euler = (R0.x, R0.y + math.radians(e['roll']), R0.z - math.radians(e['gira']))   # se gira un poco hacia el saludo
    MO.scale = (S0.x / math.sqrt(e['sq']), S0.y / math.sqrt(e['sq']), S0.z * e['sq'])
    ojos('morado', e['ojo'])

os.makedirs(OUTD, exist_ok=True)
timeline, unicos = [], {}
for f in range(DUR):
    key = json.dumps({k: round(v, 4) for k, v in estado(f).items()}, sort_keys=True)
    unicos.setdefault(key, f); timeline.append(unicos[key])
for f in sorted(set(timeline)):
    if ONLY and f not in ONLY: continue
    out = os.path.join(OUTD, f'u_{f:04d}.png')
    if os.path.exists(out): continue
    aplicar(estado(f)); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('LISTO', f, flush=True)
json.dump(timeline, open(os.path.join(OUTD, 'timeline.json'), 'w'))
print('fotogramas únicos:', len(set(timeline)))

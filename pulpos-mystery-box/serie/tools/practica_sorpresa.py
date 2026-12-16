"""Práctica 4: el morado pasa de cara neutra a sorprendido (fondo 5, BAJA CALIDAD de práctica, 30 fps).
1) neutro; 2) ¡sorpresa!: da un saltito (se estira hacia arriba y levanta un poco los tentáculos, sin estirarlos),
los ojos se abren un poquito más y la boca se abre a su forma original (el círculo del modelo), moviendo solo los puntos
de la curva, con un pequeño rebote; 3) parpadea dos veces seguidas; 4) se queda sorprendido. Sigue morado. Sin cejas.
Uso: blender -b -P practica_sorpresa.py -- <dir_frames> [--frames 0,20,40]
"""
import bpy, json, math, os, sys
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; OUTD = ARGV[0]
ONLY = [int(x) for x in ARGV[ARGV.index('--frames') + 1].split(',')] if '--frames' in ARGV else None
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fondos_arrecife.py')
sys.argv = ['blender', '--', OUTD, '5', '--no-render']
exec(compile(open(__file__).read(), __file__, 'exec'))

sc.render.resolution_percentage = 30; sc.cycles.samples = 8; sc.render.use_persistent_data = True
MO, RO = bpy.data.objects['morado'], bpy.data.objects['rojo']
for o in [RO] + list(RO.children_recursive): o.hide_render = True
bpy.data.objects['piedrecita'].hide_render = True
L0, S0 = MO.location.copy(), MO.scale.copy()

# cámara: el mismo primer plano de la práctica del enojo
c = link(bpy.data.objects.new('cam_sorpresa', bpy.data.cameras.new('cam_sorpresa')))
c.data.lens = 55; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36
c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 4; c.data.dof.focus_object = MO
c.location = (-1.35, -7.2, 1.55); c.rotation_euler = (Vector((-1.5, 0, 1.0)) - c.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = c

EYES = [o for o in MO.children if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'ojo']
for o in EYES:
    o['z0'] = o.location.z; o['h'] = max(v.co.z for v in o.data.vertices) - min(v.co.z for v in o.data.vertices)
def abrir(a, grande):
    """a = apertura del parpadeo (1 abierto, 0.08 cerrado); grande = ojos un poquito más abiertos por la sorpresa."""
    for o in EYES:
        a2 = max(0.08, a); o.scale = (grande, grande, a2 * grande)
        o.location.z = o['z0'] - o['h'] * 0.5 * (1 - a2) * 0.55

BOCA = bpy.data.objects['morado_boca']; rx, rz, th = BOCA['rx'], BOCA['rz'], BOCA['th']
t1 = th * 1.25; sep = 2 * t1 + 0.016; w = rx * 1.08
SERIA = [(-w, 0), (0, sep / 2), (w, 0), (0, -sep / 2)]
CIRCULO = [(-rx, 0), (0, rz), (rx, 0), (0, -rz)]          # la boca original del modelo

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def seg(f, a, b): return ease((f - a) / (b - a))

HOLD0, SUSTO, DUR = 14, 20, 84            # neutro → ¡sorpresa! (6 fotogramas, rápido) → se queda
BLINK = [1.0, 0.55, 0.15, 0.08, 0.3, 0.7, 1.0]   # parpadeo rápido (sorprendido)
BLINKS = (36, 44)                         # dos parpadeos seguidos

def estado(f):
    t = seg(f, HOLD0, SUSTO)
    over = math.sin(math.pi * seg(f, SUSTO - 2, SUSTO + 6)) * 0.12 if f >= SUSTO - 2 else 0   # rebote de la boca
    salto = math.sin(math.pi * seg(f, HOLD0, SUSTO + 8)) if HOLD0 <= f <= SUSTO + 8 else 0
    asienta = math.sin(math.pi * seg(f, SUSTO + 8, SUSTO + 16)) if SUSTO + 8 < f < SUSTO + 16 else 0
    a = 1.0
    for b in BLINKS:
        if b <= f < b + len(BLINK): a = BLINK[f - b]
    return dict(boca=t, over=over, z=0.12 * salto, sq=1 + 0.05 * salto - 0.035 * asienta, lift=12 * salto + 4 * t,
                ojo=a, grande=mix(1.0, 1.08, t))

def aplicar(e):
    MO.location = L0 + Vector((0, 0, e['z']))
    MO.scale = (S0.x / math.sqrt(e['sq']), S0.y / math.sqrt(e['sq']), S0.z * e['sq'])
    for k in range(8): tentaculo('morado', k, lift=e['lift'])
    abrir(e['ojo'], e['grande'])
    k = 1 + e['over']
    for bp, (p, q) in zip(BOCA.data.splines[0].bezier_points, zip(SERIA, CIRCULO)):
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
        bp.co = Vector((mix(p[0], q[0] * k, e['boca']), mix(p[1], q[1] * k, e['boca']), 0))
    BOCA.data.bevel_depth = mix(t1, th, e['boca'])

os.makedirs(OUTD, exist_ok=True)
timeline, unicos = [], {}
for f in range(DUR):
    key = json.dumps({k: round(v, 4) for k, v in estado(f).items()}, sort_keys=True)
    unicos.setdefault(key, f); timeline.append(unicos[key])
for f in sorted(set(timeline)):
    if ONLY and f not in ONLY: continue
    out = os.path.join(OUTD, f'u_{f:04d}.png')
    if os.path.exists(out): continue
    aplicar(estado(f)); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('LISTO', f)
json.dump(timeline, open(os.path.join(OUTD, 'timeline.json'), 'w'))
print('fotogramas únicos:', len(set(timeline)))

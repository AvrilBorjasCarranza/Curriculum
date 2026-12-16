"""Práctica 2: el pulpo morado camina (fondo 5, BAJA CALIDAD de práctica: 30 %, 8 muestras, 30 fps, 4 s).
Paso corto y tierno: el cuerpo rebota (aplasta al apoyar, se estira un poco arriba), se balancea de lado a lado y se
inclina hacia delante. Los tentáculos se levantan por turnos en dos grupos alternos, SIN estirarse ni deformarse
(regla: su base siempre redonda; solo un giro pequeño). Al llegar se gira a cámara, se asienta y parpadea.
Uso: blender -b -P practica_caminar.py -- <dir_frames> [--frames 0,20,40]
"""
import bpy, json, math, os, sys
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; OUTD = ARGV[0]
ONLY = [int(x) for x in ARGV[ARGV.index('--frames') + 1].split(',')] if '--frames' in ARGV else None
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fondos_arrecife.py')
sys.argv = ['blender', '--', OUTD, '5', '--no-render']
exec(compile(open(__file__).read(), __file__, 'exec'))

sc.render.resolution_percentage = 30; sc.cycles.samples = 8; sc.render.use_compositing = True; sc.render.use_persistent_data = True
MO, RO = bpy.data.objects['morado'], bpy.data.objects['rojo']
for o in [RO] + list(RO.children_recursive): o.hide_render = True      # práctica solo con el morado
bpy.data.objects['piedrecita'].hide_render = True
boca('morado', 'seria')            # neutra: aún no descubre la alegría
L0, S0 = MO.location.copy(), MO.scale.copy()

# cámara: a la altura de los ojos, de frente, fija (estilo serie); el morado entra por la izquierda
c = link(bpy.data.objects.new('cam_caminar', bpy.data.cameras.new('cam_caminar')))
c.data.lens = 34; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36
c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 5.6; c.data.dof.focus_object = MO
c.location = (-1.3, -8.0, 1.9); c.rotation_euler = (Vector((-1.3, 0, 1.05)) - c.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = c

X0, X1 = -4.3, -1.3          # de dónde a dónde camina
WALK_END = 72                # 2,4 s caminando
STEP = 9                     # fotogramas por paso (≈ 3,3 pasos/s)
TURN_END = 84                # se gira a cámara y se asienta
DUR = 120
BLINK = [1.0, 0.55, 0.15, 0.08, 0.08, 0.3, 0.6, 0.85, 1.0]; BLINK_AT = 98

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

def estado(f):
    """Devuelve la pose del fotograma f como diccionario (para detectar fotogramas idénticos)."""
    if f <= WALK_END:
        p = f / WALK_END; x = X0 + (X1 - X0) * (0.06 * p + 0.94 * ease(p) if p < 1 else 1)  # arranca y frena suave
        ph = (f % STEP) / STEP; s = math.sin(math.pi * ph)            # 0 al apoyar, 1 en lo alto del paso
        lado = 1 if (f // STEP) % 2 == 0 else -1
        amp = min(1, f / 6, (WALK_END - f) / 8 + 0.0) if f < WALK_END else 0
        return dict(x=x, z=0.11 * s * amp, sq=1 + amp * (0.035 * s - 0.05 * (1 - s) ** 6),
                    roll=4.5 * lado * s * amp, lean=5 * amp, face=62, lift_a=14 * s * amp if lado > 0 else 0,
                    lift_b=14 * s * amp if lado < 0 else 0, ojos=1.0)
    t = ease((f - WALK_END) / (TURN_END - WALK_END))
    settle = math.sin(min(1, (f - WALK_END) / (TURN_END - WALK_END + 6)) * math.pi) * 0.04
    a = BLINK[f - BLINK_AT] if BLINK_AT <= f < BLINK_AT + len(BLINK) else 1.0
    return dict(x=X1, z=0, sq=1 - settle, roll=0, lean=5 * (1 - t), face=62 * (1 - t), lift_a=0, lift_b=0, ojos=a)

def aplicar(e):
    MO.location = L0 + Vector((e['x'] - L0.x, 0, e['z']))
    MO.rotation_euler = (math.radians(e['lean']), math.radians(e['roll']), math.pi + math.radians(e['face']))
    MO.scale = (S0.x / math.sqrt(e['sq']), S0.y / math.sqrt(e['sq']), S0.z * e['sq'])
    for k in range(8): tentaculo('morado', k, lift=e['lift_a'] if k % 2 == 0 else e['lift_b'])
    ojos('morado', e['ojos'])

os.makedirs(OUTD, exist_ok=True)
timeline, unicos = [], {}
for f in range(DUR):
    e = estado(f); key = json.dumps({k: round(v, 4) for k, v in e.items()}, sort_keys=True)
    if key not in unicos: unicos[key] = f
    timeline.append(unicos[key])
for f in sorted(set(timeline)):
    if ONLY and f not in ONLY: continue
    out = os.path.join(OUTD, f'u_{f:04d}.png')
    if os.path.exists(out): continue
    aplicar(estado(f)); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('LISTO', f)
json.dump(timeline, open(os.path.join(OUTD, 'timeline.json'), 'w'))
print('fotogramas únicos:', len(set(timeline)))

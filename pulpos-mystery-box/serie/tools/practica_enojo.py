"""Práctica 3: el morado pasa de cara neutra a enojado (fondo 5, BAJA CALIDAD de práctica, 30 fps).
Orden: primero la cara, después el color. 1) lo nota: entrecierra los ojos y aprieta la boca; 2) toma aire: se estira y abre los tentáculos (sin estirarlos);
3) cambia la cara: parpadea hacia los ojos rasgados del rojo y la boca pasa a la ovalada del rojo moviendo solo los
puntos de la curva; 4) después el color: todo el cuerpo a la vez, en degradado suave, hasta el rojo calibrado, y el 💢 sale con pop;
5) se asienta con un pequeño «hmph» de lado a lado. Sin cejas.
Uso: blender -b -P practica_enojo.py -- <dir_frames> [--frames 0,30,60]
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
L0, S0, R0 = MO.location.copy(), MO.scale.copy(), MO.rotation_euler.copy()

# --- 💢: copia del símbolo del modelo del rojo, con origen en su centro (para el pop)
SRC = [o for o in RO.children if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'rojosimbolo']
cen = sum((sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices) for o in SRC), Vector()) / len(SRC)
sym = link(bpy.data.objects.new('morado_simbolo', None)); sym.parent = MO; sym.location = cen; sym.scale = (0, 0, 0)
for o in SRC:   # el 💢 son 4 piezas: se copian todas y cuelgan de un vacío en su centro
    p = o.copy(); p.data = o.data.copy(); link(p)
    for v in p.data.vertices: v.co -= cen
    p.parent = sym; p.location = (0, 0, 0)
for o in [RO] + list(RO.children_recursive): o.hide_render = True
bpy.data.objects['piedrecita'].hide_render = True

# --- color: todo el cuerpo pasa a la vez del morado al rojo (calibrados) en un degradado suave, sin ola
CUERPO = bpy.data.materials['moradocuerpo'].node_tree.nodes['Principled BSDF'].inputs['Base Color']
C0, C1 = Vector(hexrgb(vivo(COL['morado'][0]))), Vector(hexrgb(vivo(COL['rojo'][0])))
LIP = bpy.data.materials['moradolabio'].node_tree.nodes['Principled BSDF'].inputs['Base Color']
LIP0, LIP1 = Vector(hexrgb(COL['morado'][1])), Vector(hexrgb(COL['rojo'][1]))

# --- cámara: plano medio corto de la cara, a la altura de los ojos, fija
c = link(bpy.data.objects.new('cam_enojo', bpy.data.cameras.new('cam_enojo')))
c.data.lens = 55; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36
c.data.dof.use_dof = True; c.data.dof.aperture_fstop = 4; c.data.dof.focus_object = MO
c.location = (-1.35, -7.2, 1.55); c.rotation_euler = (Vector((-1.5, 0, 1.0)) - c.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = c

EYES = [o for o in MO.children if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'ojo']
# ojos rasgados: no se puede transformar un ojo redondo en el del rojo (mallas distintas), así que el morado
# «parpadea hacia el enojo»: cierra sus ojos redondos y abre los ojos rasgados del modelo del rojo
EYES_R = []
for o in RO.children:
    if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'ojo':
        e2 = o.copy(); link(e2); e2.parent = MO; e2.location = o.location.copy(); EYES_R.append(e2)
for o in EYES + EYES_R:
    o['z0'] = o.location.z; o['h'] = max(v.co.z for v in o.data.vertices) - min(v.co.z for v in o.data.vertices)
def abrir(objs, a):
    for o in objs:
        o.hide_render = a <= 0.0
        a2 = max(0.08, a); o.scale = (1, 1, a2); o.location.z = o['z0'] - o['h'] * 0.5 * (1 - a2) * 0.55
BOCA = bpy.data.objects['morado_boca']; rx, th = BOCA['rx'], BOCA['th']
t1 = th * 1.25; sep = 2 * t1 + 0.016; w = rx * 1.08
SERIA = [(-w, 0), (0, sep / 2), (w, 0), (0, -sep / 2)]
APRETADA = [(-w * 0.9, 0), (0, sep / 2), (w * 0.9, 0), (0, -sep / 2)]
ENOJO = [(-0.135, 0), (0, 0.075), (0.135, 0), (0, -0.075)]     # boca ovalada aplastada del modelo del rojo

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def seg(f, a, b): return ease((f - a) / (b - a))
def lerp_pts(A, B, t): return [(mix(p[0], q[0], t), mix(p[1], q[1], t)) for p, q in zip(A, B)]

# ORDEN: primero cambia la cara (ojos y boca) con el cuerpo aún morado, y DESPUÉS cambia el color; el 💢 sale al final
HOLD0, NOTA, AIRE, CARA = 12, 22, 30, 42      # neutro → lo nota → toma aire → cara enojada
SW = 36                                       # fotograma en que se cambian los ojos (cerrados)
COLOR0, COLOR1 = 46, 62                       # todo el cuerpo de morado a rojo a la vez
ASIENTA, DUR = 76, 92

def estado(f):
    n = seg(f, HOLD0, NOTA); a = seg(f, NOTA, AIRE); cb = seg(f, AIRE, CARA); col = seg(f, COLOR0, COLOR1)
    s = seg(f, COLOR1, ASIENTA)
    sq = 1 + 0.045 * a * (1 - col) - 0.04 * math.sin(math.pi * s)       # se estira al tomar aire, aplasta al asentarse
    P0 = COLOR1 - 4                                                     # 💢: 0 → 1,15 → 1 cuando ya casi es rojo
    pop = 0.0 if f < P0 else (1.15 * ease((f - P0) / 5) if f < P0 + 5 else mix(1.15, 1.0, seg(f, P0 + 5, P0 + 9)))
    sh = math.sin((f - COLOR1) / 14 * 2 * math.pi * 2) * 3 * (1 - s) if COLOR1 <= f < ASIENTA else 0
    return dict(sq=sq, roll=sh, lift=10 * a * (1 - 0.6 * col),
                ojoP=0.0 if f >= SW else mix(1, 0.88, n) * (1 - 0.92 * seg(f, SW - 4, SW)),
                ojoR=0.0 if f < SW else mix(0.08, 1.0, seg(f, SW, SW + 5)),
                boca_t=cb, boca_n=n, color=col, lip=col, pop=pop)

def aplicar(e):
    MO.scale = (S0.x / math.sqrt(e['sq']), S0.y / math.sqrt(e['sq']), S0.z * e['sq'])
    MO.rotation_euler = (R0.x, R0.y + math.radians(e['roll']), R0.z)
    for k in range(8): tentaculo('morado', k, lift=e['lift'])
    abrir(EYES, e['ojoP']); abrir(EYES_R, e['ojoR'])
    P = lerp_pts(lerp_pts(SERIA, APRETADA, e['boca_n']), ENOJO, e['boca_t'])
    for bp, (x, y) in zip(BOCA.data.splines[0].bezier_points, P):
        bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.co = Vector((x, y, 0))
    BOCA.data.bevel_depth = mix(t1, 0.06, e['boca_t'])
    CUERPO.default_value = tuple(C0.lerp(C1, e['color']))
    LIP.default_value = tuple(LIP0.lerp(LIP1, e['lip']))
    sym.scale = (e['pop'],) * 3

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

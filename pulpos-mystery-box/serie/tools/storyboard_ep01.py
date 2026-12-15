"""Storyboard del guion 3 «Le petit caillou» en Blender: cada viñeta = pose (cuerpo + tentáculos + ojos + boca) y cámara,
renderizada en la escena real (fondo 5, modelos de Avril, rig de tentáculos).
Cámara inspirada en el lenguaje preescolar tipo Pocoyo: a la altura de los ojos, de frente, planos fijos con cortes en la
acción, acercamientos lentos y alguna mirada a cámara. El dinamismo va en las poses (tentáculos, squash & stretch).

Reglas: los cuerpos nunca se tocan (comprobación de distancia), sin cejas, boca de curva, el morado casi siempre con la boca
cerrada, parpadeos.
Uso: blender -b -P storyboard_ep01.py -- <salida_dir> [--solo 1,4,9]
Después: python3 hoja_storyboard.py <salida_dir> <hoja.png>
"""
import bpy, json, math, os, sys
from mathutils import Vector

ARGV = sys.argv[sys.argv.index('--') + 1:]
OUT = ARGV[0]; SOLO = [int(x) for x in ARGV[ARGV.index('--solo') + 1].split(',')] if '--solo' in ARGV else None
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fondos_arrecife.py')
sys.argv = ['blender', '--', OUT, '5', '--preview', '--no-render']
exec(compile(open(__file__).read(), __file__, 'exec'))

sc.render.resolution_percentage = 50; sc.cycles.samples = 32
MO, RO = bpy.data.objects['morado'], bpy.data.objects['rojo']
PIEDRA = bpy.data.objects['piedrecita']
HOME = {o.name: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in (MO, RO, PIEDRA)}
MO_BODY = bpy.data.materials['moradocuerpo'].node_tree.nodes['Principled BSDF'].inputs['Base Color']
RO_BODY = bpy.data.materials['rojocuerpo'].node_tree.nodes['Principled BSDF'].inputs['Base Color']
MO_COLOR = tuple(MO_BODY.default_value)
FACE = {'morado': 0.0, 'rojo': 0.0}
MIN_DIST = 2.75  # distancia mínima entre centros: los cuerpos nunca se fusionan

# ---- ojos de enojo para el morado cuando se vuelve rojo (la emoción va en la forma de los ojos, nunca cejas)
OJOS_MO = [o for o in MO.children if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'ojo']
for o in OJOS_MO:
    c = o.location.copy()
    th = math.radians(-28 if c.x > 0 else 28); nrm = Vector((math.sin(th), 0, math.cos(th)))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=Vector((c.x, c.y, c.z + 0.03)) + nrm * 0.5)
    cut = bpy.context.object; cut.rotation_euler = (0, th, 0); cut.hide_render = cut.hide_viewport = True; cut.parent = MO
    bo = o.modifiers.new('enojo', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; bo.show_render = False

# ---- accesorios
def texto(name, body, size, col):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = 0.06; cu.bevel_depth = 0.02
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = link(bpy.data.objects.new(name, cu)); o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(mat(name + 'm', col, 0.6)); return o
EXCL = texto('exclamacion', '!', 1.0, '#FFF4C2')
BULB = ball('bombilla', (0, 0, 0), 0.42, bub, 32)
FIL = ball('bombilla_luz', (0, 0, 0), 0.16, mat('luz', '#FFE27A', 0.4, emit=4.0), 24); FIL.parent = BULB
ALEGRIA = [ball('alegria', (0, 0, 0), r, bub, 16) for r in (0.18, 0.12, 0.22, 0.1, 0.15, 0.09)]
VAPOR = [ball('vapor', (0, 0, 0), r, bub, 16) for r in (0.1, 0.07, 0.12, 0.06, 0.09)]
POP = [ball('pop', (0, 0, 0), r, bub, 16) for r in (0.05, 0.035, 0.03, 0.025)]
PROPS = [EXCL, BULB] + ALEGRIA + VAPOR + POP

def reset():
    for o in (MO, RO, PIEDRA):
        o.location, o.rotation_euler, o.scale = (v.copy() for v in HOME[o.name])
    for p in PROPS: p.hide_render = True
    MO_BODY.default_value = MO_COLOR
    for o in OJOS_MO: o.modifiers['enojo'].show_render = False
    for n in ('morado', 'rojo'):
        tentaculos_reset(n); ojos(n, 1.0); FACE[n] = 0.0
    boca('morado', 'sonrisa'); boca('rojo', 'abierta')   # el morado, por defecto, con la boca cerrada

def pose(ob, dx=0, dy=0, dz=0, face=0, tilt=(0, 0), squash=1.0):
    """face: hacia dónde mira en grados (0 = a cámara, + = hacia la derecha del cuadro, 180 = de espaldas).
    tilt = (adelante/atrás, izquierda/derecha) en grados. squash > 1 estira hacia arriba, < 1 aplasta."""
    l, r, s = HOME[ob.name]; FACE[ob.name] = face
    ob.location = l + Vector((dx, dy, dz))
    ob.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.pi + math.radians(face))
    ob.scale = (s.x / math.sqrt(squash), s.y / math.sqrt(squash), s.z * squash)

def k_hacia(name, world_deg):
    """Tentáculo que apunta hacia una dirección del mundo (0 = derecha del cuadro, 90 = al fondo, 180 = izquierda, 270 = a cámara)."""
    return min(range(8), key=lambda k: abs((TENT_ANG[k] + 180 + FACE[name] - world_deg + 180) % 360 - 180))

def mano(name, world_deg, **kw):
    k = k_hacia(name, world_deg); tentaculo(name, k, **kw); return k

def colgando(name, ang=-18):  # tentáculos relajados hacia abajo (en el aire durante un salto)
    for k in range(8): tentaculo(name, k, lift=ang)

def morado_rojo(on=True):  # el morado se vuelve rojo: color del cuerpo del rojo + ojos de enojo
    MO_BODY.default_value = tuple(RO_BODY.default_value) if on else MO_COLOR
    for o in OJOS_MO: o.modifiers['enojo'].show_render = on

def show(p, loc): p.hide_render = False; p.location = loc

def punta(name, k):
    bpy.context.view_layer.update(); ao = bpy.data.objects[name + '_rig']
    return ao.matrix_world @ ao.pose.bones[f'T{k}b'].tail

def cam(loc, target, lens, fstop=4.0, focus=None):
    c = bpy.data.objects.get('cam_sb') or link(bpy.data.objects.new('cam_sb', bpy.data.cameras.new('cam_sb')))
    d = c.data; d.lens = lens; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    d.dof.focus_object = focus; d.dof.focus_distance = (Vector(target) - Vector(loc)).length
    sc.camera = c

# 4 cámaras clave a la altura de los ojos (estilo Pocoyo), con variantes de acercamiento y ángulo
MX, RX = HOME['morado'][0].x, HOME['rojo'][0].x
def cam_dos(push=0.0): cam((0, -8.8 + push, 2.0), (0, 0, 1.15), 34)
def cam_morado(push=0.0, lens=42): cam((MX + 0.35, -6.6 + push, 1.75), (MX, 0, 1.2), lens)
def cam_rojo(push=0.0, lens=42, low=False):
    if low: cam((RX - 0.3, -6.0, 0.75), (RX, 0, 1.65), 36)   # contrapicado: el enojo se ve más grande
    else: cam((RX - 0.35, -6.6 + push, 1.75), (RX, 0, 1.2), lens)
def cam_detalle(target, frm, lens=85): cam(frm, target, lens, 2.0, PIEDRA)

PANELES = []
def panel(t, camara, accion, texto_pantalla='', flechas=()):
    def deco(fn):
        PANELES.append(dict(n=len(PANELES) + 1, t=t, cam=camara, accion=accion, texto=texto_pantalla, flechas=list(flechas), fn=fn)); return fn
    return deco

@panel('0–3 s', 'ROJO · contrapicado fijo', 'El rojo salta a la pata coja, muy enojado, con un tentáculo encogido. «!» sobre la cabeza.',
       'Pourquoi il est fâché ?', [(0.78, 0.72, 0.78, 0.5)])
def _():
    pose(MO, dx=-4); pose(RO, dz=0.7, tilt=(0, -12), squash=1.08); colgando('rojo', -22)
    mano('rojo', 200, lift=85, curl=60); show(EXCL, RO.location + Vector((-0.1, -0.4, 2.7))); cam_rojo(low=True)

@panel('3–6 s', 'DOS · plano general fijo', 'Entra el morado saludando con un tentáculo, curioso. El rojo sigue saltando.',
       '', [(0.05, 0.62, 0.22, 0.62), (0.76, 0.58, 0.76, 0.48)])
def _():
    pose(MO, dx=-1.0, face=30, tilt=(0, 8)); mano('morado', 200, lift=95, curl=35); mano('morado', 300, lift=-10, stretch=1.15)
    pose(RO, dz=0.45, face=-10, tilt=(0, -10)); colgando('rojo'); mano('rojo', 200, lift=80, curl=60); cam_dos()

@panel('6–9 s', 'MORADO · fija', 'Intenta animarlo: baila con los tentáculos arriba y hace burbujas. Aquí sí abre la boca (ríe).',
       '', [(0.2, 0.32, 0.12, 0.25), (0.8, 0.32, 0.88, 0.25)])
def _():
    pose(MO, dz=0.25, face=15, tilt=(0, -10), squash=1.1)
    mano('morado', 175, lift=100, curl=40); mano('morado', 5, lift=100, curl=40); mano('morado', 270, lift=20)
    boca('morado', 'abierta')
    for i, b in enumerate(ALEGRIA):
        a = i * 1.05; show(b, MO.location + Vector((math.cos(a) * 1.6, -0.3, 1.3 + math.sin(a) * 1.0 + 0.5)))
    cam_morado()

@panel('9–10 s', 'DOS · fija', 'El rojo le da la espalda, se enoja más. El morado se desinfla, triste, tentáculos caídos.')
def _():
    pose(MO, face=30, squash=0.9); colgando('morado', -25); boca('morado', 'triste')
    pose(RO, face=180, dz=0.15, squash=1.06); mano('rojo', 90, lift=50); cam_dos()

@panel('10–13 s', 'MORADO · acercamiento lento + mirada a cámara', 'Piensa con un tentáculo en la «barbilla», mira a cámara… ¡idea! (bombilla de burbuja).',
       '', [(0.5, 0.95, 0.5, 0.88)])
def _():
    pose(MO, face=0, squash=1.03, tilt=(0, 6)); mano('morado', 285, lift=75, curl=85); boca('morado', 'seria')
    show(BULB, MO.location + Vector((0.0, 0, 3.15))); cam_morado(push=0.8, lens=46)

@panel('13–15 s', 'MORADO · fija (mismo encuadre)', 'Se vuelve rojo para entenderlo: cuerpo rojo, ojos rasgados, puños arriba y burbujas de enojo.')
def _():
    morado_rojo(); pose(MO, face=10, squash=0.95)
    mano('morado', 220, lift=70, curl=90); mano('morado', 320, lift=70, curl=90); boca('morado', 'seria')
    for i, b in enumerate(VAPOR): show(b, MO.location + Vector((-0.5 + i * 0.26, -0.2, 2.55 + (i % 2) * 0.35)))
    cam_morado(push=0.8, lens=46)

@panel('15–19 s', 'DOS · plano general fijo', 'Ya rojo, imita los saltos. Los dos saltan igual, como un espejo.',
       '', [(0.27, 0.66, 0.27, 0.54), (0.74, 0.66, 0.74, 0.54)])
def _():
    morado_rojo(); pose(MO, dz=0.6, face=15, tilt=(0, 10)); colgando('morado'); mano('morado', 340, lift=85, curl=60)
    pose(RO, dz=0.5, face=-15, tilt=(0, -10)); colgando('rojo'); mano('rojo', 200, lift=85, curl=60); boca('morado', 'seria'); cam_dos()

@panel('19–22 s', 'MORADO · fija', '¡Ay! Pisar duele. Levanta un tentáculo y lo mira, boca en «o».')
def _():
    morado_rojo(); pose(MO, face=-25, tilt=(-6, 14), squash=0.97)
    mano('morado', 250, lift=95, curl=-20, stretch=1.15); boca('morado', 'o'); cam_morado()

@panel('22–25 s', 'DETALLE · a ras de arena', 'Lo entiende: el rojo tiene una piedrecita pegada bajo un tentáculo.')
def _():
    pose(RO, face=-10); mano('rojo', 225, lift=12); cam_detalle((1.0, -1.25, 0.1), (0.45, -3.0, 0.5))

@panel('25–29 s', 'DOS · acercamiento lento', 'Vuelve a ser morado. Se acerca despacio, alarga un tentáculo hacia el pie del rojo, que mira hacia abajo.',
       '', [(0.3, 0.7, 0.55, 0.72)])
def _():
    pose(MO, dx=0.55, dy=-1.1, face=45, tilt=(8, 6)); boca('morado', 'seria')
    mano('morado', 30, lift=-6, stretch=1.35)
    pose(RO, face=-20, tilt=(10, 0)); mano('rojo', 225, lift=12); cam_dos(push=2.0)

def _pre_piedra(sacada=False):
    """Morado fuera de cuadro abajo-izquierda; solo entra su tentáculo hasta la piedra."""
    pose(RO, face=-10); mano('rojo', 225, lift=18)
    p = HOME['piedrecita'][0]; d = Vector((math.cos(math.radians(45)), math.sin(math.radians(45)), 0))
    reach = 1.55 if not sacada else 1.25
    c = p - d * reach; pose(MO, dx=c.x - HOME['morado'][0].x, dy=c.y - HOME['morado'][0].y, face=0)
    return mano('morado', 45, lift=-8 if not sacada else 4, curl=-6 if not sacada else 25, stretch=1.45 if not sacada else 1.2)

@panel('29–31 s', 'DETALLE · solo la «mano»', 'Primer plano de la piedra: solo entra el tentáculo del morado y la toca con cuidado.',
       '', [(0.1, 0.85, 0.4, 0.66)])
def _():
    _pre_piedra(); cam_detalle((1.0, -1.25, 0.1), (1.55, -2.8, 0.42))

@panel('31–33 s', 'DETALLE · solo la «mano»', '¡Fuera! El tentáculo saca la piedrecita y la deja rodar. *Pop* de burbujitas.',
       '', [(0.45, 0.62, 0.2, 0.75)])
def _():
    k = _pre_piedra(sacada=True); tip = punta('morado', k)
    PIEDRA.location = Vector((tip.x - 0.12, tip.y - 0.05, 0.07))
    for i, b in enumerate(POP): show(b, Vector((1.0 + 0.06 * i, -1.25, 0.25 + 0.1 * i)))
    cam_detalle((0.88, -1.3, 0.1), (1.5, -2.85, 0.42))

@panel('33–40 s', 'ROJO · fija, luego mirada a cámara', 'Sigue enojado (no cambia), pero ya no salta. Parpadea y le da un toquecito con el tentáculo: su «gracias».',
       '', [(0.35, 0.6, 0.15, 0.6)])
def _():
    PIEDRA.location = HOME['piedrecita'][0] + Vector((-0.75, -0.35, 0))
    pose(MO, dx=0.3, face=40); boca('morado', 'sonrisa'); mano('morado', 0, lift=20, stretch=1.2)
    pose(RO, face=-30, tilt=(0, -6)); ojos('rojo', 0.08); mano('rojo', 180, lift=25, stretch=1.3); cam_rojo(lens=32)

@panel('40–45 s', 'DOS · plano general fijo (cierre)', 'Se alejan juntos. El morado se gira y se despide de cámara con un tentáculo.',
       'Derrière la colère, il y a souvent une raison.', [(0.3, 0.66, 0.36, 0.56), (0.7, 0.66, 0.66, 0.56)])
def _():
    PIEDRA.location = HOME['piedrecita'][0] + Vector((-0.75, -0.35, 0))
    pose(MO, dx=0.1, dy=3.0, face=150, squash=0.98); mano('morado', 250, lift=95, curl=40); boca('morado', 'sonrisa')
    pose(RO, dx=-0.3, dy=3.2, face=180); tentaculo('rojo', 1, lift=30); tentaculo('rojo', 5, lift=-15); cam_dos(push=1.5)

os.makedirs(OUT, exist_ok=True)
meta = []
for p in PANELES:
    meta.append({k: v for k, v in p.items() if k != 'fn'})
    if SOLO and p['n'] not in SOLO: continue
    reset(); p['fn']()
    dist = (MO.location.xy - RO.location.xy).length
    if dist < MIN_DIST: raise SystemExit(f"viñeta {p['n']}: los cuerpos se tocan (distancia {dist:.2f} < {MIN_DIST})")
    sc.render.filepath = os.path.join(OUT, f"panel_{p['n']:02d}.png")
    bpy.ops.render.render(write_still=True); print('LISTO', sc.render.filepath)
json.dump(meta, open(os.path.join(OUT, 'paneles.json'), 'w'), ensure_ascii=False, indent=1)

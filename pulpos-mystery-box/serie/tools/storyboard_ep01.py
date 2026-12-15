"""Storyboard del guion 3 «Le petit caillou» en Blender: cada viñeta es una pose + una cámara, renderizada en la
escena real (fondo 5, modelos de Avril). Cámara inspirada en el lenguaje de las series preescolares tipo Pocoyo:
a la altura de los ojos, de frente, planos fijos, cortes en la acción, acercamientos lentos y alguna mirada a cámara.

Uso: blender -b -P storyboard_ep01.py -- <salida_dir> [--solo N]
Después: python3 hoja_storyboard.py <salida_dir>   (monta la hoja con tiempos y textos)
"""
import bpy, json, math, os, sys
from mathutils import Vector

ARGV = sys.argv[sys.argv.index('--') + 1:]
OUT = ARGV[0]; SOLO = [int(x) for x in ARGV[ARGV.index('--solo') + 1].split(',')] if '--solo' in ARGV else None
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['blender', '--', OUT, '5', '--preview', '--no-render']
exec(compile(open(os.path.join(HERE, 'fondos_arrecife.py')).read(), 'fondos_arrecife', 'exec'))

sc.render.resolution_percentage = 50; sc.cycles.samples = 32
MO, RO = bpy.data.objects['morado'], bpy.data.objects['rojo']
PIEDRA = bpy.data.objects['piedrecita']
HOME = {o.name: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in (MO, RO, PIEDRA)}
MO_BODY = bpy.data.materials['moradocuerpo'].node_tree.nodes['Principled BSDF'].inputs['Base Color']
RO_BODY = bpy.data.materials['rojocuerpo'].node_tree.nodes['Principled BSDF'].inputs['Base Color']
MO_COLOR = tuple(MO_BODY.default_value)

# ---- ojos de enojo para el morado cuando se vuelve rojo (la emoción va en la forma de los ojos, nunca cejas)
OJOS_MO = [o for o in MO.children if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'ojo']
for o in OJOS_MO:
    c = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    th = math.radians(-28 if c.x > 0 else 28); nrm = Vector((math.sin(th), 0, math.cos(th)))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=Vector((c.x, c.y, c.z + 0.03)) + nrm * 0.5)
    cut = bpy.context.object; cut.rotation_euler = (0, th, 0); cut.hide_render = cut.hide_viewport = True; cut.parent = MO
    bo = o.modifiers.new('enojo', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; bo.show_render = False

# ---- accesorios: «!», bombilla de burbuja, burbujas de alegría, burbujas de enojo
def texto(name, body, size, col):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = 0.06; cu.bevel_depth = 0.02
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = link(bpy.data.objects.new(name, cu)); o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(mat(name + 'm', col, 0.6)); return o
EXCL = texto('exclamacion', '!', 1.1, '#FFF4C2')
BULB = ball('bombilla', (0, 0, 0), 0.42, bub, 32)
FIL = ball('bombilla_luz', (0, 0, 0), 0.16, mat('luz', '#FFE27A', 0.4, emit=4.0), 24); FIL.parent = BULB
ALEGRIA = [ball('alegria', (0, 0, 0), r, bub, 16) for r in (0.18, 0.12, 0.22, 0.1, 0.15, 0.09)]
VAPOR = [ball('vapor', (0, 0, 0), r, bub, 16) for r in (0.1, 0.07, 0.12, 0.06)]
PROPS = [EXCL, BULB] + ALEGRIA + VAPOR

def reset():
    for o in (MO, RO, PIEDRA):
        o.location, o.rotation_euler, o.scale = (v.copy() for v in HOME[o.name])
    for p in PROPS: p.hide_render = True
    MO_BODY.default_value = MO_COLOR
    for o in OJOS_MO: o.modifiers['enojo'].show_render = False

def pose(ob, dx=0, dy=0, dz=0, face=None, tilt=(0, 0), squash=1.0):
    """face: grados hacia donde mira (0 = a cámara, + = a la derecha de cuadro, 180 = de espaldas)."""
    l, r, s = HOME[ob.name]
    ob.location = l + Vector((dx, dy, dz))
    ob.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.pi + math.radians(face if face is not None else 0))
    ob.scale = (s.x / math.sqrt(squash), s.y / math.sqrt(squash), s.z * squash)

def morado_rojo(on=True):  # el morado se vuelve rojo: color del cuerpo del rojo + ojos de enojo
    MO_BODY.default_value = tuple(RO_BODY.default_value) if on else MO_COLOR
    for o in OJOS_MO: o.modifiers['enojo'].show_render = on

def show(p, loc): p.hide_render = False; p.location = loc

def cam(loc, target, lens, fstop=4.0, focus=None):
    c = sc.camera = CAMS['dos'] if False else bpy.data.objects.get('cam_sb') or link(bpy.data.objects.new('cam_sb', bpy.data.cameras.new('cam_sb')))
    d = c.data; d.lens = lens; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    d.dof.focus_object = focus; d.dof.focus_distance = (Vector(target) - Vector(loc)).length
    sc.camera = c

# Cámaras clave a la altura de los ojos (estilo Pocoyo): x del personaje, de frente, poco picado
MX, RX = HOME['morado'][0].x, HOME['rojo'][0].x
def cam_dos(push=0.0): cam((0, -8.8 + push, 2.0), (0, 0, 1.15), 34)
def cam_morado(push=0.0, lens=42): cam((MX + 0.35, -6.6 + push, 1.75), (MX, 0, 1.2), lens)
def cam_rojo(push=0.0, lens=42): cam((RX - 0.35, -6.6 + push, 1.75), (RX, 0, 1.2), lens)
def cam_detalle(target, frm, lens=85): cam(frm, target, lens, 2.0, PIEDRA)

PANELES = []
def panel(t, camara, accion, texto_pantalla=''):
    def deco(fn): PANELES.append(dict(n=len(PANELES) + 1, t=t, cam=camara, accion=accion, texto=texto_pantalla, fn=fn)); return fn
    return deco

@panel('0–3 s', 'ROJO · fija, ojos a cámara', 'El rojo salta a la pata coja, muy enojado. Un «!» aparece sobre su cabeza.', 'Pourquoi il est fâché ?')
def _():
    pose(RO, dz=0.55, tilt=(0, -14), squash=1.06); show(EXCL, RO.location + Vector((0.15, -0.3, 2.75)))
    pose(MO, dx=-4); cam_rojo()

@panel('3–6 s', 'DOS · plano general fijo', 'Entra el morado por la izquierda y mira al rojo, curioso. El rojo sigue saltando.')
def _():
    pose(MO, dx=-0.6, face=35, tilt=(0, 6)); pose(RO, dz=0.4, face=-10, tilt=(0, 12)); cam_dos()

@panel('6–9 s', 'MORADO · fija', 'El morado intenta animarlo: sonríe, baila y hace burbujas de alegría.')
def _():
    pose(MO, dz=0.25, face=20, tilt=(0, 10), squash=1.08)
    for i, b in enumerate(ALEGRIA):
        a = i * 1.05; show(b, MO.location + Vector((math.cos(a) * 1.5, -0.3, 1.2 + math.sin(a) * 1.1 + 0.4)))
    cam_morado()

@panel('9–10 s', 'DOS · fija', 'El rojo le da la espalda y se enoja más. El morado se queda chafado.')
def _():
    pose(MO, face=30, squash=0.92); pose(RO, face=180, dz=0.2, squash=1.05); cam_dos()

@panel('10–13 s', 'MORADO · acercamiento lento + mirada a cámara', 'El morado piensa… mira a cámara. Aparece una bombilla de burbuja: ¡idea!')
def _():
    pose(MO, face=0, squash=1.04); show(BULB, MO.location + Vector((0.0, 0, 3.25))); cam_morado(push=0.8, lens=46)

@panel('13–15 s', 'MORADO · fija (mismo encuadre)', 'Se vuelve rojo para entenderlo: cuerpo rojo y ojos rasgados. Burbujas de enojo.')
def _():
    morado_rojo(); pose(MO, face=10, squash=0.96)
    for i, b in enumerate(VAPOR): show(b, MO.location + Vector((-0.4 + i * 0.27, -0.2, 2.6 + (i % 2) * 0.35)))
    cam_morado(push=0.8, lens=46)

@panel('15–19 s', 'DOS · plano general fijo', 'Ya rojo, imita los saltos del otro. Los dos saltan igual.')
def _():
    morado_rojo(); pose(MO, dz=0.5, face=15, tilt=(0, 14)); pose(RO, dz=0.45, face=-15, tilt=(0, -12)); cam_dos()

@panel('19–22 s', 'MORADO · fija', '¡Ay! Pisar duele. Se inclina y mira debajo de su tentáculo.')
def _():
    morado_rojo(); pose(MO, face=-35, tilt=(-14, 18), squash=0.95); cam_morado()

@panel('22–25 s', 'DETALLE · a ras de arena', 'Lo entiende: el rojo tiene una piedrecita pegada bajo un tentáculo.')
def _():
    pose(RO, face=-10, tilt=(8, 0)); cam_detalle((1.0, -1.25, 0.1), (0.45, -3.0, 0.5))

@panel('25–33 s', 'DOS · acercamiento lento', 'Vuelve a ser morado, se acerca despacio y le quita la piedrecita con cuidado.')
def _():
    pose(MO, dx=0.9, dy=-0.7, face=50, tilt=(10, 8)); pose(RO, face=-25, tilt=(6, 0)); cam_dos(push=2.2)

@panel('33 s', 'DETALLE · fija', '*Pop* suave: la piedrecita, fuera, rueda por la arena.')
def _():
    PIEDRA.location = HOME['piedrecita'][0] + Vector((-0.75, -0.35, 0)); pose(RO, face=-25)
    cam_detalle(tuple(PIEDRA.location + Vector((0, 0, 0.05))), (-0.15, -3.4, 0.5))

@panel('33–40 s', 'ROJO · fija, luego mirada a cámara', 'El rojo sigue enojado, pero deja de saltar. Le da un toquecito al morado: su «gracias».')
def _():
    PIEDRA.location = HOME['piedrecita'][0] + Vector((-0.75, -0.35, 0))
    pose(MO, dx=0.5, face=40); pose(RO, dx=0.1, face=-30, tilt=(0, -8)); cam_rojo(lens=36)

@panel('40–45 s', 'DOS · plano general fijo (cierre)', 'Se alejan juntos por la arena del arrecife.', 'Derrière la colère, il y a souvent une raison.')
def _():
    PIEDRA.location = HOME['piedrecita'][0] + Vector((-0.75, -0.35, 0))
    pose(MO, dx=0.55, dy=3.2, face=180, squash=0.98); pose(RO, dx=-0.6, dy=3.4, face=180); cam_dos(push=1.5)

os.makedirs(OUT, exist_ok=True)
meta = []
for p in PANELES:
    meta.append({k: v for k, v in p.items() if k != 'fn'})
    if SOLO and p['n'] not in SOLO: continue
    reset(); p['fn']()
    sc.render.filepath = os.path.join(OUT, f"panel_{p['n']:02d}.png")
    bpy.ops.render.render(write_still=True); print('LISTO', sc.render.filepath)
json.dump(meta, open(os.path.join(OUT, 'paneles.json'), 'w'), ensure_ascii=False, indent=1)

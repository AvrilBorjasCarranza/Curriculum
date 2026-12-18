"""Vídeo FLUIDO del guion 3 «Le petit caillou», sin fondo y en calidad MUY BAJA (para revisar animación e historia).
Sigue el storyboard (storyboard_ep01.py). Novedad: LOS OJOS DICEN LO QUE SIENTEN, en los dos pulpos:
  redondos = tranquilo · rasgados = enojado · más grandes = sorpresa · apretados = dolor · cerrados = respira.
  Cambiar de ojos = «parpadear hacia la emoción» (cierra unos, abre otros). Momento clave: cuando el morado le quita
  la piedrecita, al rojo le salen OJOS NORMALES: ya no está tan enojado.
Serie para niños: las caras cambian DESPACIO (≈1 s) y se quedan quietas un rato para que se vean bien.
El rojo camina COJO (no a la pata coja).
Uso: blender -b -P anim_ep01_g3.py -- <dir_frames> [--frames 0,50] [--plano 3]
Montaje: python3 montar_animatic.py <dir_frames> <salida.mp4>
"""
import bpy, json, math, os, sys
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; OUTD = ARGV[0]
ONLY = [int(x) for x in ARGV[ARGV.index('--frames') + 1].split(',')] if '--frames' in ARGV else None
PLANO = int(ARGV[ARGV.index('--plano') + 1]) if '--plano' in ARGV else None
SIN_FONDO = True                    # sin fondo
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fondos_arrecife.py')
sys.argv = ['blender', '--', OUTD, '5', '--no-render']
exec(compile(open(__file__).read(), __file__, 'exec'))
sc.render.resolution_percentage = 15; sc.cycles.samples = 2; sc.cycles.max_bounces = 2; sc.render.use_persistent_data = True

FPS = 12
MO, RO = bpy.data.objects['morado'], bpy.data.objects['rojo']
PIEDRA = bpy.data.objects['piedrecita']
HOME = {o.name: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in (MO, RO, PIEDRA)}
FACE = {'morado': 0.0, 'rojo': 0.0}
MX, RX = HOME['morado'][0].x, HOME['rojo'][0].x

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def seg(i, a, b): return ease((i - a) / (b - a))

# ---------------------------------------------------------------- colores y cara del morado (emociones)
def bsdf(m): return bpy.data.materials[m].node_tree.nodes['Principled BSDF'].inputs['Base Color']
MO_BODY, MO_LIP, RO_BODY, RO_LIP = bsdf('moradocuerpo'), bsdf('moradolabio'), bsdf('rojocuerpo'), bsdf('rojolabio')
C_MO, C_RO = Vector(MO_BODY.default_value), Vector(RO_BODY.default_value)
L_MO, L_RO = Vector(MO_LIP.default_value), Vector(RO_LIP.default_value)

def es_ojo(o): return o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'ojo'
OJOS_P = [o for o in MO.children if es_ojo(o)]
OJOS_R = [o for o in RO.children if es_ojo(o)]
OJOS_PR = []                                 # ojos rasgados del rojo, copiados al morado (para «parpadear hacia el enojo»)
for o in OJOS_R:
    e2 = o.copy(); link(e2); e2.parent = MO; e2.location = o.location.copy(); OJOS_PR.append(e2)
for o in OJOS_P + OJOS_PR + OJOS_R:
    o['z0'] = o.location.z; o['h'] = max(v.co.z for v in o.data.vertices) - min(v.co.z for v in o.data.vertices)
def abrir(objs, a, grande=1.0):
    for o in objs:
        o.hide_render = a <= 0.0; a2 = max(0.08, a)
        o.scale = (grande, grande, a2 * grande); o.location.z = o['z0'] - o['h'] * 0.5 * (1 - a2) * 0.55

SRC = [o for o in RO.children if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'rojosimbolo']
cen = sum((sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices) for o in SRC), Vector()) / len(SRC)
SIM_P = link(bpy.data.objects.new('morado_simbolo', None)); SIM_P.parent = MO; SIM_P.location = cen
for o in SRC:
    p = o.copy(); p.data = o.data.copy(); link(p)
    for v in p.data.vertices: v.co -= cen
    p.parent = SIM_P; p.location = (0, 0, 0)

BOCA = bpy.data.objects['morado_boca']; rx, rz, th = BOCA['rx'], BOCA['rz'], BOCA['th']
T1 = th * 1.25; SEP = 2 * T1 + 0.016; W = rx * 1.08; CC = 0.04
B = {'seria': ([(-W, 0), (0, SEP / 2), (W, 0), (0, -SEP / 2)], T1),
     'sonrisa': ([(-W, CC), (0, -CC + SEP / 2), (W, CC), (0, -CC - SEP / 2)], T1),
     'circulo': ([(-rx, 0), (0, rz), (rx, 0), (0, -rz)], th),
     'o': ([(-rx * 0.75, 0), (0, rz * 0.85), (rx * 0.75, 0), (0, -rz * 0.85)], th),
     'enojo': ([(-0.135, 0), (0, 0.075), (0.135, 0), (0, -0.075)], 0.06)}
def boca_mo(a, b='seria', t=1.0):
    (PA, ta), (PB, tb) = B[a], B[b]
    for bp, p, q in zip(BOCA.data.splines[0].bezier_points, PA, PB):
        bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.co = Vector((mix(p[0], q[0], t), mix(p[1], q[1], t), 0))
    BOCA.data.bevel_depth = mix(ta, tb, t)

def enojo_mo(cara, color, simbolo=0.0, ojo=1.0):
    """cara 0→1: cierra sus ojos, abre los rasgados (a mitad) y la boca va a la del rojo. color 0→1: todo el cuerpo."""
    if cara < 0.5: abrir(OJOS_P, ojo * (1 - 0.92 * ease(cara / 0.5))); abrir(OJOS_PR, 0)
    else: abrir(OJOS_P, 0); abrir(OJOS_PR, ojo * mix(0.08, 1.0, ease((cara - 0.5) / 0.4)))
    boca_mo('seria', 'enojo', ease(cara))
    MO_BODY.default_value = tuple(C_MO.lerp(C_RO, ease(color))); MO_LIP.default_value = tuple(L_MO.lerp(L_RO, ease(color)))
    SIM_P.scale = (simbolo,) * 3

# ---------------------------------------------------------------- accesorios
def texto3d(name, body, size, col):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = 0.06; cu.bevel_depth = 0.02
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = link(bpy.data.objects.new(name, cu)); o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(mat(name + 'm', col, 0.6)); return o
EXCL = texto3d('exclamacion', '!', 1.0, '#FFF4C2')
BULB = ball('bombilla', (0, 0, 0), 0.42, bub, 32)
FIL = ball('bombilla_luz', (0, 0, 0), 0.16, mat('luz', '#FFE27A', 0.4, emit=4.0), 24); FIL.parent = BULB
ALEGRIA = [ball('alegria', (0, 0, 0), r, bub, 16) for r in (0.16, 0.11, 0.2, 0.09, 0.14, 0.08)]
POP = [ball('pop', (0, 0, 0), r, bub, 16) for r in (0.05, 0.035, 0.03, 0.025)]
huella_m = mat('huella', '#D9BF85', 0.95)
HUELLAS = []
for i in range(16):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.01, location=(0, 0, 0)); h = bpy.context.object
    h.name = f'huella{i}'; h.data.materials.append(huella_m); HUELLAS.append(h)
PROPS = [EXCL, BULB, FIL] + ALEGRIA + POP + HUELLAS      # FIL: la luz de la bombilla también se esconde
if SIN_FONDO:
    keep = {o.name for o in [MO, RO, PIEDRA] + PROPS} | {o.name for x in (MO, RO) for o in x.children_recursive}
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE', 'META', 'FONT') and o.name not in keep and o.name != 'arena': o.hide_render = True
def show(p, loc, s=1.0): p.hide_render = False; p.location = loc; p.scale = (s, s, s)

# ---------------------------------------------------------------- pose y cámaras
def reset():
    for o in (MO, RO, PIEDRA): o.location, o.rotation_euler, o.scale = (v.copy() for v in HOME[o.name])
    for p in PROPS: p.hide_render = True
    FIL.hide_render = True
    PIEDRA.hide_render = True   # la piedrecita solo sale cuando la historia la enseña
    for n in ('morado', 'rojo'): tentaculos_reset(n); FACE[n] = 0.0
    enojo_mo(0, 0); abrir(OJOS_P, 1.0); abrir(OJOS_R, 1.0); boca('rojo', 'abierta')

def pose(ob, dx=0, dy=0, dz=0, face=0, tilt=(0, 0), squash=1.0):
    """face: grados (0 = a cámara, + = mira a la derecha del cuadro, 180 = de espaldas). squash > 1 estira."""
    l, r, s = HOME[ob.name]; FACE[ob.name] = face
    ob.location = l + Vector((dx, dy, dz))
    ob.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.pi + math.radians(face))
    ob.scale = (s.x / math.sqrt(squash), s.y / math.sqrt(squash), s.z * squash)

def k_hacia(name, world_deg):
    return min(range(8), key=lambda k: abs((TENT_ANG[k] + 180 + FACE[name] - world_deg + 180) % 360 - 180))
def mano(name, world_deg, **kw): k = k_hacia(name, world_deg); tentaculo(name, k, **kw); return k
def punta(name, k):
    """Centro de la metaball del tentáculo k en el mundo."""
    bpy.context.view_layer.update(); o = bpy.data.objects[name + '_mb']
    return o.matrix_world @ Vector(o.data.elements[k + 1].co)

def parpadeo(i, starts):
    BL = [1.0, 0.4, 0.08, 0.08, 0.5, 1.0]        # a 15 fps
    for s in starts:
        if s <= i < s + len(BL): return BL[i - s]
    return 1.0

def salto_cojo(name, i, per=8, alto=0.45, face=0, extra_tilt=0):
    """Salta a la pata coja: un tentáculo encogido arriba, el cuerpo bota (aplasta al caer)."""
    ph = (i % per) / per; s = math.sin(math.pi * ph)
    pose(bpy.data.objects[name], dz=alto * s, face=face, tilt=(0, extra_tilt * (1 if (i // per) % 2 else -1)),
         squash=1 + 0.08 * s - 0.1 * (1 - s) ** 8)
    for k in range(8): tentaculo(name, k, lift=-15 * s)
    mano(name, 225 + face, lift=40, curl=20)       # el tentáculo que duele, levantado (sin cruzarlo por delante)

def andar(name, i, dx0, dx1, dy0, dy1, n, face, per=5):
    t = min(1.0, i / n); ph = (i % per) / per; s = math.sin(math.pi * ph) * (1 if i < n else 0)
    lado = (i // per) % 2
    pose(bpy.data.objects[name], dx=mix(dx0, dx1, t), dy=mix(dy0, dy1, t), dz=0.1 * s, face=face,
         tilt=(5 * (i < n), 4 * s * (1 if lado else -1)), squash=1 + 0.035 * s)
    for k in range(8): tentaculo(name, k, lift=14 * s if k % 2 == lado else 0)

def cam(loc, target, lens, fstop=4.0, focus=None):
    c = bpy.data.objects.get('cam_an') or link(bpy.data.objects.new('cam_an', bpy.data.cameras.new('cam_an')))
    d = c.data; d.lens = lens; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36; d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    d.dof.focus_object = focus; d.dof.focus_distance = (Vector(target) - Vector(loc)).length
    sc.camera = c
def cam_dos(push=0.0): cam((0, -8.8 + push, 2.0), (0, 0, 1.15), 34)
def cam_morado(push=0.0, lens=42): cam((MX + 0.35, -6.6 + push, 1.75), (MX, 0, 1.2), lens)
def cam_rojo(low=False):
    if low: cam((RX - 0.3, -6.0, 0.75), (RX, 0, 1.65), 36)    # contrapicado: el enojo se ve más grande
    else: cam((RX - 0.35, -6.6, 1.75), (RX, 0, 1.2), 42)
def cam_detalle(target, frm, lens=85): cam(frm, target, lens, 2.0, PIEDRA)

# ---------------------------------------------------------------- segunda piedrecita (la que se le pega al morado)
PIEDRA.scale = PIEDRA.scale * 2.4; HOME['piedrecita'] = (HOME['piedrecita'][0], HOME['piedrecita'][1], PIEDRA.scale.copy())   # más grande: que se vea
PIEDRA2 = PIEDRA.copy(); PIEDRA2.data = PIEDRA.data.copy(); link(PIEDRA2); PIEDRA2.name = 'piedrecita2'
def piedra_bajo(p, name, k):
    """La piedrecita pegada DEBAJO de la bolita del tentáculo k (se ve porque el tentáculo está levantado)."""
    tip = punta(name, k); p.location = tip + Vector((0, 0, -BOLA_R - 0.02)); p.hide_render = False; return p.location.copy()
def mirar(objs, dx=0.0, dz=0.0):
    """Los ojos se desplazan hacia donde mira (dx>0 derecha del cuadro, dz>0 arriba)."""
    for o in objs:
        if 'x0' not in o: o['x0'] = o.location.x
        o.location.x = o['x0'] - dx * 0.07; o.location.z += dz * 0.05
def cojea(name, face=0, dx=0.0, dy=0.0, mueca=1.0, enfado=True):
    """CAMINA COJO (no va siempre a la pata coja): el momento en que apoya el tentáculo que duele. El cuerpo se hunde
    y se inclina hacia el lado sano, el tentáculo malo apenas toca la arena (un poco levantado) y la cara hace una
    mueca (ojos un poco cerrados). Es el gesto que se repite en cada paso."""
    ob = bpy.data.objects[name]
    pose(ob, dx=dx, dy=dy, dz=-0.04 * mueca, face=face, tilt=(4, -9 * mueca), squash=1 - 0.06 * mueca)
    mano(name, 225 + face, lift=22 * mueca)                       # el tentáculo que duele, casi sin apoyarlo
    if name == 'rojo': ojos('rojo', 1 - 0.45 * mueca)
def cam_bajo(name, k, p):
    """Detalle: cámara baja y de lado, mirando hacia ARRIBA a la bolita levantada; se ve la piedrecita debajo y
    parte del cuerpo (para saber que es un tentáculo)."""
    bpy.context.view_layer.update(); body = bpy.data.objects[name].location
    out = Vector((p.x - body.x, p.y - body.y, 0)).normalized()
    side = Vector((0, -1, 0)); loc = p + out * 1.3 + side * 1.6; loc.z = 0.22
    cam(tuple(loc), tuple(p + Vector((0, 0, 0.12)) - out * 0.25), 32, 5.0)
def cayendo(ob, k=1.0):
    ob.scale = (ob.scale.x * (1 + 0.06 * k), ob.scale.y * (1 + 0.06 * k), ob.scale.z * (1 - 0.1 * k))


# ---------------------------------------------------------------- OJOS QUE DICEN LO QUE SIENTEN
# ojos redondos del rojo: copias de los del morado, en el sitio de los suyos (rasgados)
OJOS_RN = []
for oR, oP in zip(sorted(OJOS_R, key=lambda o: o.location.x), sorted(OJOS_P, key=lambda o: o.location.x)):
    e = oP.copy(); link(e); e.parent = RO; e.location = oR.location.copy(); e.rotation_euler = oR.rotation_euler.copy()
    e['z0'] = e.location.z; e['x0'] = e.location.x; OJOS_RN.append(e)
for o in OJOS_P + OJOS_PR + OJOS_R + OJOS_RN: o['x0'] = o.location.x
def cambia_ojos(de, a, t, grande_a=1.0, grande_de=1.0):
    """Parpadea de unos ojos a otros: t 0→0.5 cierra «de», 0.5→1 abre «a»."""
    if t <= 0: abrir(de, 1.0, grande_de); abrir(a, 0.0)
    elif t < 0.5: abrir(de, 1 - 0.92 * ease(t / 0.5), grande_de); abrir(a, 0.0)
    else: abrir(de, 0.0); abrir(a, mix(0.08, 1.0, ease((t - 0.5) / 0.5)), grande_a)
BL = [0.6, 0.2, 0.08, 0.08, 0.4, 0.8]                         # parpadeo a 12 fps
def parp(i, starts):
    for s0 in starts:
        if s0 <= i < s0 + len(BL): return BL[i - s0]
    return 1.0
def pop_escala(t, over=1.2):
    if t <= 0: return 0.0
    if t < 0.5: return over * ease(t / 0.5)
    return mix(over, 1.0, ease((t - 0.5) / 0.5))
SIM_R = [o for o in RO.children if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'rojosimbolo']

def andar_cojo(name, i, dx0, dx1, n, face, per=12, dy0=0.0, dy1=0.0):
    """CAMINA COJO: paso bueno (sube un poco) y paso malo (al apoyar el tentáculo que duele se hunde, se inclina al
    lado sano y hace una mueca). Devuelve la mueca (0..1) para cerrar un poco los ojos en ese momento."""
    t = min(1.0, i / n) if n else 1.0; anda = (i < n) if n else True
    ph = (i % per) / per
    s = math.sin(math.pi * ph / 0.5) if ph < 0.5 else 0.0
    mueca = math.sin(math.pi * min(1, (ph - 0.5) / 0.4)) if ph >= 0.5 else 0.0
    if not anda: s = mueca = 0.0
    ob = bpy.data.objects[name]
    pose(ob, dx=mix(dx0, dx1, t), dy=mix(dy0, dy1, t), dz=0.08 * s - 0.05 * mueca, face=face,
         tilt=(4 * anda, 3 * s - 10 * mueca), squash=1 + 0.03 * s - 0.07 * mueca)
    for k in range(8): tentaculo(name, k, lift=12 * s if k % 2 else 0)
    mano(name, 225 + face, lift=25 - 15 * mueca)                  # el que duele: casi no lo apoya
    return mueca

_reset_base = reset
def reset():
    _reset_base(); PIEDRA2.hide_render = True
    abrir(OJOS_RN, 0.0); abrir(OJOS_R, 1.0)
    for o in OJOS_P + OJOS_PR + OJOS_R + OJOS_RN: o.location.x = o['x0']
    for o in SIM_R: o.hide_render = False

# ---------------------------------------------------------------- planos
PLANOS, TEXTOS = [], {}
def plano(seg_, nombre, texto=None):
    def deco(fn):
        PLANOS.append((round(seg_ * FPS), nombre, fn))
        if texto: TEXTOS[len(PLANOS)] = texto
        return fn
    return deco
def T(i): return i / FPS                                       # segundos dentro del plano
def S(i, a, b): return ease((T(i) - a) / (b - a))              # 0→1 entre los segundos a y b

@plano(4, 'El rojo camina cojeando, muy enojado. «!»', 'Pourquoi il est fâché ?')
def _(i):
    pose(MO, dx=-8)
    m = andar_cojo('rojo', i, 1.0, -0.2, 4 * FPS, -25)
    abrir(OJOS_R, (1 - 0.45 * m) * parp(i, [30]))
    sc_ = pop_escala((T(i) - 1.0) / 0.4)
    if sc_ > 0: show(EXCL, RO.location + Vector((-0.1, -0.4, 2.8)), sc_)
    cam_rojo(low=True)

@plano(5, 'El morado llega y lo ve: se sorprende (ojos grandes, boca en «o»)')
def _(i):
    if T(i) < 2.5: andar('morado', i, -2.6, -0.3, 0, 0, int(2.5 * FPS), 60)
    else: pose(MO, dx=-0.3, face=mix(60, 35, S(i, 2.5, 3.0)), tilt=(-6 * S(i, 2.8, 3.8), 0), squash=1 + 0.05 * S(i, 2.8, 3.8))
    abrir(OJOS_P, parp(i, [12]), 1 + 0.2 * S(i, 2.8, 3.8)); mirar(OJOS_P, S(i, 2.5, 3.0))
    boca_mo('seria', 'o', S(i, 2.8, 3.8))
    m = andar_cojo('rojo', i, 0.0, 0.0, 0, -20); abrir(OJOS_R, 1 - 0.45 * m)
    cam_dos()

@plano(5, 'Intenta animarlo: sonríe despacio, baila y hace burbujas')
def _(i):
    sw = math.sin(T(i) * 5.0); b = abs(math.sin(T(i) * 5.0))
    pose(MO, dz=0.15 * b, face=15, tilt=(0, 9 * sw), squash=1 + 0.05 * b)
    tentaculo('morado', COSTADOS[0], lift=60 + 30 * sw, tope=TOPE_SALUDO); tentaculo('morado', COSTADOS[1], lift=60 - 30 * sw, tope=TOPE_SALUDO)
    boca_mo('o', 'sonrisa', S(i, 0.3, 1.3)); abrir(OJOS_P, parp(i, [36]))
    for j, bb in enumerate(ALEGRIA):
        t = ((T(i) + j * 0.7) % 3.5) / 3.5; a = j * 1.05
        show(bb, MO.location + Vector((math.cos(a) * 1.3, -0.3, 1.6 + t * 2.0)), 1.0 if t < 0.85 else 0)
    cam_morado()

@plano(5, 'El rojo le da la espalda y se va cojeando. El morado se desinfla: deja de sonreír, ojos tristes')
def _(i):
    pose(MO, dx=-0.3, face=30, squash=mix(1.0, 0.9, S(i, 1.5, 3.0)), tilt=(6 * S(i, 1.5, 3.0), 0))
    boca_mo('sonrisa', 'seria', S(i, 1.5, 2.7)); abrir(OJOS_P, mix(1.0, 0.7, S(i, 1.8, 3.0)) * parp(i, [48]))
    mirar(OJOS_P, mix(1, 0, S(i, 1.5, 2.5)), -S(i, 1.8, 3.0))
    for k in range(8): tentaculo('morado', k, lift=-10 * S(i, 1.5, 3.0))
    if T(i) < 1.6:
        pose(RO, face=mix(-20, 170, S(i, 0.4, 1.5)), squash=1 - 0.05 * S(i, 0.4, 0.8)); mano('rojo', 225 + FACE['rojo'], lift=25)
    else: andar_cojo('rojo', i - int(1.6 * FPS), 0.0, 0.7, int(3.4 * FPS), 170)
    cam_dos()

@plano(5, 'Piensa: tentáculo a la «barbilla», mira arriba… ¡idea! Bombilla de burbuja')
def _(i):
    pose(MO, face=0, tilt=(0, 8 * S(i, 0.3, 1.2)), squash=1 + 0.06 * S(i, 3.2, 3.6), dz=0.1 * S(i, 3.2, 3.6))
    mano('morado', 285, lift=60 * S(i, 0.2, 1.2) * (1 - S(i, 3.2, 3.6)))
    abrir(OJOS_P, parp(i, [30]), 1 + 0.18 * S(i, 3.2, 3.8)); mirar(OJOS_P, 0.6 * S(i, 1.0, 2.0) * (1 - S(i, 3.2, 3.6)), S(i, 1.0, 2.0))
    boca_mo('seria', 'o', S(i, 3.3, 3.9))
    sc_ = pop_escala((T(i) - 3.2) / 0.5)
    if sc_ > 0: show(BULB, MO.location + Vector((0.0, 0, 2.85)), 0.9 * sc_); FIL.hide_render = False
    cam_morado(push=0.8, lens=46)

@plano(6, 'Se vuelve como él: primero la cara (parpadea hacia ojos rasgados, boca de enojo), luego el color, y el 💢')
def _(i):
    pose(MO, face=0, squash=1 - 0.05 * S(i, 0.5, 2.5))
    sim = pop_escala((T(i) - 5.0) / 0.4)
    enojo_mo(S(i, 0.5, 2.5), S(i, 3.0, 4.8), sim)
    cam_morado(push=0.8, lens=46)

@plano(5, 'Ya rojo, imita su forma de caminar: cojeando')
def _(i):
    enojo_mo(1, 1, 1)
    m = andar_cojo('morado', i, -0.6, 0.1, 5 * FPS, 40); abrir(OJOS_PR, 1 - 0.4 * m)
    m2 = andar_cojo('rojo', i + 5, 0.0, 0.0, 0, -20); abrir(OJOS_R, 1 - 0.45 * m2)
    cam_dos()

@plano(4, '¡Ay! Al apoyar el tentáculo le duele: lo levanta de golpe, aprieta los ojos, abre la boca')
def _(i):
    a = S(i, 0.8, 1.0)
    pose(MO, dz=0.12 * a, face=-15, tilt=(0, 14 * a), squash=1 + 0.07 * a)
    enojo_mo(1, 1, 1, ojo=mix(1.0, 0.12, S(i, 0.8, 1.2)) if T(i) < 3.0 else mix(0.12, 1.0, S(i, 3.0, 3.6)))
    mano('morado', 250, lift=mix(10, 85, a)); boca_mo('enojo', 'o', S(i, 0.8, 1.2))
    sc_ = pop_escala((T(i) - 0.9) / 0.4)
    if sc_ > 0: show(EXCL, MO.location + Vector((0.5, -0.4, 2.7)), 0.8 * sc_)
    cam_morado(push=0.6, lens=44)

@plano(4, 'Mira debajo de su tentáculo: ¡una piedrecita! Sorpresa: ojos redondos y grandes')
def _(i):
    pose(RO, dx=8); pose(MO, face=-30, tilt=(12 * S(i, 0, 1.0), 0)); enojo_mo(1, 1, 1); boca_mo('enojo', 'o', 1)
    cambia_ojos(OJOS_PR, OJOS_P, S(i, 1.2, 2.4), grande_a=1.2)
    k = mano('morado', 225, lift=70); p = piedra_bajo(PIEDRA2, 'morado', k); cam_bajo('morado', k, p)

@plano(4, 'Mira al rojo, que cojea del mismo tentáculo… ¡a él le pasa lo mismo!')
def _(i):
    pose(MO, dx=-0.3, face=mix(20, 50, S(i, 0.3, 1.0)), squash=1 + 0.05 * S(i, 1.8, 2.3)); enojo_mo(1, 1, 1)
    abrir(OJOS_PR, 0); abrir(OJOS_P, parp(i, [36]), 1.2); mirar(OJOS_P, S(i, 0.3, 1.0)); boca_mo('enojo', 'o', 1)
    sc_ = pop_escala((T(i) - 1.8) / 0.4)
    if sc_ > 0: show(EXCL, MO.location + Vector((-0.2, -0.4, 2.7)), 0.8 * sc_)
    PIEDRA2.hide_render = False; PIEDRA2.location = HOME['morado'][0] + Vector((-1.2, -0.6, 0.07))
    m = andar_cojo('rojo', i, 0.0, 0.0, 0, -20); abrir(OJOS_R, 1 - 0.5 * m)
    cam_dos()

@plano(5, 'Respira hondo (ojos cerrados, se hincha) y vuelve a ser morado')
def _(i):
    br = math.sin(math.pi * S(i, 0.4, 3.2))
    pose(MO, face=-10, squash=1 + 0.12 * br, tilt=(-6 * br, 0))
    enojo_mo(0, 1 - S(i, 1.5, 3.5), 1 - S(i, 0.4, 1.0)); abrir(OJOS_PR, 0)
    abrir(OJOS_P, mix(1.0, 0.08, S(i, 0.3, 0.8)) if T(i) < 3.4 else mix(0.08, 1.0, S(i, 3.4, 4.2)))
    boca_mo('enojo', 'seria', S(i, 0.5, 2.0))
    cam_morado(push=0.8, lens=46)

@plano(5, 'Se acerca despacio. El rojo se para, se sienta y levanta el tentáculo que le duele')
def _(i):
    andar('morado', i, -0.3, 0.2, 0, -1.0, int(3.5 * FPS), 50, per=7); boca_mo('seria', 'seria', 1)
    abrir(OJOS_P, parp(i, [20])); mirar(OJOS_P, 1, -0.5 * S(i, 2.5, 3.5))
    if T(i) < 1.5: m = andar_cojo('rojo', i, 0.0, 0.0, 0, -20); abrir(OJOS_R, 1 - 0.45 * m)
    else:
        pose(RO, face=-20, tilt=(8 * S(i, 1.5, 2.5), 0), squash=1 - 0.05 * S(i, 1.5, 2.5)); k = mano('rojo', 225, lift=mix(25, 60, S(i, 2.5, 3.5)))
        abrir(OJOS_R, 0.85 * parp(i, [50])); mirar(OJOS_R, -0.3, -S(i, 2.5, 3.5))
        if T(i) > 2.6: piedra_bajo(PIEDRA, 'rojo', k)
    cam_dos(push=2.0 * S(i, 0, 4.0))

@plano(6, 'Con cuidado, le quita la piedrecita. ¡Pop! Al rojo le salen OJOS NORMALES: ya no está tan enojado')
def _(i):
    pose(RO, face=-25); kr = mano('rojo', 180, lift=55)
    pose(MO, face=25); km = mano('morado', 0, lift=55); boca_mo('seria', 'seria', 1); mirar(OJOS_P, 1, -0.3)
    tr = punta('rojo', kr); tm = punta('morado', km)
    hueco = 2 * BOLA_R + mix(0.9, 0.1, S(i, 0.2, 1.2)) + mix(0, 0.6, S(i, 1.5, 2.2))   # se acerca, la coge y se aparta
    MO.location += Vector((tr.x - tm.x - hueco, tr.y - tm.y, 0)); tm = punta('morado', km)
    pegada = tr + Vector((0, 0, -BOLA_R - 0.02)); cogida = tm + Vector((BOLA_R * 0.7, -0.05, -0.1))
    PIEDRA.hide_render = False; PIEDRA.location = pegada if T(i) < 1.5 else cogida
    if 1.6 < T(i) < 2.8:
        for j, b in enumerate(POP): show(b, pegada + Vector((0.1 * (j - 1.5), -0.25, 0.2 + 0.13 * j + 0.3 * (T(i) - 1.6))), 1.4)
    cambia_ojos(OJOS_R, OJOS_RN, S(i, 2.8, 4.0))                 # el momento clave: ojos normales
    abrir(OJOS_P, parp(i, [60]))
    c = (MO.location + RO.location) / 2
    cam((c.x, c.y - 8.6, 1.8), (c.x, c.y, 1.1), 36)

@plano(5, 'El rojo, con ojos normales, le da un toquecito: su «gracias». El morado sonríe despacio')
def _(i):
    pose(MO, dx=-0.35, dy=-1.0, face=40); boca_mo('seria', 'sonrisa', S(i, 2.5, 3.6)); abrir(OJOS_P, parp(i, [18, 54]))
    PIEDRA.hide_render = False; PIEDRA.location = HOME['piedrecita'][0] + Vector((-0.75, -0.55, 0))
    abrir(OJOS_R, 0); abrir(OJOS_RN, parp(i, [8, 44])); mirar(OJOS_RN, -S(i, 0.3, 1.0))
    pose(RO, face=mix(-20, -45, S(i, 0.3, 1.0)), tilt=(0, -6 * S(i, 0.3, 1.0)))
    tap = math.sin(math.pi * S(i, 1.0, 2.4)); mano('rojo', 200, lift=10 + 45 * tap)
    cam_dos(push=2.0)

@plano(5, 'Se alejan juntos dejando huellas en la arena', 'Derrière la colère,\nil y a souvent une raison.')
def _(i):
    n = 5 * FPS
    andar('morado', i, -0.35, 0.2, -1.0, 4.5, n, 165, per=6); andar('rojo', i + 3, 0, 0.9, 0, 5.0, n, 195, per=6)
    boca_mo('sonrisa', 'sonrisa', 1); abrir(OJOS_R, 0); abrir(OJOS_RN, 1)
    for j, h in enumerate(HUELLAS):
        who, t0 = ('morado', 'rojo')[j % 2], (j // 2) * 7
        if i > t0 + 3:
            t = t0 / n; l = HOME[who][0]
            dx, dy = (mix(-0.35, 0.2, t), mix(-1.0, 4.5, t)) if who == 'morado' else (mix(0, 0.9, t), mix(0, 5.0, t))
            show(h, Vector((l.x + dx, l.y + dy - 0.6, 0.06)))
    cam((0, -9.5, 2.6), (0.2, 2.0, 1.0), 30)

# ---------------------------------------------------------------- render
TOTAL = sum(n for n, _, _ in PLANOS)
os.makedirs(OUTD, exist_ok=True)
indice, g = [], 0
for p, (n, nombre, fn) in enumerate(PLANOS, 1):
    indice.append(dict(plano=p, inicio=g, n=n, nombre=nombre))
    for i in range(n):
        out = os.path.join(OUTD, f'f_{g:04d}.png')
        if (ONLY is None or g in ONLY) and (PLANO is None or p == PLANO) and not os.path.exists(out):
            reset(); fn(i); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('LISTO', g, flush=True)
        g += 1
json.dump(dict(fps=FPS, total=TOTAL, planos=indice, textos=TEXTOS), open(os.path.join(OUTD, 'indice.json'), 'w'),
          ensure_ascii=False, indent=1)
print('TOTAL', TOTAL)

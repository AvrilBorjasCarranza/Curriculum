"""VERSIÓN 2 (tras la revisión de dirección, ver serie/revision-direccion-ep01.md). Vídeo FLUIDO del guion 3 «Le petit caillou», sin fondo y en calidad MUY BAJA (para revisar animación e historia).
Sigue el storyboard (storyboard_ep01.py). Novedad: LOS OJOS DICEN LO QUE SIENTEN, en los dos pulpos:
  redondos = tranquilo · rasgados = enojado · más grandes = sorpresa · apretados = dolor · cerrados = respira.
  Cambiar de ojos = «parpadear hacia la emoción» (cierra unos, abre otros). Momento clave: cuando el morado le quita
  la piedrecita, al rojo le salen OJOS NORMALES: ya no está tan enojado.
Serie para niños: las caras cambian DESPACIO (≈1 s) y se quedan quietas un rato para que se vean bien.
El rojo camina COJO (no a la pata coja).
Uso: blender -b -P anim_ep01_g3_v2.py -- <dir_frames> [--frames 0,50] [--plano 3]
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

# ---------------------------------------------------------------- v2: reglas de dirección (revisión 18-dic)
# · SIN NINGÚN TEXTO en pantalla (ni preguntas ni moraleja): todo se cuenta con caras, ojos, cuerpo y cámara.
# · Los planos de los dos se encuadran para que NINGUNO quede cortado por el borde (cam_par).
# · El morado SIEMPRE a la izquierda del cuadro y el rojo a la derecha (también cuando los dos son rojos).
# · Cada emoción: cambia en ≈1 s y se QUEDA quieta ≥1,5 s.
B['triste'] = ([(-W, -CC), (0, CC + SEP / 2), (W, -CC), (0, CC - SEP / 2)], T1)
MDX, RDX = 0.0, 0.0
def ojos_r(a, grande=1.0): abrir(OJOS_R, a, grande); abrir(OJOS_RN, 0)
def cam_par(xa=None, xb=None, lens=32, alto=0.85, lado=0.0, margen=1.45, zt=1.15, y=0.0):
    """Plano de los dos sin cortar a nadie: la distancia sale del ancho que ocupan (vídeo vertical 9:16)."""
    xa = MX + MDX if xa is None else xa; xb = RX + RDX if xb is None else xb
    w = (xb - xa) + 2 * margen; d = w * lens / 20.25; c = (xa + xb) / 2
    cam((c + lado, y - d, zt + alto), (c, y, zt), lens)
def cam_uno(name, dx=0.0, lens=40, d=6.2, alto=0.55, lado=0.35, zt=1.25):
    x = HOME[name][0].x + dx; cam((x + lado, -d, zt + alto), (x, 0, zt), lens)
def cam_mueve(a, b, t):
    """Movimiento de cámara suave entre dos posiciones (loc, target, lens)."""
    t = ease(t); cam(tuple(Vector(a[0]).lerp(Vector(b[0]), t)), tuple(Vector(a[1]).lerp(Vector(b[1]), t)), mix(a[2], b[2], t))
def ay(name, i, t0, face, dx=0.0, dur=1.6):
    """¡AY! muy claro: al apoyar, el cuerpo da un respingo, se inclina, aprieta los ojos y levanta y sacude el
    tentáculo que duele. Devuelve cuánto aprieta los ojos (0..1)."""
    t = T(i) - t0; ob = bpy.data.objects[name]
    a = ease(t / 0.25) * (1 - ease((t - dur) / 0.6)) if t > 0 else 0.0
    sac = math.sin(t * 22) * a if 0.3 < t < dur else 0.0
    pose(ob, dx=dx, dz=0.14 * a, face=face, tilt=(0, -16 * a), squash=1 + 0.08 * a)
    mano(name, 225 + face, lift=25 + 50 * a + 10 * sac)
    return a

PLANOS, TEXTOS = [], {}
def plano(seg_, nombre):
    def deco(fn): PLANOS.append((round(seg_ * FPS), nombre, fn)); return fn
    return deco
def T(i): return i / FPS
def S(i, a, b): return ease((T(i) - a) / (b - a))

@plano(7, '1 · El rojo entra cojeando, se para: ¡AY!, sacude el tentáculo y gruñe')
def _(i):
    pose(MO, dx=-8)
    if T(i) < 4.2: m = andar_cojo('rojo', i, 2.6, RDX, int(4.2 * FPS), -35, per=16); ojos_r(1 - 0.75 * m)
    else:
        a = ay('rojo', i, 4.4, -15, dx=RDX); ojos_r(mix(1, 0.1, a))
        if T(i) > 6.0: g = abs(math.sin((T(i) - 6.0) * 9)); pose(RO, dx=RDX, face=-15, squash=1 - 0.05 * g, tilt=(0, 3 * g)); mano('rojo', 210, lift=30)
    cam_uno('rojo', dx=RDX, lens=34, d=7.0, alto=0.2, lado=-0.3)

@plano(6, '2 · Llega el morado. Lo ve. Pausa… y se sorprende despacio (ojos grandes, boca en «o»)')
def _(i):
    if T(i) < 2.2: andar('morado', i, -2.4, MDX, 0, 0, int(2.2 * FPS), 50)
    else: pose(MO, dx=MDX, face=35, tilt=(-7 * S(i, 3.0, 4.0), 0), squash=1 + 0.06 * S(i, 3.0, 4.0))
    abrir(OJOS_P, parp(i, [14]), 1 + 0.28 * S(i, 3.0, 4.0)); mirar(OJOS_P, S(i, 2.2, 2.6))
    boca_mo('seria', 'o', S(i, 3.0, 4.0))
    if T(i) < 3: g = abs(math.sin(T(i) * 6)); pose(RO, dx=RDX, face=-20, squash=1 - 0.04 * g); mano('rojo', 205, lift=35)
    else: pose(RO, dx=RDX, face=mix(-20, -40, S(i, 3, 3.6))); mano('rojo', 205, lift=30)
    ojos_r(parp(i, [40])); mirar(OJOS_R, -S(i, 3, 3.6))
    cam_par()

@plano(7, '3 · Intenta animarlo: sonríe despacio, baila y hace burbujas. El rojo dice «no» con el cuerpo')
def _(i):
    t = max(0.0, T(i) - 1.5); sw = math.sin(t * 5.0) * S(i, 1.3, 1.8); b = abs(sw)
    pose(MO, dx=MDX + 0.3 * S(i, 0, 1), dz=0.15 * b, face=30, tilt=(0, 9 * sw), squash=1 + 0.05 * b)
    tentaculo('morado', COSTADOS[0], lift=(60 + 30 * sw) * S(i, 1.2, 1.8), tope=TOPE_SALUDO)
    tentaculo('morado', COSTADOS[1], lift=(60 - 30 * sw) * S(i, 1.2, 1.8), tope=TOPE_SALUDO)
    boca_mo('o', 'sonrisa', S(i, 0.2, 1.3)); abrir(OJOS_P, parp(i, [50])); mirar(OJOS_P, 0.6)
    if T(i) > 1.8:
        for j, bb in enumerate(ALEGRIA):
            tt = ((T(i) - 1.8 + j * 0.7) % 3.5) / 3.5; a = j * 1.05
            show(bb, MO.location + Vector((math.cos(a) * 1.2, -0.3, 1.6 + tt * 1.6)), 0.9 if tt < 0.85 else 0)
    no = math.sin((T(i) - 4.5) * 7) * S(i, 4.5, 4.8) * (1 - S(i, 6.0, 6.4))
    pose(RO, dx=RDX, face=-40 + 22 * no); mano('rojo', 205, lift=30); ojos_r(0.85 * parp(i, [30])); mirar(OJOS_R, -1)
    cam_par()

@plano(7, '4 · El rojo le da la espalda y se aleja cojeando. El morado se desinfla: sonrisa → triste, ojos abajo')
def _(i):
    sag = S(i, 2.6, 4.2)
    pose(MO, dx=MDX + 0.3, face=mix(30, 15, sag), squash=mix(1.0, 0.88, sag), tilt=(8 * sag, 0), dz=-0.05 * sag)
    boca_mo('sonrisa', 'triste', sag); abrir(OJOS_P, mix(1.0, 0.65, sag) * parp(i, [70]))
    mirar(OJOS_P, mix(0.8, 0.3, sag), -1.2 * sag)
    for k in range(8): tentaculo('morado', k, lift=-12 * sag)
    if T(i) < 1.8: pose(RO, dx=RDX, face=mix(-40, 175, S(i, 0.3, 1.8))); mano('rojo', 225 + FACE['rojo'], lift=25)
    else: andar_cojo('rojo', i - int(1.8 * FPS), RDX, RDX + 0.3, int(3.0 * FPS), 175, per=16, dy1=2.5)   # se aleja HACIA EL FONDO
    w = (RX + RDX - MX - MDX) + 2.9; d = w * 32 / 20.25; c = (MX + MDX + RX + RDX) / 2
    ini = ((c, -d, 2.0), (c, 0, 1.15), 32); fin = ((MX + MDX + 2.3, -6.3, 1.75), (MX + MDX + 0.45, 0, 1.2), 34)   # desde la derecha: el rojo queda fuera, no cortado
    cam_mueve(ini, fin, S(i, 2.4, 4.6))                     # se acerca despacio al morado triste

@plano(6, '5 · Mira al rojo (de espaldas), piensa (tentáculo a la «barbilla», ojos arriba)… ¡IDEA!')
def _(i):
    pose(MO, dx=MDX + 0.3, face=mix(25, 0, S(i, 1.5, 2.2)), tilt=(0, 8 * S(i, 1.8, 2.6)),
         squash=mix(0.9, 1.0, S(i, 1.4, 2.0)) + 0.07 * S(i, 4.0, 4.3), dz=0.12 * S(i, 4.0, 4.3))
    mano('morado', 285, lift=60 * S(i, 1.6, 2.4) * (1 - S(i, 4.0, 4.3)))
    abrir(OJOS_P, parp(i, [30]), 1 + 0.25 * S(i, 4.0, 4.6))
    mirar(OJOS_P, mix(1.0, 0.5, S(i, 1.5, 2.2)) * (1 - S(i, 4.0, 4.3)), mix(0, 1.2, S(i, 2.0, 2.8)) * (1 - S(i, 4.0, 4.3)))
    boca_mo('triste', 'seria', S(i, 1.4, 2.2)) if T(i) < 4 else boca_mo('seria', 'o', S(i, 4.0, 4.5))
    sc_ = pop_escala((T(i) - 4.0) / 0.5)
    if sc_ > 0: show(BULB, MO.location + Vector((0.0, 0, 2.7)), 0.8 * sc_); FIL.hide_render = False
    pose(RO, dx=0.3, dy=2.5, face=175)
    x = MX + MDX + 0.3; cam((x + 2.0, -6.9, 2.1), (x, 0, 1.55), 36)   # aire arriba para la bombilla

@plano(8, '6 · Decide (asiente) y se transforma: primero la cara, luego el color de todo el cuerpo, al final el 💢')
def _(i):
    pose(RO, dx=0.3, dy=2.5, face=175); mano('rojo', 225 + 175, lift=25)   # el rojo sigue al fondo, de espaldas
    n = math.sin(math.pi * S(i, 0.2, 0.9))
    pose(MO, dx=MDX + 0.3, face=0, tilt=(10 * n, 0), squash=1 - 0.05 * S(i, 1.2, 3.2))
    enojo_mo(S(i, 1.2, 3.5), S(i, 4.0, 6.0), pop_escala((T(i) - 6.4) / 0.4))
    x = MX + MDX + 0.3; cam((x + 2.0, -6.9 + 0.5 * S(i, 0, 8), 1.9), (x, 0, 1.35), 38)

@plano(6, '7 · Ya rojo (a la IZQUIERDA), imita al rojo: camina cojo detrás de él')
def _(i):
    enojo_mo(1, 1, 1)
    m = andar_cojo('morado', i, MDX + 0.3, MDX + 1.0, int(5.5 * FPS), 60, per=16); abrir(OJOS_PR, 1 - 0.5 * m)
    pose(RO, dx=0.3, dy=2.5, face=175); mano('rojo', 225 + 175, lift=25)
    cam_par(MX + MDX + 0.3, RX + 0.3, y=1.2)

@plano(5, '8 · ¡AY! Al apoyar le duele de verdad: respingo, ojos apretados, boca abierta, sacude el tentáculo')
def _(i):
    pose(RO, dx=0.3, dy=2.5, face=175); mano('rojo', 225 + 175, lift=25)   # el rojo sigue al fondo, de espaldas
    enojo_mo(1, 1, 1)
    if T(i) < 1.0: m = andar_cojo('morado', i + 66, MDX + 1.0, MDX + 1.0, 0, 30, per=16); abrir(OJOS_PR, 1 - 0.5 * m)
    else:
        a = ay('morado', i, 1.0, 0, dx=MDX + 1.0, dur=2.6); enojo_mo(1, 1, 1, ojo=mix(1, 0.1, a))
        boca_mo('enojo', 'o', a)
    x = MX + MDX + 1.0; cam((x + 3.2, -6.6, 1.7), (x - 0.2, 0, 1.2), 44)   # desde la derecha: el rojo queda fuera

@plano(7, '9 · Se inclina a mirar su tentáculo: ¡una piedrecita! Ojos REDONDOS y grandes. La sacude: cae. Alivio')
def _(i):
    pose(RO, dx=0.3, dy=2.5, face=175); mano('rojo', 225 + 175, lift=25)   # el rojo sigue al fondo, de espaldas
    x = MDX + 1.0; lean = S(i, 0.2, 1.2)
    pose(MO, dx=x, face=35, tilt=(14 * lean * (1 - S(i, 4.0, 4.6)), 0)); enojo_mo(1, 1, 1)
    sac = math.sin(T(i) * 24) * S(i, 3.4, 3.6) * (1 - S(i, 4.1, 4.3))
    k = mano('morado', 225 + 35, lift=mix(70, 20, S(i, 4.3, 5.0)) + 12 * sac)
    cambia_ojos(OJOS_PR, OJOS_P, S(i, 1.6, 2.8), grande_a=1.3); mirar(OJOS_P, 0.5, -1.0 * (1 - S(i, 4.6, 5.2)))
    boca_mo('enojo', 'o', S(i, 1.8, 2.6)) if T(i) < 5 else boca_mo('o', 'seria', S(i, 5.0, 5.8))
    tip = punta('morado', k); suelo = HOME['morado'][0] + Vector((x - 0.9, -0.9, 0.07))   # donde se queda (continuidad)
    PIEDRA2.hide_render = False
    if T(i) < 4.0: PIEDRA2.location = tip + Vector((0, 0, -BOLA_R - 0.02))
    else:
        f = min(1.0, (T(i) - 4.0) / 0.35); PIEDRA2.location = (tip + Vector((0, 0, -BOLA_R))).lerp(suelo, f * f)
        if 4.35 < T(i) < 5.3:
            for j, b in enumerate(POP): show(b, suelo + Vector((0.12 * (j - 1.5), -0.2, 0.15 + 0.12 * j + 0.4 * (T(i) - 4.35))), 1.5)
    if T(i) > 5.0: pose(MO, dx=x, face=35, squash=1 - 0.06 * math.sin(math.pi * S(i, 5.0, 6.5)))
    bpy.context.view_layer.update(); c = MO.location
    cam((c.x + 3.2, -6.0, 1.35), (c.x - 0.1, 0, 0.9), 42)       # plano medio bajo: se ven cara, tentáculo y piedra

@plano(7, '10 · Mira al rojo: él también levanta ESE tentáculo… ¡tiene una piedrecita! «¡Ahhh!» lo entiende')
def _(i):
    x = MDX + 1.0
    pose(MO, dx=x, face=mix(-10, 45, S(i, 0.3, 1.0)), squash=1 + 0.07 * S(i, 3.8, 4.2), dz=0.1 * S(i, 3.8, 4.2) * (1 - S(i, 4.4, 4.8)))
    MO_BODY.default_value = tuple(C_RO); MO_LIP.default_value = tuple(L_RO); SIM_P.scale = (1, 1, 1)
    abrir(OJOS_PR, 0); abrir(OJOS_P, parp(i, [24]), mix(1.0, 1.35, S(i, 3.8, 4.3))); mirar(OJOS_P, S(i, 0.3, 1.0))
    boca_mo('seria', 'o', S(i, 3.8, 4.3))
    PIEDRA2.hide_render = False; PIEDRA2.location = HOME['morado'][0] + Vector((x - 0.9, -0.9, 0.07))
    # el rojo se gira un poco, da un paso cojo y levanta el tentáculo: se ve SU piedrecita
    fr = mix(175, 200, S(i, 0.8, 1.6))
    if T(i) < 2.2: m = andar_cojo('rojo', i, 0.3, 0.3, 0, fr, per=16, dy0=2.5, dy1=2.5)
    else:
        a = S(i, 2.2, 2.8); pose(RO, dx=0.3, dy=2.5, face=200, tilt=(0, -10 * a)); k = mano('rojo', 225 + 200, lift=mix(25, 75, a))
        if a > 0.6: piedra_bajo(PIEDRA, 'rojo', k)
    if T(i) > 4.0:
        sc_ = pop_escala((T(i) - 4.0) / 0.4); show(EXCL, MO.location + Vector((-0.1, -0.4, 2.5)), 0.7 * sc_)
    cam_par(MX + x, RX + 0.3, y=1.2, lado=-1.2)

@plano(7, '11 · Respira hondo (ojos cerrados, se hincha) y vuelve a ser morado. Asiente: «te voy a ayudar»')
def _(i):
    pose(RO, dx=0.3, dy=2.5, face=175); mano('rojo', 225 + 175, lift=25)   # el rojo sigue al fondo, de espaldas
    x = MDX + 1.0; br = math.sin(math.pi * S(i, 0.4, 3.4)); nod = math.sin(math.pi * S(i, 5.0, 5.8))
    pose(MO, dx=x, face=mix(10, 40, S(i, 5.6, 6.4)), squash=1 + 0.12 * br, tilt=(-6 * br + 10 * nod, 0))
    enojo_mo(0, 1 - S(i, 1.6, 3.8), 1 - S(i, 0.4, 1.0)); abrir(OJOS_PR, 0)
    abrir(OJOS_P, mix(1.0, 0.08, S(i, 0.3, 0.8)) if T(i) < 3.8 else mix(0.08, 1.0, S(i, 3.8, 4.6)))
    mirar(OJOS_P, S(i, 5.6, 6.4)); boca_mo('o', 'seria', S(i, 0.5, 2.0))
    PIEDRA2.hide_render = False; PIEDRA2.location = HOME['morado'][0] + Vector((x - 0.9, -0.9, 0.07))
    xx = MX + x; cam((xx - 2.4, -6.8, 1.8), (xx + 0.3, 0, 1.25), 44)

PM = dict(dx=0.9, dy=1.7)                   # a dónde llega el morado (a la izquierda del rojo)
@plano(7, '12 · Se acerca despacio. El rojo se vuelve (desconfía), se sienta y le enseña el tentáculo que duele')
def _(i):
    andar('morado', i, 1.0, PM['dx'], 0, PM['dy'], int(3.5 * FPS), 50, per=8); boca_mo('seria', 'seria', 1)
    abrir(OJOS_P, parp(i, [20, 60])); mirar(OJOS_P, 1, -0.6 * S(i, 4.0, 5.0))
    PIEDRA2.hide_render = False; PIEDRA2.location = HOME['morado'][0] + Vector((0.1, -0.9, 0.07))
    sit = S(i, 3.0, 4.0)
    pose(RO, dx=0.3, dy=2.5, face=mix(200, 330, S(i, 0.8, 2.2)), tilt=(8 * sit, 0), squash=1 - 0.07 * sit, dz=-0.05 * sit)
    k = mano('rojo', 225 + FACE['rojo'], lift=mix(25, 65, S(i, 4.2, 5.2)))
    if T(i) > 4.6: piedra_bajo(PIEDRA, 'rojo', k)
    ojos_r(0.85 * parp(i, [36, 72])); mirar(OJOS_R, -S(i, 1.5, 2.2), -S(i, 4.5, 5.2))
    cam_par(MX + 0.2, RX + 0.3, y=1.4)

def pareja(hueco_extra, sentado=1.0):
    """El rojo sentado (cara un poco hacia el morado) y el morado delante de su tentáculo, alineados por las bolitas."""
    pose(RO, dx=0.3, dy=2.5, face=-30, tilt=(8 * sentado, 0), squash=1 - 0.07 * sentado); kr = mano('rojo', 180, lift=55 * sentado)
    pose(MO, face=25); km = mano('morado', 0, lift=55)
    tr = punta('rojo', kr); tm = punta('morado', km)
    MO.location += Vector((tr.x - tm.x - 2 * BOLA_R - hueco_extra, tr.y - tm.y, 0))
    return kr, km, tr

@plano(8, '13 · Con cuidado le quita la piedrecita (el rojo aprieta los ojos). ¡Pop! Ojos NORMALES y el 💢 se va')
def _(i):
    kr, km, tr = pareja(mix(1.2, 0.3, S(i, 0.3, 2.0)) + mix(0, 0.7, S(i, 2.6, 3.4)))
    boca_mo('seria', 'seria', 1); mirar(OJOS_P, 1, -0.3); tm = punta('morado', km)
    pegada = tr + Vector((0, 0, -BOLA_R - 0.02)); cogida = tm + Vector((BOLA_R * 0.7, -0.05, -0.1))
    PIEDRA.hide_render = False; PIEDRA.location = pegada if T(i) < 2.6 else cogida
    duele = math.sin(math.pi * S(i, 2.2, 3.0))
    if T(i) < 4.2: ojos_r(mix(0.85, 0.1, duele))
    else: cambia_ojos(OJOS_R, OJOS_RN, S(i, 4.2, 5.6))
    if 2.6 < T(i) < 3.8:
        for j, b in enumerate(POP): show(b, pegada + Vector((0.1 * (j - 1.5), -0.25, 0.2 + 0.13 * j + 0.3 * (T(i) - 2.6))), 1.4)
    s_out = S(i, 6.0, 6.5)                                    # el 💢 del rojo se va con burbujas
    for o in SIM_R: o.hide_render = s_out >= 0.99; o.scale = (1 - 0.6 * s_out,) * 3
    if 6.0 < T(i) < 7.2:
        for j, b in enumerate(ALEGRIA[:4]): show(b, RO.location + Vector((0.4 * (j - 1.5), -0.6, 2.2 + 0.5 * (T(i) - 6.0) + 0.1 * j)), 0.7)
    abrir(OJOS_P, parp(i, [84]))
    bpy.context.view_layer.update(); cam_par(MO.location.x, RO.location.x, y=RO.location.y - 0.1, margen=1.3)

@plano(6, '14 · El rojo apoya el tentáculo y prueba: ¡ya no cojea! Mira al morado y le da un toquecito. El morado sonríe')
def _(i):
    for o in SIM_R: o.hide_render = True
    pareja(1.0, sentado=1 - S(i, 0.2, 1.0)); lm, lr = MO.location.copy(), RO.location.copy()
    pose(MO, face=40); MO.location = lm; boca_mo('seria', 'sonrisa', S(i, 3.4, 4.6)); abrir(OJOS_P, parp(i, [18, 60]))
    PIEDRA.hide_render = False; PIEDRA.location = lm + Vector((0.9, -1.1, 0)); PIEDRA.location.z = 0.07
    abrir(OJOS_R, 0); abrir(OJOS_RN, parp(i, [10, 50]))
    b = abs(math.sin(math.pi * (T(i) - 1.0) / 0.5)) if 1.0 < T(i) < 2.0 else 0.0     # dos botecitos: «¡ya no duele!»
    pose(RO, face=mix(-30, -50, S(i, 2.0, 2.6)), tilt=(0, -6 * S(i, 2.0, 2.6)), dz=0.12 * b, squash=1 + 0.05 * b); RO.location += Vector((0, 0, 0)); RO.location.x, RO.location.y = lr.x, lr.y
    for k in range(8): tentaculo('rojo', k, lift=10 * b)
    tap = math.sin(math.pi * S(i, 2.6, 3.6)); mano('rojo', 200, lift=10 + 45 * tap); mirar(OJOS_RN, -S(i, 2.0, 2.6), -0.4 * (1 - S(i, 1.8, 2.2)))
    cam_par(lm.x, lr.x, y=lr.y - 0.1, margen=1.3)

@plano(7, '15 · Se van juntos caminando BIEN (sin cojear), dejando huellas; se paran y miran a cámara')
def _(i):
    pareja(1.0, sentado=0); lm, lr = MO.location.copy(), RO.location.copy()
    hm, hr = HOME['morado'][0], HOME['rojo'][0]; n = int(5 * FPS); fin = T(i) > 5.0
    fa = -60 if not fin else mix(-60, 0, S(i, 5.0, 5.6))
    DXm, DYm = lm.x - hm.x, lm.y - hm.y; DXr, DYr = lr.x - hr.x, lr.y - hr.y
    andar('morado', i, DXm, DXm - 2.2, DYm, DYm - 0.8, n, fa, per=6)
    andar('rojo', i + 3, DXr, DXr - 2.2, DYr, DYr - 0.8, n, fa, per=6)
    for o in SIM_R: o.hide_render = True
    boca_mo('sonrisa', 'sonrisa', 1); abrir(OJOS_P, parp(i, [70])); abrir(OJOS_R, 0); abrir(OJOS_RN, parp(i, [74]))
    PIEDRA.hide_render = False; PIEDRA.location = lm + Vector((0.9, -1.1, 0)); PIEDRA.location.z = 0.07
    for j, h in enumerate(HUELLAS):
        who, t0 = ('morado', 'rojo')[j % 2], (j // 2) * 7 + 3
        if i > t0 + 4 and t0 < n:
            t = t0 / n; l0 = lm if who == 'morado' else lr
            show(h, Vector((l0.x - 2.2 * t + 0.45, l0.y - 0.8 * t + 0.1, 0.06)))
    cam_par(lm.x - 2.2, lr.x - 2.2, y=lr.y - 0.9, margen=1.5)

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

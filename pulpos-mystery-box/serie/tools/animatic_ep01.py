"""Animatic del guion 3 «Le petit caillou» en BAJA CALIDAD (para ver problemas y qué falta practicar).
15 fps (cada fotograma se duplica a 30 fps al montar), resolución 25 %, 6 muestras.
Reglas aplicadas: sin cejas, boca de curva con dos labios, tentáculos sin estirar, cambio de emoción = primero la cara
y después el color de todo el cuerpo a la vez, parpadeos, el morado con boca neutra salvo cuando el guion pide otra cosa.
Uso: blender -b -P animatic_ep01.py -- <dir_frames> [--frames 0,50,100] [--plano 3]
Montaje: python3 montar_animatic.py <dir_frames> <salida.mp4>
"""
import bpy, json, math, os, sys
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; OUTD = ARGV[0]
ONLY = [int(x) for x in ARGV[ARGV.index('--frames') + 1].split(',')] if '--frames' in ARGV else None
PLANO = int(ARGV[ARGV.index('--plano') + 1]) if '--plano' in ARGV else None
SIN_FONDO = '--sin-fondo' in ARGV   # solo personajes, accesorios y el suelo (para revisar la animación más rápido)
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fondos_arrecife.py')
sys.argv = ['blender', '--', OUTD, '5', '--no-render']
exec(compile(open(__file__).read(), __file__, 'exec'))
sc.render.resolution_percentage = 18; sc.cycles.samples = 3; sc.cycles.max_bounces = 4; sc.render.use_persistent_data = True

FPS = 15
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

# ---------------------------------------------------------------- planos (duración en fotogramas a 15 fps)
PLANOS = []
def plano(seg_, nombre):
    def deco(fn): PLANOS.append((round(seg_ * FPS), nombre, fn)); return fn
    return deco

@plano(3, 'Gancho: el rojo salta a la pata coja, muy enojado. «!»')
def _(i):
    pose(MO, dx=-6); salto_cojo('rojo', i, face=-10, extra_tilt=8)
    ojos('rojo', parpadeo(i, [30]))
    s = 0 if i < 4 else min(1.15, (i - 4) / 3 * 1.15) if i < 7 else mix(1.15, 1.0, seg(i, 7, 10))
    if s > 0: show(EXCL, RO.location + Vector((-0.1, -0.4, 2.75)), s)
    cam_rojo(low=True)

@plano(3, 'El morado entra caminando, lo ve y lo saluda')
def _(i):
    if i < 30: andar('morado', i, -3.4, -0.9, 0, 0, 30, 60)
    else:
        pose(MO, dx=-0.9, face=mix(60, 30, seg(i, 30, 36)))
        w = math.sin((i - 30) / 15 * 3 * math.pi)                       # saluda: costado, de arriba abajo, suave
        tentaculo('morado', COSTADOS[1], lift=90 - 18 * (0.5 + 0.5 * w), tope=TOPE_SALUDO)
    abrir(OJOS_P, parpadeo(i, [33]))
    salto_cojo('rojo', i + 45, face=-10, extra_tilt=8); cam_dos()

@plano(4, 'Intenta animarlo: sonríe, baila y hace burbujas')
def _(i):
    sw = math.sin(i * 0.55)
    pose(MO, dz=0.12 * abs(math.sin(i * 0.55)), face=15, tilt=(0, 9 * sw), squash=1 + 0.04 * abs(sw))
    mano('morado', 175, lift=80 + 20 * sw, curl=40); mano('morado', 5, lift=80 - 20 * sw, curl=40)
    boca_mo('seria', 'sonrisa', seg(i, 0, 5)); abrir(OJOS_P, parpadeo(i, [40]))
    for j, b in enumerate(ALEGRIA):
        t = ((i + j * 9) % 45) / 45; a = j * 1.05
        show(b, MO.location + Vector((math.cos(a) * 1.3, -0.3, 1.6 + t * 2.0)), 1.0 if t < 0.85 else 0)
    cam_morado()

@plano(2, 'El rojo le da la espalda y salta más fuerte; el morado se queda quieto')
def _(i):
    pose(MO, dx=-0.9, face=30, squash=mix(1.0, 0.94, seg(i, 6, 14))); boca_mo('sonrisa', 'seria', seg(i, 4, 10))
    for k in range(8): tentaculo('morado', k, lift=-8 * seg(i, 6, 14))
    salto_cojo('rojo', i, face=mix(-10, 170, seg(i, 0, 6)), alto=0.6, extra_tilt=10); cam_dos()

@plano(3, 'Piensa (tentáculo en la «barbilla», mirada a cámara)… ¡idea! (bombilla de burbuja)')
def _(i):
    pose(MO, face=mix(25, 0, seg(i, 0, 8)), squash=1 + 0.03 * seg(i, 26, 30), tilt=(0, 6 * seg(i, 0, 8)))
    mano('morado', 285, lift=50 * seg(i, 2, 10), curl=40 * seg(i, 2, 10))
    abrir(OJOS_P, parpadeo(i, [16]))
    s = 0 if i < 26 else (min(1.15, (i - 26) / 3 * 1.15) if i < 29 else mix(1.15, 1.0, seg(i, 29, 32)))
    if s > 0: show(BULB, MO.location + Vector((0.0, 0, 3.15)), s)
    cam_morado(push=0.8 * i / 45, lens=46)

@plano(3, 'Se vuelve como él: primero la cara, después el color, y el 💢')
def _(i):
    a = seg(i, 2, 8)
    pose(MO, face=0, squash=1 + 0.045 * a * (1 - seg(i, 20, 32)) - 0.04 * math.sin(math.pi * seg(i, 32, 42)))
    for k in range(8): tentaculo('morado', k, lift=10 * a)
    P0 = 32; sim = 0 if i < P0 else (1.15 * ease((i - P0) / 3) if i < P0 + 3 else mix(1.15, 1.0, seg(i, P0 + 3, P0 + 6)))
    enojo_mo(seg(i, 8, 18), seg(i, 20, 34), sim)
    cam_morado(push=0.8, lens=46)

@plano(4, 'Ya rojo, imita los saltos. ¡Ay! Pisar duele')
def _(i):
    enojo_mo(1, 1, 1)
    if i < 40: salto_cojo('morado', i, face=15, extra_tilt=8)
    else:
        pose(MO, face=mix(15, -20, seg(i, 40, 46)), tilt=(-6, 12), squash=0.97)
        mano('morado', 250, lift=80 * seg(i, 40, 46), curl=-15)     # levanta el tentáculo que duele
        boca_mo('enojo', 'o', seg(i, 40, 43))
    salto_cojo('rojo', i + 3, face=-15, extra_tilt=8); cam_dos()

@plano(2, 'Detalle: el rojo tiene una piedrecita pegada bajo un tentáculo')
def _(i):
    pose(MO, dx=-6); pose(RO, face=-10, squash=1 + 0.03 * math.sin(i * 0.8))
    k = mano('rojo', 225, lift=60 + 6 * math.sin(i * 0.8))
    tip = punta('rojo', k); PIEDRA.location = tip + Vector((0, 0, -BOLA_R - 0.06)); PIEDRA.hide_render = False
    cam_detalle(tuple(PIEDRA.location), tuple(PIEDRA.location + Vector((-1.7, -1.7, 0.3))), lens=60)

@plano(3, 'Lo entiende. Respira hondo y vuelve a ser morado')
def _(i):
    br = math.sin(math.pi * seg(i, 2, 22))
    pose(MO, face=-10, squash=1 + 0.06 * br)
    t = 1 - seg(i, 22, 40)
    enojo_mo(t if t > 0 else 0, 1 - seg(i, 12, 28), 1 - seg(i, 4, 10))
    cam_morado(push=0.8, lens=46)

@plano(3, 'Se acerca despacio al rojo, que mira hacia abajo')
def _(i):
    andar('morado', i, -0.9, -0.35, 0, -1.0, 40, 50, per=7)
    pose(RO, face=-20, tilt=(8, 0)); mano('rojo', 225, lift=60); ojos('rojo', parpadeo(i, [20]))
    cam_dos(push=2.0 * i / 45)

@plano(3, 'Detalle: solo entra el tentáculo del morado y saca la piedrecita. Pop')
def _(i):
    pose(RO, face=-10); kr = mano('rojo', 225, lift=60)
    stuck = punta('rojo', kr) + Vector((0, 0, -BOLA_R - 0.06)); PIEDRA.hide_render = False
    # el morado se coloca para que la punta de un tentáculo llegue a la piedra SIN estirarlo
    d = Vector((math.cos(math.radians(225)), math.sin(math.radians(225)), 0))
    lejos = mix(0.45, 0.0, seg(i, 0, 14)) + mix(0, 0.35, seg(i, 22, 32))
    pose(MO, dx=0, face=40)
    k = mano('morado', 45, lift=20 + 15 * seg(i, 14, 22))          # la bolita se acerca entera, sin estirarse
    tip = punta('morado', k); target = stuck + d * (BOLA_R + 0.1 + lejos)
    MO.location += Vector((target.x - tip.x, target.y - tip.y, 0))
    if i < 22: PIEDRA.location = stuck
    else:
        tip = punta('morado', k); fall = seg(i, 30, 38)
        held = tip - d * (BOLA_R + 0.08)                                 # la piedra va pegada a la bolita
        PIEDRA.location = Vector((held.x - 0.1 * fall, held.y - 0.25 * fall, mix(held.z, 0.07, fall)))
        if 30 <= i < 42:
            for j, b in enumerate(POP): show(b, PIEDRA.location + Vector((0.05 * j, -0.05, 0.12 + 0.09 * j + 0.02 * (i - 30))))
    # cámara perpendicular a la línea morado-piedra (el cuerpo del morado queda fuera; solo entra su tentáculo)
    d315 = Vector((math.cos(math.radians(315)), math.sin(math.radians(315)), 0))
    cam_detalle(tuple(stuck + d * -0.12), tuple(stuck + d315 * 3.0 + Vector((0, 0, 0.4))), lens=55)

@plano(4, 'El rojo sigue enojado pero deja de saltar; le da un toquecito: su «gracias». El morado sonríe')
def _(i):
    pose(MO, dx=-0.35, dy=-1.0, face=40); abrir(OJOS_P, parpadeo(i, [12, 44]))
    PIEDRA.hide_render = False; PIEDRA.location = HOME['piedrecita'][0] + Vector((-0.75, -0.55, 0))   # la que sacó, en la arena
    boca_mo('seria', 'sonrisa', seg(i, 34, 40))
    pose(RO, face=mix(-10, -45, seg(i, 6, 14))); ojos('rojo', parpadeo(i, [4]))
    tap = math.sin(math.pi * seg(i, 18, 30))
    mano('rojo', 200, lift=10 + 45 * tap, curl=20 * tap)
    cam_dos(push=2.0)

@plano(5, 'Se alejan juntos dejando huellas en la arena')
def _(i):
    n = 75
    andar('morado', i, -0.35, 0.2, -1.0, 4.5, n, 165, per=6); andar('rojo', i + 3, 0, 0.9, 0, 5.0, n, 195, per=6)
    enojo_mo(0, 0); boca_mo('sonrisa', 'sonrisa', 1)
    for j, h in enumerate(HUELLAS):
        who, t0 = ('morado', 'rojo')[j % 2], (j // 2) * 9
        if i > t0 + 4:
            t = t0 / n; l = HOME[who][0]
            dx, dy = (mix(-0.35, 0.2, t), mix(-1.0, 4.5, t)) if who == 'morado' else (mix(0, 0.9, t), mix(0, 5.0, t))
            show(HUELLAS[j], Vector((l.x + dx, l.y + dy - 0.6, 0.06)))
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
json.dump(dict(fps=FPS, total=TOTAL, planos=indice), open(os.path.join(OUTD, 'indice.json'), 'w'), ensure_ascii=False, indent=1)
print('TOTAL', TOTAL)

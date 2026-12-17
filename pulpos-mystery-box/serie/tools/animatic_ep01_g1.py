"""Animatic del guion 1 «La tour de coquillages» en BAJA CALIDAD, largo y con pausas para que se entienda sin guion.
12 fps (se duplica a 30 fps al montar), resolución 18 %, 3 muestras. Mismas reglas que el resto de la serie:
metaballs (los tentáculos solo se mueven), manos hasta la boca (saludar algo más), costados para gestos laterales,
delanteros para cruzar los brazos, sin cejas, cambio de emoción = primero la cara y luego el color de todo el cuerpo.
Uso: blender -b -P animatic_ep01_g1.py -- <dir_frames> [--sin-fondo] [--frames 0,50] [--plano 3]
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


# ---------------------------------------------------------------- accesorios del guion 1
TX, TY = 0.35, -0.5                                   # la torre de conchas, entre los dos
CONCHA_R = [0.21, 0.18, 0.16, 0.14, 0.12]
CONCHA_C = ['#F7C6C7', '#FFE3A3', '#BDE7F0', '#F9D7B0', '#E8D4F7']   # tonos suaves (sin negro)
CAIDA = [(0.55, -0.35, 40), (-0.45, -0.55, -60), (0.15, -0.95, 80), (-0.2, 0.3, -30), (0.85, 0.05, 50)]
CONCHAS, APILADA = [], []
z = 0.0
for j, (r, col) in enumerate(zip(CONCHA_R, CONCHA_C)):
    h = r * 0.55; z += h
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(0, 0, 0))
    o = bpy.context.object; o.name = f'concha{j}'; o.scale = (r, r, h); smooth(o)
    o.data.materials.append(mat(f'concha{j}', col, 0.6)); CONCHAS.append(o)
    APILADA.append(Vector((TX, TY, z))); z += h * 0.85
INTERROG = texto3d('interrogacion', '?', 0.9, '#FFF4C2')
POLVO = [ball('polvo', (0, 0, 0), r, mat('polvo_m', '#E9D7A8', 0.95), 12) for r in (0.14, 0.1, 0.12, 0.09, 0.13, 0.08)]
EXTRA = CONCHAS + [INTERROG] + POLVO

def torre(estado):
    """estado[j]: 0 = apilada, 1 = caída en la arena. Entre medias flota despacio (bajo el agua) dando vueltas."""
    for j, o in enumerate(CONCHAS):
        s = estado[j]; dx, dy, rot = CAIDA[j]
        a = APILADA[j]; b = Vector((TX + dx, TY + dy, CONCHA_R[j] * 0.55))
        o.location = a.lerp(b, s) + Vector((0, 0, math.sin(math.pi * s) * 0.35))
        o.rotation_euler = (math.radians(rot * 0.6 * s), math.radians(rot * s), 0); o.hide_render = False

def cruzar(name, t):
    """Cruza los brazos con los dos tentáculos DELANTEROS (cada bolita pasa al lado contrario, por debajo de la boca)."""
    o = bpy.data.objects[name + '_mb']; cz = MB_CUERPO['z']
    for k, az_t, el_t, extra in ((DELANTEROS[0], 102, -25, 0.07), (DELANTEROS[1], 78, -32, 0.0)):
        base = Vector(o['base'][k + 1]); h0 = math.hypot(base.x, base.y)
        el0 = math.atan2(base.z - cz, h0); d0 = math.hypot(h0, base.z - cz)
        az = math.radians(mix(TENT_ANG[k], az_t, t)); el = mix(el0, math.radians(el_t), t); d = d0 + extra * t
        o.data.elements[k + 1].co = Vector((d * math.cos(el) * math.cos(az), d * math.cos(el) * math.sin(az), cz + d * math.sin(el)))

_reset0 = reset
def reset():
    _reset0()
    for p in EXTRA: p.hide_render = True
    torre([0] * 5)
    RO.location.x += 30                                  # el rojo no está en escena hasta el plano 6 (cada plano con él lo coloca)

def hops(i, per=10, alto=0.4):
    ph = (i % per) / per; s = math.sin(math.pi * ph); return alto * s, 1 + 0.08 * s - 0.1 * (1 - s) ** 8

def burbujas_suben(centro, i, rapidas=False):
    for j, b in enumerate(POP + ALEGRIA[:3]):
        per = 8 if rapidas else 20; t = ((i + j * 3) % per) / per
        show(b, centro + Vector((math.cos(j * 1.9) * 0.5, -0.2, 2.3 + t * (1.4 if rapidas else 1.0))), 0.7 if t < 0.9 else 0)

def cam_torre(push=0.0): cam((TX - 0.1, -4.2 + push, 0.85), (TX, TY, 0.45), 40, 3.0)
RX2 = 0.25                                            # el rojo se queda un poco más a la derecha de su sitio

# ---------------------------------------------------------------- planos (segundos; los tiempos internos van en fracción p)
PLANOS = []
TEXTOS = {}
def plano(seg_, nombre, texto=None):
    def deco(fn):
        PLANOS.append((round(seg_ * FPS), nombre, fn))
        if texto: TEXTOS[len(PLANOS)] = texto
        return fn
    return deco

@plano(4, 'El morado juega a saltar y hace burbujas', 'OctoMood · Épisode 1')
def _(i):
    n = 4 * FPS; z_, sq = hops(i, per=12, alto=0.35)
    pose(MO, dz=z_, face=10, squash=sq)   # cara seria: aún no ha descubierto la alegría
    for k in COSTADOS: tentaculo('morado', k, lift=40 * math.sin(math.pi * ((i % 12) / 12)))
    abrir(OJOS_P, parpadeo(i, [30]))
    burbujas_suben(MO.location, i); cam_morado()

@plano(6, 'Ve una torre de conchas y se acerca, curioso')
def _(i):
    n = 6 * FPS; p = i / n
    if p < 0.15: pose(MO, dx=-1.4, face=mix(10, 55, p / 0.15)); abrir(OJOS_P, 1, mix(1, 1.1, p / 0.15))
    else:
        andar('morado', i - int(0.15 * n), -1.4, 0.4 - 0.75, 0, 0, int(0.6 * n), 55, per=7)
        abrir(OJOS_P, parpadeo(i, [int(0.8 * n)]), 1.1)
        if p > 0.78: pose(MO, dx=-0.35, face=55, tilt=(mix(0, 10, (p - 0.78) / 0.22), 0))   # se inclina a mirar
    torre([0] * 5); cam_dos()

@plano(3, 'La torre, de cerca: perfecta')
def _(i):
    torre([0] * 5); pose(MO, dx=-0.35, face=55, tilt=(10, 0)); abrir(OJOS_P, 1, 1.1)
    show(POP[0], Vector((TX + 0.25, TY - 0.1, 1.2 + i / 36 * 0.8)), 0.8); cam_torre(push=0.4 * i / 36)

@plano(5, 'Salta de alegría… y le da a la torre con un tentáculo. Las conchas caen despacio')
def _(i):
    n = 5 * FPS; p = i / n
    if p < 0.4:
        z_, sq = hops(i, per=12, alto=0.4); pose(MO, dx=-0.35, dz=z_, face=40, squash=sq)
        mano('morado', 0, lift=50 * math.sin(math.pi * ((i % 12) / 12)))
    else:
        pose(MO, dx=-0.35, face=40, squash=0.97)
        mano('morado', 0, lift=mix(55, 0, (p - 0.4) / 0.2), side=mix(25, 0, (p - 0.4) / 0.2))   # el golpe
        boca_mo('seria', 'o', min(1, (p - 0.45) / 0.1)); abrir(OJOS_P, 1, 1.12)
    caida = [max(0.0, min(1.0, (p - 0.42 - j * 0.03) / 0.4)) for j in range(5)]
    torre([ease(c) for c in caida])
    if p > 0.85: show(POP[1], Vector((TX, TY - 0.2, 1.0 + (p - 0.85) * 3)), 0.9 if p < 0.97 else 0)   # una burbuja: pop
    cam_dos()

@plano(3, 'Silencio. El morado mira las conchas en el suelo')
def _(i):
    n = 3 * FPS
    torre([1] * 5); pose(MO, dx=-0.35, face=mix(40, 20, i / n), squash=mix(1, 0.94, i / n), tilt=(8, 0))
    boca_mo('o', 'seria', min(1, i / n * 2)); abrir(OJOS_P, parpadeo(i, [n // 2]), 1.05)
    for k in range(8): tentaculo('morado', k, lift=-6 * i / n)
    cam_morado(push=0.6)

@plano(6, 'Llega el rojo: enojado, cruza los brazos')
def _(i):
    n = 6 * FPS; p = i / n
    torre([1] * 5); pose(MO, dx=-0.35, face=35, squash=0.95)
    if p < 0.6: andar('rojo', i, 2.6, RX2, 0, 0, int(0.6 * n), -60, per=6)
    else:
        pose(RO, dx=RX2, face=mix(-60, -35, (p - 0.6) / 0.15)); cruzar('rojo', ease((p - 0.68) / 0.2))
    ojos('rojo', parpadeo(i, [int(0.9 * n)])); cam_dos()

@plano(4, 'Pisa fuerte: ¡plof! Nube de arena')
def _(i):
    n = 4 * FPS; p = i / n
    up = math.sin(math.pi * min(1, p / 0.3)) if p < 0.3 else 0
    slam = math.sin(math.pi * min(1, (p - 0.3) / 0.15)) if 0.3 <= p < 0.45 else 0
    pose(RO, dx=RX2, dz=0.35 * up, face=-35, squash=1 + 0.06 * up - 0.14 * slam); cruzar('rojo', 1)
    if p >= 0.3:
        t = min(1, (p - 0.3) / 0.5)
        for j, b in enumerate(POLVO):
            a = j * 1.05; show(b, RO.location + Vector((math.cos(a) * (0.9 + t), math.sin(a) * 0.4 - 0.6, 0.1 + 0.35 * t)), 1.3 * (1 - t) + 0.01)
    torre([1] * 5); cam_rojo(low=True)

@plano(4, 'El morado no entiende: ladea el cuerpo y sale un «?»')
def _(i):
    n = 4 * FPS; p = i / n
    pose(MO, dx=-0.35, face=25, tilt=(0, 12 * math.sin(math.pi * min(1, p / 0.5)) * (1 if p < 0.5 else 1)))
    abrir(OJOS_P, parpadeo(i, [int(0.75 * n)]))
    s = 0 if p < 0.2 else (min(1.15, (p - 0.2) / 0.08 * 1.15) if p < 0.28 else mix(1.15, 1.0, min(1, (p - 0.28) / 0.08)))
    if s > 0: show(INTERROG, MO.location + Vector((0.0, -0.4, 2.75)), s)
    torre([1] * 5); cam_morado()

@plano(7, 'Lo imita: cruza los brazos, pisa… y se vuelve rojo (primero la cara, después el color)')
def _(i):
    n = 7 * FPS; p = i / n
    up = math.sin(math.pi * min(1, (p - 0.2) / 0.12)) if 0.2 <= p < 0.32 else 0
    pose(MO, dx=-0.35, dz=0.2 * up, face=20, squash=1 + 0.04 * up); cruzar('morado', ease(p / 0.15))
    sim = 0 if p < 0.82 else (min(1.15, (p - 0.82) / 0.05 * 1.15) if p < 0.87 else mix(1.15, 1.0, min(1, (p - 0.87) / 0.06)))
    enojo_mo(ease((p - 0.38) / 0.17), ease((p - 0.6) / 0.22), sim)
    torre([1] * 5); cam_morado(push=0.5 * p)

@plano(5, 'Ya rojo, siente el enojo: tiembla, le salen burbujitas rápidas… se mira, sorprendido')
def _(i):
    n = 5 * FPS; p = i / n
    j = 0.03 * math.sin(i * 2.7) if p < 0.55 else 0
    pose(MO, dx=-0.35 + j, face=20, tilt=(mix(0, 14, max(0, (p - 0.6) / 0.15)), 0))
    enojo_mo(1, 1, 1)
    if p < 0.55: cruzar('morado', 1); burbujas_suben(MO.location, i, rapidas=True)
    else:
        cruzar('morado', 1 - ease((p - 0.55) / 0.12)); tentaculo('morado', COSTADOS[1], lift=70 * ease((p - 0.6) / 0.12))
        boca_mo('enojo', 'o', ease((p - 0.62) / 0.08))
    torre([1] * 5); cam_morado(push=0.5)

@plano(5, 'Respira hondo y vuelve a ser morado')
def _(i):
    n = 5 * FPS; p = i / n
    br = math.sin(math.pi * min(1, p / 0.6))
    pose(MO, dx=-0.35, face=20, squash=1 + 0.08 * br)
    enojo_mo(1 - ease((p - 0.5) / 0.3), 1 - ease((p - 0.3) / 0.35), 1 - ease(p / 0.12))
    torre([1] * 5); cam_morado(push=0.5)

@plano(8, 'Vuelve a levantar la torre, concha a concha. El rojo mira y descruza los brazos')
def _(i):
    n = 8 * FPS; p = i / n
    pose(MO, dx=-0.35, face=40); boca_mo('seria', 'seria', 1)
    est = [1.0] * 5
    for j in range(4):                                   # el morado sube las 4 primeras
        a = 0.06 + j * 0.2; t = ease((p - a) / 0.16); est[j] = 1 - t
        if a <= p < a + 0.16: mano('morado', 0, lift=60 * math.sin(math.pi * (p - a) / 0.16))
    torre(est)
    pose(RO, dx=RX2, face=-35); cruzar('rojo', 1 - ease((p - 0.75) / 0.15)); ojos('rojo', parpadeo(i, [int(0.5 * n)]))
    abrir(OJOS_P, parpadeo(i, [int(0.9 * n)])); cam_dos()

@plano(6, 'El rojo pone él mismo la última concha. Se queda mirándola, serio. El morado sonríe')
def _(i):
    n = 6 * FPS; p = i / n
    pose(MO, dx=-0.35, face=40); pose(RO, dx=RX2, face=-45)
    t = ease((p - 0.1) / 0.35); est = [0, 0, 0, 0, 1 - t]; torre(est)
    if 0.1 <= p < 0.45: mano('rojo', 180, lift=60 * math.sin(math.pi * (p - 0.1) / 0.35))
    ojos('rojo', parpadeo(i, [int(0.7 * n)]))
    boca_mo('seria', 'sonrisa', ease((p - 0.7) / 0.1)); abrir(OJOS_P, parpadeo(i, [int(0.55 * n)]))
    if 0.5 < p < 0.85: show(POP[2], Vector((RX + RX2 - 0.6, -0.6, 1.6 + (p - 0.5) * 2.5)), 0.9 if p < 0.82 else 0)
    cam_dos(push=1.5 * min(1, p / 0.5))

@plano(4, 'Plano que se abre: los dos junto a la torre', 'OctoMood')
def _(i):
    n = 4 * FPS; p = i / n
    pose(MO, dx=-0.35, face=30); boca_mo('sonrisa', 'sonrisa', 1); pose(RO, dx=RX2, face=-30)
    torre([0] * 5); abrir(OJOS_P, parpadeo(i, [n // 3])); ojos('rojo', parpadeo(i, [2 * n // 3]))
    cam((0, mix(-8.8, -11.5, ease(p)), mix(2.0, 2.8, ease(p))), (0, 0, 1.0), 34)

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

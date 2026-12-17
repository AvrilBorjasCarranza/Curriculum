"""Cabecera de la serie OctoMood (≈8,5 s), un solo plano frontal tipo Pocoyo. BAJA CALIDAD para revisar la animación.
Objetivo: pulpos EXPRESIVOS. Principios usados en cada acción: anticipación (se encoge antes de saltar), estirar y
aplastar (squash & stretch), rebote amortiguado al caer (muelle), los OJOS MIRAN (se desplazan hacia donde mira),
inclinación de la cabeza, acción secundaria (tentáculos que siguen al cuerpo con retraso) y pausas para leer cada gesto.
Historia: el morado sale de la arena con un pop, mira alrededor, nos ve y saluda. ¡Pum! cae el rojo, el morado se
asusta; el rojo cruza los brazos (💢). Las burbujas de los dos suben y forman «OctoMood»; los dos lo miran.
Uso: blender -b -P intro_cabecera.py -- <dir_frames> [--sin-fondo] [--frames 0,50]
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

FPS = 24
MO, RO = bpy.data.objects['morado'], bpy.data.objects['rojo']
PIEDRA = bpy.data.objects['piedrecita']
HOME = {o.name: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in (MO, RO, PIEDRA)}
FACE = {'morado': 0.0, 'rojo': 0.0}
HOME['morado'][0].x += 0.3; HOME['rojo'][0].x -= 0.3      # más juntos: los dos caben enteros en el cuadro vertical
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

def cruzar(name, t):
    """Cruza los brazos con los dos tentáculos DELANTEROS (cada bolita pasa al lado contrario, por debajo de la boca)."""
    o = bpy.data.objects[name + '_mb']; cz = MB_CUERPO['z']
    for k, az_t, el_t, extra in ((DELANTEROS[0], 102, -25, 0.07), (DELANTEROS[1], 78, -32, 0.0)):
        base = Vector(o['base'][k + 1]); h0 = math.hypot(base.x, base.y)
        el0 = math.atan2(base.z - cz, h0); d0 = math.hypot(h0, base.z - cz)
        az = math.radians(mix(TENT_ANG[k], az_t, t)); el = mix(el0, math.radians(el_t), t); d = d0 + extra * t
        o.data.elements[k + 1].co = Vector((d * math.cos(el) * math.cos(az), d * math.cos(el) * math.sin(az), cz + d * math.sin(el)))


# símbolo 💢 del rojo: copia centrada bajo un vacío para que «salte» desde su centro (los originales se esconden)
SIM_R = link(bpy.data.objects.new('rojo_simbolo', None)); SIM_R.parent = RO; SIM_R.location = cen
for o in SRC:
    p = o.copy(); p.data = o.data.copy(); link(p)
    for v in p.data.vertices: v.co -= cen
    p.parent = SIM_R; p.location = (0, 0, 0); o.hide_render = True; o['oculto'] = 1

# ---------------------------------------------------------------- herramientas de expresividad
def muelle(t, amp=1.0, k=7.0, w=16.0):
    """Rebote amortiguado: vale amp en t=0 y se apaga oscilando (para aplastar/estirar tras un golpe)."""
    return 0.0 if t < 0 else amp * math.exp(-k * t) * math.cos(w * t)
def pop_escala(t, over=1.2):
    """0 -> over -> 1 (aparece con exceso y se asienta)."""
    if t <= 0: return 0.0
    if t < 0.5: return over * ease(t / 0.5)
    return mix(over, 1.0, ease((t - 0.5) / 0.5))
for o in OJOS_P + OJOS_PR + OJOS_R: o['x0'] = o.location.x
def mirar(objs, dx=0.0, dz=0.0):
    """Los ojos se desplazan hacia donde mira (dx>0 = derecha del cuadro, dz>0 = arriba). El modelo está girado 180°."""
    for o in objs: o.location.x = o['x0'] - dx * 0.07; o.location.z += dz * 0.05
BL = [0.6, 0.25, 0.08, 0.08, 0.08, 0.35, 0.65, 0.9]         # parpadeo a 24 fps: cierra 3, cerrado 2, abre 3
def parp(i, starts):
    for s in starts:
        if s <= i < s + len(BL): return BL[i - s]
    return 1.0

ARENA_M = mat('polvo_m', '#E9D7A8', 0.95)
MONTICULO = ball('monticulo', (0, 0, 0), 1.0, huella_m, 24)   # un poco más oscuro que la arena para que se vea
POLVO = [ball('polvo', (0, 0, 0), r, ARENA_M, 12) for r in (0.14, 0.1, 0.12, 0.09, 0.13, 0.08, 0.11, 0.1)]
TITULO = texto3d('titulo', 'OctoMood', 0.62, '#FFF4C2')
SUBEN = [ball('sube', (0, 0, 0), r, bub, 16) for r in (0.14, 0.1, 0.12, 0.08, 0.11, 0.09, 0.13, 0.07)]
EXTRA = [MONTICULO, TITULO] + POLVO + SUBEN
if SIN_FONDO:
    for o in EXTRA: o.hide_render = False   # se controlan abajo

def nube(centro, t, n=8, ancho=0.9):
    """Nube de arena que se abre hacia los lados y se apaga (t 0..1)."""
    for j, b in enumerate(POLVO[:n]):
        a = j * (2 * math.pi / n) + 0.3
        show(b, centro + Vector((math.cos(a) * (ancho * 0.6 + 1.1 * t), math.sin(a) * 0.35 - 0.5, 0.08 + 0.45 * t * (1 - 0.5 * t))),
             max(0.01, 1.3 * (1 - t)))

N = round(8.5 * FPS)
def f(seg_): return round(seg_ * FPS)                    # segundos -> fotogramas

def escena(i):
    s = i / FPS
    for o in EXTRA: o.hide_render = True
    # ------------------------------------------------ MORADO
    # 0.0-0.9 la arena se abomba (anticipación), 0.9 sale disparado (estirado), cae 1.5, rebota y se asienta
    if s < 0.9:
        h = ease(s / 0.9) * 0.4 + 0.03 * math.sin(s * 40) * (s > 0.5)
        show(MONTICULO, Vector((MX, 0, -0.05)), 1); MONTICULO.scale = (0.75 + h, 0.6 + h, max(0.01, h))
        pose(MO, dz=-3.0)
    elif s < 1.5:
        t = (s - 0.9) / 0.6; z = 1.9 * math.sin(math.pi * t) - 1.2 * (1 - t) ** 3   # sube desde dentro y cae
        st = 1.25 if t < 0.35 else mix(1.25, 0.95, (t - 0.35) / 0.4) if t < 0.75 else mix(0.95, 1.12, (t - 0.75) / 0.25)
        pose(MO, dz=z, squash=st, tilt=(0, 6 * math.sin(t * 6)))
        for k in range(8): tentaculo('morado', k, lift=-30 * math.sin(math.pi * t))   # cuelgan al ir por el aire
        if t < 0.5: nube(Vector((MX, 0, 0)), t / 0.5)
    else:
        t = s - 1.5; sq = 1 - muelle(t, 0.15)       # aterriza: aplasta y rebota
        # mira a la izquierda, a la derecha, a cámara; se inclina hacia nosotros; saluda
        look = 0.0
        if 1.9 < s < 2.6: look = -ease((s - 1.9) / 0.25)
        elif 2.6 <= s < 3.3: look = mix(-1, 1, ease((s - 2.6) / 0.3))
        elif 3.3 <= s < 3.7: look = 1 - ease((s - 3.3) / 0.25)
        face = -22 * look * (s < 3.7)
        lean = ease((s - 3.7) / 0.3) * 8 if s < 5.0 else 0
        dx = 0.0; dz = 0.0; flinch = 0.0
        if s >= 5.0:                                   # ¡pum! se asusta: pequeño salto hacia atrás y se queda tieso
            ft = s - 5.0; flinch = math.sin(math.pi * min(1, ft / 0.35)) if ft < 0.35 else 0
            dx = -0.35 * ease(ft / 0.3); dz = 0.45 * flinch
            sq = 1 + 0.15 * flinch - muelle(ft - 0.35, 0.18)
            face = mix(0, 30, ease((ft - 0.8) / 0.4))      # se gira hacia el rojo
        if s >= 6.6: face = mix(30, 5, ease((s - 6.6) / 0.4))
        up = ease((s - 6.9) / 0.4)                      # mira el título
        pose(MO, dx=dx, dz=dz, face=face, tilt=(lean - 10 * up, 4 * math.sin(math.pi * ease((s - 5.9) / 0.8)) * (s < 6.7)), squash=sq)
        # tentáculos: acción secundaria (siguen al cuerpo con retraso al aterrizar)
        for k in range(8): tentaculo('morado', k, lift=-12 * muelle(t - 0.05, 1.0, 6, 14) + (-20 * flinch))
        if 3.9 <= s < 5.0:                              # saludo con el tentáculo del costado (arriba y abajo, suave)
            w = (s - 3.9) / 1.1; up_w = math.sin(math.pi * min(1, w * 1.6)) if w < 0.62 else ease((1 - w) / 0.38)
            wave = 0.5 + 0.5 * math.sin(w * 4 * 2 * math.pi)
            tentaculo('morado', COSTADOS[1], lift=max(1, ease(min(1, w * 4)) * (90 - 18 * wave)) * (1 if w < 0.85 else ease((1 - w) / 0.15)), tope=TOPE_SALUDO)
        # cara: ojos cerrados dentro de la arena, se abren al aterrizar; muy abiertos al asustarse
        a = 0.08 if t < 0.12 else parp(i, [f(2.75), f(4.55), f(7.6)])
        big = 1.0 + 0.12 * ease((s - 3.7) / 0.3) * (s < 5.0) + (0.18 * (1 - ease((s - 5.4) / 0.6)) if s >= 5.0 else 0)
        abrir(OJOS_P, a, big); mirar(OJOS_P, look + (0.8 * ease((s - 5.8) / 0.3) * (1 - ease((s - 6.6) / 0.3)) if s > 5.8 else 0), up * 1.0)
        if s >= 5.0: boca_mo('seria', 'o', ease((s - 5.0) / 0.12) * (1 - ease((s - 6.0) / 0.3)))
    # ------------------------------------------------ ROJO: cae desde arriba en 4.6-5.0
    if s < 4.6: pose(RO, dz=30)
    else:
        if s < 5.0:
            t = (s - 4.6) / 0.4; pose(RO, dz=7 * (1 - t * t), squash=mix(1.1, 1.3, t), face=-20)
            for k in range(8): tentaculo('rojo', k, lift=-30)
        else:
            t = s - 5.0; sq = 1 - muelle(t, 0.2, 6, 14)
            turn = mix(-20, 25, ease((s - 6.0) / 0.35)) if s < 6.9 else mix(25, -5, ease((s - 6.9) / 0.4))   # «¡hmpf!» gira la cara
            up = ease((s - 7.0) / 0.4)
            pose(RO, face=turn, squash=sq, tilt=(-8 * up, 0))
            for k in range(8): tentaculo('rojo', k, lift=-14 * muelle(t - 0.05, 1.0, 6, 14))
            cruzar('rojo', ease((s - 5.45) / 0.4))
            nube(Vector((RX, 0, 0)), min(1, t / 0.7), ancho=1.1)
            ojos('rojo', 1.0 if s < 6.0 else (0.35 if s < 6.9 else parp(i, [f(7.9)])))   # cierra los ojos al girar la cara: «¡hmpf!»
            sim = pop_escala((s - 5.75) / 0.3, 1.3)
            SIM_R.scale = (max(0.001, sim),) * 3
    # ------------------------------------------------ burbujas que suben y forman el título
    if s >= 6.2:
        t = (s - 6.2) / 0.9
        for j, b in enumerate(SUBEN):
            src = (MO.location if j % 2 == 0 else RO.location) + Vector(((j - 3.5) * 0.12, -0.3, 2.2))
            dst = Vector(((j - 3.5) * 0.45, -0.3, 4.25))
            tj = min(1, max(0, (t - j * 0.04)))
            if tj < 1: show(b, src.lerp(dst, ease(tj)) + Vector((0.12 * math.sin(tj * 9 + j), 0, 0)), 1.0)
    if s >= 7.1:
        sc_ = pop_escala((s - 7.1) / 0.35, 1.25); show(TITULO, Vector((0, -0.3, 4.25 + 0.04 * math.sin((s - 7.1) * 5))), sc_)
        TITULO.rotation_euler = (math.radians(90), 0, 0)
    # ------------------------------------------------ cámara: frontal, empuje muy suave
    cam((0, -9.4 + 0.5 * ease(s / 8.5), 2.15), (0, 0, 1.75), 34)

def reset2():
    reset()
    SIM_R.scale = (0.001,) * 3
    for o in SRC: o.hide_render = True
    for o in OJOS_P: o.location.x = o['x0']

os.makedirs(OUTD, exist_ok=True)
for i in range(N):
    out = os.path.join(OUTD, f'f_{i:04d}.png')
    if (ONLY is None or i in ONLY) and not os.path.exists(out):
        reset2(); escena(i); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('LISTO', i, flush=True)
json.dump(dict(fps=FPS, total=N, planos=[dict(plano=1, inicio=0, n=N, nombre='Cabecera')], textos={}),
          open(os.path.join(OUTD, 'indice.json'), 'w'), ensure_ascii=False, indent=1)
print('TOTAL', N)

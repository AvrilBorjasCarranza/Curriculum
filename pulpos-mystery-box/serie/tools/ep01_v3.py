"""EPISODIO 1 · v3 · ETAPA 3: pruebas de animación (ver serie/direccion-artistica-ep01.md).

Reglas de esta versión (aprobadas por Avril):
  · LOS MODELOS NO SE DEFORMAN: el cuerpo nunca cambia de escala (ni estirar, ni aplastar, ni hinchar);
    solo se desplaza, se gira y se inclina (≤ 8°). Los ojos no cambian de tamaño, forma ni altura: solo se
    DESLIZAN enteros para mirar y PARPADEAN (cierre rápido de ~0,2 s, nunca se quedan a medio cerrar).
    Los tentáculos (metaballs) solo se mueven de sitio.
  · Animación por POSES CLAVE con curvas (anticipación, aceleración/frenada, asentamiento), escalonada:
    la mirada primero, luego el cuerpo, los tentáculos unos fotogramas después. Pausas reales: sin
    balanceos ni respiraciones permanentes.
  · La piedrecita es un objeto físico: pegada bajo la bolita (tocándola), cae con gravedad, bota, rueda y se queda.
  · 24 fps. Pruebas: 50 % (540×960). Profundidad de campo casi nula (todos los personajes nítidos).

Uso: blender -b -P ep01_v3.py -- <dir_frames> --prueba N [--frames a,b,c] [--final]
"""
import bpy, colorsys, math, os, sys
from mathutils import Vector, Matrix
ARGV = sys.argv[sys.argv.index('--') + 1:]; OUTD = ARGV[0]
PRUEBA = int(ARGV[ARGV.index('--prueba') + 1])
ONLY = [int(x) for x in ARGV[ARGV.index('--frames') + 1].split(',')] if '--frames' in ARGV else None
FINAL = '--final' in ARGV
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fondos_arrecife.py')
sys.argv = ['blender', '--', OUTD, '5', '--no-render']
exec(compile(open(__file__).read(), __file__, 'exec'))

FPS = 24
sc.render.fps = FPS
sc.render.resolution_percentage = 100 if FINAL else 50
sc.cycles.samples = 128 if FINAL else 40; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8 if FINAL else 6; sc.render.use_persistent_data = True

MO, RO = bpy.data.objects['morado'], bpy.data.objects['rojo']
PIEDRA_R = bpy.data.objects['piedrecita']                              # la del rojo (tamaño ORIGINAL)
PIEDRA_M = PIEDRA_R.copy(); PIEDRA_M.data = PIEDRA_R.data.copy(); link(PIEDRA_M); PIEDRA_M.name = 'piedrecita_morado'
PIEDRA_H = 0.08                                                        # semialtura de la piedrecita
HOME = {o.name: o.location.copy() for o in (MO, RO)}
HOME_S = {o.name: o.scale.copy() for o in (MO, RO)}   # la escala NUNCA cambia
FACE = {'morado': 0.0, 'rojo': 0.0}

# ---------------------------------------------------------------- curvas
def cl(t): return max(0.0, min(1.0, t))
def e_io(t): t = cl(t); return t * t * t * (t * (6 * t - 15) + 10)           # aceleración y frenada suaves
def e_o(t): t = cl(t); return 1 - (1 - t) ** 3                               # sale rápido, frena
def e_i(t): t = cl(t); return t ** 3
def e_back(t, s=1.1): t = cl(t) - 1; return 1 + t * t * ((s + 1) * t + s)    # pequeño sobrepaso al llegar
EASE = dict(io=e_io, o=e_o, i=e_i, back=e_back, lin=cl)
def K(t, *keys):
    """Valor en el tiempo t a partir de poses clave: K(t, (t0, v0), (t1, v1, 'io'), ...). Mantiene antes/después."""
    if t <= keys[0][0]: return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = EASE[b[2] if len(b) > 2 else 'io']((t - a[0]) / (b[0] - a[0]))
            return a[1] + (b[1] - a[1]) * u
    return keys[-1][1]
def mix(a, b, t): return a + (b - a) * t

# ---------------------------------------------------------------- personajes
def es_ojo(o): return o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'ojo'
OJOS = {'morado': [o for o in MO.children if es_ojo(o)], 'rojo': [o for o in RO.children if es_ojo(o)]}
for os_ in OJOS.values():
    for o in os_:
        o['x0'], o['z0'] = o.location.x, o.location.z
        o['h'] = max(v.co.z for v in o.data.vertices) - min(v.co.z for v in o.data.vertices)

def ojos(name, gx=0.0, gz=0.0, a=1.0):
    """Mirada: los ojos se DESLIZAN enteros sobre la cara (gx > 0: hacia la izquierda del personaje = derecha
    del cuadro si mira a cámara; gz > 0 arriba). a < 1 solo durante un parpadeo."""
    for o in OJOS[name]:
        o.scale = (1, 1, max(0.08, a))
        o.location.x = o['x0'] - gx * 0.07
        o.location.z = o['z0'] + gz * 0.05 - o['h'] * 0.5 * (1 - max(0.08, a)) * 0.55
def parpadeo(t, tiempos, lento=()):
    """Parpadeos completos: cierra en ~0,07 s y abre en ~0,13 s (los «lentos» duran el doble)."""
    for t0 in list(tiempos) + list(lento):
        f = 2.0 if t0 in lento else 1.0; u = (t - t0) / f
        if 0 <= u < 0.07: return mix(1, 0.08, e_i(u / 0.07))
        if 0.07 <= u < 0.10: return 0.08
        if 0.10 <= u < 0.23: return mix(0.08, 1, e_o((u - 0.10) / 0.13))
    return 1.0

def bsdf(m): return bpy.data.materials[m].node_tree.nodes['Principled BSDF'].inputs['Base Color']
MO_BODY, MO_LIP, RO_BODY, RO_LIP = bsdf('moradocuerpo'), bsdf('moradolabio'), bsdf('rojocuerpo'), bsdf('rojolabio')
C_MO, C_RO = tuple(MO_BODY.default_value), tuple(RO_BODY.default_value)
L_MO, L_RO = tuple(MO_LIP.default_value), tuple(RO_LIP.default_value)
def color_hsv(a, b, t):
    """Cambio de color de TODO el cuerpo a la vez, por el camino del tono (sin pasar por un rosa apagado)."""
    ha, sa, va = colorsys.rgb_to_hsv(*a[:3]); hb, sb, vb = colorsys.rgb_to_hsv(*b[:3])
    if hb - ha > 0.5: ha += 1
    if ha - hb > 0.5: hb += 1
    r, g, b_ = colorsys.hsv_to_rgb(mix(ha, hb, t) % 1, mix(sa, sb, t), mix(va, vb, t)); return (r, g, b_, 1)
def rapido_en_medio(t, k=9.0):
    """Curva en S muy marcada: los tonos intermedios (rosados, entre morado y rojo) duran muy poco."""
    t = cl(t); f = lambda x: 1 / (1 + math.exp(-k * (x - 0.5)))
    return (f(t) - f(0)) / (f(1) - f(0))
def color_morado(t):
    """Todo el cuerpo a la vez. Mezcla directa de color (más apagada que por el tono) y rápida en la mitad."""
    u = rapido_en_medio(t)
    MO_BODY.default_value = tuple(mix(a, b, u) for a, b in zip(C_MO, C_RO))
    MO_LIP.default_value = tuple(mix(a, b, u) for a, b in zip(L_MO, L_RO))

# 💢 del rojo copiado al morado (símbolo de emoción: aparece/desaparece; no es parte del modelo del morado)
SRC = [o for o in RO.children if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'rojosimbolo']
cen = sum((sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices) for o in SRC), Vector()) / len(SRC)
SIM_P = link(bpy.data.objects.new('morado_simbolo', None)); SIM_P.parent = MO; SIM_P.location = cen
for o in SRC:
    p = o.copy(); p.data = o.data.copy(); link(p)
    for v in p.data.vertices: v.co -= cen
    p.parent = SIM_P; p.location = (0, 0, 0)

BOCA = bpy.data.objects['morado_boca']; rx, rz, th = BOCA['rx'], BOCA['rz'], BOCA['th']
T1 = th * 1.25; SEP = 2 * T1 + 0.016; W = rx * 1.08; CC = 0.035
B = {'seria': ([(-W, 0), (0, SEP / 2), (W, 0), (0, -SEP / 2)], T1),
     'sonrisa': ([(-W, CC), (0, -CC + SEP / 2), (W, CC), (0, -CC - SEP / 2)], T1),
     'triste': ([(-W, -CC * 0.7), (0, CC * 0.7 + SEP / 2), (W, -CC * 0.7), (0, CC * 0.7 - SEP / 2)], T1),
     'o': ([(-rx * 0.6, 0), (0, rz * 0.62), (rx * 0.6, 0), (0, -rz * 0.62)], th),       # «o» PEQUEÑA
     'enojo': ([(-0.135, 0), (0, 0.075), (0.135, 0), (0, -0.075)], 0.06)}
def boca_mo(a, b='seria', t=1.0):
    (PA, ta), (PB, tb) = B[a], B[b]; t = cl(t)
    for bp, p, q in zip(BOCA.data.splines[0].bezier_points, PA, PB):
        bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.co = Vector((mix(p[0], q[0], t), mix(p[1], q[1], t), 0))
    BOCA.data.bevel_depth = mix(ta, tb, t)

def cuerpo(name, x, y, face, incl=0.0, lado=0.0, dz=0.0):
    """Coloca el cuerpo SIN ESCALAR: posición, orientación (face: 0 = a cámara, + = hacia la derecha del cuadro),
    inclinación hacia delante (incl > 0, grados, desde la base) y de lado (lado > 0 hacia su derecha)."""
    ob = bpy.data.objects[name]; FACE[name] = face
    ob.location = Vector((x, y, HOME[name].z + dz))
    m = Matrix.Rotation(math.pi + math.radians(face), 4, 'Z') @ Matrix.Rotation(math.radians(-incl), 4, 'X') @ Matrix.Rotation(math.radians(lado), 4, 'Y')
    ob.rotation_euler = m.to_euler(); ob.scale = HOME_S[name]
def dir_face(face): f = math.radians(face); return Vector((math.sin(f), -math.cos(f), 0))
def bola(name, k):
    bpy.context.view_layer.update(); o = bpy.data.objects[name + '_mb']
    return o.matrix_world @ Vector(o.data.elements[k + 1].co)
def k_hacia(name, world_deg):
    return min(range(8), key=lambda k: abs((TENT_ANG[k] + 180 + FACE[name] - world_deg + 180) % 360 - 180))
def hacia_delante(k):
    """Signo del desplazamiento 'side' que lleva la bolita k hacia delante (hacia la cara, 90° en el modelo)."""
    return 1 if (90 - TENT_ANG[k]) % 360 < 180 else -1

MALO = 1                              # tentáculo que duele (delante, a la derecha del personaje): el mismo en los dos
LADO_MALO = 1 if math.cos(math.radians(TENT_ANG[MALO])) > 0 else -1   # +1: el malo está a su derecha
LEV_PISA = 50                         # levantado lo justo para que la piedrecita pegada toque la arena

def andar(t, t0, pasos, malo=None):
    """Pasos con peso. Cada paso: (duración, distancia, pareja_que_avanza, es_paso_malo).
    El cuerpo acelera y frena en cada paso; las bolitas que avanzan se levantan un poco y se adelantan, las
    otras se quedan apoyadas. En el paso malo (cojera): apoyo corto, el cuerpo cae un poco hacia el lado sano.
    Devuelve (distancia recorrida, dz, lado, incl_extra, {k: (lift, side)}, terminado)."""
    d = 0.0; ts = t0; dz = lado = incl = 0.0; tent = {}
    for i, (dur, dist, pareja, es_malo) in enumerate(pasos):
        if t < ts: break
        u = (t - ts) / dur
        if u >= 1: d += dist; ts += dur; continue
        d += dist * e_io(u)
        for k in pareja:
            if k == malo: continue
            tent[k] = (12 * math.sin(math.pi * u), hacia_delante(k) * 14 * math.sin(math.pi * u))
        if es_malo:                                  # COJEA DEL LADO DE LA PIEDRA: al apoyar ese tentáculo el cuerpo
            c = math.sin(math.pi * cl((u - 0.45) / 0.55))   # cae corto y seco hacia ese lado
            dz = -0.05 * c; lado = LADO_MALO * 6.0 * c; incl = 2.5 * c
        else: dz = 0.025 * math.sin(math.pi * u)
        break
    total = sum(p[0] for p in pasos)
    return d, dz, lado, incl, tent, t >= t0 + total

def tentaculos(name, tent):
    tentaculos_reset(name)
    for k, (lift, side) in tent.items(): tentaculo(name, k, lift=lift, side=side)

def piedra_pegada(p, name, k):
    """La piedrecita justo debajo de la bolita k, tocándola."""
    c = bola(name, k); p.hide_render = False
    p.location = c + Vector((0, 0, -BOLA_R - PIEDRA_H + 0.03)); p.rotation_euler = (0, 0, 0)

def caida(p, t, t0, desde, hasta, giro0=0.0):
    """Cae con gravedad desde 'desde' hasta la arena, bota una vez (bajito), rueda hasta 'hasta' y se para."""
    g = 9.0; suelo = HOME_Z_PIEDRA; h = max(0.001, desde.z - suelo)
    tc = math.sqrt(2 * h / g); hb = h * 0.12; tb = 2 * math.sqrt(2 * hb / g)
    u = t - t0; p.hide_render = False
    if u < tc: z = desde.z - 0.5 * g * u * u
    elif u < tc + tb: v = u - tc; z = suelo + math.sqrt(2 * g * hb) * v - 0.5 * g * v * v
    else: z = suelo
    T = tc + tb + 0.55; f = e_o(u / T)
    xy = Vector((desde.x, desde.y, 0)).lerp(Vector((hasta.x, hasta.y, 0)), f)
    p.location = Vector((xy.x, xy.y, max(suelo, z)))
    dist = (Vector((hasta.x, hasta.y, 0)) - Vector((desde.x, desde.y, 0))).length * f
    p.rotation_euler = (dist / 0.09, giro0, 0)
    return u >= T
HOME_Z_PIEDRA = 0.07

# ---------------------------------------------------------------- burbujas (nacen de algo, suben y estallan)
POP = [ball(f'pop{i}', (0, 0, 0), r, bub, 16) for i, r in enumerate((0.05, 0.035, 0.03, 0.025))]
def burbujas(t, t0, origen, dur=1.2):
    for j, b in enumerate(POP):
        u = (t - t0 - 0.08 * j) / dur
        if 0 <= u < 1:
            b.hide_render = False; s = e_o(u / 0.15) * (1 if u < 0.92 else 0)
            b.location = origen + Vector((0.06 * (j - 1.5) + 0.04 * math.sin(6 * u + j), -0.05, 0.05 + 0.7 * u))
            b.scale = (s, s, s)
        else: b.hide_render = True

PROPS = POP + [PIEDRA_R, PIEDRA_M]
keep = {o.name for o in [MO, RO] + PROPS} | {o.name for x in (MO, RO) for o in x.children_recursive}
for o in bpy.data.objects:
    if o.type in ('MESH', 'CURVE', 'META', 'FONT') and o.name not in keep and o.name != 'arena': o.hide_render = True

def cam(loc, target, lens, fstop=11.0):
    """Cámara física; f/11 = profundidad de campo casi nula (todos los personajes nítidos)."""
    c = bpy.data.objects.get('cam_v3') or link(bpy.data.objects.new('cam_v3', bpy.data.cameras.new('cam_v3')))
    d = c.data; d.lens = lens; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36
    d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    c.location = Vector(loc); c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    d.dof.focus_distance = (Vector(target) - Vector(loc)).length; sc.camera = c

def cam_mueve(a, b, u):
    cam(tuple(Vector(a[0]).lerp(Vector(b[0]), u)), tuple(Vector(a[1]).lerp(Vector(b[1]), u)), mix(a[2], b[2], u))

def reset():
    for n in ('morado', 'rojo'): tentaculos_reset(n); ojos(n)
    for p in PROPS: p.hide_render = True
    color_morado(0); SIM_P.scale = (0, 0, 0); boca_mo('seria')
    cuerpo('morado', -30, 0, 0); cuerpo('rojo', 30, 0, 0)          # fuera de cuadro salvo que la prueba los use

# ---------------------------------------------------------------- calibración de la prueba 4 (una vez)
def _calibra4():
    global CARA_ROJO_4, MX_CERCA, MX_LEJOS, DY_MORADO
    mejor = None
    for f in range(-180, 180, 4):
        cuerpo('rojo', 1.2, 0.2, f, incl=2, dz=-0.02); tentaculos('rojo', {MALO: (74, 0)})
        v = bola('rojo', MALO) - RO.location; ang = math.degrees(math.atan2(v.y, v.x))
        err = abs((ang - 180 + 180) % 360 - 180)
        if dir_face(f).y < -0.3 and (mejor is None or err < mejor[0]): mejor = (err, f)
    CARA_ROJO_4 = mejor[1]; cuerpo('rojo', 1.2, 0.2, CARA_ROJO_4, incl=2, dz=-0.02); tentaculos('rojo', {MALO: (74, 0)})
    p = bola('rojo', MALO) + Vector((0, 0, -BOLA_R - PIEDRA_H + 0.03))
    cuerpo('morado', 0, 0, 55, incl=3); km = k_hacia('morado', 0); tentaculos('morado', {km: (12, 0)})
    b = bola('morado', km) - MO.location
    MX_CERCA = p.x - BOLA_R - 0.13 - b.x; DY_MORADO = -b.y + 0.0; MX_LEJOS = MX_CERCA - 0.45
    print('CALIBRA4', CARA_ROJO_4, round(mejor[0], 1), round(MX_CERCA, 2), round(DY_MORADO, 2))
    tentaculos_reset('rojo'); tentaculos_reset('morado')
_calibra4()

# ================================================================ PRUEBAS
PRUEBAS = {}
def prueba(n, seg, nombre):
    def deco(fn): PRUEBAS[n] = (seg, nombre, fn); return fn
    return deco

# ---- 1 · El rojo camina con dolor -------------------------------------------------------------
@prueba(1, 7.0, 'rojo_camina_con_dolor')
def _(t):
    face = -42; fin = Vector((1.45, 0.0)); dirv = dir_face(face)
    A, Bp = (2, 6), (MALO, 5)
    pasos = [(0.55, 0.42, A, False), (0.32, 0.22, Bp, True), (0.6, 0.45, A, False), (0.3, 0.2, Bp, True),
             (0.75, 0.38, A, False), (0.34, 0.16, Bp, True), (0.7, 0.3, A, False)]       # cada paso distinto
    total = sum(p[1] for p in pasos); ini = fin - dirv.to_2d() * total
    d, dz, lado, inc, tent, parado = andar(t, 0.2, pasos, malo=MALO)
    pos = ini + dirv.to_2d() * d
    T_ALTO = 0.2 + sum(p[0] for p in pasos)                                # ≈ 3.8 s: se para
    # el dolor: se frena en seco, encoge el tentáculo y lo mira; luego aparta la mirada, enfadado
    lev = K(t, (T_ALTO, LEV_PISA), (T_ALTO + 0.25, 74, 'o'), (T_ALTO + 1.5, 74), (T_ALTO + 2.1, 60, 'io'))
    mira_abajo = K(t, (T_ALTO - 0.05, 0), (T_ALTO + 0.2, 1, 'o'), (T_ALTO + 1.25, 1), (T_ALTO + 1.45, 0, 'o'))
    aparta = K(t, (T_ALTO + 1.3, 0), (T_ALTO + 1.5, 1, 'o'))
    giro = K(t, (T_ALTO + 1.4, 0), (T_ALTO + 1.9, 1, 'back'))             # el cuerpo sigue a la mirada (tarde)
    sacudida = K(t, (T_ALTO - 0.02, 0), (T_ALTO + 0.1, 1, 'o'), (T_ALTO + 0.45, 0, 'io'))
    cuerpo('rojo', pos.x, pos.y, face + 28 * giro, incl=4 + inc + 5 * mira_abajo - 3 * giro, lado=lado + LADO_MALO * 4 * sacudida,
           dz=dz - 0.03 * sacudida)
    tent[MALO] = (lev, 0)
    tentaculos('rojo', tent); piedra_pegada(PIEDRA_R, 'rojo', MALO)
    a = parpadeo(t, [1.6, T_ALTO + 1.32])
    ojos('rojo', gx=0.35 * mira_abajo - 0.9 * aparta, gz=-1.1 * mira_abajo + 0.1 * aparta, a=a)
    # cámara: general, 3/4 baja; paneo lento que acompaña (con retraso) y se asienta cuando él se para
    medio = ini.lerp(fin, 0.45)                                           # la cámara acompaña solo la mitad del camino:
    sig = Vector((K(t, (0, medio.x), (0.6, medio.x), (T_ALTO + 0.4, fin.x - 0.15)), K(t, (0, medio.y), (T_ALTO + 0.4, fin.y))))   # así se ve que avanza
    cam((0.1, -8.4, 1.35), (sig.x - 0.2, sig.y + 0.2, 0.95), 38)

# ---- 2 · El morado se sorprende -------------------------------------------------------------
@prueba(2, 4.5, 'morado_sorpresa')
def _(t):
    cuerpo('rojo', 2.05, 2.5, -38, incl=4); tentaculos('rojo', {MALO: (LEV_PISA, 0)}); piedra_pegada(PIEDRA_R, 'rojo', MALO)
    ojos('rojo', gx=-0.5, gz=-0.3, a=parpadeo(t, [3.3]))
    face = 58; dirv = dir_face(face).to_2d(); fin = Vector((-0.92, -0.9))
    A, Bp = (1, 5), (2, 6)
    pasos = [(0.5, 0.42, A, False), (0.5, 0.42, Bp, False), (0.5, 0.40, A, False)]
    STOP = 0.1 + 1.5 + 0.2            # se para A MITAD del cuarto paso
    ini = fin - dirv * (sum(p[1] for p in pasos) + 0.4 * e_io(0.4))
    d, dz, lado, inc, tent, _x = andar(t, 0.1, pasos)
    if t > 1.6:                       # cuarto paso: arranca… y se queda congelado con las bolitas en el aire
        uu = min(cl((t - 1.6) / 0.5), 0.4)
        d = sum(p[1] for p in pasos) + 0.4 * e_io(uu)
        bajada = K(t, (STOP + 1.2, 1), (STOP + 1.9, 0, 'io'))      # al final la bolita baja despacio a la arena
        tent = {k: (12 * math.sin(math.pi * uu) * bajada, hacia_delante(k) * 14 * math.sin(math.pi * uu) * bajada) for k in Bp}
        dz = 0
    pos = ini + dirv * d
    atras = K(t, (STOP - 0.05, 0), (STOP + 0.12, 1.15, 'o'), (STOP + 0.45, 1.0, 'io'))   # se echa atrás (con peso)
    giro = K(t, (STOP + 0.25, 0), (STOP + 0.8, 1, 'io'))            # el cuerpo se vuelve un poco hacia el rojo
    cuerpo('morado', pos.x, pos.y, face + 14 * giro, incl=inc - 5 * atras, lado=lado, dz=dz)
    tentaculos('morado', tent)
    mira = K(t, (STOP - 0.15, 0), (STOP + 0.05, 1, 'o'))           # LA MIRADA PRIMERO
    boca_mo('seria', 'o', K(t, (STOP + 0.1, 0), (STOP + 0.55, 1, 'io')))
    ojos('morado', gx=-0.55 * mira, gz=0.55 * mira, a=parpadeo(t, [0.7, STOP + 0.75]))
    cam((0.3, -8.8, 1.45), (0.45, 0.3, 1.0), 28)

# ---- 3 · Transformación -----------------------------------------------------------------------
@prueba(3, 4.5, 'morado_transformacion')
def _(t):
    cuerpo('rojo', 0.9, 3.0, 172, incl=4); tentaculos('rojo', {MALO: (LEV_PISA, 0)})
    x, y, face = -0.9, -0.2, 32
    # decide: pequeña anticipación (se echa atrás) y se inclina hacia delante, como el rojo; baja un poquito
    inc = K(t, (0.3, 0), (0.55, -2.0, 'io'), (1.1, 6.0, 'io'), (1.35, 5.0, 'io'))
    dz = K(t, (0.55, 0), (1.1, -0.03, 'io'))
    gira = K(t, (0.9, 0), (1.4, -10, 'io'))                         # aparta un poco el cuerpo, como hace el rojo
    cuerpo('morado', x, y, face + gira, incl=inc, dz=dz)
    tentaculos('morado', {k: (-6 * K(t, (0.7, 0), (1.3, 1, 'io')), 0) for k in (0, 3)})   # brazos pegados, tensos
    ojos('morado', gx=K(t, (0, -0.55), (0.75, 0.6, 'io')), gz=K(t, (0, 0.3), (0.75, -0.35, 'io')), a=parpadeo(t, [0.62]))
    boca_mo('seria', 'enojo', K(t, (0.8, 0), (1.5, 1, 'io')))
    color_morado(cl((t - 1.7) / 1.4))                                 # todo el cuerpo a la vez
    s = K(t, (3.3, 0), (3.6, 1, 'back')); SIM_P.scale = (s, s, s)
    cam((0.35, -6.5, 1.55), (-0.35, 0.6, 1.15), 32)

# ---- 4 · Retirada de la piedrecita ----------------------------------------------------------
@prueba(4, 5.5, 'retirada_piedrecita')
def _(t):
    # el rojo, sentado, con el tentáculo malo levantado: se ve la piedrecita pegada debajo
    rx_, ry_ = 1.2, 0.2
    rface = CARA_ROJO_4                     # orientado para que el tentáculo malo levantado apunte hacia el morado
    respingo = K(t, (2.05, 0), (2.15, 1, 'o'), (2.6, 0, 'io'))
    cuerpo('rojo', rx_, ry_, rface, incl=2 - 3 * respingo, dz=-0.02)
    tentaculos('rojo', {MALO: (74 + 8 * respingo, 0)})
    br = bola('rojo', MALO)
    piedra_ini = br + Vector((0, 0, -BOLA_R - PIEDRA_H + 0.03))
    # el morado, a la izquierda y a la MISMA profundidad, se acerca con un paso corto y lleva su bolita
    # hasta tocar la piedrecita por el lado; despacio, y luego se aparta
    mface = 55
    km = k_hacia('morado', 0)
    alcanza = K(t, (0.8, 0), (1.9, 1, 'io'), (3.0, 1), (3.6, 0, 'io'))
    tentaculos('morado', {km: (12 * alcanza, 0)})        # bolita casi a ras de arena: llega por debajo y de lado
    # x del cuerpo: la bolita queda junto a la piedrecita (cálculo hecho una vez con la bolita levantada)
    # se acerca (paso corto), toca la piedrecita, y al apartarse se la lleva: la piedrecita se despega
    mx = K(t, (0.2, MX_LEJOS), (1.5, MX_CERCA, 'io'), (1.95, MX_CERCA), (2.5, MX_CERCA - 0.3, 'io'), (4.2, MX_CERCA - 0.45, 'io'))
    cuerpo('morado', mx, piedra_ini.y + DY_MORADO, mface, incl=K(t, (0.2, 0), (1.3, 3, 'io'), (3.2, 3), (3.8, 0, 'io')))
    T_SUELTA = 2.05
    if t < T_SUELTA: piedra_pegada(PIEDRA_R, 'rojo', MALO)
    else:
        hasta = Vector((piedra_ini.x - 0.4, piedra_ini.y - 0.3, HOME_Z_PIEDRA))
        caida(PIEDRA_R, t, T_SUELTA, piedra_ini + Vector((-0.05, 0, 0)), hasta)
        tc = math.sqrt(2 * (piedra_ini.z - HOME_Z_PIEDRA) / 9.0)
        burbujas(t, T_SUELTA + tc, Vector((piedra_ini.x + 0.1, piedra_ini.y, 0.1)))
    # miradas: los dos miran la piedrecita; el rojo aprieta la mirada abajo en el tirón y luego mira al morado
    mira_pied = K(t, (0.0, 0.6), (1.4, 1, 'io'))
    ojos('morado', gx=-0.5, gz=K(t, (2.2, -0.6), (2.6, -1.0, 'io')), a=parpadeo(t, [0.9, 4.3]))
    boca_mo('seria', 'o', K(t, (2.3, 0), (2.7, 0.6, 'io'), (3.8, 0.6), (4.3, 0, 'io')))
    ojos('rojo', gx=K(t, (0, 0.2), (2.4, 0.5, 'io'), (3.8, 0.5), (4.4, 0.9, 'io')),
         gz=K(t, (0, -0.6), (2.4, -1.1, 'io'), (3.8, -1.1), (4.4, -0.1, 'io')), a=parpadeo(t, [2.12, 4.9]))
    c = (rx_ + MX_CERCA) / 2                                               # cámara a la altura de los tentáculos, cerca:
    cam((c + 0.1, ry_ - 5.4, 0.8), (c, ry_, 0.5), 40)                     # lo importante es la piedrecita (los cuerpos pueden cortarse)

# ---- 5 · Alivio del rojo ------------------------------------------------------------------------
@prueba(5, 5.0, 'alivio_rojo')
def _(t):
    rx_, ry_, face = 1.4, 0.1, -40
    PIEDRA_R.hide_render = False; PIEDRA_R.location = (0.5, -1.3, HOME_Z_PIEDRA); PIEDRA_R.rotation_euler = (2.1, 0, 0.4)
    # baja el tentáculo despacio hasta apoyarlo; el cuerpo deja de ir hacia delante y se asienta
    lev = K(t, (0.3, 74), (1.6, 0, 'io'))
    toca = K(t, (1.45, 0), (1.6, 1, 'o'), (1.9, 0, 'io'))                     # pequeño contacto con la arena
    inc = K(t, (0.4, 5.0), (1.9, -0.6, 'io'), (2.3, 0.0, 'io'))
    dz = K(t, (0.4, 0.0), (1.9, -0.035, 'io'))
    gira = K(t, (2.2, 0), (3.3, -26, 'io'))                                     # se vuelve hacia el morado (tarde)
    levanta = K(t, (2.0, 0), (3.0, 1, 'io'))                                   # «levanta la cabeza» al mirarle
    cuerpo('rojo', rx_, ry_, face + gira, incl=inc - 3 * levanta, dz=dz - 0.008 * toca)
    tentaculos('rojo', {MALO: (lev, 0)})
    # mirada: la piedrecita en la arena → despacio hacia el morado (fuera de cuadro, a la izquierda)
    gx = K(t, (0, 0.45), (1.9, 0.45), (3.0, 1.0, 'io'))
    gz = K(t, (0, -1.3), (1.9, -1.3), (3.0, 0.25, 'io'))
    ojos('rojo', gx=gx, gz=gz, a=parpadeo(t, [1.0], lento=(3.6,)))
    # la cámara se acerca despacio a la cara justo cuando cambia la mirada
    cam_mueve(((0.0, -5.9, 1.3), (1.1, 0.0, 0.9), 34), ((-0.05, -4.1, 1.4), (0.55, -0.3, 1.2), 38), K(t, (1.7, 0), (3.4, 1, 'io')))

# ================================================================ render
seg, nombre, fn = PRUEBAS[PRUEBA]
N = round(seg * FPS); os.makedirs(OUTD, exist_ok=True)
for i in range(N):
    out = os.path.join(OUTD, f'f_{i:04d}.png')
    if (ONLY is None or i in ONLY) and not os.path.exists(out):
        reset(); fn(i / FPS); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('LISTO', i, flush=True)
print('PRUEBA', PRUEBA, nombre, N)

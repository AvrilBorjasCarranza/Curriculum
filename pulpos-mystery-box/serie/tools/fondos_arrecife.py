"""Cuatro propuestas de fondo de arrecife para la serie OctoMood (Blender 4.5+, Cycles).

Uso: blender -b -P fondos_arrecife.py -- <salida_dir> <variante 1..4> [--preview]
  1 claro del arrecife (escenario fijo con roca-casa)
  2 arrecife poco profundo con rayos de luz y reflejos en la arena
  3 jardín de algas y anémonas
  4 arrecife estilizado tipo juguete (pastel, mate)
  5 combinación 2 + 3: rocas y corales con rayos de luz + jardín de algas y anémonas
Reglas de color: sin corales rojos ni morados (son colores-emoción de los personajes), sin negro.
El fondo es casi estático: todo lo que hay es decorado quieto; solo algas/burbujas se moverían en el vídeo.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, noise

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, VAR = argv[0], int(argv[1]); PREV = '--preview' in argv
HERE = os.path.dirname(os.path.abspath(__file__))
STL = os.path.join(HERE, '..', '..', '..', 'reel-3d', 'assets', 'modelo', 'OctoSmoot.stl')
rnd = random.Random(7 + VAR)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def hexrgb(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)


MATS = {}
def mat(name, col, rough=0.55, emit=0.0, alpha=1.0, coat=0.0, sss=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexrgb(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (0.3, 0.3, 0.3)
    if emit:
        b.inputs['Emission Color'].default_value = hexrgb(col); b.inputs['Emission Strength'].default_value = emit
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    MATS[name] = m; return m


def link(o):
    sc.collection.objects.link(o); return o


def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o


def blob(name, loc, scale, col, amp=0.18, freq=1.6, sub=4, m=None, seed=0):
    """Forma orgánica: icosfera con ruido (corales cerebro, rocas, esponjas)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))
    for v in bm.verts:
        n = noise.noise(v.co * freq + off); v.co *= 1 + amp * n
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.scale = scale
    o.data.materials.append(m or mat(name + '_m', col)); return smooth(o)


def cyl(name, a, b, r1, r2, m, verts=20):
    """Cilindro/cono entre dos puntos (ramas, tubos, tallos)."""
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.name = name
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o.data.materials.append(m); return smooth(o)


def ball(name, loc, r, m, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); return smooth(o)


def branch_coral(name, base, h, m, depth=3, spread=0.55, r=0.13):
    """Coral ramificado (cuernos de ciervo), puntas redondeadas."""
    def grow(p, dirv, length, rad, d):
        q = p + dirv * length
        cyl(name, p, q, rad, rad * 0.78, m, 12); ball(name + 'p', q, rad * 0.8, m, 12)
        if d == 0: return
        for k in range(2 if d < depth else 3):
            ang = rnd.uniform(0, 2 * math.pi)
            nd = (dirv + Vector((math.cos(ang), math.sin(ang), 0)) * spread).normalized()
            grow(q, nd, length * 0.72, rad * 0.75, d - 1)
    grow(Vector(base), Vector((0, 0, 1)), h, r, depth)


def fan_coral(name, loc, w, h, m, rot=0):
    """Abanico de mar: disco aplanado con agujeros de Voronoi (vía modificador de desplazamiento suave)."""
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1, fill_type='NGON', location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (w, 1, h); o.rotation_euler = (math.radians(90), 0, rot)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=10); bpy.ops.object.mode_set(mode='OBJECT')
    so = o.modifiers.new('grosor', 'SOLIDIFY'); so.thickness = 0.06
    tx = bpy.data.textures.new(name + 't', 'VORONOI'); tx.noise_scale = 0.18
    dm = o.modifiers.new('ondas', 'DISPLACE'); dm.texture = tx; dm.strength = 0.12; dm.direction = 'Z'
    o.data.materials.append(m); return smooth(o)


def tube_sponge(name, base, m, n=4):
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(0, 0.35)
        p = Vector(base) + Vector((math.cos(a) * rr, math.sin(a) * rr, 0)); h = rnd.uniform(0.8, 1.6)
        o = cyl(name, p, p + Vector((rnd.uniform(-.1, .1), rnd.uniform(-.1, .1), h)), 0.2, 0.24, m, 24)
        so = o.modifiers.new('hueco', 'SOLIDIFY'); so.thickness = 0.05
        # vacía la tapa superior para que se vea el tubo
        me = o.data; bm = bmesh.new(); bm.from_mesh(me)
        top = [f for f in bm.faces if f.normal.z > 0.9 and f.calc_center_median().z > 0]
        bmesh.ops.delete(bm, geom=top, context='FACES'); bm.to_mesh(me); bm.free()


def kelp(name, base, h, m, sway=0.0):
    """Alga cinta: tira curvada (en el vídeo sería lo único que se mece)."""
    seg = 16; w = 0.16; verts = []; faces = []
    for i in range(seg + 1):
        t = i / seg; z = t * h
        x = math.sin(t * 2.4 + sway) * 0.35 * t; y = math.cos(t * 1.7 + sway) * 0.15 * t
        ww = w * (0.6 + 0.8 * math.sin(math.pi * min(t * 1.1, 1)))
        verts += [(x - ww, y, z), (x + ww, y, z)]
        if i: faces.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    o = link(bpy.data.objects.new(name, me)); o.location = base; o.rotation_euler = (0, 0, rnd.uniform(0, math.pi))
    so = o.modifiers.new('g', 'SOLIDIFY'); so.thickness = 0.03
    o.modifiers.new('s', 'SUBSURF').levels = 1
    o.data.materials.append(m); return smooth(o)


def anemone(name, base, r, body_m, tip_m, n=26):
    blob(name + 'b', Vector(base) + Vector((0, 0, r * 0.4)), (r, r, r * 0.55), None, amp=0.05, m=body_m, sub=3)
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-.1, .1); rr = r * rnd.uniform(0.2, 0.85)
        p = Vector(base) + Vector((math.cos(a) * rr, math.sin(a) * rr, r * 0.8))
        q = p + Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, rnd.uniform(0.45, 0.75) * r * 1.6))
        cyl(name + 't', p, q, 0.06 * r, 0.035 * r, tip_m, 8); ball(name + 'tp', q, 0.05 * r, tip_m, 8)


def bubbles(n, area, m):
    for k in range(n):
        p = (rnd.uniform(*area[0]), rnd.uniform(*area[1]), rnd.uniform(*area[2]))
        ball('burbuja', p, rnd.uniform(0.05, 0.16), m, 16)


# ---------------------------------------------------------------- arena
def sand(col, ripples=True, caustics=False):
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 10, 0)); o = bpy.context.object; o.name = 'arena'
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=120); bpy.ops.object.mode_set(mode='OBJECT')
    for v in o.data.vertices:
        x, y = v.co.x, v.co.y
        h = 0.25 * noise.noise(Vector((x * 0.08, y * 0.08, 0.3)))
        if ripples: h += 0.025 * math.sin(x * 2.2 + noise.noise(Vector((x * .2, y * .2, 1))) * 3)
        v.co.z = h if abs(x) > 3 or y > 3 else h * 0.2  # claro central casi plano
    smooth(o)
    m = bpy.data.materials.new('arena_m'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.9
    if caustics:  # reflejos de luz del agua sobre la arena (patrón Voronoi estático)
        vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 1.1
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
        ramp.color_ramp.elements[1].position = 0.1; ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'ADD'
        mix.inputs['Factor'].default_value = 0.6 if VAR in (2, 5) else 0.35; mix.inputs[6].default_value = hexrgb(col); mix.inputs[7].default_value = hexrgb('#FFFBE0')
        nt.links.new(vor.outputs['Distance'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], mix.inputs['Factor'])
        nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = hexrgb(col)
    o.data.materials.append(m); return o


# ---------------------------------------------------------------- pulpos
STL_ENOJADO = os.path.join(HERE, '..', 'modelos', 'Pulpo_Enojado.stl')


BODY_SAT = 1.18  # cuerpo un poco más vivo que el render original (pedido de Avril); labios, ojos y boca sin cambios


def vivo(h, k=BODY_SAT):
    import colorsys
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hh, ss, vv = colorsys.rgb_to_hsv(r, g, b); r, g, b = colorsys.hsv_to_rgb(hh, min(1, ss * k), min(1, vv * 1.03))
    return '#%02X%02X%02X' % (round(r * 255), round(g * 255), round(b * 255))


TENT_ANG = [20.5 + 45 * k for k in range(8)]  # ángulo (grados, coordenadas del modelo) de cada tentáculo; +Y = cara


def add_rig(name, body, root):
    """Rig de tentáculos: 'cuerpo' fijo + por tentáculo Tk_a (base) y Tk_b (punta). Así las «manos» se mueven
    solas sin mover el cuerpo. Pesos suaves calculados por ángulo, altura y distancia al centro."""
    arm = bpy.data.armatures.new(name + '_rig'); ao = link(bpy.data.objects.new(name + '_rig', arm)); ao.parent = root
    bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    cb = arm.edit_bones.new('cuerpo'); cb.head = (0, 0, 0.3); cb.tail = (0, 0, 2.0)
    for k, ang in enumerate(TENT_ANG):
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        a = arm.edit_bones.new(f'T{k}a'); a.head = (0.3 * c, 0.3 * s_, 0.6); a.tail = (0.78 * c, 0.78 * s_, 0.4)
        b = arm.edit_bones.new(f'T{k}b'); b.head = a.tail; b.tail = (1.32 * c, 1.32 * s_, 0.28)
        b.parent = a; b.use_connect = True; a.parent = cb
        for e in (a, b): e.align_roll(Vector((0, 0, 1)))
    bpy.ops.object.mode_set(mode='OBJECT')
    G = {n: body.vertex_groups.new(name=n) for n in ['cuerpo'] + [f'T{k}{p}' for k in range(8) for p in 'ab']}
    def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
    # REGLA: cada tentáculo es una bolita que se mueve ENTERA (peso 1 a un solo hueso, sin doblarse ni estirarse);
    # solo la unión con el cuerpo y con las bolitas vecinas hace de transición.
    for v in body.data.vertices:
        x, y, z = v.co; r = math.hypot(x, y); va = math.degrees(math.atan2(y, x)) % 360
        fz = ss((0.85 - z) / 0.25); fr = ss((r - 0.55) / 0.25); tot = 0.0
        for k, ang in enumerate(TENT_ANG):
            d = abs((va - ang + 180) % 360 - 180); w = ss((21.0 - d) / 8.0) * fz * fr
            if w > 0.002: G[f'T{k}a'].add([v.index], w, 'REPLACE'); tot += w
        G['cuerpo'].add([v.index], max(0.0, 1.0 - tot), 'REPLACE')
    md = body.modifiers.new('rig', 'ARMATURE'); md.object = ao
    return ao


# Cuerpo en METABALLS (como se modela el pulpo): una metaball grande = cuerpo, 8 pequeñas = tentáculos.
# Medidas ajustadas al modelo de Avril (con los tentáculos de la serie): error < 0,05 en todo el perfil.
MB_CUERPO = dict(z=1.12, r=2.0)
MB_TENT = dict(R=0.92, z=0.34, r=0.6)


def cuerpo_metaball(name, body, root):
    """REGLA: los tentáculos son metaballs pequeñas que solo se MUEVEN (nunca se doblan ni se estiran); al moverlas
    siguen redondas y se funden solas con la metaball del cuerpo. Sustituye la malla del cuerpo del STL."""
    m = body.data.materials[0]; bpy.data.objects.remove(body, do_unlink=True)
    d = bpy.data.metaballs.new(name + '_mb'); d.resolution = 0.06; d.render_resolution = 0.025; d.threshold = 0.6
    o = link(bpy.data.objects.new(name + '_mb', d)); o.parent = root; d.materials.append(m)
    e = d.elements.new(); e.co = (0, 0, MB_CUERPO['z']); e.radius = MB_CUERPO['r']; e.stiffness = 2.0
    for k, a in enumerate(TENT_ANG):
        e = d.elements.new(); e.radius = MB_TENT['r']; e.stiffness = 2.0
        e.co = (MB_TENT['R'] * math.cos(math.radians(a)), MB_TENT['R'] * math.sin(math.radians(a)), MB_TENT['z'])
    o['base'] = [tuple(el.co) for el in d.elements]
    return o


CABEZA_R = 1.16          # radio visible de la cabeza (metaball grande)
BOLA_R = 0.40            # radio visible de la bolita de un tentáculo
MANO_MAX = -18.0         # elevación máxima (grados) del centro de la bolita respecto al centro de la cabeza:
                         # la parte de arriba de la bolita llega como mucho a la altura de la boca
DELANTEROS = (1, 2)      # tentáculos de delante: para cruzar los brazos
COSTADOS = (0, 3)        # tentáculos de los costados: para saludar o mover los brazos hacia los lados
TOPE_SALUDO = 8.0        # al saludar el brazo sube más (excepción a MANO_MAX), siempre por el costado, lejos de la cara
CARA_LIBRE = 52.0        # grados a cada lado de la cara (+Y) donde no puede subir una bolita (ojos y boca)


def tentaculo(octo_name, k, lift=0, side=0, curl=0, stretch=1.0, tope=None):
    """Mueve la metaball del tentáculo k ENTERA (solo traslación; nunca se dobla ni se estira).
    lift > 0: sube por el lado del cuerpo girando alrededor de la cabeza; 90 = el máximo (la bolita llega a la boca).
    Al subir mantiene la misma distancia al centro que en reposo (un poco más de la mitad de la bolita fuera del
    cuerpo: lo que está fuera siempre queda fuera) y se aparta de la cara para no tapar ojos ni boca. lift < 0: baja un poco (solo en el aire). side = desplazamiento alrededor del cuerpo (grados).
    tope = altura máxima (grados) solo para gestos que la necesitan, como SALUDAR (por defecto MANO_MAX, la boca).
    curl y stretch se ignoran (regla de la serie)."""
    o = bpy.data.objects[octo_name + '_mb']; el = o.data.elements[k + 1]; base = Vector(o['base'][k + 1])
    az = TENT_ANG[k] + side
    if lift <= 0:
        u = math.sin(math.radians(max(-30.0, lift))); a = math.radians(az)
        h = math.hypot(base.x, base.y); el.co = Vector((h * math.cos(a), h * math.sin(a), base.z + 0.55 * u))
        return
    t = min(1.0, lift / 90.0) + max(0.0, (lift - 90.0) / 90.0) * 0.4     # 0..1 (y algo más por encima de 90)
    cz = MB_CUERPO['z']; h0 = math.hypot(base.x, base.y); el0 = math.atan2(base.z - cz, h0); d0 = math.hypot(h0, base.z - cz)
    elev = el0 + (math.radians(MANO_MAX if tope is None else tope) - el0) * min(1.0, t)   # REGLA: hasta la boca (salvo saludar)
    d = d0   # la bolita gira alrededor de la cabeza a la MISMA distancia que en reposo: lo que está fuera sigue fuera
    # apartarla de la cara (+Y = 90°): a cualquier altura de la cabeza, nunca delante de ojos ni boca
    dd = (az - 90 + 180) % 360 - 180
    if abs(dd) < CARA_LIBRE: az = 90 + math.copysign(CARA_LIBRE, dd if dd != 0 else 1) * min(1.0, t * 3) + dd * (1 - min(1.0, t * 3))
    a = math.radians(az)
    el.co = Vector((d * math.cos(elev) * math.cos(a), d * math.cos(elev) * math.sin(a), cz + d * math.sin(elev)))


def tentaculos_reset(octo_name):
    o = bpy.data.objects[octo_name + '_mb']
    for el, c in zip(o.data.elements, o['base']): el.co = c


def boca(octo_name, forma='abierta'):
    """Cambia la forma de la boca moviendo los 4 puntos del círculo de curva (nunca deformando malla).
    REGLA: como en los modelos de Avril, siempre dos labios con una pequeña abertura en medio (nunca una sola línea).
    abierta = forma original del modelo; o = sorpresa; sonrisa / seria / triste = labios que se tocan en las esquinas
    y dejan una rendija en el centro, curvados hacia arriba, rectos o hacia abajo. Grosor del labio siempre igual."""
    cu = bpy.data.objects[octo_name + '_boca']; rx, rz, th = cu['rx'], cu['rz'], cu['th']
    t = th * 1.25; rendija = 0.016; sep = 2 * t + rendija   # distancia entre el labio de arriba y el de abajo
    w = rx * 1.08; c = 0.04                                 # ancho y curvatura
    P = {'abierta': [(-rx, 0), (0, rz), (rx, 0), (0, -rz)],
         'o': [(-rx * 0.7, 0), (0, rz * 0.8), (rx * 0.7, 0), (0, -rz * 0.8)],
         'sonrisa': [(-w, c), (0, -c + sep / 2), (w, c), (0, -c - sep / 2)],
         'seria': [(-w, 0), (0, sep / 2), (w, 0), (0, -sep / 2)],
         'triste': [(-w, -c), (0, c + sep / 2), (w, -c), (0, c - sep / 2)]}[forma]
    for bp, (x, y) in zip(cu.data.splines[0].bezier_points, P):
        bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.co = Vector((x, y, 0))
    cu.data.bevel_depth = th if forma in ('abierta', 'o') else t


def ojos(octo_name, abierto=1.0):
    """Parpadeo: abierto=1 normal, 0.08 cerrado. Escala los ojos en vertical desde su centro."""
    for o in bpy.data.objects[octo_name].children:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'ojo':
            if 'z0' not in o: o['z0'] = o.location.z; o['h'] = max(v.co.z for v in o.data.vertices) - min(v.co.z for v in o.data.vertices)
            a = max(0.08, abierto); o.scale = (1, 1, a); o.location.z = o['z0'] - o['h'] * 0.5 * (1 - a) * 0.55



def octopus(name, x, body, lip, angry=False, rot=0.0):
    body = vivo(body)
    """Pulpo de la serie: SIN anilla y SIN cejas (la emoción va en la forma de los ojos).
    angry=True usa el modelo original de Avril (ojos rasgados, boca ovalada, símbolo de enojo en la frente)."""
    bpy.ops.wm.stl_import(filepath=STL_ENOJADO if angry else STL)
    raw = bpy.context.selected_objects[0]; bpy.context.view_layer.objects.active = raw
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
    root = link(bpy.data.objects.new(name, None)); root.location = (x, 0, 0.09 - 0.93 * (1 - 0.95)); root.rotation_euler = (0, 0, math.pi + rot)
    for o in list(bpy.context.selected_objects):
        n = len(o.data.vertices); c = sum((v.co for v in o.data.vertices), Vector()) / n
        if n > 5000:
            m = mat(name + 'cuerpo', body, 0.75)  # acabado mate
            ZT, KR, KZ = 0.85, 0.97, 0.95   # por debajo de ZT: tentáculos más cortos y un poco más estrechos
            for v in o.data.vertices:
                if v.co.z < ZT:
                    t = (ZT - v.co.z) / (ZT + 0.08); t = t * t * (3 - 2 * t)  # transición suave
                    k = 1 - (1 - KR) * t
                    v.co.x *= k; v.co.y *= k; v.co.z = ZT - (ZT - v.co.z) * KZ
        elif c.z > 2.2:  # la anilla del llavero NO sale en la serie
            bpy.data.objects.remove(o, do_unlink=True); continue
        elif n == 104 and angry: m = mat(name + 'simbolo', body, 0.8)  # 💢 grabado en la frente, del color del cuerpo
        elif abs(abs(c.x) - 0.4) < 0.15 and n < 500 and c.z < 1.6:
            m = mat('ojo', '#101010', 0.3)
            for v in o.data.vertices: v.co -= c   # origen en el centro del ojo (para parpadear)
            o.location = c
        else:  # la boca del STL se sustituye por una boca de curva (ver mouth())
            bpy.data.objects.remove(o, do_unlink=True); continue
        o.data.materials.clear(); o.data.materials.append(m); smooth(o); o.parent = root
        if n > 5000: BODY_OBJ = o
    cuerpo_metaball(name, BODY_OBJ, root)
    if angry: mouth(name, root, (0.005, 1.215, 1.155), 0.135, 0.075, 0.06, mat(name + 'labio', lip, 0.7))
    else: mouth(name, root, (0.005, 1.165, 1.155), 0.13, 0.13, 0.058, mat(name + 'labio', lip, 0.7))
    return root


def mouth(name, root, center, rx, rz, thick, m):
    """Boca SIEMPRE como círculo de curva (Bezier) con grosor y densidad; la forma se cambia moviendo
    los puntos de control, no escalando la malla, para que no se deforme. Animable moviendo los puntos."""
    bpy.ops.curve.primitive_bezier_circle_add(radius=1.0, location=(0, 0, 0))
    cu = bpy.context.object; cu.name = name + '_boca'
    d = cu.data; d.resolution_u = 32; d.bevel_depth = thick; d.bevel_resolution = 10; d.use_fill_caps = True
    for p in d.splines[0].bezier_points:
        p.handle_left_type = p.handle_right_type = 'AUTO'
        p.co = Vector((p.co.x * rx, p.co.y * rz, 0))
    cu.location = center; cu.rotation_euler = (math.radians(90), 0, 0)
    d.materials.append(m); cu.parent = root; cu['rx'] = rx; cu['rz'] = rz; cu['th'] = thick
    return cu


# ---------------------------------------------------------------- paletas (sin rojo/morado; los personajes son el color)
PAL = {
    1: dict(water='#7FDDEB', deep='#3AA6CF', sand='#EBD3A0', c=['#8DD0F7', '#FFE07A', '#7FD8BE', '#B9EBDF', '#F7F0C8'], rock='#B5D3DC'),
    2: dict(water='#8FE6F0', deep='#3FB0D4', sand='#EFD8A6', c=['#8DD0F7', '#FFD95C', '#6CCFB0', '#C6F0E4', '#FFF2B0'], rock='#BCD8E0'),
    3: dict(water='#74D4E2', deep='#3398BD', sand='#E2CC98', c=['#6CC9A0', '#A7E07C', '#FFE07A', '#4FA88A', '#CDEFB0'], rock='#A9C8D1'),
    5: dict(water='#8DD9EA', deep='#45A4CA', sand='#EBD6A2', c=['#5EC7A0', '#F4D35A', '#76C3EC', '#94D273', '#F7E6A2'], rock='#8CC2D2'),
    4: dict(water='#A8E6F6', deep='#5EBCE6', sand='#F2DDA2', c=['#8DD0F7', '#FFE7A0', '#A8E6CF', '#CFF3FF', '#FFF7D6'], rock='#A9DDF5'),
}[VAR]
TOY = VAR == 4
R = 0.8 if TOY else 0.55
C = [mat(f'coral{i}', col, R) for i, col in enumerate(PAL['c'])]
bub = mat('burbuja_m', '#E8FAFF', 0.05, alpha=0.35)

sand(PAL['sand'], ripples=not TOY, caustics=not TOY)
# colores de los pulpos calibrados para que el render coincida con sus renders originales (calibrar_color.py)
import json
CAL = os.path.join(HERE, 'colores_calibrados.json')
COL = {'morado': ['#8A5CE0', '#C34864'], 'rojo': ['#E5443A', '#DE779E']}
if os.path.exists(CAL): COL.update(json.load(open(CAL)).get(str(VAR), {}))
octopus('morado', -1.55, COL['morado'][0], COL['morado'][1], rot=math.radians(-12))
if os.path.exists(STL_ENOJADO):
    octopus('rojo', 1.65, COL['rojo'][0], COL['rojo'][1], angry=True, rot=math.radians(14))
else:  # el modelo del rojo no está en git (repo público): hay que volver a subirlo a serie/modelos/
    print('AVISO: falta', STL_ENOJADO, '- la escena se hace sin el pulpo rojo')

if VAR in (1, 2, 4, 5):
    # roca-casa con agujeros a la izquierda (escenario fijo de la serie)
    rk = blob('roca_casa', (-4.6, 6.5, 2.2), (2.6, 2.2, 3.0), PAL['rock'], amp=0.22 if not TOY else 0.06, freq=1.2, sub=5,
              m=mat('roca', PAL['rock'], 0.9 if not TOY else 0.8), seed=VAR)
    for k, (p, r) in enumerate([((-3.4, 4.8, 2.6), 0.55), ((-4.2, 4.5, 4.0), 0.4), ((-2.6, 5.4, 1.2), 0.35)]):
        cut = ball('hueco', p, r, C[0]); bo = rk.modifiers.new(f'h{k}', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; cut.hide_render = True; cut.hide_viewport = True
    # corales alrededor del claro
    blob('cerebro1', (3.6, 4.6, 0.55), (1.2, 1.1, 0.75), None, amp=0.1 if TOY else 0.14, freq=4 if not TOY else 1.5, m=C[1], seed=2)
    blob('cerebro2', (-2.2, 9.5, 0.6), (1.4, 1.2, 0.8), None, amp=0.12, freq=3.5, m=C[1], seed=5)
    branch_coral('ramas1', (4.4, 7.0, 0), 1.7, C[0], depth=3)
    branch_coral('ramas2', (2.1, 10.5, 0), 1.6, C[2], depth=3)
    tube_sponge('tubos', (5.8, 10, 0), C[3], n=5)
    blob('roca2', (6.4, 13, 1.2), (2.4, 2.0, 2.2), None, amp=0.2, freq=1.4, m=mat('roca', PAL['rock']), seed=9)
    for i in range(14):  # piedritas y conchitas del primer plano
        x = rnd.uniform(-4.5, 4.5); y = rnd.uniform(-3, 3)
        if abs(x) < 2.6 and y < 1.5: continue
        blob('piedra', (x, y, 0.05), (rnd.uniform(.1, .25),) * 2 + (0.09,), None, amp=0.2, m=C[4] if i % 2 else mat('roca', PAL['rock']), seed=i)
    # fondo lleno: una cresta de rocas con corales encima, para que no quede agua vacía arriba
    for k, x in enumerate([-9, -5.5, -2, 1.5, 5, 8.5]):
        y = 15 + rnd.uniform(-1, 1.5); hh = rnd.uniform(4.5, 7.0)
        blob('cresta', (x, y, hh * 0.45), (2.6, 2.2, hh), None, amp=0.18 if not TOY else 0.05, freq=1.3, m=mat('roca', PAL['rock']), seed=20 + k)
        top = (x + rnd.uniform(-.8, .8), y - 1.2, hh * 1.2)
        if k % 2: branch_coral('ramas_c', top, 1.0, C[k % 3], depth=2)
        else: blob('cerebro_c', top, (0.9, 0.8, 0.55), None, amp=0.12, freq=3.5, m=C[1], seed=k)
    for k in range(9):  # corales medianos repartidos alrededor del claro
        x = rnd.choice([-1, 1]) * rnd.uniform(3.2, 7.5); y = rnd.uniform(5, 13)
        kind = k % 3
        if kind == 0: branch_coral('ramas_m', (x, y, 0), rnd.uniform(0.8, 1.3), C[(k // 3) % 3], depth=3)
        elif kind == 1: blob('cerebro_m', (x, y, 0.4), (0.8, 0.75, 0.55), None, amp=0.12, freq=3.5, m=C[1 if k % 2 else 4], seed=30 + k)
        else: tube_sponge('tubos_m', (x, y, 0), C[3], n=3)
    if VAR == 1:  # detalle de la idea 3: unas algas al fondo
        for k in range(5): kelp('alga', (rnd.uniform(-1, 4), rnd.uniform(13, 16), 0), rnd.uniform(3, 5), mat('alga', '#4FA88A', 0.6))

if VAR in (3, 5):  # jardín de algas y anémonas
    for k in range(26 if VAR == 3 else 16):
        x = rnd.uniform(-7, 7); y = rnd.uniform(4, 16)
        if abs(x) < 3 and y < 6: continue
        kelp('alga', (x, y, 0), rnd.uniform(2.5, 6.5), C[0] if k % 3 else C[3], sway=rnd.uniform(0, 3))
    for k, (x, y, r) in enumerate([(-3.6, 3.6, 0.9), (3.8, 4.2, 1.0), (-1.2, 8.5, 0.8), (5.2, 9.5, 1.1), (-5.5, 10, 1.0), (1.8, 6.5, 0.6)]):
        anemone('anemona', (x, y, 0), r, C[3 if k % 2 else 2], C[1 if k % 2 else 4], n=30)
    if VAR == 3: blob('roca', (0.8, 14, 1.5), (3, 2.2, 2.4), None, amp=0.2, m=mat('roca', PAL['rock'], 0.9), seed=4)
    for i in range(10):
        x = rnd.uniform(-4.5, 4.5); y = rnd.uniform(-3, 3)
        if abs(x) < 2.6 and y < 1.5: continue
        blob('piedra', (x, y, 0.05), (rnd.uniform(.1, .25),) * 2 + (0.09,), None, amp=0.2, m=mat('roca', PAL['rock']), seed=i)

if VAR in (2, 5):  # rayos de luz: conos de luz suave muy transparentes (falsos «god rays», baratos de renderizar)
    rm = bpy.data.materials.new('rayo'); rm.use_nodes = True; nt = rm.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = hexrgb('#FFFBE6'); em.inputs['Strength'].default_value = 0.5 if VAR == 2 else 0.9
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.08
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.6
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.16
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs['Facing'], inv.inputs[1]); nt.links.new(inv.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    for k, (x, y, w) in enumerate([(-3, 7, 1.1), (0.5, 9, 0.8), (3.5, 6, 1.3), (-0.8, 3.5, 0.6)]):
        o = cyl('rayo', (x + 2.5, y + 1, 16), (x, y, -0.2), w * 0.5, w, rm, 32)
        o.visible_shadow = False

bubbles(7 if VAR not in (3, 5) else 10, ((-4, 4), (1, 10), (2.5, 8.5)), bub)

# ---------------------------------------------------------------- agua, luz y cámara
w = bpy.data.worlds.new('agua'); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes['Background']; grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'LINEAR'
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.radians(-90), 0)
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = hexrgb(PAL['deep']); ramp.color_ramp.elements[1].color = hexrgb(PAL['water'])
ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[1].position = 0.75
nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])
nt.links.new(grad.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 1.5

sun = bpy.data.lights.new('sol', 'SUN'); sun.energy = 5.5 if VAR != 4 else 4.5; sun.angle = math.radians(12 if VAR != 4 else 30)
sun.color = hexrgb('#FFF6E0')[:3]
so = link(bpy.data.objects.new('sol', sun)); so.rotation_euler = (math.radians(28), math.radians(-14), math.radians(20))
fill = bpy.data.lights.new('relleno', 'AREA'); fill.energy = 2200; fill.size = 10; fill.color = hexrgb('#BDEFFF')[:3]
fo = link(bpy.data.objects.new('relleno', fill)); fo.location = (0, -10, 6); fo.rotation_euler = (math.radians(65), 0, 0)
rim = bpy.data.lights.new('contraluz', 'AREA'); rim.energy = 1500; rim.size = 8; rim.color = hexrgb('#E6FBFF')[:3]
ro = link(bpy.data.objects.new('contraluz', rim)); ro.location = (0, 6, 7); ro.rotation_euler = (math.radians(-50), 0, 0)

# piedrecita del guion 3 (junto a un tentáculo del rojo), objetivo de la cámara de detalle
piedra = blob('piedrecita', (1.0, -1.25, 0.07), (0.11, 0.1, 0.08), None, amp=0.15, m=mat('piedrecita', '#9C9C9C', 0.9), seed=3)

def camera(name, loc, target, lens, fstop, focus_obj=None, rot=None):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = 'VERTICAL'; d.sensor_height = 36
    d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    c = link(bpy.data.objects.new(name, d)); c.location = loc
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if rot: c.rotation_euler = rot
    if focus_obj is not None: d.dof.focus_object = focus_obj
    else: d.dof.focus_distance = (Vector(target) - Vector(loc)).length
    return c

# 4 cámaras clave de la serie: un personaje cada una, los dos juntos y los detalles
CAMS = {
    'dos':     camera('cam_dos', (0, -9.5, 5.2), (0, 0, 1.2), 32, 5.6, rot=(math.radians(74), 0, 0)),
    'morado':  camera('cam_morado', (-0.9, -7.4, 2.6), (-1.5, 0, 1.45), 40, 3.5),
    'rojo':    camera('cam_rojo', (1.0, -7.4, 2.6), (1.6, 0, 1.45), 40, 3.5),
    'detalle': camera('cam_detalle', (0.55, -2.9, 0.55), (1.0, -1.25, 0.08), 85, 2.0, focus_obj=piedra),
}
CAM = next((a.split('=')[1] for a in argv if a.startswith('--cam=')), 'dos')
sc.camera = CAMS[CAM]

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 24 if PREV else 96; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 40 if PREV else 100
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'  # respeta el color real de los pulpos
sc.view_settings.exposure = -1.0

# niebla de agua barata: pase de niebla (mist) mezclado con el color del agua en el compositor
sc.view_layers[0].use_pass_mist = True
w.mist_settings.start = 12; w.mist_settings.depth = 30; w.mist_settings.falloff = 'QUADRATIC'
sc.use_nodes = True; ct = sc.node_tree
for n in list(ct.nodes): ct.nodes.remove(n)
rl = ct.nodes.new('CompositorNodeRLayers'); comp = ct.nodes.new('CompositorNodeComposite')
mix = ct.nodes.new('CompositorNodeMixRGB'); mix.inputs[2].default_value = hexrgb(PAL['water'])
mm = ct.nodes.new('CompositorNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = 0.1 if TOY else 0.22
ct.links.new(rl.outputs['Mist'], mm.inputs[0]); ct.links.new(mm.outputs[0], mix.inputs[0])
ct.links.new(rl.outputs['Image'], mix.inputs[1]); ct.links.new(mix.outputs[0], comp.inputs['Image'])

os.makedirs(OUT, exist_ok=True)
sc.render.filepath = os.path.join(OUT, f'fondo{VAR}{"" if CAM == "dos" else "_" + CAM}{"_prev" if PREV else ""}.png')
if '--no-render' not in argv:  # storyboard.py reutiliza la escena sin renderizar aquí
    bpy.ops.render.render(write_still=True); print('LISTO', sc.render.filepath)

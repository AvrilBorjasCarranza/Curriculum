"""Cabecera de la serie: «OctoMood» en LETRAS BURBUJA 3D (infladas como almohadas, como las impresas) sobre fondo pastel lavanda y, debajo y más pequeño, el número y nombre del episodio.
Colores de la marca: «Octo» coral #CD575B, «Mood» azul #8DD0F7, sin borde, letras burbuja (DejaVu Sans Bold engordada y curvada). Subtítulo amarillo #FFD84D. Fondo lavanda #DCD3F5.
Las letras salen una a una con un «pop» de burbuja (crecen, se pasan un poco y se asientan) y unas burbujitas azules
estallan alrededor. Después baja el subtítulo. ≈ 4,5 s a 24 fps, vertical 1080x1920.
Uso: blender -b -P intro_titulo.py -- <dir_frames> [--episodio "Épisode 1"] [--nombre "Le petit caillou"] [--frames 0,40] [--calidad baja|alta]
Montaje: python3 montar_animatic.py <dir_frames> <salida.mp4>
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector
ARGV = sys.argv[sys.argv.index('--') + 1:]; OUTD = ARGV[0]
def arg(k, d): return ARGV[ARGV.index(k) + 1] if k in ARGV else d
EPISODIO, NOMBRE = arg('--episodio', 'Épisode 1'), arg('--nombre', 'Le petit caillou')
ONLY = [int(x) for x in arg('--frames', '').split(',')] if '--frames' in ARGV else None
ALTA = arg('--calidad', 'baja') == 'alta'
FUENTES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fuentes')
FPS, N = 24, round(4.5 * 24)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 64 if ALTA else 12; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 100 if ALTA else 50
sc.view_settings.view_transform = 'Standard'; sc.render.fps = FPS
w = bpy.data.worlds.new('blanco'); sc.world = w; w.use_nodes = True
# la cámara ve el fondo blanco puro, pero el blanco casi no ilumina las letras (si no, se queman y salen blancas)
nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs['Color'].default_value = (1, 1, 1, 1); bg.inputs['Strength'].default_value = 0.25
cam_bg = nt.nodes.new('ShaderNodeBackground'); cam_bg.inputs['Color'].default_value = (1, 1, 1, 1); cam_bg.inputs['Strength'].default_value = 1.0
lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(cam_bg.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs['Surface'])

def hexcol(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1,)
BEIGE = '#DCD3F5'                                              # fondo pastel lavanda: contrasta con coral, azul y el borde blanco
bg.inputs['Color'].default_value = hexcol(BEIGE); cam_bg.inputs['Color'].default_value = hexcol(BEIGE)
def mat(name, h, rough=0.45):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexcol(h); p.inputs['Roughness'].default_value = rough; return m
def link(o): sc.collection.objects.link(o); return o

# ---------------------------------------------------------------- luz y cámara (ortográfica, frontal)
cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 9.0
cam.location = (0, -20, 0.3); cam.rotation_euler = (math.radians(90), 0, 0); sc.camera = cam
def luz(name, kind, loc, energy, size=4.0):
    l = bpy.data.lights.new(name, kind); l.energy = energy
    if kind == 'AREA': l.size = size
    o = link(bpy.data.objects.new(name, l)); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
luz('key', 'AREA', (-4, -8, 6), 500, 6); luz('fill', 'AREA', (5, -7, 1), 150, 6); luz('top', 'AREA', (0, -2, 8), 150, 5)

# ---------------------------------------------------------------- letras
def texto(body, font, size, extrude, offset=0.0, bevel=0.02, espacio=1.0):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size; cu.extrude = extrude; cu.offset = offset; cu.bevel_depth = bevel; cu.bevel_resolution = 6
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = espacio
    o = link(bpy.data.objects.new(body, cu)); o.rotation_euler = (math.radians(90), 0, 0); return o
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
def inflada(body, font, size, gordo, alto, m, espacio=1.0, detras=0.45, paso=0.045, suave=0.5, abombar=0.3):
    """LETRAS BURBUJA como las de las fotos de Avril: el contorno plano del texto se INFLA como una almohada.
    La altura de cada punto depende de su distancia al borde (perfil redondo: vertical en el borde, plano arriba),
    así no se tapan los huecos (la «o», la «d») ni salen grietas. gordo: engorda el contorno; alto: lo que abulta."""
    o = texto(body, font, size, 0.0, offset=0.0, bevel=0.0, espacio=espacio); o.data.resolution_u = 8   # contorno limpio
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o.select_set(False)
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.verts.index_update(); bm.verts.ensure_lookup_table()
    bordes = [e for e in bm.edges if e.is_boundary]; bidx = sorted({v.index for e in bordes for v in e.verts})
    remap = {vi: k for k, vi in enumerate(bidx)}
    P = np.array([(bm.verts[i].co.x, bm.verts[i].co.y) for i in bidx]); E = [(remap[e.verts[0].index], remap[e.verts[1].index]) for e in bordes]
    A = P[[a for a, b in E]]; B = P[[b for a, b in E]]; bm.free()
    def dentro(Q):        # par-impar contra todos los contornos (los huecos quedan fuera)
        c = np.zeros(len(Q), bool)
        for a, b in zip(A, B):
            cruza = ((a[1] > Q[:, 1]) != (b[1] > Q[:, 1]))
            x = a[0] + (Q[:, 1] - a[1]) * (b[0] - a[0]) / ((b[1] - a[1]) + 1e-12)
            c ^= cruza & (Q[:, 0] < x)
        return c
    def dist(Q):
        d = np.full(len(Q), 1e9); AB = B - A; L2 = (AB ** 2).sum(1) + 1e-12
        for k in range(0, len(A), 256):
            a, ab, l2 = A[k:k + 256], AB[k:k + 256], L2[k:k + 256]
            t = np.clip(((Q[:, None, :] - a[None]) * ab[None]).sum(2) / l2[None], 0, 1)
            pr = a[None] + t[..., None] * ab[None]; d = np.minimum(d, np.sqrt(((Q[:, None, :] - pr) ** 2).sum(2)).min(1))
        return d
    if gordo > 0:          # ENGORDAR: nuevo contorno = la línea a distancia «gordo» por fuera (nunca se cruza)
        # SIN LÍNEAS RECTAS: como una metaball, el contorno sale de un campo suavizado. El suavizado redondea también
        # las esquinas de dentro y el término «abombar» empuja hacia fuera el centro de cada trazo (lados curvos).
        c = 0.008; m_ = gordo * 2.5 + 6 * c; lo, hi = P.min(0) - m_, P.max(0) + m_
        xs, ys = np.arange(lo[0], hi[0], c), np.arange(lo[1], hi[1], c); X, Y = np.meshgrid(xs, ys)
        Q = np.stack([X.ravel(), Y.ravel()], 1); den = dentro(Q).reshape(X.shape)
        F = (np.where(den.ravel(), 1, -1) * dist(Q) + gordo).reshape(X.shape)
        def blur(Z, sig):
            r = int(3 * sig / c) + 1; k = np.exp(-0.5 * (np.arange(-r, r + 1) * c / sig) ** 2); k /= k.sum()
            Zp = np.pad(Z, r, mode='edge')
            Zp = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 0, Zp)
            Zp = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 1, Zp)
            return Zp[r:-r, r:-r]
        F = blur(F, gordo * suave) + gordo * abombar * (blur(den.astype(float), gordo * 1.6) - 0.5)   # > 0 dentro
        pts, idx, segs = [], {}, []
        def punto(i0, j0, i1, j1):        # cruce por la arista entre dos nodos de la rejilla (compartido entre celdas)
            k = (min((i0, j0), (i1, j1)), max((i0, j0), (i1, j1)))
            if k not in idx:
                f0, f1 = F[i0, j0], F[i1, j1]; t = f0 / (f0 - f1)
                idx[k] = len(pts); pts.append((xs[j0] + (xs[j1] - xs[j0]) * t, ys[i0] + (ys[i1] - ys[i0]) * t))
            return idx[k]
        for i in range(len(ys) - 1):
            for j in range(len(xs) - 1):
                esq = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; dentro_ = [F[a] > 0 for a in esq]
                if all(dentro_) or not any(dentro_): continue
                cruces = [punto(*esq[k], *esq[(k + 1) % 4]) for k in range(4) if dentro_[k] != dentro_[(k + 1) % 4]]
                for k in range(0, len(cruces) - 1, 2): segs.append((cruces[k], cruces[k + 1]))
        P = np.array(pts); E = segs; A = P[[a for a, b in E]]; B = P[[b for a, b in E]]
    lo, hi = P.min(0), P.max(0)
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0], paso), np.arange(lo[1], hi[1], paso * 0.866))
    gx[1::2] += paso / 2; G = np.stack([gx.ravel(), gy.ravel()], 1); G = G[dentro(G)]
    dG = dist(G); G, dG = G[dG > paso * 0.45], dG[dG > paso * 0.45]
    V = np.vstack([P, G]); D = np.concatenate([np.zeros(len(P)), dG])
    R = np.percentile(dG, 97) if len(dG) else 0.1                       # medio grosor del trazo
    if alto < 0: alto = -alto * R          # alto negativo = proporción del grosor (1 = sección redonda, como una burbuja)
    h = alto * np.sqrt(np.clip(1 - (1 - np.clip(D / R, 0, 1)) ** 2, 0, 1))
    extra = []
    for vuelta in range(4):      # puntas estrechas: si un triángulo de dentro solo toca el borde, se añade su centro
        Vin = np.vstack([V] + ([np.array(extra)] if extra else []))   # el contorno siempre primero (E apunta a él)
        out = delaunay_2d_cdt([Vector(v) for v in Vin], E, [], 0, 1e-7)
        VV = np.array([(v.x, v.y) for v in out[0]]); tris = [t for t in out[2] if len(t) == 3]
        D = dist(VV); borde = D < 1e-5
        cen = np.array([VV[list(t)].mean(0) for t in tris]); ok = dentro(cen); tris = [t for t, k in zip(tris, ok) if k]
        planos = [VV[list(t)].mean(0) for t in tris if all(borde[list(t)])]
        if not planos or vuelta == 3: break
        extra += planos
    V = VV
    h = alto * np.sqrt(np.clip(1 - (1 - np.clip(D / R, 0, 1)) ** 2, 0, 1)); h[borde] = 0
    n = len(V); verts = [(V[i, 0], V[i, 1], h[i]) for i in range(n)]; atras = {}
    for i in range(n):
        if not borde[i]: atras[i] = len(verts); verts.append((V[i, 0], V[i, 1], -detras * h[i]))
    abajo = lambda i: atras.get(i, i)
    faces = [tuple(t) for t in tris] + [tuple(abajo(i) for i in reversed(t)) for t in tris]
    new = bpy.data.meshes.new(body); new.from_pydata(verts, [], faces); new.validate()
    for p in new.polygons: p.use_smooth = True
    o.data = new; new.materials.append(m); return o
METRICAS = json.load(open(os.path.join(FUENTES, 'metricas.json')))   # avance y caja de cada letra (de la fuente)
ESCALA = {}
def escala(font):
    """Blender dibuja las letras a otra escala que las unidades de la fuente: se mide con la «O»."""
    if font not in ESCALA:
        t = texto('O', font, 1.0, 0.0, bevel=0.0); bpy.context.view_layer.update(); M = METRICAS[os.path.basename(font)]['O']
        ESCALA[font] = t.dimensions.x / (M[3] - M[1]); bpy.data.objects.remove(t)
    return ESCALA[font]
def ancho(body, font, size, espacio=1.0, extra=0.0):
    M = METRICAS[os.path.basename(font)]; return sum(M[c][0] for c in body) * size * espacio * escala(font) + extra * len(body.replace(' ', ''))
def palabra(body, font, size, capas, espacio=1.0, extra=0.0):
    """Infla CADA letra por separado (así los bordes gordos de dos letras vecinas no se pisan) y la coloca con las
    medidas reales de la fuente. capas = [(gordo, alto, material, detras, paso, fondo_y), ...]: la primera es la cara,
    las demás van detrás emparentadas (el borde). Devuelve las letras de delante, de izquierda a derecha."""
    M = METRICAS[os.path.basename(font)]; x = -ancho(body, font, size, espacio, extra) / 2; letras = []   # extra: hueco añadido por lo que engorda cada letra
    for c in body:
        adv, x0, y0, x1, y1 = [v * escala(font) for v in M[c]]
        if c != ' ':
            cen = Vector((x + extra / 2 + (x0 + x1) / 2 * size, 0, (y0 + y1) / 2 * size))
            objs = []
            for (gordo, alto, m, detras, paso, fy) in capas:
                o = inflada(c, font, size, gordo, alto, m, detras=detras, paso=paso)
                bpy.context.view_layer.objects.active = o; o.select_set(True)
                bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS'); o.select_set(False)
                o.location = cen + Vector((0, fy, 0)); objs.append(o)
            bpy.context.view_layer.update()
            for b in objs[1:]: b.parent = objs[0]; b.matrix_parent_inverse = objs[0].matrix_world.inverted()
            letras.append(objs[0])
        x += adv * size * espacio + (extra if c != ' ' else 0)
    return letras

def a_letras(o, m):
    """Convierte el texto en malla y separa cada letra (partes sueltas) con su origen en el centro."""
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    if o.type != 'MESH': bpy.ops.object.convert(target='MESH')
    o.data.materials.clear(); o.data.materials.append(m)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE')
    bpy.ops.object.mode_set(mode='OBJECT'); partes = list(bpy.context.selected_objects)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    for p in partes: p.select_set(False)
    # Modak parte algunas letras en varias piezas: las 8 más grandes son las letras y el resto se une a la más cercana
    area = lambda p: p.dimensions.x * p.dimensions.y * p.dimensions.z
    anclas = sorted(sorted(partes, key=area, reverse=True)[:8], key=lambda p: p.location.x)
    grupos = {a.name: [a] for a in anclas}
    for p in partes:
        if p in anclas: continue
        a = min(anclas, key=lambda a: abs(a.location.x - p.location.x) + 0.3 * abs(a.location.z - p.location.z)); grupos[a.name].append(p)
    for a in anclas:
        if len(grupos[a.name]) > 1:
            for p in grupos[a.name]: p.select_set(True)
            bpy.context.view_layer.objects.active = a; bpy.ops.object.join()
            bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
            for p in bpy.context.selected_objects: p.select_set(False)
    return anclas

# LETRAS BURBUJA (como las impresas de la referencia): se parte de una letra de palo limpia (DejaVu Sans Bold) y se
# ENGORDA mucho por igual en todas direcciones: las puntas quedan redondas y los huecos pequeños y redondos.
# Después se infla con sección redonda (alto = -1: tan alta como gruesa). Cada letra lleva su hueco extra para no pisarse.
TIT = BAGEL = os.path.join(FUENTES, 'DejaVuSans-Bold.ttf'); ESP = 1.0
GORDO_T = 0.036                                               # engorde de la letra (proporción del tamaño)
CORAL, AZUL, BLANCO = mat('coral', '#CD575B', 0.7), mat('azul', '#8DD0F7', 0.7), mat('relieve', '#FFFFFF', 0.7)   # mate, como impreso
RELLENO, BORDE = mat('sub_relleno', '#FFD84D', 0.6), mat('sub_borde', '#FFFFFF', 0.7)   # episodio: letras AMARILLAS con borde blanco
TAM, ZT = 2.05, 1.2                                            # tamaño y altura del título
BORDE_T = 0.0                                                 # sin borde blanco (decisión de Avril)
W1 = ancho('OctoMood', TIT, 1.0, ESP) + 8 * 2 * GORDO_T * 1.15        # ancho por unidad de tamaño (con el hueco extra)
TAM = (0.9 * cam.data.ortho_scale * 9 / 16 - 8 * 0.04) / W1   # el título ocupa el 90 % del ancho
G1 = GORDO_T * TAM
LF = palabra('OctoMood', TIT, TAM, [(G1, -1.0, CORAL, 0.6, 0.04, 0.0)],
             ESP, extra=2 * G1 * 1.15 + 0.04)
for o in LF: o.location.z += ZT
for j, o in enumerate(LF):
    if j >= 4: o.data.materials[0] = AZUL                       # «Mood» en azul
LETRAS = [(o, o.location.copy()) for o in LF]
if len(LF) != 8: print('AVISO: letras separadas =', len(LF))

def subtitulo(body, size, z):
    """Letras burbuja amarillas (sin borde); las letras se juntan en un solo objeto para animarlo."""
    g = 0.03 * size                      # el subtítulo es pequeño: engorda menos para que no se cierren la «e» ni la «i»
    ls = palabra(body, BAGEL, size, [(g, -1.0, RELLENO, 0.6, 0.022, 0.0)], extra=2 * g * 1.15 + 0.02)
    raiz = link(bpy.data.objects.new('sub_' + body, None)); raiz.location = (0, -0.05, z)
    bpy.context.view_layer.update()
    for o in ls: o.parent = raiz          # sin inversa: cada letra queda en su sitio relativo a la raíz
    return raiz
sub1 = subtitulo(EPISODIO, 0.6, -0.45); sub2 = subtitulo(NOMBRE, 0.44, -1.3)
SUBS = [(sub1, sub1.location.copy()), (sub2, sub2.location.copy())]

# burbujitas azul sal marina que estallan alrededor de cada letra al aparecer
BUB = mat('burbuja', '#BAE6FD', 0.15)
def esfera(r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=r); o = bpy.context.object
    o.data.materials.append(BUB); bpy.ops.object.shade_smooth(); return o
BURBUJAS = [esfera(r) for r in (0.13, 0.09, 0.11, 0.07, 0.1, 0.08, 0.12, 0.06)]

# ---------------------------------------------------------------- animación
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def pop(t, over=1.22):
    """0 -> over -> 0.95 -> 1: aparece como una burbuja que se infla y se asienta."""
    if t <= 0: return 0.0
    if t < 0.45: return over * ease(t / 0.45)
    if t < 0.75: return mix(over, 0.95, ease((t - 0.45) / 0.3))
    return mix(0.95, 1.0, ease((t - 0.75) / 0.25))

INICIO, PASO, DUR = 0.25, 0.13, 0.42          # segundos: primera letra, separación entre letras, duración del pop
def escena(i):
    s = i / FPS
    for j, (o, base) in enumerate(LETRAS):
        t = (s - INICIO - j * PASO) / DUR; k = pop(t)
        o.scale = (max(k, 0.001),) * 3
        o.location = base + Vector((0, 0, -0.5 * (1 - ease(t / 0.45))))            # sube un poco mientras se infla
        o.rotation_euler = (math.radians(90), math.radians(10 * math.sin(min(1, max(0, t)) * math.pi * 2) * (1 - ease(t))), 0)
        o.hide_render = k <= 0.001
        for c in o.children: c.hide_render = o.hide_render
        # «respira» todo el título al final, cada letra un poco desfasada (como flotando en el agua)
        if s > 2.4: o.location.z += 0.05 * math.sin((s - 2.4) * 3.2 - j * 0.6) * ease((s - 2.4) / 0.5)
    for j, b in enumerate(BURBUJAS):                                               # estallan al aparecer su letra
        o, base = LETRAS[j]; t = (s - INICIO - j * PASO - 0.12) / 0.45
        if 0 < t < 1:
            a = j * 2.4 + 0.8; r = 0.9 + 0.6 * t
            b.location = base + Vector((math.cos(a) * r * 0.6, -0.4, math.sin(a) * r)); b.hide_render = False
            b.scale = (pop(t * 0.9) * (1 if t < 0.8 else max(0.001, 1 - (t - 0.8) / 0.2) * 1.4),) * 3   # al final crece y ¡pop!
        else: b.hide_render = True
    for j, (o, base) in enumerate(SUBS):                                           # el subtítulo cae suave desde arriba
        t = (s - 1.75 - j * 0.25) / 0.5
        o.hide_render = t <= 0; o.location = base + Vector((0, 0, 0.35 * (1 - ease(t))))
        for c in o.children_recursive: c.hide_render = o.hide_render
        k = mix(0.85, 1.0, ease(t)); o.scale = (k, k, k)

os.makedirs(OUTD, exist_ok=True)
for i in range(N):
    out = os.path.join(OUTD, f'f_{i:04d}.png')
    if (ONLY is None or i in ONLY) and not os.path.exists(out):
        escena(i); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('LISTO', i, flush=True)
json.dump(dict(fps=FPS, total=N, planos=[dict(plano=1, inicio=0, n=N, nombre='Cabecera')], textos={}),
          open(os.path.join(OUTD, 'indice.json'), 'w'), ensure_ascii=False, indent=1)
print('TOTAL', N)

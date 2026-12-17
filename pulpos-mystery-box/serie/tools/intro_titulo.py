"""Cabecera de la serie: «OctoMood» en letras 3D sobre fondo BLANCO y, debajo y más pequeño, el número y nombre del episodio.
Colores de la marca: «Octo» coral #CD575B, «Mood» azul #8DD0F7, relieve blanco (Modak). Subtítulo azul #1F5F93 (Bagel Fat One).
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
def texto(body, font, size, extrude, offset=0.0, bevel=0.02):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size; cu.extrude = extrude; cu.offset = offset; cu.bevel_depth = bevel; cu.bevel_resolution = 6
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = link(bpy.data.objects.new(body, cu)); o.rotation_euler = (math.radians(90), 0, 0); return o
def a_letras(o, m):
    """Convierte el texto en malla y separa cada letra (partes sueltas) con su origen en el centro."""
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target='MESH'); o.data.materials.clear(); o.data.materials.append(m)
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

MODAK = os.path.join(FUENTES, 'Modak.ttf'); BAGEL = os.path.join(FUENTES, 'BagelFatOne.ttf')
CORAL, AZUL, BLANCO = mat('coral', '#CD575B'), mat('azul', '#8DD0F7'), mat('relieve', '#FFFFFF', 0.5)
AMARILLO, BORDE = mat('amarillo', '#FEF3C9', 0.4), mat('borde', '#2A6FAE')     # paleta: letras amarillas con borde azul profundo
TAM, ZT = 2.05, 1.2                                            # tamaño y altura del título
prueba = texto('OctoMood', MODAK, 1.0, 0.0, bevel=0.0); bpy.context.view_layer.update()
TAM = 0.86 * cam.data.ortho_scale * 9 / 16 / prueba.dimensions.x          # el título ocupa el 86 % del ancho del cuadro
bpy.data.objects.remove(prueba)
frente = texto('OctoMood', MODAK, TAM * 0.95, 0.03, offset=0.0, bevel=0.09); frente.location = (0, 0, ZT)
fondo = texto('OctoMood', MODAK, TAM * 0.95, 0.04, offset=0.06, bevel=0.09); fondo.location = (0, 0.2, ZT)
LF = a_letras(frente, CORAL); LB = a_letras(fondo, BLANCO)
for j, o in enumerate(LF):
    if j >= 4: o.data.materials[0] = AZUL                       # «Mood» en azul
LETRAS = []
for f in LF:                                                   # cada letra con su relieve blanco detrás (emparentado)
    b = min(LB, key=lambda b: (b.location.x - f.location.x) ** 2 + (b.location.z - f.location.z) ** 2)
    bpy.context.view_layer.update(); b.parent = f; b.matrix_parent_inverse = f.matrix_world.inverted()   # se queda detrás
    LETRAS.append((f, f.location.copy()))
# si alguna letra se partió en dos piezas (no debería en «OctoMood»), se avisa
if len(LF) != 8: print('AVISO: letras separadas =', len(LF))

def subtitulo(body, size, z):
    """Letras amarillas redondas con un borde azul profundo detrás (para que el amarillo se lea sobre blanco)."""
    o = texto(body, BAGEL, size, 0.01, offset=-0.035, bevel=0.04); o.data.materials.append(AMARILLO); o.location = (0, -0.1, z)
    b = texto(body, BAGEL, size, 0.02, offset=0.0, bevel=0.04); b.data.materials.append(BORDE); b.location = (0, 0.0, z)
    bpy.context.view_layer.update(); b.parent = o; b.matrix_parent_inverse = o.matrix_world.inverted(); return o
sub1 = subtitulo(EPISODIO, 0.66, -0.35); sub2 = subtitulo(NOMBRE, 0.5, -1.08)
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
        for c in o.children: c.hide_render = o.hide_render
        k = mix(0.85, 1.0, ease(t)); o.scale = (k, k, k)

os.makedirs(OUTD, exist_ok=True)
for i in range(N):
    out = os.path.join(OUTD, f'f_{i:04d}.png')
    if (ONLY is None or i in ONLY) and not os.path.exists(out):
        escena(i); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('LISTO', i, flush=True)
json.dump(dict(fps=FPS, total=N, planos=[dict(plano=1, inicio=0, n=N, nombre='Cabecera')], textos={}),
          open(os.path.join(OUTD, 'indice.json'), 'w'), ensure_ascii=False, indent=1)
print('TOTAL', N)

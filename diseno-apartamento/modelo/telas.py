"""Simulación de telas en Blender: tendido de la cama y almohadas.

uso: python telas.py -- tendido tela_tendido.npz   (o «almohada»). Solo hace falta para cambiar los pliegues: los .npz ya vienen listos."""
import sys, numpy as np, bpy, math, time
from mathutils import Vector
que = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else (sys.argv[1] if len(sys.argv) > 1 else 'todo')
SAL = sys.argv[-1]


def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 24
    bpy.context.scene.gravity = (0, 0, -9.81)


def obj(nombre, v, f):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(p) for p in v], [], [tuple(int(i) for i in t) for t in f])
    me.update()
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def caja_col(x0, x1, y0, y1, z0, z1, fric=8.0, seg=6, r=0.04):
    # caja redondeada para colisión
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object
    o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('b', 'BEVEL')
    b.width = r
    b.segments = seg
    bpy.ops.object.modifier_apply(modifier='b')
    o.modifiers.new('c', 'COLLISION')
    o.collision.thickness_outer = 0.006
    o.collision.cloth_friction = fric
    return o


def rej(nx, ny, w, h, zf):
    v, f = [], []
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = (i / nx - .5) * w, (j / ny - .5) * h
            v.append((x, y, zf(x, y)))
    k = lambda i, j: i * (ny + 1) + j
    for i in range(nx):
        for j in range(ny):
            f.append((k(i, j), k(i + 1, j), k(i + 1, j + 1), k(i, j + 1)))
    return np.array(v), f


def leer(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    v = np.array([o.matrix_world @ p.co for p in m.vertices])
    f = np.array([t.vertices[:] for t in m.loop_triangles])
    e.to_mesh_clear()
    return v, f


def simular(o, n):
    sc = bpy.context.scene
    sc.frame_start = 1
    sc.frame_end = n
    for md in o.modifiers:
        if md.type == 'CLOTH':
            md.point_cache.frame_end = n
    for i in range(1, n + 1):
        sc.frame_set(i)


out = {}
t0 = time.time()
if que in ('tendido', 'todo'):
    # Cama en coordenadas locales: x a lo ancho (-0.8..0.8), y hacia los pies (0 cabecera, 2.0 pies), z arriba
    limpiar()
    caja_col(-0.80, 0.80, 0.04, 2.00, 0.20, 0.50, seg=4, r=0.05)
    caja_col(-3, 3, -2, 4, -0.2, 0.0, seg=1, r=0.01)
    # sábana de una capa, un poco fruncida al empezar para que salgan pliegues, y girada como en la imagen
    rs = np.random.RandomState(4)
    ph = rs.rand(8) * 6.28
    W, H = 2.02, 1.86
    zf = lambda x, y: 0.62 + 0.035 * math.sin(7 * x + 5 * y + ph[0]) + 0.03 * math.sin(11 * x - 7 * y + ph[1]) + 0.02 * math.sin(17 * y + 6 * x + ph[2])
    v, f = rej(86, 80, W, H, zf)
    a = math.radians(13)
    ca, sa = math.cos(a), math.sin(a)
    x, y = v[:, 0] * 0.93, v[:, 1] * 0.95
    o = obj('tendido', np.stack([ca * x - sa * y - 0.02, sa * x + ca * y + 1.20, v[:, 2]], 1), f)
    # la tela en reposo es más grande que la posición inicial
    o.shape_key_add(name='Basis')
    k = o.shape_key_add(name='reposo')
    k.data.foreach_set('co', np.stack([ca * v[:, 0] - sa * v[:, 1], sa * v[:, 0] + ca * v[:, 1] + 1.2, np.full(len(v), 0.62)], 1).ravel())
    md = o.modifiers.new('tela', 'CLOTH')
    s = md.settings
    s.quality = 7
    s.mass = 0.5
    s.tension_stiffness = 14
    s.compression_stiffness = 14
    s.shear_stiffness = 6
    s.bending_stiffness = 1.6
    s.air_damping = 2.0
    s.rest_shape_key = k
    c = md.collision_settings
    c.distance_min = 0.008
    c.use_self_collision = True
    c.self_distance_min = 0.008
    c.collision_quality = 3
    simular(o, 70)
    v, f = leer(o)
    out['tendido_v'], out['tendido_f'] = v, f
    print('tendido', v.min(0), v.max(0), round(time.time() - t0, 1), 's')

if que in ('almohada', 'todo'):
    for nombre, L, presion, seed, npl in (('almohada', 0.62, 2.6, 1, 30), ('cojin', 0.45, 3.6, 5, 26)):
        limpiar()
        rs = np.random.RandomState(seed)
        n = npl
        v, f = [], []
        gi = {}
        def add(i, j, s):
            borde = i in (0, n) or j in (0, n)
            key = (i, j, 0 if borde else s)
            if key not in gi:
                x, y = (i / n - .5) * L, (j / n - .5) * L
                # esquinas un poco redondeadas
                q = max(abs(x), abs(y)) / (L / 2)
                e = 1 - 0.035 * (abs(x * y) / (L * L / 4)) ** 2 * 1.2
                gi[key] = len(v)
                v.append((x * e, y * e, 0.4 + (0 if borde else s * 0.012) + 0.001 * rs.randn()))
            return gi[key]
        for i in range(n):
            for j in range(n):
                f.append((add(i, j, 1), add(i + 1, j, 1), add(i + 1, j + 1, 1), add(i, j + 1, 1)))
                f.append((add(i, j, -1), add(i, j + 1, -1), add(i + 1, j + 1, -1), add(i + 1, j, -1)))
        o = obj(nombre, v, f)
        md = o.modifiers.new('tela', 'CLOTH')
        s = md.settings
        s.quality = 8
        s.mass = 0.25
        s.tension_stiffness = 12
        s.compression_stiffness = 12
        s.shear_stiffness = 5
        s.bending_stiffness = 0.5
        s.use_pressure = True
        s.uniform_pressure_force = presion
        s.effector_weights.gravity = 0.0
        s.air_damping = 6
        md.collision_settings.use_collision = False
        simular(o, 45)
        v, f = leer(o)
        v -= v.mean(0)
        out[nombre + '_v'], out[nombre + '_f'] = v, f
        print(nombre, np.ptp(v, 0), round(time.time() - t0, 1), 's')

np.savez(SAL, **out)
print('listo', SAL)

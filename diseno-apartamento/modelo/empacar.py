"""Convierte la escena y la luz calculada en los archivos que lee el visor (web/datos y web/luz)."""
import base64
import json
import os
import pickle
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from shapely.geometry import box as shbox, Polygon
from shapely.ops import unary_union
from materiales import M as MATS, GRUPOS, albedo
import obra

AQUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(AQUI, '..', 'web')
TMP = os.environ.get('LUZ_TMP', '/tmp/luz_apto')

SONDAS = ['sala', 'cocina', 'hab', 'bano', 'balcon']
SONDA = {'sala': 0, 'cocina': 1, 'hab': 2, 'closet': 2, 'bano': 3, 'balcon': 4, 'ext': 4, 'muros': 0, 'lav': 0, 'abrigos': 0, 'corredor': 0}

# zonas donde se miden los lux (x0, x1, z0, z1), sin contar lo que ocupan los muebles altos
MEDIR = {
    'sala': [(0.05, 3.60, 2.65, 5.0)], 'comedor': [(0.50, 3.60, 0.05, 2.60)], 'cocina': [(3.75, 5.55, 0.68, 2.55)],
    'estudio': [(3.80, 5.0, 3.15, 4.15)], 'entrada': [(5.0, 6.15, 3.15, 4.15)], 'pasillo': [(2.70, 3.70, 5.0, 6.40)],
    'ropas': [(3.90, 4.20, 5.10, 5.95)], 'habitacion': [(-1.40, 1.75, 6.05, 9.0)], 'bano': [(2.75, 3.55, 6.70, 9.0)],
    'balcon': [(-2.5, -0.3, 0.2, 5.5)],
}


# ------------------------------------------------------------------ binario
class Bin:
    def __init__(self):
        self.b = []
        self.n = 0

    def enteros(self, a, nb):
        """Arreglo (n, comps) de enteros: diferencia con el anterior, zigzag y bytes separados."""
        a = np.atleast_2d(np.asarray(a, np.int64).T).T
        d = np.diff(a, axis=0, prepend=np.zeros((1, a.shape[1]), np.int64))
        z = np.where(d >= 0, 2 * d, -2 * d - 1)
        assert z.max(initial=0) < 1 << (8 * nb), (z.max(), nb)
        o = self.n
        for c in range(a.shape[1]):
            for k in range(nb):
                t = ((z[:, c] >> (8 * k)) & 255).astype(np.uint8).tobytes()
                self.b.append(t)
                self.n += len(t)
        return [o, len(a), a.shape[1], nb]

    def crudo(self, a):
        t = np.ascontiguousarray(a).tobytes()
        o = self.n
        self.b.append(t)
        self.n += len(t)
        return [o, len(t)]

    def texto(self):
        c = zlib.compressobj(9, zlib.DEFLATED, -15)
        z = c.compress(b''.join(self.b)) + c.flush()
        return base64.b64encode(z).decode(), len(z)


def octa11(n):
    n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-9)
    p = n[:, :2].copy()
    m = n[:, 2] < 0
    q = (1 - np.abs(p[:, ::-1])) * np.where(p >= 0, 1, -1)
    p[m] = q[m]
    return np.round(p * 1023).astype(int)


# ------------------------------------------------------------------ geometría
def geometria(S, sal, tam):
    ids = list(S.nodos)
    its = list(S.items)
    grupos = {}
    for i, p in enumerate(S.piezas):
        clave = (p['mat'], SONDA[p['hab']], p['zona'] if p['zona'] in ('cielo', 'corredor', 'lux', 'losa') else '')
        grupos.setdefault(clave, []).append(i)
    B = Bin()
    P = np.concatenate([o['v'] for o in sal])
    lo, hi = P.min(0) - .001, P.max(0) + .001
    esc = 65535 / (hi - lo)
    G, Z = [], []
    for clave in sorted(grupos):
        mat, so, zo = clave
        ps = sorted(grupos[clave], key=lambda i: (ids.index(S.piezas[i]['nodo']) if S.piezas[i]['nodo'] else -1, S.piezas[i]['item'] or '', i))
        v, n, uv, lm, c, nd, f = [], [], [], [], [], [], []
        nv = ni = 0
        for i in ps:
            p, o = S.piezas[i], sal[i]
            k = ids.index(p['nodo']) + 1 if p['nodo'] else 0
            v.append(o['v']); n.append(o['n']); uv.append(o['uv']); lm.append(o['lm'])
            c.append(np.round(np.clip(o['c'], 0, 1) * 255).astype(int)); nd.append(np.full(len(o['v']), k))
            f.append(o['f'] + nv)
            a, b = o['v'].min(0), o['v'].max(0)
            Z.append([len(G), ni, len(o['f']), k, its.index(p['item']) + 1 if p['item'] else 0, p['cfg'], *np.round(a, 3).tolist(), *np.round(b, 3).tolist()])
            nv += len(o['v'])
            ni += len(o['f'])
        v, n, uv, lm, c, nd, f = (np.concatenate(x) for x in (v, n, uv, lm, c, nd, f))
        m = MATS[mat]
        g = dict(m=mat, s=so, z=zo, nv=nv, nt=ni)
        g['v'] = B.enteros(np.round((v - lo) * esc), 3)
        g['n'] = B.enteros(octa11(n), 2)
        if 'esc' in m:
            if m.get('unico'):
                uv = uv - np.floor(uv.min(0) + 1e-6)
            u0 = uv.min(0)
            r = max((uv - u0).max(), 1e-3)
            g['u'] = B.enteros(np.round((uv - u0) / r * 65535), 3)
            g['ur'] = [float(np.round(u0[0], 5)), float(np.round(u0[1], 5)), float(np.round(r, 6))]
        g['l'] = B.enteros(np.round(np.clip(lm, 0, tam - .04) * 32), 3)
        g['c'] = B.enteros(c, 2) if len(np.unique(c, axis=0)) > 1 else c[0].tolist()
        if nd.any():
            g['k'] = B.enteros(nd, 1)
        g['f'] = B.enteros(f.ravel(), 3)
        G.append(g)
    return B, G, Z, lo, hi, ids, its


# ------------------------------------------------------------------ láminas de luz
def codigo(m):
    """Escala por bloque en pasos de 1/8 de paso de luz."""
    k = np.ceil((np.log2(np.maximum(m, 1e-6)) + 20) * 8 - 1e-6)
    return np.clip(k, 0, 255).astype(np.uint8)


def tabla(a, p, c):
    """Tabla de cuantización JPEG: fina en lo suave (para que no salgan manchas) y sin pasarse en el detalle (para que no salgan ecos en los bordes)."""
    u, v = np.mgrid[0:8, 0:8]
    return np.clip(np.round(a + p * (u + v)), 1, c).astype(int).ravel().tolist()


def lamina(a, aq, q, piso=0):
    """a: imagen lineal (H,W,3). Escala por bloques + raíz cúbica + JPEG con las tablas q = (brillo, color).

    La escala va por bloques de 4 px, pero los cuatro de un bloque JPEG de 8 comparten la misma cuando se parecen: solo
    se separan donde se juntan una superficie clara y una oscura, que es donde salían manchas.
    """
    H, W = a.shape[:2]
    a = np.maximum(a, 0)
    m = np.maximum(a.reshape(H // 4, 4, W // 4, 4, 3).max((1, 3, 4)), 1e-9).reshape(H // 8, 2, W // 8, 2)
    alto, bajo = m.max((1, 3), keepdims=True), m.min((1, 3), keepdims=True)
    k = codigo(np.where(alto < 3 * bajo, alto, m).reshape(H // 4, W // 4))
    s = np.exp2(k / 8.0 - 20)
    e = np.repeat(np.repeat(s, 4, 0), 4, 1)[..., None]
    im = np.maximum(np.round(np.cbrt(np.clip(a / e, 0, 1)) * 255), piso).astype(np.uint8)
    Image.fromarray(im).save(aq, subsampling=0, optimize=True, qtables=[tabla(*t) for t in q])
    r = (np.asarray(Image.open(aq)).astype(np.float32) / 255) ** 3 * e
    return k, os.path.getsize(aq), r


def lee(nom):
    with open(os.path.join(TMP, nom + '.f32'), 'rb') as f:
        w, h, c = np.fromfile(f, np.int32, 3)
    return np.memmap(os.path.join(TMP, nom + '.f32'), np.float32, 'r', offset=12, shape=(h, w, c))


def referencia(nom):
    """Promedio de los canales de un mapa. Los canales se guardan divididos por ella: así la compresión no mezcla superficies claras y oscuras."""
    a = lee(nom)
    r = np.array(a).reshape(a.shape[0], a.shape[1], -1, 3).mean(2)
    return np.maximum(np.maximum(r, r.mean(-1, keepdims=True) * .05), 1e-7)


def _ref(nom):
    k, t, r = lamina(referencia(nom), os.path.join(WEB, 'luz', nom + '_ref.jpg'), ((2, 0, 9), (2, 0, 9)) if nom == 'sol' else ((3, 0, 9), (3, 0, 9)), 8)
    np.save(os.path.join(TMP, nom + '_ref.npy'), np.maximum(r, 1e-7).astype(np.float32))      # la que verá el visor, ya comprimida
    return k, t


def _cielo(k):
    return lamina(np.array(lee('cielo')[..., 3 * k:3 * k + 3]) / np.load(os.path.join(TMP, 'cielo_ref.npy')), os.path.join(WEB, 'luz', f'cielo{k}.jpg'), ((5, .9, 13), (4, 1.4, 17)))[:2]


def _abierto(_):
    return lamina(np.array(lee('abierto')), os.path.join(WEB, 'luz', 'abierto.jpg'), ((4.5, .9, 13), (4, 1.2, 16)))[:2]


def _lamparas(_):
    a, R = lee('lamparas'), np.load(os.path.join(TMP, 'lamparas_ref.npy'))
    n = a.shape[0]
    g = np.zeros((3 * n, 3 * n, 3), np.float32)
    for i in range(a.shape[2] // 3):
        g[i // 3 * n:(i // 3 + 1) * n, i % 3 * n:(i % 3 + 1) * n] = a[..., 3 * i:3 * i + 3] / R
    return lamina(g, os.path.join(WEB, 'luz', 'lamparas.jpg'), ((6, .9, 14), (5, 1.5, 20)))[:2]


def _sol(h):
    a, R = lee('sol'), np.load(os.path.join(TMP, 'sol_ref.npy'))
    n = a.shape[0]
    g = np.zeros((4 * n, 4 * n, 3), np.float32)
    for i in range(16):
        k = h * 16 + i
        if k < a.shape[2] // 3:
            g[i // 4 * n:(i // 4 + 1) * n, i % 4 * n:(i % 4 + 1) * n] = a[..., 3 * k:3 * k + 3] / R
    return lamina(g, os.path.join(WEB, 'luz', f'sol{h}.jpg'), ((4, .9, 12), (2.5, 1, 11)))[:2]


def _tarea(t):
    return {'cielo': _cielo, 'abierto': _abierto, 'lamparas': _lamparas, 'sol': _sol, 'ref': _ref}[t[0]](t[1])


# ------------------------------------------------------------------ promedios por cuarto
def bil(a, uv, n):
    """Muestra bilineal; uv en texeles del mapa de 2048."""
    W = a.shape[1]
    p = uv * W / n - .5
    x = np.clip(np.floor(p).astype(int), 0, W - 2)
    f = np.clip(p - x, 0, 1)
    X, Y = x[:, 0], x[:, 1]
    fx, fy = f[:, :1], f[:, 1:]
    return (a[Y, X] * (1 - fx) + a[Y, X + 1] * fx) * (1 - fy) + (a[Y + 1, X] * (1 - fx) + a[Y + 1, X + 1] * fx) * fy


def promedios(S, sal, tam):
    pts = {k: [] for k in MEDIR}
    for p, o in zip(S.piezas, sal):
        if p['mat'] != 'lux':
            continue
        v, l = o['v'][:, [0, 2]], o['lm']
        for t in o['f']:
            a, b, c = v[t]
            D = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(D) < 1e-9:
                continue
            for k, rs in MEDIR.items():
                for x0, x1, z0, z1 in rs:
                    g = np.stack(np.meshgrid(np.arange(x0, x1, .08), np.arange(z0, z1, .08)), -1).reshape(-1, 2) + .013
                    w1 = ((g[:, 0] - a[0]) * (c[1] - a[1]) - (g[:, 1] - a[1]) * (c[0] - a[0])) / D
                    w2 = ((b[0] - a[0]) * (g[:, 1] - a[1]) - (b[1] - a[1]) * (g[:, 0] - a[0])) / D
                    q = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1)
                    if q.any():
                        pts[k].append(l[t[0]] * (1 - w1 - w2)[q, None] + l[t[1]] * w1[q, None] + l[t[2]] * w2[q, None])
    T = {}
    for k in pts:
        uv = np.concatenate(pts[k])
        T[k] = {n: np.asarray(bil(lee(n), uv, tam).mean(0), float) for n in ('cielo', 'abierto', 'lamparas', 'sol', 'directo')}
        T[k]['n'] = len(uv)
    return T


# ------------------------------------------------------------------ por dónde se puede caminar
def camino(S, paso=.05, radio=.15):
    x0, z0, x1, z1 = -2.70, -.05, 6.25, 9.15
    W, H = round((x1 - x0) / paso), round((z1 - z0) / paso)
    g = np.zeros((H, W), bool)
    libres = {'puerta_balcon'}
    for p in S.piezas:
        if p['mat'] in ('lux', 'cielo') or p['nodo'] in libres or p['zona'] in ('cielo', 'corredor', 'losa'):
            continue
        n = p['nodo']
        if n and not n.startswith('puerta'):
            pass
        m = p['m']
        X = S.pose(n, S.nodos[n]['ini']) if n else np.eye(4)
        v = m.v @ X[:3, :3].T + X[:3, 3]
        t = v[m.f]
        k = (t[..., 1].max(1) > .09) & (t[..., 1].min(1) < 1.9)
        t = t[k]
        if not len(t):
            continue
        # subdividir hasta que quepa en media celda
        while len(t):
            q = [t.reshape(-1, 3), t.mean(1)]
            q = np.concatenate(q)
            q = q[(q[:, 1] > .09) & (q[:, 1] < 1.9)]
            i, j = ((q[:, 2] - z0) / paso).astype(int), ((q[:, 0] - x0) / paso).astype(int)
            s = (i >= 0) & (i < H) & (j >= 0) & (j < W)
            g[i[s], j[s]] = True
            e = np.stack([np.linalg.norm(t[:, (a + 1) % 3][:, [0, 2]] - t[:, a][:, [0, 2]], axis=1) for a in range(3)], 1)
            t = t[e.max(1) > paso * .6]
            if not len(t):
                break
            a, b, c = t[:, 0], t[:, 1], t[:, 2]
            d, e_, f = (a + b) / 2, (b + c) / 2, (c + a) / 2
            t = np.concatenate([np.stack(x, 1) for x in ((a, d, f), (d, b, e_), (f, e_, c), (d, e_, f))])
            k = (t[..., 1].max(1) > .09) & (t[..., 1].min(1) < 1.9)
            t = t[k]
    from scipy.ndimage import distance_transform_edt, label
    d = distance_transform_edt(~g) * paso
    # fuera del apartamento
    yy, xx = np.mgrid[0:H, 0:W]
    X, Z = x0 + (xx + .5) * paso, z0 + (yy + .5) * paso
    adentro = np.zeros((H, W), bool)
    for k, rs in obra.CUARTOS.items():
        if k in ('closet', 'abrigos', 'lav'):
            continue
        for r in rs:
            adentro |= (X > r[0]) & (X < r[1]) & (Z > r[2]) & (Z < r[3])
    ok = (d > radio) & adentro & (X < 6.12)
    lab, n = label(ok)
    c = lab[int((3.4 - z0) / paso), int((3.3 - x0) / paso)]
    ok = lab == c
    return dict(x0=x0, z0=z0, paso=paso, w=W, h=H, bits=base64.b64encode(np.packbits(ok)).decode()), ok


def principal():
    os.makedirs(os.path.join(WEB, 'datos'), exist_ok=True)
    os.makedirs(os.path.join(WEB, 'luz'), exist_ok=True)
    d = pickle.load(open(os.path.join(TMP, 'geo.pkl'), 'rb'))
    S, sal = d['S'], d['sal']
    from atlas import TAM
    solo = sys.argv[1:]
    if not solo or 'luz' in solo:
        ts = [('cielo', 0), ('cielo', 1), ('cielo', 2), ('abierto', 0), ('lamparas', 0)] + [('sol', h) for h in range(4)]
        rf = [('ref', n) for n in ('cielo', 'lamparas', 'sol')]
        with ProcessPoolExecutor(4) as ex:
            r = list(ex.map(_tarea, rf))
            r += list(ex.map(_tarea, ts))
        ts = rf + ts
        E = Bin()
        esc = {}
        for (n, k), (cod, tm) in zip(ts, r):
            esc[f'{n}{k}' if n in ('cielo', 'sol') else k + '_ref' if n == 'ref' else n] = E.enteros(cod.astype(int), 2)
            print(f'  {n} {k}: {tm / 1024:.0f} KB')
        t, z = E.texto()
        json.dump(dict(tablas=esc, datos=t), open(os.path.join(WEB, 'luz', 'escalas.json'), 'w'), separators=(',', ':'))
        print(f'  escalas: {z / 1024:.0f} KB')
    if not solo or 'geo' in solo:
        B, G, Z, lo, hi, ids, its = geometria(S, sal, TAM)
        T = promedios(S, sal, TAM)
        nav, ok = camino(S)
        t, z = B.texto()
        mu = unary_union([shbox(b[0], b[2], b[1], b[3]) for b in obra.SOL if len(b) == 4])
        van = unary_union([shbox(h[0], h[2], h[1], h[3]) for h in obra.HUE])
        r3 = lambda q: [round(float(x), 3) for x in q]
        anillos = lambda g: [[r3(c) for c in a.coords[:-1]] for p in (g.geoms if hasattr(g, 'geoms') else [g]) for a in (p.exterior, *p.interiors)]
        # losa de cubierta: solo da sombra (evita que el sol se cuele por la junta entre muro y techo)
        planta = unary_union([shbox(b[0], b[2], b[1], b[3]) for b in obra.SOL] + [shbox(r[0], r[2], r[1], r[3]) for k, rs in obra.CUARTOS.items() if k != 'balcon' for r in rs])
        cub = planta.intersection(unary_union([shbox(-.2, -.2, 6.37, 5.6), shbox(-2.15, 5.6, 6.37, 9.49)]))
        cub = Polygon(max(cub.geoms, key=lambda g: g.area).exterior if hasattr(cub, 'geoms') else cub.exterior).simplify(1e-6)
        J = dict(
            techo=[r3(c) for c in cub.exterior.coords[:-1]],
            lo=lo.tolist(), hi=hi.tolist(), tam=TAM, grupos=G, piezas=Z,
            nodos=[dict((k, ([round(x, 5) for x in v] if isinstance(v, list) and v and not isinstance(v[0], str) else v)) for k, v in S.nodos[i].items() if v not in (None, False)) for i in ids],
            choques=S.choques,
            items=[{k: v for k, v in S.items[i].items() if k != 'n'} for i in its],
            luces=[dict(l, pos=r3(l['pos']), **({'fin': r3(l['fin'])} if 'fin' in l else {})) for l in S.luces],
            grupos_luz=d['GRUPOS'], sondas=SONDAS, AZ=d['AZ'], EL=d['EL'],
            materiales={k: v for k, v in MATS.items() if any(g['m'] == k for g in G)},
            albedo={k: [round(float(x), 4) for x in albedo(k)] for k in MATS},
            tomas=d['TOMAS'], muros=anillos(mu), vanos=anillos(van), cuartos={k: [list(r) for r in v] for k, v in obra.CUARTOS.items()}, medir=MEDIR,
            luz={k: {n: [float(f'{x:.4g}') for x in v] if n != 'n' else v for n, v in q.items()} for k, q in T.items()},
            nav=nav, datos=t)
        json.dump(J, open(os.path.join(WEB, 'datos', 'apartamento.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
        print(f"  geometría: {z / 1024:.0f} KB comprimida, {len(G)} grupos, json {os.path.getsize(os.path.join(WEB, 'datos', 'apartamento.json')) / 1024:.0f} KB; celdas para caminar {int(ok.sum())}")
        for k, q in T.items():
            print(f"  {k:11s} n={q['n']:5d} cielo(G) {q['cielo'][[1, 4, 7]].round(4)} lámparas {q['lamparas'][1::3].round(0)} sol máx {q['sol'][1::3].max():.4f} directo máx {q['directo'].max():.3f}")
        return ok
    return None


def pesos():
    """Lista de archivos con su peso, para que la barra de carga avance de verdad."""
    d = {}
    for c in ('datos', 'luz', 'tex'):
        for n in sorted(os.listdir(os.path.join(WEB, c))):
            if n != 'pesos.json':
                d[f'{c}/{n}'] = os.path.getsize(os.path.join(WEB, c, n))
    json.dump(d, open(os.path.join(WEB, 'datos', 'pesos.json'), 'w'), separators=(',', ':'))
    print(f'  pesos: {len(d)} archivos, {sum(d.values()) / 1e6:.1f} MB')


if __name__ == '__main__':
    principal()
    pesos()

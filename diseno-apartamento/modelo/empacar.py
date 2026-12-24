"""Convierte la escena y la luz calculada en los archivos que lee el visor (web/datos y web/luz)."""
import base64
import json
import os
import pickle
import subprocess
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

# dónde se toman los reflejos de cada espacio: punto y caja del cuarto
SONDAS = {
    'sala': ((2.9, 1.45, 3.75), (0, 0, 0), (6.3, 2.9, 7.8)), 'cocina': ((7.4, 1.5, 1.32), (0, 0, 0), (10.4, 2.6, 4.6)),
    'estudio': ((7.85, 1.5, 5.05), (6.4, 0, 4.6), (8.55, 2.6, 7.8)), 'entrada': ((9.45, 1.5, 5.3), (8.67, 0, 0), (10.4, 2.6, 7.11)),
    'pasillo': ((5.06, 1.45, 8.9), (4.472, 0, 7.8), (5.65, 2.6, 10.28)), 'hab': ((2.35, 1.45, 9.9), (-2.0, 0, 8.0), (3.7, 2.9, 12.5)),
    'bano': ((1.0, 1.45, 13.9), (-2.0, 0, 12.62), (3.6, 2.6, 15.5)), 'social': ((5.2, 1.5, 11.1), (4.472, 0, 10.4), (6.2, 2.6, 12.5)),
    'lav': ((6.3, 1.45, 9.2), (5.75, 0, 8.0), (7.6, 2.6, 10.28)), 'balcon': ((-1.7, 1.5, 3.6), None, None),
}
_n = list(SONDAS)
SONDA = {**{k: i for i, k in enumerate(_n)}, 'closet': _n.index('hab'), 'abrigos': _n.index('entrada'), 'corredor': _n.index('entrada'), 'ext': _n.index('balcon'), 'muros': 0}

# zonas donde se miden los lux (x0, x1, z0, z1), sin contar lo que ocupan los muebles altos
MEDIR = {
    'sala': [(.3, 5.6, 4.0, 7.2)], 'comedor': [(.3, 5.4, .6, 3.4)], 'cocina': [(6.0, 9.7, .7, 3.4)], 'estudio': [(6.5, 8.5, 4.7, 7.4)],
    'entrada': [(8.75, 10.3, 3.8, 7.0)], 'pasillo': [(4.55, 5.55, 7.9, 10.2)], 'habitacion': [(-1.7, 3.6, 8.6, 12.0)], 'bano': [(-1.8, 3.4, 12.8, 15.0)],
    'social': [(4.6, 6.0, 10.5, 12.4)], 'ropas': [(5.85, 6.85, 8.2, 10.0)], 'balcon': [(-2.6, -.4, .3, 7.4)],
}
CLARO = lambda m: m.startswith('vidrio') or m == 'velo'      # deja ver lo que hay detrás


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
        if p['zona'] == 'solo_luz':
            continue
        clave = (p['mat'], SONDA[p['hab']], p['zona'] if p['zona'] in ('cielo', 'corredor', 'lux', 'losa', 'piso', 'muros') else '')
        grupos.setdefault(clave, []).append(i)
    B = Bin()
    P = np.concatenate([o['v'] for o in sal])
    lo, hi = P.min(0) - .001, P.max(0) + .001
    esc = 65535 / (hi - lo)
    G, Z, orden = [], [], []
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
            orden.append(i)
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
        g['l'] = B.enteros(np.minimum(np.round(np.clip(lm, 0, tam) / tam * 65536), 65535), 3)
        g['c'] = B.enteros(c, 2) if len(np.unique(c, axis=0)) > 1 else c[0].tolist()
        if nd.any():
            g['k'] = B.enteros(nd, 1)
        g['f'] = B.enteros(f.ravel(), 3)
        G.append(g)
    return B, G, Z, lo, hi, ids, its, orden


# ------------------------------------------------------------------ láminas de luz
def codigo(m):
    """Escala por bloque en pasos de 1/8 de paso de luz."""
    k = np.ceil((np.log2(np.maximum(m, 1e-6)) + 20) * 8 - 1e-6)
    return np.clip(k, 0, 255).astype(np.uint8)


def tabla(a, p, c):
    """Tabla de cuantización JPEG: fina en lo suave (para que no salgan manchas) y sin pasarse en el detalle (para que no salgan ecos en los bordes)."""
    u, v = np.mgrid[0:8, 0:8]
    return np.clip(np.round(a + p * (u + v)), 1, c).astype(int).ravel().tolist()


def _escala(a):
    H, W, n = a.shape
    m = np.maximum(a.reshape(H // 4, 4, W // 4, 4, n).max((1, 3, 4)), 1e-9).reshape(H // 8, 2, W // 8, 2)
    alto, bajo = m.max((1, 3), keepdims=True), m.min((1, 3), keepdims=True)
    k = codigo(np.where(alto < 3 * bajo, alto, m).reshape(H // 4, W // 4))
    s = np.exp2(k / 8.0 - 20)
    return k, np.repeat(np.repeat(s, 4, 0), 4, 1)[..., None]


def lamina(a, aq, q, piso=0, suelta=False):
    """a: imagen lineal (H,W,3). Escala por bloques + raíz cúbica + JPEG con las tablas q = (brillo, color).

    La escala va por bloques de 4 px, pero los cuatro de un bloque JPEG de 8 comparten la misma cuando se parecen: solo
    se separan donde se juntan una superficie clara y una oscura, que es donde salían manchas.
    """
    H, W = a.shape[:2]
    a = np.maximum(a, 0)
    if suelta:      # tres láminas distintas en los canales de una imagen: cada una con su escala
        ks = []
        im = np.zeros((H, W, 3), np.uint8)
        for c in range(3):
            k, e = _escala(a[..., c:c + 1])
            ks.append(k)
            im[..., c] = np.round(np.cbrt(np.clip(a[..., c:c + 1] / e, 0, 1)) * 255)[..., 0]
        Image.fromarray(im).save(aq, subsampling=0, optimize=True, keep_rgb=True, qtables=[tabla(*q[0])] * 2)
        return np.stack(ks, -1).reshape(-1, 3), os.path.getsize(aq), None
    k, e = _escala(a)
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
    r = np.zeros((*a.shape[:2], 3), np.float32)
    for k in range(0, a.shape[2], 3):
        r += a[..., k:k + 3]
    r /= a.shape[2] // 3
    if nom == 'sol':
        r = np.stack([reduce(r[..., c], 512) for c in range(3)], -1)
    return np.maximum(np.maximum(r, r.mean(-1, keepdims=True) * .05), 1e-7)


def _ref(nom):
    k, t, r = lamina(referencia(nom), os.path.join(WEB, 'luz', nom + '_ref.jpg'), ((2, 0, 9), (2, 0, 9)) if nom == 'sol' else ((3, 0, 9), (3, 0, 9)), 8)
    np.save(os.path.join(TMP, nom + '_ref.npy'), np.maximum(r, 1e-7).astype(np.float32))      # la que verá el visor, ya comprimida
    return k, t


def _cielo(k):
    return lamina(np.array(lee('cielo')[..., 3 * k:3 * k + 3]) / np.load(os.path.join(TMP, 'cielo_ref.npy')), os.path.join(WEB, 'luz', f'cielo{k}.jpg'), ((5, .9, 13), (4, 1.4, 17)))[:2]


def _abierto(_):
    a = np.array(lee('abierto'))
    n = a.shape[0] // 2
    return lamina(a.reshape(n, 2, n, 2, 3).mean((1, 3)), os.path.join(WEB, 'luz', 'abierto.jpg'), ((4.5, .9, 13), (4, 1.2, 16)))[:2]


LUM = np.array([.2126, .7152, .0722], np.float32)


def _lamparas(h):
    """Tres grupos de lámparas por imagen: solo su brillo contra la referencia, que lleva el color de los rebotes."""
    a, R = lee('lamparas'), np.load(os.path.join(TMP, 'lamparas_ref.npy')) @ LUM
    n = a.shape[0]
    g = np.zeros((n, n, 3), np.float32)
    for c in range(3):
        k = 3 * h + c
        if k < a.shape[2] // 3:
            l = np.array(a[..., 3 * k:3 * k + 3]) @ LUM
            g[..., c] = np.where(l < .04, 0, l) / R
    return lamina(g, os.path.join(WEB, 'luz', f'lamparas{h}.jpg'), ((5, .9, 15),), suelta=True)[:2]


def reduce(a, n):
    """Promedio por área de una imagen cuadrada a n píxeles."""
    return np.asarray(Image.fromarray(a).resize((n, n), Image.BOX))


def _sol(h, n=512):
    a, R = lee('sol'), np.load(os.path.join(TMP, 'sol_ref.npy'))
    g = np.zeros((4 * n, 4 * n, 3), np.float32)
    for i in range(16):
        k = h * 16 + i
        if k < a.shape[2] // 3:
            g[i // 4 * n:(i // 4 + 1) * n, i % 4 * n:(i % 4 + 1) * n] = np.stack([reduce(np.array(a[..., 3 * k + c]), n) for c in range(3)], -1) / R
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
def camino(S, paso=.05, radio=.17, y0=.09, y1=1.9, libres=(), inicio=(5.2, 3.6), terraza=True):
    """Celdas por donde cabe alguien. Las puertas no estorban: el visor las abre al pasar."""
    x0, z0, x1, z1 = -3.35, -.05, 10.45, 15.60
    W, H = round((x1 - x0) / paso), round((z1 - z0) / paso)
    g = np.zeros((H, W), bool)
    for p in S.piezas:
        n = p['nodo']
        if p['mat'] in ('lux', 'cielo') or p['zona'] in ('cielo', 'corredor', 'losa', 'solo_luz') or (n and n.startswith('puerta')) or p['item'] in libres:
            continue
        X = S.pose(n, S.nodos[n]['ini']) if n else np.eye(4)
        v = p['m'].v @ X[:3, :3].T + X[:3, 3]
        t = v[p['m'].f]
        cabe = lambda t: t[(t[..., 1].max(1) > y0) & (t[..., 1].min(1) < y1)]
        t = cabe(t)
        while len(t):       # se parte cada triángulo hasta que quepa en media celda
            q = np.concatenate([t.reshape(-1, 3), t.mean(1)])
            q = q[(q[:, 1] > y0) & (q[:, 1] < y1)]
            a, b = ((q[:, 2] - z0) / paso).astype(int), ((q[:, 0] - x0) / paso).astype(int)
            k = (a >= 0) & (a < H) & (b >= 0) & (b < W)
            g[a[k], b[k]] = True
            e = np.stack([np.linalg.norm(t[:, (a + 1) % 3][:, [0, 2]] - t[:, a][:, [0, 2]], axis=1) for a in range(3)], 1)
            t = t[e.max(1) > paso * .6]
            if not len(t):
                break
            a, b, c = t[:, 0], t[:, 1], t[:, 2]
            d, e, f = (a + b) / 2, (b + c) / 2, (c + a) / 2
            t = cabe(np.concatenate([np.stack(x, 1) for x in ((a, d, f), (d, b, e), (f, e, c), (d, e, f))]))
    from scipy.ndimage import distance_transform_edt, label
    d = distance_transform_edt(~g) * paso
    yy, xx = np.mgrid[0:H, 0:W]
    X, Z = x0 + (xx + .5) * paso, z0 + (yy + .5) * paso
    adentro = np.zeros((H, W), bool)
    for k, rs in obra.CUARTOS.items():
        if k not in ('closet', 'abrigos'):
            for r in rs:
                adentro |= (X > r[0]) & (X < min(r[1], 10.32)) & (Z > r[2]) & (Z < r[3])
    # afuera, solo hasta la baranda; la franja junto a la fachada une la terraza con la sala por la puerta corrediza
    from shapely import contains_xy
    adentro &= (X > -.2) | (Z > 7.8) | (contains_xy(obra.TERRAZA.buffer(-.06).union(shbox(-.4, .1, -.2, 7.7)), X, Z) if terraza else False)
    ok = (d > radio) & adentro
    lab, n = label(ok)
    ok = lab == lab[int((inicio[1] - z0) / paso), int((inicio[0] - x0) / paso)]
    return dict(x0=x0, z0=z0, paso=paso, w=W, h=H, bits=base64.b64encode(np.packbits(ok)).decode()), ok


# ------------------------------------------------------------------ qué se ve desde cada sitio
def ocultas(S, orden, sitios, lado=.6, rayos=90000, porNodo=150000):
    """Por celda de 60 cm: piezas que se alcanzan a ver. Y por pieza guardada: qué puerta o cajón la deja ver."""
    ids = list(S.nodos)
    V, T, PT, NT, CL, M, B, o = [], [], [], [], [], [], [], 0
    for k, i in enumerate(orden):
        p = S.piezas[i]
        if p['mat'] == 'lux':
            continue
        m, n = p['m'], p['nodo']
        X = S.pose(n, S.nodos[n]['ini'] if n else 0)
        V.append(m.v @ X[:3, :3].T + X[:3, 3]); T.append(m.f + o); o += len(m.v)
        PT.append(np.full(len(m.f), k)); NT.append(np.full(len(m.f), ids.index(n) if n else -1)); CL.append(np.full(len(m.f), CLARO(p['mat'])))
    caja = {}
    for p in S.piezas:
        if p['nodo']:
            for t in (0.0, 1.0):
                X = S.pose(p['nodo'], t)
                v = p['m'].v @ X[:3, :3].T + X[:3, 3]
                a, b = caja.get(p['nodo'], (np.full(3, 9e9), np.full(3, -9e9)))
                caja[p['nodo']] = np.minimum(a, v.min(0)), np.maximum(b, v.max(0))
    rq = []
    for i in ids:
        n = S.nodos[i]
        M.append(S.pose(i, 0.0 if n['ini'] > .5 else 1.0) @ np.linalg.inv(S.pose(i, n['ini'])))
        r = [q for q in n.get('req') or [] if S.nodos[q]['ini'] < .5]
        rq.append(ids.index(r[0]) if r else -1)
        B.append(np.concatenate(caja.get(i, (np.zeros(3), np.zeros(3)))))
    x0, z0, x1, z1 = -3.6, -.3, 10.8, 15.9
    w, h = round((x1 - x0) / lado), round((z1 - z0) / lado)
    # sitios libres de cada celda: de pie, a la altura de los ojos sobre los muebles y a la altura de las mascotas
    lib = [[] for _ in range(w * h)]
    for (g, ok), y0, y1 in sitios:
        a, b = np.nonzero(ok)
        x, z = g['x0'] + (b + .5) * g['paso'], g['z0'] + (a + .5) * g['paso']
        for q, x, z in zip(((z - z0) / lado).astype(int) * w + ((x - x0) / lado).astype(int), x, z):
            lib[q].append((x, z, y0, y1))
    idx, cel, ini_, oo = np.full(w * h, -1), [], [0], []
    for q, l in enumerate(lib):
        if l:
            idx[q] = len(cel)
            cel.append(q)
            oo += l
            ini_.append(len(oo))
    V, T, PT, NT, CL = (np.concatenate(q) for q in (V, T, PT, NT, CL))
    a, b = os.path.join(TMP, 'oculta.bin'), os.path.join(TMP, 'oculta.sal')
    with open(a, 'wb') as f:
        np.array([len(V), len(T), len(orden), len(ids), len(cel)], 'i4').tofile(f)
        for q, t in ((V, 'f4'), (T, 'i4'), (PT, 'i4'), (NT, 'i4'), (CL, 'u1'), (np.array(M), 'f4'), (rq, 'i4'), (np.array(B), 'f4'), (ini_, 'i4'), (np.array(oo), 'f4')):
            np.ascontiguousarray(q).astype(t).tofile(f)
    ex, src = os.path.join(TMP, 'oculta'), os.path.join(AQUI, 'oculta.cpp')
    if not os.path.exists(ex) or os.path.getmtime(ex) < os.path.getmtime(src):
        subprocess.check_call(['g++', '-O3', '-march=native', '-ffast-math', '-std=c++17', '-fopenmp', '-o', ex, src, '-lembree4'])
    subprocess.check_call([ex, a, b, str(rayos), str(porNodo)])
    d = np.fromfile(b, np.uint8)
    by, n = (len(orden) + 8) // 8, len(orden)
    ve, ini, rev = d[:len(cel) * by].reshape(-1, by), d[len(cel) * by:len(cel) * by + n], d[len(cel) * by + n:].reshape(len(ids), n)
    quien = [None if ini[p] else [int(k) for k in np.flatnonzero(rev[:, p])] or [-1] for p in range(n)]
    print(f"  visibilidad: {len(cel)} celdas, {sum(q is not None for q in quien)} piezas guardadas, {sum(q == [-1] for q in quien)} que nunca se ven")
    # se guarda por columnas: una pieza se ve desde celdas vecinas, y así se comprime mucho mejor
    bits = np.unpackbits(ve, axis=1, bitorder='little')[:, :n + 1].T
    return dict(x0=x0, z0=z0, lado=lado, w=w, h=h, n=len(cel), por=(n + 1 + 7) // 8), idx, bits, quien


def principal():
    os.makedirs(os.path.join(WEB, 'datos'), exist_ok=True)
    os.makedirs(os.path.join(WEB, 'luz'), exist_ok=True)
    d = pickle.load(open(os.path.join(TMP, 'geo.pkl'), 'rb'))
    S, sal = d['S'], d['sal']
    from atlas import TAM
    solo = sys.argv[1:]
    nl = (len(GRUPOS) + 2) // 3
    if not solo or 'luz' in solo:
        ts = [('cielo', 0), ('cielo', 1), ('cielo', 2), ('abierto', 0)] + [('lamparas', h) for h in range(nl)] + [('sol', h) for h in range(4)]
        rf = [('ref', n) for n in ('cielo', 'lamparas', 'sol')]
        with ProcessPoolExecutor(3) as ex:
            r = list(ex.map(_tarea, rf))
            r += list(ex.map(_tarea, ts))
        ts = rf + ts
        E = Bin()
        esc = {}
        for (n, k), (cod, tm) in zip(ts, r):
            esc[k + '_ref' if n == 'ref' else n if n == 'abierto' else f'{n}{k}'] = E.enteros(cod.astype(int), 2)
            print(f'  {n} {k}: {tm / 1024:.0f} KB')
        t, z = E.texto()
        json.dump(dict(tablas=esc, datos=t), open(os.path.join(WEB, 'luz', 'escalas.json'), 'w'), separators=(',', ':'))
        print(f'  escalas: {z / 1024:.0f} KB, total {sum(os.path.getsize(os.path.join(WEB, "luz", f)) for f in os.listdir(os.path.join(WEB, "luz"))) / 1e6:.1f} MB')
    if not solo or 'geo' in solo:
        B, G, Z, lo, hi, ids, its, orden = geometria(S, sal, TAM)
        T = promedios(S, sal, TAM)
        nav, ok = camino(S)
        chico = {'tapete_sala', 'tapete_entrada', 'tapete_cama', 'tapete_hab', 'tapete_bano', 'tapete_tina', 'juguetes'}
        navm, okm = camino(S, radio=.13, y0=.045, y1=.40, libres=chico, terraza=False)      # perro y gato pasan por debajo de la mesa, pero no salen solos a la terraza
        celdas, idx, bits, quien = ocultas(S, orden, ((camino(S, radio=.09, y0=.96, y1=1.94), .98, 1.92), ((nav, ok), .3, 1.0), ((navm, okm), .15, .40)))
        celdas['idx'] = B.enteros(idx + 1, 2)
        celdas['bits'] = B.crudo(np.packbits(bits, axis=1))
        t, z = B.texto()
        mu = unary_union([shbox(b[0], b[2], b[1], b[3]) for b in obra.SOL if len(b) == 4])
        nichos = {tuple(n) for n in obra.NICHOS}
        van = unary_union([shbox(h[0], h[2], h[1], h[3]) for h in obra.HUE if tuple(h[:4]) not in nichos])
        r3 = lambda q: [round(float(x), 3) for x in q]
        anillos = lambda g: [[r3(c) for c in a.coords[:-1]] for p in (g.geoms if hasattr(g, 'geoms') else [g]) for a in (p.exterior, *p.interiors)]
        # losa de cubierta: solo da sombra (evita que el sol se cuele por la junta entre muro y techo)
        planta = unary_union([shbox(b[0], b[2], b[1], b[3]) for b in obra.SOL] + [shbox(r[0], r[2], r[1], r[3]) for k, rs in obra.CUARTOS.items() if k != 'balcon' for r in rs])
        cub = planta.intersection(unary_union([shbox(-.2, -.2, 10.6, 8.0), shbox(-2.2, 7.8, 10.6, 15.7)]))
        cub = Polygon(max(cub.geoms, key=lambda g: g.area).exterior if hasattr(cub, 'geoms') else cub.exterior).simplify(1e-6)
        # hueco de cada puerta: al caminar por ahí, se abre
        paso = {}
        for p in S.piezas:
            n = p['nodo']
            if n and n.startswith('puerta'):
                a, b = p['m'].v.min(0), p['m'].v.max(0)
                q = paso.setdefault(n, [99, -99, 99, -99])
                paso[n] = [min(q[0], a[0]), max(q[1], b[0]), min(q[2], a[2]), max(q[3], b[2])]
        J = dict(
            techo=[r3(c) for c in cub.exterior.coords[:-1]],
            lo=lo.tolist(), hi=hi.tolist(), tam=TAM, grupos=G, piezas=Z, guardadas={k: q for k, q in enumerate(quien) if q}, celdas=celdas,
            nodos=[dict((k, ([round(x, 5) for x in v] if isinstance(v, list) and v and not isinstance(v[0], str) else v)) for k, v in S.nodos[i].items() if v not in (None, False)) for i in ids],
            choques=S.choques,
            items=[{k: v for k, v in S.items[i].items() if k != 'n'} for i in its],
            luces=[dict(l, pos=r3(l['pos']), **({'fin': r3(l['fin'])} if 'fin' in l else {})) for l in S.luces],
            grupos_luz=d['GRUPOS'], sondas=list(SONDAS), sondas_geo=[[None if q is None else list(q) for q in v] for v in SONDAS.values()], AZ=d['AZ'], EL=d['EL'],
            materiales={k: v for k, v in MATS.items() if any(g['m'] == k for g in G)},
            albedo={k: [round(float(x), 4) for x in albedo(k)] for k in MATS},
            tomas=d['TOMAS'], muros=anillos(mu), vanos=anillos(van), pasos=[[k, *r3(v)] for k, v in paso.items()], borde=[r3(p) for p in obra.BORDE], ventanales=[r3((x, *f)) for x, f in ((-.10, obra.F1), (-2.10, obra.F2), (-2.10, obra.F3))],
            cuartos={k: [list(r) for r in v] for k, v in obra.CUARTOS.items()}, medir=MEDIR,
            luz={k: {n: [float(f'{x:.4g}') for x in v] if n != 'n' else v for n, v in q.items()} for k, q in T.items()},
            nav=nav, navm=navm, datos=t)
        json.dump(J, open(os.path.join(WEB, 'datos', 'apartamento.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
        print(f"  geometría: {z / 1024:.0f} KB comprimida, {len(G)} grupos, {len(Z)} piezas, json {os.path.getsize(os.path.join(WEB, 'datos', 'apartamento.json')) / 1024:.0f} KB; celdas para caminar {int(ok.sum())} y {int(okm.sum())}")
        for k, q in T.items():
            print(f"  {k:11s} n={q['n']:5d} cielo(G) {q['cielo'][[1, 4, 7]].round(4)} sol máx {q['sol'][1::3].max():.4f} directo máx {q['directo'].max():.3f} lámparas", {g: int(round(v)) for g, v in zip(GRUPOS, q['lamparas'][1::3]) if v >= 1})
        return ok, okm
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

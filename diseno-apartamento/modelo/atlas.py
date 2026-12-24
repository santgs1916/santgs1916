"""Reparte todas las superficies en un solo mapa de luz de TAM x TAM.

- caras planas: una pieza plana = una isla;
- biseles: toman la luz del borde de la cara vecina (no gastan espacio);
- superficies curvas: xatlas;
- objetos muy pequeños y hojas: una bola imaginaria (octaedro) por grupo.
"""
import hashlib
import os
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import xatlas
from geo import normal

TAM = 3072
ORILLA = 8                       # separación entre islas, en texeles
CACHE = os.environ.get('CACHE_ATLAS', '/tmp/cache_atlas')


def _grupos(f, clave):
    """Componentes conexas de triángulos (por vértice compartido) con la misma clave."""
    n = f.max() + 1
    # vértice virtual por (vértice, clave)
    u, inv = np.unique(np.stack([f.ravel(), np.repeat(clave, 3)], 1), axis=0, return_inverse=True)
    inv = inv.reshape(-1, 3)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    i = np.concatenate([inv[:, 0], inv[:, 1]])
    j = np.concatenate([inv[:, 1], inv[:, 2]])
    k, lab = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(len(u),) * 2), directed=False)
    return lab[inv[:, 0]]


def curvas(args):
    """Islas de una superficie curva con xatlas (con memoria en disco)."""
    v, n, f = args
    h = hashlib.sha1(v.tobytes() + n.tobytes() + f.tobytes()).hexdigest()
    p = os.path.join(CACHE, h + '.pkl')
    if os.path.exists(p):
        return pickle.load(open(p, 'rb'))
    at = xatlas.Atlas()
    # escala interna en cm para que los costos se comporten igual en piezas chicas
    at.add_mesh((v * 100).astype(np.float32), f.astype(np.uint32), n.astype(np.float32))
    c = xatlas.ChartOptions()
    c.max_cost = 5.0
    c.normal_deviation_weight = 1.6
    c.roundness_weight = .02
    c.straightness_weight = 4
    c.normal_seam_weight = 2
    c.max_iterations = 2
    k = xatlas.PackOptions()
    k.resolution = 0
    k.texels_per_unit = 1.0
    k.padding = 1
    k.rotate_charts = True
    at.generate(c, k)
    vm, idx, uv = at.get_mesh(0)
    # xatlas no garantiza escala exacta: se corrige por isla con el área real
    uv = uv * np.array([at.width, at.height])
    lab = _grupos(idx.astype(int), np.zeros(len(idx), int))
    r = (vm.astype(int), idx.astype(int), uv.astype(float), lab)
    os.makedirs(CACHE, exist_ok=True)
    pickle.dump(r, open(p + f'.{os.getpid()}', 'wb'))
    os.replace(p + f'.{os.getpid()}', p)
    return r


def clasificar(m):
    """0 = plana, 1 = bisel, 2 = curva."""
    a, b, c = (m.v[m.f[:, i]] for i in range(3))
    cr = np.cross(b - a, c - a)
    ar2 = np.linalg.norm(cr, axis=1)
    fn = cr / np.maximum(ar2, 1e-14)[:, None]
    d = np.einsum('tkj,tj->tk', m.n[m.f], fn)
    plana = (d > .9994).all(1)
    enplana = np.zeros(len(m.v), bool)
    enplana[m.f[plana]] = True
    lmax = np.max([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1)], axis=0)
    alt = ar2 / np.maximum(lmax, 1e-9)
    bisel = ~plana & enplana[m.f].all(1) & (alt < .013)
    t = np.where(plana, 0, np.where(bisel, 1, 2))
    # un cuerpo conexo es poliedro (cajas, frentes) o es curvo entero
    lab = _grupos(m.f, np.zeros(len(m.f), int))
    k = lab.max() + 1
    vl = np.zeros(len(m.v), int)
    vl[m.f.ravel()] = np.repeat(lab, 3)
    us = np.unique(m.f)
    tot = np.bincount(vl[us], minlength=k)
    enp = np.bincount(vl[us], enplana[us].astype(float), k)
    q = np.unique(np.c_[lab[plana], np.round(fn[plana] * 60).astype(int)], axis=0)
    nn = np.bincount(q[:, 0], minlength=k)
    curvo = (enp < .97 * tot) | (nn > 16)     # en un poliedro todo vértice toca una cara plana
    t = np.where(curvo[lab], 2, np.where((t == 2) & enplana[m.f].any(1), 1, t))
    # los biseles necesitan una cara plana vecina que siga siendo plana
    ok = np.zeros(len(m.v), bool)
    ok[m.f[t == 0]] = True
    t = np.where((t == 1) & ~ok[m.f].any(1), 2, t)
    return t, fn, ar2 / 2


def base_plana(n, v, f):
    """Ejes 2D de una cara plana; alineados a los ejes del mundo o a la arista más larga."""
    k = np.abs(n)
    if k.max() > .9999:
        a = int(k.argmax())
        o = [i for i in range(3) if i != a]
        return np.eye(3)[o[0]], np.eye(3)[o[1]]
    e = np.concatenate([v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 1]], v[f[:, 0]] - v[f[:, 2]]])
    l = np.linalg.norm(e, axis=1)
    u = e[l.argmax()] / l.max()
    return u, np.cross(n, u)


def octa(d):
    """Dirección -> cuadrado [0,1]²."""
    d = d / np.abs(d).sum(-1, keepdims=True)
    p = d[..., [0, 2]]
    q = (1 - np.abs(p[..., ::-1])) * np.where(p >= 0, 1, -1)
    return np.where(d[..., 1:2] < 0, q, p) * .5 + .5


def octa_inv(p):
    p = p * 2 - 1
    y = 1 - np.abs(p[..., 0]) - np.abs(p[..., 1])
    q = (1 - np.abs(p[..., ::-1])) * np.where(p >= 0, 1, -1)
    p = np.where(y[..., None] < 0, q, p)
    return normal(np.stack([p[..., 0], y, p[..., 1]], -1))


def sin_mapa(p):
    return p['mat'].startswith(('vidrio', 'led_', 'espejo', 'pantalla'))


def repartir(S, tam=TAM, orilla=ORILLA, verbose=True):
    """Devuelve lista por pieza: dict(v,n,uv,c,lm,f) con vértices ya separados por isla; y datos de las bolas."""
    t0 = time.time()
    islas = []       # (pieza, triángulos en índices de salida, uv2d metros)
    sal = []
    pend = []
    for ip, p in enumerate(S.piezas):
        m = p['m']
        if p['proxy'] or sin_mapa(p) or p['lm_de']:
            sal.append(dict(v=m.v, n=m.n, uv=m.uv, c=m.c, f=m.f, lm=None, isla=None))
            continue
        if p['uv2'] is not None:         # reparto dado por la pieza: una sola isla
            ar3 = np.linalg.norm(np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]]), axis=1).sum() / 2
            sal.append(dict(idx=[np.arange(len(m.v))], f=[m.f], uv2=[np.asarray(p['uv2'], float) * p['dens']], isla=[np.full(len(m.v), len(islas))], nv=len(m.v)))
            islas.append(dict(p=ip, f=m.f, area=ar3))
            continue
        t, fn, ar = clasificar(m)
        o = dict(idx=[], f=[], uv2=[], isla=[], nv=0)
        sal.append(o)
        o['tipo'] = t
        # planas
        pl = np.nonzero(t == 0)[0]
        base = {}
        if len(pl):
            q = np.round(fn[pl] * 200).astype(int)
            dd = np.round(np.einsum('ij,ij->i', m.v[m.f[pl, 0]], fn[pl]) * 2000).astype(int)
            _, cl = np.unique(np.c_[q, dd], axis=0, return_inverse=True)
            g = _grupos(m.f[pl], cl.ravel())
            for k in range(g.max() + 1):
                tr = pl[g == k]
                u, inv = np.unique(m.f[tr], return_inverse=True)
                n = fn[tr[0]]
                e1, e2 = base_plana(n, m.v, m.f[tr])
                uv2 = np.stack([m.v[u] @ e1, m.v[u] @ e2], 1) * p['dens']
                base[len(islas)] = (n, u, o['nv'], uv2)
                islas.append(dict(p=ip, f=inv.reshape(-1, 3) + o['nv'], area=ar[tr].sum(), lmid=p['lmid'], base=(e1, e2)))
                o['idx'].append(u)
                o['uv2'].append(uv2)
                o['f'].append(inv.reshape(-1, 3) + o['nv'])
                o['isla'].append(np.full(len(u), len(islas) - 1))
                o['nv'] += len(u)
        # biseles: copian la luz de la cara vecina de mayor prioridad
        bi = np.nonzero(t == 1)[0]
        if len(bi):
            due = [[] for _ in range(len(m.v))]
            for k, (n, u, of, uv2) in base.items():
                for a in u:
                    due[a].append(k)
            pr = {k: (round(n[1], 3) * 4 + round(abs(n[2]), 3) + .01 * n[0] + .001 * n[2]) for k, (n, *_r) in base.items()}
            nuevo = {}
            for tr in bi:
                vs = m.f[tr]
                cand = [k for a in vs for k in due[a]]
                k = max(cand, key=lambda q: (pr[q], -q))
                n, u, of, uv2 = base[k]
                fs = []
                for a in vs:
                    if (a, k) not in nuevo:
                        if k in due[a]:
                            nuevo[(a, k)] = of + int(np.searchsorted(u, a))
                        else:
                            j = int(np.argmin(((m.v[u] - m.v[a]) ** 2).sum(1)))
                            o['idx'].append(np.array([a]))
                            o['uv2'].append(uv2[j:j + 1])
                            o['isla'].append(np.array([k]))
                            nuevo[(a, k)] = o['nv']
                            o['nv'] += 1
                    fs.append(nuevo[(a, k)])
                o['f'].append(np.array([fs]))
        # curvas
        cu = np.nonzero(t == 2)[0]
        if len(cu):
            u, inv = np.unique(m.f[cu], return_inverse=True)
            pend.append((ip, u, (m.v[u], m.n[u], inv.reshape(-1, 3))))
    if verbose:
        print(f'  planas: {len(islas)} islas; curvas: {len(pend)} piezas, {sum(len(q[2][2]) for q in pend)} tri ({time.time() - t0:.1f}s)', flush=True)
    orden = np.argsort([-len(q[2][2]) for q in pend])
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(curvas, [pend[i][2] for i in orden], chunksize=1))
    for i, r in zip(orden, res):
        ip, u, (v, n, f0) = pend[i]
        vm, idx, uv, lab = r
        o = sal[ip]
        P = S.piezas[ip]['m'].v[u[vm]]
        for k in range(lab.max() + 1):
            fs = idx[lab == k]
            w, inv = np.unique(fs, return_inverse=True)
            inv = inv.reshape(-1, 3)
            a3 = np.linalg.norm(np.cross(P[w][inv[:, 1]] - P[w][inv[:, 0]], P[w][inv[:, 2]] - P[w][inv[:, 0]]), axis=1).sum()
            q = uv[w]
            d1, d2 = q[inv[:, 1]] - q[inv[:, 0]], q[inv[:, 2]] - q[inv[:, 0]]
            a2 = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum()
            uv2 = q * np.sqrt(a3 / max(a2, 1e-12)) * S.piezas[ip]['dens']
            islas.append(dict(p=ip, f=inv + o['nv'], area=a3 / 2))
            o['idx'].append(u[vm[w]])
            o['uv2'].append(uv2)
            o['f'].append(inv + o['nv'])
            o['isla'].append(np.full(len(w), len(islas) - 1))
            o['nv'] += len(w)
    for ip, o in enumerate(sal):
        if 'idx' not in o:
            continue
        m = S.piezas[ip]['m']
        i = np.concatenate(o['idx'])
        o.update(v=m.v[i], n=m.n[i], uv=m.uv[i], c=m.c[i], f=np.concatenate(o['f']), uv2=np.concatenate(o['uv2']), isla=np.concatenate(o['isla']))
    # bolas imaginarias
    usados = {p['proxy'] for p in S.piezas if p['proxy']} | {k for k in S.proxies if k.startswith('nulo')}
    bolas = [dict(S.proxies[k], lado=.10 * S.proxies[k]['tam'] ** .5) for k in sorted(usados)]
    # empaquetar
    area = np.zeros(len(islas))
    lims = []
    for k, q in enumerate(islas):
        o = sal[q['p']]
        w = o['uv2'][np.unique(q['f'])]
        lims.append((w.min(0), w.max(0)))
    lims = np.array(lims)
    if verbose:
        dim = lims[:, 1] - lims[:, 0]
        print(f"  {len(islas)} islas, {len(bolas)} bolas, área {sum(q['area'] for q in islas):.0f} m² real, rect {np.prod(dim, 1).sum():.0f} m² ponderado ({time.time() - t0:.1f}s)", flush=True)
    return sal, islas, bolas, lims


def _lib():
    import ctypes
    import subprocess
    aq = os.path.dirname(os.path.abspath(__file__))
    so = os.path.join(CACHE, 'empaque.so')
    os.makedirs(CACHE, exist_ok=True)
    src = os.path.join(aq, 'empaque.cpp')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        subprocess.check_call(['g++', '-O3', '-march=native', '-std=c++17', '-shared', '-fPIC', '-o', so, src])
    return ctypes.CDLL(so), ctypes


def empacar(sal, islas, bolas, lims, S, tam=TAM, orilla=ORILLA, verbose=True):
    """Busca la mayor resolución que cabe y escribe 'lm' (en texeles) en cada pieza y en cada bola."""
    lib, C = _lib()
    n, nb = len(islas), len(bolas)
    tof, tri, rect = [0], [], []
    for k, q in enumerate(islas):
        o = sal[q['p']]
        t = (o['uv2'][q['f']] - lims[k, 0]).astype(np.float32).reshape(-1, 6)
        tri.append(t)
        tof.append(tof[-1] + len(t))
        d = lims[k, 1] - lims[k, 0]
        a = np.abs((t[:, 2] - t[:, 0]) * (t[:, 5] - t[:, 1]) - (t[:, 3] - t[:, 1]) * (t[:, 4] - t[:, 0])).sum() / 2
        rect.append(a > .97 * d[0] * d[1])
    dim = np.r_[lims[:, 1] - lims[:, 0], np.ones((nb, 2))].astype(np.float32)
    fijo = np.r_[np.zeros(n, int), [b['lado_px'] for b in bolas]].astype(np.int32)
    tof = np.array(tof + [tof[-1]] * nb, np.int32)
    tri = np.concatenate(tri).astype(np.float32)
    rect = np.array(rect + [1] * nb, np.uint8)
    res = np.zeros((n + nb, 4), np.float32)
    rot = np.zeros(n + nb, np.uint8)
    P = lambda a, t: a.ctypes.data_as(C.POINTER(t))

    def prueba(tp):
        return lib.empacar(n + nb, P(tof, C.c_int), P(tri, C.c_float), P(dim, C.c_float), P(rect, C.c_uint8), C.c_float(tp), orilla, tam, P(res, C.c_float), P(rot, C.c_uint8), P(fijo, C.c_int))
    lo, hi = 20.0, 110.0
    t0 = time.time()
    while hi - lo > .6:
        md = (lo + hi) / 2
        if prueba(md) == 0:
            lo = md
        else:
            hi = md
    assert prueba(lo) == 0
    for o in sal:
        if o.get('idx') is not None:
            o['lm'] = np.zeros((len(o['v']), 2))
    for k, q in enumerate(islas):
        o = sal[q['p']]
        w = np.nonzero(o['isla'] == k)[0]
        uv = (o['uv2'][w] - lims[k, 0]) * res[k, 2:]
        if rot[k]:
            uv = uv[:, ::-1]
        o['lm'][w] = uv + res[k, :2] + .5
    for i, b in enumerate(bolas):
        b['x'], b['y'] = res[n + i, :2]
    # relieves finos: leen la luz del plano que tienen al frente
    plano = {q['lmid']: k for k, q in enumerate(islas) if q.get('lmid')}
    for p, o in zip(S.piezas, sal):
        if p['lm_de']:
            k = plano[p['lm_de']]
            e1, e2 = islas[k]['base']
            d = S.piezas[islas[k]['p']]['dens']
            uv = np.clip(np.stack([o['v'] @ e1, o['v'] @ e2], 1) * d, lims[k, 0], lims[k, 1])
            uv = (uv - lims[k, 0]) * res[k, 2:]
            o['lm'] = (uv[:, ::-1] if rot[k] else uv) + res[k, :2] + .5
    if verbose:
        print(f'  empaque: {lo:.1f} texeles/m con orilla {orilla} ({time.time() - t0:.1f}s)', flush=True)
    return lo


def armar(S, verbose=True):
    """Todo junto: islas + empaque + coordenadas de luz de los objetos con bola."""
    sal, islas, bolas, lims = repartir(S, verbose=verbose)
    for b in bolas:
        b['lado_px'] = int(np.clip(round(16 * b['tam'] / .5), 8, 24)) if b['id'] != 'nulo' else 4
    tp = empacar(sal, islas, bolas, lims, S, verbose=verbose)
    porid = {b['id']: b for b in bolas}
    for p, o in zip(S.piezas, sal):
        if o['lm'] is None:
            b = porid[p['proxy'] or 'nulo']
            if b['id'] == 'nulo':      # la bola más cercana del mismo cuarto
                c = o['v'].mean(0)
                b = min([q for q in bolas if q['id'].startswith(f"nulo_{p['hab']}_")] or [b], key=lambda q: ((c - q['c']) ** 2).sum())
            L = b['lado_px'] - 1
            o['lm'] = octa(o['n']) * L + np.array([b['x'], b['y']]) + .5
    return sal, islas, bolas, tp


if __name__ == '__main__':
    from apartamento import construir
    S = construir()
    t = time.time()
    sal, islas, bolas, tp = armar(S)
    print('vértices', sum(len(o['v']) for o in sal), 'triángulos', sum(len(o['f']) for o in sal), round(time.time() - t, 1), 's')

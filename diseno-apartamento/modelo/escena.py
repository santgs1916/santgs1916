"""Contenedor de la escena: piezas, partes móviles, luces y muros por celdas."""
from contextlib import contextmanager
import numpy as np
from shapely.geometry import Polygon, box as shbox
from shapely.ops import unary_union
import mapbox_earcut as ec
from geo import *

ALTO = 3.00


class Escena:
    def __init__(self):
        self.piezas = []
        self.nodos = {}
        self.proxies = {}
        self.luces = []
        self.items = {}
        self.choques = []
        self.rs = np.random.RandomState(7)
        self.R, self.o = np.eye(3), np.zeros(3)   # traslado del grupo que se está dibujando

    @contextmanager
    def en(self, dx=0, dy=0, dz=0, ang=0, piv=(0, 0, 0)):
        """Todo lo que se dibuje adentro se gira ang grados alrededor de piv y se corre (dx, dy, dz)."""
        antes = self.R, self.o
        r = rot('y', ang)
        p = np.asarray(piv, float)
        o = p - r @ p + np.array([dx, dy, dz], float)
        self.R, self.o = antes[0] @ r, antes[0] @ o + antes[1]
        try:
            yield self
        finally:
            self.R, self.o = antes

    def pt(self, p):
        return [float(t) for t in self.R @ np.asarray(p, float) + self.o]

    def vc(self, d):
        return [float(t) for t in self.R @ np.asarray(d, float)]

    # ---- partes móviles
    def giro(self, id, nombre, piv, eje, ang, hab, cfg=1, ini=0.0, quitar=False):
        """Puerta o tapa que gira. ang en grados al abrir por completo."""
        assert id not in self.nodos, id
        self.nodos[id] = dict(id=id, tipo='giro', nombre=nombre, piv=self.pt(piv), eje=self.vc(eje),
                              ang=float(ang), hab=hab, cfg=cfg, ini=ini, quitar=quitar)
        return id

    def desliza(self, id, nombre, dist, hab, cfg=1, ini=0.0, quitar=False):
        """Cajón o panel corredizo. dist = desplazamiento al abrir por completo."""
        assert id not in self.nodos, id
        self.nodos[id] = dict(id=id, tipo='desliza', nombre=nombre, dist=self.vc(dist), hab=hab, cfg=cfg,
                              ini=ini, quitar=quitar)
        return id

    def requiere(self, id, *otros):
        """Un cajón detrás de una puerta: solo abre si esa puerta está abierta."""
        self.nodos[id]['req'] = [o for o in otros]

    def choca(self, a, *otros):
        """Partes que se estorban: al abrir una se cierra la otra."""
        self.choques += [(a, o) for o in otros]

    def pose(self, id, t):
        """Matriz 4x4 del nodo en apertura t (0 cerrado, 1 abierto)."""
        M = np.eye(4)
        if id is None:
            return M
        n = self.nodos[id]
        if n['tipo'] == 'desliza':
            M[:3, 3] = np.array(n['dist']) * t
        else:
            R = rot(n['eje'], n['ang'] * t)
            p = np.array(n['piv'])
            M[:3, :3] = R
            M[:3, 3] = p - R @ p
        return M

    # ---- piezas
    def add(self, m, mat, nodo=None, hab='sala', cfg=0, dens=1.0, item=None, proxy=None, ocluye=True, uvo=None, zona=None, lm_de=None, lmid=None, uv2=None):
        """cfg=0: iluminación calculada con todo cerrado; cfg>0: con las partes de esa configuración abiertas.
        lm_de: toma la luz del plano con ese lmid (relieves finos). uv2: reparto propio en el mapa de luz, en metros."""
        if m is None or len(m.f) == 0:
            return
        if uvo is None:
            uvo = self.rs.rand(2) * 3.0
        m = m.copia().matriz(self.R, self.o)
        m.uv = m.uv + np.asarray(uvo)
        self.piezas.append(dict(m=m, mat=mat, nodo=nodo, hab=hab, cfg=cfg, dens=dens, item=item, proxy=proxy,
                                ocluye=ocluye, zona=zona, lm_de=lm_de, lmid=lmid, uv2=uv2))

    def panel_luz(self, id, mat, p0, du, dv, n, hab, cfg=0, dens=.8, color=None):
        """Plano que solo existe para calcular la luz: lo usan listones, acolchados y otros relieves finos (lm_de=id)."""
        m = plano(p0, du, dv, n=n)
        self.add(m if color is None else m.color(color), mat, hab=hab, cfg=cfg, dens=dens, ocluye=False, zona='solo_luz', lmid=id)
        return id

    def proxy(self, id, c, r, cfg=0, nodo=None, tam=0.5, ry=None):
        """Bola imaginaria que recoge la luz para objetos muy pequeños u hojas."""
        self.proxies[id] = dict(id=id, c=self.pt(c), r=float(r), ry=float(ry or r), cfg=cfg, nodo=nodo, tam=tam)
        return id

    def item(self, id, nombre, desc, hab):
        self.items[id] = dict(id=id, nombre=nombre, desc=desc, hab=hab, n=len(self.items) + 1)
        return id

    def luz(self, grupo, tipo, pos, **k):
        """tipo: disco, linea (pos a fin), esfera o rect (pos = esquina, lu y lv = lados). mira = hacia dónde alumbra."""
        mira = k.pop('mira', (0, 1, 0) if k.pop('arriba', False) else (0, -1, 0))
        for q in ('lu', 'lv'):
            if q in k:
                k[q] = self.vc(k[q])
        if 'fin' in k:
            k['fin'] = self.pt(k['fin'])
        self.luces.append(dict(grupo=grupo, tipo=tipo, pos=self.pt(pos), mira=self.vc(normal(np.asarray(mira, float))), **k))


# ------------------------------------------------------------------ muros por celdas
def triangular(poly):
    ps = [np.array(poly.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in poly.interiors]
    v = np.concatenate(ps)
    ends = np.cumsum([len(p) for p in ps]).astype(np.uint32)
    t = ec.triangulate_float64(v, ends).reshape(-1, 3).astype(int)
    return v, t


def cara_poligono(poly, eje, c, signo, seg_max=None):
    """Malla plana de un polígono en el plano eje=c mirando a signo."""
    v2, t = triangular(poly)
    o = [i for i in range(3) if i != eje]
    v = np.zeros((len(v2), 3))
    v[:, eje] = c
    v[:, o[0]] = v2[:, 0]
    v[:, o[1]] = v2[:, 1]
    n = np.zeros(3)
    n[eje] = signo
    a = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]) @ n
    t = np.where((a < 0)[:, None], t[:, ::-1], t)
    t = t[np.abs(a) > 1e-10]
    return Malla(v, np.tile(n, (len(v), 1)), uv_eje(v, eje, None), t)


def muros(solidos, huecos, cuartos, y_extra=()):
    """solidos: (x0,x1,y0,y1,z0,z1). cuartos: {nombre: [(x0,x1,z0,z1),...]} en orden de prioridad.
    Devuelve lista de (cuarto, eje, signo, plano, poligono)."""
    cs = [set(), set(), set()]
    for b in list(solidos) + list(huecos):
        for a in range(3):
            cs[a].update(np.round(b[2 * a:2 * a + 2], 4))
    for rs in cuartos.values():
        for r in rs:
            cs[0].update(np.round(r[:2], 4))
            cs[2].update(np.round(r[2:], 4))
    cs[1].update([0.0, ALTO] + list(y_extra))
    g = [np.array(sorted(s)) for s in cs]
    m = [(q[1:] + q[:-1]) / 2 for q in g]
    X, Y, Z = np.meshgrid(*m, indexing='ij')
    S = np.zeros(X.shape, bool)
    for b in solidos:
        S |= (X > b[0]) & (X < b[1]) & (Y > b[2]) & (Y < b[3]) & (Z > b[4]) & (Z < b[5])
    for b in huecos:
        S &= ~((X > b[0]) & (X < b[1]) & (Y > b[2]) & (Y < b[3]) & (Z > b[4]) & (Z < b[5]))
    # cuarto de cada celda en planta
    nom = list(cuartos)
    C = np.full((len(m[0]), len(m[2])), -1)
    for k, n in enumerate(nom):
        for r in cuartos[n]:
            q = (m[0][:, None] > r[0]) & (m[0][:, None] < r[1]) & (m[2][None] > r[2]) & (m[2][None] < r[3])
            C[q & (C < 0)] = k
    caras = {}
    nx, ny, nz = S.shape
    for eje in range(3):
        for sg in (-1, 1):
            V = np.zeros_like(S)  # vecino sólido
            sl_a = [slice(None)] * 3
            sl_b = [slice(None)] * 3
            if sg > 0:
                sl_a[eje] = slice(0, -1)
                sl_b[eje] = slice(1, None)
            else:
                sl_a[eje] = slice(1, None)
                sl_b[eje] = slice(0, -1)
            V[tuple(sl_a)] = S[tuple(sl_b)]
            E = S & ~V
            for i, j, k in zip(*np.nonzero(E)):
                ijk = [i, j, k]
                c = g[eje][ijk[eje] + (1 if sg > 0 else 0)]
                w = ijk.copy()
                w[eje] += sg
                if 0 <= w[0] < nx and 0 <= w[2] < nz:
                    r = C[w[0], w[2]]
                    cu = nom[r] if r >= 0 else 'ext'
                else:
                    cu = 'ext'
                if eje == 1 and sg > 0 and abs(c - ALTO) < 1e-6:
                    cu = 'corte'
                if eje == 1 and sg < 0 and c < 1e-6:
                    continue
                o = [t for t in range(3) if t != eje]
                caras.setdefault((cu, eje, sg, round(float(c), 4)), []).append(
                    shbox(g[o[0]][ijk[o[0]]], g[o[1]][ijk[o[1]]], g[o[0]][ijk[o[0]] + 1], g[o[1]][ijk[o[1]] + 1]))
    out = []
    for (cu, eje, sg, c), bs in caras.items():
        u = unary_union(bs)
        for p in (u.geoms if hasattr(u, 'geoms') else [u]):
            if p.area > 1e-5:
                out.append((cu, eje, sg, c, p.simplify(1e-6)))
    # pisos y cielos: celdas vacías
    pisos, cielos = {}, {}
    for i in range(nx):
        for k in range(nz):
            r = C[i, k]
            if r < 0:
                continue
            q = shbox(g[0][i], g[2][k], g[0][i + 1], g[2][k + 1])
            if not S[i, 0, k]:
                pisos.setdefault(nom[r], []).append(q)
            if not S[i, -1, k]:
                cielos.setdefault(nom[r], []).append(q)
    une = lambda d: {k: unary_union(v).simplify(1e-6) for k, v in d.items()}
    return out, une(pisos), une(cielos)


def losa(poly, y0, y1, b=0.003, caras='abl'):
    """Extrusión de un polígono shapely en (x,z), con bisel en el borde superior."""
    ms = []
    anillos = [(np.array(poly.exterior.coords)[:-1], 1)] + [(np.array(r.coords)[:-1], -1) for r in poly.interiors]
    pin = []
    for p, sg in anillos:
        ar = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
        if ar * sg < 0:
            p = p[::-1]
        d = normal(np.roll(p, -1, 0) - p)
        nn = np.stack([d[:, 1], -d[:, 0]], 1)  # hacia afuera del sólido
        na = np.roll(nn, 1, 0)
        q = na + nn
        den = 1 + np.einsum('ij,ij->i', na, nn)
        of = q / den[:, None]
        pi = p - of * b
        pin.append(pi)
        n = len(p)
        L = 0
        for i in range(n):
            j = (i + 1) % n
            l = np.linalg.norm(p[j] - p[i])
            N = np.array([nn[i][0], 0, nn[i][1]])
            v = np.array([[p[i][0], y0, p[i][1]], [p[j][0], y0, p[j][1]], [p[j][0], y1 - b, p[j][1]], [p[i][0], y1 - b, p[i][1]],
                          [pi[j][0], y1, pi[j][1]], [pi[i][0], y1, pi[i][1]]])
            nr = np.array([N, N, N, N, [0, 1, 0], [0, 1, 0]])
            f = np.array([[0, 1, 2], [0, 2, 3], [3, 2, 4], [3, 4, 5]])
            uv = np.array([[L, y0], [L + l, y0], [L + l, y1], [L, y1], [L + l, y1 + b], [L, y1 + b]])
            g = np.cross(v[1] - v[0], v[2] - v[0])
            if g @ N < 0:
                f = f[:, ::-1]
            if 'l' in caras:
                ms.append(Malla(v, nr, uv, f))
            L += l
    if 'a' in caras:
        ms.append(cara_poligono(Polygon(pin[0], pin[1:]), 1, y1, 1))
    if 'b' in caras:
        ms.append(cara_poligono(poly, 1, y0, -1))
    return unir(ms)

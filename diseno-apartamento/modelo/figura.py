"""Herramientas para modelar las mascotas: se suman volúmenes suaves (como arcilla) en una rejilla y se saca la malla.
Metros. x = hacia adelante, y = arriba, z = derecha del animal. Las piezas con «par» se repiten del otro lado."""
import numpy as np
from scipy import ndimage as ND

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * h * k / 6
def smax(a, b, k): return -smin(-a, -b, k)

def rot(rx=0, ry=0, rz=0):
    a, b, c = np.radians([rx, ry, rz]); X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Y @ Z @ X

class Elipse:
    def __init__(s, c, r, R=None): s.c = np.array(c, float); s.r = np.array(r, float); s.R = None if R is None else np.array(R)
    def caja(s): m = s.r if s.R is None else np.sqrt((s.R ** 2) @ (s.r ** 2)); return s.c - m, s.c + m
    def d(s, x, y, z):
        q = [x - s.c[0], y - s.c[1], z - s.c[2]]
        if s.R is not None: q = [s.R[0, i] * q[0] + s.R[1, i] * q[1] + s.R[2, i] * q[2] for i in range(3)]
        a = np.sqrt(sum((q[i] / s.r[i]) ** 2 for i in range(3))); b = np.sqrt(sum((q[i] / s.r[i] ** 2) ** 2 for i in range(3))); return a * (a - 1) / np.maximum(b, 1e-6)
class Bloque(Elipse):   # caja con esquinas muy redondas (superelipse)
    def __init__(s, c, r, R=None, p=3.2): super().__init__(c, r, R); s.p = p
    def d(s, x, y, z):
        q = [x - s.c[0], y - s.c[1], z - s.c[2]]
        if s.R is not None: q = [s.R[0, i] * q[0] + s.R[1, i] * q[1] + s.R[2, i] * q[2] for i in range(3)]
        g = [np.abs(q[i]) / s.r[i] for i in range(3)]; a = sum(v ** s.p for v in g) ** (1 / s.p) + 1e-9; gr = np.sqrt(sum(((g[i] / a) ** (s.p - 1) / s.r[i]) ** 2 for i in range(3))); return (a - 1) / np.maximum(gr, 1e-6)
class Cono:             # cápsula con un radio en cada punta
    def __init__(s, a, b, ra, rb): s.a = np.array(a, float); s.b = np.array(b, float); s.ra = ra; s.rb = rb
    def caja(s): return np.minimum(s.a - s.ra, s.b - s.rb), np.maximum(s.a + s.ra, s.b + s.rb)
    def d(s, x, y, z):
        ba = s.b - s.a; l2 = ba @ ba; rr = s.ra - s.rb; a2 = l2 - rr * rr; il = 1 / l2; pa = [x - s.a[0], y - s.a[1], z - s.a[2]]; yy = pa[0] * ba[0] + pa[1] * ba[1] + pa[2] * ba[2]; zz = yy - l2
        q = [pa[i] * l2 - ba[i] * yy for i in range(3)]; x2 = q[0] ** 2 + q[1] ** 2 + q[2] ** 2; y2 = yy * yy * l2; z2 = zz * zz * l2; k = np.sign(rr) * rr * rr * x2
        return np.where(np.sign(zz) * a2 * z2 > k, np.sqrt(x2 + z2) * il - s.rb, np.where(np.sign(yy) * a2 * y2 < k, np.sqrt(x2 + y2) * il - s.ra, (np.sqrt(x2 * a2 * il) + yy * rr) * il - s.ra))
class Linea:            # cordón que sigue varios puntos: pliegues y surcos
    def __init__(s, P, r): s.P = [np.array(p, float) for p in P]; n = len(P); s.r = [r] * n if np.isscalar(r) else list(r); s.t = [Cono(s.P[i], s.P[i + 1], s.r[i], s.r[i + 1] + 1e-6) for i in range(n - 1)]
    def caja(s): b = [t.caja() for t in s.t]; return np.min([q[0] for q in b], 0), np.max([q[1] for q in b], 0)
    def d(s, x, y, z):
        m = None
        for t in s.t: e = t.d(x, y, z); m = e if m is None else np.minimum(m, e)
        return m
def curva(P, n=6):      # suaviza una lista de puntos (Catmull-Rom)
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); r = []
    for i in range(1, len(Q) - 2):
        for t in np.arange(n) / n: a, b, c, d = Q[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return r + [P[-1]]

class Figura:
    hecho = False
    def __init__(s, lo, hi, h): s.h = h; s.lo = np.array(lo, float); s.n = np.ceil((np.array(hi) - s.lo) / h).astype(int) + 1; s.D = np.full(s.n, .08, np.float32); s.P = []; s.o = np.zeros(3); s.eje = [s.lo[i] + np.arange(s.n[i]) * h for i in range(3)]
    def zona(s, lo, hi, m): a = np.maximum(np.floor((lo - m - s.lo) / s.h).astype(int), 0); b = np.minimum(np.ceil((hi + m - s.lo) / s.h).astype(int) + 1, s.n); return tuple(slice(max(0, i), max(0, j)) for i, j in zip(a, b))
    def _op(s, f, k, par, op):
        if Figura.hecho: return
        for lado in ([1, -1] if par else [1]):
            lo, hi = f.caja(); lo = lo + s.o; hi = hi + s.o
            if lado < 0: lo[2], hi[2] = -hi[2], -lo[2]
            z = s.zona(lo, hi, .052 if k >= .012 else .020 if k >= .003 else .012)
            if any(q.stop <= q.start for q in z): continue
            X, Y, Z = np.meshgrid(*[s.eje[i][z[i]].astype(np.float32) for i in range(3)], indexing='ij', sparse=True); s.D[z] = op(s.D[z], f.d(X - np.float32(s.o[0]), Y - np.float32(s.o[1]), lado * Z - np.float32(s.o[2])), k)
    def une(s, hueso, f, k=.01, par=False, peso=0): s._op(f, k, par, smin); s.P.append((hueso, f, par, peso, s.o.copy())); return s
    def quita(s, f, k=.004, par=False): s._op(f, k, par, lambda a, b, k: smax(a, -b, k)); return s
    def corta(s, fun, lo, hi, k=.001, par=False):   # fun(x,y,z) < 0 donde se vacía
        class F: caja = staticmethod(lambda: (np.array(lo, float), np.array(hi, float))); d = staticmethod(fun)
        return s.quita(F, k, par)
    def pliega(s, P, alto, ancho, par=False, n=6):   # surco (alto > 0) o rollo de piel (alto < 0) que sigue una línea sobre la superficie
        L = Linea(curva(P, n) if n else P, 0.); w = ancho * 2.4; T = np.linspace(0, 1, len(L.P))
        class F:
            caja = staticmethod(lambda: tuple(q + e * w for q, e in zip(L.caja(), (-1, 1)))); d = staticmethod(L.d)
        s._op(F, .001, par, lambda a, b, k: a + alto * np.exp(-(b / ancho) ** 2)); return s
    def malla(s):
        from skimage.measure import marching_cubes
        v, f, _, _ = marching_cubes(s.D, 0, spacing=(s.h,) * 3); return v + s.lo, f[:, ::-1]
    def en(s, p): return ND.map_coordinates(s.D, ((p - s.lo) / s.h).T, order=1, mode='nearest')
    def normal(s, p, e=None):
        e = e or s.h; g = np.stack([s.en(p + np.eye(3)[i] * e) - s.en(p - np.eye(3)[i] * e) for i in range(3)], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

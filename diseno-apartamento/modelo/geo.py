"""Primitivas de modelado (numpy puro).

Sistema de coordenadas del apartamento, en metros:
  x = este (derecha en la imagen), y = arriba, z = sur (abajo en la imagen).
Cada malla lleva posición, normal, uv en metros, color (tinte sRGB) y triángulos.
"""
import numpy as np

AX = np.eye(3)


def hexrgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


class Malla:
    __slots__ = ('v', 'n', 'uv', 'f', 'c')

    def __init__(self, v, n, uv, f, c=None):
        self.v = np.asarray(v, float).reshape(-1, 3)
        self.n = np.asarray(n, float).reshape(-1, 3)
        self.uv = np.asarray(uv, float).reshape(-1, 2)
        self.f = np.asarray(f, int).reshape(-1, 3)
        self.c = np.ones((len(self.v), 3)) if c is None else np.asarray(c, float).reshape(-1, 3)

    def copia(self):
        return Malla(self.v.copy(), self.n.copy(), self.uv.copy(), self.f.copy(), self.c.copy())

    def color(self, h):
        self.c = np.tile(hexrgb(h) if isinstance(h, str) else np.asarray(h, float), (len(self.v), 1))
        return self

    def mover(self, x=0, y=0, z=0):
        self.v = self.v + np.array([x, y, z], float)
        return self

    def escalar(self, x, y=None, z=None):
        s = np.array([x, x if y is None else y, x if z is None else z], float)
        self.v = self.v * s
        self.n = normal(self.n / s)
        if np.prod(s) < 0:
            self.f = self.f[:, ::-1]
        return self

    def matriz(self, R, o=(0, 0, 0)):
        R = np.asarray(R, float)
        self.v = self.v @ R.T + np.asarray(o, float)
        self.n = self.n @ R.T
        return self

    def girar(self, eje, ang, piv=(0, 0, 0)):
        R = rot(eje, ang)
        p = np.asarray(piv, float)
        self.v = (self.v - p) @ R.T + p
        self.n = self.n @ R.T
        return self

    def uvmover(self, du, dv):
        self.uv = self.uv + np.array([du, dv])
        return self


def normal(a):
    l = np.linalg.norm(a, axis=-1, keepdims=True)
    return a / np.where(l < 1e-12, 1, l)


def rot(eje, ang):
    """Matriz de rotación (regla de la mano derecha); eje 'x','y','z' o vector; ang en grados."""
    a = np.radians(ang)
    e = AX['xyz'.index(eje)] if isinstance(eje, str) else normal(np.asarray(eje, float))
    K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def unir(*ms):
    ms = [m for m in (ms[0] if len(ms) == 1 and isinstance(ms[0], (list, tuple)) else ms) if m is not None and len(m.f)]
    o = 0
    fs = []
    for m in ms:
        fs.append(m.f + o)
        o += len(m.v)
    return Malla(np.concatenate([m.v for m in ms]), np.concatenate([m.n for m in ms]),
                 np.concatenate([m.uv for m in ms]), np.concatenate(fs), np.concatenate([m.c for m in ms]))


def filtrar(m, mask):
    """Se queda con los triángulos de mask y compacta los vértices."""
    f = m.f[mask]
    u, inv = np.unique(f, return_inverse=True)
    return Malla(m.v[u], m.n[u], m.uv[u], inv.reshape(-1, 3), m.c[u])


def normal_caras(m):
    a, b, c = (m.v[m.f[:, i]] for i in range(3))
    return normal(np.cross(b - a, c - a))


def partir(m, d, lim=0.5):
    """Separa caras que miran hacia d (frente) y las demás."""
    k = normal_caras(m) @ np.asarray(d, float) > lim
    return filtrar(m, k), filtrar(m, ~k)


# ------------------------------------------------------------------ cajas
def uv_eje(p, a, veta):
    """uv en metros de puntos p en una cara de eje a, con la veta (dirección u) en el eje dado."""
    o = [i for i in range(3) if i != a]
    g = 'xyz'.index(veta) if veta else None
    if g is not None and g != a:
        h = [i for i in o if i != g][0]
        return np.stack([p[:, g], p[:, h]], 1)
    if a == 0:
        return np.stack([p[:, 2], p[:, 1]], 1)
    if a == 1:
        return np.stack([p[:, 0], p[:, 2]], 1)
    return np.stack([p[:, 0], p[:, 1]], 1)


_CAJA = None


def _tabla_caja():
    global _CAJA
    if _CAJA:
        return _CAJA
    idx = {}
    info = []
    for a in range(3):
        o = [i for i in range(3) if i != a]
        for s in (-1, 1):
            for sp in (-1, 1):
                for sq in (-1, 1):
                    sg = [0, 0, 0]
                    sg[a] = s
                    sg[o[0]] = sp
                    sg[o[1]] = sq
                    idx[(a, tuple(sg))] = len(info)
                    info.append((a, tuple(sg)))
    P = np.array([i[1] for i in info], float)
    tris = []

    def tri(i, j, k, out):
        # orientación usando una caja unidad con bisel 0.1
        def pos(q):
            a, sg = info[q]
            p = np.array(sg, float)
            for t in range(3):
                if t != a:
                    p[t] *= 0.9
            return p
        n = np.cross(pos(j) - pos(i), pos(k) - pos(i))
        tris.append((i, j, k) if n @ np.asarray(out, float) > 0 else (i, k, j))

    for a in range(3):
        o = [i for i in range(3) if i != a]
        for s in (-1, 1):
            def q(sp, sq):
                sg = [0, 0, 0]
                sg[a] = s
                sg[o[0]] = sp
                sg[o[1]] = sq
                return idx[(a, tuple(sg))]
            out = AX[a] * s
            tri(q(-1, -1), q(1, -1), q(1, 1), out)
            tri(q(-1, -1), q(1, 1), q(-1, 1), out)
    for a in range(3):
        for b in range(a + 1, 3):
            r = 3 - a - b
            for sa in (-1, 1):
                for sb in (-1, 1):
                    def g(e, sr):
                        sg = [0, 0, 0]
                        sg[a] = sa
                        sg[b] = sb
                        sg[r] = sr
                        return idx[(e, tuple(sg))]
                    out = AX[a] * sa + AX[b] * sb
                    tri(g(a, -1), g(a, 1), g(b, 1), out)
                    tri(g(a, -1), g(b, 1), g(b, -1), out)
    for s0 in (-1, 1):
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                sg = (s0, s1, s2)
                tri(idx[(0, sg)], idx[(1, sg)], idx[(2, sg)], sg)
    _CAJA = (np.array([i[0] for i in info]), P, np.array(tris))
    return _CAJA


def caja(x0, x1, y0, y1, z0, z1, b=0.003, veta=None, sin='', color=None):
    """Caja con bisel suavizado (24 vértices). sin='-y' omite caras ocultas."""
    ej, sg, tr = _tabla_caja()
    lo = np.array([min(x0, x1), min(y0, y1), min(z0, z1)], float)
    hi = np.array([max(x0, x1), max(y0, y1), max(z0, z1)], float)
    b = min(b, 0.45 * (hi - lo).min())
    c = (lo + hi) / 2
    h = (hi - lo) / 2
    e = np.where(np.arange(3)[None, :] == ej[:, None], h, h - b)
    for t in sin.split():      # hacia una cara omitida no hay bisel: el canto llega hasta el plano
        a = 'xyz'.index(t[1])
        e[(ej != a) & (sg[:, a] == (-1 if t[0] == '-' else 1)), a] = h[a]
    v = c + sg * e
    n = np.zeros((24, 3))
    n[np.arange(24), ej] = sg[np.arange(24), ej]
    uv = np.zeros((24, 2))
    for a in range(3):
        k = ej == a
        uv[k] = uv_eje(v[k], a, veta)
    f = tr
    for t in sin.split():
        s = -1 if t[0] == '-' else 1
        a = 'xyz'.index(t[1])
        mal = (ej == a) & (sg[:, a] == s)
        f = f[~mal[f].any(1)]
    m = Malla(v, n, uv, f)
    if len(f) < len(tr):
        m = filtrar(m, np.ones(len(f), bool))
    if color is not None:
        m.color(color)
    return m


def plano(p0, du, dv, n=None, uvs=None):
    """Rectángulo p0, p0+du, p0+du+dv, p0+dv."""
    p0, du, dv = (np.asarray(t, float) for t in (p0, du, dv))
    v = np.array([p0, p0 + du, p0 + du + dv, p0 + dv])
    nn = normal(np.cross(du, dv))
    f = [[0, 1, 2], [0, 2, 3]]
    if n is not None and nn @ np.asarray(n, float) < 0:
        nn = -nn
        f = [[0, 2, 1], [0, 3, 2]]
    lu, lv = np.linalg.norm(du), np.linalg.norm(dv)
    uv = np.array([[0, 0], [lu, 0], [lu, lv], [0, lv]]) if uvs is None else np.asarray(uvs, float)
    return Malla(v, np.tile(nn, (4, 1)), uv, f)


# ------------------------------------------------------------------ superficies
def rejilla(P, uv=None, cerrada_u=False, dos=False, invertir=False):
    """Malla a partir de una rejilla P[nu,nv,3]; normales suaves."""
    P = np.asarray(P, float)
    nu, nv = P.shape[:2]
    if cerrada_u:
        du = np.roll(P, -1, 0) - np.roll(P, 1, 0)
        du[0] = P[1] - P[-2]
        du[-1] = P[1] - P[-2]
    else:
        du = np.gradient(P, axis=0)
    dv = np.gradient(P, axis=1)
    n = normal(np.cross(du, dv))
    # polos: rellenar normales degeneradas con la vecina
    mal = np.linalg.norm(np.cross(du, dv), axis=-1) < 1e-10
    if mal.any():
        for j in range(nv):
            if mal[:, j].all():
                k = j + 1 if j == 0 else j - 1
                n[:, j] = normal(n[:, k].mean(0))
    if uv is None:
        lu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1))])
        lv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1).mean(0))])
        uv = np.stack(np.meshgrid(lu, lv, indexing='ij'), -1)
    i = np.arange(nu * nv).reshape(nu, nv)
    a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    f = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    v = P.reshape(-1, 3)
    # quitar triángulos degenerados
    e = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    f = f[np.linalg.norm(e, axis=1) > 1e-12]
    m = Malla(v, n.reshape(-1, 3), np.asarray(uv).reshape(-1, 2), f)
    if invertir:
        m.n = -m.n
        m.f = m.f[:, ::-1]
    if dos:
        o = m.copia()
        o.n = -o.n
        o.f = o.f[:, ::-1]
        m = unir(m, o)
    return m


def torno(perfil, seg=24, cx=0, cz=0, y=0, quiebre=38, arco=360):
    """Sólido de revolución. perfil: [(r, y), ...] recorrido con el exterior a la izquierda (de abajo hacia arriba por fuera)."""
    p = np.asarray(perfil, float)
    # separar en tramos suaves
    d = np.diff(p, axis=0)
    ang = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    tramos = [[0]]
    for i in range(1, len(p) - 1):
        tramos[-1].append(i)
        q = abs((ang[i] - ang[i - 1] + 180) % 360 - 180)
        if q > quiebre:
            tramos.append([i])
    tramos[-1].append(len(p) - 1)
    th = np.radians(np.linspace(0, arco, seg + 1))
    out = []
    for t in tramos:
        q = p[t]
        P = np.zeros((seg + 1, len(q), 3))
        P[..., 0] = cx + np.outer(np.cos(th), q[:, 0])
        P[..., 1] = y + q[:, 1][None]
        P[..., 2] = cz + np.outer(np.sin(th), q[:, 0])
        # normales analíticas
        e = np.gradient(q, axis=0) if len(q) > 1 else d[:1]
        nr, ny = e[:, 1], -e[:, 0]
        l = np.hypot(nr, ny)
        l[l < 1e-12] = 1
        nr, ny = nr / l, ny / l
        m = rejilla(P, cerrada_u=arco == 360, invertir=True)
        N = np.zeros_like(P)
        N[..., 0] = np.outer(np.cos(th), nr)
        N[..., 1] = ny[None]
        N[..., 2] = np.outer(np.sin(th), nr)
        m.n = N.reshape(-1, 3)
        k = np.einsum('ij,ij->i', normal_caras(m), m.n[m.f].mean(1)) < 0
        m.f[k] = m.f[k][:, ::-1]
        out.append(m)
    return unir(out)


def tubo(pts, r, seg=8, tapas=True, cerrado=False):
    """Tubo a lo largo de una polilínea. r puede ser arreglo."""
    P = np.asarray(pts, float)
    n = len(P)
    r = np.broadcast_to(np.asarray(r, float), (n,)).copy()
    T = np.gradient(P, axis=0)
    if cerrado:
        T[0] = T[-1] = P[1] - P[-2]
    T = normal(T)
    a = np.array([0, 1, 0]) if abs(T[0][1]) < 0.9 else np.array([1, 0, 0])
    N = [normal(np.cross(T[0], a))]
    for i in range(1, n):
        q = N[-1] - T[i] * (N[-1] @ T[i])
        N.append(normal(q))
    N = np.array(N)
    B = np.cross(T, N)
    th = np.linspace(0, 2 * np.pi, seg + 1)
    S = np.zeros((seg + 1, n, 3))
    NN = np.zeros_like(S)
    for j, t in enumerate(th):
        q = N * np.cos(t) + B * np.sin(t)
        NN[j] = q
        S[j] = P + q * r[:, None]
    m = rejilla(S, cerrada_u=True)
    m.n = NN.reshape(-1, 3)
    k = np.einsum('ij,ij->i', normal_caras(m), m.n[m.f].mean(1)) < 0
    m.f[k] = m.f[k][:, ::-1]
    ms = [m]
    if tapas and not cerrado:
        for i, s in ((0, -1), (n - 1, 1)):
            c = P[i]
            ring = S[:-1, i]
            v = np.vstack([c, ring])
            f = np.array([[0, 1 + k, 1 + (k + 1) % seg] for k in range(seg)])
            nn = T[i] * s
            g = np.cross(v[f[0, 1]] - v[0], v[f[0, 2]] - v[0])
            if g @ nn < 0:
                f = f[:, ::-1]
            ms.append(Malla(v, np.tile(nn, (len(v), 1)), np.zeros((len(v), 2)), f))
    return unir(ms)


def cil(p0, p1, r, seg=14, r1=None, tapas=True):
    return tubo([p0, p1], [r, r if r1 is None else r1], seg, tapas)


def suave(pts, n=24, cerrado=False):
    """Curva Catmull-Rom por los puntos."""
    P = np.asarray(pts, float)
    if cerrado:
        Q = np.vstack([P[-1], P, P[0], P[1]])
        tr = len(P)
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        tr = len(P) - 1
    t = np.linspace(0, tr, n)
    i = np.minimum(t.astype(int), tr - 1)
    u = (t - i)[:, None]
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)


def arco(c, r, a0, a1, n=12, plano='xy'):
    """Puntos de un arco (grados)."""
    t = np.radians(np.linspace(a0, a1, n))
    p = np.zeros((n, 3))
    i, j = 'xyz'.index(plano[0]), 'xyz'.index(plano[1])
    p[:, i] = r * np.cos(t)
    p[:, j] = r * np.sin(t)
    return p + np.asarray(c, float)


def esfera(c, r, seg=20, anillos=12, ry=None):
    ry = r if ry is None else ry
    t = np.linspace(-np.pi / 2, np.pi / 2, anillos + 1)
    m = torno(np.stack([r * np.cos(t), ry * np.sin(t)], 1), seg, quiebre=180)
    return m.mover(*c)


def cojin(w, h, d, r=0.05, n=6, abomba=0.0, abomba_lados=0.0, veta=None, semilla=0, arruga=0.0):
    """Caja redondeada y abombada centrada en el origen (sofás, cojines)."""
    H = np.array([w, h, d]) / 2
    r = min(r, H.min() * 0.98)
    ms = []
    rs = np.random.RandomState(semilla)
    fase = rs.rand(6) * 6.28
    for a in range(3):
        o = [(a + 1) % 3, (a + 2) % 3]
        # más densidad cerca de los bordes redondeados
        def lin(L):
            k = max(3, n)
            i = np.linspace(-L + r, L - r, max(2, int(4 + 10 * L / 0.5))) if L > r else np.array([0.0])
            e = r * np.sin(np.linspace(0, np.pi / 4, 4))[1:] / np.sin(np.pi / 4)
            return np.concatenate([(-L + r - e * 1.0)[::-1], i, L - r + e * 1.0])
        g0, g1 = lin(H[o[0]]), lin(H[o[1]])
        for s in (-1, 1):
            G = np.zeros((len(g0), len(g1), 3))
            A, B = np.meshgrid(g0, g1, indexing='ij')
            G[..., a] = s * H[a]
            G[..., o[0]] = A
            G[..., o[1]] = B
            In = np.clip(G, -(H - r), H - r)
            D = normal(G - In)
            P = In + D * r
            N = D
            # abombado
            u = P / H
            amt = np.array([abomba_lados, abomba, abomba_lados])
            for t in range(3):
                q = [i for i in range(3) if i != t]
                per = np.clip(1 - np.abs(u[..., q[0]]) ** 2.4, 0, 1) * np.clip(1 - np.abs(u[..., q[1]]) ** 2.4, 0, 1)
                P[..., t] += amt[t] * per * np.clip(u[..., t] * 1.0, -1, 1)
            if arruga:
                w1 = np.sin(P[..., o[0]] * 23 + fase[0] + 2 * np.sin(P[..., o[1]] * 11 + fase[1])) * np.sin(P[..., o[1]] * 17 + fase[2])
                P = P + N * (arruga * w1)[..., None]
            ms.append((P, s, a, o, G))
    out = []
    for P, s, a, o, G in ms:
        uv = np.stack([G[..., o[0]], G[..., o[1]]], -1)
        if a == 0:
            uv = uv[..., ::-1]
        m = rejilla(P, uv=uv, invertir=s < 0)
        out.append(m)
    m = unir(out)
    return soldar_normales(m)


def soldar_normales(m, eps=1e-5, ang=60):
    """Promedia normales de vértices coincidentes (quita costuras visibles)."""
    k = np.round(m.v / eps).astype(np.int64)
    _, inv = np.unique(k, axis=0, return_inverse=True)
    inv = inv.ravel()
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    acc = np.zeros((inv.max() + 1, 3))
    for i in range(3):
        np.add.at(acc, inv[m.f[:, i]], fn)
    m.n = normal(acc[inv])
    return m


def extruir(poli, h, b=0.0, eje='y'):
    """Extruye un polígono 2D convexo o simple (lista de (a,b)) en y, de 0 a h. poli en sentido (x,z)."""
    import mapbox_earcut as ec
    p = np.asarray(poli, float)
    ar = 0.5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    if ar < 0:
        p = p[::-1]
    t = ec.triangulate_float64(p, np.array([len(p)], np.uint32)).reshape(-1, 3).astype(int)
    n = len(p)
    ms = []
    for y, s in ((0, -1), (h, 1)):
        v = np.stack([p[:, 0], np.full(n, y), p[:, 1]], 1)
        f = t.copy()
        g = np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]])
        if g[1] * s < 0:
            f = f[:, ::-1]
        ms.append(Malla(v, np.tile([0, s, 0], (n, 1)), p.copy(), f))
    L = 0
    for i in range(n):
        a, c = p[i], p[(i + 1) % n]
        d = c - a
        l = np.hypot(*d)
        nn = np.array([d[1], 0, -d[0]]) / max(l, 1e-9)
        v = np.array([[a[0], 0, a[1]], [c[0], 0, c[1]], [c[0], h, c[1]], [a[0], h, a[1]]])
        f = np.array([[0, 1, 2], [0, 2, 3]])
        g = np.cross(v[1] - v[0], v[2] - v[0])
        if g @ nn < 0:
            f = f[:, ::-1]
        ms.append(Malla(v, np.tile(nn, (4, 1)), [[L, 0], [L + l, 0], [L + l, h], [L, h]], f))
        L += l
    m = unir(ms)
    if n > 10:
        m = suavizar_lados(m, n)
    return m


def suavizar_lados(m, n):
    lados = np.abs(m.n[:, 1]) < 0.5
    k = np.round(m.v[lados] / 1e-5).astype(np.int64)
    _, inv = np.unique(k, axis=0, return_inverse=True)
    inv = inv.ravel()
    acc = np.zeros((inv.max() + 1, 3))
    np.add.at(acc, inv, m.n[lados])
    m.n[lados] = normal(acc[inv])
    return m


# ------------------------------------------------------------------ marcos locales
class Marco:
    """Marco local de un mueble: u = izquierda→derecha visto de frente, v = arriba, w = hacia quien mira."""
    F = {'S': ([1, 0, 0], [0, 0, 1]), 'O': ([0, 0, 1], [-1, 0, 0]), 'E': ([0, 0, -1], [1, 0, 0]), 'N': ([-1, 0, 0], [0, 0, -1])}

    def __init__(self, mira, o):
        """mira: hacia dónde da el frente (N, S, E, O). o: origen en el mundo."""
        U, W = (np.array(t, float) for t in self.F[mira])
        self.R = np.stack([U, np.array([0, 1., 0]), W], 1)
        self.U, self.W = U, W
        self.o = np.asarray(o, float)

    def poner(self, m):
        return m.matriz(self.R, self.o)

    def p(self, u, v, w):
        return self.R @ np.array([u, v, w], float) + self.o

    def d(self, u, v, w):
        return self.R @ np.array([u, v, w], float)

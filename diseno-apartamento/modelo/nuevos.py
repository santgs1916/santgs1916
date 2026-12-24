"""Piezas sueltas nuevas: telas, plantas grandes, libros, jarrones, lámparas de anillo y televisores con LED."""
import os
from muebles_base import *

AQUI = os.path.dirname(os.path.abspath(__file__))
PALETA = ['#e9e2d4', '#c9b79a', '#8a9a86', '#2f3a45', '#b5623f', '#d9cfbd', '#5a6b7a', '#7d2f2a', '#f1eee6', '#3b5563', '#a7884f', '#26272b']


def bloque(x0, x1, y0, y1, z0, z1, r=.03, n=5, ab=.004, al=.002, seed=0):
    return cojin(x1 - x0, y1 - y0, z1 - z0, r, n, ab, al, semilla=seed).mover((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def cojin_tela(nombre='cojin'):
    d = np.load(os.path.join(AQUI, 'tela_almohadas.npz'))
    v, f = d[nombre + '_v'], d[nombre + '_f']
    v = v[:, [0, 2, 1]] * np.array([1, 1, -1])  # z de Blender -> y
    return soldar_normales(Malla(v, v * 0, v[:, [0, 2]], f))


def dos_caras(m):
    o = m.copia()
    o.n, o.f = -o.n, o.f[:, ::-1]
    return unir(m, o)


def cortina(L, h, pliegue=.075, amp=.045, seed=0, nv=9, col='#ffffff', junta=0.0):
    """Cortina recogida o extendida: L = ancho que ocupa. Local: a lo largo de +x, cuelga de y=h a 0, relieve en z."""
    rs = np.random.RandomState(seed)
    n = int(L / pliegue * 10) + 1
    s = np.linspace(0, L, n)
    fa = 2 * np.pi * s / pliegue
    an = np.interp(s, np.linspace(0, L, 24), rs.uniform(.72, 1.12, 24))
    ds = np.interp(s, np.linspace(0, L, 24), rs.uniform(-.6, .6, 24))
    P = np.zeros((n, nv, 3))
    for j, t in enumerate(np.linspace(0, 1, nv)):       # 0 arriba, 1 abajo
        k = .55 + .45 * min(1, t * 3)
        f = fa + ds * (.3 + .9 * t)
        P[:, j, 0] = s + .22 * pliegue * np.sin(2 * f) * k + junta * (t - .5) * (s / L - .5)
        P[:, j, 2] = amp * an * k * np.sin(f) + .006 * np.sin(1.7 * f + 3 * t)
        P[:, j, 1] = h * (1 - t)
    return dos_caras(rejilla(P, uv=np.stack(np.broadcast_arrays(s[:, None] * 1.9, P[:, :, 1]), -1))).color(col)


def fila_libros(L, seed, h=(.17, .26), d=(.13, .19), incl=True):
    """Libros de pie desde x=0 hasta L; lomos hacia +z (z=0 es el frente)."""
    rs = np.random.RandomState(seed)
    ms, x = [], 0
    while True:
        e = rs.uniform(.016, .042)
        if x + e > L:
            break
        hh, dd = rs.uniform(*h), rs.uniform(*d)
        c = PALETA[rs.randint(len(PALETA))]
        m = unir(caja(0, e, 0, hh, -dd, 0, b=.0015, sin='-y -z').color(c), caja(.002, e - .002, .004, hh - .003, -dd - .001, -dd + .004, b=0, sin='+z -y').color('#efe9dc'))
        if rs.rand() < .6:
            m = unir(m, caja(.003, e - .003, hh * .62, hh * .62 + rs.uniform(.008, .03), -.0002, .0006, b=0, sin='-z -y +y').color(PALETA[rs.randint(len(PALETA))]))
        ms.append(m.mover(x, 0, -rs.uniform(0, .02)))
        x += e + .0006
    return unir(ms)


def pila_libros(n, seed, w=.24, d=.18):
    rs = np.random.RandomState(seed)
    ms, y = [], 0
    for i in range(n):
        e, a, b = rs.uniform(.018, .036), w * rs.uniform(.86, 1), d * rs.uniform(.86, 1)
        c = PALETA[rs.randint(len(PALETA))]
        ms.append(unir(caja(-a / 2, a / 2, y, y + .003, -b / 2, b / 2, b=.0008).color(c), caja(-a / 2, a / 2, y + e - .003, y + e, -b / 2, b / 2, b=.0008).color(c), caja(-a / 2, -a / 2 + .004, y, y + e, -b / 2, b / 2, b=.001).color(c),
                       caja(-a / 2 + .003, a / 2 - .004, y + .003, y + e - .003, -b / 2 + .004, b / 2 - .004, b=0, sin='-y +y').color('#f1ece0')).girar('y', rs.uniform(-9, 9)))
        y += e
    return unir(ms)


def jarron(tipo, h=.3, r=.09, seg=36):
    P = {
        'botella': [(0, 0), (.62, 0), (.86, .06), (1, .26), (.86, .50), (.42, .68), (.24, .78), (.23, .92), (.30, 1), (.24, 1), (.17, .92), (.17, .80), (0, .74)],
        'esfera': [(0, 0), (.5, 0), (.84, .14), (1, .42), (.88, .72), (.50, .92), (.40, .95), (.42, 1), (.35, 1), (.32, .94), (0, .86)],
        'cilindro': [(0, 0), (.92, 0), (.96, .01), (1, .5), (.96, .99), (.93, 1), (.86, 1), (.86, .9), (0, .88)],
        'anfora': [(0, 0), (.42, 0), (.46, .02), (.70, .22), (1, .56), (.90, .76), (.46, .90), (.40, .95), (.50, 1), (.43, 1), (.33, .94), (0, .88)],
        'cuenco': [(0, 0), (.35, 0), (.38, .04), (.72, .34), (.95, .80), (1, 1), (.965, 1), (.90, .80), (.66, .40), (.30, .16), (0, .12)],
    }[tipo]
    p = np.array(P) * [r, h]
    fino = []
    for a, b in zip(p[:-1], p[1:]):
        fino.append(a)
    fino.append(p[-1])
    # suaviza el perfil exterior
    k = int(np.argmax(p[:, 1]))
    ex = suave(np.c_[p[1:k + 1], np.zeros(k)], 26)[:, :2]
    ex[:, 0] = np.maximum(ex[:, 0], .001)
    return torno(np.vstack([p[:1], ex, p[k + 1:]]), seg, quiebre=50)


def hoja_ancha(base, dire, L, an, cae, col0='#2f5a34', col1='#5f8f4a', n=9, m=7, pliegue=.35, onda=.0, seed=0, giro=0):
    """Hoja grande (ave del paraíso, ficus): superficie con nervadura."""
    rs = np.random.RandomState(seed)
    d = normal(np.asarray(dire, float))
    hz = np.array([d[0], 0, d[2]])
    hz = hz / max(np.linalg.norm(hz), 1e-6)
    t = np.linspace(0, 1, n)
    c = np.asarray(base, float) + d * (L * t)[:, None]
    c[:, 1] -= cae * L * t ** 2
    c += hz * (cae * L * .3 * t ** 2)[:, None]
    T = normal(np.gradient(c, axis=0))
    lat = normal(np.cross(T, [0, 1, .001]))
    up = normal(np.cross(lat, T))
    if giro:
        a = np.radians(giro)
        lat, up = lat * np.cos(a) + up * np.sin(a), up * np.cos(a) - lat * np.sin(a)
    w = an * np.sin(np.pi * np.clip(t * .94 + .05, 0, 1)) ** .62 * (1 - .35 * t ** 3)
    u = np.linspace(-1, 1, m)
    P = c[None] + lat[None] * (u[:, None] * w[None])[..., None] + up[None] * ((np.abs(u) ** 1.25)[:, None] * w[None] * pliegue)[..., None]
    if onda:
        P += up[None] * (onda * np.abs(u)[:, None] * np.sin(t * 22 + rs.rand() * 6 + u[:, None] * 2))[..., None]
    q = rejilla(P)
    if q.n[:, 1].mean() < 0:
        q.n, q.f = -q.n, q.f[:, ::-1]
    f = (1 - .28 * np.exp(-(u / .10) ** 2))[:, None] * (.94 + .06 * np.cos(t * 60))[None]
    C = (hexrgb(col0)[None] * (1 - t[:, None]) + hexrgb(col1)[None] * t[:, None])[None] * f[..., None]
    q.c = np.clip(C, 0, 1).reshape(-1, 3)
    return q


def ave_paraiso(h=1.7, n=9, seed=4, L=.62, an=.13):
    """Strelitzia: tallos largos y hojas de remo."""
    rs = np.random.RandomState(seed)
    ms = []
    for i in range(n):
        a = i * 2.39996 + rs.rand() * .5
        hh = h * rs.uniform(.55, .88) * (1 if i else 1.05)
        ab = rs.uniform(.10, .24) * (1 + .3 * (i % 2))
        b = np.array([.05 * np.cos(a), 0, .05 * np.sin(a)])
        p = b + [ab * np.cos(a), hh, ab * np.sin(a)]
        ms.append(tubo(suave([b, b * .6 + [ab * .25 * np.cos(a), hh * .5, ab * .25 * np.sin(a)], p], 9), np.linspace(.011, .0065, 9), 7).color('#5f7f45'))
        ms.append(hoja_ancha(p, [np.cos(a) * .55, 1, np.sin(a) * .55], L * rs.uniform(.8, 1.1), an * rs.uniform(.85, 1.1), rs.uniform(.25, .6), ['#2f5a34', '#35633a', '#2a5230'][i % 3], ['#5f8f4a', '#6b9a50', '#578546'][i % 3], pliegue=.42, onda=.006, seed=i, giro=rs.uniform(-25, 25)))
    return unir(ms)


def ficus(h=1.5, seed=2, n=46):
    """Ficus lyrata joven: tronco delgado y hojas anchas."""
    rs = np.random.RandomState(seed)
    tr = suave([[0, 0, 0], [.02, h * .35, .015], [-.01, h * .7, -.01], [.02, h, .02]], 14)
    ms = [tubo(tr, np.linspace(.018, .008, 14), 8).color('#8a7458')]
    for i in range(n):
        k = i / n
        y = h * (.34 + .70 * k)
        j = min(13, int(y / h * 13))
        a = i * 2.39996
        el = np.radians(-8 + 66 * k + rs.randn() * 8)
        d = np.array([np.cos(a) * np.cos(el), np.sin(el), np.sin(a) * np.cos(el)])
        b = tr[j] + d * .02
        L = rs.uniform(.17, .25) * (1.08 - .35 * k)
        ms.append(cil(b, b + d * .05, .003, 5).color('#6b7a45'))
        ms.append(hoja_ancha(b + d * .05, d, L, L * .36, rs.uniform(.2, .5), '#2d5a30', '#4f7d3c', 7, 5, .2, .004, i, rs.uniform(-20, 20)))
    return unir(ms)


def matera(r, h, col, tipo='cilindro', tierra='#3a2a1e'):
    p = {'cilindro': [(0, 0), (.92 * r, 0), (.95 * r, .012), (r, h - .012), (.985 * r, h), (.90 * r, h), (.88 * r, h - .06), (0, h - .06)],
         'cono': [(0, 0), (.66 * r, 0), (.70 * r, .012), (r, h - .012), (.985 * r, h), (.90 * r, h), (.87 * r, h - .06), (0, h - .06)]}[tipo]
    return torno(p, 40, quiebre=40).color(col), torno([(.885 * r, h - .055), (0, h - .048)], 26).color(tierra)


def manta(ancho, largo, cae0, cae1, y, seed=0, col='#b98b5e', esp=.012, comba=.016, radio=.05):
    """Manta tendida: a lo largo de x sobre un asiento a altura y (con su comba y cantos redondos), colgando cae0 y cae1 por los lados. Centro en z=0."""
    rs = np.random.RandomState(seed)
    s = np.concatenate([np.linspace(-cae0, 0, 9)[:-1], np.linspace(0, ancho, 19), np.linspace(ancho, ancho + cae1, 9)[1:]])
    v = np.linspace(-largo / 2, largo / 2, 21)
    P = np.zeros((len(s), 21, 3))
    r, hol = radio, .007
    th = np.linspace(0, np.pi / 2, 9)
    izq = np.stack([r - (r + hol) * np.cos(th), y - r + (r + hol) * np.sin(th)], 1)
    u = np.linspace(0, 1, 15)[1:-1]
    cen = np.stack([r + (ancho - 2 * r) * u, y + hol + comba * np.sin(np.pi * u) ** .6], 1)
    der = np.stack([ancho - izq[::-1, 0], izq[::-1, 1]], 1)
    cam = np.vstack([[-hol - .010, y - r - cae0], [-hol, y - r - .06], izq, cen, der, [ancho + hol, y - r - .06], [ancho + hol + .010, y - r - cae1]])
    lon = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(cam, axis=0).T))])
    t = (s - s[0]) / (s[-1] - s[0]) * lon[-1]
    P[:, :, 0], P[:, :, 1], P[:, :, 2] = np.interp(t, lon, cam[:, 0])[:, None], np.interp(t, lon, cam[:, 1])[:, None], v[None]
    fuera = np.clip(np.where(s < 0, -s, np.where(s > ancho, s - ancho, 0)) / .12, 0, 1)
    f = rs.rand(5) * 6.28
    on = .011 * np.sin(v * 34 + f[0]) + .007 * np.sin(v * 61 + f[1])
    P[:, :, 0] += (np.sign(s - ancho / 2) * fuera)[:, None] * (.012 + on[None] * .9)
    P[:, :, 1] += (1 - fuera)[:, None] * (.008 + .005 * np.sin(v * 25 + s[:, None] * 9 + f[2]) + .003 * np.sin(v * 47 - s[:, None] * 15))
    P[:, :, 2] += .010 * np.sin(s * 11 + f[3])[:, None] * (1 - np.abs(v / largo))[None]
    a = rejilla(P)
    if a.n.reshape(P.shape)[len(s) // 2, 10, 1] < 0:
        a.n, a.f = -a.n, a.f[:, ::-1]
    Q = P - a.n.reshape(P.shape) * esp * .5
    b = rejilla(Q)
    b.n, b.f = -a.n, a.f[:, ::-1].copy()
    can = []
    for A, B, d in ((P[:, 0], Q[:, 0], (0, 0, -1)), (P[:, -1], Q[:, -1], (0, 0, 1)), (P[0], Q[0], (0, -1, 0)), (P[-1], Q[-1], (0, -1, 0))):
        c = rejilla(np.stack([A, B], 1))
        if (c.n @ np.array(d, float)).mean() < 0:
            c.n, c.f = -c.n, c.f[:, ::-1]
        can.append(c)
    fl = []
    for e, i in ((-1, 0), (1, -1)):       # flecos
        for t in np.linspace(-largo / 2 + .01, largo / 2 - .01, 34):
            j = int(np.clip(np.searchsorted(v, t), 1, 20))
            p = P[i, j - 1] * (1 - (t - v[j - 1]) / (v[j] - v[j - 1])) + P[i, j] * (t - v[j - 1]) / (v[j] - v[j - 1])
            fl.append(cil(p, p + [rs.randn() * .004, -.045, rs.randn() * .005], .0016, 4, tapas=False))
    return unir(a, b, *can, *fl).color(col)


def anillo_led(S, grupo, c, r, y, it, hab, techo, an=.030, al=.022, lm=1500, cables=3, fase=0.0):
    """Lámpara de anillo: aro metálico con la cara de abajo encendida, colgada de cables finos."""
    x, z = c
    aro = torno([(r - an / 2, .004), (r - an / 2, al), (r + an / 2, al), (r + an / 2, .0), (r + an / 2 - .004, .0), (r + an / 2 - .004, .004)][::-1], 72, quiebre=30)
    k = normal_caras(aro)
    S.add(aro.mover(x, y, z), 'laton', hab=hab, item=it, dens=.4, proxy='nulo')
    d = torno([(r + an / 2 - .004, 0), (r - an / 2, 0)], 72, y=y + .003).mover(x, 0, z)
    d.n[:] = [0, -1, 0]
    q = normal_caras(d)[:, 1] > 0
    d.f[q] = d.f[q][:, ::-1]
    S.add(d, 'led_' + grupo, hab=hab, proxy='nulo', item=it, ocluye=False)
    cb = []
    for i in range(cables):
        a = fase + i * 2 * np.pi / cables
        cb.append(tubo([[x + r * np.cos(a), y + al, z + r * np.sin(a)], [x + .02 * np.cos(a), techo - .03, z + .02 * np.sin(a)]], .0011, 4, tapas=False))
    S.add(unir(cb), 'hierro', hab=hab, proxy='nulo', item=it, ocluye=False)
    n = 10
    for i in range(n):
        a0, a1 = 2 * np.pi * i / n, 2 * np.pi * (i + 1) / n
        S.luz(grupo, 'linea', (x + r * np.cos(a0), y - .002, z + r * np.sin(a0)), fin=(x + r * np.cos(a1), y - .002, z + r * np.sin(a1)), lm=lm / n)


def tele(S, M, w, h, cu, cv, off, it, hab, led, cine, mat, lm=420):
    """Televisor delgado separado del muro, con tira LED por detrás. M mira hacia la sala con w=0 en el muro."""
    a, b, c, d = cu - w / 2, cu + w / 2, cv - h / 2, cv + h / 2
    k = dict(hab=hab, item=it)
    S.add(M.poner(caja(a, b, c, d, off, off + .026, b=.004)), 'negro', dens=.7, **k)
    S.add(M.poner(unir(caja(cu - .30, cu + .30, cv - .22, cv + .16, .0, off, b=.004, sin='-z +z'), caja(a + .25, b - .25, c + .06, cv, off - .02, off, b=.004, sin='+z'))), 'negro', dens=.3, **k)
    q = .007
    S.add(M.poner(plano([a + q, c + q + .004, off + .0265], [w - 2 * q, 0, 0], [0, h - 2 * q - .004, 0], n=[0, 0, 1], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]])), mat, uvo=(0, 0), ocluye=False, **k)
    s, y = .045, off - .010
    p = [(a + s, c + s), (b - s, c + s), (b - s, d - s), (a + s, d - s)]
    fuera = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    tr = []
    for i in range(4):
        (u0, v0), (u1, v1) = p[i], p[(i + 1) % 4]
        L = abs(u1 - u0) + abs(v1 - v0)
        n = M.d(fuera[i][0] * .85, fuera[i][1] * .85, -.55)
        S.luz(led, 'linea', M.p(u0, v0, y), fin=M.p(u1, v1, y), lm=lm * L, mira=n)
        tr.append(caja(min(u0, u1) - .004, max(u0, u1) + .004, min(v0, v1) - .004, max(v0, v1) + .004, y - .001, y + .001, b=0))
    S.add(M.poner(unir(tr)), 'led_' + led, proxy='nulo', ocluye=False, **k)
    S.luz(cine, 'rect', M.p(a + q, c + q, off + .030), lu=M.d(w - 2 * q, 0, 0), lv=M.d(0, h - 2 * q, 0), mira=M.d(0, 0, 1), lm=1000)


def velas(S, x, y, z, hab, it, tam=((.034, .11), (.034, .075), (.034, .05)), sep=.085):
    for i, (r, h) in enumerate(tam):
        S.add(unir(torno([(0, 0), (r * .96, 0), (r, .003), (r, h - .004), (r * .92, h), (0, h - .004)], 24, quiebre=40).color('#f4ead3'), cil([0, h - .004, 0], [.001, h + .008, 0], .0009, 4).color('#2a2a2a')).mover(x + sep * i, y, z + (.02 if i % 2 else -.01)), 'mate', hab=hab, item=it, dens=.5)


def charola(S, x, y, z, w, d, hab, it, mat='laton', ang=0):
    m = unir(caja(-w / 2, w / 2, 0, .006, -d / 2, d / 2, b=.002), *[caja(a, b, .004, .026, c, e, b=.0015, sin='-y') for a, b, c, e in ((-w / 2, w / 2, -d / 2, -d / 2 + .004), (-w / 2, w / 2, d / 2 - .004, d / 2), (-w / 2, -w / 2 + .004, -d / 2, d / 2), (w / 2 - .004, w / 2, -d / 2, d / 2))])
    S.add(m.girar('y', ang).mover(x, y, z), mat, hab=hab, item=it, dens=.5)


def tapete(S, x0, x1, z0, z1, mat, it, hab, e=.014, uvs=True, dens=.9):
    """Tapete de pelo corto con borde redondeado."""
    S.add(losa(shbox(x0, z0, x1, z1).buffer(-.012).buffer(.012), 0, e, .006, 'l'), mat, hab=hab, item=it, dens=.4)
    a = x0 + .006, x1 - .006, z0 + .006, z1 - .006
    S.add(plano([a[0], e, a[2]], [a[1] - a[0], 0, 0], [0, 0, a[3] - a[2]], n=[0, 1, 0], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]] if uvs else None), mat, hab=hab, item=it, dens=dens, uvo=(0, 0) if uvs else None)

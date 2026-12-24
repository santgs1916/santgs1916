"""Piezas de carpintería (puertas con marco, cajones, cuerpos) y objetos sueltos."""
from escena import *

CREMA = '#f3eee4'
BLANCO = '#f6f5f2'
MELA = '#efece6'


def frente_marco(w, h, t, dents, prof=0.007, b=0.0025, veta=None):
    """Frente con tableros hundidos. Devuelve (cara visible, resto). Local: 0..w, 0..h, z 0..t"""
    bb = b if t > 0 else 0.0
    ext = [(bb, bb), (w - bb, bb), (w - bb, h - bb), (bb, h - bb)]
    hol = [[(u0, v0), (u1, v0), (u1, v1), (u0, v1)] for u0, v0, u1, v1 in dents]
    ms = [cara_poligono(Polygon(ext, hol), 2, t, 1)]
    q = prof * 0.8
    for u0, v0, u1, v1 in dents:
        A = np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        B = np.array([(u0 + q, v0 + q), (u1 - q, v0 + q), (u1 - q, v1 - q), (u0 + q, v1 - q)])
        for i in range(4):
            j = (i + 1) % 4
            v = np.array([[*A[i], t], [*A[j], t], [*B[j], t - prof], [*B[i], t - prof]])
            n = normal(np.cross(v[1] - v[0], v[2] - v[0]))
            f = [[0, 1, 2], [0, 2, 3]]
            if n[2] < 0:
                n = -n
                f = [[0, 2, 1], [0, 3, 2]]
            ms.append(Malla(v, np.tile(n, (4, 1)), v[:, :2], f))
        ms.append(cara_poligono(Polygon(B), 2, t - prof, 1))
    if t > 0:
        O = np.array([(0, 0), (w, 0), (w, h), (0, h)], float)
        I = np.array(ext)
        for i in range(4):
            j = (i + 1) % 4
            d = normal(O[j] - O[i])
            nn = np.array([d[1], -d[0], 0])
            v = np.array([[*O[i], t - bb], [*O[j], t - bb], [*I[j], t], [*I[i], t]])
            f = np.array([[0, 1, 2], [0, 2, 3]])
            if np.cross(v[1] - v[0], v[2] - v[0])[2] < 0:
                f = f[:, ::-1]
            ms.append(Malla(v, np.array([nn, nn, [0, 0, 1], [0, 0, 1]]), v[:, :2], f))
    fr = unir(ms)
    if veta:
        fr.uv = uv_eje(fr.v, 2, veta)
    if t <= 0:
        return fr, None
    re = caja(0, w, 0, h, 0, t - bb, b=0, sin='+z', veta=veta)
    return fr, re


def perilla(r=0.0125):
    return torno([(0.0055, 0), (0.0045, 0.011), (r * .85, 0.015), (r, 0.020), (r * .85, 0.0255), (0.0, 0.027)], 14, quiebre=50).girar('x', 90)


def tirador(L, vertical=False, r=0.005, sep=0.03):
    p = [[-L / 2, 0, 0], [-L / 2, 0, sep], [L / 2, 0, sep], [L / 2, 0, 0]]
    m = unir(cil(p[1], p[2], r, 10), cil([-L / 2 + 0.02, 0, 0], [-L / 2 + 0.02, 0, sep], r * .8, 8, tapas=False),
             cil([L / 2 - 0.02, 0, 0], [L / 2 - 0.02, 0, sep], r * .8, 8, tapas=False))
    return m.girar('z', 90) if vertical else m


def cuerpo(S, M, w, h, d, item, hab, cfg=1, entre=(), mat='melamina', t=0.018, dens=0.45, color=None, veta=None, frente=True, retiro=0.03, techo=True):
    """Interior de un mueble: fondo, costados, piso, techo (si lo lleva) y entrepaños. Origen abajo-izquierda-frente, hacia -w."""
    k = dict(cfg=cfg, item=item, hab=hab, dens=dens)
    P = lambda *a, **q: S.add(M.poner(_tinte(plano(*a, **q), color, veta)), mat, **k)
    P([t, t, -d + 0.006], [w - 2 * t, 0, 0], [0, h - 2 * t, 0], n=[0, 0, 1])
    P([t, t, -d], [0, 0, d], [0, h - 2 * t, 0], n=[1, 0, 0])
    P([w - t, t, -d], [0, 0, d], [0, h - 2 * t, 0], n=[-1, 0, 0])
    P([t, t, -d], [w - 2 * t, 0, 0], [0, 0, d], n=[0, 1, 0])
    if techo:
        P([t, h - t, -d], [w - 2 * t, 0, 0], [0, 0, d], n=[0, -1, 0])
    if frente:
        f = cara_poligono(Polygon([(0, 0), (w, 0), (w, h), (0, h)], [[(t, t), (w - t, t), (w - t, h - t), (t, h - t)]]), 2, 0, 1)
        S.add(M.poner(_tinte(f, color, veta)), mat, **k)
    for v in entre:
        S.add(M.poner(_tinte(caja(t, w - t, v - t / 2, v + t / 2, -d + 0.008, -retiro, b=0.0015, sin='-x +x -z', veta=veta), color)), mat, **k)


def _tinte(m, color, veta=None):
    if color is not None:
        m.color(color)
    return m


def hoja_mueble(S, M, id, nombre, u0, u1, v0, v1, lado, item, hab_n, hab, cfg=1, ang=87, estilo='marco', mat='laca', pom=None,
                t=0.02, color=None, veta=None, marco=0.055, pom_mat='acero_osc', pom_malla=None, w0=0.0, inv_cfg=None):
    """Puerta batiente de mueble. lado: bisagra 'izq','der','arriba','abajo'."""
    g = 0.0015
    a, b, c, d = u0 + g, u1 - g, v0 + g, v1 - g
    w, h = b - a, d - c
    dent = [(marco, marco, w - marco, h - marco)] if estilo == 'marco' else []
    fr, re = frente_marco(w, h, t, dent, veta=veta)
    zf = w0 + t
    q = t / 2          # bisagra oculta: abierta a 90° la hoja queda dentro del ancho de su mueble
    if lado == 'izq':
        piv, eje, an = (a + q, c, zf - q), (0, 1, 0), -ang
    elif lado == 'der':
        piv, eje, an = (b - q, c, zf - q), (0, 1, 0), ang
    elif lado == 'abajo':
        piv, eje, an = (a, c + q, zf - q), (1, 0, 0), ang
    else:
        piv, eje, an = (a, d - q, zf - q), (1, 0, 0), -ang
    nd = S.giro(id, nombre, M.p(*piv), M.d(*eje), an, hab_n, cfg=cfg)
    S.add(M.poner(_tinte(fr.mover(a, c, w0), color)), mat, nodo=nd, hab=hab, item=item, dens=0.9)
    S.add(M.poner(_tinte(re.mover(a, c, w0), color)), mat, nodo=nd, hab=hab, item=item, cfg=cfg, dens=0.45)
    if pom:
        pm = pom_malla.copia() if pom_malla is not None else perilla()
        S.add(M.poner(pm.mover(pom[0], pom[1], zf)), pom_mat, nodo=nd, hab=hab, item=item, proxy='nulo')
    return nd


def cajon(S, M, id, nombre, u0, u1, v0, v1, d, item, hab_n, hab, cfg=1, estilo='marco', mat='laca', pom=None, t=0.02, color=None, veta=None,
          marco=0.05, pom_mat='acero_osc', pom_malla=None, dentro=None, ext=None, mat_c='melamina', color_c=None, holgura=0.035, w0=0.0, alto_c=None):
    g = 0.0015
    a, b, c, e = u0 + g, u1 - g, v0 + g, v1 - g
    w, h = b - a, e - c
    dent = [(marco, marco, w - marco, h - marco)] if estilo == 'marco' and h > 2.6 * marco else []
    fr, re = frente_marco(w, h, t, dent, veta=veta)
    ext = ext or d * 0.78
    nd = S.desliza(id, nombre, M.d(0, 0, ext), hab_n, cfg=cfg)
    S.add(M.poner(_tinte(fr.mover(a, c, w0), color)), mat, nodo=nd, hab=hab, item=item, dens=0.9)
    S.add(M.poner(_tinte(re.mover(a, c, w0), color)), mat, nodo=nd, hab=hab, item=item, cfg=cfg, dens=0.45)
    # caja del cajón
    q0, q1 = u0 + 0.024, u1 - 0.024
    y0 = v0 + 0.018
    y1 = y0 + (alto_c or max(0.05, h - 0.018 - holgura))
    e_ = 0.012
    k = dict(nodo=nd, hab=hab, item=item, cfg=cfg, dens=0.45)
    ms = [caja(q0, q0 + e_, y0, y1, -d, w0, b=0.0015, sin='+z'), caja(q1 - e_, q1, y0, y1, -d, w0, b=0.0015, sin='+z'),
          caja(q0 + e_, q1 - e_, y0, y1, -d, -d + e_, b=0.0015, sin='-x +x'), caja(q0 + e_, q1 - e_, y0, y0 + 0.008, -d + e_, w0, b=0, sin='-x +x -z +z')]
    S.add(M.poner(_tinte(unir(ms), color_c)), mat_c, **k)
    if pom:
        pts = pom if isinstance(pom[0], (tuple, list)) else [pom]
        for p in pts:
            pm = pom_malla.copia() if pom_malla is not None else perilla()
            S.add(M.poner(pm.mover(p[0], p[1], w0 + t)), pom_mat, nodo=nd, hab=hab, item=item, proxy='nulo')
    if dentro:
        dentro(S, M, nd, (q0 + e_, q1 - e_, y0 + 0.008, y1, -d + e_, w0 - 0.004), cfg)
    return nd


# ------------------------------------------------------------------ objetos (origen en la base, centro)
def plato(r=0.13, h=0.02):
    return torno([(0, 0), (r * .55, 0), (r * .66, h * .35), (r, h * .86), (r * .985, h), (r * .64, h * .5), (r * .5, h * .22), (0, h * .22)], 26, quiebre=60)


def pila_platos(n=6, r=0.13, paso=0.011):
    p = [(0, 0), (r * .55, 0)]
    for i in range(n):
        y = i * paso
        p += [(r * .74, y + 0.006), (r, y + 0.0155), (r, y + 0.0185), (r * .78, y + 0.0125)] if i < n - 1 else [(r * .74, y + 0.006), (r, y + 0.0155), (r * .985, y + 0.019), (r * .64, y + 0.0095), (r * .5, y + 0.004), (0, y + 0.004)]
    return torno(p, 26, quiebre=50)


def cuenco(r=0.08, h=0.06, e=0.004):
    t = np.linspace(0, 1, 8)
    ex = [(r * .42, 0)] + [(r * (.42 + .58 * np.sin(k * np.pi / 2) ** .9), h * (0.06 + .94 * (1 - np.cos(k * np.pi / 2)) ** .9)) for k in t]
    inn = [(max(0, x - e), max(y, e) if i > 1 else e) for i, (x, y) in enumerate(ex)][::-1]
    return torno([(0, 0)] + ex + inn[:-1] + [(0, e)], 26, quiebre=55)


def vaso(r=0.034, h=0.11, e=0.0018, r0=None):
    r0 = r0 or r * .84
    return torno([(0, 0), (r0, 0), (r, h), (r - e, h), (r0 - e, 0.006), (0, 0.006)], 18, quiebre=30)


def copa(r=0.036, h=0.19):
    return torno([(0, 0), (0.032, 0.001), (0.03, 0.004), (0.005, 0.009), (0.0035, 0.04), (0.004, 0.085), (0.016, 0.097), (r, 0.125), (r * 1.02, 0.15), (r * .86, h), (r * .82, h), (r * .97, 0.15), (r * .94, 0.127), (0.012, 0.1), (0, 0.099)], 18, quiebre=50)


def taza(r=0.04, h=0.085):
    m = torno([(0, 0), (r * .86, 0), (r, 0.01), (r, h), (r - .003, h), (r - .004, 0.008), (0, 0.006)], 20, quiebre=40)
    a = arco([r - 0.002, h * .5, 0], h * .28, -80, 80, 9, 'xy')
    return unir(m, tubo(a, 0.0045, 7))


def olla(r=0.1, h=0.11, tapa=True, mango=False):
    ms = [torno([(0, 0), (r * .97, 0), (r, 0.006), (r, h), (r + .004, h + .002), (r - .003, h), (r - .003, 0.008), (0, 0.006)], 28, quiebre=30)]
    if tapa:
        ms.append(torno([(r + .002, h), (r + .002, h + .006), (r * .8, h + .018), (r * .3, h + .03), (0.012, h + .032), (0.01, h + .045), (0.02, h + .05), (0.02, h + .058), (0, h + .06)], 28, quiebre=40))
    if mango:
        ms.append(tubo(suave([[r, h * .8, 0], [r + .05, h * .86, 0], [r + .2, h * .95, 0]], 8), [0.006, .008, .01, .011, .011, .011, .010, .008], 8))
    else:
        for s in (0, 180):
            ms.append(tubo(arco([r, h * .78, 0], 0.022, -90, 90, 8, 'xz'), 0.004, 6).girar('y', s))
    return unir(ms)


def sarten(r=0.12, h=0.045):
    return unir(torno([(0, 0), (r * .78, 0), (r, h), (r - .003, h), (r * .77, 0.004), (0, 0.004)], 26, quiebre=30),
                tubo(suave([[r - .01, h * .8, 0], [r + .06, h * 1.3, 0], [r + .19, h * 1.55, 0]], 7), [.007, .009, .011, .012, .012, .011, .008], 8))


def frasco(r=0.042, h=0.13, lleno=0.8, col='#c98f4f', tapa='#6b4a2e'):
    v = torno([(0, 0), (r * .95, 0), (r, 0.006), (r, h * .86), (r * .82, h * .95), (r * .8, h)], 18, quiebre=30)
    c = torno([(0, 0.003), (r * .93, 0.003), (r * .955, h * .84 * lleno), (0, h * .86 * lleno)], 18, quiebre=30).color(col)
    t = torno([(r * .9, h * .95), (r * .9, h + .012), (r * .86, h + .016), (0, h + .016)], 18, quiebre=30).color(tapa)
    return v, unir(c, t)


def botella(h=0.28, r=0.036, cuello=0.013, col='#3c5a35', tapa='#7a1f1f', etiqueta='#efe6d2'):
    m = torno([(0, 0), (r * .93, 0), (r, 0.006), (r, h * .56), (r * .86, h * .64), (cuello, h * .76), (cuello, h * .93)], 18, quiebre=35).color(col)
    t = torno([(cuello * 1.15, h * .9), (cuello * 1.15, h), (0, h)], 14, quiebre=30).color(tapa)
    e = torno([(r * 1.012, h * .16), (r * 1.012, h * .46)], 18).color(etiqueta)
    return unir(m, t, e)


def lata(r=0.037, h=0.1, col='#b5402f'):
    return unir(torno([(r * 1.003, 0.004), (r * 1.003, h - .004)], 18).color(col),
                torno([(0, 0), (r, 0), (r, 0.004)], 18, quiebre=30).color('#c9c9c6'), torno([(r, h - .004), (r, h), (r * .92, h), (r * .9, h - .003), (0, h - .003)], 18, quiebre=30).color('#d5d5d2'))


def paquete(w, h, d, col='#d9a441', banda='#ffffff', alto=.34):
    m = [caja(-w / 2, w / 2, 0, h, -d / 2, d / 2, b=0.0015).color(col)]
    if banda:
        m.append(caja(-w / 2 - .0006, w / 2 + .0006, h * .42, h * (.42 + alto), -d / 2 - .0006, d / 2 + .0006, b=0, sin='-y +y').color(banda))
        m.append(caja(-w * .3, w * .3, h * .48, h * (.36 + alto), d / 2 + .0006, d / 2 + .0011, b=0, sin='-y +y -x +x -z').color(np.array(hexrgb(col)) * .7))
    return unir(m)


def libro(h=0.21, d=0.15, e=0.025, col='#8a3b2a'):
    """Libro de pie, lomo mirando a +z."""
    return unir(caja(-e / 2, -e / 2 + .002, 0, h, -d / 2, d / 2, b=.0005, color=col), caja(e / 2 - .002, e / 2, 0, h, -d / 2, d / 2, b=.0005, color=col),
                caja(-e / 2, e / 2, 0, h, d / 2 - .002, d / 2, b=.0008, color=col), caja(-e / 2 + .002, e / 2 - .002, .003, h - .003, -d / 2 + .004, d / 2 - .002, b=0, color='#efe8d8'))


def cubierto(tipo, L=0.19):
    ms = [caja(-.005, .005, 0, .0025, 0, L * .62, b=.001)]
    if tipo == 'cuchillo':
        ms.append(caja(-.008, .008, 0, .002, L * .6, L * 1.1, b=.0008))
    elif tipo == 'tenedor':
        ms.append(caja(-.011, .011, 0, .0025, L * .6, L * .78, b=.001))
        for x in (-.009, -.003, .003, .009):
            ms.append(caja(x - .0015, x + .0015, 0, .002, L * .77, L, b=.0004))
    else:
        ms.append(esfera((0, .003, L * .82), .017, 12, 6, ry=.004).escalar(1, 1, 1))
    return unir(ms)


def prenda(alto=0.8, fondo=0.44, esp=0.05, seed=0, hombro=0.09):
    """Prenda colgada vista de canto; centro del gancho en el origen, cuelga hacia -y. fondo en z, espesor en x."""
    rs = np.random.RandomState(seed)
    ph = rs.rand(6) * 6.28
    nt, nh = 26, 12
    th = np.linspace(0, 2 * np.pi, nt + 1)
    y = np.concatenate([[0, .015, .04, hombro], np.linspace(hombro + .08, alto, nh - 4)])
    P = np.zeros((nt + 1, nh, 3))
    for j, yy in enumerate(y):
        k = min(1, yy / hombro)
        a = fondo / 2 * (0.16 + .84 * k ** .8) * (1 - .05 * np.sin(yy * 5 + ph[0]))
        g = esp / 2 * (0.35 + .65 * k)
        ond = 1 + .32 * k * np.sin(3 * th + ph[1] + yy * 2) * np.minimum(1, yy * 2) + .16 * k * np.sin(5 * th + ph[2] - yy * 3)
        P[:, j, 2] = a * np.cos(th)
        P[:, j, 0] = g * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** .7 * ond
        P[:, j, 1] = -yy + .012 * k * np.sin(2 * th + ph[3]) * (yy / alto)
    P[-1] = P[0]
    m = rejilla(P, cerrada_u=True)
    c = m.v[m.f].mean(1) - np.array([0, 0, 0]) * 1.0
    c[:, 1] = 0
    if (np.einsum('ij,ij->i', normal_caras(m), c)).mean() < 0:
        m.n = -m.n
        m.f = m.f[:, ::-1]
    # tapa inferior
    q = P[:-1, -1]
    ce = q.mean(0)
    v = np.vstack([ce, q])
    f = np.array([[0, 1 + i, 1 + (i + 1) % nt] for i in range(nt)])
    if np.cross(v[f[0, 1]] - v[0], v[f[0, 2]] - v[0])[1] > 0:
        f = f[:, ::-1]
    return unir(m, Malla(v, np.tile([0, -1, 0], (len(v), 1)), v[:, [0, 2]], f))


def gancho():
    return unir(tubo(np.vstack([arco([0, .045, 0], .02, 200, -20, 9, 'zy'), [[0, .025, 0.012], [0, .0, 0]]]), .0016, 5),
                tubo(suave([[0, -.06, -.19], [0, -.004, 0], [0, -.06, .19]], 7), .004, 6))


def zapato(col='#3a2c24', suela='#e9e6df', L=0.27, izq=1):
    """Zapato bajo, punta hacia +z."""
    n = 15
    t = np.linspace(0, 1, n)
    an = .036 + .012 * np.sin(np.pi * np.clip(t * 1.05 - .12, 0, 1)) ** 1.2
    an[0] *= .72
    an[-1] *= .55
    al = np.interp(t, [0, .12, .35, .55, .8, 1], [.062, .072, .066, .052, .036, .022])
    th = np.linspace(0, np.pi, 11)
    P = np.zeros((11, n, 3))
    for j in range(n):
        P[:, j, 0] = an[j] * np.cos(th) + izq * .006 * np.sin(np.pi * t[j])
        P[:, j, 1] = .018 + al[j] * np.sin(th) ** .75
        P[:, j, 2] = (t[j] - .5) * L
    m = rejilla(P)
    if (normal_caras(m)[:, 1]).mean() < 0:
        m.n = -m.n
        m.f = m.f[:, ::-1]
    m.color(col)
    pol = [(an[j] * 1.06 + izq * .006 * np.sin(np.pi * t[j]), (t[j] - .5) * L * 1.03) for j in range(n)] + [(-an[j] * 1.06 + izq * .006 * np.sin(np.pi * t[j]), (t[j] - .5) * L * 1.03) for j in range(n - 1, -1, -1)]
    s = extruir(pol, .02).color(suela)
    return unir(m, s)


def par_zapatos(**k):
    return unir(zapato(izq=1, **k).mover(-.055), zapato(izq=-1, **k).mover(.055))


def doblez(w, e, d):
    """Paño doblado: canto redondo hacia +z y hacia -z, liviano en triángulos."""
    r = e / 2
    t = np.radians(np.linspace(-90, 90, 6))
    p = [(d / 2 - r + r * np.cos(q), r + r * np.sin(q)) for q in t] + [(-d / 2 + r - r * np.cos(q), r - r * np.sin(q)) for q in np.radians(np.linspace(-90, 90, 6))]
    p = np.array(p + p[:1])
    x = np.array([-w / 2, -w / 2 + .006, 0, w / 2 - .006, w / 2])
    k = np.array([.86, 1, 1.03, 1, .86])
    P = np.zeros((len(p), 5, 3))
    for j in range(5):
        P[:, j, 0] = x[j]
        P[:, j, 1] = r + (p[:, 1] - r) * k[j]
        P[:, j, 2] = p[:, 0] * (1 - .02 * (1 - k[j]) / .14)
    m = rejilla(P, cerrada_u=True)
    c = m.v[m.f].mean(1) - np.array([0, r, 0])
    if np.einsum('ij,ij->i', normal_caras(m), c).mean() < 0:
        m.n, m.f = -m.n, m.f[:, ::-1]
    ms = [m]
    for j, sg in ((0, -1), (4, 1)):
        q = P[:-1, j]
        v = np.vstack([q.mean(0), q])
        n = len(q)
        f = np.array([[0, 1 + i, 1 + (i + 1) % n] for i in range(n)])
        g = np.cross(v[f[0, 1]] - v[0], v[f[0, 2]] - v[0])
        ms.append(Malla(v, np.tile([sg, 0, 0], (n + 1, 1)), v[:, [2, 1]], f if g[0] * sg > 0 else f[:, ::-1]))
    return unir(ms)


def toalla(w=.3, d=.22, n=3, e=.03, cols=('#e9e4da',)):
    return unir([doblez(w, e * 1.04, d).mover(0, e * i, 0).color(cols[i % len(cols)]) for i in range(n)])


# ------------------------------------------------------------------ plantas
def hoja_cinta(base, dire, L, an, cae, col0, col1, n=6, seed=0, pliegue=.25):
    """Hoja en forma de cinta que sale de base hacia dire y se dobla por su peso."""
    d = normal(np.asarray(dire, float))
    hz = np.array([d[0], 0, d[2]])
    hz = hz / max(np.linalg.norm(hz), 1e-6)
    t = np.linspace(0, 1, n)
    c = np.asarray(base, float) + d * (L * t)[:, None]
    c[:, 1] -= cae * L * t ** 2.2
    c += hz * (cae * L * .25 * t ** 2)[:, None]
    lat = normal(np.cross(np.gradient(c, axis=0), [0, 1, 0.001]))
    up = normal(np.cross(lat, np.gradient(c, axis=0)))
    w = an * np.sin(np.pi * np.clip(t * .93 + .07, 0, 1)) ** .55 * (1 - t ** 6)
    P = np.zeros((3, n, 3))
    P[0] = c - lat * w[:, None] + up * (w * pliegue)[:, None]
    P[1] = c
    P[2] = c + lat * w[:, None] + up * (w * pliegue)[:, None]
    m = rejilla(P)
    if m.n[:, 1].mean() < 0:
        m.n = -m.n
        m.f = m.f[:, ::-1]
    C = hexrgb(col0)[None] * (1 - t[:, None]) + hexrgb(col1)[None] * t[:, None]
    m.c = np.tile(C, (3, 1))
    return m


def dracena(h=0.55, n=70, L=0.42, seed=3, col0='#2f4a2a', col1='#6d8a55'):
    rs = np.random.RandomState(seed)
    ms = [tubo(suave([[0, 0, 0], [.012, h * .3, .01], [0, h * .62, 0]], 6), [.016, .014, .013, .012, .011, .01], 8).color('#7a6448')]
    for i in range(n):
        k = i / n
        a = i * 2.39996 + rs.rand() * .3
        el = np.radians(84 - 92 * (1 - k) ** .8 + rs.randn() * 5)
        y = h * (.42 + .22 * k)
        d = [np.cos(a) * np.cos(el), np.sin(el), np.sin(a) * np.cos(el)]
        ms.append(hoja_cinta([0, y, 0], d, L * (.8 + .35 * rs.rand()), .011, .35 + .5 * (1 - k), col0, col1, 6))
    return unir(ms)


def arbusto(R=0.34, n=420, seed=5, L=0.15, an=.016, cols=(('#47702c', '#86a94a'), ('#5b8436', '#a6c163'), ('#38591f', '#6f9440'))):
    rs = np.random.RandomState(seed)
    ms = []
    for i in range(n):
        u = rs.rand() * 2 - .72
        u = np.clip(u, -.8, .98)
        a = rs.rand() * 6.283
        q = np.sqrt(1 - u * u)
        d = np.array([q * np.cos(a), u, q * np.sin(a)])
        r = R * (.42 + .5 * rs.rand() ** .5)
        b = d * r * np.array([1, .95, 1])
        dd = normal(d + rs.randn(3) * .45 + np.array([0, .25, 0]))
        c = cols[rs.randint(len(cols))]
        f = .55 + .45 * (r / R)
        ms.append(hoja_cinta(b, dd, L * (.7 + .6 * rs.rand()), an * (.8 + .5 * rs.rand()), .35, c[0], c[1], 4))
        ms[-1].c *= f
    return unir(ms)


def flor(tipo, col, r=.022):
    ms = []
    if tipo == 'tulipan':
        for i in range(6):
            a = i * 60
            t = np.linspace(0, 1, 5)
            w = r * .62 * np.sin(np.pi * np.clip(t * .85 + .12, 0, 1))
            c = np.stack([r * (.25 + .62 * np.sin(np.pi * t * .62)), t * r * 2.3, 0 * t], 1)
            P = np.stack([c - np.array([0, 0, 1]) * w[:, None], c + np.array([r * .12, 0, 0]), c + np.array([0, 0, 1]) * w[:, None]], 0)
            m = rejilla(P, dos=False)
            if (m.n[:, 0]).mean() < 0:
                m.n = -m.n
                m.f = m.f[:, ::-1]
            ms.append(m.girar('y', a))
    else:  # rosa
        for k, (rr, h, n) in enumerate(((.35, 1.25, 3), (.65, 1.15, 5), (1.0, .95, 6))):
            for i in range(n):
                t = np.linspace(-1, 1, 5)
                s = np.linspace(0, 1, 4)
                P = np.zeros((5, 4, 3))
                for ii, tt in enumerate(t):
                    an = tt * np.pi / n * 1.25
                    P[ii, :, 0] = r * rr * (.55 + .55 * s ** 1.5) * np.cos(an)
                    P[ii, :, 2] = r * rr * (.55 + .55 * s ** 1.5) * np.sin(an)
                    P[ii, :, 1] = r * h * s * (1 - .18 * tt * tt)
                m = rejilla(P)
                if (m.n[:, 0]).mean() < 0:
                    m.n = -m.n
                    m.f = m.f[:, ::-1]
                m.girar('y', i * 360 / n + k * 25)
                ms.append(m)
    return unir(ms).color(col)

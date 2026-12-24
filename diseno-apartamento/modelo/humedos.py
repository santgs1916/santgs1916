"""Baño y clóset de ropas."""
from muebles_base import *


def dibujar(S):
    bano(S)
    lavanderia(S)


def seccion(secs, seg=36, tapa=True):
    """Superficie por secciones (y, cx, cz, rx, rz, potencia)."""
    th = np.linspace(0, 2 * np.pi, seg + 1)
    P = np.zeros((seg + 1, len(secs), 3))
    for j, (y, cx, cz, rx, rz, p) in enumerate(secs):
        c, s = np.cos(th), np.sin(th)
        P[:, j, 0] = cx + rx * np.sign(c) * np.abs(c) ** (2 / p)
        P[:, j, 2] = cz + rz * np.sign(s) * np.abs(s) ** (2 / p)
        P[:, j, 1] = y
    m = rejilla(P, cerrada_u=True)
    c = m.v[m.f].mean(1) - P.reshape(-1, 3).mean(0)
    c[:, 1] = 0
    if np.einsum('ij,ij->i', normal_caras(m), c).mean() < 0:
        m.n = -m.n
        m.f = m.f[:, ::-1]
    return m


def ovalo(rx, rz, cz, p=2.6, n=40, recorte=None):
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    q = np.stack([rx * np.sign(c) * np.abs(c) ** (2 / p), cz + rz * np.sign(s) * np.abs(s) ** (2 / p)], 1)
    if recorte is not None:
        q[:, 1] = np.maximum(q[:, 1], recorte)
    return Polygon(q).buffer(0)


def bano(S):
    k = dict(hab='bano')
    # --- mueble de lavamanos (mira al oeste)
    it = S.item('lavamanos', 'Lavamanos con mueble', 'Cerámica blanca rectangular sobre mueble blanco de dos puertas. 80 cm.', 'bano')
    M = Marco('O', (3.635, 0, 6.60))
    w, h, d = .80, .80, .495
    S.add(M.poner(unir(caja(0, .018, .10, h, -d, 0, b=.001, sin='-x +y'), caja(w - .018, w, .10, h, -d, 0, b=.002, sin='+y'), caja(0, w, 0, .10, -d, -.05, b=0, sin='-y +y -z'))), 'laca', item=it, dens=.8, **k)
    m = Marco('O', (3.635, .10, 6.60))
    cuerpo(S, m, w, h - .104, d, it, 'bano')
    hoja_mueble(S, m, 'lavamanos_1', 'Mueble del lavamanos', 0, w / 2, 0, h - .104, 'izq', it, 'bano', 'bano', pom=(w / 2 - .03, h - .16))
    hoja_mueble(S, m, 'lavamanos_2', 'Mueble del lavamanos', w / 2, w, 0, h - .104, 'der', it, 'bano', 'bano', pom=(w / 2 + .03, h - .16))
    x0, x1, z0, z1 = 3.60, 4.133, 6.59, 7.41
    bx0, bx1, bz0, bz1 = 3.675, 3.985, 6.72, 7.24
    S.add(losa(Polygon([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [[(bx0, bz0), (bx1, bz0), (bx1, bz1), (bx0, bz1)]]), h, h + .055, .006), 'loza', item=it, dens=1.0, **k)
    P = []
    n1, n2 = 14, 9
    for i, u in enumerate(np.linspace(0, 1, n1)):
        P.append([])
        for v in np.linspace(0, 1, n2):
            f = min(1, 4.2 * min(u, 1 - u)) ** .55 * min(1, 3.2 * min(v, 1 - v)) ** .55
            P[-1].append([bx0 + (bx1 - bx0) * v, h + .052 - .125 * f, bz0 + (bz1 - bz0) * u])
    b = rejilla(np.array(P))
    if b.n[:, 1].mean() < 0:
        b.n = -b.n
        b.f = b.f[:, ::-1]
    S.add(b, 'loza', item=it, dens=.9, **k)
    S.add(torno([(0, .003), (.02, .003), (.022, 0)], 18).mover(3.85, h - .072, 6.98), 'acero', item=it, proxy='nulo', **k)
    g = unir(torno([(0, 0), (.026, 0), (.026, .008), (.019, .014), (.0185, .13), (.014, .137), (0, .138)], 20, quiebre=40), tubo(suave([[-.0, .10, 0], [-.06, .115, 0], [-.115, .105, 0], [-.122, .085, 0]], 10), .0105, 10), tubo(suave([[0, .138, 0], [.0, .155, 0], [-.03, .172, 0], [-.075, .18, 0]], 8), .006, 8))
    S.add(g.mover(4.045, h + .055, 6.98), 'acero', item=it, proxy='nulo', **k)
    sif = [cil([3.85, .74, 6.98], [3.85, .64, 6.98], .016, 10), torno([(0, 0), (.032, 0), (.032, .06), (.018, .07)], 16, quiebre=35).mover(3.85, .565, 6.98), tubo(suave([[3.85, .62, 6.98], [3.93, .62, 6.98], [4.0, .58, 6.98], [4.12, .58, 6.98]], 10), .015, 9)]
    S.add(unir(sif), 'acero', item=it, proxy='nulo', cfg=1, **k)
    S.proxy('p_lm', (3.9, .30, 7.0), .15, cfg=1)
    ob = [toalla(.30, .24, 4, .035, ('#f1efe9', '#c9d2cf', '#f1efe9', '#b9a98f')).girar('y', 90).mover(3.88, .12, 7.21)] + [torno([(.02, 0), (.055, 0), (.055, .10), (.02, .10), (.02, 0)], 20, quiebre=30).color('#fbfaf6').mover(3.80 + .0 * i, .12 + .102 * i, 6.74) for i in range(2)] + [torno([(.02, 0), (.055, 0), (.055, .10), (.02, .10), (.02, 0)], 20, quiebre=30).color('#fbfaf6').mover(3.93, .12, 6.74)] + \
         [botella(.22, .034, .012, '#5fa3b8', '#ffffff', '#dfeff3').mover(4.05, .12, 6.86), botella(.20, .036, .012, '#f0f0ee', '#3b8a5a', '#9fd0b2').mover(4.05, .12, 6.95)]
    S.add(unir(ob), 'mate', item=it, proxy='p_lm', cfg=1, **k)
    it = S.item('jabonera', 'Dispensador y vaso', 'Sobre el lavamanos.', 'bano')
    S.add(unir(torno([(0, 0), (.03, 0), (.031, .006), (.031, .10), (.02, .115), (.009, .118), (.009, .135)], 18, quiebre=40), tubo([[0, .13, 0], [0, .152, 0], [-.035, .155, 0]], .004, 6)).color('#4b453f').mover(4.05, h + .055, 7.32), 'loza', item=it, dens=.6, **k)
    S.add(unir(vaso(.032, .095).color('#e9e2d6')).mover(4.06, h + .055, 6.66), 'loza', item=it, dens=.5, **k)
    S.add(unir([cil([4.06, h + .06, 6.66], [4.06 + .02 * s, h + .055 + .185, 6.66 + .015 * s], .0035, 6).color(c) for s, c in ((-1, '#2f8fa3'), (1, '#c94f3d'))]), 'plastico', item=it, proxy='nulo', **k)
    it = S.item('espejo', 'Espejo', 'De 82 × 95 cm sobre el lavamanos.', 'bano')
    S.add(caja(4.115, 4.134, 1.03, 1.98, 6.60, 7.42, b=.002, sin='+x -x'), 'acero_mate', item=it, dens=.4, **k)
    S.add(plano([4.115, 1.032, 6.602], [0, 0, .816], [0, .946, 0], n=[-1, 0, 0], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]]), 'espejo', item=it, uvo=(0, 0), dens=.4, **k)
    # --- toalla de rayas
    it = S.item('toalla', 'Toalla de rayas', 'Blanca con rayas café vino, colgada al lado del lavamanos.', 'bano')
    zc = 7.60
    S.add(unir(cil([4.075, 1.26, zc - .17], [4.075, 1.26, zc + .17], .007, 10), *[unir(cil([4.075, 1.26, zc + s * .16], [4.13, 1.26, zc + s * .16], .006, 8), cil([4.127, 1.26, zc + s * .16], [4.135, 1.26, zc + s * .16], .018, 14)) for s in (-1, 1)]), 'acero', item=it, proxy='nulo', **k)
    nu, nv = 41, 41
    P = np.zeros((nu, nv, 3))
    for i, u in enumerate(np.linspace(-1, 1, nu)):
        for j, v in enumerate(np.linspace(0, 1, nv)):
            if v < .5:
                y, x = 1.26 - .60 * (1 - v / .5), 4.060
            else:
                y, x = 1.26 - .46 * ((v - .5) / .5), 4.092
            y += .010 * np.cos(np.clip((v - .5) * 14, -np.pi / 2, np.pi / 2))
            x = 4.075 + (x - 4.075) * min(1, abs(v - .5) * 14)
            pl = .0055 * np.sin(u * 5.2 + 1 + .5 * v) * min(1, abs(v - .5) * 5) + .0016 * np.sin(u * 10 + v * 3)
            P[i, j] = [x + pl, y, zc + u * .145]
    m = _subdiv_rayas(P)
    S.add(m, 'toalla', item=it, dens=.9, **k)
    # --- sanitario (mira al oeste)
    it = S.item('sanitario', 'Sanitario', 'Blanco, de tanque bajo, con tapa que se levanta.', 'bano')
    T = lambda m: m.girar('y', -90).mover(4.12, 0, 7.86)   # local: frente +z, espalda z=0
    z0 = .42
    cu = seccion([(0, 0, .36, .105, .205, 3), (.02, 0, .36, .108, .21, 3), (.15, 0, .37, .115, .222, 2.8), (.27, 0, .39, .15, .245, 2.6), (.36, 0, .405, .178, .262, 2.5), (.395, 0, .41, .183, .268, 2.5), (.402, 0, .41, .178, .262, 2.5)])
    aro = losa(Polygon(ovalo(.182, .265, .41, 2.5).exterior, [ovalo(.122, .185, .425, 2.3).exterior.coords[::-1]]), .398, .404, .002, 'a')
    P = [(.404, 0, .425, .122, .185, 2.3), (.33, 0, .43, .105, .16, 2.2), (.24, 0, .44, .06, .09, 2.1), (.20, 0, .44, .03, .05, 2), (.195, 0, .44, .002, .002, 2)]
    ta = seccion(P)
    ta.n, ta.f = -ta.n, ta.f[:, ::-1]
    base = caja(-.10, .10, 0, .39, .02, .20, b=.02, sin='-y')
    tan = unir(caja(-.185, .185, .39, .76, .008, .175, b=.02), caja(-.192, .192, .76, .785, .004, .182, b=.008), torno([(0, 0), (.022, 0), (.02, .006), (0, .006)], 18, quiebre=40).mover(0, .785, .09).color('#c9ccce'))
    S.add(T(unir(cu, aro, ta, base, tan)), 'loza', item=it, dens=.8, **k)
    S.add(T(losa(ovalo(.075, .10, .44, 2.1), .235, .236, 0, 'a')).color('#a9c4c9'), 'plastico', item=it, proxy='nulo', **k)
    S.add(T(losa(Polygon(ovalo(.186, .232, .428, 2.5, recorte=.205).exterior, [ovalo(.108, .155, .44, 2.3).exterior.coords[::-1]]), .404, .418, .004)), 'plastico', item=it, dens=.7, **k)
    pv = T(Malla([[0, .425, .20]], [[0, 1, 0]], [[0, 0]], np.zeros((0, 3), int))).v[0]
    nd = S.giro('sanitario', 'Tapa del sanitario', pv, (0, 0, 1), -96, 'bano', cfg=1)
    S.add(T(losa(ovalo(.188, .234, .428, 2.5, recorte=.20), .419, .438, .006, 'al')), 'plastico', nodo=nd, item=it, dens=.8, **k)
    S.add(T(losa(ovalo(.188, .234, .428, 2.5, recorte=.20), .419, .438, .006, 'b')), 'plastico', nodo=nd, item=it, dens=.6, cfg=1, **k)
    it = S.item('papel', 'Portarrollo', 'En la pared, al lado del sanitario.', 'bano')
    S.add(unir(cil([4.135, .74, 8.20], [4.07, .74, 8.20], .006, 8), cil([4.07, .74, 8.20], [4.07, .74, 8.07], .006, 8)), 'acero', item=it, proxy='nulo', **k)
    S.add(torno([(.019, 0), (.05, 0), (.05, .10), (.019, .10), (.019, 0)], 24, quiebre=30).girar('x', 90).mover(4.07, .74, 8.08).color('#fbfaf7'), 'mate', item=it, dens=.7, **k)
    # --- tapete
    it = S.item('tapete_bano', 'Tapete de baño', 'Café, 66 × 40 cm, frente a la ducha.', 'bano')
    S.add(cojin(.66, .016, .40, .008, 4).mover(3.04, .009, 8.12).color('#9a7a5c'), 'toalla_lisa', item=it, dens=.9, **k)
    # --- ducha
    it = S.item('ducha', 'Ducha con división de vidrio', 'Panel fijo y puerta batiente de vidrio templado; ducha teléfono con barra.', 'bano')
    zg = 8.43
    S.add(losa(shbox(2.642, zg - .03, 4.133, 9.098), .0, .012, .001, 'a'), 'azulejo', item=it, uvo=(.1, .2), dens=.9, **k)
    S.add(caja(2.642, 4.133, 0, .03, zg - .045, zg - .012, b=.003, sin='-y -x +x'), 'loza', item=it, dens=.6, **k)
    S.add(caja(3.325, 4.120, .03, 1.92, zg - .004, zg + .004, b=.001), 'vidrio_ducha', item=it, proxy='nulo', ocluye=False, **k)
    S.add(unir(caja(4.118, 4.134, .03, 1.92, zg - .012, zg + .012, b=.002), caja(3.32, 4.134, .03, .042, zg - .010, zg + .010, b=.001), caja(2.642, 2.655, .03, 1.92, zg - .012, zg + .012, b=.002)), 'acero', item=it, proxy='nulo', **k)
    nd = S.giro('ducha', 'Puerta de la ducha', (2.660, .0, zg), (0, 1, 0), 92, 'bano', cfg=1)
    S.add(caja(2.660, 3.318, .045, 1.92, zg - .004, zg + .004, b=.001), 'vidrio_ducha', nodo=nd, item=it, proxy='nulo', ocluye=False, **k)
    S.add(unir(*[caja(2.650, 2.705, y, y + .06, zg - .012, zg + .012, b=.002) for y in (.30, 1.60)], *[torno([(0, 0), (.015, 0), (.015, .02), (.011, .026), (0, .027)], 16, quiebre=40).girar('x', 90 * s).mover(3.26, 1.02, zg + s * .004) for s in (-1, 1)]), 'acero', nodo=nd, item=it, proxy='nulo', **k)
    x, z = 4.135, 8.78
    du = [caja(x - .045, x, 1.02, 1.07, z - .12, z + .12, b=.012), cil([x - .045, 1.045, z - .12], [x - .045, 1.045, z - .165], .02, 14), cil([x - .045, 1.045, z + .12], [x - .045, 1.045, z + .165], .02, 14),
          cil([x - .05, 1.12, z + .02], [x - .05, 1.98, z + .02], .0105, 12), *[cil([x - .05, y, z + .02], [x, y, z + .02], .009, 10) for y in (1.14, 1.96)], caja(x - .085, x - .03, 1.83, 1.875, z, z + .04, b=.006),
          tubo(suave([[x - .085, 1.85, z + .02], [x - .13, 1.86, z + .02], [x - .19, 1.90, z + .02]], 6), .011, 10), torno([(0, 0), (.052, 0), (.055, .006), (.05, .018), (.014, .026), (0, .026)], 26, quiebre=45).girar('z', -28).mover(x - .205, 1.885, z + .02),
          tubo(suave([[x - .045, 1.02, z], [x - .07, .80, z - .01], [x - .10, .72, z + .05], [x - .12, 1.05, z + .10], [x - .11, 1.55, z + .07], [x - .10, 1.84, z + .02]], 26), .0065, 8)]
    S.add(unir(du), 'acero', item=it, proxy='nulo', **k)
    S.add(unir(caja(x - .20, x - .005, 1.155, 1.163, 8.905, 9.095, b=.002), *[cil([x - .19 + .03 * i, 1.163, 8.91], [x - .19 + .03 * i, 1.163, 9.09], .002, 4) for i in range(7)]), 'acero', item=it, proxy='nulo', **k)
    S.proxy('p_du', (x - .1, 1.26, 9.0), .06)
    S.add(unir(botella(.21, .032, .013, '#e8e4da', '#3c4a48', '#a8c3b7').mover(x - .06, 1.166, 9.03), botella(.19, .031, .013, '#3f6a72', '#ffffff', '#d7e8ea').mover(x - .135, 1.166, 9.04)), 'plastico', item=it, proxy='p_du', **k)
    S.add(unir(caja(3.34, 3.46, .0125, .0145, 8.80, 8.92, b=.001, sin='-y'), *[caja(3.352 + .0205 * i, 3.361 + .0205 * i, .0145, .0149, 8.815, 8.905, b=0, sin='-y', color='#222222') for i in range(5)]), 'acero_mate', item=it, dens=.4, **k)


def _subdiv_rayas(P):
    """Toalla con rayas en color por vértice (duplica filas en cada raya)."""
    nu, nv = P.shape[:2]
    v = np.linspace(0, 1, nv)
    vs = np.linspace(0, 1, 81)
    Q = np.stack([np.stack([np.interp(vs, v, P[i, :, c]) for c in range(3)], 1) for i in range(nu)], 0)
    ms = []
    j = 0
    pat = [(3, '#f3efe7'), (1, '#7a3a34'), (1, '#f3efe7'), (2, '#7a3a34'), (1, '#f3efe7'), (1, '#a8693f'), (1, '#f3efe7')]
    i = 0
    full = rejilla(Q)
    if full.n.reshape(nu, 81, 3)[nu // 2, 5, 0] > 0:
        full.n = -full.n
    N = full.n.reshape(nu, 81, 3)
    while j < 80:
        n, c = pat[i % len(pat)]
        e = min(80, j + n)
        m = rejilla(Q[:, j:e + 1])
        m.n = N[:, j:e + 1].reshape(-1, 3)
        k = np.einsum('ij,ij->i', normal_caras(m), m.n[m.f].mean(1)) < 0
        m.f[k] = m.f[k][:, ::-1]
        ms.append(m.color(c))
        j, i = e, i + 1
    return unir(ms)


def lavanderia(S):
    it = S.item('torre_lavado', 'Torre de lavado', 'Lavadora abajo y secadora arriba, 1,70 m de alto, dentro del clóset de ropas.', 'pasillo')
    k = dict(hab='lav', item=it)
    M = Marco('O', (4.24, 0, 5.30))
    w, d = .68, .62
    for n, (y0, id, nom) in enumerate(((.02, 'lavadora', 'Lavadora'), (.865, 'secadora', 'Secadora'))):
        y1 = y0 + .835
        S.add(M.poner(caja(0, w, y0, y1, -d, 0, b=.008, sin='+z -z')), 'esmalte', cfg=1, dens=.7, **k)
        # frente con hueco redondo
        th = np.linspace(0, 2 * np.pi, 40, endpoint=False)
        cy = y0 + .385
        cx = w / 2
        ag = np.stack([cx + .165 * np.cos(th), cy + .165 * np.sin(th)], 1)
        fr = cara_poligono(Polygon([(0.008, y0 + .008), (w - .008, y0 + .008), (w - .008, y1 - .008), (.008, y1 - .008)], [ag]), 2, 0.0, 1)
        S.add(M.poner(fr), 'esmalte', cfg=1, dens=.9, **k)
        S.add(M.poner(caja(.0, w, y1 - .115, y1 - .004, -.01, .014, b=.004, sin='-z')), 'esmalte', cfg=1, dens=.7, **k)
        S.add(M.poner(unir(torno([(0, 0), (.03, 0), (.027, .02), (0, .021)], 22, quiebre=35).girar('x', 90).mover(w - .13, y1 - .06, .014), caja(.24, .44, y1 - .085, y1 - .035, .0135, .0155, b=.001, sin='-z', color='#1a1d20'))), 'negro', proxy='nulo', **k)
        S.add(M.poner(caja(.03, .19, y1 - .095, y1 - .025, .0135, .0165, b=.002, sin='-z', color='#eef0f1')), 'esmalte', cfg=1, dens=.4, **k)
        # tambor
        t = torno([(.165, 0), (.20, .03), (.235, .06), (.235, .46), (0, .47)], 36, quiebre=40).girar('x', -90).mover(cx, cy, .0)
        t.n, t.f = -t.n, t.f[:, ::-1]
        S.add(M.poner(t), 'acero_int', cfg=2, dens=.35, **k)
        # puerta redonda
        nd = S.giro(id, nom, M.p(cx - .205, cy, .03), M.d(0, 1, 0), -120, 'pasillo', cfg=2)
        ar = torno([(.150, .0), (.205, .0), (.21, .012), (.20, .036), (.165, .044), (.150, .030)], 40, quiebre=35).girar('x', 90).mover(cx, cy, .004)
        S.add(M.poner(ar.color('#d9dcde')), 'plastico', nodo=nd, cfg=1, dens=.5, **k)
        S.add(M.poner(torno([(.152 * np.cos(a), .030 - .058 * np.sin(a)) for a in np.linspace(0, np.pi / 2, 9)], 40, quiebre=60).girar('x', 90).mover(cx, cy, .004)), 'vidrio_obj', nodo=nd, proxy='nulo', ocluye=False, **k)
        S.add(M.poner(caja(cx + .165, cx + .195, cy - .05, cy + .05, .042, .056, b=.005)), 'negro', nodo=nd, proxy='nulo', **k)
        if n == 1:
            S.proxy('p_sec', M.p(cx, cy - .10, -.2), .12, cfg=2)
            S.add(M.poner(unir([cojin(.16, .09, .15, .04, 3, .01, .01, semilla=i, arruga=.006).girar('y', i * 50).color(c).mover(cx + .07 * np.cos(i * 1.6), cy - .175 + .03 * (i % 2), -.20 + .07 * np.sin(i * 1.6)) for i, c in enumerate(('#7f95a3', '#e9e4da', '#a4452e', '#40543d'))])), 'mate', cfg=2, proxy='p_sec', **k)
    # repisa con insumos (objeto oscuro que asoma en la imagen)
    it = S.item('repisa_ropas', 'Repisa de insumos', 'Pequeña y oscura, en el rincón del clóset de ropas.', 'pasillo')
    k = dict(hab='lav', item=it, cfg=1)
    S.add(caja(3.90, 4.20, 1.86, 1.885, 5.035, 5.23, b=.002, sin='-z'), 'wengue', dens=.6, **k)
    S.proxy('p_rep', (4.05, 1.99, 5.13), .1, cfg=1)
    S.add(unir(botella(.24, .042, .016, '#2f6db3', '#f2f2ee', '#dfeaf5').mover(3.98, 1.885, 5.13), botella(.22, .04, .016, '#8a4f9e', '#f2f2ee', '#efe2f3').mover(4.09, 1.885, 5.13)), 'mate', proxy='p_rep', **k)

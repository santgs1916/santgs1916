"""Baño principal, baño social y cuarto de ropas."""
from muebles_base import *
from nuevos import *
from obra import CC


def dibujar(S):
    with S.en(dx=-.535, dz=6.04):      # el baño de la imagen, completo
        bano(S)
    zona_tina(S)
    bano_social(S)
    with S.en(dx=2.70, dz=3.12):
        lavanderia(S)
    with S.en(dx=1.92, dz=2.966):
        repisa_ropas(S)
    cuarto_ropas(S)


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
    cuerpo(S, m, w, h - .104, d, it, 'bano', techo=False)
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
    r = rejilla(np.array(P)[::2, ::2])
    if r.n[:, 1].mean() > 0:
        r.n, r.f = -r.n, r.f[:, ::-1]
    S.add(r.mover(0, -.004, 0), 'loza', item=it, dens=.3, cfg=1, **k)   # por debajo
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
    S.add(plano([4.115, 1.03, 6.60], [0, 0, .82], [0, .95, 0], n=[-1, 0, 0], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]]), 'espejo', item=it, uvo=(0, 0), dens=.4, **k)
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
    Q = P[::4, ::4].copy()      # revés de la tela, visto por los lados
    Q[:, :, 0] = 4.075 + (Q[:, :, 0] - 4.075) * .82
    r = rejilla(Q)
    if ((r.n * (r.v - [4.075, 0, 0]))[:, 0] * (r.v[:, 1] < 1.2)).sum() > 0:
        r.n, r.f = -r.n, r.f[:, ::-1]
    S.add(r.color('#f1ede6'), 'toalla', item=it, dens=.4, **k)
    # --- sanitario (mira al oeste)
    it = S.item('sanitario', 'Sanitario', 'Blanco, de tanque bajo, con tapa que se levanta.', 'bano')
    sanitario(S, it, 'sanitario', 'bano', 'bano', -90, (4.12, 0, 7.86))
    it = S.item('papel', 'Portarrollo', 'En la pared, al lado del sanitario.', 'bano')
    S.add(unir(cil([4.135, .74, 8.20], [4.07, .74, 8.20], .006, 8), cil([4.07, .74, 8.20], [4.07, .74, 8.07], .006, 8)), 'acero', item=it, proxy='nulo', **k)
    S.add(torno([(.019, 0), (.05, 0), (.05, .10), (.019, .10), (.019, 0)], 24, quiebre=30).girar('x', 90).mover(4.07, .74, 8.08).color('#fbfaf7'), 'mate', item=it, dens=.7, **k)
    # --- tapete
    it = S.item('tapete_bano', 'Tapete de baño', 'Café, 66 × 40 cm, frente a la ducha.', 'bano')
    S.add(cojin(.66, .016, .40, .008, 4).mover(3.04, .009, 8.12).color('#9a7a5c'), 'toalla_lisa', item=it, dens=.9, **k)
    # --- ducha
    it = S.item('ducha', 'Ducha con división de vidrio', 'Vidrio templado de piso a 2,20 m, ducha teléfono con barra y una regadera grande tipo lluvia.', 'bano')
    zg = 8.43
    S.add(losa(shbox(2.642, zg - .03, 4.133, 9.458), .0, .012, .001, 'a'), 'mosaico', item=it, uvo=(.1, .2), dens=.9, **k)
    S.add(caja(2.642, 4.133, 0, .03, zg - .045, zg - .012, b=.003, sin='-y -x +x'), 'loza', item=it, dens=.6, **k)
    S.add(caja(3.325, 4.120, .03, 2.20, zg - .004, zg + .004, b=.001), 'vidrio_ducha', item=it, proxy='nulo', ocluye=False, **k)
    S.add(unir(caja(4.118, 4.134, .03, 2.20, zg - .012, zg + .012, b=.002), caja(3.32, 4.134, .03, .042, zg - .010, zg + .010, b=.001), caja(2.642, 2.655, .03, 2.20, zg - .012, zg + .012, b=.002)), 'acero', item=it, proxy='nulo', **k)
    S.add(caja(2.638, 2.646, .03, 2.20, zg, 9.458, b=.001), 'vidrio_ducha', item=it, proxy='nulo', ocluye=False, **k)
    S.add(unir(caja(2.626, 2.658, 0, .03, zg - .045, 9.458, b=.003, sin='-y +z'), caja(2.632, 2.652, .03, .042, zg, 9.458, b=.001), caja(2.632, 2.652, .03, 2.20, 9.446, 9.458, b=.001)), 'acero', item=it, proxy='nulo', **k)
    nd = S.giro('ducha', 'Puerta de la ducha', (2.660, .0, zg), (0, 1, 0), 92, 'bano', cfg=1)
    S.add(caja(2.660, 3.318, .045, 2.20, zg - .004, zg + .004, b=.001), 'vidrio_ducha', nodo=nd, item=it, proxy='nulo', ocluye=False, **k)
    S.add(unir(*[caja(2.650, 2.705, y, y + .06, zg - .012, zg + .012, b=.002) for y in (.30, 1.86)], *[torno([(0, 0), (.015, 0), (.015, .02), (.011, .026), (0, .027)], 16, quiebre=40).girar('x', 90 * s).mover(3.26, 1.02, zg + s * .004) for s in (-1, 1)]), 'acero', nodo=nd, item=it, proxy='nulo', **k)
    x, z = 4.135, 8.90
    du = [caja(x - .045, x, 1.02, 1.07, z - .12, z + .12, b=.012), cil([x - .045, 1.045, z - .12], [x - .045, 1.045, z - .165], .02, 14), cil([x - .045, 1.045, z + .12], [x - .045, 1.045, z + .165], .02, 14),
          cil([x - .05, 1.12, z + .02], [x - .05, 1.98, z + .02], .0105, 12), *[cil([x - .05, y, z + .02], [x, y, z + .02], .009, 10) for y in (1.14, 1.96)], caja(x - .085, x - .03, 1.83, 1.875, z, z + .04, b=.006),
          tubo(suave([[x - .085, 1.85, z + .02], [x - .13, 1.86, z + .02], [x - .19, 1.90, z + .02]], 6), .011, 10), torno([(0, 0), (.052, 0), (.055, .006), (.05, .018), (.014, .026), (0, .026)], 26, quiebre=45).girar('z', -28).mover(x - .205, 1.885, z + .02),
          tubo(suave([[x - .045, 1.02, z], [x - .07, .80, z - .01], [x - .10, .72, z + .05], [x - .12, 1.05, z + .10], [x - .11, 1.55, z + .07], [x - .10, 1.84, z + .02]], 26), .0065, 8)]
    S.add(unir(du), 'acero', item=it, proxy='nulo', **k)
    S.add(unir(caja(x - .20, x - .005, 1.155, 1.163, 9.265, 9.455, b=.002), *[cil([x - .19 + .03 * i, 1.163, 9.27], [x - .19 + .03 * i, 1.163, 9.45], .002, 4) for i in range(7)]), 'acero', item=it, proxy='nulo', **k)
    S.proxy('p_du', (x - .1, 1.26, 9.36), .06)
    S.add(unir(botella(.21, .032, .013, '#e8e4da', '#3c4a48', '#a8c3b7').mover(x - .06, 1.166, 9.39), botella(.19, .031, .013, '#3f6a72', '#ffffff', '#d7e8ea').mover(x - .135, 1.166, 9.40)), 'plastico', item=it, proxy='p_du', **k)
    S.add(unir(caja(3.34, 3.46, .0125, .0145, 8.90, 9.02, b=.001, sin='-y'), *[caja(3.352 + .0205 * i, 3.361 + .0205 * i, .0145, .0149, 8.915, 9.005, b=0, sin='-y', color='#222222') for i in range(5)]), 'acero_mate', item=it, dens=.4, **k)
    # regadera tipo lluvia
    xx, zz, y = 3.42, 8.98, 2.12
    S.add(unir(torno([(0, 0), (.145, 0), (.150, .003), (.150, .009), (.145, .012), (.02, .014), (.018, .03), (0, .03)], 44, quiebre=35).mover(xx, y, zz), cil([xx, y + .03, zz], [xx, CC, zz], .011, 14), torno([(0, 0), (.03, 0), (.03, .008), (0, .008)], 22, quiebre=30).mover(xx, CC - .008, zz)), 'acero', item=it, proxy='nulo', **k)


def sanitario(S, it, nodo, hab, hab_n, giro, pos, cfg=1):
    """Local: frente +z, espalda z=0."""
    k0 = dict(hab=hab)
    k = dict(k0, cfg=0 if hab == 'bano' else 1)
    T = lambda m: m.girar('y', giro).mover(*pos)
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
    nd = S.giro(nodo, 'Tapa del sanitario', pv, rot('y', giro) @ np.array([1., 0, 0]), -96, hab_n, cfg=cfg)
    S.add(T(losa(ovalo(.188, .234, .428, 2.5, recorte=.20), .419, .438, .006, 'al')), 'plastico', nodo=nd, item=it, dens=.8, **k)
    S.add(T(losa(ovalo(.188, .234, .428, 2.5, recorte=.20), .419, .438, .006, 'b')), 'plastico', nodo=nd, item=it, dens=.6, cfg=1, **k0)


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
    it = S.item('torre_lavado', 'Torre de lavado', 'Lavadora abajo y secadora arriba, 1,70 m de alto, en el cuarto de ropas.', 'pasillo')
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
        fr = cara_poligono(Polygon([(0, y0), (w, y0), (w, y1), (0, y1)], [ag]), 2, 0.0, 1)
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
        ar = torno([(.150, .0), (.205, .0), (.21, .012), (.20, .036), (.165, .044), (.150, .030), (.150, .0)], 40, quiebre=35).girar('x', 90).mover(cx, cy, .004)
        S.add(M.poner(ar.color('#d9dcde')), 'plastico', nodo=nd, cfg=1, dens=.5, **k)
        S.add(M.poner(torno([(.152 * np.cos(a), .030 - .058 * np.sin(a)) for a in np.linspace(0, np.pi / 2, 9)], 40, quiebre=60).girar('x', 90).mover(cx, cy, .004)), 'vidrio_obj', nodo=nd, proxy='nulo', ocluye=False, **k)
        S.add(M.poner(caja(cx + .165, cx + .195, cy - .05, cy + .05, .042, .056, b=.005)), 'negro', nodo=nd, proxy='nulo', **k)
        if n == 1:
            S.proxy('p_sec', M.p(cx, cy - .10, -.2), .12, cfg=2)
            S.add(M.poner(unir([cojin(.16, .09, .15, .04, 3, .01, .01, semilla=i, arruga=.006).girar('y', i * 50).color(c).mover(cx + .07 * np.cos(i * 1.6), cy - .175 + .03 * (i % 2), -.20 + .07 * np.sin(i * 1.6)) for i, c in enumerate(('#7f95a3', '#e9e4da', '#a4452e', '#40543d'))])), 'mate', cfg=2, proxy='p_sec', **k)


def repisa_ropas(S):
    it = S.item('repisa_ropas', 'Repisa de insumos', 'Pequeña y oscura, en el rincón del cuarto de ropas.', 'pasillo')
    k = dict(hab='lav', item=it, cfg=1)
    S.add(caja(3.90, 4.20, 1.86, 1.885, 5.035, 5.23, b=.002, sin='-z'), 'wengue', dens=.6, **k)
    S.proxy('p_rep', (4.05, 1.99, 5.13), .1, cfg=1)
    S.add(unir(botella(.24, .042, .016, '#2f6db3', '#f2f2ee', '#dfeaf5').mover(3.98, 1.885, 5.13), botella(.22, .04, .016, '#8a4f9e', '#f2f2ee', '#efe2f3').mover(4.09, 1.885, 5.13)), 'mate', proxy='p_rep', **k)


# ------------------------------------------------------------------ zona de tina y tocador doble
def zona_tina(S):
    k = dict(hab='bano')
    it = S.item('tina', 'Tina independiente', 'De 1,75 m, junto al ventanal de piso a techo.', 'bano')
    cx, cz = -1.18, 13.98
    ex = seccion([(.0, cx, cz, .285, .700, 2.6), (.012, cx, cz, .295, .712, 2.6), (.20, cx, cz, .325, .760, 2.5), (.40, cx, cz, .362, .815, 2.4), (.545, cx, cz, .398, .868, 2.35), (.566, cx, cz, .402, .875, 2.35), (.576, cx, cz, .396, .869, 2.35), (.580, cx, cz, .384, .857, 2.35), (.576, cx, cz, .372, .845, 2.35)], 72)
    ar = seccion([(.576, cx, cz, .372, .845, 2.35), (.560, cx, cz, .366, .839, 2.35), (.44, cx, cz, .345, .805, 2.4), (.28, cx, cz, .310, .745, 2.45), (.15, cx, cz, .262, .66, 2.4), (.125, cx, cz, .20, .58, 2.3), (.120, cx, cz, .06, .30, 2.2), (.119, cx, cz, .002, .01, 2)], 72)
    ar.n, ar.f = -ar.n, ar.f[:, ::-1]
    S.add(ex, 'loza', item=it, dens=1.0, **k)
    S.add(ar, 'loza', item=it, dens=1.0, **k)
    S.add(torno([(0, 0), (.030, 0), (.028, .004), (0, .005)], 22, quiebre=40).mover(cx, .120, cz), 'laton', item=it, proxy='nulo', **k)
    ig = S.item('griferia_tina', 'Grifería de piso', 'Latón cepillado, con ducha de mano.', 'bano')
    x, z = cx + .50, cz + .30
    S.add(unir(cil([x, 0, z], [x, .82, z], .013, 16), torno([(0, 0), (.055, 0), (.055, .010), (.018, .016), (0, .016)], 30, quiebre=40).mover(x, 0, z), tubo(suave([[x, .80, z], [x, .92, z], [x - .06, .965, z], [x - .20, .955, z], [x - .235, .90, z]], 22), .0115, 12), cil([x - .02, .74, z - .055], [x + .02, .74, z - .055], .010, 12), cil([x, .74, z - .075], [x, .74, z + .075], .012, 14),
               cil([x + .012, .60, z + .055], [x + .012, .84, z + .055], .009, 12), tubo(suave([[x + .012, .60, z + .055], [x + .03, .30, z + .07], [x + .045, .16, z + .04], [x + .03, .30, z + .01], [x + .005, .66, z + .01]], 24), .005, 8)), 'laton', item=ig, dens=.4, **k)
    ib = S.item('bandeja_tina', 'Bandeja de la tina', 'Nogal, con libro, vela y copa.', 'bano')
    S.add(caja(cx - .43, cx + .43, .582, .598, cz - .42, cz - .22, b=.004, veta='x'), 'nogal', item=ib, dens=.8, **k)
    S.add(pila_libros(1, 5, .20, .14).mover(cx - .14, .598, cz - .32), 'mate', item=ib, dens=.6, **k)
    velas(S, cx + .10, .598, cz - .32, 'bano', ib, ((.030, .07),))
    S.add(copa().mover(cx + .25, .598, cz - .33), 'vidrio_obj', item=ib, proxy='nulo', ocluye=False, **k)
    # --- tocador doble
    it = S.item('tocador', 'Tocador doble', 'Nogal flotado de 2,20 m, mesón de mármol, dos lavamanos y cuatro cajones.', 'bano')
    M = Marco('N', (1.62, 0, 14.985))
    w, d, y0, y1 = 2.20, .50, .34, .82
    S.add(M.poner(unir(caja(0, .02, y0, y1, -d, 0, b=.002, veta='y', sin='-z'), caja(w - .02, w, y0, y1, -d, 0, b=.002, veta='y', sin='-z'), caja(.02, w - .02, y0, y0 + .02, -d, 0, b=.002, veta='x', sin='-x +x -z'), caja(w / 2 - .01, w / 2 + .01, y0 + .02, y1, -d, 0, b=.0015, veta='y', sin='-z -y'))), 'nogal', item=it, dens=.8, **k)
    pz = [(.55, -.265), (1.65, -.265)]
    hu = [np.array(ovalo(.235, .150, 0, 3.0, 44).exterior.coords)[:-1] * [1, 1] + [u, 0] for u, _ in pz]
    top = losa(Polygon([(0, -d), (w, -d), (w, .018), (0, .018)], [[(a, -.265 + b) for a, b in h] for h in hu]), y1, y1 + .035, .003)
    S.add(M.poner(top), 'marmol', item=it, dens=1.0, uvo=(.4, .6), **k)
    S.add(M.poner(caja(0, w, y1 + .035, y1 + .125, -d, -d + .015, b=.002, sin='-z -y')), 'marmol', item=it, dens=.8, **k)
    for u, v in pz:
        b = seccion([(y1 + .034, u, v, .235, .150, 3.0), (y1 - .03, u, v, .228, .143, 3.0), (y1 - .09, u, v, .200, .118, 2.8), (y1 - .105, u, v, .12, .07, 2.4), (y1 - .108, u, v, .002, .002, 2)], 44)
        b.n, b.f = -b.n, b.f[:, ::-1]
        S.add(M.poner(b), 'loza', item=it, dens=.9, **k)
        S.add(M.poner(seccion([(y1 - .002, u, v, .243, .158, 3.0), (y1 - .09, u, v, .206, .124, 2.8), (y1 - .112, u, v, .124, .074, 2.4), (y1 - .114, u, v, .002, .002, 2)], 24)), 'loza', item=it, dens=.3, cfg=1, **k)   # por debajo
        S.add(M.poner(unir(cil([u, y1 + .22, -d + .015], [u, y1 + .22, -d + .02], .028, 20), tubo(suave([[u, y1 + .22, -d + .015], [u, y1 + .222, -d + .12], [u, y1 + .215, -d + .19], [u, y1 + .185, -d + .205]], 16), .0105, 12), *[unir(cil([u + s * .10, y1 + .22, -d + .015], [u + s * .10, y1 + .22, -d + .055], .017, 16), cil([u + s * .10, y1 + .22, -d + .045], [u + s * .155, y1 + .222, -d + .048], .0055, 8)) for s in (-1, 1)], torno([(0, 0), (.02, 0), (.018, .004), (0, .005)], 18, quiebre=40).mover(u, y1 - .108, v))), 'laton', item=it, proxy='nulo', **k)
    a = [.02, w / 2 - .01, w / 2 + .01, w - .02]
    for i in range(2):
        u0, u1 = a[2 * i], a[2 * i + 1]
        for j, (v0, v1) in enumerate(((y0 + .021, y0 + .215), (y0 + .215, y1 - .012))):
            cajon(S, M, f'tocador_{2 * i + j + 1}', 'Cajón del tocador', u0, u1, v0, v1, .42, it, 'bano', 'bano', cfg=2 - j, estilo='lisa', mat='nogal', veta='x', w0=-.018, pom=((u0 + u1) / 2, v1 - .045), pom_malla=tirador(.30, False, .0045, .02), pom_mat='laton', mat_c='nogal', ext=.28, alto_c=.10 if j else None,
                  dentro=[d_toallas, d_tocador][j])
    im = S.item('espejo_tocador', 'Espejo con luz', 'De 2,00 × 0,95 m, separado del muro con halo LED.', 'bano')
    ex0, ex1, ey0, ey1, off = .10, 2.10, 1.10, 2.05, .040
    S.add(M.poner(caja(ex0, ex1, ey0, ey1, -d + off - .010, -d + off, b=.001, sin='+z')), 'acero_mate', item=im, dens=.3, **k)
    S.add(M.poner(plano([ex0, ey0, -d + off], [ex1 - ex0, 0, 0], [0, ey1 - ey0, 0], n=[0, 0, 1], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]])), 'espejo_toc', item=im, uvo=(0, 0), dens=.4, **k)
    tr, y = [], -d + off - .018
    p = [(ex0 + .05, ey0 + .05), (ex1 - .05, ey0 + .05), (ex1 - .05, ey1 - .05), (ex0 + .05, ey1 - .05)]
    for i, n in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        (u0, v0), (u1, v1) = p[i], p[(i + 1) % 4]
        L = abs(u1 - u0) + abs(v1 - v0)
        S.luz('bano_led', 'linea', M.p(u0, v0, y), fin=M.p(u1, v1, y), lm=420 * L, mira=M.d(n[0] * .8, n[1] * .8, -.6))
        tr.append(caja(min(u0, u1) - .003, max(u0, u1) + .003, min(v0, v1) - .003, max(v0, v1) + .003, y - .001, y + .001, b=0))
    S.add(M.poner(unir(tr)), 'led_bano_led', item=im, proxy='nulo', ocluye=False, **k)
    S.add(M.poner(caja(.08, w - .08, y0 - .004, y0 - .001, -.12, -.112, b=0, sin='+y')), 'led_bano_led', item=it, proxy='nulo', ocluye=False, **k)
    S.luz('bano_led', 'linea', M.p(.10, y0 - .008, -.116), fin=M.p(w - .10, y0 - .008, -.116), lm=300)
    ip = S.item('adornos_tocador', 'Jabón, toallas y orquídea', 'Sobre el mesón del tocador.', 'bano')
    S.add(M.poner(unir(torno([(0, 0), (.03, 0), (.031, .006), (.031, .10), (.02, .115), (.009, .118), (.009, .135)], 18, quiebre=40).color('#3f4346').mover(.86, y1 + .035, -.36), jarron('cilindro', .09, .036).color('#cbb698').mover(1.33, y1 + .035, -.38))), 'loza', item=ip, dens=.6, **k)
    S.add(M.poner(toalla(.24, .17, 3, .03, ('#f3efe7', '#d9cdb8', '#f3efe7')).mover(1.10, y1 + .035, -.18)), 'toalla_lisa', item=ip, dens=.6, **k)
    orquidea(S, *M.p(1.10, y1 + .035, -.40), ip, 'bano', 'p_orq')
    # --- estante de toallas en el muro norte
    it = S.item('estante_toallas', 'Estante de toallas', 'Nogal abierto con toallas, canastos y batas al lado.', 'bano')
    M = Marco('S', (.10, 0, 12.93))
    w, h, d = 1.30, .92, .305
    S.add(M.poner(unir(*[caja(0, w, y, y + .022, -d, 0, b=.002, veta='x', sin='-z') for y in (.10, .48, h - .022)], *[caja(u, u + .02, .0, h - .022, -d, 0, b=.002, veta='y', sin='-z -y +y') for u in (0, w - .02)])), 'nogal', item=it, dens=.8, **k)
    S.proxy('p_es0', M.p(w / 2, .28, -.06), .09)
    ro = []
    for j in range(5):
        a0 = torno([(0, 0), (.062, 0), (.066, .006), (.066, .264), (.062, .27), (0, .27)], 26, quiebre=50).girar('x', -90)
        ro.append(a0.color(['#f3efe7', '#d9cdb8', '#f3efe7', '#b9a98f', '#f3efe7'][j]).mover(.12 + .135 * (j % 3) + (.067 if j > 2 else 0), .57 + (.115 if j > 2 else 0), -.012))
    ro += [toalla(.34, .25, 5, .042, ('#f3efe7', '#d9cdb8', '#f3efe7', '#b9a98f', '#f3efe7')).mover(.98, .503, -.15)]
    S.add(M.poner(unir(ro)), 'toalla_lisa', item=it, dens=.6, **k)
    S.add(M.poner(unir(*[bloque(u, u + .52, .123, .37, -.29, -.02, .03).color('#b08a5c') for u in (.08, .70)])), 'ratan', item=it, dens=.6, **k)
    S.add(M.poner(unir(jarron('esfera', .19, .085).color('#e8dfcf').mover(.22, h, -.15), jarron('botella', .26, .06).color('#8a9a86').mover(.40, h, -.16))), 'loza', item=it, dens=.6, **k)
    ic = S.item('cuadro_bano', 'Cuadro del baño', 'Líneas suaves en tonos arena.', 'bano')
    from muebles import cuadro
    cuadro(S, Marco('S', (.30, 1.22, 12.622)), .90, .90, 'arte4', ic, 'bano', an=.02, pas=.05)
    # --- planta
    ip = S.item('planta_bano', 'Helecho', 'Le gusta la humedad; queda entre la tina y el ventanal.', 'bano')
    x, z = -1.70, 15.18
    m, t = matera(.15, .46, '#8d8a84', 'cono')
    S.add(m.mover(x, 0, z), 'mate', item=ip, dens=.7, **k)
    S.add(t.mover(x, 0, z), 'mate', item=ip, dens=.4, **k)
    S.proxy('p_hel', (x, .74, z), .22, ry=.24, tam=.7)
    rs = np.random.RandomState(6)
    S.add(unir([hoja_cinta([x, .42, z], [np.cos(a) * e, 1, np.sin(a) * e], .46 * rs.uniform(.7, 1.1), .021, rs.uniform(.5, 1.0), '#3b6a2e', '#86a952', 7) for a, e in zip(np.arange(90) * 2.39996, rs.uniform(.25, 1.1, 90))]), 'hoja', item=ip, proxy='p_hel', **k)
    it = S.item('tapete_tina', 'Tapete junto a la tina', 'Algodón color arena.', 'bano')
    S.add(cojin(.55, .016, .95, .008, 4).mover(-.40, .009, 13.75).color('#d9cdb8'), 'toalla_lisa', item=it, dens=.8, **k)


def d_toallas(S, M, nd, r, cfg):
    S.add(M.poner(unir([toalla(.26, .30, 3, .04, [('#f3efe7', '#d9cdb8', '#f3efe7'), ('#b9a98f', '#f3efe7', '#b9a98f'), ('#8a9a86', '#f3efe7', '#8a9a86')][i]).mover(r[0] + .17 + .32 * i, r[2], (r[4] + r[5]) / 2) for i in range(3)])), 'mate', nodo=nd, hab='bano', cfg=cfg, dens=.35)


def d_tocador(S, M, nd, r, cfg):
    y = r[2]
    S.add(M.poner(unir(*[caja(r[0] + .05 + .13 * i, r[0] + .15 + .13 * i, y, y + .04, -.36, -.18, b=.004).color(c) for i, c in enumerate(('#e6e1d6', '#3f4346', '#c9a77a', '#e6e1d6'))], *[cil([r[0] + .62 + .05 * i, y, -.28], [r[0] + .62 + .05 * i, y + .07, -.28], .017, 14).color(c) for i, c in enumerate(('#b5623f', '#26272b', '#d9cdb8', '#6f7f86', '#26272b'))])), 'mate', nodo=nd, hab='bano', cfg=cfg, dens=.35)


def orquidea(S, x, y, z, it, hab, pid):
    S.add(torno([(0, 0), (.045, 0), (.055, .09), (.051, .09), (.046, .078), (0, .078)], 26, quiebre=40).color('#ece5d8').mover(x, y, z), 'loza', hab=hab, item=it, dens=.6)
    S.proxy(pid, (x, y + .30, z), .10, ry=.16)
    ms = []
    for i in range(6):
        a = i * 2.4
        ms.append(hoja_ancha([x, y + .08, z], [np.cos(a), .55, np.sin(a)], .17, .026, .6, '#2f5a30', '#4f7d3c', 7, 5, .25, seed=i))
    for s, al in ((-1, .40), (1, .48)):
        t = suave([[x, y + .08, z], [x + s * .02, y + .08 + al * .5, z + .01], [x + s * .06, y + .06 + al, z + .02], [x + s * .15, y + .05 + al, z + .04]], 20)
        ms.append(tubo(t, .0022, 6).color('#5c7d3c'))
        for j in range(12, 20):
            for q in range(5):
                an = q * 72 + j * 20
                ms.append(hoja_cinta(t[j], [np.cos(np.radians(an)), np.sin(np.radians(an)), .45], .030, .011, .15, '#fbf4f6', '#f3dbe4', 4))
            ms.append(esfera(t[j] + [0, 0, .006], .0045, 7, 5).color('#c9436a'))
    S.add(unir(ms), 'hoja', hab=hab, item=it, proxy=pid)


# ------------------------------------------------------------------ baño social
def bano_social(S):
    k = dict(hab='social', cfg=1)
    it = S.item('muro_social', 'Muro de mármol negro', 'Fondo oscuro con vetas claras para el baño de visitas.', 'pasillo')
    S.add(plano([4.473, 0, 12.496], [1.726, 0, 0], [0, CC - .001, 0], n=[0, 0, -1]), 'marmol_osc', item=it, dens=.8, zona='muros', uvo=(.2, .1), **k)
    it = S.item('lavamanos_social', 'Lavamanos de visitas', 'Repisa de mármol negro con cuenco blanco y grifería de latón.', 'pasillo')
    M = Marco('O', (5.75, 0, 11.32))
    w, d = .82, .45
    S.add(M.poner(caja(0, w, .78, .85, -d, 0, b=.003, sin='-z')), 'marmol_osc', item=it, dens=.9, uvo=(.5, .4), **k)
    ex = seccion([(.85, .41, -.23, .13, .13, 2), (.87, .41, -.23, .165, .165, 2), (.94, .41, -.23, .19, .19, 2), (.965, .41, -.23, .192, .192, 2), (.968, .41, -.23, .187, .187, 2)], 44)
    ad = seccion([(.968, .41, -.23, .187, .187, 2), (.93, .41, -.23, .178, .178, 2), (.885, .41, -.23, .14, .14, 2), (.872, .41, -.23, .06, .06, 2), (.871, .41, -.23, .002, .002, 2)], 44)
    ad.n, ad.f = -ad.n, ad.f[:, ::-1]
    S.add(M.poner(unir(ex, ad)), 'loza', item=it, dens=.8, **k)
    S.add(M.poner(unir(tubo(suave([[.41, 1.09, -d], [.41, 1.09, -.34], [.41, 1.075, -.27], [.41, 1.045, -.255]], 14), .010, 12), cil([.52, 1.09, -d], [.52, 1.09, -d + .05], .016, 14), cil([.52, 1.09, -d + .045], [.575, 1.092, -d + .048], .005, 8), torno([(0, 0), (.018, 0), (.016, .003), (0, .004)], 16, quiebre=40).mover(.41, .872, -.23))), 'laton', item=it, proxy='nulo', **k)
    S.add(M.poner(unir(torno([(0, 0), (.028, 0), (.029, .006), (.029, .09), (.018, .105), (.008, .108), (.008, .125)], 18, quiebre=40).color('#e8dfcf').mover(.12, .85, -.28), jarron('botella', .17, .04).color('#b5623f').mover(.70, .85, -.30))), 'loza', item=it, dens=.6, **k)
    ie = S.item('espejo_social', 'Espejo redondo con halo', 'De 72 cm, con luz LED por detrás.', 'pasillo')
    from muebles import espejo_redondo
    with S.en():
        m = Marco('O', (6.160, 1.56, 11.73))
        espejo_redondo_cfg(S, m, .36, ie)
    n = 12
    for i in range(n):
        a0, a1 = 2 * np.pi * i / n, 2 * np.pi * (i + 1) / n
        am = (a0 + a1) / 2
        S.luz('social', 'linea', m.p(.31 * np.cos(a0), .31 * np.sin(a0), .012), fin=m.p(.31 * np.cos(a1), .31 * np.sin(a1), .012), lm=60, mira=m.d(.8 * np.cos(am), .8 * np.sin(am), -.6))
    S.add(m.poner(torno([(.305, .010), (.315, .010), (.315, .014), (.305, .014), (.305, .010)], 60, quiebre=30).girar('x', 90)), 'led_social', item=ie, proxy='nulo', ocluye=False, **k)
    it = S.item('sanitario_social', 'Sanitario de visitas', 'Blanco, con tapa que se levanta.', 'pasillo')
    sanitario(S, it, 'sanitario_social', 'social', 'pasillo', 180, (5.18, 0, 12.485), cfg=2)
    it = S.item('papel_social', 'Portarrollo y cuadro', 'Al lado del sanitario.', 'pasillo')
    S.add(unir(cil([4.474, .72, 12.02], [4.54, .72, 12.02], .006, 8), cil([4.54, .72, 12.02], [4.54, .72, 11.89], .006, 8)), 'laton', item=it, proxy='nulo', **k)
    S.add(torno([(.019, 0), (.05, 0), (.05, .10), (.019, .10), (.019, 0)], 24, quiebre=30).girar('x', 90).mover(4.54, .72, 11.90).color('#fbfaf7'), 'mate', item=it, dens=.6, **k)
    it = S.item('canasto_social', 'Canasto con toallas', 'Bajo la repisa.', 'pasillo')
    S.add(bloque(5.80, 6.12, 0, .30, 11.52, 11.94, .035).color('#c9a77a'), 'ratan', item=it, dens=.6, **k)
    S.add(unir(*[torno([(0, 0), (.055, 0), (.058, .005), (.058, .235), (.055, .24), (0, .24)], 22, quiebre=50).color(c).mover(5.88 + .16 * (i % 2), .12, 11.62 + .11 * i) for i, c in enumerate(('#f3efe7', '#d9cdb8', '#f3efe7'))]), 'toalla_lisa', item=it, dens=.5, **k)


def espejo_redondo_cfg(S, M, r, it, an=.010):
    k = dict(hab='social', cfg=1, item=it)
    t = np.linspace(0, 2 * np.pi, 73)[:-1]
    S.add(M.poner(torno([(0, .022), (r, .022), (r + an, .024), (r + an, .036), (r, .036)], 72, quiebre=30).girar('x', 90)), 'laton', dens=.4, **k)
    m = cara_poligono(Polygon(np.stack([r * np.cos(t), r * np.sin(t)], 1)), 2, .0355, 1)
    m.uv = m.v[:, :2] / (2 * r) + .5
    S.add(M.poner(m), 'espejo_soc', uvo=(0, 0), **k)


# ------------------------------------------------------------------ cuarto de ropas: gas, agua caliente y tablero
BREAKERS = [   # (id, etiqueta corta, amperios, polos)
    ('luz_social', 'Luces sala, comedor y terraza', 15, 1), ('luz_cocina', 'Luces cocina y entrada', 15, 1), ('luz_hab', 'Luces habitación y estudio', 15, 1), ('luz_banos', 'Luces baños y ropas', 15, 1),
    ('tiras', 'Tiras LED y televisores', 20, 1), ('tomas_sala', 'Tomas sala y comedor', 20, 1), ('tomas_hab', 'Tomas habitación', 20, 1), ('tomas_estudio', 'Tomas estudio', 20, 1),
    ('cocina_a', 'Mesón norte (GFCI)', 20, 1), ('cocina_b', 'Mesón este e isla (GFCI)', 20, 1), ('nevera', 'Nevera y despensa', 20, 1), ('lavavajillas', 'Lavavajillas y triturador', 20, 1),
    ('micro', 'Microondas y cafetera', 20, 1), ('estufa', 'Estufa (chispa) y campana', 15, 1), ('banos', 'Tomas baños (GFCI)', 20, 1), ('terraza', 'Tomas terraza (GFCI)', 20, 1),
    ('lavadora', 'Lavadora', 20, 1), ('calentador', 'Calentador y detector de gas', 15, 1), ('secadora', 'Secadora 240 V', 30, 2), ('aire', 'Aire acondicionado 240 V', 40, 2),
]


def tablero(S):
    it = S.item('tablero', 'Tablero eléctrico', 'De 150 A con 20 circuitos rotulados. Abre la puerta y haz clic en un breaker para cortar ese circuito.', 'pasillo')
    k = dict(hab='lav', item=it, cfg=1)
    E = Marco('S', (6.36, 1.08, 8.0))
    W, H = .38, .84
    S.add(E.poner(unir(caja(0, W, 0, H, 0, .030, b=.003, sin='-z'), caja(.035, W - .035, .035, H - .035, .029, .034, b=.001, sin='-z', color='#d3d6d8'))), 'plastico', dens=.6, **k)
    # principal
    S.add(E.poner(unir(caja(W / 2 - .045, W / 2 + .045, H - .150, H - .070, .033, .046, b=.002, sin='-z', color='#232528'))), 'plastico', dens=.4, **k)
    nd = S.giro('brk_principal', 'Breaker principal · 150 A', E.p(W / 2, H - .110, .044), E.d(1, 0, 0), 26, 'pasillo', cfg=1, ini=1.0)
    S.add(E.poner(caja(W / 2 - .016, W / 2 + .016, H - .122, H - .098, .044, .060, b=.002, color='#e9e9e6')), 'plastico', nodo=nd, proxy='nulo', **k)
    y0, dy = H - .195, .0535
    S.proxy('p_brk', E.p(W / 2, H / 2, .06), .05, cfg=1)
    f = [0, 0]
    for i, (id, nom, amp, pol) in enumerate(BREAKERS):
        c = i % 2
        y = y0 - f[c] * dy
        f[c] += pol
        h = dy * pol - .006
        a, b = (.062, .180) if c == 0 else (W - .180, W - .062)
        S.add(E.poner(unir(caja(a, b, y - h, y, .033, .045, b=.0015, sin='-z', color='#1f2124'), caja(a - .024 if c == 0 else b + .003, a - .003 if c == 0 else b + .024, y - h * .75, y - h * .25, .0335, .0350, b=0, sin='-z', color='#f7f7f4'))), 'plastico', dens=.4, **k)
        u = b - .034 if c == 0 else a + .034
        nd = S.giro('brk_' + id, f'{nom} · {amp} A', E.p(u, y - h / 2, .044), E.d(0, 1, 0), 26 if c == 0 else -26, 'pasillo', cfg=1, ini=1.0)
        S.add(E.poner(caja(u - .012, u + .012, y - h / 2 - .009 * pol, y - h / 2 + .009 * pol, .044, .058, b=.0015, color='#e9e9e6' if pol == 1 else '#f0c38a')), 'plastico', nodo=nd, proxy='p_brk', **k)
    nd = S.giro('tablero', 'Puerta del tablero', E.p(.004, 0, .068), E.d(0, 1, 0), -118, 'pasillo', cfg=1)
    S.add(E.poner(caja(.004, W - .004, .004, H - .004, .062, .068, b=.002)), 'plastico', nodo=nd, dens=.7, **k)
    S.add(E.poner(caja(W - .045, W - .020, H / 2 - .02, H / 2 + .02, .068, .071, b=.001)), 'negro', nodo=nd, proxy='nulo', **k)
    S.add(E.poner(unir(*[caja(a, b, .002, H - .002, .030, .062, b=0, sin='-z +z') for a, b in ((.002, .010), (W - .010, W - .002))], *[caja(.010, W - .010, a, b, .030, .062, b=0, sin='-z +z -x +x') for a, b in ((.002, .010), (H - .010, H - .002))])), 'plastico', dens=.4, **k)


def cuarto_ropas(S):
    k = dict(hab='lav', cfg=1)
    tablero(S)
    # --- calentador de paso
    it = S.item('calentador', 'Calentador de paso a gas', 'Calienta el agua solo cuando la usas. Sale a la fachada por un ducto doble.', 'pasillo')
    M = Marco('N', (6.52, 0, 10.28))
    S.add(M.poner(unir(caja(0, .40, 1.28, 1.92, .012, .215, b=.014, sin='-z'), caja(.02, .38, 1.30, 1.90, 0, .012, b=0, sin='-z +z'))), 'esmalte', item=it, dens=.8, **k)
    S.add(M.poner(unir(caja(.13, .27, 1.40, 1.46, .215, .2165, b=0, sin='-z', color='#20343c'), caja(.05, .35, 1.86, 1.863, .215, .216, b=0, sin='-z', color='#9a9c9e'))), 'plastico', item=it, proxy='nulo', **k)
    S.add(M.poner(unir(cil([.20, 1.92, .115], [.20, CC, .115], .050, 26, tapas=False), torno([(.050, 0), (.062, 0), (.062, .03), (.050, .03)], 26, quiebre=30).mover(.20, 1.92, .115), torno([(.050, 0), (.085, 0), (.085, .012), (.050, .012)], 26, quiebre=30).mover(.20, CC - .012, .115))), 'acero_mate', item=it, dens=.5, **k)
    # --- gas
    ig = S.item('centro_gas', 'Centro de gas', 'Medidor, regulador, válvula automática y múltiple con una llave por aparato.', 'pasillo')
    S.proxy('p_cga', (6.95, .95, 10.05), .12, cfg=1)
    x, z = 7.02, 10.20
    S.add(unir(bloque(6.90, 7.14, 1.08, 1.34, 10.09, 10.27, .03).color('#b9bfc4'), caja(6.955, 7.085, 1.20, 1.27, 10.082, 10.092, b=.002).color('#f4f6f7'), torno([(0, 0), (.026, 0), (.026, .01), (0, .01)], 20, quiebre=30).girar('x', -90).mover(7.02, 1.135, 10.092).color('#7d8489')), 'mate', item=ig, proxy='p_cga', **k)
    am = [tubo([[7.08, CC, z], [7.08, 1.34, z]], .013, 12), tubo([[6.96, 1.08, z], [6.96, .74, z], [6.60, .74, z]], .012, 12), tubo([[6.60, .74, z], [6.20, .74, z]], .015, 12)]
    am += [tubo([[xx, .74, z], [xx, yy, z]], .009, 10) for xx, yy in ((6.52, .10), (6.38, .10), (6.32, 1.28))]
    S.add(unir(am).color('#e2b93b'), 'mate', item=ig, proxy='p_cga', **k)
    S.add(unir(torno([(0, 0), (.048, 0), (.052, .008), (.030, .020), (.022, .045), (0, .046)], 26, quiebre=40).girar('z', 90).mover(6.86, .74, z).color('#c9ccce'), caja(6.70, 6.78, .70, .78, z - .035, z + .035, b=.006).color('#3a3f44'), caja(6.715, 6.765, .78, .84, z - .025, z + .025, b=.004).color('#c8322b')), 'acero_mate', item=ig, proxy='p_cga', **k)
    ll = []
    for xx, yy in ((6.52, .56), (6.38, .56), (6.32, 1.02)):
        ll += [cil([xx, yy - .022, z], [xx, yy + .022, z], .015, 12).color('#d8b25e'), caja(xx - .007, xx + .007, yy - .045, yy + .02, z - .034, z - .026, b=.002).color('#c8322b')]
    ll += [cil([6.96, .98, z], [6.96, 1.03, z], .018, 12).color('#d8b25e'), caja(6.952, 6.968, .96, 1.05, z - .038, z - .030, b=.002).color('#c8322b')]
    S.add(unir(ll), 'mate', item=ig, proxy='p_cga', **k)
    # agua del calentador
    ia = S.item('agua_calentador', 'Agua del calentador', 'Entrada fría y salida caliente.', 'pasillo')
    S.add(unir(tubo([[6.24, 1.28, z], [6.24, .06, z]], .009, 10).color('#c97a4a'), tubo([[6.16, 1.28, z], [6.16, .06, z]], .009, 10).color('#c97a4a')), 'acero_mate', item=ia, proxy='p_cga', **k)
    idt = S.item('detector_gas', 'Detector de gas', 'Si detecta fuga, suena y cierra la válvula automática. El gas natural sube, por eso va arriba.', 'pasillo')
    S.add(Marco('N', (6.80, 2.30, 10.28)).poner(unir(caja(-.06, .06, -.04, .04, 0, .030, b=.008, sin='-z'), *[caja(-.035 + .012 * i, -.029 + .012 * i, -.02, .02, .030, .0305, b=0, sin='-z', color='#8a8f93') for i in range(5)])), 'plastico', item=idt, dens=.5, **k)
    # --- mesón de ropas
    it = S.item('mueble_ropas', 'Mueble de ropas', 'Tapa de roble para doblar, con dos puertas y repisa.', 'pasillo')
    M = Marco('O', (7.05, .0, 9.24))
    w, d, h = .98, .53, .88
    S.add(M.poner(caja(-.006, w, h - .035, h, -d, .02, b=.003, veta='x', sin='-z')), 'roble', item=it, dens=.8, **k)
    a = Marco('O', M.p(0, .08, 0))
    cuerpo(S, a, w, h - .117, d - .01, it, 'lav', entre=(.38,))
    S.add(M.poner(unir(caja(0, w, 0, .08, -.06, -.04, b=0, sin='-y -z'), caja(-.004, 0, 0, h - .036, -d, 0, b=0, sin='-y +y +x'))), 'laca', item=it, dens=.6, **k)
    for i in range(2):
        hoja_mueble(S, a, f'ropas_p{i + 1}', 'Mueble de ropas', w / 2 * i, w / 2 * (i + 1), 0, h - .117, 'izq' if i == 0 else 'der', it, 'pasillo', 'lav', cfg=2, w0=.0, pom=(w / 2 - .03 if i == 0 else w / 2 + .03, h - .19))
    S.proxy('p_mr0', a.p(w / 2, .16, -.2), .13, cfg=2)
    S.add(a.poner(unir(bloque(.08, .40, .02, .30, -.42, -.10, .03).color('#d9cdb8'), botella(.26, .05, .018, '#3f7cac', '#f2f2ee', '#dfeaf5').mover(.56, .02, -.2), botella(.24, .045, .016, '#8a9a86', '#f2f2ee', '#eef3ea').mover(.68, .02, -.22), bloque(.76, .94, .02, .22, -.36, -.12, .02).color('#b9a98f'))), 'mate', item=it, proxy='p_mr0', hab='lav', cfg=2)
    S.add(M.poner(unir(toalla(.32, .24, 4, .04, ('#f3efe7', '#8b97a3', '#f3efe7', '#d9cdb8')).mover(.72, h, -.26), toalla(.28, .22, 2, .035, ('#b9a98f', '#f3efe7')).mover(.72, h + .165, -.26))), 'toalla_lisa', item=it, dens=.5, **k)
    S.add(M.poner(caja(.0, w, 1.62, 1.648, -d, -d + .24, b=.002, veta='x', sin='-z')), 'nogal', item=it, dens=.7, **k)
    S.proxy('p_mr1', M.p(w / 2, 1.76, -d + .12), .10, cfg=1)
    S.add(M.poner(unir(*[bloque(u, u + .27, 1.65, 1.84, -d + .02, -d + .22, .025).color('#c9a77a') for u in (.04, .34)], jarron('cilindro', .16, .05).color('#e8dfcf').mover(.76, 1.65, -d + .12))), 'mate', item=it, proxy='p_mr1', **k)
    # --- arenero
    it = S.item('arenero', 'Arenero del gato', 'Cerrado, con entrada redonda y filtro de olores.', 'pasillo')
    x0, x1, z0, z1 = 5.79, 6.22, 9.42, 9.94
    S.add(bloque(x0, x1, 0, .24, z0, z1, .05).color('#e9e6df'), 'plastico', item=it, dens=.7, **k)
    S.add(bloque(x0 + .005, x1 - .005, .235, .44, z0 + .005, z1 - .005, .09).color('#8d9aa0'), 'plastico', item=it, dens=.7, **k)
    S.add(torno([(0, 0), (.105, 0), (.112, .002), (.112, .006), (0, .006)], 36, quiebre=40).girar('z', -90).mover(x1 - .004, .27, (z0 + z1) / 2).color('#2b2f33'), 'mate', item=it, dens=.5, **k)

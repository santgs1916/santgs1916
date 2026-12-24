"""Sala, comedor, habitación, estudio, entrada y balcón."""
import os
from muebles_base import *
AQUI = os.path.dirname(os.path.abspath(__file__))
TELA = '#ffffff'   # el color lo da la textura


def dibujar(S):
    sala(S)
    comedor(S)
    estudio(S)
    entrada(S)
    habitacion(S)
    closet(S)
    balcon(S)


def bloque(x0, x1, y0, y1, z0, z1, r=.03, n=5, ab=.004, al=.002, seed=0):
    return cojin(x1 - x0, y1 - y0, z1 - z0, r, n, ab, al, semilla=seed).mover((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def cojin_tela(nombre='cojin'):
    d = np.load(os.path.join(AQUI, 'tela_almohadas.npz'))
    v, f = d[nombre + '_v'], d[nombre + '_f']
    v = v[:, [0, 2, 1]] * np.array([1, 1, -1])  # z de Blender -> y
    m = Malla(v, v * 0, v[:, [0, 2]], f)
    return soldar_normales(m)


def sala(S):
    k = dict(hab='sala')
    # --- sofá
    it = S.item('sofa', 'Sofá gris de dos puestos', 'Tela gris azulada, líneas rectas. 1,81 × 0,89 m, mira hacia el televisor.', 'sala')
    x0, x1, z0, z1 = .23, 2.04, 2.39, 3.28
    S.add(bloque(x0, x0 + .215, .055, .665, z0, z1, .035).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x1 - .215, x1, .055, .665, z0, z1, .035).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x0 + .213, x1 - .213, .055, .665, z0, z0 + .215, .035).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x0 + .213, x1 - .213, .055, .275, z0 + .20, z1 - .012, .02).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x0 + .216, x1 - .216, .272, .445, z0 + .213, z1 - .004, .05, 6, .012, .004).color(TELA), 'tela', item=it, **k)
    S.add(unir([caja(x, x + .05, 0, .058, z, z + .05, b=.003, sin='-y +y') for x in (x0 + .05, x1 - .10) for z in (z0 + .05, z1 - .10)]), 'negro', item=it, dens=.4, **k)
    it = S.item('cojines', 'Dos cojines blancos', 'En la esquina derecha del sofá.', 'sala')
    a = cojin_tela().escalar(.92, .82, .92).girar('x', 68).girar('y', 6).mover(1.60, .625, 2.705)
    b = cojin_tela().escalar(.88, .80, .88).girar('y', 90).girar('x', 70).girar('y', -84).mover(1.735, .615, 2.985)
    S.add(unir(a, b).color('#f3f0ea'), 'lino', item=it, dens=.8, **k)
    # --- sillón
    it = S.item('sillon', 'Sillón gris', 'A juego con el sofá. 0,82 × 1,06 m, mira hacia el balcón.', 'sala')
    x0, x1, z0, z1 = 2.17, 3.00, 3.35, 4.41
    S.add(bloque(x0, x1, .055, .665, z0, z0 + .205, .035).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x0, x1, .055, .665, z1 - .205, z1, .035).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x1 - .215, x1, .055, .665, z0 + .203, z1 - .203, .035).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x0 + .012, x1 - .20, .055, .275, z0 + .203, z1 - .203, .02).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x0 + .004, x1 - .213, .272, .445, z0 + .206, z1 - .206, .05, 6, .012, .004).color(TELA), 'tela', item=it, **k)
    S.add(unir([caja(x, x + .05, 0, .058, z, z + .05, b=.003, sin='-y +y') for x in (x0 + .05, x1 - .10) for z in (z0 + .05, z1 - .10)]), 'negro', item=it, dens=.4, **k)
    # --- mesa de centro
    it = S.item('mesa_centro', 'Mesa de centro', 'Madera oscura, 77 × 53 cm, con entrepaño abajo.', 'sala')
    x0, x1, z0, z1 = .93, 1.70, 3.60, 4.13
    S.add(caja(x0, x1, .32, .36, z0, z1, b=.004, veta='x'), 'wengue', item=it, **k)
    S.add(unir([caja(x, x + .055, 0, .32, z, z + .055, b=.003, veta='y', sin='-y +y') for x in (x0 + .02, x1 - .075) for z in (z0 + .02, z1 - .075)] +
               [caja(x0 + .06, x1 - .06, .275, .32, z, z + .02, b=.002, veta='x', sin='+y') for z in (z0 + .035, z1 - .055)]), 'wengue', item=it, dens=.7, **k)
    S.add(caja(x0 + .03, x1 - .03, .105, .125, z0 + .03, z1 - .03, b=.003, veta='x'), 'wengue', item=it, dens=.7, **k)
    it = S.item('revista', 'Revista', 'Sobre la mesa de centro, tonos azul y blanco.', 'sala')
    q = unir(caja(-.11, .11, 0, .008, -.15, .15, b=.001, color='#eef2f5'), plano([-.109, .0085, -.149], [.218, 0, 0], [0, 0, .298], n=[0, 1, 0], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]]))
    S.add(caja(-.11, .11, 0, .008, -.15, .15, b=.001, color='#eef2f5').girar('y', -7).mover(1.50, .36, 3.85), 'mate', item=it, dens=.6, **k)
    S.add(plano([-.109, .0085, -.149], [.218, 0, 0], [0, 0, .298], n=[0, 1, 0], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]]).girar('y', -7).mover(1.50, .36, 3.85), 'revista', item=it, uvo=(0, 0), ocluye=False, **k)
    # --- mueble del televisor
    it = S.item('mueble_tv', 'Mueble bajo del televisor', 'Madera oscura, 1,50 m de largo y 42 cm de alto, con tres cajones.', 'sala')
    M = Marco('N', (1.91, 0, 5.085))
    w, h, d = 1.51, .42, .27
    S.add(M.poner(unir(caja(0, w, h - .03, h, -d, .022, b=.003, veta='x', sin='-z'), caja(0, .025, .05, h - .03, -d, .0, b=.002, veta='y', sin='-z +y'), caja(w - .025, w, .05, h - .03, -d, .0, b=.002, veta='y', sin='-z +y'),
                       caja(.0, w, .035, .06, -d, .0, b=.002, veta='x', sin='-z'), caja(.03, w - .03, 0, .035, -d, -.03, b=0, sin='-y +y'))), 'wengue', item=it, dens=.8, **k)
    a = (w - .05) / 3
    fn = [t_controles, t_juegos, t_libros]
    for i in range(3):
        cajon(S, M, f'tv_caj_{i + 1}', 'Cajón del mueble del televisor', .025 + a * i, .025 + a * (i + 1), .062, h - .032, .245, it, 'sala', 'sala', cfg=1, estilo='lisa', mat='wengue', veta='x', t=.018,
              pom=(.025 + a * (i + .5), .225), pom_malla=tirador(.16, False, .0045, .022), pom_mat='acero', mat_c='wengue', dentro=fn[i], ext=.19, w0=-.002)
    it = S.item('televisor', 'Televisor', 'De 43 pulgadas, pegado a la pared (desde arriba solo se ve su borde). Con un clic se enciende.', 'sala')
    M = Marco('N', (1.155, 1.12, 5.36))
    S.add(M.poner(unir(caja(-.485, .485, -.28, .28, .012, .045, b=.004), caja(-.2, .2, -.12, .12, 0, .012, b=0, sin='-z +z'))), 'negro', item=it, dens=.8, **k)
    S.add(M.poner(plano([-.475, -.262, .0456], [.95, 0, 0], [0, .533, 0], n=[0, 0, 1], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]])), 'pantalla', item=it, uvo=(0, 0), ocluye=False, **k)
    it = S.item('parlantes', 'Dos parlantes blancos', 'Pequeños, uno a cada lado del televisor.', 'sala')
    for x in (.585, 1.725):
        S.add(Marco('N', (x, 1.02, 5.36)).poner(unir(caja(-.04, .04, -.07, .07, 0, .085, b=.006, sin='-z', color='#f4f4f2'), torno([(0, 0), (.026, 0), (.028, .002), (.022, .0035), (0, .001)], 18, quiebre=50).girar('x', 90).mover(0, -.02, .085).color('#6e7074'), torno([(0, 0), (.011, 0), (.011, .002), (0, .003)], 14, quiebre=50).girar('x', 90).mover(0, .036, .085).color('#6e7074'))), 'plastico', item=it, dens=.6, **k)
    it = S.item('caja_blanca', 'Caja blanca', 'Decodificador sobre el mueble del televisor.', 'sala')
    S.add(unir(caja(1.13, 1.47, .42, .475, 5.115, 5.315, b=.006, color='#f5f5f3'), caja(1.40, 1.412, .443, .449, 5.1135, 5.116, b=0, color='#3aa0d8', sin='+z')), 'plastico', item=it, dens=.8, **k)
    it = S.item('figura', 'Figura decorativa', 'Forma orgánica clara, como un caracol.', 'sala')
    S.add(caracol().mover(.53, .42, 5.20), 'loza', item=it, dens=.8, **k)
    # --- planta de piso
    it = S.item('planta_sala', 'Planta de hojas finas', 'Tipo drácena, detrás del sillón, en matera oscura.', 'sala')
    c = (2.56, 2.87)
    S.add(torno([(0, 0), (.11, 0), (.12, .01), (.155, .30), (.145, .30), (.135, .26), (0, .26)], 28, quiebre=40).color('#3b3735').mover(c[0], 0, c[1]), 'loza', item=it, dens=.8, **k)
    S.add(torno([(.137, .262), (0, .268)], 22).color('#3a2a1e').mover(c[0], 0, c[1]), 'mate', item=it, dens=.5, **k)
    S.proxy('p_drac', (c[0], .72, c[1]), .26, ry=.30, tam=.7)
    S.add(dracena(.62, 86, .40).mover(c[0], .26, c[1]), 'hoja', item=it, proxy='p_drac', **k)


def t_controles(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    ms = [caja(u0 + .05, u0 + .095, v0, v0 + .018, w0 + .02, w0 + .19, b=.004).color('#232325'), caja(u0 + .12, u0 + .16, v0, v0 + .018, w0 + .02, w0 + .17, b=.004).color('#e6e6e3'), caja(u0 + .22, u0 + .36, v0, v0 + .03, w0 + .03, w0 + .15, b=.004).color('#5b6b78')]
    S.add(M.poner(unir(ms)), 'mate', nodo=nd, hab='sala', cfg=cfg, dens=.35)


def t_juegos(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    ms = [caja(u0 + .03 + .017 * i, u0 + .045 + .017 * i, v0, v0 + .17, w0 + .03, w0 + .165, b=.001).color(['#2f6db3', '#c23b2a', '#2b2b2d', '#3f7d4a', '#e0a43a'][i % 5]) for i in range(16)]
    S.add(M.poner(unir(ms)), 'mate', nodo=nd, hab='sala', cfg=cfg, dens=.3)


def t_libros(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    ms = [caja(u0 + .03, u0 + .22, v0, v0 + .03, w0 + .02, w0 + .17, b=.001).color('#8a9a86'), caja(u0 + .035, u0 + .21, v0 + .03, v0 + .055, w0 + .025, w0 + .16, b=.001).color('#d9b98a'), caja(u0 + .27, u0 + .42, v0, v0 + .06, w0 + .03, w0 + .17, b=.004).color('#b9a37e')]
    S.add(M.poner(unir(ms)), 'mate', nodo=nd, hab='sala', cfg=cfg, dens=.35)


def caracol():
    n, m = 60, 12
    t = np.linspace(0, 1, n)
    a = t * 2.35 * 2 * np.pi
    R = .012 + .055 * t ** 1.3
    r = .008 + .042 * t ** 1.2
    c = np.stack([R * np.cos(a), .052 + .020 * (1 - t), R * np.sin(a)], 1)
    b = tubo(c, r, m).escalar(1, .95, 1)
    y = b.v[:, 1].min()
    return b.mover(0, -y, 0).color('#efe4da')


def silla_comedor():
    sp = np.array([(.222, .418), (.212, .434), (.17, .443), (.09, .441), (.0, .434), (-.09, .436), (-.15, .452), (-.188, .50), (-.206, .575), (-.218, .66), (-.228, .745), (-.234, .795), (-.236, .815), (-.236, .822)])
    hw = np.array([.150, .188, .212, .226, .230, .226, .220, .214, .212, .212, .204, .176, .130, .085])
    li = np.array([.004, .012, .02, .026, .03, .034, .042, .05, .054, .05, .042, .034, .024, .016])
    s = np.linspace(0, 1, 26)
    k = np.linspace(0, 1, len(sp))
    sp2 = suave(np.c_[sp, np.zeros(len(sp))], 26)[:, :2]
    hw2, li2 = np.interp(s, k, hw), np.interp(s, k, li)
    T = normal(np.gradient(sp2, axis=0))
    Nz, Ny = T[:, 1], -T[:, 0]   # normal hacia arriba/adelante
    if Ny[5] < 0:
        Nz, Ny = -Nz, -Ny
    u = np.linspace(-1, 1, 17)
    P = np.zeros((17, 26, 3))
    for i, q in enumerate(u):
        f = np.abs(q) ** 2.6
        P[i, :, 0] = hw2 * q * (1 - .05 * np.abs(q))
        P[i, :, 2] = sp2[:, 0] + Nz * li2 * f
        P[i, :, 1] = sp2[:, 1] + Ny * li2 * f
    m = cascaron(P, .007)
    pat, met = [], []
    ar = [(-.125, .10), (.125, .10), (.115, -.115), (-.115, -.115)]
    ab = [(-.205, .185), (.205, .185), (.19, -.215), (-.19, -.215)]
    for (a, b), (c, d) in zip(ar, ab):
        pat.append(tubo([[a, .428, b], [(a + c) / 2, .214, (b + d) / 2], [c, 0, d]], [.0125, .0145, .0095], 10))
    P0 = [np.array([ar[i][0] * .55 + ab[i][0] * .45, .235, ar[i][1] * .55 + ab[i][1] * .45]) for i in range(4)]
    P1 = [np.array([ar[i][0] * .95 + ab[i][0] * .05, .405, ar[i][1] * .95 + ab[i][1] * .05]) for i in range(4)]
    for i in range(4):
        j = (i + 1) % 4
        met += [cil(P0[i], P1[j], .003, 5), cil(P0[j], P1[i], .003, 5)]
    return m, unir(pat), unir(met)


def cascaron(P, esp):
    a = rejilla(P)
    n = a.n.reshape(P.shape)
    if n[P.shape[0] // 2, 5, 1] < 0:
        a.n = -a.n
        a.f = a.f[:, ::-1]
        n = -n
    Q = P - n * esp
    b = rejilla(Q)
    if (b.n * a.n).sum(1).mean() > 0:
        b.n = -b.n
        b.f = b.f[:, ::-1]
    ms = [a, b]
    for A, B in ((P[0], Q[0]), (P[-1], Q[-1]), (P[:, 0], Q[:, 0]), (P[:, -1], Q[:, -1])):
        M_ = np.stack([A, B], 0)
        r = rejilla(M_)
        c = P.reshape(-1, 3).mean(0)
        k = ((r.v - c) * r.n).sum(1).mean()
        if k < 0:
            r.n = -r.n
            r.f = r.f[:, ::-1]
        ms.append(r)
    return unir(ms)


def poner_silla(S, id, nombre, x, z, ang, hab_n, desc):
    it = S.item(id, nombre, desc, hab_n)
    c, p, m = silla_comedor()
    for q, mt, d in ((c.color('#f4f3f0'), 'plastico', .8), (p, 'roble', .6), (m, 'negro', None)):
        S.add(q.girar('y', ang).mover(x, 0, z), mt, hab='sala', item=it, dens=d or .5, proxy='nulo' if d is None else None)


def comedor(S):
    k = dict(hab='sala')
    it = S.item('mesa_comedor', 'Mesa de comedor', 'Tapa de madera clara, patas blancas. 85 × 74 cm, para cuatro.', 'comedor')
    x0, x1, z0, z1 = 1.59, 2.44, .857, 1.595
    S.add(caja(x0, x1, .722, .75, z0, z1, b=.003, veta='x'), 'fresno', item=it, dens=1.1, **k)
    S.add(unir([caja(x, x + .05, 0, .722, z, z + .05, b=.003, sin='-y +y') for x in (x0 + .012, x1 - .062) for z in (z0 + .012, z1 - .062)] +
               [caja(x0 + .06, x1 - .06, .65, .722, z, z + .02, b=.002, sin='+y -x +x') for z in (z0 + .025, z1 - .045)] + [caja(x, x + .02, .65, .722, z0 + .06, z1 - .06, b=.002, sin='+y -z +z') for x in (x0 + .025, x1 - .045)]), 'laca', item=it, dens=.7, **k)
    for id, n, x, z, a in (('silla_n', 'norte', 1.99, .60, 3), ('silla_o', 'del lado de la ventana', 1.33, 1.29, 86), ('silla_e', 'del lado de la cocina', 2.71, 1.245, -87), ('silla_s', 'sur', 2.08, 1.85, 176)):
        poner_silla(S, id, 'Silla de comedor (' + n + ')', x, z, a, 'comedor', 'Carcasa blanca de una pieza y patas de madera clara.')
    it = S.item('flores_comedor', 'Florero con tulipanes blancos', 'En el centro de la mesa, florero verde oscuro.', 'comedor')
    c = np.array([2.03, .75, 1.15])
    S.add(torno([(0, 0), (.036, 0), (.044, .02), (.046, .07), (.036, .12), (.033, .145), (.037, .15), (.032, .15), (.030, .12), (0, .10)], 24, quiebre=55).color('#27332a').mover(*c), 'loza', item=it, dens=.8, **k)
    S.proxy('p_tul', c + [0, .26, 0], .10)
    rs = np.random.RandomState(12)
    ms = []
    for i in range(11):
        a = i * 2.39996
        rr = .03 + .065 * np.sqrt(i / 11)
        t = c + [rr * np.cos(a) * 1.15, .255 + .07 * rs.rand() - rr * .3, rr * np.sin(a) * 1.15]
        ms.append(tubo(suave([c + [0, .12, 0], c + [rr * .35 * np.cos(a), .19, rr * .35 * np.sin(a)], t], 6), .0024, 5).color('#5c7d3c'))
        ms.append(flor('tulipan', ['#fbfaf4', '#f6f4e9', '#fffdf6'][i % 3], .0195).girar('z', -rr * 260 * np.cos(a)).girar('x', rr * 260 * np.sin(a)).mover(*t))
        if i % 2 == 0:
            ms.append(hoja_cinta(c + [0, .13, 0], [np.cos(a + .5) * .7, 1, np.sin(a + .5) * .7], .17, .013, .45, '#3f6a2c', '#7ea052', 5))
    S.add(unir(ms), 'hoja', item=it, proxy='p_tul', **k)
    # --- aparador
    it = S.item('aparador', 'Aparador de madera oscura', '1,46 m de largo, bajo la ventana. Dos cajones y dos puertas con tiradores metálicos curvos.', 'comedor')
    M = Marco('E', (.575, 0, 2.05))
    w, h, d = 1.46, .76, .47
    S.add(M.poner(unir(caja(-.008, w + .008, h - .03, h, -d - .005, .03, b=.004, veta='x'), caja(0, .022, .07, h - .03, -d, 0, b=.002, veta='y', sin='+y'), caja(w - .022, w, .07, h - .03, -d, 0, b=.002, veta='y', sin='+y'),
                       caja(0, w, .055, .075, -d, 0, b=.002, veta='x'), caja(.022, w - .022, .535, .552, -d, 0, b=.001, veta='x', sin='-x +x -z'), caja(w / 2 - .009, w / 2 + .009, .075, h - .03, -d, 0, b=.001, veta='y', sin='+y -y -z'),
                       caja(.0, w, .075, h - .03, -d, -d + .01, b=0, veta='x', sin='-x +x +z'), *[caja(u, u + .05, 0, .055, z, z + .05, b=.002, sin='-y +y') for u in (.03, w - .08) for z in (-.06, -d + .01)])), 'caoba', item=it, dens=.85, **k)
    arcoh = tubo(suave([[-.135, 0, 0], [-.10, 0, .026], [0, 0, .042], [.10, 0, .026], [.135, 0, 0]], 14), .006, 8)
    for i in range(2):
        a, b = (.022, w / 2 - .009) if i == 0 else (w / 2 + .009, w - .022)
        m = Marco('E', M.p(a, .075, 0))
        ww = b - a
        cuerpo(S, m, ww, .46, d - .012, it, 'sala', mat='caoba', t=.003, entre=(.235,), veta='x', frente=False)
        hoja_mueble(S, m, f'apar_p{i + 1}', 'Puerta del aparador', 0, ww, 0, .46, 'izq' if i == 0 else 'der', it, 'comedor', 'sala', estilo='lisa', mat='caoba', veta='x', w0=-.02, pom=(ww / 2, .37), pom_malla=arcoh, pom_mat='acero')
        cajon(S, m, f'apar_c{i + 1}', 'Cajón del aparador', 0, ww, .478, .655, .42, it, 'comedor', 'sala', cfg=2, estilo='lisa', mat='caoba', veta='x', w0=-.02, mat_c='caoba', pom=(ww / 2, .567), pom_malla=arcoh, pom_mat='acero', dentro=[d_cub2, d_velas][i])
        S.proxy(f'p_ap{i}a', m.p(ww / 2, .10, -.2), .11, cfg=1)
        S.proxy(f'p_ap{i}b', m.p(ww / 2, .33, -.2), .11, cfg=1)
        if i == 0:
            A = [pila_platos(6, .135).mover(.17, .006, -.2), pila_platos(5, .10).mover(.45, .006, -.2)]
            B = [cuenco(.12, .08).mover(.18, .25, -.2), taza().mover(.38, .25, -.14), taza().girar('y', 60).mover(.50, .25, -.14), taza().girar('y', 200).mover(.44, .25, -.26)]
            S.add(m.poner(unir(A).color('#f3f1ec')), 'loza', item=it, cfg=1, proxy='p_ap0a', **k)
            S.add(m.poner(unir(B).color('#e9e2d4')), 'loza', item=it, cfg=1, proxy='p_ap0b', **k)
        else:
            A = [botella(.21, .034, .013, '#1f2f22', '#5a1420', '#efe6d2').mover(.12 + .085 * j, .006, -.2) for j in range(3)] + [paquete(.22, .10, .20, '#8b5a3c', '#d9c3a0').mover(.52, .006, -.2)]
            B = [toalla(.3, .26, 3, .025, ('#e7dfcf', '#b08d6a', '#8d9a8b')).mover(.2, .238, -.2), paquete(.18, .14, .18, '#3f4f5a', '#c9b98a').mover(.52, .238, -.2)]
            S.add(m.poner(unir(A)), 'mate', item=it, cfg=1, proxy='p_ap1a', **k)
            S.add(m.poner(unir(B)), 'mate', item=it, cfg=1, dens=.35, **k)
    it = S.item('adorno', 'Florero blanco pequeño', 'Sobre el aparador, con una ramita verde.', 'comedor')
    c = np.array([.40, .76, 1.22])
    S.add(torno([(0, 0), (.03, 0), (.052, .035), (.05, .07), (.024, .10), (.02, .125), (.028, .14), (.023, .14), (.016, .125), (0, .11)], 24, quiebre=55).color('#f1eee8').mover(*c), 'loza', item=it, dens=.8, **k)
    S.proxy('p_ado', c + [0, .22, 0], .08)
    ms = []
    for i in range(3):
        a = 1.2 + i * .9
        e = c + [.10 * np.cos(a), .24 + .05 * i, .10 * np.sin(a)]
        cu = suave([c + [0, .12, 0], c + [.03 * np.cos(a), .20, .03 * np.sin(a)], e], 10)
        ms.append(tubo(cu, .0017, 5).color('#58663a'))
        for j in range(3, 10):
            for s in (-1, 1):
                ms.append(hoja_cinta(cu[j], [np.cos(a + s * 1.3), .35, np.sin(a + s * 1.3)], .045, .011, .3, '#3c5a2a', '#799456', 4))
        ms.append(esfera(e, .011, 10, 7).color('#f7f4ec'))
    S.add(unir(ms), 'hoja', item=it, proxy='p_ado', **k)
    # --- cuadros
    for i, (a, b) in enumerate(((.95, 1.61), (2.146, 2.80))):
        it = S.item(f'cuadro_{i + 1}', f'Cuadro abstracto {i + 1}', 'Vertical, 66 × 156 cm, marco café oscuro y paspartú blanco.', 'comedor')
        cuadro(S, Marco('S', (a, .75, .002)), b - a, 1.56, f'arte{i + 1}', it, 'sala')


def cuadro(S, M, w, h, tex, it, hab, an=.028, pas=.07):
    k = dict(item=it, hab=hab)
    S.add(M.poner(unir(caja(0, w, 0, an, 0, .03, b=.003, veta='x', sin='-z'), caja(0, w, h - an, h, 0, .03, b=.003, veta='x', sin='-z'), caja(0, an, an, h - an, 0, .03, b=.003, veta='y', sin='-z -y +y'), caja(w - an, w, an, h - an, 0, .03, b=.003, veta='y', sin='-z -y +y'))), 'wengue', dens=.8, **k)
    S.add(M.poner(plano([an, an, .014], [w - 2 * an, 0, 0], [0, h - 2 * an, 0], n=[0, 0, 1], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]])), tex, uvo=(0, 0), **k)


def d_cub2(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    ms = []
    for i, t in enumerate(('tenedor', 'cuchillo', 'cuchara')):
        for j in range(6):
            ms.append(cubierto(t).mover(u0 + .08 + .12 * i + .017 * j, v0 + .003, w0 + .08))
    S.add(M.poner(caja(u0 + .02, u1 - .02, v0, v0 + .003, w0 + .02, w1 - .02, b=0).color('#5a2430')), 'mate', nodo=nd, hab='sala', cfg=cfg, dens=.3)
    S.add(M.poner(unir(ms)), 'acero', nodo=nd, hab='sala', proxy='nulo')


def d_velas(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    ms = [cil([u0 + .06 + .035 * i, v0 + .014, w0 + .06], [u0 + .06 + .035 * i, v0 + .014, w0 + .28], .011, 10).color(['#f3ead6', '#b5402f', '#f3ead6', '#2f4858'][i]) for i in range(4)] + [toalla(.24, .24, 3, .02, ('#d9c9a8', '#8d9a8b', '#efe9dc')).mover(u0 + .42, v0, w0 + .18)]
    S.add(M.poner(unir(ms)), 'mate', nodo=nd, hab='sala', cfg=cfg, dens=.35)


def estudio(S):
    k = dict(hab='sala')
    it = S.item('escritorio', 'Escritorio', 'Tapa gris oscura de 1,14 × 0,59 m, encajada en el nicho junto a la entrada.', 'estudio')
    S.add(caja(3.765, 4.908, .71, .75, 4.262, 4.848, b=.004, veta='x'), 'gris', item=it, dens=1.1, **k)
    S.add(caja(3.765, 3.80, 0, .71, 4.275, 4.848, b=.003, sin='-y +y'), 'laca', item=it, dens=.8, **k)
    S.add(caja(3.80, 4.908, .64, .71, 4.82, 4.848, b=.002, sin='+y +x -x +z'), 'laca', item=it, dens=.6, **k)
    poner_silla(S, 'silla_estudio', 'Silla del escritorio', 4.30, 4.17, 24, 'estudio', 'Blanca, igual a las del comedor, un poco girada.')
    it = S.item('recipiente', 'Recipiente redondo blanco', 'Cerámica, en la esquina del escritorio.', 'estudio')
    S.add(unir(torno([(0, 0), (.05, 0), (.066, .02), (.07, .05), (.062, .075), (.055, .078)], 26, quiebre=50), torno([(.06, .077), (.05, .092), (.012, .098), (.012, .108), (0, .11)], 26, quiebre=50)).color('#f7f6f3').mover(3.905, .75, 4.70), 'loza', item=it, dens=.8, **k)
    it = S.item('rosas', 'Ramo de rosas', 'Blancas con dos rojas, en florero bajo.', 'estudio')
    c = np.array([4.73, .75, 4.60])
    S.add(torno([(0, 0), (.042, 0), (.055, .03), (.05, .09), (.044, .11), (.048, .115), (.042, .115), (.04, .1), (0, .09)], 24, quiebre=55).color('#53474a').mover(*c), 'loza', item=it, dens=.8, **k)
    S.proxy('p_ros', c + [0, .19, 0], .11)
    rs = np.random.RandomState(3)
    ms = []
    for i in range(15):
        a = i * 2.39996
        rr = .098 * np.sqrt((i + .3) / 15)
        t = c + [rr * np.cos(a), .19 - rr * .55 + .012 * rs.rand(), rr * np.sin(a)]
        col = '#8f1626' if i in (4, 9, 14) else ['#f7efe6', '#fbf6ee', '#f1e2d3'][i % 3]
        ms.append(flor('rosa', col, .0275).girar('z', -rr * 420 * np.cos(a)).girar('x', rr * 420 * np.sin(a)).mover(*t))
        ms.append(tubo([c + [0, .09, 0], t], .002, 4).color('#48603a'))
        if i % 2:
            ms.append(hoja_cinta(c + [rr * .5 * np.cos(a), .12, rr * .5 * np.sin(a)], [np.cos(a), .25, np.sin(a)], .09, .017, .5, '#35502a', '#6f8a4a', 4))
    S.add(unir(ms), 'hoja', item=it, proxy='p_ros', **k)


def entrada(S):
    # --- clóset de abrigos
    it = S.item('closet_abrigos', 'Clóset de abrigos', 'Junto a la entrada: entrepaño de madera oscura, barra y tablero eléctrico.', 'entrada')
    from obra import marco_puerta
    marco_puerta(S, 'z', 4.24, 4.36, 5.08, 6.13, 2.12, it, 'sala', cajas=(True, False))
    M = Marco('N', (6.112, .008, 4.262))
    w = 1.014
    for i, l in enumerate(('izq', 'der')):
        a, b = (0, w / 2) if i == 0 else (w / 2, w)
        hoja_mueble(S, M, f'abrigos_{i + 1}', 'Clóset de abrigos', a, b, 0, 2.09, l, it, 'entrada', 'sala', t=.028, w0=-.03, marco=.08, pom=(w / 2 - .035 if i == 0 else w / 2 + .035, 1.0), pom_malla=perilla(.015))
    k = dict(hab='abrigos', item=it, cfg=1)
    S.add(caja(4.992, 6.218, 1.74, 1.765, 4.55, 4.928, b=.002, veta='x', sin='-x +x +z'), 'wengue', dens=.7, **k)
    S.add(cil([4.992, 1.66, 4.68], [6.218, 1.66, 4.68], .0125, 12, tapas=False), 'acero', proxy='nulo', hab='abrigos', item=it)
    cols = ['#2f3a45', '#7a5a3c', '#3d3a36', '#a5472f', '#5f6b52']
    for i, x in enumerate((5.42, 5.53, 5.65, 5.80, 5.93)):
        S.add(prenda(.92 + .06 * (i % 3), .42, .075, i + 20).color(cols[i]).girar('y', (i * 37 % 13) - 6).mover(x, 1.60, 4.68), 'mate', dens=.5, **k)
        S.add(gancho().mover(x, 1.612, 4.68), 'acero', proxy='nulo', hab='abrigos', item=it)
    z = [par_zapatos(col='#4a3323', suela='#c9b79a').girar('y', 180).mover(5.40, 0, 4.72), par_zapatos(col='#e9e7e2', suela='#ffffff').girar('y', 180).mover(5.66, 0, 4.72), par_zapatos(col='#26272a', suela='#e9e6df').girar('y', 180).mover(5.92, 0, 4.72)]
    S.add(unir(z), 'mate', dens=.35, **k)
    S.add(unir(cil([6.13, .02, 4.80], [6.13, .80, 4.86], .022, 10).color('#24343f'), tubo(arco([6.13, .80, 4.835], .03, 0, 180, 8, 'zy'), .008, 7).color('#6b4a2e')), 'mate', dens=.35, **k)
    # tablero eléctrico dentro del clóset
    it2 = S.item('tablero', 'Tablero eléctrico', 'Dentro del clóset de abrigos, cerca de la entrada (ubicación propuesta).', 'entrada')
    E = Marco('E', (4.99, 1.36, 4.80))
    S.add(E.poner(unir(caja(0, .30, 0, .36, 0, .05, b=.003, sin='-z'), caja(.03, .27, .03, .33, .049, .052, b=0, sin='-z', color='#c9ccce'))), 'plastico', hab='abrigos', item=it2, cfg=1, dens=.5)
    S.add(E.poner(unir([caja(.05 + .035 * i, .077 + .035 * i, y, y + .08, .051, .062, b=.002, sin='-z', color='#26282b') for i in range(6) for y in (.075, .20)])), 'plastico', hab='abrigos', item=it2, cfg=1, dens=.4)
    nd = S.giro('tablero', 'Tablero eléctrico', E.p(0, 0, .066), E.d(0, 1, 0), -115, 'entrada', cfg=2)
    S.add(E.poner(caja(.0, .30, .0, .36, .054, .066, b=.003)), 'plastico', nodo=nd, hab='abrigos', item=it2, cfg=1, dens=.5)


def habitacion(S):
    k = dict(hab='hab')
    it = S.item('cama', 'Cama doble', 'Base y cabecero bajo de madera oscura. 1,70 × 2,02 m.', 'habitacion')
    x0, x1 = -1.24, .46
    S.add(unir(caja(x0, x1, .07, .30, 7.06, 9.02, b=.004, veta='z', sin='+z'), caja(x0 + .10, x1 - .10, 0, .07, 7.18, 8.95, b=0, sin='-y +y')), 'wengue', item=it, dens=.8, **k)
    S.add(caja(x0 - .06, x1 + .02, .16, .80, 9.022, 9.085, b=.005, veta='x', sin='+z'), 'wengue', item=it, dens=.9, **k)
    S.add(cojin(1.60, .24, 1.94, .06, 6, .004, .003).mover(-.39, .385, 8.045).color('#f1efea'), 'lino', item=it, dens=.7, **k)
    it = S.item('tendido', 'Tendido blanco', 'Edredón mullido puesto en diagonal, como en la imagen.', 'habitacion')
    S.add(edredon(), 'lino', item=it, dens=1.15, **k)
    it = S.item('almohadas', 'Dos almohadas grandes', 'Blancas, apoyadas en el cabecero.', 'habitacion')
    a = cojin_tela('almohada').escalar(1.06, .72, .98).girar('x', 38).girar('y', 5).mover(-.73, .690, 8.735)
    b = cojin_tela('almohada').escalar(1.04, .74, .98).girar('y', 180).girar('x', 36).girar('y', -7).mover(-.03, .690, 8.730)
    S.add(unir(a, b).color('#fbfaf7'), 'lino', item=it, dens=1.0, **k)
    for n, (a, b, xl) in enumerate(((-1.73, -1.29, -1.51), (.54, 1.02, .78))):
        it = S.item(f'mesa_noche_{n + 1}', 'Mesa de noche ' + ('del lado de la ventana' if n == 0 else 'del lado del clóset'), 'Madera oscura, con un cajón y nicho abierto.', 'habitacion')
        M = Marco('N', (b, 0, 8.70))
        w, h, d = b - a, .43, .38
        S.add(M.poner(unir(caja(0, w, h - .025, h, -d, .02, b=.003, veta='x'), caja(0, .02, .04, h - .025, -d, .0, b=.002, veta='y', sin='+y'), caja(w - .02, w, .04, h - .025, -d, .0, b=.002, veta='y', sin='+y'), caja(0, w, .03, .05, -d, 0, b=.002, veta='x'),
                           caja(.02, w - .02, .225, .24, -d, -.004, b=.001, veta='x', sin='-x +x'), caja(.02, w - .02, .05, h - .025, -d, -d + .008, b=0, veta='x', sin='-x +x'), caja(.03, w - .03, 0, .03, -d + .02, -.03, b=0, sin='-y +y'))), 'wengue', item=it, dens=.75, **k)
        cajon(S, M, f'noche_{n + 1}', 'Cajón de la mesa de noche', .02, w - .02, .242, h - .027, .34, it, 'habitacion', 'hab', estilo='lisa', mat='wengue', veta='x', mat_c='wengue', pom=(w / 2, .322), pom_malla=tirador(.12, False, .004, .02), pom_mat='acero', w0=-.004,
              dentro=[n_gafas, n_libreta][n])
        S.add(M.poner(unir(caja(.08, .26, .05, .075, -.26, -.07, b=.001).color(['#355f6b', '#a4452e'][n]), caja(.09, .25, .075, .095, -.25, -.08, b=.001).color(['#e2c27a', '#e9e2d4'][n]))), 'mate', hab='hab', item=it, dens=.4)
        il = S.item(f'lampara_{n + 1}', 'Lámpara de globo', 'Globo de luz cálida sobre base pequeña. En la imagen está encendida. Se prende y apaga con un clic.', 'habitacion')
        z = 8.885
        S.add(torno([(0, 0), (.048, 0), (.048, .007), (.036, .012), (0, .012)], 24, quiebre=50).color('#c9b48c').mover(xl, h, z), 'loza', item=il, dens=.6, hab='hab')
        S.add(unir(esfera((xl, h + .052, z), .043, 18, 11), esfera((xl, h + .186, z), .105, 26, 16)), 'led_mesas', hab='hab', proxy='nulo', item=il, ocluye=False)
        S.luz('mesas', 'esfera', (xl, h + .186, z), r=.105, lm=400)
        S.luz('mesas', 'esfera', (xl, h + .052, z), r=.043, lm=60)
    it = S.item('cuadro_hab', 'Cuadro horizontal', '1,45 × 0,92 m sobre la cama, paisaje abstracto en tonos tierra.', 'habitacion')
    cuadro(S, Marco('N', (.35, 1.09, 9.098)), 1.45, .92, 'arte3', it, 'hab', an=.02)
    it = S.item('tapete_hab', 'Tapete de estampado animal', 'Pequeño, junto al clóset.', 'habitacion')
    p = suave(np.array([(1.45, 0, 8.13), (1.62, 0, 8.17), (1.77, 0, 8.27), (1.745, 0, 8.45), (1.735, 0, 8.68), (1.765, 0, 8.93), (1.66, 0, 8.95), (1.50, 0, 8.84), (1.30, 0, 8.77), (1.29, 0, 8.67), (1.40, 0, 8.57), (1.415, 0, 8.36)]), 60, cerrado=True)[:-1]
    S.add(losa(Polygon(p[:, [0, 2]]).buffer(0), 0.0, .009, .003, 'al'), 'felino', hab='hab', item=it, dens=1.0, uvo=(0, 0))


def n_gafas(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    ms = [caja(u0 + .05, u0 + .19, v0, v0 + .02, w0 + .04, w0 + .24, b=.001).color('#7d3b2f'), caja(u0 + .22, u0 + .36 if u1 - u0 > .37 else u1 - .02, v0, v0 + .03, w0 + .06, w0 + .12, b=.012).color('#2b3036')]
    S.add(M.poner(unir(ms)), 'mate', nodo=nd, hab='hab', cfg=cfg, dens=.35)


def n_libreta(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    ms = [caja(u0 + .05, u0 + .20, v0, v0 + .015, w0 + .04, w0 + .25, b=.001).color('#2f4858'), cil([u0 + .24, v0 + .006, w0 + .05], [u0 + .26, v0 + .006, w0 + .19], .005, 8).color('#c9a13a'), caja(u0 + .29, u0 + .36, v0, v0 + .008, w0 + .08, w0 + .22, b=.003).color('#1f2022')]
    S.add(M.poner(unir(ms)), 'mate', nodo=nd, hab='hab', cfg=cfg, dens=.35)


def edredon():
    d = np.load(os.path.join(AQUI, 'tela_tendido.npz'))
    P = d['tendido_v'].reshape(87, 81, 3)
    # local de la cama -> mundo: x, y=arriba, z = cabecera - y
    Q = np.stack([-.39 + P[..., 0], P[..., 2], 9.02 - P[..., 1]], -1)
    # suavizar un poco la caída simulada
    for _ in range(3):
        R = Q.copy()
        R[1:-1, 1:-1] = (Q[1:-1, 1:-1] * 2 + Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 6
        Q = R
    m = rejilla(Q)
    n = m.n.reshape(Q.shape)
    if n[40, 40, 1] < 0:
        n = -n
    u = np.linspace(-1, 1, 87)[:, None]
    v = np.linspace(-1, 1, 81)[None]
    borde = np.clip((1 - np.abs(u)) / .10, 0, 1) * np.clip((1 - np.abs(v)) / .11, 0, 1)
    borde = np.sin(np.clip(borde, 0, 1) * np.pi / 2)
    X, Y = u * .99, v * .93
    alto = .012 + .050 * borde
    # ondulación amplia
    alto = alto + borde * (.010 * np.sin(3.1 * X + 1.2 * Y + .6) * np.cos(2.3 * Y - .8) + .007 * np.sin(5.3 * X - 4.1 * Y))
    rs = np.random.RandomState(21)
    F = np.zeros_like(alto)
    for i in range(30):
        cx, cy = rs.uniform(-.85, .85), rs.uniform(-.8, .85)
        a = np.radians(rs.normal(-32, 17))
        L, w = rs.uniform(.22, .62), rs.uniform(.022, .045)
        amp = rs.uniform(.006, .017) * rs.choice([1, 1, -.7])
        cu = rs.uniform(-.7, .7)
        dx, dy = X - cx, Y - cy
        s = dx * np.cos(a) + dy * np.sin(a)
        t = -dx * np.sin(a) + dy * np.cos(a) - cu * s * s
        F += amp * np.exp(-(t / w) ** 2) * np.exp(-(s / L) ** 4)
    # pliegues que irradian hacia el borde de los pies y los lados
    for i in range(16):
        y0 = rs.uniform(-.9, .9)
        lado = rs.choice([-1, 1])
        t = Y - y0 - .10 * np.sin(3 * X + i)
        F += rs.uniform(.005, .011) * np.exp(-(t / .03) ** 2) * np.clip((lado * X - .35) / .5, 0, 1) ** 1.2
    alto = alto + F * (0.25 + .75 * borde)
    alto = np.maximum(alto, .006)
    P2 = Q + n * alto[..., None]
    lu = np.stack(np.broadcast_arrays(X, Y), -1)
    m = rejilla(P2, uv=lu)
    if (m.n.reshape(Q.shape)[40, 40, 1]) < 0:
        m.n = -m.n
        m.f = m.f[:, ::-1]
    # borde inferior (dobladillo) para que no se vea hueco
    bajo = rejilla(Q + n * .001, uv=lu)
    if (bajo.n.reshape(Q.shape)[40, 40, 1]) > 0:
        bajo.n = -bajo.n
        bajo.f = bajo.f[:, ::-1]
    i = np.arange(87 * 81).reshape(87, 81)
    per = np.concatenate([i[:-1, 0], i[-1, :-1], i[:0:-1, -1], i[0, :0:-1]])
    tiras = []
    A, B = P2.reshape(-1, 3)[per], (Q + n * .001).reshape(-1, 3)[per]
    k = len(per)
    G = np.stack([np.vstack([A, A[:1]]), (np.vstack([A, A[:1]]) + np.vstack([B, B[:1]])) / 2, np.vstack([B, B[:1]])], 0)
    t = rejilla(G)
    c = np.array([-.39, .3, 8.0])
    if ((t.v - c) * t.n).sum(1).mean() < 0:
        t.n = -t.n
        t.f = t.f[:, ::-1]
    # solo la franja cercana al borde de la cara inferior
    kf = np.zeros((87, 81), bool)
    kf[:9], kf[-9:], kf[:, :9], kf[:, -9:] = True, True, True, True
    kk = kf.ravel()
    bajo = filtrar(bajo, kk[bajo.f].all(1))
    return unir(m, t, bajo).color('#f8f7f4')


def closet(S):
    it = S.item('closet', 'Clóset de la habitación', '2,5 m de largo con tres puertas corredizas; interior de madera oscura con maletero, barras y cajones.', 'habitacion')
    k = dict(hab='closet', item=it, cfg=1)
    x0, x1, z0, z1 = 1.965, 2.498, 6.572, 9.098
    S.add(unir(plano([x1, 0, z0], [0, 0, z1 - z0], [0, 2.02, 0], n=[-1, 0, 0]), plano([x0, 0, z0], [x1 - x0, 0, 0], [0, 2.02, 0], n=[0, 0, 1]), plano([x0, 0, z1], [x1 - x0, 0, 0], [0, 2.02, 0], n=[0, 0, -1])), 'wengue', dens=.6, **k)
    S.add(caja(x1 - .385, x1, 1.98, 2.005, z0, z1, b=.002, veta='z', sin='+x -z +z'), 'wengue', dens=.8, **k)
    d1, d2 = 7.42, 8.26
    S.add(unir([caja(x0, x1, 0, 1.98, z - .009, z + .009, b=.0015, veta='y', sin='-y +y +x') for z in (d1, d2)]), 'wengue', dens=.6, **k)
    # puertas corredizas
    for i, (a, b, x, mv) in enumerate(((6.575, 7.43, 1.862, .835), (7.415, 8.275, 1.908, -.835), (8.24, 9.095, 1.862, -.835))):
        nd = S.desliza(f'closet_{i + 1}', 'Puerta corrediza del clóset', (0, 0, mv), 'habitacion', cfg=1, quitar=True)
        M = Marco('O', (x, .012, a))
        w, h = b - a, 2.226
        fr, re = frente_marco(w, h, .028, [(.06, .06, w - .06, h - .06)], .006)
        S.add(M.poner(fr.mover(0, 0, -.014)), 'laca', nodo=nd, hab='hab', item=it, dens=.9)
        S.add(M.poner(re.mover(0, 0, -.014)), 'laca', nodo=nd, hab='hab', item=it, cfg=1, dens=.4)
        u = w - .03 if i != 2 else .03
        S.add(M.poner(caja(u - .012, u + .012, .85, 1.25, .013, .0175, b=.002, sin='-z')), 'acero_osc', nodo=nd, hab='hab', item=it, proxy='nulo')
    S.add(unir(caja(1.84, 1.95, 0, .008, z0, z1, b=.002, sin='-y'), caja(1.842, 1.948, 2.24, 2.25, z0, z1, b=0, sin='+y')), 'acero_mate', hab='hab', item=it, dens=.4)
    # barras y ropa
    for a, b, y in ((z0, d1 - .009, 1.88), (d2 + .009, z1, 1.88)):
        S.add(cil([2.235, y, a], [2.235, y, b], .0125, 12, tapas=False), 'acero', proxy='nulo', hab='closet', item=it)
    ir = S.item('ropa', 'Ropa colgada', 'Dentro del clóset; en la imagen se alcanzan a ver los colores.', 'habitacion')
    paleta = ['#7d2f2a', '#2f3a45', '#c9bfae', '#40543d', '#26272b', '#b98b5e', '#8b97a3', '#5a2430', '#e6e1d6', '#3b5563', '#a4452e']
    rs = np.random.RandomState(5)
    for q, (a, b, lo, hi) in enumerate(((z0 + .07, d1 - .07, .95, 1.25), (d2 + .08, z1 - .07, .68, .82))):
        n = 10
        for i in range(n):
            z = a + (b - a) * (i + .5) / n + rs.randn() * .006
            m = prenda(rs.uniform(lo, hi), .42, .052, 40 + q * 20 + i).girar('y', 90 + rs.randn() * 5)
            S.add(m.color(paleta[(i * 3 + q * 4) % len(paleta)]).mover(2.235, 1.82, z), 'mate', hab='closet', item=ir, cfg=1, dens=.45)
            S.add(gancho().girar('y', 90).mover(2.235, 1.835, z), 'acero', proxy='nulo', hab='closet', item=ir)
    # cajonera central
    M = Marco('O', (2.0, .06, d1 + .009))
    w = d2 - d1 - .018
    S.add(unir(caja(1.985, 2.498, .86, .88, d1, d2, b=.002, veta='z', sin='+x -z +z'), caja(1.985, 2.498, 1.22, 1.24, d1, d2, b=.002, veta='z', sin='+x -z +z'), caja(1.985, 2.498, 1.59, 1.61, d1, d2, b=.002, veta='z', sin='+x -z +z'),
               caja(2.02, 2.04, 0, .06, d1, d2, b=0, sin='-y +y -z +z +x')), 'wengue', dens=.6, **k)
    for i in range(4):
        cajon(S, M, f'closet_caj_{i + 1}', 'Cajón del clóset', 0, w, .2 * i, .2 * (i + 1), .46, it, 'habitacion', 'closet', cfg=4 - i, estilo='lisa', mat='wengue', veta='x', mat_c='melamina', pom=(w / 2, .2 * i + .11), pom_malla=tirador(.22, False, .005, .022), pom_mat='acero',
              dentro=lambda S, M, nd, r, cfg, i=i: S.add(M.poner(unir([toalla(.21, .30, 3, .035, [('#e6e1d6', '#8b97a3', '#2f3a45'), ('#b98b5e', '#e6e1d6', '#7d2f2a'), ('#26272b', '#5f6b52', '#c9bfae'), ('#3b5563', '#a7b4bd', '#efece4')][(i + j) % 4]).mover(r[0] + .13 + .25 * j, r[2], (r[4] + r[5]) / 2) for j in range(3)])), 'mate', nodo=nd, hab='closet', cfg=cfg, dens=.3))
    ms = []
    for y, cs in ((.88, (('#e6e1d6', '#c9bfae', '#8b97a3', '#e6e1d6'), ('#2f3a45', '#5a6b7a', '#2f3a45'), ('#7d2f2a', '#b98b5e', '#e6e1d6'))), (1.24, (('#40543d', '#a9b396', '#e6e1d6'), ('#f3f1ec', '#f3f1ec', '#dfe6ea', '#f3f1ec'))), (1.61, (('#b7a88f', '#d9cfbd', '#b7a88f'),))):
        for j, c in enumerate(cs):
            ms.append(toalla(.32, .22, len(c), .042, c).girar('y', 90).mover(2.23, y, d1 + .15 + .26 * j))
    S.add(unir(ms), 'mate', dens=.35, **k)
    # zapatos (el maletero queda libre, como en la imagen)
    S.add(caja(x0 + .03, x1, .20, .22, d2 + .009, z1, b=.002, veta='z', sin='+x -z +z'), 'wengue', dens=.6, **k)
    zs = [par_zapatos(col=c, suela=s).girar('y', -90).mover(2.22, y, z) for c, s, y, z in (('#e9e7e2', '#ffffff', 0, 8.44), ('#6b4a30', '#d9c9a8', 0, 8.68), ('#23252a', '#23252a', 0, 8.92), ('#8f2f2a', '#f0ece2', .22, 8.44), ('#3f566b', '#ffffff', .22, 8.68), ('#c9b79a', '#8a6a48', .22, 8.92), ('#2d2a28', '#2d2a28', 0, 6.80), ('#b0a48f', '#efe9dc', 0, 7.08))]
    S.add(unir(zs), 'mate', dens=.35, **k)
    S.add(unir(caja(1.975, 1.985, 1.970, 1.980, z0 + .05, z1 - .05, b=0)), 'led_servicio', hab='closet', proxy='nulo', ocluye=False, item=it)
    S.luz('servicio', 'linea', (1.985, 1.965, z0 + .1), fin=(1.985, 1.965, z1 - .1), lm=260)


def balcon(S):
    k = dict(hab='balcon')
    it = S.item('mesa_balcon', 'Mesa redonda de vidrio', '98 cm de diámetro, patas metálicas en cruz.', 'balcon')
    c = np.array([-1.475, 0, 1.40])
    S.add(torno([(0, .722), (.484, .722), (.490, .726), (.490, .730), (.484, .734), (0, .734)], 48, quiebre=30).mover(*c), 'vidrio_mesa', proxy='nulo', item=it, ocluye=False, **k)
    ms = []
    for i in range(4):
        a = np.radians(38 + 90 * i)
        q = np.array([np.cos(a), 0, np.sin(a)])
        ms.append(tubo(suave([c + q * .40 + [0, .008, 0], c + q * .20 + [0, .22, 0], c + q * .055 + [0, .44, 0], c + q * .18 + [0, .64, 0], c + q * .36 + [0, .716, 0]], 16), .011, 9))
    ms.append(tubo(c + np.array([0, .44, 0]) + arco([0, 0, 0], .058, 0, 360, 20, 'xz'), .006, 7, cerrado=True))
    S.add(unir(ms), 'acero_osc', item=it, dens=.4, proxy='nulo', **k)
    for n, (x, z, a) in enumerate(((-1.46, .70, 2), (-.80, 1.50, -118))):
        it = S.item(f'silla_balcon_{n + 1}', f'Silla de balcón {n + 1}', 'Café oscuro, con apoyabrazos.', 'balcon')
        S.add(silla_balcon().girar('y', a).mover(x, 0, z), 'ratan', item=it, dens=.6, **k)
        S.add(silla_balcon(patas=True).girar('y', a).mover(x, 0, z), 'negro', item=it, dens=.4, **k)
    it = S.item('libro_balcon', 'Libro abierto', 'Sobre la mesa de vidrio.', 'balcon')
    b = []
    for s in (-1, 1):
        t = np.linspace(0, 1, 7)
        P = np.zeros((7, 2, 3))
        P[:, :, 0] = (s * .135 * t)[:, None]
        P[:, :, 1] = (.006 + .014 * np.sin(np.pi * np.clip(t, 0, 1)) ** .7 * (1 - .4 * t))[:, None]
        P[:, 0, 2], P[:, 1, 2] = -.10, .10
        m = rejilla(P)
        if m.n[:, 1].mean() < 0:
            m.n = -m.n
            m.f = m.f[:, ::-1]
        b.append(m)
    S.add(unir(*b, caja(-.138, .138, 0, .005, -.103, .103, b=.001)).color('#fbfaf6').girar('y', -20).mover(-1.44, .735, 1.10), 'mate', item=it, dens=.6, **k)
    it = S.item('velas', 'Tres velitas', 'En vasos de vidrio, sobre la mesa.', 'balcon')
    for x, z in ((-1.60, 1.30), (-1.47, 1.31), (-1.40, 1.52)):
        S.add(vaso(.028, .05, .002).mover(x, .735, z), 'vidrio_obj', proxy='nulo', item=it, ocluye=False, **k)
        S.add(unir(cil([x, .738, z], [x, .768, z], .023, 14).color('#f3d98a'), cil([x, .768, z], [x, .778, z], .001, 4).color('#333333')), 'mate', proxy='nulo_ext', item=it, **k)
    S.proxy('nulo_ext', (-1.475, .80, 1.35), .06)
    # --- matera alta
    it = S.item('planta_balcon', 'Planta frondosa en matera alta', 'Matera blanca cuadrada de 65 cm, junto a la baranda.', 'balcon')
    x, z = -2.24, 2.86
    S.add(unir(caja(x - .15, x + .15, 0, .65, z - .15, z + .15, b=.006, sin='+y -y'), *[caja(a, b, .60, .65, c_, d_, b=.003, sin='-y') for a, b, c_, d_ in ((x - .15, x - .13, z - .15, z + .15), (x + .13, x + .15, z - .15, z + .15), (x - .13, x + .13, z - .15, z - .13), (x - .13, x + .13, z + .13, z + .15))]).color('#f1f0ec'), 'laca', item=it, dens=.8, **k)
    S.add(plano([x - .13, .61, z - .13], [.26, 0, 0], [0, 0, .26], n=[0, 1, 0]).color('#3b2b1f'), 'mate', item=it, dens=.5, **k)
    S.proxy('p_arb', (x, 1.02, z), .30, tam=.8)
    S.add(unir(arbusto(.37, 620, 5, .17, .015).mover(x, 1.02, z), *[tubo(suave([[x + .03 * i, .6, z], [x + .05 * i, .8, z + .03 * i], [x + .10 * i, .98, z + .05 * i]], 6), .008, 6).color('#6b5a3c') for i in (-1, 0, 1)]), 'hoja', item=it, proxy='p_arb', **k)
    # --- reposera
    it = S.item('reposera', 'Silla reposera', 'Tela blanca y marco metálico delgado, orientada hacia la vista.', 'balcon')
    tela, marco = reposera()
    a = 211
    S.add(tela.girar('y', a).mover(-1.82, 0, 4.72), 'lona', item=it, dens=.8, **k)
    S.add(marco.girar('y', a).mover(-1.82, 0, 4.72), 'acero_osc', item=it, proxy='nulo', **k)
    # --- aplique de pared
    it = S.item('luz_balcon', 'Aplique de pared', 'Luz exterior pequeña (agregada para la noche).', 'balcon')
    y, z = 2.02, 2.85
    S.add(unir(caja(-.225, -.2, y - .05, y + .05, z - .03, z + .03, b=.003, sin='+x'), torno([(.034, -.09), (.04, -.09), (.04, .09), (.034, .09)], 20, quiebre=30).mover(-.262, y, z)), 'negro', item=it, dens=.5, **k)
    for s in (-1, 1):
        d = torno([(.034, 0), (0, 0)], 18).mover(-.262, y + s * .07, z)
        d.n[:] = [0, s, 0]
        q = normal_caras(d)[:, 1] * s < 0
        d.f[q] = d.f[q][:, ::-1]
        S.add(d, 'led_balcon', item=it, proxy='nulo', ocluye=False, **k)
    S.luz('balcon', 'disco', (-.262, y - .085, z), r=.034, lm=380, haz=1.6)
    S.luz('balcon', 'disco', (-.262, y + .085, z), r=.034, lm=260, haz=1.6, arriba=True)


def silla_balcon(patas=False):
    """Mira hacia +z."""
    if patas:
        ms = []
        for s in (-1, 1):
            ms.append(tubo(suave([[s * .235, 0, .22], [s * .245, .36, .23], [s * .245, .62, .20], [s * .245, .645, .10], [s * .245, .65, -.12], [s * .235, .655, -.21]], 16), .011, 8))
            ms.append(tubo(suave([[s * .225, 0, -.25], [s * .225, .40, -.215], [s * .215, .66, -.255], [s * .20, .86, -.30]], 14), .011, 8))
        ms.append(cil([-.24, .38, .20], [.24, .38, .20], .009, 8, tapas=False))
        ms.append(cil([-.225, .38, -.215], [.225, .38, -.215], .009, 8, tapas=False))
        return unir(ms)
    a = cojin(.45, .045, .45, .02, 3, .006).mover(0, .405, 0)
    P = np.zeros((11, 9, 3))
    for i, u in enumerate(np.linspace(-1, 1, 11)):
        for j, v in enumerate(np.linspace(0, 1, 9)):
            P[i, j] = [u * (.215 - .015 * v), .46 + .41 * v, -.222 - .085 * v - .035 * (1 - u * u) - .008 * np.sin(np.pi * v)]
    e = cascaron(P, .02)
    br = [cojin(.05, .022, .34, .010, 2).mover(s * .245, .662, .0) for s in (-1, 1)]
    return unir(a, e, *br)


def reposera():
    """Tumbona de lona, mira hacia +z (pies en +z)."""
    sp = suave(np.array([[0, .98, -.60], [0, .80, -.50], [0, .50, -.32], [0, .33, -.14], [0, .30, .06], [0, .36, .26], [0, .385, .36], [0, .30, .54], [0, .22, .66]]), 34)
    P = np.zeros((9, 34, 3))
    for i, u in enumerate(np.linspace(-1, 1, 9)):
        P[i] = sp + np.array([u * .245, 0, 0])
        P[i, :, 1] -= .022 * (1 - u * u)
    t = cascaron(P, .006)
    al = cojin(.40, .10, .20, .045, 3, .01).girar('x', -58).mover(0, .905, -.505)
    t = unir(t, al).color('#f7f5ef')
    ms = []
    for s in (-1, 1):
        q = sp + np.array([s * .26, 0, 0])
        ms.append(tubo(q, .0115, 8))
        ms.append(tubo(suave([[s * .27, 0, -.58], [s * .27, .30, -.20], [s * .27, .56, .12], [s * .27, .60, .24]], 10), .010, 8))
        ms.append(tubo(suave([[s * .275, 0, .46], [s * .275, .30, .16], [s * .275, .56, -.22], [s * .275, .62, -.36]], 10), .010, 8))
        ms.append(cojin(.045, .02, .46, .009, 2).mover(s * .285, .612, -.05))
    for p in (sp[0], sp[-1], [0, .02, -.565], [0, .02, .44]):
        ms.append(cil([-.27, p[1], p[2]], [.27, p[1], p[2]], .0105, 8))
    return t, unir(ms)

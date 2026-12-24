"""Cocina en L, barra y butacos."""
from muebles_base import *

Y0, YB, YM = 0.10, 0.86, 0.90        # zócalo, bajo mesón, mesón
UI, UM, UT = 1.34, 1.69, 2.34        # aéreos: base, división, tope


def dibujar(S):
    meson(S)
    bajos_norte(S)
    bajos_este(S)
    aereos(S)
    estufa(S)
    nevera(S)
    sobre_meson(S)
    barra(S)


def meson(S):
    it = S.item('meson', 'Mesón y salpicadero de granito', 'Granito oscuro de 4 cm a 90 cm de alto, en L, con lavaplatos y estufa integrados.', 'cocina')
    L1 = Polygon([(3.72, 0.0), (6.22, 0.0), (6.22, 1.058), (5.605, 1.058), (5.605, 0.625), (3.72, 0.625)],
                 [[(4.43, 0.13), (4.96, 0.13), (4.96, 0.555), (4.43, 0.555)]])
    S.add(losa(L1, YB, YM, 0.004), 'granito', hab='cocina', item=it, dens=1.1)
    S.add(losa(shbox(5.605, 1.662, 6.22, 2.165), YB, YM, 0.004), 'granito', hab='cocina', item=it, dens=1.1)
    S.add(unir(caja(3.74, 6.20, YM, UI, 0.0, 0.02, b=0, sin='-z -y +y'), caja(6.20, 6.22, YM, UI, 0.02, 1.06, b=0, sin='+x -y +y'),
               caja(6.20, 6.22, YM, 1.52, 1.06, 1.66, b=0, sin='+x -y'), caja(6.20, 6.22, YM, UI, 1.66, 2.165, b=0, sin='+x -y +y')),
          'granito', hab='cocina', item=it, dens=0.9)
    # lavaplatos
    it = S.item('lavaplatos', 'Lavaplatos de acero', 'Una poceta de 53 × 43 cm con grifería alta. El sifón se ve al abrir las puertas de abajo.', 'cocina')
    x0, x1, z0, z1, b = 4.43, 4.96, 0.13, 0.555, 0.70
    r = Polygon([(x0 - .018, z0 - .018), (x1 + .018, z0 - .018), (x1 + .018, z1 + .018), (x0 - .018, z1 + .018)],
                [[(x0 + .012, z0 + .012), (x1 - .012, z0 + .012), (x1 - .012, z1 - .012), (x0 + .012, z1 - .012)]])
    S.add(losa(r, YM, YM + .004, .002, 'al'), 'acero_mate', hab='cocina', item=it, dens=0.7)
    q = .012
    pz = [plano([x0 + q, b, z0 + q], [0, 0, z1 - z0 - 2 * q], [0, YM + .003 - b, 0], n=[1, 0, 0]), plano([x1 - q, b, z0 + q], [0, 0, z1 - z0 - 2 * q], [0, YM + .003 - b, 0], n=[-1, 0, 0]),
          plano([x0 + q, b, z0 + q], [x1 - x0 - 2 * q, 0, 0], [0, YM + .003 - b, 0], n=[0, 0, 1]), plano([x0 + q, b, z1 - q], [x1 - x0 - 2 * q, 0, 0], [0, YM + .003 - b, 0], n=[0, 0, -1]),
          plano([x0 + q, b, z0 + q], [x1 - x0 - 2 * q, 0, 0], [0, 0, z1 - z0 - 2 * q], n=[0, 1, 0])]
    S.add(unir(pz), 'acero_mate', hab='cocina', item=it, dens=0.7)
    S.add(torno([(0, .004), (.03, .003), (.042, .005), (.044, .001)][::-1], 20).mover(4.695, b, .34), 'acero', hab='cocina', item=it, proxy='nulo')
    g = [torno([(0, 0), (.026, 0), (.026, .01), (.014, .02), (.013, .06)], 16, quiebre=40).mover(4.695, YM, .072),
         tubo(np.vstack([[[4.695, YM + .05, .072], [4.695, YM + .18, .072]], arco([4.695, YM + .27, .072 + .085], .085, 180, 5, 12, 'zy'), [[4.695, YM + .235, .242]]]), .0105, 12),
         tubo(suave([[4.695, YM + .075, .072], [4.735, YM + .082, .072], [4.785, YM + .10, .072]], 6), .0062, 8)]
    S.add(unir(g), 'acero', hab='cocina', item=it, proxy='nulo')


def zocalo(S, a, hab='cocina', item=None):
    S.add(a, 'laca', hab=hab, dens=0.5, item=item)


def bajos_norte(S):
    M = lambda x: Marco('S', (x, Y0, 0.59))
    h = YB - Y0 - 0.004
    it = S.item('muebles_bajos', 'Muebles bajos', 'Blancos con marco y perillas pequeñas. Cajonera, gabinete del lavaplatos y esquinero.', 'cocina')
    S.add(caja(3.72, 3.74, 0.0, YB, 0.0, 0.612, b=.002, sin='-y'), 'laca', hab='cocina', item=it)
    zocalo(S, caja(4.34, 5.70, 0, Y0, 0.50, 0.54, b=0, sin='-y -z -x'), item=it)
    # --- lavavajillas
    il = S.item('lavavajillas', 'Lavavajillas', 'Blanco de 60 cm, con panel negro. Se abre hacia abajo.', 'cocina')
    m = M(3.74)
    w = .60
    S.add(m.poner(caja(0.004, w - .004, -Y0 + .02, 0.0, -.55, -.03, b=0, sin='-y -z')), 'plastico', hab='cocina', item=il, dens=.4)
    nd = S.giro('lavavajillas', 'Lavavajillas', m.p(0, .012, .03), m.d(1, 0, 0), 84, 'cocina', cfg=1)
    fr, re = frente_marco(w - .008, h - .012, .034, [], b=.006)
    S.add(m.poner(fr.mover(.004, .012, 0)), 'laca', nodo=nd, hab='cocina', item=il)
    S.add(m.poner(re.mover(.004, .012, 0).color('#c9cac9')), 'acero_mate', nodo=nd, hab='cocina', item=il, cfg=1, dens=.5)
    S.add(m.poner(caja(.05, w - .05, h - .115, h - .045, .0335, .0375, b=.0015, sin='-z')), 'negro', nodo=nd, hab='cocina', item=il)
    S.add(m.poner(unir([caja(.33 + i * .035, .345 + i * .035, h - .084, h - .076, .037, .0395, b=.0005, sin='-z', color='#d8dad8') for i in range(5)])), 'plastico', nodo=nd, hab='cocina', item=il, proxy='nulo')
    cuerpo(S, m, w, h, .56, il, 'cocina', mat='acero_int', t=.012, dens=.45)
    # canastas con platos
    r = []
    for yv, prof in ((.17, .50), (.44, .50)):
        x0, x1, z0, z1 = .03, w - .03, -prof, -.03
        r += [tubo([[x0, yv, z0], [x1, yv, z0], [x1, yv, z1], [x0, yv, z1], [x0, yv, z0]], .0028, 5), tubo([[x0, yv + .09, z0], [x1, yv + .09, z0], [x1, yv + .09, z1], [x0, yv + .09, z1], [x0, yv + .09, z0]], .0028, 5)]
        r += [tubo([[x, yv + .09, z0], [x, yv, z0], [x, yv, z1], [x, yv + .09, z1]], .002, 4) for x in np.linspace(x0 + .06, x1 - .06, 7)]
    S.add(m.poner(unir(r)), 'acero', hab='cocina', item=il, proxy='nulo')
    S.proxy('pv', m.p(.3, .3, -.2), .12, cfg=1)
    pl = [plato(.115).girar('x', 80).mover(.12, .295, -.42 + i * .055) for i in range(6)] + [plato(.09).girar('x', 80).mover(.38, .27, -.42 + i * .055) for i in range(5)]
    S.add(m.poner(unir(pl).color('#f4f3ef')), 'loza', hab='cocina', item=il, proxy='pv')
    S.add(m.poner(unir([vaso(.033, .1).girar('x', 180).mover(.09 + .08 * i, .55, -.12 - .09 * j) for i in range(3) for j in range(3)])), 'vidrio_obj', hab='cocina', item=il, proxy='nulo', ocluye=False)
    # --- gabinete del lavaplatos
    m = M(4.34)
    cuerpo(S, m, .70, h, .57, it, 'cocina')
    hoja_mueble(S, m, 'coc_lp_1', 'Gabinete del lavaplatos', 0, .35, 0, h, 'izq', it, 'cocina', 'cocina', pom=(.35 - .03, h - .05))
    hoja_mueble(S, m, 'coc_lp_2', 'Gabinete del lavaplatos', .35, .70, 0, h, 'der', it, 'cocina', 'cocina', pom=(.35 + .03, h - .05))
    sif = [cil([.355, .60 - .02, -.25], [.355, .52, -.25], .02, 12), torno([(0, 0), (.036, 0), (.036, .07), (.02, .08)], 16, quiebre=35).mover(.355, .44, -.25),
           tubo(suave([[.355, .5, -.25], [.355, .5, -.33], [.355, .46, -.42], [.355, .46, -.56]], 10), .017, 10)]
    S.add(m.poner(unir(sif)), 'plastico', hab='cocina', cfg=1, item=it, dens=.5)
    S.proxy('p_lp', m.p(.35, .15, -.2), .14, cfg=1)
    ob = [botella(.24, .035, .012, '#2f7fb5', '#ffffff', '#d7ecf7').mover(.12, .02, -.2), botella(.22, .038, .012, '#e0a43a', '#c23b2a', '#fff3cf').mover(.21, .02, -.28),
          botella(.26, .03, .011, '#f0f0ee', '#3b8a5a', '#9fd0b2').mover(.14, .02, -.36), cojin(.11, .035, .07, .01, 2).color('#e8c94a').mover(.23, .04, -.12),
          caja(.44, .64, .02, .36, -.42, -.12, b=.012).color('#8d9094'), caja(.435, .645, .355, .375, -.425, -.115, b=.006).color('#5d6064')]
    S.add(m.poner(unir(ob)), 'mate', hab='cocina', cfg=1, item=it, proxy='p_lp')
    # --- cajonera
    m = M(5.04)
    cuerpo(S, m, .54, h, .56, it, 'cocina', entre=())
    v = [0, .235, .45, .62, h]
    noms = ['Cajón de ollas', 'Cajón de recipientes', 'Cajón de utensilios', 'Cajón de cubiertos']
    for i in range(4):
        cajon(S, m, f'coc_caj_{i + 1}', noms[i], 0, .54, v[i], v[i + 1], .52, it, 'cocina', 'cocina', cfg=4 - i, ext=.37, pom=(.27, (v[i] + v[i + 1]) / 2),
              dentro=[d_ollas, d_recipientes, d_utensilios, d_cubiertos][i])
    S.add(unir(caja(5.58, 5.64, Y0, YB - .004, .588, .612, b=.001, sin='-z'), caja(5.622, 5.645, Y0, YB - .004, .612, .6355, b=0, sin='-y -z +x')), 'laca', hab='cocina', item=it, dens=.6)


def d_cubiertos(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    n = 4
    aw = (u1 - u0) / n
    dv = [caja(u0 + aw * i - .003, u0 + aw * i + .003, v0, v0 + .045, w0 + .02, w1 - .02, b=.001) for i in range(1, n)]
    dv.append(caja(u0, u1, v0, v0 + .045, w1 - .16, w1 - .154, b=.001))
    S.add(M.poner(unir(dv)), 'melamina', nodo=nd, hab='cocina', cfg=cfg, dens=.4)
    rs = np.random.RandomState(2)
    ms = []
    for i, t in enumerate(('tenedor', 'cuchillo', 'cuchara', 'cuchara')):
        for k in range(6):
            L = .19 if i < 3 else .14
            ms.append(cubierto(t, L).girar('y', rs.randn() * 3).mover(u0 + aw * (i + .28 + .09 * k), v0 + .004 + .003 * (k % 3), w0 + .06 + rs.rand() * .02))
    S.add(M.poner(unir(ms)), 'acero', nodo=nd, hab='cocina', proxy='nulo')


def d_utensilios(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    ms, me = [], []
    for i, c in enumerate(('#8a5a34', '#a87445', '#6d4526')):
        ms.append(unir(cil([0, .008, 0], [0, .008, .25], .007, 8), esfera((0, .009, .29), .03, 12, 6, ry=.007)).color(c).mover(u0 + .06 + .06 * i, v0 + .004, w0 + .08))
    for i in range(2):
        me.append(unir(cil([0, .008, 0], [0, .008, .22], .006, 8), caja(-.035, .035, .006, .009, .22, .32, b=.001)).mover(u0 + .27 + .09 * i, v0 + .004, w0 + .06))
    ba = [tubo(suave([[.0, .01, .16], [.03 * np.cos(a), .01 + .03 * np.sin(a), .24], [0, .01, .32]], 8), .0014, 4) for a in np.linspace(0, np.pi, 6)]
    me.append(unir(cil([0, .01, 0], [0, .01, .16], .008, 8), *ba).mover(u1 - .06, v0 + .008, w0 + .06))
    S.proxy('p_ut' + nd, M.p((u0 + u1) / 2, v0 + .02, (w0 + w1) / 2), .06, cfg=cfg, nodo=nd)
    S.add(M.poner(unir(ms)), 'mate', nodo=nd, hab='cocina', cfg=cfg, proxy='p_ut' + nd)
    S.add(M.poner(unir(me)), 'acero', nodo=nd, hab='cocina', proxy='nulo')


def d_recipientes(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    ms = []
    for i, (x, z, w, d, h, c) in enumerate(((.10, .12, .15, .19, .07, '#dfe9ec'), (.28, .12, .15, .19, .09, '#e9efe9'), (.10, .34, .15, .17, .08, '#e6ecf2'), (.28, .33, .16, .15, .06, '#f0ebe0'))):
        ms += [caja(u0 + x - w / 2, u0 + x + w / 2, v0, v0 + h, w0 + z - d / 2, w0 + z + d / 2, b=.01).color(c),
               caja(u0 + x - w / 2 - .003, u0 + x + w / 2 + .003, v0 + h, v0 + h + .01, w0 + z - d / 2 - .003, w0 + z + d / 2 + .003, b=.003).color(['#2f8fa3', '#d9634a', '#2f8fa3', '#7ba05b'][i])]
    S.add(M.poner(unir(ms)), 'mate', nodo=nd, hab='cocina', cfg=cfg, dens=.35)


def d_ollas(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    S.add(M.poner(unir(olla(.105, .10).mover(u0 + .13, v0 + .002, w0 + .15), olla(.085, .085).girar('y', 40).mover(u0 + .345, v0 + .002, w0 + .36))), 'acero_mate', nodo=nd, hab='cocina', cfg=cfg, dens=.35)
    S.add(M.poner(sarten(.10).girar('y', 65).mover(u0 + .33, v0 + .002, w0 + .13)), 'negro', nodo=nd, hab='cocina', cfg=cfg, dens=.35)


def bajos_este(S):
    it = 'muebles_bajos'
    M = lambda z: Marco('O', (5.64, Y0, z))
    h = YB - Y0 - .004
    zocalo(S, caja(5.70, 5.74, 0, Y0, .54, 1.06, b=0, sin='-y +x -z'), item=it)
    zocalo(S, caja(5.70, 5.74, 0, Y0, 1.66, 2.165, b=0, sin='-y +x'), item=it)
    # esquinero
    m = M(.625)
    cuerpo(S, m, .435, h, .56, it, 'cocina', entre=(.36,))
    hoja_mueble(S, m, 'coc_esq', 'Mueble esquinero', .012, .433, 0, h, 'der', it, 'cocina', 'cocina', pom=(.045, h - .05))
    S.add(m.poner(unir(olla(.115, .13).mover(.2, .02, -.24))), 'acero_mate', hab='cocina', cfg=1, dens=.35, item=it)
    S.add(m.poner(unir(sarten(.13).girar('y', 80).mover(.2, .372, -.3), sarten(.11).girar('y', 80).mover(.2, .39, -.3))), 'negro', hab='cocina', cfg=1, dens=.35, item=it)
    # junto a la nevera: cajón + puerta con la llave de gas
    m = M(1.662)
    w = .50
    cuerpo(S, m, w, h, .56, it, 'cocina', entre=())
    cajon(S, m, 'coc_paños', 'Cajón de paños', 0, w, h - .17, h, .5, it, 'cocina', 'cocina', cfg=2, pom=(w / 2, h - .085), dentro=d_panos)
    hoja_mueble(S, m, 'coc_gas', 'Gabinete con la llave de gas', 0, w, 0, h - .17, 'der', it, 'cocina', 'cocina', pom=(.035, h - .22))
    S.proxy('p_gas', m.p(.25, .15, -.2), .14, cfg=1)
    S.add(m.poner(unir(caja(.06, .43, .02, .045, -.5, -.05, b=.004).color('#3c3d40'), caja(.07, .42, .05, .07, -.48, -.07, b=.004).color('#6a6c70'),
                       botella(.30, .037, .013, '#c9b23a', '#2f5a2a', '#f7f0c6').mover(.405, .072, -.40), botella(.27, .034, .012, '#3a2416', '#1d1d1d', '#e9dcc0').mover(.405, .072, -.29))),
          'mate', hab='cocina', cfg=1, item=it, proxy='p_gas')
    # llave de paso y manguera flexible hacia la estufa (mismo recorrido que en la vista de instalaciones)
    ig = S.item('llave_gas', 'Llave de paso del gas', 'Palanca roja dentro del gabinete junto a la nevera; de ahí sale la manguera a la estufa.', 'cocina')
    S.proxy('p_llave', (5.90, .42, 1.90), .07, cfg=1)
    S.add(unir(tubo([[6.17, .34, 2.143], [6.17, .34, 1.952], [6.17, .3465, 1.9365], [6.17, .362, 1.93], [6.17, .438, 1.93], [6.1635, .4535, 1.93], [6.148, .46, 1.93], [5.99, .46, 1.93]], .011, 10).color('#e2b93b'),
               caja(5.865, 5.985, .483, .490, 1.920, 1.940, b=.002).color('#c8322b')), 'mate', hab='cocina', cfg=1, item=ig, proxy='p_llave')
    S.add(unir(cil([5.995, .46, 1.93], [5.975, .46, 1.93], .018, 6), cil([5.975, .46, 1.93], [5.945, .46, 1.93], .015, 16), cil([5.945, .46, 1.93], [5.925, .46, 1.93], .018, 6), cil([5.96, .47, 1.93], [5.96, .489, 1.93], .006, 10)).color('#d8b25e'), 'acero_mate', hab='cocina', cfg=1, item=ig, proxy='p_llave')
    S.add(tubo(suave([[5.925, .46, 1.93], [5.875, .455, 1.905], [5.85, .40, 1.82], [5.90, .29, 1.735], [6.00, .24, 1.682]], 26), .0085, 10).color('#e8eaec'), 'acero_mate', hab='cocina', cfg=1, item=ig, proxy='p_llave')


def d_panos(S, M, nd, r, cfg):
    u0, u1, v0, v1, w0, w1 = r
    ms = [toalla(.17, .2, 3, .02, ('#e8e2d6', '#a9b7bd', '#d9c3a5')).mover(u0 + .11, v0, w0 + .14), toalla(.17, .2, 3, .02, ('#c96f4a', '#efe9dc', '#7d8d74')).mover(u0 + .32, v0, w0 + .14)]
    S.add(M.poner(unir(ms)), 'mate', nodo=nd, hab='cocina', cfg=cfg, dens=.35)


def aereos(S):
    it = S.item('muebles_aereos', 'Muebles aéreos', 'Dos niveles: puertas altas con entrepaño y, debajo, módulos bajitos que abren hacia arriba.', 'cocina')
    # cascos exteriores
    k = dict(hab='cocina', item=it, dens=.7)
    S.add(caja(3.74, 6.22, UI, UT, 0, .315, b=.002, sin='+z -z +x'), 'laca', **k)
    S.add(caja(5.905, 6.22, UI, UT, .315, 1.055, b=.002, sin='-x +x -z'), 'laca', **k)
    S.add(caja(5.905, 6.22, UI, UT, 1.665, 2.13, b=.002, sin='-x +x +z'), 'laca', **k)
    S.add(caja(5.905, 6.22, 1.75, UT, 2.13, 2.955, b=.002, sin='-x +x'), 'laca', **k)
    S.add(caja(5.8865, 5.91, UI + .002, UT - .002, .31, .3345, b=0, sin='-z +x'), 'laca', **k)   # poste de la esquina
    N = lambda x, y: Marco('S', (x, y, .315))
    E = lambda z, y: Marco('O', (5.905, y, z))
    ha, hb = UT - UM, UM - UI
    d = .30
    # norte alto
    mods = [(3.742, 4.32, 'vasos'), (4.32, 5.13, 'platos'), (5.13, 5.885, 'despensa')]
    for i, (a, b, que) in enumerate(mods):
        m = N(a, UM)
        w = b - a
        cuerpo(S, m, w, ha, d, it, 'cocina', entre=(.32,))
        nom = {'vasos': 'Aéreo de vasos y copas', 'platos': 'Aéreo de platos', 'despensa': 'Despensa'}[que]
        hoja_mueble(S, m, f'aer_n{i + 1}a', nom, 0, w / 2, 0, ha, 'izq', it, 'cocina', 'cocina', ang=84, pom=(w / 2 - .028, .04))
        hoja_mueble(S, m, f'aer_n{i + 1}b', nom, w / 2, w, 0, ha, 'der', it, 'cocina', 'cocina', ang=84, pom=(w / 2 + .028, .04))
        contenido(S, m, w, ha, d, que, it)
    # norte bajo: microondas + dos módulos abatibles
    microondas(S, N(3.742, UI), .578, hb)
    for i, (a, b, que) in enumerate(((4.32, 5.13, 'especias'), (5.13, 5.885, 'tazas'))):
        m = N(a, UI)
        w = b - a
        cuerpo(S, m, w, hb, d, it, 'cocina', cfg=2)
        hoja_mueble(S, m, f'aer_nb{i + 1}', {'especias': 'Módulo de especias', 'tazas': 'Módulo de tazas'}[que], 0, w, 0, hb, 'arriba', it, 'cocina', 'cocina', cfg=2, ang=82, pom=(w / 2, .035))
        contenido(S, m, w, hb, d, que, it, cfg=2)
    # este
    m = E(.337, UM)
    w = 1.055 - .337
    cuerpo(S, m, w, ha, d, it, 'cocina', entre=(.32,))
    hoja_mueble(S, m, 'aer_e1a', 'Aéreo esquinero', 0, w / 2, 0, ha, 'izq', it, 'cocina', 'cocina', ang=84, pom=(w / 2 - .028, .04))
    hoja_mueble(S, m, 'aer_e1b', 'Aéreo esquinero', w / 2, w, 0, ha, 'der', it, 'cocina', 'cocina', ang=84, pom=(w / 2 + .028, .04))
    contenido(S, m, w, ha, d, 'ensaladeras', it)
    m = E(.337, UI)
    cuerpo(S, m, w, hb, d, it, 'cocina', cfg=2)
    hoja_mueble(S, m, 'aer_eb1', 'Módulo bajo', 0, w, 0, hb, 'arriba', it, 'cocina', 'cocina', cfg=2, ang=82, pom=(w / 2, .035))
    contenido(S, m, w, hb, d, 'latas', it, cfg=2)
    m = E(1.668, UM)
    w = 2.13 - 1.668
    cuerpo(S, m, w, ha, d, it, 'cocina', entre=(.32,))
    hoja_mueble(S, m, 'aer_e2', 'Aéreo del café', 0, w, 0, ha, 'der', it, 'cocina', 'cocina', ang=84, pom=(.032, .04))
    contenido(S, m, w, ha, d, 'cafe', it)
    m = E(1.668, UI)
    cuerpo(S, m, w, hb, d, it, 'cocina', cfg=2)
    hoja_mueble(S, m, 'aer_eb2', 'Módulo bajo', 0, w, 0, hb, 'arriba', it, 'cocina', 'cocina', cfg=2, ang=82, pom=(w / 2, .035))
    contenido(S, m, w, hb, d, 'cereal', it, cfg=2)
    m = E(2.13, 1.75)
    w = 2.955 - 2.13
    cuerpo(S, m, w, UT - 1.75, d, it, 'cocina')
    hoja_mueble(S, m, 'aer_nv1', 'Aéreo sobre la nevera', 0, w / 2, 0, UT - 1.75, 'izq', it, 'cocina', 'cocina', ang=84, pom=(w / 2 - .028, .04))
    hoja_mueble(S, m, 'aer_nv2', 'Aéreo sobre la nevera', w / 2, w, 0, UT - 1.75, 'der', it, 'cocina', 'cocina', ang=84, pom=(w / 2 + .028, .04))
    contenido(S, m, w, UT - 1.75, d, 'canastos', it)
    # luz bajo aéreos
    S.proxy('p_tira', (4.95, UI - .05, .20), .03, tam=.25)
    S.add(unir(caja(3.80, 5.86, UI - .0015, UI, .205, .225, b=0, sin='+y'), caja(5.995, 6.015, UI - .0015, UI, .36, 1.03, b=0, sin='+y'), caja(5.995, 6.015, UI - .0015, UI, 1.69, 2.10, b=0, sin='+y')),
          'led_cocina', hab='cocina', proxy='p_tira', ocluye=False)
    S.luz('cocina', 'linea', (3.85, UI - .012, .265), fin=(5.82, UI - .012, .265), lm=520)
    S.luz('cocina', 'linea', (5.955, UI - .012, .40), fin=(5.955, UI - .012, 1.0), lm=170)
    S.luz('cocina', 'linea', (5.955, UI - .012, 1.72), fin=(5.955, UI - .012, 2.08), lm=100)
    # campana
    ic = S.item('campana', 'Campana extractora', 'Inclinada, integrada entre los aéreos, sobre la estufa.', 'cocina')
    m = Marco('O', (6.22, 0, 1.064))
    pr = np.array([(0, 1.50), (.44, 1.50), (.46, 1.512), (.46, 1.55), (.338, 1.975), (0, 1.975)])
    w = .592
    ms = []
    for i in range(1, 5):
        a, b = pr[i], pr[(i + 1) % 6]
        n = np.array([0, -(b[0] - a[0]), (b[1] - a[1])])
        ms.append(plano([0, a[1], a[0]], [w, 0, 0], [0, b[1] - a[1], b[0] - a[0]], n=n))
    for u, s in ((0, -1), (w, 1)):
        ms.append(cara_poligono(Polygon([(y, x) for x, y in pr]), 0, u, s))
    S.add(m.poner(unir(ms)), 'acero_mate', hab='cocina', item=ic, dens=.8)
    S.add(m.poner(plano([0, 1.50, 0], [w, 0, 0], [0, 0, .45], n=[0, -1, 0])), 'acero_mate', hab='cocina', item=ic, dens=.6)
    S.add(m.poner(unir(plano([.06, 1.499, .06], [.225, 0, 0], [0, 0, .30], n=[0, -1, 0]), plano([.305, 1.499, .06], [.225, 0, 0], [0, 0, .30], n=[0, -1, 0]))), 'rejilla', hab='cocina', item=ic, dens=.5)
    S.add(m.poner(unir(plano([.10, 1.4985, .385], [.09, 0, 0], [0, 0, .035], n=[0, -1, 0]), plano([.40, 1.4985, .385], [.09, 0, 0], [0, 0, .035], n=[0, -1, 0]))), 'led_cocina', hab='cocina', item=ic, proxy='p_tira', ocluye=False)
    S.luz('cocina', 'disco', m.p(.145, 1.49, .40), r=.025, lm=110, haz=1.5)
    S.luz('cocina', 'disco', m.p(.445, 1.49, .40), r=.025, lm=110, haz=1.5)
    m = E(1.064, 1.98)
    cuerpo(S, m, .592, UT - 1.98, d, it, 'cocina')
    hoja_mueble(S, m, 'aer_campana', 'Módulo sobre la campana', 0, .592, 0, UT - 1.98, 'arriba', it, 'cocina', 'cocina', ang=80, pom=(.296, .035))
    S.add(caja(5.905, 6.22, 1.98, UT, 1.058, 1.662, b=.002, sin='-x +x -z +z -y'), 'laca', **k)


def contenido(S, M, w, h, d, que, it, cfg=1):
    rs = np.random.RandomState(sum(map(ord, que)))
    pid = 'p_' + que
    y0, y1 = .02, .33
    solid, loza, vid = [], [], []
    if que == 'vasos':
        vid += [vaso(.034, .115).mover(.07 + .085 * i, y0, -.08 - .085 * j) for i in range(6) for j in range(2)]
        vid += [copa().mover(.08 + .095 * i, y1, -.09 - .095 * j) for i in range(5) for j in range(2)]
    elif que == 'platos':
        loza += [pila_platos(7, .13).mover(.18, y0, -.15), pila_platos(6, .095).mover(.43, y0, -.15), *[cuenco(.075, .06).mover(.65, y0 + .022 * i, -.15) for i in range(4)]]
        loza += [cuenco(.09, .07).mover(.16, y1 + .02 * i, -.15) for i in range(3)] + [taza().girar('y', 30 * i).mover(.36 + .105 * i, y1, -.13) for i in range(4)]
    elif que == 'despensa':
        x = .07
        for c, hh, col, tp in (('p', .2, '#e9d9a8', '#c98d4e'), ('p', .16, '#5b3a22', '#c98d4e'), ('p', .18, '#f2ede0', '#c98d4e'), ('p', .14, '#b4652d', '#c98d4e')):
            v, s = frasco(.043, hh, .82, col, tp)
            vid.append(v.mover(x, y0, -.1))
            solid.append(s.mover(x, y0, -.1))
            x += .105
        solid += [paquete(.16, .25, .06, '#d9a441').girar('y', -4).mover(.56, y0, -.12), paquete(.12, .22, .06, '#b23b2e').mover(.67, y0, -.2),
                  paquete(.19, .28, .065, '#2f6f8f').mover(.13, y1, -.13), paquete(.17, .26, .06, '#e07b39').girar('y', 5).mover(.32, y1, -.12), paquete(.14, .2, .08, '#f1e8d4', '#8a5a34').mover(.49, y1, -.13), paquete(.14, .23, .06, '#4f7d4a').mover(.65, y1, -.12)]
    elif que == 'especias':
        for i in range(9):
            col = ['#b4452a', '#d9a23a', '#6d7a35', '#8a5a34', '#c9b98a', '#3f3a36', '#a3672f', '#d8cdb4', '#7d2e25'][i]
            v, s = frasco(.022, .085, .8, col, '#2c2c2c')
            vid.append(v.mover(.06 + .06 * i, y0, -.07))
            solid.append(s.mover(.06 + .06 * i, y0, -.07))
        solid += [paquete(.12, .15, .07, '#e7d7b2', '#a4552e').mover(.68, y0, -.12), paquete(.1, .12, .06, '#c7d3c0', '#5a7350').mover(.2, y0, -.2), paquete(.12, .13, .06, '#d8dfe4', '#46657a').mover(.36, y0, -.2)]
    elif que == 'tazas':
        loza += [taza(.041, .09).girar('y', 25 + 20 * i).mover(.09 + .115 * i, y0, -.1) for i in range(6)] + [taza(.041, .09).girar('y', 70 + 20 * i).mover(.14 + .115 * i, y0, -.21) for i in range(5)]
    elif que == 'ensaladeras':
        loza += [cuenco(.13, .09).mover(.18, y0, -.15), cuenco(.115, .08).mover(.18, y0 + .03, -.15), pila_platos(3, .14).mover(.5, y0, -.15)]
        solid += [cuenco(.12, .085).color('#9a6a3c').mover(.2, y1, -.15), cuenco(.09, .07).color('#7b4a2a').mover(.46, y1, -.15)]
    elif que == 'latas':
        cs = ['#b5402f', '#e0b23f', '#3e6f4f', '#b5402f', '#355f86', '#d98032', '#e0b23f']
        solid += [lata(.037, .105, cs[i]).mover(.07 + .085 * i, y0, -.08) for i in range(7)] + [lata(.037, .105, cs[-i - 1]).mover(.1 + .085 * i, y0, -.17) for i in range(6)]
    elif que == 'cafe':
        solid += [paquete(.1, .2, .065, '#3d251a', '#d9b98a').mover(.09, y0, -.12), paquete(.09, .17, .06, '#7b2d26', '#f0e2c6').mover(.21, y0, -.12), paquete(.15, .09, .08, '#4d7a57').mover(.35, y0, -.12), paquete(.14, .09, .08, '#c9903b').mover(.35, y0 + .092, -.12),
                  paquete(.12, .15, .09, '#efe7d6', '#355f86').mover(.12, y1, -.14)]
        loza += [cuenco(.06, .05).mover(.3, y1 + .015 * i, -.14) for i in range(3)]
    elif que == 'cereal':
        solid += [paquete(.18, .27, .06, '#e3b23c', '#c23b2a').mover(.12, y0, -.12), paquete(.18, .25, .06, '#3f7cac').girar('y', 4).mover(.32, y0, -.13)]
    elif que == 'canastos':
        for x in (.21, .61):
            solid += [caja(x - .17, x + .17, y0, y0 + .2, -.27, -.03, b=.012).color('#b08a5c'), caja(x - .175, x + .175, y0 + .2, y0 + .215, -.275, -.025, b=.005).color('#8f6b42'), caja(x - .04, x + .04, y0 + .12, y0 + .15, -.03, -.024, b=.002, sin='-z').color('#5c4227')]
    alt = [0] if h < .45 else [0, 1]
    for a in alt:
        S.proxy(f'{pid}{a}', M.p(w / 2, (.10 if a == 0 else .42), -d * .42), .10, cfg=cfg)

    def pon(lst, mat, **k):
        for a in alt:
            q = [m for m in lst if (m.v[:, 1].min() > .3) == bool(a)]
            if q:
                S.add(M.poner(unir(q)), mat, hab='cocina', cfg=cfg, proxy=f'{pid}{a}', item=it, **k)
    pon(solid, 'mate')
    pon([m.color('#f3f1ec') for m in loza], 'loza')
    if vid:
        S.add(M.poner(unir(vid)), 'vidrio_obj', hab='cocina', proxy='nulo', item=it, ocluye=False)


def microondas(S, M, w, h):
    it = S.item('microondas', 'Microondas empotrado', 'Frente blanco con vidrio negro y perilla, en el nivel bajo de los aéreos.', 'cocina')
    d = .30
    fr, re = frente_marco(w - .004, h - .004, .012, [(.03, .045, w - .125, h - .045)], .01, b=.003)
    # marco fijo con el hueco de la puerta: se hace con cuatro piezas
    k = dict(hab='cocina', item=it)
    S.add(M.poner(unir(caja(.002, w - .002, .002, .042, 0, .022, b=.002, sin='-z'), caja(.002, w - .002, h - .042, h - .002, 0, .022, b=.002, sin='-z'),
                       caja(.002, .028, .042, h - .042, 0, .022, b=.002, sin='-z -y +y'), caja(w - .122, w - .002, .042, h - .042, 0, .022, b=.002, sin='-z -y +y'))), 'laca', dens=.9, **k)
    S.add(M.poner(unir(torno([(0, 0), (.021, 0), (.019, .016), (0, .016)], 18, quiebre=40).girar('x', 90).mover(w - .062, .12, .022), caja(w - .064, w - .060, .12, .138, .036, .040, b=.0005, color='#777777'))), 'acero_osc', proxy='nulo', **k)
    S.add(M.poner(unir([caja(w - .092 + .022 * i, w - .076 + .022 * i, .205, .215, .021, .0245, b=.001, sin='-z', color='#c9c9c4') for i in range(3)] + [caja(w - .095, w - .03, .24, .268, .021, .0235, b=.001, sin='-z', color='#1b2a22')])), 'plastico', proxy='nulo', **k)
    a, b, c, e = .030, w - .124, .044, h - .044
    nd = S.giro('microondas', 'Microondas', M.p(a, c, .026), M.d(0, 1, 0), -100, 'cocina', cfg=2)
    f2, r2 = frente_marco(b - a, e - c, .026, [], b=.003)
    S.add(M.poner(f2.mover(a, c, 0)), 'negro', nodo=nd, dens=.8, **k)
    S.add(M.poner(r2.mover(a, c, 0)), 'negro', nodo=nd, cfg=2, dens=.5, **k)
    S.add(M.poner(tirador(.2, True, .005, .022).mover(b - .022, (c + e) / 2, .026)), 'acero', nodo=nd, proxy='nulo', **k)
    m2 = Marco('S', (0, 0, 0))
    m2.R, m2.o = M.R, M.p(a - .004, c - .004, .0)
    cuerpo(S, m2, b - a + .008, e - c + .008, d - .02, it, 'cocina', cfg=2, mat='plastico', t=.004, color='#dcdcd8', frente=False)
    S.add(M.poner(torno([(0, 0), (.115, 0), (.12, .006), (.117, .008), (0, .004)], 26, quiebre=50).mover((a + b) / 2, c + .012, -d * .48)), 'vidrio_obj', proxy='nulo', ocluye=False, **k)


def estufa(S):
    it = S.item('estufa', 'Estufa a gas con horno', 'Blanca de 60 cm, 4 puestos con parrillas negras, horno y gaveta inferior. En la imagen tiene una olla encima.', 'cocina')
    k = dict(hab='cocina', item=it)
    M = Marco('O', (5.625, 0, 1.064))
    w = .592
    # cuerpo y cubierta
    S.add(M.poner(unir(caja(0, w, .06, .075, -.55, .0, b=0), caja(0, .02, .06, .872, -.57, .0, b=.001, sin='-z'), caja(w - .02, w, .06, .872, -.57, .0, b=.001, sin='-z'),
                       caja(.02, w - .02, .715, .73, -.55, 0, b=0, sin='-x +x -z'), caja(.02, w - .02, .235, .25, -.55, 0, b=0, sin='-x +x -z'))), 'esmalte', dens=.6, **k)
    S.add(M.poner(caja(0, w, .728, .872, -.02, .035, b=.006)), 'esmalte', dens=1.0, **k)
    S.add(M.poner(caja(-.004, w + .004, .872, .906, -.575, .042, b=.008)), 'esmalte', dens=1.1, **k)
    for i, u in enumerate((.075, .19, .30, .41, .52)):
        S.add(M.poner(unir(torno([(0, 0), (.021, 0), (.018, .02), (0, .021)], 18, quiebre=35).girar('x', 90).mover(u, .80, .035), caja(u - .002, u + .002, .80, .818, .054, .058, b=.0005, color='#dddddd'))), 'negro', proxy='nulo', **k)
    # quemadores y parrillas
    par, que, ces = [], [], []
    for u in (.155, .437):
        for wz in (-.135, -.415):
            r = .045 if (u > .3) == (wz < -.3) else .033
            que.append(torno([(0, 0), (r * 1.35, 0), (r * 1.3, .006), (r, .009), (r, .016), (r * .9, .019), (0, .019)], 22, quiebre=40).mover(u, .906, wz))
            ces.append(torno([(r * 2.1, .0005), (r * 1.35, .002)], 26).mover(u, .906, wz))
            s, y = .125, .938
            par.append(tubo([[u - s, y, wz - s], [u + s, y, wz - s], [u + s, y, wz + s], [u - s, y, wz + s], [u - s, y, wz - s]], .0052, 6))
            for a in range(4):
                c, q = np.cos(a * np.pi / 2), np.sin(a * np.pi / 2)
                par.append(cil([u + c * s, y, wz + q * s], [u + c * .035, y + .001, wz + q * .035], .0048, 6))
                cx, cz = u + (c - q) * s, wz + (q + c) * s
                par.append(cil([cx, y, cz], [cx, .906, cz], .0048, 6))
    S.add(M.poner(unir(par)), 'hierro', dens=.5, proxy='nulo', **k)
    S.add(M.poner(unir(que)), 'hierro', dens=.5, **k)
    S.add(M.poner(unir(ces)), 'acero', proxy='nulo', **k)
    # horno
    nd = S.giro('horno', 'Horno', M.p(0, .255, .036), M.d(1, 0, 0), 88, 'cocina', cfg=1)
    fr, re = frente_marco(w - .006, .455, .036, [], b=.005)
    S.add(M.poner(fr.mover(.003, .255, 0)), 'esmalte', nodo=nd, **k)
    S.add(M.poner(re.mover(.003, .255, 0).color('#9a9c9e')), 'esmalte', nodo=nd, cfg=1, dens=.5, **k)
    S.add(M.poner(caja(.085, w - .085, .325, .60, .0355, .0385, b=.002, sin='-z')), 'negro', nodo=nd, **k)
    S.add(M.poner(caja(.085, w - .085, .325, .60, -.002, .001, b=.002, sin='+z')), 'negro', nodo=nd, cfg=1, dens=.5, **k)
    S.add(M.poner(tirador(.44, False, .0075, .036).mover(w / 2, .665, .036)), 'acero', nodo=nd, proxy='nulo', **k)
    m2 = Marco('O', M.p(.02, .25, 0))
    cuerpo(S, m2, w - .04, .465, .52, it, 'cocina', mat='esmalte', t=.006, color='#4a4c50', frente=False)
    re_ = []
    for y in (.16, .30):
        re_ += [cil([.012, y, z], [w - .052, y, z], .0028, 5) for z in (-.03, -.49)] + [cil([x, y, -.03], [x, y, -.49], .002, 4) for x in np.linspace(.03, w - .07, 12)]
    S.add(m2.poner(unir(re_)), 'acero', proxy='nulo', **k)
    S.add(m2.poner(unir(caja(.09, .46, .165, .17, -.42, -.10, b=.002), *[caja(a, b, .165, .20, c, e, b=.003) for a, b, c, e in ((.09, .096, -.42, -.10), (.454, .46, -.42, -.10), (.09, .46, -.42, -.414), (.09, .46, -.106, -.10))])), 'negro', cfg=1, dens=.35, **k)
    cajon(S, Marco('O', (5.625, 0, 1.064)), 'estufa_gaveta', 'Gaveta de la estufa', .003, w - .003, .078, .238, .5, it, 'cocina', 'cocina', cfg=2, ext=.30, estilo='lisa', mat='esmalte', t=.034,
          mat_c='esmalte', color_c='#8b8d90', pom=(w / 2, .165), pom_malla=tirador(.3, False, .005, .02), pom_mat='acero',
          dentro=lambda S, M, nd, r, cfg: S.add(M.poner(unir(sarten(.12).girar('y', 200).mover(.38, r[2], -.32), caja(.06, .26, r[2], r[2] + .02, -.40, -.08, b=.004))), 'negro', nodo=nd, hab='cocina', cfg=cfg, dens=.35))
    # olla sobre el quemador
    io = S.item('olla', 'Olla de acero', 'Sobre el quemador delantero derecho.', 'cocina')
    S.add(M.poner(olla(.098, .115).girar('y', 20).mover(.437, .944, -.135)), 'acero_mate', hab='cocina', item=io, dens=.7)


def nevera(S):
    it = S.item('nevera', 'Nevera', 'Blanca de dos puertas, 77 cm de ancho y 1,68 m de alto, encajada entre el mesón y el panel.', 'cocina')
    k = dict(hab='cocina', item=it)
    M = Marco('O', (5.625, .0, 2.172))
    w, H = .772, 1.68
    S.add(M.poner(caja(0, w, .03, H, -.585, 0, b=.004, sin='+z -z')), 'esmalte', dens=.7, **k)
    S.add(M.poner(caja(.01, w - .01, 0.0, .05, -.55, -.03, b=0, sin='-y -z')), 'negro', dens=.4, **k)
    yd = 1.195
    for id, nom, y0, y1 in (('nevera_cong', 'Congelador', yd + .004, H), ('nevera', 'Nevera', .055, yd - .004)):
        nd = S.giro(id, nom, M.p(w, y0, .058), M.d(0, 1, 0), 108, 'cocina', cfg=1)
        fr, re = frente_marco(w, y1 - y0, .058, [], b=.012)
        S.add(M.poner(fr.mover(0, y0, .0)), 'esmalte', nodo=nd, **k)
        S.add(M.poner(re.mover(0, y0, .0)), 'esmalte', nodo=nd, cfg=1, dens=.5, **k)
        L = .30 if id == 'nevera_cong' else .42
        yy = y0 + .05 + L / 2 if id == 'nevera_cong' else y1 - .05 - L / 2
        S.add(M.poner(tirador(L, True, .008, .04).mover(.045, yy, .058)), 'acero', nodo=nd, proxy='nulo', **k)
        m2 = Marco('O', M.p(.035, y0 + .02, .0))
        hh = y1 - y0 - .04
        cuerpo(S, m2, w - .07, hh, .50, it, 'cocina', mat='plastico', t=.006, color='#f7f9fa')
        # balcones de la puerta
        bal = []
        bot = []
        for i, yv in enumerate([.06] if id == 'nevera_cong' else [.06, .42, .78]):
            bal += [caja(.06, w - .06, y0 + yv, y0 + yv + .008, -.105, -.002, b=0), caja(.06, w - .06, y0 + yv, y0 + yv + .075, -.108, -.102, b=.001), caja(.056, .062, y0 + yv, y0 + yv + .075, -.105, 0, b=0), caja(w - .062, w - .056, y0 + yv, y0 + yv + .075, -.105, 0, b=0)]
        S.add(M.poner(unir(bal).color('#eef2f4')), 'plastico', nodo=nd, cfg=1, dens=.35, **k)
        S.proxy('p_' + id, M.p(w / 2, (y0 + y1) / 2, -.055), .05, cfg=1, nodo=nd, ry=.3)
        if id == 'nevera':
            y = y0 + .068
            bot += [botella(.30, .04, .015, '#e9eef2', '#2f6db3', '#8fc1e8').mover(.14, y, -.055), botella(.31, .038, .015, '#d98a2b', '#f2f2ee', '#fff2d0').mover(.25, y, -.055), botella(.29, .036, .013, '#28482c', '#c9a13a').mover(.36, y, -.055), paquete(.07, .24, .07, '#ffffff', '#3b7cc0').mover(.48, y, -.055),
                    botella(.17, .03, .012, '#b5281f', '#f2f2ee', '#f2d9c9').mover(.14, y0 + .428, -.055), botella(.16, .03, .012, '#e3b321', '#c23b2a').mover(.23, y0 + .428, -.055), botella(.15, .028, .012, '#f3efe4', '#2f6db3').mover(.32, y0 + .428, -.055)]
            bot += [esfera((.13 + .052 * i, y0 + .815, -.055), .021, 10, 7, ry=.027).color('#e9cfae') for i in range(8)]
            S.add(M.poner(unir(bot)), 'mate', nodo=nd, proxy='p_nevera', cfg=1, **k)
    # interior nevera
    m = M
    est = [caja(.045, w - .045, y, y + .006, -.48, -.06, b=.001) for y in (.42, .66, .90)]
    S.add(m.poner(unir(est)), 'vidrio_obj', proxy='nulo', ocluye=False, **k)
    S.add(m.poner(unir(caja(.05, w / 2 - .005, .09, .38, -.45, -.07, b=.006, sin='+y'), caja(w / 2 + .005, w - .05, .09, .38, -.45, -.07, b=.006, sin='+y'))), 'vidrio_obj', proxy='nulo', ocluye=False, **k)
    S.proxy('p_nv1', M.p(w / 2, .25, -.25), .12, cfg=1)
    S.proxy('p_nv2', M.p(w / 2, .72, -.25), .14, cfg=1)
    S.proxy('p_nv3', M.p(w / 2, 1.42, -.25), .12, cfg=1)
    ver = [esfera((.12, .14, -.2), .042, 14, 9).color('#b8322a'), esfera((.21, .14, -.17), .042, 14, 9).color('#c8452f'), esfera((.29, .135, -.22), .038, 14, 9).color('#7fa03a'), cojin(.16, .10, .17, .045, 3, .01).color('#5f8f3c').mover(.2, .22, -.32),
           cojin(.06, .05, .2, .024, 3).color('#e07b2c').mover(.46, .13, -.22), cojin(.055, .05, .2, .024, 3).color('#e58636').mover(.53, .13, -.24), esfera((.62, .15, -.2), .045, 14, 9).color('#e2c23c'), esfera((.6, .15, -.32), .043, 14, 9).color('#e2c23c')]
    S.add(m.poner(unir(ver)), 'mate', proxy='p_nv1', cfg=1, **k)
    y = .428
    med = [paquete(.09, .2, .09, '#ffffff', '#58a05a').mover(.12, y, -.25), olla(.09, .08).color('#c8452f').mover(.33, y, -.27), caja(.46, .68, y, y + .07, -.38, -.14, b=.008).color('#dfe7ea'), caja(.455, .685, y + .07, y + .08, -.385, -.135, b=.003).color('#2f8fa3')]
    y = .668
    med += [cuenco(.095, .075).color('#f3f1ec').mover(.17, y, -.25), *[esfera((.17 + .035 * np.cos(a), y + .06, -.25 + .035 * np.sin(a)), .024, 10, 7).color('#9c2f3a') for a in np.arange(0, 6.2, 1.05)], caja(.32, .50, y, y + .055, -.33, -.18, b=.004).color('#efc75e'),
            *[lata(.04, .075, c).mover(.58 + .085 * (i % 2), y, -.18 - .1 * (i // 2)) for i, c in enumerate(('#f3f1ec', '#d9e6ef', '#f1d9d4', '#e9eed8'))]]
    y = .908
    med += [paquete(.075, .22, .075, '#f7c843', '#e4572e').mover(.12, y, -.22), paquete(.075, .22, .075, '#eef3f7', '#2f6db3').mover(.21, y, -.24), *[torno([(0, 0), (.036, 0), (.036, .085), (.03, .09), (.03, .1), (0, .1)], 14, quiebre=40).color(c).mover(.36 + .085 * i, y, -.22) for i, c in enumerate(('#a7362c', '#e6d7a4', '#59702f', '#8b4a86'))]]
    S.add(m.poner(unir(med)), 'mate', proxy='p_nv2', cfg=1, **k)
    con = [paquete(.2, .05, .15, '#3f7cac').mover(.2, 1.23, -.25), paquete(.2, .05, .15, '#e9e4d8', '#4f7d4a').mover(.2, 1.282, -.25), paquete(.18, .05, .14, '#d9634a').mover(.2, 1.334, -.25), torno([(0, 0), (.05, 0), (.06, .11), (.062, .12), (0, .12)], 18, quiebre=40).color('#f0d9c2').mover(.45, 1.23, -.24), torno([(0, 0), (.05, 0), (.06, .11), (.062, .12), (0, .12)], 18, quiebre=40).color('#7b4a34').mover(.59, 1.23, -.24)]
    S.add(m.poner(unir(con)), 'mate', proxy='p_nv3', cfg=1, **k)


def sobre_meson(S):
    k = dict(hab='cocina')
    it = S.item('cuenco_vidrio', 'Cuenco de vidrio', 'Sobre el mesón, a la izquierda del lavaplatos.', 'cocina')
    S.add(cuenco(.098, .085, .004).mover(4.03, YM, .40), 'vidrio_obj', proxy='nulo', item=it, ocluye=False, **k)
    S.proxy('p_lim', (4.03, YM + .05, .40), .06)
    S.add(unir([esfera((4.03 + .032 * np.cos(a), YM + .034 + .012 * (i % 2), .40 + .032 * np.sin(a)), .026, 14, 9, ry=.03).color(c) for i, (a, c) in enumerate(((0, '#c5cf4a'), (2.1, '#d9d04f'), (4.2, '#a9bf45')))]), 'mate', proxy='p_lim', item=it, **k)
    it = S.item('platos_blancos', 'Pila de platos blancos', 'Redondos, a la derecha del lavaplatos.', 'cocina')
    S.add(pila_platos(6, .125).color('#f6f5f1').mover(5.15, YM, .42), 'loza', item=it, dens=.8, **k)
    it = S.item('objetos_oscuros', 'Cafetera y cuchillos', 'Objetos oscuros junto a la nevera (en la imagen solo se ve la silueta).', 'cocina')
    # cafetera
    caf = [caja(5.86, 6.12, YM, YM + .02, 1.95, 2.13, b=.006), caja(6.03, 6.12, YM + .02, YM + .27, 1.95, 2.13, b=.008), caja(5.87, 6.12, YM + .23, YM + .32, 1.95, 2.13, b=.012)]
    S.add(unir(caf), 'negro', item=it, dens=.7, **k)
    S.add(torno([(0, 0), (.055, 0), (.065, .02), (.062, .09), (.045, .13), (.043, .13), (.06, .09), (.062, .022), (0, .005)], 22, quiebre=50).mover(5.945, YM + .022, 2.04), 'vidrio_obj', proxy='nulo', item=it, ocluye=False, **k)
    S.add(torno([(0, .004), (.06, .02), (.059, .06), (0, .06)], 20, quiebre=40).color('#24140c').mover(5.945, YM + .022, 2.04), 'mate', proxy='nulo', item=it, **k)
    S.add(tubo(suave([[5.895, YM + .15, 2.04], [5.855, YM + .14, 2.04], [5.855, YM + .06, 2.04], [5.887, YM + .05, 2.04]], 10), .006, 7), 'negro', proxy='nulo', item=it, **k)
    # taco de cuchillos
    tc = unir(caja(-.05, .05, 0, .19, -.045, .045, b=.006), *[caja(-.03 + .02 * i, -.018 + .02 * i, .185, .27, -.03 + .03 * j, -.012 + .03 * j, b=.003) for i in range(4) for j in range(2)]).girar('z', -14).mover(6.02, YM + .012, 1.80)
    S.add(tc, 'negro', item=it, dens=.6, **k)
    # tablas recostadas al salpicadero
    it = S.item('tablas', 'Tablas de picar', 'Recostadas contra el salpicadero.', 'cocina')
    S.add(caja(0, .018, 0, .34, -.12, .12, b=.004, veta='y').girar('z', 7).mover(6.135, YM + .001, 1.80), 'roble', item=it, dens=.7, **k)
    # jabón y esponja
    it = S.item('jabon_cocina', 'Dispensador de jabón', 'Al lado de la grifería.', 'cocina')
    S.add(unir(torno([(0, 0), (.03, 0), (.031, .006), (.031, .11), (.02, .125), (.009, .128), (.009, .145)], 18, quiebre=40), tubo([[0, .14, 0], [0, .165, 0], [0, .167, .035]], .004, 6)).color('#4a4744').mover(5.03, YM, .085), 'loza', item=it, dens=.6, **k)


def butaco(S, x, z, ang, n):
    it = S.item(f'butaco_{n}', f'Butaco {n}', 'Asiento blanco cuadrado de 38 cm, patas oscuras.', 'cocina')
    a = unir(cojin(.385, .085, .385, .028, 3, abomba=.006)).mover(0, .635, 0)
    f = [caja(-.17, .17, .57, .595, -.17, .17, b=.004)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            f.append(caja(-.012, .012, 0, .575, -.012, .012, b=.002).mover(sx * .155, 0, sz * .155))
    for s in (-1, 1):
        f.append(caja(-.15, .15, .20, .218, s * .155 - .009, s * .155 + .009, b=.002))
        f.append(caja(s * .155 - .009, s * .155 + .009, .20, .218, -.15, .15, b=.002))
    for m, mt in ((a, 'cuerina'), (unir(f), 'negro')):
        S.add(m.girar('y', ang).mover(x, 0, z), mt, hab='cocina', item=it, dens=.8 if mt == 'cuerina' else .5)


def barra(S):
    it = S.item('barra', 'Barra de granito', 'De 79 × 114 cm, apoyada contra la columna. Por el lado de la cocina tiene puertas y cajones.', 'cocina')
    k = dict(hab='cocina', item=it)
    S.add(losa(shbox(3.72, 1.49, 4.51, 2.63), YB, YM, .004), 'granito', dens=1.1, **k)
    S.add(unir(caja(3.965, 3.985, 0, YB, 1.505, 2.63, b=.002, sin='-y +y +z'), caja(3.985, 4.47, 0, YB, 1.505, 1.525, b=.002, sin='-y +y -x')), 'laca', **k)
    zocalo(S, caja(4.37, 4.41, 0, Y0, 1.525, 2.63, b=0, sin='-y -x'), item=it)
    M = Marco('E', (4.47, Y0, 2.628))
    h = YB - Y0 - .004
    cuerpo(S, M, .40, h, .47, it, 'cocina')
    v = [0, .29, .56, h]
    fn = [d_ollas2, d_manteles, d_varios]
    for i in range(3):
        cajon(S, M, f'barra_caj_{i + 1}', ['Cajón hondo de la barra', 'Cajón de manteles', 'Cajón de la barra'][i], 0, .40, v[i], v[i + 1], .43, it, 'cocina', 'cocina', cfg=3 - i, pom=(.20, (v[i] + v[i + 1]) / 2), dentro=fn[i])
    m = Marco('E', (4.47, Y0, 2.228))
    cuerpo(S, m, .70, h, .47, it, 'cocina', entre=(.37,))
    hoja_mueble(S, m, 'barra_p1', 'Gabinete de la barra', 0, .35, 0, h, 'izq', it, 'cocina', 'cocina', pom=(.32, h - .05))
    hoja_mueble(S, m, 'barra_p2', 'Gabinete de la barra', .35, .70, 0, h, 'der', it, 'cocina', 'cocina', pom=(.38, h - .05))
    S.proxy('p_ba', m.p(.35, .17, -.2), .14, cfg=1)
    S.proxy('p_bb', m.p(.35, .5, -.2), .14, cfg=1)
    lic = unir(torno([(0, 0), (.07, 0), (.075, .02), (.065, .11), (.055, .13), (0, .13)], 20, quiebre=40).color('#2c2c2e'), torno([(.05, .13), (.062, .30), (.06, .32), (0, .325)], 20, quiebre=40).color('#cfd6d8'), torno([(.05, .32), (.05, .34), (0, .345)], 20, quiebre=30).color('#2c2c2e'))
    tos = unir(cojin(.27, .17, .15, .03, 3).color('#d5d2cb').mover(0, .095, 0), caja(-.10, .10, .176, .182, -.035, -.012, b=0).color('#26262a'), caja(-.10, .10, .176, .182, .012, .035, b=0).color('#26262a'))
    S.add(m.poner(unir(lic.mover(.15, .02, -.2), tos.mover(.48, .018, -.2))), 'mate', cfg=1, proxy='p_ba', **k)
    S.add(m.poner(unir(cuenco(.12, .08).color('#e3ddd0').mover(.17, .38, -.2), cuenco(.10, .07).color('#8a9a86').mover(.17, .405, -.2), *[libro(.23, .17, e, c).mover(x, .38, -.13) for x, e, c in ((.42, .03, '#a4452e'), (.452, .025, '#e2c27a'), (.485, .035, '#355f6b'), (.522, .03, '#5a6f45'))])), 'mate', cfg=1, proxy='p_bb', **k)
    # flores color vino en florero rayado, cuenco y planta
    it = S.item('flores_barra', 'Florero con flores color vino', 'Sobre la barra, con ramas y un florero rayado café y blanco.', 'cocina')
    c = np.array([4.02, YM, 1.86])
    fl = torno([(0, 0), (.045, 0), (.062, .03), (.07, .08), (.06, .13), (.036, .165), (.04, .18), (.036, .18), (.032, .165), (0, .16)], 26, quiebre=60)
    y = fl.v[:, 1]
    ray = (np.floor(y / .018 + .5 * np.sin(np.arctan2(fl.v[:, 2], fl.v[:, 0]) * 3)) % 2 > 0)
    fl.c = np.where(ray[:, None], hexrgb('#4a2a1d'), hexrgb('#e8dcc6'))
    S.add(fl.mover(*c), 'loza', hab='cocina', item=it, dens=.8)
    S.proxy('p_flb', c + [0, .30, 0], .12)
    rs = np.random.RandomState(8)
    ms = []
    for i in range(9):
        a = i * 2.4
        q = np.array([np.cos(a), 0, np.sin(a)]) * (.05 + .09 * rs.rand())
        t = c + q + [0, .28 + .12 * rs.rand(), 0]
        ms.append(tubo(suave([c + [0, .15, 0], c + q * .35 + [0, .24, 0], t], 6), .0022, 5).color('#4c5a33'))
        ms.append(flor('rosa', ['#6d1626', '#7f1d30', '#5a0f1f', '#93304a'][i % 4], .022 + .006 * rs.rand()).girar('x', rs.randn() * 18).mover(*t))
        for _ in range(2):
            ms.append(hoja_cinta(c + q * .5 + [0, .2 + .05 * rs.rand(), 0], [np.cos(a + rs.randn()), .7, np.sin(a + rs.randn())], .09, .014, .4, '#3f5a2c', '#6f8a4a', 4))
    S.add(unir(ms), 'hoja', hab='cocina', item=it, proxy='p_flb')
    it = S.item('planta_barra', 'Planta pequeña', 'En la esquina de la barra, contra la columna.', 'cocina')
    S.add(torno([(0, 0), (.045, 0), (.06, .09), (.056, .09), (.05, .075), (0, .075)], 22, quiebre=40).color('#dedad2').mover(4.10, YM, 2.47), 'loza', hab='cocina', item=it, dens=.7)
    S.proxy('p_plb', (4.10, YM + .2, 2.47), .11)
    S.add(arbusto(.125, 130, 11, .085, .010).mover(4.10, YM + .165, 2.47), 'hoja', hab='cocina', item=it, proxy='p_plb')
    it = S.item('tacitas', 'Tacitas de café', 'Dos tazas claras hacia la orilla de la barra.', 'cocina')
    for x, z, a in ((4.36, 1.80, 20), (4.38, 1.95, 200)):
        S.add(unir(plato(.062, .012), taza(.033, .055).mover(0, .006, 0)).color('#e9e2d6').girar('y', a).mover(x, YM, z), 'loza', hab='cocina', item=it, dens=.6)
    butaco(S, 3.455, 1.765, 5, 1)
    butaco(S, 3.465, 2.335, 27, 2)


def d_ollas2(S, M, nd, r, cfg):
    S.add(M.poner(unir(olla(.12, .13).mover((r[0] + r[1]) / 2, r[2] + .002, -.24))), 'acero_mate', nodo=nd, hab='cocina', cfg=cfg, dens=.35)


def d_manteles(S, M, nd, r, cfg):
    S.add(M.poner(unir(toalla(.28, .3, 4, .018, ('#b9a37e', '#e7dfcf', '#8d9a8b', '#d9c9a8')).mover((r[0] + r[1]) / 2, r[2], -.24))), 'mate', nodo=nd, hab='cocina', cfg=cfg, dens=.35)


def d_varios(S, M, nd, r, cfg):
    u = (r[0] + r[1]) / 2
    ms = [caja(u - .14, u - .02, r[2], r[2] + .02, -.35, -.14, b=.002).color('#2f4858'), caja(u + .02, u + .07, r[2], r[2] + .012, -.32, -.16, b=.003).color('#d9d9d6'), caja(u + .10, u + .14, r[2], r[2] + .015, -.36, -.2, b=.003).color('#c94f3d')]
    S.add(M.poner(unir(ms)), 'mate', nodo=nd, hab='cocina', cfg=cfg, dens=.35)

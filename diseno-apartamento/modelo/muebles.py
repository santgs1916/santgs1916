"""Sala, comedor, estudio, entrada, habitación y terraza."""
from muebles_base import *
from nuevos import *

TELA = '#ffffff'   # el color lo da la textura
SUR, FON = 7.80, 12.50      # muros sur de la sala y de la habitación


def dibujar(S):
    sala(S)
    comedor(S)
    estudio(S)
    entrada(S)
    habitacion(S)
    with S.en(dx=1.832, dz=3.402):
        closet(S)
    balcon(S)
    cosas_mascotas(S)


# ------------------------------------------------------------------ sala
def sala(S):
    k = dict(hab='sala')
    sofa(S)
    with S.en(dx=2.03, dz=2.00):
        sillon(S)
    with S.en(dx=1.16, dz=1.90):
        mesa_centro(S)
    mesa_redonda(S)
    muro_tv(S)
    lampara_arco(S)
    with S.en(dx=1.80, dz=4.52):
        planta_sala(S)
    it = S.item('tapete_sala', 'Tapete grande de lana', 'De 3,60 × 2,50 m, tejido en crema y arena con líneas suaves.', 'sala')
    tapete(S, .62, 4.22, 4.62, 7.12, 'tapete_sala', it, 'sala', e=.013, dens=1.0)
    it = S.item('cortinas_sala', 'Cortinas de velo', 'Lino blanco casi transparente, recogidas en las puntas para no tapar la vista.', 'sala')
    cortinas(S, it, 'sala', .100, ((.035, .40), (7.37, .40)), (.02, 7.78), 2.78)
    it = S.item('telescopio', 'Telescopio', 'Latón y trípode de nogal, apuntando a la bahía.', 'sala')
    telescopio(S, .43, 5.32, it)


def cortinas(S, it, hab, x, tramos, riel, techo):
    """Velos recogidos: tramos = (z inicial, ancho) junto a un ventanal en el plano x."""
    h = techo - .016
    S.add(caja(x - .022, x + .022, techo - .016, techo - .001, *riel, b=.002), 'laca', hab=hab, item=it, dens=.35, zona='cielo')
    for i, (z, L) in enumerate(tramos):
        m = cortina(L, h - .012, seed=3 + i, amp=.036)
        uv2 = np.stack([m.uv[:, 0], m.v[:, 1]], 1)      # las dos caras comparten su luz: la tela la deja pasar
        S.add(m.girar('y', -90).mover(x, .010, z), 'velo', hab=hab, item=it, dens=.55, uv2=uv2, ocluye=False)


def sofa(S):
    k = dict(hab='sala')
    it = S.item('sofa', 'Sofá gris en L', 'El mismo sofá gris azulado de líneas rectas, ahora de 2,70 m y con chaise. Mira hacia el televisor, con la bahía a un lado.', 'sala')
    x0, x1, z0, z1, zc, xc = .85, 3.55, 4.10, 5.05, 5.82, 1.76
    T = lambda *a, **q: S.add(bloque(*a, **q).color(TELA), 'tela', item=it, **k)
    T(x0 + .004, x1 - .004, .070, .275, z0 + .004, z1 - .014, .022)
    T(x0 + .004, xc - .008, .070, .275, z1 - .05, zc - .014, .022)
    T(x0, xc + .82, .072, .66, z0, z0 + .19, .042)
    T(xc + .79, x1, .072, .66, z0, z0 + .19, .042)
    T(x1 - .19, x1, .072, .60, z0 + .186, z1, .042)
    T(x0 + .004, xc - .003, .270, .448, z0 + .188, zc, .055, 6, .016, .004)
    m = (xc + x1 - .19) / 2
    T(xc + .003, m - .002, .270, .448, z0 + .188, z1 - .002, .055, 6, .016, .004)
    T(m + .002, x1 - .194, .270, .448, z0 + .188, z1 - .002, .055, 6, .016, .004)
    for i, (a, b) in enumerate(((x0 + .015, xc - .01), (xc + .005, m - .005), (m + .005, x1 - .20))):
        S.add(cojin(b - a, .43, .17, .07, 6, .016, .014, semilla=i).girar('x', -11).mover((a + b) / 2, .650, z0 + .295).color(TELA), 'tela', item=it, **k)
    S.add(unir([caja(x, x + .05, 0, .075, z, z + .05, b=.003, sin='-y +y') for x, z in ((x0 + .06, z0 + .06), (x1 - .11, z0 + .06), (x1 - .11, z1 - .12), (x0 + .06, zc - .12), (xc - .12, zc - .12), (m - .02, z1 - .12), (m - .02, z0 + .06))]), 'negro', item=it, dens=.4, **k)
    it = S.item('cojines', 'Cojines', 'Los dos blancos de siempre y dos nuevos en caramelo y verde oliva.', 'sala')
    with S.en(dx=1.535, dy=.022, dz=1.875):
        a = cojin_tela().escalar(.92, .82, .92).girar('x', 68).girar('y', 6).mover(1.60, .625, 2.705)
        b = cojin_tela().escalar(.88, .80, .88).girar('y', 90).girar('x', 70).girar('y', -84).mover(1.735, .615, 2.985)
        S.add(unir(a, b).color('#f3f0ea'), 'lino', item=it, dens=.8, **k)
    S.add(cojin_tela().escalar(.92, .80, .92).girar('x', 66).girar('y', -9).mover(1.13, .645, 4.60).color('#a9713f'), 'cuero', item=it, dens=.8, **k)
    S.add(cojin_tela().escalar(.82, .80, .82).girar('y', 180).girar('x', 62).girar('y', 14).mover(1.47, .620, 4.70).color('#6f7550'), 'lino', item=it, dens=.8, **k)
    it = S.item('manta', 'Manta tejida', 'Color arena con flecos, sobre la chaise.', 'sala')
    m = manta(xc - x0 - .004, .56, .23, .20, .450, seed=4, col='#d8c3a0')
    S.add(m.mover(x0 + .002, 0, 5.50), 'lino', item=it, dens=.8, **k)


def mesa_redonda(S):
    k = dict(hab='sala')
    it = S.item('mesa_redonda', 'Mesa auxiliar de mármol', 'Tapa redonda de mármol sobre un tambor acanalado de travertino.', 'sala')
    x, z, r = 3.27, 6.02, .37
    S.add(torno([(0, .405), (r - .016, .405), (r, .418), (r, .428), (r - .010, .438), (0, .438)], 60, quiebre=35).mover(x, 0, z), 'marmol', item=it, dens=1.1, **k)
    S.panel_luz('l_tambor', 'travertino', [x - .24, .01, z - .24], [.48, 0, 0], [0, .39, 0], [0, 0, -1], 'sala', dens=.4)
    n = 32
    t = np.linspace(0, 2 * np.pi, n * 8 + 1)
    rr = .205 + .011 * np.abs(np.sin(t * n / 2)) ** .7
    P = np.stack([np.stack([rr * np.cos(t), np.full_like(t, y), rr * np.sin(t)], 1) for y in (0, .405)], 1)
    q = rejilla(P, uv=np.stack(np.broadcast_arrays((t * .2)[:, None], np.array([0, .405])[None]), -1), cerrada_u=True)
    if (q.n * q.v).sum(1).mean() < 0:
        q.n, q.f = -q.n, q.f[:, ::-1]
    S.proxy('p_tambor', (x, .20, z), .24, tam=.7)
    S.add(q.mover(x, 0, z), 'travertino', item=it, proxy='p_tambor', **k)
    it = S.item('libros_mesa', 'Libros y vela', 'Tres libros de arte, un cuenco de cerámica y una vela.', 'sala')
    S.add(pila_libros(3, 8, .27, .20).girar('y', 24).mover(x - .09, .438, z + .06), 'mate', item=it, dens=.7, **k)
    S.add(jarron('cuenco', .055, .075).color('#cbb698').mover(x + .17, .438, z - .13), 'loza', item=it, dens=.6, **k)
    velas(S, x + .15, .438, z + .13, 'sala', it, ((.036, .085),))


def listones(S, M, u0, u1, h, id, it, hab, an=.028, pas=.045, e=.030, mat='nogal'):
    """Muro de listones verticales. M mira hacia el cuarto con w=0 en el muro."""
    n = int((u1 - u0 + pas - an) / pas)
    s = (u1 - u0 - (n * pas - (pas - an))) / 2
    S.panel_luz(id, mat, M.p(u0, .002, e + .002), M.d(u1 - u0, 0, 0), M.d(0, h - .004, 0), M.d(0, 0, 1), hab, dens=.75, color='#c9c9c9')
    fo, li = [], []
    for i in range(n + 1):
        a = u0 if i == 0 else u0 + s + (i - 1) * pas + an
        b = u1 if i == n else u0 + s + i * pas
        if b - a > .001:
            fo.append(plano([a, 0, .010], [b - a, 0, 0], [0, h, 0], n=[0, 0, 1]))
    for i in range(n):
        a = u0 + s + i * pas
        m = caja(a, a + an, 0, h, .010, e, b=.0015, veta='y', sin='-z -y +y')
        lat = np.abs(m.n[:, 0]) > .5
        m.c = np.where(lat[:, None], .42, 1.0) * np.ones((len(m.v), 3))
        m.uv = m.uv + np.array([(i * .137) % .8, (i * .61) % 1.6])
        li.append(m)
    S.add(M.poner(unir(fo)), 'hierro', hab=hab, item=it, lm_de=id)
    S.add(M.poner(unir(li)), mat, hab=hab, item=it, lm_de=id)


def muro_tv(S):
    k = dict(hab='sala')
    it = S.item('panel_tv', 'Muro de mármol y nogal', 'Losa de mármol de piso a techo con listones de nogal a los lados. Los cables van por dentro.', 'sala')
    M = Marco('N', (3.50, 0, SUR))
    S.add(M.poner(caja(0, 2.60, .0, 2.78, 0, .030, b=.002, sin='-z -y +y')), 'marmol', item=it, uvo=(.12, .02), dens=.95, zona='muros', **k)
    listones(S, Marco('N', (.90, 0, SUR)), .0, .56, 2.78, 'l_lis_o', it, 'sala')
    listones(S, Marco('N', (4.13, 0, SUR)), .0, .63, 2.78, 'l_lis_e', it, 'sala')
    it = S.item('tv_sala', 'Televisor de 98 pulgadas', 'De 2,19 × 1,26 m, separado del mármol para que la tira LED de atrás dibuje un halo. Con un clic se prende la pantalla.', 'sala')
    tele(S, Marco('N', (3.50, 0, SUR - .030)), 2.19, 1.255, 1.30, 1.395, .058, it, 'sala', 'tv_sala', 'cine_sala', 'pantalla_sala', lm=560)
    # --- mueble bajo, flotado
    it = S.item('mueble_tv', 'Mueble bajo del televisor', 'Madera oscura, flotado, de 3,20 m con tres cajones anchos y luz por debajo.', 'sala')
    w, d, y0, y1 = 3.20, .36, .24, .54
    M = Marco('N', (3.80, 0, 7.40))
    S.add(M.poner(unir(caja(0, w, y1 - .03, y1, -d, .022, b=.003, veta='x', sin='-z'), caja(0, .025, y0, y1 - .03, -d, .0, b=.002, veta='y', sin='-z +y'), caja(w - .025, w, y0, y1 - .03, -d, .0, b=.002, veta='y', sin='-z +y'),
                       caja(.025, w - .025, y0, y0 + .022, -d, .0, b=.002, veta='x', sin='-z -x +x'))), 'wengue', item=it, dens=.8, **k)
    a = (w - .05) / 3
    doble = lambda fn: (lambda S, M, nd, r, cfg: [fn(S, M, nd, (r[0] + u, *r[1:]), cfg) for u in (.02, .50)])
    fn = [doble(t_controles), doble(t_juegos), doble(t_libros)]
    for i in range(3):
        cajon(S, M, f'tv_caj_{i + 1}', 'Cajón del mueble del televisor', .025 + a * i, .025 + a * (i + 1), y0 + .024, y1 - .032, .33, it, 'sala', 'sala', cfg=1, estilo='lisa', mat='wengue', veta='x', t=.018,
              pom=(.025 + a * (i + .5), y1 - .062), pom_malla=tirador(.30, False, .0045, .020), pom_mat='laton', mat_c='wengue', dentro=fn[i], ext=.26, w0=-.002)
    S.add(M.poner(caja(.10, w - .10, y0 - .004, y0 - .001, -.10, -.092, b=0, sin='+y')), 'led_tv_sala', item=it, proxy='nulo', ocluye=False, **k)
    S.luz('tv_sala', 'linea', M.p(.12, y0 - .008, -.096), fin=M.p(w - .12, y0 - .008, -.096), lm=420)
    it = S.item('barra_sonido', 'Barra de sonido', 'De 1,20 m, debajo del televisor.', 'sala')
    S.add(cojin(1.20, .062, .095, .024, 4).mover(2.20, y1 + .032, 7.52), 'negro', item=it, dens=.6, **k)
    it = S.item('parlantes', 'Dos parlantes blancos', 'Pequeños, uno a cada lado del televisor.', 'sala')
    for x in (.88, 3.52):
        S.add(Marco('N', (x, y1 + .071, 7.62)).poner(unir(caja(-.04, .04, -.07, .07, 0, .085, b=.006, color='#f4f4f2'), torno([(0, 0), (.026, 0), (.028, .002), (.022, .0035), (0, .001)], 18, quiebre=50).girar('x', 90).mover(0, -.02, .085).color('#6e7074'), torno([(0, 0), (.011, 0), (.011, .002), (0, .003)], 14, quiebre=50).girar('x', 90).mover(0, .036, .085).color('#6e7074'))), 'plastico', item=it, dens=.6, **k)
    with S.en(dx=1.72, dy=.12, dz=2.36):
        adornos_tv(S)
    with S.en(dx=.0):
        it = S.item('jarron_tv', 'Jarrón con ramas', 'Cerámica arena con ramas de eucalipto.', 'sala')
        ramas(S, .74, y1, 7.56, it, 'sala', 'p_ram_tv')


def ramas(S, x, y, z, it, hab, pid, h=.24, r=.085, n=7, alto=.42, col='#d9cbb4', seed=2, tipo='botella', hoja=('#5f7a6a', '#9db5a2')):
    """Jarrón con ramas de eucalipto."""
    S.add(jarron(tipo, h, r).color(col).mover(x, y, z), 'loza', hab=hab, item=it, dens=.7)
    S.proxy(pid, (x, y + h + alto * .45, z), .13, ry=.2)
    rs = np.random.RandomState(seed)
    ms = []
    for i in range(n):
        a = i * 2.39996 + rs.rand()
        L = alto * rs.uniform(.7, 1.1)
        ab = rs.uniform(.08, .20)
        p = suave([[x, y + h * .85, z], [x + ab * .25 * np.cos(a), y + h + L * .45, z + ab * .25 * np.sin(a)], [x + ab * np.cos(a), y + h + L, z + ab * np.sin(a)]], 13)
        ms.append(tubo(p, .0018, 5).color('#6b5a44'))
        for j in range(4, 13):
            for s in (-1, 1):
                aa = a + s * 1.35 + rs.randn() * .3
                ms.append(hoja_cinta(p[j], [np.cos(aa), .35 + .3 * rs.rand(), np.sin(aa)], .046, .015, .3, *hoja, 4))
    S.add(unir(ms), 'hoja', hab=hab, item=it, proxy=pid)


def lampara_arco(S):
    k = dict(hab='sala')
    it = S.item('lampara_arco', 'Lámpara de arco', 'Base de mármol y pantalla metálica sobre el sofá. Se prende y apaga con un clic.', 'sala')
    b, p = np.array([3.86, 0, 4.36]), np.array([2.92, 1.90, 4.86])
    S.add(torno([(0, 0), (.165, 0), (.168, .004), (.168, .060), (.162, .066), (0, .066)], 48, quiebre=35).mover(*b), 'marmol_osc', item=it, dens=.7, **k)
    d = (p - b) * [1, 0, 1]
    c = suave([b + [0, .06, 0], b + [0, .9, 0], b + [0, 1.62, 0] + d * .06, b + [0, 2.10, 0] + d * .34, b + [0, 2.20, 0] + d * .72, p + [0, .165, 0]], 46)
    S.proxy('p_arco', (3.6, 1.7, 4.5), .05)
    S.add(tubo(c, .0095, 10), 'laton', item=it, proxy='p_arco', **k)
    S.proxy('p_pant', p + [0, .02, 0], .16, tam=.7)
    ca = torno([(.165, -.075), (.158, .000), (.120, .062), (.055, .098), (.022, .106), (.020, .150), (0, .152)], 44, quiebre=50).mover(*p)
    S.add(ca, 'negro', item=it, proxy='p_pant', **k)
    i = torno([(0, .094), (.055, .092), (.117, .058), (.154, -.002), (.165, -.075)], 44, quiebre=60).mover(*p)
    if ((i.v - p)[:, [0, 2]] * i.n[:, [0, 2]]).sum(1).mean() > 0:
        i.n, i.f = -i.n, i.f[:, ::-1]
    S.add(i.color('#ffe2b0'), 'led_pie', item=it, proxy='nulo', ocluye=False, **k)
    S.add(torno([(.050, .030), (.050, .012), (.040, -.012), (.020, -.026), (0, -.030)], 26, quiebre=60).mover(*p), 'led_pie', item=it, proxy='nulo', ocluye=False, **k)
    S.luz('pie', 'disco', p + [0, -.034, 0], r=.05, lm=900, haz=1.1)


def telescopio(S, x, z, it):
    k = dict(hab='sala', item=it)
    c = np.array([x, 1.24, z])
    S.proxy('p_tel', c, .16)
    pat = []
    for a in (30, 150, 270):
        q = np.array([np.cos(np.radians(a)), 0, np.sin(np.radians(a))])
        pat.append(tubo([c + q * .035 + [0, -.05, 0], c * [1, 0, 1] + q * .30 + [0, .02, 0]], [.014, .009], 8))
    S.add(unir(pat), 'nogal', proxy='p_tel', **k)
    S.add(unir(torno([(0, 0), (.045, 0), (.045, .02), (.02, .03), (.02, .075), (0, .078)], 20, quiebre=40).mover(*(c + [0, -.07, 0]))), 'laton', proxy='p_tel', **k)
    a = np.radians(196)                      # apunta al oeste, un poco hacia el sur
    d = normal(np.array([np.cos(a), .10, -np.sin(a)]))
    p = lambda t: c + [0, .045, 0] + d * t
    S.add(unir(cil(p(-.22), p(.34), .040, 26), cil(p(.30), p(.38), .049, 26), cil(p(-.225), p(-.19), .046, 26)), 'negro', proxy='p_tel', **k)
    S.add(unir(cil(p(-.34), p(-.22), .022, 18), cil(p(.375), p(.386), .050, 26), cil(p(-.36), p(-.34), .027, 18), cil(p(.05), p(.075), .0425, 26)), 'laton', proxy='p_tel', **k)


# ------------------------------------------------------------------ comedor
def comedor(S):
    k = dict(hab='sala')
    cx, cz = 2.70, 1.95
    it = S.item('mesa_comedor', 'Mesa de comedor', 'La misma tapa de madera clara con patas blancas, ahora de 2,00 × 0,95 m para seis.', 'comedor')
    x0, x1, z0, z1 = cx - 1.0, cx + 1.0, cz - .475, cz + .475
    S.add(caja(x0, x1, .720, .75, z0, z1, b=.004, veta='x'), 'fresno', item=it, dens=1.1, **k)
    S.add(unir([caja(x, x + .06, 0, .720, z, z + .06, b=.004, sin='-y +y') for x in (x0 + .03, x1 - .09) for z in (z0 + .03, z1 - .09)] +
               [caja(x0 + .09, x1 - .09, .655, .720, z, z + .022, b=.002, sin='+y -x +x') for z in (z0 + .048, z1 - .07)] + [caja(x, x + .022, .655, .720, z0 + .09, z1 - .09, b=.002, sin='+y -z +z') for x in (x0 + .048, x1 - .07)]), 'laca', item=it, dens=.7, **k)
    d = 'Carcasa blanca de una pieza y patas de madera clara.'
    for id, n, x, z, a in (('silla_n', 'norte', 2.20, 1.235, 3), ('silla_n2', 'norte, nueva', 3.21, 1.215, -4), ('silla_o', 'del lado de la ventana', 1.42, 1.96, 86), ('silla_e', 'del lado de la cocina', 3.99, 1.93, -87), ('silla_s', 'sur', 2.19, 2.665, 176), ('silla_s2', 'sur, nueva', 3.20, 2.690, 184)):
        poner_silla(S, id, 'Silla de comedor (' + n + ')', x, z, a, 'comedor', d)
    with S.en(dx=cx - 2.03, dz=cz - 1.15):
        flores_comedor(S)
    it = S.item('velas_comedor', 'Velas del comedor', 'Bajas, a los lados de las flores.', 'comedor')
    for s in (-1, 1):
        charola(S, cx + s * .46, .75, cz, .26, .11, 'sala', it, 'laton')
        velas(S, cx + s * .46 - .07, .757, cz, 'sala', it, ((.026, .06), (.026, .09), (.026, .045)), .07)
    with S.en(dx=1.97, dz=.505, ang=-90):          # el aparador miraba al este; ahora mira al sur
        with S.en(dx=-.575, dz=-2.05):
            aparador(S)
    with S.en(dx=1.83, dz=-.945):
        adorno(S)
    for i, a in enumerate((1.975, 2.765)):
        it = S.item(f'cuadro_{i + 1}', f'Cuadro abstracto {i + 1}', 'Vertical, 66 × 156 cm, marco café oscuro y paspartú blanco.', 'comedor')
        cuadro(S, Marco('S', (a, .98, .002)), .66, 1.56, f'arte{i + 1}', it, 'sala')
    it = S.item('lampara_comedor', 'Lámpara de anillos', 'Dos aros de latón con luz LED hacia abajo, colgados sobre la mesa.', 'comedor')
    anillo_led(S, 'comedor', (cx, cz), .46, 1.74, it, 'sala', ALTO, lm=1500, fase=.3)
    anillo_led(S, 'comedor', (cx + .05, cz - .02), .27, 1.98, it, 'sala', ALTO, lm=850, fase=1.2)
    S.add(torno([(0, 0), (.075, 0), (.075, .022), (0, .022)], 30, quiebre=30).mover(cx, ALTO - .022, cz), 'laton', item=it, proxy='nulo', **k)
    it = S.item('planta_comedor', 'Ave del paraíso', 'De casi dos metros, en matera de cerámica, junto al ventanal.', 'comedor')
    x, z = .54, .56
    m, t = matera(.205, .40, '#ece7dd')
    S.add(m.mover(x, 0, z), 'loza', item=it, dens=.8, **k)
    S.add(t.mover(x, 0, z), 'mate', item=it, dens=.4, **k)
    S.proxy('p_ave', (x, 1.35, z), .34, ry=.55, tam=.9)
    S.add(ave_paraiso(1.62, 10, 4).mover(x, .34, z), 'hoja', item=it, proxy='p_ave', **k)


# ------------------------------------------------------------------ estudio
def estudio(S):
    k = dict(hab='estudio')
    it = S.item('escritorio', 'Escritorio', 'Tapa gris oscura con costados blancos, ahora de 1,60 × 0,70 m y de frente a la vista.', 'estudio')
    x0, x1, z0, z1 = 6.78, 7.48, 4.98, 6.58
    S.add(caja(x0, x1, .71, .75, z0, z1, b=.004, veta='z'), 'gris', item=it, dens=1.1, **k)
    S.add(unir(caja(x0 + .02, x1 - .02, 0, .71, z0 + .01, z0 + .045, b=.003, sin='-y +y'), caja(x0 + .02, x1 - .02, 0, .71, z1 - .045, z1 - .01, b=.003, sin='-y +y')), 'laca', item=it, dens=.8, **k)
    S.add(caja(x0 + .04, x0 + .065, .40, .71, z0 + .045, z1 - .045, b=.002, sin='+y -z +z'), 'laca', item=it, dens=.6, **k)
    poner_silla(S, 'silla_estudio', 'Silla del escritorio', 7.92, 5.80, -78, 'estudio', 'Blanca, igual a las del comedor, un poco girada.', hab='estudio')
    with S.en(dx=3.01, dz=1.70):
        recipiente(S)
    with S.en(dx=2.29, dz=.62):
        rosas(S)
    it = S.item('portatil', 'Computador portátil', 'Sobre el escritorio, de cara a la silla.', 'estudio')
    c = np.array([7.20, .75, 5.80])
    S.add(caja(-.115, .115, .002, .016, -.165, .165, b=.004).mover(*c), 'acero_mate', item=it, dens=.6, **k)
    S.add(unir(caja(-.02, .085, .0155, .0170, -.145, .145, b=0, sin='-y'), caja(-.095, -.035, .0155, .0166, -.05, .05, b=0, sin='-y').color('#6a6c70')).mover(*c), 'negro', item=it, dens=.4, **k)
    p = caja(-.004, .004, 0, .215, -.165, .165, b=.002).girar('z', 17).mover(c[0] - .118, c[1] + .012, c[2])
    S.add(p, 'acero_mate', item=it, dens=.5, **k)
    q = plano([.0045, .008, .158], [0, 0, -.316], [0, .200, 0], n=[1, 0, 0], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]]).girar('z', 17).mover(c[0] - .118, c[1] + .012, c[2])
    S.add(q, 'pantalla_pc', item=it, uvo=(0, 0), ocluye=False, **k)
    it = S.item('utiles', 'Libreta, lápices y mouse', 'Lo de todos los días.', 'estudio')
    S.add(unir(caja(-.075, .075, 0, .014, -.105, .105, b=.002).color('#2f4858').girar('y', 82).mover(7.22, .75, 5.36), cil([7.15, .767, 5.31], [7.29, .767, 5.40], .004, 8).color('#c9a13a'), cojin(.06, .03, .10, .013, 3).color('#e9e9e6').mover(7.30, .765, 6.10)), 'mate', item=it, dens=.5, **k)
    it = S.item('lampara_estudio', 'Lámpara de escritorio', 'Brazo negro con barra LED. Se prende y apaga con un clic.', 'estudio')
    b = np.array([6.92, .75, 6.10])
    S.add(torno([(0, 0), (.075, 0), (.075, .012), (.07, .016), (0, .016)], 30, quiebre=40).mover(*b), 'negro', item=it, dens=.5, **k)
    S.add(unir(tubo([b + [0, .01, 0], b + [-.03, .30, -.02], b + [.12, .47, -.04]], .006, 8), caja(-.16, .16, -.006, .006, -.014, .014, b=.004).girar('y', 90).mover(7.05, 1.218, 6.06), esfera(b + [-.03, .30, -.02], .011, 12, 8)), 'negro', item=it, proxy='nulo', **k)
    S.add(plano([-.15, -.0065, -.010], [.30, 0, 0], [0, 0, .020], n=[0, -1, 0]).girar('y', 90).mover(7.05, 1.218, 6.06), 'led_estudio', item=it, proxy='nulo', ocluye=False, **k)
    S.luz('estudio', 'linea', (7.05, 1.208, 5.92), fin=(7.05, 1.208, 6.20), lm=380)
    biblioteca(S)


def biblioteca(S):
    k = dict(hab='estudio')
    it = S.item('biblioteca', 'Biblioteca con luz', 'De pared a pared en nogal, con puertas abajo, tiras LED y espacio para el televisor.', 'estudio')
    M = Marco('N', (8.505, 0, 7.475))
    w, d, h, t = 2.06, .315, 2.38, .022
    us = [0, .47, 1.59, w]
    ms = [caja(0, w, h - t, h, -d, 0, b=.002, veta='x', sin='-z'), caja(0, w, .50, .50 + t, -d, .0, b=.002, veta='x', sin='-z'), caja(0, w, 0, .05, -d, -.03, b=0, veta='x', sin='-z -y')]
    for i, u in enumerate(us):
        a = u if i == 0 else u - t if i == 3 else u - t / 2
        ms += [caja(a, a + t, .0, .50, -d, 0, b=.0015, veta='y', sin='-z +y -y'), caja(a, a + t, .50 + t, h - t, -d, 0, b=.0015, veta='y', sin='-z +y -y')]
    ys = [[.90, 1.27, 1.64, 2.00], [1.70, 2.00], [.90, 1.27, 1.64, 2.00]]
    for i in range(3):
        a, b = us[i] + t * (.5 if i else 1), us[i + 1] - t * (.5 if i < 2 else 1)
        ms += [caja(a, b, y, y + t, -d + .004, -.012, b=.0015, veta='x', sin='-x +x -z') for y in ys[i]]
    S.add(M.poner(unir(ms)), 'nogal', item=it, dens=.75, **k)
    S.add(M.poner(plano([t, .50 + t, -d + .006], [w - 2 * t, 0, 0], [0, h - .50 - 2 * t, 0], n=[0, 0, 1])), 'nogal', item=it, dens=.6, **k)
    # puertas de abajo
    m = Marco('N', M.p(0, .05, 0))
    a = [t, us[1], (us[1] + us[2]) / 2, us[2], w - t]
    for i in range(4):
        mm_ = Marco('N', M.p(a[i], .05, 0))
        ww = a[i + 1] - a[i]
        cuerpo(S, mm_, ww, .45, d - .01, it, 'estudio', mat='nogal', t=.003, entre=(.22,), veta='x', frente=False)
        hoja_mueble(S, mm_, f'est_p{i + 1}', 'Puerta de la biblioteca', 0, ww, 0, .449, 'izq' if i % 2 == 0 else 'der', it, 'estudio', 'estudio', estilo='lisa', mat='nogal', veta='x', w0=-.02, pom=(ww - .035 if i % 2 == 0 else .035, .37), pom_malla=tirador(.10, True, .004, .018), pom_mat='laton')
        S.proxy(f'p_est{i}a', mm_.p(ww / 2, .10, -.15), .09, cfg=1)
        S.proxy(f'p_est{i}b', mm_.p(ww / 2, .33, -.15), .09, cfg=1)
        S.add(mm_.poner(unir(caja(.06, .30, .004, .15, -.25, -.05, b=.006).color(['#b9a37e', '#5a6b7a', '#e6e1d6', '#8a9a86'][i]), caja(.055, .305, .15, .165, -.255, -.045, b=.003).color('#efe9dc'))), 'mate', item=it, cfg=1, proxy=f'p_est{i}a', **k)
        S.add(mm_.poner(unir([caja(.06 + .045 * j, .098 + .045 * j, .232, .40, -.25, -.03, b=.002).color(PALETA[(i * 3 + j) % len(PALETA)]) for j in range(5)])), 'mate', item=it, cfg=1, proxy=f'p_est{i}b', **k)
    # luz escondida bajo cada entrepaño
    li = []
    for i in range(3):
        a_, b_ = us[i] + t, us[i + 1] - t
        for y in ys[i] + [h - t]:
            li.append(caja(a_, b_, y - .003, y - .0005, -.030, -.022, b=0, sin='+y'))
        for y in ([ys[i][1], ys[i][3], h - t] if i != 1 else [ys[1][0], h - t]):
            S.luz('estudio', 'linea', M.p(a_, y - .006, -.026), fin=M.p(b_, y - .006, -.026), lm=150 if i != 1 else 260, mira=M.d(0, -1, -.35))
    S.add(M.poner(unir(li)), 'led_estudio', item=it, proxy='nulo', ocluye=False, **k)
    with S.en(dx=8.505 - 1.03 - 1.155, dy=.0, dz=7.784 - 5.36):
        tele_43(S)
    # libros y objetos
    il = S.item('libros', 'Libros y objetos', 'Arquitectura, viajes y cocina, con algunas piezas de cerámica.', 'estudio')
    sem = 30
    for i, (u, y, L) in enumerate(((.04, .522, .26), (.03, .922, .38), (.10, 1.292, .33), (.03, 1.662, .24), (.05, 2.022, .36), (.60, 1.722, .42), (1.25, 1.722, .28), (.52, 2.022, .30), (1.18, 2.022, .36), (1.62, .522, .37), (1.72, .922, .28), (1.61, 1.292, .24), (1.63, 1.662, .38), (1.66, 2.022, .26))):
        S.proxy(f'p_lib{i}', M.p(u + L / 2, y + .12, -.10), .07)
        S.add(M.poner(fila_libros(L, sem + i, (.17, .27)).mover(u, y + .001, -.05)), 'mate', item=il, proxy=f'p_lib{i}', **k)
    for u, y, tp, hh, r, c in ((.38, .522, 'esfera', .17, .065, '#e8dfcf'), (.045 + .30, 1.662, 'botella', .20, .055, '#b5623f'), (1.10, 1.722, 'cuenco', .07, .09, '#3b3f45'), (.98, 2.022, 'anfora', .24, .085, '#d9cbb4'), (1.93, 1.292, 'esfera', .15, .06, '#6f7f86'), (1.66, .922, 'cilindro', .12, .035, '#c9b79a')):
        S.add(M.poner(jarron(tp, hh, r).color(c).mover(u, y, -.15)), 'loza', item=il, dens=.6, **k)


# ------------------------------------------------------------------ entrada
def entrada(S):
    k = dict(hab='entrada')
    with S.en(dx=4.18, dz=2.87):
        closet_abrigos(S)
    it = S.item('consola', 'Consola flotante', 'Nogal con un cajón y luz por debajo, para dejar llaves y correo.', 'entrada')
    M = Marco('E', (8.955, 0, 6.42))
    w, y0, y1, d = 1.18, .66, .84, .280
    S.add(M.poner(unir(caja(0, w, y1 - .028, y1, -d, .018, b=.003, veta='x', sin='-z'), caja(0, .022, y0, y1 - .028, -d, 0, b=.002, veta='y', sin='-z +y'), caja(w - .022, w, y0, y1 - .028, -d, 0, b=.002, veta='y', sin='-z +y'), caja(.022, w - .022, y0, y0 + .02, -d, 0, b=.002, veta='x', sin='-x +x -z'))), 'nogal', item=it, dens=.85, **k)
    cajon(S, M, 'consola', 'Cajón de la consola', .022, w - .022, y0 + .021, y1 - .030, .24, it, 'entrada', 'entrada', estilo='lisa', mat='nogal', veta='x', w0=-.018, pom=(w / 2, y1 - .062), pom_malla=tirador(.24, False, .0045, .02), pom_mat='laton', mat_c='nogal', ext=.19,
          dentro=lambda S, M, nd, r, cfg: S.add(M.poner(unir(caja(.12, .34, r[2], r[2] + .015, -.20, -.06, b=.001).color('#efe9dc'), caja(.45, .58, r[2], r[2] + .02, -.18, -.08, b=.004).color('#7d2f2a'), caja(.72, .80, r[2], r[2] + .02, -.17, -.05, b=.004).color('#26272b'))), 'mate', nodo=nd, hab='entrada', cfg=cfg, dens=.35))
    S.add(M.poner(caja(.06, w - .06, y0 - .004, y0 - .001, -.12, -.112, b=0, sin='+y')), 'led_entrada', item=it, proxy='nulo', ocluye=False, **k)
    S.luz('entrada', 'linea', M.p(.08, y0 - .008, -.116), fin=M.p(w - .08, y0 - .008, -.116), lm=240)
    it = S.item('espejo_entrada', 'Espejo redondo', 'De 80 cm, con aro de latón.', 'entrada')
    espejo_redondo(S, Marco('E', (8.672, 1.52, 5.83)), .40, it, 'entrada', 'espejo_ent')
    it = S.item('llaves', 'Charola y ramas', 'Charola de latón con las llaves y un jarrón con ramas.', 'entrada')
    charola(S, 8.83, .84, 5.55, .15, .24, 'entrada', it)
    S.add(unir(torno([(.010, 0), (.013, 0), (.013, .002), (.010, .002), (.010, 0)], 18, quiebre=30).mover(8.83, .848, 5.53), caja(8.815, 8.823, .848, .850, 5.545, 5.60, b=.0004), caja(8.838, 8.846, .848, .850, 5.54, 5.59, b=.0004)), 'acero', item=it, proxy='nulo', **k)
    ramas(S, 8.82, .84, 6.20, it, 'entrada', 'p_ram_ent', .26, .075, 8, .46, '#3f4346', 6, 'anfora', ('#7a6a4a', '#b9a778'))
    it = S.item('banca', 'Banca de la entrada', 'Nogal y cojín de cuero, para ponerse los zapatos.', 'entrada')
    S.add(unir(caja(10.00, 10.385, .395, .425, 5.05, 6.30, b=.004, veta='z'), caja(10.03, 10.37, 0, .395, 5.10, 5.135, b=.003, veta='y', sin='-y +y'), caja(10.03, 10.37, 0, .395, 6.215, 6.25, b=.003, veta='y', sin='-y +y'), caja(10.05, 10.35, .13, .15, 5.135, 6.215, b=.002, veta='z', sin='-z +z')), 'nogal', item=it, dens=.8, **k)
    S.add(cojin(.365, .055, 1.22, .024, 5, .008).mover(10.193, .453, 5.675).color('#9c6a3e'), 'cuero', item=it, dens=.8, **k)
    S.add(unir(par_zapatos(col='#f1efe9', suela='#ffffff').girar('y', -90).mover(10.20, .151, 5.55), par_zapatos(col='#3f4a55', suela='#e9e6df').girar('y', -90).mover(10.20, .151, 5.88)), 'mate', item=it, dens=.35, **k)
    it = S.item('perchero', 'Perchero con la correa', 'La correa y el arnés del perro, y un bolso de tela.', 'entrada')
    S.add(caja(10.378, 10.398, 1.60, 1.70, 5.25, 6.10, b=.003, veta='z', sin='+x'), 'nogal', item=it, dens=.7, **k)
    S.add(unir([unir(cil([10.38, 1.645, z], [10.335, 1.645, z], .007, 10), esfera((10.332, 1.645, z), .013, 12, 8)) for z in (5.36, 5.57, 5.78, 5.99)]), 'laton', item=it, proxy='nulo', **k)
    S.proxy('p_cor', (10.33, 1.35, 5.36), .05)
    lazo = [[10.342, 1.655, 5.36], [10.340, 1.52, 5.325], [10.345, 1.20, 5.315], [10.345, 1.02, 5.36], [10.340, 1.22, 5.40], [10.336, 1.52, 5.392], [10.338, 1.657, 5.362]]
    lazo2 = [[10.336, 1.655, 5.36], [10.332, 1.45, 5.345], [10.330, 1.12, 5.38], [10.328, .96, 5.35], [10.330, .90, 5.345]]
    S.add(unir(tubo(suave(lazo, 40), .0045, 7), tubo(suave(lazo2, 26), .0045, 7)).color('#c25b2a'), 'mate', item=it, proxy='p_cor', **k)
    S.add(unir(cil([10.330, .90, 5.345], [10.330, .865, 5.345], .006, 10), tubo(arco([10.330, .845, 5.345], .016, 0, 360, 14, 'zy'), .0028, 6)), 'laton', item=it, proxy='nulo', **k)
    S.proxy('p_bol', (10.30, 1.30, 5.80), .13)
    bo = bloque(10.335, 10.385, 1.02, 1.36, 5.62, 5.96, .02, 4, .002, .012)
    S.add(unir(bo, *[tubo(suave([[10.345 + .02 * s, 1.35, 5.70], [10.342, 1.53, 5.755], [10.336, 1.652, 5.78], [10.342, 1.53, 5.805], [10.345 + .02 * s, 1.35, 5.88]], 20), .0055, 6) for s in (-1, 1)]).color('#e6ddc9'), 'lona', item=it, proxy='p_bol', **k)
    it = S.item('tapete_entrada', 'Tapete de la entrada', 'Camino corto en tonos arena.', 'entrada')
    tapete(S, 9.12, 9.86, 4.95, 6.85, 'tapete_ent', it, 'entrada', e=.010, dens=.9)


def espejo_redondo(S, M, r, it, hab, mat, an=.012, prof=.028):
    t = np.linspace(0, 2 * np.pi, 73)[:-1]
    c = np.stack([r * np.cos(t), r * np.sin(t)], 1)
    S.add(M.poner(torno([(r, 0), (r + an, 0), (r + an, prof), (r, prof), (r, .0)], 72, quiebre=30).girar('x', 90)), 'laton', hab=hab, item=it, dens=.5)
    m = cara_poligono(Polygon(c), 2, prof - .008, 1)
    m.uv = m.v[:, :2] / (2 * r) + .5
    S.add(M.poner(m), mat, hab=hab, item=it, uvo=(0, 0))


# ------------------------------------------------------------------ habitación
def habitacion(S):
    k = dict(hab='hab')
    it = S.item('panel_cama', 'Cabecero de muro', 'Acolchado de piso a media altura con remate en nogal y luz indirecta.', 'habitacion')
    a, b, h, n = -1.90, 2.00, 1.24, 19
    S.panel_luz('l_cabec', 'boucle', [a, .01, FON - .058], [b - a, 0, 0], [0, h - .02, 0], [0, 0, -1], 'hab', dens=.75, color='#d6cbb9')
    w = (b - a) / n
    ps = []
    for i in range(n):
        q = cojin(w - .004, h - .012, .050, .021, 3, 0, 0).mover(a + w * (i + .5), h / 2, FON - .029)
        q = filtrar(q, q.v[q.f][..., 2].min(1) < FON - .020)
        f = np.clip((q.v[:, 2] - (FON - .054)) / .022, 0, 1)
        ps.append(q.color('#d6cbb9'))
        ps[-1].c = ps[-1].c * (1 - .55 * f[:, None])
    S.add(unir(ps), 'boucle', item=it, lm_de='l_cabec', **k)
    S.add(caja(a - .012, b + .012, h, h + .022, FON - .075, FON, b=.002, veta='x', sin='+z'), 'nogal', item=it, dens=.8, **k)
    S.add(caja(a, b, h + .022, h + .024, FON - .024, FON - .016, b=0, sin='-y'), 'led_hab_led', item=it, proxy='nulo', ocluye=False, **k)
    S.luz('hab_led', 'linea', (a + .02, h + .028, FON - .020), fin=(b - .02, h + .028, FON - .020), lm=620, arriba=True)
    with S.en(dx=.59, dz=3.332):
        cama(S)
    with S.en(dx=.59, dy=.40, dz=3.402):
        cuadro_hab(S)
    with S.en(dx=.66, dz=2.66):
        tapete_felino(S)
    it = S.item('tapete_cama', 'Tapete grande gris', 'La alfombra gris oscura de la imagen, ahora como tapete de 3,10 × 2,45 m.', 'habitacion')
    tapete(S, -1.35, 1.75, 9.56, 12.01, 'alfombra', it, 'hab', e=.014, uvs=False, dens=1.0)
    it = S.item('banca_cama', 'Banca al pie de la cama', 'Asiento de bouclé con patas de latón.', 'habitacion')
    S.add(cojin(1.30, .13, .42, .05, 6, .010, .003).mover(.20, .395, 9.98).color('#e6dfd2'), 'boucle', item=it, dens=.9, **k)
    S.add(unir(caja(-.40, .80, .315, .332, 9.80, 10.16, b=.002), *[tubo([[x, .32, 9.81], [x, .008, 9.81], [x, .008, 10.15], [x, .32, 10.15]], .008, 8) for x in (-.36, .76)]), 'laton', item=it, dens=.4, **k)
    tv_habitacion(S)
    it = S.item('poltrona', 'Poltrona de lectura', 'Giratoria, de bouclé claro, frente al ventanal.', 'habitacion')
    poltrona(S, -1.28, 9.24, 40, it)
    it = S.item('mesa_lectura', 'Mesita de mármol', 'Para el café y el libro.', 'habitacion')
    x, z = -1.62, 10.02
    S.add(torno([(0, .508), (.155, .508), (.165, .516), (.165, .522), (.158, .530), (0, .530)], 40, quiebre=35).mover(x, 0, z), 'marmol', item=it, dens=.8, **k)
    S.add(unir(cil([x, .012, z], [x, .508, z], .012, 14), torno([(0, 0), (.12, 0), (.12, .010), (.02, .016), (0, .016)], 36, quiebre=40).mover(x, 0, z)), 'laton', item=it, dens=.4, **k)
    S.add(unir(taza(.036, .07).color('#f1ece2').mover(x + .06, .530, z - .05)), 'loza', item=it, dens=.5, **k)
    S.add(pila_libros(2, 3, .17, .12).girar('y', 30).mover(x - .05, .530, z + .03), 'mate', item=it, dens=.5, **k)
    it = S.item('cortinas_hab', 'Cortinas de la habitación', 'Velo blanco recogido a los lados del ventanal.', 'habitacion')
    cortinas(S, it, 'hab', -1.90, ((8.03, .42), (12.00, .40)), (8.02, 12.42), 2.78)
    it = S.item('planta_hab', 'Ficus de hojas grandes', 'En la esquina junto al clóset.', 'habitacion')
    x, z = 3.34, 8.38
    m, t = matera(.17, .34, '#c9b79a', 'cono')
    S.add(m.mover(x, 0, z), 'loza', item=it, dens=.7, **k)
    S.add(t.mover(x, 0, z), 'mate', item=it, dens=.4, **k)
    S.proxy('p_fic', (x, 1.15, z), .28, ry=.45, tam=.8)
    S.add(ficus(1.35, 2, 40).mover(x, .29, z), 'hoja', item=it, proxy='p_fic', **k)


def tv_habitacion(S):
    k = dict(hab='hab')
    it = S.item('panel_tv_hab', 'Panel acanalado', 'Nogal en medias cañas, de piso a techo.', 'habitacion')
    x0, x1, z = -.95, 1.35, 8.0
    M = Marco('S', (x0, 0, z))
    w, h = x1 - x0, 2.78
    S.panel_luz('l_canas', 'nogal', M.p(.0, .004, .034), M.d(w, 0, 0), M.d(0, h - .008, 0), M.d(0, 0, 1), 'hab', dens=.8, color='#d8d8d8')
    n = 58
    u = np.linspace(0, w, n * 8 + 1)
    s = np.abs(np.sin(np.pi * u / w * n)) ** .62
    P = np.stack([np.stack([u, np.full_like(u, y), .012 + .020 * s], 1) for y in (0, h)], 1)
    m = rejilla(P, uv=np.stack(np.broadcast_arrays((u + .11 * np.floor(u / w * n - 1e-6))[:, None], np.array([0, h])[None]), -1)[..., ::1])
    if m.n[:, 2].mean() < 0:
        m.n, m.f = -m.n, m.f[:, ::-1]
    m.c = np.repeat((.38 + .62 * s ** 1.2)[:, None], 2, 1).reshape(-1, 1) * np.ones((1, 3))
    S.add(M.poner(m), 'nogal', item=it, lm_de='l_canas', **k)
    S.add(M.poner(unir(caja(0, .012, 0, h, 0, .034, b=0, veta='y', sin='-z -y +y'), caja(w - .012, w, 0, h, 0, .034, b=0, veta='y', sin='-z -y +y'))), 'nogal', item=it, dens=.4, **k)
    it = S.item('tv_hab', 'Televisor de 85 pulgadas', 'De 1,90 × 1,08 m, frente a la cama, con halo LED. Con un clic se prende la pantalla.', 'habitacion')
    tele(S, Marco('S', (x0, 0, z + .034)), 1.895, 1.085, w / 2, 1.42, .056, it, 'hab', 'tv_hab', 'cine_hab', 'pantalla_hab', lm=520)
    it = S.item('mueble_hab', 'Repisa del televisor', 'Nogal flotado con dos cajones.', 'habitacion')
    M = Marco('S', (-1.02, 0, z + .34))
    w, d, y0, y1 = 2.44, .30, .24, .46
    S.add(M.poner(unir(caja(0, w, y1 - .028, y1, -d, .018, b=.003, veta='x', sin='-z'), caja(0, .022, y0, y1 - .028, -d, 0, b=.002, veta='y', sin='-z +y'), caja(w - .022, w, y0, y1 - .028, -d, 0, b=.002, veta='y', sin='-z +y'), caja(.022, w - .022, y0, y0 + .02, -d, 0, b=.002, veta='x', sin='-x +x -z'))), 'nogal', item=it, dens=.8, **k)
    a = (w - .044) / 2
    for i in range(2):
        cajon(S, M, f'hab_caj_{i + 1}', 'Cajón de la repisa del televisor', .022 + a * i, .022 + a * (i + 1), y0 + .021, y1 - .030, .27, it, 'habitacion', 'hab', estilo='lisa', mat='nogal', veta='x', w0=-.018, pom=(.022 + a * (i + .5), y1 - .064), pom_malla=tirador(.26, False, .0045, .02), pom_mat='laton', mat_c='nogal', ext=.20, dentro=[n_libreta, n_gafas][i])
    S.luz('tv_hab', 'linea', M.p(.10, y0 - .008, -.12), fin=M.p(w - .10, y0 - .008, -.12), lm=260)
    S.add(M.poner(caja(.08, w - .08, y0 - .004, y0 - .001, -.124, -.116, b=0, sin='+y')), 'led_tv_hab', item=it, proxy='nulo', ocluye=False, **k)
    it = S.item('adornos_hab', 'Jarrones y libros', 'Sobre la repisa del televisor.', 'habitacion')
    S.add(M.poner(unir(jarron('esfera', .20, .095).color('#e8dfcf').mover(.16, y1, -.15), jarron('cilindro', .12, .04).color('#8a9a86').mover(.32, y1, -.12))), 'loza', item=it, dens=.6, **k)
    S.add(M.poner(pila_libros(3, 15, .24, .17).girar('y', 5).mover(2.18, y1, -.15)), 'mate', item=it, dens=.6, **k)


def poltrona(S, x, z, ang, it, col='#ece6da'):
    """Sillón de barril; el frente mira a +z antes de girar."""
    k = dict(hab='hab', item=it)
    pon = lambda m: m.girar('y', ang).mover(x, 0, z)
    n, mq = 57, 21
    a = np.radians(np.linspace(-218, 38, n))           # abierto hacia +z
    s = np.linspace(-1, 1, n)
    q = np.linspace(0, 2 * np.pi, mq)
    fin = np.sqrt(np.clip(1 - np.clip((np.abs(s) - .90) / .10, 0, 1) ** 2, 0, 1))
    tope = .60 + .14 * np.cos(np.clip(s, -1, 1) * np.pi / 2) ** .8
    P = np.zeros((n, mq, 3))
    for i in range(n):
        c, d = np.cos(q), np.sin(q)
        sx, sy = np.sign(c) * np.abs(c) ** .62, np.sign(d) * np.abs(d) ** .62
        gr = .062 * (.25 + .75 * fin[i])
        al = (tope[i] - .10) / 2
        ym = .10 + al
        yy = ym + sy * al * (.90 + .10 * fin[i])
        R = .345 + sx * gr + .030 * (yy - .35)
        P[i, :, 0], P[i, :, 1], P[i, :, 2] = R * np.cos(a[i]) * 1.03, yy, R * np.sin(a[i]) * -1
    P[:, :, 2] *= -1
    P[:, :, 2] *= -1
    m = rejilla(P)
    c = np.zeros_like(m.v)
    ce = np.stack([.345 * np.cos(a) * 1.03, (tope + .10) / 2, -.345 * np.sin(a)], 1)
    c = np.repeat(ce, mq, 0)
    if ((m.v - c) * m.n).sum(1).mean() < 0:
        m.n, m.f = -m.n, m.f[:, ::-1]
    caps = []
    for i in (0, -1):
        b = P[i].mean(0)
        dirr = normal((ce[0] - ce[1]) if i == 0 else (ce[-1] - ce[-2])) * [1, 0, 1]
        v = np.vstack([P[i], b + dirr * .012])
        f = np.array([[j, j + 1, mq] for j in range(mq - 1)])
        g = np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]])
        if g @ dirr < 0:
            f = f[:, ::-1]
        caps.append(Malla(v, np.tile(dirr, (len(v), 1)), v[:, [0, 1]], f))
    cu = soldar_normales(unir(m, *caps), ang=80)
    S.add(pon(cu).color(col), 'boucle', dens=.9, **k)
    r = np.array([(0, .30), (.24, .30), (.275, .33), (.285, .385), (.262, .440), (.18, .462), (0, .470)])
    as_ = torno(r, 44, quiebre=70)
    as_.v[:, 2] = np.where(as_.v[:, 2] > 0, as_.v[:, 2] * 1.16, as_.v[:, 2])
    S.add(pon(soldar_normales(as_)).color(col), 'boucle', dens=.9, **k)
    S.add(pon(torno([(0, .10), (.30, .10), (.31, .13), (.30, .31), (0, .31)], 40, quiebre=40)).color(col), 'boucle', dens=.5, **k)
    S.add(pon(torno([(0, 0), (.235, 0), (.24, .006), (.24, .016), (.23, .022), (.04, .030), (.04, .10), (0, .10)], 44, quiebre=35)), 'laton', dens=.5, **k)
    b = cojin_tela().escalar(.72, .80, .62).girar('x', 66).girar('y', 180).mover(.0, .610, -.175)
    S.add(pon(b).color('#a9713f'), 'cuero', dens=.8, **k)


# ------------------------------------------------------------------ terraza
def balcon(S):
    k = dict(hab='balcon')
    with S.en(dx=-.20, dz=-.12):
        mesa_balcon(S)
        S.piezas  # (la silla 2 queda junto al ventanal)
    with S.en(dx=-.60, dz=-.16):
        planta_balcon(S)
    with S.en(dx=-.02, dz=.10):
        poner_reposera(S)
    with S.en(dx=-1.75, dz=.0, ang=90):
        with S.en(dx=.20, dz=-2.85):
            aplique(S)
    # --- sala exterior
    it = S.item('sofa_terraza', 'Sofá de terraza', 'Módulos de teca con cojines crudos, de cara a la bahía.', 'balcon')
    x0, x1, z0, z1 = -2.12, -.42, 6.86, 7.66
    S.add(unir(caja(x0, x1, .16, .21, z0, z1, b=.004, veta='x'), caja(x0, x1, .21, .60, z1 - .035, z1, b=.004, veta='x', sin='-y'), caja(x1 - .035, x1, .21, .52, z0 + .10, z1 - .035, b=.004, veta='z', sin='-y +z'), *[caja(x, x + .055, 0, .16, z, z + .055, b=.003, veta='y', sin='-y +y') for x in (x0 + .03, x1 - .085) for z in (z0 + .03, z1 - .085)]), 'teca', item=it, dens=.8, **k)
    m = (x0 + x1 - .035) / 2
    for i, (a, b) in enumerate(((x0 + .004, m - .003), (m + .003, x1 - .040))):
        S.add(bloque(a, b, .212, .375, z0 + .004, z1 - .040, .05, 6, .014, .004).color('#efe9dd'), 'lona', item=it, **k)
        S.add(cojin(b - a - .01, .36, .15, .06, 5, .014, .010).girar('x', 11).mover((a + b) / 2, .555, z1 - .135).color('#efe9dd'), 'lona', item=it, **k)
    S.add(unir(cojin_tela().escalar(.86, .78, .86).girar('x', -66).girar('y', 10).mover(x0 + .28, .565, z1 - .30).color('#b5623f'), cojin_tela().escalar(.80, .78, .80).girar('x', -64).girar('y', -12).mover(x1 - .30, .555, z1 - .31).color('#6f7f86')), 'lona', item=it, dens=.8, **k)
    it = S.item('mesa_terraza', 'Mesa baja de teca', 'Con charola, copas y una vela.', 'balcon')
    c = np.array([-1.30, 0, 6.18])
    S.add(torno([(0, .30), (.345, .30), (.36, .306), (.36, .330), (.350, .338), (0, .338)], 54, quiebre=35).mover(*c), 'teca', item=it, dens=.9, **k)
    S.add(unir([tubo([c + [.10 * np.cos(q), .30, .10 * np.sin(q)], c + [.27 * np.cos(q), 0, .27 * np.sin(q)]], [.016, .011], 9) for q in np.radians([20, 110, 200, 290])]), 'teca', item=it, dens=.5, **k)
    velas(S, c[0] - .16, .338, c[2] + .10, 'balcon', it, ((.038, .07),))
    S.add(unir(copa().mover(c[0] + .10, .338, c[2] - .08), copa().mover(c[0] + .17, .338, c[2] + .06)), 'vidrio_obj', item=it, proxy='nulo', ocluye=False, **k)
    # --- jardineras
    it = S.item('jardineras', 'Jardineras', 'Gramíneas y palma pequeña en materas de concreto claro.', 'balcon')
    for i, (x, z, r, h, tipo) in enumerate(((-.52, .42, .17, .42, 'palma'), (-2.52, .42, .16, .36, 'pasto'), (-.50, 5.62, .15, .34, 'pasto'))):
        m, t = matera(r, h, ['#d9d4c9', '#8d8a84', '#d9d4c9'][i], 'cono' if i % 2 else 'cilindro')
        S.add(m.mover(x, 0, z), 'mate', item=it, dens=.7, **k)
        S.add(t.mover(x, 0, z), 'mate', item=it, dens=.4, **k)
        S.proxy(f'p_jar{i}', (x, h + .38, z), .24, ry=.32, tam=.7)
        S.add((dracena(.60, 80, .46, 9 + i, '#2f5a2c', '#7a9a4a') if tipo == 'palma' else pasto(.62, 150, i)).mover(x, h - .06, z), 'hoja', item=it, proxy=f'p_jar{i}', **k)


def pasto(h, n, seed):
    rs = np.random.RandomState(40 + seed)
    ms = []
    for i in range(n):
        a = rs.rand() * 6.283
        e = rs.uniform(.12, .55)
        ms.append(hoja_cinta([.07 * np.cos(a) * rs.rand(), 0, .07 * np.sin(a) * rs.rand()], [np.cos(a) * e, 1, np.sin(a) * e], h * rs.uniform(.65, 1.1), .0055, rs.uniform(.2, .7), ['#5f7f3c', '#6f8a44', '#4f7038'][i % 3], ['#a9b56a', '#c2bd7a', '#94ab5c'][i % 3], 6))
    return unir(ms)


# ------------------------------------------------------------------ cosas de las mascotas
def cosas_mascotas(S):
    k = dict(hab='sala')
    it = S.item('cama_perro', 'Cama del perro', 'Redonda y mullida, al lado del ventanal.', 'sala')
    x, z = .50, 6.62
    t, f = np.linspace(0, 2 * np.pi, 57), np.linspace(0, 2 * np.pi, 21)
    P = np.zeros((57, 21, 3))
    for i, a in enumerate(t):
        baja = .30 * np.exp(-((np.angle(np.exp(1j * (a - .15)))) / .55) ** 2)      # el borde es más bajo por donde entra
        r = .082 * (1 + .035 * np.sin(a * 9 + 1))
        R = .300
        P[i, :, 0] = (R + r * np.cos(f)) * np.cos(a) * 1.12
        P[i, :, 2] = (R + r * np.cos(f)) * np.sin(a) * 1.02
        P[i, :, 1] = .080 + r * np.sin(f) * (1 - baja * (np.sin(f) > 0))
    m = rejilla(P, cerrada_u=True)
    ce = np.repeat(np.stack([.300 * np.cos(t) * 1.12, np.full(57, .08), .300 * np.sin(t) * 1.02], 1), 21, 0)
    if ((m.v - ce) * m.n).sum(1).mean() < 0:
        m.n, m.f = -m.n, m.f[:, ::-1]
    S.add(m.color('#d9cdb8').mover(x, 0, z), 'boucle', item=it, dens=.9, **k)
    fo = torno([(.27, .035), (.24, .070), (.12, .082), (0, .084)][::1], 40, quiebre=70).escalar(1.1, 1, 1.0)
    if fo.n[:, 1].mean() < 0:
        fo.n, fo.f = -fo.n, fo.f[:, ::-1]
    S.add(fo.color('#f0e9dc').mover(x, 0, z), 'boucle', item=it, dens=.9, **k)
    # --- rascador
    it = S.item('rascador', 'Rascador del gato', 'Postes de sisal, cueva y mirador junto al ventanal, con vista a la bahía.', 'sala')
    x, z = .42, 2.78
    S.add(losa(shbox(x - .27, z - .24, x + .27, z + .24).buffer(-.03).buffer(.03), 0, .035, .004, 'al'), 'nogal', item=it, dens=.7, **k)
    S.add(losa(shbox(x - .255, z - .225, x + .255, z + .225).buffer(-.03).buffer(.03), .035, .043, .004, 'al').color('#d9cdb8'), 'boucle', item=it, dens=.7, **k)
    p1, p2, p3 = (x + .16, z + .13), (x - .13, z - .10), (x + .17, z - .14)
    S.add(unir(*[torno([(.043, y0), (.043, y1)], 26, quiebre=30).mover(a, 0, b) for (a, b), y0, y1 in ((p1, .043, .60), (p2, .043, 1.20), (p3, .043, .60))]), 'sisal', item=it, dens=.7, **k)
    pl = lambda cx, cz, rx, rz, y: losa(shbox(cx - rx, cz - rz, cx + rx, cz + rz).buffer(-.05).buffer(.05), y, y + .020, .004)
    S.add(unir(pl(x + .10, z + .0, .19, .235, .60), torno([(0, 1.20), (.205, 1.20), (.21, 1.205), (.21, 1.215), (.205, 1.22), (0, 1.22)], 40, quiebre=35).mover(x - .08, 0, z - .06)), 'nogal', item=it, dens=.8, **k)
    S.add(unir(losa(shbox(x + .10 - .18, z - .225, x + .10 + .18, z + .225).buffer(-.05).buffer(.05), .620, .630, .004, 'al')).color('#d9cdb8'), 'boucle', item=it, dens=.7, **k)
    q = torno([(.19, 1.222), (.215, 1.235), (.222, 1.262), (.208, 1.284), (.188, 1.278), (.172, 1.250), (.10, 1.236), (0, 1.234)][::-1], 44, quiebre=70)
    if (q.n[:, 1] * (q.v[:, 1] > 1.24)).sum() < 0:
        q.n, q.f = -q.n, q.f[:, ::-1]
    S.add(q.mover(x - .08, 0, z - .06).color('#e9e0d0'), 'boucle', item=it, dens=.9, **k)
    S.proxy('p_pom', (x + .24, .46, z + .20), .03)
    S.add(unir(tubo([[x + .24, .60, z + .20], [x + .242, .50, z + .202]], .0016, 5).color('#efe9dc'), esfera((x + .242, .475, z + .202), .024, 14, 9).color('#c25b2a')), 'mate', item=it, proxy='p_pom', **k)
    # --- comedero
    it = S.item('comedero', 'Comedero y fuente de agua', 'Dos platos elevados y una fuente con filtro, sobre un tapete de silicona.', 'cocina')
    S.add(losa(shbox(4.72, .06, 5.62, .47).buffer(-.03).buffer(.03), 0, .006, .002, 'al').color('#5b5f62'), 'mate', item=it, dens=.7, **k)
    S.add(unir(caja(4.78, 5.24, .085, .105, .13, .36, b=.004, veta='x'), caja(4.79, 4.81, .006, .085, .15, .34, b=.002, veta='y', sin='-y +y'), caja(5.21, 5.23, .006, .085, .15, .34, b=.002, veta='y', sin='-y +y')), 'nogal', item=it, dens=.7, **k)
    S.add(unir(*[torno([(0, .108), (.062, .106), (.074, .112), (.088, .138), (.092, .138), (.086, .104), (.07, .098), (0, .098)][::-1], 32, quiebre=45).mover(cx, 0, .245) for cx in (4.895, 5.125)]).color('#f1ece2'), 'loza', item=it, dens=.8, **k)
    S.proxy('p_croq', (4.895, .13, .245), .05)
    rs = np.random.RandomState(4)
    S.add(unir([esfera((4.895 + r * np.cos(a), .112 + .016 * (1 - (r / .06) ** 2) + .004 * rs.rand(), .245 + r * np.sin(a)), .0085, 7, 5, ry=.006).color(['#8a5a34', '#7a4a2a', '#9c6b3f'][i % 3]) for i, (r, a) in enumerate((.062 * np.sqrt(rs.rand()), rs.rand() * 6.28) for _ in range(75))]), 'mate', item=it, proxy='p_croq', **k)
    S.add(torno([(.080, .126), (0, .126)], 32).mover(5.125, 0, .245), 'vidrio_obj', item=it, proxy='nulo', ocluye=False, **k)
    S.add(torno([(0, .006), (.088, .006), (.092, .012), (.092, .118), (.080, .130), (.070, .124), (.030, .122), (.024, .150), (.014, .156), (0, .157)], 40, quiebre=45).mover(5.45, 0, .25).color('#f4f3f0'), 'plastico', item=it, dens=.8, **k)
    # --- juguetes
    it = S.item('juguetes', 'Juguetes', 'Pelota, cuerda y ratón de tela.', 'sala')
    S.proxy('p_jug', (1.35, .06, 6.75), .06)
    c = np.array([1.38, .033, 6.80])
    S.add(esfera(c, .033, 22, 15).color('#c8d84a'), 'mate', item=it, dens=.6, **k)
    cu = suave([[1.02, .032, 6.42], [1.08, .030, 6.50], [1.17, .030, 6.50], [1.24, .030, 6.58]], 20)
    S.add(unir(tubo(cu, .013, 9), esfera(cu[1], .026, 12, 8), esfera(cu[-2], .026, 12, 8)).color('#2f6f8f'), 'mate', item=it, dens=.5, **k)
    c = np.array([.98, .044, 2.62])
    S.add(unir(cojin(.050, .042, .085, .020, 3, .004).color('#9aa0a6').mover(c[0], .022, c[2]), *[esfera((c[0] + s * .016, .042, c[2] + .030), .010, 10, 7, ry=.010).color('#c98a86') for s in (-1, 1)], tubo(suave([[c[0], .012, c[2] - .04], [c[0] + .02, .008, c[2] - .08], [c[0] - .01, .006, c[2] - .12]], 10), .0022, 5).color('#c98a86')), 'mate', item=it, dens=.5, **k)


# ------------------------------------------------------------------ piezas de la imagen original (en sus coordenadas de antes; cada cuarto las ubica con S.en)
def sillon(S):
    k = dict(hab='sala')
    # --- sillón
    it = S.item('sillon', 'Sillón gris', 'A juego con el sofá. 0,82 × 1,06 m, mira hacia el ventanal.', 'sala')
    x0, x1, z0, z1 = 2.17, 3.00, 3.35, 4.41
    S.add(bloque(x0, x1, .055, .665, z0, z0 + .205, .035).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x0, x1, .055, .665, z1 - .205, z1, .035).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x1 - .215, x1, .055, .665, z0 + .203, z1 - .203, .035).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x0 + .012, x1 - .20, .055, .275, z0 + .203, z1 - .203, .02).color(TELA), 'tela', item=it, **k)
    S.add(bloque(x0 + .004, x1 - .213, .272, .445, z0 + .206, z1 - .206, .05, 6, .012, .004).color(TELA), 'tela', item=it, **k)
    S.add(unir([caja(x, x + .05, 0, .058, z, z + .05, b=.003, sin='-y +y') for x in (x0 + .05, x1 - .10) for z in (z0 + .05, z1 - .10)]), 'negro', item=it, dens=.4, **k)


def mesa_centro(S):
    k = dict(hab='sala')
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


def tele_43(S):
    k = dict(hab='estudio')
    it = S.item('televisor', 'Televisor del estudio', 'De 43 pulgadas: el que estaba en la sala, ahora en la biblioteca del estudio. Con un clic se enciende.', 'estudio')
    M = Marco('N', (1.155, 1.12, 5.36))
    S.add(M.poner(unir(caja(-.485, .485, -.28, .28, .012, .045, b=.004), caja(-.2, .2, -.12, .12, 0, .012, b=0, sin='-z +z'))), 'negro', item=it, dens=.8, **k)
    S.add(M.poner(plano([-.475, -.262, .0456], [.95, 0, 0], [0, .533, 0], n=[0, 0, 1], uvs=[[0, 0], [1, 0], [1, 1], [0, 1]])), 'pantalla', item=it, uvo=(0, 0), ocluye=False, **k)


def adornos_tv(S):
    k = dict(hab='sala')
    it = S.item('caja_blanca', 'Caja blanca', 'Decodificador sobre el mueble del televisor.', 'sala')
    S.add(unir(caja(1.13, 1.47, .42, .475, 5.115, 5.315, b=.006, color='#f5f5f3'), caja(1.40, 1.412, .443, .449, 5.1135, 5.116, b=0, color='#3aa0d8', sin='+z')), 'plastico', item=it, dens=.8, **k)
    it = S.item('figura', 'Figura decorativa', 'Forma orgánica clara, como un caracol.', 'sala')
    S.add(caracol().mover(.53, .42, 5.20), 'loza', item=it, dens=.8, **k)


def planta_sala(S):
    k = dict(hab='sala')
    # --- planta de piso
    it = S.item('planta_sala', 'Planta de hojas finas', 'Tipo drácena, al lado del muro del televisor, en matera oscura.', 'sala')
    c = (2.56, 2.87)
    S.add(torno([(0, 0), (.11, 0), (.12, .01), (.155, .30), (.145, .30), (.135, .26), (0, .26)], 28, quiebre=40).color('#3b3735').mover(c[0], 0, c[1]), 'loza', item=it, dens=.8, **k)
    S.add(torno([(.137, .262), (0, .268)], 22).color('#3a2a1e').mover(c[0], 0, c[1]), 'mate', item=it, dens=.5, **k)
    S.proxy('p_drac', (c[0], .72, c[1]), .26, ry=.30, tam=.7)
    S.add(dracena(.62, 86, .40).mover(c[0], .26, c[1]), 'hoja', item=it, proxy='p_drac', **k)


def flores_comedor(S):
    k = dict(hab='sala')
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


def aparador(S):
    k = dict(hab='sala')
    # --- aparador
    it = S.item('aparador', 'Aparador de madera oscura', '1,46 m de largo, debajo de los dos cuadros. Dos cajones y dos puertas con tiradores metálicos curvos.', 'comedor')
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


def adorno(S):
    k = dict(hab='sala')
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


def recipiente(S):
    k = dict(hab='estudio')
    it = S.item('recipiente', 'Recipiente redondo blanco', 'Cerámica, en la esquina del escritorio.', 'estudio')
    S.add(unir(torno([(0, 0), (.05, 0), (.066, .02), (.07, .05), (.062, .075), (.055, .078)], 26, quiebre=50), torno([(.06, .077), (.05, .092), (.012, .098), (.012, .108), (0, .11)], 26, quiebre=50)).color('#f7f6f3').mover(3.905, .75, 4.70), 'loza', item=it, dens=.8, **k)


def rosas(S):
    k = dict(hab='estudio')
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


def closet_abrigos(S):
    # --- clóset de abrigos
    it = S.item('closet_abrigos', 'Clóset de abrigos', 'Al lado de la entrada: entrepaño de madera oscura, barra y espacio para zapatos.', 'entrada')
    from obra import marco_puerta
    marco_puerta(S, 'z', 4.24, 4.36, 5.08, 6.13, 2.12, it, 'entrada', cajas=(True, False))
    M = Marco('N', (6.112, .008, 4.262))
    w = 1.014
    for i, l in enumerate(('izq', 'der')):
        a, b = (0, w / 2) if i == 0 else (w / 2, w)
        hoja_mueble(S, M, f'abrigos_{i + 1}', 'Clóset de abrigos', a, b, 0, 2.09, l, it, 'entrada', 'entrada', t=.028, w0=-.03, marco=.08, pom=(w / 2 - .035 if i == 0 else w / 2 + .035, 1.0), pom_malla=perilla(.015))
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


def cama(S):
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


def cuadro_hab(S):
    it = S.item('cuadro_hab', 'Cuadro horizontal', '1,45 × 0,92 m sobre la cama, paisaje abstracto en tonos tierra.', 'habitacion')
    cuadro(S, Marco('N', (.35, 1.09, 9.098)), 1.45, .92, 'arte3', it, 'hab', an=.02)


def tapete_felino(S):
    it = S.item('tapete_hab', 'Tapete de estampado animal', 'Pequeño, junto al clóset.', 'habitacion')
    p = suave(np.array([(1.45, 0, 8.13), (1.62, 0, 8.17), (1.77, 0, 8.27), (1.745, 0, 8.45), (1.735, 0, 8.68), (1.765, 0, 8.93), (1.66, 0, 8.95), (1.50, 0, 8.84), (1.30, 0, 8.77), (1.29, 0, 8.67), (1.40, 0, 8.57), (1.415, 0, 8.36)]), 60, cerrado=True)[:-1]
    S.add(losa(Polygon(p[:, [0, 2]]).buffer(0), 0.0, .009, .003, 'al'), 'felino', hab='hab', item=it, dens=1.0, uvo=(0, 0))


def mesa_balcon(S):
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


def planta_balcon(S):
    k = dict(hab='balcon')
    # --- matera alta
    it = S.item('planta_balcon', 'Planta frondosa en matera alta', 'Matera blanca cuadrada de 65 cm, junto a la baranda.', 'balcon')
    x, z = -2.24, 2.86
    S.add(unir(caja(x - .15, x + .15, 0, .65, z - .15, z + .15, b=.006, sin='+y -y'), *[caja(a, b, .60, .65, c_, d_, b=.003, sin='-y') for a, b, c_, d_ in ((x - .15, x - .13, z - .15, z + .15), (x + .13, x + .15, z - .15, z + .15), (x - .13, x + .13, z - .15, z - .13), (x - .13, x + .13, z + .13, z + .15))]).color('#f1f0ec'), 'laca', item=it, dens=.8, **k)
    S.add(plano([x - .13, .61, z - .13], [.26, 0, 0], [0, 0, .26], n=[0, 1, 0]).color('#3b2b1f'), 'mate', item=it, dens=.5, **k)
    S.proxy('p_arb', (x, 1.02, z), .30, tam=.8)
    S.add(unir(arbusto(.37, 620, 5, .17, .015).mover(x, 1.02, z), *[tubo(suave([[x + .03 * i, .6, z], [x + .05 * i, .8, z + .03 * i], [x + .10 * i, .98, z + .05 * i]], 6), .008, 6).color('#6b5a3c') for i in (-1, 0, 1)]), 'hoja', item=it, proxy='p_arb', **k)


def poner_reposera(S):
    k = dict(hab='balcon')
    # --- reposera
    it = S.item('reposera', 'Silla reposera', 'Tela blanca y marco metálico delgado, orientada hacia la vista.', 'balcon')
    tela, marco = reposera()
    a = 211
    S.add(tela.girar('y', a).mover(-1.82, 0, 4.72), 'lona', item=it, dens=.8, **k)
    S.add(marco.girar('y', a).mover(-1.82, 0, 4.72), 'acero_osc', item=it, proxy='nulo', **k)


def aplique(S):
    k = dict(hab='balcon')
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


def poner_silla(S, id, nombre, x, z, ang, hab_n, desc, hab='sala'):
    it = S.item(id, nombre, desc, hab_n)
    c, p, m = silla_comedor()
    for q, mt, d in ((c.color('#f4f3f0'), 'plastico', .8), (p, 'roble', .6), (m, 'negro', None)):
        S.add(q.girar('y', ang).mover(x, 0, z), mt, hab=hab, item=it, dens=d or .5, proxy='nulo' if d is None else None)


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

"""Obra: muros, pisos, ventanales, terraza, puertas, cielos bajos con luz indirecta, tomas y luces de techo.

El apartamento queda en un piso alto: toda la fachada mira al oeste (hacia -x).
"""
from escena import *

HV, CB, CC, HP = 2.76, 2.78, 2.60, 2.30    # ventanales, cielo bajo, cielo de servicios, puertas

# (x0, x1, z0, z1[, y0, y1])
SOL = [
    (-2.95, 10.60, -.20, .00), (10.40, 10.60, .00, 8.00), (-.20, .00, .00, 7.80), (-2.20, 10.60, 7.80, 8.00),
    (-2.20, -2.00, 8.00, 15.70), (-2.20, 4.472, 12.50, 12.62), (4.332, 4.472, 8.00, 12.70), (4.332, 6.35, 12.50, 12.70),
    (6.20, 6.35, 10.40, 12.50), (4.472, 7.75, 10.28, 10.40), (5.65, 5.75, 8.00, 10.28), (7.60, 7.75, 8.00, 10.28),
    (3.60, 3.80, 12.62, 15.70), (-2.20, 3.80, 15.50, 15.70),
    (8.55, 8.67, 4.60, 7.80), (8.67, 10.40, 7.11, 7.23), (8.67, 9.17, 7.23, 7.80),
    (9.78, 10.40, 2.96, 3.04), (3.672, 4.332, 9.872, 9.972), (3.672, 3.782, 9.972, 12.50, 2.25, ALTO),
]
# cielos bajos: se quitan junto con el techo en la vista de maqueta
BAJO = [
    (.00, 5.90, .00, 7.80, CB, ALTO), (5.90, 10.40, .00, 7.80, CC, ALTO), (-2.00, 4.332, 8.00, 12.50, CB, ALTO),
    (4.472, 7.60, 7.80, 10.28, CC, ALTO), (4.472, 6.20, 10.40, 12.50, CC, ALTO), (-2.00, 3.60, 12.62, 15.50, CC, ALTO),
]
NICHOS = [(.55, 5.35, 3.55, 7.25), (1.00, 4.40, .75, 3.15), (-1.45, 3.10, 8.60, 11.90)]   # recesos con luz indirecta
F1 = (.10, 7.70, .00, HV)          # ventanal de sala y comedor (z0, z1, y0, y1)
F2 = (8.15, 12.35, .00, HV)        # ventanal de la habitación
F3 = (12.80, 15.32, .00, 2.52)     # ventanal del baño
PH, PB, PL, PS, PE = (8.37, 9.17), (2.10, 2.86), (8.40, 9.24), (4.65, 5.45), (3.80, 4.74)
HUE = [
    (-.20, .0, *F1), (-2.20, -2.00, *F2), (-2.20, -2.00, *F3), (4.472, 5.65, 7.80, 8.00, 0, CC),
    (4.332, 4.472, *PH, 0, HP), (*PB, 12.50, 12.62, 0, HP), (5.65, 5.75, *PL, 0, HP), (*PS, 10.28, 10.40, 0, HP),
    (10.40, 10.60, *PE, 0, HP), (9.26, 10.31, 7.11, 7.23, 0, 2.12),
] + [(*n, CB, ALTO) for n in NICHOS]
CUARTOS = {   # en orden de prioridad
    'lav': [(5.75, 7.60, 8.00, 10.28), (5.65, 5.75, *PL)],
    'abrigos': [(9.17, 10.40, 7.23, 7.80), (9.26, 10.31, 7.11, 7.23)],
    'estudio': [(6.40, 8.55, 4.60, 7.80)],
    'entrada': [(8.67, 10.40, 3.66, 7.11), (10.40, 10.60, *PE)],
    'cocina': [(5.90, 10.40, .00, 3.66)],
    'sala': [(.00, 10.40, .00, 7.80), (-.20, .00, *F1[:2])],
    'pasillo': [(4.472, 5.65, 7.80, 10.28), (4.332, 4.472, *PH), (*PS, 10.28, 10.40)],
    'closet': [(3.782, 4.332, 9.972, 12.50)],
    'hab': [(-2.00, 4.332, 8.00, 12.50), (-2.20, -2.00, *F2[:2]), (*PB, 12.50, 12.62)],
    'bano': [(-2.00, 3.60, 12.62, 15.50), (-2.20, -2.00, *F3[:2])],
    'social': [(4.472, 6.20, 10.40, 12.50)],
    'balcon': [(-3.40, -.20, .00, 7.80)],
}
MARMOL = unary_union([shbox(5.90, 0, 10.40, 4.60), shbox(8.55, 4.60, 10.40, 7.80), shbox(10.40, PE[0], 10.60, PE[1])])
OSC = '#1f1e1d'
JUNTAS1 = [.10, 1.62, 3.14, 4.66, 6.18, 7.70]
JUNTAS2 = [8.15, 9.55, 10.95, 12.35]
JUNTAS3 = [12.80, 14.06, 15.32]


def _curva(p, n=60):
    q = suave(np.array([(x, 0, z) for x, z in p]), n)
    return q[:, [0, 2]]


BORDE = _curva([(-2.95, .0), (-3.20, 1.3), (-3.28, 2.6), (-3.12, 4.2), (-2.76, 5.8), (-2.50, 7.0), (-2.42, 7.78)])
ALERO = _curva([(-1.35, -.2), (-1.52, 1.4), (-1.86, 3.2), (-2.20, 5.2), (-2.36, 7.0), (-2.42, 8.2)])
TERRAZA = Polygon([(-.20, .0), *map(tuple, BORDE), (-.20, 7.80)]).buffer(0)
CORNISA = Polygon([(-2.42, 7.78), (-2.42, 15.70), (-2.20, 15.70), (-2.20, 7.78)])


def dibujar(S):
    c6 = lambda b: (b[0], b[1], b[4] if len(b) > 4 else 0.0, b[5] if len(b) > 4 else ALTO, b[2], b[3])
    hue = [c6(b) for b in HUE]
    solo, _, _ = muros([c6(b) for b in SOL], hue, CUARTOS)
    for cu, eje, sg, c, p in solo:
        if cu == 'corte':
            S.add(cara_poligono(p, eje, c, sg), 'corte', hab='muros', dens=0.05, uvo=(0, 0))
    caras, pisos, cielos = muros([c6(b) for b in SOL + BAJO], hue, CUARTOS)
    for cu, eje, sg, c, p in caras:
        if cu == 'corte':
            continue
        m = cara_poligono(p, eje, c, sg)
        y0 = {0: p.bounds[0], 1: c, 2: p.bounds[1]}[eje]
        cerr = cu in ('closet', 'abrigos', 'lav', 'social')
        if y0 > 2.55 and cu not in ('ext', 'balcon') and (eje != 1 or sg < 0):
            S.add(m, 'cielo', hab=cu, dens=.7, uvo=(0, 0), cfg=1 if cerr else 0, zona='cielo')
        elif cu == 'ext':
            S.add(m, 'fachada', hab='ext', dens=0.12, uvo=(0, 0))
        elif cu == 'balcon':
            S.add(m, 'fachada', hab='balcon', dens=0.55, uvo=(0, 0), zona='muros')
        elif cu == 'bano':
            S.add(m, 'marmol_muro', hab='bano', dens=.95, uvo=(0, 0), zona='muros')
        else:
            S.add(m, 'muro', hab=cu, dens=0.55 if cerr else .95, uvo=(0, 0), cfg=1 if cerr else 0, zona='muros')
    # pisos: roble en sala, estudio, pasillo y habitación; porcelanato en cocina y entrada; mármol en baños
    una = lambda *k: unary_union([pisos[i] for i in k])
    geo = lambda g: [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.area > 1e-4]
    todo = una('sala', 'cocina', 'entrada', 'estudio', 'abrigos')
    for q in geo(todo.difference(MARMOL)):
        S.add(cara_poligono(q, 1, 0.0, 1), 'madera', hab='sala' if q.centroid.x < 5.9 else 'estudio', uvo=(0, 0), dens=1.2, zona='piso')
    for q in geo(todo.intersection(MARMOL)):
        S.add(cara_poligono(q, 1, 0.0, 1), 'porcelanato', hab='cocina', uvo=(0, 0), dens=1.15, zona='piso')
    for k, mt, d, cf in (('pasillo', 'madera', 1.0, 0), ('hab', 'madera', 1.1, 0), ('closet', 'madera', .6, 1), ('bano', 'marmol_piso', 1.05, 0), ('social', 'marmol_piso', .7, 1), ('lav', 'porcelanato', .6, 1)):
        for q in geo(pisos[k]):
            S.add(cara_poligono(q, 1, 0.0, 1), mt, hab=k, uvo=(0, 0), dens=d, cfg=cf, zona='piso')
    S.add(unir(caja(5.892, 5.904, 0, .0015, 0, 4.60, b=0, sin='-y'), caja(5.892, 6.40, 0, .0015, 4.592, 4.604, b=0, sin='-y')), 'laton', hab='sala', proxy='nulo', ocluye=False)
    for k, p in cielos.items():
        if k == 'balcon':
            continue
        for q in geo(p):
            S.add(cara_poligono(q, 1, ALTO, -1), 'cielo', hab=k, uvo=(0, 0), dens=0.7, zona='cielo')
    cornisas(S)
    # terraza y losas de la torre
    S.add(losa(TERRAZA, -.24, 0.0, .012, 'a'), 'piedra', hab='balcon', uvo=(0, 0), dens=1.05, zona='piso')
    S.add(losa(TERRAZA, -.24, 0.0, .012, 'lb'), 'fachada', hab='ext', uvo=(0, 0), dens=.15)
    S.add(losa(CORNISA, -.24, 0.0, .012), 'fachada', hab='ext', uvo=(0, 0), dens=.15)
    al = Polygon([(-.20, -.2), *map(tuple, ALERO), (-.20, 8.2)]).buffer(0)
    S.add(losa(al, 3.0, 3.22, .015, 'lb'), 'fachada', hab='balcon', uvo=(0, 0), dens=.45, zona='cielo')
    S.add(losa(Polygon([(-2.42, 8.2), (-2.42, 15.7), (-2.20, 15.7), (-2.20, 8.2)]), 3.0, 3.22, .01, 'lb'), 'fachada', hab='ext', uvo=(0, 0), dens=.1, zona='cielo')
    # losa de base (para la vista de maqueta)
    base = unary_union([shbox(b[0], b[2], b[1], b[3]) for b in SOL] + [shbox(r[0], r[2], r[1], r[3]) for k, rs in CUARTOS.items() if k != 'balcon' for r in rs] + [TERRAZA.buffer(.001)])
    base = Polygon(base.exterior).simplify(1e-4)
    S.add(losa(base, -0.30, -0.244, 0.004), 'fachada', hab='ext', dens=0.10, uvo=(0, 0), ocluye=False, zona='losa')
    S.add(losa(Polygon(base.difference(TERRAZA.buffer(.002)).exterior), -0.244, -0.004, 0.004, 'l'), 'fachada', hab='ext', dens=0.10, uvo=(0, 0), ocluye=False, zona='losa')
    S.contorno = np.array(base.exterior.coords)
    # plano de trabajo a 80 cm: mide los lux de cada cuarto
    for k in ('sala', 'cocina', 'entrada', 'estudio', 'pasillo', 'hab', 'bano', 'social', 'lav'):
        for q in geo(pisos[k]):
            S.add(cara_poligono(q, 1, 0.80, 1), 'lux', hab=k, uvo=(0, 0), dens=0.13, ocluye=False, zona='lux')
    S.add(cara_poligono(TERRAZA.buffer(-.05), 1, 0.80, 1), 'lux', hab='balcon', uvo=(0, 0), dens=0.13, ocluye=False, zona='lux')

    ventanas(S)
    puertas(S)
    vidrio_estudio(S)
    guardaescobas(S, pisos)
    pasillo_edificio(S)
    luces_techo(S)
    tomas(S)


def cornisas(S):
    """Pestaña que esconde la tira LED de los cielos rasos."""
    e, a = .085, .016
    for i, (x0, x1, z0, z1) in enumerate(NICHOS):
        hab = 'hab' if i == 2 else 'sala'
        g = 'hab_led' if i == 2 else 'sala_led'
        S.add(unir(caja(x0, x0 + e, CB, CB + a, z0, z1, b=.002, sin='-x'), caja(x1 - e, x1, CB, CB + a, z0, z1, b=.002, sin='+x'),
                   caja(x0 + e, x1 - e, CB, CB + a, z0, z0 + e, b=.002, sin='-z'), caja(x0 + e, x1 - e, CB, CB + a, z1 - e, z1, b=.002, sin='+z')), 'cielo', hab=hab, dens=.6, zona='cielo')
        q, y = .042, CB + a + .006
        tr = [((x0 + q, z0 + q), (x1 - q, z0 + q)), ((x1 - q, z0 + q), (x1 - q, z1 - q)), ((x1 - q, z1 - q), (x0 + q, z1 - q)), ((x0 + q, z1 - q), (x0 + q, z0 + q))]
        for (a0, b0), (a1, b1) in tr:
            L = abs(a1 - a0) + abs(b1 - b0)
            S.luz(g, 'linea', (a0, y, b0), fin=(a1, y, b1), lm=330 * L, arriba=True)
        S.add(unir([caja(min(a0, a1) - .005, max(a0, a1) + .005, y - .005, y - .003, min(b0, b1) - .005, max(b0, b1) + .005, b=0, sin='-y') for (a0, b0), (a1, b1) in tr]), 'led_' + g, hab=hab, proxy='nulo', ocluye=False, zona='cielo')


# ------------------------------------------------------------------ ventanales
def marco_vent(z0, z1, y0, y1, x, prof, an, col=OSC):
    """Marco rectangular en el plano x (perfil an de ancho, prof de fondo)."""
    a, b = x - prof / 2, x + prof / 2
    k = dict(b=0.002, color=col)
    return unir(caja(a, b, y0, y0 + an, z0, z1, **k), caja(a, b, y1 - an, y1, z0, z1, **k),
                caja(a, b, y0 + an, y1 - an, z0, z0 + an, **k), caja(a, b, y0 + an, y1 - an, z1 - an, z1, **k))


def hoja(S, nodo, z0, z1, y0, y1, x, item, hab, an=0.045, manija=None):
    S.add(marco_vent(z0, z1, y0, y1, x, 0.032, an), 'aluminio', nodo=nodo, hab=hab, dens=0.6, item=item)
    v = plano([x, y0 + an, z0 + an], [0, 0, z1 - z0 - 2 * an], [0, y1 - y0 - 2 * an, 0], n=[1, 0, 0])
    S.add(v, 'vidrio', nodo=nodo, hab=hab, ocluye=False, proxy='nulo', item=item)
    if manija:
        z, y, h = manija
        S.add(unir(caja(x + 0.016, x + 0.026, y - h / 2, y + h / 2, z - 0.012, z + 0.012, b=0.003),
                   tubo(suave([[x + 0.024, y - h * .3, z], [x + 0.055, y - h * .2, z], [x + 0.058, y + h * .2, z], [x + 0.024, y + h * .3, z]], 9), 0.006, 7)),
              'acero_osc', nodo=nodo, hab=hab, proxy='nulo', item=item)


def bastidor(S, x, js, y1, item, hab):
    """Marco fijo de un ventanal: rieles, jambas y parteluces delgados."""
    k = dict(b=.002, color=OSC)
    a, b = x - .07, x + .06
    ms = [caja(a, b, y1 - .045, y1, js[0], js[-1], **k), caja(a, b, .0, .014, js[0], js[-1], **k), caja(a, b, .014, y1 - .045, js[0], js[0] + .035, **k), caja(a, b, .014, y1 - .045, js[-1] - .035, js[-1], **k)]
    ms += [caja(x - .05, x + .035, .014, y1 - .045, z - .022, z + .022, **k) for z in js[1:-1]]
    S.add(unir(ms), 'aluminio', hab=hab, dens=.55, item=item)


def fijo(S, x, z0, z1, y1, item, hab):
    S.add(plano([x, .014, z0], [0, 0, z1 - z0], [0, y1 - .059, 0], n=[1, 0, 0]), 'vidrio', hab=hab, ocluye=False, proxy='nulo', item=item)


def ventanas(S):
    j = JUNTAS1
    # --- comedor
    it = S.item('ventana_comedor', 'Ventanal del comedor', 'Del piso al cielo raso, 7,6 m de vidrio corridos entre la sala y el comedor. Las hojas de los extremos también corren.', 'comedor')
    bastidor(S, -.10, j, HV, it, 'sala')
    a = S.desliza('vent_com_n', 'Hoja norte del ventanal', (0, 0, 1.40), 'comedor')
    b = S.desliza('vent_com_s', 'Hoja sur del ventanal', (0, 0, -1.40), 'sala', cfg=2)
    hoja(S, a, j[0] + .03, j[1] + .022, .016, HV - .045, -.128, it, 'sala', an=.04, manija=(j[1] - .002, 1.05, .24))
    fijo(S, -.10, j[1] + .02, j[2] - .02, HV, it, 'sala')
    fijo(S, -.10, j[3] + .02, j[4] - .02, HV, it, 'sala')
    hoja(S, b, j[4] - .022, j[5] - .03, .016, HV - .045, -.128, it, 'sala', an=.04, manija=(j[4] + .002, 1.05, .24))
    # --- puerta corrediza
    it = S.item('puerta_balcon', 'Puerta corrediza a la terraza', 'Vidrio de piso a 2,76 m con marco negro delgado. Está abierta, como en la imagen.', 'sala')
    c = S.desliza('puerta_balcon', 'Puerta corrediza a la terraza', (0, 0, 1.40), 'sala', ini=1.0)
    hoja(S, c, j[2] - .022, j[3] + .022, .016, HV - .045, -.070, it, 'sala', an=.045, manija=(j[2] + .002, 1.05, .30))
    # --- habitación
    it = S.item('ventana_hab', 'Ventanal de la habitación', 'De piso a techo, 4,2 m de ancho. Las hojas corren y afuera hay un vidrio de seguridad.', 'habitacion')
    j = JUNTAS2
    bastidor(S, -2.10, j, HV, it, 'hab')
    a = S.desliza('vent_hab_n', 'Hoja norte del ventanal', (0, 0, 1.28), 'habitacion')
    b = S.desliza('vent_hab_s', 'Hoja sur del ventanal', (0, 0, -1.28), 'habitacion', cfg=2)
    hoja(S, a, j[0] + .03, j[1] + .022, .016, HV - .045, -2.072, it, 'hab', an=.04, manija=(j[1] - .002, 1.05, .24))
    fijo(S, -2.10, j[1] + .02, j[2] - .02, HV, it, 'hab')
    hoja(S, b, j[2] - .022, j[3] - .03, .016, HV - .045, -2.128, it, 'hab', an=.04, manija=(j[2] + .002, 1.05, .24))
    S.add(caja(-2.332, -2.320, .03, 1.05, 8.06, 12.44, b=.001), 'vidrio_baranda', hab='balcon', ocluye=False, proxy='nulo', item=it)
    S.add(unir(caja(-2.345, -2.307, 1.045, 1.065, 8.04, 12.46, b=.004), caja(-2.35, -2.30, 0, .05, 8.04, 12.46, b=.003)), 'acero_osc', hab='ext', dens=.3, item=it)
    # --- baño
    it = S.item('ventana_bano', 'Ventanal del baño', 'Vidrio fijo de piso a techo frente a la tina.', 'bano')
    j = JUNTAS3
    bastidor(S, -2.10, j, F3[3], it, 'bano')
    for i in range(2):
        fijo(S, -2.10, j[i] + .02, j[i + 1] - .02, F3[3], it, 'bano')
    # --- baranda curva de la terraza
    it = S.item('baranda', 'Baranda de vidrio curva', 'Vidrio templado de 1,07 m de alto que sigue la curva de la terraza, con pasamanos delgado.', 'balcon')
    q = np.vstack([BORDE, [[-2.30, 7.795]]])
    d = np.gradient(q, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1) / np.hypot(d[:, 0], d[:, 1])[:, None]
    q = q + n * np.where(n[:, :1] < 0, -1, 1) * .07
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    pt = lambda t: np.stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])], -1)
    P = 6
    for i in range(P):
        t = np.linspace(s[-1] * i / P + (.0 if i == 0 else .010), s[-1] * (i + 1) / P - (.0 if i == P - 1 else .010), 12)
        c = pt(t)
        g = np.zeros((12, 2, 3))
        g[:, :, 0], g[:, :, 2] = c[:, :1], c[:, 1:]
        g[:, 0, 1], g[:, 1, 1] = .035, 1.045
        S.add(rejilla(g, dos=True), 'vidrio_baranda', hab='balcon', ocluye=False, proxy='nulo', item=it)
    c = pt(np.linspace(0, s[-1], 72))
    riel = lambda y0, y1, e: _cinta(c, y0, y1, e)
    S.add(riel(1.043, 1.066, .040), 'acero_osc', hab='balcon', dens=.5, item=it)
    S.add(riel(.0, .045, .046), 'acero_osc', hab='balcon', dens=.5, item=it)
    # luz rasante en el riel de la baranda
    S.add(_cinta(c + _norm(c) * .026, .030, .036, .006), 'led_balcon', hab='balcon', proxy='nulo', ocluye=False, item=it)
    t = pt(np.linspace(.05, s[-1] - .05, 8)) + 0
    u = t + _norm(t) * .04
    for i in range(7):
        m = _norm(t)[i]
        S.luz('balcon', 'linea', (u[i][0], .034, u[i][1]), fin=(u[i + 1][0], .034, u[i + 1][1]), lm=70, mira=(m[0], .15, m[1]))


def _norm(c):
    d = np.gradient(c, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1) / np.hypot(d[:, 0], d[:, 1])[:, None]
    return n * np.where(n[:, :1] < 0, -1, 1)


def _cinta(c, y0, y1, e):
    """Perfil rectangular que sigue una curva en planta."""
    n = _norm(c) * e / 2
    a, b = c - n, c + n
    ms = []
    for p, q, nn in ((np.c_[a, a * 0 + y0], np.c_[a, a * 0 + y1], -_norm(c)), (np.c_[b, b * 0 + y0], np.c_[b, b * 0 + y1], _norm(c))):
        g = np.zeros((len(c), 2, 3))
        g[:, 0], g[:, 1] = p[:, [0, 2, 1]], q[:, [0, 2, 1]]
        m = rejilla(g)
        if (m.n[:, 0] * np.repeat(nn[:, 0], 2) + m.n[:, 2] * np.repeat(nn[:, 1], 2)).mean() < 0:
            m.n, m.f = -m.n, m.f[:, ::-1]
        ms.append(m)
    for y, s in ((y0, -1), (y1, 1)):
        g = np.zeros((len(c), 2, 3))
        g[:, 0, 0], g[:, 0, 2], g[:, 1, 0], g[:, 1, 2] = a[:, 0], a[:, 1], b[:, 0], b[:, 1]
        g[:, :, 1] = y
        m = rejilla(g)
        if m.n[:, 1].mean() * s < 0:
            m.n, m.f = -m.n, m.f[:, ::-1]
        ms.append(m)
    return unir(ms)


def vidrio_estudio(S):
    it = S.item('vidrio_estudio', 'Estudio de vidrio', 'Caja de vidrio con perfilería negra: aísla el ruido y deja pasar la luz y la vista.', 'estudio')
    k = dict(b=.002, color=OSC)
    x, z, h, e = 6.40, 4.60, CC, .020
    zs = [4.62, 5.68, 6.74, 7.80]
    xs = [6.42, 7.46]
    ms = [caja(x - e, x + e, 0, h, z - e, z + e, **k), caja(x - e, x + e, 0, .03, z + e, 7.80, **k), caja(x - e, x + e, h - .04, h, z + e, 7.80, **k),
          *[caja(x - e, x + e, .03, h - .04, q - .015, q + .015, **k) for q in zs[1:3]], caja(x - e, x + e, .03, h - .04, 7.775, 7.80, **k),
          caja(x + e, 7.46, 0, .03, z - e, z + e, **k), caja(x + e, 8.55, h - .04, h, z - e, z + e, **k), caja(7.445, 7.475, .0, h - .04, z - e, z + e, **k), caja(8.52, 8.55, 0, h - .04, z - e, z + e, **k),
          caja(x - .012, x + .012, 1.02, 1.045, z + e, 7.775, **k), caja(x + e, 7.445, 1.02, 1.045, z - .012, z + .012, **k)]
    S.add(unir(ms), 'aluminio', hab='estudio', dens=.5, item=it)
    for i in range(3):
        S.add(plano([x, .03, zs[i]], [0, 0, zs[i + 1] - zs[i]], [0, h - .07, 0], n=[-1, 0, 0]), 'vidrio', hab='estudio', ocluye=False, proxy='nulo', item=it)
    S.add(plano([xs[0], .03, z], [xs[1] - xs[0], 0, 0], [0, h - .07, 0], n=[0, 0, -1]), 'vidrio', hab='estudio', ocluye=False, proxy='nulo', item=it)
    it = S.item('puerta_estudio', 'Puerta de vidrio del estudio', 'Batiente, con marco negro y manija larga. Abre hacia adentro.', 'estudio')
    a, b, h1 = 7.478, 8.517, CC - .045
    nd = S.giro('puerta_estudio', 'Puerta del estudio', (b, 0, z), (0, 1, 0), 88, 'estudio', ini=1.0)
    S.add(unir(caja(a, b, .008, .05, z - .016, z + .016, **k), caja(a, b, h1 - .04, h1, z - .016, z + .016, **k), caja(a, a + .035, .05, h1 - .04, z - .016, z + .016, **k), caja(b - .035, b, .05, h1 - .04, z - .016, z + .016, **k), caja(a + .035, b - .035, 1.02, 1.045, z - .010, z + .010, **k)), 'aluminio', nodo=nd, hab='estudio', dens=.5, item=it)
    S.add(plano([a + .035, .05, z], [b - a - .07, 0, 0], [0, h1 - .09, 0], n=[0, 0, -1]), 'vidrio', nodo=nd, hab='estudio', ocluye=False, proxy='nulo', item=it)
    S.add(unir([tubo([[a + .06, .85, z + s * .016], [a + .06, .85, z + s * .05], [a + .06, 1.35, z + s * .05], [a + .06, 1.35, z + s * .016]], .008, 8) for s in (-1, 1)]), 'laton', nodo=nd, hab='estudio', proxy='nulo', item=it)


# ------------------------------------------------------------------ puertas
def manija(lado):
    """Manija de palanca; local: roseta en el origen, mira a +z; lado = dirección de la palanca (+1/-1)."""
    return unir(torno([(0, 0), (0.026, 0), (0.026, 0.006), (0.022, 0.009), (0.0, 0.009)], 18).girar('x', 90),
                tubo(suave([[0, 0, 0.008], [0, 0, 0.045], [lado * 0.02, 0, 0.055], [lado * 0.115, 0, 0.052]], 12), 0.0085, 9))


def puerta(S, id, nombre, item, hab, bis, dire, normal_, w, h, ang, ini=0.0, cfg=1, mat='laca', hab_g='sala', ycfg=0, veta=None, liso=False):
    """bis: bisagra (x,z) sobre la cara 'normal_'. dire: dirección de la hoja cerrada desde la bisagra."""
    from muebles_base import frente_marco
    n = np.array([normal_[0], 0, normal_[1]], float)
    d = np.array([dire[0], 0, dire[1]], float)
    o = np.array([bis[0], 0.008, bis[1]], float)
    t = 0.04
    nd = S.giro(id, nombre, o, (0, 1, 0), ang, hab, cfg=cfg, ini=ini)
    dent = [] if liso else [(0.11, 0.14, w - 0.11, h - 0.13)]
    R = np.stack([d, [0, 1, 0], n], 1)
    esp = np.linalg.det(R) < 0
    for cara in (0, 1):
        f, _ = frente_marco(w, h, 0.0, dent, 0.008, veta=veta)
        if cara == 0:
            Q = R
            of = o
        else:
            Q = np.stack([d, [0, 1, 0], -n], 1)
            of = o - n * t
        m = f.matriz(Q, of)
        if np.linalg.det(Q) < 0:
            m.f = m.f[:, ::-1]
        S.add(m, mat, nodo=nd, hab=hab_g, cfg=cfg if (cara == 0) == (ycfg == 0) and ini == 0 else ycfg if ini == 0 else 0, item=item, dens=0.8, uvo=(0, 0))
    c = caja(0, w, 0, h, -t, 0, b=0.0, sin='+z -z', veta=veta).matriz(R, o)
    if esp:
        c.f = c.f[:, ::-1]
    S.add(c, mat, nodo=nd, hab=hab_g, cfg=cfg if ini == 0 else 0, item=item, dens=0.5)
    for s in (1, -1):
        k = manija(-1).mover(w - 0.065, 1.02, 0)
        if s > 0:
            m = k.matriz(R, o)
            if esp:
                m.f = m.f[:, ::-1]
        else:
            Q = np.stack([d, [0, 1, 0], -n], 1)
            m = k.matriz(Q, o - n * t)
            if np.linalg.det(Q) < 0:
                m.f = m.f[:, ::-1]
        S.add(m, 'acero', nodo=nd, hab=hab_g, proxy='nulo', item=item)
    return nd


def marco_puerta(S, eje, c0, c1, a, b, h, item, hab, cajas=(True, True), an=0.065, es=0.014):
    """Marco (jambas y contramarcos) para un vano. eje='x': el muro está entre x=c0 y x=c1, vano en z de a a b."""
    def cj(p0, p1, y0, y1, q0, q1):
        o = '-y' if y0 == 0 else ''
        return caja(p0, p1, y0, y1, q0, q1, b=0.0025, sin=o) if eje == 'x' else caja(q0, q1, y0, y1, p0, p1, b=0.0025, sin=o)
    j = 0.018
    ms = [cj(c0, c1, 0, h, a, a + j), cj(c0, c1, 0, h, b - j, b), cj(c0, c1, h - j, h, a + j, b - j)]
    for k, (c, s) in enumerate(((c0, -1), (c1, 1))):
        if not cajas[k]:
            continue
        p0, p1 = (c - es, c) if s < 0 else (c, c + es)
        ms += [cj(p0, p1, 0, h + an - 0.01, a - an + 0.01, a + 0.01), cj(p0, p1, 0, h + an - 0.01, b - 0.01, b + an - 0.01),
               cj(p0, p1, h - 0.01, h + an - 0.01, a + 0.01, b - 0.01)]
    S.add(unir(ms), 'laca', hab=hab, item=item, dens=0.7)


def puertas(S):
    h = HP - .03
    it = S.item('puerta_hab', 'Puerta de la habitación', 'Hoja blanca alta con manija metálica. En la imagen está abierta.', 'habitacion')
    marco_puerta(S, 'x', 4.332, 4.472, *PH, HP, it, 'pasillo')
    puerta(S, 'puerta_hab', 'Puerta de la habitación', it, 'habitacion', (4.332, PH[0] + .02), (0, 1), (-1, 0), PH[1] - PH[0] - .04, h, -86, ini=0.9, hab_g='hab')
    it = S.item('puerta_bano', 'Puerta corrediza del baño', 'Hoja blanca que corre por fuera del muro sobre un riel negro; no quita espacio en el baño.', 'bano')
    marco_puerta(S, 'z', 12.50, 12.62, *PB, HP, it, 'hab', cajas=(False, True))
    from muebles_base import frente_marco
    nd = S.desliza('puerta_bano', 'Puerta corrediza del baño', (.765, 0, 0), 'bano', ini=1.0)
    w, a = .81, PB[0] - .02
    fr, re = frente_marco(w, HP + .02, .036, [(.10, .12, w - .10, HP - .10)], .008)
    M = Marco('N', (a + w, .010, 12.488))
    S.add(M.poner(unir(fr, re)), 'laca', nodo=nd, hab='hab', item=it, dens=.8, uvo=(0, 0))
    S.add(M.poner(unir(caja(w - .055, w - .035, .85, 1.25, .036, .046, b=.002, sin='-z'), *[caja(u - .02, u + .02, HP - .02, HP + .11, .036, .044, b=.002) for u in (.12, w - .12)], *[torno([(0, 0), (.035, 0), (.035, .016), (0, .016)], 22, quiebre=40).girar('x', 90).mover(u, HP + .105, .044) for u in (.12, w - .12)])), 'acero_osc', nodo=nd, hab='hab', item=it, proxy='nulo')
    S.add(caja(a - .06, a + w + .80, HP + .062, HP + .086, 12.470, 12.482, b=.002), 'acero_osc', hab='hab', item=it, proxy='nulo')
    it = S.item('puerta_lav', 'Puerta del cuarto de ropas', 'Hoja blanca con manija; detrás están la torre de lavado, el calentador y el tablero.', 'pasillo')
    marco_puerta(S, 'x', 5.65, 5.75, *PL, HP, it, 'pasillo')
    puerta(S, 'puerta_lav', 'Puerta del cuarto de ropas', it, 'pasillo', (5.65, PL[0] + .02), (0, 1), (-1, 0), PL[1] - PL[0] - .04, h, -96, hab_g='pasillo')
    it = S.item('puerta_social', 'Puerta del baño social', 'Hoja blanca al fondo del pasillo; abre hacia adentro.', 'pasillo')
    marco_puerta(S, 'z', 10.28, 10.40, *PS, HP, it, 'pasillo')
    puerta(S, 'puerta_social', 'Puerta del baño social', it, 'pasillo', (PS[0] + .02, 10.40), (1, 0), (0, 1), PS[1] - PS[0] - .04, h, -88, cfg=1, hab_g='social', ycfg=1)
    it = S.item('puerta_entrada', 'Puerta principal', 'Nogal con cerradura digital. Al abrirla se ve la bahía al fondo del apartamento.', 'entrada')
    marco_puerta(S, 'x', 10.40, 10.60, *PE, HP, it, 'entrada')
    nd = puerta(S, 'puerta_entrada', 'Puerta principal', it, 'entrada', (10.40, PE[0] + .02), (0, 1), (-1, 0), PE[1] - PE[0] - .04, h, -92, mat='nogal', hab_g='entrada', veta='y', liso=True)
    z = PE[1] - .02 - .065
    S.add(unir([caja(10.40 - .022, 10.40, 1.10, 1.32, z - .034, z + .034, b=.006), *[caja(10.40 - .0225, 10.40, .06 + .0, 2.24, PE[0] + .15 + i * .2, PE[0] + .154 + i * .2, b=0, sin='+x') for i in range(3)]]).color('#101012'), 'negro', nodo=nd, hab='entrada', proxy='nulo', item=it)


def guardaescobas(S, pisos):
    """Zócalo blanco siguiendo el borde de los pisos, sin tapar vanos ni muebles."""
    from shapely.geometry import Point, LineString
    h, e = 0.10, 0.012
    saltos = [  # rectángulos (x0,x1,z0,z1) donde no va
        (-.3, .02, -.1, 7.9), (4.40, 5.72, 7.70, 8.05), (4.3, 4.5, PH[0] - .07, PH[1] + .07), (5.6, 5.8, PL[0] - .07, PL[1] + .07), (PS[0] - .07, PS[1] + .07, 10.2, 10.45),
        (10.3, 10.7, PE[0] - .07, PE[1] + .07), (9.19, 10.38, 7.0, 7.3), (5.86, 10.5, -.1, .8), (9.7, 10.5, -.1, 3.70), (.34, 4.16, 7.7, 7.9), (6.40, 8.56, 7.7, 7.9), (6.3, 6.5, 4.5, 7.9), (6.3, 8.6, 4.5, 4.7),
        (-2.1, -1.9, 8.1, 12.4), (3.6, 4.4, 9.8, 12.6), (PB[0] - .07, PB[1] + .07, 12.4, 12.7), (-1.30, 1.70, 7.9, 8.1), (-1.90, 2.00, 12.4, 12.6),
    ]
    reg = unary_union([pisos[k] for k in ('sala', 'cocina', 'entrada', 'estudio', 'pasillo')])
    for hab, p in (('sala', reg), ('hab', pisos['hab'])):
        p = p.simplify(1e-6)
        for q in (list(p.geoms) if hasattr(p, 'geoms') else [p]):
            for an in [q.exterior] + list(q.interiors):
                c = np.array(an.coords)
                for a, b in zip(c[:-1], c[1:]):
                    d = b - a
                    L = np.hypot(*d)
                    if L < 0.03:
                        continue
                    d = d / L
                    nn = np.array([-d[1], d[0]])
                    md = (a + b) / 2
                    if not p.contains(Point(*(md + nn * 0.01))):
                        nn = -nn
                    ln = LineString([a, b]).difference(unary_union([shbox(r[0], r[2], r[1], r[3]) for r in saltos]))
                    for g in (ln.geoms if hasattr(ln, 'geoms') else [ln]):
                        if g.is_empty or g.length < 0.02:
                            continue
                        s, t = np.array(g.coords[0]), np.array(g.coords[-1])
                        q0 = np.minimum(np.minimum(s, t), np.minimum(s + nn * e, t + nn * e))
                        q1 = np.maximum(np.maximum(s, t), np.maximum(s + nn * e, t + nn * e))
                        m = (s + t) / 2
                        hb = hab if hab == 'hab' else 'pasillo' if m[1] > 7.9 else 'entrada' if m[0] > 8.6 else 'estudio' if m[0] > 6.4 and m[1] > 4.6 else 'sala'
                        S.add(caja(q0[0], q1[0], 0, h, q0[1], q1[1], b=0.003, sin='-y'), 'laca', hab=hb, dens=0.6, zona='muros')


def pasillo_edificio(S):
    """Corredor de la torre con el ascensor al frente, para que al abrir la puerta no se vea el vacío."""
    x0, x1, z0, z1, h = 10.60, 12.40, 2.3, 6.3, 2.6
    k = dict(hab='corredor', cfg=1, zona='corredor')
    S.add(plano([x0, 0, z0], [x1 - x0, 0, 0], [0, 0, z1 - z0], n=[0, 1, 0]), 'porcelanato', dens=0.4, **k)
    S.add(plano([x0, h, z0], [x1 - x0, 0, 0], [0, 0, z1 - z0], n=[0, -1, 0]), 'cielo', dens=0.2, **k)
    S.add(plano([x1, 0, z0], [0, 0, z1 - z0], [0, h, 0], n=[-1, 0, 0]), 'nogal', dens=0.4, **k)
    S.add(plano([x0, 0, z0], [x1 - x0, 0, 0], [0, h, 0], n=[0, 0, 1]), 'muro', dens=0.3, **k)
    S.add(plano([x0, 0, z1], [x1 - x0, 0, 0], [0, h, 0], n=[0, 0, -1]), 'muro', dens=0.3, **k)
    zc = 4.27
    S.add(unir(caja(x1 - .03, x1, 0, 2.24, zc - .60, zc - .52, b=.002, sin='+x -y'), caja(x1 - .03, x1, 0, 2.24, zc + .52, zc + .60, b=.002, sin='+x -y'), caja(x1 - .03, x1, 2.16, 2.24, zc - .52, zc + .52, b=.002, sin='+x')), 'laton', dens=.4, **k)
    S.add(unir(caja(x1 - .012, x1, 0, 2.16, zc - .52, zc - .002, b=.001, sin='+x -y'), caja(x1 - .012, x1, 0, 2.16, zc + .002, zc + .52, b=.001, sin='+x -y')), 'acero_mate', dens=.6, **k)
    S.add(unir(caja(x1 - .012, x1, 1.0, 1.16, zc + .74, zc + .82, b=.002, sin='+x'), torno([(0, 0), (.018, 0), (.016, .004), (0, .004)], 18, quiebre=40).girar('z', 90).mover(x1 - .012, 1.08, zc + .78)), 'acero', proxy='nulo', **k)
    S.add(torno([(0, 0), (0.09, 0), (0.09, 0.02), (0, 0.02)], 20).mover(11.4, h - 0.02, 4.27), 'led_corredor', proxy='nulo', hab='corredor', zona='corredor')
    S.luz('corredor', 'disco', (11.4, h - 0.03, 4.27), r=0.09, lm=900)


# ------------------------------------------------------------------ luces
A = ALTO
TECHO = {   # grupo: [(x, z, altura del cielo)]
    'sala': [(1.20, 3.35, CB), (2.95, 3.35, CB), (4.70, 3.35, CB), (5.62, 5.0, CB), (5.62, 6.6, CB), (.80, 7.52, CB), (3.60, 7.52, CB), (1.65, 4.75, A), (4.20, 4.75, A), (1.65, 6.15, A), (4.20, 6.15, A), (1.05, .38, CB), (4.35, .38, CB)],
    'cocina': [(6.55, 1.12, CC), (7.75, 1.12, CC), (8.95, 1.12, CC), (9.42, 2.0, CC), (9.42, 2.95, CC)],
    'entrada': [(9.55, 4.27, CC), (9.55, 5.45, CC), (9.55, 6.55, CC), (7.75, 4.05, CC), (6.15, 4.05, CC), (6.15, 5.6, CC), (6.15, 7.0, CC), (5.06, 8.75, CC), (5.06, 9.75, CC)],
    'estudio': [(7.05, 5.35, CC), (7.05, 6.85, CC), (8.05, 5.35, CC), (8.05, 6.85, CC)],
    'habitacion': [(-.55, 9.35, A), (1.05, 9.35, A), (-.55, 11.1, A), (1.05, 11.1, A), (2.45, 10.2, A), (3.42, 8.9, CB), (3.42, 10.7, CB), (3.42, 12.0, CB)],
    'bano': [(2.72, 13.15, CC), (2.72, 14.0, CC), (2.86, 14.98, CC), (.50, 13.3, CC), (.50, 14.75, CC), (-1.25, 13.2, CC), (-1.25, 14.9, CC)],
    'social': [(5.30, 11.05, CC), (5.30, 12.05, CC)],
    'servicio': [(6.30, 8.8, CC), (6.85, 9.6, CC), (9.80, 7.52, CC)],
}
LM = {'sala': 430, 'cocina': 620, 'entrada': 430, 'estudio': 400, 'habitacion': 380, 'bano': 520, 'social': 420, 'servicio': 480}
CASA = {'sala': 'sala', 'cocina': 'cocina', 'entrada': 'entrada', 'estudio': 'estudio', 'habitacion': 'habitacion', 'bano': 'bano', 'social': 'pasillo', 'servicio': 'pasillo'}


def cuarto_de(x, z):
    for k, rs in CUARTOS.items():
        for r in rs:
            if r[0] <= x <= r[1] and r[2] <= z <= r[3]:
                return k
    return 'sala'


def foco(S, g, x, y, z, it, hab, r=.036, cfg=0):
    """Foco LED empotrado, pequeño y con el bisel hundido para que no encandile."""
    S.add(unir(torno([(r + .001, y - .0005), (r + .011, y - .003), (r + .011, y)], 24), torno([(r, y - .001), (r * .8, y + .018)][::-1], 24)).mover(x, 0, z), 'plastico', hab=hab, proxy='nulo', item=it, ocluye=False, zona='cielo')
    d = torno([(r * .8, 0), (0.0, 0)], 20, y=y - .0008).mover(x, 0, z)
    d.n[:] = [0, -1, 0]
    k = normal_caras(d)[:, 1] > 0
    d.f[k] = d.f[k][:, ::-1]
    S.add(d, 'led_' + g, hab=hab, proxy='nulo', item=it, ocluye=False, zona='cielo')


def luces_techo(S):
    for g, ps in TECHO.items():
        it = S.item('luces_' + g, 'Luces de techo', 'Focos LED empotrados en el cielo raso. Se prenden y apagan con un clic, desde el interruptor o en el panel de luces.', CASA[g])
        for x, z, y in ps:
            foco(S, g, x, y, z, it, cuarto_de(x, z))
            S.luz(g, 'disco', (x, y - 0.012, z), r=0.036, lm=LM[g], haz=2.4)


TOMAS = []  # (tipo, x, y, z, mira) — también alimenta el plano eléctrico


def tomas(S):
    """Tomacorrientes, datos e interruptores."""
    B = 1.12
    L = [
        ('toma', .24, .32, 7.80, 'N'), ('toma', 4.30, .32, 7.80, 'N'), ('toma', .62, .32, 0.0, 'S'), ('toma', 4.95, .32, 0.0, 'S'), ('datos', 4.24, .32, 7.80, 'N'),
        ('gfci', 7.20, B, .020, 'S'), ('gfci', 8.42, B, .020, 'S'), ('gfci', 9.50, B, .020, 'S'), ('gfci', 10.378, B, 1.90, 'O'), ('gfci', 10.378, B, .85, 'O'),
        ('toma', 8.55, .32, 5.10, 'O'), ('datos', 8.55, .32, 5.22, 'O'), ('toma', 8.67, .32, 6.90, 'E'), ('toma', 10.40, .32, 5.60, 'O'),
        ('toma', -1.62, .62, 12.50, 'N'), ('toma', 2.02, .62, 12.50, 'N'), ('toma', 1.86, .32, 8.00, 'S'), ('toma', -1.52, .32, 8.00, 'S'), ('datos', 1.98, .32, 8.00, 'S'), ('toma', 4.472, .32, 9.85, 'E'),
        ('gfci', 3.60, B, 13.48, 'O'), ('gfci', -.72, B, 15.50, 'N'), ('gfci', 1.72, B, 15.50, 'N'), ('gfci', 6.20, B, 11.05, 'O'),
        ('toma', 7.60, 1.15, 8.22, 'O'), ('gfci', 7.60, 1.15, 9.98, 'O'), ('gfci', -.20, .45, 7.74, 'O'),
        ('inter', 10.40, 1.10, 4.86, 'O', 'entrada'), ('inter', 5.76, 1.10, 7.80, 'N', 'sala', 'sala_led'), ('inter', 4.38, 1.10, 7.80, 'N', 'tv_sala', 'pie'), ('inter', .16, 1.10, 7.80, 'N', 'balcon'),
        ('inter', 5.82, 1.10, 0.0, 'S', 'comedor'), ('inter', 9.78, 1.10, 3.00, 'O', 'cocina', 'cocina_led', 'isla'), ('inter', 8.55, 1.10, 5.76, 'O', 'estudio'), ('inter', 4.332, 1.10, 9.40, 'O', 'habitacion', 'hab_led'),
        ('inter', -1.42, .82, 12.50, 'N', 'mesas'), ('inter', 1.86, .82, 12.50, 'N', 'mesas'), ('inter', 1.98, 1.36, 8.00, 'S', 'tv_hab'), ('inter', 2.98, 1.10, 12.62, 'S', 'bano', 'bano_led'),
        ('inter', 5.65, 1.10, 9.40, 'O', 'servicio'), ('inter', 5.58, 1.10, 10.28, 'N', 'social'), ('inter', 4.472, 1.10, 9.40, 'E', 'entrada'),
    ]
    for t, x, y, z, mira, *gr in L:
        f = Marco(mira, (x, y, z))
        m = [caja(-0.037, 0.037, -0.058, 0.058, 0, 0.006, b=0.002, sin='-z')]
        if t in ('toma', 'gfci'):
            m.append(caja(-0.0165, 0.0165, -0.034, 0.034, 0.005, 0.0078, b=0.001, sin='-z', color='#efefec'))
            for v in (-0.019, 0.019):
                for u, a in ((-0.0062, .0045), (0.0062, .0038)):
                    m.append(caja(u - 0.001, u + 0.001, v + .002 - a, v + .002 + a, 0.0075, 0.0081, b=0.0, sin='-z', color='#2b2b2b'))
                m.append(caja(-.0022, .0022, v - .0095, v - .0055, 0.0075, 0.0081, b=0.0, sin='-z', color='#2b2b2b'))
            if t == 'gfci':
                m += [caja(-.009, .009, -.0035, -.0005, .0076, .0090, b=.0003, sin='-z', color='#c9c9c6'), caja(-.009, .009, .0005, .0035, .0076, .0090, b=.0003, sin='-z', color='#3a3a3a')]
        elif t == 'datos':
            m += [caja(-.008, .008, v - .006, v + .006, .005, .0068, b=.0003, sin='-z', color='#2b2b2b') for v in (-.015, .015)]
        else:
            m.append(caja(-0.0165, 0.0165, -0.034, 0.034, 0.005, 0.0100, b=0.002, sin='-z', color='#f6f6f4'))
        h = cuarto_de(*(np.array([x, z]) + np.array(f.d(0, 0, 1))[[0, 2]] * .05))
        S.add(f.poner(unir(m)), 'plastico', hab=h, dens=0.6, ocluye=False, item=S.item(f'interruptor_{len(TOMAS)}', 'Interruptor de luz', 'Con un clic prende o apaga las luces de este espacio.', '') if t == 'inter' else None, proxy='nulo' if t == 'datos' else None)
        TOMAS.append(dict(tipo=t, p=[x, y, z], mira=mira, **({'g': gr} if gr else {})))

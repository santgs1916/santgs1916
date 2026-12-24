"""Obra: muros, pisos, ventanas, puertas, guardaescobas, luces de techo. Medidas sacadas de la imagen."""
from escena import *

# (x0, x1, z0, z1[, y0, y1])
SOL = [
    (-2.66, 6.37, -0.20, 0.00), (-2.66, -1.64, -0.53, -0.20), (-2.66, -0.20, 0.00, 0.10),
    (6.22, 6.37, -0.20, 5.13), (4.89, 6.37, 4.93, 5.13), (4.89, 5.10, 4.85, 6.21), (3.76, 5.10, 6.01, 6.21),
    (3.76, 4.556, 6.21, 6.58), (4.135, 4.556, 6.58, 9.49), (-2.66, 4.556, 9.10, 9.30), (3.76, 4.556, 9.30, 9.49),
    (-2.66, -2.15, 8.79, 9.30), (-2.15, -1.94, 6.37, 9.10), (-2.66, -1.49, 5.60, 6.37), (-2.66, -2.15, 6.37, 6.49),
    (-1.49, -0.20, 5.60, 5.90), (-0.20, 0.738, 5.36, 5.90), (0.738, 2.64, 5.36, 5.46), (-0.20, 0.00, 0.00, 5.36),
    (2.50, 2.64, 5.46, 9.10), (1.84, 2.50, 6.47, 6.57), (1.84, 1.95, 6.57, 9.10, 2.25, ALTO), (2.64, 4.135, 6.47, 6.58),
    (3.76, 3.86, 4.85, 6.01), (3.76, 4.89, 4.85, 5.03), (4.91, 4.99, 4.24, 4.93), (4.89, 4.91, 4.85, 4.93),
    (4.91, 6.22, 4.24, 4.36), (3.74, 4.55, 2.63, 3.06), (5.60, 6.22, 2.96, 3.04),
]
V1 = (0.30, 2.45, 0.50, 2.25)       # ventana comedor (z0,z1,y0,y1)
PC = (3.20, 5.34, 0.00, 2.25)       # puerta corrediza balcón
V2 = (6.45, 8.80, 0.78, 2.30)       # ventana habitación
HP = 2.07
HUE = [
    (-0.20, 0.0, *V1[:2], *V1[2:]), (-0.20, 0.0, *PC[:2], *PC[2:]), (-2.15, -1.94, *V2[:2], *V2[2:]),
    (2.50, 2.64, 5.52, 6.32, 0, HP), (2.70, 3.46, 6.47, 6.58, 0, HP), (3.76, 3.86, 5.06, 5.90, 0, HP),
    (6.22, 6.37, 3.11, 4.05, 0, HP), (5.08, 6.13, 4.24, 4.36, 0, 2.12),
]
CUARTOS = {   # en orden de prioridad: los clósets van antes que la sala
    'lav': [(3.86, 4.89, 5.03, 6.01), (3.76, 3.86, 5.06, 5.90)],
    'abrigos': [(4.99, 6.22, 4.36, 4.93), (5.08, 6.13, 4.24, 4.36)],
    'cocina': [(3.70, 6.22, 0.0, 3.06)],
    'sala': [(0.0, 6.22, 0.0, 5.36), (2.64, 3.76, 5.36, 6.47), (-0.20, 0.0, *V1[:2]), (-0.20, 0.0, *PC[:2]), (2.50, 2.64, 5.52, 6.32),
             (6.22, 6.37, 3.11, 4.05)],
    'hab': [(-1.49, 1.84, 5.90, 9.10), (-1.94, -1.49, 6.37, 9.10), (0.738, 2.50, 5.46, 6.47), (-2.15, -1.94, *V2[:2]), (1.84, 1.95, 6.57, 9.10)],
    'closet': [(1.95, 2.50, 6.57, 9.10)],
    'bano': [(2.64, 4.135, 6.58, 9.10), (2.70, 3.46, 6.47, 6.58)],
    'balcon': [(-2.66, -0.20, 0.10, 5.60)],
}
MARCO_OSC = '#2b2a29'


def dibujar(S):
    sol = [(b[0], b[1], b[4] if len(b) > 4 else 0.0, b[5] if len(b) > 4 else ALTO, b[2], b[3]) for b in SOL]
    hue = [(b[0], b[1], b[4], b[5], b[2], b[3]) for b in HUE]
    caras, pisos, cielos = muros(sol, hue, CUARTOS)
    for cu, eje, sg, c, p in caras:
        m = cara_poligono(p, eje, c, sg)
        if cu == 'corte':
            S.add(m, 'corte', hab='muros', dens=0.05, uvo=(0, 0))
        elif cu == 'ext':
            S.add(m, 'fachada', hab='ext', dens=0.25, uvo=(0, 0))
        elif cu == 'balcon':
            S.add(m, 'fachada', hab='balcon', dens=0.6, uvo=(0, 0), zona='muros')
        elif cu == 'bano':
            S.add(m, 'azulejo', hab='bano', dens=1.0, uvo=(0, 0), zona='muros')
        else:
            oc = cu in ('closet', 'abrigos')
            S.add(m, 'muro', hab=cu, dens=0.55 if oc else 1.0, uvo=(0, 0), cfg=1 if oc or cu == 'lav' else 0, zona='muros')
    mp = {'sala': 'madera', 'cocina': 'madera', 'lav': 'madera', 'abrigos': 'madera', 'hab': 'alfombra', 'closet': 'alfombra',
          'bano': 'baldosa', 'balcon': 'piedra'}
    # la madera va en una sola pieza continua
    mad = unary_union([pisos[k] for k in ('sala', 'cocina', 'lav', 'abrigos')])
    for p in (mad.geoms if hasattr(mad, 'geoms') else [mad]):
        S.add(cara_poligono(p, 1, 0.0, 1), 'madera', hab='sala', uvo=(0, 0), dens=1.25, zona='piso')
    for k in ('hab', 'closet', 'bano', 'balcon'):
        p = pisos[k]
        for q in (p.geoms if hasattr(p, 'geoms') else [p]):
            S.add(cara_poligono(q, 1, 0.0, 1), mp[k], hab=k, uvo=(0, 0), dens=1.1 if k != 'closet' else 0.6, cfg=1 if k == 'closet' else 0, zona='piso')
    for k, p in cielos.items():
        if k == 'balcon':
            continue
        for q in (p.geoms if hasattr(p, 'geoms') else [p]):
            S.add(cara_poligono(q, 1, ALTO, -1), 'cielo', hab=k, uvo=(0, 0), dens=0.7, cfg=1 if k in ('closet', 'abrigos', 'lav') else 0, zona='cielo')
    # losa de base (para la vista de maqueta)
    base = unary_union([shbox(b[0], b[2], b[1], b[3]) for b in SOL] + [shbox(r[0], r[2], r[1], r[3]) for rs in CUARTOS.values() for r in rs])
    base = Polygon(base.exterior).simplify(1e-6)
    S.add(losa(base, -0.26, -0.004, 0.004), 'fachada', hab='ext', dens=0.12, uvo=(0, 0), ocluye=False, zona='losa')
    S.contorno = np.array(base.exterior.coords)

    # plano de trabajo a 80 cm: mide los lux de cada cuarto
    for k in ('sala', 'cocina', 'hab', 'bano', 'lav', 'balcon'):
        p = pisos[k]
        for q in (p.geoms if hasattr(p, 'geoms') else [p]):
            S.add(cara_poligono(q, 1, 0.80, 1), 'lux', hab=k, uvo=(0, 0), dens=0.13, ocluye=False, zona='lux')

    ventanas(S)
    puertas(S)
    guardaescobas(S, pisos)
    pasillo_edificio(S)
    luces_techo(S)
    tomas(S)


def marco_vent(z0, z1, y0, y1, x, prof, an, col=MARCO_OSC):
    """Marco rectangular en el plano x (perfil an de ancho, prof de fondo)."""
    a, b = x - prof / 2, x + prof / 2
    k = dict(b=0.002, color=col)
    return unir(caja(a, b, y0, y0 + an, z0, z1, **k), caja(a, b, y1 - an, y1, z0, z1, **k),
                caja(a, b, y0 + an, y1 - an, z0, z0 + an, **k), caja(a, b, y0 + an, y1 - an, z1 - an, z1, **k))


def hoja(S, nodo, z0, z1, y0, y1, x, item, hab, an=0.045, manija=None):
    S.add(marco_vent(z0, z1, y0, y1, x, 0.032, an), 'aluminio', nodo=nodo, hab=hab, dens=0.7, item=item)
    v = plano([x, y0 + an, z0 + an], [0, 0, z1 - z0 - 2 * an], [0, y1 - y0 - 2 * an, 0], n=[1, 0, 0])
    S.add(v, 'vidrio', nodo=nodo, hab=hab, ocluye=False, proxy='nulo', item=item)
    if manija:
        z, y, h = manija
        S.add(unir(caja(x + 0.016, x + 0.026, y - h / 2, y + h / 2, z - 0.012, z + 0.012, b=0.003),
                   tubo(suave([[x + 0.024, y - h * .3, z], [x + 0.055, y - h * .2, z], [x + 0.058, y + h * .2, z], [x + 0.024, y + h * .3, z]], 9), 0.006, 7)),
              'acero', nodo=nodo, hab=hab, proxy='nulo', item=item)


def ventanas(S):
    # --- comedor
    it = S.item('ventana_comedor', 'Ventana del comedor', 'Corrediza de dos hojas, marco oscuro y repisa blanca. 2,15 × 1,75 m.', 'comedor')
    z0, z1, y0, y1 = V1
    S.add(marco_vent(z0, z1, y0, y1, -0.105, 0.09, 0.035), 'aluminio', hab='sala', dens=0.7, item=it)
    S.add(caja(-0.06, 0.022, y0 - 0.028, y0 + 0.004, z0 - 0.03, z1 + 0.03, b=0.004), 'laca', hab='sala', item=it)
    zm = (z0 + z1) / 2
    a = S.desliza('vent_com_n', 'Hoja norte de la ventana', (0, 0, zm - z0 - 0.07), 'comedor')
    b = S.desliza('vent_com_s', 'Hoja sur de la ventana', (0, 0, -(zm - z0 - 0.07)), 'comedor', cfg=2)
    hoja(S, a, z0 + 0.03, zm + 0.025, y0 + 0.03, y1 - 0.03, -0.086, it, 'sala', manija=(zm, 1.25, 0.16))
    hoja(S, b, zm - 0.025, z1 - 0.03, y0 + 0.03, y1 - 0.03, -0.124, it, 'sala')
    # --- puerta corrediza
    it = S.item('puerta_balcon', 'Puerta corrediza al balcón', 'Vidrio de piso a 2,25 m con marco oscuro. En la imagen está medio abierta.', 'sala')
    z0, z1, y0, y1 = PC
    k = dict(b=0.002, color=MARCO_OSC)
    S.add(unir(caja(-0.15, -0.05, y1 - 0.04, y1, z0, z1, **k), caja(-0.15, -0.05, 0, y1 - 0.04, z0, z0 + 0.035, **k),
               caja(-0.15, -0.05, 0, y1 - 0.04, z1 - 0.035, z1, **k), caja(-0.17, -0.03, 0, 0.018, z0 + 0.035, z1 - 0.035, **k)),
          'aluminio', hab='sala', dens=0.7, item=it)
    zm = (z0 + z1) / 2
    hoja(S, None, z0 + 0.03, zm + 0.03, 0.02, y1 - 0.035, -0.122, it, 'sala', an=0.06)
    c = S.desliza('puerta_balcon', 'Puerta corrediza al balcón', (0, 0, -(zm - z0 - 0.10)), 'sala', ini=1.0)
    hoja(S, c, zm - 0.03, z1 - 0.03, 0.02, y1 - 0.035, -0.080, it, 'sala', an=0.06, manija=(z1 - 0.06, 1.05, 0.26))
    # --- habitación
    it = S.item('ventana_hab', 'Ventana de la habitación', 'Dos hojas corredizas con marco oscuro. 2,35 × 1,50 m.', 'habitacion')
    z0, z1, y0, y1 = V2
    S.add(marco_vent(z0, z1, y0, y1, -2.085, 0.09, 0.035), 'aluminio', hab='hab', dens=0.7, item=it)
    S.add(caja(-2.04, -1.918, y0 - 0.028, y0 + 0.004, z0 - 0.03, z1 + 0.03, b=0.004), 'laca', hab='hab', item=it)
    zm = 7.72
    a = S.desliza('vent_hab_n', 'Hoja norte de la ventana', (0, 0, 1.02), 'habitacion')
    b = S.desliza('vent_hab_s', 'Hoja sur de la ventana', (0, 0, -1.02), 'habitacion', cfg=2)
    hoja(S, a, z0 + 0.03, zm + 0.025, y0 + 0.03, y1 - 0.03, -2.066, it, 'hab', manija=(zm, 1.45, 0.16))
    hoja(S, b, zm - 0.025, z1 - 0.03, y0 + 0.03, y1 - 0.03, -2.104, it, 'hab')
    # --- baranda del balcón
    it = S.item('baranda', 'Baranda de vidrio', 'Vidrio templado de 1 m de alto con pasamanos delgado.', 'balcon')
    zs = [0.10, 1.475, 2.85, 4.225, 5.60]
    for i in range(4):
        a0, a1 = zs[i] + (0.0 if i == 0 else 0.012), zs[i + 1] - (0.0 if i == 3 else 0.012)
        S.add(caja(-2.626, -2.614, 0.03, 0.985, a0, a1, b=0.001), 'vidrio_baranda', hab='balcon', ocluye=False, proxy='nulo', item=it)
    S.add(unir(caja(-2.64, -2.60, 0.98, 1.005, 0.10, 5.60, b=0.005), caja(-2.645, -2.595, 0.0, 0.05, 0.10, 5.60, b=0.003)),
          'acero_mate', hab='balcon', dens=0.6, item=it)


# ------------------------------------------------------------------ puertas
def manija(lado):
    """Manija de palanca; local: roseta en el origen, mira a +z; lado = dirección de la palanca (+1/-1)."""
    return unir(torno([(0, 0), (0.026, 0), (0.026, 0.006), (0.022, 0.009), (0.0, 0.009)], 18).girar('x', 90),
                tubo(suave([[0, 0, 0.008], [0, 0, 0.045], [lado * 0.02, 0, 0.055], [lado * 0.115, 0, 0.052]], 12), 0.0085, 9))


def puerta(S, id, nombre, item, hab, bis, dire, normal_, w, h, ang, ini=0.0, cfg=1, mat='laca', hab_g='sala', ycfg=0):
    """bis: bisagra (x,z) sobre la cara 'normal_'. dire: dirección de la hoja cerrada desde la bisagra."""
    from muebles_base import frente_marco
    n = np.array([normal_[0], 0, normal_[1]], float)
    d = np.array([dire[0], 0, dire[1]], float)
    o = np.array([bis[0], 0.008, bis[1]], float)
    t = 0.04
    nd = S.giro(id, nombre, o, (0, 1, 0), ang, hab, cfg=cfg, ini=ini)
    dent = [(0.11, 0.14, w - 0.11, 0.86), (0.11, 1.0, w - 0.11, h - 0.13)]
    R = np.stack([d, [0, 1, 0], n], 1)
    esp = np.linalg.det(R) < 0
    for cara in (0, 1):
        f, _ = frente_marco(w, h, 0.0, dent, 0.008)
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
    c = caja(0, w, 0, h, -t, 0, b=0.0, sin='+z -z').matriz(R, o)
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
        return caja(p0, p1, y0, y1, q0, q1, b=0.0025, sin='-y') if eje == 'x' else caja(q0, q1, y0, y1, p0, p1, b=0.0025, sin='-y')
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
    # habitación: abre hacia la habitación; en la imagen está abierta ~78°
    it = S.item('puerta_hab', 'Puerta de la habitación', 'Hoja blanca de 76 cm con manija metálica. En la imagen está abierta.', 'habitacion')
    marco_puerta(S, 'x', 2.50, 2.64, 5.52, 6.32, HP, it, 'sala', cajas=(True, True))
    puerta(S, 'puerta_hab', 'Puerta de la habitación', it, 'habitacion', (2.50, 5.54), (0, 1), (-1, 0), 0.755, 2.035, -86, ini=0.9, hab_g='hab')
    # baño
    it = S.item('puerta_bano', 'Puerta del baño', 'Hoja blanca de 72 cm que abre hacia adentro.', 'bano')
    marco_puerta(S, 'z', 6.47, 6.58, 2.70, 3.46, HP, it, 'sala')
    puerta(S, 'puerta_bano', 'Puerta del baño', it, 'bano', (2.72, 6.58), (1, 0), (0, 1), 0.715, 2.035, -88, ini=0.92, hab_g='bano')
    # clóset de ropas (lavandería): abre hacia el pasillo
    it = S.item('puerta_lav', 'Puerta del clóset de ropas', 'Hoja blanca con manija; detrás está la torre de lavado.', 'pasillo')
    marco_puerta(S, 'x', 3.76, 3.86, 5.06, 5.90, HP, it, 'sala', cajas=(True, False))
    puerta(S, 'puerta_lav', 'Puerta del clóset de ropas', it, 'pasillo', (3.76, 5.08), (0, 1), (-1, 0), 0.795, 2.035, -100, hab_g='sala')
    # entrada: abre hacia adentro, bisagra al norte
    it = S.item('puerta_entrada', 'Puerta principal', 'Blanca, con tableros y manija. Marco de 1,04 m.', 'entrada')
    marco_puerta(S, 'x', 6.22, 6.37, 3.11, 4.05, HP, it, 'sala')
    puerta(S, 'puerta_entrada', 'Puerta principal', it, 'entrada', (6.22, 3.13), (0, 1), (-1, 0), 0.895, 2.035, -92, hab_g='sala')


def guardaescobas(S, pisos):
    """Zócalo blanco siguiendo el borde de los pisos, sin tapar vanos ni muebles."""
    h, e = 0.08, 0.012
    saltos = [  # rectángulos (x0,x1,z0,z1) donde no va
        (-0.3, 0.02, PC[0] - .07, PC[1] + .1), (2.45, 2.70, 5.45, 6.39), (2.63, 3.53, 6.4, 6.65), (3.7, 3.9, 4.99, 5.97),
        (6.15, 6.4, 3.04, 4.12), (5.0, 6.2, 4.2, 4.4), (3.66, 6.4, -0.1, 0.8), (5.55, 6.4, -0.1, 3.1), (3.70, 4.6, 1.4, 2.66),
        (1.78, 2.6, 6.55, 9.2), (3.72, 4.95, 4.22, 4.9), (4.9, 5.05, 4.2, 4.95),
    ]
    reg = unary_union([pisos['sala'], pisos['cocina']])
    zon = [('sala', reg), ('hab', pisos['hab'])]
    for hab, p in zon:
        p = p.simplify(1e-6)
        polis = list(p.geoms) if hasattr(p, 'geoms') else [p]
        for q in polis:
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
                    from shapely.geometry import Point, LineString
                    if not p.contains(Point(*(md + nn * 0.01))):
                        nn = -nn
                    ln = LineString([a, b]).difference(unary_union([shbox(r[0], r[2], r[1], r[3]) for r in saltos]))
                    for g in (ln.geoms if hasattr(ln, 'geoms') else [ln]):
                        if g.is_empty or g.length < 0.02:
                            continue
                        s, t = np.array(g.coords[0]), np.array(g.coords[-1])
                        q0 = np.minimum(np.minimum(s, t), np.minimum(s + nn * e, t + nn * e))
                        q1 = np.maximum(np.maximum(s, t), np.maximum(s + nn * e, t + nn * e))
                        S.add(caja(q0[0], q1[0], 0, h, q0[1], q1[1], b=0.003, sin='-y'), 'laca', hab=hab, dens=0.6, zona='muros')


def pasillo_edificio(S):
    """Pedacito del corredor común para que al abrir la puerta no se vea el vacío."""
    x0, x1, z0, z1, h = 6.37, 7.75, 2.2, 4.9, 2.4
    S.add(plano([x0, 0, z0], [x1 - x0, 0, 0], [0, 0, z1 - z0], n=[0, 1, 0]), 'baldosa', hab='corredor', dens=0.35, cfg=1, zona='corredor')
    S.add(plano([x0, h, z0], [x1 - x0, 0, 0], [0, 0, z1 - z0], n=[0, -1, 0]), 'cielo', hab='corredor', dens=0.2, cfg=1, zona='corredor')
    S.add(plano([x1, 0, z0], [0, 0, z1 - z0], [0, h, 0], n=[-1, 0, 0]), 'muro', hab='corredor', dens=0.35, cfg=1, zona='corredor')
    S.add(plano([x0, 0, z0], [x1 - x0, 0, 0], [0, h, 0], n=[0, 0, 1]), 'muro', hab='corredor', dens=0.3, cfg=1, zona='corredor')
    S.add(plano([x0, 0, z1], [x1 - x0, 0, 0], [0, h, 0], n=[0, 0, -1]), 'muro', hab='corredor', dens=0.3, cfg=1, zona='corredor')
    S.add(torno([(0, 0), (0.09, 0), (0.09, 0.02), (0, 0.02)], 20).mover(7.05, h - 0.02, 3.55), 'led_corredor', hab='corredor', proxy='nulo', zona='corredor')
    S.luz('corredor', 'disco', (7.05, h - 0.03, 3.55), r=0.09, lm=900)


# ------------------------------------------------------------------ luces
TECHO = {
    'sala': [(0.85, 0.75), (2.95, 0.75), (0.85, 2.05), (2.95, 2.05), (0.85, 3.85), (2.60, 3.85), (0.85, 4.95), (2.60, 4.95)],
    'cocina': [(4.55, 1.05), (5.10, 1.75), (5.10, 2.60), (4.10, 2.05)],
    'entrada': [(5.55, 3.62), (4.30, 3.75), (3.20, 5.80)],
    'habitacion': [(-0.95, 6.75), (0.75, 6.75), (-0.95, 8.35), (0.75, 8.35)],
    'bano': [(3.40, 7.05), (3.40, 7.95), (3.40, 8.78)],
    'servicio': [(4.05, 5.52), (5.60, 4.55)],
}
LM = {'sala': 520, 'cocina': 620, 'entrada': 560, 'habitacion': 460, 'bano': 620, 'servicio': 420}


def luces_techo(S):
    for g, ps in TECHO.items():
        it = S.item('luces_' + g, 'Luces de techo', 'Focos LED redondos empotrados (no se ven en la imagen; los agregué para la noche y el plano eléctrico).', {
            'sala': 'sala', 'cocina': 'cocina', 'entrada': 'entrada', 'habitacion': 'habitacion', 'bano': 'bano', 'servicio': 'pasillo'}[g])
        for x, z in ps:
            h = {'sala': 'sala', 'cocina': 'cocina', 'entrada': 'sala', 'habitacion': 'hab', 'bano': 'bano', 'servicio': 'lav' if x < 4.5 else 'abrigos'}[g]
            S.add(torno([(0.044, ALTO - 0.001), (0.058, ALTO - 0.004), (0.058, ALTO)][::-1], 24).mover(x, 0, z), 'plastico', hab=h, proxy='nulo', item=it, ocluye=False, zona='cielo')
            d = torno([(0.045, 0), (0.0, 0)], 24, y=ALTO - 0.0015).mover(x, 0, z)
            d.n[:] = [0, -1, 0]
            k = normal_caras(d)[:, 1] > 0
            d.f[k] = d.f[k][:, ::-1]
            S.add(d, 'led_' + g, hab=h, proxy='nulo', item=it, ocluye=False, zona='cielo')
            S.luz(g, 'disco', (x, ALTO - 0.01, z), r=0.045, lm=LM[g], haz=2.0)


TOMAS = []  # (tipo, x, y, z, mira) — también alimenta el plano eléctrico


def tomas(S):
    """Tomacorrientes e interruptores."""
    L = [
        ('toma', 1.90, 0.32, 5.36, 'N'), ('toma', 0.35, 0.32, 5.36, 'N'), ('toma', 0.0, 0.32, 2.85, 'E'), ('toma', 2.62, 0.32, 0.0, 'S'),
        ('toma', 4.20, 1.12, 0.022, 'S'), ('toma', 5.35, 1.12, 0.022, 'S'), ('toma', 6.198, 1.12, 1.90, 'O'), ('toma', 6.198, 1.12, 0.85, 'O'),
        ('toma', 4.55, 0.95, 4.85, 'N'), ('toma', -1.48, 0.62, 9.10, 'N'), ('toma', 0.98, 0.62, 9.10, 'N'), ('toma', 1.35, 0.32, 9.10, 'N'),
        ('toma', 4.135, 1.12, 7.44, 'O'), ('toma', 4.89, 1.75, 5.18, 'O'), ('toma', -0.20, 0.45, 2.85, 'O'),
        ('inter', 2.64, 1.10, 6.41, 'E'), ('inter', 6.22, 1.10, 4.17, 'O'), ('inter', 0.0, 1.10, 3.05, 'E'), ('inter', 3.74, 1.10, 2.85, 'O'),
        ('inter', 2.38, 1.10, 6.47, 'N'), ('inter', 3.60, 1.10, 6.47, 'N'), ('inter', 3.76, 1.10, 4.97, 'O'),
    ]
    for t, x, y, z, mira in L:
        f = Marco(mira, (x, y, z))
        m = [caja(-0.04, 0.04, -0.058, 0.058, 0, 0.007, b=0.002, sin='-z')]
        if t == 'toma':
            m.append(caja(-0.026, 0.026, -0.04, 0.04, 0.006, 0.009, b=0.001, sin='-z', color='#e9e9e6'))
            for v in (-0.02, 0.02):
                for u in (-0.007, 0.007):
                    m.append(caja(u - 0.0014, u + 0.0014, v - 0.005, v + 0.005, 0.008, 0.0094, b=0.0, sin='-z', color='#333333'))
        else:
            m.append(caja(-0.02, 0.02, -0.034, 0.034, 0.006, 0.0115, b=0.002, sin='-z', color='#f4f4f2'))
        h = 'cocina' if x > 4.0 and z < 3 else 'bano' if z > 6.6 and x > 2.7 else 'hab' if z > 5.46 and x < 2.5 else 'lav' if x > 4.8 and z > 5 else 'balcon' if x < 0 and z < 5.6 else 'sala'
        S.add(f.poner(unir(m)), 'plastico', hab=h, dens=0.6, ocluye=False)
        TOMAS.append(dict(tipo=t, p=[x, y, z], mira=mira))

"""Tabla de materiales: la usan el cálculo de luz (albedo medio) y el visor (todo lo demás)."""
import os
from functools import lru_cache
import numpy as np
from PIL import Image

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'tex')

# col: color base · tex: imagen · esc: metros que cubre la imagen (u, v) · nor: relieve · nf: fuerza del relieve
# rug: rugosidad · met: metal · esp: brillo especular (1 = normal) · vr: cuánto cambia la rugosidad con el color
M = {
    'corte': dict(col='#dde4e8', rug=.95, esp=.3),
    'fachada': dict(col='#e8e3d9', nor='fachada_n', esc=(.7, .7), nf=.7, rug=.95, esp=.4),
    'muro': dict(col='#e7e0d6', nor='muro_n', esc=(.6, .6), nf=.8, rug=.86, esp=.7),
    'cielo': dict(col='#f4f2ed', nor='muro_n', esc=(.6, .6), nf=.8, rug=.92, esp=.5),
    'madera': dict(tex='madera', nor='madera_n', esc=(1.52, 2.40), nf=1.0, rug=.36, vr=.5),
    'alfombra': dict(tex='alfombra', nor='alfombra_n', esc=(.5, .5), nf=1.0, rug=1.0, esp=.15),
    'baldosa': dict(tex='baldosa', nor='baldosa_n', esc=(1.2, 1.2), nf=.8, rug=.27),
    'azulejo': dict(tex='azulejo', nor='azulejo_n', esc=(1.2, 1.2), nf=.7, rug=.16),
    'piedra': dict(tex='piedra', nor='piedra_n', esc=(1.8, 1.8), nf=.8, rug=.58),
    'aluminio': dict(col='#ffffff', rug=.42),
    'laca': dict(col='#f2eee6', rug=.34),
    'melamina': dict(col='#ece8e1', rug=.5),
    'plastico': dict(col='#f7f6f3', rug=.33),
    'granito': dict(tex='granito', esc=(1.6, 1.6), rug=.17, vr=.3),
    'negro': dict(col='#18181a', rug=.22),
    'loza': dict(col='#f8f7f4', rug=.10),
    'mate': dict(col='#ffffff', rug=.68),
    'esmalte': dict(col='#f2f3f3', rug=.18),
    'hierro': dict(col='#29292b', rug=.55),
    'rejilla': dict(col='#8d8f91', rug=.5, met=.8),
    'roble': dict(tex='roble', esc=(.8, .2), rug=.5),
    'cuerina': dict(col='#efe9de', rug=.45),
    'hoja': dict(col='#ffffff', rug=.48, hoja=1),
    'acero': dict(col='#d2d3d4', rug=.15, met=1),
    'acero_mate': dict(col='#c4c5c7', rug=.33, met=1),
    'acero_osc': dict(col='#55524f', rug=.34, met=.85),
    'acero_int': dict(col='#b9bbbd', rug=.4, met=.6),
    'wengue': dict(tex='wengue', esc=(1.6, .8), rug=.40, vr=.3),
    'caoba': dict(tex='caoba', esc=(1.6, .8), rug=.28, vr=.3),
    'fresno': dict(tex='fresno', esc=(1.6, .8), rug=.42, vr=.3),
    'tela': dict(tex='tela', nor='tela_n', esc=(.24, .24), nf=1.0, rug=.95, esp=.35),
    'lino': dict(col='#ffffff', nor='lino_n', esc=(.24, .24), nf=1.0, rug=.95, esp=.35),
    'lona': dict(col='#ffffff', nor='lino_n', esc=(.24, .24), nf=1.0, rug=.9, esp=.4),
    'toalla': dict(col='#ffffff', nor='toalla_n', esc=(.16, .16), nf=1.0, rug=1.0, esp=.2),
    'toalla_lisa': dict(col='#ffffff', nor='toalla_n', esc=(.16, .16), nf=1.0, rug=1.0, esp=.2),
    'ratan': dict(tex='ratan', nor='ratan_n', esc=(.13, .13), nf=1.0, rug=.6),
    'gris': dict(col='#4a4948', rug=.36),
    'felino': dict(tex='felino', esc=(.6, .9), rug=1.0, esp=.2),
    'arte1': dict(tex='arte1', esc=(1, 1), rug=.22, unico=1),
    'arte2': dict(tex='arte2', esc=(1, 1), rug=.22, unico=1),
    'arte3': dict(tex='arte3', esc=(1, 1), rug=.22, unico=1),
    'revista': dict(tex='revista', esc=(1, 1), rug=.3, unico=1),
    'pantalla': dict(tex='pantalla', esc=(1, 1), rug=.06, unico=1),
    'espejo': dict(col='#ffffff', rug=0, met=1),
    'vidrio': dict(col='#eef6f3', rug=.02),
    'vidrio_baranda': dict(col='#e3f1ec', rug=.02),
    'vidrio_mesa': dict(col='#e0f0ea', rug=.02),
    'vidrio_ducha': dict(col='#ecf6f3', rug=.02),
    'vidrio_obj': dict(col='#f4faf8', rug=.03),
    'lux': dict(col='#000000', rug=1),
}
for g in ('sala', 'cocina', 'entrada', 'habitacion', 'mesas', 'bano', 'servicio', 'balcon', 'corredor'):
    M['led_' + g] = dict(col='#f6f3ec', rug=.5, luz=g)

GRUPOS = ['sala', 'cocina', 'entrada', 'habitacion', 'mesas', 'bano', 'servicio', 'balcon', 'corredor']


def lin(c):
    c = np.asarray(c, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def hexlin(h):
    return lin([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


@lru_cache(None)
def albedo(mat):
    """Reflectancia media lineal del material (sin el tinte por vértice)."""
    m = M[mat]
    a = hexlin(m.get('col', '#ffffff'))
    if 'tex' in m:
        t = np.asarray(Image.open(os.path.join(TEX, m['tex'] + '.jpg')).convert('RGB').reduce(2)) / 255
        a = a * lin(t).reshape(-1, 3).mean(0)
    if m.get('met', 0) > .5:
        a = a * .55
    return tuple(np.minimum(a, .86))

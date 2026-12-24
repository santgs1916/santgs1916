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
    'madera': dict(tex='madera', nor='madera_n', esc=(3.60, 2.40), nf=1.0, rug=.34, vr=.5),
    'alfombra': dict(tex='alfombra', nor='alfombra_n', esc=(.5, .5), nf=1.0, rug=1.0, esp=.15),
    'marmol': dict(tex='marmol', esc=(2.4, 2.4), rug=.12, vr=.2),
    'marmol_osc': dict(tex='marmol_osc', esc=(1.8, 1.8), rug=.12, vr=.2),
    'marmol_muro': dict(tex='marmol_muro', nor='marmol_muro_n', esc=(2.4, 2.4), nf=.8, rug=.15, vr=.2),
    'marmol_piso': dict(tex='marmol_piso', nor='marmol_piso_n', esc=(2.4, 2.4), nf=.8, rug=.17, vr=.2),
    'porcelanato': dict(tex='porcelanato', nor='porcelanato_n', esc=(2.4, 2.4), nf=.8, rug=.20, vr=.2),
    'mosaico': dict(tex='mosaico', nor='mosaico_n', esc=(.30, .30), nf=.9, rug=.35),
    'travertino': dict(tex='travertino', esc=(1.0, 1.0), rug=.42, vr=.2),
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
    'esmalte_osc': dict(col='#ffffff', rug=.10),
    'hierro': dict(col='#29292b', rug=.55),
    'rejilla': dict(col='#8d8f91', rug=.5, met=.8),
    'roble': dict(tex='roble', esc=(.8, .2), rug=.5),
    'cuerina': dict(col='#efe9de', rug=.45),
    'hoja': dict(col='#ffffff', rug=.48, hoja=1),
    'acero': dict(col='#d2d3d4', rug=.15, met=1),
    'acero_mate': dict(col='#c4c5c7', rug=.33, met=1),
    'acero_osc': dict(col='#55524f', rug=.34, met=.85),
    'acero_int': dict(col='#b9bbbd', rug=.4, met=.6),
    'laton': dict(col='#c8a262', rug=.24, met=1),
    'nogal': dict(tex='nogal', esc=(1.6, 1.2), rug=.38, vr=.3),
    'teca': dict(tex='teca', esc=(1.6, .6), rug=.55, vr=.3),
    'wengue': dict(tex='wengue', esc=(1.6, .8), rug=.40, vr=.3),
    'caoba': dict(tex='caoba', esc=(1.6, .8), rug=.28, vr=.3),
    'fresno': dict(tex='fresno', esc=(1.6, .8), rug=.42, vr=.3),
    'tela': dict(tex='tela', nor='tela_n', esc=(.24, .24), nf=1.0, rug=.95, esp=.35),
    'lino': dict(col='#ffffff', nor='lino_n', esc=(.24, .24), nf=1.0, rug=.95, esp=.35),
    'lona': dict(col='#ffffff', nor='lino_n', esc=(.24, .24), nf=1.0, rug=.9, esp=.4),
    'toalla': dict(col='#ffffff', nor='toalla_n', esc=(.16, .16), nf=1.0, rug=1.0, esp=.2),
    'toalla_lisa': dict(col='#ffffff', nor='toalla_n', esc=(.16, .16), nf=1.0, rug=1.0, esp=.2),
    'boucle': dict(tex='boucle', nor='boucle_n', esc=(.17, .17), nf=1.0, rug=1.0, esp=.2),
    'cuero': dict(col='#ffffff', nor='cuero_n', esc=(.20, .20), nf=1.0, rug=.46),
    'velo': dict(col='#f7f4ee', nor='lino_n', esc=(.24, .24), nf=.7, rug=1.0, esp=.1),
    'sisal': dict(tex='sisal', nor='sisal_n', esc=(.10, .10), nf=1.0, rug=.95, esp=.2),
    'tapete_sala': dict(tex='tapete_sala', nor='alfombra_n', esc=(1, 1), nf=.7, nesc=(.5, .5), rug=1.0, esp=.15, unico=1),
    'tapete_ent': dict(tex='tapete_ent', nor='alfombra_n', esc=(1, 1), nf=.6, nesc=(.5, .5), rug=1.0, esp=.15, unico=1),
    'ratan': dict(tex='ratan', nor='ratan_n', esc=(.13, .13), nf=1.0, rug=.6),
    'gris': dict(col='#4a4948', rug=.36),
    'felino': dict(tex='felino', esc=(.6, .9), rug=1.0, esp=.2),
    'arte1': dict(tex='arte1', esc=(1, 1), rug=.22, unico=1),
    'arte2': dict(tex='arte2', esc=(1, 1), rug=.22, unico=1),
    'arte3': dict(tex='arte3', esc=(1, 1), rug=.22, unico=1),
    'arte4': dict(tex='arte4', esc=(1, 1), rug=.22, unico=1),
    'revista': dict(tex='revista', esc=(1, 1), rug=.3, unico=1),
    'pantalla': dict(col='#060607', rug=.06, unico=1, tele='estudio'),
    'pantalla_sala': dict(col='#060607', rug=.05, unico=1, tele='sala'),
    'pantalla_hab': dict(col='#060607', rug=.05, unico=1, tele='hab'),
    'pantalla_pc': dict(col='#060607', rug=.08, unico=1, tele='pc'),
    'espejo': dict(col='#ffffff', rug=0, met=1),
    'espejo_ent': dict(col='#ffffff', rug=0, met=1),
    'espejo_toc': dict(col='#ffffff', rug=0, met=1),
    'espejo_soc': dict(col='#ffffff', rug=0, met=1),
    'vidrio': dict(col='#eef6f3', rug=.02),
    'vidrio_baranda': dict(col='#e3f1ec', rug=.02),
    'vidrio_mesa': dict(col='#e0f0ea', rug=.02),
    'vidrio_ducha': dict(col='#ecf6f3', rug=.02),
    'vidrio_obj': dict(col='#f4faf8', rug=.03),
    'lux': dict(col='#000000', rug=1),
}
GRUPOS = ['sala', 'sala_led', 'tv_sala', 'cine_sala', 'pie', 'comedor', 'cocina', 'cocina_led', 'isla', 'entrada', 'estudio', 'habitacion', 'hab_led', 'mesas', 'tv_hab', 'cine_hab', 'bano', 'bano_led', 'social', 'servicio', 'balcon', 'corredor']
MANCHAS = ['sala_led', 'tv_sala', 'tv_hab', 'hab_led', 'bano_led', 'cocina_led', 'balcon']     # tiras escondidas: su mancha se muestrea aparte
for g in GRUPOS:
    M['led_' + g] = dict(col='#f6f3ec', rug=.5, luz=g)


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

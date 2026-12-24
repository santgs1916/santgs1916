"""Gato bengalí: cuerpo largo y musculoso, cabeza pequeña con pómulos altos, orejas cortas de punta redonda y cola gruesa."""
import numpy as np
from figura import *

IRIS = [.10, .22, .03]
OJO = dict(c=(.2605, .3455, .0232), r=.0137, giro=(24, 5))
TC = [(-.222, .234, 0), (-.268, .227, 0), (-.314, .220, 0), (-.360, .214, 0), (-.406, .209, 0), (-.452, .206, 0), (-.496, .205, 0)]   # vértebras de la cola
HUESOS = {   # nombre: (padre, dónde nace en la postura de modelado)
  'pelvis': (None, (-.150, .227, 0)), 'lomo': ('pelvis', (-.085, .230, 0)), 'espalda': ('lomo', (-.010, .226, 0)), 'pecho': ('espalda', (.062, .226, 0)),
  'cuello': ('pecho', (.118, .238, 0)), 'nuca': ('cuello', (.154, .268, 0)), 'cabeza': ('nuca', (.188, .298, 0)), 'boca': ('cabeza', (.226, .283, 0)),
  'oreja': ('cabeza', (.196, .341, .034)), 'cola': ('pelvis', TC[0]), 'cola2': ('cola', TC[1]), 'cola3': ('cola2', TC[2]), 'cola4': ('cola3', TC[3]), 'cola5': ('cola4', TC[4]), 'cola6': ('cola5', TC[5]),
  'brazo': ('pecho', (.134, .184, .048)), 'antebrazo': ('brazo', (.092, .141, .057)), 'mano': ('antebrazo', (.108, .042, .052)), 'dedos': ('mano', (.125, .0140, .053)),
  'muslo': ('pelvis', (-.164, .212, .037)), 'pierna': ('muslo', (-.114, .140, .057)), 'pie': ('pierna', (-.208, .085, .051)), 'garra': ('pie', (-.184, .0136, .052)) }
PARES = ['oreja', 'brazo', 'antebrazo', 'mano', 'dedos', 'muslo', 'pierna', 'pie', 'garra']

def pata(F, h, c, ancho, largo, alto, hueso2):
    x, y, z = c; F.une(h, Elipse((x - largo * .20, y + alto * .20, z), (largo * .62, alto * .60, ancho * .76)), .009, True)
    for dz, dx, r in [(-.60, -.12, .84), (-.21, .08, 1.), (.21, .08, 1.), (.60, -.14, .84)]:
        F.une(hueso2, Elipse((x + largo * (.36 + dx), y - alto * .06, z + ancho * dz), (largo * .34 * r, alto * .50 * r, ancho * .275 * r), rot(0, -dz * 14, 0)), .0034, True)
    for dz in (-.41, 0, .41): F.quita(Linea([(x + largo * .24, y + alto * .46, z + ancho * dz), (x + largo * (.62 - abs(dz) * .3), y + alto * .05, z + ancho * dz * 1.05), (x + largo * (.60 - abs(dz) * .3), y - alto * .5, z + ancho * dz * 1.05)], .0007), .0030, True)

CUERPO, CABEZA = np.array([0, -.016, 0]), np.array([-.022, -.030, 0])

def modela(h=.0013):
    F = Figura((-.515, -.004, -.112), (.305, .418, .112), h); U = F.une
    # tronco largo y atlético
    F.o = CUERPO; U('pecho', Elipse((.058, .212, 0), (.118, .067, .061)), .025); U('pecho', Elipse((.136, .210, 0), (.052, .054, .053)), .03); U('pecho', Elipse((.092, .243, .028), (.060, .042, .024), rot(rz=-20, rx=10)), .030, True)
    U('espalda', Elipse((-.012, .213, 0), (.100, .062, .058)), .035); U('lomo', Elipse((-.090, .220, 0), (.095, .049, .052)), .035); U('lomo', Elipse((-.095, .248, 0), (.110, .028, .038)), .035)
    U('pelvis', Elipse((-.168, .234, 0), (.066, .050, .050)), .035); U('pelvis', Elipse((-.182, .222, .030), (.046, .052, .030)), .025, True)
    # brazo
    U('brazo', Elipse((.110, .206, .047), (.044, .054, .025), rot(rz=-28)), .022, True); U('brazo', Cono((.136, .198, .048), (.094, .158, .056), .0300, .0235), .020, True)
    F.o = np.zeros(3); U('antebrazo', Cono((.092, .140, .057), (.108, .046, .052), .0225, .0156), .013, True); U('antebrazo', Elipse((.097, .116, .058), (.0200, .030, .0180)), .012, True)
    U('mano', Cono((.108, .042, .052), (.116, .022, .053), .0155, .0150), .008, True); pata(F, 'mano', (.125, .0140, .053), .0232, .0320, .0232, 'dedos')
    # pata de atrás, larga y fuerte
    F.o = CUERPO; U('muslo', Cono((-.166, .228, .037), (-.118, .162, .056), .048, .029), .028, True); U('muslo', Elipse((-.160, .192, .047), (.046, .056, .029), rot(rz=26)), .024, True)
    F.o = np.zeros(3); U('pierna', Cono((-.114, .140, .057), (-.200, .088, .051), .0275, .0142), .016, True); U('pierna', Elipse((-.146, .121, .056), (.033, .020, .0175), rot(rz=31)), .014, True)
    U('pie', Cono((-.208, .085, .051), (-.194, .024, .052), .0142, .0132), .009, True); U('pie', Elipse((-.216, .088, .051), (.0070, .0095, .0072)), .009, True); pata(F, 'pie', (-.180, .0136, .052), .0218, .0320, .0220, 'garra')
    # cola gruesa de punta redonda
    F.o = CUERPO; T = [np.array(p) - CUERPO for p in TC]; r = [.0235, .0195, .0180, .0170, .0162, .0152, .0128]
    for i, k in enumerate(('cola', 'cola2', 'cola3', 'cola4', 'cola5', 'cola6')): U(k, Cono(T[i], T[i + 1], r[i], r[i + 1]), .024 if i == 0 else .008)
    # cuello corto y fuerte
    U('cuello', Cono((.112, .240, 0), (.158, .284, 0), .053, .046), .035); U('nuca', Cono((.150, .278, 0), (.192, .312, 0), .046, .041), .03); U('cuello', Elipse((.148, .246, 0), (.038, .042, .040)), .03)
    # cabeza en cuña redondeada, pómulos altos, hocico corto y lleno
    F.o = CABEZA; H = 'cabeza'
    U(H, Elipse((.2270, .3450, 0), (.0440, .0385, .0440)), .018); U(H, Elipse((.2430, .3560, 0), (.0300, .0265, .0345)), .016); U(H, Elipse((.2370, .3300, .0290), (.0290, .0260, .0225)), .016, True)
    U(H, Cono((.2540, .3590, 0), (.2870, .3405, 0), .0190, .0092), .012); U(H, Elipse((.2680, .3275, 0), (.0225, .0170, .0225)), .012)
    U(H, Elipse((.2820, .3255, .0100), (.0135, .0110, .0120), rot(rx=8)), .0050, True); U('boca', Elipse((.2740, .3110, 0), (.0140, .0085, .0125)), .006); U('boca', Elipse((.2500, .3125, 0), (.0260, .0130, .0200)), .012)
    # boca y trufa
    F.quita(Linea(curva([(.2965, .3175, 0), (.2940, .3148, .0065), (.2865, .3125, .0145), (.2740, .3140, .0220)]), .0006), .0018, True); F.pliega([(.2965, .3300, 0), (.2968, .3165, 0)], .0024, .0017)
    U(H, Bloque((.2925, .3370, 0), (.0056, .0050, .0076), rot(rz=-16), 2.4), .0024); F.quita(Elipse((.2978, .3354, .0040), (.0028, .0015, .0022), rot(rx=30)), .0008, True)
    # ojos grandes almendrados
    c = np.array(OJO['c']); r = OJO['r']; a, b = np.radians(OJO['giro']); w = np.array([np.cos(b) * np.cos(a), np.sin(b), np.cos(b) * np.sin(a)]); u = np.cross([0, 1, 0], w); u /= np.linalg.norm(u); v = np.cross(w, u)
    q = np.radians(-15); u, v = u * np.cos(q) + v * np.sin(q), v * np.cos(q) - u * np.sin(q)   # la abertura sube hacia afuera
    F.quita(Elipse(c + w * .013, (.0165, .0140, .0175)), .010, True); U(H, Elipse(c - w * .0010, (r + .0016,) * 3), .0050, True)
    def abre(x, y, z):
        p = [x - c[0], y - c[1], z - c[2]]; U_ = sum(p[i] * u[i] for i in range(3)); V_ = sum(p[i] * v[i] for i in range(3)); W_ = sum(p[i] * w[i] for i in range(3)); t = np.clip(np.abs(U_) / .0128, 0, 1.3); return np.maximum(np.abs(V_ + .0006) - .0092 * np.maximum(0, 1 - t ** 2.0) ** .74, .0035 - W_)
    F.corta(abre, c - .020, c + .020, .0009, True)
    # orejas: base ancha, punta redonda, bien separadas
    R = rot(rx=20, ry=-26, rz=8); o = np.array([.2180, .3870, .0365]); f = R @ np.array([1., 0, 0]); up = R @ np.array([0, 1., 0])
    U('oreja', Elipse(o + up * .006, (.0076, .0285, .0158), R), .008, True); U('oreja', Elipse(o - up * .006, (.0095, .0225, .0215), R), .009, True); U('oreja', Elipse(o - up * .014, (.0130, .0160, .0240), R), .010, True)
    F.quita(Elipse(o + f * .0088 + up * .005, (.0088, .0228, .0110), R), .0030, True); F.quita(Elipse(o + f * .0108 - up * .008, (.0108, .0180, .0158), R), .0040, True)
    F.ojo = (c + CABEZA, r, u, v, w); return F

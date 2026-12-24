"""Bulldog francés: 30 cm a la cruz, cabeza ancha y cuadrada, orejas de murciélago, pecho profundo y lomo un poco arqueado."""
import numpy as np
from figura import *

OJO = dict(c=(.2985, .3690, .0445), r=.0150, giro=(26, 4))   # centro, radio, (hacia afuera, hacia arriba) en grados
HUESOS = {   # nombre: (padre, dónde nace en la postura de modelado)
  'pelvis': (None, (-.150, .225, 0)), 'lomo': ('pelvis', (-.085, .230, 0)), 'espalda': ('lomo', (-.010, .228, 0)), 'pecho': ('espalda', (.060, .225, 0)),
  'cuello': ('pecho', (.118, .245, 0)), 'nuca': ('cuello', (.158, .284, 0)), 'cabeza': ('nuca', (.196, .318, 0)), 'boca': ('cabeza', (.235, .284, 0)),
  'oreja': ('cabeza', (.199, .388, .056)), 'cola': ('pelvis', (-.226, .242, 0)),
  'brazo': ('pecho', (.136, .182, .088)), 'antebrazo': ('brazo', (.092, .124, .106)), 'mano': ('antebrazo', (.106, .046, .102)), 'dedos': ('mano', (.130, .0165, .104)),
  'muslo': ('pelvis', (-.164, .200, .058)), 'pierna': ('muslo', (-.120, .126, .083)), 'pie': ('pierna', (-.200, .075, .077)), 'garra': ('pie', (-.176, .0165, .078)) }
PARES = ['oreja', 'brazo', 'antebrazo', 'mano', 'dedos', 'muslo', 'pierna', 'pie', 'garra']

def pata(F, h, c, ancho, largo, alto, abre=0, hueso2=None):   # pie redondo con cuatro dedos
    x, y, z = c; F.unas = getattr(F, 'unas', [])
    F.une(h, Elipse((x - largo * .25, y + alto * .22, z), (largo * .62, alto * .62, ancho * .74)), .012, True)
    for i, (dz, dx, r) in enumerate([(-.62, -.10, .86), (-.215, .10, 1.), (.215, .10, 1.), (.62, -.12, .86)]):
        a = np.radians(abre + dz * 16); q = (x + largo * (.34 + dx), y + alto * -.10, z + ancho * dz * .98); F.une(hueso2 or h, Elipse(q, (largo * .36 * r, alto * .54 * r, ancho * .27 * r), rot(0, -np.degrees(a), 0)), .0045, True); F.unas.append((hueso2, np.array(q) + [np.cos(a) * largo * .30 * r, alto * .02, np.sin(a) * largo * .30 * r], np.array([np.cos(a), -.55, np.sin(a)])))
    for dz in (-.42, 0, .42): F.quita(Linea([(x + largo * .20, y + alto * .52, z + ancho * dz), (x + largo * (.60 - abs(dz) * .3), y + alto * .1, z + ancho * dz * 1.05), (x + largo * (.62 - abs(dz) * .3), y - alto * .5, z + ancho * dz * 1.05)], .0011), .0040, True)

CUERPO, CABEZA = np.array([.0, -.020, 0]), np.array([-.030, -.034, 0])

def modela(h=.0016):
    F = Figura((-.285, -.004, -.150), (.335, .490, .150), h); U = F.une
    # tronco: pecho ancho y hondo, cintura apenas recogida, lomo arqueado
    F.o = CUERPO; U('pecho', Elipse((.060, .216, 0), (.124, .088, .102)), .03); U('pecho', Elipse((.140, .196, 0), (.066, .072, .090)), .035)
    U('pecho', Elipse((.088, .266, 0), (.098, .044, .074)), .04); U('espalda', Elipse((-.010, .222, 0), (.100, .083, .094)), .04)
    U('lomo', Elipse((-.085, .228, 0), (.095, .071, .083)), .04); U('lomo', Elipse((-.092, .270, 0), (.105, .036, .060)), .045)
    U('pelvis', Elipse((-.168, .240, 0), (.070, .062, .080)), .04); U('pelvis', Elipse((-.182, .226, .050), (.052, .064, .046)), .03, True)
    # hombro y brazo
    U('pecho', Elipse((.108, .232, .074), (.062, .078, .040), rot(rz=-18)), .03, True); U('brazo', Cono((.138, .196, .088), (.096, .146, .104), .043, .034), .028, True)
    F.o = np.zeros(3); U('antebrazo', Cono((.092, .124, .106), (.106, .050, .102), .0325, .0235), .018, True); U('antebrazo', Elipse((.101, .102, .112), (.027, .034, .024)), .016, True)
    U('mano', Cono((.106, .046, .102), (.118, .024, .103), .0232, .0215), .012, True); pata(F, 'mano', (.130, .0165, .104), .0300, .0390, .0285, 6, 'dedos')
    # pata de atrás
    F.o = CUERPO; U('muslo', Cono((-.166, .220, .058), (-.122, .150, .080), .053, .035), .032, True); U('muslo', Elipse((-.162, .184, .072), (.050, .060, .038), rot(rz=24)), .028, True)
    F.o = np.zeros(3); U('pierna', Cono((-.120, .124, .084), (-.190, .078, .078), .0335, .0190), .020, True); U('pierna', Elipse((-.154, .102, .082), (.036, .024, .023), rot(rz=32)), .016, True)
    U('pie', Cono((-.198, .073, .077), (-.186, .027, .077), .0190, .0175), .012, True); U('pie', Elipse((-.208, .077, .077), (.011, .013, .011)), .010, True); pata(F, 'pie', (-.170, .0165, .078), .0285, .0380, .0275, 4, 'garra')
    # cola corta
    F.o = CUERPO; U('cola', Cono((-.226, .262, 0), (-.252, .250, 0), .020, .012), .022)
    # cuello grueso con papada
    U('cuello', Cono((.108, .258, 0), (.168, .316, 0), .086, .080), .045); U('cuello', Elipse((.158, .250, 0), (.050, .056, .066)), .035); U('nuca', Cono((.158, .306, 0), (.200, .340, 0), .078, .068), .035)
    # cráneo cuadrado y mejillas
    F.o = CABEZA; H = 'cabeza'
    U(H, Bloque((.240, .373, 0), (.062, .056, .077), rot(rz=-6), 2.8), .022); U(H, Elipse((.262, .402, .032), (.038, .022, .038)), .022, True); U(H, Elipse((.244, .340, .054), (.047, .046, .035)), .022, True)
    # hocico corto: belfos, trufa, mentón
    U(H, Elipse((.300, .338, 0), (.031, .031, .049)), .016); U(H, Elipse((.3120, .3260, .0280), (.0262, .0300, .0300), rot(rx=8)), .0085, True); U(H, Elipse((.2985, .3080, .0465), (.0240, .0262, .0185), rot(rx=14)), .012, True)
    U('boca', Elipse((.296, .2960, 0), (.0345, .0160, .0380)), .010); U('boca', Elipse((.3150, .3030, 0), (.0150, .0110, .0260)), .008); U('boca', Elipse((.258, .304, 0), (.044, .024, .050)), .02)
    # cejas: altas y suaves
    U(H, Elipse((.2930, .3965, .0390), (.0190, .0100, .0250), rot(rx=6)), .016, True)
    # rollo sobre la trufa, pliegue de la mejilla, surco de la frente
    F.pliega([(.3150, .3440, .0370), (.3190, .3600, .0290), (.3190, .3720, .0140), (.3180, .3745, 0)], -.0052, .0068, True)
    F.pliega([(.3230, .3520, .0275), (.3260, .3620, .0190), (.3260, .3665, .0070), (.3260, .3668, 0)], .0032, .0036, True)
    F.pliega([(.3100, .3520, .0450), (.3130, .3400, .0530), (.3060, .3200, .0620), (.2860, .3040, .0660)], .0034, .0050, True)
    F.pliega([(.3000, .3500, .0640), (.2980, .3330, .0700), (.2860, .3160, .0740)], -.0030, .0085, True)
    F.pliega([(.3060, .3960, 0), (.2970, .4090, 0), (.2800, .4220, 0), (.2560, .4290, 0)], .0040, .0090); F.pliega([(.3080, .3860, .0125), (.3020, .3990, .0150), (.2900, .4120, .0130)], .0022, .0040, True)
    # surco del centro, belfos
    F.pliega([(.3400, .3390, 0), (.3400, .3240, 0), (.3380, .3090, 0)], .0034, .0032)
    F.quita(Linea(curva([(.3400, .3110, 0), (.3370, .3065, .0140), (.3240, .3005, .0310), (.3040, .2910, .0440), (.2800, .2890, .0560)]), .0010), .0034, True)
    # trufa ancha con sus fosas
    U(H, Bloque((.3320, .3520, 0), (.0118, .0142, .0232), rot(rz=12), 2.5), .0030); F.quita(Elipse((.3436, .3510, .0112), (.0074, .0044, .0055), rot(rx=22)), .0018, True); F.quita(Linea([(.3426, .3468, .0148), (.3364, .3438, .0235)], .0016), .0022, True); F.pliega([(.3435, .3610, 0), (.3445, .3500, 0), (.3430, .3400, 0)], .0022, .0018)
    # ojos grandes y redondos: párpado con la abertura
    c = np.array(OJO['c']); r = OJO['r']; a, b = np.radians(OJO['giro']); w = np.array([np.cos(b) * np.cos(a), np.sin(b), np.cos(b) * np.sin(a)]); u = np.cross([0, 1, 0], w); u /= np.linalg.norm(u); v = np.cross(w, u)
    F.quita(Elipse(c + w * .013, (.0205, .0175, .0215)), .012, True); U(H, Elipse(c - w * .0008, (r + .0028,) * 3), .0070, True)
    def abre(x, y, z):
        p = [x - c[0], y - c[1], z - c[2]]; U_ = sum(p[i] * u[i] for i in range(3)); V_ = sum(p[i] * v[i] for i in range(3)); W_ = sum(p[i] * w[i] for i in range(3)); t = np.clip(np.abs(U_) / .0132, 0, 1.3); return np.maximum(np.abs(V_ - .0006) - .0112 * np.sqrt(np.maximum(0, 1 - t ** 2.2)), .0040 - W_)
    F.corta(abre, c - .022, c + .022, .0012, True)
    # orejas de murciélago: anchas abajo, punta redonda, cuenco hacia adelante
    R = rot(rx=13, ry=-14, rz=8); o = np.array([.2280, .4500, .0600]); f = R @ np.array([1., 0, 0]); up = R @ np.array([0, 1., 0])
    U('oreja', Elipse(o, (.0135, .0480, .0315), R), .014, True); U('oreja', Elipse(o - up * .024 + R @ np.array([0, 0, .001]), (.0165, .0300, .0355), R), .014, True)
    F.quita(Elipse(o + f * .0150 - up * .0010, (.0150, .0400, .0240), R), .0050, True); F.quita(Elipse(o + f * .0170 - up * .0260, (.0160, .0200, .0205), R), .0060, True)
    # rollos del cuello y del hombro
    F.o = np.zeros(3); F.pliega([(.150, .372, 0), (.140, .350, .050), (.156, .300, .084), (.196, .256, .062), (.206, .240, 0)], .0044, .0075, True); F.pliega([(.128, .352, 0), (.114, .322, .060), (.128, .270, .096)], -.0042, .012, True); F.pliega([(.112, .338, 0), (.094, .306, .062), (.108, .254, .100)], .0032, .0070, True)
    F.ojo = (c + CABEZA, r, u, v, w); return F

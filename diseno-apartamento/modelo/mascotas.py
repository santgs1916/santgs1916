"""Bulldog francés y gato bengalí para el visor: malla, pesos del esqueleto, pelaje, texturas, ojos, collar y bigotes.
Uso: python mascotas.py [bulldog] [bengali]   -> web/datos/mascotas_*.json y web/tex/{bulldog,bengali}*.jpg"""
import sys, os, json, base64, time, numpy as np
from scipy import ndimage as ND
from scipy.spatial import cKDTree
from PIL import Image
import fast_simplification as fs, xatlas
from figura import *
import bulldog, bengali

AQUI = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.join(AQUI, '..', 'web'); PREV = os.environ.get('PREV_MASCOTA')
sube = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); mez = lambda a, b, t: a + (b - a) * t
hexa = lambda h: (np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.) ** 2.2
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ------------------------------------------------------------------ ruido suave en 3D
class Ruido:
    def __init__(s, k): r = np.random.default_rng(k); s.t = r.random((64, 64, 64)).astype(np.float32)
    def __call__(s, p, e, oct=3):
        r = 0; a = .5; q = p * e
        for i in range(oct): r = r + a * ND.map_coordinates(s.t, ((q + 17.3 * i) % 64).T, order=1, mode='grid-wrap'); q = q * 2.03; a *= .5
        return r / (1 - .5 ** oct)

def lista_huesos(M):
    H = []; 
    for k, (pa, o) in M.HUESOS.items():
        par = k in M.PARES
        for s, suf in ([(1, '_d'), (-1, '_i')] if par else [(1, '')]): H.append((k + suf, (pa + suf if pa in M.PARES else pa) if pa else None, (o[0], o[1], o[2] * s)))
    return H

TRONCO = {'pelvis', 'lomo', 'espalda', 'pecho', 'cuello', 'nuca'}
def pesos(F, M, v, f, H):
    n = len(H); idx = {h[0]: i for i, h in enumerate(H)}; lado = np.where(v[:, 2] >= 0, 1, -1); q = v * np.stack([np.ones(len(v)), np.ones(len(v)), lado], 1); D = np.full((len(v), n), 9.)
    for hueso, fig, par, _, o in F.P:
        p = q - o; d = fig.d(p[:, 0], p[:, 1], p[:, 2])
        if hueso in M.PARES:
            for s, suf in ((1, '_d'), (-1, '_i')): m = lado == s; j = idx[hueso + suf]; D[m, j] = np.minimum(D[m, j], d[m])
        else: j = idx[hueso]; D[:, j] = np.minimum(D[:, j], d)
    top = D.argmin(1); tr = np.array([h[0] in TRONCO for h in H]); tau = np.where(tr[top], .016, .0055); W = np.exp(-(D - D.min(1, keepdims=True)) / tau[:, None]); W /= W.sum(1, keepdims=True)
    # se suaviza sobre la malla: mucho en el tronco, poco en dedos y orejas
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]]); from scipy.sparse import coo_matrix; A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v),) * 2).tocsr(); A.data[:] = 1; A = A.multiply(1 / np.maximum(np.asarray(A.sum(1)), 1)).tocsr()
    fuerte = (W[:, tr].sum(1))
    for i in range(26): k = (.6 if i < 5 else .6 * fuerte)[:, None] if i >= 5 else .45; W = W * (1 - k) + (A @ W) * k
    c, r = F.ojo[0], F.ojo[1]; cab = idx['cabeza']; d = np.linalg.norm(q - c, axis=1); t = sube(r + .012, r + .004, d)[:, None]; W = W * (1 - t); W[:, cab] += t[:, 0]
    # el hocico no se mezcla con el cuello
    W[W < .02] = 0; o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True); return o, w, W

def flujo(M, H, W, v, n, trufa):   # hacia dónde se peina el pelo
    d = np.zeros((len(H), 3))
    for i, (k, _, _) in enumerate(H):
        b = k.split('_')[0]; d[i] = (-1, -.30, 0) if b in TRONCO else (-1, 0, 0) if b.startswith('cola') else (-.15, -1, 0) if b in ('brazo', 'antebrazo', 'muslo', 'pierna', 'pie') else (.8, -.6, 0) if b in ('mano', 'dedos', 'garra') else (0, 0, 0)
    g = W @ d; i = [h[0] for h in H]; ca = W[:, i.index('cabeza')] + W[:, i.index('boca')]; g += ca[:, None] * unit(v - trufa + [0, .012, 0]); ore = W[:, [k for k, h in enumerate(i) if h.startswith('oreja')]].sum(1); g += ore[:, None] * np.array([-.1, 1, 0]); g -= n * (g * n).sum(1, keepdims=True); return unit(g)

def rasteriza(uv, f, N):   # por cada punto de la textura: triángulo y coordenadas dentro de él
    T = np.full((N, N), -1, np.int32); B = np.zeros((N, N, 2), np.float32); P = uv * N - .5
    for t, (a, b, c) in enumerate(f):
        A, Bb, C = P[a], P[b], P[c]; x0, y0 = np.floor(np.minimum(np.minimum(A, Bb), C) - .6).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(A, Bb), C) + .6).astype(int); x0 = max(x0, 0); y0 = max(y0, 0); x1 = min(x1, N - 1); y1 = min(y1, N - 1)
        d = (Bb[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (Bb[1] - A[1])
        if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
        X = np.arange(x0, x1 + 1); Y = np.arange(y0, y1 + 1)[:, None]; u = ((X - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (Y - A[1])) / d; w = ((Bb[0] - A[0]) * (Y - A[1]) - (X - A[0]) * (Bb[1] - A[1])) / d; e = .75 / max(np.sqrt(abs(d)), .7); m = (u >= -e) & (w >= -e) & (u + w <= 1 + e); s = T[y0:y1 + 1, x0:x1 + 1]; den = (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6); m &= (s < 0) | den; s[m] = t; r = B[y0:y1 + 1, x0:x1 + 1]; r[..., 0][m] = u[m]; r[..., 1][m] = w[m]
    return T, B

def cerca_piel(F, C, p, L):   # igual que «cerca», pero la línea se acuesta primero sobre la piel
    Q = np.array(curva(L, 6)) + C
    for _ in range(6): g = F_normal(F, Q); g[:, 2] *= np.where(Q[:, 2] < 5e-4, 0, 1); Q = Q - unit(g) * F.en(np.stack([Q[:, 0], Q[:, 1], np.abs(Q[:, 2])], 1))[:, None]
    q = p.copy(); q[:, 2] = np.abs(q[:, 2]); m = np.full(len(q), 9.); av = np.zeros(len(q)); S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; z = np.linalg.norm(q - Q.mean(0), axis=1) < S[-1] * .5 + .05; qz = q[z]; mz = m[z]; az = av[z]
    for i in range(len(Q) - 1): a = Q[i]; b = Q[i + 1] - a; t = np.clip(((qz - a) @ b) / max(b @ b, 1e-12), 0, 1); d = np.linalg.norm(qz - a - t[:, None] * b, axis=1); k = d < mz; mz[k] = d[k]; az[k] = (S[i] + t[k] * (S[i + 1] - S[i])) / S[-1]
    m[z] = mz; av[z] = az; return m, av
def cerca(p, L, par=True):   # distancia a una línea pintada (y avance 0..1)
    q = p.copy(); 
    if par: q[:, 2] = np.abs(q[:, 2])
    P = np.array(curva(L, 5)); m = np.full(len(q), 9.); av = np.zeros(len(q)); S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for i in range(len(P) - 1): a = P[i]; b = P[i + 1] - a; t = np.clip(((q - a) @ b) / (b @ b), 0, 1); d = np.linalg.norm(q - a - t[:, None] * b, axis=1); k = d < m; m[k] = d[k]; av[k] = (S[i] + t[k] * (S[i + 1] - S[i])) / S[-1]
    return m, av

# ------------------------------------------------------------------ pelajes (color lineal, largo del pelo, brillo)
def pelo_bulldog(p, n, g, w, F, R):
    q = p.copy(); q[:, 2] = np.abs(q[:, 2]); C = np.array([-.030, -.034, 0]); r1 = R(p, 38); r2 = R(p, 160, 2); cab = w['cabeza'] + w['boca'] + w['oreja']; ore = w['oreja']
    lomo = sube(.10, .85, n[:, 1]) * (1 - cab); vientre = sube(-.15, -.8, n[:, 1]); c = mez(hexa('#c39a6b'), hexa('#a87848'), (lomo * .75 * (.7 + .6 * r1))[:, None]); c = mez(c, hexa('#dcbf98'), (vientre * .8)[:, None]); pat = w['mano'] + w['dedos'] + w['garra'] + w['pie']; c = mez(c, hexa('#d3b186'), (pat * .6)[:, None])
    # pecho y puntas de los dedos blancos
    d = np.sqrt(((q[:, 0] - .190) / .062) ** 2 + ((q[:, 1] - .185) / .068) ** 2 + (q[:, 2] / .046) ** 2) + (r1 - .5) * .55; c = mez(c, hexa('#efe5d6'), (sube(1.08, .84, d) * .95)[:, None]); de = w['dedos'] + w['garra']; c = mez(c, hexa('#e9dccb'), (sube(.55, .95, de + (r1 - .5) * .5) * .75)[:, None])
    # máscara oscura: hocico, contorno de ojos y borde de las orejas
    h = p - C; hz = np.abs(h[:, 2]); m = np.maximum(sube(.268, .300, h[:, 0] - .35 * np.maximum(h[:, 1] - .345, 0) - .10 * hz + (r1 - .5) * .022), 0) * sube(.392, .366, h[:, 1] + (r1 - .5) * .014) * (cab - ore).clip(0, 1); ojo = np.linalg.norm(q - F.ojo[0], axis=1); m = np.maximum(m, sube(F.ojo[1] + .0125, F.ojo[1] + .0035, ojo + (r1 - .5) * .008) * .96)
    c = mez(c, hexa('#2b211c'), (m * .97)[:, None]); f = np.maximum(sube(.0075, .001, cerca(h, [(.3130, .3820, 0), (.3040, .4000, 0), (.2860, .4180, 0)], False)[0]), 0) * .35; c = mez(c, hexa('#5a4230'), f[:, None])
    dentro = ore * sube(.12, .55, n[:, 0]); c = mez(c, hexa('#5d4232'), (ore * (1 - dentro) * .62)[:, None]); c = mez(c, hexa('#c98d7c'), (dentro * .86)[:, None])
    piel = np.zeros(len(p)); t = trufa_b(h); c = mez(c, hexa('#15110f'), t[:, None]); piel = np.maximum(piel, t); lab = sube(.0042, .0014, cerca(h, [(.3400, .3110, 0), (.3370, .3065, .0140), (.3240, .3005, .0310), (.3040, .2910, .0440), (.2800, .2890, .0560)])[0]) * (h[:, 0] > .27); c = mez(c, hexa('#17110f'), lab[:, None]); piel = np.maximum(piel, lab * .8); lid = sube(F.ojo[1] + .0046, F.ojo[1] + .0034, ojo); c = mez(c, hexa('#120e0c'), lid[:, None]); piel = np.maximum(piel, lid); plan = sube(-.75, -.95, n[:, 1]) * sube(.012, .006, p[:, 1]); c = mez(c, hexa('#2a211d'), plan[:, None]); piel = np.maximum(piel, plan)
    c *= (.86 + .28 * r2)[:, None]; largo = (.0034 + .0012 * vientre) * (1 - piel) * (1 - .70 * dentro) * (1 - .45 * cab) * (1 - .3 * pat); return c, largo, piel, ore
trufa_b = lambda h: sube(.0030, .0008, Bloque((.3320, .3520, 0), (.0118, .0142, .0232), rot(rz=12), 2.5).d(h[:, 0], h[:, 1], h[:, 2])) * (h[:, 0] > .322)

def pelo_bengali(p, n, g, w, F, R, S):
    q = p.copy(); q[:, 2] = np.abs(q[:, 2]); C = np.array([-.022, -.030, 0]); h = p - C; r1 = R(p, 60); r2 = R(p, 260, 2); r3 = R(p, 140, 2); cab = (w['cabeza'] + w['boca'] + w['oreja']).clip(0, 1); ore = w['oreja']; col = sum(w[k] for k in w if k.startswith('cola')).clip(0, 1); pie = w['mano'] + w['dedos'] + w['garra'] + w['pie']; bra = w['brazo'] + w['antebrazo'] + w['muslo'] + w['pierna'] + pie
    lomo = sube(.0, .85, n[:, 1]) * (1 - cab * .6); puntas = sube(.6, .95, w['dedos'] + w['garra']) * .55; vientre = np.maximum(sube(-.25, -.80, n[:, 1]) * (1 - col) * (1 - bra * .55), sube(-.1, -.75, n[:, 2] * np.sign(p[:, 2] + 1e-6)) * bra * .8)
    c = mez(hexa('#cf9a58'), hexa('#a8733a'), (lomo * .75)[:, None]); c = mez(c, hexa('#ddb47c'), (sube(.25, -.35, n[:, 1]) * .55)[:, None]); c = mez(c, hexa('#eee0c6'), (np.maximum(vientre * .92, puntas))[:, None]); tinta = np.zeros(len(p)); osc = hexa('#24160d'); oxido = hexa('#8a4d22')
    # rosetas: anillos rotos alargados, con el centro color óxido
    ctr, t1, t2, tam, tipo = S; _, I = cKDTree(ctr).query(p, k=6, workers=4); mejor = np.full(len(p), 9.); den = np.zeros(len(p)); wx = (R(p, 210, 2) - .5) * .55; wy = (R(p + 3.1, 210, 2) - .5) * .55
    for k in range(6):
        i = I[:, k]; d = p - ctr[i]; a = (d * t1[i]).sum(1) / tam[i, 0] + wx; b = (d * t2[i]).sum(1) / tam[i, 1] + wy; al = np.abs((d * np.cross(t1[i], t2[i])).sum(1)) / .02; ro = np.hypot(a, b) + al * .6; th = np.arctan2(b, a); fa = i * 2.399; anc = .30 + .17 * np.sin(2 * th + fa) + .16 * np.sin(3 * th + fa * 2.7); ring = sube(anc + .10, anc - .06, np.abs(ro - .80)) * (tipo[i] == 1); sol = sube(1.02, .84, ro) * (tipo[i] != 1); tinta = np.maximum(tinta, np.maximum(ring, sol)); den = np.maximum(den, sube(.92, .62, ro) * (tipo[i] == 1))
    den *= 1 - tinta; c = mez(c, oxido, (den * .72)[:, None])
    # cola con anillos y punta negra; barras en las patas
    x = p[:, 0]; an = np.sin((x + .012 * r1) * 2 * np.pi / .046); tinta = np.maximum(tinta, col * sube(.10, .45, an + .25 * np.clip(n[:, 1], 0, 1)) * sube(-.245, -.275, x)); tinta = np.maximum(tinta, col * sube(-.440, -.455, x + .02 * (r1 - .5)))
    ba = np.sin((p[:, 1] + .010 * r1 + .10 * np.abs(q[:, 2] - .05)) * 2 * np.pi / .027 + 1.); pata = (w['antebrazo'] + w['pierna'] + w['pie'] * .8 + w['mano'] * .7).clip(0, 1); tinta = np.maximum(tinta, pata * sube(.35, .72, ba) * sube(-.5, .1, n[:, 2] * np.sign(p[:, 2] + 1e-6)) * sube(.018, .032, p[:, 1]))
    # cara: la M de la frente, líneas de los ojos y de las mejillas
    cara = np.zeros(len(p)); L = [   # (puntos, ancho): la M de la frente, las líneas que salen de los ojos, las mejillas y la coronilla
        ([(.2700, .3600, .0085), (.2560, .3720, .0070), (.2350, .3835, .0060), (.2080, .3830, .0050), (.1860, .3740, .0045)], .0020), ([(.2640, .3610, .0170), (.2510, .3730, .0165), (.2330, .3820, .0140), (.2100, .3820, .0125), (.1880, .3730, .0110)], .0022), ([(.2580, .3620, .0270), (.2480, .3720, .0260), (.2330, .3780, .0230), (.2200, .3790, .0200)], .0018), ([(.2660, .3660, 0), (.2500, .3780, 0), (.2320, .3850, 0)], .0013),
        ([(.2510, .3440, .0370), (.2380, .3390, .0460), (.2180, .3330, .0500), (.1960, .3270, .0480)], .0024), ([(.2560, .3310, .0330), (.2430, .3230, .0440), (.2240, .3160, .0480), (.2020, .3100, .0440)], .0022), ([(.2700, .3370, .0140), (.2720, .3310, .0190), (.2680, .3260, .0240)], .0013), ([(.2480, .3140, .0330), (.2320, .3070, .0390), (.2120, .3010, .0380)], .0017), ([(.2130, .3680, .0330), (.2000, .3560, .0400), (.1880, .3420, .0420)], .0026), ([(.1950, .3790, 0), (.1780, .3680, 0), (.1620, .3520, 0)], .0024)]
    for l, a in L: d, av = cerca_piel(F, C, p, l); a = a * (1.15 - .45 * av) * (.72 + .6 * r3); cara = np.maximum(cara, sube(a * 1.35, a * .75, d) * sube(1.0, .92, av))
    ojo = np.linalg.norm(q - F.ojo[0], axis=1); r = F.ojo[1]; gafas = sube(r + .0125, r + .0045, ojo) * cab * (1 - ore); hoc = sube(.262, .276, h[:, 0]) * sube(.342, .332, h[:, 1]) * cab; men = sube(.322, .310, h[:, 1]) * sube(.215, .245, h[:, 0]) * cab; c = mez(c, hexa('#f0e4cf'), (np.maximum(np.maximum(gafas * .80, hoc * .93), men * .95))[:, None]); tinta = np.maximum(tinta * (1 - np.maximum(gafas, np.maximum(hoc, men)) * .9), cara * cab)
    # base de los bigotes: hileras de puntos
    for j in range(3):
        for k in range(4): b = np.array([.2880 - .0042 * k, .3282 - .0036 * j, .0105 + .0030 * k + .0006 * j]); tinta = np.maximum(tinta, sube(.0011, .0005, np.linalg.norm(np.stack([h[:, 0], h[:, 1], np.abs(h[:, 2])], 1) - b, axis=1) - .0012) * .55 * cab)
    c = mez(c, osc, (tinta * .96)[:, None]); atras = ore * sube(.1, -.4, n[:, 0]); dentro = ore * sube(.10, .5, n[:, 0]); c = mez(c, hexa('#2c1c12'), (atras * .75 * sube(.0, .5, ore))[:, None]); man = ore * sube(-.2, -.7, n[:, 0]) * sube(.011, .006, np.linalg.norm(q - (np.array([.2130, .3880, .0400]) + C), axis=1)); c = mez(c, hexa('#e8d8bc'), man[:, None]); c = mez(c, mez(hexa('#cf9f8c'), hexa('#e6d6bd'), (sube(.35, .75, r2) * .7)[:, None]), (dentro * .85)[:, None])
    t = sube(.0018, .0004, Bloque((.2925, .3370, 0), (.0056, .0050, .0076), rot(rz=-16), 2.4).d(h[:, 0], h[:, 1], h[:, 2])) * (h[:, 0] > .287); c = mez(c, hexa('#b0604c'), t[:, None]); bor = sube(.0034, .0020, np.abs(Bloque((.2925, .3370, 0), (.0056, .0050, .0076), rot(rz=-16), 2.4).d(h[:, 0], h[:, 1], h[:, 2]) - .0012)) * (h[:, 0] > .287) * (1 - t); c = mez(c, hexa('#2a1710'), (bor * .7)[:, None]); piel = t
    lid = sube(r + .0034, r + .0022, ojo); c = mez(c, hexa('#120b08'), lid[:, None]); piel = np.maximum(piel, lid); lab = sube(.0020, .0006, cerca(h, [(.2965, .3175, 0), (.2940, .3148, .0065), (.2865, .3125, .0145), (.2740, .3140, .0220)])[0]); c = mez(c, hexa('#4a2c22'), (lab * .8)[:, None]); plan = sube(-.75, -.95, n[:, 1]) * sube(.010, .004, p[:, 1]); c = mez(c, hexa('#3a2018'), plan[:, None]); piel = np.maximum(piel, plan)
    c *= (.84 + .32 * r2)[:, None]; largo = (.0050 + .0022 * vientre) * (1 - piel) * (1 - .62 * dentro) * (1 - .52 * cab) * (1 - .50 * pie) + .0008 * col; return c, largo, piel, ore

def siembra(v, f, n, W, H, R):   # dónde va cada roseta: puntos bien repartidos sobre la piel
    rg = np.random.default_rng(5); A = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); k = rg.choice(len(f), 60000, p=A / A.sum()); a = rg.random((60000, 2)); a = np.where(a.sum(1, keepdims=True) > 1, 1 - a, a); g = lambda X: X[f[k, 0]] * (1 - a.sum(1, keepdims=True)) + X[f[k, 1]] * a[:, :1] + X[f[k, 2]] * a[:, 1:]; P = g(v); Np = unit(g(n)); Wp = g(W); nom = [h[0].split('_')[0] for h in H]; w = {b: Wp[:, [i for i, x in enumerate(nom) if x == b]].sum(1) for b in set(nom)}
    cola = sum(w[b] for b in w if b.startswith('cola')); cab = w['cabeza'] + w['boca'] + w['oreja']; baja = w['antebrazo'] + w['pierna'] + w['mano'] + w['dedos'] + w['pie'] + w['garra']; ok = (cola < .4) & (cab < .45) & (baja < .55); lom = Np[:, 1] > .80; vie = Np[:, 1] < -.45; cue = w['cuello'] + w['nuca'] > .5; bra = w['brazo'] > .45
    a1 = np.where(lom, .0145, np.where(vie, .0070, np.where(cue, .0130, np.where(bra, .0095, .0168)))) * (.82 + .36 * rg.random(len(P))); b1 = np.where(lom, .0046, np.where(vie, .0055, np.where(cue, .0050, np.where(bra, .0070, .0118)))) * (.85 + .3 * rg.random(len(P))); tipo = np.where(lom | vie | cue | bra, 0, 1); t1 = np.stack([-np.ones(len(P)), np.where(cue, -.8, -.18), 0 * P[:, 0]], 1); t1 = unit(t1 - Np * (t1 * Np).sum(1, keepdims=True)); t2 = np.cross(Np, t1)
    sel = []; tr = []
    for i in np.where(ok)[0]:
        if sel:
            S = np.array(sel); d = P[i] - P[S]; e = np.hypot((d * t1[i]).sum(1) / (a1[i] + a1[S]), (d * t2[i]).sum(1) / (b1[i] + b1[S])); 
            if (e + np.abs((d * Np[i]).sum(1)) * 8).min() < .93: continue
        sel.append(i)
        if len(sel) > 900: break
    S = np.array(sel); return P[S], t1[S], t2[S], np.stack([a1[S], b1[S]], 1), tipo[S]

# ------------------------------------------------------------------ piezas sueltas: ojos, párpados, uñas, collar, lengua
class Suelto:
    def __init__(s): s.v = []; s.f = []; s.c = []; s.h = []; s.w = []; s.q = []; s.n = 0
    def pon(s, v, f, col, hue, tipo=0, rug=.5, loc=None, pesos=None):   # tipo: 0 liso, 1 ojo, 2 metal
        s.v.append(v); s.f.append(np.array(f) + s.n); s.n += len(v); s.c.append(np.concatenate([np.broadcast_to(col, (len(v), 3)), np.full((len(v), 1), rug), np.full((len(v), 1), tipo)], 1)); s.q.append(np.zeros((len(v), 3)) if loc is None else loc)
        if pesos is None: s.h.append(np.tile([hue, 0, 0, 0], (len(v), 1))); s.w.append(np.tile([1., 0, 0, 0], (len(v), 1)))
        else: s.h.append(pesos[0]); s.w.append(pesos[1])
def rejilla(n, m, cie=False): r = []; [r.extend([[i * m + j, (i + 1) * m + j, i * m + (j + 1) % m], [(i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m]]) for i in range(n - 1) for j in range(m if cie else m - 1)]; return r
def normales(v, f): a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f[:, i], a) for i in range(3)]; return unit(n)

def sueltos(F, M, H, v, o, w, nombre):
    S = Suelto(); idx = {h[0]: i for i, h in enumerate(H)}; c, r, u, vv, ww = F.ojo; J = {}
    for s, suf in ((1, '_d'), (-1, '_i')):
        m = np.array([1, 1, s]); C, U, V, W = c * m, u * m, vv * m, ww * m; a = np.linspace(0, np.pi * .62, 15); b = np.linspace(0, 2 * np.pi, 29)[:-1]; A, B = np.meshgrid(a, b, indexing='ij'); l = np.stack([np.sin(A) * np.cos(B), np.sin(A) * np.sin(B), np.cos(A)], -1).reshape(-1, 3); h = len(H); H.append(('ojo' + suf, 'cabeza', tuple(C))); S.pon(C + r * (l[:, :1] * U + l[:, 1:2] * V + l[:, 2:] * W), rejilla(15, 28, True) if s < 0 else [q[::-1] for q in rejilla(15, 28, True)], (.02, .02, .02), h, 1, .05, l * [s, 1, 1])
        J[suf] = dict(c=C.tolist(), u=U.tolist(), v=V.tolist(), w=W.tolist(), r=r)
        for k, (b0, b1, col) in {'parpado': (57 if nombre == 'bulldog' else 53, 160, 1), 'parbajo': (-55 if nombre == 'bulldog' else -52, -125, .9)}.items():
            al = np.radians(np.linspace(-86, 86, 15)); be = np.radians(np.linspace(b0, b1, 9)); A, B = np.meshgrid(be, al, indexing='ij'); R = r + .0011; p = C + R * (np.sin(B)[..., None] * U + np.cos(B)[..., None] * (np.sin(A)[..., None] * V + np.cos(A)[..., None] * W)); h = len(H); H.append((k + suf, 'cabeza', tuple(C))); q = rejilla(9, 15); bo = np.repeat(np.clip((np.arange(9) - 1.1) / 1.6, 0, 1), 15)[:, None]; S.pon(p.reshape(-1, 3), q, hexa('#120d0b') * (1 - bo) + np.array(M_PARPADO[nombre]) * (1 if k == 'parpado' else .9) * bo, h, 3, .55)
    if nombre == 'bulldog':
        for hu, p, d in F.unas:
            for s, suf in ((1, '_d'), (-1, '_i')):
                m = np.array([1, 1, s]); P = p * m; D = unit(d * m); e1 = unit(np.cross(D, [0, 1, 0])); e2 = np.cross(D, e1); R = []; 
                for t in np.linspace(0, 1, 5): cc = P + D * (.0105 * t) - np.array([0, .0022, 0]) * t * t; b = np.linspace(0, 2 * np.pi, 9)[:-1]; R.append(cc + (.0027 * (1 - t * .78)) * (np.cos(b)[:, None] * e1 * .8 + np.sin(b)[:, None] * e2))
                S.pon(np.concatenate(R), rejilla(5, 8, True), hexa('#2a221d'), idx[hu + suf], 0, .35)
        # lengua
        C = np.array([-.030, -.034, 0]); L = np.array(curva([(.300, .3060, 0), (.326, .3075, 0), (.3400, .3010, 0), (.3455, .2870, 0), (.3445, .2740, 0)], 4)) + C; h = len(H); H.append(('lengua', 'boca', tuple(L[2]))); n = len(L); R = []; T = np.gradient(L, axis=0); T = unit(T); K = np.cross([0, 0, 1.], T)
        for i in range(n): t = i / (n - 1); an = .0150 * np.sqrt(max(.02, 1 - max(0, (t - .66) / .345) ** 2)) * (.88 + .12 * t); b = np.linspace(0, 2 * np.pi, 13)[:-1]; R.append(L[i] + np.cos(b)[:, None] * np.array([0, 0, 1.]) * an - K[i] * (np.sin(b)[:, None] * .0024 + np.abs(np.cos(b))[:, None] ** 2 * .0022))
        R.append(np.tile(L[-1] + T[-1] * .0030, (12, 1))); S.pon(np.concatenate(R), rejilla(n + 1, 12, True), hexa('#c65f68'), h, 0, .28)
    # collar a la medida del cuello
    cen, eje, anc, gr, col = (np.array([.146, .290, 0]), unit(np.array([.52, .85, 0])), .0150, .0030, hexa('#1d4a52')) if nombre == 'bulldog' else (np.array([.160, .279, 0]), unit(np.array([.62, .78, 0])), .0080, .0020, hexa('#8c1f2b')); e1 = unit(np.cross([0, 0, 1.], eje)); e2 = np.array([0, 0, 1.]); th = np.linspace(0, 2 * np.pi, 49)[:-1]; ra = []
    for t in th:
        d = np.cos(t) * e1 + np.sin(t) * e2; q = cen + d * np.linspace(.015, .14, 260)[:, None]; D = F.en(q * [1, 1, 1] if 1 else q); D = F.en(np.stack([q[:, 0], q[:, 1], np.abs(q[:, 2])], 1)); k = np.argmax(D > 0); ra.append(np.linspace(.015, .14, 260)[k])
    ra = np.array(ra); ra = np.maximum(ND.gaussian_filter1d(ra, 1.6, mode='wrap'), ra) + (.0030 if nombre == 'bulldog' else .0020); ra = ND.gaussian_filter1d(ra, 1., mode='wrap'); perf = [(-.5, 0), (-.5, .7), (-.34, 1), (.34, 1), (.5, .7), (.5, 0)]; V = np.stack([cen + (np.cos(th) * (ra + gr * b))[:, None] * e1 + (np.sin(th) * (ra + gr * b))[:, None] * e2 + eje * anc * a for a, b in perf]).reshape(-1, 3); T = cKDTree(v)
    def cerc(P): _, k = T.query(P, k=8); Wt = np.zeros((len(P), len(H))); [np.add.at(Wt, (np.arange(len(P)), o[k[:, j], i]), w[k[:, j], i]) for j in range(8) for i in range(4)]; a = np.argsort(-Wt, 1)[:, :4]; b = np.take_along_axis(Wt, a, 1); return a, b / b.sum(1, keepdims=True)
    S.pon(V, [q[::-1] for q in rejilla(6, 48, True)], col, 0, 0, .55, None, cerc(V)); ab = np.argmin((np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2) @ np.array([-.9, .5, 0])); d = np.cos(th[ab]) * e1 + np.sin(th[ab]) * e2; base = cen + d * (ra[ab] + gr); oro = hexa('#d2a24a')
    if nombre == 'bulldog':   # placa redonda
        P = base + d * .0030 - np.array([0, .0135, 0]); nx = unit(d - np.array([0, 1, 0]) * (d @ np.array([0, 1, 0])) * .8); e = np.cross([0, 1., 0], nx); e = unit(e); g = np.cross(nx, e); V = [np.tile(P + nx * .0012, (24, 1))]; t = np.linspace(0, 2 * np.pi, 25)[:-1]
        for rr, z in ((.0112, .0012), (.0122, .0004), (.0122, -.0006), (.0112, -.0014), (0, -.0014)): V.append(P + nx * z + rr * (np.cos(t)[:, None] * e + np.sin(t)[:, None] * g))
        V = np.concatenate(V); S.pon(V, [q[::-1] for q in rejilla(6, 24, True)], oro, 0, 2, .22, None, tuple(np.tile(x, (len(V), 1)) for x in (lambda y: (y[0][0], y[1][0]))(cerc(base[None]))))
    else:                     # cascabel
        P = base + d * .0052 - np.array([0, .0052, 0]); a = np.linspace(0, np.pi, 11); t = np.linspace(0, 2 * np.pi, 17)[:-1]; A, B = np.meshgrid(a, t, indexing='ij'); V = (P + .0066 * np.stack([np.sin(A) * np.cos(B), np.cos(A), np.sin(A) * np.sin(B)], -1)).reshape(-1, 3); S.pon(V, [q[::-1] for q in rejilla(11, 16, True)], oro, 0, 2, .20, None, tuple(np.tile(x, (len(V), 1)) for x in (lambda y: (y[0][0], y[1][0]))(cerc(base[None]))))
    return S, J
M_PARPADO = {'bulldog': hexa('#33271f'), 'bengali': hexa('#c79a62')}

def bigotes(nombre):   # raíz, punta y curva de cada bigote, pegados a la cabeza
    B = []; rg = np.random.default_rng(3)
    if nombre == 'bengali':
        C = np.array([-.022, -.030, 0])
        for j in range(3):
            for k in range(4):
                b = np.array([.2885 - .0042 * k, .3282 - .0036 * j, .0112 + .0030 * k + .0006 * j]); L = (.036 + .006 * k) * (.9 + .2 * rg.random()); d = unit(np.array([.30 - .32 * k, .16 - .22 * j, 1.])); B.append((b + C, d * L, np.array([-.10, -.16 - .04 * j, 0]) * L))
        for k in range(3): B.append((np.array([.2640, .3700, .0185 + .003 * k]) + C, unit(np.array([.5, 1., .35 + .3 * k])) * .026, np.array([-.25, 0, .1]) * .026))
    else:
        C = np.array([-.030, -.034, 0])
        for j in range(3):
            for k in range(3): b = np.array([.3280 - .0075 * k, .3330 - .0065 * j, .0330 + .0070 * k]); L = .016 + .004 * k; B.append((b + C, unit(np.array([.4 - .3 * k, .05 - .2 * j, 1.])) * L, np.array([-.1, -.25, 0]) * L))
    return [[*a, *b, *c] for a, b, c in B] + [[a[0], a[1], -a[2], b[0], b[1], -b[2], c[0], c[1], -c[2]] for a, b, c in B]

b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def octa(n): n = n / np.abs(n).sum(1, keepdims=True); x, y = n[:, 0], n[:, 1]; s = lambda q: np.where(q >= 0, 1., -1.); neg = n[:, 2] < 0; return np.round(np.stack([np.where(neg, (1 - np.abs(y)) * s(x), x), np.where(neg, (1 - np.abs(x)) * s(y), y)], 1) * 127).astype(np.int8)

def campo(M, nombre, h):   # el volumen se guarda para no repetirlo si la forma no cambió
    import hashlib; C = os.environ.get('CACHE_MASCOTA'); ruta = C and os.path.join(C, nombre + '_' + hashlib.md5(b''.join(open(os.path.join(AQUI, a), 'rb').read() for a in ('figura.py', nombre + '.py'))).hexdigest()[:10] + '.npz')
    if ruta and os.path.exists(ruta): z = np.load(ruta); Figura.hecho = True; F = M.modela(h); Figura.hecho = False; F.D = z['D']; return F, z['V'], z['T']
    F = M.modela(h); V, T = F.malla()
    if ruta: np.savez(ruta, D=F.D, V=V, T=T)
    return F, V, T
def hace(nombre, caras=15000, N=2048, NN=1024):
    M = {'bulldog': bulldog, 'bengali': bengali}[nombre]; t0 = time.time(); F, V, T = campo(M, nombre, .0013 if nombre == 'bulldog' else .0011); lista = lista_huesos(M); print(nombre, len(T), 'triángulos en detalle', round(time.time() - t0, 1))
    # se simplifica dejando más detalle en la cabeza (se agranda antes de simplificar y luego se devuelve a su tamaño)
    c = np.array([.25, .335, 0]) if nombre == 'bulldog' else np.array([.225, .315, 0]); R0, K = (.095, 1.9) if nombre == 'bulldog' else (.060, 2.3); d = V - c; r = np.linalg.norm(d, axis=1, keepdims=True); G = c + d / np.maximum(r, 1e-9) * np.where(r < R0, r * K, r + (K - 1) * R0); g, f = fs.simplify(G.astype(np.float32), T.astype(np.int32), target_count=caras); d = g - c; r = np.linalg.norm(d, axis=1, keepdims=True); v = c + d / np.maximum(r, 1e-9) * np.where(r < R0 * K, r / K, r - (K - 1) * R0); v = v.astype(float); f = f.astype(np.int64)
    n = F_normal(F, v); o, w, W = pesos(F, M, v, f, lista); at = xatlas.Atlas(); at.add_mesh(v.astype(np.float32), f.astype(np.uint32), n.astype(np.float32)); ch = xatlas.ChartOptions(); ch.max_cost = 6.; ch.normal_deviation_weight = 1.2; pk = xatlas.PackOptions(); pk.resolution = N; pk.padding = 6; pk.bilinear = True; at.generate(ch, pk); vm, fi, uv = at[0]; print(' cartas', at.chart_count, 'uso', round(at.utilization, 2), at.width, at.height, round(time.time() - t0, 1)); esc = np.array([at.width, at.height]) / max(at.width, at.height); uv = uv * esc
    v, n, o, w, W, f = v[vm], n[vm], o[vm], w[vm], W[vm], fi.astype(np.int64); nom = [h[0].split('_')[0] for h in lista]; trufa = np.array([.302, .318, 0]) if nombre == 'bulldog' else np.array([.270, .307, 0]); g = flujo(M, lista, W, v, n, trufa); Rr = Ruido(11 if nombre == 'bulldog' else 23); S = siembra(v, f, n, W, lista, Rr) if nombre == 'bengali' else None
    if S: print(' rosetas', len(S[0]))
    Tx, B = rasteriza(uv, f, N); m = Tx >= 0; t = Tx[m]; b = B[m]; interp = lambda X: X[f[t, 0]] * (1 - b[:, :1] - b[:, 1:]) + X[f[t, 1]] * b[:, :1] + X[f[t, 2]] * b[:, 1:]; p = interp(v); pa = p * [1, 1, 0] + np.abs(p) * [0, 0, 1]
    for _ in range(3): nn = F_normal(F, p); p = p - nn * F.en(np.stack([p[:, 0], p[:, 1], np.abs(p[:, 2])], 1))[:, None] * .9
    nn = F_normal(F, p, F.h * 1.2); Wt = interp(W); wt = {b_: Wt[:, [i for i, x in enumerate(nom) if x == b_]].sum(1) for b_ in set(nom)}; gt = unit(interp(g)); print(' textura', len(p), round(time.time() - t0, 1))
    c, largo, piel, ore = pelo_bulldog(p, nn, gt, wt, F, Rr) if nombre == 'bulldog' else pelo_bengali(p, nn, gt, wt, F, Rr, S)
    # pliegues y uniones más oscuros: cuánto cielo ve cada punto
    ao = np.ones(len(p)); 
    for h_, k in ((.003, .30), (.008, .30), (.020, .30), (.045, .25)): q = p + nn * h_; ao -= k * np.clip(1 - F.en(np.stack([q[:, 0], q[:, 1], np.abs(q[:, 2])], 1)) / h_, 0, 1)
    ao = np.clip(ao, .18, 1); c = c * (ao ** .85)[:, None]
    # hebras: vetas finas a lo largo del pelo
    s2 = np.cross(nn, gt); e = Ruido(4); ve = e(np.stack([(p * gt).sum(1) * 260, (p * s2).sum(1) * 1500, (p * nn).sum(1) * 260], 1), 1., 2); c = c * (1 + (ve - .5)[:, None] * (.34 * (1 - piel))[:, None])
    ni = unit(nn + s2 * ((ve - .5) * .55 * (1 - piel))[:, None])
    def llena(X, k): im = np.zeros((N, N, k), np.float32); im[m] = X; i = ND.distance_transform_edt(~m, return_distances=False, return_indices=True); return im[i[0], i[1]]
    C = llena(c, 3); col = (np.clip(C, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8); Image.fromarray(col).save(os.path.join(WEB, 'tex', nombre + '.jpg'), quality=86, optimize=True, subsampling=0); Nn = llena(ni, 3); Nn = Nn.reshape(NN, N // NN, NN, N // NN, 3).mean((1, 3)); Nn = unit(Nn); Image.fromarray(((Nn * .5 + .5) * 255 + .5).astype(np.uint8)).save(os.path.join(WEB, 'tex', nombre + '_n.jpg'), quality=90, optimize=True, subsampling=0)
    # por vértice: largo del pelo, piel desnuda y qué tan delgada es la oreja
    k = np.minimum((uv * N).astype(int), N - 1); L = llena(np.stack([largo, piel, ore], 1), 3); ex = np.stack([ND.uniform_filter(L[..., i], 5)[k[:, 1], k[:, 0]] for i in range(3)], 1); S2, J = sueltos(F, M, lista, v, o, w, nombre); lo, hi = v.min(0) - 1e-4, v.max(0) + 1e-4; sv = np.concatenate(S2.v); sf = np.concatenate(S2.f); sn = normales(sv, sf); sc = np.concatenate(S2.c); sh = np.concatenate(S2.h); sw = np.concatenate(S2.w); sq = np.concatenate(S2.q)
    lo2, hi2 = sv.min(0) - 1e-4, sv.max(0) + 1e-4; u16 = lambda a, l, h_: np.round((a - l) / (h_ - l) * 65535).astype(np.uint16); w8 = lambda w: (lambda q: np.concatenate([(255 - q[:, 1:].sum(1, keepdims=True)), q[:, 1:]], 1).astype(np.uint8))(np.round(w * 255).astype(int)); d = dict(nombre=nombre, nv=len(v), nt=len(f), lo=lo.tolist(), hi=hi.tolist(), v=b64(u16(v, lo, hi)), n=b64(octa(n)), g=b64(octa(g)), uv=b64(np.round(uv * 65535).astype(np.uint16)), h=b64(o.astype(np.uint8)), w=b64(w8(w)), ex=b64(np.clip(np.round(np.stack([ex[:, 0] / .010, ex[:, 1], ex[:, 2]], 1) * 255), 0, 255).astype(np.uint8)), f=b64(f.astype(np.uint16)),
        s=dict(nv=len(sv), nt=len(sf), lo=lo2.tolist(), hi=hi2.tolist(), v=b64(u16(sv, lo2, hi2)), n=b64(octa(sn)), h=b64(sh.astype(np.uint8)), w=b64(w8(sw)), c=b64(np.clip(np.round(np.concatenate([np.sqrt(np.clip(sc[:, :3], 0, 1)) * 255, sc[:, 3:4] * 255, sc[:, 4:] * 50], 1)), 0, 255).astype(np.uint8)), q=b64(np.round(sq * 127).astype(np.int8)), f=b64(sf.astype(np.uint16))), huesos=[[a, b_, [round(float(x), 5) for x in c_]] for a, b_, c_ in lista], ojos=J, bigotes=[[round(float(x), 5) for x in q] for q in bigotes(nombre)])
    ruta = os.path.join(WEB, 'datos', f'mascota_{nombre}.json'); json.dump(d, open(ruta, 'w'), separators=(',', ':')); print(' listo', len(v), len(f), 'sueltos', len(sv), 'huesos', len(lista), os.path.getsize(ruta) // 1024, 'KB', [os.path.getsize(os.path.join(WEB, 'tex', nombre + x)) // 1024 for x in ('.jpg', '_n.jpg')], round(time.time() - t0, 1), 's')
    if PREV:
        vc = C[k[:, 1], k[:, 0]]; hv, hf = fs.simplify(V.astype(np.float32), T.astype(np.int32), target_count=170000); P = hv.astype(float); nn = F_normal(F, P); hw = pesos(F, M, P, hf.astype(int), lista_huesos(M))[2]; wt = {b_: hw[:, [i for i, x in enumerate(nom) if x == b_]].sum(1) for b_ in set(nom)}; gg = flujo(M, lista_huesos(M), hw, P, nn, trufa); cc = (pelo_bulldog(P, nn, gg, wt, F, Rr) if nombre == 'bulldog' else pelo_bengali(P, nn, gg, wt, F, Rr, S))[0]; z = {}; j = 0
        for i, (a, b_, c_) in enumerate(zip(S2.v, S2.f, S2.c)): z.update({f'v_s{i}': a, f'f_s{i}': b_ - j, f'c_s{i}': np.where(c_[:, 4:5] == 1, np.where(S2.q[i][:, 2:3] > .93, .003, np.where(S2.q[i][:, 2:3] > (.70 if nombre == 'bulldog' else .55), np.array(getattr(M, 'IRIS', [.05, .018, .006])), .25)), c_[:, :3]), f'r_s{i}': c_[0, 3]}); j += len(a)
        np.savez(os.path.join(PREV, nombre + '.npz'), v_cuerpo=P, f_cuerpo=hf, c_cuerpo=cc, r_cuerpo=.72, **z)
def F_normal(F, p, e=None):
    s = np.where(p[:, 2] < 0, -1., 1.); q = np.stack([p[:, 0], p[:, 1], np.abs(p[:, 2])], 1); e = e or F.h; g = np.stack([F.en(np.stack([a[:, 0], a[:, 1], np.abs(a[:, 2])], 1)) - F.en(np.stack([b[:, 0], b[:, 1], np.abs(b[:, 2])], 1)) for a, b in ((q + np.eye(3)[i] * e, q - np.eye(3)[i] * e) for i in range(3))], 1); g[:, 2] *= s; return unit(g)

if __name__ == '__main__':
    for k in (sys.argv[1:] or ['bulldog', 'bengali']): hace(k)

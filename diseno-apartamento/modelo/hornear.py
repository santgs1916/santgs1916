"""Calcula la luz. uso: python hornear.py [calidad: 1 normal, 0 solo prepara la geometría] [canales: cielo,abierto,lamparas,sol]"""
import os
import pickle
import subprocess
import sys
import time
import numpy as np
from apartamento import construir
from atlas import armar, TAM, sin_mapa
from materiales import albedo, GRUPOS, MANCHAS, lin
from escena import ALTO
import obra

AQUI = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get('LUZ_TMP', '/tmp/luz_apto')
NCFG = 5

# direcciones del sol relativas a la fachada (balcón mira a -x): az > 0 hacia el norte
AZ = [-80, -60, -40, -20, 0, 20, 40, 60, 80]
EL = [3, 12, 22, 34, 47, 62, 80]


def dir_sol(az, el):
    a, e = np.radians(az), np.radians(el)
    return np.array([-np.cos(a) * np.cos(e), np.sin(e), -np.sin(a) * np.cos(e)])


def preparar():
    t = time.time()
    S = construir()
    sal, islas, bolas, tp = armar(S)
    print(f'  atlas listo ({time.time() - t:.1f}s)', flush=True)
    return S, sal, bolas, tp


def escribir(S, sal, bolas, ruta):
    P, N, L, A, T, Tn, Tf, Tc = [], [], [], [], [], [], [], []
    ids = list(S.nodos)
    o = 0
    for p, q in zip(S.piezas, sal):
        if p['mat'] == 'lux':
            alb = np.zeros((len(q['v']), 3))
        else:
            alb = np.minimum(np.array(albedo(p['mat'])) * lin(q['c']), .86)
        P.append(q['v']); N.append(q['n']); L.append(q['lm']); A.append(alb)
        T.append(q['f'] + o)
        o += len(q['v'])
        k = len(q['f'])
        fl = 0
        if p['ocluye'] and not p['mat'].startswith('vidrio') and p['mat'] != 'lux':
            fl |= 1
        if p['zona'] in ('cielo', 'corredor'):
            fl |= 2
        if p['proxy'] or sin_mapa(p) or p['lm_de']:
            fl |= 4
        if p['mat'] == 'velo':
            fl |= 8
        Tn.append(np.full(k, ids.index(p['nodo']) if p['nodo'] else -1))
        Tf.append(np.full(k, fl)); Tc.append(np.full(k, p['cfg']))
    P, N, L, A, T, Tn, Tf, Tc = (np.concatenate(x) for x in (P, N, L, A, T, Tn, Tf, Tc))
    mats, quita = [], []
    # si algo abierto en la configuración c vive detrás de una puerta, esa puerta también va abierta
    pide = [{r for n in S.nodos.values() if n['cfg'] == c for r in n.get('req', ())} for c in range(NCFG)]
    for c in range(NCFG):
        for i in ids:
            n = S.nodos[i]
            a = c > 0 and (n['cfg'] == c or i in pide[c])
            mats.append(S.pose(i, 1.0 if a else n['ini'])[:3].ravel())
            quita.append(1 if a and n['quitar'] else 0)
    por = [(-.10, *obra.F1), (-2.10, *obra.F2), (-2.10, *obra.F3)]
    soles = [dir_sol(a, e) for e in EL for a in AZ]
    # adentro: los cuartos y la mitad interior de los ventanales (la otra mitad cuenta como afuera)
    den = [r for k, rs in obra.CUARTOS.items() if k != 'balcon' for r in rs if r[0] not in (-.20, -2.20)]
    den += [(-.10, .0, *obra.F1[:2]), (-2.10, -2.00, *obra.F2[:2]), (-2.10, -2.00, *obra.F3[:2]), (10.60, 12.40, 2.3, 6.3)]
    mancha = sum(1 << GRUPOS.index(g) for g in MANCHAS)
    with open(ruta, 'wb') as f:
        np.array([len(P), len(T), NCFG, TAM, len(bolas), len(S.luces), len(GRUPOS), len(por), len(soles), len(ids), len(den), int(round(ALTO * 1000)), mancha], np.int32).tofile(f)
        for x, t in ((P, 'f4'), (N, 'f4'), (L, 'f4'), (A, 'f4'), (T, 'i4'), (Tn, 'i4'), (Tf, 'u1'), (Tc, 'u1'), (np.array(mats), 'f4'), (np.array(quita), 'u1')):
            np.ascontiguousarray(x).astype(t).tofile(f)
        for b in bolas:
            np.array([b['x'], b['y'], b['lado_px'], b['cfg'], ids.index(b['nodo']) if b['nodo'] else -1], np.int32).tofile(f)
            np.array([*b['c'], b['r'], b['ry']], np.float32).tofile(f)
        for l in S.luces:
            np.array([GRUPOS.index(l['grupo']), ['disco', 'linea', 'esfera', 'rect'].index(l['tipo']), 0], np.int32).tofile(f)
            np.array([*l['pos'], *l.get('lu', l.get('fin', l['pos'])), *l.get('lv', (0, 0, 0)), *l['mira'], l.get('r', 0), l['lm'], l.get('haz', 1)], np.float32).tofile(f)
        np.array(por, np.float32).tofile(f)
        np.array(soles, np.float32).tofile(f)
        np.array(den, np.float32).tofile(f)
    print(f'  escena: {len(P)} vértices, {len(T)} triángulos, {len(soles)} soles, {len(S.luces)} luces', flush=True)


def compilar():
    ex = os.path.join(TMP, 'luz')
    src = os.path.join(AQUI, 'luz.cpp')
    if not os.path.exists(ex) or os.path.getmtime(ex) < os.path.getmtime(src):
        subprocess.check_call(['g++', '-O3', '-march=native', '-ffast-math', '-std=c++17', '-fopenmp', '-o', ex, src, '-lembree4'])
    return ex


if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True)
    q = sys.argv[1] if len(sys.argv) > 1 else '1'
    S, sal, bolas, tp = preparar()
    pickle.dump(dict(S=S, sal=sal, bolas=bolas, tp=tp, AZ=AZ, EL=EL, GRUPOS=GRUPOS, TOMAS=obra.TOMAS), open(os.path.join(TMP, 'geo.pkl'), 'wb'))
    escribir(S, sal, bolas, os.path.join(TMP, 'escena.bin'))
    if q != '0':
        subprocess.check_call([compilar(), os.path.join(TMP, 'escena.bin'), TMP, q] + sys.argv[2:3])

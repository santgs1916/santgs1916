"""Arma la escena completa."""
import time
from escena import Escena
import obra, cocina, muebles, humedos


def construir():
    S = Escena()
    S.proxy('nulo', (1.5, 1.2, 3.0), 0.0, tam=.2)
    # luz promedio de cada zona, para las piezas muy pequeñas (tornillería, tomas, tiradores)
    for hab, cfg, *ps in (('sala', 0, (1.5, 1.2, 3.2), (2.2, 1.35, 1.9), (4.3, 1.3, 3.55), (5.6, 1.3, 3.6), (3.15, 1.3, 5.7)),
                          ('cocina', 0, (4.7, 1.25, 1.55), (4.95, 1.17, .27)), ('hab', 0, (.3, 1.2, 6.75), (1.55, 1.2, 6.3)), ('closet', 1, (2.03, 1.96, 7.75)),
                          ('bano', 0, (3.25, 1.4, 7.4), (3.35, 1.4, 8.8)), ('balcon', 0, (-1.4, 1.2, 2.8)), ('lav', 1, (3.98, 1.35, 5.58)), ('abrigos', 1, (5.6, 1.95, 4.46))):
        for i, p in enumerate(ps):
            S.proxy(f'nulo_{hab}_{i}', p, .03, cfg=cfg, tam=.25)
    obra.dibujar(S)
    cocina.dibujar(S)
    muebles.dibujar(S)
    humedos.dibujar(S)
    # reglas para que nada se atraviese
    S.choca('aer_e1a', 'aer_n3b')
    S.choca('aer_nb2', 'aer_eb1')
    S.choca('puerta_entrada', 'nevera', 'nevera_cong', 'aer_nv2')
    S.choca('closet_2', 'closet_1', 'closet_3')
    S.choca('closet_1', 'closet_3')
    S.choca('vent_com_n', 'vent_com_s')
    S.choca('vent_hab_n', 'vent_hab_s')
    for i in range(1, 5):
        S.requiere(f'closet_caj_{i}', 'closet_2')
    S.requiere('tablero', 'abrigos_2')
    S.requiere('lavadora', 'puerta_lav')
    S.requiere('secadora', 'puerta_lav')
    return S


if __name__ == '__main__':
    t = time.time()
    S = construir()
    nt = sum(len(p['m'].f) for p in S.piezas)
    nv = sum(len(p['m'].v) for p in S.piezas)
    print(f"{len(S.piezas)} piezas, {nt} triángulos, {nv} vértices, {len(S.nodos)} partes móviles, {len(S.items)} ítems, {len(S.luces)} luces, {time.time()-t:.1f}s")
    from collections import Counter
    c = Counter()
    for p in S.piezas:
        c[p['mat']] += len(p['m'].f)
    print(c.most_common(40))
    i = Counter()
    for p in S.piezas:
        i[p['item']] += len(p['m'].f)
    print(i.most_common(25))

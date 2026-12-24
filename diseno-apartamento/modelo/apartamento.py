"""Arma la escena completa."""
import time
from escena import Escena
import obra, cocina, muebles, humedos


def construir():
    S = Escena()
    S.proxy('nulo', (2.4, 1.2, 3.4), 0.0, tam=.2)
    # luz promedio de cada zona, para las piezas muy pequeñas (tornillería, tomas, tiradores)
    for hab, cfg, *ps in (('sala', 0, (1.2, 1.2, 3.4), (2.7, 1.45, 1.95), (4.6, 1.3, 3.4), (2.3, 1.3, 6.6), (5.3, 1.3, 6.2), (.35, 1.6, 6.9), (2.2, .75, 7.2)),
                          ('cocina', 0, (7.4, 1.25, 1.2), (9.3, 1.25, 1.6), (7.0, 1.17, .30), (7.4, 1.3, 2.2), (7.4, .55, 3.0)), ('entrada', 0, (9.5, 1.3, 5.2), (9.5, 1.3, 6.6), (6.1, 1.3, 5.6)),
                          ('estudio', 0, (7.4, 1.3, 5.6), (7.5, 1.3, 7.0)), ('pasillo', 0, (5.06, 1.3, 9.0),),
                          ('hab', 0, (.2, 1.2, 9.2), (-1.3, 1.3, 9.6), (2.4, 1.2, 11.2), (.2, 1.35, 11.9)), ('closet', 1, (4.02, 1.96, 11.15)),
                          ('bano', 0, (2.55, 1.4, 13.6), (2.9, 1.4, 14.9), (.4, 1.3, 13.9), (-1.1, 1.0, 14.6)), ('social', 1, (5.3, 1.3, 11.3),), ('balcon', 0, (-1.5, 1.2, 2.9), (-1.4, 1.1, 6.4)),
                          ('lav', 1, (6.4, 1.35, 9.0),), ('abrigos', 1, (9.8, 1.95, 7.40)), ('corredor', 1, (11.4, 1.4, 4.27))):
        for i, p in enumerate(ps):
            S.proxy(f'nulo_{hab}_{i}', p, .03, cfg=cfg, tam=.25)
    obra.dibujar(S)
    cocina.dibujar(S)
    muebles.dibujar(S)
    humedos.dibujar(S)
    # reglas para que nada se atraviese
    S.choca('aer_e1a', 'aer_n3b')
    S.choca('aer_nb2', 'aer_eb1')
    S.choca('closet_2', 'closet_1', 'closet_3')
    S.choca('closet_1', 'closet_3')
    S.choca('vent_com_s', 'puerta_balcon')
    S.choca('nevera_cong', 'despensa_2')
    S.choca('nevera', 'despensa_1', 'despensa_2')
    S.choca('cava', 'cafe_caj_1', 'cafe_caj_2', 'cafe_caj_3')
    S.choca('vent_hab_n', 'vent_hab_s')
    for i in range(1, 5):
        S.requiere(f'closet_caj_{i}', 'closet_2')
    for n in S.nodos:
        if n.startswith('brk_'):
            S.requiere(n, 'tablero')
    S.requiere('tablero', 'puerta_lav')
    S.requiere('lavadora', 'puerta_lav')
    S.requiere('secadora', 'puerta_lav')
    S.requiere('ropas_p1', 'puerta_lav')
    S.requiere('ropas_p2', 'puerta_lav')
    S.requiere('sanitario_social', 'puerta_social')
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

"""Genera las texturas repetibles, los relieves y los cuadros. uso: python texturas.py [nombre ...]"""
import os
import sys
import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'tex')


def hx(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def ruido(h, w, beta=2.0, ax=1.0, ay=1.0, seed=0, kmin=0, kmax=None):
    """Ruido fractal periódico (media 0, desviación 1). ax/ay > 1 estira en x / y."""
    rs = np.random.RandomState(seed)
    fy = np.fft.fftfreq(h)[:, None] * h * ay
    fx = np.fft.rfftfreq(w)[None] * w * ax
    k = np.sqrt(fx * fx + fy * fy)
    a = np.where(k > 0, np.maximum(k, 1e-6) ** (-beta / 2), 0)
    if kmin:
        a = a * (1 - np.exp(-(k / kmin) ** 4))
    if kmax:
        a = a * np.exp(-(k / kmax) ** 4)
    f = (rs.randn(*k.shape) + 1j * rs.randn(*k.shape)) * a
    n = np.fft.irfft2(f, s=(h, w))
    return n / n.std()


def mezcla(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def guarda(nombre, im, q=84, sub=0):
    im = np.clip(im, 0, 1)
    p = os.path.join(SAL, nombre + '.jpg')
    Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p, quality=q, subsampling=sub, optimize=True, progressive=True)
    return os.path.getsize(p)


def relieve(nombre, alt, mm_px, q=86, tam=None):
    """alt en mm; mm_px = (mm por píxel en x, en y). Guarda mapa de normales (y hacia arriba = v creciente)."""
    gx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)) / (2 * mm_px[0])
    gy = (np.roll(alt, -1, 0) - np.roll(alt, 1, 0)) / (2 * mm_px[1])
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    im = n * .5 + .5
    if tam:
        im = np.asarray(Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).resize(tam[::-1], Image.LANCZOS)) / 255
    return guarda(nombre, im, q)


# ------------------------------------------------------------------ maderas
def tabla(h, w, mmx, mmy, seed, claro, medio, oscuro, anillos=95, fuerza=1.0, poros=1.0, vetas=1.0):
    """Tabla de madera con la veta a lo largo de y. Devuelve color y altura (mm)."""
    rs = np.random.RandomState(seed)
    x = (np.arange(w) + .5) * mmx / 1000
    y = (np.arange(h) + .5) * mmy / 1000
    X, Y = np.meshgrid(x - x.mean(), y - y.mean())
    lar = h * mmy / (w * mmx)
    w1 = ruido(h, w, 3.0, 1, 7 / max(lar, 1) * lar, seed + 1)
    w2 = ruido(h, w, 2.2, 1, 16, seed + 2)
    x0 = rs.uniform(-.09, .09)
    z0 = rs.uniform(.012, .10)
    pend = rs.uniform(-.055, .055)
    curva = rs.uniform(-.03, .03)
    r = np.sqrt((X - x0 + .010 * w1) ** 2 + (z0 + pend * Y + curva * Y * Y + .006 * w1) ** 2) + .0012 * w2
    f = r * anillos + rs.rand()
    s = f - np.floor(f)
    an = np.clip(s / .72, 0, 1) ** 1.8 * np.clip((1 - s) / .28, 0, 1) ** .6 * 1.6
    var = .65 + .35 * np.tanh(ruido(h, w, 2.4, 1, 10, seed + 3))
    fib = ruido(h, w, 1.5, 1, 60, seed + 4)
    ban = ruido(h, w, 2.4, 1, 26, seed + 5)
    t = .42 + fuerza * (.36 * (an * var - .42)) + vetas * (.085 * fib + .10 * ban)
    t = np.clip(t, 0, 1)
    c = np.where((t < .5)[..., None], mezcla(claro, medio, np.clip(t * 2, 0, 1)), mezcla(medio, oscuro, np.clip(t * 2 - 1, 0, 1)))
    po = ruido(h, w, .9, 1, 34, seed + 6)
    po = np.clip((po - 1.55) / 1.1, 0, 1) * poros * (.5 + .7 * an)
    c = c * (1 - .38 * po[..., None])
    return c, -.10 * po - .02 * an


def madera():
    """Piso: tablones de roble natural de 20 cm x 1,8 m, con la veta de este a oeste (u), hacia la vista."""
    H, W = 2048, 1536                 # se arma con la veta a lo largo de y y al final se voltea
    an, la = 2.40, 3.60
    n = 12
    pw, ph = W // n, H // 2
    im = np.zeros((H, W, 3))
    al = np.zeros((H, W))
    rs = np.random.RandomState(4)
    off = [0, 700, 330, 980, 520, 180, 840, 430, 90, 610, 260, 900]
    ton = rs.permutation(np.linspace(-1, 1, 24))
    pal = [('#d8bf9a', '#c3a57c', '#9c7d58'), ('#d1b68f', '#bb9c73', '#947551'), ('#dcc5a3', '#c9ae88', '#a48661'), ('#ccb189', '#b5956b', '#8d6e4a')]
    for i in range(n):
        for j in range(2):
            k = i * 2 + j
            p = [hx(c) for c in pal[rs.randint(4)]]
            c, a = tabla(ph, pw, an * 1000 / W, la * 1000 / H, 100 + k * 17, *p, anillos=rs.uniform(55, 115), fuerza=rs.uniform(.55, .95), poros=.8)
            g = 1 + .075 * ton[k]
            c = c * g * np.array([1, 1 - .010 * ton[k], 1 - .025 * ton[(k + 5) % 24]])
            xs = (np.arange(pw) + .5) * an * 1000 / W
            ys = (np.arange(ph) + .5) * la * 1000 / H
            dx = np.minimum(xs, xs[::-1])[None]
            dy = np.minimum(ys, ys[::-1])[:, None]
            d = np.minimum(dx, dy)
            jn = np.clip(1 - d / 1.4, 0, 1)
            c = c * (1 - .55 * np.broadcast_to(jn, (ph, pw))[..., None])
            a = a - .7 * np.clip(1 - d / 2.4, 0, 1) ** 1.5
            yy = (np.arange(ph) + j * ph + off[i]) % H
            im[yy[:, None], np.arange(pw)[None] + i * pw] = c
            al[yy[:, None], np.arange(pw)[None] + i * pw] = a
    s = guarda('madera', im.transpose(1, 0, 2), 80, 1)
    s += relieve('madera_n', al.T, (la * 1000 / H, an * 1000 / W), 82, (768, 1024))
    return s


def mm(m, px):
    return m * 1000 / px


def _mueble(nombre, pal, seed, H=512, W=1024, la=1.6, an=.8, tablas=4, **k):
    """Madera de mueble con la veta a lo largo de u (x)."""
    im = []
    for i in range(tablas):
        c, a = tabla(W, H // tablas, mm(an, H), mm(la, W), seed + i * 31, *[hx(p) for p in pal], **k)
        rs = np.random.RandomState(seed + i)
        im.append(c * (1 + .05 * rs.uniform(-1, 1)))
    t = np.concatenate(im, 1)
    # disimular la unión entre tablas y los extremos
    b = 10
    for i in range(tablas):
        x = i * (H // tablas)
        q = (np.arange(-b, b) + x) % H
        a0, a1 = t[:, (x - b - 1) % H], t[:, (x + b) % H]
        f = np.linspace(0, 1, 2 * b)[None, :, None]
        t[:, q] = .35 * t[:, q] + .65 * (a0[:, None] * (1 - f) + a1[:, None] * f)
    b = 40
    q = np.arange(-b, b) % W
    f = (.5 + .5 * np.cos(np.linspace(-np.pi, np.pi, 2 * b)))[:, None, None]
    m = t[q].mean(0, keepdims=True)
    t[q] = t[q] * (1 - f * .85) + (m * (1 + .0 * f)) * f * .85
    return guarda(nombre, t.transpose(1, 0, 2), 82, 1)


def wengue():
    return _mueble('wengue', ('#54392c', '#40291f', '#2b1b15'), 500, anillos=150, fuerza=.75, vetas=1.5)


def caoba():
    return _mueble('caoba', ('#7a4534', '#623225', '#44201a'), 700, anillos=70, fuerza=.6, vetas=1.5)


def fresno():
    return _mueble('fresno', ('#e9e0d0', '#dccfb9', '#c2b195'), 900, anillos=70, fuerza=.75, poros=.6)


def roble():
    return _mueble('roble', ('#dab98a', '#c69f6c', '#a67d4e'), 1100, 256, 512, .8, .2, 1, anillos=90, fuerza=.7)


# ------------------------------------------------------------------ piedra y cerámica
def granito():
    n = 1024
    a = ruido(n, n, 2.6, seed=1)
    b = ruido(n, n, 1.6, seed=2, kmin=20)
    c = ruido(n, n, .6, seed=3, kmin=60, kmax=330)
    d = ruido(n, n, .4, seed=4, kmin=90)
    t = .46 + .10 * a + .10 * b + .09 * c
    im = mezcla(hx('#2f2c2b'), hx('#7a736d'), np.clip(t, 0, 1))
    cal = np.clip(.5 + .3 * ruido(n, n, 2.4, seed=5), 0, 1)
    im = im * mezcla(np.array([1.03, .985, .955]), np.array([.97, 1.0, 1.02]), cal)
    im = mezcla(im, hx('#b3aaa0'), np.clip((d - 2.35) * .9, 0, .75))
    im = mezcla(im, hx('#121110'), np.clip((-c - 1.7) * .7, 0, .7))
    return guarda('granito', im, 82, 1)


def losetas(nombre, n, tam, tx, ty, base, var, junta, col_j, seed, nube=.05, gran=.02, rel=.7, traba=False, bisel=2.0, nor=True, ntam=512, manchas=None):
    """n px, tam m de lado; losetas de tx x ty m."""
    rs = np.random.RandomState(seed)
    p = (np.arange(n) + .5) * tam / n
    X, Y = np.meshgrid(p, p)
    nx, ny = round(tam / tx), round(tam / ty)
    j = np.floor(Y / ty).astype(int) % ny
    Xo = (X + (j % 2) * tx * .5) % tam if traba else X
    i = np.floor(Xo / tx).astype(int) % nx
    ton = rs.uniform(-1, 1, (ny, nx, 3))
    dx = np.minimum(Xo % tx, tx - Xo % tx) * 1000
    dy = np.minimum(Y % ty, ty - Y % ty) * 1000
    d = np.minimum(dx, dy)
    im = np.zeros((n, n, 3)) + hx(base)
    nb = sum(np.roll(ruido(n, n, 2.8, seed=seed + 1 + k), rs.randint(n), 0) * ((i + 3 * j) % 3 == k) for k in range(3))
    im = im * (1 + var * ton[j, i, 0] + nube * nb + gran * ruido(n, n, .5, seed=seed + 9, kmin=30))[..., None]
    im = im * (1 + var * .4 * ton[j, i] * np.array([1, 0, -1]))
    if manchas:
        im = mezcla(im, hx(manchas), np.clip((ruido(n, n, 2.2, seed=seed + 12) - .9) * .22, 0, .3))
    jn = np.clip((junta / 2 + .6 - d) / 1.2, 0, 1)
    im = mezcla(im, hx(col_j) * (1 + .05 * ruido(n, n, 1.0, seed=seed + 10))[..., None], jn)
    s = guarda(nombre, im, 82, 1)
    if nor:
        alt = -rel * np.clip(1 - (d - junta / 2) / bisel, 0, 1) ** 1.5 + .012 * ruido(n, n, 1.5, seed=seed + 11, kmin=12)
        s += relieve(nombre + '_n', alt, (mm(tam, n),) * 2, 82, (ntam, ntam))
    return s


def _hebra(q):
    """Distancia (en píxeles) a la curva q = 0."""
    gy = (np.roll(q, -1, 0) - np.roll(q, 1, 0)) / 2
    gx = (np.roll(q, -1, 1) - np.roll(q, 1, 1)) / 2
    return np.abs(q) / (np.hypot(gx, gy) + 2.0 / q.shape[0] * .5)


def _marmol(n, seed, base, nube, veta, oro=None, fuerza=1.0, grosor=1.0, lineas=(1.0, .75, .55, .4), k=1, nubes=1.0):
    """Mármol sin costuras: las vetas son curvas largas en diagonal, de grosor desigual, con hebras finas que las cruzan."""
    y, x = np.mgrid[0:n, 0:n]
    diag = lambda a, q: a[y, (x + q * y) % n]
    im = np.zeros((n, n, 3)) + hx(base)
    nb = diag(ruido(n, n, 3.6, 1.0, .5, seed), k)
    nb2 = ruido(n, n, 2.6, seed=seed + 1)
    im = mezcla(im, hx(nube), np.clip(nubes * (.26 * nb + .13 * nb2 + .08), 0, .8))
    fino, medio = ruido(n, n, 2.2, seed=seed + 60, kmin=10), ruido(n, n, 3.0, seed=seed + 61, kmin=4)
    tot = np.zeros((n, n))
    e = n / 1024
    for i, f in enumerate(lineas):
        q = diag(ruido(n, n, 5.2 - .35 * i, 1, .40 + .1 * i, seed + 5 + i), k if i % 3 != 2 else -k)
        q = q + .055 * medio + .016 * fino
        d = _hebra(q) / e
        g = np.clip(.45 + .55 * ruido(n, n, 2.8, seed=seed + 25 + i), .10, 2.2) * grosor * (5.2 if i == 0 else 2.6 if i == 1 else 1.5)
        pres = np.clip(.62 + .55 * ruido(n, n, 3.2, seed=seed + 35 + i), .0, 1)
        v = np.exp(-(d / g) ** 1.25) * f * pres
        halo = np.exp(-d / (g * 6 + 5)) * f * .30 * pres
        tot = 1 - (1 - tot) * (1 - np.clip(v + halo, 0, 1))
    tot = np.clip(tot * fuerza * (1 + .10 * fino), 0, 1)
    c = hx(veta) + 0 * im
    if oro:
        c = mezcla(c, hx(oro), np.clip(.15 + .65 * ruido(n, n, 3.0, seed=seed + 40), 0, 1))
    im = im * (1 - tot[..., None]) + c * tot[..., None]
    return im * (1 + .005 * ruido(n, n, .8, seed=seed + 50, kmin=30))[..., None]


def marmol():
    return guarda('marmol', _marmol(1536, 300, '#f4f2ee', '#dedcd8', '#8d8b8a', '#b39a72', .82, 1.0), 82, 1)


def marmol_osc():
    return guarda('marmol_osc', _marmol(1024, 340, '#151517', '#242427', '#ded8cc', '#c39a5c', .80, .42), 84, 1)


def _placas(nombre, n, tam, tx, ty, fte, junta, col_j, var, seed, traba=0.0, rel=.4):
    """Placas cortadas de un mármol grande: cada una sale de otro sitio del bloque."""
    rs = np.random.RandomState(seed)
    m = fte.shape[0]
    p = (np.arange(n) + .5) * tam / n
    X, Y = np.meshgrid(p, p)
    nx, ny = round(tam / tx), round(tam / ty)
    j = np.floor(Y / ty).astype(int) % ny
    Xo = (X + (j % 2) * tx * traba) % tam
    i = np.floor(Xo / tx).astype(int) % nx
    ox, oy = rs.randint(0, m, (ny, nx)), rs.randint(0, m, (ny, nx))
    gi = rs.randint(0, 2, (ny, nx))
    px = m / 2.4                       # la fuente cubre 2,4 m
    U, V_ = (Xo % tx) * px, (Y % ty) * px
    U = np.where(gi[j, i] == 1, tx * px - U, U)
    im = fte[(V_ + oy[j, i]).astype(int) % m, (U + ox[j, i]).astype(int) % m]
    im = im * (1 + var * rs.uniform(-1, 1, (ny, nx)))[j, i][..., None]
    dx = np.minimum(Xo % tx, tx - Xo % tx) * 1000
    dy = np.minimum(Y % ty, ty - Y % ty) * 1000
    d = np.minimum(dx, dy)
    im = mezcla(im, hx(col_j) + 0 * im, np.clip((junta / 2 + .8 - d) / 1.6, 0, 1))
    s = guarda(nombre, im, 82, 1)
    alt = -rel * np.clip(1 - (d - junta / 2) / 2.4, 0, 1) ** 1.5
    return s + relieve(nombre + '_n', alt, (mm(tam, n),) * 2, 80, (512, 512))


def marmol_muro():
    return _placas('marmol_muro', 1024, 2.4, 1.2, .6, _marmol(1024, 380, '#eeebe5', '#dcd7cf', '#a69f97', '#bfa67e', .55, .9), 2.0, '#cfcac1', .012, 5)


def marmol_piso():
    return _placas('marmol_piso', 1024, 2.4, .6, .6, _marmol(1024, 420, '#d6d1c8', '#c2bcb1', '#948d83', '#a8946f', .50, .8), 2.2, '#a9a49b', .03, 6)


def porcelanato():
    n = 1024
    a = _marmol(n, 460, '#d6cfc3', '#c9c1b4', '#b5ac9d', None, .30, 1.6, (.8, .5), nubes=.8)
    g = ruido(n, n, .6, seed=470, kmin=40)
    return _placas('porcelanato', n, 2.4, 1.2, 1.2, a * (1 + .012 * g)[..., None], 2.2, '#b4ada0', .016, 7, rel=.35)


def mosaico():
    return losetas('mosaico', 512, .30, .05, .05, '#d5cfc4', .05, 2.4, '#b6afa3', 90, .03, .01, .8)


def travertino():
    n = 768
    b = ruido(n, n, 2.0, 7, 1, 501)
    c = ruido(n, n, 1.6, 5, 1, 502, kmin=6)
    im = mezcla(hx('#e2d3ba'), hx('#c9b392'), np.clip(.45 + .22 * b + .10 * c, 0, 1))
    po = np.clip((ruido(n, n, 1.0, 4, 1, 503, kmin=16, kmax=90) - 1.75) * 1.1, 0, 1)
    im = im * (1 - .24 * po)[..., None]
    return guarda('travertino', im, 80, 1)


def _veloz(n, k0, k1, seed):
    return ruido(n, n, .2, seed=seed, kmin=k0, kmax=k1)


def boucle():
    n = 512
    a = _veloz(n, 15, 34, 601)
    b = _veloz(n, 30, 80, 602)
    h = np.abs(a) + .30 * b
    g = np.clip(.86 + .13 * (h - h.mean()) / h.std() * .8, .52, 1.05)
    im = np.repeat(g[..., None], 3, 2) * np.array([1, .992, .975])
    return guarda('boucle', im, 78, 1) + relieve('boucle_n', 1.1 * h, (mm(.17, n),) * 2, 78)


def cuero():
    n = 512
    a, b = _veloz(n, 26, 60, 611), _veloz(n, 26, 60, 612)
    g = np.minimum(np.abs(a), np.abs(b))
    return relieve('cuero_n', -.10 * np.exp(-g * 9) + .02 * ruido(n, n, 2.4, seed=613), (mm(.20, n),) * 2, 78)


def sisal():
    n = 256
    y, x = np.mgrid[0:n, 0:n] / n
    h = np.abs(np.sin(np.pi * y * 14)) ** .6
    t = np.abs(np.sin(np.pi * (x * 22 + y * 14 * .5))) ** .8
    f = ruido(n, n, .6, 6, 1, 621, kmin=12)
    im = hx('#cbb081') * (.50 + .42 * h + .12 * t * h + .07 * f)[..., None]
    return guarda('sisal', im, 78, 1) + relieve('sisal_n', 1.3 * h + .3 * t * h, (mm(.10, n),) * 2, 78)


def teca():
    return _mueble('teca', ('#cda26c', '#b48350', '#8a5f34'), 1300, 512, 1024, 1.6, .6, 4, anillos=80, fuerza=.7, vetas=1.3)


def nogal():
    return _mueble('nogal', ('#99704f', '#7b5539', '#523522'), 1500, 768, 1024, 1.6, 1.2, 4, anillos=62, fuerza=.95, vetas=1.35, poros=.8)


def _tejido_suave(im, n0, n1, seed, f=.05):
    return im * (1 + f * ruido(n0, n1, .4, seed=seed, kmin=60))[..., None]


def tapete_sala():
    """3,60 x 2,50 m: base crema con franjas de arena, como la orilla vista desde arriba."""
    h, w = 800, 1152
    Y, X = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    im = np.zeros((h, w, 3)) + hx('#ebe4d6')
    b = [ruido(h, w, 5.2, seed=700 + i) for i in range(3)]
    f = ruido(h, w, 2.6, seed=705, kmin=8)
    q = Y * .92 + X * .22 + .050 * b[0] + .035 * np.sin(X * 6.0 + 1.1) + .0025 * f
    for c0, an, col, k in ((.17, .105, '#dccdb1', .85), (.42, .045, '#cdb48d', .80), (.56, .115, '#dfd2b9', .80), (.80, .030, '#b99b70', .75), (.95, .12, '#c5cbc3', .75), (.03, .05, '#c5cbc3', .6)):
        d = np.abs(q - c0 - .020 * b[1]) - an * .5 * (1 + .30 * b[2]).clip(.3, 1.7)
        im = mezcla(im, hx(col), np.clip(.5 - d / .0035, 0, 1) * k)
        l = np.exp(-(np.abs(d - .012) / .0021) ** 2)
        im = mezcla(im, hx('#b79a72'), l * .55)
    d = np.minimum(np.minimum(X, 1 - X) * 3.6, np.minimum(Y, 1 - Y) * 2.5)
    im = mezcla(im, hx('#d9cbb2'), (d < .030) * .9)
    return guarda('tapete_sala', _tejido_suave(im, h, w, 710, .06), 80, 1)


def tapete_ent():
    h, w = 1024, 400
    Y, X = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    im = np.zeros((h, w, 3)) + hx('#d9ccb5')
    r = ruido(h, w, 1.2, 1, 1, 720, kmin=8)
    for i in range(17):
        y = (i + .5) / 17
        l = np.exp(-((Y - y) / .0035) ** 2)
        im = mezcla(im, hx('#8d7a60'), l * .55)
        ro = np.abs((X * 7) % 1 - .5) * 2
        l = np.exp(-((Y - y - .018 * (ro - .5)) / .0022) ** 2)
        im = mezcla(im, hx('#a9835a'), l * .6 * (i % 2))
    im = mezcla(im, hx('#6f6250'), ((X < .035) | (X > .965)) * .6)
    im = im * (1 + .03 * r)[..., None]
    return guarda('tapete_ent', _tejido_suave(im, h, w, 721, .07), 80, 1)


def arte4():
    """Cuadro del baño: arcos y horizonte en tonos arena."""
    n = 720
    im = lienzo(n, n, '#ece6db')
    d = ImageDraw.Draw(im)
    X = lambda u, v: (u * n * 2, v * n * 2)
    d.ellipse([*X(.24, .16), *X(.70, .62)], fill='#d9b48a')
    d.rectangle([*X(0, .50), *X(1, 1)], fill='#ece6db')
    d.pieslice([*X(.10, .34), *X(.62, .86)], 180, 360, fill='#c98f63')
    d.pieslice([*X(.19, .43), *X(.53, .77)], 180, 360, fill='#ece6db')
    d.pieslice([*X(.46, .44), *X(.90, .88)], 180, 360, fill='#8a9a86')
    d.pieslice([*X(.56, .54), *X(.80, .78)], 180, 360, fill='#ece6db')
    d.rectangle([*X(0, .60), *X(1, 1)], fill='#ece6db')
    d.rectangle([*X(.10, .60), *X(.90, .612)], fill='#3f3a35')
    for i, (y, a, b) in enumerate(((.68, .16, .84), (.735, .24, .74), (.79, .34, .62))):
        d.rectangle([*X(a, y), *X(b, y + .009)], fill=['#b79a72', '#c9b08a', '#d3c2a4'][i])
    return guarda('arte4', papel(im, n, n, 91, .03), 86)


def piedra():
    return losetas('piedra', 1024, 1.8, .9, .9, '#cbc3b3', .03, 4, '#a19a8b', 80, .045, .035, .7, manchas='#b4aa97')


# ------------------------------------------------------------------ telas
def alfombra():
    n = 512
    a = ruido(n, n, .35, seed=1, kmin=26, kmax=150)
    b = ruido(n, n, 1.4, seed=2, kmin=9)
    im = hx('#4a4440') * (1 + .17 * a + .055 * b)[..., None]
    im = mezcla(im, hx('#756b62'), np.clip((ruido(n, n, .3, seed=3, kmin=40, kmax=170) - 1.6) * .5, 0, .5))
    return guarda('alfombra', im, 80, 1) + relieve('alfombra_n', .55 * a + .2 * b, (mm(.5, n),) * 2, 80)


def tejido(n, hilos, seed, irr=.25):
    """Tafetán: altura 0..1."""
    x = np.arange(n) / n * hilos
    X, Y = np.meshgrid(x, x)
    w1, w2 = ruido(n, n, 2.0, 1, 30, seed, kmin=4), ruido(n, n, 2.0, 30, 1, seed + 1, kmin=4)
    X = X + irr * .3 * w1
    Y = Y + irr * .3 * w2
    a = np.abs(np.sin(np.pi * X)) ** .7 * (.5 + .5 * np.cos(np.pi * Y + np.pi * np.floor(X)))
    b = np.abs(np.sin(np.pi * Y)) ** .7 * (.5 - .5 * np.cos(np.pi * X + np.pi * np.floor(Y)))
    return np.maximum(a, b), a > b


def tela():
    n = 512
    h, q = tejido(n, 84, 5)
    f = ruido(n, n, .5, seed=7, kmin=30)
    im = hx('#8f979f') * (.80 + .27 * h + .045 * f + .035 * np.where(q, 1, -1))[..., None]
    im = mezcla(im, hx('#c4cbd0'), np.clip((f - 1.9) * .5, 0, .45))
    return guarda('tela', im, 80, 1) + relieve('tela_n', .55 * h + .06 * f, (mm(.24, n),) * 2, 80)


def lino():
    n = 512
    h, q = tejido(n, 128, 15, .35)
    return relieve('lino_n', .16 * h + .10 * ruido(n, n, 2.2, seed=16, kmin=5, kmax=60), (mm(.24, n),) * 2, 80)


def toalla():
    n = 512
    a = ruido(n, n, .1, seed=21, kmin=45, kmax=90)
    return relieve('toalla_n', .55 * a, (mm(.16, n),) * 2, 78)


def ratan():
    n = 512
    h, q = tejido(n, 26, 31, .12)
    im = hx('#46342a') * (.45 + .72 * h + .05 * ruido(n, n, 1, seed=33))[..., None]
    return guarda('ratan', im, 80, 1) + relieve('ratan_n', .9 * h, (mm(.13, n),) * 2, 80)


def felino():
    w, h = 512, 768
    rs = np.random.RandomState(9)
    im = Image.new('L', (w * 2, h * 2), 0)
    dr = ImageDraw.Draw(im)
    pts = []
    for _ in range(9000):
        p = rs.rand(2) * [w * 2, h * 2]
        if all(np.hypot(*(np.abs(p - q) - np.array([w * 2, h * 2]) * (np.abs(p - q) > np.array([w, h])))) > 43 for q in pts):
            pts.append(p)
    for p in pts:
        r = rs.uniform(12, 18)
        a0 = rs.uniform(0, 360)
        for k in range(rs.randint(2, 4)):
            a = a0 + k * rs.uniform(110, 150)
            for ox in (-2 * w, 0, 2 * w):
                for oy in (-2 * h, 0, 2 * h):
                    q = [p[0] + ox - r, p[1] + oy - r * 1.15, p[0] + ox + r, p[1] + oy + r * 1.15]
                    dr.arc(q, a, a + rs.uniform(60, 100), fill=255, width=9)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)).resize((w, h), Image.LANCZOS)) / 255
    pe = ruido(h, w, 1.0, 1, 7, 41, kmin=6)
    m = np.clip((m + .06 * pe - .28) * 3, 0, 1)
    base = mezcla(hx('#c39a6e'), hx('#a97b4f'), np.clip(.5 + .3 * ruido(h, w, 2.6, seed=42), 0, 1)) * (1 + .06 * pe)[..., None]
    return guarda('felino', mezcla(base, hx('#3a2419'), m * .92), 80, 1)


def muro():
    n = 512
    a = ruido(n, n, 1.0, seed=51, kmin=14, kmax=110)
    b = ruido(n, n, 1.0, seed=52, kmin=10, kmax=140)
    return relieve('muro_n', .045 * a, (mm(.6, n),) * 2, 80) + relieve('fachada_n', .30 * np.abs(b), (mm(.7, n),) * 2, 80)


# ------------------------------------------------------------------ cuadros, revista, pantalla
def lienzo(w, h, col, k=2):
    return Image.new('RGB', (w * k, h * k), col)


def pincel(dr, pts, anchos, col):
    pts = np.asarray(pts, float)
    t = np.linspace(0, len(pts) - 1, 400)
    i = np.minimum(t.astype(int), len(pts) - 2)
    Q = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]])
    u = (t - i)[:, None]
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    p = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
    r = np.interp(np.linspace(0, 1, 400), np.linspace(0, 1, len(anchos)), anchos) / 2
    for q, rr in zip(p, r):
        dr.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=col)


def papel(im, w, h, seed, sec=.06):
    a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255
    g = ruido(h, w, 1.4, seed=seed, kmin=8)
    s = ruido(h, w, 1.6, 9, 1, seed + 1, kmin=6)
    osc = np.clip((.62 - a.mean(-1)) / .5, 0, 1)
    a = a * (1 + .012 * g + sec * osc * s)[..., None]
    a = a + (osc * np.clip(s - 1.3, 0, 1) * .16)[..., None]
    return a


def arte1():
    w, h = 480, 1196
    im = lienzo(w, h, '#efebe2')
    d = ImageDraw.Draw(im)
    X = lambda u, v: (u * w * 2, v * h * 2)
    d.rectangle([*X(.135, .105), *X(.845, .905)], fill='#e8dfcd')
    d.rectangle([*X(.14, .115), *X(.84, .235)], fill='#4b3530')
    d.rectangle([*X(.17, .245), *X(.83, .365)], fill='#d6bd8a')
    pincel(d, [X(.17, .415), X(.36, .455), X(.60, .435), X(.835, .425)], [120, 170, 130, 150], '#4a2a20')
    pincel(d, [X(.36, .545), X(.55, .520), X(.84, .565)], [16, 70, 150], '#3f2620')
    pincel(d, [X(.30, .555), X(.45, .497), X(.66, .497), X(.83, .505)], [10, 26, 22, 8], '#e9d9c4')
    d.rectangle([*X(.52, .625), *X(.835, .835)], fill='#d9c28f')
    d.rectangle([*X(.15, .64), *X(.50, .82)], fill='#e6d3c6')
    pincel(d, [X(.37, .540), X(.30, .575), X(.285, .655)], [36, 40, 18], '#1c1513')
    pincel(d, [X(.20, .835), X(.38, .885), X(.62, .895), X(.84, .845)], [24, 22, 20, 30], '#241a16')
    return guarda('arte1', papel(im, w, h, 71), 86)


def arte2():
    w, h = 480, 1196
    im = lienzo(w, h, '#efebe2')
    d = ImageDraw.Draw(im)
    X = lambda u, v: (u * w * 2, v * h * 2)
    d.polygon([X(.13, .14), X(.50, .12), X(.58, .30), X(.50, .72), X(.86, .74), X(.86, .90), X(.16, .90)], fill='#dcc896')
    d.rectangle([*X(.60, .16), *X(.86, .40)], fill='#e9e1d2')
    d.rectangle([*X(.38, .435), *X(.855, .695)], fill='#4a2b20')
    pincel(d, [X(.22, .135), X(.44, .17), X(.62, .27), X(.665, .40), X(.60, .53), X(.50, .63)], [12, 34, 40, 40, 30, 16], '#3a211a')
    pincel(d, [X(.665, .45), X(.60, .545), X(.49, .640)], [10, 26, 12], '#c9977a')
    pincel(d, [X(.46, .125), X(.64, .165), X(.78, .25), X(.875, .375)], [10, 30, 38, 26], '#2a1a16')
    pincel(d, [X(.53, .715), X(.40, .765), X(.30, .86), X(.17, .885)], [16, 34, 44, 26], '#1e1512')
    return guarda('arte2', papel(im, w, h, 81), 86)


def arte3():
    w, h = 1160, 740
    rs = np.random.RandomState(3)
    im = np.zeros((h, w, 3)) + hx('#efece4')
    X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / h)
    x0, x1, y0, y1 = .10, .74, .07, .93
    den = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    b1 = ruido(h, w, 2.4, 3.2, 1, 4)
    b2 = ruido(h, w, 2.2, 1, 2.6, 5)
    v = (Y - y0) / (y1 - y0)
    t = np.clip(v * 1.05 + .10 * b1, 0, 1)
    c = mezcla(hx('#efe3c6'), hx('#e3bd86'), np.clip(t * 2.1, 0, 1))
    c = mezcla(c, hx('#cf9560'), np.clip(t * 2.2 - 1.05, 0, 1))
    c = mezcla(c, hx('#e9dcc4'), np.clip((b2 - .8) * .45, 0, .55))
    # bandas verticales de color, como en la imagen
    for a, b, col, f in ((.10, .27, '#e6b586', .55), (.27, .285, '#f6efe0', .9), (.285, .40, '#c79a6d', .35), (.62, .74, '#ecdcb9', .6)):
        k = 1 / (1 + np.exp(-(X - a + .004 * b1) * 380)) * 1 / (1 + np.exp((X - b + .004 * b1) * 380))
        c = mezcla(c, hx(col), k * f)
    hz = .235 + .012 * np.sin(X * 9) + .008 * b1
    c = mezcla(c, hx('#7d5638'), np.exp(-((Y - hz) / .0075) ** 2) * .75 / (1 + np.exp((X - .645 + .012 * b1) * 95)))
    c = mezcla(c, hx('#8a5f3d'), np.exp(-((Y - hz - .05 - .02 * b1) / .016) ** 2) * .30)
    c = mezcla(c, hx('#a8703f'), np.exp(-((Y - .74 - .03 * b1) / .07) ** 2) * .28)
    # figura oscura, tipo bote varado
    cx, cy = .37, .36
    q = (X - cx) / .085 + .05 * b2
    casco = 1 / (1 + np.exp(-(Y - cy - .055 * q ** 2 * -1 - .012 * b1) * 210)) / (1 + np.exp((Y - cy - .085 + .075 * q ** 2) * 210)) * (np.abs(q) < 1)
    c = mezcla(c, hx('#4d3a2e'), np.clip(casco, 0, 1) * .88)
    c = mezcla(c, hx('#5b4435'), np.exp(-((X - cx - .012 - .12 * (Y - cy)) / .0032) ** 2) * (Y < cy + .01) * (Y > .17) * .8)
    vela = (X > cx + .017) & (X < cx + .017 + (Y - .18) * .30) & (Y < cy - .02) & (Y > .18)
    c = mezcla(c, hx('#f4ead2'), vela * (.72 + .1 * b2).clip(0, .9))
    im = np.where(den[..., None], c, im)
    im = im * (1 + .015 * ruido(h, w, 1.2, seed=8, kmin=10))[..., None]
    return guarda('arte3', im, 86)


def revista():
    w, h = 256, 350
    im = lienzo(w, h, '#e9eff4', 3)
    d = ImageDraw.Draw(im)
    W, H = w * 3, h * 3
    d.rectangle([0, 0, W, H * .16], fill='#f7f9fb')
    d.rectangle([W * .07, H * .04, W * .62, H * .115], fill='#2a5f8f')
    for i, (a, b, c, e, col) in enumerate(((.07, .20, .48, .50, '#7fb0d6'), (.52, .20, .93, .42, '#b9d3e6'), (.52, .45, .93, .72, '#4e8ab8'), (.07, .53, .48, .72, '#d5e4ef'))):
        d.rectangle([W * a, H * b, W * c, H * e], fill=col)
    d.ellipse([W * .60, H * .5, W * .85, H * .68], fill='#e8f0f6')
    for i in range(7):
        d.rectangle([W * .07, H * (.77 + .028 * i), W * (.90 - .1 * (i % 3)), H * (.781 + .028 * i)], fill='#9fb2c2')
    return guarda('revista', np.asarray(im.resize((w, h), Image.LANCZOS)) / 255, 82)


def pantalla():
    """Imagen del televisor encendido: atardecer sobre montañas."""
    w, h = 960, 540
    X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / h)
    c = mezcla(hx('#2d4f86'), hx('#f2a56b'), np.clip(Y * 1.75, 0, 1) ** 1.3)
    c = mezcla(c, hx('#ffe2a8'), np.exp(-(((X - .66) / .16) ** 2 + ((Y - .50) / .13) ** 2)))
    c = mezcla(c, hx('#fff6dd'), 1 / (1 + np.exp((np.hypot((X - .66) * 16 / 9, Y - .49) - .045) * 260)))
    nb = ruido(h, w, 2.6, 4, 1, 3)
    c = mezcla(c, hx('#f8c9a0'), np.clip(nb - .6, 0, 1) * .35 * (Y < .45))
    for k, (y0, am, col) in enumerate(((.55, .06, '#8a6d8f'), (.63, .08, '#5c4c74'), (.72, .09, '#38345a'), (.83, .07, '#1e2038'))):
        r = ruido(1, w * 2, 2.6, seed=10 + k)[0, :w]
        r = np.convolve(np.pad(r, 6, mode='edge'), np.ones(13) / 13, 'valid')
        m = 1 / (1 + np.exp(-(Y - (y0 - am * .55 * r[None])) * 420))
        c = mezcla(c, hx(col), m)
    c = mezcla(c, hx('#f0a878'), np.exp(-((Y - .60) / .035) ** 2) * .28)
    return guarda('pantalla', c, 84)


TODAS = [madera, wengue, caoba, fresno, roble, nogal, teca, granito, marmol, marmol_osc, marmol_muro, marmol_piso, porcelanato, mosaico, travertino, piedra, alfombra, tela, lino, toalla, boucle, cuero, sisal, ratan, felino, muro,
         tapete_sala, tapete_ent, arte1, arte2, arte3, arte4, revista]


def _corre(n):
    return n, globals()[n]()


if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True)
    ns = sys.argv[1:] or [f.__name__ for f in TODAS]
    with ProcessPoolExecutor(4) as ex:
        r = dict(ex.map(_corre, ns))
    print({k: f'{v / 1024:.0f}K' for k, v in r.items()}, f'total {sum(r.values()) / 1e6:.2f} MB')

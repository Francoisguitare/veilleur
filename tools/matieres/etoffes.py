"""Étoffes des manches (tricot, laine, toile, ciré) et paille tressée des chaises, à partir de photos de tissus.
Manches : x fait le tour du bras, y va du poignet (en bas) vers le coude (en haut) ; R, V = relief, B = clarté. Écrit manche_NOM.jpg"""
import sys
from base import *
T = .33; TH = XY[0] / N; S_ = (1 - XY[1] / N) * T; D = N / T
def plis(seed, k=26, A=.0026, larg=1.):
    r = np.random.default_rng(seed); h = np.zeros((N, N), F); ond = fbm(5, 3, seed) * .004
    for _ in range(k):
        t0, s0 = r.random(), .055 + r.random() ** .85 * .27; d = (TH - t0 + .5) % 1 - .5; w = np.clip(1 - (d / r.uniform(.10, .30)) ** 2, 0, 1) ** 1.5; x = d * .31; e = r.uniform(.006, .013) * larg
        q = S_ - s0 - r.normal(0, .22) * x - r.normal(0, 1.4) * x * x + ond; h += w * A * r.uniform(.4, 1) * (.55 + s0 / T * .8) * (np.exp(-(q / e) ** 2) - .85 * np.exp(-np.abs(q + e * 1.35) / (e * .55)))
    return h
def points(s0, pas=.0042, lon=.0027, ep=.00055): # couture : points de fil le long du tour, et le sillon qu'ils creusent
    n = round(.31 / pas); p = (TH * n) % 1; q = np.abs(S_ - s0); f = np.clip(1 - (np.abs(p - .5) / (.5 * lon / pas)) ** 4, 0, 1) * np.clip(1 - (q / ep) ** 2, 0, 1) ** .5; return f * .00045 - np.exp(-(q / .0016) ** 2) * .0006, f
def ecrire(nom, h, c, force=1.):
    p, w = pentes(h, T); z = 1 / np.sqrt(1 + (p * p + w * w) * force * force); im = np.stack([-p * z * force * .5 + .5, -w * z * force * .5 + .5, np.clip(c * creux(h, T, .006, .9) * creux(h, T, .0015, .6), 0, 1.6) / 1.6], -1)
    Image.fromarray((taille(im, 1024).clip(0, 1) * 255 + .5).astype('uint8')).save(TEX + f'manche_{nom}.jpg', quality=76, subsampling=0); print(nom, os.path.getsize(TEX + f'manche_{nom}.jpg') // 1024, 'Ko', im[..., 2].mean().round(3))
def tricot():
    f = Photo('Fabric019', T, D, relief=1.5); g = lambda a: lire(a, XY[0] + 7 * fbm(6, 3, 4), XY[1] * 1.5 + 9 * fbm(5, 3, 5)); bord = ss(.062, .056, S_); cote = np.cos(TH * 2 * np.pi * 22); h = g(f.h) * (1 - .25 * bord) + bord * .0011 * np.sign(cote) * np.abs(cote) ** .6 + .0010 * ss(.070, .058, S_) + plis(3, 20, .0024, 1.3) + fbm(90, 4, 9) * .00010
    ecrire('tricot', h, (g(f.l) / f.l.mean()) ** 1.5 * (.93 + .16 * fbm(70, 4, 8)) * (.95 + .22 * fbm(4, 4, 6)) * (1 - .30 * bord * ss(.1, -.8, cote)))
def laine():
    f = Photo('poly_wool_herringbone', T / 2, D, relief=2.6); r = ss(.0985, .0965, S_); c1, f1 = points(.092); c2, f2 = points(.006); h = f.g(f.h) + r * .0019 + plis(11, 24, .0026, 1.15) + c1 + c2 + fbm(150, 3, 5) * .00009
    ecrire('laine', h, np.clip(f.g(f.l), .2, 2) ** 1.7 * (.94 + .2 * fbm(100, 4, 8)) * (.94 + .25 * fbm(4, 4, 6)) * (1 - .30 * np.exp(-((S_ - .0998) / .0016) ** 2)) * (1 + .15 * (f1 + f2)))
def toile():
    f = Photo('rough_linen', T / 2, D, relief=2.4); c = [points(s) for s in (.0045, .046, .0515)]; band = ss(.0560, .0545, S_); h = f.g(f.h) + band * .0013 + plis(23, 34, .0025, .85) + sum(q[0] for q in c); us = np.exp(-((S_ - .0550) / .0022) ** 2) + np.exp(-(S_ / .003) ** 2)
    ecrire('toile', h, np.clip(f.g(f.l), .3, 1.8) ** 2.4 * (.95 + .22 * fbm(120, 3, 8)) * (.90 + .34 * fbm(4, 5, 16)) * (1 + .40 * us * (.5 + fbm(60, 4, 3))) * (1 + .35 * sum(q[1] for q in c)))
def cire():
    f = Photo('rough_linen', T / 2, D, relief=.7); r = np.random.default_rng(8); c1, f1 = points(.040); c2, f2 = points(.0052); h = f.g(f.h) + ss(.0445, .0430, S_) * .0011 + plis(37, 22, .0034, 1.35) + c1 + c2; g = np.zeros((N, N), F)
    for _ in range(520): # gouttes de pluie, quelques-unes ont coulé
        x, y, R = r.random() * N, r.random() * N, (.0006 + r.random() ** 3 * .0021) * D; k = int(R * 3.2) + 2; I = (np.arange(int(y) - k, int(y) + k + 1)); J = (np.arange(int(x) - k, int(x) + k + 1)); e = 1 + r.random() * .35; d2 = ((J[None] - x) / R) ** 2 + ((I[:, None] - y) / (R * e)) ** 2; q = np.sqrt(np.clip(1 - d2, 0, 1)).astype(F) * R / D * .50; ix = np.ix_(I % N, J % N); g[ix] = np.maximum(g[ix], q)
    ecrire('cire', h + g, np.clip(f.g(f.l), .3, 1.8) ** .8 * (.90 + .34 * fbm(3, 6, 16)) * (1 - .16 * ss(.0, .9, fbm(9, 6, 21) + .35)) * (1 + .25 * (f1 + f2)) * (1 + .12 * (g > 0)))
def drap(): # linge qui tombe en plis, répété dans les deux sens : habits des personnages
    T_, x, y, r = .44, XY[0] / N, XY[1] / N, np.random.default_rng(5); f = Photo('rough_linen', T_ / 3, N / T_, relief=2.2); h = f.g(f.h)
    for n, A, k in ((4, .0052, 1), (7, .0030, 2), (13, .0011, 3)): h += A * np.abs(np.sin(np.pi * (n * x + .60 * fbm(2, 2, 30 + k) + .06 * fbm(5, 2, 40 + k)))) ** .75 * (.30 + .70 * n01(fbm(2, 2, 50 + k)))
    for _ in range(26): # faux plis, surtout debout
        a = r.normal(0, .42); L, e = r.uniform(.045, .120), r.uniform(.0050, .0110); u0, v0 = ((x - r.random() + .5) % 1 - .5) * T_, ((y - r.random() + .5) % 1 - .5) * T_; u, v = v0 * np.cos(a) + u0 * np.sin(a), u0 * np.cos(a) - v0 * np.sin(a); v = v + r.normal(0, 1.8) * u * u + .0016 * fbm(7, 3, 60)
        h += np.clip(1 - (u / L) ** 2, 0, 1) ** 1.5 * .0017 * r.uniform(.4, 1) * (np.exp(-(v / e) ** 2) - .85 * np.exp(-np.abs(v + e * 1.35) / (e * .55)))
    p, w = pentes(h, T_); z = 1 / np.sqrt(1 + p * p + w * w); c = np.clip(f.g(f.l), .3, 1.8) ** 1.7 * (.93 + .22 * fbm(4, 5, 16)); im = np.stack([-p * z * .5 + .5, -w * z * .5 + .5, np.clip(c * creux(h, T_, .010, .9) * creux(h, T_, .0025, .45), 0, 1.6) / 1.6], -1)
    Image.fromarray((taille(im, 768).clip(0, 1) * 255 + .5).astype('uint8')).save(TEX + 'manche_drap.jpg', quality=74, subsampling=0); print('drap', os.path.getsize(TEX + 'manche_drap.jpg') // 1024, 'Ko', im[..., 2].mean().round(3))
def paille():
    n = 2048; a = XY[0] / n * 2 - 1; b = XY[1] / n * 2 - 1; av = np.abs(b) > np.abs(a); tr_, lo = np.where(av, a, b), np.where(av, b, a); f = Photo('Fabric026', .40 * 64 / 58, n / .40, relief=1.); q = tr_ * 29; k = np.floor(q).astype(int); r = np.random.default_rng(4); idx = k + 40 + np.where(av, np.where(b > 0, 0, 80), np.where(a > 0, 160, 240))
    x = lo * n / 2 + r.random(400)[idx] * 900; y = tr_ * n / 2; l = np.clip(lire(f.l, x, y), .05, 2.5); h = lire(f.h, x, y) * 1.4; cy = np.sqrt(np.clip(1 - ((q - k) * 2 - 1) ** 2, 0, 1)); t = r.random((400, 3)); c = mix(np.array([.34, .235, .105], F), np.array([.215, .150, .060], F), t[idx, 0]) * (1 + .20 * (t[idx, 1][..., None] - .5)); c = mix(c, np.array([.17, .155, .062], F), (t[idx, 2] > .86) * .6)
    use = ss(-.05, .5, fbm(3, 5, 7)) * .35 + .30 * np.exp(-((np.abs(a) - np.abs(b)) / .02) ** 2); h = h + cy * .0013 - .0016 * np.exp(-((np.abs(a) - np.abs(b)) / .012) ** 2); c = c * (l ** .85)[..., None] * (.35 + .65 * cy ** .7)[..., None] * (1 - use)[..., None]
    save('paille', c, h, .74 + .1 * fbm(60, 3, 3), .40, 1.0, False, 512)
def corde(): # trois torons ; x fait le tour, y suit la corde
    t = XY[0] / N; v = XY[1] / N; f = (t * 3 + v * 3) % 1; h = np.sqrt(np.clip(1 - (f * 2 - 1) ** 2, 0, 1)); g = fbm(4, 5, 3); k = np.floor(t * 3 + v * 3).astype(int) % 3; fi = perlin(48, 48, 7); x = ((t * 3 + v * 3) * 9) % 1; y = (t - v) % 1
    s = perlin(3, 3, 5); fib = lire(tr(np.random.default_rng(3).random((N, N)).astype(F), 1.2), (t * 3 + v * 3) * N / 3 * 2.0, (v * 2 - t) * 60); fib = n01(fib); c = np.array([.215, .145, .070], F) * (.62 + .75 * fib)[..., None] * (.30 + .70 * h ** .8)[..., None] * (1 + .22 * g)[..., None]
    save('corde', c, h * .0062 + fib * .00035, .88, .157, 1., True, 256)
if __name__ == '__main__':
    for n in sys.argv[1:]: globals()[n]()

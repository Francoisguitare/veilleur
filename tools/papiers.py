"""Vieux papiers du jeu, générés par calcul : art/feuille (lettre pliée), art/gazette (papier journal), art/photo (tirage ancien vierge),
chacun avec son relief _h (plis, froissures). Le texte est écrit par-dessus, dans le navigateur (js/art.js)."""
import numpy as np, os
from PIL import Image
from scipy import ndimage as nd
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
def bruit(W, H, f, o=5, s=0, k=.55):
    r = np.random.RandomState(s); t = np.zeros((H, W), 'f4'); a = 1.; Y, X = np.mgrid[0:H, 0:W]
    for i in range(o): n = f * 2 ** i; g = r.rand(max(2, int(n * H / W)) + 3, n + 3).astype('f4'); t += a * nd.map_coordinates(g, [Y / H * (g.shape[0] - 3) + 1, X / W * n + 1], order=3); a *= k
    return (t - t.min()) / np.ptp(t)
def papier(nom, W, H, seed, ton, plis=(), froisse=1., taches=14, rouille=60, bord=1., fibres=2600, dechire=5., gris=0.):
    r = np.random.RandomState(seed); Y, X = np.mgrid[0:H, 0:W].astype('f4'); C = np.ones((H, W, 3), 'f4') * ton; b1, b2, b3 = bruit(W, H, 3, 5, seed + 1), bruit(W, H, 14, 5, seed + 2), bruit(W, H, 90, 3, seed + 3)
    C *= (.90 + .16 * b1 + .06 * (b2 - .5) + .05 * (b3 - .5))[..., None]
    f = np.zeros((H, W), 'f4') # fibres
    for _ in range(fibres): x, y, a, l = r.rand() * W, r.rand() * H, r.rand() * np.pi, r.uniform(5, 26); n = int(l); t = np.arange(n); u, v = (x + np.cos(a + t * .02) * t).astype(int) % W, (y + np.sin(a + t * .02) * t).astype(int) % H; f[v, u] += r.uniform(-1, 1)
    C *= (1 + nd.gaussian_filter(f, .7) * .07)[..., None]; br = np.array([.36, .20, .08], 'f4')
    for _ in range(rouille): # piqûres de rouille
        x, y, q = r.rand() * W, r.rand() * H, r.uniform(1.5, 9) * (W / 700); d = np.hypot(X - x, Y - y); C = C * (1 - (np.exp(-(d / q) ** 2) * r.uniform(.06, .32) * (.5 + b2))[..., None]) + br * (np.exp(-(d / q) ** 2) * r.uniform(.04, .16))[..., None]
    for _ in range(taches): # auréoles d'humidité
        x, y, q = r.rand() * W, r.rand() * H, r.uniform(.06, .24) * W; d = np.hypot((X - x) * r.uniform(.7, 1.3), Y - y) / q + (bruit(W, H, 7, 4, seed + 40 + _) - .5) * .7; k = r.uniform(.03, .10); C *= (1 - k * np.clip((1 - d) * 5, 0, 1) - k * 2.0 * np.exp(-((d - 1) / .035) ** 2))[..., None] * (1 - k * .10 * np.clip((1 - d) * 5, 0, 1)[..., None] * np.array([0., .4, 1.]))
    e = np.minimum(np.minimum(X, W - 1 - X), np.minimum(Y, H - 1 - Y)) / W; C *= (1 - bord * (.42 * np.exp(-e / .018) + .20 * np.exp(-e / .09)) * (.6 + .8 * b1))[..., None]; C = C * (1 - (.25 * bord * np.exp(-e / .05))[..., None]) + br * (.25 * bord * np.exp(-e / .05) * .9)[..., None]
    h = np.zeros((H, W), 'f4') # froissures : arêtes droites, plus fortes par endroits
    for i in range(int(46 * froisse)): x, y, a = r.rand() * W, r.rand() * H, r.rand() * np.pi; d = (X - x) * np.sin(a) - (Y - y) * np.cos(a); s = (X - x) * np.cos(a) + (Y - y) * np.sin(a); L = r.uniform(.10, .45) * W; w = r.uniform(.03, .10) * W; h += r.choice([-1, 1]) * r.uniform(.3, 1) * np.clip(1 - np.abs(d) / w, 0, 1) * np.exp(-(s / L) ** 4)
    for kind, p, sg in plis: d = (Y - p * H if kind == 'h' else X - p * W) + (bruit(W, H, 5, 3, seed + 70)[...] - .5) * 3; h += sg * 2.6 * np.clip(1 - np.abs(d) / (.05 * W), 0, 1) ** 1.6; us = np.exp(-(d / 1.3) ** 2) * (.35 + .65 * b2); C *= (1 - .30 * us)[..., None]; C += (np.exp(-((d - 2.6) / 1.6) ** 2) * .06 * b2)[..., None]
    h = nd.gaussian_filter(h, 1.2); gx, gy = nd.sobel(h, 1), nd.sobel(h, 0); C *= (1 + np.clip(-(gx * .6 + gy * .8) * .16, -.16, .12))[..., None]; C *= (1 - .10 * np.clip(np.hypot(gx, gy) - .25, 0, 1))[..., None]
    if gris: l = C.mean(-1, keepdims=True); C = C * (1 - gris) + l * gris
    dn = np.minimum(np.minimum(X, W - 1 - X), np.minimum(Y, H - 1 - Y)) - dechire * bruit(W, H, 34, 4, seed + 90) - 6 * np.clip(bruit(W, H, 9, 3, seed + 91) - .74, 0, 1) * dechire; A = np.clip(dn + .5, 0, 1); C = C * (1 - .35 * np.exp(-np.clip(dn, 0, 99) / 1.6))[..., None] + .10 * np.exp(-np.clip(dn - 1, 0, 99) / 1.2)[..., None]
    I = np.concatenate([np.clip(C, 0, 1), A[..., None]], -1); Image.fromarray((I * 255 + .5).astype('u1'), 'RGBA').save(os.path.join(OUT, nom + '.webp'), quality=80, method=6, alpha_quality=60); g = h + .12 * nd.gaussian_filter(f, .8) + .5 * (b3 - .5); g = (g - np.percentile(g, .5)) / (np.percentile(g, 99.5) - np.percentile(g, .5)); Image.fromarray((g.clip(0, 1) * 255).astype('u1')).resize((W // 2, H // 2), Image.LANCZOS).save(os.path.join(OUT, nom + '_h.webp'), quality=60, method=6); print(nom, os.path.getsize(os.path.join(OUT, nom + '.webp')), os.path.getsize(os.path.join(OUT, nom + '_h.webp')))
papier('feuille', 600, 800, 3, (.90, .84, .715), [('h', .335, 1), ('h', .665, -1), ('v', .5, 1)], 1.0)
papier('gazette', 600, 800, 8, (.84, .80, .715), [('h', .5, 1), ('v', .5, -1)], 1.3, taches=9, rouille=30, dechire=9., gris=.35)

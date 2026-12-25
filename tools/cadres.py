"""Moulure dorée des cadres (sans raccord dans la longueur) : tex/dorure.jpg (couleur) et tex/dorure_n.jpg (R,V relief ; B rugosité).
En largeur : .36 m de moulure ; en hauteur : le profil, du bord de la toile (haut) vers le mur (bas)."""
import numpy as np, os
from PIL import Image
from scipy import ndimage as nd
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex'); W, H = 2048, 512; R = np.random.RandomState(4)
h = np.zeros((H, W), 'f4'); X, Y = np.meshgrid(np.arange(W), np.arange(H))
def dome(cx, cy, a, b, rot=0, amp=1., base=0., nerv=0): # petit volume bombé, posé par-dessus
    m = int(max(a, b)) + 3; x0, y0 = int(cx) - m, int(cy) - m; ys = np.arange(max(0, y0), min(H, y0 + 2 * m)); xs = np.arange(x0, x0 + 2 * m)
    if not len(ys): return
    gx, gy = np.meshgrid(xs, ys); dx, dy = gx - cx, gy - cy; c, s = np.cos(rot), np.sin(rot); u, v = (dx * c + dy * s) / a, (-dx * s + dy * c) / b; d = u * u + v * v; z = np.where(d < 1, base + amp * np.sqrt(np.clip(1 - d, 0, 1)) * (1 - nerv * np.exp(-(v / .16) ** 2)), 0).astype('f4'); ix = np.ix_(ys, xs % W); h[ix] = np.maximum(h[ix], z)
def courbe(P, r0, r1, amp0, amp1): # tige : volumes serrés le long d'une ligne
    P = np.array(P, float); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = int(L[-1] / 2.2) + 2
    for t in np.linspace(0, 1, n): x, y = np.interp(t * L[-1], L, P[:, 0]), np.interp(t * L[-1], L, P[:, 1]); r = r0 + (r1 - r0) * t; dome(x, y, r, r, 0, amp0 + (amp1 - amp0) * t)
def spirale(cx, cy, r, a0, tours, sens): t = np.linspace(0, 1, 60); a = a0 + sens * tours * 2 * np.pi * t; q = r * (1 - .86 * t); return np.stack([cx + np.cos(a) * q, cy + np.sin(a) * q], 1)
nb = 40 # perles contre la toile
for i in range(nb): dome((i + .5) * W / nb, 22, W / nb * .46, 15, 0, .62)
P = 3; pw = W / P
for i in range(P): # coquilles et rinceaux
    c = (i + .5) * pw; y0 = 88
    for k in range(-4, 5): a = k * .30; L = 104 - abs(k) * 7; dome(c + np.sin(a) * L * .60, y0 + np.cos(a) * L * .60, L * .52, 15 - abs(k) * .5, np.pi / 2 - a, 1.0 - abs(k) * .05, .1, .22)
    dome(c, y0 - 2, 25, 16, 0, 1.15, .1); dome(c, y0 + 128, 13, 10, 0, .8)
    for e in (-1, 1):
        S = spirale(c + e * 168, 142, 48, np.pi / 2 + e * .2, 1.35, -e); T = [[c + e * 60, 196], [c + e * 96, 210], [c + e * 132, 204], [S[0][0], S[0][1]]]; courbe(T, 7, 12, .5, .9); courbe(S, 12, 5, .9, .6); dome(S[-1][0], S[-1][1], 13, 13, 0, 1.05, .1)
        S2 = spirale(c + e * 268, 156, 40, -np.pi / 2 - e * .3, 1.2, e); courbe([[c + e * 170, 94], [c + e * 206, 88], [c + e * 238, 100], [S2[0][0], S2[0][1]]], 6, 10, .4, .85); courbe(S2, 10, 4, .85, .55); dome(S2[-1][0], S2[-1][1], 11, 11, 0, 1., .1)
        for q, (x, y, an, l) in enumerate([(108, 176, -2.2, 34), (128, 232, .7, 30), (214, 118, -.5, 30), (212, 190, .9, 36), (300, 104, -.9, 30), (318, 206, .8, 34), (236, 222, 1.6, 26)]): 
            for w_, o in ((1, 0), (.72, .5), (.72, -.5)): dome(c + e * (x + np.cos(an + o) * l * .5 * w_), y + np.sin(an + o) * l * .5 * w_, l * .55 * w_, l * .20, e * (an + o) if e > 0 else -(an + o), .72 * w_ + .1, .08, .25)
nb = 60 # perles et olives
for i in range(nb):
    x = (i + .5) * W / nb; dome(x, 300, *((W / nb * .46, 11) if i % 3 else (W / nb * .24, 12)), 0, .55 if i % 3 else .7)
g = 48 # godrons en biais
u = (X / W * g + (Y - 330) / 105 * .85) % 1; k = np.clip(np.minimum((Y - 332) / 14, (424 - Y) / 14), 0, 1); h = np.maximum(h, (np.sqrt(np.clip(1 - (u * 2 - 1) ** 2, 0, 1)) * .55 * np.sqrt(k)).astype('f4'))
for y, e, a in ((48, 7, .5), (60, 4, .3), (278, 6, .45), (322, 5, .4), (436, 9, .5), (456, 5, .25)): h = np.maximum(h, (a * np.sqrt(np.clip(1 - ((Y - y) / e) ** 2, 0, 1))).astype('f4')) # filets
W0 = lambda a, s: nd.gaussian_filter(a, s, mode=('nearest', 'wrap')); h = W0(h, 1.1)
def bruit(f, o=5, s=0):
    r = np.random.RandomState(s); t = np.zeros((H, W), 'f4'); a = 1.
    for i in range(o): n = f * 2 ** i; g_ = r.rand(max(2, n * H // W) + 3, n).astype('f4'); g_ = np.concatenate([g_, g_[:, :1]], 1); t += a * nd.map_coordinates(g_, [Y / H * (g_.shape[0] - 3) + 1, X / W * n], order=1, mode='grid-wrap'); a *= .55
    return (t - t.min()) / np.ptp(t)
b1, b2, b3 = bruit(8, 6, 1), bruit(30, 4, 2), bruit(16, 6, 3); ecl = np.clip((b3 - .70) * 16, 0, 1) * np.clip((b2 - .35) * 4, 0, 1); h2 = h - ecl * .22 + (b2 - .5) * .035
creux = np.clip((W0(h2, 11) - h2) * 3.4 + .16, 0, 1); arete = np.clip((h2 - W0(h2, 5)) * 5, 0, 1)
C = lambda *c: np.array(c, 'f4')[None, None]; m = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]
col = m(C(.50, .305, .085), C(.63, .42, .145), b1); col = m(col, C(.36, .20, .055), np.clip(b2 * 1.6 - .7, 0, 1) * .6); col = m(col, C(.33, .085, .040), np.clip(arete * 1.5 - .45, 0, 1) * np.clip(b3 * 2.2 - .75, 0, 1) * .75); col = m(col, C(.66, .60, .48), ecl * np.clip(b1 * 3 - 1.2, 0, 1) * .8); col = m(col, C(.24, .11, .045), ecl * .6); col = m(col, C(.040, .026, .013), np.clip(creux * 1.25, 0, 1) * .88); col *= (.86 + .28 * b2)[..., None]; bas = np.clip((Y - 452) / 40, 0, 1); col = m(col, C(.085, .050, .024), bas * .85)
ru = np.clip(.36 + .42 * creux + .18 * b2 + .25 * ecl + .3 * bas - .10 * arete, .12, 1)
ech = .36 / W; gx, gy = nd.sobel(W0(h2, .8), 1, mode='wrap') / 8, nd.sobel(W0(h2, .8), 0) / 8; k = .0042 / ech; nx, ny = -gx * k, gy * k; l = np.sqrt(nx * nx + ny * ny + 1); N = np.stack([nx / l * .5 + .5, ny / l * .5 + .5, ru / 1.25], -1)
srgb = np.where(col <= .0031308, col * 12.92, 1.055 * np.clip(col, 1e-6, 1) ** (1 / 2.4) - .055)
sv = lambda a, n, q: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).resize((1024, 256), Image.LANCZOS).save(os.path.join(OUT, n), quality=q, subsampling=0); sv(srgb, 'dorure.jpg', 86); sv(N, 'dorure_n.jpg', 88); print('moyenne', col.mean((0, 1)).round(3))

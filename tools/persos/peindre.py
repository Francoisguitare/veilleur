"""Transforme une image de synthèse en vraie peinture à l'huile : touches posées couche après couche (grosses brosses, puis fines),
orientées par les formes, avec leur relief ; puis toile, craquelures, vernis jauni.
python peindre.py entrée.png sortie.webp [clé=valeur…]"""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
G = lambda a, s: nd.gaussian_filter(a, (s, s, 0) if a.ndim == 3 else s, mode='nearest')
def bruit(h, w, f, oct=4, seed=0):
    r = np.random.RandomState(seed); o = np.zeros((h, w), 'f4'); k = 1.; t = 0
    for i in range(oct):
        n = max(2, int(round(f * 2 ** i))); g = r.rand(int(n * h / w) + 3, n + 3).astype('f4'); z = nd.zoom(g, ((h + 8) / (g.shape[0] - 2), (w + 8) / (g.shape[1] - 2)), order=3)[:h, :w]; o += z * k; t += k; k *= .5
    return o / t
def brosses(r, L, n_ang=36, var=4, seed=0, poil=1.):
    """banque de touches : masque et relief d'une brosse de rayon r, touche longue de L"""
    R = np.random.RandomState(seed); S = {}
    for v in range(var):
        H = int(np.ceil(r)) + 2; W = int(np.ceil(L / 2 + r)) + 2; k = 2; y, x = np.mgrid[-H * k:H * k + 1, -W * k:W * k + 1] / k
        stre = nd.gaussian_filter1d(R.rand(H * 2 * k + 1), .7 * k * max(1, r / 10)); stre = (stre - stre.min()) / (np.ptp(stre) + 1e-6); tr = stre[:, None] * np.ones(x.shape[1]); wob = nd.gaussian_filter(R.rand(*x.shape), (1, 9 * k)); wob = (wob - wob.min()) / (np.ptp(wob) + 1e-6)
        ends = (L / 2) * (1 - .30 * (stre[:, None] - .5) * poil); u = np.clip((ends - np.abs(x)) / (r * .55) + 1, 0, 1); e = np.clip((r * (.92 + .16 * wob) - np.abs(y)) / (r * .22 + .6), 0, 1); m = u * e * (.72 + .28 * np.clip(tr * 1.3 + wob * .5 - .2 * poil, 0, 1)); fin = np.clip((x / L + .5), 0, 1); m *= 1 - .45 * poil * fin * (tr < .45); h = (.35 + .65 * tr) * m + .55 * np.exp(-((np.abs(y) - r * .85) / (r * .16 + .4)) ** 2) * m
        for a in range(n_ang):
            t = a / n_ang * 180; mm = nd.rotate(m, t, reshape=True, order=1); hh = nd.rotate(h, t, reshape=True, order=1); mm = nd.zoom(nd.uniform_filter(mm, k), 1 / k, order=1); hh = nd.zoom(nd.uniform_filter(hh, k), 1 / k, order=1); S[a, v] = (np.clip(mm, 0, 1).astype('f4')[..., None], np.clip(hh, 0, 1).astype('f4'))
    return S, n_ang, var
def kuwahara(I, r=4):
    """lissage qui garde les contours nets"""
    I = I.astype('f4'); h, w, _ = I.shape; best = np.full((h, w), 1e9, 'f4'); out = I.copy(); m = nd.uniform_filter(I, (r + 1, r + 1, 0)); v = (nd.uniform_filter(I * I, (r + 1, r + 1, 0)) - m * m).sum(-1); o = (r + 1) // 2
    for dy in (-o, 0, o):
        for dx in (-o, 0, o):
            if dx == dy == 0: continue
            vv = np.roll(v, (dy, dx), (0, 1)); k = vv < best; best = np.where(k, vv, best); out = np.where(k[..., None], np.roll(m, (dy, dx), (0, 1)), out)
    return out
def peindre(src, seed=1, couches=((26, 90, .9), (13, 46, .9), (7, 24, .85), (4, 13, .8), (2.4, 8, .75)), detail=None, fin=.45, vernis=1., craq=.55, relief=1., toile=.5, vieux=1., chaud=1., sombre=1.):
    R = np.random.RandomState(seed); src = src.astype('f4'); h, w, _ = src.shape; ku = kuwahara(src, 5); C = np.ones_like(src) * np.array([.16, .11, .07], 'f4') + (bruit(h, w, 5, 4, seed)[..., None] - .5) * .1; Hh = np.zeros((h, w), 'f4'); lum = src @ np.array([.3, .59, .11], 'f4')
    fx, fy = bruit(h, w, 2.2, 2, seed + 5) - .5, bruit(h, w, 2.2, 2, seed + 6) - .5
    for li, (r, L, op) in enumerate(couches):
        ref = G(ku if li < 3 else src * .5 + ku * .5, r * .42); g = G(lum, r * .5 + .8); gx, gy = nd.sobel(g, 1), nd.sobel(g, 0); s = r * 1.1 + 2; Jxx, Jyy, Jxy = G(gx * gx, s), G(gy * gy, s), G(gx * gy, s); ang = .5 * np.arctan2(2 * Jxy, Jxx - Jyy) + np.pi / 2; coh = np.sqrt((Jxx - Jyy) ** 2 + 4 * Jxy ** 2) / (Jxx + Jyy + 1e-7); fort = np.clip(np.sqrt(Jxx + Jyy) * 14, 0, 1) * coh; flo = np.arctan2(fy, fx); cx = np.cos(2 * ang) * fort + np.cos(2 * flo) * (1 - fort) * .5; cy = np.sin(2 * ang) * fort + np.sin(2 * flo) * (1 - fort) * .5; ang = .5 * np.arctan2(cy, cx)
        S, na, nv = brosses(r, L, seed=seed * 7 + li, poil=1. if li < 3 else .7); st = r * (1.05 if li else .9); ys, xs = np.mgrid[0:h + st:st, 0:w + st:st]; ys = (ys + R.uniform(-.6, .6, ys.shape) * st).ravel(); xs = (xs + R.uniform(-.6, .6, xs.shape) * st).ravel(); o = R.permutation(len(xs)); xs, ys = xs[o].clip(0, w - 1).astype(int), ys[o].clip(0, h - 1).astype(int)
        err = nd.uniform_filter(np.abs(C - ref).sum(-1), int(r * 1.5) + 1); T = [0, .055, .06, .055, .05][min(li, 4)]; col = ref[ys, xs]; jit = R.normal(0, 1, (len(xs), 1)) * .022 + R.normal(0, 1, (len(xs), 3)) * .010; col = np.clip(col * (1 + jit * (1.6 if li < 2 else .8)), 0, 1); A = ang[ys, xs] + R.normal(0, .16 if li < 3 else .08, len(xs)); n = 0; dt = detail[ys, xs] if detail is not None else np.ones(len(xs)); rv, rr = R.randint(nv, size=len(xs)), R.rand(len(xs))
        for i in range(len(xs)):
            x, y = xs[i], ys[i]
            if li and err[y, x] < T * (1.6 - dt[i] * .9): continue
            if li >= 3 and dt[i] < .35 and rr[i] > .35: continue
            m, hh = S[int(round(-A[i] / np.pi * na)) % na, rv[i]]; H, W = hh.shape; y0, x0 = y - H // 2, x - W // 2; a0, b0, a1, b1 = max(0, y0), max(0, x0), min(h, y0 + H), min(w, x0 + W)
            if a1 <= a0 or b1 <= b0: continue
            sl = (slice(a0, a1), slice(b0, b1)); ms = m[a0 - y0:a1 - y0, b0 - x0:b1 - x0] * op; hs = hh[a0 - y0:a1 - y0, b0 - x0:b1 - x0]; c = C[sl]; c += (col[i] - c) * ms; q = Hh[sl]; q += (hs * min(1, r / 9) * (.55 + .45 * lum[y, x]) - q * .6) * ms[..., 0]; n += 1
    # les détails fins (yeux, bouche) reposés au petit pinceau
    D = (detail if detail is not None else np.ones((h, w), 'f4'))[..., None]; C = C * (1 - fin * D) + (src * .55 + kuwahara(src, 2) * .45) * fin * D
    # relief éclairé d'en haut à gauche
    H2 = nd.gaussian_filter(Hh, .7); gx, gy = nd.sobel(H2, 1), nd.sobel(H2, 0); li = (-gx * .7 - gy * .9) * .10 * relief; C = C * (1 + li[..., None] * .9) + np.clip(li, 0, 1)[..., None] * .10
    y, x = np.mgrid[0:h, 0:w]
    if toile: we = (np.sin(x * 2 * np.pi / 3.6) * np.cos(y * np.pi / 3.6) + np.sin(y * 2 * np.pi / 3.6) * np.cos(x * np.pi / 3.6)) * .5; C *= (1 + we * .035 * toile * (1 - np.clip(Hh, 0, 1) * .7))[..., None]
    if craq: # craquelures : bords des cellules, plus serrées dans les clairs
        P = R.rand(int(h * w / 520), 2) * [h, w]; from_ = np.ones((h, w), bool); 
        from scipy.spatial import cKDTree
        wx, wy = (bruit(h, w, 14, 3, seed + 9) - .5) * 26, (bruit(h, w, 14, 3, seed + 10) - .5) * 26; d, _ = cKDTree(P).query(np.stack([(y + wy).ravel(), (x + wx).ravel()], 1), k=2); e = (d[:, 1] - d[:, 0]).reshape(h, w); f = np.clip(1.15 - e / 1.1, 0, 1); ou = np.clip((bruit(h, w, 4, 3, seed + 11) - .46) * 6, 0, 1); f = f * ou; C *= (1 - f * .42 * craq)[..., None]; C += (np.roll(f, (1, 1), (0, 1)) * .035 * craq)[..., None]
    # vernis : jaune, plus sombre vers les bords et dans les creux ; un peu de poussière
    if vernis: C = np.clip(C, 0, 1); C = C * (1 - .30 * vernis) + C * np.array([1.05, .93, .70], 'f4') * .30 * vernis + np.array([.020, .013, .004], 'f4') * vernis
    b = np.minimum(np.minimum(x, w - 1 - x) / w, np.minimum(y, h - 1 - y) / h); C *= (1 - vieux * .42 * np.exp(-b / .045) - vieux * .16 * np.exp(-b / .16))[..., None]; C *= (1 - vieux * .10 * (bruit(h, w, 3, 4, seed + 20) - .35))[..., None]
    return np.clip(C, 0, 1), Hh
def fond_portrait(rgba, ton=(.120, .098, .066), halo=(.205, .160, .100), cx=.40, cy=.36, seed=3):
    h, w = rgba.shape[:2]; y, x = np.mgrid[0:h, 0:w]; d = np.hypot((x / w - cx) * 1.05, (y / h - cy) * .92); k = np.exp(-(d / .42) ** 2) * (.75 + .5 * bruit(h, w, 3, 4, seed)); f = np.array(ton)[None, None] * (1 - k[..., None]) + np.array(halo)[None, None] * k[..., None]; f = f * (.72 + .56 * bruit(h, w, 5, 4, seed + 1))[..., None]; a = rgba[..., 3:]; o = nd.shift(nd.gaussian_filter(a[..., 0], 26), (14, 20)); f = f * (1 - .45 * o)[..., None]; bas = np.clip((y / h - .60) / .5, 0, 1); im = rgba[..., :3] * a + f * (1 - a); return im * (1 - .45 * bas ** 1.4)[..., None]
def visage_detail(h, w, cy=.36, cx=.5, ry=.20, rx=.21): y, x = np.mgrid[0:h, 0:w]; d = np.hypot((x / w - cx) / rx, (y / h - cy) / ry); return np.clip(1.55 - d, .12, 1).astype('f4')
if __name__ == '__main__':
    a, b, *K = sys.argv[1:]; K = {k: eval(v) for k, v in (z.split('=') for z in K)}; K_ = {k: K.pop(k) for k in ('q', 'relief_f') if k in K}; I = np.asarray(Image.open(a).convert('RGBA')).astype('f4') / 255; fd = {k: K.pop(k) for k in ('ton', 'halo', 'cx', 'cy') if k in K}; src = fond_portrait(I, **fd) if I[..., 3].min() < .5 else I[..., :3]; det = visage_detail(*src.shape[:2]) if K.pop('visage', I[..., 3].min() < .5) else None; o, H = peindre(src, detail=det, **K); q_ = K_.get('q', 84); im = Image.fromarray((o * 255 + .5).astype('u1')); im.save(b, quality=q_, method=6)
    if K_.get('relief_f'): h_ = nd.gaussian_filter(H, .8); h_ = (h_ - np.percentile(h_, 1)) / (np.percentile(h_, 99.7) - np.percentile(h_, 1)); Image.fromarray((h_.clip(0, 1) * 255).astype('u1')).resize((o.shape[1] // 2, o.shape[0] // 2), Image.LANCZOS).save(b.replace('.webp', '_h.webp'), quality=62, method=6)
    print(b, o.shape, os.path.getsize(b))

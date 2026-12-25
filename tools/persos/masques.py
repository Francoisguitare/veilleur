"""Masques en vrai relief : porcelaine de sommeil (3 visages d'enfant endormis), masque de Pierrot, grand masque doré du théâtre.
python masques.py porcelaine0 porcelaine1 porcelaine2 pierrot or -> art/masque_<nom>.webp (couleur + découpe) et _h.webp (relief)"""
import sys, os, numpy as np, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh, bl, cloth
from mathutils import Vector; from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
ART = os.environ.get('ART', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art/')); G = nd.gaussian_filter
def les2(a, k): return {f'{d}/{s}-{a.split("/")[1]}': k for d in (a.split('/')[0],) for s in 'lr'}
U = 'expression/units/caucasian/'; CLOS = {U + 'eye-left-closure': 1., U + 'eye-right-closure': 1.}
def bruit(h, w, f, oct=4, seed=0):
    r = np.random.RandomState(seed); o = np.zeros((h, w), 'f4'); k = 1.; t = 0
    for i in range(oct): n = max(2, int(round(f * 2 ** i))); g = r.rand(int(n * h / w) + 3, n + 3).astype('f4'); o += nd.zoom(g, ((h + 8) / (g.shape[0] - 2), (w + 8) / (g.shape[1] - 2)), order=3)[:h, :w] * k; t += k; k *= .5
    return o / t
class Tete:
    """relief d'un visage vu de face : profondeur (m) sur une grille ; repères : yeux, bouche, menton, front"""
    def __init__(s, gender, ages, extra, W=.20, HH=.25, n=(640, 800), vide=1):
        v = bl.B2(mh.body(gender, ages, extra=extra)); g = lambda q: v[mh.groupverts(q)].mean(0); s.oe, s.bo = g('joint-l-eye'), g('joint-mouth').copy(); lv = lambda q: (lambda i: v[i][np.abs(v[i][:, 0]) < .009])(mh.target('mouth/mouth-' + q + '-volume-incr')[0]); a_, b_ = lv('upperlip'), lv('lowerlip'); av = lambda q: q[q[:, 1] < q[:, 1].min() + .006]; s.bo[2] = (av(a_)[:, 2].min() + av(b_)[:, 2].max()) / 2; print('bouche', round(float(s.oe[2] - s.bo[2]), 4)); F, _ = cloth.gfaces(['body']); hd = v[:, 2] > g('joint-neck')[2] - .02; F = [f for f in F if hd[f].all()]; T = BVHTree.FromPolygons([Vector(p) for p in v], F); s.top = v[mh.body_idx(), 2].max(); s.zc = (s.oe[2] + s.bo[2]) / 2 + .004; s.W, s.HH = W, HH; q = 2; nx, nz = n[0] // q, n[1] // q; D = np.full((nz, nx), np.nan, 'f4'); y0 = v[:, 1].min() - .1
        for j in range(nz):
            z = s.zc + HH * (.5 - (j + .5) / nz)
            for i in range(nx):
                h = T.ray_cast(Vector((W * ((i + .5) / nx - .5), y0, z)), Vector((0, 1, 0)), 1.)
                if h[0]: D[j, i] = -h[0][1]
        m = np.isnan(D); ix = nd.distance_transform_edt(m, return_distances=False, return_indices=True); D = D[tuple(ix)]; s.D = nd.zoom(G(D, .8), q, order=1); s.D -= np.percentile(s.D, 50); s.n = n; h, w = s.D.shape; s.X = (np.arange(w) + .5) / w * W - W / 2; s.Z = s.zc + HH * (.5 - (np.arange(h) + .5) / h); s.X, s.Z = np.meshgrid(s.X.astype('f4'), s.Z.astype('f4')); s.px = w / W; e = np.exp(-((s.Z - s.bo[2]) / .0085) ** 4) * np.exp(-(s.X / .034) ** 4); c = G(nd.grey_closing(s.D, (int(.007 * s.px), int(.007 * s.px))), 2.2); s.D = s.D * (1 - e) + c * e
    def p(s, x, z): return (x + s.W / 2) * s.px, (s.zc + s.HH / 2 - z) * s.px
def forme(t, bas=.030, haut=.052, lar=.064, men=.62):
    """découpe : ovale, menton plus étroit. Renvoie la distance (m) au bord, positive dedans"""
    z0, z1 = t.bo[2] - bas, t.oe[2] + haut; zc, h = (z0 + z1) / 2, (z1 - z0) / 2; v = (t.Z - zc) / h; a = lar * np.sqrt(np.clip(1 - np.abs(v) ** 2.3, 0, 1)) * np.where(v < 0, 1 - (1 - men) * np.abs(v) ** 2.2, 1); m = np.abs(t.X) < a; d = nd.distance_transform_edt(m) - nd.distance_transform_edt(~m); return G(d.astype('f4'), 2.) / t.px, (z0, z1)
def trace(t, L, k=2):
    h, w = t.D.shape; M = Image.new('L', (w * k, h * k), 0); d = ImageDraw.Draw(M)
    for P, e in L:
        P = np.array([t.p(*q) for q in P]) * k; n = len(P); e = np.asarray(e if np.ndim(e) else [e] * n, float) * t.px * k
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.linspace(0, s[-1], max(4, int(s[-1] / 1.5))); Q = np.stack([np.interp(q, s, P[:, i]) for i in (0, 1)], 1); E = np.interp(q, s, e)
        for (x, y), r in zip(Q, E): d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return np.asarray(M.resize((w, h), Image.LANCZOS), 'f4') / 255
def plein(t, P, k=2): h, w = t.D.shape; M = Image.new('L', (w * k, h * k), 0); ImageDraw.Draw(M).polygon([(a * k, b * k) for a, b in (t.p(*q) for q in P)], fill=255); return np.asarray(M.resize((w, h), Image.LANCZOS), 'f4') / 255
def craquele(h, w, pas, seed): # réseau de fêlures de l'émail
    r = np.random.RandomState(seed); n = int(w * h / pas ** 2); P = r.rand(n, 2) * [w, h]; y, x = np.mgrid[0:h, 0:w].astype('f4'); a, b = bruit(h, w, 14, 3, seed + 1) - .5, bruit(h, w, 14, 3, seed + 2) - .5; d, _ = cKDTree(P).query(np.stack([(x + a * pas * 1.2).ravel(), (y + b * pas * 1.2).ravel()], 1), k=2, workers=2); return np.exp(-((d[:, 1] - d[:, 0]).reshape(h, w) / 1.15) ** 2).astype('f4')
def fele(h, w, p0, ang, L, seed, br=2): # grande fêlure ramifiée
    r = np.random.RandomState(seed); M = Image.new('L', (w * 2, h * 2), 0); d = ImageDraw.Draw(M)
    def go(x, y, a, l, e, k):
        n = int(l / 9)
        for i in range(n): a += r.normal(0, .30); q = 9 * r.uniform(.6, 1.4); X, Y = x + math.cos(a) * q, y + math.sin(a) * q; d.line([(x * 2, y * 2), (X * 2, Y * 2)], fill=255, width=max(1, int(e * 2 * (1 - i / n * .8)))); x, y = X, Y; (k and r.rand() < .10) and go(x, y, a + r.choice([-1, 1]) * r.uniform(.5, 1.), l * .4, e * .6, k - 1)
    go(*p0, ang, L, 1.6, br); return np.asarray(M.resize((w, h), Image.LANCZOS), 'f4') / 255
def sort(nom, I, al, H, dim=(512, 640), q=88):
    """couleur + découpe ; _h : détail fin (bosselage) ; _f : forme générale, 64 × 80, en dixièmes de millimètre… sur 8 bits"""
    f = ART + 'masque_' + nom; o = np.dstack([I.clip(0, 1), al.clip(0, 1)]); im = Image.fromarray((o * 255 + .5).astype('u1')).resize(dim, Image.LANCZOS); im.save(f + '.webp', quality=q, method=6, exact=True); k = H.shape[1] / 640; S = G(H, 6 * k); D = np.clip((H - S) / .0032, -1, 1); Image.fromarray((D * 127 + 128).astype('u1')).resize(dim, Image.LANCZOS).save(f + '_h.webp', quality=90, method=6); h1 = float(S.max()); q_ = np.asarray(Image.fromarray(S).resize((64, 80), Image.BOX)); q_ = (np.clip(q_ / h1, 0, 1) * 65535).round().astype('i4'); Image.fromarray(np.dstack([q_ >> 8, q_ & 255, q_ * 0]).astype('u1')).save(f + '_f.webp', lossless=True, method=6); print(nom, [os.path.getsize(f + e + '.webp') // 100 / 10 for e in ('', '_h', '_f')], 'Ko ; relief', round(h1, 4), 'm')
def bombe(t, d, ep=.020, bord=.007): # le visage sort du plan du masque, le bord s'arrondit
    D = G(t.D, 1.6); b = d > .002; D = D - np.percentile(D[b], 3); k = np.clip(d / bord, 0, 1); k = np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)); return (np.clip(D, -.004, 1) + ep) * k
SOMMEIL = {**CLOS, 'head/head-round': .3, **les2('cheek/cheek-volume-incr', .5), 'nose/nose-volume-decr': .35, 'nose/nose-point-up': .3, 'mouth/mouth-scale-horiz-decr': .5, 'mouth/mouth-cupidsbow-incr': .6, 'mouth/mouth-lowerlip-volume-incr': .4}
def visage_peint(t, d, I, seed, pau, bouche, sourcil, cils=9, tristesse=0., larme=0, coeur=0):
    """paupières closes, cils, sourcils et petite bouche peints au pinceau fin"""
    ex, ez, bz = abs(t.oe[0]), t.oe[2], t.bo[2]; r = np.random.RandomState(seed); L, S = [], []
    for e in (-1, 1):
        a = np.linspace(-1, 1, 25); lx = .0125; P = [(e * ex + e * u * lx, ez - .0035 - .0042 * (1 - u * u) + .0012 * u) for u in a]; L.append((P, [.00028 + .00042 * (1 - abs(u) ** 2) + .0002 * max(0, u) for u in a]))
        for u in np.linspace(-.85, 1.0, cils): x, z = e * ex + e * u * lx, ez - .0035 - .0042 * (1 - u * u) + .0012 * u; an = -math.pi / 2 + (u * .62); l = .0034 * (.8 + .5 * max(0, u)) * r.uniform(.9, 1.1); q = np.linspace(0, 1, 7); L.append(([(x + e * math.cos(an) * l * k + e * .0009 * k * k, z + math.sin(an) * l * k + .0010 * k * k) for k in q], [.00034 * (1 - k * .8) for k in q]))
        q = np.linspace(0, 1, 30); S.append(([(e * (ex - .0135 + .030 * k), ez + .0165 + .0065 * math.sin(math.pi * min(1, k * .86 + .10)) - .0045 * k + tristesse * (.006 * (1 - k))) for k in q], [.00022 + .00085 * math.sin(math.pi * k ** .75) for k in q]))
    m = trace(t, L); I = I * (1 - m[..., None] * .94) + np.array(pau, 'f4') * m[..., None] * .94; m = trace(t, S); m = m * (.62 + .38 * bruit(*m.shape, 60, 2, seed)); I = I * (1 - m[..., None] * .85) + np.array(sourcil, 'f4') * m[..., None] * .85
    w = .0098 if coeur else .0104; u = np.linspace(-1, 1, 41); cen = bz + .0006; ha = [cen + .0050 * (1 - abs(x) ** 1.5) - .0016 * math.exp(-(x / .16) ** 2) + .0003 for x in u]; ba = [cen - .0062 * (1 - abs(x) ** 2.1) for x in u]; P = [(x * w, z) for x, z in zip(u, ha)] + [(x * w, z) for x, z in zip(u[::-1], ba[::-1])]
    if coeur: th = np.linspace(0, 2 * np.pi, 60); P = [(.0072 * math.sin(k) ** 3, bz + .0004 + .0066 * (.8125 * math.cos(k) - .3125 * math.cos(2 * k) - .125 * math.cos(3 * k) - .0625 * math.cos(4 * k)) * 1.15) for k in th]
    m = G(plein(t, P), .9); h, W_ = m.shape; m = m * (.86 + .14 * bruit(h, W_, 40, 3, seed + 3)); I = I * (1 - m[..., None] * .92) + np.array(bouche, 'f4') * (.80 + .45 * np.clip((t.Z - bz) / .012 * -1 + .4, 0, 1))[..., None] * m[..., None] * .92; m = trace(t, [([(x * w * .93, bz + .0003 + .0009 * math.cos(x * 3.1)) for x in u], [.00012 + .00030 * (1 - x * x) for x in u])]); I = I * (1 - m[..., None] * .8) + np.array((.10, .02, .02), 'f4') * m[..., None] * .8
    if larme: th = np.linspace(0, 2 * np.pi, 50); m = plein(t, [(ex + .0040 * math.sin(k) * math.sin(k / 2) * 1.2, ez - .026 + .0095 * math.cos(k)) for k in th]); I = I * (1 - m[..., None] * .95) + np.array((.03, .03, .045), 'f4') * m[..., None] * .95
    return I
def patine(I, H, d, seed, crasse=(.16, .10, .06), k=1.):
    """creux encrassés, arêtes frottées, bord de biscuit nu"""
    h, w = H.shape; px = w / .20; c = (G(H, 9) - H) * 300; cr = np.clip(c, 0, 1) ** .8; n = bruit(h, w, 7, 5, seed); a = np.clip(cr * (.55 + .7 * n) * k + np.clip(.35 - d / .012, 0, .35) * (.5 + n) + np.clip(n - .60, 0, 1) * .8 * k, 0, .85)[..., None]; I = I * (1 - a) + np.array(crasse, 'f4') * a; return I
def eclats(I, d, H, seed, n=7):
    r = np.random.RandomState(seed); h, w = d.shape; y, x = np.mgrid[0:h, 0:w].astype('f4'); nz = bruit(h, w, 40, 3, seed + 5); yy, xx = np.nonzero(np.abs(d) < .0012); al = np.clip(d * w / .20 + .5, 0, 1)
    for i in range(n):
        j = r.randint(len(xx)); q = r.uniform(5, 21) * (1.6 if i == 0 else 1); e = np.hypot((x - xx[j]), (y - yy[j]) * r.uniform(.8, 1.3)) / q + (nz - .5) * 1.1; m = np.clip((1 - e) * 5, 0, 1); ri = np.exp(-((e - 1) / .10) ** 2); I = I * (1 - m[..., None]) + (np.array((.60, .55, .47), 'f4') * (.72 + .5 * nz)[..., None]) * m[..., None]; I = I * (1 - .5 * ri[..., None]); H = H - m * .0016
        if i < 2: al = np.minimum(al, np.clip((e - .52) * 6, 0, 1))
    return I, H, al
def porcelaine(k):
    A = [dict(ages={'child': .8, 'baby': .2}, gender=1., extra=SOMMEIL), dict(ages={'child': 1.}, gender=0., extra={**SOMMEIL, 'head/head-oval': .5, 'head/head-round': 0}), dict(ages={'child': .6, 'baby': .4}, gender=1., extra={**SOMMEIL, 'head/head-round': .6})][k]; t = Tete(**A); d, _ = forme(t, .027, .050, .0555, .70); H = bombe(t, d); h, w = H.shape; n, n2 = bruit(h, w, 4, 5, 40 + k), bruit(h, w, 30, 3, 50 + k); ton = np.array([(.80, .755, .665), (.785, .75, .68), (.81, .745, .64)][k], 'f4'); I = ton * (.90 + .20 * n)[..., None]
    ex, ez = abs(t.oe[0]), t.oe[2]
    for e in (-1, 1): m = np.exp(-(((t.X - e * ex * 1.32) / .0135) ** 2 + ((t.Z - (ez - .0265)) / .0115) ** 2)) * (.8 + .4 * n2); I = I * (1 - .52 * m[..., None]) + np.array((.76, .33, .27), 'f4') * .52 * m[..., None]; m = np.exp(-(((t.X - e * ex) / .015) ** 2 + ((t.Z - (ez + .003)) / .0075) ** 2)); I = I * (1 - .20 * m[..., None]) + np.array((.50, .36, .34), 'f4') * .20 * m[..., None]
    I = visage_peint(t, d, I, 60 + k, (.10, .065, .05), (.58, .19, .16), [(.20, .12, .07), (.13, .08, .06), (.30, .19, .10)][k]); c = craquele(h, w, 30, 70 + k) * np.clip((bruit(h, w, 3, 3, 80 + k) - .36) * 3.2, 0, 1); I *= (1 - .36 * c)[..., None] ** np.array((.8, 1, 1.25), 'f4'); H = H - c * .00010; f = fele(h, w, [(w * .60, h * .12), (w * .28, h * .30), (w * .70, h * .82)][k], [1.9, .5, -2.4][k], [330, 250, 300][k], 90 + k); I = I * (1 - .88 * f[..., None]) + np.array((.07, .045, .035), 'f4') * .88 * f[..., None]; H = H - G(f, .8) * .0009
    for e in (-1, 1): q = np.hypot(t.X - e * .0480, t.Z - (ez + .006)); m = np.clip((.0021 - q) * t.px, 0, 1); ri = np.exp(-((q - .0026) / .0006) ** 2); I = I * (1 - m[..., None] * .97) * (1 - .4 * ri[..., None]); H = H - m * .003
    I = patine(I, H, d, 100 + k); I, H, al = eclats(I, d, H, 110 + k); sort('p%d' % k, I, al, H)
def porcelaine0(): porcelaine(0)
def porcelaine1(): porcelaine(1)
def porcelaine2(): porcelaine(2)
def pierrot():
    t = Tete(1., {'young': 1.}, {**CLOS, 'head/head-oval': .6, 'nose/nose-volume-decr': .3, 'mouth/mouth-scale-horiz-decr': .8, U + 'eyebrows-left-inner-up': .7, U + 'eyebrows-right-inner-up': .7}, W=.22, HH=.275); d, _ = forme(t, .040, .062, .066, .68); H = bombe(t, d, .020, .008); h, w = H.shape; n = bruit(h, w, 4, 5, 7); I = np.array((.83, .81, .755), 'f4') * (.90 + .20 * n)[..., None]; ex, ez = abs(t.oe[0]), t.oe[2]
    for e in (-1, 1): m = np.exp(-(((t.X - e * ex) / .017) ** 2 + ((t.Z - (ez + .002)) / .011) ** 2)) * .42; I = I * (1 - m[..., None]) + np.array((.10, .11, .14), 'f4') * m[..., None]
    I = visage_peint(t, d, I, 5, (.03, .03, .04), (.62, .05, .05), (.03, .03, .035), 0, 1.3, 1, 1); c = craquele(h, w, 46, 9) * np.clip((bruit(h, w, 3, 3, 8) - .38) * 3, 0, 1); I *= (1 - .34 * c)[..., None]; f = fele(h, w, (w * .22, h * .22), .9, 260, 14); I = I * (1 - .85 * f[..., None]); H = H - G(f, .8) * .0009 - c * .0001; I = patine(I, H, d, 11, (.14, .12, .10)); I, H, al = eclats(I, d, H, 13, 5); sort('pierrot', I, al, H)
def dore():
    """soleil de théâtre : visage mi-rire mi-larmes, au centre d'une gloire de rayons, bois sculpté et doré à la feuille"""
    B = {'head/head-oval': .5, 'nose/nose-scale-vert-incr': .2, 'nose/nose-volume-decr': .2, 'chin/chin-height-incr': .1}; n = (640, 800); r_ = {**B, U + 'mouth-corner-puller': 1., U + 'mouth-upward-retraction': .5, U + 'mouth-open': .55, 'mouth/mouth-laugh-lines-in': .8, U + 'eyebrows-left-up': .6, U + 'eyebrows-right-up': .6, **les2('cheek/cheek-volume-incr', .8), U + 'eye-left-slit': .5, U + 'eye-right-slit': .5}; p_ = {**B, 'mouth/mouth-angles-down': 1., U + 'mouth-depression': .9, U + 'mouth-open': .55, U + 'eyebrows-left-inner-up': 1., U + 'eyebrows-right-inner-up': 1., U + 'eyebrows-left-down': .3, U + 'eyebrows-right-down': .3}
    a, b = Tete(0., {'young': 1.}, r_, .24, .30, n), Tete(0., {'young': 1.}, p_, .24, .30, n); k = 1 / (1 + np.exp(a.X / .0022)); fa, _ = forme(a, .034, .058, .063, .62); fb, _ = forme(b, .034, .058, .063, .62); d = fa; F = lambda t: G(t.D, 1.4) - np.percentile(t.D[d > .002], 3); f = F(a) * k + F(b) * (1 - k); ez = a.oe[2] * .5 + b.oe[2] * .5; ex = abs(a.oe[0]); trou = np.zeros_like(f)
    for e, t in ((-1, a), (1, b)):
        u = (t.X - e * ex) / .0165; c = 1 if e < 0 else -1; m = np.clip((1 - np.abs(u) ** 2.2) * .0072 - np.abs(t.Z - (ez - .001) - c * .0034 * (1 - u * u) + c * .0014 + (0 if e < 0 else -.0024 * -u * 1)), -.01, .01); m = np.where(np.abs(u) < 1, m, -.01); trou = np.maximum(trou, np.clip(m * t.px * .6, 0, 1)); f = f + np.exp(-((m + .0022) / .0014) ** 2) * .0022
    th = np.arctan2(a.Z - (ez - .012), a.X); bz = (a.bo[2] + b.bo[2]) / 2
    for e, t, c in ((-1, a, 1), (1, b, -1)): # bouche : grand arc de rire d'un côté, de larmes de l'autre
        u = np.clip((t.X * e) / .029, 0, 1); mi = bz + (.0175 * u ** 1.6 - .0045 if c > 0 else -.0165 * u ** 1.7 + .0035); ep = .0082 * np.sqrt(np.clip(1 - u ** 2.4, 0, 1)); m = np.where((t.X * e >= -.0004) & (t.X * e < .029), ep - np.abs(t.Z - mi), -.01); trou = np.maximum(trou, np.clip(m * t.px * .6, 0, 1)); f = f + np.exp(-((m + .0026) / .0016) ** 2) * .0032 * (t.X * e >= -.0004)
    trou = G(trou, .7); f = f + .0032 * np.exp(-((a.X) / .0009) ** 2) * -1; kx = np.clip(d / .008, 0, 1); kx = np.sqrt(np.clip(1 - (1 - kx) ** 2, 0, 1)); visage = (np.clip(f, -.004, 1) + .026) * kx; X, Z = a.X, a.Z - (ez - .012); R = np.hypot(X, Z * .93); al = np.zeros_like(f); ray = np.zeros_like(f); N = 32
    for i in range(N): # rayons droits et flammes en alternance
        q = 2 * np.pi * i / N + np.pi / N * 0; L = .1185 if i % 2 == 0 else .098; ca, sa = math.cos(q), math.sin(q); lo = X * ca + Z * .93 * sa; tr = -X * sa + Z * .93 * ca; s = np.clip((lo - .045) / (L - .045), 0, 1); tr = tr - (0 if i % 2 == 0 else .0036 * np.sin(s * 7.2) * s ** .5); w_ = .0098 * (1 - s) ** .8 + .0004; m = w_ - np.abs(tr); m = np.where((lo > .045) & (lo < L), m, -.01); al = np.maximum(al, np.clip(m * a.px + .5, 0, 1)); ray = np.maximum(ray, np.where(m > 0, .0050 + .0085 * np.clip(m / (w_ + 1e-6), 0, 1) * (1 - .55 * s), 0))
    an = np.exp(-((d + .0045) / .0030) ** 2); perle = np.clip(1 - (np.hypot(((th * 9.5 / np.pi * 4.6) % 1 - .5) * 2, (d + .0045) / .0036)) ** 2, 0, 1) ** .5; cad = np.where((d > -.0095) & (d < .002), .0085 + .0062 * perle, 0); al = np.maximum(al, np.clip((d + .0095) * a.px + .5, 0, 1)); H = np.maximum(np.maximum(ray, cad), np.where(d > 0, visage, 0)); H = H - trou * .012; h, w = H.shape
    m1, m2, m3 = bruit(h, w, 5, 6, 1), bruit(h, w, 40, 4, 2), bruit(h, w, 9, 5, 3); I = np.array((.86, .60, .24), 'f4') * (.80 + .36 * m1)[..., None] * (.92 + .16 * m2)[..., None]; fe = (np.floor((X + .3) / .021 + .2 * m1) + np.floor((Z + .3) / .021 + .2 * m3)) % 2; I *= (.965 + .05 * fe)[..., None]; c = np.clip((G(H, 7) - H) * 260, 0, 1) ** .75; m4 = bruit(h, w, 90, 3, 12); us = np.clip((m2 * .35 + m4 * .45 + m3 * .55 - .80 + np.clip((H - G(H, 8)) * 60, 0, .16)) * 7, 0, 1) * .75; I = I * (1 - us[..., None]) + np.array((.34, .085, .040), 'f4') * us[..., None]; I = I * (1 - .82 * c[..., None]) + np.array((.085, .048, .020), 'f4') * .82 * c[..., None]; I = I * (1 - trou[..., None] * .985) + np.array((.012, .008, .006), 'f4') * trou[..., None]; sort('or', I, al, H, (768, 960), 86)
if __name__ == '__main__':
    for n in sys.argv[1:]: {'or': dore}.get(n, globals().get(n))()

"""Outils communs : charger une photo de matière (couleur, relief, rugosité), la mettre à l'échelle réelle, composer, enregistrer.
Tout se répète sans raccord. Longueurs en mètres, couleurs en lumière linéaire."""
import numpy as np, os
from PIL import Image
from numpy.fft import rfft2, irfft2, fftfreq, rfftfreq
ICI = os.path.dirname(os.path.abspath(__file__)); PHOTOS = os.environ.get('PHOTOS', ICI + '/photos') + '/'; TEX = os.environ.get('TEX', ICI + '/tex') + '/'; os.makedirs(TEX, exist_ok=True)
N = 2048  # taille de travail ; on enregistre en 1024
F = np.float32
ALB = dict(brut=(.068, .046, .027), corde=(.185, .125, .062), calcaire=(.150, .137, .108), paille=(.15, .10, .045), parquet=(.075, .036, .016), papier=(.055, .061, .036), papier2=(.085, .03, .022), platre=(.21, .18, .13), enduit=(.19, .22, .2), damier=(.129, .115, .087), faience=(.28, .27, .21), pierre=(.097, .088, .072), dalles=(.03, .027, .023), sol=(.039, .026, .014), gravier=(.047, .04, .029), ecorce=(.038, .027, .018), lin=(.3, .27, .2), velours=(.1, .012, .012), fer=(.066, .041, .034), laiton=(.31, .18, .05), tapis=(.061, .024, .013), ardoise=(.022, .025, .032), planches=(.06, .034, .017), bois=(.05, .022, .010), roche=(.052, .046, .039), dorure=(.34, .21, .065), moquette=(.056, .013, .012))

def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).astype(F)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055).astype(F)
def lum(c): return c[..., 0] * .2126 + c[..., 1] * .7152 + c[..., 2] * .0722
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = t[..., None] if np.ndim(t) == 2 else t; return a * (1 - t) + b * t
def col(*c): return lin(np.array(c, F) / 255)[None, None]
def n01(a, p=.5): lo, hi = np.percentile(a[::7, ::7], [p, 100 - p]); return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)

def tr(a, s): # filtre gaussien périodique, s en pixels
    if a.ndim == 3: return np.stack([tr(a[..., i], s) for i in range(a.shape[2])], -1)
    n, m = a.shape; k = np.exp(-2 * (np.pi * s) ** 2 * (fftfreq(n)[:, None] ** 2 + rfftfreq(m)[None] ** 2)).astype(F); return irfft2(rfft2(a) * k, (n, m)).astype(F)
def taille(a, M, M2=None): # agrandit ou réduit sans casser la répétition
    if a.ndim == 3: return np.stack([taille(a[..., i], M, M2) for i in range(a.shape[2])], -1)
    M2 = M2 or M; n, m = a.shape
    if (n, m) == (M, M2): return a.astype(F)
    p, q, P, Q = n // 8, m // 8, M // 8, M2 // 8; b = np.pad(a, ((p, p), (q, q)), 'wrap').astype(F)
    return np.asarray(Image.fromarray(b).resize((M2 + 2 * Q, M + 2 * P), Image.LANCZOS)).astype(F)[P:P + M, Q:Q + M2]
def pentes(h, T): # pentes réelles (x vers la droite, y vers le haut) d'une hauteur en mètres sur une image large de T mètres
    n, m = h.shape; e = T / m; return (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * e), (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * e)
def hauteur(p, q): # retrouve la hauteur (en largeurs d'image) à partir des pentes
    n, m = p.shape; u = rfftfreq(m)[None] * m; v = fftfreq(n)[:, None] * n; P, Q = rfft2(p - p.mean()), rfft2(q - q.mean()); d = u * u + v * v; d[0, 0] = 1; H = (-1j * u * P + 1j * v * Q) / (2 * np.pi * d); H[0, 0] = 0; return irfft2(H, (n, m)).astype(F)

class Photo:
    """photo de matière : S = largeur réelle (m), dens = pixels par mètre voulus, tour = quarts de tour"""
    def __init__(s, nom, S, dens, tour=0, relief=1., lisse=0):
        f = lambda k, m: np.rot90(np.asarray(Image.open(PHOTOS + nom + k).convert(m)), tour).astype(F) / 255
        c = lin(f('_c.jpg', 'RGB')); M = max(8, int(round(S * dens / 8)) * 8); s.nom, s.S, s.M, s.dens = nom, S, M, dens
        n = np.asarray(Image.open(PHOTOS + nom + '_n.png').convert('RGB')).astype(F) / 127.5 - 1; z = np.maximum(n[..., 2], .25); h = np.rot90(hauteur(-n[..., 0] / z, -n[..., 1] / z), tour)
        s.c = np.maximum(taille(c, M), 0); s.h = taille(h, M) * S * relief; s.r = np.clip(taille(f('_r.png', 'L'), M), 0, 1) if os.path.exists(PHOTOS + nom + '_r.png') else np.full((M, M), .8, F)
        s.a = np.clip(taille(f('_a.png', 'L'), M), 0, 1) if os.path.exists(PHOTOS + nom + '_a.png') else np.ones((M, M), F); s.m = s.c.mean((0, 1)); s.l = lum(s.c) / lum(s.m[None])[0]
        if lisse: s.h = s.h - tr(s.h, lisse * dens) # retire les grandes bosses, garde le grain
    def ton(s, m, sat=.6, k=1.): # ramène à une teinte moyenne ; sat = part des variations de couleur gardée ; k = contraste
        m = np.array(m, F); l = s.l[..., None]; r = s.c / s.m; r = np.maximum(l * (1 - sat) + r * sat, 1e-4) ** k; r /= r.mean((0, 1)); return (m * r).astype(F)
    def g(s, a, n=N, x=0, y=0): # répète la photo sur n × n pixels
        i = (np.arange(n) + y) % s.M; j = (np.arange(n) + x) % s.M; return a[np.ix_(i, j)]
def dens(T, n=N): return n / T
def ajuste(T, S): return T / max(1, round(T / S)) # largeur de photo la plus proche de S qui se répète un nombre entier de fois dans T

_g = {}
def perlin(fx, fy, seed, n=N):
    r = np.random.default_rng(seed); a = r.random((fy, fx)) * 2 * np.pi; gx, gy = np.cos(a).astype(F), np.sin(a).astype(F); X = (np.arange(n, dtype=F) * fx / n); Y = (np.arange(n, dtype=F) * fy / n); x0 = X.astype(int); y0 = Y.astype(int); dx = (X - x0)[None]; dy = (Y - y0)[:, None]; f = lambda t: t * t * t * (t * (t * 6 - 15) + 10); u, v = f(dx), f(dy)
    def g(j, i, ex, ey): J, I = np.ix_(j % fy, i % fx); return gx[J, I] * ex + gy[J, I] * ey
    return ((g(y0, x0, dx, dy) * (1 - u) + g(y0, x0 + 1, dx - 1, dy) * u) * (1 - v) + (g(y0 + 1, x0, dx, dy - 1) * (1 - u) + g(y0 + 1, x0 + 1, dx - 1, dy - 1) * u) * v) * 1.5
def fbm(f=4, o=6, seed=1, fy=None, g=.5, n=N):
    s = np.zeros((n, n), F); a = 1; t = 0; fy = fy or f
    for i in range(o):
        if max(f, fy) * 2 ** i > n // 3: break
        s += a * perlin(f * 2 ** i, fy * 2 ** i, seed * 31 + i, n); t += a; a *= g
    return s / t * 1.6
def lire(a, x, y): # lecture lissée, périodique, aux positions x, y (pixels)
    n, m = a.shape[:2]; x0 = np.floor(x).astype(np.int32); y0 = np.floor(y).astype(np.int32); u = (x - x0).astype(F); v = (y - y0).astype(F); x0 %= m; y0 %= n; x1 = (x0 + 1) % m; y1 = (y0 + 1) % n
    if a.ndim == 3: u = u[..., None]; v = v[..., None]
    return (a[y0, x0] * (1 - u) + a[y0, x1] * u) * (1 - v) + (a[y1, x0] * (1 - u) + a[y1, x1] * u) * v
XY = np.meshgrid(np.arange(N, dtype=F), np.arange(N, dtype=F))
def tord(a, dx, dy): return lire(a, XY[0] + dx, XY[1] + dy)
def creux(h, T, r, k): # ombre douce des creux : r = rayon (m), k = force
    d = tr(h, r * h.shape[0] / T) - h; return np.exp(-np.maximum(d, 0) / r * k)

def save(nom, c, h, r, T, force=1., ton=True, size=1024, q=88, qn=88, gris=0.):
    """c couleur linéaire, h hauteur (m), r rugosité 0–1 : écrit NOM.jpg et NOM_n.jpg (R,V = relief, B = rugosité / 1,25)"""
    c = np.broadcast_to(c, h.shape + (3,)); r = np.broadcast_to(np.asarray(r, F), h.shape); n = h.shape[0]
    but = np.array(ALB[nom], F)
    if ton == 'l': m = c.mean((0, 1)); but = m * (lum(but[None])[0] / lum(m[None])[0]) # garde la teinte composée, à la bonne clarté
    if ton: c = c * (but / c.mean((0, 1)))
    p, w = pentes(h, T); p, w = p * force, w * force; z = 1 / np.sqrt(1 + p * p + w * w); nx, ny = -p * z, -w * z
    if n != size: k = n // size; red = lambda a: a.reshape(size, k, size, k, *a.shape[2:]).mean((1, 3)); c, nx, ny, r = red(c), red(nx), red(ny), red(r)
    if ton: # la lumière saturée perd un peu de force : on recale
        for _ in range(3): c = c * (but / np.clip(c, 0, 1).mean((0, 1)))
    o = (srgb(c) * 255 + .5).clip(0, 255).astype('u1'); b = (np.stack([nx * .5 + .5, ny * .5 + .5, np.clip(r / 1.25, .03, 1)], -1) * 255 + .5).clip(0, 255).astype('u1')
    Image.fromarray(o).save(TEX + nom + '.jpg', quality=q, optimize=True); Image.fromarray(b).save(TEX + nom + '_n.jpg', quality=qn, subsampling=0, optimize=True)
    print(nom, 'moyenne', np.round(lin(o / 255.).mean((0, 1)), 4), 'rugosité', round(float(r.mean()), 2), 'relief', round(float(np.stack([nx, ny]).std()), 3), [os.path.getsize(TEX + nom + e) // 1024 for e in ('.jpg', '_n.jpg')], 'Ko', flush=True)

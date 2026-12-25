"""Motif de damas (feuilles d'acanthe, grenade, ogives) : rend deux masques, le motif et ses nervures."""
import numpy as np
from PIL import Image, ImageDraw
E = 2 * 2048 / 1.5  # pixels par mètre
W, H = int(round(.5 * E)), int(round(.75 * E))
class Planche:
    def __init__(s): s.m = Image.new('L', (W, H), 0); s.v = Image.new('L', (W, H), 0); s.dm, s.dv = ImageDraw.Draw(s.m), ImageDraw.Draw(s.v)
    def _p(s, d, P, f): # polygone, en miroir, répété en quinconce
        for sx in (1, -1):
            for cx, cy in ((0, 0), (.25, .375), (-.25, .375), (.25, -.375), (-.25, -.375), (.5, 0), (-.5, 0), (0, .75), (0, -.75)):
                q = [((x * sx + cx + .25) * E, (.375 - y - cy) * E) for x, y in P]
                if max(a for a, b in q) < 0 or min(a for a, b in q) > W or max(b for a, b in q) < 0 or min(b for a, b in q) > H: continue
                d.polygon(q, fill=f)
    def plein(s, P): s._p(s.dm, P, 255); s._p(s.dv, P, 0)
    def vide(s, P): s._p(s.dm, P, 0); s._p(s.dv, P, 0)
    def nerv(s, P): s._p(s.dv, P, 255)
def bez(P, n=60): t = np.linspace(0, 1, n)[:, None]; P = np.array(P, float); return (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t * t * P[2] + t ** 3 * P[3]
def norm(C): d = np.gradient(C, axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9; return d, np.stack([-d[:, 1], d[:, 0]], -1)
def trait(C, w): # courbe d'épaisseur variable
    _, n = norm(C); w = np.broadcast_to(w, len(C)); return np.concatenate([C + n * w[:, None] / 2, (C - n * w[:, None] / 2)[::-1]])
def goutte(a, b, w, c=0., k=.62): # feuille simple de a vers b, courbée de c, la plus large à k
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); u = (b - a) / L; n = np.array([-u[1], u[0]]); m = bez([a, a + u * L * .35 + n * c * L * .5, a + u * L * .75 + n * c * L, b], 40); t = np.linspace(0, 1, 40); p = np.where(t < k, np.sin(np.pi / 2 * np.clip(t / k, 0, 1)) ** .8, np.cos(np.pi / 2 * np.clip((t - k) / (1 - k), 0, .9999)) ** .72); return trait(m, w * p), m
def feuille(D, a, b, w, c=0., k=.55, nv=1): P, m = goutte(a, b, w, c, k); D.plein(P); nv and D.nerv(trait(m[3:-6], np.linspace(.0016, .0005, len(m) - 9)))
def acanthe(D, sp, w, n=7, an=.9, cote=(1, -1), pointe=1, creuse=1): # sp : quatre points ; lobes le long de la nervure
    C = bez(sp, 120); d, nn = norm(C); lob = []
    for s in cote:
        for i in range(n):
            t = .06 + .80 * i / (n - 1); j = int(t * 119); g = np.sin(np.pi * (.16 + .80 * t)) ** .75; L = w * g * (1.05 if s > 0 else .92); q = min(119, j + int(119 * .10)); a = C[j]; b = C[j] + (d[j] * np.cos(an) + nn[j] * s * np.sin(an)) * L; lob.append((t, a, b, s, L))
    D.plein(trait(C, np.linspace(w * .34, w * .06, 120)))
    for t, a, b, s, L in sorted(lob, key=lambda z: -z[0]):
        P, m = goutte(a - (b - a) * .15, b, L * .50, -.34 * s, .60); P2, _ = goutte(a - (b - a) * .15, b + (b - a) * .02, L * .60, -.34 * s, .60); D.vide(P2) if creuse else None; D.plein(P); D.nerv(trait(m[4:-9], np.linspace(.0015, .0004, len(m) - 13)))
    if pointe: feuille(D, C[104], C[119] + d[119] * w * .42, w * .34, 0, .45, 0)
    D.plein(trait(C[:112], np.linspace(w * .15, w * .04, 112))); D.nerv(trait(C[2:112], np.linspace(.0024, .0006, 110)))
def volute(D, c, r, a0, tours, w, sens=1, bouton=1): # rinceau en spirale
    t = np.linspace(0, 1, 160); an = a0 + sens * tours * 2 * np.pi * t; R = r * (1 - .84 * t ** .85); C = np.stack([c[0] + R * np.cos(an), c[1] + R * np.sin(an)], -1); D.plein(trait(C, w * (1 - .55 * t))); D.nerv(trait(C[4:130], .0009)); bouton and D.plein([(c[0] + r * .20 * np.cos(z), c[1] + r * .20 * np.sin(z)) for z in np.linspace(0, 2 * np.pi, 30)]); return C
def rond(D, c, r, f='plein'): getattr(D, f)([(c[0] + r * np.cos(z), c[1] + r * np.sin(z)) for z in np.linspace(0, 2 * np.pi, 40)])
def damas():
    D = Planche(); up = np.pi / 2
    # ogives : guirlande de feuilles de laurier sur une tige double
    G = bez([(.25, 0), (.25, .1875), (0, .1875), (0, .375)], 200); d, n = norm(G)
    for i in range(11):
        j = 12 + i * 17
        for s in (1, -1): a = G[j]; L = .036 + .010 * np.sin(np.pi * i / 10); v = d[j] * .80 + n[j] * s * .62; feuille(D, a, a + v * L, .0125, -.22 * s, .5)
        if i % 2 == 0 and 0 < i < 10: s = 1 if i % 4 else -1; q = G[j] + n[j] * s * .021 - d[j] * .004; rond(D, q, .0044)
    D.plein(trait(G, .0062)); D.nerv(trait(G, .0016))
    # agrafes aux croisements
    for z in ((0, .375),):
        rond(D, z, .019, 'vide'); rond(D, z, .0155)
        for k in range(8): an = k * np.pi / 4; feuille(D, (z[0] + .004 * np.cos(an), z[1] + .004 * np.sin(an)), (z[0] + .021 * np.cos(an), z[1] + .021 * np.sin(an)), .0095, 0, .6)
        rond(D, z, .0048, 'vide'); rond(D, z, .0032)
    # tige et culot
    D.plein(trait(np.array([(0, -.30), (0, -.05)]), .0085)); feuille(D, (0, -.225), (0, -.335), .030, 0, .42)
    for s in (1,): feuille(D, (.004, -.235), (.042, -.300), .017, .25, .5); feuille(D, (.004, -.255), (.022, -.322), .012, .18, .5)
    # rinceaux du bas
    volute(D, (.078, -.196), .040, np.pi * 1.02, 1.55, .0105, 1); D.plein(trait(bez([(0, -.156), (.016, -.136), (.0385, -.160), (.0381, -.1995)], 40), np.linspace(.0085, .0100, 40)))
    acanthe(D, [(.060, -.234), (.100, -.262), (.142, -.236), (.150, -.186)], .030, 6, .95)
    feuille(D, (.112, -.176), (.142, -.146), .013, -.3, .5); feuille(D, (.040, -.170), (.020, -.128), .012, .3, .5)
    # grandes feuilles d'acanthe qui portent la fleur
    acanthe(D, [(.004, -.142), (.075, -.150), (.142, -.070), (.128, .030)], .064, 8, .92)
    acanthe(D, [(.128, .012), (.126, .060), (.158, .078), (.176, .050)], .026, 5, .9, pointe=1)
    acanthe(D, [(.010, -.118), (.050, -.105), (.070, -.045), (.062, .010)], .040, 7, .9)
    # fleur : grenade ouverte
    b = np.array([0, -.050])
    for r, w, L, m, k0 in ((0, .046, .172, 4, 0), (1, .034, .150, 4, .5)):
        for k in range(m - 1, -1, -1):
            an = (k + k0) * .40; q = L * (1 - .10 * (k + k0) ** 1.25 * .75); e = b + q * np.array([np.sin(an), np.cos(an)]); a = b + .02 * np.array([np.sin(an), np.cos(an)])
            if r == 0: P, _ = goutte(a, e + (e - a) * .015, w * 1.14, -.10 * k, .66); D.vide(P); feuille(D, a, e, w, -.10 * k, .66); P, mm = goutte(a, a + (e - a) * .80, w * .56, -.10 * k, .66); D.nerv(trait(np.array(list(P) + [P[0]]), .0011))
            else: feuille(D, a + (e - a) * .52, e * .985 + a * .015, w * .42, -.08 * k, .62)
    P, _ = goutte((0, -.062), (0, .058), .078, 0, .50); D.vide(P); P, _ = goutte((0, -.058), (0, .050), .066, 0, .50); D.plein(P)
    for i in range(7): # écailles
        y = -.040 + i * .0125; l = .030 * np.sin(np.pi * (.14 + .74 * (y + .058) / .108))
        for x in np.arange(-3, 4) * .0125 + (.00625 if i % 2 else 0):
            if 0 <= x <= l - .002: t = np.linspace(np.pi * 1.08, np.pi * 1.92, 14); D.nerv(trait(np.stack([x + .0060 * np.cos(t), y + .0068 * np.sin(t)], -1), .0013))
    for k in range(-2, 3): feuille(D, (k * .006, .040), (k * .0125, .074 - abs(k) * .006), .0085, 0, .6)
    # fleuron du haut
    feuille(D, (0, .128), (0, .262), .030, 0, .46); acanthe(D, [(.003, .150), (.040, .165), (.062, .195), (.050, .232)], .030, 6, .95); feuille(D, (.005, .200), (.030, .262), .013, .22, .5); rond(D, (0, .278), .0056); rond(D, (0, .293), .0038)
    volute(D, (.092, .128), .024, -np.pi * .45, 1.35, .0075, 1); D.plein(trait(bez([(.040, .080), (.058, .096), (.078, .1010), (.0965, .1044)], 30), np.linspace(.004, .0078, 30))); feuille(D, (.112, .140), (.128, .176), .012, .25, .5); feuille(D, (.080, .150), (.080, .184), .010, -.2, .5)
    f = lambda im: np.asarray(im.resize((W // 2 * 2, H), Image.LANCZOS)).astype('f4') / 255
    return f(D.m), f(D.v)
def carreau(n=2048): # 3 × 2 motifs de 50 × 75 cm sur 1,5 m
    m, v = damas(); f = lambda a: np.asarray(Image.fromarray(np.tile(a, (2, 3))).resize((n, n), Image.LANCZOS)).clip(0, 1); return f(m), f(v)
if __name__ == '__main__':
    import sys; m, v = carreau(2048); a = .25 + .45 * m * (1 - .75 * v); Image.fromarray((a * 255).astype('u1')).crop((0, 0, 1400, 1100)).save(sys.argv[1])

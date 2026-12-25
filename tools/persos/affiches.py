"""Affiches lithographiées du théâtre Corbin : encres en aplats, grain de crayon sur la pierre, puis quatre-vingts ans de plis et d'humidité.
python affiches.py année… -> art/affiche<année>.webp (et affiche_h.webp, le relief des plis)"""
import sys, os, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lettres import pol
TO = os.environ['TOILES'] + '/'; ART = os.environ.get('ART', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art/')); W, H, K = 1024, 1502, 2; w, h = W * K, H * K; PAP = np.array([.86, .77, .58], 'f4')
def bruit(f, oct=4, seed=0, h=h, w=w):
    r = np.random.RandomState(seed); o = np.zeros((h, w), 'f4'); k, t = 1., 0
    for i in range(oct): n = max(2, int(round(f * 2 ** i))); g = r.rand(int(n * h / w) + 3, n + 3).astype('f4'); o += nd.zoom(g, ((h + 8) / (g.shape[0] - 2), (w + 8) / (g.shape[1] - 2)), order=1)[:h, :w] * k; t += k; k *= .5
    return o / t
def grain(seed=0, s=1.): # la dent de la pierre : grain irrégulier, valeurs réparties de 0 à 1
    r = np.random.RandomState(seed); g = sum((lambda q: (q - q.mean()) / q.std() * k)(nd.gaussian_filter(r.rand(h, w).astype('f4'), a * s)) for a, k in ((1.5, .8), (3.4, .6))); return (1 / (1 + np.exp(-g * 1.75))).astype('f4')
class Page:
    def __init__(p, seed): p.r = np.random.RandomState(seed); p.seed = seed; p.g = grain(seed); p.g2 = grain(seed + 50); p.I = np.ones((h, w, 3), 'f4') * PAP * (.97 + .06 * bruit(60, 3, seed))[..., None]; p.enc = np.zeros((h, w), 'f4'); p.m = bruit(7, 5, seed + 3)
    def encre(p, cov, c, al=.95):
        cov = np.asarray(cov, 'f4'); a = (cov * al * (.90 + .16 * p.m + .06 * (p.g2 - .5)).clip(0, 1))[..., None]; p.I = p.I * (1 - a) + np.array(c, 'f4') * a; p.enc = np.maximum(p.enc * (1 - cov), cov)
    def crayon(p, v, dur=.55): return ((np.asarray(v, 'f4') - .5) / 1. + (p.g - .5) * dur > 0).astype('f4') # valeur continue -> grain de crayon
    def masque(p, fn): m = Image.new('L', (w, h), 0); fn(ImageDraw.Draw(m)); return np.asarray(m, 'f4') / 255
    def texte(p, t, y, taille, police, c, g=400, x=.5, larg=None, esp=0, ombre=None, al=.97):
        f = pol(police, taille * K, g); L = lambda f: sum(f.getlength(q) + esp * K for q in t) - esp * K
        if larg: taille = taille * larg * w / L(f); f = pol(police, taille * K, g)
        l = L(f); x0 = x * w - l / 2
        def des(dx, dy):
            def q(d):
                X = x0 + dx * K
                for ch in t: d.text((X, (y + dy) * K), ch, font=f, fill=255, anchor='ls'); X += f.getlength(ch) + esp * K
            return p.masque(q)
        if ombre: p.encre(des(*ombre[1]), ombre[0])
        p.encre(des(0, 0), c, al); return taille
    def vedette(p, nom, cx, bas, larg, tons, seuils=(.30, .62), amp=.30, gam=1., contour=None, coupe=None, tourne=0, miroir=0, plat=None, expo=1., so=.42):
        """pose un personnage : trois tons par famille de couleur, séparés au crayon"""
        im = Image.open(TO + 'v_' + nom + ('_q' if not os.path.exists(TO + 'v_' + nom + '.png') else '') + '.png').convert('RGBA'); im = im.crop(im.getbbox()); 
        if miroir: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        s = larg * K / im.width; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        if tourne: im = im.rotate(tourne, Image.BICUBIC, expand=True)
        full = Image.new('RGBA', (w, h), (0, 0, 0, 0)); full.paste(im, (int(cx * K - im.width / 2), int(bas * K - im.height))); A = np.asarray(full).astype('f4') / 255; a = A[..., 3] > .5; C = nd.gaussian_filter(A[..., :3], (1.2, 1.2, 0)) * expo; mx, mn = C.max(-1), C.min(-1); V = (C @ np.array([.3, .59, .11], 'f4')).clip(0, 1) ** gam; sat = (mx - mn) / (mx + 1e-4); R_, G_, B_ = C[..., 0], C[..., 1], C[..., 2]; hue = np.degrees(np.arctan2(1.732 * (G_ - B_), 2 * R_ - G_ - B_)) % 360
        if coupe is not None: a &= coupe > .5
        if contour is not None: p.encre(nd.binary_dilation(a, iterations=int(contour[1] * K)).astype('f4') * (~a if coupe is None else (~a) & (coupe > .5)), contour[0])
        if plat is not None: p.encre(a.astype('f4'), plat, .98); return a
        fam = np.zeros((h, w), 'u1'); fam[(sat > .52) & ((hue < 17) | (hue > 335))] = 1; fam[(sat > so) & (hue >= 17) & (hue < 68)] = 2; fam[(sat > .20) & (hue > 130) & (hue < 280)] = 3; fam = nd.median_filter(fam[::2, ::2], 5).repeat(2, 0).repeat(2, 1); T = V + (p.g - .5) * amp
        for k in range(4):
            t = tons.get(k, tons[0]); z = a & (fam == k)
            for j, c in enumerate(t): lo = -9 if j == 0 else seuils[j - 1]; hi = 9 if j == len(t) - 1 else seuils[j]; p.encre((z & (T >= lo) & (T < hi)).astype('f4'), c, .97)
        return a
    def fini(p, nom, plis=1.):
        """la vie de l'affiche : plis, usure, humidité, bords déchirés"""
        y, x = np.mgrid[0:h, 0:w].astype('f4'); X, Y = x / w, y / h; I = p.I; r = np.random.RandomState(p.seed + 7); n, fin = bruit(9, 5, p.seed + 11), bruit(90, 2, p.seed + 12); hau = np.zeros((h, w), 'f4')
        for c, v in ((X, .5), (Y, .25), (Y, .5), (Y, .75)):
            d = (c - v) * (w if c is X else h) / K + (bruit(3, 2, 77) - .5) * 5; e = np.exp(-(d / 1.1) ** 2) * np.clip((fin - .44) * 3.2, 0, 1) * .8 + np.exp(-(d / 5) ** 2) * np.clip((fin - .64) * 6, 0, 1) * .7; I[:] = I * (1 - e[..., None] * .62) + PAP * .90 * e[..., None] * .62; I *= (1 + .075 * np.sign(d) * np.exp(-np.abs(d) / 26))[..., None]; hau -= np.exp(-(d / 3.2) ** 2) * .9 + np.exp(-np.abs(d) / 60) * .5
        us = np.clip((fin * .6 + p.g * .5 - .86) * 7, 0, 1) * np.clip((n - .50) * 5, 0, 1); I[:] = I * (1 - us[..., None] * .6) + PAP * us[..., None] * .6 # encre partie par endroits
        for _ in range(4): cx, cy, q = r.uniform(0, 1), r.choice([r.uniform(.0, .18), r.uniform(.72, 1.05)]), r.uniform(.10, .26); d = np.hypot(X - cx, (Y - cy) * H / W) / q + (n - .5) * 1.3; I *= (1 - .10 * np.clip(1 - d, 0, 1) ** .3 * (d < 1) - .22 * np.exp(-((d - 1) / .03) ** 2))[..., None] * np.where((d < 1)[..., None], np.array([1, .97, .90], 'f4'), 1)
        b = np.minimum(np.minimum(X, 1 - X) * W, np.minimum(Y, 1 - Y) * H); I *= (1 - .34 * np.exp(-b / 26) - .12 * np.exp(-b / 110))[..., None]; I[:] = I * .93 + (I @ np.array([.3, .59, .11], 'f4'))[..., None] * np.array([1.05, .96, .76], 'f4') * .07
        # déchirures : bord irrégulier, coins mangés, liseré de papier blanc
        bn = bruit(26, 4, p.seed + 21); cut = b - 3 - 9 * np.clip(bn - .42, 0, 1) * 3; 
        for cx, cy in ((0, 0), (1, 0), (0, 1), (1, 1)): q = r.choice([0, 26, 60, 95], p=[.3, .3, .25, .15]); d = np.abs(X - cx) * W * r.uniform(.7, 1.4) + np.abs(Y - cy) * H; cut = np.minimum(cut, d - q * (1 + (bn - .5) * 2.4))
        for _ in range(5):
            s = r.randint(4); u, L, l = r.uniform(.1, .9), r.uniform(18, 88), r.uniform(3, 12); a_, b_ = ((X, Y) if s < 2 else (Y, X)); D = (W, H) if s < 2 else (H, W); e = (b_ if s % 2 else 1 - b_) * D[1]; c_ = np.abs(a_ - u) * D[0] + (bn - .5) * 14; cut = np.minimum(cut, np.where(e < L, c_ - l * (1 - e / L), 99))
        al = np.clip(cut + .5, 0, 1); li = np.exp(-np.clip(cut, 0, 99) / 2.2) * (.4 + bn); I[:] = I * (1 - li[..., None]) + PAP * 1.04 * li[..., None]
        for c in ((.03, .022), (.97, .022), (.03, .978), (.97, .978), (.5, .02)): d = np.hypot((X - c[0]) * W, (Y - c[1]) * H); I *= (1 - .85 * np.exp(-(d / 3.2) ** 4) - .22 * np.exp(-(d / 11) ** 2))[..., None] # trous de punaises
        o = np.dstack([I.clip(0, 1), al]); im = Image.fromarray((o * 255 + .5).astype('u1')).resize((W, H), Image.LANCZOS); f = ART + nom + '.webp'; im.save(f, quality=86, method=6, exact=True); print(nom, os.path.getsize(f))
        if nom.endswith('1931'): hau += (bruit(5, 5, 5) - .5) * 2.4 + (bruit(18, 3, 6) - .5) * .8; q = (hau - hau.min()) / (hau.max() - hau.min()); Image.fromarray((q * 255).astype('u1')).resize((W // 2, H // 2), Image.LANCZOS).save(ART + 'affiche_h.webp', quality=70, method=6)
def disque(cx, cy, r): return lambda d: d.ellipse([(cx - r) * K, (cy - r) * K, (cx + r) * K, (cy + r) * K], fill=255)
def rect(a, b, c, e): return lambda d: d.rectangle([a * K, b * K, c * K, e * K], fill=255)
def cadre(p, c, m=34, e=5, f=2):
    def q(d): d.rectangle([m * K, m * K, (W - m) * K, (H - m) * K], outline=255, width=e * K); d.rectangle([(m + e + 6) * K, (m + e + 6) * K, (W - m - e - 6) * K, (H - m - e - 6) * K], outline=255, width=f * K)
    p.encre(p.masque(q), c)
def rayons(cx, cy, n, r0=0):
    def q(d):
        for i in range(n): a, b = 2 * np.pi * i / n, 2 * np.pi * (i + .5) / n; d.polygon([(cx * K, cy * K), ((cx + 2600 * np.cos(a)) * K, (cy + 2600 * np.sin(a)) * K), ((cx + 2600 * np.cos(b)) * K, (cy + 2600 * np.sin(b)) * K)], fill=255)
    return q
Y_, X_ = np.mgrid[0:h, 0:w].astype('f4') / K
CR, NO, OC, VE = (.90, .81, .60), (.055, .040, .040), (.80, .52, .14), (.66, .115, .065)
def a1931():
    p = Page(1); p.encre(np.ones((h, w)), (.46, .070, .050)); p.encre(p.masque(rayons(512, 600, 26)) * p.crayon(.30 + np.hypot(X_ - 512, Y_ - 600) / 1500, .5), (.30, .035, .034)); p.encre(p.masque(disque(512, 560, 372)), OC); p.encre(p.masque(disque(512, 560, 372)) * p.crayon((np.hypot(X_ - 420, Y_ - 470) - 170) / 420, .6), (.66, .34, .08))
    for x, y in ((512, 330), (250, 700), (774, 700), (160, 1000), (866, 1000)): p.encre(p.masque(lambda d: d.line([((512 + (x - 512) * .72) * K, 110 * K), (x * K, y * K)], fill=255, width=int(2.6 * K))), NO)
    p.vedette('roi', 512, 1204, 780, {0: [NO, (.52, .42, .30), CR], 1: [(.26, .025, .03), VE, (.88, .42, .25)], 2: [(.25, .10, .04), (.62, .33, .11), (.93, .70, .34)], 3: [(.05, .07, .07), (.10, .22, .20), (.46, .50, .38)]}, (.24, .58), .24, .95, contour=(NO, 3), so=.27)
    def croix(d): d.rounded_rectangle([212 * K, 92 * K, 812 * K, 122 * K], 13 * K, fill=255); d.rounded_rectangle([496 * K, 62 * K, 528 * K, 158 * K], 13 * K, fill=255)
    p.encre(p.masque(croix), NO); p.encre(p.masque(rect(0, 1130, W, H)), NO); p.encre(p.masque(rect(0, 1130, W, 1140)), OC); p.texte('LE ROI', 1276, 150, 'gravitas-one', CR, larg=.60, ombre=(VE, (5, 6))); p.texte('DE BOIS', 1400, 150, 'gravitas-one', CR, larg=.74, ombre=(VE, (5, 6))); p.texte('MARIONNETTES · SAISON 1931', 1442, 26, 'jost', OC, 600, esp=6); p.texte('THÉÂTRE CORBIN', 94, 40, 'federo', CR, esp=16, x=.5, larg=None) if 0 else None; cadre(p, OC); p.fini('affiche1931')
def a1935():
    p = Page(2); nuit, eau1, eau2, eau3 = (.030, .070, .105), (.065, .185, .215), (.13, .33, .34), (.40, .55, .47); p.encre(np.ones((h, w)), nuit); p.encre(p.crayon((Y_ - 150) / 1300, .7), (.050, .125, .165)); L = p.masque(disque(690, 420, 250)); p.encre(L, (.84, .80, .60)); p.encre(L * p.crayon((np.hypot(X_ - 640, Y_ - 360) - 150) / 300, .7), (.62, .62, .48))
    p.vedette('noyee', 470, 1190, 860, {0: [NO, (.13, .30, .30), (.80, .82, .64)], 1: [NO, (.13, .30, .30), (.80, .82, .64)], 2: [(.05, .035, .035), (.20, .11, .07), (.55, .40, .24)], 3: [(.030, .075, .10), (.10, .27, .29), (.72, .77, .62)]}, (.20, .50), .32, .85, contour=(nuit, 3))
    for i in range(12):
        y0 = 905 + i * 52; wv = y0 + 15 * np.sin(X_ / (82 + i * 6) + i * 1.9) + 6 * np.sin(X_ / 37 + i); p.encre((Y_ > wv).astype('f4'), [eau1, eau2, (.045, .13, .16)][i % 3], .98); p.encre(((Y_ > wv) & (Y_ < wv + 5 + 3 * np.sin(X_ / 60 + i))).astype('f4'), eau3 if i % 2 else (.80, .80, .62)); p.encre((np.exp(-((X_ - 690) / (60 + i * 22)) ** 2) > .4 + .5 * p.g) * ((Y_ > wv + 14) & (Y_ < wv + 24)), (.84, .80, .60))
    p.encre(p.crayon((Y_ - 1090) / 120, .6), nuit); p.texte('LA', 1212, 84, 'limelight', CR, x=.20, ombre=(eau2, (4, 5))); p.texte('NOYÉE', 1396, 200, 'limelight', CR, larg=.80, ombre=(eau2, (6, 7))); p.texte('THÉÂTRE CORBIN', 112, 46, 'poiret-one', CR, esp=20); p.texte('MARIONNETTES · SAISON 1935', 1442, 26, 'jost', CR, 500, esp=6); cadre(p, (.72, .74, .56)); p.fini('affiche1935')
def a1938():
    p = Page(3); p.encre(np.ones((h, w)), (.045, .070, .050)); p.encre(p.crayon(1.15 - np.hypot(X_ - 430, Y_ - 560) / 900, .8), (.105, .165, .095)); lune = p.masque(disque(400, 560, 370)) * (1 - p.masque(disque(560, 500, 330))); p.encre(lune, (.90, .84, .56)); p.encre(lune * p.crayon((X_ - 60) / 620, .7), (.72, .62, .32)); r = np.random.RandomState(5)
    def et(d):
        for _ in range(34):
            x, y, s = r.uniform(60, 964), r.uniform(270, 1000), r.choice([5, 8, 14, 22], p=[.4, .3, .2, .1]); d.polygon([((x + (s if j % 2 == 0 else s * .22) * np.cos(j * np.pi / 4)) * K, (y + (s if j % 2 == 0 else s * .22) * np.sin(j * np.pi / 4)) * K) for j in range(8)], fill=255)
    p.encre(p.masque(et), (.90, .84, .56)); p.vedette('pierrot', 560, 1502, 900, {0: [NO, (.44, .47, .36), CR], 1: [(.30, .03, .03), VE, (.80, .30, .2)], 2: [(.10, .07, .05), (.50, .42, .27), CR], 3: [NO, (.40, .45, .37), CR]}, (.22, .60), .34, 1.0, contour=(NO, 3)); p.texte('PIERROT', 214, 150, 'federo', CR, larg=.84); p.texte('AVEUGLE', 292, 66, 'federo', (.88, .32, .15), esp=26, x=.665); 
    p.encre(p.masque(rect(0, 1362, W, H)), NO); p.texte('THÉÂTRE CORBIN', 1410, 42, 'federo', CR, esp=14); p.texte('SAISON 1938 · TOUS LES SOIRS À NEUF HEURES', 1442, 20, 'jost', (.72, .66, .42), 500, esp=5); cadre(p, (.72, .62, .32)); p.fini('affiche1938')
def a1942():
    p = Page(4); p.encre(np.ones((h, w)), (.74, .45, .10)); p.encre(p.crayon(np.abs(X_ - 512) / 900 + (Y_ - 200) / 2600, .8), (.56, .29, .055)); p.encre(p.masque(rayons(560, 1180, 34)) * p.crayon(.42, .8), (.62, .34, .07)); a = p.vedette('montreur', 470, 1210, 1010, {0: [NO, NO, (.86, .74, .48)], 1: [NO, (.20, .05, .04), (.70, .32, .14)], 2: [NO, (.30, .14, .05), (.93, .80, .52)], 3: [NO, (.10, .08, .08), (.70, .60, .40)]}, (.34, .60), .26, .9, contour=(NO, 3))
    p.encre((Y_ > 1118 + 14 * np.sin(X_ / 170)).astype('f4'), (.13, .055, .035)); p.encre(((Y_ > 1118 + 14 * np.sin(X_ / 170)) & (Y_ < 1124 + 14 * np.sin(X_ / 170))).astype('f4'), OC); n = 6
    for i in range(n): u = (i + .5) / n; p.vedette('danse_a' if i % 2 else 'danse_b', 40 + u * 944, 1216 - 26 * np.sin(u * np.pi), 236, {0: [NO, (.60, .50, .32), CR], 1: [(.30, .03, .03), VE, (.88, .42, .25)], 2: [(.28, .12, .05), (.70, .40, .14), (.95, .78, .42)], 3: [(.05, .08, .08), (.11, .27, .25), (.50, .58, .46)]}, (.22, .52), .30, .9, contour=(NO, 2), tourne=[8, -6, 5, -8, 6, -7][i], miroir=i % 3 == 1)
    p.encre(p.masque(rect(0, 1236, W, H)), (.13, .055, .035)); p.texte('LE BAL', 1302, 90, 'bowlby-one', (.93, .74, .30), larg=.46, ombre=(VE, (4, 5))); p.texte('DES OGRES', 1398, 90, 'bowlby-one', (.93, .74, .30), larg=.76, ombre=(VE, (4, 5))); p.texte('THÉÂTRE CORBIN · 1942', 1447, 26, 'jost', CR, 600, esp=9); cadre(p, (.93, .74, .30)); p.fini('affiche1942')
def a1949():
    p = Page(5); p.encre(np.ones((h, w)), (.060, .026, .062)); p.encre(p.crayon(1.05 - np.hypot(X_ - 512, (Y_ - 640) * .9) / 760, .8), (.150, .055, .135)); p.texte('13', 940, 900, 'abril-fatface', (.215, .080, .175), larg=.90); p.vedette('invite', 512, 1170, 900, {0: [NO, (.30, .15, .24), (.93, .82, .62)], 1: [(.20, .02, .03), VE, (.90, .52, .33)], 2: [(.13, .04, .07), (.72, .40, .24), (.97, .86, .64)], 3: [NO, (.24, .15, .26), (.80, .74, .70)]}, (.20, .58), .34, .85, contour=(NO, 3))
    p.encre((Y_ > 1080 + 10 * np.cos((X_ - 512) / 330)).astype('f4'), (.80, .70, .56)); p.encre((Y_ > 1080 + 10 * np.cos((X_ - 512) / 330)) * p.crayon((Y_ - 1040) / 170, .8), (.52, .36, .36)); r = np.random.RandomState(3)
    for i in range(13): # douze bougies allumées, la treizième est éteinte
        x = 70 + i * 73.7; y = 1112 - 20 * np.sin(i / 12 * np.pi); hh = r.uniform(74, 128); p.encre(p.masque(rect(x - 9, y - hh, x + 9, y)), CR); p.encre(p.masque(rect(x + 2, y - hh, x + 9, y)), (.62, .48, .40)); p.encre(p.masque(rect(x - 17, y - 6, x + 17, y + 6)), NO); p.encre(p.masque(lambda d: d.line([(x * K, (y - hh) * K), (x * K, (y - hh - 9) * K)], fill=255, width=2 * K)), NO)
        if i != 6: p.encre(p.crayon(.95 - np.hypot(X_ - x, Y_ - (y - hh - 22)) / 60, .8) * (1 - p.masque(rect(x - 9, y - hh, x + 9, y))), (.60, .28, .16), .55); p.encre(p.masque(lambda d: d.polygon([((x + 9 * np.sin(t) * (1 - t / 6.28) ** .5) * K if 0 else (x + 8.5 * np.sin(t) * np.sin(t / 2)) * K, (y - hh - 27 + 21 * np.cos(t)) * K) for t in np.linspace(0, 2 * np.pi, 40)], fill=255)), (.98, .84, .42))
        else: p.encre(((np.abs(X_ - x - 9 * np.sin((y - hh - Y_) / 24)) < 2 + (y - hh - Y_) / 40) & (Y_ < y - hh - 10) & (Y_ > y - hh - 120)) * p.crayon(.62 - (y - hh - Y_) / 260, .8), (.55, .45, .48))
    p.encre(p.masque(rect(0, 1150, W, H)), (.060, .026, .062)); p.encre(p.masque(rect(0, 1150, W, 1155)), OC); p.texte('LE TREIZIÈME', 1246, 90, 'cinzel-decorative', CR, 900, larg=.80); p.texte('INVITÉ', 1388, 120, 'cinzel-decorative', (.93, .66, .26), 900, larg=.56); p.texte('THÉÂTRE CORBIN · 1ER NOVEMBRE 1949', 1440, 28, 'jost', CR, 500, esp=6); cadre(p, (.72, .46, .20))
    # bandeau collé en travers : COMPLET
    b = Image.new('RGBA', (int(620 * K), int(112 * K)), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rectangle([0, 0, b.width, b.height], fill=(214, 190, 138, 255)); d.rectangle([10 * K, 10 * K, b.width - 10 * K, b.height - 10 * K], outline=(150, 26, 18, 255), width=4 * K); d.text((b.width / 2, b.height * .54), 'COMPLET', font=pol('bowlby-one', 74 * K), fill=(150, 26, 18, 255), anchor='mm'); b = b.rotate(11, Image.BICUBIC, expand=True); f = Image.new('RGBA', (w, h), (0, 0, 0, 0)); f.paste(b, (int(395 * K), int(300 * K))); B = np.asarray(f).astype('f4') / 255; o = nd.shift(nd.gaussian_filter(B[..., 3], 7), (8, 6)) * (1 - B[..., 3]); p.I *= (1 - .5 * o)[..., None]; p.I = p.I * (1 - B[..., 3:]) + B[..., :3] * (.92 + .16 * p.m[..., None] + .05 * (p.g[..., None] - .5)) * B[..., 3:]; p.fini('affiche1949')
if __name__ == '__main__':
    for n in sys.argv[1:]: globals()['a' + n]()

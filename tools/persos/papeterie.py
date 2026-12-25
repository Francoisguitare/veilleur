"""Partition gravée, carte marine et dessins à la craie grasse, sur de vieux papiers.
python papeterie.py partition | carte | dessin1 | dessin2 -> art/*.webp"""
import sys, os, numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lettres import pol
TO = os.environ['TOILES'] + '/'; ART = os.environ.get('ART', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art/'))
def bruit(h, w, f, oct=4, seed=0):
    r = np.random.RandomState(seed); o = np.zeros((h, w), 'f4'); k = 1.; t = 0
    for i in range(oct): n = max(2, int(round(f * 2 ** i))); g = r.rand(int(n * h / w) + 3, n + 3).astype('f4'); o += nd.zoom(g, ((h + 8) / (g.shape[0] - 2), (w + 8) / (g.shape[1] - 2)), order=3)[:h, :w] * k; t += k; k *= .5
    return o / t
def vieux(h, w, seed, ton=(.80, .71, .52), taches=5, sombre=.5, fibres=1.):
    """feuille ancienne : fibres, jaunissement des bords, auréoles, rousseurs"""
    r = np.random.RandomState(seed); y, x = np.mgrid[0:h, 0:w].astype('f4'); n, m = bruit(h, w, 4, 6, seed), bruit(h, w, 40, 3, seed + 1); fb = nd.gaussian_filter(r.rand(h, w).astype('f4'), (.7, 2.6)) + nd.gaussian_filter(r.rand(h, w).astype('f4'), (2.6, .7)); fb = (fb - fb.mean()) / fb.std(); I = np.array(ton, 'f4') * (.86 + .28 * n + .10 * (m - .5) + .012 * fibres * fb)[..., None]; b = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / min(h, w)
    I *= (1 - sombre * (.42 * np.exp(-b / .018) + .30 * np.exp(-b / .07)) * (.6 + .8 * n))[..., None] ** np.array([.8, 1., 1.25], 'f4')
    for _ in range(taches): cx, cy, q = r.uniform(0, w), r.uniform(0, h), r.uniform(.05, .20) * w; d = np.hypot(x - cx, y - cy) / q + (n - .5) * 1.5 + (m - .5) * .15; I *= (1 - .06 * (d < 1) - .13 * np.exp(-((d - 1) / .035) ** 2) - .05 * np.exp(-((d - .9) / .12) ** 2))[..., None] ** np.array([.8, 1., 1.3], 'f4')
    for _ in range(int(60 * w * h / 7e5)): cx, cy, q = r.uniform(0, w), r.uniform(0, h), r.exponential(1.8) + .8; a, e = int(q * 4) + 2, slice(max(0, int(cy - q * 4)), int(cy + q * 4) + 1); f = slice(max(0, int(cx - q * 4)), int(cx + q * 4) + 1); I[e, f] *= (1 - r.uniform(.08, .3) * np.exp(-((x[e, f] - cx) ** 2 + (y[e, f] - cy) ** 2) / q ** 2))[..., None] ** np.array([.7, 1., 1.4], 'f4')
    return I
def plier(I, vs=(), hs=(), seed=0, fort=1.):
    h, w = I.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype('f4'); f, c = bruit(h, w, 60, 2, seed + 30), bruit(h, w, 3, 2, seed + 31); H = np.zeros((h, w), 'f4')
    for ax, L in ((x, vs), (y, hs)):
        for i, v in enumerate(L): d = ax - v * (w if ax is x else h) + (c - .5) * 5; s = 1 if i % 2 else -1; I *= (1 + s * .055 * fort * np.sign(d) * np.exp(-np.abs(d) / (.022 * w)))[..., None]; I *= (1 - .30 * fort * np.exp(-(d / 1.5) ** 2) * np.clip((f - .35) * 4, 0, 1))[..., None]; I += (np.exp(-((d - 1.6) / 1.4) ** 2) * .07 * fort)[..., None]; H += s * np.exp(-np.abs(d) / (.012 * w)) * .7
    return H
def dechire(h, w, seed, amp=5, coins=(0, 18, 40)):
    r = np.random.RandomState(seed); y, x = np.mgrid[0:h, 0:w].astype('f4'); b = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); n = bruit(h, w, 30, 4, seed + 40); c = b - 1 - amp * 3 * np.clip(n - .40, 0, 1)
    for cx, cy in ((0, 0), (w, 0), (0, h), (w, h)): q = r.choice(coins); c = np.minimum(c, np.abs(x - cx) * r.uniform(.7, 1.4) + np.abs(y - cy) - q * (1 + (n - .5) * 2))
    for _ in range(4):
        s = r.randint(4); u, L, l = r.uniform(.1, .9), r.uniform(.02, .08) * h, r.uniform(2, 6); a_, b_, D, E = (x, y, w, h) if s < 2 else (y, x, h, w); e = b_ if s % 2 else E - 1 - b_; c = np.minimum(c, np.where(e < L, np.abs(a_ - u * D) + (n - .5) * 9 - l * (1 - e / L), 99))
    return np.clip(c + .5, 0, 1), np.exp(-np.clip(c, 0, 99) / 1.8) * (.3 + n)
def sort(nom, I, al=None, H=None, q=86, dim=None):
    o = I.clip(0, 1); o = np.dstack([o, al]) if al is not None else o; im = Image.fromarray((o * 255 + .5).astype('u1')); im = im.resize(dim, Image.LANCZOS) if dim else im; f = ART + nom + '.webp'; im.save(f, quality=q, method=6, exact=True); print(nom, im.size, os.path.getsize(f))
    if H is not None: H = (H - H.min()) / (H.max() - H.min() + 1e-6); Image.fromarray((H * 255).astype('u1')).resize((im.width // 2, im.height // 2), Image.LANCZOS).save(ART + nom + '_h.webp', quality=66, method=6)
def crayon_mine(I, pts, c, l=2.2, p=.75, seed=1): # trait de crayon à papier ou de crayon rouge
    h, w = I.shape[:2]; m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).line([tuple(map(float, q)) for q in pts], fill=255, width=max(1, int(round(l))), joint='curve'); m = nd.gaussian_filter(np.asarray(m, 'f4') / 255, .7); t = nd.gaussian_filter(np.random.RandomState(seed).rand(h, w).astype('f4'), .8); t = (t - t.min()) / (t.max() - t.min()); a = np.clip((m * (p + .35) - t * .75) * 3, 0, 1)[..., None]; I[:] = I * (1 - a) + I * np.array(c, 'f4') * a
def ecrit(w, h, items): # textes d'encre : (texte, x, y, police, taille, ancre[, angle])
    M = Image.new('L', (w, h), 0); d = ImageDraw.Draw(M)
    for t, x, y, f, s, an, *a in items:
        F = pol(f, s) if isinstance(f, str) else f
        if a and a[0]: L = F.getlength(t); q = Image.new('L', (int(L + 2 * s), int(s * 3)), 0); ImageDraw.Draw(q).text((q.width / 2, q.height / 2), t, font=F, fill=255, anchor='mm'); q = q.rotate(a[0], Image.BICUBIC, expand=True); M.paste(255, (int(x - q.width / 2), int(y - q.height / 2)), q)
        else: d.text((x, y), t, font=F, fill=255, anchor=an)
    return np.asarray(M, 'f4') / 255
def partition():
    im = Image.open(TO + 'partition.png').convert('RGBA'); w, h = im.size; a = np.asarray(im).astype('f4') / 255; e = nd.gaussian_filter(a[..., 3], .8); r = np.random.RandomState(2); I = vieux(h, w, 21, (.83, .755, .575), 6, .45); n = bruit(h, w, 60, 3, 4); e = np.clip(e * 1.35 * (.80 + .35 * n), 0, 1)[..., None]; I = I * (1 - e * .93) + np.array([.085, .065, .055], 'f4') * e * .93; y, x = np.mgrid[0:h, 0:w].astype('f4'); u = x / w - .5
    I *= (1 - .46 * np.exp(-np.abs(u) / .010) - .20 * np.exp(-np.abs(u) / .045) + .05 * np.exp(-((np.abs(u) - .10) / .05) ** 2))[..., None]; H = -np.exp(-np.abs(u) / .02) * 1.2 - np.exp(-np.abs(u) / .08) * .8 + (bruit(h, w, 5, 4, 8) - .5) * .5
    def main(t, x0, y0, s, an=3): m = ecrit(w, h, [(t, x0, y0, 'pinyon-script', s, 'mm', an)]); q = np.clip(m * 1.2 - nd.gaussian_filter(r.rand(h, w).astype('f4'), .8) * .5, 0, 1)[..., None]; I[:] = I * (1 - q * .62) + np.array([.16, .15, .17], 'f4') * q * .62
    main('Tous les soirs, avant 3 h 07', w * .755, h * .885, 78, 2.5); t = np.linspace(0, 6.6, 70); crayon_mine(I, np.stack([w * .132 + np.cos(t) * 230 * (1 + .03 * np.sin(t * 2)), h * .283 + np.sin(t) * 105 * (1 + .04 * t / 6)], 1), (.30, .30, .33), 4, .55, 3); d = np.hypot(x - w * 1.01, y - h * 1.02) - 150 - 14 * (n - .5); k = np.clip(-d / 2, 0, 1); I *= (1 - .16 * np.exp(-np.abs(d) / 12))[..., None]; I = I * (1 - k[..., None]) + I * np.array([.90, .86, .78], 'f4') * k[..., None]; al, li = dechire(h, w, 9, 6, (0, 0, 30)); I = I * (1 - li[..., None] * .5) + np.array([.70, .58, .38], 'f4') * li[..., None] * .5; sort('partition', I, al, H, 88, (1024, 716))
def carte():
    K = 2; w, h = 1408 * K, 1024 * K; y, x = np.mgrid[0:h, 0:w].astype('f4'); u, v = x / h, y / h; r = np.random.RandomState(8); n = bruit(h, w, 5, 7, 14) - .5; n2 = bruit(h, w, 3, 6, 25) - .5; n3 = bruit(h, w, 34, 4, 33) - .5
    Z = (v - (.83 - .13 * np.sin(u * 2.6 - .5) - .10 * np.exp(-((u - 1.22) / .16) ** 2) * 2.4)) * 1.15 + n * .34; Z = np.maximum(Z, .034 - np.hypot(u - .665, (v - .40) * 1.25) + n * .085 + n3 * .042)
    for k in range(9): t = k / 8; cx, cy = .52 + .34 * t + r.normal(0, .012), .27 + .27 * t + .03 * math.sin(t * 7) + r.normal(0, .01); Z = np.maximum(Z, r.uniform(.004, .013) - np.hypot((u - cx) * r.uniform(.7, 1.3), v - cy) + n * .036 + n3 * .044) if abs(cx - .665) > .05 else Z
    Z = nd.gaussian_filter(Z, 2.2); T = Z > 0; mer = nd.distance_transform_edt(~T).astype('f4') / K; ter = nd.distance_transform_edt(T).astype('f4') / K; I = vieux(h, w, 5, (.80, .705, .50), 7, .75); I *= np.where(T[..., None], np.array([.93, .90, .80], 'f4'), 1.); E = np.zeros((h, w), 'f4'); ENC = np.array([.125, .085, .060], 'f4')
    E = np.maximum(E, ((mer < 1.1) & (ter < 1.1)).astype('f4'))
    for d, o in ((4.5, .55), (9.5, .42), (16, .32), (24.5, .24), (35, .17)): E = np.maximum(E, np.exp(-((mer - d) / .42) ** 2) * o)
    prof = np.clip(mer * .20 * (1 + n2 * 1.3) + n * 9 + 2.5, 1, 70)
    for d, p, o in ((6, 5, .75), (14, 11, .6), (28, 18, .5)): c = np.exp(-((prof - d) / (np.hypot(*np.gradient(prof)) * K * .8 + 1e-3)) ** 2) * ((np.floor((x + y * .7) / (p * K * .55)) % 2) == 0); E = np.maximum(E, c * o * (~T) * (mer > 5))
    M = Image.new('L', (w, h), 0); d = ImageDraw.Draw(M); gx, gy = nd.sobel(nd.gaussian_filter(Z, 9), 1), nd.sobel(nd.gaussian_filter(Z, 9), 0); g = np.hypot(gx, gy) + 1e-9; B = T & ~nd.binary_erosion(T); ys, xs = np.nonzero(B); o = r.permutation(len(xs))[:len(xs) // 5]
    for i in o: # hachures des falaises
        a, b = xs[i], ys[i]; L = r.uniform(7, 21) * K; dx, dy = gx[b, a] / g[b, a], gy[b, a] / g[b, a]; q = r.normal(0, .12); d.line([(a, b), (a + (dx + dy * q) * L, b + (dy - dx * q) * L)], fill=int(r.uniform(110, 215)), width=1 if r.rand() < .6 else 2)
    ly, lx = np.nonzero(ter > 40); 
    for _ in range(26): # collines
        i = r.randint(len(lx)); cx, cy, R0 = lx[i], ly[i], r.uniform(12, 34) * K
        for a in np.arange(0, 6.28, .13): q = r.uniform(.75, 1.15); c, s = math.cos(a), math.sin(a); d.line([(cx + c * R0 * .45, cy + s * R0 * .32), (cx + c * R0 * q, cy + s * R0 * .72 * q)], fill=int(90 + 110 * max(0, c * .6 + s * .8)), width=1)
    E = np.maximum(E, np.asarray(M, 'f4') / 255 * T * .85); M = Image.new('L', (w, h), 0); d = ImageDraw.Draw(M); RX, RY, RR = .235 * h, .40 * h, .150 * h
    for i in range(32): a = i * math.pi / 16; d.line([(RX + math.cos(a) * RR * 1.10, RY + math.sin(a) * RR * 1.10), (RX + math.cos(a) * 4000, RY + math.sin(a) * 4000)], fill=120 if i % 4 == 0 else 70, width=1 + (i % 8 == 0))
    E = np.maximum(E, np.asarray(M, 'f4') / 255 * (~T) * .8); libre = np.ones((h, w), bool)
    def zone(a, b, c, e): libre[int(b * h):int(e * h), int(a * h):int(c * h)] = False
    zone(.055, .20, .415, .60); zone(.955, .035, 1.34, .285); M = Image.new('L', (w, h), 0); d = ImageDraw.Draw(M); sm, st, it = pol('im-fell-dw-pica', 13 * K), pol('im-fell-dw-pica', 8.5 * K), pol('im-fell-dw-pica', 20 * K)
    noms = [('Phare de l’Enfer-Bas', .716, .360, 'im-fell-english-sc', 19, 'lm'), ('Feu fixe blanc. Portée 19 milles', .722, .386, 'im-fell-dw-pica', 11, 'lm'), ('Chaussée des Noyés', .60, .475, 'im-fell-dw-pica', 19, 'mm', -40), ('Les Dormeuses', .845, .470, 'im-fell-dw-pica', 17, 'lm'), ('Passe de l’Espérance', .52, .60, 'im-fell-dw-pica', 20, 'mm', 8), ('Le Grand Couteau', .505, .232, 'im-fell-dw-pica', 15, 'mm'), ('Grève des Lanternes', 1.215, .585, 'im-fell-dw-pica', 17, 'mm', 64), ('Montbrun', .46, .925, 'im-fell-english-sc', 24, 'mm'), ('MER  D’IROISE', .60, .115, 'im-fell-english-sc', 38, 'mm')]
    for t, a, b, f, s, an, *q in noms: L = pol(f, s * K).getlength(t) / h; (zone(a - (L / 2 if an == 'mm' else 0) - .01, b - .02, a + (L / 2 if an == 'mm' else L) + .01, b + .02) if not q or abs(q[0]) < 15 else zone(a - .10, b - .09, a + .10, b + .09))
    for j in np.arange(.05, .98, .044): # sondes
        for i in np.arange(.045, 1.34, .047):
            a, b = int((i + r.uniform(-.013, .013)) * h), int((j + r.uniform(-.012, .012)) * h)
            if 0 < a < w and 0 < b < h and mer[b, a] > 13 and libre[max(0, b - 16 * K):b + 16 * K, max(0, a - 13 * K):a + 13 * K].all(): d.text((a, b), str(int(prof[b, a])), font=sm, fill=225, anchor='mm'); (r.rand() < .30) and d.text((a + 11 * K, b + 6 * K), r.choice(['S.', 'R.', 'V.', 'Gr.', 'Coq.']), font=st, fill=170, anchor='mm')
    for _ in range(46): # roches à fleur d'eau
        t = r.rand(); a, b = (.50 + .37 * t + r.normal(0, .03)) * h, (.25 + .31 * t + r.normal(0, .028)) * h
        if mer[int(b), int(a)] > 6 and libre[int(b), int(a)]: q = 4 * K; d.line([(a - q, b), (a + q, b)], fill=230, width=K); d.line([(a, b - q), (a, b + q)], fill=230, width=K); [d.point((a + math.cos(z) * q * 1.9, b + math.sin(z) * q * 1.9), fill=230) or d.ellipse([a + math.cos(z) * q * 1.9 - 1, b + math.sin(z) * q * 1.9 - 1, a + math.cos(z) * q * 1.9 + 1, b + math.sin(z) * q * 1.9 + 1], fill=220) for z in np.arange(0, 6.28, .52)]
    # rose des vents
    for q, z in ((1.04, 3), (1.0, 1), (.90, 1), (.42, 2), (.39, 1)): d.ellipse([RX - RR * q, RY - RR * q, RX + RR * q, RY + RR * q], outline=235, width=z)
    for i in range(360): a = math.radians(i); q = .90 if i % 10 == 0 else .95 if i % 5 == 0 else .975; d.line([(RX + math.cos(a) * RR * q, RY + math.sin(a) * RR * q), (RX + math.cos(a) * RR, RY + math.sin(a) * RR)], fill=215, width=1)
    for lv, (n_, R1, R2, off) in enumerate(((16, .60, .17, 11.25), (8, .70, .16, 22.5), (4, .74, .19, 45), (4, .90, .20, 0))):
        for i in range(n_):
            a = math.radians(off + i * 360 / n_ - 90); P = lambda q, z: (RX + math.cos(a + z) * RR * q, RY + math.sin(a + z) * RR * q); w_ = math.pi / (n_ if n_ > 8 else 4.0 if n_ == 4 else 8); d.polygon([(RX, RY), P(R2, -w_), P(R1, 0)], fill=0, outline=240); d.polygon([(RX, RY), P(R2, w_), P(R1, 0)], fill=240, outline=240)
    fx, fy = RX, RY - RR * 1.17; d.polygon([(fx, fy - 30 * K), (fx - 6 * K, fy - 8 * K), (fx, fy + 8 * K), (fx + 6 * K, fy - 8 * K)], fill=240)
    for e in (-1, 1): d.polygon([(fx + e * 2 * K, fy + 6 * K), (fx + e * 8 * K, fy - 10 * K), (fx + e * 16 * K, fy - 14 * K), (fx + e * 19 * K, fy - 5 * K), (fx + e * 13 * K, fy - 5 * K), (fx + e * 9 * K, fy + 2 * K), (fx + e * 4 * K, fy + 9 * K)], fill=240)
    d.rectangle([fx - 10 * K, fy + 7 * K, fx + 10 * K, fy + 10 * K], fill=240); [d.text((RX + dx * RR * 1.15, RY + dy * RR * 1.15), t, font=pol('im-fell-english-sc', 20 * K), fill=240, anchor='mm') for t, dx, dy in (('E', 1, 0), ('O', -1, 0), ('S', 0, 1))]
    # phare
    lx_, ly_ = .665 * h, .398 * h; [d.line([(lx_ + math.cos(a) * 8 * K, ly_ + math.sin(a) * 8 * K), (lx_ + math.cos(a) * (15 if i % 2 else 21) * K, ly_ + math.sin(a) * (15 if i % 2 else 21) * K)], fill=250, width=K) for i, a in enumerate(np.arange(0, 6.28, .3927))]; d.ellipse([lx_ - 5 * K, ly_ - 5 * K, lx_ + 5 * K, ly_ + 5 * K], fill=250)
    # cartouche
    cx = 1.147 * h; TX = [('CARTE PARTICULIÈRE', cx, .072 * h, 'im-fell-english-sc', 27 * K, 'mm'), ('des abords de', cx, .102 * h, 'im-fell-dw-pica', 17 * K, 'mm'), ('L’ENFER-BAS', cx, .144 * h, 'im-fell-english-sc', 46 * K, 'mm'), ('levée en 1874 par les ingénieurs', cx, .187 * h, 'im-fell-dw-pica', 15 * K, 'mm'), ('hydrographes de la Marine', cx, .207 * h, 'im-fell-dw-pica', 15 * K, 'mm'), ('Sondes en mètres, aux plus basses mers', cx, .248 * h, 'im-fell-dw-pica', 12.5 * K, 'mm')]; d.line([(cx - 120 * K, .228 * h), (cx + 120 * K, .228 * h)], fill=230, width=K); d.ellipse([cx - 4 * K, .228 * h - 4 * K, cx + 4 * K, .228 * h + 4 * K], fill=235)
    [d.rectangle([(cx - q * K), (.040 * h - z * K), (cx + q * K), (.270 * h + z * K)], outline=235, width=l) for q, z, l in ((188, 0, 3 * K // 2), (182, -6, 1))]
    E = np.maximum(E, np.asarray(M, 'f4') / 255); E = np.maximum(E, ecrit(w, h, TX + [(t, a * h, b * h, f, s * K, an, *q) for t, a, b, f, s, an, *q in noms])); car = (np.abs(x - cx) < 190 * K) & (y > .038 * h) & (y < .272 * h); 
    # cadre gradué
    m = 15 * K; q = 11 * K; F = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); s = np.where(np.minimum(y, h - 1 - y) < np.minimum(x, w - 1 - x), x, y); E = np.where(F < m + q + 3 * K, 0, E); E = np.maximum(E, ((np.abs(F - m) < 1.6 * K) | (np.abs(F - m - q) < 1.2 * K) | (np.abs(F - m - q * .5) < .6 * K) & (F < m + q)).astype('f4')); E = np.maximum(E, ((F > m) & (F < m + q * .5) & (np.floor(s / (h / 24)) % 2 == 0)) * .92); E = np.maximum(E, ((F > m + q * .5) & (F < m + q) & (np.abs((s % (h / 120)) - 1) < 1.1)) * .8)
    e = np.clip(nd.gaussian_filter(E, .75) * 1.2 * (.72 + .5 * bruit(h, w, 80, 3, 3)), 0, 1)[..., None]; I = I * (1 - e * .92) + ENC * e * .92; I = np.where((mer < 7)[..., None] & ~T[..., None], I * np.array([.93, .97, .97], 'f4'), I); q = np.exp(-(np.hypot(x - lx_, y - ly_) / (24 * K)) ** 2)[..., None]; I = I * (1 - q * .4) + I * np.array([1.1, .92, .40], 'f4') * q * .4
    # crayon rouge du gardien
    ro = (.62, .10, .07); t = np.linspace(0, 1, 60); P = np.stack([(.36 + .78 * t ** 1.05) * h, (.075 + .52 * t ** 1.9 + .012 * np.sin(t * 9)) * h], 1)
    for i in range(0, 57, 3): crayon_mine(I[:], P[i:i + 3], ro, 3.4 * K, .75, i)
    for a, b in (((1.118, .575), (1.166, .625)), ((1.166, .572), (1.116, .628))): crayon_mine(I, [(a[0] * h, a[1] * h), ((a[0] + b[0]) / 2 * h + 5, (a[1] + b[1]) / 2 * h - 4), (b[0] * h, b[1] * h)], ro, 4.5 * K, .95, 71)
    t = np.linspace(0, 6.9, 60); crayon_mine(I, np.stack([(1.262 + .052 * np.cos(t)) * h, (.665 + .038 * np.sin(t) + .002 * t) * h], 1), ro, 3.6 * K, .8, 72); hd = np.clip(ecrit(w, h, [('23 déc. 1911', 1.055 * h, .712 * h, 'pinyon-script', 29 * K, 'mm', 4), ('l’autre lumière ?', 1.225 * h, .748 * h, 'pinyon-script', 31 * K, 'mm', 5)]) * 1.3 - nd.gaussian_filter(r.rand(h, w).astype('f4'), .9) * .35, 0, 1)[..., None]; I = I * (1 - hd * .86) + np.array([.42, .06, .05], 'f4') * hd * .86
    # rond de tasse, plis, punaises
    d_ = np.hypot(x - .30 * h, y - .80 * h) / K; k = bruit(h, w, 8, 3, 61); I *= (1 - (.26 * np.exp(-((d_ - 58) / 2.0) ** 2) + .10 * np.exp(-((d_ - 54) / 6) ** 2) + .035 * (d_ < 58)) * np.clip((k - .25) * 2.2, 0, 1))[..., None] ** np.array([.8, 1, 1.3], 'f4'); H = plier(I, (.25, .5, .75), (.5,), 3, 1.25); al, li = dechire(h, w, 12, 7 * K, (0, 20 * K, 60 * K)); I = I * (1 - li[..., None] * .6) + np.array([.66, .54, .34], 'f4') * li[..., None] * .6
    for a, b in ((.018, .024), (.982, .024), (.018, .976), (.982, .976)): # punaises de laiton
        q = np.hypot(x - a * w, y - b * h) / K; so = np.hypot(x - a * w - 3 * K, y - b * h - 4 * K) / K; I *= (1 - .55 * np.exp(-(so / 9) ** 4))[..., None]; k = np.clip(8.5 - q, 0, 1)[..., None]; lu = np.clip(.62 - (x - a * w + (y - b * h) * 1.2) / K * .045, .15, 1.2) + np.exp(-((x - a * w + 2.6 * K) ** 2 + (y - b * h + 3 * K) ** 2) / (2.2 * K) ** 2) * .7; I = I * (1 - k) + np.array([.80, .58, .25], 'f4') * lu[..., None] * k; al = np.maximum(al, k[..., 0])
    H = H + (bruit(h, w, 6, 4, 90) - .5) * .9; sort('carte', I, al, H, 84, (1408, 1024))
# ---------------------------------------------------------------- craies grasses
class Craie:
    def __init__(c, w, h, seed, ton): c.w, c.h, c.r = w, h, np.random.RandomState(seed); c.I = vieux(h, w, seed, ton, 3, .5); a, b = (nd.gaussian_filter(c.r.rand(h, w).astype('f4'), s) for s in (1.3, 2.6)); g = (a - a.mean()) / a.std() * .75 + (b - b.mean()) / b.std() * .5; c.t = 1 / (1 + np.exp(-g * 1.5)); c.H = np.zeros((h, w), 'f4')
    def pose(c, m, col, p):
        m = nd.gaussian_filter(m, 1.1); a = np.clip((m * (p + .28) - c.t * .92) * 3.2, 0, 1); k = a[..., None]; col = np.array(col, 'f4'); c.I = c.I * (1 - k * .92) + (col * (.78 + .22 * c.I / .8)) * k * .92; c.H = np.maximum(c.H, a * .8)
    def trait(c, P, col, l=9, p=.75, tr=3.): # la main tremble un peu, la pression varie
        P = np.array(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(4, int(d[-1] / 14)); s = np.linspace(0, d[-1], n); Q = np.stack([np.interp(s, d, P[:, i]) for i in (0, 1)], 1); j = nd.gaussian_filter1d(c.r.normal(0, 1, (n, 2)), 2.2, axis=0, mode='nearest') * tr * 2.2; Q += j; m = Image.new('F', (c.w, c.h), 0); D = ImageDraw.Draw(m); pr = 1 + .30 * nd.gaussian_filter1d(c.r.normal(0, 1, n), 3) * 2.2
        for i in range(n - 1): q = float(np.clip(pr[i], .55, 1.25)); W_ = l * (.85 + .25 * q); D.line([tuple(Q[i]), tuple(Q[i + 1])], fill=q, width=int(round(W_))); D.ellipse([Q[i, 0] - W_ / 2, Q[i, 1] - W_ / 2, Q[i, 0] + W_ / 2, Q[i, 1] + W_ / 2], fill=q)
        c.pose(np.asarray(m, 'f4'), col, p)
    def rond(c, x, y, a, b, col, l=8, p=.75, t0=0): t = np.linspace(t0, t0 + 6.9, 40); c.trait(np.stack([x + np.cos(t) * a, y + np.sin(t) * b], 1), col, l, p, 1.6)
    def plein(c, poly, col, l=11, pas=10, ang=.5, p=.55): # remplissage en zigzag, qui déborde un peu
        poly = np.array(poly, float); ca, sa = math.cos(ang), math.sin(ang); R_ = np.array([[ca, sa], [-sa, ca]]); q = poly @ R_.T; y0, y1 = q[:, 1].min(), q[:, 1].max(); P = []; s = 1
        for y in np.arange(y0 + 3, y1, pas):
            X = [];
            for a, b in zip(q, np.roll(q, -1, 0)):
                if (a[1] - y) * (b[1] - y) < 0: X.append(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]))
            if len(X) >= 2: a, b = min(X) + c.r.normal(0, 4), max(X) + c.r.normal(0, 4); P += [(a, y), (b, y + pas * .5)][::s]; s = -s
        if len(P) > 2: c.trait(np.array(P) @ R_, col, l, p, 2.)
    def enfant(c, x, y, s, robe, cheveux, dort=1, bras=None, fille=1, court=0):
        K_ = (.10, .09, .10); c.rond(x, y - 62 * s, 20 * s, 21 * s, K_, 6 * s + 2, .7); a = [(x - 9 * s, y - 40 * s), (x + 9 * s, y - 40 * s), (x + (24 if fille else 13) * s, y + 12 * s), (x - (24 if fille else 13) * s, y + 12 * s)]; c.plein(a, robe, 9 * s + 2, 7 * s, .4, .8); c.trait(a + a[:1], robe, 6 * s + 2, .85, 1.5)
        for e in (-1, 1): c.trait([(x + e * 8 * s, y + 12 * s), (x + e * (9 + court * 14 * (e > 0)) * s, y + 40 * s), (x + e * 9 * s + (7 + court * 20) * s, y + 41 * s)], K_, 5 * s + 2, .75, 1.2); c.trait([(x + e * 8 * s, y - 32 * s), (bras[(e + 1) // 2] if bras else (x + e * 32 * s, y - 14 * s))], K_, 5 * s + 1, .7, 1.2)
        for k in range(9 if fille else 6): t = -2.9 + k * (2.75 / (8 if fille else 5)); c.trait([(x + math.cos(t) * 17 * s, y - 62 * s + math.sin(t) * 19 * s), (x + math.cos(t) * 25 * s, y - 62 * s + math.sin(t) * 27 * s + (12 * s if fille and k in (0, 8) else 0))], cheveux, 6 * s + 1, .8, 1.)
        for e in (-1, 1):
            if dort: t = np.linspace(.3, 2.84, 7); c.trait(np.stack([x + e * 8 * s + np.cos(t) * 5 * s, y - 65 * s + np.sin(t) * 4 * s], 1), K_, 3 * s + 1.5, .9, .5)
            else: c.rond(x + e * 8 * s, y - 65 * s, 2.4 * s, 2.8 * s, K_, 3 * s + 1.5, .95)
        t = np.linspace(.5, 2.64, 7); c.trait([(x - 7 * s, y - 51 * s), (x + 7 * s, y - 51 * s)] if dort else np.stack([x + np.cos(t) * 9 * s, y - 56 * s + np.sin(t) * 7 * s], 1), (.62, .10, .08), 3.5 * s + 1.5, .85, .6)
LET = {'O': [[(0, 0), (.6, 0), (.7, .5), (.6, 1), (.1, 1), (0, .5), (0, 0)]], 'N': [[(0, 1), (0, 0), (.6, 1), (.6, 0)]], 'R': [[(0, 1), (0, 0), (.5, .05), (.5, .45), (0, .5), (.6, 1)]], 'E': [[(.55, 0), (0, 0), (0, 1), (.55, 1)], [(0, .5), (.45, .5)]], 'V': [[(0, 0), (.3, 1), (.6, 0)]], 'I': [[(.1, 0), (.1, 1)]], 'T': [[(0, 0), (.7, 0)], [(.35, 0), (.35, 1)]], 'U': [[(0, 0), (0, .8), (.3, 1), (.6, .8), (.6, 0)]], 'S': [[(.55, .08), (.2, 0), (0, .25), (.5, .6), (.4, 1), (0, .92)]], 'C': [[(.55, .1), (.2, 0), (0, .5), (.2, 1), (.55, .9)]], 'H': [[(0, 0), (0, 1)], [(.6, 0), (.6, 1)], [(0, .5), (.6, .5)]], 'P': [[(0, 1), (0, 0), (.5, .1), (.5, .5), (0, .55)]], 'A': [[(0, 1), (.3, 0), (.6, 1)], [(.12, .65), (.5, .65)]], 'D': [[(0, 0), (0, 1), (.4, .9), (.6, .5), (.4, .1), (0, 0)]], 'M': [[(0, 1), (.05, 0), (.35, .6), (.65, 0), (.7, 1)]], 'L': [[(0, 0), (0, 1), (.5, 1)]]}
def mots(c, t, x, y, s, col, l=8, env=()):
    for i, ch in enumerate(t):
        if ch in LET: dy, k = c.r.normal(0, .06) * s, c.r.uniform(.9, 1.12); [c.trait([(x + ((.6 - a) if i in env else a) * s * k, y + dy + b * s * k) for a, b in q], col, l, .85, 1.2) for q in LET[ch]]
        x += s * (.92 if ch in 'IN' and ch != 'N' else .95 if ch != ' ' else .55) * (.55 if ch == 'I' else 1)
NO, BL, RO, VE_, JA, BR, OR, VI, GR, RS = (.09, .085, .10), (.10, .20, .52), (.66, .10, .08), (.12, .36, .14), (.88, .66, .08), (.34, .19, .09), (.85, .36, .06), (.36, .14, .42), (.42, .41, .42), (.84, .42, .46)
def dessin1(): # le pensionnat, onze enfants endormis, et la dame
    W, H = 1120, 800; c = Craie(W, H, 31, (.82, .76, .62)); [c.trait([(x, 26 + 9 * math.sin(x)), (x + 150, 40 + 8 * math.cos(x)), (x + 40, 70), (x + 170, 82)], BL, 15, .52, 3) for x in range(10, W - 120, 105)]; c.plein([(930 + 46 * math.cos(a), 150 + 46 * math.sin(a)) for a in np.linspace(0, 6.28, 20)], JA, 12, 10, .7, .85); c.rond(930, 150, 48, 48, JA, 9, .85)
    for x, y in ((70, 150), (190, 120), (800, 130), (1050, 210), (120, 250)): [c.trait([(x - 13 * math.cos(a), y - 13 * math.sin(a)), (x + 13 * math.cos(a), y + 13 * math.sin(a))], JA, 6, .85, .8) for a in (0, 1.05, 2.1)]
    M = [(330, 250), (790, 246), (796, 560), (326, 564)]; c.plein(M, (.72, .52, .34), 15, 17, 1.35, .40); c.trait(M + M[:1], BR, 11, .85, 3); T = [(300, 256), (420, 158), (712, 152), (826, 252)]; c.plein(T, RO, 13, 13, .25, .70); c.trait(T + T[:1], RO, 11, .9, 3); C = [(516, 246), (520, 92), (606, 90), (610, 244)]; c.plein(C, (.72, .52, .34), 12, 12, 1.4, .55); c.trait(C, BR, 10, .85, 2.5); c.trait([(504, 96), (562, 24), (622, 92), (504, 96)], RO, 11, .9, 2); c.rond(563, 134, 29, 29, NO, 7, .9); c.trait([(563, 134), (584, 137)], NO, 6, .95, .6); c.trait([(563, 134), (581, 112)], NO, 5, .95, .6)
    for j in range(2):
        for i in range(5):
            if j and i == 2: continue
            x, y = 366 + i * 88, 290 + j * 118; q = [(x, y), (x + 46, y - 1), (x + 47, y + 62), (x - 1, y + 63)]; c.plein(q, JA if (i, j) != (3, 0) else NO, 10, 9, .6, .8); c.trait(q + q[:1], BR, 7, .85, 1.5); c.trait([(x + 23, y), (x + 23, y + 62)], BR, 5, .85, 1); c.trait([(x, y + 30), (x + 46, y + 31)], BR, 5, .85, 1)
    c.plein([(536, 480), (592, 480), (594, 562), (534, 562)], NO, 10, 9, 1.2, .8); [c.trait([(x, 640 + 6 * math.sin(x)), (x + 14, 606), (x + 30, 642), (x + 46, 610), (x + 62, 640)], VE_, 10, .7, 2) for x in range(4, W - 40, 58)]
    col = [RO, BL, JA, VE_, VI, OR, RS, BL, VE_]; ch = [BR, NO, JA, BR, OR, NO, BR, JA, NO]; X = [60 + i * 84 for i in range(9)]
    for i in range(9): c.enfant(X[i], 700, 1.05, col[i], ch[i], 1, [(X[i] - 42, 688), (X[i] + 42, 688)], i % 2 == 0)
    x = 892; D = [(x - 15, 380), (x + 15, 380), (x + 74, 742), (x - 70, 744)]; c.plein(D, NO, 15, 11, 1.25, .95); c.plein(D, NO, 13, 13, .3, .7); c.trait(D + D[:1], NO, 10, .95, 3); c.rond(x, 338, 28, 36, NO, 7, .85); c.plein([(x + 18 * math.cos(a), 296 + 14 * math.sin(a)) for a in np.linspace(0, 6.28, 12)], GR, 9, 7, .3, .9); [c.rond(x + e * 10, 332, 3, 4, NO, 5, 1) for e in (-1, 1)]; c.trait([(x - 10, 356), (x + 10, 356)], NO, 5, .9, .5); c.trait([(x - 14, 410), (x - 90, 520), (x - 150, 610), (x - 162, 628)], NO, 10, .9, 2); c.trait([(x + 14, 410), (x + 74, 500), (x + 104, 610)], NO, 10, .9, 2); [c.trait([(x - 162, 628), (x - 162 + 18 * math.cos(a), 628 + 18 * math.sin(a))], NO, 5, .9, .8) for a in (1.2, 1.9, 2.7)]; c.rond(x, 436, 14, 14, JA, 8, 1)
    c.enfant(1010, 712, .92, OR, BR, 0, [(980, 690), (1048, 690)], 1, 1); c.enfant(1078, 708, .92, BL, JA, 0, [(1048, 690), (1110, 668)], 0, 1); al, li = dechire(H, W, 5, 6, (0, 30, 55)); I = c.I * (1 - li[..., None] * .5) + np.array([.62, .52, .36], 'f4') * li[..., None] * .5; c.I = I; hh = plier(c.I, (.5,), (.5,), 7, .8); punaise(c.I, al, (.5, .03)); sort('dessin1', c.I, al, c.H + hh * .5, 86, (896, 640))
def punaise(I, al, *P):
    h, w = al.shape; y, x = np.mgrid[0:h, 0:w].astype('f4')
    for a, b in P: q = np.hypot(x - a * w, y - b * h); I *= (1 - .55 * np.exp(-(np.hypot(x - a * w - 4, y - b * h - 6) / 14) ** 4))[..., None]; k = np.clip(13 - q, 0, 1)[..., None]; lu = np.clip(.62 - (x - a * w + (y - b * h) * 1.2) * .028, .15, 1.2) + np.exp(-((x - a * w + 4) ** 2 + (y - b * h + 5) ** 2) / 12.) * .7; I[:] = I * (1 - k) + np.array([.80, .58, .25], 'f4') * lu[..., None] * k; al[:] = np.maximum(al, k[..., 0])
def dessin2(): # les deux qui ont couru, la nuit, sur la route
    W, H = 1120, 800; c = Craie(W, H, 47, (.80, .74, .60)); c.plein([(8, 10), (W - 10, 12), (W - 8, 330), (10, 330)], BL, 17, 17, .12, .62); c.plein([(8, 10), (W - 10, 12), (W - 8, 300), (10, 300)], NO, 14, 23, -.35, .34); R_ = [(470, 330), (600, 330), (880, 780), (150, 782)]; c.plein(R_, GR, 16, 14, .1, .55); c.trait([(470, 330), (150, 782)], NO, 11, .9, 3); c.trait([(600, 330), (880, 780)], NO, 11, .9, 3); [c.trait([(533 - i * 5, 372 + i * i * 14), (531 - i * 6, 392 + i * i * 17)], JA, 8 + i * 2, .8, 1) for i in range(5)]
    M = [(690, 210), (900, 206), (904, 332), (688, 334)]; c.plein(M, (.74, .56, .38), 13, 10, 1.3, .75); c.trait(M + M[:1], BR, 9, .9, 2); c.trait([(670, 212), (796, 128), (922, 206), (670, 212)], RO, 11, .9, 2.5); c.plein([(690, 206), (796, 136), (904, 204)], RO, 11, 10, .3, .8)
    for i in range(9): x, y = 706 + (i % 5) * 40, 226 + (i // 5) * 54; q = [(x, y), (x + 26, y), (x + 26, y + 34), (x, y + 34)]; c.plein(q, JA, 8, 6, .5, .95); c.trait(q + q[:1], BR, 4, .9, .8); c.rond(x + 13, y + 14, 5, 6, NO, 4, .95); [c.trait([(x + 13 + e * 5, y + 26), (x + 13 + e * 11, y + 12)], NO, 3, .95, .4) for e in (-1, 1)]
    for x, y, s in ((70, 330, 1.15), (210, 316, .85), (330, 326, .7), (1010, 340, 1.2)): c.trait([(x, y + 60 * s), (x, y - 40 * s)], BR, 13 * s, .95, 2); c.plein([(x + 58 * s * math.cos(a) * (1 + .2 * math.sin(a * 5)), y - 80 * s + 70 * s * math.sin(a)) for a in np.linspace(0, 6.28, 16)], VE_, 14, 11, .8, .8); c.plein([(x + 50 * s * math.cos(a), y - 80 * s + 60 * s * math.sin(a)) for a in np.linspace(0, 6.28, 14)], NO, 11, 16, -.6, .5)
    [c.trait([(x, 372 + 5 * math.sin(x)), (x + 12, 340), (x + 26, 372), (x + 40, 344), (x + 54, 370)], VE_, 9, .75, 2) for x in list(range(4, 400, 52)) + list(range(660, W - 50, 52))]; c.plein([(1000 + 34 * math.cos(a), 78 + 34 * math.sin(a)) for a in np.linspace(0, 6.28, 16)], JA, 11, 8, .6, 1)
    c.enfant(420, 620, 1.9, OR, BR, 0, [(352, 560), (505, 590)], 1, 1); c.enfant(596, 616, 1.85, RO, JA, 0, [(505, 590), (664, 548)], 0, 1); mots(c, 'ON REVIENDRA', 60, 706, 62, BL, 11, (3,)); al, li = dechire(H, W, 15, 6, (0, 24, 70)); c.I = c.I * (1 - li[..., None] * .5) + np.array([.62, .52, .36], 'f4') * li[..., None] * .5; hh = plier(c.I, (.33, .66), (), 9, .8); punaise(c.I, al, (.04, .05), (.96, .05)); sort('dessin2', c.I, al, c.H + hh * .5, 86, (896, 640))
if __name__ == '__main__':
    for n in sys.argv[1:]: globals()[n]()

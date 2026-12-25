"""Matières du jeu, composées à partir de vraies photos libres de droits (Poly Haven et ambientCG, licence CC0).
python3 matieres.py [nom…]"""
from base import *
import sys, zlib

def blocs(T, rangs, joint, coin, wx=0, wy=0, n=N):
    """rangs = [(hauteur, décalage, [largeurs])…] ; rend numéro du bloc, coordonnées locales (m) et distance au bord (m, > 0 dedans)"""
    e = T / n; ID = np.full((n, n), -1, np.int32); LX = np.zeros((n, n), F); LY = np.zeros((n, n), F); D = np.full((n, n), -1, F); y = 0; k = 0; info = []; mg = int(.05 / e) + 2
    for h, dec, L in rangs:
        x = dec
        for l in L:
            i0, i1 = int(np.floor(x / e)) - mg, int(np.ceil((x + l) / e)) + mg; j0, j1 = int(np.floor(y / e)) - mg, int(np.ceil((y + h) / e)) + mg; J, I = np.arange(j0, j1), np.arange(i0, i1); ix = np.ix_(J % n, I % n)
            X = (I[None] + .5).astype(F) * e - (x + l / 2); Y = (J[:, None] + .5).astype(F) * e - (y + h / 2); X = X + (wx[ix] if np.ndim(wx) else wx); Y = Y + (wy[ix] if np.ndim(wy) else wy); rr = coin(k) if callable(coin) else coin
            qx = np.abs(X) - (l - joint) / 2 + rr; qy = np.abs(Y) - (h - joint) / 2 + rr; d = rr - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0); X, Y = np.broadcast_arrays(X, Y); w = d > D[ix]
            for A, B in ((ID, k), (LX, X), (LY, Y), (D, d)): t = A[ix]; t[w] = B if np.ndim(B) == 0 else B[w]; A[ix] = t
            info.append((l, h)); k += 1; x += l
        y += h
    return ID, LX, LY, D, info
def coupe(T, m, lo, hi, r): # partage T en m longueurs irrégulières
    a = r.uniform(lo, hi, m); return list(a / a.sum() * T)
def pioche(ph, ID, LX, LY, r, tours=(0, 1, 2, 3), qui=None):
    """habille chaque bloc d'un morceau de photo différent ; ph = liste de photos à la même densité ; rend couleur relative, hauteur, rugosité"""
    k = ID.max() + 1; P = qui if qui is not None else r.integers(0, len(ph), k); ox, oy = r.integers(0, 4096, k), r.integers(0, 4096, k); tq = np.array(tours)[r.integers(0, len(tours), k)]; mi = r.integers(0, 2, k) * 2 - 1
    C = np.zeros(ID.shape + (3,), F); H = np.zeros(ID.shape, F); R = np.zeros(ID.shape, F)
    for i, f in enumerate(ph):
        m = (P[ID] == i) & (ID >= 0); q = ID[m]; x = np.rint(LX[m] * f.dens).astype(np.int32) * mi[q]; y = np.rint(LY[m] * f.dens).astype(np.int32); t = tq[q]; U = np.select([t == 0, t == 1, t == 2], [x, -y, -x], y) + ox[q]; V = np.select([t == 0, t == 1, t == 2], [y, x, -y], -x) + oy[q]; U %= f.M; V %= f.M
        C[m] = (f.c / f.m)[V, U]; H[m] = f.h[V, U]; R[m] = f.r[V, U]
    return C, H, R
def teinte(C, sat, k=1.): # couleurs relatives : part de couleur gardée, contraste
    l = (C @ np.array([.2126, .7152, .0722], F))[..., None]; return np.maximum(l * (1 - sat) + C * sat, 1e-3) ** k

def pierre(T=2.2):
    d = dens(T); r = np.random.default_rng(41); e = T / N
    hs = np.array([.34, .27, .40, .31, .37, .30, .21]); hs = hs / hs.sum() * T; R = [(h, r.uniform(0, T), coupe(T, int(r.integers(3, 6)) if h > .25 else 6, .30, .75, r)) for h in hs]
    wx = fbm(14, 5, 71) * .010 + fbm(60, 3, 72) * .0035; wy = fbm(14, 5, 73) * .009 + fbm(60, 3, 74) * .0035
    ID, LX, LY, D, info = blocs(T, R, .014, lambda k: float(np.random.default_rng(900 + k).uniform(.012, .034)), wx, wy); K = len(info)
    ph = [Photo('rock_05', 1.5, d, relief=.75, lisse=.12), Photo('sandstone_cracks', 1.7, d, relief=.8, lisse=.12), Photo('rock_face_03', 1.8, d, relief=.45, lisse=.09), Photo('mossy_rock', 1.5, d, relief=.6, lisse=.10), Photo('Rock020', 1.6, d, relief=.5, lisse=.10)]
    C, H, Ru = pioche(ph, ID, LX, LY, r, qui=r.choice(5, K, p=[.33, .29, .22, .06, .10]))
    C = teinte(C, .32, .72); t = r.uniform(.72, 1.22, K); ch = r.uniform(0, 1, K); base = np.stack([mix(np.array([.112, .108, .100], F), np.array([.128, .104, .074], F), F(q)) for q in ch]) * t[:, None]
    f = r.normal(0, .010, (K, 2)); sail = r.uniform(-.004, .007, K); I = np.maximum(ID, 0)
    prof = .017 * (1 - np.exp(-np.maximum(D, 0) / .011)); hb = prof + sail[I] + f[I, 0] * LX + f[I, 1] * LY + H * ss(0, .02, D)
    ms = Photo('coast_sand_01', .9, d, relief=.8, lisse=.05); mp = Photo('plaster_grey_04', 1.1, d); mh = ms.g(ms.h) + .004 + fbm(9, 5, 75) * .006; mc = ms.ton((.118, .108, .088), .4, .9); mc = ms.g(mc) * (.85 + .15 * mp.g(mp.l))[..., None]
    a = ss(-.0025, .0015, D + (hb - mh) * .35 + fbm(120, 2, 76) * .0015); h = mh * (1 - a) + np.maximum(hb, mh * .6) * a
    c = mix(mc, base[I] * C, a); hum = n01(fbm(2, 6, 77)); c = c * (1 - .34 * ss(.55, .95, hum))[..., None]; c = mix(c, c * np.array([.80, 1.02, .70], F), .55 * ss(.62, .95, n01(fbm(5, 6, 78))) * ss(.012, 0, D))
    c = c * creux(h, T, .010, 1.0)[..., None] * creux(h, T, .035, .7)[..., None]
    save('pierre', c, h, .80 + .16 * (Ru - .5) - .18 * ss(.6, .95, hum), force=1.0, T=T)

def dalles(T=3.0):
    d = dens(T); r = np.random.default_rng(52); hs = coupe(T, 5, .9, 1.15, r); R = [(h, r.uniform(0, T), coupe(T, int(r.integers(4, 6)), .75, 1.35, r)) for h in hs]
    wx = fbm(20, 4, 81) * .005 + fbm(90, 2, 82) * .002; wy = fbm(20, 4, 83) * .005 + fbm(90, 2, 84) * .002
    ID, LX, LY, D, info = blocs(T, R, .012, lambda k: float(np.random.default_rng(500 + k).uniform(.008, .022)), wx, wy); K = len(info); I = np.maximum(ID, 0)
    # l'intérieur des neuf carreaux de la vraie photo, sans leurs joints
    q = Photo('large_floor_tiles_02', 1.8, d, relief=1.); g = Photo('rock_05', 2.0, d, relief=.35, lisse=.05); s = Photo('smooth_concrete_floor', 1.9, d, relief=.5, lisse=.08)
    C, H, Ru = pioche([g, s], ID, LX, LY, r); W = q.M / 3; tq = r.integers(0, 9, K); ox, oy = r.uniform(-1, 1, K), r.uniform(-1, 1, K); mi, mj = r.integers(0, 2, K) * 2 - 1, r.integers(0, 2, K) * 2 - 1
    DX, DY = q_joint(q, W); L_, H_ = np.array([i[0] for i in info], F), np.array([i[1] for i in info], F); tr4 = r.integers(0, 2, K)
    def carreau(a): # une vraie dalle de la photo, étirée à la taille du bloc
        u, v = LX / L_[I] * mi[I], LY / H_[I] * mj[I]; u, v = np.where(tr4[I] > 0, v, u), np.where(tr4[I] > 0, u, v); return lire(a, u * W * .93 + (tq[I] % 3 + .5) * W + DX, v * W * .93 + (tq[I] // 3 + .5) * W + DY)
    Q = carreau(q.c / q.m); hq = carreau(q.h - tr(q.h, .1 * d)); rq = carreau(q.r); C = teinte(Q, .5, 1.1) * teinte(C, .3, .45)
    t = r.uniform(.68, 1.35, K); ch = r.uniform(0, 1, K); base = np.stack([mix(np.array([.032, .031, .030], F), np.array([.040, .031, .022], F), F(z)) for z in ch]) * t[:, None]
    f = r.normal(0, .007, (K, 2)); sail = r.uniform(-.0025, .003, K); hb = .010 * (1 - np.exp(-np.maximum(D, 0) / .007)) + sail[I] + f[I, 0] * LX + f[I, 1] * LY + H + hq
    ms = Photo('coast_sand_01', 1.0, d, relief=.6, lisse=.04); mh = ms.g(ms.h) + .001; mc = ms.g(ms.ton((.024, .020, .015), .3)); a = ss(-.002, .001, D + fbm(130, 2, 85) * .0012); h = mh * (1 - a) + hb * a; c = mix(mc, base[I] * C, a) * creux(h, T, .010, 1.)[..., None]
    fl = ss(.60, .78, n01(fbm(3, 6, 86) - tr(h, .02 * d) * 26)); h = h * (1 - .88 * fl) + fl * .004; c = c * (1 - .42 * fl)[..., None]
    save('dalles', c, h, .62 + .25 * (rq - .5) + .12 * (1 - a) - .50 * fl, T, 1.0)
def q_joint(q, W): # où passent les joints clairs de la photo, en pixels
    w = int(W); l = np.maximum(tr(q.l, 1) - tr(q.l, 12), 0); gx, gy = l.mean(0), l.mean(1); f = lambda g: int(np.argmax([sum(g[(np.rint(np.arange(3) * W + i).astype(int) + z) % q.M].sum() for z in (-1, 0, 1)) for i in range(w)])); return f(gx), f(gy)
def bois(T=1.5):
    d = dens(T); p = Photo('Wood027', T / 1, d, relief=1.); v = Photo('Wood048', T / 1, d); w = Photo('walnut_veneer', T, d, tour=1); q = Photo('Rock020', T, d)
    c = p.ton(ALB['bois'], .75, 1.25) * (v.l ** .28 * w.l ** .5)[..., None]; g = n01(fbm(3, 6, 91, 2)); c = c * (.80 + .40 * g)[..., None]; us = ss(.72, .95, n01(tr(q.l, 2) + fbm(6, 5, 92, 3) * .9)); c = mix(c, c * np.array([1.35, 1.25, 1.15], F), us * .55)
    h = (tr(p.l, .7) - 1) * .00032 + (v.l - 1) * .00022 - ss(.5, 1, us) * .0001; save('bois', c, h, .40 - .10 * (p.l - 1) + .20 * us + .05 * (1 - g), T, 1.)

def lames(nom, bandes, d, relief): # découpe une photo de planches en bandes : rend [(couleur relative, hauteur)…], fil horizontal
    p = Photo(nom, 1, d, tour=0); return p
def planches(T=2.0):
    d = dens(T); r = np.random.default_rng(61); e = T / N; hs = coupe(T, 9, .85, 1.2, r); R = []
    for h in hs: a = r.uniform(.7, 1.3); R.append((h, r.uniform(0, T), [a, T - a]))
    wy = fbm(3, 5, 101, 9) * .0035 + fbm(40, 3, 102, 12) * .0012; wx = fbm(60, 3, 103) * .0012
    ID, LX, LY, D, info = blocs(T, R, .0045, .004, wx, wy); K = len(info); I = np.maximum(ID, 0); H_ = np.array([i[1] for i in info], F)
    A = np.asarray(Image.open(PHOTOS + 'brown_planks_04_c.jpg').convert('RGB')).astype(F) / 255; A = lin(A); n = A.shape[0]; l = lum(A); g = tr(l, 1).mean(1); g = g / tr(np.tile(g, (8, 1)).T.repeat(1, 1), 60).mean(1) if 0 else g
    y0 = [i for i in range(n) if g[i] == g[np.arange(i - 60, i + 61) % n].min() and g[i] < np.median(g) * .62]; B = [(y0[i], (y0[(i + 1) % len(y0)] - y0[i]) % n) for i in range(len(y0))]; B = [b for b in B if b[1] > 200]
    G = lin(np.rot90(np.asarray(Image.open(PHOTOS + 'WoodFloor041_c.jpg').convert('RGB'))).astype(F) / 255); lg = lum(G)
    C = np.zeros((N, N, 3), F); H = np.zeros((N, N), F); src = []
    for k in range(K):
        m = ID == k
        if not m.any(): continue
        if r.random() < .62: # bardage scié, sans l'ombre du recouvrement
            y, w = B[r.integers(len(B))]; S, a, b, ec = A, y + w * .10, y + w * .90, .8 * w / (H_[k] / e); gr = 1.
        else: j = r.integers(16); S, a, b, ec = G, j * 128 + 4, j * 128 + 124, 120 / (H_[k] / e); gr = .8
        ec = max(ec, .55); u = LX[m] / e * ec * (1 if r.random() < .5 else -1) + r.uniform(0, n); v = (a + b) / 2 + LY[m] / H_[k] * (b - a) * (1 if r.random() < .5 else -1); c = lire(S, u, v); mo = c.mean(0); C[m] = c / mo; q = lum(c) / lum(mo[None])[0]; H[m] = (q - 1) * .0011 * gr
    C = teinte(C, .55, .95); t = r.uniform(.62, 1.35, K); ch = r.uniform(0, 1, K); base = np.stack([mix(np.array([.062, .034, .016], F), np.array([.056, .042, .030], F), F(z)) for z in ch]) * t[:, None]; f = r.normal(0, .010, (K, 2)); sail = r.uniform(-.0012, .0014, K)
    a = ss(-.0012, .0008, D); hb = .004 * (1 - np.exp(-np.maximum(D, 0) / .0035)) + sail[I] + f[I, 1] * LY + H; h = -.004 * (1 - a) + hb * a; c = base[I] * C * (.10 + .90 * a)[..., None]
    s = n01(fbm(3, 7, 104, 2)); c = c * (1 - .30 * ss(.55, .95, s))[..., None]; cl = clous(info, R, T, e, r); c = mix(c, np.array([.012, .009, .007], F), cl[0]); c = c * (1 - .45 * cl[1])[..., None]; h = h + cl[0] * .0004
    save('planches', c * creux(h, T, .006, .9)[..., None], h, .74 + .10 * (1 - a) - .10 * (H / .0011) + .06 * s, T, 1.)
def brut(T=2.0, n=8): # longues planches brutes de sciage, sans bout : une planche par bande de T/n, pour caisses, bardages, poutres
    e = T / N; H0 = N // n; r = np.random.default_rng(64); A = lin(np.asarray(Image.open(PHOTOS + 'brown_planks_04_c.jpg').convert('RGB')).astype(F) / 255); G = lin(np.rot90(np.asarray(Image.open(PHOTOS + 'WoodFloor041_c.jpg').convert('RGB'))).astype(F) / 255)
    l = tr(lum(A), 1).mean(1); M_ = A.shape[0]; y0 = [i for i in range(M_) if l[i] == l[np.arange(i - 60, i + 61) % M_].min() and l[i] < np.median(l) * .62]; S = []
    for i in range(len(y0)):
        w = (y0[(i + 1) % len(y0)] - y0[i]) % M_
        if w > 200: S.append((A, (y0[i] + w * .10) % M_, w * .80, 1.0, 'scié'))
    for j in range(16): S.append((G, j * 128 + 5, 118, .62, 'pin'))
    def libre(q): # plus long morceau sans bout de planche
        a, y, w, *_ = q; b = a[np.arange(int(y), int(y + w)) % a.shape[0]]; c = np.median(lum(b), 0); m = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(c, 20, 'wrap'), 41), 1); x = np.where(c < m * .52)[0]
        if not len(x): return 0, a.shape[1]
        d = np.diff(np.r_[x, x[0] + a.shape[1]]); i = d.argmax(); return int(x[i] + 6), int(d[i] - 12)
    S = [(*q, *libre(q)) for q in S]; print([(q[4], q[6]) for q in S]); sc = [q for q in S if q[4] == 'scié' and q[6] > 1500]; pi = [q for q in S if q[4] == 'pin' and q[6] > 900]; r.shuffle(pi); ch_ = [sc[0], pi[0], pi[1], sc[1 % len(sc)], pi[2], pi[3 % len(pi)], sc[2 % len(sc)], pi[4 % len(pi)]][:n]
    C = np.zeros((N, N, 3), F); H = np.zeros((N, N), F); wy = fbm(3, 5, 101, 8) * .003 + fbm(40, 3, 102, 12) * .001; Yy = (XY[1] + .5) * e + wy; k = np.floor(Yy / (T / n)).astype(int) % n; ly = np.mod(Yy, T / n) / (T / n); D = np.minimum(ly, 1 - ly) * (T / n) - .0028
    for i, (a, y, w, ec, typ, x0, L) in enumerate(ch_):
        m = k == i; ov = 190.; ec = min(1.15, (L - ov - 4) / N) if typ == 'scié' else min(1.0, (L - ov - 4) / N); X = XY[0][m] * ec; per = N * ec; v = y + w * np.clip(ly[m], .01, .99); c1 = lire(a, x0 + X, v); c2 = lire(a, x0 + X + per, v); t = ss(0, ov, X)[:, None]; c = c2 * (1 - t) + c1 * t; mo = c.mean(0); C[m] = c / mo; q = lum(c) / lum(mo[None])[0]; H[m] = (q - 1) * (.0012 if typ == 'scié' else .0009)
    C = teinte(C, .50, .95); to = np.array([.94, 1.12, .80, 1.18, .98, .86, 1.10, 1.02], F)[:n]; vi = r.uniform(0, 1, n); base = np.stack([mix(np.array([.072, .045, .025], F), np.array([.063, .051, .038], F), F(z)) for z in vi]) * to[:, None]; a = ss(-.0014, .0008, D); s = n01(fbm(3, 7, 104, 2)); sa = Photo('Rock020', 1.6, 1 / e); sal = ss(1.15, 1.8, sa.g(sa.l))
    c = base[k] * C * (.08 + .92 * a)[..., None]; c = c * (1 - .34 * ss(.5, .95, s))[..., None]; c = c * (1 - .22 * sal)[..., None]; bo = np.exp(-np.maximum(D, 0) / .012); c = c * (1 - .28 * bo)[..., None]; h = -.004 * (1 - a) + a * (.0035 * (1 - np.exp(-np.maximum(D, 0) / .004)) + H)
    save('brut', c * creux(h, T, .006, .9)[..., None], h, .82 + .06 * (1 - a) - .06 * (H / .0011) + .05 * s, T, 1.05)
def clous(info, R, T, e, r): # têtes de clous au bout des planches et leur coulure de rouille
    A = np.zeros((N, N), F); B = np.zeros((N, N), F); y = 0
    for h, dec, L in R:
        x = dec
        for l in L:
            for xx in (x + .035, x + l - .035):
                for yy in (y + h * .24, y + h * .76):
                    px, py = xx + r.normal(0, .004), yy + r.normal(0, .004); i, j = int(px / e), int(py / e); n = 26; J, Q = np.arange(j - n, j + n), np.arange(i - n, i + n); ix = np.ix_(J % N, Q % N); X, Y = Q[None] * e - px, J[:, None] * e - py; q = np.hypot(X, Y); A[ix] = np.maximum(A[ix], ss(.0040, .0030, q)); B[ix] = np.maximum(B[ix], np.exp(-(np.hypot(X, Y * .5) / .008) ** 2) * r.uniform(.4, 1))
            x += l
        y += h
    return A, B

def parquet(m=3, w=.09, n=5): # bâtons rompus
    T = n * 2 ** .5 * w * m; e = T / N; r = np.random.default_rng(71); X, Y = (XY[0] + .5) * e, (XY[1] + .5) * e; a, b = (X + Y) / 2 ** .5 / w, (Y - X) / 2 ** .5 / w; i, j = np.floor(a), np.floor(b); fa, fb = a - i, b - j; q = np.mod(i - j, 2 * n); hz = q < n
    al = np.where(hz, q + fa, 2 * n - 1 - q + fb); tv = np.where(hz, fb, fa); ca = np.where(hz, i - q + n / 2, i + .5); cb = np.where(hz, j + .5, j - (2 * n - 1 - q) + n / 2); cx, cy = np.mod((ca - cb) / 2 ** .5 * w, T), np.mod((ca + cb) / 2 ** .5 * w, T); cx, cy = np.rint(cx / (w / 2 ** .5 / 2)).astype(np.int64), np.rint(cy / (w / 2 ** .5 / 2)).astype(np.int64); M = int(round(T / (w / 2 ** .5 / 2))); u, ID = np.unique((cx % M) * 4096 + cy % M, return_inverse=True); ID = ID.reshape(N, N); K = len(u); print('lames', K)
    G = lin(np.rot90(np.asarray(Image.open(PHOTOS + 'WoodFloor041_c.jpg').convert('RGB'))).astype(F) / 255); s = Photo('Wood048', 1.2, 1 / e); st = r.integers(0, 16, K); of = r.uniform(0, 2048, K); mi = r.integers(0, 2, K) * 2 - 1; W = w / e
    ga = lire(G, al * W * 1.3 * mi[ID] + of[ID], st[ID] * 128 + 5 + 118 * tv); L = lum(ga); mo = np.bincount(ID.ravel(), L.ravel()) / np.bincount(ID.ravel()); moc = np.stack([np.bincount(ID.ravel(), ga[..., k].ravel()) / np.bincount(ID.ravel()) for k in range(3)], -1); C = teinte((ga / moc[ID]).astype(F), .4, .62); g = L / mo[ID]
    sl = lire(s.l, al * W * mi[ID] + of[ID] * 3, tv * W + st[ID] * 77); C = C * (sl ** .5)[..., None]; t = r.uniform(.62, 1.42, K); ch = r.uniform(0, 1, K); base = np.stack([mix(np.array([.085, .036, .013], F), np.array([.070, .038, .020], F), F(z)) for z in ch]) * t[:, None]
    D = (np.minimum(np.minimum(tv, 1 - tv), np.minimum(al, n - al)) * w + fbm(80, 3, 111) * .0006).astype(F); j_ = ss(.0014, .0004, D); f = r.normal(0, .006, (K, 2)); h = .0011 * (1 - np.exp(-np.maximum(D, 0) / .0016)) + r.uniform(-.0004, .0004, K)[ID] + ((tv - .5) * w * f[ID, 0] + (al - n / 2) * w * f[ID, 1] * .4) + (g - 1) * .00022
    s = n01(fbm(3, 7, 112)); us = ss(.45, .9, s); c = base[ID] * C; c = mix(c, c * np.array([.72, .74, .78], F), us); c = c * (1 - .80 * j_)[..., None]; ray = Photo('Rock020', 1.3, 1 / e); us2 = ss(1.25, 1.9, ray.g(ray.l))
    save('parquet', c, h.astype(F), .36 + .30 * us + .10 * (1 - g) + .25 * j_ + .10 * us2, T, 1.); print('   ts', round(T, 3))

def calcaire(T=1.5): # pierre taillée laissée dehors : grain, trous de ver, coulures noires, lichens
    d = dens(T); p = Photo('plaster_grey_04', T / 2, d, relief=.9); w = Photo('Concrete034', T, d, relief=.7); s = Photo('sandstone_cracks', T / 3, d, relief=.45, lisse=.02)
    l = p.g(p.l) * w.g(w.l) ** .9 * s.g(s.l) ** .30; l = l / l.mean(); c = np.array([.200, .182, .142], F) * mix(np.ones(3, F), p.g(p.c) / p.m, .4 * np.ones((N, N), F)) * (l ** 1.05)[..., None]; h = p.g(p.h) + w.g(w.h) + s.g(s.h) * .5
    tr_ = ss(.62, .82, n01(fbm(170, 3, 41)) * .55 + n01(fbm(5, 4, 42)) * .45); h = h - tr_ * .0011; c = c * (1 - .34 * tr_)[..., None]
    co = ss(.46, .80, n01(fbm(9, 5, 43, fy=2)) * .6 + n01(fbm(3, 5, 44)) * .4); c = mix(c, c * np.array([.40, .42, .40], F), co * .75)
    r = np.random.default_rng(6); li = np.zeros((N, N), F); q = np.zeros((N, N), np.int32); bruit = fbm(60, 4, 45) * .5
    for i in range(150):
        x, y, R = r.random() * N, r.random() * N, (.006 + .030 * r.random() ** 2.2) * d; k = int(R * 1.5) + 2; I = np.arange(int(y) - k, int(y) + k + 1) % N; J = np.arange(int(x) - k, int(x) + k + 1) % N; ix = np.ix_(I, J); g = np.hypot(np.arange(-k, k + 1)[None], np.arange(-k, k + 1)[:, None]) / R + bruit[ix]; a = ss(1., .86, g) * (.55 + .45 * ss(.2, .9, g)); m = a > li[ix]; li[ix] = np.maximum(li[ix], a); q[ix] = np.where(m, i % 5, q[ix])
    li = li * ss(.35, .6, n01(fbm(3, 4, 46))) * (.72 + .5 * fbm(200, 2, 47)); C = np.array([[.27, .27, .22], [.24, .25, .17], [.30, .29, .25], [.30, .215, .055], [.20, .22, .15]], F)[q]; c = mix(c, C * (l ** .6)[..., None], np.clip(li, 0, 1) * .62); h = h + li * .0005
    save('calcaire', c * creux(h, T, .008, .8)[..., None], h, .90 - .06 * co, T, 1.05)
def platre(T=3.0):
    d = dens(T); p = Photo('plaster_grey_04', T / 1, d, relief=1.); w = Photo('white_plaster_02', T / 2, d, relief=.6); s = Photo('sandstone_cracks', T / 2, d, relief=1.); q = Photo('smooth_concrete_floor', T, d)
    l = p.l * w.g(w.l) ** .6; l = l / l.mean(); c = np.array(ALB['platre'], F) * mix(np.ones(3, F), p.c / p.m, .35 * np.ones((N, N), F)) * (l ** .9)[..., None]
    t = n01(fbm(2, 7, 121) + (tr(q.l, 3) - 1) * .5); au = ss(.60, .74, t) * (1 - .55 * ss(.76, .95, t)); c = c * mix(np.ones(3, F), np.array([.62, .50, .34], F), .75 * au); f = ss(1.9, .8, tr(s.g(s.l), 1)) * 0
    h = p.h + w.g(w.h); cr = fissures(T, 31, .0022); c = c * (1 - .62 * cr)[..., None]; h = h - cr * .002; save('platre', c * creux(h, T, .02, .6)[..., None], h, .88 - .1 * au, T, 1.)
def fissures(T, seed, larg, n=5): # fines lézardes qui se ramifient : bord de grandes cellules déformées
    r = np.random.default_rng(seed); e = T / N; k = N // 2; g = np.arange(k, dtype=F) * 2 * e; X, Y = np.meshgrid(g, g); X = X + taille(fbm(5, 7, seed + 1, n=N), k) * .22; Y = Y + taille(fbm(5, 7, seed + 2, n=N), k) * .22; d1 = np.full((k, k), 9, F); d2 = d1.copy()
    for px, py in r.random((n, 2)) * T: ex = np.abs(X % T - px); ex = np.minimum(ex, T - ex); ey = np.abs(Y % T - py); ey = np.minimum(ey, T - ey); q = np.hypot(ex, ey); d2 = np.minimum(d2, np.maximum(d1, q)); d1 = np.minimum(d1, q)
    q = taille(d2 - d1, N); m = ss(.42, .68, n01(fbm(3, 5, seed + 3))); return ss(larg * 1.6, larg * .3, np.maximum(q, 0) + (1 - m) * larg * 2)

def cellules(m, seed, T=1., tx=0, ty=0): # éclats anguleux : distance au bord et numéro, m cellules
    r = np.random.default_rng(seed); k = N // 2; q = max(3, int(m ** .5)); g = np.arange(k, dtype=F) / k; X, Y = np.meshgrid(g, g)
    if np.ndim(tx): X = X + tx[::2, ::2]; Y = Y + ty[::2, ::2]
    X = (X % 1) * q; Y = (Y % 1) * q; P = r.random((q, q, 2)).astype(F); i, j = X.astype(np.int32) % q, Y.astype(np.int32) % q; fx, fy = X - np.floor(X), Y - np.floor(Y); d1 = np.full((k, k), 9, F); d2 = d1.copy(); idn = np.zeros((k, k), np.int32)
    for b in (-1, 0, 1):
        for c in (-1, 0, 1): u, v = (i + c) % q, (j + b) % q; p = P[v, u]; e = np.hypot(p[..., 0] + c - fx, p[..., 1] + b - fy); w = e < d1; d2 = np.minimum(d2, np.where(w, d1, e)); idn[w] = (v * q + u)[w]; d1 = np.minimum(d1, e)
    return taille((d2 - d1) / q, N), np.repeat(np.repeat(idn, 2, 0), 2, 1), q * q
def enduit(T=3.2): # peinture d'internat qui s'écaille : deux couches de peinture, puis le plâtre
    d = dens(T); p = Photo('PaintedPlaster004', T / 2, d, relief=1.); w = Photo('plaster_grey_04', T / 2, d, relief=1.); q = Photo('white_plaster_02', T / 3, d, relief=.6)
    s = p.g(p.c); mx, mn = s.max(-1), s.min(-1); us = n01(tr(mn / (mx + 1e-4), .7)); L = p.g(p.l); wx, wy = fbm(24, 4, 136) * .012, fbm(24, 4, 137) * .012; r = np.random.default_rng(138)
    z = n01(fbm(3, 8, 131, g=.58)); D, I, K = cellules(900, 139, tx=wx, ty=wy); D2, I2, K2 = cellules(6400, 140, tx=wx * .5, ty=wy * .5); t = z + r.normal(0, .045, K)[I].astype(F) + r.normal(0, .035, K2)[I2].astype(F)
    t = tr(t, .9); a1 = ss(.780, .792, t); a2 = ss(.845, .857, t + r.normal(0, .02, K2)[I2].astype(F) * .5)
    cp = mix(np.array([.150, .205, .185], F), np.array([.215, .245, .215], F), us * .75) * (L ** 1.1)[..., None] * (.86 + .28 * n01(fbm(2, 6, 133)))[..., None]; c1 = np.array([.30, .27, .19], F) * (q.g(q.l) ** .5 * L ** .5)[..., None]; cm = w.g(w.ton((.205, .185, .150), .4, 1.1)) * (q.g(q.l) ** .6)[..., None]
    c = mix(mix(cp, c1, a1), cm, a2); co = n01(fbm(30, 5, 134, 2)); ta = n01(fbm(2, 6, 135)); c = c * (1 - .16 * ss(.5, .95, co) * ss(.3, .8, ta) - .22 * ss(.55, .98, ta))[..., None]; c = mix(c, c * np.array([1.02, .90, .66], F), .7 * ss(.55, .95, ta))
    cr = fissures(T, 41, .0018, 7); c = c * (1 - .55 * cr)[..., None]; b1 = ss(.0, .5, tr(a1, 1.6)) * (1 - a1); c = c * (1 + .16 * b1)[..., None]
    h = w.g(w.h) * .7 + p.g(p.h) * .5 - a1 * .0008 - a2 * .0010 + b1 * .0007 - cr * .0016; save('enduit', c * creux(h, T, .006, 1.)[..., None], h, .46 + .16 * a1 + .24 * a2 + .14 * ss(.5, 1, ta), T, 1.)

def roche(T=3.6):
    d = dens(T); p = Photo('rock_face_03', T, d, relief=1.35); q = Photo('rock_05', T / 2, d, relief=.7, lisse=.15); g = q.g(q.l); l = p.l ** 1.05 * g ** .55; c = p.ton(ALB['roche'], .45, 1.05) * (g ** .55)[..., None]
    u = n01(fbm(3, 6, 141) - p.h * 6); mo = ss(.62, .9, u); c = c * (1 - .38 * mo)[..., None]; h = p.h + q.g(q.h); save('roche', c * creux(h, T, .05, .8)[..., None] * creux(h, T, .012, .6)[..., None], h, .80 - .46 * mo, T, 1.)
def gravier(T=2.2):
    d = dens(T); p = Photo('rocky_trail', T, d, relief=1.1); s = n01(fbm(3, 6, 151)); c = p.ton(ALB['gravier'], .5, 1.1); bo = ss(.62, .9, s); save('gravier', c * (1 - .35 * bo)[..., None] * creux(p.h, T, .010, .9)[..., None], p.h, .86 - .34 * bo, T, 1.)
def sol(T=3.4):
    d = dens(T); p = Photo('forrest_ground_03', T / 1, d, relief=.9); q = Photo('brown_mud_leaves_01', T / 1, d, relief=1.); g = Photo('rocky_trail', T / 2, d, relief=1.); s = n01(fbm(3, 7, 161)); a = ss(.46, .62, s); b = ss(.70, .82, n01(fbm(4, 7, 162)))
    c = mix(p.ton(ALB['sol'], .6, 1.15), q.ton((.030, .026, .012), .55, 1.1), a); c = mix(c, g.g(g.ton((.040, .032, .022), .5, 1.1)), b * .8); h = p.h * (1 - a) + q.h * a; h = h * (1 - b * .8) + g.g(g.h) * b * .8 + fbm(4, 5, 163) * .012; save('sol', c * creux(h, T, .012, .9)[..., None], h, .90 - .12 * a, T, 1.)
def ecorce(T=1.3):
    d = dens(T); p = Photo('bark_brown_02', T, d, relief=1.15); c = p.ton(ALB['ecorce'], .5, 1.1); save('ecorce', c * creux(p.h, T, .015, .6)[..., None], p.h, .92, T, 1.)

def fer(T=1.6): # fonte et tôle anciennes : patine sombre, rouille par plaques, coulures
    d = dens(T); p = Photo('Rock020', T / 2, d, relief=.5, lisse=.04); m = Photo('Metal041A', T / 2, d); u = Photo('smooth_concrete_floor', T / 2, d, relief=.7, lisse=.05); g = Photo('rock_05', T / 2, d, relief=.5, lisse=.03); w = Photo('Concrete034', T, d) if 0 else Photo('white_plaster_02', T / 2, d)
    lp, lu, lg, lw = p.g(p.l), u.g(u.l, y=300), g.g(g.l), w.g(w.l); z = n01(fbm(4, 8, 171, g=.6)); t = z + .20 * (tr(lg, 1) - 1) + .22 * (tr(lp, 1.5) - 1) + .10 * (lw - 1)
    ru = ss(.52, .86, t + .10 * fbm(60, 4, 175)); pr = ss(.70, .95, t + .12 * fbm(34, 5, 176)); pi = ss(1.42, 1.9, tr(lg, .8)) * ss(.30, .55, z) # rouille diffuse, rouille profonde, piqûres
    c = np.array([.046, .043, .041], F) * (lp ** .55 * lw ** .5 * m.g(m.l) ** .8)[..., None] * (.80 + .40 * n01(fbm(3, 5, 172)))[..., None]
    r1 = mix(np.array([.080, .040, .022], F), np.array([.128, .054, .022], F), n01(lu)) * (lg ** .5)[..., None]; r2 = mix(np.array([.040, .019, .012], F), np.array([.105, .040, .017], F), n01(lg)) * (lu ** .5)[..., None]
    c = mix(c, r1, .82 * ru); c = mix(c, r2, .85 * pr); c = mix(c, np.array([.070, .030, .015], F), .8 * pi * (1 - ru)); co = n01(fbm(44, 5, 173, 2)); c = mix(c, np.array([.085, .040, .022], F), .30 * ss(.55, .95, co) * ss(.35, .75, z) * (1 - ru))
    ec = ss(0, .5, tr(pr, 2)) * (1 - pr); h = p.g(p.h) * .35 + u.g(u.h, y=300) * .5 * ru + g.g(g.h) * .8 * ru - pr * .0007 + ec * .00045 - pi * .0003 + fbm(5, 4, 174) * .0010
    save('fer', c * creux(h, T, .006, .9)[..., None], h, .40 + .14 * (1 - lw).clip(-1, 1) + .40 * ru + .1 * pr + .2 * pi, T, 1., 'l')
def laiton(T=.9): # laiton patiné, brillant là où les mains passent
    d = dens(T); p = Photo('Metal035', T / 1, d); m = Photo('Metal041A', T / 1, d); g = Photo('Concrete028', T / 1, d); q = Photo('Rock020', T / 1, d); z = n01(fbm(4, 7, 181, g=.58) + .10 * (tr(q.l, 2) - 1)); t = ss(.48, .95, z); n = ss(1.35, 1.9, tr(q.l, .8)) * .6
    c = p.ton((.40, .235, .070), .5, 1.6) * (m.l ** 1.2)[..., None]; c = mix(c, np.array([.120, .078, .036], F) * (g.l ** .7)[..., None], .80 * t); c = mix(c, np.array([.055, .048, .032], F), .6 * n); h = (p.l - 1) * .0003 + m.h * .5 - t * .00004 + fbm(5, 4, 182) * .0006
    save('laiton', c, h, .26 + .34 * t + .25 * n - .5 * (m.l - 1), T, 1.)

def damier(T=2.4, n=6): # marbre blanc et noir, usé par les pas
    d = dens(T); r = np.random.default_rng(83); w = T / n; ID, LX, LY, D, info = blocs(T, [(w, 0, [w] * n)] * n, .0030, .003, fbm(80, 3, 191) * .0007, fbm(80, 3, 192) * .0007); K = n * n; I = np.maximum(ID, 0); no = ((I % n + I // n) % 2).astype(bool)
    p = Photo('Marble012', 1.3, d); g = Photo('smooth_concrete_floor', 1.5, d); q = Photo('Rock020', 1.2, d); C, H, Ru = pioche([p], ID, LX, LY, r); l = (C @ np.array([.2126, .7152, .0722], F)); t = r.uniform(.82, 1.14, K)[I]; b = mix(np.array([.300, .262, .205], F), np.array([.262, .240, .205], F), r.uniform(0, 1, K)[I]) * (t * l ** 1.15)[..., None]
    v = ss(.92, .52, l) ; k = (np.array([.0135, .0130, .0125], F) * (r.uniform(.8, 1.5, K)[I])[..., None]) + np.array([.115, .105, .090], F) * (v ** 1.6 * .8)[..., None]; c = np.where(no[..., None], k, b)
    s = n01(fbm(3, 8, 193) + .35 * (tr(g.g(g.l), 2) - 1)); sa = ss(.42, .92, s); c = mix(c, np.array([.062, .046, .030], F) * (g.g(g.l) ** .6)[..., None], .50 * sa); a = ss(-.0004, .0008, D); ec = ss(.016, .0, D + .012 * n01(fbm(26, 5, 194)) + .020 * ss(.75, .35, n01(fbm(9, 6, 195)))) ; ec = np.where(D > .03, 0, ec * ss(.35, .7, n01(fbm(5, 5, 196)))); c = mix(c, np.array([.085, .070, .050], F) * (q.g(q.l) ** .5)[..., None], .6 * ec)
    c = mix(np.array([.030, .023, .016], F), c, a); cr = fissures(T, 71, .0014, 4); c = c * (1 - .7 * cr)[..., None]; f = r.normal(0, .0022, (K, 2)); h = a * (.0016 + r.uniform(-.0005, .0005, K)[I]) + f[I, 0] * LX + f[I, 1] * LY - ec * .0012 - cr * .0012 + (q.g(q.l) - 1) * .00006
    save('damier', c, h, .15 + .40 * sa + .35 * (1 - a) + .40 * ec + .06 * np.clip(q.g(q.l) - 1, 0, 1), T, 1.)
def faience(T=2.2, n=16, m=8): # carreaux métro ivoire, émail craquelé, joints noircis
    d = dens(T); r = np.random.default_rng(84); R = [(T / n, (j % 2) * T / m / 2, [T / m] * m) for j in range(n)]; ID, LX, LY, D, info = blocs(T, R, .0032, .003, fbm(70, 3, 201) * .0005, fbm(70, 3, 202) * .0005); K = n * m; I = np.maximum(ID, 0)
    p = Photo('Tiles132A', 1.0, d); g = Photo('smooth_concrete_floor', 1.1, d); w = Photo('white_plaster_02', .9, d); q = Photo('Rock020', 1.1, d); lo = n01(fbm(9, 4, 203)); t = r.uniform(.84, 1.12, K); c = mix(np.array([.36, .345, .275], F), np.array([.33, .30, .215], F), r.uniform(0, 1, K)[I]) * (t[I] * (.94 + .12 * lo))[..., None]
    D1, _, _ = cellules(18000, 204, tx=fbm(60, 3, 205) * .003, ty=fbm(60, 3, 206) * .003); cq = ss(.0007, .0002, D1) * ss(.35, .8, n01(fbm(5, 5, 207)) * .7 + r.uniform(0, .6, K)[I]); c = c * (1 - .30 * cq)[..., None]
    s = n01(fbm(3, 8, 208) + .3 * (tr(g.g(g.l), 2) - 1)); b = ss(.020, .001, D) * .5; sa = ss(.55, .98, s) ; c = mix(c, np.array([.090, .066, .036], F) * (g.g(g.l) ** .6)[..., None], np.clip(.62 * sa + b * ss(.3, .8, s), 0, .9)); co = n01(fbm(38, 5, 209, 2)); c = c * (1 - .22 * ss(.6, .95, co) * ss(.4, .8, s))[..., None]
    a = ss(-.0003, .0007, D); mk = r.random(K)[I] > .985; ej = ss(.0, .0012, .010 - D - .014 * n01(fbm(22, 5, 210))) * (r.random(K)[I] > .84); mk = np.maximum(mk * 1., ej); pl = w.g(w.ton((.17, .145, .105), .4)); c = mix(c, pl * .8, mk); c = mix(np.array([.052, .042, .030], F) * (q.g(q.l) ** .4)[..., None], c, a)
    bo = 1 - np.exp(-np.maximum(D, 0) / .0032); f = r.normal(0, .008, (K, 2)); h = a * .0022 * bo + (f[I, 0] * LX + f[I, 1] * LY) * a + (lo - .5) * .0010 * a - mk * .0022 + w.g(w.h) * .4 * mk; save('faience', c, h, .10 + .42 * sa + .55 * (1 - a) + .6 * mk + .05 * cq, T, 1.)
def ardoise(T=2.4, n=14, m=9): # toit d'ardoises, bords ébréchés
    d = dens(T); r = np.random.default_rng(85); R = []
    for j in range(n): L = r.uniform(.86, 1.14, m); R.append((T / n, (j % 2) * T / m / 2 + r.uniform(-.01, .01), list(L / L.sum() * T)))
    ID, LX, LY, D, info = blocs(T, R, .004, .006, fbm(26, 4, 211) * .004 + fbm(90, 2, 212) * .0015, fbm(26, 4, 213) * .006 + fbm(90, 2, 214) * .0022); K = len(info); I = np.maximum(ID, 0); q = Photo('large_floor_tiles_02', 2.4, d); g = Photo('rock_face_03', 2.6, d, relief=.35, lisse=.05); C, H, Ru = pioche([g], ID, LX, LY, r); C = teinte(C, .3, .8)
    t = r.uniform(.60, 1.45, K); b = mix(np.array([.022, .026, .034], F), np.array([.026, .025, .025], F), r.uniform(0, 1, K)[I]) * t[I][..., None]; h_ = T / n; y = LY / h_ + .5; f = r.normal(0, .012, (K, 2)); a = ss(-.001, .001, D); h = a * (.0030 + y * .0075 + f[I, 0] * LX + H) ; mo = ss(.62, .85, n01(fbm(6, 7, 215))) * ss(.45, 1., y + .3 * n01(fbm(20, 4, 216)))
    c = b * C * (.42 + .58 * ss(.0, .30, y))[..., None] * (.15 + .85 * a)[..., None]; c = mix(c, np.array([.030, .032, .014], F), .55 * mo); save('ardoise', c * creux(h, T, .012, .8)[..., None], h, .55 + .10 * (t[I] - 1) + .25 * mo, T, 1.)
def lin_(T=1.6): # drap ancien : vraie trame, plis d'armoire et froissé
    d = dens(T); p = Photo('rough_linen', T / 6, d, relief=1.); f = 0; r = np.random.default_rng(86)
    for i, (k, a) in enumerate(((3, .010), (5, .006), (9, .0032), (17, .0014))): z = tord(fbm(k, 4, 221 + i), fbm(4, 4, 231 + i) * 90, fbm(4, 4, 241 + i) * 90); f = f + a * (1 - np.abs(z) * 2.4)
    f = tr(f, 5); l = p.g(p.l); v = n01(fbm(3, 6, 251)); c = np.array(ALB['lin'], F) * (l ** 1.2)[..., None] * (.84 + .30 * v)[..., None]; c = mix(c, c * np.array([.86, .72, .50], F), .55 * ss(.62, .95, n01(fbm(4, 7, 252)))); h = f + p.g(p.h) * .8; save('lin', c * creux(f, T, .03, .8)[..., None], h, .92, T, 1.)
def velours(T=1.4): # rideau de velours : plis verticaux irréguliers, poil couché
    d = dens(T); p = Photo('velour_velvet', T / 3, d, relief=.8); x = XY[0] / N; g = 0; r = np.random.default_rng(87); dx = fbm(3, 4, 261, 1) * .030 + fbm(7, 3, 262, 2) * .010; u = x + dx
    for k, a in ((5, 1.), (8, .55), (13, .32), (21, .14)): g = g + a * np.cos(2 * np.pi * (k * u + r.random()))
    g = n01(g); f = tr((g ** .8).astype(F), 3); l = p.g(p.l); us = n01(fbm(4, 6, 263, 2)); c = mix(np.array([.052, .005, .006], F), np.array([.150, .019, .017], F), f * .85 + .15 * us) * (l ** 1.1)[..., None]; c = c * (.80 + .4 * us)[..., None]; c = mix(c, c * np.array([1.0, 1.5, 1.3], F), .4 * ss(.7, .98, f) * us); h = f * .026 + p.g(p.h) * .8; save('velours', c, h, .88 + .08 * (1 - f), T, 1.)

def _papier(nom, fond, motif, T=1.5, seed=1): # papier peint à ramages : encre mate, lés décalés, auréoles, accrocs aux raccords
    from damas import carreau
    d = dens(T); r = np.random.default_rng(300 + seed); M, V = carreau(N); lé = (XY[0] * 3 / N).astype(int) % 3; dy = np.array([0, .0016, -.0011])[lé] / T * N; dx = fbm(5, 4, 301) * 1.6; M, V = tord(M, dx, dy + fbm(6, 4, 302) * 1.6), tord(V, dx, dy + fbm(6, 4, 302) * 1.6)
    p = Photo('plaster_grey_04', T / 1, d, relief=.55); w = Photo('white_plaster_02', T / 3, d, relief=.5); q = Photo('Rock020', T, d); g = Photo('smooth_concrete_floor', T, d); fl = Photo('Fabric031', T / 10, d); fi = 1 + (fl.g(fl.l) - 1) * .35; pl = p.g(p.l); wl = w.g(w.l)
    enc = M * (1 - .72 * V) * (.80 + .20 * n01(fbm(40, 4, 303))) * (1 - .55 * ss(1.35, 1.9, tr(q.l, .8))); c = mix(np.array(fond, F), np.array(motif, F), enc) * (fi * wl ** .35 * pl ** .30)[..., None] * np.array([1., 1.03, .975])[lé].astype(F)[..., None]
    z = n01(fbm(3, 8, 304, g=.55) + .30 * (tr(g.l, 3) - 1)); us = ss(.35, .95, n01(fbm(2, 7, 305))); c = mix(c, lum(c)[..., None] * np.array([1.12, 1.02, .78], F), .34 * us); au = ss(.60, .70, z); bo = np.exp(-((z - .635) / .018) ** 2); c = c * mix(np.ones(3, F), np.array([.80, .68, .48], F), .62 * au) * (1 - .24 * bo)[..., None]
    x = np.mod(XY[0] * T / N, T / 3); xs = np.minimum(x, T / 3 - x) + fbm(30, 4, 306) * .0008; j = ss(.0011, .0003, xs); lev = np.exp(-xs / .006) * ss(.35, .8, n01(fbm(4, 5, 307)))
    D1, I1, K1 = cellules(1600, 308, tx=fbm(20, 4, 309) * .012, ty=fbm(20, 4, 310) * .012); t = n01(fbm(5, 7, 311)) + r.normal(0, .05, K1)[I1].astype(F) + .30 * np.exp(-xs / .03) - .10; t = tr(t, .8); a1 = ss(1.040, 1.047, t); a2 = ss(1.075, 1.082, t); blanc = np.array([.21, .185, .135], F) * wl[..., None]; mur = np.array([.17, .145, .105], F) * (pl * wl ** .6)[..., None]
    c = c * (1 - .72 * j)[..., None] * (1 + .10 * lev)[..., None]; c = mix(mix(c, blanc, a1), mur, a2); h = p.g(p.h) * .5 + w.g(w.h) * .35 + enc * .00010 + lev * .0006 - j * .0004 - a1 * .0002 - a2 * .0004 + ss(0, .5, tr(a1, 2)) * (1 - a1) * .0005 + fl.g(fl.h) * .10
    save(nom, c * creux(h, T, .006, .7)[..., None], h, .84 - .22 * enc + .08 * a2 - .10 * bo, T, 1.)
def papier(T=1.5): _papier('papier', (.036, .043, .026), (.090, .094, .054), seed=1)
def papier2(T=1.5): _papier('papier2', (.058, .014, .012), (.140, .056, .036), seed=2)

PAL = np.array([(.082, .014, .010), (.012, .016, .030), (.205, .125, .045), (.290, .225, .140), (.040, .021, .012), (.150, .050, .034), (.036, .046, .026), (.022, .009, .008)], F) # rouge, bleu nuit, or, ivoire, brun, rose, vert, presque noir
class Noue: # dessin d'un tapis, un point par nœud
    def __init__(s, n, copies, k=1): s.n, s.k = n, k; s.i = Image.new('L', (n, n), 0); s.d = ImageDraw.Draw(s.i); s.cp = copies; s.c, s.t, s.o = 2, 4, 7
    def _p(s, P, c):
        P = np.array(P, float)
        for f in s.cp: q = f(P) * s.n; s.d.polygon([tuple(z) for z in q], fill=c)
    def plein(s, P): s._p(P, s.c)
    def nerv(s, P): s._p(P, s.t)
    def vide(s, P): s._p(P, s.o)
def laine(nom, idx, T, seed, usure, S, poil): # du dessin au vrai tapis : fibres, teintes irrégulières, trame qui apparaît
    d = dens(T); r = np.random.default_rng(seed); n = idx.shape[0]; k = N // n; c = PAL[idx] * (1 + r.normal(0, .10, (n, n, 1)).astype(F)); b = tr(r.normal(0, 1, (N, N)).astype(F), 1.) ; ab = taille(np.repeat(tr(np.repeat(r.normal(0, 1, (n, 1)), 8, 1).astype(F), 5)[:, :1], n, 1), N); ab = ab / (ab.std() + 1e-6)
    c = np.repeat(np.repeat(c, k, 0), k, 1); jx, jy = fbm(200, 2, seed + 1) * 1.3, fbm(200, 2, seed + 2) * 1.3; c = tord(c, jx, jy); p = Photo('Carpet011', S, d, relief=poil); g = Photo('smooth_concrete_floor', T, d); fl = p.g(p.l); z = n01(fbm(4, 8, seed + 3) + .3 * (tr(g.l, 3) - 1)); u = ss(.50, .98, z) * usure
    c = c * (fl ** .9 * (1 + .07 * ab))[..., None] * (.82 + .36 * n01(fbm(3, 6, seed + 4)))[..., None]; c = mix(c, np.array([.062, .044, .028], F) * (fl ** 1.1)[..., None], u); h = p.g(p.h) * (1 - .5 * u) + fbm(6, 4, seed + 5) * .0012 - u * .0010
    save(nom, c, h, .97, T, 1., 'l')
from PIL import ImageDraw
def tapis(T=2.4, n=512): # tapis d'Orient : médaillon, écoinçons, bordure de palmettes
    from damas import goutte, bez, trait, acanthe, feuille, volute, rond
    sy = [lambda P: P, lambda P: np.stack([1 - P[:, 0], P[:, 1]], -1), lambda P: np.stack([P[:, 0], 1 - P[:, 1]], -1), lambda P: 1 - P]; D = Noue(n, sy); full = lambda a, c: D._p([(a, a), (1 - a, a), (1 - a, 1 - a), (a, 1 - a)], c); huit = sy + [lambda P, f=f: f(P[:, ::-1]) for f in sy]
    for a, c in ((0, 7), (.012, 2), (.018, 4), (.034, 3), (.040, 1), (.150, 2), (.156, 0), (.176, 3), (.182, 0)): full(a, c)
    D.cp = huit
    for i in range(16): x = .026 + i * .0316; D.c = 2 if i % 2 else 5; rond(D, (x, .026), .0058)
    for i in range(12): x = .166 + i * .0304; D.c = 3 if i % 2 else 2; rond(D, (x, .166), .0052)
    for i in range(5): # bordure
        x = .095 + i * .1012
        if i % 2 == 0:
            for q in range(8): D.c, D.t = 5, 7; an = q * np.pi / 4 + .39; feuille(D, (x, .095), (x + .040 * np.cos(an), .095 + .040 * np.sin(an)), .021, 0, .6)
            for q in range(8): D.c, D.t = 2, 4; an = q * np.pi / 4; feuille(D, (x, .095), (x + .026 * np.cos(an), .095 + .026 * np.sin(an)), .012, 0, .6)
            D.c = 0; rond(D, (x, .095), .009); D.c = 3; rond(D, (x, .095), .0045)
        else:
            D.o = 1; D.c, D.t = 2, 4
            for s in (1, -1): acanthe(D, [(x - s * .004, .095), (x + s * .012, .095 - .030), (x + s * .040, .095 - .026), (x + s * .042, .095 + .010)], .026, 5, .9)
            D.c, D.t = 6, 7
            for s in (1, -1): feuille(D, (x, .100), (x + s * .024, .138), .013, .2 * s, .5)
            D.c = 5; rond(D, (x, .098), .008)
    D.cp = sy; D.o = 0
    # champ : tiges et fleurs
    for sp, cc in (([(.5, .47), (.40, .40), (.30, .42), (.24, .33)], 2), ([(.47, .30), (.38, .34), (.34, .24), (.25, .24)], 2), ([(.26, .47), (.32, .40), (.24, .36), (.23, .28)], 2), ([(.47, .22), (.42, .26), (.36, .21), (.30, .235)], 2)):
        C = bez(sp, 90); D.c = cc; D.plein(trait(C, .0042)); from damas import norm; dd, nn = norm(C)
        for i in range(7): j = 8 + i * 12; s = 1 if i % 2 else -1; D.c, D.t = (6, 2) if i % 3 else (2, 4); feuille(D, C[j], C[j] + (dd[j] * .6 + nn[j] * s * .8) * .028, .012, -.2 * s, .5)
        for z in (C[-1], C[45]):
            for q in range(6): D.c, D.t = 3 if cc == 2 else 5, 5; an = q * np.pi / 3; feuille(D, z, (z[0] + .021 * np.cos(an), z[1] + .021 * np.sin(an)), .013, 0, .6)
            D.c = 1; rond(D, z, .006)
    # écoinçons
    t = np.linspace(0, np.pi / 2, 60); R = .150 + .012 * np.cos(t * 12); D.c = 2; D.plein([(.188, .188)] + [(.188 + (R[i] + .007) * np.cos(t[i]), .188 + (R[i] + .007) * np.sin(t[i])) for i in range(60)]); D.c = 1; D.plein([(.188, .188)] + [(.188 + R[i] * np.cos(t[i]), .188 + R[i] * np.sin(t[i])) for i in range(60)])
    D.o = 1; D.c, D.t = 2, 4; acanthe(D, [(.192, .192), (.235, .205), (.262, .235), (.272, .272)], .040, 6, .9); D.c = 5; rond(D, (.205, .205), .013); D.c = 3; rond(D, (.205, .205), .006)
    # médaillon
    t = np.linspace(0, 2 * np.pi, 400); ro = lambda R, k, a, p=0: [(.5 + R * (1 + a * np.abs(np.cos(k * z / 2 + p)) ** .7) * np.cos(z), .5 + R * (1 + a * np.abs(np.cos(k * z / 2 + p)) ** .7) * np.sin(z)) for z in t]; D.cp = [lambda P: P]
    for R, a, c in ((.196, .20, 2), (.190, .20, 7), (.184, .20, 1), (.128, .22, 2), (.123, .22, 5), (.117, .22, 0), (.070, .20, 2), (.066, .20, 1)): D.c = c; D.plein(ro(R, 16 if R > .1 else 8, a))
    for q in range(16):
        an = q * np.pi / 8 + np.pi / 16; u = np.array([np.cos(an), np.sin(an)]); D.c, D.t = (5, 7) if q % 2 else (2, 4); feuille(D, .5 + u * .142, .5 + u * .204, .024, 0, .55); D.c, D.t = 6, 2; w = np.array([-u[1], u[0]])
        for s in (1, -1): feuille(D, .5 + u * .146, .5 + u * .176 + w * s * .017, .009, .2 * s, .5)
    for q in range(8):
        an = q * np.pi / 4; u = np.array([np.cos(an), np.sin(an)]); D.c, D.t = 3, 5; feuille(D, .5 + u * .078, .5 + u * .128, .024, 0, .6); D.c, D.t = 2, 4; an += np.pi / 8; u = np.array([np.cos(an), np.sin(an)]); feuille(D, .5 + u * .078, .5 + u * .116, .015, 0, .6)
    for q in range(8): an = q * np.pi / 4; u = np.array([np.cos(an), np.sin(an)]); D.c, D.t = 2, 4; feuille(D, (.5, .5), .5 + u * .062, .026, 0, .62)
    D.c = 0; rond(D, (.5, .5), .017); D.c = 3; rond(D, (.5, .5), .009)
    laine('tapis', np.asarray(D.i), T, 320, .55, .55, .9)
def moquette(T=1.6, n=512): # moquette d'hôtel : treillage de feuilles et rosaces
    from damas import goutte, bez, trait, acanthe, feuille, volute, rond, norm
    S = .5; cop = []
    for i in range(-1, 3):
        for j in range(-1, 3):
            for ox, oy in ((0, 0), (.25, .25)): cop += [lambda P, a=i * S + ox + .125, b=j * S + oy + .125, u=u, v=v: P * [u, v] + [a, b] for u in (1, -1) for v in (1, -1)]
    D = Noue(n, cop); D.o = 0
    G = bez([(.25, 0), (.19, .05), (.05, .19), (0, .25)], 60); C = bez([(.25, 0), (.17, .012), (.012, .17), (0, .25)], 80); dd, nn = norm(C); D.c = 7; D.plein(trait(C, .020)); D.c, D.t = 2, 4; D.plein(trait(C, .0052))
    for i in range(7):
        j = 8 + i * 10
        for s in (1, -1): D.c, D.t = (2, 4); feuille(D, C[j], C[j] + (dd[j] * .7 + nn[j] * s * .7) * .030, .0125, -.2 * s, .5)
    for z in ((0, .25), (.25, 0)):
        D.c = 1; rond(D, z, .030); D.c = 2; rond(D, z, .024); D.c = 1; rond(D, z, .020)
        for q in range(4): an = q * np.pi / 2; D.c, D.t = 3, 2; feuille(D, z, (z[0] + .019 * np.cos(an), z[1] + .019 * np.sin(an)), .013, 0, .6)
        D.c = 5; rond(D, z, .005)
    for q in range(16): an = q * np.pi / 8; D.c, D.t = (1, 2) if q % 2 else (2, 4); feuille(D, (0, 0), (.092 * np.cos(an), .092 * np.sin(an)), .026, 0, .66)
    for q in range(8): an = q * np.pi / 4; D.c, D.t = 5, 7; feuille(D, (0, 0), (.060 * np.cos(an), .060 * np.sin(an)), .026, 0, .62)
    for q in range(8): an = q * np.pi / 4 + np.pi / 8; D.c, D.t = 2, 4; feuille(D, (0, 0), (.040 * np.cos(an), .040 * np.sin(an)), .015, 0, .62)
    D.c = 1; rond(D, (0, 0), .015); D.c = 3; rond(D, (0, 0), .007)
    laine('moquette', np.asarray(D.i), T, 340, .45, .4, .8)

J = {k: globals()['lin_' if k == 'lin' else k] for k in ALB if (k in globals() or k == 'lin') and k != 'dorure'}
if __name__ == '__main__':
    import time
    for k in sys.argv[1:] or J: t = time.time(); J[k](); print('  ', k, round(time.time() - t, 1), 's', flush=True)

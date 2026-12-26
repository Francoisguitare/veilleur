"""Les hurleurs et les bruits des lieux ajoutés. Les cris de départ (tools/sons/cris) sont joués par des voix d'acteurs de synthèse ;
   ici on les étire, on les empile à plusieurs hauteurs, on les écorche et on les fait résonner dans une maison vide.
   Usage : python3 tools/hurleurs.py [nom…], puis node tools/paquets.mjs"""
import sys, os, subprocess, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sons as Z; from sons import *
from functools import lru_cache
CRIS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sons', 'cris')
def ff(x, f): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], input=x.astype('<f4').tobytes(), capture_output=True, check=True).stdout, '<f4').astype(float)
@lru_cache(None)
def lire(n): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{CRIS}/{n}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
@lru_cache(None)
def bouts(n): # les cris d'une prise, séparés par les silences
    x = lire(n); w = 882; e = np.array([np.sqrt((x[i:i + w] ** 2).mean()) for i in range(0, len(x) - w, w)]); on = e > e.max() * .10; L = []; a = None
    for i, v in enumerate([*on, False]):
        if v and a is None: a = i
        if not v and a is not None:
            if i - a > 12: s = x[max(0, a * w - 400):i * w + 1500].copy(); s[:300] *= np.linspace(0, 1, 300); s[-1200:] *= np.linspace(1, 0, 1200); L.append(s / np.abs(s).max())
            a = None
    return L
def long(n): return max(bouts(n), key=len)
def tire(x, k=1., st=0., form=0): return ff(x, f'rubberband=tempo={1 / k}:pitch={2 ** (st / 12)}:transients=smooth:formant={"preserved" if form else "shifted"}')
def use(x, g=3.): return np.tanh(x * g) / np.tanh(g)
def suiv(x, f=18): return np.sqrt(np.maximum(0, lp(x * x, f)))
def egal(x, f=6, k=.7): e = suiv(x, f); return x / (e / e.max() + .06) ** k * 1. # tient le cri plus longtemps à pleine force
def onde(x, d, f=.7, h=2., f2=3.1): # hauteur qui tangue, comme une bande qui patine
    t = np.arange(len(x)) / SR; v = 2 ** ((h * np.sin(2 * np.pi * f * t) + d * np.sin(2 * np.pi * f2 * t + 1)) / 12); p = np.cumsum(v); p = p / p[-1] * (len(x) - 2); return np.interp(p, np.arange(len(x)), x)
def pente(x, c): # c : demi-tons au fil du cri [(0..1, st)…]
    u = np.linspace(0, 1, len(x)); s = np.interp(u, [a for a, _ in c], [b for _, b in c]); p = np.cumsum(2 ** (s / 12)); n = int(p[-1]); q = np.interp(np.arange(0, len(x) - 1), p, np.arange(len(x)), right=len(x) - 1); return np.interp(q[:min(len(q), n)], np.arange(len(x)), x)
def pose(*p): n = max(int(a * SR) + len(s) for a, s, g in p); o = np.zeros(n); [o.__setitem__(slice(int(a * SR), int(a * SR) + len(s)), o[int(a * SR):int(a * SR) + len(s)] + s * g) for a, s, g in p]; return o
def eq(*l): n = max(map(len, l)); return sum(np.pad(x, (0, n - len(x))) for x in l)
def maison(x, d=3., w=.5, f=2600, pre=.03): # grande maison vide : premiers rebonds, puis longue traîne sombre
    n = int(d * SR); ir = np.zeros(n); 
    for _ in range(26): i = int((.012 + R.random() ** 1.6 * .16) * SR); ir[i] += (R.random() - .5) * 2 * np.exp(-i / SR * 9)
    ir = lp(ir, f * 1.4) * 2.2 + lp(noise(d), f) * np.exp(-T(d) * 5.5 / d) * .16; ir /= np.sqrt((ir ** 2).sum()); y = fftconvolve(x, ir) * w; i = int(pre * SR); o = np.zeros(len(y) + i); o[i:] += y; o[:len(x)] += x * (1 - w * .45); return o
def hurle(a, b, c, k=1.7, bas=-5, haut=1.5, courbe=None):
    """trois gorges pour un seul cri : une bête en dessous, un humain au milieu, un crissement au-dessus"""
    A = egal(tire(long(a), k, bas, 0)); Bt = egal(tire(long(b), k * 1.02, bas - 9, 0)); C = egal(tire(long(c), k * .97, haut, 1))
    n = min(len(A), len(Bt), len(C)); u = np.linspace(0, 1, n); A, Bt, C = A[:n], Bt[:n], C[:n]; norm = lambda x: x / (np.abs(x).max() + 1e-9)
    rugit = use(norm(Bt) * (1 + .5 * np.sin(2 * np.pi * np.cumsum(27 + 6 * slow(n / SR, 2)[:n]) / SR)), 3.2); cr = norm(C) * (1 + .5 * np.sin(2 * np.pi * np.cumsum(13 + 9 * u) / SR)); air = bp(noise(n / SR)[:n], 1800, 6500) * suiv(A)
    m = use(norm(A), 1.9) * .95 + lp(rugit, 1100) * .40 + use(cr, 1.5) * .50 * (.35 + .65 * u) + norm(air) * .16
    if courbe: m = pente(m, courbe)
    n = len(m); m = m * np.minimum(1, np.arange(n) / (.10 * SR)) * np.minimum(1, (n - np.arange(n)) / (.45 * SR)) ** 1.2; m = hp(m, 95); m = m + bp(m, 2300, 3900, 1) * .35; return norm(m)
MONTE = [(0, -5), (.22, 0), (.6, 1), (.82, .3), (1, -6)]; CASSE = [(0, -2), (.35, 1.5), (.55, -1), (.62, 2), (1, -9)]; TRAINE = [(0, -7), (.3, -1), (.75, 1.6), (1, -3)]
def dement(a, b, k=2., st=1., st2=1.6, courbe=None, f=(5.5, 9.5), h=1.1, rauque=62):
    """un hurlement suraigu : une voix qui part trop haut, sa jumelle désaccordée, un vibrato qui s'emballe, la gorge qui racle"""
    A = N(egal(tire(a, k, st, 1), 6, .8)); C = N(egal(tire(b, k * len(a) / len(b), st2, 1), 6, .8)); n = min(len(A), len(C)); u = np.linspace(0, 1, n); A, C = A[:n], C[:n]
    vib = lambda x, q, d: np.interp((lambda p: p / p[-1] * (n - 2))(np.cumsum(2 ** (d * (.25 + .75 * u) * np.sin(2 * np.pi * np.cumsum(q[0] + (q[1] - q[0]) * u) / SR) / 12))), np.arange(n), x)
    A = vib(A, f, h); C = vib(C, (f[1], f[0]), h * 1.3); r = 1 + (.25 + .45 * u) * np.sin(2 * np.pi * np.cumsum(rauque + 26 * slow(n / SR, 5)[:n]) / SR) # c'est ce raclement rapide qui fait peur dans un cri
    m = use(A * r, 1.7) + .55 * use(C * (1 - .3 * u), 1.5) + .10 * use(lp(np.pad(tire(A, 1, -12), (0, n))[:n], 900), 2.) + .10 * bp(noise(n / SR + .01)[:n], 3000, 8000) * suiv(A)
    if courbe: m = pente(m, [(a, -s) for a, s in courbe]) # pente ralentit quand le nombre monte : on l'inverse pour que le cri grimpe
    n = len(m); m = hp(m, 420); m = lp(m, 7600) * np.minimum(1, np.arange(n) / (.16 * SR)) ** 1.3 * np.minimum(1, (n - np.arange(n)) / (.35 * SR)); return N(m)
FOLIE = [[(0, -7), (.18, 0), (.42, 1.5), (.44, 5), (.60, 4), (.62, .5), (.88, 2.5), (1, -4)], [(0, -4), (.12, 1), (.30, 0), (.32, 4.5), (.40, 3.5), (.42, 0), (.70, 3), (.72, 6), (.90, 5), (1, -2)], [(0, -9), (.45, 1), (.78, 4), (.80, 0), (1, 2.5)]]
def cri(i): return [lambda: dement(long('ai2_21'), long('ai3_21'), 2.35, 0, .5, FOLIE[0]), lambda: dement(long('ai5_5'), bouts('ai3_5')[0], 2.0, 1, -2.2, FOLIE[1], rauque=74), lambda: dement(bouts('ai3_5')[1], long('ai5_21'), 2.35, 0, .6, FOLIE[2], (4.5, 11), 1.4, 55)][i]()
def bete(i): return [lambda: hurle('cri1_3', 'cri3_3', 'cri4_3', 2.2, -5, 1, MONTE), lambda: hurle('cri2_11', 'cri5_3', 'cri1_11', 2.3, -4, 2, CASSE), lambda: hurle('cri5_3', 'cri2_3', 'cri4_3', 2.2, -3, 0, TRAINE)][i]()
def pied(i): return mix(.36, (0, lp(noise(.07) * env(.07, .0008, 52), 420), 2.2), (0, modes(.16, [(58 + i * 5, 1., 26), (121 + i * 9, .45, 40)]), 1.1), (.004, bp(noise(.05) * env(.05, .0006, 85), 700, 3200), .75), (.03 + i * .006, bp(noise(.02) * env(.02, .0004, 260), 2600, 7000), .30), (.05, bois(.2, 118 + i * 13), .28))
def valse(d): # un vieux disque : boîte à musique et cordes fatiguées, sur trois temps
    q = .46; M = [0, 7, 12, 11, 7, 3, 0, 5, 8, 7, 3, 2, 0, 3, 7, 5, 2, -1]; B_ = [0, 0, 5, 0, -5, 0]; p = []
    nt = lambda st, l, f0=440., k=3.: modes(l, [(f0 * 2 ** (st / 12), .5, k), (f0 * 2 ** (st / 12) * 2.76, .13, k * 2.6), (f0 * 2 ** (st / 12) * 2.003, .14, k * 1.3)], .004)
    vi = lambda st, l: sum(np.sin(2 * np.pi * 220 * 2 ** (st / 12) * n * T(l) * (1 + 0 * n) + .15 * np.sin(2 * np.pi * 5.2 * T(l)) * n) / n ** 1.5 for n in range(1, 9)) * np.sin(np.pi * T(l) / l) ** .7
    for i in range(int(d / q)):
        m = i // 3; b = B_[m % 6]
        if i % 3 == 0: p += [(i * q, nt(b - 12, 1.3, 220, 2.4), .8), (i * q, vi(b, q * 3), .10), (i * q, vi(b + (3 if b in (0,) else 4), q * 3), .08)]
        else: p += [(i * q, nt(b + 7 - 12, .8, 440, 5), .22), (i * q, nt(b + 3 - 12, .8, 440, 5), .20)]
        if i % 3 != 1 or i % 2: p.append((i * q + R.random() * .012, nt(M[i % 18], 1.6, 659.3, 2.6), .42))
    x = mix(d, *p); t = T(d)[:len(x)]; v = 1 + .006 * np.sin(2 * np.pi * 1.3 * t) + .003 * np.sin(2 * np.pi * 7 * t); x = np.interp(np.cumsum(v) - v[0], np.arange(len(x)), x); x = use(bp(x / np.abs(x).max(), 320, 3300), 1.6)
    cq = np.zeros(len(x)); [cq.__setitem__(slice(i, i + 40), cq[i:i + 40] + (R.random() * .5 + .1) * R.standard_normal(40) * np.exp(-np.arange(40) / 8)) for i in (R.random(int(d * 16)) * (len(x) - 60)).astype(int)]; return x + bp(noise(d), 900, 6000)[:len(x)] * .035 + hp(cq, 800) * .55
N = lambda x: x / (np.abs(x).max() + 1e-9)
def glapit(x):
    n = len(x); o = np.zeros(n); L = [s for s in bouts('ai6_21')]; k = 0
    for t in np.arange(.25, n / SR - .9, .78): s = N(tire(L[k % len(L)][:int(.42 * SR)], 1.15, 2 + (k * 5) % 4, 1)); s = hp(s, 600) * np.sin(np.pi * np.linspace(0, 1, len(s))) ** .8; i = int((t + R.random() * .14) * SR); s = s[:n - i]; o[i:i + len(s)] += s * (.30 + .16 * R.random()); k += 1
    return o + fftconvolve(o, lp(noise(.5) * np.exp(-T(.5) * 9), 4000) * .02)[:n]
S = {
 # le hurlement : de loin (à travers la maison), puis à découvert
 'hurle_loin1': lambda: maison(lp(cri(0), 3400) * .8, 4.2, .85, 3000, .06), 'hurle_loin2': lambda: maison(lp(cri(2), 3200) * .8, 4.4, .85, 2800, .07),
 'hurle1': lambda: maison(cri(0), 2.4, .30, 4200), 'hurle2': lambda: maison(cri(1), 2.4, .30, 4200), 'hurle3': lambda: maison(cri(2), 2.4, .30, 4200),
 # il court : râle, et par-dessus de petits cris aigus, comme un rire qui dérape
 'hurle_rale': lambda: (lambda x: glapit(x) + .62 * use(N(x + lp(tire(x, 1, -9)[:len(x)] if len(tire(x, 1, -9)) >= len(x) else np.pad(tire(x, 1, -9), (0, len(x))) [:len(x)], 900) * .8), 1.8))(tire(lire('rale2_3')[int(.2 * SR):int(4.4 * SR)], 1.05, -6)),
 # touché : le cri s'étrangle et file au loin
 'hurle_touche': lambda: (lambda g: maison(mix(1.9, (0, pente(use(N(tire(g, 1.7, -4)), 2.4), [(0, 5), (.2, 1), (1, -13)]) * np.exp(-np.arange(len(pente(tire(g, 1.7, -4), [(0, 5), (.2, 1), (1, -13)]))) / SR * 2.2), 1.), (0, souffle(1.1, 240, 2400, .10), .8), (0, lp(noise(.16) * env(.16, .001, 26), 200), 1.6)), 1.8, .35, 2200))(max(bouts('aie1_11'), key=lambda s: np.abs(s).mean())),
 'hurle_chute': lambda: Z.room(mix(1.3, (0, lp(noise(.3) * env(.3, .001, 15), 260), 2.2), (0, bois(.5, 62), 1.2), (.07, bois(.4, 96), .6), (.10, bp(noise(.8) * env(.8, .05, 6) * slow(.8, 22), 260, 1700), .45), (.34, bois(.3, 130), .3)), 1.3, .3, 1600),
 # sonné : une plainte ivre, sur une bande qui patine
 'hurle_sonne1': lambda: (lambda x: maison(N(onde(N(x), 1.2, .55, 4.2, 2.7) + .5 * lp(onde(np.pad(tire(N(x), 1, -12), (0, len(x)))[:len(x)], 1.6, .43, 3., 3.3), 800)) * (1 + .35 * np.sin(2 * np.pi * 5.5 * np.arange(len(x)) / SR)) * .7, 1.6, .3, 2000))(tire(lire('gem1_3')[int(.05 * SR):int(5.6 * SR)], 1., -3)),
 'hurle_sonne2': lambda: (lambda x: maison(N(onde(N(x), 1.6, .7, 5., 3.9) + .5 * lp(onde(np.pad(tire(N(x), 1, -10), (0, len(x)))[:len(x)], 1.2, .5, 4., 2.3), 800)) * (1 + .35 * np.sin(2 * np.pi * 6.5 * np.arange(len(x)) / SR)) * .7, 1.6, .3, 2000))(tire(lire('gem2_3')[int(.05 * SR):int(5.6 * SR)], 1., -1)),
 # il s'éteint : le cri se défait en soupir, puis en poussière claire
 'hurle_mort': lambda: (lambda c, m: maison(mix(5.4, (0, pente(c, [(0, 2), (.5, -1), (1, -8)]) * np.linspace(1, 0, len(pente(c, [(0, 2), (.5, -1), (1, -8)]))) ** .8, .9), (1.7, N(m), .34), (1.5, souffle(3.4, 700, 4200, .3), .35), *[(2. + i * .24, cloche(2., 523.25 * 2 ** (n / 12), 2.), .10) for i, n in enumerate([0, 3, 7, 12, 15])]), 3., .5, 3600))(bete(1), tire(lire('mort1_3')[int(5.7 * SR):int(7.4 * SR)], 1.5, 3, 1)),
 **{f'hpas{i + 1}': (lambda i=i: Z.room(pied(i), .5, .16, 1500)) for i in range(4)},
 'griffe': lambda: mix(.6, (0, lp(noise(.2) * env(.2, .001, 24), 230), 2.), (0, modes(.3, [(64, 1, 16), (118, .4, 26)]), 1.), (.01, bp(noise(.3) * env(.3, .02, 16) * slow(.3, 40), 500, 2400), .5)),
 'coeur': lambda: lp(mix(1.1, (0, modes(.3, [(48, 1, 17), (71, .5, 22)], .006), 1.), (.27, modes(.3, [(43, 1, 19), (64, .4, 24)], .006), .72)), 190),
 'poum': lambda: lp(mix(.42, (0, modes(.34, [(72, 1, 15), (118, .8, 18), (214, .5, 24), (780, .16, 40)], .003), 1.), (0, lp(noise(.03) * env(.03, .0008, 90), 900), .5)), 1500),
 'tuyau': lambda: Z.room(mix(.95, (0, grince(.42, 120, 210), .6), (.40, modes(.45, [(311, .9, 13), (742, .6, 17), (1380, .3, 24), (2210, .16, 30)]), 1.), (.40, noise(.012) * env(.012, .0004, 300), .5)), 1.2, .3, 2600),
 'vapeur': lambda: Z.room(mix(3.2, (0, bp(noise(3.) * np.minimum(1, T(3.) / .12) * np.exp(-T(3.) * .9) * slow(3., 14, .7, 1), 1500, 7000), 1.), (0, lp(noise(3.) * np.exp(-T(3.) * 1.2), 240), .9)), 1.6, .3, 4000),
 'chaudiere': lambda: Z.room(mix(4.6, (0, souffle(1.6, 90, 900, .18), 2.), (.25, lp(noise(4.2) * np.minimum(1, T(4.2) / .3) * np.exp(-T(4.2) * .55) * slow(4.2, 9, .55, 1), 210), 2.2), (.1, bois(.5, 52), 1.), *[(.4 + R.random() * 3., bp(noise(.02) * env(.02, .0005, 220), 900, 4200), .35) for _ in range(22)]), 2., .35, 1500),
 'disque': lambda: valse(16.56), 'rayure': lambda: mix(.8, (0, bp(noise(.32) * np.sin(np.pi * T(.32) / .32) * (1 + .8 * np.sign(np.sin(2 * np.pi * 60 * T(.32)))), 700, 5200), 1.), (.30, modes(.2, [(180, .6, 30), (640, .3, 50)]), .7)),
 'cou': lambda: Z.room(mix(1.3, *[(a, modes(.07, [(420 + R.random() * 500, .8, 90), (1500 + R.random() * 900, .5, 130)]), .4 + R.random() * .6) for a in np.sort(R.random(13)) * 1.05], (0, grince(1.1, 34, 60), .3)), 1.2, .35, 2400),
 'glas': lambda: maison(modes(6.5, [(98, .55, .55), (196.5, .8, .7), (233.4, .55, .9), (293, .5, 1.1), (392, .6, 1.3), (587, .32, 2.), (785, .22, 2.8), (1180, .12, 4.4)], .002) + mix(6.5, (0, bp(noise(.05) * env(.05, .0006, 90), 700, 5200), 1.1)), 3.4, .4, 2600),
 'ferblanc': lambda: Z.room(mix(.7, (0, grince(.2, 260, 420), .4), (.17, modes(.3, [(930, .7, 22), (1720, .5, 28), (2950, .35, 36), (4300, .2, 44)]), .9)), .7, .2, 5000),
 'tic': lambda: mix(.12, (0, modes(.09, [(2650, .6, 110), (4100, .4, 140), (1180, .35, 90)]), 1.), (0, hp(noise(.006) * env(.006, .0002, 700), 2500), .8)),
 'poids': lambda: Z.room(mix(.9, (0, modes(.6, [(262, .9, 10), (611, .6, 13), (1093, .45, 17), (1890, .25, 22)]), 1.), (0, lp(noise(.06) * env(.06, .0008, 60), 700), 1.2), (.09, modes(.4, [(455, .3, 14), (1290, .2, 20)]), .4)), .9, .22, 3200),
 'chaine': lambda: Z.room(mix(2.6, *[(i * .125 + R.random() * .02, modes(.16, [(700 + R.random() * 300, .5, 40), (1650 + R.random() * 500, .4, 55), (2900, .2, 70)]), .35 + R.random() * .3) for i in range(17)], (0, grince(2.2, 40, 62), .3), (2.2, modes(.4, [(140, 1, 12), (377, .6, 15)]), 1.1)), 1.4, .3, 2400),
}
def make(k):
    Z.R = np.random.default_rng(zlib.crc32(k.encode())); globals()['R'] = Z.R; x = hp(np.asarray(S[k](), float), 28); x = x / np.abs(x).max() * .88; e = np.flatnonzero(np.abs(x) > .004)[-1]; x = x[:min(len(x), e + 800)]; n = int(.02 * SR); x[-n:] *= np.linspace(1, 0, n)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '80k' if k.startswith('hurle') else '64k', f'{OUT}/{k}.mp3'], input=(np.clip(x, -1, 1) * 32000).astype('<i2').tobytes(), check=True); return k, round(float(np.sqrt((x ** 2).mean())), 3), round(len(x) / SR, 2)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: [print(*r) for r in ex.map(make, sys.argv[1:] or S)]

"""Distribution : chaque personnage du jeu. python cast.py nom [nom…]"""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh, bl, cloth, nt, bpy
from perso import *
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
SK = lambda n: f'{mh.NPM}/skins/{n}'
F1, F2, M1, M2 = SK('young_caucasian_female/textures/young_lightskinned_female_diffuse.png'), SK('young_caucasian_female/textures/young_lightskinned_female_diffuse2.png'), SK('young_caucasian_male/textures/young_lightskinned_male_diffuse.png'), SK('young_caucasian_male/textures/young_lightskinned_male_diffuse2.png')
TMP = os.environ.get('OUT', '.') + '/_'
sig = lambda x: 1 / (1 + np.exp(-x))
def skw(s, p, k):
    """poids d'une jupe : bassin en haut, quatre pans mobiles en bas"""
    w = np.zeros(nb + 4); c = s.j('pelvis'); l = sig((p[0] - c[0]) / .045); f = sig(-(p[1] - c[1]) / .035); w[N['pelvis']] = 1 - k
    for n, x in zip(SKIRT, (l * f, (1 - l) * f, l * (1 - f), (1 - l) * (1 - f))): w[NA[n]] = k * x
    return w
def robe(s, name, mat, hem, flare=.5, ease=.024, cut=.10, sleeve=1., wave=.10, nw=7, rows=16, frames=45, mass=.2, tension=10, bend=.15, shrink=-.10, tris=2600, collar=0, armease=.006, zpin=.05, zcut=None, kmax=.92, sub=1, scale=1, disp=None, selfc=True, sim=True, post=None):
    """buste et manches du collant, prolongés jusqu'à l'ourlet, puis drapés"""
    F, _ = cloth.gfaces(['helper-tights']); hip = s.j('thigh_l')[2]; yc = zcut or hip + cut; fa = s.W[:, [N[x] for x in ('lowerarm_l', 'hand_l', 'lowerarm_r', 'hand_r')]].sum(1); arm = s.W[:, [N[x] for x in ('upperarm_l', 'upperarm_r', 'lowerarm_l', 'hand_l', 'lowerarm_r', 'hand_r')]].sum(1)
    el = s.j('lowerarm_l')[2]; ok = lambda f: (s.B[f, 2].min() > yc or arm[f].mean() > .5)
    if sleeve < 1: # longueur de manche : distance le long du bras
        def along(i):
            e = 'l' if s.B[i][0] > 0 else 'r'; a, b, c = s.j('upperarm_' + e), s.j('lowerarm_' + e), s.j('hand_' + e); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); p = s.B[i]; t1 = (p - a) @ (b - a) / L1; t2 = (p - b) @ (c - b) / L2; return (t1 if t2 < 0 else L1 + t2) / (L1 + L2)
        fs = [f for f in F if ok(f) and (arm[f].mean() < .5 or np.mean([along(i) for i in f]) < sleeve)]
    else: fs = [f for f in F if ok(f)]
    q, fs, w = cloth.compact(s.B, fs, s.W); n = cloth.vnormals(q, fs); L = cloth.loops(fs); nk = max(L, key=lambda l: q[l][:, 2].mean()); zn = q[nk][:, 2].mean(); wf = w[:, [N[x] for x in ('lowerarm_l', 'hand_l', 'lowerarm_r', 'hand_r')]].sum(1)
    q = q + n * (.008 + ease * np.clip((zn - .05 - q[:, 2]) / .12, 0, 1) + armease * wf)[:, None]
    if collar: # col : le bord du cou monte
        for i in nk: q[i] += [0, 0, collar]
    low = min([l for l in L if len(l) > 26 and l is not nk], key=lambda l: abs(q[l][:, 0].mean()) + 0 * q[l][:, 2].mean()); zl = q[low][:, 2].mean()
    if hem < zl - .02: q, fs, w, hm = cloth.ring_down(q, fs, w, low, rows, zl - hem, flare, lambda p, t, w0: skw(s, p, kmax * min(1, .10 + t * 1.3)), wave=wave, nw=nw)
    q, fs, w = cloth.subdiv(q, fs, w, sub); s.log(name, 'patron', len(q))
    if sim:
        body = bl.mesh('_corps', s.pv, F); pin = np.clip((q[:, 2] - (zn - zpin)) / .03, 0, 1); q = cloth.drape(name, q, fs, [body], pin, frames=frames, mass=mass, tension=tension, bend=bend, shrink=shrink, selfc=selfc); bpy.data.objects.remove(body); s.log(name, 'drapé')
    if post: q = post(q, fs, w)
    w = cloth.smoothw(fs, w, 6); s.robe = (q, fs, w); return s.part(name, q, fs, w, mat, tris, sub=0, solid=0, scale=scale, disp=disp)
def hidebody(s, zlow, neck=-.045, wrist=.5):
    """cache tout ce qui est sous une robe : on garde tête, mains, jambes sous zlow"""
    W = R['w']; ha = W[:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1); zn = s.j('neck_01')[2]; hd = W[:, [N['head'], N['neck_01']]].sum(1); s.dele |= ~((s.B[:, 2] > zn + neck) & (hd > .3) | (ha > wrist) | (s.B[:, 2] < zlow))
def facegrid(s, az=(-1.2, 1.2), prof=None, n=(48, 24), pad=.004, sigma=(3, 3), hair=False):
    """nappe posée sur le visage. prof(az) -> (z bas, z haut)"""
    F, _ = cloth.gfaces(['body']); hd = R['w'][:, N['head']]; T = BVHTree.FromPolygons([Vector(p) for p in s.B], [f for f in F if hd[f].mean() > .5]); c, _ = s.head(); A = np.linspace(*az, n[0]); r = np.zeros(n); Z = np.zeros(n)
    for i, a in enumerate(A):
        z0, z1 = prof(a); d = Vector((np.sin(a), -np.cos(a), 0))
        for j, z in enumerate(np.linspace(z0, z1, n[1])):
            o = Vector((c[0], c[1], z)) + d * .4; h = T.ray_cast(o, -d, .4); r[i, j] = .4 - h[3] if h[0] else np.nan; Z[i, j] = z
    if np.isnan(r).any(): k = np.isnan(r); r[k] = np.interp(np.flatnonzero(k), np.flatnonzero(~k), r[~k])
    r0 = r.copy(); r = ndimage.gaussian_filter(r, sigma, mode='nearest') + pad; V = np.stack([c[0] + np.sin(A)[:, None] * r, c[1] - np.cos(A)[:, None] * r, Z], -1); f = [[i * n[1] + j, (i + 1) * n[1] + j, (i + 1) * n[1] + j + 1, i * n[1] + j + 1] for i in range(n[0] - 1) for j in range(n[1] - 1)]; return V, f, r0, A
def browed(path, brow='eyebrow009', tint=(.30, .22, .16), tilt=0, k=1, up=0, thick=1, lip=None):
    """peint les sourcils (ajustés au visage) directement dans l'image de peau"""
    f = TMP + 'peau_' + str(abs(hash((path, brow, tint, tilt, k, up, thick, lip))) % 10**8) + '.png'
    im = np.asarray(Image.open(path).convert('RGB').resize((2048, 2048), Image.BICUBIC)).astype(float) / 255; b = mh.base(); U = np.zeros((len(b['v']), 2)); 
    for F, T in zip(b['f'], b['ft']): U[F] = b['t'][T]
    p = mh.proxy('eyebrows', brow); uv = (U[p['ref']] * p['w'][..., None]).sum(1); tx = np.asarray(Image.open(f"{p['dir']}/{p['mats'][0]['mapDiffuse']}").convert('RGBA')).astype(float) / 255; th, tw = tx.shape[:2]
    for s in (0, 1): # chaque sourcil : inclinaison, épaisseur
        x = uv[:, 0]; m = (x > np.median(x)) if s else (x <= np.median(x)); c0 = uv[m].mean(0); d = uv[m] - c0; inner = 1 if s == 0 else -1; d[:, 1] = d[:, 1] * thick + tilt * d[:, 0] * inner + up; uv[m] = c0 + d
    P = np.column_stack([uv[:, 0] * 2048, (1 - uv[:, 1]) * 2048]); A = np.zeros((2048, 2048)); 
    for F, T in zip(p['f'], p['ft']):
        for q in ([0, 1, 2], [0, 2, 3])[:len(F) - 2]:
            a, bb, cc = P[[F[i] for i in q]]; ta, tb, tc = p['t'][[T[i] for i in q]]; x0, y0 = np.floor(np.min([a, bb, cc], 0)).astype(int); x1, y1 = np.ceil(np.max([a, bb, cc], 0)).astype(int); X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); D = (bb[1] - cc[1]) * (a[0] - cc[0]) + (cc[0] - bb[0]) * (a[1] - cc[1])
            if abs(D) < 1e-9: continue
            u = ((bb[1] - cc[1]) * (X - cc[0]) + (cc[0] - bb[0]) * (Y - cc[1])) / D; v = ((cc[1] - a[1]) * (X - cc[0]) + (a[0] - cc[0]) * (Y - cc[1])) / D; w = 1 - u - v; k_ = (u >= -.01) & (v >= -.01) & (w >= -.01); t = u[..., None] * ta + v[..., None] * tb + w[..., None] * tc; al = tx[np.clip(((1 - t[..., 1]) * th).astype(int), 0, th - 1), np.clip((t[..., 0] * tw).astype(int), 0, tw - 1), 3]; A[Y[k_], X[k_]] = np.maximum(A[Y[k_], X[k_]], al[k_])
    A = ndimage.gaussian_filter(A, 1.1) * k; im = im * (1 - A[..., None]) + np.array(tint) * A[..., None]; Image.fromarray((im * 255).clip(0, 255).astype('uint8')).save(f); return f
# ---------------------------------------------------------------- enfants du pensionnat
def enfant(name, girl=1, seed=0):
    s = Perso(name, dict(gender=0 if girl else 1, ages={'child': .92, 'baby': .08}, weight=.35, extra={'head/head-fat-decr': .3}), fore=.34, curl={'l': .24, 'r': .20})
    zk = .30 if girl else .36; mt = nt.fabric('chemise', (.60, .57, .49), (.42, .39, .33), dirt=((.23, .19, .15), .45), hem=((.13, .11, .09), .05, .34, .75), wear=.15, folds=.25, seed=seed)
    robe(s, 'chemise', mt, zk, flare=.50 if girl else .42, ease=.024, wave=.12, nw=7 + seed, sleeve=.90, mass=.15, tension=6, bend=.08, shrink=-.14, tris=2500)
    hidebody(s, zk + .10); face = lambda m, c: m.mix(m.mul(m.step(m.xyz()[2], .22, .02), .55), c, (.10, .085, .075))
    s.skin(nt.skin('peau', F1 if girl else M1, tint=(.93, .95, 1.0), pale=.42, palec=(.60, .57, .56), blotch=.35, blotchc=(.42, .28, .32), dirt=((.16, .13, .11), .30), sat=.75, extra=face), tete=1300, mains=700, jambes=700)
    s.hairs('ponytail01' if girl else 'short03', (.55, .40, .30) if girl else (.42, .33, .27)); c, _ = s.head(); ez = s.eye[2]; ex = abs(s.eye[0])
    # colin-maillard : un foulard d'écolier, plié et noué derrière la tête
    n0, n1 = 72, 26
    def pr(a): k = min(1, abs(a) / 1.30) ** 1.7; return ez - .0265 * (1 - .56 * k) * (1 - .34 * np.exp(-(a / .17) ** 2)) - .0013 * np.sin(a * 6.5 + seed) - .0008 * np.sin(a * 15 + 2 * seed), ez + .0285 * (1 - .52 * k) + .0014 * np.sin(a * 5.2 + 1 + seed)
    V, f, r0, A = facegrid(s, (-1.30, 1.30), pr, (n0, n1), .0045, (5, 4)); r = np.maximum(np.linalg.norm(V[..., :2] - c[:2], axis=-1), ndimage.maximum_filter(r0, 3) + .0020); r = np.maximum(r, ndimage.gaussian_filter(r, 1.2)); t = np.linspace(0, 1, n1)[None]; a_ = A[:, None]
    pli = sum(h * np.abs(np.sin(np.pi * (t * q + .42 * np.sin(a_ * w + o + seed) + d * a_))) ** .7 for q, h, w, o, d in ((2.4, .0030, 1.3, .4, .30), (4.6, .0013, 2.1, 2., -.42))); r = r + pli * np.clip(np.minimum(t, 1 - t) / .10, .25, 1); V[..., 0] = c[0] + np.sin(a_) * r; V[..., 1] = c[1] - np.cos(a_) * r; Vv = V.reshape(-1, 3)
    m = nt.M('foulard', .9); e = m.attr('t'); q = m.mix(m.step(m.noise(20, 5, .6), .32, .70), (.105, .135, .185), (.190, .225, .275)); ra = m.add(m.mul(m.step(e, .10, .125), m.step(e, .20, .175)), m.mul(m.step(e, .80, .825), m.step(e, .90, .875))); q = m.mix(ra, q, m.mix(m.step(m.noise(34, 4), .35, .7), (.50, .45, .36), (.33, .29, .23)))
    q = m.mix(m.mul(m.step(m.noise(9, 6, .7), .52, .74), .45), q, (.115, .095, .075)); q = m.mix(m.mul(m.step(m.point(), .49, .43), .75), q, (.035, .040, .052)); q = m.mix(m.mul(m.step(m.point(), .52, .58), .30), q, (.36, .38, .40)); m.bump(m.noise(700, 2), .25, .0008); m.bump(m.noise(48, 4), .35, .0022); mf = m.out(q, .92)
    s.part('foulard', Vv, f, s.rigid(len(Vv)), mf, 900, sub=1, solid=.0022, attr={'t': np.repeat(t, n0, 0).ravel()}, scale=1.9)
    s.lathe_hat('lien', [(1, -.0005, -.0135, 0), (1, .0030, -.009, 0), (1, .0012, -.002, 0), (1, .0036, .004, 0), (1, .0010, .0095, 0), (1, -.0005, .0125, 0)], nt.fabric('lien', (.170, .205, .255), (.085, .110, .150), wear=.3, dirt=((.115, .095, .075), .45), folds=.4), ez + .003, tilt=.10, pad=.0035, tris=360, arc=lambda a: abs(a) > 1.16)
    s.extra['skirt'] = [round(zk, 3), 1]; s.finish(preview=os.environ['SHOTS'] + '/' + name)

def bead(s, pts, r, mat, name='boutons', tris=300, seg=10, bone=None, flat=.6, scale=1.4):
    """petites boules posées (boutons, pompons) ; pts : [(position, normale)]"""
    V, F = [], []
    for p, n in pts:
        n = norm(np.array(n, float)); u = norm(np.cross(n, [0, 0, 1])); w = np.cross(n, u); o = len(V); m = seg // 2
        for i in range(m + 1):
            a = np.pi / 2 * i / m
            for j in range(seg): b = 2 * np.pi * j / seg; V.append(np.array(p) + (u * np.cos(b) + w * np.sin(b)) * r * np.cos(a) + n * r * flat * np.sin(a))
        F += [[o + i * seg + j, o + i * seg + (j + 1) % seg, o + (i + 1) * seg + (j + 1) % seg, o + (i + 1) * seg + j] for i in range(m) for j in range(seg)]
    V = np.array(V); W = cloth.near(s.robe[0], s.robe[2], V, 6) if bone is None else s.rigid(len(V), bone); C = len(pts); k = (seg // 2 + 1) * seg; W = np.repeat(W.reshape(C, k, -1).mean(1), k, 0); return s.part(name, V, F, W, mat, tris, scale=scale)
def surf(s, V, F): return BVHTree.FromPolygons([Vector(p) for p in V], F)
def hit(T, o, d, far=1.): h = T.ray_cast(Vector(o), Vector(d).normalized(), far); return (np.array(h[0]), np.array(h[1])) if h[0] else (None, None)
def blank(s, mat, sigma=(3.2, 3.0), az=1.45, zlo=None, zhi=None, tris=700, keep=0, scale=1.9, name='visage', n=(56, 44), shape=None):
    """visage lisse : la peau du visage est remplacée par une nappe adoucie"""
    c, _ = s.head(); ez = s.eye[2]; ch = s.j('head')[2] - .012; z0, z1 = zlo or ez - .098, zhi or ez + .062; V, f, r0, A = facegrid(s, (-az, az), lambda a: (z0, z1), n, 0, sigma); rs = np.linalg.norm(V[..., :2] - c[:2], axis=-1); u = np.linspace(-1, 1, n[0])[:, None]; t = np.linspace(-1, 1, n[1])[None]; e = np.clip((1 - np.maximum(np.abs(u), np.abs(t))) / .22, 0, 1); e = e * e * (3 - 2 * e); r = r0 * (1 - e) + (rs * (1 - keep) + r0 * keep) * e + .0008
    if shape is not None: r = r + shape(A[:, None], V[..., 2] - ez) * e
    V[..., 0] = c[0] + np.sin(A)[:, None] * r; V[..., 1] = c[1] - np.cos(A)[:, None] * r; az_ = np.arctan2(s.B[:, 0] - c[0], -(s.B[:, 1] - c[1])); hd = R['w'][:, N['head']]; inn = (np.abs(az_) < az * .93) & (s.B[:, 2] > z0 + .008) & (s.B[:, 2] < z1 - .008) & (hd > .3); s.dele |= inn; Vv = V.reshape(-1, 3); W = cloth.near(s.B[mh.body_idx()], s.W[mh.body_idx()], Vv); s.faceV = V; return s.part(name, Vv, f, W, mat, tris, sub=1, scale=scale)
def tights(s, name, zone, ease, mat, tris, sub=1, sim=False, attr=None, scale=1, post=None, **k):
    """vêtement collant : faces du collant choisies par zone(centre, poids)"""
    F, _ = cloth.gfaces(['helper-tights']); fs = [f for f in F if zone(s.B[f].mean(0), s.W[f].mean(0))]; q, fs, w = cloth.compact(s.B, fs, s.W); n = cloth.vnormals(q, fs); e = ease(q, w) if callable(ease) else ease; q = q + n * np.asarray(e).reshape(-1, 1) if not np.isscalar(e) else q + n * e
    if sim:
        q, fs, w = cloth.subdiv(q, fs, w, 1); body = bl.mesh('_corps', s.pv, F); q = cloth.drape(name, q, fs, [body], k.pop('pin')(q, w), **k); bpy.data.objects.remove(body); sub = 0; w = cloth.smoothw(fs, w, 4)
    if post: q = post(q, fs, w)
    at = {a: f(q, w) for a, f in (attr or {}).items()}; s.last = (q, fs, w); return s.part(name, q, fs, w, mat, tris, sub=sub, attr=at, scale=scale)
WI = lambda *a: [N[x] for x in a]
ARMS, LEGS = ('upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r'), ('thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r', 'ball_l', 'ball_r')
def along_arm(s, q):
    """0 à l'épaule, 1 au poignet"""
    o = np.zeros(len(q))
    for i, p in enumerate(q):
        e = 'l' if p[0] > 0 else 'r'; a, b, c = s.j('upperarm_' + e), s.j('lowerarm_' + e), s.j('hand_' + e); L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b); t1 = (p - a) @ (b - a) / L1; t2 = (p - b) @ (c - b) / L2; o[i] = (t1 if t2 < 0 else L1 + t2) / (L1 + L2)
    return o
GOLD = lambda n='or': nt.metal(n, (.80, .56, .20), .30, (.22, .13, .05), .45)
SHOTS = os.environ['SHOTS'] + '/'
def collar(s, q, fs, w, mat, side=.10, back=.12, front=.11, gap=.10, sq=5, rows=9, cols=64, lift=.0045, tris=420, r0=None, solid=.003, name='col', wavy=0):
    """col plat posé sur les épaules : carré derrière, en pointe devant"""
    T = surf(s, q, fs); zn = q[:, 2].max(); k = q[:, 2] > zn - .012; cn = q[k].mean(0); nr = np.linalg.norm(q[k][:, :2] - cn[:2], axis=1).max(); V, R0 = [], []
    for i in range(cols):
        a = -np.pi / 2 + gap + (2 * np.pi - 2 * gap) * i / (cols - 1); d = np.array([np.cos(a), np.sin(a)]); lim = (side, back if d[1] > 0 else front); ro = (abs(d[0] / lim[0]) ** sq + abs(d[1] / lim[1]) ** sq) ** (-1 / sq); pr = None
        for j in range(rows):
            t = j / (rows - 1); r = nr * .93 + (ro - nr * .93) * t; p = cn[:2] + d * r; h, n = hit(T, (p[0], p[1], zn + .3), (0, 0, -1), .6); z = h[2] if h is not None else (pr if pr is not None else zn - .02)
            if pr is not None and z < pr - .035: z = pr - .035
            pr = z; V.append([p[0], p[1], z + lift + wavy * np.sin(i * 1.7) * t]); R0.append(t)
    F = [[i * rows + j, i * rows + j + 1, (i + 1) * rows + j + 1, (i + 1) * rows + j] for i in range(cols - 1) for j in range(rows - 1)]; V = np.array(V); V = cloth.lap(F, V, 2, k=.4); return s.part(name, V, F, cloth.near(q, w, V, 6), mat, tris, sub=1, solid=solid, attr={'r': R0}, scale=1.35)
def legstripe(s, wd=.13):
    def f(V, w):
        o = []
        for p in V: e = 'l' if p[0] > 0 else 'r'; a, b = s.j('thigh_' + e), s.j('foot_' + e); t = np.clip((a[2] - p[2]) / (a[2] - b[2]), -.3, 1.2); c = a + (b - a) * t; o.append(np.clip(1.6 - abs(np.arctan2(p[1] - c[1] - .012, abs(p[0]) - abs(c[0]))) / wd, 0, 1) * (abs(p[0]) > abs(c[0])))
        return np.array(o)
    return f
# ---------------------------------------------------------------- groom sans visage
def groom(name='groom'):
    s = Perso(name, dict(gender=1, ages={'child': .72, 'young': .28}, weight=.32), fore=.22, arms=.22, curl={'l': .20, 'r': .16}); red, gold = (.34, .022, .028), (.62, .42, .13); hip = s.j('thigh_l')[2]
    def trim(m, c): return m.mix(m.step(m.attr('trim'), .45, .55), c, gold)
    def jm():
        m = nt.M('drap rouge'); c = m.mix(m.step(m.noise(7, 5), .35, .7), red, tuple(x * .55 for x in red)); c = m.mix(m.mul(m.step(m.point(), .52, .6), .4), c, tuple(x * 1.6 + .03 for x in red)); c = m.mix(m.mul(m.step(m.noise(12, 6), .5, .75), .35), c, (.05, .02, .018)); c = trim(m, c); m.bump(m.noise(800, 2), .1, .0006); m.bump(m.noise(30, 4), .3, .004); return m.out(c, m.step(m.attr('trim'), .45, .55, .85, .4))
    zt = {}
    def rb():
        F, _ = cloth.gfaces(['helper-tights']); q, fs, w = None, None, None
    robe(s, 'veste', None, hip - .015, flare=.10, ease=.010, cut=.06, wave=.01, rows=4, frames=22, mass=.3, tension=25, bend=1.2, shrink=-.02, collar=.014, tris=2300, armease=.004, sleeve=.97, kmax=.35)
    q, fs, w = s.robe; al = along_arm(s, q); arm = w[:, WI(*ARMS)].sum(1); zn = q[:, 2].max(); zb = q[arm < .3][:, 2].min(); tr = np.maximum.reduce([np.clip(1.8 - np.abs(al - .80) / .016, 0, 1) * (arm > .6), np.clip(1.8 - np.abs(al - .875) / .008, 0, 1) * (arm > .6), np.clip(1 - (zn - q[:, 2]) / .012, 0, 1), np.clip(1 - (q[:, 2] - zb) / .012, 0, 1) * (arm < .3), np.clip(1 - np.abs(q[:, 0]) / .0055, 0, 1) * (q[:, 1] < s.j('spine_03')[1]) * (arm < .3) * .9]); o = s.parts[-1]['o']; x = o.data.attributes.new('trim', 'FLOAT', 'POINT'); x.data.foreach_set('value', tr.astype(np.float32)); o.data.materials.clear(); o.data.materials.append(jm())
    T = surf(s, q, fs); pts = []
    for i in range(5):
        z = zb + .035 + (zn - .075 - zb) * i / 4
        for e in (-1, 1):
            p, n = hit(T, (e * (.030 + .010 * i), -1, z), (0, 1, 0), 2.)
            if p is not None: pts.append((p, n if n[1] < 0 else -n))
    bead(s, pts, .0085, GOLD(), tris=420)
    # épaulettes
    for e in (-1, 1):
        c = s.j('upperarm_l' if e > 0 else 'upperarm_r'); g = []
        for i in range(9):
            for j in range(5): p, n = hit(T, (c[0] - e * .045 + e * .085 * i / 8, c[1] - .022 + .044 * j / 4, c[2] + .5), (0, 0, -1), 1.); g.append(p + n * .004 if p is not None else g[-1])
        g = np.array(g); f = [[i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j] for i in range(8) for j in range(4)]; s.part('epaulette', g, f, cloth.near(q, w, g), GOLD('galon'), 60, sub=1, solid=.004)
    s.mhc('male_elegantsuit01', nt.recol('pantalon', (.045, .04, .05), .05, gain=1, extra=lambda m, c: m.mix(m.step(m.attr('bande'), .35, .5), c, gold)), 1300, comp=[1353], attr={'bande': legstripe(s)}, hide=False, keep=lambda q, f: q[:, 2].max() < zb + .035, sub=2, post=lambda V, F, w: V - cloth.vnormals(V, F) * (.011 * np.clip((V[:, 2] - zb + .03) / .03, 0, 1))[:, None]); s.mhc('shoes03', nt.recol('soulier', (.03, .028, .03), .06, .25), 520, hide=False)
    hidebody(s, -1, neck=-.03)
    s.hairs('short04', (.35, .27, .22)); c, _ = s.head(); zh = s.eye[2] + .052
    pk = nt.skin('visage', M1, tint=(.98, .93, .90), pale=.45, palec=(.60, .50, .44), blotch=.2, rough=.42, scalp=(.03, .022, .018))
    def vis():
        m = nt.M('visage lisse', .4); q = m.mix(m.step(m.noise(9, 4), .3, .7), (.50, .335, .265), (.56, .40, .33)); q = m.mix(m.mul(m.step(m.noise(28, 5), .5, .75), .22), q, (.44, .25, .21)); m.bump(m.voro(700), .1, .0004); return m.out(q, .42)
    blank(s, vis(), sigma=(2.6, 2.3), keep=.12, zhi=zh + .02); s.skin(pk, tete=1000, mains=10); W = R['w']; ha = W[:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1); g = [f for f in s.F if ha[f].mean() > .55]; qg, Fg, wg = cloth.compact(s.B + cloth.vnormals(s.B, s.F) * .0012, g, s.W); s.part('gants', qg, Fg, wg, nt.fabric('coton', (.62, .60, .56), dirt=((.25, .2, .17), .3)), 760, sub=1)
    s.parts = [p for p in s.parts if p['name'] != 'mains']
    m = nt.M('calot'); z = m.xyz(m.obj())[2]; X = m.attr('bord'); cc = m.mix(m.step(m.noise(9, 5), .35, .7), red, tuple(x * .55 for x in red)); cc = m.mix(m.step(X, .4, .6), cc, gold); m.bump(m.noise(700, 2), .12, .0006)
    s.lathe_hat('calot', [(1, .003, -.004, 0), (1, .006, 0, 0), (1, .0065, .012, 0), (1, .005, .014, .1), (1, .008, .048, .5), (1, .0085, .052, .6), (.97, .004, .058, .8), (.6, 0, .060, 1), (.02, 0, .061, 1)], m.out(cc, .8), zh, tilt=-.14, pad=.0, tris=480, shift=(.004, 0, 0)); o = s.parts[-1]['o']; q = bl.coords(o); zz = q[:, 2] - (zh - .14 * (q[:, 1] - c[1])); x = o.data.attributes.new('bord', 'FLOAT', 'POINT'); x.data.foreach_set('value', ((zz < .013) | ((zz > .047) & (zz < .056))).astype(np.float32))
    bead(s, [((c[0] + .004, c[1], zh + .062), (0, 0, 1))], .010, GOLD('or2'), 'bouton', 40, bone='head')
    s.finish(preview=SHOTS + name)
# ---------------------------------------------------------------- orphelins noyés, 1911
def algue(s, T, starts, mat, L=(.25, .5), w=.010, seed=0, tris=500, base=None):
    r = np.random.RandomState(seed); V, F = [], []
    for (x, y, z) in starts:
        n = 16; ln = r.uniform(*L); p = np.array([x, y, z], float); o = len(V); a0 = np.arctan2(p[1], p[0]); wob = r.rand(3) * 6
        for i in range(n + 1):
            t = i / n; zz = z - ln * t; a = a0 + .16 * np.sin(t * 5 + wob[0]) + .06 * np.sin(t * 13 + wob[1]); d = np.array([np.cos(a), np.sin(a), 0]); c = np.array([0, s.j('spine_03')[1] * .5, zz]); h, nn = hit(T, c + d * .5, -d, .5); rr = (np.linalg.norm(h[:2] - c[:2]) if h is not None else np.nan); rr = rr + .004 if rr == rr else (pr if i else np.hypot(x, y)); pr = rr; q = c + d * rr; tg = np.array([-np.sin(a), np.cos(a), 0]); ww = w * (1 - .6 * t) * (1 + .25 * np.sin(t * 30 + wob[2]))
            for k, e in enumerate((-1, 0, 1)): V.append(q + tg * e * ww + d * (.003 * (k == 1) + .003 * np.sin(t * 24 + e)))
        F += [[o + i * 3 + j, o + i * 3 + j + 1, o + i * 3 + j + 4, o + i * 3 + j + 3] for i in range(n) for j in range(2)]
    V = np.array(V); W = cloth.near(base[0], base[1], V, 6); s.part('algues', V, F, W, mat, tris, sub=1)
def noye(name, girl=1, seed=0):
    s = Perso(name, dict(gender=0 if girl else 1, ages={'child': .92, 'baby': .08}, weight=.30, extra={'head/head-fat-decr': .4}), fore=.20, arms=.24, curl={'l': .34, 'r': .28}); zk = .37 if girl else .45
    navy = (.050, .085, .105); mt = nt.fabric('serge', navy, (.022, .040, .050), wet=.28, dirt=((.055, .075, .045), .55), hem=((.035, .04, .025), .30, .62, .6), folds=.35, seed=seed)
    robe(s, 'blouse', mt, zk, flare=.30 if girl else .16, ease=.016, wave=.10, nw=6 + seed, mass=.45, tension=5, bend=.05, shrink=-.16, tris=2500, sleeve=.86, armease=.004); q, fs, w = s.robe; T = surf(s, q, fs)
    # col marin
    zn = q[:, 2].max(); m = nt.M('col'); e = m.attr('r'); cc = m.mix(m.step(m.noise(8, 5), .35, .7), (.36, .38, .34), (.48, .49, .44)); ln = m.add(m.mul(m.step(e, .70, .73), m.step(e, .80, .77)), m.mul(m.step(e, .85, .88), m.step(e, .95, .92))); cc = m.mix(ln, cc, navy); cc = m.mix(m.mul(m.step(m.noise(12, 5), .5, .72), .5), cc, (.12, .14, .09)); m.bump(m.noise(40, 4), .3, .003); collar(s, q, fs, w, m.out(cc, m.step(m.noise(11, 4), .35, .7, .3, .6)), side=.104, back=.125, front=.115, lift=.0095, tris=900, solid=.0035)
    hidebody(s, zk + .10, neck=-.05); s.mhc('shoes03', nt.recol('soulier', (.05, .045, .04), .06, .3, dirt=((.08, .09, .05), .5)), 420, hide=False)
    lips = lambda m, c: m.mix(m.mul(m.step(m.noise(60, 4), .55, .8), .4), c, (.25, .36, .36))
    s.hairs('long01' if girl else 'short03', (.26, .27, .22) if girl else (.36, .34, .27)); s.skin(nt.skin('peau', browed(F1 if girl else M1, 'eyebrow009' if girl else 'eyebrow010', (.10, .10, .08), tilt=.28, k=.8), tint=(.72, .92, .98), pale=.38, palec=(.40, .48, .49), blotch=.5, blotchc=(.20, .30, .34), dirt=((.10, .13, .09), .25), sat=.55, rough=.30, extra=lips, scalp=(.025, .028, .022)), tete=1500, mains=760, jambes=600); s.eyes('ice_eye')
    al = nt.M('algue'); ac = al.mix(al.step(al.noise(30, 4), .35, .7), (.035, .055, .018), (.085, .095, .030)); al.bump(al.noise(60, 4), .5, .003); st = [(np.cos(a) * .10, np.sin(a) * .075 + s.j('spine_03')[1], z) for a, z in ((-2.0, zn - .075), (-1.0, zn - .10), (.3, zn - .09), (2.9, zn - .08), (1.7, zn - .06), (-1.6, zn - .16))]; algue(s, T, st[:5 if girl else 6], al.out(ac, .22), seed=seed + 1, base=(q, w))
    s.extra['skirt'] = [round(zk, 3), .8]; s.finish(preview=SHOTS + name)
# ---------------------------------------------------------------- galibots
def cylhat(s): pass
def galibot(name='galibot', seed=0):
    s = Perso(name, dict(gender=1, ages={'child': .95, 'baby': .05}, weight=.35, extra={'head/head-fat-decr': .3}), fore=.26, arms=.27, curl={'l': .30, 'r': .34}); coal = (.016, .015, .015); zg = s.j('neck_01')[2]
    dk = dict(dirt=(coal, .80, 7), wear=.45)
    s.mhc('male_casualsuit05', nt.recol('veste', (.125, .115, .105), .085, hem=(coal, .55, .95, .6), **dk), 2300, comp=[1265, 235], inflate=.009); s.mhc('male_casualsuit05', nt.recol('chemise', (.30, .28, .25), .12, **dk), 420, comp=[1809], inflate=.003); s.mhc('male_worksuit01', nt.recol('pantalon', (.105, .085, .065), .24, hem=(coal, .05, .5, .8), **dk), 1000, comp=[2492], hide=False, keep=lambda q, f: q[:, 2].max() < s.j('spine_01')[2] + .02, inflate=.004); s.mhc('shoes01', nt.recol('galoche', (.11, .075, .05), .20, .6, dirt=(coal, .8)), 520)
    s.dele |= ~((s.B[:, 2] > zg - .10) | (R['w'][:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1) > .4))
    q, F, w = cloth.compact(s.B, cloth.gfaces(['helper-tights'])[0], s.W); s.robe = (q, F, w)
    # foulard
    c, _ = s.head(); zc = zg + .028; A = np.linspace(0, 2 * np.pi, 40, endpoint=False); nk = s.B[(np.abs(s.B[:, 2] - zc) < .015) & (R['w'][:, N['neck_01']] > .3)]; cn = nk.mean(0); rn = np.linalg.norm(nk[:, :2] - cn[:2], axis=1).max(); V = []; rr = np.random.RandomState(5)
    for i, a in enumerate(A):
        for j in range(10): b = 2 * np.pi * j / 10; r = rn + .014 + .013 * np.cos(b) + .004 * np.sin(a * 5 + b); V.append([cn[0] + np.cos(a) * r, cn[1] + np.sin(a) * r * 1.05 - .004, zc - .006 + .017 * np.sin(b) + .012 * np.sin(a) * 1.2 + .003 * np.sin(a * 7 + b * 2)])
    F = [[i * 10 + j, ((i + 1) % 40) * 10 + j, ((i + 1) % 40) * 10 + (j + 1) % 10, i * 10 + (j + 1) % 10] for i in range(40) for j in range(10)]; V = np.array(V); W = cloth.near(s.B[mh.body_idx()], s.W[mh.body_idx()], V, 8); s.part('foulard', V, F, W, nt.fabric('foulard', (.30, .045, .035), dirt=(coal, .7), folds=.5), 420, sub=1)
    s.hairs('short04', (.45, .36, .28)); face = lambda m, c: m.mix(m.mul(m.step(m.xyz()[2], s.eye[2] - .02, s.eye[2] - .075), .35), c, coal)
    s.skin(nt.skin('peau', browed(M1, 'eyebrow010', (.05, .04, .035), tilt=.22), tint=(.95, .86, .80), dirt=(coal, .90, 11), blotch=.6, blotchc=(.07, .06, .055), rough=.55, extra=face, scalp=(.02, .016, .014)), tete=1500, mains=760); s.eyes('brownlight_eye')
    zh = s.eye[2] + .048; s.lathe_hat('barrette', [(1, .034, -.010, .3), (1, .035, -.006, .3), (1, .010, .002, 0), (1, .009, .010, 0), (1.0, .010, .034, .1), (.90, .006, .066, .4), (.62, 0, .088, .7), (.28, 0, .097, 1), (.01, 0, .099, 1)], nt.leather('cuir bouilli', (.085, .060, .042), .42), zh, tilt=-.05, pad=.001, tris=700, noise=.0015); 
    p0 = np.array([0, c[1] - s.ring(zh, 0, -.05)[3].max() * 1.0, zh + .034]); y = min(v[1] for v in bl.coords(s.parts[-1]['o']) if abs(v[0]) < .01 and v[2] > zh + .02)
    lampe(s, (0, y - .002, zh + .040)); s.extra['meta'] = {'lampe': [0, round(float(zh + .040), 4), round(float(y - .055), 4)]}; s.finish(preview=SHOTS + name)
def tubey(prof, n=20):
    """solide de révolution d'axe -y : [(rayon, y)]"""
    V = [[r * np.cos(a), y, r * np.sin(a)] for r, y in prof for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]; F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(prof) - 1) for j in range(n)]; return np.array(V, float), F
def lampe(s, p, k=1):
    """petite lampe à carbure du casque"""
    V, F = tubey([(.001, .0), (.013, 0), (.014, -.012), (.012, -.020), (.008, -.022), (.012, -.026), (.024, -.036), (.027, -.043), (.025, -.043), (.010, -.029), (.001, -.028)]); s.part('lampe', V * k + np.array(p), F, s.rigid(len(V)), nt.metal('laiton', (.62, .44, .18), .3), 260, scale=1.6)
# ---------------------------------------------------------------- pantins
def face_pantin(clown=0):
    im = Image.new('RGBA', (768, 768), (0, 0, 0, 0)); d = ImageDraw.Draw(im); K = (30, 20, 18, 255); red = (150, 28, 24, 255)
    for e in (-1, 1):
        x = 384 + e * 150; d.ellipse((x - 66, 262, x + 66, 352), fill=(226, 214, 190, 255), outline=K, width=9); d.ellipse((x - 34 - e * 4, 272, x + 34 - e * 4, 342), fill=(46, 74, 78, 255)); d.ellipse((x - 17 - e * 4, 289, x + 17 - e * 4, 325), fill=K); d.ellipse((x - 14, 284, x - 2, 298), fill=(240, 236, 226, 255)); d.arc((x - 92, 176, x + 92, 296), 200, 340, fill=K, width=15)
        for q in range(4): a = np.radians(205 + q * 14 if e < 0 else 335 - q * 14); d.line((x + 66 * np.cos(a), 306 + 45 * np.sin(a), x + 92 * np.cos(a), 306 + 70 * np.sin(a)), fill=K, width=6)
        if clown and e > 0: d.polygon([(x, 372), (x - 17, 420), (x, 438), (x + 17, 420)], fill=K)
        d.ellipse((384 + e * 215 - 62, 420, 384 + e * 215 + 62, 530), fill=(170, 44, 36, 150 if not clown else 90))
    d.polygon([(384, 556), (326, 540), (290, 562), (340, 596), (384, 604), (428, 596), (478, 562), (442, 540)], fill=red); d.line((286, 564, 482, 564), fill=K, width=6)
    for e in (-1, 1): d.line((384 + e * 104, 552, 384 + e * 96, 768), fill=K, width=8)
    im = im.filter(ImageFilter.GaussianBlur(1.4)); f = TMP + f'pantin{clown}.png'; im.save(f); return f
def pantin(name, pierrot=0, seed=0):
    s = Perso(name, dict(gender=0, ages={'child': 1}, weight=.25, extra={'head/head-fat-decr': .5}), fore=.30, arms=.30, legs=.07, curl={'l': .20, 'r': .20}); c, _ = s.head(); ez, ex = s.eye[2], abs(s.eye[0]); dark, lt = (.17, .085, .040), (.44, .265, .140); fimg = face_pantin(pierrot)
    def paint(m, q):
        if pierrot: q = m.mix(m.mul(m.step(m.noise(26, 6, .65), .72, .45), .88), q, (.60, .57, .50))
        i, a = m.front(fimg, -ex * 2.55, ex * 2.55, ez - .098, ez + .052); q = m.mix(m.mul(a, m.step(m.noise(60, 5), .80, .55)), q, i); X = m.xyz(); h = m.step(m.add(m.mul(m.math('SUBTRACT', X[1], c[1]), .75), m.math('SUBTRACT', X[2], ez)), .044, .048); return m.mix(h, q, (.035, .020, .014) if not pierrot else (.02, .02, .022))
    wd = nt.wood('tilleul', lt, dark, .34, paint=paint, scale=7); wl = nt.wood('membre', lt, dark, .38, scale=7)
    # membres de bois : segments amincis aux articulations, boules
    J = [('lowerarm', .030), ('hand', .020), ('calf', .040), ('foot', .030)]; pin = [(s.j(f'{n}_{e}'), r * .8, f'{n}_{e}') for n, r in J for e in 'lr']
    B0 = s.B.copy()
    for p, r, n in pin:
        d = np.linalg.norm(s.B - p, axis=1); ax = norm(s.JB[N[n]] - s.JB[R['parent'][N[n]]]); t = (s.B - p) @ ax; cc = p + t[:, None] * ax; k = np.exp(-(t / .013) ** 2) * (d < .09) * .62; s.B = s.B * (1 - k)[:, None] + cc * k[:, None]
    W = R['w']; hd = W[:, WI('head')].sum(1); fo = W[:, [i for n, i in N.items() if n.startswith(('lowerarm', 'hand') + FING)]].sum(1); lg = W[:, WI(*[l for l in LEGS if not l.startswith('thigh')])].sum(1); w1 = np.zeros_like(s.W); w1[np.arange(len(W)), s.W.argmax(1)] = 1; s.W = np.where((fo + lg)[:, None] > .5, w1, s.W); s.dele |= ~((hd > .55) | (fo > .6) | (lg > .5))
    V, f, r0, A = facegrid(s, (-1.2, 1.2), lambda a: (ez - .092, ez + .062), (60, 52), 0, (1.6, 1.4)); blank(s, wd, sigma=(1.9, 1.7), az=1.3, tris=900, n=(64, 52), shape=lambda a, z: .010 * np.exp(-(a / .10) ** 2 - ((z + .030) / .016) ** 2) - .0025 * np.exp(-((np.abs(a) - .42) / .16) ** 2 - ((z - .004) / .018) ** 2))
    s.skin(wd, tete=700, mains=800, bras=500, jambes=700)
    for p in s.parts:
        if p['name'] in ('mains', 'bras', 'jambes'): p['o'].data.materials.clear(); p['o'].data.materials.append(wl)
    for p, r, n in pin:
        g = [[np.cos(a) * np.sin(b), np.sin(a) * np.sin(b), np.cos(b)] for b in np.linspace(0, np.pi, 9) for a in np.linspace(0, 2 * np.pi, 14, endpoint=False)]; F = [[i * 14 + j, i * 14 + (j + 1) % 14, (i + 1) * 14 + (j + 1) % 14, (i + 1) * 14 + j] for i in range(8) for j in range(14)]; s.part('boule', np.array(g) * r * .82 + p, F, s.rigid(len(g), n), wl, 70)
    s.B = B0; fl = (.62, .10, .07); pal = [(.40, .035, .040), (.055, .13, .15), (.50, .40, .20)]
    def arl():
        if pierrot: return nt.fabric('satin blanc', (.58, .56, .51), (.44, .42, .38), rough=.55, dirt=((.22, .18, .14), .5), folds=.4)
        m = nt.M('losanges'); X = m.xyz(); u = m.mul(m.math('ARCTAN2', X[0], m.mul(X[1], -1)), 1.6); v = m.mul(X[2], 13); a = m.math('FLOOR', m.add(u, v)); b = m.math('FLOOR', m.math('SUBTRACT', v, u)); k = m.math('PINGPONG', m.add(a, m.mul(b, 1)), 3); q = m.mix(m.step(k, .5, .6), pal[0], pal[2]); q = m.mix(m.step(k, 1.5, 1.6), q, pal[1]); fa = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.add(u, v)), .5)); fb = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('SUBTRACT', v, u)), .5)); e = m.step(m.math('MAXIMUM', fa, fb), .455, .475); q = m.mix(e, q, (.42, .30, .12)); q = m.mix(m.mul(m.step(m.noise(8, 6), .42, .72), .65), q, (.06, .04, .035)); m.bump(m.noise(700, 2), .1, .0006); m.bump(m.noise(26, 4), .3, .005); return m.out(q, .7)
    mt = arl(); hip = s.j('thigh_l')[2]; robe(s, 'pourpoint', mt, hip - (.10 if pierrot else .055), flare=.45 if pierrot else .34, ease=.018 if pierrot else .009, cut=.08, wave=.14, nw=8, rows=7, frames=34, mass=.2, tension=9, bend=.2, shrink=-.10 if pierrot else -.04, sleeve=.93 if pierrot else .56, armease=.016 if pierrot else .008, tris=2100, kmax=.6); q, fs, w = s.robe
    kn = s.j('calf_l')[2]; tights(s, 'culotte', lambda p, w: p[2] < hip + .10 and p[2] > kn - (.09 if pierrot else .0) and w[WI(*ARMS)].sum() < .3, lambda q, w: .002 + (.030 if not pierrot else .020) * np.clip(np.sin(np.clip((hip - .035 - q[:, 2]) / (hip - .035 - kn), 0, 1) * np.pi), 0, 1) ** .7, mt if pierrot else nt.fabric('culotte', (.055, .12, .14), dirt=((.05, .04, .035), .5), folds=.4), 800, sub=1)
    # collerette
    zn = q[:, 2].max(); k = q[:, 2] > zn - .012; cn = q[k].mean(0); rn = np.linalg.norm(q[k][:, :2] - cn[:2], axis=1).max(); V = []; na = 150; rows = 7; big = .085 if pierrot else .060; nf = 13 if pierrot else 17
    for i in range(na):
        a = 2 * np.pi * i / na
        for j in range(rows): t = j / (rows - 1); r = rn * .80 + big * t; V.append([cn[0] + np.cos(a) * r, cn[1] + np.sin(a) * r * .95, zn - .004 + (.016 * t ** .7) * np.sin(a * nf) - .030 * t ** 1.6 + .014])
    F = [[i * rows + j, ((i + 1) % na) * rows + j, ((i + 1) % na) * rows + j + 1, i * rows + j + 1] for i in range(na) for j in range(rows - 1)]; V = np.array(V); W = cloth.near(q, w, V, 8); s.part('collerette', V, F, W, nt.fabric('dentelle', (.60, .55, .45), dirt=((.25, .18, .12), .5), folds=.2), 1000, solid=.0015, scale=1.1)
    T = surf(s, q, fs); pts = []
    for i in range(4):
        z = zn - .10 - i * (.075 if pierrot else .06); p, n = hit(T, (0, -1, z), (0, 1, 0), 2.); p is not None and pts.append((p, n if n[1] < 0 else -n))
    bead(s, pts, .021 if pierrot else .011, nt.fabric('pompon', (.030, .028, .03) if pierrot else (.50, .34, .12), folds=.6), 'pompons', 260, flat=.9); s.mhc('shoes03', nt.recol('chausson', (.32, .04, .04) if not pierrot else (.05, .045, .05), .06, .45), 420, hide=False)
    if pierrot: s.lathe_hat('calotte', [(1, .004, -.004, 0), (1, .006, .004, 0), (1, .004, .024, 0), (.86, 0, .052, .3), (.5, 0, .072, .7), (.02, 0, .077, 1)], nt.fabric('calotte', (.022, .021, .024), rough=.8), ez + .040, tilt=.10, pad=.001, tris=300, hair=False)
    else:
        zh = ez + .046; s.lathe_hat('bicorne', [(1, .003, -.004, 0), (1, .006, .002, 0), (1.02, .012, .026, .1), (.92, .004, .058, .4), (.5, 0, .076, .8), (.02, 0, .080, 1)], nt.fabric('chapeau', (.26, .03, .035), dirt=((.05, .03, .03), .5)), zh, tilt=-.04, pad=.001, tris=300, hair=False)
        for e in (-1, 1): pth = [(e * .035, c[1], zh + .055), (e * .075, c[1] - .004, zh + .085), (e * .115, c[1] - .008, zh + .082), (e * .145, c[1] - .012, zh + .045), (e * .152, c[1] - .014, zh + .005)]; V, F = tube(pth, [.036, .030, .022, .013, .005], 12, 4); s.part('corne', V, F, s.rigid(len(V)), nt.fabric('corne', (.26, .03, .035) if e < 0 else (.055, .13, .15), dirt=((.05, .03, .03), .5)), 150, sub=1); bead(s, [((e * .152, c[1] - .014, zh - .006), (0, -1, 0)), ((e * .152, c[1] - .014, zh - .006), (0, 1, 0))], .010, GOLD('grelot'), 'grelot', 70, bone='head', flat=1)
    s.extra['skirt'] = [round(hip - .08, 3), .5]; s.extra['meta'] = {'fils': 1}; s.finish(preview=SHOTS + name)
def tube(P, r, n=10, sub=3):
    """tuyau le long d'une ligne brisée adoucie"""
    P = np.array(P, float); t = np.linspace(0, len(P) - 1, (len(P) - 1) * sub + 1); from_ = np.arange(len(P)); 
    def cr(X):
        X = np.asarray(X, float).reshape(len(P), -1); o = []
        for u in t:
            i = min(int(u), len(P) - 2); f = u - i; a, b, c, d = X[max(0, i - 1)], X[i], X[i + 1], X[min(len(P) - 1, i + 2)]; o.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
        return np.array(o)
    Q = cr(P); rr = np.interp(t, from_, r) if not np.isscalar(r) else np.full(len(t), r); V = []; u0 = None
    for i in range(len(Q)):
        d = norm(Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]); u0 = norm(np.cross(d, [0, 1, .01])) if u0 is None else norm(u0 - d * (u0 @ d)); w0 = np.cross(d, u0)
        for j in range(n): a = 2 * np.pi * j / n; V.append(Q[i] + (u0 * np.cos(a) + w0 * np.sin(a)) * rr[i])
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(Q) - 1) for j in range(n)]; V += [Q[0], Q[-1]]; m = len(V); F += [[j, m - 2, (j + 1) % n] for j in range(n)] + [[(len(Q) - 1) * n + (j + 1) % n, m - 1, (len(Q) - 1) * n + j] for j in range(n)]; return np.array(V), F
# ---------------------------------------------------------------- les deux joueurs
def corps(name, girl, age=None, **k): return Perso(name, dict(gender=0 if girl else 1, ages=age or {'young': 1}, height=.52, weight=.42 if girl else .52, muscle=.5 if girl else .55, **k), fore=.24, arms=.25, curl={'l': {'all': .36, 'thumb': .3}, 'r': {'all': [1.0, 1.35, .9], 'thumb': [.45, .95, .9]}})
def visage(s, girl, hair, htint, brow='eyebrow001', bt=(.12, .08, .055), eye='brown_eye', skin=None, tete=1500, mains=900, under=.055, scalp=None, **k): s.hairs(hair, htint, under=under); s.skin(nt.skin('peau', browed(skin or (F2 if girl else M2), brow, bt, k=.85), tint=(1, .95, .90), rough=.50, blotch=.12, blotchc=(.55, .28, .24), scalp=scalp or tuple(x * .10 for x in htint)), tete=tete, mains=mains, **k); s.eyes(eye)
def jean(s, c, zmax, post=0): return s.mhc('male_casualsuit05', nt.recol('jean', c, .20, .9, wear=.5, dirt=(tuple(x * .4 for x in c), .4), hem=((.05, .04, .03), .03, .22, .5)), 1000, comp=[2562], hide=False, keep=lambda q, f: q[:, 2].max() < zmax)
def souliers(s, n, c, mean, rough=.5): return s.mhc(n, nt.recol('soulier', c, mean, rough, dirt=((.05, .04, .03), .5)), 520, hide=False)
def bonnet(s, c, z=.036): s.lathe_hat('bonnet', [(1, .007, -.020, 0), (1, .011, -.012, 0), (1, .012, .014, 0), (1, .007, .021, 0), (1, .009, .040, .05), (.94, .007, .072, .3), (.72, 0, .102, .6), (.36, 0, .118, .9), (.01, 0, .121, 1)], nt.knit('bonnet', c), s.eye[2] + z, tilt=-.16, pad=.001, tris=620, noise=.0012)
def cloche(s, c, rub, z=.030):
    zh = s.eye[2] + z; m = nt.M('cloche'); r = m.attr('ruban'); q = m.mix(m.step(m.noise(9, 5), .35, .7), tuple(x * .55 for x in c), c); q = m.mix(m.step(r, .4, .6), q, rub); m.bump(m.noise(600, 3), .15, .0008); m.bump(m.noise(20, 4), .2, .003); s.lathe_hat('cloche', [(1, .040, -.034, .15), (1, .036, -.028, .15), (1, .012, -.008, 0), (1, .009, .000, 0), (1, .010, .022, 0), (1, .006, .052, .1), (.93, .003, .088, .3), (.72, 0, .114, .6), (.36, 0, .130, .9), (.01, 0, .133, 1)], m.out(q, .9), zh, tilt=-.16, pad=.002, tris=620, noise=.002); o = s.parts[-1]['o']; p = bl.coords(o); cy = s.head()[0][1]; dz = p[:, 2] - (zh - .16 * (p[:, 1] - cy)); x = o.data.attributes.new('ruban', 'FLOAT', 'POINT'); x.data.foreach_set('value', ((dz > -.004) & (dz < .024)).astype(np.float32))
def visiere(s, z, tilt, mat, w=.055, a0=1.05, drop=.012, pad=.004, name='visière', tris=160):
    c, a, d, r = s.ring(z, pad, tilt); A = np.linspace(-a0, a0, 25); V = []
    for q in A:
        dd = np.array([np.sin(q), -np.cos(q)]); rr = np.interp((np.arctan2(dd[1], dd[0])) % (2 * np.pi), a, r, period=2 * np.pi); L = w * max(0, np.cos(q / a0 * np.pi / 2)) ** .55
        for j in range(5): t = j / 4; p = c[:2] + dd * (rr - .004 + L * t); V.append([p[0], p[1], z + (p[1] - c[1]) * tilt - drop * t ** 1.4])
    F = [[i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j] for i in range(24) for j in range(4)]; return s.part(name, np.array(V), F, s.rigid(len(V)), mat, tris, sub=1, solid=.004)
def gavroche(s, c, z=.046): zh = s.eye[2] + z; m = nt.fabric('tweed', c, tuple(x * .5 for x in c), weave=420, folds=.25); s.lathe_hat('casquette', [(1, .002, -.006, 0), (1, .005, .004, 0), (1, .020, .016, .1), (1, .030, .030, .2), (.97, .024, .046, .4), (.72, .0, .062, .7), (.3, 0, .069, .9), (.01, 0, .070, 1)], m, zh, tilt=-.10, pad=.001, tris=460, noise=.004); visiere(s, zh - .002, -.10, m)
def suroit(s, mat, z=.034): s.lathe_hat('suroit', [(1, .064, -.046, .25), (1, .060, -.040, .25), (1, .022, -.010, .1), (1, .008, .004, 0), (1, .008, .022, 0), (.97, .008, .058, .1), (.80, .003, .090, .5), (.45, 0, .110, .8), (.01, 0, .117, 1)], mat, s.eye[2] + z, tilt=-.22, pad=.002, tris=640, noise=.002)
def casque(s, c, z=.046):
    zh = s.eye[2] + z; s.lathe_hat('casque', [(1, .030, -.010, .3), (1, .031, -.006, .3), (1, .011, .002, 0), (1, .010, .012, 0), (1.0, .011, .036, .1), (.92, .008, .070, .4), (.64, 0, .094, .7), (.28, 0, .104, 1), (.01, 0, .106, 1)], nt.plain('casque', c, .38, .3, .12, 22), zh, tilt=-.05, pad=.002, tris=620); y = min(v[1] for v in bl.coords(s.parts[-1]['o']) if abs(v[0]) < .01 and v[2] > zh + .025); lampe(s, (0, y - .002, zh + .044), 1.1); s.extra['meta'] = {'lampe': [0, round(float(zh + .044), 4), round(float(y - .06), 4)]}
def foulard(s, mat, dz=.0, r=.016, k=1.1, ends=0, base=None, tris=520):
    zg = s.j('neck_01')[2]; zc = zg + .030 + dz; b = mh.body_idx(); nk = s.B[b][(np.abs(s.B[b][:, 2] - zc) < .015) & (R['w'][b][:, N['neck_01']] > .3)]; cn = nk.mean(0); rn = np.linalg.norm(nk[:, :2] - cn[:2], axis=1).max(); V = []; na, nb_ = 56, 14
    for i in range(na):
        a = 2 * np.pi * i / na
        for j in range(nb_): b = 2 * np.pi * j / nb_; rr = r * (1 + .22 * np.sin(b * 3 + a * 2) + .10 * np.sin(b * 5 - a * 3)); q = rn + r * k + rr * np.cos(b) * .9; V.append([cn[0] + np.cos(a) * q, cn[1] + np.sin(a) * q * 1.05 - .004, zc - .008 + rr * 1.45 * np.sin(b) + .014 * np.sin(a) + .004 * np.sin(a * 5 + b)])
    F = [[i * nb_ + j, ((i + 1) % na) * nb_ + j, ((i + 1) % na) * nb_ + (j + 1) % nb_, i * nb_ + (j + 1) % nb_] for i in range(na) for j in range(nb_)]; V = np.array(V); W = cloth.near(s.B[mh.body_idx()], s.W[mh.body_idx()], V, 8); s.part('foulard', V, F, W, mat, tris, sub=1, scale=1.1)
def capuche(s, mat, q, fs, w, tris=620):
    """capuche rabattue : bourrelet autour du cou, large derrière"""
    zn = q[:, 2].max(); k = q[:, 2] > zn - .014; cn = q[k].mean(0); rn = np.linalg.norm(q[k][:, :2] - cn[:2], axis=1).mean(); V = []; na, nb_ = 60, 16
    for i in range(na):
        a = 2 * np.pi * i / na; bk = .5 + .5 * np.sin(a); bk = bk * bk * (3 - 2 * bk); r1, r2 = .013 + .030 * bk, .017 + .062 * bk
        for j in range(nb_): b = 2 * np.pi * j / nb_; f = 1 + .10 * np.sin(b * 4 + a * 3) * bk; V.append([cn[0] + np.cos(a) * (rn * .98 + r1 * (1 + np.cos(b) * f)), cn[1] + np.sin(a) * (rn * .98 + r1 * (1 + np.cos(b) * f)), zn - .012 - .030 * bk + r2 * np.sin(b) * f + .020 * bk * np.cos(b) * -1])
    F = [[i * nb_ + j, ((i + 1) % na) * nb_ + j, ((i + 1) % na) * nb_ + (j + 1) % nb_, i * nb_ + (j + 1) % nb_] for i in range(na) for j in range(nb_)]; V = np.array(V); s.part('capuche', V, F, cloth.near(q, w, V, 10), mat, tris, sub=1)
def manteau(s, mat, hem, bt=None, col=None, n=4, two=0, z0=.10, bx=.0, br=.010, **k):
    """manteau drapé, boutons devant"""
    a = dict(flare=.26, ease=.016, wave=.05, nw=6, mass=.35, tension=14, bend=.5, shrink=-.05, tris=2600, sleeve=.97, armease=.010, collar=.010, frames=34); a.update(k); robe(s, 'manteau', mat, hem, **a); q, fs, w = s.robe; T = surf(s, q, fs); zn = q[:, 2].max(); hip = s.j('thigh_l')[2]; pts = []
    for i in range(n):
        z = zn - z0 - (zn - z0 - hip + .03) * i / max(1, n - 1)
        for e in ((-1, 1) if two else (0,)):
            p, m = hit(T, (bx + e * two, -1, z), (0, 1, 0), 2.); p is not None and pts.append((p, m if m[1] < 0 else -m))
    if bt and pts: bead(s, pts, br, bt, tris=60 * len(pts))
    # bord du boutonnage : fine couture en relief
    xs = .022 if not two else two + .024; L = []
    for i in range(40):
        z = zn - .03 - (zn - .03 - hem - .02) * i / 39; p, m = hit(T, (xs, -1, z), (0, 1, 0), 2.); L.append(p if p is not None else L[-1] if L else np.array([xs, -.1, z]))
    L = np.array(L); L = ndimage.gaussian_filter1d(L, 1.2, axis=0); V = np.vstack([L + [dx, dy, 0] for dx, dy in ((-.004, .003), (0, -.0045), (.0045, .003))]); F = [[j * 40 + i, j * 40 + i + 1, (j + 1) * 40 + i + 1, (j + 1) * 40 + i] for j in range(2) for i in range(39)]; s.part('couture', V, F, cloth.near(q, w, V, 6), mat, 120); s.extra['skirt'] = [round(hem, 3), .8]; return q, fs, w
WOOL = lambda c, **k: nt.fabric('laine', c, tuple(x * .55 for x in c), folds=.22, wear=.25, dirt=(tuple(x * .3 for x in c), .35), **k)
OIL = lambda c, **k: nt.fabric('ciré', c, tuple(x * .55 for x in c), rough=.34, folds=.35, wear=.3, dirt=(tuple(x * .35 for x in c), .45), weave=300, **k)
def j_enfant_0():
    s = corps('j_enfant_0', 1); hip = s.j('thigh_l')[2]; m = OIL((.50, .30, .035)); q, fs, w = manteau(s, m, hip - .17, nt.plain('bouton', (.10, .06, .02), .3), n=4); capuche(s, OIL((.44, .26, .03)), q, fs, w); jean(s, (.045, .065, .11), hip + .06); souliers(s, 'shoes04', (.07, .055, .045), .02, .5); hidebody(s, -1, neck=-.045); visage(s, 1, 'ponytail01', (.42, .29, .21), under=None); s.finish(preview=SHOTS + 'j_enfant_0')
def veston(s, c, chem, pant, sh, infl=.004, **k):
    s.mhc('male_casualsuit05', nt.recol('veste', c, .052, .88, dirt=(tuple(x * .3 for x in c), .4), wear=.35), 2300, comp=[1265, 235], inflate=infl); s.mhc('male_casualsuit05', nt.recol('chemise', chem, .085, .85), 420, comp=[1809], inflate=.001); hip = s.j('thigh_l')[2]; jean(s, pant, hip + .13); souliers(s, *sh); zg = s.j('neck_01')[2]; s.dele |= ~((s.B[:, 2] > zg - .10) | (R['w'][:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1) > .4))
def j_enfant_1():
    s = corps('j_enfant_1', 0); veston(s, (.040, .062, .125), (.30, .29, .27), (.060, .055, .050), ('shoes01', (.14, .085, .05), .22, .6)); foulard(s, nt.fabric('foulard', (.32, .31, .28), weave=300, folds=.4), dz=-.004); visage(s, 0, 'short02', (.50, .38, .30), 'eyebrow010'); bonnet(s, (.33, .045, .035)); s.finish(preview=SHOTS + 'j_enfant_1')
def j_groom_0():
    s = corps('j_groom_0', 1); kn = s.j('calf_l')[2]; m = WOOL((.24, .030, .055)); q, fs, w = manteau(s, m, kn + .02, GOLD(), n=3, two=.045, flare=.34); collar(s, q, fs, w, nt.fabric('fourrure', (.055, .040, .034), folds=.9, weave=120), side=.095, back=.105, front=.15, gap=.22, sq=3, lift=.010, solid=.010, tris=520); jean(s, (.05, .04, .042), kn + .10); souliers(s, 'shoes03', (.05, .03, .028), .008, .3); hidebody(s, -1, neck=-.045); visage(s, 1, 'long01', (.36, .27, .22), eye='grey_eye', skin=F1); cloche(s, (.22, .026, .048), (.05, .035, .035)); s.finish(preview=SHOTS + 'j_groom_0')
def j_groom_1():
    s = corps('j_groom_1', 0); hip = s.j('thigh_l')[2]; s.mhc('male_elegantsuit01', nt.recol('costume', (.150, .148, .140), .062, .85, dirt=((.05, .05, .048), .3), wear=.3), 2600, comp=[7240]); s.mhc('male_elegantsuit01', nt.recol('pantalon', (.120, .118, .112), .018, .88), 900, comp=[1353], hide=False, keep=lambda q, f: q[:, 2].max() < hip + .10); souliers(s, 'shoes03', (.055, .035, .025), .008, .3); zg = s.j('neck_01')[2]; s.dele |= ~((s.B[:, 2] > zg - .06) | (R['w'][:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1) > .4)); visage(s, 0, 'short02', (.30, .23, .19), 'eyebrow012', eye='brown_eye', skin=M1, under=.042); s.mhc('fedora', nt.recol('feutre', (.115, .112, .105), .028, .92, wear=.5), 700, hide=False, inflate=.0055); s.finish(preview=SHOTS + 'j_groom_1')
def j_noye_0():
    s = corps('j_noye_0', 1); kn = s.j('calf_l')[2]; y = (.52, .36, .030); q, fs, w = manteau(s, OIL(y, wet=.22), kn + .10, nt.metal('agrafe', (.45, .44, .40), .3), n=4, flare=.32, ease=.020); collar(s, q, fs, w, OIL(y), side=.080, back=.085, front=.10, gap=.18, sq=3, lift=.005, solid=.004); jean(s, (.05, .06, .075), kn + .18); souliers(s, 'shoes04', (.030, .045, .035), .02, .35); hidebody(s, -1, neck=-.045); visage(s, 1, 'Braid01', (.80, .52, .34), brow='eyebrow009', bt=(.26, .16, .09), eye='grey_eye'); suroit(s, OIL((.48, .33, .028), wet=.22)); s.finish(preview=SHOTS + 'j_noye_0')
def j_noye_1():
    s = corps('j_noye_1', 0); veston(s, (.070, .120, .095), (.46, .44, .38), (.055, .062, .075), ('shoes04', (.06, .048, .04), .02, .5), infl=.008); foulard(s, nt.knit('col roulé', (.42, .40, .34), 60), dz=-.012, r=.014, k=.9); visage(s, 0, 'short01', (.42, .32, .26), 'eyebrow010', eye='deepblue_eye'); bonnet(s, (.050, .070, .110)); s.finish(preview=SHOTS + 'j_noye_1')
def mineur(name, girl, c, hc, hair, ht, sc, ch):
    s = corps(name, girl); hip = s.j('thigh_l')[2]; robe(s, 'chemise', nt.fabric('chemise', ch, tuple(x * .55 for x in ch), folds=.3, dirt=((.025, .024, .024), .5)), hip + .05, flare=.02, ease=.004, cut=.085, wave=.0, rows=2, frames=22, mass=.25, tension=20, bend=1., shrink=-.02, collar=.012, tris=1900, armease=.008, sleeve=.97, kmax=.0)
    s.mhc('male_worksuit01', nt.recol('bleu', c, .49, .88, dirt=((.03, .028, .026), .55), hem=((.02, .02, .02), .05, .5, .6), wear=.4), 1800, comp=[2492, 2549, 2598, 2647], inflate=.013); souliers(s, 'shoes01', (.09, .065, .05), .22, .6); foulard(s, nt.fabric('foulard', sc, folds=.4, dirt=((.03, .028, .026), .5)), dz=-.006, r=.013); hidebody(s, -1, neck=-.045); visage(s, girl, hair, ht, 'eyebrow001' if girl else 'eyebrow010', skin=F2 if girl else M1, eye='grey_eye' if girl else 'brown_eye'); casque(s, hc); s.finish(preview=SHOTS + name)
def j_galibot_0(): mineur('j_galibot_0', 1, (.42, .135, .025), (.62, .44, .04), 'ponytail01', (.70, .46, .32), (.10, .11, .12), (.16, .165, .17))
def j_galibot_1(): mineur('j_galibot_1', 0, (.045, .095, .20), (.55, .54, .50), 'short02', (.42, .33, .27), (.30, .05, .035), (.34, .31, .26))
def j_pantin_0():
    s = corps('j_pantin_0', 1); kn = s.j('calf_l')[2]; q, fs, w = manteau(s, WOOL((.135, .040, .150)), kn + .06, GOLD(), n=4, flare=.42, nw=8, wave=.08); collar(s, q, fs, w, nt.fabric('velours', (.075, .022, .085), folds=.4), side=.085, back=.095, front=.12, gap=.20, sq=3, lift=.007, solid=.006); foulard(s, nt.fabric('foulard', (.50, .38, .14), folds=.5), dz=.004, r=.012, k=.8); jean(s, (.035, .032, .038), kn + .14); souliers(s, 'shoes03', (.06, .03, .03), .008, .3); hidebody(s, -1, neck=-.045); visage(s, 1, 'Braid01', (.60, .40, .28), eye='brownlight_eye', skin=F1); cloche(s, (.115, .034, .13), (.45, .33, .12)); s.finish(preview=SHOTS + 'j_pantin_0')
def j_pantin_1():
    s = corps('j_pantin_1', 0); veston(s, (.050, .115, .070), (.42, .36, .26), (.12, .095, .070), ('shoes01', (.12, .07, .04), .22, .5)); foulard(s, nt.fabric('foulard', (.42, .22, .05), folds=.5), dz=-.004, r=.013); visage(s, 0, 'short02', (.62, .44, .32), 'eyebrow012', eye='brown_eye', skin=M1); gavroche(s, (.115, .095, .065)); s.finish(preview=SHOTS + 'j_pantin_1')
JOUEURS = [j_enfant_0, j_enfant_1, j_groom_0, j_groom_1, j_noye_0, j_noye_1, j_galibot_0, j_galibot_1, j_pantin_0, j_pantin_1]
CAST = dict(enfant_f=lambda: enfant('enfant_f', 1), enfant_m=lambda: enfant('enfant_m', 0, 2), groom=groom, noye_f=lambda: noye('noye_f', 1, 1), noye_m=lambda: noye('noye_m', 0, 4), galibot=galibot, pantin_a=lambda: pantin('pantin_a', 0), pantin_b=lambda: pantin('pantin_b', 1, 3), **{f.__name__: f for f in JOUEURS})
if __name__ == '__main__':
    for n in sys.argv[1:]: CAST[n]()

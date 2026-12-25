"""Fige un personnage léger dans une pose : marionnettes pendues à leur croix de bois, spectateurs assis. python figer.py nom [nom…]
La forme sort dans le repère du jeu, le devant vers +z ; l'image reste celle du modèle léger (tex)."""
import sys, os, json, base64, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
MDL = os.environ.get('MDL', os.environ['OUT']); OUT = os.environ['OUT']; SHOTS = os.environ['SHOTS'] + '/'
NOMS = 'pelvis sp1 sp2 sp3 neck head clL arL foL haL clR arR foR haR thL caL ftL thR caR ftR skFL skFR skBL skBR'.split(); B = {n: i for i, n in enumerate(NOMS)}
PAR = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 0, 17, 18, 0, 0, 0, 0]; norm = lambda v: np.asarray(v, float) / max(1e-9, np.linalg.norm(v))
def E(x=0, y=0, z=0):
    """rotation (ordre YXZ), en radians"""
    c, s = np.cos, np.sin; Rx = np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]]); Ry = np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]); Rz = np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]]); return Ry @ Rx @ Rz
def entre(a, b):
    a, b = norm(a), norm(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: return -np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
class Pantin:
    def __init__(s, nom):
        m = s.m = json.load(open(f'{MDL}/{nom}.json')); s.nom = nom; b = base64.b64decode(m['b']); n = m['n']; o = 0
        def cut(t, k): nonlocal o; a = np.frombuffer(b, t, k, o); o += a.nbytes; return a
        lo, hi = np.array(m['lo']), np.array(m['hi']); s.V = lo + cut('<u2', n * 3).reshape(-1, 3) / 65535 * (hi - lo); s.uv = cut('<u2', n * 2).reshape(-1, 2) / 65535; s.N = cut('i1', n * 3).reshape(-1, 3) / 127; s.si = cut('u1', n * 4).reshape(-1, 4).copy(); s.sw = cut('u1', n * 4).reshape(-1, 4) / 255; s.sw = s.sw / s.sw.sum(1, keepdims=True); s.F = cut('<u2', m['i']).reshape(-1, 3).astype(int)
        J = [np.array(p) for p in m['j']]; tl, tr, pl = J[14], J[17], J[0]; J += [np.array([tl[0], pl[1], pl[2] - .05]), np.array([tr[0], pl[1], pl[2] - .05]), np.array([tl[0], pl[1], pl[2] + .05]), np.array([tr[0], pl[1], pl[2] + .05])]; s.J = np.array(J); s.Q = [np.eye(3)] * 24; s.P = s.J.copy(); s.R = {}; s.base = np.zeros(3)
    def pose(s, **R):
        """R : rotation locale de chaque os, (x, y, z) ou matrice"""
        s.R.update({B[k]: (np.asarray(v) if np.ndim(v) == 2 else E(*np.atleast_1d(v))) for k, v in R.items()}); s.fk()
    def fk(s):
        for i in range(24):
            r = s.R.get(i, np.eye(3))
            if PAR[i] < 0: s.Q[i] = r; s.P[i] = s.J[i] + s.base
            else: p = PAR[i]; s.Q[i] = s.Q[p] @ r; s.P[i] = s.P[p] + s.Q[p] @ (s.J[i] - s.J[p])
    def vise(s, i, fils, d):
        """tourne l'os i pour que son fils soit dans la direction d"""
        s.R[i] = entre(s.J[fils] - s.J[i], s.Q[PAR[i]].T @ np.asarray(d, float)); s.fk()
    def ik(s, a, T, pole):
        """bras ou jambe : a = premier os ; T = but ; pole = côté du coude"""
        b, c = a + 1, a + 2; T = np.array(T, float); A = s.P[a]; l1, l2 = np.linalg.norm(s.J[b] - s.J[a]), np.linalg.norm(s.J[c] - s.J[b]); d = T - A; D = np.clip(np.linalg.norm(d), abs(l1 - l2) + .01, (l1 + l2) * .998); d = norm(d); k = (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D); n = norm(np.array(pole, float) - d * (np.array(pole, float) @ d)); u = d * k + n * np.sqrt(max(0, 1 - k * k)); s.vise(a, b, u); s.vise(b, c, A + d * D - s.P[b])
    def peau(s):
        M = np.array(s.Q); W = np.einsum('nk,nkij,nkj->ni', s.sw, M[s.si], s.V[:, None] - s.J[s.si]) + np.einsum('nk,nki->ni', s.sw, s.P[s.si]); Nn = np.einsum('nk,nkij,nj->ni', s.sw, M[s.si], s.N); return W, Nn / np.maximum(1e-9, np.linalg.norm(Nn, axis=1, keepdims=True))
    def tete(s): return (s.sw * np.isin(s.si, [5])).sum(1) + .5 * (s.sw * np.isin(s.si, [4])).sum(1)
    def nu(s, jambes=False):
        """poids du bois nu : tête, mains, et jambes si le vêtement est une jupe"""
        w = (s.sw * np.isin(s.si, [5, 9, 13] + ([15, 16, 18, 19] if jambes else []))).sum(1); c = (s.sw * np.isin(s.si, [14, 17])).sum(1) if jambes else 0; k = (s.sw * np.isin(s.si, [20, 21, 22, 23, 0])).sum(1); return np.clip((w + c * (k < .05) - .35) * 4, 0, 1)
    def teinte(s, c):
        """point de l'image dont la couleur est la plus proche de c (0-255) et dont le voisinage est uni"""
        im = np.asarray(Image.open(f'{MDL}/{s.nom}_c.webp').convert('RGB')).astype(float); h, w = im.shape[:2]; q = 5; from_ = [(im[y - q:y + q, x - q:x + q].reshape(-1, 3), x, y) for y in range(q, h - q, 6) for x in range(q, w - q, 6)]; return min(((np.abs(a.mean(0) - c).sum() + 3 * a.std(0).sum(), (x / w, 1 - y / h)) for a, x, y in from_))[1]
DEMI = np.diag([-1., 1., -1.])
def ecrire(sortie, tex, P, Nn, U, F, tete=None, cou=None, ech=1., bois=None, met=0):
    P = P @ DEMI * ech; Nn = Nn @ DEMI; a, b = P.min(0) - 1e-4, P.max(0) + 1e-4; n = len(P); raw = np.round((P - a) / (b - a) * 65535).astype('<u2').tobytes() + np.round(np.clip(U, 0, 1) * 65535).astype('<u2').tobytes() + np.round(Nn * 127).astype('i1').tobytes()
    if tete is not None: raw += np.round(np.clip(tete, 0, 1) * 255).astype('u1').tobytes()
    if bois is not None: raw += np.round(np.clip(bois, 0, 1) * 255).astype('u1').tobytes()
    raw += np.asarray(F).ravel().astype('<u2').tobytes(); d = dict(n=n, i=int(np.size(F)), lo=a.round(5).tolist(), hi=b.round(5).tolist(), g=[[0, int(np.size(F))]], top=round(float(b[1]), 3), j=[], fixe=1, tex=tex, b=base64.b64encode(raw).decode())
    if bois is not None: d['bois'] = 1
    if met: d['met'] = met
    if tete is not None: d['cou'] = (np.asarray(cou) @ DEMI * ech).round(4).tolist()
    json.dump(d, open(f'{OUT}/{sortie}.json', 'w'), separators=(',', ':')); print(f'[{sortie}] {np.size(F) // 3} triangles, {n} sommets, {os.path.getsize(f"{OUT}/{sortie}.json") // 1024} Ko, bornes {a.round(3).tolist()} {b.round(3).tolist()}')
def fil(a, b, r, uv):
    """fil tendu : prisme à trois côtés"""
    a, b = np.array(a, float), np.array(b, float); d = norm(b - a); u = norm(np.cross(d, [0, .1, 1])); w = np.cross(d, u); an = [2 * np.pi * i / 3 for i in range(3)]; n = np.array([u * np.cos(t) + w * np.sin(t) for t in an]); return np.vstack([a + n * r, b + n * r]), np.vstack([n, n]), np.tile(uv, (6, 1)), [[i, (i + 1) % 3, 3 + (i + 1) % 3] for i in range(3)] + [[i, 3 + (i + 1) % 3, 3 + i] for i in range(3)]
def barre(c, d, L, w, h, uv, haut=(0, 1, 0)):
    """tasseau de bois centré en c, de direction d"""
    d = norm(d); v = norm(np.cross(np.cross(d, haut), d)); u = np.cross(d, v); V, N_, F = [], [], []
    for n, a, b, l0, la, lb in ((d, u, v, L / 2, w / 2, h / 2), (-d, v, u, L / 2, h / 2, w / 2), (u, v, d, w / 2, h / 2, L / 2), (-u, d, v, w / 2, L / 2, h / 2), (v, d, u, h / 2, L / 2, w / 2), (-v, u, d, h / 2, w / 2, L / 2)):
        o = len(V); V += [c + n * l0 + a * i * la + b * j * lb for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; N_ += [n] * 4; F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
    V, N_ = np.array(V), np.array(N_); F = [f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ N_[f[0]] > 0 else f[::-1] for f in F]; return V, N_, np.tile(uv, (len(V), 1)) + np.random.RandomState(1).uniform(-.004, .004, (len(V), 2)), F
def unir(L):
    V, N_, U, F, o = [], [], [], [], 0
    for v, n, u, f in L: V.append(v); N_.append(n); U.append(u); F.append(np.asarray(f) + o); o += len(v)
    return [np.concatenate(k) for k in (V, N_, U, F)]
# ---- marionnettes pendues : les fils tirent la tête, les mains, les genoux ; l'origine est au crochet
def pendu(base, k, sortie, ech=.74):
    s = Pantin(base)
    if k == 0: s.pose(pelvis=(.04, .1, .03), sp1=(-.08, 0, .02), sp2=(-.10, 0, .03), sp3=(-.06, 0, .02), neck=(-.10, .1, .08), head=(-.12, .22, .13), thL=(.18, 0, -.04), caL=(-.42, 0, 0), ftL=(-.55, 0, 0), thR=(-.02, 0, .05), caR=(-.16, 0, 0), ftR=(-.62, 0, 0)); s.ik(7, s.P[7] + [-.10, -.20, -.20], (-.6, -.7, .4)); s.ik(11, s.P[11] + [.07, -.34, -.05], (.7, -.4, .5)); s.pose(haL=(-.75, 0, 0), haR=(-.35, 0, 0))
    if k == 1: s.pose(pelvis=(-.02, -.25, -.05), sp1=(-.02, 0, -.05), sp2=(-.04, .05, -.06), sp3=(-.02, .06, -.05), neck=(-.08, -.1, -.14), head=(-.10, -.20, -.24), thL=(.05, 0, -.05), caL=(-.22, 0, 0), ftL=(-.60, 0, 0), thR=(.72, 0, .10), caR=(-1.05, 0, 0), ftR=(-.42, 0, 0)); s.ik(7, s.P[7] + [-.07, -.33, -.07], (-.7, -.4, .5)); s.ik(11, s.P[11] + [.17, .16, -.15], (.6, -.8, .1)); s.pose(haL=(-.4, 0, 0), haR=(-.95, 0, .2))
    if k == 2: s.pose(pelvis=(.22, .18, .02), sp1=(-.22, 0, .02), sp2=(-.24, 0, .02), sp3=(-.20, 0, 0), neck=(-.20, 0, .06), head=(-.22, -.10, .10), thL=(.34, 0, -.08), caL=(-.62, 0, 0), ftL=(-.45, 0, 0), thR=(.12, 0, .06), caR=(-.44, 0, 0), ftR=(-.60, 0, 0)); s.ik(7, s.P[7] + [-.03, -.32, -.14], (-.8, -.3, .4)); s.ik(11, s.P[11] + [.05, -.26, -.22], (.8, -.5, .3)); s.pose(haL=(-.6, 0, 0), haR=(-.7, 0, 0))
    for sk, th in ((20, 14), (21, 17)): r = s.R.get(th, np.eye(3)); a = max(0, np.arctan2(r[2, 1], r[1, 1])); s.R[sk] = E(a * .8)
    s.fk(); W, Nn = s.peau(); h = s.tete(); hd = W[h > .95]; hc = s.P[5]; up = s.Q[5] @ np.array([0, 1., 0]); cr = s.teinte((176, 160, 128)); bo = s.teinte((112, 76, 44))
    tp = lambda e: hd[np.argmax((hd - hc) @ (up + s.Q[5] @ np.array([e * .55, 0, 0])))]; T = [tp(-1), tp(1)]; mains = [s.P[i] + s.Q[i] @ np.array([0, -.035, 0]) for i in (9, 13)]; gen = [s.P[i] + s.Q[i - 1] @ np.array([0, .01, -.036]) for i in (15, 18)]
    top = max(W[:, 1].max(), mains[0][1], mains[1][1]) + .26; c = np.array([hc[0] * .8, top, hc[2] * .8 - .02]); d = norm([.10 * (k - 1), .05, -1]); u = norm(np.cross([0, 1, 0], d)); u = u + np.array([0, .05 * (k - 1), 0]); L = [barre(c, d, .34, .030, .016, bo), barre(c + d * .06 + [0, .014, 0], u, .30, .026, .014, bo), barre(c - d * .10 + [0, .014, 0], u, .17, .022, .013, bo)]
    ends = [(T[0], c + d * .06 + u * -.05), (T[1], c + d * .06 + u * .05), (mains[0], c + d * .06 + norm(u) * -.14), (mains[1], c + d * .06 + norm(u) * .14), (gen[0], c - d * .10 - norm(u) * .075), (gen[1], c - d * .10 + norm(u) * .075), (c, c + [0, .30, 0])]
    if (ends[2][0] - ends[3][0]) @ u > 0: ends[2], ends[3] = (ends[2][0], ends[3][1]), (ends[3][0], ends[2][1])
    if (ends[4][0] - ends[5][0]) @ u > 0: ends[4], ends[5] = (ends[4][0], ends[5][1]), (ends[5][0], ends[4][1])
    if (ends[0][0] - ends[1][0]) @ u > 0: ends[0], ends[1] = (ends[0][0], ends[1][1]), (ends[1][0], ends[0][1])
    L += [fil(a, b, .0017, cr) for a, b in ends]; V, N2, U, F = unir([(W, Nn, s.uv, s.F)] + L); o = np.array([c[0], c[1] + .30, c[2]]); t = np.concatenate([h * (h > .3), np.zeros(len(V) - len(W))]); i0 = len(W) + 24 * 3; t[i0:i0 + 3] = t[i0 + 6:i0 + 9] = 1; ecrire(sortie, base, V - o, N2, U, F, t, s.P[4] - o, ech); return V - o, N2, U, F
# ---- spectateurs assis : origine au sol, au milieu du fauteuil ; les yeux restent grands ouverts vers la scène
def assis(base, k, sortie, ech=1.):
    s = Pantin(base); cu = np.linalg.norm(s.J[15] - s.J[14]); mo = np.linalg.norm(s.J[16] - s.J[15]); pt = cu < .37; jupe = base[2:] in ('dame', 'vieille', 'fille'); ec = .012 if jupe else .10 if k % 2 else .06
    s.pose(pelvis=(.10, 0, 0), sp1=(-.02, 0, .01), sp2=(-.05, .02, 0), sp3=(-.05, .02 * (k - .5), 0), neck=(-.04, 0, .02), head=(-.03, .04 * (1 - 2 * k), .03 * (1 - 2 * k)), thL=(1.40, 0, -ec), caL=(-1.38, 0, ec), ftL=(-.05, 0, 0), thR=(1.44, 0, ec), caR=(-1.46 + .10 * k, 0, -ec), ftR=(-.02, 0, 0), skFL=(1.36, 0, -ec), skFR=(1.36, 0, ec), skBL=(1.25 if jupe else .95, 0, -ec * .5), skBR=(1.25 if jupe else .95, 0, ec * .5))
    s.base = np.array([0, .545 - s.J[0][1] + (s.J[0][1] - s.J[14][1]), 0]); s.fk(); g = {}
    for e, a, ca in ((-1, 7, 15), (1, 11, 18)):
        ge = s.P[ca]; sg_ = np.sign(s.P[a][0] or e)
        if k == 0: T = ge + np.array([-sg_ * .015, .085, .115]); pole = (sg_ * .55, -.5, .55)
        else: T = np.array([sg_ * .045, s.P[0][1] + (.19 if sg_ > 0 else .17) + .02, s.P[0][2] - .245]); pole = (sg_ * .8, -.55, .25)
        s.ik(a, T, pole); d = norm(s.P[a + 2] - s.P[a + 1]); g[a] = d
        if k == 0: # paume à plat sur le genou : la main vise le bout du genou, dos vers le ciel
            av = norm(np.array([-sg_ * .10, -.30, -1.])); dos = norm(np.array([0, 1., 0]) - av * av[1])
        else: av = norm(np.array([-sg_ * .62, .02 if sg_ > 0 else -.08, -.78])); dos = norm(np.array([sg_ * .25, .95, -.15]) - av * (np.array([sg_ * .25, .95, -.15]) @ av))
        r0 = np.stack([np.array([0, -1., 0]), np.array([sg_, 0, 0]), np.cross([0, -1., 0], [sg_, 0, 0])], 1); r1 = np.stack([av, dos, np.cross(av, dos)], 1); s.R[a + 2] = s.Q[a + 1].T @ (r1 @ r0.T); s.fk()
    W, Nn = s.peau(); h = s.tete()
    if jupe: # l'étoffe se pose sur les cuisses : tout point du manteau tombé dans une cuisse en ressort
        q = (s.sw * np.isin(s.si, [20, 21, 22, 23])).sum(1); q = np.clip(q * 2.2, 0, 1)
        for _ in range(3):
            for a, b in ((14, 15), (17, 18)):
                A, C = s.P[a], s.P[b] + (s.P[b] - s.P[a]) * .10; d = C - A; t = np.clip((W - A) @ d / (d @ d), 0, 1); ax = A + t[:, None] * d; v = W - ax; v[:, 1] += .012; L = np.linalg.norm(v, axis=1); R_ = .098 - .026 * t; m = (L < R_) & (q > 0); W[m] += (v[m] / np.maximum(L[m], 1e-6)[:, None]) * ((R_ - L)[m] * q[m])[:, None]
        # normales refaites là où l'étoffe a bougé
        T = s.F; fn = np.cross(W[T[:, 1]] - W[T[:, 0]], W[T[:, 2]] - W[T[:, 0]]); _, inv = np.unique(np.round(W, 4), axis=0, return_inverse=True); inv = np.ravel(inv); acc = np.zeros((inv.max() + 1, 3)); [np.add.at(acc, inv[T[:, i]], fn) for i in range(3)]; nn = acc[inv]; nn /= np.maximum(1e-12, np.linalg.norm(nn, axis=1))[:, None]; nn *= np.sign((nn * Nn).sum(1) + 1e-9)[:, None]; Nn = Nn * (1 - q[:, None]) + nn * q[:, None]; Nn /= np.maximum(1e-9, np.linalg.norm(Nn, axis=1))[:, None]
    z = min(.0, .33 + .035 - cu * .99); o = np.array([0, 0, s.P[14][2] - z]) if 0 else np.array([(s.P[14][0] + s.P[17][0]) / 2, 0, 0]); V = W - o; V[:, 2] += (-.02 if not pt else -(.36 - cu)) - (s.P[14][2] - 0); print(f'{sortie}: cuisse {cu:.2f} jambe {mo:.2f} bas {V[:, 1].min():.3f} haut {V[:, 1].max():.3f}'); c = s.P[4] - o; c[2] += (-.02 if not pt else -(.36 - cu)) - s.P[14][2]
    ecrire(sortie, base, V, Nn, s.uv, s.F, h, c, ech, s.nu(jupe)); return V, Nn, s.uv, s.F
def alleger(n, tris, sortie):
    """la même forme, avec moins de triangles et la même image : pour les rangées du fond"""
    import bpy, bmesh, bl; m = json.load(open(f'{OUT}/{n}.json')); b = base64.b64decode(m['b']); N_ = m['n']; P = np.array(m['lo']) + np.frombuffer(b, '<u2', N_ * 3).reshape(-1, 3) / 65535 * (np.array(m['hi']) - m['lo']); U = np.frombuffer(b, '<u2', N_ * 2, N_ * 6).reshape(-1, 2) / 65535; nr = np.frombuffer(b, 'i1', N_ * 3, N_ * 10).reshape(-1, 3) / 127; h = np.frombuffer(b, 'u1', N_, N_ * 13) / 255 if m.get('cou') else None; bo = np.frombuffer(b, 'u1', N_, N_ * 14) / 255 if m.get('bois') else None; F = np.frombuffer(b[len(b) - m['i'] * 2:], '<u2').reshape(-1, 3)
    me = bpy.data.meshes.new('l'); me.from_pydata(P.tolist(), [], F.tolist()); uv = me.uv_layers.new(name='uv'); uv.data.foreach_set('uv', U[F.ravel()].astype(np.float32).ravel()); o = bpy.data.objects.new('l', me); bpy.context.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bm.to_mesh(me); bm.free(); 
    if h is not None: # la tête garde sa finesse
        q = np.array([v.co[:] for v in me.vertices]); hh = np.array([h[np.argmin(((P - v) ** 2).sum(1))] for v in q]); g = o.vertex_groups.new(name='c'); [g.add([i], float(1 - .95 * hh[i]), 'REPLACE') for i in range(len(q))]
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / max(1, len(me.polygons)); d.use_collapse_triangulate = True
    if h is not None: d.vertex_group = 'c'; d.vertex_group_factor = 3.
    bl.apply(o); me = o.data; me.calc_loop_triangles(); T = np.array([t.loops[:] for t in me.loop_triangles]); lv = np.array([l.vertex_index for l in me.loops]); lu = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', lu); lu = lu.reshape(-1, 2); V = np.array([v.co[:] for v in me.vertices]); key = np.concatenate([lv[:, None], np.round(lu * 4096).astype(int)], 1); u_, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = np.ravel(inv); V2, U2, F2 = V[lv[ix]], lu[ix], inv[T]; F2 = F2[(F2[:, 0] != F2[:, 1]) & (F2[:, 1] != F2[:, 2]) & (F2[:, 0] != F2[:, 2])]; pr = np.array([np.argmin(((P - v) ** 2).sum(1)) for v in V2]); bpy.data.objects.remove(o); ecrire(sortie, m.get('tex', n), V2 @ DEMI, nr[pr] @ DEMI, U2, F2, None if h is None else h[pr], None if h is None else np.array(m['cou']) @ DEMI, bois=None if bo is None else bo[pr], met=m.get('met', 0))
def neutre(nom, clair=150):
    """étoffe rendue grise dans l'image : chaque spectateur porte ensuite la teinte qu'on lui donne"""
    from PIL import ImageDraw, ImageFilter; import shutil; f = f'{MDL}/{nom}_c.webp'; o = f'{MDL}/{nom}_c0.webp'
    if not os.path.exists(o): shutil.copy(f, o)
    s = Pantin(nom); im = Image.open(o).convert('RGB'); w, h = im.size; nu = s.nu(nom[2:] in ('dame', 'vieille', 'fille')); K = Image.new('L', (w * 2, h * 2), 0); d = ImageDraw.Draw(K); U = np.stack([s.uv[:, 0] * w * 2, (1 - s.uv[:, 1]) * h * 2], 1)
    for t in s.F:
        if nu[t].max() < .5: d.polygon([tuple(p) for p in U[t]], fill=255)
    M = np.asarray(K.resize((w, h), Image.BOX).filter(ImageFilter.MaxFilter(11))) / 255.; a = np.asarray(im).astype(float); r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]; c = {'s_dame': (r_ > g_ * 1.6) & (r_ > b_ * 1.25), 's_fille': b_ > r_ * 1.12, 's_garcon': (g_ > r_ * 1.03) & (g_ > b_ * 1.08)}[nom]; q = M * np.asarray(Image.fromarray((c * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))) / 255.; L = a.max(-1); mo = np.median(L[q > .8]); g = np.clip(L * clair / mo, 0, 255)[..., None] * np.array([1, .985, .96]); a = a * (1 - q[..., None]) + g * q[..., None]; Image.fromarray(a.clip(0, 255).astype('uint8')).save(f, quality=88, method=6); print(nom, 'étoffe grise', round(float((q > .5).mean()), 2), 'clair', mo)
GENS = {f'p_{n}{k}': (f's_{n}', k) for n in ('monsieur', 'chapeau', 'vieux', 'dame', 'vieille', 'fille', 'garcon') for k in (0, 1)}
PENDUS = {f'm_{c}{k}': (f'leger_{c}', k) for c in 'ab' for k in range(3)}
def apercu(n, vues=((0, 1.9), (.8, 1.9), (3.3, 1.9))):
    import bpy, bl; bl.reset(); m = json.load(open(f'{OUT}/{n}.json')); b = base64.b64decode(m['b']); N_ = m['n']; q = np.frombuffer(b, '<u2', N_ * 3).reshape(-1, 3); P = np.array(m['lo']) + q / 65535 * (np.array(m['hi']) - m['lo']); U = np.frombuffer(b, '<u2', N_ * 2, N_ * 6).reshape(-1, 2) / 65535; nr = np.frombuffer(b, 'i1', N_ * 3, N_ * 10).reshape(-1, 3) / 127; F = np.frombuffer(b[len(b) - m['i'] * 2:], '<u2').reshape(-1, 3); g = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1); me = bpy.data.meshes.new('f'); me.from_pydata(g(P).tolist(), [], F.tolist()); uv = me.uv_layers.new(name='uv'); L = F.ravel(); uv.data.foreach_set('uv', U[L].astype(np.float32).ravel()); me.shade_smooth(); me.normals_split_custom_set_from_vertices(g(nr).tolist()); o = bpy.data.objects.new('f', me); bpy.context.collection.objects.link(o)
    mt = bpy.data.materials.new('m'); mt.use_nodes = True; t = mt.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{MDL}/{m["tex"]}_c.webp'); p = mt.node_tree.nodes['Principled BSDF']; mt.node_tree.links.new(t.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .6; me.materials.append(mt); ims = []; c = (np.array(m['lo']) + m['hi']) / 2; H = m['hi'][1] - m['lo'][1]
    for i, (a, d) in enumerate(vues): f = f'{SHOTS}{n}_{i}.png'; d = d * max(H, .5) / 1.75; bl.preview(f, None, res=(420, 640), cam=(np.sin(a) * d * 1.5, -np.cos(a) * d * 1.5, c[1] + .1), look=(0, 0, c[1]), lens=58, samples=12); ims.append(Image.open(f).convert('RGB'))
    I = Image.new('RGB', (420 * len(ims), 640)); [I.paste(q, (420 * i, 0)) for i, q in enumerate(ims)]; I.save(f'{SHOTS}{n}.jpg', quality=88)
if __name__ == '__main__':
    if sys.argv[1] == 'neutre': [neutre(n) for n in sys.argv[2:]]; sys.exit()
    for n in sys.argv[1:]: (pendu(*PENDUS[n], n) if n in PENDUS else assis(*GENS[n], n)); n in GENS and alleger(n, 640, 'q' + n[1:]); os.environ.get('VOIR') and [apercu(x, *([((.35, 2.9), (1.35, 2.9), (3.5, 2.9))] if n in GENS else [])) for x in ([n, 'q' + n[1:]] if n in GENS else [n])]

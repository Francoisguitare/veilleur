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
    def teinte(s, c):
        """point de l'image dont la couleur est la plus proche de c (0-255) et dont le voisinage est uni"""
        im = np.asarray(Image.open(f'{MDL}/{s.nom}_c.webp').convert('RGB')).astype(float); h, w = im.shape[:2]; q = 5; from_ = [(im[y - q:y + q, x - q:x + q].reshape(-1, 3), x, y) for y in range(q, h - q, 6) for x in range(q, w - q, 6)]; return min(((np.abs(a.mean(0) - c).sum() + 3 * a.std(0).sum(), (x / w, 1 - y / h)) for a, x, y in from_))[1]
DEMI = np.diag([-1., 1., -1.])
def ecrire(sortie, tex, P, Nn, U, F, tete=None, cou=None, ech=1.):
    P = P @ DEMI * ech; Nn = Nn @ DEMI; a, b = P.min(0) - 1e-4, P.max(0) + 1e-4; n = len(P); raw = np.round((P - a) / (b - a) * 65535).astype('<u2').tobytes() + np.round(np.clip(U, 0, 1) * 65535).astype('<u2').tobytes() + np.round(Nn * 127).astype('i1').tobytes()
    if tete is not None: raw += np.round(np.clip(tete, 0, 1) * 255).astype('u1').tobytes()
    raw += np.asarray(F).ravel().astype('<u2').tobytes(); d = dict(n=n, i=int(np.size(F)), lo=a.round(5).tolist(), hi=b.round(5).tolist(), g=[[0, int(np.size(F))]], top=round(float(b[1]), 3), j=[], fixe=1, tex=tex, b=base64.b64encode(raw).decode())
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
PENDUS = {f'm_{c}{k}': (f'leger_{c}', k) for c in 'ab' for k in range(3)}
def apercu(n, vues=((0, 1.9), (.8, 1.9), (3.3, 1.9))):
    import bpy, bl; bl.reset(); m = json.load(open(f'{OUT}/{n}.json')); b = base64.b64decode(m['b']); N_ = m['n']; q = np.frombuffer(b, '<u2', N_ * 3).reshape(-1, 3); P = np.array(m['lo']) + q / 65535 * (np.array(m['hi']) - m['lo']); U = np.frombuffer(b, '<u2', N_ * 2, N_ * 6).reshape(-1, 2) / 65535; nr = np.frombuffer(b, 'i1', N_ * 3, N_ * 10).reshape(-1, 3) / 127; F = np.frombuffer(b[len(b) - m['i'] * 2:], '<u2').reshape(-1, 3); g = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1); me = bpy.data.meshes.new('f'); me.from_pydata(g(P).tolist(), [], F.tolist()); uv = me.uv_layers.new(name='uv'); L = F.ravel(); uv.data.foreach_set('uv', U[L].astype(np.float32).ravel()); me.shade_smooth(); me.normals_split_custom_set_from_vertices(g(nr).tolist()); o = bpy.data.objects.new('f', me); bpy.context.collection.objects.link(o)
    mt = bpy.data.materials.new('m'); mt.use_nodes = True; t = mt.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{MDL}/{m["tex"]}_c.webp'); p = mt.node_tree.nodes['Principled BSDF']; mt.node_tree.links.new(t.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .6; me.materials.append(mt); ims = []; c = (np.array(m['lo']) + m['hi']) / 2; H = m['hi'][1] - m['lo'][1]
    for i, (a, d) in enumerate(vues): f = f'{SHOTS}{n}_{i}.png'; d = d * max(H, .5) / 1.75; bl.preview(f, None, res=(420, 640), cam=(np.sin(a) * d * 1.5, -np.cos(a) * d * 1.5, c[1] + .1), look=(0, 0, c[1]), lens=58, samples=12); ims.append(Image.open(f).convert('RGB'))
    I = Image.new('RGB', (420 * len(ims), 640)); [I.paste(q, (420 * i, 0)) for i, q in enumerate(ims)]; I.save(f'{SHOTS}{n}.jpg', quality=88)
if __name__ == '__main__':
    for n in sys.argv[1:]: pendu(*PENDUS[n], n); apercu(n)

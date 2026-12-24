"""Corps humains : forme de base MakeHuman (CC0), morphologies, squelette, vêtements ajustés.
Tout est en numpy. Repère de sortie : mètres, y vers le haut, le personnage regarde vers +z (repère MakeHuman)."""
import json, gzip, os, numpy as np
MH = os.environ['MH']      # …/mpfb2
NPM = os.environ['NPM']    # …/public/data
_cache = {}

def base():
    if 'base' in _cache: return _cache['base']
    V, T, F, FT, G = [], [], [], [], []; g = ''
    for l in open(f'{MH}/3dobjs/base.obj'):
        s = l.split()
        if not s: continue
        if s[0] == 'v': V.append([float(x) for x in s[1:4]])
        elif s[0] == 'vt': T.append([float(x) for x in s[1:3]])
        elif s[0] == 'g': g = s[1]
        elif s[0] == 'f':
            a = [x.split('/') for x in s[1:]]
            F.append([int(x[0]) - 1 for x in a]); FT.append([int(x[1]) - 1 for x in a]); G.append(g)
    b = _cache['base'] = dict(v=np.array(V), t=np.array(T), f=F, ft=FT, g=np.array(G)); return b

def target(path):
    if path in _cache: return _cache[path]
    f = f'{MH}/targets/{path}.target.gz'
    if not os.path.exists(f): _cache[path] = None; return None
    I, D = [], []
    for l in gzip.open(f, 'rt'):
        if l[0] in '#\n': continue
        s = l.split()
        if len(s) < 4: continue
        I.append(int(s[0])); D.append([float(x) for x in s[1:4]])
    _cache[path] = (np.array(I, int), np.array(D).reshape(-1, 3)); return _cache[path]

def body(gender=0., ages=None, muscle=.5, weight=.5, height=.5, prop=.5, race=None, extra=None):
    """gender 0 femme … 1 homme ; ages {'baby','child','young','old'} ; muscle, weight, height, prop 0…1"""
    v = base()['v'].copy(); ages = ages or {'young': 1}; race = race or {'caucasian': 1}
    G = {'female': 1 - gender, 'male': gender}
    tri = lambda x, a, b, c: {a: max(0, 1 - 2 * x), b: 1 - abs(2 * x - 1), c: max(0, 2 * x - 1)}
    M = tri(muscle, 'minmuscle', 'averagemuscle', 'maxmuscle'); Wt = tri(weight, 'minweight', 'averageweight', 'maxweight')
    H = {'minheight': max(0, 1 - 2 * height), 'maxheight': max(0, 2 * height - 1)}
    P = {'uncommonproportions': max(0, 1 - 2 * prop), 'idealproportions': max(0, 2 * prop - 1)}
    def add(p, k):
        if k < 1e-4: return
        t = target(p)
        if t is None: print('cible absente', p); return
        np.add.at(v, t[0], t[1] * k)
    for g, kg in G.items():
        for a, ka in ages.items():
            for r, kr in race.items(): add(f'macrodetails/{r}-{g}-{a}', kg * ka * kr)
            for m, km in M.items():
                for w, kw in Wt.items():
                    k = kg * ka * km * kw
                    if k < 1e-4: continue
                    add(f'macrodetails/universal-{g}-{a}-{m}-{w}', k)
                    for h, kh in H.items(): add(f'macrodetails/height/{g}-{a}-{m}-{w}-{h}', k * kh)
                    for p, kp in P.items(): add(f'macrodetails/proportions/{g}-{a}-{m}-{w}-{p}', k * kp)
    for p, k in (extra or {}).items(): add(p, k)
    return v * .1

def rig():
    if 'rig' in _cache: return _cache['rig']
    r = json.load(open(f'{MH}/rigs/standard/rig.game_engine.json')); r = r.get('bones', r)
    w = json.load(open(f'{MH}/rigs/standard/weights.game_engine.json'))['weights']
    names = []
    def go(p):
        for n, b in r.items():
            if b['parent'] == p: names.append(n); go(n)
    go(''); n = len(base()['v']); Wm = np.zeros((n, len(names)))
    for i, nm in enumerate(names):
        for k, x in w.get(nm, []): Wm[k, i] = x
    s = Wm.sum(1, keepdims=True); Wm = np.where(s > 0, Wm / np.maximum(s, 1e-9), 0)
    _cache['rig'] = dict(names=names, parent=[names.index(r[n]['parent']) if r[n]['parent'] else -1 for n in names], bones=r, w=Wm); return _cache['rig']

def joints(v):
    """têtes et queues des os pour ce corps"""
    R = rig(); H, T = [], []
    for n in R['names']:
        for o, k in ((H, 'head'), (T, 'tail')):
            b = R['bones'][n][k]; ix = b.get('vertex_indices') or [b.get('vertex_index')]
            if b['strategy'] == 'CUBE':
                g = b['cube_name']; ids = groupverts(g); o.append(v[ids].mean(0))
            else: o.append(v[ix].mean(0))
    return np.array(H), np.array(T)

def groupverts(g):
    k = 'gv' + g
    if k not in _cache:
        b = base(); s = set()
        for f, q in zip(b['f'], b['g']):
            if q == g: s.update(f)
        _cache[k] = np.array(sorted(s))
    return _cache[k]

def rot(axis, a):
    axis = np.asarray(axis, float); axis /= np.linalg.norm(axis); x, y, z = axis; c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])

def pose(v, w, H, P):
    """P : {os : matrice 3x3 monde appliquée autour de sa tête, cumulée depuis les parents}. Renvoie sommets et têtes posés, plus les matrices."""
    R = rig(); n = len(R['names']); A = [None] * n; B = [None] * n
    for i, nm in enumerate(R['names']):
        p = R['parent'][i]; Rp, tp = (np.eye(3), np.zeros(3)) if p < 0 else (A[p], B[p])
        L = P.get(nm, np.eye(3)); A[i] = Rp @ L; h = H[i]; B[i] = Rp @ (h - L @ h) + tp
    A = np.array(A); B = np.array(B); M = np.einsum('vb,bij->vij', w, A); t = w @ B; s = w.sum(1)
    out = np.einsum('vij,vj->vi', M, v) + t + (1 - s)[:, None] * v; H2 = np.einsum('bij,bj->bi', A, H) + B
    return out, H2, (A, B)

def proxy(kind, name):
    """habit, cheveux… : sommets accrochés à trois points du corps"""
    k = f'px{kind}/{name}'
    if k in _cache: return _cache[k]
    d = json.load(open(f'{NPM}/proxies/{kind}/{name}/{name}.json')); m = d['metadata']; F, FT = [], []; f = d['faces']; i = 0
    while i < len(f):  # format three.js : bits du type
        t = f[i]; i += 1; q = 4 if t & 1 else 3; F.append(f[i:i + q]); i += q
        if t & 2: i += 1
        if t & 4: i += 1
        if t & 8: FT.append(f[i:i + q]); i += q
        if t & 16: i += 1
        if t & 32: i += q
        if t & 64: i += 1
        if t & 128: i += q
    ref = np.array(d['ref_vIdxs']).reshape(-1, 3); w = np.array(d['weights']).reshape(-1, 3); off = np.array(d['offsets']).reshape(-1, 3)
    _cache[k] = dict(ref=ref, w=w, off=off, f=F, ft=FT, t=np.array(d['uvs'][0]).reshape(-1, 2), dele=np.array(m.get('deleteVerts', [])), meta=m, dir=f'{NPM}/proxies/{kind}/{name}', mats=d['materials']); return _cache[k]

def fit(p, v):
    """ajuste l'habit au corps v (mètres). Les écarts suivent la taille locale."""
    b = base()['v']; r = p['ref']
    ext = lambda x: np.ptp(x[body_idx()], axis=0)
    s = proxscale(p, v)
    return (v[r] * p['w'][..., None]).sum(1) + p['off'] * .1 * s

def body_idx():
    if 'bi' not in _cache: _cache['bi'] = groupverts('body')
    return _cache['bi']

def proxscale(p, v):
    """échelle locale : taille de la zone couverte par rapport à la forme de base"""
    b = base()['v'] * .1; ix = np.unique(p['ref']); a = np.ptp(b[ix], axis=0); c = np.ptp(v[ix], axis=0); return np.clip(c / np.maximum(a, 1e-6), .4, 1.6)

def proxyweights(p):
    W = rig()['w']; w = np.clip(p['w'], 0, None); w = w / w.sum(1, keepdims=True); q = np.einsum('vk,vkb->vb', w, W[p['ref']]); return q / np.maximum(q.sum(1, keepdims=True), 1e-9)

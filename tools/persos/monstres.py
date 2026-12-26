"""Les hurleurs : grands corps maigres en chemise d'internat déchirée, la mâchoire décrochée par le cri. python monstres.py nom [nom…]"""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *
import cast as C
OM, OF = SK('old_caucasian_male/textures/old_lightskinned_male_diffuse.png'), SK('old_caucasian_female/textures/old_lightskinned_female_diffuse.png')
class Cont:
    def __init__(s, L): s.k = {tuple(f) for f in L}
    def __contains__(s, f): return tuple(f) in s.k
def machoire():
    """poids de la mâchoire et de tout ce qu'elle porte (lèvre basse, menton)"""
    r = json.load(open(f'{mh.MH}/rigs/standard/rig.default.json')); r = r.get('bones', r); w = json.load(open(f'{mh.MH}/rigs/standard/weights.default.json'))['weights']; out = np.zeros(len(mh.base()['v'])); tot = out.copy()
    def sous(n):
        while n:
            if n == 'jaw': return True
            n = r[n]['parent']
        return False
    for n, l in w.items():
        if n not in r: continue
        k = sous(n)
        for i, x in l:
            tot[i] += x
            if k: out[i] += x
    return out / np.maximum(tot, 1e-9)
def crier(v, ouvre=.60, tombe=.034, orbites=.010, cou=0):
    """ouvre la bouche bien plus loin qu'une bouche ne s'ouvre, creuse les orbites"""
    J = machoire(); p = v[mh.groupverts('joint-mouth')].mean(0) + [0, .034, -.052]; a = J * ouvre; d = v - p; c, s = np.cos(a), np.sin(a); q = v.copy(); q[:, 1] = p[1] + d[:, 1] * c - d[:, 2] * s; q[:, 2] = p[2] + d[:, 1] * s + d[:, 2] * c; q[:, 1] -= J * tombe; q[:, 0] *= 1 - .13 * J
    for g in ('joint-l-eye', 'joint-r-eye'):
        e = v[mh.groupverts(g)].mean(0); r = np.linalg.norm((v - e) * [1, 1.25, .7], axis=1); q[:, 2] -= orbites * np.exp(-(r / .017) ** 2) * (v[:, 2] > e[2] - .01)
    return q
def dedans(v):
    """faces cachées quand la bouche est fermée : l'intérieur de la bouche, des narines et des paupières"""
    F, _ = cloth.gfaces(['body']); hd = R['w'][:, N['head']]; k = [i for i, f in enumerate(F) if hd[f].mean() > .5]; T = BVHTree.FromPolygons([Vector(p) for p in v], [F[i] for i in k]); mo = v[mh.groupverts('joint-mouth')].mean(0); ey = [v[mh.groupverts(g)].mean(0) for g in ('joint-l-eye', 'joint-r-eye')]; nv = cloth.vnormals(v, F); out = np.zeros(len(F), bool)
    for i in k:
        c = v[F[i]].mean(0); m = abs(c[0]) < .034 and -.085 < c[1] - mo[1] < -.010; e = min(np.linalg.norm((c - q)[:2]) for q in ey) < .022
        if c[2] < mo[2] - .035 or not (m or e): continue
        h = T.ray_cast(Vector(c + [0, 0, .0012]), Vector((0, 0, 1)), .2)
        if h[0] is not None and (nv[F[i]].mean(0)[2] < .1 or h[3] > .035): out[i] = True
    return out
def hurleur(name, girl, seed=0):
    bras = 1.0; ex = {f'arms/{e}-{p}-scale-vert-incr': .9 for e in 'lr' for p in ('upperarm', 'lowerarm')}; ex.update({f'arms/measure-{p}-length-incr': 1. for p in ('upperarm', 'lowerarm')}); ex.update({f'hands/{e}-hand-fingers-length-incr': 1. for e in 'lr'}); ex.update({f'hands/{e}-hand-fingers-diameter-decr': .8 for e in 'lr'}); ex.update({f'cheek/{e}-cheek-volume-decr': 1. for e in 'lr'}); ex.update({f'cheek/{e}-cheek-bones-incr': .8 for e in 'lr'}); ex.update({'head/head-fat-decr': 1., 'head/head-scale-vert-incr': .55, 'neck/neck-scale-vert-incr': .5, 'neck/neck-scale-horiz-decr': .6, 'expression/units/caucasian/nose-compression': .5, 'expression/units/caucasian/eyebrows-left-inner-up': .9, 'expression/units/caucasian/eyebrows-right-inner-up': .9, 'expression/units/caucasian/eye-left-opened-up': .8, 'expression/units/caucasian/eye-right-opened-up': .8, 'nose/nose-volume-decr': .6})
    orig = mh.body
    try:
        avant = []; mh.body = lambda **k: (avant.append(orig(**k)), crier(avant[0]))[1]; s = Perso(name, dict(gender=0 if girl else 1, ages={'old': .75, 'young': .25}, height=.80, weight=0., muscle=.12, extra=ex), fore=.34, arms=.20, curl={'l': {'all': (.10, .55, .45), 'thumb': .2}, 'r': {'all': (.05, .60, .40), 'thumb': .15}})
    finally: mh.body = orig
    kn = s.j('calf_l')[2]; hip = s.j('thigh_l')[2]; ez = s.eye[2]; r = np.random.RandomState(seed + 3); K = r.rand(24)
    def dechire(q, fs, w): # l'ourlet et les poignets partent en lambeaux
        a = np.arctan2(q[:, 1], q[:, 0]); jag = np.interp(a, np.linspace(-np.pi, np.pi, 24), K * .8 + .2 * np.roll(K, 5), period=2 * np.pi); arm = w[:, [N[x] for x in ('lowerarm_l', 'hand_l', 'lowerarm_r', 'hand_r', 'upperarm_l', 'upperarm_r')]].sum(1); k = np.clip((hip - .06 - q[:, 2]) / .30, 0, 1) * (arm < .3); q = q.copy(); q[:, 2] += k * jag * (hip - q[:, 2]) * .62; return q
    linge = (.235, .222, .190) if not girl else (.20, .20, .205); mt = nt.fabric('chemise', linge, tuple(x * .55 for x in linge), dirt=((.060, .042, .030), .80), hem=((.030, .022, .018), .20, .95, .9), wear=.35, folds=.5, seed=seed)
    robe(s, 'chemise', mt, kn - (.16 if girl else .02), flare=.34, ease=.010, wave=.13, nw=8, sleeve=.46, armease=.010, mass=.30, tension=6, bend=.06, shrink=-.16, tris=2700, post=dechire); wa = s.W[:, [N[x] for x in ('lowerarm_l', 'lowerarm_r')]].sum(1); wh = R['w'][:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1); wd = R['w'][:, [N['head'], N['neck_01']]].sum(1); s.dele |= ~((s.B[:, 2] > s.j('neck_01')[2] - .075) & (wd > .3) | (wa + wh > .35) | (s.B[:, 2] < kn + .10))
    c, _ = s.head(); mo = s.B[mh.groupverts('joint-mouth')].mean(0) if len(mh.groupverts('joint-mouth')) else np.array([0, c[1] - .08, ez - .07])
    def noir(m, col):
        X = m.xyz(); ab = m.math('ABSOLUTE', X[0]); ex_ = abs(float(s.eye[0]))
        dx, dz = m.math('SUBTRACT', ab, ex_), m.math('SUBTRACT', X[2], float(ez)); r2 = m.math('SQRT', m.add(m.mul(dx, dx), m.mul(m.mul(dz, dz), 1.5))); av = m.step(X[1], float(c[1]) + .01, float(c[1]) - .02)
        col = m.mix(m.mul(m.mul(m.step(m.add(r2, m.mul(m.noise(60, 4), .010)), .046, .016), av), .96), col, (.010, .007, .008)); # orbites
        zm = float(mo[2]) - .012; mx, mz = X[0], m.math('SUBTRACT', X[2], zm); r3 = m.math('SQRT', m.add(m.mul(m.mul(mx, mx), 1.7), m.mul(m.mul(mz, mz), .55))); col = m.mix(m.mul(m.mul(m.step(m.add(r3, m.mul(m.noise(45, 4), .016)), .052, .026), av), .80), col, (.030, .012, .012))
        col = m.mix(m.mul(m.step(X[1], float(c[1]) - .040, float(c[1]) - .058, 1, 0), m.mul(m.step(r3, .042, .030), av)), col, (.006, .003, .003)) # gorge
        n = m.noise(11, 5, .62, dist=1.6); vv = m.mul(m.step(m.math('ABSOLUTE', m.math('SUBTRACT', n, .5)), .012, .0), m.step(m.noise(7, 3), .40, .58)); m.bump(vv, .30, .0014); col = m.mix(m.mul(vv, .50), col, (.080, .085, .125)); m.bump(m.noise(70, 5, .7), .35, .0022); return m.mix(m.mul(m.step(m.xyz()[2], .30, .0), .8), col, (.035, .028, .024))
    inn = dedans(avant[0]); creux = [f for f, k in zip(s.F, inn) if k]; creux = Cont(creux)
    s.skin(nt.skin('peau', OF if girl else OM, tint=(.80, .86, .90), pale=.42, palec=(.30, .32, .32), blotch=.70, blotchc=(.17, .155, .175), dirt=((.05, .04, .035), .55), sat=.35, rough=.42, extra=noir, scalp=(.10, .10, .10)), tete=2600, mains=1300, jambes=1100, bras=900, where=lambda c, f: f not in creux)
    q, F, w = cloth.compact(s.B, [f for f, k in zip(s.F, inn) if k], s.W); m = nt.M('gorge'); s.part('gorge', q, F, w, m.out(m.mix(m.step(m.noise(50, 4), .4, .7), (.004, .002, .002), (.020, .005, .005)), .80), 420, sub=1, scale=.8)
    if girl: s.hairs('long01', (.045, .040, .042))
    s.extra['skirt'] = [round(float(kn), 3), .8]; s.extra['meta'] = {'bouche': [0, round(float(mo[2]) - .03, 4), round(float(mo[1]), 4)]}; s.finish(preview=SHOTS + name)
def hurleuse(): hurleur('hurleuse', 1, 1)
def hurleur_grand(): hurleur('hurleur', 0, 5)
C.CAST.update(hurleuse=hurleuse, hurleur=hurleur_grand)
if __name__ == '__main__':
    for n in sys.argv[1:]: C.CAST[n]()

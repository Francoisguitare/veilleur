"""Les grandes figures : une par aventure. python grands.py nom [nom…]"""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *
import cast as C
OF, OM, MM = SK('old_caucasian_female/textures/old_lightskinned_female_diffuse.png'), SK('old_caucasian_male/textures/old_lightskinned_male_diffuse.png'), SK('middleage_caucasian_male/textures/middleage_lightskinned_male_diffuse.png')
def poil(name, c, c2, rough=.6):
    """matière de barbe : brins clairs et sombres dans le sens de la mèche (attribut u : travers, t : longueur)"""
    m = nt.M(name); f = m.noise(260, 4, .6, stretch=(1, 1, .05)); q = m.mix(m.step(f, .35, .68), c2, c); q = m.mix(m.mul(m.step(m.point(), .49, .43), .7), q, tuple(x * .35 for x in c2)); m.bump(f, .45, .0016); return m.out(q, rough)
def meches(s, name, roots, mat, tris, k=6, seed=0, bone='head'):
    """mèches effilées. roots : [(départ, direction, longueur, largeur, courbure vers le bas, normale)]"""
    V, F = [], []; r = np.random.RandomState(seed)
    for p, d, L, w, g, n in roots:
        p, d, n = np.array(p, float), norm(np.array(d, float)), norm(np.array(n, float)); o = len(V); ph = r.rand(2) * 6
        for i in range(k + 1):
            t = i / k; q = p + d * L * t + np.array([0, 0, -1]) * g * L * t * t + n * .10 * L * np.sin(t * 2.4) * .5 + (np.cross(d, n) * np.sin(t * 5 + ph[0]) + n * np.sin(t * 4 + ph[1]) * .6) * L * .075; tg = norm(d + np.array([0, 0, -2 * g * t])); u = norm(np.cross(tg, n)); h = np.cross(u, tg); ww = w * (1 - t ** 1.7) * (.72 + .5 * np.sin(min(1, t * 2.2) * 1.57)) + .0007
            for a in range(4): b = a * np.pi / 2; V.append(q + u * np.cos(b) * ww + h * np.sin(b) * ww * .55)
        F += [[o + i * 4 + a, o + i * 4 + (a + 1) % 4, o + (i + 1) * 4 + (a + 1) % 4, o + (i + 1) * 4 + a] for i in range(k) for a in range(4)]
    V = np.array(V); return s.part(name, V, F, s.rigid(len(V), bone), mat, tris, sub=0, scale=1.2)
def skull(s): return surf(s, s.B, [f for f in cloth.gfaces(['body'])[0]])
def cadran(s, p, n, r, bone=None, rim=None):
    """montre ronde : boîtier et cadran"""
    n = norm(np.array(n, float)); u = norm(np.cross([0, 0, 1], n)); w = np.cross(n, u); seg = 28; im = Image.new('RGB', (256, 256), (214, 200, 164)); d = ImageDraw.Draw(im)
    for i in range(12): a = i * np.pi / 6; d.line((128 + 98 * np.sin(a), 128 - 98 * np.cos(a), 128 + (76 if i % 3 == 0 else 86) * np.sin(a), 128 - (76 if i % 3 == 0 else 86) * np.cos(a)), fill=(24, 18, 14), width=9 if i % 3 == 0 else 5)
    for a, L, ww in ((1.55, 56, 10), (.18, 80, 6)): d.line((128, 128, 128 + L * np.sin(a), 128 - L * np.cos(a)), fill=(20, 14, 12), width=ww)
    d.ellipse((118, 118, 138, 138), fill=(20, 14, 12)); f = C.TMP + 'montre.png'; im.save(f)
    prof = [(1.0, 0), (1.12, .10), (1.16, .26), (1.10, .36), (1.0, .38), (.97, .30)]; V, F = [], []
    for k, h in prof:
        for j in range(seg): a = 2 * np.pi * j / seg; V.append(np.array(p) + (u * np.cos(a) + w * np.sin(a)) * r * k + n * r * h)
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(len(prof) - 1) for j in range(seg)]; W1 = lambda q: s.rigid(len(q), bone) if bone else np.repeat(cloth.near(s.robe[0], s.robe[2], np.array([p]), 8), len(q), 0); V = np.array(V); s.part('boitier', V, F, W1(V), rim or GOLD('boitier'), 150, scale=1.8)
    V = np.array([np.array(p) + n * r * .29] + [np.array(p) + (u * np.cos(2 * np.pi * j / seg) + w * np.sin(2 * np.pi * j / seg)) * r * .98 + n * r * .29 for j in range(seg)]); T = np.array([[.5, .5]] + [[.5 + .5 * np.cos(2 * np.pi * j / seg), .5 + .5 * np.sin(2 * np.pi * j / seg)] for j in range(seg)]); F = [[0, 1 + j, 1 + (j + 1) % seg] for j in range(seg)]
    m = nt.M('cadran'); nn = norm(n); X = m.xyz(); img, al = m.front(f, float(p[0] - r), float(p[0] + r), float(p[2] - r), float(p[2] + r)); s.part('cadran', V, F, W1(V), m.out(img, .3), 30, scale=2.4)
def chaine(s, a, b, sag, T=None, r=.0032, mat=None, n=26):
    """chaîne fine qui pend entre deux points"""
    P = [np.array(a) * (1 - t) + np.array(b) * t + np.array([0, 0, -sag * 4 * t * (1 - t)]) for t in np.linspace(0, 1, n)]; P = np.array(P)
    if T is not None:
        for q in P: h, m = hit(T, (q[0], -1, q[2]), (0, 1, 0), 2.); q[1] = h[1] - .005 if h is not None else q[1]
    V, F = [], []
    for i, p in enumerate(P):
        d = norm(P[min(n - 1, i + 1)] - P[max(0, i - 1)]); u = norm(np.cross(d, [0, 1, .1])); w = np.cross(d, u); rr = r * (1.35 if i % 2 else .8)
        for j in range(5): a_ = 2 * np.pi * j / 5; V.append(p + (u * np.cos(a_) + w * np.sin(a_)) * rr)
    F = [[i * 5 + j, i * 5 + (j + 1) % 5, (i + 1) * 5 + (j + 1) % 5, (i + 1) * 5 + j] for i in range(n - 1) for j in range(5)]; V = np.array(V); s.part('chaine', V, F, cloth.near(s.robe[0], s.robe[2], V, 6), mat or GOLD('chaine'), 200, scale=1.1)
AG = dict(height=.62, weight=.40)
def b_orsel():
    s = Perso('b_orsel', dict(gender=0, ages={'old': .62, 'young': .38}, height=.78, weight=.34, muscle=.30), fore=.42, arms=.16, curl={'l': .30, 'r': .30}); blk = (.020, .018, .022)
    def vel():
        m = nt.M('velours'); c = m.mix(m.step(m.noise(7, 5), .3, .7), tuple(x * .6 for x in blk), blk); c = m.mix(m.mul(m.step(m.point(), .515, .58), .7), c, (.085, .076, .092)); c = m.mix(m.mul(m.step(m.xyz()[2], .30, .0), .45), c, (.075, .066, .058)); m.bump(m.noise(20, 4), .3, .004); return m.out(c, m.step(m.noise(14, 4), .35, .7, .62, .9))
    robe(s, 'robe', vel(), .012, flare=.60, ease=.007, wave=.11, nw=11, rows=20, frames=46, cut=.05, sleeve=.98, mass=.28, tension=12, bend=.25, shrink=-.10, collar=.040, tris=3400, armease=.006, kmax=.95); q, fs, w = s.robe; T = surf(s, q, fs); zn = q[:, 2].max()
    # col de dentelle montant, boutons de jais, montre
    nk = max(cloth.loops(fs), key=lambda l: q[l][:, 2].mean()); lp = q[nk]; cn = lp.mean(0); la = np.arctan2(lp[:, 1] - cn[1], lp[:, 0] - cn[0]); o_ = np.argsort(la); la, lp = la[o_], lp[o_]; V = []; na = 96
    for i in range(na):
        a = -np.pi + 2 * np.pi * i / na; e = np.array([np.interp(a, la, lp[:, k_], period=2 * np.pi) for k_ in range(3)]); d = np.array([np.cos(a), np.sin(a), 0])
        for j, (dr, dz) in enumerate(((.0015, -.012), (.0035, -.002), (.006, .005), (.0045 + .0022 * np.sin(a * 24), .011 + .003 * np.sin(a * 24)))): V.append(e + d * dr + [0, 0, dz])
    F = [[i * 4 + j, ((i + 1) % na) * 4 + j, ((i + 1) % na) * 4 + j + 1, i * 4 + j + 1] for i in range(na) for j in range(3)]; V = np.array(V); s.part('dentelle', V, F, cloth.near(q, w, V, 8), nt.fabric('dentelle', (.46, .43, .36), dirt=((.2, .17, .13), .4)), 380, solid=.0015)
    pts = []
    for i in range(9): p, n = hit(T, (0, -1, zn - .045 - i * .036), (0, 1, 0), 2.); p is not None and i != 4 and pts.append((p, n if n[1] < 0 else -n))
    bead(s, pts, .0068, nt.plain('jais', (.012, .011, .013), .16), tris=360); p, n = hit(T, (0, -1, zn - .045 - 4 * .036), (0, 1, 0), 2.); n = n if n[1] < 0 else -n; cadran(s, p + n * .003, n, .030); hidebody(s, -1, neck=-.030)
    # cheveux tirés et chignon
    s.hairs('ponytail01', (.80, .78, .76), grey=True, cut=lambda f: f[:, 1].max() < s.head()[0][1] + .135 and f[:, 2].min() > s.eye[2] - .075); c, _ = s.head(); b0 = np.array([0, max(p[1] for p in bl.coords(s.hair['o'])) + .012, s.eye[2] + .070]); V, F = [], []
    for i in range(20):
        for j in range(30): a, b = 2 * np.pi * j / 30, np.pi * i / 19; f = 1 + .07 * np.sin(a * 3 + b * 5) + .02 * np.sin(a * 9 + b * 11); V.append(b0 + np.array([np.sin(b) * np.cos(a) * .040, -np.cos(b) * .030 * -1, np.sin(b) * np.sin(a) * .038]) * f)
    F = [[i * 30 + j, i * 30 + (j + 1) % 30, (i + 1) * 30 + (j + 1) % 30, (i + 1) * 30 + j] for i in range(19) for j in range(30)]; m = nt.M('chignon'); f = m.noise(210, 4, .6, stretch=(.18, 1, 1)); m.bump(f, .5, .002); s.part('chignon', np.array(V), F, s.rigid(len(V)), m.out(m.mix(m.step(f, .35, .7), (.11, .105, .10), (.40, .39, .37)), .5), 260)
    ez = s.eye[2]; lips2 = lambda m, c: m.mix(m.mul(m.mul(m.step(m.xyz()[2], ez - .080, ez - .074), m.step(m.xyz()[2], ez - .058, ez - .064)), m.mul(m.step(m.math('ABSOLUTE', m.xyz()[0]), .027, .018), .55)), c, (.30, .075, .070))
    s.skin(nt.skin('peau', browed(OF, 'eyebrow009', (.22, .20, .19), tilt=-.05, k=.7), tint=(.96, .92, .92), pale=.24, palec=(.58, .53, .50), blotch=.18, blotchc=(.40, .28, .28), rough=.50, sat=.85, extra=lips2, scalp=(.20, .195, .19)), tete=2000, mains=1000); s.eyes('grey_eye'); s.extra['skirt'] = [.012, 1]; s.finish(preview=SHOTS + 'b_orsel')
def b_directeur():
    s = Perso('b_directeur', dict(gender=1, ages={'young': 1}, height=.85, weight=.34, muscle=.45), fore=.26, arms=.17, curl={'l': .22, 'r': .22}); hip = s.j('thigh_l')[2]; blk = (.0125, .012, .0135)
    s.mhc('male_elegantsuit01', nt.recol('habit', blk, .034, .62, wear=.35, extra=lambda m, c: m.mix(m.math('MAXIMUM', m.step(c, .024, .050), m.mul(m.mul(m.step(m.math('ABSOLUTE', m.xyz()[0]), .026, .022), m.step(m.xyz()[2], s.j('neck_01')[2] - .27, s.j('neck_01')[2] - .24)), m.step(m.xyz()[1], .02, .0))), c, (.50, .48, .45))), 3000, comp=[7240], inflate=.002); s.mhc('male_elegantsuit01', nt.recol('pantalon', (.014, .0135, .015), .018, .7), 1000, comp=[1353], hide=False, keep=lambda q, f: q[:, 2].max() < hip + .10); s.mhc('shoes03', nt.recol('vernis', (.016, .014, .015), .007, .10), 700, hide=False)
    zg = s.j('neck_01')[2]; s.dele |= ~((s.B[:, 2] > zg - .06) | (R['w'][:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1) > .4)); q, F, w = cloth.compact(s.B, cloth.gfaces(['helper-tights'])[0], s.W); s.robe = (q, F, w)
    # queue-de-pie : deux pans derrière
    sp, pv = s.j('spine_01'), s.j('pelvis'); V, F = [], []
    for e in (-1, 1):
        o = len(V)
        for i in range(15):
            t = i / 14; z = hip + .10 - t * .56
            for j in range(7): u = j / 6; x = e * (.004 + (.155 * (1 - t) ** .8 + .062 * t) * u); y = pv[1] + .135 + .030 * t - .055 * (abs(x) / .15) ** 2 + .006 * np.sin(u * 7 + t * 3); V.append([x, y, z + .05 * u * (1 - t)])
        F += [[o + i * 7 + j, o + i * 7 + j + 1, o + (i + 1) * 7 + j + 1, o + (i + 1) * 7 + j] for i in range(14) for j in range(6)]
    V = np.array(V); W = np.array([skw(s, p, .9 * np.clip((hip + .06 - p[2]) / .25, 0, 1)) for p in V]); s.part('basques', V, F, W, nt.fabric('habit', blk, folds=.3, rough=.62), 420, sub=1, solid=.004)
    # nœud rouge, gants blancs, visage lisse, haut-de-forme
    c, _ = s.head(); zb = zg - .022; T = surf(s, *cloth.compact(s.B, cloth.gfaces(['body'])[0], s.W)[:2]); h, _n = hit(T, (0, -1, zb), (0, 1, 0), 2.); yb = min(h[1], min(p[1] for p in bl.coords(s.parts[0]['o']) if abs(p[0]) < .02 and abs(p[2] - zb) < .02)) - .008; V, F = [], []
    for e in (-1, 1):
        o = len(V)
        for i in range(8):
            t = i / 7; hh = .007 + .015 * t ** .8
            for j in range(10): a = 2 * np.pi * j / 10; V.append([e * (.004 + .038 * t), yb - .004 + .006 * np.cos(a) * (1.2 - .3 * t) + .010 * t * t, zb + hh * np.sin(a) * (1 + .06 * np.sin(a * 5))])
        F += [[o + i * 10 + j, o + i * 10 + (j + 1) % 10, o + (i + 1) * 10 + (j + 1) % 10, o + (i + 1) * 10 + j] for i in range(7) for j in range(10)]
    V = np.array(V); F = F; s.part('noeud', V, F, cloth.near(q, w, V, 8), nt.fabric('soie rouge', (.30, .014, .020), rough=.35, folds=.3), 260, sub=1); bead(s, [((0, yb - .006, zb), (0, -1, 0))], .009, nt.fabric('soie rouge2', (.26, .012, .018), rough=.35), 'noeud2', 60)
    def vis():
        m = nt.M('visage lisse', .4); q = m.mix(m.step(m.noise(9, 4), .3, .7), (.46, .335, .285), (.52, .40, .345)); q = m.mix(m.mul(m.step(m.noise(28, 5), .5, .75), .18), q, (.42, .27, .24)); m.bump(m.voro(700), .1, .0004); return m.out(q, .40)
    s.hairs('short02', (.30, .28, .27), under=.050); zh = s.eye[2] + .050; blank(s, vis(), sigma=(2.8, 2.6), keep=.0, zlo=s.eye[2] - .116, zhi=zh + .02, shape=lambda a, z: .0016 + 0 * a * z); s.skin(nt.skin('peau', M1, tint=(.96, .92, .90), pale=.72, palec=(.49, .365, .315), rough=.42, sat=.7), tete=1100, mains=10); Wh = R['w'][:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1); g = [f for f in s.F if Wh[f].mean() > .5]; qg, Fg, wg = cloth.compact(s.B + cloth.vnormals(s.B, s.F) * .0012, g, s.W); s.parts = [p for p in s.parts if p['name'] != 'mains']; s.part('gants', qg, Fg, wg, nt.fabric('coton', (.62, .60, .57), dirt=((.25, .2, .17), .2)), 900, sub=1)
    m = nt.M('haut-de-forme'); X = m.attr('ruban'); q_ = m.mix(m.step(m.noise(9, 5), .3, .7), (.012, .011, .013), (.020, .019, .022)); q_ = m.mix(X, q_, (.20, .012, .016)); f = m.noise(240, 3, stretch=(1, 1, .08)); m.bump(f, .12, .0006); s.lathe_hat('haut-de-forme', [(1, .044, .004, .1), (1, .047, .010, .1), (1, .042, .012, .1), (1, .010, .003, .1), (1, .006, .010, .1), (1, .005, .045, .2), (1, .005, .10, .4), (1, .010, .150, .7), (1, .015, .172, .9), (.96, .014, .178, 1), (.5, 0, .177, 1), (.02, 0, .176, 1)], m.out(q_, m.step(X, .4, .6, .26, .5)), zh, tilt=-.06, pad=.002, tris=900); o = s.parts[-1]['o']; p = bl.coords(o); dz = p[:, 2] - (zh - .06 * (p[:, 1] - c[1])); x = o.data.attributes.new('ruban', 'FLOAT', 'POINT'); x.data.foreach_set('value', ((dz > .008) & (dz < .044) & (np.linalg.norm(p[:, :2] - c[:2], axis=1) < .128)).astype(np.float32)); s.extra['skirt'] = [round(hip - .46, 3), .5]; s.finish(preview=SHOTS + 'b_directeur')
def b_gardien():
    s = Perso('b_gardien', dict(gender=1, ages={'old': .85, 'young': .15}, height=.70, weight=.62, muscle=.55), fore=.26, arms=.24, curl={'l': .34, 'r': .34}); kn = s.j('calf_l')[2]; y = (.135, .115, .030)
    q, fs, w = manteau(s, OIL(y, wet=.20, hem=((.05, .06, .03), .15, .9, .7)), kn - .10, nt.metal('agrafe', (.40, .40, .36), .35, (.06, .10, .07), .7), n=5, flare=.44, ease=.032, tris=2900, collar=.012); collar(s, q, fs, w, OIL(tuple(x * .9 for x in y), wet=.25), side=.11, back=.12, front=.13, gap=.16, sq=3, lift=.006, solid=.005, tris=480); T = surf(s, q, fs)
    jean(s, (.04, .045, .05), kn - .045); s.mhc('shoes04', nt.recol('botte', (.022, .026, .024), .02, .22), 520, hide=False); hidebody(s, -1, neck=-.045); s.hairs('short01', (1.0, 1.0, .95), under=.030); c, _ = s.head(); ez = s.eye[2]
    s.skin(nt.skin('peau', OM, tint=(.60, .78, .76), pale=.30, palec=(.25, .34, .32), blotch=.4, blotchc=(.20, .28, .28), sat=.6, rough=.30, scalp=(.12, .125, .12)), tete=2000, mains=1100); s.eyes('ice_eye')
    # barbe : trois rangs de mèches
    Tk = skull(s); roots = []; r = np.random.RandomState(4); mo = ez - .068
    for zz, L0, a1, n in ((mo - .010, .085, 1.15, 40), (mo - .020, .115, 1.08, 38), (mo - .030, .130, .95, 34), (mo - .040, .135, .75, 26), (mo - .048, .120, .5, 16)):
        for i in range(n):
            a = -a1 + 2 * a1 * (i + r.rand() * .5) / (n - .5); z = zz + .034 * (abs(a) / 1.15) ** 2; o = np.array([c[0], c[1], z]); d = np.array([np.sin(a), -np.cos(a), 0]); h, nn = hit(Tk, o + d * .3, -d, .3)
            if h is None: continue
            L = L0 * (1 - .45 * (abs(a) / 1.2) ** 1.5) * r.uniform(.8, 1.15); roots.append((h - d * .003, d * .55 + [0, 0, -1], L, .0068, .15, d))
    for e in (-1, 1): # moustache
        for i in range(16): a = e * (.03 + i * .023); z = ez - .060 - .010 * (i / 16) ** 2; d = np.array([np.sin(a), -np.cos(a), 0]); h, nn = hit(Tk, np.array([c[0], c[1], z]) + d * .3, -d, .3); h is not None and roots.append((h - d * .002, d * .5 + [e * .55, 0, -.75], .050 * r.uniform(.8, 1.15), .0052, .35, d))
    meches(s, 'barbe', roots, poil('barbe', (.44, .46, .42), (.17, .20, .18)), 2600, k=4); suroit(s, OIL((.125, .105, .028), wet=.2), z=.036)
    al = nt.M('algue'); ac = al.mix(al.step(al.noise(30, 4), .35, .7), (.035, .055, .018), (.085, .095, .030)); al.bump(al.noise(60, 4), .5, .003); zn = q[:, 2].max(); algue(s, T, [(np.cos(a) * .15, np.sin(a) * .11 + s.j('spine_03')[1], z) for a, z in ((-2.2, zn - .07), (-.8, zn - .10), (.4, zn - .08), (2.7, zn - .07), (1.6, zn - .06), (-1.9, zn - .30), (-1.1, zn - .42))], al.out(ac, .2), L=(.35, .7), w=.012, seed=3, base=(q, w), tris=640); s.finish(preview=SHOTS + 'b_gardien')
def b_contremaitre():
    s = Perso('b_contremaitre', dict(gender=1, ages={'old': .45, 'young': .55}, height=.80, weight=.60, muscle=.62), fore=.26, arms=.22, curl={'l': .55, 'r': .55}); kn = s.j('calf_l')[2]; co = (.034, .029, .027); coal = (.014, .013, .013)
    mt = lambda c: nt.fabric('drap', c, tuple(x * .55 for x in c), folds=.3, wear=.5, dirt=(coal, .5), hem=((.045, .040, .036), .10, .9, .55)); q, fs, w = manteau(s, mt(co), kn - .13, nt.metal('laiton', (.50, .36, .14), .32, (.12, .09, .04), .6), n=4, two=.055, flare=.30, ease=.024, tris=2900, br=.0115); collar(s, q, fs, w, nt.fabric('col', (.022, .019, .018), folds=.4), side=.115, back=.11, front=.17, gap=.24, sq=3, lift=.008, solid=.007, tris=560); T = surf(s, q, fs); zn = q[:, 2].max()
    jean(s, (.030, .028, .027), kn - .075); s.mhc('shoes03', nt.recol('botte', (.024, .018, .015), .008, .3, dirt=(coal, .6)), 620, hide=False); hidebody(s, -1, neck=-.045); foulard(s, nt.fabric('cravate', (.16, .018, .016), folds=.5, dirt=(coal, .4)), dz=-.004, r=.012, k=.7)
    z0 = s.j('spine_02')[2]; chaine(s, (-.085, -.2, z0), (.085, -.2, z0 + .02), .055, T); p, n = hit(T, (-.095, -1, z0 - .005), (0, 1, 0), 2.); n = n if n[1] < 0 else -n; cadran(s, p + n * .004, n, .023)
    s.hairs('short02', (.16, .14, .13), under=.040); c, _ = s.head(); ez = s.eye[2]; s.skin(nt.skin('peau', browed(MM, 'eyebrow012', (.045, .036, .032), tilt=-.30, k=.95, thick=1.25), tint=(.95, .86, .80), dirt=(coal, .42, 11), blotch=.25, blotchc=(.38, .20, .17), rough=.48, scalp=(.02, .017, .016)), tete=2000, mains=1100); s.eyes('brown_eye'); Tk = skull(s); roots = []; r = np.random.RandomState(9)
    for e in (-1, 1): # grosse moustache en guidon
        for lay in (0, 1):
            for i in range(13): a = e * (.02 + i * .030); z = ez - .059 - .004 * lay - .007 * (i / 12) ** 2; d = np.array([np.sin(a), -np.cos(a), 0]); h, nn = hit(Tk, np.array([c[0], c[1], z]) + d * .3, -d, .3); h is not None and roots.append((h - d * .001 + d * .0035 * lay, d * (.22 - .10 * i / 12) + [e * 1.0, 0, -.40 + .26 * i / 12], .038 * r.uniform(.85, 1.15), .0060, -.30, d))
    meches(s, 'moustache', roots, poil('moustache', (.060, .046, .038), (.020, .016, .014)), 900, k=5)
    s.lathe_hat('melon', [(1, .036, .010, .2), (1, .040, .006, .2), (1, .034, -.004, .2), (1, .012, -.004, .1), (1, .007, .004, .1), (1, .007, .030, .1), (.97, .007, .062, .3), (.82, .004, .094, .6), (.52, 0, .116, .9), (.22, 0, .124, 1), (.01, 0, .125, 1)], nt.fabric('feutre', (.020, .018, .018), rough=.75, dirt=((.06, .055, .05), .3)), ez + .050, tilt=-.10, pad=.002, tris=760); s.finish(preview=SHOTS + 'b_contremaitre')
def b_montreur():
    s = Perso('b_montreur', dict(gender=1, ages={'young': .6, 'old': .4}, height=.90, weight=.36, muscle=.5), fore=.40, arms=.30, curl={'l': {'all': [.35, .55, .4], 'thumb': .3}, 'r': {'all': [.35, .55, .4], 'thumb': .3}}); wine = (.065, .010, .026)
    def vel(n, c, h):
        m = nt.M(n); q = m.mix(m.step(m.noise(6, 5), .3, .7), tuple(x * .5 for x in c), c); q = m.mix(m.mul(m.step(m.point(), .515, .58), .75), q, tuple(x * 2.0 + .012 for x in c)); q = m.mix(m.mul(m.step(m.xyz()[2], h, .0), .55), q, (.030, .022, .022)); m.bump(m.noise(18, 4), .3, .004); return m.out(q, .8)
    robe(s, 'manteau', vel('velours', wine, .3), .015, flare=.78, ease=.020, wave=.16, nw=12, rows=20, frames=46, cut=.08, sleeve=.95, mass=.30, tension=9, bend=.12, shrink=-.14, collar=.016, tris=3400, armease=.030, kmax=.95); q, fs, w = s.robe; T = surf(s, q, fs); zn = q[:, 2].max()
    collar(s, q, fs, w, vel('pèlerine', (.022, .012, .020), -1), side=.255, back=.23, front=.24, gap=.10, sq=2.4, lift=.012, solid=.006, tris=1100, rows=14, cols=84, wavy=.004, name='pelerine'); hidebody(s, -1, neck=-.045)
    pts = []
    for i in range(2): p, n = hit(T, ((i * 2 - 1) * .035, -1, zn - .035), (0, 1, 0), 2.); p is not None and pts.append((p + [0, -.012, 0], n if n[1] < 0 else -n))
    bead(s, pts, .014, GOLD('agrafe'), tris=140); len(pts) == 2 and chaine(s, pts[0][0] + [0, -.006, 0], pts[1][0] + [0, -.006, 0], .018, None, .0036)
    # collerette sombre
    k = q[:, 2] > zn - .012; cn = q[k].mean(0); rn = np.linalg.norm(q[k][:, :2] - cn[:2], axis=1).max(); V = []; na, rows = 156, 6
    for i in range(na):
        a = 2 * np.pi * i / na
        for j in range(rows): t = j / (rows - 1); r = rn * .84 + .070 * t; V.append([cn[0] + np.cos(a) * r, cn[1] + np.sin(a) * r * .95, zn + .010 + (.014 * t ** .7) * np.sin(a * 17) - .020 * t ** 1.6])
    F = [[i * rows + j, ((i + 1) % na) * rows + j, ((i + 1) % na) * rows + j + 1, i * rows + j + 1] for i in range(na) for j in range(rows - 1)]; V = np.array(V); s.part('collerette', V, F, cloth.near(q, w, V, 8), nt.fabric('dentelle', (.42, .38, .30), dirt=((.16, .11, .08), .6), folds=.2), 1000, solid=.0015, scale=1.05)
    s.hairs('long01', (.22, .20, .20), under=.045, cut=lambda f: f[:, 2].max() > s.eye[2] - .10); c, _ = s.head(); ez, ex = s.eye[2], abs(s.eye[0]); s.skin(nt.skin('peau', M1, tint=(.93, .88, .86), pale=.35, palec=(.50, .46, .44), blotch=.3, blotchc=(.35, .25, .27), rough=.45, scalp=(.02, .018, .018)), tete=1500, mains=10); Wh = R['w'][:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1); g = [f for f in s.F if Wh[f].mean() > .5]; qg, Fg, wg = cloth.compact(s.B + cloth.vnormals(s.B, s.F) * .0014, g, s.W); s.parts = [p for p in s.parts if p['name'] != 'mains']; s.part('gants', qg, Fg, wg, nt.fabric('coton', (.55, .53, .49), dirt=((.22, .17, .14), .35)), 1100, sub=1); s.eyes('ice_eye')
    # masque de comédie au long nez : loup d'ivoire, percé pour les yeux
    im = Image.new('RGBA', (768, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for e in (-1, 1):
        x = 384 + e * 197; d.ellipse((x - 92, 196, x + 92, 292), fill=(10, 8, 9, 255)); d.arc((x - 150, 84, x + 150, 300), 205 if e < 0 else 215, 325 if e < 0 else 335, fill=(70, 22, 22, 255), width=17); d.line((x - 40, 320, x - 30, 420), fill=(120, 30, 26, 200), width=8)
    im = im.filter(ImageFilter.GaussianBlur(1.6)); f_ = C.TMP + 'loup.png'; im.save(f_)
    def iv():
        m = nt.M('ivoire', .4); g = m.mix(m.step(m.noise(12, 5), .32, .72), (.46, .39, .27), (.60, .54, .42)); g = m.mix(m.mul(m.step(m.point(), .49, .42), .8), g, (.16, .11, .07)); i, a = m.front(f_, -ex * 1.95, ex * 1.95, ez - .046, ez + .040); g = m.mix(a, g, i); m.bump(m.noise(30, 5), .2, .002); m.bump(m.voro(60), .1, .0012); return m.out(g, .30)
    mi = iv(); V, f, _, A = facegrid(s, (-1.15, 1.15), lambda a: (ez - .030 - .012 * np.cos(a * 1.3) - .010 * np.exp(-(a / .2) ** 2), ez + .052 + .006 * np.cos(a * 2)), (56, 22), .0065, (2.6, 2.0)); Vv = V.reshape(-1, 3); s.part('loup', Vv, f, s.rigid(len(Vv)), mi, 900, sub=1, solid=.0035, scale=1.9)
    yf = V[28, 6]; n0 = np.array([0, yf[1] + .012, ez - .010]); Vn = []; m_ = 18; kk = 14
    for i in range(kk + 1):
        t = i / kk; p = n0 + np.array([0, -.125 * t, -.012 * t - .040 * t * t]); r = .0215 * (1 - t) ** .72 + .0035
        for j in range(m_): a = 2 * np.pi * j / m_; Vn.append(p + np.array([np.cos(a) * r * .82, 0, np.sin(a) * r * 1.12]))
    F = [[i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j] for i in range(kk) for j in range(m_)] + [[kk * m_ + j for j in range(m_)]]; s.part('nez', np.array(Vn), F, s.rigid(len(Vn)), mi, 360, sub=1, scale=1.7)
    zh = ez + .056; m = nt.M('chapeau'); X = m.attr('ruban'); q_ = m.mix(m.step(m.noise(7, 5), .3, .7), (.014, .008, .013), (.030, .016, .026)); q_ = m.mix(X, q_, (.36, .25, .09)); m.bump(m.noise(20, 4), .2, .003); m.bump(m.noise(600, 2), .1, .0006); s.lathe_hat('chapeau', [(1, .140, .014, .3), (1, .144, .010, .3), (1, .120, .000, .3), (1, .060, -.008, .2), (1, .014, -.006, .1), (1, .008, .004, .1), (1, .008, .024, .1), (.94, .004, .070, .4), (.80, 0, .130, .8), (.56, 0, .190, 1), (.30, .0, .240, 1), (.02, 0, .268, 1)], m.out(q_, .85), zh, tilt=-.12, pad=.002, tris=1000, noise=.004, back=.0); o = s.parts[-1]['o']; p = bl.coords(o); dz = p[:, 2] - (zh - .12 * (p[:, 1] - c[1])); x = o.data.attributes.new('ruban', 'FLOAT', 'POINT'); x.data.foreach_set('value', ((dz > .002) & (dz < .024) & (np.linalg.norm(p[:, :2] - c[:2], axis=1) < .125)).astype(np.float32)); s.extra['skirt'] = [.015, 1]; s.finish(preview=SHOTS + 'b_montreur')
GRANDS = [b_orsel, b_directeur, b_gardien, b_contremaitre, b_montreur]
C.CAST.update({f.__name__: f for f in GRANDS})
if __name__ == '__main__':
    for n in sys.argv[1:]: C.CAST[n]()

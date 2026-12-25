"""Le public du théâtre Corbin, 31 octobre 1949 : des gens changés en bois, en habits du dimanche.
LEGER=.17 TEXN=512 python salle.py nom [nom…]   puis figer.py les assied."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast
from cast import *
def visage_peint(f, iris=(70, 92, 96), levre=(150, 34, 30), poil=(38, 26, 20), cils=0, joue=.5, moust=0, rides=0, sourcil=15, paup=0, ouvert=1., g=1.22, b=1.18):
    """yeux, sourcils, joues, bouche peints au pinceau sur le bois"""
    k = 2; S = 768 * k; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); K = (30, 20, 16, 255); L = lambda *p: [(x * k, y * k) for x, y in p]
    def couche(fn, flou=0, al=1.):
        nonlocal im; q = Image.new('RGBA', (S, S), (0, 0, 0, 0)); fn(ImageDraw.Draw(q)); q = q.filter(ImageFilter.GaussianBlur(flou * k)) if flou else q
        if al < 1: a = np.asarray(q).copy(); a[..., 3] = (a[..., 3] * al).astype('uint8'); q = Image.fromarray(a)
        im = Image.alpha_composite(im, q)
    ell = lambda d, x, y, a, b, c: d.ellipse(((x - a) * k, (y - b) * k, (x + a) * k, (y + b) * k), fill=c)
    for e in (-1, 1):
        x = 384 + e * 150; couche(lambda d: ell(d, 384 + e * 212, 476, 78, 66, (178, 52, 40, 255)), 20, joue); couche(lambda d: ell(d, x, 284, 88, 52, (96, 62, 48, 255)), 14, .55)
        t = np.linspace(0, np.pi, 30); hh = 40 * ouvert * g; o = [(x + 70 * g * np.cos(a), 306 - hh * np.sin(a) ** .8) for a in t] + [(x - 70 * g * np.cos(a), 306 + 34 * g * np.sin(a) ** 1.1) for a in t]; couche(lambda d: d.polygon(L(*o), fill=(224, 212, 188, 255)), .8)
        ix = x - e * 3; q = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(q); ell(d, ix, 303, 35 * g, 35 * g, tuple(int(c * .45) for c in iris) + (255,)); ell(d, ix, 303, 30 * g, 30 * g, tuple(iris) + (255,)); [d.line(L((ix + 12 * g * np.cos(a), 303 + 12 * g * np.sin(a)), (ix + 29 * g * np.cos(a), 303 + 29 * g * np.sin(a))), fill=tuple(int(c * (1.35 if i % 2 else .75)) for c in iris) + (255,), width=3 * k) for i, a in enumerate(np.linspace(0, 6.2, 22))]; ell(d, ix, 303, 15 * g, 15 * g, K); ell(d, ix - 12, 289, 8, 8, (246, 242, 230, 255)); m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).polygon(L(*o), fill=255); q.putalpha(Image.fromarray((np.asarray(q)[..., 3].astype(float) * np.asarray(m) / 255).astype('uint8'))); im = Image.alpha_composite(im, q.filter(ImageFilter.GaussianBlur(.6 * k)))
        def lid(d): d.line(L(*[(x + 72 * g * np.cos(a), 306 - (hh + 2) * np.sin(a) ** .8) for a in t]), fill=K, width=(9 + 3 * cils) * k, joint='curve'); d.line(L(*[(x + 70 * g * np.cos(a), 306 + 35 * g * np.sin(a) ** 1.1) for a in t]), fill=(70, 44, 34, 255), width=4 * k, joint='curve'); d.line(L(*[(x + 76 * g * np.cos(a), 298 - (hh + 13) * np.sin(a) ** .7) for a in t[4:-4]]), fill=(92, 58, 42, 255), width=4 * k, joint='curve')
        couche(lid, .8)
        if cils: couche(lambda d: [d.line(L((x + e * 72 * g * np.cos(a), 306 - 41 * g * np.sin(a)), (x + e * 100 * g * np.cos(a * .8), 306 - 66 * g * np.sin(a * .9 + .12))), fill=K, width=5 * k) for a in (.12, .32, .54, .80, 1.08)], .7)
        def br(d):
            P = [(x + e * u * 1.1, y - 16) for u, y in ((-78, 224 + 6 * paup), (-30, 200), (24, 194), (72, 206), (100, 230))]; Q = np.array(P); u = np.linspace(0, 1, 5); v = np.linspace(0, 1, 40); X, Y = np.interp(v, u, Q[:, 0]), np.interp(v, u, Q[:, 1])
            for i in range(39): w = sourcil * (1 - .75 * v[i]); d.line(L((X[i], Y[i]), (X[i + 1], Y[i + 1])), fill=tuple(poil) + (255,), width=int(max(3, w) * k))
        couche(br, 1.4)
        if rides: couche(lambda d: [d.line(L((384 + e * 92, 470), (384 + e * 124, 520), (384 + e * 128, 566)), fill=(92, 58, 40, 255), width=5 * k, joint='curve')] + [d.line(L((x + e * 78, 312 + j * 15), (x + e * 118, 304 + j * 24)), fill=(92, 58, 40, 255), width=3 * k) for j in range(3)], 1.5, .75)
        couche(lambda d: d.line(L((384 + e * 104 * b, 562), (384 + e * 98 * b, 768)), fill=K, width=7 * k), .8)
    if rides: couche(lambda d: [d.line(L(*[(384 + u, 120 + j * 26 + 7 * np.cos(u / 60)) for u in range(-130, 131, 10)]), fill=(92, 58, 40, 255), width=4 * k, joint='curve') for j in range(3)], 1.6, .6)
    X_ = lambda x: 384 + (x - 384) * b; couche(lambda d: d.polygon(L(*[(X_(x), y) for x, y in ((384, 554), (330, 538), (298, 562), (340, 596), (384, 605), (428, 596), (470, 562), (438, 538))]), fill=tuple(levre) + (255,)), 1.); couche(lambda d: ell(d, 384, 583, 34, 7, tuple(min(255, int(c * 1.5 + 30)) for c in levre) + (255,)), 3, .6); couche(lambda d: d.line(L(*[(X_(x), y) for x, y in ((290, 560), (340, 569), (384, 564), (428, 569), (478, 560))]), fill=K, width=6 * k, joint='curve'), .8)
    if moust: # moustache peinte, poil à poil
        rs = np.random.RandomState(4); w = 150 if moust > 1 else 92; h = 50 if moust > 1 else 17
        def mo(d):
            for e in (-1, 1):
                for i in range(620 if moust > 1 else 240): u = rs.rand() ** .8; x0 = 384 + e * (4 + u * w); y0 = (516 if moust > 1 else 522) + 12 * u + rs.uniform(-1, 1) * h * (1 - u * .72); c = rs.uniform(.75, 1.35); d.line(L((x0, y0), (x0 + e * rs.uniform(10, 26), y0 + rs.uniform(3, 13))), fill=tuple(min(255, int(v * c)) for v in poil) + (255,), width=4 * k)
        couche(mo, .9)
    im.resize((768, 768), Image.LANCZOS).save(f); return f
def boule(c, r, R=None, seg=(14, 9)): a, b = seg; V = np.array([[np.cos(i) * np.sin(j), np.sin(i) * np.sin(j), np.cos(j)] for j in np.linspace(0, np.pi, b) for i in np.linspace(0, 2 * np.pi, a, endpoint=False)]) * np.array(r); V = V if R is None else V @ np.asarray(R).T; return V + np.array(c), [[i * a + j, (i + 1) * a + j, (i + 1) * a + (j + 1) % a, i * a + (j + 1) % a] for i in range(b - 1) for j in range(a)]
def ruban(s, p, d, k, mat, bone='head'):
    """nœud de ruban posé en p, coques dans la direction d"""
    d = norm(np.array(d, float)); n = norm(np.cross(d, [0, .3, 1])); u = np.cross(n, d); R = np.stack([d, n, u], 1); V, F = [], []
    for L in [boule((e * .030 * k, 0, .004 * k), (.030 * k, .010 * k, .019 * k)) for e in (-1, 1)] + [boule((0, -.004 * k, 0), (.009 * k, .010 * k, .011 * k))] + [boule((e * .014 * k, .002, -.032 * k), (.009 * k, .003 * k, .028 * k)) for e in (-1, 1)]: o = sum(map(len, V)); V.append(L[0]); F += [[i + o for i in f] for f in L[1]]
    V = np.concatenate(V) @ R.T + np.array(p); s.part('ruban', V, F, s.rigid(len(V), bone), mat, 300, scale=1.2)
def bois_gens(s, cheveux, img, raie=0, bas=.0, n=1.42, ton=(.44, .265, .140), sombre=(.17, .085, .040)):
    """tête et mains de bois peint ; les cheveux sont laqués et striés au ciseau"""
    c, _ = s.head(); ez, ex = s.eye[2], abs(s.eye[0]); H = .150 * n
    def paint(m, q):
        i, a = m.front(img, -ex * 2.55, ex * 2.55, ez + H * 306 / 768 - H, ez + H * 306 / 768); q = m.mix(m.mul(a, m.step(m.noise(60, 5), .86, .60)), q, i); X = m.xyz(); l = m.add(m.mul(m.math('SUBTRACT', X[1], c[1]), .78), m.math('SUBTRACT', X[2], ez)); l = m.add(l, m.mul(m.math('ABSOLUTE', m.math('SUBTRACT', X[0], raie)), -.10)) if raie else l; h = m.step(l, -.002 + bas, .002 + bas); st = m.noise(150, 3, .5, stretch=(1, .12, .30)); m.bump(m.mul(st, h), .5, .0016); hc = m.mix(m.step(st, .3, .7), tuple(x * .45 for x in cheveux), cheveux); return m.mix(h, q, hc)
    wd = nt.wood('visage de bois', ton, sombre, .36, paint=paint, scale=7); wl = nt.wood('main de bois', ton, sombre, .40, scale=7)
    blank(s, wd, sigma=(1.9, 1.7), az=1.25, zlo=ez - (.0835 if n < 1.2 else .098 * (1 + (n - 1) * .35)), tris=760, n=(64, 52), shape=lambda a, z: .012 * n * np.exp(-(a / .10) ** 2 - ((z + .032 * n) / (.017 * n)) ** 2) - .0025 * np.exp(-((np.abs(a) - .42) / .16) ** 2 - ((z - .004) / .018) ** 2)); s.skin(wd, tete=1000, mains=1000, bras=300, jambes=300)
    for p in s.parts:
        if p['name'] in ('mains', 'bras', 'jambes'): p['o'].data.materials.clear(); p['o'].data.materials.append(wl)
    return c, ez, ex
def seul_visage(s, haut=.06): zg = s.j('neck_01')[2]; s.dele |= ~((s.B[:, 2] > zg - haut) | (R['w'][:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1) > .4))
def costume(s, c, pant, chem=(.42, .40, .36), cravate=(.16, .02, .03)):
    hip = s.j('thigh_l')[2]; zg = s.j('neck_01')[2]
    s.mhc('male_elegantsuit01', nt.recol('costume', c, .062, .85, dirt=(tuple(x * .3 for x in c), .3), wear=.3), 2600, comp=[7240]); s.mhc('male_elegantsuit01', nt.recol('pantalon', pant, .018, .88), 800, comp=[1353], hide=False, keep=lambda q, f: q[:, 2].max() < hip + .10); souliers(s, 'shoes03', (.030, .020, .016), .008, .25); seul_visage(s); s.robe = cloth.compact(s.B, cloth.gfaces(['helper-tights'])[0], s.W)
def papillon(s, c):
    zb = s.j('neck_01')[2] - .020; yb = min(p[1] for p in bl.coords(s.parts[0]['o']) if abs(p[0]) < .02 and abs(p[2] - zb) < .02) - .004; V, F = [], []
    for e in (-1, 1): L = boule((e * .022, yb, zb), (.022, .006, .013)); o = sum(map(len, V)); V.append(L[0]); F += [[i + o for i in f] for f in L[1]]
    L = boule((0, yb - .004, zb), (.007, .007, .009)); o = sum(map(len, V)); V.append(L[0]); F += [[i + o for i in f] for f in L[1]]; V = np.concatenate(V); s.part('papillon', V, F, cloth.near(s.robe[0], s.robe[2], V, 8), nt.fabric('soie', c, rough=.4, folds=.2), 160)
def lunettes(s, r=.021):
    c, ez, ex = s.head()[0], s.eye[2], abs(s.eye[0]); T = surf(s, *[(bl.coords(p['o']), [list(f.vertices) for f in p['o'].data.polygons]) for p in s.parts if p['name'] == 'visage'][0]); V, F = [], []
    y = min(hit(T, (e * ex, -1, ez - .004), (0, 1, 0), 2.)[0][1] for e in (-1, 1)) - .018
    def L(P, r_): q = tube(P, r_, 6, 2); o = sum(map(len, V)); V.append(q[0]); F.extend([[i + o for i in f] for f in q[1]])
    for e in (-1, 1): L([(e * ex + r * np.cos(a), y + .004 * abs(np.cos(a)), ez - .006 + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 17)], .0014); L([(e * (ex + r), y + .004, ez - .004), (e * (ex + r + .010), y + .020, ez), (e * .076, c[1] + .010, ez + .004)], .0013)
    L([(-ex + r, y, ez - .004), (0, y - .003, ez + .003), (ex - r, y, ez - .004)], .0014); V = np.concatenate(V); s.part('lunettes', V, F, s.rigid(len(V)), nt.metal('écaille', (.10, .055, .025), .3), 420, scale=1.3)
WOOLY = lambda n, c: nt.fabric(n, c, tuple(x * .55 for x in c), folds=.22, wear=.25, dirt=(tuple(x * .3 for x in c), .3))
def fini(s): s.extra['skirt'] = s.extra.get('skirt') or [0, .8]; s.finish(preview=SHOTS + s.name)
def monsieur():
    s = corps('s_monsieur', 0); costume(s, (.036, .042, .066), (.030, .034, .052)); bois_gens(s, (.030, .020, .014), visage_peint(TMP + 'p1.png', (74, 58, 40), (118, 58, 46), (30, 20, 15), moust=1, joue=.35, sourcil=24), raie=.030); fini(s)
def chapeau():
    s = corps('s_chapeau', 0); costume(s, (.115, .088, .058), (.090, .070, .048)); bois_gens(s, (.115, .060, .028), visage_peint(TMP + 'p2.png', (62, 88, 78), (120, 56, 44), (72, 42, 24), joue=.45, sourcil=22, ouvert=.85)); s.mhc('fedora', nt.recol('feutre', (.085, .062, .042), .028, .92, wear=.5), 800, hide=False, inflate=.0055); fini(s)
def vieux():
    s = Perso('s_vieux', dict(gender=1, ages={'old': 1}, height=.45, weight=.62, muscle=.4), fore=.24, arms=.25, curl={'l': .36, 'r': .36}); costume(s, (.105, .105, .108), (.075, .075, .080)); bois_gens(s, (.55, .53, .49), visage_peint(TMP + 'p3.png', (92, 112, 122), (124, 62, 50), (198, 192, 180), moust=2, rides=1, joue=.55, sourcil=26, ouvert=.8), bas=.036); lunettes(s); fini(s)
def dame():
    s = corps('s_dame', 1); kn = s.j('calf_l')[2]; m = WOOLY('drap', (.185, .022, .040)); q, fs, w = manteau(s, m, kn + .04, GOLD(), n=3, flare=.20); collar(s, q, fs, w, nt.fabric('fourrure', (.060, .042, .032), folds=.9, weave=120), side=.112, back=.11, front=.125, gap=.13, sq=2.2, lift=.012, solid=.012, tris=700); hidebody(s, kn + .02); souliers(s, 'shoes03', (.05, .016, .02), .008, .25)
    c, ez, ex = bois_gens(s, (.22, .085, .030), visage_peint(TMP + 'p4.png', (56, 96, 72), (176, 18, 26), (92, 44, 24), cils=1, joue=.6, sourcil=9), bas=-.012); s.lathe_hat('béret', [(1, .003, -.006, 0), (1, .005, .004, 0), (1, .030, .014, .2), (1, .034, .028, .4), (.82, .010, .044, .7), (.3, 0, .050, .9), (.01, 0, .051, 1)], WOOLY('feutre', (.150, .018, .034)), ez + .056, tilt=-.30, pad=.001, tris=520, hair=False); V, F = boule((0, c[1] + .098, ez + .004), (.040, .034, .036)); s.part('chignon', V, F, s.rigid(len(V)), nt.wood('chignon', (.22, .085, .030), (.09, .03, .012), .35, scale=9), 160); fini(s)
def vieille():
    s = Perso('s_vieille', dict(gender=0, ages={'old': 1}, height=.40, weight=.60, muscle=.4), fore=.24, arms=.25, curl={'l': .36, 'r': .36}); kn = s.j('calf_l')[2]; m = WOOLY('drap noir', (.030, .028, .034)); q, fs, w = manteau(s, m, kn - .02, nt.metal('jais', (.05, .05, .06), .2), n=5, flare=.24); collar(s, q, fs, w, nt.fabric('dentelle', (.56, .52, .43), dirt=((.25, .18, .12), .4), folds=.3), side=.080, back=.09, front=.11, gap=.12, sq=3, lift=.005, solid=.003, tris=520, wavy=.004); hidebody(s, kn - .06); souliers(s, 'shoes03', (.02, .018, .018), .008, .3)
    c, ez, ex = bois_gens(s, (.50, .48, .46), visage_peint(TMP + 'p5.png', (104, 116, 124), (150, 48, 48), (150, 142, 132), rides=1, cils=0, joue=.6, sourcil=10, ouvert=.8), bas=-.006); V, F = boule((0, c[1] + .030, ez + .118), (.042, .042, .034)); s.part('chignon', V, F, s.rigid(len(V)), nt.wood('chignon', (.50, .48, .46), (.24, .22, .20), .4, scale=9), 200); T = [(np.sin(a) * .058, -np.cos(a) * .052 - .012 + c[1] * .4, s.j('neck_01')[2] - .010 - .040 * (np.cos(a) + 1) / 2) for a in np.linspace(-2.2, 2.2, 23)]; fini(s)
def fille():
    s = Perso('s_fille', dict(gender=0, ages={'child': 1}, weight=.35), fore=.28, arms=.28, curl={'l': .3, 'r': .3}); kn = s.j('calf_l')[2]; m = WOOLY('robe', (.060, .115, .175)); robe(s, 'robe', m, kn + .03, flare=.40, ease=.012, cut=.07, wave=.10, nw=8, rows=9, frames=34, mass=.2, tension=9, bend=.2, shrink=-.05, tris=2100, sleeve=.9, armease=.012); q, fs, w = s.robe; collar(s, q, fs, w, nt.fabric('col claudine', (.62, .59, .52), folds=.2), side=.070, back=.075, front=.075, gap=.10, sq=2.4, lift=.004, solid=.003, tris=420); hidebody(s, kn + .01); s.extra['skirt'] = [round(kn + .03, 3), .8]; souliers(s, 'shoes03', (.05, .02, .02), .008, .2)
    c, ez, ex = bois_gens(s, (.46, .27, .090), visage_peint(TMP + 'p6.png', (66, 100, 128), (170, 44, 44), (120, 76, 38), cils=1, joue=.75, sourcil=8, ouvert=1.1), bas=-.012, n=1.02); rb = nt.fabric('satin', (.46, .035, .045), rough=.42, folds=.4)
    for e in (-1, 1): V, F = boule((e * .086, c[1] + .012, ez - .012), (.022, .026, .048)); s.part('couette', V, F, s.rigid(len(V)), nt.wood('couette', (.46, .27, .090), (.22, .11, .035), .35, scale=9), 130); ruban(s, (e * .084, c[1] - .012, ez + .044), (.35 * e, -1 * 0 + .9, 0.1), .72, rb)
    fini(s)
def garcon():
    s = Perso('s_garcon', dict(gender=1, ages={'child': 1}, weight=.4), fore=.28, arms=.28, curl={'l': .3, 'r': .3}); veston(s, (.085, .105, .060), (.46, .42, .34), (.070, .058, .044), ('shoes01', (.07, .045, .03), .22, .5)); s.robe = cloth.compact(s.B, cloth.gfaces(['helper-tights'])[0], s.W); foulard(s, nt.fabric('foulard', (.36, .05, .04), folds=.5), dz=-.004, r=.010, k=.8); bois_gens(s, (.18, .085, .035), visage_peint(TMP + 'p7.png', (84, 66, 44), (158, 54, 46), (74, 42, 24), joue=.7, sourcil=14, ouvert=1.08), n=1.02); gavroche(s, (.075, .062, .044), z=.050); fini(s)
GENS = {f.__name__: f for f in (monsieur, chapeau, vieux, dame, vieille, fille, garcon)}
if __name__ == '__main__':
    for n in sys.argv[1:]: GENS[n]()

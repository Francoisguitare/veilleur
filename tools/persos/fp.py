"""Mains vues de ses propres yeux, et ce qu'elles tiennent : lanterne, lampe torche, diapason. python fp.py nom [nom…]"""
import sys, os, json, base64, time, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *
import cast as C, perso as PP
def assemble(s, groups, frame=None, preview=None, ao=.8, views=None):
    """pièces -> maillage fixe léger et une image. groups : [noms de pièces par matière] ; frame(V, normale?) : repère final"""
    lo = []
    for p in s.parts:
        o = p['o']; bpy.context.view_layer.update(); L = o.copy(); L.data = o.data.copy(); L.name = 'L_' + p['name']; bpy.context.collection.objects.link(L); L.data.materials.clear(); L.modifiers.new('t', 'TRIANGULATE'); bl.apply(L); n = len(L.data.polygons)
        if n > p['tris']: m = L.modifiers.new('d', 'DECIMATE'); m.ratio = p['tris'] / n; m.use_collapse_triangulate = True; bl.apply(L)
        L.data.shade_smooth(); p['lo'] = L; lo.append(L)
        if not p['uv'] or not L.data.uv_layers:
            while L.data.uv_layers: L.data.uv_layers.remove(L.data.uv_layers[0])
            L.data.uv_layers.new(name='uv'); smart(L)
        Perso.density(s, L, p['scale'])
    for o in bpy.context.scene.objects: o.select_set(False)
    for L in lo: L.select_set(True)
    bpy.context.view_layer.objects.active = lo[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.006, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); Perso.log(s, 'allégé', sum(len(L.data.polygons) for L in lo))
    Perso.bake(s, ao); G = [Perso.geo(s, p['lo'], np.ones((len(p['lo'].data.vertices), 1))) for p in s.parts]; order = [i for g in groups for i, p in enumerate(s.parts) if p['name'] in g]; P, Nn, U = [np.concatenate([G[i][k] for i in order]) for k in range(3)]; I, off, grp, n0 = [], 0, [], 0
    for g in groups:
        c = 0
        for i, p in enumerate(s.parts):
            if p['name'] in g: I.append(G[i][4] + off); off += len(G[i][0]); c += len(G[i][4])
        grp.append([n0, c]); n0 += c
    I = np.concatenate(I); fr = frame or (lambda V, d=0: np.stack([-V[:, 0], V[:, 2], V[:, 1]], 1)); P, Nn = fr(P, 0), fr(Nn, 1); lo_, hi = P.min(0), P.max(0); n = len(P); q = np.round((P - lo_) / (hi - lo_) * 65535).astype('<u2'); uq = np.round(np.clip(U, 0, 1) * 65535).astype('<u2'); nq = np.round(Nn * 127).astype('i1'); raw = q.tobytes() + uq.tobytes() + nq.tobytes() + bytes(n * 4) + (np.tile([255, 0, 0, 0], (n, 1)).astype('u1')).tobytes() + I.astype('<u2').tobytes()
    json.dump(dict(n=n, i=len(I), lo=lo_.round(5).tolist(), hi=hi.round(5).tolist(), g=grp, top=.5, j=[], b=base64.b64encode(raw).decode()), open(f'{OUT}/{s.name}.json', 'w'), separators=(',', ':')); Perso.log(s, 'écrit', n, 'sommets', len(I) // 3, 'triangles', [os.path.getsize(f'{OUT}/{s.name}{k}') // 1024 for k in ('.json', '_c.webp', '_n.webp')], 'Ko')
    voir(s, preview, views)
def voir(s, path, views, low=True):
    quick = os.environ.get('QUICK')
    if not quick:
        for p in s.parts: p['o'].hide_render = True; p['lo'].hide_render = False
        Image.fromarray(s.tc).save(f'{OUT}/_{s.name}_c.png'); Image.fromarray(np.dstack([s.tn[..., :2], np.full(s.tn.shape[:2], 255, 'uint8')])).save(f'{OUT}/_{s.name}_n.png'); Image.fromarray((s.tn[..., 2] * 1.25).clip(0, 255).astype('uint8')).save(f'{OUT}/_{s.name}_r.png'); m = nt.M('leger'); c, _ = m.tex(f'{OUT}/_{s.name}_c.png'); r, _ = m.tex(f'{OUT}/_{s.name}_r.png', False); m.nmap(f'{OUT}/_{s.name}_n.png'); m.out(c, r)
        for p in s.parts: p['lo'].data.materials.clear(); p['lo'].data.materials.append(m.m)
    ims = []
    for i, (cam, look) in enumerate(views): f = f'{path}_{i}.png'; bl.preview(f, res=(520, 520), cam=tuple(cam), look=tuple(look), lens=70, samples=12); ims.append(Image.open(f).convert('RGB')); os.remove(f)
    im = Image.new('RGB', (520 * len(ims), 520)); [im.paste(q, (520 * i, 0)) for i, q in enumerate(ims)]; im.save(path + ('_q' if quick else '') + '.jpg', quality=88); Perso.log(s, 'aperçu')
def poing(name, girl, curl, grip=.004, long=.30):
    s = Perso(name, dict(gender=0 if girl else 1, ages={'young': 1}, weight=.45 if girl else .55, muscle=.5), fore=.24, arms=.25, curl={'l': .3, 'r': curl}); J = lambda n: s.j(n + '_r'); x = norm(J('pinky_01') - J('index_01')); z = norm(J('hand') - J('middle_01')); y = norm(np.cross(z, x)); z = np.cross(x, y); R3 = np.stack([x, y, z], 1); c = np.mean([J(f'{f}_{k}') for f in ('middle', 'ring') for k in ('01', '02', '03')], 0) - y * .006 + z * .012; loc = lambda V, d=0: (V - (0 if d else c)) @ R3
    W = R['w']; ha = W[:, [i for n, i in N.items() if n.endswith('_r') and n.startswith(('hand', 'lowerarm') + FING)]].sum(1); el, wr = J('lowerarm'), J('hand'); ax = norm(el - wr); t = (s.B - wr) @ ax; F = [f for f in s.F if ha[f].mean() > .6 and t[f].max() < .13]; FT = [s.FT[i] for i, f in enumerate(s.F) if ha[f].mean() > .6 and t[f].max() < .13]; q, F2_, w = cloth.compact(s.B, F, s.W)
    f_ = (F1 if girl else M1); m = nt.skin('main', f_, tint=(.98, .92, .87), rough=.52, blotch=.22, blotchc=(.58, .30, .25)); s.part('main', q, F2_, w, m, 2600, mh.base()['t'], FT, sub=2, scale=1.5)
    # manche : tube autour de l'avant-bras, plis et poignet cousu
    u = norm(np.cross(ax, y)); v = np.cross(u, ax); ang = np.linspace(0, 2 * np.pi, 40, endpoint=False); V = []; r = np.random.RandomState(2); K = 30; fa = s.B[(ha > .5)]; tf = (fa - wr) @ ax
    for i in range(K):
        tt = i / (K - 1); d = .022 + long * tt; k = np.abs(tf - min(d, .22)) < .012; pr = fa[k] - wr - ax * tf[k][:, None]; cc = pr.mean(0); rad = np.linalg.norm(pr - cc, axis=1).max(); g = rad + .007 + .010 * tt + (.0045 if tt < .13 else 0) - (.0035 if .13 <= tt < .17 else 0) + .0035 * np.sin(tt * 34) * (.25 + tt) + .003 * np.sin(tt * 61 + 1)
        for a in ang: rr = g * (1 + .035 * np.sin(a * 3 + tt * 9) + .02 * np.sin(a * 5 - tt * 17)); V.append(wr + ax * (d + .004 * np.sin(a * 2 + 1) * (tt > .15)) + cc + (u * np.cos(a) + v * np.sin(a)) * rr)
    n = len(ang); rim = [p + (wr + ax * .034 - p) * .16 for p in V[:n]]; V = rim + V; K += 1; F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(K - 1) for j in range(n)]; V = np.array(V); s.part('manche', V, F, s.rigid(len(V)), nt.fabric('manche', (.62, .62, .62), (.46, .46, .46), folds=.45, weave=1500, wear=.3), 1100, sub=1, solid=.003, scale=.62)
    if os.environ.get('QUICK'): b, Fb = tubey([(grip, -.09), (grip, .09)], 16); b = b[:, [1, 0, 2]]; s.part('barre', c + b @ R3.T, Fb, s.rigid(len(b)), nt.metal('b', (.7, .5, .2)), 99)
    A = lambda a, h, d=.42: c + R3 @ np.array([np.sin(a) * d, h, np.cos(a) * d]); vw = [(A(0, .22), c), (A(-.9, .15), c), (A(3.0, .05), c), (A(-1.57, .0), c)]
    if os.environ.get('QUICK'): return voir(s, SHOTS + name, vw)
    assemble(s, [['main'], ['manche']], loc, SHOTS + name, views=vw)
def vide(name): s = Perso(name, dict(gender=1)); s.parts = []; return s
def tour(prof, n=36, axe='z'):
    V, F = tubey([(r, z) for r, z in prof], n); V = V[:, [0, 2, 1]]; F = [f[::-1] for f in F]; return V, F
def fil(P, r, n=8, closed=False):
    """fil de section ronde le long d'une ligne"""
    P = np.array(P, float); m = len(P); V, F = [], []; up = np.array([.13, .21, .97])
    for i in range(m): d = norm(P[(i + 1) % m if closed else min(m - 1, i + 1)] - P[(i - 1) % m if closed else max(0, i - 1)]); u = norm(np.cross(d, up)); w = np.cross(d, u); V += [P[i] + (u * np.cos(a) + w * np.sin(a)) * r for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    F = [[i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j] for i in range(m if closed else m - 1) for j in range(n)]; return np.array(V), F
def lanterne():
    s = vide('lanterne'); W1 = lambda V: s.rigid(len(V)); br = lambda n='laiton', c=(.62, .42, .17): nt.metal(n, c, .30, (.13, .085, .045), .75); add = lambda n, VF, m, t, k=1, sub=1: s.part(n, VF[0], VF[1], W1(VF[0]), m, t, sub=sub, scale=k); m = br()
    add('pied', tour([(.001, -.326), (.058, -.326), (.064, -.323), (.067, -.316), (.0675, -.300), (.065, -.291), (.058, -.284), (.044, -.279), (.031, -.276), (.030, -.270), (.034, -.268), (.034, -.262), (.026, -.258), (.020, -.252), (.014, -.247), (.0135, -.243), (.001, -.243)]), m, 620)
    add('bague', tour([(.047, -.272), (.0505, -.270), (.0515, -.266), (.049, -.262), (.045, -.262), (.044, -.268)]), m, 260); add('chapeau', tour([(.036, -.147), (.043, -.145), (.0455, -.140), (.044, -.134), (.036, -.128), (.029, -.122), (.0275, -.108), (.031, -.104), (.040, -.101), (.041, -.097), (.034, -.090), (.020, -.084), (.012, -.082), (.010, -.076), (.004, -.073), (.001, -.0725)]), m, 620)
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 10, endpoint=False)): add('trou', tour([(.001, -.0005), (.0036, 0), (.0038, .002)], 8), nt.plain('noir', (.01, .008, .006), .9), 14, .5, 0); o = s.parts[-1]['o']; V = bl.coords(o); d = np.array([np.cos(a), np.sin(a), 0]); u = np.array([-np.sin(a), np.cos(a), 0]); V2 = d * .0288 + np.array([0, 0, -.115]) + V[:, :1] * u + V[:, 1:2] * np.array([0, 0, 1]) + V[:, 2:] * d; o.data.vertices.foreach_set('co', V2.ravel().astype(np.float32)); o.data.update()
    for e in (-1, 1): # deux tubes d'air, puis l'anse
        P = [(e * x_, 0, z) for x_, z in ((.050, -.290), (.063, -.287), (.0705, -.276), (.0725, -.258), (.0725, -.220), (.0725, -.180), (.0715, -.160), (.066, -.144), (.052, -.133), (.032, -.130))]; add('tube', fil(cloth_sm(P), .0062, 10), m, 300)
    P = [(.0725 * np.cos(a), 0, -.165 + .166 * np.sin(a) ** .8) for a in np.linspace(0, np.pi, 34)]; add('anse', fil(P, .0025, 8), br('acier', (.42, .36, .28)), 360); G = [P[i] for i in range(12, 22)]; add('poignee', fil(G, .0050, 10), nt.wood('buis', (.30, .16, .07), (.10, .05, .025), .4, scale=60), 170)
    for z in (-.232, -.185): r = .0515 if z < -.2 else .0495; add('cercle', fil([(r * np.cos(a), r * np.sin(a), z) for a in np.linspace(0, 2 * np.pi, 34, endpoint=False)], .0014, 6, True), br('fil', (.48, .36, .20)), 210)
    for k in range(4): a = k * np.pi / 2 + .79; add('montant', fil([(np.cos(a) * r, np.sin(a) * r, z) for z, r in ((-.268, .049), (-.250, .0512), (-.21, .0525), (-.170, .0500), (-.150, .046), (-.142, .043))], .0014, 6), br('fil2', (.48, .36, .20)), 80)
    add('bouchon', tour([(.011, -.292), (.0115, -.282), (.0095, -.279), (.0095, -.274), (.001, -.273)], 14), m, 90); o = s.parts[-1]['o']; V = bl.coords(o) + [.030, -.034, .0]; o.data.vertices.foreach_set('co', V.ravel().astype(np.float32)); o.data.update(); P = [(-.026, -.0, -.262), (-.050, -.012, -.262), (-.064, -.018, -.262)]; add('molette', fil(P, .0016, 6), m, 40); add('molette2', tour([(.001, -.0015), (.0075, -.0015), (.0075, .0015), (.001, .0015)], 14), m, 50, 1, 0); o = s.parts[-1]['o']; V = bl.coords(o)[:, [2, 0, 1]] + [-.066, -.019, -.262]; o.data.vertices.foreach_set('co', V.ravel().astype(np.float32)); o.data.update()
    vw = [((.30, -.62, -.10), (0, 0, -.17)), ((-.62, -.30, .05), (0, 0, -.17)), ((.1, -.35, -.05), (0, 0, -.11)), ((.1, -.40, -.18), (0, 0, -.27))]; names = [[p['name'] for p in s.parts]]
    if os.environ.get('QUICK'): return voir(s, SHOTS + 'lanterne', vw)
    assemble(s, names, None, SHOTS + 'lanterne', ao=.85, views=vw)
def cloth_sm(P, n=26): from scipy.interpolate import splprep, splev; P = np.array(P, float); k, _ = splprep(P.T, s=0, k=3); return np.array(splev(np.linspace(0, 1, n), k)).T
def outils():
    """lampe torche (axe -y : le faisceau) et diapason (debout)"""
    s = vide('outils'); W1 = lambda V: s.rigid(len(V)); st = nt.metal('alu', (.30, .32, .34), .34, (.06, .06, .065), .6); dk = nt.plain('caoutchouc', (.030, .030, .033), .7, .3, .2, 60)
    prof = [(.001, .098), (.0150, .098), (.0172, .094), (.0172, .080), (.0160, .078)]
    for i in range(9): y = .074 - i * .0125; prof += [(.0160, y), (.0171, y - .0018), (.0171, y - .0085), (.0160, y - .0103)]
    prof += [(.0160, -.044), (.0175, -.047), (.0215, -.066), (.0262, -.078), (.0275, -.084), (.0275, -.104), (.0262, -.108), (.0238, -.108), (.0232, -.100), (.001, -.099)]; V, F = tubey(prof, 32); s.part('corps', V, F, W1(V), st, 1100, sub=1); V, F = tubey([(.0177, .012), (.0185, .010), (.0185, -.020), (.0177, -.022)], 32); s.part('gaine', V, F, W1(V), dk, 160, sub=1); V, F = tubey([(.0045, 0), (.0045, .006), (.003, .0075), (.001, .0076)], 12); V = np.stack([V[:, 0], -.036 + V[:, 2], .0150 + V[:, 1]], 1); s.part('bouton', V, F, W1(V), nt.plain('rouge', (.40, .04, .03), .4), 60, sub=1)
    ac = nt.metal('acier', (.52, .54, .57), .20, (.16, .15, .14), .45); P = []; X = .5
    U = [(.0135, z) for z in np.linspace(.205, .075, 9)] + [(.0135 * np.cos(a), .062 - .0165 * np.sin(a)) for a in np.linspace(.0, np.pi, 11)[1:-1]] + [(-.0135, z) for z in np.linspace(.075, .205, 9)]; V, F = [], []
    for i, (x_, z) in enumerate(U):
        a, b = U[max(0, i - 1)], U[min(len(U) - 1, i + 1)]; d = norm(np.array([b[0] - a[0], 0, b[1] - a[1]])); nx = np.array([d[2], 0, -d[0]]); hw = .0032
        for p_, q_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append(np.array([X + x_, 0, z]) + nx * hw * p_ + np.array([0, .0040 * q_, 0]))
    F = [[i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j] for i in range(len(U) - 1) for j in range(4)] + [[0, 3, 2, 1], [len(V) - 4, len(V) - 3, len(V) - 2, len(V) - 1]]; s.part('fourche', np.array(V), F, W1(V), ac, 330, sub=0); o = s.parts[-1]['o']; m = o.modifiers.new('b', 'BEVEL'); m.width = .0009; m.segments = 2; bl.apply(o); s.parts[-1]['W'] = W1(bl.coords(o))
    V, F = tour([(.001, -.092), (.0052, -.090), (.0062, -.084), (.0050, -.078), (.0034, -.074), (.0036, -.020), (.0044, .030), (.0056, .046), (.0040, .049)], 16); s.part('tige', V + [X, 0, 0], F, W1(V), ac, 260, sub=1); vw = [((.25, -.30, .12), (0, 0, 0)), ((-.18, .30, .10), (0, 0, 0)), ((X + .15, -.50, .10), (X, 0, .06)), ((X + .12, -.22, .16), (X, 0, .12))]
    if os.environ.get('QUICK'): return voir(s, SHOTS + 'outils', vw)
    g = lambda V, d=0: np.stack([-V[:, 0], V[:, 2], V[:, 1]], 1); assemble(s, [['corps', 'gaine', 'bouton'], ['fourche', 'tige']], g, SHOTS + 'outils', ao=.8, views=vw)
SER = {'all': [1.0, 1.42, .95], 'thumb': [.55, 1.0, .9], 'across': [.25, .9, 1.5]}; LARGE = {'all': [.62, 1.12, .80], 'thumb': [.45, .8, .7], 'across': [.05, .35, .8]}
F_ = dict(poing_f=lambda: poing('poing_f', 1, SER), poing_m=lambda: poing('poing_m', 0, SER), prise_m=lambda: poing('prise_m', 0, LARGE, .0172), lanterne=lanterne, outils=outils)
if __name__ == '__main__':
    for n in sys.argv[1:]: F_[n]()

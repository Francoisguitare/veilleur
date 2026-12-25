"""Décors des cinq tableaux de l'hôtel (rendus simples, repeints ensuite par peindre.py).
python decors.py nom [nom…] -> $TOILES/d_<nom>.png   QUICK=1 : aperçu"""
import sys, os, numpy as np, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bl, nt
from mathutils import Vector, noise as mn
TO = os.environ['TOILES'] + '/'; Q = bool(os.environ.get('QUICK')); RES = (448, 340) if Q else (1024, 776); SPP = 20 if Q else 72
FOG = [None, 60., 1.]
def fbm(x, y, s=1., o=5, seed=0): return mn.fractal(Vector((x * s + seed * 17.3, y * s - seed * 9.1, seed * 3.7)), 1., 2.1, o)
def mat(name, c, rough=.9, fn=None, em=None):
    m = nt.M(name, rough); q = m.mix(m.step(m.noise(1.5, 5), .3, .7), tuple(x * .6 for x in c), tuple(min(1, x * 1.2) for x in c)) if fn is None else fn(m); r = m.out(q, rough)
    if em: m.p.inputs['Emission Color'].default_value = (*em[0], 1); m.p.inputs['Emission Strength'].default_value = em[1]
    if FOG[0]: # l'air bleuit les lointains
        N, L = m.N, m.L; cd = N.new('ShaderNodeCameraData'); f = m.math('SUBTRACT', 1, m.math('EXPONENT', m.mul(m.math('POWER', m.math('DIVIDE', cd.outputs['View Distance'], FOG[1]), FOG[2]), -1))); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*FOG[0], 1); mx = N.new('ShaderNodeMixShader'); L.new(f, mx.inputs[0]); L.new(m.p.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0])
    return r
def glow(name, c, k): m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; n.remove(n['Principled BSDF']); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = k; m.node_tree.links.new(e.outputs[0], n['Material Output'].inputs[0]); return m
def add(name, V, F, m): me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def smooth(o): o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def box(m, c, s, ry=0, tilt=(0, 0), name='b', bev=0):
    V = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (0, 1)]) * s; cr, sr = np.cos(ry), np.sin(ry); a, b = tilt; Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]]); V = V @ (Rz @ Rx @ Ry).T + c; o = add(name, V, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], m)
    if bev: k = o.modifiers.new('b', 'BEVEL'); k.width = bev; k.segments = 3
    return o
def lathe(m, prof, c, n=24, name='t', ax=None): V = [[r * np.cos(a), r * np.sin(a), z] for r, z in prof for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]; k = len(prof); F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)]; V = np.array(V); V = V @ np.array(ax).T if ax is not None else V; return smooth(add(name, V + c, F, m))
def tube(P, R_, n=8): # tuyau le long de points
    P = np.array(P, float); V, F = [], []; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; u = np.cross(T[0], [.13, .97, .2]); u /= np.linalg.norm(u)
    for i in range(len(P)): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); v = np.cross(T[i], u); V += [P[i] + (u * np.cos(a) + v * np.sin(a)) * R_[i] for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    for i in range(len(P) - 1): F += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for j in range(n)]
    return V, F
def grid(name, f, x0, x1, y0, y1, nx, ny, m): X, Y = np.linspace(x0, x1, nx), np.linspace(y0, y1, ny); V = [[x, y, f(x, y)] for y in Y for x in X]; F = [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(ny - 1) for i in range(nx - 1)]; return smooth(add(name, V, F, m))
def ciel(fn): # ciel : fonction(direction) -> couleur, par nœuds
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; m = nt.M.__new__(nt.M); m.m = w; m.N, m.L = w.node_tree.nodes, w.node_tree.links; m._co = m.N.new('ShaderNodeTexCoord').outputs['Generated']; m._n = None; m.L.new(fn(m), m.N['Background'].inputs[0]); return w
def lampe(kind, p, e, c=(1, 1, 1), size=.1, look=None, spot=None): L = bpy.data.lights.new('l', kind); L.energy = e; L.color = c; o = bpy.data.objects.new('l', L); bpy.context.scene.collection.objects.link(o); o.location = p; (kind == 'AREA' and setattr(L, 'size', size)) or (kind in ('POINT', 'SPOT') and setattr(L, 'shadow_soft_size', size)); (kind == 'SUN') and setattr(L, 'angle', size); look is not None and setattr(o, 'rotation_euler', (Vector(look) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()); spot and setattr(L, 'spot_size', spot); return o
def rendre(name, cam, look, lens, exp=0, res=RES):
    sc = bpy.context.scene; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); c.location = cam; c.data.lens = lens; c.data.clip_end = 2000; c.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = res; r.film_transparent = False; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = exp; r.filepath = TO + 'd_' + name + ('_q' if Q else '') + '.png'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; bpy.ops.render.render(write_still=True); print('peint', name, flush=True)
def sapin(m, x, y, z, h, seed): # sapin : étages de branches tombantes
    r = np.random.RandomState(seed); V, F = [], []; n = 13
    for k in range(9): t = k / 9; zz = z + h * (.10 + .88 * t); R0 = h * .20 * (1 - t) ** .9 + .04; o = len(V); V.append([x, y, zz + h * .16]); V += [[x + np.cos(a) * R0 * (r.uniform(.62, 1.15) if i % 2 else .55), y + np.sin(a) * R0 * (r.uniform(.62, 1.15) if i % 2 else .55), zz - R0 * .32 * (1 if i % 2 else .3)] for i, a in enumerate(np.linspace(0, 2 * np.pi, n * 2, endpoint=False) + r.uniform(0, 3))]; F += [[o, o + 1 + i, o + 1 + (i + 1) % (n * 2)] for i in range(n * 2)]
    return V, F
def foret(m, pts, h=(5, 11), seed=1): r = np.random.RandomState(seed); V, F = [], []; [(lambda q: (F.extend([[i + len(V) for i in f] for f in q[1]]), V.extend(q[0])))(sapin(m, *p, r.uniform(*h), seed + i)) for i, p in enumerate(pts)]; return add('foret', V, F, m)
def petit(x, y, z, h, ry, coat, hair, skin=(.50, .32, .24), legs=(.05, .045, .045)): # petite silhouette vue de loin
    mc, mh, ms, ml = mat('mt', coat), mat('ch', hair), mat('pe', skin, .6), mat('ja', legs); k = h / 1.35; c, s = np.cos(ry), np.sin(ry); P = lambda a, b, d: (x + (a * c - b * s) * k, y + (a * s + b * c) * k, z + d * k)
    lathe(mc, [(.17 * k, .42 * k), (.165 * k, .6 * k), (.12 * k, .80 * k), (.135 * k, .98 * k), (.08 * k, 1.06 * k), (.03 * k, 1.09 * k)], (x, y, z), 18)
    for e in (-1, 1): V, F = tube([P(e * .06, 0, .46), P(e * .065, .01, .25), P(e * .07, 0, .03)], [.05 * k, .042 * k, .036 * k]); smooth(add('j', V, F, ml)); box(mat('so', (.03, .025, .02)), P(e * .07, -.035, 0), (.075 * k, .16 * k, .06 * k), ry, bev=.02 * k); V, F = tube([P(e * .13, 0, 1.0), P(e * .185, .01, .78), P(e * .175, -.03, .56)], [.045 * k, .042 * k, .033 * k]); smooth(add('b', V, F, mc))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.105 * k, location=P(0, -.012, 1.21)); o = bpy.context.object; o.scale = (.92, 1, 1.12); smooth(o).data.materials.append(ms); bpy.ops.mesh.primitive_uv_sphere_add(radius=.118 * k, location=P(0, .018, 1.235)); o = bpy.context.object; o.scale = (.97, 1, 1.08); smooth(o).data.materials.append(mh)
# ---------------------------------------------------------------- I. la route du col, la voiture arrêtée, deux silhouettes à pied
def route():
    global FOG; FOG[:] = [(.030, .046, .066), 75., 1.15]
    path = lambda y: 7.5 * np.sin(y * .062 + .3) * (1 + y * .004) - 1.4
    def ht(x, y): d = abs(x - path(y)); b = fbm(x, y, .06, 5, 1) * 3.2 + max(0, abs(x - path(y)) - 5) * .20 * (1 if x > path(y) else -.55); base = y * .105 + max(0, y - 60) * .12; k = np.clip((d - 2.6) / 5, 0, 1); k = k * k * (3 - 2 * k); return base + b * k - .18 * np.exp(-((d - 3.0) / .5) ** 2)
    herbe = mat('herbe', (.055, .062, .036), .95, lambda m: m.mix(m.step(m.noise(.8, 6), .35, .7), (.028, .036, .022), (.095, .090, .050))); grid('sol', ht, -46, 50, -4, 120, 230, 260, herbe)
    asph = mat('route', (.05, .052, .058), .28, lambda m: m.mix(m.step(m.noise(2.2, 5), .4, .65), (.030, .032, .037), (.075, .078, .085))); Y = np.linspace(-4, 112, 260); V, F = [], []
    for y in Y: V += [[path(y) + e * 2.5, y, y * .105 + max(0, y - 60) * .12 + .05 - .02 * abs(e) * 2] for e in (-1, -.5, 0, .5, 1)]
    F = [[i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j] for i in range(len(Y) - 1) for j in range(4)]; smooth(add('route', V, F, asph))
    roc = mat('roc', (.11, .115, .13), .9); [grid('mont%d' % k, lambda x, y, k=k: 8 + k * 16 + (abs(fbm(x, y, .016, 7, 5 + k)) * 46 + 16 * np.exp(-((x - (-60 + k * 95)) / 44) ** 2) * (1.2 + k * .3)) - (y - (110 + k * 70)) ** 2 * .012, -190, 190, 95 + k * 70, 160 + k * 70, 170, 34, roc) for k in (0, 1)]
    r = np.random.RandomState(3); P = []
    while len(P) < 105: y = r.uniform(12, 112); x = path(y) + r.choice([-1, 1]) * (6.5 + r.exponential(11)); y < 19 and x < path(y) and (x := x - 7); P.append((x, y, ht(x, y) - .3))
    foret(mat('sapin', (.020, .034, .026), .95), P, (5, 12))
    piq = mat('piquet', (.18, .16, .13)); [box(piq, (path(y) + e * 3.0, y, ht(path(y) + e * 3.0, y) - .1), (.14, .14, 1.0)) for y in np.arange(3, 70, 5.5) for e in (-1, 1)]
    # la voiture, phares allumés
    y0 = 8.6; x0 = path(y0) + .75; z0 = y0 * .105 + .06; a = -np.arctan(7.5 * .062 * np.cos(y0 * .062 + .3)); C = mat('tole', (.055, .10, .115), .25); G = mat('vitre', (.01, .012, .016), .08); c, s = np.cos(a), np.sin(a); W = lambda u, v, w: (x0 + u * c - v * s, y0 + u * s + v * c, z0 + w)
    box(C, W(0, 0, .30), (1.62, 3.9, .50), a, bev=.14); box(C, W(0, .25, .78), (1.42, 2.0, .56), a, bev=.22); box(G, W(0, -.62, .84), (1.26, .34, .40), a, bev=.05); box(G, W(0, 1.10, .84), (1.26, .34, .40), a, bev=.05); [box(G, W(e * .69, .25, .86), (.10, 1.6, .34), a, bev=.03) for e in (-1, 1)]; [lathe(mat('pneu', (.012, .012, .013)), [(.0, -.1), (.3, -.1), (.31, 0), (.3, .1), (0, .1)], W(e * .72, v, .31), 22, ax=[[0, 0, 1], [0, 1, 0], [-1, 0, 0]]) for e in (-1, 1) for v in (-1.25, 1.25)]; rouge = glow('feu', (1, .06, .03), 9); [box(rouge, W(e * .6, -1.96, .56), (.24, .05, .13), a) for e in (-1, 1)]; box(mat('capot', (.055, .10, .115), .25), W(0, 1.35, .98), (1.4, .06, .95), a, (.42, 0), bev=.02)
    for e in (-1, 1): p = W(e * .55, 2.0, .6); q = W(e * .9, 14, -.2); lampe('SPOT', p, 2600, (1, .86, .60), .08, q, .9); box(glow('ph', (1, .85, .6), 30), W(e * .55, 1.97, .55), (.24, .05, .16), a)
    lampe('POINT', W(0, -2.6, .7), 14, (1, .08, .04), .2)
    for i, (y, dx, h, co, ha) in enumerate([(16.2, -.95, 1.75, (.16, .05, .04), (.03, .02, .015)), (16.9, .15, 1.68, (.05, .07, .11), (.09, .05, .03))]): x = path(y) + dx; petit(x, y, y * .105 + .05, h, np.pi + .1, co, ha)
    lampe('SPOT', (path(17.4), 17.3, 17.3 * .105 + 1.1), 420, (1, .9, .7), .05, (path(25), 26, 26 * .105), .7)
    def sky(m): X = m.xyz(m._co); n = m.noise(2.6, 7, .58, stretch=(1, 1, 2.6)); c = m.mix(m.step(X[2], .0, .55), (.055, .080, .105), (.010, .017, .032)); c = m.mix(m.mul(m.step(n, .44, .68), .85), c, (.11, .135, .16)); d = m.add(m.math('POWER', m.math('SUBTRACT', X[0], .25), 2), m.math('POWER', m.math('SUBTRACT', X[2], .36), 2)); c = m.mix(m.mul(m.math('EXPONENT', m.mul(d, -34)), m.step(n, .70, .40)), c, (.55, .60, .60)); return c
    ciel(sky); lampe('SUN', (30, 60, 80), .55, (.62, .74, 1), .06, (0, 20, 0)); rendre('route', (path(0) - .9, -3.2, 2.5), (path(22) + .3, 24, 5.4), 30, 1.15)
# ---------------------------------------------------------------- II. l'hôtel, toutes fenêtres allumées sauf une
def hotel():
    FOG[:] = [(.075, .090, .120), 120., 1.2]; ht = lambda x, y: fbm(x, y, .05, 5, 2) * 1.3 + max(0, abs(x) - 16) * .10 + max(0, y - 34) * .5 + max(0, 12 - y) * -.03
    neige = mat('neige', (.50, .56, .66), .8, lambda m: m.mix(m.step(m.noise(.35, 5), .3, .7), (.36, .43, .55), (.62, .67, .74))); grid('sol', ht, -80, 80, -8, 95, 200, 140, neige)
    mur = mat('mur', (.34, .29, .22), .9, lambda m: m.mix(m.step(m.noise(.7, 6), .35, .7), (.22, .18, .14), (.40, .34, .25))); toit = mat('toit', (.045, .055, .075), .5); bois = mat('bois', (.09, .045, .028)); pierre = mat('pierre', (.22, .21, .20)); feu = [glow('f%d' % i, c, k) for i, (c, k) in enumerate([((1, .60, .22), 5.5), ((1, .68, .32), 7.5), ((1, .50, .16), 4.2)])]; noir = mat('noir', (.006, .007, .010), .15); r = np.random.RandomState(8); Y = 30
    def corps(cx, w, etages, d, y): 
        H = etages * 3.1 + .8; box(pierre, (cx, y, -.5), (w + .3, d + .3, 1.3)); box(mur, (cx, y, .5), (w, d, H)); 
        for k in range(1, etages + 1): box(pierre, (cx, y - d / 2 - .02, .5 + k * 3.1 + .15), (w + .2, .3, .18))
        # comble brisé
        for z0, h0, i0, i1 in ((H + .5, 3.1, 0, .13), (H + 3.6, 1.7, .13, .36)): a0, a1 = w * (.5 - i0) + .35 * (i0 == 0), w * (.5 - i1); b0, b1 = d * .5 * (1 - i0 * 1.6) + .35 * (i0 == 0), d * .5 * (1 - i1 * 2.2); add('comble', [[cx - a0, y - b0, z0], [cx + a0, y - b0, z0], [cx + a0, y + b0, z0], [cx - a0, y + b0, z0], [cx - a1, y - b1, z0 + h0], [cx + a1, y - b1, z0 + h0], [cx + a1, y + b1, z0 + h0], [cx - a1, y + b1, z0 + h0]], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], toit)
        n = max(2, int(w / 2.5))
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * w / n
            for k in range(etages): 
                if k == 0 and abs(x) < 2: continue
                f = noir if (cx == 0 and i == n - 2 and k == 2) else feu[r.randint(3)]; box(f, (x, y - d / 2 - .03, 1.35 + k * 3.1), (1.05, .1, 1.75)); [box(pierre, (x + e * .62, y - d / 2 - .06, 1.25 + k * 3.1), (.18, .2, 1.98)) for e in (-1, 1)]; box(pierre, (x, y - d / 2 - .08, 3.12 + k * 3.1), (1.5, .26, .2)); box(bois, (x, y - d / 2 - .10, 1.35 + k * 3.1), (.07, .05, 1.75)); box(bois, (x, y - d / 2 - .10, 2.4 + k * 3.1), (1.05, .05, .07)); [box(bois, (x + e * .98, y - d / 2 - .09, 1.3 + k * 3.1), (.5, .07, 1.85)) for e in (-1, 1)]
            z = H + 1.0; box(mur, (x, y - d / 2 + .55, z), (1.3, 1.2, 1.7)); box(feu[r.randint(3)], (x, y - d / 2 - .08, z + .25), (.75, .1, 1.1)); add('luc', [[x - .85, y - d / 2 - .2, z + 1.65], [x + .85, y - d / 2 - .2, z + 1.65], [x, y - d / 2 - .2, z + 2.35], [x - .85, y - d / 2 + 1.8, z + 1.65], [x + .85, y - d / 2 + 1.8, z + 1.65], [x, y - d / 2 + 1.8, z + 2.35]], [[0, 1, 2], [0, 2, 5, 3], [1, 4, 5, 2]], toit)
        for e in (-.32, .3): box(pierre, (cx + w * e, y + 1, H + 3), (.9, 1.1, 3.6))
    corps(0, 15, 4, 9, Y); corps(-12.4, 10, 3, 8, Y + 1.5); corps(12.4, 10, 3, 8, Y + 1.5)
    box(glow('porte', (1, .62, .25), 8), (0, Y - 4.55, .9), (1.7, .1, 2.6)); [box(pierre, (0, Y - 5 - k * .5, -.35 + (4 - k) * .0), (4 + k * .5, 1.2, 1.15 - k * .24)) for k in range(4)]; [lathe(pierre, [(.2, .6), (.17, 1), (.16, 3.6), (.26, 3.8)], (e * 1.7, Y - 6, 0), 14) for e in (-1, 1)]; box(toit, (0, Y - 5.4, 3.8), (4.6, 2.6, .25)); lampe('POINT', (0, Y - 6.2, 2.9), 420, (1, .62, .28), .3); lampe('AREA', (0, Y - 7, 6), 900, (1, .60, .26), 16, (0, 6, 0))
    P = [(x, y, ht(x, y) - .3) for x, y in [(-26 + r.uniform(-7, 6), r.uniform(16, 52)) for _ in range(34)] + [(27 + r.uniform(-6, 8), r.uniform(16, 52)) for _ in range(34)] + [(r.uniform(-60, 60), r.uniform(50, 80)) for _ in range(60)]]; foret(mat('sapin', (.055, .075, .085), .95, lambda m: m.mix(m.step(m.xyz(m.n('NewGeometry').outputs['Normal'])[2], .35, .75), (.018, .030, .030), (.36, .42, .52))), P, (7, 15)); [petit(*a) for a in [(-1.0, 10.5, ht(-1, 10.5), 1.75, np.pi, (.07, .03, .03), (.02, .015, .012)), (.35, 10.8, ht(.35, 10.8), 1.68, np.pi, (.03, .04, .07), (.05, .03, .02))]]
    [box(mat('traces', (.20, .25, .34)), (s * .16 - .9 + k * .012, -3 + k * .72, ht(-.9, -3 + k * .72) + .02), (.16, .34, .03)) for k in range(18) for s in ((-1) ** k,)]
    roc = mat('roc', (.20, .24, .32)); grid('mont', lambda x, y: 6 + abs(fbm(x, y, .013, 7, 11)) * 74 + 34 * np.exp(-((x + 40) / 50) ** 2) - (y - 170) ** 2 * .012, -190, 190, 120, 210, 180, 40, roc)
    def sky(m): X = m.xyz(m._co); n = m.noise(2.2, 7, .6, stretch=(1, 1, 2.4)); c = m.mix(m.step(X[2], .02, .6), (.10, .125, .165), (.016, .024, .048)); c = m.mix(m.mul(m.step(n, .46, .70), .8), c, (.16, .185, .225)); d = m.add(m.math('POWER', m.math('SUBTRACT', X[0], -.30), 2), m.math('POWER', m.math('SUBTRACT', X[2], .44), 2)); c = m.mix(m.mul(m.math('EXPONENT', m.mul(d, -60)), .8), c, (.75, .80, .82)); return m.mix(m.step(d, .0022, .0017), c, (1.7, 1.7, 1.55))
    ciel(sky); lampe('SUN', (-60, -30, 80), .8, (.60, .72, 1), .05, (0, 30, 0)); rendre('hotel', (-3.5, -6.5, 2.3), (.4, 30, 8.6), 31, .7)
# ---------------------------------------------------------------- III. le noyer et la cabane, trois petites silhouettes
def noyer():
    FOG[:] = [(.40, .27, .20), 170., 1.25]; ht = lambda x, y: fbm(x, y, .07, 4, 4) * .8 + max(0, y - 26) * .05 + .014 * (x * x) * .05
    pre = mat('pre', (.10, .10, .045), .95, lambda m: m.mix(m.step(m.noise(1.1, 6), .3, .7), (.045, .055, .022), (.20, .16, .065))); grid('sol', ht, -60, 60, -6, 110, 200, 200, pre); r = np.random.RandomState(12)
    ec = mat('ecorce', (.10, .075, .055), .95, lambda m: m.mix(m.step(m.noise(6, 6, stretch=(1, 1, .25)), .35, .65), (.035, .025, .020), (.17, .13, .10))); V, F, tips = [], [], []; X0, Y0 = 1.6, 19.
    def br(p, d, L, R_, lev):
        n = 7; P = [np.array(p)]; q = np.array(d, float)
        for i in range(n): q = q + r.normal(0, .10 + .03 * lev, 3) + np.array([0, 0, .03 - .055 * (lev > 1)]); q /= np.linalg.norm(q); P.append(P[-1] + q * L / n)
        rad = np.linspace(R_, R_ * .58, n + 1); v, f = tube(P, rad, 10 if lev < 2 else 6); o = len(V); V.extend(v); F.extend([[i + o for i in k] for k in f])
        if lev >= 5 or R_ < .02: tips.append(P[-1]); return
        for k in range(2 + (r.rand() < .62) + (lev == 0) * 2): a = r.uniform(0, 2 * np.pi); t = np.array([np.cos(a), np.sin(a), r.uniform(-.05, .5) + .25 * (lev == 0)]); dd = q * (.55 + .2 * lev / 5) + t * (.85 if lev == 0 else .72); br(P[-1 - (r.rand() < .35) * 2], dd / np.linalg.norm(dd), L * r.uniform(.66, .86), R_ * r.uniform(.50, .66), lev + 1)
    z0 = ht(X0, Y0); br((X0, Y0, z0 - .3), (0.05, 0, 1), 3.5, .74, 0); smooth(add('noyer', V, F, ec)); 
    for k in range(7): a = k * .9; v, f = tube([(X0 + np.cos(a) * .3, Y0 + np.sin(a) * .3, z0 + .5), (X0 + np.cos(a) * .85, Y0 + np.sin(a) * .85, z0 + .12), (X0 + np.cos(a) * 1.7, Y0 + np.sin(a) * 1.7, z0 - .15)], [.26, .17, .06], 8); smooth(add('rac', v, f, ec))
    fe = mat('feuilles', (.10, .085, .025), .9, lambda m: m.mix(m.step(m.noise(1.4, 4), .35, .65), (.030, .045, .014), (.26, .15, .035))); V2, F2 = [], []
    for t in tips:
        for _ in range(34): c = np.array(t) + r.normal(0, .60, 3) * [1, 1, .7]; u, v = r.normal(0, 1, 3), r.normal(0, 1, 3); u /= np.linalg.norm(u); v = np.cross(u, v); v /= np.linalg.norm(v); s = r.uniform(.07, .17); o = len(V2); V2.extend([c - u * s, c + v * s * .5, c + u * s, c - v * s * .5]); F2.append([o, o + 1, o + 2, o + 3])
    add('feu', V2, F2, fe); W0, H0 = X0 + .15, z0 + 3.5; pl = mat('planches', (.16, .105, .06)); box(pl, (W0, Y0 - .1, H0), (3.0, 2.3, .12), .1); [box(pl, (W0 + x, Y0 - 1.1 + .02 * r.rand(), H0 + .12), (.27, .05, 1.65 + r.uniform(-.1, .1)), .1) for x in np.arange(-1.35, 1.4, .29) if abs(x - .15) > .38]; [box(pl, (W0 + e * 1.4, Y0 - .1, H0 + .12), (.06, 2.1, 1.6), .1) for e in (-1, 1)]; box(mat('tole', (.14, .075, .05)), (W0, Y0 - .3, H0 + 1.78), (3.4, 2.9, .07), .1, (-.16, .05)); box(glow('lum', (1, .55, .2), 3.0), (W0 + .15, Y0 - .6, H0 + .4), (.6, .05, 1.0), .1); lampe('POINT', (W0 + .15, Y0 - 1.5, H0 + 1.0), 26, (1, .6, .25), .1)
    co = mat('corde', (.30, .23, .13)); [smooth(add('c', *tube([(W0 + .15 + e * .2, Y0 - 1.25, H0 + .1), (W0 + .15 + e * .21, Y0 - 1.32, z0 + 1.8), (W0 + .15 + e * .19, Y0 - 1.28, z0 + .1)], [.02] * 3, 6), co)) for e in (-1, 1)]; [box(pl, (W0 + .15, Y0 - 1.29, z0 + .35 + k * .40), (.46, .07, .045)) for k in range(8)]
    P = [(-1.5, 14.6, 1.36, 2.9, (.30, .05, .04), (.05, .03, .02)), (-.55, 14.4, 1.28, 3.3, (.05, .10, .20), (.14, .08, .04)), (.55, 14.7, 1.12, 3.5, (.42, .34, .14), (.09, .05, .03))]; [petit(x, y, ht(x, y), h, a, c, k) for x, y, h, a, c, k in P]
    foret(mat('loin', (.040, .046, .030)), [(x, y, ht(x, y) - .5) for x, y in [(r.uniform(-58, 58), r.uniform(58, 100)) for _ in range(150)]], (6, 13), 9); [smooth(add('p', *tube([(x, y, ht(x, y) - .2), (x + .03, y, ht(x, y) + 1.05)], [.07, .06], 7), pl)) for x, y in [(-9 + k * 2.2, 11.5 + .18 * k) for k in range(12)] if abs(x) > 1.0]
    def sky(m): X = m.xyz(m._co); n = m.noise(2.4, 7, .6, stretch=(1, 1, 3.2)); c = m.mix(m.step(X[2], -.02, .34), (1.05, .52, .20), (.20, .20, .27)); c = m.mix(m.step(X[2], .30, .8), c, (.055, .070, .125)); c = m.mix(m.mul(m.step(n, .48, .70), .62), c, m.mix(m.step(X[2], .0, .4), (.85, .33, .14), (.14, .12, .17))); return c
    ciel(sky); lampe('SUN', (-46, 60, 13), 2.4, (1, .62, .32), .03, (0, 15, 2)); lampe('AREA', (-4, -4, 9), 420, (.55, .62, .85), 14, (1, 18, 3)); rendre('noyer', (-1.9, 4.2, 1.25), (1.0, 19, 4.35), 25, .55)
# ---------------------------------------------------------------- IV. le couloir, la porte 13 entrouverte, un groom de dos
def couloir():
    FOG[:] = [None, 1, 1]; pap = mat('papier', (.20, .045, .040), .85, lambda m: m.mix(m.step(m.wave(2.2, 0, 0, dir='Y'), .45, .55), (.16, .030, .028), (.25, .070, .055))); bo = mat('bois', (.085, .038, .018), .35); pl = mat('plafond', (.34, .28, .19)); tap = mat('tapis', (.22, .020, .018), .95, lambda m: m.mix(m.step(m.math('ABSOLUTE', m.xyz()[0]), .66, .68), (.24, .020, .018), (.42, .26, .07))); par = mat('parquet', (.12, .06, .028), .30, lambda m: m.mix(m.step(m.wave(9, 1, 2, dir='X'), .2, .8), (.07, .033, .015), (.16, .08, .036))); lai = mat('laiton', (.55, .36, .11), .3); L = 17.
    for e in (-1, 1): box(pap, (e * 1.55, L / 2, 0), (.1, L + 6, 2.9)); box(bo, (e * 1.48, L / 2, 0), (.06, L + 6, 1.0)); box(bo, (e * 1.46, L / 2, .98), (.10, L + 6, .07)); box(bo, (e * 1.46, L / 2, 0), (.09, L + 6, .17)); box(bo, (e * 1.44, L / 2, 2.72), (.12, L + 6, .14))
    box(par, (0, L / 2, -.1), (3.1, L + 6, .1)); box(tap, (0, L / 2, 0), (1.55, L + 6, .012)); box(pl, (0, L / 2, 2.9), (3.1, L + 6, .1)); box(pap, (0, L, 0), (3.2, .1, 2.9)); box(bo, (0, L - .06, 0), (3.2, .05, 1.0))
    for i in range(6):
        for e in (-1, 1):
            y = 1.6 + i * 2.7 + (.0 if e < 0 else 1.2); 
            if y > L - 1: continue
            box(bo, (e * 1.45, y, 0), (.13, 1.16, 2.24)); treize = e > 0 and i == 3
            if treize: box(glow('ch', (1, .62, .26), 7), (1.38, y, .02), (.02, .92, 2.1)); box(bo, (1.38 - .36, y + .46 + .19, .02), (.05, .92, 2.08), 1.12); lampe('AREA', (1.25, y, 1.2), 95, (1, .60, .26), .9, (-1, y - .3, .4))
            else: box(mat('porte', (.11, .050, .022), .35), (e * 1.40, y, .02), (.05, .94, 2.08)); [box(bo, (e * 1.37, y, z), (.03, .62, h)) for z, h in ((.25, .65), (1.08, .78))]; bpy.ops.mesh.primitive_uv_sphere_add(radius=.035, location=(e * 1.33, y - .36, 1.02)); bpy.context.object.data.materials.append(lai)
            box(lai, (e * 1.375, y, 1.72 + .24), (.02, .16, .10))
        for e in (-1, 1): y = 2.95 + i * 2.7 + (0 if e < 0 else 1.2); (y < L - .6) and (box(lai, (e * 1.44, y, 1.72), (.04, .10, .22)), lathe(glow('ab', (1, .62, .28), 6), [(.05, 0), (.085, .14)], (e * 1.34, y, 1.86), 16), lampe('POINT', (e * 1.22, y, 2.02), 7.5, (1, .60, .28), .06))
    # groom de dos, devant la chambre 13
    y = 9.0; k = 1.32 / 1.35; x = .10; c1 = mat('livree', (.055, .085, .15)); petit(x, y, 0, 1.40, np.pi + .5, (.05, .08, .15), (.05, .03, .02), legs=(.05, .08, .15)); lathe(c1, [(.115, 0), (.12, .085), (0, .09)], (x, y + .01, 1.345), 24); lathe(lai, [(.121, .0), (.121, .018)], (x, y + .01, 1.345), 24); box(mat('plateau', (.6, .58, .52), .2), (x + .28, y - .02, .98), (.34, .24, .015), .5)
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.006, .005, .005, 1); lampe('AREA', (0, -1.2, 2.5), 26, (1, .7, .42), .8, (0, 4, .6)); rendre('couloir', (-.22, -1.7, 1.42), (.16, 9, 1.18), 28, .55)
# ---------------------------------------------------------------- V. la table : trois couverts, une chaise renversée
def table():
    FOG[:] = [None, 1, 1]; bo = mat('bois', (.11, .055, .026), .35, lambda m: m.mix(m.step(m.wave(5, 6, 4, dir='X'), .2, .8), (.055, .026, .012), (.15, .078, .038))); nap = mat('nappe', (.58, .54, .46), .9); mur = mat('mur', (.10, .115, .095), .9, lambda m: m.mix(m.step(m.noise(1.3, 6), .3, .7), (.055, .065, .055), (.135, .145, .115))); sol = mat('sol', (.09, .05, .026), .5); por = mat('porcelaine', (.66, .64, .58), .22); bleu = mat('filet', (.05, .10, .24), .25); ver = mat('verre', (.05, .06, .05), .06); lai = mat('laiton', (.55, .36, .11), .28); arg = mat('argent', (.55, .54, .50), .22)
    box(mur, (0, 2.3, -.2), (9, .1, 4)); box(sol, (0, 0, -.2), (9, 6, .1)); V, F = [], []; n, m_ = 120, 70; Z = .76
    def f(u, v): x, y = (u - .5) * 2.7, (v - .5) * 1.9; dx, dy = max(0, abs(x) - .92), max(0, abs(y) - .52); d = np.hypot(dx, dy); z = Z - min(d, .5) * .96; k = min(1, d / .3); fo = .035 * k * (np.sin(x * 21 + y * 3) if dy > dx else np.sin(y * 23 + x * 2)); return [np.sign(x) * (min(abs(x), .92 + dx * .16) + (fo if dx >= dy else 0)), np.sign(y) * (min(abs(y), .52 + dy * .16) + (fo if dy > dx else 0)), z + .0035 * fbm(x, y, 6, 3, 2) * (1 - k)]
    for j in range(m_): V += [f(i / (n - 1), j / (m_ - 1)) for i in range(n)]
    F = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(m_ - 1) for i in range(n - 1)]; smooth(add('nappe', V, F, nap)); box(bo, (0, 0, .6), (1.8, 1.0, .14)); [box(bo, (x, y, -.1), (.09, .09, .8)) for x in (-.8, .8) for y in (-.42, .42)]
    def couvert(x, y, a, plein=1):
        lathe(por, [(.0, .004), (.085, .004), (.125, .022), (.128, .025), (.086, .010), (.0, .009)], (x, y, Z), 48); lathe(bleu, [(.118, .0212), (.124, .0243)], (x, y, Z + .0012), 48); c, s = np.cos(a), np.sin(a); P = lambda u, v: (x + u * c - v * s, y + u * s + v * c, Z + .004); [box(arg, P(e * .165, 0), (.012, .19, .004), a) for e in (-1, 1)]; box(arg, P(-.165, .10), (.026, .05, .004), a); u, v, _ = P(.12, .17)
        if plein: lathe(ver, [(.032, .002), (.030, .004), (.005, .008), (.005, .065), (.034, .095), (.040, .14), (.034, .165)], (u, v, Z), 28)
        else: lathe(ver, [(.032, .002), (.030, .004), (.005, .008), (.005, .065), (.034, .095), (.040, .14), (.034, .165)], (u + .05, v - .02, Z + .042), 28, ax=[[0, 0, 1], [0, 1, 0], [-1, 0, 0]])
    couvert(-.55, -.22, .35); couvert(.52, -.24, -.3, 0); couvert(-.02, .30, np.pi)
    # vin renversé, chandelle, noix, photo
    vin = mat('vin', (.10, .006, .010), .12); [lathe(vin, [(0, .0045), (s, .0035), (s * 1.06, .002)], (.60 + dx, -.02 + dy, Z), 30) for dx, dy, s in ((0, 0, .055), (.05, -.03, .040), (-.045, -.035, .032), (.02, -.085, .024))]
    lathe(lai, [(.07, 0), (.075, .008), (.02, .02), (.014, .05), (.02, .09), (.013, .12), (.030, .15), (.032, .16)], (.10, -.02, Z), 32); lathe(mat('cire', (.62, .55, .40), .5), [(.012, .15), (.0125, .30), (.009, .305), (0, .303)], (.10, -.02, Z), 20); lathe(glow('flamme', (1, .62, .22), 42), [(0, .31), (.007, .322), (.0065, .335), (0, .362)], (.10, -.02, Z), 12); lampe('POINT', (.10, -.03, Z + .37), 9.5, (1, .60, .27), .018)
    r = np.random.RandomState(3); nx = mat('noix', (.20, .12, .06), .7)
    for x, y in ((-.22, -.27), (-.15, -.20), (-.26, -.18), (-.10, -.30), (.24, -.33), (-.32, .12)): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.021, location=(x, y, Z + .020)); o = bpy.context.object; [setattr(v, 'co', v.co * (1 + .05 * math.sin(v.co.x * 420) + .04 * math.sin(v.co.y * 380 + v.co.z * 300))) for v in o.data.vertices]; o.scale = (1, 1.2, .95); o.rotation_euler = tuple(r.uniform(0, 3, 3)); smooth(o).data.materials.append(nx)
    lathe(mat('bouteille', (.015, .035, .018), .10), [(0, 0), (.040, .002), (.042, .02), (.042, .19), (.035, .23), (.016, .26), (.0145, .32), (.017, .325), (.0, .327)], (-.32, .20, Z), 30); box(mat('etiq', (.55, .48, .33), .8), (-.32, .1585, Z + .07), (.055, .002, .075))
    def chaise(x, y, a, ch=0):
        import mathutils; col = bpy.data.collections.new('ch'); S = []; [S.append(box(bo, (e * .20, g * .19, 0), (.04, .04, .46))) for e in (-1, 1) for g in (-1, 1)]; S.append(box(bo, (0, 0, .45), (.46, .44, .045), bev=.012)); [S.append(box(bo, (e * .20, .20, .49), (.04, .035, .56), 0, (-.10, 0))) for e in (-1, 1)]; [S.append(box(bo, (0, .205 + .055 * z, .49 + z * .56), (.40, .025, .075), bev=.01)) for z in (.42, .68, .93)]; T = mathutils.Matrix.Translation((x, y, 0)) @ mathutils.Matrix.Rotation(a, 4, 'Z') @ (mathutils.Matrix.Translation((0, .1, .22)) @ mathutils.Matrix.Rotation(-1.52, 4, 'X') if ch else mathutils.Matrix.Identity(4))
        for o in S: o.matrix_world = T
    chaise(-1.32, -.18, 1.75); chaise(-.05, .92, .06); chaise(1.42, .30, -.75, 1)
    # fenêtre et orage, cadre au mur
    fen = glow('nuit', (.09, .15, .27), .30); box(fen, (1.35, 2.24, .95), (1.05, .02, 1.5)); [box(bo, (1.35 + x, 2.21, .90), (.07, .06, 1.62)) for x in (-.55, 0, .55)]; [box(bo, (1.35, 2.21, z), (1.2, .06, .07)) for z in (.88, 1.62, 2.44)]; ri = mat('rideau', (.17, .028, .026), .9); [smooth(add('rid', *(lambda X, Zz: ([[x0 + .02 * np.sin(z * 2), 2.12 + .05 * np.sin(x0 * 48), z] for z in Zz for x0 in X], [[j * len(X) + i, j * len(X) + i + 1, (j + 1) * len(X) + i + 1, (j + 1) * len(X) + i] for j in range(len(Zz) - 1) for i in range(len(X) - 1)]))(np.linspace(a, b, 60), np.linspace(-.1, 2.55, 12)), ri)) for a, b in ((.52, .90), (1.82, 2.22))]; lampe('AREA', (1.35, 2.0, 1.7), 13, (.45, .60, 1), 1.0, (0, 0, .8))
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .010, .012, 1); lampe('AREA', (-2.2, -2.0, 2.4), 16, (1, .74, .48), .6, (0, 0, .8)); rendre('table', (-.28, -2.05, 1.55), (.14, .10, .86), 33, .75)
if __name__ == '__main__':
    for n in sys.argv[1:]: bl.reset(); globals()[n]()

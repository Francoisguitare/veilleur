"""Décor du théâtre : la toile de fond (forêt au clair de lune) et les deux châssis d'arbres (rendus simples, repeints ensuite).
python foret.py fond | arbres -> $TOILES/d_<nom>.png   QUICK=1 : aperçu"""
from decors import *
import decors
def arbre(V, F, p, h, r, seed, pen=(0, 0), prof=5, tors=.22, haut=.34, etale=1.):
    """tronc et branches tordues : V, F complétés ; rend les bouts de branches"""
    R = np.random.RandomState(seed); bouts = []
    def br(p, d, L, r, k):
        n = 7 if k == 0 else 5; P, Q = [np.array(p, float)], [r * (1.5 if k == 0 else 1)]; d = np.array(d, float); d /= np.linalg.norm(d)
        for i in range(n):
            d = d + R.normal(0, tors * (.45 if k == 0 else 1), 3) * [1, .8, .7] + np.array([0, 0, .10 if k else .05]); d /= np.linalg.norm(d); P.append(P[-1] + d * L / n); t = (i + 1) / n; Q.append(r * (1 - t * (.42 if k == 0 else .62)))
        a, b = tube(P, Q, 9 if k == 0 else 6 if k < 3 else 4); o = len(V); V.extend(a); F.extend([[i + o for i in f] for f in b])
        if k >= prof: bouts.append(P[-1]); return
        m = R.randint(3, 5) if k == 0 else R.randint(2, 4)
        for j in range(m):
            t = R.uniform(haut if k == 0 else .35, .98) if j else .99; i = min(n - 1, int(t * n)); q = P[i] + (P[i + 1] - P[i]) * (t * n - i); a = R.uniform(0, 6.283); w = np.array([np.cos(a), np.sin(a) * .6, 0]); u = d * R.uniform(.35, .75) + w * R.uniform(.6, 1.05) * etale + [0, 0, .12]; br(q, u, L * R.uniform(.46, .68), Q[i] * R.uniform(.48, .68), k + 1)
    br(p, (pen[0], pen[1], 1), h, r, 0); return bouts
def feuilles(pts, m, seed, n=40, s=.13, ray=.55):
    """touffes de feuilles autour des bouts de branches"""
    R = np.random.RandomState(seed); pts = np.array(pts); c = pts[R.randint(len(pts), size=n * len(pts))] + R.normal(0, ray, (n * len(pts), 3)) * [1, 1, .62]; k = len(c); a, b = R.normal(0, 1, (k, 3)), R.normal(0, 1, (k, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b -= a * (a * b).sum(1)[:, None]; b /= np.linalg.norm(b, axis=1)[:, None]; z = s * R.uniform(.6, 1.4, (k, 1)); V = np.stack([c - a * z, c + b * z * .5, c + a * z, c - b * z * .5], 1).reshape(-1, 3)
    me = bpy.data.meshes.new('feu'); me.from_pydata(V.tolist(), [], (np.arange(k * 4).reshape(-1, 4)).tolist()); me.materials.append(m); o = bpy.data.objects.new('feu', me); bpy.context.scene.collection.objects.link(o); return o
def touffe(P, m, seed, dens=230, s=.085):
    """masses de feuillage : [(x, y, z, rx, ry, rz)], feuilles tournées vers l'extérieur"""
    R = np.random.RandomState(seed); W = []
    for x, y, z, rx, ry, rz in P:
        n = int(dens * (rx * rz + rx * ry + ry * rz)); d = R.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; k = 1 + .22 * np.sin(d[:, 0] * 5 + seed) * np.cos(d[:, 2] * 4 + x) + .16 * np.sin(d[:, 2] * 9 + d[:, 0] * 7); c = d * (R.uniform(.62, 1.04, n) * k)[:, None] * [rx, ry, rz] + [x, y, z]; N = d + R.normal(0, .42, (n, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; b = R.normal(0, 1, (n, 3)) + [0, 0, -.8]; b -= N * (N * b).sum(1)[:, None]; b /= np.linalg.norm(b, axis=1)[:, None]; a = np.cross(N, b); z_ = s * R.uniform(.6, 1.45, (n, 1)); W.append(np.stack([c - b * z_, c + a * z_ * .52, c + b * z_ * 1.15, c - a * z_ * .52], 1).reshape(-1, 3))
    V = np.concatenate(W); me = bpy.data.meshes.new('tou'); me.from_pydata(V.tolist(), [], np.arange(len(V)).reshape(-1, 4).tolist()); me.materials.append(m); o = bpy.data.objects.new('tou', me); bpy.context.scene.collection.objects.link(o); return o
def ecorce(n, c): return mat(n, c, .95, lambda m: m.bump(m.noise(7, 6, .6, stretch=(1, 1, .16)), .9, .05).bump(m.noise(22, 5, .6, stretch=(1, 1, .2)), .5, .015).mix(m.step(m.noise(3.2, 7, .62, stretch=(1, 1, .22)), .34, .66), tuple(x * .38 for x in c), tuple(min(1, x * 1.35) for x in c)))
def fond():
    decors.FOG[:] = [(.030, .075, .100), 30., 1.35]; R = np.random.RandomState(4)
    chemin = lambda y: 1.1 * np.sin(y * .16) * np.clip((y - 3) / 12, 0, 1)
    def sol(x, y): d = abs(x - chemin(y)); k = np.clip((d - 1.0) / 2.2, 0, 1); return fbm(x, y, .30, 5, 2) * .55 * k + .10 * k + max(0, d - 3) * .10 + max(0, y - 6) * .028
    H = mat('herbe', (.05, .075, .045), .95, lambda m: m.mix(m.step(m.noise(1.3, 7, .62), .36, .66), (.012, .026, .022), (.075, .098, .052))); grid('sol', sol, -34, 34, -7.5, 60, 260, 250, H)
    T = mat('terre', (.21, .16, .10), .95); Y = np.linspace(-7.4, 46, 180); V, F = [], []
    for y in Y: V += [[chemin(y) + e * (1.05 + .22 * np.sin(y * 2.1 + e)) , y, sol(chemin(y), y) + .05 - .05 * abs(e)] for e in np.linspace(-1, 1, 7)]
    F = [[i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j] for i in range(len(Y) - 1) for j in range(6)]; smooth(add('chemin', V, F, T))
    # premier plan : deux vieux arbres penchés au-dessus du passage ; puis des rangs de plus en plus pâles
    E1 = ecorce('e1', (.115, .085, .060)); E2 = ecorce('e2', (.075, .072, .068)); L1 = mat('f1', (.040, .072, .040), .9, lambda m: m.mix(m.step(m.noise(.9, 4), .35, .65), (.012, .030, .024), (.070, .105, .045))); L2 = mat('f2', (.030, .060, .052), .9)
    V, F = [], []; B = []
    for x, y, h, r, s, pen in [(-2.55, 2.2, 5.6, .42, 5, (.10, 0)), (2.65, 2.4, 5.8, .45, 12, (-.10, 0)), (-7.4, 1.6, 7.2, .55, 21, (.05, 0)), (7.6, 1.4, 7.4, .58, 32, (-.04, 0))]: B += arbre(V, F, (x, y, sol(x, y) - .2), h, r, s, pen, 4, .26, .42, 1.1)
    smooth(add('a1', V, F, E1)); feuilles([b for b in B if b[2] > 4.4], L1, 3, 26, .13, .50)
    V, F, B = [], [], []; n = 0
    while n < 30:
        y = R.uniform(6, 30); x = R.uniform(-20, 20) * (.5 + y / 30)
        if abs(x - chemin(y)) < 1.7 + y * .05 or abs(x - .385 * (y + 9.4)) < 1.25 + y * .055 or abs(x + .163 * (y + 9.4)) < 1.0 + y * .02: continue
        n += 1; B += arbre(V, F, (x, y, sol(x, y) - .2), R.uniform(6, 10), R.uniform(.18, .42), 100 + n, (R.normal(0, .08), 0), 3, .24, .35)
    smooth(add('a2', V, F, E2)); feuilles([b for b in B if b[2] > 4], L2, 5, 18, .18, .7)
    R2 = np.random.RandomState(8); touffe([(-5.2, 1.6, 7.0, 2.3, .9, .9), (-2.2, 1.9, 7.5, 1.9, .8, .75), (.7, 2.4, 7.9, 2.0, .8, .65), (4.4, 1.8, 7.6, 1.7, .8, .7), (8.8, 1.2, 7.0, 1.9, .9, 1.1), (-9.4, 1.0, 5.6, 1.5, .8, 1.3)], L1, 2, 170, .13)
    touffe([(chemin(y) + e * (2.3 + R2.exponential(2.6)), y, .15, R2.uniform(.4, .95), .5, R2.uniform(.28, .62)) for y in np.linspace(.4, 15, 26) for e in (-1, 1)], L2, 4, 330, .075)
    touffe([(R2.uniform(-16, 16) * (.6 + y / 24), y, R2.uniform(6.2, 8.4) + y * .05, R2.uniform(1.2, 2.3), 1, R2.uniform(.6, 1.1)) for y in np.linspace(7, 22, 20)], L2, 5, 75, .17)
    # fougères et ronces au bord du chemin
    V, F = [], []
    for i in range(190):
        y = R.uniform(-1, 16) ** 1.0; e = R.choice([-1, 1]); x = chemin(y) + e * (1.25 + R.exponential(1.6)); z = sol(x, y)
        for a in np.linspace(0, 6.28, 9)[:-1] + R.uniform(0, 1): L = R.uniform(.28, .62); q = np.array([np.cos(a), np.sin(a), 0]); w = np.array([-q[1], q[0], 0]) * .055; o = len(V); P = [np.array([x, y, z]) + q * L * t + [0, 0, L * (1.25 * t - 1.05 * t * t)] for t in (0, .35, .7, 1)]; V += [v for k, p in enumerate(P) for v in (p - w * (1, 1.5, 1, .1)[k], p + w * (1, 1.5, 1, .1)[k])]; F += [[o + 2 * k, o + 2 * k + 1, o + 2 * k + 3, o + 2 * k + 2] for k in range(3)]
    add('fou', V, F, mat('fou', (.06, .10, .05), .9))
    roc = mat('roc', (.10, .11, .11), .95)
    for i in range(26): y = R.uniform(0, 12); x = chemin(y) + R.choice([-1, 1]) * R.uniform(1.15, 2.6); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=R.uniform(.08, .26), location=(x, y, sol(x, y))); o = bpy.context.object; o.scale = (1, .8, .62); o.data.materials.append(roc); [setattr(v, 'co', v.co * (1 + .22 * fbm(v.co.x * 6 + i, v.co.y * 6 + v.co.z * 5, 1.4, 3, i))) for v in o.data.vertices]
    # une cabane au loin, sa fenêtre allumée
    xh, yh = -5.6, 25; zh = sol(xh, yh); bo = mat('cab', (.05, .045, .042)); box(bo, (xh, yh, zh), (2.4, 2.2, 1.9), .3); [box(bo, (xh + e * .55, yh, zh + 1.75), (1.75, 2.6, .10), .3, (0, e * .72)) for e in (-1, 1)]; box(glow('fen', (1, .50, .16), 7), (xh + .30, yh - 1.22, zh + .75), (.46, .06, .56), .3); lampe('POINT', (xh + .5, yh - 2.2, zh + 1), 60, (1, .55, .22), .2)
    # la lune, son halo, la brume
    az, el = .366, .150; D = np.array([np.sin(az), np.cos(az) * np.cos(el), np.sin(el)]); D /= np.linalg.norm(D); c = D * 120
    bpy.ops.mesh.primitive_uv_sphere_add(radius=6.4, segments=48, ring_count=24, location=c + [0, 0, 2.2]); m = nt.M('lune'); m.n; g = glow('lune', (.96, .93, .78), 1.5); N = g.node_tree.nodes; x = N.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = .30; x.inputs['Detail'].default_value = 5; r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .7; r.inputs[3].default_value = 1.65; r.inputs[4].default_value = .95; tc = N.new('ShaderNodeNewGeometry'); g.node_tree.links.new(tc.outputs['Position'], x.inputs['Vector']); g.node_tree.links.new(x.outputs[0], r.inputs[0]); g.node_tree.links.new(r.outputs[0], N['Emission'].inputs[1]); bpy.context.object.data.materials.append(g)
    def ciel_(m):
        X = m.xyz(m._co); d = [m.math('SUBTRACT', X[i], float(D[i] + (.018 if i == 2 else 0))) for i in range(3)]; q = m.add(m.add(m.mul(d[0], d[0]), m.mul(d[1], d[1])), m.mul(d[2], d[2])); n = m.noise(3.2, 7, .6, stretch=(1, 1, 3.0)); c = m.mix(m.step(X[2], .0, .55), (.040, .098, .120), (.010, .026, .050)); c = m.mix(m.mul(m.step(n, .46, .70), .55), c, (.075, .125, .14)); c = m.mix(m.mul(m.math('EXPONENT', m.mul(q, -26)), m.step(n, .2, .75, 1, .45)), c, (.34, .44, .40)); return m.mix(m.mul(m.math('EXPONENT', m.mul(q, -170)), .75), c, (.80, .82, .62))
    ciel(ciel_); lampe('SUN', tuple(c), .85, (.66, .84, 1), .03, (0, 8, 0)); lampe('AREA', (0, -7, 1.2), 420, (1, .66, .36), 8, (0, 6, 2.2)); lampe('AREA', (-9, -3, 8), 260, (.46, .68, 1), 7, (0, 10, 2))
    rendre('fond', (0, -9.4, 1.9), (0, 20, 5.0), 21.5, .9, (944, 398) if Q else (2560, 1080))
def arbres():
    decors.FOG[:] = [None, 60., 1.]; sc = bpy.context.scene; E1 = ecorce('e1', (.120, .090, .062)); L1 = mat('f1', (.045, .080, .042), .9, lambda m: m.mix(m.step(m.noise(.9, 4), .35, .65), (.014, .034, .028), (.085, .125, .052))); M_ = mat('mou', (.06, .10, .035), .95)
    MASSES = [[(-.55, 4.35, .62, .46), (.30, 4.42, .68, .44), (.72, 3.72, .44, .36), (-.80, 3.55, .36, .34), (.05, 3.72, .50, .30), (.78, 2.86, .30, .22), (-.72, 2.72, .22, .20), (-.70, .26, .46, .36), (.62, .22, .52, .34), (.0, .10, .60, .22), (.92, .62, .20, .26)],
        [(.45, 4.40, .62, .44), (-.40, 4.36, .64, .48), (-.80, 3.62, .34, .40), (.76, 3.50, .38, .32), (-.10, 3.80, .46, .28), (-.84, 2.58, .24, .24), (.66, 2.44, .26, .18), (.68, .30, .46, .42), (-.62, .24, .54, .36), (.0, .12, .60, .24), (-.96, .78, .17, .30)]]
    for k, (x0, e) in enumerate([(-1.25, 1), (1.25, -1)]):
        V, F, R = [], [], np.random.RandomState(20 + k); T = lambda P, r, n=12: (lambda q: (F.extend([[i + len(V) for i in f] for f in q[1]]), V.extend(q[0])))(tube(P, r, n)); W = lambda x, z, y=0: (x0 + e * x, y, z)
        def courbe(A, r0, r1, m=26, a=.05, n=14): A = np.array(A, float); t = np.linspace(0, len(A) - 1, m); i = np.minimum(t.astype(int), len(A) - 2); f = (t - i)[:, None]; g = lambda q: A[np.clip(q, 0, len(A) - 1)]; P = .5 * ((2 * g(i)) + (-g(i - 1) + g(i + 1)) * f + (2 * g(i - 1) - 5 * g(i) + 4 * g(i + 1) - g(i + 2)) * f ** 2 + (-g(i - 1) + 3 * g(i) - 3 * g(i + 1) + g(i + 2)) * f ** 3); u = np.linspace(0, 1, m); T(P + R.normal(0, a * .16, P.shape), (r0 + (r1 - r0) * u ** .8) * (1 + .10 * np.sin(u * 23 + k)) + (.16 * np.exp(-u / .045) if r0 > .2 else 0), n)
        courbe([W(-.10, -.1), W(-.16, .9), W(.06, 1.9), W(-.04, 2.9), W(.14, 3.9), W(.06, 4.8)], .285, .15); courbe([W(.02, 1.75), W(.34, 2.25, -.12), W(.52, 2.95, -.16), W(.86, 3.55, -.1)], .15, .05, 18); courbe([W(-.02, 2.5), W(-.40, 2.95, -.1), W(-.56, 3.5, -.12), W(-.94, 3.9, -.1)], .13, .045, 18); courbe([W(.42, 2.6, -.14), W(.70, 2.72, -.2), W(.98, 2.62, -.2)], .06, .018, 12, .05, 8); courbe([W(-.30, 2.8, -.1), W(-.62, 2.66, -.2), W(-.92, 2.74, -.2)], .055, .016, 12, .05, 8); courbe([W(.62, -.1, .35), W(.66, 1.6, .35), W(.56, 3.0, .35), W(.72, 4.6, .35)], .10, .06, 20); courbe([W(-.66, -.1, .4), W(-.74, 1.5, .4), W(-.60, 3.2, .4), W(-.70, 4.7, .4)], .08, .05, 20)
        for a in (-.62, -.34, .30, .60): courbe([W(-.06, .30, -.16), W(a * .6, .12, -.34), W(a * 1.25, -.02, -.40)], .11, .03, 10, .04, 8)
        # lierre enroulé
        for h0 in (0, 2.4): t = np.linspace(0, 1, 60); T([W(-.10 + .06 * np.sin(z * 2.2) + .30 * np.cos(z * 3.1 + h0), z, -.29 * abs(np.sin(z * 3.1 + h0)) - .02) for z in .1 + t * 3.3], np.full(60, .016), 6)
        smooth(add('t', V, F, E1)); touffe([(x0 + e * x, -.25, z, rx, .30, rz) for x, z, rx, rz in MASSES[k]], L1, 7 + k, 950, .056); touffe([(x0 + e * (-.10 + .30 * np.cos(z * 3.1)), -.26 * abs(np.sin(z * 3.1)) - .05, z, .085, .05, .10) for z in np.linspace(.3, 3.4, 26)], L1, 11 + k, 2600, .038)
        V, F = [], []
        for i in range(30):
            x = x0 + R.uniform(-.86, .86); y = R.uniform(-1.0, -.35)
            for a in np.linspace(0, 6.28, 10)[:-1] + R.uniform(0, 1): L = R.uniform(.22, .52); q = np.array([np.cos(a) * .7, np.sin(a), 0]); w = np.array([-q[1], q[0], 0]) * .05; o = len(V); P = [np.array([x, y, -.02]) + q * L * t + [0, 0, L * (1.35 * t - .85 * t * t)] for t in (0, .35, .7, 1)]; V += [v for j, p in enumerate(P) for v in (p - w * (1, 1.5, 1, .1)[j], p + w * (1, 1.5, 1, .1)[j])]; F += [[o + 2 * j, o + 2 * j + 1, o + 2 * j + 3, o + 2 * j + 2] for j in range(3)]
        V = np.array(V); V[:, 0] = x0 + np.clip(V[:, 0] - x0, -1.12, 1.12); add('fou', V, F, M_)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.055, .10, .13, 1); lampe('SUN', (6, -6, 9), 1.3, (.66, .84, 1), .05, (0, 0, 2)); lampe('AREA', (0, -6, .4), 210, (1, .68, .38), 4, (0, 0, 1.6))
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); c.data.type = 'ORTHO'; c.data.ortho_scale = 5; c.location = (0, -20, 2.5); c.rotation_euler = (np.pi / 2, 0, 0); sc.camera = c; r = sc.render; r.engine = 'CYCLES'; r.resolution_x = r.resolution_y = 512 if Q else 1536; r.film_transparent = True; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .9; r.filepath = TO + 'd_arbres' + ('_q' if Q else '') + '.png'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True); print('peint arbres', flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:]: bl.reset(); globals()[n]()

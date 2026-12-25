"""Objets à prendre en main : jouets, souvenirs, outils. python objets.py nom [nom…]
Chaque objet est modelé finement, puis allégé ; couleur, relief et brillance sont cuits dans une image."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('TEXN', '512')
from fp import *
import perso as PP
from PIL import ImageDraw, ImageFilter, ImageFont
TMP = os.environ.get('TMPO', OUT + '/'); face = lambda V, d=0: np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) # repère du jeu : devant = +z
rs = np.random.RandomState
def add(s, n, VF, m, t, k=1, sub=1, dans=None, **q):
    o = s.part(n, np.asarray(VF[0], float), VF[1], s.rigid(len(VF[0])), m, t, sub=sub, scale=k, **q)
    if dans: s.parts[-1]['dans'] = dans
    return o
def pose(VF, R=None, t=(0, 0, 0), k=1): V = np.asarray(VF[0], float) * k; return (V if R is None else V @ np.asarray(R).T) + np.array(t, float), VF[1]
def metal(*a, **k): m = nt.metal(*a, **k); m['metal'] = 1; return m
def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def vers(d): # matrice qui mène l'axe z vers d
    return between(np.array([0, 0, 1.]), np.array(d, float))
def sphere(c, r, n=(24, 14), R=None):
    u, v = n; V = [[np.cos(a) * np.sin(b), np.sin(a) * np.sin(b), np.cos(b)] for b in np.linspace(0, np.pi, v) for a in np.linspace(0, 2 * np.pi, u, endpoint=False)]; F = [[i * u + j, (i + 1) * u + j, (i + 1) * u + (j + 1) % u, i * u + (j + 1) % u] for i in range(v - 1) for j in range(u)]; V = np.array(V) * np.broadcast_to(r, 3); return (V if R is None else V @ R.T) + np.array(c, float), F
def boite(w, d, h, bev=.004, seg=3, c=(0, 0, 0)):
    """pavé posé sur z=0, arêtes adoucies"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); 
    for v in bm.verts: v.co = (v.co.x * w, v.co.y * d, (v.co.z + .5) * h)
    if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=seg, profile=.6, affect='EDGES')
    V = np.array([v.co[:] for v in bm.verts]) + np.array(c, float); bm.verts.index_update(); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return V, F
def fondre(L, vox=.0022, lisse=6, k=.6):
    """soude plusieurs formes en une seule peau"""
    V, F, o = [], [], 0
    for v, f in L: V.append(v); F += [[i + o for i in q] for q in f]; o += len(v)
    ob = bl.mesh('fonte', np.concatenate(V), F, blender=True); m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m = ob.modifiers.new('l', 'SMOOTH'); m.iterations = lisse; m.factor = k; bl.apply(ob); r = bl.coords(ob).copy(), [list(p.vertices) for p in ob.data.polygons]; bpy.data.objects.remove(ob); return r
def capsule(a, b, ra, rb, n=20, m=9):
    a, b = np.array(a, float), np.array(b, float); d = norm(b - a); R = vers(d); V = []; L = np.linalg.norm(b - a); rows = [(ra * np.sin(t), -ra * np.cos(t)) for t in np.linspace(0, np.pi / 2, m)] + [(rb * np.cos(t), L + rb * np.sin(t)) for t in np.linspace(0, np.pi / 2, m)]
    for r, z in rows: V += [[r * np.cos(u), r * np.sin(u), z] for u in np.linspace(0, 2 * np.pi, n, endpoint=False)]
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(rows) - 1) for j in range(n)]; return np.array(V) @ R.T + a, F
def touffes(VF, n, L=(.005, .009), w=.0007, seed=0, sens=(0, -.25, -1), couche=.75, dehors=None):
    """poils courts semés sur une surface : vrais brins, cuits ensuite dans le relief"""
    r = rs(seed); V, F = np.asarray(VF[0]), VF[1]; T = np.array([[f[0], f[i], f[i + 1]] for f in F for i in range(1, len(f) - 1)]); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1); N /= np.maximum(A, 1e-12)[:, None]; i = r.choice(len(T), n, p=A / A.sum()); u, v = r.rand(n), r.rand(n); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; P = a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None]; N = N[i]
    if dehors is not None: k = dehors(P); P, N = P[k], N[k]
    n = len(P); g = np.array(sens, float); D = g - N * (N @ g)[:, None] + r.normal(0, .45, (n, 3)); D -= N * (D * N).sum(1, keepdims=True); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); S = np.cross(N, D); l = r.uniform(*L, n)[:, None]; m = P + (N * (1 - couche) * 1.5 + D * couche * .8) * l * .5; e = P + (N * (1 - couche) * .9 + D * couche) * l + S * l * r.normal(0, .2, (n, 1)); W = w * r.uniform(.6, 1.3, (n, 1)); O = np.stack([P - S * W - N * w, P + S * W - N * w, P + N * W * .9, m - S * W * .8, m + S * W * .8, m + N * W * .7, e], 1).reshape(-1, 3)
    f = np.array([[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]]); g3 = np.array([[3, 4, 6], [4, 5, 6], [5, 3, 6]]); b0 = np.arange(n)[:, None, None] * 7; return O, (f[None] + b0).reshape(-1, 4).tolist() + (g3[None] + b0).reshape(-1, 3).tolist()
def velu(s, n, VF, T, m, t, k=1, gonfle=.0022, ext=.007):
    """pièce poilue : la version légère part du corps, un peu gonflé, pas des poils"""
    V, F = np.asarray(VF[0]), VF[1]; F = [f[::-1] for f in F] if volume(V, F) < 0 else F; T = (T[0], [f[::-1] for f in T[1]]) if volume_touffe(T) < 0 else T; add(s, n, coller((V, F), T), m, t, k, 0); s.parts[-1].update(ext=ext, base=(V + cloth.vnormals(V, F) * gonfle, F), plat=1)
def volume_touffe(T): V, F = T; V, F = V[:7], [f for f in T[1] if max(f) < 7]; return volume(V, F)
def coller(A, B): return np.concatenate([A[0], B[0]]), list(A[1]) + [[i + len(A[0]) for i in f] for f in B[1]]
def poli(c, a, b, n=20): return [c(t) for t in np.linspace(a, b, n)]
def volume(V, F):
    """volume signé autour du centre : négatif = faces à l'envers"""
    V = V - V.mean(0); T = np.array([[f[0], f[i], f[i + 1]] for f in F for i in range(1, len(f) - 1)]); return float((V[T[:, 0]] * np.cross(V[T[:, 1]], V[T[:, 2]])).sum())
def endroit(o, plat=0):
    """retourne, morceau par morceau, les volumes à l'envers ; une feuille ouverte garde le sens dans lequel elle a été écrite"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    F = [list(p.vertices) for p in o.data.polygons]; V = np.array(bl.coords(o)); _, I = np.unique(np.round(V, 6), axis=0, return_inverse=True); I = np.ravel(I); nf = len(F); n = I.max() + 1
    f_ = np.repeat(np.arange(nf), [len(f) for f in F]); a = np.concatenate([f for f in F]); b = np.concatenate([f[1:] + f[:1] for f in F]); a, b = I[a], I[b]; k, L = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False); lab = L[[I[f[0]] for f in F]]
    P = np.zeros((n, 3)); P[I] = V; c = np.zeros((k, 3)); np.add.at(c, L, P); c /= np.maximum(1, np.bincount(L, minlength=k))[:, None]; T = np.array([(i, f[0], f[j], f[j + 1]) for i, f in enumerate(F) for j in range(1, len(f) - 1)]); Q = [V[T[:, j]] - c[lab[T[:, 0]]] for j in (1, 2, 3)]; cr = np.cross(Q[1], Q[2]); v = np.bincount(lab[T[:, 0]], (Q[0] * cr).sum(1) / 6, minlength=k); A = np.bincount(lab[T[:, 0]], np.linalg.norm(np.cross(Q[1] - Q[0], Q[2] - Q[0]), axis=1) / 2, minlength=k)
    m = a != b; e = np.sort(np.stack([a[m], b[m]], 1), 1); u, x, ct = np.unique(e, axis=0, return_index=True, return_counts=True); g = L[u[:, 0]]; tot = np.bincount(g, minlength=k); ouv = np.bincount(g, ct != 2, minlength=k); clos = ouv < .02 * np.maximum(1, tot); env = (v < 0) & (clos | ((not plat) & (np.abs(v) / np.maximum(1e-12, A) ** 1.5 > .02)))
    if env.any():
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); [bm.faces[i].normal_flip() for i in np.nonzero(env[lab])[0]]; bm.to_mesh(o.data); bm.free()
def regrouper(s):
    """réunit les petites pièces de même matière : la cuisson va beaucoup plus vite"""
    for p in [q for q in s.parts if q.get('dans')]:
        t = next(q for q in s.parts if q['name'] == p['dans'])
        for o in bpy.context.scene.objects: o.select_set(False)
        t.setdefault('base', (bl.coords(t['o']).copy(), [list(f.vertices) for f in t['o'].data.polygons])); p['o'].select_set(True); t['o'].select_set(True); bpy.context.view_layer.objects.active = t['o']; bpy.ops.object.join(); s.parts.remove(p)
    G = {}
    for p in s.parts: G.setdefault((p['o'].data.materials[0].name, p['scale'], 'base' in p), []).append(p)
    L = []
    for k, g in G.items():
        lo = []
        for p in g:
            endroit(p['o'], p.get('plat'))
            if 'base' in p: V, F = p['base']; o = bl.mesh('L', V, F, blender=True); endroit(o, p.get('plat'))
            else: o = p['o'].copy(); o.data = p['o'].data.copy(); bpy.context.collection.objects.link(o)
            o.data.materials.clear(); q = o.modifiers.new('w', 'WELD'); q.merge_threshold = 2e-5; o.modifiers.new('t', 'TRIANGULATE'); bl.apply(o); n = len(o.data.polygons)
            if n > p['tris']: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = p['tris'] / n; m.use_collapse_triangulate = True; bl.apply(o)
            lo.append(o)
        for H in (lo, [p['o'] for p in g]):
            if len(H) > 1:
                for o in bpy.context.scene.objects: o.select_set(False)
                for o in H: o.select_set(True)
                bpy.context.view_layer.objects.active = H[0]; bpy.ops.object.join()
        o = g[0]['o']; L.append({**g[0], 'lo': lo[0], 'W': s.rigid(len(o.data.vertices)), 'name': f"{g[0]['name']}{len(L)}", 'ext': max(p.get('ext', .004) for p in g)})
    s.parts = L
def enduire(s):
    """couleurs prolongées autour des morceaux (pas de liseré noir de loin) ; métal noté dans la transparence (128 = métal)"""
    from scipy import ndimage as nd; T = s.tc.shape[0]; k = 4; A, B = Image.new('L', (T * k, T * k)), Image.new('L', (T * k, T * k)); da, db = ImageDraw.Draw(A), ImageDraw.Draw(B); mt = 0
    for p in s.parts:
        me = p['lo'].data; me.calc_loop_triangles(); u = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', u); u = (u.reshape(-1, 2) * [1, -1] + [0, 1]) * T * k; m = p['o'].data.materials[0].get('metal'); mt |= bool(m)
        for t in me.loop_triangles: q = [tuple(u[l]) for l in t.loops]; da.polygon(q, 255); m and db.polygon(q, 255)
    cv = np.asarray(A.resize((T, T), Image.BOX)) > 90; m = np.asarray(B.resize((T, T), Image.BOX)).astype(float); ix = nd.distance_transform_edt(~cv, return_distances=False, return_indices=True); s.tc = s.tc[ix[0], ix[1]]; s.tn = s.tn[ix[0], ix[1]]; im = Image.fromarray(s.tc)
    if mt: m = (m > 90)[ix[0], ix[1]]; im.putalpha(Image.fromarray(np.where(m, 128, 255).astype('uint8')))
    im.save(f'{OUT}/{s.name}_c.webp', quality=84, method=6, exact=True); Image.fromarray(s.tn).save(f'{OUT}/{s.name}_n.webp', quality=86, method=6); return int(mt)
def finir(s, vw, ao=.85, repere=face, angle=48):
    """pièces -> maillage léger et une image"""
    f = SHOTS + s.name
    if os.environ.get('QUICK'): return voir(s, f, vw)
    regrouper(s); lo = [p['lo'] for p in s.parts]
    for p in s.parts:
        L = p['lo']; L.data.shade_smooth(); L.data.set_sharp_from_angle(angle=np.radians(angle))
        while L.data.uv_layers: L.data.uv_layers.remove(L.data.uv_layers[0])
        L.data.uv_layers.new(name='uv'); smart(L, 60); Perso.density(s, L, p['scale'])
    for o in bpy.context.scene.objects: o.select_set(False)
    for L in lo: L.select_set(True)
    bpy.context.view_layer.objects.active = lo[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.005, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); s.log(len(s.parts), 'pièces, allégé', sum(len(L.data.polygons) for L in lo))
    s.bake(ao); mt = enduire(s); G = [s.geo(p['lo'], np.ones((len(p['lo'].data.vertices), 1))) for p in s.parts]; P, Nn, U = [np.concatenate([g[k] for g in G]) for k in range(3)]; I, off = [], 0
    for g in G: I.append(g[4] + off); off += len(g[0])
    I = np.concatenate(I); P, Nn = repere(P, 0), repere(Nn, 1); P[:, 1] -= P[:, 1].min(); a, b = P.min(0), P.max(0); n = len(P); q = np.round((P - a) / (b - a) * 65535).astype('<u2'); uq = np.round(np.clip(U, 0, 1) * 65535).astype('<u2'); nq = np.round(Nn * 127).astype('i1'); raw = q.tobytes() + uq.tobytes() + nq.tobytes() + I.astype('<u2').tobytes(); json.dump(dict(n=n, i=len(I), lo=a.round(5).tolist(), hi=b.round(5).tolist(), g=[[0, len(I)]], top=round(float(b[1]), 3), j=[], fixe=1, met=mt, b=base64.b64encode(raw).decode()), open(f'{OUT}/{s.name}.json', 'w'), separators=(',', ':')); s.log('écrit', n, 'sommets', len(I) // 3, 'triangles', [os.path.getsize(f'{OUT}/{s.name}{k}') // 1024 for k in ('.json', '_c.webp', '_n.webp')], 'Ko', (b - a).round(3).tolist()); voir(s, f, vw)
def autour(c, d=.62, h=.22, A=(.45, -.6, 2.7)): c = np.array(c, float); return [(c + [np.sin(a) * d, -np.cos(a) * d, h], c) for a in A]
def peint(name, c, bois=(.30, .17, .08), rough=.42, ecl=.35, sale=.45, motif=None, seed=0, craq=0, scale=1):
    """peinture ancienne sur bois : éclats, crasse dans les creux, arêtes usées"""
    m = nt.M(name); q = c
    if motif: q = motif(m, c)
    q = m.mix(m.mul(m.step(m.noise(9 * scale + seed, 5), .35, .75), .30), q, (.10, .065, .04)); e = m.step(m.noise(26 * scale + seed, 6, .68), .62 - ecl * .22, .655 - ecl * .22); u = m.step(m.point(), .535, .60); k = m.math('MAXIMUM', e, m.mul(u, m.step(m.noise(60 * scale, 4), .35, .6))); w = m.mix(m.step(m.noise(150 * scale, 3, stretch=(1, 1, .1)), .35, .7), bois, tuple(x * .55 for x in bois)); q = m.mix(k, q, w); q = m.mix(m.mul(m.step(m.point(), .485, .42), sale), q, (.035, .024, .016))
    m.bump(m.math('SUBTRACT', 1, k), .5, .0007); m.bump(m.noise(130 * scale, 3), .10, .0006)
    if craq: m.bump(m.step(m.voro(240 * scale, feat='DISTANCE_TO_EDGE'), .0, .05), craq, .0004)
    return m.out(q, m.step(m.noise(30 * scale, 4), .3, .75, rough, min(1, rough + .32)))
# ------------------------------------------------------------------ aventure 1
def ours():
    s = vide('o_ours'); 
    def peluche(name, c=(.40, .235, .085), c2=(.20, .105, .038), use=(.33, .25, .15)):
        m = nt.M(name); k = m.step(m.noise(13, 5, .6), .32, .70); q = m.mix(k, c2, c); q = m.mix(m.mul(m.step(m.noise(300, 2), .4, .7), .5), q, tuple(min(1, x * 1.55) for x in c)); q = m.mix(m.mul(m.step(m.noise(6.5, 5, .62), .57, .70), .62), q, use); q = m.mix(m.mul(m.step(m.noise(9, 5), .55, .8), .45), q, (.075, .045, .025)); m.bump(m.noise(700, 2), .25, .0010); return m.out(q, .93)
    fur = peluche('mohair'); felt = nt.fabric('feutre', (.40, .29, .18), (.26, .18, .11), rough=.95, dirt=((.08, .05, .03), .5), weave=900); noir = nt.plain('fil noir', (.020, .015, .013), .55, .3, .3, 120)
    def patte(n, VF, t, k, nb, gonfle=.0022, **q): velu(s, n, VF, touffes(VF, nb, **q), fur, t, k, gonfle)
    tete = fondre([sphere((0, -.002, .240), (.066, .060, .060)), sphere((0, -.030, .262), (.046, .034, .036)), sphere((0, -.056, .222), (.0335, .034, .0275)), sphere((0, -.036, .216), (.045, .032, .032))] + [sphere((e * .055, .004, .291), (.027, .0125, .027), R=rz(e * .35)) for e in (-1, 1)], .0021, 9)
    k = tete[0]; # creux des oreilles
    for e in (-1, 1): c = np.array([e * .0545, -.0115, .2925]); d = np.linalg.norm((k - c) / [1, .8, 1], axis=1); k[:, 1] += np.clip(1 - d / .0165, 0, 1) ** 1.2 * .0085 * (k[:, 1] < .004)
    ey = [(-.0265, -.0560, .2535), (.0265, -.0560, .2535)]; near = lambda P, c, r: np.linalg.norm(P - np.array(c), axis=1) < r
    patte('tete', tete, 1500, 1.35, 14000, seed=1, w=.0006, sens=(0, .3, -.6), dehors=lambda P: ~(near(P, (0, -.090, .2275), .014) | near(P, ey[0], .0085) | near(P, ey[1], .0085)))
    corps = fondre([sphere((0, .004, .098), (.073, .062, .082)), sphere((0, .002, .150), (.052, .046, .048)), sphere((0, -.012, .080), (.062, .058, .058))], .0024, 10); patte('corps', corps, 760, 1, 13000, seed=2, L=(.006, .010), w=.0006)
    for e in (-1, 1):
        br = fondre([capsule((e * .064, .000, .160), (e * .096, -.018, .112), .0245, .0225), capsule((e * .096, -.018, .112), (e * .099, -.052, .078), .0225, .0205), sphere((e * .098, -.062, .072), (.0215, .024, .021))], .0021, 8); patte('bras', br, 460, 1, 6000, seed=3 + e)
        ja = fondre([capsule((e * .044, .004, .042), (e * .066, -.076, .036), .0385, .0315), capsule((e * .066, -.076, .036), (e * .072, -.112, .040), .0315, .028), sphere((e * .0725, -.121, .056), (.027, .020, .040))], .0024, 8); patte('jambe', ja, 560, 1, 6400, .0003, seed=7 + e, dehors=lambda P, e=e: ~((P[:, 1] < -.128) & (np.linalg.norm((P[:, [0, 2]] - [e * .0725, .056]) / [.022, .034], axis=1) < 1)))
        a = np.linspace(0, 2 * np.pi, 30, endpoint=False); g = lambda r: np.stack([e * .0725 + .0225 * r * np.cos(a), -.1395 - .0032 * (1 - r ** 2) + .010 * np.maximum(0, r * np.sin(a)) ** 2 * .2, .056 + .0345 * r * np.sin(a)], 1); R_ = [1.02, .97, .8, .55, .3, .02]; V = np.concatenate([g(r) + [0, .006 if r > 1 else 0, 0] for r in R_]); F = [[i * 30 + j, i * 30 + (j + 1) % 30, (i + 1) * 30 + (j + 1) % 30, (i + 1) * 30 + j] for i in range(5) for j in range(30)]; add(s, 'semelle', (V - [0, .0012, 0], [f[::-1] for f in F]), felt, 60, 1.1)
        for i in range(22): t = 2 * np.pi * i / 22; p = lambda r, y=-.1412: (e * .0725 + .0225 * r * np.cos(t), y, .056 + .0345 * r * np.sin(t)); add(s, 'point', fil([p(.86), p(.95, -.1425), p(1.06, -.139)], .0007, 5), noir, 8, .6, 0)
    # yeux : un de verre, l'autre remplacé par un bouton
    oe = nt.M('verre ambre'); X = oe.xyz(); d = oe.math('SQRT', oe.add(oe.mul(oe.math('SUBTRACT', X[0], ey[0][0]), oe.math('SUBTRACT', X[0], ey[0][0])), oe.mul(oe.math('SUBTRACT', X[2], ey[0][2]), oe.math('SUBTRACT', X[2], ey[0][2])))); q = oe.mix(oe.step(d, .0036, .0041), (.006, .005, .005), (.42, .17, .025)); q = oe.mix(oe.step(d, .0058, .0072), q, (.05, .02, .008)); oe.out(q, .06); add(s, 'oeil', sphere((ey[0][0], ey[0][1] - .0005, ey[0][2]), (.0076, .0046, .0076), (20, 12)), oe.m, 90, 2.4, 0)
    B0 = np.array(ey[1]) + [0, -.0035, 0]; bt = nt.plain('bouton', (.055, .030, .022), .28, .4, .1, 60); V, F = tour([(.001, -.0010), (.0072, -.0010), (.0092, .0002), (.0094, .0012), (.0082, .0020), (.0066, .0014), (.0050, .0009), (.001, .0009)], 26); add(s, 'bouton', pose((V, F), rx(np.pi / 2 - .12), B0), bt, 120, 2.2, 1)
    for a, b in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))): add(s, 'croix', fil([B0 + [a[0] * .0020, -.0004, a[1] * .0020], B0 + [0, -.0022, 0], B0 + [b[0] * .0020, -.0004, b[1] * .0020]], .0007, 5), nt.plain('fil rouge', (.30, .03, .02), .7), 14, 1.4, 0)
    # truffe brodée, bouche en fil
    for i in range(11): x = (i - 5) * .0019; h = .0088 * (1 - (abs(i - 5) / 5.6) ** 2.2); y = -.0895 + .010 * (abs(x) / .012) ** 2; add(s, 'truffe', fil([(x, y + .0015, .2375 - (abs(i - 5) / 5) ** 2 * .001), (x, y - .0012, .2335 - h * .2), (x * .9, y - .0002, .2320 - h)], .00135, 6), noir, 16, 1.4, 0)
    Tt = surf(s, *tete); Y = lambda x, z: hit(Tt, (x, -.3, z), (0, 1, 0))[0][1]
    for P in ([(0, .2235), (0, .219), (0, .214), (0, .2095)], [(0, .2095), (-.006, .2058), (-.0125, .2055), (-.0185, .2085)], [(0, .2095), (.006, .2058), (.0125, .2055), (.0185, .2085)]): add(s, 'bouche', fil(cloth_sm([(x, Y(x, z) - .0034, z) for x, z in P], 12), .0013, 6), noir, 40, 1.3, 0)
    # ruban fané, noeud de travers ; pièce cousue sur le ventre
    rub = nt.fabric('ruban', (.27, .035, .035), (.14, .018, .020), rough=.62, wear=.5, dirt=((.05, .025, .02), .5), folds=.5, weave=1300); ring = []
    for a in np.linspace(0, 2 * np.pi, 34, endpoint=False):
        z = .1825 + .006 * np.sin(a); d = np.array([np.cos(a), np.sin(a), 0]); r = max(np.linalg.norm((hit(q_, d * .3 + [0, -.004, z], -d)[0] - [0, -.004, z])) for q_ in (Tt, surf(s, *corps)) if hit(q_, d * .3 + [0, -.004, z], -d)[0] is not None); ring.append(tuple(d * (r + .0035) + [0, -.004, z]))
    V, F = [], []
    for i, p in enumerate(ring): o = norm(np.array([p[0], p[1] + .004, 0])); V += [np.array(p) + o * (.0015 + .002 * abs(np.sin(i * 1.7))) + [0, 0, dz] for dz in (-.0075, -.0025, .0025, .0075)]
    F = [[i * 4 + j, ((i + 1) % 34) * 4 + j, ((i + 1) % 34) * 4 + j + 1, i * 4 + j + 1] for i in range(34) for j in range(3)]; add(s, 'ruban', (np.array(V), F), rub, 260, 1, 1, solid=.0012); c = np.array([.006, ring[25][1] - .002, .174])
    for e in (-1, 1):
        V = []; 
        for i in range(13): t = i / 12; x = e * (.004 + .034 * np.sin(np.pi * t) ** .75 * (1 if t < .5 else .96)); z = .011 * np.sin(2 * np.pi * t) * np.sin(np.pi * t) ** .4; w = .004 + .0085 * np.sin(np.pi * t) ** .8; V += [c + rz(-.0) @ np.array([x, -.003 - .008 * np.sin(np.pi * t) + j * .0, z * .9 + (j - 1.5) / 1.5 * w * .9]) + [0, .0025 * np.sin(j * 2 + t * 6), -.006 * abs(x) / .034] for j in range(4)]
        add(s, 'noeud', (np.array(V), [[i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1] for i in range(12) for j in range(3)]), rub, 150, 1, 1, solid=.0012)
        V = []; 
        for i in range(9): t = i / 8; V += [c + [e * (.003 + .018 * t) + (j - 1) * .0065 * (1 + .3 * t), -.004 - .006 * np.sin(t * 3) - .004 * t, -.004 - .046 * t + (.006 * abs(j - 1) if i == 8 else 0)] for j in range(3)]
        add(s, 'pan', (np.array(V), [[i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1] for i in range(8) for j in range(2)]), rub, 90, 1, 1, solid=.0011)
    add(s, 'coeur', sphere(c + [0, -.007, 0], (.0072, .0055, .0082), (14, 9)), rub, 70, 1.2, 0)
    T = surf(s, *corps); pc = nt.fabric('piece', (.10, .125, .165), (.055, .07, .10), rough=.9, weave=520, folds=.2, wear=.5); V = []; n = 9
    for i in range(n):
        for j in range(n): x, z = .030 + (i / (n - 1) - .5) * .040 + .002 * np.sin(j * 1.9), .088 + (j / (n - 1) - .5) * .038 + .002 * np.sin(i * 2.3); p, nn = hit(T, (x, -.3, z), (0, 1, 0)); V.append(p + [0, -.0075, 0])
    add(s, 'piece', (np.array(V), [[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(n - 1) for j in range(n - 1)]), pc, 110, 1.2, 1, solid=.002); G = np.array(V).reshape(n, n, 3); E = [G[i, 0] for i in range(n)] + [G[-1, j] for j in range(1, n)] + [G[i, -1] for i in range(n - 2, -1, -1)] + [G[0, j] for j in range(n - 2, 0, -1)]; mid = G[4, 4]
    for i, p in enumerate(E): d = norm(p - mid); add(s, 'suture', fil([p - d * .003 + [0, -.0006, 0], p + [0, -.0022, 0], p + d * .0035 + [0, .003, 0]], .0006, 5), nt.plain('gros fil', (.42, .36, .26), .8) if i == 0 else s.parts[-1]['o'].data.materials[0], 8, .7, 0)
    finir(s, autour((0, -.02, .155), .66, .13, (.35, -.75, 2.6)) + [((.10, -.36, .27), (0, -.03, .235))])
def bande(m, chemin, z0, z1, c=None):
    """image enroulée autour de l'axe z"""
    X = m.xyz(c); u = m.add(m.math('DIVIDE', m.math('ARCTAN2', X[1], X[0]), 2 * np.pi), .5); v = m.math('DIVIDE', m.math('SUBTRACT', X[2], z0), z1 - z0); k = m.n('CombineXYZ'); m.L.new(u, k.inputs[0]); m.L.new(v, k.inputs[1]); t = m.n('TexImage', extension='EXTEND'); t.image = bl.img(chemin); m.L.new(k.outputs[0], t.inputs[0]); return t.outputs[0]
def coque(n=46, k=22):
    U = [0, .06, .18, .38, .6, .8, .93, 1]; b = [.021, .0275, .0355, .0410, .0385, .0250, .0100, .0012]; d = [.017, .026, .036, .042, .041, .034, .021, .004]; h = [.0125, .0085, .0035, 0, .002, .0095, .0195, .028]; from scipy.interpolate import PchipInterpolator as I; fb, fd, fh = I(U, b), I(U, d), I(U, h); L = .30; V, F, bord = [], [], []
    for i in range(n):
        u = i / (n - 1); x = (u - .47) * L
        for j in range(k + 1): t = (j / k - .5) * np.pi; ct, st = np.cos(t), np.sin(t); V.append([x - (.012 * ct ** 2 if u > .9 else 0), fb(u) * np.sign(st) * abs(st) ** .78, .062 + fh(u) - (fd(u) + fh(u)) * ct ** .85])
        bord.append((x, float(fb(u)), .062 + float(fh(u))))
    w = k + 1; F = [[i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j] for i in range(n - 1) for j in range(k)]; F += [[j for j in range(w)][::-1]]; return np.array(V), F, bord
def bateau():
    s = vide('o_bateau'); V, F, bd = coque(); W = lambda z: 0; fond, haut, blanc = (.23, .035, .025), (.032, .062, .115), (.50, .45, .35)
    def mot(m, c): X = m.xyz(); q = m.mix(m.step(X[2], .0445, .0452), fond, blanc); return m.mix(m.step(X[2], .0485, .0492), q, haut)
    add(s, 'coque', (V, F), peint('coque', haut, motif=mot, ecl=.55, rough=.36, bois=(.34, .20, .10)), 620, 1.1, 1); bois = nt.wood('pont', (.36, .22, .11), (.16, .085, .040), .5, scale=30)
    n = len(bd); D = []; 
    for x, y, z in bd: D += [[x, -y * .97, z - .0035], [x, 0, z - .0022], [x, y * .97, z - .0035]]
    m = nt.M('pont'); X = m.xyz(); g = m.noise(120, 5, .6, stretch=(.06, 1, 1)); q = m.mix(m.step(g, .3, .7), (.19, .105, .05), (.40, .26, .14)); f = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.mul(X[1], 145)), .5)); q = m.mix(m.step(f, .44, .47), q, (.03, .018, .010)); m.bump(m.step(f, .47, .43), .5, .0006); add(s, 'pont', (np.array(D), [[i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1] for i in range(n - 1) for j in range(2)]), m.out(q, .55), 120, 1, 0); s.parts[-1]['plat'] = 1
    for e in (-1, 1): add(s, 'liston', fil([(x, e * y, z + .0006) for x, y, z in bd], .0021, 6), bois, 150, .8, 0)
    fer = metal('laiton', (.52, .36, .14), .34, (.10, .07, .035), .8); V, F = boite(.120, .0050, .032, .0018, 2); V[:, 0] += .004 - (V[:, 2] / .032 - 1) * -.018 * 1; V[:, 2] += -.004 + .0; k = V[:, 2] < .012; V[k, 0] *= .80; add(s, 'quille', (V + [0, 0, .001], F), peint('quille', fond, ecl=.5), 60, .8, 0)
    V, F = boite(.019, .0032, .040, .0012, 2, (-.1455, 0, .027)); V[:, 0] += (.056 - V[:, 2]) * .22; add(s, 'safran', (V, F), bois, 40, .8, 0); add(s, 'barre', fil([(-.150, 0, .062), (-.146, 0, .0785), (-.122, .004, .0815)], .0014, 6), bois, 24, .8, 0); V, F = boite(.050, .026, .010, .0025, 2, (-.030, 0, .060)); add(s, 'rouf', (V, F), bois, 60, .9, 0); V, F = boite(.054, .030, .0020, .0008, 1, (-.030, 0, .0702)); add(s, 'rouf2', (V, F), peint('toit', blanc, ecl=.5), 36, .8, 0)
    mx = .030; mat = nt.wood('mat', (.42, .27, .13), (.20, .11, .05), .45, scale=60)
    def esp(a, b, r0, r1, name='espar', t=70): V, F = tour([(r0, 0), (r0, .001), (r1, .999), (r1 * .6, 1)], 10); a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); V[:, 2] *= L; add(s, name, (V @ vers(norm(b - a)).T + a, F), mat, t, .7, 0)
    esp((mx, 0, .055), (mx - .004, 0, .385), .0038, .0021, 'mat', 110); esp((mx - .004, 0, .098), (mx - .150, .012, .102), .0026, .0017); esp((.135, 0, .088), (.186, 0, .103), .0024, .0014)
    def voile(P, creux, nu, nv, nom, cote=1):
        A, B, C = [np.array(p, float) for p in P]; V = [] # A : pied du mât, B : bout de la bôme, C : tête
        for i in range(nv + 1):
            v = i / nv
            for j in range(nu + 1): u = j / nu; p = A + (B - A) * u * (1 - v) + (C - A) * v; b = creux * np.sin(np.pi * min(1, u * 1.05)) ** .8 * np.sin(np.pi * min(1, v * .9 + .06)) * (1 - v * .4); V.append(p + [-.006 * np.sin(np.pi * v) * u * 0, cote * b + .0016 * np.sin(u * 19 + v * 7) * (1 - v) + .0012 * np.sin(v * 31 + u * 5), -.006 * np.sin(np.pi * u) * (1 - v) ** 3])
        return np.array(V), [[i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j] for i in range(nv) for j in range(nu)]
    def toile(nom, larg, dz, piece=None):
        m = nt.M(nom); X = m.xyz(); k = m.step(m.noise(9, 6, .62), .34, .74); q = m.mix(k, (.40, .30, .185), (.64, .54, .385)); q = m.mix(m.mul(m.step(m.noise(17, 5, .7), .56, .72), .55), q, (.24, .15, .075)); f = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('DIVIDE', m.add(X[2], dz), larg)), .5)); e = m.step(f, .455, .47); e2 = m.step(m.math('ABSOLUTE', m.math('SUBTRACT', f, .43)), .012, .004); q = m.mix(m.mul(e, .45), q, (.16, .10, .055)); q = m.mix(m.mul(e2, .55), q, (.12, .075, .045))
        if piece: d = m.math('MAXIMUM', m.math('ABSOLUTE', m.math('SUBTRACT', X[0], piece[0])), m.math('ABSOLUTE', m.math('SUBTRACT', X[2], piece[1]))); q = m.mix(m.step(d, piece[2], piece[2] - .0006), q, (.22, .085, .055)); q = m.mix(m.mul(m.step(m.math('ABSOLUTE', m.math('SUBTRACT', d, piece[2] - .0022)), .0009, .0003), .9), q, (.62, .54, .40)); m.bump(m.step(d, piece[2], piece[2] - .001), .6, .0009)
        m.bump(m.noise(900, 2), .15, .0005); m.bump(e, .5, .0007); m.bump(m.noise(22, 3, dist=1.5), .5, .004); return m.out(q, .9)
    add(s, 'grandvoile', voile([(mx - .0055, 0, .106), (mx - .142, .011, .109), (mx - .0065, 0, .366)], .024, 14, 22, 'gv'), toile('gv', .046, .012, (-.030, .178, .0135)), 420, 1.0, 0, solid=.0009)
    add(s, 'foc', voile([(.180, 0, .108), (mx + .010, .006, .112), (mx + .0015, 0, .318)], .020, 10, 18, 'foc', 1), toile('foc', .046, .030), 260, 1.0, 0, solid=.0009)
    cor = nt.fabric('cordage', (.34, .24, .13), (.20, .13, .07), weave=1500)
    for P in ([(.186, 0, .104), (mx + .0005, 0, .322)], [(-.140, 0, .074), (mx - .004, 0, .384)], [(.186, 0, .104), (.150, 0, .078)], [(mx - .006, .038, .066), (mx - .0035, .001, .318)], [(mx - .006, -.038, .066), (mx - .0035, -.001, .318)], [(-.112, .010, .101), (-.108, .004, .068)]): add(s, 'corde', fil([np.array(P[0]) + (np.array(P[1]) - P[0]) * t + [0, 0, -.0025 * np.sin(np.pi * t)] for t in np.linspace(0, 1, 5)], .00062, 5), cor, 24, .5, 0)
    fl = nt.fabric('fanion', (.30, .035, .030), rough=.8, folds=.4); V = [[mx - .004 - .030 * u, .003 * np.sin(u * 7), .383 - .0085 * (1 - u) * 0 + (j - .5) * .013 * (1 - u) + .002 * np.sin(u * 5)] for u in np.linspace(0, 1, 9) for j in (0, 1)]; add(s, 'fanion', (np.array(V), [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(8)]), fl, 30, .8, 0, solid=.0006)
    # berceau : deux planches échancrées et une traverse
    for x in (-.058, .066):
        P = [(-.036, 0), (.036, 0), (.040, .040)] + [(.040 * np.cos(a), .046 - .030 * np.sin(a) ** .8) for a in np.linspace(.12, np.pi - .12, 15)] + [(-.040, .040)]; n = len(P); V = [[x + e * .0036, y, z] for e in (-1, 1) for y, z in P]; F = [list(range(n))[::-1], [n + i for i in range(n)]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]; add(s, 'berceau', (np.array(V), F), mat, 90, .8, 0)
    for y in (-.028, .028): V, F = boite(.150, .008, .007, .001, 1, (.004, y, .001)); add(s, 'traverse', (V, F), mat, 20, .7, 0)
    fr = lambda V, d=0: face(V @ rz(-.42).T, d)
    vw = [((.10, -.80, .30), (0, 0, .19)), ((-.62, -.50, .26), (0, 0, .19)), ((.5, .62, .4), (0, 0, .19)), ((.22, -.34, .20), (.0, 0, .08))]
    finir(s, vw, .85, fr)
def toupie():
    s = vide('o_toupie'); W, H = 2048, 1024; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); R_, C_, B_, G_, N_ = (150, 30, 24), (216, 190, 140), (28, 56, 92), (190, 138, 46), (26, 20, 18); z = lambda h: H - int((h - .010) / (.136 - .010) * H); rect = lambda a, b, c: d.rectangle((0, z(b), W, z(a)), fill=c)
    rect(.010, .136, C_); n = 24
    for i in range(n): d.rectangle((i * W / n, z(.136), (i + .5) * W / n, z(.1045)), fill=R_)
    for i in range(16): d.polygon([(i * W / 16, z(.022)), ((i + .5) * W / 16, z(.064)), ((i + 1) * W / 16, z(.022))], fill=B_)
    rect(.064, .0665, G_); rect(.0665, .069, N_); rect(.069, .0805, R_); rect(.0805, .0820, G_); rect(.0820, .1010, B_); rect(.1010, .1025, G_); rect(.1025, .1045, N_); rect(.128, .130, G_)
    def etoile(x, y, r, a0=0, c=G_, sx=1): d.polygon([(x + sx * (r if k % 2 == 0 else r * .42) * np.sin(a0 + k * np.pi / 5), y - (r if k % 2 == 0 else r * .42) * np.cos(a0 + k * np.pi / 5)) for k in range(10)], fill=c)
    for i in range(18): etoile((i + .5) * W / 18, (z(.0820) + z(.1010)) / 2, 58, .0, G_, .80)
    for i in range(40): x = (i + .5) * W / 40; y = (z(.069) + z(.0805)) / 2; d.ellipse((x - 11, y - 15, x + 11, y + 15), fill=C_)
    f = TMP + '_toupie.png'; im.filter(ImageFilter.GaussianBlur(1.2)).save(f); prof = [(.001, .0005), (.0042, .003), (.0055, .010), (.010, .016), (.0145, .021), (.040, .0385), (.066, .0565), (.0855, .0700), (.0925, .0770), (.0945, .0825), (.0930, .0880), (.0870, .0945), (.074, .1025), (.056, .1125), (.036, .1215), (.021, .1270), (.0165, .1300), (.0150, .1340), (.0148, .1360), (.0100, .1365)]
    m = nt.M('fer peint'); q = bande(m, f, .010, .136); q = m.mix(m.mul(m.step(m.noise(8, 5), .35, .75), .35), q, (.09, .055, .03)); ra = m.step(m.noise(210, 4, .5, stretch=(1, 1, .05)), .66, .70); e = m.step(m.noise(28, 6, .7), .60, .63); u = m.step(m.point(), .53, .57); k = m.math('MAXIMUM', m.math('MAXIMUM', e, m.mul(ra, .8)), m.mul(u, m.step(m.noise(50, 4), .35, .6))); ro = m.mix(m.step(m.noise(60, 5, .7), .40, .62), (.17, .155, .14), (.135, .045, .014)); q = m.mix(k, q, ro); q = m.mix(m.mul(m.step(m.point(), .485, .43), .8), q, (.03, .02, .014)); m.bump(m.math('SUBTRACT', 1, k), .4, .0005); m.bump(m.noise(70, 4), .15, .0012); mt = m.out(q, m.step(m.noise(20, 4), .3, .75, .22, .55))
    add(s, 'corps', tour(prof, 64), mt, 760, 1.15, 1); add(s, 'poignee', tour([(.0100, .1345), (.0108, .140), (.0088, .1455), (.0080, .1540), (.0105, .1640), (.0165, .1735), (.0190, .1815), (.0175, .1890), (.0110, .1945), (.001, .1960)], 32), peint('manche', (.24, .035, .025), ecl=.75, rough=.35), 260, 1.2, 1); add(s, 'joint', fil([(.0930 * np.cos(a), .0930 * np.sin(a), .0826) for a in np.linspace(0, 2 * np.pi, 44, endpoint=False)], .0021, 7, True), metal('sertissage', (.42, .33, .20), .35, (.11, .05, .02), .8), 220, .8, 0)
    t = np.arctan2(.0700, .0855) - .012; T = rz(.55) @ rx(-t); fr = lambda V, d=0: face(V @ rx(t).T @ rz(.55).T, d) - (0 if d else np.array([0, 0, 0])); vw = autour((0, 0, .09), .55, .22, (.3, 2.2)) + autour((0, 0, .09), .5, -.12, (.2,)) + autour((0, 0, .10), .4, .34, (.2,))
    finir(s, vw, .8, fr)
def soldat():
    s = vide('o_soldat'); ro, bl_, nr, or_, bc, ve = (.31, .032, .024), (.030, .045, .105), (.016, .014, .014), (.52, .34, .09), (.55, .50, .41), (.060, .105, .045); P = lambda n, c, **k: peint(n, c, **{'ecl': .45, 'rough': .36, **k}); mr, mb, mn, mo, mw = P('rouge', ro), P('bleu', bl_), P('noir', nr), P('or', or_, rough=.30, ecl=.2), P('blanc', bc, ecl=.05)
    add(s, 'socle', tour([(.001, 0), (.0370, 0), (.0385, .0015), (.0385, .0085), (.0360, .0110), (.001, .0112)], 40), P('vert', ve, ecl=.7), 130, .9, 1)
    for e in (-1, 1):
        x = e * .0140; add(s, 'jambe', pose(tour([(.0110, .034), (.0122, .036), (.0112, .060), (.0120, .085), (.0132, .112), (.001, .114)], 22), None, (x, 0, 0)), mb, 120, 1, 1); add(s, 'botte', pose(fondre([capsule((0, 0, .020), (0, 0, .032), .0125, .0128, 20, 6), sphere((0, -.010, .0185), (.0108, .0165, .0078)), sphere((0, .002, .0175), (.0118, .0125, .0070))], .0012, 6), None, (x, 0, 0)), mn, 170, 1, 0); add(s, 'galon', fil([(x + e * .0119, 0, .037), (x + e * .0116, 0, .060), (x + e * .0124, 0, .085), (x + e * .0136, 0, .106)], .0012, 5), mr, 24, .7, 0)
    hab = tour([(.001, .099), (.0325, .099), (.0360, .1015), (.0345, .112), (.0300, .128), (.0275, .143), (.0278, .152), (.0310, .170), (.0335, .184), (.0325, .1935), (.0255, .2015), (.0130, .2050), (.001, .2055)], 44); hab[0][:, 1] *= .80; add(s, 'habit', hab, mr, 420, 1.15, 1); T = surf(s, *hab); C = lambda x, z, k=0.0: hit(T, (x, -.3, z), (0, 1, 0))[0] + np.array([0, -k, 0]); Cb = lambda x, z, k=0.: hit(T, (x, .3, z), (0, -1, 0))[0] + np.array([0, k, 0])
    def ruban(pts, w, m, nom, ep=.0016, t=70):
        V = []; pts = np.array(pts)
        for i, p in enumerate(pts): d = norm(pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]); n = norm(np.array([p[0], p[1] * 1.5, 0])); u = np.cross(d, n); V += [p - u * w + n * 0, p + u * w]
        add(s, nom, (np.array(V), [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(len(pts) - 1)]), m, t, 1, 0, solid=ep)
    for e in (-1, 1): ruban([C(e * x, z, .0012) for x, z in zip(np.linspace(.0225, -.0245, 12), np.linspace(.1990, .1490, 12))], .0034, mw, 'baudrier'); ruban([Cb(e * x, z, .0012) for x, z in zip(np.linspace(.0225, -.0245, 12), np.linspace(.1990, .1490, 12))], .0034, mw, 'baudrier')
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False); V = np.concatenate([np.stack([.0291 * np.cos(a), .0236 * np.sin(a), 0 * a + z], 1) for z in (.1430, .1490)]); add(s, 'ceinture', (V, [[i, (i + 1) % 40, 40 + (i + 1) % 40, 40 + i] for i in range(40)]), mw, 120, .9, 0, solid=.0014); V, F = boite(.0105, .0030, .0085, .0010, 2); add(s, 'boucle', (V + C(0, .1418, .0012) + [0, 0, 0], F), mo, 40, 1.3, 0); add(s, 'plaque', sphere(C(0, .1745, .0022), (.0042, .0018, .0050), (16, 10)), mo, 50, 1.3, 0)
    for z in (.1995, .1890, .1600, .1545): add(s, 'bouton', sphere(C(0, z, .0004), (.0019, .0013, .0019), (12, 8)), mo, 24, 1.1, 0)
    for z in (.120, .107): add(s, 'bouton', sphere(C(0, z, .0004), (.0019, .0013, .0019), (12, 8)), mo, 24, 1.1, 0)
    add(s, 'col', tour([(.0135, .2015), (.0150, .2030), (.0148, .2095), (.0130, .2110)], 26), mb, 80, 1, 1); ruban([(.0151 * np.cos(q), .0151 * np.sin(q), .2095) for q in np.linspace(0, 2 * np.pi, 27)], .0008, mo, 'filet', .0006, 50)
    # bras gauche le long du corps, bras droit plié sur le fusil
    for e, Q in ((1, [(.0345, .001, .1890), (.0415, .002, .172), (.0430, .000, .152), (.0405, -.004, .1330)]), (-1, [(-.0345, .001, .1890), (-.0435, .004, .172), (-.0440, -.002, .1535), (-.0400, -.0205, .1500), (-.0365, -.0300, .1545)])):
        Q = cloth_sm(Q, 16); add(s, 'bras', coller(coller(fil(Q, .0092, 18), sphere(Q[0], .0095, (18, 10))), sphere(Q[-1], .0088, (18, 8))), mr, 190, 1, 0); d = norm(Q[-1] - Q[-2]); add(s, 'parement', fil([Q[-1] - d * .0085, Q[-1] - d * .0010], .0106, 18), mb, 60, 1, 0); add(s, 'gant', sphere(Q[-1] + d * .0055, (.0074, .0078, .0088), (18, 12)), mw, 90, 1, 0)
        c = np.array([e * .0318, .001, .2006]); add(s, 'epaulette', sphere(c, (.0118, .0118, .0030), (20, 8), ry(e * .42)), mo, 80, 1, 0)
        for t in np.linspace(-1.5, 1.5, 11): p = c + ry(e * .42) @ np.array([e * .0108 * np.cos(t), .0108 * np.sin(t), -.0004]); add(s, 'frange', fil([p, p + [e * .0010, 0, -.0050]], .00125, 5), mo, 8, .7, 0)
    # fusil
    bo = nt.wood('crosse', (.20, .095, .042), (.075, .034, .017), .38, scale=40); ac = metal('acier', (.20, .195, .19), .32, (.10, .05, .025), .7); g0, g1 = np.array([-.0355, -.0385, .1130]), np.array([-.0385, -.0290, .2850]); u = norm(g1 - g0); Rg = vers(u); V, F = boite(.0058, .0100, .118, .0022, 2); V[:, 1] += np.clip(.030 - V[:, 2], 0, 1) * .22; V[:, 1] *= np.where(V[:, 2] < .03, 1.25, .75); add(s, 'crosse', (V @ Rg.T + g0, F), bo, 90, 1, 0); add(s, 'canon', fil([g0 + Rg @ np.array([0, -.0035, z]) for z in (.030, .10, .176)], .0021, 9), ac, 44, .9, 0); V, F = tour([(.0012, 0), (.0015, .002), (.0011, .022), (.0002, .030)], 6); add(s, 'baionnette', (V @ Rg.T + g0 + Rg @ np.array([0, -.0035, .174]), F), ac, 30, .9, 0)
    for z in (.052, .096): add(s, 'bague', fil([g0 + Rg @ np.array([.0040 * np.cos(q), -.0008 + .0056 * np.sin(q), z]) for q in np.linspace(0, 2 * np.pi, 16, endpoint=False)], .0008, 5, True), mo, 40, .7, 0)
    # visage peint
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); K = (22, 14, 12, 255)
    for e in (-1, 1): x = 256 + e * 78; d.ellipse((x - 27, 176, x + 27, 232), fill=(226, 214, 192, 255)); d.ellipse((x - 15, 182, x + 15, 228), fill=(28, 40, 66, 255)); d.ellipse((x - 9, 192, x + 2, 204), fill=(232, 228, 216, 255)); d.arc((x - 42, 134, x + 42, 206), 200, 340, fill=K, width=13); d.ellipse((256 + e * 120 - 42, 262, 256 + e * 120 + 42, 332), fill=(178, 62, 46, 120))
    d.polygon([(256, 308), (214, 300), (160, 314), (118, 292), (132, 334), (190, 346), (256, 330), (322, 346), (380, 334), (394, 292), (352, 314), (298, 300)], fill=K); d.ellipse((228, 350, 284, 374), fill=(150, 34, 28, 255)); fi = TMP + '_soldat.png'; im.filter(ImageFilter.GaussianBlur(1.6)).save(fi); zc = .2255
    def mv(m, c): i, a = m.front(fi, -.0185, .0185, zc - .0185, zc + .0185); return m.mix(a, c, i)
    te = fondre([sphere((0, 0, zc), (.0182, .0180, .0205), (40, 24)), sphere((0, -.0178, zc - .0015), (.0030, .0038, .0040), (14, 10))], .0010, 3); add(s, 'visage', te, P('chair', (.50, .27, .165), motif=mv, ecl=.22, sale=.3), 420, 2.2, 0)
    bn = coller(sphere((0, .001, .268), (.0275, .0265, .0365), (30, 20)), sphere((0, -.004, .246), (.0235, .0215, .0140), (24, 12))); m = nt.M('ourson'); q = m.mix(m.step(m.noise(40, 4), .35, .7), (.010, .009, .010), (.045, .036, .032)); bn = fondre([bn], .0014, 6); velu(s, 'ourson', bn, touffes(bn, 7000, L=(.0035, .0065), w=.00045, seed=4, sens=(0, 0, -1), couche=.8), m.out(q, .72), 340, 1, .0014, .005); add(s, 'jugulaire', fil(cloth_sm([(-.0205, -.004, .238), (-.0180, -.0095, .218), (-.0100, -.0150, .2085), (0, -.0168, .2055), (.0100, -.0150, .2085), (.0180, -.0095, .218), (.0205, -.004, .238)], 26), .0011, 6), mo, 90, .8, 0)
    pl = sphere((.0275, -.002, .278), (.0052, .0052, .0200), (16, 12)); velu(s, 'plumet', pl, touffes(pl, 1300, L=(.003, .006), w=.0004, seed=9, sens=(0, 0, 1), couche=.7), nt.plain('plumet', (.33, .03, .022), .8), 80, 1, .0012, .005)
    finir(s, autour((0, 0, .155), .72, .10, (.25, -.7, 2.9)) + [((.06, -.30, .25), (0, 0, .225))], .8)
# ------------------------------------------------------------------ aventure 2
def cuir(name, c, rough=.42, use=.6, sale=.5, grain=520):
    m = nt.M(name); q = m.mix(m.step(m.noise(11, 6, .6), .34, .72), tuple(x * .48 for x in c), c); q = m.mix(m.mul(m.step(m.noise(48, 5, .7), .56, .72), .35), q, tuple(min(1, x * 1.7 + .03) for x in c)); q = m.mix(m.mul(m.step(m.point(), .525, .575), use), q, tuple(min(1, x * 1.9 + .07) for x in c)); q = m.mix(m.mul(m.step(m.point(), .485, .43), sale), q, tuple(x * .16 for x in c)); ra = m.step(m.noise(90, 5, .6, dist=2.2), .685, .70); q = m.mix(m.mul(ra, .5), q, tuple(min(1, x * 2.0 + .05) for x in c)); m.bump(m.voro(grain), .22, .0005); m.bump(m.noise(26, 5), .30, .0016); return m.out(q, m.step(m.noise(24, 4), .3, .72, rough, min(1, rough + .34)))
def couture(s, P, m, pas=.0052, l=.0034, r=.00062, k=.6):
    """points de couture le long d'une ligne, posés sur la surface"""
    P = np.array(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); at = lambda d: np.array([np.interp(d, L, P[:, i]) for i in range(3)]); d = 0; VF = None
    while d + l < L[-1]: t = fil([at(d), at(d + l * .5), at(d + l)], r, 5); VF = t if VF is None else coller(VF, t); d += pas
    add(s, 'couture', VF, m, max(6, len(VF[1]) // 3), k, 0); s.parts[-1]['plat'] = 1
def rrect(w, d, r, n=7): # contour à coins ronds
    return [(sx * (w / 2 - r) + r * np.cos(a0 + t), sy * (d / 2 - r) + r * np.sin(a0 + t)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 1.5 * np.pi)) for t in np.linspace(0, np.pi / 2, n)]
def coin_cuir(k, S, lo, hi, r, ep, axe, n=16, m=44):
    """coin de cuir : calotte plaquée sur les trois faces du bagage, bord net"""
    k, S, lo, hi = [np.array(v, float) for v in (k, S, lo, hi)]; a = norm(np.array(axe, float)); e1 = norm(np.cross(a, [.3, 1, .2])); e2 = np.cross(a, e1); P = lambda t, f: k + S * (np.cos(t) * a + np.sin(t) * (np.cos(f) * e1 + np.sin(f) * e2)); C = lambda p: np.clip(p, lo + r, hi - r); D = lambda p: np.linalg.norm(p - C(p)) - r; V = []; G = []
    for f in np.linspace(0, 2 * np.pi, m, endpoint=False):
        T = np.linspace(0, np.pi, 90); j = next(i for i, t in enumerate(T) if D(P(t, f)) < ep); a_, b_ = T[j - 1], T[j]
        for _ in range(20): c = (a_ + b_) / 2; a_, b_ = (c, b_) if D(P(c, f)) >= ep else (a_, c)
        G.append(a_)
    def su(p, e): c = C(p); d = p - c; return c + d / max(1e-9, np.linalg.norm(d)) * (r + e)
    F_ = np.linspace(0, 2 * np.pi, m, endpoint=False); V = [su(P(0, 0), ep)]
    for i in range(1, n + 1): V += [su(P(t * (i / n) ** .9, f), ep) for t, f in zip(G, F_)]
    V += [su(P(t, f), -.0006) for t, f in zip(G, F_)]; F = [[0, 1 + j, 1 + (j + 1) % m] for j in range(m)] + [[1 + i * m + j, 1 + (i + 1) * m + j, 1 + (i + 1) * m + (j + 1) % m, 1 + i * m + (j + 1) % m] for i in range(n) for j in range(m)]; return np.array(V), F
def valise():
    s = vide('o_valise'); w, d, h = .36, .125, .245; c = (.215, .098, .040); ct = cuir('cuir', c); cf = cuir('cuir sombre', (.095, .040, .018), .36); la = metal('laiton', (.50, .345, .13), .28, (.09, .06, .03), .75); fi = nt.fabric('gros fil', (.42, .33, .20), weave=1500)
    for y0, y1, n in ((-.0625, .012, 'cuve'), (.0145, .0625, 'couvercle')):
        V, F = boite(w, y1 - y0, h, .013, 5, (0, (y0 + y1) / 2, .006)); X, Z = V[:, 0] / (w / 2), (V[:, 2] - .006 - h / 2) / (h / 2); b = np.clip(1 - np.abs(X) ** 4, 0, 1) * np.clip(1 - np.abs(Z) ** 4, 0, 1); V[:, 1] += np.where(V[:, 1] > (y0 + y1) / 2, 1, -1) * 0; add(s, n, (V, F), ct, 150, 1, 1)
    add(s, 'joint', boite(w - .005, .0045, h - .005, .0015, 1, (0, .01325, .0085)), cf, 40, .7, 0)
    for y in (-.0625, .0625):
        e = -1 if y < 0 else 1; q = .013; R = [(x * (w / 2 - q + (q if abs(np.cos(a)) > .99 else 0) * 0) , 0) for x, a in ()]; P = [];
        for cx, cz, a0 in ((w / 2 - .020, h - .020 + .006, 0), (-w / 2 + .020, h - .020 + .006, np.pi / 2), (-w / 2 + .020, .026, np.pi), (w / 2 - .020, .026, 1.5 * np.pi)): P += [(cx + .0085 * np.cos(a0 + t), y + e * .0006, cz + .0085 * np.sin(a0 + t)) for t in np.linspace(0, np.pi / 2, 6)]
        couture(s, P + [P[0]], fi)
    # coins renforcés, cousus et cloutés
    for sx in (-1, 1):
        for sz in (0, 1):
            for sy, y0, y1 in ((-1, -.0625, .012), (1, .0145, .0625)):
                z0 = h + .006 if sz else .006; k = np.array([sx * w / 2, (y0 if sy < 0 else y1), z0]); add(s, 'coin', coin_cuir(k, (.058, .034, .058), (-w / 2, y0, .006), (w / 2, y1, h + .006), .013, .0017, (sx, sy, 1 if sz else -1)), cf, 90, 1, 0); s.parts[-1]['plat'] = 0
                for a in (.35, 1.2): p = k + [-sx * .047 * np.cos(a), 0, (-1 if sz else 1) * .047 * np.sin(a)]; add(s, 'clou', sphere(p + [0, sy * .0018, 0], (.0032, .0017, .0032), (12, 7)), la, 14, .8, 0)
    # sangles et boucles
    for x in (-.098, .098):
        P = [(x, -.0655, -0 + .010), (x, -.0655, .125), (x, -.0655, h - .004), (x, -.0600, h + .0065), (x, 0, h + .0085), (x, .0600, h + .0065), (x, .0655, h - .004), (x, .0655, .125), (x, .0655, .010)]; P = cloth_sm(P, 60); V = []; 
        for i, p in enumerate(P): t = norm(P[min(59, i + 1)] - P[max(0, i - 1)]); V += [p + [-.0105, 0, 0], p + [-.0035, 0, 0], p + [.0035, 0, 0], p + [.0105, 0, 0]]
        V = np.array(V); V[:, 1] = np.where(V[:, 2] < h - .012, np.sign(V[:, 1]) * .0643, V[:, 1]); V[:, 2] = np.minimum(np.maximum(V[:, 2], .004), h + .0078); add(s, 'sangle', (V, [[i * 4 + j, i * 4 + j + 1, (i + 1) * 4 + j + 1, (i + 1) * 4 + j] for i in range(59) for j in range(3)]), cf, 150, 1, 0, solid=.0024)
        z = .165; add(s, 'boucle', fil([(x + a * .0145, -.0678, z + b * .0115) for a, b in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))], .0017, 7, True), la, 70, 1, 0); add(s, 'ardillon', fil([(x, -.0675, z - .0115), (x, -.0694, z), (x, -.0688, z + .0125)], .0013, 6), la, 14, .8, 0); V, F = boite(.0255, .0030, .0095, .0012, 2, (x, -.0672, .133)); add(s, 'passant', (V, F), cf, 30, 1, 0)
    # poignée et serrures
    for e in (-1, 1): add(s, 'anneau', fil([(e * .040 + .0085 * np.cos(a), 0, h + .0125 + .0085 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)], .0016, 6, True), la, 60, .8, 0); V, F = boite(.022, .024, .0032, .0012, 2, (e * .040, 0, h + .0056)); add(s, 'platine', (V, F), la, 30, .9, 0)
    P = cloth_sm([(-.0415, 0, h + .018), (-.036, 0, h + .029), (-.018, 0, h + .036), (.018, 0, h + .036), (.036, 0, h + .029), (.0415, 0, h + .018)], 26); add(s, 'poignee', fil(P, .0066, 14), cf, 170, 1.1, 0); couture(s, P[3:-3] + [0, -.0064, 0], fi)
    for x in (-.146, .146):
        V, F = boite(.034, .0026, .026, .0010, 2, (x, -.0640, .182)); add(s, 'serrure', (V, F), la, 34, 1.2, 0); V, F = boite(.020, .0040, .034, .0014, 2, (x, -.0655, .192)); add(s, 'moraillon', (V, F), la, 40, 1.2, 0); add(s, 'bouton', sphere((x, -.0688, .188), (.0046, .0030, .0046), (16, 9)), la, 30, 1, 0); add(s, 'trou', sphere((x, -.0655, .1845), (.0016, .0010, .0024), (10, 7)), nt.plain('noir', (.008, .006, .005), .9), 10, 1, 0)
    # étiquettes de voyage
    et = etiquettes(); m = nt.M('papier'); 
    for i, (f_, x, z, L, H, a, y) in enumerate(et):
        n = 7; V, uv = [], []; G = [((i2 / (n - 1)), (j / (n - 1))) for i2 in range(n) for j in range(n)]; F = [[i2 * n + j, (i2 + 1) * n + j, (i2 + 1) * n + j + 1, i2 * n + j + 1] for i2 in range(n - 1) for j in range(n - 1)]
        if L == H: G = [(.5 + .478 * k_ / 4 * np.cos(q), .5 + .478 * k_ / 4 * np.sin(q)) for k_ in (.01, 1, 2, 3, 4) for q in np.linspace(0, 2 * np.pi, 32, endpoint=False)]; F = [[k_ * 32 + j, (k_ + 1) * 32 + j, (k_ + 1) * 32 + (j + 1) % 32, k_ * 32 + (j + 1) % 32] for k_ in range(4) for j in range(32)]
        for u, v in G: p = rz2(a) @ np.array([(u - .5) * L, (v - .5) * H]); V.append([x + p[0], -.0634 - .0010 * (abs(u - .5) * 2) ** 6 * (abs(v - .5) * 2) ** 6 * 3, z + p[1]]); uv.append([u, v])
        V = np.array(V); m = nt.M('etiquette' + str(i)); o = bl.mesh('etiq', V, F, uv, F, None, True); t = m.n('TexImage'); t.image = bl.img(f_); m.L.new(m.n('UVMap').outputs[0], t.inputs[0]); q = t.outputs[0]; q = m.mix(m.mul(m.step(m.noise(30, 5), .45, .75), .5), q, (.16, .095, .045)); e = m.step(m.noise(85, 5, .7), .60, .62); q = m.mix(e, q, (.17, .080, .034)); m.bump(m.noise(220, 3), .1, .0004); o.data.materials.append(m.out(q, .8)); s.parts.append(dict(o=o, W=s.rigid(len(V)), tris=30, scale=3.4, uv=False, name='etiq', plat=1))
    R_ = rz(-.16); fr = lambda V, d=0: face(V @ R_.T, d); finir(s, [((-.20, -.66, .34), (0, 0, .125)), ((.55, -.45, .30), (0, 0, .125)), ((.3, .66, .3), (0, 0, .125)), ((-.10, -.34, .24), (-.06, -.06, .16))], .85, fr)
def rz2(a): c, s_ = np.cos(a), np.sin(a); return np.array([[c, -s_], [s_, c]])
def etiquettes():
    """étiquettes d'hôtels et de compagnies, inventées"""
    from lettres import pol; out = []
    def base(W, H, fond): im = Image.new('RGB', (W, H), fond); return im, ImageDraw.Draw(im)
    def mot(d, W, y, t, f, c): b = d.textbbox((0, 0), t, font=f); d.text(((W - b[2] + b[0]) / 2 - b[0], y), t, font=f, fill=c)
    im, d = base(520, 330, (126, 38, 30)); d.rectangle((14, 14, 505, 315), outline=(222, 196, 140), width=5); d.pieslice((180, 60, 340, 220), 180, 360, fill=(222, 196, 140)); [d.rectangle((190 + i * 36, 140, 206 + i * 36, 172), fill=(126, 38, 30)) for i in range(4)]; mot(d, 520, 178, 'BELLE-NUIT', pol('limelight', 62), (222, 196, 140)); mot(d, 520, 254, 'GRAND HÔTEL', pol('limelight', 34), (222, 196, 140)); im.save(TMP + '_et0.png'); out.append((TMP + '_et0.png', -.030, .085, .098, .062, .10, 0))
    im, d = base(400, 400, (228, 206, 158)); d.ellipse((10, 10, 390, 390), fill=(28, 66, 88), outline=(196, 150, 62), width=8); d.polygon([(70, 250), (330, 250), (290, 300), (110, 300)], fill=(228, 206, 158)); d.rectangle((150, 200, 250, 250), fill=(228, 206, 158)); d.rectangle((175, 140, 200, 200), fill=(170, 48, 36)); d.rectangle((212, 150, 236, 200), fill=(170, 48, 36)); mot(d, 400, 62, 'PAQUEBOT', pol('limelight', 44), (228, 206, 158)); mot(d, 400, 312, '1938', pol('limelight', 44), (228, 206, 158)); k = Image.new('L', (400, 400), 0); ImageDraw.Draw(k).ellipse((10, 10, 390, 390), fill=255); im.save(TMP + '_et1.png'); out.append((TMP + '_et1.png', .052, .070, .058, .058, -.16, 0))
    im, d = base(460, 260, (214, 190, 138)); d.rectangle((10, 10, 449, 249), outline=(40, 70, 48), width=7); d.polygon([(40, 200), (140, 80), (210, 160), (280, 60), (420, 200)], fill=(40, 70, 48)); d.polygon([(280, 60), (255, 98), (280, 92), (306, 100)], fill=(236, 226, 200)); mot(d, 460, 204, 'EXCELSIOR', pol('limelight', 38), (120, 34, 26)); im.save(TMP + '_et2.png'); out.append((TMP + '_et2.png', .010, .205, .080, .045, -.05, 0)); return out
def bague():
    s = vide('o_bague'); vel = nt.M('velours'); g = vel.step(vel.noise(20, 4), .35, .7); q = vel.mix(g, (.060, .008, .012), (.135, .016, .024)); q = vel.mix(vel.mul(vel.step(vel.point(), .52, .57), .7), q, (.26, .10, .085)); vel.bump(vel.noise(900, 2), .3, .0006); vel = vel.out(q, .92); sat = nt.fabric('satin', (.50, .43, .31), (.36, .29, .19), rough=.42, folds=.6, weave=1600, dirt=((.20, .13, .07), .4)); no = cuir('ecrin', (.060, .018, .020), .32); la = metal('laiton', (.52, .36, .14), .25, (.09, .06, .03), .6); w, d, h = .108, .100, .040
    # cuve : murs puis coussin fendu ; couvercle ouvert en arrière
    def bac(H, m1): V, F = boite(w, d, H, .0085, 4); return V, F
    add(s, 'cuve', bac(h, no), no, 120, 1, 1); add(s, 'liseré', fil([(*p, h - .010) for p in rrect(w + .0006, d + .0006, .0088)], .0013, 6, True), la, 180, .8, 0)
    n = 26; V = [[(i / (n - 1) - .5) * (w - .012), (j / (n - 1) - .5) * (d - .012), h - .002 + .011 * (1 - abs(2 * i / (n - 1) - 1) ** 3) ** .7 * (1 - abs(2 * j / (n - 1) - 1) ** 3) ** .7 - .011 * np.exp(-((j / (n - 1) - .5) / .035) ** 2) * (abs(i / (n - 1) - .5) < .36)] for i in range(n) for j in range(n)]; add(s, 'coussin', (np.array(V), [[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(n - 1) for j in range(n - 1)]), vel, 300, 1.1, 1); s.parts[-1]['plat'] = 1
    a = 1.92; H = np.array([0, d / 2, h + .001]); R_ = rx(-(a - np.pi / 2) - 0); cv = lambda VF: (np.asarray(VF[0]) @ rz(np.pi).T @ rx(-a).T + H, VF[1]); V, F = boite(w, d, .030, .0085, 4, (0, d / 2, 0)); add(s, 'couvercle', cv((V * [1, 1, 1], F)), no, 120, 1, 1); n = 22; V = [[(i / (n - 1) - .5) * (w - .014), .007 + (j / (n - 1)) * (d - .014), -.0012 - .0045 * np.sin(np.pi * i / (n - 1)) ** .5 * np.sin(np.pi * j / (n - 1)) ** .5 + .0012 * np.sin(i * 2.1)] for i in range(n) for j in range(n)]; add(s, 'satin', cv((np.array(V), [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(n - 1) for j in range(n - 1)])), sat, 220, 1.1, 1); s.parts[-1]['plat'] = 1
    add(s, 'charniere', fil([(-.030, d / 2 + .001, h + .001), (.030, d / 2 + .001, h + .001)], .0028, 8), la, 20, .7, 0); add(s, 'fermoir', sphere((0, -d / 2 - .0012, h - .009), (.0052, .0034, .0044), (16, 10)), la, 40, 1, 0)
    # l'anneau : large, chaton à griffes et pierre taillée
    o = metal('or', (.68, .43, .13), .16, (.20, .11, .03), .35); c = np.array([0, 0, h + .021]); r = .0215; ring = [c + [r * np.cos(t), 0, r * np.sin(t)] for t in np.linspace(0, 2 * np.pi, 56, endpoint=False)]; V, F = fil(ring, .0032, 14, True); V[:, 1] *= 1.25; add(s, 'anneau', (V, F), o, 760, 1.3, 0); top = c + [0, 0, r + .0085]
    add(s, 'chaton', pose(tour([(.001, -.0075), (.0045, -.0070), (.0070, -.0030), (.0084, .0010), (.0088, .0022), (.0074, .0022), (.001, .0010)], 24), None, top), o, 120, 1.2, 1)
    for t in np.linspace(0, 2 * np.pi, 6, endpoint=False): u = np.array([np.cos(t), np.sin(t), 0]); add(s, 'griffe', fil([top + u * .0083 + [0, 0, .0004], top + u * .0092 + [0, 0, .0040], top + u * .0066 + [0, 0, .0064]], .0011, 6), o, 18, .9, 0)
    P = [(.0010, .0092), (.0048, .0092), (.0086, .0042), (.0086, .0032), (.0008, -.0040)]; V, F = [], []; nn = 8
    for k, (r_, z) in enumerate(P): V += [top + [r_ * np.cos(2 * np.pi * (i + .5 * (k % 2)) / nn), r_ * np.sin(2 * np.pi * (i + .5 * (k % 2)) / nn), z] for i in range(nn)]
    F = [list(range(nn))[::-1]] + [[k * nn + i, (k + 1) * nn + i, (k + 1) * nn + (i + 1) % nn, k * nn + (i + 1) % nn] for k in range(len(P) - 1) for i in range(nn)]; sa = nt.M('saphir'); X = sa.xyz(); q = sa.mix(sa.step(sa.noise(260, 2), .35, .7), (.012, .030, .16), (.06, .20, .52)); add(s, 'pierre', (np.array(V), F), sa.out(q, .04), 60, 2.4, 0); s.parts[-1]['o'].data.shade_flat()
    fr = lambda V, d=0: face(V @ rz(.22).T, d); finir(s, [((.14, -.34, .26), (0, .01, .05)), ((-.26, -.24, .18), (0, .01, .05)), ((.2, .32, .16), (0, .02, .05)), ((.03, -.15, .14), (0, 0, .068))], .8, fr)
def grille(f, nu, nv, ferme=0):
    """surface à partir d'une fonction f(u, v) ; ferme : se referme en u"""
    U = np.linspace(0, 1, nu, endpoint=not ferme); W = np.linspace(0, 1, nv); V = np.array([f(u, v) for v in W for u in U], float); m = nu if ferme else nu - 1
    return V, [[j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i] for j in range(nv - 1) for i in range(m)]
def image_uv(m, chemin):
    t = m.n('TexImage', extension='EXTEND'); t.image = bl.img(chemin); m.L.new(m.n('UVMap').outputs[0], t.inputs[0]); return t.outputs[0]
def plaque(s, nom, f, nu, nv, mat, tris, k=1, ep=0):
    """feuille portant une image : u, v = coordonnées de l'image"""
    V, F = grille(f, nu, nv); uv = [[u, v] for v in np.linspace(0, 1, nv) for u in np.linspace(0, 1, nu)]; o = bl.mesh(nom, V, F, uv, F, None, True); o.data.materials.append(mat)
    if ep: m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = ep; m.offset = -1; bl.apply(o)
    s.parts.append(dict(o=o, W=s.rigid(len(o.data.vertices)), tris=tris, scale=k, uv=False, name=nom, plat=1)); return o
def lettre():
    """la lettre retrouvée sous l'écorce : enveloppe cachetée de cire dans un morceau d'écorce de bouleau"""
    from lettres import pol; s = vide('o_lettre'); W, H = 1200, 760; im = Image.new('RGB', (W, H), (196, 172, 124)); d = ImageDraw.Draw(im, 'RGBA'); r = rs(3)
    n = np.asarray(Image.fromarray((r.rand(24, 38) * 255).astype('uint8')).resize((W, H), Image.BICUBIC)).astype(float) / 255; a = np.asarray(im).astype(float) * (.86 + .22 * n[..., None]); im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im, 'RGBA'); o = (92, 62, 32)
    for P, k in (([(0, 0), (470, 420), (0, H)], .9), ([(W, 0), (730, 420), (W, H)], .9), ([(0, H), (600, 330), (W, H)], 1)):
        for w, al in ((16, 22), (9, 40), (3, 130)): d.line(P, fill=(*o, int(al * k)), width=w, joint='curve')
    ff = pol('pinyon-script', 104); t = 'pour le printemps'; b = d.textbbox((0, 0), t, font=ff); d.text(((W - b[2]) / 2, 596), t, font=ff, fill=(34, 22, 40, 255), stroke_width=1, stroke_fill=(34, 22, 40, 255)); f0 = TMP + '_lettre.png'; im.save(f0)
    im = Image.new('RGB', (900, 520), (206, 184, 138)); a = np.asarray(im).astype(float) * (.88 + .2 * np.asarray(Image.fromarray((r.rand(16, 26) * 255).astype('uint8')).resize((900, 520), Image.BICUBIC)).astype(float)[..., None] / 255); Image.fromarray(a.clip(0, 255).astype('uint8')).save(TMP + '_rabat.png')
    Rc = .20; Z = lambda x, y=0: (Rc - np.sqrt(max(1e-6, Rc * Rc - x * x))) * .62 # berceau
    def papier(nom, ch, bord=1):
        m = nt.M(nom); q = image_uv(m, ch); q = m.mix(m.mul(m.step(m.noise(26, 6, .65), .46, .68), .55), q, (.17, .095, .040)); q = m.mix(m.mul(m.step(m.noise(9, 5, .6), .52, .70), .45), q, (.22, .13, .055)); m.bump(m.noise(260, 3), .12, .0004); m.bump(m.noise(30, 4, dist=1), .35, .0016); return m.out(q, .82)
    w, h = .205, .130; dos = lambda u, v: ((u - .5) * w, (v - .5) * h, Z((u - .5) * w) + .0090 + .0022 * np.sin(np.pi * u) * np.sin(np.pi * v) + .0007 * np.sin(u * 13 + v * 5)); plaque(s, 'enveloppe', dos, 30, 20, papier('papier', f0), 190, 2.6, .0022)
    # rabat : triangle à pointe ronde, légèrement soulevé
    def rab(u, v): k = (1 - v) ** 1.0; x = (u - .5) * w * .985 * max(.035, k); y = h / 2 - .001 - v * .078 + .010 * (1 - k) * 0; return (x, y, Z(x) + .0098 + .0022 * np.sin(np.pi * (.5 + x / w)) * np.sin(np.pi * (y / h + .5)) + .0016 + .0032 * v * (1 - v) * 4 * .5 + .0012 * v)
    plaque(s, 'rabat', rab, 22, 16, papier('papier rabat', TMP + '_rabat.png'), 110, 1.5, .0011)
    # cachet de cire : bourrelet irrégulier et empreinte (un arbre sous la lune)
    c = np.array([0, h / 2 - .079, 0]); c[2] = Z(0) + .0154; g = lambda a: 1 + .10 * np.sin(3 * a + 1) + .07 * np.sin(5 * a) + .05 * np.sin(8 * a + 2); V, F = grille(lambda u, v: (c[0] + .0165 * v * (1 + (g(u * 2 * np.pi) - 1) * v ** 3) * np.cos(u * 2 * np.pi), c[1] + .0165 * v * (1 + (g(u * 2 * np.pi) - 1) * v ** 3) * np.sin(u * 2 * np.pi), c[2] + (.0013 if v < .66 else .0013 + .0022 * np.sin(np.pi * min(1, (v - .66) / .30)) if v < .96 else -.0015)), 48, 26, 1)
    im = Image.new('L', (256, 256), 0); d = ImageDraw.Draw(im); d.line((128, 210, 128, 96), fill=255, width=11); [d.line((128, y, 128 + e * L, y - L * .8), fill=255, width=7) for y, L in ((170, 44), (140, 38), (114, 26)) for e in (-1, 1)]; d.arc((150, 40, 206, 96), 300, 160, fill=255, width=12); d.ellipse((22, 22, 234, 234), outline=255, width=6); im.filter(ImageFilter.GaussianBlur(3)).save(TMP + '_sceau.png')
    m = nt.M('cire'); X = m.xyz(); cx = m.n('CombineXYZ'); m.L.new(m.math('DIVIDE', m.math('SUBTRACT', X[0], c[0] - .0108), .0216), cx.inputs[0]); m.L.new(m.math('DIVIDE', m.math('SUBTRACT', X[1], c[1] - .0108), .0216), cx.inputs[1]); t = m.n('TexImage', extension='CLIP'); t.image = bl.img(TMP + '_sceau.png', False); m.L.new(cx.outputs[0], t.inputs[0]); q = m.mix(m.step(m.noise(70, 4), .3, .7), (.20, .012, .012), (.36, .032, .024)); q = m.mix(m.mul(m.step(m.point(), .49, .43), .7), q, (.06, .004, .004)); m.bump(t.outputs[0], .9, .0011); m.bump(m.noise(90, 3), .12, .0006); add(s, 'cachet', (V, F), m.out(q, .30), 170, 2.2, 0); s.parts[-1]['plat'] = 1
    # écorce de bouleau : blanche, rayée de noir, revers fauve, bords déchirés
    def eco(u, v): x, y = (u - .5) * .270, (v - .5) * .178; e = (.0040 * np.sin(v * 9 + 1) + .0022 * np.sin(v * 31) + .0014 * np.sin(v * 77)) * (abs(u - .5) * 2) ** 3; y2 = y + (.0036 * np.sin(u * 8 + 1) + .0020 * np.sin(u * 27) + .0013 * np.sin(u * 83)) * (abs(v - .5) * 2) ** 3; return (x + e, y2, Z(x) + .030 * max(0, abs(u - .5) * 2 - .62) ** 1.6 * 2.6)
    m = nt.M('écorce'); X = m.xyz(); q = m.mix(m.step(m.noise(16, 6, .62), .32, .72), (.30, .235, .165), (.56, .50, .415)); q = m.mix(m.mul(m.step(m.noise(9, 5), .5, .72), .6), q, (.36, .20, .105)); L = m.step(m.noise(150, 3, .5, stretch=(.13, 1, .13)), .60, .645); q = m.mix(L, q, (.045, .030, .022)); K = m.step(m.noise(17, 6, .72, stretch=(.55, 1, .55)), .615, .655); q = m.mix(K, q, (.030, .022, .018)); m.bump(L, .6, .0011); m.bump(K, .9, .0028); m.bump(m.noise(120, 4, stretch=(1, .25, 1)), .3, .0009); mo = m.step(m.noise(20, 6, .7), .68, .74); q = m.mix(m.mul(mo, .85), q, (.075, .095, .028)); m.bump(m.mul(mo, m.noise(420, 3)), .8, .0025)
    V, F = grille(eco, 60, 40); ecm = m.out(q, .86); add(s, 'ecorce', (V, F), ecm, 420, 1.0, 0, solid=.0042); s.parts[-1]['plat'] = 1
    # brindille et feuille sèche coincées sous le rabat
    bo = nt.plain('brindille', (.10, .055, .028), .8, .4, .4, 90); P = [np.array([-.094 + .052 * t, -.040 + .050 * t + .006 * np.sin(t * 4), Z(-.094 + .052 * t) + .0165 - .002 * t]) for t in np.linspace(0, 1, 7)]; add(s, 'brin', fil(P, .0013, 6), bo, 40, .8, 0)
    for (bx, by), an, L_ in (((-.078, -.024), 2.2, .034), ((-.066, -.012), .1, .030), ((-.088, -.034), 3.4, .024)):
        def fe(u, v, an=an, L_=L_, bx=bx, by=by): t = v * L_; q = (u - .5) * L_ * .62 * np.sin(np.pi * min(1, v * .96 + .03)) ** .8; x, y = bx + np.cos(an) * t - np.sin(an) * q, by + np.sin(an) * t + np.cos(an) * q; return (x, y, Z(x) + .0170 + .006 * abs(u - .5) * 2 + .005 * v ** 2)
        m = nt.M('feuille'); q = m.mix(m.step(m.noise(60, 5), .35, .7), (.20, .075, .022), (.40, .19, .055)); m.bump(m.noise(130, 4), .4, .001); add(s, 'feuille', grille(fe, 9, 12), m.out(q, .75), 36, 1.0, 0, solid=.0007); s.parts[-1]['plat'] = 1
    # deux branchettes dessous : l'ensemble penche vers celui qui regarde
    T = rx(.42); bV, bF = capsule((-.108, .080, -.0215), (.104, .084, -.0205), .0170, .0150, 26, 5); bV = bV + .0010 * np.sin(bV[:, :1] * 160) * [0, 1, 1]; add(s, 'branche', (bV, bF), ecm, 110, .7, 1); fr = lambda V, d=0: face(V @ T.T @ rz(-.10).T, d); finir(s, [((.02, -.50, .34), (0, 0, .02)), ((-.40, -.36, .30), (0, 0, .02)), ((.3, .45, .3), (0, 0, .02)), ((.03, -.20, .20), (0, 0, .015))], .85, fr)
# ------------------------------------------------------------------ aventures 3 et 4
def bois_fil(name, c, dark, axe=1, rough=.42, e=60, use=.5):
    """bois dont le fil court dans la longueur"""
    m = nt.M(name); st = [1., 1., 1.]; st[axe] = .035; st = tuple(st); f = m.noise(e * 5, 5, .6, stretch=st); g = m.noise(e, 4, .6, dist=.5, stretch=st); q = m.mix(m.step(g, .32, .70), dark, c); q = m.mix(m.mul(m.step(f, .46, .74), .65), q, tuple(x * .42 for x in dark)); q = m.mix(m.mul(m.step(m.noise(14, 5, .65), .50, .72), .45), q, tuple(x * .5 for x in dark)); q = m.mix(m.mul(m.step(m.point(), .47, .41), .8), q, tuple(x * .2 for x in dark)); q = m.mix(m.mul(m.step(m.point(), .53, .60), use), q, tuple(min(1, x * 1.35 + .03) for x in c)); m.bump(f, .32, .0009); m.bump(m.noise(26, 4), .15, .0012); return m.out(q, m.step(m.noise(20, 4), .35, .7, rough, rough + .25))
def gourde():
    s = vide('o_gourde'); fe = nt.fabric('drap', (.165, .150, .095), (.095, .088, .055), rough=.95, dirt=((.045, .034, .022), .75), weave=820, folds=.35); cu = cuir('cuir', (.118, .050, .021), .46, .16); al = metal('étain', (.44, .43, .40), .34, (.16, .13, .10), .8); la = metal('laiton', (.46, .32, .13), .32, (.07, .075, .045), .8); lg = nt.wood('liège', (.38, .25, .14), (.17, .10, .055), .85, scale=60)
    co = lambda th, ph: None; c = np.array([0, 0, .092]); R = np.array([.082, .040, .092])
    def corps(u, v): a, b = u * 2 * np.pi, v * np.pi; st = np.sin(b); x, y, z = np.cos(a) * st, np.sin(a) * st, -np.cos(b); k = 1.0; p = c + R * np.array([np.sign(x) * abs(x) ** .92, np.sign(y) * abs(y) ** .86, np.sign(z) * abs(z) ** .94]); p[2] = max(p[2], .0035 + .001 * abs(x)); p += np.array([0, (.0022 * np.sin(x * 9 + z * 7) + .0018 * np.sin(z * 17 - x * 5)) * np.sign(y) * abs(y), 0]); return p
    m = nt.M('drap'); X = m.xyz(); k = m.step(m.noise(13, 6, .62), .32, .72); q = m.mix(k, (.078, .074, .042), (.170, .152, .092)); q = m.mix(m.mul(m.step(m.noise(210, 4, .7), .45, .75), .5), q, (.26, .235, .155)); q = m.mix(m.mul(m.step(m.noise(30, 6, .7), .56, .70), .7), q, (.050, .036, .022)); q = m.mix(m.mul(m.step(X[2], .075, .004), .72), q, (.055, .040, .026)); q = m.mix(m.step(m.noise(38, 5, .7), .70, .715), q, (.33, .30, .26)); m.bump(m.noise(520, 4, .7), .75, .0011); m.bump(m.noise(130, 5, .65), .55, .0016); m.bump(m.noise(20, 4, dist=1.2), .45, .006); fe = m.out(q, .96)
    B = grille(corps, 64, 40, 1); add(s, 'corps', B, fe, 620, 1.1, 1); Tc = surf(s, *B)
    fi = nt.fabric('fil', (.40, .33, .20), weave=1500); L = [corps(a, v) * [1.004, 1, 1.002] for a, vs in ((0, np.linspace(.06, .97, 50)), (.5, np.linspace(.97, .06, 50))) for v in vs]; P = np.array(L[:50]); Q = np.array(L[50:])
    for S_ in (P, Q): add(s, 'ourlet', fil(cloth_sm(S_, 60), .0019, 8), nt.fabric('ourlet', (.12, .108, .068), weave=900), 90, .8, 0)
    for y in (-.0062, .0062): couture(s, [p * [.992, 1, .995] + [0, y, .0005] for p in P], fi, .0062, .0040); couture(s, [p * [.992, 1, .995] + [0, y, .0005] for p in Q], fi, .0062, .0040)
    add(s, 'goulot', pose(tour([(.021, .176), (.0215, .180), (.0175, .184), (.0165, .190), (.0168, .200), (.0190, .2015), (.0190, .2055), (.0165, .2070), (.0130, .2070), (.0125, .2000)], 32), None, (0, 0, 0)), al, 190, 1.1, 1); add(s, 'bouchon', tour([(.0118, .199), (.0122, .206), (.0138, .216), (.0145, .2235), (.0135, .2265), (.001, .2270)], 26), lg, 110, 1.1, 1); add(s, 'capuchon', tour([(.0092, .2262), (.0092, .2284), (.001, .2292)], 18), la, 36, .8, 1); add(s, 'anneau', fil([(.0052 * np.cos(a), 0, .2338 + .0052 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 14, endpoint=False)], .0011, 6, True), la, 50, .8, 0)
    # chaînette du bouchon jusqu'au goulot
    Pc = cloth_sm([(.0052, 0, .2335), (.0200, -.003, .2300), (.0265, -.006, .2150), (.0240, -.006, .2030), (.0195, -.002, .2020)], 12)
    for i in range(11): a, b = Pc[i], Pc[i + 1]; u = norm(b - a); M_ = vers(u); q = rz(np.pi / 2 * (i % 2)); add(s, 'maillon', fil([(a + b) / 2 + M_ @ q @ np.array([.0017 * np.cos(t), 0, .0036 * np.sin(t)]) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)], .00062, 5, True), la, 30, .6, 0)
    # harnais : ceinture de cuir, deux passants, courroie qui retombe devant
    ring = [corps(u, .60) for u in np.linspace(0, 1, 60, endpoint=False)]; V = []; z0_ = ring[0][2]; 
    for p in ring:
        d = norm(np.array([p[0], p[1] * 2.2, 0]))
        for dz in (-.0085, 0, .0085): h_ = hit(Tc, p + d * .05 + [0, 0, dz], -d)[0]; V.append((h_ if h_ is not None else p) + d * .0016)
    for x0 in (-.034, .034):
        W_ = []
        for t in np.linspace(-.12, np.pi + .12, 44): d = np.array([0, -np.cos(t), -np.sin(t)]); h_ = hit(Tc, np.array([x0, 0, z0_]) + d * .2, -d)[0]; W_ += [h_ + d * .0014 + [e * .0058, 0, 0] for e in (-1, 1)]
        add(s, 'bride', (np.array(W_), [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(43)]), cu, 120, 1, 0, solid=.0022); s.parts[-1]['plat'] = 1; add(s, 'rivet', sphere(np.array(W_[8]) / 2 + np.array(W_[9]) / 2 + [0, -.0008, 0], (.0032, .0016, .0032), (12, 7)), la, 18, .8, 0)
    col = [hit(Tc, (.0235 * np.cos(a), .0205 * np.sin(a), .30), (0, 0, -1.))[0] for a in np.linspace(0, 2 * np.pi, 40, endpoint=False)]; add(s, 'collet', fil(col, .0030, 8, True), cu, 150, .9, 0)
    add(s, 'sangle', (np.array(V), [[i * 3 + j, ((i + 1) % 60) * 3 + j, ((i + 1) % 60) * 3 + j + 1, i * 3 + j + 1] for i in range(60) for j in range(2)]), cu, 260, 1, 0, solid=.0024); s.parts[-1]['plat'] = 1; z = ring[0][2]
    for e in (-1, 1): add(s, 'passant', fil([(e * (.0835 + .0085 * np.cos(a)), 0, z + .012 + .0115 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)], .0017, 6, True), al, 70, .8, 0)
    def lan(P, w, n=70):
        P = cloth_sm(P, n); V = []
        for i, p in enumerate(P): t = norm(P[min(n - 1, i + 1)] - P[max(0, i - 1)]); sd = norm(np.cross(t, [0, 0, 1.]) + [0, 1e-3, 0]) if abs(t[2]) < .8 else np.array([0, 1., 0]); V += [p - sd * w, p + sd * w]
        return np.array(V), [[i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2] for i in range(n - 1)]
    add(s, 'courroie', lan([(-.0925, 0, z + .012), (-.106, -.006, z - .012), (-.112, -.020, .050), (-.106, -.044, .010), (-.080, -.066, .0040), (-.030, -.078, .0040), (.030, -.070, .0045), (.078, -.060, .0040), (.104, -.038, .012), (.110, -.016, .055), (.105, -.004, z - .012), (.0925, 0, z + .012)], .0068, 90), cu, 260, .9, 0, solid=.0022); s.parts[-1]['plat'] = 1
    x0 = .012; add(s, 'boucle', fil([(x0 + a * .0105, -.0745 + b * .0105, .0070) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0014, 6, True), la, 40, .8, 0)
    fr = lambda V, d=0: face(V @ rz(.20).T, d); finir(s, [((.10, -.58, .26), (0, 0, .10)), ((-.46, -.36, .24), (0, 0, .10)), ((.35, .5, .3), (0, 0, .10)), ((.10, -.26, .28), (0, 0, .185))], .9, fr)
def cloche():
    s = vide('o_cloche'); b = nt.M('bronze'); X = b.xyz(); k = b.step(b.noise(18, 6, .65), .38, .70); q = b.mix(b.mul(k, .75), (.46, .315, .115), (.13, .080, .030)); q = b.mix(b.mul(b.step(b.point(), .525, .57), .8), q, (.68, .50, .22)); v = b.math('MAXIMUM', b.mul(b.step(b.point(), .482, .435), .9), b.mul(b.step(b.noise(30, 6, .72), .60, .66), .8)); q = b.mix(v, q, (.085, .235, .175)); b.bump(b.noise(70, 5), .22, .0012); ro = b.math('MAXIMUM', b.step(b.noise(18, 6, .65), .35, .75, .24, .52), b.mul(v, .92)); br = b.out(q, ro); br['metal'] = 1
    out = [(.0660, .000), (.0690, .0015), (.0692, .0060), (.0660, .0085), (.0640, .0120), (.0600, .0175), (.0560, .0215), (.0572, .0235), (.0572, .0255), (.0545, .0275), (.0490, .042), (.0455, .056), (.0432, .070), (.0440, .0720), (.0440, .0742), (.0422, .0762), (.0410, .086), (.0395, .096), (.0365, .1045), (.0300, .1110), (.0215, .1140), (.0205, .1160), (.0150, .1175), (.00001, .1180)]; inn = [(.0660, .000), (.0600, .004), (.0520, .020), (.0430, .050), (.0370, .085), (.0290, .102), (.001, .106)]
    add(s, 'robe', tour(out, 72), br, 900, 1.25, 1); add(s, 'dedans', tour(inn, 40), br, 90, .5, 0); add(s, 'battant', coller(sphere((.012, -.030, .0095), (.0095, .0095, .0105), (18, 12)), fil([(.012, -.030, .018), (.004, -.010, .10)], .0030, 8)), br, 60, .6, 0)
    im = Image.new('L', (2048, 160), 0); d = ImageDraw.Draw(im); [(d.arc((i * 128 + 4, 24, i * 128 + 74, 96), 90, 360, fill=255, width=9), d.arc((i * 128 + 54, 50, i * 128 + 124, 122), 180, 90, fill=255, width=9)) for i in range(16)]
    # anse et bélière, puis la chaîne qui retombe et s'enroule
    add(s, 'anse', fil([(.0165 * np.cos(a), 0, .1165 + .0205 * np.sin(a)) for a in np.linspace(-.05, np.pi + .05, 20)], .0042, 12), br, 170, 1, 0)
    fr_ = metal('fer', (.20, .17, .145), .48, (.16, .065, .025), .9); P = [(0, .004, .1420), (.020, .012, .1500), (.0430, .018, .1420), (.0640, .020, .110), (.0780, .016, .070), (.0880, .004, .030), (.0960, -.016, .0065), (.0880, -.044, .0050), (.0560, -.0700, .0050), (.0140, -.0850, .0050), (-.030, -.0830, .0050), (-.0560, -.0980, .0050)]; P = cloth_sm(P, 300); Lc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); st = .0142; N_ = int(Lc[-1] / st)
    for i in range(N_):
        a, c_ = [np.array([np.interp(x, Lc, P[:, j]) for j in range(3)]) for x in (i * st, (i + 1) * st)]; u = norm(c_ - a); M_ = vers(u); q_ = rz((np.pi / 2 * (i % 2)) + .35); mid = (a + c_) / 2; mid[2] = max(mid[2], .0052); add(s, 'maillon', fil([mid + M_ @ q_ @ np.array([.0052 * np.sign(np.cos(t)) * abs(np.cos(t)) ** .8, 0, .0100 * np.sign(np.sin(t)) * abs(np.sin(t)) ** .9]) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)], .00185, 7, True), fr_, 60, .8, 0)
    finir(s, [((.10, -.42, .26), (0, 0, .07)), ((-.34, -.26, .22), (0, 0, .07)), ((.3, .3, .24), (0, 0, .07)), ((.05, -.24, .16), (0, 0, .09))], .85)
def lampe():
    """lampe de sûreté des mineurs"""
    s = vide('o_lampe'); la = metal('laiton', (.52, .355, .13), .28, (.10, .068, .030), .85); ac = metal('acier', (.27, .262, .25), .38, (.11, .055, .028), .75); no = metal('tôle', (.105, .098, .092), .46, (.10, .045, .022), .8)
    add(s, 'pied', tour([(.001, .000), (.0480, .000), (.0500, .0015), (.0500, .0060), (.0478, .0080), (.0470, .0400), (.0482, .0420), (.0482, .0465), (.0460, .0485), (.0440, .0510), (.0440, .0560), (.0350, .0580), (.001, .0580)], 60), la, 420, 1.2, 1)
    n = 60; add(s, 'molette', (np.array([[(.0502 if i % 2 else .0484) * np.cos(2 * np.pi * i / n), (.0502 if i % 2 else .0484) * np.sin(2 * np.pi * i / n), z] for z in (.0508, .0566) for i in range(n)]), [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))[::-1], [n + i for i in range(n)]]), la, 150, .9, 0)
    im = Image.new('L', (900, 300), 0); d = ImageDraw.Draw(im); fl = lambda k, x0=450, y0=196: [(x0 + k * 74 * np.sin(np.pi * t) ** .9 * (1 - .52 * t) * e + k * 16 * np.sin(t * 5) * t, y0 + k * (62 - 210 * t)) for e, T in ((1, np.linspace(0, 1, 24)), (-1, np.linspace(1, 0, 24))) for t in T]; d.polygon(fl(1), fill=255); d.polygon(fl(.52, 450, 214), fill=0); d.rectangle((330, 262, 570, 274), fill=255); [d.ellipse((450 + e * 190 - 13, 137, 450 + e * 190 + 13, 163), fill=255) for e in (-1, 1)]; im.filter(ImageFilter.GaussianBlur(2)).save(TMP + '_num.png')
    pq = nt.M('plaque'); i_, a_ = pq.front(TMP + '_num.png', -.034, .034, .0130, .0357, False); q = pq.mix(pq.mul(pq.step(pq.noise(40, 6, .65), .4, .7), .6), (.60, .43, .17), (.16, .105, .045)); q = pq.mix(pq.mul(i_, .92), q, (.022, .015, .010)); pq.bump(pq.math('SUBTRACT', 1, i_), .7, .0008); pq = pq.out(q, .34); pq['metal'] = 1; a = np.linspace(-.42, .42, 15); V = np.array([[(.0487) * np.sin(t), -(.0487) * np.cos(t), .0245 + e * .0118 * (1 - (abs(t) / .42) ** 6 * .25)] for t in a for e in (-1, -.3, .3, 1)]); add(s, 'plaque', (V, [[i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1] for i in range(14) for j in range(3)]), pq, 60, 2.0, 0, solid=.0014); s.parts[-1]['plat'] = 1
    for e in (-1, 1): add(s, 'rivet', sphere((.0496 * np.sin(e * .36), -.0496 * np.cos(.36), .0245), (.0019, .0019, .0019), (10, 7)), la, 14, .8, 0)
    # verre fumé, mèche derrière
    v = nt.M('verre'); X = v.xyz(); q = v.mix(v.step(X[2], .058, .116), (.060, .044, .018), (.012, .012, .010)); q = v.mix(v.mul(v.step(v.noise(24, 6, .7), .52, .70), .6), q, (.075, .060, .042)); f = v.n('CombineXYZ'); fl = v.math('MAXIMUM', v.math('ABSOLUTE', v.math('DIVIDE', X[0], .0042)), v.math('ABSOLUTE', v.math('DIVIDE', v.math('SUBTRACT', X[2], .069), .011))); q = v.mix(v.mul(v.step(fl, 1.2, .7), v.step(X[1], .0, -.02)), q, (.30, .21, .085)); add(s, 'verre', tour([(.0340, .0565), (.0362, .0580), (.0366, .0850), (.0362, .1130), (.0340, .1150)], 48), v.out(q, v.step(v.noise(24, 6, .7), .5, .75, .06, .40)), 200, 1.1, 1)
    for i in range(6): t = 2 * np.pi * (i + .5) / 6; p = np.array([.0425 * np.cos(t), .0425 * np.sin(t), 0]); add(s, 'colonne', fil([p + [0, 0, .055], p + [0, 0, .118]], .0023, 9), ac, 40, .9, 0); add(s, 'ecrou', pose(tour([(.0042, 0), (.0042, .0035), (.0015, .0045)], 6), None, p + [0, 0, .1235]), la, 18, .8, 0); add(s, 'ecrou', pose(tour([(.0036, 0), (.0036, .0026)], 8), None, p + [0, 0, .0565]), la, 14, .8, 0)
    add(s, 'collier', tour([(.0350, .1140), (.0478, .1150), (.0490, .1165), (.0490, .1220), (.0474, .1236), (.0405, .1245), (.0395, .1300), (.0385, .1310)], 56), la, 300, 1.1, 1)
    # cheminée de tôle : jupe percée, chapeau
    add(s, 'cheminée', tour([(.0382, .1300), (.0384, .1500), (.0365, .1530), (.0350, .1900), (.0372, .1925), (.0378, .1950), (.0360, .2010), (.0300, .2065), (.0170, .2100), (.001, .2108)], 56), no, 420, 1.1, 1); nr = nt.plain('noir', (.006, .005, .004), .95)
    for z, m_, dx in ((.1395, 12, 0), (.1815, 12, .5)):
        for i in range(m_): t = 2 * np.pi * (i + dx) / m_; r_ = .0384 if z < .15 else .0353; p = np.array([r_ * np.cos(t), r_ * np.sin(t), z]); add(s, 'trou', sphere(p, (.0010, .0030, .0052), (16, 10), rz(t)), nr, 14, .7, 0, dans='cheminée')
    for z in (.1545, .1885): add(s, 'jonc', fil([(.0368 * np.cos(t) if z < .16 else .0356 * np.cos(t), .0368 * np.sin(t) if z < .16 else .0356 * np.sin(t), z) for t in np.linspace(0, 2 * np.pi, 30, endpoint=False)], .0014, 5, True), ac, 300, .7, 0)
    add(s, 'bouton', tour([(.0060, .2095), (.0066, .2120), (.0050, .2150), (.0062, .2180), (.0040, .2210), (.001, .2215)], 20), la, 70, 1, 1)
    add(s, 'anse', fil(cloth_sm([(-.0385, 0, .1960), (-.0440, 0, .2080), (-.0360, 0, .2300), (-.0150, 0, .2430), (0, 0, .2455), (.0150, 0, .2430), (.0360, 0, .2300), (.0440, 0, .2080), (.0385, 0, .1960)], 40), .0021, 8), ac, 170, .9, 0); H_ = cloth_sm([(0, 0, .2440), (.0010, 0, .2550), (.0070, 0, .2700), (.0015, 0, .2830), (-.0110, 0, .2800), (-.0135, 0, .2690)], 26); add(s, 'crochet', fil(H_, .0024, 8), ac, 110, .9, 0); add(s, 'oeil', fil([(.0045 * np.cos(a), .0045 * np.sin(a) * .3, .2455 + .0045 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)], .0016, 6, True), ac, 40, .7, 0)
    fr = lambda V, d=0: face(V @ rz(-.22).T, d); finir(s, [((.12, -.62, .26), (0, 0, .135)), ((-.46, -.44, .22), (0, 0, .135)), ((.4, .5, .3), (0, 0, .135)), ((.06, -.28, .16), (0, 0, .085))], .85, fr)
def pic():
    s = vide('o_pic'); ac = metal('fer forgé', (.235, .222, .210), .40, (.135, .055, .022), .85); bo = bois_fil('frêne', (.33, .200, .100), (.140, .074, .034), 1, .42, 70); L = .46
    # tête : deux pointes en arc, œil au milieu ; le pic est couché
    N = 44; V, F = [], []; m = 14
    for i in range(N):
        t = i / (N - 1) * 2 - 1; x = t * .165; y = .155 - .050 * abs(t) ** 1.9; k = abs(t); a = (.0175 - .0140 * k ** .9) ; b = (.0150 - .0125 * k ** 1.05); 
        if k < .16: a += .0085 * np.cos(k / .16 * np.pi / 2); b += .0040 * np.cos(k / .16 * np.pi / 2)
        dx, dy = .165, -.050 * 1.9 * abs(t) ** .9 * np.sign(t); l = np.hypot(dx, dy); nx, ny = -dy / l, dx / l
        for j in range(m): q = 2 * np.pi * j / m; c_, s_ = np.cos(q), np.sin(q); u, w = a * np.sign(c_) * abs(c_) ** .75, b * np.sign(s_) * abs(s_) ** .75; V.append([x + nx * u, y + ny * u, .0205 + w - .010 * k ** 2 + .003])
    F = [[i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m] for i in range(N - 1) for j in range(m)] + [list(range(m)), [(N - 1) * m + j for j in range(m)][::-1]]; add(s, 'tete', (np.array(V), F), ac, 520, 1.3, 1)
    P = [np.array([.004 * np.sin(t * 3), .180 - L * t, .0235 - .0075 * t]) for t in np.linspace(0, 1, 30)]; V = []
    for i, p in enumerate(P): t = i / 29; r = .0118 + .0030 * np.exp(-(t / .10) ** 2) + .0030 * np.exp(-((t - .97) / .07) ** 2) - .0012 * np.sin(np.pi * t); V += [[p[0] + r * 1.18 * np.cos(q), p[1], p[2] + r * .86 * np.sin(q)] for q in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
    add(s, 'manche', (np.array(V), [[i * 16 + j, i * 16 + (j + 1) % 16, (i + 1) * 16 + (j + 1) % 16, (i + 1) * 16 + j] for i in range(29) for j in range(16)] + [list(range(16))[::-1], [29 * 16 + j for j in range(16)]]), bo, 300, 1.1, 1)
    V, F = boite(.020, .0022, .0060, .0006, 1); add(s, 'coin', (V + [0, .1812, .0205], F), ac, 14, .8, 0); co = nt.fabric('ficelle', (.30, .215, .115), (.16, .105, .052), weave=1400); Q = [np.array([.004 * np.sin(t * 3) + (.0138 * 1.12) * np.cos(a), .180 - L * t, .0235 - .0075 * t + .0138 * .86 * np.sin(a)]) for i in range(150) for a in (i * .42,) for t in (.62 + i / 150 * .115,)]; add(s, 'ficelle', fil(Q, .0013, 5), co, 420, .7, 0)
    fr = lambda V, d=0: face(V @ rz(-.30).T, d); finir(s, [((0, -.62, .46), (0, 0, .01)), ((-.55, -.30, .30), (0, 0, .01)), ((.4, .5, .36), (0, 0, .01)), ((.10, -.12, .22), (0, .13, .02))], .85, fr)
def cage():
    """cage du canari : vide, porte entrouverte, une plume"""
    s = vide('o_cage'); la = metal('laiton', (.50, .345, .13), .30, (.095, .066, .030), .85); bo = nt.wood('noyer', (.215, .115, .055), (.075, .036, .018), .38, scale=22); R, h0, h1 = .084, .030, .150
    add(s, 'socle', tour([(.001, 0), (.0900, 0), (.0930, .0020), (.0930, .0060), (.0895, .0090), (.0890, .0200), (.0920, .0230), (.0920, .0270), (.0880, .0300), (.0800, .0300), (.0790, .0275), (.001, .0275)], 60), bo, 420, 1, 1)
    sb = nt.M('sable'); q = sb.mix(sb.step(sb.noise(160, 3), .35, .7), (.24, .17, .095), (.42, .33, .20)); g = sb.step(sb.voro(330), .16, .10); q = sb.mix(sb.mul(g, sb.step(sb.noise(28, 3), .5, .62)), q, (.10, .055, .025)); sb.bump(sb.noise(300, 3), .5, .001); add(s, 'sable', tour([(.0795, .0290), (.05, .0298), (.001, .0296)], 40), sb.out(q, .95), 60, 1, 0); s.parts[-1]['plat'] = 0
    for x in (0,): V, F = boite(.050, .006, .011, .0012, 2, (0, -.0880, .0095)); add(s, 'tiroir', (V, F), bo, 30, .9, 0); add(s, 'bouton', sphere((0, -.0935, .0150), (.0034, .0034, .0034), (12, 8)), la, 24, .8, 0)
    n = 24; dome = lambda t, a: np.array([R * np.cos(t) ** .8 * np.cos(a), R * np.cos(t) ** .8 * np.sin(a), h1 + .078 * np.sin(t)]); porte = {17, 18, 19}
    for i in range(n):
        a = 2 * np.pi * (i + .5) / n; P = [np.array([R * np.cos(a), R * np.sin(a), z]) for z in np.linspace(h0 - .002, h1, 4)] + [dome(t, a) for t in np.linspace(.16, np.pi / 2 - .06, 9)]
        if i in porte: P = [p for p in P if p[2] > .094]; P = [np.array([R * np.cos(a), R * np.sin(a), .094])] + P
        add(s, 'fil', fil(P, .00115, 5), la, 66, .75, 0)
    for z, r_ in ((h0 + .003, R), (.094, R), (h1, R), (h1 + .078 * np.sin(.75), R * np.cos(.75) ** .8)): add(s, 'cercle', fil([(r_ * 1.004 * np.cos(a), r_ * 1.004 * np.sin(a), z) for a in np.linspace(0, 2 * np.pi, 48, endpoint=False)], .0015, 6, True), la, 190, .75, 0)
    a0, a1 = 2 * np.pi * 17.02 / n, 2 * np.pi * 19.98 / n; hinge = np.array([R * np.cos(a0), R * np.sin(a0), 0]); Rp = rz(-1.15); por = lambda a, z: hinge + Rp @ (np.array([R * np.cos(a), R * np.sin(a), 0]) - hinge) + [0, 0, z]
    for a in np.linspace(a0, a1, 5): add(s, 'porte', fil([por(a, .036), por(a, .092)], .0010, 5), la, 14, .7, 0)
    for z in (.036, .064, .092): add(s, 'porte', fil([por(a, z) for a in np.linspace(a0, a1, 8)], .0012, 5), la, 36, .7, 0)
    for a in (a0, a1): add(s, 'montant', fil([(R * np.cos(a), R * np.sin(a), .032), (R * np.cos(a), R * np.sin(a), .094)], .0017, 6), la, 14, .7, 0)
    add(s, 'faîte', tour([(.0010, h1 + .0745), (.0110, h1 + .0760), (.0120, h1 + .0785), (.0085, h1 + .0820), (.0040, h1 + .0850), (.0058, h1 + .0890), (.0030, h1 + .0925), (.001, h1 + .0930)], 24), la, 110, .9, 1); add(s, 'anneau', fil([(.0125 * np.cos(a), 0, h1 + .1040 + .0125 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 20, endpoint=False)], .0017, 6, True), la, 90, .8, 0)
    # balançoire, perchoir, godet
    add(s, 'corde', fil([(-.030, .006, .098), (-.026, .006, .160), (0, .004, .222)], .0009, 5), la, 24, .6, 0); add(s, 'corde', fil([(.030, .006, .098), (.026, .006, .160), (0, .004, .222)], .0009, 5), la, 24, .6, 0); add(s, 'perchoir', fil([(-.036, .006, .097), (.036, .006, .097)], .0030, 9), bo, 40, .8, 0); add(s, 'perchoir', fil([(-.080, .030, .064), (.080, .034, .062)], .0028, 9), bo, 40, .8, 0)
    po = nt.plain('faïence', (.50, .46, .38), .22, .3, .15, 40); add(s, 'godet', pose(tour([(.001, 0), (.0100, 0), (.0135, .0060), (.0142, .0130), (.0130, .0132), (.0115, .0070), (.001, .0055)], 26), None, (.046, -.022, .0295)), po, 100, 1, 1)
    # la plume
    m = nt.M('plume'); X = m.xyz(); q = m.mix(m.step(m.noise(240, 3, stretch=(1, 4, 1)), .35, .7), (.62, .40, .030), (.82, .62, .12)); m.bump(m.noise(420, 2, stretch=(.3, 3, 1)), .5, .0008)
    def pl(u, v): t = v; w_ = .0085 * np.sin(np.pi * min(1, t * .94 + .05)) ** .75; x = -.030 + .046 * t; y = -.046 + .020 * t + .006 * np.sin(t * 2.4); return (x - .30 * (u - .5) * 2 * w_, y + (u - .5) * 2 * w_, .0315 + .0070 * t ** 2 + .0022 * abs(u - .5) * 2 + .0004 * np.sin(v * 90 + abs(u - .5) * 14))
    add(s, 'plume', grille(pl, 9, 22), m.out(q, .7), 70, 1.6, 0, solid=.0005); s.parts[-1]['plat'] = 1; add(s, 'tuyau', fil([pl(.5, t) for t in np.linspace(0, .9, 8)], .0006, 5), nt.plain('tuyau', (.70, .58, .32), .5), 16, .8, 0)
    fr = lambda V, d=0: face(V @ rz(-.12).T, d); finir(s, [((.06, -.62, .30), (0, 0, .13)), ((-.46, -.40, .22), (0, 0, .13)), ((.4, .5, .3), (0, 0, .13)), ((.03, -.28, .22), (0, 0, .06))], .75, fr)
# ------------------------------------------------------------------ aventure 5
def tete():
    """tête de marionnette, sculptée et peinte, posée sur son pied d'atelier"""
    import cast as C; s = Perso('o_tete', dict(gender=0, ages={'child': 1}, weight=.25, extra={'head/head-fat-decr': .5}), fore=.30, arms=.30, legs=.07, curl={'l': .20, 'r': .20}); c, _ = s.head(); ez, ex = s.eye[2], abs(s.eye[0]); dark, lt = (.17, .085, .040), (.44, .265, .140)
    im = Image.open(C.face_pantin(0)); d = ImageDraw.Draw(im); r = rs(5); p = [(452, 60)]
    while p[-1][1] < 640: p.append((p[-1][0] + r.randint(-13, 19), p[-1][1] + r.randint(18, 40)))
    for i in range(len(p) - 1): d.line((*p[i], *p[i + 1]), fill=(16, 9, 6, 255), width=int(3 + 6 * np.sin(np.pi * i / len(p))))
    fi = TMP + '_tete.png'; im.save(fi); g = Image.new('L', im.size, 0); dg = ImageDraw.Draw(g); [dg.line((*p[i], *p[i + 1]), fill=255, width=int(4 + 7 * np.sin(np.pi * i / len(p)))) for i in range(len(p) - 1)]; g = Image.merge('RGBA', [g.filter(ImageFilter.GaussianBlur(1.5))] * 4); g.save(TMP + '_fente.png')
    B = (-ex * 2.55, ex * 2.55, ez - .098, ez + .052)
    def paint(m, q):
        i, a = m.front(fi, *B); e = m.step(m.noise(60, 5), .80, .55); q = m.mix(m.mul(a, e), q, i); X = m.xyz(); h = m.step(m.add(m.mul(m.math('SUBTRACT', X[1], c[1]), .75), m.math('SUBTRACT', X[2], ez)), .044, .048); k, _a = m.front(TMP + '_fente.png', *B, False); m.bump(m.math('SUBTRACT', 1, m.mul(k, m.step(X[1], c[1], c[1] - .02))), .9, .004); q = m.mix(m.mul(m.step(m.noise(17, 6, .68), .56, .66), .55), q, (.33, .19, .10)); return m.mix(h, q, (.035, .020, .014))
    wd = nt.wood('tilleul', lt, dark, .34, paint=paint, scale=7); W = R['w']; hd = W[:, C.WI('head')].sum(1); s.dele |= ~(hd > .55); jy = s.j('head')[1]; F_b = s.B[:, 2]; cou = F_b < ez - .088 + .55 * np.maximum(0, s.B[:, 1] - (c[1] - .055)); s.dele |= cou
    C.blank(s, wd, sigma=(1.9, 1.7), az=1.3, zlo=ez - .0835, tris=1100, n=(64, 52), shape=lambda a, z: .012 * np.exp(-(a / .10) ** 2 - ((z + .030) / .016) ** 2) - .0025 * np.exp(-((np.abs(a) - .42) / .16) ** 2 - ((z - .004) / .018) ** 2)); s.skin(wd, tete=900)
    for p_ in s.parts: p_['scale'] = 1.25; p_['plat'] = 1
    zt = max(bl.coords(p_['o'])[:, 2].max() for p_ in s.parts); zb = min(bl.coords(p_['o'])[:, 2].min() for p_ in s.parts); print('TETE', zb, zt, c)
    bo = nt.wood('buis', (.36, .22, .11), (.15, .08, .038), .4, scale=26); la = metal('laiton', (.50, .345, .13), .30, (.095, .066, .030), .85); o = np.array([c[0], c[1] + .016, 0]); z0 = zb - .045
    add(s, 'cou', pose(tour([(.00001, .098), (.034, .096), (.036, .090), (.0345, .066), (.0315, .058), (.0275, .050), (.0255, .040), (.029, .034), (.0245, .028), (.016, .024), (.014, .018), (.022, .0145), (.052, .0120), (.058, .0085), (.058, .0030), (.055, 0), (.00001, 0)], 44), None, o + [0, 0, z0]), bo, 420, .9, 1)
    for t in (.5, 2.6, 4.6): add(s, 'cheville', sphere(o + [.0285 * np.cos(t), .0285 * np.sin(t), z0 + .034], (.0035, .0035, .0035), (10, 7)), nt.plain('cheville', (.08, .042, .02), .5), 16, .8, 0)
    top = np.array([c[0], c[1] + .004, zt]); add(s, 'piton', fil([top + [0, 0, -.004], top + [0, 0, .006]], .0022, 7), la, 14, .7, 0); add(s, 'piton', fil([top + [.0068 * np.cos(a), 0, .0125 + .0068 * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 18, endpoint=False)], .0019, 7, True), la, 90, .8, 0); fc = nt.fabric('fil de lin', (.44, .36, .24), weave=1500)
    add(s, 'fil', fil(cloth_sm([top + [0, 0, .0180], top + [.014, -.004, .0230], top + [.040, -.012, .012], top + [.064, -.020, -.020], top + [.080, -.030, -.070], top + [.086, -.044, -.130], top + [.080, -.058, z0 - zt + .010], top + [.052, -.074, z0 - zt + .0012], top + [.010, -.080, z0 - zt + .0012], top + [-.012, -.090, z0 - zt + .0012]], 60), .0011, 5), fc, 220, .7, 0)
    O_ = np.array([o[0], o[1], z0]); T = rz(.18); k = .92; fr = lambda V, d=0: face(((V - (0 if d else O_)) @ T.T) * (1 if d else k), d); q = O_ + [0, 0, .13]; finir(s, [(q + [.10, -.62, .08], q), (q + [-.50, -.36, .10], q), (q + [.36, .5, .2], q), (q + [.02, -.30, .05], q + [0, 0, .02])], .85, fr)
def robe():
    """costume du petit roi : pourpoint de brocart, manteau de velours bordé d'hermine, couronne"""
    s = vide('o_robe'); bo = nt.wood('noyer', (.215, .115, .055), (.075, .036, .018), .38, scale=22); og = metal('or', (.66, .43, .13), .22, (.18, .10, .03), .5); TAU = 2 * np.pi
    add(s, 'pied', tour([(.00001, 0), (.0560, 0), (.0580, .0020), (.0580, .0065), (.0540, .0100), (.0300, .0140), (.0140, .0190), (.0105, .0260), (.0095, .060), (.0095, .262), (.0150, .2660), (.00001, .2670)], 40), bo, 300, .9, 1); add(s, 'boule', tour([(.00001, .2560), (.0140, .2580), (.0270, .2680), (.0320, .2830), (.0300, .2970), (.0200, .3090), (.00001, .3130)], 32), bo, 160, .9, 1)
    # pourpoint : brocart ivoire et or, jupe à plis
    m = nt.M('brocart'); X = m.xyz(); a_ = m.math('ARCTAN2', X[1], X[0]); u = m.mul(a_, 24 / TAU); v = m.mul(X[2], 74); fu = m.math('SUBTRACT', m.math('FRACT', u), .5); fv = m.math('SUBTRACT', m.math('FRACT', m.add(v, m.mul(m.math('FLOOR', u), .5))), .5); d_ = m.math('SQRT', m.add(m.mul(fu, fu), m.mul(m.mul(fv, fv), 1.0))); g_ = m.math('ARCTAN2', fv, fu); pe = m.math('SUBTRACT', d_, m.add(.27, m.mul(m.math('COSINE', m.mul(g_, 4)), .10))); fl = m.math('MAXIMUM', m.mul(m.step(pe, .02, -.02), m.step(d_, .07, .10)), m.step(m.math('ABSOLUTE', m.math('SUBTRACT', m.add(m.math('ABSOLUTE', fu), m.math('ABSOLUTE', fv)), .49)), .035, .015)); q = m.mix(m.step(m.noise(12, 5), .3, .7), (.24, .200, .135), (.44, .385, .275)); q = m.mix(m.mul(fl, m.step(m.noise(46, 5, .7), .66, .54)), q, (.36, .215, .055)); q = m.mix(m.mul(m.step(m.noise(9, 6, .65), .5, .72), .55), q, (.11, .070, .038)); q = m.mix(m.mul(m.step(m.point(), .48, .42), .7), q, (.05, .03, .018)); m.bump(fl, .45, .0007); m.bump(m.noise(900, 2), .15, .0004); br = m.out(q, .62)
    from scipy.interpolate import PchipInterpolator as I; zz = [.050, .085, .130, .160, .172, .200, .226, .240, .249, .255]; rr = [.0800, .0700, .0510, .0400, .0385, .0455, .0500, .0440, .0260, .0165]; fr_ = I(zz, rr)
    def po(u, v): z = .050 + .205 * v; a = u * TAU; k = max(0, 1 - (z - .050) / .112); r = float(fr_(z)) * (1 + .115 * k ** .8 * np.cos(a * 11 + .8 * np.sin(a * 2)) + .012 * np.sin(a * 5 + z * 40)); return (r * np.cos(a), r * np.sin(a) * (.78 + .12 * k), z - .004 * k * np.cos(a * 11))
    P = grille(po, 132, 46, 1); add(s, 'pourpoint', P, br, 900, 1.1, 0, solid=.0016); s.parts[-1]['plat'] = 1; Tp = surf(s, *P); C_ = lambda x, z, e=0.: hit(Tp, (x, -.3, z), (0, 1, 0))[0] + np.array([0, -e, 0])
    for z in (.236, .222, .208, .194, .180): add(s, 'bouton', sphere(C_(0, z, .0006), (.0027, .0020, .0027), (14, 9)), og, 30, 1, 0)
    for e in (-1, 1): add(s, 'galon', fil([C_(e * .0075, z, .0004) for z in np.linspace(.170, .246, 14)], .0011, 5), og, 40, .8, 0)
    add(s, 'ceinture', fil([(float(fr_(.166)) * 1.02 * np.cos(a), float(fr_(.166)) * .80 * np.sin(a), .166) for a in np.linspace(0, TAU, 40, endpoint=False)], .0030, 8, True), og, 200, .9, 0); add(s, 'boucle', coller(sphere((0, -.0335, .166), (.0062, .0024, .0062), (18, 10)), sphere((0, -.0355, .166), (.0028, .0016, .0028), (12, 8))), og, 60, 1.1, 0)
    # manches vides, crevées, manchettes de dentelle
    de = nt.fabric('dentelle', (.50, .45, .36), (.36, .31, .23), rough=.9, dirt=((.17, .11, .06), .6), weave=700)
    for e in (-1, 1):
        L = cloth_sm([(e * .040, 0, .234), (e * .060, -.004, .222), (e * .0690, -.010, .195), (e * .0670, -.018, .160), (e * .0600, -.028, .132)], 26); V = []; n = 26
        for i, p in enumerate(L):
            t = i / 25; d = norm(L[min(25, i + 1)] - L[max(0, i - 1)]); M_ = vers(d); r = .0125 + .0080 * np.exp(-((t - .18) / .16) ** 2) - .0030 * t; r *= 1 - .20 * np.exp(-((t - .42) / .035) ** 2)
            for j in range(n): a = TAU * j / n; k = 1 + .10 * np.cos(a * 6) * np.exp(-((t - .18) / .20) ** 2) + .05 * np.sin(a * 3 + t * 16); V.append(p + M_ @ np.array([r * k * np.cos(a), r * k * np.sin(a) * .86, 0]))
        add(s, 'manche', (np.array(V), [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(25) for j in range(n)]), br, 260, 1, 0); s.parts[-1]['plat'] = 0; d = norm(L[-1] - L[-2]); M_ = vers(d); q_ = L[int(.42 * 25)]; add(s, 'jarretière', fil([q_ + vers(norm(L[12] - L[9])) @ np.array([.0118 * np.cos(a), .0102 * np.sin(a), 0]) for a in np.linspace(0, TAU, 22, endpoint=False)], .0014, 6, True), og, 60, .8, 0)
        add(s, 'manchette', grille(lambda u, v: L[-1] + M_ @ np.array([(.0085 + .010 * v) * (1 + .16 * v * np.cos(u * TAU * 9)) * np.cos(u * TAU), (.0075 + .010 * v) * (1 + .16 * v * np.cos(u * TAU * 9)) * np.sin(u * TAU), .012 * v - .001]), 72, 8, 1), de, 130, .9, 0, solid=.0006); s.parts[-1]['plat'] = 1
    add(s, 'collerette', grille(lambda u, v: ((.0165 + .024 * v) * np.cos(u * TAU), (.0150 + .022 * v) * np.sin(u * TAU), .2530 + .0052 * v * np.sin(u * TAU * 15) + .0030 * np.sin(np.pi * v)), 180, 9, 1), de, 420, .9, 0, solid=.0006); s.parts[-1]['plat'] = 1
    # manteau : velours cramoisi, plis lourds, traîne derrière
    vl = nt.M('velours'); g = vl.step(vl.noise(16, 5), .35, .7); q = vl.mix(g, (.085, .008, .012), (.190, .020, .026)); q = vl.mix(vl.mul(vl.step(vl.point(), .52, .57), .75), q, (.34, .085, .075)); q = vl.mix(vl.mul(vl.step(vl.point(), .48, .42), .8), q, (.030, .004, .006)); q = vl.mix(vl.mul(vl.step(vl.noise(8, 6, .65), .58, .72), .5), q, (.10, .055, .045)); vl.bump(vl.noise(1000, 2), .3, .0006); vl = vl.out(q, .9)
    def ma(u, v, e=0.):
        a = np.pi * (-.5 + .235 + u * (2 - .47)); z = .247 * (1 - v) ** 1.05 + .0040; k = v ** .8; ar = np.sin(a) > 0; r = .050 + .058 * k + .052 * k ** 2 * max(0, np.sin(a)); pl = np.cos(a * 9 + .9 * np.sin(a * 2.3)) + .35 * np.cos(a * 17 + 1); r += .0105 * k * pl; r = max(r, .030 + .046 * v); x, y = (r + e) * np.cos(a) * .98, (r + e) * np.sin(a) * .92 + .004; return (x, y, z + .012 * (1 - v) * abs(np.cos(a)) * -1.0)
    n = 190; add(s, 'manteau', grille(ma, n, 40), vl, 1150, 1.05, 0, solid=.0022); s.parts[-1]['plat'] = 1
    # hermine : bord du manteau et pèlerine
    he = nt.M('hermine'); X = he.xyz(); q = he.mix(he.step(he.noise(40, 4), .3, .7), (.40, .36, .29), (.60, .57, .50)); vo = he.voro(58); q = he.mix(he.step(vo, .20, .13), q, (.018, .014, .012)); q = he.mix(he.mul(he.step(he.noise(10, 5), .5, .75), .5), q, (.24, .17, .10)); he.bump(he.noise(420, 3, stretch=(1, 1, .3)), .5, .0011); he = he.out(q, .95)
    def bande(f, nu, nv, w=.0065): return grille(f, nu, nv)
    bord = [np.array(ma(u, 1)) + [0, 0, .0065] for u in np.linspace(0, 1, 170)]; fo = lambda P, r, m_: (lambda Q: Q)(fil(P, r, m_)); VF = fil(bord, .0085, 10); velu(s, 'bordure', VF, touffes(VF, 9000, L=(.0030, .0055), w=.00045, seed=1, sens=(0, 0, -1), couche=.75), he, 620, 1, .0014, .006)
    for u in (0, 1): VF = fil([np.array(ma(u, v)) + [0, -.001, .001] for v in np.linspace(.10, .97, 40)], .0078, 10); velu(s, 'bordure', VF, touffes(VF, 2600, L=(.0030, .0055), w=.00045, seed=2 + u, sens=(0, 0, -1), couche=.75), he, 170, 1, .0014, .006)
    pe = lambda u, v: (lambda a, r: (r * np.cos(a) * 1.04, r * np.sin(a) * .90 + .003, .2525 - .050 * v ** 1.7 - .004 * v * np.cos(a * 7)))(np.pi * (-.5 + .10 + u * (2 - .20)), (.030 + .042 * np.sin(np.pi / 2 * min(1, v * 1.02)) + .0022 * v * np.cos(np.pi * (-.4 + u * 1.8) * 7))); VF = grille(pe, 96, 18); velu(s, 'pèlerine', VF, touffes(VF, 9000, L=(.0035, .0065), w=.0005, seed=7, sens=(0, 0, -1), couche=.8), he, 420, 1, .0014, .006)
    add(s, 'agrafe', coller(sphere((-.013, -.0440, .2330), (.0062, .0030, .0062), (18, 10)), sphere((.013, -.0440, .2330), (.0062, .0030, .0062), (18, 10))), og, 90, 1.1, 0); add(s, 'chaîne', fil(cloth_sm([(-.013, -.0462, .2330), (-.006, -.0500, .2260), (0, -.0515, .2240), (.006, -.0500, .2260), (.013, -.0462, .2330)], 16), .0013, 6), og, 40, .8, 0)
    # couronne : bandeau, huit fleurons, perles, pierres
    zc, rc = .2920, .0335; add(s, 'bandeau', tour([(rc - .0012, zc - .0010), (rc + .0012, zc - .0010), (rc + .0022, zc + .0010), (rc + .0010, zc + .0030), (rc + .0010, zc + .0090), (rc + .0022, zc + .0110), (rc + .0012, zc + .0128), (rc - .0012, zc + .0128), (rc - .0012, zc - .0010)], 64), og, 380, 1.1, 1)
    for i in range(8):
        a = TAU * (i + .5) / 8; M_ = rz(a - np.pi / 2 + np.pi); c_ = np.array([(rc + .0004) * np.cos(a), (rc + .0004) * np.sin(a), zc + .0120]); gr = i % 2 == 0; h = .0215 if gr else .0145; nu = 22; ou = [(-.0062, 0), (-.0050, .30), (-.0098, .46), (-.0085, .66), (-.0040, .60), (-.0036, .82), (0, 1), (.0036, .82), (.0040, .60), (.0085, .66), (.0098, .46), (.0050, .30), (.0062, 0)] if gr else [(-.0050, 0), (-.0032, .45), (-.0044, .70), (0, 1), (.0044, .70), (.0032, .45), (.0050, 0)]
        V = []; 
        for y in (-.0009, .0009): V += [c_ + M_ @ np.array([x, y - .0030 * t ** 2 * 1.0 * (1), h * t]) for x, t in ou]
        k = len(ou); add(s, 'fleuron', (np.array(V), [list(range(k)), [k + j for j in range(k)][::-1]] + [[j, k + j, k + (j + 1) % k, (j + 1) % k] for j in range(k)]), og, 48 if gr else 26, 1.1, 0); add(s, 'perle', sphere(c_ + M_ @ np.array([0, -.0032, h + .0018]), (.0024, .0024, .0024), (12, 8)), nt.plain('perle', (.62, .57, .48), .16, .1, .05), 26, 1, 0)
        pc = [(.38, .018, .024), (.018, .085, .30), (.020, .20, .075)][i % 3]; add(s, 'pierre', sphere(c_ + M_ @ np.array([0, -.0012, -.0062]) + np.array([np.cos(a), np.sin(a), 0]) * .0012, (.0034, .0034, .0026), (12, 8)), nt.plain('gemme%d' % (i % 3), pc, .06, .2, .05, 90), 30, 1.3, 0)
    add(s, 'coiffe', tour([(rc - .0014, zc + .010), (rc - .003, zc + .0180), (.022, zc + .0235), (.010, zc + .0245), (.00001, zc + .0240)], 32), vl, 90, .9, 1)
    fr = lambda V, d=0: face(V @ rz(.20).T, d); finir(s, [((.10, -.74, .32), (0, 0, .155)), ((-.55, -.46, .28), (0, 0, .155)), ((.45, .6, .32), (0, 0, .155)), ((.03, -.32, .33), (0, 0, .255))], .85, fr)
def epee():
    """épée de théâtre : lame ternie, garde dorée, poignée de cuir rouge filée d'or"""
    s = vide('o_epee'); og = metal('or', (.60, .39, .12), .24, (.15, .085, .028), .65); cu = cuir('cuir rouge', (.21, .026, .020), .44, .35); lam = nt.M('lame'); X = lam.xyz(); q = lam.mix(lam.step(lam.noise(30, 6, .65), .35, .72), (.40, .40, .39), (.20, .195, .19)); q = lam.mix(lam.mul(lam.step(lam.noise(14, 6, .7), .55, .70), .75), q, (.10, .062, .038)); su = lam.mul(lam.step(lam.add(X[0], lam.mul(lam.noise(22, 5), .12)), -.02, -.24), .85); q = lam.mix(su, q, (.020, .017, .016)); lam.bump(lam.noise(60, 4, stretch=(.06, 1, 1)), .2, .0008); lam = lam.out(q, lam.step(lam.noise(30, 6, .65), .35, .75, .24, .55)); lam['metal'] = 1
    # lame le long de -x, gorge au milieu
    L0, L1 = .035, -.330; n = 40; V = []
    for i in range(n + 1):
        t = i / n; x = L0 + (L1 - L0) * t; w = .0165 * (1 - .28 * t) * (1 if t < .86 else max(.02, 1 - ((t - .86) / .14) ** 1.7)); h = .0032 * (1 - .3 * t) * (1 if t < .93 else .75)
        for y, z in ((-1, 0), (-.55, .82), (-.26, .92), (-.16, .42), (.16, .42), (.26, .92), (.55, .82), (1, 0), (.55, -.82), (.26, -.92), (.16, -.42), (-.16, -.42), (-.26, -.92), (-.55, -.82)): V.append((x, y * w, z * h))
    k = 14; add(s, 'lame', (np.array(V), [[i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k] for i in range(n) for j in range(k)] + [list(range(k))]), lam, 360, 1.25, 0)
    # garde : bras courbes terminés en volute, écu au centre
    for e in (-1, 1):
        Q = cloth_sm([(.040, 0, 0), (.0400, e * .018, 0), (.0350, e * .040, 0), (.0260, e * .056, 0), (.0160, e * .062, 0), (.0105, e * .0570, 0), (.0140, e * .0510, 0)], 34); V, F = fil(Q, .0052, 12); i = np.repeat(np.arange(34), 12)[:len(V)]; r = 1.15 - .55 * i / 33; V = Q[i] + (V - Q[i]) * r[:, None]; add(s, 'garde', (V, F), og, 230, 1.1, 0); add(s, 'volute', sphere(Q[-1], (.0052, .0052, .0048), (14, 10)), og, 50, 1, 0); add(s, 'anneau', fil([Q[7] + vers(norm(Q[8] - Q[6])) @ np.array([.0062 * np.cos(a), .0062 * np.sin(a), 0]) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)], .0014, 6, True), og, 60, .8, 0)
    add(s, 'écusson', fondre([sphere((.040, 0, 0), (.0135, .0150, .0088)), sphere((.026, 0, 0), (.0110, .0085, .0060)), sphere((.052, 0, 0), (.0085, .0110, .0080))], .0012, 5), og, 200, 1.1, 0); add(s, 'pierre', sphere((.040, 0, .0078), (.0062, .0050, .0034), (16, 10)), nt.plain('grenat', (.34, .014, .020), .06, .25, .05, 90), 50, 1.4, 0); add(s, 'sertissure', fil([(.040 + .0068 * np.cos(a), .0056 * np.sin(a), .0084) for a in np.linspace(0, 2 * np.pi, 22, endpoint=False)], .0011, 6, True), og, 70, .9, 0)
    G0, G1 = .056, .132; V = []; n = 24; m_ = 18
    for i in range(n + 1): t = i / n; r = .0080 + .0022 * np.sin(np.pi * t) ; V += [(G0 + (G1 - G0) * t, r * 1.12 * np.cos(2 * np.pi * j / m_), r * .92 * np.sin(2 * np.pi * j / m_)) for j in range(m_)]
    add(s, 'poignée', (np.array(V), [[i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j] for i in range(n) for j in range(m_)]), cu, 220, 1.2, 1); H_ = []
    for i in range(190): t = i / 189; a = t * 2 * np.pi * 9; r = .0086 + .0022 * np.sin(np.pi * t); H_.append((G0 + .002 + (G1 - G0 - .004) * t, r * 1.12 * np.cos(a), r * .92 * np.sin(a)))
    add(s, 'filigrane', fil(H_, .0010, 5), og, 360, .8, 0)
    for x in (G0, G1): add(s, 'virole', fil([(x, .0098 * np.cos(a), .0082 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 22, endpoint=False)], .0021, 7, True), og, 90, .9, 0)
    add(s, 'pommeau', fondre([sphere((.148, 0, 0), (.0135, .0135, .0120)), sphere((.137, 0, 0), (.0080, .0085, .0075)), sphere((.1630, 0, 0), (.0050, .0050, .0045))], .0012, 4), og, 200, 1.1, 0)
    # tissu froissé dessous : elle repose dessus, penchée vers celui qui regarde
    ve = nt.M('velours'); g = ve.step(ve.noise(16, 5), .35, .7); q = ve.mix(g, (.022, .030, .060), (.050, .066, .125)); q = ve.mix(ve.mul(ve.step(ve.point(), .52, .57), .75), q, (.13, .16, .26)); q = ve.mix(ve.mul(ve.step(ve.point(), .48, .42), .8), q, (.008, .010, .020)); ve.bump(ve.noise(1000, 2), .3, .0006); ve = ve.out(q, .92)
    def dr(u, v): x, y = (u - .5) * .40, (v - .5) * .185; b = max(abs(u - .5) * 2, abs(v - .5) * 2); f_ = .0085 * np.sin(x * 34 + y * 22 + 1.2 * np.sin(y * 40)) + .0055 * np.sin(y * 74 - x * 21); z = .022 + .030 * (v) + f_ * .55 * (1 - max(0, b - .75) * 2); z = z * (1 - max(0, b - .70) / .30) ** .55 if b > .70 else z; return (x + .008 * np.sin(v * 13) * (abs(u - .5) * 2) ** 4, y + .009 * np.sin(u * 17) * (abs(v - .5) * 2) ** 4, max(z, .0012 + .0006 * np.sin(u * 40)))
    add(s, 'étoffe', grille(dr, 84, 44), ve, 900, .9, 0, solid=.0022); s.parts[-1]['plat'] = 1; T = rx(.17) @ rz(.10); u_ = np.array([.055, .004, .0555])
    for p_ in s.parts:
        if not p_['name'].startswith('étoffe'): o = p_['o']; bl.setcoords(o, bl.coords(o) @ T.T + u_)
    fr = lambda V, d=0: face(V @ rz(-.08).T, d); finir(s, [((.02, -.62, .42), (0, 0, .04)), ((-.52, -.34, .30), (0, 0, .04)), ((.4, .5, .34), (0, 0, .04)), ((.12, -.20, .20), (.12, .01, .06))], .85, fr)
def ciseaux():
    """les ciseaux d'argent, sur leur coussin"""
    s = vide('o_ciseaux'); ar = nt.M('argent'); X = ar.xyz(); q = ar.mix(ar.step(ar.noise(28, 6, .65), .35, .72), (.62, .61, .585), (.33, .32, .30)); q = ar.mix(ar.mul(ar.step(ar.point(), .485, .43), .85), q, (.045, .040, .036)); w_ = ar.wave(150, 9, 3, 1.4, dir='X'); gv = ar.mul(ar.step(w_, .42, .5), ar.step(X[1], -.012, -.022)); q = ar.mix(ar.mul(gv, .28), q, (.16, .150, .135)); ar.bump(ar.math('SUBTRACT', 1, gv), .4, .0005); ar.bump(ar.noise(80, 4), .10, .0008); ar = ar.out(q, ar.step(ar.noise(28, 6, .65), .35, .75, .16, .40)); ar['metal'] = 1; og = metal('or', (.60, .39, .12), .24, (.15, .085, .028), .65)
    def branche(e):
        V = []; n = 34; k = 8 # lame effilée, tranchant à l'intérieur
        for i in range(n + 1):
            t = i / n; y = -.004 + .108 * t; w = .0092 * (1 - t ** 1.5) + .0006; x0 = -.0040 * (1 - t) ; h = .0022 * (1 - .6 * t)
            for a, b in ((0, 0), (.25, .8), (.62, 1), (1, .55), (1, -.55), (.62, -1), (.25, -.9), (.02, -.5)): V.append((e * (x0 + a * w - .0010), y, b * h))
        L = [(np.array(V), [[i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k] for i in range(n) for j in range(k)] + [list(range(k)), [n * k + j for j in range(k)][::-1]])]
        P = cloth_sm([(e * .001, .006, 0), (e * .0002, -.012, 0), (-e * .0040, -.030, 0), (-e * .0085, -.046, 0), (-e * .0110, -.056, 0)], 24); V, F = fil(P, .0040, 12); i = np.repeat(np.arange(24), 12)[:len(V)]; r = 1.05 - .25 * np.sin(np.pi * i / 23) + .30 * np.exp(-((i / 23 - .62) / .07) ** 2) + .25 * np.exp(-((i / 23 - .40) / .05) ** 2); V = P[i] + (V - P[i]) * r[:, None] * [1.1, 1, .62]; L.append((V, F))
        c = np.array([-e * .0190, -.0785, 0]); an = [c + rz(-e * .20) @ np.array([.0165 * np.cos(a) * (1 + .06 * np.sin(a)), .0235 * np.sin(a), 0]) for a in np.linspace(0, 2 * np.pi, 48, endpoint=False)]; V, F = fil(an, .0034, 12, True); L.append((V, F))
        for a, r_ in ((1.75, .0052), (4.7, .0046), (0 if e < 0 else np.pi, .0040)): p = c + rz(-e * .20) @ np.array([.0185 * np.cos(a), .0262 * np.sin(a), 0]); L.append(sphere(p, (r_, r_, r_ * .72), (16, 10)))
        return L
    ou = .30
    for e, z in ((1, .0024), (-1, -.0024)):
        for j, VF in enumerate(branche(e)): V = np.asarray(VF[0]) @ rz(-e * ou).T + [0, 0, z]; add(s, 'branche', (V, VF[1]), ar, [150, 170, 330, 44, 40, 36][j], 1.2, 0 if j else 0)
    add(s, 'vis', sphere((0, 0, .0052), (.0048, .0048, .0022), (18, 9)), og, 60, 1, 0); V, F = boite(.0075, .0010, .0012, 0, 1, (0, 0, .0068)); add(s, 'fente', (V, F), nt.plain('noir', (.012, .010, .008), .8), 12, .8, 0)
    for p_ in s.parts: o = p_['o']; bl.setcoords(o, bl.coords(o) @ rx(.035).T @ rz(.12).T * .96 + [0, -.002, .0610])
    # coussin de velours, cordon doré, glands
    ve = nt.M('velours'); g = ve.step(ve.noise(14, 5), .35, .7); q = ve.mix(g, (.080, .008, .012), (.170, .018, .024)); q = ve.mix(ve.mul(ve.step(ve.point(), .52, .57), .7), q, (.32, .075, .070)); q = ve.mix(ve.mul(ve.step(ve.point(), .48, .42), .8), q, (.028, .004, .006)); ve.bump(ve.noise(1000, 2), .3, .0006); ve.bump(ve.noise(18, 4, dist=1), .35, .004); ve = ve.out(q, .9); w, d, h = .250, .215, .025
    def cs(u, v): a, b = u * 2 * np.pi, (v - .5) * np.pi; c_, s_ = np.cos(a), np.sin(a); R_ = lambda x: np.sign(x) * abs(x) ** .42; e = np.cos(b) ** .55; x, y = R_(c_) * w / 2 * e, R_(s_) * d / 2 * e; pin = 1 - .085 * (abs(s_ * c_) * 2) ** 0 * (1 - (abs(s_ * c_) * 2) ** 1.6) * e; cr = .0016 * np.sin(a * 16) * np.cos(b) ** 3; return (x * pin, y * pin, .032 + np.sin(b) * h * (1 - .22 * (abs(x / (w / 2)) ** 4 + abs(y / (d / 2)) ** 4) / 2) + cr - .0060 * np.exp(-(x * x + y * y) / .0040) * (b > 0))
    add(s, 'coussin', grille(cs, 96, 40, 1), ve, 620, 1, 0); s.parts[-1]['plat'] = 0; co = [cs(u, .5) for u in np.linspace(0, 1, 260, endpoint=False)]; T_ = [np.array(p) + np.array([0, 0, .0024 * np.sin(i * .9)]) + norm(np.array([p[0], p[1], 0])) * .0024 * np.cos(i * .9) for i, p in enumerate(co)]; add(s, 'cordon', fil(co, .0030, 7, True), og, 420, .8, 0); add(s, 'cordon', fil(T_, .0016, 5, True), og, 520, .7, 0)
    for sx in (-1, 1):
        for sy in (-1, 1): i = int((np.arctan2(sy, sx) / (2 * np.pi) % 1) * 260); c_ = np.array(co[i]); dd = norm(np.array([sx, sy, 0.])); p = c_ + dd * .007; add(s, 'gland', sphere(p, (.0062, .0062, .0062), (14, 10)), og, 44, .9, 0); V, F = tour([(.0050, 0), (.0062, .006), (.0074, .020), (.0078, .024), (.00001, .0238)], 18); V = V * (1 + .10 * np.sin(np.arctan2(V[:, 1:2], V[:, :1]) * 9) * [1, 1, 0]); add(s, 'gland', (V @ vers(norm(dd * 1.0 + [0, 0, -.75])).T + p, F), og, 90, .9, 0)
    T = rx(.38); V, F = boite(.16, .030, .050, .004, 2, (0, .070, -.062)); add(s, 'cale', (V, F), nt.wood('cale', (.215, .115, .055), (.075, .036, .018), .4, scale=22), 40, .7, 0); fr = lambda V, d=0: face(V @ T.T, d); finir(s, [((.02, -.50, .36), (0, 0, .04)), ((-.40, -.34, .28), (0, 0, .04)), ((.3, .42, .3), (0, 0, .04)), ((.02, -.20, .24), (0, 0, .05))], .85, fr)
F_ = dict(ours=ours, bateau=bateau, toupie=toupie, soldat=soldat, valise=valise, bague=bague, lettre=lettre, gourde=gourde, cloche=cloche, lampe=lampe, pic=pic, cage=cage, tete=tete, robe=robe, epee=epee, ciseaux=ciseaux)
if __name__ == '__main__':
    for n in sys.argv[1:]: F_[n]()

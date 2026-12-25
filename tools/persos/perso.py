"""Un personnage : corps, habits, chevelure -> maillage léger, une planche de texture (couleur, relief, brillance), squelette simple."""
import os, sys, json, base64, time, numpy as np, bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image
import mh, bl, cloth, nt
OUT = os.environ.get('OUT', '.'); TEX = int(os.environ.get('TEXN', 1024))
R = mh.rig(); N = {n: i for i, n in enumerate(R['names'])}; nb = len(N)
KEEP = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r', 'thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r']
SKIRT = ['sk_fl', 'sk_fr', 'sk_bl', 'sk_br']; ALL = R['names'] + SKIRT; NA = {n: i for i, n in enumerate(ALL)}
FING = ('thumb', 'index', 'middle', 'ring', 'pinky')
norm = lambda a: a / max(1e-9, np.linalg.norm(a))
def between(a, b):
    a, b = norm(a), norm(b); c = np.cross(a, b); s = np.linalg.norm(c); return np.eye(3) if s < 1e-7 else mh.rot(c, np.arctan2(s, a @ b))
def solve(H, T, aim, curl):
    """matrices locales : chaque os de `aim` est orienté vers une direction, les doigts sont repliés"""
    P = {}; A = [None] * nb
    for i, n in enumerate(R['names']):
        p = R['parent'][i]; Rp = np.eye(3) if p < 0 else A[p]; L = np.eye(3)
        if n in aim: d = Rp @ (T[i] - H[i]); L = Rp.T @ between(d, np.array(aim[n], float)) @ Rp
        f, e = n.split('_')[0], n[-1]
        if f in FING and e in curl:
            pal = np.cross(H[N['index_01_' + e]] - H[N['hand_' + e]], H[N['pinky_01_' + e]] - H[N['hand_' + e]]) * (-1 if e == 'l' else 1); pal = norm(pal); d = norm(T[i] - H[i]); k = curl[e]; k = k if isinstance(k, dict) else {'all': k}; j = int(n.split('_')[1]) - 1; q = k.get(f, k.get('all', .3)); q = q[j] if isinstance(q, (list, tuple)) else q
            if f == 'thumb': L = between(d, norm(d + pal * .75 * q + norm(H[N['middle_01_' + e]] - H[N['hand_' + e]]) * .55 * q + norm(H[N['pinky_01_' + e]] - H[N['index_01_' + e]]) * k.get('across', [0, 0, 0])[j]))
            else: L = mh.rot(norm(np.cross(d, pal)), q)
        P[n] = L; A[i] = Rp @ L
    return P
def smart(o, ang=66):
    bl.select(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(ang), island_margin=.002); bpy.ops.object.mode_set(mode='OBJECT')
def gris(path):
    """chevelure sans couleur (pour des cheveux gris)"""
    im = np.asarray(Image.open(path).convert('RGBA')).astype(float); l = im[..., :3] @ [.3, .6, .1]; k = im[..., 3] > 60; l = np.clip((l - l[k].min()) / max(1, np.percentile(l[k], 97) - l[k].min()) * 215 + 25, 0, 255); f = OUT + '/_gris_' + os.path.basename(path); Image.fromarray(np.dstack([l, l * .99, l * .97, im[..., 3]]).astype('uint8')).save(f); return f
class Perso:
    def __init__(s, name, body, aim=None, curl=None, arms=.30, legs=.055, fore=.28, lift=0):
        s.name = name; s.t0 = time.time(); bl.reset(); s.v = mh.body(**body); s.v[:, 1] -= s.v[mh.body_idx(), 1].min(); s.H, s.T = mh.joints(s.v); a = {}
        for e, k in (('l', 1), ('r', -1)): a.update({'upperarm_' + e: (k * arms, -.95, .02), 'lowerarm_' + e: (k * arms * .42, -.95, fore), 'hand_' + e: (k * .02, -.97, fore * .85), 'thigh_' + e: (k * legs, -1, .012), 'calf_' + e: (k * .012, -1, -.045), 'foot_' + e: s.T[N['foot_' + e]] - s.H[N['foot_' + e]]})
        a.update(aim or {}); s.P = solve(s.H, s.T, a, curl or {'l': .28, 'r': .28}); s.pv, s.J, s.M = mh.pose(s.v, R['w'], s.H, s.P); s.dy = -s.pv[mh.body_idx(), 1].min(); s.pv[:, 1] += s.dy; s.J[:, 1] += s.dy
        s.B = bl.B2(s.pv); s.JB = bl.B2(s.J); s.W = np.hstack([R['w'], np.zeros((len(R['w']), 4))]); s.dele = np.zeros(len(s.v), bool); s.parts = []; s.hair = None; s.top = s.B[mh.body_idx(), 2].max(); s.eye = s.B[mh.groupverts('joint-l-eye')].mean(0); s.F, s.FT = cloth.gfaces(['body']); s.extra = {}
    def log(s, *a): print(f'[{s.name} {time.time() - s.t0:5.1f}s]', *a, flush=True)
    def j(s, n): return s.JB[N[n]]
    # ---- pièces
    def part(s, name, v, F, W, mat, tris, uv=None, fuv=None, sub=0, solid=0, scale=1, disp=None, attr=None):
        """v : repère Blender"""
        o = bl.mesh(name, v, F, uv, fuv, mat, blender=True)
        for k, a in (attr or {}).items(): x = o.data.attributes.new(k, 'FLOAT', 'POINT'); x.data.foreach_set('value', np.asarray(a, np.float32))
        if sub:
            m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = sub; m.uv_smooth = 'PRESERVE_BOUNDARIES'
        if disp: # plis en relief : (texture nuages, force, échelle)
            t = bpy.data.textures.new('d', 'CLOUDS'); t.noise_scale = disp[1]; t.noise_depth = 3; m = o.modifiers.new('d', 'DISPLACE'); m.texture = t; m.strength = disp[0]; m.mid_level = .5; m.texture_coords = 'GLOBAL'
        if solid: m = o.modifiers.new('e', 'SOLIDIFY'); m.thickness = solid; m.offset = -1; m.use_rim_only = False
        P0 = np.asarray(v, float); W = np.asarray(W, float)
        if W.shape[1] == nb: W = np.hstack([W, np.zeros((len(W), 4))])
        if sub or solid or disp: bl.apply(o); W = cloth.near(P0, W, bl.coords(o))
        s.parts.append(dict(o=o, W=W, tris=tris, scale=scale, uv=uv is not None, name=name)); return o
    def mhc(s, name, mat=None, tris=2500, sub=1, kind='clothes', keep=None, hide=True, scale=1, inflate=0, pick=None, comp=None, attr=None, post=None, extend=None, solid=0):
        """habit MakeHuman. mat(chemin couleur, chemin relief) -> matière"""
        p = mh.proxy(kind, name); q = mh.fit(p, s.v); w = mh.proxyweights(p); q = mh.pose(q, w, s.H, s.P)[0]; q[:, 1] += s.dy; q = bl.B2(q); x = p['mats'][pick or 0]; d = f"{p['dir']}/{x['mapDiffuse']}"; n = f"{p['dir']}/{x['mapNormal']}" if x.get('mapNormal') else None
        if hide and len(p['dele']) == len(s.dele): s.dele |= p['dele'].astype(bool)
        F, FT = p['f'], p['ft']
        if comp: L = s.comps(name, kind); k = [i for i, f in enumerate(F) if L[f[0]] in comp]; F = [F[i] for i in k]; FT = [FT[i] for i in k]
        if keep is not None: k = [i for i, f in enumerate(F) if keep(q[f], f)]; F = [F[i] for i in k]; FT = [FT[i] for i in k]
        if inflate: q = q + cloth.vnormals(q, F) * inflate
        ix = np.unique(np.concatenate([np.array(f) for f in F])); m = -np.ones(len(q), int); m[ix] = np.arange(len(ix))
        V, F, w = q[ix], [list(m[f]) for f in F], np.hstack([w[ix], np.zeros((len(ix), 4))])
        if post: V = post(V, F, w)
        at = {k: f(V, w) for k, f in (attr or {}).items()}
        return s.part(name, V, F, w, mat(d, n) if mat else bl.pmat(name, tex=d, normal=n), tris, p['t'], FT, sub=sub, scale=scale, attr=at, solid=solid)
    def comps(s, name, kind='clothes'):
        """composantes connexes d'un habit : indices de sommets"""
        p = mh.proxy(kind, name); n = len(p['ref']); L = np.arange(n)
        def r(a):
            while L[a] != a: L[a] = L[L[a]]; a = L[a]
            return a
        for f in p['f']:
            for b in f[1:]: x, y = r(f[0]), r(b); L[x] = y
        c = np.array([r(i) for i in range(n)]); return c
    def skin(s, mat, tete=1700, mains=900, jambes=900, bras=700, where=None, sc=(2.0, 1.25, .8)):
        """peau visible, découpée par zone"""
        W = R['w']; hd = W[:, [N['head'], N['neck_01']]].sum(1); ha = W[:, [i for n, i in N.items() if n.startswith(('hand',) + FING)]].sum(1); ar = W[:, [i for n, i in N.items() if n.startswith(('lowerarm', 'upperarm'))]].sum(1)
        zone = {'tete': [], 'mains': [], 'bras': [], 'jambes': []}
        for i, f in enumerate(s.F):
            if s.dele[f].all(): continue
            c = s.B[f].mean(0)
            if where is not None and not where(c, f): continue
            k = 'tete' if hd[f].mean() > .3 or c[2] > s.j('neck_01')[2] - .05 and ar[f].mean() < .3 else 'mains' if ha[f].mean() > .5 else 'bras' if ar[f].mean() > .4 else 'jambes'; zone[k].append(i)
        t = mh.base()['t']
        for k, n, z in (('tete', tete, sc[0]), ('mains', mains, sc[1]), ('bras', bras, 1), ('jambes', jambes, sc[2])):
            if len(zone[k]) < 8: continue
            q, F, w = cloth.compact(s.B, [s.F[i] for i in zone[k]], s.W); at = {}
            if k == 'tete' and s.hair:
                from mathutils.kdtree import KDTree
                h = bl.coords(s.hair['o']); T = KDTree(len(h)); [T.insert(p, i) for i, p in enumerate(h)]; T.balance(); at['scalp'] = np.array([np.clip(1 - (T.find(p)[2] - .009) / .010, 0, 1) * (p[2] > s.eye[2] + .058 or p[1] > s.head()[0][1] - .01) for p in q])
            s.part(k, q, F, w, mat, n, t, [s.FT[i] for i in zone[k]], sub=1, scale=z, attr=at)
    def eyes(s, col='grey_eye', tris=170, mat=None):
        d = f"{mh.NPM}/proxies/eyes/Low-Poly/textures/{col}.png"; return s.mhc('Low-Poly', (lambda a, b: mat(d)) if mat else (lambda a, b: bl.pmat('oeil', tex=d, rough=.12)), tris, sub=1, kind='eyes', hide=False, scale=2.6)
    def hairs(s, name, tint=(1, 1, 1), cut=None, under=None, puff=0, extra=None, maxf=None, flat=None, grey=False):
        """chevelure en mèches transparentes : gardée telle quelle, avec sa propre image"""
        p = mh.proxy('hair', name); w = mh.proxyweights(p); q = mh.pose(mh.fit(p, s.v), w, s.H, s.P)[0]; q[:, 1] += s.dy; q = bl.B2(q); F, FT = p['f'], p['ft']
        if puff: c = s.head()[0]; d = q - c; q = c + d * (1 + puff)
        if flat: q = flat(q)
        if under is not None: zu = s.eye[2] + under; k = [i for i, f in enumerate(F) if q[f, 2].min() < zu - .16 * (q[f, 1].mean() - s.head()[0][1])]; F = [F[i] for i in k]; FT = [FT[i] for i in k]
        if cut: k = [i for i, f in enumerate(F) if cut(q[f])]; F = [F[i] for i in k]; FT = [FT[i] for i in k]
        ix = np.unique(np.concatenate([np.array(f) for f in F])); m = -np.ones(len(q), int); m[ix] = np.arange(len(ix)); d = f"{p['dir']}/{p['mats'][0]['mapDiffuse']}"
        if grey: d = gris(d); name = name + 'g'
        o = bl.mesh('cheveux', q[ix], [list(m[f]) for f in F], p['t'], FT, bl.pmat('cheveux', tex=d, alpha=True, tint=tint, rough=.55), blender=True)
        s.hair = dict(o=o, W=np.hstack([w[ix], np.zeros((len(ix), 4))]), img=d, tint=tint, name=name); return o
    # ---- repères de la tête
    def head(s):
        c = (s.eye * [0, 1, 1]) + [0, 0, 0]; i = np.where(R['w'][:, N['head']] > .8)[0]; i = np.intersect1d(i, mh.body_idx()); q = s.B[i]; c = np.array([0, (q[:, 1].min() + q[:, 1].max()) / 2 + .004, s.eye[2]]); return c, q
    def ring(s, z, pad=0, tilt=0, n=48, hair=True, h=.012):
        """contour de la tête (cheveux compris) à la hauteur z, tilt : penché vers l'arrière"""
        c, q = s.head()
        if hair and s.hair: q = np.vstack([q, bl.coords(s.hair['o'])])
        zz = z + (q[:, 1] - c[1]) * tilt; k = np.abs(q[:, 2] - zz) < h; q = q[k]; a = np.linspace(0, 2 * np.pi, n, endpoint=False); d = np.stack([np.cos(a), np.sin(a)], 1); r = (d @ (q[:, :2] - c[:2]).T); r = np.sort(r, 1)[:, -max(3, r.shape[1] // 60)]; f = np.fft.rfft(r); f[7:] = 0; r = np.fft.irfft(f, n) + pad; return c, a, d, r
    def rigid(s, n, bone='head'): w = np.zeros((n, nb + 4)); w[:, N[bone]] = 1; return w
    def lathe_hat(s, name, prof, mat, z, tilt=0, arc=None, pad=.004, n=48, tris=500, back=0, sub=1, hair=True, noise=0, top_round=1, solid=.003, bone='head', shift=(0, 0, 0), scale=1, disp=None):
        """chapeau : profil [(facteur du contour + ajout), hauteur]. prof : (k rayon, + mètres, dz)"""
        c, a, d, r = s.ring(z, pad, tilt, n, hair); V = []; rm = r.mean(); RN = np.random.RandomState(3)
        for k, ad, dz, rd in prof:
            rr = (r * (1 - rd) + rm * rd) * k + ad
            if noise: rr = rr + noise * np.interp(a, np.linspace(0, 6.3, 12), RN.randn(12), period=6.2832)
            p = c[:2] + d * rr[:, None]; zz = z + (p[:, 1] - c[1]) * tilt + dz + back * (p[:, 1] - c[1]); V.append(np.column_stack([p, zz]))
        F = []; m = len(prof)
        for i in range(m - 1):
            for j in range(n): F.append([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j])
        V = np.vstack(V)
        if arc: F = [f for f in F if arc(np.arctan2(V[f, 0].mean() - c[0], -(V[f, 1].mean() - c[1])))]
        if prof[-1][0] < .3: V = np.vstack([V, V[-n:].mean(0)]); F += [[(m - 1) * n + j, (m - 1) * n + (j + 1) % n, len(V) - 1] for j in range(n)]
        V = V + np.array(shift); return s.part(name, V, F, s.rigid(len(V), bone), mat, tris, sub=sub, solid=solid, scale=scale, disp=disp)
    # ---- assemblage
    def finish(s, tris_hair=None, ao=.75, normals=1.0, preview=None, vs=None):
        if os.environ.get('QUICK'): return s.views(preview + '_q', vs=vs)
        lo = []; s.log('pièces', [(p['name'], len(p['o'].data.vertices)) for p in s.parts])
        k = float(os.environ.get('LEGER', 1)); [p.update(tris=max(8, int(p['tris'] * k * (min(1 / k, 1.6) if p['name'] in ('visage', 'tete', 'chapeau', 'bicorne', 'mains') else 1)))) for p in s.parts] if k != 1 else None
        for p in s.parts:
            o = p['o']; bpy.context.view_layer.update(); L = o.copy(); L.data = o.data.copy(); L.name = 'L_' + p['name']; bpy.context.collection.objects.link(L); L.data.materials.clear(); m = L.modifiers.new('t', 'TRIANGULATE'); bl.apply(L); n = len(L.data.polygons)
            if n > p['tris']: m = L.modifiers.new('d', 'DECIMATE'); m.ratio = p['tris'] / n; m.use_collapse_triangulate = True; bl.apply(L)
            L.data.shade_smooth(); p['lo'] = L; lo.append(L)
            if not p['uv'] or not L.data.uv_layers:
                while L.data.uv_layers: L.data.uv_layers.remove(L.data.uv_layers[0])
                L.data.uv_layers.new(name='uv'); smart(L)
            s.density(L, p['scale'])
        for o in bpy.context.scene.objects: o.select_set(False)
        for L in lo: L.select_set(True)
        bpy.context.view_layer.objects.active = lo[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0045, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); s.log('allégé', sum(len(L.data.polygons) for L in lo), 'triangles')
        s.bake(ao); s.export(normals)
        if preview: s.show(preview, vs=vs)
    def density(s, L, k):
        """toutes les pièces à la même finesse, multipliée par k"""
        me = L.data; uv = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); vi = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); V = bl.coords(L); T = np.arange(len(me.loops)).reshape(-1, 3); key = {}; G = np.arange(len(me.loops))
        def r(a):
            while G[a] != a: G[a] = G[G[a]]; a = G[a]
            return a
        for t in T: G[r(t[1])] = r(t[0]); G[r(t[2])] = r(t[0])
        for i in range(len(vi)):
            q = (vi[i], round(uv[i][0], 5), round(uv[i][1], 5))
            if q in key: G[r(i)] = r(key[q])
            else: key[q] = i
        g = np.array([r(i) for i in range(len(G))]); a, b, c = V[vi[T[:, 0]]], V[vi[T[:, 1]]], V[vi[T[:, 2]]]; A3 = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; ua, ub, uc = uv[T[:, 0]], uv[T[:, 1]], uv[T[:, 2]]; A2 = np.abs((ub - ua)[:, 0] * (uc - ua)[:, 1] - (ub - ua)[:, 1] * (uc - ua)[:, 0]) / 2
        for u in np.unique(g):
            m = g == u; t = m[T[:, 0]]; f = np.sqrt(A3[t].sum() / max(1e-12, A2[t].sum())) * k; c0 = uv[m].mean(0); uv[m] = (uv[m] - c0) * f + c0
        me.uv_layers[0].data.foreach_set('uv', uv.ravel())
    def bake(s, ao):
        sc = bpy.context.scene; n = TEX * 2; im = {}; 
        for k in ('c', 'n', 'r', 'o'): im[k] = bpy.data.images.new(k, n, n, float_buffer=True, is_data=True); im[k].colorspace_settings.name = 'Non-Color'
        bm = bpy.data.materials.new('cuisson'); bm.use_nodes = True; t = bm.node_tree.nodes.new('ShaderNodeTexImage'); bm.node_tree.nodes.active = t
        for p in s.parts: p['lo'].data.materials.append(bm); p['lo'].hide_render = True
        sc.cycles.use_denoising = False; b = sc.render.bake; b.use_selected_to_active = True; b.cage_extrusion = .012; b.max_ray_distance = .05; b.margin = 6; b.use_clear = False; b.use_pass_direct = b.use_pass_indirect = False; b.use_pass_color = True
        if s.hair: s.hair['o'].hide_render = False
        for k, ty, sa in (('c', 'DIFFUSE', 1), ('r', 'ROUGHNESS', 1), ('n', 'NORMAL', 1), ('o', 'AO', 10)):
            t.image = im[k]; sc.cycles.samples = sa
            if ty == 'AO':
                if not sc.world: sc.world = bpy.data.worlds.new('w')
                sc.world.light_settings.distance = .07
            for p in s.parts:
                if ty == 'AO':
                    for q in s.parts: q['o'].hide_render = q['name'] in ('mains', 'gants') and q is not p

                p['lo'].hide_render = False; bl.select(p['o'], p['lo']); b.cage_extrusion = p.get('ext', .010); b.max_ray_distance = max(.05, p.get('ext', .010) + .04)
                try: bpy.ops.object.bake(type=ty)
                except RuntimeError as e: s.log('cuisson', p['name'], ty, str(e)[:120])
                p['lo'].hide_render = True
        for q in s.parts: q['o'].hide_render = False
        s.log('cuit'); A = {}
        for k in im: a = np.zeros(n * n * 4, np.float32); im[k].pixels.foreach_get(a); a = a.reshape(n, n, 4)[::-1, :, :3]; A[k] = a.reshape(TEX, 2, TEX, 2, 3).mean((1, 3))
        o = A['o'][..., :1]; o = np.clip(o, 0, 1) ** 1.1; c = A['c'] * (1 - ao + ao * o); c = np.clip(c, 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
        nn = A['n'] * 2 - 1; r = np.clip(A['r'][..., :1] / 1.25, .03, 1); nm = np.concatenate([(nn[..., :2] * .5 + .5), r], -1)
        s.tc = (c * 255 + .5).clip(0, 255).astype('uint8'); s.tn = (nm * 255 + .5).clip(0, 255).astype('uint8'); Image.fromarray(s.tc).save(f'{OUT}/{s.name}_c.webp', quality=84, method=6); Image.fromarray(s.tn).save(f'{OUT}/{s.name}_n.webp', quality=86, method=6)
    def geo(s, o, W):
        me = o.data; me.calc_loop_triangles(); V = bl.coords(o); vi = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); uv = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); nr = np.array([l.vector[:] for l in me.corner_normals]) if hasattr(me, 'corner_normals') else None; T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('loops', T)
        k, first, inv = np.unique(np.column_stack([vi, np.round(uv * 8192), np.round(nr * 60)]), axis=0, return_index=True, return_inverse=True); return V[vi[first]], nr[first], uv[first], W[vi[first]], inv.ravel()[T]
    def export(s, normals):
        G = []; 
        for p in s.parts: W = cloth.near(bl.coords(p['o']), p['W'], bl.coords(p['lo'])); G.append(s.geo(p['lo'], W))
        P, Nn, U, W = [np.concatenate([g[i] for g in G]) for i in range(4)]; o = 0; I = []
        for g in G: I.append(g[4] + o); o += len(g[0])
        I = np.concatenate(I); grp = [[0, len(I)]]
        if s.hair: g = s.geo(s.hair['o'], s.hair['W']); I = np.concatenate([I, g[4] + len(P)]); grp.append([grp[0][1], len(g[4])]); P, Nn, U, W = [np.concatenate([a, b]) for a, b in zip((P, Nn, U, W), g[:4])]
        W2 = np.zeros((len(W), len(KEEP) + 4)) # doigts, orteils, racine -> os gardés
        for i, n in enumerate(ALL):
            if n in KEEP: k = KEEP.index(n)
            elif n in SKIRT: k = len(KEEP) + SKIRT.index(n)
            elif n.startswith(FING): k = KEEP.index('hand_' + n[-1])
            elif n.startswith('ball'): k = KEEP.index('foot_' + n[-1])
            else: k = 0
            W2[:, k] += W[:, i]
        ix = np.argsort(-W2, 1)[:, :4]; w = np.take_along_axis(W2, ix, 1); w = w / np.maximum(w.sum(1, keepdims=True), 1e-9); wq = np.round(w * 255).astype(int); wq[:, 0] += 255 - wq.sum(1); ix = np.where(wq > 0, ix, 0)
        g3 = lambda a: np.stack([-a[:, 0], a[:, 2], a[:, 1]], 1); P = g3(P); Nn = g3(Nn); lo, hi = P.min(0), P.max(0); q = np.round((P - lo) / (hi - lo) * 65535).astype('<u2'); uq = np.round(np.clip(U, 0, 1) * 65535).astype('<u2'); nq = np.round(Nn * 127).astype('i1')
        J = {n: g3(s.JB[[N[n]]])[0].round(4).tolist() for n in KEEP}; sk = s.extra.get('skirt'); jw = J['pelvis']
        meta = dict(n=len(P), i=len(I), lo=lo.round(5).tolist(), hi=hi.round(5).tolist(), g=grp, j=[J[n] for n in KEEP], eye=g3(s.eye[None])[0].round(4).tolist(), top=round(float(s.top), 4), skirt=s.extra.get('skirt'), **s.extra.get('meta', {}))
        if s.hair: meta['hair'] = dict(t=s.hair['name'], c=[round(float(x), 3) for x in s.hair['tint']])
        raw = q.tobytes() + uq.tobytes() + nq.tobytes() + ix.astype('u1').tobytes() + wq.astype('u1').tobytes() + I.astype('<u2').tobytes(); meta['b'] = base64.b64encode(raw).decode(); json.dump(meta, open(f'{OUT}/{s.name}.json', 'w'), separators=(',', ':')); s.log('écrit', len(P), 'sommets', len(I) // 3, 'triangles', os.path.getsize(f'{OUT}/{s.name}.json') // 1024, 'Ko,', [os.path.getsize(f'{OUT}/{s.name}_{k}.webp') // 1024 for k in 'cn'], 'Ko')
    def show(s, path, low=True, **k):
        """aperçu du modèle léger tel qu'il sera dans le jeu"""
        for p in s.parts: p['o'].hide_render = low; p['lo'].hide_render = not low
        if low:
            Image.fromarray(s.tc).save(f'{OUT}/_{s.name}_c.png'); Image.fromarray(np.dstack([s.tn[..., :2], np.full(s.tn.shape[:2], 255, 'uint8')])).save(f'{OUT}/_{s.name}_n.png'); Image.fromarray((s.tn[..., 2] * 1.25).clip(0, 255).astype('uint8')).save(f'{OUT}/_{s.name}_r.png'); m = nt.M('leger'); c, _ = m.tex(f'{OUT}/_{s.name}_c.png'); r, _ = m.tex(f'{OUT}/_{s.name}_r.png', False); m.nmap(f'{OUT}/_{s.name}_n.png'); m.out(c, r)
            for p in s.parts: p['lo'].data.materials.clear(); p['lo'].data.materials.append(m.m)
        s.views(path, **k)
    def views(s, path, res=(420, 860), samples=16, vs=None):
        ims = []; h = s.top
        for i, (a, kind) in enumerate(vs or ([(0, 'v'), (.6, 'v'), (2.6, 'v')] if os.environ.get('TETE') else [(0, 'c'), (.7, 'c'), (3.4, 'c'), (.35, 'v')])):
            if kind == 'c': cam = (np.sin(a) * 4.4, -np.cos(a) * 4.4, h * .62); look = (0, 0, h * .5); lens = 56 * 1.75 / max(h, 1.2) * .92; rs = res
            else: d = .95; cam = (np.sin(a) * d, -np.cos(a) * d, s.eye[2] + .03); look = (0, -.03, s.eye[2] - .02); lens = 62; rs = (res[0] * 3 // 2, res[1])
            f = f'{path}_{i}.png'; bl.preview(f, res=rs, cam=cam, look=look, lens=lens, samples=samples); ims.append(Image.open(f).convert('RGB'))
        w = sum(i.width for i in ims); im = Image.new('RGB', (w, max(i.height for i in ims))); x = 0
        for i in ims: im.paste(i, (x, 0)); x += i.width
        im.save(path + '.jpg', quality=88); [os.remove(f'{path}_{i}.png') for i in range(len(ims))]; s.log('aperçu', path)

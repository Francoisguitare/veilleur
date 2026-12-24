"""Vêtements cousus à partir du collant de la forme de base, puis drapés par simulation."""
import numpy as np, bpy, mh, bl
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
def gfaces(names):
    b = mh.base(); k = np.isin(b['g'], names); return [f for f, q in zip(b['f'], k) if q], [f for f, q in zip(b['ft'], k) if q]
def vnormals(v, F):
    n = np.zeros_like(v)
    for f in F:
        a = v[f]; q = np.cross(a[2] - a[0], a[-1] - a[1]); n[f] += q
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def compact(v, F, *att):
    ix = np.unique(np.concatenate([np.array(f) for f in F])); m = -np.ones(len(v), int); m[ix] = np.arange(len(ix)); return (v[ix], [list(m[f]) for f in F], *[a[ix] for a in att])
def loops(F):
    """bords ouverts, chaînés"""
    E = {}
    for f in F:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]; k = (min(a, b), max(a, b)); E.setdefault(k, []).append((a, b))
    nx = {}
    for k, l in E.items():
        if len(l) == 1: nx[l[0][0]] = l[0][1]
    out = []
    while nx:
        s = next(iter(nx)); L = [s]; c = nx.pop(s)
        while c != s and c in nx: L.append(c); c = nx.pop(c)
        out.append(L)
    return out
def subdiv(v, F, W, n=1):
    """subdivision douce, avec les poids"""
    o = bl.mesh('_s', v, F, blender=True); m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n; m.boundary_smooth = 'PRESERVE_CORNERS'
    d = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(d).to_mesh(); q = np.zeros(len(e.vertices) * 3); e.vertices.foreach_get('co', q); q = q.reshape(-1, 3); G = [list(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o)
    return q, G, near(v, W, q)
def near(P, W, q, k=4):
    t = KDTree(len(P))
    for i, p in enumerate(P): t.insert(p, i)
    t.balance(); out = np.zeros((len(q), W.shape[1]))
    for i, p in enumerate(q):
        r = t.find_n(p, k); d = np.array([x[2] for x in r]); w = 1 / (d + 1e-4) ** 2; w /= w.sum(); out[i] = w @ W[[x[1] for x in r]]
    return out
def smoothw(F, W, n=8, mask=None, k=.6):
    """lisse les poids le long de l'étoffe"""
    N = len(W); I, J = [], []
    for f in F:
        for i in range(len(f)): I += [f[i], f[(i + 1) % len(f)]]; J += [f[(i + 1) % len(f)], f[i]]
    I = np.array(I); J = np.array(J); c = np.bincount(I, minlength=N)[:, None]
    for _ in range(n):
        S = np.zeros_like(W); np.add.at(S, I, W[J]); S = np.where(c > 0, S / np.maximum(c, 1), W); Q = W + (S - W) * k; W = Q if mask is None else np.where(mask[:, None], Q, W)
    return W
def lap(F, v, n=8, mask=None, k=.6): return smoothw(F, v, n, mask, k)
def drape(name, v, F, body, pin, frames=45, mass=.25, tension=12, bend=.4, shrink=-.04, air=1.5, selfc=True, thick=.004, gravity=1, quality=6):
    """v en repère Blender ; body : liste d'objets de collision ; pin : 0 libre … 1 cousu"""
    s = bpy.context.scene; o = bl.mesh(name, v, F, blender=True); g = o.vertex_groups.new(name='pin')
    for i, p in enumerate(pin):
        if p > 0: g.add([i], float(p), 'REPLACE')
    cols = []
    for b in body:
        m = b.modifiers.new('col', 'COLLISION'); b.collision.thickness_outer = thick; b.collision.thickness_inner = .02; b.collision.cloth_friction = 12; cols.append((b, m))
    c = o.modifiers.new('cloth', 'CLOTH'); q = c.settings; q.quality = quality; q.mass = mass; q.tension_stiffness = q.compression_stiffness = tension; q.shear_stiffness = tension * .4; q.bending_stiffness = bend; q.air_damping = air; q.vertex_group_mass = 'pin'; q.pin_stiffness = 1; q.shrink_min = shrink; q.shrink_max = shrink; q.effector_weights.gravity = gravity; q.tension_damping = q.compression_damping = 5
    k = c.collision_settings; k.use_collision = True; k.distance_min = thick; k.collision_quality = 3; k.use_self_collision = selfc; k.self_distance_min = thick * .8
    c.point_cache.frame_start = 1; c.point_cache.frame_end = frames; s.frame_start = 1; s.frame_end = frames
    for f in range(1, frames + 1): s.frame_set(f)
    out = bl.coords(o, True).copy(); bpy.data.objects.remove(o)
    for b, m in cols: b.modifiers.remove(m)
    s.frame_set(1); return out
def ring_down(v, F, W, L, n, dy, fl, wfn, wave=0, nw=9, seed=0):
    """prolonge le bord L vers le bas (repère Blender, z en haut) : n rangs, hauteur dy, évasement fl"""
    v = list(map(np.array, v)); W = list(W); F = list(F); c = np.mean([v[i] for i in L], 0); pr = L; z0 = [v[i][2] for i in L]; zm = np.mean(z0); R = np.random.RandomState(seed); ph = R.rand(4) * 6.28
    for k in range(1, n + 1):
        t = k / n; row = []
        for j, i in enumerate(L):
            p = v[i].copy(); d = p[:2] - c[:2]; a = np.arctan2(d[1], d[0]); r = 1 + fl * t + wave * t * (np.sin(a * nw + ph[0]) * .6 + np.sin(a * (nw * 1.7 // 1) + ph[1]) * .4); q = np.array([c[0] + d[0] * r, c[1] + d[1] * r, z0[j] + (zm - dy - z0[j]) * t]); v.append(q); W.append(wfn(q, t, W[i])); row.append(len(v) - 1)
        for j in range(len(L)): a, b = pr[j], pr[(j + 1) % len(L)]; F.append([b, a, row[j], row[(j + 1) % len(L)]])
        pr = row
    return np.array(v), F, np.array(W), pr

"""Bustes des portraits accrochés au mur : corps, habits et coiffures en 3D, éclairés comme dans un atelier de peintre.
python bustes.py nom [nom…]   ->  $TOILES/<nom>_f.png (yeux fermés) et <nom>_o.png (yeux ouverts), fond transparent. QUICK=1 : petit aperçu."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import perso, bmesh
from cast import *
from mathutils import Vector
TO = os.environ['TOILES'] + '/'; Q = bool(os.environ.get('QUICK')); RES = (330, 447) if Q else (768, 1040); SPP = 16 if Q else 64
TW = {'cou': 0., 'tete': 0., 'pench': 0., 'baisse': 0.}; _solve = perso.solve
def _tourne(H, T, aim, curl):
    P = _solve(H, T, aim, curl); y, x, z = (0, 1, 0), (1, 0, 0), (0, 0, 1)
    P['neck_01'] = mh.rot(y, TW['cou']) @ P['neck_01']; P['head'] = mh.rot(y, TW['tete']) @ mh.rot(x, TW['baisse']) @ mh.rot(z, TW['pench']) @ P['head']; return P
perso.solve = _tourne
import hashlib
_drape = cloth.drape
def _memo(name, v, F, body, pin, **k):
    h = hashlib.md5(np.round(np.asarray(v), 4).tobytes() + np.round(np.asarray(pin), 3).tobytes() + repr(sorted(k.items())).encode()).hexdigest()[:16]; f = TO + '_drap_' + h + '.npy'
    if os.path.exists(f): return np.load(f)
    q = _drape(name, v, F, body, pin, **k); np.save(f, q); return q
cloth.drape = _memo
CLOS = {'expression/units/caucasian/eye-left-closure': 1., 'expression/units/caucasian/eye-right-closure': 1.}
def les2(a, k): return {f'{d}/{s}-{a.split("/")[1]}': k for d in (a.split('/')[0],) for s in 'lr'}
BASE = {'torso/torso-scale-horiz-decr': .35, 'head/head-round': .25, **les2('cheek/cheek-volume-incr', .35), 'nose/nose-volume-decr': .35, 'nose/nose-scale-vert-decr': .25, 'nose/nose-point-up': .25, **les2('eyes/eye-scale-incr', .35), 'chin/chin-height-decr': .25, 'chin/chin-bones-decr': .3}
def peau(tex, brow, bt, tint, blush=.30, freckles=0, seed=0, ez=0, ex=0, y0=0, scalp=(.05, .035, .025), k=.75, thick=1):
    def extra(m, c):
        X = m.xyz(); 
        for e in (-1, 1): # joues roses
            d = m.add(m.math('POWER', m.math('SUBTRACT', X[0], e * ex * 1.28 + JX[0]), 2), m.math('POWER', m.math('SUBTRACT', X[2], ez - .034), 2)); c = m.mix(m.mul(m.math('EXPONENT', m.mul(d, -2600)), blush), c, (.62, .22, .17))
        n = m.math('EXPONENT', m.mul(m.add(m.math('POWER', m.math('SUBTRACT', X[0], JX[0]), 2), m.math('POWER', m.math('SUBTRACT', X[2], ez - .036), 2)), -9000)); c = m.mix(m.mul(n, blush * .6), c, (.62, .24, .19))
        if freckles: f = m.step(m.voro(260), .26, .12); f = m.mul(f, m.step(m.noise(60, 3), .45, .62)); g = m.math('EXPONENT', m.mul(m.math('POWER', m.math('SUBTRACT', X[2], ez - .024), 2), -900)); c = m.mix(m.mul(m.mul(f, g), freckles), c, (.36, .16, .08))
        return c
    m = nt.skin('peau', browed(tex, brow, bt, k=k, thick=thick), tint=tint, rough=.46, blotch=.10, blotchc=(.56, .30, .25), extra=extra, scalp=scalp); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Subsurface Weight'].default_value = .22; p.inputs['Subsurface Radius'].default_value = (.011, .0045, .0025); p.inputs['Subsurface Scale'].default_value = .55; p.inputs['Specular IOR Level'].default_value = .38; return m
JX = [0.]
def oeil(d): m = bl.pmat('oeil', tex=d, rough=.3, tint=(.62, .60, .58)); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Coat Weight'].default_value = 1; p.inputs['Coat Roughness'].default_value = .02; p.inputs['Coat IOR'].default_value = 1.5; return m
def regard(o, L, Rr, yaw, tw, baisse, zoom, dy, mid):
    q = bl.coords(o); d = 1.75 / zoom; cam = np.array([mid[0] + np.sin(yaw) * d, mid[1] + .03 - np.cos(yaw) * d, mid[2] - .092 + dy + .035]); y = tw[0] + tw[1]; g0 = np.array([np.sin(y) * np.cos(baisse), -np.cos(y) * np.cos(baisse), -np.sin(baisse)])
    for c in (L, Rr):
        k = np.linalg.norm(q - c, axis=1) < .02; g = norm(cam - c); a = np.cross(g0, g); an = np.arcsin(min(1, np.linalg.norm(a))); M_ = mh.rot(a, an * .92) if an > 1e-3 else np.eye(3); q[k] = (q[k] - c) @ M_.T + c
    bl.setcoords(o, q)
def cils(s, name='eyelashes02'):
    try: s.mhc(name, lambda a, b: bl.pmat('cils', tex=a, alpha=True, tint=(.12, .08, .06), rough=.6), 400, sub=1, kind='eyelashes', hide=False)
    except Exception as e: print('cils', e)
def noeud(s, c, n, up, L, w, mat, tails=.0, bone='head', depth=.35, name='noeud', seed=0):
    """nœud de ruban : deux boucles, un pli au centre, deux pans"""
    r = np.random.RandomState(seed); n = norm(np.array(n, float)); up = norm(np.array(up, float) - n * (np.array(up, float) @ n)); x = norm(np.cross(up, n)); c = np.array(c, float); V, F = [], []
    def add(g, nu, nv):
        o = len(V); V.extend(g); F.extend([[o + i * nv + j, o + (i + 1) * nv + j, o + (i + 1) * nv + j + 1, o + i * nv + j + 1] for i in range(nu - 1) for j in range(nv - 1)])
    for e in (-1, 1):
        g = []; nu, nv = 26, 9; tl = r.uniform(-.10, .10)
        for i in range(nu):
            t = i / (nu - 1) * 2 * np.pi; ox = L * .5 * (1 - np.cos(t)) ; oy = L * depth * np.sin(t) * (.35 + .65 * ox / L); W = w * (.34 + .66 * (ox / L) ** .6)
            for j in range(nv): v = j / (nv - 1) * 2 - 1; g.append(c + x * e * (ox * (1 - .08 * v * v)) + n * (oy + .004 + .0022 * np.sin(v * 9 + i * .3)) + up * (v * W * .5 + tl * ox - .10 * ox * ox / L))
        add(g, nu, nv)
    g = []
    for i in range(14):
        t = i / 13 * 2 * np.pi
        for j in range(5): v = j / 4 * 2 - 1; g.append(c + up * (np.sin(t) * w * .20) + n * (np.cos(t) * .008 + .006) + x * v * w * .17 * (1 + .15 * np.cos(t * 2)))
    add(g, 14, 5)
    if tails:
        for e in (-1, 1):
            g = []
            for i in range(16):
                t = i / 15
                for j in range(7): v = j / 6 * 2 - 1; g.append(c + x * e * (.004 + tails * .42 * t + .004 * np.sin(t * 6)) + x * v * w * (.16 + .26 * t) - up * (tails * t + (.012 * abs(v) if i == 15 else 0)) + n * (.004 + .006 * np.sin(t * 5 + v * 2 + e)))
            add(g, 16, 7)
    V = np.array(V); W = s.rigid(len(V), bone); return s.part(name, V, F, W, mat, 600, sub=2, solid=.0009)
def ruban(c, rough=.38):
    m = nt.M('ruban', rough); q = m.mix(m.step(m.noise(30, 3), .3, .7), tuple(x * .62 for x in c), c); q = m.mix(m.mul(m.step(m.point(), .47, .42), .6), q, tuple(x * .3 for x in c)); m.bump(m.noise(1400, 2), .1, .0004); return m.out(q, rough)
def toile_blanche(c=(.62, .59, .53)): m = nt.M('batiste', .8); q = m.mix(m.step(m.noise(16, 4), .3, .7), tuple(x * .82 for x in c), c); r = m.attr('r'); q = m.mix(m.mul(m.mul(m.step(r, .80, .84), m.step(r, .93, .89)), .35), q, tuple(x * .55 for x in c)); m.bump(m.noise(1100, 2), .12, .0005); m.bump(m.noise(40, 4), .25, .002); return m.out(q, .82)
def habit(s, mat, haut=.004, **k):
    hip = s.j('thigh_l')[2]; a = dict(flare=.04, ease=.007, cut=.12, wave=.02, rows=2, frames=18, mass=.3, tension=20, bend=.5, shrink=.01, collar=-.004, tris=2600, armease=.004, sleeve=.95, kmax=.2); a.update(k); robe(s, 'habit', mat, hip + .02, **a); q, fs, w = s.robe; c, _, zp = encolure(s); up = lambda p: p[:, 2] > zp(p[:, 1]) + haut; s.robe = (q, [f for f in fs if not up(q[f]).all()], w); o = s.parts[-1]['o']; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, c[1], zp(c[1]) + haut), plane_no=norm(np.array([0, -ENC[1], 1.])), clear_outer=True); b.to_mesh(o.data); b.free(); return s.robe
def boutons(s, n, z0, dz, mat, r=.006, x=0):
    q, fs, w = s.robe; T = surf(s, q, fs); zn = q[:, 2].max(); P = []
    for i in range(n):
        p, m = hit(T, (x, -1, zn - z0 - dz * i), (0, 1, 0), 2.); p is not None and P.append((p, m if m[1] < 0 else -m))
    P and bead(s, P, r, mat, 'boutons', 60 * n)
def buste(name, girl, ages, extra, dress, hair, htint, skin, brow, bt, eye, tint=(1, .97, .94), blush=.3, freckles=0, yaw=.30, tw=(.10, .12), pench=0, baisse=.02, zoom=1.13, dy=.026, weight=.22, under=None, hk={}, ouverts=((1,) if Q else (0, 1)), bthick=1, post=None, key=1., lens=85):
    global RES
    for o in ouverts:
        TW.update(cou=tw[0], tete=tw[1], pench=pench, baisse=baisse); ex = dict(BASE); [ex.__setitem__(k, ex.get(k, 0) + v) for k, v in extra.items()]
        if not o: ex.update(CLOS)
        np.random.seed(5); s = Perso(name, dict(gender=0 if girl else 1, ages=ages, weight=weight, muscle=.35, extra=ex), fore=.12, arms=.06); JX[0] = float(s.eye[0])
        # milieu du visage et écart des yeux dans la pose tournée
        L, Rr = s.B[mh.groupverts('joint-l-eye')].mean(0), s.B[mh.groupverts('joint-r-eye')].mean(0); mid = (L + Rr) / 2; half = np.linalg.norm(L - Rr) / 2; JX[0] = float(mid[0]); s.eye = mid * [0, 1, 1] + [half, 0, 0]
        ZC[:] = [mid[2], mid[1], mid[0]]; s.hairs(hair, htint, under=under, grey=True, **hk); p = s.hair['o'].data.materials[0].node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .62; p.inputs['Specular IOR Level'].default_value = .28; dress(s); hidebody(s, -1, neck=-.05); s.dele |= (R['w'][:, [i for n, i in N.items() if n.startswith(('hand', 'lowerarm') + FING)]].sum(1) > .4)
        s.skin(peau(skin, brow, bt, tint, blush, freckles, ez=mid[2], ex=half, scalp=tuple(x * .10 for x in htint), thick=bthick), tete=9999, mains=0, bras=0, jambes=0); o_ = s.mhc('Low-Poly', lambda a, b: oeil(f"{mh.NPM}/proxies/eyes/Low-Poly/textures/{eye}.png"), 400, sub=2, kind='eyes', hide=False); regard(o_, L, Rr, yaw, tw, baisse, zoom, dy, mid); cils(s)
        if post: post(s, mid, half)
        photo(TO + name + ('_o' if o else '_f') + ('_q' if Q else '') + '.png', s, mid, yaw, zoom, dy, key, lens, None if (not o or Q or 0 not in ouverts) else TO + name + '_f.png')
LUM = None
def photo(path, s, mid, yaw, zoom, dy, key=1., lens=85, base=None):
    sc = bpy.context.scene
    for o in [o for o in sc.objects if o.name.startswith('_')]: bpy.data.objects.remove(o)
    C = Vector((mid[0], mid[1] + .03, mid[2])); look = C + Vector((0, 0, -.092 + dy)); d = 1.75 / zoom; cam = look + Vector((np.sin(yaw) * d, -np.cos(yaw) * d, .035)); c = bpy.data.objects.new('_cam', bpy.data.cameras.new('_cam')); sc.collection.objects.link(c); c.location = cam; c.data.lens = lens; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 24; c.rotation_euler = (look - cam).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c
    f = lambda a: Vector((np.sin(yaw + a), -np.cos(yaw + a), 0))
    for p, e, col, sz in LUM(C, f) if LUM else [(C + f(-.95) * 1.25 + Vector((0, 0, .80)), 26 * key, (1, .87, .70), .55), (C + f(1.05) * 1.7 + Vector((0, 0, .10)), 3.2, (.80, .78, .85), 1.3), (C + f(2.55) * 1.2 + Vector((0, 0, .75)), 9, (1, .80, .58), .4), (C + f(-.1) * 1.9 + Vector((0, 0, .2)), 2.2, (1, .92, .84), .9)]:
        L = bpy.data.lights.new('_l', 'AREA'); L.energy = e; L.color = col; L.size = sz; o = bpy.data.objects.new('_l', L); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (C - p).to_track_quat('-Z', 'Y').to_euler()
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .010, .008, 1)
    r = sc.render; r.resolution_x, r.resolution_y = RES; r.resolution_percentage = 100; r.film_transparent = True; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35; r.filepath = path; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.use_border = bool(base); r.use_crop_to_border = False
    if base: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .18, .82, .50, .80
    bpy.ops.render.render(write_still=True)
    if base: # raccord doux avec la version aux yeux fermés
        a, b = np.asarray(Image.open(base)).astype(float), np.asarray(Image.open(path)).astype(float); h, w_ = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w_]; m_ = np.minimum(np.minimum((X / w_ - .18) / .05, (.82 - X / w_) / .05), np.minimum((Y / h - .20) / .04, (.50 - Y / h) / .04)).clip(0, 1)[..., None]; Image.fromarray((a * (1 - m_) + b * m_).round().astype('uint8')).save(path)
    s.log('peint', path)
# ---------------------------------------------------------------- les six enfants
NAVY, NOIR, BRUN, VERT, BORD = (.030, .036, .060), (.028, .026, .028), (.075, .045, .030), (.035, .055, .042), (.115, .022, .026)
def encolure(s):
    """plan de l'encolure : plus bas devant que derrière"""
    c = s.j('neck_01'); F0, _ = cloth.gfaces(['body']); hd = R['w'][:, [N['neck_01'], N['head'], N['spine_03'], N['clavicle_l'], N['clavicle_r']]].sum(1); B = BVHTree.FromPolygons([Vector(p) for p in s.B], [f for f in F0 if hd[f].mean() > .5]); return c, B, lambda y: c[2] + ENC[0] + ENC[1] * (y - c[1])
ENC = [.018, .42]
def col2(s, mat, side=.080, back=.072, front=.090, gap=.035, sq=2.4, lift=.0055, stand=.010, solid=.0022, cols=90, rows=12, wavy=0, nw=9, name='col', tris=900):
    """col plat : un petit pied autour du cou, puis la retombée posée sur l'habit"""
    q, fs, w = s.robe; T = surf(s, q, fs); c, B, zp = encolure(s); c = np.array([c[0], c[1] - .008, c[2]]); V, A = [], []
    for i in range(cols):
        u = i / (cols - 1); a = -np.pi / 2 + gap + (2 * np.pi - 2 * gap) * u; d = np.array([np.cos(a), np.sin(a)]); rn = []; z0 = zp(c[1] + d[1] * .045)
        for dz in (0, stand): h = B.ray_cast(Vector((c[0] + d[0] * .2, c[1] + d[1] * .2, z0 + dz)), Vector((-d[0], -d[1], 0)), .2); rn.append(.2 - h[3] if h[0] else .045)
        r0 = min(.075, max(rn)) + .0035; lim = (side, back if d[1] > 0 else front); ro = (abs(d[0] / lim[0]) ** sq + abs(d[1] / lim[1]) ** sq) ** (-1 / sq); ro = max(ro, r0 + .02); pts = [(r0, z0 - stand * .5), (r0 + .0006, z0 + stand), (r0 + .0032, z0 + stand * 1.25), (r0 + .0066, z0 + stand * 1.0)]; pr = z0 + stand
        for j in range(1, rows):
            t = j / (rows - 1); r = r0 + .0085 + (ro - r0 - .0085) * t; h, n = hit(T, (c[0] + d[0] * r, c[1] + d[1] * r, z0 + .3), (0, 0, -1), .7); z = (h[2] if h is not None else pr - .012) + lift + wavy * np.sin(i * 2 * np.pi * nw / cols * 2) * t * t; z = min(z, pr - .0006); z = max(z, pr - .022 * (ro - r0) / .05); pr = z; pts.append((r, z))
        V.append([[c[0] + d[0] * r, c[1] + d[1] * r, z] for r, z in pts]); A.append([0] * 3 + [j / (rows - 1) for j in range(rows)])
    V = np.array(V); m = V.shape[1]; V = ndimage.gaussian_filter(V, (1.8, .5, 0), mode='nearest')
    for _ in range(3): # jamais sous l'habit, même entre deux plis
        for i in range(cols):
            for j in range(4, m):
                zz = -9
                for ox, oy in ((0, 0), (.004, 0), (-.004, 0), (0, .004), (0, -.004)): h, n = hit(T, (V[i, j, 0] + ox, V[i, j, 1] + oy, c[2] + .3), (0, 0, -1), .7); zz = max(zz, h[2]) if h is not None else zz
                if zz > -9 and zz < c[2] + .04: V[i, j, 2] = max(V[i, j, 2], zz + lift * .75)
        V[:, 4:, 2] = ndimage.gaussian_filter(V[:, 4:, 2], (1.1, .6), mode='nearest')
    F = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(cols - 1) for j in range(m - 1)]; V = V.reshape(-1, 3); return s.part(name, V, F, cloth.near(q, w, V, 6), mat, tris, sub=2, solid=solid, attr={'r': np.array(A).ravel()})
def claudine(s, c=(.62, .59, .53), **k): return col2(s, toile_blanche(c), **k)
def d_lucie(s): habit(s, WOOL(BORD)); claudine(s); boutons(s, 4, .09, .045, nt.plain('nacre', (.55, .50, .42), .25), .0055)
def d_bastien(s):
    habit(s, WOOL(NOIR)); claudine(s, side=.080, back=.07, front=.080, gap=.07, sq=3.2); q = s.robe[0]; k = q[:, 2] > q[:, 2].max() - .012; c = q[k].mean(0); y = q[k][:, 1].min(); noeud(s, (c[0], y - .016, q[:, 2].max() - .022), (0, -1, .35), (0, 0, 1), .052, .040, ruban((.030, .032, .070), .42), tails=.075, bone='spine_03')
def d_margot(s): habit(s, WOOL(VERT)); claudine(s, side=.090, back=.08, front=.098, sq=2.0, wavy=.0018)
def d_remi(s): habit(s, nt.fabric('tricot', (.20, .115, .045), (.12, .065, .025), weave=260, folds=.25, wear=.3), haut=.014); claudine(s, (.40, .44, .48), side=.070, back=.06, front=.086, gap=.10, sq=4.5)
def d_agathe(s): habit(s, WOOL(NOIR)); claudine(s, (.58, .54, .46), side=.066, back=.060, front=.070, gap=.03, sq=2.1); q = s.robe[0]; T = surf(s, q, s.robe[1]); p, n = hit(T, (0, -1, q[:, 2].max() - .042), (0, 1, 0), 2.); bead(s, [(p + np.array([0, -.004, 0]), n if n[1] < 0 else -n)], .013, nt.plain('camée', (.60, .42, .34), .25), 'camée', 60); bead(s, [(p + np.array([0, -.002, 0]), n if n[1] < 0 else -n)], .017, GOLD('sertis'), 'sertis', 60, flat=.35)
def d_auguste(s):
    habit(s, WOOL((.62, .60, .55), rough=.9)); q, fs, w = s.robe; m = nt.M('col marin', .85); r = m.attr('r'); c = m.mix(m.step(m.noise(9, 4), .3, .7), (.020, .030, .075), (.034, .048, .110))
    for a in (.78, .86, .94): c = m.mix(m.mul(m.step(r, a - .018, a - .010), m.step(r, a + .018, a + .010)), c, (.60, .58, .52))
    m.bump(m.noise(900, 2), .12, .0006); col2(s, m.out(c, .85), side=.108, back=.13, front=.135, gap=.16, sq=4.5, solid=.003, rows=14); k = q[:, 2] > q[:, 2].max() - .012; T = surf(s, q, fs); p, n = hit(T, (0, -1, q[:, 2].max() - .115), (0, 1, 0), 2.); noeud(s, p + np.array([0, -.010, 0]), (0, -1, .2), (0, 0, 1), .058, .046, ruban((.030, .040, .095), .4), tails=.095, bone='spine_03')
def rub(c, d=(.62, -.35, .70), L=.062, w=.040, tails=.05):
    """ruban accroché à la chevelure, dans la direction d depuis le milieu de la tête"""
    def f(s, mid, h):
        o = s.hair['o']; me = o.data; T = BVHTree.FromPolygons([v.co for v in me.vertices], [list(p.vertices) for p in me.polygons]); c0 = Vector((mid[0], mid[1] + .085, mid[2] + .035)); dd = Vector(d).normalized(); h_ = T.ray_cast(c0 + dd * .4, -dd, .4); p = h_[0] if h_[0] else c0 + dd * .11; noeud(s, np.array(p) + np.array(dd) * .004, np.array(dd) * [1, 1.6, 1], (0, .25, 1), L, w, ruban(c, .55), tails=tails, name='ruban')
    return f
CARRE = lambda q: q[:, 2].mean() > ZC[0] - .100 and not (q[:, 1].mean() < ZC[1] + .030 and abs(q[:, 0].mean() - ZC[2]) < .062 and q[:, 2].mean() < ZC[0] + .022)
MECHE = lambda q: not (q[:, 1].mean() < ZC[1] + .036 and abs(q[:, 0].mean() - ZC[2]) < .058 and q[:, 2].mean() < ZC[0] + .030)
ZC = [0., 0., 0.]
PM = (1.06, 1.10, 1.14)
ENF = dict(
    lucie=lambda: buste('lucie', 1, {'child': .90, 'baby': .10}, {'head/head-oval': .3, 'nose/nose-scale-horiz-decr': .2, 'mouth/mouth-scale-horiz-decr': .2}, d_lucie, 'long01', (.30, .185, .095), F1, 'eyebrow009', (.26, .16, .10), 'bluegreen_eye', yaw=.34, tw=(.10, .14), pench=.05, blush=.34, post=rub((.24, .035, .045))),
    bastien=lambda: buste('bastien', 0, {'child': .95, 'baby': .05}, {'head/head-square': .25, 'chin/chin-width-incr': .2, **les2('ears/ear-wing-incr', .5)}, d_bastien, 'short04', (.075, .046, .030), M1, 'eyebrow010', (.10, .065, .045), 'brown_eye', yaw=-.30, tw=(-.08, -.12), blush=.24, tint=PM),
    margot=lambda: buste('margot', 1, {'child': .80, 'baby': .20}, {'head/head-round': .4, **les2('cheek/cheek-volume-incr', .3), 'nose/nose-point-up': .3}, d_margot, 'long2_alpha7', (.20, .080, .036), F1, 'eyebrow009', (.20, .10, .06), 'brown_eye', yaw=.10, tw=(.04, .05), baisse=.05, blush=.38, hk={'cut': CARRE}, post=rub((.05, .11, .085), (-.70, -.30, .62))),
    remi=lambda: buste('remi', 0, {'child': 1.}, {'head/head-rectangular': .3, 'nose/nose-scale-vert-incr': .35, **les2('ears/ear-wing-incr', .7), 'mouth/mouth-angles-down': .3}, d_remi, 'short01', (.42, .135, .040), M1, 'eyebrow010', (.38, .17, .07), 'green_eye', yaw=.30, tw=(.12, .10), blush=.30, freckles=.55, tint=PM),
    agathe=lambda: buste('agathe', 1, {'child': .80, 'young': .20}, {'head/head-oval': .6, 'head/head-fat-decr': .3, 'mouth/mouth-angles-down': .4, 'nose/nose-scale-vert-incr': .25}, d_agathe, 'Braid01', (.055, .036, .028), F1, 'eyebrow009', (.08, .055, .045), 'grey_eye', yaw=-.26, tw=(-.10, -.12), blush=.16, tint=(.98, .97, .97)),
    auguste=lambda: buste('auguste', 0, {'child': .78, 'baby': .22}, {'head/head-round': .3, **les2('cheek/cheek-volume-incr', .3), **les2('eyes/eye-scale-incr', .2)}, d_auguste, 'short02', (.56, .37, .17), M1, 'eyebrow009', (.42, .28, .15), 'blue_eye', yaw=.24, tw=(.08, .10), pench=-.05, blush=.30, zoom=1.12, dy=.016, tint=(1.10, 1.12, 1.16)))
if __name__ == '__main__':
    for n in sys.argv[1:]: ENF[n]()

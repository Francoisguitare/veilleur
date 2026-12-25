"""Vedettes des affiches, modèles des vieilles photographies et petites silhouettes des tableaux : les personnages du jeu, fond transparent.
python vedettes.py nom… -> $TOILES/v_<nom>.png   QUICK=1 : aperçu"""
import bustes, cast, grands, perso, sys, os, bpy, numpy as np
from bustes import *; from grands import *
CAP = {}; perso.Perso.finish = lambda s, **k: CAP.__setitem__('s', s); TO = bustes.TO; Q = bustes.Q
def milieu(s): L, Rr = s.B[mh.groupverts('joint-l-eye')].mean(0), s.B[mh.groupverts('joint-r-eye')].mean(0); return (L + Rr) / 2
def ote(s, *noms):
    for p in [p for p in s.parts if p['name'] in noms]: bpy.data.objects.remove(p['o']); s.parts.remove(p)
def pose(cou=0, tete=0, pench=0, baisse=0): bustes.TW.update(cou=cou, tete=tete, pench=pench, baisse=baisse)
def gros(nom, s, yaw=0, zoom=1., dy=.0, key=1., lens=85, lum=None, res=None):
    bustes.LUM = lum; bustes.SPP = 14 if Q else 44; bustes.RES = tuple(int(x * (.42 if Q else 1)) for x in (res or (768, 1040))); photo(TO + 'v_' + nom + ('_q' if Q else '') + '.png', s, milieu(s), yaw, zoom, dy, key, lens)
def plein(nom, s, yaw=np.pi, el=.10, h=1.78, res=(560, 900), key=1., contre=1.):
    """en pied, caméra sans perspective ; yaw = pi : de dos"""
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in [o for o in sc.objects if o.name.startswith('_')]]; C = Vector((0, 0, h * .485)); d = Vector((np.sin(yaw) * np.cos(el), -np.cos(yaw) * np.cos(el), np.sin(el))); c = bpy.data.objects.new('_cam', bpy.data.cameras.new('_cam')); sc.collection.objects.link(c); c.data.type = 'ORTHO'; c.data.sensor_fit = 'VERTICAL'; c.data.ortho_scale = h; c.location = C + d * 5; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; f = lambda a: Vector((np.sin(yaw + a), -np.cos(yaw + a), 0))
    for p, e, col, sz in [(C + f(-.7) * 2.6 + Vector((0, 0, 1.9)), 60 * key, (1, .97, .92), 1.4), (C + f(2.6) * 2.4 + Vector((0, 0, 1.0)), 150 * contre, (1, .95, .88), .8), (C + f(-2.5) * 2.4 + Vector((0, 0, .7)), 110 * contre, (1, .95, .88), .8)]:
        L = bpy.data.lights.new('_l', 'AREA'); L.energy = e; L.color = col; L.size = sz; o = bpy.data.objects.new('_l', L); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (C - p).to_track_quat('-Z', 'Y').to_euler()
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .10, .11, 1); k = .5 if Q else 1; r = sc.render; r.resolution_x, r.resolution_y = int(res[0] * k), int(res[1] * k); r.resolution_percentage = 100; r.film_transparent = True; r.use_border = False; sc.cycles.samples = 12 if Q else 40; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3; r.filepath = TO + 'v_' + nom + ('_q' if Q else '') + '.png'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True); s.log('peint', nom)
# ---- affiches
def couronne(s):
    ez = s.eye[2]; c, a, d, r = s.ring(ez + .046, .004, -.05, 96, False); V = []; z0 = ez + .040
    for z, k in ((0, .000), (.004, .003), (.014, .003), (.018, .001), (.030, .004), (1, .010)):
        for i in range(96): t = abs(((i / 96 * 8) % 1) * 2 - 1); zz = z if z < 1 else .034 + .036 * t ** 1.4; p = c[:2] + d[i] * (r[i] + k + .10 * max(0, zz - .03)); V.append([*p, z0 + zz - (p[1] - c[1]) * .05])
    F = [[i * 96 + j, i * 96 + (j + 1) % 96, (i + 1) * 96 + (j + 1) % 96, (i + 1) * 96 + j] for i in range(5) for j in range(96)]; V = np.array(V); s.part('couronne', V, F, s.rigid(len(V)), GOLD('or'), 1500, solid=.003); pts = [(V[5 * 96 + i] + [0, 0, .004], np.array([*d[i], 0])) for i in range(0, 96) if abs(((i / 96 * 8) % 1) * 2 - 1) > .97]; bead(s, pts, .0075, GOLD('billes'), 'billes', 600, flat=1); bead(s, [(V[4 * 96 + i] * [1, 1, 1] - [0, 0, .010], np.array([*d[i], 0])) for i in range(6, 96, 12)], .0065, nt.plain('rubis', (.42, .015, .02), .12), 'rubis', 500)
    s.lathe_hat('fond', [(1, -.004, .004, 0), (1, -.002, .030, 0), (.8, 0, .052, .4), (.4, 0, .062, .8), (.02, 0, .063, 1)], nt.fabric('velours rouge', (.20, .014, .022), folds=.5), z0, tilt=-.05, pad=.001, tris=400, hair=False)
def hermine(s, side=.20, front=.24):
    q, fs, w = s.robe; m = nt.M('hermine', .95); c = m.mix(m.step(m.noise(40, 5), .3, .7), (.42, .39, .33), (.68, .65, .58)); v = m.step(m.voro(26), .16, .10); c = m.mix(m.mul(v, .95), c, (.012, .010, .010)); m.bump(m.noise(300, 4), .6, .004); collar(s, q, fs, w, m.out(c, .95), side=side, back=.20, front=front, gap=.10, sq=2.4, lift=.014, solid=.012, tris=1100, rows=14, cols=84, wavy=.004, name='hermine')
def roi(): pose(cou=.06, tete=.10, pench=.05); pantin('roi', 0); s = CAP['s']; ote(s, 'bicorne', *[p['name'] for p in s.parts if p['name'].startswith(('corne', 'grelot', 'pointe'))]); print('parts', [p['name'] for p in s.parts]); couronne(s); hermine(s); gros('roi', s, .16, .92, -.030, 1.25)
def yeux_clos(fn): P0 = cast.Perso; cast.Perso = lambda n, b, *a, **k: P0(n, {**b, 'extra': {**b.get('extra', {}), **CLOS}}, *a, **k); fn(); cast.Perso = P0
def noyee(): pose(cou=.10, tete=.20, pench=.14, baisse=-.22); yeux_clos(lambda: noye('noyee', 1, 1)); s = CAP['s']; ote(s, 'algues'); print('parts', [p['name'] for p in s.parts]); gros('noyee', s, .30, .98, -.010, 1.3)
def pierrot():
    pose(cou=-.08, tete=-.14, pench=-.08, baisse=-.06); pantin('pierrot', 1, 3); s = CAP['s']; ez = s.eye[2]; m = nt.fabric('bandeau', (.030, .026, .030), folds=.9, rough=.7); s.lathe_hat('bandeau', [(1, .001, -.020, 0), (1, .0055, -.016, 0), (1, .0070, -.004, 0), (1, .0060, .006, 0), (1, .0055, .016, 0), (1, .001, .020, 0)], m, ez, tilt=.05, pad=.0035, tris=600, hair=False, n=80, noise=.0008); gros('pierrot', s, -.28, .98, -.010, 1.25)
def montreur(): pose(cou=.25, tete=.30, baisse=.22); b_montreur(); gros('montreur', CAP['s'], -1.05, .80, .010, 1.3, lum=lambda C, f: [(C + f(-1.7) * 1.4 + Vector((0, 0, .7)), 34, (1, .9, .75), .4), (C + f(1.9) * 1.5 + Vector((0, 0, .6)), 26, (1, .8, .6), .5), (C + f(.2) * 1.8, 2.5, (1, 1, 1), 1.)])
def invite(): pose(baisse=.05); b_directeur(); gros('invite', CAP['s'], .0, .86, .030, 1., lum=lambda C, f: [(C + f(-.25) * .62 + Vector((0, 0, -.42)), 7.5, (1, .78, .5), .10), (C + f(2.7) * 1.3 + Vector((0, 0, .75)), 16, (1, .85, .7), .4), (C + f(-2.7) * 1.3 + Vector((0, 0, .75)), 16, (.8, .8, 1), .4), (C + f(0) * 2.2 + Vector((0, 0, .5)), 2.4, (1, 1, 1), 1.2)])
def danse(nom, p, bras, seed=0): # pantins qui dansent, bras levés
    P0 = cast.Perso; cast.Perso = lambda n, b, **k: P0(n, b, aim=bras, **{**k, 'legs': .16}); pantin(nom, p, seed); cast.Perso = P0; plein(nom, CAP['s'], .25 if not p else -.25, .05, 1.42, (900, 900), 1.6, .6)
def danse_a(): danse('danse_a', 0, {'upperarm_l': (.95, .28, .05), 'lowerarm_l': (.75, .65, .10), 'hand_l': (.6, .8, .1), 'upperarm_r': (-.95, .22, .05), 'lowerarm_r': (-.8, .6, .10), 'hand_r': (-.6, .8, .1)})
def danse_b(): danse('danse_b', 1, {'upperarm_l': (.95, .15, .05), 'lowerarm_l': (.6, .8, .12), 'hand_l': (.4, .9, .1), 'upperarm_r': (-.95, .30, .05), 'lowerarm_r': (-.9, .42, .12), 'hand_r': (-.8, .6, .1)}, 3)
# ---- photographie du gardien
def gardien(): pose(cou=.10, tete=.10, baisse=.02); b_gardien(); s = CAP['s']; ote(s, 'algue'); gros('gardien', s, .26, .92, -.010, 1.25, lum=lambda C, f: [(C + f(-1.0) * 1.3 + Vector((0, 0, .7)), 30, (1, 1, 1), .5), (C + f(.9) * 1.9, 6, (1, 1, 1), 1.4), (C + f(2.6) * 1.2 + Vector((0, 0, .8)), 8, (1, 1, 1), .4)])
JOUR = lambda C, f: [(C + f(-.9) * 1.4 + Vector((0, 0, .9)), 30, (1, .95, .86), .30), (C + f(.6) * 1.8 + Vector((0, 0, .5)), 9, (.85, .92, 1), 1.6), (C + f(2.6) * 1.3 + Vector((0, 0, .8)), 12, (1, .93, .80), .4)]
SOUR = {'mouth/mouth-angles-up': .75, **les2('cheek/cheek-volume-incr', .35)}
def photo_enfant(*a, **k): bustes.LUM = JOUR; bustes.RES = (240, 325) if Q else (560, 758); bustes.SPP = 14 if Q else 40; buste(*a, ouverts=(1,), **k)
def chemise(c, col): return lambda s: (habit(s, nt.fabric('chemise', c, tuple(x * .6 for x in c), folds=.3), haut=.008), claudine(s, col, side=.066, back=.06, front=.080, gap=.10, sq=4.))
def rayures(s):
    m = nt.M('marinière', .85); q = m.mix(m.step(m.wave(24, 0, 0, dir='Z'), .52, .60), (.60, .58, .52), (.035, .05, .11)); m.bump(m.noise(900, 2), .12, .0005); habit(s, m.out(q, .85), haut=.012)
PH = dict(alix=lambda: photo_enfant('ph_alix', 1, {'child': .9, 'baby': .1}, {**SOUR, 'head/head-oval': .3}, rayures, 'long01', (.24, .15, .10), F1, 'eyebrow009', (.16, .10, .07), 'grey_eye', yaw=.10, tw=(.06, .10), pench=.08, baisse=.02, blush=.3, zoom=1.1),
    charlie=lambda: photo_enfant('ph_charlie', 0, {'child': 1.}, {**SOUR, 'head/head-square': .2, **les2('ears/ear-wing-incr', .5)}, chemise((.30, .10, .07), (.45, .42, .36)), 'short02', (.22, .14, .10), M1, 'eyebrow010', (.12, .08, .06), 'brown_eye', yaw=-.05, tw=(-.04, -.06), pench=-.05, blush=.3, freckles=.3, zoom=1.1, tint=PM),
    dominique=lambda: photo_enfant('ph_dominique', 1, {'child': .75, 'baby': .25}, {**SOUR, 'head/head-round': .3}, chemise((.10, .16, .10), (.55, .52, .46)), 'short01', (.50, .34, .20), F1, 'eyebrow009', (.36, .24, .14), 'blue_eye', yaw=-.15, tw=(-.10, -.12), pench=-.10, blush=.35, zoom=1.1))
# ---- petites silhouettes de dos pour les tableaux
def dos(nom, fn, yaw=np.pi, h=1.78, **k): pose(**k); fn(); plein(nom, CAP['s'], yaw, .08, h)
def bambin(nom, girl, c, hair, ht, col, h=1.40, age={'child': 1}):
    pose(baisse=-.10); s = corps(nom, girl, dict(age)); kn = s.j('calf_l')[2]; q, fs, w = manteau(s, WOOL(c), kn + .05, GOLD(), n=3, flare=.40); collar(s, q, fs, w, nt.fabric('col', col, folds=.4), side=.075, back=.085, front=.09, gap=.2, sq=3, lift=.006, solid=.005); jean(s, (.05, .045, .045), kn + .14); souliers(s, 'shoes01', (.06, .035, .025), .22, .5); hidebody(s, -1, neck=-.045); s.eye = np.array(s.eye); visage(s, girl, hair, ht); plein(nom, s, np.pi, .08, h)
V = dict(**PH, roi=roi, noyee=noyee, pierrot=pierrot, montreur=montreur, invite=invite, danse_a=danse_a, danse_b=danse_b, gardien=gardien,
    voyageuse=lambda: dos('voyageuse', j_groom_0, np.pi + .12), voyageur=lambda: dos('voyageur', j_groom_1, np.pi - .15), groom=lambda: dos('groom', groom, np.pi + .45, 1.62),
    petit_a=lambda: bambin('petit_a', 1, (.34, .035, .030), 'long01', (.20, .13, .10), (.05, .02, .02)), petit_b=lambda: bambin('petit_b', 0, (.035, .070, .170), 'short02', (.26, .18, .13), (.02, .03, .06)), petit_c=lambda: bambin('petit_c', 1, (.42, .30, .06), 'short01', (.50, .34, .20), (.20, .13, .03)))
if __name__ == '__main__':
    for n in sys.argv[1:]: V[n]()

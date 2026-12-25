"""Images des fenêtres d'énigme, modelées et photographiées : cadran de coffre (fond, peinture crème pour les chiffres, bouton moleté en six positions) et clavier de piano
(touches levées, puis enfoncées une sur deux). python enigmes.py cadran|touches ; SORTIE=dossier ; Q=1 : aperçu rapide"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np, bl, nt
from mathutils import Vector
from PIL import Image
Q = int(os.environ.get('Q', 0)); S = os.environ.get('SORTIE', '.') + '/'; PI = np.pi
def lathe(P, n=240, fr=None):
    A = np.linspace(0, 2 * PI, n, endpoint=False); V = [[r * (fr(a, r, z) if fr else 1) * np.cos(a), r * (fr(a, r, z) if fr else 1) * np.sin(a), z] for r, z in P for a in A]
    return np.array(V), [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(P) - 1) for i in range(n)]
def piece(nom, VF, mat, angle=32): o = bl.mesh(nom, VF[0], VF[1], blender=True, mat=mat); o.data.set_sharp_from_angle(angle=np.radians(angle)); return o
def bloc(P, bev=.03, seg=4):
    """solide convexe à partir de ses sommets, arêtes adoucies"""
    bm = bmesh.new(); [bm.verts.new(p) for p in P]; bmesh.ops.convex_hull(bm, input=list(bm.verts)); bmesh.ops.dissolve_limit(bm, angle_limit=.02, verts=list(bm.verts), edges=list(bm.edges))
    if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
    bm.verts.index_update(); V = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return V, F
pave = lambda x0, x1, y0, y1, z0, z1, **k: bloc([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], **k)
def lampe(p, c, e, col, t):
    L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.color = col; L.size = t; o = bpy.data.objects.new('l', L); bpy.context.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(c) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
def monde(c, k=1): s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = k
def photo(nom, res, ech, cam, look, spp, expo=0., transp=True):
    s = bpy.context.scene; o = bpy.data.objects.get('_cam')
    if not o: o = bpy.data.objects.new('_cam', bpy.data.cameras.new('_cam')); s.collection.objects.link(o)
    o.data.type = 'ORTHO'; o.data.ortho_scale = ech; o.location = cam; o.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; r = s.render; k = .5 if Q else 1; r.resolution_x, r.resolution_y = int(res[0] * k), int(res[1] * k); r.resolution_percentage = 100
    r.film_transparent = transp; s.cycles.samples = 24 if Q else spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = expo; r.filepath = S + nom + '.png'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True); print('photo', nom, flush=True)
def laiton(nom, c=(.70, .47, .17), rough=.26, tourne=0, use=.5, aniso=0):
    m = nt.M(nom); q = m.mix(m.mul(m.step(m.noise(5, 7, .68), .44, .70), use), c, (.20, .105, .035)); q = m.mix(m.mul(m.step(m.noise(38, 5, .7), .55, .78), .55), q, (.10, .055, .025)); q = m.mix(m.step(m.ao(.05), .30, .92), (.030, .018, .010), q)
    s = m.p.inputs; s['Metallic'].default_value = 1; m.bump(m.noise(60, 5), .10, .004); m.bump(m.noise(9, 3), .10, .02)
    if tourne: m.bump(m.wave(tourne, .25, 2, 3, dir='Z', kind='RINGS'), .22, .004)
    if aniso: s['Anisotropic'].default_value = aniso; t = m.n('Tangent', direction_type='RADIAL', axis='Z'); m.L.new(t.outputs[0], s['Tangent'])
    return m.out(q, m.step(m.noise(7, 6, .7), .35, .72, rough, rough + .30))
def cadran():
    bl.reset(); monde((.050, .042, .034)); lampe((-2.5, 2.8, 3.4), (0, 0, 0), 210, (1, .80, .56), 2.0); lampe((2.9, -.4, 2.6), (0, 0, 0), 26, (.62, .78, 1), 1.4); lampe((-.4, -3.0, 2.8), (0, 0, 0), 30, (1, .74, .50), 1.8); lampe((.9, 1.2, 4.6), (0, 0, 0), 24, (1, .86, .68), .7)
    la, to = laiton('laiton'), laiton('tourné', (.74, .51, .20), .24, 34, .35, .85); no = nt.M('émail'); d = no.step(no.noise(4, 6, .7), .52, .80); c = no.mix(no.mul(d, .55), (.0075, .0072, .0075), (.045, .036, .026)); c = no.mix(no.mul(no.step(no.noise(46, 5, .75), .66, .78), .6), c, (.16, .115, .060)); c = no.mix(no.step(no.ao(.08), .25, .9), (.003, .0025, .002), c); no.bump(no.noise(3, 3), .08, .03); no.p.inputs['Coat Weight'].default_value = .6; no.p.inputs['Coat Roughness'].default_value = .16; no = no.out(c, no.step(no.noise(12, 6, .7), .35, .7, .24, .46))
    cr = nt.M('crème'); c = cr.mix(cr.step(cr.noise(7, 6, .7), .35, .72), (.86, .75, .52), (.60, .47, .27)); cr.bump(cr.noise(40, 4), .12, .004); cr = cr.out(c, .48); ro = nt.M('rouge'); c = ro.mix(ro.step(ro.noise(16, 5, .7), .45, .7), (.62, .055, .018), (.30, .022, .010)); ro.p.inputs['Coat Weight'].default_value = .8; ro = ro.out(c, .30)
    piece('lunette', lathe([(.984, -.14), (.984, .050), (.990, .068), (1.004, .080), (1.030, .084), (1.052, .078), (1.064, .062), (1.070, .046), (1.086, .040), (1.150, .038), (1.168, .044), (1.180, .054), (1.196, .055), (1.212, .044), (1.220, .022), (1.222, -.14)]), la)
    for k in range(8):
        a = PI / 8 + k * PI / 4; c = np.array([np.cos(a) * 1.118, np.sin(a) * 1.118, .036]); V, F = lathe([(.026, 0), (.026, .008), (.022, .014), (.012, .0175), (.0004, .018)], 40); piece('vis', (V + c, F), la); f = .5 + k * 1.9; u, v = np.array([np.cos(f), np.sin(f), 0]) * .024, np.array([-np.sin(f), np.cos(f), 0]) * .0032; n = nt.M('fente'); n = n.out((.004, .003, .002), .9) if k == 0 else bpy.data.materials['fente']; piece('fente', (np.array([c + p + [0, 0, .0186] for p in (-u - v, u - v, u + v, -u + v)]), [[0, 1, 2, 3]]), n)
    piece('repère', bloc([(-.060, 1.150, z) for z in (.03, .070)] + [(.060, 1.150, z) for z in (.03, .070)] + [(0, 1.002, z) for z in (.05, .100)], .008, 3), ro)
    an = piece('anneau', lathe([(.982, -.14), (.982, -.006), (.976, .002), (.900, .022), (.760, .056), (.620, .088), (.606, .090), (.600, .080), (.600, -.05)]), no); piece('perle', lathe([(.602, .06), (.602, .094), (.594, .106), (.580, .110), (.566, .104), (.560, .090), (.560, .0)]), la)
    tri = lambda a: 2 * abs((a * 60 / (2 * PI)) % 1 - .5); dent = lambda a, r, z: 1 - .050 * tri(a) * np.clip((z - .085) / .03, 0, 1) * np.clip((.478 - z) / .035, 0, 1)
    B = [piece('bouton', lathe([(.552, .04), (.552, .085), (.540, .100), (.534, .120), (.515, .20), (.494, .29), (.474, .38), (.460, .440), (.452, .468), (.440, .486), (.424, .496), (.405, .500)], 960, dent), la, 50), piece('dessus', lathe([(.405, .500), (.392, .500), (.386, .494), (.380, .478), (.370, .474), (.355, .476), (.25, .492), (.13, .503), (.118, .500), (.112, .492), (.104, .492), (.098, .505), (.088, .520), (.060, .533), (.030, .539), (.0004, .541)], 360), to)]
    t = os.environ.get('SEUL', 'fcb'); vue = lambda e: ((0, 0, 6), (0, 1e-5, 0))
    if 'f' in t: photo('cadran', (520, 520), 2.50, *vue(0), 220, .25)
    if 'b' in t:
        for k in range(1 if Q else 6):
            for o in B: o.rotation_euler[2] = np.radians(-k)
            photo(f'bouton{k}', (244, 244), 1.12, *vue(0), 220, .25)
        for o in B: o.rotation_euler[2] = 0
    if 'c' in t: an.data.materials[0] = cr; photo('creme', (420, 420), 2.50, *vue(0), 96, .25)
def touches():
    bl.reset(); monde((.030, .027, .026)); iv = {}; TH = np.radians(50); L_ = 1.55
    for k, us in (('usé', 1), ('ivoire', 0)):
        m = nt.M(k); X = m.xyz(m.obj()); al = m.n('ObjectInfo').outputs['Random']; q = m.mix(m.step(m.noise(1.3, 5, .6), .32, .70), (.80, .68, .46), (.60, .46, .26)) if us else m.mix(m.step(m.noise(1.3, 5, .6), .32, .70), (.70, .61, .44), (.50, .40, .25)); q = m.hsv(q, .5, 1, m.step(al, 0, 1, .86, 1.10))
        f = m.noise(46, 5, .62, co=m.obj(), stretch=(1, .035, 1)); q = m.mix(m.mul(m.step(f, .46, .72), .34), q, (.40, .27, .13)); cx = m.math('SUBTRACT', m.math('FRACT', X[0]), .5); dy = m.mul(m.math('SUBTRACT', X[1], .66), .62); d = m.math('SQRT', m.add(m.mul(cx, cx), m.mul(dy, dy))); g = m.add(d, m.mul(m.math('SUBTRACT', m.noise(4, 5, .65), .5), .42))
        if us: q = m.mix(m.mul(m.step(g, .42, .12), .62), q, (.34, .235, .125)); q = m.mix(m.mul(m.step(m.noise(30, 5, .72), .60, .74), .7), q, (.17, .105, .055))
        q = m.mix(m.mul(m.step(m.noise(7, 6, .75), .56, .74), .45), q, (.26, .175, .095)); j = m.math('ABSOLUTE', m.math('SUBTRACT', X[1], L_ - .05)); q = m.mix(m.step(j, .014, .005), q, (.05, .030, .016)); q = m.mix(m.step(m.ao(.16), .15, .85), (.045, .026, .013), q)
        m.bump(m.noise(34, 4, stretch=(1, .05, 1)), .10, .006); m.bump(m.noise(3, 4), .12, .03); m.p.inputs['Coat Weight'].default_value = .25; m.p.inputs['Coat Roughness'].default_value = .22; m.p.inputs['Subsurface Weight'].default_value = .10; m.p.inputs['Subsurface Radius'].default_value = (.12, .07, .03); m.p.inputs['Subsurface Scale'].default_value = .4; iv[k] = m.out(q, m.step(m.noise(6, 5, .7), .35, .7, .30, .52))
    eb = nt.M('ébène'); q = eb.mix(eb.step(eb.noise(24, 5, .6, stretch=(1, .05, 1)), .42, .74), (.010, .0085, .0078), (.034, .024, .018)); q = eb.mix(eb.mul(eb.step(eb.noise(5, 6, .75), .56, .76), .5), q, (.075, .055, .040)); eb.bump(eb.noise(40, 4, stretch=(1, .05, 1)), .10, .006); eb.p.inputs['Coat Weight'].default_value = .4; eb = eb.out(q, eb.step(eb.noise(8, 5, .7), .35, .7, .22, .44)); bo = nt.wood('tilleul', (.36, .22, .11), (.20, .11, .05), .6, scale=1.2); ac = nt.wood('acajou', (.16, .055, .026), (.050, .017, .010), .30, scale=.8); fe = nt.fabric('feutre', (.20, .012, .014)) if False else nt.plain('feutre', (.16, .012, .014), .95, .4, .3, 60)
    K = {}
    for i in range(-3, 9):
        x = i; mi = iv['usé' if 0 <= i <= 4 else 'ivoire']; o = [piece('dessus', pave(x + .020, x + .980, -.045, 7, -.105, 0, bev=.026), mi, 50), piece('devant', pave(x + .030, x + .970, -.020, .05, -.90, -.108, bev=.012), mi, 50), piece('corps', pave(x + .036, x + .964, .0, 7, -1.1, -.108, bev=.01), bo, 50)]; K[i] = o
    for x in (-2, -1, 1, 2, 4, 5, 6, 8): piece('dièse', bloc([(x + e * .300, y, -.35) for e in (-1, 1) for y in (L_, 7)] + [(x + e * .292, L_ + .02, .02) for e in (-1, 1)] + [(x + e * .222, y, .50) for e in (-1, 1) for y in (L_ + .27, 7)], .050, 5), eb, 60)
    piece('barre', pave(-5, 11, -1.9, -.10, -1.6, -.80, bev=.05), ac, 50); piece('feutre', pave(-5, 11, -.09, 1, -1.5, -1.02, bev=.01), fe)
    lampe((-3.5, 7.5, 6.5), (2, .8, 0), 1050, (1, .78, .52), 2.2); lampe((8.5, 2.5, 5), (3, .8, 0), 130, (.62, .76, 1), 2.5); lampe((1.5, -6, 4.5), (2.5, .5, 0), 230, (1, .80, .58), 3.0)
    bas = lambda D: [setattr(o, 'rotation_euler', (np.radians(-2.5) if i in D else 0, 0, 0)) or setattr(o, 'location', (0, 0, -.385 if i in D else 0)) for i, O in K.items() for o in O]
    v0 = -.69; h = 2.75; c = v0 + h / 2; look = np.array([2.5, 0, 0]) + np.array([0, np.sin(TH), np.cos(TH)]) * c; cam = look + np.array([0, -np.cos(TH), np.sin(TH)]) * 14
    for nom, D in (('touches', ()), ('touches_a', (0, 2, 4)), ('touches_b', (1, 3))):
        if os.environ.get('SEUL') and os.environ['SEUL'] != nom: continue
        bas(D); photo(nom, (1404, 429), 9, cam, look, 160, .15, False)
globals()[sys.argv[1]]()

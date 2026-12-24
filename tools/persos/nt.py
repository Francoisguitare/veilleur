"""Matières procédurales : petit langage au-dessus des nœuds de Blender."""
import bpy, bl
class M:
    def __init__(s, name, rough=.8):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.N = s.m.node_tree.nodes; s.L = s.m.node_tree.links; s.p = s.N['Principled BSDF']; s.p.inputs['Roughness'].default_value = rough; s._co = None; s._n = None
    def n(s, t, **k):
        x = s.N.new('ShaderNode' + t)
        for a, b in k.items(): setattr(x, a, b)
        return x
    def set(s, sock, v):
        if v is None: return
        if isinstance(v, (int, float)): sock.default_value = v
        elif isinstance(v, (tuple, list)): sock.default_value = (*v, 1) if len(v) == 3 and len(sock.default_value) == 4 else v
        else: s.L.new(v, sock)
    @property
    def pos(s):
        if not s._co: s._co = s.n('NewGeometry').outputs['Position']
        return s._co
    def obj(s): return s.n('TexCoord').outputs['Object']
    def xyz(s, v=None): x = s.n('SeparateXYZ'); s.L.new(v or s.pos, x.inputs[0]); return x.outputs
    def noise(s, scale=8, detail=4, rough=.55, co=None, dist=0, stretch=None):
        t = s.n('TexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; t.inputs['Roughness'].default_value = rough; t.inputs['Distortion'].default_value = dist; c = co or s.pos
        if stretch: q = s.n('Mapping'); s.L.new(c, q.inputs[0]); q.inputs[3].default_value = stretch; c = q.outputs[0]
        s.L.new(c, t.inputs['Vector']); return t.outputs[0]
    def wave(s, scale=20, dist=0, detail=2, dscale=1, co=None, dir='X', kind='BANDS', profile='SIN'):
        t = s.n('TexWave', wave_type=kind, wave_profile=profile); 
        if kind == 'BANDS': t.bands_direction = dir
        else: t.rings_direction = dir
        t.inputs['Scale'].default_value = scale; t.inputs['Distortion'].default_value = dist; t.inputs['Detail'].default_value = detail; t.inputs['Detail Scale'].default_value = dscale; s.L.new(co or s.pos, t.inputs['Vector']); return t.outputs[1]
    def voro(s, scale=30, co=None, feat='F1'): t = s.n('TexVoronoi', feature=feat); t.inputs['Scale'].default_value = scale; s.L.new(co or s.pos, t.inputs['Vector']); return t.outputs['Distance']
    def step(s, v, a, b, lo=0, hi=1): r = s.n('MapRange', interpolation_type='SMOOTHSTEP'); s.set(r.inputs[0], v); r.inputs[1].default_value = a; r.inputs[2].default_value = b; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi; return r.outputs[0]
    def math(s, op, a, b=None): x = s.n('Math', operation=op); s.set(x.inputs[0], a); s.set(x.inputs[1], b); return x.outputs[0]
    def mul(s, a, b): return s.math('MULTIPLY', a, b)
    def add(s, a, b): return s.math('ADD', a, b)
    def mix(s, f, a, b, mode='MIX'): x = s.n('Mix', data_type='RGBA', blend_type=mode); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def hsv(s, c, h=.5, sat=1, v=1): x = s.n('HueSaturation'); x.inputs[0].default_value = h; x.inputs[1].default_value = sat; s.set(x.inputs[2], v); s.set(x.inputs[4], c); return x.outputs[0]
    def tex(s, path, srgb=True, uv=None): t = s.n('TexImage'); t.image = bl.img(path, srgb); uv and s.L.new(uv, t.inputs[0]); return t.outputs[0], t.outputs[1]
    def front(s, path, x0, x1, z0, z1, srgb=True, back=False):
        """image projetée de face"""
        X = s.xyz(); c = s.n('CombineXYZ'); a = s.math('DIVIDE', s.math('SUBTRACT', X[0], x0), x1 - x0); b = s.math('DIVIDE', s.math('SUBTRACT', X[2], z0), z1 - z0); s.L.new(a, c.inputs[0]); s.L.new(b, c.inputs[1]); t = s.n('TexImage', extension='CLIP'); t.image = bl.img(path, srgb); s.L.new(c.outputs[0], t.inputs[0]); nz = s.n('NewGeometry').outputs['Normal']; ny = s.xyz(nz)[1]; f = s.step(ny, .25, -.1) if not back else s.step(ny, -.25, .1); return t.outputs[0], s.mul(t.outputs[1], f)
    def attr(s, name): a = s.n('Attribute'); a.attribute_name = name; return a.outputs['Fac']
    def ao(s, d=.03): a = s.n('AmbientOcclusion', samples=8); a.inputs['Distance'].default_value = d; return a.outputs[1]
    def point(s): return s.n('NewGeometry').outputs['Pointiness']
    def bump(s, h, k=.3, d=.002): x = s.n('Bump'); x.inputs['Strength'].default_value = k; x.inputs['Distance'].default_value = d; s.L.new(h, x.inputs['Height']); s._n and s.L.new(s._n, x.inputs['Normal']); s._n = x.outputs[0]; return s
    def nmap(s, path, k=1): t = s.n('TexImage'); t.image = bl.img(path, False); x = s.n('NormalMap'); x.inputs[0].default_value = k; s.L.new(t.outputs[0], x.inputs[1]); s._n = x.outputs[0]; return s
    def out(s, col, rough=None, alpha=None): s.set(s.p.inputs['Base Color'], col); s.set(s.p.inputs['Roughness'], rough); s.set(s.p.inputs['Alpha'], alpha); s._n and s.L.new(s._n, s.p.inputs['Normal']); return s.m
# étoffes ----
def fabric(name, c, c2=None, rough=.88, wear=.35, dirt=None, hem=None, weave=900, folds=.0, wet=None, seed=0):
    """laine, coton : variation, usure claire sur les arêtes, crasse sombre dans les creux et en bas"""
    m = M(name); c2 = c2 or tuple(x * .62 for x in c); k = m.step(m.noise(5 + seed, 5), .32, .72); q = m.mix(k, c2, c); q = m.mix(m.mul(m.step(m.noise(38, 3), .5, .8), .35), q, tuple(min(1, x * 1.25 + .02) for x in c)); q = m.mix(m.mul(m.step(m.point(), .52, .60), wear), q, tuple(min(1, x * 1.5 + .06) for x in c)); q = m.mix(m.mul(m.step(m.point(), .48, .42), .55), q, tuple(x * .30 for x in c))
    if dirt: q = m.mix(m.mul(m.step(m.noise(9, 6, .65), .48, .70), dirt[1]), q, dirt[0])
    r = rough
    if hem: # (couleur, hauteur basse, hauteur haute, force)
        h = m.mul(m.step(m.add(m.xyz()[2], m.mul(m.noise(14, 5), .22)), hem[2] + .11, hem[1] + .11), hem[3]); q = m.mix(h, q, hem[0])
    if wet: r = m.step(m.noise(11, 4), .35, .7, wet, min(1, wet + .3))
    m.bump(m.noise(weave, 2), .10, .0006); m.bump(m.noise(60, 4), .22, .0014)
    if folds: m.bump(m.noise(13, 3, .5, dist=1.2), folds, .012)
    return m.out(q, r)
def knit(name, c, n=46, rough=.95):
    """tricot en côtes : bandes selon l'angle autour de la tête"""
    m = M(name); X = m.xyz(m.obj()); a = m.math('ARCTAN2', X[1], X[0]); w = m.math('SINE', m.mul(a, n)); row = m.math('SINE', m.add(m.mul(X[2], 1100), m.mul(m.math('ABSOLUTE', w), 1.5))); q = m.mix(m.step(w, -.9, .4), tuple(x * .42 for x in c), c); q = m.mix(m.mul(m.step(m.noise(60, 4), .45, .75), .4), q, tuple(min(1, x * 1.35 + .02) for x in c)); m.bump(w, .7, .003); m.bump(row, .25, .001); return m.out(q, rough)
def plain(name, c, rough=.5, var=.25, bump=.1, scale=30):
    m = M(name); q = m.mix(m.mul(m.step(m.noise(scale, 5), .35, .7), var), c, tuple(x * .5 for x in c)); m.bump(m.noise(scale * 4, 4), bump, .001); return m.out(q, rough)
def leather(name, c, rough=.45):
    m = M(name); q = m.mix(m.step(m.noise(14, 6), .35, .7), tuple(x * .45 for x in c), c); q = m.mix(m.mul(m.step(m.point(), .52, .58), .6), q, tuple(min(1, x * 1.9 + .05) for x in c)); m.bump(m.voro(420), .25, .0006); m.bump(m.noise(40, 5), .25, .002); return m.out(q, m.step(m.noise(30, 4), .3, .7, rough, rough + .3))
def metal(name, c, rough=.28, tarn=(.10, .07, .03), k=.5):
    m = M(name); q = m.mix(m.mul(m.step(m.noise(26, 6, .65), .42, .7), k), c, tarn); q = m.mix(m.mul(m.step(m.point(), .47, .42), .7), q, tuple(x * .25 for x in c)); m.bump(m.noise(80, 4), .12, .001); return m.out(q, m.step(m.noise(26, 6, .65), .35, .75, rough, .8))
def wood(name, c, dark, rough=.42, paint=None, scale=9, veins=.55):
    m = M(name); g = m.wave(scale * 2.2, 5, 4, 1.1, dir='Z', kind='RINGS'); g = m.add(m.mul(g, veins), 1 - veins); f = m.noise(90, 5, .6, stretch=(1, 1, .06)); q = m.mix(m.step(g, .15, .95), dark, c); q = m.mix(m.mul(m.step(f, .4, .75), .5), q, tuple(x * .45 for x in dark)); q = m.mix(m.mul(m.step(m.point(), .47, .41), .8), q, tuple(x * .2 for x in dark)); q = m.mix(m.mul(m.step(m.point(), .53, .60), .5), q, tuple(min(1, x * 1.4 + .04) for x in c)); m.bump(f, .35, .0012); m.bump(g, .12, .001)
    if paint: q = paint(m, q)
    return m.out(q, m.step(m.noise(20, 4), .35, .7, rough, rough + .25))
def skin(name, path, tint=(1, 1, 1), pale=0, palec=(.62, .60, .58), blotch=0, blotchc=(.35, .25, .28), dirt=None, rough=.52, extra=None, sat=1, val=1, scalp=(.05, .035, .025)):
    m = M(name); c, _ = m.tex(path); c = m.hsv(c, .5, sat, val); c = m.mix(1, c, tint, 'MULTIPLY')
    if pale: c = m.mix(pale, c, palec)
    if blotch: c = m.mix(m.mul(m.step(m.noise(16, 5, .6), .45, .72), blotch), c, blotchc)
    if dirt: c = m.mix(m.mul(m.step(m.noise(dirt[2] if len(dirt) > 2 else 13, 6, .65), .40, .66), dirt[1]), c, dirt[0])
    if extra: c = extra(m, c)
    c = m.mix(m.mul(m.attr('scalp'), .94), c, scalp)
    m.bump(m.noise(420, 3), .10, .0005); m.bump(m.voro(700), .10, .0004); return m.out(c, m.step(m.noise(40, 3), .3, .7, rough - .1, rough + .12))

def recol(name, c, mean=.25, rough=.85, dirt=None, hem=None, wear=.3, sat=0, wet=None, gloss=None, extra=None, gain=1, nk=1., gamma=1):
    """étoffe MakeHuman reteinte : garde plis et coutures, change la couleur"""
    def f(d, nn):
        m = M(name); t, _ = m.tex(d); g = m.hsv(t, .5, sat, gain / mean if sat == 0 else 1); q = m.mix(1, g, c, 'MULTIPLY') if sat == 0 else m.mix(1, g, c, 'MULTIPLY'); q = m.mix(m.mul(m.step(m.noise(7, 5), .4, .75), .30), q, tuple(x * .55 for x in c)); q = m.mix(m.mul(m.step(m.point(), .52, .60), wear), q, tuple(min(1, x * 1.6 + .05) for x in c))
        if dirt: q = m.mix(m.mul(m.step(m.noise(dirt[2] if len(dirt) > 2 else 9, 6, .65), .42, .68), dirt[1]), q, dirt[0])
        if hem: q = m.mix(m.mul(m.step(m.add(m.xyz()[2], m.mul(m.noise(14, 5), .22)), hem[2] + .11, hem[1] + .11), hem[3]), q, hem[0])
        if extra: q = extra(m, q)
        if nn: m.nmap(nn, nk)
        m.bump(m.noise(700, 2), .08, .0006); m.bump(m.noise(50, 4), .16, .0014); r = rough
        if wet is not None: r = m.step(m.noise(11, 4), .35, .7, wet, min(1, wet + .3))
        return m.out(q, r)
    return f

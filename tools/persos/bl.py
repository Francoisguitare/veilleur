"""Outils Blender : maillages, matières, rendu d'aperçu, simulation de tissu, cuisson des textures."""
import bpy, bmesh, numpy as np, os, math
from mathutils import Vector
B2 = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)       # MakeHuman -> Blender (z en haut, regarde vers -y)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'AUTO'; return s
def mesh(name, v, faces, uv=None, fuv=None, mat=None, blender=False):
    v = np.asarray(v, float); v = v if blender else B2(v); m = bpy.data.meshes.new(name); m.from_pydata(v.tolist(), [], [list(map(int, f)) for f in faces])
    if uv is not None:
        l = m.uv_layers.new(name='uv'); d = np.zeros((len(m.loops), 2)); k = 0
        for f in fuv:
            for q in f: d[k] = uv[q]; k += 1
        l.data.foreach_set('uv', d.ravel())
    m.validate(clean_customdata=False); m.update(); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); m.shade_smooth()
    if mat: m.materials.append(mat)
    return o
def coords(o, ev=False):
    if ev: d = bpy.context.evaluated_depsgraph_get(); m = o.evaluated_get(d).to_mesh()
    else: m = o.data
    a = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def setcoords(o, a): o.data.vertices.foreach_set('co', np.asarray(a, float).ravel()); o.data.update()
def img(path, srgb=True):
    i = bpy.data.images.load(path, check_existing=True); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return i
def select(*o):
    bpy.ops.object.select_all(action='DESELECT')
    for x in o: x.select_set(True)
    bpy.context.view_layer.objects.active = o[-1]
def apply(o):
    select(o); bpy.ops.object.convert(target='MESH')
def preview(path, targets=None, res=(700, 900), cam=(0, -4.2, 1.35), look=(0, 0, .95), lens=60, samples=24, lights=1, bg=.03):
    s = bpy.context.scene
    for o in [o for o in s.objects if o.name.startswith('_')]: bpy.data.objects.remove(o)
    c = bpy.data.objects.new('_cam', bpy.data.cameras.new('_cam')); s.collection.objects.link(c); c.location = cam; c.data.lens = lens; c.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
    if lights:
        for p, e, col, sz in [((1.8, -2.6, 2.6), 160, (1, .86, .7), .6), ((-2.4, -1.6, 1.8), 45, (.6, .75, 1), 1.2), ((-.6, 2.4, 2.6), 90, (.75, .85, 1), .5)]:
            L = bpy.data.lights.new('_l', 'AREA'); L.energy = e; L.color = col; L.size = sz; o = bpy.data.objects.new('_l', L); s.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(look) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    w = s.world or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (bg, bg, bg * 1.15, 1)
    s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 100; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.view_settings.view_transform = 'AgX'; s.render.filepath = path; s.render.image_settings.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; bpy.ops.render.render(write_still=True)
def pmat(name, color=None, tex=None, normal=None, rough=.7, alpha=False, tint=None, sss=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    if color: p.inputs['Base Color'].default_value = (*color, 1)
    if tex:
        t = N.new('ShaderNodeTexImage'); t.image = img(tex); src = t.outputs[0]
        if tint:
            x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*tint, 1); L.new(src, x.inputs[6]); src = x.outputs[2]
        L.new(src, p.inputs['Base Color'])
        if alpha: L.new(t.outputs[1], p.inputs['Alpha'])
    if normal:
        t = N.new('ShaderNodeTexImage'); t.image = img(normal, False); n = N.new('ShaderNodeNormalMap'); L.new(t.outputs[0], n.inputs[1]); L.new(n.outputs[0], p.inputs['Normal'])
    if sss: p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (.01, .004, .002); p.inputs['Subsurface Scale'].default_value = 1
    return m

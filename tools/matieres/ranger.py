# range les photos de matières sous des noms simples : photos/<nom>_{c,n,r,a,h}.png ; vérifie le sens du relief
# python3 -I ranger.py dossier_des_paquets  (paquets npm dépliés : t_enviro = aframe-enviropacks, t_mavro = com.mavrodiev.asset-library, t_fitout/p.tgz = fitout-assets)
import os, sys, base64, re, json, struct, io
import numpy as np
from PIL import Image
D = sys.argv[1].rstrip('/') + '/'; E = D + 't_enviro/package/asset/'; M = D + 't_mavro/package/Textures/'; O = os.path.dirname(os.path.abspath(__file__)) + '/photos/'; os.makedirs(O, exist_ok=True)
S = {}
def px(p): return np.asarray(Image.open(p))
for n in 'bark_brown_02 brown_planks_04 forrest_ground_03 mossy_rock rock_05 sandstone_cracks aerial_grass_rock'.split():
    b = E + n + '_2k_jpg/' + n; L = {f.lower(): f for f in os.listdir(E + n + '_2k_jpg')}; g = lambda k: (E + n + '_2k_jpg/' + L[(n + '_' + k + '_2k.jpg').lower()]) if (n + '_' + k + '_2k.jpg').lower() in L else None; S[n] = dict(c=g('diff'), n=g('nor'), r=g('rough'), a=g('ao'), h=g('disp'))
for n in 'Fabric026 Metal009 Metal035 Wood027 WoodFloor041'.split(): b = E + n + '_2K-JPG/' + n + '_2K_'; S[n] = dict(c=b + 'Color.jpg', n=b + 'Normal.jpg', r=b + 'Roughness.jpg', a=b + 'AmbientOcclusion.jpg' if os.path.exists(b + 'AmbientOcclusion.jpg') else None)
for n in 'plaster_grey_04 rock_face_03 rectangular_parquet large_floor_tiles_02 rocky_trail floor_tiles_08 old_linoleum_flooring_01 brown_mud_leaves_01 concrete_pavement_02 forrest_ground_01 coast_sand_01'.split():
    b = M + 'PolyHaven/' + n + '/' + n; S[n] = dict(c=b + '_diff_1k.jpg', n=b + '_nor_gl_1k.jpg', a=b + '_ao_1k.jpg', s=b + '_MetallicSmoothness.png', m=b + '_mask_1k.png')
for n in 'Bricks051 Bricks060 Concrete008 Concrete028 Concrete034 Carpet011 Fabric019 Fabric031 Marble012 Metal032 Metal041A PavingStones038 PaintedPlaster004 PaintedWood009C Rock020 Tiles132A Wallpaper002C Wood048'.split():
    b = M + 'ambientCG/' + n + '/' + n; S[n] = dict(c=b + '_1K-JPG_Color.jpg', n=b + '_1K-JPG_NormalGL.jpg', a=b + '_1K-JPG_AmbientOcclusion.jpg', s=b + '_MetallicSmoothness.png')
def sens(N): # une pente de vrai relief n'a pas de rotationnel : dit si V est « vers le haut »
    N = N[..., :3].astype('f4') / 127.5 - 1; z = np.maximum(N[..., 2], .2); p, q = -N[..., 0] / z, -N[..., 1] / z; p, q = p - p.mean(), q - q.mean(); dy = lambda a: np.roll(a, 1, 0) - np.roll(a, -1, 0); dx = lambda a: np.roll(a, -1, 1) - np.roll(a, 1, 1); return float(np.abs(dy(p) - dx(q)).mean()), float(np.abs(dy(p) + dx(q)).mean())
for n, d in S.items():
    if not os.path.exists(d['c']): print('absent', n); continue
    out = []; C = Image.open(d['c']).convert('RGB'); C.save(O + n + '_c.jpg', quality=96, subsampling=0); N = px(d['n']); 
    if N.dtype == np.uint16: N = (N >> 8).astype('u1')
    a, b = sens(N); gl = a <= b; N = N[..., :3].copy()
    if not gl: N[..., 1] = 255 - N[..., 1]
    Image.fromarray(N).save(O + n + '_n.png')
    if d.get('r') and os.path.exists(d['r']): Image.open(d['r']).convert('L').save(O + n + '_r.png'); out.append('r')
    elif d.get('s') and os.path.exists(d['s']): A = px(d['s']); Image.fromarray(255 - A[..., 3]).save(O + n + '_r.png'); out.append('r(lisse)')
    elif d.get('m') and os.path.exists(d['m']): A = px(d['m']); Image.fromarray(255 - A[..., 3]).save(O + n + '_r.png'); Image.fromarray(A[..., 1]).save(O + n + '_a.png'); Image.fromarray(A[..., 2]).save(O + n + '_h.png'); out.append('masque')
    if d.get('a') and os.path.exists(d['a']): Image.open(d['a']).convert('L').save(O + n + '_a.png'); out.append('a')
    if d.get('h') and os.path.exists(d['h']): Image.open(d['h']).convert('L').save(O + n + '_h.png'); out.append('h')
    print(n, C.size, 'haut' if gl else 'RETOURNÉ', round(a, 4), round(b, 4), *out)
# les matières empaquetées (glb en base64) : images webp à l'intérieur
F = D + 't_fitout/p.tgz'; import tarfile
T = tarfile.open(F); PH = dict(re.findall(r'\| ((?:floor|wall|fabric|timber)\.[\w-]+) \| material \|[^|]*\| https://polyhaven.com/a/(\w+)', T.extractfile('package/LICENSES.md').read().decode()))
for k, n in PH.items():
    s = T.extractfile('package/models/' + k + '.js').read().decode(); m = max(re.findall(r'[A-Za-z0-9+/=]{2000,}', s), key=len); g = base64.b64decode(m + '=' * (-len(m) % 4))
    if g[:4] != b'glTF': print(k, 'pas un glb', g[:8]); continue
    jl = struct.unpack('<I', g[12:16])[0]; J = json.loads(g[20:20 + jl]); bo = 20 + jl + 8; r = []
    mt = J['materials'][0]; tx = lambda t: J['textures'][t['index']].get('source', J['textures'][t['index']].get('extensions', {}).get('EXT_texture_webp', {}).get('source'))
    ids = {'c': mt['pbrMetallicRoughness'].get('baseColorTexture'), 'n': mt.get('normalTexture'), 'arm': mt['pbrMetallicRoughness'].get('metallicRoughnessTexture'), 'o': mt.get('occlusionTexture')}
    for q, t in ids.items():
        if not t: continue
        i = J['images'][tx(t)]; v = J['bufferViews'][i['bufferView']]; o = v.get('byteOffset', 0); im = Image.open(io.BytesIO(g[bo + o:bo + o + v['byteLength']])).convert('RGB'); A = np.asarray(im)
        if q == 'c': im.save(O + n + '_c.jpg', quality=96, subsampling=0)
        elif q == 'n': a, b = sens(A); A = A.copy(); A[..., 1] = A[..., 1] if a <= b else 255 - A[..., 1]; Image.fromarray(A).save(O + n + '_n.png'); r.append('haut' if a <= b else 'RETOURNÉ')
        elif q == 'arm': Image.fromarray(A[..., 1]).save(O + n + '_r.png')
        else: Image.fromarray(A[..., 0]).save(O + n + '_a.png')
        r.append(q + str(im.size[0]))
    print(k, n, *r)

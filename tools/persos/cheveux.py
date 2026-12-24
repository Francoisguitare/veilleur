"""Exporte les images de chevelures utilisées (MakeHuman, CC0) en webp transparent."""
import sys, json, os, glob
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; names = set()
for f in glob.glob(out + '/*.json'):
    h = json.load(open(f)).get('hair')
    if h: names.add(h['t'])
for n in sorted(names):
    if n.endswith('g'):
        p = glob.glob(f'{sys.argv[3]}/_gris_{n[:-1]}*.png'); im = Image.open(p[0]).convert('RGBA'); im = im.resize((512, 512), Image.LANCZOS) if im.width != 512 else im; im.save(f'{out}/h_{n}.webp', quality=82, method=6); print(n, 'gris'); continue
    d = f'{src}/proxies/hair/{n}'; p = [x for x in glob.glob(d + '/textures/*.png') + glob.glob(d + '/*.png') if 'diffuse' in x.lower() or 'hair' in x.lower() or True]
    m = json.load(open(glob.glob(d + '/*.json')[0])) if glob.glob(d + '/*.json') else {}
    print(n, p[:3]); im = Image.open(p[0]).convert('RGBA'); im = im.resize((512, 512), Image.LANCZOS) if im.width != 512 else im; im.save(f'{out}/h_{n}.webp', quality=82, method=6)

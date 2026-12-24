import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perso import *
s = Perso('x', dict(gender=1))
for c in ['male_casualsuit01','male_casualsuit03','male_casualsuit05','male_elegantsuit01','male_worksuit01','female_casualsuit01','female_elegantsuit01','shoes01','shoes02','shoes03','shoes04','shoes05','shoes06','fedora']:
    p = mh.proxy('clothes', c); L = s.comps(c); im = np.asarray(Image.open(f"{p['dir']}/{p['mats'][0]['mapDiffuse']}").convert('RGB')).astype(float) / 255; im = np.where(im <= .04, im / 12.92, ((im + .055) / 1.055) ** 2.4); h, w = im.shape[:2]; o = []
    for u in np.unique(L):
        ft = [f for g, f in zip(p['f'], p['ft']) if L[g[0]] == u]
        if len(ft) < 40: continue
        uv = p['t'][np.array([f[:3] for f in ft])].mean(1); q = im[np.clip(((1 - uv[:, 1]) * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)]; o.append((int(u), len(ft), q.mean(0).round(3).tolist()))
    print(c, [m['mapDiffuse'] for m in p['mats']][:3], o)

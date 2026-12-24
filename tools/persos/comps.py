import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perso import *
s = Perso('x', dict(gender=1))
for c in ['male_casualsuit01','male_casualsuit03','male_casualsuit05','male_casualsuit06','male_elegantsuit01','male_worksuit01','female_casualsuit01','female_elegantsuit01','shoes01','shoes03']:
    p = mh.proxy('clothes', c); q = mh.fit(p, s.v); L = s.comps(c); print(c)
    for u in np.unique(L):
        k = np.where(L == u)[0]; b = q[k]; t = np.unique(np.concatenate([np.array(ft) for f, ft in zip(p['f'], p['ft']) if L[f[0]] == u])); uv = p['t'][t]; print('   ', u, len(k), 'x', b[:, 0].min().round(2), b[:, 0].max().round(2), 'y', b[:, 1].min().round(2), b[:, 1].max().round(2), 'uv', uv.min(0).round(2), uv.max(0).round(2)) if len(k) > 30 else 0

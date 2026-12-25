"""Statue de la cour (acte 1) : femme voilée, mains jointes, tête penchée. Part du personnage modelé de Mme Orsel, posé puis taillé dans la pierre.
Écrit js/statue.js : positions, normales et triangles, sans image (la pierre vient de tex/calcaire)."""
import sys, os, base64, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('MDL', os.environ['OUT']); import figer; from figer import Pantin, norm, E, entre
s = Pantin('b_orsel'); F = s.F[:s.m['g'][0][1] // 3]
s.pose(sp1=(-.03, 0, 0), sp2=(-.05, 0, .01), sp3=(-.05, .02, .01), neck=(-.20, .03, .02), head=(-.34, .06, .05), thL=(.06, 0, 0), caL=(-.10, 0, 0))
main = []
for a, e in ((7, -1), (11, 1)):
    s.ik(a, (e * .028, 1.300 + .010 * e, -.245 - .010 * e), (e * 1., -.9, .15)); r = norm(s.J[a + 2] - s.J[a + 1]); s.fk(); u = np.array([-e * .38, .80, -.46]); G = entre(s.Q[a + 1] @ r, norm(u)) @ s.Q[a + 1]; s.R[a + 2] = s.Q[a + 1].T @ G; s.fk()
V, Nn = s.peau()
# le voile : nappe autour de la tête et des épaules, ouverte devant le visage, qui tombe dans le dos
hd = s.P[5] + s.Q[5] @ np.array([0, .10, .01]); top = V[(s.sw * (s.si == 5)).sum(1) > .5][:, 1].max(); na, nz = 52, 36; Zs = np.linspace(0, 1, nz); U = V[np.unique(F)]; s_ = np.linspace(-1, 1, na); front = s.P[5] + s.Q[5] @ (np.array(s.m['eye'][0] if np.ndim(s.m['eye']) == 2 else s.m['eye'], float) * [0, 1, 1] + [0, .050, 0] - s.J[5]); print('front', front.round(3), 'haut', top.round(3)); cen = lambda y: np.array([0, 0, np.interp(y, [1.2, 1.55, 1.75, top], [.02, -.01, hd[2], hd[2]])]); R = np.zeros((nz, na)); Y = np.zeros((nz, na)); bas = .86 + .16 * np.abs(s_) ** 1.5 # plus longue derrière
for j, t in enumerate(Zs ** 1.25): Y[j] = top + .010 - (top + .010 - bas) * t
k = np.clip((front[1] + .012 - Y[:, na // 2]) / .10, 0, 1); k = k * k * (3 - 2 * k); AA = (np.pi - (np.pi - 2.30) * k)[:, None] * s_[None]; AA = AA - np.sign(s_)[None] * .10 * np.clip((1.5 - Y) / .4, 0, 1) * np.abs(s_)[None] ** 3
for j in range(nz):
    for i in range(na):
        y = Y[j, i]; c = cen(y); q = U[np.abs(U[:, 1] - y) < .030] - c; an = np.arctan2(q[:, 0], q[:, 2]); d = np.hypot(q[:, 0], q[:, 2]); m = np.abs((an - AA[j, i] + np.pi) % (2 * np.pi) - np.pi) < .20; R[j, i] = d[m].max() if m.any() else 0
R = np.maximum.accumulate(np.where(R > 0, R, 0), 0) * .25 + np.where(R > 0, R, 0) * .75
for j in range(1, nz): R[j] = np.maximum(R[j], R[j - 1] - (.010 if Y[j].mean() > 1.5 else .003)) # l'étoffe ne rentre pas sous le menton
def flou(a, n):
    for _ in range(n): b = np.pad(a, 1, 'edge'); a = np.maximum(a, (b[:-2, 1:-1] + b[2:, 1:-1] + b[1:-1, :-2] + b[1:-1, 2:]) / 4) * .4 + .6 * (b[:-2, 1:-1] + b[2:, 1:-1] + b[1:-1, :-2] + b[1:-1, 2:]) / 4
    return a
R = np.maximum(flou(R, 7), R * .97) + .012; T_ = Zs[:, None] * np.ones(na); k = np.clip((T_ - .16) / .5, 0, 1); pl = np.sin(s_ * 21 + 1.6 * np.sin(s_ * 5) + T_ * 1.4) * .6 + np.sin(s_ * 37 + 2.2 * np.sin(s_ * 7 + 1)) * .4; R = R + k * (.012 + .016 * pl * (.4 + .6 * k)); dome = np.clip(T_ / .055, 0, 1) ** .5; R = R * dome
P = np.zeros((nz, na, 3))
for j in range(nz):
    for i in range(na): c = cen(Y[j, i]); P[j, i] = c + [np.sin(AA[j, i]) * R[j, i], Y[j, i] - c[1] * 0, np.cos(AA[j, i]) * R[j, i]]
P[..., 1] = Y; du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); nn = np.cross(du, dv); nn /= np.maximum(1e-9, np.linalg.norm(nn, axis=2, keepdims=True)); ref = P - np.array([0, 0, 0]); ref[..., 1] = 0; nn = nn * np.sign((nn * ref).sum(2).sum())
ep = .007; Vd, Vn = P.reshape(-1, 3), nn.reshape(-1, 3); G = lambda j, i: j * na + i; Q = []
for j in range(nz - 1):
    for i in range(na - 1): Q += [[G(j, i), G(j + 1, i), G(j + 1, i + 1)], [G(j, i), G(j + 1, i + 1), G(j, i + 1)]]
Q = np.array(Q); f0 = Q[len(Q) // 2]; sens = np.cross(Vd[f0[1]] - Vd[f0[0]], Vd[f0[2]] - Vd[f0[0]]) @ Vn[f0[0]] > 0; Q = Q if sens else Q[:, ::-1]; n = len(Vd)
bord = [G(j, 0) for j in range(nz)] + [G(nz - 1, i) for i in range(1, na)] + [G(j, na - 1) for j in range(nz - 2, -1, -1)]; L = [[a, b, n + b] for a, b in zip(bord, bord[1:])] + [[a, n + b, n + a] for a, b in zip(bord, bord[1:])]
VV = np.vstack([Vd, Vd - Vn * ep]); VN = np.vstack([Vn, -Vn]); FF = np.vstack([Q, Q[:, ::-1] + n, L, [l[::-1] for l in L]])
# tout réunir ; on retire ce que le voile cache
use = np.unique(F); mp = np.full(len(V), -1); mp[use] = np.arange(len(use)); W, WN, WF = V[use], Nn[use], mp[F]; o = len(W); PV = np.vstack([W, VV]); PN = np.vstack([WN, VN]); PF = np.vstack([WF, FF + o]); print('triangles', len(PF), 'sommets', len(PV), 'hauteur', PV[:, 1].min().round(3), PV[:, 1].max().round(3))
np.savez(os.environ['OUT'] + '/_statue.npz', V=PV, N=PN, F=PF)
if __name__ == '__main__':
    import bl, bpy, bmesh, json
    bl.reset(); me = bl.mesh('statue', PV, PF); bm = bmesh.new(); bm.from_mesh(me.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5); bm.to_mesh(me.data); bm.free()
    d = me.modifiers.new('d', 'DECIMATE'); d.ratio = float(os.environ.get('TRIS', 7000)) / len(me.data.polygons); bpy.context.view_layer.objects.active = me; me.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); me.data.shade_smooth(); m = bl.pmat('pierre', (.42, .39, .33), rough=.9); me.data.materials.append(m)
    C = bl.coords(me); no = np.array([v.normal[:] for v in me.data.vertices]); T = np.array([p.vertices[:] for p in me.data.polygons if len(p.vertices) == 3]); y0 = C[:, 2].min(); G = np.stack([-C[:, 0], C[:, 2] - y0, C[:, 1]], 1); H = np.stack([-no[:, 0], no[:, 2], no[:, 1]], 1) # repère du jeu, le devant vers +z
    lo, hi = G.min(0) - 1e-4, G.max(0) + 1e-4; raw = np.round((G - lo) / (hi - lo) * 65535).astype('<u2').tobytes() + T.astype('<u2').tobytes() + np.round(H * 127).astype('i1').tobytes()
    f0 = T[0]; print('sens', np.median(np.einsum('ij,ij->i', np.cross(G[T[:, 1]] - G[T[:, 0]], G[T[:, 2]] - G[T[:, 0]]), H[T].sum(1)) > 0), 'triangles', len(T), 'sommets', len(G), 'taille', (hi - lo).round(3))
    open(os.environ['JS'], 'w').write('/* statue de la cour, taillée par tools/persos/statue.py */\nexport const STATUE = ' + json.dumps(dict(n=len(G), i=int(T.size), lo=lo.round(5).tolist(), hi=hi.round(5).tolist(), b=base64.b64encode(raw).decode()), separators=(',', ':')) + ';\n'); print(os.path.getsize(os.environ['JS']) // 1024, 'Ko')
    from PIL import Image
    ims = []
    for k, (c, l) in enumerate([((0, 3.9, 1.3), (0, 0, 1.02)), ((-2.6, 2.7, 1.5), (0, 0, 1.02)), ((-.30, 1.25, 1.40), (0, .06, 1.50))]): f = os.environ['SHOTS'] + f'/_st{k}.png'; bl.preview(f, res=(420, 700), cam=c, look=l, lens=62, samples=8); ims.append(Image.open(f).convert('RGB'))
    S = Image.new('RGB', (1260, 700)); [S.paste(i, (k * 420, 0)) for k, i in enumerate(ims)]; S.save(os.environ['SHOTS'] + '/_statue.png')

"""Mobilier modelé : fauteuil de théâtre, livres, bocaux, cartons, meubles sous leur drap. python meubles.py nom [nom…]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from objets import *
import objets
def cloth_sm(P, n=26): from scipy.interpolate import splprep, splev; P = np.array(P, float); k, _ = splprep(P.T, s=0, k=min(3, len(P) - 1)); return np.array(splev(np.linspace(0, 1, n), k)).T
from lettres import pol
police = lambda k, t: pol({'plume': 'pinyon-script', 'chiffres': 'im-fell-dw-pica'}[k], t)
def saillie(s, e): s.parts[-1]['ext'] = e # relief dépassant de la forme légère : la cuisson part d'aussi loin
sg = lambda x, p: np.sign(x) * abs(x) ** p
def ndi(a): from scipy.ndimage import gaussian_filter1d; return gaussian_filter1d(a, 9, mode='nearest')
def velours(name, c, usure=.6):
    m = nt.M(name); q = m.mix(m.step(m.noise(5, 5), .35, .7), tuple(x * .50 for x in c), c); q = m.mix(m.mul(m.step(m.noise(38, 4), .45, .75), .35), q, tuple(x * .55 for x in c)); q = m.mix(m.mul(m.step(m.point(), .515, .57), usure), q, tuple(min(1, x * 1.9 + .03) for x in c)); q = m.mix(m.mul(m.step(m.point(), .485, .42), .85), q, tuple(x * .16 for x in c)); m.bump(m.noise(420, 2), .14, .0010); return m.out(q, .86)
def dorure(name='bois doré'):
    m = nt.M(name); q = m.mix(m.step(m.noise(7, 5), .35, .7), (.42, .245, .060), (.66, .43, .135)); q = m.mix(m.mul(m.step(m.point(), .53, .60), .6), q, (.24, .075, .035)); q = m.mix(m.mul(m.step(m.point(), .485, .42), .9), q, (.045, .024, .012)); e = m.step(m.noise(30, 6, .68), .62, .66); q = m.mix(m.mul(e, .7), q, (.20, .070, .035)); m.bump(m.noise(90, 4), .15, .0010); r = m.out(q, m.step(m.noise(20, 4), .3, .75, .30, .62)); r['metal'] = 1; return r
# ------------------------------------------------------------------ fauteuil d'orchestre, dossier vers +y
def fauteuil():
    s = vide('f_fauteuil'); ve = velours('velours', (.215, .014, .022)); do = dorure(); bo = nt.wood('acajou', (.145, .045, .022), (.050, .016, .010), .35, scale=6); fo = nt.metal('fonte', (.050, .046, .044), .5, (.09, .04, .02), .6)
    def O(a): c, t = np.cos(a), np.sin(a); h = sg(t, .72); return np.array([.288 * sg(c, .60) * (.93 + .07 * h), .735 + .315 * h + .048 * max(0, t) ** 3 * (1 - abs(c) ** 2)])
    inc = lambda V: (np.asarray(V) - [0, 0, .42]) @ rx(-.15).T + [0, .205, .42]
    B_ = [(x, z) for z, xs in ((.60, (-.12, .12)), (.735, (-.19, 0, .19)), (.87, (-.12, .12))) for x in xs]
    def dos(u, v):
        p = O(u * 2 * np.pi); c = np.array([0, .735]); q = c + (p - c) * v; y = -.012 - .058 * (1 - v ** 5) ** .5
        for bx, bz in B_: d = np.hypot(q[0] - bx, q[1] - bz); y += .026 * np.exp(-(d / .030) ** 1.4)
        return [q[0], y, q[1]]
    V, F = grille(dos, 110, 34, 1); add(s, 'dossier', (inc(V), F), ve, 300, 1, 0); saillie(s, .016); V, F = grille(lambda u, v: [*(O(u * 2 * np.pi) * [1, 0] + [0, 0])[:1] * v * 1., .030, .735 + (O(u * 2 * np.pi)[1] - .735) * v], 48, 3, 1); add(s, 'dos', (inc(V), [f[::-1] for f in F]), bo, 24, .4, 0)
    bt = None
    for bx, bz in B_: t = sphere((bx, -.049, bz), (.0125, .008, .0125), (14, 9)); bt = t if bt is None else coller(bt, t)
    add(s, 'boutons', (inc(bt[0]), bt[1]), ve, 60, 1, 0, dans='dossier')
    N_ = 220; P = [O(2 * np.pi * i / N_) for i in range(N_)]
    def cadre(u, v): i = u * N_; a = 2 * np.pi * u; p, q = O(a), O(a + .01); d = norm(q - p); n = np.array([d[1], -d[0]]); b = 2 * np.pi * v; r = .0205 * (1 + .14 * abs(np.sin(a * 21))); return [p[0] + n[0] * r * np.cos(b), -.006 + r * 1.25 * np.sin(b), p[1] + n[1] * r * np.cos(b)]
    V, F = grille(lambda v, u: cadre(u, v), 12, N_, 1); F += [[(N_ - 1) * 12 + i, (N_ - 1) * 12 + (i + 1) % 12, (i + 1) % 12, i] for i in range(12)]; add(s, 'cadre', (inc(V), F), do, 300, 1, 0)
    sh = None # coquille sculptée au sommet
    for i, a in enumerate(np.linspace(-1.15, 1.15, 9)): t = capsule((0, -.018, 1.085), (.078 * np.sin(a), -.014, 1.085 + .070 * np.cos(a)), .007, .0135, 10, 5); sh = t if sh is None else coller(sh, t)
    sh = coller(sh, sphere((0, -.024, 1.085), (.020, .014, .016), (14, 10))); add(s, 'coquille', (inc(sh[0]), sh[1]), do, 130, 1.2, 0)
    # assise bombée, ceinture de bois doré
    def ass(u, v): a, b = u * 2 * np.pi, (v - .5) * np.pi; c, t, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b); e = cb ** .34; return [.272 * sg(c, .42) * e, -.055 + .265 * sg(t, .42) * e, .405 + (.078 * sb ** .8 if sb > 0 else -.040 * (-sb) ** .5) + .010 * max(0, sb) * (1 - (c * e) ** 2)]
    add(s, 'assise', grille(ass, 70, 26, 1), ve, 170, 1, 0); add(s, 'ceinture', boite(.565, .52, .070, .012, 3, (0, -.050, .300)), do, 44, 1, 0); saillie(s, .012); fr = None
    for i in range(13): t = sphere((-.24 + i * .04, -.312, .335), (.013, .006, .013), (10, 7)); fr = t if fr is None else coller(fr, t)
    add(s, 'frise', fr, do, 60, 1, 0, dans='ceinture')
    for e in (-1, 1): # accoudoirs à crosse, manchette de velours, piètement de fonte
        x = e * .318; Q = cloth_sm([(x, .225, .640), (x, .10, .655), (x, -.08, .665), (x, -.215, .655), (x, -.262, .615), (x, -.250, .570), (x, -.215, .568)], 40); V, F = fil(Q, .021, 10); V[:, 0] = x + (V[:, 0] - x) * 1.35; add(s, 'bras', (V, F), do, 110, 1, 0); add(s, 'manchette', capsule((x, .12, .676), (x, -.14, .684), .026, .026, 14, 6), ve, 60, 1, 0); add(s, 'montant', fil(cloth_sm([(x, -.226, .585), (x, -.205, .50), (x, -.245, .40), (x, -.235, .30), (x, -.255, .16), (x, -.262, .02)], 24), .019, 8), do, 80, .8, 0); add(s, 'joue', boite(.018, .40, .30, .004, 1, (x, -.01, .345)), ve, 12, .7, 0); add(s, 'pied', boite(.040, .44, .345, .008, 1, (x, -.02, 0)), fo, 20, .5, 0)
    finir(s, [((.55, -1.7, 1.35), (0, 0, .56)), ((-1.3, -1.2, .9), (0, 0, .56)), ((0, -1.9, .8), (0, 0, .56)), ((.2, -.75, 1.05), (0, 0, .80))], .9, face, 46)
# ------------------------------------------------------------------ rangées de livres : 42 cm de long, dos vers -y
def livres(nom, seed):
    s = vide(nom); r = rs(seed); C = [(.150, .040, .022), (.045, .075, .045), (.040, .048, .085), (.205, .120, .045), (.085, .040, .022), (.110, .095, .070), (.030, .026, .026)]; cu = [objets.cuir(f'reliure{i}', c, .50, .55, .55, 900) for i, c in enumerate(C)]; do = metal('or fin', (.72, .50, .18), .34, (.20, .12, .05), .6); pa = nt.fabric('tranche', (.56, .49, .36), (.40, .33, .22), weave=1500, dirt=((.20, .14, .08), .5)); ti = nt.plain('pièce de titre', (.035, .020, .016), .5, .2, .1, 60); x = -.21; k = 0
    while x < .205:
        t = min(.21 - x, r.uniform(.018, .046)); h, d = r.uniform(.185, .300), r.uniform(.135, .185); penche = 0
        if t < .012: break
        if r.rand() < .16 and k: penche = r.choice([-1, 1]) * r.uniform(.10, .19)
        arc = min(.012, t * .30); pr = [(-t / 2 + t * u, -d / 2 - arc * np.sin(np.pi * u) + arc) for u in np.linspace(0, 1, 9)] + [(t / 2, d / 2), (-t / 2, d / 2)]; n = len(pr); V = [[px, py, z] for z in (0, h) for px, py in pr]; F = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n, 2 * n)), list(range(n))[::-1]]; ang = penche; w = t * np.cos(ang) + h * abs(np.sin(ang)); cx = x + w / 2; R = ry(ang); base = np.array([0, 0, t / 2 * abs(np.sin(ang))])
        r0 = r.uniform(-.012, .012); place = lambda V: (np.asarray(V, float) - [0, 0, h / 2]) @ R.T + np.array([cx, r0, h / 2 * np.cos(ang) + t / 2 * abs(np.sin(ang))]); c = r.randint(len(C)); nm = f'livre{k}'; V_ = place(V); add(s, nm, (V_, F[:8]), cu[c], 16, 1.75, 0); add(s, f'plats{k}', (V_, F[8:]), cu[c], 12, .42, 0); y0 = -d / 2 + arc; s.parts[-1]['base'] = (place([[a, b, z] for z in (0, h) for a, b in ((-t / 2, y0), (t / 2, y0), (t / 2, d / 2), (-t / 2, d / 2))]), [[1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]]); front = lambda u: -d / 2 + arc - arc * np.sin(np.pi * np.clip(u / t + .5, 0, 1))
        det = lambda VF, mat, tag: add(s, tag, (place(VF[0]), VF[1]), mat, 8, 1, 0, dans=nm)
        nerf = r.randint(3, 6); Z = np.linspace(h * .16, h * .86, nerf)
        for z in Z: # nerfs et filets d'or
            L = [(u, front(u) - .0004, z) for u in np.linspace(-t / 2 * .97, t / 2 * .97, 9)]; det(fil(L, .0021, 6), cu[c], 'nerf'); [det(fil([(a, b, zz + dz) for a, b, zz in L], .00042, 5), do, 'filet') for dz in (-.0040, .0040)]
        zt = (Z[-2] + Z[-1]) / 2; ht = (Z[-1] - Z[-2]) * .62; U = np.linspace(-t / 2 * .86, t / 2 * .86, 7); V2 = [[u, front(u) - .0006, zt + e * ht / 2] for e in (-1, 1) for u in U]; det((np.array(V2), [[i, i + 1, 8 + i, 7 + i] for i in range(6)]), ti, 'titre')
        for j in range(3 if t > .026 else 2): # lignes de titre
            zz = zt + ht * (.26 - .26 * j); u = -t / 2 * .62
            while u < t / 2 * .55: l = r.uniform(.0016, .0040); det(fil([(u, front(u) - .0010, zz), (min(u + l, t / 2 * .62), front(u + l) - .0010, zz)], .00062, 4), do, 'lettre'); u += l + .0012
        if r.rand() < .6: a = (Z[0] + Z[1]) / 2; det(sphere((0, front(0) - .0002, a), (min(.0055, t * .22), .0007, min(.0055, t * .22)), (12, 8)), do, 'fleuron')
        add(s, 'pages', (lambda q: (place(q[0]), q[1]))(boite(t - .005, d - .012, .0012, 0, 1, (0, .002, h - .0004))), pa, 8, 1, 0, dans=f'plats{k}'); x += w + r.uniform(.0004, .002); k += 1
    finir(s, [((.20, -.62, .42), (0, 0, .13)), ((-.5, -.35, .38), (0, 0, .13)), ((0, -.60, .16), (0, 0, .13)), ((.05, -.26, .22), (.02, 0, .17))], .85, face, 40)
# ------------------------------------------------------------------ bocaux
def verre(name, bas, haut, niveau, fumee=(.10, .12, .10)):
    """bocal rempli : contenu sombre jusqu'au niveau, reflets sales sur le verre au-dessus"""
    m = nt.M(name); X = m.xyz(); n = m.step(X[2], niveau - .002, niveau + .002); c = m.mix(m.step(m.noise(60, 5, .65), .35, .68), bas, haut); c = m.mix(m.step(m.math('ABSOLUTE', m.math('SUBTRACT', X[2], niveau)), .0030, .0008), c, tuple(min(1, x * 1.6 + .04) for x in haut)); g = m.mix(m.step(m.noise(22, 5), .3, .75), fumee, tuple(min(1, x * 2.6 + .03) for x in fumee)); q = m.mix(n, c, g); re = m.step(m.noise(9, 2, .4, stretch=(1, 1, .16)), .60, .66); q = m.mix(m.mul(re, .34), q, (.62, .66, .60)); q = m.mix(m.mul(m.step(m.noise(28, 6, .7), .52, .74), .45), q, (.20, .165, .12)); return m.out(q, m.step(m.noise(26, 5), .45, .75, .10, .55))
def etiquette(f, L, w=360, h=220, cadre=(120, 36, 30)):
    im = Image.new('RGB', (w, h), (214, 196, 156)); d = ImageDraw.Draw(im); d.rectangle((10, 10, w - 11, h - 11), outline=cadre, width=5); d.rectangle((19, 19, w - 20, h - 20), outline=cadre, width=2)
    y = 50 if len(L) > 1 else 78
    for t, k, sz in L: fo = police(k, sz); b = d.textbbox((0, 0), t, font=fo); q = min(1, (w - 60) / max(1, b[2] - b[0])); fo = police(k, int(sz * q)); b = d.textbbox((0, 0), t, font=fo); d.text(((w - b[2] + b[0]) / 2 - b[0], y - b[1]), t, font=fo, fill=(46, 30, 22)); y += b[3] - b[1] + 20
    a = np.asarray(im).astype(float); g = np.random.RandomState(len(L[0][0])); nz = lambda k: np.asarray(Image.fromarray((g.rand(max(2, h // k), max(2, w // k)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)) / 255.; yy, xx = np.mgrid[0:h, 0:w]; bo_ = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); q = .80 + .16 * nz(90) + .07 * nz(34) + .04 * nz(3); q *= 1 - .30 * np.exp(-bo_ / 16.) * (.5 + nz(26)); a *= np.stack([q, q ** 1.12, q ** 1.5], -1); Image.fromarray(a.clip(0, 255).astype('uint8')).save(f); return f
def bocal(s, k, x, y, r, h, ma, couv, lab=None, tris=120):
    """bocal à col, couvercle ('liege', 'tissu', 'fer', 'verre'), étiquette collée"""
    pr = [(.001, .001), (r * .90, .001), (r * .985, .006), (r, .014), (r, h * .70), (r * .96, h * .765), (r * .74, h * .83), (r * .70, h * .855), (r * .70, h * .895), (r * .76, h * .90), (r * .76, h * .925), (.001, h * .925)]; V, F = tour(pr, 28); nm = f'bocal{k}'; add(s, nm, (V + [x, y, 0], F), ma, tris, 1, 0); saillie(s, .0165)
    if couv == 'liege': add(s, 'bouchon', pose(tour([(r * .60, h * .90), (r * .66, h * .92), (r * .70, h * 1.0), (r * .66, h * 1.01), (.001, h * 1.012)], 18), None, (x, y, 0)), nt.wood('liège', (.36, .235, .13), (.16, .09, .05), .85, scale=40), 34, 1, 0)
    if couv == 'fer': add(s, 'couvercle', pose(tour([(r * .80, h * .885), (r * .81, h * .945), (r * .77, h * .955), (.001, h * .957)], 22), None, (x, y, 0)), metal('fer blanc', (.26, .25, .23), .45, (.17, .075, .035), .9), 40, 1, 0)
    if couv == 'verre': add(s, 'couvercle', pose(tour([(r * .84, h * .905), (r * .86, h * .925), (r * .70, h * .955), (r * .20, h * .975), (r * .13, h * 1.0), (r * .22, h * 1.04), (r * .16, h * 1.08), (.001, h * 1.085)], 22), None, (x, y, 0)), verre('verre clair', (.10, .12, .10), (.2, .22, .2), -1), 56, 1, 0)
    if couv == 'tissu':
        def t(u, v): a = 2 * np.pi * u; e = 1 + .05 * np.sin(a * 11) * max(0, v - .55) * 3; R_ = np.interp(v, [0, .45, .55, .68, .74, 1], [.001, r * .70, r * .79, r * .80, r * .74, r * 1.02]) * e; z = np.interp(v, [0, .45, .55, .68, .74, 1], [h * .952, h * .950, h * .94, h * .885, h * .875, h * .80 - .004 * np.sin(a * 11)]); return [x + R_ * np.cos(a), y + R_ * np.sin(a), z]
        cl = [(.36, .055, .05), (.42, .38, .30), (.085, .13, .20)][k % 3]; V, F = grille(t, 66, 16, 1); add(s, 'tissu', (V, F), nt.fabric(f'vichy{k % 3}', cl, tuple(min(1, c * 1.6 + .10) for c in cl), weave=420, folds=.4, dirt=((.10, .07, .05), .5)), 90, 1, 0); add(s, 'ficelle', fil([(x + r * .765 * np.cos(a), y + r * .765 * np.sin(a), h * .878 + .001 * np.sin(5 * a)) for a in np.linspace(0, 2 * np.pi, 40, endpoint=False)], .0018, 6, True), nt.fabric('ficelle', (.34, .25, .15), weave=1200), 30, .7, 0, dans='tissu')
    if lab:
        m = nt.M(f'étiq{k}'); m.bump(m.noise(300, 3), .10, .0005); mt = m.out(image_uv(m, lab), .8); ha = r * 1.02; z0 = h * .20; hh = min(h * .42, ha * 2 * .62); L_ = lambda u, v: [x + (r + .0007) * np.sin((u - .5) * 1.9), y - (r + .0007) * np.cos((u - .5) * 1.9), z0 + hh * v]; V, F = grille(L_, 14, 5); uv = [[u, v] for v in np.linspace(0, 1, 5) for u in np.linspace(0, 1, 14)]; s.part('etiq', V, F, s.rigid(len(V)), mt, 14, uv=uv, fuv=F, scale=1.5); s.parts[-1]['uv'] = False; s.parts[-1]['plat'] = 1; s.parts[-1]['img'] = 1
T_ = lambda n: TMP + f'_et_{n}.png'
def bocaux_a():
    """la cuisine : confitures, simples, farine, cornichons"""
    s = vide('f_bocaux_a'); et = lambda n, *L: etiquette(T_(n), L); D = [(-.150, .0, .046, .150, verre('confiture', (.060, .006, .008), (.20, .020, .020), .098), 'tissu', et('mure', ('Mûres', 'plume', 74), ('1938', 'chiffres', 52))), (-.045, .015, .040, .200, verre('tisane', (.060, .070, .025), (.17, .155, .06), .118), 'liege', et('til', ('Tilleul', 'plume', 78))), (.055, -.005, .050, .165, verre('cornichon', (.050, .062, .020), (.135, .15, .05), .118), 'fer', None), (.160, .008, .044, .130, verre('miel', (.17, .075, .012), (.40, .20, .035), .082), 'tissu', et('miel', ('Miel', 'plume', 82), ('d’acacia', 'plume', 50)))]
    for k, (x, y, r, h, m, c, l) in enumerate(D): bocal(s, k, x, y, r, h, m, c, l)
    finir(s, [((.16, -.60, .36), (0, 0, .08)), ((-.5, -.35, .32), (0, 0, .08)), ((0, -.60, .10), (0, 0, .08)), ((.05, -.28, .14), (-.05, 0, .08))], .85, face, 46)
def bocaux_b():
    """l'atelier : yeux de verre, dents, boutons, vernis"""
    s = vide('f_bocaux_b'); et = lambda n, *L: etiquette(T_(n), L, cadre=(38, 46, 62)); D = [(-.145, .0, .050, .175, verre('fond pâle', (.050, .052, .048), (.11, .11, .10), .118), 'verre', et('yeux', ('Yeux', 'plume', 82), ('bleus, grands', 'plume', 44))), (-.030, .012, .042, .140, verre('fond brun', (.052, .040, .030), (.12, .095, .07), .080), 'liege', et('dents', ('Dents', 'plume', 78))), (.068, -.004, .038, .185, verre('vernis', (.090, .032, .008), (.24, .105, .025), .120), 'liege', et('vern', ('Vernis', 'plume', 74), ('n° 3', 'plume', 50))), (.160, .006, .046, .150, verre('fond gris', (.045, .045, .050), (.10, .10, .11), .096), 'verre', None)]; g = rs(5)
    for k, (x, y, r, h, m, c, l) in enumerate(D): bocal(s, k, x, y, r, h, m, c, l)
    bl_ = nt.plain('émail', (.66, .62, .54), .16, .2, .05, 60); iv = nt.plain('ivoire', (.52, .44, .30), .30, .4, .1, 60)
    for k, n, rr in ((0, 86, .0125), (3, 44, .0125)): # billes d'œil contre le verre
        x, y, r, h = D[k][:4]; ir = [nt.plain('iris bleu', (.045, .16, .27), .18, .3), nt.plain('iris vert', (.06, .15, .07), .18, .3), nt.plain('iris brun', (.13, .055, .020), .18, .3)]; no = nt.plain('pupille', (.006, .006, .007), .12)
        for i in range(n):
            a = g.uniform(0, 6.283); z = g.uniform(.012, h * .66)
            if k == 0 and abs((a + np.pi / 2 + np.pi) % (2 * np.pi) - np.pi) < 1.16 and h * .20 - .011 < z < h * .62 + .011: continue
            d = np.array([np.cos(a), np.sin(a), 0]); p = np.array([x, y, z]) + d * (r - rr * .62); add(s, 'oeil', sphere(p, (rr,) * 3, (14, 10)), bl_, 8, 1, 0, dans=f'bocal{k}'); q = norm(d + g.normal(0, .42, 3)); add(s, 'iris', sphere(p + q * rr * .60, (rr * .62,) * 3, (12, 8)), ir[g.randint(3) if k else 0], 6, 1, 0, dans=f'bocal{k}'); add(s, 'pup', sphere(p + q * rr * .98, (rr * .27,) * 3, (10, 7)), no, 4, 1, 0, dans=f'bocal{k}')
    x, y, r, h = D[1][:4]
    for i in range(130):
        a = g.uniform(0, 6.283); z_ = g.uniform(.006, h * .55)
        if abs((a + np.pi / 2 + np.pi) % (2 * np.pi) - np.pi) < 1.06 and h * .20 - .006 < z_ < h * .62 + .006: continue
        p = np.array([x, y, z_]) + np.array([np.cos(a), np.sin(a), 0]) * (r - .002); add(s, 'dent', sphere(p, (.0052, .0042, .0062), (10, 7), rz(g.uniform(0, 6)) @ rx(g.uniform(0, 3))), iv, 4, 1, 0, dans='bocal1')
    finir(s, [((.16, -.60, .36), (0, 0, .08)), ((-.5, -.35, .32), (0, 0, .08)), ((0, -.60, .10), (0, 0, .08)), ((-.12, -.27, .13), (-.12, 0, .08))], .85, face, 46)
# ------------------------------------------------------------------ cartons ficelés, boîte à chapeau, caissette
def cartons():
    s = vide('f_cartons'); ka = nt.fabric('carton', (.300, .200, .110), (.205, .130, .070), weave=1400, wear=.5, dirt=((.09, .06, .035), .6)); gr = nt.fabric('toile grise', (.130, .135, .125), (.080, .085, .080), weave=700, wear=.5, dirt=((.05, .04, .03), .5)); fi = nt.fabric('ficelle', (.42, .32, .19), weave=1200); fe = metal('fer', (.20, .19, .18), .45, (.16, .07, .03), .8)
    add(s, 'carton', boite(.205, .235, .140, .004, 2, (-.105, 0, 0)), ka, 40, 1, 0); add(s, 'rabat', boite(.212, .242, .032, .003, 2, (-.105, 0, .112)), ka, 40, 1, 0); saillie(s, .006)
    for P in ([(-.105, -.1235, .0), (-.105, -.1245, .146), (-.105, .1245, .146), (-.105, .1235, 0)], [(-.2125, .012, 0), (-.2135, .012, .146), (.0035, .012, .146), (.0025, .012, 0)]): add(s, 'ficelle', fil(P, .0021, 6), fi, 24, .7, 0)
    add(s, 'noeud', sphere((-.105, .012, .1485), (.007, .007, .005), (10, 7)), fi, 14, .7, 0)
    for e, a in ((-1, .5), (1, 2.5)): add(s, 'boucle', fil(cloth_sm([(-.105, .012, .149), (-.105 + e * .022, .012 - .014, .153), (-.105 + e * .036, .012, .1495), (-.105 + e * .020, .012 + .012, .152), (-.105, .012, .149)], 18), .0016, 5), fi, 24, .6, 0)
    m = nt.M('étiq carton'); mt = m.out(image_uv(m, etiquette(T_('car'), [('Fragile', 'plume', 74), ('ne pas ouvrir', 'plume', 44)])), .85); V, F = grille(lambda u, v: [-.150 + .090 * u, -.1186, .030 + .055 * v], 4, 3); uv = [[u, v] for v in np.linspace(0, 1, 3) for u in np.linspace(0, 1, 4)]; s.part('etiq', V, F, s.rigid(len(V)), mt, 6, uv=uv, fuv=F, scale=1.5); s.parts[-1]['uv'] = False; s.parts[-1]['plat'] = 1; s.parts[-1]['img'] = 1
    add(s, 'boite ronde', pose(tour([(.001, .001), (.094, .001), (.095, .004), (.095, .108), (.001, .108)], 40), None, (.112, .005, 0)), gr, 84, 1, 0); saillie(s, .008); add(s, 'couvercle', pose(tour([(.0965, .092), (.098, .094), (.098, .122), (.0955, .1255), (.001, .1265)], 40), None, (.112, .005, 0)), gr, 84, 1, 0); saillie(s, .008); add(s, 'galon', fil([(.112 + .0985 * np.cos(a), .005 + .0985 * np.sin(a), .097) for a in np.linspace(0, 2 * np.pi, 60, endpoint=False)], .0018, 5, True), nt.fabric('galon', (.30, .05, .045), weave=900), 40, .7, 0, dans='couvercle')
    finir(s, [((.16, -.62, .40), (0, 0, .07)), ((-.5, -.40, .34), (0, 0, .07)), ((0, -.62, .12), (0, 0, .07)), ((-.10, -.30, .22), (-.08, 0, .09))], .85, face, 46)
# ------------------------------------------------------------------ meubles sous leur drap : vraie étoffe posée par la simulation
def drap(nom, forme, larg, prof, tris, seed=0, n=104):
    s = vide(nom); L = forme(); body = bl.mesh('_meuble', *fondre(L, .017, 5), blender=True); h = max(v[2] for v in bl.coords(body)); sol = bl.mesh('_sol', [[-3, -3, 0], [3, -3, 0], [3, 3, 0], [-3, 3, 0]], [[0, 1, 2, 3]], blender=True); g = rs(seed); m_ = int(n * prof / larg); rot = rz(g.uniform(-.18, .18))
    V, F = grille(lambda u, v: [(u - .5) * larg, (v - .5) * prof, 0], n, m_); V = V @ rot.T + [g.uniform(-.03, .03), g.uniform(-.03, .03), h + .03]; V[:, 2] += .004 * np.sin(V[:, 0] * 9 + V[:, 1] * 5); V = cloth.drape('drap', V, F, [body, sol], np.zeros(len(V)), frames=int(os.environ.get('IMAGES', 95)), mass=.32, tension=14, bend=.9, shrink=-.0, air=1.2, selfc=True, thick=.006, quality=5); s.log('drapé', V.min(0).round(2), V.max(0).round(2))
    for o in (body, sol): bpy.data.objects.remove(o)
    m = nt.M('drap'); X = m.xyz(); q = m.mix(m.step(m.noise(3.2, 5), .35, .70), (.300, .290, .270), (.430, .420, .395)); q = m.mix(m.mul(m.step(m.noise(7, 6, .65), .55, .78), .55), q, (.215, .180, .130)); q = m.mix(m.mul(m.step(m.add(X[2], m.mul(m.noise(6, 5), .25)), .34, .10), .75), q, (.105, .085, .064)); q = m.mix(m.mul(m.step(m.point(), .49, .44), .6), q, (.13, .115, .095)); m.bump(m.noise(260, 3), .16, .0014); m.bump(m.noise(14, 5), .16, .010); mt = m.out(q, .95); add(s, 'drap', (V, F), mt, tris, 1, 1); s.parts[-1]['plat'] = 1; saillie(s, .034); r = h
    finir(s, [((1.3, -3.4, r + .7), (0, 0, r * .48)), ((-3., -1.8, r + .5), (0, 0, r * .48)), ((0, -3.6, r * .7), (0, 0, r * .48)), ((2.6, 2.6, r + .6), (0, 0, r * .48))], .85, face, 80)
P_ = lambda x, y, z, w, d, h, b=.03: boite(w, d, h, b, 3, (x, y, z))
def sous_fauteuil(): return [P_(0, 0, 0, .74, .74, .42, .05), P_(0, .30, .36, .74, .20, .62, .08), P_(-.33, -.02, .36, .15, .70, .24, .06), P_(.33, -.02, .36, .15, .70, .24, .06)]
def sous_haut(): # une horloge comtoise
    return [P_(0, 0, 0, .50, .36, .52, .02), P_(0, 0, .48, .38, .28, .84, .03), P_(0, 0, 1.24, .54, .36, .36, .05), sphere((0, 0, 1.58), (.24, .15, .16))]
def sous_commode(): return [P_(0, 0, .10, 1.16, .50, .74, .02), P_(0, 0, .82, 1.22, .54, .05, .012)] + [P_(sx * .53, sy * .20, 0, .07, .07, .14, .01) for sx in (-1, 1) for sy in (-1, 1)] + [P_(.27, .05, .85, .34, .24, .20, .05), sphere((.27, .05, 1.06), (.15, .12, .17)), P_(-.28, .05, .85, .38, .27, .16, .04)]
def sous_armoire(): return [P_(0, 0, 0, 1.00, .56, 1.62, .03), P_(0, 0, 1.60, 1.08, .62, .07, .02), P_(.18, 0, 1.66, .44, .34, .20, .03)]
# ------------------------------------------------------------------ loge de théâtre : parapet galbé, crème et or ; mur à y=0, salle vers -y, plancher à z=0
def loge():
    s = vide(os.environ.get('NOM', 'f_loge')); W, D = 1.27, .86; ve = velours('velours', (.215, .014, .022)); vr = velours('rideau', (.165, .010, .018), .45); do = dorure(); g = rs(2); no = nt.plain('ombre', (.012, .008, .008), .95)
    cr = nt.M('laque crème'); q = cr.mix(cr.step(cr.noise(3, 5), .35, .7), (.44, .375, .255), (.58, .51, .375)); q = cr.mix(cr.mul(cr.step(cr.noise(11, 6, .66), .56, .74), .45), q, (.34, .265, .165)); q = cr.mix(cr.mul(cr.step(cr.point(), .488, .44), .8), q, (.11, .075, .045)); q = cr.mix(cr.mul(cr.step(cr.noise(40, 6, .7), .70, .72), .6), q, (.25, .17, .10)); cr.bump(cr.noise(60, 4), .10, .001); cr = cr.out(q, cr.step(cr.noise(12, 4), .3, .75, .34, .62))
    A = np.linspace(0, np.pi, 1500); C = np.stack([-W * sg(np.cos(A), .60), -D * np.sin(A).clip(0) ** .60, 0 * A], 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); Lt = L[-1]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nq = np.stack([T[:, 1], -T[:, 0], 0 * A], 1); Nq = np.stack([ndi(Nq[:, i]) for i in range(3)], 1); Nq /= np.linalg.norm(Nq, axis=1)[:, None]; Nq *= np.sign((Nq * C).sum(1))[:, None]
    cb = lambda t: (np.array([np.interp(t * Lt, L, C[:, i]) for i in range(3)]), norm(np.array([np.interp(t * Lt, L, Nq[:, i]) for i in range(3)])))
    P = [(-.80, -.50), (-.62, -.485), (-.42, -.42), (-.24, -.30), (-.11, -.15), (-.02, -.03), (.0, .0), (.022, .012), (.026, .05), (.010, .085), (.004, .10), (.030, .20), (.052, .34), (.050, .48), (.022, .62), (-.002, .69), (-.004, .72), (.022, .74), (.034, .775), (.026, .81), (-.03, .835), (-.09, .835), (-.09, .02)]; from scipy.interpolate import PchipInterpolator; ip = [PchipInterpolator(np.arange(len(P)), [p[k] for p in P]) for k in (0, 1)]; qz = lambda z: float(np.interp(z, [p[1] for p in P[8:16]], [p[0] for p in P[8:16]]))
    def surf(u, v): c, n = cb(u); x = v * (len(P) - 1); k = float(ip[0](x)); k = max(k, -np.linalg.norm(c[:2]) * .96); r_ = c + n * k; r_[1] = min(0, r_[1]); r_[2] = float(ip[1](x)); return r_
    add(s, 'coque', grille(surf, 170, 120), cr, 760, 1, 0); saillie(s, .105); pt = lambda t, z, e=0: (lambda cn: cn[0] + cn[1] * (qz(z) + e) + [0, 0, z])(cb(t)); lig = lambda z, q, n=150: [(lambda cn: cn[0] + cn[1] * q + [0, 0, z])(cb(t)) for t in np.linspace(.002, .998, n)]
    for z, q, r in ((.030, .030, .020), (.088, .012, .008), (.700, .002, .009), (.775, .040, .020), (-.10, -.075, .010), (-.36, -.31, .013)): add(s, 'moulure', fil(lig(z, q), r, 9), do, 40, 1, 0, dans='coque')
    pe = None
    for t in np.arange(.016, .99, .0125): p = sphere(cb(t)[0] + cb(t)[1] * .030 + [0, 0, .737], (.0125,) * 3, (9, 6)); pe = p if pe is None else coller(pe, p)
    add(s, 'perles', pe, do, 40, 1, 0, dans='coque'); K = [.07, .215, .357, .5, .643, .785, .93]; F_ = None
    def pose_(VF): nonlocal F_; F_ = VF if F_ is None else coller(F_, VF)
    for i, t in enumerate(K): # médaillons : masque au milieu, rosaces ailleurs
        gr = 1.32 if i == 3 else 1.; c, n = cb(t); z = .42; o = pt(t, z, .004); n = norm(n + [0, 0, .04]); ex = norm(np.cross([0, 0, 1.], n)); ey = np.cross(n, ex); R = np.stack([ex, ey, n], 1); pl = lambda VF: (np.asarray(VF[0]) * gr @ R.T + o, VF[1])
        pose_(pl(fil([(.098 * np.cos(a), .128 * np.sin(a), .010) for a in np.linspace(0, 2 * np.pi, 46, endpoint=False)], .0115, 8, True)))
        for a in np.linspace(0, 2 * np.pi, 26, endpoint=False): pose_(pl(sphere((.115 * np.cos(a), .146 * np.sin(a), .006), (.0085, .0085, .007), (8, 6))))
        if i == 3:
            pose_(pl(sphere((0, .004, .004), (.066, .088, .040), (30, 20)))); pose_(pl(capsule((0, .030, .040), (0, -.010, .053), .009, .013, 12, 6)))
            for e in (-1, 1): pose_(pl(sphere((e * .036, -.022, .026), (.020, .020, .016), (14, 9)))); pose_(pl(fil(cloth_sm([(e * .012, .046, .040), (e * .030, .054, .036), (e * .050, .042, .022)], 9), .0045, 6))); add(s, 'yeux', pl(sphere((e * .027, .024, .031), (.0135, .0075, .011), (14, 9))), no, 6, 1, 0, dans='coque')
            add(s, 'bouche', pl(fil(cloth_sm([(-.034, -.030, .029), (-.018, -.046, .036), (0, -.051, .040), (.018, -.046, .036), (.034, -.030, .029)], 15), .0078, 7)), no, 8, 1, 0, dans='coque')
        else:
            pose_(pl(sphere((0, 0, .010), (.022, .022, .016), (14, 9))))
            for a in np.linspace(0, 2 * np.pi, 9, endpoint=False): pose_(pl(capsule((.022 * np.cos(a), .026 * np.sin(a), .006), (.058 * np.cos(a), .074 * np.sin(a), .008), .007, .0165, 10, 5)))
        for e in (-1, 1): pose_(pl(fil(cloth_sm([(0, .140, .008), (e * .035, .172, .014), (e * .058, .150, .010), (e * .020, .138, .012)], 12), .0065, 6)))
    for i in range(len(K) - 1): # guirlandes de laurier
        t0, t1 = K[i] + (.030 if i != 3 else .040), K[i + 1] - (.030 if i != 2 else .040); zf = lambda a: .575 - .30 * 4 * a * (1 - a) * .78
        for j in range(30):
            a = (j + .5) / 30; t = t0 + (t1 - t0) * a; b = a + .012; o, o2 = pt(t, zf(a), .012), pt(t0 + (t1 - t0) * b, zf(b), .012); d = norm(o2 - o); n = cb(t)[1]; w_ = norm(np.cross(n, d)); ep = 1 + .5 * np.sin(np.pi * a)
            for e in (-1, 0, 1): di = norm(d * (1 if a < .5 else -1) * -.8 + w_ * e * .75 + n * .22); pose_(capsule(o, o + di * .040 * ep, .0045, .0098 * ep, 8, 4))
            if j % 3 == 0: pose_(sphere(o + n * .013 + w_ * g.uniform(-.008, .008), (.0075,) * 3, (8, 6)))
    add(s, 'sculptures', F_, do, 60, 1, 0, dans='coque')
    ra = lig(.862, -.010, 120); V, F = fil(ra, .052, 12); V[:, 2] = .862 + (V[:, 2] - .862) * .72; add(s, 'main courante', (V, F), ve, 300, .8, 0)
    def frange(u, v): c, n = cb(.004 + .992 * u); w = np.sin(u * 2 * np.pi * 300); return c + n * (.046 + .004 * w * v) + [0, 0, .838 - .062 * v - .003 * abs(np.sin(u * 2 * np.pi * 38))]
    add(s, 'frange', grille(lambda u, v: frange(1 - u, v), 1500, 5), do, 60, 1, 0, dans='coque')
    cu = None # cul-de-lampe : coquille et boule
    for a in np.linspace(-1.2, 1.2, 9): t = capsule((0, -.05, -.52), (.36 * np.sin(a), -.13 - .30 * np.cos(a), -.50 + .20 * abs(np.cos(a)) ** 2 + .02), .022, .036, 12, 6); cu = t if cu is None else coller(cu, t)
    add(s, 'coquille', cu, do, 40, 1, 0, dans='coque'); add(s, 'boule', tour([(.001, -.70), (.026, -.695), (.040, -.665), (.030, -.63), (.022, -.62), (.052, -.60), (.060, -.575), (.10, -.545), (.13, -.52), (.10, -.49)], 20), do, 60, 1, 0); add(s, 'plancher', boite(1.92, D - .22, .03, 0, 1, (0, -D / 2 + .08, -.01)), no, 12, .2, 0)
    # fond : encadrement doré, rideaux relevés, lambrequin
    for e in (-1, 1): add(s, 'montant', boite(.115, .075, 2.42, .012, 2, (e * 1.235, -.038, 0)), do, 20, .6, 0); add(s, 'cannelure', fil([(e * 1.235, -.079, .10), (e * 1.235, -.079, 2.30)], .016, 8), do, 12, .6, 0)
    add(s, 'corniche', boite(2.70, .15, .055, .014, 2, (0, -.07, 2.46)), do, 24, .6, 0); add(s, 'architrave', boite(2.58, .10, .10, .012, 2, (0, -.045, 2.37)), do, 24, .6, 0); add(s, 'fond', boite(2.36, .02, 2.40, 0, 1, (0, -.012, 0)), no, 12, .12, 0)
    for e in (-1, 1):
        def rid(u, v): z = 2.36 * v; it = np.interp(z, [0, .55, 1.02, 1.5, 2.36], [.60, .72, .90, .55, .10]); it = float(it); ex = 1.17; x = ex - (ex - it) * u; am = .030 * (1.1 - .55 * np.exp(-((z - 1.02) / .22) ** 2)); return [e * x, -.10 - am * np.sin(u * 2 * np.pi * 6.5 + .8 * np.sin(z * 2.1)) - .02 * u, z]
        V, F = grille(rid, 120, 44); V = np.array(V); F = F if e > 0 else [f[::-1] for f in F]; V[:, 0] += .012 * np.sin(V[:, 2] * 5); add(s, 'rideau', (V, F), vr, 420, .72, 0); s.parts[-1]['plat'] = 1; saillie(s, .030)
        add(s, 'embrasse', fil(cloth_sm([(e * 1.18, -.06, 1.08), (e * 1.05, -.165, 1.03), (e * .92, -.15, 1.01), (e * .885, -.08, 1.02)], 16), .017, 8), do, 40, .8, 0); add(s, 'gland', tour([(.006, 0), (.018, -.02), (.024, -.05), (.016, -.065), (.026, -.075), (.032, -.17), (.001, -.172)], 14), do, 40, .8, 0); o = s.parts[-1]['o']; bl.setcoords(o, bl.coords(o) + [e * .93, -.165, .99])
    def lam(u, v): x = (u - .5) * 2.36; f = abs(np.sin(u * np.pi * 4)); return [x, -.125 - .022 * np.sin(u * 2 * np.pi * 24) * (.3 + v), 2.38 - v * (.24 + .16 * f)]
    V, F = grille(lam, 160, 14); add(s, 'lambrequin', (V, [f[::-1] for f in F]), vr, 220, .72, 0); s.parts[-1]['plat'] = 1; saillie(s, .030); add(s, 'galon', fil([np.array(lam(u, 1)) + [0, -.004, 0] for u in np.linspace(0, 1, 160)], .012, 7), do, 90, .8, 0, dans='lambrequin')
    finir(s, [((1.6, -5.4, -.6), (0, -.2, .95)), ((-4.6, -3.4, -.3), (0, -.2, .95)), ((0, -5.6, 1.0), (0, -.2, .95)), ((.9, -3.2, -1.6), (0, -.5, -.1))], .85, face, 46)
# ------------------------------------------------------------------ fauteuil club du hall : velours passé, passepoils, clous de laiton
def club():
    s = vide('f_club'); ve = velours('velours', (.175, .016, .024), .7); ps = velours('passepoil', (.085, .010, .014), .5); la = metal('laiton', (.52, .36, .15), .30, (.13, .085, .045), .7); la['metal'] = 1; bo = nt.wood('noyer', (.150, .070, .032), (.050, .022, .012), .35, scale=14)
    def se(c, r, e, n=(72, 40), f=None):
        def g(u, v): a, b = u * 2 * np.pi, (v - .5) * np.pi; k = max(0, np.cos(b)) ** e[1]; p = np.array([r[0] * sg(np.cos(a), e[0]) * k, r[1] * sg(np.sin(a), e[0]) * k, r[2] * sg(np.sin(b), e[1])]); p = p + c; return f(p) if f else p
        return grille(g, n[0], n[1], 1)
    add(s, 'socle', boite(.80, .70, .17, .022, 3, (0, -.01, .085)), ve, 60, .8, 0); saillie(s, .03)
    def dosf(p): z = p[2]; y = p[1] + .055 * max(0, z - .40) ** 1.1 * 2.2; q = np.array([p[0] * (1 - .05 * max(0, z - .5)), y, z + .035 * np.cos(p[0] * 3.6) * (z > .6)]); [None]; return q
    add(s, 'dossier', se(np.array([0, .275, .50]), (.375, .115, .335), (.42, .40), f=dosf), ve, 260, 1, 0); saillie(s, .03); bt = None
    for x, z in ((-.17, .66), (0, .66), (.17, .66), (-.085, .55), (.085, .55)): t = sphere((x, .166 + .11 * max(0, z - .40) ** 1.1 * 1.1, z), (.012, .008, .012), (12, 8)); bt = t if bt is None else coller(bt, t)
    add(s, 'boutons', bt, ps, 40, 1, 0, dans='dossier'); saillie(s, .03)
    for e in (-1, 1): # accoudoirs roulés, façade cloutée
        def ac(p): z = p[2]; k = 1 + .26 * np.exp(-((z - .565) / .075) ** 2) - .10 * np.exp(-((z - .42) / .08) ** 2); return np.array([e * .335 + (p[0] - e * .335) * k, p[1], z])
        add(s, f'bras{e}', se(np.array([e * .335, -.055, .365]), (.082, .345, .275), (.30, .36), f=ac), ve, 230, 1, 0); saillie(s, .03); cl = None
        for a in np.linspace(0, 2 * np.pi, 22, endpoint=False): t = sphere((e * .335 + .060 * sg(np.cos(a), .7), -.398, .375 + .200 * sg(np.sin(a), .62)), (.0072, .005, .0072), (9, 6)); cl = t if cl is None else coller(cl, t)
        add(s, 'clous', cl, la, 88, 1, 0, dans=f'bras{e}')
    def cou(p): d = np.hypot(p[0] / .20, (p[1] + .08) / .22); return p - np.array([0, 0, .020 * np.exp(-d * d) * (p[2] > .33)])
    add(s, 'coussin', se(np.array([0, -.075, .345]), (.252, .318, .095), (.26, .42), f=cou), ve, 190, 1, 0); saillie(s, .02)
    for z in (.395, .292): add(s, 'passepoil', fil([(.254 * sg(np.cos(a), .26), -.075 + .320 * sg(np.sin(a), .26), z) for a in np.linspace(0, 2 * np.pi, 90, endpoint=False)], .0062, 7, True), ps, 90, .7, 0)
    nl = None
    for x in np.linspace(-.37, .37, 24): t = sphere((x, -.363, .108), (.0072, .005, .0072), (9, 6)); nl = t if nl is None else coller(nl, t)
    add(s, 'clous2', nl, la, 96, .8, 0, dans='socle')
    for sx in (-1, 1):
        for sy in (-1, 1): add(s, 'pied', pose(tour([(.001, 0), (.017, 0), (.020, .008), (.024, .050), (.030, .085), (.001, .088)], 14), None, (sx * .345, sy * .29 - .01, 0)), bo, 36, 1, 0)
    finir(s, [((.62, -1.9, 1.15), (0, 0, .42)), ((-1.6, -1.2, .8), (0, 0, .42)), ((0, -2.1, .7), (0, 0, .42)), ((.35, -.95, .85), (.05, 0, .48))], .9, face, 46)
M_ = dict(club=club, loge=loge, fauteuil=fauteuil, livres_a=lambda: livres('f_livres_a', 3), livres_b=lambda: livres('f_livres_b', 11), livres_c=lambda: livres('f_livres_c', 24), bocaux_a=bocaux_a, bocaux_b=bocaux_b, cartons=cartons, drap_fauteuil=lambda: drap('f_drap_fauteuil', sous_fauteuil, 2.15, 2.25, 1700, 1), drap_haut=lambda: drap('f_drap_haut', sous_haut, 2.7, 2.6, 1900, 2), drap_commode=lambda: drap('f_drap_commode', sous_commode, 2.5, 2.0, 1600, 3), drap_armoire=lambda: drap('f_drap_armoire', sous_armoire, 3.1, 2.9, 1600, 4))
if __name__ == '__main__':
    for n in sys.argv[1:]: M_[n]()

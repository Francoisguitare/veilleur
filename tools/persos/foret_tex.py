"""Peint les rendus de foret.py au pinceau et en tire les matières du jeu.
python foret_tex.py fond|arbres SORTIE  -> tex/foret(.jpg,_n.jpg) ; tex/arbres(.jpg,_n.jpg) et le contour des châssis"""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scipy import ndimage as nd
from peindre import peindre, bruit
TO = os.environ['TOILES'] + '/'; q, OUT = sys.argv[1:3]; S = '_q' if os.environ.get('QUICK') else ''
def sauve(nom, C, H, k=1.4, qn=80, red=2):
    h, w = H.shape; H = nd.gaussian_filter(H, .8); y, x = np.mgrid[0:h, 0:w]; we = (np.sin(x * 2 * np.pi / 5) * .5 + np.sin(y * 2 * np.pi / 5) * .5) * .05; H = H + we; gx, gy = nd.sobel(H, 1) * k, nd.sobel(H, 0) * k; l = np.sqrt(gx * gx + gy * gy + 1); N = np.stack([-gx / l * .5 + .5, gy / l * .5 + .5, np.clip(.74 - .10 * np.clip(H, 0, 1), 0, 1)], -1)
    Image.fromarray((C.clip(0, 1) * 255 + .5).astype('u1')).save(f'{OUT}/{nom}.jpg', quality=82, subsampling=0 if red == 1 else 2, optimize=True); Image.fromarray((N * 255 + .5).astype('u1')).resize((w // red, h // red), Image.LANCZOS).save(f'{OUT}/{nom}_n.jpg', quality=qn, subsampling=0, optimize=True); print(nom, C.shape, [os.path.getsize(f'{OUT}/{nom}{e}.jpg') // 1024 for e in ('', '_n')], 'Ko', (((C + .055) / 1.055) ** 2.4).mean((0, 1)).round(4))
if q == 'fond':
    I = np.asarray(Image.open(TO + 'd_fond' + S + '.png').convert('RGB')).astype('f4') / 255; h, w, _ = I.shape; k = w / 2560
    C, H = peindre(I, seed=3, couches=tuple((r * k + .6, L * k + 2, o) for r, L, o in ((34, 120, .9), (17, 60, .9), (9, 32, .85), (5, 16, .8), (2.8, 9, .75))), fin=.30, vernis=0, craq=0, vieux=.25, toile=.6, relief=.8)
    # la lune ressort : ciel voisin assourdi, disque chaud
    y, x = np.mgrid[0:h, 0:w]; d = np.hypot(x - .7113 * w, y - .4400 * h) / (.0325 * w); disc = np.clip((1.02 - d) / .05, 0, 1); lum = C @ np.array([.3, .59, .11]); s_ = np.clip((lum - .30) / .36, 0, 1); s_ = s_ * s_ * (3 - 2 * s_) * (1 - disc) * np.clip(1 - np.clip(d - 1, 0, 9) / 14, .35, 1); C = C * (1 - s_[..., None] * np.array([.60, .46, .42])); C = C * (1 + disc * np.clip((lum - .5) * 4, 0, 1) * .10)[..., None] * np.where(disc[..., None] > 0, np.array([1.03, 1.0, .88]) * disc[..., None] + (1 - disc[..., None]), 1)
    # toile roulée pendant des années : plis à peine visibles, usure en bas
    y, x = np.mgrid[0:h, 0:w]; t = bruit(h, w, 7, 4, 9); C = C * (1 - .10 * np.exp(-(((y / h * 7) % 1 - .5) / .018) ** 2) * (.4 + t))[..., None]; u = np.clip((y / h - .955) / .045, 0, 1) * (bruit(h, w, 26, 4, 11) > .55); C = C * (1 - .5 * u[..., None]) + np.array([.42, .37, .28]) * .5 * u[..., None]; sauve('foret', C, H)
else:
    I = np.asarray(Image.open(TO + 'd_arbres' + S + '.png').convert('RGBA')).astype('f4') / 255; h, w, _ = I.shape; k = w / 1536; A = I[..., 3]; y, x = np.mgrid[0:h, 0:w]
    B = nd.gaussian_filter((nd.binary_closing(A > .4, iterations=int(9 * k))).astype('f4'), 9 * k) # contour adouci, comme découpé à la scie
    f = np.array([.105, .20, .215]) * (.55 + .9 * bruit(h, w, 4, 4, 5))[..., None] * (1.15 - .6 * (y / h))[..., None]; R = I[..., :3] * A[..., None] + f * (1 - A[..., None]); C, H = peindre(R.astype('f4'), seed=5, couches=tuple((r * k + .6, L * k + 2, o) for r, L, o in ((26, 90, .9), (13, 46, .9), (7, 26, .85), (4, 14, .8), (2.4, 8, .75))), fin=.40, vernis=0, craq=0, vieux=0, toile=.4, relief=.8)
    C = 1 - (1 - C.clip(0, 1)) ** 1.42; sauve('arbres', C, H, red=2)
    P = []; n = 56
    for q in (0, 1): # par hauteur (bas -> haut) : bord gauche, bord droit, en mètres dans une bande de 2,5 m
        L = []
        for j in range(n + 1):
            r = B[min(h - 1, max(0, int(round((1 - j / n) * (h - 1))))), q * w // 2:(q + 1) * w // 2]; i = np.nonzero(r > .34)[0]; L.append([round(float(i[0]) / (w / 2) * 2.5, 2), round(float(i[-1] + 1) / (w / 2) * 2.5, 2)] if len(i) else None)
        P.append(L)
    json.dump(P, open(TO + 'contours.json', 'w'), separators=(',', ':')); print(json.dumps(P[0])[:400])

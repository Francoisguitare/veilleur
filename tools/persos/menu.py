"""Images du menu : développe les captures im1.png … im5.png (1600 × 900) comme des photos de nuit. python menu.py dossier_captures dossier_img"""
import sys, numpy as np
from PIL import Image, ImageFilter
S, D = sys.argv[1] + '/', sys.argv[2] + '/'; G = np.array([.3, .59, .11])
for k in range(1, 6):
    n = Image.open(S + f'im{k}.png').convert('RGB'); b = np.asarray(n.filter(ImageFilter.MedianFilter(3))).astype(float) / 255; a = np.asarray(n).astype(float) / 255
    w = np.clip((.16 - a @ G) / .10, 0, 1)[..., None] * .75; a = a * (1 - w) + b * w; L = np.clip(a @ G, 1e-4, 1)      # le grain s'adoucit dans les ombres
    M = 1.22 * L ** .84; M += .16 * M * (1 - M) * (M - .22); M = np.where(M > .55, .55 + .42 * (1 - np.exp(-(M - .55) / .42)), M)      # ombres relevées, lampes retenues
    H, W = L.shape; Y, X = np.mgrid[0:H, 0:W]; v = 1 - .30 * np.clip(((X / W - .5) / .62) ** 2 + ((Y / H - .5) / .66) ** 2 - .35, 0, 1)
    y = np.clip(a * (M * v / L)[..., None], 0, 1); y = np.clip(y + (y - y.mean(-1, keepdims=True)) * .10, 0, 1); q = Image.fromarray((y * 255).round().astype('uint8'))
    q.save(D + f'a{k}.jpg', quality=78, optimize=True, progressive=True); q.resize((480, 270), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 50, 2)).save(D + f'a{k}s.jpg', quality=76, optimize=True, progressive=True)

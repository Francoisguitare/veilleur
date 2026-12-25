"""Assemble les photos d'enigmes.py pour le site : python enigmes_web.py dossier_des_photos dossier_art"""
import sys, os
from PIL import Image
S, D = sys.argv[1] + '/', sys.argv[2] + '/'; o = lambda n: Image.open(S + n + '.png')
B = [o(f'bouton{k}').convert('RGBA') for k in range(6)]; w = B[0].width; P = Image.new('RGBA', (w * 6, w)); [P.paste(b, (k * w, 0)) for k, b in enumerate(B)]
F = {'cadran': (o('cadran').convert('RGBA'), 88), 'creme': (o('creme').convert('RGBA'), 80), 'bouton': (P, 86), **{n: (o(n).convert('RGB'), 86) for n in ('touches', 'touches_a', 'touches_b')}}
for n, (i, q) in F.items(): i.save(D + n + '.webp', quality=q, method=6); print(n, i.size, os.path.getsize(D + n + '.webp') // 1024, 'Ko')

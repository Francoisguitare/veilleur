"""Tailles d'icône de l'application, à partir des deux rendus de tools/persos/icone.py : python tools/icones.py dossier_des_rendus"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter
S = sys.argv[1]; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'icones'); im = Image.open(S + '/icone.png').convert('RGB'); rond = Image.open(S + '/icone_rond.png').convert('RGB'); T = im.width
def coins(q, r=.215): m = Image.new('L', (q.width * 4,) * 2, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, q.width * 4 - 1, q.width * 4 - 1), q.width * 4 * r, fill=255); q = q.convert('RGBA'); q.putalpha(m.resize(q.size, Image.LANCZOS)); return q
def net(q, n): return q.resize((n, n), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.6, 60 if n < 100 else 25, 0))
pres = im.crop([int(T * v) for v in (.105, .115, .895, .905)]) # de tout près, pour les petites tailles
for n in (16, 32, 48): coins(net(pres, n), .18).save(f'{D}/{n}.png', optimize=True)
for n in (96, 192, 256, 512): coins(net(im, n)).save(f'{D}/{n}.png', optimize=True)
for n in (192, 512): net(rond, n).save(f'{D}/{n}m.png', optimize=True) # découpées en rond par le téléphone
net(im, 180).save(f'{D}/180.png', optimize=True)
for f in sorted(os.listdir(D)): print(f, os.path.getsize(f'{D}/{f}') // 1024, 'Ko')

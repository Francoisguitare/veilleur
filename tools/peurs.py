"""Bruits des neuf peurs : mannequins de bois, Veilleuse, machine à coudre… Usage : python3 tools/peurs.py [nom…], puis node tools/paquets.mjs"""
import sys, os, subprocess, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sons as Z; from sons import *
from concurrent.futures import ProcessPoolExecutor
def boucle(x, f=.35): # recolle la fin sur le début
    n = int(f * SR); k = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(k) + x[-n:] * np.sqrt(1 - k); return y
def claque(f, g=1.): return mix(.22, (0, modes(.2, [(f, 1, 48), (f * 1.83, .6, 62), (f * 2.9, .35, 85), (f * 4.6, .18, 120)]), g), (0, bp(noise(.012) * env(.012, .0003, 420), 900, 5200), .7 * g))
def articule(i): return Z.room(mix(.62, (0, claque(410 + 60 * i), .8), (.055 + .01 * i, claque(660 - 40 * i), .45), (.10, grince(.26, 130 + 25 * i, 210), .30), (.31 + .03 * i, claque(300 + 35 * i), .9), (.30, bp(noise(.16) * env(.16, .03, 28), 1500, 6000), .10)), .8, .22, 2600)
def cuivre(d, f, k=3.): return modes(d, [(f, 1, k), (f * 1.51, .5, k * 1.4), (f * 2.62, .6, k * 1.8), (f * 3.94, .35, k * 2.6), (f * 5.7, .2, k * 3.6)], .001)
def lame(d, f): return modes(d, [(f, 1, 3.2), (f * 2.0, .22, 6), (f * 5.4, .16, 14), (f * 11.2, .06, 30)], .001)
def cles(d, n): return mix(d, *[(a, cuivre(.35, 2300 + R.random() * 2100, 15), .3 + .7 * R.random()) for a in np.sort(R.random(n)) * (d - .4)])
def flamme(d): return bp(noise(d), 90, 420) * slow(d, 9, .3, 1) * .9 + lp(noise(d), 120) * .8 + mix(d, *[(R.random() * (d - .1), bp(noise(.012) * env(.012, .0004, 320), 1600, 6000), .10 + .2 * R.random()) for _ in range(int(d * 5))])
S = {
 'mq_pas1': lambda: articule(0), 'mq_pas2': lambda: articule(1), 'mq_pas3': lambda: articule(2),
 'mq_arret': lambda: Z.room(mix(.5, (0, claque(255), 1.), (.018, claque(540), .4), (.02, bp(noise(.12) * env(.12, .008, 34), 1200, 5000), .14)), .9, .28, 2200),
 'mq_socle': lambda: Z.room(mix(1.5, (0, bois(.5, 78), 1.2), (.0, claque(230), .6), (.17, bois(.5, 84), .9), (.17, claque(330), .5), (.30, grince(.7, 60, 92), .28), (.95, claque(480), .22)), 1.1, .3, 2000),
 # deux temps de l'aiguille, la pédale, la bielle qui tape
 'couseuse': lambda: (lambda n, p: boucle(mix(n * p + .35, *[(i * p, mix(p + .10, (0, claque(880 + 40 * (i % 3)), .55), (p * .48, claque(620), .42), (0, bp(noise(.05) * env(.05, .004, 60), 2200, 7000), .30), (p * .2, modes(.12, [(1480, .3, 60), (2700, .2, 80)]), .16)), .8 + .2 * (i % 2)) for i in range(n + 3)], *[(j * p * 2.6, grince(.34, 72, 120), .16) for j in range(int(n / 2.6) + 1)], (0, lp(noise(n * p + .35), 150) * .9, .35))))(26, .152),
 'nuit': lambda: Z.room(mix(1.8, (0, modes(1.6, [(100, .5, 3.4), (200, .3, 4), (300, .22, 5)], .004) * (1 + .4 * np.sin(2 * np.pi * 27 * T(1.6))), .8), *[(a, bp(noise(.03) * env(.03, .0005, 140), 1800, 9000), .35) for a in (0, .07, .11, .24, .31)], (.42, claque(190), .9), (.42, lp(noise(.5) * env(.5, .004, 9), 140), 1.4)), 1.6, .35, 2600),
 # elle glisse : la cape qui frotte, l'anse qui grince, les clés, le souffle de la flamme
 'vl_ronde': lambda: boucle(Z.room(mix(6.4, (0, flamme(6.4), .55), *[(i * 1.5 + .1, souffle(1.35, 700, 3600, .5), .34) for i in range(4)], *[(.35 + i * 1.5, grince(.42, 260 + 30 * (i % 2), 390), .20) for i in range(4)], *[(.62 + i * 1.5, cles(.7, 5), .11) for i in range(4)]), 1.2, .3, 3600)[:int(6.4 * SR)], .5),
 'vl_allume': lambda: Z.room(mix(2.2, (0, souffle(1.5, 120, 900, .12), 1.5), (0, souffle(1.1, 900, 5200, .08), .45), (.05, flamme(1.9) * env(1.9, .03, 1.7), 1.), (.02, cuivre(1.4, 540, 4), .22), (.1, voixfant(1.6, 262, U), .30)), 1.8, .4, 3200),
 'vl_vue': lambda: Z.room(mix(1.7, (0, voixfant(1.5, np.linspace(440, 523, int(1.5 * SR)), U) * np.linspace(.2, 1, int(1.5 * SR)), .7), (0, souffle(1.4, 1200, 5200, .7), .5), (.1, cuivre(1.4, 1320, 3.), .12)), 1.4, .45, 5000),
 # les pièces rondes : bois qui frotte, cliquet, et quelques notes de boîte à musique (une phrase par quart de tour)
 **{f'manege{i + 1}': (lambda N: lambda: Z.room(mix(2.9, (0, grince(1.7, 46, 62) * np.hanning(int(1.7 * SR))[:len(grince(1.7, 46, 62))], .55), (0, lp(noise(1.75), 160) * np.hanning(int(1.75 * SR)), 1.1), *[(.06 + k * .115, claque(720 + 60 * (k % 2)), .16) for k in range(14)], (1.66, bois(.4, 96), .8), (1.67, claque(300), .35), *[(.10 + k * .40, lame(1.5, 440 * 2 ** ((n - 69) / 12)), .55) for k, n in enumerate(N)]), 1.2, .32, 5200))(n) for i, n in enumerate([(88, 84, 86, 79), (81, 84, 88, 86), (88, 91, 86, 84), (83, 79, 81, 76)])},
 # 1987 : semelles de cuir et craie qui crisse, règle de bois, et le temps qui se retourne comme une page
 'ma_pas1': lambda: Z.room(mix(.7, (0, bois(.3, 150), .75), (.01, lp(noise(.12) * env(.12, .004, 34), 900), .9), (.085, claque(420), .30), (.03, bp(noise(.30) * env(.30, .05, 13), 2600, 7200), .13)), .9, .34, 3600),
 'ma_pas2': lambda: Z.room(mix(.7, (0, bois(.3, 134), .75), (.01, lp(noise(.12) * env(.12, .004, 34), 820), .9), (.095, claque(380), .30), (.04, bp(noise(.34) * env(.34, .06, 12), 2300, 6800), .14)), .9, .34, 3600),
 'ma_regle': lambda: Z.room(mix(1.4, (0, claque(620), 1.0), (.0, modes(.5, [(410, 1, 22), (1130, .5, 34), (2260, .25, 48)]), .9), (.34, claque(560), .5), (.34, modes(.4, [(390, 1, 24), (1080, .4, 36)]), .45)), 1.3, .40, 4600),
 'ma_tape': lambda: Z.room(mix(1.6, (0, modes(1.5, [(318, 1, 5), (842, .8, 6.5), (1507, .6, 8), (2410, .4, 11), (3720, .2, 16)]), 1), (0, claque(900), .5)), 1.6, .42, 5200),
 'ma_doigt': lambda: Z.room(mix(.5, (0, claque(1500), .55), (.02, bois(.2, 260), .3), (.10, bp(noise(.2) * env(.2, .04, 18), 900, 3800), .10)), .6, .3, 4200),
 'craie': lambda: Z.room(mix(.9, *[(k * .19, bp(noise(.17) * np.hanning(int(.17 * SR)), 900, 4200), .55) for k in range(4)]), .5, .22, 5000),
 'temps': lambda: Z.room(mix(4.2, (0, (modes(1.9, [(f, 1 / (i + 1), 2.6) for i, f in enumerate((262, 392, 523, 784, 1047, 1568))])[::-1]), .55), (.2, (noise(1.7) * np.linspace(0, 1, int(1.7 * SR)) ** 3) , .10), (1.9, modes(2.2, [(f, 1 / (i + 1), 1.9) for i, f in enumerate((392, 587, 784, 1175, 1568))]), .60), (1.88, lp(noise(.5) * env(.5, .005, 9), 260), .8)), 2.4, .5, 7000),
 'pousse': lambda: Z.room(mix(3.2, *[(k * .23 + .04 * np.sin(k * 5), grince(.5 + .1 * (k % 3), 70 + 9 * (k % 4), 118 + 14 * (k % 3)), .34) for k in range(10)], *[(k * .31, bois(.35, 78 + 11 * (k % 5)), .5) for k in range(8)], (.2, bp(noise(2.8) * np.hanning(int(2.8 * SR)), 1800, 7000), .16)), 1.6, .36, 5200),
 'glisse': lambda: Z.room(mix(2.6, (0, lp(noise(2.0) * np.hanning(int(2.0 * SR)) ** .4, 420), 1.0), *[(k * .27, grince(.36, 88, 104 + 9 * (k % 3)), .30) for k in range(7)], (2.02, bois(.5, 70), 1.0), (2.05, claque(260), .4)), 1.2, .34, 4200),
 # les bains : la glace qui prend, qui craque, qui cède ; ce qui nage et ce qui cogne dessous
 'no_gele': lambda: Z.room(mix(2.0, (0, hp(noise(1.1) * env(1.1, .05, 4), 3800), .30), *[(.02 + .07 * k + .02 * np.sin(k * 7), modes(.5, [(1900 + 370 * ((k * 5) % 7), 1, 16), (3100 + 410 * ((k * 3) % 5), .5, 24)]), .22 * (1 - k / 16)) for k in range(14)], (.0, bp(noise(.9) * env(.9, .02, 6), 300, 1500), .35)), 1.6, .42, 8000),
 'no_fond': lambda: Z.room(mix(1.3, *[(.0 + .11 * k + .03 * np.sin(k * 5), claque(700 + 260 * (k % 4), .5), .34 * (1 - k / 9)) for k in range(7)], (.35, bp(noise(.7) * env(.7, .10, 7), 500, 2400), .20)), 1.3, .40, 6000),
 'no_craque': lambda: Z.room(mix(2.4, (0, claque(340), 1.0), (.0, modes(1.1, [(182, 1, 7), (431, .6, 10), (977, .35, 15)]), .75), *[(.05 + .055 * k, claque(560 + 210 * (k % 5), .4), .5 * (1 - k / 13)) for k in range(11)], (.18, lp(noise(1.4) * env(1.4, .06, 4), 900), .8), (.3, bp(noise(1.2) * env(1.2, .1, 4.5), 1200, 5200), .16)), 1.8, .46, 6400),
 'no_toc': lambda: Z.room(mix(.7, (0, modes(.5, [(96, 1, 14), (203, .7, 19), (467, .28, 30)]), 1.0), (0, lp(noise(.08) * env(.08, .002, 60), 700), .5), (.16, modes(.45, [(90, 1, 15), (190, .6, 20)]), .55)), 1.1, .5, 2400),
 'no_plouf': lambda: Z.room(mix(2.6, (0, lp(noise(.7) * env(.7, .012, 6), 700), 1.1), (.04, bp(noise(1.5) * env(1.5, .06, 3.4), 700, 4200), .45), *[(.35 + .12 * k + .03 * np.sin(k * 3), np.sin(2 * np.pi * np.cumsum(np.linspace(260 + 60 * (k % 4), 620 + 90 * (k % 3), int(.09 * SR))) / SR) * env(.09, .01, 26), .20 * (1 - k / 11)) for k in range(9)]), 1.8, .44, 5200),
 'no_nage': lambda: Z.room(mix(2.0, (0, bp(noise(1.7) * np.hanning(int(1.7 * SR)), 160, 900), .9), *[(.4 + .17 * k, np.sin(2 * np.pi * np.cumsum(np.linspace(180 + 40 * k, 420 + 60 * k, int(.08 * SR))) / SR) * env(.08, .01, 28), .12) for k in range(4)]), 1.6, .5, 2200),
 'no_bonde': lambda: Z.room(mix(4.6, *[(.07 * k, modes(.25, [(1250 + 140 * (k % 3), 1, 30), (2700 + 210 * (k % 4), .5, 44)]), .30) for k in range(9)], (.62, claque(210), .9), (.62, modes(1.8, [(71, 1, 3.2), (146, .6, 4.5), (311, .25, 7)]), 1.0), (.9, lp(noise(3.4) * np.hanning(int(3.4 * SR)), 520), 1.0), (1.4, bp(noise(2.6) * np.hanning(int(2.6 * SR)) * (1 + .7 * np.sin(np.linspace(0, 60, int(2.6 * SR)))), 260, 1300), .45)), 2.2, .46, 4600),
 'ec_canne': lambda: Z.room(mix(.9, (0, modes(.35, [(142, 1, 22), (318, .7, 30), (655, .35, 44)]), 1.0), (0, claque(900, .5), .45), (.012, lp(noise(.10) * env(.10, .002, 60), 900), .4)), 1.2, .38, 3200),
 'ec_chut': lambda: Z.room(mix(1.7, (0, bp(noise(1.15) * env(1.15, .14, 1.9), 2300, 7200), .85), (0, bp(noise(1.15) * env(1.15, .20, 2.2), 900, 1900), .22), (1.12, hp(noise(.05) * env(.05, .002, 80), 2600), .6)), 1.4, .42, 6500),
 'ec_oreille': lambda: Z.room(mix(1.8, (0, modes(1.5, [(211, 1, 3.4), (424, .5, 4.6), (846, .22, 7)]), .45), (.05, bp(noise(.9) * env(.9, .22, 4), 300, 900), .6), (.10, modes(.3, [(1310, 1, 24), (2620, .4, 34)]), .12)), 1.6, .5, 2600),
 'ec_bong': lambda: Z.room(mix(4.6, (0, modes(4.4, [(196, 1, .9), (392.6, .55, 1.4), (541, .42, 1.9), (784, .30, 2.4), (1058, .16, 3.4), (1720, .06, 6)], .003), 1.0), (0, lp(noise(.05) * env(.05, .001, 90), 1800), .5), (0, modes(.5, [(88, 1, 12)]), .5)), 2.6, .42, 4200),
 'ec_cles': lambda: Z.room(mix(.8, *[(.0 + .055 * k + .012 * np.sin(k * 7), modes(.45, [(2350 + 420 * ((k * 3) % 5), 1, 17), (4150 + 530 * ((k * 2) % 4), .5, 26), (6700, .15, 40)]), .30 * (1 - k / 8)) for k in range(6)]), .8, .3, 9000),
 'ec_page': lambda: Z.room(mix(.9, (0, hp(noise(.42) * env(.42, .12, 8), 2400), .5), (.0, bp(noise(.42) * env(.42, .10, 9), 700, 2600), .35), (.30, claque(1500, .5), .16), *[(.04 + .035 * k, hp(noise(.02) * env(.02, .002, 160), 3000), .30) for k in range(8)]), 1.0, .28, 7500),
 'no_lueur': lambda: Z.room(mix(1.8, *[(.05 * k, modes(1.4, [(f, 1, 3.6), (f * 2.01, .3, 6)]), .30) for k, f in enumerate((587, 740, 880, 1175))]), 1.8, .5, 5200),
 'po_pas1': lambda: Z.room(mix(.45, (0, claque(1180), .8), (.004, modes(.2, [(2100, .5, 60), (3400, .3, 80)]), .4), (.02, bp(noise(.16) * env(.16, .03, 26), 1800, 6000), .12)), .7, .25, 4200),
 'po_pas2': lambda: Z.room(mix(.45, (0, claque(1010), .8), (.004, modes(.2, [(1850, .5, 60), (3050, .3, 80)]), .4), (.03, bp(noise(.18) * env(.18, .03, 24), 1600, 5600), .12)), .7, .25, 4200),
 'sonnette': lambda: Z.room(mix(3.6, *[(.02 + i * .105 + R.random() * .012, cuivre(1.7, 1560 + 24 * (i % 2), 5.2), .95 * np.exp(-i * .115)) for i in range(17)], (0, grince(.2, 180, 300), .25)), 1.5, .3, 6500),
 'trousseau': lambda: mix(1.1, (0, cles(1.0, 13), .8), (.0, bp(noise(.2) * env(.2, .02, 22), 800, 3800), .25)),
 'armoire': lambda: Z.room(mix(1.1, (0, grince(.55, 74, 128), .55), (0, souffle(.5, 300, 1600, .5), .22), (.52, bois(.36, 112), .9), (.53, claque(520), .35), (.6, mix(.4, *[(R.random() * .3, claque(1500 + R.random() * 700), .10) for _ in range(5)]), .8)), .8, .22, 2200),
}
def make(k):
    Z.R = np.random.default_rng(zlib.crc32(k.encode())); globals()['R'] = Z.R; x = hp(np.asarray(S[k](), float), 32); x = x / np.abs(x).max() * .86; b = k in ('couseuse', 'vl_ronde')
    if not b: e = np.flatnonzero(np.abs(x) > .004)[-1]; x = x[:min(len(x), e + 800)]; n = int(.02 * SR); x[-n:] *= np.linspace(1, 0, n)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '72k', f'{OUT}/{k}.mp3'], input=(np.clip(x, -1, 1) * 32000).astype('<i2').tobytes(), check=True); return k, round(float(np.sqrt((x ** 2).mean())), 3), round(len(x) / SR, 2)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: [print(*r) for r in ex.map(make, sys.argv[1:] or S)]

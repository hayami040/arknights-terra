"""五面旗的旗面：底色、花纹照官方部族卡 Avg_ac12_5/6/7/9 和门票 夏活2022_09，徽记用 emblems.json 里描好的。嘉维尔意志和际崖城没有可用的徽记，只印花纹。
用法：art/r.sh …/flag.py     写 out/orgs/acahualla/forest/flag_<代号>.png（带透明边）"""
import json, pathlib, sys, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as blur, zoom
H = pathlib.Path(__file__).resolve(); O = H.parents[4] / 'out/orgs/acahualla/forest'; sys.path.insert(0, str(H.parents[1])); sys.path.insert(0, str(H.parent)); from cloth_paint import shape, EMB; from world import fb, st
W, HH = 800, 1880; Y, X = np.mgrid[0:HH, 0:W].astype(np.float32); hexa = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
def tri(a, up=True, ox=0.):
    b = a * .88; r = np.floor(Y / b); fy = Y / b - r; x = (X / a + ox + (r % 2) * .5) % 1; return (np.abs(x - .5) * 2 < (fy if up else 1 - fy) * .90).astype(np.float32)
def chev(p, k=.55): return ((Y / p + np.abs((X / 170) % 2 - 1) * 170 * k / p) % 1 < .46).astype(np.float32)
def lattice(a):
    u, v = X / a, Y / (a * 1.15); k = np.floor(v * 2); d = np.abs((u + .5 * (k % 2)) % 1 - .5) + np.abs((v * 2) % 1 - .5); return ((d > .30) & (d < .46)).astype(np.float32)
def bits(a, keep, seed, ox=0.):
    """一排排三角，随机缺几个：keep 是每一处留下的机会"""
    b = a * .88; r = np.floor(Y / b); c = np.floor(X / a + ox + (r % 2) * .5); q = np.abs(np.sin(r * 12.9898 + c * 78.233 + seed) * 43758.5453) % 1; return tri(a, True, ox) * (q < keep)
def band(y0, y1, soft=26): return st(y0 - soft, y0 + soft, Y) * st(y1 + soft, y1 - soft, Y)
def lay(im, m, c): return im * (1 - m[..., None]) + hexa(c) * m[..., None]
def emblem(im, k, w, cy, ink):
    e = EMB[k]; s = w / e['size'][0]; x, y = (W - w) / 2, cy - e['size'][1] * s / 2
    for q in e['parts']: im = lay(im, shape(q['d'], s, x, y, (W, HH)).astype(np.float32), ink.get(q['role'], '#f4f4ee'))
    return im
def base(c): return np.zeros((HH, W, 3), np.float32) + hexa(c)
def senran():
    im = base('#f2c500'); im = lay(im, tri(74) * band(0, 330), '#1a1404'); im = lay(im, tri(74, False) * band(1330, 1560), '#1a1404'); im = lay(im, tri(37) * band(1600, 1880), '#1a1404'); im = lay(im, band(352, 366, 2) + band(1290, 1304, 2), '#1a1404'); return emblem(im, 'senran', 700, 800, {'body': '#120e03', 'head': '#77756c'})
def flint():
    im = base('#1c1611'); s = st(66, 70, X) * st(262, 258, X) + st(538, 542, X) * st(734, 730, X); mid = st(306, 310, X) * st(494, 490, X); im = lay(im, np.clip(s, 0, 1), '#2ba58c'); im = lay(im, mid * band(1180, 1880), '#2ba58c'); im = lay(im, chev(64) * np.clip(s, 0, 1) * band(0, 380), '#1c1611'); im = lay(im, tri(60) * np.clip(s + mid, 0, 1) * band(1240, 1880), '#1c1611'); return emblem(im, 'flint', 690, 790, {'body': '#1c1611', 'lines': '#f6f7f2', 'gem': '#f6f7f2'})
def inam():
    im = base('#4a4d53'); im = lay(im, lattice(118) * (band(0, 420) + band(1210, 1880)), '#17181b'); d = np.abs(X - W / 2) / 390 + np.abs(Y - 800) / 390; im = lay(im, st(1.02, 1.0, d) * .55, '#75797f'); return emblem(im, 'inam', 640, 800, {'squares': '#f6f6f4', 'gold': '#f2a31f', 'holes': '#5d6066'})
def gwill():
    im = base('#4f6a16'); s = ((X + Y) / 150 % 1 < .5).astype(np.float32); im = lay(im, s * (band(0, 470) + band(1330, 1880)), '#dfd21c'); im = lay(im, chev(92, .9) * band(560, 1240) * .9, '#7f9a1c'); return lay(im, band(500, 520, 2) + band(1282, 1302, 2), '#dfd21c')
def durin():
    im = base('#2f49bd'); im = lay(im, bits(100, .30 + .75 * st(620, 60, Y), 3) * band(-90, 620, 4), '#ffd21f'); im = lay(im, bits(100, .30 + .75 * st(1180, 1800, Y), 5, .5) * band(1180, 1980, 4), '#ffd21f'); im = lay(im, tri(800 / 3) * band(704, 1174, 2), '#ffd21f'); return im
for k, f in dict(senran=senran, flint=flint, inam=inam, gwill=gwill, durin=durin).items():
    im = f(); n = fb(X / 90, Y / 90, 320, 5); wear = st(.60, .74, fb(X / 26, Y / 60, 330, 4) * .6 + n * .4); im = im * (1 - .30 * wear[..., None]) + np.array([196, 190, 172]) * .30 * wear[..., None]; weave = 1 + .05 * np.sin(X * 1.9) * np.sin(Y * 1.9); im = im * weave[..., None] * (.80 + .34 * n[..., None]); im = im * (1 - .30 * st(HH - 420, HH, Y)[..., None])            # 磨旧、布纹、下摆沾泥
    e = 10 * (fb(X[0] / 46, 0 * X[0], 340) - .5); bot = HH - 34 - 70 * np.abs((X[0] / W * 5) % 1 - .5) * 2 * .55 - 24 * fb(X[0] / 22, 0 * X[0], 341, 3); al = (Y < bot[None]) & (X > 9 + 9 * fb(Y / 40, 0 * Y, 342)) & (X < W - 9 - 9 * fb(Y / 40, 0 * Y, 343))
    Image.fromarray(np.dstack([np.clip(im, 0, 255), blur(al.astype(np.float32), .8) * 255]).astype(np.uint8)).save(O / f'flag_{k}.png')
print('好了')

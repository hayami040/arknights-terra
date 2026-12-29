"""档案用的大旗面：同一面旗走近了看，徽记在上半，下半留白给人名。用法：art/r.sh …/card.py [代号 …]    写 out/orgs/acahualla/forest/card_<代号>.png"""
import sys, pathlib; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]; H0 = pathlib.Path(__file__).resolve(); sys.path.insert(0, str(H0.parent)); import numpy as np; from PIL import Image, ImageDraw, ImageFont
import importlib.util; src = (H0.parent / 'flag.py').read_text().split('for k, f in dict(')[0].replace('W, HH = 800, 1880', 'W, HH = 1728, 2220'); ns = {'__file__': str(H0)}; exec(compile(src, 'flag', 'exec'), ns); globals().update({k: v for k, v in ns.items() if not k.startswith('__')})
def edge(im, a, ink, top=230, foot=1960, thick=8):
    """上下两条花边：一大排一小排三角"""
    im = lay(im, tri(a) * band(-60, top, 1), ink); im = lay(im, band(top + 22, top + 22 + thick, 1), ink); im = lay(im, tri(a, False) * band(foot, 2300, 1), ink); return lay(im, band(foot - 22 - thick, foot - 22, 1), ink)
def senran(): return emblem(edge(base('#eab012'), 144, '#1a1404'), 'senran', 1240, 800, {'body': '#120e03', 'head': '#77756c'})
def flint():
    im = base('#1c1611'); s = sum(st(a, a + 3, X) * st(b + 3, b, X) * (Y < 1235 - np.abs(X - (a + b) / 2) * .8) for a, b in ((120, 470), (1258, 1608))).astype(np.float32); im = lay(im, s, '#2ba58c'); im = lay(im, chev(96, .62) * s * band(0, 620, 1), '#1c1611'); im = lay(im, tri(144) * band(1960, 2300, 1) + band(1932, 1940, 1), '#2ba58c'); return emblem(im, 'flint', 1180, 770, {'body': '#1c1611', 'lines': '#f6f7f2', 'gem': '#f6f7f2'})
def inam():
    im = base('#474a50'); im = lay(im, lattice(216) * (band(-50, 250, 1) + band(1950, 2300, 1)), '#16171a'); d = (np.abs(X - W / 2) + np.abs(Y - 800)) / 800; im = lay(im, st(1.004, 1.0, d) * .45, '#74787e'); return emblem(im, 'inam', 1020, 800, {'squares': '#f6f6f4', 'gold': '#f2a31f', 'holes': '#5a5d63'})
def gwill():
    im = base('#4b6614'); s = ((X + Y) / 260 % 1 < .5).astype(np.float32); im = lay(im, s * (band(-60, 270, 1) + band(1930, 2300, 1)), '#dfd21c'); im = lay(im, chev(150, 1.1) * band(330, 1250, 60) * .55, '#6d8a18'); return lay(im, band(292, 302, 1) + band(1896, 1906, 1), '#dfd21c')
def durin(): return edge(lay(base('#2f49bd'), bits(192, .22, 8) * band(300, 1240, 90) * .22, '#8fa4ff'), 192, '#ffd21f', 338)
for k in ARG or ('senran', 'flint', 'inam', 'gwill', 'durin'):
    im = {'senran': senran, 'flint': flint, 'inam': inam, 'gwill': gwill, 'durin': durin}[k](); plain = base({'senran': '#eab012', 'flint': '#1c1611', 'inam': '#474a50', 'gwill': '#4b6614', 'durin': '#2f49bd'}[k])
    if k in ('gwill', 'durin'):                                                              # 没有可用徽记的两家：部族名写大
        t = Image.new('L', (W, HH)); D = ImageDraw.Draw(t); f = ImageFont.truetype('/System/Library/Fonts/PingFang.ttc' if pathlib.Path('/System/Library/Fonts/PingFang.ttc').exists() else '/System/Library/Fonts/STHeiti Medium.ttc', 330 if k == 'gwill' else 400); rows = ['嘉维尔', '意志'] if k == 'gwill' else ['际崖城']
        for i, r in enumerate(rows): b = D.textbbox((0, 0), r, font=f, stroke_width=9); D.text(((W - b[2] - b[0]) / 2, (440 if k == 'gwill' else 590) + i * 400), r, font=f, fill=255, stroke_width=9, stroke_fill=255)
        dry = st(.30, .44, fb(X / 9, Y / 120, 350, 4) * .5 + fb(X / 60, Y / 60, 356, 4) * .5); im = lay(im, np.asarray(t, np.float32) / 255 * dry, '#f6f3e6')
    n = fb(X / 190, Y / 190, 320, 5); wear = st(.56, .70, fb(X / 16, Y / 22, 330, 5) * .55 + n * .45)[..., None]; im = im * (1 - .62 * wear) + (plain * .86 + 24) * .62 * wear; im = im * (.84 + .30 * n[..., None]); dirt = st(HH - 520, HH, Y + 260 * (fb(X / 130, Y / 90, 338, 4) - .5))[..., None]; im = im * (1 - .42 * dirt) + np.array([74, 58, 40]) * .42 * dirt; stain = st(.63, .70, fb(X / 240, Y / 240, 344, 5))[..., None]; im = im * (1 - .16 * stain)
    warp = 1 + .055 * (fb(X / 3.1, Y / 60, 360, 2) - .5) * 2 + .055 * (fb(X / 60, Y / 3.1, 362, 2) - .5) * 2; im = im * warp[..., None]                                                 # 粗布的经纬线
    e = lambda a, s: 10 + 22 * fb(a / 60, 0 * a, s, 4) + 9 * fb(a / 9, 0 * a, s + 1, 2); al = (X > e(Y, 370)) & (X < W - e(Y, 372)) & (Y > 4) & (Y < HH - 26 - 60 * fb(X / 110, 0 * X, 374, 4) - 14 * fb(X / 9, 0 * X, 376, 2)); [al := al & ~((np.abs(X - x - .1 * (Y - y)) < w * (Y - y) / l) & (Y > y)) for x, y, w, l in ((560, HH - 230, 10, 230), (1330, HH - 330, 16, 330))]
    Image.fromarray(np.dstack([np.clip(im, 0, 255), blur(al.astype(np.float32), .8) * 255]).astype(np.uint8)).save(O / f'card_{k}.png'); print('旗面', k)

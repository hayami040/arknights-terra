"""把 hall.py 一组组渲好的灯合成两张底图（亮着、灯灭）和九束追光，再调色。明暗、颜色都在这里改，不用重渲。
用法：art/r.sh art/orgs/afterglow/hall_paint.py wide|tall [crop：只看试渲的那一块]      产物 out/orgs/afterglow/：<wide|tall>_lit.png、_dark.png、_pool1..9.png、_pick示意.png"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[3]; which = sys.argv[1]; CROP = 'crop' in sys.argv; OUT = ROOT / 'out/orgs/afterglow'; SRC = OUT / f'hall_{which}{"_crop" if CROP else ""}'; OUT = SRC if CROP else OUT; SEAT = json.loads((ROOT / 'art/orgs/afterglow/seats.json').read_text())[which]
(W, H), (PX, PY) = SEAT['size'], {'wide': (240, 90), 'tall': (70, 60)}[which]; geo = np.load(SRC / 'geo.npz'); z = np.minimum(geo['depth'], 60.); idx = geo['index']; names = {v.split(':')[1]: int(v.split(':')[0]) for v in geo['names']}; h, w = z.shape; C0, C1, C2, C3 = (float(v) for v in geo['crop']); k = w / (C2 - C0); ZB = {'wide': 1540 * 8.636 / (SEAT['floor'][0] + 175), 'tall': 1500 * 14.11 / (SEAT['floor'][0] + 495)}[which]; (FB, FF), CX = SEAT['floor'], W / 2
get = lambda n: np.maximum(np.load(SRC / f'{n}.npy').astype(np.float32), 0); is_ = lambda *n: np.isin(idx, [names[i] for i in n]); G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), max(s * k, .3)); W_ = np.array([.2126, .7152, .0722], np.float32); lum = lambda a: a @ W_
hexc = lambda q: np.array([int(q[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; lin = lambda q: np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4).astype(np.float32); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055).astype(np.float32)
ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32); X, Y = np.meshgrid((np.arange(w, dtype=np.float32) + .5) / k + C0, (np.arange(h, dtype=np.float32) + .5) / k + C1)
air = np.zeros((h, w, 3), np.float32) if CROP else cv2.resize(get('air'), (w, h), interpolation=cv2.INTER_CUBIC); s = 1 if which == 'wide' else .8
def wide_blur(a, r):
    """大半径的模糊先缩小再算，快"""
    q = max(1, int(r * k / 6)); b = cv2.resize(a, (w // q, h // q), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(b, (0, 0), r * k / q), (w, h), interpolation=cv2.INTER_LINEAR)
def film(x):
    """胶片那种曲线：暗处压得住，亮处慢慢发白"""
    a = np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1); g = lum(x)[..., None]; b = np.clip((g * (2.51 * g + .03)) / (g * (2.43 * g + .59) + .14), 0, 1) * x / np.maximum(g, 1e-5); return np.clip(a * .72 + np.minimum(b, 1) * .28, 0, 1)
def glow(x, near=.10, far=.07, cut=.55):
    """最亮的地方往外晕一点：近的一圈、远的一片"""
    b = np.maximum(x - cut, 0); b = b / (1 + b * .25); return x + wide_blur(b, 3.) * near + wide_blur(b, 16.) * near * .8 + wide_blur(b, 70.) * far * np.array([1., .74, .52], np.float32)
def grade(a, sat, lo, hi):
    """暗处往酒红里收，亮处往象牙里收"""
    g = lum(a)[..., None]; a = g + (a - g) * sat; a = a + hexc(lo) * (.055 * (1 - ramp(g, 0, .34))); return a * (1 + (hexc(hi) / lum(hexc(hi)) - 1) * .30 * ramp(g, .25, .9))
side = ramp(np.hypot((X - CX) / (W * .60), (Y - (FB + FF) / 2) / (H * .74)), .34, 1.10); ground = is_('floor', 'step', 'brass') & (Y > FB - 60 * s)
def lights(d): return sum(get(n) * v * np.array(c, np.float32) for n, (v, c) in d.items())
on = ground[..., None]; near_ = np.exp(-(((X - CX - 10 * s) / (400 * s)) ** 2 + ((Y - FB - (FF - FB) * .56) / (185 * s)) ** 2) ** .85)[..., None]
L = lights(dict(top=(1.25, (1, .94, .90)), back=(.80, (1, .92, .88)), seat=(.62, (1, .84, .84)), fill=(.80, (1, .96, .98)), gold=(1., (1, .96, .90)), desk=(3.6, (1, .90, .86)), house=(.50, (1, .88, .90)), piano=(.95, (1, .95, .88)), dim=(.6, (1, 1, 1)))); red = get('red') * np.array([1, .84, .80], np.float32)
g = lum(L)[..., None]; deep_ = 1 if which == 'wide' else .50          # 竖窗的镜头更高，台面迎光，要多压一些，弦和名字才看得清
L = np.where(on, (g + (L - g) * .60) * (.19 + .86 * near_) * deep_ * np.array([1.02, .97, .97], np.float32), L * 1.25) + red * np.where(on, .28 - .14 * near_, 1.75) * np.array([.92, 1.12, 1.05], np.float32)          # 台面收掉黄，中间一片亮，往四边沉下去；墙上的红单独加
L = L * np.where(on, 1, 1 - .12 * side[..., None])
behind = ramp(z, ZB - 1.5, ZB + 1.5); beam = air * (.55 + .75 * behind)[..., None]          # 光柱在钢琴后面看得清，在前面淡，不糊住黑漆
mouth = (np.exp(-((X - CX - 6 * s) / (165 * s)) ** 2 - ((Y + PY + 20) / (250 * s)) ** 2))[..., None] * lin(hexc('#ffe2b8')); L = L + beam * .80 * np.array([1., .88, .76], np.float32) + mouth * .20
fog = ramp(z, 21, 27)[..., None]; L = L + fog * wide_blur(L, 40.) * .10
lit = srgb(film(glow(L) * 1.12)); lit = grade(lit, .94, '#3a0a14', '#ffe9cc')
Dk = lights(dict(dim=(5.4, (.80, .92, 1.10)), red=(.026, (1, .8, .8)), seat=(.09, (1, .8, .8)), gold=(.05, (1, .9, .9)))) + air * .13 * np.array([.8, .84, 1.], np.float32); Dk = Dk * (1 - .50 * side)[..., None] * np.where(on, .5 + .5 * deep_, 1); dark = srgb(film(glow(Dk, .06, .04) * .92)); dark = grade(dark, .82, '#1a0a16', '#e8e4f0') * .90
edge = np.hypot((X - CX) / (W * .64), (Y - H * .48) / (H * .70)); vig = 1 - .58 * ramp(edge, .62, 1.30); far = np.minimum(np.minimum(X + PX, W + PX - X) / 90, np.minimum(Y + PY, H + PY - Y) / 34); BG = hexc('#0b0608'); melt = ramp(far, 0, 1)[..., None]
out_ = lambda a: np.maximum(a * vig[..., None] * melt + BG * (1 - melt), BG * .55)
def dust(n, seed, x0, sx, y0, sy):
    """光里浮着的尘：大小不一，近的虚、远的实"""
    r_ = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); b = a.copy()
    for _ in range(n):
        px_, py_ = r_.normal(x0, sx), r_.uniform(y0, sy); q = r_.uniform(.3, 1.) ** 2.4; i_, j_ = int((py_ + PY) * k), int((px_ + PX) * k); big = r_.random() < .10
        if 6 < i_ < h - 7 and 6 < j_ < w - 7: cv2.circle(b if big else a, (j_, i_), max(1, round((r_.uniform(1.8, 3.2) if big else r_.uniform(.35, 1.)) * k)), float(q * (.35 if big else 1)), -1, cv2.LINE_AA)
    return (G(a, .35) + G(b, 1.1))[..., None]
screen = lambda a, b: 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(b, 0, 1)); bright = np.clip(.18 + lum(air)[..., None] / max(float(np.percentile(lum(air), 99)), 1e-5), 0, 1)
lit = screen(lit, dust(260, 5, CX, 360 * s, -40, FF) * .62 * bright * hexc('#ffe9cb')); dark = screen(dark, dust(110, 6, CX, 380 * s, -40, FF) * .26 * hexc('#d2cad0'))
def crisp(a): return a + (a - G(a, .7)) * .28                      # 收一点边，缩小了也利落
grain = cv2.GaussianBlur(np.random.default_rng(1).normal(size=(h, w)).astype(np.float32), (0, 0), .7)[..., None]; save = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT / f'{which}_{n}.png')
lit, dark = out_(crisp(lit)) + grain * .008, out_(crisp(dark)) + grain * .005; save(lit, 'lit'); save(dark, 'dark')
if CROP: raise SystemExit
who = list(geo['who']); me = who.index('黑键'); seen = None
for i in range(9):                                                   # 追光：颜色按“叠上去等于加光”算，木纹、反光都留着
    q = get(f's{i}') * 1.45; q = lum(q)[..., None] * .52 + q * .48; p = srgb(film(glow(q * np.array([1.03, .99, .92], np.float32), .08, .05))) * melt; save(p, f'pool{i + 1}'); seen = p if i == me else seen
x0, _, r, foot = SEAT['at']['黑键']; v = np.clip((Y + PY) / (foot + PY + 20), 0, 1.2); half = r * (.55 + 1.35 * v); u = (X - x0) / half; b = ramp(1 - np.abs(u), 0, .3) * (1 - ramp(v, .9, 1.08)) * .20; save(screen(screen(dark, seen), b[..., None] * hexc('#fbe9cd')), 'pick示意'); print('好', which, w, h)

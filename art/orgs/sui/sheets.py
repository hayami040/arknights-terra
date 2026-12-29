"""档案用的几张料：拓本的墨、宣纸、左边那幅布。都是算出来的，没有抠官方图。
用法：art/r.sh art/orgs/sui/sheets.py       写 site/orgs/sui/img/ 里的 ink-*.webp、paper.webp、strip.webp（strip 要先 hall.sh 单 亮 3 96 空）
墨分五张灰图，网页里由 ink.js 叠起来；都能四边接着铺：
  fleck 石花：碑面坑洼上不去墨，漏出的白点、碎片、裂纹、划痕        tooth 纸的粗细：墨干的时候先断在哪
  hair  笔丝：横着的一道道，边上和墨头拖出来的毛                    dabs  拓包一下下拍出来的浓淡
  order 先后：小的先黑"""
import pathlib
import numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter as G
R = pathlib.Path(__file__).resolve().parents[3]; IMG = R / 'site/orgs/sui/img'; IMG.mkdir(exist_ok=True); g = np.random.default_rng(41); N = 1024
def f(*s, n=N): v = G(g.normal(size=(n, n)), s if len(s) > 1 else s[0], mode='wrap'); return v / v.std()
def even(v): r = np.empty(v.size, np.float32); r[np.argsort(v, None)] = np.linspace(0, 1, v.size); return r.reshape(v.shape)                              # 拉成 0 到 1 一样多，网页里拿它当门槛才好算
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def save(name, v, q): Image.fromarray((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)).save(IMG / f'{name}.webp', quality=q, method=6)

# 石花：细的像撒了盐，成片聚着；粗的是崩掉的碎片，边是硬的；再有几条断断续续的裂纹、几道划痕
flock, flock2 = f(58), f(74); salt = sm(3.05, 3.5, f(.8) + .62 * flock) * .80 + sm(2.75, 3.1, f(1.25) + .55 * flock2 + .2 * f(.7)) * .85; chip = sm(2.72, 2.95, f(2.6) + .50 * flock + .24 * f(1.0)) * .95 + sm(3.25, 3.42, f(5.2) + .45 * flock2 + .16 * f(1.3)) * .8
crack = sm(.030, .008, np.abs(f(64) + .16 * f(7) + .035 * f(1.6))) * sm(.75, 1.25, f(46)) * sm(-.6, .5, f(3)) * .85; scratch = np.zeros((N, N), np.float32)
for _ in range(16): x, y, a, l = g.uniform(80, N - 80), g.uniform(80, N - 80), g.normal(0, .5) + (np.pi / 2 if g.random() < .3 else 0), g.uniform(24, 90); t = np.linspace(-.5, .5, 12); bow = g.uniform(-3, 3); p = np.stack([x + np.cos(a) * l * t - np.sin(a) * bow * t * t * 4, y + np.sin(a) * l * t + np.cos(a) * bow * t * t * 4], -1); cv2.polylines(scratch, [np.round(p * 16).astype(np.int32)], False, float(g.uniform(.35, .8)), 1, cv2.LINE_AA, 4)
tooth = even(.62 * f(.9) + .45 * f(2.0) + .30 * f(.7, 5) + .30 * f(5, .7) + .22 * f(11)); fleck = np.clip(salt + chip + crack + scratch * sm(.2, .6, tooth), 0, 1) * (.68 + .32 * tooth); save('ink-fleck', fleck, 82); h = 512; save('ink-tooth', even(.62 * f(.9, n=h) + .45 * f(2.0, n=h) + .30 * f(.7, 5, n=h) + .30 * f(5, .7, n=h) + .22 * f(11, n=h)), 72)
# 笔丝：横着长长的一根根，粗细不匀，走着走着断开
save('ink-hair', even(1.0 * f(1.1, 60) + .7 * f(3.4, 90) + .45 * f(.8, 22) + .12 * f(1.0)), 76)
# 拓包：几百下圆的轻重不一的拍，一下压着一下，拍的边上略浅
M = 512; dabs = np.full((M, M), .5, np.float32); yy, xx = np.mgrid[:M, :M].astype(np.float32)
for _ in range(620): cx, cy, r, v = g.uniform(0, M), g.uniform(0, M), g.uniform(15, 31), g.normal(.5, .20); d = np.hypot((xx - cx + M / 2) % M - M / 2, ((yy - cy + M / 2) % M - M / 2) * g.uniform(.9, 1.12)) / r; a = sm(1.0, .72, d) * .62; dabs += (v - .16 * sm(.62, .92, d) - dabs) * a
save('ink-dabs', .5 + (dabs - dabs.mean()) / dabs.std() * .17 + .03 * f(1.2, n=M), 80); save('ink-order', .5 + .17 * f(19, n=M) + .09 * f(4, n=M) + .03 * f(1, n=M), 80)

# 纸：旧宣纸，帘纹细横线，长纤维，淡淡的水渍，几处折痕
y = np.arange(N)[:, None]; laid = .5 + .5 * np.sin(y * 2 * np.pi * 146 / N); fibre = np.zeros((N, N), np.float32)
for _ in range(520):
    x0, y0, a, l = g.uniform(30, N - 30), g.uniform(30, N - 30), g.uniform(0, 6.28), g.uniform(10, 34); t = np.linspace(0, 1, 10); turn = a + np.cumsum(g.normal(0, .16, 10)); p = np.stack([x0 + np.cumsum(np.cos(turn)) * l / 10, y0 + np.cumsum(np.sin(turn)) * l / 10], -1); cv2.polylines(fibre, [np.round(p * 16).astype(np.int32)], False, float(g.uniform(-1, .7)), 1, cv2.LINE_AA, 4)
v = .0045 * (laid - .5) + .010 * f(1.0) + .010 * f(26) + .014 * f(110) + .006 * f(.8, 14) + .022 * fibre - .030 * sm(2.4, 3.4, f(1.0, 5)); c = np.array([216, 210, 195]) / 255 * (1 + v)[..., None] * (1 + np.array([0, -.003, -.010]) * f(70)[..., None]); save('paper', c, 86)

# 左边那幅布
s = R / 'out/orgs/sui/strip.npz'
if s.exists():
    c = np.load(s)['rgb']; l = c / np.percentile(c, 78) * .82; l = np.where(l < .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-6) ** (1 / 2.4) - .055); m = l.mean(-1, keepdims=True); save('strip', m + (l - m) * .7, 88); print('strip', c.shape)
for q in [*IMG.glob('ink-*.webp'), IMG / 'paper.webp', IMG / 'strip.webp']: print(q.name, q.stat().st_size // 1024, 'KB')

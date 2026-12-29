"""人物页的料子：纸、横幅。都是算的。纸上的双塔版画在 plate_ink.py。
用法：art/r.sh art/orgs/twintowers/textures.py        产物 site/orgs/twintowers/img/paper.webp、banner.webp
对照：references/orgs/twintowers/pv/大图_深律人物页_奖章.jpg（PV 0:52.4）"""
import json, pathlib
import cv2, numpy as np
from PIL import Image
from scipy import ndimage as N
ROOT = pathlib.Path(__file__).resolve().parents[3]; IMG = ROOT / 'site/orgs/twintowers/img'; IMG.mkdir(parents=True, exist_ok=True)
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; save = lambda a, n, q=88: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(IMG / n, quality=q, method=6)
rng = np.random.default_rng(3)
# 纸：四边接得上的一块，细纤维加一点不匀
n = 640; g = lambda s, seed: (lambda a: a / a.std())(N.gaussian_filter(np.random.default_rng(seed).normal(size=(n, n)).astype(np.float32), s, mode='wrap')); fibre = np.zeros((n, n), np.float32)
for _ in range(900):
    x, y, a, l = rng.uniform(0, n), rng.uniform(0, n), rng.uniform(0, np.pi), rng.uniform(8, 34); c = rng.uniform(-.5, .5); P = np.array([(x + np.cos(a + c * t) * l * t, y + np.sin(a + c * t) * l * t) for t in np.linspace(0, 1, 8)])
    for ox in (-n, 0, n):
        for oy in (-n, 0, n): cv2.polylines(fibre, [np.round((P + (ox, oy)) * 8).astype(np.int32)], False, float(rng.choice((-1, 1))) * .7, 1, cv2.LINE_AA, 3)
paper = hexc('#faf7f6') + (g(.7, 1) * .0045 + g(5, 2) * .0030 + g(60, 5) * .0035 + N.gaussian_filter(fibre, .6) * .010)[..., None] * np.array([1, 1.02, 1.08]); save(paper, 'paper.webp', 90)
# 横幅：深色绒面，同色暗花；两头金尖角。设计稿 1304×56，三倍；左右各 40 是尖角，中间拉长
z = 3; bw, bh = 1304 * z, 56 * z; yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32); q = lambda s, seed: (lambda a: a / a.std())(N.gaussian_filter(np.random.default_rng(seed).normal(size=(bh, bw)).astype(np.float32), s))
velvet = hexc('#3b3745') + (q((.8, 1.6), 1) * .010 + q((3, 60), 2) * .010 + q((22, 40), 3) * .010)[..., None]
orn = np.zeros((bh, bw), np.uint8)
for c in range(60 * z, bw, 118 * z):                                                 # 暗花：菱形和两片叶，错落着排
    for d, r in ((0, 15), (0, 7)): cv2.polylines(orn, [np.array([(c, bh / 2 - r * z), (c + r * z * .72, bh / 2), (c, bh / 2 + r * z), (c - r * z * .72, bh / 2)], np.int32)], True, 255, z, cv2.LINE_AA)
    for s in (-1, 1):
        for t in (-1, 1): cv2.ellipse(orn, (int(c + s * 30 * z), int(bh / 2 + t * 9 * z)), (17 * z, 6 * z), s * t * 24, 0, 360, 255, -1, cv2.LINE_AA)
velvet = velvet + (N.gaussian_filter(orn.astype(np.float32) / 255, .8)[..., None]) * np.array([.030, .028, .036]); edge = np.minimum(yy, bh - 1 - yy) / z; velvet = velvet * (1 - .20 * np.exp(-edge / 2.4))[..., None] + (np.exp(-((edge - 1.6) / .5) ** 2) * .05)[..., None]
def cap():
    A = np.zeros((bh * 4, 40 * z * 4), np.uint8); f = 4 * z; P = [(0, 28)]; bez = lambda a, b, c, n=14: [tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * b[i] + t * t * c[i] for i in (0, 1)) for t in np.linspace(0, 1, n)]
    P += bez((0, 28), (22, 26), (30, 12)) + bez((30, 12), (32, 5), (40, 0)) + [(40, 56)] + bez((40, 56), (32, 51), (30, 44)) + bez((30, 44), (22, 30), (0, 28)); cv2.fillPoly(A, [np.round(np.array(P) * f).astype(np.int32)], 255); full = cv2.resize(A, (40 * z, bh), interpolation=cv2.INTER_AREA) / 255.
    B = np.zeros_like(A); G = [(0, 28)] + bez((0, 28), (22, 26), (30, 12)) + bez((30, 12), (32, 5), (40, 0)) + bez((40, 0), (31, 16), (31, 28)) + bez((31, 28), (31, 40), (40, 56)) + bez((40, 56), (32, 51), (30, 44)) + bez((30, 44), (22, 30), (0, 28)); cv2.fillPoly(B, [np.round(np.array(G) * f).astype(np.int32)], 255); return full, cv2.resize(B, (40 * z, bh), interpolation=cv2.INTER_AREA) / 255.
full, gold = cap(); al = np.ones((bh, bw)); al[:, :40 * z] = full; al[:, -40 * z:] = full[:, ::-1]; gm = np.zeros((bh, bw)); gm[:, :40 * z] = gold; gm[:, -40 * z:] = gold[:, ::-1]
relief = N.gaussian_filter(gm, 5); sh = np.clip(-(np.gradient(relief, axis=0) * 9 + np.gradient(relief, axis=1) * 4), -.22, .30); metal = hexc('#938066') * (1 + sh + q((1.4, 5), 7) * .035 + .10 * np.cos(yy / bh * np.pi * 2))[..., None]
out = velvet * (1 - gm[..., None]) + metal * gm[..., None]; save(np.concatenate([out, al[..., None]], -1), 'banner.webp', 88)
print('好', {p.name: p.stat().st_size // 1024 for p in IMG.glob('*.webp')})

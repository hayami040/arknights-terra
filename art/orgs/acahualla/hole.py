"""破口：把拍好的旧址调暗、过一遍笔触，四周加上撕开的纸边和落下去的影子。用法：art/r.sh art/orgs/acahualla/hole.py
和地图同一张画布（wide 1440×900、tall 820×1180 设计稿像素，出两倍以内）；产物 site/orgs/acahualla/img/hole-<式样>.webp，破口外面是透明的"""
import pathlib
import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, distance_transform_edt as edt
P = pathlib.Path(__file__).resolve().parents[3]; O = P / 'out/orgs/acahualla'; IMG = P / 'site/orgs/acahualla/img'; K = 1.75
WAY = {'wide': dict(size=(1440, 900), line=((.56, 1.06), (1.06, .640)), lake=(1240, 834), seed=3), 'tall': dict(size=(820, 1180), line=((-.06, .815), (1.06, .950)), lake=(352, 1094), seed=4)}
im = cv2.imread(str(O / 'ruins.png')).astype('float32'); im = im[..., ::-1]; f = 1020 / im.shape[1]          # 图是 1020 宽的设计稿像素
p = im.clip(0, 255).astype('uint8'); p = cv2.edgePreservingFilter(p, flags=1, sigma_s=9, sigma_r=.28); p = cv2.pyrMeanShiftFiltering(p[..., ::-1].copy(), 5, 14)[..., ::-1].astype('float32')          # 收成一块块的颜色，和手画的地图是一只手
lum = p @ np.array([.3, .59, .11]); p = p * .62 + lum[..., None] * np.array([.30, .37, .42]); p = np.clip((p - 22) * 1.18, 0, 255) + np.array([10, 15, 22])
for way, c in WAY.items():
    rng = np.random.default_rng(c['seed']); W, H = c['size']; w, h = round(W * K), round(H * K); yy, xx = np.mgrid[0:h, 0:w].astype('float32'); u, v = xx / K, yy / K
    def noise(s, o=3):
        t, a = np.zeros((h, w), 'float32'), 1.
        for i in range(o): q = max(2., s * K / 2 ** i); n = rng.normal(size=(int(h / q) + 4, int(w / q) + 4)).astype('float32'); t += a * cv2.remap(n, xx / q + 1, yy / q + 1, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); a *= .55
        return t / t.std()
    (x0, y0), (x1, y1) = [(a * W, b * H) for a, b in c['line']]; L = np.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L; d = (u - x0) * nx + (v - y0) * ny          # 往破口里走为正
    a, b, g = noise(70, 3), noise(16, 3), noise(3.2, 2); tear = d + a * 13 + b * 3.4 + g * .9; core = 9 + 5 * noise(44, 2) + 2 * b; core = np.clip(core, 3.5, 24)
    paper, hole = np.clip(tear * 1.4 + .5, 0, 1), np.clip((tear - core) * 1.4 + .5, 0, 1)
    lx, ly = c['lake']; mx, my = (u - lx + 500) / f, (v - ly + 260) / f; art = cv2.remap(p.astype('float32'), mx.astype('float32'), my.astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    depth = tear - core; art *= (1 - .70 * np.exp(-np.clip(depth, 0, None) / 16))[..., None]; art *= (1 + .012 * noise(40, 3))[..., None]          # 纸的影子落在下面
    lit = 236 + 7 * g + 5 * b; edge = np.stack([lit, lit - 4, lit - 20], -1); edge *= (1 - .20 * np.clip(1 - (tear / np.maximum(core, 1)), 0, 1) ** 2 - .10 * np.clip(g, 0, 2) * .5)[..., None]
    rgb = edge * (1 - hole[..., None]) + art * hole[..., None]; lift = np.exp(-np.clip(-tear, 0, None) / 9) * (1 - paper) * .34                        # 纸边翘起来，外面一圈淡影
    al = paper + lift; rgb = (rgb * paper[..., None] + np.array([20, 24, 12.]) * lift[..., None]) / np.maximum(al, 1e-4)[..., None]
    out = Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype('uint8'), 'RGBA'); out.save(O / f'hole-{way}.png'); out.save(IMG / f'hole-{way}.webp', quality=86, method=6); print(way, (IMG / f'hole-{way}.webp').stat().st_size // 1000, 'KB')

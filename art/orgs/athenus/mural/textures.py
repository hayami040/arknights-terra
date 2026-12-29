"""壁画的料子，四方连续，两张图各三个通道。art/r.sh art/orgs/athenus/mural/textures.py
wall.webp  R 灰泥的细颗粒（高低）  G 龟裂和掉渣（1 是裂缝、缺口）  B 刷痕（顺着横向）
wear.webp  R 大块的深浅          G 颜料磨薄的地方              B 金箔的细竖纹
stone.webp 台面石头的颜色（RGB，进来时用，推进最后一档的台面也用它）"""
import cv2, numpy as np, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]; OUT = ROOT / 'site/orgs/athenus/img'; HERE = pathlib.Path(__file__).resolve().parent
N = 1024; rng = np.random.default_rng(51); fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij'); F = np.hypot(fx, fy)
def noise(lo, hi, p=1.2, ax=1., ay=1., seed=None):
    """四方连续的噪声：频率在 lo 到 hi 之间，按 1/f^p 衰减；ax、ay 拉长"""
    r = np.random.default_rng(seed) if seed is not None else rng; f = np.hypot(fx * ax, fy * ay); a = np.where((f >= lo) & (f <= hi), 1 / np.maximum(f, 1) ** p, 0) * np.exp(-(f / hi) ** 4); s = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * a).real; return s / s.std()
sig = lambda x, k=1.: 1 / (1 + np.exp(-x * k)); u8 = lambda x: np.uint8(np.clip(x, 0, 1) * 255 + .5)
def cells(n, seed):
    """四方连续的泡泡图：到最近、第二近的点的距离，算龟裂用"""
    r = np.random.default_rng(seed); g = int(np.sqrt(n)); P = (np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1).reshape(-1, 2) + r.uniform(.12, .88, (g * g, 2))) / g * N; w1, w2 = noise(3, 40, 1.4, seed=seed + 1) * 9, noise(3, 40, 1.4, seed=seed + 2) * 9; X, Y = np.meshgrid(np.arange(N), np.arange(N)); X = X + w1; Y = Y + w2; d1 = np.full((N, N), 1e9); d2 = d1.copy()
    from scipy.spatial import cKDTree
    d = cKDTree(np.mod(P, N), boxsize=N).query(np.stack([np.mod(X, N), np.mod(Y, N)], -1).reshape(-1, 2), k=2, workers=4)[0].reshape(N, N, 2); d1, d2 = d[..., 0], d[..., 1]
    return d1, d2
grain = .5 + .17 * (.55 * noise(90, 420, .6) + .5 * noise(24, 120, 1.0) + .35 * noise(6, 30, 1.2))
pits = noise(60, 260, .5); grain -= .22 * sig(pits - 2.35, 7)                                              # 稀稀的砂眼
d1, d2 = cells(196, 7); edge = d2 - d1; here = sig(noise(2, 7, 1., seed=9) - .95, 5); crack = np.exp(-(edge / 1.5) ** 2) * here; e1, e2 = cells(1600, 17); crack = np.maximum(crack, .7 * np.exp(-((e2 - e1) / 1.1) ** 2) * sig(noise(3, 9, 1., seed=19) - 1.6, 6))
chip = noise(8, 90, 1.25, seed=23) + .55 * noise(2, 6, 1., seed=24); chips = sig(chip - 3.05, 9); crack = np.clip(np.maximum(crack, chips), 0, 1)
brush = .5 + .19 * (noise(4, 400, .55, .10, 1., seed=31) * .8 + noise(30, 500, .3, .05, 1., seed=32) * .5)
cv2.imencode('.webp', cv2.cvtColor(np.dstack([u8(grain), u8(crack), u8(brush)]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 90])[1].tofile(OUT / 'wall.webp')
broad = .5 + .20 * noise(1, 14, 1.3, seed=41); thin = noise(5, 200, 1.05, seed=42) + .6 * noise(1, 5, 1., seed=43); thin = sig(thin - 1.15, 3.2)
x = np.arange(N) / N; comb = .5 + .5 * np.sin(2 * np.pi * (x[None] * 128 + .35 * noise(2, 16, 1.2, seed=51))); leaf = np.clip(comb * .62 + .20 * noise(20, 300, .7, 1., .16, seed=52) + .2, 0, 1)
cv2.imencode('.webp', cv2.cvtColor(np.dstack([u8(broad), u8(thin), u8(leaf)]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 88])[1].tofile(OUT / 'wear.webp')
# 台面的石灰石：灰里带紫，有贝壳碎、细脉、磨亮的地方
h = .5 + .17 * noise(60, 480, .45, seed=61) + .09 * noise(8, 60, 1.0, seed=62); vein = np.exp(-(noise(3, 40, 1.45, .5, 1., seed=63) / .035) ** 2) * sig(noise(2, 7, 1., seed=64) - .4, 4); fossil = sig(noise(50, 150, .35, seed=65) - 2.0, 9); shell = sig(noise(50, 170, .35, seed=68) - 2.1, 9)
tone = 1 + .16 * (h - .5) * 2 + .022 * noise(1, 7, 1.2, seed=66) - .20 * fossil + .16 * shell + .12 * vein; tint = .5 + .22 * np.tanh(noise(2, 9, 1.2, seed=67)); rgb = np.stack([.520 + .030 * tint, .488 + .016 * tint, .545 - .020 * tint], -1) * tone[..., None] * .94
cv2.imencode('.webp', u8(rgb)[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 90])[1].tofile(OUT / 'stone.webp'); cv2.imwrite(str(HERE / 'stone_colour.png'), u8(rgb)[..., ::-1]); cv2.imwrite(str(HERE / 'stone_height.png'), u8(h - .25 * fossil))
T = ROOT / 'docs/次级势力/雅赛努斯/_tmp/mural'; T.mkdir(parents=True, exist_ok=True); cv2.imencode('.png', np.hstack([u8(grain), u8(crack), u8(brush), u8(broad), u8(thin), u8(leaf)])[:700:2, ::2])[1].tofile(T / '料子.png'); cv2.imencode('.png', u8(rgb)[..., ::-1])[1].tofile(T / '石头.png'); print('石头平均', rgb.mean((0, 1)).round(3))

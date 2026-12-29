"""云的高低、海的颜色先算成图，再交给 Blender（sky.py）。云顶是一团团半球叠起来的最高处，中间按椭圆留一个洞。
用法：art/r.sh art/orgs/salvage/fields.py <wide|tall> [种子]    写到 art/orgs/salvage/out/<横竖>_*.npy"""
import json, pathlib, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / 'out'; OUT.mkdir(exist_ok=True)
SHAPE = json.load(open(HERE / 'stage.json'))
mode = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 3
S = SHAPE[mode]; W, H = S['cover']; PX = 120                   # cover：这张图盖多大（单位：舞台上 100 像素）
nx, ny = round(W * PX), round(H * PX); rng = np.random.default_rng(seed)
x, y = np.meshgrid((np.arange(nx) + .5) / PX - W / 2, H / 2 - (np.arange(ny) + .5) / PX)
def fbm(size, octaves, seed2, fall=.5):
    r = np.random.default_rng(seed2); total = 0; amp = 1; norm = 0
    for o in range(octaves):
        k = 2 ** o / size; g = r.normal(size=(int(H * k) + 6, int(W * k) + 6)); total = total + amp * map_coordinates(g, [(H / 2 - y) * k + 2, (x + W / 2) * k + 2], order=3, mode='wrap'); norm += amp ** 2; amp *= fall
    return total / norm ** .5
t = np.hypot(x / S['hole'][0], y / S['hole'][1])               # 1 是洞的边
def billow(cells, seed2, warp):
    """每格一个半球，取最高的：上看就是一团团的棉花"""
    r = np.random.default_rng(seed2); wx, wy = x + fbm(cells * 1.6, 3, seed2 + 1) * warp, y + fbm(cells * 1.6, 3, seed2 + 2) * warp; best = np.zeros_like(x)
    gx, gy = int(W / cells) + 4, int(H / cells) + 4; ox, oy = r.uniform(0, 1, (2, gy, gx)); rad = r.uniform(.62, 1.05, (gy, gx)); ci, cj = np.floor((wx + W / 2) / cells).astype(int) + 1, np.floor((wy + H / 2) / cells).astype(int) + 1
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = np.clip(ci + di, 0, gx - 1), np.clip(cj + dj, 0, gy - 1); d2 = ((i - 1 + ox[j, i]) - (wx + W / 2) / cells) ** 2 + ((j - 1 + oy[j, i]) - (wy + H / 2) / cells) ** 2; best = np.maximum(best, np.sqrt(np.clip(rad[j, i] ** 2 - d2, 0, None)))
    return best * cells
def cloud(name, start, full, big, seed2, lift):
    cover = np.clip((t + fbm(3.2, 4, seed2, .55) * .17 - start) / (full - start), 0, 1.4)
    h = billow(big, seed2 + 10, .5) * 1.0 + billow(big * .42, seed2 + 20, .22) * .8 + billow(big * .18, seed2 + 30, .1) * .55 + billow(big * .08, seed2 + 40, .04) * .25
    h = h / big; h = (h - 1.62 + cover * 1.55) * big * .62      # 洞边薄、外面厚
    np.save(OUT / f'{mode}_{name}.npy', np.clip(h, -1, None).astype(np.float32)); print(name, '盖住', round(float((h > 0).mean()), 2))
cloud('cloud_a', *S['a'], 1.9, seed * 100, 0); cloud('cloud_b', *S['b'], 2.7, seed * 100 + 50, 0)
# 海：中间深，靠环和云的地方透出青来，深浅成片，不是正圆
deep, mid, teal, bright = [np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for c in ('#07202c', '#0a3f55', '#0a6478', '#12889a')]
v = np.clip((t + fbm(4.5, 4, seed + 7, .5) * .14 - .45) / .62, 0, 1); streak = np.clip(fbm(2.2, 5, seed + 9, .6) * .5 + .35, 0, 1) * np.clip((t - .72) * 3, 0, 1)
c = deep + (mid - deep) * np.clip(v * 1.8, 0, 1)[..., None]; c = c + (teal - c) * np.clip(v * 1.7 - .7, 0, 1)[..., None]; c = c + (bright - c) * (streak * .65 * np.clip(v * 2 - 1, 0, 1))[..., None]
# 细浪：正上方看只剩很淡的明暗，风从左上来
from PIL import Image
def wave(size, k, seed2):
    r = np.random.default_rng(seed2); c0, s0 = np.cos(.55), np.sin(.55); u, w = (x * c0 + y * s0) / size, (-x * s0 + y * c0) / size * k; g = r.normal(size=(512, 512)); return map_coordinates(g, [(w + 200) % 511, (u + 200) % 511], order=3, mode='wrap')
z = wave(.30, 2.6, 1) * .5 + wave(.13, 2.2, 2) * .32 + wave(.06, 1.8, 3) * .2; slope = np.gradient(z, axis=1) * .7 - np.gradient(z, axis=0) * .7; slope /= slope.std(); patch = np.clip(fbm(2.6, 3, seed + 11) * .5 + .6, .15, 1.3)
c = c * (1 + slope[..., None] * .045 * patch[..., None]); glint = np.clip(slope - 2.3, 0, 1.2) * patch * .10; c = c + glint[..., None] * np.array([.75, .95, 1])
c = c + (np.random.default_rng(1).normal(size=x.shape) * .004)[..., None]; Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(OUT / f'{mode}_sea.png')

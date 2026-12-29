"""自治团的纸：都是算出来的，没有用官方图的像素。
用法：art/r.sh tools/site/orgs/autonomy_textures.py
产物：site/orgs/autonomy/img/paper.webp（能四边接上的纸）、brush.webp、brush-tall.webp（干刷遮罩，擦出房间、显字用）；
out/orgs/autonomy/scrap_1…4.png（四张撕边小纸片的贴图，给 Blender 的 props.py 摆了拍）"""
import pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as N
ROOT = pathlib.Path(__file__).resolve().parents[3]; IMG = ROOT / 'site/orgs/autonomy/img'; TMP = ROOT / 'out/orgs/autonomy'; IMG.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(41); step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def field(h, w, s, mode='wrap'): n = N.gaussian_filter(rng.normal(size=(h, w)), s, mode=mode); return n / n.std()
def creases(h, w, n, mode='wrap'):
    """折痕：一道亮一道暗，很浅，长短不一"""
    out = np.zeros((h, w)); yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(n):
        a = rng.uniform(0, np.pi); x, y = rng.uniform(0, w), rng.uniform(0, h); d = (xx - x + w / 2) % w - w / 2 if mode == 'wrap' else xx - x; e = (yy - y + h / 2) % h - h / 2 if mode == 'wrap' else yy - y
        s = d * np.cos(a) + e * np.sin(a) + field(h, w, 26, mode) * 3.0; t = -d * np.sin(a) + e * np.cos(a); L = rng.uniform(.10, .30) * max(h, w); out += np.exp(-(t / L) ** 4) * (np.exp(-((s - 1.6) / 1.7) ** 2) - np.exp(-((s + 1.6) / 1.9) ** 2)) * rng.uniform(.4, 1)
    return out
def paper(h, w, tone, fold=5, mode='wrap'):
    fibre = N.gaussian_filter(rng.normal(size=(h, w)), (.6, 4), mode=mode) + N.gaussian_filter(rng.normal(size=(h, w)), (4, .6), mode=mode); v = field(h, w, .8, mode) * .0065 + fibre / fibre.std() * .0065 + field(h, w, 60, mode) * .010 + field(h, w, 14, mode) * .004 + creases(h, w, fold, mode) * .030
    specks = N.gaussian_filter((rng.random((h, w)) > .99994).astype(float), .9, mode=mode); return np.array([int(tone[i:i + 2], 16) for i in (1, 3, 5)]) / 255 * (1 + v[..., None]) - np.clip(specks * 2, 0, .12)[..., None] * np.array([.7, .9, 1.1])
save8 = lambda A: (np.clip(A, 0, 1) * 255 + .5).astype(np.uint8)
Image.fromarray(save8(paper(640, 640, '#d8d3c8', 4))).save(IMG / 'paper.webp', quality=84, method=6)

def ragged(n, amp):
    """一条边的起伏：大的撕口加小的毛刺"""
    x = np.arange(n); g = lambda s: (lambda q: q / q.std())(N.gaussian_filter1d(rng.normal(size=n + 400), s)[200:-200]); return amp * (g(70) * .60 + g(18) * .30 + g(4) * .12 + g(1.2) * .05)
K = 6; W, H = 132 * K, 166 * K; pad = 6 * K
for i in range(1, 5):
    h, w = H + 2 * pad, W + 2 * pad; yy, xx = np.mgrid[0:h, 0:w]; c = paper(h, w, '#e6e1d6', 6, 'reflect'); L, R, T, B = (ragged(n, 2.6 * K / 2) for n in (h, h, w, w)); edge = np.minimum.reduce([xx - pad - L[:, None], w - pad - xx - R[:, None], yy - pad - T[None] * .6, h - pad - yy - B[None]]).astype(float)
    rim = 2.2 * K + field(h, w, 5, 'reflect') * .7 * K; torn = 1 - step(rim * .55, rim, edge); c = c * (1 - torn[..., None]) + np.array([.955, .940, .905]) * (1 + field(h, w, .9, 'reflect')[..., None] * .018) * torn[..., None]          # 撕开的地方露出里面的白纤维
    c *= (1 - np.exp(-((edge - rim) / (1.0 * K)) ** 2) * .07)[..., None]; a = step(-.5, 1.6, edge + field(h, w, 1.1, 'reflect') * 1.0)
    Image.fromarray(np.dstack([save8(c), save8(a)]), 'RGBA').save(TMP / f'scrap_{i}.png')

def brush(w, h, soft, name):
    """干刷：从左往右，前沿一条一条参差，带颗粒。值越小越早出来，网页里拿一个门槛去比"""
    yy, xx = np.mgrid[0:h, 0:w]; s = xx * .94 + yy * .34; bands = N.gaussian_filter(np.repeat(rng.normal(size=(h // 6 + 2, 1)), w, 1).repeat(6, 0)[:h], (3, 0)); bands /= bands.std(); hair = N.gaussian_filter(rng.normal(size=(h, w)), (.9, 26)); hair /= hair.std(); grain = field(h, w, .8, 'reflect'); v = s / s.max() * .80 + bands * .034 + hair * .030 + grain * .018; v = (v - v.min()) / (v.max() - v.min()); Image.fromarray(save8(v)).save(IMG / name, quality=90, method=6)
brush(640, 330, 1, 'brush.webp')
for f in sorted(IMG.glob('*.webp')): print(f.name, f.stat().st_size // 1024, 'KB')

# 干刷的前沿：左边实、右边空，一条一条参差，斜着。擦出房间、显字都是把它往右移
h, w = 450, 700; yy, xx = np.mgrid[0:h, 0:w].astype(float); bands = N.gaussian_filter1d(rng.normal(size=h), 5); bands /= bands.std(); thin = N.gaussian_filter1d(rng.normal(size=h), 1.4); thin /= thin.std(); hair = N.gaussian_filter(rng.normal(size=(h, w)), (.9, 30)); hair /= hair.std(); fine = N.gaussian_filter(rng.normal(size=(h, w)), .8); fine /= fine.std()
front = 360 + (yy - h / 2) * .42 + bands[:, None] * 58 + thin[:, None] * 22; a = 1 - step(-60, 60, xx - front + hair * 46 + fine * 26 * step(-120, 60, xx - front)); a *= 1 - step(w - 60, w - 5, xx); a = np.maximum(a, 1 - step(0, 24, xx))
Image.fromarray(np.dstack([np.zeros((h, w, 3), np.uint8), save8(a)]), 'RGBA').save(IMG / 'brush-edge.webp', quality=80, method=6)
(IMG / 'brush.webp').unlink(missing_ok=True)
# Blender 拍好的小件转成网页图
# （墙上的八张纸片和红线两头的图钉 2026-12-29 起由 art/orgs/autonomy/props_web.py 出，这里只剩团名、档案纸上的图钉）
if (TMP / '图钉.png').exists(): Image.open(TMP / '图钉.png').resize((192, 192), Image.LANCZOS).save(IMG / 'pin.webp', quality=88, method=6)
for f in sorted(IMG.glob('*.webp')): print(f.name, f.stat().st_size // 1024, 'KB')

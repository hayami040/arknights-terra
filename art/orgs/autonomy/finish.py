"""活动室收尾：把三路光（火、灯、底光）按比例合起来，压成片子的明暗，加炉口的光晕和一点空气里的暖雾，出网页图。
不再把墙面拉平提亮，也不再整张上大笔触：料子的细节全留着。红线看不看得清，沿着真的线一段段量。
用法：art/r.sh art/orgs/autonomy/finish.py wide|tall [--name 名字] [--web] [--mix 火,灯,底]      --web 才写进 site/orgs/autonomy/img/"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[3]; D = ROOT / 'out/orgs/autonomy'; A = sys.argv[1:]; opt = lambda n, d: A[A.index('--' + n) + 1] if '--' + n in A else d
shape = A[0]; tall = shape == 'tall'; F = dict(x0=-30, y0=20, w=880, fire=(372, 832)) if tall else dict(x0=-380, y0=20, w=2200, fire=(514, 598))
CROP = [float(v) for v in opt('crop', '').split(',')] if '--crop' in A else None                    # 只渲了一块时，这一块在设计稿的哪里
def only(c): F.update(x0=c[0], y0=c[1], w=c[2] - c[0])
if CROP: only(CROP)
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055).astype(np.float32); lum = lambda q: q @ np.array([.2126, .7152, .0722], np.float32)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32)
def film(x):
    """电影那样的压法：暗部收得稳，亮处慢慢发白不死白"""
    x = np.maximum(x, 0); return np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
MIX = [float(v) for v in opt('mix', '1,1,1').split(',')]; name = opt('name', f'room_{shape}')
def merge():
    f, l, b = (np.load(D / f'{name}_{n}.npy').astype(np.float32) for n in ('火', '灯', '底')); return grade(f * MIX[0] + l * MIX[1] + b * MIX[2])
def grade(a):
    """线性的亮度 → 画面。返回 (画面, 每个像素在设计稿的哪里, 一个设计像素几个像素)"""
    h, w = a.shape[:2]; k = w / F['w']; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); px, py = (xx + .5) / k + F['x0'], (yy + .5) / k + F['y0']; G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(s * k, .3))
    # 离炉子越远越暗，往上暗得比往两边快
    away = np.hypot((px - F['fire'][0]) * .55, py - F['fire'][1]); a = a * (1 - (.10 if tall else .24) * step(260, 620, away))[..., None]; a = a * (1 + .30 * step(720, 420, py) * step(460, 260, px))[..., None] if tall else a          # 竖窗左上那片石墙离火最远，提一点，拴在上面的红线才看得清
    hot = np.minimum(np.maximum(a - 1.1, 0), 5.); a = a + (G(hot, 2.5) * .10 + G(hot, 11) * .06 + G(hot, 42) * .045 + G(hot, 130) * .035) * np.array([1., .74, .48], np.float32)          # 火、烛、灯各带一圈光晕
    fx, fy = F['fire']; r = np.hypot((px - fx) / 1.35, py - fy); a = a + (np.exp(-(r / 250) ** 1.5) * .020)[..., None] * np.array([1., .50, .18], np.float32)                                                                       # 炉前空气里的暖意
    c = srgb(film(a * .80)); g = lum(c)[..., None]; c = np.clip(g + (c - g) * .97, 0, 1); d = np.clip((.30 - g) / .30, 0, 1); c = c + np.array([.030, .017, .012], np.float32) * d * .55                                        # 暗处是暖的褐，不是死黑
    soft = cv2.bilateralFilter(c, 0, .055, max(1.6 * k / 2, 1)) if k > 1 else c; c = c + (c - G(c, .9)) * .35 if k > 1 else c; t = (.35 * step(.30, .10, g[..., 0]))[..., None]; c = c * (1 - t) + soft * t
    return np.clip(c + np.random.default_rng(5).normal(0, .0045, (h, w, 1)).astype(np.float32), 0, 1), px, py, k
def lines(c, k):
    """沿着十三根线量红和墙的对比（网页对比度的算法，3 以上图形就认得出）"""
    seats = json.loads((ROOT / 'art/orgs/autonomy/lines.json').read_text())[shape]; L = lambda q: (np.where(q <= .03928, q / 12.92, ((q + .055) / 1.055) ** 2.4) * [.2126, .7152, .0722]).sum(-1); red = L(np.array([0xa8, 0x1d, 0x1a]) / 255); S = cv2.GaussianBlur(c, (0, 0), 3 * k); worst = []
    for a, b, p, q in seats:
        n = np.linspace(0, 1, 60)[:, None]; P = np.array(p) * (1 - n) + np.array(q) * n; v = S[np.clip(((P[:, 1] - F['y0']) * k).astype(int), 0, S.shape[0] - 1), np.clip(((P[:, 0] - F['x0']) * k).astype(int), 0, S.shape[1] - 1)]; e = (L(v) + .05) / (red + .05); worst.append((round(float(e.min()), 2), round(float(np.median(e)), 2), f'{a}–{b}'))
    return sorted(worst)
if __name__ == '__main__':
    c, px, py, k = merge(); im = Image.fromarray((c * 255 + .5).astype(np.uint8)); im.save(D / f'{name}_画.png'); print(im.size, '平均明度', round(float(lum(c).mean()), 3))
    if '--name' not in A:
        w = lines(c, k); print('红线对墙的对比，最低的几根（最低处, 中位, 谁）', w[:5], '全部最低', w[0][0])
        if '--web' in A: o = ROOT / 'site/orgs/autonomy/img' / f'room-{shape}.webp'; im.save(o, quality=86, method=6); print(o.name, im.size, o.stat().st_size // 1024, 'KB')

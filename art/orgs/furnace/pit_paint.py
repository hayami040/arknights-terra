"""把 pit.py 渲的三种光（火、冷光、窗缝）合成网页用的两张底图：火亮着的、火压下去的。
用法：art/r.sh art/orgs/furnace/pit_paint.py [横] [竖] [--look 只出看图用的小样]
产物：site/orgs/furnace/img/pit-<wide|tall>-<lit|low>.webp 和小一号的 -m.webp；看图用 out/orgs/furnace/look_<横|竖>_<亮|暗>.png
火本身在网页里是活的（fire.js），这里画的一份给没有显卡加速的浏览器用。"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[3]; IN = ROOT / 'out/orgs/furnace'; OUT = ROOT / 'site/orgs/furnace/img'; look = '--look' in sys.argv; WAYS = [a for a in sys.argv[1:] if a in '横竖'] or ['横', '竖']
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055).astype(np.float32); lum = lambda q: q @ np.array([.2126, .7152, .0722], np.float32)
ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def film(x):
    """电影那样的压法：暗部收黑，亮处慢慢发白不死白"""
    x = np.maximum(x, 0) * .92; return np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1)
def noise(h, w, f, seed, o=5):
    r = np.random.default_rng(seed); v = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for i in range(o): n = f * 2 ** i; g = r.random((max(2, round(n * h / w)) + 3, round(n) + 3)).astype(np.float32); v += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .5
    return v / t
def brush(q, r):
    """轻笔触：只用在暗处，把碎杂的小颗粒归成一块块"""
    r = max(1, round(r)); n = r + 1; g = lum(q); m, s = [], []
    for ay in (0, r):
        for ax in (0, r): m.append(cv2.boxFilter(q, -1, (n, n), anchor=(ax, ay))); e = cv2.boxFilter(g, -1, (n, n), anchor=(ax, ay)); s.append(cv2.boxFilter(g * g, -1, (n, n), anchor=(ax, ay)) - e * e)
    return np.take_along_axis(np.stack(m), np.argmin(np.stack(s), 0)[None, ..., None], 0)[0]

for way in WAYS:
    wide = way == '横'; W = 2320 if wide else 1400; L = json.load(open(ROOT / 'art/orgs/furnace/seats.json'))[way]; S = 1. if wide else .66; K = .688 if wide else 1.
    fire, cold, win = [np.maximum(np.load(IN / f'pit_{way}_{n}.npz')['rgb'].astype(np.float32), 0) for n in ('火', '冷', '窗')]; h, w = fire.shape[:2]; k = w / W
    G = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(s * k, .3)); Y, X = np.mgrid[:h, :w].astype(np.float32); X, Y = ((X + .5) / k - W / 2) / 100, (h / 2 - Y - .5) / k / 100          # 设计稿坐标，原点在画面正中
    cx, cy, rc = L['core']; R = np.hypot(X, Y / K); C = np.hypot(X - cx, (Y - cy) / K) / rc          # 离炉子中心、离火心多远
    if not wide: fire = fire * (1 - .66 * ramp(R, 2.86, 3.25) * (1 - ramp(R, 3.95, 4.6) * .4))[..., None]; cold = cold * 1.35; cold = cold / (1 + np.maximum(lum(cold) - .16, 0) * 5 * ramp(R, 3.9, 4.2))[..., None]          # 外面几根缆反光太白，像划痕，收住； 正着看时火直照到外圈，压下来，外圈才是冷的
    smoke = noise(h, w, 9, 3); wisps = noise(h, w, 22, 8)
    veil = np.zeros((h, w), np.float32)          # 组名底下的铁压暗一块，边是软的，字才好读
    for a0, b0, a1, b1 in L['groups']: veil = np.maximum(veil, np.exp(-(np.maximum(np.maximum(a0 - X, X - a1), 0) ** 2 + np.maximum(np.maximum(b0 - Y, Y - b1), 0) ** 2) / .035))
    for tag, f_, c_, w_ in (('亮', 1., 1., 1.), ('暗', .16, 1.05, .42)):
        lit = tag == '亮'; fire = np.where((C < 1.0)[..., None], fire * .30, fire) if lit else fire; a = fire * f_ * (np.array([1., 1., 1.], np.float32) if lit else np.array([1.05, .72, .55], np.float32)) + cold * c_ + win * w_
        # 光晕：小的一层让棱边发烫，大的一层是炉口上方烧热的空气
        hot = np.minimum(np.maximum(a - .9, 0), 6.); air = G(hot, 3) * .16 + G(hot, 14) * .07 + G(hot, 60) * .035 + G(hot, 190) * .035
        a = a + air * np.array([1., .60, .26], np.float32) * (1 if lit else .8)
        # 火气往外漫，被烟撕得一块深一块浅
        haze = np.exp(-np.maximum(C - .9, 0) / .95) * (.35 + 1.1 * ramp(smoke, .38, .66)) * (.75 + .5 * wisps); a = a + haze[..., None] * np.array([1., .36, .09], np.float32) * (.085 if lit else .02)
        b = srgb(film(a * (1.0 if lit else 1.0)))
        g = lum(b)[..., None]; b = np.clip(g + (b - g) * 1.08, 0, 1); shade = np.clip((.30 - g) / .30, 0, 1); b = b + hx('#0a1216') * .10 * shade          # 暗处透一点青，不是死黑
        b = b * (1 - .38 * shade * .0)
        t = (np.clip((.26 - lum(b)) / .16, 0, 1) * .45)[..., None]; b = b * (1 - t) + brush(b, 2.2 * k) * t
        b = b * (1 - .52 * veil)[..., None]
        d = np.maximum(ramp(np.abs(X), W / 200 * .935, W / 200), ramp(np.abs(Y), h / k / 200 * .95, h / k / 200)); b = b + (hx('#0d0b0a') - b) * d[..., None]          # 最外沿沉进底色，窗口特别宽时也看不见边
        b = np.clip(b + np.random.default_rng(5).normal(0, .006, (h, w, 1)).astype(np.float32), 0, 1); im = Image.fromarray((b * 255 + .5).astype(np.uint8))
        im.save(IN / f'look_{way}_{tag}.png'); print(way, tag, im.size, '平均明度', round(float(lum(b).mean()), 3))
        if not look:
            n = f"pit-{'wide' if wide else 'tall'}-{'lit' if lit else 'low'}"
            for suffix, size in (('', W * 2), ('-m', round(W * 1.2))): q = im if size >= w else im.resize((size, round(size * h / w)), Image.LANCZOS); f = OUT / f'{n}{suffix}.webp'; q.save(f, quality=82, method=6); print(f.name, q.size, f.stat().st_size // 1024, 'KB')

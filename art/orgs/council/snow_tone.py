"""渲好的雪定亮度、加冰晶，局部图和整页拼到逐像素一样，再转网页图。
用法：art/r.sh art/orgs/council/snow_tone.py wide|tall [--look 文件夹] [--only 家徽]      平时写 site/orgs/council/img/；--look 只出 png 给人看，不碰网页图"""
import json, pathlib, sys, numpy as np, cv2
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import snow_ground as S
mode = sys.argv[1]; look = pathlib.Path(sys.argv[sys.argv.index('--look') + 1]) if '--look' in sys.argv else None; WEB = ROOT / 'site/orgs/council/img'; only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None; W, H = S.PAGE[mode]['size']
ramp = S.ramp; lum = lambda c: c @ np.array([.2126, .7152, .0722], np.float32); FLAT = None
def grain():
    r = np.random.default_rng(15).normal(size=(4096, 4096)).astype(np.float32); g = lambda s: (lambda a: a / a.std())(cv2.GaussianBlur(r, (0, 0), s, borderType=cv2.BORDER_REFLECT)); a, b, m = g(.75), g(1.7), g(26); lit = lambda q: q - np.roll(q, (2, 2), (0, 1))                    # 左上亮、右下暗，才像一粒粒凸起来的
    return (lit(a) * .55 + lit(b) * .75) * np.clip(.9 + .55 * m, .05, 2.4)
GRAIN = grain()
def tone(c, x0, y0, q):
    """线性亮度 → 屏幕上的颜色。平地落在 0.95 上下，亮处慢慢收，不死白"""
    c = c / FLAT * 1.0; g = lum(c); c = c * (np.clip(g / .94, .05, 1) ** .29)[..., None]; g = lum(c); t = np.where(g < .70, g, .70 + .29 * (1 - np.exp(-(g - .70) / .29))); c = c * (t / np.maximum(g, 1e-5))[..., None]
    over = np.clip(c[..., 0] - c[..., 2], 0, None); c = c - over[..., None] * np.array([.55, .28, -.20], np.float32)                       # 雪缝里来回弹的光会发黄，收掉大半
    c = c + (t[..., None] - c) * (.17 + .14 * ramp(t, .35, .8))[..., None]                                  # 亮处偏白，暗处留蓝
    h, w = g.shape; n = 1.0; X, Y = np.meshgrid(x0 + (np.arange(w) + .5) / q, y0 + (np.arange(h) + .5) / q)          # 冰晶：每 1u 一格，少数几格的晶面正好对着光
    i, j = np.floor(X / n).astype(np.int64), np.floor(Y / n).astype(np.int64); r = np.random.default_rng(77).random((2048, 2048), np.float32); v = r[j & 2047, i & 2047]; a, b = r[(j + 311) & 2047, (i + 97) & 2047], r[(j + 613) & 2047, (i + 401) & 2047]; d = np.hypot(X / n - i - .25 - .5 * a, Y / n - j - .25 - .5 * b)
    s = np.clip((v - .9945) / .0055, 0, 1) * np.clip(1 - d / .42, 0, 1) * ramp(t, .50, .80); c = c + (1 - c) * (s * .9)[..., None]
    ix, iy = np.floor(X * 2 + .01).astype(np.int64) & 4095, np.floor(Y * 2 + .01).astype(np.int64) & 4095; side = ramp(t, .30, .75) * .7 + .3                     # 颗粒：去噪把它抹掉了，照页面位置补回来，整页和局部图用的是同一片
    c = c * (1 + (GRAIN[iy, ix] * .014 * side)[..., None]); c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-7) ** (1 / 2.4) - .055).astype(np.float32)
def save(a, name):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    if look: look.mkdir(exist_ok=True); im.save(look / f'{name}.png'); return
    im.save(WEB / f'{name}-2x.webp', quality=90, method=6); im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(WEB / f'{name}-1x.webp', quality=92, method=6); print(name, im.size, [(WEB / f'{name}-{k}.webp').stat().st_size // 1024 for k in ('2x', '1x')])
f = np.load(S.OUT / f'render_{mode}_-.npz'); page = f['colour']; q = page.shape[1] / W; FLAT = float(np.median(lum(page))); base = tone(page, 0, 0, q); [save(base, f'snow-{mode}') for _ in [0] if not only]; print('平地', FLAT, q, '亮度分布', np.percentile(lum(base), [1, 5, 25, 50, 75, 95, 99]).round(3))
rects = {}
for key in S.KEYS:
    p = S.OUT / f'render_{mode}_{key}.npz'
    if not p.exists() or only not in (None, key): continue                                          # --only：只写这一枚，别的图一张不碰
    c = np.load(p)['colour']; x0, y0, w, h = S.rect(mode); k = c.shape[1] / w; t = tone(c, x0, y0, k); X, Y = np.meshgrid(x0 + (np.arange(c.shape[1]) + .5) / k, y0 + (np.arange(c.shape[0]) + .5) / k)
    at = S.PAGE[mode]['at']; r = np.hypot(X - at[0], Y - at[1]) / (w / 2); under = cv2.remap(base, (X * q - .5).astype(np.float32), (Y * q - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); t = under + (t - under) * ramp(r, .985, .84)[..., None]                    # 到边上就是整页那张
    a, b = max(0, round(-x0 * k)), max(0, round(-y0 * k)); t = t[b:, a:]; t = t[:t.shape[0] // 2 * 2, :t.shape[1] // 2 * 2]; rects[key] = [x0 + a / k, y0 + b / k, t.shape[1] / k, t.shape[0] / k]; save(t, f'crest-{mode}-{key}')
if rects and not look:
    o = S.OUT / 'rects.json'; J = json.loads(o.read_text()) if o.exists() else {}; J[mode] = {'page': [0, 0, W, H], 'crest': next(iter(rects.values()))}; o.write_text(json.dumps(J)); print(J)

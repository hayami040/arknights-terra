"""把拍好的一组组灯合起来、裁小，写成网页用的图和位置。白页上的手稿不在这里，见 things/。用法：art/r.sh art/orgs/curia/pack.py <拍好的图在哪>
写 site/orgs/curia/img/*.webp、site/orgs/curia/layers.js（每张图在那一格 1920×824 里的 [左, 上, 宽, 高]）"""
import sys, json, pathlib, numpy as np, cv2; from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import grade
D = pathlib.Path(sys.argv[1]); R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'site/orgs/curia/img'; O.mkdir(parents=True, exist_ok=True); BOX = {}
rd = lambda n: np.asarray(Image.open(D / f'{n}.png').convert('RGBA')).astype(np.float32) / 255
from concurrent.futures import ThreadPoolExecutor
POOL, JOBS = ThreadPoolExecutor(6), []
def save(name, im, q=90):
    a = im[..., 3]; ys, xs = np.where(a > 1 / 255); p = 3; y0, y1, x0, x1 = max(0, ys.min() - p), min(a.shape[0], ys.max() + 1 + p), max(0, xs.min() - p), min(a.shape[1], xs.max() + 1 + p); k = a.shape[1] / 1920
    JOBS.append(POOL.submit(Image.fromarray((np.clip(im[y0:y1, x0:x1], 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save, O / f'{name}.webp', quality=q, method=6)); BOX[name] = [round(float(v) / k, 2) for v in (x0, y0, x1 - x0, y1 - y0)]
def rgba(c, a): return np.dstack([c, a]).astype(np.float32)
body = rgba(*grade.body(D, 'n_')); h, w = body.shape[:2]; k = w / 1920; ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
lum = (body[..., :3].mean(-1) * body[..., 3])[int(600 * k):int(745 * k), int(850 * k):int(1075 * k)] * 255; print('名字底下的亮度：中位', round(float(np.median(lum)), 1), '最亮的百分之一', round(float(np.percentile(lum, 99)), 1))
body[..., 3] *= 1 - ss(720, 818, (np.arange(h)[:, None] + .5) / k)                                       # 下摆往下淡没，窗口再高也看不见断口
save('body', body, 92); names = [f'plate{n}' for n in range(3, 13)] + ['halo']
for n in names:
    im = rgba(*grade.panel(D / f'n_{n}.png', .75))
    if n == 'halo': g = im[..., :3].mean(-1, keepdims=True); im[..., :3] = np.clip(g / np.percentile(g[im[..., 3] > .9], 90), 0, 1.05) * np.array([.985, .84, .56])          # 光环调成金的
    save(n, im); cut = im.copy(); cut[..., 3] *= 1 - body[..., 3]; save('lit-' + n, cut)
gun = rgba(*grade.panel(D / 'n_gun.png', 1.3)); x = (np.arange(w) + .5) / k
for n, keep in (('gunLeft', x < 966), ('gunRight', x >= 966)): g = gun.copy(); g[..., 3] *= keep[None]; g[..., :3] = np.clip(g[..., :3] * 1.25, 0, 1); save('lit-' + n, g)
[j.result() for j in JOBS]
(R / 'site/orgs/curia/layers.js').write_text('// 每张图在《众生行记》0:19.6 那一格（1920×824）里的位置 [左, 上, 宽, 高]，art/orgs/curia/pack.py 出的，不手改\nexport const LAYERS = ' + json.dumps(BOX) + '\n'); print({n: (O / f'{n}.webp').stat().st_size // 1024 for n in BOX})

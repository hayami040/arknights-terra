"""把合好光的舞台转成网页图：亮、灭两张底图，九束追光（裁成小块，带透明），一束光柱。
用法：art/r.sh art/orgs/afterglow/export.py [wide] [tall]      产物 site/orgs/afterglow/img/，追光各贴在哪写进 site/orgs/afterglow/pools.js。人物页的版画另由 prints_ink.py 出"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[3]; OUT, IMG = ROOT / 'out/orgs/afterglow', ROOT / 'site/orgs/afterglow/img'; SEATS = json.loads((ROOT / 'art/orgs/afterglow/seats.json').read_text()); PAD = {'wide': (240, 90), 'tall': (70, 60)}
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
where = OUT / 'pools.json'; P = json.loads(where.read_text()) if where.exists() else {}; size = lambda f: f.stat().st_size // 1024
for which in [a for a in sys.argv[1:] if a in PAD] or list(PAD):
    px, py = PAD[which]; W, H = SEATS[which]['size']
    for n in ('lit', 'dark'): im = Image.open(OUT / f'{which}_{n}.png'); im.save(IMG / f'{which}-{n}.webp', quality=87, method=6, use_sharp_yuv=True); print(which, n, im.size, size(IMG / f'{which}-{n}.webp'), 'KB')
    k = im.width / (W + 2 * px); P[which] = {'pad': [px, py], 'at': {}}; total = 0
    for i, who in enumerate(SEATS[which]['at']):
        x, y, r, foot = SEATS[which]['at'][who]; a = np.asarray(Image.open(OUT / f'{which}_pool{i + 1}.png').convert('RGB')).astype(np.float32) / 255; box = [max(0, int((x - r * 3.8 + px) * k)), max(0, int((y - r * 2.4 + py) * k)), min(im.width, int((x + r * 3.8 + px) * k)), min(im.height, int((foot + r * 2.7 + py) * k))]; q = np.maximum(a[box[1]:box[3], box[0]:box[2]] - .012, 0); h, w = q.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; q = q * np.clip(np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)) / (26 * k), 0, 1)[..., None]
        al = q.max(-1); f = IMG / f'{which}-pool-{i + 1}.webp'; Image.fromarray((np.dstack([np.clip(q / np.maximum(al, 1 / 255)[..., None], 0, 1), al]) * 255 + .5).astype(np.uint8), 'RGBA').save(f, quality=84, alpha_quality=92, method=6); total += size(f)          # 颜色除以透明度，叠上去正好等于加光
        P[which]['at'][who] = [i + 1, *[round(v, 1) for v in (box[0] / k - px, box[1] / k - py, (box[2] - box[0]) / k, (box[3] - box[1]) / k)]]
    print(which, '追光九张', total, 'KB')
where.write_text(json.dumps(P, ensure_ascii=False)); (ROOT / 'site/orgs/afterglow/pools.js').write_text(f'// 每人那束追光照出来的亮斑，图是第几张、贴在哪（设计坐标：左、上、宽、高）。pad 是底图四边比画面多渲的。art/orgs/afterglow/export.py 出的，不手改\nexport const POOLS = {json.dumps(P, ensure_ascii=False)}\n')
# 光柱：灯口窄、落地宽，灯口最亮，边是虚的，里头一丝丝深浅，中段有一点飘着的雾
h, w = 1350, 630; y, x = np.mgrid[0:h, 0:w].astype(np.float32); v = y / h; half = .14 + .74 * v; u = (x / w * 2 - 1) / half; n = 240; rng = np.random.default_rng(8); g1 = lambda s: (lambda a: a / a.std())(cv2.GaussianBlur(rng.normal(size=(1, n)).astype(np.float32), (0, 0), s)[0]); ray = np.interp((np.clip(u, -1.3, 1.3) / 2.6 + .5) * (n - 1), np.arange(n), g1(1.6) * .35 + g1(6) * .65); mist = sum(cv2.resize(rng.normal(size=(int(h / s) + 3, int(w / s) + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * a for s, a in ((260, .6), (120, .35), (50, .16)))
a = np.exp(-np.abs(u / .80) ** 3.2) * (.20 + .34 * np.exp(-v * 3.4) + .05 * v) * np.clip(1 + .20 * ray * (1 - .5 * v) + .16 * mist, .2, 1.8) * ramp(v, 0, .05) * (1 - ramp(v, .84, .985)); a *= 1 - ramp(np.abs(x / w * 2 - 1), .86, 1); a += rng.normal(size=(h, w)) * .003 * (a > .02)
Image.fromarray((np.dstack([np.broadcast_to(hexc('#ffeccf'), (h, w, 3)), np.clip(a, 0, 1)]) * 255 + .5).astype(np.uint8), 'RGBA').save(IMG / 'beam.webp', quality=82, alpha_quality=95, method=6); print('光柱', size(IMG / 'beam.webp'), 'KB')

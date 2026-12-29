"""官方团徽描成矢量，叠回原图量误差。用法：art/r.sh art/orgs/autonomy/logo.py
产物：site/orgs/autonomy/emblem.js（带俄文的全版、去掉俄文的小版，510×510 的坐标），badge.svg（近景用，小版，白色）；docs/…/检查/标志_对照.jpg"""
import pathlib, cv2, numpy as np
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parents[3]; SRC = ROOT / 'references/orgs/autonomy/Logo_乌萨斯学生自治团.png'
a = np.asarray(Image.open(SRC).convert('RGBA'))[..., 3].astype(np.float32); h, w = a.shape; K = 10
big = cv2.resize(a, (w * K, h * K), interpolation=cv2.INTER_CUBIC); C, H = cv2.findContours((big > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
def smooth(p):
    """先抹掉放大的台阶，再按 0.12 个原图像素的误差收成折线；拐角自然留住"""
    p = p[:, 0].astype(np.float64); n = len(p); s = 5; k = np.exp(-.5 * (np.arange(-15, 16) / s) ** 2); k /= k.sum(); q = np.stack([np.convolve(np.r_[p[-15:, i], p[:, i], p[:15, i]], k, 'valid') for i in (0, 1)], -1) if n > 60 else p
    c = np.linalg.norm(q - p, axis=1) > 5.5; q[c] = p[c]                          # 尖角不抹圆
    return cv2.approxPolyDP(np.round(q * 16).astype(np.int32)[:, None], .045 * K * 16, True)[:, 0] / 16 / K + .5 / K
P = []
for c, hh in zip(C, H[0]):
    if cv2.contourArea(c) < 3 * K * K: continue
    q = smooth(c); m = q.mean(0); r = np.hypot(*(q - [w / 2, h / 2]).T); P.append(dict(p=q, area=cv2.contourArea(c) / K / K, hole=hh[3] >= 0, rmin=r.min(), rmax=r.max(), n=len(q)))
for q in sorted(P, key=lambda q: -q['area'])[:14]: print({k: (round(float(v), 1) if k != 'hole' else v) for k, v in q.items() if k != 'p'})
text = lambda q: q['rmin'] > 128 and q['rmax'] < 190 and q['area'] < 900
d = lambda L: ''.join('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q['p']) + 'Z' for q in L); full, small = d(P), d([q for q in P if not text(q)]); print('全版', len(P), '段', len(full) // 1024, 'KB；字', sum(map(text, P)), '段')
def draw(L, s=4):
    m = np.zeros((h * s, w * s), np.uint8); cv2.fillPoly(m, [np.round((q['p'] * s - .5) * 16).astype(np.int32) for q in L], 255, cv2.LINE_8, 4); return m
m = draw(P); o = cv2.resize(a, (w * 4, h * 4), interpolation=cv2.INTER_CUBIC) > 127; diff = (m > 127) != o; dt = np.minimum(cv2.distanceTransform(255 - m, cv2.DIST_L2, 5) + cv2.distanceTransform(m, cv2.DIST_L2, 5), 99); edge = cv2.Canny((o * 255).astype(np.uint8), 50, 150) > 0; print('边缘差（原图像素） 中位', round(float(np.median(dt[edge])) / 4, 2), '99%', round(float(np.percentile(dt[edge], 99)) / 4, 2), '最大', round(float(dt[edge].max()) / 4, 2), '| 面积差', round(diff.mean() * 100, 2), '%')
O = ROOT / 'site/orgs/autonomy'; O.mkdir(parents=True, exist_ok=True)
(O / 'emblem.js').write_text(f"// 乌萨斯学生自治团的官方团徽，art/orgs/autonomy/logo.py 描的。画布 0 0 {w} {h}，evenodd。SMALL 去掉了一圈俄文，字小的地方用\nexport const FULL = '{full}'\nexport const SMALL = '{small}'\n")
(O / 'badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -20 {w + 40} {h + 40}"><path fill="#fff" fill-rule="evenodd" d="{small}"/></svg>\n')
S = 900; cr = (150, 20, 360, 230); pan = []
for t, im in (('官方原图', o * 255), ('描的', m), ('叠在一起，红是差的', None)):
    if im is None: im = np.stack([np.where(diff, 255, m * .55 + 20), np.where(diff, 40, m * .55 + 20), np.where(diff, 40, m * .55 + 20)], -1)
    else: im = np.repeat(im[..., None], 3, -1) * .82 + 30
    im = Image.fromarray(im.astype(np.uint8)); pan.append((im.resize((S, S), Image.LANCZOS), im.crop([v * 4 for v in cr]).resize((S, S), Image.LANCZOS)))
sh = Image.new('RGB', (S * 3 + 40, S * 2 + 20), '#888'); [sh.paste(p, (i * (S + 20), j * (S + 20))) for i, q in enumerate(pan) for j, p in enumerate(q)]; D = ROOT / 'docs/次级势力/乌萨斯学生自治团/检查'; D.mkdir(exist_ok=True); sh.save(D / '标志_对照.jpg', quality=88)

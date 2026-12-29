"""把官方徽记和招牌描成矢量，写 marks.json；再把描的和原图叠着比，出 检查/标志_对照.jpg。
用法：uv run --no-project --python 3.12 --with pillow --with numpy --with scipy --with opencv-python-headless --with potracer python -I art/orgs/lungmen/trace.py
每个标志：{ box: [宽, 高], d: 'M…' }，坐标是标志自己的框。填色都用 evenodd。"""
import json, pathlib
import cv2, numpy as np, potrace
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as N
ROOT = pathlib.Path(__file__).resolve().parents[3]; REF = ROOT / 'references/orgs/lungmen'; UP = 4; OUT, SHOW = {}, []
def bez(mask, turd=6, corner=1.0, opt=.4, k=None):
    """遮罩（放大 k 倍的）→ 曲线，坐标除回原图像素"""
    k = k or UP; p = potrace.Bitmap(~mask).trace(turdsize=turd * k * k, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY, alphamax=corner, opticurve=True, opttolerance=opt); f = lambda q: (q.x / k, q.y / k); s = []
    for c in p:
        s.append(('M', f(c.start_point)))
        for g in c.segments: s += [('L', f(g.c)), ('L', f(g.end_point))] if g.is_corner else [('C', f(g.c1), f(g.c2), f(g.end_point))]
        s.append(('Z',))
    return s
def text(s, ox=0, oy=0, k=1.): return ''.join(c[0] + ' '.join(f'{(x - ox) * k:.1f} {(y - oy) * k:.1f}' for x, y in c[1:]) for c in s)
def raster(s, w, h, k):
    """把曲线画回去，跟原图比"""
    im = np.zeros((round(h * k), round(w * k)), np.uint8); polys, cur = [], []
    for c in s:
        if c[0] == 'M': cur = [c[1]]
        elif c[0] == 'L': cur.append(c[1])
        elif c[0] == 'C':
            a = np.array(cur[-1]); b, d, e = map(np.array, c[1:]); cur += [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * d + t ** 3 * e) for t in np.linspace(.1, 1, 10)]
        else: polys.append(np.round(np.array(cur) * k * 16).astype(np.int32))
    cv2.fillPoly(im, polys, 255, cv2.LINE_AA, 4); return im
def big(a): q = cv2.resize(a.astype(np.float32), None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC); return cv2.GaussianBlur(q, (0, 0), 1.6) if UP > 1 else q
def keep(name, alpha, crop=None, sym=False, **kw):
    a = alpha.astype(np.float32); a = a / a.max(); H, W = a.shape
    if crop: x0, y0, x1, y1 = crop; b = np.zeros_like(a); b[y0:y1, x0:x1] = a[y0:y1, x0:x1]; a = b
    m = big(a) > .5; s = bez(m, **kw); ys, xs = np.where(m); ox, oy, w, h = xs.min() / UP, ys.min() / UP, (np.ptp(xs) + 1) / UP, (np.ptp(ys) + 1) / UP
    OUT[name] = dict(box=[round(float(w), 2), round(float(h), 2)], d=text(s, ox, oy)); r = raster(s, W, H, UP) > 127
    e1, e2 = m ^ N.binary_erosion(m), r ^ N.binary_erosion(r); d = np.concatenate([N.distance_transform_edt(~e2)[e1], N.distance_transform_edt(~e1)[e2]]) / UP
    print(name, f'边缘差 平均 {d.mean():.2f} 九成九 {np.percentile(d, 99):.2f} 最大 {d.max():.2f} 个原图像素', len(OUT[name]['d'])); X = slice(max(0, int(oy) - 4), int(oy + h) + 5), slice(max(0, int(ox) - 4), int(ox + w) + 5)
    SHOW.append((name, a[X], raster(s, W, H, 1)[X] / 255., float(np.percentile(d, 99))))
L = lambda f: np.asarray(Image.open(REF / f).convert('RGBA'))[..., 3]
a = L('Logo_炎-龙门.png'); keep('dragon', a, (0, 0, 510, 440), corner=.75, opt=1.)
a = L('Logo_龙门近卫局.png').copy(); BAR = [i for i in range(270, 300) if ((a[i, 180:330] > 128)[1:] != (a[i, 180:330] > 128)[:-1]).sum() > 30]; print('条码在', BAR); a[min(BAR) - 1:max(BAR) + 2, 160:350] = np.where(a[min(BAR) - 1:max(BAR) + 2, 160:350] > 0, 0, 0); keep('shield', a, (0, 0, 510, 377), corner=.8, opt=1.)          # 龙首底下那道条码不画

a = L('企鹅物流logo.png'); keep('penguin', np.where(a > 200, a, 0), (0, 0, 394, 375), opt=1.)
a = L('Logo_鲤氏侦探事务所.png'); keep('knot', N.gaussian_filter(np.where(a > 0, a, 0).astype(np.float32), .1))
# 绳结里网点的那两股：把网点糊成实的，减去实色的两股
g = N.gaussian_filter(a.astype(np.float32) / 255, 7) > .16; solid = N.binary_opening(a > 128, iterations=9); solid = N.binary_propagation(N.binary_erosion(a > 128, iterations=8), mask=N.binary_opening(a > 128, iterations=5)); weave = N.binary_opening(N.binary_closing(a > 60, iterations=6) & ~N.binary_dilation(solid, iterations=3), iterations=5)
OUT['knot'] = None; ys, xs = np.where(a > 60); box = xs.min(), ys.min(), np.ptp(xs) + 1., np.ptp(ys) + 1.
sa, sb = bez(big(solid) > .5), bez(big(weave) > .5); OUT['knot'] = dict(box=[float(box[2]), float(box[3])], d=text(sa, box[0], box[1]), weave=text(sb, box[0], box[1])); SHOW[-1] = ('knot', a / 255., np.maximum(raster(sa, 510, 510, 1) / 255., raster(sb, 510, 510, 1) / 510.), float('nan'))
# 路牌上的老鼠和区徽：照线框那张占位的放大图描
for n, f, t in (('rat', '占位_鼠.png', 25), ('ward', '占位_区徽.png', 20)):
    a = np.asarray(Image.open(ROOT / 'docs/次级势力/龙门/线框/src' / f).convert('RGBA'))[..., 3].astype(np.float32); a = N.gaussian_filter(a, 1.8)
    if n == 'rat': l, k = N.label(a > 128); sz = N.sum(a > 128, l, range(1, k + 1)); a = np.where(np.isin(l, [i + 1 for i, v in enumerate(sz) if v > 90]), a, 0)
    UP, was = 1, UP; keep(n, a, corner=1.05, opt=1.2, turd=t); UP = was
# 鲤氏招牌：两面各自拉正
def flat(f, quad, w, h): im = cv2.imread(str(REF / 'pv' / f)) if False else np.asarray(Image.open(REF / 'pv' / f).convert('RGB')); return cv2.warpPerspective(im, cv2.getPerspectiveTransform(np.float32(quad), np.float32([(0, 0), (w, 0), (w, h), (0, h)])), (w, h), flags=cv2.INTER_CUBIC).astype(np.float32) / 255
def tubes(name, im):
    r, g, b = im[..., 0], im[..., 1], im[..., 2]; sets = {'green': np.clip((g - .72) * 5 + .5, 0, 1) * (r < .72), 'gold': np.clip((np.minimum(r, g) - .72) * 5 + .5, 0, 1) * (r >= .72)}; H, W = g.shape; o = dict(box=[W, H]); show = np.zeros((H, W))
    if name == 'lee2': sets['amber'] = np.clip((r - .86) * 6 + .5, 0, 1) * (g < .83) * (r > .8); sets['gold'] = np.clip((g - .83) * 6 + .5, 0, 1)
    for k, m in sets.items():
        m = N.gaussian_filter(m, .8) > .5
        if not m.any(): continue
        s = bez(big(m) > .5, turd=14, opt=.6); o[k] = text(s); show = np.maximum(show, raster(s, W, H, 1) / 255.)
    OUT[name] = o; SHOW.append((name, im.max(-1), show, float('nan')))
OUT['cells'] = [(2, 0), (306, 8), (45, 362), (345, 368), (651, 306)]          # 五个小字的框各在哪；每个外框 268×325
tubes('lee1', flat('鲤氏第1话_招牌大图_左半_26.5.jpg', [(22, 222), (1184, 29), (1184, 606), (22, 798)], 960, 490))
tubes('lee2', flat('鲤氏第1话_招牌大图_右半_26.5.jpg', [(28, 30), (1138, 268), (1138, 936), (28, 698)], 930, 700))
(pathlib.Path(__file__).parent / 'marks.json').write_text(json.dumps(OUT))
FN = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 20); C = []
for n, a, r, e in SHOW:
    h = 330; w = round(a.shape[1] * h / a.shape[0]); f = lambda q: np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).resize((w, h), 1)); A, B_ = f(a), f(r); over = np.stack([A, B_, B_], -1); row = np.concatenate([np.stack([A] * 3, -1), np.stack([B_] * 3, -1), over], 1); im = Image.new('RGB', (row.shape[1], h + 28), (40, 40, 44)); im.paste(Image.fromarray(row), (0, 28)); ImageDraw.Draw(im).text((4, 2), f'{n}：原图 / 描的 / 叠着（红=原图多，青=描的多）' + ('' if e != e else f' 99% 边缘差 {e:.2f} 像素内'), fill=(255, 255, 255), font=FN); C.append(im)
W_ = 2100; rows, x, y, rh = [], 0, 0, 0; S = Image.new('RGB', (W_, 4000), (40, 40, 44))
for im in C:
    if im.width > W_: im = im.resize((W_, round(im.height * W_ / im.width)))
    if x + im.width > W_: x, y, rh = 0, y + rh + 10, 0
    S.paste(im, (x, y)); x += im.width + 14; rh = max(rh, im.height)
S.crop((0, 0, W_, y + rh)).save(ROOT / 'docs/次级势力/龙门/检查/标志_对照.jpg', quality=90)

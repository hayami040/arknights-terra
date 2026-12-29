"""把阿戈尔国徽、深海猎人徽记照官方原图描成矢量，写 site/orgs/milliarium/logos.js 和 badge.svg，再和原图叠着比。
用法：art/r.sh art/orgs/milliarium/logo.py      出 docs/次级势力/深海猎人和弥利亚留姆/检查/标志_对照.jpg，报边缘差几个原图像素"""
import cv2, json, numpy as np, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[3]; OUT = ROOT / 'site/orgs/milliarium'; OUT.mkdir(parents=True, exist_ok=True)
SRC = dict(aegir='references/official/logo/Logo_阿戈尔.png', hunter='references/orgs/milliarium/Logo_深海猎人.png'); NAME = dict(aegir='阿戈尔国徽', hunter='深海猎人徽记')
UP, EPS = 6, .22
def ink(f):
    a = np.asarray(Image.open(ROOT / f).convert('RGBA')).astype(np.float32) / 255; al = a[..., 3]; lum = a[..., :3].mean(-1)
    return al * lum if (lum[al > .5].mean() if (al > .5).any() else 0) > .4 else al
def trace(m):
    big = cv2.resize(m, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC); big = cv2.GaussianBlur(big, (0, 0), UP * .12); cs, tree = cv2.findContours((big > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); d = ''
    for c in cs:
        if cv2.contourArea(c) < UP * UP * 1: continue
        q = cv2.approxPolyDP(c, EPS * UP, True)[:, 0] / UP + .5 / UP; d += 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + 'Z'
    return d
def fill(d, w, h, k):
    img = np.zeros((h * k, w * k), np.uint8); polys = [np.array([[float(v) for v in p.split()] for p in s[:-1].split('L')]) for s in d.split('M')[1:]]; cv2.fillPoly(img, [np.round(p * k * 16).astype(np.int32) for p in polys], 255, cv2.LINE_AA, 4); return img.astype(np.float32) / 255
marks, tiles = {}, []
for key, f in SRC.items():
    m = ink(f); h, w = m.shape; d = trace(m); ys, xs = np.where(m > .5); box = [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)]; marks[key] = dict(viewBox=box, d=d)
    k = 4; mine = fill(d, w, h, k) > .5; src = cv2.resize(m, (w * k, h * k), interpolation=cv2.INTER_CUBIC) > .5
    far = lambda a, b: cv2.distanceTransform((~cv2.morphologyEx(b.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(bool)).astype(np.uint8), cv2.DIST_L2, 5)[cv2.morphologyEx(a.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0] / k
    e = np.r_[far(mine, src), far(src, mine)]; print(NAME[key], w, h, '框', box, len(d), '字节  边缘差：中位 %.2f 99%% %.2f 最大 %.2f 个原图像素' % (np.median(e), np.percentile(e, 99), e.max()))
    s = 640; r = min(s / w, s / h) / k; fit = lambda a: np.pad(cv2.resize(a.astype(np.float32), None, fx=r, fy=r, interpolation=cv2.INTER_AREA), ((0, 0), (0, 0))); A, B = fit(src), fit(mine); q = np.zeros((s, s * 3, 3), np.float32) + .07
    q[:A.shape[0], :A.shape[1]] += A[..., None] * .9; q[:A.shape[0], s:s + A.shape[1]] += B[..., None] * .9; q[:A.shape[0], 2 * s:2 * s + A.shape[1]] = .07 + np.dstack([B * .9, A * .45 + B * .45, A * .9]); tiles.append(np.clip(q, 0, 1))
(OUT / 'logos.js').write_text('// 照官方原图描的矢量，由 art/orgs/milliarium/logo.py 写。aegir 是阿戈尔国徽，hunter 是深海猎人徽记\nexport const LOGOS = ' + json.dumps(marks, separators=(',', ':')) + '\n')
x, y, w, h = marks['aegir']['viewBox']; (OUT / 'badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}"><path fill="#f4ecd0" fill-rule="evenodd" d="{marks["aegir"]["d"]}"/></svg>')
o = ROOT / 'docs/次级势力/深海猎人和弥利亚留姆/检查'; o.mkdir(exist_ok=True); Image.fromarray((np.vstack(tiles) * 255).astype(np.uint8)).save(o / '标志_对照.jpg', quality=92); print('左 原图，中 描的，右 叠在一起：重合是白，只有原图的蓝，只有描的橙')

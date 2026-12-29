"""从官方概略图里读出：探明的范围、陆地和水、粗糙的山地、六边形格子属于哪国、各国描边的颜色。输出 out/terra_read.npz"""
import json, pathlib, numpy as np, cv2
from scipy import ndimage as N, optimize as O
R = pathlib.Path(__file__).resolve().parents[1]; im = cv2.imread(str(R / 'references/terra-atlas-cn/terra-base.jpg')); h, w = im.shape[:2]; lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0]
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
# 没探明的地方是白格子：很亮而且平
flat = G(np.abs(L - G(L, 2)), 3); white = (L > 186) & (flat < 2.6); white = cv2.morphologyEx(white.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); white = cv2.morphologyEx(white, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); n, lb, st, _ = cv2.connectedComponentsWithStats(1 - white); keep = 1 + np.argmax(st[1:, 4]); known = (lb == keep); known = N.binary_fill_holes(known)
geo = json.load(open(R / 'references/terra-atlas-cn/region-geometry.json'))['regions']; geo = geo if isinstance(geo, list) else [dict(id=k, **v) for k, v in geo.items()]; import re
def rings(d): return [np.array([[float(x) for x in p.split(',')] for p in re.findall(r'-?[\d.]+,-?[\d.]+', s)]) for s in d.split('Z') if s.strip()]
own = np.zeros((h, w), np.int32); ids = [g['id'] for g in geo]
for i, g in enumerate(geo): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(r).astype(np.int32) for r in rings(g['path'])], 1); own[m > 0] = i + 1
known |= own > 0
# 去掉印在上面的字、徽记、描边，补成底下的山水
bh = cv2.morphologyEx(L, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))) - L; txt = (bh > 26).astype(np.uint8); edge = cv2.morphologyEx((own > 0).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)); mask = cv2.dilate(((txt > 0) & (L < 150) | (edge > 0)).astype(np.uint8), np.ones((3, 3), np.uint8)); clean = cv2.inpaint(np.clip(L, 0, 255).astype(np.uint8), mask, 5, cv2.INPAINT_TELEA).astype(np.float32)
inside = own > 0; ring = cv2.dilate(inside.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool) & ~inside & known; lift = np.median(clean[inside]) - np.median(clean[ring]); clean = clean - inside * lift * .8                         # 版图里被提亮过，压回去
np.savez(R / 'out/terra_read.npz', L=L, clean=clean, known=known, own=own, ids=np.array(ids))
print('提亮', lift, '探明', known.mean()); cv2.imwrite(str(R / 'out/_look/read.jpg'), np.hstack([clean, known * 200 + (own > 0) * 50]).astype(np.uint8))

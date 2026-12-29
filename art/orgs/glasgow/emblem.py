"""格拉斯哥帮的喷漆徽记描成矢量，再叠回原图比。art/r.sh art/orgs/glasgow/emblem.py
原图 references/orgs/glasgow/Logo_格拉斯哥帮.png（510×510，白色透明底）。写 site/orgs/glasgow/badge.svg（白色，近景用）、emblem.js（界面用），出 检查/标志_对照.jpg。"""
import pathlib
import cv2
import numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[3]
src = np.asarray(Image.open(R / 'references/orgs/glasgow/Logo_格拉斯哥帮.png').convert('RGBA'))[..., 3].astype(np.float32) / 255
U = 6
big = cv2.GaussianBlur(cv2.resize(src, None, fx=U, fy=U, interpolation=cv2.INTER_CUBIC), (0, 0), U * .42)
loops, tree = cv2.findContours((big > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
paths = []
for c in loops:
    if abs(cv2.contourArea(c)) < 2 * U * U: continue                     # 比几个像素还小的飞沫不要
    c = c[:, 0].astype(np.float32)
    k = 7                                                                  # 顺着边抹平一点，像素台阶就没了
    c = np.stack([np.convolve(np.r_[c[-k:, i], c[:, i], c[:k, i]], np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), 'valid') for i in (0, 1)], 1)
    q = cv2.approxPolyDP(c[:, None].astype(np.float32), .22 * U, True)[:, 0] / U + .5 / U
    if len(q) > 2: paths.append(q)
al = np.concatenate(paths); lo, hi = al.min(0) - 2, al.max(0) + 2
d = ''.join('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + 'Z' for q in paths)
box = f'{lo[0]:.0f} {lo[1]:.0f} {hi[0] - lo[0]:.0f} {hi[1] - lo[1]:.0f}'
out = R / 'site/orgs/glasgow'; out.mkdir(parents=True, exist_ok=True)
(out / 'badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}"><path fill="#fff" fill-rule="evenodd" d="{d}"/></svg>\n')
(out / 'emblem.js').write_text('// 格拉斯哥帮的喷漆徽记，照官方图描的矢量。art/orgs/glasgow/emblem.py 写的，不手改\nexport const EMBLEM = { viewBox: [' + box.replace(' ', ', ') + f"], d: '{d}' }}\n")
# 比：原图和矢量的边各差多远（原图像素）
m = np.zeros((510 * U, 510 * U), np.uint8)
cv2.fillPoly(m, [np.round(q * U * 16).astype(np.int32) for q in paths], 255, cv2.LINE_8, 4)
edge = lambda b: cv2.morphologyEx(b, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
A, B = (big > .5).astype(np.uint8), (m > 127).astype(np.uint8)
da = cv2.distanceTransform((~edge(A)).astype(np.uint8), cv2.DIST_L2, 5); far = da[edge(B)] / U
db = cv2.distanceTransform((~edge(B)).astype(np.uint8), cv2.DIST_L2, 5); lost = db[edge(A)] / U
print('描出', len(paths), '圈', sum(map(len, paths)), '点；矢量的边离原图的边：中位', far.mean().round(2), '99%', np.percentile(far, 99).round(2), '最大', far.max().round(2), '；原图的边没描到的：99%', np.percentile(lost, 99).round(2), '最大', lost.max().round(2), '个原图像素；', (out / 'badge.svg').stat().st_size // 1024, 'KB')
v = cv2.resize(m, (1020, 1020), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; o = cv2.resize(src, (1020, 1020), interpolation=cv2.INTER_CUBIC).clip(0, 1)
bg = np.array([.16, .14, .13]); one = lambda a: bg + (1 - bg) * a[..., None]
diff = np.stack([o, v, v], -1) * .85 + .1
S = np.concatenate([one(o), one(v), diff], 1)[90:990]
Image.fromarray((S.clip(0, 1) * 255).astype(np.uint8)).save(R / 'docs/次级势力/格拉斯哥帮和自救军/检查/标志_对照.jpg', quality=90)

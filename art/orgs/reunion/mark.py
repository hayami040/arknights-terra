"""整合运动官方标志描成矢量，再叠回原图量边缘差多少。
用法：art/r.sh art/orgs/reunion/mark.py      出 site/orgs/reunion/mark.svg、badge.svg、art/orgs/reunion/mark.json、docs/次级势力/整合运动/检查/标志_对照.jpg"""
import json, pathlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[3]; S = 6
src = np.array(Image.open(R / 'references/orgs/reunion/Logo_整合运动_黑底.png').convert('L'))
big = cv2.GaussianBlur(cv2.resize(src, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC), (0, 0), 2.0); _, mask = cv2.threshold(big, 127, 255, 0)
found, _ = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); rings = []
for c in found:
    if cv2.contourArea(c) < .06 * S * S: continue                       # 比一个原图像素还小的点不描
    rings.append(np.round((cv2.approxPolyDP(c, 1.1, True)[:, 0] + .5) / S - .5 + .5, 2))          # 像素格的左上角算 0
box = [146, 17, 202, 480]; x, y, w, h = box; d = ''.join('M' + 'L'.join(f'{a:g} {b:g}' for a, b in r - [x, y]) + 'Z' for r in rings)
json.dump({'width': w, 'height': h, 'd': d}, open(R / 'art/orgs/reunion/mark.json', 'w'))
O = R / 'site/orgs/reunion'; O.mkdir(parents=True, exist_ok=True)
(O / 'mark.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><path fill="#f1efec" fill-rule="evenodd" d="{d}"/></svg>\n')
k = 74 / h; (O / 'badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path transform="translate({50 - w * k / 2:.2f} 13) scale({k:.4f})" fill="#f1ece2" fill-rule="evenodd" d="{d}"/></svg>\n')
# 叠回去：两边轮廓上每一点离对方多远
again = np.zeros_like(mask); pts = [np.int32(np.round((r) * S * 16)) for r in rings]; cv2.fillPoly(again, pts, 255, cv2.LINE_8, 4); edge = lambda m: cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
A, B = edge(mask), edge(again); far = lambda m: cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) / S; off = np.r_[far(A)[B], far(B)[A]]
print(f'{len(rings)} 圈 {sum(map(len, rings))} 点；边缘差（原图像素）中位 {np.median(off):.2f}，九成九以内 {np.percentile(off, 99):.2f}，最大 {off.max():.2f}')
f = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 22); sheet = Image.new('RGB', (1560, 1060), '#444'); g = ImageDraw.Draw(sheet)
crop = (slice(8 * S, 504 * S), slice(136 * S, 358 * S)); one, two = big[crop], again[crop]; mixd = np.dstack([one, two, two]); z = lambda a: Image.fromarray(a).convert('RGB').resize((450, 1005), Image.LANCZOS)
for i, (a, t) in enumerate(((one, '官方图'), (two, '描的矢量'), (mixd, f'叠着：只有官方有的红，只有我有的青。最大差 {off.max():.2f} 像素'))): sheet.paste(z(a), (20 + i * 500, 44)); g.text((20 + i * 500, 10), t, font=f, fill='white')
P = R / 'docs/次级势力/整合运动/检查'; P.mkdir(exist_ok=True); sheet.save(P / '标志_对照.jpg', quality=90)

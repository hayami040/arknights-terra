"""描鹿首徽记：Logo_萨米.png 的透明度 → 一圈圈轮廓 → 直的地方直、弯的地方用二次曲线。写 site/orgs/wetland/badge.svg，和原图叠着量。
用法：art/r.sh art/orgs/wetland/badge.py"""
import numpy as np, cv2, re
from PIL import Image
I = np.array(Image.open('references/orgs/wetland/Logo_萨米.png').convert('RGBA')).astype(np.float32); a = I[..., 3] / 255; h, w = a.shape; K = 6; U = cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC); U = cv2.GaussianBlur(U, (0, 0), K * .35)
C, H = cv2.findContours((U > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); paths = []; polys = []
for c in C:
    if cv2.contourArea(c) < 3 * K * K: continue
    P = (c[:, 0].astype(np.float32) + .5) / K; n = len(P); s = max(3, int(K * 1.2)); idx = np.arange(n); f = P[(idx + s) % n] - P; b = P - P[(idx - s) % n]; ang = np.abs(np.angle((f[:, 0] + 1j * f[:, 1]) * np.conj(b[:, 0] + 1j * b[:, 1]))); corner = [i for i in idx if ang[i] > .55 and ang[i] == max(ang[(i + np.arange(-s, s + 1)) % n])]; q = []
    for i in corner:
        if not q or i - q[-1] > s: q.append(i)
    corner = q or [0]; nodes = []
    for m, i in enumerate(corner):          # 两个尖角之间：先压成折线，再把中间的点当控制点
        j = corner[(m + 1) % len(corner)]; seg = P[np.arange(i, j if j > i else j + n) % n]; seg = np.vstack([seg, P[j % n]]); e = cv2.approxPolyDP(seg[:, None].astype(np.float32), .26, False)[:, 0]; nodes.append(e)
    d = f'M{nodes[0][0][0]:.1f} {nodes[0][0][1]:.1f}'; pts = [nodes[0][0]]
    for e in nodes:
        if len(e) == 2: d += f'L{e[1][0]:.1f} {e[1][1]:.1f}'; pts.append(e[1]); continue
        for t in range(1, len(e) - 1):
            z = (e[t] + e[t + 1]) / 2 if t < len(e) - 2 else e[-1]; p0 = pts[-1]; d += f'Q{e[t][0]:.1f} {e[t][1]:.1f} {z[0]:.1f} {z[1]:.1f}'; pts += [(1 - u) ** 2 * p0 + 2 * u * (1 - u) * e[t] + u * u * z for u in np.linspace(.12, 1, 8)]
    paths.append(d + 'Z'); polys.append(np.array(pts))
ys, xs = np.nonzero(a > .5); box = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
open('site/orgs/wetland/badge.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box[0]} {box[1]} {box[2] - box[0]} {box[3] - box[1]}"><path fill="#f6eedd" fill-rule="evenodd" d="{"".join(paths)}"/></svg>\n')
R = np.zeros((h * 4, w * 4), np.uint8); cv2.fillPoly(R, [np.round(p * 4 * 16).astype(np.int32) for p in polys], 255, cv2.LINE_8, 4); T = cv2.resize(a, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC) > .5; M = R > 127
edge = lambda m: cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0; D = cv2.distanceTransform((~edge(T)).astype(np.uint8), cv2.DIST_L2, 5) / 4; e = D[edge(M)]; print(w, h, '条数', len(paths), '边缘差 中位', round(float(np.median(e)), 2), '99%', round(float(np.percentile(e, 99)), 2), '最大', round(float(e.max()), 2), '个原图像素；文件', len(''.join(paths)))
o = np.stack([T * 255, M * 255, M * 255], -1).astype(np.uint8); Image.fromarray(np.hstack([np.stack([T * 255] * 3, -1).astype(np.uint8), np.stack([M * 255] * 3, -1).astype(np.uint8), o])).resize((1500, int(1500 * h / w / 3))).save('art/orgs/wetland/_tmp/badge.png')

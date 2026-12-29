"""角炉徽记：从「熔炉“还魂”记」预告图上把露出来的上半描成矢量。用法：art/r.sh art/orgs/furnace/logo/emblem.py
坐标是原图裁块 (1175,50)-(1390,225) 放大 6 倍，所以 6 = 1 个原图像素。先按明暗求边界，再用左右两半里干净的那半镜像。出 emblem.json 和对照图。"""
import json, pathlib, numpy as np, cv2
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[4]; H = pathlib.Path(__file__).resolve().parent; K = 6
a = Image.open(R / 'references/near/kazdel/活动预告_熔炉“还魂”记_01.jpg').convert('RGB').crop((1175, 50, 1390, 225)); big = np.asarray(a.resize((215 * K, 175 * K), 3)).astype(np.float32)
v = cv2.GaussianBlur(big, (0, 0), 3.2); lum = v @ np.array([.45, .35, .20], np.float32)
np.save(H / '_lum.npy', lum); print(lum.min(), np.percentile(lum, [5, 20, 50, 80, 95]))
for n, (x, y) in dict(角=(540, 350), 侧刺=(320, 430), 弧=(130, 720), 里面=(320, 600), 角间=(645, 300), 外左=(200, 450), 外右=(1150, 450), 火=(640, 640), 火边=(560, 680)).items(): print(n, lum[y, x], v[y, x].round())
AX = 648; m = (lum < 40).astype(np.uint8); m[:, AX:] = 0; m[660:, 186:] = 0; m[870:] = 0; m[:, :60] = 0
m[690:, 60:186] = (lum[690:, 60:186] < 46)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m); keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, 4] > 500: keep[lab == i] = 1; print(i, st[i])
v = np.stack([keep * 255] * 3, -1) * .5 + big * .8; Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).save(H / '_mask.png'); np.save(H / '_keep.npy', keep)
# ---------- 照边界点成干净的轮廓（尖角收尖），左右镜像 ----------
BODY = [(592, 62), (606, 118), (610, 180), (609, 240), (600, 330), (585, 388), (566, 440), (553, 482), (526, 527), (508, 562), (482, 602), (479, 578), (468, 545), (432, 506), (410, 498), (375, 497), (346, 508), (322, 526), (290, 546), (256, 590), (232, 630), (217, 690), (212, 742), (213, 800), (216, 868), (82, 868), (84, 815), (90, 775), (98, 735), (112, 690), (135, 645), (160, 612), (195, 573), (240, 541), (269, 507), (275, 470), (283, 430), (279, 400), (271, 371), (310, 393), (350, 408), (390, 417), (420, 392), (455, 356), (485, 318), (520, 286), (545, 245), (565, 208), (573, 160), (582, 112)]
FLAME = [(648, 404), (637, 430), (626, 448), (618, 420), (607, 424), (602, 470), (600, 520), (590, 575), (570, 612), (545, 650), (528, 690), (508, 742), (546, 742), (566, 700), (604, 648), (625, 600), (637, 545), (648, 476)]
HEART = [(648, 548), (633, 592), (612, 640), (592, 696), (584, 742), (614, 742), (620, 704), (634, 682), (648, 678)]
STICKS = [((336, 520), (430, 590)), ((356, 614), (508, 676)), ((280, 664), (408, 688)), ((218, 744), (466, 744)), ((458, 606), (528, 646)), ((460, 696), (496, 706)), ((520, 552), (556, 616)), ((540, 526), (580, 592)), ((558, 474), (574, 502)), ((606, 366), (620, 470))]
def stick(p, q, w=8.5): p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.hypot(*(q - p)); e = np.array([-d[1], d[0]]) * w; return np.array([p - e, q - e, q + e, p + e])
half = [np.array(BODY, float), np.array(FLAME, float), np.array(HEART, float), *[stick(*q) for q in STICKS]]
mirror = lambda q: np.array([(2 * AX - x, y) for x, y in q])[::-1]; area = lambda q: float(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])); paths = [q if area(q) > 0 else q[::-1] for q in half + [mirror(q) for q in half]]          # 绕的方向一致，叠着的地方才不会挖空
json.dump({'viewBox': [82, 60, 1132, 808], 'd': ''.join('M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in q) + 'Z' for q in paths)}, open(H / 'emblem.json', 'w'))
Z = np.zeros(lum.shape, np.uint8); [cv2.fillPoly(Z, [np.round(q).astype(np.int32)], 1) for q in paths]
edge = cv2.morphologyEx(Z, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0; show = big.copy(); show[edge] = (0, 255, 220); sil = np.full_like(big, 24); sil[Z > 0] = (195, 117, 50)
Image.fromarray(np.clip(np.hstack([big, show, sil]), 0, 255).astype(np.uint8)).save(H / 'compare.png')
B = np.zeros_like(Z); cv2.fillPoly(B, [np.round(half[0]).astype(np.int32)], 1); E1 = cv2.morphologyEx(B, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0; E0 = cv2.morphologyEx(keep, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0; dt = cv2.distanceTransform((~E0).astype(np.uint8), cv2.DIST_L2, 5)
w = np.zeros_like(Z); w[80:640, 80:600] = 1; w[640:760, 60:180] = 1; q = dt[E1 & (w > 0)] / 6; print('角、侧刺、侧弧的边和原图差（原图像素）：中位 %.2f 九成五 %.2f 最大 %.2f' % tuple(np.percentile(q, [50, 95, 100])))

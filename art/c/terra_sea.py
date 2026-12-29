"""从《大地巡旅》1 章 6 页的印刷版地图里抠出水面。输出 out/terra_sea.npz：
water 水的多少（0 到 1，像素是概略图的 3 倍），src 每一点的依据（1 书，2 翻拍版，3 顺着书的边缘外推），tone 书上陆地的明暗。
被矿脉、标签盖住的地方用翻拍版；书没拍到的最外圈，翻拍版有就用它，都没有就顺着最近的海岸外推。用法：r.sh art/c/terra_sea.py"""
import pathlib, numpy as np, cv2
from scipy import ndimage as N
R = pathlib.Path(__file__).resolve().parents[2]; G = lambda a, s: cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s)
b = cv2.imread(str(R / 'references/near/dadi-xunlv/泰拉概略图_对齐到terra-base_3倍.jpg')); h, w = b.shape[:2]
lab = cv2.cvtColor(b, cv2.COLOR_BGR2LAB).astype(np.float32); L, A, B = (G(lab[..., i], 2.3) for i in range(3))
got = cv2.erode((G((b.max(-1) > 40), 6) > .6).astype(np.uint8), np.ones((13, 13), np.uint8)) > 0                       # 书拍到的范围，去掉毛边
vein = cv2.dilate(((A > 146) & (B > 142) & (L < 175)).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; n, lb, st, _ = cv2.connectedComponentsWithStats(vein.astype(np.uint8)); vein = np.isin(lb, 1 + np.flatnonzero(st[1:, 4] > 6000))
label = np.zeros((h, w), bool)                                                                                         # 三块标签、英文和小三角，概略图坐标
for x0, y0, x1, y1 in ((322, 292, 524, 352), (776, 238, 952, 300), (810, 522, 1018, 586)): label[y0 * 3:y1 * 3, x0 * 3:x1 * 3] = True
label[290 * 3:322 * 3, 318 * 3:346 * 3] = label[242 * 3:270 * 3, 926 * 3:952 * 3] = True
t = lambda x, a, c: np.clip((x - a) / (c - a), 0, 1)
book = 1 - t(L, 108, 150); book[(A > 140)] = 0
# 翻拍版原先的判断，只在书看不到的地方用
W = np.load(R / 'out/terra_world_b.npz'); res = float(W['res']); M = np.float32([[res * 3, 0, (float(W['X0']) + .5 * res) * 3], [0, res * 3, (float(W['Y0']) + .5 * res) * 3]]); old = (cv2.warpAffine(W['d'], M, (w, h), borderValue=9) < 0).astype(np.float32); own = cv2.resize((np.load(R / 'out/terra_read.npz')['own'] > 0).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) > 0
seen = got & ~vein & ~label; src = np.where(seen, 1, np.where(got, 2, 3)); water = np.where(seen, book, np.where(got, old, 0))
i = N.distance_transform_edt(~seen, return_distances=False, return_indices=True); far = G(book[i[0], i[1]] * 1., 9); water = np.where(src == 3, far, water)
# 标签底下没有海；矿脉在半岛上，底下是陆地
water[label & got] = 0; water[vein & (np.arange(w)[None] > 640 * 3)] = 0
# 去掉零星小点
q = water > .5; l, k = N.label(q); s = np.bincount(l.ravel()); water[q & (s[l] < 160)] = 0
tone = np.where(seen & (water < .3), L, np.nan); ok = np.isfinite(tone).astype(np.float32); tone = G(np.nan_to_num(tone), 5) / np.maximum(G(ok, 5), 1e-3); Lk = np.where(ok > 0, L, 0); near = np.clip((G(ok, 5) - .05) / .6, 0, 1); mid = G(Lk, 30) / np.maximum(G(ok, 30), 1e-4); wide = G(Lk, 90) / np.maximum(G(ok, 90), 1e-5); m = np.clip((G(ok, 30) - .02) / .2, 0, 1); tone = tone * near + (mid * m + wide * (1 - m)) * (1 - near)          # 字和矿脉底下，用周围的明暗慢慢填
np.savez_compressed(R / 'out/terra_sea.npz', water=water.astype(np.float32), src=src.astype(np.uint8), tone=tone.astype(np.float32), own=own)
o = b.copy(); c, _ = cv2.findContours((water > .5).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); im = np.where((water > .5)[..., None], (110, 60, 20), np.clip(tone, 0, 255)[..., None] * np.ones(3)).astype(np.uint8); im[src == 2] = im[src == 2] * .75 + np.array([0, 60, 0]); cv2.drawContours(o, c, -1, (255, 0, 255), 3)
cv2.imwrite(str(R / 'out/_look/sea.jpg'), cv2.resize(np.vstack([o, im]), None, fx=.42, fy=.42, interpolation=cv2.INTER_AREA)); print('书', (src == 1).mean(), '水', (water > .5).mean())

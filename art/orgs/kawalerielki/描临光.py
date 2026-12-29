"""临光家家徽：《日暮寻路》PV 0:30 的大剪影（提亮九倍）为主，被字条挡住的一条和画外的上下两头用《玛莉娅·临光》PV 1:02 那枚白徽补。输出二值图 _临光.png（1200×1200）"""
import cv2, numpy as np, pathlib
R = pathlib.Path(__file__).resolve().parents[3]; P = R / 'references/orgs/kawalerielki/pv'; H = pathlib.Path(__file__).parent
rd = lambda f: cv2.imdecode(np.fromfile(str(f), np.uint8), 1)
A = rd(P / '日暮寻路_临光家徽_0分30_提亮9倍.jpg')[:840]; B = rd(P / '玛莉娅临光_临光家徽和方徽_1分02_0分30_0分33.png')
g = cv2.GaussianBlur(A.max(2), (0, 0), 1.1).astype(np.float32); a = np.clip((44 - g) / 24, 0, 1)
b = B[:, 280:560].min(2).astype(np.float32); b = np.clip((b - 95) / 130, 0, 1)
S, OX, OY, W = 1., 100, 180, 1200                                    # 画布里 A 放在 (100,180)
canvas = np.zeros((W, W), np.float32); mask = np.zeros((W, W), np.uint8); canvas[OY:OY + 840, OX:OX + 1000] = a
ok = np.zeros((840, 1000), np.uint8); ok[16:345] = 255; ok[446:822] = 255; ok[:, :135] = 0; ok[:, 865:] = 0; mask[OY:OY + 840, OX:OX + 1000] = ok
# 对齐：先按三处特征估，再让程序收紧
src = np.float32([[361 - 280, 160], [499 - 280, 113], [473 - 280, 337]]); dst = np.float32([[143 + OX, 316 + OY], [598 + OX, 160 + OY], [499 + OX, 886 + OY]])
k = 716 / 2 / (473 - 361); M = np.float32([[k, 0, 143 + OX - k * 81], [0, k, 316 + OY - k * 160]])
inv = cv2.invertAffineTransform(M).astype(np.float32); m2 = mask.copy(); m2[:, 640 + OX:] = 0
mb = cv2.warpAffine(m2, inv, (280, 480), flags=cv2.INTER_NEAREST); inv = cv2.invertAffineTransform(M).astype(np.float32); mb = cv2.warpAffine(m2, M, (280, 480), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
cc, inv = cv2.findTransformECC(cv2.GaussianBlur(canvas, (0, 0), 3), b, inv, cv2.MOTION_AFFINE, (3, 300, 1e-7), mb, 3); print('对齐', round(cc, 4), np.round(inv, 4).tolist())
w = cv2.warpAffine(b, inv, (W, W), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP); cx = 499 + OX
right = w[:, ::-1]; sh = int(round(2 * cx - (W - 1))); right = np.roll(right, sh, 1)                    # 左半翻过去补右边看不见的
fill = w.copy(); fill[:, 660 + OX:] = right[:, 660 + OX:]
out = np.where(mask > 0, canvas, fill); out[:, :OX + 130] = 0; out[:, OX + 870:] = 0
u8 = (np.clip(out, 0, 1) * 255).astype(np.uint8); _, t = cv2.threshold(cv2.GaussianBlur(u8, (0, 0), 1.2), 128, 255, 0)
# 两张图接缝处的竖边差一两个像素：四条竖边各拉成一条直线
for x0, x1, y0, y1, v in ((444, 451, 520, 846, 255), (451, 489, 385, 880, 0), (489, 498, 545, 850, 255), (489, 498, 345, 500, 255), (700, 709, 470, 800, 255), (709, 746, 480, 860, 0), (746, 754, 470, 846, 255)): t[y0:y1, x0:x1] = v
n, lab, st, _ = cv2.connectedComponentsWithStats(t); keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 90]); t = (keep * 255).astype(np.uint8)
cv2.imencode('.png', t)[1].tofile(str(H / '_临光.png'))

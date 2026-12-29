"""船舷上那个 BS 的遮罩：官方矢量加磨损。用法：art/r.sh art/near/columbia/bs_mask.py"""
import sys, pathlib, numpy as np, cv2
P = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(P / 'art/orgs/blacksteel')); from logo import mark
k = 4; im = np.zeros((510 * k, 510 * k), np.uint8); cv2.fillPoly(im, [np.round(c * k * 16).astype(np.int32) for c in mark().poly()], 255, cv2.LINE_AA, 4); im = im[int(96.6 * k):int(346 * k), 40 * k:468 * k].astype(np.float32) / 255; h, w = im.shape; r = np.random.default_rng(3)
n = lambda sx, sy: cv2.resize(r.random((max(2, h // sy), max(2, w // sx))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
wear = .40 * n(130, 130) + .28 * n(30, 90) + .20 * n(12, 14) + .12 * n(4, 5); wear = np.clip((wear - .31) * 7, 0, 1); scr = np.ones_like(im)          # 竖着一道道被水冲掉
for _ in range(60): x, y, a, l = r.uniform(0, w), r.uniform(0, h), r.normal(1.45, .35), r.uniform(40, 420); cv2.line(scr, (int(x), int(y)), (int(x + l * np.cos(a)), int(y + l * np.sin(a))), float(r.uniform(.1, .6)), int(r.integers(1, 5)), cv2.LINE_AA)
o = im * (.30 + .70 * wear) * scr; f = pathlib.Path(__file__).parent / 'bs_mask.png'; cv2.imwrite(str(f), (np.clip(o, 0, 1) * 255).astype(np.uint8)); print(o.shape, o[im > .5].mean())

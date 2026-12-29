"""渲好的 hdr → 成品图：泛光、光柱、压成屏幕颜色。不抹笔触（泽地部族那次用户说抹了像“油画和塑料”）。
用法：art/r.sh art/orgs/kawalerielki/arena/finish.py 输入.hdr 输出.png [曝光] [plain 只调色，不加光柱彩纸]"""
import sys
import cv2, numpy as np
src, out = sys.argv[1:3]; EV = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; PLAIN = 'plain' in sys.argv
a = np.nan_to_num(cv2.imread(src, cv2.IMREAD_UNCHANGED)[..., :3][..., ::-1].astype(np.float32)); h, w = a.shape[:2]; k = w / 1440 if not PLAIN else 1; G = lambda q, s: cv2.GaussianBlur(q, (0, 0), s * k)
def wide(q, s):                                                         # 大半径的糊先缩小再做，快
    n = max(1, int(s * k / 6)); r = cv2.resize(q, (max(1, w // n), max(1, h // n)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(r, (0, 0), s * k / n), (w, h), interpolation=cv2.INTER_LINEAR)
a *= EV; hot = np.minimum(np.maximum(a - .72, 0), 9.)
bloom = G(hot, 2.2) * .22 + wide(hot, 9) * .16 + wide(hot, 34) * .10 + wide(hot, 110) * .055
streak = cv2.GaussianBlur(np.minimum(np.maximum(a - 7, 0), 12), (0, 0), sigmaX=46 * k, sigmaY=.9 * k) * np.array([.55, .85, 1.], np.float32) * .10       # 灯头横着拉一道，照 23_G01
a = a + bloom + streak
if not PLAIN:
    yy, xx = np.mgrid[:h, :w].astype(np.float32); r = np.random.default_rng(3); smoke = np.zeros((h, w), np.float32)
    for o in range(5): c = 260 * k / 2 ** o; g = r.uniform(-1, 1, (int(h / c) + 4, int(w / c / 1.7) + 4)).astype(np.float32); smoke += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * .55 ** o
    smoke = np.clip(1 + .42 * smoke, .25, 1.9)
    def beam(p0, p1, r0, r1, c, o):
        global a
        p0, p1 = np.array(p0, float) * k, np.array(p1, float) * k; d = p1 - p0; L = np.hypot(*d); d /= L; X, Y = xx - p0[0], yy - p0[1]; t = (X * d[0] + Y * d[1]) / L; q = np.abs(-X * d[1] + Y * d[0]) / ((r0 + (r1 - r0) * np.clip(t, 0, 1)) * k); v = np.exp(-(q * 1.22) ** 2.4) * np.clip(t * 16, 0, 1) * np.clip((1.06 - t) * 4, 0, 1) * (.18 + .82 * (1 - np.clip(t, 0, 1)) ** 1.5) * smoke; a = a + v[..., None] * np.array(c, np.float32) * o
    W_, R_, B_ = (1, .96, .90), (1, .20, .16), (.16, .52, 1)
    for p0, p1, r1, c, o in [((336, 147), (560, 690), 64, W_, .15), ((1104, 147), (880, 690), 64, W_, .15), ((553, 141), (660, 760), 84, W_, .07), ((887, 141), (780, 760), 84, W_, .07), ((154, 92), (400, 640), 52, R_, .34), ((1286, 92), (1040, 640), 52, B_, .34), ((336, 147), (230, 640), 44, R_, .22), ((1104, 147), (1210, 640), 44, B_, .22), ((154, 92), (520, 560), 34, R_, .16), ((1286, 92), (920, 560), 34, B_, .16)]: beam(p0, p1, 5, r1, c, o)
# 压成屏幕颜色：每个通道一条肩膀软的曲线，再按亮度找回一部分颜色，红蓝不会洗成粉的
f = lambda x: np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)
x = a * .72; L = (x @ np.array([.2126, .7152, .0722], np.float32))[..., None]; y1 = f(x); y2 = np.clip(x * f(L) / np.maximum(L, 1e-5), 0, 1); y = y1 * .62 + y2 * .38; y = np.where(y <= .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-6) ** (1 / 2.4) - .055)
m = (y @ np.array([.30, .59, .11], np.float32))[..., None]; t = np.clip(m, 0, 1); k_ = (t + .042 * np.sin(2 * np.pi * (t - .02)) * -1 * np.clip(t * 6, 0, 1)) / np.maximum(t, 1e-3); y = y * np.clip(k_, .55, 1.25)          # 暗部压实、亮部提一点，去掉雾带来的灰
m = (y @ np.array([.30, .59, .11], np.float32))[..., None]; y = m + (y - m) * 1.05; y = y + np.array([.004, .008, .016], np.float32) * np.clip(1 - m / .25, 0, 1)
if not PLAIN:
    yy, xx = np.mgrid[:h, :w].astype(np.float32); y *= (1 - .26 * np.clip(np.hypot((xx / w - .5) / .74, (yy / h - .45) / .80) - .58, 0, 1))[..., None]; y += np.random.default_rng(1).normal(0, .0065, (h, w, 1)).astype(np.float32)
cv2.imwrite(out, (np.clip(y, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)); print(out, w, h, '亮度中位', float(np.median(m)))

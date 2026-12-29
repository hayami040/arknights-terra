"""维多利亚的地貌坐标和田块花纹：terrain.py（挖河、种树篱）和 paint.py（上色）共用一份，免得两边对不上。坐标都是概略图像素"""
import numpy as np
from overlay import fbm, seg_dist
from thick import ramp

# 西河：源头在西边的山里，顺山脚往南，在卡拉顿旁边流进窄海湾。印刷版地图上有；比卡里的走向往东让了两三格，好走在谷底
WEST = [(547.6, 446.5, .20), (550.2, 450, .30), (553.2, 453.6, .36), (554.6, 457.5, .42), (553.2, 462, .46), (550.8, 466.5, .46), (550.6, 471, .50), (551.9, 475.0, .75), (552.7, 478.6, 1.15), (553.0, 482.6, 1.45)]          # 最后一段放宽成小河口，卡拉顿的码头才靠着水
WEST2 = [(560.5, 450.6, .16), (557.6, 453, .22), (555.6, 455.6, .28), (554.6, 457.5, .32)]
# 东河：台地南沿的小湖 → 谷地 → 海湾尽头
EAST = [(616.2, 424.6, .34), (614.8, 429, .38), (615.4, 434, .42), (613.6, 440, .44), (612.4, 446, .46), (609.6, 451, .48), (606.6, 456, .50), (604.4, 461, .44), (602.0, 465.8, .40), (599.6, 471.5, .50)]
def meander(P, seed, amp=.55, n=44):
    """把几个转折点连成一条弯弯曲曲的河：先走圆滑曲线，再左右摆一点，两头不摆。宽窄也抖一抖"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; s = np.linspace(0, L[-1], n); i = np.clip(np.searchsorted(L, s, 'right') - 1, 0, len(P) - 2); t = ((s - L[i]) / (L[i + 1] - L[i]))[:, None]; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    R = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3); r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 3); w = (np.sin(s / 3.1 * 2 + ph[0]) * .6 + np.sin(s / 1.55 * 2 + ph[1]) * .3 + np.sin(s / 5.2 * 2 + ph[2]) * .5) * amp * np.clip(np.minimum(s, L[-1] - s) / 2.5, 0, 1); T = np.gradient(R[:, :2], axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; R[:, 0] -= T[:, 1] * w; R[:, 1] += T[:, 0] * w; R[:, 2] *= 1 + .28 * np.sin(s * 1.9 + ph[1]) + .15 * np.sin(s * 4.3 + ph[2]); return [tuple(q) for q in R]


WEST, WEST2, EAST = meander(WEST, 5), meander(WEST2, 6, .3, 16), meander(EAST, 8, .75, 52)
LAKE = [(612.9, 422.3), (613.5, 421.3), (614.9, 421.2), (616.2, 420.3), (617.9, 420.2), (619.3, 421.0), (619.2, 422.0), (617.9, 422.7), (617.3, 423.7), (616.5, 424.9), (615.6, 424.8), (615.0, 423.7), (613.8, 423.5)]
XY = lambda P: [q[:2] for q in P]
# 浅水洼：中心、半宽、半高、歪多少
POOLS = [(566.4, 466.6, 2.3, .72, .2), (562.4, 465.2, 1.5, .5, -.3), (569.6, 464.4, 1.3, .42, .1), (569.4, 488.6, 1.5, .55, .2), (564.2, 489.0, 1.7, .55, -.2), (581.6, 482.8, 1.5, .55, .3), (583.6, 486.4, 1.9, .62, .1), (580.6, 489.6, 1.5, .5, -.2), (617.6, 486.4, 1.7, .5, .2), (613.6, 489.6, 1.2, .42, -.1), (642.2, 476.8, 1.5, .48, .2)]


def pools(x, y):
    """水洼的水面（0～1）和它周围的湿地（0～1）"""
    w = np.zeros_like(x); m = np.zeros_like(x); n = fbm(x, y, .9, 501, 4); n2 = fbm(x, y, .35, 502, 3)
    for cx, cy, a, b, t in POOLS: u, v = x - cx, y - cy; r = np.hypot((u + v * t) / a, (v - u * t * .5) / b) + n * .20 + n2 * .22; w = np.maximum(w, 1 - ramp(r, .82, 1.0)); m = np.maximum(m, np.exp(-(np.hypot(u / (a + 2.2), v / (b + 1.7))) ** 2))
    return w, m


def _h(a, b, s): return np.mod(np.abs(np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453), 1.0)


def fields(x, y, big_=1.0):
    """英国乡下那种歪歪扭扭的田块。返回：每块的随机数、另一个随机数、离田边多远（地图单位）、这条边有没有树篱（0/1）、犁沟的相位"""
    a = -.20; wx = x + fbm(x, y, .055, 511, 3) * 1.7; wy = y + fbm(x, y, .06, 512, 3) * 1.5; u = wx * np.cos(a) + wy * np.sin(a); v = -wx * np.sin(a) + wy * np.cos(a)
    hv = 3.7 * big_; j = np.floor(v / hv); w = (4.4 + 2.6 * _h(j, 3., 1.)) * big_; o = _h(j, 7., 2.) * 9; i = np.floor((u + o) / w); fu, fv = (u + o) - i * w, v - j * hv; big = _h(np.floor(i / 2), j, 9.) < .28; i2 = np.where(big, np.floor(i / 2) + 4000, i); fu2 = np.where(big, (u + o) - np.floor(i / 2) * 2 * w, fu); w2 = np.where(big, 2 * w, w)
    e = np.stack([fu2, w2 - fu2, fv, hv - fv]); q = e.argmin(0); d = e.min(0); key = np.where(q == 0, _h(i2, j, 21.), np.where(q == 1, _h(np.where(big, np.floor(i / 2) + 1, i + 1), j, 21.5), np.where(q == 2, _h(j, np.floor(u / 5.), 23.), _h(j + 1, np.floor(u / 5.), 23.)))); r = _h(i2, j, 31.); r2 = _h(i2, j, 37.); th = (r2 - .5) * .5 + (r2 > .55) * 1.571; return r, r2, d, (key > .30) * 1., (u * np.sin(th) + v * np.cos(th))


def farmland(x, y):
    """哪里是方块田：谷地最平的一片，和小丘郡一带。塔拉没有"""
    n = fbm(x, y, .06, 521, 4) * 3.0; A = ramp(x + n, 556, 562) * (1 - ramp(x + n, 607, 614)) * ramp(y + n, 420, 427) * (1 - ramp(y + n * .8, 461, 467)); B = ramp(x + n, 613, 618) * (1 - ramp(x + n, 646, 654)) * ramp(y + n, 440, 446) * (1 - ramp(y + n, 463, 468)); C = ramp(x + n, 568, 574) * (1 - ramp(x + n, 580, 585)) * ramp(y + n, 462, 465) * (1 - ramp(y + n, 474, 479)); return np.clip(A + B + C, 0, 1)


def upland(x, y):
    """台地上的牧场：比谷地的田大、稀，一片有一片没有"""
    n = fbm(x, y, .06, 522, 4) * 3.0; return ramp(x + n, 572, 580) * (1 - ramp(x + n, 636, 644)) * ramp(y + n, 397, 402) * (1 - ramp(y + n, 418, 424)) * ramp(fbm(x, y, .045, 523, 3), -.35, .15)


TARA = lambda x, y: ramp(x + fbm(x, y, .05, 531, 3) * 3, 604, 612) * ramp(y + fbm(x, y, .05, 532, 3) * 2.4, 462, 470)


def blackwood(x, y, c, r):
    """黑林：绕着纳斯尔纱一圈，西边和东南给两个人让开。c 是城的中心，r 是城的半径"""
    u, v = x - c[0], (y - c[1]) * 1.06; q = np.hypot(u, v) + fbm(x, y, .12, 541, 4) * 1.3; o = 3.9 + 2.0 * np.sin(np.arctan2(v, u) * 2 - .6) + fbm(x, y, .10, 542, 3) * 1.5; return ramp(q, r + .4, r + 1.4) * (1 - ramp(q, r + o, r + o + 1.4)) * ramp(fbm(x, y, .17, 543, 4), -1.05, -.5)

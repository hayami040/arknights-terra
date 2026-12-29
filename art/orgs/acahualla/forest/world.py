"""阿卡胡拉俯瞰：镜头、地方、水和崖的形状。单位米；镜头在 (0,0,CAM) 正对 +Y，Z 朝上，水面 z=0。照 references/near/sargon/Avg_bg_bg_aerialview.png 的骨架。
地形脚本（land.py）和合成脚本（comp.py）都从这里取，改一处两边都跟着变。"""
import sys, numpy as np
# 两种窗口各一个镜头：设计稿宽高、焦距（像素）、镜头离水面多高、地平线、正前方落在哪；over 是四周多画一圈以后的框，窗口再扁再方都在这个框里取。命令里写 --view tall 就用竖窗的
VIEWS = {'wide': dict(W=1440, H=900, F=1247.0765814, CAM=105., HOR=250., CX=720., over=(-160, -130, 1760, 1160)), 'tall': dict(W=820, H=1180, F=776., CAM=262., HOR=232., CX=391., over=(-70, -60, 960, 1300))}
VIEW = sys.argv[sys.argv.index('--view') + 1] if '--view' in sys.argv else 'wide'
W, H, F, CAM, HOR, CX, OVER = (VIEWS[VIEW][k] for k in ('W', 'H', 'F', 'CAM', 'HOR', 'CX', 'over')); WIDE_ = VIEWS['wide']
def px(x, y, z=0.): return CX + F * x / y, HOR + F * (CAM - z) / y
def at(X, Y, z=0.):
    """设计稿上的一点落在高 z 的平面上哪里"""
    d = F * (CAM - z) / (Y - HOR); return (X - CX) * d / F, d

# ── 噪声 ───────────────────────────────────────────
_T = {}
def _tab(s, n=256):
    if s not in _T: _T[s] = np.random.default_rng(1000 + s).random((n, n), np.float32)
    return _T[s]
def vn(x, y, s=0):
    """二维值噪声 0..1"""
    T = _tab(s); x, y = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(y, np.float32)); i, j = np.floor(x), np.floor(y); u, v = x - i, y - j; i, j = i.astype(np.int32) & 255, j.astype(np.int32) & 255; I, J = (i + 1) & 255, (j + 1) & 255
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (T[i, j] * (1 - u) + T[I, j] * u) * (1 - v) + (T[i, J] * (1 - u) + T[I, J] * u) * v
def fb(x, y, s=0, o=4):
    a, t, r = .5, 0., 0.
    for k in range(o): r = r + a * vn(x, y, s + k); t += a; a *= .5; x, y = x * 2.03 + 11.3, y * 2.03 + 5.7
    return r / t
def vn3(x, y, z, s=0):
    """三维值噪声：两层二维的按 z 混"""
    k = np.floor(z); w = z - k; w = w * w * (3 - 2 * w); k = k.astype(np.int32); a = vn(x + k * 17.13, y + k * 9.71, s); b = vn(x + (k + 1) * 17.13, y + (k + 1) * 9.71, s); return a * (1 - w) + b * w
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def poly(x, y, P):
    """到折线多边形边的距离，里面是负的"""
    P = np.asarray(P, np.float32); d = np.full(np.shape(x), 1e9, np.float32); inside = np.zeros(np.shape(x), bool)
    for (a, b), (c, e) in zip(P, np.roll(P, -1, 0)):
        vx, vy = c - a, e - b; t = np.clip(((x - a) * vx + (y - b) * vy) / (vx * vx + vy * vy), 0, 1); d = np.minimum(d, np.hypot(x - a - vx * t, y - b - vy * t)); q = (b > y) != (e > y); inside ^= q & (x < (c - a) * (y - b) / np.where(e == b, 1e-9, e - b) + a)
    return np.where(inside, -d, d)
def spl(P, n=8):
    P = np.asarray(P, float); m = len(P); o = []
    for i in range(m):
        a, b, c, d = (P[(i + k) % m] for k in (-1, 0, 1, 2))
        for k in range(n): t = k / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def ell(x, y, cx, cy, a, b, rot=0.): c, s = np.cos(rot), np.sin(rot); u, v = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c; return (np.hypot(u / a, v / b) - 1) * min(a, b)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)

# ── 峡谷：里面是负的。从镜头脚底下往前，尽头是马蹄形的瀑布口 ──────
GORGE = spl([(-20, 60), (-24, 150), (-34, 205), (-26, 248), (-44, 288), (-54, 322), (-44, 350), (-16, 366), (6, 356), (18, 372), (44, 388), (72, 374), (88, 344), (80, 312), (62, 286), (64, 250), (50, 212), (40, 160), (36, 60)], 8)
FLOOR = -128.
def gorge(x, y): return poly(x, y, GORGE) + 7. * (fb(x / 26, y / 26, 3) - .5) * 2

# ── 水：里面是负的 ─────────────────────────────────────
LAKE = spl([(-60, 330), (-120, 372), (-205, 400), (-262, 455), (-250, 520), (-150, 548), (-60, 520), (-20, 556), (-60, 640), (-170, 690), (-260, 800), (-120, 905), (90, 880), (240, 800), (330, 700), (296, 612), (176, 584), (150, 512), (138, 440), (96, 372), (74, 330), (10, 300)], 6)
ISLE = [spl([(-34, 470), (-20, 440), (30, 428), (80, 438), (112, 470), (118, 516), (90, 560), (36, 586), (-20, 560)], 6), spl([(-128, 470), (-84, 452), (-60, 474), (-92, 500), (-140, 498)], 6), spl([(-4, 352), (4, 346), (14, 356), (12, 374), (2, 384), (-8, 372)], 6)]      # 湖里的岛：杜林人的聚落；一座小岛；瀑布口上的石头
LAGOON = spl([(-172, 292), (-140, 274), (-100, 278), (-78, 300), (-84, 330), (-116, 346), (-156, 340)], 6)
FAR = [(-560, 1700, 560, 440, .06), (520, 1800, 640, 500, -.05), (60, 2700, 1500, 520, .02), (-1700, 2500, 700, 460, .08), (1750, 2500, 760, 460, -.08), (300, 4300, 3200, 760, 0), (-2600, 4300, 1700, 700, 0)]       # 远处的几片湖：x、y、半宽、半深、斜多少
SEAT = {                                    # 五拨人各在哪（世界坐标的中心）和清出来的空地多大
    'durin': (40, 474, 74, 60), 'gwill': (-222, 612, 74, 52), 'flint': (-110, 1040, 60, 44), 'senran': (194, 446, 52, 46), 'inam': (-112, 304, 52, 42)}
MOUND = {'senran': (196, 458, 62, 52, 18), 'gwill': (-222, 626, 92, 62, 30), 'flint': (-112, 1056, 100, 66, 30)}      # 垫高的台地：中心、半宽、半深、多高，好让前面的树挡不住
CREEK = [(-98, 290), (-84, 266), (-68, 252), (-52, 242), (-12, 238)]
def water(x, y):
    a = poly(x, y, LAKE)
    for P in ISLE: a = np.maximum(a, -poly(x, y, P))
    a = smin(a, poly(x, y, LAGOON), 6)
    a = np.where(np.abs(a) < 60, a + 11 * (fb(x / 34, y / 34, 21) - .5) * 2, a)
    q = np.full(np.shape(x), 1e9, np.float32)                                    # 潟湖流进峡谷的一条小溪
    for (ax, ay), (bx, by) in zip(CREEK, CREEK[1:]): vx, vy = bx - ax, by - ay; t = np.clip(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy), 0, 1); q = np.minimum(q, np.hypot(x - ax - vx * t, y - ay - vy * t))
    a = np.minimum(a, q - 5.2 - 2 * (fb(x / 12, y / 12, 25) - .5))
    r = np.abs(y - 292 - 9 * np.sin(x / 21.) - (x - 75) * .10) - 9.; a = np.minimum(a, np.maximum(r, np.maximum(62 - x, x - 420)))          # 右边高地上的一条河
    for q in FAR: a = np.where(y > 1000, np.minimum(a, ell(x, y, *q) + 150 * (fb(x / 230, y / 190, 40, 5) - .5)), a)
    return a
def clear(x, y):
    """空地：里面是负的"""
    d = np.full(np.shape(x), 1e9)
    for k, (cx, cy, a, b) in SEAT.items(): d = np.minimum(d, ell(x, y, cx, cy, a, b) + 9 * (fb(x / 18, y / 18, 60) - .5) * 2)
    return d
# ── 石柱：x、y、半径、多高 ──────────────────────────────────
TOWER = [(-132, 1090, 34, 168), (-88, 1130, 20, 104), (-168, 1120, 24, 120),              # 燧石
         (-300, 672, 25, 96), (-268, 706, 16, 62), (-336, 684, 18, 68),                     # 嘉维尔意志
         (-150, 372, 15, 60), (-176, 360, 11, 40),                                             # 依娜姆商会
         (252, 506, 20, 80), (284, 498, 13, 54), (206, 560, 12, 46),                       # 森蚺
         (420, 900, 34, 96), (468, 940, 22, 64), (-560, 1500, 48, 150)]
# 弯角石峰：底在哪、多高、往哪边弯（+1 往右）
HORN = [(128, 2700, 330, 1), (668, 2820, 350, -1), (-1250, 3000, 190, 1), (1650, 2900, 170, -1)]
def land(x, y, w=None, g=None):
    """地面多高（没有崖）"""
    w = water(x, y) if w is None else w; h = 3.4 * st(0, 16, w) + 9 * fb(x / 90, y / 90, 30) * st(8, 60, w) + 22 * st(.45, .85, fb(x / 260, y / 260, 34)) * st(20, 90, w); h = h * (.45 + .55 * st(200, 420, y)); h = np.where((np.abs(x - 40) < 100) & (y > 415) & (y < 600), np.minimum(h, 4.5), h); h = np.where(w < 0, np.maximum(-7., w * .55), h)
    c = clear(x, y); h = np.where(w > 0, h * (.25 + .75 * st(-6, 14, c)) + 1.2 * st(14, -6, c) * st(0, 6, w), h)
    for a, b, p, q, t in MOUND.values(): h = np.where(w > 0, h + t * st(12, -10, ell(x, y, a, b, p, q) + 14 * (fb(x / 22, y / 22, 64) - .5)) * st(0, 14, w), h)
    return h

# ── 旗：横窗设计稿上的中心和顶、宽高，离镜头多远（flag_at 换成世界坐标） ─────────────────────
FLAG = {'flint': (572, 196, 48, 116, 1036), 'gwill': (166, 296, 42, 94, 632), 'inam': (226, 452, 48, 112, 344), 'senran': (1338, 296, 56, 130, 470), 'durin': (727, 616, 56, 134, 341)}
def flag_at(k):
    """旗顶边正中在哪、宽、高，米"""
    cx, top, w, h, d = FLAG[k]; q = d / WIDE_['F']; return (cx - 720) * q, d, WIDE_['CAM'] - (top - WIDE_['HOR']) * q, w * q, h * q

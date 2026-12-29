"""雪面有多高：整页雪地（field）、压下去的圆印（stamp）、滚出去的雪块（clods）。长度单位都是页面的 u，y 向下，高度向上。
snow.py（Blender 渲染）和 snow_look.py（快速看光影）都从这里取。家徽印模先跑 snow_crests.py。"""
import pathlib, numpy as np
from scipy import ndimage as N
ROOT = pathlib.Path(__file__).resolve().parents[3]; OUT = ROOT / 'out/orgs/council/snow'
PAGE = {'wide': dict(size=(2160, 1300), at=(270, 250), d=380), 'tall': dict(size=(1332, 1860), at=(150, 150), d=210)}
KEYS = ['pailrloche', 'silverash', 'browntail', 'temple', 'karlan']; SPREAD = 2.1                    # 局部图是家徽直径的几倍
def rect(mode): p = PAGE[mode]; s = p['d'] * SPREAD; return [p['at'][0] - s / 2, p['at'][1] - s / 2, s, s]
ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# ---------- 噪声 ----------
P = np.random.default_rng(12).permutation(4096); G2 = np.stack([np.cos(np.arange(64) / 64 * 2 * np.pi), np.sin(np.arange(64) / 64 * 2 * np.pi)], -1).astype(np.float32)
def perlin(x, y, seed=0):
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); u, v = (x - i).astype(np.float32), (y - j).astype(np.float32); f = lambda t: t * t * t * (t * (t * 6 - 15) + 10); h = lambda a, b: G2[P[(P[(a + seed * 17) & 4095] + b) & 4095] & 63]
    g = lambda a, b: (lambda q: q[..., 0] * (u - a) + q[..., 1] * (v - b))(h(i + a, j + b)); U, V = f(u), f(v); return ((g(0, 0) * (1 - U) + g(1, 0) * U) * (1 - V) + (g(0, 1) * (1 - U) + g(1, 1) * U) * V) * 1.5
def fbm(x, y, oct=4, seed=0, gain=.5):
    s, a, t = 0., 1., 0.
    for k in range(oct): s = s + a * perlin(x * 2 ** k + 13.7 * k, y * 2 ** k - 7.1 * k, seed + k); t += a; a *= gain
    return s / t
def turn(x, y, deg): c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); return x * c + y * s, -x * s + y * c

# ---------- 整页雪地 ----------
def crest_line(x, y, pts, high, rise, fall, sharp=5.):
    """一道雪脊：迎风一面缓，背风一面陡，脊上几乎是一条线。pts 是 (x, y, 高几成)"""
    from scipy.interpolate import PchipInterpolator as C
    q = np.array(pts, float); xs = np.clip(x, q[0, 0], q[-1, 0]); f, a = C(q[:, 0], q[:, 1]), C(q[:, 0], q[:, 2]); wave = 9 * perlin(x / 130, y * 0 + .3, 31) + 3.5 * perlin(x / 38, y * 0 + 2.3, 32)
    s = (y - f(xs) - wave) / np.sqrt(1 + f.derivative()(xs) ** 2); s = s + 5 * fbm(x / 60, y / 60, 3, 33); top = np.sqrt(s * s + sharp ** 2) - sharp; return high * np.clip(a(xs), 0, None) * np.exp(-top / np.where(s < 0, rise, fall))
def field(x, y, mode):
    W, H = PAGE[mode]['size']; x, y = np.asarray(x, np.float32), np.asarray(y, np.float32)
    if mode == 'wide':
        rough = np.clip(ramp(y, 640, 980) + ramp(x, 1330, 1620) * .9 + ramp(y, 110, -20) * .35 + ramp(x, 330, 180) * ramp(y, 560, 760) * .3, 0, 1)
        h = crest_line(x, y, [(-300, 900, .2), (60, 838, .75), (330, 812, 1), (640, 884, .85), (980, 918, .9), (1330, 893, .95), (1460, 832, 1.05), (1610, 725, 1.15), (1840, 590, 1.1), (2300, 470, .9)], 41, 260, 62)
        h = h + crest_line(x, y, [(200, 1250, .1), (640, 1120, .9), (1080, 1085, 1), (1560, 1010, 1), (2300, 830, 1)], 40, 170, 60) + crest_line(x, y, [(1350, 60, 0), (1500, 150, .5), (1800, 235, .9), (2300, 215, 1)], 34, 170, 58)
        h = h + crest_line(x, y, [(560, 330, 0), (760, 420, .5), (1060, 470, .8), (1330, 440, .7), (1600, 340, .3), (1800, 260, 0)], 25, 210, 74, 9) + crest_line(x, y, [(520, 150, 0), (700, 205, .5), (960, 190, .9), (1240, 120, 1), (1440, 40, .8), (1700, -40, .5)], 19, 170, 66, 8) + crest_line(x, y, [(420, 640, 0), (620, 700, .6), (900, 690, 1), (1180, 640, .9), (1400, 560, .4), (1500, 520, 0)], 20, 180, 70, 9)          # 单子底下只有一道很缓的
    else:
        rough = np.clip(ramp(y, 1010, 1320) + ramp(x, 780, 960) * .8 + ramp(y, 60, -40) * .3, 0, 1)
        h = crest_line(x, y, [(-300, 1190, .3), (80, 1120, .8), (330, 1085, 1), (620, 1120, 1), (900, 1060, 1), (1332, 900, 1)], 42, 230, 60) + crest_line(x, y, [(-300, 1420, .4), (200, 1395, 1), (640, 1330, .9), (1332, 1290, 1)], 44, 190, 60)
        h = h + crest_line(x, y, [(-300, 1610, .8), (300, 1650, 1), (760, 1580, 1), (1332, 1600, .9)], 40, 170, 60) + crest_line(x, y, [(60, 560, 0), (260, 640, .6), (520, 660, .8), (820, 590, .7), (1332, 420, .9)], 24, 190, 72, 9) + crest_line(x, y, [(420, 300, 0), (620, 330, .7), (900, 280, 1), (1332, 130, 1)], 20, 170, 66, 8) + crest_line(x, y, [(-200, 860, .8), (200, 880, 1), (520, 850, .9), (800, 800, .6), (1332, 720, .8)], 22, 190, 70, 9)
    h = h + fbm(x / 420, y / 330, 3, 1) * (8 + 13 * rough)                                                       # 大的起伏
    a, b = turn(x, y, -11); w = fbm(x / 150, y / 110, 3, 5); a, b = a + 34 * w, b + 26 * w                             # 风从右往左吹，雪纹顺着风，微微斜
    ridge = 1 - np.abs(fbm(a / 185, b / 37, 3, 9)) * 2.6; ridge = np.clip(ridge, 0, 1) ** 2.2; patch = ramp(fbm(x / 260, y / 170, 2, 21), -.10, .30); h = h + ridge * (1.5 + 2.9 * rough) * (.25 + .75 * patch)       # 顺风的雪棱
    rip = np.sin((a * .30 + b * .16) + 5.5 * fbm(a / 60, b / 34, 2, 14)); calm = ramp(fbm(x / 200, y / 120, 2, 25), -.05, .35); h = h + rip * calm * (.08 + .16 * rough)                                # 细波纹
    return (h + fbm(x / 24, y / 17, 3, 41) * (.55 + .7 * rough)).astype(np.float32)

# ---------- 圆印 ----------
DEEP, R = 27., .975                                    # 坑深（按直径 380 算），坑的半径（家徽半径的几成）
FIT = dict(pailrloche=.90, silverash=.90, browntail=.90, temple=.93, karlan=.915); FAT = dict(pailrloche=1.2, silverash=0., browntail=.8, temple=1.8, karlan=1.2)
SQUIRREL = dict(slim=1.0, gap=7.0, reach=19., tooth=.55, rim=1.2, eye=6.6, chip=.5, crumbs=.18)
def squirrel(on, xx, yy, r, u):
    """松鼠：身子尾巴、圆边、尖齿分开调粗细，轮廓不动。slim 整体往里收多少，gap 身子和尾巴之间那道缝两边各再让开多少，tooth 尖齿留几成长，rim 圆边加粗，eye 眼睛半径（都是 u）"""
    q = SQUIRREL; o = 190 * FIT['browntail']; edge = .950 * o * .99; far = lambda m: (N.distance_transform_edt(~m) - N.distance_transform_edt(m)) * u
    on = far(far(on) < 1.2) < -1.2                          # 圆边和尾巴之间有一条描图留下的细缝，先合上
    core = far(far(on) < -7.5) - 7.5                                                     # 先往里收 7.5 再放回来：尖齿没了，尾巴和身子还在
    body = on & ((r < .79 * o) | (core < 0)); teeth = on & ~body & (r < .99 * o); n = on.shape[0]; k = (edge - (edge - r) / q['tooth']) / np.maximum(r, 1e-3)      # 尖齿往圆边那头压短
    teeth = N.map_coordinates(teeth.astype(np.float32), [(yy * k + 190) / u - .5, (xx * k + 190) / u - .5], order=1) > .5; ring = np.abs(r - .965 * o) - .028 * o - q['rim']
    a, b = np.array([(400, 415), (690, 660)], float) * .342 - 171; v = b - a; s = np.clip(((xx - a[0]) * v[0] + (yy - a[1]) * v[1]) / (v @ v), 0, 1); near = np.hypot(xx - a[0] - s * v[0], yy - a[1] - s * v[1]); wide = q['gap'] * np.exp(-(near / q['reach']) ** 2) * (.45 + .55 * ramp(s, 0, .35))
    d = np.maximum(far(body) + (q['slim'] + wide) * ramp(r, .95 * o, .86 * o), q['eye'] - np.hypot(xx + 56, yy - 11)); return np.minimum(np.minimum(d, ring), far(teeth & (r > edge * .86))).astype(np.float32)
def design(key, n=2400):
    """家徽的笔画离边多远（u，外面是正的），图边长 = 家徽外接直径 380u"""
    import cv2
    m = np.load(OUT / 'crests.npz')[key]; k = FIT[key]; s = int(n * k); q = np.zeros((n, n), np.uint8); o = (n - s) // 2; q[o:o + s, o:o + s] = cv2.resize(m, (s, s), interpolation=cv2.INTER_AREA); u = 380 / n; yy, xx = (np.mgrid[0:n, 0:n] + .5) * u - 190; r = np.hypot(xx, yy); on = q > 127
    if key == 'karlan': on &= r < .965 * 190 * k                                                             # 最外那圈细线立不住，圆边只留宽的一道
    d = (N.distance_transform_edt(~on) - N.distance_transform_edt(on)) * u
    if key == 'karlan': d = np.minimum(d, np.abs(r - 190 * k * .925) - 7.)
    if key == 'silverash': cx, cy = 0, 22.; rr = np.hypot(xx, yy - 23 * k); d = d - 2.6 * ramp(rr, 42, 95) - .5
    if key == 'browntail': return squirrel(on, xx, yy, r, u)
    return (d - FAT[key]).astype(np.float32)
def heap(px, py, out, seed):
    """坑外的碎雪：大小几档的雪团挤成一片，往外越来越稀、越来越矮"""
    s = 0.
    for size, tall, reach in ((30, 12., 15), (17, 8., 23), (9.5, 4.6, 30), (5.2, 2.4, 36)):
        x, y = px / size + .35 * fbm(px / size * 1.7, py / size * 1.7, 2, seed + 60), py / size + .35 * fbm(px / size * 1.7 + 4, py / size * 1.7, 2, seed + 61); i, j = np.floor(x), np.floor(y); best = np.zeros(np.shape(x), np.float32)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                k = P[(P[(i + a + size * 40).astype(np.int64) & 4095] + (j + b).astype(np.int64)) & 4095] / 4096.; k2, k3 = (k * 37.7) % 1, (k * 91.3) % 1; d = np.hypot(x - i - a - .2 - .6 * k2, y - j - b - .2 - .6 * k3); r = .40 + .34 * ((k * 13.1) % 1); here = ((k * 57.9) % 1) < np.exp(-np.clip(out - 4, 0, None) / reach) * .95
                best = np.maximum(best, np.where(here, np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) * r * 1.6, 0))
        s = np.maximum(s, best * tall) + .25 * best * tall
    return s
def stamp(px, py, key, seed=3):
    """px、py 从家徽中心量起，按直径 380 算。返回 (加上去的高低, 这里是坑底几成)"""
    d0 = design(key); n = d0.shape[0]; r = np.hypot(px, py)
    chip = 3.0 * fbm(px / 17, py / 17, 3, seed + 3) + 2.5 * fbm(px / 6.5, py / 6.5, 3, seed + 7) + 1.1 * fbm(px / 2.8, py / 2.8, 2, seed + 9) + 8.5 * np.clip(fbm(px / 26, py / 26, 2, seed + 11) - .30, 0, 1) * 2                         # 边缘的缺口
    if key == 'browntail': chip = chip * SQUIRREL['chip']                                   # 缺口小一点，别啃掉耳朵和爪子
    qx, qy = px + 2.2 * fbm(px / 20, py / 20, 2, seed + 20), py + 2.2 * fbm(px / 20 + 9, py / 20, 2, seed + 21); at = [(qy + 190) / 380 * n - .5, (qx + 190) / 380 * n - .5]
    d = N.map_coordinates(d0, at, order=1, mode='nearest') + np.maximum(0, np.maximum(np.abs(px), np.abs(py)) - 189) + chip; edge = r - R * 190 + 1.7 * fbm(px / 12, py / 12, 3, seed + 30) + 3.0 * fbm(px / 50, py / 50, 2, seed + 31)
    hole = np.minimum(d, -edge)                                                             # 正的是坑里，离最近的壁多远
    wall = ramp(hole, -1.6, 4.2); lump = fbm(px / 9, py / 9, 4, seed + 40); big = fbm(px / 34, py / 34, 3, seed + 41)
    talus = np.exp(-np.clip(hole - 2, 0, None) / 6.5) * np.clip(.35 + 1.5 * fbm(px / 13, py / 13, 3, seed + 44), 0, 1.6) * 7.5                       # 壁脚下塌下来的
    floor = -DEEP + 2.2 * big + 1.5 * lump + talus; inside = np.clip(-hole, 0, 40); standing = ramp(edge, 2, -2)
    top = -3.4 * np.exp(-inside / 2.0) - 1.2 * standing + standing * (1.5 * lump + 1.8 * big + .9 * fbm(px / 3.6, py / 3.6, 2, seed + 42))                                      # 立着的雪柱：肩是圆的，顶上也压皱了
    out = np.clip(edge, 0, None); ring = ramp(edge, -3, 2)
    rim = ring * (np.exp(-((out - 9) / 10) ** 2) * (7.5 + 9 * fbm(px / 30, py / 30, 3, seed + 50) + 2.5 * lump) + np.exp(-out / 42) * 2.4 + heap(px, py, out, seed))   # 坑边挤起来的一圈，外面是碎雪铺开
    fade = ramp(r, 335, 275); return (np.where(edge > 3, 0, wall * floor + (1 - wall) * top * (1 - ring)) * (1 - 0 * ring) * ramp(edge, 6, 0) + rim * fade).astype(np.float32), (wall * ramp(edge, 3, -1) * (np.where(r > 190 * FIT[key] * .965, .38, 1) if key == 'browntail' else 1)).astype(np.float32)
def clods(key, seed=8):
    """滚出去的雪块：x、y、半径、埋进去几成、在不在坑里"""
    g = np.random.default_rng(seed + KEYS.index(key)); L = []
    for size, n, reach in ((17, 15, 34), (11, 46, 40), (6.6, 150, 46), (4.0, 300, 50), (2.5, 330, 56)):
        t = g.uniform(0, 2 * np.pi, n); lean = 1 + .35 * np.cos(t - 2.6) + .30 * np.sin(3 * t + seed) + .2 * np.sin(7 * t); a = g.exponential(1, n) * reach * .52 * lean + 4 + size * .5; keep = a < np.where(np.sin(t) > .35, 92, 128) - size
        L.append(np.stack([np.cos(t) * (185 + a), np.sin(t) * (185 + a), size * g.lognormal(0, .22, n), g.uniform(.30, .78, n), np.zeros(n)], -1)[keep])
    d0 = design(key); n = d0.shape[0]
    for size, m, near in ((6.0, 46, 9), (3.8, 170, 9), (2.3, 260, 11)):
        p = g.uniform(-182, 182, (m * 14, 2)); p = p[np.hypot(*p.T) < 180]; i = ((p + 190) / 380 * n).astype(int); d = np.minimum(d0[i[:, 1], i[:, 0]], R * 190 - np.hypot(*p.T)); ok = (d > size * .7) & (g.uniform(size=len(p)) < np.exp(-(d - size * .7) / near)); p = p[ok][:round(m * (SQUIRREL['crumbs'] if key == 'browntail' else 1))]
        L.append(np.stack([p[:, 0], p[:, 1], size * g.lognormal(0, .22, len(p)), g.uniform(.25, .7, len(p)), np.ones(len(p))], -1))
    return np.concatenate(L)
def full(x, y, mode, key=None):
    h = field(x, y, mode)
    if key: p = PAGE[mode]; k = p['d'] / 380; h = h + stamp((x - p['at'][0]) / k, (y - p['at'][1]) / k, key)[0] * k
    return h
def pit(x, y, mode, key): p = PAGE[mode]; k = p['d'] / 380; return stamp((x - p['at'][0]) / k, (y - p['at'][1]) / k, key)[1]

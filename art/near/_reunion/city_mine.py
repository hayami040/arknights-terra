"""远北中心矿区。照官方图 Avg_bg_66_g3_miningarea.png 搭：横过半座矿区的采矿机桁架长臂（长头朝西、往上翘，臂下挂一条短副臂，坐在一座密格钢塔上），
后面一台小的；底下一大片矮棚、一个用矿渣围起来的露天坑，黑泥地上雪一块一块的。
地面贴着 T 这张地势表走（从 ground.npz 抄的），地形改了就重抄：art/r.sh art/near/ursus/_tmp_mine/table.py mine"""
from citykit import *
MAT = {
    # 机器：主臂、后面那台更淡
    'arm': ('#5e6d7c', .7, .02), 'armd': ('#465360', .75, .01), 'band': ('#6b7986', .65, .02), 'twr': ('#46525e', .75, 0), 'far': ('#7d8d9f', .8, .05), 'fard': ('#66768a', .85, .04),
    'armr': ('#5c5450', .8, 0),
    # 棚屋
    'w1': ('#54544f', .85, 0), 'w2': ('#454746', .85, 0), 'w3': ('#63615a', .85, 0), 'win': ('#12171d', .4, 0), 'pane': ('#4a6078', .3, 0), 'eave': ('#1e2226', .7, 0), 'snow': ('#c3cddd', .9, 0), 'snow2': ('#8e9bb2', .9, 0),
    'iron': ('#2a3036', .6, 0), 'iron2': ('#363d44', .7, 0), 'rust': ('#5a3a30', .8, 0), 'rust2': ('#74493a', .8, 0), 'tin': ('#7d858c', .55, 0), 'tarp': ('#2f5f7e', .75, 0), 'tarp2': ('#44728c', .75, 0), 'post': ('#4d4338', .9, 0),
    # 地
    'mud': ('#2a2e33', .85, 0), 'mud2': ('#3a3b35', .9, 0), 'moss': ('#585c2c', .95, 0), 'gsnow': ('#aebbd2', .9, 0), 'slush': ('#5d6b80', .85, 0), 'slag': ('#2b2a2b', .95, 0), 'ice': ('#7d97b5', .15, 0), 'bell': ('#7d6236', .4, 0),
    'lamp': ('#f0a850', .7, 1.3), 'cold': ('#dfefff', .6, 1.4)}
T = [
    (36, 28, 24, 19, 11, 12, 15, 16, 14, 13, 15, 12, 7, 8, 6, 4, 7, 11, 18, 25, 27, 28, 26, 19, 15, 14, 13),
    (26, 30, 35, 31, 23, 17, 15, 12, 13, 14, 19, 14, 7, 9, 8, 8, 9, 22, 30, 30, 21, 20, 26, 20, 14, 12, 9),
    (16, 16, 18, 19, 16, 12, 9, 8, 10, 12, 17, 14, 8, 9, 14, 17, 20, 36, 44, 43, 33, 27, 24, 20, 15, 12, 8),
    (11, 12, 11, 9, 7, 8, 10, 9, 9, 10, 12, 13, 10, 10, 13, 20, 28, 39, 48, 50, 44, 38, 28, 18, 13, 11, 6),
    (10, 10, 12, 10, 9, 7, 9, 12, 10, 7, 6, 10, 15, 10, 8, 10, 18, 29, 43, 44, 37, 34, 29, 20, 17, 10, 1),
    (9, 5, 3, -2, -1, 1, 1, 6, 8, 4, 6, 8, 14, 7, 7, 7, 9, 17, 26, 28, 27, 29, 28, 23, 17, 9, -1),
    (9, 2, -1, -6, -7, -7, -1, 0, 1, 3, 6, 8, 10, 6, 6, 6, 8, 14, 17, 20, 24, 28, 28, 21, 12, 4, -4),
    (5, -1, -5, -6, -8, -6, 0, 0, 0, 3, 6, 9, 8, 4, 2, 4, 7, 11, 14, 18, 21, 24, 22, 13, 4, -2, -6),
    (1, 1, -2, -6, -6, -2, -1, -3, -2, 4, 9, 8, 5, 0, -2, -1, 1, 3, 6, 10, 10, 10, 8, 2, -3, -5, -7),
    (4, 10, 11, 6, 5, 2, -1, -1, -2, 9, 12, 6, 0, -4, -5, -5, -5, -5, -4, -3, -3, -4, -4, -5, -7, -8, -9),
    (19, 22, 22, 15, 10, 9, 2, 1, 5, 10, 4, 2, -3, -5, -5, -7, -7, -8, -9, -8, -7, -7, -8, -8, -9, -10, -10),
    (23, 33, 31, 22, 11, 6, 3, 6, 11, 6, 0, -2, -5, -7, -7, -9, -9, -9, -9, -8, -8, -9, -10, -10, -11, -11, -10),
    (12, 27, 34, 22, 8, 5, 6, 10, 7, 2, -1, -4, -7, -8, -8, -9, -9, -10, -11, -9, -9, -10, -11, -11, -12, -11, -9),
    (3, 7, 18, 23, 12, 9, 13, 9, 4, 1, -3, -5, -7, -8, -9, -10, -9, -11, -12, -11, -10, -9, -10, -10, -10, -9, -9),
    (3, 6, 15, 20, 15, 15, 16, 6, 2, 1, -3, -6, -7, -8, -9, -10, -10, -11, -12, -13, -11, -9, -9, -9, -9, -10, -10),
    (5, 6, 10, 16, 16, 19, 13, 5, 2, -1, -5, -6, -8, -10, -10, -9, -10, -12, -12, -13, -13, -11, -9, -9, -9, -9, -10),
    (4, 5, 10, 17, 24, 20, 10, 6, 4, -1, -5, -6, -9, -11, -9, -10, -12, -13, -13, -13, -13, -11, -10, -8, -7, -8, -8),
    (4, 14, 21, 25, 29, 20, 14, 10, 6, 2, -3, -5, -8, -11, -9, -9, -11, -12, -13, -12, -11, -10, -10, -9, -6, -6, -6),
    (11, 21, 27, 36, 31, 21, 16, 11, 6, 0, -2, -4, -7, -11, -10, -9, -9, -10, -10, -9, -8, -8, -10, -9, -6, -5, -4),
    (16, 26, 26, 36, 25, 23, 17, 10, 6, 1, -2, -4, -6, -8, -8, -8, -7, -6, -5, -5, -7, -6, -8, -8, -7, -6, -4),
    (14, 23, 25, 31, 22, 24, 20, 13, 7, 4, 0, -4, -5, -6, -6, -6, -6, -5, -5, -5, -4, -5, -6, -7, -7, -6, -4),
    (12, 21, 27, 29, 25, 25, 18, 11, 3, 2, 1, -3, -6, -6, -6, -4, -3, -3, -4, -4, -3, -2, -4, -7, -7, -6, -3),
    (21, 25, 28, 18, 12, 9, 8, 3, 1, 1, 0, -3, -5, -6, -6, -5, -4, -5, -5, -4, -3, -2, -2, -4, -5, -5, -3),
    (27, 25, 23, 11, 3, -1, 5, 5, 1, 1, 0, -2, -4, -6, -6, -5, -6, -6, -5, -4, -4, -2, -1, -2, -2, -3, -3),
    (25, 24, 23, 15, 5, 2, 5, 9, 9, 5, 0, -3, -5, -6, -7, -6, -7, -7, -6, -5, -3, -1, 0, 0, -1, -1, -1),
    (20, 19, 18, 12, 6, 4, 3, 6, 13, 9, 0, -5, -6, -7, -8, -7, -7, -7, -7, -5, -3, -1, 0, 1, 1, 0, -1),
    (21, 15, 10, 9, 7, 5, 4, 4, 10, 9, 1, -5, -6, -7, -8, -8, -8, -7, -7, -6, -4, -2, -1, 0, 0, -1, -2),
]

# ---------- 地势和噪声 ----------
def terr(x, y):
    """地势表插值"""
    u, v = min(max((x + 1.3) / .1, 0), 25.999), min(max((y + 1.3) / .1, 0), 25.999); i, j = int(u), int(v); f, g = u - i, v - j
    return ((T[j][i] * (1 - f) + T[j][i + 1] * f) * (1 - g) + (T[j + 1][i] * (1 - f) + T[j + 1][i + 1] * f) * g) / 100
_r = random.Random(66); LAT = [[_r.uniform(-1, 1) for _ in range(64)] for _ in range(64)]
def vn(x, y):
    i, j = math.floor(x), math.floor(y); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); a = LAT[j & 63]; b = LAT[(j + 1) & 63]; i0, i1 = i & 63, (i + 1) & 63
    return (a[i0] * (1 - f) + a[i1] * f) * (1 - g) + (b[i0] * (1 - f) + b[i1] * f) * g
def fbm(x, y, n=3):
    s, a = 0, 1
    for k in range(n): s += a * vn(x, y); x, y, a = x * 2.03 + 11.3, y * 2.03 + 5.7, a * .5
    return s
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))

# ---------- 位置 ----------
PX, PY = .34, .06                                              # 大采矿机的塔
QX, QY = -.57, .33                                             # 后面那台
PIT = (-.075, -.035, .25, .20)                                   # 矿坑：中心、东西半径、南北半径
OUTC = (.27, .16, .92, .82)                                    # 矿区地面：中心、半径
def pit_d(x, y): a = math.atan2(y - PIT[1], x - PIT[0]); return math.hypot((x - PIT[0]) / PIT[2], (y - PIT[1]) / PIT[3]) * (1 + .07 * math.sin(3 * a + .8) + .04 * math.sin(7 * a))
def reach(x, y): return (abs((x - OUTC[0]) / OUTC[2]) ** 2.4 + abs((y - OUTC[1]) / OUTC[3]) ** 2.4) ** (1 / 2.4) + .20 * fbm(x * 2.2 + 3, y * 2.4 + 9)
HEAPS = [(.86, .30, .15, .10, .13), (.70, -.40, .13, .09, .09), (-.40, -.02, .10, .08, .07), (.60, .74, .16, .09, .10)]          # 矿渣堆：x y 半径东西 南北 高
def ground(x, y):
    """矿区地面多高：贴着地势，坑边一圈矿渣抬起来，坑里一级级下去"""
    e = reach(x, y); z = terr(x, y) + .020 - .065 * ss(e, .80, 1.05); d = pit_d(x, y)
    if d < 2.1:
        a = math.atan2(y - PIT[1], x - PIT[0]); z += .088 * (1 - ss(d, 1.15, 2.1)); z += (.055 + .02 * math.sin(2 * a + 1) - .035 * max(0, -math.sin(a))) * math.exp(-((d - 1.14) / .15) ** 2)
        z -= .030 * (1 - ss(d, .93, 1.0)) + .028 * (1 - ss(d, .64, .71)) + .024 * (1 - ss(d, .36, .43))
    for hx, hy, a, b, h in HEAPS:
        q = math.hypot((x - hx) / a, (y - hy) / b)
        if q < 1.2: z += h * max(0, 1 - q) ** 1.15 * (1 + .25 * vn(x * 22, y * 22))
    return z

TARPS = [(.56, -.235, .04, .17, .11, .085, 'tarp'), (.90, .06, .06, .16, .11, .080, 'tarp2'), (-.10, .285, .08, .15, .10, .085, 'tarp'), (.30, -.315, .03, .13, .09, .080, 'tarp2'), (.60, .20, .0, .15, .11, .085, 'tarp'), (-.36, .36, .05, .13, .10, .080, 'tarp2')]          # 篷布搭的地方：x y 转角 宽 深 高
LIT = [(.16, -.46), (.95, -.08), (-.46, .16)]          # 亮灯的三间，挑离这几个点最近的
LANES = [lambda y: .10 + .10 * math.sin(3.2 * y + .4), lambda y: .74 + .07 * math.sin(3.6 * y + 2)]          # 两条南北向的弯巷
def land(m):
    s = .0095; x0, y0, n, k = -.78, -.72, 211, 192; Z = [[ground(x0 + i * s, y0 + j * s) + .0045 * vn(i * .42, j * .42) + .0025 * vn(i * 1.3, j * 1.3) for i in range(n + 1)] for j in range(k + 1)]; ids = {}
    for j in range(k):
        for i in range(n):
            x, y = x0 + (i + .5) * s, y0 + (j + .5) * s; e = reach(x, y)
            d = pit_d(x, y)
            if e > 1.12 or d < 1.30: continue
            a = fbm(x * 4.3 + y * 1.2, y * 7.5 + 2, 4); b = fbm(x * 5 + 20, y * 8 + 7, 3); lane = min(abs(x - L(y)) for L in LANES); st = abs(Z[j][i] - Z[j + 1][i]) + abs(Z[j][i] - Z[j][i + 1]); heap = min((math.hypot((x - q[0]) / q[2], (y - q[1]) / q[3]) for q in HEAPS))
            if d < 1.36 or heap < 1: q = 'gsnow' if a > .32 else 'slush' if a > .2 else 'slag' if b < .5 else 'mud2'
            elif e > .93: q = 'gsnow' if a > -.35 else 'slush' if a > -.6 else 'mud2'
            elif lane < .024: q = 'slush' if b > .1 else 'mud'
            else: q = 'gsnow' if a > .10 else 'slush' if a > -.04 else 'moss' if b > .30 else 'mud2' if b > .05 else 'mud'
            V, F = m.d.setdefault(q, ([], [])); D = ids.setdefault(q, {}); f = []
            for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                if (u, v) not in D: D[(u, v)] = len(V); V.append((x0 + u * s, y0 + v * s, Z[v][u]))
                f.append(D[(u, v)])
            F.append(tuple(f))

def pit(m, r):
    """露天坑：一圈圈台阶。平的台面压着脏雪，立面是黑的；外圈是堆高的矿渣"""
    ring = [0, .20, .345, .435, .53, .625, .715, .82, .915, 1.0, 1.07, 1.14, 1.22, 1.32, 1.42]; n = 64; A = [i * 2 * math.pi / n for i in range(n)]; wob = [1 + .07 * math.sin(3 * a + .8) + .04 * math.sin(7 * a) for a in A]; P = []
    for q in ring:
        row = []
        for a, w in zip(A, wob): x, y = PIT[0] + PIT[2] * q / w * math.cos(a), PIT[1] + PIT[3] * q / w * math.sin(a); row.append((x, y, ground(x, y) + (.004 if q < 1.3 else .001 if q < 1.4 else -.012) + (.012 * vn(a * 9 + q * 3, q * 20) if 1.02 < q < 1.3 else 0)))
        P.append(row)
    for j in range(len(ring) - 1):
        for i in range(n):
            k = (i + 1) % n; q = (ring[j] + ring[j + 1]) / 2; a = fbm(A[i] * 1.6 + 3, q * 3 + 1, 3); wall = j in (2, 5, 8); s = 'slag' if wall else ('ice' if a > -.3 else 'slush') if j < 2 else ('gsnow' if a > -.05 else 'slush') if j < 8 else 'gsnow' if a > (-.15 if j in (10, 11) else .25) else 'slag' if a < -.1 or j < 11 else 'mud2'
            m.add(s, [P[j][i], P[j][k], P[j + 1][k], P[j + 1][i]] if j else [P[0][i], P[1][k], P[1][i]], [(3, 2, 1, 0)] if j else [(2, 1, 0)])

# ---------- 杆件和桁架 ----------
def bar(m, k, p, q, w, h=None):
    """任意方向的方杆，两端是中心点"""
    h = h or w; d = [q[i] - p[i] for i in range(3)]; l = math.sqrt(sum(c * c for c in d)) or 1; u = [c / l for c in d]
    s = (1, 0, 0) if abs(u[2]) > .97 else (lambda g: (-u[1] / g, u[0] / g, 0))(math.hypot(u[0], u[1])); t = (s[1] * u[2] - s[2] * u[1], s[2] * u[0] - s[0] * u[2], s[0] * u[1] - s[1] * u[0])
    c = [tuple(o[i] + s[i] * a * w / 2 + t[i] * b * h / 2 for i in range(3)) for o in (p, q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.add(k, c, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])
def lerp(tab, s):
    for (a, p), (b, q) in zip(tab, tab[1:]):
        if s <= b: return p + (q - p) * (s - a) / (b - a)
    return tab[-1][1]
DEEP = [(0, .030), (.06, .052), (.30, .100), (.55, .150), (.70, .158), (.80, .130), (1, .036)]          # 臂有多厚：两头细中间厚，肚子偏在塔这一头
WIDE = [(0, .012), (.10, .024), (.55, .050), (.75, .052), (1, .014)]                                    # 臂有多宽（一半）
def machine(out, X, Y, zt, L, k, tilt, n, mat, legs, big=True, rot=0):
    """一台采矿机。zt 塔中心处臂的上弦有多高，L 臂长，k 杆件和截面的倍数，n 分几格；s 从西头 0 到东头 1，塔在 s=.68"""
    m = M(); A, D, B, W = mat; top = lambda s: (X + (s - .68) * L, Y, zt + (.68 - s) * L * tilt); f = lambda s: (top(s)[0], Y - lerp(WIDE, s) * k, top(s)[2] - lerp(DEEP, s) * k); b = lambda s: (top(s)[0], Y + lerp(WIDE, s) * k, top(s)[2] - lerp(DEEP, s) * k * .92); mid = lambda s: tuple(top(s)[i] * .60 + f(s)[i] * .40 for i in range(3))
    S = [i / n for i in range(n + 1)]; t = lambda w: max(.010, w * k ** .6); rr = random.Random(int(L * 100)); T_ = lambda w, s: max(.010, t(w) * lerp([(0, .72), (.2, .9), (.5, 1.1), (.78, 1.1), (1, .75)], s)); old = lambda q: 'armr' if big and rr.random() < .10 else q
    q = top(.66); r = top(1); g = 9 if big else 5
    for i in range(g): bar(m, (B, D, A)[i % 3], top(.70 * i / g), top(.70 * (i + 1) / g), t(.030 - .004 * (i % 3 == 1)), t(.026 - .006 * (i % 3 == 1)))          # 上弦一节一节的，不是一根光溜溜的梁
    if big: [m.box(D, top(s)[0], Y, top(s)[2] + .010, .030, .026, .020) for s in (.13, .31, .49, .60, .80)]
    bar(m, B, (q[0], q[1], q[2] + .016 * k), (r[0], r[1], r[2] + .004 * k), t(.024), t(.018))          # 上面那条封闭的走廊，过了塔往上错开一点，和桁架之间露一道缝
    for u, v in zip(S, S[1:]):
        bar(m, D if .30 < u < .84 else A, f(u), f(v), T_(.021 if u < .56 else .016, u)); bar(m, A, b(u), b(v), t(.012))
        if .10 < u < .93: bar(m, A, mid(u), mid(v), t(.011))
        if v > .62: bar(m, A, (top(u)[0], Y, top(u)[2] - .014 * k), (top(v)[0], Y, top(v)[2] - .014 * k), t(.014))
    for i, (u, v) in enumerate(zip(S, S[1:])):
        w = (u + v) / 2; bar(m, old(A), top(u), f(w), T_(.0135, w)); bar(m, old(A), f(w), top(v), T_(.0135, w))
        if big and .36 < u < .88: bar(m, D, mid(u), f(v), .010); bar(m, old(D), mid(v), b(u), .010)          # 肚子那一段里面还有一层碎杆，官方图里这一段最密
        if big and .5 < u < .86 and i % 2: bar(m, W, f(u), mid(u), .013)
        if big and i % 2 == 0 and .15 < u < .9: bar(m, A, top(u), b(w), t(.010)); bar(m, A, b(w), top(v), t(.010))
        if i and i % 2 == 0: bar(m, D, f(u), b(u), t(.012))
    # 西头的滚筒，东头垂下来的缆
    c = top(0); [bar(m, D, (c[0] - .002, Y - .024 * k, c[2] - .012 * k), (c[0] - .002, Y + .024 * k, c[2] - .012 * k), .040 * k, .040 * k)]; e = top(1); [bar(m, D, (e[0] - o * k, Y, e[2]), (e[0] - (o + .008) * k, Y - .01, e[2] - h * k), .009) for o, h in ((.02, .085), (.055, .075))]
    # 转台和副臂：塔顶上一堆机房，底下横着一条短桁架
    zb = zt - .158 * k; bx = lambda q, x0, x1, y0, y1, z0, z1: m.box(q, X + (x0 + x1) / 2 * k, Y + (y0 + y1) / 2 * k, zb + z0 * k, (x1 - x0) * k, (y1 - y0) * k, (z1 - z0) * k)
    bx(D, -.27, .22, -.045, .05, -.022, .012); bx(W, -.18, .15, -.058, .06, -.050, -.018); bx(D, .02, .13, -.066, .02, -.020, .026); bx(D, -.13, -.05, -.062, .02, -.018, .018); bx(W, -.075, .075, -.06, .06, -.125, -.050)
    if big: bx('snow2', -.265, -.14, -.043, .048, .012, .018); bx('snow2', .135, .215, -.043, .048, .012, .018); [bx('eave', x, x + .012, -.0605, -.05, -.044, -.024) for x in (-.16, -.13, -.10, .07, .10)]; bx('eave', -.05, -.02, -.0625, -.05, -.110, -.075); bx('eave', .01, .04, -.0625, -.05, -.110, -.075); bx(D, -.085, .085, -.068, .068, -.056, -.046)
    z1, z0 = zb - .052 * k, zb - .104 * k; xa, xb = X - .47 * k, X + .40 * k; c = 13 if big else 9
    for y in (-.050 * k, .046 * k):
        front = y < 0; bar(m, D, (xa, Y + y, z1 + .012 * k), (xb, Y + y, z1), t(.014)); bar(m, D, (xa, Y + y, z0 + .010 * k), (xb - .05 * k, Y + y, z0 + .012 * k), t(.014)); bar(m, D, (xa, Y + y, z0), (xa, Y + y, z1 + .02 * k), t(.013))
        for i in range(c):
            u, v = xa + (xb - xa) * i / c, xa + (xb - xa) * (i + 1) / c; w = (u + v) / 2; h1 = z1 + .012 * k * (1 - i / c); h0 = z0 + .011 * k
            if front or i % 2: bar(m, A, (u, Y + y, h0), (w, Y + y, h1), t(.011)); bar(m, A, (w, Y + y, h1), (v, Y + y, h0), t(.011))
    # 塔：四条腿、密密的叉，下大上小
    zf, zg = zb - .120 * k, terr(X, Y); R = lambda z: (.062 + .040 * (zf - z) / (zf - zg)) * k; co = ((-1, -1), (1, -1), (1, 1), (-1, 1)); P = lambda i, z: (X + co[i % 4][0] * R(z), Y + co[i % 4][1] * R(z), z)
    [bar(m, W, P(i, zf), P(i, -.3), t(.020)) for i in range(4)]; lv = [zg + .012 + (zf - zg - .012) * i / legs for i in range(legs + 1)]
    for g, h in zip(lv, lv[1:]):
        for i in range(4): bar(m, W, P(i, h), P(i + 1, h), t(.013)); bar(m, W, P(i, g), P(i + 1, h), t(.012)); bar(m, W, P(i + 1, g), P(i, h), t(.012))
    m.box(W, X, Y, -.3, .27 * k, .25 * k, .3 + zg + .030); m.box('snow2', X, Y, zg + .030, .25 * k, .23 * k, .006); [m.box(W, X + a * .10 * k, Y + b_ * .092 * k, zg, .05 * k, .05 * k, .055) for a, b_ in co]
    ca, sa = math.cos(rot), math.sin(rot); [out.add(q, [(X + ca * (x - X) - sa * (y - Y), Y + sa * (x - X) + ca * (y - Y), z) for x, y, z in v], fs) for q, (v, fs) in m.d.items()]
    return top, f

# ---------- 棚屋 ----------
def skew(m, k, x, y, a, w, d, z0, zs, zn, o=0, u0=0):
    """顶是斜的盒子：zs 南沿高、zn 北沿高；o 是出檐。z0 给 None 就是一块厚 u0 的斜板"""
    ca, sa = math.cos(a), math.sin(a); v = []
    for top in (0, 1):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): X, Y = i * (w / 2 + o), j * (d / 2 + o); z = zs if j < 0 else zn; v.append((x + ca * X - sa * Y, y + sa * X + ca * Y, z + (u0 if top else 0) if z0 is None else z if top else z0))
    m.add(k, v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)])
def shed(m, r, x, y, a, w, d, h, roof, lit=False):
    """一间矮棚：水泥墙、单坡顶、黑檐口，南墙上几个黑窗洞"""
    ca, sa = math.cos(a), math.sin(a); at = lambda X, Y: (x + ca * X - sa * Y, y + sa * X + ca * Y); g = min(ground(*at(i * w / 2, j * d / 2)) for i in (-1, 1) for j in (-1, 1)); g = (g + ground(x, y)) / 2; dz = r.choice((.016, .022, -.014, .012)) * d / .08; zs, zn = g + h + max(dz, 0), g + h + max(-dz, 0)
    skew(m, r.choice(('w1', 'w1', 'w2', 'w3')), x, y, a, w, d, -.3, zs, zn); skew(m, 'eave', x, y, a, w, d, None, zs, zn, .009, .009)
    if roof == 'snow':
        skew(m, 'snow', x, y, a, w - .004, d - .004, None, zs + .009, zn + .009, 0, .007)
        if w > .10: q = at(r.uniform(-.3, .3) * w, r.uniform(-.15, .2) * d); m.box('eave', *q, max(zs, zn) + .004, .018, .016, .022, a)
    elif roof == 'half':                                       # 雪滑掉一半，露出黑铁皮
        s = r.choice((-1, 1)); c, e = at(s * w * .22, 0), at(-s * w * .28, 0); skew(m, 'snow', *c, a, w * .52, d - .006, None, zs + .009, zn + .009, 0, .007); skew(m, r.choice(('iron', 'iron2', 'rust')), *e, a, w * .42, d + .006, None, zs + .009, zn + .009, 0, .003)
    else:
        n = max(3, round(w / .026)); two = {'iron': 'iron2', 'rust': 'rust2', 'tin': 'iron2'}[roof]; skew(m, roof, x, y, a, w + .008, d + .008, None, zs + .009, zn + .009, 0, .002)
        for i in range(n): q = at((i + .5) / n * w - w / 2, 0); skew(m, two, *q, a, w / n * .45, d + .010, None, zs + .011, zn + .011, 0, .0025)
        if r.random() < .5: q = at(r.uniform(-.2, .2) * w, d * .26); skew(m, 'snow2', *q, a, w * .5, d * .36, None, zs + (zn - zs) * .58 + .012, zs + (zn - zs) * .94 + .012, 0, .005)
    n = max(1, round(w / .046)); lamp = r.randrange(n) if lit else -1
    for i in range(n):
        X = (i + .5) / n * w - w / 2 + r.uniform(-.005, .005); q = at(X, -d / 2 - .001); t = r.random(); zz = g + h * .42
        if i == lamp: m.box('lamp', *q, zz, .018, .006, .020, a)
        elif t < .62: m.box('win' if t < .48 else 'pane', *q, zz, r.choice((.018, .024, .030)), .005, h * .34, a)
        elif t < .86: m.box('win', *q, g, .018, .005, h * .72, a)
    if r.random() < .42:                                       # 斜靠在墙上的铁皮
        X = r.uniform(-.35, .35) * w; q, p = at(X, -d / 2 - .004), at(X, -d / 2 - .030); u = r.choice((.022, .030, .038)); k = r.choice(('tin', 'tin', 'rust2', 'rust')); c, e = ca * u / 2, sa * u / 2; hh = g + h * r.uniform(.62, .86); m.add(k, [(p[0] - c, p[1] - e, g), (p[0] + c, p[1] + e, g), (q[0] + c, q[1] + e, hh), (q[0] - c, q[1] - e, hh)], [(0, 1, 2, 3)])
def tarp(m, r, x, y, a, w, d, h, k='tarp'):
    """木架子上搭的篷布：中间塌、边上垂，搭在棚屋南边"""
    ca, sa = math.cos(a), math.sin(a); at = lambda X, Y: (x + ca * X - sa * Y, y + sa * X + ca * Y); g = ground(x, y); n = 12; ph = r.uniform(0, 6); v = []
    for j in range(n + 1):
        for i in range(n + 1): u, t = i / n * 2 - 1, j / n * 2 - 1; e = max(abs(u), abs(t)); z = g + h - .016 * t - .020 * (1 - u * u) * (1 - t * t) + .005 * math.sin(u * 4 + t * 2 + ph) - (.030 if t < 0 or abs(u) > .95 else .008) * max(0, e - .74) / .26 * (1 + .5 * math.sin(u * 4.4 + ph)); v.append((*at(u * w / 2, t * d / 2), z))
    m.add(k, v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); [m.box('post', *at(i * w * .43, j * d * .40), -.3, .011, .011, .3 + g + h + .012 * j - .004) for i in (-1, 1) for j in (-1, 1)]
    m.box('win', *at(0, d * .1), g, w * .8, d * .5, h * .45, a); q = at(w * .18, d * .15); m.box('snow2', *q, g + h - .022, w * .34, d * .24, .012, a)

def rows(m, r):
    """一排排棚子：每排顺着同一条弯线，方向跟着线走，碰到巷子、坑、塔、渣堆就让开"""
    line = lambda j, x: -.51 + j * .131 + .045 * math.sin(2.0 * x + .6) + .020 * math.sin(4.6 * x + j * .5); out = []
    for j in range(11):
        x = -.62 + (j % 2) * .04
        while x < 1.12:
            t = r.random(); w = r.uniform(.17, .23) if t < .20 else r.uniform(.11, .15) if t < .70 else r.uniform(.065, .09); d = .082 if w > .16 else r.uniform(.060, .074); h = r.uniform(.082, .100) if w > .16 else r.uniform(.054, .076); c = x + w / 2; y = line(j, c) + r.uniform(-.006, .006); a = math.atan((line(j, c + .02) - line(j, c - .02)) / .04)
            clash = min(math.hypot((c - q[0]) / (q[3] * .5 + w * .5 + .012), (y - q[1]) / (q[4] * .5 + d * .5 + .012)) for q in TARPS) < 1 or min(pit_d(c + i * w / 2, y + k * d / 2) for i in (-1, 0, 1) for k in (-1, 1)) < 1.34 or (abs(c - PX) < .15 + w / 2 and abs(y - PY) < .17) or (abs(c - QX) < .09 + w / 2 and abs(y - QY) < .11) or min(math.hypot((c - q[0]) / (q[2] + w * .4), (y - q[1]) / (q[3] + d * .4)) for q in HEAPS) < 1
            lane = min(abs(c - L(y)) - w / 2 for L in LANES) < .030; e = max(reach(c - w / 2, y), reach(c + w / 2, y)); sl = max(abs(terr(c + i * w / 2, y + k * .06) - terr(c, y)) for i in (-1, 1) for k in (-1, 1))
            if clash or lane or (c < .04 and y < -.22) or e > .93 or sl > .10: x += .03; continue
            if r.random() < .07: x += r.uniform(.05, .12); continue          # 空院子
            u = r.random(); roof = 'snow' if u < .60 else 'half' if u < .78 else 'iron' if u < .90 else ('rust' if w < .16 else 'iron') if u < .97 else 'tin'; out.append((c, y, a, w, d, h, roof))
            x += w + r.choice((.012, .014, .020, .032))
    lit = {min(range(len(out)), key=lambda i: math.hypot(out[i][0] - u, out[i][1] - v)) for u, v in LIT}; [shed(m, r, *q, i in lit) for i, q in enumerate(out)]

def extras(m, r):
    # 坑边的小井架：四条腿收到一根横梁，梁上一个轮子
    x, y = -.33, .14; g = ground(x, y); t = g + .16
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): bar(m, 'twr', (x + a * .040, y + b * .034, g - .1), (x + a * .010, y + b * .012, t), .012)
    for f in (.34, .68): h = g + .16 * f; q = .040 - .030 * f; p = .034 - .022 * f; [bar(m, 'twr', (x + a * q, y + b * p, h), (x + c * q, y + e * p, h), .010) for a, b, c, e in ((-1, -1, 1, -1), (1, -1, 1, 1), (-1, -1, -1, 1))]
    m.box('twr', x, y, t, .05, .04, .010); m.add('armd', [(x + s + .026 * math.cos(q * .7854), y - .004, t + .032 + .026 * math.sin(q * .7854)) for s in (0,) for q in range(8)] + [(x + .026 * math.cos(q * .7854), y + .008, t + .032 + .026 * math.sin(q * .7854)) for q in range(8)], [tuple(range(8)), tuple(range(15, 7, -1))] + [(i, 8 + i, 8 + (i + 1) % 8, (i + 1) % 8) for i in range(8)]); bar(m, 'twr', (x, y, t + .032), (x + .12, y - .07, g + .0), .009)
    # 敲钟的架子
    x, y = .115, -.235; g = ground(x, y); [m.box('post', x + s * .036, y, -.3, .012, .012, .3 + g + .098) for s in (-1, 1)]; m.box('post', x, y, g + .092, .100, .016, .012); m.box('snow', x, y, g + .104, .098, .016, .006); [m.prism('bell', poly(8, r0, 0, x, y), g + z0, g + z1, r1 / r0) for z0, z1, r0, r1 in ((.030, .038, .026, .022), (.038, .068, .021, .015), (.068, .084, .015, .006))]; m.box('lamp', x + .056, y - .008, g + .055, .014, .012, .018)
    m.box('lamp', PIT[0] + .20, PIT[1] + .13, ground(PIT[0] + .20, PIT[1] + .13), .012, .010, .030)
    # 篷布
    for x, y, a, w, d, h, k in TARPS: tarp(m, r, x, y, a, w, d, h, k)
    # 远处几根细烟囱，一根外面套着架子
    for x, y, h, w in ((.90, .66, .30, .024), (.97, .68, .26, .020), (.10, .76, .22, .020)): g = terr(x, y); m.prism('armd', poly(8, w / 2 + .003, 0, x, y), -.3, g + h, .8); m.prism('eave', poly(8, w / 2 + .004, 0, x, y), g + h, g + h + .012); m.prism('band', poly(8, w / 2 + .002, 0, x, y), g + h * .74, g + h * .84)
    x, y = 1.03, .665; g = terr(x, y); [m.box('armd', x + a * .018, y + b * .018, -.3, .009, .009, .3 + g + .27) for a in (-1, 1) for b in (-1, 1)]; [m.box('armd', x, y, g + .05 * i, .046, .046, .008) for i in range(1, 6)]

def build(m):
    r = random.Random(1101); land(m); pit(m, r); rows(m, r); extras(m, r)
    top, f = machine(m, PX, PY, .545, 1.68, 1.0, .125, 21, ('arm', 'armd', 'band', 'twr'), 5); p = top(0); m.box('cold', p[0] - .012, p[1] - .02, p[2] + .012, .016, .016, .016)
    machine(m, QX, QY, .345, .80, .56, .125, 12, ('far', 'fard', 'far', 'fard'), 3, False, math.radians(-7))

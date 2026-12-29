"""特里蒙：哥伦比亚主城，一座移动城市。照主街图 Avg_bg_29_g6_mainstreet 和天际线图 Avg_38_i10 搭：最高的竖条纹方塔，塔西南是白色褶子楼和叠片方盒子，左后方格窗双拼楼，东南一片低矮的白屋顶。
整座城先按“街网横平竖直”搭（u 沿东西街，v 沿南北街），最后一起顺时针转 13 度：这样太阳几乎顺着南北街照下来，朝东的墙也擦得到光。"""
from citykit import *
PHI = math.radians(-13); Z = .08                                                                # 街网转角；甲板面高
MAT = {'top': ('#e8e7e2', .75, 0), 'white': ('#d7d6d2', .75, 0), 'white2': ('#9ba3a1', .8, 0), 'conc': ('#727d7b', .85, 0), 'warm': ('#a39a8a', .8, 0), 'bronze': ('#81786a', .7, 0), 'gap': ('#647579', .8, 0), 'fold': ('#8b9c9e', .85, 0),
       'glass': ('#498990', .25, 0), 'glassm': ('#3b6f78', .25, 0), 'glassd': ('#2f5560', .25, 0), 'glassl': ('#86b3b3', .35, 0), 'dark': ('#26343a', .7, 0),
       'road': ('#435157', .9, 0), 'road2': ('#38454a', .9, 0), 'walk': ('#586563', .9, 0), 'stone': ('#98958a', .8, 0), 'line': ('#aeb2ac', .8, 0), 'orange': ('#bb6644', .7, 0), 'brown': ('#a8653a', .7, 0),
       'grass': ('#4b5028', 1, 0), 'tree': ('#333f27', 1, 0), 'tree2': ('#454d2b', 1, 0), 'hull': ('#26343a', .8, 0), 'rib': ('#3a4b51', .75, 0), 'edge': ('#5f6e71', .8, 0), 'track': ('#1b2322', .85, 0), 'wheel': ('#414f54', .6, 0)}
OCC = []                                                                                        # 已经占掉的地：u0, v0, u1, v1

# ---------- 多边形 ----------
def clip(P, p, n):
    """只留 n 指的那一侧"""
    o = []; f = [(x - p[0]) * n[0] + (y - p[1]) * n[1] for x, y in P]
    for i in range(len(P)):
        j = (i + 1) % len(P)
        if f[i] >= 0: o.append(P[i])
        if (f[i] >= 0) != (f[j] >= 0): t = f[i] / (f[i] - f[j]); o.append((P[i][0] + (P[j][0] - P[i][0]) * t, P[i][1] + (P[j][1] - P[i][1]) * t))
    return o
area = lambda P: abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
mid = lambda P: (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
def cut(L, p, a, w, ok=lambda u, v: True):
    """沿过 p、方向 a（度）的一条街，把每块地切成两半，中间留出街宽 w"""
    n = (-math.sin(math.radians(a)), math.cos(math.radians(a))); o = []
    for P in L:
        if not ok(*mid(P)): o.append(P); continue
        for s in (1, -1):
            Q = clip(P, (p[0] + n[0] * s * w / 2, p[1] + n[1] * s * w / 2), (n[0] * s, n[1] * s))
            if len(Q) > 2 and area(Q) > .0006: o.append(Q)
    return o
def inset(P, t):
    for i in range(len(P)):
        if i == 0: Q = P
        a, b = P[i], P[(i + 1) % len(P)]; l = math.hypot(b[0] - a[0], b[1] - a[1])
        if l < 1e-6: continue
        n = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); Q = clip(Q, (a[0] + n[0] * t, a[1] + n[1] * t), n)
        if len(Q) < 3: return []
    return Q
def rrect(x, y, w, d, r, n=5):
    return [(x + sx * (w / 2 - r) + r * math.cos(a + i * math.pi / 2 / n), y + sy * (d / 2 - r) + r * math.sin(a + i * math.pi / 2 / n)) for sx, sy, a in ((1, -1, -math.pi / 2), (1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi)) for i in range(n + 1)]
def edges(P): return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]

# ---------- 墙面：B = (中心 u, v, 宽, 深[, 转角])，side 是 S 南 E 东 W 西；北墙看不见，不做 ----------
def side(B, s):
    x, y, w, d = B[:4]; a = B[4] if len(B) > 4 else 0; q, D, L = {'S': (0, d, w), 'E': (math.pi / 2, w, d), 'W': (-math.pi / 2, w, d)}[s]; t = (math.cos(a + q), math.sin(a + q)); n = (t[1], -t[0]); return x + n[0] * D / 2, y + n[1] * D / 2, t, n, L
def pan(m, k, B, s, a, b, z0, z1, o=.0012):
    """墙上的一块：从 a 到 b（离墙中线的距离），高 z0 到 z1，凸出 o；很薄就只出一个面"""
    x, y, t, n, L = side(B, s); q = lambda c, e, z: (x + t[0] * c + n[0] * e, y + t[1] * c + n[1] * e, z)
    if o < .002: m.add(k, [q(a, o, z0), q(b, o, z0), q(b, o, z1), q(a, o, z1)], [(0, 1, 2, 3)])
    else: m.add(k, [q(a, o, z0), q(b, o, z0), q(b, o, z1), q(a, o, z1), q(a, 0, z0), q(b, 0, z0), q(b, 0, z1), q(a, 0, z1)], [(0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (0, 4, 5, 1)])
def bx(m, k, B, z, h, g=0): m.box(k, B[0], B[1], z, B[2] + g, B[3] + g, h, B[4] if len(B) > 4 else 0)
def fins(m, B, s, z, h, k, pitch, fw, o, r=None):
    L = side(B, s)[4]; n = max(2, round(L / pitch))
    for i in range(n): c = -L / 2 + (i + .5) * L / n; pan(m, k, B, s, c - fw / 2, c + fw / 2, z, z + h * (r.uniform(.9, 1) if r else 1), o)
def bands(m, B, z, h, k, pitch, bh, o=.008):
    n = max(1, round(h / pitch)); p = h / n
    for i in range(n): bx(m, k, B, z + (i + 1) * p - bh, bh, o)
def grid(m, r, B, s, z, h, pu=.0165, pv=.021, wu=.0095, wv=.0125, ks=('glassd', 'glassd', 'glassm', 'dark')):
    L = side(B, s)[4]; n = max(1, round((L - .006) / pu)); f = max(1, round((h - .006) / pv)); p, q = (L - .006) / n, (h - .006) / f
    for i in range(n):
        for j in range(f): c = -L / 2 + .003 + (i + .5) * p; z0 = z + .004 + j * q + (q - wv) / 2; pan(m, r.choice(ks), B, s, c - wu / 2, c + wu / 2, z0, z0 + wv)
def curtain(m, r, B, s, z, h, pu=.020, pv=.024):
    """平整的玻璃幕墙：一格格深浅略有不同，中间细浅线"""
    L = side(B, s)[4]; n = max(1, round(L / pu)); f = max(1, round(h / pv)); p, q = L / n, h / f
    for i in range(n):
        for j in range(f):
            if r.random() < .34: pan(m, r.choice(('glassm', 'glass', 'glass', 'glassl')), B, s, -L / 2 + i * p + .002, -L / 2 + (i + 1) * p - .002, z + j * q + .002, z + (j + 1) * q - .002, .0008)
    for i in range(n + 1): c = -L / 2 + i * p; pan(m, 'glassl', B, s, c - .0018, c + .0018, z, z + h, .0014)
    for j in range(1, f, 2): pan(m, 'glassl', B, s, -L / 2, L / 2, z + j * q - .0016, z + j * q + .0016, .0014)
def strips(m, B, z, h, k='glassd', pitch=.022, wh=.011, e=.004):
    """一层一条横窗"""
    n = max(1, round(h / pitch)); p = h / n
    for s in 'SEW':
        L = side(B, s)[4]
        for i in range(n): pan(m, k, B, s, -L / 2 + e, L / 2 - e, z + (i + .5) * p - wh / 2, z + (i + .5) * p + wh / 2)

# ---------- 屋顶 ----------
def top(m, r, B, z, rim='top', floor=None, big=False):
    """平屋顶：一圈女儿墙，里面的屋面颜色不一，摆几个机房"""
    x, y, w, d = B[:4]; a = B[4] if len(B) > 4 else 0; ca, sa = math.cos(a), math.sin(a); T = lambda p, q: (x + ca * p - sa * q, y + sa * p + ca * q); floor = floor or r.choice(('top', 'white', 'white', 'white2', 'white2', 'conc', 'conc') if min(w, d) > .062 else ('white', 'white2', 'white2', 'conc', 'conc', 'conc', 'warm'))
    if big or min(w, d) > .062:
        t = .0055; h = .008; bx(m, floor, B, z, .001)
        for p, q, ww, dd in ((0, d / 2 - t / 2, w, t), (0, -d / 2 + t / 2, w, t), (w / 2 - t / 2, 0, t, d), (-w / 2 + t / 2, 0, t, d)): m.box(rim, *T(p, q), z, ww, dd, h, a)
        for i in range(r.choice((1, 2, 2, 3))): c, e = r.uniform(.14, .30) * w, r.uniform(.16, .30) * d; m.box(r.choice(('white', 'conc', 'white2', 'gap')), *T(r.uniform(-.28, .28) * w, r.uniform(-.24, .24) * d), z, c, e, r.uniform(.008, .018), a)
        if r.random() < .35:
            for i in range(3): m.box('glassm', *T((i - 1) * w * .2, -d * .3), z, w * .13, d * .12, .003, a)
    else:
        bx(m, rim, B, z, .003); m.box(floor, x, y, z + .003, w - .010, d - .010, .001, a)
        if w > .03 and r.random() < .65: m.box(r.choice(('white', 'conc', 'gap', 'gap')), *T(r.uniform(-.2, .2) * w, r.uniform(-.05, .25) * d), z, r.uniform(.009, .014), r.uniform(.008, .012), r.uniform(.009, .014), a)
def free(u0, v0, u1, v1, g=.004): return all(u1 + g < a or u0 - g > c or v1 + g < b or v0 - g > d for a, b, c, d in OCC)
def take(u, v, w, d, g=0): OCC.append((u - w / 2 - g, v - d / 2 - g, u + w / 2 + g, v + d / 2 + g))

# ---------- 高楼 ----------
def tower(m, r, u, v, w, d, h, kind, k='white', pod=.028, z=Z + .004):
    B = (u, v, w, d); take(u, v, w + pod, d + pod)
    if pod:                                                                                     # 裙楼：一圈矮的，顶上晒得到太阳
        Q = (u, v, w + pod, d + pod); ph = r.choice((.022, .030, .038)); bx(m, r.choice(('white', 'white2', 'conc')), Q, z, ph); strips(m, Q, z, ph, 'glassd', .019, .009); bx(m, r.choice(('top', 'white', 'grass')), Q, z + ph, .003, -.004)
    if kind == 'fin':                                                                           # 竖条：深玻璃芯，外面一排凸出来的浅色竖条
        bx(m, 'glassd', B, z, h - .004, -.004); [fins(m, B, s, z, h - .012, k, .0205, .0110, .009) for s in 'SEW']; bx(m, k, B, z + h - .016, .016, .010); top(m, r, (u, v, w + .010, d + .010), z + h, 'top', big=True)
    elif kind == 'band':                                                                        # 横条
        bx(m, 'glassm', B, z, h); bands(m, B, z, h, k, .0255, .0125); top(m, r, (u, v, w + .008, d + .008), z + h, 'top', big=True)
    elif kind == 'glass':
        bx(m, 'glass', B, z, h); [curtain(m, r, B, s, z, h) for s in 'SEW']; bx(m, k, B, z + h, .006, .005); top(m, r, (u, v, w + .005, d + .005), z + h + .006, k, big=True)
        for s in (-1, 1): m.box(k, u + s * w / 2, v - d / 2, z, .008, .008, h + .004)
    elif kind == 'grid':
        bx(m, k, B, z, h); [grid(m, r, B, s, z, h) for s in 'SEW']; top(m, r, B, z + h, k, big=True)
    elif kind == 'taper':                                                                       # 往上收的塔，一层层横条
        n = max(8, round(h / .026)); p = h / n
        for i in range(n): f = 1 - .52 * (i / n) ** 1.25; m.box('glassd', u, v, z + i * p, w * f - .006, d * f - .006, p); m.box(k, u, v, z + (i + 1) * p - .012, w * f, d * f, .012)
        m.box('gap', u, v, z + h, w * .3, d * .3, .018)
    elif kind == 'frame':                                                                       # 深玻璃，外面套一个厚白框，下半截几根白条
        bx(m, 'glassd', B, z, h, -.004); F = (u, v, w, d); [pan(m, k, F, 'S', a, b, z, z + h, .010) for a, b in ((-w / 2, -w / 2 + .012), (w / 2 - .016, w / 2))]; pan(m, k, F, 'S', -w / 2, w / 2, z + h - .030, z + h, .010); pan(m, k, F, 'S', -w / 2, w / 2, z + h * .36, z + h * .36 + .016, .012); [bx(m, k, (u + q * (w / 2 - .003), v, .008, d), z, h) for q in (-1, 1)]
        for i in range(3): c = (i - 1) * w * .24; pan(m, k, F, 'S', c - .004, c + .004, z, z + h * .36, .008)
        for i in range(1, max(2, round(h * .6 / .034))): pan(m, 'glassm', F, 'S', -w / 2 + .012, w / 2 - .016, z + h * .36 + .010 + i * .034, z + h * .36 + .015 + i * .034, .0004)
        top(m, r, (u, v - .003, w + .002, d + .012), z + h, 'top', big=True)
    elif kind == 'cyl':
        R = w / 2; m.prism('glassd', poly(20, R - .003, 0, u, v), z, z + h)
        for i in range(20):
            a = i * math.pi / 10
            if math.sin(a) < .4: m.box(k, u + R * math.cos(a), v + R * math.sin(a), z, .007, .0075, h, a)
        for f in (.34, .67): m.prism(k, poly(20, R + .004, 0, u, v), z + h * f, z + h * f + .008)
        m.prism(k, poly(20, R + .006, 0, u, v), z + h, z + h + .016); m.prism('white2', poly(20, R - .003, 0, u, v), z + h + .016, z + h + .017); m.box('conc', u, v + .004, z + h + .016, w * .34, w * .26, .014)
    elif kind == 'horn':                                                                        # 双层方楼，顶上两根小角
        bx(m, 'glassd', B, z, h * .84); L = (u - w * .24, v, w * .5, d); bands(m, L, z, h * .84, k, .0235, .0125, .008); R = (u + w * .25, v, w * .5, d); fins(m, R, 'S', z, h * .84, k, .0165, .0080, .006); fins(m, R, 'E', z, h * .84, k, .0165, .0080, .006); top(m, r, (u, v, w + .008, d + .008), z + h * .84, 'top', big=True)
        U = (u - w * .06, v + d * .04, w * .74, d * .74); bx(m, 'glassd', U, z + h * .84, h * .16); bands(m, U, z + h * .84, h * .16, k, .022, .012, .006); bx(m, 'top', U, z + h, .005, .006)
        for s in (-1, 1): m.box('top', U[0] + s * U[2] * .44, U[1] - U[3] * .3, z + h, .0095, .0095, .050, 0, .55)
    elif kind == 'cut':                                                                         # 斜切顶
        q = h * .80; bx(m, 'glassm', B, z, q); fins(m, B, 'S', z, q, k, .024, .0075, .006); [curtain(m, r, B, s, z, q) for s in 'EW']; W, D = w / 2 + .003, d / 2 + .003; t = z + q; e = h * .20; m.box(k, u, v, t - .008, w + .008, d + .008, .008)
        m.add(k, [(u - W, v - D, t), (u + W, v - D, t), (u + W, v + D, t), (u - W, v + D, t), (u - W, v - D, t + .006), (u + W, v - D, t + e), (u + W, v + D, t + e), (u - W, v + D, t + .006)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        m.add('top', [(u - W, v - D, t + .006), (u + W, v - D, t + e), (u + W, v + D, t + e), (u - W, v + D, t + .006)], [(0, 1, 2, 3)])
        for i in range(3): f = (i + 1) / 4; pan(m, 'glassd', (u, v, 2 * W, 2 * D), 'S', -W + 2 * W * f - .006, -W + 2 * W * f + .010, t + .004, t + .004 + e * f * .8)
def hero(m, r):
    """最高那栋：扁方塔，左边整面竖条，右边一片平整玻璃，底下架空的裙座"""
    u, v, z = .085, .235, Z + .004; w, d, h = .180, .110, .730; B = (u, v, w, d); take(u + .035, v - .01, .275, .165); bx(m, 'dark', (u, v + .004, w, d - .008), z, h - .006); n = 8; p = w / n
    for i in range(n + 1): c = -w / 2 + i * p; pan(m, 'top' if i % 2 == 0 else 'white', B, 'S', c - .0062, c + .0062, z + .052, z + h, .019)
    for s in 'EW': fins(m, B, s, z + .05, h - .05, 'white', .024, .011, .008)
    bx(m, 'white', (u, v - .004, w + .012, d + .022), z + h, .012); top(m, r, (u, v - .004, w + .012, d + .022), z + h + .012, 'top', 'white2', True); m.box('white', u - .02, v + .01, z + h + .012, .070, .044, .022); m.box('dark', u + .045, v + .01, z + h + .012, .030, .034, .014)
    G = (u + w / 2 + .037, v + .010, .066, d - .012); bx(m, 'glass', G, z, h - .055); [curtain(m, r, G, s, z, h - .055, .0165, .0215) for s in 'SE']; bx(m, 'white', G, z + h - .055, .008, .006); top(m, r, (G[0], G[1], G[2] + .006, G[3] + .006), z + h - .047, 'top', big=True)
    for i in range(3):                                                                          # 玻璃脚下的橙色菱格架
        for s in (-1, 1): c = G[0] + (i - 1) * .017; m.beam('orange', (c - s * .017, G[1] - G[3] / 2 - .004, z + .055), (c + s * .017, G[1] - G[3] / 2 - .004, z + .115), .004, .0045)
    bx(m, 'glassd', (u, v - .006, w - .02, d - .01), z, .045); m.box('top', u, v - .022, z + .040, w + .040, d + .058, .012)                      # 裙座：一块厚檐板，下面一排柱子
    for i in range(8): m.box('white', u - w / 2 + (i + .5) * w / 8, v - d / 2 - .040, z, .008, .008, .040)
    m.box('walk', u + .035, v - .01, Z, .285, .175, .0042)

# ---------- 主街边的怪盒子 ----------
def pleat(m, r):
    """白色褶子楼：一根根斜着张开的白肋，上窄下宽，像拉开的手风琴"""
    u, v, z = -.452, .040, Z + .004; w, d, h = .276, .130, .168; take(u, v - .030, w + .070, d + .090); m.box('stone', u, v - .036, Z, w + .075, d + .090, .0046)
    bx(m, 'white', (u, v, w, d), z, h); y = v - d / 2; n = 18; p = w / n; x0, x1 = u - w / 2, u + w / 2; m.add('fold', [(x0 - .040, y - .036, z), (x1, y - .024, z), (x1, y - .002, z + h - .003), (x0, y - .002, z + h - .003), (x0 - .040, y, z), (x1, y, z)], [(0, 1, 2, 3), (1, 5, 2), (4, 0, 3)])
    for i in range(n):
        f = (i + .5) / n; xt = u - w / 2 + f * w; g, e = i // 6, i % 6 - 2.5; xt -= e * .0020; xb = xt - .042 * (1 - f) + e * .0062 + (.004, -.002, .000)[g]; o0 = .034 + .018 * (1 - f) + .012 * (i % 2); o1 = .004 + .007 * (i % 2); zt = z + h + .003 + .011 * (i % 2) - .022 * (1 - f) ** 2; a, b = p * .40, p * .33
        V = [(xb - a, y - o0, z), (xb + a, y - o0, z), (xt + b, y - o1, zt), (xt - b, y - o1, zt), (xb - a, y, z), (xb + a, y, z), (xt + b, y + .004, zt), (xt - b, y + .004, zt)]; m.add('top', V, [(0, 1, 2, 3), (3, 2, 6, 7)]); m.add('white', V, [(4, 0, 3, 7), (1, 5, 6, 2)])
    for i in range(6):                                                                          # 西边那面墙也打褶
        q = v - d / 2 + (i + .5) * d / 6; x0 = u - w / 2; m.add('white', [(x0 - .046, q - .008, z), (x0 - .046, q + .008, z), (x0 - .002, q + .008, z + h), (x0 - .002, q - .008, z + h), (x0, q - .008, z), (x0, q + .008, z)], [(1, 0, 3, 2), (0, 4, 3), (5, 1, 2)])
    top(m, r, (u, v, w, d), z + h, 'top', 'top', True); H = (u + .045, v + .025, w * .62, d * .52); bx(m, 'white', H, z + h, .036); top(m, r, H, z + h + .036, 'top', 'white', True)                         # 后面高出来的一段
    for i in range(4): m.box('glassm', u - w * .34 + i * .022, v + .012, z + h + .001, .010, d * .55, .005)
    m.box('brown', u + w / 2 + .011, v - d / 2 + .022, z, .022, .064, h - .012); m.box('white', u + w / 2 + .011, v + .027, z, .022, .070, h - .004)                                    # 东头一条橙褐色的门厅
def stack(m, r):
    """叠片方盒子：大方板一层压一层，凹凸不齐；东头收成深色加一片橙褐木色"""
    u, v, z = -.224, .034, Z + .004; w, d, h = .124, .124, .132; take(u + .012, v - .020, w + .044, d + .070); m.box('stone', u + .01, v - .020, Z, w + .055, d + .066, .0046); B = (u, v, w, d); bx(m, 'fold', B, z, h)
    Zs = [.010, .040, .074, .106, h + .006]
    for j in range(4):
        x = -w / 2 - .004; i = 0
        while x < w / 2 - .004:
            q = r.choice((.024, .031, .040)); q = q if w / 2 - x - q > .014 else w / 2 + .004 - x; lv = (i * 2 + j + r.randint(0, 1)) % 3; e = (.003, .010, .017)[lv]; b = r.uniform(-.005, .006); pan(m, ('white2', 'white', 'top')[lv], B, 'S', x + .0008, x + q - .0034, z + Zs[j] + b, z + Zs[j + 1] + b - .0034 + (r.uniform(0, .010) if j == 3 else 0), e); x += q; i += 1
        for i in range(4): c = -d / 2 + i * d / 4; pan(m, r.choice(('white', 'top')), B, 'W', c, c + d / 4 - .003, z + Zs[j], z + Zs[j + 1] - .003, r.choice((.003, .012)))
    top(m, r, B, z + h, 'top', 'top', True); m.box('white', u - .02, v + .020, z + h, .055, .050, .016)
    E = (u + w / 2 + .019, v + .004, .038, d - .010); bx(m, 'dark', E, z, h + .002); pan(m, 'brown', E, 'S', -.014, .015, z + .044, z + h - .008, .003); pan(m, 'orange', E, 'S', -.014, .001, z + .074, z + h - .008, .0042); pan(m, 'brown', E, 'E', -.05, .05, z + .044, z + h - .010, .003); bx(m, 'conc', E, z + h + .002, .003)
def shell(m, r):
    """两座盒子背后：斜顶的白方楼（墙上一格格错开的方板），和一座矮圆鼓楼"""
    u, v, z = -.255, .232, Z + .004; w, d = .190, .100; h0, h1 = .128, .200; take(u, v, w + .02, d + .02); W, D = w / 2, d / 2
    m.add('white2', [(u - W, v - D, z), (u + W, v - D, z), (u + W, v + D, z), (u - W, v + D, z), (u - W, v - D, z + h0), (u + W, v - D, z + h1), (u + W, v + D, z + h1), (u - W, v + D, z + h0)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); m.add('top', [(u - W, v - D, z + h0), (u + W, v - D, z + h1), (u + W, v + D, z + h1), (u - W, v + D, z + h0)], [(0, 1, 2, 3)])
    for i in range(9):
        c = -W + (i + .5) * w / 9; t = h0 + (h1 - h0) * (c + W) / w
        for j in range(8):
            if (j + 1) * .022 + (i % 2) * .008 < t - .004: q = .006 + j * .022 + (i % 2) * .008; pan(m, 'top' if (i + j) % 3 else 'white', (u, v, w, d), 'S', c - .0072, c + .0072, z + q, z + q + .013, .0035)
    for i in range(3): f = .22 + i * .24; m.beam('glassd', (u - W + w * f, v + D * .7, z + h0 + (h1 - h0) * f + .001), (u - W + w * f, v - D * .7, z + h0 + (h1 - h0) * f + .001), .014, .003)
    x, y, R = -.452, .235, .062; take(x, y, 2 * R + .02, 2 * R + .02); m.prism('gap', poly(22, R - .004, 0, x, y), z, z + .165)
    for i in range(22):
        a = i * math.pi / 11
        if math.sin(a) < .5: m.box('top', x + R * math.cos(a), y + R * math.sin(a), z, .009, .0085, .168, a)
    m.prism('white', poly(22, R + .004, 0, x, y), z + .165, z + .177); m.prism('white2', poly(22, R - .006, 0, x, y), z + .177, z + .178); m.prism('white', poly(12, R * .45, 0, x, y), z + .177, z + .192)
def twin(m, r):
    """方格窗双拼楼：几个高低不同的方块并在一起，暖灰墙、密密的小方窗"""
    z = Z + .004; take(-.468, .600, .250, .120)
    for u, v, w, d, h in ((-.533, .592, .098, .092, .375), (-.446, .606, .078, .100, .440), (-.381, .600, .054, .080, .360)):
        B = (u, v, w, d); bx(m, 'warm', B, z, h); [grid(m, r, B, s, z, h, .0162, .0205, .0098, .0125) for s in 'SEW']; top(m, r, B, z + h, 'white', 'warm', True)
        for f in (.33, .66, 1): bx(m, 'white', B, z + h * f - .004, .005, .005)
    m.box('white', -.558, .592, z + .375, .040, .092, .016); m.box('white', -.428, .606, z + .440, .034, .100, .014)                                                       # 女儿墙一段高一段低
def louver(m, r):
    """层层横百叶的台阶大楼"""
    u, v, z = .315, .055, Z + .004; w = .130; take(u, v, w + .02, .165)
    for i in range(7): q = v - .075 + i * .0105; dd = v + .078 - q; m.box('dark', u, q + dd / 2 + .004, z + i * .0165, w - .006, dd - .008, .0165); m.box('top' if i % 2 else 'white', u, q + dd / 2, z + i * .0165 + .007, w, dd, .0085)
    top(m, r, (u, v + .036, w, .084), z + .1155, 'top', 'white', True)
def tent(m, x, y, R, h, n=6, a=.3):
    z = Z + .004
    for q0, q1, z0, z1 in ((1, .45, .28, .50), (.45, .06, .50, 1)): P = poly(n, R * q0, a, x, y); m.prism('top', P, z + h * z0, z + h * z1, q1 / q0)
    m.prism('gap', poly(n, R * .7, a, x, y), z, z + h * .3)
def pebble(m, x, y, a, b, h):
    z = Z + .005
    for f0, f1, z0, z1 in ((.78, 1, 0, .35), (1, .86, .35, .72), (.86, .45, .72, 1)): m.prism('top', [(x + a * f0 * math.cos(t * math.pi / 6), y + b * f0 * math.sin(t * math.pi / 6)) for t in range(12)], z + h * z0, z + h * z1, f1 / f0)
def tree(m, r, x, y, s=1, z=Z + .004): R = .0080 * s * r.uniform(.8, 1.2); m.prism(r.choice(('tree', 'tree', 'tree2')), poly(5, R, r.random(), x, y), z + .003, z + .008 * s, 1.0); m.prism(r.choice(('tree', 'tree2')), poly(6, R, r.random(), x, y), z + .008 * s, z + .017 * s, .45)
def planter(m, r, x, y, w, d): m.box('top', x, y, Z + .004, w, d, .008); m.box('tree2', x, y, Z + .012, w - .007, d - .007, .006); take(x, y, w, d)
def plaza(m, r):
    """塔前的浅石板广场：圆角，花池，两块大卵石"""
    m.prism('stone', rrect(.075, .035, .285, .175, .045), Z, Z + .0052); take(.075, .035, .285, .175)
    m.prism('white2', rrect(.055, .020, .170, .110, .035), Z + .005, Z + .0066); pebble(m, .020, .030, .021, .013, .014); pebble(m, .080, .000, .015, .010, .010)
    for x, y, w, d in ((-.030, .100, .060, .012), (.055, .100, .060, .012), (.150, .095, .050, .012), (-.050, -.030, .012, .050), (.10, -.040, .060, .012), (.185, .050, .012, .060)): planter(m, r, x, y, w, d)
    for x, y, R, h in ((.150, .050, .030, .040), (.180, .008, .026, .034), (.128, .000, .022, .030)): tent(m, x, y, R, h)
def diamond(m, r):
    """菱格大方块：墙面一格格四棱锥，顶上立一片弧形白鳍；西边挨着一片刀一样的细长三角尖片。放在东北，西北角那边会压着麦哲伦的头像"""
    u, v, z = .682, .440, Z + .004; w, d, h = .136, .110, .245; take(u, v, w + .02, d + .02); B = (u, v, w, d); bx(m, 'gap', B, z, h)
    for s, n in (('S', 5), ('E', 4), ('W', 4)):
        x, y, t, nn, L = side(B, s); c = L / n
        for i in range(n):
            for j in range(6):
                q = h * .86 / 6; a = -L / 2 + i * c; z0 = z + h * .10 + j * q; P = lambda e, o, zz: (x + t[0] * e + nn[0] * o, y + t[1] * e + nn[1] * o, zz); V = [P(a + .002, .001, z0 + .002), P(a + c - .002, .001, z0 + .002), P(a + c - .002, .001, z0 + q - .002), P(a + .002, .001, z0 + q - .002), P(a + c / 2, .011, z0 + q / 2)]
                m.add('top', V, [(2, 3, 4)]); m.add('white', V, [(3, 0, 4)]); m.add('conc', V, [(1, 2, 4)]); m.add('glassm', V, [(0, 1, 4)])
    bx(m, 'white', B, z + h - .006, .008, .008); top(m, r, (u, v, w + .008, d + .008), z + h + .002, 'top', 'white2', True)
    n = 9; F = [(u - .050 + .100 * (i / n), .165 * (1 - (i / n) ** 1.7) + .018) for i in range(n + 1)]                                              # 弧形白鳍
    for (a, p), (b, q) in zip(F, F[1:]): t = z + h; y0, y1 = v + .010, v + .026; m.add('top', [(a, y0, t), (b, y0, t), (b, y0, t + q), (a, y0, t + p), (a, y1, t), (b, y1, t), (b, y1, t + q), (a, y1, t + p)], [(0, 1, 2, 3), (3, 2, 6, 7), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2)])
    for i in range(5): a = u - .042 + i * .015; m.box('gap', a, v + .009, z + h + .012, .005, .003, .132 * (1 - ((a - u + .05) / .1) ** 1.7))
    x, y, H = .588, .440, .560; take(x, y, .052, .06); m.add('white', [(x - .026, y - .020, z), (x + .022, y - .020, z), (x + .022, y + .022, z), (x - .026, y + .022, z), (x + .018, y, z + H), (x + .022, y, z + H)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)])
    for i in range(8): f = (i + .7) / 14; t = .020 * (1 - f) + .0012; m.box('gap', x + .002 + .020 * f, y - t, z + H * f, .0075, .003, .016)                               # 刀面上一排竖槽

# ---------- 街区 ----------
def field(u, v): return math.exp(-((u - .02) / .50) ** 2 - ((v - .46) / .26) ** 2)
def small(m, r, B, h):
    """一栋矮楼：平顶、直边，墙上横窗或竖条"""
    k = r.choices(('white', 'top', 'white2', 'conc', 'warm', 'glass'), (5, 1.2, 1.7, 1.2, 1.5, .8))[0]; z = Z + .004; q = r.random()
    if k == 'glass': bx(m, 'glassm', B, z, h); fins(m, B, 'S', z, h, 'white2', .017, .005, .003); bx(m, 'white', B, z + h - .001, .005, .004); top(m, r, B, z + h + .004); return
    if h > .05 and q < .30: bx(m, 'glassd', B, z, h, -.004); [fins(m, B, s, z, h, k, .0165, .0085, .004) for s in 'SEW']; bx(m, k, B, z + h - .007, .007, .003)
    elif h > .05 and q < .55: bx(m, 'glassm', B, z, h, -.003); bands(m, B, z, h, k, .021, .0115, .003)
    elif h > .038 and q < .75: bx(m, k, B, z, h); [grid(m, r, B, s, z, h, .0165, .0205, .0092, .0115) for s in 'SEW']
    else: bx(m, k, B, z, h); strips(m, B, z, h, pitch=.020, wh=.0095)
    top(m, r, B, z + h, 'top' if k in ('white', 'top') else k)
def fill(m, r, P, a=0, mode=None):
    """一个街区。rows 小楼背靠背排；bars 一条条平行的长楼；court 围着院子一圈；mids 几栋中等的楼。高低看离塔群多远"""
    ca, sa = math.cos(a), math.sin(a); Q = [(x * ca + y * sa, -x * sa + y * ca) for x, y in P]; v0, v1 = min(q[1] for q in Q), max(q[1] for q in Q); u0, u1 = min(q[0] for q in Q), max(q[0] for q in Q); W, D = u1 - u0, v1 - v0
    at = lambda c, e: (c * ca - e * sa, c * sa + e * ca); f0 = field(*mid(P)); whole = lambda c, e, w, d: all(inside(at(c + s * w * .495, e + t * d * .495), P) for s in (-1, 1) for t in (-1, 1))
    def put(c, e, w, d, h, g=.0045):
        """放得下就盖楼，放不下就缩，再不行种一棵树"""
        w -= g; d -= g; x, y = at(c, e)
        for k in (1, .72, .5):
            W1, D1 = w * k, d * k; R = max(W1, D1) / 2 if a else 0
            if min(W1, D1) > .011 and whole(c, e, W1, D1) and free(x - (R or W1 / 2), y - (R or D1 / 2), x + (R or W1 / 2), y + (R or D1 / 2), .003): small(m, r, (x, y, W1, D1, a) if a else (x, y, W1, D1), h); return
        if inside((x, y), P) and free(x - .008, y - .008, x + .008, y + .008) and r.random() < .7: tree(m, r, x, y)
    slim = area(P) < .72 * W * D
    mode = mode or ('rows' if slim else None) or (r.choices(('mids', 'court', 'rows'), (6, 2, 3))[0] if f0 > .22 else r.choices(('rows', 'bars', 'court', 'mids', 'hall'), (4, 1.4, 2.2, 2.6, 2.6))[0])
    if min(W, D) < .075 and mode == 'court': mode = 'rows'
    if mode == 'hall':
        k = 2 if W > .115 else 1; w = W / k - .006
        for i in range(k):
            c, e = u0 + (i + .5) * W / k, (v0 + v1) / 2; x, y = at(c, e); dd = D - .006
            if not (whole(c, e, w, dd) and free(x - w / 2, y - dd / 2, x + w / 2, y + dd / 2)): mode = 'rows'; continue
            h = r.uniform(.030, .050); B = (x, y, w, dd, a); K = r.choice(('white', 'white', 'top', 'warm')); bx(m, K, B, Z + .004, h); strips(m, B, Z + .004, h, pitch=.022, wh=.011); zz = Z + .004 + h; bx(m, 'white', B, zz, .001); [m.box('top', *at(c + p * (w / 2 - .003), e), zz, .006, dd, .006, a) for p in (-1, 1)]; [m.box('top', *at(c, e + p * (dd / 2 - .003)), zz, w, .006, .006, a) for p in (-1, 1)]
            q = r.random(); n = max(2, round(w / .020))
            if q < .5: [m.box('glassm', *at(c - w * .38 + j * w * .76 / (n - 1), e - dd * .06), zz, .0075, dd * .62, .0045, a) for j in range(n)]
            elif q < .8: m.box(K, *at(c - w * .14, e + dd * .12), zz, w * .46, dd * .46, .022, a); m.box('top', *at(c - w * .14, e + dd * .12), zz + .022, w * .48, dd * .48, .003, a); [m.box('conc', *at(c + w * .28, e - dd * .25 + j * .017), zz, .015, .009, .008, a) for j in range(3)]
            else: m.box('grass', *at(c, e), zz, w * .72, dd * .60, .003, a); m.box('orange', *at(c + w * .26, e + dd * .36), zz, w * .26, .010, .012, a)
        if mode == 'hall': return
    if mode == 'court':
        t = .022; h = .020 + .016 * r.random() + f0 * .06; n = max(1, round(W / .029)); q = W / n; m.prism('grass', [at(u0 + t, v0 + t), at(u1 - t, v0 + t), at(u1 - t, v1 - t), at(u0 + t, v1 - t)], Z + .003, Z + .0052) if whole((u0 + u1) / 2, (v0 + v1) / 2, W - 2 * t, D - 2 * t) and free(u0, v0, u1, v1) else None
        for i in range(n): [put(u0 + (i + .5) * q, e, q, t, h * r.uniform(.75, 1.3), .003) for e in (v0 + t / 2, v1 - t / 2)]
        n = max(1, round((D - 2 * t) / .029)); q = (D - 2 * t) / n
        for i in range(n): [put(c, v0 + t + (i + .5) * q, t, q, h * r.uniform(.75, 1.3), .003) for c in (u0 + t / 2, u1 - t / 2)]
        for i in range(int((W - 2 * t) * (D - 2 * t) * 2600)): x, y = at(r.uniform(u0 + t + .008, u1 - t - .008), r.uniform(v0 + t + .008, v1 - t - .008)); inside((x, y), P) and free(x - .008, y - .008, x + .008, y + .008) and tree(m, r, x, y, .9)
    elif mode == 'bars':
        n = max(1, round(D / .031)); q = D / n; h = r.uniform(.022, .036) + f0 * .05; k = max(1, round(W / .070))
        for j in range(n):
            for i in range(k): put(u0 + (i + .5) * W / k, v0 + (j + .5) * q, W / k, q * .62, h * r.choice((1, 1, 1.25)))
    elif mode == 'mids':
        n, k = max(1, round(D / .049)), max(1, round(W / .050))
        for j in range(n):
            for i in range(k):
                c, e = u0 + (i + .5) * W / k, v0 + (j + .5) * D / n; f = field(*at(c, e)); h = r.choice((r.uniform(.040, .070), r.uniform(.050, .085), r.uniform(.085, .135))) + f * r.uniform(.04, .13)
                if r.random() < .30: [put(c + (s - .5) * W / k / 2, e, W / k / 2, D / n, h * r.uniform(.35, .75)) for s in (0, 1)]
                else: put(c, e, W / k * r.uniform(.78, .98), D / n * r.uniform(.78, .98), h)
    else:
        n = max(1, round(D / .0245)); q = D / n; tall = r.random() < .6
        for j in range(n):
            u = u0
            while u < u1 - .012:
                w = .0245 * r.choice((.72, .85, 1, 1, 1.3, 1.7)); w = w if u1 - u - w > .014 else u1 - u; f = field(*at(u + w / 2, v0 + (j + .5) * q)); h = r.uniform(.015, .034) + f * r.uniform(.02, .07)
                if tall and r.random() < .10: h += r.uniform(.025, .045)
                put(u + w / 2, v0 + (j + .5) * q, w, q, h, .0034); u += w
def park(m, r, P):
    m.prism('grass', inset(P, .005), Z + .003, Z + .0055); x0, y0 = min(p[0] for p in P), min(p[1] for p in P); x1, y1 = max(p[0] for p in P), max(p[1] for p in P); c = mid(P); I = inset(P, .014)
    m.beam('stone', (x0 + .01, c[1] - .02, Z + .0045), (x1 - .01, c[1] + .015, Z + .0045), .010, .002); m.prism('stone', poly(14, .020, 0, *c), Z + .004, Z + .0068); m.prism('glass', poly(14, .013, 0, *c), Z + .006, Z + .0076)
    for i in range(int(area(P) * 4200)):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if inside((x, y), I) and math.hypot(x - c[0], y - c[1]) > .032: tree(m, r, x, y, r.uniform(.9, 1.3))
def parking(m, r, P):
    m.prism('road2', inset(P, .004), Z + .003, Z + .005); I = inset(P, .012); x0, y0 = min(p[0] for p in P), min(p[1] for p in P); x1, y1 = max(p[0] for p in P), max(p[1] for p in P); y = y0 + .02; j = 0
    while y < y1 - .01:
        x = x0 + .012
        while x < x1 - .008:
            if inside((x, y), I) and r.random() < .74: m.box(r.choice(('top', 'white2', 'conc', 'conc', 'gap', 'dark', 'glassm', 'orange' if r.random() < .3 else 'white2')), x, y, Z + .005, .0062, .0115, .0050)
            x += .0104
        y += .0165 if j % 2 == 0 else .025; j += 1
def square(m, r, P):
    """主街西边、两座怪盒子对面的广场：浅石板，圆角，花池，两块大卵石，一块橙色指路牌（主街图的近景）"""
    x0, y0 = min(p[0] for p in P), min(p[1] for p in P); x1, y1 = max(p[0] for p in P), max(p[1] for p in P); W, D = x1 - x0, y1 - y0; c, e = (x0 + x1) / 2, (y0 + y1) / 2; m.prism('stone', rrect(c, e, W - .008, D - .008, .040), Z + .003, Z + .0062); m.prism('white2', rrect(c + .012, e + .006, W * .58, D * .52, .030), Z + .006, Z + .0076)
    pebble(m, c - .012, e + .014, .024, .014, .016); pebble(m, c + .030, e - .008, .015, .010, .011)
    for x, y, w, d in ((c - W * .22, y1 - .018, W * .38, .012), (c + W * .26, y1 - .018, W * .28, .012), (x0 + .016, e - .01, .012, D * .42), (c + .01, y0 + .018, W * .5, .012)): m.box('top', x, y, Z + .005, w, d, .007); m.box('tree2', x, y, Z + .012, w - .006, d - .006, .006)
    m.box('orange', x1 - .022, y0 + .034, Z + .005, .012, .006, .020); m.box('dark', x0 + .040, y0 + .040, Z + .005, .030, .020, .014); m.box('top', x0 + .040, y0 + .040, Z + .019, .036, .026, .003)
def road(m, p, q, w, dash=True, k='line'):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L / .042)
    for i in range(n if dash else 0): f, g = (i + .25) / n, (i + .75) / n; m.beam(k, (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, Z + .001), (p[0] + (q[0] - p[0]) * g, p[1] + (q[1] - p[1]) * g, Z + .001), .0062, .0012)

# ---------- 底盘 ----------
PLATES = {'C': [(-.625, -.165), (.365, -.165), (.405, .470), (-.645, .505)], 'N': [(-.645, .505), (.405, .470), (.350, .745), (.070, .865), (-.450, .850), (-.650, .720)], 'W': [(-1.02, -.42), (-.645, -.45), (-.625, -.165), (-.645, .505), (-.860, .480), (-1.01, .170)],
          'E': [(.365, -.165), (.640, -.165), (.955, -.165), (1.0, .330), (.830, .600), (.410, .575)], 'S': [(-.625, -.165), (-.665, -.610), (-.520, -.745), (.045, -.795), (.060, -.165)], 'D': [(.060, -.165), (.050, -.715), (.440, -.715), (.665, -.520), (.640, -.165)], 'F': [(.640, -.165), (.660, -.440), (.860, -.390), (.955, -.165)]}
def hull(m, r, P, tracks=True):
    m.prism('hull', inset(P, .030), -.3, .050); m.prism('edge', P, .046, Z - .010); m.prism('road', inset(P, .003), Z - .010, Z)
    n = len(P)
    for p, q in edges(P):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); t = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); nn = (t[1], -t[0]); a = math.atan2(t[1], t[0]); I = lambda x, y, e: (x - nn[0] * e, y - nn[1] * e)
        m.prism('white2', [p, q, I(*q, .0085), I(*p, .0085)], Z - .010, Z + .0052)                    # 一圈亮的护栏边
        if nn[1] > .35: continue
        k = max(1, int(L / .030))
        for i in range(k): f = (i + .5) / k; m.box('rib', p[0] + (q[0] - p[0]) * f + nn[0] * .001, p[1] + (q[1] - p[1]) * f + nn[1] * .001, .044, .009, .008, .022, a)
        outer = all(not inside((p[0] + (q[0] - p[0]) * f + nn[0] * .05, p[1] + (q[1] - p[1]) * f + nn[1] * .05), O) for O in PLATES.values() for f in (.3, .7))
        if not outer or L < .1: continue
        k = max(1, int((L - .02) / .098)); s = (L - .02) / k                                        # 履带：一节节跑道形的，外侧露出轮子
        for i in range(k):
            c = .01 + (i + .5) * s; W = s - .020; H = .046; R = H / 2; z0 = -.004; o0, o1 = -.030, .016; S = [(W / 2 - R + R * math.cos(b), R + R * math.sin(b)) for b in [-math.pi / 2 + j * math.pi / 6 for j in range(7)]] + [(-W / 2 + R + R * math.cos(b), R + R * math.sin(b)) for b in [math.pi / 2 + j * math.pi / 6 for j in range(7)]]; N = len(S)
            T = lambda e, zz, o: (p[0] + t[0] * (c + e) + nn[0] * o, p[1] + t[1] * (c + e) + nn[1] * o, z0 + zz); m.add('track', [T(e, zz, o1) for e, zz in S] + [T(e, zz, o0) for e, zz in S], [tuple(range(N))] + [((j + 1) % N, j, N + j, N + (j + 1) % N) for j in range(N)])
            g = max(2, round((W - H) / .026)) + 1
            for j in range(g): e = -W / 2 + R + (W - 2 * R) * j / (g - 1); m.add('wheel', [T(e + .0115 * math.cos(b * math.pi / 4 + .39), R + .0115 * math.sin(b * math.pi / 4 + .39), o1 + .001) for b in range(8)], [tuple(range(8))])
            m.box('rib', p[0] + t[0] * c + nn[0] * .004, p[1] + t[1] * c + nn[1] * .004, H - .004, W * .5, .020, .010, a)

# ---------- 总装 ----------
TOWERS = [(-.030, .405, .085, .080, .520, 'fin', 'white2'), (.070, .405, .072, .074, .430, 'glass', 'white'), (.172, .405, .084, .080, .480, 'horn', 'white'), (.328, .405, .090, .086, .520, 'fin', 'bronze'), (.316, .235, .076, .080, .250, 'grid', 'warm'),
          (-.560, .405, .075, .070, .240, 'band', 'white'), (-.455, .405, .070, .070, .310, 'fin', 'white'), (-.305, .405, .082, .074, .330, 'frame', 'white'), (-.205, .405, .070, .070, .270, 'cut', 'white'),
          (-.285, .585, .084, .084, .400, 'cyl', 'warm'), (-.186, .585, .072, .080, .360, 'horn', 'white'), (-.050, .590, .080, .080, .410, 'taper', 'white'), (.050, .585, .074, .074, .330, 'fin', 'white'), (.165, .585, .080, .080, .390, 'band', 'white'), (.272, .580, .080, .078, .350, 'frame', 'white'),
          (-.560, .745, .070, .066, .200, 'grid', 'white2'), (-.450, .755, .070, .070, .260, 'band', 'white'), (-.290, .755, .064, .070, .230, 'fin', 'white'), (-.190, .755, .070, .070, .280, 'cyl', 'white'), (-.040, .760, .074, .070, .270, 'cut', 'white'), (.060, .765, .070, .070, .230, 'grid', 'warm'), (.170, .760, .070, .066, .270, 'glass', 'white'), (.275, .720, .070, .066, .220, 'fin', 'white'),
          (.475, .405, .090, .084, .420, 'horn', 'white'), (.475, .510, .070, .060, .300, 'grid', 'warm'), (-.795, .255, .080, .080, .270, 'cyl', 'white'), (-.700, .255, .070, .070, .230, 'band', 'white'), (-.915, .250, .060, .070, .160, 'fin', 'bronze'), (.830, .420, .070, .070, .210, 'taper', 'white'),
          (.440, .225, .070, .070, .290, 'cut', 'white'), (.625, .225, .078, .070, .230, 'frame', 'white'), (.712, .225, .064, .064, .150, 'grid', 'warm'), (.840, .220, .070, .070, .150, 'fin', 'bronze'),
          (-.720, .425, .074, .070, .290, 'taper', 'white'), (-.810, .420, .064, .060, .200, 'frame', 'white'), (-.715, .065, .070, .070, .180, 'glass', 'white'), (-.910, .050, .066, .070, .130, 'glass', 'white'), (-.560, -.255, .074, .070, .140, 'fin', 'white'), (.170, -.480, .064, .064, .110, 'cyl', 'white')]
def auto(P, w=.011, big=.125):
    """大块再切成小街区"""
    for ax in (0, 1):
        a, b = min(p[ax] for p in P), max(p[ax] for p in P)
        if b - a > big: c = (a + b) / 2; return [q for Q in cut([P], (c, c), 90 if ax == 0 else 0, w) for q in auto(Q, w, big)]
    return [P]
def cars(m, r, p, q, off, n):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); t = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); a = math.atan2(t[1], t[0])
    for i in range(n): f = (i + r.uniform(.2, .8)) / n * L; s = r.choice((-1, 1)); m.box(r.choice(('top', 'top', 'white', 'dark', 'glassm', 'orange')), p[0] + t[0] * f - t[1] * s * off, p[1] + t[1] * f + t[0] * s * off, Z + .001, .0135, .0072, .0065, a)
def build(m):
    del OCC[:]; r = random.Random(29); I = {k: inset(P, .0125) for k, P in PLATES.items()}
    for P in I.values(): hull(m, r, P)
    hero(m, r); pleat(m, r); stack(m, r); shell(m, r); twin(m, r); louver(m, r); diamond(m, r)
    for t in TOWERS: tower(m, r, *t)
    plaza(m, r)
    for x, y, R, h in ((-.700, -.030, .030, .040), (-.735, -.040, .024, .032), (-.672, -.052, .022, .030), (-.245, -.625, .030, .040), (-.210, -.645, .024, .032), (-.262, -.668, .024, .032), (-.215, -.690, .020, .027)):
        tent(m, x, y, R, h); take(x, y, 1.8 * R, 1.8 * R)
    K = {k: [inset(P, .014)] for k, P in I.items()}; M0 = -.120
    def st(k, *c):
        for q in c: K[k] = cut(K[k], *q)
    st('C', ((M0, 0), 90, .062), ((0, -.105), 0, .056), ((0, .145), 0, .015, lambda u, v: u < M0 and v > -.05), ((0, .319), 0, .015, lambda u, v: u < M0 and v > 0), ((-.362, 0), 90, .014, lambda u, v: u < M0 and v > .15), ((0, .336), 0, .015, lambda u, v: u > M0 and v > 0), ((.246, 0), 90, .014, lambda u, v: u > M0 and v > -.05), ((0, .150), 0, .016, lambda u, v: u > .25 and v > 0))
    st('N', ((M0, 0), 90, .040), ((-.342, 0), 90, .014), ((.108, 0), 90, .014), ((0, .668), 0, .015))
    st('W', ((0, -.105), 0, .056), ((-.862, 0), 90, .014), ((0, .150), 0, .015), ((0, .355), 0, .014), ((0, -.280), 0, .015))
    st('E', ((0, -.105), 0, .056), ((.555, 0), 90, .017), ((.760, 0), 90, .017), ((0, .125), 0, .015), ((0, .330), 0, .015))
    st('S', ((M0, 0), 90, .062), ((0, -.375), 0, .018), ((0, -.570), 0, .015), ((-.300, 0), 90, .015), ((-.480, 0), 90, .015))
    st('D', ((.075, -.190), -40, .052), ((0, -.590), 0, .014), ((0, -.370), 0, .015, lambda u, v: v < -.20), ((.270, 0), 90, .015), ((.465, 0), 90, .014))
    st('F', ((0, -.300), 0, .014), ((.800, 0), 90, .014))
    for k, L in K.items():
        for P in L:
            hit = lambda *q: any(inside(a, P) for a in q)
            if hit((.36, -.52), (-.21, -.47), (.86, .03)): m.prism('walk', P, Z, Z + .004); park(m, r, P); continue
            if hit((.36, -.27), (-.40, -.66)): m.prism('walk', P, Z, Z + .004); parking(m, r, P); continue
            if hit((-.21, -.27)): m.prism('walk', P, Z, Z + .004); square(m, r, P); continue
            own = any(inside(((a + c) / 2, (b + d) / 2), P) and c - a > .10 for a, b, c, d in OCC)            # 有大楼的街区不再切
            for P in ([P] if own else auto(P)):
                u, v = mid(P); m.prism('walk', P, Z, Z + .004); Q = inset(P, .0035)
                if len(Q) > 2: fill(m, r, Q, math.radians(-40) if k == 'D' and abs((u - .075) * .643 + (v + .19) * .766) < .075 else 0)
    for p, q, w in (((M0, -.77), (M0, .13), .06), ((-1.0, -.105), (.94, -.105), .056), ((.09, -.20), (.56, -.595), .05)): road(m, p, q, w)
    cars(m, r, (M0, -.76), (M0, .30), .016, 20); cars(m, r, (-.98, -.105), (.93, -.105), .015, 40); cars(m, r, (.10, -.21), (.55, -.587), .014, 12)
    for x, y in ((M0, -.165), (-.632, -.105), (.368, -.105)): m.box('road', x, y, Z - .014, .062, .062, .0142)                                                                    # 跨过地块缝的桥面
    for x, y in ((.052, -.375), (-.640, -.300), (M0, .488), (.555, -.165), (.648, -.30)): m.box('road', x, y, Z - .014, .050, .050, .0140)
    for y in (-.70, -.60, -.49, -.39, -.27, -.02, .06): m.box('orange', M0 + (.012 if y < -.3 else -.012), y, Z + .001, .020, .036, .0016)                                     # 主街上的橙色标记
    for y0 in (-.150, -.060): [m.box('line', M0 - .024 + i * .012, y0, Z + .001, .0065, .018, .0014) for i in range(5)]
    for x0 in (-.165, -.075): [m.box('line', x0, -.127 + i * .011, Z + .001, .018, .006, .0014) for i in range(5)]
    for i in range(24):                                                                         # 主街两边的行道树
        y = -.745 + i * .030
        for s in (-1, 1):
            if abs(y + .105) > .05 and abs(y + .165) > .02 and y < -.07: tree(m, r, M0 + s * .036, y, .85)
    ca, sa = math.cos(PHI), math.sin(PHI)
    for i in range(9): x = .098 + i * .017; [tree(m, r, x, -.196 - j * .017 - i * .001, 1.1) for j in range(2) if -.196 - j * .017 > -.19 - (x - .075) * .839 + .045]
    for k, (v, f) in m.d.items(): v[:] = [((x * ca - y * sa) * .945, (x * sa + y * ca) * .945, z) for x, y, z in v]
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没定义的材质', set(m.d) - set(MAT), '没用到的', set(MAT) - set(m.d)); V = [p for v, f in m.d.values() for p in v]; print('范围', [(round(min(p[i] for p in V), 3), round(max(p[i] for p in V), 3)) for i in range(3)])

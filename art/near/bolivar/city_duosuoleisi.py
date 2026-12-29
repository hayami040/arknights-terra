"""多索雷斯：玻利瓦尔的移动城市。照官方俯瞰图 Avg_20_I01 搭：一块厚底盘（侧面照设定集 2_015 分三层开口、底下一排履带脚），甲板南半边一汪蓝海围着弯弯的白沙，
海上白色游轮、船头金像；东边一簇高塔往两头矮下去，西边北边一片矮白楼，最西几排是粉蓝橙的老街；北沿小山顶上一尊举手的雕像，山西边艺术馆，西北角没盖完的水泥高楼。"""
from citykit import *
MAT = {'hull': ('#9f9c96', .75, 0), 'hull2': ('#84817c', .8, 0), 'hulld': ('#55524c', .85, 0), 'void': ('#231f1b', .95, 0), 'lip': ('#d6c6aa', .7, .10), 'track': ('#3a342e', .9, 0), 'track2': ('#5a5147', .85, 0),
       'live': ('#ffc685', .7, 1.2), 'liveb': ('#d08f50', .7, .5), 'supp': ('#7ed6be', .7, .65), 'suppb': ('#3f8f80', .7, .38), 'powr': ('#ff6430', .7, 1.05), 'powrb': ('#a63c1c', .7, .42),
       'sea': ('#103155', .22, .11), 'sea2': ('#124166', .22, .09), 'shoal3': ('#165474', .24, .07), 'shoal2': ('#1a6b88', .25, .05), 'shoal': ('#1f839c', .26, .03), 'foam': ('#e9efe6', .7, 0), 'sand': ('#f1e8d6', .85, .05), 'sandw': ('#cdb78f', .7, 0), 'pool': ('#3a9ac0', .25, .05),
       'road': ('#8e9096', .85, 0), 'pave': ('#c9c8c6', .8, 0), 'grass': ('#5f8a3a', .9, 0), 'grass2': ('#7da348', .9, 0), 'lane': ('#a9a394', .8, 0),
       'wall': ('#e4e8f1', .6, .02), 'wall2': ('#c8cfdf', .6, .01), 'wall3': ('#ece2d6', .65, 0), 'roof': ('#e2e4e8', .7, 0), 'roofg': ('#b3b9c4', .75, 0), 'win': ('#4a6684', .3, 0), 'wind': ('#2f4560', .3, 0),
       'glass': ('#8fb6c9', .22, .05), 'glass2': ('#6b96b3', .2, .05), 'glassd': ('#355c82', .2, .06), 'mull': ('#c6cee0', .5, .03), 'lilac': ('#bfbade', .4, .05),
       'pink': ('#e58f86', .75, 0), 'cyan': ('#8fd0d6', .75, 0), 'oran': ('#f0a85c', .75, 0), 'redr': ('#c4553f', .7, 0), 'bark': ('#7b6650', .9, 0), 'palm': ('#4f7d38', .8, 0), 'palm2': ('#6d9a45', .8, 0),
       'tree': ('#3f6a34', .95, 0), 'tree2': ('#507a37', .95, 0), 'tree3': ('#2f5230', .95, 0), 'rock': ('#7d8272', .9, 0), 'rock2': ('#a5a593', .9, 0), 'rock3': ('#5f665a', .95, 0), 'moss': ('#55803a', .95, 0),
       'stat': ('#e3ddd2', .6, 0), 'crysa': ('#a6cbd0', .15, .04), 'crysb': ('#6d95a2', .15, 0), 'crysc': ('#e2efee', .2, .12), 'crysd': ('#46687a', .15, 0), 'conc': ('#9a948a', .9, 0), 'conc2': ('#7d786f', .9, 0), 'steel': ('#5f564c', .8, 0),
       'sh1': ('#56797e', .8, 0), 'sh2': ('#a5734a', .8, 0), 'sh3': ('#7b8258', .8, 0), 'sh4': ('#955648', .8, 0), 'sh5': ('#c9b48a', .8, 0),
       'ship': ('#eef1f7', .45, .03), 'ship2': ('#a6b1c8', .5, 0), 'shipd': ('#34445e', .4, 0), 'gold': ('#dc9420', .35, .62), 'goldl': ('#f8b934', .35, 1.2), 'goldd': ('#96540f', .4, .25), 'sail': ('#fbf5ea', .7, .12),
       'glow': ('#ffc07a', .7, 1.5), 'glowb': ('#ee9c54', .7, .9), 'glowp': ('#ffd9a8', .7, 1.6), 'lamp': ('#ffcf92', .7, 1.9)}
T = .26; Z = T + .004                                                                             # 甲板高；街区地面
O = [(-.975, -.58), (-.80, -.75), (.80, -.75), (.975, -.58), (.975, .54), (.82, .70), (-.82, .70), (-.975, .54)]
SUN = (math.sin(math.radians(16)), math.cos(math.radians(16)))                                     # 城自己转了 -4 度，城里看太阳在北偏东 16 度（对着渲染的影子核过）

# ---------- 小工具 ----------
_h = random.Random(71); _T = [_h.random() for _ in range(4096)]
_l = lambda i, j, s: _T[(i * 73 + j * 179 + s * 911) & 4095]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (_l(i, j, s) * (1 - u) + _l(i + 1, j, s) * u) * (1 - v) + (_l(i, j + 1, s) * (1 - u) + _l(i + 1, j + 1, s) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .6 + vn(x * 2.1, y * 2.1, s + 1) * .4
def spline(P, n):
    o = []; k = len(P)
    for i in range(k):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % k], P[(i + 2) % k]
        for q in range(n): t = q / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o
def lerp(P, t):
    for (a, p), (b, q) in zip(P, P[1:]):
        if t <= b: return p + (q - p) * max(0, t - a) / (b - a)
    return P[-1][1]
def inset(P, t):
    n = len(P); L = []; o = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y); L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k; o.append((x + a * s, y + b * s))
    return o
def quad(m, k, x, y, z, w, h, e=False):
    """贴在墙上的一块：南墙（e=False）或东墙"""
    m.add(k, [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h)] if not e else [(x, y - w / 2, z), (x, y + w / 2, z), (x, y + w / 2, z + h), (x, y - w / 2, z + h)], [(0, 1, 2, 3)])
def roof(m, k, x, y, z, w, d, t=.10):
    """平屋顶：往北微微斜一点，逆光才扫得亮；南沿露出一条檐口"""
    a, b, c, e = x - w / 2, x + w / 2, y - d / 2, y + d / 2; s = d * t + .003; m.add(k, [(a, c, z), (b, c, z), (b, e, z), (a, e, z), (a, c, z + s), (b, c, z + s), (b, e, z + .003), (a, e, z + .003)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

# ---------- 海岸：一条闭合的岸线，量每一点离岸多远，按远近切成深海、浅滩、白浪、湿沙、白沙、陆地 ----------
COAST = spline([(.58, -.655), (.665, -.55), (.665, -.40), (.60, -.25), (.49, -.12), (.37, -.045), (.25, -.03), (.30, .02), (.325, .085), (.26, .145), (.12, .175), (-.05, .175), (-.22, .15), (-.34, .10), (-.40, .035), (-.375, -.02), (-.26, -.055), (-.13, -.085),
                (-.075, -.11), (-.15, -.128), (-.30, -.128), (-.44, -.115), (-.54, -.07), (-.64, -.06), (-.725, -.11), (-.75, -.20), (-.71, -.275), (-.61, -.305), (-.54, -.335), (-.59, -.40), (-.655, -.49), (-.68, -.58), (-.62, -.655), (-.40, -.675), (0, -.68), (.40, -.678)], 4)
def sd(x, y):
    b = 9; c = False; x1, y1 = COAST[-1]
    for x2, y2 in COAST:
        dx, dy = x2 - x1, y2 - y1; ax, ay = x - x1, y - y1; t = (ax * dx + ay * dy) / (dx * dx + dy * dy); t = 0 if t < 0 else 1 if t > 1 else t; q = (ax - dx * t) ** 2 + (ay - dy * t) ** 2
        if q < b: b = q
        if (y1 > y) != (y2 > y) and x < dx * (y - y1) / dy + x1: c = not c
        x1, y1 = x2, y2
    return -math.sqrt(b) if c else math.sqrt(b)
def sandw(x, y):
    """沙滩多宽：北边东边宽，南边窄"""
    k = .024 if y < -.60 else .024 + (y + .60) / .12 * .066 if y < -.48 else .09
    return k * (1.0 if x < .3 else 1.15) * (.85 + .35 * vn(x * 5, y * 5, 3))
def depth(x, y):
    """水多快变深：北湾和西湾浅，南边一下就深"""
    q = min(1, max(0, (math.hypot((x + .03) / .44, (y - .06) / .20) - .72) / .75)); return .30 + .70 * q * (.72 + .28 * min(1, max(0, (x + .75) / .25))) + .8 * min(1, max(0, (-.48 - y) / .12)), .034 + .30 * max(0, q - .06)
NX, NY = 130, 97; GX = [-.975 + 1.95 * i / NX for i in range(NX + 1)]; GY = [-.75 + 1.45 * j / NY for j in range(NY + 1)]
class Deck:
    def __init__(s):
        s.g = [[0] * (NX + 1) for _ in range(NY + 1)]
        for j, y in enumerate(GY):
            for i, x in enumerate(GX): f = sd(x, y); s.g[j][i] = f / sandw(x, y) if f > 0 else f if f > -.007 else s.sink(f, x, y)
    def sink(s, f, x, y): k, c = depth(x, y); return max(-c, -.007 + (f + .007) * k + .040 * (fb(x * 5, y * 6, 5) - .5) * min(1, (-f - .007) / .05) * k)
    def h(s, x, y):
        """小于 0 是水；0 到 1 是沙；大于 1 是陆地"""
        u = min(NX - 1e-6, max(0, (x + .975) / 1.95 * NX)); v = min(NY - 1e-6, max(0, (y + .75) / 1.45 * NY)); i, j = int(u), int(v); u -= i; v -= j; g = s.g; return (g[j][i] * (1 - u) + g[j][i + 1] * u) * (1 - v) + (g[j + 1][i] * (1 - u) + g[j + 1][i + 1] * u) * v
    def build(s, m):
        OI = inset(O, .012); HP = []
        for (x, y), (X, Y) in zip(OI, OI[1:] + OI[:1]): l = math.hypot(X - x, Y - y); HP.append(((Y - y) / l, -(X - x) / l, -((Y - y) * x - (X - x) * y) / l))         # a x + b y + c <= 0 是里面
        zof = lambda h: T - .005 if h <= 0 else T - .005 + .005 * min(1, h)
        def clip(P, val):
            o = []; n = len(P)
            for i in range(n):
                p, q = P[i - 1], P[i]; a, b = val(p), val(q)
                if (a >= 0) != (b >= 0): t = a / (a - b); o.append(tuple(p[k] + (q[k] - p[k]) * t for k in (0, 1, 2)))
                if b >= 0: o.append(q)
            return o
        for j in range(NY):
            for i in range(NX):
                C = [(GX[i + a], GY[j + b], s.g[j + b][i + a]) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; x, y = (GX[i] + GX[i + 1]) / 2, (GY[j] + GY[j + 1]) / 2; lo, hi = min(c[2] for c in C), max(c[2] for c in C)
                for a, b, c in HP:
                    if any(a * p[0] + b * p[1] + c > 0 for p in C): C = clip(C, lambda p: -(a * p[0] + b * p[1] + c))
                    if len(C) < 3: break
                if len(C) < 3: continue
                land = [(1, 1.10, 'pave'), (1.10, 1.30, 'pool'), (1.30, 1.6, 'pave'), (1.6, 99, 'road')] if x > .47 and -.52 < y < -.02 else [(1, 1.35, 'pave'), (1.35, 99, 'road')] if not s.green(x, y) else [(1, 99, 'grass')]
                for a, b, k in [(-9, -.128, 'sea'), (-.128, -.098, 'sea2'), (-.098, -.070, 'shoal3'), (-.070, -.043, 'shoal2'), (-.043, -.0055, 'shoal'), (-.0055, 0, 'foam'), (0, .11, 'sandw'), (.11, 1, 'sand')] + land:
                    if hi <= a or lo >= b: continue
                    P = C if lo >= a else clip(C, lambda p: p[2] - a); P = P if hi <= b else clip(P, lambda p: b - p[2])
                    if len(P) > 2: m.add(k, [(p[0], p[1], zof((a + b) / 2 if b <= 0 else p[2])) for p in P], [tuple(range(len(P)))])
    def green(s, x, y):
        h = s.h(x, y)
        if y > .13 and x < .50: return 1 < h < 1.62 + .5 * vn(x * 7, 0, 8)
        if x < -.40 and y > -.20: return 1 < h < 1.7
        if x < -.62 and y < -.38: return h > 1
        if x > .70 and y < -.50: return 1 < h < 2.2
        return .40 < x < .56 and -.08 < y < .14 and h < 2.1

# ---------- 树 ----------
def tree(m, r, x, y, z, s, k=None):
    """一小团树冠：矮的多面团"""
    a = r.uniform(0, 1); h = s * r.uniform(.9, 1.4); J = lambda: r.uniform(.8, 1.2); A = [(x + s * J() * math.cos(a + i * 1.0472), y + s * J() * math.sin(a + i * 1.0472), z) for i in range(6)]; B = [(x + s * .74 * J() * math.cos(a + .52 + i * 1.0472), y + s * .74 * J() * math.sin(a + .52 + i * 1.0472), z + h * .7) for i in range(6)]
    m.add(k or r.choice(('tree', 'tree', 'tree2', 'tree2', 'tree3', 'moss')), A + B + [(x, y, z + h)], [(i, (i + 1) % 6, 6 + i) for i in range(6)] + [((i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12) for i in range(6)])
def palm(m, r, x, y, z, h):
    lx, ly = r.uniform(-.006, .006), r.uniform(-.004, .004); m.beam('bark', (x, y, z), (x + lx + 2e-4, y + ly, z + h), .0035, .004); X, Y, H = x + lx, y + ly, z + h; a0 = r.uniform(0, 1)
    for i in range(7):
        a = a0 + i * .8976; c, s = math.cos(a), math.sin(a); L = .021 * r.uniform(.85, 1.15); w = .0052; p = [(X, Y, H + .003), (X + c * L * .55 - s * w, Y + s * L * .55 + c * w, H + .006), (X + c * L, Y + s * L, H - .004), (X + c * L * .55 + s * w, Y + s * L * .55 - c * w, H + .006)]; m.add('palm' if i % 2 else 'palm2', p, [(0, 3, 2, 1)])

# ---------- 底盘 ----------
class Side:
    """底盘的一条边：s 沿边走，o 往外"""
    def __init__(s, m, r, p, q): s.m, s.r, s.p = m, r, p; s.L = math.hypot(q[0] - p[0], q[1] - p[1]); s.d = ((q[0] - p[0]) / s.L, (q[1] - p[1]) / s.L); s.n = (s.d[1], -s.d[0]); s.a = math.atan2(s.d[1], s.d[0])
    def at(s, u, o): return s.p[0] + s.d[0] * u + s.n[0] * o, s.p[1] + s.d[1] * u + s.n[1] * o
    def box(s, k, u0, u1, z0, z1, o0, o1, t=1.0): s.m.box(k, *s.at((u0 + u1) / 2, (o0 + o1) / 2), z0, u1 - u0, o1 - o0, z1 - z0, s.a, t)
    def face(s, k, u0, u1, z0, z1, o): a, b = s.at(u0, o), s.at(u1, o); s.m.add(k, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, 1, 2, 3)])
    def tri(s, k, o, *P): s.m.add(k, [(*s.at(u, o), z) for u, z in P], [(0, 1, 2)])
    LV = ((.066, .110, 'powr'), (.119, .160, 'supp'), (.169, .213, 'live'))
    def panel(s, u0, u1):
        s.box('hull', u0, u1, .058, .222, -.04, 0); n = max(1, round((u1 - u0) / .06)); w = (u1 - u0) / n
        for i in range(n):
            s.box('hull2', u0 + i * w + .006, u0 + (i + 1) * w - .006, .070, .150, 0, .003); s.box('hull2', u0 + i * w + .006, u0 + (i + 1) * w - .006, .160, .212, 0, .003)
            if s.r.random() < .5: q = u0 + (i + .5) * w; s.box('void', q - .010, q + .010, .180, .192, .002, .004)
    def louvre(s, u0, u1):
        s.box('void', u0, u1, .058, .222, -.045, -.022); s.box('hull', u0, u1, .058, .068, -.04, .002); s.box('hull', u0, u1, .208, .222, -.04, .002); n = max(3, round((u1 - u0) / .0155)); w = (u1 - u0) / n
        for i in range(n + 1): q = u0 + i * w; s.box('hull', max(u0, q - .0035), min(u1, q + .0035), .068, .208, -.03, .004)
        s.box('hull2', u0, u1, .134, .141, -.03, .001)
    def cells(s, u0, u1, cut):
        """三层开口：cut 是每层（下中上）各切成几段，负数是实墙"""
        s.box('void', u0, u1, .058, .222, -.075, -.052)
        for z0, z1 in ((.058, .066), (.110, .119), (.160, .169), (.213, .222)): s.box('hull', u0, u1, z0, z1, -.055, 0)
        for (z0, z1, k), C in zip(s.LV, cut):
            tot = sum(abs(c) for c in C); u = u0
            for c in C:
                w = (u1 - u0) * abs(c) / tot; a, b = u + .0055, u + w - .0055; s.box('hull', u, a, z0, z1, -.055, 0); s.box('hull', b, u + w, z0, z1, -.055, 0); s.box('hull2', a, b, z0 - .003, z0 + .002, -.02, .004); u += w
                if c < 0:
                    s.box('hull', a, b, z0, z1, -.05, 0)
                    for i in range(max(1, int((b - a) / .022))): s.box('void', a + .003 + i * .022, a + .016 + i * .022, z0 + .012, z1 - .012, 0, .0012)
                    continue
                e = .007
                for x, q in ((a, 1), (b, -1)): s.tri('hull', -.001, *((x, z0), (x + q * e, z0), (x, z0 + e))[::1]); s.tri('hull', -.001, (x, z1), (x, z1 - e), (x + q * e, z1))
                s.inside(a, b, z0, z1, k)
    def inside(s, a, b, z0, z1, k):
        """开口里面。只退进去一点：观众从高处往下看，退深了只剩一条地板"""
        r = s.r; h = z1 - z0; w = b - a; B = -.015
        if k == 'live':                                                                    # 地下的住家：两层，一格格亮着
            s.face('liveb', a, b, z0, z1, B); s.box('hulld', a, b, z0 + h * .42, z0 + h * .50, B, B + .006); n = max(2, round(w / .015)); on = lights(r, n * 2)
            for f in (0, 1):
                for i in range(n):
                    q = a + (i + .5) * w / n
                    if on[f * n + i] or r.random() < .25: s.face('live', q - w / n * .38, q + w / n * .38, z0 + h * (.05 + .50 * f), z0 + h * (.38 + .5 * f), B + .001)
                    else: s.box('hulld' if r.random() < .6 else 'hull2', q - w / n * .45, q + w / n * .45, z0 + h * .5 * f, z0 + h * (.22 + .5 * f + .18 * r.random()), B, B + .007)
        elif k == 'supp':                                                                  # 支持层：青绿的机房，一排排矮柜
            s.face('suppb', a, b, z0, z1, B); n = max(2, round(w / .020)); [s.face('supp', a + (i + .12) * w / n, a + (i + .88) * w / n, z0 + h * (.36 + .1 * r.random()), z0 + h * .66, B + .001) for i in range(n) if r.random() < .66]
            for i in range(n): q = a + (i + .5) * w / n; g = r.choice((.20, .30, .30, .52)); s.box('hulld' if r.random() < .5 else 'hull2', q - w / n * .38, q + w / n * .38, z0, z0 + h * g, B, B + .009)
        else:                                                                              # 动力层：橙红的炉膛，圆筒和管子
            s.face('powrb', a, b, z0, z1, B); n = max(1, round(w / .036))
            for i in range(n):
                q = a + (i + .5) * w / n; s.face('powr', q - w / n * .46, q - w / n * .04, z0 + h * .04, z0 + h * r.uniform(.5, .74), B + .001); s.face('powr', q + w / n * .28, q + w / n * .44, z0 + h * .1, z0 + h * .6, B + .001)
                x, y = s.at(q + w / n * .12, B + .006); s.m.prism('hulld', poly(8, .0078, 0, x, y), z0, z0 + h * .42); s.m.prism('hull2', poly(8, .011, 0, x, y), z0 + h * .42, z0 + h * .58)
            s.box('hulld', a, b, z0 + h * .30, z0 + h * .38, B, B + .003)
    def port(s, u0, u1):
        """地块接驳口：一条凹进去的长圆槽，里面三个圆盘"""
        s.box('hull', u0, u1, .058, .222, -.05, 0); c = (u0 + u1) / 2; w = (u1 - u0) * .44; zc, R = .142, .050; P = [(c + sx * (w - R) + R * math.cos(t), zc + R * math.sin(t)) for sx, t0 in ((1, -90), (-1, 90)) for t in [math.radians(t0 + i * 22.5) for i in range(9)]]; s.m.add('void', [(*s.at(u, .0015), z) for u, z in P], [tuple(range(len(P)))])
        for i in (-1, 0, 1):
            q = c + i * (w - R) * .98; D = [(q + .034 * math.cos(t), zc + .034 * math.sin(t)) for t in [math.radians(i * 30) for i in range(12)]]; s.m.add('hull2', [(*s.at(u, .003), z) for u, z in D], [tuple(range(12))]); s.box('void', q - .018, q + .018, zc - .010, zc + .012, .003, .005); s.box('liveb', q - .012, q + .012, zc - .004, zc + .006, .005, .0055)
    def edge(s, plan):
        """plan：一段段（宽，什么，参数），按总长摊开"""
        k = s.L / sum(p[0] for p in plan); u = 0; r = s.r
        for w, kind, *a in plan:
            v = u + w * k; getattr(s, kind)(u, v, *a); s.box('hull', u - .006, u + .006, .052, .226, -.05, .007); u = v
        for i in range(int(s.L / .045)): q = (i + .5) * s.L / int(s.L / .045); s.box('void', q - .006, q + .006, .2135, .2195, .0, .0015)
        s.box('hull2', 0, s.L, .222, .236, -.06, .006); s.box('hull', -.004, s.L + .004, .236, .256, -.06, .016)               # 甲板边挑出来
        s.box('hulld', 0, s.L, .046, .058, -.08, .003)
    def feet(s, us):
        for u in us:
            for w, d, z0, z1 in ((.118, .062, -.30, -.045), (.108, .056, -.045, -.012), (.096, .049, -.012, .020), (.082, .041, .020, .048)): s.box('track2' if z0 > -.1 and round(z0 * 1000) in (-45, 20) else 'track', u - w / 2, u + w / 2, z0, z1, -.05, d - .010, .955)
def hull(m, r):
    m.prism('void', inset(O, .10), -.3, .06); m.prism('hulld', inset(O, .055), .05, T - .006); E = [(O[i], O[(i + 1) % 8]) for i in range(8)]
    S = Side(m, r, *E[1])                                                                          # 南面
    S.edge([(.10, 'panel'), (.085, 'louvre'), (.15, 'cells', ((1,), (1,), (1,))), (.29, 'cells', ((1,), (1, 2.4), (1.1, 1.2, -.35, .9))), (.075, 'panel'), (.17, 'cells', ((1, -.6), (-.5, 1.2), (1.3, 1))), (.055, 'louvre'), (.27, 'cells', ((1.6, 1), (1.5, -.4, .8), (.8, 1.3, .7))), (.11, 'panel'), (.17, 'cells', ((-.5, 1.3), (1,), (1, .9))), (.085, 'louvre'), (.09, 'panel')])
    S.feet([u for g in range(6) for u in (.075 + g * .266, .195 + g * .266)] + [])
    A = Side(m, r, *E[2]); A.edge([(1, 'panel'), (.9, 'louvre'), (1, 'panel')]); A.feet((.06, .185))
    A = Side(m, r, *E[0]); A.edge([(1, 'panel'), (1, 'cells', ((1,), (1,), (1,))), (.5, 'panel')]); A.feet((.06, .185))
    A = Side(m, r, *E[3]); A.edge([(.10, 'panel'), (.18, 'cells', ((1,), (1, .7), (.8, 1))), (.26, 'port'), (.08, 'louvre'), (.18, 'cells', ((1, -.5), (1,), (1, 1))), (.26, 'port'), (.12, 'panel')]); A.feet([u for g in range(4) for u in (.09 + g * .27, .21 + g * .27)])
    for i in (4, 5, 6, 7): A = Side(m, r, *E[i]); A.box('hull', 0, A.L, .05, .236, -.06, 0); A.box('hull', 0, A.L, .236, .256, -.06, .016); A.feet([A.L * f for f in ((.3, .7) if i % 2 == 0 or A.L < .3 else (.08, .2, .35, .47, .65, .77, .92))] if i != 5 else [.1, .22, .4, .52, .7, .82, 1.0, 1.12, 1.3, 1.42])
    P = inset(O, -.016); Q = inset(O, -.008); I = inset(O, .012); n = 8                                 # 女儿墙：外沿直，里沿往北斜，接一条亮边
    for i in range(n): j = (i + 1) % n; m.add('lip', [(*P[i], .256), (*P[j], .256), (*P[j], T + .016), (*P[i], T + .016), (*Q[j], T + .016), (*Q[i], T + .016), (*I[j], T - .004), (*I[i], T - .004)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)])

# ---------- 楼 ----------
def lights(r, n): 
    """一层里哪几格亮：成段地亮，不是撒芝麻"""
    o = []; on = r.random() < .5
    for i in range(n): 
        if r.random() < .38: on = not on
        o.append(on)
    return o
zone = lambda x, y, z: max(.10, min(1.9, 3.4 * vn(x * 23 + 7, z * 13 + y * 31, 77) - .75))                       # 楼里哪一段亮
GL = ('glow', 'glow', 'glow', 'glowb', 'glowp')
def banded(m, r, x, y, z, w, d, h, k='wall', g='win', lit=.3, fh=.018, top=True):
    """横条的楼：一层白阳台、一层暗窗，窗里零星亮灯"""
    m.box(g, x, y, z, w - .006, d - .006, h); n = max(2, int(h / fh)); fh = h / n; c = max(2, round(w / .0125))
    for i in range(n):
        q = z + i * fh; m.box(k, x, y, q, w, d, fh * .50)
        if r.random() < lit * 1.8 * zone(x, y, q):
            for j, on in enumerate(lights(r, c)):
                if on and r.random() < .85: quad(m, r.choice(GL), x - w / 2 + (j + .5) * w / c, y - d / 2 + .0022, q + fh * .52, w / c * .66, fh * .42)
        if r.random() < lit * .8: quad(m, 'glowb', x + w / 2 - .0022, y + r.uniform(-.3, .3) * d, q + fh * .52, .009, fh * .4, True)
    if top: cap(m, r, x, y, z + h, w, d, k)
def cap(m, r, x, y, z, w, d, k='wall'):
    roof(m, 'roof' if k != 'wall2' else 'roofg', x, y, z, w + .003, d + .003)
    if min(w, d) > .032: a, b = r.uniform(-.16, .16) * w, r.uniform(-.05, .2) * d; m.box(k, x + a, y + b, z, w * .34, d * .34, .013 + d * .05); roof(m, 'roof', x + a, y + b, z + .013 + d * .05, w * .38, d * .40)
def ribbed(m, r, x, y, z, w, d, h, k='wall', g='win', lit=.3, top=True):
    """竖条的楼：白竖墙夹着一列列窗"""
    m.box(g, x, y, z, w - .007, d - .007, h); n = max(2, round(w / .015)); p = w / n; f = .017; nf = max(1, int((h - .006) / f))
    for i in range(n + 1): m.box(k, x - w / 2 + max(.0025, min(w - .0025, i * p)), y, z, .0062, d, h)
    ne = max(1, round(d / .018))
    for i in range(ne + 1): m.box(k, x + w / 2 - .003, y - d / 2 + max(.003, min(d - .003, i * d / ne)), z, .006, .007, h)
    for j in range(nf):
        q = z + .004 + j * f; m.box(k, x, y, q + .0105, w - .003, d - .003, .0045)
        if r.random() < lit * 1.7 * zone(x, y, q):
            for i, on in enumerate(lights(r, n)):
                if on: quad(m, r.choice(GL), x - w / 2 + (i + .5) * p, y - d / 2 + .0024, q, p - .007, .0095)
    if top: cap(m, r, x, y, z + h, w, d, k)
def curtain(m, r, x, y, z, w, d, h, k='glass', f='mull', lit=.45, slope=0, crown=0, band=0, pitch=.0165):
    """玻璃幕墙：细竖框、一格格窗，约一半亮；slope 是斜切顶高出多少（南高北低，斜面朝北接光）"""
    W, D = w / 2, d / 2; a = [(x - W, y - D), (x + W, y - D), (x + W, y + D), (x - W, y + D)]; zt = [z + h, z + h, z + h - slope, z + h - slope]
    m.add(k, [(*p, z) for p in a] + [(*p, q) for p, q in zip(a, zt)], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]); m.add('roof', [(x + (p[0] - x) * 1.03, y + (p[1] - y) * 1.03, q + .002) for p, q in zip(a, zt)] + [(x + (p[0] - x) * 1.03, y + (p[1] - y) * 1.03, q - .008) for p, q in zip(a, zt)], [(0, 1, 2, 3)] + [(4 + i, 4 + (i + 1) % 4, (i + 1) % 4, i) for i in range(4)])
    n = max(3, round(w / pitch)); p = w / n; fh = .020; nf = int((h - .02) / fh)
    for i in range(n + 1): big = i in (0, n); m.box(f, x - W + max(.002, min(w - .002, i * p)), y - D, z, .0050 if big else .0032, .006, h - .004)
    ne = max(2, round(d / .02))
    for i in range(ne + 1): yy = y - D + i * d / ne; m.box(f, x + W, yy, z, .005, .0036, h - slope * i / ne - .004)
    for j in range(nf):
        q = z + .010 + j * fh
        if band: m.box(f, x, y, q - .006, w + .006, d + .006, band)
        elif j % 3 == 0: m.box(f, x, y, q - .006, w + .003, d + .003, .0030)
        if r.random() < lit * 1.8 * zone(x, y, q):
            for i, on in enumerate(lights(r, n)):
                if on and r.random() < .88: quad(m, r.choice(GL), x - W + (i + .5) * p, y - D - .0008, q + .001, p - .0050, .0080)
        for i in range(ne):
            if r.random() < lit * .35: quad(m, 'glowb', x + W + .0008, y - D + (i + .5) * d / ne, q, d / ne * .6, .0105, True)
    if crown: m.box(f, x, y, z + h, w * .62, d * .62, crown); roof(m, 'roof', x, y, z + h + crown, w * .66, d * .66)
def octa(m, r, x, y, z, w, h, k='lilac', lit=.45):
    """削角的细高塔：八角平面，竖棱，顶上收一级再收一级"""
    c = w * .28; H = w / 2; P = lambda s: [(x + a * s, y + b * s) for a, b in ((-H + c, -H), (H - c, -H), (H, -H + c), (H, H - c), (H - c, H), (-H + c, H), (-H, H - c), (-H, -H + c))]
    m.prism(k, P(1), z, z + h); m.prism('mull', P(1.03), z + h, z + h + .005); m.prism(k, P(.86), z + h, z + h + .040, .90); m.prism('roof', P(.80), z + h + .040, z + h + .045); m.prism('mull', P(.42), z + h + .045, z + h + .058)
    for a, b in P(1.0): m.box('mull', a, b, z, .0045, .0045, h)
    for i in (-.5, 0, .5): m.box('mull', x + i * (w - 2 * c), y - H, z, .0032, .005, h)
    n = 4; p = (w - 2 * c) / n
    for j in range(int((h - .02) / .021)):
        q = z + .012 + j * .021
        if j % 4 == 0: m.prism('mull', P(1.015), q - .006, q - .003)
        if r.random() < lit * 1.7 * zone(x, y, q):
            for i, on in enumerate(lights(r, n)):
                if on: quad(m, r.choice(GL), x - w / 2 + c + (i + .5) * p, y - H - .0012, q, p * .66, .0105)
        if r.random() < lit * .7:
            f = .5; X, Y = x + H - c * (1 - f), y - H + c * f; e = c * .24; m.add('glowb', [(X - e + .001, Y - e - .001, q), (X + e + .001, Y + e - .001, q), (X + e + .001, Y + e - .001, q + .0105), (X - e + .001, Y - e - .001, q + .0105)], [(0, 1, 2, 3)])
def oldh(m, r, x, y, w, d, h, k):
    """老街的小楼：平顶女儿墙、白檐口、白阳台、一排百叶窗"""
    m.box(k, x, y, Z, w, d, h); m.box('wall', x, y, Z + h - .006, w + .005, d + .005, .004); m.box(r.choice((k, 'roof', 'wall3', k)), x, y, Z + h - .002, w - .001, d - .001, .003); [m.box(k, x + a, y + b, Z + h - .002, e, f, .010) for a, b, e, f in ((0, -d / 2, w + .004, .0045), (0, d / 2, w + .004, .0045), (-w / 2, 0, .0045, d + .004), (w / 2, 0, .0045, d + .004))]; roof(m, 'wall', x, y - d / 2 + .003, Z + h + .006, w + .006, .010, .1); n = max(2, round(w / .016)); fl = 3 if h > .062 else 2; f = (h - .006) / fl
    for j in range(fl):
        if j: m.box('wall', x, y - d / 2 - .004, Z + j * f - .002, w * .86, .009, .0045)
        for i in range(n): quad(m, r.choice(GL) if r.random() < .24 else 'wind', x - w / 2 + (i + .5) * w / n, y - d / 2 - .0008, Z + j * f + .004, w / n * .5, f * .58)
    if r.random() < .4: m.box('wall', x + r.uniform(-.2, .2) * w, y + d * .15, Z + h, w * .3, d * .3, .014)

# ---------- 总的街区 ----------
SHIP = (.115, -.345)
def sunlit(x, y):
    """往太阳那边给船和金像留的一条光路：里面的楼能盖多高"""
    dx, dy = x - SHIP[0], y - SHIP[1]; t = dx * SUN[0] + dy * SUN[1]; s = abs(dx * SUN[1] - dy * SUN[0]); return 9 if t < 0 or s > .17 else .042 + max(0, s - .115) * 1.6
TOWERS = [(.505, .345, .088, .080), (.640, .225, .135, .095), (.775, .365, .098, .098), (.888, .150, .128, .110), (.795, -.030, .105, .088), (.660, .505, .100, .080), (.875, .520, .095, .085), (.905, -.215, .082, .080)]
MT = (-.150, .470, .300, .215)                                                                     # 山：中心、东西半径、南北半径
GAL = (-.500, .595)                                                                              # 艺术馆
class City:
    def __init__(s, m, r, D): s.m, s.r, s.D, s.R = m, r, D, []
    def free(s, x, y, w, d, g=.005, hmin=1.35):
        if not all(inside((x + i * w / 2, y + j * d / 2), IN) and s.D.h(x + i * w / 2, y + j * d / 2) > hmin for i in (-1, 1) for j in (-1, 1)): return False
        if math.hypot((x - MT[0]) / (MT[2] + w * .4), (y - MT[1]) / (MT[3] + d * .4)) < 1: return False
        return all(abs(x - a) >= (w + c) / 2 + g or abs(y - b) >= (d + e) / 2 + g for a, b, c, e in s.R)
    def take(s, *a): s.R.append(a)
    def hit(s, x, y, g=.008): return any(abs(x - a) < c / 2 + g and abs(y - b) < d / 2 + g for a, b, c, d in s.R)
    def towers(s):
        m, r = s.m, s.r; P = TOWERS; [s.take(*p) for p in P]; [m.box('pave', x, y, T, w + .022, d + .022, .006) for x, y, w, d in P]
        x, y, w, d = P[0]; ribbed(m, r, x, y, Z, w, d, .345, 'wall', 'win', .42)                                                       # 白格子方楼
        x, y, w, d = P[1]                                                                                                              # 横条、左边一级级退的高塔
        for a, b, h in ((-.053, .030, .43), (-.028, .040, .50), (.030, .078, .575)): curtain(m, r, x + a, y, Z, b, d * (1 if b > .05 else .86), h, 'glass', 'wall', .50, 0, .02 if b > .05 else 0, .0065)
        x, y, w, d = P[2]; octa(m, r, x, y, Z, w, .605, 'lilac', .5)                                                                    # 淡紫的削角塔
        x, y, w, d = P[3]; curtain(m, r, x, y, Z, w, d, .752, 'glass', 'mull', .5, .055)                                                # 最高的玻璃塔，斜切顶
        x, y, w, d = P[4]; curtain(m, r, x - .014, y, Z, w * .70, d, .455, 'glass2', 'mull', .5, .030); ribbed(m, r, x + .036, y + .006, Z, w * .32, d * .8, .36, 'wall2', 'glassd', .4)   # 前面矮一头的，错开两段
        x, y, w, d = P[5]; curtain(m, r, x, y, Z, w, d, .40, 'glassd', 'glass2', .45, 0, .022)
        x, y, w, d = P[6]; curtain(m, r, x, y, Z, w, d, .52, 'glass2', 'mull', .45, .060)
        x, y, w, d = P[7]; banded(m, r, x, y, Z, w, d, .30, 'wall', 'glassd', .5, .019)
    def height(s, x, y):
        """每处楼该多高"""
        r = s.r; q = vn(x * 6 + 3, y * 6, 12)
        if x > .42: c = math.exp(-((x - .80) / .24) ** 2 - ((y - .16) / .34) ** 2); h = .055 + .085 * q + c * r.uniform(.05, .22)
        else: h = .045 + .075 * q * q + r.uniform(0, .035) + (.07 if r.random() < .07 else 0)
        if -.68 < x < -.36 and y > .42: h = min(h, .075)                                           # 艺术馆前面压低，露出水晶
        return min(h * (1 if h < .06 or x > .42 else .92), sunlit(x, y) * r.uniform(.72, 1))
    def fill(s, x0, x1, y0, y1, cols, dy=.052, size=(.030, .036, .042, .050, .062), hmin=1.4):
        """一格格街区：横街纵街对齐；一排楼背靠背"""
        m, r = s.m, s.r; y = y0; row = 0
        while y < y1:
            x = x0; run = 0
            while x < x1:
                w = r.choice(size); d = r.uniform(.034, .042); cx = x + w / 2; x += w + .006; run += w + .006
                if run > cols: x += .014; run = 0
                if not s.free(cx, y, w, d, .004, hmin): continue
                h = s.height(cx, y); s.take(cx, y, w, d); m.box('pave', cx, y, T, w + .010, d + .010, .005); east = cx > .42; k = r.choice(('wall', 'wall', 'wall', 'wall2', 'wall3')); lit = .30 if east else .22; g = r.choice(('win', 'win', 'glassd')) if east else 'win'
                if east and h > .09 and r.random() < .42: curtain(m, r, cx, y, Z, w, d, h, r.choice(('glass', 'glass2', 'glassd', 'lilac')), r.choice(('mull', 'wall')), .32, r.choice((0, 0, .02)), r.choice((0, .012)), r.choice((0, 0, .006)), .0135)
                elif h < .04 or (h > .10 and r.random() < .55): ribbed(m, r, cx, y, Z, w, d, h, k, g, lit)
                else: banded(m, r, cx, y, Z, w, d, h, k, g, lit)
            row += 1; y += dy + (.012 if row % 2 == 0 else 0)
IN = inset(O, .030)

def mheight(x, y):
    """小山：主峰、西边一道矮肩、东边和南边各一条坡脚；岩层一级级的"""
    cx, cy, rx, ry = MT; e = math.hypot((x - cx) / rx, (y - cy) / ry); g = lambda a, b, u, v, p=2.0: math.exp(-math.hypot((x - a) / u, (y - b) / v) ** p); an = math.atan2(y - cy, x - cx); q = 1 - abs(2 * (.6 * vn(math.cos(an) * 3.4 + 9 + x * 4, math.sin(an) * 3.4 + 9 + y * 4, 33) + .4 * vn(x * 26, y * 26, 34)) - 1); w = fb(x * 6 + 2, y * 6 + 9, 41) - .5
    h = .170 * g(cx + .030, cy + .012, .118, .108, 2.6) + .130 * g(cx + .015, cy, .200, .160, 2.4) + .095 * g(cx - .125, cy + .045, .085, .085, 2.4) + .060 * g(cx + .165, cy - .010, .090, .085) + .055 * g(cx - .055, cy - .120, .080, .055) + .035 * g(cx + .075, cy - .125, .060, .045)
    k = min(1, h / .06) * (1 if h < .20 else max(.25, (.30 - h) / .10)); h = h * (1 + .42 * w * k) - .092 * k * (q - .50); t = min(1, max(0, (1 - e) / .26)); return max(0, h) * t * t * (3 - 2 * t)
def mountain(m, r):
    cx, cy, rx, ry = MT; nx, ny = 64, 46; X = [cx - rx + 2 * rx * i / nx for i in range(nx + 1)]; Y = [cy - ry + 2 * ry * j / ny for j in range(ny + 1)]; V = [[(x + rx / nx * .7 * (vn(i * .9, j * .9, 5) - .5), y + ry / ny * .7 * (vn(i * .9, j * .9, 6) - .5)) for i, x in enumerate(X)] for j, y in enumerate(Y)]; V = [[(x, y, T - .003 + mheight(x, y)) for x, y in L] for L in V]
    for j in range(ny):
        for i in range(nx):
            Q = (V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]); 
            if max(q[2] for q in Q) < T - .001: continue
            for F in ((Q[0], Q[1], Q[2]), (Q[0], Q[2], Q[3])):
                u, v = [F[1][q] - F[0][q] for q in (0, 1, 2)], [F[2][q] - F[0][q] for q in (0, 1, 2)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); up = n[2] / (math.sqrt(sum(q * q for q in n)) + 1e-12); a = F[0]; e = fb(a[0] * 17, a[1] * 17 + a[2] * 9, 51); c = vn(a[0] * 30, a[1] * 30 + a[2] * 40, 52)
                d = vn(math.atan2(a[1] - cy, a[0] - cx) * 9, a[2] * 5, 53); m.add(('rock2' if d > .56 or (n[0] > 0 and c > .62) else 'rock' if d > .30 else 'rock3') if up < .60 + .30 * (e - .42) and a[2] > T + .03 else 'moss' if e < .52 else 'grass', list(F), [(0, 1, 2)])
    for _ in range(3200):
        x, y = r.uniform(cx - rx, cx + rx), r.uniform(cy - ry, cy + ry); h = mheight(x, y)
        if h < .002 or not inside((x, y), IN): continue
        sl = math.hypot(mheight(x + .008, y) - h, mheight(x, y + .008) - h) / .008; e = fb(x * 13, y * 13, 61)
        if e > (.66 if sl < .7 else .52 if sl < 1.4 else .40) + (.12 if h < .05 else 0) or (y > cy + .06 and r.random() < .6) or math.hypot(x - cx - .030, y - cy - .012) < .034: continue
        tree(m, r, x, y, T - .004 + h, r.uniform(.0075, .0145))
    for x, y in ((-.300, .345), (-.262, .330), (-.105, .300), (.060, .345), (.095, .400), (-.330, .420)): h = T + mheight(x, y); m.box('wall', x, y, h - .02, .034, .022, .036); quad(m, 'glow', x + .006, y - .0118, h + .003, .008, .007); roof(m, 'roof', x, y, h + .016, .038, .026)
    return cx + .030, cy + .012, T - .003 + mheight(cx + .030, cy + .012)
def statue(m, x, y, z):
    """山顶的雕像：一束往上张开的手"""
    m.prism('rock2', poly(9, .034, 0, x, y), z - .04, z + .003); m.prism('stat', poly(8, .024, 0, x, y), z + .003, z + .012); R = [(.0195, 0), (.0160, .018), (.0165, .040), (.0220, .060), (.0275, .074)]; n = 10
    V = [[(x + q * (1 + .12 * math.cos(3 * a)) * math.cos(a), y + q * math.sin(a), z + .012 + h) for a in [i * 2 * math.pi / n for i in range(n)]] for q, h in R]
    for a, b in zip(V, V[1:]): m.add('stat', a + b, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    m.add('stat', V[-1], [tuple(range(n))])
    for a, s, h, b in ((184, .023, .034, .016), (232, .015, .048, .006), (292, .014, .054, .004), (352, .023, .042, .016), (62, .015, .056, .008), (125, .017, .050, .008)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); p0 = (x + c * s * .8, y + q * s * .8, z + .080); p1 = (x + c * (s + b * .7), y + q * (s + b * .7), z + .084 + h * .55); p2 = (x + c * (s + b * .5), y + q * (s + b * .5), z + .082 + h)
        m.beam('stat', p0, p1, .0115, .010); m.beam('stat', p1, p2, .0095, .008); m.box('stat', p2[0], p2[1], p2[2], .0115, .0100, .009, 0, .7)
def gallery(m, r):
    """艺术馆：错开的白薄板夹着暗玻璃，托起两大块碎水晶"""
    x, y = GAL; m.prism('grass2', [(x - .13, y - .065), (x + .14, y - .065), (x + .14, y + .07), (x - .13, y + .07)], T, T + .005); m.prism('lane', [(x - .03, y - .066), (x + .03, y - .066), (x + .018, y - .03), (x - .018, y - .03)], T, T + .007)
    for dx, w, d, z, k in ((.0, .172, .086, .006, 'wall'), (.0, .120, .066, .013, 'wind'), (-.016, .170, .080, .027, 'wall'), (.004, .112, .062, .034, 'wind'), (.022, .176, .078, .046, 'wall'), (.004, .118, .060, .053, 'wind'), (.0, .134, .074, .063, 'wall')): m.box(k, x + dx, y, T + z, w, d, .014 if k == 'wind' else .007)
    for i in range(7): quad(m, 'glow', x - .045 + i * .016, y - .0335, T + .015, .008, .009) if i % 3 else None
    def shard(B, M_, P, tone):
        """一块碎水晶：底面、腰、尖各几个点，面和面颜色差开"""
        n = len(B); q = random.Random(tone); f = [(B[i], B[(i + 1) % n], M_[i]) for i in range(n)] + [(B[(i + 1) % n], M_[(i + 1) % n], M_[i]) for i in range(n)] + [(M_[i], M_[(i + 1) % n], P[i % len(P)]) for i in range(n)] + [(M_[(i + 1) % n], P[(i + 1) % len(P)], P[i % len(P)]) for i in range(n) if P[(i + 1) % len(P)] != P[i % len(P)]]
        for i, t in enumerate(f):
            t = [(x + a, y + b, T + .070 + c) for a, b, c in t]; u, v = [t[1][k] - t[0][k] for k in (0, 1, 2)], [t[2][k] - t[0][k] for k in (0, 1, 2)]; nx = u[1] * v[2] - u[2] * v[1]; m.add('crysc' if nx > 0 and i % 3 == 0 else 'crysa' if nx > 0 or i % 4 == 1 else 'crysb' if i % 2 else 'crysd', t, [(0, 1, 2)])
            for a, b in ((0, 1), (1, 2)): m.beam('wall', t[a], t[b], .0022, .0022)
    shard([(.002, -.018, 0), (.040, -.020, 0), (.052, .012, 0), (.010, .020, 0)], [(-.020, -.034, .062), (.052, -.040, .046), (.082, .006, .072), (.010, .032, .060)], [(.014, -.012, .118), (.048, -.014, .112), (.060, .004, .100), (.022, .010, .120)], 1)
    shard([(-.042, -.016, 0), (-.006, -.018, 0), (-.004, .016, 0), (-.036, .018, 0)], [(-.090, -.024, .050), (-.020, -.032, .030), (-.006, .020, .056), (-.072, .024, .060)], [(-.086, -.010, .074), (-.034, -.014, .066), (-.016, .004, .088), (-.060, .006, .070)], 2)
    m.add('wall', [(x + .03, y - .034, T + .070), (x + .098, y - .02, T + .112), (x + .05, y + .01, T + .070)], [(0, 1, 2), (2, 1, 0)])
def slums(m, r, C):
    """街头艺术社区：没盖完的水泥高楼，顶上露着架子，外面挂满拼凑的小屋，天桥连着"""
    SH = ('sh1', 'sh2', 'sh3', 'sh4', 'sh5', 'sh5', 'conc', 'conc2', 'conc')
    B = ((-.905, .490, .074, .068, .265), (-.808, .560, .084, .072, .355), (-.710, .505, .072, .066, .300))
    for x, y, w, d, h in B:
        s = h * .74; f = .026; m.box('conc2', x, y, T, w + .03, d + .03, .022); m.box('conc2', x, y, T, w * .74, d * .74, s)
        for j in range(int(s / f) + 1): m.box('conc', x, y, T + .02 + j * f, w, d, .0075)
        z = T + .02 + (int(s / f)) * f
        for i in (-1, 0, 1):
            for j in (-1, 1): m.box('conc', x + i * (w / 2 - .005), y + j * (d / 2 - .005), T, .008, .008, s + .02)
        k = 0
        while z < T + h: 
            z += f; q = (.86, .74, .60)[min(k, 2)]; k += 1; m.box('conc', x, y, z, w * q, d * q, .0065)
            for i in (-1, 0, 1):
                for j in (-1, 1): m.box('conc2' if i else 'steel', x + i * w * q * .46, y + j * d * q * .46, z - f + .006, .006, .006, f + (.014 if z > T + h - f else 0))
        for i in (-1, 1): m.box('steel', x + i * (w / 2 + .004), y - d * .3, z - .11, .0042, .0042, .13); m.box('steel', x + i * (w / 2 + .004), y + d * .2, z - .10, .0042, .0042, .115)
        for _ in range(int(h * 150)):                                                          # 外面挂的小屋
            zz = T + .03 + f * r.randint(1, max(2, int(s / f) - 1)); ww, hh = r.uniform(.014, .030), r.uniform(.014, .024); k = r.choice(SH)
            if r.random() < .72: X = x + r.uniform(-.46, .46) * w; m.box(k, X, y - d / 2 - .004, zz, ww, .020, hh); roof(m, r.choice(SH), X, y - d / 2 - .005, zz + hh, ww + .004, .026, .12); r.random() < .30 and quad(m, r.choice(('glow', 'glowb', 'glowb', 'glow', 'glow', 'supp')), X, y - d / 2 - .0148, zz + .004, .007, .008)
            else: Y = y + r.uniform(-.4, .4) * d; m.box(k, x + w / 2 + .003, Y, zz, .018, ww, hh); roof(m, k, x + w / 2 + .003, Y, zz + hh, .022, ww + .003, .1)
    for (a, b, zz) in ((0, 1, .175), (1, 2, .215), (1, 2, .120)):
        p, q = B[a], B[b]; m.beam('steel', (p[0] + p[2] * .4, p[1], T + zz), (q[0] - q[2] * .4, q[1], T + zz + .015), .018, .006); m.beam('sh5', (p[0] + p[2] * .4, p[1], T + zz + .006), (q[0] - q[2] * .4, q[1], T + zz + .021), .014, .012)
    for i in range(26): x, y = r.uniform(-.78, -.655), r.uniform(.372, .455); C.hit(x, y, .008) and not (-.78 < x < -.66 and .40 < y < .46) or tree(m, r, x, y, T, r.uniform(.008, .012))
    for x, y, w, h, k in ((-.945, .425, .030, .028, 'sh1'), (-.905, .420, .034, .020, 'sh5'), (-.860, .465, .032, .036, 'conc'), (-.855, .425, .030, .022, 'sh4'), (-.765, .480, .030, .030, 'sh3'), (-.700, .440, .034, .024, 'conc'), (-.755, .440, .036, .020, 'sh2'), (-.740, .600, .034, .04, 'conc'), (-.890, .590, .034, .035, 'conc2')): m.box(k, x, y, T, w, .030, h); roof(m, r.choice(('conc', 'sh5', 'sh1')), x, y, T + h, w + .005, .035)

# ---------- 船和金像 ----------
def ship(m, r):
    x0, y0 = SHIP; an = math.radians(139); c, s = math.cos(an), math.sin(an); L = .285; W = .036; z0 = T - .006; P = lambda u, v, z: (x0 + c * u - s * v, y0 + s * u + c * v, z0 + z)
    S = [(-.50, .74, .82, .034), (-.38, .92, .94, .034), (-.18, 1.0, 1.0, .034), (.05, 1.0, .98, .036), (.20, .92, .84, .040), (.33, .68, .52, .046), (.43, .36, .20, .053), (.52, .03, .02, .062)]; w0 = [W * a for _, a, _, _ in S]
    V = [[P(u * L * (1 if u < .3 else 1 - .10 * (u - .3) / .22), -W * b, 0), P(u * L, -W * a, h), P(u * L, W * a, h), P(u * L * (1 if u < .3 else 1 - .10 * (u - .3) / .22), W * b, 0)] for u, a, b, h in S]
    for A, B in zip(V, V[1:]): m.add('ship2', A + B, [(0, 4, 5, 1), (2, 6, 7, 3)]); m.add('ship', A + B, [(1, 5, 6, 2)])
    m.add('ship2', V[0], [(0, 1, 2, 3)])
    for A, B, (u, a, b, h) in zip(V, V[1:], S):                                                          # 舷墙顶一圈白边、舷侧一道暗窗
        for i, sg in ((1, -1), (2, 1)): m.beam('ship', A[i], B[i], .005, .005)
        lo = lambda Q, i, j, t: tuple(Q[i][k] + (Q[j][k] - Q[i][k]) * t for k in (0, 1, 2)); g = -.0012
        for i, j in ((0, 1), (3, 2)): q = [lo(A, i, j, .60), lo(B, i, j, .60), lo(B, i, j, .80), lo(A, i, j, .80)]; o = (-s * (-1 if i == 0 else 1) * .0012, c * (-1 if i == 0 else 1) * .0012); u < .40 and m.add('shipd', [(p[0] + o[0], p[1] + o[1], p[2]) for p in q], [(0, 1, 2, 3)])
    for i, u in enumerate((-.34, -.27, -.17, -.06, .03, .12, .22)):                                        # 舷侧一片片斜的白翼板（官方图左舷那几道）
        a = lerp([(q[0], q[1]) for q in S], u) * W; b = .040 + .008 * (i % 2)
        for sg in (-1, 1): m.add('ship', [P(u * L, sg * (a + .0035), .002), P(u * L + .012, sg * (a + .0045), .002), P(u * L + .024, sg * (a + .003), b), P(u * L + .016, sg * (a + .003), b)], [(0, 1, 2, 3)])
    def deck(u0, u1, w, z, h, k, nose=.35):
        a = (u1 - u0) * L * nose; Q = [(u0 * L, -w), (u1 * L - a, -w), (u1 * L - a * .3, -w * .66), (u1 * L, 0), (u1 * L - a * .3, w * .66), (u1 * L - a, w), (u0 * L, w)]; m.prism(k, [P(u, v, 0)[:2] for u, v in Q], z0 + z, z0 + z + h)
    zz = .034
    for u0, u1, w in ((-.40, .26, .0295), (-.36, .22, .0265), (-.31, .17, .0235)):
        deck(u0 + .012, u1 - .012, w - .003, zz, .0085, 'shipd'); deck(u0, u1, w, zz + .0085, .0055, 'ship')
        for i in range(9):
            u = (u0 + .03 + i * (u1 - u0 - .16) / 8) * L
            if r.random() < .50: e = -1; v = (w - .003 + .0008) * 1; p = P(u, v, 0); q = P(u + .0085, v, 0); m.add('glowp', [(p[0], p[1], z0 + zz + .001), (q[0], q[1], z0 + zz + .001), (q[0], q[1], z0 + zz + .0078), (p[0], p[1], z0 + zz + .0078)], [(0, 1, 2, 3)])
        for v in (-.55, 0, .55): p = P((u0 + .012) * L - .0008, v * w, 0); a, b = p[0] + s * .0045, p[1] - c * .0045; A, B = p[0] - s * .0045, p[1] + c * .0045; m.add('glow', [(a, b, z0 + zz + .001), (A, B, z0 + zz + .001), (A, B, z0 + zz + .0075), (a, b, z0 + zz + .0075)], [(0, 1, 2, 3)])
        zz += .014
    ce = P(.02 * L, 0, 0)[:2]; m.prism('shipd', poly(14, .017, 0, *ce), z0 + zz, z0 + zz + .005); m.prism('ship', poly(14, .023, 0, *ce), z0 + zz + .005, z0 + zz + .010); m.prism('ship', poly(12, .014, 0, *ce), z0 + zz + .010, z0 + zz + .016)
    m.beam('ship', P(-.02 * L, 0, zz + .012), P(-.15 * L, 0, zz + .060), .011, .011); m.beam('ship', P(-.12 * L, 0, zz + .062), P(-.20 * L, 0, zz + .066), .019, .006); m.beam('ship', P(.16 * L, .008, zz - .01), P(.161 * L, .008, zz + .034), .0035, .004); m.beam('ship', P(.07 * L, -.006, zz + .01), P(.071 * L, -.006, zz + .030), .0035, .004)
    b0 = [P(-.42 * L, -.017, .030), P(-.42 * L, .017, .030), P(-.53 * L, 0, .024)]; tip = P(-.72 * L, .004, .142); m.add('ship', b0 + [tip], [(0, 1, 3), (1, 2, 3), (2, 0, 3)]); m.prism('ship2', [P(u * L, v, 0)[:2] for u, v in ((-.50, -.022), (-.42, -.022), (-.42, .022), (-.50, .022))], z0 + .034, z0 + .042)
    dog(m, *P(.355 * L, 0, 0)[:2], z0 + .046, math.radians(-64), .106)
    for u, v in ((.90, .10), (.98, .12)): pass
def blob(m, k, F, c, R, n=8, j=5):
    """一个椭球：F 把局部坐标变到城里"""
    V = [[F(c[0] + R[0] * math.sin(p) * math.cos(a), c[1] + R[1] * math.sin(p) * math.sin(a), c[2] + R[2] * math.cos(p)) for a in [i * 2 * math.pi / n for i in range(n)]] for p in [math.pi * (q + .001) / j if q == 0 else math.pi * min(q, j - .001) / j for q in range(j + 1)]]
    for a, b in zip(V, V[1:]): m.add(k, a + b, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
def dog(m, x, y, z, a, H):
    """金像：竖耳朵的小狗站着，两只前爪往两边张开。局部坐标：+X 朝它的左手边，-Y 是脸朝的方向"""
    a += math.pi / 2; c, s = math.cos(a), math.sin(a); F = lambda u, v, w: (x + (c * u - s * v) * H, y + (s * u + c * v) * H, z + w * H); C = F
    m.prism('ship', poly(10, .20 * H, 0, x, y), z - .008, z + .004); G = M()
    n = 10; B = [(.165, .130, .0), (.170, .135, .10), (.130, .115, .24), (.135, .118, .36), (.165, .125, .48), (.150, .110, .56), (.085, .080, .61)]; V = [[F(p * math.cos(t), q * math.sin(t), w) for t in [i * 2 * math.pi / n for i in range(n)]] for p, q, w in B]
    for i_, (A, D) in enumerate(zip(V, V[1:])): G.add('gold', A + D, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    blob(G, 'goldl', F, (0, -.02, .72), (.135, .125, .115)); blob(G, 'gold', F, (0, -.145, .685), (.062, .080, .048)); blob(G, 'goldd', F, (0, -.225, .69), (.024, .016, .018), 6, 4)
    for i in (-1, 1):
        P = [(i * .035, -.01, .79), (i * .150, .0, .77), (i * .165, .0, .86), (i * .135, .0, 1.02), (i * .060, .0, .90)]; Q = [(u, v + .05, w) for u, v, w in P]; k = len(P); G.add('goldl', [F(*p) for p in P + Q], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(j, k + j, k + (j + 1) % k, (j + 1) % k) for j in range(k)]); m.add('goldd', [F(i * .070, -.013, .81), F(i * .130, -.013, .80), F(i * .130, -.013, .93)], [(0, 1, 2), (2, 1, 0)])
        A = [F(i * .12, -.04, .50), F(i * .25, -.10, .485), F(i * .375, -.12, .535)]
        for p, q, w in ((A[0], A[1], .085), (A[1], A[2], .070)): G.beam('gold', (p[0], p[1], p[2] - .035 * H), (q[0], q[1], q[2] - .035 * H), w * H, w * H)
        blob(G, 'goldl', F, (i * .395, -.13, .545), (.052, .050, .045), 6, 4); blob(G, 'goldd', F, (i * .045, -.128, .745), (.018, .012, .018), 6, 4)
        blob(G, 'gold', F, (i * .085, -.085, .035), (.070, .100, .045), 6, 4)
    for k, (v, f) in G.d.items():                                                              # 按朝向分三档明暗，小了也看得出身子是圆的
        for q in f:
            n = [0, 0, 0]
            for i in range(len(q)): a, b = v[q[i]], v[q[(i + 1) % len(q)]]; n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
            l = math.sqrt(sum(t * t for t in n)) or 1; e = (.62 * n[0] - .18 * n[1] + .72 * n[2]) / l; m.add('goldd' if k == 'goldd' or e < -.12 else 'gold' if e < .34 else 'goldl', [v[i] for i in q], [tuple(range(len(q)))])

def boats(m, r):
    for x, y in ((-.30, -.23), (-.26, -.25), (-.46, -.30), (-.43, -.33), (.42, -.27), (.45, -.31), (.47, -.27), (-.06, -.22), (-.17, -.56)):
        m.prism('ship', [(x - .011, y - .003), (x + .008, y - .004), (x + .015, y), (x + .008, y + .004), (x - .011, y + .003)], T - .005, T + .001); h = r.uniform(.034, .046); m.add('sail', [(x + .002, y - .001, T + .003), (x - .011, y - .001, T + .004), (x + .002, y - .001, T + h)], [(0, 1, 2), (2, 1, 0)]); m.add('sail', [(x + .004, y - .001, T + .003), (x + .013, y - .001, T + .004), (x + .004, y - .001, T + h * .8)], [(0, 1, 2), (2, 1, 0)])
    for x, y, a in ((-.05, -.40, .2), (.30, -.22, -.3), (-.22, -.43, -.1), (.40, -.50, .15), (.48, -.55, -.2), (.06, -.13, .1), (-.40, -.52, .3), (-.02, -.30, .15)):
        c, s = math.cos(a), math.sin(a); G = lambda u, v: (x + c * u - s * v, y + s * u + c * v); m.prism('ship', [G(-.013, -.0045), G(.008, -.0045), G(.018, 0), G(.008, .0045), G(-.013, .0045)], T - .005, T + .003); m.box('ship2', *G(-.003, 0), T + .003, .010, .006, .005, a); m.add('foam', [(*G(-.014, -.003), T - .0044), (*G(-.014, .003), T - .0044), (*G(-.046, .007), T - .0044), (*G(-.046, -.007), T - .0044)], [(0, 1, 2, 3), (3, 2, 1, 0)]) if a < 0 else None

# ---------- 总装 ----------
def shore(m, r, D):
    """岸边：树带、棕榈、遮阳伞、路灯、小岛、泳池边的看台、红顶小屋"""
    n = len(COAST); L = []
    for i in range(n): (x, y), (X, Y) = COAST[i], COAST[(i + 1) % n]; l = math.hypot(X - x, Y - y); L.append((x, y, (Y - y) / l, -(X - x) / l, l))
    acc = 0
    for x, y, nx, ny, l in L:                                                                  # 顺着岸线往外走，找到沙滩外沿
        acc += l
        if acc < .044: continue
        acc = 0; o = 0
        while o < .2 and D.h(x + nx * o, y + ny * o) < 1.02: o += .004
        if o >= .2 or o < .012: continue
        X, Y = x + nx * o, y + ny * o; m.box('lamp', X + nx * .006, Y + ny * .006, T, .006, .006, .0085)
        if y > -.6 and r.random() < .62: palm(m, r, X + nx * .012 + r.uniform(-.01, .01), Y + ny * .012, T, r.uniform(.030, .042))
        for _ in range(3):
            q = r.uniform(.30, .80) * o; a, b = x + nx * q + r.uniform(-.014, .014), y + ny * q + r.uniform(-.01, .01)
            if .25 < D.h(a, b) < .9 and r.random() < .62: m.prism(r.choice(('wall', 'redr', 'cyan', 'oran', 'wall')), poly(6, .0068, 0, a, b), T + .008, T + .013, .15); m.box('bark', a, b, T - .002, .002, .002, .011)
    k = 0
    while k < 9500:
        k += 1; x, y = r.uniform(-.95, .93), r.uniform(-.72, .45)
        if not inside((x, y), IN) or not D.green(x, y) or D.h(x, y) < 1.06: continue
        if y > .13 and .12 < x < .44 and r.random() < .55: continue
        s = r.choice((.009, .011, .013, .015, .019)) * r.uniform(.85, 1.15); tree(m, r, x, y, T - .002, s)
    ix, iy = -.445, -.185; P = [(ix + .052 * (1 + .12 * math.sin(a * 3 + 1)) * math.cos(a), iy + .036 * (1 + .1 * math.cos(a * 4)) * math.sin(a)) for a in [i * 2 * math.pi / 14 for i in range(14)]]          # 圆石小岛
    m.prism('foam', [(ix + (a - ix) * 1.13, iy + (b - iy) * 1.16) for a, b in P], T - .01, T - .0040); m.prism('rock3', P, T - .01, T + .024, .88); m.prism('moss', [(ix + (a - ix) * .88, iy + (b - iy) * .88) for a, b in P], T + .024, T + .027)
    for i, (a, b) in enumerate(P): i % 2 or m.box(('rock', 'rock2')[i // 2 % 2], ix + (a - ix) * .97, iy + (b - iy) * .97, T - .01, .014, .012, .026, i * .45, .8)
    for _ in range(34): a, q = r.uniform(0, 6.28), math.sqrt(r.random()) * .78; tree(m, r, ix + .052 * q * math.cos(a), iy + .036 * q * math.sin(a), T + .024, r.uniform(.009, .014))
    for x, y in ((.655, -.165), (.745, -.355)): m.box('win', x, y, T, .034, .022, .040); m.box('wall', x, y, T + .040, .038, .026, .004); [m.box(('redr', 'wall', 'cyan')[i % 3], x, y - .012, T + .008 + i * .0062, .032, .003, .004) for i in range(5)]      # 沙滩上两块计分牌一样的看台
    x, y = -.60, .035; m.box('wall', x, y, T, .060, .022, .012); roof(m, 'redr', x, y, T + .012, .066, .028, .2)
def rimside(m, r, D, C):
    for _ in range(420):                                                                       # 艺术馆和山之间的绿坡
        x, y = r.uniform(-.68, -.32), r.uniform(.50, .665)
        if abs(x - GAL[0]) < .125 and abs(y - GAL[1]) < .075 or mheight(x, y) > .004 or C.hit(x, y): continue
        tree(m, r, x, y, T, r.uniform(.008, .014))
    """甲板四周：东沿一排树和灯，东南角的小广场，南岸的步道、棕榈和一座小码头"""
    for i in range(46): y = -.50 + i * .0225; i % 5 == 0 and m.box('lamp', .944, y, T, .006, .006, .0085); i % 5 and tree(m, r, .946 + r.uniform(-.004, .004), y, T, r.uniform(.009, .014))
    for i in range(30): x = -.60 + i * .0455; D.h(x, -.722) > 1 and (palm(m, r, x, -.722, T, r.uniform(.028, .038)) if i % 3 else tree(m, r, x, -.722, T, .011))
    for i in range(9): t = i / 8; x, y = .775 + .165 * t, -.725 + .160 * t; tree(m, r, x - .012, y + .006, T, r.uniform(.010, .015))
    m.box('pave', .505, -.600, T - .008, .016, .150, .012); m.box('wall', .505, -.540, T - .008, .080, .016, .012); m.box('lamp', .505, -.530, T + .004, .007, .007, .012)
    for i, x in enumerate((.476, .534)): m.prism('ship', [(x - .007, -.590), (x + .007, -.590), (x + .007, -.560), (x, -.546), (x - .007, -.560)], T - .005, T + .004); m.box('ship2', x, -.576, T + .004, .009, .016, .006)
    for i in range(18): y = -.36 + i * .040; D.h(-.782, y) > 1.3 and tree(m, r, -.782 + r.uniform(-.004, .004), y, T, r.uniform(.010, .015))
def track(m, r, D, C):
    """海湾北边的绿地：绕圈的赛道"""
    G = [(.130, .262), (.235, .240), (.355, .215), (.430, .240), (.440, .320), (.452, .430), (.400, .500), (.260, .510), (.185, .470), (.160, .370)]; m.prism('grass2', G, T, T + .003)
    for _ in range(260): x, y = r.uniform(.12, .50), r.uniform(.21, .535); inside((x, y), G) or C.hit(x, y, .012) or mheight(x, y) > .002 or D.h(x, y) < 1.5 or tree(m, r, x, y, T, r.uniform(.008, .014))
    for sc, k in ((.86, 'lane'), (.60, 'lane'), (.34, 'lane')):
        cx, cy = .300, .365; P = spline([(cx + (a - cx) * sc, cy + (b - cy) * sc) for a, b in G], 4)
        for p, q in zip(P, P[1:] + P[:1]): m.beam(k, (*p, T), (*q, T), .0105, .0042)
    m.box('wall', .290, .372, T, .054, .018, .016); roof(m, 'redr', .290, .372, T + .016, .058, .022)
    for _ in range(70): x, y = r.uniform(.12, .46), r.uniform(.23, .52); inside((x, y), G) and tree(m, r, x, y, T, r.uniform(.006, .010))
def build(m):
    r = random.Random(20); D = Deck(); hull(m, r); D.build(m); C = City(m, r, D); statue(m, *mountain(m, r)); gallery(m, r); C.towers()
    C.take(GAL[0], GAL[1], .27, .14); C.take(-.825, .545, .30, .30); C.take(.295, .365, .32, .30); C.take(-.60, .035, .08, .05)
    # 最西边的老街：三排两三层的彩色小楼，中间一条种棕榈的街
    K = ('pink', 'cyan', 'oran', 'pink', 'cyan', 'wall3'); last = None
    for X, w in ((-.922, .044), (-.873, .040), (-.812, .044)):
        y = -.40
        while y < .37:
            d = r.uniform(.036, .048)
            if C.free(X, y + d / 2, w, d, .002, 1.25): k = r.choice([q for q in K if q != last]); last = k; C.take(X, y + d / 2, w, d); oldh(m, r, X, y + d / 2, w, d, r.choice((.050, .056, .062, .072, .078)), k)
            y += d + .017
    for i in range(17): y = -.37 + i * .044; C.D.h(-.8425, y) > 1.2 and palm(m, r, -.8425, y, T, r.uniform(.034, .044))
    x, y = -.655, .270; m.add('wall2', [(x - .017, y - .012, T), (x + .017, y - .012, T), (x + .017, y + .012, T), (x - .017, y + .012, T), (x - .017, y - .010, T + .235), (x - .002, y - .010, T + .215), (x - .002, y + .010, T + .215), (x - .017, y + .010, T + .235)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); C.take(x, y, .04, .035)      # 官方图左边那座往上收窄的细塔
    for i in range(5): m.box('moss', x + .014 - .003 * i, y - .012, T + .03 + i * .04, .010, .008, .012)
    x, y = .815, -.135; w = .150                                                                 # 水道边那座一层层退台的白色长楼
    if True:
        for i in range(4): banded(m, r, x + i * .008, y + i * .006, Z + i * .016, w - i * .022, .058 - i * .010, .016, 'wall', 'win', .55, .016, i == 3)
        C.take(x, y, w + .01, .07)
    C.fill(-.79, .10, .06, .68, .16); C.fill(.10, .46, .20, .68, .16, hmin=1.5); C.fill(.44, .96, -.66, .68, .15, dy=.050, size=(.034, .042, .050, .058))
    slums(m, r, C); C.R.remove((.295, .365, .32, .30)); track(m, r, D, C); shore(m, r, D); rimside(m, r, D, C); ship(m, r); boats(m, r)

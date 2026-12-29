"""莱茵生命总部：照官方图 Avg_29_i11 搭。一层压一层的白色流线薄壳，西头圆而高、往东滑到贴地；腰间两条橙格栅；西边圆角矮楼和两道柱廊草顶；
东北深色玻璃盒子扣翘檐白顶，最东小圆盘亭子；西北两根方塔柱；北边半圈针叶树丘；正南直路带橙块。"""
from citykit import *
MAT = {
    'top': ('#e8e7e2', .55, 0), 'white': ('#d7d6d2', .6, 0), 'rib': ('#dcdbd6', .6, 0), 'soffit': ('#7f8c8d', .8, 0), 'conc': ('#b3b3ab', .8, 0),
    'glass': ('#2f5560', .25, 0), 'glassd': ('#22383f', .3, 0), 'glassl': ('#6c9ba0', .22, 0), 'dark': ('#172226', .7, 0), 'wood': ('#7a5a44', .7, 0),
    'orange': ('#bb4f26', .75, 0), 'oranged': ('#9f4120', .8, 0), 'orangeb': ('#e87b45', .7, 0), 'orangec': ('#cf683b', .7, 0), 'mark': ('#c2582f', .75, 0),
    'lawn': ('#74713a', .95, 0), 'lawn2': ('#666535', .95, 0), 'lawn3': ('#7e7a42', .95, 0), 'hedge': ('#4b5730', .95, 0), 'tree': ('#45512f', .95, 0), 'tree2': ('#566038', .95, 0),
    'pine': ('#3a4a42', .95, 0), 'pine2': ('#33413a', .95, 0), 'hill': ('#3a4838', .95, 0),
    'road': ('#839091', .8, 0), 'road2': ('#69777a', .8, 0), 'path': ('#a3a69d', .85, 0), 'line': ('#dedfd8', .7, 0), 'edge': ('#26343a', .8, 0), 'curb': ('#9aa19c', .8, 0), 'tower': ('#d2c7ba', .75, 0), 'towerd': ('#8f857b', .8, 0)}
G = .04                                   # 地块顶面

# ── 曲线 ─────────────────────────────────────────
class C:
    """过点的光滑曲线，不冲过头（单调三次插值）"""
    def __init__(s, P):
        s.x, s.y = [p[0] for p in P], [p[1] for p in P]; n = len(P); d = [(s.y[i + 1] - s.y[i]) / (s.x[i + 1] - s.x[i]) for i in range(n - 1)]; s.m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]
    def __call__(s, x):
        X, Y, M_ = s.x, s.y, s.m; x = min(max(x, X[0]), X[-1]); i = 0
        while i < len(X) - 2 and x > X[i + 1]: i += 1
        h = X[i + 1] - X[i]; t = (x - X[i]) / h; return Y[i] * (1 + 2 * t) * (1 - t) ** 2 + h * M_[i] * t * (1 - t) ** 2 + Y[i + 1] * t * t * (3 - 2 * t) + h * M_[i + 1] * t * t * (t - 1)
RIM = [(.003, .004), (.007, .003), (.009, -.003), (.008, -.011), (.003, -.019), (-.010, -.022), (-.03, -.023)]
class Shell:
    """一片弧形薄壳：南边线 S(x)、北边线 N(x)、边缘高 Z(x)，中间鼓 crown，西头圆 rw、东头圆 re。u=-1 是南沿，+1 是北沿"""
    def __init__(s, S, N, Z, crown=.02, rw=.12, re=.10, tilt=0): s.S, s.N, s.Z, s.c, s.rw, s.re, s.tilt = C(S), C(N), C(Z), crown, rw, re, tilt; s.x0, s.x1 = S[0][0], S[-1][0]; s.hm = max((s.N(x) - s.S(x)) / 2 for x in s.stations(40))
    def stations(s, n):
        a, b = int(n * .22), int(n * .16); L = s.x1 - s.x0 - s.rw - s.re; k = n - a - b
        return [s.x0 + s.rw * (1 - math.cos(math.pi / 2 * i / a)) for i in range(a)] + [s.x0 + s.rw + L * i / k for i in range(k)] + [s.x1 - s.re + s.re * math.sin(math.pi / 2 * i / b) for i in range(b + 1)]
    def cap(s, x):
        q = 1
        if x < s.x0 + s.rw: q = math.sqrt(max(0, 1 - ((s.x0 + s.rw - x) / s.rw) ** 2))
        if x > s.x1 - s.re: q = min(q, math.sqrt(max(0, 1 - ((x - s.x1 + s.re) / s.re) ** 2)))
        return q
    def mh(s, x): a, b = s.S(x), s.N(x); return (a + b) / 2, max(1e-5, (b - a) / 2 * s.cap(x))
    def y(s, x, u): m, h = s.mh(x); return m + h * u
    def z(s, x, u): m, h = s.mh(x); return s.Z(x) + s.c * (h / s.hm) * (1 - u * u) + s.tilt * h * u
    def at(s, x, u, e=0): return (x, s.y(x, u), s.z(x, u) + e)
    def has(s, x, y):
        if not s.x0 < x < s.x1: return None
        m, h = s.mh(x); u = (y - m) / h; return u if abs(u) < 1 else None
    def loop(s, n):
        X = s.stations(n); return [(x, -1) for x in X] + [(x, 1) for x in X[-2:0:-1]]
    def build(s, m, k='top', rim='white', n=110, nu=20, prof=RIM, sc=1):
        X = s.stations(n); U = [math.sin(math.pi / 2 * (-1 + 2 * j / nu)) for j in range(nu + 1)]; m.add(k, [s.at(x, u) for x in X for u in U], [(i * (nu + 1) + j, (i + 1) * (nu + 1) + j, (i + 1) * (nu + 1) + j + 1, i * (nu + 1) + j + 1) for i in range(len(X) - 1) for j in range(nu)])
        L = s.off(n, 0); R = [L] + [s.off(n, a * sc, b * sc) for a, b in prof]; q = len(L)
        for a, b in zip(R[:-1], R[1:]): m.add(rim if a is not R[-2] and a is not R[-3] else 'soffit', a + b, [(i, q + i, q + (i + 1) % q, (i + 1) % q) for i in range(q)])
    def off(s, n, o, dz=0):
        """边线往外推 o、抬 dz"""
        P = [s.at(x, u) for x, u in s.loop(n)]; q = len(P); r = []
        for i in range(q): a, b = P[i - 1], P[(i + 1) % q]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; r.append((P[i][0] + dy / L * o, P[i][1] - dx / L * o, P[i][2] + dz))
        return r
    def skirt(s, m, k, below, n=110, inset=.004, top=-.016, flare=.012, lines=0, mull=0, lk='white'):
        """壳子底下的玻璃带，一直落到下一层上，下脚往外撇一点；lines 是带子上的白横线，mull 是竖梃间距"""
        T = s.off(n, -inset, top); q = len(T); O = s.off(n, flare - inset); B = [(x, y, min(floor(x, y, below) - .012, t[2] - .002)) for (x, y, _), t in zip(O, T)]; m.add(k, B + T, [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)])
        P = lambda i, f, o: tuple(B[i][c] + (T[i][c] - B[i][c]) * f + o * nn[i][c] for c in (0, 1, 2)); nn = [((a[0] - b[0]) / .01, (a[1] - b[1]) / .01, 0) for a, b in zip(s.off(n, .01), s.off(n, 0))]
        for j in range(lines):
            f = .30 + .42 * (j + .5) / lines; A = [P(i, f, .008) for i in range(q)] + [P(i, f + .13, .008) for i in range(q)] + [P(i, f + .13, -.004) for i in range(q)]; m.add(lk, A, [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)] + [(q + i, q + (i + 1) % q, 2 * q + (i + 1) % q, 2 * q + i) for i in range(q)])
        if mull:
            d = 0
            for i in range(q - 1):
                d += math.hypot(T[i + 1][0] - T[i][0], T[i + 1][1] - T[i][1])
                if d > mull: d = 0; a, b, c, e = P(i, 0, .006), P(i, 1, .006), P(i + 1, 0, .006), P(i + 1, 1, .006); L = math.hypot(c[0] - a[0], c[1] - a[1]) or 1; f = min(1, .009 / L); g = lambda u, v: tuple(u[t] + (v[t] - u[t]) * f for t in (0, 1, 2)); m.add(lk, [a, g(a, c), g(b, e), b], [(0, 1, 2, 3)])
    def strip(s, m, k, P, w, e=.004, t=.006, n=14):
        """贴着壳面走的一条：P 是 (x,u) 折线，w 宽，e 离面多高，t 厚"""
        Q = []
        for (a, b), (c, d) in zip(P[:-1], P[1:]): Q += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
        Q.append(P[-1]); A = [(x, s.y(x, u)) for x, u in Q]; V = []
        for i, (x, y) in enumerate(A):
            p, q = A[max(0, i - 1)], A[min(len(A) - 1, i + 1)]; dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * w / 2, dx / L * w / 2
            for sg in (-1, 1):
                X, Y = x + sg * nx, y + sg * ny; mm, h = s.mh(X); u = max(-1.05, min(1.05, (Y - mm) / h)); Z = s.z(X, u) + e; V += [(X, Y, Z), (X, Y, Z + t)]
        F = []
        for i in range(len(A) - 1): a = i * 4; F += [(a + 1, a + 5, a + 7, a + 3), (a, a + 4, a + 5, a + 1), (a + 2, a + 3, a + 7, a + 6)]
        m.add(k, V, F + [(0, 1, 3, 2), (len(V) - 4, len(V) - 2, len(V) - 1, len(V) - 3)])
    def patch(s, m, k, xa, xb, ua, ub, e=.003, nx=30, nu=6):
        """贴在壳面上的一片：ua、ub 是随 x 变的下边和上边"""
        fa, fb = (ua if callable(ua) else lambda x: ua), (ub if callable(ub) else lambda x: ub); V = []
        for i in range(nx + 1):
            x = xa + (xb - xa) * i / nx; a, b = fa(x), fb(x); V += [s.at(x, a + (b - a) * j / nu, e) for j in range(nu + 1)]
        q = nu + 1; m.add(k, V, [(i * q + j, (i + 1) * q + j, (i + 1) * q + j + 1, i * q + j + 1) for i in range(nx) for j in range(nu)])
    def sliver(s, m, k, A, w, e=.003, n=26):
        """贴着壳面的一道长天窗，两头收尖；A 是 (x,u) 三个点：头、腰、尾"""
        V = []
        for i in range(n + 1):
            t = i / n; x, u = ((1 - t) ** 2 * A[0][j] + 2 * t * (1 - t) * A[1][j] + t * t * A[2][j] for j in (0, 1)); d = w / 2 * math.sin(math.pi * min(max(t, .0004), .9996)) ** .62
            for q in (-d, d): y = s.y(x, u) + q; V.append((x, y, s.z(x, (y - s.mh(x)[0]) / s.mh(x)[1]) + e))
        m.add(k, V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)])
    def leaf(s, m, k, xa, xb, ua, ub, e=.004, nx=36, nu=4, p=.6):
        """两头收尖的一片（草地、玻璃）"""
        fa, fb = (ua if callable(ua) else lambda x: ua), (ub if callable(ub) else lambda x: ub)
        def f(x, w): q = math.sin(math.pi * min(.985, max(.015, (x - xa) / (xb - xa)))) ** p; a, b = fa(x), fb(x); return (a + b) / 2 + w * (b - a) / 2 * q
        s.patch(m, k, xa, xb, lambda x: f(x, -1), lambda x: f(x, 1), e, nx, nu)
    def sheet(s, m, k, xa, xb, u, e, nx=60, nu=10):
        """壳面北半边再叠一片薄的，南边露出一道台阶"""
        E = lambda x: e * min(1, 5 * (x - xa) / (xb - xa), 3 * (xb - x) / (xb - xa)); X = [xa + (xb - xa) * i / nx for i in range(nx + 1)]; q = nu + 1; m.add(k, [s.at(x, u(x) + (.985 - u(x)) * j / nu, E(x)) for x in X for j in range(q)], [(i * q + j, (i + 1) * q + j, (i + 1) * q + j + 1, i * q + j + 1) for i in range(nx) for j in range(nu)]); m.add('white', [s.at(x, u(x), a) for x in X for a in (-.002, E(x))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(nx)])
def floor(x, y, below):
    for b in below:
        u = b.has(x, y)
        if u is not None: return b.z(x, u)
    return G

# ── 主楼五层壳，从上到下 ──────────────────────────
L5 = Shell([(-.48, .075), (-.25, .050), (-.05, .040), (.12, .050), (.30, .050), (.62, -.02)], [(-.48, .40), (-.25, .455), (-.08, .465), (.10, .415), (.30, .290), (.62, .07)], [(-.48, .258), (-.32, .280), (-.12, .290), (.08, .256), (.28, .188), (.44, .140), (.62, .110)], .036, .24, .10)
L4 = Shell([(-.465, -.005), (-.28, -.045), (-.10, -.070), (.10, -.085), (.28, -.110), (.46, -.105), (.70, -.06)], [(-.465, .33), (-.25, .40), (-.05, .42), (.12, .39), (.32, .27), (.70, .02)], [(-.465, .203), (-.30, .224), (-.10, .230), (.10, .192), (.28, .144), (.46, .116), (.70, .092)], .018, .22, .10)
L3 = Shell([(-.44, -.055), (-.28, -.090), (-.10, -.115), (.10, -.145), (.30, -.180), (.50, -.175), (.78, -.14)], [(-.44, .25), (-.25, .33), (.10, .35), (.35, .21), (.78, -.07)], [(-.44, .168), (-.28, .188), (-.10, .193), (.10, .164), (.30, .126), (.50, .104), (.78, .078)], .008, .20, .09)
L2 = Shell([(-.41, -.140), (-.26, -.205), (-.10, -.245), (.10, -.280), (.30, -.310), (.50, -.300), (.70, -.260), (.94, -.21)], [(-.41, .15), (-.24, .26), (.10, .28), (.40, .10), (.94, -.15)], [(-.41, .136), (-.26, .153), (-.08, .155), (.10, .136), (.28, .106), (.48, .086), (.70, .070), (.94, .048)], .010, .17, .07)
L0 = Shell([(-.42, -.24), (-.25, -.320), (.10, -.350), (.36, -.330), (.56, -.24)], [(-.42, .1), (.56, -.10)], [(-.42, .094), (.20, .094), (.40, .078), (.56, .058)], .0, .13, .06)

def hull(m):
    # 底层：横梁一样的平台，下面是门厅
    L0.build(m, 'white', 'white', 90, 6, sc=.8); T = L0.off(90, -.006, -.012); q = len(T); m.add('conc', [(x, y, G - .02) for x, y, _ in T] + T, [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)])
    def face(k, xa, xb, o, z0, z1, n=8):
        """门厅立面上的一块，顺着平台边线走，比墙面凸出 o"""
        X = [xa + (xb - xa) * i / n for i in range(n + 1)]; m.add(k, [(x, L0.S(x) + .006 - o, z0) for x in X] + [(x, L0.S(x) + .006 - o, z1) for x in X] + [(x, L0.S(x) + .012, z1) for x in X], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)] + [(n + 1 + i, n + 2 + i, 2 * n + 3 + i, 2 * n + 2 + i) for i in range(n)])
    face('dark', -.31, -.03, .003, G - .01, .084); face('dark', .035, .185, .003, G - .01, .080); face('glassd', .27, .50, .003, G - .01, .080)
    m.box('conc', .012, -.358, G - .01, .040, .030, .040); m.box('conc', .218, -.356, G - .01, .060, .030, .040)
    for i in range(3): m.box('path', .11, -.352 - i * .013, G - .01, .150, .014, .022 - i * .005)
    # 眼形开口里的弯橙片：一面往后仰的坡
    eye = C([(-.35, 0), (-.29, .55), (-.17, 1), (-.02, .88), (.12, .45), (.21, 0)]); yb = lambda x: L0.y(x, -1) + .012; yt = lambda x: L2.y(x, -1) + .002; zt = lambda x: max(.096, L2.Z(x) - .014)
    def E_(x, v): a = yb(x); b = max(a + .001, yt(x)); return (x, a + (b - a) * v, .093 + (zt(x) - .093) * v)
    n = 60; X = [-.405 + .76 * i / n for i in range(n + 1)]; m.add('rib', [E_(x, v) for x in X for v in (0, .5, 1)], [(i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j) for i in range(n) for j in (0, 1)])
    m.add('soffit', [(x, *E_(x, .5 + s_ * .5 * min(1, eye(x) + .06))[1:2], E_(x, .5 + s_ * .5 * min(1, eye(x) + .06))[2] + .002) for x in X[4:-9] for s_ in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(X) - 14)])
    x = -.325; i = 0
    while x < .19:
        h = eye(x); w = .0085; V = []; i += 1
        for j in range(8):
            v = .5 + (j / 7 - .5) * .94 * h; xx = x + .040 * v * v - .012; p = E_(xx, v); V += [(p[0] - w, p[1] - .010, p[2] + .003), (p[0] + w, p[1] - .010, p[2] + .003), (p[0] + w, p[1] + .004, p[2] + .003), (p[0] - w, p[1] + .004, p[2] + .003)]
        m.add('orangeb' if i % 3 else 'orangec', V, [(j * 4, j * 4 + 1, j * 4 + 5, j * 4 + 4) for j in range(7)] + [(j * 4 + 1, j * 4 + 2, j * 4 + 6, j * 4 + 5) for j in range(7)] + [(j * 4 + 3, j * 4, j * 4 + 4, j * 4 + 7) for j in range(7)] + [(28, 29, 30, 31)]); x += .031
    # 第二层：橙格栅
    L2.build(m, n=330, nu=50); L2.skirt(m, 'glassd', [L0], n=330); ys = lambda x, d: (L2.S(x) + d - L2.mh(x)[0]) / L2.mh(x)[1]          # 离南沿 d 处的 u
    L2.leaf(m, 'soffit', -.345, .80, lambda x: ys(x, .014), lambda x: ys(x, .112 - .076 * max(0, x) / .74), .002, 60, 3, .6)
    for i in range(18):                                                                                  # 西段：顺着弧往右下斜的长片
        x = -.325 + i * .0265; w = min(1, (i + 2) / 5); L2.strip(m, 'orange' if i % 4 else 'oranged', [(x, ys(x, .028 + .076 * w)), (x + .058, ys(x + .058, .018))], .0130, .003, .0035, 5)
    for i in range(25):                                                                                  # 东段：白肋朝右下，橙片朝右上，叠成格子
        x = .06 + i * .0275; d = .112 - .072 * i / 25; i < 22 and L2.strip(m, 'white', [(x - .03, ys(x - .03, d)), (x + .035, ys(x + .035, .012))], .0085, .003, .003, 5)
        if i < 23: L2.strip(m, 'orange' if i % 4 else 'oranged', [(x + .02, ys(x + .02, .010)), (x + .092, ys(x + .092, d * .88))], .0115, .006, .003, 5)
    L2.leaf(m, 'lawn', .20, .90, lambda x: ys(x, .122 - .100 * (x - .20)), .5, .004, 50, 4)
    for i in range(9): x = .47 + i * .036; m.box('white', x, L2.S(x) - .008, G - .005, .010, .009, L2.Z(x) - G - .008)          # 东尾巴底下一排白柱
    # 第三层：细双线
    L3.build(m, n=330, nu=24); L3.skirt(m, 'glassd', [L2, L0], n=330); L3.leaf(m, 'lawn2', .30, .755, -.62, .10, .004, 40, 3, .8)
    # 第四层：白坡，天窗肋，斜玻璃
    L4.build(m, n=330, nu=50); L4.skirt(m, 'glassd', [L3, L2, L0], n=330); u4 = lambda x, d: (L4.S(x) + d - L4.mh(x)[0]) / L4.mh(x)[1]
    L4.leaf(m, 'glassd', -.33, .17, lambda x: u4(x, .030 + .05 * max(0, x + .20)), lambda x: u4(x, .122), .003, 40, 4, .5)
    for i in range(15): x = -.305 + i * .0275; L4.strip(m, 'rib', [(x - .016, u4(x - .016, .122)), (x + .030, u4(x + .030, .026 + .05 * max(0, x + .20)))], .0125, .004, .006, 5)
    L4.leaf(m, 'glassd', .10, .64, lambda x: u4(x, .068 - .06 * (x - .13)), lambda x: u4(x, .17), .003, 40, 4, .4)
    for i in range(9): x = .125 + i * .048; L4.strip(m, 'glassl' if i % 3 else 'glass', [(x, u4(x, .158)), (x + .056, u4(x + .056, .068 - .06 * (x - .07)))], .026, .004, .0015, 5)
    # 顶层：大白壳，开几条斜的长天窗
    L5.build(m, n=420, nu=80, sc=1.15); L5.skirt(m, 'glassd', [L4, L3, L2, L0], n=420, lines=2, flare=.018)
    cr = C([(-.42, .12), (-.24, .40), (-.02, .47), (.20, .36), (.40, .12), (.60, -.20)]); L5.sheet(m, 'top', -.42, .57, cr, .013, 300, 40)
    for A, e in ((((-.38, -.20), (-.20, -.04), (.02, -.50)), .005), (((-.20, .06), (.02, .12), (.27, -.46)), .005), (((-.18, .74), (.05, .80), (.33, .50)), .018)): L5.sliver(m, 'glass', A, .021, e, 90)

# ── 东北盒子、圆盘亭子 ───────────────────────────
def east(m):
    x, y, w, d, h = .44, .275, .25, .17, .190; m.box('glassd', x, y, G, w, d, h)
    for i in range(6): m.box('soffit', x - w / 2 + (i + .5) * w / 6, y - d / 2 - .003, G, .010, .008, h)
    for i in range(4): m.box('soffit', x + w / 2 + .003, y - d / 2 + (i + .5) * d / 4, G, .008, .010, h)
    m.box('glassl', x + .02, y - d / 2 - .002, .178, w - .06, .006, .040); m.box('white', x, y, .160, w + .018, d + .018, .011)
    R = Shell([(.12, .22), (.30, .170), (.60, .160)], [(.12, .36), (.30, .385), (.60, .385)], [(.12, .236), (.28, .234), (.42, .250), (.60, .288)], .014, .12, .014); R.build(m, n=210, nu=30)
    disc = lambda x, y, rx, ry, z, c, tl=0: Shell([(x - rx, y - ry), (x + rx, y - ry)], [(x - rx, y + ry), (x + rx, y + ry)], [(x - rx, z - tl), (x + rx, z + tl)], c, rx, rx)
    A, B = disc(.72, .205, .135, .108, .088, .004), disc(.735, .215, .125, .102, .146, .020, -.006); m.beam('white', (.54, .21, .088), (.66, .21, .088), .09, .012)
    A.build(m, n=180, nu=20); A.skirt(m, 'glassd', [], 180, inset=.014, flare=.004, mull=.045); B.build(m, n=180, nu=36); B.skirt(m, 'glass', [A], 180, inset=.012, flare=.002, mull=.045)

# ── 西边：圆角矮楼、两道柱廊草顶 ─────────────────
def rround(x0, x1, y0, y1, z, r, crown=.0, zz=None): return Shell([(x0, y0), (x1, y0)], [(x0, y1), (x1, y1)], zz or [(x0, z), (x1, z)], crown, r, r)
def west(m, r):
    A, B = rround(-.80, -.375, -.13, .13, .108, .11), rround(-.82, -.365, -.115, .155, .158, .12, .006)
    m.box('wood', -.58, .0, G - .01, .35, .235, .045); m.box('glass', -.65, -.119, G, .20, .008, .034); m.box('wood', -.46, -.126, G + .008, .16, .02, .020)
    A.build(m, n=180, nu=8); A.skirt(m, 'glassd', [], 180, flare=-.004); B.build(m, n=180, nu=16); B.skirt(m, 'glassd', [A], 180, flare=.008, lines=1, lk='wood'); B.patch(m, 'lawn', -.805, -.38, -.90, .90, .004, 40, 8)
    for cx, cu, n, sx in ((-.70, .35, 9, .06), (-.52, .10, 10, .07), (-.60, -.45, 4, .05), (-.43, .55, 5, .025)):
        for _ in range(n): x, u = cx + r.gauss(0, sx * .6), cu + r.gauss(0, .22); abs(u) < .8 and tree(m, r, *B.at(x, u), r.uniform(.012, .024))
    # 柱廊：草顶边线一起一伏，下面一排白柱
    T1 = Shell([(-.93, -.205), (-.78, -.240), (-.62, -.215), (-.46, -.245), (-.31, -.300)], [(-.93, -.10), (-.60, -.11), (-.31, -.20)], [(-.93, .104), (-.75, .098), (-.60, .084), (-.45, .094), (-.31, .094)], .0, .02, .05)
    T2 = Shell([(-.88, -.365), (-.70, -.385), (-.50, -.365), (-.30, -.375), (-.10, -.405)], [(-.88, -.26), (-.60, -.255), (-.10, -.350)], [(-.88, .074), (-.65, .084), (-.45, .080), (-.10, .064)], .0, .02, .04)
    for T, a, b in ((T1, -.90, -.35), (T2, -.85, -.16)):
        T.build(m, 'white', 'white', 60, 4, sc=.75); T.patch(m, 'lawn3', T.x0 + .012, T.x1 - .03, -.70, .95, .004, 50, 5); T.skirt(m, 'glassd', [], 60, .026, -.010, 0); n = round((b - a) / .036)
        for i in range(n + 1): x = a + (b - a) * i / n; m.box('white', x, T.S(x) - .001, G - .005, .011, .009, T.Z(x) - G - .005)

# ── 树、塔柱、树丘 ───────────────────────────────
def tree(m, r, x, y, z, s, k=None):
    """一小团树冠。随机数取的次数和近景那份一样，树的位置、大小才不变；形状近看要圆，用自己的随机数捏成几团"""
    a = r.uniform(0, 1); h = s * r.uniform(1.0, 1.5); J = [r.uniform(.84, 1.16) for _ in range(24)]; k = k or ('tree' if r.random() < .66 else 'tree2'); q = random.Random(int((x * 911 + y * 577) * 1e4)); n = 14
    for i in range(5):
        t = a + i * 1.257; f, g = (0, 1) if i == 4 else (s * .46 * J[i], q.uniform(.60, .78)); cx, cy, R, z0, H = x + f * math.cos(t), y + f * math.sin(t), s * .98 * g, z - s * .12, (h + s * .12) * (1.0 if i == 4 else q.uniform(.62, .88)); V = []
        for u in (.0, .22, .45, .66, .84, .95):
            w = R * (1 - (2 * u - .84) ** 2 if u < .42 else 1 - ((u - .42) / .58) ** 2) ** .5 * (.94 if u else 1)
            V += [(cx + w * (1 + .10 * math.sin(3 * b + J[i] * 40 + u * 9) + .05 * math.sin(7 * b + u * 23 + i)) * math.cos(b), cy + w * (1 + .10 * math.sin(3 * b + J[i] * 40 + u * 9) + .05 * math.sin(7 * b + u * 23 + i)) * math.sin(b), z0 + H * u) for b in (o * 2 * math.pi / n for o in range(n))]
        m.add(k, V + [(cx, cy, z0 + H)], [(e * n + o, e * n + (o + 1) % n, (e + 1) * n + (o + 1) % n, (e + 1) * n + o) for e in range(5) for o in range(n)] + [(5 * n + o, 5 * n + (o + 1) % n, 6 * n) for o in range(n)])
def pine(m, r, x, y, z, s):
    """针叶树：两层尖锥"""
    k = 'pine' if r.random() < .6 else 'pine2'; h = s * r.uniform(2.6, 3.7); m.prism(k, poly(6, s, r.random(), x, y), z - .01, z + h * .62, .28); m.prism(k, poly(6, s * .68, r.random(), x, y), z + h * .42, z + h, .06)
_h = random.Random(5); _T = [_h.random() for _ in range(1024)]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); g = lambda a, b: _T[(a * 73 + b * 179 + s * 311) & 1023]; return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v
HR = C([(-1.2, .03), (-.86, .06), (-.50, .125), (-.24, .100), (.10, .135), (.44, .100), (.76, .120), (1.2, .03)]); S1 = lambda a: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, a)))
def rim_in(x, y):
    """离地块边多远（里面为正）"""
    b = 9
    for i in range(len(PLOT)): (ax, ay), (bx, by) = PLOT[i], PLOT[(i + 1) % len(PLOT)]; b = min(b, ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / math.hypot(bx - ax, by - ay))
    return b
def hz(x, y):
    """树丘的高度：北边半圈，里外都有进有出"""
    d = 1 - ((x / 1.02) ** 2 + ((y + .02) / .80) ** 2) + .12 * (vn(x * 5, y * 5, 3) - .5); return HR(x) * S1((.36 - d) / .22) * S1((y - .10 - .16 * vn(x * 3.2, 4, 7)) / .20) * S1((rim_in(x, y) + .005) / .09)
def hill(m, r):
    n = 70; k = 40; P = lambda i, j: (-1.0 + 2.0 * i / n, .02 + .80 * j / k); V = [(*P(i, j), G - .006 + hz(*P(i, j))) for i in range(n + 1) for j in range(k + 1)]; m.add('hill', V, [q for i in range(n) for j in range(k) for q in [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1)] if max(V[t][2] for t in q) > G and all(rim_in(V[t][0], V[t][1]) > -.001 for t in q)])
    y = .82
    while y > .06:
        x = -1.0 + r.uniform(0, .03)
        while x < 1.0:
            a, b = x + r.uniform(-.016, .016), y + r.uniform(-.014, .014); h = hz(a, b); c = vn(a * 7, b * 7, 11); x += .030
            if rim_in(a, b) < .012 or h < .010 or c < .05 or (h < .03 and r.random() < .5): continue
            if h < .035 and r.random() < .45: tree(m, r, a, b, G + h, r.uniform(.016, .028)); continue
            pine(m, r, a, b, G + h, r.uniform(.012, .019) * (.75 + .75 * c))
        y -= .026
def towers(m):
    for x, y, h in ((-.755, .43, .60), (-.60, .47, .50)):
        m.box('tower', x, y, G - .02, .050, .042, h - G + .02); m.box('towerd', x + .006, y - .0215, G, .007, .004, h - G - .03); m.box('tower', x + .017, y, h - .002, .016, .042, .010)

# ── 地块、草坪、路 ───────────────────────────────
PLOT = [(-.97, -.46), (-.60, -.70), (-.12, -.80), (.42, -.80), (.95, -.50), (.97, .46), (.72, .75), (-.68, .78), (-.97, .56)]
RX = .11
UP = .04                                  # 整组楼往北挪，给门前直路让长度
def slab(m, k, P, z=.0025, z0=None): m.prism(k, P, z0 if z0 is not None else G - .01, G + z)
def ribbon(m, k, P, w, z=.004, n=10):
    """地上弯的一条路"""
    Q = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; Q += [tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)) for t in [q / n for q in range(n)]]
    V = []
    for i in range(len(Q)): a, b = Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; V += [(Q[i][0] + dy / L * w / 2, Q[i][1] - dx / L * w / 2, G + z), (Q[i][0] - dy / L * w / 2, Q[i][1] + dx / L * w / 2, G + z)]
    m.add(k, V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(Q) - 1)])
def ground(m, r):
    m.prism('edge', PLOT, -.3, G - .010); m.prism('curb', PLOT, G - .012, G - .002); m.prism('lawn', PLOT, G - .010, G, .985)
    c = (sum(p[0] for p in PLOT) / len(PLOT), sum(p[1] for p in PLOT) / len(PLOT)); IN = [(c[0] + (x - c[0]) * .975, c[1] + (y - c[1]) * .975) for x, y in PLOT]
    for i in range(-22, 20):                                                                             # 修剪出来的草坪条纹
        a = i * .058
        if i % 2 or abs(a - RX + .13) < .13: continue
        P = clip([(a - .10, -.9), (a - .042, -.9), (a + .10, .10), (a + .042, .10)], IN)
        if len(P) > 2: m.add('lawn2', [(x, y, G + .0008) for x, y in P], [tuple(range(len(P)))])
    y0, y1 = -.80, -.345; Q = lambda a, b, c, d: clip([(a, c), (b, c), (b, d), (a, d)], PLOT)
    slab(m, 'road', Q(RX - .094, RX + .094, y0, y1), .004); slab(m, 'path', [(-.16, -.345), (-.10, -.395), (.33, -.395), (.42, -.33)], .0035)
    for s in (-1, 1): slab(m, 'line', Q(RX + s * .078 - .007, RX + s * .078 + .007, y0, -.385), .0055); slab(m, 'curb', Q(RX + s * .106 - .010, RX + s * .106 + .010, y0, -.40), .008)
    slab(m, 'road2', Q(RX - .003, RX + .003, y0, -.41), .005); slab(m, 'road2', Q(RX + .004, RX + .068, -.72, -.712), .005)
    for a, b in ((-.782, -.670), (-.592, -.532), (-.480, -.446), (-.412, -.392)): slab(m, 'mark', Q(RX - .058, RX - .012, a, b), .006)
    slab(m, 'mark', Q(RX - .084, RX + .084, -.378, -.369), .006)
    for s in (-1, 1):
        for a, b in ((-.765, -.655), (-.64, -.53), (-.515, -.43)): m.box('hedge', RX + s * .142, (a + b) / 2, G, .034, b - a, .028)
def clip(P, Q):
    """凸多边形裁剪，都按逆时针"""
    for i in range(len(Q)):
        (ax, ay), (bx, by) = Q[i], Q[(i + 1) % len(Q)]; f = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax); o = []
        for j in range(len(P)):
            a, b = P[j], P[(j + 1) % len(P)]; u, v = f(a), f(b)
            if u >= 0: o.append(a)
            if (u >= 0) != (v >= 0): t = u / (u - v); o.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        P = o
        if len(P) < 3: return []
    return P
def sweep(m, k, P, w, h, n=10, ribs=0):
    """草坡里一道弯的矮墙，两头矮下去；ribs 是墙面竖肋的间距"""
    f, g = C([(i, p[0]) for i, p in enumerate(P)]), C([(i, p[1]) for i, p in enumerate(P)]); N = (len(P) - 1) * n; Q = [(f(i / n), g(i / n)) for i in range(N + 1)]; V = []; a = 0
    for i, (x, y) in enumerate(Q): hh = G + h * min(1, .25 + 3.2 * min(i, N - i) / (N + 1)); V += [(x, y - w / 2, G - .01), (x, y - w / 2, hh), (x, y + w / 2, hh), (x, y + w / 2, G - .01)]
    m.add(k, V, [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(N) for j in range(3)] + [(0, 1, 2, 3), (4 * N + 3, 4 * N + 2, 4 * N + 1, 4 * N)])
    if ribs:
        for p, q, i in zip(Q[:-1], Q[1:], range(N)):
            L = math.hypot(q[0] - p[0], q[1] - p[1]); a += L
            while a > ribs: a -= ribs; t = 1 - a / L; m.box('soffit', p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - w / 2 - .003, G - .005, .010, .010, (V[4 * i + 1][2] - G) * .85 + .005)
    return Q
def berm(m, k, Q, d, h, n=6):
    """矮墙后面的草坡：贴着墙顶，往北慢慢落回地面"""
    V = []; N = len(Q) - 1
    for i, (x, y) in enumerate(Q):
        hh = h * min(1, .25 + 3.2 * min(i, N - i) / (N + 1))
        for j in range(n + 1): t = j / n; V.append((x - .10 * d * t, y + d * t, G + .001 + hh * (1 - t) ** 1.4 * (1 + .9 * t)))
    m.add(k, V, [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(N) for j in range(n)])
def garden(m, r):
    ribbon(m, 'path', [(.2, -.40), (.32, -.385), (.56, -.375), (.78, -.31), (.95, -.20), (1.1, -.1)], .030)
    ribbon(m, 'path', [(.1, -.45), (.0, -.455), (-.22, -.475), (-.50, -.465), (-.76, -.49), (-.9, -.5)], .034)
    ribbon(m, 'path', [(.95, -.4), (.90, -.21), (.86, -.05), (.90, .06), (.89, .13), (.8, .2)], .026)
    # 东南的草坡和两道弯的挡墙
    berm(m, 'lawn3', sweep(m, 'white', [(.285, -.655), (.46, -.690), (.66, -.625), (.82, -.505)], .014, .030), .12, .030); berm(m, 'lawn3', sweep(m, 'conc', [(.33, -.490), (.52, -.515), (.72, -.445), (.90, -.305)], .012, .026, ribs=.026), .09, .026)
    for x, y, w, d, a in ((-.52, -.575, .19, .030, -.12), (-.26, -.610, .17, .030, -.12)): m.box('hedge', x, y, G, w, d, .028, a)
    def grp(n, x, y, sx, sy, a, b):
        for _ in range(n): tree(m, r, x + r.uniform(-sx, sx), y + r.uniform(-sy, sy), G, r.uniform(a, b))
    for q in ((5, -.10, -.415, .06, .010, .014, .022), (3, .27, -.405, .03, .008, .014, .021), (10, .50, -.345, .12, .012, .014, .024), (10, .74, -.275, .08, .020, .014, .026), (8, .92, -.08, .02, .10, .018, .030), (8, .80, .02, .06, .04, .018, .030), (6, -.90, -.02, .03, .10, .02, .03), (6, -.30, -.665, .14, .02, .014, .022), (5, .66, .0, .06, .02, .014, .022), (6, .66, -.545, .10, .012, .012, .020)): grp(*q)

def build(m):
    r = random.Random(29); ground(m, r); b = M(); hull(b); east(b); west(b, r)
    for k, (v, f) in b.d.items(): m.add(k, [(x, y + UP, z) for x, y, z in v], f)
    towers(m); hill(m, r); garden(m, r)

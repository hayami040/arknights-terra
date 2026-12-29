"""布列斯克：极夜边上的一座冷清小城。照官方唯一一张街景 Avg_bg_66_g1_bleskstreet.png 搭：
十层上下的方块住宅楼，三四栋一组错开站（中间褪色暗红褐、一截截错开、右翼往后折；右边灰蓝、一摞摞封闭阳台往前凸、压着缩进去的底层；远处浅色长板楼），
楼间大片空雪地和压出来的弯路，楼脚几条白灯管，零星黄窗；外圈是矮而齐的条楼，东侧两三栋长厂房加一根烟囱。
地面高度 gz(x, y)：东边 0.035，往西抬到约 0.18～0.21（那边地形高），四周收成雪坡埋到 -0.3。"""
from citykit import *
MAT = {'snow': ('#c3cddd', .9, 0), 'field': ('#d6e0ea', .9, 0), 'old': ('#a9b7c8', .92, 0), 'road': ('#2a3b4a', .9, 0), 'lane': ('#4a5d70', .92, 0), 'soil': ('#4a3d34', .95, 0),
       'blue': ('#33495c', .8, 0), 'blue2': ('#415a70', .8, 0), 'blued': ('#1e2d3a', .85, 0), 'pale': ('#50697c', .8, 0), 'pale2': ('#637d90', .8, 0), 'teal': ('#3e5a62', .8, 0),
       'red': ('#503e46', .85, 0), 'red2': ('#634e55', .85, 0), 'redd': ('#2a252e', .85, 0), 'plum': ('#403c52', .85, 0), 'low': ('#384c5e', .85, 0), 'low2': ('#4a6072', .85, 0),
       'glass': ('#101a24', .3, 0), 'pane': ('#6b89a2', .35, 0), 'cap': ('#1e2b38', .85, 0), 'tin': ('#324351', .7, 0), 'brick': ('#4a4346', .85, 0), 'twig': ('#333e49', .95, 0),
       'win': ('#e8a050', .7, 1.3), 'tube': ('#e8f2ff', .7, 1.4)}
FL = .037                                                                                       # 一层楼高，成品里约 5 像素

# ── 噪声和曲线 ────────────────────────────────────
_h = random.Random(66); _T = [_h.random() for _ in range(4096)]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); t = lambda p, q: _T[(p * 73 + q * 179 + s * 911) & 4095]; return (t(i, j) * (1 - u) + t(i + 1, j) * u) * (1 - v) + (t(i, j + 1) * (1 - u) + t(i + 1, j + 1) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .6 + vn(x * 2.2, y * 2.2, s + 1) * .27 + vn(x * 4.6, y * 4.6, s + 2) * .13
def spline(P, n=8):
    o = []; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    return o + [P[-1]]
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))

# ── 雪地 ────────────────────────────────────────
OUT = [(-1.04, -.02), (-.90, -.36), (-.60, -.60), (-.12, -.74), (.42, -.77), (.86, -.64), (1.0, -.28), (.98, .18), (.84, .52), (.42, .74), (-.18, .78), (-.82, .70), (-1.03, .38)]
def edge(x, y):
    """到城边的距离，城里为正"""
    b = 9
    for i in range(len(OUT)): (x1, y1), (x2, y2) = OUT[i - 1], OUT[i]; dx, dy = x2 - x1, y2 - y1; t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy))); b = min(b, (x - x1 - dx * t) ** 2 + (y - y1 - dy * t) ** 2)
    return math.sqrt(b) * (1 if inside((x, y), OUT) else -1)
def gz(x, y, e=None):
    """地面高度：东平西高（西南那块要盖过底下的地形），边上收成雪坡"""
    e = edge(x, y) if e is None else e; e += .10 * (fb(x * 5, y * 5, 3) - .5); a = sm(-y, -.20, .15); return .035 + (.145 + .03 * a) * (1 - sm(x, -.85 + .42 * a, -.05 - .05 * a)) + .012 * (fb(x * 7, y * 7, 5) - .5) - .34 * (1 - sm(e, -.16, .05))
def land(m):
    s = .014; nx, ny = round(2.5 / s), round(1.96 / s); X = [-1.25 + i * s for i in range(nx + 1)]; Y = [-.98 + j * s for j in range(ny + 1)]; E = [[edge(x, y) for x in X] for y in Y]; V = [(x, y, gz(x, y, E[j][i])) for j, y in enumerate(Y) for i, x in enumerate(X)]; F = {'field': [], 'old': []}
    for j in range(ny):
        for i in range(nx):
            if max(E[j][i], E[j + 1][i + 1]) < -.17: continue
            q = j * (nx + 1) + i; x, y = X[i], Y[j]; F['old' if fb(x * 4.2, y * 6.5, 11) > .60 and E[j][i] > .06 else 'field'].append((q, q + 1, q + nx + 2, q + nx + 1))
    for k, f in F.items(): m.add(k, V, f)
def strip(m, k, P, w, up=.004, seed=0, wob=.25):
    """贴着雪地的一条路，宽窄不匀"""
    P = spline(P, 9); L, R = [], []
    for i, (x, y) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; e = min(1, .25 + .16 * min(i, len(P) - 1 - i)); q = e * w / 2 * (1 + wob * 2 * (vn(i * .45, seed) - .5)); p = e * w / 2 * (1 + wob * 2 * (vn(i * .45, seed + 7) - .5)); L.append((x - dy / l * q, y + dx / l * q)); R.append((x + dy / l * p, y - dx / l * p))
    n = len(P); C = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(L, R)]; m.add(k, [(x, y, gz(x, y) + up) for x, y in L + C + R], [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)] + [(n + i, 2 * n + i, 2 * n + i + 1, n + i + 1) for i in range(n - 1)])
def patch(m, k, x, y, w, d, a, up, seed):
    """一小片不规则的地：露土、扫开的空场"""
    ca, sa = math.cos(a), math.sin(a); P = []
    for i in range(18): t = i * math.pi / 9; q = .72 + .56 * vn(i * .8, seed); u, v = w / 2 * q * math.cos(t), d / 2 * q * math.sin(t); X, Y = x + ca * u - sa * v, y + sa * u + ca * v; P.append((X, Y, gz(X, Y) + up))
    m.add(k, P + [(x, y, gz(x, y) + up)], [(i, (i + 1) % 18, 18) for i in range(18)])

# ── 楼 ──────────────────────────────────────────
class House:
    """一栋楼的局部坐标：u 沿正面往东，v 往北，正面朝南；w0 是楼脚高度"""
    def __init__(s, m, r, x, y, a): s.m, s.r, s.x, s.y, s.a = m, r, x, y, a; s.c, s.s = math.cos(a), math.sin(a); s.z = gz(x, y)
    def box(s, k, u, v, z, w, d, h): s.m.box(k, s.x + s.c * u - s.s * v, s.y + s.s * u + s.c * v, s.z + z, w, d, h, s.a)
    def roof(s, u, v, w, d, h, box=1, k='cap'):
        """平顶：女儿墙里一层雪，电梯间，几个黑的通风口"""
        t, r = .008, s.r; s.box('snow', u, v, h - .004, w - t, d - t, .010)
        for q in (-1, 1): s.box(k, u, v + q * (d - t) / 2, h, w, t, .010); s.box(k, u + q * (w - t) / 2, v, h, t, d, .010)
        for i in range(box): U = u + (r.uniform(-.24, .24) if box == 1 else ((i - (box - 1) / 2) / box + r.uniform(-.1, .1)) * .9) * w; q = r.choice((.032, .042, .054)); s.box(k, U, v + d * .14, h, q, .034, .020); s.box('old', U, v + d * .14, h + .020, q - .002, .032, .006)
        for _ in range(max(1, round(w / .13))): s.box(k, u + r.uniform(-.40, .40) * w, v - d * r.uniform(.05, .26), h, .015, .013, .016)
    def flat(s, u, v, w, z, h, k, lit=0, pane=.3, mix=None):
        """平的一段：一格格窗，lit 是亮几扇（或写明哪几格亮）；mix 给了就把墙板一块块换深浅（官方图的大板楼就是这样）"""
        n = max(1, round(w / .041)); f = max(1, round(h / FL)); P = [s.r.choice(mix) for _ in range(n)] if mix else []
        for i in range(n if mix else 0): [s.box(P[i] if s.r.random() < .66 else s.r.choice(mix), u + (i + .5) * w / n - w / 2, v - .0005, z + j * h / f, w / n - .001, .003, h / f - .001) for j in range(f)]
        L = lit if isinstance(lit, set) else {(s.r.randrange(n), 1 + int((q + s.r.random()) / lit * (f - 2))) for q in range(lit)}
        for i in range(n):
            U = u + (i + .5) * w / n - w / 2
            for j in range(f): g = 'win' if (i, j) in L else 'pane' if s.r.random() < pane else 'glass'; s.box(g, U, v - .003, z + (j + .30) * h / f, .018, .006, .018)
    def bays(s, u, v, w, z, h, k, lit=0, out=.026):
        """一摞封闭阳台：每层一道浅色栏板、一道黑玻璃，往前凸，顶上压雪"""
        f = max(1, round(h / FL)); L = {s.r.randrange(1, f) for _ in range(lit)}; s.box('glass', u, v - out / 2 + .003, z, w * .94, out - .004, h)
        for j in range(f): s.box(k, u, v - out / 2, z + j * h / f, w, out, h / f * .54); s.r.random() < .5 and s.box('pane', u + w * s.r.choice((-.24, 0, .24)), v - out + .0015, z + (j + .56) * h / f, w * .34, .004, h / f * .42); j in L and s.box('win', u + w * s.r.choice((-.22, .22)), v - out + .001, z + (j + .56) * h / f, .019, .006, h / f * .42)
        s.box(k, u, v - out / 2, z + h, w, out, .010); s.box('snow', u, v - out / 2, z + h + .010, w - .004, out - .004, .007)
    def shaft(s, u, v, w, z, h, k, lit=0):
        """楼梯间：暗的一竖条，每层半高处一扇窄窗"""
        s.box(k, u, v - .005, z, w, .012, h + .012); f = max(1, round(h / FL))
        for j in range(f - 1): s.box('win' if j < lit else 'pane', u, v - .012, z + (j + .85) * h / f, w * .36, .004, .012)
    def side(s, u, v, d, z, h, k, k2):
        """西山墙：竖向分两三块深浅板，中间一列窄窗"""
        s.box(k2, u - .002, v + d * .22, z, .006, d * .30, h - .004); f = max(1, round(h / FL))
        for j in range(1, f, 1): s.box('glass', u - .004, v - d * .16, z + (j + .25) * h / f, .006, .016, .024)
    def door(s, u, v, w=.075, tube=1):
        """楼门：雨棚压雪，下面一条白灯管"""
        s.box('cap', u, v - .022, .036, w, .044, .008); s.box('snow', u, v - .022, .044, w - .004, .040, .007); s.box('glass', u, v - .002, 0, w * .5, .006, .034); tube and s.box('tube', u, v - .047, .031, .050, .006, .014)

def maroon(m, r, x, y, a):
    """官方图正中那栋：左段平、中段往前凸又高一截，右翼矮一层、三块深浅竖板，最右一段往后折"""
    H = House(m, r, x, y, a); b = .042; d = .14; H.box('redd', -.02, .012, -.08, .43, d - .03, .08 + b)
    H.box('red', -.165, 0, b, .17, d, .385 - b); H.flat(-.165, -d / 2, .130, b, .385 - b, 'red', {(0, 6), (1, 2)}, .3, ('red', 'red', 'red2', 'plum')); [H.box('redd', -.165 + q * .077, -d / 2 - .001, b, .017, .010, .385 - b) for q in (-1, 1)]; H.side(-.25, 0, d, b, .385 - b, 'red', 'redd'); H.roof(-.165, 0, .17, d, .385, 0)
    H.box('redd', -.022, -.006, b, .116, d + .026, .425 - b); H.bays(-.047, -d / 2 - .018, .052, b, .425 - b - .012, 'red2', 1, .016); H.flat(.012, -d / 2 - .019, .046, b, .425 - b, 'redd', {(0, 1)}, .5, ('redd', 'plum')); H.roof(-.022, -.006, .116, d + .026, .425, 1)
    H.box('red2', .110, .006, b, .148, d - .012, .345 - b)
    for i, k in enumerate(('red', 'redd', 'red2')): H.box(k, .061 + i * .049, -d / 2 + .008, b, .047, .012, .345 - b)
    H.flat(.110, -d / 2 + .001, .148, b, .345 - b, 'red2', {(2, 6), (1, 3), (3, 1)}, .3, ('red', 'red2', 'redd', 'plum')); H.roof(.110, .006, .148, d - .012, .345, 1)
    ca, sa = math.cos(a), math.sin(a); u, v = .236, .036; K = House(m, r, x + ca * u - sa * v, y + sa * u + ca * v, a + .44); K.z = H.z; K.box('redd', 0, .01, -.08, .11, d - .05, .08 + b); K.box('red', 0, 0, b, .135, d - .03, .345 - b); [K.box('redd', -.045 + i * .06, -.0555, b, .022, .010, .345 - b) for i in range(2)]; K.flat(-.012, -.055, .12, b, .345 - b, 'red', 0); K.roof(0, 0, .135, d - .03, .345, 0)
    H.box('cap', -.01, -d / 2 - .030, b - .006, .43, .036, .008); H.box('snow', -.01, -d / 2 - .030, b + .002, .426, .032, .007); [H.box('tube', u, -d / 2 - .050, b - .016, .054, .006, .015) for u in (-.12, .10)]
def balcony(m, r, x, y, a, w=.29, d=.17, h=.44, k=('blue2', 'blue', 'pale'), lit=2, tube=1):
    """官方图右边那栋：正面三摞封闭阳台，底层缩进去，压着黑的门洞"""
    H = House(m, r, x, y, a); b = .048; H.box('blued', 0, .022, -.08, w - .02, d - .06, .08 + b); H.box(k[0], 0, 0, b, w, d, h - b); n = max(2, round(w / .105))
    for i in range(n):
        u = (i + .5) * w / n - w / 2; H.bays(u - .012, -d / 2, w / n * .56, b, h - b - .016 - (.041 if i == n - 1 else 0), k[2], 1 if i < lit else 0); q = u + w / n * .5 - .012
        if i < n - 1: [H.box('glass', q, -d / 2 - .001, b + (j + .3) * FL, .017, .006, .020) for j in range(int((h - b) / FL))]
    H.side(-w / 2, 0, d, b, h - b, k[0], k[1]); H.roof(0, 0, w, d, h, 1); [H.box(k[1], q * (w / 2 - .02), -d / 2 + .018, -.05, .026, .026, b + .05) for q in (-1, 1)]; tube and H.box('tube', -w * .20, -d / 2 - .030, b - .010, .056, .006, .015); H.box('old', w * .16, -d / 2 - .01, -.02, .09, .05, .034)
def slab(m, r, x, y, a, w=.40, d=.105, h=.37, k=('pale', 'blue', 'pale2'), lit=2, tube=0, sect=3):
    """长板楼：几个单元接成一排，单元之间一竖条暗的楼梯间，有的单元高半层"""
    H = House(m, r, x, y, a); b = .034; H.box('blued', 0, .004, -.08, w - .012, d - .012, .08 + b); s = w / sect
    for i in range(sect):
        u = (i + .5) * s - w / 2; g = (i % 2) * .018; q = h + (.030 if i == sect // 2 and sect > 2 else 0); H.box(k[0], u, -g / 2, b, s, d + g, q - b); f = -d / 2 - g; H.box(k[2], u - s * .26, f - .001, b, s * .30, .006, q - b - .006); H.flat(u - s * .24, f - .003, s * .42, b, q - b, k[0], 1 if i < lit else 0, .4, (k[0], k[2], k[0], 'teal')); H.bays(u + s * .28, f, s * .30, b, q - b - .02, k[2], 0, .018); H.shaft(u + s * .05, f, .022, b, q - b, k[1]); H.roof(u, -g / 2, s, d + g, q, i % 2 if sect > 2 else 1)
        H.door(u + s * .05, f, .06, tube if i == sect // 2 else 0)
    H.side(-w / 2, 0, d, b, h - b, k[0], k[1])
def low(m, r, x, y, a, w=.30, d=.080, f=4, lit=0, tube=0, k=('low', 'low2')):
    """外圈矮条楼：四五层，整齐"""
    H = House(m, r, x, y, a); h = .020 + f * .036; H.box(k[0], 0, 0, -.08, w, d, .08 + h); n = max(2, round(w / .095)); s = w / n
    for i in range(n): u = (i + .5) * s - w / 2; H.box(k[1], u, -d / 2 - .002, .018, s * .62, .008, h - .024); H.flat(u, -d / 2 - .005, s * .62, .020, h - .020, k[1], 1 if i < lit else 0, .35); H.box('blued', u + s * .5 if i < n - 1 else u - s * .5 + .008, -d / 2 - .001, 0, .016, .006, h)
    H.box(k[1], -w / 2 - .001, d * .16, .01, .006, d * .42, h - .014); H.roof(0, 0, w, d, h, 0); [H.box('cap', (i + .5) * s - w / 2, d * .16, h, .022, .022, .022) for i in range(n)]; tube and H.door(0, -d / 2 - .004, .06, 1)
def tree(m, r, x, y, s):
    """光树：一把往上撒开的细枝"""
    z = gz(x, y) - .01; m.beam('twig', (x, y, z), (x + .002, y, z + s * .4), .005, s * .1)
    for i in range(20): t = i * 2.4 + r.uniform(-.3, .3); u = math.sqrt((i + .5) / 20); q = u * .40 * s; c, d = math.cos(t), math.sin(t); h = s * (1.10 - .35 * u) * r.uniform(.85, 1.1); m.beam('twig', (x, y, z + s * .22), (x + q * .7 * c, y + q * .7 * d, z + h * .62), .0026, .0026); m.beam('twig', (x + q * .7 * c, y + q * .7 * d, z + h * .62), (x + q * c, y + q * d, z + h), .0020, .0020)
def berm(m, r, P, side, w=.020, h=.013):
    """路边推起来的雪堆，断断续续"""
    P = spline(P, 7); on = 1
    for (x, y), (X, Y) in zip(P, P[1:]):
        if r.random() < .22: on = not on
        l = math.hypot(X - x, Y - y) or 1; nx, ny = -(Y - y) / l * side, (X - x) / l * side
        if on: m.beam('field', (x + nx, y + ny, gz(x + nx, y + ny) - .004), (X + nx, Y + ny, gz(X + nx, Y + ny) - .004), w * r.uniform(.7, 1.2), h * r.uniform(.6, 1.2))
def hall(m, r, x, y, a, w, d, h):
    """长厂房：缓坡顶压雪，屋脊上一条长天窗，山墙两扇大门"""
    H = House(m, r, x, y, a); H.box('tin', 0, 0, -.08, w, d, .08 + h); P = lambda u, v, z: (H.x + H.c * u - H.s * v, H.y + H.s * u + H.c * v, H.z + z); W, D, t = w / 2 + .004, d / 2 + .006, h + d * .22; m.add('snow', [P(-W, -D, h), P(W, -D, h), P(W, D, h), P(-W, D, h), P(-W, 0, t), P(W, 0, t)], [(0, 1, 5, 4), (2, 3, 4, 5)]); m.add('tin', [P(-W, -D, h), P(-W, D, h), P(-W, 0, t), P(W, -D, h), P(W, D, h), P(W, 0, t)], [(1, 0, 2), (3, 4, 5)])
    H.box('blued', 0, 0, t - .012, w * .86, d * .24, .030); H.box('snow', 0, 0, t + .018, w * .87, d * .27, .006); n = round(w / .046)
    for i in range(n): H.box('glass' if i % 3 else 'blued', (i + .5) * w / n - w / 2, -d / 2 - .002, .016, w / n * .5, .006, h * .5)
def garages(m, r, x, y, a, n):
    """一排小车库"""
    H = House(m, r, x, y, a); w = .034 * n; H.box('low', 0, 0, -.05, w, .046, .082); H.box('snow', 0, 0, .032, w + .004, .048, .007)
    for i in range(n): H.box('blued' if i % 4 else 'redd', (i + .5) * .034 - w / 2, -.024, 0, .022, .004, .024)
def build(m):
    r = random.Random(16); land(m); A = .08
    # 路：一条宽的弯过主楼前面（官方图那条湿黑的弯路，留两道压亮的车辙），几条压出来的窄路。楼与楼的空当顺着北偏东 20 度留，太阳和视线都从那里穿过去
    MAIN = [(-.40, .74), (-.52, .54), (-.62, .26), (-.62, .02), (-.47, -.13), (-.24, -.17), (.06, -.17), (.34, -.26), (.66, -.33), (.93, -.31)]; NORTH = [(.38, -.26), (.48, -.10), (.55, .08), (.62, .28), (.67, .48), (.69, .66)]; SOUTH = [(-.16, -.17), (-.11, -.34), (-.10, -.54), (-.10, -.73)]
    for i, (P, w) in enumerate(((MAIN, .130), (NORTH, .066), (SOUTH, .080))): strip(m, 'lane', P, w, .004, i * 3)
    for i, (P, w) in enumerate(((MAIN, .080), (NORTH, .030), (SOUTH, .042))): strip(m, 'road', P, w, .008, 20 + i * 3)
    for o in (-.016, .016): strip(m, 'lane', [(x, y + o) for x, y in MAIN[4:]], .011, .010, 30)
    for i, P in enumerate(([(-.58, -.10), (-.70, -.20), (-.86, -.22)], [(-.58, .06), (-.48, .14), (-.40, .16)], [(.02, -.14), (.02, .00), (.06, .06)], [(.55, .06), (.70, .13), (.90, .13)], [(-.12, -.40), (-.32, -.34), (-.60, -.30)], [(-.10, -.60), (.20, -.595), (.52, -.60), (.82, -.56)])): strip(m, 'lane', P, .032, .005, 40 + i)
    for i, (x, y, w, d) in enumerate(((-.36, -.105, .24, .045), (.12, -.265, .26, .05), (-.55, -.06, .05, .14), (.56, -.40, .24, .04), (.20, -.10, .16, .03))): patch(m, 'soil', x, y, w, d, .1, .005, 60 + i)
    for P, d in ((MAIN, .073), (MAIN, -.073), (NORTH, .042), (NORTH, -.042), (SOUTH, .05)): berm(m, r, P, d)
    # 中央一组：照官方图，褪红的在中间，灰蓝的压在右前，浅色长板楼在左后
    maroon(m, r, -.12, .20, A); balcony(m, r, .27, .09, A + .02); slab(m, r, -.46, .44, A, .36, h=.35, tube=1)
    # 西边一组
    balcony(m, r, -.83, .10, A, .20, .15, .34, ('blue2', 'blue', 'pale'), 1, 1); slab(m, r, -.76, .47, A, .24, .10, .23, ('blue', 'blued', 'blue2'), 1, 0, 2)
    # 北边一组
    slab(m, r, .08, .66, A, .32, .10, .30, sect=2, lit=1); slab(m, r, .42, .60, A, .22, .11, .38, ('blue2', 'blued', 'pale'), 1, 0, 2)
    # 南缘和外圈的矮条楼：两排，整齐
    for x, y, w, f, l, t in ((-.65, -.45, .26, 4, 1, 0), (.06, -.50, .22, 3, 0, 0), (.38, -.50, .34, 4, 1, 0), (.12, -.69, .34, 3, 1, 1), (.46, -.69, .20, 3, 0, 0), (.72, -.50, .24, 3, 1, 1), (.86, .56, .18, 3, 1, 0), (-.18, .76, .20, 3, 0, 0), (.90, .38, .14, 3, 0, 0)): low(m, r, x, y, A, w, .078, f, l, t)
    garages(m, r, .70, -.235, A - .06, 8); garages(m, r, -.80, -.12, A - .1, 5); garages(m, r, .30, .30, A, 6)
    # 东侧厂房和烟囱
    hall(m, r, .76, -.10, A, .34, .12, .070); hall(m, r, .80, .06, A, .30, .11, .065); hall(m, r, .82, .20, A, .22, .09, .055); m.prism('brick', poly(10, .028, 0, .64, .10), -.05, .50, .55); m.prism('cap', poly(10, .0172, 0, .64, .10), .465, .505)
    for x, y, n in ((-.44, .06, 5), (-.12, .00, 4), (.45, -.12, 3), (-.36, -.03, 3), (.17, -.05, 3), (.54, .38, 4), (-.74, -.03, 3), (.00, -.29, 3), (-.46, -.27, 3)):
        for i in range(n): tree(m, r, x + r.uniform(-.05, .05), y + r.uniform(-.02, .02), r.uniform(.07, .115))

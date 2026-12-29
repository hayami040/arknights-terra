"""喀兰圣山走近了看的细节，只给推进图用（近景那份 art/near/kjerag/city_shengshan.py 不动）。
city_shengshan.py 最后一行调 install()，把雪檐、雪堆、松树这些零件换成这里的；外轮廓、高度、用掉的随机数个数都和原来一样，细节另开随机数 q。
雪面是一格一格的高度网，屋面起伏、风吹的棱、滑落的缺口都是真的凹凸；每个顶点另记一份“自己这块料里的位置” lo（第一个数顺着长边），scene.py 的木纹、石纹照它走。"""
import math, random, numpy as np
import citykit
TAU = 2 * math.pi


class M(citykit.M):
    """和 citykit.M 一样攒面，多记每个顶点在料里的位置：木板的纹才顺着木板走"""
    def __init__(s): s.d = {}; s.lo = {}
    def add(s, k, v, f, lo=None):
        V, F = s.d.setdefault(k, ([], [])); n = len(V); V += v; F += [tuple(i + n for i in q) for q in f]; s.lo.setdefault(k, []).extend(lo if lo is not None else v)
    def box(s, k, x, y, z0, w, d, h, a=0, taper=1.0):
        ca, sa = math.cos(a), math.sin(a); P = [(i * w / 2, j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T = lambda X, Y, t: (x + ca * X * t - sa * Y * t, y + sa * X * t + ca * Y * t)
        v = [(*T(X, Y, 1), z0) for X, Y in P] + [(*T(X, Y, taper), z0 + h) for X, Y in P]; L = [(X, Y, 0) for X, Y in P] + [(X * taper, Y * taper, h) for X, Y in P]; o = max(range(3), key=lambda i: (w, d, h)[i])
        s.add(k, v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [(q[o], q[(o + 1) % 3], q[(o + 2) % 3]) for q in L])
    def prism(s, k, pts, z0, z1, taper=1.0, c=None):
        n = len(s.d.get(k, ([], []))[0]); citykit.M.prism(s, k, pts, z0, z1, taper, c); xs, ys = zip(*pts)
        if z1 - z0 > max(max(xs) - min(xs), max(ys) - min(ys)): s.lo[k][n:] = [(z, x, y) for x, y, z in s.d[k][0][n:]]
    def beam(s, k, p, q, w, h):
        n = len(s.d.get(k, ([], []))[0]); citykit.M.beam(s, k, p, q, w, h); L = math.dist(p, q); s.lo[k][n:] = [(a * L, b * w, c * h) for c in (0, 1) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]


# ---------- 噪声 ----------
class Field:
    """平滑的二维随机面，约 -1～1。同一个种子每次一样"""
    def __init__(s, seed, n=64): s.g = np.random.default_rng(seed).uniform(-1, 1, (n, n)); s.n = n
    def one(s, x, y):
        i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10); g = lambda a, b: s.g[(j + b) % s.n, (i + a) % s.n]; return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v
    def __call__(s, x, y, o=4):
        a, t, r = 1., 0., 0.
        for k in range(o): r = r + a * s.one(x * 2 ** k + 17.3 * k, y * 2 ** k + 9.1 * k); t += a; a *= .52
        return r / t * 1.5
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def ribs(F, x, y):
    """风吹出来的棱：一面缓一面陡，断断续续，大致东西向"""
    w = y * 46 + F(x * 5, y * 5, 3) * 1.5 + x * 7; t = w - np.floor(w); r = np.where(t < .72, t / .72, (1 - t) / .28); return r * step(F(x * 9 + 40, y * 9, 3), -.1, .7)


# ---------- 雪 ----------
def sheet(m, k, P, quads=True):
    """P：行×列×3 的点阵，连成一张面"""
    h, w = P.shape[:2]; i = np.arange(h * w).reshape(h, w); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); m.add(k, [tuple(p) for p in P.reshape(-1, 3).tolist()], [tuple(a) for a in q.tolist()])
def ice(m, q, x, y, z, L, r):
    """一根冰凌"""
    a = q.random() * 6; n = 5; R = ((1, 0), (.72, -.25 * L), (.40, -.62 * L)); V = [(x + r * g * math.cos(a + i * TAU / n), y + r * g * math.sin(a + i * TAU / n), z + h) for g, h in R for i in range(n)] + [(x + q.uniform(-.2, .2) * r, y, z - L)]
    m.add('ice', V, [(j * n + i, j * n + n + i, j * n + n + (i + 1) % n, j * n + (i + 1) % n) for j in range(2) for i in range(n)] + [(2 * n + i, 3 * n, 2 * n + (i + 1) % n) for i in range(n)])
def fringe(m, q, pts, long=.015, dense=1., thick=.0011):
    """沿一条檐口挂冰凌：一簇一簇的，簇心长、两边短"""
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a[:2], b[:2]); u = 0
        while u < L:
            u += q.uniform(.0015, .0050) / dense; t = min(1, u / L); x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; c = .5 + .5 * math.sin(x * 97 + y * 71) * math.sin(x * 41 - y * 53 + 1); c = max(0, c - .28) / .72
            if q.random() < .25 + c: ice(m, q, x, y, a[2] + (b[2] - a[2]) * t, long * (.18 + .82 * c) * q.uniform(.35, 1.1), thick * q.uniform(.6, 1.15))


def shingles(m, q, f, side, half, prof, z, where, course=.0125):
    """屋面的木瓦，一排压一排；只铺 where(x,y) 说要露出来的地方。side 0 南 1 东 2 北 3 西；half 是檐口半宽、檐口离中心多远"""
    W, D = half; a = .001; g = f.sub(0, 0, 0, side * math.pi / 2); H = lambda t: float(np.interp(t, [p[0] for p in prof], [p[1] for p in prof]))
    while a < prof[-1][0]:
        X = -W + a + course * 1.3 + q.uniform(0, .006)
        while X < W - a - course * 1.3 - .010:
            w = q.uniform(.0065, .0125); c = X + w / 2; X += w + .0007; Y = -D + a; x, y = f.p(c, Y, 0)[:2] if side == 0 else g.p(c, Y, 0)[:2]
            if not where(x, y): continue
            b = a + course * 1.25; lift = q.uniform(.0004, .0016); k = q.choice(('mid', 'old', 'old', 'logd')); v = [g.p(c + s * w / 2, -D + t, z + H(max(t, 0)) + e) for e in (-.001, lift) for s, t in ((-1, a - q.uniform(0, .0014)), (1, a - q.uniform(0, .0014)), (1, b), (-1, b))]
            m.add(k, v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], [(t, s * w, e) for e in (0, .002) for s, t in ((0, 0), (1, 0), (1, course), (0, course))])
        a += course


def install(G):
    wob, Fr, poly = G['wob'], G['Fr'], citykit.poly
    seed = lambda *a: int(sum(abs(v) * p for v, p in zip(a, (7919, 104729, 1299709, 15485863)))) % 99991

    def mound(m, r, k, x, y, z, rx, ry, h, a=0, n=0):
        """一摊雪：边弯弯的、收得薄，中间鼓，面上有起伏"""
        b = [r.random() * 6.3 for _ in range(3)]; n = 30 if rx < .03 else 54; ca, sa = math.cos(a), math.sin(a); s = seed(x, y, z); F = Field(s); t = np.arange(n) * TAU / n; j = 1 + .15 * np.sin(2 * t + b[0]) + .09 * np.sin(3 * t + b[1]) + .06 * np.sin(5 * t + b[2]) + .05 * F(np.cos(t) * 2.2 + 9, np.sin(t) * 2.2, 3)
        R = np.array([1.03, .985, .93, .85, .74, .60, .45, .30, .15, 0]); X = rx * R[:, None] * j * np.cos(t); Y = ry * R[:, None] * j * np.sin(t); g = h * np.clip(1 - R ** 2.6, 0, 1) ** .62; g[0] = -.004; Z = g[:, None] * (1 + .17 * F(X * 60 / max(.4, rx * 30), Y * 60 / max(.4, rx * 30), 3)); P = np.stack([x + ca * X - sa * Y, y + sa * X + ca * Y, z + Z], -1); sheet(m, k, np.concatenate([P, P[:, :1]], 1))
    def lip(m, r, p, q, z, w=.014, h=.010, k='snow', gap=.0, amp=.38, flat=.45):
        """沿一条边压着的一条雪：圆鼓鼓的，边上垂下来一点"""
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L < .012: return
        ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; n = max(6, round(L / .0036)); A, B, H, GP = wob(r), wob(r), wob(r), wob(r); F = Field(seed(p[0], p[1], z, L)); rows = []; run = []
        T = [-1.0, -1.04, -1.0, -.88, -.70, -.45, -.15, .15, .45, .70, .88, 1.0, 1.04, 1.0]; E = [-.40, .05, .42, .72, .90, 1.0, 1.03, 1.03, 1.0, .90, .72, .42, .05, -.40]
        def flush():
            if len(run) > 1: sheet(m, k, np.array(run))
            run.clear()
        for i in range(n + 1):
            u = L * i / n; on = GP(u) * .5 + .5 > gap; e = min(1, .30 + (min(u, L - u) / .012) ** .6)
            if not on: flush(); continue
            wa, wb, hh = w * (.95 + amp * A(u)) * e, w * (.95 + amp * B(u)) * e, h * (1 + 1.4 * amp * H(u)) * e; x, y = p[0] + ux * u, p[1] + uy * u; row = []
            for t, g in zip(T, E): o = t * (wa if t < 0 else wb); X, Y = x - uy * o, y + ux * o; row.append((X, Y, z + hh * g * (1 + .16 * float(F(np.float64(X * 70), np.float64(Y * 70), 3))) if g > 0 else z + g * .010))
            run.append(row)
        flush()
    def cap(f, r, k, X, Y, z, w, d, h):
        b = [r.random() * 6.3 for _ in range(2)]; n = 44; F = Field(seed(X, Y, z, w)); rows = []
        for g, e in ((.97, -.25), (1.03, .0), (1.05, .28), (1.02, .55), (.94, .80), (.80, .95), (.55, 1.03), (.28, 1.06), (0, 1.07)):
            row = []
            for i in range(n + 1): t = i * TAU / n; c, q = math.cos(t), math.sin(t); j = g * (1 + .035 * math.sin(3 * t + b[0]) + .03 * math.sin(5 * t + b[1])); x, y = X + w / 2 * j * math.copysign(abs(c) ** .5, c), Y + d / 2 * j * math.copysign(abs(q) ** .5, q); row.append(f.p(x, y, z + e * h * (1 + .15 * math.sin(2 * t + b[1]) * g + .14 * float(F(np.float64(x * 55), np.float64(y * 55), 3)))))
            rows.append(row)
        sheet(f.m, k, np.array(rows))
    def drift(m, r, k, x, y, w, d, z, h):
        """一刀雪：长条，边软、厚薄不匀"""
        T = [(-.5, 0), (-.46, .34), (-.30, .5), (0, .5), (.30, .5), (.46, .34), (.5, 0), (.46, -.34), (.30, -.5), (0, -.5), (-.30, -.5), (-.46, -.34)]; o = np.array([(x + X * w + r.uniform(-.004, .004), y + Y * d * r.uniform(.8, 1.2)) for X, Y in T][::-1]); n = 40; t = np.arange(n) * 12 / n; i = t.astype(int); u = (t - i)[:, None]; g = lambda s: o[(i + s) % 12]; C = .5 * ((2 * g(0)) + (g(1) - g(-1)) * u + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * u ** 2 + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * u ** 3)
        c = C.mean(0); F = Field(seed(x, y, w)); C = C + (C - c) * (.10 * F(C[:, 0] * 130, C[:, 1] * 130, 3))[:, None]; sp = min(w, d); rows = []
        for s, e in ((1.0, -.2), (1.0, .25), (.97, .62), (.88, .92), (.70, 1.04), (.40, 1.08), (.02, 1.08)):
            v = C - c; L = np.hypot(*v.T)[:, None]; q = c + v * np.clip(1 - (1 - s) * sp / np.maximum(L, 1e-6) * .9, .02 if s < .1 else 0, 1) if s > .1 else c + v * np.array([.6, 0.]); rows.append(np.concatenate([q, (z + h * e * (1 + .22 * F(q[:, 0] * 80, q[:, 1] * 80, 3)))[:, None]], 1))
        P = np.stack(rows); sheet(m, k, np.concatenate([P, P[:, :1]], 1))

    # ---------- 屋顶 ----------
    def gable_roof(f, r, L, D, z, rh, o=0., th=.014, edge='beam', seg=.017, slip=.0):
        """双坡雪顶：木檐板、椽头、一整张有起伏的厚雪，檐边往下卷，挂冰凌；大屋有一处滑掉了雪，露出木瓦"""
        [wob(r) for _ in range(4)]; big = L > .3; q = random.Random(seed(f.x, f.y, L)); F = Field(seed(f.x, f.y, D)); A, B = -D / 2, D / 2; b = lambda y: z + rh * (1 - abs(y - o) / ((B - o) if y > o else (o - A)))
        f.ext(edge, [(A - .005, z - .009), (o, z + rh - .009), (B + .005, z - .009), (B + .005, z + .002), (o, z + rh + .002), (A - .005, z + .002)], -L / 2 - .004, L / 2 + .004)
        s = .0034 if big else .0042; xs = np.linspace(-L / 2 - .003, L / 2 + .003, round(L / s) + 1); u = np.linspace(0, 1, round(D / s) + 1); X, U = np.meshgrid(xs, u); ex = L / 2 + .003 - np.abs(X); wa, wb = .0035 + .0045 * F(xs * 22, xs * 0 + 3, 4), .0035 + .0045 * F(xs * 22, xs * 0 + 30, 4); Y = (A - wa) + U * (B + wb - A + wa); ey = np.minimum(Y - (A - wa), (B + wb) - Y)
        base = z + rh * (1 - np.where(Y > o, (Y - o) / (B - o), (o - Y) / (o - A))); ridge = np.exp(-((Y - o) / (.045 * D + .004)) ** 2); base = base - ridge * rh * .035
        wx, wy = f.x + f.c * X - f.s * Y, f.y + f.s * X + f.c * Y; t = th * (1.05 + .34 * F(wx * 11, wy * 11, 3) + .035 * F(wx * 60, wy * 60, 3)) + .0008 * ribs(F, wx, wy) + .0035 * np.exp(-(ey / .012) ** 2) * (.6 + .5 * F(wx * 40, wy * 40, 2)); round_ = lambda e, k: np.sqrt(np.clip(1 - (1 - np.clip(e / k, 0, 1)) ** 2, 0, 1)); t = t * round_(ex, .009) * round_(ey, .008)
        gone = np.zeros_like(X)
        if big:
            cx, side = q.uniform(-.10, .12), 1; gone = step(.036 + .020 * F(wx * 38, wy * 38, 4) - np.hypot((X - cx) * .52, (ey + .004) * 1.25 + (Y * side > o) * 9), -.004, .004); t = t * (1 - gone) - .006 * gone
        Z = base + t - .001; wrap = .0045 * np.exp(-(np.minimum(ex, ey) / .0035)); Z = Z - wrap * (1 - gone); P = np.stack([f.x + f.c * X - f.s * Y, f.y + f.s * X + f.c * Y, f.z + Z], -1); sheet(f.m, 'snow', P)
        for sd, y0, yy, zz in ((-1, A - wa, Y[0], Z[0]), (1, B + wb, Y[-1], Z[-1])):                                       # 檐边往里兜回去
            g = (gone[0] if sd < 0 else gone[-1]); drop = .0045 + .0035 * F(xs * 45, xs * 0 + 8, 3); rows = [(yy, zz), (yy + sd * .0012, zz - drop * .5), (yy - sd * .0003, zz - drop), (yy - sd * .005, zz - drop * .8)]; R = np.stack([np.stack([f.x + f.c * xs - f.s * y, f.y + f.s * xs + f.c * y, f.z + h - g * .004], -1) for y, h in rows]); sheet(f.m, 'snow', R[::-1] if sd < 0 else R)
            pts = [f.p(float(xs[i]), float(yy[i]) - sd * .002, float(zz[i] - drop[i]) + .0015) for i in range(0, len(xs), 4)]; fringe(f.m, q, pts, .020 if big else .010, 1. if big else .8, .0014 if big else .0009)
        if big:
            for sd in (-1, 1):
                for i in range(round(L / .021)): x = -L / 2 + .008 + i * .021; y1 = A if sd < 0 else B; f.beam('beam', (x, y1 - (.004 if sd < 0 else -.004), z - .018 + .001), (x, y1 - sd * .055, b(y1 - sd * .055) - .018), .0055, .008)
            dk = [(0, -.001), (max(o - A, B - o), rh - .001)]; yy = -1 if side < 0 else 1; g = f if side < 0 or True else f; a = .002
            while a < .075:                                                                                              # 露出来的木瓦
                x = cx - .09
                while x < cx + .09:
                    w = q.uniform(.008, .015); y0 = (A + a) if side > 0 else (B - a); y1 = y0 + side * .017; e = q.uniform(.0005, .002); v = [f.p(X_, Y_, b(Y_) + h) for h in (0, e + .0012) for X_, Y_ in ((x, y0), (x + w - .0008, y0), (x + w - .0008, y1), (x, y1))]; f.m.add(q.choice(('mid', 'old', 'deep', 'logd')), v, [(4, 5, 6, 7), (7, 6, 5, 4), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], [(t_, s_ * w, h) for h in (0, .002) for t_, s_ in ((0, 0), (0, 1), (.017, 1), (.017, 0))]); x += w
                a += .0135
        return b
    def lean(f, r, L, out, z, rise, th=.010, edge='beam', seg=.016, bare=0.):
        """贴着墙的一条披檐"""
        [wob(r) for _ in range(2)]; f.ext(edge, [(0, z + rise - .007), (-out - .004, z - .007), (-out - .004, z + .002), (0, z + rise + .002)], -L / 2 - out * .6, L / 2 + out * .6); W = L + out * 1.2; q = random.Random(seed(f.x, f.y, L)); F = Field(seed(f.y, f.x, L)); xs = np.linspace(-W / 2, W / 2, round(W / .004) + 1); e = .004 * F(xs * 24, xs * 0 + 5, 4) - .003; rows = []
        for u, g in ((0, 1.15), (.2, 1.08), (.4, 1.0), (.6, .98), (.78, 1.0), (.90, .98), (.96, .80), (1.0, .35), (1.01, -.25), (.93, -.5)): y = (-out + e) * u; h = z + rise * (1 - u) + th * g * (1 + .35 * F(xs * 20, xs * 0 + u * 2, 4)) * np.clip((W / 2 - np.abs(xs)) / .006 + .15, 0, 1) ** .5; rows.append(np.stack([f.x + f.c * xs - f.s * y, f.y + f.s * xs + f.c * y, f.z + h], -1))
        sheet(f.m, 'snow', np.stack(rows)[::-1]); fringe(f.m, q, [f.p(float(xs[i]), float(-out + e[i]) + .001, z - .002) for i in range(0, len(xs), 4)], .012, .8, .0010)
    def hip_roof(f, r, W, D, z, prof, edge='under', eth=.013, per=9, k='snow', gone_at=()):
        """四坡厚雪顶：真的一张雪面。gone_at：[(x, y, 半径)] 雪滑掉、露出木瓦的地方（屋子自己的坐标）"""
        [wob(r) for _ in range(8)]; m = f.m; q = random.Random(seed(W, D, z)); F = Field(seed(D, W, z)); f.box(edge, 0, 0, z, W + .012, D + .012, eth); z += eth; Q = [(0, -.002)] + prof; pa, ph = [p[0] for p in Q], [p[1] for p in Q]; s = .0016 if W < .42 else .0022
        x = np.linspace(-W / 2, W / 2, round(W / s) + 1); y = np.linspace(-D / 2, D / 2, round(D / s) + 1); X, Y = np.meshgrid(x, y); dx, dy = W / 2 - np.abs(X), D / 2 - np.abs(Y); kk = .009; a = np.clip(-kk * np.log(np.exp(-dx / kk) + np.exp(-dy / kk)) + kk * .69 * np.exp(-np.abs(dx - dy) / .02), 0, None); a = np.minimum(a, np.minimum(dx, dy)); body = np.interp(a, [0, .010] + pa[3:], [.006, ph[2]] + ph[3:])
        sm = body.copy(); n = 5
        for _ in range(3): pad = np.pad(sm, n, mode='edge'); c = np.cumsum(np.cumsum(np.pad(pad, ((1, 0), (1, 0))), 0), 1); w = 2 * n + 1; sm = (c[w:, w:] - c[:-w, w:] - c[w:, :-w] + c[:-w, :-w]) / w ** 2
        body = body + (sm - body) * step(a, .012, .030); wx, wy = f.p(0, 0, 0)[0] + X, f.p(0, 0, 0)[1] + Y; edge_ = np.exp(-(a / .011) ** 2)
        lump = .0034 * F(wx * 13, wy * 13, 3) * step(a, .0, .02) + .0017 * ribs(F, wx, wy) * step(a, .006, .03) + .0005 * F(wx * 95, wy * 95, 3) + .0030 * edge_ * (.55 + .7 * F(wx * 42, wy * 42, 3)); Z = body + lump; t = .0095 + .0022 * F(wx * 12 + 5, wy * 12, 3); gone = np.zeros_like(X)
        for gx, gy, gr in gone_at: al, up_ = (X - gx, dy) if abs(gy) / D > abs(gx) / W else (Y - gy, dx); same = (np.sign(Y) == np.sign(gy)) & (dy <= dx + .004) if abs(gy) / D > abs(gx) / W else (np.sign(X) == np.sign(gx)) & (dx <= dy + .004); reach = gr * 1.15 * np.clip(1 - np.abs(al / (gr * 1.75)) ** 3.4, -1, 1) * (1 + .30 * F(al * 48 + gx * 9, al * 0 + 3, 3)) + gr * .13 * F(wx * 110, wy * 110, 3); gone = np.maximum(gone, step(reach - up_, -.0016, .0016) * same * (np.abs(al) < gr * 1.8))
        cliff = np.exp(-((gone - .12) / .16) ** 2) * (gone > .001); Z = Z * (1 - gone) + (body - t - .0045) * gone + cliff * .0012
        out = (.0035 + .0042 * F((wx + wy) * 30, (wx - wy) * 30, 4)) * np.exp(-a / .006) * (1 - gone) - .004 * gone * np.exp(-a / .004); nx, ny = np.where(dx <= dy, np.sign(X), 0.), np.where(dy < dx, np.sign(Y), 0.); cor = np.exp(-np.abs(dx - dy) / .006) * .7; nx = nx + cor * np.sign(X) * (dx > dy); ny = ny + cor * np.sign(Y) * (dy >= dx); X2, Y2 = X + nx * out, Y + ny * out; Z = Z - .0055 * np.exp(-a / .0018) * (1 - gone * .5)
        P = np.stack([f.x + f.c * X2 - f.s * Y2, f.y + f.s * X2 + f.c * Y2, f.z + z + Z], -1); sheet(m, k, P); h, w = X.shape; loop = [(0, i) for i in range(w)] + [(j, w - 1) for j in range(1, h)] + [(h - 1, i) for i in range(w - 2, -1, -1)] + [(j, 0) for j in range(h - 2, 0, -1)]; J, I = np.array(loop).T; B = P[J, I]; O = np.stack([nx[J, I], ny[J, I], 0 * J], -1); g = gone[J, I][:, None]; L = np.arange(len(loop)) * s; drop = (.0050 + .0038 * F(L * 40, L * 0 + 2, 3))[:, None] * (1 - g); up = np.array([[0, 0, 1.]])
        R = np.stack([B, B + O * .0014 - up * drop * .45, B + O * .0002 - up * drop, B - O * .0045 - up * drop * .75]); R = np.concatenate([R, R[:, :1]], 1); sheet(m, k, R[::-1]); E = R[2]; x_, y_ = W / 2 + .0070, D / 2 + .0070; ring_ = [f.p(a_, b_, z - eth + .0012) for a_, b_ in ((-x_, -y_), (x_, -y_), (x_, y_), (-x_, y_), (-x_, -y_))]; fringe(m, q, ring_, .019, 1.15, .0014)
        if gone_at:
            near = lambda px, py: any(abs(px - f.x - gx) < gr * 1.68 and abs(py - f.y - gy) < gr * 1.9 for gx, gy, gr in gone_at); dk = [(p, max(q_, .001) - .0100) for p, q_ in Q[2:]]; dk = [(0, dk[0][1] - .001)] + dk
            for sd in sorted({(0 if gy < 0 else 2) if abs(gy) / D > abs(gx) / W else (1 if gx > 0 else 3) for gx, gy, _ in gone_at}): shingles(m, q, f, sd, (W / 2, D / 2) if sd % 2 == 0 else (D / 2, W / 2), dk, z, near)
    def cone(m, q, x, y, z, R, prof, k='snow', long=.010):
        """八角小顶上的雪：prof [(离中心几成, 多高)]，由外到里"""
        F = Field(seed(R, z, x)); n = 128; t = np.arange(n + 1) * TAU / n; o8 = math.cos(math.pi / 8) / np.cos(((t + math.pi / 8) % (math.pi / 4)) - math.pi / 8); o8 = o8 * .86 + .14 * .97; pa, ph = [p[0] for p in prof][::-1], [p[1] for p in prof][::-1]; rows = []; w = 1 + .055 * F(np.cos(t) * 3 + 4, np.sin(t) * 3, 4)
        sag = 1 + .75 * F(np.cos(t) * 5, np.sin(t) * 5 + 3, 4)
        for g, dz in ((.92, -.0036), (1.0, -.0046), (1.035, -.0036), (1.055, -.0012), (1.060, .0016), (1.052, .0040)): rows.append(np.stack([x + R * g * o8 * w * np.cos(t), y + R * g * o8 * w * np.sin(t), z + (dz * sag if dz < 0 else dz + 0 * t)], -1))
        for g in np.concatenate([[1.035, 1.01, .975, .93], np.linspace(.88, 0, 22)]): h = np.interp(g, pa, ph); fold = np.abs(((t + math.pi / 8) % (math.pi / 4)) / (math.pi / 4) - .5) * 2; X, Y = R * g * (o8 * g + (1 - g) * o8) * (1 + (w - 1) * g) * np.cos(t), R * g * o8 * (1 + (w - 1) * g) * np.sin(t); rows.append(np.stack([x + X, y + Y, z + h * (1 - .03 * (1 - fold) * g) + .0016 * F(X * 70 + 8, Y * 70, 4) * min(1, g * 3)], -1))
        P = np.stack(rows); sheet(m, k, P); fringe(m, q, [(x + R * 1.032 * math.cos(a_), y + R * 1.032 * math.sin(a_), z - .0095) for a_ in [math.pi / 8 + i_ * math.pi / 4 for i_ in range(9)]], long, 1.3, .0009)
    G['cone'] = cone

    # ---------- 松树 ----------
    old_pine = G['pine']
    def pine(m, r, x, y, z, h, snowy=.62):
        """一层层的枝：每枝是一片带细杈的扇面，往下垂，上面压着雪。用掉的随机数和原来一样多"""
        d = citykit.M(); old_pine(d, r, x, y, z, h); k = 'pine' if 'pine' in d.d else 'pine2'; V = np.array(d.d[k][0]); R = float(np.percentile(np.hypot(V[:, 0] - x, V[:, 1] - y), 88)); top = float(V[:, 2].max()) - z; q = random.Random(seed(x, y, h)); m.box('deep', x, y, z - .05, h * .06, h * .06, .05 + top * .55, 0, .5); tiers = 15
        for i in range(tiers):
            u = i / (tiers - 1); zz = z + top * (.07 + .86 * u ** .94); rad = R * (1.06 - .97 * u) * (1 + .10 * math.sin(i * 2.3)); n = max(5, round(13 - 7 * u)); a0 = q.random() * 6
            for j in range(n):
                a = a0 + j * TAU / n + q.uniform(-.16, .16); L = rad * q.uniform(.80, 1.13); W = L * q.uniform(.30, .40) + h * .008; dr = L * q.uniform(.34, .58); c, s = math.cos(a), math.sin(a); rise = top * .055
                P = lambda t, o, e=0: (x + c * L * t - s * o, y + s * L * t + c * o, zz + rise * (1 - t) - dr * t ** 1.6 + e - abs(o) * .35); v, f = [], []; ts = (.16, .34, .52, .69, .85)
                for t in ts:
                    w = W * (1.12 - t) * (1.1 if t > .3 else .8)
                    for sd in (-1, 1): b = len(v); v += [P(t - .13, 0, .0012), P(t + .07, 0, .0012), P(t + .10 + q.uniform(-.02, .05), sd * w * q.uniform(.8, 1.15), -.002)]; f.append((b, b + 1, b + 2) if sd > 0 else (b + 1, b, b + 2))
                b = len(v); v += [P(.80, W * .10), P(.80, -W * .10), P(1.0, 0)]; f.append((b, b + 1, b + 2)); m.add(k, v, f)
                if q.random() < snowy:                                                                                # 枝上的雪：一条厚的，靠外宽、尖上薄
                    n2 = 5; t0, t1 = q.uniform(.10, .28), q.uniform(.80, .97); rows = []
                    for g in range(n2 + 1): t = t0 + (t1 - t0) * g / n2; w = W * .50 * (math.sin(math.pi * (.12 + .82 * g / n2)) ** .7) * q.uniform(.75, 1.2) * (1.05 - .4 * t); e = h * .017 * math.sin(math.pi * (.14 + .78 * g / n2)); rows.append([P(t, -w, .0004), P(t, -w * .55, e * .8), P(t, 0, e), P(t, w * .55, e * .8), P(t, w, .0004)])
                    sheet(m, 'snow', np.array(rows))
        m.add(k, [(x + h * .012 * math.cos(t), y + h * .012 * math.sin(t), z + top * .90) for t in (0, 2.1, 4.2)] + [(x, y, z + top)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)]); mound(m, random.Random(seed(x, y)), 'snow', x, y, z + top * .955, h * .016, h * .016, h * .022)
    G.update(mound=mound, lip=lip, cap=cap, drift=drift, gable_roof=gable_roof, lean=lean, hip_roof=hip_roof, pine=pine)


# ---------- 图案（scene.py 做成贴图用） ----------
def lattice(w=72, h=166):
    """花格窗的一格，照大殿内景：一枚月牙外面套六角圈，下面两层菱形斜格。1 透光，0 是木条"""
    y, x = np.mgrid[0:h, 0:w].astype(float); u, v = (x + .5) / w, (y + .5) / w; H = h / w; c = .5; bar = .075
    ring = np.maximum(np.abs(u - .5), np.abs(u - .5) * .5 + np.abs(v - c) * .866); moon = (np.hypot(u - .5, v - c) < .30) & ~(np.hypot(u - .64, v - c) < .19); top = np.where(ring < .40, moon, ring > .40 + bar); lo = (v - 1.0) / (H - 1.0); p = np.abs(((u + lo * 1.0) % .5) - .25), np.abs(((u - lo * 1.0) % .5) - .25); low = (p[0] < .25 - bar * .55) & (p[1] < .25 - bar * .55); return np.where(v < 1.0, top, low).astype(np.float32)
def relief_band(w=240, h=80):
    """檐板上刻的一段：三座山叠一个圆，两边连着小山。1 是凸起的"""
    y, x = np.mgrid[0:h, 0:w].astype(float); u, v = (x + .5) / h, 1 - (y + .5) / h; W = w / h; g = np.zeros((h, w), bool); line = lambda a, b, t=.055: (lambda d: d < t)(np.abs((b[0] - a[0]) * (a[1] - v) - (a[0] - u) * (b[1] - a[1])) / math.dist(a, b)) & (u > min(a[0], b[0]) - .02) & (u < max(a[0], b[0]) + .02)
    for c, s, t in ((W / 2, .52, .92), (W / 2 - .50, .40, .68), (W / 2 + .50, .40, .68), (0, .40, .55), (W, .40, .55)): g |= line((c - s, .12), (c, t)) | line((c, t), (c + s, .12))
    g |= np.abs(np.hypot(u - W / 2, v - .42) - .17) < .045; g |= (v < .08) | (v > .95); return g.astype(np.float32)

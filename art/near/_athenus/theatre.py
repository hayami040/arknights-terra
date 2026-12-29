"""小剧场的近看版：一块块石头真的垒出来。只在推进副本里用，scene.py 搭完城以后调 build()。
坐标：以圆台面的圆心为原点，X 东、Y 北、Z 上，单位 = 地图单位；台面高 0（地图上高 4.773）。壁龛那边另有一套 (u, w)：u 是观众的右（东南），w 是离圆心多远（东北）。
各部分的位置、半径、高度和 city_athenus.py 里原来那座一样，只换细节，所以和近景叠得上。随机数全用自己的，不碰城的那一个。
石像由 statue.py 雕好存在 out/near/_athenus/statue.npz；台面的贴图由 floor_maps.py 出。"""
import math, pathlib, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from sdf import Noise, spline
OUT = HERE.parents[2] / 'out/near/_athenus'; PI, rad = math.pi, math.radians; Q2 = math.sqrt(.5)
AT = (386.665, 480.6375, 4.773)                                                              # 圆心的地图坐标、台面高
N3 = Noise(31); N4 = Noise(32); RNG = np.random.default_rng(1207)
UW = lambda u, w: (Q2 * (u + w), Q2 * (w - u))                                               # 壁龛那边的坐标 → 东、北
A0, A1 = rad(128), rad(328); R0, DR, DZ, ROWS = .700, .280, .091, 9; STAIRS = [rad(a) for a in (166, 205, 246, 288)]; HALF = .097


class Heap:
    """按料子攒网格；每个点带三个数：这块石头的深浅、磨损、苔"""
    def __init__(s): s.d = {}
    def add(s, k, v, f, tone=.5, wear=0., moss=0.):
        q = s.d.setdefault(k, [[], [], [], 0]); v = np.asarray(v, np.float32); n = len(v); q[0].append(v); q[1].append(np.asarray(f, np.int32) + q[3]); q[2].append(np.stack([np.broadcast_to(np.asarray(a, np.float32), n) for a in (tone, wear, moss)], 1)); q[3] += n


_box = {}
def lattice(na, nb, nc):
    """方块表面的格点（棱上共用）和面"""
    if (na, nb, nc) in _box: return _box[na, nb, nc]
    I = -np.ones((na, nb, nc), np.int64); m = np.zeros((na, nb, nc), bool); m[[0, -1]] = m[:, [0, -1]] = True; m[:, :, [0, -1]] = True; ijk = np.argwhere(m); I[m] = np.arange(len(ijk)); F = []
    for g, flip in ((I[0], 1), (I[-1], 0), (I[:, 0], 0), (I[:, -1], 1), (I[:, :, -1], 0), (I[:, :, 0], 1)):
        q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4); F.append(q[:, ::-1] if flip else q)
    _box[na, nb, nc] = ijk, np.vstack(F); return _box[na, nb, nc]


def ticks(L, r, e):
    """一条边上的格点：两头圆角里密，中间按 e 均匀"""
    c = np.array([0, .12, .32, .6, 1.]) * r; n = max(1, int(round((L - 2 * r) / e))); return np.concatenate([c, r + (L - 2 * r) * np.arange(1, n) / n, L - c[::-1]]) - L / 2


def stone(H, k, size, to, r=.007, rough=.0016, chips=1.5, e=.020, tone=None, moss=0., sag=0., broken=0.):
    """一块石头：size = (长, 深, 高)，棱略磨圆，棱上崩出几处断茬，面上有起伏。to(a, b, c) 把它放到地方：a 沿长、b 沿深、c 从底往上"""
    L, D, T = size; r = min(r, .3 * min(L, D, T)); ax = [ticks(q, r * 1.6 if q > 5 * r else r, e) for q in size]; ijk, F = lattice(*(len(a) for a in ax)); p = np.stack([ax[i][ijk[:, i]] for i in range(3)], 1); half = np.array(size) / 2; sh = RNG.uniform(0, 31, 3)
    q = p + sh; rr = np.minimum(r * (1 + .6 * N3(*(q * 11).T, 1, 2)), .45 * min(size))[:, None]; wear = np.zeros(len(p)); inn = np.clip(p, -half + rr, half - rr); d = p - inn; l = np.linalg.norm(d, axis=1, keepdims=True); n = d / np.maximum(l, 1e-9); edge = (np.abs(d) > rr * .25).sum(1) > 1; p = np.where(l > 1e-9, inn + n * rr, p); jag = N4(*(q * 26).T, 1, 2) * .35 + N3(*(q * 70).T, 1, 2) * .15
    for i in range(RNG.poisson(chips) + (RNG.random() < broken) * 2):                             # 断茬：在棱上挑一点，斜着切掉一片，切面毛毛的
        c = half * RNG.choice((-1, 1), 3); c[RNG.integers(0, 3)] *= RNG.uniform(-1, 1); c[2] = abs(c[2]); m = np.sign(c) * RNG.uniform(.35, 1.2, 3); m /= np.linalg.norm(m); size_ = min(r * RNG.uniform(.7, 2.0) * (RNG.uniform(1.6, 3.4) if RNG.random() < broken else 1), .15 * sorted(size)[1]); far = np.linalg.norm(p - c, axis=1); over = np.maximum(0, (p - c) @ m + size_ * (1 + jag) - np.maximum(0, far - size_ * 3.2) * 1.3); p = p - m * over[:, None]; wear = np.maximum(wear, np.clip(over / size_ * 2, 0, 1))
    b = N3(*(q * 5).T, 1, 3); h = N4(*(q * 24).T, 1, 3); p = p + n * (rough * (b * .9 + h * .9))[:, None]
    if sag: p[:, 2] -= sag * np.exp(-(p[:, 0] / (L * .30)) ** 2) * (p[:, 2] > 0) * np.clip(.4 + (-p[:, 1] / D + .5), 0, 1)          # 台阶中间踩凹了
    p[:, 2] += T / 2; H.add(k, np.stack(to(p[:, 0], p[:, 1], p[:, 2]), 1), F, RNG.uniform() if tone is None else np.clip(tone + RNG.normal() * .10, 0, 1), np.clip(wear + edge * .30, 0, 1), moss)


def polar(r, t, z, jit=.0, swing=.0):
    """弧形排列：a 沿弧，b 往外"""
    dz, dr, tw = RNG.normal(0, jit), RNG.normal(0, jit), RNG.normal(0, swing); f = lambda a, b, c: ((r + dr + b + a * tw) * np.cos(t + a / r), (r + dr + b + a * tw) * np.sin(t + a / r), z + dz + c); return f
def flat(u, w, z, a=0., jit=0.):
    """壁龛那边直的排列：a 沿 u，b 往里"""
    du, dw, dz = RNG.normal(0, 1, 3) * jit; ca, sa = math.cos(a), math.sin(a); return lambda p, q, c: (*UW(u + du + ca * p - sa * q, w + dw + sa * p + ca * q), z + dz + c)
def ground_box(x, y, z, a=0., tilt=0., roll=0.):
    ca, sa = math.cos(a), math.sin(a); return lambda p, q, c: (x + ca * p - sa * q, y + sa * p + ca * q, z + c + tilt * p + roll * q)


def arc_solid(H, k, r0, r1, a0, a1, z0, z1, n=90, **m):
    """石头底下垫的实心弧块，缝里看进去不透光"""
    t = np.linspace(a0, a1, n + 1); c, s = np.cos(t), np.sin(t); v = np.concatenate([np.stack([r * c, r * s, np.full_like(t, z)], 1) for r, z in ((r0, z0), (r1, z0), (r0, z1), (r1, z1))]); N = n + 1; i = np.arange(n); f = [np.stack([a + i, b + i, b + i + 1, a + i + 1], 1) for a, b in ((2 * N, 3 * N), (3 * N, N), (N, 0), (0, 2 * N))]; H.add(k, v, np.vstack(f), **m)
    for j in (0, n): H.add(k, v[[j, N + j, 3 * N + j, 2 * N + j]], [[0, 1, 2, 3]], **m)


def lathe(H, k, x, y, prof, n=96, flute=0, deep=.0, z0=None, z1=None, **m):
    """旋转体，柱身可以带凹槽。prof 是 [(半径, 高)…]"""
    P = np.array(prof, float); t = np.arange(n) / n * 2 * PI; v = []
    for r, z in P: cut = deep * np.abs(np.sin(flute * t / 2)) ** .75 if flute and z0 <= z <= z1 else 0.; q = r - (deep - cut if flute and z0 <= z <= z1 else 0); v.append(np.stack([x + (r - (0 if not flute or not (z0 <= z <= z1) else cut)) * np.cos(t), y + (r - (0 if not flute or not (z0 <= z <= z1) else cut)) * np.sin(t), np.full(n, z)], 1))
    v = np.vstack(v); w = N3(*(v * 6 + 3).T, 1, 3) * .0022; v[:, 0] += w * np.tile(np.cos(t), len(P)); v[:, 1] += w * np.tile(np.sin(t), len(P)); i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(n), indexing='ij'); a, b = (i * n + j).ravel(), (i * n + (j + 1) % n).ravel(); f = np.stack([a, b, b + n, a + n], 1); H.add(k, v, f, **m)
    H.add(k, v[-n:], [[q, q + 1, n - 2 - q, n - 1 - q] for q in range(n // 2 - 1)], **m)


def mould(H, k, box, prof, z, **m):
    """绕着一块长方形走一圈的线脚：box = (u0, w0, u1, w1)，prof 是 [(往外, 高)…]，从下往上"""
    u0, w0, u1, w1 = box; c = [(u0, w0, -1, -1), (u1, w0, 1, -1), (u1, w1, 1, 1), (u0, w1, -1, 1)]; V = []; sub = 26
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        for s in range(sub):
            t = s / sub
            for o, h in prof: V.append((*UW(a[0] + a[2] * o + (b[0] + b[2] * o - a[0] - a[2] * o) * t, a[1] + a[3] * o + (b[1] + b[3] * o - a[1] - a[3] * o) * t), z + h))
    v = np.array(V); n = len(prof); M = 4 * sub; q = N3(*(v * 7).T, 1, 3) * .0030 + N4(*(v * 24).T, 1, 2) * .0014; v[:, 2] += q; v[:, 0] += q * .6; i, j = np.meshgrid(np.arange(M), np.arange(n - 1), indexing='ij'); a, b = (i * n + j).ravel(), (((i + 1) % M) * n + j).ravel(); H.add(k, v, np.stack([a, b, b + 1, a + 1], 1), **m)
    H.add(k, v[[s * n + n - 1 for s in (0, sub, 2 * sub, 3 * sub)]] - [0, 0, .001], [[0, 1, 2, 3]], **m)


# ---------- 座位 ----------
def seats(H):
    arc_solid(H, 'core', .72, 3.2, A0 + .03, A1 - .03, -.9, -.075); arc_solid(H, 'core', 3.18, 3.36, A0 + .10, A1 - .10, -1.35, .985)
    for i in range(ROWS):
        q = R0 + DR * i; z = DZ * (i + 1); s = .10 * (i / ROWS) ** 2; a0, a1 = A0 + s, A1 - s; arc_solid(H, 'core', q + .10, q + DR + .02, a0 + .02, a1 - .02, -.6, z - .04, tone=.3)
        lo = q + DR / 2; cut = [a0] + [e for a in STAIRS for e in (a - HALF / lo, a + HALF / lo)] + [a1]
        for a, b in zip(cut[::2], cut[1::2]):
            for kind, r0, r1, z0, z1, size in (('step', q - .012, q + .115, z - .20, z - DZ - .004, .62), ('seat', q + .078, q + DR + .004, z - .085, z, .66)):          # 前面一条放脚的浅槽，后面坐人的石条
                rm = (r0 + r1) / 2; L = (b - a) * rm; n = max(1, round(L / size)); w = np.clip(RNG.normal(1, .16, n), .6, 1.4); t = a + np.concatenate([[0], np.cumsum(w / w.sum())]) * (b - a)
                for j in range(n):
                    l = (t[j + 1] - t[j]) * rm - .0030; to = polar(rm, (t[j] + t[j + 1]) / 2, z0, .0013, .0025)
                    if kind == 'seat': stone(H, 'lime', (l, r1 - r0, z1 - z0), to, r=.0072, rough=.0017, chips=2.0, e=.016, moss=.12, broken=.16)
                    else: stone(H, 'lime2', (l, r1 - r0, z1 - z0), to, r=.006, rough=.0020, chips=.8, e=.022, moss=.55)
        for a in STAIRS:                                                                       # 直台阶：一排两级，中间踩凹
            for r0, r1, zt in ((q - .004, q + .137, z - DZ * .5), (q + .137, q + DR - .006, z - .002)):
                rm = (r0 + r1) / 2; w = 2 * HALF * rm / lo - .004; stone(H, 'lime3', (w, r1 - r0 + .004, .13), polar(rm, a, zt - .13, .0009, .0015), r=.0060, rough=.0012, chips=1.0, e=.012, sag=.009, moss=.2, broken=.05)
    # 顶上一圈矮墙：外面一皮皮的石块、扶壁，墙头盖石板
    q = R0 + DR * ROWS; a0, a1 = A0 + .10, A1 - .10; n = 20; zt = .994; zb = -1.35
    for f0, f1, r, dep, courses in ((zb, zt, 3.355, .085, 13), (.80, zt, 3.222, .07, 1)):
        for c in range(courses):
            h = (f1 - f0) / courses; m = round((a1 - a0) * r / .36); off = .5 * (c % 2)
            for j in range(m + (c % 2)):
                t0, t1 = max(0, (j - off) / m), min(1, (j + 1 - off) / m)
                if t1 - t0 > .003: stone(H, 'lime2' if RNG.random() < .72 else 'lime', ((t1 - t0) * (a1 - a0) * r - .006, dep, h - .005), polar(r, a0 + (t0 + t1) / 2 * (a1 - a0), f0 + c * h, .003), r=.008, rough=.0030, chips=.9, e=.045, moss=.35 if c < 3 else .08)
    for i in range(n):
        t = a0 + (a1 - a0) * (i + .5) / n
        for c in range(6): h = (.86 + 1.35) / 6; stone(H, 'lime2', (.150 + .012 * (c == 0), .155, h - .004), polar(3.43, t, zb + c * h, .002), r=.010, rough=.003, chips=1.5, e=.04, moss=.3 if c < 2 else .05)
        stone(H, 'lime', (.175, .175, .050), polar(3.43, t, .858, .001), r=.010, chips=1.5, e=.03)
    m = 19; w = np.clip(RNG.normal(1, .12, m), .7, 1.3); t = a0 + np.concatenate([[0], np.cumsum(w / w.sum())]) * (a1 - a0)
    for j in range(m): l = (t[j + 1] - t[j]) * 3.31 - .005; stone(H, 'lime', (l, .297, .088), polar(3.3165, (t[j] + t[j + 1]) / 2, zt, .003, .004), r=.010, rough=.0024, chips=3.0, e=.024, moss=.15, broken=.25)


# ---------- 圆台面和它外面那道长苔的浅沟 ----------
def soften(M, k=(.06, .24, .40, .24, .06)):
    """高低图先糊一点再给网格用：网格比刻缝粗，不糊会咬出锯齿；最细的一层由料子里的凹凸图补"""
    for ax in (0, 1): M = sum(np.roll(M, i - 2, ax) * q for i, q in enumerate(k))
    return M


def floor(H):
    z = np.load(OUT / 'floor_height.npz'); M, E, R, RI = z['H'], float(z['E']), float(z['R']), float(z['RI']); lim = RI - .0015; n = 1300; M = soften(M); g = np.linspace(-lim, lim, n); X, Y = np.meshgrid(g, g, indexing='ij'); r = np.hypot(X, Y); m = M.shape[0]; ij = lambda a: np.clip(((a / E + 1) / 2 * m - .5), 0, m - 1.001); fx, fy = ij(X), ij(-Y); i, j = fx.astype(int), fy.astype(int); a, b = fx - i, fy - j; Z = (M[j, i] * (1 - a) + M[j, i + 1] * a) * (1 - b) + (M[j + 1, i] * (1 - a) + M[j + 1, i + 1] * a) * b
    c = r <= lim - .001; c = c[:-1, :-1] & c[1:, :-1] & c[1:, 1:] & c[:-1, 1:]; I = np.arange(n * n).reshape(n, n); f = np.stack([I[:-1, :-1][c], I[1:, :-1][c], I[1:, 1:][c], I[:-1, 1:][c]], 1); used = np.zeros(n * n, bool); used[f] = True; new = np.cumsum(used) - 1; H.add('floor', np.stack([X, Y, Z], -1).reshape(-1, 3)[used], new[f])
    arc_solid(H, 'core', .55, R - .02, 0, 2 * PI, -.3, -.009, 120); n = 26; w = np.clip(RNG.normal(1, .13, n), .7, 1.3); t = .13 + np.concatenate([[0], np.cumsum(w / w.sum())]) * 2 * PI          # 外圈一环边石
    for j in range(n): rm = (R + RI) / 2; stone(H, 'lime', ((t[j + 1] - t[j]) * rm - .0035, R - RI - .001, .11), polar(rm, (t[j] + t[j + 1]) / 2, -.1106, .0005, .0010), r=.0034, rough=.0010, chips=1.3, e=.012, moss=.30, broken=.05)
    # 沟底：湿土和苔；敞开的那半边铺一圈弧形石板，外沿一道矮石边（照官方图里圆台外那圈）
    t = np.linspace(0, 2 * PI, 361); rr = np.linspace(R - .01, 1.12, 26); T, Q = np.meshgrid(t, rr, indexing='ij'); X, Y = Q * np.cos(T), Q * np.sin(T); Z = -.098 + .014 * N3(X * 9, Y * 9, 0 * X, 1, 3); i, j = np.meshgrid(np.arange(360), np.arange(25), indexing='ij'); a = (i * 26 + j).ravel(); H.add('soil', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([a, a + 26, a + 27, a + 1], 1)[:, ::-1])
    open0, open1 = A1 - 2 * PI + .06, A0 - .06
    for r0, r1, n, zt in ((.785, .925, 9, -.066), (.932, 1.040, 11, -.068)):
        w = np.clip(RNG.normal(1, .14, n), .7, 1.3); t = open0 + np.concatenate([[0], np.cumsum(w / w.sum())]) * (open1 - open0)
        for j in range(n):
            rm = (r0 + r1) / 2; tm = (t[j] + t[j + 1]) / 2
            if rm * math.cos(tm - PI / 4) > .62: continue                                       # 台基压住的地方不铺
            stone(H, 'lime2', ((t[j + 1] - t[j]) * rm - .006, r1 - r0, .06), polar(rm, tm, zt - .06, .003, .006), r=.007, rough=.0020, chips=1.4, e=.014, moss=.8, broken=.07)
    n = 12; t = np.linspace(open0, open1, n + 1)
    for j in range(n):
        tm = (t[j] + t[j + 1]) / 2
        if 1.09 * math.cos(tm - PI / 4) > .66: continue
        stone(H, 'lime', ((t[j + 1] - t[j]) * 1.085 - .007, .080, .30), polar(1.085, tm, -.335, .002, .006), r=.007, rough=.0020, chips=1.5, e=.014, moss=.6, broken=.07)


# ---------- 台基、壁龛、柱子 ----------
def courses(H, k, u0, u1, w0, w1, z0, z1, n, size, thick=None, r=.006, moss=lambda c: .1, e=.022, chips=1.8, faces='fr'):
    """一段墙：一皮皮错缝的石块。只垒看得见的几面：f 朝观众，r 观众右手那面，l 左手那面，b 背面"""
    h = (z1 - z0) / n; d = thick or .12
    for c in range(n):
        z = z0 + c * h; flip = c % 2
        for side, a, b, at, turn, ln in (('f', u0, u1, w0 + d / 2, 0, u1 - u0), ('b', u0, u1, w1 - d / 2, 0, u1 - u0), ('r', w0, w1, u1 - d / 2, 1, w1 - w0), ('l', w0, w1, u0 + d / 2, 1, w1 - w0)):
            if side not in faces: continue
            lo, hi = (a + d * (flip if turn == 0 else 1 - flip), b - d * (flip if turn == 0 else 1 - flip)) if ln > 3 * d else (a, b); m = max(1, round((hi - lo) / size)); w = np.clip(RNG.normal(1, .13, m), .7, 1.3); t = lo + np.concatenate([[0], np.cumsum(w / w.sum())]) * (hi - lo)
            for j in range(m):
                p = (t[j] + t[j + 1]) / 2; s = RNG.normal(0, .0014); to = flat(p, at + s, z) if not turn else flat(at + s, p, z, PI / 2)
                stone(H, k if RNG.random() < .88 else {'lime': 'lime2', 'lime2': 'lime'}.get(k, k), (t[j + 1] - t[j] - .0034, d, h - .0032), to, r=r, rough=.0017, chips=chips * .7, e=e, moss=moss(c), broken=.10)


def solid(H, k, u0, u1, w0, w1, z0, z1, **m):
    v = [(*UW(u, w), z) for z in (z0, z1) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]; H.add(k, v, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], **m)


CORNICE = [(.000, .0), (.004, .012), (.004, .030), (.014, .036), (.018, .050), (.034, .060), (.046, .066), (.048, .088), (.056, .094), (.060, .108), (.052, .112), (.0, .118)]
def paving(H, k, u0, u1, w0, w1, z, nu, nw, moss=.2, skip=lambda u, w: False):
    ws = np.linspace(w0, w1, nw + 1)
    for i in range(nw):
        w = np.clip(RNG.normal(1, .16, nu), .65, 1.35); t = u0 + np.concatenate([[0], np.cumsum(w / w.sum())]) * (u1 - u0)
        for j in range(nu):
            a, b = (t[j] + t[j + 1]) / 2, (ws[i] + ws[i + 1]) / 2
            if not skip(a, b): stone(H, k, (t[j + 1] - t[j] - .005, ws[i + 1] - ws[i] - .005, .07), flat(a, b, z - .07, 0, .0014), r=.006, rough=.0016, chips=1.2, e=.022, moss=moss, broken=.10)


def stage(H):
    """两级台基：底下一级长石条，上面一级带线脚"""
    solid(H, 'core', -1.40, 1.40, .73, 1.72, -.8, .06); courses(H, 'lime2', -1.444, 1.444, .705, 1.75, -.55, .105, 4, .56, .13, r=.007, moss=lambda c: .85 if c < 3 else .45, e=.024, chips=2.4, faces='frl'); paving(H, 'lime2', -1.435, 1.435, .712, .86, .104, 7, 1, .5); paving(H, 'lime2', 1.30, 1.440, .86, 1.74, .104, 1, 3, .5); paving(H, 'lime2', -1.440, -1.30, .86, 1.74, .104, 1, 3, .5)
    solid(H, 'core', -1.29, 1.29, .85, 1.60, .0, .19); courses(H, 'lime', -1.3125, 1.3125, .8225, 1.6275, .104, .205, 1, .62, .12, r=.006, e=.020, faces='frl', moss=lambda c: .35); mould(H, 'lime', (-1.3125, .8225, 1.3125, 1.6275), [(.000, .0), (.006, .004), (.008, .014), (.014, .020), (.016, .034), (.010, .040), (.0, .041)], .204, moss=.15); paving(H, 'lime', -1.314, 1.314, .822, 1.6275, .2465, 6, 3, .22, lambda u, w: abs(u) < .30 and .98 < w < 1.38)
    solid(H, 'core', -.42, .42, 1.55, 2.24, .0, .19); paving(H, 'lime2', -.43, .43, 1.60, 2.24, .2455, 3, 3, .35)          # 龛里面也铺地
    # 石像的座：两级，中间一块刻字的板子
    c = 1.155; solid(H, 'core', -.44, .44, c - .29, c + .29, .2, .335); courses(H, 'lime', -.475, .475, c - .325, c + .325, .245, .290, 1, .32, .10, r=.007, e=.016, faces='frl', moss=lambda q: .2); mould(H, 'lime', (-.440, c - .295, .440, c + .295), [(.026, .0), (.026, .006), (.012, .014), (.004, .018), (.004, .036), (.012, .040), (.018, .046), (.018, .054), (.0, .056)], .288, moss=.1)


def drum_column(H, u, w, z0, z1, r, k='marble'):
    x, y = UW(u, w); s = r / .091; b = .16 * s * .62
    stone(H, 'lime', (2.75 * r, 2.75 * r, .040), flat(u, w, z0, 0, .001), r=.006, rough=.002, chips=2.5, e=.018)
    z = z0 + .038; lathe(H, k, x, y, [(r * 1.34, z), (r * 1.38, z + .010), (r * 1.34, z + .022), (r * 1.18, z + .026), (r * 1.13, z + .034), (r * 1.20, z + .040), (r * 1.23, z + .047), (r * 1.17, z + .055), (r * 1.06, z + .058)], 72)
    a, t = z + .058, z1 - .128; hs = np.linspace(a, t, 60); joint = [a + (t - a) * q for q in (.30, .62)]; P = [((r * (1.0 - .15 * ((h - a) / (t - a)) ** 1.6)) * (1 - .035 * math.exp(-min(abs(h - j) for j in joint) ** 2 / .003 ** 2)), h) for h in sorted([*hs, *[j + d for j in joint for d in (-.004, 0, .004)]])]; lathe(H, k, x, y, P, 200, 20, .0105 * s, a + .012, t - .010, tone=.55 + RNG.normal() * .1)
    rt = r * .85; lathe(H, k, x, y, [(rt, t), (rt * 1.06, t + .005), (rt * 1.06, t + .012), (rt * .99, t + .016), (rt * .99, t + .034), (rt * 1.07, t + .038), (rt * 1.10, t + .044), (rt * 1.30, t + .060), (rt * 1.46, t + .074), (rt * 1.50, t + .082), (rt * 1.44, t + .088)], 120)
    for i in range(18): q = i / 18 * 2 * PI; e = np.array([[math.cos(q), math.sin(q)]]); ico = blob_pts(.0125 * s, (1, .55, 1.25)); c, d = math.cos(q), math.sin(q); v = np.stack([x + c * rt * 1.30 + ico[0][:, 1] * c - ico[0][:, 0] * d, y + d * rt * 1.30 + ico[0][:, 1] * d + ico[0][:, 0] * c, t + .064 + ico[0][:, 2]], 1); H.add(k, v, ico[1])          # 柱头上一圈卵形的花纹
    m = 1.62 * r; mould(H, k, (u - m + .012, w - m + .012, u + m - .012, w + m - .012), [(.0, .0), (.002, .010), (.008, .014), (.010, .032), (.012, .038), (.0, .040)], t + .088, tone=.6)


_ico = {}
def blob_pts(r, s=(1, 1, 1), n=8):
    if n not in _ico: t, p = np.meshgrid(np.linspace(0, PI, n), np.arange(2 * n) / (2 * n) * 2 * PI, indexing='ij'); v = np.stack([np.sin(t) * np.cos(p), np.sin(t) * np.sin(p), np.cos(t)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n - 1), np.arange(2 * n), indexing='ij'); a, b = (i * 2 * n + j).ravel(), (i * 2 * n + (j + 1) % (2 * n)).ravel(); _ico[n] = v, np.stack([a, a + 2 * n, b + 2 * n, b], 1)
    v, f = _ico[n]; return v * r * np.array(s), f


HOLE = lambda a, z: a > 1.95 + .25 * math.sin(z * 9) and z > 1.80                             # 半圆顶左后角塌了一块还没修好：太阳从那里照进来，勾出石像的头和琴
def niche(H, hole=HOLE):
    for s in (-1, 1):
        u0, u1 = sorted((s * .525, s * 1.435)); solid(H, 'core', u0 + .05, u1 - .05, 1.70, 1.96, .0, 1.70); courses(H, 'lime', u0, u1, 1.6275, 2.0125, .10, 1.752, 9, .31, .13, moss=lambda c: .3 if c < 2 else .06, faces='frlb')
        solid(H, 'core', u0 + .02, u1 - .02, 1.60, 2.02, 1.74, 1.84); mould(H, 'lime', (u0 - .008, 1.612, u1 + .008, 2.028), CORNICE, 1.750, tone=.62)
        for u in (.63, 1.33):                                                                 # 每根柱子顶着自己那一段檐口
            drum_column(H, s * u, 1.54, .245, 1.752, .091); solid(H, 'core', s * u - .125, s * u + .125, 1.42, 1.64, 1.752, 1.82); mould(H, 'lime', (s * u - .135, 1.405, s * u + .135, 1.66), CORNICE, 1.750, tone=.62)
    # 拱：两边的墩，拱券一块块楔形石，中间的锁石大一点
    for s in (-1, 1): solid(H, 'core', s * .49 - .055, s * .49 + .055, 1.60, 2.00, .1, 2.08); courses(H, 'lime', s * .49 - .070, s * .49 + .070, 1.560, 2.02, .245, 2.06, 11, .23, .066, r=.007, faces='frl', e=.022); mould(H, 'lime', (s * .49 - .070, 1.556, s * .49 + .070, 2.02), [(.0, .0), (.010, .006), (.016, .018), (.022, .024), (.022, .040), (.0, .042)], 2.056)
    n = 15; rm, dep = .490, .47
    for i in range(n):
        a = PI * (i + .5) / n; key = i == n // 2; da = PI / n; big = .030 if key else 0
        stone(H, 'lime', (da * rm - .005, dep + big, .140 + big * 1.4), (lambda a, big: lambda p, q, c: (*UW((rm - .070 + c) * np.cos(a + p / rm), 1.785 + q - big / 2), 2.098 + (rm - .070 + c) * np.sin(a + p / rm)))(a, big), r=.007, rough=.0024, chips=1.6, e=.018)
    arch = [((rm + .070 + o) , d) for o, d in ((.0, .0), (.022, .0), (.026, .012), (.014, .018), (.012, .030), (.0, .034))]; t = np.linspace(0, PI, 61); V = np.vstack([np.stack([*UW(q * np.cos(t), np.full(61, 1.548 + d)), 2.098 + q * np.sin(t)], 1) for q, d in arch]); i, j = np.meshgrid(np.arange(5), np.arange(60), indexing='ij'); a = (i * 61 + j).ravel(); H.add('lime', V, np.stack([a, a + 1, a + 62, a + 61], 1), tone=.65)          # 拱外沿的一道线脚
    # 龛：半圆的凹墙和半个圆顶，也是一块块垒的
    R, cw, th = .425, 1.80, .13; h = (2.10 - .245) / 11
    for c in range(11):
        m = 6 + c % 2; e = np.linspace(-.06, PI + .06, m + 1) if c % 2 == 0 else np.concatenate([[-.06], np.linspace(-.06, PI + .06, 7)[:-1] + PI / 12 + .01, [PI + .06]])
        for j in range(len(e) - 1):
            a = (e[j] + e[j + 1]) / 2; z = .245 + c * h
            if not hole(a, z + h / 2): stone(H, 'niche', ((e[j + 1] - e[j]) * R - .004, th, h - .005), (lambda a, z: lambda p, q, k: (*UW((R + th / 2 + q) * np.cos(a - p / R), cw + (R + th / 2 + q) * np.sin(a - p / R)), z + k))(a, z), r=.006, rough=.0030, chips=1.3, e=.026, moss=.12)
    band = [(.0, .0), (.012, .004), (.016, .016), (.024, .022), (.024, .034), (.0, .038)]; t = np.linspace(0, PI, 49); keep = np.array([not hole(a, 2.10) for a in (t[1:] + t[:-1]) / 2]); V = np.vstack([np.stack([*UW((R - o) * np.cos(t), cw + (R - o) * np.sin(t)), np.full(49, 2.085 + d)], 1) for o, d in band]); i, j = np.meshgrid(np.arange(5), np.arange(48)[keep], indexing='ij'); a = (i * 49 + j).ravel(); H.add('lime', V, np.stack([a, a + 1, a + 50, a + 49], 1), tone=.5)
    for c, m in enumerate((6, 5, 5, 3)):
        b0, b1 = PI / 2 * c / 4.4, PI / 2 * (c + 1) / 4.4; bm = (b0 + b1) / 2; e = np.linspace(-.02, PI + .02, m + 1)
        for j in range(m):
            a = (e[j] + e[j + 1]) / 2; q0 = R * math.cos(bm)
            if not hole(a, 2.10 + R * math.sin(bm)): stone(H, 'niche', ((e[j + 1] - e[j]) * R - .004, th, (b1 - b0) * R - .004), (lambda a, b0: lambda p, q, k: (lambda t, b: (*UW((R + th / 2 + q) * np.cos(b) * np.cos(t), cw + (R + th / 2 + q) * np.cos(b) * np.sin(t)), 2.10 + (R + th / 2 + q) * np.sin(b)))(a - p / R, b0 + k / R))(a, b0), r=.006, rough=.0030, chips=1.6, e=.026)


# ---------- 旁边的东西：脚手架、垂布、石块堆、碎石 ----------
def rod(H, k, a, b, r, n=10):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; d /= np.linalg.norm(d); p = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); p /= np.linalg.norm(p); q = np.cross(d, p); t = np.arange(n) / n * 2 * PI; c = np.cos(t)[:, None] * p + np.sin(t)[:, None] * q; v = np.vstack([a + c * r, b + c * r]); i = np.arange(n); H.add(k, v, np.vstack([np.stack([i, (i + 1) % n, n + (i + 1) % n, n + i], 1), [[n + q, n + q + 1, 2 * n - 2 - q, 2 * n - 1 - q] for q in range(n // 2 - 1)]]))
def scaffold(H, u0, u1, w0, w1, z0, levels, planks=()):
    P = lambda u, w, z: (*UW(u, w), z); r = .0105; zt = levels[-1] + .13; C = [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]
    for u, w in C: rod(H, 'steel', P(u, w, z0), P(u + RNG.normal(0, .004), w, zt), r)
    for i, z in enumerate(levels):
        for j in range(4): a, b = C[j], C[(j + 1) % 4]; o = .05; du, dw = (b[0] - a[0]), (b[1] - a[1]); l = math.hypot(du, dw); rod(H, 'steel', P(a[0] - du / l * o, a[1] - dw / l * o, z + .012 * (j % 2)), P(b[0] + du / l * o, b[1] + dw / l * o, z + .012 * (j % 2)), r * .85)
        lo = levels[i - 1] if i else z0
        for j in (0, 1): a, b = C[j], C[(j + 1) % 4]; a, b = (a, b) if (i + j) % 2 else (b, a); rod(H, 'steel', P(*a, lo + .02), P(*b, z - .01), r * .6)
        if i in planks:
            n = 5; dw = (w1 - w0 + .06) / n
            for j in range(n): stone(H, 'plank', (u1 - u0 + RNG.uniform(.06, .16), dw - .006, .014), flat((u0 + u1) / 2 + RNG.uniform(-.03, .03), w0 - .03 + dw * (j + .5), z + .016, RNG.normal(0, .006)), r=.003, rough=.0012, chips=.4, e=.05)


def cloth(H, top, drop, seed, folds=9, billow=.05, tear=.12, k='cloth', sag=.055):
    """挂在横杆上的旧帆布：top 是挂的几点（u, w, z），两点之间往下坠；drop 是垂多长"""
    g = np.random.default_rng(seed); T = np.array(top, float); ns, nt = 190, 90; s = np.linspace(0, 1, ns); seg = np.linspace(0, 1, len(T)); P = np.stack([np.interp(s, seg, T[:, i]) for i in range(3)], 1); near = np.min(np.abs(s[:, None] - seg[None]), 1) * (len(T) - 1); d = np.gradient(P[:, :2], axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nrm = np.stack([-d[:, 1], d[:, 0]], 1); L = drop * (1 + tear * N3(s * 7 + seed, 0 * s, 0 * s, 1, 3)); t = np.linspace(0, 1, nt); S, Tt = np.meshgrid(s, t, indexing='ij'); w = N3(S * 3, Tt * 1.5 + seed, 0 * S, 1, 3)
    ph = S * folds * 2 * PI + w * 2.4 + 1.2 * Tt * np.sin(S * 9 + seed); amp = billow * (.18 + .82 * Tt ** .7) * (.6 + .5 * N4(S * 4 + seed, Tt, 0 * S, 1, 2)); o = amp * (np.abs(np.sin(ph / 2)) ** .8 - .5) + .35 * amp * np.sin(ph * 1.37 + 1) + billow * .8 * w * Tt; gather = .10 * np.sin(PI * Tt) * np.sin(S * 2 * PI + seed); swag = sag * np.sin(PI * near)[:, None] * (1 - Tt * .6)
    U = P[:, 0][:, None] + d[:, 0][:, None] * (gather * .3 + .012 * np.sin(ph)) - nrm[:, 0][:, None] * (o + .012); W = P[:, 1][:, None] + d[:, 1][:, None] * (gather * .3 + .012 * np.sin(ph)) - nrm[:, 1][:, None] * (o + .012); Z = P[:, 2][:, None] - swag - L[:, None] * Tt; V = np.stack([*UW(U, W), Z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(ns - 1), np.arange(nt - 1), indexing='ij'); a = (i * nt + j).ravel(); keep = ~((N4(S * 11 + 3, Tt * 7 + seed, 0 * S, 1, 2) > 1.0 - .30 * Tt ** 4)[:-1, :-1].ravel()); H.add(k, V, np.stack([a, a + 1, a + nt + 1, a + nt], 1)[keep], tone=np.clip(.5 + .3 * w.ravel(), 0, 1), moss=(Tt ** 3).ravel())


def pile(H, u, w, z, nu, nw, nz, size, kinds, seed, a=0., frame='uw'):
    """码起来的方石料：一层层错缝，上面几层缺几块，歪一点"""
    g = np.random.default_rng(seed); L, D, T = size; ca, sa = math.cos(a), math.sin(a)
    for c in range(nz):
        for i in range(nu - (c > nz - 2)):
            for j in range(nw):
                if c >= nz - 2 and g.random() < (.30 if c == nz - 2 else .55): continue
                p, q = (i - (nu - 1) / 2 + .25 * (c % 2)) * (L + .006) + g.normal(0, .005), (j - (nw - 1) / 2) * (D + .006) + g.normal(0, .005); l, d, t = L * g.uniform(.86, 1.04), D * g.uniform(.9, 1.02), T; k = kinds[int(g.integers(len(kinds)))]
                to = flat(u + ca * p - sa * q, w + sa * p + ca * q, z + c * (T + .002), a + g.normal(0, .035)) if frame == 'uw' else ground_box(u + ca * p - sa * q, w + sa * p + ca * q, z + c * (T + .002), a + g.normal(0, .035)); stone(H, k, (l, d, t), to, r=.006, rough=.0024, chips=2.6, e=.014, broken=.35)


def stump(H, x, y, z0, h, r, seed):
    """入口两边的矮柱：下面是断了的凹槽柱身，顶上压一块方石板（官方图圆台两侧各一根）"""
    stone(H, 'lime2', (3.0 * r, 3.0 * r, .06), ground_box(x, y, z0, .5 + seed), r=.007, chips=3, e=.018, moss=.5, broken=.3); hs = np.linspace(z0 + .06, z0 + h, 40); lathe(H, 'marble', x, y, [(r * (1 - .10 * (q - z0) / h), q) for q in hs], 160, 16, .008, z0 + .075, z0 + h - .02, tone=.4); stone(H, 'lime', (2.7 * r, 2.7 * r, .045), ground_box(x, y, z0 + h, .5 + seed, .02, -.015), r=.006, chips=3, e=.016, broken=.4)


def rubble(H, pts, k=('lime', 'lime2', 'pink')):
    for x, y, z, s in pts: stone(H, k[int(RNG.integers(len(k)))], (s * RNG.uniform(1, 1.6), s * RNG.uniform(.8, 1.2), s * RNG.uniform(.6, .9)), ground_box(x, y, z - s * .18, RNG.uniform(0, 6.28), RNG.normal(0, .22), RNG.normal(0, .22)), r=s * .22, rough=s * .07, chips=4, e=max(.010, s * .16), moss=.25)


def props(H):
    # 左边：壁龛旁的脚手架，挂着旧帆布（原来就有一座，位置不变）
    scaffold(H, -2.02, -1.50, 1.62, 2.02, -.50, (.12, .55, .95, 1.31), planks=(1, 3)); cloth(H, [(-2.05, 1.595, 1.33), (-1.86, 1.595, 1.33), (-1.66, 1.595, 1.33), (-1.47, 1.595, 1.33)], 1.05, 3, 6, .075)
    # 右边：矮一点的一座，前面挂一幅布，侧面只遮上半截，露出里面的架子
    scaffold(H, 1.56, 2.06, 1.60, 2.00, -.55, (.05, .50, .95), planks=(1,)); front = [(1.525 + .115 * i, 1.586, .967) for i in range(6)]; side = [(2.074, 1.60 + .10 * i, .967) for i in range(5)]
    cloth(H, front, 1.0, 8, 5, .085, .16, sag=.020); cloth(H, side, .46, 21, 4, .055, .30, sag=.020)
    for q in front: rod(H, 'steel', (*UW(q[0], 1.572), .935), (*UW(q[0], 1.606), .976), .0045); rod(H, 'steel', (*UW(q[0], 1.606), .976), (*UW(q[0], 1.614), .945), .0045)          # 布用绳扣系在横杆上
    for q in side: rod(H, 'steel', (*UW(2.088, q[1]), .935), (*UW(2.054, q[1]), .976), .0045); rod(H, 'steel', (*UW(2.054, q[1]), .976), (*UW(2.046, q[1]), .945), .0045)
    # 石块堆：红的白的混着码，照官方图台上两边那几堆
    pile(H, 1.02, .985, .246, 3, 2, 3, (.168, .105, .074), ('pink', 'pink2', 'pink', 'lime', 'pink2'), 11, .06); pile(H, .72, .93, .246, 1, 1, 2, (.20, .14, .11), ('lime', 'marble'), 12, -.12); pile(H, -1.03, 1.02, .246, 3, 2, 4, (.160, .100, .070), ('pink', 'pink2', 'lime2', 'pink', 'pink2'), 13, -.05); pile(H, -.72, .925, .246, 2, 1, 1, (.17, .11, .085), ('marble', 'lime'), 14, .10)
    g = np.random.default_rng(77); R = []
    for _ in range(34): u, w = g.choice((-1, 1)) * g.uniform(.62, 1.28), g.uniform(.85, 1.36); R.append((*UW(u, w), .247, g.uniform(.008, .026)))
    for _ in range(40): t = g.uniform(rad(-30), rad(12)); q = g.uniform(1.15, 1.75); R.append((q * math.cos(t), q * math.sin(t), -.335, g.uniform(.015, .055)))
    rubble(H, R)


def parodos(H, z=-.335):
    """观众席和台基之间的入口：碎拼的石板路，缝里长草，边上卸着几块白石料"""
    stump(H, 1.16, -.44, -40., .78, .062, .1)          # 右边那根埋到地底下：镜头从它旁边擦过，推进防抖会把它的边撕成锯齿。不能直接删，后面摆石头的随机数会跟着变
    stump(H, -.60, 1.12, -.34, .74, .060, .7); g = np.random.default_rng(91); pts = []; tries = 0
    while len(pts) < 62 and tries < 6000:
        tries += 1; t, q = g.uniform(rad(-37), rad(20)), g.uniform(1.16, 2.75); x, y = q * math.cos(t), q * math.sin(t); u, w = Q2 * (x - y), Q2 * (x + y); end = math.atan2(y, x) < A1 - 2 * PI + .10 * min(1, (q - .7) / 2.5) ** 2 + .03
        if end or (w > .66 and u < 1.50) or any(math.hypot(x - a, y - b) < .175 for a, b in pts): continue
        pts.append((x, y))
    for x, y in pts: s = g.uniform(.17, .23); stone(H, 'lime2' if g.random() < .7 else 'lime', (s, s * g.uniform(.75, .95), .05), ground_box(x, y, z - .035 + g.normal(0, .004), g.uniform(0, 3), g.normal(0, .02), g.normal(0, .02)), r=.020, rough=.005, chips=4, e=.022, moss=.8)
    pile(H, 1.62, -.62, z + .012, 2, 1, 2, (.24, .15, .12), ('marble', 'lime'), 15, .35, 'xy'); pile(H, 2.02, -.80, z + .012, 1, 1, 1, (.30, .19, .15), ('lime',), 16, -.5, 'xy')


def grass(H, n, where, seed, h=(.02, .05), k='blade'):
    """一根根草：where(g) 给一个落脚点 (x, y, z) 或 None"""
    g = np.random.default_rng(seed); V, F, T = [], [], []; c = 0
    for _ in range(n):
        p = where(g)
        if p is None: continue
        for _ in range(int(g.integers(3, 7))):
            x, y = p[0] + g.normal(0, .008), p[1] + g.normal(0, .008); a, l, b = g.uniform(0, 6.28), g.uniform(*h), g.uniform(.2, .8); w = g.uniform(.0018, .0034); ca, sa = math.cos(a), math.sin(a); V += [(x - sa * w, y + ca * w, p[2]), (x + sa * w, y - ca * w, p[2]), (x + ca * l * b * .35 - sa * w * .8, y + sa * l * b * .35 + ca * w * .8, p[2] + l * .6), (x + ca * l * b * .35 + sa * w * .8, y + sa * l * b * .35 - ca * w * .8, p[2] + l * .6), (x + ca * l * b, y + sa * l * b, p[2] + l * (1 - .35 * b))]; F += [(c, c + 1, c + 3), (c, c + 3, c + 2), (c + 2, c + 3, c + 4)]; T += [g.uniform()] * 5; c += 5
    if V: H.add(k, V, F, tone=np.array(T))


def weeds(H):
    ok = lambda x, y: Q2 * (x + y) < .69
    def gutter(g): t, r = g.uniform(0, 2 * PI), g.uniform(.706, .775); x, y = r * math.cos(t), r * math.sin(t); return (x, y, -.10) if ok(x, y) and N3(np.float64(x * 5), np.float64(y * 5), np.float64(0.), 1, 2) > -.05 else None
    def ring(g): t, r = g.uniform(A1 - 2 * PI + .05, A0 - .05), g.uniform(.78, 1.05); x, y = r * math.cos(t), r * math.sin(t); return (x, y, -.085) if ok(x, y) and N3(np.float64(x * 6), np.float64(y * 6), np.float64(4.), 1, 2) > .25 else None
    def way(g): t, r = g.uniform(rad(-38), rad(25)), g.uniform(1.13, 2.9); x, y = r * math.cos(t), r * math.sin(t); return (x, y, -.355) if (ok(x, y) or Q2 * (x - y) > 1.5) and N3(np.float64(x * 4), np.float64(y * 4), np.float64(9.), 1, 2) > -.15 else None
    grass(H, 900, gutter, 101, (.012, .034)); grass(H, 260, ring, 102, (.012, .030)); grass(H, 2600, way, 103, (.02, .055))
    def foot(g): u = g.uniform(-1.5, 1.5); return (*UW(u, g.uniform(.690, .703)), -.10) if N3(np.float64(u * 5), np.float64(1.), np.float64(2.), 1, 2) > .1 and abs(u) < .78 else None
    grass(H, 240, foot, 104, (.012, .034))


def geometry(hole=HOLE):
    H = Heap(); seats(H); floor(H); stage(H); niche(H, hole); props(H); parodos(H); weeds(H)
    z = np.load(OUT / 'statue.npz'); v = z['v']; H.add('statue', np.stack([*UW(v[:, 0], v[:, 1] + 1.155), v[:, 2]], 1), z['f'])
    for a, b in z['strings']: rod(H, 'steel', (*UW(a[0], a[1] + 1.155), a[2]), (*UW(b[0], b[1] + 1.155), b[2]), .0011, 6)
    return H


# ---------- 放进 Blender：料子和网格 ----------
class Nodes:
    """把节点写成算式：数和颜色都能直接加减乘"""
    def __init__(s, bpy, K, name): s.K = K; s.mat, s.nt, s.b, s.out = K._nodes(name); s.L = s.nt.links.new
    def n(s, t, **p):
        q = s.nt.nodes.new(t)
        for k, v in p.items(): setattr(q, k, v)
        return q
    def put(s, sock, v):
        if hasattr(v, 'is_output'): s.L(v, sock)
        elif isinstance(v, str): sock.default_value = (*s.K.lin(v), 1)
        else: sock.default_value = v
    def m(s, op, a, b=0., c=None, clamp=False):
        q = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); s.put(q.inputs[0], a); s.put(q.inputs[1], b); c is None or s.put(q.inputs[2], c); return q.outputs[0]
    def ramp(s, x, a, b, lo=0., hi=1.): q = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [s.put(i, v) for i, v in zip(q.inputs, (x, a, b, lo, hi))]; return q.outputs[0]
    def mix(s, a, b, t, how='MIX'): q = s.n('ShaderNodeMix', data_type='RGBA', blend_type=how); s.put(q.inputs[0], t); s.put(q.inputs[6], a); s.put(q.inputs[7], b); return q.outputs[2]
    def scale(s, col, k): q = s.n('ShaderNodeVectorMath', operation='SCALE'); s.put(q.inputs[0], col if hasattr(col, 'is_output') else s.K.lin(col)); s.put(q.inputs['Scale'], k); return q.outputs[0]
    def at(s, vec, k=(1, 1, 1), o=(0, 0, 0)): q = s.n('ShaderNodeMapping'); s.L(vec, q.inputs[0]); q.inputs['Scale'].default_value = k; q.inputs['Location'].default_value = o; return q.outputs[0]
    def noise(s, vec, f, d=4, r=.55, dist=0.): q = s.n('ShaderNodeTexNoise'); s.L(vec, q.inputs['Vector']); q.inputs['Scale'].default_value = f; q.inputs['Detail'].default_value = d; q.inputs['Roughness'].default_value = r; q.inputs['Distortion'].default_value = dist; return q.outputs[0]
    def cells(s, vec, f, kind='F1'): q = s.n('ShaderNodeTexVoronoi', feature=kind); s.L(vec, q.inputs['Vector']); q.inputs['Scale'].default_value = f; return q.outputs['Distance']
    def bump(s, h, k=1., n=None): q = s.n('ShaderNodeBump'); q.inputs['Strength'].default_value = k; q.inputs['Distance'].default_value = 1.; n and s.L(n, q.inputs['Normal']); s.L(h, q.inputs['Height']); s.L(q.outputs[0], s.b.inputs['Normal'])
    def ao(s, d): q = s.n('ShaderNodeAmbientOcclusion', samples=6); q.inputs['Distance'].default_value = d; return q.outputs['AO']


def limestone(bpy, K, name, base, dark, warm, vary=.34, pits=1., bump=1., streak=.35, dirt=.65, lichen=.5, moss=1., rough=.86, town=0., size=1., joints=0.):
    """石灰石：大块深浅、锈黄水渍、细颗粒、小孔、往下淌的水痕、缝里的脏、朝天的面上一点地衣和苔。
    town 大于 0 是给城里别的房子、城墙用的（没有逐点的数，用棱上的磨圆代替），值是细节有多显"""
    q = Nodes(bpy, K, name); P = q.n('ShaderNodeTexCoord').outputs['Object']; P = P if size == 1 else q.at(P, (size,) * 3); G = q.n('ShaderNodeNewGeometry'); nz = q.n('ShaderNodeSeparateXYZ'); q.L(G.outputs['Normal'], nz.inputs[0]); up = q.ramp(nz.outputs[2], .35, .85); side = q.m('SUBTRACT', 1., q.ramp(q.m('ABSOLUTE', nz.outputs[2]), .25, .7)); soft = None
    if town: soft = q.n('ShaderNodeBevel', samples=4); soft.inputs[0].default_value = .014; dot = q.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); q.L(soft.outputs[0], dot.inputs[0]); q.L(G.outputs['Normal'], dot.inputs[1]); tone, wear, mo = G.outputs['Random Per Island'], q.ramp(dot.outputs['Value'], .90, .995, 1., 0.), .25
    else: A = q.n('ShaderNodeVertexColor', layer_name='M').outputs[0]; e = q.n('ShaderNodeSeparateColor'); q.L(A, e.inputs[0]); tone, wear, mo = e.outputs
    big, mid, fine, gr = q.noise(P, 1.7, 4), q.noise(q.at(P, o=(3, 7, 1)), 8.5, 6, .66), q.noise(P, 48, 5, .68), q.noise(P, 190, 3, .7)
    col = q.mix(base, dark, q.ramp(big, .40, .74, 0, .62)); col = q.mix(col, warm, q.ramp(q.noise(q.at(P, o=(9, 2, 4)), 3.4, 5, .62, .4), .50, .76, 0, .60))
    k = q.m('ADD', 1., q.m('MULTIPLY', q.m('SUBTRACT', tone, .5), vary)); k = q.m('ADD', k, q.m('MULTIPLY', q.m('SUBTRACT', mid, .5), .80)); k = q.m('ADD', k, q.m('MULTIPLY', q.m('SUBTRACT', fine, .5), .85)); k = q.m('ADD', k, q.m('MULTIPLY', q.m('SUBTRACT', gr, .5), .60)); col = q.scale(col, k)
    if streak: run = q.ramp(q.noise(q.at(P, (17, 17, 1.1)), 1., 4, .6), .50, .72); col = q.mix(col, q.scale(col, .48), q.m('MULTIPLY', q.m('MULTIPLY', run, side), streak * 1.6, clamp=True))
    col = q.mix(col, q.mix(base, '#f3ecdb', .45), q.m('MULTIPLY', wear, .42)); ao = q.ao(.045); d = q.m('MULTIPLY', q.ramp(ao, .25, .88, 1., 0.), dirt, clamp=True); col = q.mix(col, '#574b3d', d)
    hole = q.m('MULTIPLY', q.ramp(q.m('ADD', q.cells(q.at(P, (1, 1, 1.5)), 74), q.m('MULTIPLY', q.m('SUBTRACT', fine, .5), .30)), .08, .19, 1., 0.), q.ramp(q.noise(P, 6.5, 4, .6), .44, .62)); col = q.mix(col, '#5c5040', q.m('MULTIPLY', hole, .60 * pits, clamp=True))
    if lichen: spot = q.m('MULTIPLY', q.ramp(q.m('ADD', q.cells(P, 21), q.m('MULTIPLY', q.m('SUBTRACT', fine, .5), .9)), .14, .24, 1., 0.), q.ramp(q.noise(q.at(P, o=(5, 5, 8)), 2.6, 4, .6), .50, .64)); col = q.mix(col, q.mix('#6f6b61', '#a39a7c', q.ramp(mid, .4, .6)), q.m('MULTIPLY', q.m('MULTIPLY', spot, up), lichen, clamp=True))
    if moss: g = q.m('MULTIPLY', q.m('MULTIPLY', mo, moss), q.ramp(q.m('ADD', q.noise(q.at(P, o=(1, 8, 3)), 7.5, 5, .65), q.m('MULTIPLY', d, .30)), .47, .66), clamp=True); col = q.mix(col, q.mix('#4c5a2b', '#7d8440', q.ramp(fine, .35, .65)), q.m('MULTIPLY', g, .85))
    if joints:                                                                               # 大块的墙面上看得出石块的拼缝
        c = q.n('ShaderNodeVectorMath', operation='CROSS_PRODUCT'); c.inputs[0].default_value = (0, 0, 1); q.L(G.outputs['Normal'], c.inputs[1]); u = q.n('ShaderNodeVectorMath', operation='NORMALIZE'); q.L(c.outputs[0], u.inputs[0]); dd = q.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); q.L(u.outputs[0], dd.inputs[0]); q.L(P, dd.inputs[1]); xyz = q.n('ShaderNodeSeparateXYZ'); q.L(P, xyz.inputs[0]); wall_ = q.n('ShaderNodeCombineXYZ'); q.L(dd.outputs['Value'], wall_.inputs[0]); q.L(xyz.outputs[2], wall_.inputs[1]); br = q.n('ShaderNodeTexBrick', offset=.5); q.L(wall_.outputs[0], br.inputs['Vector']); br.inputs['Scale'].default_value = 1.; br.inputs['Brick Width'].default_value = .30; br.inputs['Row Height'].default_value = .135; br.inputs['Mortar Size'].default_value = .0045; br.inputs['Mortar Smooth'].default_value = .3; br.inputs['Color1'].default_value = (.86, .86, .86, 1); br.inputs['Color2'].default_value = (1.10, 1.10, 1.10, 1); gap = q.m('MULTIPLY', br.outputs['Fac'], side); blk = q.n('ShaderNodeSeparateColor'); q.L(br.outputs['Color'], blk.inputs[0]); col = q.mix(col, q.scale(col, blk.outputs[0]), q.m('MULTIPLY', side, joints * .6)); col = q.mix(col, q.scale(col, .42), q.m('MULTIPLY', gap, joints))
    if town: col = q.mix(base, q.scale(col, 1.10), town)
    q.put(q.b.inputs['Base Color'], col); q.b.inputs['Roughness'].default_value = rough; q.b.inputs['Specular IOR Level'].default_value = .22
    h = q.m('ADD', q.m('MULTIPLY', mid, .0060 * bump), q.m('MULTIPLY', fine, .0046 * bump)); h = q.m('ADD', h, q.m('MULTIPLY', gr, .0012 * bump)); h = q.m('SUBTRACT', h, q.m('MULTIPLY', hole, .0050 * pits)); h = q.m('SUBTRACT', h, q.m('MULTIPLY', gap, .008 * joints)) if joints else h; q.bump(h, min(1., town * 1.2) if town else 1., soft and soft.outputs[0]); return q.mat


FILL = 6.2
FLOOR_GAIN = (1.20, 1.265, 1.07)                                                                    # 台面颜色乘多少：让停下那一刻的中间色和网页开场的石头对上，见 说明
def materials(bpy, K):
    M = {}; L = lambda n, *a, **k: M.__setitem__(n, limestone(bpy, K, '剧场' + n, *a, **k))
    L('lime', '#b5ae9a', '#8c8573', '#a2926f', vary=.40); L('lime2', '#a29b88', '#787162', '#8b7a59', vary=.40, moss=1.); L('lime3', '#b9b19d', '#938b77', '#a39371', lichen=.2); L('marble', '#dbd4c3', '#bcb29c', '#c4ab83', vary=.18, lichen=.25, pits=.5, bump=.6, streak=.5); L('niche', '#a3967e', '#7a705e', '#8f7753', vary=.30, streak=.6, lichen=.2); L('pink', '#bfab9c', '#a28b7c', '#b0957c', vary=.36, lichen=.3); L('pink2', '#b3988a', '#937769', '#a5846e', vary=.40, lichen=.3); L('core', '#7a7365', '#625c50', '#6e6554', vary=0, lichen=0, streak=0)
    q = Nodes(bpy, K, '剧场石像'); P = q.n('ShaderNodeTexCoord').outputs['Object']; mid, fine = q.noise(P, 7, 5, .6), q.noise(P, 90, 3); ao, ao2 = q.ao(.035), q.ao(.16); col = q.mix('#e6e0d2', '#c3b59b', q.ramp(q.noise(P, 3.2, 5, .6), .45, .75, 0, .6)); run = q.ramp(q.noise(q.at(P, (30, 30, 2.4)), 1., 4, .6), .54, .74); col = q.mix(col, '#a89a83', q.m('MULTIPLY', run, .50)); col = q.scale(col, q.m('ADD', .82, q.m('MULTIPLY', mid, .36))); col = q.mix(col, '#5b4d3d', q.ramp(ao, .35, .95, .80, 0.)); col = q.mix(col, '#75664f', q.ramp(ao2, .20, .75, .45, 0.)); q.put(q.b.inputs['Base Color'], col); q.b.inputs['Roughness'].default_value = .55; q.b.inputs['Specular IOR Level'].default_value = .35; q.bump(q.m('ADD', q.m('MULTIPLY', fine, .0008), q.m('MULTIPLY', mid, .0022))); M['statue'] = q.mat
    q = Nodes(bpy, K, '剧场台面'); P = q.n('ShaderNodeTexCoord').outputs['Object']; uv = q.at(P, (1 / 1.46, 1 / 1.46, 0), (.5, .5, 0))
    def pic(f, data): t = q.n('ShaderNodeTexImage', interpolation='Cubic', extension='EXTEND'); t.image = bpy.data.images.load(str(OUT / f)); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; q.L(uv, t.inputs[0]); return t.outputs[0]
    g = q.n('ShaderNodeVectorMath', operation='MULTIPLY'); q.L(pic('floor_colour.png', False), g.inputs[0]); g.inputs[1].default_value = FLOOR_GAIN; ao = q.ao(.03); q.put(q.b.inputs['Base Color'], q.mix(g.outputs[0], q.scale(g.outputs[0], .45), q.ramp(ao, .45, .95, .30, 0.))); q.b.inputs['Roughness'].default_value = .78; q.b.inputs['Specular IOR Level'].default_value = .25; q.bump(q.m('MULTIPLY', pic('floor_bump.png', True), .025), .8); M['floor'] = q.mat
    q = Nodes(bpy, K, '剧场泥'); P = q.n('ShaderNodeTexCoord').outputs['Object']; a, b = q.noise(P, 6, 5, .65), q.noise(P, 60, 4, .7); q.put(q.b.inputs['Base Color'], q.scale(q.mix('#3d3527', '#56632c', q.ramp(a, .42, .60)), q.m('ADD', .5, b))); q.b.inputs['Roughness'].default_value = .9; q.bump(q.m('ADD', q.m('MULTIPLY', b, .012), q.m('MULTIPLY', a, .01))); M['soil'] = q.mat
    q = Nodes(bpy, K, '剧场草'); A = q.n('ShaderNodeVertexColor', layer_name='M').outputs[0]; e = q.n('ShaderNodeSeparateColor'); q.L(A, e.inputs[0]); q.put(q.b.inputs['Base Color'], q.mix('#4b5f2a', '#a3a45a', q.ramp(e.outputs[0], .1, 1.))); q.b.inputs['Roughness'].default_value = .8; M['blade'] = q.mat
    q = Nodes(bpy, K, '剧场布'); P = q.n('ShaderNodeTexCoord').outputs['Object']; A = q.n('ShaderNodeVertexColor', layer_name='M').outputs[0]; e = q.n('ShaderNodeSeparateColor'); q.L(A, e.inputs[0]); a, b = q.noise(P, 5, 5, .65), q.noise(P, 130, 2); col = q.mix('#e2dbcb', '#b9ad96', q.ramp(a, .42, .72, 0, .8)); col = q.mix(col, '#574b3d', q.m('MULTIPLY', e.outputs[2], .28)); col = q.scale(col, q.m('ADD', .78, q.m('MULTIPLY', b, .44))); q.put(q.b.inputs['Base Color'], col); q.b.inputs['Roughness'].default_value = .95; q.b.inputs['Specular IOR Level'].default_value = .1; q.bump(q.m('MULTIPLY', b, .002)); t = q.n('ShaderNodeBsdfTranslucent'); q.L(col, t.inputs[0]); x = q.n('ShaderNodeMixShader'); x.inputs[0].default_value = .28; q.L(q.b.outputs[0], x.inputs[1]); q.L(t.outputs[0], x.inputs[2]); q.L(x.outputs[0], q.out.inputs[0]); M['cloth'] = q.mat
    M['steel'] = K.paint('剧场铁', '#4b463f', rough=.6, vary=.2, grain=30); M['plank'] = K.wood('剧场木板', '#ab9a7e', '#7a674f', rough=.8, ring=20); return M


def fill(bpy, K, place):
    """西北那道大城墙晒亮了，反一点暖光进来：台面上从左往右慢慢暗下去，刻的槽也有了明暗。太阳和天光还是近景那一套"""
    from mathutils import Vector
    l = bpy.data.lights.new('墙上反的光', 'AREA'); l.shape = 'DISK'; l.size = 1.9; l.energy = FILL; l.color = (1., .87, .70); o = bpy.data.objects.new('墙上反的光', l); at = Vector((-2.1, .75, 1.9)); o.location = Vector(place) + at; o.rotation_euler = at.to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False; K.link(o)


def build(bpy, K, place, index, hole=HOLE):
    H = geometry(hole); M = materials(bpy, K); fill(bpy, K, place)
    for k, (v, f, a, _) in H.d.items():
        v, a, me = np.concatenate(v), np.concatenate(a), bpy.data.meshes.new('剧场' + k); f = np.concatenate(f); n = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, n, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
        if k in ('steel', 'plank', 'core', 'marble'): me.set_sharp_from_angle(angle=rad(50))
        c = me.color_attributes.new('M', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.concatenate([a, np.ones((len(a), 1), np.float32)], 1).ravel()); me.materials.append(M[k]); o = bpy.data.objects.new('剧场' + k, me); o.location = place; o.pass_index = index; K.link(o)


if __name__ == '__main__':
    import time; t = time.time(); H = geometry(); print(round(time.time() - t, 1), '秒', {k: sum(map(len, q[1])) for k, q in H.d.items()})

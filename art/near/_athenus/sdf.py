"""雕石像用的小工具：在一块三维格子里堆形体（正负距离场），圆的地方互相融开，再取出表面。只用 numpy、scipy。
坐标：x 观众的右，y 往里，z 往上，单位是地图单位。"""
import numpy as np

V3 = lambda *p: np.array(p, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) or 1)


def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def spline(P, n=6):
    """折线磨圆：过每一点"""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack([*out, P[-1:]])


class Noise:
    """平滑的三维随机场，约 -1～1，可以叠几层"""
    def __init__(s, seed, n=32): s.g = np.random.default_rng(seed).uniform(-1, 1, (n, n, n)).astype(np.float32); s.n = n
    def one(s, x, y, z):
        q = [np.mod(a, s.n) for a in (x, y, z)]; i = [np.floor(a).astype(np.int32) % s.n for a in q]; f = [a - np.floor(a) for a in q]; f = [a * a * a * (a * (a * 6 - 15) + 10) for a in f]; j = [(a + 1) % s.n for a in i]; g = s.g; L = lambda a, b, t: a + (b - a) * t
        return L(L(L(g[i[0], i[1], i[2]], g[j[0], i[1], i[2]], f[0]), L(g[i[0], j[1], i[2]], g[j[0], j[1], i[2]], f[0]), f[1]), L(L(g[i[0], i[1], j[2]], g[j[0], i[1], j[2]], f[0]), L(g[i[0], j[1], j[2]], g[j[0], j[1], j[2]], f[0]), f[1]), f[2])
    def __call__(s, x, y, z, f=1, o=3, gain=.5): return sum(s.one(x * f * 2 ** i + 7.3 * i, y * f * 2 ** i + 3.1 * i, z * f * 2 ** i + 5.7 * i) * gain ** i for i in range(o)) / sum(gain ** i for i in range(o)) * 1.5


class Vol:
    def __init__(s, lo, hi, h, like=None):
        s.lo, s.h = np.asarray(lo, float), h; s.n = tuple(np.ceil((np.asarray(hi) - lo) / h).astype(int) + 1); s.d = np.full(s.n, 9., np.float32)
    def new(s): q = object.__new__(Vol); q.lo, q.h, q.n = s.lo, s.h, s.n; q.d = np.full(s.n, 9., np.float32); return q
    def box(s, lo, hi):
        """这一块格子：切片和三个方向的坐标"""
        a = np.clip(np.floor((np.asarray(lo) - s.lo) / s.h).astype(int), 0, s.n); b = np.clip(np.ceil((np.asarray(hi) - s.lo) / s.h).astype(int) + 1, 0, s.n)
        if (b <= a).any(): return None
        sl = tuple(slice(i, j) for i, j in zip(a, b)); x, y, z = (np.float32(s.lo[i] + np.arange(a[i], b[i]) * s.h) for i in range(3)); return sl, x[:, None, None], y[None, :, None], z[None, None, :]
    def put(s, lo, hi, f, k=0., cut=False):
        q = s.box(lo, hi)
        if q is None: return
        sl, x, y, z = q; e = f(x, y, z).astype(np.float32); s.d[sl] = -smin(-s.d[sl], e, k) if cut else smin(s.d[sl], e, k)
    def bone(s, p, q, r0, r1=None, k=.01, cut=False, flat=None):
        """一段骨头：两头粗细可以不一样。flat=(方向, 倍数) 沿那个方向压扁"""
        p, q = np.asarray(p, float), np.asarray(q, float); r1 = r0 if r1 is None else r1; m = max(r0, r1) + k + 3 * s.h; w = q - p; L2 = float(w @ w) or 1e-9
        def f(x, y, z):
            a, b, c = x - p[0], y - p[1], z - p[2]; t = np.clip((a * w[0] + b * w[1] + c * w[2]) / L2, 0, 1); a, b, c = a - t * w[0], b - t * w[1], c - t * w[2]
            if flat is not None:
                n, e = flat; g = (a * n[0] + b * n[1] + c * n[2]) * (1 / e - 1); a, b, c = a + g * n[0], b + g * n[1], c + g * n[2]
                return (np.sqrt(a * a + b * b + c * c) - (r0 + (r1 - r0) * t)) * e
            return np.sqrt(a * a + b * b + c * c) - (r0 + (r1 - r0) * t)
        s.put(np.minimum(p, q) - m, np.maximum(p, q) + m, f, k, cut)
    def curve(s, P, R, k=.01, n=6, cut=False, inner=None):
        """一条弯的管子：过 P 的几点，R 是每点的粗细。自己先接成一条，再和别的融开，接头处不鼓包"""
        Q = spline(P, n); R = np.interp(np.linspace(0, len(P) - 1, len(Q)), range(len(P)), np.broadcast_to(R, len(P))); m = R.max() + k + 3 * s.h; box = s.box(Q.min(0) - m, Q.max(0) + m)
        if box is None: return
        sl, x, y, z = box; T = np.full(s.d[sl].shape, 9., np.float32); lo = [sl[i].start for i in range(3)]
        for p, q, r0, r1 in zip(Q[:-1], Q[1:], R[:-1], R[1:]):
            r = max(r0, r1) + k + 3 * s.h; g = s.box(np.minimum(p, q) - r, np.maximum(p, q) + r)
            if g is None: continue
            w = q - p; L2 = float(w @ w) or 1e-9; a, b, c = g[1] - p[0], g[2] - p[1], g[3] - p[2]; t = np.clip((a * w[0] + b * w[1] + c * w[2]) / L2, 0, 1); t = t if True else t; e = np.sqrt((a - t * w[0]) ** 2 + (b - t * w[1]) ** 2 + (c - t * w[2]) ** 2) - (r0 + (r1 - r0) * t); l = tuple(slice(i.start - o, i.stop - o) for i, o in zip(g[0], lo)); T[l] = np.minimum(T[l], e)
        s.d[sl] = -smin(-s.d[sl], T, k) if cut else smin(s.d[sl], T, k)
    def ell(s, c, r, k=.01, axes=None, cut=False):
        c, r = np.asarray(c, float), np.asarray(r, float); A = np.eye(3) if axes is None else np.array([unit(a) for a in axes]); m = max(r) + k + 3 * s.h
        def f(x, y, z):
            p = (x - c[0], y - c[1], z - c[2]); q = [p[0] * A[i, 0] + p[1] * A[i, 1] + p[2] * A[i, 2] for i in range(3)]; k0 = np.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3))); k1 = np.sqrt(sum((q[i] / r[i] ** 2) ** 2 for i in range(3))); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
        s.put(c - m, c + m, f, k, cut)
    def add(s, o, k): s.d = smin(s.d, o.d, k)
    def grid(s): return s.box(s.lo, s.lo + (np.array(s.n) - 1) * s.h)[1:]


def surface(d, lo, h):
    """距离场的零面 → 点和四边面（surface nets：每个跨过零面的格子里放一个点）"""
    n = np.array(d.shape); s = d < 0; c = np.zeros(n - 1, np.uint8)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1): c += s[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k]
    act = np.argwhere((c > 0) & (c < 8)); idx = np.full(n - 1, -1, np.int32); idx[tuple(act.T)] = np.arange(len(act)); S = np.zeros((len(act), 3), np.float64); W = np.zeros(len(act)); C = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    val = {q: d[tuple((act + q).T)] for q in C}
    for q in C:
        for a in range(3):
            if q[a]: continue
            p = list(q); p[a] = 1; p = tuple(p); u, v = val[q], val[p]; hit = (u < 0) != (v < 0); t = np.where(hit, u / np.where(hit, u - v, 1), 0); e = np.array(q, float)[None].repeat(len(act), 0); e[:, a] += t; S += e * hit[:, None]; W += hit
    v = lo + (act + S / W[:, None]) * h; F = []
    for a in range(3):
        b, e = (a + 1) % 3, (a + 2) % 3; A = [slice(None)] * 3; B = [slice(None)] * 3; A[a], B[a] = slice(0, -1), slice(1, None); u, w = s[tuple(A)], s[tuple(B)]; g = np.argwhere(u != w); g = g[(g[:, b] > 0) & (g[:, e] > 0) & (g[:, b] < n[b] - 1) & (g[:, e] < n[e] - 1)]; o = np.zeros((4, 3), int); o[1, b] = o[2, b] = -1; o[2, e] = o[3, e] = -1; q = np.stack([idx[tuple((g + i).T)] for i in o], 1); inside = u[tuple(g.T)]; F.append(np.where(inside[:, None], q, q[:, ::-1]))
    return v.astype(np.float32), np.vstack(F).astype(np.int32)


def look(d, lo, h, az, el, w=700, hh=900, span=1.5, mid=(0, 0, 1.1), suns=(((-.5, -.6, .75), 1.0),), ao=True):
    """不开 Blender 先看一眼：从方位 az（0 是正面，正数从观众右边看）、俯角 el 看过去，灰石膏的样子"""
    from scipy.ndimage import map_coordinates
    a, e = np.radians(az), np.radians(el); F = V3(-np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)); R = V3(np.cos(a), np.sin(a), 0); U = np.cross(R, F); u, v = np.meshgrid((np.arange(w) / w - .5) * span, (.5 - np.arange(hh) / hh) * span * hh / w); P = np.asarray(mid) + u[..., None] * R + v[..., None] * U - F * 1.6
    at = lambda q, o=1: map_coordinates(d, np.moveaxis((q - lo) / h, -1, 0), order=o, mode='nearest'); t = np.zeros((hh, w)); hit = np.zeros((hh, w), bool)
    for _ in range(110):
        e_ = np.clip(at(P + F * t[..., None]), -.02, .08); hit = np.abs(e_) < h * .3; t = t + np.where(hit, 0, e_ * .7)
    q = P + F * t[..., None]; hit &= t < 3.1; E = h * .8; N = np.stack([at(q + E * V3(*i)) - at(q - E * V3(*i)) for i in np.eye(3)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; C = .16 + .20 * np.clip(N[..., 2] * .5 + .5, 0, 1)
    if ao: C *= np.clip(sum(np.clip(at(q + N * r) / r, 0, 1) for r in (.012, .03, .07)) / 3, 0, 1) ** .8
    for D, p in suns:
        D = unit(D); sh = np.ones((hh, w)); 
        for r in np.linspace(.012, .5, 34): sh = np.minimum(sh, np.clip(at(q + N * .006 + D * r) / (.05 * r + .002), 0, 1))
        C = C + .62 * p * np.clip(N @ D, 0, 1) * sh
    return (np.where(hit, np.clip(C, 0, 1) ** .8, .08) * 255).astype(np.uint8)

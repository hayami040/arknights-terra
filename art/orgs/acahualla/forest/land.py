"""地形：石头用三维场算（峡谷、石柱），再抽成网格；地面是一张按远近疏密不同的高低图；树、灌木、瀑布口的位置也在这里定。
用法：art/r.sh …/land.py       写 out/orgs/acahualla/forest/land.npz"""
import pathlib, sys, time, numpy as np
H0 = pathlib.Path(__file__).resolve(); sys.path.insert(0, str(H0.parent)); from world import *
from skimage.measure import marching_cubes
from scipy.ndimage import label
OUT = H0.parents[4] / 'out/orgs/acahualla/forest'; t0 = time.time(); D = {}
def say(*a): print(f'{time.time() - t0:5.0f}s', *a, flush=True)

def rocky(x, y, z):
    """崖面往里往外多少米：竖着的石棱、一层层的台、碎一点的起伏"""
    col = fb(x / 7.5, y / 7.5, 70, 3) + .12 * vn3(x / 4, y / 4, z / 30, 73); led = vn3(x / 40, y / 40, z / 9., 76); big = vn3(x / 30, y / 30, z / 60, 79); fine = vn3(x / 3.2, y / 3.2, z / 7., 82)
    return 9 * (np.abs(col - .53) * 2.6 - .3) + 5.5 * (led - .5) + 13 * (big - .5) + 2.2 * (fine - .5)
def mesh(lo, hi, q, field, name):
    nx, ny, nz = (int((b - a) / q) + 1 for a, b in zip(lo, hi)); x, y = np.meshgrid(lo[0] + q * np.arange(nx), lo[1] + q * np.arange(ny), indexing='ij'); base = field(x, y); V = np.empty((nx, ny, nz), np.float32)
    for k in range(nz): V[..., k] = base(lo[2] + q * k)
    lab, k = label(V < 0)
    if k > 1: big = np.bincount(lab.ravel())[1:].argmax() + 1; V[(lab > 0) & (lab != big)] = .6
    v, f, _, _ = marching_cubes(V, 0, spacing=(q,) * 3); v += np.array(lo); say(name, V.shape, len(f), '面'); return v.astype(np.float32), f.astype(np.int32)
P, Fc, n = [], [], 0
def put(v, f):
    global n; P.append(v); Fc.append(f + n); n += len(v)
# 峡谷：地面以下、峡谷以外是石头
def walls(x, y):
    w, g = water(x, y), gorge(x, y); top = np.where(w < 0, -1.2 - .10 * np.minimum(-w, 30), land(x, y, w) - .15)
    lip = np.where(w < 0, 1., 0.)
    def at_(z):
        r = rocky(x, y, z); drop = np.clip(-z / 120, 0, 1); r = r * (.25 + .75 * st(0, 12, top - z)) - 16 * drop ** 1.6 - (1 - lip) * 0
        return np.maximum(z - top, -np.maximum(g - 1.5 + r, FLOOR + 10 * vn(x / 20, y / 20, 88) - z) * .8)
    return at_
put(*mesh((-125, 96, -128), (150, 432, 16), 1.0, walls, '峡谷'))
def one(i):
    tx, ty, r, h = TOWER[i]; q = max(.8, ty / 620 * 1.05)
    def tower(x, y):
        d0 = np.hypot((x - tx) * (.86 + .3 * vn(i, 3, 90)), y - ty); top = h * (.80 + .34 * fb((x - tx) / r * 1.1 + i * 7, (y - ty) / r * 1.1, 91, 3)) - 6 * st(.55 * r, 1.0 * r, d0); k = r / 26
        def at_(z):
            u = z / h; R = r * (1.0 + .34 * (1 - np.clip(u, 0, 1)) ** 2.2 + .10 * np.sin(u * 7 + i)) + k * 1.05 * rocky(x + i * 91, y + i * 37, z / max(k, .7)); return np.maximum((d0 - R) * .8, z - top)
        return at_
    m = r * 2.1; return mesh((tx - m, ty - m, -4), (tx + m, ty + m, h * 1.12 + 4), q, tower, f'石柱{i}')
def horn(i):
    hx, hy, h, s = HORN[i]; q = h / 84; t = 1 - (1 - np.linspace(0, 1, 110)) ** 1.25; cx = hx + s * h * (.96 * t ** 1.9 - .44); cz = h * (.02 + .98 * t ** .80); R = h * (.47 * (1 - t) ** 1.30 * (1 - .16 * np.sin(np.pi * t)) + .004); k = h / 150
    def f(x, y):
        def at_(z):
            r = np.full(x.shape, 1e9, np.float32)
            for a, b, c in zip(cx, cz, R): r = np.minimum(r, np.sqrt((x - a) ** 2 + ((y - hy) * .9) ** 2 + ((z - b) * .92) ** 2) - c)
            return (r + k * .95 * (rocky(x / k + 300 * i, y / k, z / k) - 1) * (1 - .92 * st(.55 * h, .92 * h, z))) * .8
        return at_
    return mesh((hx - h * 1.25, hy - h * .62, -6), (hx + h * 1.25, hy + h * .62, h * 1.10), q, f, f'石峰{i}')
from multiprocessing import get_context
with get_context('fork').Pool(8) as pool: [put(*q) for q in pool.map(one, range(len(TOWER)), 1)]
with get_context('fork').Pool(4) as pool: [put(*q) for q in pool.map(horn, range(len(HORN)), 1)]
D['rock_v'], D['rock_f'] = np.concatenate(P), np.concatenate(Fc)

# 地面：屏幕上大致等疏密的一张网，近处一格 1.2 米
rows = [96.]
while rows[-1] < 9000: rows.append(rows[-1] + max(1.2, rows[-1] ** 2 / (F * CAM) * 1.45))
rows = np.array(rows); cols = np.linspace(-.80, .80, 960); y = np.repeat(rows[:, None], 960, 1); x = cols[None] * y; w, g = water(x, y), gorge(x, y); z = land(x, y, w); say('地面', z.shape)
bad = g < 5; z = np.where((g < 34) & (y < 432) & (np.abs(x - 12) < 130), z - .5, z); R, C = z.shape; I = np.arange(R * C).reshape(R, C); q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); q = q[~bad.reshape(-1)[q].any(1)]
D['ground_v'] = np.stack([x, y, z], -1).reshape(-1, 3).astype(np.float32); D['ground_q'] = q.astype(np.int32); D['ground_w'] = w.reshape(-1).astype(np.float32); D['ground_g'] = g.reshape(-1).astype(np.float32); D['ground_c'] = clear(x, y).reshape(-1).astype(np.float32)
# 水面：同一张网，带离岸多远；峡谷口外面切掉
keep = (w < 6) & (g > -5.); qw = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); D['water_q'] = qw[keep.reshape(-1)[qw].all(1)].astype(np.int32)
# 瀑布口：峡谷边上有水的地方
a, b = np.meshgrid(np.arange(-120, 140, .5), np.arange(96, 430, .5), indexing='ij'); ga, wa = gorge(a, b), water(a, b); from skimage.measure import find_contours
L = max(find_contours(ga, .5), key=len) * .5 + (-120, 96); wl = water(L[:, 0], L[:, 1]); wet = wl < -.6; V, U, Q, NX, m0 = [], [], [], [], 0
from scipy.ndimage import uniform_filter1d
S = uniform_filter1d(L, 25, axis=0, mode='nearest'); e = 1.; nx, ny = -(gorge(S[:, 0] + e, S[:, 1]) - gorge(S[:, 0] - e, S[:, 1])), -(gorge(S[:, 0], S[:, 1] + e) - gorge(S[:, 0], S[:, 1] - e)); nn = np.stack([nx, ny], 1); nn = uniform_filter1d(nn, 41, axis=0, mode='nearest'); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S, axis=0).T))]); edge = np.flatnonzero(np.diff(np.concatenate([[0], wet.astype(int), [0]]))).reshape(-1, 2)
for lo, hi in edge:
    if arc[hi - 1] - arc[lo] < 3: continue
    p, k, s_ = S[lo:hi], nn[lo:hi], arc[lo:hi]; wide = s_[-1] - s_[0]; drop = np.concatenate([[-1.0, -.3], np.linspace(0, 1, 70) ** 1.35 * 124]); say('一道瀑布', round(wide), '米，在', p.mean(0).round())
    for l in range(4):
        v = np.maximum(drop, 0)[:, None]; n1 = fb(s_[None] / 6.5 + l * 31, v / 55, 120 + l, 3); push = (1.0 + .85 * l) * st(0, 6, v) + (1.3 + .5 * l) * np.sqrt(v) * (.45 + 1.1 * n1) + 2.2 * (fb(s_[None] / 3.1, v / 16, 125 + l, 2) - .5) * st(0, 25, v); back = np.where(drop < 0, drop * 4, 0)[:, None]
        X = p[None, :, 0] + k[None, :, 0] * (push + back); Y = p[None, :, 1] + k[None, :, 1] * (push + back); Z = np.where(drop < 0, .12, .10 - np.maximum(drop, 0))[:, None] + 0 * X - .02 * l; r, c = X.shape; side = np.minimum(s_ - s_[0], s_[-1] - s_)[None] + 0 * X; I = np.arange(r * c).reshape(r, c) + m0; NX.append(I[np.minimum(np.arange(r) + 8, r - 1)].reshape(-1))
        V.append(np.stack([X, Y, Z], -1).reshape(-1, 3)); U.append(np.stack([s_[None] + 0 * X + 200 * l, np.maximum(drop, 0)[:, None] + 0 * X, side, l + 0 * X], -1).reshape(-1, 4)); Q.append(np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)); m0 += r * c
D['fall_next'] = np.concatenate(NX).astype(np.int32); D['fall_v'], D['fall_u'], D['fall_q'] = np.concatenate(V).astype(np.float32), np.concatenate(U).astype(np.float32), np.concatenate(Q).astype(np.int32)

# 树：从镜头近处往远处撒，格子加抖动；离水、空地、崖边、石柱留出来
rng = np.random.default_rng(5); T = []
def scatter(d0, d1, step, seed):
    r = np.random.default_rng(seed); y = np.arange(d0, d1, step); A = []
    for v in y: x = np.arange(-.76 * v - 20, .76 * v + 20, step); A.append(np.stack([x + r.uniform(-.48, .48, len(x)) * step, np.full(len(x), v) + r.uniform(-.48, .48, len(x)) * step], 1))
    A = np.concatenate(A); return A[:, 0], A[:, 1], r
for d0, d1, step, seed, size in ((105, 420, 5.3, 1, .84), (420, 900, 6.0, 2, .88), (900, 2000, 7.6, 3, 1.0), (2000, 5200, 13, 4, 1.45)):
    x, y, r = scatter(d0, d1, step, seed); w, g, c = water(x, y), gorge(x, y), clear(x, y); ok = (w > 4.5 * size) & (g > 4.5) & (c > 2)
    for tx, ty, R, h in TOWER: ok &= np.hypot(x - tx, y - ty) > R * 1.12
    x, y, w = x[ok], y[ok], w[ok]; z = land(x, y); big = fb(x / 55, y / 55, 95, 3); s = size * (.62 + .75 * r.random(len(x)) ** 1.5) * (.72 + .55 * big) * (.70 + .30 * st(4, 22, w)); em = r.random(len(x)) < .045; s = np.where(em, s * 1.45, s); T.append(np.stack([x, y, z - .3, s, r.uniform(0, 6.283, len(x)), r.random(len(x))], 1))
# 石柱顶、崖沿、岩台上的树：挑石头网格里朝上的面
v, f = D['rock_v'], D['rock_f']; a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1) / 2; N /= A[:, None] * 2 + 1e-9; M = (a + b + c) / 3; say('朝向', N[:, 2].mean())
up = (N[:, 2] > .62) & (M[:, 2] > -100) & ~((M[:, 1] > 2300) & (M[:, 2] > 215)); wm = water(M[:, 0], M[:, 1]); near = M[:, 1] < 432; top = up & (wm > 1.5)
def pick(mask, dens, seed): r = np.random.default_rng(seed); p = A * dens * mask; k = r.random(len(p)) < p; return M[k], r
Q, r = pick(top & ~(near & (np.abs(M[:, 0] - 12) < 137) & (M[:, 2] > 0) & (gorge(M[:, 0], M[:, 1]) > 4.5)), .042, 11); k = np.clip(Q[:, 1] / 620, .8, 1.4); T.append(np.stack([Q[:, 0], Q[:, 1], Q[:, 2] - .3, (.42 + .40 * r.random(len(Q))) * k, r.uniform(0, 6.283, len(Q)), r.random(len(Q))], 1)); say('石头上的树', len(Q))
for d0, d1, step, seed in ((105, 420, 3.6, 31), (420, 900, 4.6, 32), (900, 1500, 7.5, 33)):
    x, y, r = scatter(d0, d1, step, seed); w, g, c = water(x, y), gorge(x, y), clear(x, y); e = np.minimum(np.minimum(w - 2.2, g - 1.5), c - .5); ok = (e > 0) & (e < 11) & (r.random(len(x)) < .85)
    for tx, ty, R, h in TOWER: ok &= np.hypot(x - tx, y - ty) > R * .95
    x, y, e = x[ok], y[ok], e[ok]; T.append(np.stack([x, y, land(x, y) - 2.2 * (.2 + .03 * e), (.20 + .030 * e) * (.75 + .6 * r.random(len(x))) * max(1, step / 4.6), r.uniform(0, 6.283, len(x)), r.random(len(x))], 1))
D['trees'] = np.concatenate(T).astype(np.float32)
Q, r = pick((N[:, 2] > .30) & (M[:, 2] > -95) & (wm > .5), .16, 12); D['bushes'] = np.stack([Q[:, 0], Q[:, 1], Q[:, 2] - .1, .5 + .9 * r.random(len(Q)), r.uniform(0, 6.283, len(Q)), r.random(len(Q))], 1).astype(np.float32)
x, y, r = scatter(110, 900, 4.2, 21); w, g, c = water(x, y), gorge(x, y), clear(x, y); ok = (w > .8) & (w < 7) & (c > 0) & (g > 3) & (r.random(len(x)) < .55); D['shore'] = np.stack([x[ok], y[ok], land(x, y)[ok] - .1, .6 + .8 * r.random(ok.sum()), r.uniform(0, 6.283, ok.sum()), r.random(ok.sum())], 1).astype(np.float32)
np.savez(OUT / 'land.npz', **D); say('树', len(D['trees']), '灌木', len(D['bushes']), '岸边', len(D['shore']), '石头面', len(D['rock_f']))

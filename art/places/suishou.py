"""岁首：一座长成巨兽头的山。下巴贴地、闭眼睡着的龙头，用劈开的岩块和红叶林堆成。
做法：先用一块块凸多面体拼出头的大形（距离场），整体扭一点、按岩块错开断面，再一次抽出表面，按坡度和朝向上色、种树。
头的局部坐标：+x 鼻尖方向，+y 它的左边（朝观众），+z 上；最后整体转 205 度，鼻尖朝西南偏西。"""
import bpy, bmesh, math, numpy as np
from mathutils import Vector
RES = .25; LO = np.array([-32.5, -17.5, -4.2]); HI = np.array([23., 17.5, 28.]); TURN = 205
F = np.float32

# ---------- 距离场 ----------
def planes(pts):
    """几个点包成的凸块 → 每个面的 (法线, 距离)"""
    bm = bmesh.new(); [bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm, input=bm.verts); bm.normal_update(); c = sum((Vector(p) for p in pts), Vector()) / len(pts); o = set()
    for f in bm.faces:
        n = f.normal.copy()
        if n.length < .5: continue
        d = n.dot(f.verts[0].co)
        if n.dot(c) > d: n, d = -n, -d
        o.add((round(n.x, 3), round(n.y, 3), round(n.z, 3), round(d, 3)))
    bm.free(); return np.array(sorted(o), F)

class Field:
    def __init__(s, seed=7):
        s.rng = np.random.default_rng(seed); s.ax = [np.arange(a, b, RES, dtype=F) for a, b in zip(LO, HI)]; s.sh = tuple(len(a) for a in s.ax); s.D = np.full(s.sh, 9, F); s.kind = np.zeros(s.sh, np.int8); s.pid = np.zeros(s.sh, np.int16); s.n = 0
        s.P = list(np.meshgrid(*s.ax, indexing='ij', copy=True)); s.W = [s.P[i] + s.noise(9, 20 + i) * .55 + s.noise(3.6, 30 + i) * .10 for i in range(3)]                  # 整体扭一点，直边就不像刀切的
    def noise(s, size, seed):
        """平滑噪声，约 -1 到 1，size 是一个起伏多大"""
        r = np.random.default_rng(seed); M = []; g = []
        for a, lo, hi in zip(s.ax, LO, HI):
            k = int((hi - lo) / size) + 3; g.append(k); u = (a - lo) / size; i = u.astype(int); f = u - i; f = f * f * (3 - 2 * f); m = np.zeros((len(a), k), F); m[np.arange(len(a)), i] = 1 - f; m[np.arange(len(a)), i + 1] += f; M.append(m)
        t = r.uniform(-1, 1, g).astype(F); return np.einsum('xa,yb,zc,abc->xyz', *M, t, optimize=True).astype(F)
    def cut_box(s, lo, hi, m=1.9): return tuple(slice(max(0, int((l - m - a[0]) / RES)), max(0, int((h + m - a[0]) / RES) + 1)) for a, l, h in zip(s.ax, lo, hi))
    def merge(s, b, d, kind, soft=0):
        o = s.D[b]; w = d < o; s.kind[b][w] = kind; s.pid[b][w] = s.n; s.n += 1
        if soft: h = np.clip(.5 + .5 * (o - d) / soft, 0, 1); s.D[b] = o * (1 - h) + d * h - soft * h * (1 - h)
        else: s.D[b] = np.minimum(o, d)
    def poly(s, pts, kind=0, soft=0, cut=False, jit=0):
        p = np.array(pts, float); p = p + s.rng.uniform(-jit, jit, p.shape) if jit else p; b = s.cut_box(p.min(0), p.max(0)); x, y, z = (w[b] for w in s.W); d = np.full(x.shape, -99, F)
        for a, bb, c, e in planes(p): np.maximum(d, a * x + bb * y + c * z - e, out=d)
        if cut: s.D[b] = np.maximum(s.D[b], -d)
        else: s.merge(b, d, kind, soft)
    def cone(s, a, b, ra, rb, kind=1, soft=.5):
        a, b = np.array(a, float), np.array(b, float); r = max(ra, rb); bx = s.cut_box(np.minimum(a, b) - r, np.maximum(a, b) + r); x, y, z = (w[bx] for w in s.W); v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1] + (z - a[2]) * v[2]) / (v @ v), 0, 1).astype(F)
        q = [(c - a[i] - t * v[i]) for i, c in enumerate((x, y, z))]; an = np.arctan2(q[2], q[1]); d = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - (ra + (rb - ra) * t) * (.84 + .30 * np.abs(np.sin(an * 3 + t * 1.6))); s.merge(bx, d.astype(F), kind, soft)
    def split(s, size=(6.4, 3.8, 3.6), amp=.34, tilt=.20, seed=3, crack=.36, keep=True):
        """岩块断面：空间里分成一格格，每一格沿自己的斜面错开一点，格子交界处裂一道缝"""
        idx = np.nonzero(np.abs(s.D) < 1.6); p = np.stack([s.P[i][idx] for i in range(3)], -1); p = p @ np.array([[.93, 0, .36], [.10, .98, 0], [-.36, .1, .93]], F); g = np.array(size, F); q = p / g; c = np.floor(q).astype(int); r = np.random.default_rng(seed); T = r.uniform(size=(32, 32, 32, 7)).astype(F); f1 = np.full(len(q), 99, F); f2 = f1.copy(); off = np.zeros(len(q), F); tone = np.zeros(len(q), F)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    k3 = c + (i, j, k); h = T[k3[:, 0] % 32, k3[:, 1] % 32, k3[:, 2] % 32]; v = (q - k3 - h[:, :3]) ; d = (v * v).sum(-1); w = d < f1; f2 = np.where(w, f1, np.minimum(f2, d)); f1 = np.where(w, d, f1); o = (h[:, 3] - .5) * 2 * amp + ((h[:, 4:7] - .5) * 2 * tilt * v * g).sum(-1); off = np.where(w, o, off); tone = np.where(w, h[:, 3], tone)
        e = np.sqrt(f2) - np.sqrt(f1); k = np.array([.85, .45, .7, .85, .12, .5, .80, .6, 1], F)[s.kind[idx]] * (1 if keep else np.array([.55, .8, .5, .50, .1, .5, .50, .45, 1], F)[s.kind[idx]]); s.D[idx] += (off + crack * np.clip(1 - e / .13, 0, 1)) * k; t0 = getattr(s, 'tone', np.full(s.sh, .5, F)); t0[idx] = tone if keep else t0[idx] * .55 + tone * .45; s.tone = t0
    def groove(s, line, r, depth, y0=1.5, kinds=None):
        """在两侧面上沿 (x, z) 折线刻一道缝：宽 2r、深 depth，不管那里的面离中线多远"""
        p = np.array(line, float); b = s.cut_box((p[:, 0].min() - r, -17, p[:, 1].min() - r), (p[:, 0].max() + r, 17, p[:, 1].max() + r), 1); x, z = s.W[0][b], s.W[2][b]; d = np.full(x.shape, 99, F); n = len(p) - 1
        for i in range(n): v = p[i + 1] - p[i]; t = np.clip(((x - p[i, 0]) * v[0] + (z - p[i, 1]) * v[1]) / (v @ v), 0, 1); k = (i + t) / n; d = np.minimum(d, np.hypot(x - p[i, 0] - t * v[0], z - p[i, 1] - t * v[1]) + r * np.clip(np.abs(k - .45) * 2 - .55, 0, 1) * .8)
        ok = np.abs(s.P[1][b]) > y0; ok = ok & np.isin(s.kind[b], kinds) if kinds else ok; D = s.D[b]; s.D[b] = np.where(ok, np.maximum(D, np.minimum(r - d, D + depth)), D).astype(F); m = np.full(s.sh, 4, F); m[b] = np.where(ok, np.minimum(d / r, 4), 4); return m                # 返回离缝中线多远（1 = 缝的边）
    def at(s, A, V):
        """在任意位置取场里的值（三线性）"""
        q = np.clip((V - LO) / RES, 0, np.array(s.sh) - 1.001); i = q.astype(int); t = (q - i).astype(F); o = 0
        for a in np.ndindex(2, 2, 2): o = o + A[tuple((i + a).T)] * np.prod(np.where(a, t, 1 - t), axis=1)
        return o
    def rough(s):
        """岩面的粗糙：一层层的横纹加顺坡的沟"""
        w = np.abs(s.D) < 1.2; k = np.array([.7, .5, .8, .7, .2, .5, .6, 1, 1], F)[s.kind]; st = np.abs(((s.W[2] * .62 + s.W[0] * .16 + s.noise(4.5, 61) * .8) % 1) - .5) * 2; ri = np.abs(s.noise(1.5, 62)) + .5 * np.abs(s.noise(.8, 63)); s.D += np.where(w, (.16 * (st - .5) + .10 * (.32 - ri)) * -k, 0).astype(F)
    def skin(s):
        """距离场 → 网格（surface nets）"""
        D = s.D; I = D < 0; n = [k - 1 for k in s.sh]; cs = np.zeros(n, np.int8); sl = lambda o, k: slice(o, o + k)
        cor = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
        for o in cor: cs += I[tuple(sl(a, b) for a, b in zip(o, n))]
        ce = np.nonzero((cs > 0) & (cs < 8)); base = np.stack(ce, -1); acc = np.zeros((len(base), 3), F); cnt = np.zeros(len(base), F)
        for a in cor:
            for ax in range(3):
                if a[ax]: continue
                b = list(a); b[ax] = 1; pa, pb = base + a, base + b; da, db = D[tuple(pa.T)], D[tuple(pb.T)]; m = (da < 0) != (db < 0); t = np.where(m, da / np.where(da == db, 1, da - db), 0); q = np.array(a, F) + np.eye(3, dtype=F)[ax] * t[:, None]; acc += q * m[:, None]; cnt += m
        V = (base + acc / cnt[:, None]) * RES + LO; num = np.full(n, -1, np.int32); num[ce] = np.arange(len(base)); Q = []
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3; A = I[tuple(slice(0, -1) if i == ax else slice(1, -1) for i in range(3))]; B = I[tuple(slice(1, None) if i == ax else slice(1, -1) for i in range(3))]; w = np.nonzero(A != B); c = np.stack(w, -1); c[:, u] += 1; c[:, v] += 1; eu, ev = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[v]; q = np.stack([num[tuple(x.T)] for x in (c - eu - ev, c - ev, c, c - eu)], -1); f = A[w]; q[~f] = q[~f][:, ::-1]; Q.append(q)
        s.cell = base; return V.astype(F), np.concatenate(Q).astype(np.int32)

# ---------- 头的大形 ----------
def blade(f, a, b, w, t, up=(0, .35, 1), kind=2, jit=.2):
    """一片向后掠的石片：前头翘起一道迎光的断面，中间一道棱，往后收成尖"""
    a, b, up = Vector(a), Vector(b), Vector(up); d = (b - a).normalized(); up = (up - d * up.dot(d)).normalized(); n = d.cross(up); n = n if n.y * (1 if a.y > 0 else -1) > 0 else -n; at = lambda k: a.lerp(b, k)
    f.poly([a + up * w * .5, a - up * w * .5, a - n * t, at(.12) + up * w * 1.2 + n * t * .3, at(.12) - up * w * .95 + n * t * .3, at(.17) + up * w * .25 + n * t * 1.6, at(.5) + up * w * .95, at(.5) - up * w * .55, at(.5) + up * w * .3 + n * t * 1.15, at(.5) - n * t, b + up * w * .1, b - n * .15], kind, jit=jit)

def head(f):
    both = lambda pts: pts + [(x, -y, z) for x, y, z in pts]; side = lambda pts, s: [(x, y * s, z) for x, y, z in pts]
    # 下颌、嘴缝里的芯、上吻、鼻头
    f.poly(both([(18.8, 1.0, -4), (19.6, 1.0, .8), (17.0, 3.3, 2.0), (9, 4.7, 2.3), (9, 4.8, -4), (0, 8.0, -4), (0, 8.6, 3.2), (-6, 9, -4), (-6, 9, 4)]))
    f.poly(both([(19.2, .9, -4), (19.2, .9, 6), (16.6, 2.7, 0), (16.6, 2.7, 5), (7, 3.9, -4), (7, 3.9, 6), (-4, 7.0, -4), (-4, 7.0, 6)]), 5)
    f.poly(both([(19.8, 2.0, 3.7), (19.4, 1.7, 6.6), (17, 3.4, 3.6), (16, 2.7, 7.0), (7, 4.4, 4.4), (7, 2.9, 8.2), (2, 7.0, 5.4), (4, 3.6, 10.0), (17, 1.0, 7.4)]), 3)
    f.poly(both([(21.8, .8, 3.0), (21.2, .8, 6.0), (19.6, 1.0, 8.4), (17.0, 1.4, 10.0), (16.6, 4.1, 7.4), (15.4, 4.0, 4.4), (19.2, 2.9, 3.8), (12.4, 1.5, 8.6), (12.6, 2.6, 6.0)]), 3)
    # 头骨：吻后面陡地抬起来
    f.poly(both([(5, 4.6, -2), (4.6, 4.8, 9), (4.6, 2.6, 12.0), (0, 3.6, 14.6), (-12, 4.6, 14.4), (-14, 7.4, 9), (-14, 8.2, -4), (-2, 7.4, -4), (-3, 6.6, 10)]))
    # 鼻梁和额头：往后越叠越高的石板，前脸是迎光的断面
    for x, z, w, l in ((13.2, 9.3, 1.5, 5.4), (9.0, 11.4, 2.0, 6), (4.4, 15.0, 2.7, 7), (-1.6, 17.2, 3.2, 8.5)): f.poly(both([(x + 1.5, w * .8, z - 3.6), (x + .5, w * .7, z - .8), (x - l * .30, w * .22, z), (x - l, w * .7, z - 2.8), (x - l * .5, w * 1.3, z - 3.4), (x + .2, w * 1.25, z - 3.8)]), 6, jit=.15)
    for s in (1, -1):
        S = lambda pts: side(pts, s)
        f.poly(S([(8.6, 3.6, 5.0), (4.6, 7.4, 5.6), (4.2, 8.0, 4.2), (4.4, 5.4, 7.2), (-5, 10.6, 7.8), (-6, 10.8, 5.2), (3, 7.4, 3.8), (-7, 6, 7)]), 6, jit=.15)                 # 颧骨
        f.poly(S([(0.6, 8.0, -4), (.4, 8.9, 2.8), (-9, 10.4, -4), (-9, 10.8, 5), (-4, 9.4, 6.6), (-12, 6, 8), (-12, 6, -4)]), 0, jit=.15)                                 # 腮
        if s > 0: f.poly(S([(8.0, 3.2, 7.2), (6.4, 8.8, 6.8), (5.6, 2.8, 12.4), (-5.6, 10.8, 8.2), (-5.8, 11.4, 13.0), (-5, 4.4, 14), (1, 10.8, 7.0)]), cut=True)                  # 眼窝
        f.poly(S([(6.8, 4.2, 6.6), (5.4, 5.2, 8.2), (1.4, 8.1, 8.4), (1.0, 6.4, 10.2), (-3.4, 8.8, 10.2), (-5.4, 7.0, 11.6), (3.6, 4.4, 9.8), (1.6, 7.8, 6.4), (-3.4, 8.2, 7.8), (1, 4, 9)]), 4)    # 合着的眼皮
        f.poly(S([(9.6, 1.6, 9.8), (8.8, 4.4, 10.5), (7.6, 1.6, 13.0), (3.6, 8.0, 12.6), (2.6, 5.2, 15.6), (-4, 10.8, 14.0), (-4, 7.8, 17.8), (-13, 13.6, 20.6), (-8, 5, 13.5), (-7, 10.6, 14.8)]), 6, jit=.1)   # 眉骨，往后挑成尖
        # 鬃：后面一层先摆，前面一层压在上面；背着观众的那边少摆，让角的轮廓露出来
        for i, (a, b, w, t) in enumerate((((-10, 7.0, 11.5), (-27.0, 13.0, 16.5), 2.5, 1.5), ((-10, 8.6, 7.5), (-28, 17.0, 9.0), 2.7, 1.6), ((-9, 9.0, 2.6), (-24.5, 17.0, .4), 2.6, 1.6),
                           ((-6.0, 9.6, 9.6), (-21.5, 15.6, 13.0), 2.0, 1.7), ((-5.0, 10.0, 5.2), (-20.0, 17.0, 5.0), 2.4, 1.8), ((-2.0, 9.0, 1.2), (-15.5, 16.4, -1.6), 2.2, 1.7), ((6.0, 6.2, .6), (-5.5, 12.0, -1.6), 1.6, 1.2), ((14, 3.4, .4), (5.0, 7.6, -1.2), 1.2, 1.0))):
            if s > 0 or i in (1, 2, 4, 5): blade(f, side([a], s)[0], side([b], s)[0], w, t, (0, .35 * s, 1))
        for x, y, z in ((16.4, 3.0, 1.4), (12.6, 3.6, 2.0)): f.poly(S([(x + 1.0, y - .5, 4.6), (x - 1.2, y, 4.8), (x, y + .9, 4.8), (x, y - 1.2, 5), (x - .3, y + .5, z)]), 3)      # 石牙
        # 角：断了的老树干，一节一节折着往后上方
        k = 0 if s > 0 else .8; tr = [(-4.6, 4.8, 12.5), (-6.8, 6.2, 18.2), (-11.6, 7.8 + k, 22.0), (-17.6, 8.6, 22.8 + k), (-21.8, 8.0, 27.2)]; R = (2.7, 2.0, 1.55, 1.15, .45)
        for i in range(4): f.cone(side([tr[i]], s)[0], side([tr[i + 1]], s)[0], R[i], R[i + 1])
        for br, rr in (([(-7.4, 6.4, 18.8), (-6.4, 7.6, 22.4), (-8.6, 8.8, 26.2)], (1.2, .9, .38)), ([(-14, 8.0, 22.2), (-18.2, 11.0, 21.0), (-22.6, 12.4, 22.2)], (1.0, .75, .34))):
            for i in range(2): f.cone(side([br[i]], s)[0], side([br[i + 1]], s)[0], rr[i], rr[i + 1])
    # 山脚：碎石和矮坡把头和地面接起来
    for x, y, q, h in ((6, 6.6, 5.0, 2.0), (-1, 10.6, 6.6, 2.6), (-9, 13.6, 7.2, 2.6), (-18, 14.5, 8.0, 3.2), (-27, 12, 8.0, 5.0), (12, -5, 5.5, 1.4), (2, -9.5, 6.6, 2.4), (-9, -12.5, 7, 3.4), (-21, -12.5, 8, 4.8)):
        a = f.rng.uniform(0, 6.28, 7); f.poly([(x + math.cos(t) * q * 1.35, y + math.sin(t) * q * .72, -1.6) for t in a] + [(x + math.cos(t) * q * .6, y + math.sin(t) * q * .34, h * u) for t, u in zip(a[:4] + .5, (.5, .8, .4, .7))] + [(x - q * .2, y, h)], 8)
    # 后颈：叠着的石脊，往后变低变宽，接山脊
    for x, h, w in ((-26.8, 12.2, 11.5), (-23.4, 12.6, 10.6), (-19.2, 13.6, 9.4), (-14.6, 15.2, 8.0)):
        f.poly(both([(x + 3.4, w * .95, -4), (x + 2.4, w * .62, h * .36), (x + 1.4, w * .22, h * .66), (x - 1.0, .5, h * .76), (x - 5, w * .4, h * (.5 if x > -25 else .16)), (x - 5, w, -4)]), 7, jit=.3)
        for y, k in ((-.62, .62), (-.28, .86), (.06, 1.08), (.40, .74), (.72, .50)): q = h * (k + f.rng.uniform(-.12, .12)); e = w * .30; o = x + f.rng.uniform(-1.2, 1.2); f.poly([(o + 3.8, w * y, -1), (o + 1.4, w * y, q * .72), (o - 1.2, w * y - .15, q * 1.04), (o - 1.5, w * y + .25, q), (o - .5, w * y - e, q * .35), (o - .5, w * y + e, q * .35), (o - .5, w * y - e * 1.5, -2), (o - .5, w * y + e * 1.5, -2), (o - 5, w * y, q * (.4 if x > -25 else .12))], 7, jit=.35)

# ---------- 上色、种树 ----------
def lin(K, *hs): return [np.array(K.lin(h), F) for h in hs]
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, m): return a + (b - a) * np.asarray(m, F)[:, None]
def normals(V, Q):
    n = np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]]); o = np.zeros_like(V)
    for i in range(4): np.add.at(o, Q[:, i], n)
    return o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-6)
def raw(K, name, V, Q, C, mat, sharp=38, E=None):
    me = bpy.data.meshes.new(name); k = Q.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(F).ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.ravel().astype(np.int32)); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, k, dtype=np.int32)); me.update(calc_edges=True)
    a = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([C, (np.zeros(len(C)) if E is None else E)[:, None]], -1).astype(F).ravel()); o = bpy.data.objects.new(name, me); K.link(o); me.materials.append(mat)
    if sharp: K.shade(o, sharp)
    return o
def material(K, name, glow=0):
    m, nt, b, _ = K._nodes(name); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'C'; nt.links.new(v.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .18
    if glow: b.inputs['Emission Color'].default_value = (*K.lin('#c22a14'), 1); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = glow; nt.links.new(v.outputs[1], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs['Emission Strength'])
    return m

def build(K):
    f = Field(); head(f); f.split(); f.split((2.6, 1.5, 1.7), .15, .26, 9, .14, False); f.rough()
    mouth = f.groove([(20.6, 3.5), (16, 2.9), (10, 3.1), (4, 3.9), (.5, 5.2), (-2.5, 6.4)], .60, 1.5); eye = f.groove([(6.4, 7.7), (4.2, 7.7), (1.2, 8.35), (-1.8, 9.3), (-4.8, 10.9)], .50, 1.3, 4, (0, 3, 4, 6)); nose = f.groove([(19.4, 5.4), (18.0, 6.9), (16.4, 7.2)], .36, 1.2, 1.2)
    V, Q = f.skin(); c = tuple(f.cell.T); mouth, eye, nose = (f.at(m, V) for m in (mouth, eye, nose)); deep = 1 - ramp(eye, .75, 1.2); mouth, eye, nose = (1 - ramp(m, 1.02, 1.45) for m in (mouth, eye, nose)); w = (.22 + .7 * np.clip(np.maximum.reduce([mouth, eye, nose]) * 3, 0, 1))[:, None]
    for _ in range(3):                                                                                              # 抹掉格子留下的锯齿，缝里多抹一点
        a = np.zeros_like(V); n = np.zeros(len(V), F)
        for i in range(4): p, q = Q[:, i], Q[:, (i + 1) % 4]; a += np.stack([np.bincount(p, V[q, k], len(V)) + np.bincount(q, V[p, k], len(V)) for k in range(3)], -1); n += np.bincount(p, minlength=len(V)) + np.bincount(q, minlength=len(V))
        V = (V + (a / np.maximum(n, 1)[:, None] - V) * w).astype(F)
    N = normals(V, Q); x, y, z = V.T; kind = f.kind[c]; pid = f.pid[c]; tone = f.tone[c]; n1 = f.noise(3.2, 51)[c]; n2 = f.noise(1.1, 52)[c]; n3 = f.noise(8, 53)[c]; r = np.random.default_rng(5); pt = r.uniform(-1, 1, f.n + 1)[pid]
    cv = np.zeros(len(V), F); ct = np.zeros(len(V), F)                                                              # 棱（正）和沟（负）
    for i in range(4): a, b = Q[:, i], Q[:, (i + 1) % 4]; e = V[b] - V[a]; np.add.at(cv, a, -(e * N[a]).sum(1)); np.add.at(cv, b, (e * N[b]).sum(1)); np.add.at(ct, a, 1); np.add.at(ct, b, 1)
    cv = cv / np.maximum(ct, 1) / RES
    dk, md, ash, m1, m2, hot, pale, black, bark = lin(K, '#2a2325', '#583c36', '#80695f', '#701c1e', '#a82c2a', '#c9603a', '#b9aea2', '#0d0809', '#54453f'); full = lambda h: np.tile(h, (len(V), 1)); sun = N @ np.array([.93, .02, .37], F)
    isk = lambda *k: np.isin(kind, k); C = mix(full(dk), md, np.clip(.30 + (tone - .5) * .7 + pt * .25 + n2 * .18 + ramp(N[:, 2], .2, .8) * .25 + cv * .8, 0, 1)); C = mix(C, ash, ramp(N[:, 2] + n2 * .15, .40, .80) * (isk(0, 3, 6) * .62 + isk(2, 7) * .15)); bd = f.W[2][c] * .72 + f.W[0][c] * .20 + n3 * .9 + n1 * .25; bd = np.abs(bd % 1 - .5) * 2; C = C * (1 + (.55 + .30 * isk(0, 3, 6)) * (ramp(bd, .25, .75) - .55) * (~isk(1, 4)) * (1 - ramp(N[:, 2], .6, .9)))[:, None]
    C = mix(C, hot, np.clip(ramp(sun + n2 * .12, .62, .95) * .22 + ramp(cv, .12, .35) * .20, 0, .42))
    mane = isk(2) * (.55 + .45 * ramp(-x + n1 * 2, 2, 9)) + isk(7) * ramp(n1 + n3 * .6 + n2 * .4, -.30, .20) + isk(0) * ramp(-x + n1 * 2, 7, 11) + isk(8) * .85 + isk(6) * ramp(z + n1 * 1.2 + n2 * .6 - np.maximum(x, -4) * -.55, 14.8, 16.6)                # 哪里长林子
    wood_ = ramp(N[:, 2] + n1 * .22 + n2 * .14 + n3 * .10, .38, .60) * np.clip(mane, 0, 1) * ramp(z, .1, 1.5)
    soc = np.clip(1.25 - np.sqrt(((x - 1.0) / 7.6) ** 2 + ((z - 9.6 + x * .36) / 2.9) ** 2), 0, .6) / .6 * (y > 4) * isk(0, 3); wood_ = wood_ * (1 - soc)
    C = mix(C, mix(mix(full(m1), m2, ramp(n1 + n2 * .5, -.3, .6)), hot, ramp(n2 * .7 + n1 * .8, .05, .65) * .55), wood_)
    C = mix(C, pale, ramp(x + n1 * 1.5 + n2 * 1.2, 15.5, 20.5) * ramp(N[:, 2] + n2 * .3, .25, .75) * .42); hn = kind == 1; C = np.where(hn[:, None], mix(mix(mix(full(dk), bark, np.clip(.55 + n2 * .5 + cv * 1.5, 0, 1)), pale, np.clip(ramp(z + n1 * 1.5 + n2, 20.5, 27.5) * .80 + ramp(cv, .1, .4) * .22, 0, 1)), dk, ramp(-cv, .05, .3) * .7), C)
    lid = kind == 4; C = mix(C, ash, lid * .8); C = mix(C, black, np.clip(np.maximum.reduce([mouth, eye, nose, (kind == 5) * .9, soc * .85, ramp(-cv, .16, .5) * .55]), 0, .96)); wood_ = wood_ * (1 - mouth)
    a = math.radians(TURN); M = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]], F)
    objs = [raw(K, '岁首_岩', V @ M, Q, C, material(K, '岁首_岩', .05), 32, deep * ramp(np.abs(x + .6), 5.2, 1.5))]
    # 树：一丛丛低矮的尖树冠，合成一个网格
    p = wood_ * (N[:, 2] > .35) * ramp(n1 + n2 * .6, -.7, .1); p = p / p.sum(); n = 15000; i = r.choice(len(V), n, p=p); k = 4; an = np.arange(k) * 2 * np.pi / k; ring = np.stack([np.cos(an), np.sin(an), np.zeros(k)], -1); unit = np.concatenate([ring * .8 + (0, 0, -.3), [[0, 0, 1.5]]]).astype(F)
    sz = r.uniform(.12, .25, n) * (1 + .6 * n1[i]); th = r.uniform(0, 6.28, n); co, si = np.cos(th)[:, None], np.sin(th)[:, None]; T = np.stack([unit[:, 0] * co - unit[:, 1] * si, unit[:, 0] * si + unit[:, 1] * co, unit[:, 2] * r.uniform(.8, 1.5, (n, 1))], -1) * sz[:, None, None] + V[i][:, None]; j = np.arange(k); tr = (np.stack([j, (j + 1) % k, np.full(k, k)], -1)[None] + (np.arange(n) * (k + 1))[:, None, None]).reshape(-1, 3)
    cl = C[i] * r.uniform(.72, 1.3, (n, 1)).astype(F); objs.append(raw(K, '岁首_林', T.reshape(-1, 3).astype(F) @ M, tr, np.repeat(cl, k + 1, 0), material(K, '岁首_林'), 0))
    return K.group('suishou', objs)

"""搭骨头的工具：用“离骨头多远”的场来搭，关节自己融在一起，最后取表面。skeleton.py 用。
F = Field(低角, 高角, 格子大小)；F.bone(点, 粗细)、F.ball(中心, 半径)、F.carve(中心, 三个半径)；F.save(文件)
一根骨头先整根算完再融进去：分段融会鼓出一圈圈螺纹。"""
import math, numpy as np
from skimage.measure import marching_cubes
P_ = math.radians(55); FWD = np.array([0, math.cos(P_), -math.sin(P_)]); UP = np.array([0, math.sin(P_), math.cos(P_)]); RT = np.array([1., 0, 0]); EYE = np.array([0, 0, 24.]); FOCUS = 1250
def cv(X, Y, z): d = FWD + RT * ((X - 720) / FOCUS) - UP * ((Y - 450) / FOCUS); return EYE + d * ((24 - z) / -d[2])
def at(x, y, z):
    """插画 Avg_59_i10 上的像素加离地高度 → 三维点。镜头和 square.py 是同一个"""
    return cv(720 + (x - 810) * .82, .82 * y + 16, z)
def px(z): return .82 * (24 - z) / math.sin(P_) / FOCUS          # 那个高度上，插画的一个像素有多宽
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def spline(P, R, seg):
    P = [np.asarray(p, float) for p in P]; Q, r = [], []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for s in np.linspace(0, 1, seg, endpoint=False): Q.append(.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3)); r.append(R[i] + (R[i + 1] - R[i]) * s)
    return np.array(Q + [P[-1]]), np.array(r + [R[-1]])
class Field:
    def __init__(self, lo, hi, H, seed=3):
        self.lo, self.H = np.asarray(lo, float), H; self.n = np.ceil((np.asarray(hi, float) - self.lo) / H).astype(int); self.D = np.full(self.n, 9., np.float32); rng = np.random.default_rng(seed); self.N = [rng.normal(size=3) * q for q in (.9, 2.1, 2.6, 4.8, 8.5)]; self.PH = rng.uniform(0, 6, 5); self.count = 0
    def box(self, a, b, m):
        l = np.clip(((np.minimum(a, b) - m - self.lo) / self.H).astype(int), 0, self.n); u = np.clip(((np.maximum(a, b) + m - self.lo) / self.H).astype(int) + 2, 0, self.n); return l, u
    def grid(self, l, u): return np.stack(np.meshgrid(*[self.lo[j] + self.H * np.arange(l[j], u[j], dtype=np.float32) for j in range(3)], indexing='ij'), -1)
    def bone(self, P, R, ridge=.12, flute=.06, k=.09, seg=12, twist=0., ends=(0, 0), flat=None, waist=.16, rough=.035, rings=0., fold=0.):
        """ridge 三条棱，flute 顺着骨头的筋槽，ends 两头的双髁鼓多少，flat=(法向, 压扁几倍)，waist 中间收多少，rings 一圈圈的棱（角），fold 铸出来的褶"""
        self.count += 1; Q, r = spline(P, R, seg); L = len(Q) - 1; m = r.max() * 1.5 + k; LO, HI = self.box(Q.min(0), Q.max(0), m)
        if (HI <= LO).any(): return
        T = np.full(HI - LO, 9., np.float32); a0 = unit(Q[-1] - Q[0]); e1 = np.cross(a0, [0, 0, 1.] if abs(a0[2]) < .9 else [1., 0, 0]); e1 = unit(e1); N, PH = self.N, self.PH; off = self.count * 1.7
        if flat is not None: fn, fr = unit(flat[0]), flat[1]; e1 = unit(np.cross(a0, fn)) if np.linalg.norm(np.cross(a0, fn)) > .1 else e1
        for i in range(L):
            a, b = Q[i], Q[i + 1]; l, u = self.box(a, b, max(r[i], r[i + 1]) * 1.5 + k)
            if (u <= l).any(): continue
            g = self.grid(l, u); ab = b - a; s = np.clip(((g - a) @ ab) / (ab @ ab), 0, 1); q = g - a - s[..., None] * ab; ax = unit(ab); f1 = unit(e1 - ax * (e1 @ ax)); f2 = np.cross(ax, f1); qa, qb = q @ f1, q @ f2; dist = np.sqrt((q * q).sum(-1))
            if flat is not None: w = q @ fn; dist = np.sqrt(np.maximum(dist * dist + (fr * fr - 1) * w * w, 0)); qb = qb * fr
            th = np.arctan2(qb, qa); t = (i + s) / L; wob = np.sin(g @ N[0] + PH[0]) * .5 + np.sin(g @ N[1] + PH[1]) * .3; sh = np.sin(np.pi * t)
            rad = (r[i] + (r[i + 1] - r[i]) * s) * (1 - waist * sh); rad = rad * (1 + ridge * np.cos(th * 3 + twist * t * 3 + wob * 1.2 + off) + flute * np.cos(th * 10 + wob * 4 + t * 4) * np.clip(sh * 1.8, 0, 1) + rough * np.sin(g @ N[3] + PH[3]) * np.sin(g @ N[2] + PH[2]))
            if rings: rad = rad * (1 + rings * np.sin(t * L * 2.2 + wob * 2))
            if fold: rad = rad * (1 + fold * (np.abs(np.sin(g @ N[2] * .9 + 2.2 * np.sin(g @ N[1] * .8 + off) + th)) - .5))
            f = (dist - rad) * (.8 if flat is None else .8 / max(1, fr * .6)); sl = tuple(slice(l[j] - LO[j], u[j] - LO[j]) for j in range(3)); T[sl] = np.minimum(T[sl], f.astype(np.float32))
        sl = tuple(slice(LO[j], HI[j]) for j in range(3)); self.D[sl] = smin(self.D[sl], T, k)
        for e, (c, nx, rr) in zip(ends, ((Q[0], Q[2], r[0]), (Q[-1], Q[-3], r[-1]))):
            if e:
                ax = unit(nx - c); f1 = unit(e1 - ax * (e1 @ ax))
                for sg in (-1, 1): self.ball(c + f1 * sg * rr * .60 + ax * rr * .15, rr * e, k * .8)
    def ball(self, c, r, k=.08, sq=(1, 1, 1), rough=.09):
        c = np.asarray(c, float); r_ = np.asarray(sq, float) * r; l, u = self.box(c - r_, c + r_, r * .2 + k)
        if (u <= l).any(): return
        g = self.grid(l, u); q = (g - c) / np.asarray(sq); f = (np.sqrt((q * q).sum(-1)) - r * (1 + rough * np.sin(g @ self.N[3] + 1) * np.sin(g @ self.N[2] * 1.4 + 2))) * .8 * min(sq); sl = tuple(slice(l[j], u[j]) for j in range(3)); self.D[sl] = smin(self.D[sl], f.astype(np.float32), k)
    def carve(self, c, r3, k=.04, axes=None):
        """挖洞：c 中心，r3 三个半径，axes 三个方向（不写就照坐标轴）"""
        c = np.asarray(c, float); m = max(r3); l, u = self.box(c - m, c + m, k)
        if (u <= l).any(): return
        q = self.grid(l, u) - c
        if axes is not None: q = q @ np.stack([unit(a) for a in axes], 1)
        f = (np.sqrt(((q / np.asarray(r3)) ** 2).sum(-1)) - 1) * min(r3); sl = tuple(slice(l[j], u[j]) for j in range(3)); self.D[sl] = -smin(-self.D[sl], f.astype(np.float32), k)
    def skin(self, amount, scale=1.):
        """整块表面再压一层细的铸纹、坑洼，只动表面附近"""
        i = np.where(np.abs(self.D) < .12); g = self.lo + self.H * np.stack(i, 1).astype(np.float32); N = self.N; w = np.sin(g @ N[1] * scale) * 1.6; n = np.sin(g @ N[4] * scale + w) * np.sin(g @ N[3] * 1.7 * scale - w * .7 + 1) + .5 * np.sin(g @ N[4] * 2.1 * scale + 2 * w); self.D[i] += (amount * n).astype(np.float32)
    def mesh(self):
        v, f, _, _ = marching_cubes(self.D, 0, spacing=(self.H,) * 3); return v + self.lo, f[:, ::-1]
def save(path, v, f): np.savez(path, v=np.asarray(v, np.float32), f=np.asarray(f, np.int32)); print(path.split('/')[-1], len(v), '点', len(f), '面', flush=True)

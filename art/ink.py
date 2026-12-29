"""墨线：渲染结果 → 手稿。先在图里找出值得画的线和暗处，连成一条条路径，再当成针管笔、马克笔一笔一笔画出来。
ink(D, seed) 返回 line（轮廓、山脊、海岸）、hatch（排线）、black（马克笔涂黑）三张 0～1 的图。
用法：./r.sh ink.py 输入.npz 输出.png [--seed 1]    只用 npz 自己的内容，不读 world.npz，地形改了也不会错位
想调的先看：LIMIT（涂黑的上限）、CAST 和 SLOPE（多暗才排线，管留白）、PEN（每种笔的粗细）、ridges 里两行 go（山脊和平原细线各画多少条）
尺寸一律按 1600 宽来写，乘 k 得到实际像素。"""
import sys, time, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage as N
from scipy.spatial import cKDTree
from PIL import Image
cv2.setNumThreads(12)
PEN = dict(front=5.2, coast=3.7, rib=1.45, thin=.80, hatch=.62, marker=5.0, wide=12, edge=1.9, city=.78, hair=.46)      # 笔的粗细
LIMIT = .085                                                                     # 涂黑最多占整张的多少
CAST, SLOPE = .64, .44                                                          # 多暗才在平地、山坡上排线；调高留白就多
INK = (27, 28, 31); PAPER = (233, 231, 225)

def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def G(a, s): return cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), float(max(s, .3)))
def at(a, x, y):
    """在图上取一串点的值（双线性）"""
    h, w = a.shape; x = np.clip(np.asarray(x, np.float32) - .5, 0, w - 1.001); y = np.clip(np.asarray(y, np.float32) - .5, 0, h - 1.001); i, j = y.astype(np.int32), x.astype(np.int32); v, u = y - i, x - j; g = lambda p, q: a[p, q].astype(np.float32); return (g(i, j) * (1 - u) + g(i, j + 1) * u) * (1 - v) + (g(i + 1, j) * (1 - u) + g(i + 1, j + 1) * u) * v
def cloud(h, w, s, r):
    """一团一团的缓慢起伏，均值 0、幅度约 1"""
    q = max(1., s / 4); a = G(r.normal(size=(round(h / q) + 8, round(w / q) + 8)), s / q); a /= a.std() + 1e-6; return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)

# ---------- 把像素连成路径 ----------
def thin(m):
    """细化到一个像素宽（Zhang-Suen）"""
    a = np.pad(m, 1).astype(np.uint8)
    while True:
        n0 = a.sum()
        for s in (0, 1):
            p = [np.roll(a, d, (0, 1)) for d in ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))]; b = sum(p); c = sum((p[i] == 0) & (p[(i + 1) % 8] == 1) for i in range(8))
            q = (p[0] * p[2] * p[4] == 0) & (p[2] * p[4] * p[6] == 0) if s == 0 else (p[0] * p[2] * p[6] == 0) & (p[0] * p[4] * p[6] == 0); a = a * ~((a == 1) & (b >= 2) & (b <= 6) & (c == 1) & q)
        if a.sum() == n0: return a[1:-1, 1:-1].astype(bool)
def trace(m, least=8):
    """沿着细线走；遇到岔口挑最顺的那条走下去，像手一样不拐死弯"""
    ys, xs = np.nonzero(m); left = set(zip(ys.tolist(), xs.tolist())); nb = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]; deg = cv2.filter2D(m.astype(np.uint8), -1, np.ones((3, 3), np.uint8), borderType=cv2.BORDER_CONSTANT)[ys, xs]; out = []
    def walk(p, back=None):
        L = [p]; hist = list(back or [])
        while True:
            y, x = L[-1]; c = [(y + a, x + b) for a, b in nb if (y + a, x + b) in left]
            if not c: return L
            hist = (hist + [L[-1]])[-7:]; dy, dx = y - hist[0][0], x - hist[0][1]
            if len(hist) > 3: c = [(q, ((q[0] - y) * dy + (q[1] - x) * dx) / (np.hypot(dy, dx) * np.hypot(q[0] - y, q[1] - x) + 1e-6)) for q in c]; q, s = max(c, key=lambda t: t[1]); q = q if s > -.2 else None
            else: q = min(c, key=lambda q: abs(q[0] - y) + abs(q[1] - x))
            if q is None: return L
            left.discard(q); L.append(q)
    for i in np.argsort(deg, kind='stable'):
        p = (int(ys[i]), int(xs[i]))
        if p not in left: continue
        left.discard(p); a = walk(p); b = walk(p, a[:7][::-1]) if len(a) > 3 else [p]; L = b[::-1][:-1] + a
        if len(L) >= least: out.append(np.array(L, np.float32)[:, ::-1] + .5)
    return out
def join(paths, gap, ang=.6):
    """断开的线头，离得近、方向又顺的，接成一笔"""
    P = [p for p in paths if len(p) > 2]
    for _ in range(4):
        if len(P) < 2: break
        E = np.array([e for p in P for e in (p[0], p[-1])]); T = []
        for p in P: m = min(len(p) - 1, 9); T += [p[0] - p[m], p[-1] - p[-1 - m]]
        T = np.array(T); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-6; c = []
        for i, j in cKDTree(E).query_pairs(gap):
            if i // 2 == j // 2: continue
            d = E[j] - E[i]; l = np.linalg.norm(d) + 1e-6; s = -(T[i] @ T[j]); f = min(T[i] @ d / l, -(T[j] @ d) / l) if l > 2.5 else 1
            if s > ang and f > ang - .15: c.append((l * (2 - s), i, j))
        used = set(); dead = set(); new = []
        for _, i, j in sorted(c):
            a, b = i // 2, j // 2
            if a in used or b in used: continue
            used |= {a, b}; dead |= {a, b}; p = P[a][::-1] if i % 2 == 0 else P[a]; q = P[b] if j % 2 == 0 else P[b][::-1]; new.append(np.vstack([p, q]))
        if not new: break
        P = [p for i, p in enumerate(P) if i not in dead] + new
    return P
def resample(p, st):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(3, int(d[-1] / st) + 1); s = np.linspace(0, d[-1], n); return np.stack([np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], 1)
def smooth(p, s):
    """顺一顺，两头不缩"""
    if len(p) < 5: return p
    m = int(min(len(p) - 1, 4 * s + 1)); q = np.vstack([2 * p[0] - p[m:0:-1], p, 2 * p[-1] - p[-2:-m - 2:-1]]); return N.gaussian_filter1d(q, s, axis=0)[m:m + len(p)]
def facet(p, tol, st, s=1.6):
    """把弯弯绕绕的线收成几段干脆的直线，转角还留一点圆：下笔利落"""
    q = cv2.approxPolyDP(p.astype(np.float32).reshape(-1, 1, 2), float(tol), False)[:, 0].astype(np.float64); return smooth(resample(q, st), s) if len(q) > 1 else p
def bent(p): return length(p) / (np.linalg.norm(p[-1] - p[0]) + 1e-6)
def length(p): return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
def runs(ok, least=3): e = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])); return [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a >= least]

# ---------- 笔 ----------
class Sheet:
    """一张纸。先记下每一笔，最后分线程画；画布放大一倍再缩，边是干净的"""
    def __init__(s, h, w, k, r): s.h, s.w, s.k, s.r, s.q, s.ss = h, w, k, r, [], 2
    def put(s, p, wd, v=1.0): s.q.append((p, wd, v))
    def pen(s, p, w, v=1.0, taper=(.10, .22), shake=.45, over=0.0, press=None, st=2.2):
        """一笔：起笔轻、行笔有轻重、收笔飞出去；over 是出头的长度"""
        k, r = s.k, s.r; p = resample(np.asarray(p, np.float64), st * k); n = len(p)
        if n < 3: return
        if over > 0:
            j = min(5, n - 1); a = p[0] - p[j]; b = p[-1] - p[-1 - j]; a /= np.linalg.norm(a) + 1e-6; b /= np.linalg.norm(b) + 1e-6; ea, eb = over * r.uniform(0, 1), over * r.uniform(.3, 1.3); p = np.vstack([[p[0] + a * ea], p, [p[-1] + b * eb]]); p = resample(p, st * k); n = len(p)
        t = np.linspace(0, 1, n); L = n * st; wob = N.gaussian_filter1d(r.normal(size=(n + 40, 2)), 7, axis=0)[20:-20] * 4.6 + N.gaussian_filter1d(r.normal(size=(n + 40, 2)), 2.2, axis=0)[20:-20] * .9; p = p + wob * shake * k * min(1, L / 60)
        g = 1 + .26 * N.gaussian_filter1d(r.normal(size=n + 60), 9)[30:-30] * 5.6 + .07 * N.gaussian_filter1d(r.normal(size=n), 1); ta = np.clip(t * L / max(3, taper[0] * min(L, 90)), 0, 1) ** .7; tb = np.clip((1 - t) * L / max(3, taper[1] * min(L, 160)), 0, 1) ** .8; wd = w * k * np.clip(g, .45, 1.7) * (.22 + .78 * ta) * (.10 + .90 * tb)
        if press is not None: wd = wd * np.interp(t, np.linspace(0, 1, len(press)), press)
        s.put(p, wd, v)
    def brush(s, p, w, v=1.0, dry=.4, hairs=9, blunt=1.0):
        """一笔马克笔：一束毛，有的先干、有的后到，尾巴上露白丝"""
        k, r = s.k, s.r; p = resample(np.asarray(p, np.float64), 3 * k); n = len(p)
        if n < 3: return
        d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; nn = np.stack([-d[:, 1], d[:, 0]], 1); hw = w * k / hairs; f = N.gaussian_filter1d(r.random(hairs + 8), 1.0)[4:-4]; f = (f - f.min()) / (np.ptp(f) + 1e-6)
        for i in range(hairs):
            o = ((i + .5) / hairs - .5) * w * k; a = int(r.uniform(0, 1.6 * blunt)); b = n - int(r.uniform(0, 1.9 * blunt) + dry * f[i] * r.uniform(.0, .55) * n)
            if b - a < 3: continue
            q = p[a:b] + nn[a:b] * o; wd = np.full(b - a, hw * 1.55); wd *= np.clip(1.05 + .25 * N.gaussian_filter1d(r.normal(size=b - a), 4) * 3 - dry * f[i] * np.linspace(0, .9, b - a), .12, 1.4); e = np.arange(b - a); wd *= np.clip((e + .6) / r.uniform(1, 3), 0, 1) ** .6 * np.clip((b - a - e - .4) / r.uniform(2.5, 9), 0, 1) ** .75; s.put(q, wd, v)
    def block(s, p, v=1.0): s.q.append((p, None, v))
    def done(s):
        H, W, S = s.h * s.ss, s.w * s.ss, s.ss; Q = sorted(s.q, key=lambda q: q[2]); T = 12
        def job(c):
            A = np.zeros((H, W), np.uint8)
            for p, wd, v in c:
                if wd is None: cv2.fillPoly(A, [np.round(p * S * 16).astype(np.int32)], int(255 * v), cv2.LINE_AA, 4); continue
                d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; nn = np.stack([-d[:, 1], d[:, 0]], 1) * (np.maximum(wd, .35) * .5)[:, None]; g = np.vstack([p + nn, (p - nn)[::-1]]) * S * 16; col = int(255 * np.clip(v, 0, 1)); cv2.fillPoly(A, [np.round(g).astype(np.int32)], col, cv2.LINE_AA, 4)
                m = float(np.median(wd)) * S * .7
                if m >= 2: cv2.polylines(A, [np.round(p[1:-1] * S * 16).astype(np.int32)], False, col, int(m), cv2.LINE_AA, 4)
            return A
        with ThreadPoolExecutor(T) as ex: L = list(ex.map(job, [Q[i::T] for i in range(T)]))
        A = L[0]
        for B in L[1:]: np.maximum(A, B, out=A)
        return cv2.resize(A, (s.w, s.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

# ---------- 看 ----------
def look(D):
    """从渲染结果里整理出要用的东西：遮挡的边、坡度、暗处、下坡方向、远近，还有一张从画面还原的地形高度图"""
    P = D['Position']; n = D['Normal']; z = D['Depth']; sky = z > 1e6; z = np.where(sky, z[~sky].max() * 1.02, z).astype(np.float32) if sky.any() else z; I = np.round(D['Object Index']).astype(np.int32); h, w = z.shape; k = w / 1600; V = dict(h=h, w=w, k=k, I=I, z=z, P=P, pr=D['proj'].astype(np.float64)); V['sea'] = I == 2; V['n'] = n.astype(np.float32); V['al'] = D['Diffuse Color'][..., :3].mean(-1); V['city'] = I >= 10; foot = z * 2 / D['proj'][0, 0] / w; e = np.zeros((h, w), np.float32)
    for a in (0, 1):                                                           # 相邻两点不在同一个面上，就是前后隔开了；边算在前面那个东西身上
        d = np.diff(P, axis=a); sl = lambda q, i: q[tuple(slice(i, None) if b == a and i else slice(None, -1) if b == a else slice(None) for b in (0, 1))]; v = np.minimum(np.abs((d * sl(n, 0)).sum(-1)), np.abs((d * sl(n, 1)).sum(-1))) / sl(foot, 0); v = np.where(sl(sky, 0) ^ sl(sky, 1), 20, v); near = sl(z, 0) < sl(z, 1); np.maximum(sl(e, 0), v * near, out=sl(e, 0)); np.maximum(sl(e, 1), v * ~near, out=sl(e, 1))
    V['occ'] = e
    flat = np.where(V['sea'], 0, np.hypot(n[..., 0], n[..., 1])); V['steep'] = G(flat, 3 * k); V['mass'] = ramp(G(flat, 16 * k), .30, .60)      # mass：成片的山
    L = D['Diffuse Direct'][..., :3].mean(-1); L = L / np.percentile(L[~V['sea'] & ~sky], 96); L = cv2.bilateralFilter(np.clip(L, 0, 1.3).astype(np.float32), 0, .18, 2.2 * k) if k < 1.5 else G(L, 1.6 * k); s = 1 - np.clip(L, 0, 1); f = ~V['sea'] & ~sky & (V['steep'] < .22); lo = np.percentile(s[f], 45) if f.any() else .4; hi = np.percentile(s[~V['sea'] & ~sky], 99.2); V['S'] = np.clip((G(s, 1.4 * k) - lo) / (hi - lo), -1, 1.15); V['S1'] = np.clip((G(s, .5 * k) - lo) / (hi - lo), -1, 1.15)
    V['S'][sky] = V['S1'][sky] = 0
    far = (z - np.percentile(z, 2)) / (np.percentile(z, 98) - np.percentile(z, 2)); V['near'] = 1 - np.clip(far, 0, 1)
    # 从画面还原高度图（看不见的地方补平），山脊和海岸在平面上找，不受视角的噪声影响
    g = I == 1; x, y, H = P[g][:, 0], P[g][:, 1], P[g][:, 2]; x0, y1 = x.min(), y.max(); r = float(np.ptp(x)) / 2200; W, Hh = int(np.ptp(x) / r) + 2, int(np.ptp(y) / r) + 2; q = (((y1 - y) / r).astype(int) * W + ((x - x0) / r).astype(int)); c = np.bincount(q, minlength=W * Hh).reshape(Hh, W).astype(np.float32); a = np.bincount(q, H, W * Hh).reshape(Hh, W).astype(np.float32); u, b = a, c
    A = np.where(c > 0, a / np.maximum(c, 1), 0); wsum = c > 0; fill = A.copy(); ok = wsum.copy()
    for s_ in (1, 2, 4, 9, 20):
        m = G(ok, s_); v = G(np.where(ok, fill, 0), s_); new = ~ok & (m > .02); fill[new] = (v / np.maximum(m, 1e-6))[new]; ok |= new
    V.update(H=fill, seen=N.binary_erosion(np.pad(G(wsum, 20) > .25, 1), iterations=9)[1:-1, 1:-1], x0=x0, y1=y1, r=r); return V
def proj(V, p): q = np.c_[p, np.ones(len(p))] @ V['pr'].T; return (q[:, 0] / q[:, 3] * .5 + .5) * V['w'], (.5 - q[:, 1] / q[:, 3] * .5) * V['h'], q[:, 3]
def lift(V, g, z=None):
    """平面上的路径 → 画面上的路径，挡住的部分断开"""
    X, Y = V['x0'] + g[:, 0] * V['r'], V['y1'] - g[:, 1] * V['r']; Z = at(V['Hs'], g[:, 0], g[:, 1]) if z is None else np.full(len(g), z); x, y, d = proj(V, np.c_[X, Y, Z]); inn = (x > -20) & (x < V['w'] + 20) & (y > -20) & (y < V['h'] + 20); D = at(V['zmax'], np.clip(x, 0, V['w'] - 1), np.clip(y, 0, V['h'] - 1)); return np.stack([x, y], 1), inn & (d < D + 1.2)
def creases(V, s, sign, hi, lo):
    """高度图上的脊（sign=-1）或沟（+1）：横过去看是弯得最厉害的那条线"""
    H = G(V['H'], s); gy, gx = np.gradient(H); hyy, hyx = np.gradient(gy); hxy, hxx = np.gradient(gx); t = (hxx + hyy) / 2; d = np.sqrt(((hxx - hyy) / 2) ** 2 + hxy ** 2); lam = -(t - d) if sign < 0 else t + d; th = .5 * np.arctan2(2 * hxy, hxx - hyy) + (np.pi / 2 if sign < 0 else 0); 
    lam = np.maximum(lam, 0) * s * s / V['r']; yy, xx = np.mgrid[:H.shape[0], :H.shape[1]].astype(np.float32); c, sn = np.cos(th).astype(np.float32), np.sin(th).astype(np.float32); a = cv2.remap(lam.astype(np.float32), xx + c, yy + sn, 1); b = cv2.remap(lam.astype(np.float32), xx - c, yy - sn, 1); m = (lam >= a) & (lam > b); m = N.binary_dilation(m & (lam > lo)) & (lam > lo); lab, n = N.label(m, np.ones((3, 3))); keep = np.zeros(n + 1, bool); keep[np.unique(lab[(lam > hi) & m])] = True; keep[0] = False; return thin(keep[lab] & V['seen']), lam

# ---------- 画 ----------
def hug(V, p): return np.median(np.minimum(np.minimum(p[:, 0], V['w'] - p[:, 0]), np.minimum(p[:, 1], V['h'] - p[:, 1]))) < 9 * V['k']      # 贴着画面边走的线：那是地形网格的尽头，不是东西
def outlines(V, sh, r):
    """最重的线：山和城的外轮廓、海岸"""
    k, h, w = V['k'], V['h'], V['w']; occ = V['occ'] * ~N.binary_dilation(V['city'], iterations=max(1, round(1.5 * k))); m = N.binary_closing(occ > 2.2, iterations=max(1, round(k))); lab, n = N.label(m, np.ones((3, 3))); pk = N.maximum(occ, lab, np.arange(n + 1)); sz = np.bincount(lab.ravel(), minlength=n + 1); ok = (pk > 4.5) & (sz > 26 * k); ok[0] = False; paths = join(trace(thin(ok[lab]), int(8 * k)), 13 * k); done = np.zeros((h, w), np.uint8); so = G(np.minimum(occ, 14), 1.5 * k)
    for p in sorted(paths, key=len, reverse=True):
        if length(p) < 24 * k or hug(V, p): continue
        p = smooth(resample(p, 1.5 * k), 2.6); cv2.polylines(done, [np.round(p).astype(np.int32)], False, 1, max(1, int(2 * k))); x, y = p[:, 0], p[:, 1]; mass = at(V['mass'], x, y).mean(); near = at(V['near'], x, y).mean(); jump = at(so, x, y); L = length(p)
        imp = .24 + .76 * mass; W = PEN['front'] * imp * (.38 + .80 * near) ; press = np.clip(.50 + .55 * jump / 5, .45, 1.35)
        stroke(sh, facet(p, 1.7 * k, 1.5 * k), W, r, k, press, v=1 if imp > .6 else .82, twice=.85 if imp > .55 and L > 50 * k else .15)
        if imp > .55:
            q = cv2.approxPolyDP(p.astype(np.float32).reshape(-1, 1, 2), 4 * k, False)[:, 0].astype(np.float64)
            for a, b in zip(q[:-1], q[1:]):
                if 26 * k < np.linalg.norm(b - a) < 160 * k and r.random() < .55: hairline(sh, a, b, r, k)
    V['done'] = done
def stroke(sh, p, W, r, k, press, v=1.0, twice=.5, lo=150, hi=400):
    """一条重要的线：主笔分几段接着画，接头处出头、交叉；再用细一档的笔重描，错开一点，不完全贴着"""
    t = np.linspace(0, 1, len(p)); pr = np.interp(t, np.linspace(0, 1, len(press)), press)
    for a, b in cut(p, r, k, lo, hi):
        L = (b - a) * length(p) / len(p); sh.pen(p[a:b], W * r.uniform(.85, 1.1), v, over=min(10 * k, L * .12), press=pr[a:b], shake=.4, taper=(.10, .38))
        if r.random() < twice and L > 40 * k:
            for _ in range(1 + (r.random() < .35)): i, j = a + int((b - a) * r.uniform(0, .35)), a + int((b - a) * r.uniform(.6, 1)); q = smooth(p[i:j], r.uniform(2, 9)) + r.normal(size=2) * (.7 + .28 * W) * k; sh.pen(q, max(.7, W * r.uniform(.22, .42)), .9, over=16 * k, shake=.7, press=pr[i:j], taper=(.15, .5))
def hairline(sh, a, b, r, k, far=(.10, .32), v=.8):
    """比划走向的发丝线：一条直线，两头都冲过去"""
    d = b - a; L = np.linalg.norm(d); o = np.array([-d[1], d[0]]) / (L + 1e-6) * r.normal() * 1.3 * k; t = np.linspace(-r.uniform(*far), 1 + r.uniform(*far), max(8, int(L / (3 * k))))[:, None]; bow = np.sin(np.linspace(0, np.pi, len(t)))[:, None] * np.array([-d[1], d[0]]) * r.normal() * .012; sh.pen(a + d * t + o + bow, PEN['hair'], v, shake=.25, taper=(.2, .5))
def cut(p, r, k, lo, hi):
    """长线在拐得最急的地方抬笔，不然就一口气画完"""
    n = len(p); st = length(p) / max(n - 1, 1); j = max(2, int(7 * k / st)); d = np.zeros(n)
    if n > 2 * j + 2: a = p[j:-j] - p[:-2 * j]; b = p[2 * j:] - p[j:-j]; d[j:-j] = 1 - (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-6)
    out = []; a = 0
    while a < n - 3:
        lim = int(r.uniform(lo, hi) * k / st)
        if n - a <= lim * 1.25: out.append((a, n)); break
        s = a + int(lim * .55); e = min(n - 2, a + lim); b = s + int(np.argmax(d[s:e] + .02 * r.random(e - s))); out.append((max(0, a), b + 1)); a = b - int(r.integers(0, 3))
    return out
def city(V, sh, r):
    """城：外轮廓一圈稍重，里面的屋檐、墙角用细笔，直来直去；挨得太近的线只留长的那根，密而不糊"""
    k, h, w = V['k'], V['h'], V['w']; C = V['city']
    if not C.any(): return
    q0 = max(1, round(k)); lsd = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD, .8)
    for i in np.unique(V['I'][C]):
        c = V['I'] == i; ys, xs = np.nonzero(c); y0, y1, x0, x1 = max(0, ys.min() - 9), min(h, ys.max() + 10), max(0, xs.min() - 9), min(w, xs.max() + 10); box = (slice(y0, y1), slice(x0, x1)); c = c[box]; off = np.array([x0, y0], np.float64); n = V['n'][box] * c[..., None]; near = float(V['near'][box][c].mean()); z = .55 + .6 * near; dep = V['z'][box]; dep = np.where(c, dep, dep[c].min()); al = V['al'][box]; S1 = V['S1'][box]; seg = []
        for im in (n[..., 0], n[..., 1], n[..., 2], np.where(c, al, al[c].mean()) ** .5 * 1.4, np.tanh((dep - np.median(dep[c])) / (dep[c].std() + 1e-3)), np.where(c, S1, .5) * .8):
            e = lsd.detect((G(im, .5 * k) * 100 + 128).clip(0, 255).astype(np.uint8))[0]
            if e is not None: seg += [t.reshape(2, 2).astype(np.float64) for t in e]
        used = np.zeros(c.shape, np.uint8); shape = N.binary_opening(np.pad(c, 1), iterations=max(1, q0 // 2))[1:-1, 1:-1].astype(np.uint8)
        for p in cv2.findContours(shape, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:                          # 外轮廓
            p = p[:, 0].astype(np.float64)
            if len(p) < 75 * k: continue
            p = facet(np.vstack([p, p[:1]]), 1.1 * k, .8 * k, .7) + .5; low = at(S1, p[:, 0], p[:, 1]); press = np.clip(.40 + .7 * low + .75 * ((p[:, 1] - p[:, 1].min()) / np.ptp(p[:, 1])) ** 2, .4, 1.7)
            for a, b in cut(p, r, k, 30, 110):
                sh.pen(p[a:b] + off, PEN['edge'] * z * r.uniform(.8, 1.15), 1, over=5 * k, shake=.18, taper=(.05, .25), press=press[a:b], st=.8)
                if r.random() < .3: sh.pen(p[a:b] + off + r.normal(size=2) * 1.5 * k, PEN['edge'] * z * .32, .85, over=14 * k, shake=.4)
            cv2.polylines(used, [np.round(p).astype(np.int32)], False, 1, max(1, int(2.4 * k)))
        seg = [t for t in seg if np.linalg.norm(t[1] - t[0]) > 4.2 * k]; seg.sort(key=lambda t: -np.linalg.norm(t[1] - t[0]))
        if seg:                                                                                              # 只留顺着城里主要几个方向的短线，杂的不要
            T = np.array(seg); dv = T[:, 1] - T[:, 0]; ln = np.linalg.norm(dv, axis=1); bn = (np.degrees(np.arctan2(dv[:, 1], dv[:, 0])) % 180 / 5).astype(int) % 36; hs = N.gaussian_filter1d(np.bincount(bn, ln ** 1.5, 36), 1, mode='wrap'); seg = [t for t, l, b_ in zip(seg, ln, bn) if l > 17 * k or hs[b_] > .30 * hs.max()]
        for t in seg[:14]: hairline(sh, t[0] + off, t[1] + off, r, k, (.06, .22))
        for t in seg:                                                                                        # 屋檐、墙角、街：长的先画，挨得太近的不画
            m = int(np.linalg.norm(t[1] - t[0]) / (1.0 * k)) + 2; p = t[0] + (t[1] - t[0]) * np.linspace(0, 1, m)[:, None]; g = p.astype(int); fr = used[g[:, 1].clip(0, c.shape[0] - 1), g[:, 0].clip(0, c.shape[1] - 1)] == 0
            for a, b in runs(fr, 4):
                q = p[a:b]; L = length(q)
                if L < 3.6 * k: continue
                d = at(S1, q[:, 0], q[:, 1]).mean(); sh.pen(q + off, PEN['city'] * z * np.clip(.75 + .6 * d, .6, 1.5) * (1.25 if L > 40 * k else 1), .95, over=min(4.5 * k, L * .16), shake=.2, taper=(.05, .3), st=1.2)
            cv2.line(used, tuple(int(v) for v in np.round(t[0])), tuple(int(v) for v in np.round(t[1])), 1, max(1, int(2.7 * k)))
def coast(V, sh, r):
    k = V['k']; g = np.zeros(V['H'].shape, np.float32); P, s = V['P'], V['sea']; u = ((P[..., 0] - V['x0']) / V['r']).astype(int); v = ((V['y1'] - P[..., 1]) / V['r']).astype(int); ok = (u >= 0) & (v >= 0) & (u < g.shape[1]) & (v < g.shape[0]); a = np.zeros_like(g); b = np.zeros_like(g); a[v[ok & s], u[ok & s]] = 1; b[v[ok & (V['I'] == 1)], u[ok & (V['I'] == 1)]] = 1; q = 1.6; A, B = G(a, q), G(b, q); f = np.where(A + B > .02, B / (A + B + 1e-6), .5 + .5 * (V['H'] > .1)); f = G(f, 2.0); near = V['near']
    for c in cv2.findContours((f > .5).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]:
        c = c[:, 0].astype(np.float32)
        if len(c) < 40: continue
        c = smooth(resample(np.vstack([c, c[:1]]), 1.5), 3.2); edge = (c[:, 0] > 4) & (c[:, 1] > 4) & (c[:, 0] < g.shape[1] - 5) & (c[:, 1] < g.shape[0] - 5); big = len(c) > 160; c = facet(c, 5.5 if big else 2.5, 1.5, 1.25); edge = (c[:, 0] > 5) & (c[:, 1] > 5) & (c[:, 0] < g.shape[1] - 6) & (c[:, 1] < g.shape[0] - 6); p, vis = lift(V, c, 0.0)
        for i, j in runs(vis & edge, 12):
            q = p[i:j]; L = length(q)
            if L < 16 * k: continue
            nr = at(near, q[:, 0].clip(0, V['w'] - 1), q[:, 1].clip(0, V['h'] - 1)); W = PEN['coast'] * (.34 + .86 * nr.mean()) * (1 if big else .55); d = np.gradient(q, axis=0); nn = d[:, 0] / (np.linalg.norm(d, axis=1) + 1e-6); press = np.clip(.72 + .62 * N.gaussian_filter1d(nn * coast_side(V, q), 5), .26, 1.4)
            stroke(sh, q, W, r, k, press, twice=.85 if big else .3, lo=90, hi=300)
            if big:
                t = cv2.approxPolyDP(q.astype(np.float32).reshape(-1, 1, 2), 5 * k, False)[:, 0].astype(np.float64)
                for a, b in zip(t[:-1], t[1:]):
                    if 34 * k < np.linalg.norm(b - a) < 260 * k and r.random() < .6: hairline(sh, a, b, r, k)
            if L > 90 * k:                                                         # 离岸几笔水纹：断断续续
                for o, pr_ in ((7, .42), (13, .24)):
                    e = shore(V, q, (o + r.uniform(-1, 1)) * k * (.6 + .6 * nr.mean())); on = N.gaussian_filter1d(r.normal(size=len(e)), 26) * 9 > np.interp(pr_, [0, 1], [1.6, -1.2])
                    for a_, b_ in runs(on, 16): sh.pen(smooth(e[a_:b_], 5), PEN['thin'] * (1.1 - o * .02), .75, taper=(.3, .5), shake=.5)
            if big and L > 120 * k:                                              # 贴着岸往海里拉几组横线，越往外越短
                j = int(r.uniform(.1, .4) * len(q)); step = L / len(q)
                while j < len(q) - 5:
                    c0 = q[j]; ln = r.uniform(34, 95) * k * (.5 + .7 * nr.mean()); m = int(r.integers(3, 7)); sg = None
                    for u in (1, -1):
                        t = c0 + [u * 12 * k, 3 * k]
                        if 0 < t[0] < V['w'] and 0 < t[1] < V['h'] and V['sea'][int(t[1]), int(t[0])]: sg = u
                    if sg:
                        for e in range(m):
                            y = c0[1] + (3 + e * r.uniform(4.2, 6.5)) * k; a = c0[0] + sg * r.uniform(2, 10) * k * (1 + .4 * e); X = np.arange(a, a + sg * ln * (1 - e / (m + 1)) * r.uniform(.7, 1.15), sg * 2 * k); ok = (X > 1) & (X < V['w'] - 2) & (y < V['h'] - 2); ok &= V['sea'][int(min(y, V['h'] - 1)), X.clip(0, V['w'] - 1).astype(int)]
                            for a_, b_ in runs(ok, max(6, int(len(X) * .7)))[:1]: sh.pen(np.stack([X[a_:b_], y + (X[a_:b_] - a) * r.normal() * .01], 1), PEN['thin'] * 1.05, .85, taper=(.05, .6), shake=.4)
                    j += int(r.uniform(150, 330) * k / step)
def sweep(V, sh, r):
    """沿着山脚甩几条长线：先把山势的走向拉出来，手稿里最早落的那几笔"""
    k, h, w = V['k'], V['h'], V['w']; f = G(V['mass'] * ~V['sea'] * ~V['city'], 10 * k); sea8 = G(V['sea'], 8 * k)
    for c in cv2.findContours((f > .42).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]:
        c = c[:, 0].astype(np.float64)
        if len(c) < 420 * k: continue
        p = smooth(resample(c, 2 * k), 16); x, y = p[:, 0].clip(0, w - 1), p[:, 1].clip(0, h - 1); ok = (p[:, 0] > 4 * k) & (p[:, 0] < w - 4 * k) & (p[:, 1] > 4 * k) & (p[:, 1] < h - 4 * k) & (at(V['S'], x, y) < .45) & (at(sea8, x, y) < .15) & (at(V['city'], x, y) < .1)
        for a, b in runs(ok, 60):
            i = a + int(r.uniform(0, 60))
            while i < b - 40:
                j = min(b, i + int(r.uniform(90, 210))); near = at(V['near'], x[(i + j) // 2:][:1], y[(i + j) // 2:][:1])[0]
                for _ in range(1 + (r.random() < .5)): e = int(r.uniform(0, .25) * (j - i)); sh.pen(smooth(p[i + e:j - int(r.uniform(0, .2) * (j - i))], 14) + r.normal(size=2) * 2.4 * k, PEN['thin'] * (.7 + .8 * near), .85, over=22 * k, shake=.9, taper=(.2, .6))
                i = j + int(r.uniform(20, 110))
def side(V, q):
    """海在路径的哪一边"""
    d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; nn = np.stack([-d[:, 1], d[:, 0]], 1); a = q + nn * 5 * V['k']; b = q - nn * 5 * V['k']; f = lambda t: at(V['sea'], t[:, 0].clip(0, V['w'] - 1), t[:, 1].clip(0, V['h'] - 1)).mean(); return nn, 1.0 if f(a) > f(b) else -1.0
def coast_side(V, q): return side(V, q)[1]
def shore(V, q, o): nn, s = side(V, q); return smooth(q + N.gaussian_filter1d(nn, 8, axis=0) * s * o, 6)
def ridges(V, sh, r):
    """山脊和折角：从山头往下拖的线，中等粗细；平原、雪地、沙丘只挑最长的几条，用最细的笔"""
    k, h, w = V['k'], V['h'], V['w']; near = V['near']; dist = cv2.distanceTransform((1 - V['done']).astype(np.uint8), cv2.DIST_L2, 5)
    S4 = G(V['S'], 4 * k)
    def go(sig, sign, hi, lo, least, mass, W, v, keep, gap=5):
        m, lam = creases(V, sig, sign, hi, lo); V['Hs'] = G(V['H'], 1.0); C = []
        for g in join(trace(m, 7), gap, .75):
            p, vis = lift(V, smooth(resample(g, 1.0), 3.0)); x, y = p[:, 0].clip(0, w - 1), p[:, 1].clip(0, h - 1); M = at(V['mass'], x, y); ok = vis & (at(dist, x, y) > 4.5 * k) & (M > .45 if mass else M < .35) & (at(V['sea'], x, y) < .5)
            for i, j in runs(ok, 6):
                L = length(p[i:j])
                if L >= least * k and not hug(V, p[i:j]) and bent(p[i:j]) < (1.5 if mass else 1.13): C.append((L / bent(p[i:j]) ** 2 * (at(lam, g[:, 0].mean(keepdims=True), g[:, 1].mean(keepdims=True))[0] + .1), p[i:j]))
        C.sort(key=lambda c: -c[0]); C = C[:int(len(C) * keep) if keep <= 1 else keep]
        for _, p in C:
            q = p if p[0, 1] < p[-1, 1] else p[::-1]; q = facet(resample(q, 1.5 * k), (1.6 if mass else 3) * k, 1.5 * k, 2.2); x, y = q[:, 0].clip(0, w - 1), q[:, 1].clip(0, h - 1); n_ = at(near, x, y).mean(); press = np.clip(.62 + .75 * at(S4, x, y), .5, 1.5)
            if not mass and r.random() < .6:                                       # 细线底下挂一组短线，标出背光的那面
                for _ in range(int(r.integers(1, 3))):
                    i = int(r.uniform(.05, .7) * len(q)); m = int(r.integers(4, 10)); l0 = r.uniform(9, 20) * k; t = np.radians(118 + r.normal() * 5); g = r.uniform(3.4, 4.8)
                    for e in range(m):
                        b = q[min(len(q) - 1, i + int(e * g / 1.5))]; l = l0 * (1 - .75 * abs(e / m - .35)) * r.uniform(.8, 1.15); sh.pen(b + np.outer(np.linspace(.08, 1, 8), [np.cos(t) * l, np.sin(t) * l]), PEN['hatch'] * (.6 + .5 * n_), .85, taper=(.05, .5), shake=.2)
            if mass and r.random() < .22 and length(q) > 24 * k: hairline(sh, q[0], q[-1], r, k, (.05, min(.4, 20 * k / length(q))), .75)
            for a, b in cut(q, r, k, 90, 260): sh.pen(q[a:b], W * (.45 + .75 * n_), v, taper=(.06, .55), over=4 * k, press=press[a:b], shake=.5)
    u = 1 / (V['r'] / .19)
    go(4.6 * u, -1, .20, .07, 13, True, PEN['rib'], 1, .8)
    go(6 * u, -1, .16, .06, 40, False, PEN['thin'], .85, 32, 6)
def field(V):
    """笔的方向：陡的地方顺坡，平的地方统一斜着（右手的斜线）；城里跟着竖直方向"""
    k, h, w = V['k'], V['h'], V['w']; H = G(V['H'], 3.8 / V['r']); gy, gx = np.gradient(H); P = V['P']      # 看大坡，不看小褶子：笔才会顺着山势往下走，不横过来
    u = (P[..., 0] - V['x0']) / V['r'] - .5; v = (V['y1'] - P[..., 1]) / V['r'] - .5; f = lambda a: cv2.remap(a.astype(np.float32), u.astype(np.float32), v.astype(np.float32), 1, borderMode=cv2.BORDER_REPLICATE)
    dx, dy = -f(gx) / V['r'], -f(gy) / V['r']; s = np.hypot(dx, dy) + 1e-6; Q = np.stack([dx / s, -dy / s, -s], -1); Q /= np.linalg.norm(Q, axis=-1, keepdims=True); pr = V['pr']; q0 = P @ pr[:3, :3].T.astype(np.float32); T = lambda p: p @ pr[:, :3].T.astype(np.float32) + pr[:, 3].astype(np.float32); a, b = T(P), T(P + Q * .5); X = (b[..., 0] / b[..., 3] - a[..., 0] / a[..., 3]) * w; Y = -(b[..., 1] / b[..., 3] - a[..., 1] / a[..., 3]) * h; t = np.arctan2(Y, X); t = np.where(V['city'], np.pi / 2, t); m = np.where(V['city'], 1, ramp(s, .16, .36)); base = np.radians(-56); c2 = np.cos(2 * t) * m + np.cos(2 * base) * (1 - m); s2 = np.sin(2 * t) * m + np.sin(2 * base) * (1 - m); return np.arctan2(G(s2, 7 * k), G(c2, 7 * k)) / 2, m
def fill(V, sh, r, mask, sep, reach, ang, mode, wd, seeds, minlen):
    """顺着方向场往两头走，走出暗处就停；笔和笔之间留够距离（sep），所以疏密是有意排的，不是撒的"""
    k, h, w = V['k'], V['h'], V['w']; st = 2.0 * k; m = max(3, int(reach.max() * k / st)); c, s = np.cos(ang).astype(np.float32), np.sin(ang).astype(np.float32); ys, xs = np.nonzero(mask[::2, ::2]); i = r.permutation(len(ys))[:seeds]; x0, y0 = xs[i] * 2. + r.random(len(i)) * 2, ys[i] * 2. + r.random(len(i)) * 2
    if not len(i): return 0
    lim = at(reach, x0, y0) * k * r.uniform(.8, 1.2, len(i)); half = []; mf = mask.astype(np.float32)
    for sg in (1, -1):
        x, y = x0.copy(), y0.copy(); u, v = at(c, x, y) * sg, at(s, x, y) * sg; live = np.ones(len(i), bool); X = [np.stack([x, y], 1)]; A = [live.copy()]; go = np.zeros(len(i))
        for _ in range(m):
            a, b = at(c, x, y), at(s, x, y); f = np.where(a * u + b * v < 0, -1, 1); a, b = a * f, b * f; u, v = u * .6 + a * .4, v * .6 + b * .4; l = np.hypot(u, v) + 1e-6; u, v = u / l, v / l; x = x + u * st * live; y = y + v * st * live; go += st; live = live & (go < lim * .5) & (x > 1) & (y > 1) & (x < w - 2) & (y < h - 2); live &= at(mf, x.clip(0, w - 1), y.clip(0, h - 1)) > .5; X.append(np.stack([x, y], 1)); A.append(live.copy())
        half.append((np.array(X), np.array(A).sum(0)))
    q = max(1., k); gh, gw = int(h / q) + 2, int(w / q) + 2; occ = np.zeros((gh, gw), np.uint8); S = at(sep, x0, y0); count = 0; (Xa, na), (Xb, nb) = half
    for j in range(len(i)):
        gx, gy = int(x0[j] / q), int(y0[j] / q)
        if occ[gy, gx]: continue
        p = np.vstack([Xb[1:nb[j] + 1, j][::-1], Xa[:na[j] + 1, j]]); g = (p / q).astype(int); f = occ[g[:, 1].clip(0, gh - 1), g[:, 0].clip(0, gw - 1)] == 0; o = nb[j]; a = o; b = o
        while a > 0 and f[a - 1]: a -= 1
        while b < len(p) - 1 and f[b + 1]: b += 1
        p = p[a:b + 1]
        if len(p) * st < minlen * k: continue
        cv2.polylines(occ, [np.round(p / q).astype(np.int32)], False, 1, max(1, int(round(2 * S[j] * k / q - 1)))); count += 1
        if p[-1, 1] < p[0, 1] and mode != 'slash': p = p[::-1]
        mode_draw(V, sh, r, p, mode, wd)
    return count
def mode_draw(V, sh, r, p, mode, wd):
    k = V['k']; x, y = p[len(p) // 2]; n_ = float(V['near'][int(y), int(x)])
    if mode == 'marker':
        d = p[-1] - p[max(0, len(p) - 5)]; d /= np.linalg.norm(d) + 1e-6; tail = r.uniform(0, 1) ** 2 * min(16 * k, .35 * length(p)); sh.brush(np.vstack([p[0] - (p[min(4, len(p) - 1)] - p[0]) * r.uniform(0, .25), p, [p[-1] + d * (tail + .5)]]), wd * (.55 + .65 * n_) * r.uniform(.85, 1.2), 1, dry=r.uniform(.0, .30) if r.random() < .7 else r.uniform(.4, 1))
    else: sh.pen(p, wd * (.60 + .60 * n_) * r.uniform(.8, 1.25), r.uniform(.72, .98), taper=(.08, .5), shake=.35, over=2.5 * k)
def ink(D, seed=1):
    r = np.random.default_rng(seed); V = look(D); h, w, k = V['h'], V['w'], V['k']; V['zmax'] = cv2.dilate(V['z'].astype(np.float32), np.ones((3, 3), np.uint8)); V['Hs'] = G(V['H'], 1.0); T = {n: Sheet(h, w, k, np.random.default_rng(seed + i)) for i, n in enumerate(('line', 'hatch', 'black'))}
    outlines(V, T['line'], r); city(V, T['line'], r); coast(V, T['line'], r); sweep(V, T['line'], r); ridges(V, T['line'], r); ang, m = field(V); S = V['S']; body = np.maximum(V['mass'], V['city']); cl = cloud(h, w, 46 * k, np.random.default_rng(seed + 77)); near = V['near']
    big = lambda m, a: (lambda lab, n: (lambda z: np.where(np.arange(n + 1) > 0, z > a * k * k, False)[lab])(np.bincount(lab.ravel(), minlength=n + 1)))(*N.label(m)); full = lambda v: np.full((h, w), v, np.float32)
    C, S1 = V['city'], V['S1']; wall = G(V['steep'] > .34, 2.5 * k) > .5; T0 = G(S, 2.5 * k) + .06 * cl + .10 * near; can = (body > .35) & wall & ~V['sea'] & ~C; lim = .74
    if can.any(): lim = max(lim, float(np.quantile(T0[can], max(0., 1 - LIMIT * h * w / can.sum()))))                                      # 黑不能超过整张的一成
    dark = big(can & (T0 > lim), 300); dt = cv2.distanceTransform(dark.astype(np.uint8), cv2.DIST_L2, 5) / k; mk, wd = PEN['marker'], PEN['wide']; z = .55 + .65 * near
    fill(V, T['black'], r, dark & (dt > 3), full(wd * .45) * z, 95 + 25 * cl, ang, 'marker', wd, 40000, 16)                              # 先用宽头铺大块
    fill(V, T['black'], r, dark & (dt < 7), full(mk * .46) * z, 70 + 15 * cl, ang, 'marker', mk, 50000, 10)                               # 再用窄头收边
    cd, ch = np.zeros((h, w), bool), np.zeros((h, w), bool)
    for i in np.unique(V['I'][C]): m = V['I'] == i; q1, q2 = np.quantile(S1[m], (.62, .84)); cd |= m & (S1 > max(q2, .45)); ch |= m & (S1 > max(q1, .25))
    cd = big(cd, 30); ch = big(N.binary_opening(ch & ~cd), 30); up = np.full((h, w), np.pi / 2 + .04, np.float32); 
    for c in cv2.findContours(cd.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:                # 城里的暗面是一块块直边的实心黑
        ar = cv2.contourArea(c); c = cv2.approxPolyDP(c, 1.3 * k, True)[:, 0].astype(np.float64)
        if len(c) > 2 and ar > 30 * k * k: T['black'].block(c + .5 + r.normal(size=c.shape) * .35 * k)
    fill(V, T['hatch'], r, ch, full(1.9), full(40), up, 'pen', PEN['hatch'] * .9, 30000, 4)
    hill = (body > .22) & (wall | (V['steep'] > .26)); slope = big(N.binary_opening((S + .08 * cl > SLOPE) & ~dark & ~V['sea'] & hill & ~C, iterations=max(1, round(1.5 * k))), 90); sep = np.interp(S, [SLOPE, .6, .95], [5.0, 3.4, 2.5]).astype(np.float32) * (1 + .22 * cl).clip(.65, 1.7) * (1.15 - .25 * near)
    fill(V, T['hatch'], r, slope, sep, (46 + 22 * cl).clip(16, 100).astype(np.float32), ang, 'pen', PEN['hatch'], 80000, 8)
    cast = big(N.binary_opening((G(S, 2 * k) > CAST) & ~dark & ~hill & ~C, iterations=max(1, round(1.2 * k))), 800); slash(V, T, r, cast); return {n: t.done() for n, t in T.items()}
def slash(V, T, r, m):
    """平地上的影子：先勾出影子的边，再一口气斜着排满，常常不抬笔来回划"""
    k, h, w = V['k'], V['h'], V['w']; f = G(m, 1.7 * k)
    for c in cv2.findContours((f > .5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        c = c[:, 0].astype(np.float64)
        if len(c) < 60 * k: continue
        p = facet(c, 2.2 * k, 1.5 * k, 1.0); q = p.clip([0, 0], [w - 1, h - 1]); ok = (at(V['mass'], q[:, 0], q[:, 1]) < .35) & (p[:, 0] > 3 * k) & (p[:, 1] > 3 * k) & (p[:, 0] < w - 3 * k) & (p[:, 1] < h - 3 * k)
        for a, b in runs(ok, 14):
            for i, j in cut(p[a:b], r, k, 40, 150):
                if r.random() < .62: T['line'].pen(p[a:b][i:j], PEN['thin'] * 1.1, .85, over=9 * k, shake=.5, taper=(.1, .4))
        sea = at(V['sea'], q[:, 0], q[:, 1]).mean() > .5; o_ = np.maximum(c.min(0).astype(int) - 2, 0); e_ = np.minimum(c.max(0).astype(int) + 3, [w, h]); M = np.zeros((e_[1] - o_[1], e_[0] - o_[0]), np.uint8); cv2.drawContours(M, [(c - o_).astype(np.int32).reshape(-1, 1, 2)], -1, 1, -1); M = M * (f[o_[1]:e_[1], o_[0]:e_[0]] > .4); M = np.pad(M, 1); th = np.radians((-4 if sea else -52) + r.normal() * 4); d, n = np.array([np.cos(th), np.sin(th)]), np.array([-np.sin(th), np.cos(th)]); ctr = c.mean(0); R = np.abs((c - ctr) @ n).max() + 4 * k; U = np.abs((c - ctr) @ d).max() + 6 * k; st = 1.5 * k; us = np.arange(-U, U, st); y = -R; hold = 0; run = []
        nr = float(at(V['near'], ctr[:1].clip(0, w - 1), ctr[1:].clip(0, h - 1))[0]); gap = (5.2 if not sea else 7) * (1.1 - .3 * nr) * k
        def flush():
            if run: T['hatch'].pen(np.vstack(run), PEN['hatch'] * (.85 + .45 * nr), .92, taper=(.03, .10), shake=.35)
            run.clear()
        while y < R:
            tilt = r.normal() * .022; L = ctr + n * y + d * us[:, None] + n * (us * tilt)[:, None]; v = at(M, (L[:, 0] - o_[0] + 1).clip(0, M.shape[1] - 1), (L[:, 1] - o_[1] + 1).clip(0, M.shape[0] - 1)) > .5; S_ = [(a, b) for a, b in runs(v, 5)]
            for i, (a, b) in enumerate(S_):
                s = L[a:b]; s = np.vstack([s[0] - d * r.uniform(-3, 5) * k, s, s[-1] + d * r.uniform(-4, 7) * k])
                if len(S_) == 1 and hold > 0:
                    s = s if len(run) % 2 == 0 else s[::-1]
                    if run and np.linalg.norm(run[-1][-1] - s[0]) > 26 * k: flush(); s = L[a:b]
                    run.append(s); hold -= 1
                else: flush(); T['hatch'].pen(s, PEN['hatch'] * (.85 + .45 * nr) * r.uniform(.85, 1.15), r.uniform(.8, .98), taper=(.05, .35), shake=.3)
            if hold <= 0: flush(); hold = int(r.integers(5, 13)) if r.random() < .10 else 0
            y += gap * r.uniform(.75, 1.3) * (1 if r.random() > .05 else 2.2)
        flush()

def paper(h, w, seed=3):
    """米白的墙：很淡的污渍、几道擦痕、纸纹"""
    r = np.random.default_rng(seed); k = w / 1600; a = 1 + .014 * cloud(h, w, 280 * k, r) + .006 * cloud(h, w, 40 * k, r); st = cloud(h, w, 120 * k, r) + .25 * cloud(h, w, 14 * k, r); a -= .020 * ramp(st, 1.1, 1.5) - .010 * ramp(st, 1.35, 1.6); f = G(r.normal(size=(h, w)), .45 * k); a += .006 * f / f.std(); return (np.array(PAPER, np.float32) / 255) * a[..., None]
def show(L, seed=3):
    h, w = L['line'].shape; k = w / 1600; C = paper(h, w, seed); r = np.random.default_rng(seed); tooth = G(r.normal(size=(h, w)), .55 * k); tooth /= tooth.std(); a = 1 - (1 - L['line']) * (1 - L['black'] * .97) * (1 - L['hatch'] * .88); a = np.clip(a - np.maximum(tooth, 0) * (.012 * a + .22 * a * (1 - a)), 0, 1)[..., None]; return np.clip(C * (1 - a) + np.array(INK, np.float32) / 255 * a, 0, 1)
if __name__ == '__main__':
    t0 = time.time(); D = dict(np.load(sys.argv[1])); L = ink(D, int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 1); print('画', round(time.time() - t0, 1), '秒；墨占', {n: round(float(a.mean()), 3) for n, a in L.items()}); Image.fromarray((show(L) * 255 + .5).astype(np.uint8)).save(sys.argv[2])

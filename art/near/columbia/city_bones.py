"""骸骨荒原的巨兽骨架：半埋在土里的长吻头骨，后面一排由高到低的弯脊刺。照 Avg_bg_38_g16_hugebone.png。没有底座。半径 1 约 227 像素。
土色 soil 比地面的 #575756 暗一档：成品里城的像素会被提亮两倍，同一个颜色会比旁边的地亮出一块。
头骨先在自己的坐标里捏：u 从吻尖 0 到后脑 1，v 朝北（背对观众）为正，w 朝上；捏好再歪一点、转过去放到地上。捏法是“距离场”：给每一点算离骨面多远，加骨头、挖洞都带圆滑的过渡，最后抽出表面。"""
from citykit import *
MAT = {'bone': ('#b5b2a6', .85, 0), 'lit': ('#cfccc0', .85, 0), 'tooth': ('#c4c1b5', .8, 0), 'worn': ('#a19e93', .9, 0), 'stain': ('#84817a', .92, 0), 'dust': ('#605e59', .95, 0), 'hole': ('#34363a', .95, 0), 'crack': ('#5a5953', .95, 0), 'soil': ('#454443', .95, 0), 'rock': ('#4e4d4a', .95, 0), 'rock2': ('#3e3d3b', .95, 0), 'wood': ('#2d2a26', .9, 0)}
SUN = (math.sin(math.radians(20)) * math.cos(math.radians(35)), math.cos(math.radians(20)) * math.cos(math.radians(35)), math.sin(math.radians(35)))
sq = math.sqrt
def tab(x, T):
    """折线表，中间圆滑"""
    if x <= T[0][0]: return T[0][1]
    for (a, p), (b, q) in zip(T, T[1:]):
        if x < b: t = (x - a) / (b - a); return p + (q - p) * t * t * (3 - 2 * t) if len(T) < 3 else p + (q - p) * t
    return T[-1][1]
def wob(x, y, z): return math.sin(x * 23 + 1.3 * math.sin(y * 31 + z * 9)) * math.sin(y * 27 + 2 + 1.1 * math.sin(z * 25 + x * 7)) + .5 * math.sin(x * 57 + y * 43 + 1.7 * math.sin(z * 61))

# ---------- 距离场的几种块 ----------
def rod(a, b, ra, rb):
    ax, ay, az = a; dx, dy, dz = b[0] - ax, b[1] - ay, b[2] - az; i = 1 / (dx * dx + dy * dy + dz * dz); dr = rb - ra
    def f(x, y, z):
        x -= ax; y -= ay; z -= az; t = (x * dx + y * dy + z * dz) * i; t = 0. if t < 0 else 1. if t > 1 else t; x -= t * dx; y -= t * dy; z -= t * dz; return sq(x * x + y * y + z * z) - ra - t * dr
    return f
def rods(P, k=1.): return [rod(p[:3], q[:3], p[3] * k, q[3] * k) for p, q in zip(P, P[1:])]
def egg(c, r, tilt=0, lean=0):
    """椭球；tilt 在 u–w 面里抬头，lean 在 v–w 面里歪"""
    cx, cy, cz = c; a, b, e = (1 / q for q in r); ct, st = math.cos(tilt), math.sin(tilt); cl, sl = math.cos(lean), math.sin(lean)
    def f(x, y, z):
        x -= cx; y -= cy; z -= cz; x, z = x * ct + z * st, z * ct - x * st; y, z = y * cl + z * sl, z * cl - y * sl; x *= a; y *= b; z *= e; k = sq(x * x + y * y + z * z); x *= a; y *= b; z *= e; g = sq(x * x + y * y + z * z); return k * (k - 1) / g if g > 1e-9 else -min(r)
    return f
def loft(A, Tp, E, pw):
    """头骨的大身：沿 u 每一截都是一个帐篷一样的半圆，A 半宽、Tp 顶高、E 下沿高"""
    n = 240; T = [(tab(i / n, A), tab(i / n, Tp), tab(i / n, E)) for i in range(n + 1)]
    for _ in range(3): T = [T[0]] + [tuple((p + 2 * q + r) / 4 for p, q, r in zip(*T[i - 1:i + 2])) for i in range(1, n)] + [T[-1]]
    def f(x, y, z):
        i = x * n; i = 0 if i < 0 else n if i > n else int(i); a, t, e = T[i]; b = t - e; k = (abs(y) / a) ** pw + (abs(z - e) / b) ** pw; d = (k ** (1 / pw) - 1) * (a if a < b else b); c = e - z; d = d if d > c else c; o = -x if x < 0 else x - 1 if x > 1 else 0; return sq(o * o + d * d) if o > 0 and d > 0 else max(o, d) if o > 0 else d
    return f

def mesh(S1, CV, S3, lo, hi, h, k1=.035, k2=.016, k3=.022, amp=.0022):
    """S1 先合起来，挖掉 CV，再加 S3；返回 (点, 四边形, 每点离原来的骨面多深, 每点离 S3 多远)"""
    big = 1e9
    def val(x, y, z, a, c, e):
        d = big
        for f in a:
            g = f(x, y, z); w = k1 - abs(d - g); d = d if d < g else g
            if w > 0: d -= w * w / (4 * k1)
        s1 = d
        for f in c:
            g = -f(x, y, z); w = k2 - abs(d - g); d = d if d > g else g
            if w > 0: d += w * w / (4 * k2)
        s3 = big
        for f in e:
            g = f(x, y, z); s3 = g if g < s3 else s3
        w = k3 - abs(d - s3); d = d if d < s3 else s3
        if w > 0: d -= w * w / (4 * k3)
        return d + amp * wob(x * .6, y * .6, z * .6), s1, s3
    n = [int((b - a) / h / 8) + 1 for a, b in zip(lo, hi)]; todo = [(i * 8, j * 8, k * 8, 8, S1, CV, S3) for i in range(n[0]) for j in range(n[1]) for k in range(n[2])]; G = {}; cells = []; X0, Y0, Z0 = lo
    while todo:
        i, j, k, s, a, c, e = todo.pop(); x, y, z = X0 + (i + s / 2) * h, Y0 + (j + s / 2) * h, Z0 + (k + s / 2) * h; r = s * h * .87
        da = [f(x, y, z) for f in a]; dc = [f(x, y, z) for f in c]; de = [f(x, y, z) for f in e]; ma = min(da, default=big); d = max(ma, max((-q for q in dc), default=-big)); d3 = min(d, min(de, default=big))
        if abs(d3) > r * 1.15 + .012: continue
        a = [f for f, q in zip(a, da) if q < ma + 2 * r + k1]; c = [f for f, q in zip(c, dc) if q < 2 * r + k2]; e = [f for f, q in zip(e, de) if q < 2 * r + k3]
        if s > 2: q = s // 2; todo += [(i + q * p, j + q * o, k + q * l, q, a, c, e) for p in (0, 1) for o in (0, 1) for l in (0, 1)]; continue
        for p in range(3):
            for o in range(3):
                for l in range(3):
                    if (i + p, j + o, k + l) not in G: G[i + p, j + o, k + l] = val(X0 + (i + p) * h, Y0 + (j + o) * h, Z0 + (k + l) * h, a, c, e)
        cells += [(i + p, j + o, k + l) for p in (0, 1) for o in (0, 1) for l in (0, 1)]
    cor = [(p, o, l) for p in (0, 1) for o in (0, 1) for l in (0, 1)]; edg = [(p, q) for p in range(8) for q in range(p + 1, 8) if sum(abs(u - v) for u, v in zip(cor[p], cor[q])) == 1]; ID, V, D1, D3 = {}, [], [], []
    for i, j, k in cells:
        g = [G[i + p, j + o, k + l] for p, o, l in cor]; sg = [q[0] < 0 for q in g]
        if all(sg) or not any(sg): continue
        x = y = z = u = w = 0.; c = 0
        for p, q in edg:
            if sg[p] != sg[q]: a, b = g[p][0], g[q][0]; t = a / (a - b); P, Q = cor[p], cor[q]; x += P[0] + (Q[0] - P[0]) * t; y += P[1] + (Q[1] - P[1]) * t; z += P[2] + (Q[2] - P[2]) * t; u += g[p][1] + (g[q][1] - g[p][1]) * t; w += min(g[p][2], .3); c += 1
        ID[i, j, k] = len(V); V.append((X0 + (i + x / c) * h, Y0 + (j + y / c) * h, Z0 + (k + z / c) * h)); D1.append(u / c); D3.append(w / c)
    F = []
    for i, j, k in ID:
        a = G[i, j, k][0] < 0
        for (p, o, l), (b1, b2) in (((1, 0, 0), ((0, 1, 0), (0, 0, 1))), ((0, 1, 0), ((0, 0, 1), (1, 0, 0))), ((0, 0, 1), ((1, 0, 0), (0, 1, 0)))):
            q = G.get((i + p, j + o, k + l))
            if q is None or (q[0] < 0) == a: continue
            c = [(i, j, k), (i - b1[0], j - b1[1], k - b1[2]), (i - b1[0] - b2[0], j - b1[1] - b2[1], k - b1[2] - b2[2]), (i - b2[0], j - b2[1], k - b2[2])]
            if all(e in ID for e in c): f = tuple(ID[e] for e in c); F.append(f if a else f[::-1])
    for _ in range(2):                                          # 每个点往邻居的平均位置靠一半，去掉鳞片一样的碎棱
        A = [[0., 0., 0., 0] for _ in V]
        for f in F:
            for p, q in ((f[0], f[1]), (f[1], f[2]), (f[2], f[3]), (f[3], f[0])): a, b = A[p], V[q]; a[0] += b[0]; a[1] += b[1]; a[2] += b[2]; a[3] += 1
        V = [(v[0] * .45 + a[0] / a[3] * .55, v[1] * .45 + a[1] / a[3] * .55, v[2] * .45 + a[2] / a[3] * .55) if a[3] else v for v, a in zip(V, A)]
    return V, F, D1, D3

# ---------- 管子：脊刺、肋骨、獠牙 ----------
def spline(P, n):
    """过这些点的圆滑曲线，P 里每个点可以带半径等别的数"""
    P = [tuple(2 * a - b for a, b in zip(P[0], P[1]))] + list(P) + [tuple(2 * a - b for a, b in zip(P[-1], P[-2]))]; O = []
    for i in range(1, len(P) - 2):
        for j in range(n + (i == len(P) - 3)): t = j / n; O.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*P[i - 1:i + 3])))
    return O
def tube(m, P, flat=1., side=(0, 0, 1), n=9, key=None):
    """沿 P=(x,y,z,半径) 的管子；flat 是另一个方向的厚薄；朝太阳的面用亮骨色"""
    R = []
    for i, p in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; t = [b[q] - a[q] for q in range(3)]; L = sq(sum(q * q for q in t)) or 1; t = [q / L for q in t]; e = [side[1] * t[2] - side[2] * t[1], side[2] * t[0] - side[0] * t[2], side[0] * t[1] - side[1] * t[0]]; L = sq(sum(q * q for q in e)) or 1; e = [q / L for q in e]; g = [t[1] * e[2] - t[2] * e[1], t[2] * e[0] - t[0] * e[2], t[0] * e[1] - t[1] * e[0]]; r = max(p[3], .001); R.append([tuple(p[q] + r * (math.cos(w) * e[q] + flat * math.sin(w) * g[q]) for q in range(3)) for w in (j * 2 * math.pi / n for j in range(n))])
    for a, b in zip(R, R[1:]):
        for j in range(n):
            v = [a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]]; u = [v[2][q] - v[0][q] for q in range(3)]; w = [v[3][q] - v[1][q] for q in range(3)]; N = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]); L = sq(sum(q * q for q in N)) or 1; s = sum(p * q for p, q in zip(N, SUN)) / L; m.add(key or ('lit' if s > .62 else 'bone' if v[0][2] > .05 else 'worn'), v, [(0, 1, 2, 3)])
    m.add(key or 'bone', R[-1], [tuple(range(n))])

# ---------- 头骨 ----------
YAW, ROLL, TIP = math.radians(20), math.radians(15), (-.80, -.27); cY, sY, cR, sR = math.cos(YAW), math.sin(YAW), math.cos(ROLL), math.sin(ROLL)
def put(u, v, w): v, w = v * cR + w * sR, w * cR - v * sR - .012 - .014 * max(0, 1 - u) ** 1.4; return TIP[0] + u * cY - v * sY, TIP[1] + u * sY + v * cY, w
WID = [(0, .034), (.06, .050), (.2, .074), (.35, .106), (.5, .142), (.62, .172), (.75, .194), (.88, .194), (1, .165)]
TOP = [(0, .040), (.05, .068), (.1, .092), (.2, .138), (.3, .184), (.4, .230), (.48, .268), (.54, .312), (.66, .345), (.74, .352), (.80, .27), (.86, .17), (1, .14)]
EDGE = [(0, -.10), (.12, -.06), (.25, -.01), (.38, .035), (.5, .066), (.6, .085), (.8, .088), (1, .07)]
PW = 1.55
def face(u, f, up=0.):
    """近侧脸上的一点：f 是从中线（0）到下颌边（1）的比例，up 是往外抬多少"""
    a, t, e = tab(u, WID), tab(u, TOP), tab(u, EDGE); return (u, -f * a - up * .7, e + (t - e) * (1 - f ** PW) ** (1 / PW) + up * .7)
def skull(m):
    body = [loft(WID, TOP, EDGE, PW)]
    body += [rod(p, q, a, b) for s in (-1, 1) for p, q, a, b in (((.02, s * .014, .036), (.20, s * .040, .146), .021, .022), ((.20, s * .040, .146), (.42, s * .064, .242), .022, .026), ((.42, s * .064, .242), (.53, s * .066, .300), .026, .032))]      # 吻背上两条长骨梁
    body += [egg((.60, 0, .325), (.115, .088, .034), .16), egg((.528, -.045, .316), (.036, .036, .026), .2), egg((.522, .04, .320), (.040, .036, .028), .2)]                                                                                             # 头顶那块亮板，前沿两个鼓包
    body += [rod((.74, 0, .27), (.86, 0, .19), .046, .034)]                                                                                                                                                                                               # 桥底下低低的脑壳
    cut = [rod((.17, .002, .120), (.25, .002, .150), .010, .024), rod((.25, .002, .150), (.38, .002, .216), .024, .033), rod((.38, .002, .216), (.495, .002, .282), .033, .020)]                       # 两条骨梁当中的深槽
    cut += [rod(face(.33, .60, -.002), face(.40, .57, -.005), .006, .014), rod(face(.40, .57, -.005), face(.482, .58, -.002), .014, .008)]
    cut += [egg(face(.578, .86), (.040, .050, .032), .5, -.7), egg(face(.556, .80), (.024, .035, .020), .6, -.7)]                                # 眼前的小窝，斜的水滴
    cut += [egg(face(.715, .56), (.060, .085, .066), .3, -.8), egg(face(.672, .74), (.046, .080, .050), -.3, -.8), egg((.715, .135, .270), (.055, .075, .060), 0, .8)]                              # 眼窝，两边都有；近侧是两个坑连成的
    cut += [egg(face(.745, .93, .0), (.050, .060, .034), -.1, -.6)]                                                                             # 眼窝底下的扁洞
    cut += [egg((.880, s * .100, .20), (.092, .066, .170), 0, s * .10) for s in (-1, 1)]                                                         # 桥下两个大空洞
    cut += [rod((.40, -.09, -.02), (.90, -.12, .0), .045, .060)]                                                                                # 上颌底下的空当
    bow = lambda P, n=4: rods(spline(P, n))
    bar = bow([(.725, 0, .350, .036), (.79, -.022, .392, .032), (.86, -.058, .402, .026), (.925, -.105, .374, .023), (.970, -.143, .300, .025), (.988, -.163, .20, .031)])                                                                                # 拱起的骨桥，近侧
    bar += bow([(.725, 0, .350, .036), (.79, .028, .386, .029), (.86, .070, .384, .023), (.925, .120, .345, .021), (.968, .153, .27, .023), (.986, .168, .18, .028)], 3)                                                                                     # 远侧
    bar += bow([(.990, -.163, .175, .036), (.91, -.196, .146, .029), (.82, -.206, .158, .023), (.785, -.190, .205, .020), (.772, -.130, .290, .022), (.742, -.05, .345, .030)], 3)                                                                            # 眼窝后面的立柱和颧骨
    bar += rods([(.985, .165, .17, .030), (.88, .195, .150, .024), (.785, .19, .185, .022), (.765, .12, .295, .022), (.745, .04, .345, .028)])
    bar += bow([(.988, -.163, .17, .032), (1.005, -.08, .150, .029), (1.005, .08, .150, .029), (.985, .165, .16, .030)], 3)                                                                                                                                   # 后脑一道横梁
    bar += bow([(.652, -.080, .318, .013), (.622, -.130, .272, .014), (.612, -.180, .195, .016), (.650, -.208, .140, .018), (.72, -.214, .118, .018), (.80, -.208, .142, .018)], 3)                                                                           # 眼窝的厚边
    bar += bow([(.632, -.176, .205, .008), (.680, -.172, .200, .010), (.735, -.186, .178, .009), (.788, -.196, .186, .012)], 3)                                                                                                                                        # 眼窝里横着的一根细骨，隔出上下两个洞
    bar += rods([(.40, -.118, .046, .013), (.47, -.138, .060, .015), (.53, -.154, .066, .018), (.60, -.172, .090, .019), (.68, -.192, .090, .018), (.77, -.204, .106, .019), (.88, -.204, .120, .022)])                                                      # 上颌的牙床，起伏
    for u, L, a in ((.405, .040, .011), (.455, .058, .014), (.512, .100, .020), (.572, .082, .017), (.622, .052, .013), (.665, .038, .011)):      # 牙
        v = -tab(u, WID) - .002; w = tab(u, EDGE) + .008; tube(m, spline([(*put(u, v, w), a), (*put(u + .008, v - .008, w - L * .55), a * .8), (*put(u + .026, v - .004, w - L), .002)], 4), 1, (0, 1, 0), 8, 'tooth')
    V, F, D1, D3 = mesh(body, cut, bar, (-.05, -.26, -.10), (1.07, .26, .45), .0070)
    W = [put(*p) for p in V]; UP = {}
    for i, (x, y, z) in enumerate(V): k = (round(x / .008), round(y / .008)); UP[k] = max(UP.get(k, (-1, 0)), (z, i))
    crack = [[(.535, .02), (.565, .0), (.585, .02), (.62, .008), (.655, .03)], [(.55, -.03), (.575, -.045), (.60, -.03), (.625, -.036)], [(.60, .05), (.615, .03), (.64, .045)]]
    crack += [[(.505, -.098), (.525, -.108), (.55, -.100), (.575, -.108)], [(.36, -.108), (.40, -.112), (.43, -.106)], [(.68, -.03), (.70, -.012), (.715, .012)]]
    for P, w in [(P, .0032) for P in crack] + [([(.505 + i * .0125, -.074 + .006 * (-1) ** i + i * .0008) for i in range(13)], .0056)]:      # 裂纹：细黑线贴在骨面上；最后一条是额骨边上锯齿一样的骨缝
        Q = []
        for (a, b), (c, d) in zip(P, P[1:]):
            n = max(1, int(math.hypot(c - a, d - b) / .008))
            for i in range(n):
                q = UP.get((round((a + (c - a) * i / n) / .008), round((b + (d - b) * i / n) / .008)))
                if q and (not Q or abs(W[q[1]][2] - Q[-1][2]) < .010): Q.append((*W[q[1]][:2], W[q[1]][2] + .0005, w * (.6 + .4 * math.sin(math.pi * (len(Q) + 1) / 14))))
        if len(Q) > 2: tube(m, Q, 1, (0, 0, 1), 5, 'crack')
    out = {}
    for f in F:
        a, b, c, d = (W[i] for i in f); ux, uy, uz = c[0] - a[0], c[1] - a[1], c[2] - a[2]; vx, vy, vz = d[0] - b[0], d[1] - b[1], d[2] - b[2]; nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx; L = sq(nx * nx + ny * ny + nz * nz) or 1; s = (nx * SUN[0] + ny * SUN[1] + nz * SUN[2]) / L; nz /= L; x, y, z = V[f[0]]; d1 = sum(D1[i] for i in f) / 4; d3 = sum(D3[i] for i in f) / 4; hz = a[2]; q = wob(x * .8, y * .8, z * .8)
        deep = d1 < (-.008 if x < .5 else -.016) or (.17 < x < .49 and abs(y) < .026 and d1 < -.002) or (.77 < x < .985 and abs(y) < .16 and z < .27); g = hz + .022 * q - .05 * max(0, .5 - x)
        k = 'hole' if deep and d3 > .005 else 'dust' if g < .035 else 'stain' if g < .07 else 'worn' if g < .12 or q > .95 else 'lit' if s > .80 + .05 * q and hz > .2 else 'bone'
        out.setdefault(k, []).append(f)
    for k, fs in out.items(): ix = {}; [ix.setdefault(i, len(ix)) for f in fs for i in f]; m.add(k, [W[i] for i in ix], [tuple(ix[i] for i in f) for f in fs])

# ---------- 脊背 ----------
BACK = spline([(.11, .125, .165), (.23, .140, .170), (.40, .130, .145), (.56, .065, .105), (.70, -.05, .062), (.82, -.20, .024), (.90, -.38, -.012)], 14)          # 脊背走的线
def along(d):
    """沿脊背走 d 远：位置和朝向"""
    for p, q in zip(BACK, BACK[1:]):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if d <= L: t = d / L; return [a + (b - a) * t for a, b in zip(p, q)], ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        d -= L
    return list(q), ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
LEN = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(BACK, BACK[1:]))
def neck(m):
    """骨桥底下露出来的三四节颈椎：圆圆的小疙瘩"""
    for u, h in ((.875, .050), (.912, .056), (.949, .052), (.984, .050)):
        q = [put(u, v, w) for v, w in ((-.050, .118), (-.024, .160), (.024, .160), (.050, .118))]; tube(m, [(*a, b) for a, b in zip(q, (.008, .017, .017, .008))], 1, (0, 0, 1), 8, 'worn'); a, b, c, d = put(u, 0, .02), put(u, 0, .155), put(u + .010, 0, .155 + h * .6), put(u + .026, 0, .155 + h); tube(m, [(*a, .022), (*b, .019), (*c, .0155), (*d, .009)], .6, (-sY, cY, 0), 8, 'worn')
def spine(m, r):
    d = .0; S = [.045, .055, .06, .11, .175, .205, .195, .165, .110, .140, .128, .116, .104, .092, .080, .069, .059, .050, .042, .034]
    for i, h in enumerate(S):
        (x, y, z), (tx, ty) = along(d); w = .016 if i < 3 else .0165 * (.4 + .6 * min(1, h / .14)); nx, ny = -ty, tx; k = r.uniform(.94, 1.06); h *= r.uniform(.94, 1.05); b = .30 * h * k; z -= .02; lean = r.uniform(-.03, .03)
        tube(m, spline([(x - .006 * tx, y - .006 * ty, z - .04, w * 1.45), (x + tx * b * .10, y + ty * b * .10, z + h * .30, w * 1.05), (x + tx * b * .65 + nx * lean * h, y + ty * b * .65 + ny * lean * h, z + h * .75, w), (x + tx * b * 1.75 + nx * lean * h * 2, y + ty * b * 1.75 + ny * lean * h * 2, z + h * 1.04, w * .42)], 5), .55, (nx, ny, 0), 8)
        s = .019 * (.5 + .5 * min(1, h / .1)); tube(m, [(x - nx * .040, y - ny * .040, z - .022, s * .4), (x - nx * .02, y - ny * .02, z + .006, s), (x + nx * .02, y + ny * .02, z + .006, s), (x + nx * .040, y + ny * .040, z - .022, s * .4)], 1, (0, 0, 1), 7)          # 椎骨
        d += .036 if i < 3 else (LEN - .108) / (len(S) - 3)
RIB = ((.170, -1, .21, .95), (.232, -1, .27, 0), (.294, -1, .29, .95), (.356, -1, .28, .60), (.418, -1, .26, .92), (.480, -1, .23, 0), (.542, -1, .19, .90), (.604, -1, .15, .65), (.232, 1, .20, .7), (.325, 1, .24, 0), (.418, 1, .21, .9), (.511, 1, .17, .6), (.604, 1, .13, 0))      # 从脊背哪里长出来、哪一侧、多长、露到几成（0 是整根埋着，只把土顶起一道垄）
def ribline(d, s, L, n=14):
    (x, y, z), (tx, ty) = along(d); nx, ny = -ty * s, tx * s; return [(x + nx * o + tx * b * t * t, y + ny * o + ty * b * t * t, t) for t in (j / n for j in range(n + 1)) for o in (.02 + L * t * (1 - .12 * t),) for b in (.10 if s > 0 else .035,)]
RIBS = [(ribline(d, s, L), b) for d, s, L, b in RIB]
def ribs(m, r):
    """半埋的肋骨：从椎骨边上出来，拱起一点，再扎回土里；有几根中间被土盖住一截"""
    for i, (P, b) in enumerate(RIBS):
        if not b: continue
        Q = []
        for x, y, t in P:
            if t <= b + .12: rr = .0125 * (1 - .42 * t); e = max(0, (t - b) / .12); up = .018 * math.sin(math.pi * min(1, t / b)) - .030 * e; up -= .034 * math.exp(-((t - .52) / .07) ** 2) if i in (2, 6) else 0; Q.append((x, y, dirt(x, y, 0) + up, rr))
        tube(m, spline(Q, 2), 1, (P[1][0] - P[0][0], P[1][1] - P[0][1], 0), 7)

# ---------- 土 ----------
BK = BACK[::4]; SK = [(put(u / 12, 0, 0)[:2], u / 12) for u in range(13)]
def dirt(x, y, rough=1):
    """骨头根上堆的土有多高，外面是负的（埋到地面以下）"""
    b, z = 9, 0
    for p, q in zip(BK, BK[1:]):
        dx, dy = q[0] - p[0], q[1] - p[1]; s = max(0, min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / (dx * dx + dy * dy))); g = math.hypot(x - p[0] - s * dx, y - p[1] - s * dy)
        if g < b: b, z = g, p[2] + (q[2] - p[2]) * s
    wd = .080 + max(z, 0) * 1.12; a = (z + .012) * math.exp(-(b / wd) ** 2)
    e, u, sd = 9, 0, 0
    for (p, t), (q, _) in zip(SK, SK[1:]):
        dx, dy = q[0] - p[0], q[1] - p[1]; L = dx * dx + dy * dy; s = max(0, min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / L)); g = math.hypot(x - p[0] - s * dx, y - p[1] - s * dy)
        if g < e: e, u, sd = g, t + s / 12, (y - p[1]) * dx - (x - p[0]) * dy
    o = max(0, e - tab(u, WID) * .9); c = tab(u, [(0, .022), (.10, .046), (.26, .062), (.40, .046), (.60, .034), (.78, .070), (.9, .13), (1, .165)]) if sd < 0 else tab(u, [(0, .05), (.2, .09), (.5, .12), (.8, .14), (1, .15)]); c *= math.exp(-(o / (.10 if sd < 0 else .13)) ** 2)
    f = max(a, c) + .35 * min(a, c); X, Y = x - TIP[0], y - TIP[1]; U = X * cY + Y * sY; g = (tab(U, WID) - .045 - abs(Y * cY - X * sY - .03)) / .05
    if .45 < U < .98 and g > 0: g = min(1, g, (U - .45) / .06, (.98 - U) / .04); f -= max(0, f - .05) * g          # 头骨里面是空的，土陷下去
    f += rough * (.010 * math.sin(x * 19 + 2 * math.sin(y * 13)) * math.sin(y * 23 + 1.5 * math.sin(x * 11)) + .004 * math.sin(x * 47 - y * 31 + 2 * math.sin(y * 29))) * min(1, f / .05); return f - .012 if f > .012 else -.07 * math.log(.012 / max(f, 1e-6))
def ground(m):
    h = .0125; N = int(1.2 / h); lines = [P for P, _ in RIBS]; H = {}
    for i in range(-N, N + 1):
        for j in range(-N, N + 1):
            H[i, j] = dirt(i * h, j * h)
    for P in lines:                                                                 # 土底下的肋骨把土顶出一道道浅垄
        for x, y, t in spline(P, 2):
            I, J = round(x / h), round(y / h)
            for a in range(-3, 4):
                for b in range(-3, 4):
                    k = (I + a, J + b)
                    if k in H and H[k] > .004: g = math.hypot(k[0] * h - x, k[1] * h - y) / .017; H[k] = max(H[k], dirt(k[0] * h, k[1] * h) + .012 * math.exp(-g * g) * min(1, 6 * t, 4 * (1.02 - t)))
    P = {k: (k[0] * h, k[1] * h, max(z, -.3)) for k, z in H.items()}; Q = [q for i, j in H for q in (((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)),) if all(k in H for k in q) and max(H[k] for k in q) > -.28]; out = {}
    for q in Q: x, y = P[q[0]][0] - TIP[0], P[q[0]][1] - TIP[1]; u, v = x * cY + y * sY, y * cY - x * sY - .03; out.setdefault('hole' if .3 < u < .97 and abs(v) < tab(u, WID) - .03 else 'soil', []).append(q)
    for k, Q in out.items(): ix = {}; [ix.setdefault(p, len(ix)) for q in Q for p in q]; m.add(k, [P[p] for p in ix], [tuple(ix[p] for p in q) for q in Q])

def tusks(m):
    tube(m, spline([(-.905, -.335, -.30, .034), (-.905, -.335, -.02, .033), (-.925, -.330, .060, .029), (-.955, -.315, .130, .019), (-.968, -.300, .185, .005)], 6), .8, (.3, 1, 0), 10)
    tube(m, spline([(-.865, -.262, -.30, .027), (-.862, -.262, -.02, .026), (-.850, -.258, .045, .021), (-.828, -.250, .092, .013), (-.806, -.243, .125, .004)], 6), .8, (.3, 1, 0), 10)
    x, y, w, d, h = -.846, -.335, .034, .030, .120
    for i in (-1, 1):
        for j in (-1, 1): m.box('wood', x + i * w / 2, y + j * d / 2, -.3, .009, .009, .3 + h + .012 * (i + j > 0))
    for z in (.018, .050, .082, .112): m.box('wood', x, y - d / 2, z, w + .014, .008, .008); m.box('wood', x + w / 2, y, z, .008, d + .014, .008); m.box('wood', x - w / 2, y, z, .008, d + .014, .008); m.box('wood', x, y + d / 2, z, w + .014, .008, .008)
def rocks(m, r):
    """风蚀岩柱：三三两两的细高石柱，腰上被风掏进去，头重脚轻，朝风的一面斜着削"""
    for x, y, S in ((-.42, .40, 1), (.60, .42, .8)):
        for dx, dy, R, H in ((0, 0, .036, .165), (.105, .045, .026, .105), (-.090, .030, .022, .070), (.045, -.080, .019, .045)):
            X, Y, R, H, n = x + dx * S, y + dy * S, R * S, H * S, 14; f0, f1, tx, ty = r.uniform(0, 6), r.uniform(0, 6), r.uniform(-.12, .12), r.uniform(-.10, .10); prof = [(-.3, 2.6), (-.01, 2.4), (.05, 1.75), (.14, 1.25), (.27, .95), (.40, .80), (.50, .78), (.55, 1.02), (.66, 1.12), (.72, .98), (.76, 1.12), (.88, 1.10), (.96, .90), (1, .55)]; L = []
            for z, w in prof: w *= r.uniform(.94, 1.06); L.append([(X + tx * max(z, 0) * H * 2 + R * w * (1.12 + .20 * math.sin(2 * t + f0) + .12 * math.sin(3 * t + f1 + z * 2) + .06 * math.sin(7 * t + z * 9)) * math.cos(t), Y + ty * max(z, 0) * H * 2 + R * w * (.92 + .18 * math.sin(2 * t + f1) + .10 * math.sin(5 * t + f0 + z * 3)) * math.sin(t), z * H + (R * .35 * math.cos(t - f0) * max(0, z - .5) if z > 0 else 0) if z > 0 else z) for t in (j * 2 * math.pi / n for j in range(n))])
            for i, (a, b) in enumerate(zip(L, L[1:])): m.add('soil' if i < 3 else 'rock2' if i in (5, 6, 9) else 'rock', a + b, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)])
            m.add('rock', L[-1], [tuple(range(n))])

def build(m):
    r = random.Random(38); skull(m); neck(m); spine(m, r); ribs(m, r); ground(m); tusks(m); rocks(m, r)

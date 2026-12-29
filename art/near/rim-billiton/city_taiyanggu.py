"""太阳谷：山谷里深不见底的源石矿坑，北边和西北边是高墙围住的太阳谷机械工业厂区，东北一座上窄下宽的梯形大厂房、背后斜刺出两根源石尖刺，东边一座带肋条的长拱棚，西边发黑的矿渣山，东南停着工业舰船，正南是击球场。
白天外景没有官方图：厂区的形状照夜景 Avg_bg_76_g7_deckbright 的中景，岩壁照 Avg_76_i04，矮棚和矿渣堆照设定集 5_200，其余来自剧情和设定集的文字。
坑壁、坑沿自带：坑口半径约 .44，坑底 z=-.495，坑沿盖到 .52 以外。坑心往北偏，朝镜头的北壁陡、看不见的南壁缓，坑底才露得出来。"""
from citykit import *
MAT = {
    # 坑：越往下越暗
    'w0': ('#8a6350', .95, 0), 'w0a': ('#9b745e', .95, 0), 'w0b': ('#7a5342', .95, 0), 'w1': ('#71503f', .95, 0), 'w1a': ('#826150', .95, 0), 'w1b': ('#614336', .95, 0),
    'w2': ('#493730', .95, 0), 'w2a': ('#57423a', .95, 0), 'w2b': ('#3d2d28', .95, 0), 'w3': ('#2b2626', 1, 0), 'w3a': ('#363030', 1, 0), 'w3b': ('#232020', 1, 0), 'heat': ('#7a3d20', .95, .55),
    'b0': ('#c3aa95', .9, 0), 'b0a': ('#b59b86', .9, 0), 'b1': ('#b89a82', .9, .03), 'b1a': ('#aa8b74', .9, .03), 'b2': ('#957b6a', .95, .04), 'b2a': ('#866d5e', .95, .04), 'b3': ('#6b5a50', 1, .04), 'b3a': ('#5e4e46', 1, .04),
    'talus': ('#94705c', .95, 0), 'talus2': ('#795848', .95, 0), 'ember': ('#c4621f', .9, 1.15), 'ember2': ('#7a3a1c', .95, .45), 'ember3': ('#4a2a1f', 1, .16),
    'rim': ('#9b7562', .9, 0), 'rim2': ('#8a644f', .9, 0), 'rim3': ('#a98571', .9, 0), 'road': ('#ab8a76', .9, 0), 'yard': ('#a88a70', .9, 0), 'bank': ('#74503f', .95, 0),
    # 厂房
    'wall': ('#7d6a58', .8, 0), 'pil': ('#988470', .8, 0), 'iron': ('#565b61', .7, 0), 'iron2': ('#43474e', .7, 0), 'iron3': ('#33363c', .7, 0), 'ironp': ('#737a80', .7, 0), 'dark': ('#211e20', 1, 0), 'glass': ('#34414e', .45, 0),
    'cwall': ('#6e675f', .85, 0), 'cwall2': ('#5c5650', .85, 0), 'cap': ('#c2b299', .8, 0), 'cpil': ('#8a8175', .85, 0),
    'r1': ('#c4b196', .75, 0), 'r2': ('#b19d83', .75, 0), 'r3': ('#a9a69e', .7, 0), 'r4': ('#8d8f8e', .7, 0), 'r5': ('#94614a', .8, 0), 'r6': ('#7a4d3b', .8, 0), 'r7': ('#d0c0a6', .75, 0),
    'tz': ('#76503f', .8, 0), 'tz2': ('#805c4b', .8, 0), 'tz3': ('#6a4737', .8, 0), 'tz4': ('#92705f', .8, 0), 'tztop': ('#b59a87', .8, 0),
    'rib': ('#93a0a5', .65, 0), 'shell': ('#5c6a74', .7, 0), 'shell2': ('#6b7982', .7, 0), 'shell3': ('#4e5962', .7, 0),
    'h1': ('#7a5f4c', .85, 0), 'h2': ('#6a4636', .85, 0), 'h3': ('#5a5650', .85, 0),
    # 黑的
    'slag': ('#383739', 1, 0), 'slag2': ('#454142', 1, 0), 'slag3': ('#2c2b2e', 1, 0), 'slag4': ('#544944', 1, 0), 'ore': ('#2b2b31', .45, 0), 'ore2': ('#3a3b44', .4, 0), 'ore3': ('#1f1f24', .5, 0), 'ore4': ('#585a66', .4, 0),
    # 船、机械
    'hull': ('#4a5058', .65, 0), 'hull2': ('#383c43', .7, 0), 'deck': ('#a89d8d', .75, 0), 'deck2': ('#8f867a', .75, 0), 'hot': ('#cd5926', .7, 0), 'hot2': ('#96492b', .75, 0), 'tread': ('#26262a', .9, 0), 'hub': ('#8f8272', .7, 0), 'drum': ('#b99a78', .7, 0), 'drum2': ('#9a8069', .7, 0),
    'yellow': ('#b99840', .65, 0), 'pale': ('#e2d6c0', .7, 0), 'clay': ('#6b3527', .95, 0), 'clay2': ('#784132', .95, 0), 'line': ('#c9b8a2', .85, 0), 'glow': ('#ffbe72', .7, 2.0)}
TAU = 2 * math.pi; rad = math.radians

# 坑外地面离坑沿多高（从本国 ground.npz 每 0.2 取一点，第一行是 y=-1）。只用来让外圈的矮房、墙脚坐在地上
GZ = [(-.35, -.35, -.36, -.38, -.31, -.15, -.08, -.12, -.09, -.12, -.26), (-.40, -.41, -.24, -.09, -.02, 0, 0, .02, .03, .03, -.08), (-.41, -.30, -.08, 0, .02, .01, .01, .01, .02, .03, -.08), (-.42, -.14, -.01, 0, 0, 0, 0, .01, .01, -.06, -.07), (-.26, -.04, 0, 0, 0, 0, 0, 0, .01, .02, -.10), (-.19, -.02, 0, 0, 0, 0, 0, 0, .01, 0, -.06),
      (-.22, -.04, 0, 0, 0, 0, 0, 0, .01, -.01, -.08), (-.27, -.11, 0, 0, 0, 0, 0, 0, 0, -.09, -.22), (-.38, -.29, -.06, 0, 0, 0, 0, 0, -.05, -.18, -.24), (-.35, -.35, -.28, -.09, -.03, -.02, -.03, -.09, -.18, -.24, -.26), (-.32, -.35, -.37, -.25, -.18, -.17, -.19, -.23, -.24, -.24, -.25)]
def gz(x, y):
    u, v = min(max((x + 1) * 5, 0), 9.999), min(max((y + 1) * 5, 0), 9.999); i, j = int(u), int(v); a, b = u - i, v - j
    return (GZ[j][i] * (1 - a) + GZ[j][i + 1] * a) * (1 - b) + (GZ[j + 1][i] * (1 - a) + GZ[j + 1][i + 1] * a) * b

# ---------- 通用造型 ----------
def V3(p, q): return (q[0] - p[0], q[1] - p[1], q[2] - p[2])
def nrm(v): l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1; return (v[0] / l, v[1] / l, v[2] / l)
def crs(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def lerp(p, q, t): return tuple(a + (b - a) * t for a, b in zip(p, q))
def pick(r, pal): return r.choices([k for k, _ in pal], [w for _, w in pal])[0]
def frame(x, y, a=0): ca, sa = math.cos(a), math.sin(a); return lambda u, v, z=0: (x + ca * u - sa * v, y + sa * u + ca * v, z)
def bx(m, k, F, u0, u1, v0, v1, z0, z1): m.prism(k, [F(u, v)[:2] for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], z0, z1)
def bar(m, k, p, q, w, h=None):
    """任意方向的方杆，两端是中心点"""
    h = h or w; u = nrm(V3(p, q)); s = (1, 0, 0) if abs(u[2]) > .96 else nrm(crs(u, (0, 0, 1))); t = crs(s, u)
    c = [tuple(o[i] + s[i] * a * w / 2 + t[i] * b * h / 2 for i in range(3)) for o in (p, q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.add(k, c, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])
def lathe(m, k, x, y, prof, n=14):
    """(半径, 高) 的轮廓转一圈，顶上封口"""
    v = [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n), z) for r, z in prof for i in range(n)]
    m.add(k, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)] + [tuple((len(prof) - 1) * n + j for j in range(n))])
def cyl(m, k, p, q, r, n=12, cap=None):
    """横着的圆筒；cap 给两头换材质"""
    u = nrm(V3(p, q)); s = nrm(crs(u, (0, 0, 1))) if abs(u[2]) < .9 else (1, 0, 0); t = crs(s, u); v = [tuple(o[i] + r * (s[i] * math.cos(a) + t[i] * math.sin(a)) for i in range(3)) for o in (p, q) for a in [TAU * j / n for j in range(n)]]
    m.add(k, v, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]); m.add(cap or k, v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))])
def truss(m, k, p, q, w, w1=None, b=.009, n=5):
    """桁架：四根弦杆加之字斜杆，w 起头宽、w1 末端宽"""
    w1 = w1 or w; u = nrm(V3(p, q)); s = (1, 0, 0) if abs(u[2]) > .96 else nrm(crs(u, (0, 0, 1))); t = crs(s, u); C = lambda f, a, c: tuple(p[i] + (q[i] - p[i]) * f + (s[i] * a + t[i] * c) * (w + (w1 - w) * f) / 2 for i in range(3)); K = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for a in K: bar(m, k, C(0, *a), C(1, *a), b * 1.15)
    for i in range(n):
        for j in range(4): a, c = K[j], K[(j + 1) % 4]; a, c = (a, c) if (i + j) % 2 else (c, a); bar(m, k, C(i / n, *a), C((i + 1) / n, *c), b * .8)
def face(m, k, A, B, C, D, s0, s1, t0, t1, o=.004):
    """贴在任意四边形 ABCD（A 左下 B 右下 C 右上 D 左上）上的一块薄板；s 横、t 竖，o 凸出多少"""
    P = lambda s, t: lerp(lerp(A, B, s), lerp(D, C, s), t); n = nrm(crs(V3(A, B), V3(A, D))); q = [P(s0, t0), P(s1, t0), P(s1, t1), P(s0, t1)]; v = q + [tuple(p[i] + n[i] * o for i in range(3)) for p in q]
    m.add(k, v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def panels(m, r, A, B, C, D, nu, nv, pal, p=.4, o=.003):
    """屋面、墙面上一块块深浅不一的钢板"""
    for i in range(nu):
        for j in range(nv):
            if r.random() < p: L = r.choice((1, 1, 2)); face(m, pick(r, pal), A, B, C, D, i / nu + .004, min(1, (i + L) / nu) - .004, j / nv + .01, (j + 1) / nv - .01, o * r.uniform(.6, 1.3))
def kink(r, step, amp):
    """一圈折线噪声：角度 → 值，折点之间直着连，岩面就是一块块平面"""
    k = []; a = 0
    while a < TAU - step * .5: k.append((a, r.uniform(-amp, amp))); a += step * r.uniform(.6, 1.5)
    k.append((TAU, k[0][1]));
    def f(a):
        a %= TAU
        lo, hi = 0, len(k) - 1
        while hi - lo > 1: mid = (lo + hi) // 2; lo, hi = (mid, hi) if k[mid][0] <= a else (lo, mid)
        (x0, y0), (x1, y1) = k[lo], k[hi]; return y0 + (y1 - y0) * (a - x0) / (x1 - x0)
    return f
def wave(r, amp, ks=(2, 3, 5)): w = [(k, r.uniform(0, TAU), amp / (1 + i * .7)) for i, k in enumerate(ks)]; return lambda a: sum(c * math.sin(k * a + p) for k, p, c in w)
def boulder(m, k, r, x, y, z, s): m.prism(k, [(px + r.uniform(-.2, .2) * s, py + r.uniform(-.2, .2) * s) for px, py in poly(5, s, r.uniform(0, 1), x, y)], z - s, z + s * r.uniform(.5, 1.1), r.uniform(.4, .75))

# ---------- 矿坑 ----------
LV = [(-.100, .042), (-.200, .043), (-.300, .040), (-.400, .036)]; ZF = -.495; CF = (-.015, .085); RAMP = (rad(-58), rad(300), .050)          # 台阶(高, 台面宽)；坑底；坑底中心；车道(起点角, 走多少度, 宽)
SLIDE = [(rad(153), rad(16), 0, 2), (rad(33), rad(9), 0, 1)]          # 塌方(角度, 半宽, 从第几级, 到第几级)
def runs(r, N, lo, hi, pal):
    """一圈上一段段长短不一的材质，岩层就是横着走的"""
    o = []
    while len(o) < N: o += [pick(r, pal)] * r.randint(lo, hi)
    return o[:N]
def pit(m):
    r = random.Random(41); N = 432; sm, so = wave(r, .010), wave(r, .014, (2, 3, 7)); km, ko, kf = kink(r, .16, .010), kink(r, .10, .018), kink(r, .24, .022); KE = [kink(r, .13, .008) for _ in range(6)]; KC = [kink(r, .09, .0045) for _ in range(6)]; KW = [[kink(r, .085, .006) for _ in range(3)] for _ in range(6)]; WW = [wave(r, .28, (2, 3, 5)) for _ in range(6)]
    def mouth(a):
        q = .432 + sm(a) + km(a) + .030 * max(0, -math.sin(a)) ** 2 + .008 * max(0, math.sin(a))
        for c, w, i, j in SLIDE:
            d = (a - c + math.pi) % TAU - math.pi
            if i == 0 and abs(d) < w: q += .020 * math.cos(d / w * math.pi / 2)
        return q
    def column(a):
        M_ = mouth(a); RF = .155 + kf(a) * .6; q = ((a - RAMP[0]) % TAU) / RAMP[1]; J = [(z, w * (1 + WW[i](a)), i) for i, (z, w) in enumerate(LV)]; J.append((ZF * q, RAMP[2], 5) if q < 1 else (ZF + .002, .001, 5)); J.sort(key=lambda t: -t[0])
        rows = [(0., 0., 0., 'top')]; u = z = 0.; B = .18
        for zj, w, i in J:
            d = z - zj; s = min(1, d / .05); e = KE[i](a) * .5
            for t, q_ in ((.36, 0), (.70, 1)): rows.append((u + B * d * t, z - d * t, KW[i][q_](a) * s, 'w'))
            u += B * d; z = zj; rows.append((u, z, e * s, 'w')); u += w; rows.append((u, z - .003, e + KC[i](a) * min(1, w / .03), 'r' if i == 5 else 'b'))
        d = z - ZF
        for t in (.36, .70, 1): rows.append((u + B * d * t, z - d * t, 0, 'w'))
        T = u + B * d
        for c, w, i, j in SLIDE:                                                    # 塌方：这一段的台阶埋进一道斜坡
            e = abs((a - c + math.pi) % TAU - math.pi) / w
            if e < 1:
                z0, z1 = 0 if i == 0 else LV[i - 1][0], LV[j - 1][0]; k = min(1, (1 - e) * 3.2); u0 = max([q[0] for q in rows if q[1] >= z0 - .004] or [0]); u1 = max(q[0] for q in rows if q[1] >= z1 - .004); rows = [(q[0] + (u0 + (u1 - u0) * (z0 - q[1]) / (z0 - z1) - q[0]) * k, q[1], q[2] * (1 - k * .5), 't' if k > .55 and q[1] < z0 - .004 else q[3]) if z1 - .004 <= q[1] <= z0 + .004 else q for q in rows]
        ca, sa = math.cos(a), math.sin(a); o = []
        for u_, z_, dr, t in rows: f = u_ / T; R = M_ + (RF - M_) * f + dr; o.append((CF[0] * f + R * ca, CF[1] * f + R * sa, z_, t))
        return o, M_
    C = [column(TAU * i / N) for i in range(N)]; K = len(C[0][0]); faces = {}; TW = [runs(r, N, 4, 26, [('', 5), ('a', 2.4 if j % 4 == 1 else 1), ('b', 2.4 if j % 4 == 2 else 1)]) for j in range(K)]; TB = [runs(r, N, 12, 40, [('', 3), ('a', 1)]) for j in range(K)]
    for i in range(N):
        A, B = C[i][0], C[(i + 1) % N][0]
        for j in range(K - 1):
            a, b, c, d = A[j], A[j + 1], B[j + 1], B[j]; t = b[3]; z = (a[2] + b[2]) / 2; q = -z / .495 + .035 * math.sin(i / N * 44) + .02 * math.sin(i / N * 97 + 2); lv = min(3, max(0, int(q * 4.2)))
            if t == 'w': k = 'heat' if j == K - 2 and .2 < i / N < .56 else 'w' + str(lv) + TW[j][i]
            elif t == 't': h = TW[j][i]; k = ('talus' if h != 'a' else 'b0a') if q < .3 else ('talus2' if h != 'b' else 'w1') if q < .62 else 'w2a'
            else: lb = min(3, max(0, int(-b[2] / .495 * 4.6 - .72))); k = 'b' + str(lb) + ('' if t == 'r' else TB[j][i])
            faces.setdefault(k, []).append([a[:3], b[:3], c[:3], d[:3]])
    for k, F in faces.items(): m.add(k, [p for f in F for p in f], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(F))])
    # 坑底：暗岩，靠里一片暗红的热气源
    m.add('w3b', [(*c[0][-1][:2], ZF + .001) for c in C], [tuple(range(N))]); e = kink(r, .5, .3); g = lambda k, R, z: m.add(k, [(CF[0] - .02 + R * (1 + e(TAU * i / 40)) * math.cos(TAU * i / 40), CF[1] + .095 + R * .50 * (1 + e(TAU * i / 40)) * math.sin(TAU * i / 40), ZF + z) for i in range(40)], [tuple(range(40))]); g('ember3', .118, .003); g('ember2', .085, .005); g('ember', .054, .007)
    for _ in range(16): a = r.uniform(0, TAU); q = r.uniform(.07, .14); boulder(m, r.choice(('w3', 'w3a', 'ore')), r, CF[0] + q * math.cos(a), CF[1] + q * math.sin(a), ZF + .006, r.uniform(.008, .016))
    # 坑沿：压实的硬地，往外慢慢斜下去接地形，不起台
    out = lambda a: max(.532, .548 + so(a) + ko(a)); rows = [(0, .0), (.006, .012), (.022, .021), (.36, .022), (.80, .021), (1, .015)]; R = []; RT = [runs(r, N, 14, 60, [('rim', 5), ('rim3' if j in (2, 3) else 'rim2', 3)]) for j in range(8)]
    for i in range(N):
        a = TAU * i / N; M_, O = C[i][1], out(a); q = [(M_ + (f if f < .1 else (O - M_) * f), z) for f, z in rows] + [(O + .05, -.012), (O + .06, -.3)]; R.append([(x * math.cos(a), x * math.sin(a), z) for x, z in q])
    F = {}
    for i in range(N):
        for j in range(7): F.setdefault('bank' if j == 6 else 'rim2' if j == 5 else RT[j][i], []).append([R[i][j], R[(i + 1) % N][j], R[(i + 1) % N][j + 1], R[i][j + 1]])
    for k, Q in F.items(): m.add(k, [p for f in Q for p in f], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(Q))])
    for _ in range(46): a = r.uniform(rad(170), rad(400)); q = out(a) + r.uniform(-.03, .06); boulder(m, r.choice(('rim2', 'bank', 'bank', 'talus2')), r, q * math.cos(a), q * math.sin(a), .008, r.uniform(.006, .015))
    # 塌方上的碎石
    at = lambda a, j, f=.5: lerp(C[int((a % TAU) / TAU * N) % N][0][j][:3], C[int((a % TAU) / TAU * N) % N][0][j + 1][:3], f)
    for c, w, i, j in SLIDE:
        for _ in range(15 if w > .2 else 8): a = c + r.uniform(-1, 1) * w * .9; p = at(a, r.randint(3, 12), r.random()); boulder(m, r.choice(('b0', 'w0a', 'b1', 'talus2')) if p[2] > -.24 else r.choice(('w1a', 'b2')), r, p[0], p[1], p[2] - .002, r.uniform(.006, .015))
    return C, N
def bench_at(C, N, a, lv):
    """第 lv 级台面在角度 a 的中点"""
    c = C[int((a % TAU) / TAU * N) % N][0]; z = LV[lv][0]; q = [p for p in c if abs(p[2] - z) < .006]; return (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q), z)
def ramp_at(C, N, t):
    a = RAMP[0] + RAMP[1] * t; c = C[int((a % TAU) / TAU * N) % N][0]; z = ZF * t; q = [p for p in c if abs(p[2] - z) < .006]; return (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q), z), a
def derrick(m, x, y, z, h, lean, k='yellow'):
    """台阶上的小吊机：一根柱、一根斜臂、一个机房"""
    m.box('iron2', x, y, z, .034, .026, .024); bar(m, k, (x, y, z), (x, y, z + h * .6), .012); q = (x + math.cos(lean) * h * .75, y + math.sin(lean) * h * .75, z + h); bar(m, k, (x, y, z + h * .35), q, .012); bar(m, 'dark', q, (q[0], q[1], z - .01), .005)
def pitgear(m, C, N):
    for a, lv, h, l in ((58, 0, .11, 250), (112, 1, .10, 285), (178, 0, .11, 350), (8, 1, .10, 190), (84, 2, .09, 270)): p = bench_at(C, N, rad(a), lv); derrick(m, *p, h, rad(l))
    for t in (.16, .30, .345, .52, .66): (x, y, z), a = ramp_at(C, N, t); d = a + math.pi / 2; m.box('hot', x, y, z + .004, .030, .018, .012, d); m.box('drum', x - .003 * math.cos(d), y - .003 * math.sin(d), z + .014, .020, .018, .006, d)

# ---------- 厂房 ----------
RP = [('r1', 4), ('r2', 3.4), ('r3', 2.2), ('r4', 2), ('r5', 1.8), ('r6', .8), ('r7', 1.3), ('hot2', .7)]
def shell(m, r, F, w, d, h, k, p, step=.05, win=.10):
    """一栋厂房的墙：底下实墙，南面和东面一排壁柱、一道横窗带、几个大门洞"""
    W, D = w / 2, d / 2; bx(m, k, F, -W, W, -D, D, -.3, h); n = max(2, round(w / step)); g = w / n; zt = h - .012
    bx(m, p, F, -W - .005, W + .005, -D - .007, D + .007, h - .012, h)
    for i in range(n + 1): u = -W + i * g; bx(m, p, F, u - .007, u + .007, -D - .009, -D, -.05, zt)
    for i in range(n):
        u0, u1 = -W + i * g + .011, -W + (i + 1) * g - .011; q = r.random()
        if q < .22: bx(m, 'dark', F, u0, u1, -D - .003, -D, 0, h * .42)
        elif q > .84: bx(m, 'hot2' if q > .93 else 'r5', F, u0, u1, -D - .004, -D, h * .12, h * .5)
        if h > .1: bx(m, 'glow' if r.random() < win * .5 else 'dark' if q > .3 else 'glass', F, u0, u1, -D - .003, -D, h * .60, h * .60 + .018)
    n = max(1, round(d / step)); g = d / n
    for i in range(n + 1): v = -D + i * g; bx(m, p, F, W, W + .009, v - .007, v + .007, -.05, zt)
def hall(m, r, x, y, w, d, h, kind, k='wall', p='pil', a=0, t=.034, roof='r1', win=.10):
    F = frame(x, y, a); W, D = w / 2 + .008, d / 2 + .010; shell(m, r, F, w, d, h, k, p, win=win); q = lambda u, v, z: F(u, v, z)
    if kind == 'sawx':                                                              # 锯齿天窗，一齿一齿从西往东，正面看得见锯齿的边
        n = max(2, round(w / .062)); g = 2 * W / n
        for i in range(n):
            u0, u1 = -W + i * g, -W + (i + 1) * g; A, B, C, E = q(u0, -D, h + t), q(u1, -D, h + .003), q(u1, D, h + .003), q(u0, D, h + t); m.add(pick(r, [(roof, 5), ('r1', 3), ('r2', 2)]), [A, B, C, E], [(0, 1, 2, 3)]); m.add(k, [q(u0, -D, h), B, A, q(u0, D, h), C, E], [(0, 1, 2), (4, 3, 5)]); m.add('glass', [q(u0, -D, h), A, E, q(u0, D, h)], [(0, 1, 2, 3)]); face(m, 'glass', A, B, C, E, .10, .36, .05, .95, .003); panels(m, r, lerp(A, B, .4), B, C, lerp(E, C, .4), 1, 4, RP, .35)
    elif kind == 'sawy':                                                            # 锯齿天窗，一道道朝南的玻璃
        n = max(2, round(d / .052)); g = 2 * D / n
        for i in range(n):
            v0, v1 = -D + i * g, -D + (i + 1) * g; A, B, C, E = q(-W, v0, h + t), q(W, v0, h + t), q(W, v1, h + .003), q(-W, v1, h + .003); m.add(pick(r, [(roof, 5), ('r1', 3), ('r2', 2)]), [A, B, C, E], [(0, 1, 2, 3)]); m.add('glass', [q(-W, v0, h), q(W, v0, h), B, A], [(0, 1, 2, 3)]); m.add(k, [q(W, v0, h), C, B, q(-W, v0, h), E, A], [(0, 1, 2), (4, 3, 5)]); panels(m, r, A, B, C, E, max(3, round(w / .05)), 1, RP, .45)
            for j in range(1, max(2, round(w / .07))): u = -W + 2 * W * j / max(2, round(w / .07)); bx(m, p, F, u - .005, u + .005, v0 - .003, v0 + .003, h, h + t)
    elif kind == 'mon':                                                             # 双坡顶加一条通气楼
        zr = h + t; A = [q(-W, -D, h), q(W, -D, h), q(W, 0, zr), q(-W, 0, zr)]; B = [q(W, D, h), q(-W, D, h), q(-W, 0, zr), q(W, 0, zr)]; m.add(roof, A + B, [(0, 1, 2, 3), (4, 5, 6, 7)]); m.add(k, [A[0], A[3], B[1], A[1], A[2], B[0]], [(0, 1, 2), (3, 5, 4)]); n = max(3, round(w / .05)); panels(m, r, *A, n, 2, RP, .5); panels(m, r, *B, n, 2, RP, .5)
        c = d * .17; bx(m, 'dark', F, -W * .88, W * .88, -c, c, h, zr + .018); m.prism('r7', [F(u, v)[:2] for u, v in ((-W * .91, -c - .008), (W * .91, -c - .008), (W * .91, c + .008), (-W * .91, c + .008))], zr + .018, zr + .025)
        for i in range(1, n): u = -W * .88 + W * 1.76 * i / n; bx(m, p, F, u - .005, u + .005, -c - .004, c + .004, h, zr + .018)
    elif kind == 'flat':
        bx(m, roof, F, -W, W, -D, D, h, h + .008); bx(m, 'dark', F, -W + .012, W - .012, -D + .012, D - .012, h + .008, h + .0085); bx(m, roof, F, -W + .014, W - .014, -D + .014, D - .014, h + .0085, h + .010); A = [F(-W + .016, -D + .016, h + .010), F(W - .016, -D + .016, h + .010), F(W - .016, D - .016, h + .010), F(-W + .016, D - .016, h + .010)]; panels(m, r, *A, max(2, round(w / .05)), max(2, round(d / .045)), RP, .45, .003)
        for _ in range(max(2, round(w * d * 260))): u, v = r.uniform(-W + .03, W - .03), r.uniform(-D + .025, D - .025); s = r.uniform(.016, .03); bx(m, r.choice(('iron', 'ironp', 'r3', 'r5')), F, u - s / 2, u + s / 2, v - s * .4, v + s * .4, h + .01, h + r.uniform(.022, .04))
def stack(m, x, y, z0, r, h, k='tz3', band='pale'):
    """烟囱：下粗上细，腰上两道箍，顶上翻边，口是黑的"""
    lathe(m, k, x, y, [(r * 1.5, z0), (r * 1.4, z0 + .05), (r * 1.1, z0 + .07), (r * .92, h - .012), (r * 1.2, h - .012), (r * 1.2, h)]); lathe(m, 'dark', x, y, [(r * .8, h), (r * .8, h + .001)])
    for f in (.45, .74): z = z0 + (h - z0) * f; lathe(m, band, x, y, [(r * 1.16, z), (r * 1.14, z + .014)])

OUTER = [(.40, .605), (-.13, .600), (-.43, .425), (-.62, .130), (-.865, .130), (-.865, .45), (-.69, .70), (-.41, .905), (.36, .915), (.44, .83), (.44, .67)]          # 厂区的墙，朝坑的一面在前四个点上
def compound(m):
    r = random.Random(7); m.prism('yard', [p for p in OUTER][::-1], -.3, .022)
    n = len(OUTER)
    for i in range(n):
        p, q = OUTER[i], OUTER[(i + 1) % n]; L = math.dist(p, q); a = math.atan2(q[1] - p[1], q[0] - p[0]); F = frame(*p, a); H = .125 if i < 4 else .15; s = 1 if i < 4 else 1; c = max(1, round(L / .082)); g = L / c
        bx(m, 'cwall', F, 0, L, -.010, .010, -.3, H - .010); bx(m, 'cap', F, -.012, L + .012, -.016, .016, H - .010, H)
        if i < 4:
            for j in range(1, c): u = j * g; bx(m, 'cpil', F, u - .009, u + .009, .010, .024, -.3, H - .010)
            for j in range(c):
                if r.random() < .5: bx(m, 'cwall2', F, j * g + .012, (j + 1) * g - .012, .010, .013, -.02, H * r.uniform(.4, .8))
    for i in (0, 3): x, y = OUTER[i]; m.box('cwall', x, y, -.3, .060, .054, .455); m.box('dark', x, y, .128, .063, .057, .014); m.box('r2', x, y, .155, .070, .064, .008)
    # 大门：朝坑开
    gx, gy = .06, .601; m.box('cwall', gx - .062, gy - .008, -.1, .034, .05, .262); m.box('cwall', gx + .062, gy - .008, -.1, .034, .05, .262); m.box('dark', gx, gy - .010, 0, .09, .034, .115); m.box('hot', gx, gy - .014, .118, .16, .05, .030); m.box('cap', gx, gy - .012, .148, .17, .056, .010)
    # 厂房：都顺着东西向，几栋南北向的山墙朝前
    hall(m, r, .20, .700, .30, .115, .165, 'sawx', 'tz3', 'tz2', roof='r1'); hall(m, r, -.17, .705, .30, .125, .185, 'mon', 'iron2', 'ironp', roof='r2'); hall(m, r, .10, .845, .40, .110, .245, 'sawy', roof='r7'); hall(m, r, .365, .835, .10, .12, .30, 'flat', 'tz3', 'tz2', roof='r2'); hall(m, r, -.265, .845, .25, .10, .235, 'mon', roof='r4')
    hall(m, r, -.475, .610, .17, .17, .205, 'sawy', 'iron2', 'ironp', roof='r3'); hall(m, r, -.525, .775, .19, .10, .25, 'flat', roof='r1'); hall(m, r, -.768, .300, .145, .26, .175, 'sawy', roof='r1'); hall(m, r, -.610, .345, .11, .20, .150, 'mon', 'tz3', 'tz2', roof='r2', t=.028); hall(m, r, -.70, .540, .18, .13, .225, 'sawx', 'iron', 'ironp', roof='r3')
    for x, y, q, h, k in ((-.055, .775, .020, .46, 'tz3'), (.005, .775, .020, .50, 'tz3'), (-.385, .730, .024, .44, 'iron'), (-.660, .445, .018, .38, 'tz')): stack(m, x, y, 0, q, h, k)
    # 墙里的小东西：罐、管架
    for x, y, q, h in ((-.345, .575, .030, .10), (-.355, .635, .022, .13), (.385, .72, .026, .13), (.385, .665, .020, .10), (-.72, .185, .024, .09)): lathe(m, 'ironp', x, y, [(q, 0), (q, h), (q * .7, h + .012)], 12); lathe(m, 'iron2', x, y, [(q * 1.08, h * .5), (q * 1.08, h * .5 + .012)], 12)
    for (x0, y0), (x1, y1), z in (((-.33, .60), (.36, .628), .115), ((-.60, .20), (-.50, .48), .12)):
        for o in (-.008, .008): bar(m, 'r5' if o > 0 else 'ironp', (x0, y0 + o, z), (x1, y1 + o, z), .010)
def gallery(m, p, q, legs, w=.034, h=.030):
    """输送廊：一条斜着的长盒子，浅顶，桁架腿"""
    d = nrm((q[0] - p[0], q[1] - p[1], 0)); s = (-d[1], d[0]); L = math.dist(p[:2], q[:2]); m.beam('hot2', p, q, w, h); up = lambda o, z: (o[0], o[1], o[2] + z); m.beam('r7', up(p, h), up(q, h), w + .010, .006); n = max(3, round(L / .05))
    for i in range(n):
        if i % 2 == 0: a, b = lerp(p, q, (i + .2) / n), lerp(p, q, (i + .8) / n); m.beam('dark', up(a, h * .35), up(b, h * .35), w + .004, h * .35)
    for t, zb in legs:
        c = lerp(p, q, t)
        for o in (-1, 1): bar(m, 'iron2', (c[0] + s[0] * o * w * .4, c[1] + s[1] * o * w * .4, c[2]), (c[0] + s[0] * o * w * .9, c[1] + s[1] * o * w * .9, zb), .010)

# ---------- 梯形大厂房和源石尖刺 ----------
def shard(m, r, base, tip, w, d, n=6, bend=.0):
    """源石尖刺：直边的长楔子，几个大面，尖头收得利"""
    P = [0, .22, .48, .74, .92]; u = nrm(V3(base, tip)); L = math.dist(base, tip); K = ('ore', 'ore2', 'ore3', 'ore4', 'ore', 'ore3'); ang = [r.uniform(-.25, .25) + TAU * i / n for i in range(n)]; V = []
    for t in P:
        c = lerp(base, tip, t); c = (c[0] + bend * L * math.sin(t * math.pi) * .5, c[1], c[2]); s = (1 - t) ** .80 * (1 if t else 1.1); V.append([(c[0] + math.cos(a) * w * s * (1 + .12 * math.sin(i * 2.4 + t * 5)), c[1] + math.sin(a) * d * s, c[2] + math.cos(a) * w * s * -u[0] * .8) for i, a in enumerate(ang)])
    for i in range(n):
        j = (i + 1) % n; k = K[i % len(K)]
        for a, b in zip(V, V[1:]): m.add(k, [a[i], a[j], b[j], b[i]], [(0, 1, 2, 3)])
        m.add(k, [V[-1][i], V[-1][j], tip], [(0, 1, 2)])
def trapezoid(m):
    r = random.Random(19); X, Y = .575, .515; w, d, wt, dt, H = .345, .235, .225, .150, .285; dy = .012
    b = [(X - w / 2, Y - d / 2, .0), (X + w / 2, Y - d / 2, .0), (X + w / 2, Y + d / 2, .0), (X - w / 2, Y + d / 2, .0)]; t = [(X - wt / 2, Y - dt / 2 + dy, H), (X + wt / 2, Y - dt / 2 + dy, H), (X + wt / 2, Y + dt / 2 + dy, H), (X - wt / 2, Y + dt / 2 + dy, H)]
    m.box('tz3', X, Y, -.3, w + .010, d + .010, .306); m.add('tz', b + t, [(0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7)]); m.add('tz4', b + t, [(1, 2, 6, 5)]); S = (b[0], b[1], t[1], t[0]); E = (b[1], b[2], t[2], t[1]); W = (b[3], b[0], t[0], t[3])
    # 正面：横缝分五段，几块深浅不一的板，靠顶两道长黑缝（官方图上就是两截）
    for i, (z0, z1) in enumerate(((.0, .30), (.30, .745), (.80, .985))):
        c = [0]
        while c[-1] < 1: c.append(min(1, c[-1] + r.uniform(.30, .55)))
        if 1 - c[-2] < .08: c.pop(-2)
        for s0, s1 in zip(c, c[1:]): face(m, pick(r, [('tz', 5), ('tz2', 4), ('tz3', 1)]), *S, s0 + .003, s1 - .003, z0 + .006, z1 - .006, .004)
        c = [0, r.uniform(.3, .5), r.uniform(.6, .8), 1]
        for s0, s1 in zip(c, c[1:]): face(m, pick(r, [('tz4', 3), ('tz2', 3), ('tztop', .7)]), *E, s0 + .012, s1 - .012, z0 + .012, z1 - .012, r.uniform(.003, .006))
        face(m, 'tz3', *W, .02, .98, z0 + .012, z1 - .012, .005)
    for s0, s1 in ((.13, .44), (.50, .88)): face(m, 'dark', *S, s0, s1, .748, .797, .009)
    for s in (.0, .955): face(m, 'tz2', *S, s, s + .045, .0, 1, .013)                                     # 两边的斜棱
    for s0, s1, k in ((.10, .20, 'dark'), (.24, .34, 'dark'), (.42, .58, 'dark'), (.68, .78, 'glow'), (.82, .90, 'dark')): face(m, k, *S, s0, s1, .0, .13 if k == 'dark' else .06, .010)
    face(m, 'hot', *S, .40, .60, .14, .175, .014)
    # 顶：女儿墙、凹下去的屋面、通风机
    F = frame(X, Y + dy); A, B = wt / 2 + .010, dt / 2 + .010; bx(m, 'tz2', F, -A, A, -B, B, H - .004, H + .012); bx(m, 'tztop', F, -A + .016, A - .016, -B + .016, B - .016, H + .012, H + .013)
    for u0, u1, v0, v1 in ((-A, A, -B, -B + .014), (-A, A, B - .014, B), (-A, -A + .014, -B, B), (A - .014, A, -B, B)): bx(m, 'tztop', F, u0, u1, v0, v1, H + .012, H + .026)
    for u, v, s, e, h, k in ((-.066, .030, .050, .044, .050, 'tz2'), (-.015, -.022, .034, .030, .024, 'iron'), (.030, -.020, .034, .030, .024, 'iron'), (.072, .010, .030, .060, .030, 'r3'), (.020, .036, .060, .022, .034, 'tz4')): bx(m, k, F, u - s / 2, u + s / 2, v - e / 2, v + e / 2, H + .012, H + .012 + h)
    m.box('tz3', X - wt / 2 - .022, Y + .05, .10, .060, .055, .15); m.box('tztop', X - wt / 2 - .022, Y + .05, .25, .066, .060, .010)          # 左肩上那一小块
    q = random.Random(3); shard(m, q, (X - .085, Y + .175, -.05), (X - .255, Y + .20, .55), .088, .058, 6, .09); shard(m, q, (X + .020, Y + .170, -.05), (X + .078, Y + .19, .43), .050, .040, 6, -.04); shard(m, q, (X - .175, Y + .150, -.05), (X - .235, Y + .14, .20), .030, .026, 5); shard(m, q, (X + .085, Y + .155, -.05), (X + .135, Y + .15, .16), .024, .022, 5)
    for x, y, z in ((X - .15, Y + .17, .02), (X + .05, Y + .16, .02), (X - .05, Y + .17, .03)): boulder(m, 'ore2', q, x, y, z, .03)

# ---------- 长拱棚 ----------
def ribshed(m):
    r = random.Random(23); X0, X1, Y, W, H = .590, .965, .055, .122, .165; n = 13; g = (X1 - X0) / n; K = 14; arc = lambda x, s, o=0: [(x, Y - (W + o) * math.cos(math.pi * i / K), max(-.06, (H + o) * math.sin(math.pi * i / K) ** .82 if 0 < i < K else 0)) for i in range(K + 1)]
    m.box('bank', (X0 + X1) / 2, Y, -.3, X1 - X0 + .035, 2 * W + .05, .312)
    for i in range(n):
        x = X0 + i * g; a, b = arc(x, 0), arc(x + g, 0); [m.add(r.choice(('shell', 'shell', 'shell2', 'shell3')), [a[j], b[j], b[j + 1], a[j + 1]], [(0, 1, 2, 3)]) for j in range(K)]
    for i in range(n + 1):
        x = X0 + i * g; o = .014 if i % 4 else .020; h = .0062 if i % 4 else .009; a, b, c, d = arc(x - h, 0, o), arc(x + h, 0, o), arc(x + h, 0), arc(x - h, 0)
        for j in range(K): m.add('rib', [a[j], b[j], b[j + 1], a[j + 1]], [(0, 1, 2, 3)]); m.add('iron', [a[j], a[j + 1], d[j + 1], d[j]], [(0, 1, 2, 3)]); m.add('iron', [b[j], b[j + 1], c[j + 1], c[j]], [(0, 1, 2, 3)])
    for x, s in ((X0 - .004, -1), (X1 + .004, 1)): a = arc(x, 0); m.add('dark', a, [tuple(range(K + 1))]); a, b = arc(x + s * .014, 0, .018), arc(x - s * .006, 0, .018); [m.add('hot2', [a[j], b[j], b[j + 1], a[j + 1]], [(0, 1, 2, 3)]) for j in range(K)]; c = arc(x + s * .014, 0, -.014); [m.add('hot2', [a[j], a[j + 1], c[j + 1], c[j]], [(0, 1, 2, 3)]) for j in range(K)]
    bx(m, 'r2', frame((X0 + X1) / 2, Y), -.16, .16, -.014, .014, H, H + .024); m.box('dark', X0 + .10, Y - W - .004, 0, .05, .02, .05); m.box('r5', X0 + .10, Y - W - .012, .05, .066, .04, .008); m.box('dark', X0 + .27, Y - W - .004, 0, .05, .02, .05); m.box('r5', X0 + .27, Y - W - .012, .05, .066, .04, .008)

# ---------- 矿渣山 ----------
def heap(m, r, x, y, cones, R, n=54, k=13, z0=None):
    """几个锥尖并在一起的一座矿渣堆：顶压平一点，斜面有宽窄不匀的沟，面是一块块的。cones: (dx, dy, 高, 坡)"""
    fl = kink(r, .20, 1); KA = [(kink(r, .34, 1), kink(r, .13, 1)) for _ in cones]; V = []
    for j in range(k + 1):
        for i in range(n):
            a = TAU * (i + r.uniform(-.34, .34) * (0 < j < k)) / n; q = R * ((j + r.uniform(-.36, .36) * (0 < j < k)) / k) * (1 + .14 * fl(a) * j / k); px, py = q * math.cos(a), q * math.sin(a); h = 0
            for (dx, dy, H, s), (fa, fb) in zip(cones, KA): e = math.hypot(px - dx, py - dy); b = math.atan2(py - dy, px - dx); h = max(h, min(H, H + .022 - s * e * (1 + .16 * fa(b)) - fb(b) * .016 * min(1, e / .07) * min(1, H / .15)))
            V.append((x + px, y + py, (gz(x + px, y + py) if z0 is None else z0) - .05 * max(0, (j / k - .82)) / .18 + h))
    F = {}; T = [runs(r, n, 2, 9, [('slag', 5), ('slag2', 2.4), ('slag3', 2), ('slag4', 1)]) for _ in range(k)]
    for j in range(k):
        for i in range(n): F.setdefault(T[j][i], []).append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    for t, f in F.items(): m.add(t, list(V), f)
def slag(m):
    r = random.Random(29); heap(m, r, -.745, -.145, [(-.075, .045, .285, 1.00), (.060, .010, .235, .95), (-.01, -.105, .165, .90), (-.175, -.03, .16, 1.0), (.12, -.07, .12, .9)], .285, 72, 17); heap(m, r, -.615, -.455, [(-.03, .01, .135, .95), (.05, -.01, .105, .95)], .160, 44, 10); heap(m, r, -.455, -.645, [(0, 0, .085, .9), (-.05, .01, .07, .9)], .115, 34, 8)
    for _ in range(26): a, q = r.uniform(3.4, 6.6), r.uniform(.24, .33); x, y = -.745 + q * math.cos(a), -.145 + q * math.sin(a); boulder(m, r.choice(('slag', 'slag2', 'ore')), r, x, y, gz(x, y) + .008, r.uniform(.008, .018))

# ---------- 工业舰船 ----------
def ship(m):
    r = random.Random(31); F = frame(.452, -.648, rad(6)); z0 = .045; L, W = .31, .088; kq = kink(r, .35, .05); q = []
    for i in range(36): t = TAU * i / 36; c, d = math.cos(t), math.sin(t); g = (abs(c) ** 5 + abs(d) ** 5) ** -.2 * (1 + kq(t)); q.append((g * c, g * d))
    m.add('rim2', [F(u * .385, v * .165, -.03)[:2] + (-.020,) for u, v in q] + [F(u * .345, v * .125)[:2] + (.043,) for u, v in q], [(i, (i + 1) % 36, 36 + (i + 1) % 36, 36 + i) for i in range(36)]); m.add('rim', [F(u * .345, v * .125)[:2] + (.043,) for u, v in q], [tuple(range(36))]); m.add('road', [F(u * .322, v * .108)[:2] + (.045,) for u, v in q], [tuple(range(36))])
    # 履带：两边各四组
    for v in (-.066, .066):
        for i in range(4):
            c = -.225 + i * .150; p = [(c - .066, z0 + .026), (c - .052, z0 + .004), (c + .052, z0 + .004), (c + .066, z0 + .026), (c + .066, z0 + .050), (c + .050, z0 + .068), (c - .050, z0 + .068), (c - .066, z0 + .050)]; q = [F(u, v - .026, z) for u, z in p] + [F(u, v + .026, z) for u, z in p]; m.add('tread', q, [tuple(range(8)), tuple(range(15, 7, -1))] + [(j, 8 + j, 8 + (j + 1) % 8, (j + 1) % 8) for j in range(8)])
            for u in (-.036, 0, .036): cyl(m, 'hub', F(c + u, v - .031, z0 + .034), F(c + u, v - .024, z0 + .034), .0155, 10)
    bx(m, 'hull2', F, -L * .92, L * .96, -W * .70, W * .70, z0 + .045, z0 + .085)
    # 船身：方头，船底往里收
    b = [(-L * .90, -W * .86), (L * .97, -W * .86), (L * .97, W * .86), (-L * .90, W * .86)]; t = [(-L, -W), (L, -W), (L, W), (-L, W)]; z1, z2 = z0 + .078, z0 + .148; m.add('hull', [F(u, v, z1) for u, v in b] + [F(u, v, z2) for u, v in t], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)]); A, B, C, D = F(-L * .90, -W * .86, z1), F(L * .97, -W * .86, z1), F(L, -W, z2), F(-L, -W, z2)
    for s0, s1, t0, t1, k in ((.0, .13, .1, .92, 'hot'), (.15, .30, .1, .55, 'hull2'), (.32, .50, .1, .92, 'ironp'), (.52, .60, .1, .92, 'hull2'), (.62, .80, .45, .92, 'hot'), (.62, .80, .06, .40, 'hull2'), (.83, .985, .1, .92, 'iron')): face(m, k, A, B, C, D, s0, s1, t0, t1, .005)
    for i in range(9): face(m, 'glow' if i in (2, 7) else 'dark', A, B, C, D, .17 + i * .078, .17 + i * .078 + .030, .62, .82, .008)
    A, B, C, D = F(-L * .90, W * .86, z1), F(-L * .90, -W * .86, z1), F(-L, -W, z2), F(-L, W, z2); face(m, 'hot', A, B, C, D, .05, .95, .1, .9, .005); face(m, 'dark', A, B, C, D, .30, .70, .2, .75, .008)
    bx(m, 'deck', F, -L, L, -W, W, z2, z2 + .006); e = z2 + .006; m.add('hull', [F(-L - .004, -W, z2), F(-L + .062, -W, z2), F(-L + .062, W, z2), F(-L - .004, W, z2), F(-L - .010, -W, e + .034), F(-L + .050, -W, e + .026), F(-L + .050, W, e + .026), F(-L - .010, W, e + .034)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); m.add('r2', [F(-L - .010, -W, e + .034), F(-L + .050, -W, e + .026), F(-L + .050, W, e + .026), F(-L - .010, W, e + .034)], [(0, 1, 2, 3)])
    for u0, u1, v0, v1 in ((-L, L, -W, -W + .010), (-L, L, W - .010, W), (-L, -L + .010, -W, W), (L - .010, L, -W, W)): bx(m, 'cap', F, u0, u1, v0, v1, e, e + .013)
    panels(m, r, F(-L + .02, -W + .02, e), F(L - .02, -W + .02, e), F(L - .02, W - .02, e), F(-L + .02, W - .02, e), 12, 3, [('deck2', 4), ('r5', 1), ('r7', 2), ('r4', 1)], .4, .002)
    # 甲板上两排圆筒货箱：每箱两只圆筒，端面朝外，上面一块斜盖（照夜景图近处那几箱）
    for v, s in ((-.044, -1), (.040, -1)):
        for i in range(4):
            c = -.150 + i * .074
            for o in (-.0165, .0165): cyl(m, 'drum' if (i + (v > 0)) % 3 else 'drum2', F(c + o, v - .030, e + .018), F(c + o, v + .030, e + .018), .0158, 12, 'pale'); cyl(m, 'hull2', F(c + o, v - .0315, e + .018), F(c + o, v - .030, e + .018), .0095, 10)
            q = [F(c - .035, v - .024, e + .026), F(c + .035, v - .024, e + .026), F(c + .035, v + .034, e + .026), F(c - .035, v + .034, e + .026)]; q += [(x, y, z + (.014 if j < 2 else .026)) for j, (x, y, z) in enumerate(q)]; m.add('r1' if (i * 2 + (v > 0)) % 3 else 'r5', q, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    # 驾驶楼在船尾
    bx(m, 'iron', F, .165, .295, -.066, .066, e, e + .045); bx(m, 'r1', F, .158, .302, -.073, .073, e + .045, e + .051); bx(m, 'pale', F, .185, .285, -.052, .052, e + .051, e + .084); bx(m, 'dark', F, .182, .288, -.055, .055, e + .062, e + .075); bx(m, 'r7', F, .176, .294, -.062, .062, e + .084, e + .091); bx(m, 'iron2', F, .215, .255, -.022, .022, e + .091, e + .110)
    for u in (.19, .225, .26): bx(m, 'dark', F, u - .010, u + .010, -.069, -.066, e + .014, e + .032)
    p = F(.272, .030); lathe(m, 'hot', p[0], p[1], [(.014, e + .05), (.013, e + .135), (.016, e + .135), (.016, e + .145)], 10); lathe(m, 'dark', p[0], p[1], [(.010, e + .145), (.010, e + .146)], 10)
    # 桅杆立在货箱和驾驶楼之间，一根吊臂往船头伸；船头两只绞盘
    p, q = F(.134, .0, e), F(.134, .0, e + .250); truss(m, 'hot2', p, q, .032, .020, .009, 6); bx(m, 'iron', F, .112, .156, -.040, .040, e, e + .024); g = F(-.050, .0, e + .150); bar(m, 'yellow', F(.134, .0, e + .070), g, .012); bar(m, 'dark', q, g, .005); m.box('pale', q[0], q[1], q[2], .05, .012, .012, rad(7))
    for v in (-.034, .034): cyl(m, 'iron2', F(-.215, v - .020, e + .016), F(-.215, v + .020, e + .016), .015, 10, 'hub')

# ---------- 击球场 ----------
def ballpark(m):
    X, Y = -.185, -.662; n = 48; E = lambda a, b, n=48: [(X + a * math.cos(TAU * i / n), Y + b * math.sin(TAU * i / n)) for i in range(n)]
    o = E(.182, .115); q = E(.205, .132); m.add('rim2', [(x, y, -.034) for x, y in q] + [(x, y, .040) for x, y in o], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); m.prism('bank', q, -.3, -.034); g = E(.168, .103); m.add('rim', [(x, y, .040) for x, y in o] + [(x, y, .028) for x, y in g], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); m.prism('line', g, -.02, .028)
    A_, B_ = .155, .092; c = 9
    for i in range(c):
        x0, x1 = -A_ + 2 * A_ * i / c, -A_ + 2 * A_ * (i + 1) / c; p = [x0 + (x1 - x0) * j / 5 for j in range(6)]; h = [B_ * math.sqrt(max(0, 1 - (x / A_) ** 2)) for x in p]; m.add('clay' if i % 2 else 'clay2', [(X + x, Y - e, .0298) for x, e in zip(p, h)] + [(X + x, Y + e, .0298) for x, e in zip(p, h)], [(j, j + 1, 7 + j, 6 + j) for j in range(5)])
    m.box('line', X, Y, .0298, .090, .013, .0015)
    for i in range(4): m.box('pale' if i % 2 else 'r2', X, Y + .113 + i * .016, -.02, .20 - i * .006, .017, .050 + i * .013)                    # 一小排看台，朝南
    m.box('iron2', X, Y + .113 + 4 * .016, -.02, .20, .012, .125); m.box('r5', X, Y + .172, .105, .215, .042, .008)

# ---------- 矮房、路、吊机、通讯塔 ----------
def rows(m, r, x0, x1, ys, w=(.05, .095), d=.034, a=0, skip=.08, lane=None):
    """一排排东西向的矮棚；ys 是每排的 y"""
    for y in ys:
        x = x0 + r.uniform(0, .02)
        while x < x1 - .03:
            q = r.uniform(*w); c = x + q / 2; x += q + (.012 if r.random() < .75 else .028)
            if r.random() < skip or (lane and any(abs(c - l) < q / 2 + .012 for l in lane)): continue
            g = max(gz(c - q / 2, y), gz(c + q / 2, y), gz(c, y))
            if g - min(gz(c - q / 2, y - d), gz(c + q / 2, y - d)) > .055: continue                          # 山边太陡的地方不盖
            h = r.choice((.034, .040, .046, .058)); F = frame(c, y, a); k = r.choice(('h1', 'h1', 'h2', 'h3')); bx(m, k, F, -q / 2, q / 2, -d / 2, d / 2, -.3, g + h); W, D = q / 2 + .005, d / 2 + .006; z = g + h; u = r.random()
            if u < .72: t = .015; m.add(pick(r, RP), [F(-W, -D, z), F(W, -D, z), F(W, 0, z + t), F(-W, 0, z + t)], [(0, 1, 2, 3)]); m.add(pick(r, RP), [F(W, D, z), F(-W, D, z), F(-W, 0, z + t), F(W, 0, z + t)], [(0, 1, 2, 3)]); m.add(k, [F(-W, -D, z), F(-W, 0, z + t), F(-W, D, z), F(W, -D, z), F(W, 0, z + t), F(W, D, z)], [(0, 1, 2), (3, 5, 4)])
            else: bx(m, pick(r, RP), F, -W, W, -D, D, z, z + .006); bx(m, r.choice(('iron', 'r5', 'ironp')), F, -.010, .012, -.008, .008, z + .006, z + .022)
            bx(m, 'glow' if r.random() < .05 else 'dark', F, -.008, .008, -d / 2 - .003, -d / 2, g, g + .022)
def town(m):
    r = random.Random(37); rows(m, r, .585, .775, (.225, .275, .325), w=(.045, .085)); rows(m, r, .785, 1.0, (.225, .275, .325, .375), w=(.045, .085)); rows(m, r, .775, 1.06, (.425, .475, .525, .580, .635, .690, .745), w=(.045, .085), skip=.12); rows(m, r, .59, 1.0, (-.155, -.205, -.255, -.305, -.355), w=(.045, .090), lane=(.77,)); rows(m, r, .50, .95, (-.420, -.470), w=(.045, .085), lane=(.77,)); rows(m, r, .035, .135, (-.585, -.635, -.685), w=(.055, .075), skip=0)
    rows(m, r, .46, .82, (.72, .77), skip=.1)
    # 坑沿上碾出来的车印
    for q, a0, a1 in ((.488, -52, 70), (.503, -56, 98), (.520, -40, 88), (.497, 150, 205)):
        A = [rad(a0 + (a1 - a0) * i / 40) for i in range(41)]; V = [((q + o + .006 * math.sin(a * 3 + q * 90)) * math.cos(a), (q + o + .006 * math.sin(a * 3 + q * 90)) * math.sin(a), .0245) for a in A for o in (-.0035, .0035)]; m.add('rim2', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(40)])
    # 坑沿到船、到大门的车道
    for P, w in (([(.262, -.440), (.300, -.520), (.330, -.570)], .062), ([(.50, -.20), (.60, -.115), (1.0, -.110)], .050), ([(.52, .19), (.62, .205), (.98, .205)], .046)):
        for (x0, y0), (x1, y1) in zip(P, P[1:]): m.beam('road', (x0, y0, .026), (x1, y1, .026), w, .010)
    # 坑沿东边的大吊机，臂伸到坑口上
    x, y = .515, .010; m.box('iron2', x, y, .0, .066, .066, .050); m.box('r2', x, y, .050, .072, .072, .006); truss(m, 'yellow', (x, y, .055), (x, y, .245), .032, .026, .009, 4); m.box('hot', x + .01, y, .232, .044, .030, .030); truss(m, 'yellow', (x + .066, y - .012, .260), (.255, y + .062, .285), .021, .014, .0075, 7); bar(m, 'yellow', (x, y, .245), (x, y, .320), .012); bar(m, 'iron3', (x, y, .320), (.300, y + .051, .290), .005); bar(m, 'iron3', (x, y, .320), (x + .062, y - .01, .268), .005); m.box('iron3', x + .062, y - .010, .232, .030, .030, .026); bar(m, 'iron3', (.264, y + .060, .278), (.264, y + .060, -.07), .005); m.box('hot', .264, y + .060, -.095, .030, .024, .026)
    # 通讯塔：剧情里修的就是太阳谷这座塔，没有画面，只搭一根桁架加两只圆盘
    x, y = .905, .660; m.box('iron2', x, y, -.3, .085, .070, .150); truss(m, 'r6', (x, y, -.16), (x, y, .28), .058, .024, .011, 6); bar(m, 'pale', (x, y, .28), (x, y, .345), .011); cyl(m, 'pale', (x - .012, y - .022, .245), (x - .016, y - .034, .248), .025, 12); cyl(m, 'pale', (x + .018, y - .020, .185), (x + .026, y - .032, .188), .021, 12)
    # 别处冒头的源石（夜景图里谷里还散着几处）
    q = random.Random(5)
    for x, y, s in ((.955, .40, 1.0), (-.935, .60, .8)): g = gz(x, y); shard(m, q, (x, y, g - .04), (x - .05 * s, y + .01, g + .20 * s), .026 * s, .024 * s, 5); shard(m, q, (x + .03 * s, y, g - .04), (x + .065 * s, y, g + .12 * s), .018 * s, .017 * s, 5); shard(m, q, (x - .03 * s, y - .01, g - .04), (x - .075 * s, y - .02, g + .08 * s), .015 * s, .015 * s, 5)

def build(m):
    C, N = pit(m); pitgear(m, C, N); compound(m); trapezoid(m); ribshed(m); slag(m); ship(m); ballpark(m); town(m)
    x, y = -.232, .432; m.box('iron', x, y, -.02, .066, .050, .070, rad(-28)); m.box('r3', x, y, .050, .074, .058, .007, rad(-28)); m.box('hot', x + .050, y + .020, -.02, .036, .036, .058, rad(-28)); gallery(m, (x + .005, y + .01, .052), (-.155, .672, .200), ((.35, .02), (.70, .02))); gallery(m, (-.755, .190, .150), (-.815, -.085, .300), ((.30, .0), (.62, .05)))

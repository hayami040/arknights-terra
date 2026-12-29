"""米纳特哈玛仪：萨尔贡近景的主城。照官方俯瞰图 Avg_53_i12 搭：平顶斜墙的巨楼、方尖碑、横平竖直的青色水渠、绕成圆环的那一处；河边神庙照 g3，博物馆照 i01。
大河从城里斜穿过去，河是地形，这里只留一道 .095 宽的缝，两边砌堤。地形的平地在 z=0，城里的地面垫高一点（.007），水渠的水面放在 .002，刚好盖住地形。"""
from citykit import *
MAT = {'sand': ('#836b55', .85, 0), 'road': ('#cdb7a2', .8, 0), 'bank': ('#c0a994', .8, 0), 'plot': ('#a88d78', .85, 0), 'ochre': ('#96713a', .9, 0), 'soil': ('#5d4c3c', .9, 0), 'grass': ('#4a5232', .95, 0), 'quay': ('#8a725d', .85, 0),
       'wall': ('#b89c85', .8, 0), 'wallb': ('#a98a71', .8, 0), 'head': ('#ccb7a3', .75, 0), 'deck': ('#ad947e', .85, 0), 'fin': ('#c0a994', .75, 0), 'slit': ('#3d2a24', .95, 0), 'dim': ('#7d6656', .9, 0), 'dim2': ('#9f816a', .85, 0), 'wall2': ('#ae927b', .8, 0), 'wall3': ('#c1a58e', .8, 0),
       'wa': ('#857a6e', .85, 0), 'wb': ('#6d6359', .85, 0), 'wc': ('#927a67', .85, 0), 'ra': ('#9b8e7e', .85, 0), 'rb': ('#7b7064', .85, 0), 'rc': ('#a98f7b', .85, 0), 'white': ('#cfc2b0', .8, 0), 'wd': ('#93866f', .85, 0), 'rd': ('#bcae9c', .85, 0), 'we': ('#a47f3f', .85, 0), 're': ('#c79f58', .85, 0),
       'water': ('#2c6a6c', .55, 0), 'wtri': ('#6d7448', .7, 0), 'leafa': ('#527c4a', .95, 0), 'leafb': ('#3b6248', .95, 0), 'leafd': ('#202b1d', 1, 0), 'palm': ('#46703e', .9, 0), 'trunk': ('#6d533c', .95, 0),
       'yellow': ('#d9a22e', .8, 0), 'red': ('#8a3f27', .8, 0), 'gem': ('#5e35a8', .5, 0), 'gold': ('#cfa55e', .6, 0), 'rib': ('#8f8072', .8, 0), 'ribd': ('#5a4b41', .9, 0), 'boat': ('#dcd4c7', .6, 0)}
pi = math.pi; hyp = math.hypot
ZG, ZR, ZW = .007, .0135, .0022                                                                  # 地面、路和堤岸、渠里的水面

# ---------- 平面上的切割：路和地都要让开水 ----------
def half(P, a, b, left):
    """凸多边形 P 留在有向线 a→b 左边（或右边）的那一半"""
    dx, dy = b[0] - a[0], b[1] - a[1]; s = [(dx * (y - a[1]) - dy * (x - a[0])) * (1 if left else -1) for x, y in P]; o = []; n = len(P)
    for i in range(n):
        j = (i + 1) % n
        if s[i] >= 0: o.append(P[i])
        if (s[i] > 0 > s[j]) or (s[i] < 0 < s[j]): f = s[i] / (s[i] - s[j]); o.append((P[i][0] + (P[j][0] - P[i][0]) * f, P[i][1] + (P[j][1] - P[i][1]) * f))
    return o if len(o) > 2 and abs(area(o)) > 1e-8 else []
def area(P): return sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))) / 2
def minus(P, Q):
    """凸减凸，剩下的切成几块凸的"""
    I = P
    for i in range(len(Q)):
        I = half(I, Q[i - 1], Q[i], True)
        if not I: return [P]
    o = []; I = P
    for i in range(len(Q)):
        a = half(I, Q[i - 1], Q[i], False); a and o.append(a); I = half(I, Q[i - 1], Q[i], True)
        if not I: break
    return o
bb = lambda P: (min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P))
def cut(P, L):
    o = [P]
    for (a, b, c, d), Q in L:
        n = []
        for p in o: u = bb(p); n += [p] if u[0] >= c or u[2] <= a or u[1] >= d or u[3] <= b else minus(p, Q)
        o = n
    return o
def offs(P, d, closed=False):
    """折线往左平移 d，拐角按斜接"""
    n = len(P); o = []
    for i in range(n):
        N = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if closed or (a >= 0 and b < n): p, q = P[a % n], P[b % n]; l = hyp(q[0] - p[0], q[1] - p[1]); N.append(((p[1] - q[1]) / l, (q[0] - p[0]) / l))
        if len(N) == 1: N *= 2
        k = 1 + N[0][0] * N[1][0] + N[0][1] * N[1][1]; o.append((P[i][0] + d * (N[0][0] + N[1][0]) / k, P[i][1] + d * (N[0][1] + N[1][1]) / k))
    return o
def strip(P, d0, d1, closed=False):
    A, B = offs(P, d0, closed), offs(P, d1, closed); n = len(P); return [[A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]] for i in range(n if closed else n - 1)]
def flat(m, k, P, z):
    if area(P) < 0: P = P[::-1]
    m.add(k, [(x, y, z if not callable(z) else z(x, y)) for x, y in P], [tuple(range(len(P)))])
def pad(m, k, P, zf, zb):
    """顶面高低不一的一块厚板"""
    if area(P) < 0: P = P[::-1]
    n = len(P); m.add(k, [(x, y, zb) for x, y in P] + [(x, y, zf(x, y)) for x, y in P], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
def longs(P, w=.05):
    """把长条切短，沉下去时弯得过来"""
    a, b, c, d = P; l = hyp(b[0] - a[0], b[1] - a[1]); n = max(1, int(l / w)); g = lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f); return [[g(a, b, i / n), g(a, b, (i + 1) / n), g(d, c, (i + 1) / n), g(d, c, i / n)] for i in range(n)]
def dseg(x, y, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy); t = 0 if t < 0 else 1 if t > 1 else t; return hyp(x - a[0] - dx * t, y - a[1] - dy * t)
rect = lambda x, y, w, d, a=0: [(x + math.cos(a) * i * w / 2 - math.sin(a) * j * d / 2, y + math.sin(a) * i * w / 2 + math.cos(a) * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
wave = lambda x, y, s=0: .5 + .25 * (math.sin(x * 11 + y * 5 + s) + math.sin(y * 13 - x * 7 + s * 2.3))
fine = lambda x, y, s=0: .5 + .25 * (math.sin(x * 31 + y * 17 + s) + math.sin(y * 37 - x * 23 + s * 1.7))

# ---------- 总图 ----------
RIVER = [(1.0, 1.08), (.86, .61), (.78, .36), (.53, .11), (.36, -.06), (.19, -.31), (.08, -.50), (-.03, -.69), (-.17, -.75), (-.33, -.75), (-.47, -.83), (-.64, -.92)]
BANK = {1: [(.90, .745)] + RIVER[1:-1] + [(-.585, -.891)], -1: [(.90, .745)] + RIVER[1:-2] + [(-.445, -.816)]}                                                # 堤砌到这两头为止，再往外还给地形
ends = lambda z, s: lambda x, y: z - .40 * max(0, (x - .90) * .285 + (y - .745) * .958 + .09, ((x + .445) * -.868 + (y + .816) * -.496 if s < 0 else (x + .585) * -.884 + (y + .891) * -.468) + .07)
RC = (-.36, -.32); RE, RR = .036, .172                                                            # 圆环：两个半圆中间夹一小段直的，官方图里就是这样两个“D”
RING = [(RC[0] + (RE if math.cos(t) > 0 else -RE) + RR * math.cos(t), RC[1] + RR * math.sin(t)) for t in [(i + .5) * pi / 26 - pi / 2 for i in range(52)]]
CANAL = [([(.40, -.06), (-.275, -.06), (-.36, -.145), (-.36, -.66), (-.335, -.76)], .050, .022, False),          # 中间线、水宽、堤岸路宽、是不是闭合
         ([(.66, .22), (-1.08, .22)], .042, .024, False),
         (RING, .035, .019, True),
         ([(-.49, .22), (-.49, .64), (-.57, .72), (-1.05, .72)], .034, .018, False),
         ([(-1.05, -.10), (-.80, -.10), (-.695, -.205), (-.695, -.405), (-.80, -.51), (-1.02, -.51)], .040, .022, False),
         ([(.06, -.55), (.40, -.55), (.47, -.62), (.47, -.80)], .036, .020, False)]
WC = [[(bb(q), q) for q in strip(P, -w / 2, w / 2, c)] for P, w, _, c in CANAL]; WR = [(bb(q), q) for q in strip(RIVER, -.0475, .0475)]; WET = sum(WC, []) + WR
ROADS = [([(-.12, .36), (-.12, .25)], .070), ([(-.12, .19), (-.12, -.03)], .024), ([(-.335, .19), (-.335, .02), (-.27, -.03)], .018), ([(.27, .25), (.27, 1.0)], .020), ([(.31, -.02), (.10, .19)], .018), ([(-1.0, .845), (.90, .845)], .016),
         ([(-1.0, .03), (-.335, .03)], .022), ([(-.60, .19), (-.60, -.09)], .018), ([(-.52, -.53), (-.80, -.86)], .020), ([(.27, .60), (.80, .60)], .015), ([(.60, -.44), (.60, -.98)], .016), ([(-.14, -.12), (-.14, -.62)], .016), ([(-1.0, .375), (-.52, .375)], .015), ([(.72, .04), (1.0, .04)], .018)]
BIG = []                                                                                           # 大件占的地：中心、宽、深
def block(x, y, w, d): BIG.append((x, y, w / 2, d / 2))
def room(x, y):
    """离最近的路、渠、河、大件还有多远；负的是压上了"""
    e = min(dseg(x, y, RIVER[i], RIVER[i + 1]) for i in range(len(RIVER) - 1)) - .0985
    if e < 0: return e
    dx = max(abs(x - RC[0]) - RE, 0); e = min(e, hyp(dx, y - RC[1]) - RR - .0175 - .028)
    if e < 0: return e
    for P, w, b, c in CANAL:
        if not c:
            for i in range(len(P) - 1): e = min(e, dseg(x, y, P[i], P[i + 1]) - w / 2 - b - .006)
    if e < 0: return e
    for P, w in ROADS:
        for i in range(len(P) - 1): e = min(e, dseg(x, y, P[i], P[i + 1]) - w / 2 - .002)
    for a, b, w, d in BIG: e = min(e, max(abs(x - a) - w, abs(y - b) - d))
    return e
def rim(x, y, q=1):
    """城边：0 以内是城，越大越往沙里去"""
    r = hyp(x, y); t = math.atan2(y, x); return r - (1.0 + .04 * math.sin(t * 5 + 1) + .035 * math.sin(t * 11 + 2.2) + .02 * q * math.sin(t * 23) + .022 * q * math.sin(x * 41 + y * 13) * math.sin(y * 37 - x * 9) - .07 * max(0, -math.sin(t)))
def sink(z, k=.45):
    """路、堤、渠到了城边慢慢沉进沙里"""
    return lambda x, y: z - max(0, rim(x, y, 0) + .05) * k

# ---------- 斜墙平顶楼 ----------
def face(x, y, z, w, d, h, ix, iy, a, i):
    """第 i 面斜墙（0 南 1 东 2 北 3 西）上的坐标：u 横向、t 高度比例、e 往外挑多少"""
    b = a + i * pi / 2; W, D, I, J = (w / 2, d / 2, ix, iy) if i % 2 == 0 else (d / 2, w / 2, iy, ix); f = math.atan2(J, h); cb, sb = math.cos(b), math.sin(b)
    def F(u, t, e=0): n = D - J * t + e * math.cos(f); return (x + cb * u + sb * n, y + sb * u - cb * n, z + h * t + e * math.sin(f))
    F.W, F.I = W, I; return F
def bar(m, k, F, u0, u1, v0, v1, t0, t1, e):
    """贴在斜墙上的一条：底边 u0..u1、顶边 v0..v1，挑出 e"""
    p = [F(u0, t0), F(u1, t0), F(v1, t1), F(v0, t1)]; q = [F(u0, t0, e), F(u1, t0, e), F(v1, t1, e), F(v0, t1, e)]; m.add(k, p + q, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def panels(m, F, k, n, r, t0=.05, t1=.88):
    """大墙面上深浅略有不同的石块，免得一整块平板"""
    for i in range(n): t = r.uniform(t0, t1 - .06); h = r.uniform(.04, .09); W = F.W - F.I * (t + h) - .008; w = r.uniform(.25, .8) * W; u = r.uniform(-W, W - w); bar(m, k if isinstance(k, str) else r.choice(k), F, u, u + w, u, u + w, t, min(t1, t + h), .0003 + i * .00003)
def frus(m, k, top, x, y, z, w, d, h, ix, iy, a=0):
    P = rect(x, y, w, d, a); Q = rect(x, y, w - 2 * ix, d - 2 * iy, a); m.add(k, [(*p, z) for p in P] + [(*p, z + h) for p in Q], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]); m.add(top, [(*p, z + h) for p in Q], [(0, 1, 2, 3)])
def parapet(m, k, x, y, z, w, d, t, h, a=0):
    ca, sa = math.cos(a), math.sin(a)
    for i, j, W, D in ((0, -1, w, t), (0, 1, w, t), (-1, 0, t, d - 2 * t), (1, 0, t, d - 2 * t)): X, Y = i * (w - t) / 2, j * (d - t) / 2; m.box(k, x + ca * X - sa * Y, y + sa * X + ca * Y, z, W, D, h, a)
def mastaba(m, x, y, w, d, h, a=0, ix=None, iy=None, style='', k='wall', z=0, t=.0075):
    ix = ix if ix is not None else w * .22; iy = iy if iy is not None else d * .22; m.box('bank', x, y, z, w + .022, d + .022, .010 + ZG, a); z += .004; frus(m, k, 'deck', x, y, z, w, d, h, ix, iy, a); W, D = w - 2 * ix, d - 2 * iy; parapet(m, 'head', x, y, z + h - .003, W + .005, D + .005, t, .008, a)
    if style in ('slits', 'slot') and W > .06: m.box('fin', x + W * .14, y + D * .12, z + h, W * .30, D * .30, .008, a)
    S, E = face(x, y, z, w, d, h, ix, iy, a, 0), face(x, y, z, w, d, h, ix, iy, a, 1)
    for F in (S, E):
        bar(m, 'fin', F, -F.W, F.W, -F.W + F.I * .1, F.W - F.I * .1, 0, .06, .003)
        T = F.W - F.I
        if style == 'slits':                                                                      # 墙头下面一排小竖缝，正中往下一道门
            n = max(5, round(2 * T * .8 / .0135))
            for i in range(n): u = (i - (n - 1) / 2) * .0135; bar(m, 'slit', F, u - .0032, u + .0032, u - .0032, u + .0032, .72, .90, .0008)
        if style == 'slot':
            for u in ((0,) if T < .045 else (-T * .42, T * .42)): bar(m, 'slit', F, u - .007, u + .007, u - .006, u + .006, .16, .90, .0008); bar(m, 'fin', F, u + .007, u + .0125, u + .006, u + .0115, .10, .95, .005)
        if style == 'ribs':
            n = max(3, round(2 * F.W / .05))
            for i in range(n): s = (i / (n - 1) - .5) * 2 * .86; bar(m, 'fin', F, s * F.W - .004, s * F.W + .004, s * T - .004, s * T + .004, .02, .97, .006)
        if style == 'plain': bar(m, 'dim', F, -T, T, -T * .985, T * .985, .885, .925, .0006)
    q = random.Random(int((x + 2) * 977 + (y + 2) * 331)); g = ('wall2', 'wall3') if k == 'wall' else ('dim2',); panels(m, S, g, int(w * 50), q); panels(m, E, g, int(d * 50), q)
    if style: bar(m, 'fin', S, -.017, .017, -.014, .014, 0, min(.45, .034 / h), .006); bar(m, 'slit', S, -.0095, .0095, -.0075, .0075, 0, min(.38, .027 / h), .0068)
def giant(m):
    """正北的巨楼：像一座山。南面正中一片深槽和挑出来的竖鳍，上宽下窄；东西两面整条的长肋；脚下一层层台阶"""
    x, y, w, d, h = -.12, .56, .58, .40, .392; block(x, y - .015, w + .09, d + .11)
    for i, (e, g) in enumerate(((.060, .014), (.034, .024), (.012, .034))): m.box('bank' if i % 2 == 0 else 'plot', x, y, 0, w + e, d + e, g)
    z = .014; frus(m, 'wall', 'deck', x, y, z, w, d, h, .116, .080); W, D = w - .232, d - .16; zt = z + h
    m.box('head', x, y - D / 2 - .001, zt - .016, W + .016, .016, .022); m.box('head', x, y + D / 2, zt - .016, W + .016, .014, .022)
    for s in (-1, 1): m.box('head', x + s * (W / 2 + .001), y, zt - .016, .014, D, .022)
    m.box('fin', x, y + .01, zt - .001, W * .74, D * .60, .006); m.box('deck', x, y + .01, zt + .005, W * .70, D * .54, .0012); m.box('dim', x, y + .01, zt + .006, .012, D * .54, .002); [m.box('dim', x + s * W * .175, y + .01, zt + .006, W * .20, .010, .002) for s in (-1, 1)]
    S = face(x, y, z, w, d, h, .116, .08, 0, 0); n = 9; T = S.W - S.I
    for i in range(n):                                                                           # 深槽：上宽下窄像匕首，两边的长、中间的短，越往下越往外撇
        u = (i - (n - 1) / 2) * .0325; q = abs(i - (n - 1) / 2) / ((n - 1) / 2); t0 = (.56, .47, .52, .36, .24)[round(q * 4)] + (.03 if i > n / 2 else 0); f = 1 + .28 * (1 - t0); bar(m, 'slit', S, u * f - .0022, u * f + .0022, u - .0125, u + .0125, t0, .925, .0016)
    for i in range(n + 1):
        u = (i - n / 2) * .0325; q = abs(i - n / 2) / (n / 2); t0 = .13 if q > .99 else (.50, .42, .33, .27)[min(3, int(q * 4))] + (.05 if i % 2 else 0); f = 1 + .28 * (1 - t0); g = .0048 if q < .99 else .0085; bar(m, 'fin', S, u * f - g * .5, u * f + g * .5, u - g, u + g, t0, .945, .022 if q > .99 else .013)
    for s in (-1, 1): bar(m, 'fin', S, s * (S.W - .008) - .008, s * (S.W - .008) + .008, s * (T - .006) - .007, s * (T - .006) + .007, 0, .96, .006)
    panels(m, S, ('wall2', 'wall3', 'wall2'), 30, random.Random(4), .12, .92); bar(m, 'head', S, -S.W, S.W, -S.W + .011, S.W - .011, .085, .108, .010); bar(m, 'fin', S, -S.W, S.W, -S.W, S.W, 0, .03, .014)
    for i in range(24):
        u = (i - 11.5) * .0225
        if abs(u) > .035: bar(m, 'slit', S, u - .0042, u + .0042, u - .0042, u + .0042, .030, .072, .0012)
    bar(m, 'dim', S, -.240, .240, -.236, .236, .155, .170, .0008)
    for j in (1, 3):                                                                             # 东西面：整条的长肋，肋脚压一块墩子
        F = face(x, y, z, w, d, h, .116, .08, 0, j)
        for i in range(6):
            s = (i / 5 - .5) * 1.86; T2 = F.W - F.I; bar(m, 'head' if j == 1 else 'fin', F, s * F.W - .009, s * F.W + .009, s * T2 - .008, s * T2 + .008, .02, .96, .016)
            if i < 5: s2 = ((i + .5) / 5 - .5) * 1.86; bar(m, 'dim', F, s2 * F.W - .012, s2 * F.W + .012, s2 * T2 - .009, s2 * T2 + .009, .12, .92, .0008)
            p = F(s * F.W, 0, .008); m.box('head', p[0], p[1], 0, .030, .028, .036)
    y0 = y - d / 2; frus(m, 'wallb', 'deck', x, y0 - .022, .012, .100, .075, .072, .010, .012); parapet(m, 'head', x, y0 - .022, .082, .084, .055, .007, .007)          # 门楼
    G = face(x, y0 - .022, .012, .100, .075, .072, .010, .012, 0, 0); bar(m, 'slit', G, -.015, .015, -.012, .012, 0, .80, .001); [bar(m, 'fin', G, s * .021 - .005, s * .021 + .005, s * .018 - .005, s * .018 + .005, 0, .92, .006) for s in (-1, 1)]
    for i in range(5): m.box('road' if i % 2 else 'plot', x, y0 - .062 - i * .008, 0, .062, .010, .026 - i * .0035)
    for s in (-1, 1):
        for i, (u, ww, hh) in enumerate(((.125, .10, .030), (.225, .07, .042))): m.box('wallb', x + s * u, y0 - .034, 0, ww, .036, hh + .01); parapet(m, 'head', x + s * u, y0 - .034, hh + .01, ww + .004, .040, .006, .005); [m.box('slit', x + s * u + (j - 2) * ww * .18, y0 - .0525, .016, .006, .002, hh * .5) for j in range(5)]
def teeth(m, x, y, w, d, h):
    """长条的矮斜墙厅，临水一面墙根是一排倒三角的深洞（官方图左边两座）"""
    block(x, y - .01, w + .02, d + .04); mastaba(m, x, y, w, d, h, 0, w * .10, d * .30, '', t=.006); n = round(w / .0165); e = y - d / 2 - .012; m.box('head', x, e + .004, 0, w * 1.02, .016, .029); W = w * .98 / n
    for i in range(n): u = x + (i - (n - 1) / 2) * W; m.add('slit', [(u - W * .40, e - .0046, .025), (u, e - .0046, .006), (u + W * .40, e - .0046, .025)], [(0, 1, 2)])
def obelisk(m, x, y, h, w=.024):
    block(x, y, .05, .05); m.box('bank', x, y, 0, .052, .052, .012); m.box('head', x, y, .012, .036, .036, .010); frus(m, 'head', 'head', x, y, .02, w, w, h - .045, w * .19, w * .19); m.prism('gold', rect(x, y, w * .66, w * .66), h - .026, h, .06)
def tower(m, x, y, h=.46, w=.05):
    """河边那根又高又细的方塔：每面三道竖槽，顶上压一块平板"""
    m.box('bank', x, y, 0, w + .03, w + .03, .014); frus(m, 'wall', 'deck', x, y, .01, w, w, h - .022, w * .13, w * .13)
    for i in (0, 1, 3):
        F = face(x, y, .01, w, w, h - .022, w * .13, w * .13, 0, i)
        for s in (-1, 0, 1): bar(m, 'slit' if s else 'dim', F, s * .0135 - .0032, s * .0135 + .0032, s * .0098 - .0026, s * .0098 + .0026, .13, .93, .0008)
        for s in (-1, 1): bar(m, 'fin', F, s * (w / 2 - .003) - .003, s * (w / 2 - .003) + .003, s * (w * .37 - .0025) - .003, s * (w * .37 - .0025) + .003, 0, .97, .003)
    m.box('slit', x, y, h - .014, w * .66, w * .66, .006); m.box('head', x, y, h - .009, w * .92, w * .92, .009)
def temple(m):
    """河边神庙（g3）：左边一座宽的，墙头下两组细竖缝；右边两座瘦高的，各一道长竖槽；后面立方塔，中间有连墙"""
    block(.03, -.195, .27, .17); mastaba(m, -.035, -.195, .130, .100, .128, 0, .026, .020, '', t=.008); F = face(-.035, -.195, .004, .130, .100, .128, .026, .020, 0, 0)
    for s in (-1, 1): [bar(m, 'slit', F, s * .021 + j * .0075 - .0021, s * .021 + j * .0075 + .0021, s * .019 + j * .0070 - .0021, s * .019 + j * .0070 + .0021, .42 if s > 0 else .62, .93, .0008) for j in (-1, 0, 1)]
    m.box('wallb', .040, -.178, 0, .070, .040, .066); m.box('head', .040, -.178, .066, .074, .044, .005)
    for x, y, w, h in ((.090, -.205, .072, .150), (.153, -.182, .062, .132)):
        mastaba(m, x, y, w, w * .95, h, 0, .012, .011, '', t=.007); F = face(x, y, .004, w, w * .95, h, .012, .011, 0, 0); bar(m, 'slit', F, -.0075, .0075, -.0075, .0075, .22, .92, .001); [bar(m, 'fin', F, s * .012 - .0036, s * .012 + .0036, s * .011 - .0036, s * .011 + .0036, .06, .96, .005) for s in (-1, 1)]; E = face(x, y, .004, w, w * .95, h, .012, .011, 0, 1); bar(m, 'slit', E, -.005, .005, -.005, .005, .2, .9, .001)
    tower(m, .042, -.138)
def cat(m, x, y, s=.10):
    """坐着的猫像，脸朝南，瘦长：台座、后腿、立起来的胸、长脖子、小头、两只尖耳"""
    k = 'gold'; B = lambda X, f, z, w, d, h, t=1.0, kk=k: m.prism(kk, rect(x + X * s, y - f * s, w * s, d * s), z * s, (z + h) * s, t)
    L = lambda k, f0, w0, d0, z0, f1, w1, d1, z1: m.add(k, [(x + a * w0 * s / 2, y - (f0 + b * d0 / 2) * s, z0 * s) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))] + [(x + a * w1 * s / 2, y - (f1 + b * d1 / 2) * s, z1 * s) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    B(0, 0, 0, .58, .84, .15, 1, 'head'); L(k, -.10, .46, .50, .15, -.06, .30, .34, .46); L(k, -.06, .34, .36, .30, .08, .29, .25, .60); L(k, .08, .29, .25, .60, .12, .15, .15, .80)
    for q in (-1, 1): B(q * .075, .23, .15, .095, .11, .42, .85); B(q * .19, .10, .15, .12, .34, .11, .8)
    m.box('slit', x, y - .24 * s, .15 * s, .05 * s, .09 * s, .32 * s)
    L(k, .12, .17, .18, .78, .14, .27, .27, .87); L(k, .14, .27, .27, .87, .12, .22, .20, .98); L(k, .27, .13, .06, .82, .27, .10, .04, .90)
    for q in (-1, 1): X, Y, w = x + q * .078 * s, y - .10 * s, .115 * s; m.prism(k, [(X - w / 2, Y - w * .3), (X + w / 2, Y - w * .3), (X + w / 2, Y + w * .3), (X - w / 2, Y + w * .3)], .95 * s, 1.20 * s, .06, (X + q * .035 * s, Y))
def museum(m):
    """博物馆（i01）：宽而矮，南墙很斜，两大片密竖条，正中劈开的深入口夹在两片斜板里，屋顶一块挑出来的厚板"""
    x, y, w, d, h = .64, -.22, .34, .20, .138; block(x, y - .06, w + .06, d + .20); block(x, y - .255, w + .02, .085); m.box('bank', x, y - .02, 0, w + .05, d + .10, .012); z = .012; ix, iy = .036, .060; frus(m, 'wallb', 'deck', x, y, z, w, d, h, ix, iy); S = face(x, y, z, w, d, h, ix, iy, 0, 0)
    for s in (-1, 1):
        a, b, A, B = .034, S.W - .022, .030, S.W - ix - .012; bar(m, 'ribd', S, *sorted((s * a, s * b)), *sorted((s * A, s * B)), .06, .84, .001); n = 10
        for i in range(n + 1): f = i / n; u, v = s * (a + (b - a) * f), s * (A + (B - A) * f); bar(m, 'rib', S, u - .0032, u + .0032, v - .0029, v + .0029, .06, .84, .0045)
        bar(m, 'dim', S, *sorted((s * a, s * (S.W - .012))), *sorted((s * A, s * (S.W - ix - .004))), .84, .97, .002)
        for i in range(4): u = s * (a + (b - a) * (.30 + .12 * i)); bar(m, 'slit', S, u - .003, u + .003, u - .003, u + .003, .06, .06 + .22 - .03 * i, .0052)
        P = [(s * .030, .17), (s * .022, 1.12)]; e = .030; u0, v0 = P[0][0], P[1][0]; q = [S(u0 - .004, 0, 0), S(u0 + .004, 0, 0), S(v0 + .004, 1.13, 0), S(v0 - .004, 1.13, 0)]; g = [S(u0 - .004, 0, e), S(u0 + .004, 0, e), S(v0 + .004, 1.13, e * .8), S(v0 - .004, 1.13, e * .8)]; m.add('head', q + g, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])          # 入口两边的斜板，高过屋顶
        m.box('wall', x + s * .0125, y - d / 2 + .010, z, .0055, .010, h * .8)
    bar(m, 'slit', S, -.026, .026, -.018, .018, 0, .97, .0015); m.box('dim', x, y - .018, z + h * .80, .036, .05, h * .28)
    W, D = w - 2 * ix, d - 2 * iy; zt = z + h
    for s in (-1, 1): cx = x + s * (W / 4 + .018); m.box('head', cx, y - .006, zt - .004, W / 2 - .008, D + .052, .012); m.box('dim', cx, y + .006, zt + .008, W / 2 - .040, D * .62, .009); m.box('fin', cx, y + .006, zt + .017, W / 2 - .034, D * .7, .003)
    for s in (-1, 1):                                   # 推到跟前才看得见的石板缝（近景那份没有）
        cx = x + s * (W / 4 + .018); w2, d2 = W / 2 - .034, D * .7
        for t in (-.27, .27): m.box('dim', cx + t * w2, y + .006, zt + .0199, .00030, d2, .00022)
        m.box('dim', cx, y + .006 + d2 * .36, zt + .0199, w2, .00030, .00022)
    E = face(x, y, z, w, d, h, ix, iy, 0, 1); bar(m, 'fin', E, -.075, -.060, -.030, -.022, 0, .97, .005); bar(m, 'slit', E, -.02, .03, -.012, .012, .1, .7, .001)
    for s in (-1, 1): cat(m, x + s * .125, y - .168, .105)
    for i in range(3): m.box('road', x, y - d / 2 - .012 - i * .010, 0, .075, .012, .022 - i * .004)

# ---------- 房子、树、船 ----------
def hut(m, x, y, w, d, h, a, c, z=ZG):
    """一间平顶房：墙比顶深一档"""
    P = rect(x, y, w, d, a); m.add('w' + c, [(*p, z - .004) for p in P] + [(*p, z + h) for p in P], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]); m.add('r' + c, [(*p, z + h) for p in P], [(0, 1, 2, 3)])
def win(m, x, y, z, w, d, h, a, n, k='slit', ww=.0045):
    """南墙上一排黑窗"""
    ca, sa = math.cos(a), math.sin(a)
    for i in range(n): u = ((i + .5) / n - .5) * w * .92; v = -d / 2 - .0006; X, Y = x + ca * u - sa * v, y + sa * u + ca * v; m.add(k, [(X - ca * ww / 2, Y - sa * ww / 2, z), (X + ca * ww / 2, Y + sa * ww / 2, z), (X + ca * ww / 2, Y + sa * ww / 2, z + h), (X - ca * ww / 2, Y - sa * ww / 2, z + h)], [(0, 1, 2, 3)])
def highrise(m, r, x, y, a, h, c=None):
    """瘦高的小楼：墙上竖条分明"""
    w, d = r.uniform(.022, .032), r.uniform(.018, .024); c = c or r.choice('abacade'); hut(m, x, y, w, d, h, a, c); n = 3 if w < .027 else 4; win(m, x, y, ZG + .010, w, d, h - .018, a, n, 'slit' if c != 'c' else 'dim', .0042); m.box('r' + c, x, y, ZG + h, w + .003, d + .003, .003, a); m.box('dim', x + .003, y + .002, ZG + h + .003, w * .4, d * .4, .006, a)
def tree(m, r, x, y, s, k, z=ZG):
    a = r.uniform(0, 1); h = s * r.uniform(1.3, 1.8); R = [(x + q * s * math.cos(a + i * pi / 3), y + q * s * math.sin(a + i * pi / 3), z + t * h) for q, t in ((.72, .02), (1, .42), (.62, .86)) for i in range(6)]
    m.add('leafd', R[:12], [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]); m.add(k, R[6:] + [(x, y, z + h)], [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12) for i in range(6)])
def cypress(m, r, x, y, h, z=ZG): s = h * .17; m.prism('leafd', poly(5, s * .8, r.random(), x, y), z, z + h * .35, 1.25); m.prism('leafb', poly(5, s, r.random(), x, y), z + h * .35, z + h, .1)
def grove(m, r, x, y, w, d, a=0, dens=1.0):
    ca, sa = math.cos(a), math.sin(a); n = max(3, int(w * d / .00015 * dens)); k = 'leafa' if fine(x, y, 3) > .5 else 'leafb'
    for _ in range(n): u, v = r.uniform(-.5, .5) * w, r.uniform(-.5, .5) * d; tree(m, r, x + ca * u - sa * v, y + sa * u + ca * v, r.uniform(.0065, .0115), k if r.random() < .8 else ('leafb' if k == 'leafa' else 'leafa'))
def palm(m, r, x, y, h=.055, z=ZG):
    t = r.uniform(0, 6.3); lx, ly = .10 * h * math.cos(t), .10 * h * math.sin(t); m.beam('trunk', (x, y, z), (x + lx * .4, y + ly * .4, z + h * .55), .0048, .003); m.box('trunk', x + lx * .2, y + ly * .2, z, .0045, .0045, h * .5); m.box('trunk', x + lx * .6, y + ly * .6, z + h * .45, .0042, .0042, h * .55); X, Y, Z = x + lx, y + ly, z + h; n = 8; L = h * .42
    for i in range(n):
        b = t + i * 2 * pi / n + r.uniform(-.2, .2); c, s = math.cos(b), math.sin(b); w = .0036; P = lambda q, zz, ww: [(X + c * q - s * ww, Y + s * q + c * ww, zz), (X + c * q + s * ww, Y + s * q - c * ww, zz)]; m.add('palm', P(0, Z, w * .6) + P(L * .5, Z + h * .05, w) + P(L, Z - h * .13, w * .35), [(0, 1, 3, 2), (2, 3, 5, 4)])
def awning(m, x, y, z, w, d, a, k, sag):
    """横拉的布棚：两头系住，中间软软地垂"""
    ca, sa = math.cos(a), math.sin(a); V = []; n = 5
    for i in range(n + 1):
        for j in (-1, 1): u = i / n - .5; V.append((x + ca * u * w - sa * j * d / 2 * (1 - .12 * (1 - 4 * u * u)), y + sa * u * w + ca * j * d / 2 * (1 - .12 * (1 - 4 * u * u)), z - sag * (1 - 4 * u * u)))
    m.add(k, V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)])
def yacht(m, x, y, a, l=.038, sail=False):
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v: (x + ca * u * l - sa * v * l, y + sa * u * l + ca * v * l); H = [T(-.5, -.15), T(.22, -.17), T(.5, 0), T(.22, .17), T(-.5, .15)]; z = -.034; m.prism('boat', H, z, z + .009, 1.08)
    if sail: m.box('boat', *T(.05, 0), z, .0038, .0038, .062); m.add('white', [(*T(-.42, 0), z + .012), (*T(.0, .01), z + .012), (*T(.03, 0), z + .058)], [(0, 1, 2)])
    else: m.box('boat', *T(-.10, 0), z + .009, l * .48, l * .22, .006, a); m.box('slit', *T(-.06, 0), z + .011, l * .5, l * .235, .0022, a); m.box('boat', *T(-.16, 0), z + .015, l * .26, l * .17, .004, a)

# ---------- 铺地：地面、堤岸、水、路 ----------
def ground(m, r):
    def zf(x, y): e = rim(x, y) + .085; return ZG if e < 0 else max(-.05, ZG - e * .30)
    s = .05; n = 24
    for i in range(-n, n):
        for j in range(-n, n):
            x, y = (i + .5) * s, (j + .5) * s
            e = rim(x, y) + .085; t = wave(x * 2.3, y * 2.3, 3) * .5 + fine(round(x / .1) * .1, round(y / .07) * .07, 7) * .5; k = 'grass' if t > .60 else 'soil' if t > .47 else 'sand'
            if e < .07:
                for q in ([rect(x, y, s, s)] if e < -.05 else [rect(x + a * s / 3, y + b * s / 3, s / 3, s / 3) for a in (-1, 0, 1) for b in (-1, 0, 1)]):
                    for p in cut(q, WET): flat(m, k, p, zf)
    AC = sum(WC, []); lay = lambda k, S, L, z, f=0: [flat(m, k, p, z if f else sink(z)) for q0 in S for q in longs(q0) for p in cut(q, L)]
    for s in (-1, 1):                                                                              # 河堤：垂直的石壁，墙头一条亮边，外侧一条浅色大路
        for q0 in strip(BANK[-s], *sorted((s * .0475, s * .0625))):
            for q in longs(q0): pad(m, 'quay', q, ends(.0008, -s), -.3); [pad(m, 'head', p, ends(ZR + .002, -s), -.05) for p in cut(q, AC)]
        for a, b, k, z in ((.0625, .0965, 'road', ZR), (.0965, .1035, 'ochre', ZG + .0014), (.077, .0800, 'plot', ZR + .0006)): [flat(m, k, p, ends(z, -s)) for q0 in strip(BANK[-s], *sorted((s * a, s * b))) for q in longs(q0) for p in cut(q, AC)]
    for i, (P, w, b, c) in enumerate(CANAL):
        oth = WR + sum((WC[j] for j in range(len(CANAL)) if j != i), []); lay('water', [q for _, q in WC[i]], WR + sum(WC[:i], []), ZW, i == 5); dz = (i + 1) * .0003
        for s in (-1, 1):
            for q0 in strip(P, *sorted((s * w / 2, s * (w / 2 + .0055))), c): [pad(m, 'head', p, sink(ZR + .001 + dz), -.004 if rim(*p[0]) < -.08 else -.05) for q in longs(q0) for p in cut(q, oth)]
            for a, e, k, z in ((w / 2 + .0055, w / 2 + b, 'road', ZR), (w / 2 + b, w / 2 + b + .010, 'ochre', ZG + .0016)): lay(k, strip(P, *sorted((s * a, s * e)), c), oth, z + dz)
    m.box('bank', .47, -.812, -.05, .092, .026, .05 + ZR + .004); m.box('head', .47, -.801, -.05, .036, .008, .05 + ZR + .007); m.box('ochre', .47, -.829, -.05, .104, .010, .05 + ZG + .002)          # 东南那条渠的尽头砌死
    for i, (P, w) in enumerate(ROADS):
        lay('road', strip(P, -w / 2, w / 2), WET, ZR - .0006 - i * .00025)
        for s in (-1, 1): lay('ochre', strip(P, *sorted((s * w / 2, s * (w / 2 + .005)))), WET, ZG + .0004 + i * .00007)
def ringplaza(m, r):
    """圆环里头：中间直渠两边各半个广场；左右各一块三角形土色铺地，右边三角里有个白菱形；右半边一条高架路折着穿过去"""
    x, y = RC; own = sum(WC, [])
    I = [(x + (RE if math.cos(t) > 0 else -RE) + (RR - .044) * math.cos(t), y + (RR - .044) * math.sin(t)) for t in [(i + .5) * pi / 20 - pi / 2 for i in range(40)]]; c = (x, y)
    for i in range(40): [flat(m, 'plot', p, ZG + .0022) for p in cut([c, I[i], I[(i + 1) % 40]], own)]
    for P, k in (([(x - .160, y + .050), (x - .160, y - .040), (x - .062, y - .004)], 'ochre'), ([(x + .054, y), (x + .128, y - .072), (x + .128, y + .072)], 'ochre'), ([(x - .060, y + .006), (x - .060, y + .020), (x - .160, y + .062), (x - .160, y + .048)], 'road'), ([(x - .060, y - .070), (x - .060, y - .055), (x - .150, y - .085), (x - .142, y - .100)], 'ochre')): [flat(m, k, p, ZG + .0036) for p in cut(P if area(P) > 0 else P[::-1], own)]
    flat(m, 'wtri', [(x + .0235, y), (x - .0235, y + .046), (x - .0235, y - .046)], ZW + .0012)                  # 官方图里直渠的水面上也压着一块三角
    flat(m, 'white', [(x + .098, y - .013), (x + .107, y), (x + .098, y + .013), (x + .089, y)], ZG + .005); m.box('slit', x - .105, y - .03, ZG, .026, .014, .0045); m.box('fin', x - .105, y - .02, ZG, .034, .006, .008)
    E = [(x + .142, y + .245), (x + .142, y - .222), (x + .185, y - .275), (x + .262, y - .275)]
    for q in strip(E, -.013, .013): m.prism('road', q, .017, .0215)
    for s in (-1, 1): [m.prism('head', q, .0215, .0245) for q in strip(E, *sorted((s * .013, s * .0095)))]
    for q in strip(E, -.0022, .0022): flat(m, 'ochre', q, .0222)
    for t in range(9): m.box('quay', E[0][0], E[0][1] - .02 - t * .052, -.01, .014, .012, .027)
def plots(m):
    """空地上一块块浅色、土黄的三角和斜条铺地（官方图圆环四周就是这样）"""
    L = WET + [(bb(q), q) for P, w, b, c in CANAL for q in strip(P, -w / 2 - b, w / 2 + b, c)]
    for k, P in (('plot', [(-.66, -.09), (-.50, -.09), (-.62, -.22)]), ('ochre', [(-.665, -.24), (-.605, -.24), (-.665, -.33)]), ('plot', [(-.665, -.36), (-.60, -.40), (-.52, -.53), (-.665, -.46)]), ('ochre', [(-.60, -.46), (-.53, -.515), (-.66, -.53)]), ('plot', [(-.22, -.54), (-.16, -.50), (-.16, -.60), (-.24, -.60)]), ('road', [(-.78, -.56), (-.64, -.56), (-.58, -.62), (-.70, -.62)]), ('ochre', [(-.56, -.60), (-.50, -.60), (-.56, -.68)]), ('plot', [(.50, -.48), (.58, -.48), (.58, -.56), (.53, -.56)]), ('ochre', [(.62, -.48), (.82, -.48), (.76, -.52), (.62, -.52)]), ('plot', [(.30, -.40), (.44, -.40), (.44, -.36), (.36, -.33)]), ('road', [(.02, .20), (.10, .19), (.05, .15)]), ('ochre', [(-.05, -.50), (.02, -.44), (-.05, -.40)])): [flat(m, k, p, ZG + .0020) for p in cut(P if area(P) > 0 else P[::-1], L)]
    r = random.Random(8)
    for x0, y0, x1, y1, n in ((-.67, -.52, -.50, -.10, 60), (-.24, -.66, -.14, -.48, 24), (.48, -.52, .84, -.44, 40), (-.60, -.70, -.42, -.56, 40)):
        for _ in range(n): p = rect(r.uniform(x0, x1), r.uniform(y0, y1), .0055, .0045); len(cut(p, L)) == 1 and cut(p, L)[0] is p and flat(m, 'ochre', p, ZG + .0026)
def bridge(m, p, q, w, z=ZR, piers=0):
    d = (q[0] - p[0], q[1] - p[1]); l = hyp(*d); a = math.atan2(d[1], d[0]); x, y = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; m.box('quay', x, y, z - .004, l, w, .006, a); m.box('road', x, y, z + .002, l, w * .94, .0016, a); nx, ny = -d[1] / l, d[0] / l
    for s in (-1, 1): m.box('head', x + nx * s * w * .46, y + ny * s * w * .46, z + .002, l * 1.02, .0042, .0058, a)
    for i in range(piers): f = (i + 1) / (piers + 1); m.box('quay', p[0] + d[0] * f, p[1] + d[1] * f, -.2, .010, w * .9, .2 + z, a)
def sluice(m, x, y, a, w):
    """渠口的水闸：两个墩子夹一道横梁"""
    c, s = math.cos(a), math.sin(a)
    for t in (-1, 1): m.box('wall', x - s * t * (w / 2 + .012), y + c * t * (w / 2 + .012), -.05, .026, .020, .096, a); m.box('head', x - s * t * (w / 2 + .012), y + c * t * (w / 2 + .012), .046, .030, .024, .005, a)
    m.box('quay', x, y, .020, .014, w + .01, .012, a); m.box('head', x, y, .032, .018, w + .01, .003, a)

# ---------- 街区 ----------
def ok(P, e=.0): return all(room(x, y) > e for x, y in P)
def cell(m, r, x, y, w, d, a, kind, h0):
    """一格街坊：房、树、院子或空地"""
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v); c = r.choice('aabccdd'); q = fine(x, y, 1)
    if kind == 'yard':
        if rim(x, y) > -.12: return
        if r.random() < .5: s = r.uniform(-.3, .3) * w; flat(m, 'plot' if r.random() < .7 else 'ochre', [T(-w * .5, -d * .42), T(w * .42, -d * .42), T(w * .5 + s * .2, d * .42), T(-w * .42 + s * .2, d * .42)], ZG + .0026)
        for _ in range(r.randint(2, 6)): m.box('ochre', *T(r.uniform(-.5, .5) * w, r.uniform(-.5, .5) * d), ZG, .005, .004, .0026, a)
        if r.random() < .3: p = T(r.uniform(-.3, .3) * w, r.uniform(-.2, .3) * d); tree(m, r, *p, .009, 'leafa')
        return
    if rim(x, y) < -.12: flat(m, 'grass' if kind == 'tree' else 'soil', [T(-w * .56, -d * .56), T(w * .56, -d * .56), T(w * .56, d * .56), T(-w * .56, d * .56)], ZG + (.0008 if kind == 'tree' else .0004))
    if kind == 'tree':
        grove(m, r, x, y, w * 1.02, d * .95, a, .85)
        if r.random() < .35: hut(m, *T(r.uniform(-.25, .25) * w, -d * .1), .018, .014, .022, a, c)
        if r.random() < .4: [cypress(m, r, *T((i - 1) * .011, d * .2), r.uniform(.030, .045)) for i in range(3)]
        return
    if kind == 'tower':
        k = 2 if w > .05 else 1
        for i in range(k): highrise(m, r, *T((i - (k - 1) / 2) * w * .5, r.uniform(-.1, .1) * d), a, r.uniform(.064, .100) * (1 if r.random() < .8 else .75))
        [tree(m, r, *T(r.uniform(-.5, .5) * w, -d * .45), .008, 'leafb') for _ in range(3)]; return
    p = r.random(); h = h0 * (.7 + .6 * q)
    if p < .24:                                                                                  # 一间大的，顶上再叠一间小的
        W, D = w * .90, d * .80; hut(m, *T(0, 0), W, D, h * 1.15, a, c); s = r.choice((-1, 1)); hut(m, *T(s * W * .22, D * .12), W * .42, D * .5, .011, a, c, ZG + h * 1.15); win(m, *T(0, 0), ZG + h * .45, W, D, h * .38, a, max(2, int(W / .012)))
    elif p < .58:                                                                                # 两三间并排，高低不齐
        n = 2 if w < .046 else 3; W = w / n
        for i in range(n): D = d * r.uniform(.7, .94); hh = h * r.uniform(.7, 1.45); cc = r.choice((c, c, 'a', 'b', 'd')); p2 = T((i + .5) * W - w / 2, (d * .8 - D) * .3); hut(m, *p2, W * .90, D, hh, a, cc); r.random() < .6 and win(m, *p2, ZG + hh * .5, W * .84, D, hh * .3, a, 2)
    elif p < .82:                                                                                # 院子：后面一排，两边厢房
        hut(m, *T(0, d * .24), w * .88, d * .32, h * 1.1, a, c); hut(m, *T(-w * .33, -d * .14), w * .22, d * .44, h * .8, a, c); r.random() < .6 and hut(m, *T(w * .33, -d * .14), w * .22, d * .44, h * .7, a, c); tree(m, r, *T(.02 * w, -d * .15), .0085, 'leafa')
    else:                                                                                        # 前后两排小的
        for j in (-1, 1):
            n = max(2, int(w / .017))
            for i in range(n):
                if r.random() < .86: hut(m, *T((i + .5) * w / n - w / 2, j * d * .25), w / n * .84, d * .38, h * r.uniform(.6, 1.1), a, r.choice((c, c, 'a')))
    for _ in range(r.randint(1, 5)): tree(m, r, *T(r.uniform(-.55, .55) * w, r.choice((-.5, .5)) * d), r.uniform(.006, .0095), r.choice(('leafa', 'leafb')))
def quarter(m, r, x0, y0, x1, y1, a=0, mix=(.52, .28, .16, .04), h0=.030, size=1.0, seed=0):
    """一片街区：一行一行地排，先量这一行哪几段是空的，再把每一段排满；每两行空出一条巷子"""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; ca, sa = math.cos(a), math.sin(a); X, Y = (x1 - x0) / 2, (y1 - y0) / 2; v = -Y; row = 0; st = .006; N = int(2 * X / st); T = lambda u, w: (cx + ca * u - sa * w, cy + sa * u + ca * w)
    while v < Y:
        D = size * r.uniform(.032, .044); free = [all(room(*T(-X + (i + .5) * st, v + D * q)) > 0 for q in (.02, .5, .98)) for i in range(N)]; runs = []; i = 0
        if not any(free) and D > .03: D = .024; free = [all(room(*T(-X + (i + .5) * st, v + D * q)) > 0 for q in (.02, .5, .98)) for i in range(N)]
        while i < N:
            j = i
            while j < N and free[j]: j += 1
            if j - i > 3: runs.append((-X + i * st, -X + j * st))
            i = max(j, i + 1)
        if not runs: v += .006; continue
        for A, B in runs:
            u = A; u += r.uniform(0, .008) if B - A > .1 else 0
            while B - u > .016:
                W = size * r.choice((.032, .038, .046, .054, .062)); W = B - u if B - u < W * 1.45 and B - u < .07 else min(W, B - u); c = u + W / 2; u += W + (.012 if r.random() < .14 else .004); x, y = T(c, v + D / 2); e = rim(x, y)
                if e > .06 or (e > -.23 and r.random() < (e + .24) * 2.7): continue
                t = wave(x * 1.6, y * 1.6, seed) * .55 + fine(x, y, seed) * .45; b = mix[1] * (.35 + 1.3 * t); q = r.random(); g = mix[2] * (1.9 - 1.8 * t); cell(m, r, x, y, W, D, a, 'tree' if q < b else 'yard' if q < b + g else 'tower' if q < b + g + mix[3] else 'house', h0)
        row += 1; v += D + (.012 if row % 2 == 0 else .003)
def bazaar(m, r):
    """老大巴扎：窄街、挤在一起的白灰小楼，街上横拉黄和暗红的布棚"""
    x0, x1, y0, y1 = -.815, -.625, -.068, .172; A = []; a = 0
    for sx in (-.765, -.690): A.append((sx, .016, y0, y1))                                        # 南北向两条窄街
    v = y0; row = 0
    while v < y1 - .015:
        D = r.uniform(.026, .034); u = x0
        if abs(v + D / 2 - .03) < .030: v = .046; row = 0; continue
        while u < x1 - .012:
            W = r.uniform(.020, .032); c = u + W / 2; u += W + .0022
            if any(abs(c - s) < g / 2 + W / 2 for s, g, _, _ in A): u = next(s + g / 2 for s, g, _, _ in A if abs(c - s) < g / 2 + W / 2) + .001; continue
            if room(c, v + D / 2) < .012: continue
            h = r.uniform(.030, .056); c2 = r.choice('aacb'); k = 'white' if r.random() < .34 else 'r' + c2; hut(m, c, v + D / 2, W, D * .94, h, a, c2); m.box(k, c, v + D / 2, ZG + h, W + .001, D * .94 + .001, .003); r.random() < .7 and win(m, c, v + D / 2, ZG + h * .5, W, D * .94, h * .3, a, 2)
            if r.random() < .35: hut(m, c + W * .18, v + D * .6, W * .45, D * .4, .012, a, c2, ZG + h + .003)
        v += D + .003; row += 1
    for sx, y, w, d, k in ((-.765, .160, .040, .030, 'yellow'), (-.690, .150, .042, .034, 'red'), (-.765, .122, .046, .036, 'red'), (-.690, .108, .046, .034, 'yellow'), (-.765, .080, .042, .034, 'yellow'), (-.690, .072, .040, .028, 'red'), (-.765, -.010, .046, .034, 'red'), (-.690, -.020, .046, .036, 'yellow'), (-.765, -.050, .042, .030, 'yellow')): awning(m, sx, y, .054, w, d, r.uniform(-.12, .12), k, .008)
    for x, k, w in ((-.812, 'red', .040), (-.728, 'yellow', .050), (-.648, 'red', .046), (-.585, 'yellow', .040), (-.530, 'red', .036), (-.470, 'white', .036)): awning(m, x, .032, .046, w, .034, r.uniform(-.1, .1), k, .007)
    for _ in range(26): m.box('gem', r.uniform(-.82, -.40), .03 + r.uniform(-.010, .010), ZR - .001, .0075, .0065, .003, r.uniform(0, .6))
    for _ in range(14): m.box('gem', r.choice((-.765, -.690)) + r.uniform(-.006, .006), r.uniform(y0, y1), ZG, .0075, .0065, .003)
def folded(m, x, y, w, d, n=4):
    """官方图城中间那几片折起来的白屋面：一排低矮的折板，一面亮一面暗，不收成尖"""
    m.box('plot', x, y, 0, w + .03, d + .03, ZG + .004); p = w / n; q = .30 * p
    for i in range(n):
        a = x - w / 2 + i * p; h = (.034, .046, .038, .050, .036)[i % 5]; o = (.006, -.004, .008, 0)[i % 4]; A, B, C = (a, y - d / 2 + o), (a + q, y - d / 2 + o - .004), (a + p, y - d / 2 + o); A2, B2, C2 = (a, y + d / 2), (a + q + .006, y + d / 2 - .004), (a + p, y + d / 2); z = ZG
        m.add('dim', [(*A, z), (*C, z), (*C, z + .012), (*B, z + h), (*A, z + .012)], [(0, 1, 2, 3, 4)]); m.add('white', [(*B, z + h), (*C, z + .012), (*C2, z + .012), (*B2, z + h * .72)], [(0, 1, 2, 3)]); m.add('fin', [(*A, z + .012), (*B, z + h), (*B2, z + h * .72), (*A2, z + .012)], [(0, 1, 2, 3)]); m.add('slit', [(a + p * .30, y - d / 2 + o - .0046, z), (a + p * .62, y - d / 2 + o - .0046, z), (a + p * .40, y - d / 2 + o - .0046, z + h * .55)], [(0, 1, 2)])
def planter(m, r, x, y, w, d, a=0):
    """土黄边框里一长条树"""
    block(x, y, max(w, d) if a else w + .012, max(w, d) if a else d + .012); m.box('ochre', x, y, 0, w + .012, d + .012, ZG + .003, a); m.box('grass', x, y, 0, w, d, ZG + .004, a); grove(m, r, x, y, w * .9, d * .94, a, 1.15); L = max(w, d); ca, sa = (math.cos(a), math.sin(a)) if w > d else (-math.sin(a), math.cos(a))
    for i in range(int(L / .035)): u = (i + .5) * .035 - L / 2; cypress(m, r, x + ca * u, y + sa * u, r.uniform(.032, .046))

# ---------- 总装 ----------
def build(m):
    r = random.Random(5307); BIG.clear(); ground(m, r); giant(m); museum(m); temple(m); ringplaza(m, r); plots(m)
    for x, y, w, d, h, s in ((-.70, .50, .25, .18, .152, 'plain'), (.46, .45, .23, .165, .140, 'slits'), (-.60, .92, .16, .11, .092, 'plain'), (.385, .77, .19, .13, .120, 'plain'), (.645, .70, .15, .12, .110, 'slot'), (.78, .16, .19, .145, .125, 'plain'), (.32, -.70, .16, .115, .092, 'slits'), (.70, -.60, .16, .115, .088, 'plain')): block(x, y - .01, w + .04, d + .06); mastaba(m, x, y, w, d, h, 0, style=s, k='wall' if h > .115 else 'wallb')
    teeth(m, .42, .300, .17, .062, .052); teeth(m, -.66, .305, .15, .055, .046)
    for x, y, h in ((-.445, .300, .30), (.225, .300, .34), (-.455, -.098, .25), (.53, .285, .27), (-.110, -.105, .22), (.33, -.44, .24)): obelisk(m, x, y, h)
    for x, y, a, w in ((.575, .22, 0, .040), (.300, -.06, 0, .048), (.140, -.55, 0, .036)): sluice(m, x, y, a, w)
    for x, y, w, d in ((-.215, -.62, .030, .105), (-.460, -.60, .032, .100), (-.01, -.005, .15, .020), (-.02, -.44, .034, .10), (-.02, .28, .12, .022), (-.24, .28, .10, .022)): planter(m, r, x, y, w, d)
    folded(m, .19, .085, .135, .062); block(.19, .085, .17, .09)
    for p, q, w in (((-.12, .19), (-.12, .25), .060), ((-.335, .19), (-.335, .25), .022), ((.27, .19), (.27, .25), .024), ((-.60, .19), (-.60, .25), .022), ((-.12, -.095), (-.12, -.025), .028), ((.12, -.095), (.12, -.025), .024), ((-.396, -.62), (-.324, -.62), .024), ((-.525, .46), (-.455, .46), .022), ((.27, -.58), (.27, -.52), .022), ((-.735, -.33), (-.655, -.33), .018)): bridge(m, p, q, w)
    bridge(m, (.387, .083), (.503, -.033), .032, .018, 2); bridge(m, (.278, -.306), (.150, -.224), .032, .018, 2); bridge(m, (-.24, -.832), (-.24, -.668), .028, .018, 2)
    bazaar(m, r); block(-.72, .052, .22, .26)
    quarter(m, r, -.33, -.03, .52, .19, 0, (.52, .34, .06, .10), .030, .95, 0)                     # 城中间，最密
    quarter(m, r, -.62, -.10, -.33, .19, 0, (.6, .22, .10, .06), .032, .92, 2); quarter(m, r, -1.05, -.07, -.82, .19, 0, (.6, .3, .1, 0), .028, .95, 2)
    quarter(m, r, -1.05, -.49, -.71, -.12, 0, (.5, .42, .10, .02), .027, .95, 4)                   # 尖角水渠里的一块
    quarter(m, r, -1.05, -1.0, -.40, -.53, 0, (.42, .52, .08, .02), .027, .95, 5); quarter(m, r, -.69, -.52, -.56, -.10, 0, (.4, .4, .2, 0), .024, .9, 5)
    quarter(m, r, -.15, -.66, .20, -.10, 0, (.42, .48, .12, .04), .026, .92, 1)
    quarter(m, r, -1.05, .24, -.42, 1.0, 0, (.5, .28, .16, .03), .026, 1.02, 3); quarter(m, r, .18, .25, .86, 1.0, 0, (.52, .28, .15, .04), .026, 1.02, 6); quarter(m, r, -.44, .78, .20, 1.0, 0, (.5, .3, .2, 0), .024, 1.05, 2)
    quarter(m, r, .30, -.10, 1.05, .56, 0, (.48, .30, .16, .04), .028, 1.0, 7); quarter(m, r, .10, -.90, 1.0, -.45, 0, (.46, .44, .09, .02), .027, .95, 8); quarter(m, r, -.55, -.92, .12, -.80, 0, (.4, .34, .26, 0), .022, 1, 9); quarter(m, r, .20, -.45, .47, -.06, 0, (.45, .32, .16, .05), .028, .92, 4); quarter(m, r, .82, -.45, 1.0, -.06, 0, (.4, .4, .2, 0), .024, 1, 4)
    for i in range(9): palm(m, r, -.075 + i * .026 + r.uniform(-.005, .005), -.268 + .012 * (i % 2), r.uniform(.050, .066))          # 神庙前一排棕榈
    for x in (-.165, -.075): [palm(m, r, x, .262 + i * .022, .050) for i in range(4)]
    for s in (-1, 1): [palm(m, r, .64 + s * u, -.425, r.uniform(.05, .062)) for u in (.04, .075, .180, .205)]; [tree(m, r, .64 + s * (.165 + .012 * j), -.352, .010, 'leafa') for j in range(2)]
    for P, off, st in ((RIVER, .1015, .034), (RIVER, -.1015, .036), (CANAL[0][0], .054, .030), (CANAL[0][0], -.054, .032), (CANAL[1][0], .052, .030), (CANAL[1][0], -.052, .026), (CANAL[3][0], .042, .036), (CANAL[4][0], .049, .030), (CANAL[4][0], -.049, .034)):          # 岸边的树：一段有一段没有
        L = offs(P, off); u = .02
        for i in range(len(L) - 1):
            p, q = L[i], L[i + 1]; l = hyp(q[0] - p[0], q[1] - p[1])
            while u < l:
                x, y = p[0] + (q[0] - p[0]) * u / l, p[1] + (q[1] - p[1]) * u / l; u += st * r.uniform(.6, 1.2)
                if rim(x, y) < .02 and wave(x * 2, y * 2, 5) > .42 and not any(bb_[0] < x < bb_[2] and bb_[1] < y < bb_[3] for bb_, _ in WET) and all(max(abs(x - a) - w, abs(y - b) - d) > .004 for a, b, w, d in BIG) and all(dseg(x, y, R[k], R[k + 1]) > w / 2 + .006 for R, w in ROADS for k in range(len(R) - 1)): palm(m, r, x, y, r.uniform(.036, .050)) if r.random() < .4 else tree(m, r, x, y, r.uniform(.007, .010), r.choice(('leafa', 'leafb')))
            u -= l
    for _ in range(46):
        t, q = r.uniform(0, 6.28), .125 * math.sqrt(r.random()); x, y = RC[0] + q * 1.2 * math.cos(t), RC[1] + q * math.sin(t)
        if abs(x - RC[0]) > .062: m.box('gem', x, y, ZG, .0078, .0068, .0062, t)
    for x, y, a, l, s in ((.560, .165, .79, .042, False), (.228, -.215, .98, .040, False), (.068, -.470, 1.05, .040, True), (.330, -.070, .95, .038, True), (.800, .490, 1.25, .042, False), (-.115, -.715, .4, .038, False)): yacht(m, x, y, a, l, s)

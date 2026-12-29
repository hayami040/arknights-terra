"""新汐斯塔：六边形的移动城市，汐斯塔近景的主城。照官方图 references/near/siesta/Avg_41_i01.png 搭。
南半边是风情街：一道弯弯的青色水池、红餐厅、喷泉、木栈道；北半边是围成一圈的玻璃高楼，楼脚外撇，像一座缺了顶的火山；四周塞满新街的砖楼；底下是履带和钢板。"""
from citykit import *
import random
MAT = {
    # 底盘
    'hull': ('#3a3444', .7, 0), 'hull2': ('#4d4559', .65, 0), 'seam': ('#25202e', .9, 0), 'track': ('#292331', .8, 0), 'wheel': ('#75688a', .6, 0), 'rim': ('#857887', .6, 0), 'hlamp': ('#ffb46a', .7, 1.2),
    # 地面
    'road': ('#51475a', .9, 0), 'walk': ('#8d7f8c', .85, 0), 'pave': ('#b3a1a1', .8, 0), 'pave2': ('#94838b', .8, 0), 'zebra': ('#c9bcc0', .8, 0), 
    # 水
    'deep': ('#1f7d76', .50, .075), 'mid': ('#309c92', .50, .105), 'shal': ('#4fc3ba', .50, .15), 'net': ('#5cc0b6', .6, .12), 'tile': ('#2a8b83', .50, .088), 'net2': ('#3fa79d', .6, .10), 'kerb': ('#c6bcb6', .65, 0), 'fall': ('#cfeeee', .5, .14), 'jet': ('#e6f7f8', .6, .22),
    # 白、红
    'white': ('#dcd5ce', .6, 0), 'stone': ('#c9bfba', .75, 0), 'red': ('#c4362c', .6, .05), 'coral': ('#d05f4b', .65, .02), 'dred': ('#8e2a26', .7, 0),
    'sred': ('#dd3323', .55, .30), 'neonr': ('#ff5a44', .6, 1.1), 'neony': ('#ffc24a', .6, 1.1),
    # 店面
    'pink': ('#e597ab', .7, 0), 'mint': ('#97ccb0', .7, 0), 'cream': ('#e2d6c2', .7, 0), 'board': ('#f1e8da', .7, .09), 'orange': ('#e08a4a', .7, 0), 'teal': ('#4fa39c', .7, 0),
    'shopd': ('#3b2f3a', .5, 0), 'shopw': ('#ffc080', .7, .80),
    # 新街砖楼
    'bpink': ('#c98a98', .8, 0), 'bpink2': ('#b57584', .8, 0), 'bgrey': ('#8d8296', .8, 0), 'bgrey2': ('#756b80', .8, 0), 'boch': ('#b58a5e', .8, 0), 'boch2': ('#a07650', .8, 0), 'bbrick': ('#9c5a4c', .8, 0), 'bbrick2': ('#84483f', .8, 0), 'bcream': ('#d3c3b4', .8, 0),
    'trim': ('#cfc0bb', .7, 0), 'trimd': ('#6b5560', .8, 0), 'rf1': ('#8b7d86', .9, 0), 'rf2': ('#6f6473', .9, 0), 'rf3': ('#a3918c', .9, 0), 'rf4': ('#b98792', .9, 0), 'rf5': ('#a98468', .9, 0), 'rf6': ('#8c5b52', .9, 0), 'rf7': ('#c2b0b0', .85, 0), 'win': ('#3a3040', .4, 0), 'winl': ('#ffc080', .7, .80), 'tank': ('#7b5a50', .8, 0), 'sky': ('#cdb9c4', .4, 0),
    # 高楼
    'g1': ('#a6c6ca', .30, 0), 'g2': ('#82a7b2', .30, 0), 'g3': ('#5b7d8c', .30, 0), 'g4': ('#40596c', .30, 0), 'g5': ('#2f4254', .3, 0), 'cap': ('#e6dade', .5, 0), 'cy': ('#a6e6ea', .6, .55),
    # 木、黑曜石、植物、石头
    'wood': ('#8f5f47', .8, 0), 'wood2': ('#76503f', .8, 0), 'wood3': ('#a97a5d', .8, 0), 'rail': ('#7a4f3c', .8, 0),
    'obs': ('#2b2730', .35, 0), 'obs2': ('#3d363f', .5, 0), 'fascia': ('#8c7a72', .7, 0),
    'palm': ('#4c7350', .8, 0), 'palm2': ('#3a5c47', .8, 0), 'trunk': ('#7a5f50', .9, 0), 'cact': ('#6f9e5c', .8, 0), 'tree': ('#3f5a45', .9, 0), 'rock': ('#efe7de', .8, .03),
    'ppl1': ('#e8c9b8', .8, 0), 'ppl2': ('#c4362c', .8, 0), 'ppl3': ('#4a3f58', .8, 0), 'stage': ('#ffe2bd', .7, .55),
}
D = .150                                                                        # 台面高
cos, sin, pi, hyp = math.cos, math.sin, math.pi, math.hypot

# ───────── 平面工具 ─────────
def inset(P, t):
    """逆时针多边形往里收 t"""
    n = len(P); L = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = hyp(X - x, Y - y) or 1e-9; L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    o = []
    for i in range(n):
        x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c
        if abs(k) < .02: o.append(((x + a * hyp(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) + u) / 2, (y + b * hyp(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) + v) / 2))
        else: s = ((u - x) * d - (v - y) * c) / k; o.append((x + a * s, y + b * s))
    return o
def edges(P): return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def ccw(P): return P if sum(a[0] * b[1] - b[0] * a[1] for a, b in edges(P)) > 0 else P[::-1]
def smooth(P, n=5):
    """过这些点的一圈圆滑曲线"""
    P = ccw(P); o = []; N = len(P)
    for i in range(N):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o
def rounded(P, R, n=4):
    """切角变圆角：直边保留，R 是圆角大小，可以每个角不同"""
    P = ccw(P); o = []; N = len(P); R = R if isinstance(R, (list, tuple)) else [R] * N
    for i in range(N):
        a, b, c = P[i - 1], P[i], P[(i + 1) % N]; la, lc = hyp(a[0] - b[0], a[1] - b[1]), hyp(c[0] - b[0], c[1] - b[1]); q = min(R[i], la * .48, lc * .48)
        if q < 1e-4: o.append(b); continue
        p0 = (b[0] + (a[0] - b[0]) / la * q, b[1] + (a[1] - b[1]) / la * q); p1 = (b[0] + (c[0] - b[0]) / lc * q, b[1] + (c[1] - b[1]) / lc * q)
        for k in range(n + 1): t = k / n; o.append(tuple((1 - t) ** 2 * p0[j] + 2 * t * (1 - t) * b[j] + t * t * p1[j] for j in (0, 1)))
    return o
def rect(x, y, w, d, a=0): ca, sa = cos(a), sin(a); return [(x + ca * i * w / 2 - sa * j * d / 2, y + sa * i * w / 2 + ca * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def dseg(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy + 1e-12))); return hyp(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)
def dpoly(p, P): return min(dseg(p, *e) for e in edges(P))
wave = lambda x, y, s=0: .5 + .25 * (sin(x * 11 + y * 5 + s) + sin(y * 13 - x * 7 + s * 2.3))

# ───────── 立体工具 ─────────
def flat(m, k, P, z): m.add(k, [(x, y, z) for x, y in P], [tuple(range(len(P)))])
def band(m, k, P, t, z, h):
    """沿一圈的矮墙：外面、顶面、里面"""
    I = inset(P, t); n = len(P); m.add(k, [(x, y, z) for x, y in P] + [(x, y, z + h) for x, y in P] + [(x, y, z + h) for x, y in I] + [(x, y, z) for x, y in I], [q for i in range(n) for j in ((i + 1) % n,) for q in ((i, j, n + j, n + i), (n + i, n + j, 2 * n + j, 2 * n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i))])
def annul(m, k, P, t0, t1, z):
    A, B = inset(P, t0), inset(P, t1); n = len(P); m.add(k, [(x, y, z) for x, y in A] + [(x, y, z) for x, y in B], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
def quad(m, k, x, y, z, w, h, n):
    """贴在墙上的一块：中心 (x,y)、底 z，n 是墙的外法线"""
    tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
def wedge(m, ks, kt, x, y, z, w, d, hn, hs, a=0):
    """单坡：北边高 hn、南边高 hs，坡面朝北，吃得到太阳"""
    P = rect(x, y, w, d, a); m.add(ks, [(*p, z) for p in P] + [(*p, z + h) for p, h in zip(P, (hs, hs, hn, hn))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); m.add(kt, [(*p, z + h) for p, h in zip(P, (hs, hs, hn, hn))], [(0, 1, 2, 3)])
def sides(x, y, w, d, a, back=False):
    """看得见的墙：中心、法线、宽"""
    for i in range(4):
        b = a + i * pi / 2; n = (sin(b), -cos(b)); W, E = (w, d) if i % 2 == 0 else (d, w)
        if back or n[1] < -.3 or n[0] > .6: yield x + n[0] * E / 2, y + n[1] * E / 2, n, W
def blob(m, k, r, x, y, z, s, hz=.8, n=7):
    J = lambda: r.uniform(.84, 1.14); a = r.random(); A = [(x + s * J() * cos(a + i * 2 * pi / n), y + s * J() * sin(a + i * 2 * pi / n), z) for i in range(n)]; B = [(x + s * .86 * J() * cos(a + .4 + i * 2 * pi / n), y + s * .86 * J() * sin(a + .4 + i * 2 * pi / n), z + s * hz * .8 * J()) for i in range(n)]; C = [(x + s * .4 * J() * cos(a + i * 2 * pi / n), y + s * .4 * J() * sin(a + i * 2 * pi / n), z + s * hz * 1.25) for i in range(n)]
    m.add(k, A + B + C, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [tuple(range(2 * n, 3 * n))])

# ───────── 占地：谁先摆谁占，后面的房子绕开 ─────────
G = .008
class Occ:
    def __init__(s): s.o = set()
    def mark(s, P, pad=0):
        x0, x1, y0, y1 = min(p[0] for p in P) - pad, max(p[0] for p in P) + pad, min(p[1] for p in P) - pad, max(p[1] for p in P) + pad
        for i in range(math.floor(x0 / G), math.ceil(x1 / G) + 1):
            for j in range(math.floor(y0 / G), math.ceil(y1 / G) + 1):
                c = (i * G, j * G)
                if (i, j) not in s.o and (inside(c, P) or (pad > 0 and dpoly(c, P) < pad)): s.o.add((i, j))
    def free(s, x, y, w, d, a):
        ca, sa = cos(a), sin(a); n, k = max(1, math.ceil(w / G)), max(1, math.ceil(d / G))
        for i in range(n + 1):
            for j in range(k + 1):
                u, v = (i / n - .5) * w, (j / k - .5) * d; X, Y = x + ca * u - sa * v, y + sa * u + ca * v
                if (round(X / G), round(Y / G)) in s.o or not inside((X, Y), CITY): return False
        return True
    def take(s, x, y, w, d, a): s.mark(rect(x, y, max(.004, w - .009), max(.004, d - .009), a))

# ───────── 平台外形：直边六边形，角切掉一点，边上几个小口 ─────────
V6 = [(cos(math.radians(a)), sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]
def outline():
    BAY = {0: [(.40, .52)], 1: [(.55, .66)], 2: [(.22, .30), (.62, .74)], 3: [(.24, .33), (.70, .78)], 4: [(.30, .39), (.72, .84)], 5: [(.30, .40), (.70, .78)]}; o = []
    for i in range(6):
        p, q = V6[i], V6[(i + 1) % 6]; L = hyp(q[0] - p[0], q[1] - p[1]); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); n = (-d[1], d[0]); at = lambda t, e=0: (p[0] + d[0] * L * t + n[0] * e, p[1] + d[1] * L * t + n[1] * e); o.append(at(.045))
        for a, b in BAY[i]: o += [at(a), at(a + .012, .024), at(b - .012, .024), at(b)]
        o.append(at(.955))
    return o
HX = outline(); CITY = inset(HX, .026)

def hull(m, r):
    m.prism('seam', inset(HX, .045), -.3, .07); m.prism('hull', HX, .066, D - .004); flat(m, 'road', HX, D); band(m, 'rim', inset(HX, -.003), .013, D - .012, .022); band(m, 'hull2', inset(HX, -.004), .010, .098, .005); band(m, 'seam', inset(HX, -.001), .02, .058, .010)
    for p, q in edges(HX):
        L = hyp(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (sin(a), -cos(a)); at = lambda s, e: (p[0] + cos(a) * s + n[0] * e, p[1] + sin(a) * s + n[1] * e); c = max(1, round(L / .078)); g = L / c
        for i in range(c):                                                       # 一段段钢板，板缝是暗的
            s = (i + .5) * g; e = r.choice((.004, .006, .008)); m.box('hull2' if r.random() < .28 else 'hull', *at(s, e - .008), .104, g - .008, .020, D - .118, a); m.box('hull2' if r.random() < .14 else 'hull', *at(s, e - .009), .070, g - .008, .018, .028, a)
            if n[1] < .2 and r.random() < .42:
                for k in range(r.choice((1, 1, 2, 3))): quad(m, 'hlamp', *at(s - .018 + k * .015, e + .0025), .117, .0065, .006, n)
            if r.random() < .3: quad(m, 'seam', *at(s + g * .2, e + .0024), .112, .016, .016, n)
        if L < .1: continue
        c = max(1, round(L / .150)); g = L / c
        for i in range(c):                                                       # 履带：一条条两头圆的长带子，里面一排轮子
            s = (i + .5) * g; l, h, t = min(.128, g - .02), .078, .034; z0 = -.012; R = h / 2; pf = [(-l / 2 + R + R * cos(b), R + R * sin(b)) for b in [pi / 2 + k * pi / 6 for k in range(7)]] + [(l / 2 - R + R * cos(b), R + R * sin(b)) for b in [-pi / 2 + k * pi / 6 for k in range(7)]]; N = len(pf)
            f = [(*at(s + u, -.012), z0 + w) for u, w in pf]; bk = [(*at(s + u, -.012 - t), z0 + w) for u, w in pf]; m.add('track', f + bk, [tuple(range(N))] + [(j, N + j, N + (j + 1) % N, (j + 1) % N) for j in range(N)])
            for k in range(4):
                u = -l / 2 + R + (l - 2 * R) * k / 3; rr = .021 if k in (0, 3) else .017; cc = [(*at(s + u + rr * cos(b), -.0105), z0 + R + rr * sin(b)) for b in [j * pi / 5 for j in range(10)]]; m.add('wheel', cc, [tuple(range(10))]); cc = [(*at(s + u + rr * .45 * cos(b), -.0100), z0 + R + rr * .45 * sin(b)) for b in [j * pi / 3 for j in range(6)]]; m.add('seam', cc, [tuple(range(6))])
            for u, w in [(-l / 2 + R + k * .0135, h - .003) for k in range(int((l - 2 * R) / .0135) + 1)]: m.box('wheel', *at(s + u, -.012), z0 + w, .006, .012, .006, a)
            m.box('hull', *at((i + 1) * g, -.030), -.02, .014, .034, .09, a)
    for i, (x, y) in enumerate(V6): m.prism('hull2', poly(6, .030, 0, x * .957, y * .957), D - .02, D + .016); m.prism('rim', poly(6, .021, 0, x * .957, y * .957), D + .016, D + .020)

# ───────── 水池 ─────────
L0, L1, L2, L3 = D + .005, D + .020, D + .036, D + .050
POOLS = {                                                                       # 岸线、水面高、圆角。相邻的池子共用一道白池沿，连起来是一道弯
    'w': ([(-.785, -.300), (-.775, -.395), (-.700, -.480), (-.612, -.520), (-.560, -.440), (-.540, -.385), (-.590, -.330), (-.600, -.250), (-.680, -.238), (-.755, -.250)], L2, .040),
    'sw': ([(-.600, -.530), (-.545, -.440), (-.490, -.475), (-.300, -.482), (-.293, -.565), (-.318, -.640), (-.330, -.728), (-.430, -.678), (-.530, -.612)], L1, .036),
    's': ([(-.283, -.578), (-.115, -.590), (-.018, -.618), (-.006, -.700), (-.024, -.770), (-.012, -.838), (-.105, -.838), (-.225, -.792), (-.318, -.735), (-.306, -.645)], L0, .036),
    'se': ([(-.004, -.622), (.100, -.582), (.225, -.522), (.283, -.556), (.292, -.640), (.262, -.715), (.195, -.775), (.100, -.828), (.002, -.838), (-.010, -.772), (.008, -.700)], L0, .040),
    'e': ([(.240, -.505), (.236, -.440), (.262, -.402), (.360, -.408), (.470, -.402), (.535, -.440), (.512, -.538), (.420, -.532), (.292, -.548)], L1, .034),
    'ee': ([(.548, -.435), (.500, -.390), (.516, -.330), (.530, -.262), (.610, -.236), (.735, -.246), (.785, -.310), (.772, -.392), (.700, -.462), (.600, -.508), (.528, -.536)], L2, .044),
    'f': ([(-.286, -.470), (-.284, -.345), (-.215, -.318), (-.128, -.330), (-.112, -.400), (-.108, -.500), (-.118, -.578), (-.283, -.566)], L1, .036),
    'c': ([(-.098, -.560), (-.096, -.470), (-.098, -.372), (-.010, -.338), (.110, -.350), (.180, -.408), (.228, -.440), (.228, -.512), (.100, -.570), (-.010, -.606), (-.100, -.580)], L0 + .003, .040),
    'n': ([(.252, -.392), (.256, -.318), (.300, -.268), (.395, -.252), (.492, -.262), (.506, -.322), (.490, -.378), (.420, -.394), (.340, -.398)], L2, .034),
}
def pool(m, r, P, z, kerb=.0095, net=.026, wall='kerb'):
    m.prism('stone', inset(P, .001), D - .01, z - .003); band(m, wall, P, kerb, z - .006, .0125); I = inset(P, kerb - .001); flat(m, 'shal', I, z); n = len(I); cx, cy = sum(p[0] for p in I) / n, sum(p[1] for p in I) / n; s0, s1 = r.uniform(0, 6), r.uniform(0, 6)
    for k, e, zz in (('mid', .009, .0005), ('deep', .030, .0010)):                 # 越往里越深，边界不匀
        Q = []
        for i, (x, y) in enumerate(I): l = hyp(x - cx, y - cy); t = i / n * 2 * pi; q = max(.25, 1 - e * (1 + .45 * sin(t * 3 + s0) + .35 * sin(t * 5 + s1)) / l); Q.append((cx + (x - cx) * q, cy + (y - cy) * q))
        flat(m, k, Q, z + zz)
    x0, x1, y0, y1 = min(p[0] for p in I), max(p[0] for p in I), min(p[1] for p in I), max(p[1] for p in I); R = {}; net *= .92                  # 水面的亮纹：抖过的六角网，断断续续
    def node(i, j):
        if (i, j) not in R: R[i, j] = (x0 + (i + .5 * (j % 2)) * net + r.uniform(-.34, .34) * net, y0 + j * net * .8 + r.uniform(-.34, .34) * net)
        return R[i, j]
    for i in range(int((x1 - x0) / net) + 2):
        for j in range(int((y1 - y0) / net / .8) + 2):
            for q in ((i + 1, j),) + (((i, j + 1),) if (i + j) % 2 else ()):
                a, b = node(i, j), node(*q)
                if r.random() > .45 + .6 * wave(a[0] * 2.2, a[1] * 2.2, s0) or not (inside(a, I) and inside(b, I)) or dpoly(a, I) < .004 or dpoly(b, I) < .004: continue
                l = hyp(b[0] - a[0], b[1] - a[1]) or 1; w = r.uniform(.0008, .0015); nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; e = r.uniform(-.22, .22) * l; mx, my = (a[0] + b[0]) / 2 + nx * e, (a[1] + b[1]) / 2 + ny * e; m.add('net', [(a[0] - nx * w * .5, a[1] - ny * w * .5, z + .0014), (mx - nx * w, my - ny * w, z + .0014), (b[0] - nx * w * .5, b[1] - ny * w * .5, z + .0014), (b[0] + nx * w * .5, b[1] + ny * w * .5, z + .0014), (mx + nx * w, my + ny * w, z + .0014), (a[0] + nx * w * .5, a[1] + ny * w * .5, z + .0014)], [(0, 1, 4, 5), (1, 2, 3, 4)])
    for _ in range(int((x1 - x0) * (y1 - y0) * 75)):                               # 泳圈和游水的人
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if not inside((x, y), I) or dpoly((x, y), I) < .012: continue
        if r.random() < .4: k = r.choice(('orange', 'red', 'cream')); C = poly(30, .0062, 0, x, y); band(m, k, C, .0034, z, .0035)
        else: m.box(r.choice(('ppl1', 'ppl1', 'ppl3')), x, y, z, .0036, .0036, .004)
def bottom(m, P, z, size=.0074):
    """推到跟前那一池：池底铺深浅两色的方砖，水面再加一层细的亮纹。另开一个随机数，别的东西的位置不变"""
    g = random.Random(41); I = inset(P, .034); x0, x1, y0, y1 = min(p[0] for p in I), max(p[0] for p in I), min(p[1] for p in I), max(p[1] for p in I)
    for i in range(int((x1 - x0) / size)):
        for j in range(int((y1 - y0) / size)):
            x, y = x0 + i * size, y0 + j * size
            if (i + j) % 2 and all(inside(q, I) for q in ((x, y), (x + size, y), (x + size, y + size), (x, y + size))): m.add('tile', [(x, y, z + .00115), (x + size, y, z + .00115), (x + size, y + size, z + .00115), (x, y + size, z + .00115)], [(0, 1, 2, 3)])
    for _ in range(int((x1 - x0) * (y1 - y0) * 26000)):
        x, y, a, l = g.uniform(x0, x1), g.uniform(y0, y1), g.uniform(-.5, .5) + (math.pi if g.random() < .5 else 0), g.uniform(.004, .010)
        q = [(x + math.cos(a) * l * t + math.sin(a) * b * l * math.sin(t * math.pi), y + math.sin(a) * l * t - math.cos(a) * b * l * math.sin(t * math.pi)) for b in (g.uniform(-.25, .25),) for t in (0, .2, .4, .6, .8, 1)]
        if not all(inside(v, I) for v in q): continue
        w = [.00012, .0003, .0004, .0004, .0003, .00012]; n = (-math.sin(a), math.cos(a))
        m.add('net2', [(v[0] + n[0] * k, v[1] + n[1] * k, z + .0013) for v, k in zip(q, w)] + [(v[0] - n[0] * k, v[1] - n[1] * k, z + .0013) for v, k in zip(q, w)], [(i, i + 1, i + 7, i + 6) for i in range(5)])
def fall(m, r, p, q, z1, z0):
    """小瀑布：从高池的边上挂下来，朝南一片"""
    a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (sin(a), -cos(a)); L = hyp(q[0] - p[0], q[1] - p[1]); c = max(3, round(L / .006)); m.beam('fall', (p[0], p[1], z1 + .004), (q[0], q[1], z1 + .004), .013, .003)
    for i in range(c): t = (i + .5) / c; e = .007 + r.uniform(0, .004); quad(m, 'fall' if r.random() < .8 else 'jet', p[0] + (q[0] - p[0]) * t + n[0] * e, p[1] + (q[1] - p[1]) * t + n[1] * e, z0, L / c * r.uniform(.75, 1.1), z1 + .006 - z0, n)
    for i in range(c): t = (i + .5) / c; blob(m, 'jet', r, p[0] + (q[0] - p[0]) * t + n[0] * .013, p[1] + (q[1] - p[1]) * t + n[1] * .013, z0, .0045, .6, 5)
class Mute:
    def add(s, *a, **k): pass
def rocks(m, r, L, z):
    """大白石头：几个大切面，棱磨圆，和里面那条街（art/orgs/volcano/street/parts.py 的 rock）是同一种。原来那种棱面的照样走一遍、不画出来，随机数取的次数才不变"""
    for i, (x, y, s) in enumerate(L):
        blob(Mute(), 'rock', r, x, y, z - .004, s, .95, 8); g = random.Random(round((x * 71 + y * 131) * 1e4)); C = []
        for _ in range(15): v = [g.gauss(0, 1) for _ in range(3)]; l = math.sqrt(sum(q * q for q in v)); C.append(([q / l for q in v], g.uniform(.72, .98)))
        n, k, V = 40, 22, []
        for a in range(k + 1):
            for b in range(n):
                t, p = math.pi * a / k, 2 * math.pi * b / n; d = (math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), -math.cos(t)); R = 0.
                for q, h in C:
                    c = sum(e * f for e, f in zip(d, q))
                    if c > .05: R += (c / h) ** 14
                R = min(1., R ** (-1 / 14)) if R > 0 else 1.; R = R * .9 + .08; V.append((x + d[0] * R * s * 1.05, y + d[1] * R * s * .98, z + s * .30 + d[2] * R * s * .80))
        m.add('rock', V, [(a * n + b, a * n + (b + 1) % n, (a + 1) * n + (b + 1) % n, (a + 1) * n + b) for a in range(k) for b in range(n)])

BA, BB = (-.498, -.648), (.222, -.296); BZ = D + .044; BW = .045                  # 木栈道
def boardwalk(m, r):
    L = hyp(BB[0] - BA[0], BB[1] - BA[1]); d = ((BB[0] - BA[0]) / L, (BB[1] - BA[1]) / L); n = (-d[1], d[0]); a = math.atan2(d[1], d[0]); zt = lambda s: BZ - .032 * max(0, (s - L + .24) / .24); at = lambda s, e=0: (BA[0] + d[0] * s + n[0] * e, BA[1] + d[1] * s + n[1] * e); c = round(L / .0125); g = L / c
    for i in range(c): s = (i + .5) * g; m.box(r.choice(('wood', 'wood', 'wood2', 'wood3', 'wood3')), *at(s, r.uniform(-.001, .001)), zt(s) - .004, g - .0012, BW, .004, a)
    for e in (-1, 1):
        for i in range(20): s0, s1 = i * L / 20, (i + 1) * L / 20; m.beam('wood2', (*at(s0, e * BW * .42), zt(s0) - .010), (*at(s1, e * BW * .42), zt(s1) - .010), .005, .0065); m.beam('rail', (*at(s0, e * BW * .49), zt(s0) + .0155), (*at(s1, e * BW * .49), zt(s1) + .0155), .0042, .0032)
        for i in range(17): s = (i + .5) * L / 17; m.box('rail', *at(s, e * BW * .49), zt(s) - .003, .0045, .0045, .0205, a)
        for i in range(14): s = .03 + i * (L - .10) / 13; m.box('white', *at(s, e * BW * .36), D - .002, .013, .012, zt(s) - D - .008, a)
    for i in range(4): m.box('white', *at(-.007 - i * .011), D, .012, BW + .012, BZ - D - .004 - i * .010, a)          # 西南头的白台阶
def fountain(m, r):
    x, y = -.202, -.425; z = L1; C = lambda R, n=22: poly(n, R, 0, x, y); m.prism('white', C(.058), z - .004, z + .010); band(m, 'white', C(.061), .007, z + .008, .006); flat(m, 'shal', C(.054), z + .0105); annul(m, 'mid', C(.054), .014, .028, z + .011); m.prism('white', C(.027, 14), z + .010, z + .020); flat(m, 'shal', C(.023, 14), z + .0205); m.prism('coral', C(.013, 10), z + .02, z + .028, .6)
    def spout(X, Y, dx, dy, H, R):
        N = 7; T = (0, .10, .22, .34, .46, .58, .70, .82, .92, 1); V = []
        for j, t in enumerate(T): q = R * (1 - t) ** .62 * (1 + .30 * (j % 2)) + .0004; V += [(X + dx * t + q * r.uniform(.8, 1.2) * cos(i * 2 * pi / N + j), Y + dy * t + q * r.uniform(.8, 1.2) * sin(i * 2 * pi / N + j), z + .020 + H * t) for i in range(N)]
        m.add('jet', V, [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(len(T) - 1) for i in range(N)])
    N = 14; T = [(0, .0135), (.05, .0165), (.12, .0178), (.20, .0180), (.29, .0165), (.38, .0148), (.48, .0122), (.58, .0098), (.68, .0074), (.78, .0053), (.88, .0032), (1, .0005)]; ph = [r.uniform(.72, 1.22) for _ in range(N)]
    m.add('jet', [(x + .0012 * sin(t * 9) + R * (ph[i] + r.uniform(-.10, .10)) * cos(i * 2 * pi / N), y + R * (ph[i] + r.uniform(-.10, .10)) * sin(i * 2 * pi / N), z + .020 + .200 * t) for t, R in T for i in range(N)], [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(len(T) - 1) for i in range(N)])
    for i in range(9): a = i * 2 * pi / 9 + .3; spout(x + .010 * cos(a), y + .010 * sin(a), .010 * cos(a), .010 * sin(a), r.choice((.045, .06, .08, .10)), .0052)
    for i in range(26): t = r.uniform(.05, .75); a = r.uniform(0, 6.28); R = .010 + .012 * (1 - t); blob(m, 'jet', r, x + R * cos(a), y + R * sin(a), z + .02 + .17 * t, r.uniform(.0018, .0034), 1.2, 5)
    for i in range(11):                                                          # 落下来的水花
        a = i * 2 * pi / 11 + .2; R = r.uniform(.026, .038); h = r.uniform(.035, .07); p = [(x + R * t * cos(a), y + R * t * sin(a), z + .02 + h * (4 * t * (1 - t)) * (1 - .3 * t) + .012 * (1 - t)) for t in (0, .25, .5, .75, 1)]
        for u, v in zip(p, p[1:]): m.beam('jet', u, v, .0042, .0036)
    for i in range(16): a = r.uniform(0, 6.28); R = r.uniform(.030, .046); blob(m, 'jet', r, x + R * cos(a), y + R * sin(a), z + .0105, r.uniform(.003, .0055), .6, 5)

# ───────── 红餐厅 ─────────
GLYPH = {'D': [(0, 0, 0, 6), (0, 6, 2.6, 6), (0, 0, 2.6, 0), (4, 1.2, 4, 4.8), (2.6, 6, 4, 4.8), (2.6, 0, 4, 1.2)], 'I': [(2, 0, 2, 6)], 'N': [(0, 0, 0, 6), (4, 0, 4, 6), (0, 6, 4, 0)], 'E': [(0, 0, 0, 6), (0, 6, 3.8, 6), (0, 3.1, 3, 3.1), (0, 0, 3.8, 0)], 'R': [(0, 0, 0, 6), (0, 6, 3.8, 6), (4, 6, 4, 3), (0, 3, 3.8, 3), (1.6, 3, 4, 0)]}
def word(m, s, x, y, z, h, w, gap, st, back=None):
    """朝南立着的一排字；st 是笔画粗，back 是垫在后面的白边"""
    X = x
    for ch in s:
        W = w * (.42 if ch == 'I' else 1); sx = w / 4
        for x0, z0, x1, z1 in GLYPH[ch]:
            if ch == 'I': x0 = x1 = W / 2 / sx
            p, q = (X + x0 * sx, z + z0 * h / 6), (X + x1 * sx, z + z1 * h / 6); l = hyp(q[0] - p[0], q[1] - p[1]); c, e = (q[0] - p[0]) / l, (q[1] - p[1]) / l
            for k, t, yy, dd in (((back, st + .0042, y + .003, .004),) if back else ()) + (('sred', st, y, .005),):
                f = [(p[0] - c * t / 2 - e * t / 2, p[1] - e * t / 2 + c * t / 2), (p[0] - c * t / 2 + e * t / 2, p[1] - e * t / 2 - c * t / 2), (q[0] + c * t / 2 + e * t / 2, q[1] + e * t / 2 - c * t / 2), (q[0] + c * t / 2 - e * t / 2, q[1] + e * t / 2 + c * t / 2)]; m.add(k, [(u, yy, v) for u, v in f] + [(u, yy + dd, v) for u, v in f], [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
        X += W + gap
DX, DY, DW, DD = -.378, -.408, .172, .098
def diner(m, r):
    z = D + .004; x, y, w, d = DX, DY, DW, DD; P = rounded(rect(x, y, w, d), [.022, .022, .006, .006], 5); m.prism('pave', rounded(rect(x, y - .006, w + .022, d + .030), .02), D, z); h1, h2 = .036, .024; m.prism('red', P, z, z + h1)
    for zz, k, o, hh in ((.0265, 'white', .0035, .0028), (.0325, 'white', .0050, .0032), (.0357, 'red', .0070, .0045), (.0402, 'white', .0050, .0022)): m.prism(k, inset(P, -o), z + zz, z + zz + hh)
    flat(m, 'dred', inset(P, .004), z + .0427); Q = rounded(rect(x + .006, y + .016, w * .80, d * .56), [.016, .016, .004, .004], 4); zz = z + .0424; m.prism('coral', Q, zz, zz + h2); m.prism('white', inset(Q, -.003), zz + h2 - .008, zz + h2 - .005); m.prism('red', inset(Q, -.005), zz + h2 - .003, zz + h2 + .002); flat(m, 'coral', inset(Q, .002), zz + h2 + .0025)
    for i in range(7): quad(m, 'shopw' if i in (1, 2, 4, 5) else 'shopd', x + .006 + (i - 3) * .018, y + .016 - d * .28 - .0006, zz + .004, .013, .010, (0, -1))
    f = y - d / 2 - .0006                                                        # 门脸：红墙上几块亮窗，左边一道红白条的雨棚
    for i, (u, ww) in enumerate(((-.060, .018), (-.036, .018), (-.006, .012), (.016, .020), (.042, .020), (.063, .012))): quad(m, 'shopw' if i in (0, 2, 3, 4) else 'shopd', x + u, f, z + .003, ww, .017 if i == 2 else .012, (0, -1))
    for i in range(12): u = x - .066 + i * .0062; m.add('white' if i % 2 else 'red', [(u, f - .020, z + .015), (u + .0062, f - .020, z + .015), (u + .0062, f, z + .026), (u, f, z + .026), (u, f - .020, z + .011), (u + .0062, f - .020, z + .011)], [(0, 1, 2, 3), (4, 5, 1, 0)])
    zs = z + .0425; yb = y - d / 2 + .010; W = .160; B = [(x - W / 2 - .004, 0), (x + W / 2 + .004, 0), (x + W / 2 + .004, .046), (x + W / 2 - .001, .058), (x + W / 2 - .014, .063), (x - W / 2 + .014, .063), (x - W / 2 + .001, .058), (x - W / 2 - .004, .046)]        # 屋顶上的大字：白圆角牌子包红边，前面立着红字
    for k, o, yy, dd in (('red', .005, yb + .006, .007), ('board', 0, yb + .0045, .004)): c = (x, .03); q = [(c[0] + (u - c[0]) * (1 + o / .08), zs + .003 + (v if v == 0 else v + o)) for u, v in B]; N = len(q); m.add(k, [(u, yy, v) for u, v in q] + [(u, yy + dd, v) for u, v in q], [tuple(range(N))] + [(i, N + i, N + (i + 1) % N, (i + 1) % N) for i in range(N)])
    word(m, 'DINER', x - .0705, yb - .007, zs + .011, .039, .0245, .0082, .0068)
    m.box('red', x, yb - .001, zs, W + .012, .012, .005)

# ───────── 店面 ─────────
SHOP = ['red', 'red', 'coral', 'coral', 'coral', 'pink', 'pink', 'mint', 'mint', 'cream', 'orange', 'teal']
def pick(r, last, L):
    k = r.choice(L)
    while k == last: k = r.choice(L)
    return k
def shop(m, r, x, y, w, d, h, a, k, z=D):
    ca, sa = cos(a), sin(a); T = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v); R = [r.choice((0, 0, .012, .018)), r.choice((0, 0, .012, .018)), 0, 0]; P = rounded(rect(x, y, w, d, a), R, 4) if max(R) else rect(x, y, w, d, a); m.prism(k, P, z, z + h); t = r.choice(('white', 'white', 'cream', k, {'red': 'white', 'coral': 'cream', 'cream': 'coral', 'mint': 'teal', 'teal': 'mint', 'pink': 'coral', 'orange': 'cream'}[k]))
    band(m, t, inset(P, -.0026), .0050 if min(w, d) > .03 else .0036, z + h - .0040, .0062)                      # 檐口一圈白边，比墙挑出来一点
    q = r.random(); top = z + h + .0012; flat(m, k if q < .58 else 'coral' if q < .74 else 'mint' if q < .84 else 'pink' if q < .92 else 'pave2', inset(P, .002), top)
    if h > .036: band(m, t, inset(P, -.0022), .004, z + h * .5, .0026)
    for X, Y, n, W in sides(x, y, w, d, a):                                        # 店门口：暗的凹口，里面有的亮着
        if W < .02: continue
        c = max(1, round(W / .017)); g = W * .9 / c; lit = r.random() < .5
        for i in range(c):
            s = (i + .5 - c / 2) * g; p = (X - n[1] * s + n[0] * .0006, Y + n[0] * s + n[1] * .0006); quad(m, 'shopw' if lit and r.random() < .55 else 'shopd', *p, z + .002, g * .74, .0105, n)
            if h > .036 and r.random() < .85: quad(m, 'shopw' if r.random() < .16 else 'shopd', *p, z + h * .5 + .006, g * .5, .0075, n)
        if n[1] < -.6 and r.random() < .38:                                          # 雨棚
            c2 = max(3, round(W * .8 / .007)); g = W * .8 / c2; k2 = r.choice(('red', 'red', 'teal', 'orange'))
            for i in range(c2):
                s0, s1 = (i - c2 / 2) * g, (i + 1 - c2 / 2) * g; pt = lambda s, e, zz: (X - n[1] * s + n[0] * e, Y + n[0] * s + n[1] * e, zz); m.add('white' if i % 2 else k2, [pt(s0, .013, z + .011), pt(s1, .013, z + .011), pt(s1, 0, z + .0185), pt(s0, 0, z + .0185)], [(0, 1, 2, 3)])
    if w > .080:                                                                    # 大一点的店：两三层薄楼板错着叠，照官方图里那些带露台的房子
        s = r.choice((-1, 1)); zz = z + h; w1 = w; u = 0
        for i in range(r.choice((1, 2, 2))):
            w2 = w1 * r.uniform(.62, .74); u += s * (w1 - w2) * .5; d2 = d * (.80 - .16 * i); X, Y = T(u, (d - d2) * .42); h2 = r.uniform(.017, .022); k2 = pick(r, k, SHOP); Q = rounded(rect(X, Y, w2, d2, a), [.010, .010, 0, 0], 3); m.prism(k2, Q, zz, zz + h2); O = inset(Q, -.0050); m.prism('white', O, zz + h2, zz + h2 + .0032); flat(m, r.choice(('coral', 'red', 'mint', 'pink', k2, k2)), inset(Q, -.0024), zz + h2 + .0036)
            for X2, Y2, n, W in sides(X, Y, w2, d2, a):
                c = max(1, round(W / .016))
                for j in range(c): s1 = (j + .5 - c / 2) * W * .86 / c; quad(m, 'shopw' if r.random() < .30 else 'shopd', X2 - n[1] * s1 + n[0] * .0006, Y2 + n[0] * s1 + n[1] * .0006, zz + .004, W * .86 / c * .8, h2 * .56, n)
            zz += h2 + .0032; w1 = w2
        for i in range(2): m.box('white', *T(-s * w * (.40 - .09 * i), -d * .12), top, .006, .013, .003, a)
        return
    q = r.random()
    if q < .34 and min(w, d) > .034:                                              # 上面再叠一层小的，换个颜色
        w2, d2 = w * r.uniform(.42, .66), d * r.uniform(.5, .72); u, v = r.choice((-1, 1)) * (w - w2) * .42, (d - d2) * .40; h2 = r.uniform(.016, .024); k2 = pick(r, k, SHOP); X, Y = T(u, v); m.box(k2, X, Y, z + h, w2, d2, h2, a); m.box('white', X, Y, z + h + h2, w2 + .006, d2 + .006, .0028, a); m.box(r.choice((k2, k2, 'coral', 'mint')), X, Y, z + h + h2 + .0028, w2 + .001, d2 + .001, .0008, a)
        for X2, Y2, n, W in sides(X, Y, w2, d2, a): quad(m, 'shopw' if r.random() < .28 else 'shopd', X2 + n[0] * .0006, Y2 + n[1] * .0006, z + h + .005, W * .7, .008, n)
        if w - w2 > .024:
            for i in range(2): m.box('white', *T(-u * 1.2 + (i - .5) * .011, -d * .12), top, .0055, .012, .0025, a)
    elif q < .52:                                                                  # 露台：躺椅、小绿植
        for i in range(max(2, int(w / .016))): m.box(r.choice(('white', 'white', 'coral', 'mint')), *T((i + .5) * w * .8 / max(2, int(w / .016)) - w * .4, -d * .1), top, .006, .013, .003, a)
    elif q < .66: m.box('white', *T(w * .2, d * .12), top, .013, .011, .007, a); m.box('rf2', *T(-w * .2, d * .1), top, .010, .010, .005, a)
    elif q < .72: P2 = rounded(rect(*T(0, 0), w * .62, d * .56, a), .009); m.prism('white', inset(P2, -.004), top, top + .004); flat(m, 'shal', P2, top + .0044)
    else: m.box('rf1', *T(w * .15, d * .15), top, w * .3, d * .3, .006, a)
def sign(m, r, x, y, z, w, h, k, a=0):
    """屋顶上立的小招牌：底板加几个亮字块"""
    ca, sa = cos(a), sin(a); T = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v); m.box(r.choice(('dred', 'teal', 'shopd', 'cream')), *T(0, .002), z, w, .004, h, a); c = max(2, round(w / .009)); n = (sa, -ca)
    for i in range(c):
        if r.random() < .9: quad(m, k, *T((i + .5 - c / 2) * w * .88 / c, -.0006), z + h * .24, w * .88 / c * .66, h * .52, n)

# ───────── 植物和小东西 ─────────
def palm(m, r, x, y, z=D, h=.055):
    k = r.uniform(-.008, .008); q = r.uniform(-.004, .004); m.beam('trunk', (x, y, z), (x + k * .4, y + q, z + h * .55), .0050, .003); m.beam('trunk', (x + k * .4, y + q, z + h * .52), (x + k, y + q, z + h), .0042, .003); X, Y, Z = x + k, y + q, z + h + .002; n = 8; a0 = r.random()
    for i in range(n):
        a = a0 + i * 2 * pi / n + r.uniform(-.2, .2); l = r.uniform(.020, .026); c, s = cos(a), sin(a); w = .0042; p = [(0, .0005, .001), (.45, w, .006), (.80, w * .85, .000), (1, .0006, -.009)]; V = []
        for t, ww, dz in p: V += [(X + c * l * t - s * ww, Y + s * l * t + c * ww, Z + dz), (X + c * l * t + s * ww, Y + s * l * t - c * ww, Z + dz)]
        m.add('palm' if r.random() < .6 else 'palm2', V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(3)])
def cactus(m, x, y, z, h):
    w = h * .16; m.prism('cact', poly(7, w * .62, 0, x, y), z, z + h * .94); m.prism('cact', poly(7, w * .62, 0, x, y), z + h * .94, z + h, .5)
    for s, b, t in ((-1, .38, .78), (1, .30, .66)): m.beam('cact', (x, y, z + h * b), (x + s * w * 1.7, y, z + h * (b + .06)), w * .75, w * .75); m.prism('cact', poly(6, w * .45, 0, x + s * w * 1.7, y), z + h * (b + .05), z + h * t); m.prism('cact', poly(6, w * .45, 0, x + s * w * 1.7, y), z + h * t, z + h * (t + .05), .5)
def tree(m, r, x, y, z, s): blob(m, 'tree', r, x, y, z + s * .3, s, 1.1, 7)
def car(m, r, x, y, a, k): m.box(k, x, y, D + .003, .021, .0105, .005, a); m.box('shopd' if k != 'red' else 'dred', x - .001 * cos(a), y - .001 * sin(a), D + .008, .010, .009, .0032, a)

# ───────── 新街 ─────────
BRICK = [('bpink', 'bpink2'), ('bpink', 'bpink2'), ('bgrey', 'bgrey2'), ('bgrey', 'bgrey2'), ('boch', 'boch2'), ('bbrick', 'bbrick2'), ('bbrick2', 'bbrick'), ('bcream', 'bgrey')]
ROOF = {'bpink': 'rf4', 'bpink2': 'rf4', 'boch': 'rf5', 'boch2': 'rf5', 'bbrick': 'rf6', 'bbrick2': 'rf6', 'bgrey': 'rf2', 'bgrey2': 'rf2', 'bcream': 'rf7'}
def brick(m, r, x, y, w, d, h, a, ks, z=D, top2=True):
    """四五层的砖楼：底层连拱廊、一排排窗、檐口、平屋顶加女儿墙"""
    k, k2 = ks; ca, sa = cos(a), sin(a); T = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v); P = rect(x, y, w, d, a); m.prism(k, P, z, z + h); q = r.random(); t = 'trim' if q < .24 else 'bcream' if q < .34 else k if q < .72 else k2; band(m, t, inset(P, -.0020), .0052, z + h - .0045, .0080); top = z + h + .0006; flat(m, ROOF[k] if r.random() < .62 else r.choice(('rf1', 'rf2', 'rf3', 'rf7')), inset(P, .0028), top)
    nf = max(1, round((h - .017) / .0185)); fh = (h - .020) / nf; tb = 'trim' if t in ('trim', 'bcream') else 'trimd'
    for X, Y, n, W in sides(x, y, w, d, a):
        c = max(2, round(W / .0118)); g = W * .94 / c; e = .0006; m_ = lambda s: (X - n[1] * s + n[0] * e, Y + n[0] * s + n[1] * e); quad(m, k2, *m_(0), z, W, .0155, n); quad(m, tb, X + n[0] * .0014, Y + n[1] * .0014, z + .0155, W, .0024, n); e = .0012; c1 = max(2, round(W / .0145))
        for i in range(c1): quad(m, 'winl' if r.random() < .20 else 'win', *m_((i + .5 - c1 / 2) * W * .94 / c1), z + .001, W / c1 * .60, .0115, n)      # 底层连拱廊
        lit = r.random() < .40
        for f in range(nf):
            for i in range(c): quad(m, 'winl' if lit and r.random() < .15 else 'win', *m_((i + .5 - c / 2) * g), z + .0200 + f * fh, g * .54, fh * .60, n)
    if w > .060 and top2 and r.random() < .7:                                      # 长楼：上面退进去再加一层
        s = r.choice((-1, 1)); w2 = w * r.uniform(.38, .55); X, Y = T(s * (w - w2) * .42, d * .06); h2 = r.uniform(.015, .024); m.box(k if r.random() < .5 else k2, X, Y, z + h, w2, d * .74, h2, a); m.box(r.choice((ROOF[k], 'rf1', 'rf7')), X, Y, z + h + h2, w2 + .004, d * .74 + .004, .0024, a)
        for X2, Y2, n, W in sides(X, Y, w2, d * .74, a):
            for i in range(max(1, round(W / .012))): c1 = max(1, round(W / .012)); s1 = (i + .5 - c1 / 2) * W * .9 / c1; quad(m, 'winl' if r.random() < .10 else 'win', X2 - n[1] * s1 + n[0] * .0008, Y2 + n[0] * s1 + n[1] * .0008, z + h + .005, .0068, .009, n)
        x, y = T(-s * w * .26, 0); w *= .45
    q = r.random()
    if q < .20: X, Y = T(r.uniform(-.2, .2) * w, .1 * d); m.box('trimd', X, Y, top, .009, .009, .006, a); m.prism('tank', poly(8, .0080, 0, X, Y), top + .006, top + .019); m.prism('trimd', poly(8, .0092, 0, X, Y), top + .019, top + .0255, .12)
    elif q < .36:
        for i in range(max(1, int(w / .024))): c1 = max(1, int(w / .024)); wedge(m, 'win', 'sky', *T((i + .5 - c1 / 2) * w * .8 / c1, 0), top, w * .8 / c1 - .004, d * .36, .002, .010, a)
    elif q < .62: m.box(k2, *T(-w * .2, d * .14), top, .013, .011, .009, a); m.box(ROOF[k], *T(-w * .2, d * .14), top + .009, .014, .012, .0016, a); m.box('rf1', *T(w * .2, -d * .1), top, .009, .008, .005, a)
    elif q < .74: m.box('rf1', *T(w * .1, -d * .14), top, w * .5, .006, .0045, a); m.box('rf1', *T(-w * .2, d * .1), top, .008, .008, .006, a)
    elif q < .86: m.box('rf3', *T(w * .18, 0), top, .010, .008, .005, a); m.box('trimd', *T(-w * .1, d * .2), top, .006, .006, .012, a)
def rows(m, r, occ, a, V, dep, W, fn, region, lane=None):
    """顺着街排房子：V 是一排排的位置，每排从左到右紧挨着放，放不下就往前挪"""
    ca, sa = cos(a), sin(a)
    for v in V:
        u = -1.25; last = None
        while u < 1.25:
            ok = False; x0, y0 = ca * u - sa * v, sa * u + ca * v
            if region(x0, y0) or region(x0 + ca * .03, y0 + sa * .03):
                for w in sorted(r.sample(W, 2), reverse=True) + sorted(W, reverse=True)[1:]:
                    x, y = ca * (u + w / 2) - sa * v, sa * (u + w / 2) + ca * v
                    if region(x, y) and occ.free(x, y, w - .004, dep - .004, a): last = fn(x, y, w, dep, a, last); occ.take(x, y, w, dep, a); u += w + .0022; ok = True; break
            if not ok: u += .007

# ───────── “火山”楼群 ─────────
CX, CY = 0, .275
TW = [  # 方位角、楼顶离地多高、宽、深、往外撇多少、往两边撇多少、顶上的样子
    (8, .66, .082, .070, 0.105, 0.036, 'slant'), (35, .845, .086, .074, 0.085, 0.034, 'spire'), (61, .70, .078, .066, 0.050, 0.028, 'plat'), (86, .755, .080, .068, 0.045, 0.028, 'slant'), (111, .635, .076, .066, 0.045, 0.028, 'plat'), (136, .745, .084, .070, 0.080, 0.034, 'spire'),
    (162, .665, .080, .070, 0.105, 0.036, 'slant'), (188, .565, .080, .070, 0.112, 0.038, 'plat'), (214, .495, .076, .066, 0.105, 0.036, 'slant'), (242, .405, .072, .062, 0.090, 0.034, 'plat'), (301, .385, .072, .062, 0.090, 0.034, 'slant'), (331, .520, .078, .068, 0.085, 0.034, 'plat')]
def tower(m, r, th, H, W, Dp, fo, fs, top):
    t = math.radians(th); x, y = CX + .226 * cos(t), CY + .158 * sin(t); ph = math.atan2(sin(t) / .165, cos(t) / .238) if abs(sin(t)) < .95 else t; ph = .5 * t + .5 * ph if abs(ph - t) < 1 else t; c, s = cos(ph), sin(ph); fi, fh = .034, min(.34, (H - D) * .66)
    def F(u, v, z, k=1.0):
        q = max(0, 1 - (z - D) / fh) ** 2.7 * k; u = u * (1 + 2 * fs / W * q); v = v + (fo * q * v / (Dp / 2) if v > 0 else fi * q * v / (Dp / 2)); return x + c * v - s * u, y + s * v + c * u
    ZF = [D + f * fh for f in (0, .035, .08, .15, .24, .36, .52, .72, 1)]
    e = r.choice((-1, 1)); cut = [(-.5, -.16, -.5, .34, r.uniform(.86, .93), 1), (-.16, .20, -.40, .5, 1.0, 0), (.20, .5, -.5, .38, r.uniform(.78, .90), 2)]
    for a, b, v0, v1, hh, tn in cut:
        u0, u1 = sorted((a * W * e, b * W * e)); v0 *= Dp; v1 *= Dp; h = H * hh; sl = {'slant': .75, 'spire': .35, 'plat': .10}[top] * (1 if tn == 0 else .8); xc, yc = F((u0 + u1) / 2, (v0 + v1) / 2, h); zt = lambda X, Y: h - sl * ((X - xc) * .45 + (Y - yc) * .9); Zs = ZF[:]; z = D + fh
        while z < h - .10: z += r.uniform(.035, .06); Zs.append(z)
        Zs.append(None)
        for sd, (p, q) in enumerate((((u0, v1), (u1, v1)), ((u1, v1), (u1, v0)), ((u1, v0), (u0, v0)), ((u0, v0), (u0, v1)))):
            l = hyp(q[0] - p[0], q[1] - p[1]); n = max(2, round(l / .0115)); ln = []; hw = D + r.uniform(.40, .98) * (h - D)
            for i in range(n + 1): g = [(*F(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, h if z is None else z), z) for z in Zs]; X, Y, _ = g[-1]; g[-1] = (X, Y, zt(X, Y) - .0045); ln.append(g)
            for i in range(n):
                base = (tn + (0, 2, 1, 3)[i % 4]) % 4; wh = i == 0 and n > 2 or (n > 3 and i == 3)
                for j in range(len(Zs) - 1):
                    k = base + (1 if r.random() < .22 else 0) - (1 if r.random() < .20 else 0); k = ('g1', 'g2', 'g3', 'g4', 'g5')[min(4, max(0, k))]
                    if j < 3 and i % 3 != 1 or wh and ln[i][j][2] < hw: k = 'white'                       # 楼脚和几条竖带是白的，连成“山脚”
                    m.add(k, [ln[i][j], ln[i + 1][j], ln[i + 1][j + 1], ln[i][j + 1]], [(3, 2, 1, 0)])
                    if k != 'white' and 1 < j < len(Zs) - 2 and r.random() < .20 * max(0, 1 - (ln[i][j][2] - D) / (H - D)) ** 2 + .025:              # 楼里零星的青白灯，越往下越多
                        P0, P1, P2 = ln[i][j], ln[i + 1][j], ln[i][j + 1]; nx, ny = P1[1] - P0[1], -(P1[0] - P0[0]); L = hyp(nx, ny) or 1; g = (nx / L * .0013, ny / L * .0013); mid = lambda f, zf: (P0[0] + (P1[0] - P0[0]) * f + (P2[0] - P0[0]) * zf + g[0], P0[1] + (P1[1] - P0[1]) * f + (P2[1] - P0[1]) * zf + g[1], P0[2] + (P2[2] - P0[2]) * zf); a_ = r.uniform(.1, .5); m.add('cy', [mid(.2, a_), mid(.8, a_), mid(.8, a_ + .35), mid(.2, a_ + .35)], [(3, 2, 1, 0)])
                A, B = ln[i][-1], ln[i + 1][-1]; m.add('cap', [A, B, (B[0], B[1], B[2] + .0045), (A[0], A[1], A[2] + .0045)], [(3, 2, 1, 0)])
        C = [F(u, v, h) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; m.add('cap', [(X, Y, zt(X, Y)) for X, Y in C], [(3, 2, 1, 0)])
        if top != 'slant' and tn: X, Y = F((u0 + u1) / 2, (v0 + v1) / 2, h); m.box('g4', X, Y, h - .008, .016, .016, .018, ph)
    def rib(u, v, nu, nv, zt, k0=1.20):
        """白肋：从塔身滑下来，越往下越往外、越宽"""
        V = []; Zs = ZF + [zt]
        for z in Zs:
            X, Y = F(u, v, z, k0); q = max(0, 1 - (z - D) / (zt - D)); w = .0068 + .0085 * q ** 1.5; nx, ny = c * nv - s * nu, s * nv + c * nu; tx, ty = -ny * w / 2, nx * w / 2; g = .003 + .010 * q ** .7; V += [(X - tx - nx * .006, Y - ty - ny * .006, z), (X - tx + nx * g, Y - ty + ny * g, z), (X + tx + nx * g, Y + ty + ny * g, z), (X + tx - nx * .006, Y + ty - ny * .006, z)]
        N = len(Zs); m.add('white', V, [(4 * j + i, 4 * j + (i + 1) % 4, 4 * j + 4 + (i + 1) % 4, 4 * j + 4 + i) for j in range(N - 1) for i in range(4)] + [(4 * N - 4, 4 * N - 3, 4 * N - 2, 4 * N - 1)])
    A, B = W / 2, Dp / 2; hi = lambda a, b: H * r.uniform(a, b)
    for u, zt in ((-A * .98, hi(.66, .90)), (A * .16 * e, hi(.62, .97)), (A * .98, hi(.66, .84))): rib(u, B, 0, 1, max(zt, D + fh + .03))
    for u, zt in ((-A * .9, hi(.62, .9)), (A * .9, hi(.62, .9))): rib(u, -B, 0, -1, max(zt, D + fh + .03))
    if top == 'plat':                                                             # 顶上伸出来的小平台，底下一道青光
        X, Y = F(-A * .3 * e, B * .1, H); P = rect(X, Y, W * .86, Dp * .95, ph + pi / 2); z = H - .030; m.prism('cy', inset(P, .003), z - .0035, z); m.prism('white', P, z, z + .0050)
    if top == 'spire': X, Y = F(W * .02 * e, 0, H); m.prism('g3', poly(5, .0060, 0, X, Y), H - .01, H + .035, .7); m.prism('cap', poly(5, .0036, 0, X, Y), H + .035, H + .085, .2)
def arc(m, k, x, y, rx, ry, a0, a1, t, z, h, n=10, dome=False, kt=None):
    """一段弧形的矮楼"""
    for i in range(n):
        f = lambda j, e: (x + (rx - e) * cos(a0 + (a1 - a0) * j / n), y + (ry - e) * sin(a0 + (a1 - a0) * j / n)); m.add(k, [(*f(i, 0), z), (*f(i + 1, 0), z), (*f(i + 1, t), z), (*f(i, t), z), (*f(i, 0), z + h), (*f(i + 1, 0), z + h), (*f(i + 1, t), z + h), (*f(i, t), z + h)], [(0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 6, 7)] + ([(3, 0, 4, 7)] if i == 0 else []) + ([(1, 2, 6, 5)] if i == n - 1 else []))
def volcano(m, r):
    z = D; flat(m, 'walk', [(CX + .42 * cos(i * pi / 24), CY + .338 * sin(i * pi / 24)) for i in range(48)], z + .001); flat(m, 'pave2', [(CX + .22 * cos(i * pi / 20), CY + .15 * sin(i * pi / 20)) for i in range(40)], z + .002)
    for t in TW: tower(m, r, t[0], t[1], *t[2:])
    n = 118                                                                       # “山脚”：一圈往外滑下去的白色扇片，楼脚都落在上面；正南留一个口
    for i in range(n):
        a, b = i * 2 * pi / n, (i + .86) * 2 * pi / n; g = math.degrees((a + b) / 2)
        if 262 < g < 283: continue
        h = r.uniform(.045, .075) * (.7 if 225 < g < 320 else 1); k = r.choice(('white', 'white', 'white', 'stone', 'g2', 'g3', 'g3')); e = r.uniform(.94, 1.03); pf = [(.285, .205, 1), (.315, .235, .50), (.348, .268, .20), (.385, .305, .05), (.408 * e, .326 * e, 0)]; V = [(CX + rx * cos(t), CY + ry * sin(t), z + .002 + h * q) for rx, ry, q in pf for t in (a, b)]
        m.add(k, V, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(4)]); m.add('g4', [(CX + rx * cos(t), CY + ry * sin(t), z + zz) for rx, ry, zz in ((.285, .205, 0), (.285, .205, h)) for t in (a, b)], [(1, 0, 2, 3)])
        if r.random() < .22: quad(m, 'cy', CX + .350 * cos(b), CY + .270 * sin(b), z + .004, .005, h * .30, (cos(b), sin(b)))
    flat(m, 'cy', [(CX - .004 + .024 * cos(i * pi / 10), CY - .012 + .014 * sin(i * pi / 10)) for i in range(20)], z + .006)          # “火山口”：一层层白色弧形矮楼，中间亮着
    for dx, dy, rx, ry, a0, a1, t, h in ((0, -.01, .044, .029, .35, 2.9, .010, .018), (.006, -.006, .066, .044, -.3, 1.5, .014, .032), (-.006, -.01, .070, .048, 1.75, 3.5, .014, .026), (0, 0, .092, .062, .35, 2.2, .016, .046), (-.01, 0, .100, .068, 2.4, 3.9, .017, .036), (.012, -.004, .100, .068, -1.05, .10, .017, .026), (0, 0, .122, .084, .2, 1.45, .017, .060), (0, 0, .124, .086, 1.62, 3.0, .017, .052), (0, -.01, .052, .036, 3.6, 5.7, .010, .010), (-.004, -.012, .118, .092, 4.05, 4.55, .014, .016), (.004, -.012, .118, .092, 4.88, 5.35, .014, .014)):
        X, Y = CX + dx, CY + dy; arc(m, 'white', X, Y, rx, ry, a0, a1, t, z, h, 12); f = lambda q: (X + (rx - t) * cos(q), Y + (ry - t) * sin(q))
        for j in range(12):
            q = a0 + (a1 - a0) * (j + .5) / 12; quad(m, 'cy' if r.random() < .55 else 'win', *[p + e * -.0012 for p, e in zip(f(q), (cos(q), sin(q)))], z + h * .18, (rx - t) * abs(a1 - a0) / 12 * .72, h * .42, (-cos(q), -sin(q))); p = (X + rx * cos(q), Y + ry * sin(q)); quad(m, 'win', p[0] + cos(q) * .0008, p[1] + sin(q) * .0008, z + h * .25, rx * abs(a1 - a0) / 12 * .7, h * .4, (cos(q), sin(q)))
    for i, (th, H, W, *_) in enumerate(TW):                                          # 楼缝里透出来的光
        a, b = math.radians(th), math.radians(TW[(i + 1) % len(TW)][0] + (360 if i == len(TW) - 1 else 0)); g = (a + b) / 2
        if i == 9: continue
        X, Y = CX + .205 * cos(g), CY + .142 * sin(g); m.box('g5', X, Y, z, .012, .012, .30, g)
        for j in range(22):                                                          # 断断续续的小格子，越往上越稀
            if r.random() < .80 - j * .032: quad(m, 'cy', X + .001 * cos(g), Y - .0085, z + .008 + j * .0135, .0075, .0085, (0, -1))
    q = 0                                                                         # 楼脚一圈低矮的白色弧形裙房
    while q < 2 * pi:
        l = r.uniform(.20, .42); h = r.uniform(.018, .030); g = q + l / 2
        if abs(CX + .4 * cos(g) - HOX) < HOW / 2 + .05 and CY + .33 * sin(g) < HOY + HOD / 2 + .03: q += .1; continue
        arc(m, r.choice(('white', 'white', 'stone')), CX, CY, .412, .332, q, q + l, .024, z, h, max(4, int(l / .07))); arc(m, 'win', CX, CY, .4130, .3330, q + .02, q + l - .02, .001, z + h * .30, h * .38, max(4, int(l / .07)))
        for k in range(int(l / .06)):
            if r.random() < .33: b = q + .04 + k * .06; quad(m, 'cy', CX + .4140 * cos(b), CY + .3340 * sin(b), z + h * .30, .010, h * .38, (cos(b), sin(b)))
        q += l + r.uniform(.035, .07)
    for a0, a1, hh in ((-2.25, -1.75, .040), (-1.40, -.90, .044), (-1.72, -1.44, .026), (-2.75, -2.4, .034), (-.70, -.35, .036)):          # 楼前几道白色的拱
        n = 10; p = [(CX + .375 * cos(a0 + (a1 - a0) * i / n), CY + .310 * sin(a0 + (a1 - a0) * i / n), z + hh * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
        for u, v in zip(p, p[1:]): m.beam('white', u, v, .014, .004)

# ───────── 两家酒店 ─────────
HOX, HOY, HOW, HOD, HOH = .446, .088, .250, .150, .205
def poolhotel(m, r):
    x, y, w, d, h, z = HOX, HOY, HOW, HOD, HOH, D; m.box('pave2', x, y, z, w + .024, d + .024, .003); m.box('cream', x, y, z, w - .010, d - .010, h); nf = 9; fh = (h - .02) / nf
    for i in range(nf): m.box('win', x, y, z + .018 + i * fh, w - .004, d - .004, fh * .60); m.box('white', x, y, z + .018 + i * fh + fh * .60, w + .004, d + .004, fh * .40)          # 一层玻璃一层白阳台
    for X, Y, n, W in sides(x, y, w, d, 0):
        c = round(W / .030)
        for i in range(c + 1): s = (i / c - .5) * (W - .006); m.box('cream', X - n[1] * s, Y + n[0] * s, z, .006, .006, h)
        for i in range(c):
            for f in range(nf):
                if r.random() < .20: s = (i + r.choice((.3, .7)) - c / 2) * W / c; quad(m, 'winl', X - n[1] * s + n[0] * .0002, Y + n[0] * s + n[1] * .0002, z + .019 + f * fh, .010, fh * .5, n)
        quad(m, 'shopw', X + n[0] * .003, Y + n[1] * .003, z + .002, W * .30, .012, n); m.box('white', X + n[0] * .012, Y + n[1] * .012, z + .016, *((W * .42, .028) if n[0] < .5 else (.028, W * .42)), .003)
    t = z + h; xe = x + w / 2; xw = x - w / 2; ys, yn = y - d / 2, y + d / 2; m.box('white', x, y, t - .004, w + .006, d + .006, .008); T = t + .004
    P = [(xw - .001, ys - .001), (xw + w * .60, ys - .001), (xw + w * .60, ys + d * .30), (xw + w * .70, ys + d * .30), (xw + w * .70, yn - .012), (xw - .001, yn - .012)]; flat(m, 'mid', P, T + .0022); flat(m, 'deep', inset(P, .016), T + .0026); band(m, 'shal', P, .004, T - .006, .0085)
    Q = [(xw + w * .605, ys), (xe, ys), (xe, yn), (xw + w * .705, yn), (xw + w * .705, ys + d * .30), (xw + w * .605, ys + d * .30)]; m.prism('wood3', Q, T, T + .003)
    for i in range(5): m.box('wood2', xw + w * .86, ys + d * (.1 + .18 * i), T + .003, w * .26, .0022, .0006)
    for i in range(9): Y = ys + .012 + i * (d - .036) / 8; m.beam('net', (xw + .006 + r.uniform(0, .02), Y, T + .0027), (xw + w * r.uniform(.45, .60), Y, T + .0027), .0014, .0003)
    for i in range(4): m.box('white', xw + w * .745, ys + d * (.38 + .15 * i), T + .003, .016, .008, .004)
    tri = [(xw + w * .71, ys + .020, T + .098), (xe + .008, ys + d * .34, T + .046), (xe + .008, yn + .002, T + .006), (xw + w * .74, yn + .002, T + .030)]; n = 6                # 白帆：低的一头朝东北，吃得到粉光
    L = [[tuple(tri[0][k] * (1 - u) * (1 - v) + tri[1][k] * u * (1 - v) + tri[2][k] * u * v + tri[3][k] * (1 - u) * v - (.012 * 4 * u * (1 - u) * 4 * v * (1 - v) if k == 2 else 0) for k in (0, 1, 2)) for u in [i / n for i in range(n + 1)]] for v in [j / n for j in range(n + 1)]]
    m.add('white', [p for q in L for p in q], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)])
    for p in (tri[0], tri[1], tri[3]): m.box('stone', p[0], p[1], T, .005, .005, p[2] - T)
    palm(m, r, xw + w * .66, ys + .010, T, .030); palm(m, r, xe - .006, ys + .008, T, .026)
OX, OY = -.520, -.055
def obsidian(m, r):
    z = D; m.prism('pave', rounded(rect(OX, OY, .290, .185), .012), z, z + .003); z += .003
    def wing(x, y, w, d, h, eave=.013):
        m.box('obs2', x, y, z, w - .012, d - .010, h); m.box('fascia', x, y, z + h - .001, w + 2 * eave, d + 2 * eave, .0035); m.box('obs', x, y, z + h + .0025, w + 2 * eave - .003, d + 2 * eave - .003, .0055); m.box('obs2', x, y, z + h + .008, w * .72, d * .5, .007); m.box('obs', x, y, z + h + .015, w * .78, d * .62, .004)
        for X, Y, n, W in sides(x, y, w - .012, d - .010, 0):
            c = max(2, round(W / .020))
            for i in range(c): s = (i + .5 - c / 2) * W / c; quad(m, 'shopw' if n[1] < 0 and i % 4 == 1 else 'fascia' if i % 2 else 'win', X - n[1] * s + n[0] * .0008, Y + n[0] * s + n[1] * .0008, z + .003, W / c * .7, h - .010, n)
    wing(OX + .012, OY + .058, .236, .044, .030); wing(OX - .112, OY - .022, .044, .100, .026); wing(OX + .110, OY + .004, .038, .040, .022, .009); P = rounded(rect(OX + .012, OY - .034, .132, .062), .012); pool(m, r, P, z + .003, .008, .026, 'cream')
    for i in range(4): m.box('white', OX - .035 + i * .024, OY - .076, z, .007, .014, .004)
    for x, y, s in ((-.66, .035, .017), (-.375, -.12, .015), (-.385, -.095, .012), (-.665, -.125, .014)): tree(m, r, x, y, D, s)
    palm(m, r, -.40, -.055, D, .060); palm(m, r, -.44, -.125, D, .050)

# ───────── 音乐节的小台子 ─────────
SX, SY = .365, -.600
def stage(m, r):
    """朝东的贝壳形小舞台，前面一片人"""
    a = math.radians(14); ca, sa = cos(a), sin(a); T = lambda u, v: (SX + ca * u - sa * v, SY + sa * u + ca * v); m.prism('pave2', rounded(rect(*T(.052, 0), .215, .092, a), .014), D, D + .0015); m.box('shopd', *T(-.014, 0), D, .072, .084, .010, a); m.box('stage', *T(-.002, 0), D + .010, .042, .068, .002, a); N, K, R = 12, 5, .040
    for k, rr, o in (('kerb', R, 0), ('stage', R - .0035, .0)):                    # 外壳白，里面被灯照暖
        V = [(*T(-.004 + rr * cos(e) * cos(pi / 2 + pi * i / N) * .95, rr * cos(e) * sin(pi / 2 + pi * i / N)), D + .010 + rr * 1.15 * sin(e)) for e in [pi / 2 * q / K for q in range(K + 1)] for i in range(N + 1)]; m.add(k, V, [(q * (N + 1) + i, q * (N + 1) + i + 1, (q + 1) * (N + 1) + i + 1, (q + 1) * (N + 1) + i) for q in range(K) for i in range(N)])
    p = [(*T(-.002, R * cos(t)), D + .009 + R * 1.15 * sin(t)) for t in [pi * i / 14 for i in range(15)]]
    for u, v in zip(p, p[1:]): m.beam('white', u, v, .006, .004)
    for v in (-.037, .037): m.box('shopd', *T(.018, v), D, .010, .009, .024, a)
    for i in range(3): m.box('ppl3', *T(.004 + .008 * (i % 2), -.016 + i * .016), D + .012, .0040, .0040, .009, a)
    for i in range(14):
        for j in range(13):
            u, v = .026 + i * .0088 + r.uniform(-.002, .002), -.046 + j * .0074 + r.uniform(-.002, .002)
            if r.random() < 1.02 - i * .045 and abs(v) < .046 - max(0, i - 8) * .004: m.box(r.choice(('ppl1', 'ppl1', 'ppl2', 'ppl3', 'ppl3')), *T(u, v), D + .001, .0046, .0046, r.uniform(.007, .010), a)

# ───────── 总装 ─────────
AVX = .206
def build(m):
    r = random.Random(7); occ = Occ(); hull(m, r); PL = {k: (rounded(P, R, 5), z) for k, (P, z, R) in POOLS.items()}
    south = [(-.84, -.20), (-.84, -.49), (0, -.975), (.84, -.49), (.84, -.20)]; flat(m, 'pave2', [p for p in ccw(south)], D + .0006)
    for k, (P, z) in PL.items():
        pool(m, r, P, z); occ.mark(P, .015)
        if k == 'se': bottom(m, P, z)
    boardwalk(m, r); fountain(m, r); diner(m, r); stage(m, r); volcano(m, r); poolhotel(m, r); obsidian(m, r)
    m.box('pave', CX, .075, D + .0016, .050, .27, .0008); m.box('pave2', CX, .075, D + .0024, .018, .27, .0006)
    for i in range(4):
        for q in (-1, 1): palm(m, r, CX + q * .036, -.035 + i * .036, D, r.uniform(.040, .050))
    # 占地
    occ.mark([(CX + .424 * cos(i * pi / 24), CY + .344 * sin(i * pi / 24)) for i in range(48)]); occ.mark(rect(HOX, HOY, HOW + .03, HOD + .03)); occ.mark(rect(OX, OY, .30, .195)); occ.mark(rect(DX, DY - .008, DW + .016, DD + .036)); occ.mark(rect(SX + .05, SY + .012, .23, .125, math.radians(14)))
    L = hyp(BB[0] - BA[0], BB[1] - BA[1]); occ.mark(rect((BA[0] + BB[0]) / 2 - .02, (BA[1] + BB[1]) / 2 - .01, L + .06, BW + .012, math.atan2(BB[1] - BA[1], BB[0] - BA[0]))); occ.mark(rect(BB[0] + .02, BB[1] + .012, .06, .05))
    for x in (-.740, -.590, .605, .745): occ.mark(rect(x, .12, .019, .62))                # 南北向的街
    for x in (-.43, -.275, -.12, .03, .19, .345, .50): occ.mark(rect(x, .80, .014, .36))
    occ.mark(rect(AVX, -.13, .036, .30)); occ.mark(rect(0, -.176, 1.8, .018)); occ.mark(rect(-.12, -.10, .013, .14)); occ.mark(rect(.36, -.24, .012, .12)); occ.mark(rect(-.30, -.26, .012, .16)); occ.mark(rect(.03, -.25, .012, .15)); occ.mark(rect(-.47, -.29, .012, .22))
    # 大街：地面暗，路口几道斑马线
    m.box('road', AVX, -.135, D, .034, .29, .0016)
    for y in (-.262, -.196, -.02):
        for i in range(4): m.box('zebra', AVX - .0115 + i * .0077, y, D + .0016, .0038, .014, .0004)
    # 树、棕榈、仙人掌：一棵两棵地种
    wet = lambda x, y, pad=.004: any(inside((x, y), P) or dpoly((x, y), P) < pad for P, z in PL.values()); spots = []
    def shore(n, off, far, w, d):
        """沿岸线找 n 个空着的位置"""
        o = []
        for _ in range(4000):
            if len(o) == n: break
            P = r.choice(list(PL.values()))[0]; i = r.randrange(len(P)); (x0, y0), (x1, y1) = P[i], P[(i + 1) % len(P)]; l = hyp(x1 - x0, y1 - y0)
            if l < 1e-4: continue
            f = r.random(); x, y = x0 + (x1 - x0) * f + (y1 - y0) / l * off, y0 + (y1 - y0) * f - (x1 - x0) / l * off
            if wet(x, y) or not inside((x, y), CITY) or any(hyp(x - a, y - b) < far for a, b in spots) or any(inside((x, y), q) for q in NO): continue
            spots.append((x, y)); o.append((x, y, math.atan2(y1 - y0, x1 - x0)))
        return o
    NO = [rect(DX, DY - .008, DW + .016, DD + .036), rect(SX + .05, SY + .012, .22, .115, math.radians(14)), rect((BA[0] + BB[0]) / 2, (BA[1] + BB[1]) / 2, L + .04, BW + .012, math.atan2(BB[1] - BA[1], BB[0] - BA[0]))]
    for x, y, a in shore(17, .012, .075, 0, 0): palm(m, r, x, y, D, r.uniform(.050, .066)); occ.mark(rect(x, y, .012, .012))
    for x, y, a in shore(16, .012, .045, 0, 0):
        for i in (-1, 0, 1):
            X, Y = x + cos(a) * i * .0105, y + sin(a) * i * .0105
            if not wet(X, Y): m.box(r.choice(('white', 'white', 'coral', 'mint')), X, Y, D + .001, .0058, .0135, .0035, a)
        occ.mark(rect(x, y, .03, .014, a))
    cactus(m, .252, -.352, D, .096); occ.mark(rect(.252, -.352, .03, .02))
    for x, y, h in ((-.255, -.315, .034), (.480, -.27, .036), (-.60, -.51, .032), (.29, -.69, .034)): cactus(m, x, y, D, h); occ.mark(rect(x, y, .012, .012))
    rocks(m, r, ((.150, -.605, .030), (.108, -.630, .019), (.142, -.650, .014), (.175, -.632, .010), (.090, -.655, .008)), L0); rocks(m, r, ((-.155, -.735, .026), (-.118, -.752, .015), (-.140, -.770, .010)), L0); rocks(m, r, ((.075, -.455, .020), (.103, -.440, .012), (.050, -.470, .008)), L0); rocks(m, r, ((.665, -.315, .018), (.640, -.330, .010)), L2)
    fall(m, r, (-.250, -.569), (-.170, -.573), L1, L0); fall(m, r, (.300, -.396), (.385, -.397), L2, L1); fall(m, r, (.245, -.527), (.280, -.543), L1, L0); fall(m, r, (.505, -.392), (.543, -.434), L2, L1); fall(m, r, (-.590, -.500), (-.565, -.455), L2, L1)
    for x, y, a in shore(150, .010, .008, 0, 0): m.box(r.choice(('ppl1', 'ppl1', 'ppl2', 'ppl3', 'cream')), x, y, D + .001, .0042, .0042, .0085, a)
    # 风情街的店
    hts = lambda: r.choice((.026, .030, .030, .034, .042, .048))
    def fs(x, y, w, d, a, last): k = pick(r, last, SHOP); shop(m, r, x, y, w, d, hts(), a, k); shops.append((x, y, w, d, a)); return k
    shops = []; a30 = math.radians(30); base = -.866 + .026
    rows(m, r, occ, -a30, [base + .026 + i * .060 for i in range(5)], .046, [.040, .052, .066, .090, .108], fs, lambda x, y: y < -.30 and x < -.02 - .0 and x * .5 + y * .866 < -.50)
    rows(m, r, occ, a30, [base + .026 + i * .060 for i in range(5)], .046, [.040, .052, .066, .090, .108], fs, lambda x, y: y < -.30 and x > -.02 and -x * .5 + y * .866 < -.50)
    rows(m, r, occ, 0, [-.214 - i * .058 for i in range(12)], .046, [.040, .052, .066, .090, .112], fs, lambda x, y: y < -.18)
    # 新街：沿边一排跟着边走，里面横平竖直，两排背靠背
    def fb(lo, hi):
        def f(x, y, w, d, a, last):
            q = hyp((x - CX) / .42, (y - CY) / .35); h = (lo + (hi - lo) * max(0, min(1, 1.9 - q * .9))) * (.80 + .42 * wave(x * 1.5, y * 1.5, 2)) * (.58 if y < .0 and abs(x + .05) < .30 else 1); h = .020 + .0185 * max(1, round((h - .020) / .0185) + r.choice((0, 0, 0, 0, 0, 1, -1))) + r.choice((0, 0, .003)); k = pick(r, last, BRICK); brick(m, r, x, y, w, d, max(.036, h), a, k); return k
        return f
    n_ = .866 - .026
    WW = [.032, .042, .052, .068, .086]; rows(m, r, occ, -a30, [n_ - .024, n_ - .074], .042, WW, fb(.055, .092), lambda x, y: x > 0 and y > .42); rows(m, r, occ, a30, [n_ - .024, n_ - .074], .042, WW, fb(.055, .092), lambda x, y: x < 0 and y > .42)
    V = []; v = -.140
    while v < .95: V += [v, v + .058]; v += .058 + .044 + .034
    rows(m, r, occ, 0, V, .043, WW, fb(.055, .108), lambda x, y: y > -.165)
    # 缝里再塞一遍小房子
    rows(m, r, occ, 0, [-.150 + i * .012 for i in range(92)], .026, [.022, .028, .034], fb(.040, .070), lambda x, y: y > -.165)
    def fsm(x, y, w, d, a, last): k = pick(r, last, SHOP); shop(m, r, x, y, w, d, r.uniform(.018, .028), a, k); return k
    rows(m, r, occ, -a30, [base + .012 + i * .011 for i in range(34)], .026, [.022, .028, .036], fsm, lambda x, y: y < -.19 and x < -.02 and x * .5 + y * .866 < -.62); rows(m, r, occ, a30, [base + .012 + i * .011 for i in range(34)], .026, [.022, .028, .036], fsm, lambda x, y: y < -.19 and x > -.02 and -x * .5 + y * .866 < -.62); rows(m, r, occ, 0, [-.205 - i * .011 for i in range(40)], .026, [.022, .028, .036], fsm, lambda x, y: y < -.19)
    # 招牌、躺椅、车
    r.shuffle(shops)
    for i, (x, y, w, d, a) in enumerate(shops[:16]): sign(m, r, x + sin(a) * d * .3, y - cos(a) * d * .3, D + .040, min(w * .8, .042), .016, 'neonr' if i % 5 < 3 else 'neony', a)
    for x, y, a, k in ((.02, -.835, .5, 'red'), (AVX - .008, -.225, 1.571, 'cream'), (AVX + .008, -.10, 1.571, 'teal'), (AVX - .008, -.05, 1.571, 'red'), (-.33, -.176, 0, 'cream'), (.52, -.176, 0, 'orange'), (-.62, -.176, 0, 'red'), (.07, -.176, 0, 'pink')): car(m, r, x, y, a, k)

if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没定义', set(m.d) - set(MAT), '没用到', set(MAT) - set(m.d)); print('最高', max(z for v, f in m.d.values() for x, y, z in v), '最远', max(hyp(x, y) for v, f in m.d.values() for x, y, z in v))

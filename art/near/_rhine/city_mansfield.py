"""曼斯菲尔德监狱：一座会走的假山，山顶斜放一圈白色方环楼，环里立一根黑色六棱高塔，四周斜立黑色方尖柱，东南山脚一条红墙长廊，崖脚露出底盘和履带。
照官方图 references/near/columbia/Avg_avg_ac15_3.png 搭。位置都先在图上量过，再换算成平面。"""
from citykit import *
MAT = {'roof': ('#cbd1c8', .75, 0), 'edge': ('#e6e8e1', .7, 0), 'roofg': ('#8f9a97', .75, 0), 'wall': ('#c3c5be', .75, 0), 'walld': ('#8f9793', .8, 0), 'walls': ('#6c7674', .8, 0), 'glass': ('#2f5560', .22, 0), 'glassl': ('#7fa3a3', .3, 0), 'balc': ('#9db0b4', .7, 0), 'mint': ('#bcc4ac', .75, 0), 'dark': ('#38393c', .8, 0), 'court': ('#77826f', .8, 0), 'lawn': ('#7a7f4c', .9, 0),
       'black': ('#18292f', .4, 0), 'black2': ('#253b43', .4, 0), 'black3': ('#11212a', .4, 0), 'slot': ('#0d171c', .5, 0), 'fin': ('#56656a', .5, 0), 'find': ('#2a3438', .5, 0), 'stone': ('#20292c', .7, 0), 'stone2': ('#313c40', .7, 0), 'fence': ('#2a2f2b', .8, 0), 'tip': ('#50564f', .7, 0),
       'grass': ('#626039', .95, 0), 'grass2': ('#71693f', .95, 0), 'grass3': ('#4f5335', .95, 0), 'soil': ('#776a4e', .95, 0), 'path': ('#ab9a82', .9, 0), 'bush': ('#393c2a', .95, 0), 'bush2': ('#484b31', .95, 0), 'bush3': ('#64613a', .95, 0), 'rust': ('#6c4f30', .95, 0),
       'cliff': ('#b6ad9f', .9, 0), 'cliff2': ('#c6bdaf', .9, 0), 'cliff3': ('#a0978a', .9, 0), 'cliff4': ('#786f63', .95, 0),
       'steel': ('#26343a', .6, 0), 'steel2': ('#33434a', .55, 0), 'steel3': ('#4c5d63', .5, 0), 'under': ('#141b1d', .8, 0), 'tread': ('#1b2322', .7, 0), 'wheel': ('#6f7d80', .5, 0), 'slab': ('#7b888e', .7, 0), 'red': ('#8a3a2e', .8, 0), 'pier': ('#b3b1a8', .75, 0), 'glow': ('#ffb45a', .7, 2.0)}

# ── 小工具 ───────────────────────────────────────
_h = random.Random(29); _T = [_h.random() for _ in range(4096)]
def _l(i, j, s): return _T[(i * 73 + j * 179 + s * 911) & 4095]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (_l(i, j, s) * (1 - u) + _l(i + 1, j, s) * u) * (1 - v) + (_l(i, j + 1, s) * (1 - u) + _l(i + 1, j + 1, s) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .55 + vn(x * 2.1, y * 2.1, s + 1) * .3 + vn(x * 4.3, y * 4.3, s + 2) * .15
def ss(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def spline(P, n, closed=False):
    o = []; Q = [P[-1]] + P + P[:2] if closed else [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    return o if closed else o + [P[-1]]
class F:
    """斜放的一栋楼自己的坐标：u 沿正面往东，v 往里，z 从这栋楼的地面算"""
    def __init__(s, m, x, y, z, a): s.m, s.x, s.y, s.z, s.a, s.c, s.s = m, x, y, z, a, math.cos(a), math.sin(a)
    def xy(s, u, v): return s.x + s.c * u - s.s * v, s.y + s.s * u + s.c * v
    def uv(s, x, y): x -= s.x; y -= s.y; return s.c * x + s.s * y, -s.s * x + s.c * y
    def b(s, k, u0, u1, v0, v1, z0, z1, t=1.0): x, y = s.xy((u0 + u1) / 2, (v0 + v1) / 2); s.m.box(k, x, y, s.z + z0, u1 - u0, v1 - v0, z1 - z0, s.a, t)
    def q(s, k, P): s.m.add(k, [(*s.xy(u, v), s.z + z) for u, v, z in P], [tuple(range(len(P)))])
    def rim(s, k, u0, u1, v0, v1, z, w, h):
        """平顶四周一圈女儿墙"""
        for a in ((u0, u1, v0, v0 + w), (u0, u1, v1 - w, v1), (u0, u0 + w, v0 + w, v1 - w), (u1 - w, u1, v0 + w, v1 - w)): s.b(k, *a, z, z + h)

# ── 山 ───────────────────────────────────────────
A = math.radians(38); CX, CY, Z0 = .02, .20, .275                                                             # 方环楼的转角、中心、山顶地面
U, D, WS = .31, .25, .125                                                                                   # 方环半长、半深、翼宽
RIM = spline([(.86, .06), (.89, .26), (.78, .46), (.62, .64), (.44, .70), (.24, .80), (.02, .78), (-.16, .85), (-.42, .80), (-.58, .68), (-.76, .60), (-.86, .40), (-.82, .20), (-.89, -.02), (-.80, -.22), (-.68, -.33), (-.56, -.42), (-.47, -.52), (-.36, -.56), (-.27, -.66), (-.10, -.675), (.00, -.59), (.09, -.60), (.17, -.50), (.27, -.48), (.36, -.41), (.46, -.385), (.55, -.29), (.66, -.265), (.78, -.20), (.83, -.08)], 8, True)
_R = sorted((math.atan2(y, x), math.hypot(x, y)) for x, y in RIM)
def rim0(a):
    a = (a + math.pi) % (2 * math.pi) - math.pi; P = [(_R[-1][0] - 2 * math.pi, _R[-1][1])] + _R + [(_R[0][0] + 2 * math.pi, _R[0][1])]
    for (p, r), (q, t) in zip(P, P[1:]):
        if a <= q: return r + (t - r) * (a - p) / (q - p + 1e-9)
COURT = (-.405, -.075, .20, .155)                                                                            # 西边下沉的方院子：中心、宽、深，和方环同一个朝向
def loc(x, y, cx, cy, a): x -= cx; y -= cy; return math.cos(a) * x + math.sin(a) * y, -math.sin(a) * x + math.cos(a) * y
def box_d(u, v, hw, hd): a, b = abs(u) - hw, abs(v) - hd; return math.hypot(max(a, 0), max(b, 0)) + min(0, max(a, b))
def flat(x, y):
    """离楼群多近：1 是楼脚下，要平；0 是野地"""
    u, v = loc(x, y, CX, CY, A); d = box_d(u, v, U, D); u, v = loc(x, y, .17, -.235, math.radians(24)); d = min(d, box_d(u, v, .26, .07)); return 1 - ss(.02, .13, d)
def h0(x, y):
    n = fb(x * 5 + 3, y * 5, 9) - .5; n2 = fb(x * 15, y * 15 + 4, 12) - .5; f = flat(x, y); z = -.022 * ss(-.40, -.70, y) - .02 * ss(.60, .9, abs(x))
    d = (x + .65) * -.904 + (y - .11) * .428 + .03 * (vn(y * 9, 0, 40) - .5); z += min(.20 * math.exp(-(((x + .745) / .17) ** 2 + ((y - .20) / .25) ** 2) ** 1.3), max(0, d) * 2.8 + .006)            # 西边的小丘，朝东南一面是刮出来的崖
    z += .175 * math.exp(-(((x - .69) / .17) ** 2 + ((y - .30) / .22) ** 2) ** 1.25) + .06 * math.exp(-((x - .79) / .11) ** 2 - ((y - .0) / .11) ** 2)                                     # 东边的山包
    yr = .725 + .03 * math.sin(x * 6 + 1); r = .135 * math.exp(-((y - yr) / .085) ** 2 - ((x + .16) / .40) ** 4) * (.7 + .8 * vn(x * 8, 1, 44)); z += min(r, max(0, y - yr + .055 + .02 * (vn(x * 22, 0, 41) - .5)) * 2.6)    # 北边的矮山脊
    return Z0 + z * (1 - f) + (n * .060 + n2 * .016) * (1 - f)
def wood(x, y, z):
    """灌木丛长在哪：0 是草地，1 是密密的一片；山包顶上少"""
    return ss(.50, .58, fb(x * 6.5 + 7, y * 6.5, 88) - max(0, z - Z0 - .06) * 1.5 + .07 * flat(x, y))
def hz(x, y):
    u, v = loc(x, y, COURT[0], COURT[1], A); d = box_d(u, v, COURT[2] / 2, COURT[3] / 2); z = h0(x, y)
    return Z0 - .05 if d < 0 else z + (Z0 + .012 - z) * (1 - ss(0, .07, d))
GULLY = math.atan2(-.43, .395)                                                                               # 小路下山的那道草沟
def cliffy(a):
    """这个方位是崖（1）还是长草的坡（0）"""
    a = (a + math.pi) % (2 * math.pi) - math.pi; n = vn(math.cos(a) * 2.6 + 9, math.sin(a) * 2.6 + 9, 21)
    return ss(.11, .17, abs(a - GULLY)) if -2.85 < a < .10 else ss(.45, .55, n)
def rn2(a, f, s): return vn(math.cos(a) * f + 50, math.sin(a) * f + 50, s)
def foot(a): return ss(-.20, .15, -math.sin(a - .55)) * .072 - .05 * (1 - ss(-.20, .15, -math.sin(a - .55)))             # 崖脚落在哪：南和东南落在底盘上，别处落到地里
def busy(x, y): return any(q(x, y) for q in KEEP)
def ledge(a):
    """哪几段崖分成两级，中间一道长灌木的窄台"""
    a = (a + math.pi) % (2 * math.pi) - math.pi; return max(ss(-2.62, -2.42, a) * (1 - ss(-2.02, -1.88, a)), ss(-1.30, -1.18, a) * (1 - ss(-1.02, -.94, a)) * .8)
def hill(m):
    N = 520; J = 78; K = 24; th = [2 * math.pi * i / N for i in range(N)]; R = [rim0(a) + .095 * (rn2(a, 4.6, 5) - .5) + .030 * (rn2(a, 15, 6) - .5) for a in th]; C = [cliffy(a) for a in th]
    XY = [[(R[i] * j / J * math.cos(a), R[i] * j / J * math.sin(a)) for i, a in enumerate(th)] for j in range(1, J + 1)]; B = [[hz(x, y) for x, y in q] for q in XY]; WD = [[0] * N for _ in XY]; G = []
    for j, q in enumerate(XY):
        row = []
        for i, (x, y) in enumerate(q):
            z = B[j][i]
            if j > 20:
                g = abs(B[j][i] - B[j - 2][i]) / (2 * R[i] / J) + abs(B[j][i] - B[j][i - 2]) / (4 * math.pi / N * R[i] * (j + 1) / J); WD[j][i] = 0 if g > 1.1 or busy(x, y) else wood(x, y, z)
                z += WD[j][i] * (.008 + .028 * fb(x * 34, y * 34, 95))
            row.append((x, y, z - .012 * ss(.96, 1, (j + 1) / J)))
        G.append(row)
    top = [p[2] for p in G[-1]]; TV = [.015 + 2.6 * max(0, rn2(a, 8, 31) - .57) if C[i] > .5 else 2 for i, a in enumerate(th)]
    for j in range(1, K + 1):
        t = j / K; row = []
        for i, a in enumerate(th):
            c = C[i]; w = ledge(a); g = rn2(a, 19, 60); g = 1 - abs(2 * g - 1); tt = t + .10 * (rn2(a, 7, 66) - .5); sh = ss(.40, .60, tt)                 # 崖面：大块刮平的面，隔一段一道深缝；有的地方分两级
            e = .010 + .045 * t + .050 * max(0, t - .60) / .40 + .060 * w * sh - .034 * g ** 7 * min(1, t * 4) * (1 - .6 * t) + .040 * (rn2(a, 15, 61) - .5) * min(1, t * 3) + .010 * (rn2(a, 60, 64) - .5) * min(1, t * 5) + .014 * (fb(i * .10, t * 4, 62) - .5) * min(1, t * 4)
            zc = t ** 1.1; zc = zc * (1 - w) + w * (.48 * min(1, t / .40) + .04 * sh + .48 * max(0, (t - .60) / .40)); s = .120 * t ** .8 + .03 * (fb(i * .06, t * 3, 63) - .5) * min(1, t * 4); r = R[i] + e * c + s * (1 - c); z = top[i] + (foot(a) - top[i]) * (zc * c + (1 - c) * (t * t * .55 + .45 * t)); row.append((r * math.cos(a), r * math.sin(a), z))
        G.append(row)
    m.add('grass3', [(x, y, z) for x, y, z in G[-1]] + [(x * .97, y * .97, -.30) for x, y, z in G[-1]], [(i, N + i, N + (i + 1) % N, (i + 1) % N) for i in range(N)])
    m.add('grass3', G[0] + [(0, 0, hz(0, 0))], [(i, (i + 1) % N, N) for i in range(N)])
    for j in range(len(G) - 1):
        for i in range(N):
            k = (i + 1) % N; p, q, r, s = G[j][i], G[j + 1][i], G[j + 1][k], G[j][k]; x, y, z = (p[0] + r[0]) / 2, (p[1] + r[1]) / 2, (p[2] + r[2]) / 2; ux, uy, uz = r[0] - p[0], r[1] - p[1], r[2] - p[2]; vx, vy, vz = s[0] - q[0], s[1] - q[1], s[2] - q[2]; nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx; nz = abs(nz) / (math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12)
            t = (j + 1 - J) / K; a = th[i]; e = fb(x * 7, y * 7, 70); e2 = fb(x * 22, y * 22 + z * 14, 71); wd = WD[j][i] if t <= 0 else 0
            if t > 0: rock = C[i] > .5 and t > TV[i] + .20 * (vn(i * .4, t * 3, 72) - .5) and not (ledge(a) > .5 and nz > .60 and t < .7)
            else: rock = nz < .60 and wd < .2
            if rock: g = 1 - abs(2 * rn2(a, 19, 60) - 1); w = vn(i * .20 if t > 0 else x * 34 + y * 15, t * .9, 73) * .65 + .35 * vn(i * .55, t * 1.6, 74); mt = 'cliff4' if g > .93 or w < .17 else 'cliff3' if w < .38 else 'cliff' if w < .60 else 'cliff2'
            elif wd > .4: w = fb(x * 34, y * 34, 95) + .25 * (vn(x * 90, y * 90, 97) - .5); mt = 'bush' if w < .50 else 'bush2' if w < .64 else 'bush3'
            else: w = e * .75 + e2 * .25; mt = 'soil' if w > .67 or (e2 > .72 and nz < .8) else 'grass2' if w > .54 else 'grass' if w > .43 else 'grass3'
            m.add(mt, [p, q, r, s], [(0, 1, 2, 3)])
    return th, R, C, G, TV, WD

def bush(m, r, x, y, z, s, k=None):
    """一团灌木：矮的多面团，扁一点"""
    a = r.uniform(0, 1); h = s * r.uniform(.7, 1.1); J = lambda: r.uniform(.80, 1.20); P = [(x + s * J() * math.cos(a + i * 1.0472), y + s * J() * math.sin(a + i * 1.0472), z - s * .5) for i in range(6)]; Q = [(x + s * .74 * J() * math.cos(a + .52 + i * 1.0472), y + s * .74 * J() * math.sin(a + .52 + i * 1.0472), z + h * .60) for i in range(6)]
    m.add(k, P + Q + [(x, y, z + h)], [(i, (i + 1) % 6, 6 + i) for i in range(6)] + [((i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12) for i in range(6)])

# ── 方环楼和黑塔 ─────────────────────────────────
def ring(m):
    f = F(m, CX, CY, Z0, A); H = .124; LO = .046                                                             # LO 是上层挑出去的底
    wings = ((-U, U, -D, -D + WS), (-U, U, D - WS + .01, D), (-U, -U + WS, -D + WS, D - WS + .01), (U - WS + .01, U, -D + WS, D - WS + .01))
    f.b('court', -U + .1, U - .1, -D + .1, D - .1, -.03, .004)
    for u0, u1, v0, v1 in wings: f.b('walld', u0 + .022, u1 - .022, v0 + .022, v1 - .022, -.05, LO); f.b('wall', u0, u1, v0, v1, LO, H)
    # 屋面：一整圈白，边上一道更亮的矮沿
    for u0, u1, v0, v1 in wings: f.b('roof', u0 - (.007 if u0 == -U else 0), u1 + (.007 if u1 == U else 0), v0 - (.007 if v0 == -D else 0), v1 + (.007 if v1 == D else 0), H, H + .010)
    f.rim('edge', -U - .008, U + .008, -D - .008, D + .008, H + .010, .009, .007); f.rim('edge', -U + WS - .008, U - WS + .018, -D + WS - .008, D - WS + .018, H + .010, .008, .006)
    # 正面（东南）：斜收的檐板、一条长带窗、窗下的白窗台
    f.b('glass', -.205, .165, -D - .002, -D + .02, LO + .012, LO + .052); f.b('edge', -U, U, -D - .010, -D, LO + .052, H); f.b('wall', -U, U, -D - .008, -D, LO - .002, LO + .012); f.b('edge', -U, -.205, -D - .008, -D, LO, H); f.b('edge', .165, U, -D - .008, -D, LO, H)
    for i in range(9): u = -.205 + .37 * (i + .5) / 9; f.b('walls', u - .0035, u + .0035, -D - .006, -D, LO + .012, LO + .052)
    f.b('glass', -.13, .15, -D + .017, -D + .03, .006, .040)                                                 # 底层往里收，也有一条暗窗
    # 西南面：灰墙，一段段暗窗，底下一道更宽的基座
    for v0, v1 in ((-.215, -.095), (-.055, -.015), (.02, .06), (.095, .135), (.165, .215)): f.b('glass', -U - .003, -U + .01, v0, v1, LO + .022, LO + .046)
    f.b('walld', -U - .004, -U + .02, -D, D, LO - .004, LO + .010); f.b('walls', -U - .030, -U + .03, -D + .02, D - .03, -.05, .020); f.b('wall', -U - .034, -U + .03, -D + .02, D - .03, .020, .028)
    # 南角底层伸出来的一截：浅色斜顶、竖条墙
    u0, u1, v0, v1 = -U - .005, -.125, -D - .062, -D + .04; f.b('walls', u0, u1, v0, v1, -.06, .030); f.b('roof', u0 - .006, u1 + .006, v0 - .006, v1, .030, .038); [f.b('edge', u0 + .007 + i * .0185, u0 + .015 + i * .0185, v0 - .004, v0 + .004, -.045, .030) for i in range(10)]; [f.b('wall', u0 - .004, u0 + .004, v0 + .008 + i * .019, v0 + .016 + i * .019, -.045, .030) for i in range(5)]
    # 东角朝东南伸出来的一翼：两层，端头是竖百叶，两层之间漏一点灯
    u0, u1, v0, v1 = .165, .295, -D - .165, -D; f.b('wall', u0, u1, v0, v1, .052, .108); f.b('roof', u0 - .006, u1 + .006, v0 - .006, v1 + .005, .108, .117); f.rim('edge', u0 - .006, u1 + .006, v0 - .006, v1 + .005, .117, .007, .005); f.b('under', u0 + .012, u1 - .012, v0 + .012, v1, .030, .052); f.b('walld', u0 + .004, u1 - .004, v0 + .004, v1, -.05, .030); f.b('wall', u0 - .004, u1 + .004, v0 - .004, v1, .024, .032)
    f.b('walls', u0 + .006, u1 - .006, v0 - .003, v0 + .01, .058, .102); [f.b('edge', u0 + .010 + i * .0185, u0 + .018 + i * .0185, v0 - .007, v0, .056, .104) for i in range(7)]; [f.b('walls', u0 + .012 + i * .0185, u0 + .021 + i * .0185, v0 - .001, v0 + .01, -.03, .022) for i in range(6)]
    f.b('walls', u1 - .004, u1 + .004, v0 + .02, v1 - .03, .070, .092)
    for u in (.192, .222, .262): f.b('glow', u - .007, u + .007, v0 + .008, v0 + .013, .036, .046)
    # 屋顶上的东西：东角一片黑锯齿，西边天窗盒，西南翼一块灰屋面
    for i in range(6):
        for j in range(4): fin(f, .085 + i * .0245, -D + .022 + j * .0245, H + .012, .0225, .026)
    f.b('dark', .070, .222, -D + .010, -D + .112, H + .010, H + .013)
    f.b('roofg', -U + .012, -U + WS - .014, -.07, .11, H + .010, H + .013); f.b('balc', -U + .012, -U + WS - .014, .135, D - .012, H + .010, H + .014); f.b('wall', -.150, -.070, D - .085, D - .052, H + .010, H + .034); f.b('glass', -.146, -.074, D - .087, D - .084, H + .015, H + .029); f.b('roofg', -.03, .12, D - .09, D - .035, H + .010, H + .013); f.b('wall', .205, .285, .07, .11, H + .010, H + .024)
    return f
def fin(f, u, v, z, s, h):
    """一片往后倒的小尖鳍"""
    P = [(u - s / 2, v - s / 2, z), (u + s / 2, v - s / 2, z), (u + s / 2, v + s / 2, z), (u - s / 2, v + s / 2, z), (u - s * .30, v + s * .12, z + h)]; f.m.add('fin', [(*f.xy(a, b), f.z + c) for a, b, c in P], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
def tower(m):
    """黑色六棱高塔：直上直下，棱角处一道亮边，面上几条深槽，顶上一圈浅边和一片小尖鳍"""
    x, y, r, a0 = CX - .055, CY + .012, .064, math.radians(8); z1 = .705; P = poly(6, r, a0, x, y); m.prism('black', P, Z0 - .03, z1)
    for i in range(6):
        p, q = P[i], P[(i + 1) % 6]; L = math.hypot(q[0] - p[0], q[1] - p[1]); f = F(m, *p, 0, math.atan2(q[1] - p[1], q[0] - p[0]))
        f.b(('black3', 'black', 'black3', 'black3', 'black2', 'black')[i], 0, L, -.0012, .004, Z0 - .03, z1); f.b('slot', L * .58, L * .74, -.0022, .004, Z0 + .02, z1 - .030)
    m.prism('wall', poly(6, r + .006, a0, x, y), z1, z1 + .008); m.prism('find', poly(6, r + .001, a0, x, y), z1 + .008, z1 + .013); f = F(m, x, y, 0, math.radians(20))
    for i in range(-2, 3):
        for j in range(-2, 3):
            u, v = i * .0265 + (.0132 if j % 2 else 0), j * .0225
            if math.hypot(u, v) < r * .84: fin(f, u, v, z1 + .012, .025, .034)

# ── 前面的长楼、小方楼、下沉院子 ─────────────────
def longhouse(m):
    f = F(m, .17, -.235, Z0, math.radians(24)); L, d, H = .245, .056, .084; u0, u1 = -L, L
    f.b('wall', u0 + .006, u1 - .006, -d + .010, d, -.06, .034); f.b('wall', u0, u1, -d, d, .034, H); f.b('dark', u0 + .008, u1 - .008, -d + .012, d - .008, H, H + .003); f.rim('edge', u0 - .004, u1 + .004, -d - .004, d + .004, H, .013, .009)
    f.b('mint', -.02, u1 - .085, .002, d - .006, H + .002, H + .008); f.b('mint', u0 + .02, -.06, -.004, .003, H + .003, H + .007); f.b('mint', -.066, -.03, -.022, -.014, H + .003, H + .007); f.b('walls', u0 + .05, u0 + .10, .012, .032, H + .003, H + .012)
    f.b('balc', u0 - .004, u1 + .012, -d - .014, -d + .01, .026, .036); f.b('balc', u1 - .01, u1 + .012, -d - .014, d, .026, .036)
    r = random.Random(5); u = u0 + .016
    while u < u1 - .03:                                                                                       # 上层一段段的窗，长短不一
        w = r.choice((.022, .034, .046, .058)); w = min(w, u1 - .012 - u); f.b('glass', u, u + w, -d - .002, -d + .01, .044, .067); u += w + r.choice((.009, .012, .020))
    for u in (-.20, -.15, -.085, -.03, .045, .10, .165, .205): f.b('glass', u, u + .018, -d + .008, -d + .02, -.004, .018)
    f.b('glass', u0 - .002, u0 + .01, -.03, .03, .042, .062)
    # 东头的玻璃小亭：四面玻璃，敞口，里面一个小白盒
    a, b, c, e, z = u1 - .083, u1 - .008, -.012, d - .002, H + .003; f.b('walld', a, b, c, e, z, z + .004); f.b('edge', a + .030, a + .050, c + .024, c + .042, z, z + .024)
    f.rim('glassl', a, b, c, e, z + .002, .005, .034); f.rim('edge', a - .002, b + .002, c - .002, e + .002, z + .036, .008, .006); return f
def block(m):
    """西南的四层小白楼：顶层一条带窗，下面三排方窗，东边切掉一角，屋顶西北角一块黑"""
    x, y = -.215, -.425; z = h0(x, y); f = F(m, x, y, z, math.radians(17)); w, d, H = .058, .058, .165; f.b('wall', -w, w, -d, d, -.06, H); f.b('mint', -w - .004, w + .004, -d - .004, d + .004, H, H + .006); f.rim('edge', -w - .005, w + .005, -d - .005, d + .005, H + .006, .009, .008); f.b('dark', -w + .010, -w + .058, .006, d - .008, H + .006, H + .009)
    f.b('glass', -w + .008, w - .008, -d - .002, -d + .01, H - .038, H - .012); [f.b('wall', u - .003, u + .003, -d - .004, -d + .01, H - .038, H - .012) for u in (-.012, .026)]; f.b('wall', w - .01, w + .020, -d + .004, d - .012, -.06, H - .058); f.b('roof', w - .01, w + .023, -d + .001, d - .009, H - .058, H - .053)
    for j in range(3):
        zz = H - .068 - j * .033; [f.b('glass', u, u + .015, -d - .002, -d + .01, zz, zz + .016) for u in (-.046, -.020, .006)]; f.b('glass', .032, w + .016, -d - .002 + .0, -d + .012, zz, zz + .016) if j else f.b('glass', .032, .050, -d - .002, -d + .01, zz, zz + .016)
    for j in range(5):
        for i in range(4): f.b('walls', -w - .002, -w + .01, -d + .012 + i * .026, -d + .024 + i * .026, H - .034 - j * .032, H - .018 - j * .032)
    return f
def court(m):
    f = F(m, COURT[0], COURT[1], Z0, A); a, b = COURT[2] / 2, COURT[3] / 2; f.b('walld', -a, a, -b, b, -.06, -.038); t = .011
    for q in ((-a, a, -b, -b + t), (-a, a, b - t, b), (-a, -a + t, -b, b), (a - t, a, -b, b)): f.b('walld', *q, -.06, .014); f.b('edge', q[0] - .002, q[1] + .002, q[2] - .002, q[3] + .002, .014, .019)
    f.b('court', -a + .035, a - .035, -b + .03, b - .03, -.038, -.034); f.rim('wall', -a + .032, a - .032, -b + .027, b - .027, -.038, .006, .008)
    x, y = -.50, .075; g = F(m, x, y, Z0, A); g.b('walld', -.055, .055, -.035, .035, -.06, .018); g.b('roofg', -.058, .058, -.038, .038, .018, .024); return f, g

# ── 斜柱、围栏、小路 ─────────────────────────────
COL = ((-.60, -.245, .37, .088), (-.55, .50, .29, .070), (.355, .665, .30, .070), (.69, -.10, .34, .084))
def column(m, x, y, h, w):
    """黑色方尖柱：下粗上细，朝山中间倾，八成多高处折一下，断开一道缝再接柱头"""
    z = h0(x, y); dx, dy = CX - x, CY - y; L = math.hypot(dx, dy); dx, dy = dx / L, dy / L; a = math.atan2(dy, dx) - math.pi / 2; ca, sa = math.cos(a), math.sin(a)
    def sec(t, q, s, k=.72): cx, cy = x + dx * s, y + dy * s; return [(cx + ca * i * q / 2 - sa * j * q * k / 2, cy + sa * i * q / 2 + ca * j * q * k / 2, z + t * h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def pipe(k, S): m.add(k, sum(S, []), [(4 * n + i, 4 * n + (i + 1) % 4, 4 * n + 4 + (i + 1) % 4, 4 * n + 4 + i) for n in range(len(S) - 1) for i in range(4)] + [tuple(range(4 * len(S) - 4, 4 * len(S)))])
    lean = h * .20; pipe('stone', [sec(-.25, w * 1.12, -lean * .25), sec(.84, w * .50, lean * .84)]); pipe('stone2', [sec(-.25, w * .80, -lean * .25, 1.05), sec(.82, w * .30, lean * .82, 1.25)]); pipe('tip', [sec(.835, w * .40, lean * .84), sec(.87, w * .38, lean * .88)]); pipe('stone', [sec(.865, w * .50, lean * .87), sec(.97, w * .40, lean * 1.16), sec(1, w * .26, lean * 1.26)])
def fence(m, P, r):
    """竖条围栏：一根根深色的条，顶上一点亮；偶尔断一段"""
    L = [math.dist(p, q) for p, q in zip(P, P[1:])]; s = 0; T = sum(L); n = 0
    while s < T:
        k, q = 0, s
        while k < len(L) - 1 and q > L[k]: q -= L[k]; k += 1
        t = q / L[k]; x = P[k][0] + (P[k + 1][0] - P[k][0]) * t; y = P[k][1] + (P[k + 1][1] - P[k][1]) * t; a = math.atan2(P[k + 1][1] - P[k][1], P[k + 1][0] - P[k][0]); z = hz(x, y)
        if vn(s * 6, 0, 81) > .16: h = .046 + r.uniform(-.003, .003); m.box('fence', x, y, z - .02, .0085, .007, h + .02, a); m.box('tip', x, y, z + h, .0085, .007, .004, a)
        s += .0165
FENCES = [[(-.585, -.26), (-.45, -.315), (-.32, -.335), (-.13, -.325)], [(-.57, -.20), (-.62, .02)], [(-.53, .50), (-.46, .38), (-.42, .27)], [(-.53, .53), (-.36, .62), (-.12, .665), (.10, .66), (.34, .66)], [(.38, .65), (.50, .52), (.55, .40)], [(.68, -.09), (.60, -.03), (.545, .02), (.53, .10)], [(.70, -.12), (.80, -.10)]]
PATH = [spline([(.41, -.165), (.47, -.20), (.545, -.170), (.59, -.205), (.555, -.255), (.49, -.285), (.445, -.325), (.405, -.36), (.385, -.40), (.40, -.43)], 9), spline([(.49, -.285), (.40, -.330), (.30, -.350), (.23, -.345)], 7), spline([(-.02, -.225), (.10, -.12), (.22, -.06), (.33, -.02)], 7)]
KEEP = []
def ribbon(m, C, w, hole=0, n=0):
    """贴着地面的一条带子：C 是中线上的 (x, y, z)，粗细慢慢变，hole 大于 0 时断几处"""
    L = []
    for i, (x, y, z) in enumerate(C): a, b = C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; q = math.hypot(dx, dy) or 1; k = w * (1 + .5 * (vn(i * .22, n, 85) - .5)); L.append(((x + dy / q * k, y - dx / q * k, z), (x - dy / q * k, y + dx / q * k, z)))
    for i in range(len(L) - 1):
        if vn(i * .25, n + 3, 86) > hole: m.add('path', [*L[i], *L[i + 1][::-1]], [(0, 1, 2, 3)])
def trail(m, H):
    th, R, _, G = H[:4]; N = len(th); J = len(G) - 25
    def ground(x, y):
        a = math.atan2(y, x) % (2 * math.pi); i = int(a / (2 * math.pi) * N) % N; return G[min(J, max(0, round(math.hypot(x, y) / R[i] * J) - 1))][i][2]
    for n, P in enumerate(PATH): ribbon(m, [(x, y, max(ground(x + d, y + e) for d, e in ((0, 0), (.011, 0), (-.011, 0), (0, .011), (0, -.011))) + .004) for x, y in P], .0125 if n == 0 else .0095, .16 if n else 0, n)
    P = [G[J + int(1 + q * 20)][int((GULLY + .030 + .062 * math.sin(q * 5.2)) % (2 * math.pi) / (2 * math.pi) * N)] for q in [i / 20 for i in range(21)]]; x, y = PATH[0][-1]; ribbon(m, [(x, y, ground(x, y) + .006)] + [(x, y - .003, z + .012) for x, y, z in P[1:]], .0125, 0, 7)

# ── 底盘、履带、长廊 ─────────────────────────────
PLATE = [(-.86, -.34), (-.60, -.68), (-.40, -.82), (.10, -.91), (.95, -.36), (.965, .02), (.86, .30), (.40, .68), (-.40, .68), (-.80, .30)]
def track(m, x, y, a, L=.17, W=.075, H=.070):
    """一组履带：外面一圈履带板，侧面看得见几个轮子"""
    f = F(m, x, y, 0, a); q = H * .42; S = [(-L / 2, q), (-L / 2 + .022, 0), (L / 2 - .022, 0), (L / 2, q), (L / 2 - .028, H), (-L / 2 + .028, H)]; n = len(S)
    m.add('tread', [(*f.xy(u, v), z) for v in (-W / 2, W / 2) for u, z in S], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)])
    for i in range(int((L - .05) / .019)): u = -L / 2 + .034 + i * .019; f.b('steel3', u, u + .009, -W / 2 - .003, W / 2, H, H + .005)
    k = max(2, int(L / .045))
    for i in range(k): c = -L / 2 + .030 + (L - .060) * i / (k - 1); wheel(f, c, -W / 2 - .002, H * .46, .0175)
    f.b('steel2', -L / 2 + .02, L / 2 - .02, -W / 2 - .001, -W / 2 + .004, H * .80, H * .97)
def wheel(f, u, v, z, r):
    P = [(u + r * math.cos(i * .7854 + .39), v - .004, z + r * math.sin(i * .7854 + .39)) for i in range(8)]; Q = [(a, v + .004, c) for a, _, c in P]; f.m.add('wheel', [(*f.xy(a, b), f.z + c) for a, b, c in P + Q], [tuple(range(8))] + [((i + 1) % 8, i, 8 + i, 8 + (i + 1) % 8) for i in range(8)])
def side(i): (x0, y0), (x1, y1) = PLATE[i], PLATE[(i + 1) % len(PLATE)]; return x0, y0, math.atan2(y1 - y0, x1 - x0), math.hypot(x1 - x0, y1 - y0)
def chassis(m, r):
    m.prism('steel', PLATE, .036, .072); inn = [(x * .95, y * .95) for x, y in PLATE]; m.prism('under', inn, -.30, .037)
    for i in (0, 1, 2, 3, 4):                                                                                # 朝南朝东的几条边：错落的厚板、缝、伸出来的机械
        x, y, a, L = side(i); f = F(m, x, y, 0, a); u = .012
        while u < L - .04:
            w = min(r.choice((.07, .10, .13)), L - .01 - u); o = r.choice((.0, .008, .016)); f.b(r.choice(('steel', 'steel2', 'steel')), u, u + w - .010, -o - .004, .06, .034 + r.choice((0, .006)), .076 + r.choice((0, .004, .010))); r.random() < .5 and f.b('steel3', u + w * .25, u + w * .6, -o - .010, -o + .012, .046, .064); u += w
    for i, us in ((0, (.12, .34)), (1, (.12,)), (2, (.10, .32)), (3, (.14, .37, .60, .83)), (4, (.12, .30))):
        x, y, a, L = side(i); f = F(m, x, y, 0, a)
        for u in us: track(m, *f.xy(u, -.022), a, .18 if i in (2, 3) else .15); f.b('steel2', u - .030, u + .030, -.030, .05, .066, .092); f.b('steel3', u - .014, u + .014, -.036, .01, .080, .100)
def gallery(m):
    """东南山脚的长廊：灰顶、红褐墙，一排白支脚架在钢台上；中段一座宽一点的站房，外侧一条斜钢坡和几个方墩"""
    x, y, a, L = side(3); f = F(m, *F(m, x, y, 0, a).xy(0, .100), .060, a); u0, u1 = .02, L - .015; w = .021
    f.b('steel2', u0 - .02, u1 + .01, -.052, .045, -.002, .010); f.b('under', u0, u1, -.012, .020, .010, .040)
    n = int((u1 - u0) / .078)
    for i in range(n + 1): u = u0 + .012 + (u1 - u0 - .024) * i / n; f.b('pier', u - .0085, u + .0085, -w - .012, -w + .012, .006, .038)
    f.b('pier', u0, u1, -w - .010, -w - .003, .024, .031); f.b('red', u0, u1, -w, w, .040, .088); f.b('slab', u0 - .004, u1 + .004, -w - .002, w + .004, .088, .095)
    for i in range(16): u = u0 + .03 + i * (u1 - u0 - .05) / 15; (.36 < u < .62) or f.b('roofg' if i % 2 else 'steel3', u - .012, u + .012, -w + .002, w - .002, .095, .097)
    s0, s1 = .37, .60; f.b('walld', s0 + .01, s1 - .01, -w - .034, -w, .030, .062); f.b('pier', s0, s1, -w - .042, -w + .004, .062, .070); f.b('soil', s0 + .02, s1 - .02, w, w + .058, -.02, .078); f.b('pier', s0 + .02, s1 - .02, w - .002, w + .062, .078, .086)
    for i in range(4): u = s0 + .042 + i * .044; f.b('red', u, u + .013, w + .006, w + .052, .085, .0885); f.b('under', u, u + .013, w + .020, w + .052, .0885, .090)
    # 外侧斜钢坡：上面一道道筋，隔一段一个方墩
    v0, v1 = -.056, -.128
    for i in range(int((L - .04) / .036)): u = .03 + i * .036; f.q('steel2' if i % 3 else 'steel3', [(u, v1, -.012), (u + .028, v1, -.012), (u + .028, v0, .006), (u, v0, .006)])
    for i in range(6): u = .09 + i * (L - .17) / 5; f.b('steel3', u - .017, u + .017, v1 - .008, v1 + .030, -.02, .030, .9); f.b('slab', u - .014, u + .014, v1 - .004, v1 + .026, .030, .036)

# ── 灌木 ─────────────────────────────────────────
def scrub(m, r, H):
    th, R, C, G, TV, WD = H; N = len(th); J = len(WD); rust = lambda k: k if r.random() < .97 else 'rust'
    for _ in range(9000):                                                                                    # 山顶：成片的边上和里面都冒一些，草地上零星几丛
        i = r.randrange(N); j = int(J * math.sqrt(r.random())); w = WD[j][i]
        if j < 21 or w < .12 or (w > .85 and r.random() < .5): continue
        x, y, z = G[j][i]; bush(m, r, x + r.uniform(-.005, .005), y + r.uniform(-.005, .005), z, r.choice((r.uniform(.008, .014), r.uniform(.012, .024))), rust('bush' if w > .9 and r.random() < .6 else r.choice(('bush', 'bush2', 'bush2', 'bush3'))))
    J -= 1
    for _ in range(7000):                                                                                    # 坡上、窄台上、从崖头往下垂的、崖脚堆的
        i = r.randrange(N); t = r.random(); j = J + int(t * 24.9); x, y, z = G[j][i]
        if abs((th[i] + math.pi) % (2 * math.pi) - math.pi - GULLY) < .13: 
            if r.random() < .5 or abs((th[i] + math.pi) % (2 * math.pi) - math.pi - GULLY - .030 - .062 * math.sin((j - J - 1) / 20 * 5.2)) < .055: continue
        elif C[i] > .5:
            if not ((t < TV[i] and TV[i] > .10) or (t < .03 and rn2(th[i], 30, 92) > .55) or (ledge(th[i]) > .5 and .40 < t < .66) or (t > .90 and rn2(th[i], 10, 90) > .42)): continue
        elif fb(x * 7, y * 7, 91) < .46: continue
        if z > -.02: bush(m, r, x, y, z + (.006 if t > .9 else 0), r.uniform(.010, .021), rust(r.choice(('bush', 'bush2', 'bush2', 'bush3'))))
def build(m):
    r = random.Random(17); fr = [F(m, CX, CY, 0, A), F(m, .17, -.235, 0, math.radians(24)), F(m, -.215, -.425, 0, math.radians(17)), F(m, COURT[0], COURT[1], 0, A), F(m, -.50, .075, 0, A)]
    B = list(zip(fr, ([(-U - .035, U, -D, D), (-U, -.12, -D - .07, -D), (.16, .30, -D - .17, -D), (-.12, .16, -D - .13, -D)], [(-.25, .26, -.075, .06)], [(-.065, .085, -.065, .065)], [(-.105, .105, -.082, .082)], [(-.06, .06, -.04, .04)]))) + [(F(m, x, y, 0, 0), [(-w * .5, w * .5, -w * .5, w * .5)]) for x, y, _, w in COL]
    trk = [p for P in PATH for p in P]; KEEP[:] = [lambda x, y: any(a - .012 < u < b + .012 and c - .012 < v < d + .012 for f, q in B for u, v in (f.uv(x, y),) for a, b, c, d in q), lambda x, y: any((x - a) ** 2 + (y - b) ** 2 < .0007 for a, b in trk)]
    H = hill(m); ring(m); tower(m); longhouse(m); block(m); court(m); [column(m, *q) for q in COL]; [fence(m, P, r) for P in FENCES]; trail(m, H); chassis(m, r); gallery(m); scrub(m, r, H)
    for k, (v, f) in m.d.items(): v[:] = [(x * .94, y * .94 + .01, z) for x, y, z in v]                          # 整体收一点，连履带刚好两个半径宽
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print('面数', sum(len(f) for v, f in m.d.values()), '用时', round(time.time() - t, 2)); print({k: len(f) for k, (v, f) in m.d.items()}); print('最高', max(p[2] for v, f in m.d.values() for p in v), [k for k in m.d if k not in MAT])

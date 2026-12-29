"""茨沃涅克：卡西米尔南部边境线上的要塞，如今是一座小一号的移动城市。没有专属官方画面，照原文搭（AW-ST3、AW-ST4）：
直边的厚底盘（照《大地巡旅》移动城市剖面图）→ 四角断了头的旧炮塔和哨站 → 正中一小簇方直高楼，最高那座顶着酒红霓虹的穹顶（楼的样子照 kxstreet）
→ 东北的新城区工地 → 西南的废弃街区，旧货箱堆成山 → 中心城区边上一座纪念雕塑。"""
from citykit import *
MAT = {'hull': ('#5b6963', .8, 0), 'hull2': ('#7a8982', .75, 0), 'hole': ('#0b0f0f', 1, 0), 'track': ('#4a5550', .9, 0), 'dock': ('#5a3026', .8, 0), 'rim': ('#55615b', .7, 0),
       'deck': ('#262f2d', .95, 0), 'road': ('#2e3634', .9, 0), 'plaza': ('#3c4541', .9, 0), 'pit': ('#141918', 1, 0),
       'twr': ('#232d2f', .5, 0), 'twr2': ('#2a3436', .55, 0), 'twr3': ('#1b2324', .5, 0), 'fin': ('#66756f', .6, 0), 'top': ('#29322f', .9, 0), 'gear': ('#475451', .8, 0),
       'old': ('#40352f', .9, 0), 'old2': ('#4d3f38', .9, 0), 'tile': ('#4c5854', .85, 0), 'tile2': ('#5c4d42', .85, 0),
       'stone': ('#454a43', .95, 0), 'stoneh': ('#666c5f', .9, 0), 'stoned': ('#2a2e29', 1, 0), 'steel': ('#66716b', .55, 0), 'gun': ('#465049', .5, 0),
       'crane': ('#5c5230', .7, 0), 'conc': ('#525a55', .9, 0), 'concd': ('#2d3330', .95, 0),
       'c1': ('#6a3a30', .8, 0), 'c2': ('#2e4e52', .8, 0), 'c3': ('#61582f', .8, 0), 'c4': ('#44494b', .8, 0), 'c5': ('#4c2c44', .8, 0), 'c6': ('#5c1f22', .8, 0), 'tin': ('#454a46', .7, 0), 'art': ('#8b9188', .6, 0),
       'domed': ('#3c1422', .4, .16), 'wine': ('#9a2c50', .7, .42), 'drum': ('#7a1f3c', .7, .26), 'win': ('#d8c8a0', .7, .42), 'winc': ('#8fb8bc', .7, .32), 'cyan': ('#2a9ab4', .7, .36), 'shop': ('#c2a35f', .7, .42), 'portd': ('#8a7a52', .7, .20), 'port': ('#d8c8a0', .7, .42), 'seam': ('#8a7a52', .7, .30), 'lamp': ('#e4e2d0', .7, .7), 'flood': ('#d8dccb', .7, 44), 'floodh': ('#e2d4b6', .7, 40), 'floodw': ('#e6cfa2', .7, 52)}          # flood 开头的只放在灯罩底下、背着镜头，用来照亮地面
Z = .20                                                                                         # 城面高
X0, Y0, CH = .90, .64, .14                                                                      # 底盘半宽、半深、斜切的角
HULL = [(-X0, -Y0 + CH), (-X0 + CH, -Y0), (X0 - CH, -Y0), (X0, -Y0 + CH), (X0, Y0 - CH), (X0 - CH, Y0), (-X0 + CH, Y0), (-X0, Y0 - CH)]
SX, SY = .345, -.10                                                                             # 两条缝：南北向一条、东西向一条

# ---------- 小工具 ----------
def edges(P): return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def inset(P, t):
    n = len(P); L = []; o = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y); L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k; o.append((x + a * s, y + b * s))
    return o
def face(m, k, x, y, z, w, h, out=.003):
    """贴在南墙上的一块：中心 x，墙面 y"""
    m.box(k, x, y - out / 2, z, w, out, h)
def cyl(m, k, p, q, r0, r1, n=10):
    """从 p 到 q 的圆管"""
    d = [q[i] - p[i] for i in range(3)]; L = math.sqrt(sum(a * a for a in d)); d = [a / L for a in d]; u = (-d[1], d[0], 0); l = math.hypot(*u[:2]) or 1; u = (u[0] / l, u[1] / l, 0) if math.hypot(d[0], d[1]) > 1e-5 else (1, 0, 0); v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    R = lambda c, r: [tuple(c[i] + r * (math.cos(t) * u[i] + math.sin(t) * v[i]) for i in range(3)) for t in [2 * math.pi * j / n for j in range(n)]]; m.add(k, R(p, r0) + R(q, r1), [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))])

# ---------- 底盘 ----------
def cell(m, p, d, n, u0, u1, z0, z1, hole, back, cut=.011, dep=.016):
    """侧壁上的一格：板子上开一个切了角的窗洞，洞有深度。hole=(左,右,下,上) 是四边留多宽"""
    a, b, c, e = u0 + hole[0], u1 - hole[1], z0 + hole[2], z1 - hole[3]; T = lambda u, z, o=0: (p[0] + d[0] * u - n[0] * o, p[1] + d[1] * u - n[1] * o, z)
    O = [T(u0, z0), T(u1, z0), T(u1, z1), T(u0, z1)]; H = [(a + cut, c), (b - cut, c), (b, c + cut), (b, e - cut), (b - cut, e), (a + cut, e), (a, e - cut), (a, c + cut)]
    m.add('hull', O + [T(*h) for h in H], [(0, 1, 5, 4), (1, 6, 5), (1, 2, 7, 6), (2, 8, 7), (2, 3, 9, 8), (3, 10, 9), (3, 0, 11, 10), (0, 4, 11)])
    m.add('hull2', [T(*h) for h in H] + [T(*h, dep) for h in H], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]); m.add(back, [T(*h, dep) for h in H], [tuple(range(8))])
def chassis(m, r):
    B, T = .046, Z - .016; m.prism('hole', inset(HULL, .05), -.3, B + .01); m.prism('hull', inset(HULL, .03), B, T); tiers = [(B, .087), (.087, .129), (.129, T)]
    m.prism('hull2', HULL, B - .001, B + .004)
    for ei, (p, q) in enumerate(edges(HULL)):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); n = (d[1], -d[0]); a = math.atan2(d[1], d[0]); south = n[1] < -.9; east = n[0] > .9
        N = max(1, round(L / .19)); W = L / N; shaft = {2, 6} if south else {2} if L > .8 else set()
        for i in range(N):
            u = i * W
            if L < .3:                                                                            # 四个斜角：红褐色的对接口，照剖面图右端
                for z0, z1 in tiers: m.add('hull', [(p[0] + d[0] * s, p[1] + d[1] * s, z) for s, z in ((u, z0), (u + W, z0), (u + W, z1), (u, z1))], [(0, 1, 2, 3)])
                for z in (.078, .150): c = (p[0] + d[0] * L * .5, p[1] + d[1] * L * .5); [cyl(m, 'dock', (c[0] + d[0] * s, c[1] + d[1] * s, z), (c[0] + d[0] * s + n[0] * .022, c[1] + d[1] * s + n[1] * .022, z), .024, .019, 8) for s in (-.028, 0, .028)]
                continue
            if i in shaft:                                                                        # 升降梯的竖槽
                cell(m, p, d, n, u, u + W, B, T, (.030, .030, .008, .008), 'hole', .008, .028)
                for j in range(4): s = u + .030 + (W - .060) * (j + .5) / 4; m.box('hull2', p[0] + d[0] * s - n[0] * .010, p[1] + d[1] * s - n[1] * .010, B + .008, .010, .020, T - B - .016, a)
                continue
            for t, (z0, z1) in enumerate(tiers):
                k = (2, 1, 3)[(i + t) % 3] if t < 2 else (2, 3)[i % 2]
                for j in range(k): lit = south and (i, t, j) in ((0, 2, 1), (3, 2, 0), (3, 2, 1), (5, 2, 2), (7, 2, 1)); e = (.013 if j == 0 else .006, .013 if j == k - 1 else .006, .006, .006); cell(m, p, d, n, u + W * j / k, u + W * (j + 1) / k, z0, z1, e, 'portd' if lit else 'hole'); lit and m.box('port', p[0] + d[0] * (u + W * (j + .5) / k) - n[0] * .013, p[1] + d[1] * (u + W * (j + .5) / k) - n[1] * .013, z0 + .026, W / k * .62, .004, .018, a)
        for i in range(N + 1):
            if L < .3: break
            s = i * W; m.box('hull2', p[0] + d[0] * s + n[0] * .003, p[1] + d[1] * s + n[1] * .003, B, .018, .014, T - B, a)          # 竖的加强筋
        k = max(2, round(L / .115))                                                                # 履带脚：两层梯形，成对，比侧壁探出来一点
        for i in range(k):
            s = L * (i + .5) / k + (.010 if i % 2 == 0 else -.010); x, y = p[0] + d[0] * s, p[1] + d[1] * s
            if L < .3 and i != 0 and k > 1: continue
            m.box('track', x - n[0] * .022, y - n[1] * .022, -.12, .092, .082, .137, a); m.box('track', x - n[0] * .024, y - n[1] * .024, .017, .090, .076, .022, a, .78)
        for i in range(int(L / .062)): s = (i + .5) * L / int(L / .062); m.box('hole', p[0] + d[0] * s + n[0] * .0035, p[1] + d[1] * s + n[1] * .0035, Z - .011, .022, .004, .006, a)          # 城面边上一排小孔
    for i, w in ((.5, .028), (1.5, .017), (3.5, .024), (5, .028), (7.5, .022)): x = -X0 + CH + i * .19; m.box('hull2', x, -Y0 - .010, Z - .010, .046, .020, .006); down(m, 'floodh', x, -Y0 - .010, Z - .0105, w, .009)
    # 城面：四块地，中间两条缝，缝底一点暗光
    R = inset(HULL, .0); m.prism('seam', inset(HULL, .04), Z - .06, Z - .020); g = .012
    for sx in (0, 1):
        for sy in (0, 1): P = [(x, y) for x, y in clip(clip(R, 0, SX + (g if sx else -g), sx), 1, SY + (g if sy else -g), sy)]; m.prism('rim', P, Z - .024, Z - .001); m.prism('deck', inset(P, .014), Z - .002, Z)
def clip(P, ax, v, keep_hi):
    """沿坐标轴切一刀，留大的一边或小的一边"""
    o = []
    for a, b in edges(P):
        A, B = (a[ax] >= v) == bool(keep_hi), (b[ax] >= v) == bool(keep_hi)
        if A: o.append(a)
        if A != B: t = (v - a[ax]) / (b[ax] - a[ax]); o.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return o

# ---------- 旧哨站和炮塔 ----------
def lerp(K, t):
    """K=[(角度, 高度比例)]，角度从小到大，头尾相接"""
    K = K + [(K[0][0] + 360, K[0][1])]; t = (t - K[0][0]) % 360 + K[0][0]
    for (a, p), (b, q) in zip(K, K[1:]):
        if t <= b: return p + (q - p) * (t - a) / (b - a) if b > a else q
    return K[-1][1]
def stump(m, x, y, R, h, crown, floors, t=.030, n=8, rot=.3927, batter=1.12, seed=0):
    """断了头的塔：多边形的厚墙，墙头照 crown=[(方向度数, 高度比例)] 走，陡的地方就是裂口；floors=[(从,到,高度比例)] 是里面还剩的几块楼板"""
    q = random.Random(seed); f = lambda a: math.cos(math.pi / n) / math.cos((a - rot + math.pi / n) % (2 * math.pi / n) - math.pi / n); A = sorted({round(i * 360 / 40, 1) for i in range(40)} | {round(a % 360, 1) for a, _ in crown}); N = len(A); w = [1 - .07 * q.random() for _ in range(9)]; H = [h * lerp(crown, a) * w[int(a / 40) % 9] for a in A]
    def P(i, z, d): a = math.radians(A[i % N]); k = (R * (1 + (batter - 1) * max(0, 1 - z / h * 1.5)) - d) * f(a); return x + k * math.cos(a), y + k * math.sin(a), Z + z
    for i in range(N):
        j = (i + 1) % N; a, b = H[i], H[j]; v = [P(i, 0, 0), P(i, a * .5, 0), P(i, a, 0), P(j, 0, 0), P(j, b * .5, 0), P(j, b, 0), P(i, 0, t), P(i, a, t), P(j, 0, t), P(j, b, t)]; m.add('stone', v, [(0, 3, 4, 1), (1, 4, 5, 2), (8, 6, 7, 9)]); m.add('stoneh', [v[2], v[5], v[9], v[7]], [(0, 1, 2, 3)])
    for a0, a1, z in floors:
        k = max(2, round((a1 - a0) / 18)); C = [(x + math.cos(math.radians(a)) * (R - t * .9) * f(math.radians(a)), y + math.sin(math.radians(a)) * (R - t * .9) * f(math.radians(a))) for a in [a0 + (a1 - a0) * i / k for i in range(k + 1)]]; m.prism('stoned', C + ([(x, y)] if a1 - a0 < 359 else []), Z, Z + h * z, 1, (x, y)); m.add('stone' if z > .7 else 'stoneh', [(X, Y, Z + h * z + .0008) for X, Y in C + ([(x, y)] if a1 - a0 < 359 else [])], [tuple(range(k + 1 + (a1 - a0 < 359)))])
def band(m, x, y, R, z, h, n=8, rot=.3927, k='stoneh', arcs=((0, 360),)):
    """塔身上一圈挑出来的石带"""
    f = lambda a: math.cos(math.pi / n) / math.cos((a - rot + math.pi / n) % (2 * math.pi / n) - math.pi / n)
    for a0, a1 in arcs:
        c = [math.radians(a0 + (a1 - a0) * i / 24) for i in range(25)]
        for a, b in zip(c, c[1:]): m.prism(k, [(x + r_ * f(t) * math.cos(t), y + r_ * f(t) * math.sin(t)) for r_, t in ((R, a), (R, b), (R - .014, b), (R - .014, a))], Z + z, Z + z + h)
def rubble(m, q, x, y, R, n, s=.026):
    for _ in range(n): a, d = q.uniform(0, 6.28), R * math.sqrt(q.random()); w = q.uniform(.6, 1.2) * s; m.box(q.choice(('stone', 'stoned', 'stone', 'stoneh')), x + d * math.cos(a), y + d * math.sin(a) * .8, Z - .004, w, w * .8, w * q.uniform(.4, .8), q.choice((0, .25, -.2)), .8)
def slit(m, x, y, R, z, deg, w=.055, h=.013):
    """射击口：一道黑的横缝，上面一条石檐"""
    a = math.radians(deg); n = (math.cos(a), math.sin(a)); m.box('hole', x + n[0] * R, y + n[1] * R, z, w, .014, h, a + math.pi / 2); m.box('stoneh', x + n[0] * R, y + n[1] * R, z + h, w * 1.2, .022, .006, a + math.pi / 2)
def ruinwall(m, q, a, b, h, t=.026, prof=None):
    """残墙：墙头是一条连着的断线，两头塌下去，不做成一格格的垛口；外侧几道扶垛"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1] * t / 2, d[0] * t / 2); ang = math.atan2(d[1], d[0]); prof = prof or q.choice(([(0, .30), (.05, .34), (.05, .72), (.19, .80), (.19, 1), (.55, 1), (.60, .90), (.60, .50), (.74, .44), (.74, .86), (.95, .80), (1, .30)], [(0, .55), (.08, .62), (.08, 1), (.40, 1), (.45, .88), (.45, .40), (.60, .34), (.60, .95), (.90, 1), (.90, .60), (1, .50)], [(0, .24), (.14, .36), (.14, .80), (.24, .86), (.24, 1), (.80, 1), (.84, .90), (.84, .52), (1, .40)]))
    for (u, p), (v, s) in zip(prof, prof[1:]):
        P, Q = (a[0] + d[0] * L * u, a[1] + d[1] * L * u), (a[0] + d[0] * L * (v + 1e-4), a[1] + d[1] * L * v); V = [(c[0] + e * n[0], c[1] + e * n[1], z) for c, w in ((P, p), (Q, s)) for e in (-1, 1) for z in (Z - .01, Z + h * w)]; m.add('stone', V, [(0, 4, 5, 1), (6, 2, 3, 7), (2, 0, 1, 3), (4, 6, 7, 5)]); m.add('stoneh', [V[1], V[5], V[7], V[3]], [(0, 1, 2, 3)])
    for i in range(1, max(2, round(L / .10))): f = i / max(2, round(L / .10)); w = lerp2(prof, f); m.box('stone', a[0] + d[0] * L * f, a[1] + d[1] * L * f, Z - .01, .018, t * 1.8, h * w * .8 + .01, ang, .75)
def lerp2(K, t):
    for (a, p), (b, q) in zip(K, K[1:]):
        if t <= b: return p + (q - p) * (t - a) / (b - a) if b > a else min(p, q)
    return K[-1][1]
def turret(m, x, y):
    """东南角：还留着转盘和半截炮管，朝东南。炮室只剩前半个，后半边敞着"""
    stump(m, x, y, .130, .125, [(0, .95), (70, 1), (110, 1), (122, .60), (150, .52), (162, .9), (300, 1), (330, .95)], [(0, 360, .74)], .026, 8, seed=5); k = lambda R, n=24: poly(n, R, 0, x, y); m.prism('steel', k(.099), Z + .09, Z + .108); m.prism('gun', k(.084), Z + .108, Z + .122)
    a = math.radians(-44); d = (math.cos(a), math.sin(a)); T = lambda u, v, z: (x + d[0] * u - d[1] * v, y + d[1] * u + d[0] * v, Z + z); D = [(-.030, -.068), (.030, -.062), (.062, -.030), (.062, .030), (.030, .062), (-.030, .068)]; E = [(-.030, -.054), (.018, -.048), (.040, -.024), (.040, .024), (.018, .048), (-.030, .054)]
    m.add('gun', [T(*c, .122) for c in D] + [T(*c, .176) for c in E], [(i, i + 1, i + 7, i + 6) for i in range(5)]); m.add('steel', [T(*c, .176) for c in E], [tuple(range(6))]); m.add('hole', [T(-.030, -.068, .122), T(-.030, .068, .122), T(-.030, .054, .176), T(-.030, -.054, .176)], [(1, 0, 3, 2)]); m.box('gun', *T(-.052, .01, 0)[:2], Z + .122, .040, .050, .022, a)
    cyl(m, 'gun', T(.040, 0, .150), T(.092, 0, .156), .025, .023, 12); cyl(m, 'steel', T(.092, 0, .156), T(.205, 0, .168), .0175, .017, 12); cyl(m, 'stoneh', T(.196, 0, .167), T(.214, .001, .169), .021, .0225, 12); m.add('hole', [T(.2145, .0175 * math.cos(i * .628), .169 + .0175 * math.sin(i * .628)) for i in range(10)], [tuple(range(10))])
    for deg in (-90, -135): slit(m, x, y, .122, Z + .055, deg)
    return x, y
def ruins(m, r):
    q = random.Random(44); cx, cy = .752, .485
    x, y = -cx, cy; stump(m, x, y, .128, .30, [(-30, .34), (0, .42), (8, .74), (40, .80), (46, .98), (110, 1), (190, .97), (232, .90), (238, .62), (285, .55), (292, .30)], [(10, 236, .95), (236, 292, .58), (292, 370, .38)], .034, 6, .52, 1.14, 3); band(m, x, y, .131, .185, .012, 6, .52, 'stoneh', ((46, 232),))          # 西北：最高的一座，朝城里塌了三分之一
    [slit(m, x, y, .117, Z + z, d) for z, d in ((.125, -120), (.125, 180), (.055, -90))]
    for X, Y, h in ((-.800, .568, .350), (-.704, .566, .335)): m.box('steel', X, Y, Z + .2, .013, .013, h - .2)          # 断口上露出来的钢骨
    x, y = cx, cy; stump(m, x, y, .115, .17, [(0, .9), (120, 1), (150, .95), (160, .45), (215, .35), (228, .75), (300, .85)], [(150, 226, .34), (-134, 150, .82)], .030, 8, seed=9); slit(m, x, y, .112, Z + .075, -90)          # 东北：挨着工地，只剩半截
    x, y = -cx, -cy + .01; stump(m, x, y, .124, .215, [(-55, .40), (-20, .46), (-10, .92), (60, 1), (150, 1), (205, .95), (214, .70), (262, .62), (272, .36)], [(-12, 210, .90), (210, 268, .62), (268, 348, .44)], .032, 8, seed=12); band(m, x, y, .127, .118, .011, 8, .3927, 'stoneh', ((-8, 262),)); [slit(m, x, y, .119, Z + z, d) for z, d in ((.070, -135), (.070, 180), (.040, -45))]          # 西南：哨站
    turret(m, cx, -cy + .01)
    D1, D2 = [(0, 1), (.22, .97), (.22, .80), (.45, .74), (.45, .50), (.52, .46), (.52, .62), (.72, .56), (.72, .28), (1, .10)], [(0, 1), (.30, .96), (.34, .88), (.34, .58), (.60, .52), (.60, .34), (.86, .24), (1, .08)]
    for a, b, h, p in (((-.645, .603), (-.28, .603), .20, D1), ((-.866, .375), (-.866, .02), .19, D2), ((-.866, -.36), (-.866, -.11), .14, D2), ((.655, -.610), (.560, -.612), .110, D2), ((.868, -.36), (.868, -.02), .15, D1), ((.866, .38), (.866, .12), .13, D2), ((.65, .603), (.42, .603), .13, D1), ((-.17, .603), (.03, .603), .07, None)): ruinwall(m, q, a, b, h, .028, p)
    for X, Y, R in ((-.62, .43, .045), (-.63, -.54, .035), (.61, -.53, .045), (.63, .545, .035), (-.83, -.04, .035)): rubble(m, q, X, Y, R, 5)
# ---------- 楼 ----------
def parapet(m, x, y, z, w, d, k='fin', t=.010, h=.007):
    """女儿墙：顶面微微朝北斜，逆光时是一条亮边"""
    for s in (-1, 1):
        yy = y + s * (d - t) / 2; m.add(k, [(x - w / 2, yy - t / 2, z), (x + w / 2, yy - t / 2, z), (x + w / 2, yy + t / 2, z), (x - w / 2, yy + t / 2, z), (x - w / 2, yy - t / 2, z + h), (x + w / 2, yy - t / 2, z + h), (x + w / 2, yy + t / 2, z + h * .45), (x - w / 2, yy + t / 2, z + h * .45)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        m.box(k, x + s * (w - t) / 2, y, z, t, d, h * .8)
def lights(m, q, x, yf, z, w, h, fl, bay, groups, k='win', stray=.03):
    """南墙的窗：成组亮，组外零星一两扇。groups=[(左,右,下,上)] 按 0~1"""
    n = max(2, round(w / bay)); f = max(2, round(h / fl)); W, F = w / n, h / f
    for j in range(f):
        for i in range(n):
            u, v = (i + .5) / n, (j + .5) / f; on = any(a <= u <= b and c <= v <= e for a, b, c, e in groups)
            if q.random() < (.72 if on else stray): face(m, k if q.random() < .8 else 'winc', x - w / 2 + (i + .5) * W, yf, z + (j + .28) * F, W * .62, F * .46, .004)
def tower(m, q, x, y, w, d, h, k='twr', ribs=4, band=0, groups=(), roof='box', z=Z, stray=.03):
    """方直的玻璃楼：竖棱或横线，顶上一圈女儿墙和机房"""
    m.box(k, x, y, z, w, d, h); yf = y - d / 2
    for i in range(ribs + 1 if ribs else 0): m.box('fin' if i in (0, ribs) else 'gear', x - w / 2 + w * i / ribs, yf, z, .009, .012, h)
    for i in range(3 if ribs else 0): m.box('fin', x + w / 2, y - d / 2 + d * (i + .5) / 3, z, .010, .010, h)
    if band:
        for i in range(1, round(h / band)): m.box('gear', x, y, z + i * band, w + .010, d + .010, .008)
    lights(m, q, x, yf, z + .02, w * .94, h - .03, .044, .024, groups, stray=stray); m.box('top', x, y, z + h, w, d, .002); parapet(m, x, y, z + h, w + .008, d + .008)
    if roof == 'box': e = q.choice((-1, 1)); m.box('twr2', x + e * w * .16, y + d * .12, z + h, w * .46, d * .50, .030); m.box('gear', x + e * w * .16, y + d * .12, z + h + .030, w * .48, d * .52, .004); m.box('gear', x - e * w * .27, y + q.choice((-.2, .22)) * d, z + h, w * .22, d * .26, .014)
    elif roof == 'step': m.box(k, x, y, z + h, w * .66, d * .66, .05); parapet(m, x, y, z + h + .05, w * .68, d * .68); m.box('gear', x, y, z + h + .05, w * .25, d * .25, .05)
def arc(m, q, x, y, w, d, h):
    """圆弧肩的玻璃楼（kxstreet 左起第二座）：顶边是一道往东落的弧"""
    n = 9; top = [h * (1 - .16 * (i / n) ** 2.4) for i in range(n + 1)]; yf, yb = y - d / 2, y + d / 2
    for i in range(n): a, b = x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n; A, B = Z + top[i], Z + top[i + 1]; m.add('twr2', [(a, yf, Z), (b, yf, Z), (b, yf, B), (a, yf, A), (a, yb, Z), (b, yb, Z), (b, yb, B), (a, yb, A)], [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7)] + ([(1, 5, 6, 2)] if i == n - 1 else []) + ([(4, 0, 3, 7)] if i == 0 else [])); m.beam('fin', (a, yf, A), (b, yf, B), .012, .008); m.beam('fin', (a, yb, A), (b, yb, B), .012, .008)
    for i in range(6): u = i / 5; m.box('gear' if 0 < i < 5 else 'fin', x - w / 2 + w * u, yf, Z, .008, .012, h * (1 - .16 * u ** 2.4))
    lights(m, q, x, yf, Z + .02, w * .94, h * .80, .044, .022, [(.0, .55, .55, .8), (.5, 1, .15, .3)])
def dome(m, q, x, y):
    """穹顶楼：全城最高。方直的楼身退一层，一圈柱子的圆鼓座，上面是半球；底圈和肋是酒红霓虹"""
    w, d, h = .185, .165, .445; tower(m, q, x, y, w, d, h, 'twr2', 6, 0, [(.0, .5, .30, .52), (.5, 1, .68, .84)], None); z = Z + h; m.box('twr', x, y, z, .184, .166, .012); m.box('twr2', x, y, z + .012, .158, .146, .026); parapet(m, x, y, z + .038, .164, .152); z += .040
    m.prism('drum', poly(24, .085, 0, x, y), z, z + .062); m.prism('twr3', poly(24, .092, 0, x, y), z, z + .014)
    for i in range(16): a = (i + .5) * math.pi / 8; m.box('fin', x + .090 * math.cos(a), y + .090 * math.sin(a), z, .012, .015, .062, a)
    z += .060; m.prism('fin', poly(32, .110, 0, x, y), z, z + .010); R = .106; ringt(m, 'wine', x, y, z + .010, R + .003, .012, .013); z += .014; n, k = 32, 9; T = [i * (math.pi / 2 - .17) / k for i in range(k + 1)]; V = [(x + R * .97 * math.cos(t) * math.cos(2 * math.pi * i / n), y + R * .97 * math.cos(t) * math.sin(2 * math.pi * i / n), z + R * 1.04 * math.sin(t)) for t in T for i in range(n)]
    m.add('domed', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)])
    for i in range(10):
        a = (i + .5) * math.pi / 5; pts = [(x + R * math.cos(t) * math.cos(a), y + R * math.cos(t) * math.sin(a), z + R * 1.04 * math.sin(t) - .003) for t in T]
        for p, s in zip(pts, pts[1:]): cyl(m, 'wine', p, s, .0050, .0050, 5)
    zt = z + R * 1.02; m.prism('fin', poly(12, .025, 0, x, y), zt - .006, zt + .005); m.prism('wine', poly(10, .015, 0, x, y), zt + .005, zt + .021); m.prism('fin', poly(10, .021, 0, x, y), zt + .021, zt + .030, .4); m.box('fin', x, y, zt + .030, .007, .007, .030)
def ringt(m, k, x, y, z, R, t, h, n=32):
    c = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]; v = [(x + a * q, y + b * q, zz) for q, zz in ((R, z), (R, z + h), (R - t, z + h), (R - t, z)) for a, b in c]; m.add(k, v, [(j * n + i, j * n + (i + 1) % n, ((j + 1) % 4) * n + (i + 1) % n, ((j + 1) % 4) * n + i) for j in range(4) for i in range(n)])
def core(m, q):
    dome(m, q, .035, .235)
    arc(m, q, -.150, .335, .125, .105, .40)
    tower(m, q, .212, .345, .100, .100, .41, 'twr', 0, .046, [(.0, 1, .30, .42)]); face(m, 'winc', .212, .295, Z + .35, .066, .036, .008)          # 方直细楼，顶上南面一小块屏（kxstreet 右边那座）
    tower(m, q, -.275, .215, .120, .110, .30, 'twr', 5, 0, [(.4, 1, .55, .8), (0, .4, .1, .25)], 'step')
    tower(m, q, -.130, .145, .110, .095, .20, 'twr3', 4, 0, [(.2, .8, .3, .7)])
    tower(m, q, .225, .165, .130, .105, .22, 'twr2', 0, .044, [(.3, 1, .5, .8)]); face(m, 'cyan', .185, .1125, Z + .125, .020, .060, .010)
    tower(m, q, -.300, .400, .110, .100, .24, 'twr2', 4, 0, [(.0, .5, .6, .9)])
    tower(m, q, .075, .475, .120, .100, .30, 'twr3', 5, 0, [(.0, .6, .75, .95)])
    m.box('twr3', .035, .125, Z, .190, .060, .060); parapet(m, .035, .125, Z + .060, .194, .064); [face(m, 'shop', .035 + i * .038, .095, Z + .012, .024, .026, .005) for i in (-2, -1, 1, 2)]          # 穹顶楼脚下的裙楼，正对大街

# ---------- 中层楼和老房子 ----------
def gable(m, q, x, y, w, d, h, wk, rk, ns=False, lit=.30):
    """老房子：陡坡顶。ns 时屋脊南北向，山墙朝我们；否则屋脊偏南，朝北那面坡长，吃得到月光"""
    z = Z; rh = w * .62 if ns else d * .46; W, D = w / 2, d / 2; o = .012
    if ns: b = [(-W, -D), (W, -D), (W, D), (-W, D)]; R = [(0, -D - o, h + rh), (0, D + o, h + rh)]; E = [(-W - o, -D - o, h - .006), (W + o, -D - o, h - .006), (W + o, D + o, h - .006), (-W - o, D + o, h - .006)]; m.add(wk, [(x + a, y + c, z) for a, c in b] + [(x + a, y + c, z + h) for a, c in b] + [(x, y - D, z + h + rh * .96), (x, y + D, z + h + rh * .96)], [(0, 1, 5, 8, 4), (1, 2, 6, 5), (2, 3, 7, 9, 6), (3, 0, 4, 7)]); F = [(1, 2, 5, 4), (3, 0, 4, 5)]
    else: k = -.30 * d; R = [(-W - o, k, h + rh), (W + o, k, h + rh)]; E = [(-W - o, -D - o, h - .006), (W + o, -D - o, h - .006), (W + o, D + o, h - .006), (-W - o, D + o, h - .006)]; m.add(wk, [(x + a, y + c, z) for a, c in ((-W, -D), (W, -D), (W, D), (-W, D))] + [(x + a, y + c, z + h) for a, c in ((-W, -D), (W, -D), (W, D), (-W, D))] + [(x - W, y + k, z + h + rh * .96), (x + W, y + k, z + h + rh * .96)], [(0, 1, 5, 4), (1, 2, 6, 9, 5), (2, 3, 7, 6), (3, 0, 4, 8, 7)]); F = [(0, 1, 5, 4), (2, 3, 4, 5)]
    m.add(rk, [(x + a, y + c, z + e) for a, c, e in E + R], F); m.box('old2', x + W * .5, y + (D * .3 if ns else k + .02), z + h + rh * .4, .016, .016, rh * .75)
    n = max(2, round(w / .034))
    for i in range(n):
        for j in range(max(1, round(h / .05))):
            if q.random() < lit: face(m, 'win', x - W + (i + .5) * w / n, y - D, z + .016 + j * .046, .015, .020, .004)
def spire(m, x, y, h):
    """老房子转角上带细尖顶的小塔楼（G07 街两侧）"""
    m.prism('old2', poly(8, .026, 0, x, y), Z, Z + h); m.prism('tile', poly(8, .032, 0, x, y), Z + h, Z + h + .075, .05)
def midrise(m, q):
    for x, y, w, d, h, k, rb, g in ((-.490, .475, .230, .075, .120, 'twr2', 6, []), (-.490, .335, .230, .075, .120, 'twr', 6, [(.55, .9, .3, 1)]), (-.490, .195, .230, .075, .100, 'twr2', 6, [(.1, .4, .0, 1)]), (-.715, .205, .100, .100, .150, 'twr3', 3, [(.0, .7, .5, .8)]), (-.270, .040, .110, .085, .130, 'twr', 4, [(.0, .5, .2, .8)]), (.265, .015, .100, .085, .130, 'twr3', 3, [(.3, 1, .4, 1)]), (.145, .010, .080, .085, .100, 'twr', 3, []),
                                    (.440, -.205, .120, .100, .165, 'twr2', 4, [(.0, .5, .4, .9)]), (.590, -.200, .110, .095, .120, 'twr', 4, [(.5, 1, .2, .7)]), (.730, -.190, .110, .095, .090, 'twr3', 4, []), (.297, .520, .058, .090, .070, 'twr', 2, []), (.297, .405, .058, .085, .055, 'twr2', 2, []), (.200, .510, .090, .085, .110, 'twr2', 3, []), (.445, -.350, .115, .090, .110, 'twr3', 4, [(.3, .9, .1, .9)])):
        tower(m, q, x, y, w, d, h, k, rb, 0, g, 'box')
    face(m, 'cyan', .640, -.2475, Z + .060, .016, .045, .012)
    for x, y, w, d, h, ns, wk, rk in ((-.720, .050, .11, .07, .050, 0, 'old', 'tile'), (-.575, .070, .12, .07, .045, 0, 'old2', 'tile2'), (-.420, .070, .11, .07, .055, 0, 'old', 'tile'), (-.655, -.030, .11, .055, .040, 0, 'old2', 'tile'), (-.510, -.025, .10, .055, .045, 0, 'old', 'tile2'),          # 西北那块地的南沿
                                      (.100, -.165, .085, .088, .060, 0, 'old', 'tile'), (.100, -.275, .085, .088, .055, 0, 'old2', 'tile2'), (.100, -.390, .085, .088, .060, 0, 'old', 'tile'), (.100, -.505, .085, .088, .050, 0, 'old2', 'tile'),          # 大街东边一排
                                      (.220, -.175, .11, .080, .070, 0, 'old2', 'tile'), (.220, -.300, .11, .07, .055, 0, 'old', 'tile2'), (.220, -.405, .11, .07, .050, 0, 'old2', 'tile'), (.220, -.515, .11, .07, .050, 0, 'old', 'tile'), (.500, -.535, .10, .06, .045, 0, 'old2', 'tile2'),
                                      (-.105, -.405, .090, .088, .060, 0, 'old', 'tile2'), (-.105, -.525, .090, .088, .050, 0, 'old2', 'tile'),          # 大街西边
                                      (.440, -.480, .11, .07, .055, 0, 'old', 'tile'), (.570, -.330, .09, .07, .055, 0, 'old2', 'tile2'), (.570, -.440, .10, .07, .050, 0, 'old', 'tile')): gable(m, q, x, y, w, d, h, wk, rk, ns)
    spire(m, .052, -.222, .105); spire(m, -.058, -.475, .090); spire(m, .162, -.452, .085)
def street(m, q):
    """大街：从南边直通穹顶楼脚下，两侧店面的光落在路上"""
    m.box('road', .0, -.27, Z, .078, .68, .0025); m.box('road', .02, -.600, Z, 1.12, .036, .0025); m.box('road', -.33, -.075, Z, .95, .034, .0025); m.box('road', .60, -.075 + .02, Z, .46, .034, .0025); m.box('road', .40, .25, Z, .05, .60, .0025)
    for i in range(9):
        y = -.55 + i * .058
        for s, x in ((1, .0585), (-1, -.0635)):
            if s < 0 and y > -.24: continue
            if q.random() < .62: m.box('shop', x + .0 * s, y, Z + .010, .004, .030, .016)
    for y in (-.55, -.43, -.31, -.19, -.07): lamp(m, .036, y, -1)
    for x in (-.80, -.62, -.44, -.26): lamp(m, x, -.052, 1, .030)
    for x, y in ((.46, -.262), (.66, -.262), (.50, -.030), (-.33, .128), (-.60, .128), (.285, -.225), (.285, -.460), (-.045, -.360), (.080, -.585), (.235, -.585), (-.130, -.595), (.470, -.592), (.160, -.340), (.160, -.225), (.505, -.395)): lamp(m, x, y, 1 if x > 0 else -1, .028)
def lamp(m, x, y, e, w=.042):
    """路灯：杆子、朝 e 那边伸出来的灯头，灯下一小片亮"""
    m.box('gear', x, y, Z, .006, .006, .046); m.box('gear', x + e * .010, y, Z + .046, .026, .012, .004); down(m, 'floodw', x + e * .014, y, Z + .0455, w * .38, .010); w > .04 and m.box('lamp', x + e * .015, y - .006, Z + .045, .014, .002, .006)
def down(m, k, x, y, z, w, d):
    """灯罩底下朝下的发光面，镜头看不见"""
    m.add(k, [(x - w / 2, y - d / 2, z), (x - w / 2, y + d / 2, z), (x + w / 2, y + d / 2, z), (x + w / 2, y - d / 2, z)], [(0, 1, 2, 3)])
def spot(m, k, x, y, z, w, h):
    """朝北打的射灯：灯壳背着镜头，只看见被照亮的东西"""
    m.box('gear', x, y, z - .003, w * 1.25, .010, h + .006); m.add(k, [(x + w / 2, y + .0055, z), (x - w / 2, y + .0055, z), (x - w / 2, y + .0055, z + h), (x + w / 2, y + .0055, z + h)], [(0, 1, 2, 3)])
def statue(m):
    """中心城区边上的纪念雕塑：莱塔尼亚雕塑师的抽象作品，两片往上合抱的弯板。原文没说样子，只给剪影"""
    x, y = -.150, -.185; m.prism('plaza', poly(24, .072, 0, x, y), Z, Z + .006); m.prism('conc', poly(16, .044, 0, x, y), Z + .006, Z + .014); m.prism('conc', poly(12, .030, 0, x, y), Z + .014, Z + .034); [spot(m, 'flood', x + i * .030, y - .062, Z + .010, .018, .008) for i in (-1, 1)]
    for s in (-1, 1):
        P = [(s * (.021 - .027 * t + .022 * math.sin(t * math.pi) ** 1.3), .034 + .140 * t, .015 * (1 - .66 * t) + .003) for t in [i / 8 for i in range(9)]]
        for (a, za, wa), (b, zb, wb) in zip(P, P[1:]): v = [(x + a - wa, y - .006 * s - .006, Z + za), (x + a + wa, y - .006 * s - .006, Z + za), (x + a + wa, y - .006 * s + .008, Z + za), (x + a - wa, y - .006 * s + .008, Z + za), (x + b - wb, y - .006 * s - .006, Z + zb), (x + b + wb, y - .006 * s - .006, Z + zb), (x + b + wb, y - .006 * s + .008, Z + zb), (x + b - wb, y - .006 * s + .008, Z + zb)]; m.add('art', v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

# ---------- 新城区工地 ----------
def frame(m, q, x, y, w, d, fl, nx, ny, H=.052, skin=0):
    """只有框架的楼：柱子、楼板，顶上几根没浇完的柱头"""
    for j in range(fl + 1): m.box('conc' if j else 'concd', x, y, Z + j * H - (.007 if j else 0), w, d, .008)
    for i in range(nx):
        for k in range(ny): X, Y = x - w / 2 + .008 + (w - .016) * i / (nx - 1), y - d / 2 + .008 + (d - .016) * k / (ny - 1); m.box('conc', X, Y, Z, .012, .012, fl * H + q.choice((.030, .022, .036)))
    if skin: m.box('twr2', x, y, Z, w * .9, d * .9, skin * H)                                    # 下面几层已经砌上墙
    m.box('concd', x + w * .18, y + d * .12, Z, w * .28, d * .34, fl * H + .045)
def crane(m, x, y, h, deg, L, back=.13):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); T = lambda u, z: (x + c * u, y + s * u, Z + z); m.box('conc', x, y, Z, .050, .050, .014)
    for i in (-1, 1):
        for j in (-1, 1): m.box('crane', x + i * .0075, y + j * .0075, Z, .0065, .0065, h)
    k = int(h / .034)
    for i in range(k): m.box('crane', x, y, Z + (i + .5) * h / k, .020, .020, .006)
    m.box('gear', x + c * .016 - s * .012, y + s * .016 + c * .012, Z + h - .004, .024, .022, .026, a); m.beam('crane', T(-back, h + .014), T(L, h + .014), .017, .013); m.box('concd', x - c * back * .88, y - s * back * .88, Z + h - .012, .036, .024, .030, a)
    m.beam('crane', T(0, h + .02), T(0, h + .085), .012, .001); m.box('crane', x, y, Z + h + .02, .012, .012, .068); m.beam('crane', T(0, h + .084), T(L * .72, h + .026), .006, .006); m.beam('crane', T(0, h + .084), T(-back * .9, h + .026), .006, .006)
    u = L * .62; m.box('gear', x + c * u, y + s * u, Z + h * .55, .005, .005, h * .45 + .014); m.box('conc', x + c * u, y + s * u, Z + h * .55 - .012, .050, .014, .012, a); m.box('lamp', x + c * L, y + s * L, Z + h + .027, .013, .013, .008); m.box('lamp', x, y, Z + h + .088, .010, .010, .008)
def site(m, q):
    frame(m, q, .510, .340, .150, .120, 6, 4, 3, .052, 2); frame(m, q, .690, .290, .130, .110, 4, 4, 3, .052, 0); frame(m, q, .500, .150, .130, .100, 3, 4, 3, .050, 1); frame(m, q, .565, .500, .140, .085, 4, 4, 2, .050, 0)
    crane(m, .788, .110, .44, 157, .40); crane(m, .420, .445, .55, 24, .40)
    for x, y in ((.480, .078), (.545, .078), (.660, .205), (.735, .205), (.545, .258)): spot(m, 'flood', x, y, Z + .004, .022, .010)
    m.box('pit', .725, .120, Z, .170, .120, .0025); [m.box('conc', .725 + i * .042, .120 + j * .040, Z, .020, .020, .022) for i in (-1.5, -.5, .5, 1.5) for j in (-1, 0, 1)]          # 基坑和一片桩头
    for i in range(6): m.box(('crane', 'conc', 'c4')[i % 3], .505 + (i % 3) * .040, .030 + (i // 3) * .028, Z, .034, .018, .016 + .010 * (i % 2))
    for x, y in ((.640, .110), (.800, .200), (.440, .240)): m.box('gear', x, y, Z, .007, .007, .085); m.box('gear', x, y - .004, Z + .085, .026, .012, .012); down(m, 'flood', x, y, Z + .0845, .022, .014); m.box('lamp', x, y - .011, Z + .087, .018, .003, .008)

# ---------- 废弃街区 ----------
def box1(m, q, x, y, z, L, w, h, a, k):
    """一只货箱：箱身、压暗的箱门边框、顶上两道梁"""
    m.box(k, x, y, z, L, w, h - .003, a); c, s = math.cos(a), math.sin(a)
    for i in (-1, 1): m.box('concd', x + c * i * L * .5, y + s * i * L * .5, z, .005, w * 1.03, h - .001, a)
def yard(m, q):
    L, W, H = .088, .036, .036; KS = ('c1', 'c1', 'c2', 'c2', 'c3', 'c3', 'c4', 'c5', 'c6')
    def heap(cx, cy, a, nu, nv, top, pu=0, pv=0):
        """一堆货箱：中间高、往外矮下去，一层层看得见台阶"""
        c, s = math.cos(a), math.sin(a)
        for i in range(nu):
            for j in range(nv):
                e = math.hypot((i - (nu - 1) / 2 - pu) / (nu * .56), (j - (nv - 1) / 2 - pv) / (nv * .60)); n = max(0 if e > 1 else 1, min(top, round(top * 1.25 * (1 - e * .85) + q.uniform(-.8, .7))))
                for lv in range(n): u, v = (i - (nu - 1) / 2) * (L + .007) + q.uniform(-.010, .010) * (lv > 0), (j - (nv - 1) / 2) * (W + .005); box1(m, q, cx + c * u - s * v, cy + s * u + c * v, Z + lv * H, L, W, H, a + (q.choice((.20, -.18)) if lv and lv == n - 1 and q.random() < .22 else q.uniform(-.02, .02)), q.choice(KS))
    heap(-.500, -.315, .05, 5, 6, 4, -.3, .5); heap(-.345, -.500, 1.57 + .06, 2, 4, 2); heap(-.545, -.560, .02, 2, 1, 1)
    for u, v, z in ((-.470, -.4180, .010), (-.375, -.4110, .010)): face(m, 'shop', u, v, Z + z, .018, .016, .004)          # 有人住的两只，开着门
    for x, y, a, k in ((-.640, -.480, .42, 'c1'), (-.235, -.560, -.25, 'c3')): box1(m, q, x, y, Z, L, W, H, a, k)          # 散在边上的几只
    for x, y, w, d, h, lit in ((-.270, -.250, .080, .065, .045, 1), (-.225, -.450, .070, .060, .042, 1), (-.300, -.390, .070, .055, .040, 0)):          # 铁皮棚：单坡顶朝北斜，门口一点灯
        m.box('old', x, y, Z, w, d, h); m.add('tin', [(x - w * .58, y - d * .62, Z + h + .016), (x + w * .58, y - d * .62, Z + h + .016), (x + w * .58, y + d * .6, Z + h - .006), (x - w * .58, y + d * .6, Z + h - .006)], [(0, 1, 2, 3)])
        for i in (-1, 1): m.box('gear', x + i * w * .5, y - d * .58, Z, .007, .007, h + .012)
        lit and face(m, 'shop', x - w * .15, y - d / 2, Z + .006, .020, .028, .005)
    m.box('concd', -.300, -.150, Z, .110, .040, .050); m.box('hole', -.300, -.1705, Z, .080, .004, .038)          # 通向地下层的旧运输通道，口子封了
    for x, y in ((-.430, -.500), (-.600, -.515), (-.300, -.330)): m.box('gear', x, y, Z, .007, .007, .110); spot(m, 'flood', x, y, Z + .100, .030, .014)

def build(m):
    q = random.Random(305); chassis(m, q); street(m, q); core(m, q); midrise(m, q); statue(m); site(m, random.Random(7)); yard(m, random.Random(18)); ruins(m, q)

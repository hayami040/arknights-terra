"""盐风城：照官方图 Avg_bg_bg_ibcoastd 搭。东边一排锈龙骨从积水里立起来，弯过城顶朝西探出去，断口露钢筋；底下是塌掉的灰白平顶房；西边水里直立一座黑断崖，崖顶半座教堂。"""
from citykit import *
MAT = {
    'steel': ('#737a7c', .55, 0), 'steel2': ('#646c6f', .6, 0), 'steeld': ('#424a4d', .7, 0), 'salt': ('#7f8787', .7, 0), 'rust': ('#7d4b29', .8, 0), 'rust2': ('#976038', .8, 0), 'rustd': ('#4b3426', .85, 0), 'core': ('#15191b', .9, 0),
    'w1': ('#949693', .85, 0), 'w2': ('#a9aaa5', .8, 0), 'w3': ('#737a7d', .85, 0), 'cap': ('#a4a6a1', .8, 0), 'roof': ('#787e7e', .85, 0), 'roof2': ('#898b87', .85, 0), 'mud': ('#6c6962', .9, 0), 'roof3': ('#666c6d', .85, 0), 'foot': ('#4f5548', .9, 0), 'void': ('#1c2224', .95, 0), 'win': ('#22282b', .7, 0),
    'street': ('#454c4f', .9, 0), 'silt': ('#5f6564', .9, 0), 'rock': ('#262a2c', .85, 0), 'rock2': ('#2f3536', .85, 0), 'rock3': ('#1b1f20', .9, 0), 'pool': ('#6b8288', .05, 0), 'poold': ('#3d4d53', .05, 0), 'beach': ('#77736a', .9, 0), 'beach2': ('#8b877c', .9, 0),
    'church': ('#b1b3ae', .8, 0), 'churchd': ('#858b8a', .85, 0), 'slate': ('#4c5558', .7, 0), 'glow': ('#ffc98a', .7, 1.3)}

# ---- 造型函数 ----
class Fr:
    """一栋房子自己的坐标：中心、转角"""
    def __init__(s, m, x, y, a=0, z=0): s.m, s.x, s.y, s.c, s.s, s.a, s.z = m, x, y, math.cos(a), math.sin(a), a, z
    def p(s, x, y): return (s.x + s.c * x - s.s * y, s.y + s.s * x + s.c * y)
    def bx(s, k, x0, x1, y0, y1, z0, z1): s.m.prism(k, [s.p(x0, y0), s.p(x1, y0), s.p(x1, y1), s.p(x0, y1)], s.z + z0, s.z + z1)
    def slab(s, k, P, t):
        """斜着的板：P 是上表面四个角 (x,y,z)，逆时针"""
        q = [(*s.p(x, y), s.z + z) for x, y, z in P]; hexa(s.m, k, [(x, y, z - t) for x, y, z in q], q)
    def steps(s, k, p, q, t, hs, z0=-.05):
        """一道断墙：从 p 到 q，墙头按 hs 一截截高低不同"""
        hs = list(hs) + [hs[-1] * .8]; n = len(hs) - 1; dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * t / 2, dx / L * t / 2
        for i in range(n):
            a, b = i / n, (i + 1) / n; A, B = (p[0] + dx * a, p[1] + dy * a), (p[0] + dx * b, p[1] + dy * b); h0, h1 = hs[i], hs[i] * .35 + hs[i + 1] * .65; v = [s.p(A[0] - nx, A[1] - ny), s.p(B[0] - nx, B[1] - ny), s.p(B[0] + nx, B[1] + ny), s.p(A[0] + nx, A[1] + ny)]; hexa(s.m, k, [(*c, s.z + z0) for c in v], [(*c, s.z + h) for c, h in zip(v, (h0, h1, h1, h0))])
def hexa(m, k, P, Q):
    """两个四边形之间的块：P 底（或前），Q 顶（或后），同向排列"""
    m.add(k, list(P) + list(Q), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def bar(m, k, p, q, w, h=None):
    """任意方向的方杆，两头是中心点"""
    h = h or w; d = [q[i] - p[i] for i in range(3)]; L = math.sqrt(sum(a * a for a in d)) or 1; d = [a / L for a in d]
    u = (-d[1], d[0], 0) if abs(d[2]) < .95 else (1, 0, 0); lu = math.sqrt(sum(a * a for a in u)) or 1; u = [a / lu for a in u]; v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    f = lambda c: [tuple(c[i] + u[i] * a * w / 2 + v[i] * b * h / 2 for i in range(3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hexa(m, k, f(p), f(q))
def ey(m, k, p, y0, y1):
    """(x,z) 轮廓沿南北方向拉厚"""
    n = len(p); m.add(k, [(x, y0, z) for x, z in p] + [(x, y1, z) for x, z in p], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
def ex(m, k, p, x0, x1):
    """(y,z) 轮廓沿东西方向拉厚"""
    n = len(p); m.add(k, [(x0, y, z) for y, z in p] + [(x1, y, z) for y, z in p], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
def noise1(seed, n=64):
    r = random.Random(seed); v = [r.random() for _ in range(n)]
    def f(x): i = math.floor(x); t = x - i; t = t * t * (3 - 2 * t); return v[i % n] * (1 - t) + v[(i + 1) % n] * t
    return f
def rag(pts, r, amp, sub=3):
    """给多边形的边加碎折"""
    o = []; n = len(pts)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        for j in range(sub): t = j / sub; o.append((x0 + (x1 - x0) * t + r.uniform(-amp, amp), y0 + (y1 - y0) * t + r.uniform(-amp, amp)))
    return o

# ---- 地 ----
LAND = [(-.71, -.50), (-.63, -.62), (-.58, -.78), (-.40, -.74), (-.26, -.87), (-.02, -.79), (.14, -.90), (.34, -.80), (.48, -.88), (.70, -.90), (.84, -.84), (.90, -.70), (.87, -.52), (.92, -.36), (.89, -.20), (.94, -.04), (.90, .12), (.93, .28), (.88, .42), (.93, .58), (.89, .74), (.80, .82), (.62, .80), (.36, .86), (.08, .79), (-.20, .85), (-.46, .76), (-.64, .66), (-.73, .44), (-.70, .20), (-.76, -.05), (-.72, -.30)]
POOLS = [[(.46, -.70), (.54, -.79), (.70, -.86), (.82, -.80), (.87, -.66), (.84, -.44), (.70, -.40), (.57, -.45), (.43, -.55)], [(.55, -.36), (.72, -.345), (.88, -.35), (.86, -.18), (.90, -.04), (.86, .085), (.72, .10), (.58, .03), (.46, -.12)], [(.56, .15), (.74, .16), (.87, .15), (.89, .28), (.84, .46), (.70, .49), (.54, .38)], [(.50, .56), (.70, .55), (.88, .56), (.85, .75), (.62, .77), (.44, .68)]]
CRAG = (-.86, .28)
def ground(m, r):
    top = rag(LAND, r, .018, 3); n = len(top); wide = noise1(77); out = []
    for i, (x, y) in enumerate(top): e = .015 + .085 * wide(i * .37) ** 1.4 + r.uniform(0, .012); e = min(e, .020) if x < -.55 else min(e, .055) if x > .7 else e; l = math.hypot(x, y); out.append((x + e * x / l, y + e * y / l))      # 街外面一圈泥滩，宽窄不一；西边是礁石，只留一条
    low = [(x * 1.03 + r.uniform(-.015, .015), y * 1.04 + r.uniform(-.015, .015), -.31) for x, y in out]
    m.add('beach', [(x, y, .004) for x, y in out], [tuple(range(n))]); m.add('street', [(x, y, .010) for x, y in top], [tuple(range(n))])
    for i in range(n): j = (i + 1) % n; m.add('rock' if out[i][0] < -.45 or r.random() < .25 else 'beach', [(*out[i], .004), low[i], low[j], (*out[j], .004)], [(0, 1, 2, 3)])
    for _ in range(60):                                                     # 街和泥滩交界处深一块浅一块，免得像一圈描边
        i = r.randrange(n); x, y = top[i]; f = r.uniform(.93, 1.03); a = r.uniform(-.25, .1); w, d = r.uniform(.03, .10), r.uniform(.012, .030); m.prism(r.choice(('beach2', 'silt', 'beach', 'street')), [(x * f + math.cos(q) * w * r.uniform(.6, 1) / 2, y * f + math.sin(q) * d * r.uniform(.6, 1) / 2 + math.cos(q) * w * a / 2) for q in (0, .9, 1.9, 2.8, 3.7, 4.6, 5.5)], 0, .0115 + r.random() * .003)
    for P in POOLS:
        Q = rag(P, r, .014, 3); cx, cy = sum(p[0] for p in Q) / len(Q), sum(p[1] for p in Q) / len(Q); m.prism('pool', Q, -.05, .016)
        for _ in range(6):                                                  # 水里露出来的几条泥滩、断板
            a = r.uniform(0, 6.28); f = r.uniform(.3, .8); p = r.choice(Q); x, y = cx + (p[0] - cx) * f, cy + (p[1] - cy) * f; m.box(r.choice(('silt', 'w3', 'roof')), x, y, 0, r.uniform(.03, .08), r.uniform(.010, .018), .026, r.uniform(-.15, .1))
        for y0, xr, *_ in RIBS:                                             # 墩子的倒影：往观众这边拖的一条深色，边是碎的
            y = y0 - .050; L = []; R = []
            for i in range(9): w = .048 * (1 - i * .055); o = .008 * math.sin(i * 1.9 + y0 * 9); q = y - i * .020; L.append((xr + o - w - r.uniform(0, .010), q)); R.append((xr + o + w + r.uniform(0, .010), q))
            for i in range(8):
                p = [L[i + 1], R[i + 1], R[i], L[i]]
                if all(inside(c, Q) for c in p) and (i < 5 or i % 2): m.prism('poold', p, .010, .0172)

# ---- 龙骨 ----
#        y     根x   顶高  断头x
RIBS = [(-.690, .775, .690, .04), (-.515, .800, .780, -.28), (-.340, .780, .805, -.37), (-.165, .812, .850, -.47), (.010, .784, .815, -.40), (.185, .815, .855, -.45), (.360, .772, .790, -.25), (.535, .806, .700, .18), (.710, .765, .775, -.19)]
def line(xr, zc, xt):
    """中线：先直着上去，再走一段椭圆弯过来，过了顶往下垂一点。返回等距的点"""
    z1 = .15; th = math.radians(112 if xt < -.1 else 84); a = (xr - xt) / (1 - math.cos(th)); a = max(a, .80) if xt > -.1 else a; b = zc - z1; P = [(xr, -.05), (xr, 0), (xr, .05), (xr, .10)]; k = 0
    while k <= 80:
        t = th * k / 80; x = xr - a * (1 - math.cos(t)); P.append((x, z1 + b * math.sin(t))); k += 1
        if x < xt: break
    D = [0]
    for p, q in zip(P, P[1:]): D.append(D[-1] + math.dist(p, q))
    n = round(D[-1] / .024); out = []; j = 0
    for i in range(n + 1):
        d = D[-1] * i / n
        while j < len(D) - 2 and D[j + 1] < d: j += 1
        f = (d - D[j]) / (D[j + 1] - D[j]); out.append((P[j][0] + (P[j + 1][0] - P[j][0]) * f, P[j][1] + (P[j + 1][1] - P[j][1]) * f))
    return out
def rib(m, i, r):
    y0, xr, zc, xt = RIBS[i]; P = line(xr, zc, xt); n = len(P) - 1; N = [noise1(i * 11 + q) for q in range(8)]; dr = r.uniform(-.03, .03); fr = []      # fr：每一站的中点、法向、高、宽
    for j, (x, z) in enumerate(P):
        a, b = P[max(0, j - 1)], P[min(n, j + 1)]; tx, tz = b[0] - a[0], b[1] - a[1]; l = math.hypot(tx, tz); tx, tz = tx / l, tz / l; s = j / n; h = .100 * (1 - s) + .054 * s; w = .062 * (1 - s) + .044 * s; fr.append((x, y0 + dr * s * s, z, tz, -tx, h, w))      # 法向 (tz,-tx)：朝上朝东的一面
    def pt(j, u, v): x, y, z, nx, nz, h, w = fr[j]; return (x + nx * u * h / 2, y + v * w / 2, z + nz * u * h / 2)      # u -1 里 1 外，v -1 南 1 北
    def tone(lane, s, more=0.):
        """钢还是锈：每一道（lane）各有自己的一条起伏，锈多在根部和下缘，不成横条"""
        v = .62 * N[lane](s * 7 + lane * 3.7) + .38 * N[(lane + 3) % 8](s * 23) + r.uniform(-.03, .03) + more + .20 * max(0, 1 - s / .38)
        if v > .66: return 'rust2' if v > .78 and r.random() < .5 else 'rust'
        if v > .60: return 'rustd'
        return 'steel2' if v > .42 or r.random() < .10 else 'steel' if v > .24 else 'salt'
    def piece(k, j, u0, u1, v0, v1, a=0., b=1.):
        A = [pt(j, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; B = [pt(j + 1, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; mix = lambda t: [tuple(p[c] + (q[c] - p[c]) * t for c in range(3)) for p, q in zip(A, B)]; hexa(m, k, mix(a), mix(b))
    for j in range(n):
        s = j / n; gone = s > .965
        if not gone: piece('core', j, -.84, .84, -.62, .62)
        for q, (a, b) in enumerate(((-1, -.36), (-.36, .36), (.36, 1))):       # 顶板分三道，锈只占其中一两道
            if not gone or r.random() < .5: k = tone(q, s, -.04); piece({'salt': 'steel', 'steel': 'steel2' if q else 'steel'}.get(k, k), j, .82, 1.0, a, b)
        if not gone: piece(tone(3, s, .1), j, -1.0, -.82, -1, 1)
        for v0, v1, o in ((-1, -.70, 0), (.70, 1, 5)):
            piece(tone((4 + o) % 8, s), j, .46, .82, v0, v1); piece(tone((5 + o) % 8, s, .10), j, -.82, -.46, v0, v1)
            hole = N[(6 + o) % 8](s * 11) + r.uniform(-.10, .10) + s * .14 > .60 and s > .14
            if hole: piece(tone((4 + o) % 8, s), j, -.46, .46, v0, v1, 0, .36)      # 只剩竖肋，后面是黑洞
            else: piece(tone((7 + o) % 8, s, .02), j, -.46, .02, v0, v1); piece(tone((4 + o) % 8, s, .02), j, .02, .46, v0, v1)
    # 断口：角筋伸出去长短不一，夹几道横筋
    j = n; T = [P[n][0] - P[n - 1][0], P[n][1] - P[n - 1][1]]; l = math.hypot(*T); T = [T[0] / l, T[1] / l]; E = []
    for u in (.9, 0, -.9):
        for v in (-.85, .85):
            p = pt(j, u, v); d = r.uniform(.02, .085); g = (p[0] + T[0] * d + r.uniform(-.008, .008), p[1] + r.uniform(-.008, .008), p[2] + T[1] * d + r.uniform(-.02, .012)); bar(m, r.choice(('rustd', 'steeld', 'steeld', 'rust')), p, g, .0115); E.append((p, g))
    for a, b, t in ((0, 2, .45), (2, 4, .35), (1, 3, .5)): pa, pb = [tuple(E[k][0][c] + (E[k][1][c] - E[k][0][c]) * t for c in range(3)) for k in (a, b)]; bar(m, 'steeld', pa, pb, .010)
    # 根部像喇叭口：背后挑出去一只尖角，贴着墩子收下来
    q = [(xr + .046, .03), (xr + .054, .09), (xr + .082, .150), (min(.955, xr + .165), .212), (min(.956, xr + .166), .220), (xr + .096, .210), (xr + .052, .258), (xr + .018, .345)]
    for (a, b, c, d), k in ((((0, 1), (1, 2), (2, 7), (7, 0)), 'steel2'), (((2, 3), (3, 4), (4, 5), (5, 2)), 'steel'), (((2, 5), (5, 6), (6, 7), (7, 2)), 'rust' if i % 3 == 1 else 'steel2')): ey(m, k, [q[t[0]] for t in (a, b, c, d)], y0 - .024, y0 + .024)
    for x, k, h in ((-.034, 'rust', .15), (-.012, 'steel2', .17), (.012, 'rustd', .14), (.034, 'steel', .16)): m.box(k, xr + x, y0 - .034, .02, .016, .012, h * r.uniform(.6, 1))      # 墩子南面一道道往下淌的锈
    m.box('steeld', xr, y0, -.1, .135, .098, .134); m.box('silt', xr, y0, .034, .122, .086, .008)
    return P, fr

# ---- 立柱 ----
POSTS = [(0, .24), (1, -.10), (2, .30), (3, -.26), (5, .02), (6, .36)]      # 撑在第几根龙骨下，x
def post(m, r, x, y, z1):
    """钢架柱：两根亮的边梁夹着暗的空当，隔一段一道横撑，下半截锈得重；根上四根斜撑"""
    w = .028; n = 9; m.box('core', x, y, 0, w * .5, w * .5, z1)
    for i in range(n):
        a, b = z1 * i / n, z1 * (i + 1) / n
        for sx in (-1, 1):
            k = r.choice(('rust', 'rustd')) if r.random() < .75 - i * .11 else r.choice(('steel', 'steel2'))
            for sy in (-1, 1): m.box(k, x + sx * w * .34, y + sy * w * .34, a, w * .34, w * .34, b - a)
        m.box('steel2', x, y, a, w * 1.06, w * 1.06, .010)
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)): bar(m, r.choice(('rust', 'rustd')), (x + s * .062, y + t * .050, .0), (x, y, .135), .0125)
    m.box('steeld', x, y, 0, .055, .055, .022); m.box('steel2', x, y, z1 - .02, .046, .046, .022)

# ---- 房子 ----
WALLS = ('w1', 'w1', 'w2', 'w3', 'w3', 'w1')
def wins(f, r, x0, x1, y, h, big=False):
    """南墙上的黑窗洞、门"""
    w = x1 - x0; n = int(w / .036)
    for i in range(n):
        if r.random() < .52: continue
        x = x0 + w * (i + .5) / n + r.uniform(-.004, .004); hh = r.choice((.016, .018, .022)); z = max(.018, h * r.uniform(.42, .60)); z + hh < h - .006 and f.bx('win', x - .0065, x + .0065, y - .0022, y + .004, z, z + hh)
    if w > .05 and r.random() < .7: x = r.uniform(x0 + .015, x1 - .015); f.bx('win', x - .008, x + .008, y - .0022, y + .004, 0, min(.036, h * .55))
def rim(f, r, x0, x1, y0, y1, h, t, p, k='cap', bite=0):
    """女儿墙一圈；bite 是缺掉一截的机会"""
    for a in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t)):
        if r.random() < bite:
            u = r.uniform(.25, .6)
            if a[1] - a[0] > a[3] - a[2]: f.bx(k, a[0], a[0] + (a[1] - a[0]) * u, a[2], a[3], h, h + p); f.bx(k, a[0] + (a[1] - a[0]) * (u + .2), a[1], a[2], a[3], h, h + p * .5)
            else: f.bx(k, a[0], a[1], a[2], a[2] + (a[3] - a[2]) * u, h, h + p)
        else: f.bx(k, *a, h, h + p)
def block(f, r, x0, x1, y0, y1, h, k, t=.012, p=.013, bite=.16, win=True, rf=None):
    """平顶方块房；大的顶上一圈女儿墙，小的多半只是一块平顶"""
    if win and x1 - x0 > .07 and h > .05:
        for _ in range(r.randint(1, 3)): x = r.uniform(x0 + .01, x1 - .02); f.bx('w3' if k != 'w3' else 'roof3', x, x + r.uniform(.010, .018), y0 - .0012, y0 + .004, h * r.uniform(.1, .5), h - .002)
    if max(x1 - x0, y1 - y0) < .078 and r.random() < .72:
        f.bx(k, x0, x1, y0, y1, -.06, h); f.bx('foot', x0 - .002, x1 + .002, y0 - .002, y1 + .002, -.02, .011); f.bx(r.choice(('cap', 'roof2', 'w1', 'roof2', 'roof', 'roof3', 'mud')), x0 - .002, x1 + .002, y0 - .002, y1 + .002, h, h + .006); win and wins(f, r, x0, x1, y0, h); return
    f.bx(k, x0, x1, y0, y1, -.06, h); f.bx('foot', x0 - .002, x1 + .002, y0 - .002, y1 + .002, -.02, .010 + r.random() * .006); f.bx(rf or r.choice(('roof', 'roof', 'roof2', 'roof3')), x0 + t * .5, x1 - t * .5, y0 + t * .5, y1 - t * .5, h - .01, h + .0015); rim(f, r, x0, x1, y0, y1, h, t, p, 'cap' if k != 'w3' else 'w2', bite); win and wins(f, r, x0, x1, y0, h)
    a, b = x1 - x0 - 2 * t, y1 - y0 - 2 * t
    if min(a, b) > .035 and r.random() < .30:                               # 屋顶塌出一个洞
        cx, cy = r.uniform(x0 + t + a * .3, x1 - t - a * .3), r.uniform(y0 + t + b * .3, y1 - t - b * .3); n = 7; f.m.prism('void', [f.p(cx + a * r.uniform(.14, .30) * math.cos(q * 6.283 / n), cy + b * r.uniform(.16, .30) * math.sin(q * 6.283 / n)) for q in range(n)], f.z + h - .01, f.z + h + .003)
def stair(f, r, x0, y, h, w=.018, k='w2'):
    """贴着南墙往上的外楼梯"""
    n = max(3, round(h / .014))
    for i in range(n): f.bx(k, x0 + i * .011, x0 + (i + 1) * .011, y - w, y, -.03, h * (i + 1) / n)
def rubble(f, r, x0, x1, y0, y1, n):
    for _ in range(n): x, y, s = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(.013, .024); f.bx(r.choice(('w1', 'w3', 'w2')), x - s / 2, x + s / 2, y - s * .4, y + s * .4, 0, s * r.uniform(.5, .9))
def whole(f, r, w, d, h, k):
    x, y = w / 2, d / 2; t = .013 if min(w, d) > .08 else .010; block(f, r, -x, x, -y, y, h, k, t)
    if min(w, d) > .075 and r.random() < .55: a, b = w * r.uniform(.34, .5), d * r.uniform(.4, .6); sx = r.choice((-1, 1)); block(f, r, *((-x, -x + a) if sx < 0 else (x - a, x)), y - b, y, h + r.uniform(.028, .045), r.choice(WALLS), .010, .010, 0, True)
    elif min(w, d) > .05 and r.random() < .4: a = min(w, d) * .3; u = r.uniform(-.2, .2) * w; f.bx(r.choice(WALLS), u - a / 2, u + a / 2, .1 * d, .1 * d + a, h, h + .022)
    if w > .09 and r.random() < .35: stair(f, r, r.uniform(-x, 0), -y, min(h, .08))
def cornered(f, r, w, d, h, k):
    """缺了一角：缺口里是黑的，外墙剩矮矮一截，塌下来的屋顶斜靠着"""
    x, y, t = w / 2, d / 2, .012; sx = r.choice((-1, 1, 1)); u, v = w * r.uniform(.36, .52), d * r.uniform(.42, .6); X = lambda a: a * sx; B = lambda a, b: (min(X(a), X(b)), max(X(a), X(b)))
    block(f, r, *B(-x, x - u), -y, y, h, k, t, .013, .1); block(f, r, *B(x - u, x), -y + v, y, h * r.uniform(.82, 1), k, t, .013, .2, False); f.bx('void', *B(x - u, x), -y, -y + v, -.05, .012)
    f.steps('w1', (X(x - t / 2), -y + v), (X(x - t / 2), -y), t, [h * q for q in (.85, .6, .42, .25)]); f.steps(k, (X(x), -y + t / 2), (X(x - u), -y + t / 2), t, [h * q for q in (.28, .22, .40, .70)])
    a, b = x - u, x - t * 1.5; z = h * .92; q = [(X(a), -y + v * .15, z), (X(b), -y + v * .15, .022), (X(b), -y + v * .85, .030), (X(a), -y + v * .85, z)]; f.slab(r.choice(('roof2', 'w3', 'w1')), q if sx > 0 else q[::-1], .010); rubble(f, r, *B(x - u * .6, x + .01), -y - .02, -y + v * .3, 3)
def shell(f, r, w, d, h, k):
    """塌了半边：一半还是整的，另一半只剩墙，墙头一级级矮下去"""
    x, y, t = w / 2, d / 2, .013; sx = r.choice((-1, 1)); c = x - w * r.uniform(.5, .62); X = lambda a: a * sx; B = lambda a, b: (min(X(a), X(b)), max(X(a), X(b)))
    if c > -x + .03: block(f, r, *B(-x, c), -y, y, h, k, .012, .013, .2)
    f.bx('void', *B(c, x), -y, y, -.05, .010); g = lambda n, a, b: [h * (a + (b - a) * i / (n - 1) + r.uniform(-.09, .09)) for i in range(n)]
    f.steps(k, (X(c), y - t / 2), (X(x), y - t / 2), t, g(4, 1.0, .75)); f.steps('w2', (X(x - t / 2), y), (X(x - t / 2), -y), t, g(4, .75, .35)); f.steps(k, (X(c), -y + t / 2), (X(x), -y + t / 2), t, g(5, .62, .22))
    if r.random() < .75: a, b = c, c + (x - c) * r.uniform(.6, .85); q = [(X(a), -y * .5, h * .9), (X(b), -y * .55, .02), (X(b), y * .5, .03), (X(a), y * .6, h * .95)]; f.slab(r.choice(('roof', 'roof2')), q if sx > 0 else q[::-1], .010)
    else: f.bx(k, *B((c + x) / 2 - .006, (c + x) / 2 + .006), -y * .8, y * .9, 0, h * .55); rubble(f, r, *B(c + .02, x - .02), -y * .6, y * .6, 4)
def court(f, r, w, d, h, k):
    """院子：厚墙头围一圈，里面靠北靠一边盖房，院里地是暗的"""
    x, y, t = w / 2, d / 2, .017; f.bx('street', -x, x, -y, y, -.05, .014); hw = h * .55; sx = r.choice((-1, 1)); X = lambda a: a * sx; B = lambda a, b: (min(X(a), X(b)), max(X(a), X(b))); yb = y - d * r.uniform(.38, .5); xb = x - w * r.uniform(.30, .40)
    f.steps(k, (-x, -y + t / 2), (x, -y + t / 2), t, [hw * q for q in r.choice(((1, 1, 1, .5, .7), (1, 1, .3, .8, 1), (.6, 1, 1, 1, 1), (1, .9, 1, 1, .4)))]); f.steps('w2', (X(-x + t / 2), -y), (X(-x + t / 2), y), t, [hw, hw, hw * 1.05, h]); f.bx('foot', -x - .002, x + .002, -y - .002, -y, -.02, .012); wins(f, r, -x * .8, x * .8, -y, hw)
    block(f, r, *B(-x, xb), yb, y, h, r.choice(WALLS), .014, .014, .1); block(f, r, *B(xb, x), -y + d * r.choice((0, 0, .25)), y, h * r.uniform(.75, 1.15), k, .014, .014, .15)
    if r.random() < .5: stair(f, r, min(X(-x * .6), X(0)), yb, h * .9)
    if r.random() < .4: f.bx('w2', -.014, .014, -y * .45, -y * .45 + .024, 0, .024)
def heap(f, r, w, d, h, k):
    """整个塌掉的一户：几块大楼板互相搭着，上面翻着一块方房，墙只剩两截"""
    x, y = w / 2, d / 2; f.bx('void', -x, x, -y, y, -.05, .008); f.steps(k, (-x, y - .007), (x, y - .007), .014, [h * q for q in (.5, .9, 1.0, .6, .3)]); f.steps('w3', (-x + .007, y), (-x + .007, -y), .014, [h * q for q in (.6, .45, .2)]); f.steps(k, (x * .1, -y + .007), (x, -y + .007), .014, [h * q for q in (.12, .3, .42)])
    for cx, cy, a, b, z0, z1, q in ((-.18, .05, .52, .62, .015, h * .85, 'roof2'), (.22, -.10, .50, .55, h * .75, .018, 'w1'), (.02, -.28, .46, .34, .02, h * .45, 'w2')):
        a, b = w * a / 2, d * b / 2; u, v = w * cx, d * cy; j = lambda: r.uniform(-.008, .008); f.slab(q, [(u - a + j(), v - b + j(), z0 + j() * .5), (u + a + j(), v - b + j(), z1 + j()), (u + a + j(), v + b + j(), z1 + j()), (u - a + j(), v + b + j(), z0 + j() * .5)], .012)
    X, Y = f.p(w * .05, d * .02); tumble(f.m, r, X, Y, min(w * .36, .09), min(d * .5, .075), .045, f.a + r.uniform(.15, .5), r.choice((-.26, .30)), r.choice(('w2', 'w1')), h * .42); rubble(f, r, -x * .8, x * .8, -y, y, 6)
def stub(f, r, w, d, h, k):
    """只剩墙根的小房：黑的地、三面断墙、一块塌下来的板"""
    x, y, t = w / 2, d / 2, .011; f.bx('void', -x, x, -y, y, -.05, .008); g = lambda *a: [h * q * r.uniform(.8, 1.2) for q in a]
    f.steps(k, (-x, y - t / 2), (x, y - t / 2), t, g(.9, 1, .7)); sx = r.choice((-1, 1)); f.steps(r.choice(WALLS), (sx * (x - t / 2), y), (sx * (x - t / 2), -y), t, g(.9, .6, .3)); f.steps(k, (-x, -y + t / 2), (x, -y + t / 2), t, g(.25, .4, .2))
    if r.random() < .7: f.slab(r.choice(('roof2', 'w1', 'roof')), [(-x * .7, -y * .6, .02), (x * .4, -y * .7, h * .7), (x * .5, y * .7, h * .8), (-x * .6, y * .7, .025)], .010)
def vault(f, r, w, d, h, k):
    """筒拱顶的房：官方图里圆山墙头那种"""
    x, y = w / 2, d / 2; f.bx(k, -x, x, -y, y, -.06, h); f.bx('foot', -x - .002, x + .002, -y - .002, y, -.02, .012); n = 7; A = [(x * math.cos(math.pi * i / n), h + x * .62 * math.sin(math.pi * i / n)) for i in range(n + 1)]; ring = lambda yy, g: [(*f.p(a * g, yy), h + (z - h) * g) for a, z in A]
    P, Q = ring(-y, 1), ring(y, 1); N = n + 1; f.m.add('w2', P + Q, [(i, i + N, i + N + 1, i + 1) for i in range(n)]); f.m.add(k, P, [tuple(range(N))]); f.m.add(k, Q, [tuple(range(N))[::-1]]); f.bx('win', -.008, .008, -y - .0022, -y + .003, h * .75, h * .75 + .026); f.bx('win', -.009, .009, -y - .0022, -y + .003, 0, .034)

def tumble(m, r, x, y, w, d, h, a, tilt, k, z=0.):
    """整块翻倒的方房：官方图正前方那一块，斜插在废墟里"""
    f = Fr(m, x, y, a, z); c, s = math.cos(tilt), math.sin(tilt); T = lambda X, Y, Z: (*f.p(X * c - Z * s, Y), f.z + X * s + Z * c + w * .5 * abs(s) + .004); q = lambda z, g: [T(X * w / 2 * g, Y * d / 2 * g, z) for X, Y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hexa(m, k, q(0, 1), q(h, 1)); hexa(m, 'cap', q(h, 1), q(h + .010, 1)); hexa(m, 'roof', q(h + .006, .78), q(h + .012, .78))
HUTS = [(.432, -.405)]
TURN = -.21                                                               # 街巷整个顺时针偏一点：东墙能露出来吃到光，城边也不会齐成一条线
def warp(u, v):
    x = u + .045 * math.sin(v * 2.3 + .6); y = v + .060 * math.sin(u * 2.0 - .5); c, s = math.cos(TURN), math.sin(TURN); return c * x - s * y, s * x + c * y
def warp_a(u, v): return math.atan(.12 * math.cos(u * 2.0 - .5)) + TURN
def border(x, y):
    """离城边多远"""
    d = 9
    for (x0, y0), (x1, y1) in zip(LAND, LAND[1:] + LAND[:1]): t = max(0, min(1, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2))); d = min(d, math.hypot(x - x0 - (x1 - x0) * t, y - y0 - (y1 - y0) * t))
    return d if inside((x, y), LAND) else -d
def split(r, x0, x1, y0, y1, out, lv=0):
    """一刀刀切出街巷：先切大路，再切小巷，再切成一户户。南边近处的地块大，往北越来越小；城边上也切小"""
    w, d = x1 - x0, y1 - y0; yc = (y0 + y1) / 2; q = min(1, max(0, (yc + .72) / 1.15)); t = .250 * (1 - q) ** 1.5 + .070; b = border(*warp((x0 + x1) / 2, yc)); t *= .62 + .38 * min(1, max(0, b / .16)); lim = t * r.uniform(.85, 1.45)
    if max(w, d * 1.35) < lim: out.append((x0, x1, y0, y1)); return
    g = (.046, .038, .032, .024, .016)[lv] if lv < 5 else r.choice((.006, .010, .012)); c = r.uniform(.36, .64)
    if w > d * r.uniform(1.25, 2.0): x = x0 + w * c; split(r, x0, x - g / 2, y0, y1, out, lv + 1); split(r, x + g / 2, x1, y0, y1, out, lv + 1)
    else: y = y0 + d * c; split(r, x0, x1, y0, y - g / 2, out, lv + 1); split(r, x0, x1, y + g / 2, y1, out, lv + 1)
def town(m, r):
    lots = []; split(r, -.96, .90, -1.02, 1.02, lots); cnt = 0; pools = [[(sum(p[0] for p in P) / len(P) + (x - sum(p[0] for p in P) / len(P)) * 1.10, sum(p[1] for p in P) / len(P) + (y - sum(p[1] for p in P) / len(P)) * 1.10) for x, y in P] for P in POOLS]; feet = [(x, RIBS[i][0]) for i, x in POSTS]; done = []
    huts = []
    for x, y in HUTS: f = Fr(m, x, y, TURN, .010); whole(f, random.Random(2), .075, .055, .060, 'w1'); huts.append((f, .075, .055, .060)); done.append((x, y, .10, .09, TURN, .06))      # 水边还有人住的一间
    for u0, u1, v0, v1 in lots:
        u, v = (u0 + u1) / 2, (v0 + v1) / 2; x, y = warp(u, v); a = warp_a(u, v); w, d = u1 - u0, v1 - v0; f = Fr(m, x, y, a, .012); cs = [f.p(i * w / 2, j * d / 2) for i in (-1, 1) for j in (-1, 1)]; b = border(x, y)
        if min(w, d) < .024 or min(border(*c) for c in cs) < -.012 or any(inside(q, P) for P in pools for q in cs + [(x, y)]) or math.hypot(x - CRAG[0], y - CRAG[1]) < .20 or (x < -.46 and .04 < y < .54 and r.random() < .8): continue
        if any(abs(x - px) < w / 2 + .03 and abs(y - py) < d / 2 + .02 for px, py in feet) and max(w, d) < .11: continue
        if any(abs(x - p) < w / 2 + .045 and abs(y - q) < d / 2 + .045 for p, q in HUTS): continue
        k = r.choice(WALLS); s = min(w, d); big = max(w, d); h = min(.13, .030 + s * r.uniform(.34, .66)); q = r.random(); near = y < -.15
        if q > .90 + .4 * min(b, .25) and not (big > .16): rubble(f, r, -w / 3, w / 3, -d / 3, d / 3, 4); near and tumble(m, r, x, y, w * .5, d * .55, .035, a + .3, r.choice((-.3, .35)), r.choice(WALLS)); continue
        cnt += 1; q = r.random(); done.append((x, y, w, d, a, h))
        if near and big > .12 and s > .075 and r.random() < .27: heap(f, r, w, d, h, k)
        elif big < .13 and r.random() < .20: stub(f, r, w, d, h, k)
        elif big > .150 and s > .080 and q < .64: court(f, r, w, d, h, k)
        elif s > .050 and q < (.66 if near else .48): cornered(f, r, w, d, h, k)
        elif s > .050 and (q < (.90 if near else .66) or big > .15): shell(f, r, w, d, h, k)
        elif .045 < s and w < .13 and q > .955: vault(f, r, w * .8, d, h * .8, 'w1')
        else: whole(f, r, w, d, h, k)
    c, s = math.cos(TURN), math.sin(TURN)                                   # 大块切剩下的空地：顺着同样的街向补小房、断墙
    for i in range(-22, 23):
        for j in range(-22, 23):
            u, v = i * .046 + (j % 2) * .020 + r.uniform(-.008, .008), j * .044 + r.uniform(-.005, .005); x, y = c * u - s * v, s * u + c * v; w, d = r.uniform(.040, .075), r.uniform(.036, .055); b = border(x, y)
            if b < .030 + r.random() * .03 or r.random() < .16 or any(inside((x + p, y + q), P) for P in pools for p, q in ((-.04, 0), (.04, 0), (0, .03), (0, -.03))) or math.hypot(x - CRAG[0], y - CRAG[1]) < .19 or (x < -.46 and .04 < y < .54): continue
            if any(abs(x - q[0]) < (w + q[2]) / 2 + .004 and abs(y - q[1]) < (d + q[3]) / 2 + .004 + abs(x - q[0]) * .2 for q in done) or any(abs(x - px) < .06 and abs(y - py) < .05 for px, py in feet): continue
            f = Fr(m, x, y, TURN + r.uniform(-.05, .05), .010); h = r.uniform(.035, .070); q = r.random(); done.append((x, y, w, d, TURN, h)); cnt += 1; k = r.choice(WALLS)
            stub(f, r, w, d, h, k) if q < .42 else rubble(f, r, -w / 2, w / 2, -d / 2, d / 2, 4) if q < .54 else block(f, r, -w / 2, w / 2, -d / 2, d / 2, h, k, .010, .010)
    for f, w, d, h in huts: f.bx('glow', w * .02, w * .02 + .015, -d / 2 - .006, -d / 2 + .002, h * .40, h * .40 + .019)      # 全城只有这一点灯：在第一根龙骨底下
    return cnt

# ---- 断崖和半座教堂 ----
def crag(m, r):
    cx, cy = CRAG; n = 15; Z = (-.32, -.12, .02, .13, .24, .33, .385, .400); R = (.158, .150, .143, .134, .126, .118, .106, .092); A = [i * 2 * math.pi / n + r.uniform(-.10, .10) for i in range(n)]; F = [1 + (.13 if i % 2 else -.10) + r.uniform(-.06, .06) for i in range(n)]; top = [r.uniform(-.012, .012) for _ in range(n)]; V = []
    for z, q in zip(Z, R):
        for i in range(n): east = max(0, math.cos(A[i])) * (.40 - max(0, z)) * .16; rr = q * F[i] * r.uniform(.955, 1.045) + east; V.append((cx + rr * math.cos(A[i]) * .92, cy + rr * math.sin(A[i]) * .98, z + (top[i] if z > .3 else 0)))
    for lv in range(len(Z) - 1):
        for i in range(n): j = (i + 1) % n; m.add(r.choice(('rock', 'rock', 'rock3', 'rock2')) if lv < 5 else 'rock2', [V[lv * n + i], V[lv * n + j], V[lv * n + n + j], V[lv * n + n + i]], [(0, 1, 2, 3)])
    m.add('rock2', V[-n:], [tuple(range(n))])
    for a, d, w, h in ((-1.9, .135, .055, .27), (-1.2, .140, .060, .20), (-2.7, .125, .050, .33), (-.55, .150, .070, .24), (.1, .165, .080, .17), (.7, .15, .07, .22), (-.2, .205, .070, .09), (-1.5, .185, .050, .06), (-2.3, .18, .045, .03), (-.9, .20, .05, .045)):   # 贴着崖身的柱状岩块和崖脚的石头
        m.prism(r.choice(('rock', 'rock2', 'rock')), poly(5, w * .62, r.uniform(0, 1.2), cx + d * math.cos(a) * .92, cy + d * math.sin(a)), -.32, h, r.uniform(.62, .85))
def church(m, r):
    """又高又窄。西半边：一面高墙、半面山墙、半个尖顶；东半边碎了"""
    x, y, z = CRAG[0] - .004, CRAG[1] - .012, .388; w, d, h = .112, .150, .205; t = .016; x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2; B = lambda k, a, b, c, e, z0, z1: m.prism(k, [(a, c), (b, c), (b, e), (a, e)], z + z0, z + z1)
    B('rock2', x0 - .012, x1 + .012, y0 - .012, y1 + .012, -.06, .010); B('void', x0 + t, x1 - t, y0 + t, y1 - t, 0, .016); B('church', x0, x0 + t, y0, y1, 0, h)
    for i in range(3): B('churchd', x0 - .012, x0 + .002, y0 + .006 + i * .058, y0 + .022 + i * .058, 0, h * .8)      # 西墙外三根扶垛
    Z = lambda p: [(a, z + b) for a, b in p]
    for a, b, c, e, g in ((x0, 0, x - .036, h + .014, h + .026), (x - .036, 0, x - .006, h + .026, h + .082), (x - .006, 0, x + .010, h + .076, h + .012), (x + .010, 0, x + .020, h * .93, h * .60), (x + .020, 0, x + .034, h * .54, h * .40), (x + .034, 0, x1, h * .34, h * .14)): ey(m, 'church', Z([(a, b), (c, b), (c, g), (a, e)]), y0, y0 + t)      # 南山墙：断口斜着、带台阶地下来
    for a, b, c, e in ((y0, y0 + .05, .14, .10), (y0 + .05, y0 + .09, .30, .42), (y0 + .09, y1, .36, .62)): ex(m, 'churchd', [(a, z), (b, z), (b, z + h * e), (a, z + h * c)], x1 - t, x1)
    ey(m, 'churchd', Z([(x0, 0), (x1, 0), (x1, h * .55), (x + .02, h * .80), (x, h + .05), (x - .02, h + .05), (x0, h)]), y1 - t, y1)
    # 半个尖顶：正四棱锥从中间劈开，只留西半
    zz = z + h - .002; ap = (x - .002, y0 + .058, .800); yy0, yy1 = y0 - .006, y0 + .122; W0, W1, S, N = (x0 - .006, yy0, zz), (x0 - .006, yy1, zz), (x + .010, yy0, zz + .020), (x + .004, yy1, zz + .03)
    m.add('slate', [W0, W1, S, N, ap], [(1, 0, 4), (0, 2, 4), (3, 1, 4)]); q = [(p[0] + .010, p[1] + (.012 if p[1] < y0 + .05 else -.012), p[2]) for p in (W0, W1, S, N)] + [(ap[0] + .002, ap[1], ap[2] - .05)]; m.add('void', q, [(0, 1, 4), (2, 0, 4), (1, 3, 4)])
    bar(m, 'church', S, ap, .012); bar(m, 'steeld', N, ap, .012); bar(m, 'church', W0, ap, .011)
    # 长窗：南面一道高的，断口边上半道
    B('win', x - .034, x - .019, y0 - .003, y0 + .004, .055, .165); B('win', x - .031, x - .022, y0 - .003, y0 + .004, .165, .180); B('win', x - .008, x + .005, y0 - .003, y0 + .004, .055, .190); B('win', x + .020, x + .031, y0 - .003, y0 + .003, .02, .066)
    for _ in range(9): a, b, s = r.uniform(x + .01, x1 + .05), r.uniform(y0 - .035, y1), r.uniform(.013, .024); m.box(r.choice(('church', 'churchd', 'slate')), a, b, .38, s, s * .8, s * .9 + .012, r.uniform(-.3, .3))
def shore(m, r):
    """崖脚往城里的一片：一层层横着的旧码头板，塌得长短不一"""
    y = .035
    while y < .60:
        x = -.70 + r.uniform(-.02, .05) + (.10 if y > .16 and y < .42 else 0); e = -.44 + r.uniform(-.06, .07)
        while x < e:
            w = r.uniform(.05, .17); z = r.choice((.016, .024, .034, .046)); m.box(r.choice(('w1', 'w3', 'w2', 'roof', 'roof2')), x + w / 2, y + r.uniform(-.006, .006), -.05, w, r.uniform(.016, .030), .05 + z, r.uniform(-.05, .03)); x += w + r.uniform(.004, .05)
        y += r.uniform(.036, .052)

def build(m):
    r = random.Random(41); ground(m, r); n = town(m, random.Random(7)); shore(m, random.Random(5)); crag(m, random.Random(12)); church(m, random.Random(3)); R = [rib(m, i, random.Random(100 + i)) for i in range(len(RIBS))]; rp = random.Random(8)
    for i, x in POSTS: P, fr = R[i]; q = min(fr, key=lambda c: abs(c[0] - x) + (9 if c[2] < .25 else 0)); post(m, rp, x, q[1], q[2] - q[5] * .45)
    return n

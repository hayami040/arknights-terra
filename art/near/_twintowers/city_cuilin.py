"""崔林特尔梅：莱塔尼亚首都。照官方俯瞰图 Avg_44_i01 搭：一白一黑两座高塔，半腰有桥；塔脚两臂柱廊抱着暗广场；四周是低平的屋顶，里面冒出浅色小尖顶，远处疏疏几根贵族高塔。
塔脚、红幔、柱廊、台阶照 Avg_bg_44_g8_towersquare 和书页 5_020；城底厚板照 Avg_44_i18。太阳很低（8 度），亮的是朝北、朝东的斜面，所以屋脊一律偏南、北坡放长，墙头和柱廊顶都往太阳那边斜一点。"""
from citykit import *
WHITE = '#efe4cf'
MAT = {'white': (WHITE, .6, .06), 'whitee': (WHITE, .6, .13), 'whites': ('#b9aa98', .65, 0), 'groove': ('#85766d', .8, 0),
       'black': ('#3b3540', .7, 0), 'black2': ('#4d4650', .7, 0), 'blackd': ('#2a242c', .9, 0), 'thorn': ('#a89a8a', .65, .05), 'warm': ('#6e5850', .75, 0),
       'cloth': ('#9a3328', .8, .07), 'clothd': ('#782320', .85, .04),
       'stone': ('#ae9d92', .75, 0), 'stoneh': ('#b8a89a', .7, 0), 'stoned': ('#776963', .85, 0), 'hollow': ('#2a1f20', 1, 0),
       'pave': ('#564a4b', .7, 0), 'pave2': ('#645857', .7, 0), 'pavea': ('#5b4f50', .7, 0), 'paveb': ('#504446', .74, 0), 'pavej': ('#33282c', .95, 0), 'pavel': ('#83766f', .75, 0),
       'ra': ('#5a4a47', .85, 0), 'rb': ('#4a3c3b', .9, 0), 'rc': ('#6b5a55', .85, 0), 'rl': ('#6f605a', .8, 0), 'sun': ('#8c786a', .8, 0), 'red': ('#782320', .85, .02),
       'wa': ('#5b4c49', .9, 0), 'wb': ('#443736', .9, 0), 'wc': ('#7b6d69', .85, 0), 'bone': ('#b8a89a', .65, .09), 'spire': ('#b8a89a', .65, .03), 'spire2': ('#8d7f7c', .75, 0), 'nobl': ('#a3958b', .7, 0), 'nobd': ('#5d5254', .8, 0),
       'slab': ('#5a4d4e', .85, 0), 'slabd': ('#3a2f33', .95, 0), 'rim': ('#a29288', .7, 0), 'seam': ('#231b1e', 1, 0), 'soil': ('#41363a', 1, 0), 'road': ('#6b5f5c', .85, 0),
       'leafa': ('#7a4336', .95, 0), 'leafb': ('#643a32', .95, 0), 'leafc': ('#4a2822', 1, 0), 'shrub': ('#4a3f2c', .95, 0),
       'glow': ('#e0a868', .7, 2.0), 'lamp': ('#e8c48c', .7, 1.9)}
SUN = (math.sin(math.radians(20)), math.cos(math.radians(20)))                                   # 太阳在平面上的方向
ZP = .080                                                                                          # 城板的顶面
C = (0., -.08); R0, R1 = .405, .450                                                                # 柱廊环：圆心、内外半径
W = (-.135, .300); B = (.135, .330)                                                                # 白塔、黑塔
AVX = .198                                                                                         # 南大道的 x
rad = math.radians
pol = lambda deg, r, c=C: (c[0] + r * math.cos(rad(deg)), c[1] + r * math.sin(rad(deg)))
wave = lambda x, y, s=0: .5 + .25 * (math.sin(x * 11 + y * 5 + s) + math.sin(y * 13 - x * 7 + s * 2.3))

# ---------- 造型 ----------
def inset(P, t):
    n = len(P); L = []; o = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y); L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k if abs(k) > 1e-6 else 0; o.append((x + a * s, y + b * s) if abs(k) > 1e-6 else (u, v))
    return o
edges = lambda P: [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def along(p, q, sp, pad=0):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int((L - 2 * pad) / sp)); a = math.atan2(q[1] - p[1], q[0] - p[0])
    for i in range(n): t = (pad + (L - 2 * pad) * (i + .5) / n) / L; yield p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, a, (math.sin(a), -math.cos(a))
def dseg(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))); return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)
def loft(m, k, rings, cap=(False, True)):
    """几圈点数相同的环连成一个壳；k 可以是材质名，也可以是函数 (第几层, 第几面) → 材质名"""
    n = len(rings[0])
    if callable(k):
        for j in range(len(rings) - 1):
            for i in range(n): m.add(k(j, i), [rings[j][i], rings[j][(i + 1) % n], rings[j + 1][(i + 1) % n], rings[j + 1][i]], [(0, 1, 2, 3)])
        if cap[1]: m.add(k(len(rings) - 2, 0), list(rings[-1]), [tuple(range(n))])
        return
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
    if cap[0]: f.append(tuple(range(n - 1, -1, -1)))
    if cap[1]: f.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    m.add(k, [p for r in rings for p in r], f)
circ = lambda x, y, z, r, n, a=0: [(x + r * math.cos(a + i * 2 * math.pi / n), y + r * math.sin(a + i * 2 * math.pi / n), z) for i in range(n)]
def lathe(m, k, x, y, prof, n=12, a=0, cap=(False, True)): loft(m, k, [circ(x, y, z, r, n, a) for r, z in prof], cap)
def spike(m, k, p, q, r, n=4, a=.785, tip=.0006):
    """从 p 到 q 的尖刺，p 端半径 r"""
    d = [q[i] - p[i] for i in range(3)]; L = math.sqrt(sum(c * c for c in d)) or 1; d = [c / L for c in d]; h = (1, 0, 0) if abs(d[2]) > .8 else (0, 0, 1)
    u = [d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]]; l = math.sqrt(sum(c * c for c in u)); u = [c / l for c in u]; v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    ring = lambda c, s: [tuple(c[j] + s * (u[j] * math.cos(a + i * 2 * math.pi / n) + v[j] * math.sin(a + i * 2 * math.pi / n)) for j in range(3)) for i in range(n)]
    loft(m, k, [ring(p, r), ring(q, tip)], (True, True))
def blade(m, k, p, q, w, side, t=.004, f=.3):
    """扁的大尖片：p 根、q 尖，w 最宽处，side 是宽的方向（单位向量），f 是最宽处在哪"""
    c = [p[i] + (q[i] - p[i]) * f for i in range(3)]; d = [q[i] - p[i] for i in range(3)]; nx = [d[1] * side[2] - d[2] * side[1], d[2] * side[0] - d[0] * side[2], d[0] * side[1] - d[1] * side[0]]; l = math.sqrt(sum(e * e for e in nx)) or 1; nx = [e / l * t for e in nx]
    A = tuple(c[i] - side[i] * w / 2 for i in range(3)); D = tuple(c[i] + side[i] * w / 2 for i in range(3)); U = tuple(c[i] + nx[i] for i in range(3)); V = tuple(c[i] - nx[i] for i in range(3)); b0 = tuple(p[i] - side[i] * w * .3 for i in range(3)); b1 = tuple(p[i] + side[i] * w * .3 for i in range(3))
    m.add(k, [b0, b1, A, D, U, V, tuple(q)], [(0, 4, 2), (0, 1, 4), (1, 3, 4), (2, 4, 6), (4, 3, 6), (0, 2, 5), (0, 5, 1), (1, 5, 3), (2, 6, 5), (5, 6, 3)])
def lump(m, k, x, y, z, s, r):
    """一小块雕花疙瘩"""
    v = [(x + s * r.uniform(.6, 1.2), y, z), (x, y + s * r.uniform(.6, 1.2), z), (x - s * r.uniform(.6, 1.2), y, z), (x, y - s * r.uniform(.6, 1.2), z), (x, y, z + s * r.uniform(.8, 1.7)), (x, y, z - s * r.uniform(.8, 1.7))]
    m.add(k, v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
def quad(m, k, x, y, z, w, h, n):
    tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
def south(a, w, d): return min(((math.sin(a + i * math.pi / 2), -math.cos(a + i * math.pi / 2)) + ((d, w) if i % 2 == 0 else (w, d)) for i in range(4)), key=lambda q: q[1])
def slope(m, k, a, b, n, w, z, t=.006, h=.006):
    """墙头：沿 a→b 的一条带子，n 是朝外的法线，w 是宽；顶面往太阳那边斜，低太阳也照得亮"""
    e = t * (n[0] * SUN[0] + n[1] * SUN[1]); o = [(a[0], a[1]), (b[0], b[1]), (b[0] - n[0] * w, b[1] - n[1] * w), (a[0] - n[0] * w, a[1] - n[1] * w)]; zt = [z - e, z - e, z + e, z + e]
    m.add(k, [(x, y, z - t - h) for x, y in o] + [(x, y, q) for (x, y), q in zip(o, zt)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

# ---------- 房子 ----------
LIT = {'ra': 'sun', 'rb': 'rl', 'rc': 'sun'}
def gable(m, x, y, z, w, d, h, a, rk, wk, rh=None, hip=0.):
    """双坡屋。多数屋脊居中偏北：朝我们的是一整面暗瓦，越过屋脊只露一条亮边（官方图里每片屋顶都是这样）；少数屋脊偏南，亮坡宽一点"""
    ca, sa = math.cos(a), math.sin(a); rh = rh or d * .25; o = (.045 if int(abs(x * 613 + y * 811)) % 4 else -.14) * d * (1 if -sa * SUN[0] + ca * SUN[1] > 0 else -1); X, Y = w / 2, d / 2; T = lambda p, q, s: (x + ca * p - sa * q, y + sa * p + ca * q, s); g = X * (1 - hip)
    b = [T(-X, -Y, z), T(X, -Y, z), T(X, Y, z), T(-X, Y, z)]; e = [T(-X, -Y, z + h), T(X, -Y, z + h), T(X, Y, z + h), T(-X, Y, z + h)]; r = [T(-g, o, z + h + rh), T(g, o, z + h + rh)]
    m.add(wk, b + e, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); lt = LIT.get(rk, rk) if int(abs(x * 997 + y * 1009)) % 5 < 3 else 'rl' if rk in LIT else rk; f = [(0, 1, 5, 4), (2, 3, 4, 5)]; f = f if -sa * SUN[0] + ca * SUN[1] > 0 else f[::-1]; m.add(rk, e + r, f[:1]); m.add(lt, e + r, f[1:]); m.add(rk if hip else wk, e + r, [(1, 2, 5), (3, 0, 4)])
def flat(m, x, y, z, w, d, h, a, rk, wk):
    """平顶：向着太阳的两条边削一道斜口，成一条亮边"""
    ca, sa = math.cos(a), math.sin(a); T = lambda p, q, s: (x + ca * p - sa * q, y + sa * p + ca * q, s); X, Y = w / 2, d / 2; c = min(.008, d * .22); sx = 1 if ca * SUN[0] + sa * SUN[1] > 0 else -1; sy = 1 if -sa * SUN[0] + ca * SUN[1] > 0 else -1; q = z + h
    P = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]; I = [(px - c * sx * (px * sx > 0), py - c * sy * (py * sy > 0)) for px, py in P]; m.add(wk, [T(px, py, z) for px, py in P] + [T(px, py, q - .0036 * ((px * sx > 0) or (py * sy > 0))) for px, py in P], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    m.add(rk, [T(px, py, q) for px, py in I], [(0, 1, 2, 3)]); m.add('sun', [T(px, py, q - .0036 * ((px * sx > 0) or (py * sy > 0))) for px, py in P] + [T(px, py, q) for px, py in I], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
def light(m, r, x, y, z, w, d, h, a, k=1):
    nx, ny, D, L = south(a, w, d)
    for _ in range(k): s = r.uniform(-.38, .38) * L; quad(m, 'glow', x + nx * (D / 2 + .0009) - ny * s, y + ny * (D / 2 + .0009) + nx * s, z + h * r.uniform(.25, .6), .0072, .0075, (nx, ny))

# ---------- 白塔 ----------
def white(m, r):
    x0, y0 = W; at = lambda deg, q, z: (x0 + q * math.cos(rad(deg)), y0 + q * math.sin(rad(deg)), z)
    # 塔身：宽窄不一的竖棱，棱之间是凹槽。左边暗，中间一条宽的亮棱，再是一组细槽，右边又是宽的亮棱（官方图就是这样分的）
    ribs = [(172, 194, 'whites'), (199, 210, 'whites'), (214.5, 224, 'whites'), (228.5, 237, 'whites'), (242, 263, 'whitee'), (267, 271.5, 'white'), (275.5, 280, 'white'), (284, 288.5, 'white'), (293, 318, 'whitee'), (322.5, 331, 'white'), (335.5, 354, 'whitee')] + [(358 + i * 24.5, 376 + i * 24.5, 'white') for i in range(7)]
    prof = [(.100, .092), (.130, .079), (.180, .073), (.300, .0705), (.600, .0690), (.900, .0690), (.985, .0715), (1.030, .0740)]
    pts = []; mats = []
    for i, (a, b, k) in enumerate(ribs):
        c = ribs[(i + 1) % len(ribs)][0] + (360 if i == len(ribs) - 1 else 0); n = max(1, round((b - a) / 9))
        for j in range(n): pts.append((a + (b - a) * j / n, 1)); mats.append(k)
        pts.append((b, 1)); mats.append('groove'); pts.append((b + .5, 0)); mats.append('groove'); pts.append((c - .5, 0)); mats.append(k if k == 'whites' else 'groove')
    loft(m, lambda j, i: mats[i], [[at(d, q - (0 if o else .0085), z) for d, o in pts] for z, q in prof])
    lathe(m, 'stoned', x0, y0, [(.112, ZP - .01), (.108, .090), (.100, .092), (.097, .101), (.09, .103)], 16)
    for z, q in ((.186, .078), (.868, .0745)): lathe(m, 'white', x0, y0, [(q - .004, z - .006), (q, z - .002), (q, z + .002), (q - .005, z + .008)], 24)       # 两道细箍
    # 塔脚的裙边：一圈往外撑开的根
    for i in range(13):
        d = 160 + i * 28 + r.uniform(-6, 6); h = r.uniform(.17, .25); q = r.uniform(.118, .145) if math.cos(rad(d)) < .55 else .098; w = r.uniform(4, 7); k = 'white' if i % 3 else 'whites'
        loft(m, k, [[at(d - w, q * .8, .085), at(d, q, .085), at(d + w, q * .8, .085), at(d, .06, .085)], [at(d - w * .8, .086, .085 + (h - .085) * .45), at(d, .104, .085 + (h - .085) * .40), at(d + w * .8, .086, .085 + (h - .085) * .45), at(d, .06, .14)], [at(d - w * .5, .070, h), at(d, .076, h), at(d + w * .5, .070, h), at(d, .064, h)]])
        if i % 2 and math.cos(rad(d + 13)) < .3: spike(m, 'whitee', at(d + 13, .128, .085), at(d + 13, .124, .085 + r.uniform(.05, .10)), .0065)
    # 攀在塔上的雕花：左边从塔脚爬到肩上，一道从左斜到右脚，右肩垂一道，断断续续
    for path, s0, gap in (([(188, .135, .090), (190, .112, .150), (196, .094, .220), (202, .084, .300), (205, .080, .380), (212, .080, .450), (222, .080, .468)], .0115, .16), ([(198, .092, .250), (224, .086, .215), (252, .086, .178), (285, .090, .150), (315, .098, .128), (338, .108, .105)], .0100, .22), ([(300, .080, .462), (318, .081, .455), (332, .081, .400), (336, .080, .330), (338, .084, .230), (342, .100, .140)], .0100, .22), ([(204, .078, .800), (214, .080, .880), (222, .078, .960)], .0085, .25), ([(318, .078, .760), (326, .080, .850), (320, .080, .930), (308, .080, .990)], .0085, .2)):
        n = 44
        for i in range(n):
            t = i / (n - 1) * (len(path) - 1); j = min(int(t), len(path) - 2); f = t - j; d, q, z = (path[j][e] + (path[j + 1][e] - path[j][e]) * f for e in range(3))
            if math.sin(i * 1.05 + s0 * 900) > .62 or r.random() < gap * .5: continue
            lump(m, r.choice(('white', 'whitee', 'whitee', 'white', 'whites')), *at(d + r.uniform(-5, 5), q - .0065, z + r.uniform(-.006, .006)), s0 * r.uniform(.75, 1.45), r)
            if r.random() < .22: spike(m, 'whitee', at(d, q - .008, z), at(d + r.uniform(-9, 9), q + r.uniform(.012, .026), z + r.uniform(-.01, .035)), .0035)
    # 塔顶收口：往下垂的参差雕花，肩上一圈小尖
    for i in range(22):
        d = i * 360 / 22 + r.uniform(-4, 4); L = r.choice((.03, .045, .07, .10, .13)); w = r.uniform(.010, .018); t = (-math.sin(rad(d)), math.cos(rad(d)), 0); blade(m, r.choice(('white', 'whitee', 'white', 'groove')), at(d, .0755, 1.034), at(d, .0735, 1.034 - L), w, t, .004, .25)
    for i in range(15): d = i * 24 + r.uniform(-5, 5); spike(m, 'whitee' if i % 2 else 'white', at(d, .073, 1.020), at(d, .080 + r.uniform(-.004, .006), 1.045 + r.uniform(.004, .030)), .0070)
    lathe(m, 'whites', x0, y0, [(.074, 1.028), (.058, 1.036), (.050, 1.042)], 20)
    # 看得穿的细柱亭子
    for i in range(9): p = at(i * 40 + 10, .0475, 1.036); m.box('white' if i % 2 else 'whitee', p[0], p[1], 1.036, .0095, .0095, .140, rad(i * 40 + 10))
    lathe(m, 'groove', x0, y0, [(.040, 1.166), (.052, 1.170), (.056, 1.186), (.058, 1.226), (.050, 1.232), (.020, 1.228)], 18, 0, (True, True)); [spike(m, 'white' if i % 2 else 'whites', at(i * 51.4, .006, 1.222), at(i * 51.4 + 25, .021, 1.250 + .006 * (i % 3)), .0085) for i in range(7)]
    for n, a0, wd, k, row in ((17, 0, 1.2, 'white', ((.050, 1.168, .7), (.072, 1.171, 1.), (.085, 1.181, .8), (.091, 1.194, .15))), (15, 11, 1.25, 'whitee', ((.055, 1.184, .7), (.076, 1.196, 1.), (.088, 1.214, .85), (.095, 1.230, .2))),
                              (14, 5, 1.25, 'white', ((.055, 1.202, .8), (.070, 1.220, 1.), (.082, 1.240, .85), (.092, 1.254, .2))), (11, 20, 1.2, 'whitee', ((.054, 1.214, .9), (.062, 1.238, 1.), (.071, 1.258, .8), (.080, 1.268, .15))), (9, 0, 1.1, 'white', ((.034, 1.222, .9), (.040, 1.238, 1.), (.046, 1.251, .8), (.053, 1.256, .2)))):
        for i in range(n):
            d = a0 + i * 360 / n + r.uniform(-7, 7); hw = 180 / n * wd * r.uniform(.75, 1.15); e = r.uniform(-.010, .008); u = r.uniform(-.018, .009); tw = r.uniform(-5, 5); v = [at(d + hw * w * s + tw * j / 3, q + e * j / 3 + (.003 if s == 0 else 0), z + u * j / 3 + s * tw * .0006) for j, (q, z, w) in enumerate(row) for s in (-1, 0, 1)]
            m.add('whites' if r.random() < .14 else k, v, [(j * 3 + e, j * 3 + e + 1, j * 3 + e + 4, j * 3 + e + 3) for j in range(3) for e in (0, 1)])
            if r.random() < .45: spike(m, 'whitee', at(d + hw, row[1][0], row[1][1]), at(d + hw * 1.3, row[2][0] + r.uniform(.002, .016), row[2][1] + r.uniform(-.004, .026)), .0042)
    # 红幔：左肩斜垂到右肩，中间兜成一道弧，两头各垂一截
    n = 30; G = []
    for i in range(n + 1):
        s = i / n; d = 203 + s * 121; sag = math.sin(math.pi * s ** 1.12) ** 1.15; top = .452 - .082 * sag; bot = top - .028 - .046 * math.sin(math.pi * min(1, s * 1.05)) ** .8 - .014 * max(0, 1 - abs(s - .56) / .12); f = .0035 * math.sin(s * 34) + .004 * math.sin(math.pi * s)
        G.append([at(d, .0835 + f * (.4 + e * .4) + .004 * (e == 1), top + (bot - top) * e / 3) for e in range(4)])
    for i in range(n):
        for e in range(3): m.add('clothd' if (e == 0 and 5 < i < 25) or math.cos((i + .5) / n * 34) < -.45 else 'cloth', [G[i][e + 1], G[i + 1][e + 1], G[i + 1][e], G[i][e]], [(0, 1, 2, 3)])
    for d, w, z0, z1, k in ((206, 6, .445, .285, 'cloth'), (214, 3.5, .43, .315, 'clothd'), (322, 6, .45, .300, 'cloth'), (331, 5, .445, .265, 'clothd')):
        v = [at(d + s * w * q, .0855 + .003 * (e % 2), z0 + (z1 - z0) * e / 4) for e, q in enumerate((1, .8, .95, .7, .35)) for s in (-1, 1)]; m.add(k, v, [(e * 2 + 2, e * 2 + 3, e * 2 + 1, e * 2) for e in range(4)])
    for d, z in ((249, .700), (306, .560), (277, .925)): p = at(d, .0705, z); quad(m, 'glow', p[0], p[1], z, .0080, .0150, (math.cos(rad(d)), math.sin(rad(d))))

# ---------- 黑塔 ----------
def black(m, r):
    x0, y0 = B; at = lambda deg, q, z: (x0 + q * math.cos(rad(deg)), y0 + q * math.sin(rad(deg)), z)
    Q = [(.24, .078), (.34, .066), (.42, .0605), (.52, .0625), (.70, .073), (.86, .083), (.955, .0885)]
    def rr(z):
        for (a, p), (b, q) in zip(Q, Q[1:]):
            if z <= b: return p + (q - p) * (z - a) / (b - a)
        return Q[-1][1]
    low = [285 + 90 * i for i in range(4)]; top = [330 + 90 * i for i in range(4)]                 # 下面的方和上面的方错开 45 度，中间自然扭出一条条三角大面
    def sec(z, s=1.):
        t = max(0, min(1, (z - .24) / .70)); q = rr(z) * s; P = []
        for i in range(4):
            a, b, c = at(low[i], q, z), at(low[(i + 1) % 4], q, z), at(top[i], q, z); P += [tuple(a[e] + (c[e] - a[e]) * t for e in range(3)), tuple(b[e] + (c[e] - b[e]) * t for e in range(3))]
        return P
    n = 54; hh = (.955 - .24) / n
    for j in range(n):                                                                             # 一层压一层的石板
        z = .24 + j * hh; s = 1.045 if j % 2 else .985; k = 'black2' if j % 2 else 'blackd'
        loft(m, k if j % 2 == 0 else (lambda _, i: 'warm' if i == 7 else 'black' if i in (4, 5, 6) else 'black2'), [sec(z, s), sec(z + hh, s)], (False, False)); m.add(k, sec(z + hh, s), [tuple(range(8))])
        if j % 2:                                                                                  # 正面那块倒三角的左边，一格一格的浅色石边
            P8 = sec(z, s * 1.012); p, q = P8[7], P8[0]; w = .26 if j > 20 else .5
            a, b = p, tuple(p[e] + (q[e] - p[e]) * w for e in range(3))
            if j > 6: m.add('thorn', [a, b, (b[0], b[1], z + hh), (a[0], a[1], z + hh)], [(0, 1, 2, 3)])
    for d, q0, z1, w in ((318, .060, .60, .034), (250, .058, .49, .030), (20, .060, .56, .034), (150, .06, .52, .034)):                  # 贴着塔身往上收的石板扶壁
        k = int((z1 - .24) / hh / 2)
        for j in range(k): z = .24 + j * hh * 2; f = 1 - .75 * j / k; p = at(d, q0 + .012 * f, z); m.box('black2' if j % 2 else 'black', p[0], p[1], z, w * f, .030, hh * 1.35, rad(d + 90)); m.box('blackd', p[0], p[1], z + hh * 1.35, w * f * .85, .025, hh * .65, rad(d + 90))
    # 塔脚：几层鳞片一样的石片，外面一圈高低不一的尖柱，和斜伸出去的大尖片
    lathe(m, 'blackd', x0, y0, [(.118, ZP - .01), (.114, .092), (.104, .095), (.096, .11), (.082, .16), (.074, .26)], 14)
    for z, q0, q1, h, k in ((.250, .070, .088, .062, 'black2'), (.205, .076, .098, .058, 'black'), (.160, .084, .110, .056, 'black2'), (.118, .095, .124, .052, 'black')):
        for i in range(11):
            d = i * 360 / 11 + (16 if k == 'black' else 0); w = 15.5; v = [at(d - w, q1, z), at(d, q1 * 1.08, z - .006), at(d + w, q1, z), at(d + w * .8, q0, z + h), at(d, q0 * 1.04, z + h), at(d - w * .8, q0, z + h)]; m.add(k if i % 3 else 'blackd', v, [(0, 1, 4, 5), (1, 2, 3, 4)])
    for i in range(15):
        d = 24 * i + r.uniform(-6, 6); q = r.uniform(.122, .152) if math.cos(rad(d)) > -.35 else .104; f = 1. if 190 < d % 360 < 350 else 1.15; h0 = .092; h1 = h0 + r.uniform(.045, .100) * f; h2 = h1 + r.uniform(.09, .19) * f; p = at(d, q, 0)
        if p[0] < .040 and p[1] > .26: continue
        k = 'thorn' if i % 3 else 'black2'; lathe(m, k, p[0], p[1], [(.0105, h0 - .01), (.0090, h1), (.0135, h1 + .003), (.0125, h1 + .011), (.0078, h1 + .016)], 6); spike(m, 'thorn', (p[0], p[1], h1 + .014), (p[0], p[1], h2), .0076, 5)
    side = lambda vx, vz: (-vz / math.hypot(vx, vz), 0, vx / math.hypot(vx, vz))
    for x, y, z, X, Y, Z, w, k in ((.070, -.040, .115, .205, -.050, .410, .060, 'thorn'), (.085, .020, .110, .185, .050, .300, .050, 'black2'), (-.058, -.050, .125, -.112, -.064, .315, .040, 'black2'), (.045, -.085, .095, .115, -.120, .215, .036, 'thorn'), (.02, .085, .12, .10, .12, .36, .05, 'black')):
        blade(m, k, (x0 + x, y0 + y, z), (x0 + X, y0 + Y, Z), w, side(X - x, Z - z), .009, .28)
    for a, L in ((20, .052), (70, .064), (115, .058), (165, .050), (215, .036), (322, .036)): u = (math.cos(rad(a)), math.sin(rad(a))); blade(m, 'thorn', (x0 + .008, y0 - .128, .165), (x0 + .008 + u[0] * L, y0 - .142, .165 + u[1] * L), .015, (-u[1], 0, u[0]), .005, .2)
    # 肩：两圈往外撇的尖角，再层层收成针
    lathe(m, 'black', x0, y0, [(.084, .955), (.066, .978), (.044, 1.000), (.034, 1.030), (.031, 1.070), (.040, 1.100), (.030, 1.120), (.024, 1.170)], 8, .39)
    T3 = lambda d: (-math.sin(rad(d)), math.cos(rad(d)), 0)
    def horn(d, pts, k):                                                                           # 往外弯的角：几段截面连起来
        t = T3(d); o = (math.cos(rad(d)), math.sin(rad(d))); R = []
        for q, z, w, h in pts: c = at(d, q, z); R.append([(c[0] + s * w * t[0] - u * h * o[0], c[1] + s * w * t[1] - u * h * o[1], c[2] + u * h * .8) for s, u in ((-1, 0), (0, -1), (1, 0), (0, 1))])
        loft(m, k, R, (True, True))
    for i in range(9): d = 40 * i + 12; o = r.uniform(-.010, .010); horn(d, ((.070, .895, .010, .006), (.098, .945, .0150, .009), (.122 + o, .985, .0100, .007), (.134 + o, 1.030 + o, .0008, .0008)), 'bone' if i % 3 != 1 else 'black2')
    for i in range(7): d = 51.4 * i + 30; o = r.uniform(-.006, .008); horn(d, ((.040, .985, .009, .006), (.062, 1.010, .0115, .007), (.078 + o, 1.050, .0075, .005), (.082 + o, 1.100 + o * 2, .0008, .0008)), 'bone')
    for i in range(6): d = 60 * i + 8; o = r.uniform(-.006, .006); horn(d, ((.030, 1.080, .008, .005), (.047, 1.105, .0095, .006), (.053, 1.150, .0060, .004), (.050 + o, 1.205 + o * 3, .0008, .0008)), 'thorn' if i != 3 else 'black2')
    for i in range(5): d = 72 * i + 40; spike(m, 'thorn', at(d, .022, 1.120), at(d, .027, 1.290 + r.uniform(-.03, .03)), .0085, 4)
    lathe(m, 'bone', x0, y0, [(.0235, 1.150), (.0200, 1.250), (.0150, 1.350), (.0090, 1.450), (.0010, 1.550)], 5, .2)
    for d, q, z in ((195, .019, 1.420), (330, .018, 1.360)): spike(m, 'thorn', at(d, q, 1.16), at(d, q * .55, z), .0095, 4)
    p = at(268, .0785, .775); quad(m, 'glow', p[0], p[1], p[2], .0085, .0130, (0, -1))
def bridge(m, r):
    a, b, z = (-.072, .300), (.082, .318), .668; m.beam('bone', (*a, z), (*b, z), .026, .015); m.beam('blackd', (*a, z - .010), (*b, z - .010), .018, .010)
    for o in (-.012, .012): m.beam('stoneh', (a[0], a[1] + o, z + .015), (b[0], b[1] + o, z + .015), .005, .007)
    for i, (dx, dz) in enumerate(((.060, -.004), (.050, -.044), (.022, -.066), (.040, .032), (.014, .056))): u = math.hypot(dx, dz); blade(m, 'whitee' if i % 2 else 'white', (-.072, .286 + .005 * (i % 3), z), (-.072 + dx, .280, z + dz), .022, (-dz / u, 0, dx / u), .007, .3)
    for i, (dx, dz) in enumerate(((-.080, .012), (-.068, .048), (-.040, .076), (-.008, .066), (-.074, -.024), (-.056, -.056), (-.030, -.080), (-.004, -.066))): u = math.hypot(dx, dz); blade(m, 'bone' if i % 4 != 2 else 'black2', (.088, .292 - .004 * (i % 3), z + .006), (.088 + dx, .276 - .004 * (i % 2), z + .006 + dz), .021, (-dz / u, 0, dx / u), .007, .3)

# ---------- 柱廊和广场 ----------
ARMS = ((121., 286.5), (-49.5, 60.))                                                              # 左臂长、右臂短，南面偏右留开口
def colonnade(m, r):
    z0 = ZP; h1, sp, h2, top = .062, .014, .030, ZP + .128
    for a0, a1 in ARMS:
        n = round((a1 - a0) / 4.9); st = (a1 - a0) / n; hw = .0062 / .43 / rad(1) 
        for i in range(n + 1):                                                                     # 墩子、外侧突出的壁柱、柱头小尖
            a = a0 + i * st; p = pol(a, (R0 + R1) / 2); m.box('stone', p[0], p[1], z0 - .01, R1 - R0 - .004, .0115, .108, rad(a)); p = pol(a, R1 + .005); m.box('stoneh', p[0], p[1], z0 - .01, .013, .0078, .122, rad(a)); m.box('stoneh', *pol(a, R1 + .006), z0 - .01, .020, .012, .022, rad(a))
            p = pol(a, R0 - .003); m.box('stoneh', p[0], p[1], z0 - .01, .008, .0072, .118, rad(a))
            big = i % 3 == 0; h = .052 if big else .024; m.prism('stoneh', poly(4, .0066 if big else .005, rad(a) + .785, *pol(a, R1 + .002)), top - .012, top + h * .35); spike(m, 'spire', (*pol(a, R1 + .002), top + h * .35), (*pol(a, R1 + .002), top + h), .0068 if big else .0050, 4, rad(a) + .785)
            if i % 2 == 0: spike(m, 'spire', (*pol(a, R0 + .003), top - .004), (*pol(a, R0 + .003), top + .020), .0045, 4)
        for i in range(n):                                                                         # 拱：两层，下层高、上层小而密，全都透空
            a, b = a0 + i * st + hw, a0 + (i + 1) * st - hw; K = 7
            for (u0, u1, zs, ra, zt) in ((a, b, z0 + h1, .013, z0 + h1 + sp + .004), (a, (a + b) / 2 - hw * .35, z0 + h1 + sp + .004 + .016, .006, z0 + .108), ((a + b) / 2 + hw * .35, b, z0 + h1 + sp + .004 + .016, .006, z0 + .108)):
                P = [(u0 + (u1 - u0) * (1 - math.cos(math.pi * j / K)) / 2, zs + ra * math.sin(math.pi * j / K)) for j in range(K + 1)]
                for R in (R0 + .002, R1 - .002):
                    v = [(*pol(d, R), z) for d, z in P] + [(*pol(d, R), zt) for d, z in P]; m.add('stone', v, [(j, j + 1, K + 2 + j, K + 1 + j) for j in range(K)])
                v = [(*pol(d, R), z) for R in (R0 + .002, R1 - .002) for d, z in P]; m.add('stoned', v, [(j, j + 1, K + 2 + j, K + 1 + j) for j in range(K)])
            c = (a + b) / 2; m.box('stone', *pol(c, (R0 + R1) / 2), z0 + h1 + sp + .004, R1 - R0 - .006, .0034, .028, rad(c))
            aa, bb = a0 + i * st, a0 + (i + 1) * st; P = [pol(aa, R0), pol(aa, R1), pol(bb, R1), pol(bb, R0)]; m.prism('stoned', P, z0 + h1 + sp, z0 + h1 + sp + .004)
            P = [pol(aa, R0 - .004), pol(aa, R1 + .006), pol(bb, R1 + .006), pol(bb, R0 - .004)]; m.prism('stone', P, z0 + .107, z0 + .116)                                     # 檐口
            no = (math.cos(rad(c)), math.sin(rad(c))); slope(m, 'stoneh', pol(aa, R1 + .004), pol(bb, R1 + .004), no, R1 - R0 + .006, z0 + .123, .0058, .003)              # 墙头平台，往太阳那边斜
            q0, q1 = pol(aa, R1 + .006), pol(bb, R1 + .006); m.beam('stoneh', (*q0, z0 + .122), (*q1, z0 + .122), .005, .010)
        for a in (a0, a1): m.box('stone', *pol(a, (R0 + R1) / 2), z0 - .01, .062, .024, .140, rad(a)); m.box('stoneh', *pol(a, (R0 + R1) / 2), z0 + .130, .068, .029, .005, rad(a))
    for a, s in ((-49.5, 1), (286.5, -1)):                                                         # 开口两边的门墩：双腿、高窄拱、矮一截的肩，肩上暗红的盖顶
        a -= s * 2.6; T = lambda u, v: (pol(a, .4275)[0] + math.cos(rad(a)) * u - math.sin(rad(a)) * v, pol(a, .4275)[1] + math.sin(rad(a)) * u + math.cos(rad(a)) * v); t = rad(a)
        for u in (-.023, .023): m.box('stoneh', *T(u, 0), z0, .021, .032, .172, t); m.box('stone', *T(u, 0), z0, .027, .038, .020, t)
        m.box('stone', *T(0, 0), z0 + .140, .032, .026, .034, t); m.box('stoneh', *T(0, 0), z0 + .172, .074, .038, .006, t)
        for u in (-.050, .050): m.box('stone', *T(u, 0), z0, .034, .030, .118 if u > 0 else .104, t); m.box('clothd', *T(u, 0), z0 + (.118 if u > 0 else .104), .037, .033, .012, t, .6)
        n0 = (math.sin(t), -math.cos(t))
        for q in (1, -1):
            for u, z, w, h in ((0, .014, .022, .122), (-.050, .022, .011, .066), (.050, .022, .011, .076), (-.023, .040, .006, .090), (.023, .040, .006, .090)): X, Y = T(u, -q * (.0135 if u == 0 else .0168)); quad(m, 'hollow', X, Y, z0 + z, w, h, (n0[0] * q, n0[1] * q))
        for u, h in ((-.031, .050), (-.012, .030), (.012, .036), (.031, .066)): m.box('stoneh', *T(u, 0), z0 + .176, .011, .013, .014, t); spike(m, 'spire', (*T(u, 0), z0 + .188), (*T(u, 0), z0 + .188 + h), .0075, 4)
def plaza(m, r):
    z = ZP; m.prism('pave', poly(64, R1 + .02, 0, *C), z - .02, z + .0015)
    # 推到跟前才看得见的石板：一块块铺满广场，缝是深的。只给推进用；另开一个随机数，别的东西位置不变
    q = random.Random(41); m.prism('pavej', poly(64, R1 - .004, 0, *C), z + .0010, z + .0016); sw, sd = .0230, .0118; row = 0; y = C[1] - R0
    while y < C[1] + R0:
        x = -R0 - q.random() * sw
        while x < R0:
            w = sw * q.uniform(.72, 1.25); cx, cy = x + w / 2, y + sd / 2
            if math.hypot(cx - C[0], cy - C[1]) < R0 - .012: m.box(q.choice(('pave', 'pave', 'pavea', 'paveb')), cx, cy, z + .0010, w - .00055, sd - .00055, .0009 + q.random() * .00016)
            x += w
        y += sd; row += 1
    for i in range(-9, 10):                                                                        # 石板地：一条条深浅不同的铺地，朝着台阶
        x = i * .046; h = math.sqrt(max(0, (R0 - .012) ** 2 - x * x)); y0, y1 = C[1] - h, min(C[1] + h, .22)
        if i % 2 == 0:
            n_ = max(1, round((y1 - y0) / .0236)); l_ = (y1 - y0) / n_                    # 浅色的条石也分成一块块
            for j_ in range(n_): m.box('pave2', x, y0 + (j_ + .5) * l_, z, .040, l_ - .0007, .0024 + (j_ * 7 % 5) * .00003)
    for x in (-.092, .092): m.box('pavel', x, -.13, z, .0085, .50, .0040)
    for y in (-.36, -.22, -.08): h = math.sqrt((R0 - .012) ** 2 - (y - C[1]) ** 2); m.box('pavel', 0, y, z, 2 * h, .0065, .0036)
    for i in range(8):                                                                             # 双塔脚下的宽台阶：越往里越窄越高
        f = i / 7; y0 = .055 + .024 * i; w0, w1 = .255 - .125 * f ** .8, .095; m.prism('pave2' if i % 2 else 'pavel', [(-w0, y0), (w0, y0), (w1 + .05, .36), (-w1 - .05, .36)], z, z + .005 * (i + 1)); m.box('stone', 0, y0 + .0025, z + .005 * i, w0 * 2, .005, .0056)
    for s in (-1, 1): m.beam('stoneh', (s * .262, .052, z), (s * .135, .235, z + .034), .009, .014)
    lathe(m, 'stoned', 0, .012, [(.058, z), (.056, z + .008), (.046, z + .009)], 14); lathe(m, 'stoneh', 0, .012, [(.022, z + .006), (.013, z + .018), (.040, z + .030), (.043, z + .034), (.036, z + .031), (.008, z + .030), (.007, z + .046), (.018, z + .052), (.016, z + .055)], 14)       # 两层的喷泉
    for i in range(5): d = 90 * i + 45; p = pol(d, .034, (0, .012)); lump(m, 'stoneh', p[0], p[1], z + .012, .010, r)
    for a0, a1 in ARMS:                                                                            # 柱廊里侧的灌木和路灯
        a = a0 + 6
        while a < a1 - 5:
            x, y = pol(a, R0 - .028); 
            if y < .16: lump(m, 'shrub', x, y, z + .010, .0115, r); lump(m, 'leafb', x + .010, y + .004, z + .008, .009, r)
            a += r.uniform(9, 15)
        for a in range(int(a0) + 12, int(a1) - 8, 21):
            x, y = pol(a, R0 - .055)
            if y < .12: m.box('stoned', x, y, z, .0035, .0035, .022); m.box('lamp', x, y, z + .022, .0058, .0058, .0062)

# ---------- 城板 ----------
PL = dict(SW=[(-.875, -.505), (-.700, -.760), (-.315, -.955), (-.290, -.615)], S=[(-.315, -.930), (.425, -.950), (.440, -.615), (-.290, -.615)], SE=[(.425, -.905), (.735, -.735), (.915, -.440), (.565, -.400), (.440, -.615)],
          E=[(.915, -.415), (.985, -.075), (1.075, .055), (.965, .135), (.600, .115), (.565, -.400)], NE=[(.600, .115), (.985, .150), (.905, .490), (.670, .745), (.480, .600)], N=[(.480, .600), (.655, .765), (.330, .930), (-.215, .960), (-.250, .635)],
          NW=[(-.250, .635), (-.232, .930), (-.610, .790), (-.830, .540), (-.560, .480)], WN=[(-.560, .480), (-.850, .530), (-.985, .140), (-.960, -.055), (-.560, -.030)], WS=[(-.560, -.030), (-.945, -.080), (-.895, -.480), (-.290, -.615), (-.545, -.330)],
          C=[(-.290, -.615), (.440, -.615), (.565, -.400), (.600, .115), (.480, .600), (-.250, .635), (-.560, .480), (-.560, -.030), (-.545, -.330)])
SEAM = [[(-.232, .945), (-.250, .635), (-.560, .480), (-.560, -.030), (-.545, -.330), (-.290, -.615), (.440, -.615), (.565, -.400), (.925, -.428)], [(-.560, .480), (-.850, .535)], [(-.290, -.615), (-.895, -.492)], [(-.290, -.615), (-.315, -.945)], [(.440, -.615), (.425, -.935)]]
def slabs(m, r):
    m.prism('seam', [(x * .93, y * .93) for x, y in ((-.86, -.5), (-.7, -.75), (-.3, -.93), (.42, -.93), (.73, -.72), (.91, -.42), (1.0, .05), (.97, .15), (.9, .48), (.66, .75), (.33, .92), (-.21, .95), (-.6, .78), (-.83, .53), (-.97, .14), (-.95, -.06))], -.3, ZP - .012)
    for n, P in PL.items():
        m.prism('soil', P, ZP - .012, ZP); P = inset(P, .001) if n != 'C' else P; n == 'C' or m.prism('slab', P, -.3, ZP - .012)
        for p, q in edges(P):
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; a = math.atan2(q[1] - p[1], q[0] - p[0]); no = (math.sin(a), -math.cos(a))
            if n == 'C' or any(inside((mx + no[0] * .02, my + no[1] * .02), Q) for Q in PL.values()): continue
            slope(m, 'rim', p, q, no, .015, ZP + .010, .0036, .008)
            if no[1] < .6:
                m.beam('slabd', (p[0] + no[0] * .001, p[1] + no[1] * .001, ZP - .030), (q[0] + no[0] * .001, q[1] + no[1] * .001, ZP - .030), .003, .006); m.beam('slabd', (p[0] + no[0] * .001, p[1] + no[1] * .001, -.02), (q[0] + no[0] * .001, q[1] + no[1] * .001, -.02), .003, .008)
                for x, y, b, k in along(p, q, .052, .01): m.box('slab', x, y, -.3, .010, .009, .3 + ZP - .012, b)
                for x, y, b, k in along(p, q, .034, .02):
                    if r.random() < .28: quad(m, 'glow', x + k[0] * .0055, y + k[1] * .0055, r.choice((.012, .026, .034, -.004)), .0062, .0055, k)
    for L in SEAM:
        for p, q in zip(L, L[1:]): m.beam('seam', (*p, ZP - .004), (*q, ZP - .004), .0085, .0062)
    # 东角翘起来的船头（官方图右边那一截）：板面顺着往外抬高，边沿亮，尖上立一片鳍
    A, b0, b1 = (1.080, .060), (.985, -.070), (.968, .132)
    for t0, t1, h0, h1 in ((0, .34, .002, .014), (.34, .68, .014, .034), (.68, 1., .034, .064)):
        L0, L1, R0_, R1_ = ((b[0] + (A[0] - b[0]) * t * .97, b[1] + (A[1] - b[1]) * t * .97) for b, t in ((b0, t0), (b0, t1), (b1, t0), (b1, t1))); q = [L0, L1, R1_, R0_]; zt = [ZP + h0, ZP + h1, ZP + h1, ZP + h0]
        m.add('slab', [(x, y, -.05) for x, y in q] + [(x, y, z) for (x, y), z in zip(q, zt)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)]); m.add('road', [(x, y, z) for (x, y), z in zip(q, zt)], [(0, 1, 2, 3)])
        for p, g in ((L0, L1), (R0_, R1_)): m.beam('rim', (*p, ZP + h0 - .004), (*g, ZP + h1 - .004), .012, .013)
    gable(m, 1.008, .046, ZP + .012, .050, .024, .018, rad(38), 'rb', 'wc', .008); gable(m, 1.034, .068, ZP + .028, .026, .022, .020, rad(38), 'ra', 'wc', .008); blade(m, 'nobl', (1.066, .058, ZP + .048), (1.098, .062, ZP + .165), .030, (.95, 0, -.31), .005, .2)

# ---------- 街区 ----------
ROADS = [((-.46, -.02), (-.955, .033)), ((.46, -.12), (.945, -.167)), ((.34, .22), (.735, .615)), ((-.34, .25), (-.665, .665)), ((-.34, -.38), (-.705, -.725)), ((.40, -.36), (.70, -.70)), ((.115, .56), (.250, .920)), ((-.05, -.55), (-.069, -.920))]
WIDE = [(q, .0125) for q in ROADS]
NOBLE = [(-.735, .335, 'slabby', .62), (.725, .265, 'crown', .65), (.345, .795, 'needle', .52), (-.395, .775, 'waist', .50), (-.800, -.215, 'gothic', .47), (.785, -.330, 'horn', .46), (-.120, -.800, 'octa', .45)]
EMPTY = lambda x, y: math.hypot(x - C[0], y - C[1]) < R1 + .026 or (abs(x) < .315 and .12 < y < .480)            # 柱廊和双塔占的地
class City:
    def __init__(s, m): s.m = m; s.r = random.Random(17); s.P = None; s.yard = []; s.occ = {(i, j) for i in range(-158, 159) for j in range(-140, 141) if EMPTY(i * .007, j * .007)}; [s.block_line(*q, .012) for q in ROADS]; s.block_line((AVX, -.48), (AVX, -.98), .026)
    def block_line(s, p, q, w): a = math.atan2(q[1] - p[1], q[0] - p[0]); s.mark((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.hypot(q[0] - p[0], q[1] - p[1]), 2 * w, a)
    def cells(s, x, y, w, d, a, pad=0.):
        ca, sa = math.cos(a), math.sin(a); W_, D_ = w / 2 + pad, d / 2 + pad; n, k = max(1, math.ceil(2 * W_ / .0065)), max(1, math.ceil(2 * D_ / .0065))
        for i in range(n + 1):
            for j in range(k + 1): u, v = (2 * i / n - 1) * W_, (2 * j / k - 1) * D_; yield x + u * ca - v * sa, y + u * sa + v * ca
    def keep(s, x, y):
        if EMPTY(x, y) or (abs(x - AVX) < .027 and y < -.4) or any(dseg((x, y), *q) < q_ for q, q_ in WIDE): return False
        return not any(math.hypot(x - q[0], y - q[1]) < q[2] for q in SPOT)
    def free(s, x, y, w, d, a):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            u, v = i * w / 2, j * d / 2; X, Y = x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)
            if not inside((X, Y), s.P) or not s.keep(X, Y): return False
        return s.keep(x, y) and not any((round(X / .007), round(Y / .007)) in s.occ for X, Y in s.cells(x, y, w - .008, d - .008, a))
    def mark(s, x, y, w, d, a): s.occ |= {(round(X / .007), round(Y / .007)) for X, Y in s.cells(x, y, w - .004, d - .004, a)}
    def roofk(s, x, y): q = wave(x, y, 2); return s.r.choices(('ra', 'rb', 'rc'), (3, 3.2 - 2 * q, .8 + 2.2 * q))[0]
    def put(s, x, y, w, d, h, a, rk=None, wk=None, rh=None, hip=0., kind='g', lit=.05):
        if not s.free(x, y, w, d, a): return False
        r = s.r; wk = wk or r.choice(('wa', 'wa', 'wb', 'wb', 'wc')); rk = rk or s.roofk(x, y); z = ZP
        if kind == 'f': flat(s.m, x, y, z, w, d, h, a, rk, wk)
        elif w >= d * .98: gable(s.m, x, y, z, w, d, h, a, rk, wk, rh, hip)
        else: gable(s.m, x, y, z, d, w, h, a + math.pi / 2, rk, wk, rh, hip)
        s.mark(x, y, w, d, a)
        if r.random() < lit * 1.6: light(s.m, r, x, y, z, w, d, h, a)
        return True
    def height(s, x, y): q = math.hypot(x - C[0], y - C[1]); low = abs((x - .11) * SUN[1] - (y - .50) * SUN[0]) < .075 and y > .4; return (.0125 + .009 * wave(x, y) + .006 * max(0, 1 - (q - .46) / .3)) * (.6 if low else 1)
    def fill(s, P, a, dens=lambda x, y: 1., big=.45):
        """一片街区：u 沿街、v 往里。有的是小屋背靠背，有的是围着院子的楼，有的是一整片大屋顶；剩下的边角再用小屋补满"""
        r = s.r; s.P = inset(P, .0075); ca, sa = math.cos(a), math.sin(a); U = [x * ca + y * sa for x, y in s.P]; V = [-x * sa + y * ca for x, y in s.P]; v = min(V) + .004; T = lambda u, w: (u * ca - w * sa, u * sa + w * ca)
        while v < max(V):
            D = r.uniform(.080, .104) if r.random() < big else r.uniform(.056, .066); u = min(U) - r.uniform(0, .05)
            while u < max(U):
                L = r.uniform(.11, .19); x, y = T(u + L / 2, v + D / 2)
                if not dens(x, y): u += L * .3; continue
                (s.block if D > .07 else s.rows)(u, v, L, D, a, T, dens); u += L + .009
            v += D + r.choice((.008, .008, .013))
        s.patch(s.P, a, dens)
    def patch(s, P, a, dens=lambda x, y: 1., sizes=((.031, (.060, .044, .030)), (.025, (.036, .024)), (.020, (.020,)))):
        """补边角"""
        r = s.r; s.P = P; ca, sa = math.cos(a), math.sin(a); U = [x * ca + y * sa for x, y in P]; V = [-x * sa + y * ca for x, y in P]
        for d, ws in sizes:
            v = min(V)
            while v < max(V):
                u = min(U)
                while u < max(U):
                    x, y = u * ca - v * sa, u * sa + v * ca
                    if (round(x / .007), round(y / .007)) in s.occ: u += .008; continue
                    w = r.choice(ws)
                    if dens(x, y) and s.put(x, y, w, d, s.height(x, y) * r.uniform(.85, 1.2), a, rh=d * r.uniform(.22, .36), lit=.03): u += w / 2 + .008
                    else: u += .008
                v += .008
    def rows(s, u, v, L, D, a, T, dens):
        """背靠背两排联排屋：一段一段的，同一段里檐口、屋脊齐平，只换瓦色，读成街，不读成散开的盒子"""
        r = s.r; d = D / 2 - .001; h0 = s.height(*T(u + L / 2, v + D / 2))
        for j in (0, 1):
            t = u
            while t < u + L - .014:
                g = min(r.choice((.045, .06, .08, .10, .13)), u + L - t); g = u + L - t if u + L - t - g < .020 else g; k = max(1, round(g / r.uniform(.022, .034))); h = h0 * r.uniform(.85, 1.25); dd = d * r.uniform(.90, 1.0); rh = dd * r.uniform(.24, .36); rk = s.roofk(*T(t, v)); wk = r.choice(('wa', 'wb', 'wa', 'wc')); x, y = T(t + g / 2, v + d * (j + .5) + j * .002); fl = r.random() < .12
                if g > .05 and r.random() < .10 and dens(x, y): s.put(x, y, g - .002, dd, h * 1.15, a, rk, wk, rh, .10, lit=.25); t += g; continue
                for i in range(k):
                    w = g / k; x, y = T(t + w * (i + .5), v + d * (j + .5) + j * .002)
                    if dens(x, y): s.put(x, y, w - (.0018 if i == k - 1 else 0), dd, h, a, rk if r.random() < .6 else s.roofk(x, y), wk, rh, kind='f' if fl else 'g', lit=.075)
                t += g
    def block(s, u, v, L, D, a, T, dens):
        r = s.r; h = s.height(*T(u + L / 2, v + D / 2)) * r.uniform(1.05, 1.4); q = r.random(); t = .028
        if q < .36:                                                                                # 围合的院子
            wk = r.choice(('wa', 'wc', 'wb')); rk = s.roofk(*T(u, v)); P = dict(rk=rk, wk=wk, rh=.0095)
            s.put(*T(u + L / 2, v + t / 2), L, t, h, a, hip=.10, lit=.3, **P); s.put(*T(u + L / 2, v + D - t / 2), L, t, h * 1.12, a, hip=.10, **P)
            for e in ((0, 1) if L > .13 else (r.choice((0, 1)),)): s.put(*T(u + t / 2 + e * (L - t), v + D / 2), t, D - 2 * t, h * r.uniform(.86, 1.06), a, **P)
            if L > .165 and r.random() < .6: s.put(*T(u + L / 2, v + D / 2), t, D - 2 * t, h * .9, a, **P)
            if s.free(*T(u + L / 2, v + D / 2), L * .4, .02, a): s.mark(*T(u + L / 2, v + D / 2), L - 2 * t, D - 2 * t, a); s.r.random() < .5 and s.yard.append((*T(u + L * .32, v + D / 2), .009))
        elif q < .74:                                                                              # 一整片大屋顶，旁边贴几间矮的
            w = L * r.uniform(.58, .74); rk = s.roofk(*T(u, v)); e = r.choice((0, 1)); c = u + w / 2 + e * (L - w); d = D * r.uniform(.78, .90)
            if s.put(*T(c, v + d / 2 + .002), w, d, h, a, rk, r.choice(('wa', 'wc')), d * .17, .14, lit=.4):
                k = max(2, round(w / .034))
                for i in range(1, k): p, q_ = T(c - w / 2 + w * i / k, v + d * .10), T(c - w / 2 + w * i / k, v + d * .33); s.m.beam('wb', (*p, ZP + h + d * .045), (*q_, ZP + h + d * .150), .0032, .0028)
                x, y = T(c + r.uniform(-.25, .25) * w, v + d * .36); s.m.box('wc', x, y, ZP + h + d * .10, .014, .010, d * .13, a)
            o = u + (0 if e else w + .002); W_ = L - w - .002
            for j in range(3): s.put(*T(o + W_ / 2, v + D * (j + .5) / 3), W_, D / 3 - .0015, h * r.uniform(.6, .95), a, rh=.0075, lit=.06)
        elif q < .88:                                                                              # 高低错开的平顶
            c = u
            while c < u + L - .02: w = min(r.uniform(.035, .075), u + L - c); f = r.uniform(.4, .65); s.put(*T(c + w / 2, v + D * f / 2), w - .002, D * f - .002, h * r.uniform(.7, 1.0), a, kind='f', lit=.12); s.put(*T(c + w / 2, v + D * (1 + f) / 2), w - .002, D * (1 - f) - .002, h * r.uniform(.9, 1.4), a, kind=r.choice('fg'), rh=.009, lit=.06); c += w
        else: s.rows(u, v, L, D / 2, a, T, dens); s.rows(u, v + D / 2 + .002, L, D / 2 - .002, a, T, dens)
    def ring(s):
        """紧贴柱廊外面的几圈：屋子顺着环排"""
        r = s.r; s.P = inset(PL['C'], .008); q = R1 + .030
        while q < .80:
            d = r.uniform(.028, .034); a = r.uniform(0, 4)
            while a < 360:
                w = r.choice((.024, .030, .036, .048, .070)); st = math.degrees(w / q); x, y = pol(a + st / 2, q + d / 2); h = s.height(x, y) * r.uniform(.85, 1.3)
                s.put(x, y, w - .0016, d, h, rad(a + st / 2 + 90), rh=d * r.uniform(.24, .36), hip=.12 if w > .04 else 0, lit=.07); a += st + (math.degrees(.009 / q) if r.random() < .14 else 0)
            q += d + r.choice((.002, .010))
    def palaces(s):
        """十来座大公馆：两头和正中有突出的楼，正面两排窗（官方图左边那几栋浅色的古典长楼）"""
        m, r = s.m, s.r
        for x, y, L, D, a in ((-.755, .075, .165, .042, 6), (-.690, .195, .130, .038, 6), (-.470, .695, .130, .038, 26), (.045, .865, .140, .040, 3), (.420, .870, .110, .036, -20), (.775, .465, .130, .038, -44), (.715, -.235, .150, .042, -7), (.665, -.525, .140, .040, -34), (.315, -.760, .120, .040, 1), (.075, -.745, .150, .044, 1), (-.210, -.870, .110, .038, 1), (-.760, -.330, .130, .040, -9), (.560, .290, .110, .036, -44)):
            s.P = next((P for P in PL.values() if inside((x, y), P)), None); t = rad(a); T = lambda u, v: (x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t))
            if not s.P or not s.free(x, y, L, D, t): continue
            s.mark(*T(0, -.006), L + .008, D + .022, t); gable(m, x, y, ZP, L, D, .024, t, 'rb', 'spire2', D * .24, .06); m.box('stoneh', x, y, ZP + .0235, L * 1.015, D * 1.05, .0022, t); no = (math.sin(t), -math.cos(t))
            for u, w, h, d in ((-L / 2 + .012, .024, .027, D * 1.28), (L / 2 - .012, .024, .027, D * 1.28), (0, .032, .031, D * 1.40)):
                X, Y = T(u, -D * .06); m.box('spire2', X, Y, ZP, w, d, h, t); m.box('stoneh', X, Y, ZP + h, w * 1.1, d * 1.06, .002, t); m.prism('ra', [T(u + i * w * .52, -D * .06 + j * d * .51) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ZP + h + .002, ZP + h + .013, .35)
            spike(m, 'spire', (*T(0, -D * .06), ZP + .042), (*T(0, -D * .06), ZP + .078), .0055); n = int((L - .05) / .0118)
            for i in range(n):
                u = (i + .5) / n * (L - .05) - (L - .05) / 2
                if abs(u) < .019: continue
                for z in (.0045, .0145): X, Y = T(u, -D / 2 - .0009); quad(m, 'glow' if r.random() < .07 else 'hollow', X, Y, ZP + z, .0056, .0072, no)
    def reds(s):
        """红屋顶：十来片，散开，单独放在屋顶堆里"""
        for x, y, w, d, a in ((-.36, -.68, .060, .042, -9), (.075, -.665, .050, .036, 2), (.345, -.845, .066, .046, 1), (-.02, -.865, .044, .030, 1), (.60, -.60, .050, .036, -34), (.78, -.55, .034, .026, -34), (.83, -.05, .046, .034, -7), (.66, .42, .044, .032, -44), (.84, .40, .034, .026, -44), (.20, .80, .042, .030, 3), (-.36, .66, .044, .032, 26), (-.70, .60, .036, .028, 26), (-.86, .16, .048, .034, 6), (-.70, -.02, .034, .026, 6), (-.55, -.62, .044, .032, -30)):
            s.P = next((P for P in PL.values() if inside((x, y), P)), None)
            if s.P and not any((round(X / .007), round(Y / .007)) in s.occ for X, Y in s.cells(x, y, w, d, rad(a))): gable(s.m, x, y, ZP, w, d, .020, rad(a), 'red', 'wc', d * .22, .12); s.mark(x, y, w + .010, d + .008, rad(a))
CHURCH = [(-.440, .520, .040), (.470, .385, .040), (-.655, -.140, .042), (.370, -.700, .044), (-.300, -.745, .044), (.660, -.120, .040), (.050, .720, .040), (-.150, .560, .034), (.560, .560, .036), (-.700, -.470, .040)]
SPOT = [(x, y, q * .95) for x, y, q in CHURCH] + [(x, y, .046) for x, y, k, h in NOBLE]
def pinn(m, r, x, y, h, kind, k='spire'):
    """小尖顶，五种：石锥、透空钟亭、方钟楼、双尖、细针"""
    z = ZP; s = r.uniform(.0078, .0100)
    if kind == 0: m.prism(k, poly(4, s * 1.35, .6, x, y), z, z + h * .30, .92); m.prism(k, poly(4, s * 1.25, .6, x, y), z + h * .30, z + h, .04)
    elif kind == 1:
        m.box(k, x, y, z, s * 1.9, s * 1.9, h * .34); t = s * .66
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.box(k, x + i * t, y + j * t, z + h * .34, s * .55, s * .55, h * .20)
        m.box(k, x, y, z + h * .54, s * 2.0, s * 2.0, .005); m.prism(k, poly(4, s * 1.3, .785, x, y), z + h * .54 + .005, z + h, .03)
    elif kind == 2: m.box('spire2', x, y, z, s * 2.1, s * 2.1, h * .52, .1); m.box(k, x, y, z + h * .52, s * 2.5, s * 2.5, .005, .1); m.prism('rc' if r.random() < .4 else k, poly(4, s * 1.55, .885, x, y), z + h * .52 + .005, z + h, .05); quad(m, 'hollow', x + .001, y - s * 1.06, z + h * .36, s * .8, h * .10, (0, -1))
    elif kind == 3:
        for e, f in ((-1, 1.), (1, .86)): m.box(k, x + e * s * 1.2, y, z, s * 1.35, s * 1.35, h * .40 * f); m.prism(k, poly(4, s * .95, .785, x + e * s * 1.2, y), z + h * .40 * f, z + h * f, .04)
        m.box('wa', x, y + .004, z, s * 3.4, s * 2.4, h * .24)
    else: lathe(m, k, x, y, [(s * 1.0, z), (s * .95, z + h * .42), (s * 1.35, z + h * .44), (s * 1.2, z + h * .49), (s * .72, z + h * .52), (.0008, z + h)], 6)
def church(m, r, x, y, a, s, dome=False):
    z = ZP; ca, sa = math.cos(a), math.sin(a); T = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    if dome:
        m.box('wc', x, y, z, s * 1.3, s * 1.1, .036, a); m.box('stoned', x, y, z + .036, s * 1.36, s * 1.16, .004, a); lathe(m, 'spire2', x, y, [(s * .46, z + .040), (s * .45, z + .062)], 12); lathe(m, 'rc', x, y, [(s * .49, z + .062), (s * .47, z + .076), (s * .38, z + .094), (s * .20, z + .108), (s * .08, z + .113)], 12); lathe(m, 'spire', x, y, [(s * .09, z + .112), (s * .09, z + .124), (s * .12, z + .126), (.0008, z + .155)], 6)
        for u, v in ((-.55, -.45), (.55, -.45), (.55, .45), (-.55, .45)): p = T(u * s, v * s); m.box('spire2', *p, z, .010, .010, .056, a); spike(m, 'spire', (*p, z + .056), (*p, z + .088), .0075)
        return
    gable(m, x, y, z, s * 1.55, s * .52, .028, a, 'rb', 'wc', s * .36); gable(m, *T(s * .12, 0), z, s * .95, s * .40, .026, a + math.pi / 2, 'rb', 'wc', s * .33)
    for i in range(5):
        for v in (-1, 1): m.box('spire2', *T((i - 2) * s * .30, v * s * .30), z,   .0055, .012, .024, a)
    p = T(-s * .84, 0); m.box('spire2', *p, z, .020, .020, .080, a); m.box('spire', *p, z + .080, .024, .024, .005, a); m.prism('spire', poly(4, .0140, a + .785, *p), z + .085, z + .085 + s * 2.4, .03)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q = (p[0] + (i * ca - j * sa) * .0095, p[1] + (i * sa + j * ca) * .0095); spike(m, 'spire', (*q, z + .082), (*q, z + .114), .0042)
    n = south(a, 1, 1)[:2]; c = T(0, 0); quad(m, 'glow', c[0] + n[0] * s * .262, c[1] + n[1] * s * .262, z + .016, .006, .018, n)
def noble(M_, r, x, y, kind, h, f=.80):
    m = M(); noble_(m, r, x, y, kind, h)
    for k, (v, q) in m.d.items(): M_.add(k, [(x + (X - x) * f, y + (Y - y) * f, Z) for X, Y, Z in v], q)
def noble_(m, r, x, y, kind, h):
    """贵族的高塔，每根样子不同；h 是塔尖的高"""
    z = ZP; H = h - z; k, d = 'nobl', 'nobd'; m.prism('stoned', poly(8, .046, .39, x, y), z, z + .010); m.prism('stone', poly(8, .038, .39, x, y), z + .010, z + .020)
    if kind == 'slabby':                                                                           # 左边那根白板一样的方塔
        m.box('stone', x, y, z + .02, .072, .034, .030); m.box(k, x - .009, y, z + .02, .022, .030, H * .93 - .02); m.box(k, x + .011, y + .002, z + .02, .018, .026, H * .84 - .02); m.box(d, x + .001, y - .002, z + .02, .004, .022, H * .80)
        for e, f in ((-.016, 1.), (-.006, .97), (.007, .90), (.017, .88)): spike(m, 'spire', (x + e, y, z + H * (f - .10)), (x + e, y, z + H * f), .006)
        for i in range(9): m.box(d, x - .009, y - .0152, z + H * (.12 + .085 * i), .014, .001, .009)
    elif kind == 'crown':                                                                          # 右边那根：冠上几根长刺，脚下陪着三根小尖
        lathe(m, k, x, y, [(.034, z + .02), (.027, z + .06), (.0235, z + H * .40), (.026, z + H * .42), (.0235, z + H * .44), (.0245, z + H * .70), (.029, z + H * .74), (.022, z + H * .78), (.020, z + H * .84)], 8, .39)
        for i in range(8): p = pol(45 * i + 22, .025, (x, y)); m.box(d if i % 2 else 'stone', *p, z + .02, .006, .006, H * (.66 + .10 * (i % 3) * .5), rad(45 * i + 22)); f = (1., .90, .95, .86, .97, .88, .92, .85)[i]; spike(m, 'spire', (*p, z + H * .70), (*pol(45 * i + 22, .020, (x, y)), z + H * f), .0060)
        for u, v, f in ((-.062, -.018, .36), (.058, .012, .42), (.076, -.012, .33), (-.045, .040, .30)): lathe(m, k, x + u, y + v, [(.0095, z), (.0085, z + H * f * .45), (.011, z + H * f * .47), (.0008, z + H * f)], 6)
    elif kind == 'needle':                                                                         # 远处那根：细身，带一圈挑台，尖顶
        lathe(m, d, x, y, [(.028, z + .02), (.022, z + .07), (.0185, z + H * .60), (.0195, z + H * .62)], 8); lathe(m, 'stoneh', x, y, [(.019, z + H * .61), (.028, z + H * .645), (.028, z + H * .665), (.018, z + H * .67)], 10); lathe(m, d, x, y, [(.0165, z + H * .66), (.0150, z + H * .78), (.019, z + H * .79), (.0008, z + H)], 8)
        for i in range(6): p = pol(60 * i, .021, (x, y)); m.box(k, *p, z + .02, .0045, .0055, H * .58, rad(60 * i))
    elif kind == 'waist':                                                                          # 书页街景里那根：宽身、收腰、上面又张开，削角平头
        lathe(m, k, x, y, [(.034, z + .02), (.031, z + H * .30), (.025, z + H * .62), (.024, z + H * .70), (.031, z + H * .75), (.034, z + H * .84), (.030, z + H * .845), (.028, z + H * .88)], 8, .39); lathe(m, d, x, y, [(.022, z + H * .87), (.020, z + H * .92), (.009, z + H * .95), (.0008, z + H)], 8, .39)
        for i in range(8): p = pol(45 * i, .0305, (x, y)); m.box('stone' if i % 2 else d, *p, z + .02, .006, .007, H * .55, rad(45 * i))
        for i in range(4): p = pol(90 * i + 45, .032, (x, y)); spike(m, 'spire', (*p, z + H * .80), (*p, z + H * .97), .0055)
    elif kind == 'gothic':                                                                         # 方塔，四角小刺，长尖锥
        m.box(k, x, y, z + .02, .042, .042, H * .56, .12); m.box('stoneh', x, y, z + H * .56 + .02, .049, .049, .006, .12); m.prism('spire2', poly(4, .026, .905, x, y), z + H * .56 + .026, z + H, .03)
        for i in range(4): p = pol(90 * i + 52, .031, (x, y)); m.box('stone', *p, z + .02, .010, .010, H * .60, .12); spike(m, 'spire', (*p, z + H * .60 + .02), (*p, z + H * .78), .0075)
        for i in (-1, 1): quad(m, 'hollow', x + i * .009, y - .0225, z + H * .38, .007, H * .14, (0, -1)); quad(m, 'hollow', x + i * .009, y - .0225, z + H * .16, .007, H * .12, (0, -1))
    elif kind == 'horn':                                                                           # 书页街景左边那根：两只尖角，中间凹下去
        for e in (-1, 1): loft(m, k, [[(x + e * (.012 + o) + i * w, y + j * .015, z + f * H) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for f, o, w in ((.04, .004, .010), (.30, 0, .0085), (.60, 0, .0080), (.82, .005, .0080), (.93, .013, .0050), (1., .019, .0008))])
        loft(m, d, [[(x + i * .012, y + j * .010, z + f * H) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for f in (.04, .80)]); m.box('stoneh', x, y, z + H * .52, .044, .034, .006); m.box('stone', x, y, z + .02, .058, .046, .030)
    else:                                                                                          # 八角钟塔，顶上一座小亭子
        lathe(m, k, x, y, [(.030, z + .02), (.0245, z + .06), (.0225, z + H * .55), (.029, z + H * .57), (.029, z + H * .59), (.021, z + H * .60)], 8, .39)
        for i in range(8): p = pol(45 * i + 22, .0185, (x, y)); m.box('spire', *p, z + H * .60, .0055, .0055, H * .12, rad(45 * i + 22))
        lathe(m, 'spire2', x, y, [(.023, z + H * .72), (.024, z + H * .735), (.013, z + H * .80), (.008, z + H * .84), (.0008, z + H)], 8, .39)
    quad(m, 'glow', x - .002, y - .0310, z + H * .30, .0065, .010, (0, -1))
def trees(m, s):
    """西南角的红叶林咬进城里，别处只在院子和路边点几团"""
    r = random.Random(23); n = 0
    def clump(x, y, z, q):
        k = r.choices(('leafa', 'leafb', 'leafc'), (1.6 if wave(x * 3, y * 3) > .5 else .6, 4, 3.4))[0]; a = r.uniform(0, 6); loft(m, k, [circ(x, y, z, q * .8, 5, a), circ(x + r.uniform(-.2, .2) * q, y + r.uniform(-.2, .2) * q, z + q * .7, q * r.uniform(.9, 1.15), 5, a + .5), circ(x + r.uniform(-.35, .35) * q, y + r.uniform(-.35, .35) * q, z + q * r.uniform(1.2, 1.9), q * .30, 5, a)])
    for k in ('SW', 'WS', 'S'):
        P = inset(PL[k], .012); xs, ys = zip(*P)
        for _ in range(5200):
            x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys))
            if forest(x, y) < r.uniform(.05, .7) or not inside((x, y), P) or (round(x / .007), round(y / .007)) in s.occ or any(math.hypot(x - q[0], y - q[1]) < q[2] * .8 for q in SPOT) or any(dseg((x, y), *q) < .010 for q, _ in WIDE): continue
            q = r.choice((.006, .007, .008, .010, .012)); clump(x, y, ZP - .002, q); s.occ.add((round(x / .007), round(y / .007))); n += 1
    for x, y, q in s.yard: clump(x, y, ZP, q); clump(x + .012, y + .004, ZP, q * .8)
forest = lambda x, y: max(0., min(1., (-(x * .78 + y * .62) - .70) / .16)) if x < -.18 else 0.
PC = inset(PL['C'], .010)
def city(m):
    s = City(m); r = s.r
    # 路
    m.beam('road', (AVX, -.500, ZP - .004), (AVX, -.925, ZP - .004), .036, .006)
    for o in (-.0205, .0205): m.beam('pavel', (AVX + o, -.500, ZP - .004), (AVX + o, -.925, ZP - .004), .005, .008)
    for i in range(9):
        for o in (-1, 1):
            if i % 2 == (o > 0) and i not in (3, 6): m.box('lamp', AVX + o * .0205, -.53 - i * .046 - .02 * (o > 0), ZP + .012, .0056, .0056, .006)
    for p, q in ROADS: m.beam('road', (*p, ZP - .006), (*q, ZP - .006), .020, .0072)
    dens = lambda x, y: forest(x, y) * .80 < .10 + .95 * wave(x * 3.4, y * 3.4, 4) ** .8
    s.palaces(); s.reds(); s.ring()
    for x0, x1, a in ((-.56, -.2, 80), (-.2, .28, 0), (.28, .61, 84)): s.patch([p for p in ((x0, -.62), (x1, -.62), (x1, .64), (x0, .64))], rad(a), lambda x, y: inside((x, y), PC) )
    for n, a, big in (('S', 1, .72), ('SW', -30, .55), ('SE', -34, .6), ('E', -7, .5), ('NE', -44, .45), ('N', 3, .45), ('NW', 26, .45), ('WN', 6, .55), ('WS', -9, .5)): s.fill(PL[n], rad(a), dens, big)
    for i, (x, y, q) in enumerate(CHURCH): church(m, r, x, y, rad((12, -20, 4, -8, 6, -14, 90, 20, -40, -28)[i]), q * 1.0, i in (1, 7, 8))
    for x, y, k, h in NOBLE: noble(m, r, x, y, k, h)
    # 小尖顶：靠近广场的密，边上的疏
    S = []; k = 0
    while len(S) < 56 and k < 6000:
        k += 1; a = r.uniform(0, 360); q = R1 + .045 + (.50) * r.random() ** 1.5; x, y = pol(a, q)
        if not any(inside((x, y), inset(P, .03)) for P in PL.values()) or (abs(x) < .30 and y > .10 and y < .55) or abs(x - AVX) < .032 and y < 0 or forest(x, y) > .5: continue
        if any(math.hypot(x - u, y - v) < .068 for u, v in S) or any(math.hypot(x - c[0], y - c[1]) < .06 for c in CHURCH) or any(math.hypot(x - c[0], y - c[1]) < .085 for c in NOBLE) or any(dseg((x, y), *c) < .018 for c in ROADS): continue
        S.append((x, y)); pinn(m, r, x, y, r.uniform(.105, .17) + (.07 if q < .62 and r.random() < .35 else 0), r.choices(range(5), (2.5, 3, 2.5, 1, 3.5))[0])
    # 东边那道折来折去的亮墙（官方图右边那一条）
    Z = [(.575, .050), (.745, .010), (.775, -.045), (.955, -.085)]
    for p, q in zip(Z, Z[1:]): a = math.atan2(q[1] - p[1], q[0] - p[0]); m.beam('stoned', (*p, ZP), (*q, ZP), .012, .040); slope(m, 'stoneh', q, p, (-math.sin(a), math.cos(a)), .015, ZP + .046, .004, .003)
    trees(m, s); return s
def build(m):
    r = random.Random(41); slabs(m, r); plaza(m, r); colonnade(m, r); white(m, r); black(m, r); bridge(m, r); return city(m)
if __name__ == '__main__':
    import time; t = time.time(); m = M(); s = build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没用到/没列的材质', set(MAT) - set(m.d), set(m.d) - set(MAT), '窗光', len(m.d['glow'][1]), '最高', max(p[2] for v, f in m.d.values() for p in v))

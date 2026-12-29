"""银心湖湖心岛：照官方图 Avg_45_i01_2 搭。岛是一座低雪丘，丘顶一堆乱石里立着耶拉冈德的长袍神像，像前一层层宽石台、一道长台阶下到两片尖顶小屋，东边一座贴着冰面的低桥。
岛的外形照湖的实际岸线收过：湖在这里是一条东北、西南走向的水，半径 .80 的正圆会压到西北岸上，所以岛做成顺着湖的斜椭圆，东西长约 1.5，四周都留出冰面。冰面在 z -.058。"""
from citykit import *
MAT = {'snow': ('#c3ccd8', .9, 0), 'snowd': ('#93a4c0', .9, 0), 'snowb': ('#aebbd1', .9, 0), 'cap': ('#93aacb', .9, 0), 'feath': ('#8fa6c8', .9, .04), 'snowt': ('#cddaee', .9, .24), 'ice': ('#8fb0d6', .5, 0), 'iced': ('#5f86b8', .45, 0), 'lane': ('#565b6c', .9, 0),
       'stat': ('#394e66', .75, 0), 'statd': ('#24344a', .85, 0), 'statl': ('#506983', .7, 0), 'rock': ('#3f4f66', .9, 0), 'rockd': ('#2b3850', .9, 0),
       'stone': ('#7c8ba3', .85, 0), 'stoned': ('#4f5d78', .9, 0), 'wall': ('#753b23', .8, 0), 'wall2': ('#5a4032', .85, 0), 'wallb': ('#4a6076', .8, 0), 'wallo': ('#8f5230', .8, 0), 'eave': ('#2a2220', .9, 0),
       'shed': ('#2f352c', .8, 0), 'pine': ('#242317', 1, 0), 'pinel': ('#4d564f', 1, 0), 'deck': ('#4a3f3a', .85, 0), 'rail': ('#2a2624', .7, 0), 'glow': ('#ffc070', .7, 1.4)}
ICE = -.058
OX, OY, OA = .22, .085, math.radians(-8)                    # 神像的位置；石台、台阶整体转 8 度，和官方图一样右头近一点
SHORE = [(.88, .16), (.80, .34), (.63, .42), (.41, .385), (.17, .29), (-.04, .20), (-.20, .06), (-.36, -.10), (-.49, -.28), (-.605, -.47), (-.585, -.66), (-.44, -.79), (-.22, -.835), (.0, -.80), (.20, -.77), (.40, -.67), (.575, -.52), (.73, -.32), (.84, -.10)]
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
def smooth(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def uv(u, v): c, s = math.cos(OA), math.sin(OA); return OX + c * u - s * v, OY + s * u + c * v
def iuv(x, y): c, s = math.cos(OA), math.sin(OA); x, y = x - OX, y - OY; return c * x + s * y, -s * x + c * y
_h = lambda i, j, s: (math.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453) % 1
def noise(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (_h(i, j, s) * (1 - u) + _h(i + 1, j, s) * u) * (1 - v) + (_h(i, j + 1, s) * (1 - u) + _h(i + 1, j + 1, s) * u) * v
def catmull(P, k):
    o = []; n = len(P)
    for i in range(n):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        for q in range(k): t = q / k; o.append(tuple(.5 * (2 * b[z] + (c[z] - a[z]) * t + (2 * a[z] - 5 * b[z] + 4 * c[z] - d[z]) * t * t + (3 * b[z] - a[z] - 3 * c[z] + d[z]) * t ** 3) for z in (0, 1)))
    return o
CX, CY = .13, -.20; RIM = [(x + (noise(x * 9, y * 9, 3) - .5) * .05, y + (noise(x * 9, y * 9, 4) - .5) * .05) for x, y in catmull(SHORE, 12)]
def rho(x, y):
    """从岛心到岸：0 是岛心，1 是岸边"""
    a = math.atan2(y - CY, x - CX); best = 1e9; n = len(RIM)
    for i in range(n):
        (p, q), (s, t) = RIM[i], RIM[(i + 1) % n]; p, q, s, t = p - CX, q - CY, s - CX, t - CY; c, d = math.cos(a), math.sin(a); e = c * (t - q) - d * (s - p)
        if abs(e) < 1e-9: continue
        r = (p * (t - q) - q * (s - p)) / e; w = (p * d - q * c) / e
        if r > 0 and -1e-6 <= w <= 1 + 1e-6: best = min(best, r)
    return math.hypot(x - CX, y - CY) / best
def court(u, v): return smooth(-.275, -.235, u) * (1 - smooth(.27, .31, u)) * smooth(-.66, -.61, v) * (1 - smooth(-.38, -.36, v))
def height(x, y, r):
    """岛面高度：岸边一级雪坎，往里慢慢升，丘顶在神像脚下"""
    u, v = iuv(x, y); h = -.034 + .049 * smooth(1., .965 - .11 * noise(math.atan2(y - CY, x - CX) * 2.2 + 9, 0, 7) ** 1.5, r) + .045 * smooth(.95, .55, r) + .165 * math.exp(-(u / .34) ** 2 - ((v - .02) / (.17 if v > 0 else .30)) ** 2) + (noise(x * 7 + y * 2, y * 9, 1) - .5) * .030 * smooth(1, .8, r) + (noise(x * 22, y * 26, 2) - .5) * .008
    w = 1 - smooth(.29, .52 if u < 0 else .47, abs(u)); t = .222 - .36 * (-.14 - v) if v < -.14 else .222; h = max(h, (t + (noise(x * 13, y * 15, 5) - .5) * .022) * w * smooth(-.50, -.40, v) * (1 - smooth(.02, .16, v)))
    return h + (.004 - h) * court(u, v)

# ---------- 造型 ----------
def nrm(V, f):
    a, b, c = V[f[0]], V[f[1]], V[f[2]]; p, q = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]; n = (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]); l = math.sqrt(sum(t * t for t in n)) or 1; return tuple(t / l for t in n)
def skin(m, V, F, pick):
    """按每个面的朝向和位置挑材质：pick(法线, 中心) → 材质名"""
    G = {}
    for f in F: c = tuple(sum(V[i][q] for i in f) / len(f) for q in range(3)); G.setdefault(pick(nrm(V, f), c), []).append(f)
    for k, fs in G.items(): ids = sorted({i for f in fs for i in f}); at = {q: i for i, q in enumerate(ids)}; m.add(k, [V[i] for i in ids], [tuple(at[i] for i in f) for f in fs])
def rock(m, r, x, y, z, sx, sy, sz, a=0, snow=.62, k=('rock', 'rockd')):
    """一块带棱的石头，朝天的面压雪"""
    n = r.randint(5, 7); V = []
    for zz, w in ((-.6, .85), (-.05, 1.05), (.55, .82), (1., .38)):
        for i in range(n): t = i * 2 * math.pi / n + .3 * zz; q = w * r.uniform(.78, 1.16); X, Y = math.cos(t) * q * sx, math.sin(t) * q * sy; V.append((x + X * math.cos(a) - Y * math.sin(a), y + X * math.sin(a) + Y * math.cos(a), z + (zz + r.uniform(-.13, .13)) * sz))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n))]; T = [t for f in F for t in ([(f[0], f[1], f[2]), (f[0], f[2], f[3])] if len(f) == 4 else [f])]
    skin(m, V, T, lambda N, c: 'snow' if N[2] > snow else k[0] if N[0] > -.15 else k[1])
def tube(m, P, k, n=8, snow=None, sk='snow'):
    """沿一串点 (x,y,z,粗) 的圆管"""
    V, F = [], []
    for i, p in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; d = [b[q] - a[q] for q in range(3)]; l = math.sqrt(sum(t * t for t in d)) or 1; d = [t / l for t in d]; s = (0, 1, 0) if abs(d[1]) < .8 else (1, 0, 0); e = [d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]]; l = math.sqrt(sum(t * t for t in e)); e = [t / l for t in e]; g = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]]
        for j in range(n): t = j * 2 * math.pi / n; V.append(tuple(p[q] + p[3] * (math.cos(t) * e[q] + math.sin(t) * g[q]) for q in range(3)))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((len(P) - 1) * n, len(P) * n))]
    skin(m, V, F, lambda N, c: sk if snow and N[2] > snow else k)
def ball(m, x, y, z, rx, ry, rz, pick, n=18, l=12, warp=None):
    V = [(x, y, z - rz)] + [(x + rx * math.cos(t) * math.cos(p), y + ry * math.sin(t) * math.cos(p), z + rz * math.sin(p)) for p in [-math.pi / 2 + math.pi * j / l for j in range(1, l)] for t in [2 * math.pi * i / n for i in range(n)]] + [(x, y, z + rz)]; V = [warp(*v) for v in V] if warp else V; top = len(V) - 1
    F = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i) for j in range(l - 2) for i in range(n)] + [(1 + (l - 2) * n + i, 1 + (l - 2) * n + (i + 1) % n, top) for i in range(n)]; skin(m, V, F, pick)
def lerp(T, z):
    """分段平滑取值：T 是 [(z, 数, 数…)]"""
    if z <= T[0][0]: return T[0][1:]
    for a, b in zip(T, T[1:]):
        if z <= b[0]: t = (z - a[0]) / (b[0] - a[0]); t = t * t * (3 - 2 * t) * .5 + t * .5; return tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return T[-1][1:]

# ---------- 神像 ----------
BODY = [(.30, .150, .125, .000, .0), (.40, .146, .120, .000, .0), (.56, .128, .104, .004, .0), (.72, .116, .092, .006, .0), (.80, .104, .080, .004, .0), (.885, .080, .064, .000, .0), (.96, .086, .066, -.002, .0), (1.03, .098, .066, -.003, .002), (1.075, .098, .060, -.004, .004), (1.105, .076, .052, -.005, .004), (1.13, .046, .044, -.006, .000), (1.16, .036, .038, -.007, -.006)]
def statue(m, sx, sy, r):
    P = lambda x, y, z: (sx + x, sy + y, z); n, M_ = 88, 54; K = 11; tw = lambda z: .34 * (z - .9) + .05 * math.sin(z * 8); amp = [r.uniform(.6, 1.25) for _ in range(K)]
    def fold(t, z):
        """袍褶：往下越来越深，腰上收紧；竖褶略微斜着走"""
        q = (t / (2 * math.pi) * K) % K; i = int(q + 1e-6) % K; f = q - int(q + 1e-6); return -(.150 * smooth(.95, .45, z) + .035) * amp[i] * (1 - abs(2 * f - 1)) ** 1.6 * (1 - smooth(1.05, 1.12, z))
    V, F, G = [], [], {}
    for j in range(M_):
        z = .30 + (1.16 - .30) * j / (M_ - 1); rx, ry, cx, cy = lerp(BODY, z)
        for i in range(n): t = 2 * math.pi * i / n; q = 1 + fold(t, z); c, s = math.cos(t + tw(z)), math.sin(t + tw(z)); V.append(P(cx + rx * q * math.copysign(abs(c) ** .86, c), cy + ry * q * math.copysign(abs(s) ** .86, s), z))
    for j in range(M_ - 1):
        z = .30 + (1.16 - .30) * (j + .5) / (M_ - 1)
        for i in range(n):
            f = (i, i + 1); q = (i + .5) / n * K; g = q % 1; top = .80 + .13 * amp[int(q)]; N = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i); up = nrm(V, N)
            k = 'cap' if up[2] > .55 and z > 1.0 else 'statd' if abs(g - .5) < .19 * smooth(top, top - .16, z) + .001 and z < top else 'statl' if (g < .14 or g > .86) and up[0] > .1 and z < 1.0 else 'stat'; G.setdefault(k, []).append(N)
    for k, fs in G.items(): m.add(k, V[:], fs)
    # 斜披的一道衣褶：从（画面）左肩斜到右胯
    for k, w in ((0, .017), (1, .016), (2, .013)): tube(m, [(sx + -.072 + k * .017 + .150 * t, sy - .064 - .012 * math.sin(t * 3.1) - .012 * t, 1.035 + k * .0095 - .29 * t, w * (.7 + .5 * math.sin(t * 3.1))) for t in [q / 9 for q in range(10)]], 'statl' if k == 1 else 'stat', 7)
    # 兜帽和头是一整件：从肩上收到颈边，再鼓起来罩住头，微微往前低；前面开口，脸在帽檐的影子里，帽顶压雪
    HOOD = [(1.070, .092, .058, -.006, .010), (1.100, .075, .056, -.008, .010), (1.128, .058, .054, -.010, .004), (1.158, .053, .058, -.012, -.006), (1.195, .058, .064, -.012, -.018), (1.232, .058, .064, -.013, -.030), (1.262, .050, .056, -.014, -.037), (1.284, .035, .039, -.015, -.040), (1.299, .015, .017, -.016, -.040)]
    n2, k2 = 28, 22; V, G = [], {}; inn = lambda a, z: math.exp(-(a / .78) ** 6) * smooth(1.125, 1.15, z) * (1 - smooth(1.225, 1.24, z))
    for j in range(k2):
        z = 1.070 + .229 * j / (k2 - 1); rx, ry, cx, cy = lerp(HOOD, z)
        for i in range(n2): t = 2 * math.pi * i / n2; a = (t - 1.5 * math.pi + math.pi) % (2 * math.pi) - math.pi; q = 1 - .24 * inn(a, z); V.append(P(cx + rx * q * math.cos(t), cy + ry * q * math.sin(t), z))
    for j in range(k2 - 1):
        z = 1.070 + .229 * (j + .5) / (k2 - 1)
        for i in range(n2):
            a = (2 * math.pi * (i + .5) / n2 - 1.5 * math.pi + math.pi) % (2 * math.pi) - math.pi; f = (j * n2 + i, j * n2 + (i + 1) % n2, (j + 1) * n2 + (i + 1) % n2, (j + 1) * n2 + i); N = nrm(V, f)
            k = 'statd' if inn(a, z) > .5 and z > 1.182 else 'statl' if inn(a, z) > .5 else 'cap' if (N[2] > .80 and z > 1.25) or (N[1] > .1 and N[2] > .52) else 'stat'; G.setdefault(k, []).append(f)
    G.setdefault('cap', []).append(tuple(range((k2 - 1) * n2, k2 * n2)))
    for k, fs in G.items(): m.add(k, V[:], fs)
    # （画面）左臂：上臂贴身往外，手肘撑开，前臂竖起来，手举在胸前
    tube(m, [P(-.080, .004, 1.070) + (.030,), P(-.118, -.010, 1.010) + (.031,), P(-.150, -.040, .945) + (.029,), P(-.158, -.062, .930) + (.024,)], 'stat', 9, .55, 'cap')
    tube(m, [P(-.156, -.048, .922) + (.029,), P(-.156, -.080, .975) + (.027,), P(-.146, -.100, 1.040) + (.021,), P(-.140, -.106, 1.070) + (.017,)], 'stat', 9, .7, 'cap')
    ball(m, sx - .137, sy - .108, 1.094, .021, .019, .028, lambda N, c: 'cap' if N[2] > .30 else 'stat', 10, 8); tube(m, [P(-.140, -.108, 1.10) + (.0095,), P(-.146, -.112, 1.142) + (.007,)], 'statl', 6, .4)
    tube(m, [P(-.092, -.020, 1.000) + (.024,), P(-.118, -.034, .930) + (.026,), P(-.112, -.036, .860) + (.022,), P(-.098, -.034, .790) + (.012,)], 'stat', 8)          # 袖子贴着身子垂下来
    # （画面）右肩：披着的羽片，一层压一层，尖头往外撇，挂满雪
    ball(m, sx + .078, sy - .004, 1.062, .050, .056, .040, lambda N, c: 'feath' if N[2] > .22 else 'stat', 12, 8)
    for i, (x0, y0, x1, y1, z1, w) in enumerate(((.070, -.050, .098, -.092, .945, .024), (.090, -.044, .140, -.082, .925, .025), (.104, -.028, .172, -.058, .900, .025), (.110, -.006, .190, -.022, .925, .025), (.104, .018, .176, .022, .945, .025), (.080, .036, .136, .060, .950, .026))):
        dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); nx, ny = -dy / l * w * .62, dx / l * w * .62; z0 = 1.085; mx, my, mz = x0 + dx * .55, y0 + dy * .55, z0 - (z0 - z1) * .42
        T = [P(x0 - nx * .7, y0 - ny * .7, z0), P(x0 + nx * .7, y0 + ny * .7, z0), P(mx - nx, my - ny, mz), P(mx + nx, my + ny, mz), P(x1, y1, z1)]; T += [(a - .010, b, c - .016) for a, b, c in T]; m.add('feath', T, [(0, 2, 3, 1), (2, 4, 3)]); m.add('stat', T, [(5, 6, 8, 7), (7, 8, 9), (0, 5, 7, 2), (2, 7, 9, 4), (4, 9, 8, 3), (3, 8, 6, 1)])
    # 右侧垂下来的披帛，下端堆成一团
    for i, (x, y, w) in enumerate(((.092, -.040, .017), (.108, -.018, .020), (.112, .010, .019))): tube(m, [P(x, y, 1.04) + (w,), P(x + .012, y - .010, .94) + (w,), P(x + .008, y - .012, .84) + (w * 1.1,), P(x + .012, y - .014, .74 - i * .02) + (w * .8,)], ('statl', 'stat', 'statd')[i], 7)
    # 脚边盘上来的枝干：从右胯伸出去，弯下来钻进石头里，中间透空
    tube(m, [P(.085, -.020, .755) + (.018,), P(.130, -.030, .760) + (.021,), P(.178, -.040, .735) + (.024,), P(.216, -.048, .680) + (.026,), P(.226, -.052, .610) + (.028,), P(.206, -.056, .540) + (.029,), P(.176, -.060, .480) + (.031,), P(.160, -.064, .410) + (.036,), P(.160, -.070, .33) + (.045,)], 'stat', 9, .55)
    tube(m, [P(.196, -.050, .52) + (.016,), P(.232, -.070, .47) + (.013,), P(.250, -.085, .42) + (.008,)], 'statd', 6, .6)

# ---------- 小屋和树 ----------
def roof2(m, k, ka, kb, V, F): m.add(ka, V[:], F[0]); m.add(kb, V[:], F[1]); m.add(k, V[:], F[2])          # 两面坡各用一种材质
def cabin(m, x, y, z, w, d, h, a, wall='wall', pitch=.55, top='snow', lit=0, chim=0):
    """尖坡小屋：屋脊沿 w；墙和山墙是木头，屋顶厚雪，檐口一条暗边"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D = w / 2, d / 2; e = z + h; rh = d * pitch
    m.add(wall, [T(-W, -D, z - .05), T(W, -D, z - .05), T(W, D, z - .05), T(-W, D, z - .05), T(-W, -D, e), T(W, -D, e), T(W, D, e), T(-W, D, e), T(-W, 0, e + rh), T(W, 0, e + rh)], [(0, 1, 5, 4), (1, 2, 6, 9, 5), (2, 3, 7, 6), (3, 0, 4, 8, 7)])
    W, D, q = w * .59, d * .66, d * .16 * pitch
    lit2 = (-sa * .28 + ca * .77) > 0; low = 'snowb' if top == 'snow' else top
    for k, dz, o in (('eave', -.004, 1), (top, .006, .97)): roof2(m, k, (low if k == top else k) if lit2 else k, k if lit2 else (low if k == top else k), [T(-W * o, -D * o, e - q + dz), T(W * o, -D * o, e - q + dz), T(W * o, D * o, e - q + dz), T(-W * o, D * o, e - q + dz), T(-W * o, 0, e + rh + dz), T(W * o, 0, e + rh + dz)] + [T(-W * o, -D * o, e - q - .006), T(W * o, -D * o, e - q - .006), T(W * o, D * o, e - q - .006), T(-W * o, D * o, e - q - .006)], ([(0, 1, 5, 4), (6, 7, 1, 0)], [(2, 3, 4, 5), (8, 9, 3, 2)], [(1, 2, 5), (3, 0, 4)] + ([(7, 8, 2, 1), (9, 6, 0, 3)] if k == 'eave' else [])))
    if chim: X, Y, _ = T(w * .22, d * .16, 0); m.box('stoned', X, Y, e, .014, .014, rh + .016, a); m.box('snow', X, Y, e + rh + .016, .016, .016, .004, a)
    if lit:
        for nx, ny, D2 in ((sa, -ca, d / 2), (ca, sa, w / 2), (-ca, -sa, w / 2), (-sa, ca, d / 2)):
            if ny < -.5: m.add('glow', [(x + nx * (D2 + .002) + s * -ny * .011, y + ny * (D2 + .002) + s * nx * .011, z + h * q) for s, q in ((-1, .25), (1, .25), (1, .85), (-1, .85))], [(0, 1, 2, 3)]); break
def pine(m, r, x, y, z, h):
    q = h * .30; m.prism('pine', poly(6, q, r.random(), x, y), z - .02, z + h * .55, .30); m.prism('pine', poly(6, q * .72, r.random(), x, y), z + h * .38, z + h, .05)
    m.prism('snow' if r.random() < .5 else 'pinel', poly(5, q * .40, r.random(), x + q * .1, y + q * .15), z + h * .70, z + h * 1.03, .05)

WEST = [(-.510, -.410, .078, 0), (-.500, -.545, .088, 0), (-.415, -.310, .074, 0), (-.315, -.225, .072, 1), (-.400, -.445, .080, 0), (-.300, -.345, .084, 0), (-.215, -.225, .070, 0), (-.200, -.345, .078, 1), (-.110, -.265, .070, 0), (-.395, -.580, .082, 1), (-.285, -.470, .080, 0), (-.180, -.455, .080, 0), (-.095, -.395, .076, 0), (-.300, -.600, .088, 0), (-.175, -.580, .084, 1), (-.080, -.520, .078, 0), (-.420, -.705, .092, 0), (-.265, -.735, .088, 1), (-.120, -.695, .088, 0), (.015, -.700, .078, 0)]
EAST = [(.590, -.150, .084, 0), (.690, -.120, .080, 0), (.775, -.040, .074, 1), (.560, -.265, .090, 0), (.655, -.240, .082, 1), (.745, -.165, .072, 0), (.490, -.370, .092, 1), (.590, -.375, .080, 0), (.420, -.470, .086, 0), (.505, -.485, .076, 0), (.340, -.575, .082, 1), (.425, -.580, .074, 0), (.670, -.335, .070, 0), (.655, -.030, .072, 1)]

def build(m):
    r = random.Random(45); Z = lambda x, y: height(x, y, rho(x, y))
    # ---- 岛身 ----
    n, R = len(RIM), [0, .06, .12, .18, .24, .30, .36, .42, .47, .52, .56, .60, .64, .68, .72, .76, .80, .84, .88, .91, .94, .955, .97, .985, 1.]; V, F = [], []
    for q in R:
        for x, y in RIM: X, Y = CX + (x - CX) * q, CY + (y - CY) * q; V.append((X, Y, height(X, Y, q)))
    k = len(V); V += [(x, y, -.3) for x, y in RIM]; L = len(R)
    for j in range(L - 1):
        for i in range(n): F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    skin(m, V, F, lambda N, c: 'snow'); m.add('snowd', [V[(L - 1) * n + i] for i in range(n)] + V[k:], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    # ---- 岸边两三级碎冰 ----
    for lv, (o1, z, kk, skip) in enumerate(((.040, -.036, ('snow', 'snow', 'ice'), .28), (.085, -.048, ('iced', 'ice', 'iced', 'snowd'), .46))):
        i = 0
        while i < n:
            st = r.choice((7, 9, 12, 16, 20)); I = [(i + q * st / 4) for q in range(5)]; i += st + r.choice((0, 1, 3))
            if r.random() < skip: continue
            P = []
            for q in I: a, b = RIM[int(q) % n], RIM[(int(q) + 1) % n]; f = q - int(q); P.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            hi = o1 * r.uniform(.5, 1.15); out = lambda p, o: (p[0] + (p[0] - CX) / math.hypot(p[0] - CX, p[1] - CY) * o, p[1] + (p[1] - CY) / math.hypot(p[0] - CX, p[1] - CY) * o)
            pts = [out(p, -.03) for p in P[::-1]] + [out(p, hi * w * r.uniform(.8, 1.2)) for p, w in zip(P, (.55, .95, 1.0, .9, .5))]; a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])); m.prism(r.choice(kk), pts if a > 0 else pts[::-1], ICE - .03, z + r.uniform(-.003, .003))
    for x, y, q in ((-.69, -.66, .034), (-.655, -.80, .024), (.10, -.93, .036), (-.10, -.96, .026), (-.30, -.95, .030), (.97, .32, .034), (1.00, .10, .024), (.72, -.50, .024)):          # 漂在外面的几块，扁而不齐
        t = r.random() * 3; m.prism(r.choice(('ice', 'snowd', 'iced')), [(x + q * 1.5 * w * math.cos(t + g), y + q * .75 * w * math.sin(t + g)) for g, w in ((0, r.uniform(.8, 1.2)), (.9, r.uniform(.5, 1.1)), (2.1, r.uniform(.8, 1.2)), (2.9, r.uniform(.6, 1.)), (4.2, r.uniform(.8, 1.2)), (5.2, r.uniform(.5, 1.)))], ICE - .03, ICE + .007)
    # ---- 石台：五层宽台，台面压雪，台边露石；上面一座砌石的方座 ----
    def slab(u0, u1, v0, v1, z0, z1, snow=.012, k='stone'):
        Q = [uv(u0, v0), uv(u1, v0), uv(u1, v1), uv(u0, v1)]; m.prism(k, Q, z0, z1); g = .010; m.prism('snowt', [uv(u0 + .006, v0 + g), uv(u1 - .006, v0 + g), uv(u1 - .006, v1), uv(u0 + .006, v1)], z1 - .002, z1 + snow * .5)
        m.prism('stoned', [uv(u0 + .004, v0 - .0012), uv(u1 - .004, v0 - .0012), uv(u1 - .004, v0 + .004), uv(u0 + .004, v0 + .004)], z0, z1 - .012)          # 台沿下面一道暗缝
    TERR = [(.200, -.140, .234), (.238, -.205, .210), (.272, -.270, .185), (.300, -.335, .159), (.322, -.402, .132)]
    for w, v, z in reversed(TERR): slab(-w, w * .96, v, .10 if w < .22 else -.02 + .02 * (w < .29), -.05, z)
    slab(-.185, .150, -.095, .125, .1, .272); slab(-.165, .130, -.070, .110, .2, .318)
    for i in range(3): m.prism('stoned', [uv(-.186, -.0965), uv(.151, -.0965), uv(.151, -.09), uv(-.186, -.09)], .236 + i * .012, .240 + i * .012)
    for s, u in ((-1, -.318), (1, .305)):                  # 石台两头的护墙，顺着台阶一级级落下来
        for i, (w, v, z) in enumerate(TERR): q = uv(s * (w + .004), v + .042); m.box('stoned', *q, -.05, .020, .066, z + .066, OA); m.box('snow', *q, z + .016, .020, .066, .007, OA)
    # 长台阶：从方座脚下穿过五层石台，一直下到村口
    N = 16; su, sw = .030, .044; v0, z0, v1, z1 = -.10, .262, -.66, .008
    for i in range(N): t, t2 = i / N, (i + 1) / N; a, b, z = v0 + (v1 - v0) * t2, v0 + (v1 - v0) * t, z0 + (z1 - z0) * (i + .5) / N; m.prism('stoned', [uv(su - sw, a), uv(su + sw, a), uv(su + sw, b), uv(su - sw, b)], -.05, z); m.prism('snowt', [uv(su - sw, a + .010), uv(su + sw, a + .008), uv(su + sw, b), uv(su - sw, b)], z - .001, z + .003)
    for s in (-1, 1): p, q = uv(su + s * (sw + .010), v0 - .02), uv(su + s * (sw + .010), v1); m.beam('stone', (*p, z0 - .02), (*q, z1 - .008), .018, .030); m.beam('snow', (*p, z0 + .010), (*q, z1 + .022), .014, .005)
    for s in (-1, 1):                                       # 台前两座石亭子：方墩、两层石檐
        x, y = uv(su + s * .125, -.374); z = .130
        for w, h, k in ((.056, .016, 'stone'), (.036, .040, 'stoned'), (.062, .010, 'stone'), (.034, .022, 'stoned'), (.052, .010, 'stone')): m.box(k, x, y, z, w, w, h, OA); z += h
        m.box('snow', x, y, z, .050, .050, .012, OA, .55)
        x, y = uv(su + s * (sw + .012), v1 - .004); m.box('stone', x, y, -.03, .034, .034, .075, OA); m.box('snow', x, y, .045, .032, .032, .008, OA, .7)
    # 台阶两侧的凹地边上：挡土墙和左边那道矮栏
    for s, u in ((-1, -.262), (1, .292)):
        for i in range(5): p, q = uv(u + .012 * math.sin(i * 1.7) * s, -.412 - i * .046), uv(u + .012 * math.sin((i + 1) * 1.7) * s, -.458 - i * .046); zt = .078 - i * .009; m.beam('stoned', (*p, -.02), (*q, -.02), .018, zt + .02); m.beam('snow', (*p, zt), (*q, zt), .020, .007)
    p, q = uv(-.262, -.640), uv(su - sw - .02, -.652); m.beam('stoned', (*p, -.01), (*q, -.01), .012, .030); m.beam('snow', (*p, .020), (*q, .020), .014, .006)
    # ---- 乱石：像从石头里长出来 ----
    for u, v, z, a, b, c, t in ((-.10, -.045, .330, .070, .055, .060, .2), (.00, -.080, .325, .080, .050, .058, -.2), (.095, -.060, .335, .070, .060, .072, .5), (.150, -.010, .330, .065, .070, .078, .1), (-.135, .040, .325, .055, .065, .055, 0), (.06, .085, .33, .11, .06, .07, 0), (-.045, .06, .35, .08, .07, .06, .4), (.165, -.090, .265, .062, .055, .062, .7), (.195, -.140, .225, .055, .050, .052, .3), (.115, -.130, .250, .060, .042, .045, -.3), (.215, -.040, .255, .050, .070, .058, 0), (.225, -.200, .180, .045, .042, .040, .9), (-.06, -.105, .290, .050, .036, .036, .1), (.175, .075, .27, .07, .06, .06, .3), (.260, -.110, .180, .040, .050, .036, .2), (.03, -.045, .37, .06, .05, .05, .6), (.20, -.255, .155, .036, .030, .030, .4)): rock(m, r, *uv(u, v), z, a, b, c, t + OA, .74)
    statue(m, *uv(-.005, .012), r)
    # ---- 两片小屋 ----
    walls = ['wall', 'wall', 'wall2', 'wall', 'wallo', 'wall2', 'wallb']; done = []
    LANE = [(-.362, -.735), (-.352, -.665), (-.345, -.545), (-.235, -.405), (-.155, -.305), (-.125, -.245)]
    lit = {('w', 2), ('w', 9), ('w', 13), ('e', 4), ('e', 8)}
    for tag, S in (('w', WEST), ('e', EAST)):
        for i, (x, y, w, turn) in enumerate(S): a = math.radians((66 if y > -.45 else 74) if tag == 'w' else 104) + r.uniform(-.07, .07) - (math.pi / 2 if turn else 0); wd = 'wallb' if (tag, i) in {('w', 7), ('w', 14), ('e', 7)} else walls[(i * 5 + (tag == 'e')) % 6]; h = .036 * r.uniform(.85, 1.25); cabin(m, x, y, Z(x, y), w, w * .72, h, a, wd, r.uniform(.29, .34) if turn else r.uniform(.40, .47), lit=(tag, i) in lit, chim=i % 4 == 1)
    for (x, y), (p, q) in zip(LANE, LANE[1:]):
        for t in range(4): a, b, c, d = (x + (p - x) * t / 4, y + (q - y) * t / 4, x + (p - x) * (t + 1) / 4, y + (q - y) * (t + 1) / 4); m.beam('lane', (a, b, Z(a, b) - .008), (c, d, Z(c, d) - .008), .024, .0125)
    x, y = uv(-.385, -.240); cabin(m, x, y, Z(x, y), .175, .070, .034, OA - .12, 'wall2', .34, 'shed'); x, y = uv(.455, -.105); cabin(m, x, y, Z(x, y), .165, .084, .036, OA, 'wall2', .34, 'shed')
    # ---- 树：贴着屋子，两片村子各一些，丘的东坡一小丛 ----
    for x, y in ((-.560, -.48), (-.555, -.60), (-.455, -.50), (-.46, -.37), (-.36, -.375), (-.35, -.27), (-.255, -.285), (-.245, -.405), (-.34, -.52), (-.24, -.53), (-.14, -.40), (-.05, -.33), (-.035, -.45), (-.125, -.50), (-.33, -.67), (-.21, -.66), (-.03, -.62), (.05, -.64), (-.48, -.64), (.46, -.43), (.54, -.43), (.53, -.32), (.62, -.30), (.70, -.275), (.735, -.09), (.64, -.09), (.38, -.52), (.735, .12), (.76, .15), (.70, .16), (.78, .20), (.725, .215), (.36, .32), (.40, .31)): pine(m, r, x, y, Z(x, y), r.uniform(.056, .092))
    # ---- 低桥：贴着冰面，一排短桩，一道单轨；尽头正接主笔的铁路 ----
    A, B = (.80, -.005), (1.56, -.142); D = lambda t, o=0: (A[0] + (B[0] - A[0]) * t - (B[1] - A[1]) * o / .772, A[1] + (B[1] - A[1]) * t + (B[0] - A[0]) * o / .772); q = 14
    m.beam('deck', (*D(0), .034), (*D(1), .030), .052, .014); m.beam('rail', (*D(0), .048), (*D(1), .044), .010, .008)
    for i in range(q + 1):
        t = i / q
        for o in (-.018, .018): m.box('deck', *D(t, o), -.2, .013, .013, .236)
        if i < q:
            for o in (-.0205, .0205): s = r.uniform(.45, .95); m.beam('snow', (*D(t + .04 / q, o), .047), (*D(t + s / q, o), .047), .010, .006)

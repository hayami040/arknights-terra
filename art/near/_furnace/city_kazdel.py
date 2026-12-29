"""卡兹戴尔移动城市。照官方图 Avg_49_i02（城墙上往里看）和两张街景搭：履带底盘 → 管道堆成的城墙，长满往外斜的黑源石刺 → 一层摞一层、往中间堆高的锈铁方盒子楼 → 尖桩墙 → 厂房和烟囱 → 正中上粗下细、横缝透火、伸着长刺的魂灵熔炉。"""
from citykit import *
MAT = {'under': ('#171017', 1, 0), 'wheel': ('#84543a', 1, 0), 'skirt': ('#2c1e1d', 1, 0),
       'wall': ('#33231f', .9, 0), 'plate': ('#573a2e', 1, 0), 'pipe': ('#6a4535', 1, 0), 'pipe2': ('#86502f', 1, 0), 'pipe3': ('#463434', 1, 0), 'walk': ('#2e1c17', 1, 0), 'edge': ('#643a25', 1, 0),
       'stone': ('#130d10', 1, 0), 'stone2': ('#1f171a', 1, 0), 'stone3': ('#0c080b', 1, 0), 'ember': ('#c8441a', .8, .9),
       'street': ('#1d1516', 1, 0), 'soil': ('#2e2020', 1, 0),
       'wa': ('#4a332d', 1, 0), 'wb': ('#5e3c2d', 1, 0), 'wc': ('#352524', 1, 0), 'wd': ('#785645', 1, 0), 'ink': ('#140e12', 1, 0), 'bar': ('#6a4836', .95, 0), 'bard': ('#231b1e', .95, 0),
       'r1': ('#5c2b19', 1, 0), 'r2': ('#442217', 1, 0), 'r3': ('#7c472d', 1, 0), 'r4': ('#2e2427', 1, 0), 'r5': ('#38201b', 1, 0), 'r6': ('#57483f', 1, 0), 'newtin': ('#86593c', 1, 0), 'cloth': ('#7c1f1c', .95, .03),
       'iron': ('#0e090b', 1, 0), 'iron2': ('#191112', 1, 0), 'iron3': ('#2e1812', 1, 0), 'hotiron': ('#4a190c', .9, .30), 'core': ('#1a0b09', 1, .05), 'throat': ('#2c0f08', .95, .10),
       'slit': ('#e6591c', .8, 1.7), 'slit2': ('#c93a14', .8, 1.2), 'slit3': ('#8a2410', .8, .7), 'hot': ('#ffa24e', .8, 2.3),
       'm0': ('#1e0a08', .95, .10), 'm1': ('#54170b', 1, .40), 'm2': ('#9c3010', 1, .65), 'm3': ('#cc4a18', 1, .85), 'm4': ('#ee7a30', 1, 1.2), 'm5': ('#ffd48c', 1, 2.3),
       'glow': ('#ffb45a', .8, 1.4), 'bone': ('#cdbfa8', .9, .02), 'bone2': ('#877868', .9, 0), 'red': ('#8c3022', .85, 0), 'pale': ('#a08e80', .85, 0), 'ochre': ('#6e5228', .95, 0)}
R3 = math.radians; SY = .93
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))
lerp = lambda a, b, t: a + (b - a) * t
pol = lambda d, r, z=None: (r * math.cos(R3(d)), r * math.sin(R3(d))) + (() if z is None else (z,))
wave = lambda x, y, s=0: .5 + .25 * (math.sin(x * 9 + y * 5 + s) + math.sin(y * 11 - x * 7 + s * 2.3))

# ---------- 推近用的火面 ----------
STOP = (.0058, .0167)                      # 镜头最后停在火面上哪一点（城的坐标），和 push.json 的 end 是同一点
STEPS = 28; FIRE = [(0, '#1e0a08', .10), (.18, '#54170b', .40), (.38, '#9c3010', .65), (.57, '#cc4a18', .85), (.76, '#ee7a30', 1.2), (.94, '#ffd48c', 2.3)]; CALM = .80
def _heat_colour(q):
    a = max(i for i, f in enumerate(FIRE) if f[0] <= max(q, 0)); b = min(a + 1, len(FIRE) - 1); t = 0 if a == b else min(1, (q - FIRE[a][0]) / (FIRE[b][0] - FIRE[a][0])); h = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(h(FIRE[a][1]), h(FIRE[b][1]))), FIRE[a][2] + (FIRE[b][2] - FIRE[a][2]) * t
MAT.update({f'q{i}': (_heat_colour(i / (STEPS - 1))[0], 1, _heat_colour(i / (STEPS - 1))[1]) for i in range(STEPS)})
def fire_top(m, heat, RM, ZM, nr=130, na=360):
    """火面：冷热照近景原来的算法，只是分得细、过渡匀；镜头停的那一圈收成同一种火色"""
    for i in range(nr):
        for j in range(na):
            c = [(RM * (i + e) / nr * math.cos((j + g) * 2 * math.pi / na), RM * (i + e) / nr * math.sin((j + g) * 2 * math.pi / na), ZM) for e, g in ((0, 0), (1, 0), (1, 1), (0, 1))]; x, y = sum(p[0] for p in c) / 4, sum(p[1] for p in c) / 4
            q = heat(x, y) + .05 * (wave(x * 40, y * 37, 1) - .5) + .035 * (wave(x * 95, y * 88, 4) - .5); d = math.hypot(x - STOP[0], y - STOP[1]); t = sm(.046, .085, d); q = CALM + (q - CALM) * t; m.add(f'q{max(0, min(STEPS - 1, round(q * (STEPS - 1))))}', c, [(0, 1, 2, 3)] if i else [(1, 2, 3)])

# ---------- 造型函数 ----------
def norm(a): l = math.sqrt(sum(q * q for q in a)) or 1; return tuple(q / l for q in a)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def rod(m, k, p, q, r, r1=None, n=5):
    """空间里任意两点之间的一根管子，可以一头粗一头细"""
    r1 = r if r1 is None else r1; w = norm((q[0] - p[0], q[1] - p[1], q[2] - p[2])); u = norm(cross(w, (0, 0, 1))) if abs(w[2]) < .99 else (1, 0, 0); v = cross(w, u); C = [(math.cos((i + .5) * 2 * math.pi / n), math.sin((i + .5) * 2 * math.pi / n)) for i in range(n)]
    m.add(k, [tuple(o[j] + e * (c * u[j] + s * v[j]) for j in range(3)) for o, e in ((p, r), (q, r1)) for c, s in C], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n)), tuple(range(n))[::-1]])
def line(m, k, P, r, r1=None, n=5):
    r1 = r if r1 is None else r1; c = len(P) - 1
    for i in range(c): rod(m, k, P[i], P[i + 1], lerp(r, r1, i / c), lerp(r, r1, (i + 1) / c), n)
def lathe(m, k, prof, n=24, x=0, y=0, a=0, cap=True):
    """转一圈的体块：prof 是从下到上的 (半径, 高)"""
    v = [(x + r * math.cos(a + i * 2 * math.pi / n), y + r * math.sin(a + i * 2 * math.pi / n), z) for r, z in prof for i in range(n)]; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    m.add(k, v, f + ([tuple(range((len(prof) - 1) * n, len(prof) * n))] if cap else []))
def band(m, k, r0, r1, z0, z1, a0, a1, r1t=None, step=9, zo=None):
    """一段弧形的板：里半径 r0、外半径 r1（上沿可以是 r1t，外沿的高可以另给 zo）、从 a0 到 a1 度"""
    n = max(1, math.ceil((a1 - a0) / step)); r1t = r1t or r1; v = []
    for i in range(n + 1): c, s = math.cos(R3(a0 + (a1 - a0) * i / n)), math.sin(R3(a0 + (a1 - a0) * i / n)); v += [(r0 * c, r0 * s, z0), (r1 * c, r1 * s, z0), (r1t * c, r1t * s, z1 if zo is None else zo), (r0 * c, r0 * s, z1)]
    f = [(0, 1, 2, 3), (4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n)]
    for i in range(n): b = 4 * i; f += [(b + 1, b + 5, b + 6, b + 2), (b + 2, b + 6, b + 7, b + 3), (b, b + 4, b + 5, b + 1), (b + 3, b + 7, b + 4, b)]
    m.add(k, v, f)
def quad(m, k, x, y, z, w, h, n):
    """贴在墙上的一块：n 是墙的外法线"""
    tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
KN = [[(-.10, -.10, -.32, .32, 1, .05), (.26, .16, -.5, .5, 1, .08), (.68, .56, -.44, .36, .8, .02), (1, 1, -.14, -.14, .0, -.14)],                  # 刀尖
      [(-.10, -.10, -.36, .36, 1, -.05), (.30, .22, -.5, .5, 1, -.08), (.78, .90, -.46, .44, .85, -.05), (.92, 1.0, -.12, .26, .35, .10)],            # 斜切的宽板
      [(-.10, -.10, -.42, .42, 1, .0), (.36, .30, -.46, .40, .9, -.05), (.74, .68, -.32, .16, .6, -.10), (1, 1, -.34, -.34, .0, -.34)]]                 # 细长带弯
def blade(m, r, p, az, tilt, L, w, t, tw=0, kind=0, ks=('stone', 'stone2')):
    """一片源石刺：扁宽的石板，两面各有一道棱，朝 az 方向倒 tilt 度"""
    a = (math.cos(R3(az)) * math.sin(R3(tilt)), math.sin(R3(az)) * math.sin(R3(tilt)), math.cos(R3(tilt))); u0 = (-math.sin(R3(az)), math.cos(R3(az)), 0); v0 = cross(a, u0); c, s = math.cos(R3(tw)), math.sin(R3(tw)); u = tuple(c * i + s * j for i, j in zip(u0, v0)); v = cross(a, u); V = []; fl = r.choice((-1, 1))
    P = lambda s, x, y: tuple(p[i] + a[i] * s * L + u[i] * x * w * fl + v[i] * y * t for i in range(3))
    for sl, sr, xl, xr, th, rx in KN[kind]: V += [P(sl, xl, 0), P((sl + sr) / 2, rx, -.5 * th), P(sr, xr, 0), P((sl + sr) / 2, rx, .5 * th)]
    n = len(KN[kind]) - 1; F = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n) for j in range(4)]
    m.add(ks[0], V, [f for i, f in enumerate(F) if i % 4 in (0, 3)] + [(4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]); m.add(ks[1], V, [f for i, f in enumerate(F) if i % 4 in (1, 2)]); return a, u, v
def thorn(m, k, p, az, tilt, L, w):
    """小刺：四棱，根粗尖细"""
    a = (math.cos(R3(az)) * math.sin(R3(tilt)), math.sin(R3(az)) * math.sin(R3(tilt)), math.cos(R3(tilt))); u = (-math.sin(R3(az)), math.cos(R3(az)), 0); v = cross(a, u); q = [tuple(p[i] - a[i] * L * .06 + u[i] * x * w / 2 + v[i] * y * w / 2 for i in range(3)) for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))]
    m.add(k, q + [tuple(p[i] + a[i] * L for i in range(3))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
def inset(P, t):
    n = len(P); L = []; o = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y); L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k if abs(k) > 1e-6 else 0; o.append((x + a * s, y + b * s) if abs(k) > 1e-6 else (u, v))
    return o
def edges(P): return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def ray(P, d):
    """从城心朝 d 度走，碰到多边形的那点有多远"""
    c, s = math.cos(R3(d)), math.sin(R3(d)); b = 9
    for (x, y), (X, Y) in edges(P):
        k = c * (Y - y) - s * (X - x)
        if abs(k) > 1e-9: t = (x * (Y - y) - y * (X - x)) / k; q = (x * s - y * c) / k; b = t if t > 0 and -1e-6 <= q <= 1 + 1e-6 and t < b else b
    return b

# ---------- 平面 ----------
def outline():
    r = random.Random(5); o = []
    for i in range(14): a = -90 + (i + .5) * 360 / 14 + (r.uniform(-3, 3) if 0 < i < 13 else 0); q = .935 * r.uniform(.975, 1.025); o.append((q * math.cos(R3(a)), q * SY * math.sin(R3(a))))
    return o
O = outline(); TW = .095; I = inset(O, TW)                                                        # 城墙外沿、墙的厚度、墙里沿
rho = lambda x, y: math.hypot(x, y / SY)
wtop = lambda y: lerp(.222, .262, sm(-.75, .5, y))                                                  # 南墙矮一点，城才露得出来
zb = lambda x, y: round(lerp(.166, .112, sm(.36, .82, rho(x, y))) / .006) * .006                       # 街区的地坪，往炉脚一级级抬高
def pt(f, d):
    """街区用的坐标：f 从城心 0 到城墙里沿 1；靠外跟着城墙的折线走，靠里是圆的"""
    c, s = math.cos(R3(d)), math.sin(R3(d)); e = .86 / math.hypot(c, s / SY); q = f * lerp(e, ray(I, d), sm(.45, .95, f)); return q * c, q * s
NODES = [pt(f, d) for f, d in ((.62, -122), (.80, -66), (.60, -28), (.80, 10), (.70, 152), (.66, 46))]      # 六座节点炉
TREE = (.135, -.505); SCAF = [pt(f, d) for f, d in ((.80, -104), (.72, -152), (.86, -38), (.58, 172))]          # 枯枝、在盖的房子
TOWERS = [(*pt(.76, -138), .31, 'red', 'pale'), (*pt(.66, -84), .29, 'ochre', 'ochre'), (*pt(.70, -14), .33, 'ochre', 'iron3')]
HOLES = [(*p, .066) for p in NODES] + [(*TREE, .048)] + [(*p, .050) for p in SCAF] + [(t[0], t[1], .022) for t in TOWERS]

# ---------- 房子 ----------
class F:
    """一块街区自己的坐标：u 沿街，v 往里"""
    def __init__(s, o, a): s.o, s.a, s.c, s.s = o, a, math.cos(a), math.sin(a)
    def __call__(s, u, v): return s.o[0] + u * s.c - v * s.s, s.o[1] + u * s.s + v * s.c
    def inv(s, p): x, y = p[0] - s.o[0], p[1] - s.o[1]; return x * s.c + y * s.s, -x * s.s + y * s.c
def facade(m, r, x, y, z, w, d, h, a, lit=1.0):
    """看得见的墙面：竖条窗栅、波纹铁皮、小窗"""
    for i in range(4):
        b = a + i * math.pi / 2; nx, ny = math.sin(b), -math.cos(b); W, D = (w, d) if i % 2 == 0 else (d, w)
        if ny > -.12 or W < .016: continue
        P = lambda s, e: (x + nx * (D / 2 + e) - ny * s, y + ny * (D / 2 + e) + nx * s); q = r.random(); n = (nx, ny)
        if q < .44 and W > .024:                                                                  # 窗栅：凹进去的黑，外面一排竖条
            g = W * r.uniform(.62, .84); o = r.uniform(-.4, .4) * (W - g); c = max(2, round(g / .0125)); H = h * r.uniform(.42, .62); zz = z + h * r.uniform(.2, .34); quad(m, 'ink', *P(o, .0008), zz, g, H, n)
            for j in range(c + 1): quad(m, 'bar', *P(o + (j / c - .5) * g, .0022), zz - .001, .0048, H + .002, n)
            if r.random() < .10 * lit: quad(m, 'glow', *P(o + r.uniform(-.3, .3) * g, .0014), zz + H * .1, .0085, H * .7, n)
        elif q < .66:                                                                            # 波纹铁皮
            c = max(2, round(W / .0145)); k = r.choice(('bar', 'bard', 'bard'))
            for j in range(c): quad(m, k, *P(((j + .5) / c - .5) * W, .0010), z + .001, W / c * .42, h - .002, n)
        else:                                                                                   # 几个黑窗洞
            c = max(1, int(W / .021))
            for j in range(c):
                if r.random() < .8: quad(m, 'glow' if r.random() < .055 * lit else 'ink', *P(((j + .5) / c - .5) * W, .0010), z + h * .30, .0090, min(.012, h * .42), n)
def clutter(m, r, f, u, v, z, w, d, k):
    """屋顶：一圈亮边里面深一档，上面补丁、水箱、机房、短刺"""
    a = f.a
    if min(w, d) > .020 and r.random() < .55: m.box({'r1': 'r2', 'r2': 'r5', 'r3': 'r1', 'r4': 'street', 'r5': 'r4', 'r6': 'r4'}[k], *f(u, v), z, w - .010, d - .010, .0010, a)
    if min(w, d) > .026:
        for _ in range(r.choice((0, 1, 1, 2))): pw, pd = r.uniform(.25, .55) * w, r.uniform(.3, .6) * d; m.box(r.choice(('r1', 'r3', 'r4', 'r2', 'r1')), *f(u + r.uniform(-.5, .5) * (w - pw) * .8, v + r.uniform(-.5, .5) * (d - pd) * .8), z, pw, pd, .0026, a)
    q = r.random()
    if q < .30: s = r.uniform(.010, .017); m.box(r.choice(('wb', 'wd', 'iron3')), *f(u + r.uniform(-.3, .3) * w, v + r.uniform(-.1, .35) * d), z, s * 1.2, s, r.uniform(.010, .018), a)
    elif q < .40 and w > .024: x, y = f(u + r.uniform(-.3, .3) * w, v + .2 * d); m.prism(r.choice(('pipe2', 'iron3', 'pipe')), poly(7, .0085, 0, x, y), z, z + .019); m.prism('iron2', poly(7, .0095, 0, x, y), z + .019, z + .0215)
    if r.random() < .115:
        c = 3 if w > .05 and r.random() < .5 else 1; L = r.uniform(.045, .085); g = r.uniform(-.35, .35) * w
        for i in range(c): x, y = f(u + (g if c == 1 else (i - 1) * w * .33), v + d * .38); thorn(m, 'stone2', (x, y, z - .003), math.degrees(a) + 90, r.uniform(-6, 12), L * (1 if c == 1 else .7), .0125)
def roofkind(r, x, y): q = wave(x * .8, y * .8, 1.4) + r.uniform(-.17, .17); q = r.random() if r.random() < .16 else q; return 'r3' if q > .88 else 'r1' if q > .60 else 'r2' if q > .43 else 'r5' if q > .33 else 'r6' if q > .29 else 'r4'
def stack(m, r, f, u, v, z, w, d, H, lit=1.0, lv=0):
    """一层摞一层：每层一个盒子加一块探出来的平顶板，上层缩一点、挑出来一点，或者分成两摊"""
    h = min(H, r.uniform(.026, .040) if w > .045 else r.uniform(.034, .052)); h = H if H - h < .017 else h; x, y = f(u, v); m.box(r.choices(('wa', 'wb', 'wc', 'wd'), (4, 3.2, 2.2, 1.1))[0], x, y, z, w, d, h, f.a); facade(m, r, x, y, z, w, d, h, f.a, lit)
    
    if w > .034 and h > .024 and r.random() < .42:
        b = min((f.a + i * math.pi / 2 for i in range(4)), key=lambda b: -math.cos(b)); i = round((b - f.a) / (math.pi / 2)); W, D = (w, d) if i % 2 == 0 else (d, w); g = r.uniform(.009, .015); q = r.uniform(.5, 1.0) * W; o = r.uniform(-.5, .5) * (W - q); nx, ny = math.sin(b), -math.cos(b); m.box(r.choice(('r1', 'r2', 'r5', 'r3', 'r4')), x + nx * (D / 2 + g / 2) - ny * o, y + ny * (D / 2 + g / 2) + nx * o, z + h * r.uniform(.55, .8), q, g, .0035, b)
    e = r.uniform(.0012, .0026) if w < .045 else r.uniform(.0025, .0055); k = roofkind(r, x, y); s = r.choice((0, 0, -.003, .003)); m.box(k, *f(u + s, v), z + h, w + 2 * e, d + 2 * e, .0048, f.a); z += h + .0048; H -= h
    if H < .015 or min(w, d) < .017: clutter(m, r, f, u, v, z, w, d, k); return
    if w > .046 and r.random() < .78:
        c = r.uniform(.36, .64); g = .003
        for sg, W in ((-1, w * c), (1, w * (1 - c))):
            D = d * r.uniform(.58, .96); q = r.uniform(.45, 1.12) * H; uu = u + sg * (w - W) / 2; vv = v + r.choice((-1, 0, 1, 1)) * (d - D) / 2
            if q > .013 and r.random() < .9: stack(m, r, f, uu, vv, z, W - g, D, q, lit, lv + 1)
            else: clutter(m, r, f, uu, vv, z, W - .006, D, k)
    else: W, D = (w * r.choice((1.05, .98, .9, .62)), d * r.uniform(.80, .98)) if w < .046 else (w * (1.05 if r.random() < .25 else r.uniform(.66, .97)), d * r.uniform(.62, .97)); stack(m, r, f, u + r.choice((-1, 0, 1)) * (w - W) / 2, v + r.choice((-1, 0, 1, 1)) * (d - D) / 2, z, W, D, H, lit, lv + 1)
def quarter(m, r, P, big):
    """一块街区：先摆大楼，再沿街排中的、小的，朝向都跟着街"""
    a = math.atan2(P[2][1] - P[1][1], P[2][0] - P[1][0]); f = F(((P[0][0] + P[2][0]) / 2, (P[0][1] + P[2][1]) / 2), a); Q = [f.inv(p) for p in P]; U, V = [q[0] for q in Q], [q[1] for q in Q]; cx, cy = f.o; z = zb(cx, cy); m.prism('soil', P, .04, z); R = []
    hz = lerp(.160, .082, sm(.38, .84, rho(cx, cy))); lit = 1.2 if cy < 0 else .55
    def ok(u, v, w, d):
        if any(abs(u - A) < (w + B) / 2 + .0035 and abs(v - C) < (d + D) / 2 + .0035 for A, C, B, D in R): return False
        if not all(inside((u + i * w / 2, v + j * d / 2), Q) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))): return False
        x, y = f(u, v); return not any(math.hypot(x - X, y - Y) < q + min(w, d) * .45 for X, Y, q in HOLES)
    if big > 1 and rho(cx, cy) < .66:                                                            # 靠炉脚几栋最大的
        for _ in range(12):
            w, d = r.uniform(.105, .135), r.uniform(.066, .078); u, v = r.uniform(min(U), max(U)), r.uniform(min(V), max(V))
            if ok(u, v, w, d): R.append((u, v, w, d)); stack(m, r, f, u, v, z, w, d, hz * r.uniform(1.25, 1.5), lit); break
    for i in range(big * 6):
        w, d = (r.uniform(.070, .105), r.uniform(.050, .074)) if r.random() < .6 else (r.uniform(.11, .165), r.uniform(.036, .048)); u, v = r.uniform(min(U), max(U)), r.uniform(min(V), max(V))
        if len(R) < big and ok(u, v, w, d): R.append((u, v, w, d)); stack(m, r, f, u, v, z, w, d, hz * r.uniform(1.05, 1.42), lit)
    for D, W, c, hh in ((.044, (.042, .062), .75, (.70, 1.12)), (.029, (.024, .040), .95, (.42, .85)), (.019, (.017, .026), .92, (.28, .52)), (.0135, (.012, .021), .85, (.14, .30))):
        v = min(V) + D / 2 + .002
        while v < max(V):
            u = min(U) + r.uniform(0, .01)
            while u < max(U):
                w = r.uniform(*W); d = D * r.uniform(.86, 1.0)
                if ok(u + w / 2, v, w, d):
                    if r.random() < c: R.append((u + w / 2, v, w, d)); stack(m, r, f, u + w / 2, v, z, w, d, max(.016, hz * r.uniform(*hh)), lit)
                    u += w + .004
                else: u += .006
            v += D * .5 if D > .03 else D * .34
def town(m):
    r = random.Random(11); m.prism('street', inset(O, .03), .05, .106); mains = [-98, -57, -13, 28, 70, 112, 156, 202, 262]; bigs = 0
    for f0, f1 in ((.430, .524), (.547, .642), (.672, .767), (.790, .882), (.900, .986)):
        for a0, a1 in zip(mains, mains[1:]):
            fm = (f0 + f1) / 2 * .86; n = max(1, round((a1 - a0) * math.pi / 180 * fm / r.uniform(.17, .25))); cut = [a0] + [a0 + (a1 - a0) * (j + r.uniform(-.14, .14)) / n for j in range(1, n)] + [a1]
            for j in range(n): g0, g1 = (.021 if j == 0 else .0065), (.021 if j == n - 1 else .0065); A, B = cut[j] + math.degrees(g0 / fm), cut[j + 1] - math.degrees(g1 / fm); quarter(m, r, [pt(f0, A), pt(f1, A), pt(f1, B), pt(f0, B)], r.choice((1, 1, 2, 2, 3) if f0 < .88 else (0, 1, 1)))

# ---------- 城墙和行走机构 ----------
def bay(m, r, f, L, z0, z1, rich=True):
    """城墙外立面的一段，f 的 u 沿墙、-v 朝外：横管、竖管、钢板、大管口"""
    u = -L / 2 + .006; h = z1 - z0
    T = lambda uu, out, z: (*f(uu, -out), z)
    while u < L / 2 - .03:
        w = min(r.uniform(.060, .125), L / 2 - .006 - u); w = L / 2 - .006 - u if L / 2 - .006 - u - w < .045 else w; q = r.random(); c = u + w / 2; k = r.choice(('pipe', 'pipe2', 'pipe', 'pipe3'))
        if q < .40:                                                                              # 一捆横管，两头弯下去
            n = r.choice((3, 4, 4)); z = z1 - .014
            for i in range(n):
                e = h / n * .44 * r.uniform(.72, 1.0); k = r.choice(('pipe', 'pipe2', 'pipe3', 'pipe')); zz = z0 + h * (i + .5) / n; o = .010 + r.uniform(0, .008); rod(m, k, T(u - .004, o, zz), T(u + w + .004, o, zz), e, None, 6)
                if r.random() < .55: s = u + r.uniform(.15, .85) * w; rod(m, 'edge' if r.random() < .4 else 'pipe3', T(s - .004, o, zz), T(s + .004, o, zz), e * 1.28, None, 6)
        elif q < .66:                                                                            # 一捆竖管
            n = max(3, round(w / .021))
            for i in range(n):
                e = w / n * .42 * r.uniform(.75, 1.05); s = u + w * (i + .5) / n; o = .010 + r.uniform(0, .008); t = z1 - (r.uniform(.0, .03) if r.random() < .6 else r.uniform(.03, .06)); rod(m, r.choice(('pipe', 'pipe2', 'pipe3', 'pipe')), T(s, o, z0 - .012), T(s, o, t), e, None, 6)
                if r.random() < .5: t = r.uniform(z0 + .02, z1 - .03); rod(m, 'pipe3', T(s, o, t), T(s, o, t + .007), e * 1.3, None, 6)
        elif q < .86 or w < .07:                                                                    # 钢板加肋
            m.box(r.choice(('plate', 'plate', 'r2', 'r5')), *f(c, -.007), z0, w - .006, .016, h * r.uniform(.84, 1.0), f.a)
            for i in range(max(2, round(w / .024)) + 1): m.box('pipe3', *f(u + .006 + (w - .012) * i / max(2, round(w / .024)), -.016), z0, .0055, .008, h * .9, f.a)
            if rich: quad(m, 'ink', *f(c, -.0165), z0 + h * .35, w * .5, h * .22, (math.sin(f.a), -math.cos(f.a)))
        elif r.random() < .45:                                                                     # 大管口
            z = z0 + h * .5; e = h * .34; m.box('plate', *f(c, -.004), z0, w - .006, .012, h * .95, f.a); rod(m, 'pipe', T(c, .0, z), T(c, .034, z), e, None, 10); rod(m, 'pipe2', T(c, .030, z), T(c, .036, z), e * 1.12, None, 10); rod(m, 'ink', T(c, .030, z), T(c, .0368, z), e * .84, None, 10); [rod(m, 'pipe3', T(c + g * e, .037, z - e * .7), T(c + g * e, .037, z + e * .7), .0032, None, 4) for g in (-.4, 0, .4)]; [rod(m, 'pipe', T(c + g * (w / 2 - .012), .010, z0), T(c + g * (w / 2 - .012), .010, z1 - .008), .0085, None, 6) for g in (-1, 1)]
        else: m.box('wc', *f(c, -.003), z0, w - .006, .010, h * .96, f.a); [rod(m, 'pipe2', T(u + .008, .012, z0 + h * a), T(u + w - .008, .012, z0 + h * b), .0055, None, 5) for a, b in ((.1, .9), (.9, .1))]; rich and r.random() < .7 and quad(m, 'glow', *f(c, -.019), z0 + h * .72, .0085, .0085, (math.sin(f.a), -math.cos(f.a)))      # 斜撑和一盏灯
        u += w
        if u < L / 2 - .03: m.box('skirt', *f(u, -.010), z0 - .02, .014, .034, h + .030, f.a); m.box('edge', *f(u, -.010), z1 + .010, .016, .036, .004, f.a)
        u += .004
def track(m, r, x, y, L, h, d):
    """一组履带：两头圆的长条，外面一圈亮一点的履带板，里面黑，一排轮子；城朝西走，履带都顺着东西向"""
    R = h / 2; ring = lambda e: [(x - L / 2 + R + (R - e) * math.cos(R3(a)), R + (R - e) * math.sin(R3(a))) for a in range(90, 271, 30)] + [(x + L / 2 - R + (R - e) * math.cos(R3(a)), R + (R - e) * math.sin(R3(a))) for a in range(-90, 91, 30)]; q, g = ring(0), ring(.013); n = len(q); y0, y1 = y - d / 2, y + d / 2
    m.add('plate', [(X, y0, Z - .006) for X, Z in q] + [(X, y1, Z - .006) for X, Z in q] + [(X, y0, Z - .006) for X, Z in g], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(i, (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)]); m.add('under', [(X, y0 + .005, Z - .006) for X, Z in g], [tuple(range(n))])
    c = max(3, round((L - .05) / .030)); e = min(.0125, (L - .05) / (c - 1) * .44)
    for i in range(c): X = x + (i / (c - 1) - .5) * (L - .058); rod(m, 'wheel', (X, y0 + .006, .024), (X, y0 - .003, .024), e, None, 8)
    for i in range(c - 1): X = x + ((i + .5) / (c - 1) - .5) * (L - .058); rod(m, 'pipe3', (X, y0 + .006, h - .030), (X, y0 - .001, h - .030), .0075, None, 7)
    m.box('pipe', x, y0 + .002, h * .42, L * .56, .008, .012)
    for i in range(round(L / .022)): m.box('skirt', x + ((i + .5) / round(L / .022) - .5) * (L - h * .7), y0 - .0005, h - .012, .008, .010, .009)
    for s in (-1, 1): m.box('skirt', x + s * L * .22, y, h * .6, .030, d * .7, .06)
def ramparts(m):
    r = random.Random(23); m.prism('under', inset(O, .085), -.3, .10); m.prism('skirt', O, .088, .108); m.prism('edge', inset(O, -.006), .100, .106); n = len(O)
    for i, (p, q) in enumerate(edges(O)):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); f = F(c, a); nx, ny = math.sin(a), -math.cos(a); top = wtop(c[1]) + r.uniform(-.008, .008); j = (i + 1) % n; W = [p, q, I[j], I[i]]; m.prism('wall', inset(W, .0005), .05, top); m.prism('walk', inset(W, .006), top - .002, top + .002)
        for s, k in ((-.004, 'edge'), (-TW + .006, 'edge')): m.beam(k, (*f(-L / 2 * (1 + s * .2), -s), top), (*f(L / 2 * (1 + s * .2), -s), top), .010, .010)                 # 墙头里外两道亮边
        if ny < .35: bay(m, r, f, L, .110, top - .004, True)
        if ny > -.35: g = F(((I[i][0] + I[j][0]) / 2, (I[i][1] + I[j][1]) / 2), a + math.pi); bay(m, r, g, L - .10, .110, top - .004, False)                                    # 北面城墙的里侧，正对着炉火和观众
        m.box('skirt', *f(L / 2, TW * .5), .06, .040, TW + .035, top - .035, a + (math.atan2(O[(j + 1) % n][1] - q[1], O[(j + 1) % n][0] - q[0]) - a + math.pi) % (2 * math.pi) / 2 - math.pi / 2);
        for _ in range(3):                                                                       # 墙头上的管子和小屋
            u = r.uniform(-.42, .42) * L; v = r.uniform(.3, .7) * TW
            if r.random() < .6: w = r.uniform(.035, .06); m.box(r.choice(('wa', 'wb', 'r2')), *f(u, v), top, w, .030, .024, a); k = r.choice(('r2', 'r5', 'r4', 'r1')); m.box(k, *f(u, v), top + .024, w + .006, .035, .004, a); m.box(r.choice(('wb', 'r4', 'r1')), *f(u + w * r.uniform(-.2, .2), v + .004), top + .028, w * r.uniform(.3, .5), .016, .010, a); ny < 0 and r.random() < .6 and quad(m, 'glow', *f(u + r.uniform(-.3, .3) * w, v - .0158), top + .007, .009, .009, (nx, ny))
        u0 = r.uniform(-.4, 0) * L; rod(m, 'pipe', (*f(u0, TW * .28), top + .010), (*f(u0 + L * .45, TW * .28), top + .010), .008, None, 6)
        if ny > .55: continue
        if abs(math.cos(a)) > .60:                                                                 # 南面和斜面：履带沿墙一组组排开
            u = -L / 2 + .06
            while u < L / 2 - .05: w = r.uniform(.145, .195); x, y = f(u + w / 2, .012); track(m, r, x, y, w, .108, .080); u += w * 1.02 / max(abs(math.cos(a)), .6) + r.uniform(.030, .065)
        else:
            u = -L / 2 + .05
            while u < L / 2 - .03: x, y = f(u, .030); track(m, r, x, y, r.uniform(.14, .17), .108, .070); u += .135

# ---------- 源石刺 ----------
def shards(m):
    r = random.Random(31); KS = (('stone', 'stone2'), ('stone2', 'stone'), ('stone3', 'stone2'))
    def big(d, f, lean, tilt, L, w, kind, tw=None): x, y = pt(f, d); z = wtop(y) - .03 if f > 1.0 else .12; a, u, v = blade(m, r, (x, y, z), lean, tilt, L, w, w * .30, r.uniform(-28, 28) if tw is None else tw, kind, r.choice(KS)); return (x, y, z), a, u, v
    S = [(-174, 0, 44, .42, .100, 1), (-165, -14, 58, .38, .078, 0), (-156, 10, 34, .36, .066, 2), (-146, -34, 60, .32, .074, 1),            # 西南一丛
         (-130, -54, 46, .36, .088, 0), (-123, -40, 60, .29, .062, 1), (-116, -72, 32, .28, .056, 2), (-101, -78, 46, .26, .060, 0),          # 南偏西
         (-72, 74, 42, .27, .062, 1), (-60, 58, 42, .35, .084, 1), (-53, 44, 58, .36, .076, 0), (-46, 66, 32, .27, .054, 2),                  # 南偏东
         (-24, 24, 60, .34, .080, 1), (-15, 10, 44, .43, .104, 0), (-6, -6, 32, .37, .068, 2), (3, 8, 56, .36, .086, 1),                    # 东
         (28, 0, 40, .42, .090, 0), (36, 12, 52, .36, .080, 1), (62, 10, 38, .36, .070, 0), (69, -20, 48, .38, .090, 1), (77, 6, 26, .30, .052, 2),
         (104, 8, 36, .38, .080, 1), (112, -8, 48, .40, .086, 0), (138, 6, 44, .44, .100, 1), (146, -14, 32, .36, .064, 2), (153, 10, 56, .36, .078, 0), (172, 0, 54, .34, .076, 0)]
    for i, (d, o, t, L, w, k) in enumerate(S):
        (x, y, z), a, u, v = big(d, r.uniform(1.03, 1.09), d + o, t + r.uniform(-4, 4), L * r.uniform(.94, 1.04), w * r.uniform(.98, 1.14), k)
        for _ in range(r.choice((3, 4, 5))):                                                      # 大刺脚下一丛中的、小的
            q = r.uniform(-.06, .06), r.uniform(-.05, .05); X, Y = x + q[0], y + q[1]
            if r.random() < .5: L2 = r.uniform(.15, .25); blade(m, r, (X, Y, z), d + o * .6 + r.uniform(-38, 38), r.uniform(24, 62), L2, L2 * r.uniform(.17, .25), .013, r.uniform(-30, 30), r.randrange(3), r.choice(KS))
            else: thorn(m, r.choice(('stone', 'stone2')), (X, Y, z + .02), d + o + r.uniform(-50, 50), r.uniform(15, 70), r.uniform(.08, .16), r.uniform(.018, .030))
        if i in (0, 9, 12): rod(m, 'ember', tuple(p + a[j] * L * .16 + u[j] * w * .16 - v[j] * w * .16 for j, p in enumerate((x, y, z))), tuple(p + a[j] * L * .50 + u[j] * w * .10 - v[j] * w * .155 for j, p in enumerate((x, y, z))), .0034, .001, 4)
    for d, o, t, L, w, k in ((184, 4, 40, .36, .080, 1), (170, -6, 28, .40, .076, 0), (-168, -16, 50, .30, .062, 0), (-6, 4, 36, .40, .084, 1), (6, 6, 24, .38, .070, 0), (-18, 16, 50, .32, .060, 2), (40, 0, 30, .36, .076, 1), (150, 4, 32, .38, .080, 1), (104, 0, 26, .36, .070, 0), (82, 0, 34, .34, .070, 1)): big(d, .335, d + o, t, L, w, k)     # 炉脚边的大刺，从尖桩墙后面冒出来
    d = -180.
    while d < 180:                                                                             # 墙头里外、墙身外面的小刺，有疏有密
        q = wave(math.cos(R3(d)) * 2, math.sin(R3(d)) * 2, 4); s = r.random()
        if s < .42 + q * .6:
            f = r.choice((1.02, 1.095, 1.11, 1.12)); x, y = pt(f, d); L = r.uniform(.085, .17) * (.7 + .5 * q)
            if r.random() < .3: blade(m, r, (x, y, wtop(y) - .015), d + r.uniform(-40, 40), r.uniform(28, 64), L * 1.15, L * .24, .012, r.uniform(-30, 30), r.randrange(3), r.choice(KS))
            else: thorn(m, r.choice(('stone', 'stone2', 'stone')), (x, y, wtop(y) - .012 if f < 1.118 else wtop(y) - r.uniform(.02, .05)), d + r.uniform(-34, 34), r.uniform(18, 58) if f < 1.118 else r.uniform(60, 85), L, r.uniform(.016, .027))
        d += r.uniform(1.5, 3.6)

# ---------- 尖桩墙、厂房 ----------
def palisade(m):
    r = random.Random(41); P = [(q * math.cos(R3(a)), q * .97 * math.sin(R3(a))) for a, q in ((-90 + (i + .5) * 20, .345 + r.uniform(-.006, .006)) for i in range(18))]; m.prism('street', inset(P, .01), .05, .135)
    for p, q in edges(P):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); f = F(c, a); T = lerp(.395, .430, sm(-.34, .2, c[1])); n = round(L / .0275); m.box('stone3', *f(0, .010), .10, L * 1.02, .012, T - .165, a)
        for i in range(n):
            u = (i + .5 - n / 2) * L / n; t = T + r.uniform(-.010, .010); w = L / n * .90; o = r.choice((0, .003, .006)); s = r.uniform(-.2, .2) * w; X = [(-w / 2, .10), (w / 2, .10), (w / 2, t - .060), (s, t), (-w / 2, t - .060)]
            m.add(r.choices(('stone2', 'pipe3', 'wa', 'iron3'), (5, 4, 2.2, 1.0))[0], [(*f(u + x, -o - .004), z) for x, z in X] + [(*f(u + x, .008), z) for x, z in X], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)])
        for i in range(n):
            if r.random() < .55: u = (i + r.uniform(.3, .7) - n / 2) * L / n; t = r.uniform(.225, .275); x, y = f(u, -.022); w = L / n * .8; m.add(r.choice(('stone', 'stone2', 'iron3')), [(*f(u - w / 2, -.014), .10), (*f(u + w / 2, -.014), .10), (*f(u + w / 2, -.018), t - .04), (*f(u, -.030), t), (*f(u - w / 2, -.018), t - .04)], [(0, 1, 2, 3, 4)])      # 外面矮一排
        for z in (.19, T - .085): m.box('iron3', *f(0, -.010), z, L * .98, .005, .006, a)
def works(m):
    """炉脚的厂房：几排并着的长屋，天窗高起来，屋顶上堆着管子、罐子、风道，外面露着钢架；烟囱口只有一点橙"""
    r = random.Random(47)
    for d, w, dd, H, ch in ((-150, .156, .092, .400, ((-.056, .585), (-.026, .540), (.054, .505))), (-31, .160, .092, .415, ((.050, .600), (.016, .550), (-.058, .500))), (22, .146, .090, .440, ((-.036, .590), (.036, .555))), (62, .130, .084, .430, ((.034, .600),)), (134, .150, .090, .450, ((.046, .565), (.0, .600))), (186, .124, .084, .400, ((-.024, .560), (.036, .520)))):
        f = F(pol(d, .270), R3(d + 90)); z0 = .13; n = 3; W0 = w / n
        for i in range(n):                                                                      # 三排并着的厂房，高矮不一，中间留一道深缝
            u = (i + .5 - n / 2) * W0; h = H + (-.030, .012, -.014)[(i + (d > 0)) % 3]; D = dd * (1, .90, .96)[i]; x, y = f(u, 0); m.box(('wa', 'wc', 'wb')[i], x, y, z0, W0 - .005, D, h - z0, f.a); m.box(('r5', 'r2', 'r4')[(i + int(abs(d))) % 3], x, y, h, W0 - .001, D + .010, .005, f.a)
            m.box('wc', x, y, h + .005, W0 * .42, D * .74, .014, f.a); m.box(('r1', 'r2', 'r1')[i], x, y, h + .019, W0 * .54, D * .80, .004, f.a)              # 高起来的天窗
            for g in (-.30, .30): m.box(r.choice(('wb', 'iron3', 'pipe2')), *f(u + g * W0 * 1.1, r.uniform(-.32, .32) * D), h + .005, .010, r.uniform(.012, .026), r.uniform(.008, .016), f.a)
            for q in range(4):
                b = f.a + q * math.pi / 2; nx, ny = math.sin(b), -math.cos(b); W, E = (W0 - .005, D) if q % 2 == 0 else (D, W0 - .005); c = max(2, round(W / .021))
                if ny > .3 or (q % 2 and i == 1): continue
                for j in range(c + 1): g = (j / c - .5) * W; m.box('iron2', x + nx * E / 2 - ny * g, y + ny * E / 2 + nx * g, z0, .006, .010, h - z0, b)
                for z in (.24, .32): m.box('iron3', x + nx * (E / 2 + .004), y + ny * (E / 2 + .004), z, W, .006, .007, b)
                for j in range(c): g = ((j + .5) / c - .5) * W; quad(m, 'slit2' if r.random() < .16 else 'ink', x + nx * (E / 2 + .001) - ny * g, y + ny * (E / 2 + .001) + nx * g, r.choice((.256, .334)), .010, .040, (nx, ny))
        for u, t in ch:
            v = r.choice((-.026, .022)); X, Y = f(u, v); a = r.uniform(.0105, .0145); lathe(m, 'iron2', [(a * 1.35, H - .03), (a, t - .03), (a, t)], 8, X, Y)
            for z in (H + .05, t - .040, t - .008): lathe(m, 'iron3', [(a * 1.28, z), (a * 1.28, z + .007)], 8, X, Y)
            m.prism('m2', poly(8, a * .72, 0, X, Y), t, t + .0014); m.prism('m4', poly(6, a * .36, 0, X, Y), t, t + .0020)
        for u in (-.36, -.05, .33): p = f(u * w, .012); g = math.hypot(*p); q = (p[0] / g * .165, p[1] / g * .165); z = H + r.uniform(.03, .10); line(m, r.choice(('pipe', 'pipe3', 'iron3')), [(*p, H - .02), (*p, z), (*q, z + r.uniform(-.01, .03))], r.uniform(.0055, .0085), None, 6)      # 接到炉身的管廊
        g = F(f(0, 0), f.a); p, q = f(-w * .46, -dd * .56), f(w * .46, -dd * .56); m.beam('iron3', (*p, H - .055), (*q, H - .055), .007, .006); m.box('iron2', *f(w * .30, dd * .1), H + .02, .018, .018, .030, f.a); m.prism('pipe3', poly(8, .013, 0, *f(-w * .16, -dd * .28)), H, H + .030)

# ---------- 魂灵熔炉 ----------
import furnace_body as FB; MAT.update(FB.MAT); ROD, LINE = rod, line
def furnace(m0):
    T, X = FB.Named(m0), M(); m = T; bold = random.Random(530)          # T：料子换成炉身自己那套；X：近景原来的搭法，照样算一遍（随机数的次数不能变），搭完就扔
    rod = lambda m, k, p, q, r, r1=None, n=5: ROD(m, k, p, q, r, r1, max(n, 14)); line = lambda m, k, P, r, r1=None, n=5: LINE(m, k, P, r, r1, max(n, 12))
    r = random.Random(53); lathe(m, 'iron', [(.225, .12), (.215, .165), (.196, .25), (.176, .36), (.168, .44)], 24); lathe(m, 'core', [(.150, .36), (.150, .84)], 28); B = lambda k, d, q, z, w, dp, h: m.box(k, *pol(d, q), z, w, dp, h, R3(d + 90)); wrap = lambda d: (d + 180) % 360 - 180
    for i in range(12): d = i * 30 + 6; p, q = pol(d, .240), pol(d, .172); m.beam('iron2', (*p, .12), (*q, .43), .016, .05)                                 # 裙座外撇的斜撑
    for z, k, h in ((.285, 'slit2', .013), (.318, 'slit', .017), (.352, 'slit2', .013), (.392, 'slit2', .010)):                     # 炉脚的横缝，断断续续，前面立着一排尖刺（官方街景图里炉子的脚最亮）
        d = -178 + r.uniform(0, 20)
        while d < 176:
            w = r.uniform(10, 34); e = lerp(.215, .172, (z - .165) / .235) + .006; front = -165 < d < -15
            if r.random() < (.78 if front else .5) and not -92 < d + w / 2 < -52: band(m, k if r.random() < .7 else 'slit3', .15, e + .002, z, z + h, d, d + w, e - .001, step=5); band(m, 'iron2', .15, e + .010, z - .008, z - .001, d - 2, d + w + 2, step=5); [B('iron', d + w * t, e + .003, z - .002, .005, .004, h + .004) for t in (.2, .42, .63, .85)]
            d += w + r.uniform(5, 18)
    for i in range(52): d = i * 6.9 + r.uniform(-2, 2); thorn(m, r.choice(('iron', 'iron2', 'stone')), pol(d, r.uniform(.212, .226), r.uniform(.16, .22)), d + r.uniform(-30, 30), r.uniform(-4, 14), r.uniform(.06, .15), r.uniform(.012, .020))
    f = F(pol(-72, .205), R3(18)); m.box('iron', *f(0, 0), .13, .115, .070, .285, f.a, .94); m.box('iron2', *f(0, -.002), .415, .125, .080, .010, f.a)                     # 炉脚前面凸出来的一座墩楼：一条窗带、两层横缝
    for zz, w, k in ((.385, .080, 'slit'), (.345, .046, 'slit2'), (.300, .070, 'slit2')): e = .035 * (1 - .06 * (zz - .13) / .285); x, y = f(-.008, -e - .002); quad(m, k, x, y, zz, w, .013, (math.sin(f.a), -math.cos(f.a))); [quad(m, 'iron', *f(-.008 + (g / 7 - .5) * w, -e - .0035), zz - .001, .0042, .015, (math.sin(f.a), -math.cos(f.a))) for g in range(1, 7)]
    for g in (-.056, .056): m.beam('iron2', (*f(g, -.040), .12), (*f(g * .92, -.034), .41), .010, .02)
    # 炉身直筒：先定透光缝，竖管和走道避开它
    SH = [(.492, -76, -42, 'slit', .016), (.535, -74, -40, 'slit2', .012), (.640, -78, -38, 'slit', .016), (.683, -76, -36, 'slit2', .014), (.724, -74, -40, 'slit', .013), (.770, -70, -32, 'slit2', .010),
          (.515, -130, -112, 'slit2', .012), (.600, -140, -124, 'slit3', .012), (.690, -138, -116, 'slit2', .014), (.745, -128, -112, 'slit3', .010),
          (.56, 8, 40, 'slit', .014), (.66, -8, 26, 'slit2', .014), (.74, 4, 44, 'slit', .012), (.55, 168, 200, 'slit2', .014), (.65, 158, 196, 'slit', .014), (.73, 170, 214, 'slit2', .012), (.58, 60, 110, 'slit2', .012), (.70, 80, 130, 'slit', .012)]
    def free(G, d, z, h, w): d = wrap(d); return not any(a - w < e < b + w and z < zz + hh + .003 and z + h > zz - .003 for zz, a, b, k, hh in G for e in (d, d + 360))
    for i in range(46):
        d = i * 360 / 46 + r.uniform(-2.5, 2.5); e = r.uniform(.0055, .0110); q = r.uniform(.158, .168); a, b = (.40, .86) if r.random() < .6 else sorted((r.uniform(.40, .62), r.uniform(.62, .86)))
        if free(SH, d, a, b - a, 1): rod(m, r.choice(('iron', 'iron2', 'iron3', 'iron2')), pol(d, q, a), pol(d, q, b), e, None, 5)
    for z in (.470, .562, .618, .668, .758, .800):
        d = r.uniform(0, 40)
        while d < 380:
            w = r.uniform(24, 80); q = r.uniform(.178, .190)
            if all(free(SH, d + w * t, z - .024, .036, 2) for t in (0, .33, .66, 1)): band(m, r.choice(('iron2', 'iron', 'iron3')), .150, q, z, z + .009, d, d + w)
            else: band(m, 'iron2', .150, .1655, z, z + .008, d, d + w)
            d += w + r.uniform(5, 24)
    m = X          # 直筒上的小方块、窗、炉门：改用 furnace_body.shaft
    for i in range(90):
        d, z = r.uniform(0, 360), r.uniform(.44, .84); h = r.uniform(.010, .045)
        if free(SH, d, z, h + .02, 3): B(r.choice(('iron', 'iron2', 'iron3', 'iron')), d, r.uniform(.163, .178), z, r.uniform(.008, .026), .014, h)
    for z, a, b, k, h in SH:
        band(m, k, .148, .1635, z, z + h, a, b); band(m, 'iron2', .148, .170, z - .008, z - .001, a - 2, b + 2)
        for i in range(int((b - a) / 5)): B('iron', a + (i + .5) * 5 + r.uniform(-1, 1), .1645, z - .002, .0048, .003, h + .004)
    band(m, 'hot', .148, .1650, .574, .612, -70, -56); band(m, 'iron2', .150, .173, .562, .574, -74, -52); [B('iron2', d, .166, .562, .008, .010, .062) for d in (-72, -54)]                 # 炉门
    m = T; FB.shaft(T, bold, SH, free)
    for d in (-80, -33, -96, -148): B('iron2', d, .170, .40, .018, .022, .46); B('iron3', d, .182, .43, .008, .008, .42)
    for d, q in ((-163, .205), (-170, .205), (-12, .205), (-6, .20)): rod(m, 'iron2', pol(d, q, .36), pol(d, q, .83), .0055); [rod(m, 'iron2', pol(d, .160, z), pol(d, q, z), .004) for z in (.52, .66, .80)]       # 立在外面的竖管
    # 往外鼓的一圈
    lathe(m, 'iron', [(.160, .800), (.186, .835), (.190, .868), (.216, .905)], 28); lathe(m, 'core', [(.222, .90), (.224, 1.20)], 36, cap=False)
    for i in range(30): d = i * 12 + r.uniform(-2, 2); m.beam(r.choice(('iron2', 'iron3', 'iron')), (*pol(d, .164), .775), (*pol(d, r.uniform(.222, .236)), r.uniform(.880, .900)), .011, .020)
    d = 0
    while d < 372: w = r.uniform(24, 80); band(m, r.choice(('iron2', 'iron3')), .160, r.uniform(.196, .210), .822, .832, d, d + w); d += w + r.uniform(4, 16)
    # 炉头的横缝，几乎贴着外皮（镜头从上往下看，缩进去就被上沿挡住了）：右边一组宽而亮，左边一组短，中间一道竖的黑墩子隔开（对着官方图）；背面随机
    G = [(1.158, -74, -46, 'slit2', .014), (1.108, -80, -60, 'hot', .030), (1.112, -58, -37, 'slit', .022), (1.060, -80, -33, 'slit', .030), (1.008, -79, -34, 'slit', .027), (.966, -76, -36, 'slit2', .015), (.930, -72, -46, 'slit3', .013),
         (1.116, -128, -99, 'hot', .026), (1.086, -130, -100, 'slit', .013), (1.034, -135, -97, 'slit3', .020), (.990, -124, -96, 'slit2', .012), (.952, -133, -97, 'slit', .020), (.926, -118, -100, 'slit2', .010)]
    for z in (.945, .990, 1.035, 1.080, 1.130):
        d = r.uniform(-4, 20)
        while d < 208: w = r.uniform(14, 46); r.random() < .75 and d + w < 214 and G.append((z + r.uniform(-.01, .01), d, d + w, r.choice(('slit', 'slit', 'slit2', 'slit3')), r.uniform(.012, .026))); d += w + r.uniform(8, 24)
    clear = lambda d, z, h, w: free(G, d, z, h, w)
    m = X          # 炉头的窗、铁板、走道：改用 furnace_body.head
    for z, a, b, k, h in G:
        band(m, k, .206, .2345, z, z + h, a, b, step=4); band(m, r.choice(('iron2', 'iron3')), .206, .244, z - .009, z - .001, a - 3, b + 3, step=5); band(m, 'hotiron', .206, .2365, z + h, z + h + .008, a - 1, b + 1, step=5)
        for _ in range(int((b - a) / 10) + 1): B('iron', r.uniform(a, b), .2352, z - .002, r.uniform(.003, .007), .004, h + .003)
        if h > .02: band(m, 'iron2', .206, .2362, z + h * .52, z + h * .52 + .0035, a + r.uniform(0, 6), b - r.uniform(0, 14), step=5)
    for i in range(34): d = r.uniform(-34, -5); z = r.uniform(.955, 1.145); band(m, r.choice(('slit', 'slit', 'hot', 'slit2')), .206, .2385, z, z + r.uniform(.010, .016), d, d + r.uniform(2.4, 4.8))        # 右边沿烧穿的一片小洞
    hole = lambda d, z: -40 < wrap(d) < -1 and .935 < z < 1.155
    for i in range(520):                                                                        # 包在外面的铁板，挡着缝的不要
        d, z = r.uniform(0, 360), r.uniform(.895, 1.185); w = r.uniform(5, 17); h = r.uniform(.014, .046)
        if clear(d, z, h, w / 2) and not hole(d, z): near = not clear(d, z - .02, h + .04, w / 2); band(m, 'hotiron' if near and r.random() < .5 else r.choices(('iron', 'iron2', 'iron3'), (6, 3, 1.2))[0], .206, r.uniform(.229, .240), z, min(z + h, 1.20), d - w / 2, d + w / 2)
    for z in (.905, .955, .998, 1.046, 1.098, 1.146, 1.186):                                            # 走道：一圈圈，断断续续，下面有缝的地方不伸出来
        d = r.uniform(0, 30)
        while d < 372:
            w = r.uniform(12, 50); q = r.uniform(.244, .254)
            if all(clear(d + w * t, z - .030, .036, 2) for t in (0, .25, .5, .75, 1)): band(m, r.choice(('iron2', 'iron3', 'iron')), .208, q, z, z + .008, d, d + w); [B('iron2', d + e, q - .003, z + .008, .004, .004, .015) for e in range(2, int(w), 7)]
            d += w + r.uniform(6, 26)
    m = T
    for i in range(34):
        d = r.uniform(0, 360); z = r.uniform(.89, .98); t = r.uniform(1.06, 1.21)
        if clear(d, z, t - z, 2): rod(m, r.choice(('iron2', 'iron3', 'iron')), pol(d, .241, z), pol(d, .241, t), r.uniform(.005, .009))
    m = X
    for i in range(90):                                                                         # 边上毛糙的疙瘩
        d, z = r.uniform(0, 360), r.uniform(.875, 1.20); s = r.uniform(.009, .020)
        if clear(d, z - .02, .05, 4): B(r.choice(('iron', 'iron2', 'iron3', 'iron')), d, r.uniform(.238, .250), z, s, s, s * r.uniform(.8, 2.2))
    m = T
    for i in range(80):
        d, z = r.uniform(0, 360), r.uniform(.86, 1.19)
        if clear(d, z - .01, .02, 3): thorn(m, r.choice(('iron', 'iron2')), pol(d, .232, z), d + r.uniform(-20, 20), r.uniform(62, 100), r.uniform(.040, .090), r.uniform(.011, .018))
    m = X
    for i in range(26): z = .82 + .43 * i / 26; B(r.choice(('iron', 'iron2', 'iron')), -88 + r.uniform(-2.2, 2.2), .194 + .05 * sm(.82, .93, z) + r.uniform(0, .008), z, r.uniform(.012, .028), .024, .030)       # 正面偏左那道竖墩，长着刺，顶上翘出炉沿
    m = T
    for i in range(12): thorn(m, 'iron2', pol(-88 + r.uniform(-3, 3), .250, .88 + i * .029), -88 + r.choice((-70, 65)) + r.uniform(-20, 20), r.uniform(60, 95), r.uniform(.035, .060), .013)
    m = X; FB.head(T, bold, G, clear)
    thorn(m, 'iron2', pol(-88, .232, 1.205), -88, 20, .075, .032); thorn(m, 'iron', pol(-84, .228, 1.205), -50, 40, .050, .024)
    # 炉沿和炉口
    d = 0
    while d < 357:
        w = min(r.uniform(18, 46), 360 - d); w = 360 - d if 360 - d - w < 14 else w; h = 1.243 + r.uniform(-.004, .006); q = r.uniform(.243, .249); band(m, r.choice(('iron', 'iron', 'iron2')), .191, q, 1.176, h, d, d + w - .5, zo=h - .040)
        if r.random() < .7: e = r.uniform(.3, .7) * w; band(m, r.choice(('iron2', 'iron')), .214, q + .006, h - .040, h - .008, d + 1, d + e, zo=h - .036)
        d += w
    m = T; FB.rim(T, bold)
    lathe(m, 'iron3', [(.196, 1.235), (.191, 1.247)], 40, cap=False); band(m, 'throat', .1885, .1960, 1.12, 1.240, 0, 360, step=9); ZM = 1.150; RM = .189; nr, na = 17, 72; hx, hy = .012, .026
    m = FB.Named(m0, FB.MOUTH); FB.girders(m, bold)
    for d in range(4, 364, 15): B('iron3', d, .1875, ZM, .006, .004, .084)                                 # 炉膛内壁的竖筋
    for z, a, b in ((1.180, 20, 80), (1.196, 96, 170), (1.172, 130, 200)): band(m, 'iron2', .172, .189, z, z + .006, a, b)
    def heat(x, y): q = math.hypot(x - hx, y - hy) / RM; return 1.0 - q * 1.06 + .34 * (wave(x * 5, y * 5, 2) - .5) + .22 * (wave(x * 14, y * 13, 5) - .5)
    # 推近用的副本：火面分细。原来每格取一次随机数，这里照样取，后面的东西位置才不变
    [r.uniform(-.02, .02) for i in range(nr) for j in range(na)]; fire_top(m, heat, RM, ZM)
    for i in range(46):                                                                         # 炉渣：一块块黑壳，中间少边上多
        d = r.uniform(0, 360); q = RM * (.16 + .80 * r.random() ** .6); x, y = pol(d, q); s = r.uniform(.008, .028) * (.45 + q / RM * .75); n = r.choice((5, 6, 7)); t0 = r.uniform(0, 6); P = [(x + s * g * math.cos(t0 + t * 2 * math.pi / n), y + s * g * .8 * math.sin(t0 + t * 2 * math.pi / n)) for t in range(n) for g in (r.uniform(.6, 1.25),)]; k_ = r.choice(('m0', 'm0', 'm1', 'core')); math.hypot(x - STOP[0], y - STOP[1]) > .050 + s * 1.1 and m.prism(k_, P, ZM + .001, ZM + .004, .9)          # 镜头最后停的那块火上不放炉渣
    for p, q, w in ((pol(158, .19), pol(20, .19), .012), (pol(-150, .19), pol(66, .19), .010), (pol(158, .19), pol(66, .19), .008)): m.beam('iron', (*p, 1.196), (*q, 1.196), w, .012)              # 架在炉口上的钢梁和小平台
    lathe(m, 'iron', [(.026, 1.160), (.034, 1.190), (.034, 1.204)], 12, *pol(120, .105)); lathe(m, 'iron2', [(.021, 1.204), (.021, 1.222)], 10, *pol(120, .105)); rod(m, 'iron', pol(120, .105, 1.2), pol(120, .105, 1.275), .004)
    m = T
    for d, c, t in ((-149, 1, 1.345), (-127, 2, 1.375), (-66, 3, 1.385), (-31, 3, 1.340), (24, 2, 1.36), (112, 3, 1.38), (166, 2, 1.35)):
        for i in range(c): rod(m, 'iron_p', pol(d + (i - (c - 1) / 2) * 3.4, .238, 1.17), pol(d + (i - (c - 1) / 2) * 3.4, .238, t - .012 * abs(i - 1)), .0044); FB.pole_foot(T, d + (i - (c - 1) / 2) * 3.4, .238, 1.2)
    # 横伸的荆棘长刺：每根下面有一条斜撑
    for d, z, az, up, L, w in ((-6, 1.135, -3, 7, .44, .017), (186, 1.110, 183, 1, .46, .018), (150, 1.12, 146, 5, .30, .013), (38, 1.10, 34, 4, .32, .013), (-148, 1.055, -160, -3, .20, .013), (-24, 1.00, -18, -4, .18, .012)):
        p = pol(d, .225, z); v = (math.cos(R3(az)) * math.cos(R3(up)), math.sin(R3(az)) * math.cos(R3(up)), math.sin(R3(up))); at = lambda t, dz=0: tuple(p[i] + v[i] * L * t + (0, 0, dz)[i] for i in range(3)); line(m, 'iron2', [p, at(.35, .006), at(.70, .004), at(1, .018)], w, .0022, 5); FB.socket(T, d, z)
        if L > .25:
            rod(m, 'iron2', pol(d + 2, .232, z - .055), at(.58, -.002), w * .62, .003, 4)
            for t, s in ((.22, 1), (.36, -1), (.50, 1)): thorn(m, 'iron2', at(t), az + s * r.uniform(25, 60), r.uniform(50, 80), .040, .012)

# ---------- 节点炉、斗形祭坛、铁塔、枯枝、脚手架 ----------
def nodes(m):
    """大炉的缩小版（官方图 mini01）：矮胖的炉身，半腰和顶上各一圈往外张的黑刺，刺缝里透火，外面一圈长凳"""
    r = random.Random(61)
    for i, (x, y) in enumerate(NODES):
        z = zb(x, y) + .002; T = lambda d, q, h: (x + q * math.cos(R3(d)), y + q * math.sin(R3(d)), z + h); m.prism('soil', poly(12, .066, .2, x, y), .05, z); H = .092 + .008 * (i % 3); lathe(m, 'iron', [(.026, 0 + z), (.019, z + H * .30), (.017, z + H * .5), (.024, z + H * .74), (.026, z + H)], 10, x, y); m.prism('m1', poly(10, .0215, 0, x, y), z + H, z + H + .001); m.prism('m3', poly(8, .0150, .3, x + .001, y + .001), z + H, z + H + .0018); m.prism('m5', poly(7, .0070, .1, x + .001, y + .002), z + H, z + H + .0024)
        for t, h, k, n in ((.40, .0075, 'slit2', 4), (.53, .0075, 'slit', 4), (.86, .0075, 'slit2', 5)):
            e = (.0225 if t < .3 else .0185 if t < .5 else .0215 if t < .7 else .0255) + .001
            for j in range(n):
                d0 = j * 360 / n + r.uniform(0, 25); v = [T(d0 + g, e, H * t + q) for q in (0, h) for g in (0, 26, 52)]; m.add(k, v, [(0, 1, 4, 3), (1, 2, 5, 4)])
        for j in range(17): d = j * 360 / 17 + r.uniform(-5, 5); thorn(m, r.choice(('stone', 'stone2', 'stone2')), T(d, .036, -.002), d, r.uniform(24, 42), r.uniform(.065, .092), .022)
        for j in range(11): d = j * 360 / 11 + 9; thorn(m, r.choice(('stone', 'stone2')), T(d, .022, H * .62), d, r.uniform(28, 48), r.uniform(.058, .078), .016)
        for j in range(5): d = j * 72 + 20; p, q = T(d, .058, .010), T(d + 44, .058, .010); m.beam('wd', p, q, .007, .003)

def altars(m):
    for i, (d, q, t, s) in enumerate(((-157, .74, .70, 1.0), (-139, .54, .62, .92), (-24, .70, .74, 1.05), (-52, .84, .60, .95), (24, .66, .86, .95), (160, .74, .82, .92))):
        x, y = pol(d, q); y *= SY; rod(m, 'iron2', (x, y, .15), (x, y, t + .070 * s), .0040, .0034, 4); z = t; lathe(m, 'iron', [(.019 * s, z - .010), (.0115 * s, z - .002), (.0125 * s, z + .006), (.0215 * s, z + .034 * s), (.024 * s, z + .040 * s)], 8, x, y, .39); m.box('iron3', x, y, z + .038 * s, .054 * s, .014, .0055)
        for g in (-1, 1): X = x + g * .024 * s; m.add('iron2', [(X, y - .006, z + .036 * s), (X, y + .006, z + .036 * s), (X, y, z + .046 * s), (X + g * .020 * s, y, z + .057 * s)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)]); X = x + g * .014 * s; m.add('iron2', [(X, y - .005, z - .010), (X, y + .005, z - .010), (X, y, z - .001), (X + g * .016 * s, y, z - .013)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)])
def towers(m):
    for x, y, h, k1, k2 in TOWERS:
        z = zb(x, y); n = 7; L = lambda i: (z + h * i / n, lerp(.0215, .0045, i / n)); m.box('wc', x, y, .1, .05, .05, z - .09)
        for i in range(n):
            (z0, w0), (z1, w1) = L(i), L(i + 1); C = ((-1, -1), (1, -1), (1, 1), (-1, 1)); k = k1 if i % 2 == 0 else k2
            for j in range(4): (a, b), (c, d) = C[j], C[(j + 1) % 4]; rod(m, k, (x + a * w0, y + b * w0, z0), (x + a * w1, y + b * w1, z1), .0034, None, 4); j in (0, 1, 3) and (rod(m, k, (x + a * w0, y + b * w0, z0), (x + c * w1, y + d * w1, z1), .0026, None, 3), rod(m, k, (x + c * w0, y + d * w0, z0), (x + a * w1, y + b * w1, z1), .0026, None, 3))
        rod(m, k1, (x, y, z + h), (x, y, z + h + .05), .0030, .0015, 4)
def deadtree(m):
    """枯枝：骨白色，往左上甩一根长的，右边一丛短的，根扒在一堆黑石头上"""
    r = random.Random(67); x, y = TREE; z = zb(x, y)
    for i in range(9): d = i * 40; blade(m, r, (x + .020 * math.cos(R3(d)), y + .018 * math.sin(R3(d)), z), d, r.uniform(18, 48), r.uniform(.05, .085), .030, .012, 0, i % 3)
    P = lambda *p: [(x + a, y + b, z + c) for a, b, c in p]
    for p, a, b in ((P((.0, 0, .03), (-.004, -.006, .085), (-.022, -.010, .130), (-.050, -.010, .165), (-.072, -.006, .205), (-.078, -.002, .235)), .0125, .003), (P((-.004, -.006, .085), (.018, -.012, .120), (.026, -.010, .155), (.018, -.008, .185)), .0095, .003), (P((.026, -.010, .155), (.048, -.014, .170), (.064, -.012, .166)), .006, .002),
                    (P((.004, -.01, .060), (.034, -.022, .085), (.058, -.028, .105), (.086, -.026, .112)), .010, .003), (P((.058, -.028, .105), (.066, -.024, .135)), .0065, .002), (P((-.022, -.01, .130), (-.018, -.016, .165), (-.028, -.018, .190)), .0065, .002), (P((-.050, -.010, .165), (-.040, -.012, .192)), .005, .002), (P((-.002, -.008, .070), (-.034, -.020, .092), (-.052, -.026, .118)), .008, .0025), (P((-.034, -.020, .092), (-.056, -.026, .090)), .005, .002)):
        line(m, 'bone', p, a, b, 5)
    for a, b in (((0, 0), (-.03, -.028)), ((0, 0), (.036, -.026)), ((0, 0), (.01, -.040))): rod(m, 'bone2', (x + a[0], y + a[1], z + .045), (x + b[0], y + b[1], z + .004), .010, .004)
def scaffolds(m):
    r = random.Random(71)
    for i, (x, y) in enumerate(SCAF):
        d = math.degrees(math.atan2(y, x)); f = F((x, y), R3(d + 90)); z = zb(x, y); w, dd = .074, .056; m.prism('soil', [f(a * .042, b * .036) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .05, z); n = 3
        for l in range(n):
            zz = z + l * .040; m.box('wb' if l else 'wa', *f(-.010 * l, .006), zz, w * (.66 - .12 * l), dd * .72, .034, f.a); m.box('newtin' if l != 1 else 'r3', *f(-.010 * l, .006), zz + .034, w * (.74 - .10 * l), dd * .84, .0045, f.a); facade(m, r, *f(-.010 * l, .006), zz, w * (.66 - .12 * l), dd * .72, .034, f.a)
        for a in (-1, -.33, .33, 1):                                                              # 外面一圈脚手架
            for b in (-1, 1): p = f(a * w * .5, b * dd * .5); rod(m, 'ochre', (*p, z), (*p, z + .128), .0030, None, 4)
        for l in range(1, 4):
            for b in (-1, 1): rod(m, 'ochre', (*f(-w * .52, b * dd * .5), z + l * .040), (*f(w * .52, b * dd * .5), z + l * .040), .0028, None, 4)
            for a in (-1, 1): rod(m, 'ochre', (*f(a * w * .5, -dd * .5), z + l * .040), (*f(a * w * .5, dd * .5), z + l * .040), .0028, None, 4)
        rod(m, 'ochre', (*f(-w * .5, -dd * .5), z), (*f(-w * .16, -dd * .5), z + .08), .0026, None, 3); rod(m, 'ochre', (*f(w * .5, dd * .5), z), (*f(w * .16, dd * .5), z + .08), .0026, None, 3); m.box('newtin', *f(.026, -.014), z + .080, .020, .026, .003, f.a)
    for x, y, a in ((NODES[1][0] - .060, NODES[1][1] + .012, .3), (NODES[0][0] + .058, NODES[0][1] - .010, -.5), (TREE[0] - .062, TREE[1] - .012, .1)):                   # 暗红布棚
        f = F((x, y), a); z = zb(x, y) + .030; m.add('cloth', [(*f(-.022, -.017), z), (*f(.022, -.017), z - .002), (*f(.022, .015), z + .016), (*f(-.022, .015), z + .018)], [(0, 1, 2, 3)]); m.add('cloth', [(*f(-.022, -.017), z - .006), (*f(.022, -.017), z - .008), (*f(.022, -.017), z - .002), (*f(-.022, -.017), z)], [(0, 1, 2, 3)]); [rod(m, 'iron3', (*f(g, -.016), z - .03), (*f(g, -.016), z), .0026, None, 3) for g in (-.02, .02)]
def build(m): ramparts(m); town(m); shards(m); palisade(m); works(m); furnace(m); nodes(m); altars(m); towers(m); deadtree(m); scaffolds(m)
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没列的材质', set(m.d) - set(MAT), '没用的', set(MAT) - set(m.d)); zs = [z for v, f in m.d.values() for x, y, z in v]; xs = [x for v, f in m.d.values() for x, y, z in v]; print('高', max(zs), '东西', min(xs), max(xs))

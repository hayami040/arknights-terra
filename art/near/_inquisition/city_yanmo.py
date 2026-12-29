"""盐漠“苍白海”：头重脚轻的粉色石柱、斜插的石板、一排巨兽肋骨和半埋的头骨、一条走在盐上的白帆船。只往上放东西，不做地面。
照 Avg_bg_57_g1_saltdesert_d.png（石柱、石板、肋骨、头骨）和 Avg_57_i13.png（盐船）。半径 1 约 205 像素。
中间留一道空给主笔画卤水沟：(0.30,0.60) → (0.10,0) → (-0.05,-0.95)，左右各 0.08。"""
from citykit import *
MAT = {'pk': ('#c9a598', .85, .09), 'pkl': ('#dcc2ba', .8, .11), 'pkd': ('#b27f70', .9, .06), 'pku': ('#94634c', .95, .05), 'top': ('#e2cbc3', .8, .03),
       'neck': ('#7f4c31', .95, .03), 'neck2': ('#99603f', .95, .03), 'neckp': ('#b08470', .95, .05), 'neckd': ('#5f3a26', 1, .02), 'brown': ('#5a4238', .95, .02), 'brownd': ('#3f2e28', 1, 0),
       'bone': ('#d9d2ce', .75, .12), 'boned': ('#9d938c', .85, .05), 'boneh': ('#ece7e2', .7, .26), 'socket': ('#5c463c', 1, .03), 'socketd': ('#806c61', 1, .03),
       'hull': ('#3c342e', .9, .02), 'hulld': ('#26211e', 1, 0), 'deck': ('#6d5a48', .9, .02), 'trim': ('#7a6350', .85, .04), 'mast': ('#2b2623', .9, 0),
       'sail': ('#eee9e2', .8, .50), 'sail2': ('#e2dbd1', .8, .42), 'saild': ('#c6bdb2', .85, .30), 'saile': ('#fbf7f0', .7, .75),
       'salt': ('#e6e1dd', .85, .04), 'saltd': ('#b7aeaa', .9, .03), 'chip': ('#6e564b', .95, .01)}
TAU = 2 * math.pi

# ---------- 小工具 ----------
PINK, SALT, CHIP, NECK = ('pkl', 'pk', 'pkd', 'pku', 'top'), ('salt', 'salt', 'saltd', 'saltd', 'salt'), ('chip', 'brown', 'brown', 'brownd', 'chip'), ('neckp', 'neck2', 'neck', 'neckd', 'neckp')
def stone(m, r, x, y, z, rx, ry, rz, n, pal, seg=(9, 6), lean=(0, 0), box=.5, ridge=None):
    """用随机的平面把一块圆石切出硬边硬角，每一刀一个平面、一种颜色：朝东的亮、朝西的暗、朝下的最深、顶上最亮。z 是中心高；ridge 是正对观众的那条棱的方位"""
    U, W = seg; P = []; e = box; sp = lambda v, q: math.copysign(abs(v) ** q, v)
    for j in range(W + 1):
        b = math.pi * (j / W - .5)
        for i in range(U): a = i * TAU / U; P.append([sp(math.cos(b), e) * sp(math.cos(a), .8), sp(math.cos(b), e) * sp(math.sin(a), .8), sp(math.sin(b), e)])
    tag = [0] * len(P); cuts = []; cut = lambda a, s_, d: cuts.append(((math.sqrt(1 - s_ * s_) * math.cos(a), math.sqrt(1 - s_ * s_) * math.sin(a), s_), d))
    for i in range(n):
        a = i * TAU / n * 1.618 + r.uniform(-.3, .3)
        if ridge is None or abs((a - ridge + math.pi) % TAU - math.pi) > .55: cut(a, r.uniform(-.55, .45), r.uniform(.68, .90))
    if ridge is not None: cut(ridge + r.uniform(.55, .85), r.uniform(-.22, .05), .72); cut(ridge - r.uniform(.6, .95), r.uniform(-.15, .12), .74); cut(ridge + r.uniform(-.3, .3), .52, .84); cut(ridge + r.uniform(-.5, .5), -.62, .86)
    t = r.uniform(0, TAU); cut(t, .96, .76); cut(t + 2.4, .74, .86); cut(t + 4.6, .72, .88)
    for k, (q, d) in enumerate(cuts):
        for i, p in enumerate(P):
            o = p[0] * q[0] + p[1] * q[1] + p[2] * q[2] - d
            if o > 0: P[i] = [p[0] - o * q[0], p[1] - o * q[1], p[2] - o * q[2]]; tag[i] = k + 1
    def colour(q): f = q[0] * .94 - q[1] * .1 + r.uniform(-.35, .35); return pal[4] if q[2] > .85 else pal[3] if q[2] < -.48 else pal[0] if f > .25 or q[2] > .6 else pal[2] if f < -.30 else pal[1]
    col = [pal[1]] + [colour(q) for q, _ in cuts]; V = [(x + p[0] * rx + p[2] * lean[0] * rz, y + p[1] * ry + p[2] * lean[1] * rz, z + p[2] * rz) for p in P]; d = {}
    for j in range(W):
        for i in range(U): i2 = (i + 1) % U; f = (j * U + i, j * U + i2, (j + 1) * U + i2, (j + 1) * U + i); t = [tag[q] for q in f]; d.setdefault(col[max(set(t), key=t.count)], []).append(f)
    for k, F in d.items(): m.add(k, list(V), F)

def loft(m, rings, k, cap=True):
    """一圈圈接起来；k 是材质名，或者 k(第几层, 第几面)"""
    n = len(rings[0]); f = k if callable(k) else (lambda i, j: k)
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(n): q = (j + 1) % n; m.add(f(i, j), [a[j], a[q], b[q], b[j]], [(0, 1, 2, 3)])
    if cap: m.add(f(len(rings) - 2, 0), list(rings[-1]), [tuple(range(n))]); m.add(f(0, 0), list(rings[0]), [tuple(reversed(range(n)))])

def tube(m, pts, rad, k, n=7, flat=1.):
    """沿折线的一根骨头或杆子，rad 是每一点的粗细"""
    R = []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; t = [b[c] - a[c] for c in range(3)]; L = math.sqrt(sum(c * c for c in t)) or 1; t = [c / L for c in t]; u = (t[2], 0, -t[0]) if abs(t[1]) < .95 else (1, 0, 0); l = math.sqrt(sum(c * c for c in u)); u = [c / l for c in u]; v = (t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0]); R.append([tuple(p[c] + rad[i] * (math.cos(s * TAU / n) * u[c] + flat * math.sin(s * TAU / n) * v[c]) for c in range(3)) for s in range(n)])
    loft(m, R, k)

# ---------- 石柱 ----------
def pillar(m, r, x, y, H, W, neck=.55, side=1):
    """上面一大块切得硬边硬角的石头（一大一小两块咬在一起，中间一道裂缝），下面收成细脖子，脚下一圈碎石坡"""
    n = 13; w = W / 2; a0 = r.uniform(0, 1); jit = [r.uniform(.80, 1.20) for _ in range(n)]; fl = [r.uniform(.88, 1.12) for _ in range(n)]; dx = side * w * .10
    ring = lambda z, q, J, k, ox=0., dz=.010: [(x + ox + w * q * (1 + (J[i] - 1) * k) * math.cos(a0 + i * TAU / n), y + w * q * .92 * (1 + (J[i] - 1) * k) * math.sin(a0 + i * TAU / n), z + r.uniform(-dz, dz) * H) for i in range(n)]
    B = ring(.004, 1.30, jit, 1.); loft(m, [[(a, b, -.3) for a, b, _ in B], B, ring(H * .05, 1.0, jit, 1., 0, .02), ring(H * .10, .74, fl, 1., 0, .02)], lambda i, j: 'neck' if j % 3 else 'neck2', cap=False)
    for i in range(15):                                                 # 坡面是一块压一块的碎石
        a = i * TAU / 15 + r.uniform(-.2, .2); q = w * r.uniform(.70, 1.22); s = w * r.uniform(.20, .36); stone(m, r, x + q * math.cos(a), y + q * .9 * math.sin(a), max(0, 1.35 - q / w) * H * .12, s * 1.3, s, s * r.uniform(.5, .8), 7, r.choice((NECK, NECK, NECK, PINK, SALT)), (12, 8))
    shade = lambda j: math.cos(a0 + (j + .5) * TAU / n - .35); C = [ring(H * .06, .84, fl, 1.2), ring(H * .15, neck * 1.14, fl, 1.5), ring(H * .24, neck * .98, fl, 1.8, dx * .4), ring(H * .33, neck * 1.05, fl, 1.7, dx * .7), ring(H * .41, neck * 1.38, fl, 1.4, dx), ring(H * .51, .86, fl, 1., dx)]
    gap = set((r if W > .2 else random.Random(round(W * 999))).sample(range(n), 3)); ck = ['neckd' if j in gap else 'neckp' if shade(j) > .45 else 'neck' if shade(j) < -.25 else 'neck2' for j in range(n)]; loft(m, C, lambda i, j: ck[j] if i < 3 else ('pku', 'pkd')[i - 3] if j not in gap else 'neckd', cap=False)
    R = -1.83; stone(m, r, x + dx, y, H * .715, w * .98, w * .96, H * .30, 9, PINK, (40, 26), (r.uniform(-.10, .10), 0), .55, R + .15 * side); stone(m, r, x + dx + side * w * .52, y - w * .22, H * .640, w * .60, w * .66, H * .215, 8, PINK, (30, 20), (side * .10, 0), .5, R - .2 * side)
    if W > .15: stone(m, r, x + dx - side * w * .45, y - w * .34, H * .575, w * .50, w * .52, H * .13, 7, PINK, (24, 16), (0, 0), .5, R)
    for i in range(18 if W > .2 else 11): a = r.uniform(0, TAU); q = w * r.uniform(.80, 1.75); s = r.uniform(.011, .027) * (.7 + W * 2.2); stone(m, r, x + q * math.cos(a), y + q * .9 * math.sin(a), s * .45 + max(0, 1.2 - q / w) * H * .06, s * 1.25, s, s * .85, 6, r.choice((SALT, NECK, NECK, PINK)))

def slab(m, r):
    """斜插在盐里的一块大石板：上半截粉，下半截深褐，南面剥掉一层"""
    s = M(); stone(s, r, 0, 0, .13, .104, .046, .37, 7, PINK, (34, 34), (.03, 0), .34, -1.6)
    for x, y, z, w, d, h, k in ((-.050, -.030, .02, .046, .030, .24, CHIP), (.004, -.040, .00, .050, .034, .175, CHIP), (.052, -.030, .02, .040, .030, .205, CHIP), (-.074, -.006, -.02, .034, .036, .19, NECK), (.030, -.058, -.05, .046, .024, .13, CHIP)): stone(s, r, x, y, z, w, d, h, 6, k, (18, 18), (r.uniform(-.06, .06), 0), .42, -1.6)          # 南面剥开的几层深褐石片，高低不齐
    a, t = math.radians(24), math.radians(14); ca, sa, ct, st = math.cos(a), math.sin(a), math.cos(t), math.sin(t); f = lambda p: (.66 + (p[0] * ca + p[2] * sa) * ct + p[1] * st, -.45 - (p[0] * ca + p[2] * sa) * st + p[1] * ct, -p[0] * sa + p[2] * ca)
    for k, (v, q) in s.d.items(): m.add(k, [f(p) for p in v], q)
    for i in range(14): x, y, s_ = .70 + r.gauss(0, .07), -.48 + r.gauss(0, .05), r.uniform(.014, .034); stone(m, r, x, y, s_ * .3, s_ * 1.2, s_, s_ * .8, 6, r.choice((SALT, CHIP, SALT)))

# ---------- 肋骨、头骨 ----------
def ribs(m, r):
    H = (.24, .232, .225, .205, .185, .160, .135, .105, .075); K = (.55, 1.05, .85, 1.35, .9, 1.25, .75, 1.3, 1.); n = len(H)          # K：每根弯多少，参差一点；第三根断了半截
    for i, h in enumerate(H):
        t = i / (n - 1); x, y = -.62 + .52 * t, -.10 - .11 * t + r.uniform(-.008, .008); k = K[i]; q = .6 + .4 * h / .24
        pts = [(x - .012, y, -.10), (x, y, .012), (x + .012 * k, y + .006, h * .30), (x + .030 * k, y + .012, h * .60), (x + .056 * k, y + .012, h * .85), (x + .078 * k, y + .008, h)]
        cut = 4 if i == 2 else 6; tube(m, pts[:cut], [.022 * q, .025 * q, .019 * q, .017 * q, .015 * q, .010 * q][:cut], lambda a, b: 'boneh' if b in (1, 2) else 'boned' if b in (4, 5) else 'bone', 7, 1.25)
        stone(m, r, x - .002, y - .004, .010, .028 * q, .026 * q, .020 * q, 5, ('boneh', 'bone', 'boned', 'boned', 'boneh'))
    for x, y, a, L in ((-.45, -.285, .30, .15), (-.27, -.33, -.30, .12), (-.20, -.13, .5, .08)): c, s = math.cos(a) * L / 2, math.sin(a) * L / 2; tube(m, [(x - c, y - s, .006), (x, y + .003, .013), (x + c, y + s, .004)], [.014, .010, .013], 'bone', 6)          # 倒下的几根

def skull(m, r):
    """半埋的巨兽头骨：后宽前窄，两个带薄边的大眼窝，正中一道鼻脊，鼻尖两个小孔。和肋骨隔开一截，歪着，嘴朝南偏西"""
    s = M(); N, n, L = 34, 40, .30; sm = lambda q: max(0, min(1, q)) ** 2 * (3 - 2 * max(0, min(1, q)))
    def at(t, c, k=1.):
        """头骨面上一点：t 从鼻尖到后脑，c 是离正中的角度，k 是离中轴多远"""
        w = .022 + .030 * sm(t * 2.6) + .066 * sm((t - .34) / .26) - .040 * sm((t - .78) / .22); h = .020 + .030 * sm(t * 2.6) + .048 * sm((t - .30) / .32) - .032 * sm((t - .74) / .26); bump = .016 * math.exp(-(c / .15) ** 2) * sm(t * 2.6) + (.006 * math.cos(c * 13) if t > .80 else 0)
        return (-w * math.sin(c) * k, (t - .55) * L, (h * max(0, math.cos(c)) ** .7 + bump) * k)
    H = [(.655, sg * .80, .150, .36, .45) for sg in (-1, 1)] + [(.13, sg * .46, .060, .24, .6) for sg in (-1, 1)]          # 眼窝、鼻孔：位置、半长、半宽、挖多深
    for i in range(N):
        for j in range(n):
            t, c = (i + .5) / N, math.pi * ((j + .5) / n - .5)
            if any(((t - u) / a) ** 2 + ((c - v) / b) ** 2 < 1.05 for u, v, a, b, _ in H): continue
            Q = [at(p / N, math.pi * (q / n - .5)) for p, q in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; s.add('boned' if abs(c) > 1.40 else 'boneh' if abs(c) < .17 else 'bone', Q, [(3, 2, 1, 0)])
    for i in range(0, N, 2):                                            # 里面一层暗壳，眼窝边上不漏地面
        for j in range(0, n, 2): s.add('socket', [at(p / N, math.pi * (q / n - .5), .80) for p, q in ((i + 2, j), (i + 2, j + 2), (i, j + 2), (i, j))], [(0, 1, 2, 3)])
    for u, v, a, b, dp in H:
        e = 26; big = a > .1; C = lambda q, k, up=0.: [(lambda p: (p[0], p[1], p[2] + up))(at(u + a * q * math.cos(g * TAU / e), v + b * q * math.sin(g * TAU / e), k)) for g in range(e)]
        R = ([C(1.34, .99), C(1.14, 1.04, .006), C(1.0, 1.03, .005)] if big else [C(1.3, 1.0), C(1.0, 1.01, .001)]) + [C(.93, .86), C(.80, dp), C(.2, dp * .8)]; K = (['bone', 'boneh'] if big else ['bone']) + ['socketd', 'socket', 'socket']
        for (A, B), k in zip(zip(R, R[1:]), K):
            for g in range(e): q = (g + 1) % e; s.add(k, [A[g], A[q], B[q], B[g]], [(0, 1, 2, 3)])
        s.add('socket', R[-1], [tuple(range(e))])
    s.add('bone', [at(1, math.pi * (j / n - .5)) for j in range(n + 1)], [tuple(range(n + 1))]); s.add('bone', [at(0, math.pi * (j / n - .5)) for j in range(n + 1)], [tuple(range(n + 1))])
    for i in range(6):
        for sg in (-1, 1): p = at(.04 + i * .062, sg * 1.45); s.box('boneh', p[0], p[1], -.05, .013, .012, .068, 0, .5)                               # 上牙
    a = math.radians(-34); c, q = math.cos(a), math.sin(a); f = lambda p: (-.800 + p[0] * c - p[1] * q, -.300 + p[0] * q + p[1] * c, p[2] * 1.15 - .022 + p[1] * .10 + p[0] * .16)
    for k, (v, F) in s.d.items(): m.add(k, [f(p) for p in v], F)
    for x, y, t in ((-.685, -.165, .024), (-.655, -.215, .018), (-.52, -.215, .020)): stone(m, r, x, y, .008, t, t * .9, t * .9, 5, ('boneh', 'bone', 'boned', 'boned', 'boneh'))                  # 散落的几节脊骨
    for i in range(9): x, y, t = -.93 + r.gauss(0, .03), -.20 + r.gauss(0, .06), r.uniform(.012, .026); stone(m, r, x, y, t * .3, t * 1.2, t, t * .8, 6, SALT)

# ---------- 盐船 ----------
def ship(m, r, X=.285, Y=-.655, head=-140):
    """船身长 0.30，船头朝南偏西；一根桅，两面高帆一前一后，船尾一面小三角帆。船自己的坐标：+x 船头，+y 左舷"""
    s = M(); st = [(-.155, .026, .122, .058), (-.138, .042, .108, .020), (-.09, .051, .092, .002), (-.03, .053, .084, -.004), (.04, .050, .086, -.004), (.09, .040, .098, .004), (.13, .021, .120, .030), (.160, .005, .142, .074)]
    rings = [[(x, -w, zt), (x, -w * 1.03, zb + (zt - zb) * .62), (x, -w * .80, zb + (zt - zb) * .28), (x, -w * .28, zb), (x, w * .28, zb), (x, w * .80, zb + (zt - zb) * .28), (x, w * 1.03, zb + (zt - zb) * .62), (x, w, zt)] for x, w, zt, zb in st]
    for a, b in zip(rings, rings[1:]):
        for j, k in enumerate(('hull', 'hulld', 'hull', 'hulld', 'hull', 'hulld', 'hull')): s.add(k, [a[j], b[j], b[j + 1], a[j + 1]], [(0, 1, 2, 3)])
        s.add('deck', [(a[0][0], a[0][1] * .86, a[0][2] - .012), (b[0][0], b[0][1] * .86, b[0][2] - .012), (b[7][0], b[7][1] * .86, b[7][2] - .012), (a[7][0], a[7][1] * .86, a[7][2] - .012)], [(0, 1, 2, 3)])
        for sg in (0, 7): p, q = a[sg], b[sg]; s.beam('trim', (p[0], p[1], p[2] - .004), (q[0], q[1], q[2] - .004), .011, .010)
    s.add('hull', rings[0], [tuple(range(8))])
    s.box('hull', -.092, 0, .07, .080, .070, .062); s.box('trim', -.092, 0, .132, .090, .080, .006); s.box('deck', -.092, 0, .138, .054, .048, .012); s.box('hulld', -.012, 0, .07, .036, .048, .036); s.box('trim', -.012, 0, .106, .042, .054, .005)          # 尾楼、舱口
    for x, y, h in ((.028, -.024, .020), (.030, .020, .026), (.095, .004, .016)): s.box('trim', x, y, .070, .020, .018, h + .012, .3)
    tube(s, [(.13, 0, .122), (.225, 0, .172)], [.008, .006], 'mast', 6); tube(s, [(-.14, .0, .116), (-.235, .0, .150)], [.007, .006], 'mast', 6)                      # 船头、船尾各伸出一根斜杆
    for x in (-.11, -.06, -.01, .04, .085):                             # 船舷外挂的木架、补丁
        for sg in (-1, 1): s.box(r.choice(('trim', 'hulld', 'trim')), x, sg * (.053 - .10 * max(0, x) ** 1.2), r.uniform(.030, .052), r.uniform(.018, .034), .010, r.uniform(.014, .026))
    mx = .050; tube(s, [(mx, 0, .03), (mx, 0, .30), (mx, 0, .555)], [.0105, .009, .006], 'mast', 7)
    def sail(A, B, C, bulge, sw, px=None, k='sail', nu=10, nv=12, tk=.007):
        """三角帆：A 顶、B 前下角、C 后下角；bulge 鼓多少；sw 帆绕桅杆摆开的角度"""
        ca, sa = math.cos(sw), math.sin(sw); o = mx if px is None else px; T = lambda p: (o + (p[0] - o) * ca - p[1] * sa, (p[0] - o) * sa + p[1] * ca, p[2]); G = []
        for sd in (0, 1):
            g = []
            for i in range(nv + 1):
                v = i / nv
                for j in range(nu + 1):
                    u = j / nu; x = (B[0] + (C[0] - B[0]) * u) * (1 - v) + A[0] * v; z = (B[2] + (C[2] - B[2]) * u) * (1 - v) + A[2] * v; x += (C[0] - B[0]) * .16 * u * math.sin(v * math.pi) ; y = bulge * math.sin(math.pi * min(1, u * 1.02) ** .8) * (1 - v * .75) * (.55 + .45 * math.sin(math.pi * min(1, v + .22))); g.append(T((x, y + sd * tk, z + .012 * math.sin(u * math.pi) * (v < .01))))
            G.append(g)
        q = nu + 1
        for i in range(nv):
            for j in range(nu):
                a = i * q + j; kk = 'saild' if (j == 0 or i == 0) or (k == 'sail' and j >= nu - 2 and i < nv * .55) else 'saile' if j in (4, 5) and i > 1 else 'sail2' if j % 3 == 0 or i < 2 else 'sail'; s.add(kk, [G[0][a], G[0][a + 1], G[0][a + q + 1], G[0][a + q]], [(0, 1, 2, 3)]); s.add('sail', [G[1][a + q], G[1][a + q + 1], G[1][a + 1], G[1][a]], [(0, 1, 2, 3)])
        E = [i * q for i in range(nv + 1)] + [nv * q + j for j in range(1, nu + 1)] + [i * q + nu for i in range(nv - 1, -1, -1)] + [j for j in range(nu - 1, 0, -1)]
        for a, b in zip(E, E[1:] + E[:1]): s.add('saile', [G[0][a], G[0][b], G[1][b], G[1][a]], [(0, 1, 2, 3)])
    SW = math.radians(-24); c_, q_ = math.cos(SW), math.sin(SW)
    sail((mx - .022, 0, .505), (mx - .020, 0, .130), (-.150, 0, .150), .040, SW); sail((mx + .016, 0, .485), (mx + .115, 0, .155), (mx + .018, 0, .125), .030, SW); sail((-.178, 0, .275), (-.140, 0, .142), (-.238, 0, .165), .016, SW * .5, px=-.150, nu=6, nv=6)
    s.beam('mast', (mx - .175 * c_, -.175 * q_, .138), (mx + .02 * c_, .02 * q_, .122), .010, .009); s.beam('mast', (mx - .050 * c_, -.050 * q_, .440), (mx + .030 * c_, .030 * q_, .446), .010, .010)            # 帆脚的横杆、桅上的短横杆
    a = math.radians(head); c, q = math.cos(a), math.sin(a)
    for k, (v, F) in s.d.items(): m.add(k, [(X + p[0] * c - p[1] * q, Y + p[0] * q + p[1] * c, p[2]) for p in v], F)

# ---------- 散石 ----------
def heaps(m, r):
    for x, y, n, sp, kinds in ((-.86, .12, 7, .055, SALT), (-.30, .32, 8, .060, CHIP), (-.33, .47, 5, .045, SALT), (.42, .12, 8, .060, SALT), (.80, .18, 6, .050, CHIP), (-.36, -.62, 8, .065, SALT), (-.44, -.70, 5, .040, CHIP), (.52, -.80, 6, .050, SALT), (.34, -.22, 5, .040, NECK), (-.66, -.58, 4, .040, SALT)):
        for i in range(n): s = r.uniform(.016, .034) * (1.35 if i == 0 else 1); stone(m, r, x + r.gauss(0, sp), y + r.gauss(0, sp * .7), s * .3, s * 1.25, s, s * r.uniform(.6, 1.), 7, kinds, (12, 8))

def build(m):
    r = random.Random(17); pillar(m, random.Random(4), -.55, .35, .62, .27, .58, 1); pillar(m, random.Random(9), .55, .42, .44, .18, .46, -1); pillar(m, random.Random(12), .74, -.08, .35, .155, .50, 1); pillar(m, random.Random(23), -.10, .66, .27, .125, .52, -1)
    slab(m, r); ribs(m, r); skull(m, r); ship(m, r); heaps(m, r)

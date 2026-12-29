"""黑流树海：密林空地上的一台白色巨大机器。照官方图 references/near/bolivar/Avg_bg_75_mini05_provingground.png 搭，树照 Avg_bg_75_mini04_treedeep.png。
机器从下往上：三级圆台 → 一圈斜靠的厚板 → 细颈 → 粗鼓 → 光球 → 歪着的白色厚圆环，右上叠方块；左边一根细柱加横臂、右边一块厚的深色吊板把圆环抓住。
圆环故意南边翘起来 11 度：一来镜头从上往下看，不翘就把光球挡死了；二来顶面朝着太阳，能多吃一点光。"""
from citykit import *
MAT = {'white': ('#bcc8d0', .55, 0), 'pale': ('#cfd9de', .5, 0), 'grey': ('#93a0a8', .6, 0), 'grey2': ('#6d7a83', .7, 0), 'dark': ('#2b3238', .6, 0), 'dark2': ('#3b454d', .65, 0), 'cable': ('#1d2328', .6, 0), 'wire': ('#7c342c', .7, 0), 'mark': ('#dccf96', .6, 0),
       'ball': ('#b7c6ff', .5, 1.9), 'ball2': ('#9384ee', .5, 1.5), 'halo': ('#aebcf0', .6, .45), 'screen': ('#dfe6f2', .4, .25),
       'con': ('#828d92', .8, 0), 'con2': ('#626d73', .85, 0), 'con3': ('#4b5459', .9, 0), 'mud': ('#37312c', .8, 0), 'mud2': ('#544839', .85, 0), 'moss': ('#2b3620', .95, 0), 'moss2': ('#3f4e2a', .95, 0), 'rock': ('#857b66', .9, 0), 'water': ('#1f2c33', .06, 0),
       'leaf1': ('#1b2714', .95, 0), 'leaf2': ('#33481f', .9, 0), 'leaf3': ('#4a652b', .9, 0), 'leaf4': ('#6a8538', .9, 0),
       'cool1': ('#172418', .95, 0), 'cool2': ('#28401f', .9, 0), 'cool3': ('#3b5a2c', .9, 0), 'cool4': ('#55773a', .9, 0), 'bark': ('#665d50', .9, 0), 'bare': ('#7c7565', .9, 0), 'flower': ('#84202c', .7, 0), 'flower2': ('#a42e3a', .7, 0)}
MX, MY, UP = 0, .06, .035                                                                       # 机器的中心；整座垫高一点，免得地面起伏的低处被外面的地形盖住
PI = math.pi

# ── 基本造型 ─────────────────────────────────────
_h = random.Random(29); _T = [_h.random() for _ in range(4096)]
def _l(i, j, s): return _T[(i * 73 + j * 179 + s * 911) & 4095]
def vn(x, y, s=0): i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (_l(i, j, s) * (1 - u) + _l(i + 1, j, s) * u) * (1 - v) + (_l(i, j + 1, s) * (1 - u) + _l(i + 1, j + 1, s) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .6 + vn(x * 2.2, y * 2.2, s + 1) * .4
def spline(P, n):
    """过这几个点的一条顺滑曲线，每段切 n 份"""
    o = []; Q = [P[0]] + list(P) + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    return o + [tuple(P[-1])]
def unit(v): L = math.sqrt(sum(c * c for c in v)) or 1; return tuple(c / L for c in v)
def cross(a, b): return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]
def tube(m, k, P, R, n=5):
    """沿 P 走的一根管子，R 是每个点的粗细（或一个数）：电缆、树干、树枝都用它"""
    R = [R] * len(P) if isinstance(R, (int, float)) else R; V = []; F = []; u = None
    for i, p in enumerate(P):
        t = unit(tuple(b - a for a, b in zip(P[max(0, i - 1)], P[min(len(P) - 1, i + 1)])))
        if u is None: u = unit(cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0)))
        else: d = sum(a * b for a, b in zip(u, t)); u = unit(tuple(a - d * b for a, b in zip(u, t)))
        w = cross(t, u); V += [tuple(p[c] + R[i] * (u[c] * math.cos(j * 2 * PI / n) + w[c] * math.sin(j * 2 * PI / n)) for c in range(3)) for j in range(n)]
    for i in range(len(P) - 1): F += [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for j in range(n)]
    m.add(k, V, F + [tuple(range((len(P) - 1) * n, len(P) * n)), tuple(range(n))[::-1]])
def lathe(m, k, prof, n=48, x=0, y=0, a0=0, a1=2 * PI):
    """把一条剖面 [(半径, 高)] 转一圈；从外侧底下往上、再往里写，面就朝外"""
    full = a1 - a0 > 6.28; c = n if full else n + 1; V = [(x + r * math.cos(a0 + (a1 - a0) * j / n), y + r * math.sin(a0 + (a1 - a0) * j / n), z) for r, z in prof for j in range(c)]
    m.add(k, V, [(i * c + j, i * c + (j + 1) % c, i * c + c + (j + 1) % c, i * c + c + j) for i in range(len(prof) - 1) for j in range(n)])
def ball(m, k, x, y, z, r, a0=0, a1=2 * PI, n=28, lo=-PI / 2, hi=PI / 2, j=12): lathe(m, k, [(max(1e-4, r * math.cos(lo + (hi - lo) * i / j)), z + r * math.sin(lo + (hi - lo) * i / j)) for i in range(j + 1)], n, x, y, a0, a1)
def put(out, m, f):
    """把一组零件整个挪一下、歪一下再放进去"""
    for k, (v, q) in m.d.items(): out.add(k, [f(*p) for p in v], q)
def slab(m, k, a, r0, z0, r1, z1, w0, w1, t):
    """绕中心摆的一块厚板：方位 a，下沿在 (半径 r0, 高 z0)、上沿在 (r1, z1)，下宽 w0 上宽 w1，厚 t（往里）"""
    c, s = math.cos(a), math.sin(a); P = lambda r, q, z: (r * c - q * s, r * s + q * c, z); v = [P(r0, -w0 / 2, z0), P(r0, w0 / 2, z0), P(r1, w1 / 2, z1), P(r1, -w1 / 2, z1), P(r0 - t, -w0 / 2, z0), P(r0 - t, w0 / 2, z0), P(r1 - t, w1 / 2, z1), P(r1 - t, -w1 / 2, z1)]
    m.add(k, v, [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (1, 5, 6, 2), (4, 0, 3, 7)])

# ── 机器 ─────────────────────────────────────────
RING = .775; TILT = math.radians(11)                                                             # 圆环底面多高、南边翘多少
def tilt(x, y, z):
    """圆环局部坐标 → 机器坐标：先往东歪一点点，再把南边翘起来"""
    e = math.radians(-3); x, z = x * math.cos(e) - z * math.sin(e), x * math.sin(e) + z * math.cos(e); y, z = y * math.cos(TILT) + z * math.sin(TILT), -y * math.sin(TILT) + z * math.cos(TILT); return x, y, z + RING
def ring(out):
    m = M(); R = .178
    lathe(m, 'grey', [(.10, .012), (.118, 0), (.150, 0), (R - .004, .016), (R - .004, .042)], 64); lathe(m, 'white', [(R - .004, .042), (R, .044), (R, .104), (R - .014, .126)], 64); lathe(m, 'pale', [(R - .014, .126), (.122, .130), (.116, .122)], 64)
    lathe(m, 'dark', [(.116, .110), (.116, .142), (.110, .150), (.098, .150), (.094, .140)], 48); lathe(m, 'dark2', [(.094, .136), (.060, .146), (.058, .156), (.052, .150), (1e-4, .152)], 40)       # 顶上露出来的深色内盖，微微鼓
    lathe(m, 'halo', [(1e-4, .010), (.10, .012)][::-1], 32)                                        # 底面映着光球的光
    q = lambda a, r: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    A = (-88, -58, -22, 2); O = [q(-88, .188), q(-58, .206), q(-22, .212), q(2, .196)]; I = [q(a, .118) for a in A]     # 右前方叠着的方块：三个折面，比环高出一截
    for i in range(3): m.prism('white' if i != 1 else 'pale', [O[i], O[i + 1], I[i + 1], I[i]], .048, .166 - (.012 if i == 2 else 0))
    for i in range(3):
        (x0, y0), (x1, y1) = O[i], O[i + 1]; L = math.hypot(x1 - x0, y1 - y0); nx, ny = (y1 - y0) / L, -(x1 - x0) / L; at = lambda t, o: (x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o)
        for t, z in ((.13, .064), (.87, .064), (.13, .140), (.87, .140)) if i != 1 else (): m.beam('dark2', (*at(t - .07, .001), z), (*at(t + .07, .001), z), .006, .013)
        if i == 1: m.beam('dark', (*at(.36, .001), .098), (*at(.72, .001), .098), .010, .030); m.beam('grey', (*at(.05, .002), .046), (*at(.95, .002), .046), .012, .016)
    m.box('grey', *q(-40, .158), .160, .060, .100, .020, math.radians(-40)); m.box('dark2', *q(-40, .158), .178, .030, .058, .012, math.radians(-40)); m.box('white', *q(18, .170), .040, .050, .080, .100, math.radians(18)); m.box('grey2', *q(18, .170), .140, .030, .046, .010, math.radians(18))                                                          # 方块顶上的几件东西，从上往下看才分得出层次
    lathe(m, 'grey2', [(.181, .055), (.181, .063)], 24, 0, 0, math.radians(100), math.radians(262))                                  # 环身上一道缝
    a = math.radians(-116); x, y = q(-116, .1805); d = .0125; m.add('mark', [(x - d * math.sin(a) * s, y + d * math.cos(a) * s,   .085 + d * t) for s, t in ((0, -1), (1, 0), (0, 1), (-1, 0))], [(0, 1, 2, 3)])                       # 官方图环身上那个淡黄的菱形
    put(out, m, tilt)
def column(m):
    lathe(m, 'dark', [(.200, .322), (.206, .326), (.206, .340), (.198, .346), (.09, .346)], 40)
    lathe(m, 'grey', [(.108, .34), (.100, .362), (.100, .394), (.112, .404)], 40); lathe(m, 'dark2', [(.112, .404), (.146, .404), (.146, .414)], 48)
    lathe(m, 'white', [(.146, .414), (.146, .452)], 48); lathe(m, 'grey2', [(.146, .452), (.142, .454), (.142, .461), (.146, .463)], 48); lathe(m, 'white', [(.146, .463), (.146, .520), (.138, .530)], 48); lathe(m, 'pale', [(.138, .530), (.104, .532)], 48)          # 粗鼓，腰上一道缝
    lathe(m, 'grey', [(.104, .532), (.098, .556), (.092, .560)], 40); lathe(m, 'dark', [(.092, .560), (.070, .560), (.066, .552)], 40); lathe(m, 'halo', [(.066, .553), (1e-4, .556)], 32)                                                                         # 球底下的浅碗，映着光
    for i in range(10): a = i * PI / 5 + .2; slab(m, 'grey', a, .152, .420, .152, .512, .016, .016, .012) if i % 5 != 2 else None                                                   # 鼓身的竖条
def base(m):
    Z = .115
    lathe(m, 'dark', [(.185, Z), (.160, .33)], 24)                                              # 板缝里露出来的黑
    for i in range(6):
        a = -PI / 2 + PI / 6 + i * PI / 3; c, q = math.cos(a), math.sin(a); f = lambda r, w, z: (r * c - w * q, r * q + w * c, z); slab(m, 'white', a, .262, Z, .204, .322, .165, .118, .052); slab(m, 'grey', a, .268, Z, .258, .155, .172, .163, .02)           # 斜靠着的厚板，脚下一道灰的垫边
        slab(m, 'grey', a, .2445, .190, .2205, .275, .060, .050, .006)                               # 板面一块凹进去的盖板
        w = .092; tube(m, 'grey2', [f(.262, w, Z), f(.202, w * .74, .328)], .010, 5)
        b = a + PI / 6; t = lambda r, w, z: (r * math.cos(b) - w * math.sin(b), r * math.sin(b) + w * math.cos(b), z)
        for o in (-.026, .026): m.beam('dark2', t(.196, o, Z), t(.176, o, Z), .022, .205)
        m.box('grey2', *t(.205, 0, Z)[:2], Z, .030, .050, .052 + .03 * (i % 3), b)
def stage(m):
    lathe(m, 'con3', [(.425, -.3), (.420, .010)], 56)
    for i, (r, z) in enumerate(((.420, .034), (.372, .072), (.326, .108))): lathe(m, 'con2', [(r, z - .040), (r, z - .010)], 56); lathe(m, 'con', [(r, z - .010), (r + .006, z - .009), (r + .006, z), (r - .06, z)], 56)
    lathe(m, 'con2', [(.30, .108), (.30, .116), (1e-4, .116)], 48)
    for a, w, d, h, k in ((-158, .10, .04, .040, 'grey2'), (-141, .05, .036, .052, 'grey'), (-94, .085, .030, .024, 'grey2'), (-38, .10, .038, .030, 'grey2'), (-168, .04, .05, .06, 'dark2'), (172, .05, .05, .045, 'grey')):     # 台上贴着基座的几只机箱
        a = math.radians(a); q = .298 if h > .04 else .318; m.box(k, q * math.cos(a), q * math.sin(a), .108, w, d, h, a + PI / 2)
def crate(m, x, y, z, w, d, h, a=0, k='dark'):
    """深色集装箱：四面有竖棱，顶上一圈边"""
    c, s = math.cos(a), math.sin(a); f = lambda u, v: (x + c * u - s * v, y + s * u + c * v); m.box(k, x, y, z, w, d, h, a); n = max(3, round(w / .021))
    for i in range(n): u = -w / 2 + (i + .5) * w / n; [m.box('dark2', *f(u, q * d / 2), z + .008, w / n * .5, .008, h - .016, a) for q in (-1, 1)]
    for i in range(max(2, round(d / .021))): v = -d / 2 + (i + .5) * d / max(2, round(d / .021)); [m.box('dark2', *f(q * w / 2, v), z + .008, .008, .010, h - .016, a) for q in (-1, 1)]
    m.box('dark2', x, y, z + h, w + .012, d + .012, .010, a); [m.box('grey2', *f(-w / 2 + (i + .5) * w / 3, 0), z + h + .010, w / 3 * .62, d * .72, .004, a) for i in range(3)]
def frame(m):
    """抓住圆环的支架和挂在上面的电缆"""
    P = lambda a, r, z: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)
    # 右前：从方块底下吊下来的一块厚板，上窄下宽，一直搭到粗鼓的腰
    a = math.radians(-40); slab(m, 'dark', a, .205, .430, .212, .850, .128, .098, .050)
    c, s = math.cos(a), math.sin(a); f = lambda r, w, z: (r * c - w * s, r * s + w * c, z); [tube(m, 'dark2', [f(.206, q, .445), f(.213, q * .8, .835)], .0075, 4) for q in (-.034, 0, .034)]          # 吊板上三道竖棱
    tube(m, 'grey', [P(-20, .222, .60), P(-18, .226, .90)], .011, 6); tube(m, 'dark', [P(-20, .222, .35), P(-20, .222, .60)], .009, 6)               # 吊板旁边的液压杆
    for b in (-52, -30): tube(m, 'dark', [P(b, .190, .44), P(b, .185, .33)], .010, 5)
    # 右后：两根斜撑
    tube(m, 'dark', [P(14, .265, .115), P(12, .235, .52), P(10, .200, .84)], .014, 6); tube(m, 'dark', [P(30, .30, .115), P(16, .238, .50)], .012, 6); m.box('dark2', *P(12, .225, .60), .05, .05, .10, .2)
    # 左边：细高柱、白色柱头、伸向圆环的横臂、折向粗鼓的斜臂
    L = -.300; m.box('dark', L, -.020, .108, .040, .050, .05); tube(m, 'dark', [(L + .018, -.020, .115), (L, -.020, .50), (L - .006, -.020, .90)], .0125, 6)
    m.box('white', L - .006, -.020, .800, .034, .044, .120); m.box('grey', L + .002, -.022, .770, .046, .052, .034)
    m.beam('dark', (L, -.020, .838), (-.165, -.012, .850), .044, .044); m.beam('dark2', (L + .02, -.020, .882), (-.17, -.012, .894), .026, .012)
    tube(m, 'dark', [(L + .010, -.022, .78), (L + .045, -.030, .62), (L + .075, -.035, .53), (-.150, -.030, .485)], [.017, .021, .023, .020], 6); m.box('white', L + .030, -.030, .735, .042, .042, .040, .2); m.box('grey', -.160, -.030, .462, .034, .046, .046)
    # 电缆：几圈挂在左柱上，几根从鼓顶搭下来到基座
    C = lambda *p, w=.0068, k='cable': tube(m, k, spline(p, 5), w, 5)
    C((L, -.035, .60), (L - .055, -.055, .52), (L - .060, -.060, .40), (L - .010, -.045, .345), (L + .012, -.040, .42)); C((L + .01, -.035, .66), (L - .030, -.060, .56), (L - .036, -.062, .44), (L + .004, -.040, .38))
    C((L + .02, -.03, .585), (-.235, -.060, .565), (-.170, -.080, .600), (-.120, -.080, .575), (-.095, -.070, .535)); C((-.215, -.05, .56), (-.185, -.095, .52), (-.165, -.120, .42), (-.175, -.150, .30), (-.215, -.190, .13))
    C((-.075, -.085, .545), (-.092, -.118, .553), (-.112, -.150, .50), (-.090, -.170, .36), (-.050, -.215, .27), (-.030, -.285, .12)); C((.018, -.105, .543), (.024, -.142, .552), (.030, -.170, .47), (.020, -.170, .37), (.060, -.225, .24), (.075, -.29, .12))
    C(P(-24, .225, .50), P(-22, .270, .42), P(-20, .285, .33), P(-22, .262, .24), P(-26, .31, .12)); C(P(-14, .215, .66), P(-8, .285, .56), P(-8, .290, .42), P(-12, .235, .35))
    C((L + .005, -.03, .345), (L - .03, -.07, .22), (L - .02, -.10, .13), (-.36, -.16, .085), (-.40, -.20, .02)); C((.095, -.195, .335), (.115, -.215, .28), (.120, -.245, .18), (.13, -.27, .118), k='wire', w=.0065)
def machine(out):
    m = M(); stage(m); base(m); column(m); frame(m); ring(m)
    ball(m, 'ball', 0, -.016, .617, .058); ball(m, 'ball2', 0, -.016, .617, .0588, math.radians(196), math.radians(238), 5, -.95, .75, 8)                        # 光球，左边一弯淡紫
    crate(m, .318, .075, .108, .105, .110, .205); m.add('grey', [(.375, .02, .0), (.52, -.01, .0), (.385, .02, .20), (.375, .06, .0), (.52, .03, .0), (.385, .06, .20)], [(0, 1, 2), (4, 3, 5), (1, 4, 5, 2), (0, 2, 5, 3)])                                          # 右边贴着基座的高箱子，再往右一片三角斜板
    put(out, m, lambda x, y, z: (x + MX, y + MY, z * .94 + UP if z > -.1 else z))                             # 总高压到 0.96 左右

# ── 地 ───────────────────────────────────────────
def rim(a): return .96 + .05 * math.sin(3 * a + .6) + .045 * math.sin(5 * a + 2.2) + .03 * math.sin(8 * a + 1.1)                      # 林子的外沿，歪的
def reach(x, y): return math.hypot(x, y) / rim(math.atan2(y, x))
POOL = [(-.33, -.665, .165, .080, .22), (.20, -.63, .13, .055, -.25), (.01, -.84, .095, .042, .1)]
def pool(x, y): return min(math.hypot((dx * math.cos(a) + dy * math.sin(a)) / w, (-dx * math.sin(a) + dy * math.cos(a)) / d) * (1 + .5 * (fb(x * 9, y * 9, 50 + i) - .5)) for i, (px, py, w, d, a) in enumerate(POOL) for dx, dy in ((x - px, y - py),))
def gz(x, y):
    """地面高度：机器脚下平，林子里有起伏，到边上沉下去"""
    q = min(1, max(0, math.hypot(x - MX, y - MY) - .43) * 5); e = reach(x, y); return UP - .014 * q + q * (.062 * (fb(x * 3.2 + 2, y * 3.2, 11) - .45) + .022 * (vn(x * 13, y * 13, 12) - .5)) - .62 * max(0, e - .84) ** 1.2 - .034 * min(1, max(0, 1.25 - pool(x, y)) * 2.2)
def open_(x, y):
    """空地：机器一圈，加上往南敞开的口子；负的在空地里"""
    d = math.hypot(x - MX, y - MY) - .47; w = .42 - .55 * max(0, -.74 - y) + .16 * (vn(y * 5 + x, 3 + (x > 0) * 4, 21) - .5); return min(d, max(abs(x + .02) - w, y + .1))
def ground(m):
    g = .030; I = range(-40, 41); P = {(i, j): (i * g + .35 * g * math.sin(j * 2.1 + i), j * g + .35 * g * math.sin(i * 1.7 + j * .6)) for i in I for j in I}; E = {q: reach(*p) for q, p in P.items()}; S = {k: ([], [], {}) for k in ('mud', 'mud2', 'moss', 'moss2')}
    for i in I[:-1]:
        for j in I[:-1]:
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; x, y = i * g, j * g
            if min(E[c] for c in q) > 1.22: continue
            e = fb(x * 5, y * 5, 31); o = open_(x, y); t = abs(x - .02 - .10 * math.sin(y * 5)) + .22 * (vn(x * 9, y * 9, 33) - .5); k = 'mud' if pool(x, y) < 1.3 else 'mud2' if t < .10 and -1 < y < -.3 else ('moss2' if e > .58 else 'moss') if o > .10 or e > .50 else 'mud2' if e < .36 else 'mud'; V, F, ix = S[k]
            for c in q:
                if c not in ix: ix[c] = len(V); V.append((*P[c], gz(*P[c])))
            F.append(tuple(ix[c] for c in q))
    for k, (V, F, _) in S.items(): m.add(k, V, F)
    for i, (px, py, w, d, a) in enumerate(POOL):
        N = 26; p = []
        for j in range(N): t = j * 2 * PI / N; k = 1 + .45 * (vn(math.cos(t) * 2 + 4 * i, math.sin(t) * 2, 40) - .5); X, Y = w * k * math.cos(t), d * k * math.sin(t); p.append((px + X * math.cos(a) - Y * math.sin(a), py + X * math.sin(a) + Y * math.cos(a)))
        z = gz(px, py) + .016; m.prism('water', p, z - .05, z)
def stone(m, r, x, y, s, k='rock'):
    z = gz(x, y); n = 6; a = r.uniform(0, 6); f = r.uniform(.55, .80); A = [(s * r.uniform(.72, 1.22), a + (i + r.uniform(-.25, .25)) * 2 * PI / n) for i in range(n)]; V = [(x + q * math.cos(t), y + q * f * math.sin(t), z - .02) for q, t in A] + [(x + q * .86 * math.cos(t), y + q * f * .86 * math.sin(t), z + s * r.uniform(.30, .46)) for q, t in A] + [(x + q * .42 * math.cos(t), y + q * f * .42 * math.sin(t), z + s * r.uniform(.52, .78)) for q, t in A]
    m.add(k, V[:2 * n], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); m.add('rock' if s > .034 else 'moss2', V[n:], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))])
def yard(m, r):
    """空地上的东西：左边带两块屏幕的操作台和黑机柜，右边三只集装箱，贴地的电缆、石头、倒木"""
    x, y = -.300, -.455; z = gz(x, y); m.box('white', x, y, z + .056, .155, .066, .010); [m.box('grey2', x + q * .060, y + .004, z - .03, .020, .046, .088) for q in (-1, 1)]; m.box('grey', x + .045, y + .008, z + .066, .046, .036, .052)
    for q in (0, 1):
        u = x - .054 + q * .056; P = [(u - .026, y - .004, z + .070), (u + .026, y - .004, z + .070), (u + .026, y + .026, z + .118), (u - .026, y + .026, z + .118)]; m.add('dark', P + [(a, b + .012, c - .004) for a, b, c in P], [(0, 1, 2, 3), (3, 2, 6, 7), (1, 5, 6, 2), (4, 0, 3, 7)]); m.add('screen', [(u + (a - u) * .84, b + (y + .011 - b) * .16 - .0012, c + (z + .094 - c) * .16 + .0012) for a, b, c in P], [(0, 1, 2, 3)])
    m.box('grey', x - .012, y - .018, z + .066, .060, .016, .006)
    x, y = -.150, -.480; z = gz(x, y); m.box('dark', x, y, z - .03, .062, .060, .178); m.box('dark2', x, y, z + .146, .068, .066, .010); [m.box('dark2', x + q * .019, y - .031, z + .008, .010, .006, .132) for q in (-1, 0, 1)]
    for x, y, a, w, h in ((.355, -.430, .06, .150, .092), (.480, -.520, .02, .140, .092), (.470, -.395, .06, .075, .110)): crate(m, x, y, gz(x, y) - .02, w, .074, h, a)
    G = lambda *p, k='cable', w=.0072: tube(m, k, [(x, y, max(gz(x, y), .032 + UP if math.hypot(x - MX, y - MY) < .427 else -1, .068 + UP if math.hypot(x - MX, y - MY) < .382 else -1, .102 + UP if math.hypot(x - MX, y - MY) < .336 else -1) + .006) for x, y in spline(p, 14)], w, 5)
    G((-.06, -.27), (-.08, -.37), (-.11, -.41), (-.14, -.45)); G((-.075, -.27), (-.10, -.37), (-.14, -.40), (-.17, -.44)); G((-.10, -.26), (-.13, -.36), (-.19, -.40), (-.27, -.42), (-.32, -.44)); G((-.12, -.49), (-.04, -.47), (.06, -.475), (.12, -.46), (.20, -.45), (.29, -.44)); G((-.12, -.51), (-.02, -.51), (.10, -.515), (.26, -.52), (.42, -.53)); G((.10, -.26), (.12, -.36), (.17, -.40), (.24, -.41), (.30, -.42))
    for x, y, s in ((-.45, -.47, .050), (-.505, -.51, .034), (-.42, -.535, .028), (-.13, -.665, .044), (-.085, -.70, .026), (-.21, -.785, .034), (.07, -.71, .036), (.115, -.735, .024), (.35, -.68, .048), (.40, -.71, .026), (-.10, -.87, .036), (.23, -.86, .050), (.285, -.835, .028), (.18, -.885, .022)): stone(m, r, x, y, s)
    for p, w in ((((.38, -.60, .02), (.29, -.66, .055), (.19, -.73, .035)), .017), (((-.58, -.80, .03), (-.44, -.83, .05), (-.30, -.80, .02)), .019)): tube(m, 'bark', [(x, y, gz(x, y) + z) for x, y, z in spline(p, 4)], [w * (1 - .05 * i) for i in range(9)], 7)

# ── 树 ───────────────────────────────────────────
LOOK = [(-.38, -.455, .06), (-.30, -.455, .06), (-.22, -.455, .06), (-.15, -.48, .10), (.29, -.43, .04), (.36, -.43, .04), (.42, -.43, .04), (.42, -.52, .04), (.48, -.52, .04), (.54, -.52, .04), (.33, .12, .20), (-.31, .04, .30), (-.74, -.64, .18), (-.54, -.65, .12), (.72, -.76, .16), (.54, -.76, .12)] + [(MX + .40 * math.cos(math.radians(a)), MY + .40 * math.sin(math.radians(a)), .03) for a in range(-172, 0, 12)]        # 不许被树挡住的点
def hides(x, y, h, W):
    """这棵树从镜头方向看过去，会不会盖住机器、操作台、集装箱：往上长 1 等于往北挪 1.05"""
    return any(abs(kx - x) < W * 1.25 and y - W * .8 < ky + 1.05 * kz < y + W * .95 + 1.15 * h for kx, ky, kz in LOOK if ky > y)
def clump(m, k, x, y, z, s, n, r):
    """一小撮叶子：中间鼓一点的不规则四边形，朝 n 歪"""
    t = unit(cross(n, (0, 0, 1)) if abs(n[2]) < .98 else (1, 0, 0)); b = cross(n, t); a = r.uniform(0, 6.28); V = [(x + n[0] * s * .35, y + n[1] * s * .35, z + n[2] * s * .35)]
    for i in range(4): q = s * r.uniform(.65, 1.35); c, d = math.cos(a + i * PI / 2) * q, math.sin(a + i * PI / 2) * q; V.append((x + t[0] * c + b[0] * d, y + t[1] * c + b[1] * d, z + t[2] * c + b[2] * d))
    m.add(k, V, [(0, i + 1, (i + 1) % 4 + 1) for i in range(4)])
def pad(m, r, x, y, z, R, f=.18, light=.5, fam='leaf', st=None):
    """一层扁的叶团：像一片云，东西方向长，上面微微鼓、朝北的边亮，南边和底下压暗，这样一层一层分得开"""
    st = st or r.uniform(.52, .80); sa = r.gauss(0, .45); ca, sb = math.cos(sa), math.sin(sa); ph = r.uniform(0, 6.28); lob = lambda t: 1 + .20 * math.sin(3 * t + ph) + .13 * math.sin(5 * t + ph * 2.3) + .06 * math.sin(9 * t + ph); tx, ty = r.uniform(-.14, .14), r.uniform(-.05, .16)
    def at(q, t, h): k = q * lob(t) * R; u, v = k * math.cos(t), k * st * math.sin(t); u, v = u * ca - v * sb, u * sb + v * ca; return x + u, y + v, z + h + u * tx + v * ty, u / R, v / R
    N = 11; T = [i * 2 * PI / N for i in range(N)]; V = [at(.86, t, 0)[:3] for t in T] + [at(.55, t, R * f * .7)[:3] for t in T] + [at(.5, t, -R * f * .5)[:3] for t in T]
    m.add(fam + '1', V, [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)] + [tuple(range(N, 2 * N))] + [((i + 1) % N, i, 2 * N + i, 2 * N + (i + 1) % N) for i in range(N)] + [tuple(range(2 * N, 3 * N))[::-1]])
    n = int(3.1 * R * R * st * 2.2 / (.0135 ** 2 * 2)) + 7
    for i in range(n):
        q = math.sqrt((i + .5) / n); X, Y, Z, u, v = at(q, i * 2.39996 + ph, R * f * (1 - q ** 2.2) + r.uniform(-.005, .008)); e = light + .48 * v / st + .08 * u + r.uniform(-.22, .22) - .12 * (q > .86 and v < 0); clump(m, fam + ('4' if e > .98 else '3' if e > .60 else '2' if e > .16 else '1'), X, Y, Z, r.uniform(.0095, .0175), unit((u * .7 + r.uniform(-.3, .3), v * .7 + r.uniform(-.3, .3), .9)), r)
    for i in range(max(5, int(R * 150))): t = r.uniform(PI, 2 * PI) if i % 3 else r.uniform(0, 6.28); X, Y, Z, u, v = at(r.uniform(.82, 1.02), t, -R * f * r.uniform(.3, 1.0) - .004); clump(m, fam + '1', X, Y, Z, r.uniform(.010, .016), unit((u, v, .15)), r)                 # 沿下沿垂着的一圈暗叶
def branch(m, r, p, q, w0, w1, bend=.25, k='bark', n=4):
    """从 p 到 q 的一根弯枝：先横着走再抬上去，中间拧一下"""
    d = tuple(b - a for a, b in zip(p, q)); L = math.sqrt(sum(c * c for c in d)); s = r.choice((-1, 1)) * bend * L; nx, ny = -d[1] / (L or 1), d[0] / (L or 1)
    P = spline([p, (p[0] + d[0] * .35 + nx * s, p[1] + d[1] * .35 + ny * s, p[2] + d[2] * .12), (p[0] + d[0] * .72 - nx * s * .5, p[1] + d[1] * .72 - ny * s * .5, p[2] + d[2] * .55), q], n); N = len(P); tube(m, k, P, [w0 + (w1 - w0) * i / (N - 1) for i in range(N)], 5); return P
def twig(m, r, p, a, L, w, k='bark'):
    """伸到叶子外面的一截光枝，头上分个叉"""
    f = lambda c, d, l, up: (c[0] + math.cos(d) * l, c[1] + math.sin(d) * l, c[2] + up); A = f(p, a, L * .5, L * .10); B = f(A, a + .5, L * .5, L * .28); tube(m, k, spline([p, A, B], 3), [w * (1 - .11 * i) for i in range(7)], 4); C = f(A, a - .7, L * .42, L * .22); tube(m, k, [A, C], [w * .7, w * .4], 4)
def roots(m, r, x, y, w, k='bark'):
    z = gz(x, y); a = r.uniform(0, 6.28)
    for i in range(4): t = a + i * 1.57 + r.uniform(-.4, .4); L = w * r.uniform(3, 5.5); f = lambda q, o: (x + math.cos(t + o) * L * q, y + math.sin(t + o) * L * q); A, B = f(.5, .15), f(1, -.2); tube(m, k, spline([(x, y, z + w * 1.6), (*A, gz(*A) + w * .45), (*B, gz(*B) - w * .1)], 3), [w * .7 - w * .07 * j for j in range(7)], 4)
def tall(m, r, x, y, h, W, light, fam):
    """高树：干有点弯，三到五层扁叶团错开叠上去，层和层之间空出一截，露出枝干"""
    z = gz(x, y); w = .009 + .018 * h * .5 + .035 * W; lx, ly = r.uniform(-.12, .12) * h, r.uniform(-.10, .10) * h; T = spline([(x, y, z - .03), (x + lx * .9, y + ly * .2, z + h * .30), (x - lx * .3, y + ly, z + h * .62), (x + lx, y + ly * .6, z + h * .95)], 4); tube(m, 'bark', T, [w * (1.15 - .075 * i) for i in range(len(T))], 6)
    n = max(2, min(5, round(h * .62 / .095))); a = r.uniform(0, 6.28)
    for i in range(n):
        t = .42 + .58 * i / (n - 1); top = i == n - 1; c = T[min(len(T) - 1, round(t * (len(T) - 1)))]; R = W * (r.uniform(.50, .66) if top else r.uniform(.58, .82)); o = W * (.10 if top else r.uniform(.34, .56)); a += PI * r.uniform(.72, 1.05); px, py, pz = c[0] + o * math.cos(a), c[1] + o * .8 * math.sin(a), z + h * t + r.uniform(-.012, .012); L = light + .34 * (t - .7)
        if not top: branch(m, r, (c[0], c[1], max(z + .05, pz - .04 - .25 * o)), (px, py, pz - .004), w * .6, w * .3, .18, n=3)
        pad(m, r, px, py, pz, R, r.uniform(.09, .15), L, fam); q = a + r.uniform(1.3, 2.6) * r.choice((-1, 1))
        if r.random() < .75: pad(m, r, c[0] + W * .62 * math.cos(q), c[1] + W * .52 * math.sin(q), pz - r.uniform(.02, .05), R * r.uniform(.42, .62), .2, L - .08, fam)
        if r.random() < .5: q = r.uniform(-.3, PI + .3); twig(m, r, (px + R * .6 * math.cos(q), py + R * .45 * math.sin(q), pz - .004), q, R * r.uniform(.55, .9), .0062)
def low(m, r, x, y, h, W, light, fam, leafy=1.0, to=None):
    """矮树：干贴着地弯出去，枝子盘着横伸，叶团稀，看得见枝"""
    z = gz(x, y); w = .014 + .040 * W; a = r.uniform(0, 6.28) if to is None else to; s = r.choice((-1, 1)); f = lambda d, o, q: (x + math.cos(a) * d * W + math.cos(a + PI / 2) * o * W * s, y + math.sin(a) * d * W + math.sin(a + PI / 2) * o * W * s, z + q * h)
    T = spline([f(0, 0, -.1), f(-.12, .10, .30), f(.10, .22, .55), f(.42, .05, .52), f(.62, -.20, .66), f(.95, -.12, .78)], 4); N = len(T); tube(m, 'bark', T, [w * (1.1 - .85 * i / (N - 1)) for i in range(N)], 7); roots(m, r, x, y, w); limbs(m, r, T, z, h, W, w, a, s, light, fam, leafy)
def limbs(m, r, T, z, h, W, w, a, s, light, fam, leafy):
    N = len(T); ends = [T[-1]]
    for j, da, L, up in ((6, 1.5, .60, .35), (9, -1.1, .70, .32), (12, 1.0, .62, .36), (15, -1.4, .50, .22), (17, 1.3, .42, .18), (4, 2.7, .62, .42)):
        p = T[min(j, N - 1)]; b = a + s * da + r.uniform(-.4, .4); q = (p[0] + math.cos(b) * L * W, p[1] + math.sin(b) * L * W, min(z + h * 1.02, p[2] + up * h * r.uniform(.7, 1.2))); B = branch(m, r, p, q, w * .62, w * .24, .30); r.random() < leafy and ends.append(q); twig(m, r, B[len(B) // 2], b + r.choice((-1, 1)) * .9, .34 * W, max(.0062, w * .32)); twig(m, r, q, b, .30 * W, max(.006, w * .24))
    for q in ends: pad(m, r, *q, W * r.uniform(.34, .52), r.uniform(.14, .22), light, fam)
def coil(m, r, P, w, fam, light, pads, legs):
    """空地边上点名的老树，照 mini04：粗干横着盘过去，中间垂几条腿撑到地上"""
    T = spline([(x, y, gz(x, y) + z) for x, y, z in P], 5); N = len(T); knot = [w * (1.05 - .62 * i / (N - 1)) * (1 + .16 * math.sin(i * 1.9)) for i in range(N)]; tube(m, 'bark', T, knot, 8); roots(m, r, P[0][0], P[0][1], w)
    for t, dx, dy in legs: c = T[round(t * (N - 1))]; e = (c[0] + dx, c[1] + dy); tube(m, 'bark', spline([c, (c[0] + dx * .8, c[1] + dy * .3, c[2] * .62 + gz(*e) * .38), (*e, gz(*e) - .01)], 4), [w * (.55 - .03 * i) for i in range(9)], 6)
    for t, a, L, up, R in pads:
        c = T[round(t * (N - 1))]; q = (c[0] + math.cos(a) * L, c[1] + math.sin(a) * L, c[2] + up); B = branch(m, r, c, q, w * .55, w * .24, .32); twig(m, r, B[len(B) // 2], a + .9, L * .55, .0068); twig(m, r, B[len(B) // 3], a - 1.0, L * .5, .0066)
        if R: pad(m, r, *q, R, .17, light, fam)
        else: twig(m, r, q, a + .2, L * .5, .0064)
def bare(m, r, x, y, h):
    """没叶子的枯树，官方图远处那种灰白细枝"""
    z = gz(x, y); T = spline([(x, y, z - .03), (x + .03, y, z + h * .4), (x - .018, y + .01, z + h)], 4); tube(m, 'bare', T, [.013 * (1 - .085 * i) for i in range(len(T))], 5)
    for i in range(7): c = T[2 + i % 6]; a = i * 2.4 + r.uniform(-.4, .4); L = h * r.uniform(.20, .36); twig(m, r, c, a, L, .0072, 'bare')
def bush(m, r, x, y, s, light=.4, fam='leaf'): pad(m, r, x, y, gz(x, y) + s * .2, s, .5, light, fam, .85)
def flower(m, r, x, y, s):
    z = gz(x, y) + r.uniform(.016, .034); a = r.uniform(0, 6.28); tx, ty = r.uniform(-.3, .3), r.uniform(-.5, .0)
    for i in range(6): t = a + i * PI / 3; k = 'flower2' if i % 3 == 0 else 'flower'; c, d = math.cos(t), math.sin(t); m.add(k, [(x, y, z - s * .3), (x + (c * .55 - d * .38) * s, y + (d * .55 + c * .38) * s, z + s * .35), (x + c * s * 1.25 + tx * s, y + d * s * 1.25 + ty * s, z + s * r.uniform(.4, .8)), (x + (c * .55 + d * .38) * s, y + (d * .55 - c * .38) * s, z + s * .35)], [(0, 3, 2, 1)])
def forest(m, r):
    P = []; free = lambda x, y, W, k: all(math.hypot(x - a, y - b) > (W + c) * k for a, b, c in P); fam = lambda x, y: 'cool' if fb(x * 2.6 + 3, y * 2.6, 61) + r.uniform(-.12, .12) > .50 else 'leaf'
    coil(m, r, [(-.88, -.62, -.02), (-.85, -.62, .13), (-.74, -.64, .20), (-.64, -.62, .13), (-.54, -.65, .12), (-.47, -.69, .20), (-.53, -.74, .26), (-.62, -.72, .28)], .026, 'leaf', .55, ((.18, 2.2, .13, .09, .085), (.36, 1.2, .10, .10, .075), (1, 2.9, .10, .05, .085), (.72, -.5, .11, .03, 0), (.55, .9, .09, .07, 0)), ((.45, .02, -.06), (.66, .05, .02)))
    coil(m, r, [(.86, -.72, -.02), (.82, -.72, .12), (.72, -.76, .18), (.62, -.73, .12), (.52, -.76, .14), (.47, -.82, .21), (.54, -.86, .24)], .023, 'cool', .55, ((.20, .9, .13, .10, .085), (.40, 1.9, .10, .08, 0), (1, -.4, .11, .05, .080), (.66, 2.7, .11, .05, 0), (.52, -1.9, .09, .06, .05)), ((.50, -.02, -.05), (.72, -.05, .01)))
    P += [(-.72, -.62, .13), (-.54, -.66, .11), (.72, -.69, .12), (.54, -.74, .10)]
    for i in range(9000):
        a = r.uniform(0, 2 * PI); q = math.sqrt(r.uniform(.16, 1.25)); x, y = q * math.cos(a), q * math.sin(a); e = reach(x, y); o = open_(x, y)
        if e > 1.10 or o < .04: continue
        W = r.uniform(.17, .23) if i < 240 else r.uniform(.11, .16) if i < 2200 else r.uniform(.055, .095)
        if e > 1.0: W = min(W, .08)
        elif e > .9: W = min(W, .15)
        front = max(0, -.12 - y); h = (r.uniform(.47, .60) if W > .165 else r.uniform(.36, .54) if W > .10 else r.uniform(.22, .40)) * (1 - .50 * min(1, front * 1.4)) * (1 - .45 * max(0, min(1, (e - .72) / .35))) * (.84 if abs(x) < .34 and y > .3 else 1)
        if o < W * .62 or not free(x, y, W, .50) or hides(x, y, h, W): continue
        P.append((x, y, W)); light = .43 + .12 * max(0, y) + .42 * max(0, e - .55) + r.uniform(-.12, .10)
        low(m, r, x, y, h * .8, W * 1.3, light, fam(x, y), .8) if W > .10 and r.random() < (.14 if y > -.2 else .5) else tall(m, r, x, y, h, W, light, fam(x, y))
    for x, y, h in ((-.47, .33, .50), (.50, .42, .54), (.80, -.42, .36), (-.80, -.30, .40), (.10, .62, .62)): bare(m, r, x, y, h)
    n = 0
    for i in range(2600):                                                                      # 林子边和外沿的灌木，把边打碎
        a = r.uniform(0, 2 * PI); q = math.sqrt(r.uniform(.18, 1.40)); x, y = q * math.cos(a), q * math.sin(a); e = reach(x, y); o = open_(x, y)
        if e > 1.16 or pool(x, y) < 1.3 or o < -.02 or not (o < .09 or e > .88) or n > 190 or hides(x, y, .03, .03): continue
        bush(m, r, x, y, r.uniform(.022, .046), .35 + .2 * (e > .9), fam(x, y)); n += 1
    for x, y in ((-.44, -.52), (-.50, -.60), (-.16, -.585), (.36, -.56), (.26, -.74), (.42, -.62), (.10, -.80), (-.18, -.78), (.30, -.50), (-.46, -.40), (.60, -.56), (-.06, -.64), (-.40, -.84), (-.62, -.52)):          # 暗红的花，成丛
        for _ in range(r.randint(4, 8)):
            u, v = x + r.gauss(0, .030), y + r.gauss(0, .024)
            if pool(u, v) > 1.1: flower(m, r, u, v, r.uniform(.010, .0145))
        for _ in range(5): u, v = x + r.gauss(0, .04), y + r.gauss(0, .03); pool(u, v) > 1.1 and bush(m, r, u, v, r.uniform(.012, .022), .6)
    return P
def build(m): r = random.Random(11); ground(m); machine(m); yard(m, r); m.trees = len(forest(m, r))
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print('面数', sum(len(f) for v, f in m.d.values()), '用时', round(time.time() - t, 2), '树', m.trees); print({k: len(f) for k, (v, f) in m.d.items()}, set(m.d) - set(MAT))

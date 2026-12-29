"""采矿平台（不标名）：荒原上自己会走的采矿厂。照设定集《大地巡旅》5_200 那张大图搭：车头朝西（-X），一排带粗齿的巨轮，黑铁长平台，挂几块工程黄的围裙板；中间偏左最高的是两根顶上弯成钩的烟道，外面套一圈桁架；偏右是阶梯方楼和三根胖烟囱；两座锈红墩子上各伸一根桁架吊臂往左上去；车头两根黄传送臂平着往左；后半截矮，有罐、管、小井架，尾巴上一座方楼。
轮子着地 z=0，平台面 z=DK。"""
from citykit import *
MAT = {
    'blk': ('#424246', .65, 0), 'blk2': ('#514a45', .7, 0), 'blk3': ('#645e56', .7, 0), 'under': ('#1c1b1d', 1, 0), 'void': ('#17171a', 1, 0),
    'deck': ('#6a635a', .8, 0), 'deck2': ('#82796b', .8, 0), 'deck3': ('#545049', .8, 0), 'plate': ('#8d8679', .7, 0), 'edge': ('#8d8170', .7, 0),
    'rust': ('#7a4032', .75, 0), 'rust2': ('#96492f', .75, 0), 'rusty': ('#8a5a3a', .7, 0), 'orange': ('#ab4b23', .65, 0),
    'yellow': ('#b5953f', .6, 0), 'yellow2': ('#9a7c37', .65, 0), 'brass': ('#7a6138', .7, 0), 'boom': ('#784633', .7, 0), 'hub': ('#b5953f', .55, 0),
    'tyre': ('#302f31', .95, 0), 'lug': ('#4d4945', .95, 0), 'pipe2': ('#6d6a66', .55, 0), 'flue': ('#333438', .5, 0), 'steel': ('#7e7d79', .6, 0),
    'glow': ('#ffbe72', .7, 1.8)}
TAU = 2 * math.pi; DK = .36


# ---------- 造型 ----------
class F(M):
    """局部坐标：往里堆的东西先转 a 弧度、再挪到 (x,y,z)，落进外层"""
    def __init__(s, o, x=0, y=0, a=0, z=0): s.o, s.x, s.y, s.z, s.c, s.s = o, x, y, z, math.cos(a), math.sin(a)
    def add(s, k, v, f): s.o.add(k, [(s.x + s.c * x - s.s * y, s.y + s.s * x + s.c * y, s.z + z) for x, y, z in v], f)
def V3(p, q): return (q[0] - p[0], q[1] - p[1], q[2] - p[2])
def nrm(v): l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1; return (v[0] / l, v[1] / l, v[2] / l)
def crs(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def bar(m, k, p, q, w, h=None):
    """任意方向的方杆，两端是中心点"""
    h = h or w; u = nrm(V3(p, q)); s = (1, 0, 0) if abs(u[2]) > .96 else nrm(crs(u, (0, 0, 1))); t = crs(s, u)
    c = [tuple(o[i] + s[i] * a * w / 2 + t[i] * b * h / 2 for i in range(3)) for o in (p, q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.add(k, c, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])
def tube(m, k, pts, r, n=8, fil=.03):
    """弯管，折角磨圆"""
    P = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = V3(b, a), V3(b, c); lu, lv = math.dist(a, b), math.dist(b, c); f = min(fil, lu * .48, lv * .48); s = tuple(b[i] + u[i] / lu * f for i in range(3)); e = tuple(b[i] + v[i] / lv * f for i in range(3))
        for q in range(5): t = q / 4; P.append(tuple((1 - t) ** 2 * s[i] + 2 * t * (1 - t) * b[i] + t * t * e[i] for i in range(3)))
    P.append(pts[-1]); u = nrm(V3(P[0], P[1])); s = nrm(crs(u, (0, 0, 1) if abs(u[2]) < .9 else (0, 1, 0))); vs = []
    for i, p in enumerate(P):
        u = nrm(V3(P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)])); d = sum(a * b for a, b in zip(s, u)); s = nrm(tuple(s[j] - u[j] * d for j in range(3))); t = crs(u, s); vs += [tuple(p[j] + r * (s[j] * math.cos(q * TAU / n) + t[j] * math.sin(q * TAU / n)) for j in range(3)) for q in range(n)]
    c = len(P); m.add(k, vs, [(i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q) for i in range(c - 1) for q in range(n)] + [tuple(range(n - 1, -1, -1)), tuple((c - 1) * n + q for q in range(n))])
def lathe(m, k, x, y, prof, n=16):
    """(半径, 高) 的轮廓转一圈，顶上封口"""
    A = [i * TAU / n for i in range(n)]; v = [(x + r * math.cos(a), y + r * math.sin(a), z) for r, z in prof for a in A]; m.add(k, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)] + [tuple((len(prof) - 1) * n + j for j in range(n))])
def truss(m, k, p, q, w, w1=None, b=.012, n=5):
    """桁架：四根弦杆加之字斜杆"""
    w1 = w1 or w; u = nrm(V3(p, q)); s = (1, 0, 0) if abs(u[2]) > .96 else nrm(crs(u, (0, 0, 1))); t = crs(s, u); C = lambda f, a, c: tuple(p[i] + (q[i] - p[i]) * f + (s[i] * a + t[i] * c) * (w + (w1 - w) * f) / 2 for i in range(3)); K = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for a in K: bar(m, k, C(0, *a), C(1, *a), b)
    for i in range(n):
        for j in range(4): a, c = K[j], K[(j + 1) % 4]; a, c = (a, c) if (i + j) % 2 else (c, a); bar(m, k, C(i / n, *a), C((i + 1) / n, *c), b * .75)
def slab(m, k, pts, y0, y1): n = len(pts); m.add(k, [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])          # 竖着的板，(x,z) 轮廓
def bx(m, k, x0, x1, y0, y1, z0, z1): m.box(k, (x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0)
def corr(m, k, x0, x1, yf, zf, yb, zb, p=.0165, a=.0028, t=.009):
    """一张瓦楞铁皮：从前沿 (yf,zf) 到后沿 (yb,zb)，楞顺着坡走"""
    n = max(2, round((x1 - x0) / p)) * 2; v = []
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; e = a * (i % 2); v += [(x, yf, zf + e), (x, yb, zb + e), (x, yf, zf - t), (x, yb, zb - t)]
    m.add(k, v, [q for i in range(n) for q in ((4 * i, 4 * i + 4, 4 * i + 5, 4 * i + 1), (4 * i + 2, 4 * i + 6, 4 * i + 4, 4 * i), (4 * i + 1, 4 * i + 5, 4 * i + 7, 4 * i + 3))] + [(0, 1, 3, 2), (4 * n, 4 * n + 2, 4 * n + 3, 4 * n + 1)])
def rail(m, k, p, q, h=.024, sp=.05, b=.0095):
    L = math.dist(p, q); n = max(1, round(L / sp)); up = lambda P: (P[0], P[1], P[2] + h); bar(m, k, up(p), up(q), b)
    for i in range(n + 1): a = tuple(p[j] + (q[j] - p[j]) * i / n for j in range(3)); bar(m, k, a, up(a), b * .8)


def wheel(m, x, y, r, w, a=0, hub='hub', n=16):
    """巨轮：轴朝 y（转 a 弧度）。胎面是左右错开的粗齿，外侧面露出轮毂"""
    f = F(m, x, y, a); R = r * .86; N = 32; P = lambda q, rr, yy: (rr * math.cos(q), yy, r + rr * math.sin(q) - .012); ring = lambda k, p: f.add(k, [P(i * TAU / N, rr, yy) for rr, yy in p for i in range(N)], [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(len(p) - 1) for i in range(N)] + [tuple(range((len(p) - 1) * N, len(p) * N))])
    h = w / 2; ring('tyre', [(R * .5, h), (R, h * .92), (R, -h * .92), (R * .94, -h), (R * .60, -h), (R * .56, -h * .80), (R * .2, -h * .80)]); ring('lug', [(R * .80, -h), (R * .80, -h - .006), (R * .68, -h - .006), (R * .68, -h)]); ring('rust', [(R * .54, -h * .80), (R * .54, -h * .92), (R * .44, -h * .92), (R * .40, -h * .82)])
    ring(hub, [(R * .34, -h * .8), (R * .32, -h * 1.10), (R * .16, -h * 1.24), (.004, -h * 1.26)])
    for i in range(6): q = i * TAU / 6 + .3; f.add('blk3', [P(q + s, rr, yy) for rr, yy in ((R * .34, -h * .90), (R * .54, -h * .90)) for s in (-.12, .12)], [(0, 1, 3, 2)])
    for i in range(n * 2):          # 粗齿：外半边和内半边错开
        q = i * TAU / (n * 2); y0, y1 = (-h - .004, h * .10) if i % 2 else (-h * .10, h); d = TAU / (n * 2) * .74; k = 0
        v = [P(q + s * d, rr, yy) for rr in (R - .004, r) for s, yy in ((-1, y0), (1, y0), (1, y1), (-1, y1))]; f.add('lug', v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def ladder_truss(m, k, x, y, z0, z1, w, d, n, b=.016, ks=None):
    """直立的桁架笼：四根立杆、几圈横杆、之字斜杆"""
    C = [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]; h = (z1 - z0) / n
    for p in C: bar(m, k, (*p, z0), (*p, z1), b)
    for i in range(n + 1): [bar(m, k, (*C[j], z0 + h * i), (*C[(j + 1) % 4], z0 + h * i), b * .8) for j in range(4)]
    for i in range(n):
        for j in range(4): p, q = (C[j], C[(j + 1) % 4]) if (i + j) % 2 else (C[(j + 1) % 4], C[j]); bar(m, ks or k, (*p, z0 + h * i), (*q, z0 + h * (i + 1)), b * .7)
def hooked(m, k, x, y, z0, z1, r, dx, dn, lip='pipe2'):
    """顶上弯成钩的烟道：升到顶、横过去、再往下垂一点"""
    tube(m, k, [(x, y, z0), (x, y, z1 - r), (x + dx, y, z1 - r), (x + dx, y, z1 - r - dn)], r, 10, abs(dx) * .48); e = (x + dx, y, z1 - r - dn); lathe(m, lip, e[0], e[1], [(r * 1.25, e[2] - .004), (r * 1.25, e[2] + .014)], 10)
    n = int((z1 - z0) / .16); [lathe(m, lip, x, y, [(r * 1.18, z0 + .16 * i - .008), (r * 1.18, z0 + .16 * i + .008)], 10) for i in range(1, n)]
def panelrow(m, r, x0, x1, y, z0, z1, ks, w=(.05, .12), t=.010, gap=.005, void=.12):
    """一面朝南的墙：大小不一的钢板，之间留缝，偶尔一格是黑洞"""
    x = x0
    while x < x1 - .01:
        q = min(r.uniform(*w), x1 - x); q = x1 - x if x1 - x - q < .025 else q; c = r.random()
        if c < void: bx(m, 'void', x + gap, x + q - gap, y - .002, y, z0 + (z1 - z0) * .2, z1 - (z1 - z0) * .18)
        else:
            k = r.choice(ks); e = t * r.uniform(.6, 1.5); s = r.random() < .4 and z1 - z0 > .05; zz = z0 + (z1 - z0) * r.uniform(.4, .6) if s else z1; bx(m, k, x, x + q - gap, y - e, y, z0, zz - (gap if s else 0)); s and bx(m, r.choice(ks), x, x + q - gap, y - e * .7, y, zz, z1)
        x += q
def boom(m, p, q, w=.062, tail=None, mast=.17):
    """吊臂：锈红回转台、桁架臂、一根斜索，臂头挂钩"""
    truss(m, 'boom', p, q, w, w * .45, .0155, 9); m.box('blk2', q[0] - .01, q[1], q[2] - .012, .055, .040, .034); m.box('yellow', q[0] - .032, q[1], q[2] + .010, .040, .022, .014)
    t = (p[0] + .10, p[1], p[2] + mast); [bar(m, 'rust2', (p[0] + e, p[1] + s * .022, p[2] - .02), (t[0], t[1] + s * .012, t[2]), .015) for e in (.02, .12) for s in (-1, 1)]; bar(m, 'blk', t, (q[0] + .01, q[1], q[2] + .016), .012); bar(m, 'blk', t, (p[0] + .19, p[1], p[2] - .01), .012)
    bar(m, 'blk', (q[0], q[1], q[2]), (q[0], q[1], q[2] - .25), .010); m.box('rust2', q[0], q[1], q[2] - .285, .034, .030, .040)
def chute(m, x, y, z, s=.058):
    """吊在平台沿上的黄料斗：上宽下窄"""
    m.box('yellow2', x, y, z + s * .9, s * 1.12, s, .012); h = s / 2; m.add('yellow', [(x + a * h * e, y + b * h * e * .9, zz) for e, zz in ((.55, z), (1, z + s * .9)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)])


def hull(m, r):
    """底盘和平台：两层黑铁，边上板缝、管子、黄围裙板"""
    m.box('under', .06, 0, .10, 1.50, .46, .16); [m.box('under', -.205 + i * .335, 0, .12, .09, .60, .06) for i in range(4)]; [(m.box('blk2', -.037 + i * .335, -.335, .06, .050, .05, .18), m.box('blk3', -.037 + i * .335, -.345, .10, .075, .05, .040)) for i in range(3)]          # 轮子之间的黑影和轴
    O = [(-.66, -.30), (-.58, -.375), (.90, -.375), (.95, -.33), (.95, .33), (.90, .375), (-.58, .375), (-.66, .30)]; m.prism('blk', O, .235, .315); m.prism('blk2', [(x * .985 + .001, y * .95) for x, y in O], .315, DK); m.prism('deck3', [(x * .985 + .001, y * .95) for x, y in O], DK, DK + .002)
    panelrow(m, r, -.58, .90, -.375, .240, .312, ('blk2', 'blk3', 'blk2', 'rust', 'blk', 'blk3'), void=.10); [bx(m, 'edge', a, b, -.392, -.352, .312, .320) for a, b in ((-.58, -.10), (-.08, .44), (.46, .90))]; tube(m, 'pipe2', [(-.20, -.372, .336), (.90, -.372, .336)], .011, 7); tube(m, 'rusty', [(.30, -.366, .352), (.92, -.366, .352)], .009, 7)
    e = F(m, .95, 0, math.pi / 2); panelrow(e, r, -.33, .33, 0, .240, .312, ('blk2', 'blk3', 'rust', 'yellow2', 'blk3')); [bar(m, 'blk3', (x, -.372, .238), (x + d, -.350, .14), .016) for x in (-.037, .298, .633) for d in (-.07, .07)]
    # 平台面上的钢格板
    y = -.35
    while y < .34:
        x = -.62; d = r.uniform(.055, .095)
        while x < .92: w = r.uniform(.06, .15); w = min(w, .925 - x); r.random() < .82 and w > .03 and bx(m, r.choice(('deck', 'deck', 'deck2', 'blk3', 'deck3', 'rusty')), x, x + w - .008, y, min(y + d - .008, .345), DK, DK + r.choice((.004, .006, .010))); x += w
        y += d
    # 工程黄的围裙板：正面三块大的，一块斜翻出来
    def skirt(x0, x1, z0, z1, win=True):
        bx(m, 'yellow', x0, x1, -.402, -.375, z0, z1); bx(m, 'yellow2', x0 - .006, x1 + .006, -.412, -.372, z1, z1 + .012); win and [bx(m, 'void', x0 + (x1 - x0) * (i + .16) / 3, x0 + (x1 - x0) * (i + .84) / 3, -.405, -.402, z0 + (z1 - z0) * .50, z1 - (z1 - z0) * .16) for i in range(3)]; [bx(m, 'yellow2', x, x + .010, -.408, -.402, z0, z1) for x in (x0, x1 - .010)]
    skirt(-.02, .27, .205, .330); skirt(.56, .72, .222, .318, False); skirt(-.44, -.34, .225, .330, False)
    m.add('yellow', [(-.25, -.375, .345), (-.12, -.375, .345), (-.12, -.455, .245), (-.25, -.455, .245), (-.12, -.375, .245), (-.25, -.375, .245)], [(0, 3, 2, 1), (1, 2, 4), (0, 5, 3)])
    rail(m, 'edge', (-.56, -.352, DK), (-.02, -.352, DK), .036, .09, .013); rail(m, 'edge', (.24, -.352, DK), (.90, -.352, DK), .036, .09, .013); rail(m, 'edge', (.925, -.32, DK), (.925, .32, DK), .036, .1, .013)
def head(m, r):
    """车头：斜搭的大灰板、黄驾驶舱、两根平伸的传送臂、几道门形弯管"""
    m.box('blk2', -.66, .02, .16, .30, .60, .14); m.box('blk', -.66, .02, .30, .32, .62, .05)
    v = [(-.86, -.30, .335), (-.86, -.04, .335), (-.56, -.04, .475), (-.56, -.30, .475)]; m.add('plate', v + [(x, y, z - .018) for x, y, z in v], [(0, 3, 2, 1), (0, 4, 7, 3), (0, 1, 5, 4), (3, 7, 6, 2)]); [m.add('steel', [(a[0] + (b[0] - a[0]) * f + d, a[1], a[2] + (b[2] - a[2]) * f + .003) for d in (0,) for a, b, f in ((v[0], v[3], t), (v[0], v[3], t + .05))] + [(v[1][0] + (v[2][0] - v[1][0]) * f, v[1][1], v[1][2] + (v[2][2] - v[1][2]) * f + .003) for f in (t + .05, t)], [(0, 1, 2, 3)]) for t in (.22, .48, .74)]
    [bar(m, 'yellow', (v[0][0] + .30 * t, -.306, .30 + .14 * t - .035), (v[0][0] + .30 * t, -.306, .335 + .14 * t), .013) for t in (0, .33, .66, 1)]; bar(m, 'yellow', (-.86, -.308, .296), (-.56, -.308, .436), .015); bar(m, 'yellow', (-.86, -.308, .33), (-.56, -.308, .47), .013)
    bx(m, 'blk', -.56, -.44, -.30, -.02, DK, .475); bx(m, 'yellow', -.545, -.415, -.365, -.24, DK, .445); bx(m, 'plate', -.555, -.405, -.375, -.23, .445, .455); bx(m, 'void', -.535, -.425, -.368, -.365, .400, .432); m.add('yellow', [(-.62, -.33, .43), (-.555, -.33, .44), (-.555, -.40, .345), (-.63, -.40, .335)], [(0, 3, 2, 1)])
    # 传送臂：两根黄的平臂，头上滚筒，架在黄桁架墩上
    ladder_truss(m, 'yellow2', -.50, .17, DK, .52, .11, .20, 2, .016)
    for y, x0, z in ((.10, -.93, .505), (.24, -.86, .545)): m.beam('yellow', (-.36, y, z), (x0, y, z - .012), .034, .024); m.beam('blk', (-.38, y, z + .024), (x0 + .03, y, z + .014), .020, .006); m.box('brass', x0, y, z - .030, .030, .046, .044); m.box('blk', -.36, y, z - .02, .06, .05, .06); [m.box('brass', x0 + (-.36 - x0) * t, y, z - .016, .012, .042, .012) for t in (.25, .5, .75)]
    for x, y in ((-.42, .30), (-.36, .30), (-.30, .28)): tube(m, 'pipe2', [(x, y - .14, DK), (x, y - .14, .56), (x, y, .56), (x, y, DK)], .014, 8, .04)
def mid(m, r):
    """中段：二层机房，锈红吊机墩，最高的烟道架，阶梯方楼和三根胖烟囱"""
    bx(m, 'blk', -.40, .56, -.22, .30, DK, .455); bx(m, 'deck3', -.41, .57, -.235, .31, .455, .467); panelrow(m, r, -.40, .56, -.22, DK, .452, ('blk2', 'blk3', 'blk', 'rust', 'blk3'), (.045, .09), void=.26); [bx(m, r.choice(('deck', 'deck2', 'blk3')), x, x + .07, y, y + .06, .467, .474) for x in (-.38, -.29, -.20, .02, .10, .48) for y in (-.21, -.13, .06, .15, .24) if r.random() < .75]; rail(m, 'edge', (-.40, -.228, .467), (.10, -.228, .467), .034, .085, .013)
    [chute(m, x, -.262, .385) for x in (-.02, .085, .19, .295)]
    # 锈红墩子和横梁
    for x, y in ((-.31, -.12), (-.13, .02)): m.box('rust', x, y, DK, .085, .085, .27); m.box('rust2', x, y, .52, .105, .105, .020); m.box('blk2', x, y, .63, .15, .12, .026); m.box('rust2', x, y, .612, .17, .13, .018); [m.box('rust2', x + s * .038, y - .044, DK, .012, .008, .25) for s in (-1, 1)]
    m.beam('rust2', (-.34, -.12, .565), (.02, .02, .565), .035, .032); m.box('orange', -.40, -.14, .625, .040, .045, .040)
    boom(m, (-.34, -.13, .665), (-.84, -.19, .965)); boom(m, (-.16, .02, .665), (-.58, .08, 1.045), mast=.21)
    # 烟道架：两根并排的粗烟道，桁架套在右边和后面
    X, Y = .05, .11; m.box('blk2', X + .03, Y + .02, .455, .27, .20, .07); [hooked(m, 'flue', X + d, Y - .035, .46, 1.15, .035, -.090, .045) for d in (-.050, .052)]; ladder_truss(m, 'brass', X + .065, Y + .045, .52, 1.075, .190, .105, 6, .0150)
    for z, x0 in ((.70, -.105), (.86, .085), (1.00, -.105)): bx(m, 'deck2', X + x0, X + .185, Y - .080, Y - .010, z, z + .010); rail(m, 'edge', (X + x0, Y - .078, z), (X + .185, Y - .078, z), .028, .08, .012); bx(m, 'deck2', X + .10, X + .185, Y - .01, Y + .10, z, z + .010)
    m.box('blk', X - .105, Y - .05, .74, .040, .040, .085); m.box('rust', X + .15, Y - .02, .54, .06, .05, .10); bar(m, 'yellow2', (X + .16, Y + .10, .52), (X + .16, Y + .10, 1.12), .014)
    for x, y, z in ((-.20, .22, .80), (-.13, .22, .80)): hooked(m, 'flue', x, y, .46, z, .018, .075, .02)
    for x, y, z in ((.215, .06, .83), (.275, .06, .85)): hooked(m, 'brass', x, y, .46, z, .017, .042, .008, 'yellow2')
    [m.box('yellow2', .245, .06, z, .115, .06, .010) for z in (.58, .70)]
    # 阶梯方楼、三根胖烟囱
    T = ((.255, .565, -.17, .25, .455, .535), (.285, .535, -.10, .24, .535, .600), (.325, .515, -.045, .22, .600, .655))
    for i, (x0, x1, y0, y1, z0, z1) in enumerate(T): bx(m, ('blk', 'blk2', 'blk')[i], x0, x1, y0, y1, z0, z1); bx(m, 'deck' if i % 2 else 'blk3', x0 - .008, x1 + .008, y0 - .012, y1 + .006, z1 - .010, z1); panelrow(m, r, x0, x1, y0, z0 + .004, z1 - .012, ('blk2', 'blk3', 'blk3', 'rust', 'blk'), (.04, .075), void=.16); panelrow(F(m, x1, (y0 + y1) / 2, math.pi / 2), r, -(y1 - y0) / 2, (y1 - y0) / 2, 0, z0 + .004, z1 - .012, ('blk3', 'blk2', 'rust'), (.05, .09)); [m.box(r.choice(('blk3', 'steel', 'rusty')), r.uniform(x0 + .02, x1 - .02), y0 + .022, z1, .030, .024, .020) for _ in range(2)]
    for x, y, h in ((.350, .035, .885), (.428, .120, .915), (.488, .030, .885)):
        lathe(m, 'flue', x, y, [(.053, .645), (.053, .750), (.036, .800), (.033, h - .03)], 14); tube(m, 'flue', [(x, y, h - .032), (x, y, h), (x + .040, y, h + .012)], .033, 12, .022); lathe(m, 'edge', x, y, [(.036, h - .048), (.036, h - .036)], 14); [lathe(m, 'pipe2', x, y, [(q, z), (q, z + .010)], 14) for q, z in ((.057, .675), (.057, .738), (.037, h - .050))]
def rear(m, r):
    """后半截：矮，罐子、管子、小井架，尾巴上一座方楼"""
    tube(m, 'orange', [(.63, -.20, .415), (.80, -.20, .415)], .040, 12); [m.box('blk3', x, -.20, DK, .016, .085, .045) for x in (.655, .775)]; tube(m, 'steel', [(.63, -.10, .40), (.82, -.10, .40)], .028, 10)
    for y, k in ((-.30, 'pipe2'), (-.275, 'rusty'), (.02, 'pipe2')): tube(m, k, [(.40 if y < 0 else .57, y, DK + .02), (.90, y, DK + .02), (.90, y, DK + .09), (.90, y + .06, DK + .09)], .012, 7)
    [lathe(m, 'steel', x, y, [(q, DK), (q, DK + h), (q * .5, DK + h + .012)], 12) for x, y, q, h in ((.64, .08, .038, .09), (.73, .09, .030, .12))]; m.box('blk2', .66, .24, DK, .16, .14, .08); m.box('deck2', .66, .24, DK + .08, .17, .15, .010); m.box('rust', .60, .22, DK + .09, .05, .05, .04)
    # 小井架：四条腿收到尖
    X, Y, H = .735, -.04, .77
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): bar(m, 'yellow', (X + i * .078, Y + j * .070, DK), (X + i * .012, Y + j * .012, H), .016)
    for z in (.47, .58, .68): t = (z - DK) / (H - DK); a, b = .078 + (.012 - .078) * t, .070 + (.012 - .070) * t; C = [(X - a, Y - b, z), (X + a, Y - b, z), (X + a, Y + b, z), (X - a, Y + b, z)]; [bar(m, 'yellow', C[q], C[(q + 1) % 4], .013) for q in range(4)]
    bar(m, 'yellow', (X - .078, Y - .07, DK), (X + .060, Y - .055, .47), .012); bar(m, 'yellow', (X + .060, Y - .055, .47), (X - .046, Y - .042, .58), .012); m.box('yellow2', X, Y, H - .008, .040, .040, .030); bar(m, 'blk', (X, Y, DK), (X, Y, H), .012)
    bx(m, 'blk', .79, .92, .13, .30, DK, .60); bx(m, 'blk3', .78, .93, .12, .31, .60, .612); panelrow(m, r, .79, .92, .13, DK + .01, .59, ('blk2', 'blk3', 'rust'), (.04, .06), void=.1); panelrow(F(m, .92, .215, math.pi / 2), r, -.085, .085, 0, DK + .01, .59, ('blk3', 'blk2', 'rust'), (.05, .08)); m.box('steel', .83, .22, .612, .04, .05, .03); m.box('blk', .89, .25, .612, .014, .014, .09)
    m.box('blk2', .47, -.29, DK, .10, .07, .045); m.box('yellow', .47, -.29, DK + .045, .07, .05, .010)
def works(m, r):
    """二层平台上堆的机器：卧罐、管排、门形弯管、小罐，别让中间空成一块黑"""
    tube(m, 'steel', [(-.24, -.165, .515), (-.02, -.165, .515)], .036, 12); [m.box('rust', x, -.165, .467, .016, .080, .040) for x in (-.21, -.05)]; tube(m, 'pipe2', [(.02, -.165, .50), (.13, -.165, .50), (.13, -.165, .58), (.24, -.165, .58)], .015, 8)
    for i, k in enumerate(('pipe2', 'rusty', 'steel', 'pipe2')): y = -.095 + i * .032; tube(m, k, [(-.05, y, .487), (.17, y, .487), (.17, y, .56), (.27, y, .56)] if i % 2 else [(-.07, y, .487), (.20, y, .487), (.20, y, .54), (.27, y, .54)], .012, 7)
    for x, y, q, h in ((-.36, .14, .034, .11), (-.28, .20, .028, .15), (.115, -.215, .020, .09)): lathe(m, 'steel', x, y, [(q, .467), (q, .467 + h * .5), (q * 1.12, .467 + h * .5), (q * 1.12, .467 + h * .56), (q, .467 + h * .56), (q, .467 + h), (q * .4, .467 + h + .014)], 12)
    m.box('rust', -.355, .235, .467, .08, .07, .07); m.box('deck2', -.355, .235, .537, .09, .08, .010); m.box('blk3', .19, .21, .467, .10, .10, .09); m.box('deck2', .19, .21, .557, .11, .11, .010); m.box('orange', .15, -.10, .56, .035, .03, .03)
    for x, w in ((.60, .05), (.68, .035), (.62, .03)): m.box(r.choice(('deck2', 'rusty', 'steel')), x, -.02 - w, DK, w, .045, .035)
    ladder_truss(m, 'blk3', .640, .33, DK, .53, .07, .06, 2, .013); m.box('deck2', .640, .33, .53, .095, .08, .010); m.box('blk', .640, .33, .54, .05, .05, .030)
class Slim(M):
    """把南北收窄一成：从高处斜看，车身才显得长"""
    def __init__(s, o): s.o = o
    def add(s, k, v, f): s.o.add(k, [(x, y * .90, z) for x, y, z in v], f)
def build(m):
    m = Slim(m); r = random.Random(52); works(m, r); hull(m, r); head(m, r); mid(m, r); rear(m, r)
    for x in (-.205, .130, .465, .800): wheel(m, x, -.322, .158, .135, 0, 'rusty'); wheel(m, x, .315, .158, .12, 0, 'rusty')          # 主轮收在平台底下，露下面大半截
    for x, y, a, q in ((-.555, -.372, .10, .158), (-.815, -.330, .24, .172), (-.865, -.085, .16, .165), (-.86, .150, .10, .165)): wheel(m, x, y, q, .140, a)          # 车头挤着的几只，黄轮毂
    [m.box('glow', *p, .014, .010, .014) for p in ((.36, -.182, .485), (-.48, -.372, .408), (.82, .118, .50))]

"""弥利亚留姆：阿戈尔的城，坐在海床上的圆盘。照 Avg_51_i09_1 的圆盘里面搭路网（金色弯路结成一大一小两团，一条直路连着），
塔照 活动预告_生路_01，斗智场照 Avg_bg_51_g6，港口照 Avg_bg_51_g9，弯梁照 Avg_27_i38。穹顶的膜和塔顶的光柱由上色时画，这里不做。"""
import sys
from citykit import *
MAT = {'ground': ('#101c20', .9, 0), 'yard': ('#18282c', .9, 0), 'lane': ('#6f7050', .9, .10), 'kerb': ('#223238', .9, 0),
       'wall': ('#43575c', .85, .02), 'wall2': ('#4d6166', .85, .02), 'wall3': ('#33474c', .85, .01), 'slot': ('#1a282c', .95, 0),
       'roofa': ('#667b80', .8, 0), 'roofb': ('#506469', .85, 0), 'roofc': ('#394b50', .9, 0), 'roofd': ('#26363b', .95, 0), 'cap': ('#80969a', .7, 0), 'capd': ('#4b5f64', .8, 0),
       'axis': ('#8f958c', .7, .16), 'axise': ('#b9bdb0', .7, .46),
       'win': ('#c08c4c', .7, 1.5), 'winp': ('#d9cb82', .7, 1.2),
       'white': ('#d5dedb', .6, .22), 'whitein': ('#d5dedb', .6, .52), 'whited': ('#a3b5b4', .7, .16), 'core': ('#0e191d', .95, 0), 'plat': ('#5d7276', .7, .04), 'platl': ('#cfdcc0', .7, .75), 'rib': ('#9db0ab', .7, .22),
       'beam': ('#101a1d', .6, 0), 'ridge': ('#4a6067', .5, .03), 'foot': ('#a05a34', .7, .15), 'footd': ('#4a3126', .7, .05), 'footr': ('#b8703f', .6, .20),
       'stone': ('#6d6257', .85, .03), 'stonel': ('#8c8070', .8, .05), 'stoned': ('#2b2722', .95, 0), 'tree': ('#8a4b2c', .7, .25), 'treed': ('#54301f', .8, .08), 'silk': ('#d9c56c', .7, 1.8),
       'deck': ('#33241d', .6, .06), 'deckl': ('#734830', .6, .22), 'copper': ('#a76641', .6, 1.0), 'copperm': ('#a76641', .6, .55), 'copperd': ('#8a5438', .6, .28), 'gate': ('#a76641', .6, 1.4), 'hull': ('#80969a', .5, .08), 'hulld': ('#26363a', .7, 0), 'lamp': ('#dfeaf0', .6, 4)}
def _road(i, n=9):
    """第 i 档路面：0 是盘边的青灰，n 是塔脚的淡金"""
    a, b, c = (0x7c, 0x8a, 0x74), (0xa9, 0xa4, 0x6e), (0xd9, 0xc5, 0x6c); t = i / n * 2; p, q, f = (a, b, t) if t < 1 else (b, c, t - 1); return '#%02x%02x%02x' % tuple(round(u + (v - u) * f) for u, v in zip(p, q)), .8, round(.12 * (1.30 / .12) ** ((i / n) ** .82), 3)
MAT.update({'road%d' % i: _road(i) for i in range(10)})
HD, AD = .48, .98; RS = (AD * AD + HD * HD) / (2 * HD)
dome = lambda p: math.sqrt(max(RS * RS - p * p, 0)) - (RS - HD)          # 离圆心 p 处穹顶多高，上色的膜照同一个面
T, B, AR = (-.35, .30), (.42, -.40), (0., .17); G = .03                  # 塔、小团、斗智场；地面高
RIM = .975
# ---------- 路 ----------
TAU = 2 * math.pi
def spline(P, closed=False, step=.007):
    """过点的光滑曲线，按差不多等距出点"""
    n = len(P); o = []; g = (lambda i: P[i % n]) if closed else (lambda i: P[max(0, min(n - 1, i))])
    for i in range(n if closed else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); k = max(2, int(math.hypot(c[0] - b[0], c[1] - b[1]) / step))
        for j in range(k): t = j / k; o.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    if not closed: o.append(P[-1])
    return o
def meander(r, c, R, A, n, bulb=-.72, jw=.22, ja=.25, ph=0., sx=1, sy=1, seg=20):
    """绕着中心回弯的闭合圈：一个个鼓肚子的瓣，往外一下往里一下"""
    W = [r.uniform(1 - jw, 1 + jw) for _ in range(n)]; s = sum(W); th = ph; P = []
    for w in W:
        w = w / s * TAU; ao, ai = A * r.uniform(1 - ja, 1 + ja), A * r.uniform(1 - ja, 1 + ja)
        for j in range(seg): f = TAU * j / seg; t = th + w * (f + bulb * math.sin(2 * f)) / TAU; q = R + math.sin(f) * (ao if math.sin(f) > 0 else ai); P.append((q * math.cos(t) * sx, q * math.sin(t) * sy))
        th += w
    for _ in range(3): P = [tuple(.25 * P[i - 1][q] + .5 * P[i][q] + .25 * P[(i + 1) % len(P)][q] for q in (0, 1)) for i in range(len(P))]
    return spline([(c[0] + x, c[1] + y) for x, y in P], True)
def petal(c, a, r0, r1, w, bend=0.):
    """从中心长出去又绕回来的一瓣"""
    P = []
    for i in range(18): u = TAU * i / 18; k = (1 - math.cos(u)) / 2; q = r0 + (r1 - r0) * k; s = w * math.sin(u) * (.35 + .65 * k); t = a + bend * k * k; P.append((c[0] + q * math.cos(t) - s * math.sin(t), c[1] + q * math.sin(t) + s * math.cos(t)))
    return spline(P, True)
def big(P):
    """官方图大团那块放大图里描下来的点，换到城的坐标：暗洞在 (690,472)"""
    o = []
    for u, v in P: x, y = (u - 690) * .00085, (472 - v) * .00115; o.append((T[0] + x * (1.75 if x < 0 else 1.32), T[1] + y))
    return o
small = lambda P: [(B[0] + (u - 890) * .00088, B[1] + (505 - v) * .00118) for u, v in P]
circ = lambda x, y, q: spline([(x + q * math.cos(i * TAU / 8), y + q * math.sin(i * TAU / 8)) for i in range(8)], True)

def away(P, c, a, b):
    """路碰到斗智场就绕开走：落进椭圆里的点推到椭圆边上"""
    o = []
    for x, y in P: u, v = (x - c[0]) / a, (y - c[1]) / b; q = math.hypot(u, v) or 1e-6; k = max(1, (1 + max(0, q - .55) * .28) / q) if q < 1.45 else 1; o.append((c[0] + u * k * a, c[1] + v * k * b))
    return o
def cut(P, ok, closed=False):
    """只留下 ok 的那几段"""
    P = P + P[:1] if closed else P; o, run = [], []
    for p in P:
        if ok(*p): run.append(p)
        else: len(run) > 9 and o.append(run); run = []
    len(run) > 9 and o.append(run); return o
dT = lambda x, y: math.hypot(x - T[0], y - T[1])
dB = lambda x, y: math.hypot(x - B[0], y - B[1])
def dseg(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))); return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)
axis = lambda x, y: min(dseg((x, y), (.03, .07), B), dseg((x, y), B, (.70, -.68)))          # 离那条直路多远

noise = lambda x, y, s=0.: .5 + .17 * (math.sin(x * 9.1 + y * 4.3 + s) + math.sin(y * 11.7 - x * 6.1 + s * 2.1) + math.sin(x * 21 - y * 17 + s * 3.7))
inport = lambda x, y: math.hypot(x, y) > .765 and abs((math.degrees(math.atan2(y, x)) + 45 + 180) % 360 - 180) < 16.5
def roads():
    """[点, 宽, 亮度档(越大越亮), 是不是闭合]"""
    r = random.Random(7); L = []; add = lambda P, w, g, c=False: L.append((away(P, AR, .136, .112), w, g, c))
    # ---- 大团：塔脚一圈环路，长出十来片窄瓣，外面两道回弯的闭合圈互相穿插 ----
    add(meander(r, T, .176, .010, 7, 0), .0100, 3, True)
    for d, q, w, inn in ((-100, .262, .044, 0), (-63, .235, .026, 0), (-28, .300, .040, 1), (8, .258, .026, 0), (40, .330, .050, 1), (74, .262, .030, 0), (108, .335, .050, 1), (146, .268, .028, 0), (178, .340, .048, 1), (212, .262, .028, 0), (236, .250, .028, 0)):
        t = math.radians(d); add(petal(T, t, .170, q, w, r.uniform(-.12, .12)), .0092 if inn else .0082, 3, True)
        if inn: add(petal(T, t + r.uniform(-.03, .03), .178, q - .085, w * .42, 0), .0080, 2, True)
    for P in cut(meander(r, T, .300, .050, 9, -.62, .38, .40, ph=.1), lambda x, y: y > .085, True): add(P, .0088, 2)
    for P in cut(meander(r, T, .400, .062, 10, -.70, .42, .42, ph=.5), lambda x, y: y > .100, True): add(P, .0120, 3)
    for P in cut(meander(r, T, .525, .066, 12, -.66, .40, .40, ph=.2), lambda x, y: math.hypot(x, y) < .92 and y > -.17 and axis(x, y) > .03, True): add(P, .0090, 1)
    for R, A, n, p in ((.243, .026, 13, .7), (.348, .032, 15, 1.9), (.462, .036, 17, .4)):
        for P in cut(meander(r, T, R, A, n, -.66, .40, .45, ph=p), lambda x, y: y > .085 and noise(x * 1.3, y * 1.3, p * 5) > .34, True): add(P, .0072, 1)
    for u, v, a, b in ((520, 700, 44, 26), (590, 800, 26, 20), (745, 735, 40, 20), (815, 745, 24, 20), (955, 765, 36, 14), (700, 775, 22, 20), (640, 690, 20, 30), (480, 850, 40, 16), (770, 865, 44, 18), (900, 845, 36, 16), (1040, 885, 46, 20), (640, 905, 40, 20), (560, 905, 26, 16), (860, 915, 44, 20)): add(spline(big([(u + a * (1 + .25 * math.sin(3 * t + u)) * math.cos(t), v + b * (1 + .25 * math.sin(3 * t + u)) * math.sin(t)) for t in [i * TAU / 9 for i in range(9)]]), True), .0070, 1, True)          # 波浪之间的小圈
    # ---- 大团南边：照官方图描的几条大波浪，一直接到直路上 ----
    add(spline(big([(300, 742), (380, 720), (450, 650), (515, 634), (590, 640), (628, 662), (636, 705), (665, 731), (700, 716), (730, 686), (780, 674), (830, 681), (870, 716), (902, 741), (950, 733), (1000, 726), (1062, 762)])), .0135, 3)
    add(spline(big([(420, 800), (490, 812), (565, 772), (590, 740), (640, 745), (650, 790), (690, 812), (716, 780), (760, 782), (810, 806), (860, 786), (905, 770), (950, 792), (1010, 806), (1060, 790), (1118, 800)])), .0120, 3)
    add(spline(big([(470, 880), (560, 850), (635, 861), (700, 835), (770, 825), (830, 841), (880, 871), (930, 876), (990, 851), (1040, 860), (1090, 871), (1170, 852)])), .0100, 2)
    add(spline(big([(680, 900), (740, 935), (790, 940), (850, 975), (920, 1000), (1000, 1010), (1060, 960)])), .0090, 1)
    # ---- 小团：暗洞一圈环路，几只“眼睛”围着，外面一道回弯圈 ----
    add(meander(r, B, .070, .004, 5, 0, sx=1.12, sy=1.), .0100, 3, True)
    E = [[(692, 352), (735, 335), (795, 352), (850, 362), (900, 346), (945, 352), (964, 380), (930, 407), (880, 397), (832, 380), (790, 396), (748, 404), (706, 384)],
         [(992, 340), (1025, 320), (1070, 326), (1110, 355), (1116, 385), (1078, 402), (1036, 392), (1006, 370)],
         [(1000, 460), (1014, 428), (1050, 422), (1088, 440), (1096, 484), (1074, 526), (1034, 532), (1008, 504)],
         [(755, 626), (780, 600), (830, 604), (880, 626), (930, 614), (978, 612), (1022, 634), (1028, 670), (984, 694), (922, 680), (872, 664), (820, 660), (775, 656)],
         [(630, 522), (640, 488), (672, 466), (712, 452), (752, 464), (780, 500), (770, 542), (730, 572), (676, 586), (638, 562)],
         [(604, 632), (630, 604), (670, 603), (699, 628), (692, 668), (642, 677), (610, 660)]]
    for i, P in enumerate(E): add(spline(small(P), True), (.0100, .0084, .0092, .0100, .0100, .0084)[i], (2, 2, 2, 2, 2, 1)[i], True)
    for R, A, n, p in ((.150, .022, 9, .5), (.285, .028, 14, 1.2)):
        for P in cut(meander(r, B, R, A, n, -.62, .40, .45, ph=p), lambda x, y: axis(x, y) > .024 and not inport(x, y) and noise(x * 1.3, y * 1.3, p * 5) > .36, True): add(P, .0070, 1)
    for P in cut(meander(r, B, .236, .044, 9, -.64, .40, .40, ph=.3), lambda x, y: axis(x, y) > .024 and not inport(x, y), True): add(P, .0088, 2)
    for P in cut(meander(r, B, .335, .048, 11, -.62, .40, .40, ph=.1), lambda x, y: axis(x, y) > .03 and math.hypot(x, y) < .92 and not inport(x, y), True): add(P, .0085, 1)
    for u, v, q in ((600, 215, .026), (900, 200, .026), (330, 565, .026), (1040, 190, .018), (300, 385, .020)): add(circ(*small([(u, v)])[0], q), .0085, 1, True)
    # ---- 两团以外：细、稀、暗，一段一段的大弧 ----
    gap = lambda s, f: (lambda x, y: math.hypot(x, y) < .92 and not (y < -.14 and x < .16) and math.sin(x * 9 + s) + math.sin(y * 11 - s * 2) > f and axis(x, y) > .05 and dB(x, y) > .37 and dT(x, y) > .56)
    for R, A, n, s, f in ((.66, .070, 13, 1., -.7), (.80, .080, 14, 2.4, -.2), (.95, .085, 15, 4., -.3), (1.10, .09, 16, 5.2, .1)):
        for P in cut(meander(r, T, R, A, n, -.60, .42, .45, ph=s), gap(s, f), True): add(P, .0075, 0)
    for P in (((-.90, -.10), (-.80, -.15), (-.70, -.13), (-.60, -.20), (-.52, -.30), (-.40, -.33), (-.30, -.42)), ((-.52, -.30), (-.60, -.40), (-.58, -.54), (-.66, -.64)), ((-.16, -.92), (-.12, -.82), (-.02, -.76), (.10, -.78), (.20, -.70), (.18, -.60))): add(spline(P), .0075, 0)          # 西南只有两三条，暗
    for x, y, q in ((.30, .34, .032), (.66, .10, .024), (-.64, .68, .022), (-.06, -.46, .022), (.10, .72, .026)): add(circ(x, y, q), .0075, 0, True)
    return L
# ---------- 占地表：一格 .005，记哪里有路、哪里盖了房 ----------
N = 420; CELL = 2.1 / N
class Grid:
    def __init__(s): s.g = bytearray(N * N); s.main = bytearray(N * N)
    def at(s, x, y): i, j = int((x + 1.05) / CELL), int((y + 1.05) / CELL); return s.g[j * N + i] if 0 <= i < N and 0 <= j < N else 9
    def dot(s, x, y, q, v=1, main=False):
        a, b = int((x - q + 1.05) / CELL), int((x + q + 1.05) / CELL)
        for j in range(max(0, int((y - q + 1.05) / CELL)), min(N, int((y + q + 1.05) / CELL) + 1)):
            for i in range(max(0, a), min(N, b + 1)):
                dx, dy = (i + .5) * CELL - 1.05 - x, (j + .5) * CELL - 1.05 - y
                if dx * dx + dy * dy <= q * q:
                    s.g[j * N + i] = v
                    if main: s.main[j * N + i] = 1
    def cells(s, q, m=0.):
        """四边形里（往外放 m）的格子"""
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = q; u = max(2, int(max(math.hypot(bx - ax, by - ay), math.hypot(cx - dx, cy - dy)) / .0042) + 1); v = max(2, int(max(math.hypot(dx - ax, dy - ay), math.hypot(cx - bx, cy - by)) / .0042) + 1); o = set()
        for i in range(u + 1):
            f = i / u * (1 + 2 * m) - m; x0, y0, x1, y1 = ax + (bx - ax) * f, ay + (by - ay) * f, dx + (cx - dx) * f, dy + (cy - dy) * f
            for j in range(v + 1): k = j / v * (1 + 2 * m) - m; o.add(int((y0 + (y1 - y0) * k + 1.05) / CELL) * N + int((x0 + (x1 - x0) * k + 1.05) / CELL))
        return o
    def free(s, c): g = s.g; return not any(g[i] for i in c)
    def fill(s, c, v=2):
        for i in c: s.g[i] = v
    def room(s, x, y, far=.075):
        """往北走多远碰到一条主路：房子高过这个距离就会把路挡住"""
        i = int((x + 1.05) / CELL); j = int((y + 1.05) / CELL)
        for k in range(1, int(far / CELL)):
            if j + k >= N: break
            if s.main[(j + k) * N + i]: return k * CELL
        return 9
quadat = lambda x, y, w, d, a: [(x + math.cos(a) * i * w / 2 - math.sin(a) * j * d / 2, y + math.sin(a) * i * w / 2 + math.cos(a) * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
pol = lambda deg, q, c=(0, 0): (c[0] + q * math.cos(math.radians(deg)), c[1] + q * math.sin(math.radians(deg)))
def ribbon(m, k, P, W, z, closed=False, skirt=None, z0=None):
    """贴地的扁带子：一整条接好的面，拐弯处不断开；skirt 给两边的路沿"""
    n = len(P); V = []
    for i in range(n):
        a, b = P[i - 1] if (i or closed) else P[0], P[(i + 1) % n] if (i < n - 1 or closed) else P[-1]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1e-6; w = W[i] / 2; V += [(P[i][0] + dy / l * w, P[i][1] - dx / l * w, z), (P[i][0] - dy / l * w, P[i][1] + dx / l * w, z)]
    R = range(n if closed else n - 1); ks = k if callable(k) else (lambda i: k); g = {}
    for i in R: g.setdefault(ks(i), []).append(i)
    for q, I in g.items():
        v = []; f = []
        for i in I: j = (i + 1) % n; b = len(v); v += [V[2 * i], V[2 * j], V[2 * j + 1], V[2 * i + 1]]; f.append((b, b + 1, b + 2, b + 3))
        m.add(q, v, f)
    if skirt:
        v = V + [(x, y, z0) for x, y, _ in V]; e = 2 * n; f = []
        for i in R: j = (i + 1) % n; f += [(2 * i + e, 2 * j + e, 2 * j, 2 * i), (2 * j + 1 + e, 2 * i + 1 + e, 2 * i + 1, 2 * j + 1)]
        m.add(skirt, v, f)
def lathe(m, k, prof, a0, a1, n, c=(0, 0), sx=1, sy=1, caps=True):
    """把一条剖面 [(半径, 高)] 绕着 c 转 a0 到 a1；剖面从外下走到外上再到内"""
    full = abs(a1 - a0 - TAU) < 1e-6; q = len(prof); V = []
    for i in range(n if full else n + 1): t = a0 + (a1 - a0) * i / n; V += [(c[0] + p * sx * math.cos(t), c[1] + p * sy * math.sin(t), z) for p, z in prof]
    M_ = n if full else n + 1; F = [(i * q + j, (i + 1) % M_ * q + j, (i + 1) % M_ * q + j + 1, i * q + j + 1) for i in range(n) for j in range(q - 1)]; m.add(k, V, F)
    if caps and not full: m.add(k, V[:q] + V[-q:], [tuple(range(q)), tuple(range(2 * q - 1, q - 1, -1))])
def pane(m, k, x, y, z, w, h, n):
    """贴在墙上的一块：n 是外法线"""
    tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
def block(m, r, q, z, h, wk, rk, ck, par=.0032, dip=.0, slots=True, lit=0., wins=1):
    """一栋方正石楼：q 是逆时针的四个脚，平顶一圈女儿墙；朝观众的墙上一条条竖槽，零星几扇窗"""
    cx, cy = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4; s = min(math.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]), math.hypot(q[2][0] - q[1][0], q[2][1] - q[1][1])); t = min(.4, par / (s / 2)); zt = z + h; I = [(cx + (x - cx) * (1 - t), cy + (y - cy) * (1 - t)) for x, y in q]
    top = [(x, y, zt) for x, y in q]; m.add(wk, [(x, y, z) for x, y in q] + top, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); m.add(ck, top + [(x, y, zt) for x, y in I], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    if dip: m.add(wk, [(x, y, zt) for x, y in I] + [(x, y, zt - dip) for x, y in I], [(1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)])
    m.add(rk, [(x, y, zt - dip) for x, y in I], [(0, 1, 2, 3)])
    if not slots: return
    for i in range(4):
        (ax, ay), (bx, by) = q[i], q[(i + 1) % 4]; L = math.hypot(bx - ax, by - ay); n = ((by - ay) / L, (ax - bx) / L)
        if n[1] > -.35 or L < .010: continue
        c = max(1, round(L / .0082)); v = []; f = []; e = .0005
        for j in range(c):
            u = (j + .5) / c; x, y = ax + (bx - ax) * u + n[0] * e, ay + (by - ay) * u + n[1] * e
            if lit and h > .012 and r.random() < lit:
                for w in range(wins): pane(m, 'win' if r.random() < .40 else 'winp', x + n[0] * e, y + n[1] * e, z + h * (r.uniform(.25, .70) if wins == 1 else (w + r.uniform(.2, .6)) / wins), .0050, min(.0085, h * .45), n)
            tx, ty = -n[1] * .0019, n[0] * .0019; b = len(v); v += [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, zt - h * .16), (x - tx, y - ty, zt - h * .16)]; f.append((b, b + 1, b + 2, b + 3))
        m.add('slot', v, f)
WK, RK = ('wall', 'wall2', 'wall', 'wall3'), ('roofa', 'roofb', 'roofc', 'roofd')
heart = lambda x, y: max(0., 1 - min(dT(x, y) / .52, dB(x, y) / .36))                      # 离两团中心多近，1 是正中
def dress(r, x, y, dark=0.):
    q = 1.35 * noise(x * .55, y * .55, 1.3) - .20 + .30 * heart(x, y) - dark; k = r.choices(range(4), (max(.05, q * 1.5 - .3), 1.3, 1.2, max(.1, 1.7 - q * 1.6)))[0]; return r.choice(WK), RK[k], 'cap' if k == 0 else 'capd'

# ---------- 圆盘和弯梁 ----------
def disc(m, r):
    m.prism('ground', poly(96, RIM - .002), G - .05, G); lathe(m, 'wall3', [(1.0, -.3), (1.0, .046)], 0, TAU, 192); lathe(m, 'cap', [(1.0, .046), (1.0, .051), (RIM, .051), (RIM, .046)], 0, TAU, 192); lathe(m, 'wall3', [(RIM, .046), (RIM, G - .01)], 0, TAU, 192)
    lathe(m, 'capd', [(1.007, .030), (1.007, .036), (1.0, .036)], 0, TAU, 160)
    for i in range(176):
        a = i * TAU / 176; d = math.degrees(a)
        if math.sin(a) > .35 or abs((d + 45 + 180) % 360 - 180) < 15.5: continue
        x, y = pol(d, 1.004); m.box('wall' if i % 4 else 'wall2', x, y, -.3, .010, .015 if i % 4 else .013, .333 if i % 4 else .352, a, .97)          # 墙外的竖肋，隔三根一根粗的
    for i in range(64):
        a = (i + .5) * TAU / 64; x, y = pol(math.degrees(a), RIM + .0125); m.box('roofb', x, y, .050, .022, .044, .0045, a)                             # 墙头一段一段的压顶石
def beams(m):
    A = -.42; ca, sa = math.cos(A), math.sin(A); n = 96
    # 推近用：第 4 档起拿掉广场南边那一根。镜头从它底下擦过，它挡住的地面没有画面可用，会拉成一片锯齿条纹
    near = '--tag' in sys.argv and int(sys.argv[sys.argv.index('--tag') + 1]) >= 4
    for c in (-.76, .16, .43, .69) if near else (-.76, -.50, .16, .43, .69):
        w = math.sqrt(1.05 ** 2 - c * c); S = []
        for j in range(n + 1): s = -1 + 2 * j / n; X, Y = s * w, c + .06 * (1 - s * s); x, y = X * ca - Y * sa, X * sa + Y * ca; S.append((s, x, y, dome(math.hypot(x, y))))
        secs = []
        for j, (s, x, y, z) in enumerate(S):
            a, b = S[max(0, j - 1)], S[min(n, j + 1)]; t = [b[k] - a[k] for k in (1, 2, 3)]; l = math.sqrt(sum(v * v for v in t)); t = [v / l for v in t]; q = [x / RS, y / RS, (z + RS - HD) / RS]; q = [v / math.sqrt(sum(u * u for u in q)) for v in q]; e = (t[1] * q[2] - t[2] * q[1], t[2] * q[0] - t[0] * q[2], t[0] * q[1] - t[1] * q[0])
            f = abs(s); g = max(0, (f - .55) / .45) ** 1.6; W = (.030 + .025 * g) / 2; H = .020 + .034 * g; P = lambda u, v: (x + e[0] * u + q[0] * v, y + e[1] * u + q[1] * v, z + e[2] * u + q[2] * v)
            secs.append((f, [P(W, -.003), P(W, H * .55), P(W * .42, H), P(-W * .42, H), P(-W, H * .55), P(-W, -.003)]))          # 底面贴着穹顶面
        for j, ((f, a), (_, b)) in enumerate(zip(secs, secs[1:])):
            k = ('beam', 'ridge') if f < .78 else ('footd', 'ridge') if f < .85 else ('footd', 'foot') if f < .91 else ('foot', 'footr')
            m.add(k[0], a + b, [(0, 6, 7, 1), (1, 7, 8, 2), (3, 9, 10, 4), (4, 10, 11, 5), (5, 11, 6, 0)]); m.add(k[1] if j % 8 or k[1] != 'ridge' else k[0], a + b, [(2, 8, 9, 3)])
        for s in (0, n): x, y = S[s][1], S[s][2]; l = math.hypot(x, y); a = math.atan2(y, x); m.box('wall3', x / l * .986, y / l * .986, .0, .040, .076, .0545, a, .94)          # 梁压过墙头的地方垫一块石座
def lamps(m):
    for x, y, z in ((-.66, .02, .26), (.05, .55, .26), (.40, .18, .30), (-.08, -.42, .30)):
        for i in range(4): a, b = (-math.pi / 2 + math.pi * (i + k) / 4 for k in (0, 1)); lathe(m, 'lamp', [(.009 * math.cos(a), z + .009 * math.sin(a)), (.009 * math.cos(b), z + .009 * math.sin(b))], 0, TAU, 10, (x, y))

# ---------- 信标塔 ----------
def lerp(K, z):
    for (a, p), (b, q) in zip(K, K[1:]):
        if a <= z <= b: t = (z - a) / (b - a); t = t * t * (3 - 2 * t) if 0 else t; return p + (q - p) * t
    return K[-1][1]
def fin(m, a, K, c, q0, w0, ks=('white', 'whitein')):
    """一片竖翅：K 是 [(高, 外缘半径, 半厚)]，q0 是内缘占外缘的比例"""
    u = (math.cos(a), math.sin(a)); v = (-u[1], u[0]); V = [(c[0] + u[0] * p + v[0] * d, c[1] + u[1] * p + v[1] * d, z) for z, R, w in K for p, d in ((R * q0, -w * w0), (R, -w), (R, w), (R * q0, w * w0))]; n = len(K) - 1
    m.add(ks[0], V, [(4 * j + 1, 4 * j + 2, 4 * j + 6, 4 * j + 5) for j in range(n)] + [(4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]); m.add(ks[1], V, [f for j in range(n) for f in ((4 * j, 4 * j + 1, 4 * j + 5, 4 * j + 4), (4 * j + 2, 4 * j + 3, 4 * j + 7, 4 * j + 6))])
def beacon(m, r):
    """下半是六片直立的翅，翅和翅之间细高的拱里是暗的；腰上一道环；上半四根尖刺夹着一根长针，中间几道亮的横片"""
    c = T; K = [(.03, .058, .0062), (.037, .051, .0060), (.050, .0465, .0058), (.075, .0445, .0055), (.105, .0440, .0052), (.135, .0440, .0050), (.160, .0430, .0048), (.180, .0410, .0046), (.200, .0375, .0036), (.216, .0335, .0020), (.226, .0305, .0006)]
    lathe(m, 'core', [(.026, .03), (.022, .06), (.021, .17), (.014, .20), (.006, .24)], 0, TAU, 12, c); lathe(m, 'core', [(.040, .182), (.004, .182)], 0, TAU, 12, c, caps=False)
    for i in range(6):
        fin(m, math.radians(-60 + 60 * i), K, c, .56, .7); b = math.radians(-30 + 60 * i - 60); u = (math.cos(b), math.sin(b)); e = (-u[1], u[0]); Q = lambda p, w, z: (c[0] + u[0] * p + e[0] * w, c[1] + u[1] * p + e[1] * w, z)
        for w in (-1, 1): m.add('white', [Q(.0385, w * .0195, .128), Q(.0385, w * .0195, .186), Q(.0385, 0, .186), Q(.0385, w * .0050, .180), Q(.0385, w * .0125, .165)], [(0, 4, 3, 2, 1) if w > 0 else (0, 1, 2, 3, 4)])          # 翅和翅之间的尖拱
        m.add('whitein', [Q(.0232, -.0026, .055), Q(.0232, .0026, .055), Q(.0225, .0022, .166), Q(.0225, -.0022, .166)], [(0, 1, 2, 3)])          # 暗芯上一道细光
    for z, h, R, q, k in ((.183, .008, .0455, .0375, 'white'), (.1912, .0024, .0475, .0415, 'whitein')): lathe(m, k, [(q, z), (R, z), (R, z + h), (q, z + h)], 0, TAU, 24, c)
    for i in range(4): fin(m, math.radians(90 * i), [(.188, .0290, .0040), (.215, .0245, .0038), (.245, .0200, .0034), (.275, .0165, .0029), (.300, .0140, .0022), (.322, .0122, .0012), (.336, .0112, .0003)], c, .62, .8)
    for i, z in enumerate((.212, .228, .244, .260, .276)): R = .0215 - i * .0022; lathe(m, 'whitein' if i % 2 else 'whited', [(R * .5, z), (R, z), (R, z + .0045), (R * .5, z + .0045)], 0, TAU, 12, c)
    lathe(m, 'white', [(.0065, .19), (.0060, .28), (.0042, .318), (.0032, .345), (.0004, .37)], 0, TAU, 8, c)
    for i in range(3): a = math.radians(-90 + 120 * i); u = (math.cos(a), math.sin(a)); v = (-u[1], u[0]); m.add('white', [(c[0] + u[0] * p + v[0] * d, c[1] + u[1] * p + v[1] * d, z) for p, d, z in ((.034, -.015, .032), (.100, 0, .030), (.034, .015, .032), (.034, -.009, .056), (.082, 0, .041), (.034, .009, .056))], [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 5)])          # 塔脚伸出去的尖脚
def plaza(m, r):
    c = T; lathe(m, 'yard', [(.170, G + .001), (0, G + .001)], 0, TAU, 40, c); D = math.radians
    ribbon(m, 'road8', [pol(d, .112 + .004 * math.sin(D(d * 3)), c) for d in range(0, 360, 6)], [.0085] * 60, G + .003, True)
    for q0, q1, z, S in ((.078, .100, .030, ((-70, 20), (50, 140), (165, 262))), (.123, .147, .020, ((-118, -58), (-38, 36), (62, 118), (138, 214)))):          # 弯的环形平台，内高外低，边上一道亮带
        for a, b in S:
            n = max(4, int((b - a) / 7)); lathe(m, 'plat', [(q1, G), (q1, G + z), (q1 - .005, G + z), (q1 - .005, G + z - .004), (q0, G + z - .004), (q0, G)], D(a), D(b), n, c); lathe(m, 'platl', [(q1 + .0006, G + z * .55), (q1 + .0006, G + z * .84)], D(a + 2), D(b - 2), n, c, caps=False); lathe(m, 'platl', [(q0 + .0045, G + z - .0032), (q0, G + z - .0032)], D(a), D(b), n, c, caps=False)
    for a, d in ((-62, 26), (44, -24), (150, 26), (222, -28)):                              # 平台之间的弯坡道
        P = [pol(a + d * t / 6, .098 + .030 * t / 6, c) for t in range(7)]
        for i in range(6): m.beam('rib', (*P[i], G + .024 - .010 * i / 6), (*P[i + 1], G + .024 - .010 * (i + 1) / 6), .010, .003)
    for a, b, q0, q1, h in ((-150, -100, .122, .168, .022), (-22, 28, .128, .172, .024), (76, 128, .124, .166, .022)):          # 网架：月牙形的壳，一格格的骨
        n = 10
        def at(i, j, up=0.): t = i / n; f = j / 4; w = math.sin(math.pi * (.08 + .84 * t)); q = (q0 + q1) / 2 + (f - .5) * (q1 - q0) * w; return (*pol(a + (b - a) * t, q, c), G + .012 + h * w * math.sin(math.pi * (.15 + .7 * f)) + up)
        V = [at(i, j) for i in range(n + 1) for j in range(5)]; m.add('roofd', V, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n) for j in range(4)])
        for i in range(n + 1):
            for j in range(4): m.beam('rib', at(i, j, .001), at(i, j + 1, .001), .0035, .002)
        for j in (0, 2, 4):
            for i in range(n): m.beam('rib', at(i, j, .001), at(i + 1, j, .001), .0035, .002)

# ---------- 斗智场 ----------
def arena(m, r):
    c = AR; sx, sy = .120, .095; n = 60; top = {}
    for i in range(n):
        d = (i + .5) * 360 / n; s = math.sin(math.radians(d)); h = .070 if s > .20 else .058 if s > -.05 else .042 if s > -.45 else .026
        if 264 < d < 322: h = .006                                                            # 南边偏东缺的那一块
        elif 246 < d <= 264 or 322 <= d < 338: h = .016
        top[i] = h * (r.choice((1, 1, 1, .93)) if s > -.35 else r.choice((1, .8, .9)))
    for i in range(n):
        a, b = i * TAU / n, (i + 1) * TAU / n; h = top[i]; mid = (a + b) / 2; P = lambda q, t: (c[0] + q * sx * math.cos(t), c[1] + q * sy * math.sin(t))
        for q1, q0, f, k in ((1.0, .90, 1.0, 'stonel'), (.90, .76, .66, 'stone'), (.76, .63, .42, 'stonel'), (.63, .50, .22, 'stone')):          # 外墙和三层看台，一层层退进去
            z = G + max(.006, h * f); q = [P(q1, a), P(q1, b), P(q0, b), P(q0, a)]; m.prism('stone', q, G - .01, z - .002); m.add(k, [(x, y, z) for x, y in q], [(0, 1, 2, 3)]); m.add('stoned', [(*P(q0 - .001, b), z), (*P(q0 - .001, a), z), (*P(q0 - .001, a), z - h * .20 * f - .001), (*P(q0 - .001, b), z - h * .20 * f - .001)], [(0, 1, 2, 3)])
        x, y = P(1.0, mid); l = math.hypot(math.cos(mid) / sx, math.sin(mid) / sy); nn = (math.cos(mid) / sx / l, math.sin(mid) / sy / l)
        if nn[1] < .2 and h > .012:
            for w in range(2 if h > .035 else 1): pane(m, 'stoned', x + nn[0] * .0012, y + nn[1] * .0012, G + .004 + w * .020, .0068, .013, nn); r.random() < .25 and pane(m, 'win', x + nn[0] * .0016, y + nn[1] * .0016, G + .004 + w * .020, .0040, .008, nn)
        if nn[1] > .1 and h > .03: x, y = P(.895, mid); pane(m, 'stoned', x, y, G + h * .70, .0070, h * .24, (-nn[0], -nn[1])); i % 5 == 0 and pane(m, 'win', x - nn[0] * .0008, y - nn[1] * .0008, G + h * .72, .0040, h * .16, (-nn[0], -nn[1]))
    lathe(m, 'stoned', [(.50, G + .003), (0, G + .003)], 0, TAU, 40, c, sx, sy); lathe(m, 'road3', [(.47, G + .004), (.41, G + .004)], 0, TAU, 40, c, sx, sy)
    x, y = c; z0 = G + .004                                                                    # 铜色的“树”：几条弯腿撑起一片翻起来的伞，网眼用深浅相间的格子
    for i in range(5): a = i * TAU / 5 + .3; m.beam('tree', (x + .014 * math.cos(a), y + .012 * math.sin(a), z0), (x + .005 * math.cos(a), y + .004 * math.sin(a), z0 + .030), .005, .004); m.beam('treed', (x + .005 * math.cos(a), y + .004 * math.sin(a), z0 + .030), (x + .022 * math.cos(a), y + .017 * math.sin(a), z0 + .050), .005, .003)
    n = 18; Q = lambda i, q: (x + q * math.cos(i * TAU / n) * 1.12, y + q * math.sin(i * TAU / n) * .92, z0 + .044 + .016 * (q / .032) ** 2 + .008 * math.cos(2 * i * TAU / n) * q / .032)
    for j, (p, q) in enumerate(((.006, .015), (.015, .024), (.024, .033))):
        for i in range(n): m.add('tree' if (i + j) % 2 else 'treed', [Q(i, p), Q(i, q), Q(i + 1, q), Q(i + 1, p)], [(0, 1, 2, 3)])
    for i in range(64): a, e = i * 2.39996, .12 + 1.42 * (i / 64) ** 1.15; q = .0245 * math.cos(e); s = r.choice((.0024, .0030, .0038)); m.box('silk', x + q * math.cos(a) * 1.15 + r.uniform(-.0015, .0015), y + q * math.sin(a), z0 + .055 + .026 * math.sin(e), s, s, s)

# ---------- 港口 ----------
def port(m, r):
    D = math.radians; lathe(m, 'deck', [(.965, G + .002), (.800, G + .002)], D(-58.5), D(-31.5), 24, caps=False); lathe(m, 'capd', [(.802, G + .009), (.794, G + .009), (.794, G)], D(-59), D(-31), 24)
    lathe(m, 'deckl', [(.965, G + .0026), (.915, G + .0026)], D(-58), D(-32), 24, caps=False)          # 贴着城闸的地面被照亮
    for i in range(8):                                                                        # 八个城闸，外墙上一排；门外一块矮平台接着光
        d = -45 + (i - 3.5) * 3.55; a = D(d); u = (math.cos(a), math.sin(a)); x, y = pol(d, 1.0015); pane(m, 'gate', x, y, -.055, .042, .094, u)
        for q in (-.007, .007): pane(m, 'slot', x + u[0] * .0012 - u[1] * q, y + u[1] * .0012 + u[0] * q, -.055, .0024, .094, u)
        x, y = pol(d, 1.022); m.box('deckl', x, y, -.30, .040, .042, .286, a); x, y = pol(d, RIM - .001); pane(m, 'gate', x, y, G, .038, .015, (-u[0], -u[1]))
    for i in range(9): d = -45 + (i - 4) * 3.55; x, y = pol(d, 1.006); m.box('wall2', x, y, -.3, .026, .0085, .346, D(d), 1); m.box('cap', x, y, .046, .028, .0105, .006, D(d))
    lathe(m, 'wall', [(1.007, .038), (1.007, .049), (1.0, .049), (1.0, .038), (1.007, .038)], D(-59.5), D(-30.5), 24); lathe(m, 'cap', [(1.007, .0495), (1.0, .0495)], D(-59.5), D(-30.5), 24, caps=False)
    a = D(-45); u = (math.cos(a), math.sin(a)); v = (-u[1], u[0])
    for i in range(15):                                                                       # 地面上几道平行的反光：从城闸往里拖，越往里越淡
        s_ = (i - 7) * .0265 + r.uniform(-.004, .004)
        if abs(s_) < .022: continue
        f = .960 - s_ * s_ * .55; w = r.choice((.004, .0055, .0085)); l = r.uniform(.05, .13)
        for t0, t1, k in ((0, .30, 'copper'), (.34, .62, 'copperm'), (.66, 1.0, 'copperd')): p, q = f - l * t0, f - l * t1; q > .806 and m.beam(k, (u[0] * p + v[0] * s_, u[1] * p + v[1] * s_, G + .0028), (u[0] * q + v[0] * s_, u[1] * q + v[1] * s_, G + .0028), w, .0008)
    for d, q, s_ in ((-56, .868, 1.0), (-50.6, .890, 1.15), (-39.5, .880, 1.2), (-34, .862, .95)):          # 船：又薄又尖的三角片，搁在矮架子上，船头朝外
        a = D(d); u = (math.cos(a), math.sin(a)); v = (-u[1], u[0]); z = G + .010; L_ = .058 * s_; W = .018 * s_; P = lambda f, w, h: (u[0] * (q + f) + v[0] * w, u[1] * (q + f) + v[1] * w, z + h)
        for f in (-.010, .012): m.box('hulld', u[0] * (q + f), u[1] * (q + f), G, .004, .012, .010, a)
        m.add('hull', [P(L_ * .60, 0, .004), P(-L_ * .40, W, .004), P(-L_ * .30, 0, .013), P(-L_ * .40, -W, .004)], [(0, 1, 2), (0, 2, 3)]); m.add('hulld', [P(L_ * .60, 0, .003), P(-L_ * .40, W, .003), P(-L_ * .30, 0, -.001), P(-L_ * .40, -W, .003), P(-L_ * .30, 0, .013)], [(1, 0, 2), (2, 0, 3), (1, 2, 3), (3, 4, 1)]); m.beam('cap', P(L_ * .52, 0, .0050), P(-L_ * .28, 0, .0125), .0022, .001)

# ---------- 铺路 ----------
def trim(m, P, W, z, closed):
    """推近用：路两边各一道窄窄的石缘，比路面高一线，拐弯处不断开"""
    n = len(P)
    for s in (-1, 1):
        E = []
        for i in range(n):
            a, b = P[i - 1] if (i or closed) else P[0], P[(i + 1) % n] if (i < n - 1 or closed) else P[-1]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1e-6; o = s * (W[i] / 2 - .0002); E.append((P[i][0] + dy / l * o, P[i][1] - dx / l * o))
        ribbon(m, 'plat', E, [.0011] * n, z + .0010, closed, 'kerb', z - .001)
def pave(m, r, g):
    L = roads(); Z = {3: G + .009, 2: G + .008, 1: G + .006, 0: G + .004}
    for n, (P, w, lv, closed) in enumerate(L):
        q = r.uniform(0, 9); nP = len(P); W = [max(.0068, w * (.42 + 1.12 * max(0., noise(x * 1.9, y * 1.9, q)) ** 1.2)) * (1 if closed else min(1, .35 + .65 * min(i, nP - 1 - i) / 7)) for i, (x, y) in enumerate(P)]
        def kind(i, P=P, lv=lv, q=q, closed=closed): x, y = P[i]; f = noise(x * 2.1, y * 2.1, q + 3); end = 0 if closed else max(0, 1 - min(i, len(P) - 1 - i) / 9); e = (1.0, 4.0, 6.2, 8.2)[lv] - 1.3 * (dB(x, y) < .40) + 5.5 * (f - .5) + 1.6 * (heart(x, y) - .45) * (lv > 0) - 3.2 * end - 6 * max(0, 1 - abs(x - T[0]) / .09) * (.44 < y < .80); return 'road%d' % max(0, min(9, round(e)))
        ribbon(m, kind, P, W, Z[lv] - n * .00001, closed, 'kerb', G - .002)
        trim(m, P, W, Z[lv] - n * .00001, closed)
        for (x, y), v in zip(P, W): g.dot(x, y, v / 2 + (.0045 if lv > 1 else .003), 1, lv > 1)
    # 直路：高起来一点的长堤，两边各一道亮边，外面留一条黑沟
    d = math.hypot(B[0] - .03, B[1] - .07); u = ((B[0] - .03) / d, (B[1] - .07) / d); e = (B[0] - u[0] * .012, B[1] - u[1] * .012); s = (B[0] + .055 * .7071, B[1] - .055 * .7071); f = (.965 * math.cos(math.radians(-45)), .965 * math.sin(math.radians(-45)))
    for a, b in (((.03, .07), e), (s, f)):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); k = int(l / .004)
        for i in range(k + 1): t = i / k; g.dot(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, .021, 1, True)
        t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); v = (-t[1], t[0]); m.beam('kerb', (*a, G - .01), (*b, G - .01), .0225, .020)
        tip = .05 if b is e else 0; c = (b[0] - t[0] * tip, b[1] - t[1] * tip); m.beam('axis', (*a, G + .0102), (*c, G + .0102), .0135, .002)
        for w in (-1, 1): m.beam('axise', (a[0] + v[0] * w * .0080, a[1] + v[1] * w * .0080, G + .010), (c[0] + v[0] * w * .0080, c[1] + v[1] * w * .0080, G + .010), .0030, .0035)
        if tip: m.prism('axise', [(c[0] - v[0] * .0094, c[1] - v[1] * .0094), b, (c[0] + v[0] * .0094, c[1] + v[1] * .0094)], G, G + .013)          # 像针一样扎进暗洞
    # 推近用：圆广场是一口静水池，洞口圆的，压一圈石沿，沿下藏一道光；水由 paint.py 画
    lathe(m, 'slot', [(.060, G + .0015), (0, G + .0015)], 0, TAU, 160, B, 1.12, 1.)
    lathe(m, 'plat', [(.0648, G), (.0648, G + .0050), (.0642, G + .0056), (.0606, G + .0056), (.0600, G + .0050), (.0600, G + .0010)], 0, TAU, 160, B, 1.12, 1.)
    lathe(m, 'platl', [(.05995, G + .0034), (.05995, G + .0026)], 0, TAU, 160, B, 1.12, 1., caps=False)
    for i in range(40):                                                                       # 石沿一块一块的缝
        t = (i + .5) * TAU / 40; m.beam('capd', (B[0] + .0602 * 1.12 * math.cos(t), B[1] + .0602 * math.sin(t), G + .0056), (B[0] + .0646 * 1.12 * math.cos(t), B[1] + .0646 * math.sin(t), G + .0056), .0004, .0003)
def lanes(m, r):
    """房子底下的地：两团中心的巷子里漏一点光"""
    for c, q, k in ((T, .36, 'lane'), (B, .20, 'lane')): m.add(k, [(c[0], c[1], G + .0006)] + [(c[0] + q * (1 + .16 * math.sin(3 * t + 1) + .10 * math.sin(7 * t)) * math.cos(t), c[1] + q * (1 + .16 * math.sin(3 * t + 1) + .10 * math.sin(7 * t)) * math.sin(t), G + .0006) for t in [i * TAU / 60 for i in range(60)]], [(0, 1 + i, 1 + (i + 1) % 60) for i in range(60)])
    return roads
# ---------- 房子 ----------
def height(r, x, y):
    p = math.hypot(x, y); return (.024 + .020 * heart(x, y) + .010 * noise(x * .7, y * .7, 2)) * (1.05 - .45 * p * p) * r.uniform(.82, 1.2)
def limit(g, x, y, h, d, r):
    """路南边的房子压低，让出路来；偶尔放过一栋，把路断开一截"""
    s = g.room(x, y + d * .3); return h if s > 1 or r.random() < .07 else min(h, max(.011, .010 + .95 * (s - d * .2)))
def tall(m, r, g):
    """高楼：细高，两三段往里收，竖槽，零星窗。塔和斗智场的北边、东西两侧各一簇，正南不放，免得挡塔脚"""
    S = [(T, d, q, h) for d, q, h in ((24, .215, .135), (12, .232, .100), (36, .238, .152), (50, .222, .112), (62, .250, .140), (79, .226, .105), (97, .262, .085), (106, .222, .100), (120, .250, .130), (134, .228, .148), (148, .246, .108), (161, .222, .125), (174, .250, .142), (188, .228, .100), (201, .256, .118), (72, .335, .095), (103, .345, .070), (128, .340, .090), (156, .345, .098), (182, .345, .085), (50, .335, .105))]
    S += [(AR, d, q, h) for d, q, h in ((20, .165, .120), (38, .158, .098), (54, .150, .140), (72, .142, .110), (92, .140, .128), (4, .175, .092), (-12, .172, .075), (30, .205, .108), (60, .195, .100), (84, .190, .090))]
    S += [(B, d, q, h) for d, q, h in ((8, .110, .080), (30, .118, .105), (52, .108, .078), (74, .112, .095), (96, .110, .072), (-14, .118, .066), (18, .165, .070), (62, .165, .075), (168, .115, .062), (190, .125, .070))]
    cnt = 0
    for c, d, q, h in S:
        w = r.choice((.018, .020, .022, .025)); a = math.radians(d) + (0 if r.random() < .8 else .3); ok = None
        for t in range(110):
            if ok: break
            o = .0058 * math.sqrt(t); b = t * 2.4; x, y = pol(d, q, c); x += o * math.cos(b); y += o * math.sin(b); Q = quadat(x, y, w * 1.1, w, a); C = g.cells(Q, .04); ok = (x, y, Q, C) if g.free(C) else None
        if not ok: continue
        x, y, Q, C = ok; g.fill(C); h *= r.uniform(.9, 1.1); z = G; k = r.choice(('wall', 'wall2'))
        for i, (s, f) in enumerate(((1, .60), (.76, .28), (.50, .12)) if h > .085 else ((1, .74), (.68, .26))): q2 = quadat(x, y, w * 1.1 * s, w * s, a); block(m, r, q2, z, h * f, k, 'roofb', 'cap', .0030, 0, True, .30 if i < 2 else .1, max(1, int(h * f / .020))); z += h * f
        if h > .12: m.box('capd', x, y, z, .0055, .0055, .020, a)
        cnt += 1
    return cnt
def spot(g, x, y, w, d, a, tries=60, m=.06):
    """在 (x,y) 附近找一块放得下的空地，一圈圈往外找"""
    for t in range(tries):
        o = .0042 * math.sqrt(t) * 1.6; b = t * 2.4; X, Y = x + o * math.cos(b), y + o * math.sin(b); C = g.cells(quadat(X, Y, w, d, a), m)
        if g.free(C) and math.hypot(X, Y) < .90: return X, Y, C
def civic(m, r, g):
    """十几栋大的：围着亮院子的方楼、一层层收的台阶楼、顶上一道道肋的长厅，夹在路圈里"""
    cnt = 0
    for x, y, w, d, deg, k, h in ((-.585, .195, .070, .052, 20, 'court', .034), (-.62, .42, .060, .050, -25, 'step', .050), (-.47, .60, .064, .046, 12, 'court', .034), (-.22, .62, .058, .050, -14, 'step', .052), (-.06, .47, .070, .040, -40, 'hall', .028), (-.74, .27, .056, .044, 70, 'hall', .028), (-.42, .045, .060, .040, 6, 'court', .022), (-.20, .015, .056, .036, -8, 'hall', .020), (-.60, .02, .052, .036, 14, 'step', .026),
                                    (.19, .17, .058, .048, 40, 'court', .032), (.17, .34, .054, .044, -20, 'step', .046), (.56, -.30, .054, .042, -30, 'court', .030), (.36, -.24, .056, .036, 12, 'hall', .024), (.58, -.47, .050, .040, 24, 'step', .036), (.32, -.55, .054, .038, -10, 'court', .024), (.25, -.40, .046, .036, 70, 'step', .032), (.44, -.60, .050, .034, 4, 'hall', .020), (.48, .24, .058, .044, -34, 'hall', .026), (.02, -.30, .060, .040, -20, 'step', .024), (.70, .02, .050, .042, 60, 'court', .026)):
        a = math.radians(deg); q = spot(g, x, y, w, d, a)
        if not q: continue
        x, y, C = q; g.fill(C); cnt += 1; h = limit(g, x, y, h, d, r); ca, sa = math.cos(a), math.sin(a); T_ = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v); hh = heart(x, y); wk = r.choice(('wall', 'wall2'))
        if k == 'court':
            e = .0125; pane_ = 'road6' if hh > .25 else 'road3'; m.add(pane_, [(*T_(u * (w / 2 - e), v * (d / 2 - e)), G + .002) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)])
            for u, v, W_, D_, f in ((0, d / 2 - e / 2, w, e, 1.25), (-w / 2 + e / 2, 0, e, d - 2 * e, 1), (w / 2 - e / 2, 0, e, d - 2 * e, 1), (-w * .30, -d / 2 + e / 2, w * .40, e, .72), (w * .30, -d / 2 + e / 2, w * .40, e, .72)): block(m, r, quadat(*T_(u, v), W_, D_, a), G, h * f, wk, 'roofb', 'cap', .003, 0, True, .10 + .2 * hh)
        elif k == 'step':
            z = G
            for f, hf in ((1, .42), (.74, .32), (.46, .26)): block(m, r, quadat(x, y, w * f, d * f, a), z, h * hf, wk, 'roofb', 'cap', .0032, 0, True, .12 * hh); z += h * hf
        else:
            block(m, r, quadat(x, y, w, d, a), G, h * .8, wk, 'roofc', 'capd', .003, 0, True, .22 * hh); n = max(4, int(w / .0085))
            for i in range(n): u = ((i + .5) / n - .5) * w * .94; p, q2 = T_(u, -d * .44), T_(u, d * .44); mid = T_(u, 0); m.beam('cap', (*p, G + h * .8), (*mid, G + h), .0034, .0022); m.beam('cap', (*mid, G + h), (*q2, G + h * .8), .0034, .0022)
    return cnt
def squares(m, r, g):
    """路口的小广场：路在这里涨开一块"""
    for x, y, q in ((-.545, .115, .024), (-.13, .075, .020), (-.02, .295, .018), (-.60, .33, .020), (-.10, .60, .018), (.24, -.33, .018), (.545, -.375, .018), (.40, -.555, .018), (-.25, .10, .018)):
        P = [(x + q * (1 + .22 * math.sin(2 * t + x * 9) + .12 * math.sin(3 * t)) * math.cos(t), y + q * (1 + .22 * math.sin(2 * t + x * 9)) * math.sin(t)) for t in [i * TAU / 20 for i in range(20)]]; m.prism('road%d' % (7 if heart(x, y) > .3 else 5), P, G - .002, G + .0075); g.dot(x, y, q * 1.25, 1, True)
def terrace(m, r, A, O, z, h, wk, rk, ck, lit):
    """一段弯路边上连成一条的长楼：A 是靠路那条边的点，O 是背路那条边的点；顶上一圈女儿墙不断开，隔一间一道分户墙"""
    n = len(A); t = .16; mix = lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f); zt = z + h; AI = [mix(p, q, t) for p, q in zip(A, O)]; OI = [mix(q, p, t) for p, q in zip(A, O)]; e0, e1 = .0034 / max(.006, math.hypot(A[1][0] - A[0][0], A[1][1] - A[0][1])), .0034 / max(.006, math.hypot(A[-1][0] - A[-2][0], A[-1][1] - A[-2][1]))
    up = lambda P, q: [(x, y, q) for x, y in P]; ring_ = A + O[::-1]; k = len(ring_); m.add(wk, up(ring_, z) + up(ring_, zt), [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)])
    V = up(A, zt) + up(AI, zt) + up(OI, zt) + up(O, zt); F = lambda a, b: [(a * n + i, a * n + i + 1, b * n + i + 1, b * n + i) for i in range(n - 1)]; m.add(ck, V, F(0, 1) + F(2, 3)); m.add(rk, V, F(1, 2))
    for i in range(n):
        if i in (0, n - 1) or r.random() < .35: p, q = AI[i], OI[i]; j = i + 1 if i < n - 1 else i - 1; w = .0034 / max(.006, math.hypot(A[j][0] - A[i][0], A[j][1] - A[i][1])); m.add(ck, up([p, mix(p, AI[j], w), mix(q, OI[j], w), q], zt + .0002), [(0, 1, 2, 3)])
    for i in range(k):
        (ax, ay), (bx, by) = ring_[i], ring_[(i + 1) % k]; L = math.hypot(bx - ax, by - ay); 
        if L < .006: continue
        nn = ((by - ay) / L, (ax - bx) / L)
        if nn[1] > -.3: continue
        c = max(1, round(L / .0082)); v = []; f = []
        for j in range(c):
            u = (j + .5) / c; x, y = ax + (bx - ax) * u + nn[0] * .0005, ay + (by - ay) * u + nn[1] * .0005; tx, ty = -nn[1] * .0019, nn[0] * .0019; b = len(v); v += [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, zt - h * .16), (x - tx, y - ty, zt - h * .16)]; f.append((b, b + 1, b + 2, b + 3))
            if h > .012 and r.random() < lit: pane(m, 'win' if r.random() < .40 else 'winp', x + nn[0] * .0005, y + nn[1] * .0005, z + h * r.uniform(.25, .65), .0050, min(.0085, h * .45), nn)
        m.add('slot', v, f)
def rows(m, r, g):
    """沿着弯路两边一排排往外盖：里圈先盖，盖过的地方就不再盖。同一段路上朝向一致"""
    L = [(P, w, lv, c) for P, w, lv, c in roads()]; n = 0
    ax = [(.03 + (B[0] - .03) * i / 60, .07 + (B[1] - .07) * i / 60) for i in range(61)]; L.append((ax, .030, 2, False)); jobs = [(k, P, w, lv, c, s) for P, w, lv, c in L for s in (-1, 1) for k in range(2 if w < .0073 and lv else 1 if lv == 0 and P[len(P) // 2][1] < -.12 and P[len(P) // 2][0] < .2 else (4, 4, 4, 5)[lv])]; jobs.sort(key=lambda j: j[0])
    for k, P, w, lv, closed, side in jobs:
        N_ = len(P); D = r.choice((.0165, .019, .0215)); off = w * .64 + (.0085 if lv > 1 else .0065) + k * .0268 + (k > 1) * .005; E = []
        for i in range(N_):
            a, b = P[i - 2] if (i > 1 or closed) else P[0], P[(i + 2) % N_] if (i < N_ - 2 or closed) else P[-1]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1e-6; nx, ny = dy / l * side, -dx / l * side; E.append(((P[i][0] + nx * off, P[i][1] + ny * off), (P[i][0] + nx * (off + D), P[i][1] + ny * (off + D))))
        i = r.randrange(0, 3); lim = N_ if closed else N_ - 1
        while i < lim - 1:
            want = r.choice((1, 1, 2, 3, 4, 5, 6)); st = r.choice((2, 3, 3)); U = [i]; H = []; mine = set(); sty = None
            while len(H) < want:
                j = U[-1] + st
                if j > lim: break
                (a0, o0), (a1, o1) = E[U[-1] % N_], E[j % N_]; q = [a0, o0, o1, a1] if side > 0 else [a0, a1, o1, o0]; q = q if side < 0 else [a1, a0, o0, o1]
                A = sum(q[e][0] * q[(e + 1) % 4][1] - q[(e + 1) % 4][0] * q[e][1] for e in range(4)) / 2; s1, s2 = math.hypot(a1[0] - a0[0], a1[1] - a0[1]), math.hypot(o1[0] - o0[0], o1[1] - o0[1])
                if A < .00012 or min(s1, s2) < .0075 or max(s1, s2) > .044: break
                C = g.cells(q); x, y = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
                if not g.free(C) or math.hypot(x, y) > .920: break
                if sty is None: sty = dress(r, x, y, .25 if y < -.1 and dB(x, y) > .3 else 0); h0 = height(r, x, y)
                mine |= C; U.append(j); H.append((limit(g, x, y, h0, D, r), q, x, y))
            if not H: i += 1; continue
            g.fill(mine); n += 1; x, y = H[0][2:]; hh = heart(x, y); lit = .035 + .34 * hh if k < 2 else .008 + .16 * hh
            if len(H) > 1:
                h = min(q[0] for q in H) * .5 + sum(q[0] for q in H) / len(H) * .5; A, O = [E[j % N_][0] for j in U], [E[j % N_][1] for j in U]
                terrace(m, r, *((A[::-1], O[::-1]) if side > 0 else (A, O)), G, h, *sty, lit)
            else: h = H[0][0]; block(m, r, H[0][1], G, h, *sty, .0032, 0, True, lit)
            for h1, q, x, y in H:
                if h > .024 and r.random() < .16: block(m, r, quadat(x, y, .010, D * .45, math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0])), G + h, .006, sty[0], 'roofc', 'capd', .002, 0, False)
            i = U[-1] + 1
    return n
def verge(m, r, g):
    """贴着外墙里侧的一圈矮长屋，一段一段，把圆盘的边收住"""
    d = -27.
    while d < 298:
        w = r.uniform(3.2, 8.5); w = min(w, 299 - d); n = max(3, int(w / 1.3) + 1); q0, q1 = .938, .938 + r.choice((.014, .017, .020)); A = [pol(d + w * i / (n - 1), q1) for i in range(n)]; O = [pol(d + w * i / (n - 1), q0) for i in range(n)]
        if g.free([int((p[1] + 1.05) / CELL) * N + int((p[0] + 1.05) / CELL) for p in O]): terrace(m, r, A[::-1], O[::-1], G, r.uniform(.012, .019), *dress(r, *O[0], .15), .01)
        d += w + r.choice((.5, .7, 1.4))
def crumbs(m, r, g):
    """两团里头剩下的小空地：补小房子，朝向跟着最近的那条路"""
    near = {}; n = 0
    for P, w, lv, c in roads():
        for i in range(1, len(P), 2): near.setdefault((int(P[i][0] * 20 + 50), int(P[i][1] * 20 + 50)), []).append((*P[i], math.atan2(P[i][1] - P[i - 1][1], P[i][0] - P[i - 1][0])))
    J = [(x * .0064 - 1, y * .0064 - 1) for x in range(312) for y in range(312)]
    for x, y in J:
        if heart(x, y) < .12 or g.at(x, y): continue
        a = min((q for i in (-1, 0, 1) for j in (-1, 0, 1) for q in near.get((int(x * 20 + 50) + i, int(y * 20 + 50) + j), ())), key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2, default=None)
        if not a: continue
        for w, d in ((.026, .018), (.019, .016), (.0155, .0135), (.0125, .0115)):
            C = g.cells(quadat(x, y, w, d, a[2]))
            if g.free(C): g.fill(C); block(m, r, quadat(x, y, w, d, a[2]), G, limit(g, x, y, height(r, x, y) * .8, d, r), *dress(r, x, y), .003, 0, True, .22 * heart(x, y)); n += 1; break
    return n
SEEDS = ((-.72, .02, 12), (-.80, .30, -20), (-.62, .62, 38), (-.30, .82, 8), (.06, .84, -8), (.36, .74, -30), (.64, .56, -48), (.30, .46, 18), (.56, .24, -12), (.84, .20, -80), (.74, -.04, 10), (.34, .06, -36), (.16, -.24, -50), (.84, -.30, -66), (.14, -.60, -18), (.36, -.82, 14), (.04, -.86, -4))
BARS = ((-.12, -.30, 74, .130), (-.40, -.22, -6, .110), (-.66, -.24, 78, .110), (-.84, -.26, 16, .080), (-.44, -.50, 6, .150), (-.18, -.60, 84, .170), (-.72, -.50, 40, .110), (-.38, -.76, 80, .130), (-.06, -.82, 8, .130), (.10, -.46, 4, .100))          # 南半边：一片一片平行的长条
def field(m, r, g):
    """剩下的空地：北边和东边成片的小楼，南边和西南是矮而长的平行条，几乎不点灯"""
    Q = [(x, y, math.radians(d), 0) for x, y, d in SEEDS] + [(x, y, math.radians(d), l) for x, y, d, l in BARS]; n = 0
    for s, (cx, cy, a, bar) in enumerate(Q):
        ca, sa = math.cos(a), math.sin(a); own = lambda x, y: min(range(len(Q)), key=lambda i: (x - Q[i][0]) ** 2 + (y - Q[i][1]) ** 2) == s; v = -.36; R = .36
        while v < R:
            D = r.choice((.0115, .013, .015)) if bar else r.choice((.017, .020, .023)); u = -R + r.uniform(0, .03); st = None
            while u < R:
                w = bar * r.uniform(.55, 1.25) if bar else r.uniform(.016, .034); x, y = cx + (u + w / 2) * ca - v * sa, cy + (u + w / 2) * sa + v * ca; k = 1
                while bar and k < 5 and not (math.hypot(x, y) < .915 and own(x, y) and g.free(g.cells(quadat(x, y, w, D, a)))): w *= .72; k += 1; x, y = cx + (u + w / 2) * ca - v * sa, cy + (u + w / 2) * sa + v * ca
                if w < .012 or math.hypot(x, y) > .920 or not own(x, y): u += .012; continue
                q = quadat(x, y, w, D, a); C = g.cells(q)
                if bar and r.random() < .07: u += w * .6; continue
                if not g.free(C): u += .007; continue
                if st is None or r.random() < .3: st = dress(r, x, y, .30 if bar else .08)
                h = (r.choice((.010, .014, .017, .017, .021, .027)) * r.uniform(.9, 1.1) if bar else height(r, x, y) * .85); h = limit(g, x, y, h, D, r); g.fill(C); block(m, r, q, G, h, *st, .0026 if bar else .0032, 0, not bar or r.random() < .7, .002 if bar else .006 + .05 * heart(x, y)); n += 1; u += w + (.007 if bar else r.choice((.003, .003, .010)))
            v += D + .0085
    for i in range(154):                                                                      # 还空着的大块再补一遍
        for j in range(154):
            x, y = i * .013 - 1, j * .013 - 1
            if g.at(x, y) or math.hypot(x, y) > .915: continue
            s = min(Q, key=lambda q: (x - q[0]) ** 2 + (y - q[1]) ** 2)
            for w, d in ((.034, .019), (.024, .017), (.018, .015)):
                if s[3] and w < .03: break
                if g.free(g.cells(quadat(x, y, w, d, s[2]), .16)): g.fill(g.cells(quadat(x, y, w, d, s[2]))); block(m, r, quadat(x, y, w, d, s[2]), G, limit(g, x, y, height(r, x, y) * .75, d, r), *dress(r, x, y, .1), .003, 0, True, .01 + .05 * heart(x, y)); n += 1; break
    return n
def build(m):
    r = random.Random(23); g = Grid(); disc(m, r); beams(m); lamps(m)
    for i in range(0, 360, 3):                                                                 # 塔脚、斗智场、小团暗洞、港口先占住地
        for q in [k * .008 for k in range(21)]: g.dot(*pol(i, q, T), .006)
        for q in [k * .008 for k in range(9)]: g.dot(*pol(i, q, B), .006)
        for q in [k * .1 for k in range(12)]: g.dot(AR[0] + q * .118 * math.cos(math.radians(i)), AR[1] + q * .094 * math.sin(math.radians(i)), .008)
    for d in range(-59, -30):
        for k in range(24): g.dot(*pol(d, .79 + k * .008), .008)
    beacon(m, r); plaza(m, r); arena(m, r); port(m, r); pave(m, r, g); lanes(m, r); squares(m, r, g); civic(m, r, g); c = tall(m, r, g); a = rows(m, r, g); crumbs(m, r, g); b = field(m, r, g); verge(m, r, g); return a, b, c
if __name__ == '__main__':
    import time; t = time.time(); m = M(); q = build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', '沿路', q[0], '空地', q[1], '高楼', q[2], {k: len(f) for k, (v, f) in m.d.items()}); print('没列的材质', set(m.d) - set(MAT), '没用到的', set(MAT) - set(m.d)); print('最高', max((max(p[2] for p in v), k) for k, (v, f) in m.d.items()), '塔尖', max(m.d['white'][0], key=lambda p: p[2]))

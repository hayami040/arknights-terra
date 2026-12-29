"""五座城的体块（结构草图用，不是成品）。只搭官方俯瞰图里最认得出的几个大形，半径都是 1，放进场景时再乘。+Y 是北，观众在南。
颜色分三种：wall 墙和屋顶，deep 背着的低处，glow 自己发光的地方。"""
import math, random
PAL = {'baizao': ('#a98750', '#3a2f22', '#ffb45a'), 'yumen': ('#cfae85', '#6d543a', '#ffc278'), 'dahuang': ('#c9c2b0', '#33462f', '#e3cf9f'), 'shangshu': ('#5d7388', '#26343f', '#f0b070'), 'longmen': ('#4a5890', '#1d2140', '#a79af0')}

class M:
    def __init__(s): s.d = {}
    def add(s, k, v, f): V, F = s.d.setdefault(k, ([], [])); n = len(V); V += v; F += [tuple(i + n for i in q) for q in f]
    def prism(s, k, pts, z0, z1, taper=1.0, c=None):
        n = len(pts); c = c or (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n); s.add(k, [(x, y, z0) for x, y in pts] + [(c[0] + (x - c[0]) * taper, c[1] + (y - c[1]) * taper, z1) for x, y in pts], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    def box(s, k, x, y, z0, w, d, h, a=0, taper=1.0): ca, sa = math.cos(a), math.sin(a); s.prism(k, [(x + ca * i * w / 2 - sa * j * d / 2, y + sa * i * w / 2 + ca * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z0, z0 + h, taper)
    def wall(s, k, pts, z0, h, t):
        n = len(pts); cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n; inn = [(cx + (x - cx) * (1 - t), cy + (y - cy) * (1 - t)) for x, y in pts]
        for i in range(n): j = (i + 1) % n; s.prism(k, [pts[i], pts[j], inn[j], inn[i]], z0, z0 + h)

poly = lambda n, r, a=0: [(r * math.cos(a + i * 2 * math.pi / n), r * math.sin(a + i * 2 * math.pi / n)) for i in range(n)]
def inside(p, pts):
    c = False; n = len(pts)
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1: c = not c
    return c
def houses(m, r, pts, n, z, s, h, k='wall', hole=None):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; cx, cy = sum(xs) / len(xs), sum(ys) / len(ys); sm = [(cx + (x - cx) * .9, cy + (y - cy) * .9) for x, y in pts]
    for _ in range(n):
        p = (r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys)))
        if inside(p, sm) and not (hole and inside(p, hole)): m.box(k, *p, z, s * r.uniform(.6, 1.6), s * r.uniform(.6, 1.6), h * r.uniform(.4, 1.6), r.choice([0, .4, .8]))

def baizao(m):
    r = random.Random(3); o = poly(8, .56, math.pi / 8); m.prism('deep', o, -.3, .05); m.wall('wall', o, 0, .13, .06); i = poly(8, .33, math.pi / 8); m.wall('wall', i, 0, .15, .05); c = poly(8, .21, math.pi / 8); m.prism('wall', c, 0, .26, .97); houses(m, r, o, 520, .05, .030, .05, hole=c); houses(m, r, o, 90, .06, .013, .07, 'glow', c); m.prism('deep', poly(8, .19, math.pi / 8), .26, .275)
    for w, z, h in ((.17, .26, .15), (.135, .41, .13), (.10, .54, .12), (.06, .66, .12)): m.box('red', 0, .01, z, w, w, h, .4, .86); m.box('red', w * .42, -w * .2, z, w * .4, w * .4, h * 1.25, .4)
    m.box('red', 0, .01, .78, .022, .022, .12)
    for q in range(8):                                                                       # 外围八块城区，平时拼拢，只留细缝
        a0, a1 = q * math.pi / 4 + math.pi / 8 + .045, (q + 1) * math.pi / 4 + math.pi / 8 - .045; ro = r.uniform(.86, 1.02); rr = lambda a, R: (R * math.cos(a), R * math.sin(a)); mid = (a0 + a1) / 2; pts = [rr(a0, .62), rr(a1, .62), rr(a1, ro * r.uniform(.84, 1)), rr(mid, ro * 1.04), rr(a0, ro * r.uniform(.84, 1))]; m.prism('deep', pts, -.3, .02); m.wall('wall', pts, 0, .075, .055); houses(m, r, pts, 210, .02, .034, .035); houses(m, r, pts, 26, .03, .014, .05, 'glow')

def yumen(m):
    r = random.Random(5); w, d = 1.0, .72; o = [(-w, -d), (w, -d), (w, d), (-w, d)]; m.prism('deep', o, -.3, .10); m.wall('wall', o, 0, .42, .10)
    for i in range(27): m.box('wall', -w + .04 + i * (2 * w - .08) / 26, -d - .012, 0, .034, .05, .40)
    for s_ in (-1, 1):
        for i in range(19): m.box('wall', s_ * (w + .012), -d + .04 + i * (2 * d - .08) / 18, 0, .05, .034, .40)
    m.box('wall', -.30, -d - .05, 0, .50, .14, .47); m.box('wall', .48, -d - .05, 0, .42, .14, .45); houses(m, r, o, 150, .10, .10, .13)
    for z, q in ((.10, .44), (.34, .36), (.52, .27), (.67, .18)): m.box('wall', .34, .12, z, q * .8, q * .62, .16); m.box('glow' if z == .34 else 'wall', .34, .12, z + .13, q * 1.16, q * .9, .045, 0, .72)
    for x, y, h in ((-.10, .34, .74), (.0, .30, .92), (.09, .38, .66), (-.2, .40, .52)): m.box('wall', x, y, .1, .10, .10, h)
    m.box('wall', -w - .22, -d + .06, 0, .13, .13, .86, .2, .9); m.box('wall', w + .24, -d - .10, 0, .05, .05, 1.15); m.box('wall', w + .16, d - .2, 0, .12, .12, .74)

def dahuang(m):
    r = random.Random(8); T = .14
    for x0, x1, y0, y1 in ((-1.18, -.16, .52, .70), (.16, 1.18, .70, .52)):                                      # 一道横坝，中间折一下
        for i in range(8): a = i / 8; b = (i + 1) / 8; X0, X1 = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b; Y0, Y1 = y0 + (y1 - y0) * a, y0 + (y1 - y0) * b; m.prism('wall', [(X0, Y0 - .10), (X1, Y1 - .10), (X1, Y1 + .04), (X0, Y0 + .04)], 0, .30, 1); m.box('wall', X0, Y0 - .12, 0, .03, .12, .27)
    m.box('wall', 0, .72, 0, .36, .26, .44); m.box('wall', 0, .72, .44, .20, .12, .10)
    for i, x in enumerate((-.98, -.74, -.52, -.26, 0, .26, .52, .74, .98)):                        # 高架水渠，从坝前笔直放出来
        L = 1.62 if x == 0 else r.uniform(.95, 1.4); wd = .10 if x == 0 else .042; e = x * 1.28; n = 10; y1 = .58; P = lambda t: (x + (e - x) * t, y1 - L * t)
        (ax, ay), (bx, by) = P(0), P(1); nx = wd / 2; m.add('wall', [(ax - nx, ay, T), (ax + nx, ay, T), (bx + nx, by, T), (bx - nx, by, T), (ax - nx, ay, T + .07), (ax + nx, ay, T + .07), (bx + nx, by, T + .07), (bx - nx, by, T + .07)], [(4, 7, 6, 5), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); m.add('glow', [(ax - nx * .5, ay, T + .075), (ax + nx * .5, ay, T + .075), (bx + nx * .5, by, T + .075), (bx - nx * .5, by, T + .075)], [(3, 2, 1, 0)])
        for k in range(1, 6): q = P(k / 6); m.box('wall', *q, -.1, wd * .8, .03, T + .1)
    for x in (-.40, .40): m.box('wall', x, .30, .06, .22, .10, .16); m.box('wall', x * 1.05, .02, .06, .26, .10, .14)
    for _ in range(64):
        x, y = r.uniform(-1.05, 1.05), r.uniform(-.95, .36)
        m.box('glow' if r.random() < .55 else 'deep', x, y, .035, r.uniform(.10, .19), r.uniform(.08, .14), .03)
    for _ in range(90): m.box('wall', r.gauss(0, .36), r.uniform(-.05, .42), .05, .055, .05, r.uniform(.05, .12))

def shangshu(m):
    r = random.Random(4)
    for x, y, w, h in ((-.10, .62, .30, 1.05), (.42, .66, .24, .62), (-.60, .52, .30, .70), (.86, .40, .22, .50), (-.98, .16, .24, .56), (-.36, .92, .22, .52), (.14, .98, .20, .44)):   # 圆顶石峰
        for z0, z1, a, b in ((-.2, .45, 1.0, .82), (.45, .80, .82, .66), (.80, 1.0, .66, .30)): m.prism('rock', [(x + w * a * r.uniform(.9, 1.1) * math.cos(t * math.pi / 5), y + w * a * .8 * math.sin(t * math.pi / 5)) for t in range(10)], z0 * h, z1 * h, b / a)
        if h > .55: m.prism('snow', [(x + w * .45 * math.cos(t * math.pi / 4), y + w * .36 * math.sin(t * math.pi / 4)) for t in range(8)], h * .93, h * 1.03, .5)
    m.box('wall', -.10, .62, 1.02, .16, .16, .05); m.box('wall', -.10, .62, 1.07, .24, .24, .07, 0, .2)                                    # 峰顶凉亭
    for _ in range(120):
        x, y = r.uniform(-1.0, .72), r.uniform(-.22, .48)
        if (x - .28) ** 2 / .36 + (y + .48) ** 2 / .16 < 1: continue
        h = r.uniform(.08, .22) if r.random() < .6 else r.uniform(.28, .58); m.box('wall', x, y, 0, r.uniform(.045, .085), r.uniform(.045, .085), h)
        if r.random() < .35: m.box('glow', x, y - .045, h * r.uniform(.3, .8), .05, .02, h * .12)
    m.prism('lake', [(.28 + .56 * math.cos(t * math.pi / 14) * (1 + .12 * math.sin(t * 1.3)), -.52 + .30 * math.sin(t * math.pi / 14)) for t in range(28)], -.02, .035)
    B = [(.28 + .60 * math.cos(t), -.50 + .36 * math.sin(t)) for t in [-1.5 + i * .17 for i in range(17)]]                                    # 湖上一道弯高架桥
    for (x0, y0), (x1, y1) in zip(B, B[1:]): a = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0); m.box('deck', (x0 + x1) / 2, (y0 + y1) / 2, .15, L * 1.1, .055, .03, a); m.box('wall', x0, y0, 0, .02, .02, .15)

def longmen(m):
    r = random.Random(12); b = [(-1.0, -.35), (-.5, -.72), (.6, -.72), (1.0, -.3), (.9, .5), (.2, .74), (-.7, .6)]; m.prism('lake', [(x * 1.16, y * 1.22 - .05) for x, y in b], -.1, .03); m.prism('deep', b, -.3, .12)
    for x in (-.62, -.30, .02, .34, .66): m.box('wall', x, -.80, 0, .05, .30, .20, .0); m.box('wall', x, -.70, .10, .07, .10, .16)                # 港口的斜支柱
    for _ in range(150):
        x, y = r.gauss(0, .42), r.gauss(.05, .26)
        if not inside((x / .92, y / .92), b): continue
        c = math.exp(-((x - .05) / .42) ** 2 - ((y - .12) / .34) ** 2); h = .10 + c * r.uniform(.15, 1.0); w = r.uniform(.07, .13); m.box('wall', x, y, .12, w, w * r.uniform(.8, 1.2), h)
        if r.random() < .5: m.box('glow', x + r.choice((-1, 1)) * w * .3, y - w * .56, .12 + h * r.uniform(.2, .6), .016, .012, h * .32)
    m.box('wall', .06, .16, .12, .17, .15, 1.42); m.box('glow', .06, .082, 1.25, .13, .012, .10); m.box('wall', -.16, .20, .12, .12, .12, 1.05); m.box('wall', .28, .10, .12, .12, .12, .92)
    for i in range(12): m.box('deck', -.95 + i * .17, -.42 + .06 * math.sin(i * .6), .20, .19, .05, .03, .06)

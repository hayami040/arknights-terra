"""百灶：大炎首都。八角的移动平台上，中轴对称的宫城一层层抬高，最高处一座重檐大殿；四角高阙；西边天镜阁（双塔夹圆环），东边学宫（圆殿）；两侧是街坊酒楼。
X 东、Y 北，观众在南。所有东西按材质合进几个大网格。"""
import math, random

G0, G1, T1, T2, T3 = 1.6, 2.4, 3.8, 4.9, 5.75          # 街面、宫城地面、三层台基的高度
WX, WY0, WY1 = 9.9, -6.4, 14.0                       # 宫墙：半宽、南、北


class Heap:
    """按材质攒面，最后每种材质出一个网格"""
    def __init__(s): s.d = {}
    def add(s, m, v, f):
        V, F = s.d.setdefault(m, ([], [])); n = len(V); V += v; F += [tuple(i + n for i in q) for q in f]
    def box(s, m, x, y, z, w, d, h, tx=1, ty=1, rot=0):
        """底面中心在 (x, y, z)；tx、ty 是顶面相对底面的缩放；rot 度数"""
        c, k = math.cos(math.radians(rot)), math.sin(math.radians(rot)); v = []
        for a, b, zz in ((1, 1, z), (tx, ty, z + h)):
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p, q = i * w / 2 * a, j * d / 2 * b; v.append((x + p * c - q * k, y + p * k + q * c, zz))
        s.add(m, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    def slab(s, m, pts, z, h, grow=1):
        """任意多边形（逆时针）的板"""
        n = len(pts); v = [(x, y, z) for x, y in pts] + [(x * grow, y * grow, z + h) for x, y in pts]
        s.add(m, v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)])
    def bar(s, m, pts, w, h, up=0):
        """沿折线的方条：屋脊、管子"""
        v, f = [], []; n = len(pts)
        for i, p in enumerate(pts):
            a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l * w / 2, dx / l * w / 2
            v += [(p[0] - nx, p[1] - ny, p[2] + up - h / 2), (p[0] + nx, p[1] + ny, p[2] + up - h / 2), (p[0] + nx, p[1] + ny, p[2] + up + h / 2), (p[0] - nx, p[1] - ny, p[2] + up + h / 2)]
        for i in range(n - 1):
            for j in range(4): f.append((i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j))
        s.add(m, v, f + [(3, 2, 1, 0), tuple(4 * n - 4 + j for j in range(4))])
    def lathe(s, m, x, y, prof, seg=28, axis='z'):
        v, f = [], []; n = len(prof)
        for i in range(seg):
            a = 2 * math.pi * i / seg
            for r, z in prof: v.append((x + r * math.cos(a), y + r * math.sin(a), z))
        for i in range(seg):
            for j in range(n - 1): a, b = i * n + j, (i + 1) % seg * n + j; f.append((a, b, b + 1, a + 1))
        s.add(m, v, f)
    def ring(s, m, x, y, z, R, r, seg=40):
        """立着的圆环，正面朝南"""
        v, f = [], []; k = 6
        for i in range(seg):
            a = 2 * math.pi * i / seg
            for j in range(k): b = 2 * math.pi * j / k; q = R + r * math.cos(b); v.append((x + q * math.cos(a), y + r * math.sin(b), z + q * math.sin(a)))
        for i in range(seg):
            for j in range(k): f.append((i * k + j, (i + 1) % seg * k + j, (i + 1) % seg * k + (j + 1) % k, i * k + (j + 1) % k))
        s.add(m, v, f)

    def roof(s, x, y, z, W, D, h, top=None, lift=.35, tile='tile', ridge='gold', edge='under', th=.16, bow=.5, rw=.16, ribs=0, ns=12, nt=5, horn=True):
        """四面坡的屋檐：檐口半宽 W、半深 D，收到 top=(半宽, 半深)；坡面往里凹，翼角翘起。top 半深为 0 是正脊"""
        a, b = top if top else (W - D if W > D else .02, D - W if D > W else 0)
        def P(t, u, side):
            q = (1 - t) ** 2 * abs(u) ** 5; k = 1 + .05 * q; X, Y = (W + (a - W) * t) * k, (D + (b - D) * t) * k; zz = z + h * ((1 - bow) * t + bow * t * t) + lift * q
            return [(X * u, -Y), (X, Y * u), (-X * u, Y), (-X, -Y * u)][side] + (zz,)
        at = lambda p, dz=0: (x + p[0], y + p[1], p[2] + dz)
        for sd in range(4):
            v = [at(P(j / nt, -1 + 2 * i / ns, sd)) for j in range(nt + 1) for i in range(ns + 1)]; w = ns + 1
            s.add(tile, v, [(j * w + i, j * w + i + 1, j * w + w + i + 1, j * w + w + i) for j in range(nt) for i in range(ns)])
            e = [P(0, -1 + 2 * i / ns, sd) for i in range(w)]; v = [at(p) for p in e] + [at(p, -th) for p in e] + [at((p[0] * .62, p[1] * .62, z), -th) for p in e]
            s.add(edge, v, [(w + i, w + i + 1, i + 1, i) for i in range(ns)] + [(2 * w + i, 2 * w + i + 1, w + i + 1, w + i) for i in range(ns)])
            if ribs:                                                                # 筒瓦的垄
                n = int((W if sd % 2 == 0 else D) * 2 / ribs)
                for i in range(1, n):
                    u0 = -1 + 2 * i / n; L = (W if sd % 2 == 0 else D) * u0; l2 = a if sd % 2 == 0 else b; l1 = W if sd % 2 == 0 else D; tm = 1 if abs(L) <= l2 else (l1 - abs(L)) / (l1 - l2)
                    pts = []
                    for j in range(5): t = tm * j / 4 * .97; ln = l1 + (l2 - l1) * t; pts.append(at(P(t, max(-1, min(1, L / max(ln, 1e-3))), sd)))
                    s.bar(tile, pts, .09, .10, .03)
            if ridge: s.bar(ridge, [at(P(j / 6, 1, sd)) for j in range(7)], rw, rw * 1.3, rw * .3)
        if top and a > .05 and b > .05: s.add(tile, [(x + i * a, y + j * b, z + h - .01) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)])
        if ridge and not top or b == 0:
            L = max(a, b); s.box(ridge, x, y, z + h - .06, *((2 * a + rw, rw * 1.5) if a >= b else (rw * 1.5, 2 * b + rw)), rw * 2.0)
            if horn and L > .2:
                for i in (-1, 1): s.box(ridge, x + i * (a - rw * .4) * (a >= b), y + i * (b - rw * .4) * (b > a), z + h, rw * 1.8, rw * 1.8, rw * 1.9, .55, .7)

    def eaves(s, x, y, z, w, d, n, out, gap=.34, th=.15, m='tile'):
        """官方那种方匣子的檐：一层层薄板往外挑，中间凹进去一道黑"""
        for i in range(n): k = out * (.72 + .28 * i / max(1, n - 1)) * 2; s.box('dark', x, y, z + i * gap, w, d, gap); s.box(m, x, y, z + i * gap + gap - th, w + k, d + k, th, 1 - .22 / (w + k), 1 - .22 / (d + k))
        return z + n * gap

    def cornice(s, x, y, z, w, d, h, out, n=3, mats=('red', 'under')):
        """斗拱：几层往外挑的板，上大下小"""
        for i in range(n): k = out * (i + 1) / n; s.box(mats[i % len(mats)], x, y, z + h * i / n, w + 2 * k, d + 2 * k, h / n * (.62 if i < n - 1 else 1))
    def colonnade(s, m, x, y, z, w, d, h, n, r=.2, sides=True):
        for i in range(n): px = x - w / 2 + w * i / (n - 1); s.box(m, px, y - d / 2, z, r, r, h); s.box(m, px, y + d / 2, z, r, r, h)
        if sides:
            k = max(2, int(n * d / w))
            for i in range(1, k): py = y - d / 2 + d * i / k; s.box(m, x - w / 2, py, z, r, r, h); s.box(m, x + w / 2, py, z, r, r, h)


def octagon(w, y0, y1, c): return [(-w + c, y0), (w - c, y0), (w, y0 + c), (w, y1 - c), (w - c, y1), (-w + c, y1), (-w, y1 - c), (-w, y0 + c)]


def hull(H):
    """移动平台：上沿一圈挑出来的厚板，下面凹进去一道黑，再下面是舱体和履带"""
    H.slab('dark', octagon(15.6, -14.2, 14.4, 5.6), -3, 4.2); H.slab('conc', octagon(17.3, -15.7, 15.9, 6.2), .75, G0 - .75); E = octagon(17.0, -15.4, 15.6, 6.1)
    for i in range(8):
        a, b = E[i], E[(i + 1) % 8]; l = math.hypot(b[0] - a[0], b[1] - a[1]); r = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); at = lambda t, k=1: ((a[0] + (b[0] - a[0]) * t) * k, (a[1] + (b[1] - a[1]) * t) * k); h = (.35, .8, 1.7, 1.9, 1.9, 1.9, 1.7, .8)[i]
        H.box('conc', *at(.5, .99), G0 - .3, l, .4 if i == 0 else .95, h + .3, 1, 1 if i == 0 else .8, r)
        if i: H.box('tile', *at(.5, .99), G0 + h, l, 1.05, .16, 1, .7, r)
        if i:
            for t in {1: (0, .5, .92), 7: (.08, .5, 1)}.get(i, (.28, .5, .72)): H.box('conc', *at(t, .985), G0 - .3, 1.7, 1.7, h + .9, .84, .84, r); H.box('tile', *at(t, .985), G0 + h + .6, 1.75, 1.75, .2, .84, .84, r)
        if i in (1, 7, 3, 5):                                                                      # 斜边上三个大舱体
            for t in (.2, .5, .8): H.box('conc' if t == .5 else 'concD', *at(t, .975), -2.4, 2.1, 1.5, 3.0 if t == .5 else 2.7, .94, .8, r)
    for sx in (-1, 1):
        track(H, sx * 6.3, -15.4, 6.6); H.box('dark', sx * 2.75, -14.3, -2, .8, 1.0, 2.2); H.box('concD', sx * 2.75, -15.0, .1, .9, 1.4, .7)
        for py in (-5.2, .1, 5.4): H.box('steel', sx * 17.1, py, -2, 2.2, 4.4, 2.7, .8, .86); H.box('conc', sx * 16.9, py, .7, 2.0, 3.4, .5)


def track(H, x, y, L):
    n = 8; r = 1.15; z = -.15; pr = [(L / 2 - r + r * math.sin(math.pi * i / n), -r * math.cos(math.pi * i / n)) for i in range(n + 1)] + [(-L / 2 + r - r * math.sin(math.pi * i / n), r * math.cos(math.pi * i / n)) for i in range(n + 1)]
    m = len(pr); v = [(x + a, y - 1.6, z + b) for a, b in pr] + [(x + a, y + .8, z + b) for a, b in pr]; H.add('steel', v, [tuple(range(m)), tuple(range(m, 2 * m))[::-1]] + [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)])
    for i in range(9): H.box('dark', x + (i - 4) * .62, y - 1.62, z - r - .02, .22, .3, .75)          # 履带齿
    H.box('conc', x, y - 1.35, z - .35, L * .86, .9, 1.35, .94, .7); H.box('concD', x, y - .2, z + .7, L * .7, 2.0, .8)
    for i in (-1, 0, 1): H.box('dark', x + i * 1.75, y - 1.72, z - .05, .9, .2, .32)


def plaza(H):
    """正面：坡道、御道、金水河和五座桥。都压得很低"""
    y0, y1 = -19.4, -15.3; w = 1.9
    H.add('concD', [(-w, y0, -2), (w, y0, -2), (w, y1, -2), (-w, y1, -2), (-w, y0, -.1), (w, y0, -.1), (w, y1, G0 + .02), (-w, y1, G0 + .02)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    H.bar('conc', [(0, y0, -.06), (0, y1, G0 + .06)], 1.3, .1)
    for sx in (-1, 1): H.bar('concD', [(sx * (w + .15), y0, -.3), (sx * (w + .15), y1 - .1, G0)], .55, 1.1)
    H.box('pave', 0, -11.4, G0, 23.0, 7.6, .05); H.box('pale', 0, -11.2, G0, 2.6, 7.8, .10)
    for sx in (-1, 1): H.box('gold', sx * 1.65, -11.2, G0, .22, 7.8, .16); H.box('conc', sx * 6.6, -11.4, G0, .6, 7.4, .09)
    H.box('water', 0, -12.7, G0, 22.0, 1.5, .12)
    for sy in (-1, 1): H.box('conc', 0, -12.7 + sy * .85, G0, 22.0, .28, .3)
    for x, bw in ((0, 2.7), (-4.2, 1.3), (4.2, 1.3), (-8.6, 1.3), (8.6, 1.3)): H.box('pale' if x == 0 else 'conc', x, -12.7, G0, bw, 2.6, .5, 1, .7)


def wall(H, x, y, w, d, z, h):
    """朱墙：混凝土墙脚、红墙身、黑瓦压顶、一道暗金的脊"""
    ns = d > w; H.box('concD', x, y, z - 1, w + .3, d + .3, 1.4); H.box('red', x, y, z + .4, w, d, h - .4); H.box('tile', x, y, z + h, w + (.7 if ns else 0), d + (0 if ns else .7), .26, *((.35, 1) if ns else (1, .35))); H.box('gold', x, y, z + h + .24, .26 if ns else w, d if ns else .26, .16)


def que(H, x, y, z, w, h, up):
    """高阙：收分的红墩子夹在四根混凝土棱里，上面两截叠板檐的方匣子，平顶，一道金脊"""
    H.box('conc', x, y, z - 1.2, w + .7, w + .7, 1.8); H.box('red', x, y, z + .6, w, w, h - .6, .9, .9); k = w * .9
    for sx in (-1, 1):
        for sy in (-1, 1): H.box('conc', x + sx * w * .42, y + sy * w * .42, z + .2, .62, .62, h - .2, .85, .85)
    t = H.eaves(x, y, z + h, k * .96, k * .96, 3, .72); H.box('redD', x, y, t, k * .86, k * .86, up); H.box('lamp', x, y - k * .435, t + up * .3, k * .5, .05, up * .34); t = H.eaves(x, y, t + up, k * .84, k * .84, 2, .78)
    H.roof(x, y, t, k * .42 + .84, k * .42 + .84, .5, (k * .34, k * .34), .1, ridge=None, th=.12, bow=.2, ns=6, nt=2); H.box('gold', x, y, t + .1, k * .84 + 1.5, k * .84 + 1.5, .12, .97, .97); H.box('concD', x, y, t + .5, k * .5, k * .5, .35)


def terraces(H):
    """三层台基：整面的混凝土，往里收分；几道深槽，边上一圈白石栏"""
    H.box('conc', 0, 3.8, G0 - .5, 2 * WX + 1.7, 21.9, G1 - G0 + .5); H.box('pave', 0, -3.2, G1, 2 * WX - .6, 5.8, .05)
    for (w, y0, a, b, slots) in ((8.7, -.2, G1, T1, (4.0, 6.3)), (7.9, 1.3, T1, T2, (3.4, 5.6)), (7.2, 2.8, T2, T3, ())):
        y1 = 13.6; yc, d = (y0 + y1) / 2, y1 - y0; H.box('conc', 0, yc, a, 2 * w + .5, d + .5, b - a - .22, 1 - .5 / w, 1 - .5 / d); H.box('concD', 0, yc, b - .26, 2 * w - .4, d - .4, .14); H.box('stone', 0, yc, b - .16, 2 * w, d, .16)
        for q in slots:
            for sx in (-1, 1):
                for i in range(3): H.box('dark', sx * (q + i * .52), y0 - .12, a + .2, .24, .4, b - a - .6)
        for sx in (-1, 1): H.box('stone', sx * (w - .12), yc, b, .24, d, .42); H.box('stone', sx * (w + 2.0) / 2, y0 + .12, b, w - 2.0, .24, .42)
    y0, y1 = -4.0, 3.2; st = 18                                                                     # 中轴大台阶
    for i in range(st): t = i / st; H.box('stone' if i % 2 else 'conc', 0, (y0 + (y1 - y0) * t + y1) / 2, G1, 3.6, (y1 - y0) * (1 - t), (T3 - G1) * (i + 1) / st)
    H.bar('pale', [(0, y0, G1 + .2), (0, y1, T3 + .16)], 1.2, .24)
    for sx in (-1, 1): H.bar('conc', [(sx * 2.05, y0 - .2, G1 - .2), (sx * 2.05, y1 + .2, T3 - .1)], .6, 1.1); H.box('conc', sx * 2.05, y0 - .4, G1 - .1, .9, .9, 1.1)


def hall(H):
    """大殿：两根通高的混凝土巨墩夹着红殿身，下檐宽，上檐重，屋脊是一根粗金梁"""
    y, z = 8.4, T3; H.box('conc', 0, y, z, 13.4, 9.4, .3); z += .3
    H.box('redD', 0, y, z, 10.4, 6.8, 2.3); H.box('lamp', 0, y - 3.42, z + .1, 1.7, .06, 1.8)
    for x in (-.45, .45): H.box('dark', x, y - 3.46, z + .1, .12, .06, 1.9)
    H.box('gold', 0, y - 3.5, z + 2.0, 2.3, .2, .24)
    for x in (-2.35, 2.35): H.box('lamp2', x, y - 3.42, z + .5, .5, .05, 1.1)
    H.colonnade('red', 0, y, z, 9.4, 8.2, 2.3, 6, .55, False)
    for sx in (-1, 1): H.box('conc', sx * 5.75, y, z - .3, 2.1, 8.2, 6.0, .92, .82); H.box('concD', sx * 5.75, y - 3.86, z, .5, .5, 2.4)
    z += 2.15; H.box('red', 0, y, z, 11.4, 8.4, .3); H.box('concD', 0, y, z + .3, 12.4, 9.3, .2); z += .5
    H.roof(0, y, z, 7.9, 5.1, 1.0, (6.0, 3.0), .3, ribs=.6, rw=.26, ns=24, th=.26, bow=.35, ridge='tile')
    z += .8; H.box('red', 0, y, z, 10.2, 5.7, 2.2); H.box('dark', 0, y - 2.87, z + .95, 8.6, .05, .4); H.box('lamp', 0, y - 2.93, z + .45, 1.3, .05, .95)
    for i in range(7): H.box('redD', -4.2 + i * 1.4, y - 2.9, z + .2, .3, .22, 1.9)
    H.box('gold', 0, y, z + 1.8, 10.5, 6.0, .2); z = H.eaves(0, y, z + 2.0, 11.6, 6.0, 2, .7, .3)
    H.roof(0, y, z, 7.4, 4.1, 2.1, (4.8, 0), .36, ribs=.6, rw=.4, ns=24, nt=7, th=.3, bow=.4)


def gate(H):
    """午门：一整块红墩台，三个门洞，两臂往前伸，上面一座门楼"""
    y = WY0; H.box('concD', 0, y, G0, 8.6, 3.2, .8); H.box('red', 0, y, G0 + .7, 8.2, 2.8, 2.5, .97, .9); H.box('stone', 0, y, G0 + 3.2, 8.4, 2.9, .3)
    for x, w, h in ((0, 1.5, 2.0), (-2.5, 1.0, 1.6), (2.5, 1.0, 1.6)): H.box('dark', x, y - 1.42, G0, w, .5, h)
    H.box('lamp', 0, y - 1.7, G0 + .1, .8, .04, 1.3); z = G0 + 3.5
    H.box('redD', 0, y, z, 6.0, 1.7, 1.3); H.box('lamp2', 0, y - .87, z + .3, 1.6, .04, .6); H.colonnade('red', 0, y, z, 6.4, 2.1, 1.2, 6, .3, False); H.box('concD', 0, y, z + 1.2, 6.8, 2.5, .25)
    H.roof(0, y, z + 1.6, 4.3, 2.0, 1.15, (2.9, 0), .28, rw=.26, ribs=.6, ns=18, th=.22, bow=.35)
    for sx in (-1, 1):
        X = sx * 5.2; H.box('concD', X, y - .9, G0, 2.5, 4.8, .8); H.box('red', X, y - .9, G0 + .7, 2.2, 4.5, 2.1, .92, .96); H.box('stone', X, y - .9, G0 + 2.8, 2.3, 4.6, .25); t = H.eaves(X, y - 2.0, G0 + 3.05, 1.5, 1.7, 2, .5, .42); H.roof(X, y - 2.0, t, 1.25, 1.35, .45, (.6, .7), .08, ridge=None, th=.1, ns=4, nt=2)


def palace(H):
    terraces(H); L = WX - 6.2
    for sx in (-1, 1):
        wall(H, sx * (6.0 + L / 2), WY0, L, .8, G1, 2.1); wall(H, sx * WX, (WY0 + WY1) / 2, .8, WY1 - WY0, G1, 2.1); wall(H, sx * WX / 2, WY1, WX, .8, G1, 2.1)
        que(H, sx * WX, WY0, G1, 2.5, 2.7, .8); que(H, sx * (WX - .2), WY1 - 1.6, G1, 2.9, 3.3, .9)
    gate(H); hall(H)


def tianjing(H, x, y):
    """天镜阁：两座夹板一样的高塔，中间吊着圆筒，前面一个大圆环"""
    z = G0; H.box('conc', x, y, z, 5.4, 3.8, .7); H.box('dark', x, y, z + .7, 5.0, 3.3, .6); H.box('stone', x, y, z + 1.3, 5.3, 3.6, .25); z += 1.55
    for sx in (-1, 1):
        X = x + sx * 1.75; H.box('pale', X, y, z, 1.5, 2.4, 4.4)
        for i in range(8): H.box('dark', X + sx * .28, y + .1, z + .3 + i * .5, 1.3, 2.5, .2)
        t = H.eaves(X, y, z + 4.3, 1.4, 2.2, 1, .45, .3); H.box('pale', X, y, t, 1.2, 1.9, 1.3); t = H.eaves(X, y, t + 1.3, 1.1, 1.8, 2, .55, .26); H.box('concD', X, y, t, .8, 1.2, .3)
    H.lathe('concD', x, y, [(.05, z + .5), (.8, z + 1.5), (.9, z + 2.1), (.9, z + 4.0), (.7, z + 4.8), (.3, z + 5.4), (.05, z + 5.6)], 20); H.box('dark', x, y, z + 3.1, 2.2, 1.3, .3); H.box('dark', x, y, z, 2.0, 1.8, .9)
    H.ring('halo', x, y - 1.6, z + 3.3, 2.0, .15)
    for sx in (-1, 1): H.box('steel', x + sx * 1.95, y - 1.35, z + 3.2, .4, .6, .26)


def academy(H, x, y):
    """学宫：一圈环形的混凝土讲堂，围着中间两重檐的圆殿"""
    z = G0; H.lathe('conc', x, y, [(2.75, z), (2.75, z + 1.5), (2.2, z + 1.5), (2.2, z)], 40); H.lathe('stone', x, y, [(3.0, z + 1.4), (3.0, z + 1.65), (2.85, z + 1.8), (2.1, z + 1.8), (1.95, z + 1.6)], 40); H.lathe('pave', x, y, [(2.3, z + .1), (0, z + .1)], 24)
    for r, h, e, top, rise in ((1.5, 2.6, 2.05, 1.15, .5), (1.12, 1.3, 1.7, .25, 1.0)):
        H.lathe('red', x, y, [(r, z), (r, z + h)], 20); H.box('lamp', x, y - r, z + h * .62, r * .8, .1, .3)
        H.lathe('under', x, y, [(r, z + h - .1), (e, z + h), (e, z + h + .16)], 36); H.lathe('tile', x, y, [(e, z + h + .16), ((e + top) * .5, z + h + .16 + rise * .4), (top, z + h + .16 + rise)], 36); z += h + .1 + rise
    H.lathe('gold', x, y, [(.34, z - .1), (.34, z + .15), (.16, z + .25), (.2, z + .5), (.02, z + 1.0)], 12)


def tavern(H, x, y, w, d, n):
    """酒楼：一层层挑檐，窗子亮着，屋后一根烟囱"""
    z = G0; H.box('conc', x, y, z, w + .2, d + .2, .5); z += .5
    for i in range(n):
        k = 1 - .12 * i; W, D = w * k, d * k; H.box('wood', x, y, z, W, D, 1.15); H.box('lamp', x, y - D / 2, z + .3, W * .74, .06, .34); H.box('lamp', x - W / 2, y, z + .3, .06, D * .6, .3)
        if i == n - 1: H.roof(x, y, z + 1.15, W / 2 + .4, D / 2 + .4, .62, None, .16, rw=.14, tile='tileQ', ridge='tileQ', ns=8, nt=3, th=.14, bow=.3)
        else: H.box('tileQ', x, y, z + 1.12, W + .8, D + .8, .24, .86, .86)
        z += 1.33


def block(H, x, y, w, d, h, kind):
    """街坊里的房子：0 坡顶，1 平顶混凝土楼加黑檐板，2 高的混凝土塔"""
    z = G0; m = ('warm', 'conc', 'conc')[kind]; H.box(m, x, y, z, w, d, h)
    if kind == 0: H.roof(x, y, z + h, w / 2 + .22, d / 2 + .22, min(w, d) * .32, None, .08, rw=.1, tile='tileQ', ridge='tileQ', ns=4, nt=2, th=.12, bow=.2, horn=False)
    elif kind == 1:
        H.box('tileQ', x, y, z + h, w + .4, d + .4, .2); H.box('concD', x + w * .1, y, z + h + .2, w * .5, d * .55, .45)
        for i in range(2): H.box('dark', x, y - .02, z + h * (.3 + .32 * i), w * .86, d + .02, .22)
    else:
        for i in range(int(h / .62) - 1): H.box('dark', x + .02, y - .06, z + .5 + i * .62, w * .7, d, .26)
        t = H.eaves(x, y, z + h, w * .94, d * .94, 2, .4, .3); H.box('concD', x, y, t, w * .5, d * .5, .4)


def skyhall(H, x, y, L, z):
    """架在四根高柱上的长廊"""
    for i in (-1, 1):
        for sy in (-1, 1): H.box('wood', x + i * L * .36, y + sy * .62, G0, .34, .34, z - G0 + .1)
        H.box('steel', x + i * L * .36, y, z - .5, .3, 1.6, .24)
    H.box('concD', x, y, z, L, 1.8, .35); H.box('lamp', x, y, z + .35, L * .84, 1.2, .5); H.colonnade('wood', x, y, z + .35, L * .9, 1.6, .6, 6, .18, False); H.roof(x, y, z + .98, L / 2 + .4, 1.4, .8, None, .24, rw=.16, tile='tileQ', ridge='tileQ', ns=10, th=.18, bow=.4, horn=False)


def row(H, x, y, w, d, h, m='warm'):
    """一长条坡顶的街坊"""
    H.box(m, x, y, G0, w, d, h); H.roof(x, y, G0 + h, w / 2 + .15, d / 2 + .22, d * .42, (w / 2 - d * .35, 0), .05, rw=.12, tile='tileQ', ridge='tileQ', ns=4, nt=2, th=.12, bow=.2, horn=False)


SMOKE = False      # 炊烟。开着时半透明的面会往深度图、编号图里撒零星的点，描的时候出黑点；要烟就在描完以后叠
STACKS = ((11.5, 9.0, 5.6), (16.0, 8.9, 4.2), (16.3, .6, 4.2), (11.6, -4.0, 3.6), (13.6, -6.6, 3.0))      # 百灶的烟囱


def smoke(K, mat):
    """炊烟：几缕半透明的烟，从烟囱口往上，偏北飘"""
    out = []
    for sx in (-1, 1):
        for k, (x, y, h) in enumerate(STACKS[:3]):
            r = random.Random(k * 7 + sx); n, m = 16, 10; L = 8.0 - 1.1 * k; v, f = [], []
            for i in range(n + 1):
                t = i / n; cx = sx * x + 2.4 * t * t + .45 * math.sin(t * 6 + k * 2) * t; cy = y + 3.0 * t * t; cz = G0 + h + .2 + L * t; q = .18 + 1.25 * t ** .9
                for j in range(m): a = 2 * math.pi * j / m; w = q * (1 + .28 * math.sin(3 * a + i * .9 + k) * t + r.uniform(-.06, .06)); v.append((cx + w * math.cos(a), cy + w * math.sin(a), cz + .25 * w * math.sin(a * 2 + i)))
            for i in range(n):
                for j in range(m): f.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
            out.append(K.mesh(f'百灶-烟{sx}{k}', v, f, mat, 180))
    return out


def smoke_mat(K):
    """正对着看的地方浓，边上散掉，越高越淡"""
    import bpy
    m = bpy.data.materials.new('百灶-烟'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o, d, h, mx, lw, ns, mu, mp = (N('ShaderNode' + k) for k in ('OutputMaterial', 'BsdfDiffuse', 'BsdfTransparent', 'MixShader', 'LayerWeight', 'TexNoise', 'Math', 'MapRange'))
    d.inputs[0].default_value = (*K.lin('#c9c4c0'), 1); lw.inputs[0].default_value = .5; mp.inputs['From Min'].default_value = .75; mp.inputs['From Max'].default_value = .1; mp.inputs['To Min'].default_value = 0; mp.inputs['To Max'].default_value = .30        # 单层别超过一半不透明，否则会挡进深度图，描的时候出黑点
    ns.inputs['Scale'].default_value = .9; mu.operation = 'MULTIPLY'
    nt.links.new(lw.outputs['Facing'], mp.inputs[0]); nt.links.new(mp.outputs[0], mu.inputs[0]); nt.links.new(ns.outputs[0], mu.inputs[1]); tc, sp, fd, m2 = (N('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'MapRange', 'Math')); fd.inputs['From Min'].default_value = .15; fd.inputs['From Max'].default_value = .95; fd.inputs['To Min'].default_value = 1.5; fd.inputs['To Max'].default_value = 0; m2.operation = 'MULTIPLY'; nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], fd.inputs[0]); nt.links.new(fd.outputs[0], m2.inputs[0]); nt.links.new(mu.outputs[0], m2.inputs[1]); nt.links.new(m2.outputs[0], mx.inputs[0]); nt.links.new(h.outputs[0], mx.inputs[1]); nt.links.new(d.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m


def quarters(H):
    """两侧街坊：左右同一套布置，一排排长条屋顶，中间一条南北大街，隔几排冒出一座楼，越往北越高"""
    for sx in (-1, 1):
        r = random.Random(11); X = lambda x: sx * x
        (tianjing if sx < 0 else academy)(H, X(13.8), 6.6); skyhall(H, X(13.7), -4.6, 5.0, G0 + 2.4); tavern(H, X(12.2), -.7, 2.0, 2.0, 3); tavern(H, X(15.0), 2.3, 1.7, 1.7, 2)
        for x, y, w, d, h, k in ((12.4, 11.3, 2.0, 2.0, 5.0, 2), (14.8, 10.4, 1.5, 1.7, 3.4, 2), (15.0, -1.8, 1.7, 2.2, 3.8, 2), (12.2, -6.7, 1.7, 1.5, 1.9, 1)): block(H, X(x), y, w, d, h, k)
        for x, y, w in ((12.1, 3.2, 2.1), (12.1, 1.6, 2.1), (14.9, .4, 1.9), (13.5, -2.9, 4.8), (14.9, -6.6, 2.2), (13.4, -8.3, 4.7), (12.6, -9.9, 3.4)): row(H, X(x), y, w, 1.1, r.uniform(.8, 1.1) * (.8 if y < -8 else 1.1), r.choice(('warm', 'conc', 'warm')))
        for x, y, h in STACKS: H.lathe('concD', X(x), y, [(.36, G0), (.27, G0 + h), (.34, G0 + h), (.34, G0 + h + .3), (.2, G0 + h + .3), (.2, G0 + h)], 10); H.box('conc', X(x), y, G0, 1.0, 1.0, .9)
        for x in (4.0, 7.2): H.box('conc', X(x), 14.8, G0, 2.4, .8, 1.6)


def build(K):
    p = lambda n, c, **k: K.paint('百灶-' + n, c, **{**dict(rough=.85, vary=.13, grain=.55, spec=.2), **k})
    M = dict(conc=p('混凝土', '#a2937e'), concD=p('暗混凝土', '#605850'), pale=p('御道', '#cdc3b0', vary=.08), stone=p('白石', '#bdb5a6', vary=.08), pave=p('地砖', '#4d4b4c', rough=.5, spec=.4), dark=p('深处', '#1d1c1f'), steel=p('钢', '#38383c', rough=.6), tile=p('黑瓦', '#38353a', rough=.5, spec=.5, vary=.18),
             tileQ=p('街坊瓦', '#5a4d46', rough=.7, vary=.22), under=p('檐下', '#3b1a15'), red=p('朱墙', '#a62817', vary=.12), redD=p('暗朱', '#6a1a12'), gold=p('暗金', '#9d7230', rough=.4, metal=.2, vary=.15), wood=p('木', '#5b3224'), warm=p('灰泥', '#94785e'), water=p('水', '#14262c', rough=.12, spec=.6, vary=.05),
             lamp=K.glow('百灶-灯', '#ff9634', 2.4), lamp2=K.glow('百灶-窗', '#ff8428', 1.5), halo=K.glow('百灶-环', '#ffdca0', 1.1))
    H = Heap(); hull(H); plaza(H); palace(H); quarters(H)
    return K.group('baizao', [K.mesh('百灶-' + m, v, f, M[m], 32) for m, (v, f) in H.d.items()] + (smoke(K, smoke_mat(K)) if SMOKE else []))

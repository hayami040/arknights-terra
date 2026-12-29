"""龙门：一整块带履带的移动平台，上面一丛高低悬殊的高楼，高架桥从楼前穿过，前沿是贫民窟。
坐标：u 沿平台长边，v 沿短边，整座城最后顺时针转 TURN 度，让长边迎光、短边背光。"""
import math, random
from mathutils import Vector

TURN = -24
LOW, UP = 3.2, 4.4            # 前沿低台面、主台面的高度（LIFT 之前）
LIFT = .8                     # 整座城再抬高多少，让平台侧面更厚

class Bag:
    """一种材质攒成一个网格"""
    def __init__(s): s.v, s.f = [], []
    def add(s, vs, fs): n = len(s.v); s.v += [tuple(p) for p in vs]; s.f += [tuple(i + n for i in f) for f in fs]

HEX = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def spin(x, y, r): c, s = math.cos(math.radians(r)), math.sin(math.radians(r)); return x * c - y * s, x * s + y * c

def build(K):
    R = random.Random(7)
    M = {
        'conc':  K.paint('lm-混凝土', '#80949a', .7, .10, .35),
        'pale':  K.paint('lm-浅混凝土', '#b8c5c6', .6, .08, .4),
        'dark':  K.paint('lm-暗混凝土', '#425259', .7, .12, .4),
        'glass': K.paint('lm-玻璃', '#1b303a', .16, .20, .5, spec=.7),
        'blue':  K.paint('lm-亮玻璃', '#3f7583', .14, .16, .5, spec=.7),
        'steel': K.paint('lm-钢', '#263138', .5, .12, .6, spec=.5),
        'wet':   K.paint('lm-湿地面', '#34434a', .22, .22, .3, spec=.6),
        'road':  K.paint('lm-桥面', '#93a0a1', .35, .10, .3, spec=.5),
        'rust':  K.paint('lm-锈铁皮', '#54413a', .7, .22, .8),
        'tin':   K.paint('lm-铁皮', '#55656b', .5, .18, .8),
        'tile':  K.paint('lm-瓦', '#1f4a4b', .45, .12, 1),
        'cyan':  K.glow('lm-霓虹青', '#12dbe6', 2.3),
        'red':   K.glow('lm-霓虹红', '#ff1c22', 2.6),
        'lamp':  K.glow('lm-灯', '#ffc987', 1.7),
    }
    B = {k: Bag() for k in M}

    # ---------- 基本形 ----------
    def block(m, u, v, z0, z1, w, d, r=0, t=(1, 1), sl=(0, 0), off=(0, 0)):
        """方块：t 是顶面缩放，sl 是顶面斜度，off 是顶面错位"""
        p = []
        for z, a, b, k in ((z0, 1, 1, 0), (z1, t[0], t[1], 1)):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                x, y = sx * w / 2 * a + off[0] * k, sy * d / 2 * b + off[1] * k; X, Y = spin(x, y, r); p.append((u + X, v + Y, z + (sl[0] * x + sl[1] * y) * k))
        B[m].add(p, HEX)
    def beam(m, a, b, w, h=None, t=1):
        """从 a 到 b 的一根方梁；t 是末端粗细倍数"""
        a, b = Vector(a), Vector(b); h = h or w; d = (b - a).normalized(); s = d.cross(Vector((0, 0, 1))); s = s.normalized() if s.length > 1e-3 else Vector((1, 0, 0)); n = s.cross(d); p = []
        for c, k in ((a, 1), (b, t)): p += [c - s * w / 2 * k - n * h / 2 * k, c + s * w / 2 * k - n * h / 2 * k, c + s * w / 2 * k + n * h / 2 * k, c - s * w / 2 * k + n * h / 2 * k]
        B[m].add(p, HEX)
    def slab(m, poly, z0, z1, grow=0):
        """多边形台面；grow 是底边往里收多少"""
        n = len(poly); cx, cy = sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n; lo = []
        for x, y in poly: l = math.hypot(x - cx, y - cy); k = 1 - grow / l; lo.append((cx + (x - cx) * k, cy + (y - cy) * k, z0))
        B[m].add(lo + [(x, y, z1) for x, y in poly], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    def faces(u, v, w, d, r):
        """朝观众的墙面：给 (沿墙位置, 离墙距离) 换成平面坐标的函数、墙宽、墙的角度"""
        for a, L, D in ((0, w, d), (90, d, w), (180, w, d), (270, d, w)):
            nx, ny = spin(0, -1, r + a + TURN)
            if ny > .12: continue
            def at(s, o, a=a, D=D): x, y = spin(s, -D / 2 - o, r + a); return u + x, v + y
            yield at, L, r + a
    def panel(m, at, ang, s, z0, z1, w, o=.03, th=.06): x, y = at(s, o - th / 2); block(m, x, y, z0, z1, w, th, ang)
    def lit(at, ang, L, z0, z1, n, o):
        """零星几层亮着的窗"""
        for _ in range(n):
            w = R.choice((.2, .3, .3, .7)); s = R.uniform(-L / 2 + .3, L / 2 - .3) if L > .8 else 0; z = z0 + R.random() * (z1 - z0); panel('lamp', at, ang, s, z, z + .13, min(w, L * .5), o)

    # ---------- 楼 ----------
    def roof(u, v, z, w, d, r):
        """只有高楼才用浅色顶，矮楼用暗顶，让高架桥是低处唯一的一条亮带"""
        hi = z > 8.6; block('dark', u, v, z - .02, z + .2, w, d, r); block('pale' if hi else R.choice(('steel', 'dark', 'tin')), u, v, z + .18, z + .3, w * 1.05, d * 1.05, r)
        for _ in range(R.choice((1, 1, 2))):
            x, y = spin(w * R.uniform(-.28, .28), d * R.uniform(-.2, .28), r); block(R.choice(('conc', 'dark', 'tin')), u + x, v + y, z + .28, z + .28 + R.uniform(.25, 1.0), w * R.uniform(.22, .55), d * R.uniform(.25, .5), r)
        if R.random() < .35: x, y = spin(w * .3, d * .3, r); beam('steel', (u + x, v + y, z), (u + x, v + y, z + R.uniform(.9, 1.6)), .12)
    def fins(u, v, w, d, z0, z1, r=0, n=5, lights=3, body='glass', rib='conc', top=True):
        """竖条的楼：深玻璃夹竖向混凝土"""
        block(body, u, v, z0, z1, w, d, r)
        for at, L, a in faces(u, v, w, d, r):
            k = max(2, round(n * L / max(w, d)))
            for i in range(k + 1): panel(rib, at, a, -L / 2 + L * i / k, z0, z1 + .12, .30 if i in (0, k) else .17, .14, .2)
            lit(at, a, L, z0 + 1, z1 - .4, lights, .05)
        if top: roof(u, v, z1, w, d, r)
    def decks(u, v, w, d, z0, z1, r=0, step=.62, lights=4, top=True):
        """一层层横板的住宅楼"""
        block('glass', u, v, z0, z1, w * .92, d * .92, r); z = z0 + .1
        while z < z1: block('conc', u, v, z, z + step * .46, w, d, r); z += step
        for at, L, a in faces(u, v, w, d, r):
            panel('dark', at, a, L * .18, z0, z1 + .2, L * .16, .08, .3); lit(at, a, L, z0 + .5, z1 - .5, lights, .04)
        if top: roof(u, v, z1, w, d, r)
    def brut(u, v, w, d, z0, z1, r=0, lights=3):
        """上大下小的混凝土块"""
        h = z1 - z0; block('conc', u, v, z0, z0 + h * .55, w * .8, d * .8, r); block('dark', u, v, z0 + h * .5, z0 + h * .6, w * .7, d * .7, r); block('conc', u, v, z0 + h * .6, z1, w, d, r)
        for at, L, a in faces(u, v, w, d, r):
            for i in range(3): panel('glass', at, a, (i - 1) * L * .3, z0 + h * .68, z1 - .3, L * .17, .02, .1)
        for at, L, a in faces(u, v, w * .8, d * .8, r): panel('glass', at, a, 0, z0 + .4, z0 + h * .45, L * .55, .02, .1); lit(at, a, L * .6, z0 + .5, z0 + h * .4, lights, .05)
        roof(u, v, z1, w, d, r)
    def sign(m, at, a, s, z0, z1, w, o=.35):
        """挂出墙面的灯牌：后面有钢架和两根撑"""
        panel('steel', at, a, s, z0 - .1, z1 + .1, w + .2, o, .12); panel(m, at, a, s, z0, z1, w, o + .06, .06)
        for z in (z0 + .15, z1 - .15): x0, y0 = at(s, 0); x1, y1 = at(s, o); beam('steel', (x0, y0, z), (x1, y1, z), .1)

    # ---------- 移动平台 ----------
    rim = [(-18.5, -8), (-15.5, -11.5), (-4, -11.5), (-3, -12.4), (13, -12.4), (18, -9), (18.5, 8.5), (15, 12), (-15, 12), (-18.5, 9)]
    main = [(-17.4, -5.2), (-6, -5.2), (-5, -4.2), (3.4, -4.2), (4.6, -6.4), (13.5, -6.4), (17, -4), (17.2, 8.2), (14.4, 11), (-14.4, 11), (-17.4, 8.4)]
    slab('pale', rim, LOW - .55, LOW - .02); slab('wet', [(x * .985, y * .98) for x, y in rim], LOW - .1, LOW)
    slab('dark', [(x * .95, y * .93) for x, y in rim], .3, LOW - .5, 0); slab('steel', [(x * .88, y * .82) for x, y in rim], -4, .6)
    slab('dark', main, LOW - .1, UP - .3); slab('pale', [(x * 1.012, y * 1.02) for x, y in main], UP - .32, UP - .04); slab('wet', [(x * .99, y * .98) for x, y in main], UP - .1, UP)
    def side(p, q, ribs):
        """平台侧面：一根根撑着台沿的斜墩，墩子之间是舱体和灯"""
        p, q = Vector((*p, 0)), Vector((*q, 0)); d = q - p; L = d.length; d.normalize(); n = Vector((d.y, -d.x, 0)); a = math.degrees(math.atan2(d.y, d.x))
        for i in range(ribs):
            c = p + d * L * (i + .5) / ribs; o = c - n * .75; block('conc', o.x, o.y, -.3, LOW - .5, .75, 1.1, a, (1.15, 1.7), off=(0, -.15))
            if i < ribs - 1:
                e = c + d * L / ribs * .5 - n * .95; h = R.choice((.7, 1.0, 1.25)); block(R.choice(('tin', 'dark', 'conc')), e.x, e.y, .6, 1.1 + h, L / ribs * R.uniform(.42, .6), .9, a); g = e + n * .5
                if R.random() < .6: block('lamp', g.x, g.y, LOW - .92, LOW - .78, L / ribs * .3, .08, a)
    side((-15.5, -11.5), (-4, -11.5), 5); side((-3, -12.4), (13, -12.4), 7); side((18, -9), (18.5, 8.5), 7); side((-18.5, -8), (-15.5, -11.5), 2); side((13, -12.4), (18, -9), 2)
    def track(u, v, L=6.8, H=3.0, W=2.4, wheels=4):
        """一组履带：跑道形的外圈、轮子、连到平台的腿"""
        z = H / 2 - .35 - LIFT; r = H / 2; n = 9; ring = [(L / 2 - r + r * math.sin(math.pi * i / n), z - r * math.cos(math.pi * i / n)) for i in range(n + 1)]; ring += [(-x, y) for x, y in ring[::-1]]; N = len(ring)
        for s, m, w in ((1, 'steel', W), (.80, 'tin', W + .12), (.72, 'steel', W + .16)):
            pts = [(x * (1 - (1 - s) * r / (L / 2)), z + (y - z) * s) for x, y in ring]; B[m].add([(u + x, v - w / 2, y) for x, y in pts] + [(u + x, v + w / 2, y) for x, y in pts], [tuple(range(N)), tuple(range(N, 2 * N))[::-1]] + [(i, N + i, N + (i + 1) % N, (i + 1) % N) for i in range(N)])
        for i in range(wheels):
            x = u + (i - (wheels - 1) / 2) * (L - 2 * r) / (wheels - 1); c = [(x + r * .40 * math.cos(k * math.pi / 5), z + r * .40 * math.sin(k * math.pi / 5)) for k in range(10)]; B['conc'].add([(a, v - W / 2 - .2, b) for a, b in c] + [(a, v, b) for a, b in c], [tuple(range(10))] + [(k, 10 + k, 10 + (k + 1) % 10, (k + 1) % 10) for k in range(10)])
        block('dark', u, v + .5, z + r * .6, LOW - .7, L * .42, 1.3)
    for u, v in ((-11.2, -11.2), (1.2, -12.0), (9.4, -12.0), (-11, 11), (0, 11.2), (10, 11.2)): track(u, v)
    track(17.0, -5.2, 5.2, 3.0, 2.8, 3); track(17.2, 4.6, 5.2, 3.0, 2.8, 3)

    # ---------- 三个大形之一：高楼 ----------
    # 主楼：两片错开的厚板，左暗右亮，右边高出一头，顶上出挑
    u, v = -3.4, 4.2
    block('conc', u, v, UP, 6.4, 6.0, 4.6); block('dark', u, v, 6.3, 6.8, 5.0, 4.0)
    fins(u - 1.35, v + .3, 2.3, 3.0, 6.7, 10.6, n=3, lights=4, rib='dark', top=False); block('pale', u - 1.35, v + .3, 10.6, 10.95, 2.5, 3.2)
    fins(u + 1.0, v - .1, 2.5, 3.3, 6.7, 13.0, n=3, lights=2, body='conc', rib='pale', top=False)
    block('dark', u + 1.0, v - .1, 12.9, 13.2, 2.2, 3.0); block('pale', u + .9, v - .1, 13.15, 14.5, 3.3, 3.9)
    block('dark', u + 1.0, v - .1, 9.2, 9.65, 2.86, 3.66); block('dark', u + 1.0, v - .1, 11.2, 11.4, 2.86, 3.66)
    beam('steel', (u + 1.9, v + .8, 14.4), (u + 1.9, v + .8, 16.0), .26, t=.4)
    at, L, a = list(faces(u + .9, v - .1, 3.3, 3.9, 0))[0]; panel('red', at, a, 0, 13.35, 13.95, 2.5, .06)
    at, L, a = list(faces(u + 1.0, v - .1, 2.5, 3.3, 0))[0]; panel('cyan', at, a, -1.22, 7.0, 12.5, .42, .22, .12)
    # 第二高：斜切顶的玻璃片，背上一条混凝土脊
    block('blue', 2.9, 6.8, UP, 11.6, 2.5, 2.3, 6, (.84, .84), (1.15, 0)); block('pale', 4.05, 6.9, UP, 12.0, .55, 2.6, 6)
    # 往两边落下去的一根根
    fins(-9.2, 6.6, 2.5, 2.4, UP, 8.0, n=3, lights=2, body='conc', rib='pale', top=False); block('pale', -9.2, 6.6, 8.0, 8.3, 2.7, 2.6); block('conc', -8.9, 6.8, 8.2, 9.9, 1.5, 1.4)
    fins(9.0, 6.8, 2.3, 2.2, UP, 10.4, n=3, lights=2, rib='conc', top=False); block('pale', 9.0, 6.8, 10.4, 10.7, 2.5, 2.4); block('conc', 9.0, 6.8, 10.6, 12.6, 1.5, 1.5, 0, (.2, .2)); beam('steel', (9, 6.8, 12.4), (9, 6.8, 13.8), .2, t=.4)
    block('dark', .1, 9.6, UP, 10.6, 1.5, 1.6, 0, (1, 1), (0, .4)); block('conc', 6.3, 9.8, UP, 10.0, 1.4, 1.5, 0, (1, 1), (-.5, 0)); block('conc', -6.3, 8.6, UP, 10.8, 1.3, 1.4, 0, (1, 1), (.5, 0)); fins(13.4, 7.4, 1.9, 1.8, UP, 7.8, n=2, lights=1, body='blue')
    # 站在桥前面的两栋，桥从它们背后穿过去
    fins(-5.4, -3.3, 1.9, 1.6, UP, 8.7, n=2, lights=2, body='glass', rib='conc'); brut(8.4, -7.2, 2.4, 2.1, LOW, 7.2, 4); decks(13.6, -3.0, 2.3, 1.8, UP, 7.4, 3); fins(-11.4, -4.2, 2.2, 1.3, UP, 6.3, n=3, lights=1); fins(-1.6, -3.4, 1.5, 1.2, UP, 5.9, n=2, lights=1, rib='dark')
    decks(5.9, 3.4, 3.2, 2.1, UP, 8.2, 3); brut(2.1, 1.7, 2.2, 2.1, UP, 6.9, -5); brut(10.6, 2.6, 3.4, 2.4, UP, 6.7); decks(-12.6, 3.2, 2.6, 2.8, UP, 6.9, -4)

    # ---------- 之二：高架桥 ----------
    def curve(pts, n=10):
        p = [Vector(q) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
        for i in range(1, len(p) - 2):
            for k in range(n): t = k / n; a, b, c, d = p[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        return o + [p[-2]]
    def road(pts, w, th=.42, piers=8, floor=None, tip=False):
        P = curve(pts); N = len(P); S = []
        for i, c in enumerate(P): d = P[min(i + 1, N - 1)] - P[max(i - 1, 0)]; d.z = 0; d.normalize(); S.append(Vector((-d.y, d.x, 0)))
        def ribbon(m, a, b, z0, z1):
            vs = []; k = [1] * N
            if tip: k[0], k[1], k[2] = .55, .8, .95; k[-1], k[-2], k[-3] = .55, .8, .95
            for c, s, q in zip(P, S, k): vs += [c + s * a * q + Vector((0, 0, z0)), c + s * b * q + Vector((0, 0, z0)), c + s * b * q + Vector((0, 0, z1)), c + s * a * q + Vector((0, 0, z1))]
            fs = [(3, 2, 1, 0), (4 * N - 4, 4 * N - 3, 4 * N - 2, 4 * N - 1)]
            for i in range(N - 1):
                for j in range(4): x, y = 4 * i + j, 4 * i + (j + 1) % 4; fs.append((x, y, y + 4, x + 4))
            B[m].add(vs, fs)
        ribbon('pale', -w / 2, w / 2, -th, 0); ribbon('dark', -w * .3, w * .3, -th * 1.9, -th * .9); ribbon('road', -w * .42, w * .42, -.02, .04)
        for s in (-1, 1): ribbon('pale', s * w / 2 - .07, s * w / 2 + .07, -.1, .3)
        for i in range(piers, N - 3, piers):
            c, s = P[i], S[i]; g = floor if floor is not None else UP; block('conc', c.x, c.y, g - .1, c.z - th * 1.4, .62, .8, math.degrees(math.atan2(s.y, s.x)) - 90); beam('conc', c - s * w * .42 + Vector((0, 0, -th * 1.6)), c + s * w * .42 + Vector((0, 0, -th * 1.6)), .6, .45)
        return P, S
    P, S = road([(-21.6, -3.4, 7.3), (-15, -2.9, 7.2), (-8, -1.0, 7.0), (-1, -1.2, 6.8), (6, -2.6, 6.8), (11.4, -1.6, 7.0), (14.8, 1.6, 7.2), (16.9, 6.0, 7.3), (18.0, 10.6, 7.3)], 2.3, piers=7, tip=True)
    for i in range(4, len(P) - 2, 3): c = P[i] - S[i] * 1.14; block('lamp', c.x, c.y, c.z - .02, c.z + .12, .3, .1, math.degrees(math.atan2(S[i].y, S[i].x)) - 90)
    Q, _ = road([(5.4, -3.7, 6.62), (8.8, -4.6, 6.45), (11.9, -6.2, 6.1), (11.4, -9.2, 5.4), (8.2, -9.8, 4.7), (5.6, -8.4, 4.0), (3.0, -7.4, 3.3)], 1.4, .32, 9, LOW)

    # ---------- 之三：左端两座往里斜的巨柱，夹着伸出去的对接桥 ----------
    def pylon(v, z, top=-14.4):
        beam('conc', (-18.3, v, LOW - .6), (top, v, z), 1.5, 2.0, 1.4); beam('dark', (-18.55, v - .8, LOW), (top - .3, v - 1.02, z - .5), .12, .5)
        for m, a, b, z0, z1 in (('dark', 1.7, 1.25, z - .35, z + .05), ('conc', 2.3, 1.6, z + .05, z + .6), ('pale', 1.6, 1.2, z + .6, z + 1.0)): slab(m, [(top + .35 + a * x, v + b * y) for x, y in ((-1, -.7), (-.8, -1), (.8, -1), (1, -.7), (1, .7), (.8, 1), (-.8, 1), (-1, .7))], z0, z1, .4)
    pylon(-6.1, 9.8); pylon(.8, 11.4, -13.8); beam('conc', (-16.2, -6, 6.35), (-16.2, .6, 6.35), 1.0, .8)

    # ---------- 前沿：贫民窟、牌楼、带檐的旧楼 ----------
    def eaves(u, v, z, w, d, h, up=.45):
        """翘角屋顶"""
        rows, m = 5, 6; vs = []; fs = []; N = 4 * m
        for k in range(rows + 1):
            s = k / rows; a, b = w / 2 + (max(w / 2 - d / 2, .3) - w / 2) * s, d / 2 * (1 - s) + .05
            for q in range(N):
                e, t = q // m, q % m / m * 2 - 1; x, y = ((t * a, -b), (a, t * b), (-t * a, b), (-a, -t * b))[e]; vs.append((u + x, v + y, z + h * s ** 1.5 + up * (1 - s) ** 2 * abs(t) ** 3))
        for k in range(rows):
            for q in range(N): fs.append((k * N + q, k * N + (q + 1) % N, (k + 1) * N + (q + 1) % N, (k + 1) * N + q))
        fs.append(tuple(range(N))[::-1]); B['tile'].add(vs, fs); block('pale', u, v, z + h * .92, z + h + .16, max(w - d, .6) + .5, .22)
    u, v = -10.6, -8.3; block('conc', u, v, LOW, LOW + .9, 5.4, 3.2); fins(u, v, 4.4, 2.4, LOW + .9, LOW + 2.0, n=7, lights=3, rib='rust', top=False); eaves(u, v, LOW + 2.0, 6.2, 4.0, .8); fins(u, v, 3.0, 1.5, LOW + 2.4, LOW + 3.3, n=5, lights=2, rib='rust', top=False); eaves(u, v, LOW + 3.2, 4.6, 2.9, 1.1)
    gu, gv = -.6, -10.9
    for x in (-2.1, -.85, .85, 2.1): block('conc', gu + x, gv, LOW, LOW + (2.5 if abs(x) < 1 else 1.9), .38, .5)
    block('conc', gu, gv, LOW + 1.75, LOW + 2.15, 2.4, .4); block('conc', gu, gv, LOW + 1.35, LOW + 1.65, 4.9, .36); eaves(gu, gv, LOW + 2.4, 3.0, 1.5, .6, .3); eaves(gu - 1.75, gv, LOW + 1.8, 1.7, 1.2, .45, .25); eaves(gu + 1.75, gv, LOW + 1.8, 1.7, 1.2, .45, .25); block('red', gu, gv - .24, LOW + 1.78, LOW + 2.12, 1.1, .08)
    keep = [(-10.6, -8.3, 3.4, 2.4), (gu, gv, 2.9, 1.0), (gu, -8, 1.0, 5), (8.8, -9.8, 3.0, 1.1), (4.2, -7.8, 1.8, 1.3), (-16.8, -7.2, 1.2, 1.2), (12, -7.6, 1.0, 2.6), (8.4, -7.2, 1.3, 1.2)]
    def free(x, y, m): return all(abs(x - a) > c + m or abs(y - b) > d + m for a, b, c, d in keep)
    n = 0
    while n < 62:
        x, y = R.uniform(-15, 14.5), R.uniform(-11.6, -5.4)
        if not free(x, y, .1) or (-5 < x < 3.4 and y > -5) or (x > 4 and y > -7.2) or (x < -5 and y > -5.9): continue
        n += 1; w, d, h = R.uniform(1.1, 2.3), R.uniform(.9, 1.6), R.choice((.7, .9, 1.1, 1.5, 2.1)); r = R.uniform(-5, 5); block(R.choice(('dark', 'conc', 'rust', 'dark')), x, y, LOW, LOW + h, w, d, r); block(R.choice(('tin', 'rust', 'dark', 'steel', 'dark')), x, y, LOW + h - .06, LOW + h + .1, w * 1.18, d * 1.18, r, sl=(R.uniform(-.12, .12), R.uniform(.05, .25)))
        if R.random() < .3: block('lamp', x, y - d / 2 - .05, LOW + .25, LOW + .5, .3, .1, r)
    # 主台面的空当里塞矮楼
    tall = [(-3.4, 4.2, 3.4, 2.7), (3.1, 6.8, 1.9, 1.6), (-9.2, 6.6, 1.7, 1.6), (9, 6.8, 1.6, 1.5), (.1, 9.6, 1, 1), (6.3, 9.6, 1, 1), (-6.3, 8.6, 1, 1), (13.4, 7.4, 1.2, 1.2), (5.9, 3.4, 1.9, 1.3), (2.1, 1.7, 1.4, 1.3), (10.6, 2.6, 2, 1.5), (-12.6, 3.2, 1.6, 1.7), (-16.4, -6, 1.7, 1.3), (-16.4, .2, 1.7, 1.4), (13.2, 10.4, 1, 1), (-5.4, -3.3, 1.3, 1.1), (8.4, -7.2, 1.4, 1.3), (13.6, -3, 1.5, 1.2), (-11.4, -4.2, 1.4, 1), (-1.6, -3.4, 1, .9)]; n = tries = 0
    while n < 24 and tries < 3000:
        tries += 1; x, y = R.uniform(-16.4, 16.2), R.uniform(-5.6, 10.4); w, d = R.uniform(1.0, 2.1), R.uniform(1.0, 1.8)
        if any(abs(x - a) < c + w / 2 and abs(y - b) < e + d / 2 for a, b, c, e in tall) or min((Vector((x, y, 0)) - Vector((q.x, q.y, 0))).length for q in P + Q) < 1.1 + max(w, d) * .6 or (y < -3.4 and x < 4.8) or (y < -5 + w and x > 12): continue
        tall.append((x, y, w / 2 + .15, d / 2 + .15)); n += 1; h = R.choice((.8, 1.0, 1.3, 1.6)); R.choice((decks, fins, brut))(x, y, w, d, UP, UP + h, R.uniform(-6, 6), lights=1)

    # ---------- 点睛 ----------
    at, L, a = list(faces(5.9, 3.4, 3.2, 2.1, 3))[0]; sign('cyan', at, a, -1.2, 6.2, 8.2, .6)
    at, L, a = list(faces(8.4, -7.2, 2.4, 2.1, 4))[0]; sign('red', at, a, -.75, 4.6, 7.0, .7)
    # 右后角的吊机
    u, v = 13.2, 10.4
    beam('steel', (u, v, UP), (u, v, 11.6), .5, t=.7); beam('steel', (u - 2.4, v - 1.1, 10.2), (u + 4.7, v + 2.1, 10.5), .5, .42, .6); block('dark', u - 2.2, v - 1, 9.4, 10.3, 1.2, 1.1, 24); beam('steel', (u, v, 11.5), (u + 3.8, v + 1.7, 10.6), .16); beam('steel', (u, v, 11.5), (u - 2.2, v - 1, 10.3), .16)

    objs = [K.mesh('lm-' + k, b.v, b.f, M[k], None) for k, b in B.items() if b.v]
    return K.group('longmen', [K.group('longmen-城', objs, (0, 0, LIFT), (0, 0, TURN))])

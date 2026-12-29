"""格兰法洛：伊比利亚海边的岬角小镇。照官方图 references/near/iberia/Avg_bg_27_g18_lighthouse_square.png（广场、断头的灯塔石像、礼拜堂）和 Avg_bg_27_g16_lighthouse_street.png（坡上叠起来的白房、藤、钟楼、白圆塔）搭。
房子沿着绕广场的弧线一排排往坡上叠；光从北偏东来，从镇子这头只看得见背光的墙，所以靠屋顶、女儿墙的亮边和墙上的暗窗读出来。"""
from citykit import *
MAT = {
    'w1': ('#cdc8bd', .85, 0), 'w2': ('#dfd9d9', .85, 0), 'w3': ('#b9b4a8', .88, 0), 'w4': ('#d2c9b5', .85, 0), 'w5': ('#9fa19b', .9, 0), 'rim': ('#e2dece', .8, 0),
    'roof1': ('#c9c3b5', .9, 0), 'roof2': ('#aca698', .9, 0), 'roof3': ('#98958b', .9, 0), 'roof4': ('#bfb49d', .9, 0), 'foot': ('#6f7358', .95, 0), 'stain': ('#a09d8f', .92, 0), 'stain2': ('#8b8c78', .92, 0),
    'hole': ('#465050', .8, 0), 'door': ('#5d4636', .8, 0), 'teal': ('#6f938c', .7, 0), 'glow': ('#ffc98a', .7, 1.25), 'gold': ('#eec983', .8, .55),
    'slate': ('#4c5558', .7, 0), 'slate2': ('#3f484b', .7, 0), 'pane': ('#c9cec8', .5, .10), 'bell': ('#6b5a3a', .5, 0), 'tower': ('#d6d2c8', .85, 0), 'stone': ('#86837a', .95, 0),
    'idol': ('#2f3835', .55, 0), 'idol2': ('#3d4844', .6, 0), 'idolc': ('#93a097', .7, 0), 'rail': ('#b9923e', .5, .05),
    'pave': ('#575d5e', .34, 0), 'pave2': ('#6b7272', .40, 0), 'pave3': ('#4a5253', .22, 0), 'curb': ('#a5a398', .85, 0), 'lane': ('#5b5d58', .9, 0), 'step': ('#6e6d65', .9, 0), 'step2': ('#76746b', .9, 0), 'iron': ('#2c3233', .6, 0),
    'soil': ('#6b685f', .95, 0), 'grass': ('#706a5a', .95, 0), 'salt': ('#7c796f', .95, 0), 'reef': ('#565a56', .9, 0),
    'vine': ('#78864a', .9, 0), 'vine2': ('#546235', .95, 0), 'tree': ('#2f4030', 1, 0), 'tree2': ('#43573a', 1, 0), 'wood': ('#4a3c30', .9, 0)}

# ── 噪声、地势 ───────────────────────────────────
_h = random.Random(27); _T = [_h.random() for _ in range(4096)]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); q = lambda a, b: _T[(a * 73 + b * 179 + s * 911) & 4095]
    return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v
fb = lambda x, y, s=0: vn(x, y, s) * .6 + vn(x * 2.1, y * 2.1, s + 1) * .28 + vn(x * 4.3, y * 4.3, s + 2) * .12
sm = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, t)))
PX, PY, PR = .02, -.20, .205                                                   # 广场
BEND = .15                                                                     # 排房绕着广场弯多少
vv = lambda x, y: y + BEND * x * x
def rim(x, y):
    """离镇子边多远：1 是边"""
    a = math.atan2(y, x); return math.hypot(x / .95, y / .88) * (1.02 + .30 * (fb(math.cos(a) * 1.9 + 5, math.sin(a) * 1.9 + 5, 3) - .5))
def g(x, y):
    v = vv(x, y); z = .026 + .024 * sm((v + .62) / .25) + .265 * max(0, min(1, (v + .02) / .92)) ** 1.08 ; z = z * (1 - .55 * sm((abs(x) - .42) / .52)) + .012 * (fb(x * 4, y * 4, 9) - .5); r = rim(x, y); n = sm((y - .15) / .45); return z * (1 - (1 - n) * sm((r - .74) / .30)) - (.28 + (1 + 5 * z) * n) * max(0, r - .93) - 2.5 * max(0, r - .985 - .03 * n)
def street(P, n=6):
    o = []; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o + [P[-1]]
S20 = math.tan(math.radians(20))
LANES = [(street([(PX + .11, PY + .18), (.055 + .36 * S20, .16), (.055 + .62 * S20, .42), (.055 + .84 * S20, .64), (.055 + 1.02 * S20, .82)]), .027),   # 对着太阳的那条，光顺着它一直落到广场上
         (street([(-.10, -.03), (-.21, .13), (-.30, .30), (-.33, .48), (-.30, .66)]), .017),
         (street([(.21, -.15), (.40, -.09), (.60, -.03), (.80, .0), (.93, -.02)]), .017), (street([(-.18, -.20), (-.38, -.16), (-.60, -.17), (-.90, -.22)]), .017)]
CROSS = [(street([(-.90, .02), (-.60, .10), (-.30, .155), (0, .165), (.16, .16)]), .013), (street([(-.84, .34), (-.5, .42), (-.2, .455), (.1, .46), (.26, .45), (.55, .42), (.86, .33)]), .013)]
def near(p, P):
    b = 9
    for (x1, y1), (x2, y2) in zip(P, P[1:]): dx, dy = x2 - x1, y2 - y1; t = max(0, min(1, ((p[0] - x1) * dx + (p[1] - y1) * dy) / (dx * dx + dy * dy + 1e-12))); b = min(b, (p[0] - x1 - dx * t) ** 2 + (p[1] - y1 - dy * t) ** 2)
    return math.sqrt(b)

# ── 造型 ─────────────────────────────────────────
class At:
    """原点放在 (x,y)、转 a 的一套局部坐标：u 往右、v 往里，南墙在 v 负的一边"""
    def __init__(s, m, x, y, a=0): s.m, s.x, s.y, s.a, s.c, s.s = m, x, y, a, math.cos(a), math.sin(a)
    def p(s, u, v): return s.x + s.c * u - s.s * v, s.y + s.s * u + s.c * v
    def box(s, k, u, v, z0, w, d, h, t=1.0): x, y = s.p(u, v); s.m.box(k, x, y, z0, w, d, h, s.a, t)
    def face(s, k, pts, v, side='S'):
        """贴在墙上的一片：pts 是 (横, 高)。S 南墙，W 西墙，E 东墙"""
        q = [(*s.p(*((u, v) if side == 'S' else (v, -u) if side == 'W' else (v, u))), z) for u, z in pts]; s.m.add(k, q, [tuple(range(len(q)))])
    def rect(s, k, u, z, w, h, v, side='S'): s.face(k, [(u - w / 2, z), (u + w / 2, z), (u + w / 2, z + h), (u - w / 2, z + h)], v, side)
    def arch(s, k, u, z, w, h, v, side='S', sharp=0):
        """拱：sharp 0 是半圆，1 是尖拱"""
        R = w / 2; H = h - R * (1.5 if sharp else 1); pts = [(u - R, z), (u + R, z)]
        if sharp: pts += [(u + R * math.cos(t * .5), z + H + R * 1.5 * math.sin(t * math.pi / 2)) for t in (0, .33, .66)] ; pts = pts[:2] + [(u + R, z + H), (u + R * .82, z + H + R * .62), (u + R * .45, z + H + R * 1.15), (u, z + H + R * 1.5), (u - R * .45, z + H + R * 1.15), (u - R * .82, z + H + R * .62), (u - R, z + H)]
        else: pts += [(u + R * math.cos(math.pi * i / 6), z + H + R * math.sin(math.pi * i / 6)) for i in range(7)]
        s.face(k, pts, v, side)
    def gable(s, k, u, v, z, w, d, h):
        """人字顶，屋脊顺着 v"""
        P = [(*s.p(u + i * w / 2, v + j * d / 2), z) for j in (-1, 1) for i in (-1, 1)] + [(*s.p(u, v + j * d / 2), z + h) for j in (-1, 1)]; s.m.add(k, P, [(0, 4, 5, 2), (1, 3, 5, 4), (0, 1, 4), (3, 2, 5), (0, 2, 3, 1)])
    def spire(s, k, u, v, z, w, h): s.m.add(k, [(*s.p(u + i * w / 2, v + j * w / 2), z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(*s.p(u, v), z + h)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)])
def blob(m, k, r, x, y, z, s, h=1.0):
    """一团树冠：八边、三层，带高低"""
    n = 8; J = lambda: r.uniform(.80, 1.2); V = [(x + s * q * J() * math.cos(i * math.pi / 4 + j), y + s * q * J() * math.sin(i * math.pi / 4 + j), z + s * h * e * J()) for j, (q, e) in enumerate(((.62, .08), (1, .62), (.74, 1.25))) for i in range(n)] + [(x, y, z + s * h * 1.62), (x, y, z)]
    m.add(k, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in (0, 1) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)] + [((i + 1) % n, i, 3 * n + 1) for i in range(n)])
def tree(m, r, x, y, z, s):
    m.box('wood', x, y, z - .02, .010, .010, .02 + s * 1.1)
    for i in range(5): t = i * 1.257 + r.uniform(0, 1); q = s * (.55 if i else 0); blob(m, 'tree' if r.random() < .6 else 'tree2', r, x + q * math.cos(t), y + q * math.sin(t), z + s * r.uniform(.7, 1.15) + (s * .4 if not i else 0), s * r.uniform(.5, .68), .9)
def palm(m, r, x, y, z, H, s):
    """g18 礼拜堂左边那几棵高的：细干，顶上一圈垂下来的长叶"""
    m.box('wood', x, y, z - .02, .010, .010, H + .02)
    for i in range(9):
        a = i * .698 + r.uniform(-.15, .15); c, e = math.cos(a), math.sin(a); L = s * r.uniform(.85, 1.15); Q = [(t * L, H + z + .5 * L * (1.5 * t - 2.0 * t * t), q * s) for t, q in ((0, .07), (.45, .17), (.8, .13), (1.05, .02))]
        for (d0, z0, w0), (d1, z1, w1) in zip(Q, Q[1:]): m.add('tree2' if i % 3 == 0 else 'tree', [(x + c * d0 - e * w0, y + e * d0 + c * w0, z0), (x + c * d1 - e * w1, y + e * d1 + c * w1, z1), (x + c * d1 + e * w1, y + e * d1 - c * w1, z1), (x + c * d0 + e * w0, y + e * d0 - c * w0, z0), (x + c * d0, y + e * d0, z0 + w0 * .6), (x + c * d1, y + e * d1, z1 + w1 * .6)], [(0, 1, 5, 4), (4, 5, 2, 3)])
def vine(h, r, u, z, w, L, v):
    """墙头垂下来的一片藤：上面厚，下面参差"""
    n = max(3, int(w / .0075))
    for i in range(n):
        q = (i + .5) / n; c = u - w / 2 + q * w; l = L * (.35 + .65 * math.sin(math.pi * q) ** .7) * r.uniform(.45, 1.15); h.box('vine' if r.random() < .6 else 'vine2', c, v - .004, z - l, w / n * 1.25, .010, l + .004)
        if r.random() < .5: h.box('vine', c, v - .008, z - l * r.uniform(.3, .7), w / n * 1.1, .010, .012)
    for i in range(n // 2 + 1): x, y = h.p(u + r.uniform(-.5, .5) * w, v + .004); blob(h.m, 'vine2' if i % 3 else 'vine', r, x, y, z - .005, r.uniform(.006, .010), .7)

WALLS = ('w5', 'w3', 'w3', 'w1', 'w4', 'w1', 'w2', 'w2')
def tone(r, x, y, P, s): return P[max(0, min(len(P) - 1, int((fb(x * 2.6 + 4, y * 3.2 + 4, s) - .5) * 2.1 * len(P) + len(P) / 2 + r.uniform(-1.5, 1.5))))]      # 一片一片的深浅，邻居差不多，不是撒胡椒面
class Town:
    def __init__(s, m, r): s.m, s.r, s.R, s.H, s.n, s.fronts = m, r, [], [], 0, []
    def ok(s, x, y, w, d, a, pad=.004):
        if g(x + math.sin(a) * d / 2, y - math.cos(a) * d / 2) > g(x, y) + .012: return False                        # 北边背坡上不放
        c, e = math.cos(a), math.sin(a); C = [(x + c * i * w / 2 - e * j * d / 2, y + e * i * w / 2 + c * j * d / 2) for i in (-1, -.33, .33, 1) for j in (-1, 0, 1)]
        for p in C:
            if math.hypot(p[0] - PX, p[1] - PY) < PR + .022 or any(near(p, P) < t for P, t in LANES) or any(near(p, P) < t for P, t in CROSS): return False
            if any(abs((p[0] - X) * ca + (p[1] - Y) * sa) < W / 2 + pad and abs(-(p[0] - X) * sa + (p[1] - Y) * ca) < D / 2 + pad for X, Y, W, D, ca, sa in s.R): return False
        return True
    def take(s, x, y, w, d, a=0, T=0): s.R.append((x, y, w, d, math.cos(a), math.sin(a))); T and s.H.append((x, y, w, d, math.cos(a), math.sin(a), T))
    def shade(s, x, y):
        """北边的房子在这一点投下的影子有多高"""
        b = 0; sx, sy = .342, .940; N = [q for q in s.H if 0 < (q[0] - x) * sx + (q[1] - y) * sy < .42 and abs((q[0] - x) * sy - (q[1] - y) * sx) < .10]
        for X, Y, W, D, ca, sa, T in N:
            for i in range(2, 21):
                t = i * .02; px, py = x + sx * t - X, y + sy * t - Y
                if abs(px * ca + py * sa) < W / 2 and abs(-px * sa + py * ca) < D / 2: b = max(b, T - t * .404); break
        return b
    def body(s, h, k, u, v, z, w, d, H, zf, roof=None, t=.0095, par=None, plain=False):
        """一个平顶方块：墙脚暗边、女儿墙、比墙头低一截的屋面"""
        r = s.r; par = par if par is not None else r.choice((0, .005, .006, .006, .007, .011)); roof = roof or tone(r, h.x, h.y, ('roof3', 'roof2', 'roof1', 'roof4', 'roof1', 'roof1'), 81); h.box(k, u, v, -.3, w, d, z + H + .3); T = z + H; h.box(roof, u, v, T, w - 2 * t, d - 2 * t, .002)
        if not plain: h.box('foot', u, v, -.3, w + .004, d + .004, .3 + zf + .018)
        if par:
            q = 'rim' if r.random() < .5 else k
            for a, b, c, e in ((0, -(d - t) / 2, w, t), (0, (d - t) / 2, w, t), (-(w - t) / 2, 0, t, d - 2 * t), ((w - t) / 2, 0, t, d - 2 * t)): h.box(q, u + a, v + b, T, c, e, par)
        return T + par
    def front(s, h, u, v, T, zf, w, gl=False, side='S'):
        """南墙：一层层的窗、门、拱洞、水渍；v 是墙面。T 是墙头"""
        r = s.r; e = v - .0014; pw = r.choice((.30, .48, .62, .74)); n = max(1, round(w / .031)); g0 = w / n; j = 0; z = T - .043
        for i in range(r.randint(1, 4)): q = max(-.47, min(.47, r.randint(0, n) / n - .5)) * w; L = min(T - zf, r.uniform(.03, .10)); s.stain(h, q + u, T - .010, r.uniform(.006, .016), L, v - .0007, side)
        while z > zf + .008:
            low = z - .044 < zf
            for i in range(n):
                q = u - w / 2 + (i + .5) * g0 + r.uniform(-.003, .003); c = r.random()
                if low and c < .22: h.rect('door', q, zf - .004, .017, min(.036, T - zf - .02), e, side)
                elif low and c < .36 and g0 > .026: h.arch('hole', q, zf - .004, .028, min(.044, T - zf - .018), e, side)
                elif c < pw:
                    if r.random() < .22: h.rect('teal' if r.random() < .6 else 'rim', q, z - .003, .020, .025, e + .0005, side)
                    h.rect('hole', q, z, .0135, .019, e, side)
            z -= .046; j += 1
        if gl: q = u - w / 2 + (r.randrange(n) + .5) * g0; h.rect('glow', q, T - .043, .0145, .020, e - .0012, side)
    def stain(s, h, u, T, w, L, v, side='S'): h.face('stain' if s.r.random() < .65 else 'stain2', [(u - w / 2, T), (u - w * .35, T - L * .7), (u - w * .1, T - L), (u + w * .3, T - L * .8), (u + w / 2, T)], v, side)
    def stairs(s, h, u, v, z, w, H, flip=1):
        """贴着南墙的外楼梯"""
        n = max(4, round(H / .014)); q = w / n
        for i in range(n): h.box('rim' if i % 2 else 'w1', u + flip * (-w / 2 + (i + .5) * q), v - .008, z - .05, q + .001, .017, .05 + H * (i + 1) / n)
    def house(s, x, y, w, d, H, a, k=None, gl=False, kind=None):
        r = s.r; h = At(s.m, x, y, a); z = g(x, y); zf = g(*h.p(0, -d / 2)); k = k or tone(r, x, y, WALLS, 71); q = s.shade(x, y) - z + .004
        if q > H and r.random() < .8: H = min(q, H + .055, .185)
        s.take(x, y, w, d, a, z + H); s.n += 1; kind = kind if kind is not None else r.random(); zt = z + H
        if fb(x * 3.3 + 2, y * 9, 61) > .50 and w > .05: h.box('w3' if r.random() < .6 else 'curb', 0, -d / 2 - .007, zf - .1, w + .008, .016, .1 + .020)
        if w > .088 and kind < .42:                                                             # 高的一半、矮的一半，矮的那边是露台，有时有外楼梯
            f = r.choice((-1, 1)); t = r.uniform(.42, .60); w1 = w * t; w2 = w - w1; H2 = H - r.choice((.038, .046, .054)); T = s.body(h, k, f * (w - w1) / 2, 0, z, w1, d, H, zf); s.front(h, f * (w - w1) / 2, -d / 2, T, zf, w1, gl)
            k2 = k if r.random() < .6 else r.choice(WALLS); T2 = s.body(h, k2, -f * (w - w2) / 2, 0, z, w2, d * .94, H2, zf); s.front(h, -f * (w - w2) / 2, -d * .47, T2, zf, w2); h.rect('door' if r.random() < .6 else 'hole', 0, 0, .001, .001, 0)
        elif d > .078 and kind < .62:                                                           # 前低后高
            H2 = max(.045, H - r.choice((.040, .048))); d1 = d * .55; T = s.body(h, k, 0, d / 2 - d1 / 2, z, w, d1, H, zf); s.front(h, 0, d / 2 - d1, T, z + H2, w, gl); T2 = s.body(h, k if r.random() < .7 else r.choice(WALLS), r.uniform(-.06, .06) * w, -d / 2 + (d - d1) / 2, z, w * r.uniform(.8, .98), d - d1, H2, zf); s.front(h, 0, -d / 2, T2, zf, w * .8)
        else:
            T = s.body(h, k, 0, 0, z, w, d, H, zf); s.front(h, 0, -d / 2, T, zf, w, gl)
            q = r.random()
            if q < .42 and w > .06: c = r.uniform(.030, .042); u = r.choice((-1, 1)) * (w / 2 - c / 2 - .004); e = d / 2 - c * .45 - .004; hh = r.uniform(.028, .040); h.box(k, u, e, z + H, c, c * .9, hh); h.box('rim', u, e, z + H + hh, c + .006, c * .9 + .006, .006); h.rect('hole', u, z + H + .004, .013, hh * .66, e - c * .45 - .001)      # 楼梯间
            elif q < .56: h.box('w3', r.uniform(-.3, .3) * w, d * .25, z + H, .013, .013, .032)                                                                                       # 烟囱
            if r.random() < .20 and w > .075 and H > .10: s.stairs(h, r.uniform(-.1, .1) * w, -d / 2, zf, .062, min(.07, H * .55), r.choice((-1, 1)))
        s.fronts.append((h, -d / 2, z + H + .012, zf, w)); return h, z, zf

def ground(m, r):
    n = 150; S = 1.12; P = [[(-S + 2 * S * i / n, -S + 2 * S * j / n) for i in range(n + 1)] for j in range(n + 1)]; Z = [[max(-.3, g(*p)) for p in q] for q in P]
    for j in range(n):
        for i in range(n):
            q = [(*P[b][a], Z[b][a]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if max(p[2] for p in q) < -.28: continue
            x, y = q[0][:2]; R = rim(x, y); e = fb(x * 6, y * 9, 33); m.add('lane' if R < .80 + .2 * (e - .5) else 'salt' if e > .60 else 'grass' if e < .50 else 'soil', q, [(0, 1, 2, 3)])
def terraces(m, r, t):
    """边上没房子的坡：顺着等高线的几段矮石墙，墙后零星几块石头"""
    for _ in range(60):
        x, y = r.uniform(-.92, .92), r.uniform(-.75, .8)
        if not .78 < rim(x, y) < .93: continue
        L = r.uniform(.05, .12); a = -math.atan(2 * BEND * x) * 1.5; n = 3
        if not t.ok(x, y, L, .02, a, .004): continue
        for i in range(n): u = (i - 1) * L / n; X, Y = x + u * math.cos(a), y + u * math.sin(a); m.box('curb' if r.random() < .7 else 'stone', X, Y, g(X, Y) - .06, L / n * r.uniform(.86, 1.02), .012, .06 + r.uniform(.012, .022), a)
        t.take(x, y, L, .03, a)
def plaza(m, r):
    z = .052; N = 40; ring = [0, .045, .088, .124, .156, .182, PR]; m.prism('pave', poly(N, PR + .012, 0, PX, PY), -.1, z - .001)
    for j in range(1, len(ring) - 1):
        for i in range(N // 2):
            a0, a1 = [(i + q + .5 * (j % 2)) * 4 * math.pi / N for q in (0, 1)]; am = (a0 + a1) / 2; e = fb(ring[j] * 12 * math.cos(am) + 9, ring[j] * 12 * math.sin(am) + 9, 5); P = lambda R, t: (PX + R * math.cos(t), PY + R * math.sin(t), z)
            m.add('pave3' if e > .56 else 'pave2' if e < .44 else 'pave', [P(ring[j], a0), P(ring[j + 1] - .002, a0), P(ring[j + 1] - .002, am), P(ring[j + 1] - .002, a1), P(ring[j], a1), P(ring[j], am)], [(0, 1, 2, 3, 4, 5)])
    for i in range(N):                                                          # 路沿，南边断开；沿边一圈矮石桩
        a, b = i * 2 * math.pi / N, (i + 1) * 2 * math.pi / N; q = math.degrees((a + b) / 2) % 360
        if 238 < q < 302: continue
        P = lambda R, t: (PX + R * math.cos(t), PY + R * math.sin(t)); m.prism('curb', [P(PR, a), P(PR + .014, a), P(PR + .014, b), P(PR, b)], -.05, z + .007)
        if i % 2 == 0: x, y = P(PR - .012, a); m.box('iron', x, y, z, .0095, .0095, .020)
    for k in range(5): m.box('curb' if k % 2 else 'step', PX, PY - PR - .012 - .020 * k, -.1, .17 + .014 * k, .021, .1 + z - .006 * (k + 1))   # 往海边去的几级宽台阶
def quay(m, r):
    """广场往南到海边：一条宽石路，两边是矮墙花坛，尽头几级台阶和一截旧海堤"""
    c = lambda y: PX - .03 * (-.42 - y) / .3; y = -.525
    while y > -.80:                                                             # 石路：一排排大石板
        d = r.uniform(.022, .028); w = .150 + .10 * (-.52 - y); n = 5; k = r.uniform(-.3, .3)
        for i in range(n): u = (i + .5 - n / 2 + k * .3) * w / n; m.box(r.choice(('step', 'step', 'step2', 'lane')), c(y) + u, y, g(c(y), y) - .08, w / n - .0015, d - .0015, .08 + r.uniform(.004, .006))
        y -= d
    for s, y, L in ((-1, -.52, .085), (1, -.505, .055), (1, -.66, .095)):
        x = c(y) + s * (.105 + .10 * (-.5 - y)); z = g(x, y); m.box('w1' if L > .08 else 'w3', x, y, z - .08, .040, L, .08 + .020, -.06 * s)
        for i in range(int(L / .014)): blob(m, 'tree2' if i % 3 else 'vine2', r, x + r.uniform(-.004, .004), y - L / 2 + .010 + i * .0145, z + .015, r.uniform(.013, .017), .8)
    for i in range(9):                                                          # 海堤：断成几截
        a = math.radians(238 + 9.5 * i); x, y = .02 + .30 * math.cos(a) * 1.1, -.555 + .27 * math.sin(a)
        if abs(i - 3.6) > .8: m.box('curb' if i % 3 else 'stone', x, y, g(x, y) - .1, .046 * r.uniform(.8, 1), .018, .1 + r.uniform(.014, .024), a + math.pi / 2)
def idol(m, r):
    """断了头的灯塔石像"""
    z = .052; x, y = PX, PY; m.prism('idol2', poly(8, .100, math.pi / 8, x, y), z - .02, z + .012); 
    for i in range(16): a = i * math.pi / 8 + .1; R = .076 + .008 * (i % 2); blob(m, 'tree2' if i % 3 else 'vine2', r, x + R * math.cos(a), y + R * math.sin(a), z + .008, r.uniform(.013, .018), .85)
    for i in range(22): a = i * math.pi / 11; m.box('rail', x + .097 * math.cos(a), y + .097 * math.sin(a), z, .0070, .0070, .026); m.box('rail', x + .097 * math.cos(a + .14), y + .097 * math.sin(a + .14), z + .016, .005, .028, .005, a + .14)
    for i in range(4): a = math.pi / 4 + i * math.pi / 2; m.box('idol2', x + .108 * math.cos(a), y + .108 * math.sin(a), z, .018, .018, .034)
    m.box('idol2', x, y, z, .138, .138, .026); m.box('idol', x, y, z + .026, .124, .124, .014); m.box('idol', x, y, z + .040, .112, .112, .182, 0, .93)
    for e in (-1, 1): m.box('idol2', x + e * .040, y, z + .062, .014, .1115, .135, 0, .97)
    m.box('idol2', x, y - .053, z + .066, .058, .002, .125); m.box('idolc', x, y, z + .222, .120, .120, .009); m.box('idol2', x, y, z + .231, .134, .134, .010); m.box('idol', x, y, z + .241, .100, .100, .012)
    R = .0385; n = 16; Q = lambda rr, zz, ox=0, oy=0: [(x + ox + rr * math.cos(i * 2 * math.pi / n), y + oy + rr * math.sin(i * 2 * math.pi / n), zz if not callable(zz) else zz(i)) for i in range(n)]
    def drum(k, a, b, r0, r1, o0=(0, 0), o1=(0, 0)): m.add(k, Q(r0, a, *o0) + Q(r1, b, *o1), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))])
    b = z + .253; top = lambda i: .522 - .017 * math.cos((i + .5) * 2 * math.pi / n) + (0, .004, -.004, .004, .008, -.004, .010, .012, .004, -.018, -.022, -.004, .008, .004, -.010, -.006)[i]
    drum('idol2', b, b + .014, R + .008, R + .006); drum('idol', b + .014, .425, R, R * .97); drum('idol2', .425, .437, R * 1.10, R * 1.10); drum('idol', .437, top, R * .97, R * .94, (0, 0), (.004, .002)); drum('idol2', .352, .361, R * 1.09, R * 1.09); drum('idol2', .478, .486, R * 1.07, R * 1.07, (.002, 0), (.002, 0))
    m.add('idolc', [(x + .004 + R * .90 * math.cos(i * 2 * math.pi / n), y + .002 + R * .90 * math.sin(i * 2 * math.pi / n), top(i) + .0012) for i in range(n)] + [(x + .010, y + .004, .513)], [(i, (i + 1) % n, n) for i in range(n)])
CH = (.375, .300, -.16)
def chapel(m, r, t):
    """又高又窄的礼拜堂：人字顶、三个拱窗、屋脊上的小亭子，东边贴一座细高的钟楼"""
    h = At(m, *CH); z = g(CH[0], CH[1] - .12) + .012; w, d, H, G = .150, .250, .235, .115; t.take(CH[0] + .035, CH[1], .28, d + .05, CH[2]); t.take(CH[0] - .015, .125, .15, .060, CH[2]); f = -d / 2
    h.box('step', .03, f - .036, z - .2, .25, .075, .2); h.box('curb', .03, f - .030, z - .2, .22, .06, .206); h.box('foot', 0, 0, z - .2, w + .008, d + .008, .222); h.box('w2', 0, 0, z, w, d, H); T = z + H
    h.gable('w2', 0, f + .006, T, w, .012, G); h.gable('slate', 0, .006, T - .004, w + .022, d + .006, G + .002)
    for s in (-1, 1):                                                           # 山墙两条斜的压顶
        a, b = h.p(s * (w / 2 + .010), f + .001), h.p(0, f + .001); m.beam('rim', (*a, T - .010), (*b, T + G - .002), .016, .013); h.box('w1', s * (w / 2 - .007), f, z, .018, .012, H - .006); h.box('rim', s * (w / 2 - .005), f, T - .014, .026, .018, .010)
    e = f - .0016; h.arch('w1', 0, z, .052, .078, e); h.arch('door', 0, z, .036, .064, e - .0012)
    for u in (-.045, 0, .045): h.arch('hole', u, z + .108, .029, .098 + (.014 if not u else 0), e, 'S', 1); h.arch('pane', u, z + .113, .018, .086 + (.014 if not u else 0), e - .0012, 'S', 1)
    h.rect('rim', 0, z + .094, w * .86, .006, e - .001)
    for i in range(4): h.arch('hole', -(-d / 2 + .04 + i * .057), z + .075, .022, .11, -w / 2 - .0014, 'W', 1); h.arch('pane', -(-d / 2 + .04 + i * .057), z + .080, .013, .098, -w / 2 - .0026, 'W', 1)
    q = f + .080; zz = T + G * .62; h.box('w2', 0, q, zz, .046, .050, .066); h.arch('hole', 0, zz + .034, .018, .028, q - .0265); h.gable('w2', 0, q, zz + .066, .046, .050, .020); h.gable('rim', 0, q + .002, zz + .067, .058, .056, .026)          # 屋脊小亭
    u, v, b = w / 2 + .050, -.060, .086; B = .585; h.box('foot', u, v, z - .2, b + .010, b + .010, .222); h.box('w1', u, v, z, b, b, B - z); e = v - b / 2 - .0014      # 钟楼
    for zz in (.30, .435, B - .012): h.box('rim', u, v, zz, b + .012, b + .012, .009)
    for zz in (.335, .465): h.arch('hole', u, zz, .017, .052, e, 'S', 1)
    for i in (-1, 1):
        for j in (-1, 1): h.box('w2', u + i * (b / 2 - .012), v + j * (b / 2 - .012), B, .024, .024, .086)
    h.box('hole', u, v, B, b * .55, b * .55, .080); h.box('bell', u, v - .024, B + .026, .024, .014, .026)
    for s in 'SW':                                                              # 钟室的拱头
        for i in (-1, 1): h.face('w2', [(u * (s == 'S') - v * (s == 'W') + i * o, B + zz) for o, zz in ((.0195, .040), (.0195, .086), (0, .086), (0, .076), (.010, .068))][::-i], (v if s == 'S' else u) - b / 2 + .001, s)
    h.box('w2', u, v, B + .076, b, b, .014); h.box('rim', u, v, B + .090, b + .018, b + .018, .010); h.spire('slate', u, v, B + .100, b + .006, .850 - B - .100); h.box('slate2', u, v, .838, .0085, .0085, .034)
def whitetower(m, t):
    """西北坡上一截白圆柱塔"""
    x, y = -.45, .50; z = g(x, y); t.take(x, y, .085, .085); m.prism('foot', poly(14, .034, 0, x, y), z - .1, z + .016); m.prism('tower', poly(14, .0285, 0, x, y), z - .1, z + .335, .90); m.prism('rim', poly(14, .032, 0, x, y), z + .335, z + .345); m.prism('tower', poly(14, .0245, 0, x, y), z + .345, z + .395, .97); m.prism('rim', poly(14, .0265, 0, x, y), z + .395, z + .402)
def stump(m, r, t):
    """g18 右上那块圆顶的旧石墩"""
    x, y = .625, .130; z = g(x, y); t.take(x, y, .115, .095); P = [(-.054, -.038), (.030, -.046), (.056, -.018), (.050, .034), (-.020, .044), (-.056, .020)]; Q = lambda q, dx=0: [(x + dx + a * q, y + b * q) for a, b in P]
    m.prism('stone', Q(1), z - .1, z + .115, .93); m.prism('stone', Q(.93), z + .115, z + .150, .80); m.prism('stone', Q(.745, .004), z + .150, z + .165, .62); m.box('hole', x - .010, y - .044, z + .06, .018, .006, .026)
def lanes(m, r):
    for P, t in LANES + CROSS:
        L = [0]
        for a, b in zip(P, P[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        n = int(L[-1] / .017); c = 0; Q = []
        for i in range(n + 1):
            s = i * L[-1] / n
            while c < len(L) - 2 and L[c + 1] < s: c += 1
            q = (s - L[c]) / (L[c + 1] - L[c]); Q.append(tuple(P[c][j] + (P[c + 1][j] - P[c][j]) * q for j in (0, 1)))
        for i, (a, b) in enumerate(zip(Q, Q[1:])):
            if rim(*a) < .95 and math.hypot(a[0] - PX, a[1] - PY) > PR + .012: m.beam('lane' if i % 4 == 3 else r.choice(('step', 'step', 'step2')), (*a, g(*a) - .02), (*b, g(*b) - .02), t * 1.9, .0255)

def goldhouse(m, r, t):
    """g16 那面朝东、被早上的太阳照成金色的墙：大拱洞、木门、一扇青框小窗，墙头垂着藤"""
    x, y, a = -.335, -.075, .30; w, d, H = .150, .085, .125; h = At(m, x, y, a); z = g(x, y); zf = g(*h.p(0, -d / 2)); t.take(x, y, w, d, a); t.take(x + .040, y - .088, w + .03, .085, a); T = t.body(h, 'w1', 0, 0, z, w, d, H, zf, 'roof1', par=.008); e = -d / 2 - .0012
    h.face('gold', [(-.036, zf + .016), (w / 2 - .003, zf + .016), (w / 2 - .003, T - .003), (-w / 2 + .012, T - .003)], e); h.arch('hole', .032, zf, .044, .062, e - .0012); h.rect('teal', -.044, zf, .024, .052, e - .0012); h.rect('door', -.044, zf, .017, .046, e - .0024); h.rect('teal', -.008, T - .066, .022, .024, e - .0012); h.rect('hole', -.008, T - .063, .014, .017, e - .0024)
    vine(h, r, .018, T + .002, .090, .046, -d / 2 - .003); vine(h, r, -.058, T + .002, .026, .026, -d / 2 - .003); t.body(h, 'w2', -.040, .012, T - .006, .058, .052, .046, T - .006, 'roof1', par=.006, plain=True); h.rect('hole', -.040, T + .010, .0135, .019, .012 - .026 - .0014)
def rightbank(m, r, t):
    """g18 右边：广场外沿一道毛石挡墙，墙上铁栏杆，墙后有树，再往后是房子"""
    R0 = PR + .036; n = 20; A = [math.radians(-42 + 80 * i / n) for i in range(n + 1)]; P = lambda R, a: (PX + R * math.cos(a), PY + R * math.sin(a))
    for i in range(n):
        if abs(math.degrees(A[i]) - 12) < 9: continue                             # 往东去的巷口
        m.prism('w3', [P(R0, A[i]), P(R0 + .016, A[i]), P(R0 + .016, A[i + 1]), P(R0, A[i + 1])], -.05, .052 + .034); i % 2 or m.box('iron', *P(R0 + .008, A[i]), .086, .0085, .0085, .022)
    for a, R, s in ((-24, .275, .036), (-8, .272, .027), (30, .272, .032)): x, y = P(R, math.radians(a)); tree(m, r, x, y, .066, s); t.take(x, y, .05, .05)

def town(m, r):
    t = Town(m, r); chapel(m, r, t); whitetower(m, t); stump(m, r, t); goldhouse(m, r, t); rightbank(m, r, t); t.take(.232, .118, .03, .03); t.take(.205, .072, .03, .03)
    for x, y, n in ((-.560, .300, 4), (.520, .100, 3), (-.165, .600, 3), (.690, -.300, 3), (-.640, -.360, 3), (.560, .560, 4)):
        t.take(x, y, .095, .070, -.3 * x)
        for i in range(n): tree(m, r, x + (i - (n - 1) / 2) * .027, y + r.uniform(-.018, .018), g(x, y), r.uniform(.024, .034))
    HERO = [(-.325, -.290, .120, .085, .105, .30, 'w1', .5), (.385, -.215, .130, .090, .125, -.22, 'w2', .1), (.360, -.365, .105, .085, .085, -.30, 'w3', .5), (-.075, .085, .110, .080, .080, .06, 'w1', .1), (.035, .082, .085, .078, .070, 0, 'w2', .9)]      # 围着广场的几栋
    for x, y, w, d, H, a, k, q in HERO: t.house(x, y, w, d, H, a, k, kind=q)
    v = .87
    while v > -.84:
        x = -1.0 + r.uniform(0, .05); dv = r.uniform(.100, .110)
        while x < .98:
            c = r.random(); w = r.uniform(.105, .140) if c < .20 else r.uniform(.066, .094) if c < .64 else r.uniform(.044, .062); big = c < .20; X = x + w / 2; y = v - BEND * X * X; a = -math.atan(2 * BEND * X); e = rim(X, y)
            if e > .91 or r.random() < max(0, e - .84) * 2.2 or (v < -.24 and abs(X - PX) - w / 2 < (.215 if v > -.46 else .165) + .10 * (v < -.66)): x += .035; continue
            if r.random() < .07: a += r.choice((-.26, .26))
            low = .72 if v < -.42 else .85 if -.05 < v < .12 else 1.; d = r.uniform(.074, .092)
            if c < .64:
                if t.ok(X, y, w, d, a): t.house(X, y, w, d, (r.uniform(.130, .165) if big else r.uniform(.085, .130)) * low, a); x += w + r.choice((.003, .003, .006, .014))
                else: x += .010
            else:                                                               # 小的：前后两间
                for o, dd in ((.026, r.uniform(.040, .048)), (-.027, r.uniform(.040, .048))):
                    q = (X - math.sin(a) * o, y + math.cos(a) * o)
                    if r.random() < .86 and t.ok(*q, w, dd, a, .002): t.house(*q, w, dd, (r.uniform(.078, .125) if o > 0 else r.uniform(.055, .090)) * low, a, kind=.9)
                x += w + r.choice((.003, .005, .012))
        v -= dv
    for _ in range(5200):                                                       # 空出来的角落补小房子
        x, y = r.uniform(-.92, .92), r.uniform(-.82, .86); e = rim(x, y)
        if e > .98 or g(x, y - .04) < -.012 or r.random() < min(.985, max(0, e - .82) * 6) or (y < -.24 and abs(x - PX) < .245 + .05 * (y > -.46)): continue
        w, d = r.uniform(.036, .080), r.uniform(.036, .064); a = -math.atan(2 * BEND * x)
        if t.ok(x, y, w, d, a, .003): t.house(x, y, w, d, r.uniform(.055, .115), a, kind=.9)
    return t
def green(m, r, t):
    n = 0; F = [f for f in t.fronts if f[4] > .06 and f[2] - f[3] > .08]; r.shuffle(F)
    for h, v, T, zf, w in F[:9]: q = w * r.uniform(.45, .95); vine(h, r, r.uniform(-.1, .1) * w, T, q, min(T - zf, r.uniform(.030, .085)), v)
    for x, y, H, q in ((.232, .118, .105, .040), (.205, .072, .080, .034)): palm(m, r, x, y, g(x, y), H, q)
    k = 0
    for _ in range(900):
        x, y = r.uniform(-.9, .9), r.uniform(-.8, .85)
        if k < 6 and rim(x, y) < .95 and not (abs(x - PX) < .20 and y < -.40) and t.ok(x, y, .034, .034, 0, .002): tree(m, r, x, y, g(x, y), r.uniform(.022, .032)); t.take(x, y, .10, .10); k += 1
def build(m):
    r = random.Random(40); ground(m, r); lanes(m, r); plaza(m, r); quay(m, r); idol(m, r); t = town(m, r); green(m, r, t); terraces(m, r, t)
    F = [f for f in t.fronts if f[4] > .05 and f[2] - f[3] > .07]; r.shuffle(F)
    for h, v, T, zf, w in F[:8]: h.rect('glow', r.choice((-.25, .25)) * w, T - .043, .0145, .020, v - .003)
    build.n = t.n
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print('面数', sum(len(f) for v, f in m.d.values()), '房子', build.n, '用时', round(time.time() - t, 2))

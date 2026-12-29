"""锈渣子镇：荒野上的矿镇。官方只有街景 Avg_bg_46_g3_rmbttown，照它的东西摆成俯瞰：主街从西南的钢梁门往东北斜穿，街北是一排多层铁架棚屋（外挂走廊、楼梯、雨棚、招牌），后面立着黑烟囱、灰白混凝土楼、桁架塔、黄臂吊机；街南矮，好把街让出来；东南是载具厂和卡车；外圈是半埋的土丘屯堡。
全镇的房子都对着主街，朝向一致（整体转 30 度）。局部坐标 u 沿主街往东北，v 垂直主街往西北。"""
from citykit import *
MAT = {
    # 铁架、板墙
    'iron': ('#3a3d44', .65, 0), 'iron2': ('#4b4e53', .65, 0), 'void': ('#17171a', 1, 0), 'deck': ('#66574a', .8, 0), 'decktop': ('#87755f', .8, 0),
    'w1': ('#b08560', .85, 0), 'w2': ('#9a5c42', .85, 0), 'w3': ('#776a5c', .85, 0), 'w4': ('#c65f33', .8, 0), 'w5': ('#8c8880', .85, 0), 'w6': ('#5b6f86', .85, 0), 'w7': ('#c0a07a', .85, 0),
    # 屋顶
    't1': ('#917e69', .65, 0), 't2': ('#a19078', .65, 0), 't3': ('#857059', .7, 0), 't4': ('#8f4d2e', .75, 0), 't5': ('#767c80', .65, 0), 't6': ('#58514b', .8, 0), 't7': ('#405a6c', .8, 0), 't8': ('#6d3f2e', .8, 0),
    # 混凝土
    'conc': ('#b5ac9c', .85, 0), 'conc2': ('#9b9285', .85, 0), 'conc3': ('#857e74', .85, 0), 'conctop': ('#9f9687', .85, 0),
    # 街
    'street': ('#9a826d', .9, 0), 'street2': ('#8a725b', .9, 0), 'dirt': ('#7e5b46', .95, 0), 'plank': ('#665847', .85, 0), 'sheet': ('#a69a87', .7, 0),
    # 零件
    'black': ('#26272b', .6, 0), 'pipe': ('#6e4636', .6, 0), 'pipe2': ('#7b7d7e', .6, 0), 'pale': ('#a59d90', .6, 0), 'rust': ('#924628', .7, 0), 'rusty': ('#8a4e33', .7, 0), 'tank': ('#858a8b', .55, 0), 'tank2': ('#76695a', .6, 0),
    'yellow': ('#ab8c3a', .6, 0), 'sign': ('#d6b04a', .6, .28), 'ink': ('#1c1c20', .8, 0), 'orange': ('#bb5224', .65, 0), 'blue': ('#3f5f86', .7, 0), 'mound': ('#866550', .95, 0), 'mound2': ('#72503d', .95, 0), 'bush': ('#5b6a35', .95, 0),
    'girder': ('#5d4a42', .65, 0), 'girder2': ('#74432f', .7, 0),
    'win': ('#d8b35a', .7, .30), 'glow': ('#ffc65a', .7, 1.5)}
TAU = 2 * math.pi; G = math.radians(30)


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
ROOF = ['t1'] * 5 + ['t2'] * 4 + ['t3'] * 6 + ['t4'] * 3 + ['t5'] * 4 + ['t6'] * 3 + ['t8'] * 3; RECT, LOT = [], []          # RECT：已经占掉的地 (u0, u1, v0, v1)；LOT：镇子的外沿


# ---------- 房子 ----------
def sheets(m, r, x0, x1, yf, zf, yb, zb, main=None):
    """一片屋顶：几张颜色不同、前沿不齐的瓦楞铁皮拼起来，再压一两块补丁"""
    x = x0; main = main or r.choice(ROOF)
    while x < x1 - .004:
        w = min(r.uniform(.035, .085), x1 - x); w = x1 - x if x1 - x - w < .03 else w; k = main if r.random() < .55 else r.choice(ROOF); e = r.choice((0, 0, .006, .010)); o = r.uniform(0, .014); corr(m, k, x, x + w - .003, yf - o, zf - o * (zb - zf) / (yb - yf) + e, yb, zb + e); x += w
    for _ in range(round((x1 - x0) / .05)):          # 顺坡淌下来的锈水和补上去的短铁皮
        a = r.uniform(x0 + .008, x1 - .03); f = r.uniform(0, .5); g = min(1, f + r.uniform(.25, .6)); q = lambda t: (yf + (yb - yf) * t, zf + (zb - zf) * t + .0095); e = r.choice((.010, .014, .026)); m.add(r.choice(('t8', 't3', 't6', 't4', 't2')), [(a, *q(f)), (a + e, *q(f)), (a + e, *q(g)), (a, *q(g))], [(0, 1, 2, 3)])
    if x1 - x0 > .1 and r.random() < .5: a = r.uniform(x0 + .02, x1 - .07); f = r.uniform(.25, .6); y, z = yf + (yb - yf) * f, zf + (zb - zf) * f; g = min(1, f + .3); m.add(r.choice(('t7', 't4', 't2', 't6')), [(a, y, z + .017), (a + .045, y, z + .017), (a + .045, yf + (yb - yf) * g, zf + (zb - zf) * g + .017), (a, yf + (yb - yf) * g, zf + (zb - zf) * g + .017)], [(0, 1, 2, 3)])
def facade(m, r, w, h, fl, wk, lit=0, bay=.056):
    """一面墙，朝 -y：露在外面的铁立柱隔成几格，格里是板、暗窗、卷帘、敞口"""
    n = max(1, round(w / bay)); p = w / n
    for i in range(n):
        a, b = -w / 2 + p * i + .008, -w / 2 + p * (i + 1) - .008; c = (a + b) / 2; t = r.random(); hz = h - .016
        if fl == 0:
            if t < .30: bx(m, 'void', a, b, -.003, 0, 0, hz * .92)
            elif t < .55: [bx(m, 'w5' if q % 2 else 'w3', a, b, -.005 - .004 * (q % 2), 0, hz * q / 5, hz * (q + 1) / 5) for q in range(5)]
            elif t < .80: bx(m, r.choice((wk, 'w7')), a, b, -.004, 0, 0, hz); bx(m, 'void', c - .010, c + .010, -.007, 0, 0, hz * .66)
            else: bx(m, r.choice(('w1', 'w4', 'w7')), a, b, -.006, 0, 0, hz)
        else:
            if t < .42: bx(m, r.choice(('w1', 'w2', 'w7', wk)), a, b, -.004, 0, 0, hz); z = hz * .42; bx(m, 'void', c - .011, c + .011, -.007, 0, z, z + hz * .36); bx(m, 'decktop', c - .014, c + .014, -.012, 0, z - .007, z)
            elif t < .50: bx(m, 'void', a, b, -.003, 0, 0, hz)
            elif t < .74: [bx(m, 'w3' if q % 2 else r.choice((wk, 'w1')), a + (b - a) * q / 4, a + (b - a) * (q + 1) / 4, -.004 - .004 * (q % 2), 0, 0, hz) for q in range(4)]
            else: bx(m, r.choice(('w1', 'w2', 'w5', 'w4', 'w7')), a, b, -.006, 0, 0, hz * .5); bx(m, r.choice(('w3', 'w6', 'w7', wk)), a, b, -.004, 0, hz * .5, hz)
        if lit and r.random() < lit: bx(m, 'glow', c - .010, c + .010, -.010, 0, hz * .42, hz * .42 + .016)
    for i in range(n + 1): x = -w / 2 + p * i; x = min(max(x, -w / 2 + .006), w / 2 - .006); bx(m, 'iron', x - .006, x + .006, -.013, .002, 0, h)
    bx(m, 'iron', -w / 2, w / 2, -.015, .002, h - .016, h)
def tank(m, x, y, z, r=.036, h=.06, leg=.035, k='tank'):
    """架在腿上的水罐：筒身两道箍，尖锥顶"""
    if leg > .01: [m.box('iron', x + i * r * .7, y + j * r * .7, z, .010, .010, leg) for i in (-1, 1) for j in (-1, 1)]; m.box('iron2', x, y, z + leg - .008, r * 2, r * 2, .010)
    z += leg; lathe(m, k, x, y, [(r, z), (r, z + h * .3), (r + .004, z + h * .3), (r + .004, z + h * .38), (r, z + h * .38), (r, z + h * .8), (r + .004, z + h * .8), (r + .004, z + h * .9), (r + .008, z + h * .9), (r + .006, z + h), (.006, z + h + r * .55)], 14)
def clutter(m, r, x0, x1, y0, y1, z, n=3):
    """平顶和露台上的东西：风机箱、短烟管、木箱、篷布"""
    for _ in range(n):
        x, y = r.uniform(x0 + .015, x1 - .015), r.uniform(y0 + .015, y1 - .015); t = r.random()
        if t < .35: m.box(r.choice(('t5', 't2', 'w5')), x, y, z, r.uniform(.025, .042), r.uniform(.022, .034), r.uniform(.016, .030))
        elif t < .6: h = r.uniform(.04, .075); m.box('black', x, y, z, .012, .012, h); m.box('iron2', x, y, z + h, .020, .020, .007)
        elif t < .8: m.box(r.choice(('orange', 'w1', 'w7')), x, y, z, .022, .022, .020)
        else: m.box(r.choice(('t7', 't4')), x, y, z, .05, .032, .008)
def stairs(m, x0, z0, x1, z1, y, w=.026, k='iron2'):
    """贴着墙面斜上去的铁楼梯"""
    n = max(3, round(abs(z1 - z0) / .013))
    for s in (0, w): bar(m, k, (x0, y - s, z0), (x1, y - s, z1), .008, .012)
    for i in range(n): f = (i + .5) / n; m.box('decktop', x0 + (x1 - x0) * f, y - w / 2, z0 + (z1 - z0) * f, abs(x1 - x0) / n * .8, w, .005)
    bar(m, k, (x0, y - w, z0 + .026), (x1, y - w, z1 + .026), .008)
def shack(m, r, x, y, w, d, hs, roof=None, gal=(), awn=(), st=None, cage=False, lit=0, left=True, tk=0, step=.62, main=None):
    """一栋铁架棚屋：正面在 y、朝 -y，往后深 d；hs 是每层高。上面的层往后缩、左右错开，空出来的露台晒亮。gal 哪几层外挂走廊，awn 哪几层挑雨棚，st 是楼梯 (左右, 层)"""
    z = 0; W, D, ox, oy = w, d, 0, 0; RECT.append((x - w / 2 - .012, x + w / 2 + .012, y - .045, y + d + .012)); wk = r.choice(('w1', 'w2', 'w3', 'w1', 'w5')); N = len(hs)
    for i, h in enumerate(hs):
        if i and r.random() < step: c = r.uniform(.70, .92); nx = W * (1 - c) / 2 * r.choice((-1, 1)); b = r.uniform(0, .26) * D if i > 1 or N < 3 else 0; W, ox, D, oy = W * c, ox + nx, D - b, oy + b
        X, Y = x + ox, y + oy; bx(m, wk, X - W / 2 + .004, X + W / 2 - .004, Y, Y + D, -.3 if i == 0 else z, z + h); f = F(m, X, Y, 0, z); facade(f, r, W, h, i, wk, lit if i else 0)
        if left: facade(F(m, X - W / 2 + .004, Y + D / 2, -math.pi / 2, z), r, D, h, i, wk)
        if i in gal:
            o = .036; bx(m, 'deck', X - W / 2 - .006, X + W / 2 + .006, Y - o, Y, z - .010, z); bx(m, 'decktop', X - W / 2 - .006, X + W / 2 + .006, Y - o, Y - .014, z, z + .003); rail(m, 'iron2', (X - W / 2, Y - o + .004, z), (X + W / 2, Y - o + .004, z)); [bar(m, 'iron', (X + s * W / 2.1, Y - .004, z - .042), (X + s * W / 2.1, Y - o + .006, z - .008), .009) for s in (-1, 0, 1)]
        if i in awn: a = r.uniform(-.12, .12) * W; o = r.uniform(.038, .055); q = W * r.uniform(.30, .44); corr(m, r.choice(('t1', 't2', 't4', 't5', 't3', 'blue')), X + a - q, X + a + q, Y - o, z + h - .034, Y - .010, z + h - .010, t=.006); [bar(m, 'iron', (X + a + s * q * .9, Y - .008, z + h - .045), (X + a + s * q * .9, Y - o + .008, z + h - .036), .008) for s in (-1, 1)]
        z += h; bx(m, 'deck', X - W / 2 - .008, X + W / 2 + .008, Y - .010, Y + D + .006, z - .010, z); bx(m, 'decktop', X - W / 2 - .004, X + W / 2 + .004, Y - .006, Y + D + .002, z, z + .003)
        if i < N - 1: clutter(m, r, X - W / 2, X + W / 2, Y, Y + D, z, 2); rail(m, 'iron2', (X - W / 2, Y - .004, z), (X + W / 2, Y - .004, z))
    if cage: q = y - .036; bar(m, 'iron', (x - w / 2 - .006, q, 0), (x - w / 2 - .006, q, z - .02), .011); bar(m, 'iron', (x + w / 2 + .006, q, 0), (x + w / 2 + .006, q, z - .02), .011)
    if st: s, i = st; zz = sum(hs[:i]); a = w * .40; stairs(m, x - s * a, zz, x + s * a * .1, zz + hs[i], y - .040)
    X, Y = x + ox, y + oy; roof = roof or r.choice(('shed', 'shed', 'back', 'gable', 'flat')); o = .016; q = r.uniform(.024, .042)
    if roof == 'shed': bx(m, wk, X - W / 2 + .006, X + W / 2 - .006, Y + D * .55, Y + D, z, z + q * .7); sheets(m, r, X - W / 2 - o, X + W / 2 + o, Y - .022, z + .010, Y + D + .010, z + q + .012, main)
    elif roof == 'back': bx(m, 'w3', X - W / 2 + .006, X + W / 2 - .006, Y, Y + D * .4, z, z + q * .7); sheets(m, r, X - W / 2 - o, X + W / 2 + o, Y - .016, z + q + .012, Y + D + .014, z + .010, main)
    elif roof == 'gable': c = Y + D / 2; slab(F(m, X, c, math.pi / 2), wk, [(-D / 2, z), (D / 2, z), (0, z + q)], -W / 2 + .004, W / 2 - .004); sheets(m, r, X - W / 2 - o, X + W / 2 + o, Y - .018, z + .008, c, z + q + .012, main); sheets(m, r, X - W / 2 - o, X + W / 2 + o, c, z + q + .012, Y + D + .018, z + .008, main); bx(m, 'iron2', X - W / 2 - o, X + W / 2 + o, c - .006, c + .006, z + q + .010, z + q + .022)
    else: k = r.choice(('t1', 't2', 't3', 't5')); bx(m, k, X - W / 2 - .006, X + W / 2 + .006, Y - .008, Y + D + .006, z, z + .008); [bx(m, 'w3', *e, z, z + .020) for e in ((X - W / 2 - .006, X + W / 2 + .006, Y - .008, Y + .002), (X - W / 2 - .006, X - W / 2 + .004, Y, Y + D), (X + W / 2 - .004, X + W / 2 + .006, Y, Y + D))]; clutter(m, r, X - W / 2, X + W / 2, Y, Y + D, z + .008, 4)
    if tk: tank(m, X + W * .22 * tk, Y + D * .62, z + (.02 if roof != 'flat' else .008), .034, .056, .034, r.choice(('tank', 'tank2')))
    return X, Y, W, D, z
def tower(m, r, x, y, w, d, h, step=.0, lit=.3):
    """灰白混凝土高楼：竖肋、横带，一排排小窗，几段连着亮"""
    def seg(x, y, w, d, z0, z1):
        bx(m, 'conc', x - w / 2, x + w / 2, y, y + d, z0, z1); fl = .040; n = int((z1 - max(z0, 0)) / fl)
        for f, W in ((F(m, x, y, 0, 0), w), (F(m, x - w / 2, y + d / 2, -math.pi / 2, 0), d)):
            c = max(2, round(W / .062)); p = W / c
            for j in range(n):
                z = z1 - (j + 1) * fl + .006
                if z < .08: continue
                for i in range(c):
                    a, b = -W / 2 + p * i + .013, -W / 2 + p * (i + 1) - .013; t = r.random()
                    if t < .14: continue
                    if t < .22: bx(f, 'conc3', a, b, -.004, 0, z - .006, z + .024); continue
                    bx(f, 'win' if r.random() < lit else 'void', a, b, -.002, 0, z, z + .016); bx(f, 'conctop', a - .003, b + .003, -.007, 0, z - .006, z)
            for i in range(c + 1): u = -W / 2 + p * i; bx(f, 'conc2' if i % 2 else 'conctop', u - .008, u + .008, -.022, 0, max(z0, -.1), z1 + .006)
        bx(m, 'conctop', x - w / 2 - .008, x + w / 2 + .008, y - .014, y + d + .006, z1, z1 + .012); bx(m, 'conc2', x - w / 2 + .006, x + w / 2 - .006, y + .002, y + d - .008, z1 + .012, z1 + .013); [bx(m, 'conctop', *e, z1 + .010, z1 + .026) for e in ((x - w / 2 - .008, x + w / 2 + .008, y - .014, y - .004), (x + w / 2 - .002, x + w / 2 + .008, y, y + d), (x - w / 2 - .008, x - w / 2 + .002, y, y + d))]
    if step: seg(x, y, w, d, -.3, h * .68); seg(x + w * step, y + d * .2, w * .62, d * .74, h * .68, h); z = h; X, W, Y, D = x + w * step, w * .62, y + d * .2, d * .74; clutter(m, r, x - w / 2, x + w * step - w * .31, y, y + d, h * .68 + .013, 3)
    else: seg(x, y, w, d, -.3, h); z = h; X, W, Y, D = x, w, y, d
    clutter(m, r, X - W / 2, X + W / 2, Y, Y + D, z + .013, 5); return X, Y, W, D, z


# ---------- 标志物 ----------
def chimney(m, x, y):
    """黑烟囱：全镇最高。三圈带栏杆的平台，中间一圈放射的尖刺，旁边贴一根细管"""
    m.box('conc3', x, y, -.3, .15, .13, .37); m.box('conctop', x, y, .07, .155, .135, .008); lathe(m, 'black', x, y, [(.050, .07), (.046, .14), (.037, .17), (.036, .60), (.030, .625), (.029, .885), (.036, .885), (.036, .905), (.022, .905), (.022, .89)], 18)
    for z in (.20, .26, .43, .56, .72, .80): lathe(m, 'iron2', x, y, [(.040 if z < .6 else .033, z), (.040 if z < .6 else .033, z + .010)], 18)
    for z, R in ((.33, .072), (.48, .070), (.655, .064)):
        lathe(m, 'iron', x, y, [(.036, z - .034), (R - .008, z - .006), (R, z - .006), (R, z + .008)], 18); lathe(m, 'decktop', x, y, [(R - .004, z + .008), (R - .004, z + .011)], 18); q = 12; P = [(x + R * math.cos(a), y + R * math.sin(a), z + .032) for a in [i * TAU / q for i in range(q)]]
        for i in range(q): bar(m, 'iron2', P[i], P[(i + 1) % q], .009); bar(m, 'iron2', (P[i][0], P[i][1], z), P[i], .008)
    for i in range(14): a = i * TAU / 14 + .1; c, s = math.cos(a), math.sin(a); bar(m, 'iron2', (x + .034 * c, y + .034 * s, .575), (x + .082 * c, y + .082 * s, .592), .011)
    tube(m, 'pipe2', [(x - .052, y - .030, .07), (x - .052, y - .030, .75), (x - .020, y - .014, .79)], .010, 7); tube(m, 'pipe', [(x + .02, y - .05, .05), (x + .02, y - .052, .30), (x + .02, y - .02, .33)], .011, 7)
RAB = [(-.30, .22), (-.24, .07), (-.10, 0), (.10, 0), (.24, .07), (.30, .22), (.27, .38), (.16, .48), (-.16, .48), (-.27, .38)]
def rabbit(m, x, y, z, s):
    """兔子头招牌：黄边、深色里子、两只长耳朵，朝 -y"""
    T = lambda P: [(x + a * s, z + b * s) for a, b in P]; ear = lambda c, w, z0, z1, t: [(c - w, z0), (c + w, z0), (c + w + t, (z0 + z1) / 2), (c + w * .7 + t, z1 - .05), (c + t, z1), (c - w * .7 + t, z1 - .05), (c - w + t * .3, (z0 + z1) / 2)]
    slab(m, 'sign', T(RAB), y, y + .014); slab(m, 'ink', T([(a * .72, .24 + (b - .24) * .66) for a, b in RAB]), y - .005, y); slab(m, 'sign', T([(-.13, .06), (.13, .06), (.16, .20), (-.16, .20)]), y - .009, y - .005)
    for c in (-1, 1): slab(m, 'sign', T(ear(c * .155, .115, .40, 1.0, c * .05)), y, y + .014); slab(m, 'ink', T(ear(c * .16, .052, .50, .92, c * .045)), y - .005, y); slab(m, 'sign', T([(c * .13 - .035, .25), (c * .13 + .035, .25), (c * .13 + .035, .33), (c * .13 - .035, .33)]), y - .009, y - .005)
def board(m, x, y, z, w, h, k='sign', n=5, rows=1, ik='ink'):
    """色块招牌：不写字，只有几个短块"""
    bx(m, 'iron', x - w / 2 - .005, x + w / 2 + .005, y, y + .012, z - .005, z + h + .005); bx(m, k, x - w / 2, x + w / 2, y - .005, y, z, z + h)
    for j in range(rows):
        for i in range(n): a = x - w / 2 + w * (i + .22) / n; bx(m, ik, a, a + w / n * .56, y - .009, y - .005, z + h * (j + .22) / rows, z + h * (j + .78) / rows)
def crane(m, x, y, z0, h, a, L):
    """吊机：铁墩、橙黄转台、黄桁架臂、后面吊黄配重"""
    truss(m, 'iron2', (x, y, z0), (x, y, z0 + h), .075, .060, .011, 5); f = F(m, x, y, a, z0 + h); f.box('decktop', 0, 0, 0, .13, .11, .010); [rail(f, 'iron2', (-.06, s * .052, .01), (.06, s * .052, .01)) for s in (-1, 1)]; f.box('orange', 0, 0, .010, .065, .062, .055, 0, .86); f.box('yellow', -.012, 0, .062, .045, .045, .045); f.box('void', .024, -.02, .03, .022, .03, .024)
    tip = (L * .90, 0, L * .50); truss(f, 'yellow', (.03, 0, .05), tip, .034, .020, .0105, 8); f.beam('iron2', (-.02, 0, .05), (-.15, 0, .07), .05, .014); f.box('yellow', -.15, 0, .035, .06, .066, .055); bar(f, 'iron2', (-.01, 0, .10), (-.03, 0, .18), .014); bar(f, 'iron2', (-.03, 0, .18), tip, .0085); bar(f, 'iron2', (-.03, 0, .18), (-.15, 0, .09), .0085); bar(f, 'iron', (tip[0], 0, tip[2]), (tip[0], 0, tip[2] - .16), .008); f.box('orange', tip[0], 0, tip[2] - .19, .022, .022, .030)
def mast(m, x, y, h, w=.085):
    """右边那座锈色桁架塔"""
    truss(m, 'rusty', (x, y, -.1), (x, y, h), w, w * .55, .013, 9)
    for z in (h * .45, h * .78): m.box('decktop', x, y, z, w * 1.25, w * 1.25, .009); m.box('rusty', x, y, z - .010, w * 1.3, w * 1.3, .010)
    m.box('iron', x, y, h, w * .8, w * .8, .012); m.box('yellow', x, y - .01, h + .012, .036, .030, .026); bar(m, 'iron', (x, y, h), (x, y, h + .09), .010)
def truck(m, x, y, a, k='w7', load='w4', s=1.):
    """方头大卡车，车头朝 +x"""
    f = F(m, x, y, a); q = s; f.box('black', 0, 0, .012 * q, .105 * q, .040 * q, .012 * q); [f.box('black', i * q, j * q, 0, .024 * q, .010 * q, .024 * q) for i in (-.036, -.012, .034) for j in (-.021, .021)]
    f.box(k, .036 * q, 0, .022 * q, .034 * q, .044 * q, .036 * q); f.box('void', .0485 * q, 0, .040 * q, .011 * q, .036 * q, .013 * q); f.box('void', .034 * q, 0, .040 * q, .020 * q, .046 * q, .012 * q); f.box('t2', .034 * q, 0, .058 * q, .030 * q, .042 * q, .004 * q); f.box(load, -.018 * q, 0, .024 * q, .066 * q, .046 * q, .030 * q); f.box('void' if load == 'w4' else 't1', -.018 * q, 0, .054 * q, .056 * q, .036 * q, .001 * q)
def drums(m, r, x, y, nx, ny, up=.4, s=.042):
    """方铁笼桶：橙的、白的，外面箍两道铁，码成堆"""
    for i in range(nx):
        for j in range(ny):
            for l in range(2 if r.random() < up else 1): X, Y, z = x + i * s * 1.16, y + j * s * 1.16, .010 + l * (s + .003); k = r.choice(('orange', 'rust', 'sheet', 'orange', 'w7')); m.box('iron2', X, Y, z - .006, s * 1.06, s * 1.06, .008); m.box(k, X, Y, z, s * .94, s * .94, s * .96); bx(m, 'iron2', X - s * .52, X + s * .52, Y - s * .53, Y - s * .46, z + s * .44, z + s * .44 + .010)
def bank(m, k, P, z, seed):
    """镇子脚下的硬土台：顶面平，边沿参差，往外往下铺开，地形低下去也不悬空"""
    r = random.Random(seed); Q = []
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]): Q += [(x0 + (x1 - x0) * t / 3 + r.uniform(-.018, .018), y0 + (y1 - y0) * t / 3 + r.uniform(-.018, .018)) for t in range(3)]
    n = len(Q); L = ((1, z), (1.05, -.035), (1.10, -.11), (1.22, -.30)); v = [(x * a * (1 + (r.uniform(-.012, .012) if a > 1 else 0)), y * a * (1 + (r.uniform(-.012, .012) if a > 1 else 0)), h) for a, h in L for x, y in Q]; m.add(k, v, [tuple(range(n))] + [(j * n + n + i, j * n + n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for j in range(3) for i in range(n)])
def mound(m, r, x, y, R=.115, h=.074):
    """屯堡：半埋的土丘，朝南开一扇小门，顶上搭个小棚，边上一根烟管"""
    n = 30; w = [r.uniform(.86, 1.14) for _ in range(n)]; w = [(w[i - 2] + w[i - 1] * 2 + w[i] * 2 + w[(i + 1) % n] * 2 + w[(i + 2) % n]) / 8 for i in range(n)]; P = ((1.75, -.3), (1.36, -.06), (1.16, 0), (.98, .26), (.80, .58), (.60, .84), (.40, .97), (.2, 1.02)); v = [(x + R * a * w[i] * math.cos(i * TAU / n), y + R * a * .94 * w[i] * math.sin(i * TAU / n), (h * b if b > 0 else b) + r.uniform(-.003, .003)) for a, b in P for i in range(n)]
    for j in range(len(P) - 1): m.add('mound' if j > 3 else 'mound2', v[j * n:(j + 2) * n], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    m.add('mound', v[-n:], [tuple(range(n))]); f = F(m, x, y, 0); bx(f, 'conc2', -.030, .030, -R * 1.04, -R * .5, -.1, .044); bx(f, 'void', -.015, .015, -R * 1.04 - .004, -R, -.1, .033); bx(f, 't2', -.037, .037, -R * 1.16, -R * .45, .044, .051)
    for _ in range(7): a = r.uniform(0, TAU); q = r.uniform(.45, 1.1); c, e = q * R * math.cos(a), q * R * math.sin(a); (abs(c) > .04 or e > 0) and f.box(r.choice(('bush', 'bush', 'conc3')), c, e, 0, r.uniform(.018, .030), r.uniform(.016, .024), max(.012, h * (1.05 - q * .75)) + .012, 0, .6)
    [f.box('iron', i * .030, .014 + j * .020, h * .9, .009, .009, .032) for i in (-1, 1) for j in (-1, 1)]; corr(f, r.choice(('t1', 't4', 't5')), -.042, .042, -.018, h * .9 + .028, .046, h * .9 + .042, t=.006); f.box('w1', .0, .016, h * .9, .044, .026, .020); f.box('black', -.054, .03, h * .6, .012, .012, .062)
def ibeam(m, k, p, q, w, d, s):
    """工字钢：s 是翼缘朝的方向（单位向量），w 高、d 翼缘宽"""
    t = w * .24; u = nrm(V3(p, q)); o = crs(u, s)
    for e in (-1, 1): a, b = (tuple(c[i] + s[i] * e * (w - t) / 2 for i in range(3)) for c in (p, q)); C = [tuple(c[i] + o[i] * i1 * d / 2 + s[i] * i2 * t / 2 for i in range(3)) for c in (a, b) for i1, i2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add(k, C, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])
    C = [tuple(c[i] + o[i] * i1 * t / 2 + s[i] * i2 * w / 2 for i in range(3)) for c in (p, q) for i1, i2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add('black', C, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])
def gate(m, a, b, h):
    """镇口：两根粗工字钢立着，一高一矮、一根略歪，中间横担一根，用斜撑顶住。不出头、不对称，免得像鸟居"""
    X = (1, 0, 0); t = (a[0] + .018, a[1], h); e = (b[0], b[1], h * .90); ibeam(m, 'girder', (*a, -.3), t, .056, .050, X); ibeam(m, 'girder', (*b, -.3), e, .056, .050, X); z = h * .66; ibeam(m, 'girder2', (a[0] + .020, a[1] - .004, z), (b[0] - .020, b[1] + .004, z + .020), .050, .046, (0, 0, 1))
    for x, y, s in ((a[0] + .012, a[1], 1), (b[0], b[1], -1)): bar(m, 'iron2', (x + s * .02, y - .01, z - .105), (x + s * .085, y - .012, z - .028), .016); m.box('conc2', x, y, -.3, .105, .095, .325); m.box('conctop', x, y, .025, .090, .082, .006)
    m.box('rust', t[0], t[1] - .027, h * .78, .050, .004, .055); m.box('rust', e[0], e[1] - .027, h * .20, .050, .004, .075); bar(m, 'iron', (b[0] - .07, b[1], z - .02), (b[0] - .07, b[1], z - .10), .008); m.box('yellow', b[0] - .07, b[1], z - .135, .040, .030, .036)


# ---------- 全镇 ----------
def ground(m, g, r):
    P = [(-.98, -.62), (-.74, -.74), (-.52, -.66), (-.30, -.74), (.0, -.80), (.24, -.74), (.52, -.74), (.76, -.63), (.93, -.42), (.92, -.04), (.80, .34), (.54, .60), (.20, .78), (-.18, .86), (-.52, .80), (-.78, .56), (-.86, .22), (-.82, -.20)]; bank(m, 'dirt', P, .006, 3); LOT[:] = [(x * .95, y * .95) for x, y in P]
    st = lambda o, P, k='street', z=.012: o.prism(k, P, .0, z)
    st(g, [(-.74, -.10), (-.52, -.112), (-.10, -.105), (.30, -.115), (.70, -.10), (.93, -.07), (.92, .06), (.70, .10), (.30, .105), (-.20, .10), (-.60, .105), (-.76, .07)]); st(m, [(-.90, -.63), (-.74, -.68), (-.62, -.52), (-.52, -.42), (-.60, -.22), (-.74, -.34), (-.88, -.52)], z=.011)          # 主街，西南头拐向镇口
    st(g, [(-.365, -.70), (-.265, -.68), (-.258, -.1), (-.262, .1), (-.27, .74), (-.36, .74), (-.355, .1), (-.36, -.1)], z=.010); st(g, [(.245, -.46), (.345, -.46), (.35, .1), (.34, .52), (.25, .54), (.24, .1)], z=.010)          # 两条横街
    st(g, [(.03, -.70), (.56, -.68), (.58, -.82), (.36, -.90), (.07, -.88)], z=.011)          # 载具厂前院
    for u, v, w, d in ((-.44, -.05, .11, .05), (-.12, .045, .09, .045), (.06, -.045, .12, .055), (.44, .03, .10, .05), (.62, -.05, .09, .045), (-.31, -.32, .05, .07), (.30, .30, .05, .07)):          # 铺在街上的钢格板、木排
        n = 5; g.box('plank', u, v, .010, w, d, .006); [g.box('street2', u, v - d / 2 + d * (i + .5) / n, .016, w, d / n * .4, .004) for i in range(n)]
    for u, v, a in ((-.20, -.055, .2), (.16, .05, -.3), (.52, -.03, .3), (-.56, .03, -.15)): g.box('sheet', u, v, .012, .055, .036, .005, a)
    tube(g, 'pipe', [(-.66, .082, .026), (.10, .088, .026), (.20, .07, .026), (.88, .064, .026)], .012, 7); tube(g, 'pipe2', [(-.50, -.088, .022), (.22, -.092, .022), (.30, -.080, .022), (.80, -.082, .022)], .010, 7)
def row(g, r, a, b, v, d, fl):
    """一排棚屋，从 a 排到 b；fl 依次是几层"""
    n = max(1, round((b - a) / .128)); W = [r.uniform(.85, 1.15) for _ in range(n)]; k = (b - a) / sum(W); u = a; last = None
    for i, q in enumerate(W):
        w = q * k; f = fl[i % len(fl)]; e = r.uniform(-.012, .012); ro = r.choice([t for t in ('shed', 'shed', 'back', 'gable', 'flat') if t != last or t == 'shed']); last = ro; c = r.random(); shack(g, r, u + w / 2, v + e, w - r.uniform(.006, .014), d - max(0, e), [r.uniform(.062, .082) for _ in range(f)], ro, gal=(1,) if f > 1 and c < .6 else (), awn=(r.randrange(f),) if r.random() < .5 else (), st=(r.choice((-1, 1)), 0) if f > 1 and c > .45 else None, tk=r.choice((-1, 1)) if (i, round(a, 2)) in ((0, -.75), (1, .37), (0, -.25)) and v in (.335, -.39) and f > 1 else 0, lit=.05); u += w
def fill(m, g, r):
    """大房子之间的空当塞小披屋：朝向同样对着主街，不压街道和标志物"""
    keep = RECT + [(-1, 1, -.125, .115), (-.375, -.255, -.72, .76), (.235, .355, -.48, .56), (.0, .64, -.95, -.46), (.09, .28, .22, .40), (-.085, .06, .43, .57), (-.20, .32, .60, .84), (-.50, -.31, .64, .82), (-.62, -.49, .66, .79)]; W = lambda u, v: (u * math.cos(G) - v * math.sin(G), u * math.sin(G) + v * math.cos(G))
    for i in range(1500):
        w, d = r.uniform(.060, .115), r.uniform(.055, .095); u, v = r.uniform(-.95, .95), r.uniform(-.85, .85)
        if not all(inside(W(a, b), LOT) for a in (u - w / 2, u + w / 2) for b in (v, v + d)) or any(u - w / 2 < q[1] and u + w / 2 > q[0] and v - .012 < q[3] and v + d + .008 > q[2] for q in keep): continue
        k = len(RECT); shack(g, r, u, v, w, d, [r.uniform(.048, .070)] + ([r.uniform(.05, .06)] if r.random() < .28 and v > .2 else []), r.choice(('shed', 'shed', 'back', 'flat')), awn=(0,) if r.random() < .3 else (), step=.4); keep.append((u - w / 2 - .008, u + w / 2 + .008, v - .024, v + d + .008))
def strings(g, r):
    """横过主街的彩灯串，照官方图"""
    for p, q, n in (((-.235, .085, .235), (-.05, -.125, .19), 5), ((.33, .09, .20), (.52, -.13, .17), 5)):
        P = [tuple(p[i] + (q[i] - p[i]) * t / 10 - (.05 * 4 * t / 10 * (1 - t / 10) if i == 2 else 0) for i in range(3)) for t in range(11)]; [bar(g, 'black', a, b, .008) for a, b in zip(P, P[1:])]; [g.box('glow', *P[i], .011, .011, .011) for i in (2, 4, 6, 8)]; g.box('iron', *q[:2], 0, .012, .012, q[2])
def build(m):
    RECT.clear(); r = random.Random(46); g = F(m, 0, 0, G); ground(m, g, r); f = .078
    # 街北：多层铁架棚屋
    shack(g, r, -.665, .125, .150, .15, [.082, .074], 'shed', gal=(1,), awn=(0,), main='t1')
    X = shack(g, r, -.475, .120, .185, .17, [.088, .080, .072], 'back', gal=(1, 2), awn=(0,), cage=True, st=(1, 0), lit=.2, tk=1, main='t2')
    X = shack(g, r, -.160, .125, .170, .16, [.090, .080, .080, .070], 'shed', gal=(1, 2, 3), awn=(0, 2), cage=True, st=(-1, 1), lit=.25, step=.4, main='t3'); rabbit(g, -.170, .070, .255, .185); bar(g, 'iron', (-.170, .095, .30), (-.170, .13, .30), .014)
    shack(g, r, .020, .120, .165, .15, [.086, .080, .066], 'flat', gal=(2,), awn=(0, 1), cage=True, lit=.2); board(g, .015, .078, .150, .135, .062, 'rust', 5, 2, 'sign')
    shack(g, r, .160, .130, .100, .10, [.080], 'shed', awn=(0,), main='t5')
    shack(g, r, .430, .125, .150, .16, [.086, .076, .070], 'gable', gal=(1,), awn=(0, 1), cage=True, st=(1, 0), lit=.2, main='t1'); board(g, .43, .080, .108, .095, .042, 'sign', 4)
    shack(g, r, .595, .120, .150, .15, [.082, .072], 'shed', gal=(1,), awn=(0,), tk=-1, main='t4'); shack(g, r, .755, .125, .135, .14, [.080, .060], 'back', awn=(0,), main='t2')
    tube(g, 'pipe', [(-.57, .072, .100), (.10, .080, .100), (.14, .12, .16), (.16, .26, .16)], .011, 7); tube(g, 'pipe', [(-.57, .072, .124), (.12, .080, .124), (.15, .14, .19), (.17, .26, .19)], .009, 7)          # 沿着门面走的两根锈管
    # 后面一排排
    for a, b, v, d, fl in ((-.75, -.385, .335, .12, (2, 3, 2)), (-.245, -.09, .335, .12, (3, 3)), (-.250, -.085, .505, .10, (2,)), (.365, .80, .335, .12, (3, 2, 2, 1)), (-.72, -.385, .505, .11, (2, 2, 3)), (.365, .66, .500, .11, (2, 1, 2)), (.045, .19, .455, .10, (2, 2))): row(g, r, a, b, v, d, fl)
    chimney(g, .185, .305); tower(g, r, -.065, .655, .225, .17, .61, .10, lit=.16); tower(g, r, .215, .60, .180, .15, .50, lit=.12); tower(g, r, -.400, .67, .160, .13, .45, lit=.12)
    for u, v, w, z in ((-.065, .655, .225, .245), (-.400, .67, .160, .215)): bx(g, 'decktop', u - w / 2 - .02, u + w / 2 + .02, v - .052, v - .014, z, z + .008); bx(g, 'iron', u - w / 2 - .02, u + w / 2 + .02, v - .052, v - .044, z - .010, z); rail(g, 'iron2', (u - w / 2 - .02, v - .050, z), (u + w / 2 + .02, v - .050, z)); tube(g, 'pipe', [(u + w * .34, v - .030, .02), (u + w * .34, v - .030, .40), (u + w * .34, v + .02, .43)], .009, 7)          # 楼身上挂的走道和立管
    for z, k in ((.165, 'iron'), (.245, 'iron2')): u0, u1 = -.395, -.235; bx(g, 'decktop', u0, u1, .165, .205, z, z + .007); [bar(g, k, (u0, v, z - .006), (u1, v, z - .006), .012) for v in (.165, .205)]; rail(g, 'iron2', (u0, .165, z), (u1, .165, z)); [bar(g, k, (u0 + (u1 - u0) * i / 4, .165, z - .006), (u0 + (u1 - u0) * (i + 1) / 4, .165, z - (.036 if i % 2 == 0 else .006) - (0 if i % 2 == 0 else 0)), .008) for i in range(4)]          # 横街上空的过街天桥
    crane(g, -.02, .50, 0, .36, math.pi - .35, .30); mast(g, -.555, .72, .60)
    truss(g, 'iron2', (.05, .70, .36), (.14, .68, .36), .05, .05, .011, 3); tube(g, 'pale', [(.80, .02, .02), (.80, .02, .085), (.89, .0, .085), (.95, -.02, .02)], .030, 10, .06)          # 楼间的天桥；街尾那根弯着的灰白粗管
    # 街南：矮，把主街让出来
    for a, b, v, d, fl in ((-.565, -.375, -.228, .10, (1, 1)), (-.245, -.095, -.228, .10, (1, 1)), (.09, .235, -.228, .10, (1, 1)), (.355, .85, -.230, .10, (1, 1, 2, 1)), (-.72, -.375, -.390, .11, (1, 2, 1)), (-.245, .235, -.390, .11, (2, 1, 2, 1)), (.355, .86, -.392, .11, (2, 1, 1, 2)), (-.64, -.375, -.550, .11, (1, 2)), (-.245, .035, -.550, .11, (2, 1)), (.655, .86, -.555, .11, (1, 2)), (-.52, -.375, -.700, .10, (1,)), (-.245, .035, -.700, .10, (1, 1))): row(g, r, a, b, v, d, fl)
    works(g, r); fill(m, g, r); drums(g, r, -.055, -.175, 3, 2); drums(g, r, -.655, -.150, 2, 1); drums(g, r, .66, .055, 2, 1); drums(g, r, .075, -.86, 2, 2, .2); drums(g, r, -.31, .42, 1, 3); [g.box(k, .445, -.86 + i * .035, .011, .10, .028, h) for i, (k, h) in enumerate((('w5', .020), ('t3', .030), ('rust', .014)))]
    truck(g, .40, -.035, .05, 'w7', 'orange'); truck(g, -.40, .035, math.pi + .05, 'w6', 'w4')
    strings(g, r); tank(g, -.305, .565, 0, .040, .066, .20); tank(g, .895, -.20, 0, .040, .066, .13, 'tank2')          # 两个立在铁架上的水罐
    for u, v, z, h in ((-.52, .22, .24, .13), (.44, .22, .25, .12), (.68, -.34, .10, .12), (-.10, -.34, .14, .12)): bar(g, 'iron', (u, v, z), (u, v, z + h), .011); [bar(g, 'iron', (u - w, v, z + h * f), (u + w, v, z + h * f), .009) for w, f in ((.030, .72), (.020, .92))]
    # 镇口钢梁门、土丘
    gate(m, (-.890, -.545), (-.675, -.600), .42)
    for x, y, q in ((-.93, -.08, .11), (-.52, -.80, .115), (-.14, -.90, .105), (.36, -.86, .115), (.90, .24, .105)): mound(m, r, x, y, q)
    for x, y, h in ((-.62, -.28, .20), (-.02, -.16, .20), (.44, .06, .20), (.62, .42, .18)): m.box('iron', x, y, 0, .011, .011, h); m.box('iron', x, y, h - .02, .055, .010, .010)          # 电线杆
def works(g, r):
    """载具厂：长棚，双坡瓦楞顶带通气楼，三扇敞开的大门，前院停卡车"""
    x0, x1, y0, y1, h = .05, .60, -.66, -.49, .125; bx(g, 'w5', x0, x1, y0, y1, -.3, h); n = 9; p = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + p * i, x0 + p * (i + 1)
        if i in (1, 2, 4, 5, 7): bx(g, 'void', a + .002, b - .002, y0 - .003, y0, 0, h * .80)
        else: [bx(g, 'w1' if q % 2 else 'w2', a + p * q / 4, a + p * (q + 1) / 4, y0 - .004 - .004 * (q % 2), y0, 0, h * .98) for q in range(4)]
        bx(g, 'iron', a - .006, a + .006, y0 - .014, y0, 0, h)
    bx(g, 'iron', x1 - .006, x1 + .006, y0 - .014, y0, 0, h); [bx(g, 'yellow', x0 + p * a - .004, x0 + p * b + .004, y0 - .018, y0, h * .80, h * .80 + .014) for a, b in ((1, 3), (4, 6), (7, 8))]; facade(F(g, x0, (y0 + y1) / 2, -math.pi / 2, 0), r, y1 - y0, h, 1, 'w1')
    c = (y0 + y1) / 2; slab(F(g, x0, c, math.pi / 2), 'w3', [(y0 - c, h), (y1 - c, h), (0, h + .058)], -(x1 - x0), 0); q = 7; w = (x1 - x0 + .03) / q; ks = ('t1', 't2', 't5', 't1', 't4', 't1', 't3')
    for i in range(q): a = x0 - .015 + w * i; corr(g, ks[i], a, a + w - .003, y0 - .024, h + .004, c, h + .066); corr(g, ks[-i], a, a + w - .003, c, h + .066, y1 + .02, h + .004)
    bx(g, 'w3', x0 + .06, x1 - .06, c - .020, c + .020, h + .05, h + .085); corr(g, 't2', x0 + .05, x1 - .05, c - .034, h + .083, c + .034, h + .092, t=.006); board(g, .16, y0 - .028, h + .018, .10, .044, 'sign', 3)
    for u, v, a, k, l in ((.195, -.745, -1.35, 'w7', 'orange'), (.285, -.755, -1.35, 'w6', 'w4'), (.375, -.745, -1.35, 'orange', 'sheet'), (.48, -.760, .15, 'w7', 't5'), (.305, -.855, -.05, 'w5', 'orange')): truck(g, u, v, a, k, l)

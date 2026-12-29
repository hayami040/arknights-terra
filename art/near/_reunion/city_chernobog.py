"""切尔诺伯格：1101 年冬，灾后重建的感染者直辖区。
照 Avg_bg_bg_cher_0（方盒子高楼、摩天轮、稀疏窗灯）、chercen_1（核心城：柱廊大底座上一座竖条纹高楼）、cherbefore_1（三四层带壁柱的老楼）、cher_9 和 cher_11（斜插的黑色源石尖刺）搭。
《大地巡旅》5_049：只剩十余个地块，黑灰工业粉尘，城外检查岗、铁丝网、源石探照灯，城里有感染者诊所和补给点。
坐标：半径 1，+X 东，+Y 北，观众在南。"""
from citykit import *
MAT = {
    'hull': ('#23262a', .85, 0), 'hull2': ('#3a3d40', .85, 0), 'gap': ('#0b0d10', .9, 0), 'wheel': ('#121417', .8, 0),
    'deck': ('#5b5c5f', .9, 0), 'road': ('#2b2d31', .5, 0), 'snow': ('#c6cedb', .9, 0), 'snow2': ('#9ba0a8', .9, 0), 'soot': ('#4b4a4c', .95, 0),
    'old': ('#a3917f', .85, .02), 'old2': ('#8e8378', .85, .02), 'old3': ('#93706a', .85, .02), 'pil': ('#c0b3a0', .85, .03), 'roof': ('#3a3b40', .8, 0),
    'slab': ('#6c6f72', .8, .015), 'slab2': ('#7f7a74', .8, .015), 'slab3': ('#54595f', .8, .015), 'rib': ('#99979a', .8, .03), 'glass': ('#1b242c', .35, 0),
    'core': ('#958f88', .8, .025), 'cored': ('#4a4a4d', .8, .01), 'corel': ('#b3ada3', .8, .03),
    'steel': ('#a3abb5', .5, .05), 'cab': ('#b0503f', .7, .05), 'cab2': ('#d8d2c4', .7, .06), 'leg': ('#838b95', .6, .03),
    'stone': ('#14151b', .30, 0), 'stone2': ('#2a2c36', .30, 0), 'ember': ('#ff8a3a', .7, 1.5),
    'stack': ('#4d4846', .85, 0), 'stackr': ('#7a4a42', .85, .02), 'rub': ('#6b6866', .95, 0), 'rubd': ('#37373a', .95, 0),
    'fence': ('#15181c', .9, 0), 'tower': ('#3b4046', .8, 0), 'win': ('#ffbe78', .7, 1.25), 'dim': ('#c98f57', .7, .5), 'cold': ('#dcecff', .7, 1.5), 'tent': ('#8d8f86', .9, .02), 'tent2': ('#a7a596', .9, .03)}
Z = .075                                                                                    # 甲板高
A = -.12                                                                                    # 街区整体转一点，和泽尔格勒的走向错开
CA, SA = math.cos(A), math.sin(A)
P_ = lambda x, y: (x * CA - y * SA, x * SA + y * CA)


def hx(m, k, b, t): m.add(k, list(b) + list(t), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def bar(m, k, p, q, w):
    """任意方向的方杆"""
    d = [b - a for a, b in zip(p, q)]; L = math.sqrt(sum(c * c for c in d)); d = [c / L for c in d]; u = (-d[1], d[0], 0) if abs(d[2]) < .95 else (1, 0, 0); l = math.hypot(u[0], u[1]); u = [c / l for c in u]; v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); h = w / 2
    f = lambda o: [tuple(o[i] + (a * u[i] + b * v[i]) * h for i in range(3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hx(m, k, f(p), f(q))
def B(m, k, x, y, z, w, d, h, taper=1.0): X, Y = P_(x, y); m.box(k, X, Y, z, w, d, h, A, taper)          # 街区坐标里的盒子


# ---------- 三种楼 ----------
def slab(m, r, x, y, w, d, h, k, lit=.055):
    """方盒子高楼：竖条、横缝、平顶积雪、顶上一间机房，南面零星几扇亮窗"""
    B(m, k, x, y, Z, w, d, h); n = max(3, round(w / .0185)); s = w / n; F = .036
    for i in range(n): B(m, 'glass', x - w / 2 + s * (i + .5), y - d / 2, Z + .016, s * .50, .004, h - .028)
    for i in range(max(2, round(d / .03))): e = d / max(2, round(d / .03)); B(m, 'glass', x + w / 2, y - d / 2 + e * (i + .5), Z + .02, .004, e * .5, h - .034)
    for j in range(1, int(h / F)): B(m, k, x, y, Z + j * F, w + .009, d + .009, .010)
    B(m, 'roof', x, y, Z + h, w + .006, d + .006, .010); B(m, 'snow' if r.random() < .72 else 'soot', x, y, Z + h + .008, w - .012, d - .012, .005)
    q = r.random(); a, b = r.uniform(-.24, .24) * w, r.uniform(-.05, .22) * d
    if q < .40: B(m, 'slab3', x + a, y + b, Z + h + .01, w * .30, d * .30, .013); B(m, 'snow2', x + a, y + b, Z + h + .023, w * .26, d * .26, .003)
    elif q < .62: B(m, 'slab3', x, y + d * .18, Z + h + .01, w * .70, d * .26, .017); B(m, 'snow', x, y + d * .18, Z + h + .027, w * .66, d * .22, .003); X, Y = P_(x + w * .2, y + d * .18); bar(m, 'leg', (X, Y, Z + h + .02), (X, Y, Z + h + .085), .005)
    elif q < .75: B(m, 'slab3', x + a, y + b, Z + h + .012, .018, .018, .010); B(m, 'roof', x - a, y, Z + h + .012, .014, .020, .008)
    for i in range(n):
        for j in range(int(h / F)):
            if r.random() < lit: B(m, 'win' if r.random() < .55 else 'dim', x - w / 2 + s * (i + .5), y - d / 2 - .002, Z + .014 + j * F, s * .62, .006, .017)
def old(m, r, x, y, w, d, h, k, lit=.075):
    """老楼：壁柱、檐口、两面坡的雪顶"""
    B(m, k, x, y, Z, w, d, h); n = max(3, round(w / .019)); s = w / n
    for i in range(n + 1): B(m, 'pil', x - w / 2 + s * i, y - d / 2 - .002, Z, .006, .006, h)
    for i in range(n):
        for j in range(max(1, round(h / .027))): B(m, ('win' if r.random() < .55 else 'dim') if r.random() < lit else 'glass', x - w / 2 + s * (i + .5), y - d / 2 - .001, Z + .007 + j * .027, s * .46, .005, .0145)
    B(m, 'pil', x, y, Z + h - .004, w + .012, d + .012, .009); t = 'snow' if r.random() < .75 else 'roof'
    X = [P_(x + a * (w / 2 + .005), y + b * (d / 2 + .005)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; R = [P_(x + a * (w / 2 - .02), y) for a in (-1, 1)] if w >= d else [P_(x, y + b * (d / 2 - .02)) for b in (-1, 1)]; z0 = Z + h + .005; z1 = z0 + min(w, d) * .42
    v = [(*p, z0) for p in X] + [(*p, z1) for p in R]; m.add(t, v, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)] if w >= d else [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)])
def ruin(m, r, x, y, w, d, h):
    """塌了半边的楼：高低不齐的残墙和瓦砾"""
    n = 5
    for i in range(n): B(m, r.choice(['old2', 'slab3', 'old']), x - w / 2 + w / n * (i + .5), y + d * .3, Z, w / n * .96, .016, h * r.uniform(.35, 1)); B(m, 'old2', x - w / 2 if i % 2 else x + w / 2, y - d / 2 + d / n * (i + .5), Z, .014, d / n, h * r.uniform(.15, .8))
    for i in range(12): q = r.uniform(.012, .034); X, Y = P_(x + r.uniform(-.55, .55) * w, y + r.uniform(-.6, .5) * d); m.box(r.choice(['rub', 'rubd', 'snow2']), X, Y, Z, q, q * .8, q * r.uniform(.3, .8), r.uniform(0, 3), .7)


# ---------- 标志物 ----------
def core(m, r, x, y):
    """核心城那座楼：方正的大底座围一圈壁柱，两道厚檐，上面退进去一座竖条纹高楼"""
    W, D, H = .33, .21, .125; B(m, 'cored', x, y, Z, W, D, H)
    for i in range(15): B(m, 'corel', x - W / 2 + W / 14 * i, y - D / 2, Z + .012, .0115, .014, H - .022)
    for i in range(9): B(m, 'corel', x + W / 2, y - D / 2 + D / 8 * i, Z + .012, .014, .0115, H - .022)
    B(m, 'core', x, y, Z, W + .03, D + .03, .014); B(m, 'corel', x, y, Z + H - .012, W + .026, D + .026, .014); B(m, 'snow', x, y, Z + H + .002, W + .012, D + .012, .005)
    B(m, 'core', x, y + .008, Z + H, W * .80, D * .72, .032); B(m, 'corel', x, y + .008, Z + H + .030, W * .83, D * .77, .009); B(m, 'snow', x, y + .008, Z + H + .038, W * .80, D * .72, .005)
    w, d, h, z = .165, .092, .50, Z + H + .03; B(m, 'cored', x, y + .02, z, w, d, h)
    for i in range(8): B(m, 'core', x - w / 2 + w / 7 * i, y + .02 - d / 2, z, .0125, .010, h)
    for i in range(5): B(m, 'core', x + w / 2, y + .02 - d / 2 + d / 4 * i, z, .010, .0125, h)
    for t in (.33, .66): B(m, 'core', x, y + .02, z + h * t, w + .012, d + .012, .013)
    B(m, 'corel', x, y + .02, z + h, w + .018, d + .018, .018); B(m, 'snow', x, y + .02, z + h + .018, w, d, .005); B(m, 'core', x, y + .024, z + h + .018, w * .62, d * .6, .042); B(m, 'snow', x, y + .024, z + h + .060, w * .56, d * .5, .005); X, Y = P_(x, y + .024); bar(m, 'steel', (X, Y, z + h + .06), (X, Y, z + h + .17), .008)
    for i in range(7):
        for j in range(12):
            if r.random() < .06: B(m, 'win' if r.random() < .6 else 'dim', x - w / 2 + w / 7 * (i + .5), y + .02 - d / 2 - .002, z + .02 + j * .040, .0125, .006, .018)
    for i in range(14):
        if i in (3, 4, 9, 10): B(m, 'win', x - W / 2 + W / 14 * (i + .5), y - D / 2 - .003, Z + .016, .0115, .006, .030)

def ferris(m, x, y, R, a):
    """摩天轮，停着：双圈轮缘、辐条、十六个吊厢、两边 A 字腿"""
    X, Y = P_(x, y); zc = Z + R + .055; u = (math.cos(a), math.sin(a)); n = (-u[1], u[0]); at = lambda t, q, o: (X + u[0] * q * math.cos(t) + n[0] * o, Y + u[1] * q * math.cos(t) + n[1] * o, zc + q * math.sin(t)); K = 32; th = lambda i: 2 * math.pi * i / K
    for o in (-.017, .017):
        for i in range(K): bar(m, 'steel', at(th(i), R, o), at(th(i + 1), R, o), .0098); bar(m, 'leg', at(th(i), R * .84, o), at(th(i + 1), R * .84, o), .0065)
        for i in range(0, K, 2): bar(m, 'leg', at(th(i), .02, o), at(th(i), R, o), .0062)
        for i in range(K): bar(m, 'leg', at(th(i), R * .84, o), at(th(i + (1 if i % 2 else -1) * 1), R, o), .005)
        for s in (-1, 1): bar(m, 'steel', (X + n[0] * o * 1.7, Y + n[1] * o * 1.7, zc), (X + u[0] * s * R * .62 + n[0] * o * 3.2, Y + u[1] * s * R * .62 + n[1] * o * 3.2, Z), .015)
    for i in range(16):
        t = 2 * math.pi * i / 16; p = at(t, R + .004, 0); m.box('cab' if i % 2 else 'cab2', p[0], p[1], p[2] - .030, .027, .024, .024, a); m.box('snow', p[0], p[1], p[2] - .006, .027, .024, .004, a)
    p = at(0, 0, 0); m.box('steel', p[0], p[1], zc - .016, .032, .055, .032, a); m.box('slab3', X, Y, Z, R * 1.1, .07, .018, a); m.box('snow', X, Y, Z + .018, R * 1.05, .06, .004, a)

def spike(m, x, y, L, tilt, az, w, k='stone', glow=False):
    """一根源石尖刺：扁而宽的刀片，斜插在地里"""
    X, Y = P_(x, y); d = (math.cos(az) * math.cos(tilt), math.sin(az) * math.cos(tilt), math.sin(tilt)); s = (-math.sin(az), math.cos(az), 0); up = (d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]); o = (X - d[0] * .05, Y - d[1] * .05, Z - d[2] * .05)
    ring = lambda t, q: [tuple(o[i] + d[i] * L * t + s[i] * a * w * q + up[i] * b * w * q * .42 for i in range(3)) for a, b in ((-1, 0), (-.2, -1), (1, -.15), (.3, 1))]; a, b = ring(0, .82), ring(.42, 1.0); T = tuple(o[i] + d[i] * L for i in range(3)); hx(m, k, a, b); V = b + [T]; m.add('stone2' if k == 'stone' else k, V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    if glow: m.box('ember', X, Y - w * .5, Z, w * .8, w * .4, .010, az)

def stack(m, x, y, h, R):
    X, Y = P_(x, y); m.prism('stack', poly(10, R, 0, X, Y), Z, Z + h, .72); m.prism('stackr', poly(10, R * .80, 0, X, Y), Z + h * .80, Z + h * .90, .97); m.prism('snow2', poly(10, R * .80, 0, X, Y), Z + h, Z + h + .010, 1); m.prism('gap', poly(8, R * .5, 0, X, Y), Z + h + .008, Z + h + .012, 1)


# ---------- 地块 ----------
def plot(m, r, x0, x1, y0, y1, cut=(0, 0, 0, 0), dead=False):
    """一块移动地块：削角的厚板，朝南朝东的边上露出行走机构"""
    c = cut; Q = [(x0 + c[0], y0), (x1 - c[1], y0), (x1, y0 + c[1]), (x1, y1 - c[2]), (x1 - c[2], y1), (x0 + c[3], y1), (x0, y1 - c[3]), (x0, y0 + c[0])]; q = []
    for p in Q:
        if not q or math.hypot(p[0] - q[-1][0], p[1] - q[-1][1]) > .004: q.append(p)
    if math.hypot(q[0][0] - q[-1][0], q[0][1] - q[-1][1]) < .004: q.pop()
    q = [P_(*p) for p in q]; m.prism('hull', q, -.3, Z - .018); cx, cy = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q); big = [(cx + (p[0] - cx) * 1.022, cy + (p[1] - cy) * 1.022) for p in q]; m.prism('hull2', big, Z - .018, Z - .003); m.prism('soot' if dead else 'deck', q, Z - .003, Z)
    for i in range(int((x1 - x0) / .055)): B(m, 'wheel', x0 + .035 + i * .055, y0 - .008, -.02, .040, .020, .052); B(m, 'hull2', x0 + .035 + i * .055, y0 - .020, .004, .022, .006, .022)
    for i in range(int((y1 - y0) / .06)): B(m, 'wheel', x1 + .006, y0 + .04 + i * .06, -.02, .018, .042, .050)


GRID = [  # x0, x1, y0, y1, 削角（西南、东南、东北、西北）, 种类
    (-.40, -.05, .42, .74, (0, 0, .03, .10), 'old'), (-.01, .36, .44, .80, (0, 0, .08, .05), 'high'), (.41, .70, .42, .70, (0, .02, .12, 0), 'dead'),
    (-.80, -.44, .05, .39, (.04, 0, 0, .12), 'works'), (-.40, -.05, .05, .38, (0, 0, 0, 0), 'high'), (-.01, .36, .05, .40, (0, 0, 0, 0), 'core'), (.40, .78, .06, .38, (0, .04, .06, 0), 'old'),
    (-.78, -.44, -.30, .01, (.10, 0, 0, 0), 'works2'), (-.40, -.05, -.32, .01, (0, 0, 0, 0), 'old'), (-.01, .36, -.32, .01, (0, 0, 0, 0), 'high'), (.40, .78, -.30, .02, (0, .10, .03, 0), 'old'),
    (-.34, -.02, -.66, -.36, (.10, 0, 0, 0), 'camp'), (.02, .56, -.68, -.36, (0, .12, .04, 0), 'wheel')]


def fill(m, r, x0, x1, y0, y1, kind):
    """一块地上的房子：沿两条街排，朝向一致；高楼靠北，矮楼靠南"""
    w, d = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; OLD = ['old', 'old', 'old2', 'old3']; HI = ['slab', 'slab2', 'slab3']
    if kind in ('old', 'high', 'core', 'camp'): B(m, 'road', cx, cy - d * .04, Z, w - .02, .022, .003); B(m, 'road', cx + w * .02, cy, Z, .022, d - .02, .003)
    if kind == 'old':
        for yy in (y0 + .045, cy + .042, y1 - .045):
            x = x0 + .03
            while x < x1 - .06:
                q = min(r.choice([.075, .095, .12]), x1 - .025 - x); xm = x + q / 2
                if q > .04 and abs(xm - cx - w * .02) > .012 + q * .30 and r.random() < .93: (ruin(m, r, xm, yy, q, .055, .07) if r.random() < .10 else old(m, r, xm, yy, q - .008, .052, r.choice([.058, .070, .070, .088]), r.choice(OLD)))
                x += q
        for s in (-1, 1): old(m, r, cx + s * w * .40, cy - d * .20, .042, .07, .066, r.choice(OLD)); slab(m, r, cx + s * w * .24, y1 - .085 if s < 0 else cy + .10, .055, .05, r.uniform(.15, .22), r.choice(HI))
    if kind == 'high':
        for i, (fx, fy, a, b, h) in enumerate([(-.36, .30, .075, .062, .30), (-.12, .34, .06, .055, .23), (.18, .30, .085, .058, .37), (.40, .34, .055, .055, .25), (-.34, .02, .07, .06, .20), (.36, .04, .075, .055, .23)]): slab(m, r, cx + fx * w, cy + fy * d, a, b, h * r.uniform(.88, 1.1), HI[(i + int(x0 * 10)) % 3])
        x = x0 + .03
        while x < x1 - .07: q = r.choice([.08, .1]); old(m, r, x + q / 2, y0 + .042, q - .01, .05, r.choice([.058, .07]), r.choice(OLD)); x += q
        old(m, r, cx - w * .1, cy - d * .20, .07, .042, .06, 'old2'); B(m, 'snow2', cx + w * .14, cy - d * .20, Z, .09, .05, .003)
    if kind == 'core':
        core(m, r, cx - .004, cy + .035); B(m, 'snow2', cx, y0 + .045, Z, w - .05, .065, .003)
        for i in range(6): B(m, 'fence', x0 + .05 + i * .054, y0 + .078, Z, .006, .006, .022)
        for i, q in enumerate((-.12, -.075, .08, .125)): B(m, 'tent2' if i % 2 else 'tent', cx + q, y0 + .042, Z, .034, .028, .014, .7)
    if kind in ('works', 'works2'):
        up = kind == 'works'
        for i, (fx, fy, a, b, h) in enumerate([(-.22, .20, .13, .09, .085), (.24, .22, .12, .085, .11), (-.20, -.20, .15, .08, .07), (.25, -.22, .11, .10, .085)] if up else [(-.12, .18, .17, .10, .09), (.28, .10, .09, .14, .115), (-.05, -.24, .13, .075, .07)]):
            x, y = cx + fx * w, cy + fy * d; B(m, 'slab3' if i % 2 else 'old3', x, y, Z, a, b, h); n = max(2, int(a / .032))
            for j in range(n): X = [P_(x - a / 2 + a / n * (j + e), y + s * b / 2) for e, s in ((0, -1), (1, -1), (1, 1), (0, 1))]; T = [P_(x - a / 2 + a / n * (j + .92), y + s * b / 2) for s in (-1, 1)]; z = Z + h; m.add('snow' if (i + j) % 3 else 'soot', [(*p, z) for p in X] + [(*T[0], z + .024), (*T[1], z + .024)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)])          # 锯齿屋顶
            for j in range(n): B(m, 'win' if r.random() < .22 else 'glass', x - a / 2 + a / n * (j + .5), y - b / 2 - .001, Z + h * .4, a / n * .6, .005, .022)
        for q in ([(-.42, .02, .40, .022), (-.30, .03, .33, .020), (.05, .02, .44, .024)] if up else [(.02, -.02, .30, .020), (-.40, .0, .24, .018)]): stack(m, cx + q[0] * w, cy + q[1] * d, q[2], q[3])
        for i in range(3): X, Y = P_(cx + w * (.36 if up else -.38), cy + d * (-.02 + .13 * i - (.24 if not up else 0))); m.prism('slab2', poly(12, .026, 0, X, Y), Z, Z + .05); m.prism('snow', poly(12, .024, 0, X, Y), Z + .05, Z + .055)
        a, b = P_(cx - w * .30, cy + d * .05), P_(cx + w * .30, cy + d * .05); bar(m, 'stack', (*a, Z + .10), (*b, Z + .10), .016)
    if kind == 'wheel':
        B(m, 'snow', cx, cy, Z, w - .05, d - .05, .004); ferris(m, cx + .015, cy + .01, .245, A + .10)          # 站在城南最前面，背后是暗的楼群，轮子才看得见
        for i in range(8): B(m, ('tent', 'cab', 'tent2')[i % 3], x0 + .05 + i * .056, y0 + .034, Z, .030, .024, .018, .6)
        for q in (x0 + .04, x1 - .07): old(m, r, q, y1 - .05, .05, .045, .055, r.choice(OLD))
    if kind == 'camp':
        for i in range(4):
            for j in range(3):
                if (i, j) != (1, 1): B(m, r.choice(['tent', 'tent2', 'snow2']), x0 + .055 + i * .068 + (.03 if j == 0 else 0), y0 + .055 + j * .062, Z, .050, .032, .022, .72)
        old(m, r, cx + .02, y1 - .04, .15, .05, .075, 'old', .75); B(m, 'win', cx + .02, y1 - .068, Z, .10, .006, .014)          # 诊所：全城灯最多的一栋
    if kind == 'dead':
        for fx, fy, a, b, h in ((-.26, -.24, .09, .07, .09), (.22, -.26, .10, .06, .07), (-.30, .26, .08, .06, .11), (.28, .16, .06, .07, .16)): ruin(m, r, cx + fx * w, cy + fy * d, a, b, h)
        for i in range(26): q = r.uniform(.012, .030); X, Y = P_(r.uniform(x0 + .03, x1 - .03), r.uniform(y0 + .03, y1 - .03)); m.box(r.choice(['rub', 'rubd', 'snow2', 'snow']), X, Y, Z, q, q, q * .5, r.uniform(0, 3), .7)
        for x, y, L, t, z, wd, g in ((-.02, .00, .50, 1.00, .35, .050, True), (.05, .05, .36, .72, 1.3, .040, False), (-.07, .04, .33, .80, 2.55, .036, False), (.02, -.05, .27, .60, -.5, .032, True), (-.09, -.05, .20, .9, 3.6, .026, False), (.10, -.02, .22, .8, .1, .026, False)): spike(m, cx + x, cy + y, L, t, z, wd, 'stone', g)


def ring(m, r):
    """城外一圈：铁丝网（断续的暗桩）、检查岗、探照灯塔。细而暗，不能读成关系线"""
    n = 60; pt = lambda t, q=1.: (.965 * q * math.cos(t) + .01, .90 * q * math.sin(t) + .03)
    for i in range(n):
        t = 2 * math.pi * i / n; g = abs((t - 4.62 + math.pi) % (2 * math.pi) - math.pi)
        if g < .12: continue          # 只在正门断开
        a, b = pt(t), pt(t + 2 * math.pi / n); m.beam('fence', (*a, .004), (*b, .004), .005, .011)
        m.box('fence', *a, 0, .008, .008, .026)
    for t in (.10, .95, 2.05, 3.0, 3.75, 4.42, 4.82, 5.55):
        x, y = pt(t, 1.0); near = 4.3 < t < 4.9
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.box('tower', x + a * .013, y + b * .013, 0, .007, .007, .085)
        m.box('tower', x, y, .080, .040, .038, .026); m.box('snow', x, y, .106, .044, .042, .006); m.box('cold', x - .010 * math.cos(t), y - .024, .088, .016, .006, .012)
        if near: m.box('slab3', x + (.05 if t > 4.6 else -.05), y + .01, 0, .055, .035, .030); m.box('snow', x + (.05 if t > 4.6 else -.05), y + .01, .030, .055, .035, .005); m.box('win', x + (.05 if t > 4.6 else -.05), y - .009, .010, .020, .005, .012)
    for i in range(5): x, y = pt(4.62 + (i - 2) * .012, 1.02 - i * .0); m.box('road', x + (i - 2) * .004, -.86 + i * .035, -.006, .040, .040, .010)


def build(m):
    r = random.Random(1097)
    B(m, 'gap', 0, .035, -.3, 1.50, .60, .312); B(m, 'gap', .06, .05, -.3, .72, 1.30, .312)          # 地块缝里的黑
    for x0, x1, y0, y1, c, k in GRID: plot(m, r, x0, x1, y0, y1, c, k == 'dead')
    for x0, x1, y0, y1, c, k in GRID: fill(m, r, x0, x1, y0, y1, k)
    for x, y, w, d in ((-.42, .22, .05, .022), (-.03, .20, .05, .022), (.38, .20, .05, .022), (-.42, -.14, .05, .022), (-.03, -.16, .05, .022), (.38, -.14, .05, .022), (-.2, .40, .022, .05), (.18, .42, .022, .05), (-.2, .03, .022, .05), (.18, .03, .022, .05), (-.18, -.34, .022, .05), (.24, -.34, .022, .05), (.56, .04, .022, .05), (-.6, .03, .022, .05)): B(m, 'road', x, y, Z - .012, w, d, .015)          # 地块之间的桥
    spike(m, -.40, .43, .30, .95, 2.4, .034, 'stone', False); spike(m, .79, -.30, .26, .85, -.9, .030, 'stone', True); spike(m, -.80, .20, .25, .75, 3.3, .030, 'stone', False)
    ring(m, r)

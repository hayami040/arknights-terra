"""雷亚-伊比利亚（港都）：照 Avg_74_i11 搭。一条浮在水上的船，两头收尖、侧壁一格格竖肋；中间一座像收拢的帆的白塔，外圈弯臂起重机，西边水里几根金色方尖塔和一段高架；甲板上白平顶房顺着船身一排排，靠水边的不少是深灰四坡小尖顶。
模型进图时会转 13 度：观众在模型的南偏西 13 度，太阳在模型的北偏东 33 度。"""
from citykit import *
MAT = {'sail': ('#efebdf', .75, .15), 'sailw': ('#faf7ec', .7, .22), 'sail2': ('#d0cbbf', .8, .09), 'fold': ('#87847b', .85, .02), 'shell': ('#cdc1a8', .8, .09), 'low': ('#e8e3d6', .8, .09), 'lowd': ('#b5b0a5', .85, .03), 'sailrim': ('#fff9e8', .7, .30), 'gap': ('#2f3638', .95, 0),
       'white': ('#e2dcd8', .85, .03), 'cream': ('#e6e0d0', .85, .025), 'old': ('#c8c1b6', .9, .015), 'grey': ('#9d938c', .9, 0), 'lit': ('#f0ecda', .8, .01), 'roofg': ('#b9b6aa', .9, 0), 'roof': ('#d3cfc2', .9, 0), 'foot': ('#6f7358', .95, 0), 'stain': ('#aca79c', .95, 0),
       'slate': ('#4c5558', .75, 0), 'slate2': ('#5e676a', .75, 0), 'win': ('#474f52', .6, 0), 'dark': ('#262c2e', .95, 0),
       'deck': ('#6d6f68', .75, 0), 'deck2': ('#585b56', .8, 0), 'pave': ('#6e7673', .14, 0), 'water': ('#376065', .08, .01),
       'gold': ('#c0b47c', .6, .03), 'goldl': ('#e0d49a', .55, .10), 'goldd': ('#857a50', .7, .02), 'goldm': ('#978b5c', .7, .02), 'needle': ('#e6cf86', .5, .30),
       'steel': ('#7d7b6e', .7, 0), 'steell': ('#d3cfbd', .6, .01), 'steeld': ('#45473f', .85, 0), 'edge': ('#b3a56c', .6, .02), 'cable': ('#5b5648', .8, 0), 'cableg': ('#7f7450', .7, .02),
       'hull': ('#435359', .8, .01), 'hulll': ('#5b6b70', .8, .01), 'hulld': ('#161e22', .95, 0), 'algae': ('#5f6f50', .9, .01), 'salt': ('#c9ccc8', .9, 0), 'rust': ('#8a5a34', .9, 0),
       'wood': ('#54432f', .9, 0), 'brick': ('#8c7a68', .95, 0), 'bronze': ('#8f7547', .5, .01), 'glow': ('#ffc98a', .7, 1.2), 'fire': ('#d8a0d0', .7, 1.5)}
OUT = [(-.98, .10), (-.90, -.22), (-.55, -.46), (0, -.54), (.50, -.46), (.84, -.22), (1.06, .06), (.84, .30), (.45, .46), (-.10, .52), (-.62, .44), (-.90, .28)]
ZD = .115                                                                    # 甲板面
TX, TY = -.12, .10                                                           # 白塔
pi = math.pi; rad = math.radians

# ---------- 小工具 ----------
def inset(P, t):
    n = len(P); L = []; o = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y); L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k if abs(k) > 1e-6 else 0; o.append((x + a * s, y + b * s) if abs(k) > 1e-6 else (u, v))
    return o
def edges(P): return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def ring(m, k, P, t, z, h):
    I = inset(P, t); n = len(P)
    for i in range(n): j = (i + 1) % n; m.prism(k, [P[i], P[j], I[j], I[i]], z, z + h)
def along(p, q, sp, pad=0):
    """沿一条边等距的点：x, y, 朝向, 外法线"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, round((L - 2 * pad) / sp)); a = math.atan2(q[1] - p[1], q[0] - p[0])
    for i in range(n): t = (pad + (L - 2 * pad) * (i + .5) / n) / L; yield p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, a, (math.sin(a), -math.cos(a))
def dseg(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1))); return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)
wave = lambda x, y, s=0: .5 + .25 * (math.sin(x * 9 + y * 5 + s) + math.sin(y * 11 - x * 6 + s * 2.3))
def quad(m, k, x, y, z, w, h, n, e=.0008):
    """贴在墙上的一块：n 是墙的外法线"""
    x += n[0] * e; y += n[1] * e; tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
def archq(m, k, x, y, z, w, h, n, e=.001, s=5):
    """贴在墙上的一个拱洞"""
    x += n[0] * e; y += n[1] * e; tx, ty = -n[1], n[0]; P = [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(i * pi / s), h - w / 2 + w / 2 * math.sin(i * pi / s)) for i in range(s + 1)]; m.add(k, [(x + tx * u, y + ty * u, z + v) for u, v in P], [tuple(range(len(P)))])
def bar(m, k, p, q, w):
    """任意方向的一根细方杆"""
    d = [q[i] - p[i] for i in range(3)]; L = math.sqrt(sum(c * c for c in d)) or 1; d = [c / L for c in d]; u = (-d[1], d[0], 0) if abs(d[2]) < .95 else (1, 0, 0); l = math.sqrt(sum(c * c for c in u)); u = [c / l * w / 2 for c in u]; v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    V = [tuple(o[i] + a * u[i] + b * v[i] for i in range(3)) for o in (p, q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add(k, V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])
def hip(m, k, x, y, z, w, d, h, a=0, r=.0):
    """四坡尖顶；r 是屋脊长度占宽度的比例"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D = w / 2, d / 2; v = [T(-W, -D, z), T(W, -D, z), T(W, D, z), T(-W, D, z), T(-W * r, 0, z + h), T(W * r, 0, z + h)]; m.add(k, v, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)])

# ---------- 白塔 ----------
def leaf(m, r, az, prof, wid, twist, cup, pleat, th=.007, nu=10, k='sail', c=(TX, TY), pat=None):
    """一片帆：prof 是从上到下的 (半径, 高)，wid 是对应的宽；twist 让一边往外翘，cup 是中间往外鼓，pleat 是贝壳一样的放射褶；pat(行, 列) 给某几条换颜色"""
    n = len(prof); N = (math.cos(az), math.sin(az)); T = (-N[1], N[0]); O, I = [], []
    for i, ((R, z), w) in enumerate(zip(prof, wid)):
        t = twist * min(1, .35 + i / (n - 1)); ct, st = math.cos(t), math.sin(t)
        for j in range(nu + 1):
            u = 2 * j / nu - 1; b = cup * w * (1 - u * u) + pleat[i] * (.5 if j % 2 else -.5); s = u * w / 2; x = R + b + s * st; y = s * ct; O.append((c[0] + N[0] * x + T[0] * y, c[1] + N[1] * x + T[1] * y, z)); x -= th; I.append((c[0] + N[0] * x + T[0] * y, c[1] + N[1] * x + T[1] * y, z - th * .3))
    q = lambda i, j: i * (nu + 1) + j
    for i in range(n - 1):
        for j in range(nu): V = [O[q(i + 1, j)], O[q(i + 1, j + 1)], O[q(i, j + 1)], O[q(i, j)]]; m.add((pat and pat(i, j)) or k, V, [(0, 1, 2, 3)])
    m.add('fold', I, [(q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)) for i in range(n - 1) for j in range(nu)])
    for j, s in ((0, 1), (nu, -1)): V = [O[q(i, j)] for i in range(n)] + [I[q(i, j)] for i in range(n)]; m.add('sailrim', V, [(i, i + 1, n + i + 1, n + i)[::s] for i in range(n - 1)])
    V = [O[q(n - 1, j)] for j in range(nu + 1)] + [I[q(n - 1, j)] for j in range(nu + 1)]; m.add('sailrim', V, [(j + 1, j, nu + 1 + j, nu + 2 + j) for j in range(nu)])
def tower(m, r):
    c = (TX, TY); P = lambda R, n=16, a=0: poly(n, R, a, *c)
    for (R0, z0), (R1, z1) in zip(((.165, ZD), (.120, .22), (.085, .34), (.058, .46)), ((.120, .22), (.085, .34), (.058, .46), (.044, .57))): m.prism('gap', P(R0), z0, z1, R1 / R0)
    m.prism('deck2', P(.262, 28), ZD - .01, ZD + .006); m.prism('old', P(.240, 28), ZD, ZD + .015)
    for i in range(24):                                                       # 裙脚一圈矮拱廊
        a = i * pi / 12 + .05; x, y = c[0] + .232 * math.cos(a), c[1] + .232 * math.sin(a); m.box('cream', x, y, ZD, .020, .036, .036, a); m.box('slate', x, y, ZD + .036, .024, .040, .005, a); archq(m, 'dark', x + .010 * math.cos(a), y + .010 * math.sin(a), ZD + .004, .020, .026, (math.cos(a), math.sin(a))); m.prism('deck2', P(.226, 28), ZD, ZD + .018)
    for i in range(12):                                                       # 最里面一层直的长片，把缝垫住，只留窄缝
        a = rad(23) + i * pi / 6; leaf(m, r, a, [(.088, .40), (.118, .30), (.146, .21), (.178, .130)], [.040, .054, .056, .058], rad(12), .1, [0, .003, .004, .004], nu=4, k='sail2', pat=lambda i, j: 'fold' if j % 2 else None)
    lo = [(.094, .425), (.112, .395), (.134, .355), (.143, .320), (.146, .285), (.153, .240), (.168, .190), (.190, .150), (.208, .128)]; lw = [.026, .066, .100, .102, .088, .074, .068, .070, .054]
    for i in range(12):                                                       # 下层：肩膀鼓成圆的，往下收窄，再长长地垂到地、微微外翻
        e = r.uniform(.96, 1.05); f = r.choice((3, 4, 6)); g = r.randint(0, 2); leaf(m, r, rad(8) + i * pi / 6 + r.uniform(-.05, .05), [(R * e, z + (r.uniform(-.004, .004) if 0 < j < 8 else 0)) for j, (R, z) in enumerate(lo)], [w * r.uniform(.94, 1.05) for w in lw], rad(33), .15, [0, .004, .007, .005, .002, .001, .002, .004, .005], k=('low', 'low', 'sail2')[i % 3],
             pat=lambda i, j: 'fold' if j == f and i > 1 else 'lowd' if j in (f + 1, 8 + g) and i > 2 else None)
    up = [(.054, .565), (.061, .520), (.073, .470), (.092, .420), (.118, .378), (.146, .346), (.168, .326), (.182, .316), (.188, .312)]; uw = [.014, .021, .034, .056, .088, .108, .106, .086, .048]
    for i in range(8):                                                        # 上层：上头窄，下头张开成贝壳扇面往外翻，盖在下层上面，一片高一片低
        d = (.020, -.012)[i % 2] + r.uniform(-.006, .006); e = r.uniform(.96, 1.05); leaf(m, r, rad(-6) + i * pi / 4 + r.uniform(-.06, .06), [(R * (1 + (e - 1) * j / 8), z + d * j / 8) for j, (R, z) in enumerate(up)], uw, rad(36), .20, [0, .001, .002, .004, .007, .010, .012, .013, .012], k='sailw' if i % 2 else 'sail',
             pat=lambda i, j: 'shell' if i >= 4 and j % 2 else 'sail2' if j == 8 and i < 5 else 'fold' if j == 4 and i < 4 else None)
    for i in range(16): a = i * pi / 8 + .1; bar(m, 'cream' if i % 2 else 'sail2', (c[0] + .052 * math.cos(a), c[1] + .052 * math.sin(a), .565), (c[0] + .092 * math.cos(a), c[1] + .092 * math.sin(a), .36), .0085)       # 缝里露出来的一束直棱
    m.prism('dark', P(.056), .556, .568); m.prism('steeld', P(.074), .564, .573); m.prism('dark', P(.044), .57, .622)              # 腰上的机械
    for i in range(18):
        a = i * 2 * pi / 18; n = (math.cos(a), math.sin(a)); L = .106 if i % 3 == 0 else .090; bar(m, 'edge' if i % 6 == 0 else 'steeld', (c[0] + n[0] * .045, c[1] + n[1] * .045, .581), (c[0] + n[0] * L, c[1] + n[1] * L, .577), .0060)
    for i in range(8): a = rad(12) + i * pi / 4; m.box('cream' if i % 2 else 'steel', c[0] + .046 * math.cos(a), c[1] + .046 * math.sin(a), .578, .018, .021, .042 if i % 2 else .030, a)
    m.prism('steel', P(.050), .616, .623); m.prism('dark', P(.043), .623, .631)
    for z0, z1, R0, R1, n, k in ((.63, .765, .040, .031, 10, 'low'), (.765, .855, .027, .021, 8, 'sail'), (.855, .925, .017, .012, 6, 'low')):    # 细塔身三节，竖棱
        m.prism('grey', P(R0 * .9), z0, z1, R1 / R0)
        for i in range(n):
            a = rad(5) + i * 2 * pi / n; ca, sa = math.cos(a), math.sin(a); bar(m, k if i % 3 else 'sailw', (c[0] + R0 * ca, c[1] + R0 * sa, z0), (c[0] + R1 * ca, c[1] + R1 * sa, z1 + (.016 if i % 2 else 0)), .0125 if R0 > .025 else .0085)
        m.prism('old', P(R1 + .006), z1 - .006, z1 + .001)
    for i in range(6): a = rad(20) + i * pi / 3; leaf(m, r, a, [(.036, .785), (.043, .750), (.048, .705), (.046, .668)], [.008, .020, .026, .010], rad(18), .2, [0] * 4, nu=4, th=.005, k='sailw')
    for i in range(4): a = rad(30) + i * pi / 2; bar(m, 'edge', (c[0] + .015 * math.cos(a), c[1] + .015 * math.sin(a), .90), (c[0] + .013 * math.cos(a), c[1] + .013 * math.sin(a), .965 + .014 * (i % 2)), .0060)
    m.prism('needle', P(.0078, 6), .92, 1.23, .66)
    for i, d in enumerate((262, 273, 284, 297, 92, 104, 116, 80, 20, 350)):    # 斜缆：左右各一把，贴着裙边的轮廓走，正面不拉；上面几根短的到塔身
        a = rad(90 - d); n = (math.cos(a), math.sin(a)); bar(m, 'cable', (c[0] + n[0] * .104, c[1] + n[1] * .104, .576), (c[0] + n[0] * .256, c[1] + n[1] * .256, ZD), .0040)
        if i % 4 < 2: bar(m, 'cable', (c[0] + n[0] * .022, c[1] + n[1] * .022, .84), (c[0] + n[0] * .102, c[1] + n[1] * .102, .580), .0035)

# ---------- 起重机 ----------
def crane(m, r, x, y, ang, L, el, w=.062, D=.078, pier=(.13, .10), zt=.13, cables=5, drop=.0):
    """弯臂起重机：厚墩子、一根厚方梁斜着升起来（上缘直，下缘一道鼓肚子的桁架），头上一团滑轮，垂一排缆"""
    ca, sa = math.cos(ang), math.sin(ang); E = rad(el); ce, se = math.cos(E), math.sin(E); z0 = zt
    T = lambda s, e, t: (x + ca * (s * ce - e * se) - sa * t, y + sa * (s * ce - e * se) + ca * t, z0 + s * se + e * ce)
    def seg(k, s0, s1, a0, b0, a1, b1, t0, t1): V = [T(s0, a0, t0), T(s1, a1, t0), T(s1, a1, t1), T(s0, a0, t1), T(s0, b0, t0), T(s1, b1, t0), T(s1, b1, t1), T(s0, b0, t1)]; m.add(k, V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)])
    pw, ph = pier; m.box('grey', x, y, -.3, pw * 1.12, pw * .96, .3 + ZD + .012, ang); m.box('cream', x, y, ZD, pw, pw * .84, ph * .55, ang, .94); m.box('lit', x, y, ZD + ph * .55, pw * .98, pw * .82, .006, ang)          # 墩子
    for s in (-1, 1): m.box('old', x - sa * s * w * .72, y + ca * s * w * .72, ZD + .01, pw * .62, w * .36, ph + .02, ang, .8); m.box('lit', x - sa * s * w * .72, y + ca * s * w * .72, ZD + ph + .03, pw * .5, w * .38, .004, ang)
    U, B = D * .5, -D * .5; b = L * .84
    seg('steel', -.02, b, B * .55, U, B * .15, U, -w * .42, w * .42)                                          # 上半：实心箱梁
    seg('steell', -.03, b + .012, U, U + .010, U, U + .010, -w * .5, w * .5)                                    # 上缘一块直的亮面板，两侧起边
    for s in (-1, 1): seg('edge', -.03, b + .012, U + .010, U + .018, U + .010, U + .017, s * w * .5 - (.007 if s > 0 else 0), s * w * .5 + (.007 if s < 0 else 0))
    seg('steel', 0, b, U + .0102, U + .0112, U + .0102, U + .0112, -w * .30, w * .30)
    for i in range(1, 6): seg('steel', b * i / 6, b * i / 6 + .004, U + .0104, U + .0118, U + .0104, U + .0118, -w * .42, w * .42)
    seg('steeld', -.02, L * .40, B * 1.0, B * .5, B * 1.35, B * .3, -w * .34, w * .34)                            # 根部下面一块实的
    C = [(0, B * 1.15), (L * .18, B * 1.5), (L * .40, B * 1.72), (L * .60, B * 1.45), (L * .78, B * 1.05), (b, B * .72)]    # 下弦
    for (s0, e0), (s1, e1) in zip(C, C[1:]):
        for t in (-1, 1): seg('steel', s0, s1, e0, e0 + .010, e1, e1 + .010, t * w * .40 - .005, t * w * .40 + .005)
        seg('steeld', s0, s1, e0 + .010, e0 + .013, e1 + .010, e1 + .013, -w * .3, w * .3)
    low = lambda s: next(e0 + (e1 - e0) * (s - s0) / (s1 - s0) for (s0, e0), (s1, e1) in zip(C, C[1:]) if s <= s1 + 1e-9); k = max(5, round(L / .075))
    for i in range(k):                                                        # 桁架的斜杆
        s0, s1 = b * i / k, b * (i + 1) / k; sm = (s0 + s1) / 2
        for t in (-1, 1): bar(m, 'edge' if i % 3 == 1 else 'steel', T(s0, B * .3, t * w * .41), T(sm, low(sm), t * w * .41), .0075); bar(m, 'steel', T(sm, low(sm), t * w * .41), T(s1, B * .3, t * w * .41), .0075)
    for i in range(3): s = L * (.30 + .13 * i); [quad(m, 'win', *T(s, D * .12, t * w * .42), .016, .012, (-sa * t, ca * t)) for t in (-1, 1)]
    sb = b; h0 = T(sb, 0, 0); H = E - rad(30); ch, sh = math.cos(H), math.sin(H); F = L * .17                          # 头部：往下弯一截
    T2 = lambda s, e, t: (h0[0] + ca * (s * ch - e * sh) - sa * t, h0[1] + sa * (s * ch - e * sh) + ca * t, h0[2] + s * sh + e * ch)
    def seg2(k, s0, s1, a0, b0, a1, b1, t): V = [T2(s0, a0, -t), T2(s1, a1, -t), T2(s1, a1, t), T2(s0, a0, t), T2(s0, b0, -t), T2(s1, b1, -t), T2(s1, b1, t), T2(s0, b0, t)]; m.add(k, V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)])
    seg2('steel', -.02, F, B * .7, U * .9, B * .25, U * .55, w * .40); seg2('steell', -.012, F * .86, U * .9, U * .9 + .008, U * .6, U * .6 + .008, w * .46); [seg2('steel', F * q, F * q + .004, U * (.9 - .3 * q / .86) + .008, U * (.9 - .3 * q / .86) + .0095, U * (.9 - .3 * q / .86) + .008, U * (.9 - .3 * q / .86) + .0095, w * .47) for q in (.24, .56)]; seg2('steeld', F * .3, F * 1.05, B * .9, B * .2, B * .6, B * .1, w * .30)
    seg2('steeld', F * .80, F * 1.32, B * .50, U * .20, B * .34, U * .10, w * .34); seg2('steel', F * .98, F * 1.14, U * .10, U * .52, U * .10, U * .44, w * .22)
    for s, e, R in ((F * .88, U * .34, .016), (F * 1.14, .000, .019), (F * 1.36, -.004, .015)):                          # 滑轮：一团，大小不一
        V = [T2(s + R * math.cos(i * pi / 5), e + R * math.sin(i * pi / 5), t) for t in (-w * .44, w * .44) for i in range(10)]; m.add('steel', V, [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)]); m.add('edge', V, [tuple(range(10))[::-1], tuple(range(10, 20))])
        V = [T2(s + R * .5 * math.cos(i * pi / 3), e + R * .5 * math.sin(i * pi / 3), t) for t in (-w * .47, w * .47) for i in range(6)]; m.add('steeld', V, [tuple(range(6))[::-1], tuple(range(6, 12))])
    for t in (-1, 1): bar(m, 'steeld', T2(F * 1.2, .020, t * w * .36), T2(F * 1.62, .026, t * w * .36), .0055); bar(m, 'steeld', T2(F * 1.62, .026, t * w * .36), T2(F * 1.56, -.012, t * w * .36), .0055)
    for s in (F * .92, F * 1.24): bar(m, 'edge', T2(s, .020, 0), T2(s + .006, .046, 0), .0055)
    for i in range(cables):                                                   # 一排直缆，长短不齐，头上坠一小块
        t = (i % 2 - .5) * w * .12; p = T2(F * (.92 + .60 * i / (cables - 1)), -.018, t); q = drop + r.choice((0, .015, .04, .09)); m.box('cableg', p[0], p[1], q, .0044, .0044, p[2] - q, ang)
        if q > drop + .03: m.box('steeld', p[0], p[1], q - .012, .010, .009, .014, ang)
    for t in (-1, 1): bar(m, 'cable', T(L * .34, B * .4, t * w * .38), (x - ca * pw * .75 - sa * t * w * .5, y - sa * pw * .75 + ca * t * w * .5, ZD + .01), .006)        # 后拉杆

# ---------- 方尖塔、高架 ----------
def obelisk(m, r, x, y, h, w=.074, a=rad(-45 - 13), band=None):
    """金色方尖塔：方的，一个角朝着观众，两面一明一暗；顶是平的小截面"""
    ca, sa = math.cos(a), math.sin(a); R = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v); tp = .36; hw = w / 2
    m.box('grey', x, y, -.3, w * 1.18, w * 1.18, .325, a); m.box('algae', x, y, -.3, w * 1.22, w * 1.22, .305, a)
    P = lambda f, z, e=0: [(*R(i * (hw * (1 - (1 - tp) * f) + e), j * (hw * (1 - (1 - tp) * f) + e)), z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def body(f0, f1, z0, z1, e, k):
        V = P(f0, z0, e) + P(f1, z1, e)
        for i, q in enumerate(((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))): m.add(k[i], [V[c] for c in q], [(0, 1, 2, 3)])
        m.add(k[4], V[4:], [(0, 1, 2, 3)])
    z0 = .02; Z = lambda f: z0 + (h - z0) * f; F = []                                             # 面的次序：0 是本地南（转过后朝西南偏南），1 是本地东
    for i in range(4): b = a - pi / 2 + i * pi / 2; F.append('goldl' if math.cos(b - rad(-50)) > .5 else 'gold' if math.cos(b - rad(57)) > .3 else 'goldd')
    body(0, 1, z0, h, 0, F + ['goldl'])
    if band: body(band, band + .055, Z(band), Z(band + .055), .0045, ['goldd', 'gold', 'gold', 'goldd', 'goldl'])
    for i in range(4):                                                        # 竖着的旧痕
        for _ in range(4):
            f0 = r.uniform(.02, .55); f1 = f0 + r.uniform(.12, .35); u = r.uniform(-.7, .7); q = lambda f: hw * (1 - (1 - tp) * f); g = [(u, f0), (u + .13, f0), (u + .13, f1), (u, f1)]; b = a + i * pi / 2; c_, s_ = math.cos(b), math.sin(b)
            m.add({'goldl': 'gold', 'gold': 'goldm', 'goldd': 'goldm'}[F[i]], [(x + c_ * t * q(f) + s_ * (q(f) + .0009), y + s_ * t * q(f) - c_ * (q(f) + .0009), Z(f)) for t, f in g], [(0, 1, 2, 3)])
def viaduct(m, pts, z, zb, w=.05, bay=.10, col=None, k='old', kt='lit', rail=True):
    """一段拱高架：pts 是中线，z 是桥面高，zb 是柱脚；一跨一个拱，圆柱子撑着"""
    S = [0]
    for p, q in zip(pts, pts[1:]): S.append(S[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    L = S[-1]; n = max(1, round(L / bay)); st = 6
    def at(s):
        s = max(0, min(L, s)); i = next(i for i in range(len(pts) - 1) if s <= S[i + 1] + 1e-9); f = (s - S[i]) / (S[i + 1] - S[i]); p, q = pts[i], pts[i + 1]; return p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, math.atan2(q[1] - p[1], q[0] - p[0])
    B = L / n; rise = B * .42; cr = col or w * .30
    for i in range(n * st):
        s0, s1 = L * i / (n * st), L * (i + 1) / (n * st); u = ((i % st) + .5) / st * 2 - 1; za = z - .026 - rise * (1 - math.sqrt(max(0, 1 - (u * .96) ** 2))); (x0, y0, a), (x1, y1, _) = at(s0), at(s1); ext = .001
        m.beam(k, (x0, y0, za), (x1, y1, za), w * .86, z - za); m.beam('deck', (x0, y0, z), (x1, y1, z), w * .92, .003)
        for t in (-1, 1): ox, oy = -math.sin(a) * t * w * .5, math.cos(a) * t * w * .5; m.beam(k, (x0 + ox, y0 + oy, z - .010), (x1 + ox, y1 + oy, z - .010), .010, .012); rail and m.beam(kt, (x0 + ox, y0 + oy, z + .015), (x1 + ox, y1 + oy, z + .015), .008, .0055)
    if rail:
        for i in range(int(L / .0145)): x, y, a = at((i + .5) * .0145); [m.box(kt, x - math.sin(a) * t * w * .5, y + math.cos(a) * t * w * .5, z, .0055, .0055, .017, a) for t in (-1, 1)]
    for i in range(n + 1):
        x, y, a = at(L * i / n); m.prism(k, poly(8, cr, a, x, y), zb, z - .02 - rise * .5); m.box(k, x, y, z - .032 - rise * .78, cr * 2.5, w * .9, rise * .5, a); m.prism('grey', poly(8, cr * 1.35, a, x, y), zb, zb + .024 if zb > 0 else .02)

# ---------- 大楼 ----------
def rrect(x, y, w, d, R, a=0, s=4):
    ca, sa = math.cos(a), math.sin(a); o = []
    for cx, cy, b in ((w / 2 - R, -d / 2 + R, -pi / 2), (w / 2 - R, d / 2 - R, 0), (-w / 2 + R, d / 2 - R, pi / 2), (-w / 2 + R, -d / 2 + R, pi)): o += [(cx + R * math.cos(b + i * pi / 2 / s), cy + R * math.sin(b + i * pi / 2 / s)) for i in range(s + 1)]
    return [(x + ca * u - sa * v, y + sa * u + ca * v) for u, v in o]
def flute(m, r, P, z0, z1, sp=.0165, rk='cream', wk='grey', rw=.010, dep=.007, tall=.3):
    """一圈竖凹槽：深一档的墙，外面一根根竖棱；有几根冒出墙头"""
    m.prism(wk, P, z0, z1 - .004); per = [(p, q, math.hypot(q[0] - p[0], q[1] - p[1])) for p, q in edges(P)]; L = sum(e[2] for e in per); n = round(L / sp); i = 0; acc = 0
    for p, q, l in per:
        a = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = math.sin(a), -math.cos(a)
        while i < n and (i + .5) * L / n <= acc + l:
            t = ((i + .5) * L / n - acc) / l; h = z1 - (.008 if r.random() < tall else 0); m.box(rk if i % 7 else 'white', p[0] + (q[0] - p[0]) * t + nx * dep * .4, p[1] + (q[1] - p[1]) * t + ny * dep * .4, z0, rw, dep * 1.4, h - z0, a); i += 1
        acc += l
    O = inset(P, -.006); m.prism(wk, O, z1 - .012, z1 - .006); ring(m, 'lit', O, .010, z1 - .006, .010); m.prism('roofg', inset(P, .003), z1 - .004, z1 + .001)
def colonnade(m, x, y, z, w, d, h, a, n, lit=None, r=None):
    """压着深色平檐的一排柱子，柱子后面是暗的"""
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v); m.box('dark', *T(0, d * .18), z, w * .94, d * .5, h, a)
    for i in range(n): m.box('cream', *T(((i + .5) / n - .5) * w * .97, -d * .38), z, .010, .010, h, a)
    m.box('slate', x, y, z + h, w * 1.03, d * 1.06, .007, a); m.box('slate2', x, y, z + h + .007, w * 1.07, d * 1.12, .004, a)
    if lit:
        for i in lit: quad(m, 'glow', *T(((i + 1) / n - .5) * w * .97, -d * .08), z + .003, .011, h * .55, (sa, -ca))
def grand(m, r, x, y, w, d, h, a, tiers=3, R=.03, front=True, n=9):
    """圆角竖凹槽的大楼，一级级往上收，前面一圈柱廊"""
    m.prism('foot', rrect(x, y, w * 1.03, d * 1.03, R, a), ZD - .01, ZD + .008); z = ZD; W, D = w, d; ca, sa = math.cos(a), math.sin(a)
    for i in range(tiers): z1 = ZD + h * (.52, .80, 1.)[i] if tiers == 3 else ZD + h * (.66, 1.)[i] if tiers == 2 else ZD + h; flute(m, r, rrect(x - sa * (d - D) * .28, y + ca * (d - D) * .28, W, D, min(R, D * .4) * (1 - .12 * i), a), z, z1, rk='cream' if i % 2 == 0 else 'white'); z = z1; W *= .74; D *= .72
    if front: colonnade(m, x + sa * (d / 2 + .018), y - ca * (d / 2 + .018), ZD, w * .98, .040, .040, a, n)
def palace(m, r, x, y, a=0):
    """广场北面台阶上的宫殿：中间一座高，两边矮一截的圆角楼，前面柱廊，再下来是台基和大台阶"""
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v); zb = ZD + .030
    m.box('old', *T(0, 0), ZD - .01, .235, .150, .040, a); m.box('lit', *T(0, 0), zb - .001, .239, .154, .004, a); zb += .003
    for u, w, d, h, R in ((-.062, .078, .074, .125, .022), (.066, .092, .078, .105, .030), (0, .086, .094, .175, .020)): flute(m, r, rrect(*T(u, .022), w, d, R, a), zb, zb + h, rk='cream')
    flute(m, r, rrect(*T(0, .030), .056, .058, .014, a), zb + .17, zb + .205); m.box('slate2', *T(0, -.026), zb + .055, .030, .002, .085, a)
    quad(m, 'win', *T(0, -.0255), zb + .058, .026, .090, (sa, -ca), .004)
    colonnade(m, *T(0, -.040), zb, .104, .036, .042, a, 7, (2, 3)); colonnade(m, *T(.072, -.030), zb, .072, .022, .030, a, 6)
    for i in range(6): m.box('lit' if i % 2 else 'old', *T(-.005, -.080 - i * .0085), ZD - .01, .086, .012, .040 - i * .006, a)                       # 大台阶
    for s in (-1, 1): m.box('cream', *T(-.005 + s * .050, -.098), ZD - .01, .014, .052, .034, a)
    for i in range(14): u = -.110 + i * .0168; abs(u + .005) > .056 and m.box('lit', *T(u, -.071), zb, .010, .009, .012, a)
def blades(m, r, p, q, h0, h1, w=.0165, th=.0085, rows=2, flip=1, gap=.017):
    """一排排高低错落的白竖板，顶上斜切一角"""
    for k in range(rows):
        for i, (x, y, a, n) in enumerate(along(p, q, w)):
            f = .62 + .38 * math.sin(i * 1.9 + k * 2) * .5 + r.uniform(-.12, .22); h = (h0, h1)[min(k, 1)] * f + (k * .012); o = -k * gap; x += n[0] * o * flip; y += n[1] * o * flip; ca, sa = math.cos(a), math.sin(a); W, D = w * .42, th * .5 + .003 * (i % 2); c = r.choice((.5, .7, 1.)) * w * (1 if r.random() < .7 else -1); z = ZD
            t = (z + h - max(c, 0), z + h + min(c, 0)); V = [(x + ca * u - sa * v, y + sa * u + ca * v, zz) for zz_, (u, v) in ((0, (-W, -D)), (0, (W, -D)), (0, (W, D)), (0, (-W, D))) for zz in (z - .01,)] + [(x + ca * u - sa * v, y + sa * u + ca * v, zz) for u, v, zz in ((-W, -D, t[0]), (W, -D, t[1]), (W, D, t[1]), (-W, D, t[0]))]
            m.add(('white', 'cream', 'old')[(i * 7 + k) % 3], V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); m.add('lit', V[4:], [(0, 1, 2, 3)])
            if k == 0: m.box('foot', x, y, z - .01, w * .9, th * 1.06, .017, a)

# ---------- 民居 ----------
def windows(m, r, x, y, z, w, d, h, a, lit, dens=.75):
    ca, sa = math.cos(a), math.sin(a); fl = max(1, int((h - .008) / .021))
    for (nx, ny), W, D in (((sa, -ca), w, d), ((-ca, -sa), d, w)):
        c = max(1, int(W / .0145))
        for f in range(fl):
            for i in range(c):
                if r.random() < dens: s = ((i + .5) / c - .5) * W * .92; g = r.random() < lit; quad(m, 'glow' if g else 'win', x + nx * D / 2 - ny * s, y + ny * D / 2 + nx * s, z + .010 + f * .021, .0062, .0095, (nx, ny))
def house(m, r, x, y, z, w, d, h, a, kind, lit=.012):
    k = r.choices(('white', 'cream', 'old'), (5, 4, 2))[0]; ca, sa = math.cos(a), math.sin(a); T = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    m.box(k, x, y, z - .02, w, d, h + .02, a); m.box('foot', x, y, z - .02, w + .003, d + .003, .028, a); windows(m, r, x, y, z, w, d, h, a, lit, .62 if h < .07 else .40 if h < .10 else .24)
    if r.random() < .35: s = r.uniform(-.35, .35) * w; quad(m, 'stain', *T(s, -d / 2), z + h * .35, .007, h * .62, (sa, -ca), .0005)
    if kind == 'hip': m.box(k, x, y, z + h, w * 1.02, d * 1.02, .003, a); hip(m, r.choice(('slate', 'slate', 'slate2')), x, y, z + h + .002, w * 1.14, d * 1.14, min(w, d) * r.uniform(.52, .75), a, max(0, 1 - d / w) * .9 if w > d else 0)
    else:
        m.box('roof', x, y, z + h - .001, w * .98, d * .98, .0015, a); t = .0055                              # 一圈矮女儿墙
        for u, v, W, D in ((0, -d / 2 + t / 2, w, t), (0, d / 2 - t / 2, w, t), (-w / 2 + t / 2, 0, t, d - t), (w / 2 - t / 2, 0, t, d - t)): m.box('lit', *T(u, v), z + h, W, D, .0034, a)
        if kind == 'stack': W, D, H = w * r.uniform(.42, .6), d * r.uniform(.5, .62), r.uniform(.018, .034); q = T(r.choice((-1, 1)) * (w - W) * .42, (d - D) * .36); m.box(k, *q, z + h, W, D, H, a); m.box('lit', *q, z + h + H, W * 1.06, D * 1.06, .004, a)
        elif kind == 'box': q = T(r.uniform(-.2, .2) * w, d * .1); m.box('grey', *q, z + h, .013, .012, .012, a)
DONE = []
def fill(m, r, P, a, free, size=.035, h0=.056, lane=.012, street=.022, hipp=.12, dens=.97, tallp=.05, z=ZD, lit=.007, tight=.50):
    """顺着街巷排房子：两排背靠背，隔一条巷；每隔几户断一条窄缝"""
    ca, sa = math.cos(a), math.sin(a); U = [x * ca + y * sa for x, y in P]; V = [-x * sa + y * ca for x, y in P]; v = min(V) + size * .5; row = 0; old = list(DONE)
    while v < max(V):
        u = min(U) + r.uniform(0, size * .6); run = 0
        while u < max(U):
            w = size * r.choice((.62, .75, .9, 1, 1.15, 1.45)); d = size * r.uniform(.80, .96); c = u + w / 2; dv = r.uniform(-.06, .06) * size; x, y = c * ca - (v + dv) * sa, c * sa + (v + dv) * ca; u += w + .003; run += w
            if run > .15: u += street * .6; run = 0
            if not all(inside((x + i * w * .5 * ca - j * d * .5 * sa, y + i * w * .5 * sa + j * d * .5 * ca), P) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))) or r.random() > dens: continue
            if not free(x, y, max(w, d) * .52) or any(abs(x - X) + abs(y - Y) < .12 and math.hypot(x - X, y - Y) < (max(w, d) + e) * tight for X, Y, e in old): continue
            DONE.append((x, y, max(w, d)))
            q = wave(x, y); h = h0 * (.62 + .62 * q) * r.uniform(.72, 1.35); t = r.random()
            if t < tallp: w = min(w, size * .72); d = w; h = h0 * r.uniform(1.9, 2.4); kind = 'hip'
            else: kind = r.choices(('hip', 'stack', 'box', 'flat'), (hipp, .20, .22, .46))[0]
            if w > size * 1.3 and kind != 'hip': h *= 1.15
            house(m, r, x, y, z, w, d, h, a, kind, lit)
        row += 1; v += size * .96 + (0 if row % 2 else lane) + (street - lane if row % 4 == 0 else 0)

# ---------- 船身 ----------
QY = ((1, .60, .86, 3), (2, .16, .40, 4), (2, .62, .76, 2), (3, .17, .35, 3), (3, .52, .78, 4), (4, .08, .30, 3))                 # 哪条边、从几成到几成、几户
def hull(m, r):
    I = inset(OUT, .030); m.prism('hull', I, -.3, ZD - .012); m.prism('deck', inset(OUT, .020), ZD - .020, ZD); ring(m, 'hulll', inset(OUT, .012), .02, ZD - .026, .020)
    for ei, (p, q) in enumerate(edges(OUT)):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); see = (p[1] - q[1]) * 0 + (q[0] - p[0]) > -.02 or q[1] < p[1]
        for i, (x, y, a, n) in enumerate(along(p, q, .056, .012)):
            o = lambda e: (x + n[0] * e, y + n[1] * e); t = (math.cos(a), math.sin(a)); w = (L - .024) / max(1, round((L - .024) / .056))
            tt = ((i * w) + .012) / L; busy = any(e == ei and t0 - .01 < tt < t1 + .01 for e, t0, t1, _ in QY)
            if not busy: m.box('hulll', x - t[0] * w / 2 - n[0] * .018, y - t[1] * w / 2 - n[1] * .018, -.3, .0135, .036, .3 + ZD - .010, a)        # 竖肋
            if not see: continue
            archq(m, 'hulll', *o(-.030), .010, w - .017, .058, n, .0008); archq(m, 'hulld', *o(-.030), .012, w - .028, .049, n, .0016)                                                                 # 拱形凹槽
            if r.random() < .22: quad(m, 'rust', *o(-.030), .012, (w - .028) * .9, r.uniform(.018, .034), n, .0024)
            m.box('hulll', *o(-.026), .082, w, .012, .008, a); m.box('algae', *o(-.022), -.3, w * 1.0, .018, .306, a)
            if r.random() < .6: m.box('salt', *o(-.018), -.02, w * r.uniform(.4, 1), .014, .028 + r.uniform(0, .006), a)
    for p, q in edges(inset(OUT, .016)):                                      # 船舷：矮墙，一段一段，墙头亮
        for x, y, a, n in along(p, q, .075, .004): L = math.hypot(q[0] - p[0], q[1] - p[1]) - .008; w = L / max(1, round(L / .075)); m.box('old', x, y, ZD - .004, w * .90, .011, .017, a); m.box('lit', x, y, ZD + .013, w * .92, .013, .0035, a)
    for x, y, a, w, d, h in ((-.716, -.297, rad(-34.5), .125, .075, .165), (.660, -.297, rad(35), .125, .075, .165), (-.741, .322, rad(30 + 180), .12, .07, .15)):          # 前后各一段方墩子（两栖城市草图）
        n = (math.sin(a), -math.cos(a)); m.box('hull', x, y, -.3, w, d, .3 + h - .02, a); m.box('hulll', x, y, h - .02, w * 1.05, d * 1.08, .010, a); m.box('deck', x, y, h - .010, w * .96, d * .94, .002, a)
        for i in range(5): u = (i / 4 - .5) * w * .94; m.box('hulll', x + math.cos(a) * u + n[0] * d * .5, y + math.sin(a) * u + n[1] * d * .5, -.3, .010, .012, .3 + h - .022, a)
        for i in range(4): u = ((i + .5) / 4 - .5) * w * .94; archq(m, 'hulld', x + math.cos(a) * u + n[0] * d * .5, y + math.sin(a) * u + n[1] * d * .5, .055, .018, .062, n); quad(m, 'algae', x + math.cos(a) * u + n[0] * d * .5, y + math.sin(a) * u + n[1] * d * .5, -.05, .024, .068, n, .002)
        m.box('salt', x + n[0] * d * .5, y + n[1] * d * .5, -.02, w * .9, .012, .026, a); x > 0 or (m.box('white', x - n[0] * .01, y - n[1] * .01, h - .008, w * .42, d * .5, .034, a), hip(m, 'slate', x - n[0] * .01, y - n[1] * .01, h + .026, w * .48, d * .62, .022, a, .4), windows(m, r, x - n[0] * .01, y - n[1] * .01, h - .008, w * .42, d * .5, .034, a, 0))
    B = [(.815, -.205), (1.048, .06), (.80, .295), (.855, .06)]; m.prism('hulll', B, ZD - .02, ZD + .020); m.prism('deck', inset(B, .012), ZD, ZD + .022)       # 船头抬高一截
    m.prism('hulll', [(.985, .005), (1.058, .06), (.985, .110)], -.3, ZD + .040, .99); ring(m, 'lit', [(.985, .005), (1.058, .06), (.985, .110)], .010, ZD + .038, .008); m.prism('deck2', [(.992, .018), (1.046, .06), (.992, .098)], ZD + .038, ZD + .042); ring(m, 'white', B, .012, ZD + .018, .018); ring(m, 'lit', B, .013, ZD + .036, .004)
    S = [(-.965, .10), (-.875, -.18), (-.84, .10), (-.875, .24)]; m.prism('hulll', S, ZD - .02, ZD + .018); m.prism('deck2', inset(S, .010), ZD, ZD + .020)

# ---------- 工地 ----------
def scaffold(m, x, y, z, w, d, h, a, s=.021):
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v, t: (x + ca * u - sa * v, y + sa * u + ca * v, t); n = max(2, round(w / s)); k = max(2, round(h / s))
    for v in (-d / 2, d / 2):
        for i in range(n + 1): m.box('wood', *T((i / n - .5) * w, v, 0)[:2], z, .0048, .0048, h * (1 if i % 2 else 1.06), a)
        for j in range(1, k + 1): m.beam('wood', T(-w / 2, v, z + h * j / k - .003), T(w / 2, v, z + h * j / k - .003), .0045, .0045)
    for j in range(1, k + 1): m.box('brick', x, y, z + h * j / k - .002, w, d * .8, .0022, a) if j % 2 else None
    for i in range(0, n, 2): bar(m, 'wood', T((i / n - .5) * w, -d / 2, z), T(((i + 1) / n - .5) * w, -d / 2, z + h / k), .0042)
def rubble(m, r, x, y, n=14, R=.03):
    for _ in range(n): a = r.uniform(0, 6.3); q = R * math.sqrt(r.random()); m.box(r.choice(('brick', 'old', 'grey', 'white')), x + q * math.cos(a), y + q * math.sin(a) * .7, ZD, r.uniform(.009, .017), r.uniform(.008, .013), max(.006, .024 * (1 - q / R)), r.choice((0, .1, .2)))
def factory(m, r, x, y, w, d, h, a, n):
    """停工的厂房：锯齿屋顶，陡的一面朝北开天窗"""
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v, t: (x + ca * u - sa * v, y + sa * u + ca * v, t); m.box('brick', x, y, ZD - .01, w, d, h + .01, a); m.box('foot', x, y, ZD - .01, w + .003, d + .003, .020, a); windows(m, r, x, y, ZD, w, d, h, a, 0, .8)
    for i in range(n): u0, u1 = (i / n - .5) * w, ((i + 1) / n - .5) * w; q = h * .42; V = [T(u0, -d / 2, ZD + h), T(u1, -d / 2, ZD + h), T(u1, d / 2, ZD + h), T(u0, d / 2, ZD + h), T(u1 - (u1 - u0) * .12, -d / 2, ZD + h + q), T(u1 - (u1 - u0) * .12, d / 2, ZD + h + q)]; m.add('roofg', V, [(0, 4, 5, 3)]); m.add('win', V, [(1, 2, 5, 4)]); m.add('brick', V, [(0, 1, 4), (2, 3, 5)])
def chimney(m, x, y, h, R=.015): m.prism('brick', poly(8, R, 0, x, y), ZD, ZD + h, .68); m.prism('lit', poly(8, R * .82, 0, x, y), ZD + h - .008, ZD + h); m.prism('dark', poly(8, R * .5, 0, x, y), ZD + h, ZD + h + .001); m.prism('rust', poly(8, R * .88, 0, x, y), ZD + h * .62, ZD + h * .66)
def sentry(m, x, y, z=ZD):
    m.prism('steeld', poly(6, .024, .3, x, y), z, z + .010); m.prism('slate', poly(6, .015, .3, x, y), z + .010, z + .020); m.prism('fire', poly(6, .0085, 0, x, y), z + .020, z + .031, .4)

def quay(m, r, p, q, t0, t1, n, base=.0):
    """贴着船身、站在水线上的一小排房子：从水里直接立起来，顶多半是四坡小尖顶"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = math.sin(a), -math.cos(a); at = lambda t, e: (p[0] + (q[0] - p[0]) * t + nx * e, p[1] + (q[1] - p[1]) * t + ny * e); W = (t1 - t0) * L
    m.box('grey', *at((t0 + t1) / 2, -.020), -.3, W * 1.08, .040, .314, a); m.box('salt', *at((t0 + t1) / 2, -.018), -.3, W * 1.10, .040, .305, a)
    ws = [r.choice((.7, .9, 1.1, 1.4)) for _ in range(n)]; k = W / sum(ws); u = 0
    for i, w in enumerate(ws): c = u + w * k / 2; u += w * k; h = r.choice((.080, .098, .118, .142)) ; house(m, r, *at(t0 + c / L, -.021), .016, w * k - .003, .034, h, a, 'hip' if r.random() < .62 else 'flat', .07)

# ---------- 总装 ----------
CR = [(.765, .245, 155.5, .80, 49, dict(w=.076, D=.100, pier=(.14, .11), drop=.12)), (.765, -.135, 178, .48, 48, dict(w=.062, D=.082, pier=(.12, .09), drop=.14)), (.850, .105, 14, .50, 44, dict(w=.062, D=.082)), (-.34, .425, 166, .60, 46, dict(w=.066, D=.086, drop=.10)),
      (.40, .412, 172, .40, 38, dict(w=.052, D=.066, pier=(.10, .08), drop=.14)), (-.675, .300, 191, .40, 50, dict(w=.052, D=.066, pier=(.10, .08), drop=.02)), (.650, -.287, -28, .30, 52, dict(w=.044, D=.056, pier=(.085, .06), zt=.19))]
OB = [(-.943, .052, .47, .068, None), (-.826, -.252, .66, .078, .42), (-.556, -.436, .71, .078, .46), (.938, .188, .45, .060, .5), (.527, -.438, .33, .052, None)]
FL = [(-.850, -.190), (-.570, -.390), (-.395, -.425), (-.300, -.438), (-.292, -.398), (-.385, -.380), (-.372, -.300), (-.300, -.312), (-.292, -.278), (-.362, -.262), (-.350, -.190), (-.425, -.170), (-.415, -.080), (-.500, -.060), (-.640, -.060), (-.640, -.010), (-.700, -.005), (-.700, -.055), (-.850, -.060)]                          # 泡在水里的那一角
ARC = [(.05, .44), (.17, .418), (.29, .378), (.40, .325), (.51, .262), (.62, .190), (.71, .125), (.785, .080)]
def build(m):
    r = random.Random(74); DONE.clear(); hull(m, r); tower(m, r)
    for x, y, a, L, el, kw in CR: crane(m, r, x, y, rad(a), L, el, **kw)
    for x, y, h, w, b in (OB): obelisk(m, r, x, y, h, w, band=b)
    viaduct(m, [(-.945, .015), (-.905, -.12), (-.850, -.225)], .245, -.3, .048, .125, .018, 'grey', 'old')
    viaduct(m, ARC, .235, ZD, .052, .092, .014)
    m.prism('water', FL, ZD, ZD + .0015); [m.beam('old', (*p, ZD - .001), (*q, ZD - .001), .007, .005) for p, q in edges(FL)]
    PX, PY = .165, -.180; m.box('pave', PX, PY, ZD, .250, .165, .003); [m.box('deck2', PX, PY + s * .084, ZD, .256, .006, .006) for s in (-1, 1)]                # 广场和铜像
    m.box('dark', PX - .02, PY - .01, ZD, .040, .040, .008); m.box('slate', PX - .02, PY - .01, ZD + .008, .026, .026, .030, 0, .85); m.box('bronze', PX - .02, PY - .01, ZD + .038, .010, .009, .022, 0, .9); m.box('bronze', PX - .017, PY - .01, ZD + .058, .007, .006, .014, 0, .6)
    palace(m, r, .235, .030); grand(m, r, .475, .015, .115, .100, .240, rad(4), 3, .032, True, 8); grand(m, r, .400, .175, .125, .080, .185, rad(-8), 2, .034, True, 9); grand(m, r, .615, .060, .100, .085, .170, rad(8), 2, .030, True, 7)
    grand(m, r, .370, -.180, .070, .130, .105, 0, 2, .018, False); colonnade(m, .322, -.180, ZD, .125, .026, .040, -pi / 2, 9); grand(m, r, -.210, -.262, .130, .056, .058, rad(-8), 1, .022, True, 10)
    blades(m, r, (.034, -.262), (.034, -.150), .075, .115, rows=3); blades(m, r, (.075, -.296), (.300, -.262), .055, .075, rows=2); blades(m, r, (.44, -.385), (.56, -.325), .085, .125, rows=3); blades(m, r, (-.56, .375), (-.41, .398), .09, .14, rows=3)
    scaffold(m, .548, .010, ZD, .030, .10, .19, rad(4)); scaffold(m, .30, -.028, ZD + .033, .05, .024, .09, 0); scaffold(m, -.385, .235, ZD, .06, .035, .12, rad(12)); scaffold(m, .13, -.395, ZD, .065, .034, .105, rad(9))
    for x, y in ((.27, -.13), (-.33, -.21), (.55, -.10), (-.33, .30), (.62, .30)): rubble(m, r, x, y)
    factory(m, r, .555, .355, .150, .070, .055, rad(-20), 4); factory(m, r, .665, .275, .110, .070, .060, rad(-20), 3); factory(m, r, .235, .262, .165, .072, .050, rad(-3), 5); [chimney(m, *q) for q in ((.470, .375, .215), (.170, .325, .215, .017), (.222, .330, .255, .018), (.272, .322, .190, .016))]
    sentry(m, -.10, -.492); sentry(m, .940, .005, ZD + .022)
    E = edges(OUT)                                                            # 船身外侧贴着水线的几小排
    for e, t0, t1, n in QY: quay(m, r, *E[e], t0, t1, n)
    for x, y, w, d, h in ((.875, -.02, .05, .03, .03), (.95, .10, .035, .03, .022), (.86, .17, .05, .035, .028), (-.90, .04, .035, .05, .03), (-.885, .175, .04, .03, .024)): m.box('white', x, y, ZD + .02, w, d, h, .1); m.box('lit', x, y, ZD + .02 + h, w * 1.08, d * 1.08, .004, .1); windows(m, r, x, y, ZD + .018, w, d, h + .008, .1, 0)
    # 房子不能压到的地方：圆 (x, y, 半径) 和线段 (起, 止, 半径)
    circ = [(TX, TY, .268), (.13, -.395, .036), (-.385, .235, .038)] + [(x, y, k.get('pier', (.13,))[0] * .62) for x, y, *_, k in CR] + [(-.10, -.492, .022), (.27, -.13, .02), (-.33, -.21, .022), (.55, -.10, .025), (-.33, .30, .02), (.62, .30, .03)]
    BIG = ((-.235, -.395, .046, .046, .125, -8, 'hip'), (-.055, -.462, .050, .042, .115, -8, 'flat'), (.062, -.448, .040, .040, .165, 9, 'hip'), (.245, -.400, .062, .044, .120, 9, 'flat'), (.330, -.372, .042, .042, .170, 9, 'hip'), (.640, -.205, .044, .044, .160, 35, 'hip'), (.715, -.170, .050, .044, .115, 35, 'stack'), (-.455, .105, .044, .044, .185, 9, 'hip'), (-.560, .010, .066, .050, .120, 9, 'stack'), (-.640, .175, .058, .050, .130, 9, 'flat'), (-.445, -.265, .042, .042, .150, -12, 'hip'), (.330, .335, .040, .040, .150, -14, 'hip'), (.560, .160, .042, .042, .165, 6, 'hip'), (-.180, .432, .046, .044, .150, 3, 'hip'))
    for x, y, w, d, h, a, k in BIG: house(m, r, x, y, ZD, w, d, h, rad(a), k, .04)
    circ += [(x, y, w * .58) for x, y, w, *_ in BIG]
    circ += [(x, y, w * .75) for x, y, h, w, b in OB]
    cap = [((.115, -.180), (.235, -.180), .092), ((.17, .03), (.30, .03), .098), ((.475, .0), (.475, .03), .070), ((.36, .175), (.44, .165), .058), ((.60, .055), (.64, .06), .058), ((.37, -.225), (.37, -.135), .046), ((-.255, -.268), (-.165, -.280), .046), ((.026, -.262), (.026, -.15), .024), ((.075, -.29), (.30, -.256), .016), ((.44, -.375), (.56, -.315), .026), ((-.56, .387), (-.41, .41), .026), ((.49, .38), (.62, .33), .046), ((.63, .29), (.70, .26), .046), ((.47, .375), (.48, .375), .024), ((.19, .262), (.28, .258), .052), ((.17, .325), (.27, .325), .022), ((.80, -.215), (.84, .06), .012), ((.84, .06), (.80, .295), .012), ((-.875, -.18), (-.84, .10), .010), ((-.84, .10), (-.875, .24), .010)] + [(p, q, .030) for p, q in zip(ARC, ARC[1:])]
    DK = inset(OUT, .032); free = lambda x, y, e: inside((x, y), DK) and all(math.hypot(x - a, y - b) > c + e for a, b, c in circ) and all(dseg((x, y), p, q) > c + e * .8 for p, q, c in cap)
    dry = lambda x, y, e: free(x, y, e) and not inside((x, y), FL)
    fill(m, r, [(-.395, -.450), (-.005, -.5075), (.0, -.320), (-.36, -.240)], rad(-8.3), dry, .036, .050, hipp=.34, tallp=.07)                # 南岸三段，顺着船舷
    fill(m, r, [(-.005, -.5075), (.500, -.427), (.450, -.262), (.0, -.262)], rad(9.1), dry, .037, .058, hipp=.38, tallp=.10)
    fill(m, r, [(.500, -.427), (.812, -.206), (.720, -.040), (.400, -.262)], rad(35.2), dry, .037, .058, hipp=.32, tallp=.09)
    fill(m, r, [(.400, -.250), (.700, -.060), (.840, .02), (.740, .140), (.560, .250), (.300, .340), (.060, .420), (.130, .24), (.13, .10), (.300, -.10)], rad(6), dry, .035, .062, tallp=.06)
    fill(m, r, [(-.840, -.040), (-.440, -.040), (-.390, .100), (-.300, .350), (-.330, .458), (-.610, .409), (-.862, .265)], rad(9), dry, .035, .056, tallp=.05)
    fill(m, r, [(-.330, .300), (.060, .330), (.360, .270), (.640, .175), (.800, .285), (.440, .428), (-.100, .488), (-.330, .458)], rad(3), dry, .035, .058, tallp=.05)
    fill(m, r, [(-.450, -.230), (.020, -.300), (.020, -.080), (-.450, .060)], rad(-8.3), dry, .032, .034, hipp=.18, tallp=0)                          # 白塔南脚下，矮
    for a, P in ((35.2, [(.50, -.46), (.84, -.22), (.74, -.02), (.40, -.26)]), (4, [(.30, -.27), (.90, -.10), (.96, .10), (.60, .40), (.05, .47), (.05, .20)]), (3, [(-.50, .25), (.10, .30), (.10, .50), (-.50, .45)]), (9, [(-.90, -.05), (-.40, -.05), (-.36, .30), (-.60, .42), (-.90, .28)]), (-5, [(-.45, -.48), (.12, -.52), (.30, -.27), (.02, -.12), (-.45, .0)]), (9, [(0, -.52), (.52, -.44), (.46, -.27), (0, -.28)])): fill(m, r, P, rad(a), dry, .028, .040, .006, .010, hipp=.20, tallp=.04, tight=.56)
    wet = lambda x, y, e: free(x, y, e) and dseg((x, y), (-.86, -.13), (-.40, -.13)) > .020 + e and dseg((x, y), (-.63, -.42), (-.60, 0)) > .018 + e            # 水里的街：两条宽一点的水道，房子立在水里
    fill(m, r, FL, rad(-12), wet, .036, .054, .026, .036, hipp=.14, dens=.80, tallp=.05)
    for x, y, a, n in ((-.715, -.158, 0, 7), (-.505, -.158, 0, 6)): colonnade(m, x, y, ZD, .10, .024, .036, a, n)
    for i in range(7): m.box('slate', -.80 + i * .055, -.112, ZD, .010, .010, .016); m.box('lit', -.80 + i * .055, -.112, ZD + .016, .013, .013, .003)
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没定义', set(m.d) - set(MAT), '没用到', set(MAT) - set(m.d))
    A = [(x, y) for k, (v, f) in m.d.items() if k in ('hull', 'hulll', 'algae', 'salt', 'foot', 'white', 'cream', 'rust') for x, y, z in v if z < .1]; print('底盘最多超出轮廓', round(max([0] + [min(dseg(p, *e) for e in edges(OUT)) for p in A if not inside(p, OUT)]), 4), '塔尖', max(p[2] for v, f in m.d.values() for p in v), '起重机最高', round(max(p[2] for p in m.d['steell'][0]), 3), '方尖塔最高', round(max(p[2] for p in m.d['goldl'][0]), 3), '房子', len(DONE), '窗光', len(m.d['glow'][1]))

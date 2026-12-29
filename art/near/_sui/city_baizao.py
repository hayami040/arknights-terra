"""百灶：炎国都城。照官方俯瞰图 Avg_70_i11 搭：八角外城（双层墙）→ 折线内墙 → 八角石台 → 石台上的朱红宫殿；外面围一圈大小形状不同的城区，平时拼拢，只留细缝。"""
from citykit import *
MAT = {'ink': ('#202522', 1, 0), 'soil': ('#191b17', 1, 0), 'liner': ('#2a251d', .95, 0), 'tile': ('#562f23', 1, .02), 'street': ('#5a4a33', .85, 0), 'hull': ('#26231d', .85, 0),
       'wall': ('#785c35', .85, 0), 'head': ('#cfa35a', .65, 0), 'shade': ('#54422b', .8, 0), 'house': ('#43372a', .85, 0), 'house2': ('#6a5438', .85, 0),
       'roofa': ('#b88f4a', .8, 0), 'roofb': ('#7d5f34', .85, 0), 'roofc': ('#473d29', .9, 0), 'roofd': ('#2c2e28', 1, 0),
       'stoneg': ('#c69a50', .7, .05), 'stoneo': ('#9a6b3a', .75, .03), 'stoneh': ('#97703a', .7, .04), 'stoned': ('#33281d', .9, 0), 'shaft': ('#a06a35', .7, .05), 'keep': ('#8a6334', .8, .03),
       'red': ('#ba4d38', .65, .17), 'red2': ('#86321f', .7, .07), 'brown': ('#4a2c22', .75, .03), 'gild': ('#c9964a', .5, .04),
       'void': ('#040302', 1, 0), 'glow': ('#ffae52', .7, 2.3), 'lamp': ('#ffbe6c', .7, 2.6)}
TH = math.radians(8); T8 = math.tan(math.pi / 8); C8 = math.cos(math.pi / 8)                    # 八角形有一个角朝着观众（官方图就是这样），略偏一点
AX = [math.radians(-104.5 + 90 * i) for i in range(4)]                                           # 四条主街：南、东、北、西
RT, ZT = .236, .165                                                                             # 石台半径、高
pol = lambda deg, r: (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))
def on8(deg, R):
    """外接圆半径 R 的八角形边上，方位角 deg 的点"""
    a = math.radians(deg); k = round((a - TH - math.pi / 8) / (math.pi / 4)); return pol(deg, R * C8 / math.cos(a - TH - math.pi / 8 - k * math.pi / 4))
def inset(P, t):
    n = len(P); L = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y); L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    o = []
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k if abs(k) > 1e-6 else 0; o.append((x + a * s, y + b * s) if abs(k) > 1e-6 else (u, v))
    return o
def edges(P): return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def ring(m, k, P, t, z, h):
    I = inset(P, t); n = len(P)
    for i in range(n): j = (i + 1) % n; m.prism(k, [P[i], P[j], I[j], I[i]], z, z + h)
def along(p, q, sp, pad=0):
    """沿一条边等距的点：x, y, 朝向, 外法线"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int((L - 2 * pad) / sp)); a = math.atan2(q[1] - p[1], q[0] - p[0])
    for i in range(n): t = (pad + (L - 2 * pad) * (i + .5) / n) / L; yield p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, a, (math.sin(a), -math.cos(a))
def dseg(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))); return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)
wave = lambda x, y, s=0: .5 + .25 * (math.sin(x * 11 + y * 5 + s) + math.sin(y * 13 - x * 7 + s * 2.3))
def quad(m, k, x, y, z, w, h, n):
    """贴在墙上的一块窗：n 是墙的外法线"""
    tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
def south(a, w, d):
    """转了 a 的盒子，四面墙里最朝南的一面：法线、到中心的距离、墙宽"""
    return min(((math.sin(a + i * math.pi / 2), -math.cos(a + i * math.pi / 2)) + ((d, w) if i % 2 == 0 else (w, d)) for i in range(4)), key=lambda q: q[1])

# ---------- 房子 ----------
def gable(m, x, y, z, w, d, h, a, rk, wk='house', rh=None):
    """双坡小房：屋脊偏南，朝北那面坡长，吃得到逆光"""
    ca, sa = math.cos(a), math.sin(a); rh = rh or d * .42; o = -.18 * d * (1 if ca > 0 else -1); W, D = w / 2, d / 2; T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z)
    b = [T(-W, -D, z), T(W, -D, z), T(W, D, z), T(-W, D, z)]; e = [T(-W, -D, z + h), T(W, -D, z + h), T(W, D, z + h), T(-W, D, z + h)]; r = [T(-W, o, z + h + rh), T(W, o, z + h + rh)]
    m.add(wk, b + e + r, [(0, 1, 5, 4), (1, 2, 6, 9, 5), (2, 3, 7, 6), (3, 0, 4, 8, 7)]); m.add(rk, e + r, [(0, 1, 5, 4), (2, 3, 4, 5)])
def slab(m, r, x, y, z, w, d, h, a, rk):
    """平顶的楼：女儿墙一圈亮边，顶上一间机房"""
    m.box('house2', x, y, z, w, d, h, a); m.box(rk, x, y, z + h, w * 1.12, d * 1.12, .004, a); m.box('roofd', x, y, z + h + .004, w * .55, d * .55, .006, a)
def house(m, r, x, y, z, w, d, h, a, rk, lit):
    if h > .033: slab(m, r, x, y, z, w, d, h, a, rk)
    elif w < d: gable(m, x, y, z, d, w, h, a + math.pi / 2, rk, r.choice(('house', 'house', 'house2')))
    else: gable(m, x, y, z, w, d, h, a, rk, r.choice(('house', 'house', 'house2')))
    if r.random() < lit:
        nx, ny, D, W = south(a, w, d); s = r.uniform(-.25, .25) * W; k = 2 if h > .033 else 1
        for i in range(k): quad(m, 'glow', x + nx * (D / 2 + .0008) - ny * s, y + ny * (D / 2 + .0008) + nx * s, z + h * (.3 + .4 * i) if k > 1 else z + h * .25, .007, .007, (nx, ny))
def hall(m, x, y, z, w, d, h, a, rk='roofa', two=False):
    """大屋顶：台基、墙、挑檐很深的顶"""
    m.box('shade', x, y, z, w * 1.05, d * 1.05, .006, a); m.box('house2', x, y, z + .006, w * .78, d * .72, h, a); m.roof(rk, x, y, z + .006 + h, w, d, d * .42, a, .55, .16)
    if two: m.box('house2', x, y, z + h + d * .2, w * .5, d * .5, h * .6 + d * .1, a); m.roof(rk, x, y, z + h * 1.6 + d * .3, w * .68, d * .68, d * .34, a, .5, .16)
    nx, ny, D, W = south(a, w * .78, d * .72)
    for s in (-.3, 0, .3): quad(m, 'glow', x + nx * (D / 2 + .001) - ny * s * W, y + ny * (D / 2 + .001) + nx * s * W, z + .009, .008, h * .6, (nx, ny))
def plum(m, x, y, z, s, a, rk, h):
    """十字形的楼，官方图右下那块城区成片都是它：四片翼加中间一个高芯"""
    for b in (a, a + math.pi / 2): m.box('house2', x, y, z, s, s * .44, h, b); m.box(rk, x, y, z + h, s * 1.06, s * .50, .003, b)
    m.box('house', x, y, z + h + .003, s * .40, s * .40, .006, a); m.box('roofa', x, y, z + h + .009, s * .46, s * .46, .0025, a)
def fill(m, r, P, a, z, keep, size=.015, h0=.0145, lit=.15, tall=0, blocks=(), style=None, street=.011):
    """顺着街巷排房子：u 沿街、v 往里；两排背靠背，隔一条巷，再隔几条是大一点的街"""
    ca, sa = math.cos(a), math.sin(a); U = [x * ca + y * sa for x, y in P]; V = [-x * sa + y * ca for x, y in P]; v = min(V) + size * .5; row = 0
    while v < max(V):
        D = size * r.uniform(.78, .95); u = min(U) + r.uniform(0, size); run = 0
        while u < max(U):
            mid = r.random() < .07; d = min(D * 1.12, size) if mid else D; w = size * (r.uniform(1.8, 2.3) if mid else r.choice((.7, .85, 1, 1, 1.2, 1.5))); c = u + w / 2; x, y = c * ca - v * sa, c * sa + v * ca; u += w + .0025; run += w
            if run > .075:
                if r.random() < .20 and inside((c * ca - v * sa, c * sa + v * ca), P) and keep(c * ca - v * sa, c * sa + v * ca) > .5: q = u + .0045; m.box('lamp', q * ca - v * sa, q * sa + v * ca, z + .008, .0055, .0055, .006, a)
                u += .009; run = 0
            if not all(inside((x + i * w * .5 * ca - j * d * .5 * sa, y + i * w * .5 * sa + j * d * .5 * ca), P) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))): continue
            if any(math.hypot(x - bx, y - by) < br + w * .4 for bx, by, br in blocks) or r.random() > keep(x, y): continue
            if min(abs(x * math.sin(t) - y * math.cos(t)) if x * math.cos(t) + y * math.sin(t) > 0 else 9 for t in AX) < .024 + w * .4: continue
            q = wave(x, y); rk = r.choices(('roofa', 'roofb', 'roofc', 'roofd'), (.4 + 6 * q * q, 3.2, 3, 4.2 - 4 * q))[0]; h = h0 * (.55 + .7 * q) * r.uniform(.75, 1.3)
            if style == 'plum': 
                if row % 2 == 0 and r.random() < .84: plum(m, x, y, z, size * 1.95, a, rk, r.uniform(.016, .032)); u += size * 1.25
                continue
            if tall and r.random() < tall * (.3 + q): h = r.uniform(.034, .062); w *= .85
            if mid: rk = r.choice(('roofa', 'roofb', 'roofb')); h = min(h * 1.45, .031)
            house(m, r, x, y, z, w, d, h, a, rk, lit * (3 if mid else 1))
        row += 1; v += size * (.96 if row % 2 else 1.28) + (street if row % 8 == 0 else 0)

# ---------- 城墙 ----------
def rampart(m, r, P, z, h, t1, gap, t2, tower, sp, halls=2, ang=None):
    """双层墙：外墙、夹道、内墙，两道墙头都有垛口，外面一排墩台，角上有角楼。返回墙里面那圈"""
    A = inset(P, t1 + gap); I = inset(A, t2); ring(m, 'wall', P, t1, z - .02, h); ring(m, 'shade', A, t2, z - .02, h * .88); m.prism('ink', inset(P, t1), z - .02, z + .002)
    ring(m, 'liner', inset(P, t1 - .001), .002, z - .02, h - .002); ring(m, 'liner', inset(A, t2 - .001), .002, z - .02, h * .88 - .002)         # 墙的里侧背光，压暗，墙头的亮边才显得出来
    ring(m, 'head', P, .0055, z - .02 + h, .0035); ring(m, 'head', inset(A, t2 * .2), .0045, z - .02 + h * .88, .003)             # 两道墙头的亮边，外面那道再加一排细垛口
    for p, q in edges(inset(P, .0028)):
        for x, y, a, n in along(p, q, .0135, .006): m.box('head', x, y, z - .0165 + h, .0085, .0055, .003, a)
    for p, q in edges(P):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        for x, y, a, n in along(p, q, sp, tower): m.box('wall', x + n[0] * .003, y + n[1] * .003, z - .05, .012, .012, h + .034, a)
        if r.random() < halls and L > .2:                                                       # 墙上的长条营房
            f = r.uniform(.3, .7); a = math.atan2(q[1] - p[1], q[0] - p[0]); w = r.uniform(.07, .12); D = t1 + gap + t2; x, y = p[0] + (q[0] - p[0]) * f - math.sin(a) * D * .5, p[1] + (q[1] - p[1]) * f + math.cos(a) * D * .5
            m.box('wall', x, y, z, w, D * 1.05, h - .004, a); gable(m, x, y, z + h - .004, w * .96, D * .8, .008, a, 'roofa', 'house2', .010)
    n = len(P)
    for i in range(n):
        p = P[i]; b = I[i]; a = math.atan2(b[1] - p[1], b[0] - p[0]); f = (t1 + gap + t2) * .5 / (math.hypot(b[0] - p[0], b[1] - p[1])); x, y = p[0] + (b[0] - p[0]) * f, p[1] + (b[1] - p[1]) * f
        m.box('wall', x, y, z - .05, tower, tower, h + .05, a, .96); m.box('head' if tower > .025 else 'wall', x, y, z + h, tower * 1.06, tower * 1.06, .003, a)
        if tower > .025: m.box('red2', x, y, z + h + .004, tower * .6, tower * .6, .010, a); m.roof('roofa', x, y, z + h + .013, tower * 1.0, tower * 1.0, .012, a, .1, .15)
        else: m.roof('roofb', x, y, z + h + .003, tower * 1.0, tower * 1.0, .010, a, .1, .1)
    return I
def gate(m, x, y, z, a, w, d, h, big, hollow=False):
    """城门楼：a 是门朝外的方向"""
    n = (math.cos(a), math.sin(a)); b = a + math.pi / 2; m.box('wall', x, y, z - .05, w, d, h + .05, b, .97); m.box('head', x, y, z + h, w * 1.03, d * 1.08, .005, b)
    for s in (-1, 1): m.box('wall', x + s * w * .5 * -n[1], y + s * w * .5 * n[0], z - .05, w * .20, d * 1.25, h + .058, b); m.box('head', x + s * w * .5 * -n[1], y + s * w * .5 * n[0], z + h + .008, w * .24, d * 1.32, .004, b)
    m.box('red2' if big else 'house2', x, y, z + h + .005, w * .66, d * .52, h * .30, b); m.roof('roofa' if big else 'roofb', x, y, z + h * 1.30 + .005, w * .92, d * .86, h * .24, b, .6, .16)
    if big: m.box('red2', x, y, z + h * 1.44, w * .46, d * .34, h * .26, b); m.roof('roofa', x, y, z + h * 1.70, w * .68, d * .60, h * .26, b, .55, .16)
    for s in (-1, 1):
        q = (n[0] * s, n[1] * s); X, Y = x + q[0] * (d * .52 + .001), y + q[1] * (d * .52 + .001)
        if hollow and s == 1: quad(m, 'void', X, Y, z, w * .64, h * .80, q)                      # 推进专用：镜头停在这道门里，门洞一片暗，不贴发光板；近景成品没有动
        else: quad(m, 'stoned', X, Y, z, w * .34, h * .74, q); quad(m, 'glow', X + q[0] * .001, Y + q[1] * .001, z, w * .15, min(h * .5, .034), q)
        for t in ((-.22, 0, .22) if big else (0,)): quad(m, 'glow', x + q[0] * (d * .26 + .001) - q[1] * t * w, y + q[1] * (d * .26 + .001) + q[0] * t * w, z + h + .009, w * .09, h * .18, q)
def avenue(m, r, a, r0, r1, z, w=.030, sp=.0165):
    n = (math.cos(a), math.sin(a)); m.beam('street', (n[0] * r0, n[1] * r0, z - .01), (n[0] * r1, n[1] * r1, z - .01), w, .013); k = int((r1 - r0) / sp)
    for i in range(k):
        f = r0 + (i + .5) * (r1 - r0) / k
        for s in (-1, 1):
            if r.random() < .86 and not (a == AX[0] and f < RT * C8 + .15): m.box('lamp', n[0] * f - s * n[1] * w * .5, n[1] * f + s * n[0] * w * .5, z + .006, .0055, .0055, .006, a)

# ---------- 石台和宫殿 ----------
def terrace(m, r):
    O = poly(8, RT, TH); m.prism('stoned', inset(O, .008), 0, ZT - .012)
    for i, (p, q) in enumerate(edges(O)):
        a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (math.sin(a), -math.cos(a)); L = math.hypot(q[0] - p[0], q[1] - p[1]); ks = ('stoneg', 'stoneh') if n[0] > -.1 else ('stoneo', 'shade'); u = 0; j = 0
        while u < L - .004:                                                                     # 竖向分块，深浅、凹凸不一
            w = min(r.choice((.018, .026, .034, .042)), L - u); 
            if L - u - w < .012: w = L - u
            e = r.choice((0, .003, .006)); f = (u + w / 2) / L; x, y = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f; m.box(ks[0] if r.random() < .6 else ks[1], x + n[0] * (e - .008), y + n[1] * (e - .008), 0, w - .0045, .018, ZT - r.choice((.004, .004, .012)), a); u += w; j += 1
            if r.random() < .3: quad(m, 'stoned', x + n[0] * (e + .002), y + n[1] * (e + .002), ZT * r.uniform(.5, .72), .010, .016, n)
        x, y = p; m.box(ks[0], x * .985, y * .985, 0, .024, .024, ZT + .010, math.atan2(y, x)); m.box('head', x * .985, y * .985, ZT + .010, .027, .027, .004, math.atan2(y, x))
        for x, y, a, n in along(p, q, .03, .02):
            if r.random() < .7 and math.hypot(x - math.cos(AX[0]) * RT * C8, y - math.sin(AX[0]) * RT * C8) > .10: m.box('lamp', x + n[0] * .012, y + n[1] * .012, .004, .0065, .0065, .008, a)
    E = inset(O, -.005); ring(m, 'head', E, .013, ZT - .008, .014); ring(m, 'shade', inset(O, .030), .008, ZT - .03, .034); m.prism('ink', inset(O, .008), ZT - .02, ZT - .006)
    for p, q in edges(inset(O, .034)):
        m.beam('head', (*p, ZT + .004), (*q, ZT + .004), .006, .003)
    n = (math.cos(AX[0]), math.sin(AX[0])); A = RT * C8                                          # 南面正门：两层门楼贴在台壁上
    for t in AX: n = (math.cos(t), math.sin(t)); gate(m, n[0] * (A + .004), n[1] * (A + .004), 0, t, .062, .034, ZT * .93, False, t == AX[0])
def tower(m, r, x, y, z0, w, d, z1, a, k, cap):
    """宫殿的一根楼体：竖肋、竖窗，顶上挑檐或小坡顶"""
    h = z1 - z0; m.box(k, x, y, z0, w, d, h, a); alt = {'red': 'red2', 'red2': 'brown', 'brown': 'red2'}[k]
    for i in range(4):
        b = a + i * math.pi / 2; n = (math.sin(b), -math.cos(b)); W, D = (w, d) if i % 2 == 0 else (d, w); c = max(2, round(W / .013))
        for j in range(c + 1): s = (j / c - .5) * (W - .005); m.box(k if j in (0, c) else alt, x + n[0] * D / 2 - n[1] * s, y + n[1] * D / 2 + n[0] * s, z0, .005, .007, h * (1 if j in (0, c) else r.uniform(.72, .97)), b)
        if n[1] < .3:
            for j in range(c):
                s = ((j + .5) / c - .5) * (W - .005)
                for q in range(int(h / .030)):
                    if r.random() < .13: quad(m, 'glow', x + n[0] * (D / 2 + .001) - n[1] * s, y + n[1] * (D / 2 + .001) + n[0] * s, z0 + .016 + q * .030, .006, .009, n)
    if cap == 'eave': m.box('gild', x, y, z1 - .018, w + .014, d + .014, .003, a); m.box('gild', x, y, z1, w + .014, d + .014, .003, a); m.roof('tile', x, y, z1 + .003, w + .020, d + .020, .015, a, .4, .12)
    else: m.box('tile', x, y, z1, w + .007, d + .007, .004, a); m.box('brown', x, y, z1 + .004, w * .55, d * .55, .010, a); m.box('gild', x, y, z1 + .014, w * .64, d * .64, .0025, a)
def palace(m, r):
    a = AX[0] + math.pi / 2; ca, sa = math.cos(a), math.sin(a); T = lambda x, y: (x * ca - y * sa, x * sa + y * ca); Z = ZT - .01; G = .88
    K = [T(x * .93, y * .93) for x, y in ((-.108, -.062), (-.070, -.104), (.040, -.108), (.092, -.074), (.114, -.010), (.104, .066), (.040, .108), (-.060, .106), (-.112, .040))]; m.prism('stoned', inset(K, .006), Z, .285)
    for p, q in edges(K):                                                                       # 石座：一块块竖的石壁，高低不齐，朱红的楼从石壁后面冒出来
        for x, y, b, n in along(p, q, .023): e = r.choice((0, .004)); m.box('keep' if r.random() < .6 else 'stoneo', x + n[0] * (e - .006), y + n[1] * (e - .006), Z, .0195, .016, r.choice((.262, .285, .285, .305, .335)) - Z, b)
    W = [T(*p) for p in ((.080, -.030), (.140, -.012), (.156, .048), (.120, .100), (.050, .108))]; m.prism('keep', W, Z, .232); ring(m, 'gild', W, .006, .230, .008)              # 东边矮一截的附座
    m.box('keep', *T(-.130, -.050), Z, .022, .022, .118, a); m.box('gild', *T(-.130, -.050), Z + .118, .026, .026, .004, a); hall(m, *T(.108, .046), .234, .054, .042, .018, a, 'roofb')
    H = lambda z: ZT + (z - ZT) * .815
    for x, y, w, d, z0, z1, k, c in (
        (-.040, -.099, .048, .030, .300, .415, 'red', 'eave'), (-.004, -.102, .018, .022, .310, .375, 'brown', 'flat'), (.022, -.101, .028, .030, .250, .470, 'red', 'flat'), (.052, -.088, .022, .028, .310, .520, 'brown', 'flat'), (.080, -.067, .032, .034, .330, .425, 'red', 'eave'),       # 前排，低
        (.107, -.020, .020, .046, .300, .640, 'red', 'flat'), (.085, -.034, .020, .026, .300, .540, 'brown', 'flat'), (.101, .028, .034, .034, .300, .490, 'brown', 'eave'), (.078, .008, .026, .036, .300, .672, 'brown', 'eave'), (.072, .062, .036, .034, .300, .575, 'red', 'flat'),             # 右肩
        (-.084, -.076, .030, .034, .270, .490, 'brown', 'flat'), (-.108, -.040, .024, .036, .262, .600, 'red', 'flat'), (-.084, -.034, .020, .028, .300, .550, 'brown', 'flat'), (-.105, .006, .032, .034, .300, .455, 'brown', 'eave'), (-.079, .010, .026, .038, .300, .660, 'red', 'eave'), (-.095, .050, .030, .034, .300, .600, 'brown', 'flat'), (-.060, .080, .034, .032, .300, .540, 'red', 'eave'),   # 左肩
        (-.034, -.060, .040, .036, .300, .440, 'brown', 'eave'), (.006, -.066, .032, .030, .300, .480, 'brown', 'flat'), (.042, -.054, .026, .030, .300, .560, 'red2', 'flat'), (-.050, -.022, .026, .030, .300, .590, 'red2', 'flat'), (.049, -.016, .024, .030, .300, .625, 'red', 'flat'), (-.012, -.044, .026, .022, .300, .520, 'red2', 'eave'),   # 柱前的退台
        (-.036, .046, .032, .034, .300, .680, 'brown', 'flat'), (.038, .046, .032, .032, .300, .710, 'red', 'eave'), (.000, .072, .036, .032, .300, .640, 'red2', 'flat'), (-.046, .014, .020, .028, .300, .715, 'red', 'flat'), (.050, .016, .020, .028, .300, .650, 'brown', 'flat')): tower(m, r, *T(x * G, y * G), H(z0), w * .92, d * .92, H(z1), a, k, c)
    c8 = lambda R: poly(8, R, a + math.pi / 8); m.prism('shaft', c8(.032), .28, .665)                # 正中露出来的金褐色柱身
    for x, y in c8(.0325): m.box('brown', x, y, .28, .0055, .0055, .385, math.atan2(y, x))
    for q, R in ((.465, .046), (.478, .042), (.575, .040)): m.prism('gild', c8(R), q, q + .004)
    for x, y, w, h, k in ((-.024, -.016, .020, .040, 'red'), (.022, -.022, .022, .026, 'brown'), (.026, .014, .018, .050, 'red'), (-.020, .022, .022, .034, 'red2'), (0, 0, .038, .056, 'red2')): tower(m, r, *T(x, y), .650, w, w, .655 + h, a, k, 'flat')
    z = .700; n = (math.sin(a), -math.cos(a))                                                      # 最顶上层层收起的楼阁
    for i, (w, h, e) in enumerate(((.050, .020, .094), (.040, .018, .076), (.030, .016, .058))):
        m.box('red' if i != 1 else 'red2', 0, 0, z, w, w, h, a); m.box('gild', 0, 0, z + h, e * .90, e * .90, .0035, a); m.roof('tile', 0, 0, z + h + .0035, e, e, .015, a, .12, .22)
        for s in (-.3, 0, .3): quad(m, 'glow', n[0] * (w / 2 + .001) - n[1] * s * w, n[1] * (w / 2 + .001) + n[0] * s * w, z + .005, .006, h * .55, n)
        z += h + .0115
    m.box('gild', 0, 0, z, .0055, .0055, .024, a)
    for x, y, w, d in ((-.150, .030, .044, .030), (-.130, .100, .046, .030), (-.050, .158, .056, .032), (.050, .160, .046, .030), (-.070, -.146, .046, .028), (.076, -.144, .046, .028), (.140, -.080, .036, .026)): hall(m, *T(x, y), Z, w, d, .014, a, 'roofb')
    for s in (-1, 1):
        for i in range(5): m.box('lamp', *T(s * .018, -.108 - i * .016), Z + .002, .006, .006, .007, a)

# ---------- 总装 ----------
def core(m, r):
    O = poly(8, .56, TH); m.prism('hull', O, -.3, -.02); I = rampart(m, r, O, .02, .062, .013, .020, .010, .032, .060, .6); z = .022; m.prism('soil', I, z - .02, z)
    A = .56 * C8; Q = [pol(d, q) for d, q in ((-83, .385), (-60, .372), (-38, .405), (-14, .372), (10, .392), (36, .352), (62, .385), (92, .365), (118, .392), (146, .352), (170, .398), (193, .372), (214, .412), (236, .392), (249, .352), (262, .392))]   # 折线内墙
    ring(m, 'wall', Q, .010, z, .027); ring(m, 'head', Q, .0072, z + .027, .003)
    for p, q in edges(inset(Q, .003)):
        for x, y, a, n in along(p, q, .0135, .006): m.box('head', x, y, z + .030, .0085, .0055, .003, a)
    for x, y in Q: m.box('wall', x * .985, y * .985, z, .017, .017, .038, math.atan2(y, x)); m.box('head', x * .985, y * .985, z + .038, .019, .019, .004, math.atan2(y, x))
    QE = edges(inset(Q, .006)); near = lambda x, y: 0 if min(dseg((x, y), *e) for e in QE) < .015 else .97
    L = [(pol(d, q), s) for d, q, s in ((-60, .300, .044), (-128, .300, .040), (-38, .448, .046), (-72, .438, .044), (-126, .444, .046), (-152, .446, .042), (18, .302, .040), (36, .438, .048), (122, .300, .040), (144, .440, .046), (192, .442, .040), (204, .304, .038))]; B = [(x, y, s * .6) for (x, y), s in L]      # 内城里十来栋大屋顶
    for (x, y), s in L: t = math.atan2(y, x); k = round((t - TH - math.pi / 8) / (math.pi / 4)); hall(m, x, y, z, s, s * .68, s * .30, TH + math.pi / 8 + k * math.pi / 4 - math.pi / 2, 'roofa', s > .043)
    for i in range(8):
        f = TH + math.pi / 8 + i * math.pi / 4; c = lambda R, s: (math.cos(f) * R - math.sin(f) * R * T8 * s, math.sin(f) * R + math.cos(f) * R * T8 * s); R1 = A - .050; P = inset([c(RT * C8 + .018, -1), c(R1, -1), c(R1, 1), c(RT * C8 + .018, 1)], .003); side = abs(math.cos(f)) > .5
        fill(m, r, P, f - math.pi / 2, z, near, .0145, .0145, .16, .16 if side else .06, blocks=B, street=.007)
    for t in AX: n = (math.cos(t), math.sin(t)); avenue(m, r, t, RT * C8 + .02, A - .045, z); gate(m, n[0] * (A - .028), n[1] * (A - .028), .01, t, .086, .056, .066, True); gate(m, n[0] * .375, n[1] * .375, z, t, .044, .022, .036, False); m.beam('street', (n[0] * (A - .01), n[1] * (A - .01), -.01), (n[0] * (A + .06), n[1] * (A + .06), -.01), .036, .022)
def ward(m, r, P, z, kind, ax=None, halls=(), a=None, **kw):
    """一块城区：自己的一圈双层墙，里面成片的房子"""
    P = inset(P, .018); m.prism('hull', P, -.3, z - .02)
    for p, q in edges(P):                                                                       # 底盘外侧的竖肋
        for x, y, b, n in along(p, q, .045, .01): m.box('hull', x, y, -.3, .014, .014, z + .24, b)
        for x, y, b, n in along(p, q, .11, .03):
            if n[1] < .2 and r.random() < .6: quad(m, 'glow', x + n[0] * .0075, y + n[1] * .0075, z - .085, .008, .006, n)
    I = rampart(m, r, P, z, .040, .009, .011, .0075, .018, .055, .35); g = z + .004; m.prism('soil', I, z - .01, g); J = inset(I, .006); a = math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]) if a is None else a
    for x, y, s, two in halls: hall(m, x, y, g, s, s * .72, s * .28, a, 'roofa' if two else 'roofb', two)
    B = [(x, y, s * .62) for x, y, s, _ in halls]; keep = kind
    if ax is not None:
        n = (math.cos(ax), math.sin(ax)); R = [i / 500 for i in range(250, 560) if inside((n[0] * i / 500, n[1] * i / 500), P)]; r0, r1 = R[0] + .018, R[-1] - .018; avenue(m, r, ax, r0, r1, g, .030); gate(m, n[0] * r0, n[1] * r0, z, ax + math.pi, .048, .034, .044, False)
        if ax != AX[2]: gate(m, n[0] * r1, n[1] * r1, z, ax, .056, .036, .046, False)                   # 北面那座正好顶着宫殿的尖，不放
    fill(m, r, J, a, g, keep, blocks=B, **kw)
def build(m):
    r = random.Random(41); core(m, r); terrace(m, r); palace(m, r); wards(m, r)
    for k, (v, f) in m.d.items(): v[:] = [(x, y, z + .044 if z > -.29 else z - .14) for x, y, z in v]      # 整体抬一点，免得南边的山地从城里拱出来
def wards(m, r):
    I = lambda d: on8(d, .615); S = {'a': (278, 279, .95), 'b': (316, 312, .87), 'c': (14, 18, .89), 'd': (53, 49, .93), 'e': (90, 92, .91), 'f': (143, 140, .97), 'g': (197, 200, .87), 'h': (233, 229, .93)}; i = lambda k: I(S[k][0]); o = lambda k: pol(*S[k][1:]); mid = lambda k, t: tuple(p + (q - p) * t for p, q in zip(i(k), o(k)))
    full = lambda x, y: .95; patch = lambda s, c: (lambda x, y: .95 if wave(x, y, s) > c else .36); half = lambda n, c: (lambda x, y: .95 if x * n[0] + y * n[1] < c + .05 * (wave(x, y, 1) - .5) else .34)
    ward(m, r, [i('h'), o('h'), pol(241, 1.03), pol(266, 1.06), o('a'), i('a')], .020, full, AX[0], [(-.36, -.74, .050, False), (-.05, -.84, .060, True), (-.02, -.70, .040, False)], AX[0] + math.pi / 2, lit=.24)
    ward(m, r, [i('a'), o('a'), pol(290, 1.055), mid('b', .445), i('b')], .012, lambda x, y: .9, None, [(.21, -.86, .050, False), (.34, -.69, .044, False), (.23, -.65, .054, True)], math.radians(-30), style='plum', size=.0150)
    ward(m, r, [pol(290, 1.055), pol(308, 1.03), o('b'), mid('b', .445)], .024, full, size=.0135, a=math.radians(-40))
    ward(m, r, [i('b'), o('b'), pol(331, 1.0), pol(2, 1.05), o('c'), i('c'), I(8), I(323)], .016, half((.2, .98), .13), AX[1], [(.82, .10, .056, True), (.72, .17, .044, False)], AX[1], size=.0155, tall=.02)
    ward(m, r, [i('c'), mid('c', .52), mid('d', .58), i('d')], .022, full, size=.0140, a=math.radians(-59.5))
    ward(m, r, [mid('c', .60), o('c'), pol(29, 1.05), pol(42, 1.02), o('d'), mid('d', .66)], .010, patch(2, .34), size=.0148, a=math.radians(-52))
    ward(m, r, [i('d'), o('d'), pol(69, 1.04), o('e'), i('e')], .018, full, AX[2], [(.18, .82, .052, True)], AX[2] + math.pi / 2, size=.0150)
    ward(m, r, [i('e'), o('e'), o('f'), i('f'), I(98)], .010, half((-.75, .66), .80), None, [(-.42, .66, .052, True)], math.radians(30.5), size=.0175, tall=.05)
    ward(m, r, [i('f'), o('f'), pol(158, 1.06), pol(177, .92), I(180)], .020, patch(5, .24), AX[3], [(-.80, .32, .054, True)], AX[3] + math.pi, size=.0140)
    ward(m, r, [I(180), pol(177, .92), pol(189, 1.03), o('g'), i('g'), I(188)], .014, full, size=.0148, a=math.radians(100))
    ward(m, r, [i('g'), pol(201, 1.0), pol(229, 1.05), i('h')], .016, patch(3.6, .30), None, [(-.72, -.52, .058, True), (-.60, -.44, .044, False)], math.radians(-59.5), size=.0165, tall=.05)
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print(set(m.d) - set(MAT), set(MAT) - set(m.d))

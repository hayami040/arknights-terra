"""终极大铁屯：雷姆必拓最大的移动城市。照官方图 Avg_bg_76_g15（正南全貌）搭：钢平台坐在一排巨轮上，台上从西到东是土黄桶、最高的铁灰蓝桶、前面最宽的锈橙桶、深铁灰桶，桶顶伸出托着平盘的弯臂；桶脚照 g11，通讯塔照 g10，街面照 g8。
车头朝西（-X）。平台面 z=DK，轮子着地 z=0。桶身只在朝镜头的半圈铺钢板，背面是光桶。"""
from citykit import *
MAT = {
    'seam': ('#1d1817', 1, 0), 'hole': ('#15161a', 1, 0), 'under': ('#1b1b1e', 1, 0), 'gapw': ('#8f7a65', .9, 0), 'gapc': ('#555b61', .9, 0),
    # 土黄桶
    'tan': ('#b98a5c', .75, 0), 'tan2': ('#c79d6f', .75, 0), 'tan3': ('#a3764d', .8, 0), 'tan4': ('#8f6a4c', .8, 0), 'tantop': ('#d3b68e', .75, 0),
    # 铁灰蓝桶
    'blue': ('#414d60', .6, 0), 'blue2': ('#566378', .6, 0), 'blue3': ('#323b4b', .65, 0), 'blue4': ('#6b7785', .6, 0), 'bluetop': ('#858d94', .7, 0), 'bluetop2': ('#787f86', .7, 0),
    # 锈橙桶
    'rust': ('#9c4a2c', .75, 0), 'rust2': ('#864b35', .8, 0), 'rust3': ('#6b3c2c', .8, 0), 'rust4': ('#9c705c', .8, 0), 'rust5': ('#ae8470', .8, 0), 'hot': ('#cd5926', .7, 0), 'hot2': ('#d9793a', .7, 0), 'rusttop': ('#cda184', .75, 0),
    # 深铁灰桶、底盘
    'iron': ('#33363c', .6, 0), 'iron2': ('#43474e', .6, 0), 'iron3': ('#26282d', .65, 0), 'iron4': ('#585b60', .6, 0), 'irontop': ('#82837f', .7, 0), 'irontop2': ('#6f7172', .7, 0),
    # 管子、零件
    'pipe': ('#5f6468', .55, 0), 'pipe2': ('#7d5a48', .6, 0), 'copper': ('#a05338', .5, 0), 'teal': ('#4c6461', .65, 0), 'red': ('#a8362a', .7, 0), 'white': ('#e8dfcc', .6, 0), 'pale': ('#cfc6b6', .6, 0),
    'yellow': ('#c7a446', .6, 0), 'orange': ('#c2733a', .65, 0), 'tray': ('#282c32', .8, 0), 'trayd': ('#17191c', .8, 0),
    # 街和棚屋
    'street': ('#cdaf95', .85, 0), 'street2': ('#c4a68b', .85, 0), 'street3': ('#d8c0a8', .85, 0), 'conc': ('#8b8880', .85, 0), 'conc2': ('#6b6c69', .85, 0),
    'w1': ('#8d6a4a', .85, 0), 'w2': ('#7a4a34', .85, 0), 'w3': ('#5a5148', .85, 0), 'w4': ('#4d5660', .85, 0),
    'r1': ('#d8c4a8', .75, 0), 'r2': ('#bda488', .75, 0), 'r3': ('#a0603f', .8, 0), 'r4': ('#85898a', .7, 0), 'r5': ('#486b7c', .8, 0), 'r6': ('#5d5853', .8, 0), 'r7': ('#9d8468', .8, 0),
    'tyre': ('#29282a', .9, 0), 'lug': ('#383635', .9, 0), 'wallr': ('#4a4542', .9, 0), 'rim': ('#8b6a50', .7, 0), 'hub': ('#c0a07c', .6, 0), 'glow': ('#ffbe72', .7, 2.0)}
DK = .30                                                          # 平台面
TAU = 2 * math.pi; rad = math.radians
OUT = [(-.98, -.40), (-.82, -.54), (.82, -.54), (.98, -.40), (.98, .42), (.82, .55), (-.82, .55), (-.98, .42)]
#        x     y    半径  顶高
L_ = (-.55, .12, .195, .72); B_ = (-.05, .22, .280, 1.0); O_ = (.13, -.15, .258, .60); R_ = (.60, .12, .200, .70)
SM = [(-.835, .27, .105, .56), (.875, .24, .090, .52), (.355, .43, .115, .76), (-.33, .44, .105, .70), (.385, -.345, .056, .47), (-.85, -.07, .07, .44)]

# ---------- 通用造型 ----------
def V3(p, q): return (q[0] - p[0], q[1] - p[1], q[2] - p[2])
def nrm(v): l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2) or 1; return (v[0] / l, v[1] / l, v[2] / l)
def crs(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def bar(m, k, p, q, w, h=None):
    """任意方向的方杆，两端是中心点"""
    h = h or w; u = nrm(V3(p, q)); s = (1, 0, 0) if abs(u[2]) > .96 else nrm(crs(u, (0, 0, 1))); t = crs(s, u)
    c = [tuple(o[i] + s[i] * a * w / 2 + t[i] * b * h / 2 for i in range(3)) for o in (p, q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.add(k, c, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])
def tube(m, k, pts, r, n=8, fil=.04, fl=None):
    """弯管：折线的拐角自动磨圆。fl 给材质名就在两头和拐角后各加一道法兰"""
    P = [pts[0]]; J = [(pts[0], pts[1])]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, v = V3(b, a), V3(b, c); lu, lv = math.dist(a, b), math.dist(b, c); f = min(fil, lu * .48, lv * .48); s = tuple(b[i] + u[i] / lu * f for i in range(3)); e = tuple(b[i] + v[i] / lv * f for i in range(3)); J.append((e, c))
        for q in range(6): t = q / 5; P.append(tuple((1 - t) ** 2 * s[i] + 2 * t * (1 - t) * b[i] + t * t * e[i] for i in range(3)))
    P.append(pts[-1]); J.append((pts[-1], pts[-2])); u = nrm(V3(P[0], P[1])); s = nrm(crs(u, (0, 0, 1) if abs(u[2]) < .9 else (0, 1, 0))); vs = []
    for i, p in enumerate(P):
        u = nrm(V3(P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)])); d = sum(a * b for a, b in zip(s, u)); s = nrm(tuple(s[j] - u[j] * d for j in range(3))); t = crs(u, s); vs += [tuple(p[j] + r * (s[j] * math.cos(q * TAU / n) + t[j] * math.sin(q * TAU / n)) for j in range(3)) for q in range(n)]
    c = len(P); m.add(k, vs, [(i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q) for i in range(c - 1) for q in range(n)] + [tuple(range(n - 1, -1, -1)), tuple((c - 1) * n + q for q in range(n))])
    if fl:
        for p, q in J: u = nrm(V3(p, q)); tube(m, fl, [p, tuple(p[i] + u[i] * r * .7 for i in range(3))], r * 1.32, n)
def lathe(m, k, x, y, prof, n=16, a0=0, a1=None):
    """(半径, 高) 的轮廓转一圈；给了 a1 就只转一段（度）"""
    full = a1 is None; a1 = a0 + 360 if full else a1; c = n if full else n + 1; A = [rad(a0 + (a1 - a0) * i / n) for i in range(c)]; v = [(x + r * math.cos(a), y + r * math.sin(a), z) for r, z in prof for a in A]; f = [(i * c + j, i * c + (j + 1) % c, (i + 1) * c + (j + 1) % c, (i + 1) * c + j) for i in range(len(prof) - 1) for j in range(n)]
    if full: f.append(tuple((len(prof) - 1) * c + j for j in range(c)))
    m.add(k, v, f)
def hoop(m, k, x, y, r0, r1, z0, z1, a0=0, a1=360, n=56):
    """一圈（或一段）方截面的环：r0 里、r1 外"""
    n = max(3, round(n * (a1 - a0) / 360)); A = [rad(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; v = [(x + r * math.cos(a), y + r * math.sin(a), z) for a in A for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))]; m.add(k, v, [(4 * i + q, 4 * i + (q + 1) % 4, 4 * i + 4 + (q + 1) % 4, 4 * i + 4 + q)[::-1] for i in range(n) for q in range(4)] + [(0, 1, 2, 3), (4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n)])
def truss(m, k, p, q, w, w1=None, b=.009, n=5):
    """桁架：四根弦杆加之字斜杆，w 起头宽、w1 末端宽"""
    w1 = w1 or w; u = nrm(V3(p, q)); s = (1, 0, 0) if abs(u[2]) > .96 else nrm(crs(u, (0, 0, 1))); t = crs(s, u); C = lambda f, a, c: tuple(p[i] + (q[i] - p[i]) * f + (s[i] * a + t[i] * c) * (w + (w1 - w) * f) / 2 for i in range(3)); K = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for a in K: bar(m, k, C(0, *a), C(1, *a), b * 1.15)
    for i in range(n):
        for j in range(4): a, c = K[j], K[(j + 1) % 4]; a, c = (a, c) if (i + j) % 2 else (c, a); bar(m, k, C(i / n, *a), C((i + 1) / n, *c), b * .8)
def clip(P, C):
    """凸多边形 C（逆时针）裁 P"""
    for (x0, y0), (x1, y1) in zip(C, C[1:] + C[:1]):
        s = lambda p: (x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0); o = []
        for a, b in zip(P, P[1:] + P[:1]):
            u, v = s(a), s(b)
            if u >= 0: o.append(a)
            if (u >= 0) != (v >= 0): t = u / (u - v); o.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        P = o
        if len(P) < 3: return []
    return P
def pick(r, pal): return r.choices([k for k, _ in pal], [w for _, w in pal])[0]
def floor(m, r, C, z, pal, sx, sy, gap=.0045, th=.004, seam='gapw', even=False):
    """一片地或一片顶：错缝铺的钢板，缝比板暗一点"""
    xs, ys = [p[0] for p in C], [p[1] for p in C]; y = min(ys) + r.uniform(-.4, 0) * sy; m.prism(seam, C, z - .012, z)
    while y < max(ys):
        d = sy * r.uniform(.7, 1.3); x = min(xs) - r.uniform(0, sx)
        while x < max(xs):
            w = sx * r.uniform(.6, 1.6); P = clip([(x, y), (x + w - gap, y), (x + w - gap, y + d - gap), (x, y + d - gap)], C); x += w
            if P: m.prism(pick(r, pal), P, z, z + th * (r.choice((1, 1, 1, 1.8)) if not even else r.choice((1, 1, 1, 1.8)) * 0 + 1))
        y += d
def rail(m, k, p, q, h=.020, sp=.045, b=.0055, two=True):
    """栏杆：横管加立柱"""
    L = math.dist(p, q); n = max(1, round(L / sp)); up = lambda P, d: (P[0], P[1], P[2] + d); bar(m, k, up(p, h), up(q, h), b * 1.3); two and bar(m, k, up(p, h * .5), up(q, h * .5), b)
    for i in range(n + 1): a = tuple(p[j] + (q[j] - p[j]) * i / n for j in range(3)); bar(m, k, a, up(a, h), b)
def ringrail(m, k, x, y, R, z, a0, a1, h=.018, b=.006, sp=9):
    n = max(1, round((a1 - a0) / sp)); A = [rad(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; hoop(m, k, x, y, R - b / 2, R + b / 2, z + h - b, z + h, a0, a1)
    for a in A: X, Y = x + R * math.cos(a), y + R * math.sin(a); bar(m, k, (X, Y, z), (X, Y, z + h), b * .9)
def stair(m, p, q, w=.020, k='orange', legs=None):
    """贴着桶斜上去的楼梯：两根斜梁、踏步、扶手，高的一头有架子撑到地"""
    d = V3(p, q); l = math.hypot(d[0], d[1]); sx, sy = -d[1] / l * w / 2, d[0] / l * w / 2; n = max(3, round(math.dist(p, q) / .014)); H = .020
    for s in (-1, 1):
        a, b = (p[0] + sx * s, p[1] + sy * s, p[2]), (q[0] + sx * s, q[1] + sy * s, q[2]); bar(m, k, a, b, .0055, .008); bar(m, k, (*a[:2], a[2] + H), (*b[:2], b[2] + H), .0055)
        for f in (0, .25, .5, .75, 1): c = tuple(a[j] + (b[j] - a[j]) * f for j in range(3)); bar(m, k, c, (*c[:2], c[2] + H), .005)
    for i in range(n): f = (i + .5) / n; c = tuple(p[j] + d[j] * f for j in range(3)); bar(m, 'pipe2', (c[0] - sx, c[1] - sy, c[2]), (c[0] + sx, c[1] + sy, c[2]), .007, .003)
    if legs is not None: x, y, z = q; e = (d[0] / l * .02, d[1] / l * .02); truss(m, k, (x + e[0], y + e[1], legs), (x + e[0], y + e[1], z), .026, b=.0062, n=max(2, round((z - legs) / .035))); m.box(k, x + e[0], y + e[1], z - .003, .036, .036, .005); rail(m, k, (x + e[0] - .016, y + e[1] - .016, z), (x + e[0] + .016, y + e[1] - .016, z), .018, .016, .005)

# ---------- 桶身：一圈圈断断续续、上下错开的钢板 ----------
def skin(m, r, x, y, z0, z1, R0, R1, pal, hot=(), a0=170, a1=386, da=3., dz=.0115, course=(5, 9), seg=(8, 26), holes=(), gap=.0068, ribs=.12, streak=10, deep=.055, seams=.86, back=None, vert=.6, step=(5, 20)):
    """z0～z1、半径 R0（下）到 R1（上）的一节桶身。holes：[(角0, 角1, 高0, 高1)] 挖掉的地方。hot：偶尔出现的鲜橙窄条"""
    nc = round((a1 - a0) / da); da = (a1 - a0) / nc; nr = max(2, round((z1 - z0) / dz)); dz = (z1 - z0) / nr; Rz = lambda j: R0 + (R1 - R0) * j / nr
    base = []; b = 0                                              # 分层线：每条线走一段就上下错几格，画出阶梯状的缝
    while True:
        b += r.randint(*course)
        if b > nr - 3: break
        base.append(b)
    Ls = []; prev = [0] * nc
    for b in base:
        row = []; h = b
        while len(row) < nc: h = b + r.choice((0, 0, 1, -1, 2, -2)); row += [h] * r.randint(*step)
        row = [max(p + 1, min(h, nr - 1)) for p, h in zip(prev, row)]; Ls.append(row); prev = row
    K = len(Ls) + 1; cuts = []; info = {}; hs = []; vs = []
    for k in range(K):
        s = []; i = 0
        while len(s) < nc: s += [i] * r.randint(*seg); i += 1
        cuts.append(s[:nc]); vs.append([r.random() < vert for _ in range(i + 1)]); f = []
        while len(f) < nc: f += [r.random() < seams] * r.randint(8, 24)
        hs.append(f)
        for q in range(i + 1): info[k, q] = [pick(r, pal), r.choice((0, 0, .004, .008)), r.random() < ribs, r.choice(hot) if hot and r.random() < .22 else None, r.random() < .5]
    kk = [[sum(L[c] <= j for L in Ls) for c in range(nc)] for j in range(nr)]; hol = [[any(p <= a0 + (c + .5) * da <= q and u <= z0 + (j + .5) * dz <= v for p, q, u, v in holes) for c in range(nc)] for j in range(nr)]
    CS = [(math.cos(rad(a0 + c * da)), math.sin(rad(a0 + c * da))) for c in range(nc + 1)]; T = lambda R, a, z: (x + R * math.cos(rad(a)), y + R * math.sin(rad(a)), z); ga = math.degrees(gap / 2 / R0)
    for j in range(nr):
        for c in range(nc):
            A, B, Z, Y = a0 + c * da, a0 + (c + 1) * da, z0 + j * dz, z0 + (j + 1) * dz; Rb, Rt = Rz(j), Rz(j + 1); D = deep if hol[j][c] else .013; (ca, sa), (cb, sb) = CS[c], CS[c + 1]; m.add('hole' if hol[j][c] else 'seam', [(x + (Rb - D) * ca, y + (Rb - D) * sa, Z), (x + (Rb - D) * cb, y + (Rb - D) * sb, Z), (x + (Rt - D) * cb, y + (Rt - D) * sb, Y), (x + (Rt - D) * ca, y + (Rt - D) * sa, Y)], [(0, 1, 2, 3)])
            if hol[j][c]: continue
            k = kk[j][c]; s = cuts[k][c]; mt, e, rib, ht, tp = info[k, s]; g = [0, 0, 0, 0]; w = [0, 0, 0, 0]       # 左 右 下 上：要不要留缝、要不要侧面
            for i, (dj, dc) in enumerate(((0, -1), (0, 1), (-1, 0), (1, 0))):
                J, Cc = j + dj, c + dc
                if not (0 <= J < nr and 0 <= Cc < nc): w[i] = i > 1; continue
                if hol[J][Cc]: w[i] = 2; continue
                k2 = kk[J][Cc]; s2 = cuts[k2][Cc]
                if (k, s) == (k2, s2): continue
                w[i] = 1
                if k != k2: g[i] = hs[min(k, k2)][c] and (i > 1 or hs[min(k, k2)][Cc])
                else: g[i] = vs[k][min(s, s2)]
            A2, B2 = A + ga * g[0], B - ga * g[1]; Z2, Y2 = Z + gap / 2 * g[2], Y - gap / 2 * g[3]; edge = (kk[min(j + 1, nr - 1)][c] != k or kk[min(j + 2, nr - 1)][c] != k) if tp else (kk[max(j - 1, 0)][c] != k or kk[max(j - 2, 0)][c] != k)
            if ht and edge: mt = ht
            if rib and c % 2: mt = RIB.get(mt, mt)
            v = [T(Rb + e, A2, Z2), T(Rb + e, B2, Z2), T(Rt + e, B2, Y2), T(Rt + e, A2, Y2)]; m.add(mt, v, [(0, 1, 2, 3)])
            for i, (p, q) in enumerate(((3, 0), (1, 2), (0, 1), (2, 3))):
                if w[i]: dd = deep if w[i] == 2 else .013; h = lambda a: (x + (a[0] - x) * (1 - (dd + e) / Rb), y + (a[1] - y) * (1 - (dd + e) / Rb), a[2]); m.add('seam' if w[i] == 2 else mt, [v[p], v[q], h(v[q]), h(v[p])], [(3, 2, 1, 0)])
    for _ in range(streak):                                       # 竖着往下淌的锈水
        c = r.randrange(nc); j = r.randrange(nr // 2, nr); l = r.randint(4, 11); A = a0 + (c + r.random() * .5) * da; q = math.degrees(.0068 / R0)
        if any(hol[i][c] for i in range(max(0, j - l), j + 1)): continue
        z, zz = z0 + max(0, j - l) * dz, z0 + (j + 1) * dz - gap / 2; m.add('rust3' if pal[0][0] != 'rust' else 'seam', [T(R0 + .0095, A, z), T(R0 + .0095, A + q, z), T(R1 + .0095, A + q, zz), T(R1 + .0095, A, zz)], [(0, 1, 2, 3)])
    lathe(m, back or pal[0][0], x, y, [(R0, z0), (R1, z1)], 16, a1, a0 + 360)
RIB = {'tan': 'tan3', 'tan2': 'tan', 'tan3': 'tan4', 'blue': 'blue3', 'blue2': 'blue', 'blue4': 'blue2', 'rust': 'rust2', 'rust2': 'rust3', 'rust4': 'rust2', 'rust5': 'rust4', 'iron': 'iron3', 'iron2': 'iron', 'iron4': 'iron2', 'hot': 'rust', 'hot2': 'hot'}
def lid(m, r, x, y, R, z, pal, rim, h=.012, w=.012, sx=.065, sy=.036, seam='gapw'):
    """桶顶：错缝钢板，外面一圈晒亮的翻边"""
    C = poly(40, R - .002, 0, x, y); floor(m, r, C, z, pal, sx, sy, seam=seam); hoop(m, rim, x, y, R - w + .006, R + .008, z - .012, z + h)
def glow(m, x, y, z, w=.009, h=.011): m.box('glow', x, y, z, w, .003, h)

# ---------- 桶顶伸出来的“树杈” ----------
def tray(m, x, y, z, w, d, a, kind):
    """平盘：hex 是薄的六角板，lou 是几层百叶叠起来"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y: (x + ca * X - sa * Y, y + sa * X + ca * Y)
    if kind == 'hex':
        H = lambda s: [T(X * w / 2 * s, Y * d / 2 * s) for X, Y in ((-1, 0), (-.62, -1), (.62, -1), (1, 0), (.62, 1), (-.62, 1))]; m.prism('trayd', H(.84), z, z + .008); m.prism('tray', H(1), z + .008, z + .014)
        for i in range(6): X = -.55 + i * .22; m.beam('trayd', (*T(X * w / 2, -d * .46), z + .014), (*T(X * w / 2, d * .46), z + .014), .0065, .003)
        m.beam('pale', (*T(-w * .31, -d * .5), z + .009), (*T(w * .31, -d * .5), z + .009), .005, .006); m.beam('iron4', (*T(-w * .45, 0), z + .014), (*T(w * .45, 0), z + .014), .008, .005)
    else:
        for i, (s, o) in enumerate(((.80, .010), (.92, 0), (1, -.008))): m.box('trayd' if i < 2 else 'tray', *T(o, o), z + i * .012, w * s, d * s, .006, a)
        n = max(4, round(w / .022)); [m.beam('trayd', (*T(-w / 2 + (i + .5) * w / n - .008, -d * .5 - .006), z + .030), (*T(-w / 2 + (i + .5) * w / n - .008, d * .48 - .008), z + .030), .0065, .003) for i in range(n)]
        for X in (-.36, .36): m.box('trayd', *T(X * w, 0), z, .010, d * .7, .024, a)
        m.beam('pale', (*T(-w * .5 - .008, -d * .5 - .008), z + .024), (*T(w * .5 - .008, -d * .5 - .008), z + .024), .005, .006)
def tree(m, p, arms, r=.012, k='pipe', foot=.03):
    """一丛弯臂：arms 是 [(拐点…, 盘宽, 盘深, 转角, 样式)]，拐点相对树根"""
    x, y, z = p; lathe(m, 'iron2', x, y, [(foot, z - .01), (foot, z + .012), (foot * .7, z + .022), (foot * .6, z + .035)], 12)
    for pts, w, d, a, kind in arms:
        P = [(x + X, y + Y, z + Z) for X, Y, Z in pts]; tube(m, k, P, r, 8, .026, 'iron2'); tray(m, *P[-1], w, d, a, kind); X, Y, Z = P[-2]; bar(m, 'iron2', (X, Y, Z), (P[-1][0] + w * .3 * math.cos(a), P[-1][1] + w * .3 * math.sin(a), P[-1][2]), .0065)

# ---------- 底盘和巨轮 ----------
def wheel(m, x, y, R, t, ns=True, sg=-1):
    """巨轮：粗胎纹、凹进去的轮毂、八根辐条、一圈螺栓。ns=True 轮面朝南北；sg 是露在外面那一面的方向；(x, y) 是外侧面的中心"""
    P = (lambda q, a, s: (x + q * math.cos(a), y - sg * s, R + q * math.sin(a))) if ns else (lambda q, a, s: (x - sg * s, y + q * math.cos(a), R + q * math.sin(a))); n = 26
    def rev(k, prof): v = [P(q * R, i * TAU / n, s) for q, s in prof for i in range(n)]; m.add(k, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)])
    def blk(k, q0, q1, a0, a1, s0, s1): v = [P(q * R, a, s) for s in (s0, s1) for q, a in ((q0, a0), (q1, a0), (q1, a1), (q0, a1))]; m.add(k, v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    rev('tyre', [(.62, .006), (.67, 0), (.86, .002), (.93, .012), (.93, t)]); rev('wallr', [(.70, .002), (.70, -.003), (.76, -.003), (.76, .002)]); rev('under', [(.62, .006), (.62, .034), (.0, .034)]); rev('rim', [(.53, .034), (.53, .006), (.63, .002), (.63, .010)])
    for i in range(n):
        a = i * TAU / n; b = TAU / n
        for j in range(3): o = b * .5 * (j % 2); blk('lug', .84 if j == 0 else .9, 1, a + o, a + o + b * .60, (-.003, t * .36, t * .69)[j], (t * .32, t * .65, t)[j])
    for i in range(8): a = i * TAU / 8 + .2; blk('rim', .20, .56, a - .10, a + .10, .012, .028)
    rev('rim', [(.34, .028), (.34, .008), (.26, .004)]); rev('hub', [(.26, .02), (.26, -.004), (.18, -.012), (0, -.012)])
def edge(p, q, sp, r=None):
    """沿一条边分段：中点 x, y、段长、朝向、外法线"""
    L = math.dist(p, q); a = math.atan2(q[1] - p[1], q[0] - p[0]); u = 0
    while u < L - .004:
        w = min(sp * (r.uniform(.6, 1.5) if r else 1), L - u); w = L - u if L - u - w < sp * .3 else w; f = (u + w / 2) / L; yield p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, w, a, (math.sin(a), -math.cos(a)); u += w
def shrink(P, d): c = [(x - math.copysign(d, x), y - math.copysign(d, y)) for x, y in P]; return c
def chassis(m, r):
    lo, up, dk = OUT, shrink(OUT, .030), shrink(OUT, .034); m.prism('under', shrink(OUT, .03), .145, .20); m.prism('iron3', lo, .160, .200); m.prism('iron4', shrink(OUT, .002), .198, .206); m.prism('iron3', up, .20, DK - .012)
    for (p, q), (P, Q) in list(zip(zip(lo, lo[1:] + lo[:1]), zip(up, up[1:] + up[:1]))):
        if (p[1] + q[1]) > .6: continue                           # 北边看不见，不做细
        for x, y, w, a, n in edge(p, q, .10, r): k = r.choices(('iron', 'iron2', 'iron3', 'conc2', 'rust3'), (5, 5, 3, 1.5, 1.2))[0]; m.box(k, x + n[0] * .003, y + n[1] * .003, .162, w - .006, .008, .036, a)
        for x, y, w, a, n in edge(p, q, .05): m.box('iron2', x + n[0] * .006, y + n[1] * .006, .150, .009, .014, .056, a)          # 托着走道的短梁
        rail(m, 'iron4', (*[c * .996 for c in p], .206), (*[c * .996 for c in q], .206), .018, .05, .005, False)
        for x, y, w, a, n in edge(P, Q, .11, r):                  # 上层下半：一块块钢板，偶尔一块锈橙
            k = r.choices(('iron2', 'conc2', 'iron4', 'rust2', 'hot', 'iron', 'rust4', 'rust3'), (5, 4, 4, 1.6, .7, 4, 1, 1.4))[0]; e = r.choice((.002, .005)); X, Y = x + n[0] * (e + .0055), y + n[1] * (e + .0055); m.box(k, x + n[0] * e, y + n[1] * e, .208, w - .006, .010, .030, a); c = r.random(); tx, ty = math.cos(a), math.sin(a)
            if c < .28: m.box('hole', X, Y, .212, w * .45, .003, .020, a); [m.box('pipe', X + tx * s * w, Y + ty * s * w, .211, .005, .007, .022, a) for s in (-.12, 0, .12)]
            elif c < .36: m.box('yellow', X, Y, .212, w * .5, .003, .018, a)
        for x, y, w, a, n in edge(P, Q, .15, r):                  # 上层上半：一长条一长条，开成排的小方窗
            k = r.choices(('conc2', 'iron4', 'iron2', 'rust2', 'rust4', 'rust3', 'hot'), (4, 4, 4, 2, 2, 1.4, .5))[0]; e = r.choice((.003, .006)); X, Y = x + n[0] * (e + .0055), y + n[1] * (e + .0055); m.box(k, x + n[0] * e, y + n[1] * e, .246, w - .006, .010, .036, a); tx, ty = math.cos(a), math.sin(a); c = r.random(); g = int((w - .02) / .021)
            if c > .7: [m.box('iron3', X + tx * s * w, Y + ty * s * w, .249, .005, .004, .030, a) for s in (-.3, -.1, .1, .3)]
            if c < .7: [m.box('hole', X + tx * (i - (g - 1) / 2) * .021, Y + ty * (i - (g - 1) / 2) * .021, .258, .0085, .003, .010, a) for i in range(g) if r.random() < .86]
        for z, k, w, o in ((.242, 'pipe', .008, .006), (.206, 'pipe2', .008, .010), (DK - .010, 'iron4', .014, .004)): bar(m, k, (P[0] * (1 + o), P[1] * (1 + o), z), (Q[0] * (1 + o), Q[1] * (1 + o), z), w)
        rail(m, 'orange', (*[c * .992 for c in P], DK), (*[c * .992 for c in Q], DK), .023, .045, .0062)
    for x, w in ((-.56, .07), (.03, .05), (.44, .08)): m.box('yellow', x, -.5235, .211, w, .004, .024); m.box('iron3', x, -.526, .220, w * .6, .003, .006)          # 几块工程黄的围裙板
    floor(m, r, dk, DK - .006, (('street', 6), ('street2', 3), ('street3', 3), ('r4', .3)), .085, .05, .0045, .006)
    # 车轮：南边一排九只，东西两头各三只，北边一排只给个影子
    for i in range(9): x = -.90 + i * .225; wheel(m, x, -.640, .104, .155); bar(m, 'iron3', (x, -.5, .1), (x, .5, .1), .05)
    for x in (-.45, 0, .45): wheel(m, x, .62, .10, .12, True, 1)
    for y in (-.23, .015, .26): wheel(m, 1.050, y, .10, .13, False, 1); wheel(m, -1.050, y, .10, .13, False, -1)
    for i in range(8):                                            # 轮子之间的斜撑和减震筒
        x = -.7875 + i * .225
        for s in (-1, 1): bar(m, 'pipe', (x + s * .062, -.535, .155), (x - s * .012, -.535, .030), .011); bar(m, 'iron4', (x + s * .02, -.50, .155), (x + s * .02, -.50, .02), .014)
        m.box('iron4', x, -.535, .022, .055, .03, .020); m.box('rust2', x, -.53, .075, .034, .03, .034); tube(m, 'copper', [(x, -.552, .160), (x, -.552, .105)], .009, 8)
    m.box('iron3', 0, 0, .06, 1.7, .5, .1)

# ---------- 四只大桶 ----------
def drum_tan(m, r):
    x, y, R, T = L_; p = (('tan', 6), ('tan2', 3.5), ('tan3', 2.5), ('tan4', .7)); S = lambda *a, **k: skin(m, r, x, y, *a, **k)
    S(DK, .52, R, R, p, holes=((206, 233, .462, .506), (206, 215, .40, .47), (222, 236, .392, .424), (243, 252, .35, .40), (256, 287, .458, .488), (278, 287, .458, .516), (292, 300, .40, .44), (318, 326, .44, .48)), back='tan3', streak=7)
    hoop(m, 'tan2', x, y, R - .03, R + .004, .518, .530); S(.530, .635, R * .935, R * .935, p, course=(4, 6), holes=((204, 210, .55, .60), (246, 249, .555, .605), (312, 322, .56, .58)), streak=5, back='tan3'); hoop(m, 'tan2', x, y, R * .86, R * .95, .633, .643); S(.643, T, R * .875, R * .875, p, course=(3, 5), holes=((302, 318, .668, .682),), streak=4, back='tan3')
    lid(m, r, x, y, R * .875, T, (('tantop', 8), ('r2', 1), ('tan2', 1.6)), 'tan2'); clutter(m, r, poly(20, R * .80, 0, x, y), T + .004, 8, (('r1', 2), ('tantop', 3), ('r4', 1)), (('tan3', 3), ('w3', 2), ('conc2', 2)), avoid=((x - .075, y, .09, .09),))
    for a, z in ((240, .475), (249, .425), (305, .40)): q = R + .010; glow(m, x + q * math.cos(rad(a)), y + q * math.sin(rad(a)), z, .008, .010)
    warts(m, r, x, y, R * .935, .535, .63, 5, (('tan3', 2), ('conc2', 1), ('tan4', 1))); warts(m, r, x, y, R * .875, .65, .71, 4, (('tan3', 2), ('conc2', 1)), 230, 345); warts(m, r, x, y, R, .33, .50, 4, (('tan4', 2), ('conc2', 1)), 290, 350)
    for a, h, q in ((262, .435, .020), (276, .450, .021)): X, Y = x + (R + .014) * math.cos(rad(a)), y + (R + .014) * math.sin(rad(a)); lathe(m, 'conc2' if a < 270 else 'pipe2', X, Y, [(q, DK), (q, h), (q * .8, h + .010), (0, h + .015)], 14); [lathe(m, 'iron2', X, Y, [(q * 1.1, z), (q * 1.1, z + .006)], 14) for z in (h - .03, h - .08)]      # 贴着墙的两只圆顶立罐
    for o in (0, .016): tube(m, 'pipe' if o else 'pipe2', [(x + .105 + o, y - R * .86, .36), (x + .105 + o, y - R * .86, .60), (x + .105 + o, y - R * .72, .60), (x + .105 + o, y - R * .72, T + .018), (x + .105 + o, y - .05, T + .018), (x + .105 + o, y - .05, T)], .0062, 8, .016)
    tree(m, (x - .080, y + .005, T), [([(0, 0, .03), (0, 0, .085), (.040, -.018, .105), (.040, -.018, .145)], .175, .092, .25, 'hex'), ([(-.01, -.02, .02), (-.07, -.05, .045), (-.12, -.07, .045), (-.12, -.07, .075)], .135, .078, .1, 'hex'), ([(.0, .03, .02), (-.03, .07, .05), (-.06, .11, .05), (-.06, .11, .10)], .105, .062, -.2, 'hex')])
    for i, a in enumerate((188, 194, 200)): X, Y = x + (R + .008) * math.cos(rad(a)), y + (R + .008) * math.sin(rad(a)); tube(m, ('iron2', 'pipe', 'iron2')[i], [(X, Y, .45 + i * .05), (X, Y, T + .006), (x - .08, y, T + .018)], .0085, 8, .025)
    for i in range(3): m.box('blue4', x + .152 - i * .010, y - .050 - i * .026, T - .05, .010, .018, .085 - i * .016)           # 右肩上三片灰板
def drum_blue(m, r):
    x, y, R, T = B_; p = (('blue', 5), ('blue2', 4), ('blue3', 3), ('blue4', 2), ('rust2', .5), ('rust4', .3)); S = lambda *a, **k: skin(m, r, x, y, *a, **k); on = lambda a, q: (x + q * math.cos(rad(a)), y + q * math.sin(rad(a)))
    lathe(m, 'blue3', x, y, [(R - .045, DK), (R - .045, .50)], 40)                                                         # 最下一节缩进去，立着柱子和罐
    for a in range(176, 384, 5): X, Y = on(a, R - .035); m.box(r.choice(('blue2', 'blue4', 'blue', 'pipe')), X, Y, DK, .010, .010, .20, rad(a))
    for a, q in ((222, .024), (234, .026), (209, .018)): X, Y = on(a, R - .012); lathe(m, 'conc2', X, Y, [(q, DK), (q, .44), (q * .7, .452)], 14); [lathe(m, 'iron2', X, Y, [(q * 1.08, z), (q * 1.08, z + .006)], 14) for z in (.34, .39, .42)]
    hoop(m, 'blue3', x, y, R - .06, R + .006, .488, .502); S(.50, .612, R, R, p, course=(3, 5), seg=(6, 20), seams=.92, vert=.7, gap=.0075, streak=8); warts(m, r, x, y, R * .955, .84, .97, 13, (('blue2', 2), ('blue4', 2), ('rust2', 1), ('conc2', 1)), 200, 360); warts(m, r, x, y, R * .985, .69, .80, 7, (('blue2', 2), ('blue4', 1), ('rust2', 1)), 300, 360); warts(m, r, x, y, R, .51, .60, 5, (('blue2', 2), ('blue4', 1)), 200, 255)
    for z, q, k in ((.612, .014, 'blue3'), (.627, .004, 'blue4'), (.642, .018, 'blue2'), (.657, .006, 'blue3'), (.670, .012, 'blue4')): hoop(m, k, x, y, R - .05, R + q, z, z + .008)
    lathe(m, 'seam', x, y, [(R - .012, .61), (R - .012, .69)], 40); S(.680, .815, R * .985, R * .985, p, course=(3, 5), seg=(6, 20), step=(4, 14), seams=.92, vert=.7, gap=.0075, holes=((262, 281, .70, .80),), streak=8, deep=.07)
    for j in range(8):                                            # 蜂窝孔板：左前方一片，孔错开排
        for i in range(24):
            a = 195 + (i + (j % 2) * .5) * 2.75
            if a > 259 - j * 3: continue
            z = .690 + j * .0148; P = [on(a + dx, R * .985 + .0125) + (z + dz,) for dx, dz in ((-.92, 0), (-.46, -.0048), (.46, -.0048), (.92, 0), (.46, .0048), (-.46, .0048))]; m.add('hole', P, [(0, 1, 2, 3, 4, 5)])
    hoop(m, 'blue4', x, y, R * .985, R * .985 + .0108, .682, .806, 193, 261); hoop(m, 'blue2', x, y, R - .06, R + .022, .815, .824); ringrail(m, 'iron4', x, y, R + .018, .824, 176, 384)
    S(.824, T - .006, R * .955, R * .955, p, course=(3, 5), seg=(6, 20), step=(4, 14), seams=.92, vert=.7, gap=.0075, hot=('blue4', 'blue3'), holes=((222, 240, .872, .892), (222, 227, .85, .892), (300, 308, .90, .95), (322, 334, .86, .876)), streak=9); hoop(m, 'blue4', x, y, R * .9, R * .975, .935, .942)
    lid(m, r, x, y, R * .955, T, (('bluetop', 7), ('bluetop2', 4), ('conc', .8)), 'blue4', .016, .014, .065, .038, 'gapc')
    X, Y = on(302, R + .014); tube(m, 'copper', [(X, Y, .58), (X, Y, T + .045), (X - .045, Y + .07, T + .045), (X - .045, Y + .07, T)], .0125, 10, .032); [lathe(m, 'rust3', X, Y, [(.0165, z), (.0165, z + .008)], 12) for z in (.64, .69, .74, .79, .84, .89, .94, .99)]          # 右边那根锈橙竖管
    # 肩上挑出来的平台：西南两块盘，中间一片机械
    for a, z, w, d in ((214, .79, .13, .075), (199, .87, .115, .07)): X, Y = on(a, R + .042); tray(m, X, Y, z + .03, w, d, rad(a - 180), 'hex'); tube(m, 'pipe2', [on(a, R - .02) + (z - .05,), on(a, R + .042) + (z - .05,), on(a, R + .042) + (z + .03,)], .0105, 8, .025, 'iron2'); bar(m, 'iron2', on(a, R) + (z - .02,), on(a, R + .07) + (z + .028,), .008)
    X, Y = on(246, R + .010); m.add('rust4', [(X - .035, Y + .01, .800), (X + .035, Y - .010, .800), (X + .03, Y + .02, .72), (X + .005, Y + .02, .72), (X - .035, Y + .05, .80), (X + .035, Y + .05, .80)], [(0, 1, 2, 3), (0, 3, 4), (1, 5, 2), (0, 4, 5, 1)])                                                            # 斜的料斗
    for i, (a, z0, z1, q, k) in enumerate(((261.5, .60, .87, .009, 'pipe'), (265.5, .60, .84, .0125, 'pipe2'), (269.5, .60, .885, .008, 'iron4'), (273, .60, .85, .011, 'pipe'), (277, .60, .87, .009, 'copper'), (280.5, .60, .83, .0105, 'pipe'))): X, Y = on(a, R + .008); tube(m, k, [(X, Y, z0), (X, Y, z1), on(a, R - .05) + (z1,)], q, 8, .025, 'iron2')
    hoop(m, 'conc', x, y, R - .01, R + .056, .846, .853, 255, 297); ringrail(m, 'yellow', x, y, R + .052, .853, 255, 297, sp=6)
    for a in (258, 267, 276, 285, 294): bar(m, 'iron2', on(a, R - .01) + (.80,), on(a, R + .050) + (.846,), .0075)
    truss(m, 'yellow', on(287, R + .03) + (.60,), on(287, R + .03) + (.846,), .022, b=.006, n=9); [m.box(k, *on(a, R + .024), .853, .022, .018, .018, rad(a + 90)) for a, k in ((262, 'conc2'), (271, 'rust2'), (291, 'pipe'))]
    # 顶上：钢格走道、箱子、弯管、两丛树杈
    m.box('iron4', x + .005, y - .13, T + .004, .036, .22, .008); [m.box('iron3', x + .005, y - .232 + i * .0145, T + .012, .030, .0055, .002) for i in range(15)]; [rail(m, 'copper', (x + s, y - .235, T + .012), (x + s, y - .03, T + .012), .020, .035) for s in (-.014, .024)]
    A = [(x + .005, y - .13, .06, .24), (x + .01, y + .05, .15, .13), (x - .175, y + .07, .10, .10), (x + .18, y + .07, .10, .10), (x + .15, y - .13, .12, .10)]
    for X, Y, w, d, h, k, t in ((-.115, -.015, .075, .050, .040, 'blue2', 'bluetop'), (.095, -.035, .045, .060, .045, 'blue2', 'bluetop2'), (.085, .155, .08, .05, .045, 'blue', 'bluetop'), (-.06, .17, .10, .045, .035, 'blue2', 'r4')): m.box(k, x + X, y + Y, T, w, d, h); m.box(t, x + X, y + Y, T + h, w + .005, d + .005, .004); [m.box('iron3', x + X + (i - 1) * w * .3, y + Y - d / 2 - .001, T + h * .3, w * .16, .002, h * .5) for i in range(3)]; A.append((x + X, y + Y, w, d))
    tube(m, 'pipe', [(x - .195, y - .055, T), (x - .195, y - .055, T + .035), (x - .065, y - .185, T + .035), (x - .065, y - .185, T)], .010, 8, .025, 'iron2'); tube(m, 'pipe2', [(x - .180, y - .075, T), (x - .180, y - .075, T + .025), (x - .085, y - .170, T + .025), (x - .085, y - .170, T)], .008, 8, .02); tube(m, 'copper', [(x + .19, y - .06, T), (x + .19, y - .06, T + .03), (x + .10, y - .17, T + .03), (x + .10, y - .17, T)], .009, 8, .02, 'rust3')
    clutter(m, r, poly(24, R * .90, 0, x, y), T + .004, 15, (('bluetop', 4), ('r1', 1.5), ('r4', 3)), (('blue2', 3), ('blue4', 2), ('rust2', 1), ('conc2', 2)), avoid=A)
    tree(m, (x - .175, y + .07, T), [([(0, 0, .03), (0, 0, .085), (-.055, -.03, .105), (-.055, -.03, .14)], .165, .088, .2, 'hex'), ([(.01, .02, .02), (-.03, .07, .06), (-.09, .09, .06), (-.09, .09, .09)], .115, .07, 0, 'hex')])
    tree(m, (x + .185, y + .06, T), [([(0, 0, .03), (0, 0, .075), (.055, -.03, .095), (.055, -.03, .13)], .13, .082, -.15, 'lou'), ([(0, .02, .02), (.02, .07, .05), (.05, .11, .05), (.05, .11, .08)], .10, .06, .2, 'lou')])
def mast(m):
    """通讯塔：桁架塔身，锈黄腰环，两只白圆盘，几块竖着的白长板"""
    x, y, z = B_[0] + .012, B_[1] + .05, B_[3]; m.box('iron2', x, y, z, .12, .10, .010); m.box('r4', x, y, z + .010, .11, .09, .004)
    for a in range(8): t = a * TAU / 8 + .2; m.box('orange' if a % 2 else 'rust2', x + .032 * math.cos(t), y + .032 * math.sin(t), z + .014, .015, .015, .045, t)
    truss(m, 'rust2', (x, y, z + .012), (x, y, z + .19), .056, .040, .0095, 5); truss(m, 'pipe2', (x, y, z + .19), (x, y, z + .262), .036, .020, .0085, 3); m.box('orange', x, y, z + .258, .030, .030, .007); bar(m, 'pale', (x, y, z + .262), (x, y, z + .298), .0085); m.box('red', x, y, z + .290, .013, .013, .010)
    lathe(m, 'orange', x, y, [(.040, z + .060), (.045, z + .062), (.045, z + .072), (.039, z + .074), (.039, z + .080), (.047, z + .082), (.047, z + .093), (.040, z + .095)], 18); lathe(m, 'yellow', x, y, [(.024, z + .095), (.024, z + .108), (.016, z + .112)], 10)
    for q, w in ((.140, .072), (.182, .066)):
        for s in (-1, 1): bar(m, 'pipe2', (x - w, y + s * w * .75, z + q), (x + w, y + s * w * .75, z + q), .0075); bar(m, 'pipe2', (x + s * w, y - w * .75, z + q), (x + s * w, y + w * .75, z + q), .0075); bar(m, 'pipe2', (x, y, z + q), (x + s * w, y - w * .75, z + q), .007)
    for s in (-1, 1): [bar(m, 'pipe2', (x + s * .068, y + t * .052, z + .135), (x + s * .068, y + t * .052, z + .19), .007) for t in (-1, 1)]
    m.box('iron2', x - .036, y - .052, z + .150, .036, .010, .024); m.box('iron2', x + .030, y - .050, z + .146, .020, .010, .034)
    for X, Y, q, h in ((-.082, -.048, .118, .078), (.082, -.048, .130, .084), (.046, -.062, .115, .070), (-.080, .042, .130, .075), (.082, .038, .122, .075), (-.056, -.060, .125, .040), (.022, .028, .222, .050), (-.024, -.022, .236, .045)): m.box('white', x + X, y + Y, z + q, .016, .008, h); m.box('pipe', x + X * .94, y + Y + .008, z + q + .01, .006, .008, h - .02)
    for X, Y, q, R in ((-.010, -.066, .172, .024), (-.004, -.046, .226, .0175)):
        n = 16; v = [(x + X + R * math.cos(i * TAU / n), y + Y + s, z + q + R * math.sin(i * TAU / n) + s * -.2) for s in (0, .010) for i in range(n)] + [(x + X, y + Y - .006, z + q)]; m.add('white', v, [(i, (i + 1) % n, 2 * n) for i in range(n)] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)] + [tuple(range(n, 2 * n))])
LAND = (.1566, -.2824)          # 推进最后停在桶顶这一块钢板上（城的坐标）
def drum_rust(m, r):
    x, y, R, T = O_; p = (('rust', 5), ('rust2', 3.5), ('rust3', 1.8), ('rust4', 3), ('rust5', 2.6), ('hot', .6)); on = lambda a, q: (x + q * math.cos(rad(a)), y + q * math.sin(rad(a))); G = (194, 246); H0 = .458      # 缺口的角度、缺口底
    skin(m, r, x, y, DK, H0, R, R, p, hot=('hot', 'hot', 'hot2'), streak=9, course=(2, 5), seg=(5, 18), step=(3, 13), seams=.9, vert=.72, gap=.0075, holes=((204, 208, .355, .385), (233, 236, .37, .40)))
    skin(m, r, x, y, H0, .575, R, R, (('rust', 5), ('rust2', 4), ('rust4', 3), ('rust5', 1.2), ('hot', .5)), hot=('hot',), course=(2, 4), seg=(6, 20), step=(4, 14), seams=.9, vert=.7, gap=.0075, streak=6, holes=((*G, H0, .58),), deep=.10); skin(m, r, x, y, .575, T, R, R - .024, (('rust4', 4), ('rust', 3), ('rust2', 4)), course=(3, 4), seg=(6, 14), vert=.95, streak=0, holes=((*G, .57, .61),), deep=.075)
    for a0, a1, z0, z1, k in ((262, 292, .528, .560, 'hot2'), (266, 290, .322, .354, 'hot2'), (306, 328, .485, .515, 'hot'), (222, 236, .395, .414, 'hot'), (296, 312, .375, .388, 'hot2'), (246, 262, .425, .438, 'hot')): hoop(m, k, x, y, R - .01, R + .0098, z0, z1, a0, a1)      # 几块特别鲜的橙板
    warts(m, r, x, y, R, .32, .41, 7, (('rust4', 2), ('rust3', 2), ('conc2', 1)), 215, 345); warts(m, r, x, y, R, .44, .56, 6, (('rust4', 2), ('rust3', 2), ('teal', .7)), 258, 350)
    ang = lambda q: math.degrees(math.atan2(q[1] - y, q[0] - x)) % 360; C = [on(a, R - .034) for a in range(0, 360, 5)]; P = [q for q in C if ang(q) > G[1]] + [q for q in C if ang(q) < G[0]]; m.prism('rust3', P + [on(G[0], R - .034), on(G[0], R - .105), on(sum(G) / 2, R - .10), on(G[1], R - .105), on(G[1], R - .034)], .44, T - .006)
    floor(m, r, poly(40, R - .078, 0, x, y), T, (('rusttop', 7), ('r2', 2), ('rust5', 1.2), ('r1', .6)), .06, .034, even=True); hoop(m, 'rusttop', x, y, R - .08, R - .028, T - .010, T + .003, G[1], G[0] + 360); hoop(m, 'rust4', x, y, R - .090, R - .080, T, T + .008); [hoop(m, 'rust2', x, y, R - .079, R - .029, T + .003, T + .0045, a, a + 1.3) for a in range(252, 552, 14)]
    hoop(m, 'rust4', x, y, R - .10, R + .004, H0 - .008, H0 + .002, *G)                                                               # 缺口里：一排拱形立管，后面红的绿的管子
    for a in (197.5, 208, 218.5, 229, 239.5): tube(m, 'rust5', [on(a, R - .006) + (H0,), on(a, R - .006) + (T - .002,), on(a, R - .10) + (T - .002,)], .0085, 8, .055)
    for i in range(10): a = 199 + i * 4.7; X, Y = on(a, R - .070 + (i % 2) * .018); lathe(m, ('teal', 'pipe', 'red', 'teal', 'pipe2')[i % 5], X, Y, [(.0075, H0), (.0075, .595)], 8); i % 3 == 0 and glow(m, *on(a + 3, R - .040), H0 + .012, .008, .010)
    # 顶上：弯进后面大桶的两根粗管、环形平台、箱子
    P_ = 28; tube(m, 'copper', [(x - .050, y - .02, T), (x - .050, y - .02, T + .095), (x - .050, y + .16, T + .095)], .016, P_, .045, 'rust3'); tube(m, 'pipe2', [(x + .010, y - .035, T), (x + .010, y - .035, T + .065), (x + .010, y + .14, T + .065)], .013, P_, .04, 'iron2'); tube(m, 'pipe', [(x + .045, y - .025, T), (x + .045, y - .025, T + .05), (x + .045, y + .12, T + .05)], .010, P_, .03, 'iron2')
    A = [(x - .02, y + .04, .12, .16)]
    for X, Y, w, d, h, k, t in ((-.055, -.110, .062, .034, .026, 'rust2', 'r1'), (.095, -.085, .048, .044, .034, 'conc2', 'rusttop'), (.125, -.005, .036, .056, .026, 'rust3', 'r2')): math.hypot(x + X - LAND[0], y + Y - LAND[1]) > .10 and (m.box(k, x + X, y + Y, T, w, d, h), m.box(t, x + X, y + Y, T + h, w + .005, d + .005, .004)); A.append((x + X, y + Y, w, d))
    lathe(m, 'conc', x + .125, y + .070, [(.022, T), (.022, T + .04), (.019, T + .046), (.012, T + .051), (0, T + .053)], 40); lathe(m, 'iron2', x - .115, y - .03, [(.018, T), (.018, T + .024), (.023, T + .026), (.023, T + .032)], 36); A += [(x + .125, y + .07, .05, .05), (x - .115, y - .03, .05, .05)]
    clutter(m, r, poly(24, R - .092, 0, x, y), T + .004, 9, (('r1', 3), ('rusttop', 4), ('r4', 1)), (('rust2', 3), ('rust3', 2), ('conc2', 2), ('w3', 2)), .012, .032, A, clear=(*LAND, .10))
    ringrail(m, 'orange', x, y, R - .034, T + .003, 250, 382); hoop(m, 'rust3', x, y, R - .02, R + .022, .4185, .4255, 262, 352); hoop(m, 'rusttop', x, y, R - .02, R + .021, .4255, .428, 262, 352); ringrail(m, 'orange', x, y, R + .019, .428, 262, 352, sp=6)
    for a in range(265, 352, 9): bar(m, 'rust3', on(a, R) + (.395,), on(a, R + .018) + (.419,), .006)
def drum_iron(m, r):
    x, y, R, T = R_; p = (('iron', 6), ('iron2', 4), ('iron3', 3), ('iron4', 1.2), ('rust3', .4)); on = lambda a, q: (x + q * math.cos(rad(a)), y + q * math.sin(rad(a)))
    skin(m, r, x, y, DK, T, R, R, p, course=(7, 12), seg=(6, 16), ribs=.3, streak=9, holes=((221, 237, .40, .66),)); lid(m, r, x, y, R, T, (('irontop', 6), ('irontop2', 5), ('conc', 1)), 'iron4', .014, .013, .06, .036, 'gapc')
    for i, a in enumerate(range(294, 386, 5)): X, Y = on(a, R + .008); m.box('iron2' if i % 3 else 'iron4', X, Y, .36, .008, .012, T - .37 - (.03 if i % 4 == 0 else 0), rad(a) + math.pi / 2)                        # 右半边的竖棱
    X = x + .012; Y = y - R; m.box('iron2', X, Y + .012, .375, .150, .060, .285)      # 正面贴着的一整块平板，板上还有细分的板缝
    for i, (a, b, c, d, k) in enumerate(((-.068, .010, .43, .655, 'iron4'), (.014, .068, .52, .655, 'iron2'), (.014, .068, .43, .515, 'iron4'), (-.068, .068, .380, .424, 'iron'))): m.box(k, X + (a + b) / 2, Y - .019, c, b - a - .004, .007, d - c - .004)
    for z in (.47, .51, .55, .59, .63): m.box('iron2', X - .029, Y - .0235, z, .070, .002, .0055)
    m.box('irontop', X, Y + .012, .660, .158, .068, .007); m.box('hole', X + .045, Y - .023, .615, .018, .003, .022); m.box('hole', X + .045, Y - .023, .455, .024, .003, .040); glow(m, X + .045, Y - .026, .620, .008, .009); m.box('rust2', X - .02, Y - .023, .395, .05, .003, .018)
    for a, q in ((223, .007), (227, .009), (231, .006), (235, .008)): X, Y = on(a, R - .02); tube(m, ('pipe', 'copper', 'iron4', 'pipe2')[int(a) % 4], [(X, Y, .36), (X, Y, .68)], q, 8)
    # 顶上：左边一团粗弯管骑在挑出的平板上，右边两三根弯臂托着百叶盘
    m.box('iron4', x - .115, y - .02, T + .012, .19, .19, .010); m.box('irontop', x - .115, y - .02, T + .022, .182, .182, .004); rail(m, 'iron4', (x - .205, y - .108, T + .026), (x - .03, y - .108, T + .026), .018, .03)
    for X, w, h, Y, k, q in ((-.180, .062, .095, -.075, 'copper', .0135), (-.150, .080, .140, -.02, 'pipe', .0165), (-.115, .085, .105, .02, 'pipe2', .0125), (-.165, .07, .085, .055, 'copper', .010)): tube(m, k, [(x + X, y + Y, T + .026), (x + X, y + Y, T + h), (x + X + w, y + Y - .008, T + h), (x + X + w, y + Y - .008, T + .02)], q, 10, .040, 'iron2')
    tube(m, 'pipe', [(x - .06, y - .085, T + .026), (x - .03, y - .085, T + .055), (x + .065, y - .07, T + .025), (x + .065, y - .07, T)], .0105, 8, .025, 'iron2'); lathe(m, 'conc2', x - .045, y + .03, [(.026, T), (.026, T + .045), (.016, T + .055), (0, T + .057)], 14); lathe(m, 'conc2', x - .045, y + .085, [(.02, T), (.02, T + .035), (.012, T + .044), (0, T + .046)], 14)
    clutter(m, r, poly(24, R - .022, 0, x, y), T + .004, 8, (('irontop', 4), ('r4', 3), ('r1', 1)), (('iron2', 3), ('iron4', 2), ('rust3', 1), ('conc2', 2)), .012, .034, ((x - .115, y - .02, .19, .19), (x - .045, y + .05, .06, .11), (x + .075, y + .03, .08, .08), (x + .065, y - .07, .03, .03)))
    tree(m, (x + .075, y + .03, T), [([(0, 0, .03), (0, 0, .06), (-.035, -.005, .08), (-.035, -.005, .155)], .10, .068, 0, 'lou'), ([(.01, 0, .02), (.055, -.01, .04), (.12, -.02, .04), (.12, -.02, .095)], .145, .090, .12, 'lou'), ([(0, .02, .02), (.03, .06, .04), (.08, .10, .04), (.08, .10, .08)], .105, .07, .3, 'lou')])
def small(m, r):
    P = [(('rust4', 4), ('tan3', 3), ('rust2', 3)), (('rust', 4), ('rust2', 3), ('hot', .6)), (('iron4', 3), ('conc2', 4), ('teal', 2)), (('rust2', 4), ('rust4', 3), ('iron4', 2)), (('teal', 5), ('conc2', 2)), (('conc2', 3), ('iron4', 4))]; top = ('rusttop', 'rusttop', 'irontop', 'rusttop', 'irontop', 'r4')
    for (x, y, R, T), p, t in zip(SM, P, top):
        skin(m, r, x, y, DK, T, R, R, p, da=5 if R > .08 else 8, dz=.014, course=(4, 7), seg=(4, 12), streak=4); lid(m, r, x, y, R, T, ((t, 5), ('r2', 2), ('conc', 1)), p[0][0], .010, .010, .05, .03); clutter(m, r, poly(20, R * .88, 0, x, y), T + .004, int(R * 55), ((t, 3), ('r1', 1)), (('iron4', 2), ('conc2', 2), (p[0][0], 2)), .012, .028)
    x, y, R, T = SM[4]; m.box('conc', x, y - .01, DK, .13, .09, .045); m.box('conc2', x - .05, y - .058, DK, .024, .010, .065); m.box('r2', x, y - .01, DK + .045, .136, .096, .005); m.box('hole', x + .02, y - .057, DK + .008, .022, .004, .024); hoop(m, 'conc', x, y, R - .01, R + .010, .405, .414); ringrail(m, 'orange', x, y, R + .008, .414, 180, 380, sp=20)
    x, y, R, T = SM[2]; tree(m, (x, y - .02, T), [([(0, 0, .03), (0, 0, .07), (.05, 0, .085), (.05, 0, .12)], .12, .075, .1, 'lou')], foot=.024)
    x, y, R, T = SM[0]; tree(m, (x, y, T), [([(0, 0, .03), (0, 0, .06), (-.03, -.02, .075), (-.03, -.02, .11)], .11, .07, .1, 'hex')], foot=.024)

# ---------- 平台面上 ----------
def busy(x, y, pad=0): return any(math.hypot(x - a, y - b) < R + pad for a, b, R, _ in (L_, B_, O_, R_, *SM))
def shed(m, r, x, y, z, w, d, h, kind=None, rk=None, wk=None):
    """棚屋、集装箱、雨棚，全都正着放"""
    kind = kind or r.choices(('gable', 'mono', 'flat', 'cont', 'awn'), (3, 4, 5, 2, 1))[0]; wk = wk or r.choice(WALL); rk = rk or r.choices([k for k, _ in ROOF], [q for _, q in ROOF])[0]; S = y - d / 2 - .001
    if kind == 'cont':
        n = 1 + (r.random() < .6) + (r.random() < .3); hh = .017; o = 0
        for i in range(n): k = r.choice(('rust2', 'rust', 'teal', 'tan3', 'iron4', 'rust4', 'w4')); o = r.uniform(-.002, .002); m.box(k, x + o, y, z + i * hh, w, d * .8, hh - .002)
        m.box({'teal': 'r4', 'iron4': 'r4', 'tan3': 'r2', 'w4': 'r4'}.get(k, 'rusttop'), x + o, y, z + n * hh - .002, w, d * .8, .002); [m.box('iron3', x + o + s * w, y - d * .4, z + .003, .004, .002, n * hh - .007) for s in (-.25, .05, .33)]; return
    if kind == 'awn': [m.box('w3', x + a * w * .45, y - d * .42, z, .0055, .0055, h * .86) for a in (-1, 1)]; m.box(wk, x, y + d * .2, z, w * .9, d * .5, h * .9); m.add(rk, [(x - w / 2, y - d / 2, z + h * .86), (x + w / 2, y - d / 2, z + h * .86), (x + w / 2, y + d / 2, z + h * 1.15), (x - w / 2, y + d / 2, z + h * 1.15)], [(0, 1, 2, 3), (3, 2, 1, 0)]); return
    m.box(wk, x, y, z, w, d, h); m.box('hole', x + r.uniform(-.25, .25) * w, S, z, min(.010, w * .3), .003, min(.013, h * .6))
    if h > .032: [m.box('hole', x + s * w, S, z + h * .62, .0075, .003, .0075) for s in (-.28, .05, .34) if r.random() < .7]
    o = .002
    if kind == 'gable': W, D = w / 2 + o, d / 2 + o; H = z + h + d * .30; m.add(rk, [(x + s * W, y + t, g) for s in (-1, 1) for t, g in ((-D, z + h - .001), (0, H), (D, z + h - .001))], [(0, 3, 4, 1), (1, 4, 5, 2)]); m.add(wk, [(x + s * w / 2, y + t, g) for s in (-1, 1) for t, g in ((-d / 2, z + h), (0, H - .003), (d / 2, z + h))], [(0, 1, 2), (5, 4, 3)])
    elif kind == 'mono': W, D = w / 2 + o, d / 2 + .005; a, b = z + h, z + h + d * .26; m.add(rk, [(x + s * W, y + t, g + e) for e in (0, .004) for s, t, g in ((-1, -D, a), (1, -D, a), (1, D, b), (-1, D, b))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); m.box(wk, x, y + d * .22, z + h - .002, w * .98, d * .5, d * .13)
    else:
        m.box(rk, x, y, z + h, w + .003, d + .004, .004)
        if w > .030 and r.random() < .6: m.box(r.choice(('w3', 'pipe', 'w4', 'w1')), x + r.uniform(-.25, .25) * w, y + d * .12, z + h + .004, w * .30, d * .36, .009)
    if r.random() < .08 and h > .022: m.box('glow', x + r.uniform(-.3, .3) * w, S - .001, z + h * .42, .0065, .003, .0075)
def rows(m, r):
    """棚屋沿东西向的街成排：一段段连着的长排，同一段同样高、同一种顶；两排背靠背，前面是晒白的街。挨着大桶的房子高一些"""
    for x, y, w, d, h, k in HALLS:
        shed(m, r, x, y, DK, w, d, h, k, r.choice(('r2', 'r1', 'r4'))); n = int(w / .016)
        for i in range(n): r.random() < .7 and m.box('hole', x + (i - (n - 1) / 2) * .016, y - d / 2 - .001, DK + h * .55, .007, .003, .009)
        if k == 'gable': m.box('w3', x, y, DK + h + d * .28, w * .7, .010, .007)
        else: [m.box('conc2', x + (i - 1) * w * .28, y + d * .08, DK + h + .004 + (d * .13 if k == 'mono' else 0), w * .14, d * .4, .010) for i in range(3)]
    A = shrink(OUT, .045); y = -.478; i = 0; d = .028
    def ok(c, w): return min(math.hypot(c - a, y - b) - R for a, b, R, _ in (L_, B_, O_, R_, *SM)) > .018 + d / 2 and all(inside((c + s * (w / 2 + .010), y + t * (d / 2 + .010)), A) for s in (-1, 1) for t in (-1, 1)) and not any(x0 < c + w / 2 and c - w / 2 < x1 and y0 < y + d / 2 and y - d / 2 < y1 for x0, x1, y0, y1 in KEEP) and not any(abs(c - a) < (w + W) / 2 + .008 and abs(y - b) < (d + D) / 2 + .008 for a, b, W, D, _, _ in HALLS) and not any(math.hypot(c - a, y - b) < w / 2 + .024 for a, b, _ in STACK)
    while y < .49:
        x = -.95 + r.uniform(0, .03)
        while x < .95:
            n = r.randint(3, 7); u = r.choice((.022, .026, .030, .036)); kind = r.choices(('gable', 'mono', 'flat', 'cont', 'awn'), (3, 4, 5, 1.6, .8))[0]; rk = r.choices([k for k, _ in ROOF], [q for _, q in ROOF])[0]; wk = r.choice(WALL); h0 = .013 + .020 * wave(x, y) ** 1.4; step = 0
            for _ in range(n):
                c = x + u / 2; x += u + (.002 if kind in ('flat', 'cont') else .0005)
                if not ok(c, u): continue
                near = min(math.hypot(c - a, y - b) - R for a, b, R, _ in (L_, B_, O_, R_, *SM)); h = h0 * (1 + 1.5 * math.exp(-max(near, 0) / .045)) + step
                if r.random() < .22: step = r.choice((0, 0, .005, .010))
                shed(m, r, c, y, DK, u, d, h, kind, rk if r.random() < .85 else None, wk)
                if h > .034 and r.random() < .5: shed(m, r, c, y + .004, DK + h + .004, u * .8, d * .7, .013, 'flat')          # 摞上去的一间
            x += r.choice((.006, .012, .024))
        i += 1; y += d + (.001 if i % 2 else .044 if i % 4 == 0 else .031)
KEEP = [(-.80, -.12, -.262, .3), (.315, .455, -.41, -.29), (-.12, .36, -.6, -.40), (.40, .47, -.285, -.195), (.89, .96, .03, .09)]          # 留给高台、小罐、吊机、桶前空地
def stack(m, x, y, h, q=.0115):
    """锈铜色烟囱柱：底粗上细，顶上一圈翻边"""
    z = DK; lathe(m, 'conc2', x, y, [(q * 2, z), (q * 2, z + .010)], 12); lathe(m, 'copper', x, y, [(q * 1.5, z + .010), (q * 1.05, z + h * .45), (q * .80, z + h * .62), (q * .80, z + h * .93)], 12); lathe(m, 'rust3', x, y, [(q * .98, z + h * .60), (q * .98, z + h * .625)], 12); lathe(m, 'copper', x, y, [(q * .8, z + h * .92), (q * 1.25, z + h * .96), (q * 1.25, z + h), (q * .9, z + h)], 12); lathe(m, 'hole', x, y, [(q * .8, z + h), (q * .8, z + h + .001)], 12)
def crane(m, x, y, z, tip, s=1., k='yellow'):
    """斜的桁架吊机：塔座、驾驶室、配重、吊臂、垂下来的钩"""
    truss(m, k, (x, y, z), (x, y, z + .10 * s), .054 * s, .044 * s, .0075, 3); m.box('iron2', x, y, z + .10 * s, .078 * s, .054 * s, .007); m.box('pale', x - .012 * s, y, z + .107 * s, .044 * s, .040 * s, .026 * s); m.box('hole', x - .012 * s, y - .021 * s, z + .114 * s, .030 * s, .003, .010 * s)
    a = (x + .018 * s, y, z + .11 * s); truss(m, k, a, tip, .042 * s, .020 * s, .0062, max(5, round(math.dist(a, tip) / .046))); b = (x - .058 * s, y - .005, z + .155 * s); bar(m, k, (x + .01 * s, y, z + .125 * s), b, .018 * s); lathe(m, 'pale', b[0] - .006, b[1], [(.015 * s, b[2] - .016), (.015 * s, b[2] + .010)], 10); bar(m, 'iron2', b, tip, .0055); q = (tip[0] + .030 * s, tip[1] - .02, tip[2] - .09 * s); bar(m, k, tip, q, .008); bar(m, 'iron2', q, (q[0], q[1], q[2] - .05), .0055); m.box('iron2', q[0], q[1], q[2] - .062, .013, .010, .016)
def yard(m, r):
    # 左边的高台：两层灰墙，边上一道暗栏杆，台上一排弯过来的粗管
    P = [(-.79, -.10), (-.74, -.245), (-.13, -.245), (-.13, .2), (-.79, .2)]; h = DK + .062; m.prism('conc2', P, DK, h); floor(m, r, P, h, (('r2', 4), ('r4', 3), ('street', 3), ('conc', 3)), .07, .04)
    for x, y, w, a, n in edge(P[1], P[2], .055, r): m.box(r.choice(('conc', 'conc2', 'iron4', 'rust4', 'iron2', 'rust3')), x, y - .002, DK + .003, w - .006, .010, .026, a); m.box(r.choice(('conc', 'conc2', 'conc2', 'iron4')), x, y - .001, DK + .032, w - .006, .010, .026, a); r.random() < .45 and m.box('hole', x, y - .0075, DK + .008, min(.016, w * .4), .003, .017); [m.box('hole', x + s * w, y - .0065, DK + .042, .007, .003, .008) for s in (-.25, .15) if r.random() < .7]
    for k, z, w in (('iron2', h, .012), ('pipe', DK + .030, .007)): bar(m, k, (P[1][0], P[1][1] - .004, z), (P[2][0], P[2][1] - .004, z), w)
    bar(m, 'iron2', (*P[0], h), (*P[1], h), .012); rail(m, 'iron2', (*P[1], h), (*P[2], h), .020, .035, .006); rail(m, 'iron2', (*P[0], h), (*P[1], h), .020, .035, .006)
    for i in range(7): t = i * .0155; tube(m, ('iron4', 'pipe', 'iron2')[i % 3], [(-.760 + t * .4, -.225 + t, h), (-.760 + t * .4, -.225 + t, h + .058), (-.46, -.225 + t, h + .050), (-.39, -.21 + t, h)], .0062, 8, .045)
    for x in (-.72, -.62, -.52): m.box('iron3', x, -.18, h, .012, .11, .042)
    R = [(-.345, -.215), (-.305, -.215), (-.270, -.215), (-.232, -.215), (-.196, -.215), (-.160, -.215), (-.335, -.180), (-.30, -.180), (-.18, -.180), (-.155, -.150), (-.735, .06), (-.755, .10), (-.36, -.02), (-.34, -.06), (-.375, -.07)]
    for x, y in R: shed(m, r, x, y, h, r.uniform(.026, .036), .027, r.uniform(.018, .036))
    m.box('conc2', -.245, -.130, h, .105, .044, .050); m.box('r2', -.245, -.130, h + .050, .110, .049, .004); clutter(m, r, [(-.295, -.15), (-.195, -.15), (-.195, -.11), (-.295, -.11)], h + .054, 5, (('r4', 1), ('r1', 1)), (('w4', 1), ('w3', 1)), .010, .024, hmax=.014); [m.box('hole', -.287 + i * .014, -.153, h + .028, .007, .003, .009) for i in range(7)]
    for x, y, q in STACK: stack(m, x, y, q)
    # 楼梯：贴着锈橙桶、土黄桶、深灰桶
    stair(m, (.240, -.448, DK), (.330, -.345, .428), legs=DK); stair(m, (-.415, -.125, h), (-.345, -.005, .53), legs=h); stair(m, (.800, -.150, DK), (.795, .02, .46), legs=DK); stair(m, (-.045, -.452, DK), (-.110, -.335, .43), legs=DK); stair(m, (-.70, -.285, DK), (-.62, -.285, h + .004))
    crane(m, .432, -.240, DK, (.530, -.130, .745), 1.08); crane(m, .925, .06, DK, (.965, .19, .62), .8, 'iron4')
    for x, y, q in ((-.935, .17, .34), (.945, -.22, .33)): truss(m, 'pipe2', (x, y, DK), (x, y, DK + q), .026, b=.0068, n=11); m.box('red', x, y, DK + q, .012, .012, .010)
    # 桶到桶、桶到平台的粗管
    for k, q, p in (('pipe', .017, [(-.385, .08, .57), (-.335, .04, .57), (-.335, .04, .47), (-.25, .03, .47)]), ('copper', .018, [(.345, -.05, .50), (.400, -.03, .50), (.400, .06, .56), (.45, .08, .56)]), ('pipe2', .014, [(-.70, .02, .50), (-.80, -.03, .50), (-.80, -.03, .36), (-.80, -.15, .36), (-.80, -.15, DK)]), ('pipe', .015, [(.76, .02, .50), (.835, -.02, .50), (.835, -.09, .50), (.835, -.09, DK)]),
                    ('copper', .012, [(-.155, -.27, DK), (-.155, -.27, .40), (-.06, -.24, .40)]), ('pipe', .018, [(.28, .20, .68), (.36, .17, .68), (.45, .16, .63)]), ('pipe2', .010, [(.50, -.455, DK), (.50, -.455, .33), (.80, -.455, .33), (.80, -.455, DK)]), ('iron4', .015, [(-.78, .20, .48), (-.70, .18, .48)]), ('pipe', .010, [(-.76, -.395, DK), (-.76, -.395, .335), (-.42, -.395, .335), (-.42, -.395, DK)]), ('copper', .009, [(-.76, -.382, DK), (-.76, -.382, .325), (-.52, -.382, .325), (-.52, -.382, DK)])): tube(m, k, p, q, 10, .035, 'iron2' if k != 'copper' else 'rust3')
    for x, w, d, h, k in ((-.07, .03, .018, .014, 'tan3'), (-.03, .02, .016, .012, 'rust2'), (.02, .035, .018, .015, 'teal'), (.075, .022, .018, .026, 'w4'), (.12, .035, .018, .014, 'rust4'), (.165, .02, .016, .013, 'yellow'), (.30, .03, .018, .014, 'rust2')): m.box(k, x, -.470, DK, w, d, h); m.box('r2', x, -.470, DK + h, w, d, .002)          # 桶前空地上的货箱和车
    for x, y, z in ((-.66, -.252, DK + .012), (-.45, -.252, DK + .012), (-.30, -.252, DK + .040), (.385, -.405, DK + .018), (.03, -.402, DK + .015), (.19, -.408, DK + .015)): m.box('glow', x, y - .006, z, .008, .003, .010)
def clutter(m, r, C, z, n, tops, walls, lo=.014, hi=.040, avoid=(), hmax=.030, clear=None):
    """桶顶上的小机器：正着放的箱子、风口、罐、矮管，互相不碰"""
    xs, ys = [p[0] for p in C], [p[1] for p in C]; put = list(avoid); k = 0; whole = m
    for _ in range(n * 30):
        if k >= n: break
        w, d = r.uniform(lo, hi), r.uniform(lo, hi * .7); x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys))
        if not all(inside((x + i * (w / 2 + .010), y + j * (d / 2 + .010)), C) for i in (-1, 1) for j in (-1, 1)) or any(abs(x - a) < (w + c) / 2 + .006 and abs(y - b) < (d + e) / 2 + .006 for a, b, c, e in put): continue
        put.append((x, y, w, d)); k += 1; m = M() if clear and math.hypot(x - clear[0], y - clear[1]) < clear[2] else whole; h = r.uniform(.010, hmax); t = r.random()
        if t < .66: m.box(pick(r, walls), x, y, z, w, d, h); m.box(pick(r, tops), x, y, z + h, w + .004, d + .004, .004); w > .026 and r.random() < .5 and m.box('hole', x, y - d / 2 - .0005, z + h * .25, w * .5, .002, h * .5)
        elif t < .80: q = min(w, d) / 2; lathe(m, pick(r, walls), x, y, [(q, z), (q, z + h), (q * .7, z + h + .005), (0, z + h + .007)], 10)
        elif t < .90: q = .0065; tube(m, 'pipe', [(x - w / 2, y, z), (x - w / 2, y, z + .016), (x + w / 2, y, z + .016), (x + w / 2, y, z)], q, 6, .012)
        else: m.box('iron3', x, y, z, w, d, .006); [m.box('iron4', x - w / 2 + (i + .5) * w / 4, y, z + .006, .004, d, .003) for i in range(4)]
    return put
wave = lambda x, y, s=0: .5 + .25 * (math.sin(x * 13 + y * 6 + s) + math.sin(y * 15 - x * 8 + s * 2.3))
HALLS = [(-.70, -.335, .115, .052, .036, 'gable'), (-.36, -.425, .105, .046, .034, 'mono'), (-.255, -.318, .085, .046, .040, 'flat'), (.62, -.300, .125, .054, .042, 'gable'), (.735, -.430, .10, .046, .036, 'mono'), (.70, -.185, .085, .056, .075, 'flat'), (.475, -.165, .062, .046, .060, 'flat'), (-.90, .10, .07, .07, .06, 'flat'), (.90, -.03, .065, .055, .05, 'flat'), (.545, -.400, .075, .044, .032, 'flat')]
STACK = [(-.87, -.385, .22), (-.565, -.470, .20), (-.175, -.462, .27), (-.135, -.448, .21), (.455, -.462, .24), (.86, -.375, .29), (.895, -.335, .22)]
WALL = ('w1', 'w2', 'w3', 'w4', 'w1')
ROOF = (('r1', 1.6), ('r2', 3), ('r3', 1.6), ('r4', 2.4), ('r5', .3), ('r6', 1.8), ('r7', 2.6))
def warts(m, r, x, y, R, z0, z1, n, pal, a0=195, a1=350, lo=.014, hi=.030):
    """桶壁外挂的小箱子、风口、检修口，给桶身一点尺度"""
    for _ in range(n):
        a = r.uniform(a0, a1); w = r.uniform(lo, hi); h = r.uniform(.014, .034); z = r.uniform(z0, z1 - h); X, Y = x + (R + .008) * math.cos(rad(a)), y + (R + .008) * math.sin(rad(a)); t = rad(a) + math.pi / 2; c, s = math.cos(rad(a)), math.sin(rad(a))
        if r.random() < .55: k = pick(r, pal); m.box(k, X, Y, z, w, .022, h, t); m.box('hole', X + c * .0115, Y + s * .0115, z + h * .3, w * .55, .002, h * .42, t)
        else: m.box('hole', x + (R + .0095) * c, y + (R + .0095) * s, z, w * .8, .003, h * .7, t); m.box(pick(r, pal), X + c * .004, Y + s * .004, z + h * .7, w, .020, .005, t)          # 带小檐的洞
def build(m):
    r = random.Random(77); chassis(m, r); drum_tan(m, r); drum_blue(m, r); drum_rust(m, r); drum_iron(m, r); small(m, r); mast(m); yard(m, r); rows(m, r)
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没定义的', set(m.d) - set(MAT), '没用到的', set(MAT) - set(m.d)); print('最高', max(p[2] for v, f in m.d.values() for p in v))

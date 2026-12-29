"""359号基地。照官方图 Avg_bg_29_g1_outdoorbase.png 搭，外围铁丝网、大门、白球罩看 Avg_bg_29_g2_edgeofbase.png。
正中偏北是深色网格半球（方混凝土座、深色筒身、腰间一圈方的钢平台）；西边球形罐坐在竖条裙里，挨着横罐、烟囱、混凝土方楼；东边是立罐、白横罐、灰绿设备楼、桁架塔、长棚；四座铁架高塔拉开站；一条公路从南边直通门口。"""
from citykit import *
# 太阳和镜头几乎正对着，平顶会反光发白，所以平的东西粗糙度都写到 1，颜色也写得比看上去暗；球面和肋的明暗要拉开，成品里这一角还会再蒙一层青
MAT = {
    'dirt': ('#4c402d', 1, 0), 'dirt2': ('#5a4a33', 1, 0), 'grass': ('#443d22', 1, 0), 'grass2': ('#33331f', 1, 0), 'bush': ('#2a301b', 1, 0), 'bush2': ('#5c3f20', 1, 0), 'asph': ('#252d30', 1, 0), 'road': ('#1e2529', 1, 0), 'slab': ('#4d5555', 1, 0), 'slab2': ('#3e4748', 1, 0),
    'line': ('#bcc0b8', .9, 0), 'con': ('#848982', 1, 0), 'con2': ('#9ca097', 1, 0), 'con3': ('#626b69', 1, 0), 'dark': ('#121b1f', .9, 0), 'glass': ('#2f5560', .25, 0),
    'shell': ('#0c1315', .75, 0), 'rib': ('#566b68', .7, 0), 'deck': ('#222c2f', 1, 0), 'steel': ('#354348', .8, 0), 'rail': ('#74817f', .7, 0),
    'tank': ('#929e99', .5, 0), 'white': ('#b0b4ae', .6, 0), 'band': ('#2a373c', .8, 0), 'skirt': ('#47545a', .8, 0), 'green': ('#596b5f', 1, 0), 'green2': ('#415249', 1, 0),
    'tower': ('#87949a', .7, 0), 'hut': ('#68747a', .9, 0), 'roof': ('#131b1f', 1, 0), 'roof2': ('#232d30', 1, 0), 'wire': ('#5b676b', .8, 0), 'orange': ('#bd5322', .8, 0), 'yellow': ('#9c7226', .8, 0)}
TAU = 2 * math.pi
sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2])
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(a): L = math.sqrt(sum(q * q for q in a)) or 1; return tuple(q / L for q in a)
at = lambda o, *t: tuple(o[i] + sum(s * v[i] for s, v in t) for i in range(3))

# ---- 造型函数 ----
def bx(m, k, x0, x1, y0, y1, z0, z1): m.box(k, (x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0)
def parapet(m, x0, x1, y0, y1, h, k='con2', top='slab2', w=.009, up=.012):
    """平顶：深色的屋面，外沿一圈亮的矮墙"""
    bx(m, top, x0, x1, y0, y1, h - .005, h + .002)
    for a in ((x0 - .003, x1 + .003, y0 - .003, y0 + w), (x0 - .003, x1 + .003, y1 - w, y1 + .003), (x0 - .003, x0 + w, y0, y1), (x1 - w, x1 + .003, y0, y1)): bx(m, k, *a, h - .006, h + up)
def spin(m, k, o, ax, prof, n=16, a0=0):
    """绕轴转出来的东西：o 起点，ax 轴的方向，prof 是 [(半径, 沿轴多远)]"""
    u = unit(ax); e = unit(cross(u, (0, 0, 1) if abs(u[2]) < .9 else (1, 0, 0))); f = cross(u, e); c = len(prof)
    v = [at(o, (r * math.cos(a0 + i * TAU / n), e), (r * math.sin(a0 + i * TAU / n), f), (h, u)) for r, h in prof for i in range(n)]
    m.add(k, v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(c - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((c - 1) * n, c * n))])
def rod(m, k, p, q, w, n=4):
    """任意方向的一根杆，w 是边长"""
    d = sub(q, p); r = w / 2 / math.cos(math.pi / n); spin(m, k, p, d, [(r, 0), (r, math.sqrt(sum(t * t for t in d)))], n, math.pi / n)
def cyl(m, k, x, y, z0, z1, r, n=16, r1=None): spin(m, k, (x, y, z0), (0, 0, 1), [(r, 0), (r if r1 is None else r1, z1 - z0)], n)
def path(m, k, P, w, n=6): [rod(m, k, p, q, w, n) for p, q in zip(P, P[1:])]
def ball(m, k, x, y, z, r, a0=-90, a1=90, n=28, s=14): spin(m, k, (x, y, z), (0, 0, 1), [(max(1e-4, r * math.cos(math.radians(a0 + (a1 - a0) * i / s))), r * math.sin(math.radians(a0 + (a1 - a0) * i / s))) for i in range(s + 1)], n)
def pad(m, k, pts, z, skirt=.05, drop=.05):
    """贴地的一片：顶面平，四周斜着沉进土里，没有直立的边"""
    n = len(pts); out = lambda e: [(x + nx * e, y + ny * e) for (x, y), (nx, ny) in zip(pts, N)]; N = []
    for i in range(n): (ax, ay), (bx_, by_) = pts[i - 1], pts[(i + 1) % n]; L = math.hypot(bx_ - ax, by_ - ay) or 1; N.append(((by_ - ay) / L, -(bx_ - ax) / L))
    R = [[(x, y, h) for x, y in out(e)] for e, h in ((0, z), (skirt, z - drop), (skirt * 3.4, z - drop - .10), (skirt * 6, -.3))]
    m.add(k, sum(R, []), [tuple(range(n))] + [(j * n + n + i, j * n + n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for j in range(3) for i in range(n)])
def apron(m, k, pts, z):
    """整座基地脚下的土：外沿是一道很缓的坡，越往外越圆。周围的地和它一样高时坡全在地下，周围低一点时露出来的是缓坡，不是一圈台子"""
    n = len(pts); a = [math.atan2(y, x) for x, y in pts]; k_ = [.60 + .34 * max(0, -math.sin(t)) for t in a]; V = [(x, y, z) for x, y in pts]; P = pts
    for e, h in ((.045, -.008), (.075, -.022), (.115, -.035), (.12, -.045), (.10, -.09), (.04, -.10)):
        P = [((P[i - 1][0] + 2 * P[i][0] + P[(i + 1) % n][0]) / 4 + e * k_[i] * math.cos(a[i]), (P[i - 1][1] + 2 * P[i][1] + P[(i + 1) % n][1]) / 4 + e * k_[i] * math.sin(a[i])) for i in range(n)]; z += h; V += [(x, y, z) for x, y in P]
    m.add(k, V, [tuple(range(n))] + [(j * n + n + i, j * n + n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for j in range(6) for i in range(n)])
def blob(x, y, a, b, seed, rough=.10, n=56):
    r = random.Random(seed); w = [(k, r.uniform(0, TAU), rough / k ** .6) for k in (2, 3, 5, 8, 13)]
    return [(x + a * q * math.cos(t), y + b * q * math.sin(t)) for t in (i * TAU / n for i in range(n)) for q in (1 + sum(s * math.sin(k * t + p) for k, p, s in w),)]
def mound(m, k, pts, h, z=.006, rings=7):
    """缓坡的土包、草坡：中间高，到边上落进地里，看不见边；坡面有小起伏"""
    n = len(pts); cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n; V = []
    for j in range(rings):
        f = 1 - (j / rings) ** 1.1
        for i, (x, y) in enumerate(pts):
            u, v = cx + (x - cx) * f, cy + (y - cy) * f; w = .16 * math.sin(u * 23 + v * 9) + .14 * math.sin(v * 31 - u * 13 + 1) + .08 * math.sin(u * 51 + v * 47)
            V.append((u, v, -.012 if j == 0 else z + h * max(.05, (1 - f ** 2.2) * (1 + w))))
    m.add(k, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rings - 1) for i in range(n)] + [tuple(range((rings - 1) * n, rings * n))])
def smooth(pts, n=5):
    """把折线多边形磨圆一点"""
    for _ in range(2): pts = [((1 - f) * pts[i][0] + f * pts[(i + 1) % len(pts)][0], (1 - f) * pts[i][1] + f * pts[(i + 1) % len(pts)][1]) for i in range(len(pts)) for f in (.25, .75)]
    return pts

# ---- 半球 ----
DX, DY, DZ, R = .16, .26, .255, .285
def dome(m):
    b = side = .26; bx(m, 'con', DX - b, DX + b, DY - b, DY + b, -.3, .105); bx(m, 'con2', DX - b - .008, DX + b + .008, DY - b - .008, DY + b + .008, .092, .108)
    for x in (-.20, -.13, .13, .20): bx(m, 'con3', DX + x - .010, DX + x + .010, DY - b - .012, DY - b, 0, .095)
    cyl(m, 'shell', DX, DY, .105, DZ, R * .97, 40)
    for i in range(24): a = i * TAU / 24; c, s = math.cos(a), math.sin(a); rod(m, 'steel', (DX + c * R * .98, DY + s * R * .98, .105), (DX + c * R * .98, DY + s * R * .98, DZ - .03), .013)
    # 腰间的钢平台：上下两层，立柱撑着，外沿一圈栏杆
    d = .335; bx(m, 'steel', DX - d + .02, DX + d - .02, DY - d + .02, DY + d - .02, DZ - .046, DZ - .022); bx(m, 'deck', DX - d, DX + d, DY - d, DY + d, DZ - .022, DZ)
    for i in range(6):
        t = -d + .03 + i * (2 * d - .06) / 5
        for x, y in ((t, -d + .03), (t, d - .03), (-d + .03, t), (d - .03, t)): abs(t) > .1 and rod(m, 'steel', (DX + x, DY + y, -.05), (DX + x, DY + y, DZ - .04), .015)
    n = 9; Q = [(-d, -d), (d, -d), (d, d), (-d, d)]
    for i in range(4):
        (x0, y0), (x1, y1) = Q[i], Q[(i + 1) % 4]; rod(m, 'rail', (DX + x0, DY + y0, DZ + .030), (DX + x1, DY + y1, DZ + .030), .010)
        for j in range(n): t = j / n; rod(m, 'rail', (DX + x0 + (x1 - x0) * t, DY + y0 + (y1 - y0) * t, DZ), (DX + x0 + (x1 - x0) * t, DY + y0 + (y1 - y0) * t, DZ + .030), .0085)
        m.box('white', DX + x0 * .985, DY + y0 * .985, DZ, .020, .020, .046)
    for x, y, w, e, h, k in ((-.285, .28, .055, .040, .040, 'con3'), (-.285, .21, .040, .040, .026, 'skirt'), (.285, -.285, .050, .045, .036, 'con3'), (.285, .27, .050, .060, .045, 'green'), (-.29, -.285, .040, .045, .028, 'green2')): m.box(k, DX + x, DY + y, DZ, w, e, h)
    for q in (0, .034): rod(m, 'rail', (DX + d + .012 + q, DY - .28, 0), (DX + d + .012 + q, DY + .02, DZ - .01), .011)
    rod(m, 'rail', (DX + d - .01, DY + .02, DZ - .008), (DX + d + .055, DY + .02, DZ - .008), .012); rod(m, 'steel', (DX + d + .046, DY + .02, -.02), (DX + d + .046, DY + .02, DZ), .012)
    cyl(m, 'steel', DX, DY, DZ, DZ + .020, R + .018, 48)
    # 球面和两组交叉的弧形肋
    ball(m, 'shell', DX, DY, DZ, R, 0, 90, 56, 18)
    step = .222; w = .019
    for a in (math.radians(33), math.radians(-57)):
        nx, ny = math.cos(a), math.sin(a)
        for i in range(-6, 7):
            c = math.sin(i * step) * R; rho = math.sqrt(R * R - c * c); g = max(8, round(rho / R * 30)); V = []
            for j in range(g + 1):
                f = math.pi * j / g; p = (c * nx - rho * math.cos(f) * ny, c * ny + rho * math.cos(f) * nx, rho * math.sin(f)); u = unit(p); tan = (rho * math.sin(f) * ny, -rho * math.sin(f) * nx, rho * math.cos(f)); b = unit(cross(u, tan))
                V += [(DX + u[0] * q + b[0] * s, DY + u[1] * q + b[1] * s, DZ + u[2] * q + b[2] * s) for q, s in ((R - .004, -w / 2), (R + .011, -w / 2), (R + .011, w / 2), (R - .004, w / 2))]
            m.add('rib', V, [(4 * j + k, 4 * j + k + 1, 4 * j + k + 5, 4 * j + k + 4) for j in range(g) for k in range(3)])
    # 大门：深色门洞、浅色门框、雨棚
    y = DY - side; bx(m, 'dark', DX - .070, DX + .070, y - .012, y + .02, 0, .078); bx(m, 'con2', DX - .088, DX - .068, y - .035, y, 0, .088); bx(m, 'con2', DX + .068, DX + .088, y - .035, y, 0, .088); bx(m, 'con2', DX - .095, DX + .095, y - .050, y, .080, .096)

# ---- 西边 ----
def sphere_tank(m, x, y):
    r, z = .150, .215; n = 18
    cyl(m, 'dark', x, y, -.05, z - .02, r * .88, 24); ball(m, 'tank', x, y, z, r, -30, 90, 36, 14)
    for i in range(8):                                                          # 球面上的焊缝
        a = (i + .5) * TAU / 8; Q = [(x + (r + .001) * math.cos(math.radians(e)) * math.cos(a), y + (r + .001) * math.cos(math.radians(e)) * math.sin(a), z + (r + .001) * math.sin(math.radians(e))) for e in range(10, 80, 12)]; path(m, 'skirt', Q, .0075, 4)
    e = math.radians(44); spin(m, 'skirt', (x, y, z + r * math.sin(e) - .004), (0, 0, 1), [(r * math.cos(e) + .006, 0), (r * math.cos(e) - .002, .009)], 36)
    for i in range(n): a = (i + .5) * TAU / n; c, s = math.cos(a), math.sin(a); m.box('skirt', x + c * (r + .004), y + s * (r + .004), -.05, .032, .024, z + .055, a)
    spin(m, 'steel', (x, y, z - .012), (0, 0, 1), [(r + .018, 0), (r + .018, .022), (r - .01, .022)], 36); spin(m, 'steel', (x, y, .085), (0, 0, 1), [(r + .017, 0), (r + .017, .014)], 36)
    # 顶上的小平台和弯管
    t = z + r; bx(m, 'deck', x - .035, x + .105, y - .035, y + .035, t + .012, t + .026); [rod(m, 'rail', (x - .035 + i * .035, y - .035, t + .02), (x - .035 + i * .035, y - .035, t + .058), .009) for i in range(5)]; rod(m, 'rail', (x - .035, y - .035, t + .056), (x + .105, y - .035, t + .056), .010); rod(m, 'steel', (x, y, t - .02), (x, y, t + .02), .05)
    path(m, 'rail', [(x - .175, y - .05, 0), (x - .150, y - .05, .17), (x - .085, y - .03, t + .045), (x - .060, y - .02, t + .085), (x - .015, y - .01, t + .085), (x, y, t + .06), (x, y, t)], .021)
    path(m, 'steel', [(x - .165, y + .03, 0), (x - .130, y + .03, .22), (x - .075, y + .02, t + .01), (x - .02, y + .02, t + .03)], .016)
def lying(m, k, x0, x1, y, z, r, bands=2, rib='band'):
    """横躺的罐：两头是圆的，下面有鞍座"""
    e = r * .55; spin(m, k, (x0, y, z), (1, 0, 0), [(r * .35, 0), (r * .62, e * .12), (r * .8, e * .35), (r * .93, e * .65), (r, e), (r, x1 - x0 - e), (r * .93, x1 - x0 - e * .65), (r * .8, x1 - x0 - e * .35), (r * .62, x1 - x0 - e * .12), (r * .35, x1 - x0)], 32)
    for i in range(bands): t = x0 + (x1 - x0) * (i + 1) / (bands + 1); spin(m, rib, (t - .008, y, z), (1, 0, 0), [(r + .005, 0), (r + .005, .016)], 32)
    for t in (.2, .8): bx(m, 'band', x0 + (x1 - x0) * t - .012, x0 + (x1 - x0) * t + .012, y - r * .8, y + r * .8, -.05, z - r * .5)
def chimney(m, x, y, h, r, k='steel', arms=0):
    cyl(m, k, x, y, -.05, h, r, 10, r * .85); m.box('band', x, y, -.05, r * 4.2, r * 4.2, .05 + h * .20); cyl(m, 'band', x, y, h - .012, h + .004, r * 1.05, 10)
    for i in range(arms): z = h * (.42 + .22 * i); m.box(k, x + (.018 if i % 2 else -.018), y, z, .036, .022, .012)
def west(m):
    sphere_tank(m, -.60, .25)
    # 混凝土方楼：高低三四段，段和段之间是深缝
    for x0, x1, y0, y1, h, k, top in ((-.440, -.392, .215, .42, .262, 'con', 0), (-.378, -.302, .185, .42, .290, 'con', 1), (-.288, -.246, .215, .42, .272, 'con3', 0), (-.232, -.192, .160, .40, .236, 'con2', 0)):
        bx(m, k, x0, x1, y0, y1, -.3, h); parapet(m, x0, x1, y0, y1, h); [bx(m, 'con3', x - .004, x + .004, y0 - .005, y0, .10, h - .02) for x in ([(x0 + x1) / 2] if x1 - x0 < .06 else [x0 + .024, x1 - .024])]
        if top: bx(m, 'con3', x0 + .014, x1 - .014, y0 + .05, y0 + .12, h, h + .034); bx(m, 'band', x0 + .02, x1 - .02, y0 + .15, y0 + .20, h, h + .020)
    bx(m, 'dark', -.43, -.20, .235, .39, -.3, .225)
    for x0, x1, y0, y1, h, k in ((-.455, -.375, .125, .20, .105, 'con'), (-.375, -.320, .105, .20, .070, 'con3'), (-.320, -.268, .120, .19, .125, 'con2'), (-.268, -.205, .10, .17, .085, 'con')): bx(m, k, x0, x1, y0, y1, -.3, h); bx(m, 'con2', x0, x1, y0, y0 + .012, h, h + .009)
    for x in (-.425, -.40): bx(m, 'dark', x, x + .012, .118, .126, .05, .085)
    bx(m, 'glass', -.308, -.280, .112, .121, .070, .098)
    chimney(m, -.475, .33, .46, .014, arms=3); chimney(m, -.335, .47, .40, .012)
    lying(m, 'con3', -.60, -.38, -.005, .060, .036, 3); path(m, 'rail', [(-.62, -.045, .0), (-.62, -.045, .115), (-.36, -.045, .115), (-.36, .02, .115), (-.36, .02, 0)], .013); [rod(m, 'steel', (x, -.045, 0), (x, -.045, .115), .012) for x in (-.55, -.47, -.40)]
    for i in range(4): cyl(m, 'white' if i % 2 else 'orange', -.655, -.03, i * .042, .042 + i * .042, .0075, 8)
    # 管架：球罐接到方楼再接到半球
    for y in (.075, .095): rod(m, 'rail', (-.49, y, .150), (-.13, y, .150), .013)
    for x in (-.47, -.35, -.23): rod(m, 'steel', (x, .070, 0), (x, .070, .15), .013); rod(m, 'steel', (x, .10, 0), (x, .10, .15), .013)

# ---- 东边 ----
def truss_vessel(m, x, y, h):
    """桁架小塔，中间立着一根罐"""
    w = .044; cyl(m, 'tank', x, y, 0, h - .02, .026, 14); ball(m, 'tank', x, y, h - .02, .026, 0, 90, 14, 5)
    P = [(-w, -w), (w, -w), (w, w), (-w, w)]
    for i, (a, b) in enumerate(P):
        c, d = P[(i + 1) % 4]; rod(m, 'tower', (x + a, y + b, 0), (x + a, y + b, h), .013)
        for j in range(4): z0, z1 = h * j / 4, h * (j + 1) / 4; rod(m, 'tower', (x + a, y + b, z1), (x + c, y + d, z1), .011); rod(m, 'tower', (x + (a if j % 2 else c), y + (b if j % 2 else d), z0), (x + (c if j % 2 else a), y + (d if j % 2 else b), z1), .010)
def shed(m, x0, x1, y0, y1, h):
    n = 6; yc = (y0 + y1) / 2; o = .014
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        for y in (y0, y1): rod(m, 'roof', (x, y, -.05), (x, y, h), .013)
    m.add('roof', [(x, y, z) for x in (x0 - o, x1 + o) for y, z in ((y0 - o, h), (yc, h + .030), (y1 + o, h), (y1 + o, h + .012), (yc, h + .042), (y0 - o, h + .012))], [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6) for i in range(6)])
    for i in range(1, 5): x = x0 + (x1 - x0) * i / 5; m.add('roof2', [(x + s, y, z) for s in (-.007, .007) for y, z in ((y0 - o, h + .010), (yc, h + .040), (y1 + o, h + .010), (y1 + o, h + .0145), (yc, h + .0445), (y0 - o, h + .0145))], [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6) for i in range(6)])
    for x, w, k in ((.16, .06, 'con3'), (.42, .05, 'green2'), (.70, .08, 'con3')): m.box(k, x0 + (x1 - x0) * x, yc, 0, w, .07, .04)
def east(m):
    for x, y, h, r in ((.535, .055, .150, .021), (.535, .125, .180, .024), (.590, .105, .165, .021)): cyl(m, 'band', x, y, -.05, h, r, 14); ball(m, 'skirt', x, y, h, r, 0, 90, 14, 5); cyl(m, 'rail', x, y, h * .55, h * .55 + .012, r + .006, 14); rod(m, 'rail', (x, y, h), (x, y, h + .045), .011)
    lying(m, 'tank', .585, .825, .005, .074, .057, 3)
    # 灰绿设备楼：顶上一圈栏杆，伸出来一根弯管
    x0, x1, y0, y1, h = .620, .820, .170, .350, .185; bx(m, 'green', x0, x1, y0, y1, -.3, h); bx(m, 'green2', x0 - .005, x1 + .005, y0 - .005, y1 + .005, h - .012, h + .002); [bx(m, 'green2', x, x + .012, y0 - .010, y0, 0, h - .01) for x in (.632, .680, .728, .776)]
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): rod(m, 'rail', (*a, h + .036), (*b, h + .036), .010); [rod(m, 'rail', (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, h), (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, h + .036), .009) for t in (0, .25, .5, .75)]
    path(m, 'rail', [(.735, y0 - .022, 0), (.735, y0 - .022, h + .075), (.685, y0 + .02, h + .080), (.685, y0 + .06, h)], .017); m.box('con3', .78, .29, h, .05, .06, .03)
    truss_vessel(m, .590, .50, .33); cyl(m, 'white', .875, .47, -.05, .105, .050, 24); ball(m, 'white', .875, .47, .105, .050, 0, 35, 24, 3)
    # 设备之间的管子
    for i, y in enumerate((.115, .137)): rod(m, 'rail', (.42, y, .125 + i * .0), (.80, y, .125), .013)
    for x in (.62, .71, .80): rod(m, 'steel', (x, .110, 0), (x, .110, .125), .013); rod(m, 'steel', (x, .142, 0), (x, .142, .125), .013)
    shed(m, .420, .800, -.440, -.300, .070)

# ---- 铁架高塔 ----
def tower(m, x, y, h, b, hut=.46, t=.42):
    """方锥形桁架塔：四根主杆、一格格斜撑，半腰挂一个方箱小屋，顶上收成尖"""
    zt = h * .86; W = lambda z: b * (1 - (1 - t) * z / zt) / 2; C = ((-1, -1), (1, -1), (1, 1), (-1, 1)); P = lambda i, z: (x + C[i % 4][0] * W(z), y + C[i % 4][1] * W(z), z); hz, hh = h * hut, b * .80
    for i in range(4): rod(m, 'tower', P(i, -.16), P(i, zt), .0165); rod(m, 'tower', P(i, zt), (x, y, h * .93), .013); m.box('con3', *P(i, 0)[:2], -.16, .034, .034, .176)
    rod(m, 'tower', (x, y, h * .91), (x, y, h), .012); z = .012
    while z < zt - .02:
        z1 = z + W(z) * 2 * 1.34
        if z1 > zt - .03: z1 = zt
        for i in range(4):
            rod(m, 'tower', P(i, z1), P(i + 1, z1), .0105)
            if not hz - .02 < (z + z1) / 2 < hz + hh * .9: rod(m, 'tower', P(i, z), P(i + 1, z1), .0105); i < 2 and rod(m, 'tower', P(i + 1, z), P(i, z1), .0105)
        z = z1
    w = W(hz) * 2 + .022; m.box('hut', x, y, hz, w, w, hh); m.box('tower', x, y, hz + hh, w + .006, w + .006, .008); m.box('hut', x, y, hz - .004, w + .009, w + .009, hh * .30)
    for s in (-.17, .17): m.box('dark', x + s * w, y - w / 2, hz + hh * .42, .013, .006, hh * .38); m.box('dark', x + w / 2, y + s * w, hz + hh * .42, .006, .013, hh * .38)

# ---- 地面、路、铁丝网 ----
FENCE = [(-.62, -.80), (.60, -.82), (.88, -.62), (.97, -.10), (.96, .50), (.78, .84), (.10, .93), (-.62, .88), (-.92, .60), (-.97, .0), (-.92, -.60)]
RX, RW, YN = DX, .155, -.120                                                  # 公路的中线、宽，横路的中线
def ground(m):
    r = random.Random(359); big = smooth(FENCE); n = len(big)
    big = [(x + (u - x) * t, y + (v - y) * t) for (x, y), (u, v) in zip(big, big[1:] + big[:1]) for t in (0, .34, .67)]; ph = [r.uniform(0, TAU) for _ in range(6)]
    def edge(x, y): t = math.atan2(y, x); return 1.01 + .035 * math.sin(5 * t + ph[0]) + .028 * math.sin(11 * t + ph[1]) + .020 * math.sin(23 * t + ph[2]) + r.uniform(-.012, .012)
    apron(m, 'dirt', [(x * q, y * q) for x, y in big for q in (edge(x, y),)], .003)
    pad(m, 'asph', blob(.02, .20, .84, .47, 3, .07), .009, .012, .02)
    for x, y, a, b, sd in ((-.45, .67, .28, .11, 9), (.40, .73, .30, .09, 12), (.66, -.36, .27, .19, 5), (-.62, -.62, .16, .07, 6)): pad(m, 'dirt2', blob(x, y, a, b, sd, .16), .012, .012, .02)
    # 路两边的草坡：一大片缓坡上压着深浅不同的几片，再撒灌木
    G = ((-.44, -.43, .33, .19, 21, .052), (-.20, -.66, .20, .08, 31, .030), (-.76, -.26, .15, .10, 23, .028), (-.74, -.62, .13, .08, 32, .022), (.44, -.67, .19, .10, 24, .042), (.72, -.62, .16, .10, 25, .044), (.34, -.40, .07, .13, 33, .018), (-.82, .50, .10, .13, 27, .024), (.90, .16, .05, .15, 28, .020), (-.30, .80, .16, .05, 29, .018), (.55, .82, .15, .05, 30, .018))
    for x, y, a, b, sd, h in G:
        mound(m, 'grass', blob(x, y, a, b, sd, .16, 48), h, .006, 10)
        for i in range(max(1, round(a * b * 60))): t, q = r.uniform(0, TAU), r.uniform(.2, .72); mound(m, r.choice(('grass2', 'grass2', 'dirt2')), blob(x + a * q * math.cos(t), y + b * q * math.sin(t), a * r.uniform(.16, .30), b * r.uniform(.14, .28), sd * 40 + i, .20, 26), h * (1 - q * q) * .92 + .007, .008, 4)
        for i in range(round(a * b * 330)):
            t, q = r.uniform(0, TAU), r.uniform(.45, 1.05); c = r.uniform(.011, .021); u, v = x + a * q * math.cos(t), y + b * q * math.sin(t)
            if abs(u - RX) > .13 and v < YN - .1 or v > YN + .1: ball(m, r.choice(('bush', 'bush', 'bush', 'bush2')), u, v, .010 + h * max(0, 1 - q), c, -20, 90, 7, 3)
    # 混凝土地坪：半球门前、球罐脚下、东边设备脚下，一块块深浅不一
    for x0, x1, y0, y1 in ((-.22, .54, -.07, .62), (-.82, -.44, -.03, .46), (.54, .86, -.07, .40)):
        nx, ny = max(1, round((x1 - x0) / .125)), max(1, round((y1 - y0) / .115)); u, v = (x1 - x0) / nx, (y1 - y0) / ny
        for i in range(nx):
            for j in range(ny): r.random() < .90 and bx(m, r.choice(('slab', 'slab', 'slab2')), x0 + i * u + .003, x0 + (i + 1) * u - .003, y0 + j * v + .003, y0 + (j + 1) * v - .003, -.02, .014 + r.choice((0, .001)))
def roads(m):
    z = .017; h = RW / 2; ys = -.80
    bx(m, 'road', RX - h, RX + h, -.80, DY - .26, -.05, z); bx(m, 'road', -.86, .88, YN - .050, YN + .050, -.05, z - .002)
    ramp = lambda k, y0, z0, w0, y1, z1, w1, t=.03: m.add(k, [(RX + q * w, y, u) for y, u0, w in ((y0, z0, w0), (y1, z1, w1)) for q, u in ((-1, u0), (1, u0), (1, u0 - t), (-1, u0 - t))], [(4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3), (6, 7, 3, 2)])
    Y = ((-.80, z, h), (-.87, .006, h), (-.955, -.014, h * .98), (-1.05, -.044, h * .94), (-1.12, -.070, h * .80), (-1.20, -.102, h * .62))                  # 出了大门顺着缓坡下去，柏油变成土路
    for i, (p, q) in enumerate(zip(Y, Y[1:])): ramp('road' if i < 3 else 'dirt2', *p, *q)
    for x in (RX - h + .012, RX + h - .012): bx(m, 'line', x - .006, x + .006, -.80, YN - .055, z, z + .002)
    for i in range(9): y = -.795 + i * .073; bx(m, 'line', RX - .007, RX + .007, y, y + .042, z, z + .002)
    bx(m, 'line', RX - h + .02, RX + h - .02, YN + .062, YN + .076, z, z + .002)
    for i in range(8): x = -.82 + i * .105; bx(m, 'line', x, x + .045, YN - .006, YN + .006, z, z + .001)
    for i in range(6): x = .27 + i * .105; bx(m, 'line', x, x + .045, YN - .006, YN + .006, z, z + .001)
    # 左边护栏在路口拐弯，右边是一排白墩，橙色路标立在护栏外
    x = RX - h - .016; P = [(x, ys + .02), (x, YN - .130), (x - .025, YN - .085), (x - .075, YN - .066), (-.70, YN - .066)]
    for p, q in zip(P, P[1:]): m.beam('rail', (*p, .010), (*q, .010), .012, .026)
    n = 17
    for i in range(n): m.box('white', RX + h + .016, ys + .03 + i * .034, 0, .014, .014, .030)
    for i in range(13): m.box('white', RX + h + .040 + i * .040, YN - .066, 0, .015, .013, .028)
    for px, py in ((x - .026, -.70), (x - .026, -.50), (x - .026, -.32), (-.12, YN - .092), (-.36, YN - .092), (-.58, YN - .092)): m.box('orange', px, py, 0, .022, .015, .050)
def fence(m):
    L = [math.dist(FENCE[i], FENCE[(i + 1) % len(FENCE)]) for i in range(len(FENCE))]; g0, g1 = RX - .10, RX + .10
    for i, l in enumerate(L):
        (x0, y0), (x1, y1) = FENCE[i], FENCE[(i + 1) % len(FENCE)]; n = max(1, round(l / .125)); yy = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        for a, b in (((0, (g0 - x0) / (x1 - x0)), ((g1 - x0) / (x1 - x0), 1)) if i == 0 else ((0, 1),)):
            n = max(1, round(l * (b - a) / .125)); Q = [(x0 + (x1 - x0) * (a + (b - a) * j / n), y0 + (y1 - y0) * (a + (b - a) * j / n)) for j in range(n + 1)]
            rod(m, 'wire', (*Q[0], .050), (*Q[-1], .050), .0085)
            for p in Q: rod(m, 'wire', (*p, -.09), (*p, .060), .0105)
    y = -.812
    for x in (g0, g1): m.box('con2', x, y, -.05, .024, .024, .125)
    for a, b in ((g0, g0 - .045), (g1, g1 + .045)):                             # 两扇门朝里开着
        for z in (.016, .056): rod(m, 'wire', (a, y, z), (b, y + .085, z), .011)
        rod(m, 'wire', (b, y + .085, .01), (b, y + .085, .062), .012); rod(m, 'yellow', (a, y, .036), (b, y + .085, .036), .014)
    bx(m, 'con', g1 + .055, g1 + .135, y + .035, y + .095, 0, .060); bx(m, 'roof', g1 + .048, g1 + .142, y + .028, y + .102, .060, .070); bx(m, 'glass', g1 + .066, g1 + .124, y + .031, y + .036, .030, .052)
def house(m, k, x, y, w, d, h):
    bx(m, k, x - w / 2, x + w / 2, y - d / 2, y + d / 2, -.3, h); parapet(m, x - w / 2, x + w / 2, y - d / 2, y + d / 2, h); m.box('con3', x + w * .2, y, h, w * .25, d * .4, .018); n = max(2, round(w / .034))
    for i in range(n): m.box('dark', x - w / 2 + (i + .5) * w / n, y - d / 2 - .001, h * .42, .015, .006, h * .32)
def extras(m):
    for x, y, s in ((-.62, -.700, .036), (.84, -.47, .032)): m.box('con3', x, y, 0, s * 1.6, s * 1.6, .022); ball(m, 'white', x, y, .050, s, -50, 90, 24, 12)      # 铁丝网边上的白球罩
    for q in (('con', -.74, .60, .17, .085, .065), ('con3', -.34, .70, .10, .07, .050), ('green', .34, .74, .15, .08, .060), ('con', .62, .70, .16, .075, .070), ('con3', -.845, .10, .055, .11, .050)): house(m, *q)
    for i in range(3): cyl(m, 'tank', -.80 + i * .062, .335 + i * .012, -.05, .085, .024, 16); ball(m, 'tank', -.80 + i * .062, .335 + i * .012, .085, .024, 0, 45, 16, 3)     # 球罐西北的一排小立罐
    for i, k in enumerate(('green2', 'con3', 'band', 'orange', 'green2')): m.box(k, -.845 + (i % 3) * .034, -.015 + (i // 3) * .0, .008 + (i // 3) * .028, .029, .064, .027)       # 集装箱
    for x, y, k, a in ((-.165, -.045, 'white', 0), (-.095, -.045, 'band', 0), (.365, -.045, 'white', 0), (.315, -.235, 'green2', 1), (.360, -.235, 'white', 1), (.405, -.235, 'band', 1), (RX + .035, -.47, 'white', 1)):
        w, d = (.025, .050) if a else (.050, .025); m.box(k, x, y, .02, w, d, .020); m.box('glass', x + (0 if a else .012), y + (.014 if a else 0), .040, w * (.85 if a else .35), d * (.35 if a else .85), .009)
def build(m):
    ground(m); roads(m); dome(m); west(m); east(m); fence(m); extras(m)
    tower(m, -.97, -.555, .79, .134, .44, .55); tower(m, .875, -.22, .76, .114, .40); tower(m, .82, .68, .66, .104, .40); tower(m, -.50, .80, .62, .102, .42)

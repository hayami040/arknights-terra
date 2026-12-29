"""浮空园区“螺旋桨天堂”：照 Avg_bg_68_g3（广场和三根塔）、g5（大气囊、黄桅杆、缆车球）、g1（圆弧矮楼、飞碟顶、红招牌架）搭。
一块切角的移动厚板 → 砖红圆广场和水池 → 北边白穹顶后面三根细白塔 → 东北黄桅杆托大气囊 → 四周一圈圆弧矮楼 → 天上八只气球。"""
from citykit import *
MAT = {'white': ('#dedbd0', .6, 0), 'cream': ('#ece4cf', .65, 0), 'cream2': ('#c9bd9f', .7, 0), 'yel': ('#dda93f', .6, 0), 'yel2': ('#b57f2c', .65, 0), 'red': ('#b8452f', .6, 0), 'red2': ('#843024', .7, 0), 'dome': ('#c24e2a', .55, 0),
       'teal': ('#3f8f94', .55, 0), 'mint': ('#74ab9d', .6, 0), 'glass': ('#2f5560', .25, 0), 'glass2': ('#498990', .3, 0), 'grey': ('#8c9287', .7, 0), 'dark': ('#26343a', .6, 0),
       'deck': ('#aaa28c', .85, 0), 'walk': ('#d3ccb8', .8, 0), 'road': ('#46545a', .7, 0), 'bricka': ('#8f5a3c', .85, 0), 'brickb': ('#a2663f', .85, 0), 'brickc': ('#744634', .85, 0), 'water': ('#2f6a74', .12, 0),
       'hull': ('#26343a', .75, 0), 'hull2': ('#1b2322', .85, 0), 'lip': ('#a39c88', .7, 0), 'wheel': ('#59686c', .6, 0), 'mark': ('#bb6644', .7, 0),
       'lane': ('#7d8078', .85, 0), 'dome2': ('#b04526', .55, 0), 'grass': ('#7c7f3f', .95, 0), 'tree': ('#45512f', .95, 0), 'tree2': ('#5d6a36', .95, 0), 'bag': ('#eceae2', .45, 0), 'bag2': ('#a9c4c3', .4, 0)}
TAKEN = []                                   # 已经盖了楼的地，(轮廓, 左, 右, 下, 上)，小铺子绕开
ZD = .088                                    # 甲板面
CX, CY = 0, -.24                             # 水池中心，也是圆弧矮楼的圆心
D2 = math.pi / 180
OUT = [(-.95, -.44), (-.68, -.80), (-.14, -.85), (.58, -.81), (.95, -.50), (.95, .42), (.68, .82), (-.06, .85), (-.64, .80), (-.95, .48)]
pc = lambda deg, r: (CX + r * math.cos(deg * D2), CY + r * math.sin(deg * D2))

def take(P): TAKEN.append((P, min(x for x, y in P), max(x for x, y in P), min(y for x, y in P), max(y for x, y in P))); return P
def free(Q):
    """这块地（轮廓上的点加中心）没有压到别人"""
    a, b, c, d = min(x for x, y in Q), max(x for x, y in Q), min(y for x, y in Q), max(y for x, y in Q); mid = (sum(x for x, y in Q) / len(Q), sum(y for x, y in Q) / len(Q))
    for P, x0, x1, y0, y1 in TAKEN:
        if x0 > b or x1 < a or y0 > d or y1 < c: continue
        if any(inside(p, P) for p in Q + [mid]) or any(inside(p, Q) for p in P): return False
    return True
# ---------- 造型 ----------
def lathe(m, k, x, y, prof, n=28, a=0):
    """旋转体：prof 是 [(半径, 高)…] 从下往上"""
    v = [(x + r * math.cos(a + 2 * math.pi * i / n), y + r * math.sin(a + 2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    if prof[-1][0] > 1e-3: f.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
    if prof[0][0] > 1e-3: f.append(tuple(range(n - 1, -1, -1)))
    m.add(k, v, f)
def ring(m, k, O, I, z0, z1):
    """两圈点数相同的轮廓之间的一道边"""
    n = len(O); m.add(k, [(x, y, z0) for x, y in O] + [(x, y, z1) for x, y in O] + [(x, y, z0) for x, y in I] + [(x, y, z1) for x, y in I], [q for i in range(n) for j in ((i + 1) % n,) for q in ((i, j, n + j, n + i), (n + i, n + j, 3 * n + j, 3 * n + i), (3 * n + i, 3 * n + j, 2 * n + j, 2 * n + i), (2 * n + i, 2 * n + j, j, i))])
def hoop(m, k, x, y, z, R, w, h, n=36): ring(m, k, poly(n, R, 0, x, y), poly(n, R - w, 0, x, y), z, z + h)
def tube(m, k, P, R, n=6):
    """大致竖直的一根柱：P 是 [(x,y,z)…]，R 是每一点的半径"""
    v = [(x + r * math.cos(2 * math.pi * i / n + .4), y + r * math.sin(2 * math.pi * i / n + .4), z) for (x, y, z), r in zip(P, R) for i in range(n)]
    m.add(k, v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)] + [tuple(range((len(P) - 1) * n, len(P) * n))])
def rr(w, d, rad, sub=.05):
    """圆角长方形，长边按 sub 细分，好弯成弧"""
    rad = min(rad, w / 2 - 1e-4, d / 2 - 1e-4); o = []
    for cx, cy, a in ((w / 2 - rad, d / 2 - rad, 0), (-w / 2 + rad, d / 2 - rad, 90), (-w / 2 + rad, -d / 2 + rad, 180), (w / 2 - rad, -d / 2 + rad, 270)): o += [(cx + rad * math.cos((a + t * 18) * D2), cy + rad * math.sin((a + t * 18) * D2)) for t in range(6)]
    p = []; k = max(1, math.ceil(w / sub))
    for i in range(len(o)):
        p.append(o[i]); q = o[(i + 1) % len(o)]
        if i % 12 == 5: p += [(o[i][0] + (q[0] - o[i][0]) * t / k, o[i][1] + (q[1] - o[i][1]) * t / k) for t in range(1, k)]
    return p
def R_(x, y, w, d, rad, a=0):
    """直的圆角楼：返回一个函数，给外扩多少就给出轮廓"""
    ca, sa = math.cos(a), math.sin(a); k = max(1, math.ceil(w / .05)); return lambda o=0: [(x + ca * u - sa * v, y + sa * u + ca * v) for u, v in rr(w + 2 * o, d + 2 * o, rad + o, (w + 2 * o) / k * 1.0001)]
def A_(r0, r1, a0, a1, rad, cx=CX, cy=CY):
    """弯的圆角楼：绕 (cx,cy)，默认水池中心，半径 r0~r1，方位角 a0~a1 度"""
    rm = (r0 + r1) / 2; L = (a1 - a0) * D2 * rm; am = (a0 + a1) / 2 * D2; k = max(1, math.ceil(L / .04))
    return lambda o=0: [(cx + (rm + v) * math.cos(am - u / rm), cy + (rm + v) * math.sin(am - u / rm)) for u, v in reversed(rr(L + 2 * o, r1 - r0 + 2 * o, rad + o, (L + 2 * o) / k * 1.0001))]
def O_(x, y, r, n=30): return lambda o=0: poly(n, r + o, 0, x, y)
def south(P, lim=.45):
    """轮廓上看得见的那几段：起点、终点、外法线、长"""
    for i in range(len(P)):
        (x, y), (X, Y) = P[i], P[(i + 1) % len(P)]; l = math.hypot(X - x, Y - y)
        if l > 1e-5 and (x - X) / l < lim: yield (x, y), (X, Y), ((Y - y) / l, (x - X) / l), l
def slots(m, k, P, z, h, sp, w, lim=.45):
    """沿外墙排竖窗，走弧长，不管段有多短"""
    acc = sp * .5
    for p, q, n, l in south(P, lim):
        while acc < l:
            t = acc / l; x, y = p[0] + (q[0] - p[0]) * t + n[0] * .0014, p[1] + (q[1] - p[1]) * t + n[1] * .0014; tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)]); acc += sp
        acc -= l
def port(m, k, x, y, z, r, n, off=.0016, sides=10):
    """墙上的圆窗，n 是外法线"""
    m.add(k, [(x + n[0] * off - n[1] * r * math.cos(i * 2 * math.pi / sides), y + n[1] * off + n[0] * r * math.cos(i * 2 * math.pi / sides), z + r * math.sin(i * 2 * math.pi / sides)) for i in range(sides)], [tuple(range(sides))])
def bldg(m, sh, z, nf, fh, wall='cream', rim='cream', roof='white', win='band', glass='glass', rw=.0085, sp=.019, plinth=True):
    """一栋流线矮楼：每层一道深窗带或一排竖窗，层间出一道薄檐，顶上一圈女儿墙。返回屋面高度"""
    take(sh(.010)); plinth and m.prism('walk', sh(.012), z - .001, z + .004)
    for i in range(nf):
        b = z + i * fh
        if win == 'band': m.prism(wall, sh(), b, b + fh * .34); m.prism(glass, sh(-.005), b + fh * .34, b + fh * .74); m.prism(wall, sh(), b + fh * .74, b + fh); slots(m, wall, sh(-.0035), b + fh * .34, fh * .42, .030, .0045)
        else: m.prism(wall, sh(), b, b + fh); slots(m, glass, sh(), b + fh * .20, fh * .56, sp, sp * .5)
        if i < nf - 1: m.prism(rim, sh(.005), b + fh * .93, b + fh * 1.04)
    t = z + nf * fh; m.prism(roof, sh(-.004), t - .002, t + .002); ring(m, rim, sh(.004), sh(.004 - rw), t - .007, t + .0048); return t + .002
def kit(m, r, x, y, t, a, n=3, w=.10, k=('grey', 'cream2', 'glass2')):
    """屋顶上的设备：一排机箱、天窗"""
    ca, sa = math.cos(a), math.sin(a)
    for i in range(n): u = (i - (n - 1) / 2) * w / max(1, n - 1); q = r.uniform(-.008, .008); m.box(r.choice(k), x + ca * u - sa * q, y + sa * u + ca * q, t, r.uniform(.014, .026), r.uniform(.012, .020), r.uniform(.006, .014), a)
def saucer(m, x, y, z, R, k, k2, t=.030, n=40):
    """飞碟顶：下面是碗，上面是缓坡，边是薄的"""
    lathe(m, k2, x, y, [(R * .30, z), (R * .72, z + t * .30), (R * .97, z + t * .62)], n); lathe(m, k, x, y, [(R * .97, z + t * .62), (R, z + t * .72), (R * .97, z + t * .84), (R * .60, z + t * 1.10), (R * .25, z + t * 1.22)], n)
    if R > .1:
        for i in range(20): a = i * math.pi / 10; m.beam(k2, (x + R * .60 * math.cos(a), y + R * .60 * math.sin(a), z + t * 1.10 - .0012), (x + R * .95 * math.cos(a), y + R * .95 * math.sin(a), z + t * .86 - .0012), .0042, .002)
def sweep(m, k, x, y, z, w, d, rise, a=0, t=.009, back=.3, n=10):
    """往一头翘起来的薄屋顶：u 从低头到高头"""
    ca, sa = math.cos(a), math.sin(a); v = []
    for i in range(n + 1):
        s = i / n; u = (s - .5) * w; h = z + rise * max(0, (s - back) / (1 - back)) ** 1.8 + rise * .25 * max(0, (back - s) / back) ** 2; W = d / 2 * (.80 + .34 * s)
        for e, q in ((-W, 0), (W, 0), (W, t), (-W, t)): v.append((x + ca * u - sa * e, y + sa * u + ca * e, h + q))
    m.add(k, v, [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(n) for j in range(4)] + [(0, 1, 2, 3), (4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n)])
def bush(m, r, x, y, z, s, k='tree'): lathe(m, k, x, y, [(s * .75, z), (s * 1.02, z + s * .55), (s * .92, z + s * 1.15), (s * .55, z + s * 1.6), (0, z + s * 1.75)], 9, r.random())
def clip(P, a, b, c):
    """多边形留下 a*x+b*y<=c 的一半"""
    o = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]; s, t = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if s <= 0: o.append(p)
        if s * t < 0: f = s / (s - t); o.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
    return o
def inset(P, t):
    o = P
    for i in range(len(P)): p, q = P[i], P[(i + 1) % len(P)]; l = math.hypot(q[0] - p[0], q[1] - p[1]); nx, ny = (q[1] - p[1]) / l, -(q[0] - p[0]) / l; o = clip(o, nx, ny, nx * p[0] + ny * p[1] - t)
    return o

# ---------- 会走的厚板 ----------
def deck(m, r):
    m.prism('hull2', inset(OUT, .05), -.3, ZD - .03)
    W = lambda P: clip(P, 1, -.03, -.492); E = lambda P: clip(P, -1, -.03, -.492); mid = clip(clip(OUT, -1, .03, .492), 1, .03, .492)
    for P in (clip(W(OUT), .05, 1, .155), clip(W(OUT), -.05, -1, -.155), clip(E(OUT), -.05, 1, .165), clip(E(OUT), .05, -1, -.165), mid):
        P = inset(P, .009); m.prism('hull', P, .030, ZD - .012); m.prism('lip', inset(P, -.0) , ZD - .012, ZD - .001); m.prism('deck', inset(P, .010), ZD - .002, ZD)
    n = len(OUT)
    for i in range(n):                                                                          # 裙边的竖肋和下面的履带
        p, q = OUT[i], OUT[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = math.sin(a), -math.cos(a)
        if ny > .3: continue
        c = int(L / .055)
        for j in range(c): t = (j + .5) / c; m.box('hull2' if j % 2 else 'wheel', p[0] + (q[0] - p[0]) * t + nx * .001, p[1] + (q[1] - p[1]) * t + ny * .001, .038, .020, .014, ZD - .056, a)
        c = max(1, int((L - .06) / .185))
        for j in range(c): t = (.03 + (L - .06) * (j + .5) / c) / L; track(m, p[0] + (q[0] - p[0]) * t + nx * .004, p[1] + (q[1] - p[1]) * t + ny * .004, a)
def rim(m, r):
    P = inset(OUT, .016); n = len(P)
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); c = max(1, int(L / .034))
        for j in range(c):
            t = (j + .5) / c; x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; Q = [(x + e * .014 * math.cos(a) - f * .008 * math.sin(a), y + e * .014 * math.sin(a) + f * .008 * math.cos(a)) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            if abs(abs(x - .03 * y * (1 if x < 0 else -1)) - .492) < .022 or not free(Q): continue
            if r.random() < .34: bush(m, r, x, y, ZD - .001, r.uniform(.010, .013), r.choice(('tree', 'tree2')))
            else: m.box('walk', x, y, ZD - .001, .024, .007, .010, a)
    for (x, y), a in (((-.41, -.829), -.09), ((.30, -.834), .055), ((.76, -.657), .70), ((-.80, -.643), -.93)): m.box('mark', x + .006 * math.sin(a), y - .006 * math.cos(a), .038, .052, .012, .030, a)
def track(m, x, y, a):
    """一组履带：扁的环，侧面三个轮子"""
    ca, sa = math.cos(a), math.sin(a); n = (sa, -ca); w, h = .150, .066; z0 = -.028
    S = [(u, v + z0 + h / 2) for u, v in rr(w, h, h * .49)]; T = lambda u, e, z: (x + ca * u + n[0] * e, y + sa * u + n[1] * e, z); c = len(S)
    m.add('hull2', [T(u, -.05, z) for u, z in S] + [T(u, .030, z) for u, z in S], [(i, (i + 1) % c, c + (i + 1) % c, c + i) for i in range(c)] + [tuple(range(c, 2 * c))])
    S2 = [(u * .985, (z - z0 - h / 2) * .93 + z0 + h / 2) for u, z in S]; m.add('wheel', [T(u, .0305, z) for u, z in S] + [T(u * .93, .0305, (z - z0 - h / 2) * .80 + z0 + h / 2) for u, z in S], [(i, (i + 1) % c, c + (i + 1) % c, c + i) for i in range(c)])
    for u in (-.046, 0, .046): port(m, 'wheel', *T(u, .030, 0)[:2], z0 + h / 2, .0185, n, .002, 12); port(m, 'hull2', *T(u, .030, 0)[:2], z0 + h / 2, .007, n, .003, 8)
def road(m, r, a, r0, w=.050):
    n = (math.cos(a * D2), math.sin(a * D2)); I = inset(OUT, .012); r1 = max(q / 200 for q in range(90, 240) if inside(pc(a, q / 200), I)); p, q = (*pc(a, r0), ZD - .004), (*pc(a, r1), ZD - .004); m.beam('walk', p, q, w + .030, .006); m.beam('road', p, q, w, .0075); t = (-n[1], n[0]); W = w / 2 + .026; e0, e1 = pc(a, .505), pc(a, r1)
    take([(e0[0] + t[0] * W * s, e0[1] + t[1] * W * s) if f == 0 else (e1[0] + t[0] * W * s, e1[1] + t[1] * W * s) for f, s in ((0, -1), (1, -1), (1, 1), (0, 1))]); c = int((r1 - .54) / .042)
    for i in range(c):
        for s in (-1, 1): x, y = pc(a, .535 + i * .042); r.random() < .85 and bush(m, r, x + t[0] * (w / 2 + .014) * s, y + t[1] * (w / 2 + .014) * s, ZD + .001, r.uniform(.0105, .0135), r.choice(('tree', 'tree', 'tree2')))
ROADS = (27, -40, -90, -138, 157)
def plaza(m, r):
    n = 60; z = ZD
    lathe(m, 'walk', CX, CY, [(.500, z - .01), (.500, z + .002)], 64); lathe(m, 'road', CX, CY, [(.485, z), (.485, z + .0035)], 64); lathe(m, 'walk', CX, CY, [(.432, z), (.432, z + .005)], 64); lathe(m, 'bricka', CX, CY, [(.392, z), (.392, z + .006)], 64)
    for a in ROADS: road(m, r, a, .47)
    for j, (r0, r1) in enumerate(((.225, .262), (.262, .304), (.304, .346), (.346, .390))):       # 砖红地砖，一圈圈深浅不一
        for i in range(n):
            a, b = 360 / n * (i + .5 * (j % 2)), 360 / n * (i + 1 + .5 * (j % 2)); k = r.choices(('bricka', 'brickb', 'brickc'), (4, 4, 1.6))[0]
            if k != 'bricka': m.add(k, [(*pc(a, r0), z + .0068), (*pc(a, r1), z + .0068), (*pc(b, r1), z + .0068), (*pc(b, r0), z + .0068)], [(0, 1, 2, 3)])
    lathe(m, 'white', CX, CY, [(.222, z), (.222, z + .014), (.216, z + .017), (.186, z + .017), (.184, z + .010)], 64); lathe(m, 'water', CX, CY, [(.185, z), (.185, z + .012)], 64)
    lathe(m, 'white', CX, CY, [(.074, z), (.074, z + .020), (.066, z + .024)], 40); lathe(m, 'glass2', CX, CY, [(.052, z + .02), (.052, z + .026)], 32); lathe(m, 'white', CX, CY, [(.020, z + .02), (.012, z + .045), (.030, z + .052), (.026, z + .058)], 20)
    for a0, a1 in ((36, 66), (114, 146), (170, 206), (222, 250), (290, 316), (334, 372)):         # 广场外圈的矮树篱，四面留口
        c = round((a1 - a0) / 3.2)
        for i in range(c):
            a, b = a0 + (a1 - a0) * i / c, a0 + (a1 - a0) * (i + 1) / c; h = r.uniform(.012, .021); m.prism(r.choice(('tree', 'tree', 'tree2')), [pc(a, .400), pc(a, .424), pc(b, .424), pc(b, .400)], z, z + .005 + h)
    for a in (30, 72, 108, 151, 165, 211, 218, 254, 286, 321, 328, 377): bush(m, r, *pc(a, .412), z + .004, r.uniform(.017, .022), r.choice(('tree', 'tree2')))
    for a in (20, 50, 130, 160, 200, 235, 305, 340): lamp(m, *pc(a, .375))
def lamp(m, x, y, h=.085): m.box('dark', x, y, ZD, .008, .008, h); lathe(m, 'dark', x, y, [(.005, ZD + h - .004), (.015, ZD + h + .003), (.013, ZD + h + .009), (0, ZD + h + .011)], 10)

# ---------- 穹顶和三根塔 ----------
def cluster(m, x, y, prof, cols, w, k='white', twist=0, a0=.4):
    """几根细柱并成一束：prof 是 [(高, 离中心多远, 粗细)…]"""
    for i in range(cols):
        a = a0 + 2 * math.pi * i / cols; tube(m, k, [(x + R * math.cos(a + twist * j / len(prof)), y + R * math.sin(a + twist * j / len(prof)), z) for j, (z, R, q) in enumerate(prof)], [q * w for z, R, q in prof], 6)
def smooth(P, n=5):
    """把几个控制点连成光滑的腰线"""
    o = []
    for i in range(len(P) - 1):
        for j in range(n): t = j / n; s = t * t * (3 - 2 * t) * .5 + t * .5; o.append((P[i][0] + (P[i + 1][0] - P[i][0]) * t,) + tuple(P[i][q] + (P[i + 1][q] - P[i][q]) * s for q in range(1, len(P[i]))))
    return o + [P[-1]]
def towers(m, r):
    z = ZD; x, y = .02, .345                                                                      # 宽矮的白穹顶
    lathe(m, 'walk', x, y, [(.275, z), (.275, z + .004)], 56); lathe(m, 'glass', x, y, [(.222, z), (.226, z + .026)], 56); lathe(m, 'white', x, y, [(.236, z + .022), (.252, z + .027), (.252, z + .034), (.200, z + .056), (.140, z + .080), (.080, z + .098), (.050, z + .104)], 56)
    for i in range(28): a = i * 2 * math.pi / 28; m.box('white', x + .228 * math.cos(a), y + .228 * math.sin(a), z, .010, .006, .026, a)
    for i in range(14):
        a = (i + .5) * 2 * math.pi / 14; P = [(.250, .0345), (.200, .0565), (.140, .0805), (.082, .0985)]
        for (p, h), (q, g) in zip(P, P[1:]): m.beam('cream2', (x + p * math.cos(a), y + p * math.sin(a), z + h - .001), (x + q * math.cos(a), y + q * math.sin(a), z + g - .001), .006, .003)
    m.box('white', x, y - .245, z, .074, .070, .044); m.box('cream', x, y - .245, z + .044, .086, .082, .006); m.box('dark', x, y - .281, z, .030, .003, .028)                    # 门厅和台阶
    for i in range(4): m.box('walk', x, y - .285 - i * .014, z, .110, .016, .020 - i * .005)
    for s in (-1, 1): m.box('grey', x + s * .085, y - .275, z, .048, .062, .026, 0, .35)
    tx, ty = -.02, .43                                                                            # 主塔：座、玻璃圆舱、四根细柱、双层圆盘
    lathe(m, 'white', tx, ty, [(.090, z), (.078, z + .09), (.074, .190), (.122, .212), (.126, .222), (.120, .228)], 40); lathe(m, 'glass', tx, ty, [(.112, .226), (.090, .272)], 40); lathe(m, 'white', tx, ty, [(.094, .268), (.096, .276), (.074, .292), (.070, .300)], 40); lathe(m, 'glass2', tx, ty, [(.064, .298), (.052, .326)], 32); lathe(m, 'white', tx, ty, [(.055, .322), (.056, .330), (.034, .348), (.020, .352)], 32)
    for i in range(20): a = i * 2 * math.pi / 20; m.beam('white', (tx + .114 * math.cos(a), ty + .114 * math.sin(a), .226), (tx + .091 * math.cos(a), ty + .091 * math.sin(a), .270), .006, .004)
    cluster(m, tx, ty, smooth([(.320, .050, 1.10), (.480, .036, .95), (.680, .027, .85), (.860, .036, .95), (1.010, .076, 1.15)]), 4, .0120); lathe(m, 'cream2', tx, ty, [(.016, .33), (.011, .68), (.018, 1.0)], 10)
    for h, R in ((.46, .040), (.68, .032), (.86, .040)): hoop(m, 'white', tx, ty, h, R + .006, .010, .010, 20)
    lathe(m, 'cream2', tx, ty, [(.070, 1.000), (.118, 1.008)], 48); lathe(m, 'white', tx, ty, [(.118, 1.008), (.132, 1.014), (.132, 1.026), (.112, 1.032)], 48); lathe(m, 'glass', tx, ty, [(.104, 1.030), (.116, 1.048)], 48)
    lathe(m, 'cream2', tx, ty, [(.112, 1.046), (.190, 1.060)], 56); lathe(m, 'white', tx, ty, [(.190, 1.060), (.205, 1.068), (.205, 1.080), (.196, 1.085), (.142, 1.096)], 56); lathe(m, 'glass', tx, ty, [(.142, 1.094), (.112, 1.110)], 48); lathe(m, 'white', tx, ty, [(.114, 1.107), (.112, 1.114), (.070, 1.124), (.066, 1.120)], 48); lathe(m, 'glass2', tx, ty, [(.056, 1.118), (.040, 1.134)], 32); lathe(m, 'white', tx, ty, [(.043, 1.131), (.040, 1.139), (.016, 1.148), (0, 1.150)], 24)
    for i in range(24): a = (i + .5) * 2 * math.pi / 24; m.beam('white', (tx + .142 * math.cos(a), ty + .142 * math.sin(a), 1.0945), (tx + .112 * math.cos(a), ty + .112 * math.sin(a), 1.1105), .007, .002)
    for i in range(16): a = i * 2 * math.pi / 16; m.beam('grey', (tx + .197 * math.cos(a), ty + .197 * math.sin(a), 1.0838), (tx + .150 * math.cos(a), ty + .150 * math.sin(a), 1.0935), .005, .002)
    lattice(m, .315, .40); needle(m, -.285, .42)
def lattice(m, x, y):
    """第二根：镂空的细腰格构塔，三分之二高处两道大圆环，顶上张开"""
    z = ZD; lathe(m, 'white', x, y, [(.100, z), (.092, z + .030), (.070, z + .050), (.064, z + .060)], 36); hoop(m, 'glass', x, y, z + .008, .101, .02, .012)
    P = smooth([(.140, .056, 1.15), (.290, .038, 1.0), (.470, .027, .9), (.620, .032, .95), (.730, .056, 1.1)], 4); N = 6; tube(m, 'cream2', [(x, y, .13), (x, y, .72)], [.018, .012], 8)
    for i in range(N): a = i * 2 * math.pi / N + .2; tube(m, 'white', [(x + R * math.cos(a), y + R * math.sin(a), h) for h, R, q in P], [.0068 * q for h, R, q in P], 5)
    for j in range(0, len(P) - 1, 2):
        (h0, R0, _), (h1, R1, _) = P[j], P[min(j + 2, len(P) - 1)]; hoop(m, 'white', x, y, h0 - .004, R0 + .006, .010, .008, 18)
        for i in range(N): a, b = i * 2 * math.pi / N + .2, (i + (1 if j % 4 else -1)) * 2 * math.pi / N + .2; tube(m, 'white', [(x + R0 * math.cos(a), y + R0 * math.sin(a), h0), (x + R1 * math.cos(b), y + R1 * math.sin(b), h1)], [.0048, .0048], 4)
    for h, R in ((.545, .078), (.580, .064)): hoop(m, 'white', x, y, h, R, .010, .008); [m.beam('white', (x, y, h), (x + (R - .004) * math.cos(i * 2.094), y + (R - .004) * math.sin(i * 2.094), h), .006, .006) for i in range(3)]
    lathe(m, 'white', x, y, [(.040, .716), (.062, .728), (.062, .738), (.030, .746)], 28); tube(m, 'white', [(x, y, .74), (x, y, .855)], [.0085, .0065], 8)
def needle(m, x, y):
    """第三根：细柱，八成高处套深色双层小圆盘，顶上一根针"""
    z = ZD; lathe(m, 'glass2', x, y, [(.112, z), (.106, z + .018), (.078, z + .038)], 36); lathe(m, 'white', x, y, [(.080, z + .034), (.082, z + .042), (.052, z + .056), (.046, z + .080), (.034, z + .086)], 32); hoop(m, 'white', x, y, z, .120, .010, .010)
    cluster(m, x, y, smooth([(.165, .026, 1.1), (.330, .017, .9), (.470, .021, .95), (.560, .044, 1.1)], 4), 4, .0085); tube(m, 'cream2', [(x, y, .16), (x, y, .56)], [.012, .010], 8)
    lathe(m, 'dark', x, y, [(.044, .556), (.068, .564), (.070, .570), (.060, .576)], 32); lathe(m, 'white', x, y, [(.052, .575), (.052, .582)], 32); lathe(m, 'grey', x, y, [(.056, .581), (.078, .588), (.078, .596), (.050, .606)], 32); lathe(m, 'white', x, y, [(.046, .604), (.040, .614), (.012, .618)], 28); tube(m, 'white', [(x, y, .61), (x, y, .745)], [.0095, .0075], 8)

# ---------- 大气囊和黄桅杆 ----------
def bag(m, x, y, z0=.480, R=.176, H=.385):
    """倒过来的灯泡：上圆下尖，一圈竖褶，白和半透的青灰相间；鼓肚上一圈深色刻度环"""
    n = 80; P = [(.09, 0), (.12, .05), (.20, .13), (.36, .22), (.57, .32), (.77, .42), (.91, .52), (.985, .60), (1.0, .67), (.97, .75), (.88, .835), (.72, .905), (.50, .955), (.26, .985), (.12, .995)]
    for j in range(len(P) - 1):
        (a, h), (b, g) = P[j], P[j + 1]
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; e0, e1 = (1, .965) if i % 2 == 0 else (.965, 1); k = 'bag2' if i % 4 == 1 else 'bag'
            if j == 6: k = 'dark' if i % 4 < 2 else 'bag'
            m.add(k, [(x + R * q * e * math.cos(t), y + R * q * e * math.sin(t), z0 + f * H) for q, f, e, t in ((a, h, e0, t0), (a, h, e1, t1), (b, g, e1, t1), (b, g, e0, t0))], [(0, 1, 2, 3)])
    T = z0 + .995 * H; hoop(m, 'white', x, y, z0 + .672 * H, R * 1.008, .008, .005, 60); hoop(m, 'white', x, y, z0 + .885 * H, R * .80, .010, .006, 48); lathe(m, 'white', x, y, [(R * .27, T - .012), (R * .27, T + .003), (R * .18, T + .007)], 28); lathe(m, 'glass2', x, y, [(R * .17, T + .004), (R * .10, T + .013), (0, T + .016)], 20)
def mast(m, r):
    """黄色方桅杆：平台、斜梯、两圈大圆环、伸出去的臂，臂上吊着缆车球"""
    x, y = .665, .30; z = ZD; take(poly(24, .200, 0, x, y))
    lathe(m, 'walk', x, y, [(.190, z), (.190, z + .006)], 48); lathe(m, 'glass', x, y, [(.178, z), (.178, z + .008)], 48); lathe(m, 'white', x, y - .01, [(.110, z), (.110, z + .013), (.100, z + .015)], 40); lathe(m, 'grey', x, y, [(.060, z + .01), (.060, z + .05)], 24); lathe(m, 'grey', x, y, [(.070, .150), (.128, .158), (.130, .164), (.070, .170)], 44); hoop(m, 'white', x, y, .162, .132, .010, .006, 44); hoop(m, 'dark', x, y, .168, .082, .014, .004, 36); [m.box('yel2', x + .100 * math.cos(i * math.pi / 3 + .3), y + .100 * math.sin(i * math.pi / 3 + .3), .165, .016, .016, .012, i * math.pi / 3 + .3) for i in range(6)]
    m.box('yel', x, y, z, .044, .044, .40); m.box('yel2', x, y, .30, .060, .060, .024); m.box('yel2', x, y, .392, .056, .056, .020); m.box('white', x, y, .486, .100, .020, .014); m.box('white', x, y, .486, .020, .100, .014)
    for s in (-1, 1): m.box('white', x + s * .045, y, .486, .012, .024, .034)
    hoop(m, 'dark', x, y, .330, .138, .014, .012, 48); hoop(m, 'dark', x, y, .408, .108, .012, .011, 44); hoop(m, 'white', x, y, .345, .098, .010, .008, 40)
    for h, R in ((.332, .132), (.410, .102)):
        for i in range(4): a = i * math.pi / 2 + .5; m.beam('yel', (x, y, h), (x + R * math.cos(a), y + R * math.sin(a), h), .010, .009)
    for a, L in ((-2.75, .215), (-.55, .175)):                                                     # 吊缆车球的两根臂
        X, Y = x + L * math.cos(a), y + L * math.sin(a); m.beam('yel', (x, y, .368), (X, Y, .374), .017, .015); m.box('white', X, Y, .368, .026, .026, .018, a); m.box('dark', X, Y, .322, .007, .007, .05); s = .031
        lathe(m, 'yel', X, Y, [(s * .92, .292), (s * .97, .300), (s * .75, .318), (s * .3, .328)], 18); lathe(m, 'glass2', X, Y, [(s * .99, .280), (s * .97, .293)], 18); lathe(m, 'white', X, Y, [(s * .35, .258), (s * .8, .267), (s * .98, .281)], 18)
    m.beam('white', (x - .16, y - .13, z + .005), (x - .055, y - .045, .160), .022, .006); m.beam('white', (x + .15, y - .14, z + .005), (x + .06, y - .05, .160), .018, .006)
    bag(m, x, y)

# ---------- 四周的矮楼 ----------
def east(m, r):
    """东边：两层流线白楼托着黄色圆窗楼，顶上一只黄色大圆盘和红招牌（g3 右边那座）"""
    sh = A_(.535, .745, -24, 15, .06); t = bldg(m, sh, ZD, 2, .042, 'cream', 'cream', 'grey', 'slot'); ring(m, 'white', sh(.024), sh(-.010), t - .005, t + .003); s2 = A_(.560, .725, -22, -10, .03); u = bldg(m, s2, t, 1, .034, 'white', 'cream', 'white', 'band', plinth=False); kit(m, r, *pc(-16, .645), u, -16 * D2 + 1.57, 4, .10)
    x, y, w, d, h = .690, -.225, .140, .100, .150; m.box('yel', x, y, t, w, d, h)
    for i in range(6):
        for q in (0, 1, 2, 4, 5): port(m, 'glass', x - w / 2 + (i + .5) * w / 6, y - d / 2, t + .018 + q * .0225, .0078, (0, -1))
    for i in range(4): m.box('cream', x - w / 2 - .004 - i * .012, y - .01, t, .007, .072 - i * .006, h)
    m.box('white', x + w / 2 + .012, y + .012, t, .026, d * .8, h * .62); m.box('cream', x + w / 2 + .034, y + .02, t, .022, d * .5, h * .40)
    X, Y, T = x - .030, y + .002, t + h - .004; saucer(m, X, Y, T, .150, 'yel', 'yel2', .032, 56); hoop(m, 'yel2', X, Y, T + .029, .100, .006, .004, 44); q = Y - .040; f = lambda o, e: [(X - .062 - o, e, T + .050 - o), (X + .082 + o, e, T + .050 - o), (X + .098 + o, e, T + .122 + o), (X - .078 - o, e, T + .094 + o)]
    for u in (-.045, .010, .066): m.box('dark', X + u, q, T + .022, .008, .012, .036)
    m.add('red', f(.006, q - .009) + f(.006, q + .009), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); m.add('cream', f(-.006, q - .0105), [(0, 1, 2, 3)])
    for i, (w, h) in enumerate(((.018, .026), (.011, .020), (.014, .022), (.011, .022), (.014, .028), (.018, .034))): u = -.050 + i * .023; m.box('red', X + u, q - .011, T + .073 + (u + .06) * .10 - h / 2 + .006, w, .003, h)
    tube(m, 'dark', [(X + .040, q + .024, T + .030), (X + .040, q + .024, T + .125), (X + .040, q + .024, T + .165)], [.015, .013, .004], 8)
    kit(m, r, .590, -.150, t, .2, 3, .05); lathe(m, 'glass2', .575, -.085, [(.026, t), (.020, t + .012), (0, t + .018)], 20)
def west(m, r):
    """西边：奶白底层、黄色檐口、上面错出来一只带圆窗的黄盒子，后面一栋长楼顶着一整片往广场扬起来的薄翼（g3 左边那座）"""
    sh = A_(.535, .720, 170, 212, .05); t = bldg(m, sh, ZD, 1, .068, 'cream', 'yel', 'cream', 'slot'); ring(m, 'yel', sh(.012), sh(.002), t - .022, t + .008); lathe(m, 'glass2', *pc(175, .665), [(.024, t), (.018, t + .012), (0, t + .017)], 20); kit(m, r, *pc(207, .685), t, 207 * D2 + 1.57, 3, .06)
    sh2 = A_(.520, .640, 179, 206, .032); m.prism('cream', sh2(-.012), t, t + .022); m.prism('yel', sh2(), t + .022, t + .070); m.prism('cream', sh2(-.010), t + .070, t + .073); ring(m, 'yel2', sh2(.002), sh2(-.007), t + .068, t + .078)
    for q in (184, 190, 196, 202): x, y = pc(q, .588); m.box('glass2', x, y, t + .072, .050, .020, .006, q * D2); m.box('grey', *pc(q + 2.6, .570), t + .072, .014, .014, .010, q * D2)
    for a in (182, 188, 194, 200): x, y = pc(a, .5195); port(m, 'glass', x, y, t + .047, .0135, (-math.cos(a * D2), -math.sin(a * D2)), .002)
    x, y = pc(206, .580); f = 206 * D2; n = (-math.sin(f), math.cos(f)); [port(m, 'glass', x + n[0] * .0005 + math.cos(f) * s, y + n[1] * .0005 + math.sin(f) * s, t + .047, .0135, n, .003) for s in (-.034, 0, .034)]
    X, Y, a = -.720, .020, -.20; sh = R_(X, Y, .260, .100, .025, a); t = bldg(m, sh, ZD, 2, .046, 'cream', 'cream', 'cream2', 'slot'); m.prism('cream', R_(X + .055, Y - .012, .110, .075, .012, a)(), t, t + .040); slots(m, 'glass', R_(X + .055, Y - .012, .110, .075, .012, a)(), t + .008, .026, .019, .010); sweep(m, 'white', X + .012, Y - .002, t + .012, .350, .140, .078, a, .008, .40, 18); sweep(m, 'mint', X + .010, Y - .001, t + .0190, .330, .118, .076, a, .003, .40, 18)
    sh = R_(X - .095, Y - .105, .120, .070, .02, a); t = bldg(m, sh, ZD, 1, .056, 'cream', 'teal', 'white', 'band'); kit(m, r, X - .095, Y - .105, t, a, 3, .06)
def southwest(m, r):
    """西南：g1 那组——白色大圆筒、扣歪的赭黄椭圆飞碟顶、横穿出来带圆窗的黄梁、青绿檐口的圆楼"""
    x, y = -.600, -.555; sh = O_(x, y, .098, 40); t = bldg(m, sh, ZD, 2, .042, 'cream', 'cream', 'white', 'band'); m.prism('glass', O_(x + .012, y - .004, .066)(), t, t + .022); saucer(m, x + .012, y - .004, t + .014, .122, 'yel', 'yel2', .032, 44); lathe(m, 'yel2', x + .012, y - .004, [(.052, t + .044), (.048, t + .056), (.02, t + .058)], 28)
    a = .42; ca, sa = math.cos(a), math.sin(a); X, Y = x + .165, y - .045; sh2 = R_(X, Y, .150, .062, .012, a); take(sh2(.01)); m.prism('cream', R_(X, Y, .13, .045, .01, a)(), ZD, .125); m.prism('yel', sh2(), .125, .172); ring(m, 'yel2', sh2(.003), sh2(-.007), .168, .178); m.prism('cream', sh2(-.009), .170, .1735)
    for s in (-.050, -.012, .026, .058): port(m, 'glass', X + ca * s + sa * .031, Y + sa * s - ca * .031, .149, .0135, (sa, -ca), .002)
    [m.box('grey', X + ca * u, Y + sa * u, .173, .020, .018, .008, a) for u in (-.045, 0, .04)]; q = O_(-.795, -.425, .068, 32); take(q(.01)); m.prism('glass', q(-.006), ZD, .118); m.prism('cream', q(), .118, .165); ring(m, 'teal', q(.010), q(-.006), .160, .174); m.prism('white', q(-.006), .163, .166); lathe(m, 'glass2', -.795, -.425, [(.030, .165), (.022, .178), (0, .184)], 20)
def star(m, x, y, z, R, k='yel', a=0):
    """四角星，竖着朝南"""
    P = [(R * (1 if i % 2 == 0 else .24) * (1.25 if i % 4 == 0 else 1) * math.sin(i * math.pi / 4), R * (1 if i % 2 == 0 else .24) * (1.25 if i % 4 == 0 else 1) * math.cos(i * math.pi / 4)) for i in range(8)]; ca, sa = math.cos(a), math.sin(a)
    m.add(k, [(x + u * ca + e * sa, y + u * sa - e * ca, z + v) for e in (.004, -.004) for u, v in P], [tuple(range(7, -1, -1)), tuple(range(8, 16))] + [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)])
def signs(m, r):
    """东南：红色斜腿的招牌架，斜挂一块黄字牌，上面架一枚深青火箭（g1 的 Sky Cruiser）；旁边一栋红色竖肋小楼"""
    x, y = .515, -.585; z = ZD; m.prism('walk', R_(x, y, .210, .070, .02)(), z, z + .005); take(R_(x + .01, y, .260, .090, .02)())
    F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]; slab = lambda k, P, e0, e1: m.add(k, [(x + u, y + e0, z + v) for u, v in P] + [(x + u, y + e1, z + v) for u, v in P], F)
    slab('red', [(-.040, 0), (-.012, 0), (-.072, .150), (-.112, .150)], -.010, .010); slab('red', [(-.112, .148), (-.072, .148), (-.036, .232), (-.066, .240)], -.010, .010)          # 回旋镖一样折一下的粗腿
    slab('red', [(.028, 0), (.046, 0), (-.052, .160), (-.074, .150)], .002, .016); slab('teal', [(-.112, .142), (.165, .036), (.165, .050), (-.112, .160)], -.008, .012)
    slab('red2', [(-.112, .152), (.096, .077), (.106, .137), (-.104, .222)], -.012, -.006)
    for i, (w, h) in enumerate(((.034, .056), (.018, .036), (.020, .038), (.030, .052), (.018, .036), (.020, .044))):          # 一行黄字
        u = -.082 + i * .032; c = .178 - (u + .082) * .36; slab('yel', [(u - w / 2 - .004, c - h / 2), (u + w / 2 - .004, c - h / 2), (u + w / 2 + .004, c + h / 2), (u - w / 2 + .004, c + h / 2)], -.022, -.010)
    v = [(-.088, .010), (-.060, .022), (.010, .024), (.056, .015), (.090, .002)]; n = 12; c, s = math.cos(-.27), math.sin(-.27); V = []
    for u, g in v: V += [(x + .004 + c * u - s * g * math.sin(i * 2 * math.pi / n), y + .010 + g * math.cos(i * 2 * math.pi / n), .318 + s * u + c * g * math.sin(i * 2 * math.pi / n)) for i in range(n)]
    m.add('glass2', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(v) - 1) for i in range(n)] + [tuple(range(n))]); m.box('yel', x - .078, y + .010, .334, .026, .008, .034, 0, .5); m.box('yel', x - .076, y + .010, .332, .026, .064, .006)
    X, Y = .745, -.555; sh = R_(X, Y, .150, .105, .022, -.62); t = bldg(m, sh, z, 1, .062, 'red', 'red2', 'red', 'slot', 'red2'); q = R_(X + .028, Y - .012, .075, .070, .02, -.62); u = bldg(m, q, t, 1, .034, 'cream', 'cream', 'white', 'band', plinth=False); kit(m, r, X - .040, Y + .032, t, -.62, 2, .03, ('red2', 'grey')); star(m, .865, -.465, .165, .034); m.box('white', .865, -.460, z, .007, .007, .080)
    for a0, a1, k, h, w in ((-62, -47, 'teal', .044, 'band'), (-82, -64, 'cream', .036, 'slot'), (-116, -98, 'yel', .036, 'slot'), (-133, -118, 'cream', .046, 'band')): sh = A_(.518, .572, a0, a1, .024); t = bldg(m, sh, z, 1, h, 'cream', k, 'white', w); kit(m, r, *pc((a0 + a1) / 2, .545), t, (a0 + a1) / 2 * D2 + 1.57, 3, .07)
def shoulder(m, k, x, y, w, d, z0, z1, rad):
    """立面顶上两角是圆的一片高墙，朝南"""
    P = [(-w / 2, z0), (w / 2, z0)] + [(w / 2 - rad + rad * math.cos(i * 15 * D2), z1 - rad + rad * math.sin(i * 15 * D2)) for i in range(7)] + [(-w / 2 + rad - rad * math.sin(i * 15 * D2), z1 - rad + rad * math.cos(i * 15 * D2)) for i in range(7)]; n = len(P)
    m.add(k, [(x + u, y - d / 2, z) for u, z in P] + [(x + u, y + d / 2, z) for u, z in P], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
def landmarks(m, r):
    """西北：青绿竖塔、圆肩的奶白塔、露一半的红橙大圆顶；北边一排白色长楼和起降坪"""
    x, y = -.845, .270; take(R_(x, y, .11, .11, .01)()); m.box('walk', x, y, ZD, .115, .105, .005); m.box('teal', x, y, ZD, .080, .062, .235); m.box('teal', x + .014, y, ZD, .050, .078, .280); m.box('mint', x - .016, y, ZD, .026, .050, .320)
    for i in range(9): m.box('mint', x + .014, y - .0385, .110 + i * .026, .044, .006, .010)
    slots(m, 'glass', R_(x, y, .080, .062, .004)(), .110, .190, .014, .007, -.9); m.box('mint', x + .014, y, .368, .060, .088, .007); m.box('cream', x + .010, y, .375, .044, .010, .030)
    x, y = -.850, -.235; take(R_(x, y, .15, .12, .01)()); m.box('walk', x, y, ZD, .145, .115, .005); shoulder(m, 'cream', x, y + .004, .118, .070, ZD, .285, .042); shoulder(m, 'white', x, y - .010, .070, .070, ZD, .325, .032); shoulder(m, 'cream2', x, y - .016, .030, .070, ZD, .352, .014)
    for s in (-1, 1): m.box('glass', x + s * .047, y - .0312, .110, .009, .002, .135); m.box('glass', x + s * .0245, y - .0455, .110, .009, .002, .180)
    X, Y, R = -.560, .490, .170; take(poly(24, R + .02, 0, X, Y)); hoop(m, 'cream', X, Y, ZD, R + .014, .020, .020, 56); f = lambda u, t: (X + R * math.cos(t * 3 * D2) * math.cos(u * 3.75 * D2), Y + R * math.cos(t * 3 * D2) * math.sin(u * 3.75 * D2), ZD - .015 + R * math.sin(t * 3 * D2)); [m.add('dome2' if u % 6 == 0 else 'dome', [f(u, t), f(u + 1, t), f(u + 1, t + 1), f(u, t + 1)], [(0, 1, 2, 3)]) for t in range(30) for u in range(96)]; lathe(m, 'cream', X, Y, [(.020, ZD - .02 + R), (.020, ZD - .008 + R), (.010, ZD - .003 + R)], 20)
    sh = A_(.185, .262, 205, 318, .036, X, Y); t = bldg(m, sh, ZD, 2, .048, 'cream', 'cream', 'white', 'slot'); [m.box('glass2' if i % 2 else 'grey', X + .223 * math.cos(q * D2), Y + .223 * math.sin(q * D2), t, .030, .016, .007, (q + 90) * D2) for i, q in enumerate((216, 230, 244, 258, 272, 286, 300))]
    for i, (dx, dy) in enumerate(((.205, .02), (.225, -.02), (.200, .06), (-.215, -.02), (-.205, .03))): lathe(m, 'tree', X + dx, Y + dy, [(.013, ZD), (.014, ZD + .018), (.009, ZD + .050), (0, ZD + .082)], 8)
    for x, w, k, h in ((-.255, .26, 'red', .050), (.030, .27, 'cream', .076), (.330, .26, 'cream', .050)):
        sh = R_(x, .745, w, .072, .035); f = 1 if h < .06 else 2; t = bldg(m, sh, ZD, f, h / f, 'white', k, 'white', 'band'); [m.box(q, x + s * w, .745, t, .034, .020, .009) for s, q in ((-.30, 'grey'), (-.12, 'glass2'), (.06, 'glass2'), (.26, 'grey'))]
    for x, y, q in ((.560, .700, .064), (.725, .590, .048), (-.355, -.755, .040), (.330, -.765, .034), (-.800, -.605, .034)): take(poly(20, q + .012, 0, x, y)); lathe(m, 'road', x, y, [(q, ZD), (q, ZD + .007)], 32); hoop(m, 'yel', x, y, ZD + .006, q * .80, q * .16, .002, 32); lathe(m, 'walk', x, y, [(q * .30, ZD), (q * .30, ZD + .0085)], 16)
    for x, y, q in ((.330, .215, .052), (-.262, .235, .042)): take(poly(20, q + .012, 0, x, y)); lathe(m, 'white', x, y, [(q + .008, ZD), (q + .008, ZD + .012), (q, ZD + .015)], 32); lathe(m, 'glass', x, y, [(q * math.cos(t * 15 * D2), ZD + .012 + q * .72 * math.sin(t * 15 * D2)) for t in range(6)] + [(0, ZD + .012 + q * .72)], 28)
def shed(m, k, x, y, z, w, d, h0, h1, a, t=.006):
    """单坡薄顶：南边高 h1，北边低 h0，坡面朝太阳"""
    ca, sa = math.cos(a), math.sin(a); f = 1 if ca > 0 else -1; T = lambda u, v, q: (x + ca * u - sa * v, y + sa * u + ca * v, z + q); W, D = w / 2, d / 2; g = lambda v: h0 + (h1 - h0) * (.5 - f * v / d)
    m.add(k, [T(u, v, g(v) + e) for e in (0, t) for u, v in ((-W, -D), (W, -D), (W, D), (-W, D))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def pavilion(m, r, x, y, a, w, d):
    k = r.choices(('white', 'cream', 'cream2', 'yel', 'grey', 'teal', 'red'), (5, 4.5, 2.2, 2.0, 1.6, .7, .5))[0]; body = r.choice(('cream', 'cream', 'white', 'cream2')); h = r.choice((.028, .032, .036, .042, .058, .070)); s = r.random(); ca, sa = math.cos(a), math.sin(a); f = 2 if h > .05 else 1
    if s < .09: q = min(w, d) * .5; take(poly(8, q * 1.1, 0, x, y)); lathe(m, 'glass', x, y, [(q * .80, ZD), (q * .80, ZD + h * .6)], 16); lathe(m, body, x, y, [(q * .90, ZD + h * .5), (q * .90, ZD + h)], 18); lathe(m, k, x, y, [(q * 1.10, ZD + h), (q * 1.14, ZD + h + .003), (q * 1.10, ZD + h + .006), (q * .4, ZD + h + .009)], 22)
    elif s < .55:                                                                                 # 平板或斜板薄顶，挑出去一圈
        P = R_(x, y, w * .90, d * .84, .006, a); take(P(.006)); m.prism('walk', P(.010), ZD - .001, ZD + .003); m.prism(body, P(), ZD, ZD + h); slots(m, 'glass', P(), ZD + h * .22, h * .50, .014, .0085)
        if f == 2: m.prism(k, P(.004), ZD + h * .46, ZD + h * .54)
        if s < .34: shed(m, k, x, y, ZD + h - .001, w * 1.04, d * 1.08, 0, d * r.uniform(.22, .42), a); m.box(body, x, y, ZD + h - .002, w * .84, d * .5, d * .12, a)
        else: m.prism(k, P(.005), ZD + h, ZD + h + .005); m.box(r.choice(('grey', 'glass2', body)), x + ca * w * r.uniform(-.2, .2), y + sa * w * .1, ZD + h + .005, w * .34, d * .36, r.uniform(.006, .014), a)
    else:
        t = bldg(m, R_(x, y, w, d, min(w, d) * .45 if s < .64 else .008, a), ZD, f, h / f, body, k, r.choice(('white', 'cream', 'cream2', 'grey', 'cream2')), r.choice(('band', 'slot', 'slot')), 'glass', .006, .014)
        for i in range(r.choice((0, 1, 1, 2))): m.box(r.choice(('grey', 'cream2', 'glass2')), x + ca * w * (r.uniform(-.28, -.05) if i else r.uniform(.05, .28)), y + sa * w * (-.15 if i else .15), t, w * r.uniform(.16, .28), d * .32, r.uniform(.006, .012), a)
ROWS = ((.541, .044), (.590, .042), (.662, .046), (.712, .044), (.784, .046), (.833, .044), (.905, .044), (.952, .042), (1.022, .044), (1.068, .042), (1.138, .044), (1.184, .042), (1.254, .044), (1.300, .042))
def fill(m, r):
    """空地按绕水池的同心圈排小铺子：两排背靠背，隔一条巷；朝向都对着水池"""
    I = inset(OUT, .024); [take(P) for P in (poly(28, .285, 0, .02, .345), poly(20, .112, 0, .315, .40), poly(20, .128, 0, -.285, .42), poly(20, .125, 0, -.02, .43))]
    for i in range(1, len(ROWS) - 1, 2):                                                           # 巷子
        R = (ROWS[i][0] + ROWS[i + 1][0]) / 2; c = round(2 * math.pi * R / .022)
        for j in range(c):
            a, b = 360 * j / c, 360 * (j + 1) / c; Q = [pc(a, R - .012), pc(a, R + .012), pc(b, R + .012), pc(b, R - .012)]
            if all(inside(q, I) for q in Q) and free(Q): m.add('lane', [(x, y, ZD + .001) for x, y in Q], [(0, 1, 2, 3)])
    for R, dep in ROWS:
        a = 0
        while a < 360:
            long = r.random() < .10; w = r.choice((.13, .17)) if long else r.choice((.036, .044, .052, .062, .078))
            for w in (w, .060, .044, .032):                                                       # 放不下就换小一号的
                da = (w + .010) / R / D2; am = a + da / 2; x, y = pc(am, R); t = am * D2 + math.pi / 2; ca, sa = math.cos(t), math.sin(t); Q = [pc(am + f * w / R / D2, R + e * dep / 2) for f, e in ((-.5, -1), (0, -1), (.5, -1), (.5, 1), (0, 1), (-.5, 1))]; ok = not (abs(abs(x) - .492) < abs(ca) * w * .5 + .004) and all(inside(p, I) for p in Q) and free(Q)
                if ok: break
            if not ok: a += .7; continue
            a += da
            if w > .1: h = r.choice((.036, .042, .068)); u = bldg(m, A_(R - dep / 2, R + dep / 2, am - w / R / D2 / 2, am + w / R / D2 / 2, .016), ZD, 2 if h > .05 else 1, h / (2 if h > .05 else 1), 'cream', r.choice(('white', 'cream', 'yel')), r.choice(('white', 'cream2', 'cream')), r.choice(('band', 'slot')), 'glass', .006, .015); kit(m, r, x, y, u, t, 4, w * .7)
            elif r.random() < .13: take(Q); m.box('grass', x, y, ZD, w, dep, .004, t); [bush(m, r, x + ca * s * w, y + sa * s * w, ZD + .003, r.uniform(.010, .015), r.choice(('tree', 'tree2'))) for s in (-.30, .04, .34)]
            else: pavilion(m, r, x, y, t, w, dep)
def ball(m, x, y, z, R, k):
    """一只气球：球、收口，紧贴着底下一个小平台，平台下三条短腿"""
    n = 36; P = [(math.sin(t * 9 * D2), -math.cos(t * 9 * D2) * (1.10 if t < 10 else 1)) for t in range(1, 20)]; lathe(m, k, x, y, [(q * R, z + h * R) for q, h in P] + [(0, z + R)], n)
    b = z - R * 1.09; lathe(m, 'dark', x, y, [(R * .20, b - .010), (R * .26, b + .004)], 12); lathe(m, 'white', x, y, [(R * .30, b - .024), (R * .62, b - .018), (R * .62, b - .011), (R * .30, b - .006)], 18); m.box('grey', x, y, b - .036, R * .45, R * .45, .014)
BALLS = ((-.47, .66, .800, .060, 'red'), (.245, .76, .940, .052, 'yel'), (-.82, .52, .600, .044, 'yel'), (.44, .60, 1.020, .060, 'teal'), (-.055, -.120, .250, .036, 'yel'), (.86, .56, .860, .048, 'red'), (-.90, .12, .780, .036, 'teal'), (.315, -.130, .280, .034, 'teal'))
def build(m):
    TAKEN.clear(); r = random.Random(68); deck(m, r); plaza(m, r); towers(m, r); mast(m, r); east(m, r); west(m, r); southwest(m, r); signs(m, r); landmarks(m, r); fill(m, r); rim(m, r)
    for b in BALLS: ball(m, *b)
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没列的材质', set(m.d) - set(MAT), '没用到的', set(MAT) - set(m.d)); print('最高', max(z for v, f in m.d.values() for x, y, z in v), '宽', max(x for v, f in m.d.values() for x, y, z in v), min(x for v, f in m.d.values() for x, y, z in v))

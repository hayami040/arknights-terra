"""卡拉顿：维多利亚的工业城。照《大地巡旅》1_032 的街景搭：窄石板街，两边三四层砖楼一排排紧挨着，底层深色木店面带斜篷，二楼小阳台，街尽头挤着几栋平顶高楼。
东边一片锯齿顶厂房和三根高烟囱，西边和西南边放低成码头，东南角挂着一小块旧地块。全城俯瞰没有官方图，平台和分区照 城的清单.md。"""
from citykit import *
MAT = {'brick': ('#6c4838', .8, 0), 'brickl': ('#8c5a42', .8, 0), 'brickd': ('#523729', .85, 0), 'buff': ('#887860', .8, 0), 'buffd': ('#6e6252', .85, 0), 'old': ('#40322b', .9, 0),
       'trim': ('#7c705b', .75, 0), 'cope': ('#988a70', .65, 0), 'wood': ('#2e3430', .7, 0), 'pane': ('#1a2024', .4, 0), 'awn': ('#b3aa90', .8, 0), 'awn2': ('#7f6e54', .8, 0), 'iron': ('#24282b', .6, 0),
       'roof': ('#3c3d41', .7, 0), 'roof2': ('#4b4c50', .7, 0), 'roof3': ('#323337', .75, 0), 'roof4': ('#54463f', .8, 0), 'lead': ('#60666a', .6, 0), 'flat': ('#3d3b3a', .9, 0), 'stack': ('#70402f', .8, 0), 'soot': ('#1d1a19', .95, 0),
       'slab1': ('#6f6a5e', .6, 0), 'slab2': ('#625d53', .65, 0), 'slab3': ('#4f4c46', .7, 0), 'deck': ('#4a4843', .85, 0), 'waste': ('#3f4031', .95, 0),
       'hull': ('#777670', .8, 0), 'rib': ('#908e84', .75, 0), 'rail': ('#8c8a80', .7, 0), 'deep': ('#2b2e31', .7, 0), 'track': ('#3a3e41', .6, 0), 'black': ('#121416', .9, 0),
       'quay': ('#666a69', .8, 0), 'quayd': ('#474a4a', .85, 0), 'shed': ('#5a4438', .85, 0), 'crane': ('#8a7a52', .7, 0), 'crate': ('#7a5a3c', .85, 0), 'crate2': ('#4d5a5c', .85, 0),
       'glow': ('#ffb648', .7, 2.2), 'lamp': ('#ffc06a', .7, 2.4), 'dim': ('#c98a3c', .7, .8)}
A = math.radians(17); CA, SA = math.cos(A), math.sin(A)                                          # 街的走向：南北街略偏，正好从镜头这边看得进去
G = lambda u, v: (u * CA - v * SA, u * SA + v * CA)                                               # 街网坐标 → 城坐标：u 沿横街往东，v 沿直街往北
DK, QZ = .125, .060                                                                              # 平台面、码头面
CITY = [(-.66, -.46), (-.47, -.65), (.34, -.66), (.38, -.35), (.86, -.33), (.90, .22), (.62, .58), (-.50, .62), (-.72, .42)]
OLD = [(.40, -.72), (.60, -.72), (.625, -.685), (.70, -.70), (.75, -.675), (.87, -.59), (.87, -.41), (.43, -.42)]
DOCK = [(-.98, .34), (-.95, -.44), (-.69, -.75), (-.45, -.76), (-.45, -.652), (-.47, -.65), (-.66, -.46), (-.715, .34)]
STK = [(.47, .385, .95, .060), (.655, .345, .82, .055), (.815, .12, .72, .050)]                   # 大烟囱：u, v, 顶高, 底半径
STACKS = [(*G(u, v), h) for u, v, h, _ in STK] + [(*G(.42, .20), .47)]                            # 冒汽的烟囱顶

def pr(m, k, P, z0, z1, taper=1.0): m.prism(k, [G(*p) for p in P], z0, z1, taper)
def bx(m, k, u, v, z, w, d, h, a=0, taper=1.0): m.box(k, *G(u, v), z, w, d, h, A + a, taper)
def bm(m, k, p, q, w, h): m.beam(k, (*G(*p[:2]), p[2]), (*G(*q[:2]), q[2]), w, h)
def edges(P): return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def inset(P, t):
    n = len(P); L = []; o = []
    for (x, y), (X, Y) in edges(P): l = math.hypot(X - x, Y - y); L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k if abs(k) > 1e-6 else 0; o.append((x + a * s, y + b * s) if abs(k) > 1e-6 else (u, v))
    return o
def band(m, k, P, t, z0, z1):
    I = inset(P, t); n = len(P)
    for i in range(n): j = (i + 1) % n; pr(m, k, [P[i], P[j], I[j], I[i]], z0, z1)

class F:
    """一面墙前的小坐标：x 沿墙从左到右（面对着墙看），y 往里是正，往外是负"""
    def __init__(s, u, v, a): s.u, s.v, s.a, s.c, s.s = u, v, a, math.cos(a), math.sin(a)
    def p(s, x, y): return G(s.u + s.c * x - s.s * y, s.v + s.s * x + s.c * y)
    def box(s, m, k, x0, x1, y0, y1, z0, z1): m.prism(k, [s.p(x0, y0), s.p(x1, y0), s.p(x1, y1), s.p(x0, y1)], z0, z1)
    def quad(s, m, k, x, z, w, h, y=-.0015): a, b = s.p(x - w / 2, y), s.p(x + w / 2, y); m.add(k, [(*a, z), (*b, z), (*b, z + h), (*a, z + h)], [(0, 1, 2, 3)])
    def poly(s, m, k, V, Fs): m.add(k, [(*s.p(x, y), z) for x, y, z in V], Fs)
S_, E_, N_, W_ = 0, math.pi / 2, math.pi, -math.pi / 2                                            # 墙朝哪边

def wins(m, r, f, w, z0, z1, lit, sur=False, fl=.056, sp=.027, ww=.0135):
    """一面墙的窗：一层层、一列列；lit 是亮着的比例，同一层挨着的容易一起亮"""
    n = max(1, int((w - .008) / sp)); k = max(1, round((z1 - z0) / fl)); H = (z1 - z0) / k; on = 0
    for i in range(k):
        for j in range(n):
            x = (j + .5) * w / n; on = r.random() < (lit * 2.2 if on else lit * .72)
            if sur: f.quad(m, 'trim', x, z0 + i * H + H * .16, ww + .008, H * .66, -.001)
            f.quad(m, 'glow' if on else 'pane', x, z0 + i * H + H * .22, ww, H * .54, -.002)

def shop(m, r, f, w, z, lit, awn=.7):
    """底层木店面：往外凸一点，大橱窗，一溜斜篷"""
    f.box(m, 'wood', .002, w - .002, -.007, .01, z, z + .054); f.box(m, 'trim', 0, w, -.010, .004, z + .054, z + .060); n = max(1, round(w / .034)); on = r.random() < lit
    for i in range(n): f.quad(m, 'glow' if on and r.random() < .85 else 'pane', (i + .5) * w / n, z + .008, w / n * .66, .026, -.008)
    if r.random() < awn: k = r.choice(('awn', 'awn', 'awn', 'awn2')); a, b = .004, w - .004; f.poly(m, k, [(a, -.007, z + .054), (b, -.007, z + .054), (b, -.027, z + .040), (a, -.027, z + .040), (a, -.027, z + .035), (b, -.027, z + .035)], [(3, 2, 1, 0), (4, 5, 2, 3), (0, 1, 2, 3)])

def chimney(m, r, f, x, y, z, h, k='brick'):
    """山墙上的矮方烟囱，两三户才有一个"""
    f.box(m, k, x - .010, x + .010, y - .019, y + .019, z, z + h); f.box(m, 'soot', x - .012, x + .012, y - .021, y + .021, z + h, z + h + .008); f.box(m, 'brickd', x - .005, x + .005, y - .014, y + .014, z + h + .008, z + h + .015)

def top(m, r, f, w, d, z, kind, k, stack=True):
    """屋顶：平顶带女儿墙、缓坡双坡（脊沿着街）、曼萨尔"""
    rk = r.choice(('roof', 'roof', 'roof2', 'roof3', 'roof4', 'roof4', 'lead')); f.box(m, 'trim', -.001, w + .001, -.008, d + .003, z - .010, z)
    if kind == 'flat':                                                                            # 平顶：临街一道女儿墙，两边山墙高出一线，顶面往后院微微斜下去
        q = r.uniform(.010, .024); f.poly(m, r.choice(('flat', 'flat', 'roof2', 'roof4', 'lead')), [(0, 0, z + .010), (w, 0, z + .010), (w, d + .002, z + .002), (0, d + .002, z + .002)], [(0, 1, 2, 3)]); f.box(m, k, 0, w, -.004, .005, z, z + .010 + q); f.box(m, 'cope', -.001, w + .001, -.006, .006, z + .010 + q, z + .013 + q)
        f.box(m, k, 0, .006, .004, d, z, z + .016); f.box(m, k, w - .006, w, .004, d, z, z + .016)
        for _ in range(r.choice((0, 1, 1, 2))):
            x, y, b = r.uniform(.28, .72) * w, r.uniform(.35, .8) * d, r.uniform(.009, .014)
            if r.random() < .6: f.box(m, k, x - b, x + b, y - .012, y + .012, z, z + .030); f.box(m, 'roof2', x - b - .002, x + b + .002, y - .014, y + .014, z + .030, z + .034)
            else: f.box(m, 'cope', x - b, x + b, y - .010, y + .010, z, z + .013); f.box(m, 'pane', x - b + .003, x + b - .003, y - .007, y + .007, z + .013, z + .014)
        if stack: chimney(m, r, f, .011, d * r.uniform(.45, .7), z, .042, k)
    elif kind == 'gable':
        h = r.uniform(.036, .050); o = .007; f.poly(m, rk, [(0, -o, z), (w, -o, z), (w, d + o, z), (0, d + o, z), (0, d / 2, z + h), (w, d / 2, z + h)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)]); f.box(m, 'trim', 0, w, d / 2 - .004, d / 2 + .004, z + h - .003, z + h + .003)
        if stack: chimney(m, r, f, .010, d * .5, z, h + .030, k)
    else:
        h, i = .046, .020; f.poly(m, rk, [(0, -.004, z), (w, -.004, z), (w, d, z), (0, d, z), (.003, i, z + h), (w - .003, i, z + h), (w - .003, d - i, z + h), (.003, d - i, z + h)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); f.box(m, 'roof2', 0, w, i - .003, i + .004, z + h - .002, z + h + .003); n = max(1, round(w / .032))
        for j in range(n): x = (j + .5) * w / n; f.box(m, 'trim', x - .009, x + .009, .000, .016, z + .006, z + .032); f.quad(m, 'glow' if r.random() < .22 else 'pane', x, z + .010, .012, .018, -.001)
        if stack: chimney(m, r, f, .010, d * .5, z, h + .026, k)

BR = ('brick', 'brick', 'brickl', 'brickl', 'brickl', 'brickl', 'buff', 'buff', 'buff', 'brickd')                                  # 背光面会再暗一档，所以受光那档砖色用得多
def house(m, r, f, w, d, z, h, lit=.20, sides='', shp=.9, k=None, kind=None, awn=.7, stack=True):
    k = k or r.choice(BR); f.box(m, k, 0, w, 0, d, z, z + h); sur = r.random() < .4; g = r.random() < shp
    if g: shop(m, r, f, w, z, min(.9, lit * 2.6), awn)
    wins(m, r, f, w, z + (.063 if g else .010), z + h - .012, lit, sur)
    if g and r.random() < .30: a = w * .14; f.box(m, 'iron', a, w - a, -.024, 0, z + .064, z + .069); f.box(m, 'iron', a, w - a, -.024, -.020, z + .069, z + .084); f.box(m, 'rail', a, w - a, -.025, -.019, z + .084, z + .087)
    for c in sides: q = F(f.u + f.c * w, f.v + f.s * w, f.a + E_) if c == 'r' else F(f.u - f.s * d, f.v + f.c * d, f.a + W_); wins(m, r, q, d, z + .012 + (.05 if g else 0), z + h - .012, lit, sur); g and shop(m, r, q, d, z, lit * 2, .4)
    top(m, r, f, w, d, z + h, kind or r.choice(('flat', 'flat', 'gable', 'gable', 'gable', 'mans')), k, stack)

def row(m, r, f, L, d, z, h0, h1, ends='', **kw):
    """一排共用山墙的楼，从 f 的左端排到 L"""
    n = max(1, round(L / .066)); q = [r.uniform(.8, 1.25) for _ in range(n)]; q = [x * L / sum(q) for x in q]; x = 0; h = r.uniform(h0, h1)
    for i, w in enumerate(q):
        h = min(h1, max(h0, h + r.choice((-.030, -.015, 0, .015, .030)))); sd = ('l' if 'l' in ends and i == 0 else '') + ('r' if 'r' in ends and i == n - 1 else ''); house(m, r, F(f.u + f.c * x, f.v + f.s * x, f.a), w - .0015, d, z, h, sides=sd, stack=i % 2 == (n > 2) and r.random() < .8, **kw); x += w

def block(m, r, u0, u1, v0, v1, h0, h1, **kw):
    """一个街坊：南头一排朝南，后面两排背靠背朝东西两条街，中间窄后院"""
    D = .092; row(m, r, F(u0, v0, S_), u1 - u0, D, DK, h0, h1, 'lr', **kw)
    if u1 - u0 > .17: row(m, r, F(u1, v0 + D + .002, E_), v1 - v0 - D - .002, D, DK, h0, h1, **kw); row(m, r, F(u0, v1, W_), v1 - v0 - D - .002, D, DK, h0, h1, **kw)
    else: row(m, r, F(u0, v1, W_), v1 - v0 - D - .002, u1 - u0, DK, h0, h1, **kw)

def tower(m, r, u, v, w, d, h, k, cap=0):
    """街尽头的高方楼：平顶，竖窗一条条到顶，上头退一层"""
    f = F(u - w / 2, v - d / 2, S_); z = DK; f.box(m, k, 0, w, 0, d, z, z + h); g = F(f.u + w, f.v, E_)
    for q, L in ((f, w), (g, d)):
        n = max(2, round(L / .034))
        for i in range(n):
            x = (i + .5) * L / n; q.quad(m, 'pane', x, z + .03, L / n * .46, h - .06, -.001); on = 0
            for j in range(int((h - .06) / .042)):
                on = r.random() < (.40 if on else .11)
                if on: q.quad(m, 'glow', x, z + .036 + j * .042, L / n * .40, .024, -.002)
                q.box(m, k, x - L / n * .25, x + L / n * .25, -.003, 0, z + .062 + j * .042, z + .070 + j * .042)
        for i in range(n + 1): x = i * L / n; q.box(m, 'buff' if k == 'buffd' else k, max(-.004, x - .006), min(L + .004, x + .006), -.008, 0, z, z + h)
    t = z + h; f.box(m, 'trim', -.008, w + .008, -.010, d + .008, t - .016, t - .006)
    for a in ((-.002, w + .002, -.004, .008), (-.002, w + .002, d - .008, d + .002), (-.002, .008, .008, d - .008), (w - .008, w + .002, .008, d - .008)): f.box(m, k, *a, t, t + .015); f.box(m, 'cope', *a, t + .015, t + .018)
    f.box(m, 'flat', .006, w - .006, .006, d - .006, t, t + .004)
    if cap == 0: f.box(m, k, w * .30, w * .80, d * .46, d * .86, t, t + .034); f.box(m, 'roof2', w * .28, w * .82, d * .44, d * .88, t + .034, t + .038)
    elif cap == 1:                                                                                # 退一层的上半截，带竖窗
        e = .070; f.box(m, k, w * .16, w * .84, d * .22, d * .92, t, t + e); f.box(m, 'cope', w * .15, w * .85, d * .20, d * .93, t + e, t + e + .004); f.box(m, 'flat', w * .20, w * .80, d * .26, d * .88, t + e + .004, t + e + .006)
        for x in (.30, .50, .70): f.quad(m, 'glow' if r.random() < .3 else 'pane', w * x, t + .018, w * .11, e - .028, d * .22 - .002)
    elif cap == 2: f.box(m, k, w * .14, w * .40, d * .5, d * .84, t, t + .030); f.box(m, 'roof3', w * .54, w * .84, d * .30, d * .66, t, t + .018); f.box(m, 'brickd', w * .62, w * .76, d * .72, d * .88, t, t + .060)
    else: f.poly(m, 'roof', [(0, 0, t + .012), (w, 0, t + .012), (w, d, t + .012), (0, d, t + .012), (w * .3, d * .42, t + .052), (w * .7, d * .42, t + .052), (w * .7, d * .62, t + .052), (w * .3, d * .62, t + .052)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])

def shed(m, r, u, v0, v1, w, h, z=DK, pitch=.078, k='brick'):
    """锯齿顶长厂房：直立的一面是玻璃，朝南，亮一半；斜的一面朝北，吃逆光"""
    f = F(u - w / 2, v0, S_); L = v1 - v0; f.box(m, k, 0, w, 0, L, z, z + h); n = round(L / pitch); p = L / n; t = z + h
    for i in range(n):
        y = i * p; hh = .052; f.poly(m, 'roof2' if i % 3 else 'roof', [(-.004, y, t), (w + .004, y, t), (w + .004, y + p, t), (-.004, y + p, t), (-.004, y, t + hh), (w + .004, y, t + hh)], [(5, 2, 3, 4)]); f.poly(m, k, [(0, y, t), (w, y, t), (w, y + p, t), (0, y + p, t), (0, y, t + hh), (w, y, t + hh)], [(0, 1, 5, 4), (1, 2, 5), (0, 4, 3)])
        f.box(m, 'cope', -.005, w + .005, y - .005, y + .003, t + hh - .003, t + hh + .004); c = max(3, round(w / .024)); a = r.random() < .5
        for j in range(c): f.quad(m, 'dim' if a and r.random() < .7 else 'glow' if a and r.random() < .3 else 'pane', (j + .5) * w / c, t + .010, w / c * .72, hh - .020, y - .003)
    for q, l in ((f, w), (F(u + w / 2, v0, E_), L)):
        c = max(3, round(l / .036)); 
        for j in range(c): q.quad(m, 'glow' if r.random() < .4 else 'pane', (j + .5) * l / c, z + .030, .017, h - .052)
        for j in range(c + 1): x = j * l / c; q.box(m, 'brickd', max(0, x - .005), min(l, x + .005), -.006, 0, z, z + h)

def big_stack(m, u, v, h, R):
    x, y = G(u, v); n = 12; zz = [DK, DK + .07, DK + .07, h * .5, h * .5, h - .07, h - .07, h]; rad = lambda z: R * (1 - .42 * (z - DK) / (h - DK)); bx(m, 'brickd', u, v, DK, R * 2.5, R * 2.5, .075); bx(m, 'cope', u, v, DK + .075, R * 2.6, R * 2.6, .006)
    m.prism('stack', poly(n, rad(DK), 0, x, y), DK, h - .10, rad(h - .10) / rad(DK)); m.prism('brickd', poly(n, rad(h - .19) * 1.02, 0, x, y), h - .19, h - .10, rad(h - .10) / rad(h - .19)); m.prism('soot', poly(n, rad(h - .10) * 1.02, 0, x, y), h - .10, h, .95)
    for z, e in ((h * .42, 1.10), (h * .68, 1.12), (h - .105, 1.18), (h - .018, 1.26)): m.prism('soot' if z > h - .05 else 'trim' if z < h - .2 else 'brickd', poly(n, rad(z) * e, 0, x, y), z, z + .014)

def side(m, r, P, z0, z1, skip=()):
    """平台侧壁：上面一条浅色城体带竖肋，下面缩进去的黑铁动力层，露一排履带"""
    zm = z1 - .058; pr(m, 'hull', P, zm, z1); pr(m, 'black', inset(P, .035), z0, zm); band(m, 'rib', inset(P, -.004), .012, z1 - .010, z1 - .002)
    for i, (p, q) in enumerate(edges(P)):
        if i in skip: continue
        L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); f = F(*p, a); n = max(1, round(L / .085))
        for j in range(n + 1): x = min(max(j * L / n, .008), L - .008); f.box(m, 'rib', x - .007, x + .007, -.007, .002, zm, z1 - .010)
        n = max(1, int((L - .05) / .135)); c = (L - n * .135) / 2
        for j in range(n):
            a0 = c + j * .135 + .009; a1 = a0 + .117; e = .018; b0, b1 = -.05, zm - .008; V = [(a0, b0 + e), (a0 + e, b0), (a1 - e, b0), (a1, b0 + e), (a1, b1 - e), (a1 - e, b1), (a0 + e, b1), (a0, b1 - e)]
            f.poly(m, 'track', [(x, .006, z) for x, z in V] + [(x, .05, z) for x, z in V], [tuple(range(8))] + [((t + 1) % 8, t, t + 8, (t + 1) % 8 + 8) for t in range(8)])
            for t in range(3): f.quad(m, 'black', a0 + .024 + t * .0345, b0 + .030, .016, b1 - b0 - .050, .0045)
            f.box(m, 'deep', a0 - .012, a0 - .004, .010, .05, z0, zm)

def lift(m, P, i, t):
    """地块边上的升降梯井：两根竖框夹一条槽，轿厢亮着灯"""
    p, q = P[i], P[(i + 1) % len(P)]; a = math.atan2(q[1] - p[1], q[0] - p[0]); f = F(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, a)
    for x in (-.036, .028): f.box(m, 'rail', x, x + .010, -.030, 0, -.2, DK + .060)
    f.box(m, 'rail', -.036, .038, -.030, .0, DK + .050, DK + .060); f.box(m, 'black', -.026, .028, -.012, .0, -.2, DK); f.box(m, 'crane', -.024, .026, -.027, -.004, .030, .070); f.quad(m, 'glow', .001, .046, .014, .012, -.0285)

def ware(m, r, u, v, w, d, h, a, z=QZ):
    """码头仓库：双坡顶，山墙朝水"""
    f = F(u, v, a); f.box(m, r.choice(('shed', 'brickd', 'shed')), 0, w, 0, d, z, z + h); t = z + h; hh = w * .34; f.poly(m, 'shed', [(0, 0, t), (w, 0, t), (w / 2, 0, t + hh), (0, d, t), (w, d, t), (w / 2, d, t + hh)], [(0, 1, 2), (4, 3, 5)]); o = .007; f.poly(m, r.choice(('roof', 'roof2')), [(-o, -o, t - .003), (w / 2, -o, t + hh + .002), (w / 2, d + o, t + hh + .002), (-o, d + o, t - .003), (w + o, -o, t - .003), (w + o, d + o, t - .003)], [(1, 0, 3, 2), (4, 1, 2, 5)]); f.box(m, 'cope', w / 2 - .004, w / 2 + .004, -o, d + o, t + hh, t + hh + .005)
    f.box(m, 'roof2', w * .36, w * .64, d * .22, d * .78, t + hh * .6, t + hh + .014); f.box(m, 'cope', w * .33, w * .67, d * .20, d * .80, t + hh + .014, t + hh + .018)
    f.quad(m, 'pane', w / 2, z + .004, w * .36, h * .62, -.002); f.quad(m, 'glow' if r.random() < .6 else 'pane', w / 2, t + .004, .017, .017, -.002)
    for j in range(max(2, round(d / .05))): g = F(f.u + f.c * w, f.v + f.s * w, a + E_); g.quad(m, 'glow' if r.random() < .25 else 'pane', (j + .5) * d / max(2, round(d / .05)), z + h * .4, .018, h * .36)

def crane(m, u, v, a, z=QZ, s=1.0):
    """小吊臂：四脚架、机房、斜臂、拉杆"""
    f = F(u, v, a); P = lambda x, y, h: (*f.p(x * s, y * s), z + h * s)
    for x in (-.034, .034):
        for y in (-.034, .034): m.beam('crane', P(x, y, 0), P(x * .7, y * .7, .10), .012, .012)
    f.box(m, 'crane', -.034 * s, .034 * s, -.034 * s, .034 * s, z + .10 * s, z + .112 * s); f.box(m, 'buff', -.024 * s, .024 * s, -.012 * s, .034 * s, z + .112 * s, z + .155 * s); f.box(m, 'roof', -.027 * s, .027 * s, -.015 * s, .037 * s, z + .155 * s, z + .161 * s)
    m.beam('crane', P(0, -.01, .125), P(0, -.20, .285), .015, .014); m.beam('iron', P(0, .02, .16), P(0, .02, .25), .012, .001); m.box('crane', *f.p(0, .02 * s), z + .155 * s, .013, .013, .10 * s, A + a); m.beam('iron', P(0, .02, .25), P(0, -.20, .295), .006, .006); m.beam('iron', P(0, -.198, .13), P(0, -.199, .285), .006, .006); m.box('iron', *f.p(0, -.198 * s), z + .118 * s, .018, .018, .016, A + a)

def build(m):
    r = random.Random(32)
    # 平台：主城一块、东南旧地块一小块、西边放低的码头
    side(m, r, CITY, -.3, DK - .001, skip=(0, 7, 8)); side(m, r, OLD, -.3, DK - .012); pr(m, 'deck', inset(CITY, .004), DK - .003, DK); pr(m, 'waste', inset(OLD, .01), DK - .014, DK - .008)
    pr(m, 'quayd', DOCK, -.3, QZ - .012); pr(m, 'quay', inset(DOCK, -.006), QZ - .012, QZ); lift(m, CITY, 1, .42)
    for i in (0, 1, 2, 3):                                                                       # 码头边：护木、系缆桩
        p, q = DOCK[i], DOCK[i + 1]; L = math.hypot(q[0] - p[0], q[1] - p[1]); f = F(*p, math.atan2(q[1] - p[1], q[0] - p[0])); n = max(2, round(L / .075)); f.box(m, 'cope', 0, L, -.004, .012, QZ, QZ + .006)
        for j in range(n): x = (j + .5) * L / n; f.box(m, 'black', x - .008, x + .008, -.014, -.004, -.2, QZ - .006); f.box(m, 'iron', x - .007, x + .007, .020, .034, QZ, QZ + .014)
    for i, (p, q) in enumerate(edges(CITY)):                                                     # 平台边一圈护栏
        L = math.hypot(q[0] - p[0], q[1] - p[1]); f = F(*p, math.atan2(q[1] - p[1], q[0] - p[0])); f.box(m, 'rail', 0, L, .002, .016, DK, DK + .018)
    # 街面：三条直街、两条横街，石板深浅三色
    US, VS = (-.345, -.060, .225), (-.300, .035)
    for u in US:
        j = 0; v = -.615
        while v < .33: d = r.uniform(.034, .050); [bx(m, r.choice(('slab1', 'slab1', 'slab2', 'slab3')), u + s * .0175, v + d / 2, DK, .033, d - .003, .003) for s in (-1, 1)]; v += d
    for v in VS:
        u = -.60
        while u < .36: w = r.uniform(.034, .050); [bx(m, r.choice(('slab1', 'slab2', 'slab2', 'slab3')), u + w / 2, v + s * .015, DK, w - .003, .028, .0025) for s in (-1, 1)]; u += w
    u = -.45
    while u < .33: w = r.uniform(.036, .054); [bx(m, r.choice(('slab1', 'slab2', 'slab3')), u + w / 2, v, DK, w - .003, .019, .002) for v in (-.606, -.626)]; u += w
    for i in range(24): bx(m, 'iron', -.44 + i * .033, -.594, DK, .007, .007, .022)
    v = -.44
    while v < .40: d = r.uniform(.036, .054); bx(m, r.choice(('slab1', 'slab2', 'slab3')), -.622 - .02 * max(0, v), v + d / 2, DK, .026, d - .003, .002); v += d
    for v in (-.38, -.20, -.02, .16, .32): bx(m, 'iron', -.640 - .03 * max(0, v), v, DK, .005, .005, .058); bx(m, 'lamp', -.636 - .03 * max(0, v), v, DK + .056, .011, .011, .012)
    # 街坊
    BU = ((-.600, -.383), (-.307, -.098), (-.022, .187), (.263, .355)); BV = ((-.580, -.332, .185, .225), (-.268, .003, .215, .270), (.067, .315, .240, .310))
    for j, (v0, v1, h0, h1) in enumerate(BV):
        for i, (u0, u1) in enumerate(BU):
            if i == 0 and j == 0: v0 = -.49; u0 = -.565
            block(m, r, u0, u1, v0 + .012 * ((i * 2 + j) % 3 - 1), v1, h0, h1)
    for u in US:                                                                                  # 街灯
        for j in range(7): v = -.57 + j * .135; s = 1 if j % 2 else -1; bx(m, 'iron', u + s * .029, v, DK, .005, .005, .058); bx(m, 'lamp', u + s * .026, v, DK + .056, .011, .011, .012)
    # 街尽头的高楼
    for u, v, w, d, h, k, c in ((-.605, .43, .105, .12, .33, 'brick', 3), (-.480, .495, .125, .13, .45, 'buffd', 0), (-.345, .43, .10, .11, .39, 'brickl', 2), (-.235, .52, .115, .12, .50, 'buff', 1), (-.115, .43, .11, .11, .47, 'brick', 0), (.005, .515, .125, .13, .58, 'buffd', 2), (.115, .42, .095, .10, .42, 'buff', 3), (.215, .515, .12, .12, .46, 'brickl', 1), (.325, .43, .10, .11, .36, 'brick', 2), (.345, .545, .10, .08, .29, 'buffd', 3), (-.36, .57, .10, .07, .34, 'brick', 2)): tower(m, r, u, v, w, d, h, k, c)
    # 厂房
    shed(m, r, .475, -.285, .20, .135, .115); shed(m, r, .630, -.285, .20, .135, .135, k='brickd'); shed(m, r, .785, -.285, .04, .125, .110)
    for u, v, h, R in STK: big_stack(m, u, v, h, R)
    house(m, r, F(.52, .30, S_), .10, .11, DK, .22, .3, 'r', 0, 'brick', 'flat', stack=False); house(m, r, F(.70, .20, S_), .075, .10, DK, .17, .3, 'r', 0, 'brickd', 'gable', stack=False); x, y = G(.42, .235); m.prism('stack', poly(8, .022, 0, x, y), DK, .47, .8); m.prism('soot', poly(8, .021, 0, x, y), .44, .472)
    # 旧地块：房子稀，有空地
    Z = DK - .008
    for u, v, w, d, h, g in ((.455, -.520, .070, .075, .115, 'gable'), (.527, -.520, .060, .075, .090, 'flat'), (.690, -.525, .080, .080, .135, 'gable'), (.772, -.525, .060, .080, .105, 'flat'), (.445, -.685, .075, .070, .090, 'gable'), (.640, -.640, .060, .065, .080, 'gable')): house(m, r, F(u, v, S_), w, d, Z, h, .12, 'r', .3, r.choice(('old', 'old', 'brickd')), g, .3, r.random() < .5)
    for u, v, w, d in ((.565, -.655, .07, .06), (.775, -.615, .055, .05)): band(m, 'old', [(u - w / 2, v - d / 2), (u + w / 2, v - d / 2), (u + w / 2, v + d / 2), (u - w / 2, v + d / 2)], .010, Z, Z + .014)          # 拆剩的墙基
    for i in range(12): u, v = r.uniform(.44, .84), r.uniform(-.60, -.555); bx(m, r.choice(('old', 'deck', 'crate')), u, v, Z, r.uniform(.016, .030), r.uniform(.014, .022), r.uniform(.008, .016))
    bx(m, 'slab3', .63, -.578, Z, .40, .030, .002)
    bm(m, 'rail', (.55, -.44, DK - .016), (.55, -.33, DK - .010), .045, .018); bm(m, 'rail', (.79, -.43, DK - .016), (.79, -.32, DK - .010), .035, .018)
    # 码头：仓库、吊臂、货
    for v in (.20, .085, -.03, -.145, -.26): ware(m, r, -.885, v + .095, .095, .135, r.uniform(.075, .095), W_)
    crane(m, -.905, -.37, W_ + .25, s=1.05); crane(m, -.80, -.565, W_ + .75, s=1.15); crane(m, -.61, -.695, S_ - .3)
    for u, v in ((-.925, -.45), (-.93, -.06), (-.945, .27), (-.72, -.70)): bx(m, 'iron', u, v, QZ, .007, .007, .06); bx(m, 'lamp', u, v, QZ + .06, .012, .012, .012)
    for i in range(26): t = r.random(); u, v = (-.86 + .22 * t + r.uniform(-.02, .06), -.42 - .22 * t + r.uniform(-.02, .05)) if i < 16 else (-.60 + r.random() * .12, -.68 + r.uniform(-.03, .05)); inside((u, v), inset(DOCK, .03)) and bx(m, r.choice(('crate', 'crate2', 'crate', 'awn2')), u, v, QZ, .034, .024, r.choice((.018, .018, .036)))

"""蒙特卢佩：没有现成画面，布局是自己排的。七块直边地块拼成一座抬在履带上的平台，东北角空着；中间一块高一截，立一座像船上驾驶台的指挥塔；其余铺满缓坡红瓦房，西南一块是几座灰顶维修棚。"""
from citykit import *
MAT = {'tile': ('#8f3820', .55, 0), 'tile2': ('#7a3524', .6, 0), 'tile3': ('#6f5a45', .6, 0), 'tile4': ('#5d5a42', .6, 0), 'shed': ('#5d666c', .9, 0), 'shed2': ('#3c4248', .95, 0),
       'plaster': ('#a89c90', .8, 0), 'plas2': ('#8c8178', .8, 0), 'pane': ('#23272b', .5, 0), 'win': ('#3b3d40', .6, 0), 'street': ('#3f6f88', .3, 0), 'lane': ('#2b3034', .7, 0),
       'edge': ('#a29c94', .7, 0), 'rib': ('#77736e', .75, 0), 'hull': ('#55575a', .8, 0), 'low': ('#34363a', .8, 0), 'track': ('#232426', .9, 0), 'shoe': ('#45474a', .85, 0),
       'tower': ('#8f8b85', .75, 0), 'tower2': ('#66686a', .75, 0), 'glow': ('#ef973f', .7, 2.0)}
TOP, CORE, PITCH = .32, .38, .25                       # 平台面高、核心地块面高、瓦顶坡度（屋脊高 ÷ 半个进深，约 14 度：再陡朝镜头的一面全黑，再缓就被掠光洗成粉的）
SX = (.085, .165)                                      # 主街的西沿、东沿
# 七块地块：西、东、南、北
B = {'core': (-.30, .29, -.16, .34), 's': (-.30, .40, -.88, -.185), 'sw': (-.97, -.325, -.77, -.185), 'nw': (-.86, -.325, -.16, .66), 'n': (-.30, .24, .365, .86), 'e': (.315, .97, -.10, .40), 'se': (.465, .92, -.72, -.125)}


# ---- 房子 ----
def hip(m, k, x, y, z, w, d, ridge=None, over=.010, pitch=PITCH):
    """缓瓦顶，脊沿长边；ridge 是脊长占长边的比例，1 就是两坡"""
    t = d > w; a, b = (d, w) if t else (w, d); W, D = a / 2 + over, b / 2 + over; r = W * (ridge if ridge is not None else max(.12, 1 - b / a * .9)); h = D * pitch
    T = (lambda X, Y, Z: (x - Y, y + X, Z)) if t else (lambda X, Y, Z: (x + X, y + Y, Z))
    m.add(k, [T(-W, -D, z), T(W, -D, z), T(W, D, z), T(-W, D, z), T(-r, 0, z + h), T(r, 0, z + h)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)]); return h
e_h = lambda X, w, e: e * (1 - X / (w / 2 + .008)) + .002          # 坡面在离屋脊 X 处的高度
def panes(m, r, x, y, z, w, h, lit=0.):
    """朝南墙上的一两排暗窗，偶尔亮一扇"""
    n = max(1, round(w / .040)); f = 2 if h > .080 else 1
    for j in range(f):
        for i in range(n): g = r.random() < lit; m.box('glow' if g else 'win', x - w / 2 + (i + .5) * w / n, y - .002, z + h * (j + .5) / f - .011, .018, .008, .023)
def house(m, r, x, y, z, w, d, h, lit=.0, win=False, k=None):
    m.box('plaster' if r.random() < .7 else 'plas2', x, y, z, w, d, h); k = k or r.choices(('tile', 'tile2', 'tile3', 'tile4'), (70, 23, 4, 3))[0]
    e = hip(m, k, x, y, z + h, w, d, 1. if r.random() < .6 else None); win and panes(m, r, x, y - d / 2, z, w, h, lit)
    if r.random() < .10: m.box('plas2', x + r.choice((-1, 1)) * w * .28, y + d * .12, z + h, .020, .020, e + .022)
def split(r, a, b, lo, hi):
    """把一段长度切成几栋房的宽度"""
    n = max(1, round((b - a) / r.uniform(lo, hi))); q = [r.uniform(.78, 1.22) for _ in range(n)]; s = sum(q); o = []; c = a
    for v in q: o.append((c, c + v * (b - a) / s)); c = o[-1][1]
    return o
def rows(m, r, x0, x1, y0, y1, z, h=(.06, .11), lane=.026, lit=.02, front=True):
    """一片街区：东西向的排屋，两排背靠背，两排之间偶尔有一栋南北向的贯穿两排；每两排隔一条小巷"""
    n = max(1, round((y1 - y0 + lane) / (.185 + lane))); p = (y1 - y0 + lane) / n - lane
    for j in range(n):
        a = y0 + j * (p + lane); u, v = [], []
        for X0, X1 in split(r, x0, x1, .20, .30):
            if r.random() < .12 and X1 - X0 > .16: c = X0 + r.uniform(.075, .095); house(m, r, (X0 + c) / 2, a + p / 2, z, c - X0 - .006, p - .004, r.uniform(*h) + .008, win=True, lit=lit); X0 = c
            u.append((X0, X1)); v.append((X0, X1))
        for seg, c, w in ((u, a + p * .25, True), (v, a + p * .75, False)):
            for X0, X1 in seg:
                for s0, s1 in split(r, X0, X1, .09, .14):
                    if not w and s1 - s0 < .12 and r.random() < .12: continue          # 空出来的小院子
                    house(m, r, (s0 + s1) / 2, c + r.uniform(-.003, .003), z, s1 - s0 - .005, p / 2 - .004, r.uniform(*h), win=w, lit=lit)


# ---- 平台 ----
def face(m, s, b, u, z, w, t, h, k):
    """贴在地块某一面上的一块：s 是哪一面，u 是沿边的位置（从左到右 0~1），t 是凸出多少"""
    x0, x1, y0, y1 = b
    if s == 's': m.box(k, x0 + u * (x1 - x0), y0 - t / 2, z, w, t, h)
    elif s == 'w': m.box(k, x0 - t / 2, y1 - u * (y1 - y0), z, t, w, h)
    else: m.box(k, x1 + t / 2, y0 + u * (y1 - y0), z, t, w, h)
def tread(m, x, y, w, d):
    """一段履带：两头斜切的长块，上面一道护板"""
    p = [(-w / 2, -.3), (w / 2, -.3), (w / 2, .035), (w / 2 - .026, .078), (-w / 2 + .026, .078), (-w / 2, .035)]; n = 6
    m.add('track', [(x + a, y - d / 2, z) for a, z in p] + [(x + a, y + d / 2, z) for a, z in p], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    m.box('shoe', x, y - d / 2 - .004, .012, w - .05, .012, .020)
def slab(m, r, b, top, lit=()):
    """一块地块。从上往下：女儿墙和亮边、暗缝、带竖肋的中层、一道横檐、暗的下层、履带"""
    x0, x1, y0, y1 = b; x, y, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0; P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    m.box('edge', x, y, top - .038, w, d, .038); m.box('lane', x, y, top, w - .03, d - .03, .002)
    for X, Y, W, D in ((x, y0 + .009, w, .018), (x, y1 - .009, w, .018), (x0 + .009, y, .018, d), (x1 - .009, y, .018, d)): m.box('edge', X, Y, top, W, D, .014)
    m.box('low', x, y, top - .055, w - .05, d - .05, .02); m.box('hull', x, y, .165, w - .028, d - .028, top - .055 - .165); m.box('rib', x, y, .150, w - .006, d - .006, .017); m.box('low', x, y, .07, w - .07, d - .07, .085)
    c = (x0 + .014, x1 - .014, y0 + .014, y1 - .014); l = (x0 + .035, x1 - .035, y0 + .035, y1 - .035); H = top - .055 - .167
    for s, L in (('s', w), ('w', d), ('e', d)):
        n = max(3, round(L / .082))
        for i in range(n + 1): u = min(max(i / n, .02), .98); big = i % 3 == 0; face(m, s, c, u, .167, .034 if big else .020, .014 if big else .009, H, 'edge' if big else 'rib')
        for i in range(n):
            u = (i + .5) / n; q = r.random()
            if (s, i) in lit: face(m, s, c, u, .167 + H * .5, .024, .004, .022, 'glow')
            elif q < .45: face(m, s, c, u, .167 + H * .30, L / n * .5, .003, H * .42, 'low')
        for i in range(n // 2 + 1): face(m, s, l, min(max(i / (n // 2), .03), .97), .07, .040, .022, .080, 'hull')
    n = max(2, round(w / .205))
    for i in range(n):
        for Y in (y0 + .10, y1 - .10): tread(m, x0 + (i + .5) * w / n, Y, w / n * .72, .17)
    n = max(1, round((d - .42) / .22))
    for i in range(n):
        for X in (x0 + .09, x1 - .09): m.box('track', X, y0 + .21 + (i + .5) * (d - .42) / n, -.3, .15, (d - .42) / n * .72, .375)
def lift(m, s, b, u, top, z):
    """升降梯：一道暗槽从平台面通到地面，两根导轨，中间停着一个轿厢"""
    L = (b[1] - b[0]) if s == 's' else (b[3] - b[2]); face(m, s, b, u, -.3, .066, .008, top + .262, 'pane')
    for e in (-1, 1): face(m, s, b, u + e * .038 / L, -.3, .017, .017, top + .318, 'rib')
    face(m, s, b, u, top + .014, .094, .022, .016, 'edge'); face(m, s, b, u, z, .054, .024, .052, 'rib'); face(m, s, b, u, z + .018, .030, .027, .020, 'glow')


def bridge(m, x, y):
    """指挥塔：两段往里收的方塔身，顶上一间往两边挑出去的横长指挥室"""
    z = CORE; m.box('tower2', x, y, z, .28, .23, .075); m.box('edge', x, y, z + .075, .292, .242, .013); m.box('tower', x - .02, y - .125, z, .15, .05, .045); m.box('edge', x - .02, y - .125, z + .045, .16, .06, .010)
    for i in range(6): m.box('pane', x - .115 + i * .046, y - .1165, z + .028, .022, .006, .030)
    for w, d, a, b in ((.190, .165, .088, .262), (.136, .124, .262, .390)):
        m.box('tower', x, y, z + a, w, d, b - a); m.box('edge', x, y, z + b - .004, w + .016, d + .016, .013)
        for i in range(4): u = -w / 2 + (i + .5) * w / 4; m.box('tower2', x + u, y - d / 2 - .003, z + a + .010, w / 4 * .46, .010, b - a - .026); m.box('tower2', x - w / 2 - .003, y - d / 2 + (i + .5) * d / 4, z + a + .010, .010, d / 4 * .46, b - a - .026)
    m.box('glow', x - .068, y - .087, z + .118, .020, .012, .022)
    t = z + .400
    for e in (-1, 1): m.beam('tower2', (x + e * .062, y, t - .080), (x + e * .150, y, t - .004), .05, .02)
    m.box('tower2', x, y - .012, t, .370, .160, .016); m.box('pane', x, y - .012, t + .016, .350, .142, .040); m.box('tower', x, y - .012, t + .056, .370, .160, .018); m.box('tower2', x, y - .012, t + .074, .352, .142, .003)
    for u, v, w, d in ((0, -.088, .382, .014), (0, .064, .382, .014), (-.184, -.012, .014, .166), (.184, -.012, .014, .166)): m.box('edge', x + u, y + v, t + .068, w, d, .020)          # 屋顶一圈翻边，吃光
    for i in range(7): m.box('tower2', x - .174 + i * .058, y - .084, t + .014, .011, .008, .044)
    m.box('tower', x + .04, y + .005, t + .077, .11, .070, .030); m.box('edge', x + .04, y + .005, t + .107, .118, .078, .008)
    for a, h in ((-.10, .070), (-.065, .115), (.13, .055)): m.box('tower2', x + a, y + .02, t + .077, .014, .014, h)


def build(m):
    r = random.Random(1107); LIT = {'s': (('s', 3), ('s', 6), ('s', 7)), 'sw': (('s', 2), ('s', 6), ('w', 3)), 'se': (('s', 1), ('s', 2)), 'nw': (('w', 5),), 'e': (('s', 7),), 'n': (), 'core': ()}
    for n, b in B.items(): slab(m, r, b, CORE if n == 'core' else TOP, LIT[n])
    m.box('low', 0, 0, .05, 1.0, .8, .10)                                                # 缝底下不透光
    for y in (-.30, -.58): m.box('edge', .4325, y, TOP - .030, .09, .045, .034)           # 南块和东南块之间的两根短梁
    lift(m, 's', B['s'], .13, TOP, .10); lift(m, 's', B['se'], .66, TOP, .20); lift(m, 'e', B['e'], .5, TOP, .16)
    # 主街：从南沿直通核心地块，上一道坡，到塔脚下的小广场
    a, b = SX; c = (a + b) / 2; m.box('street', c, -.525, TOP + .002, b - a, .68, .003); m.beam('street', (c, -.215, TOP), (c, -.150, CORE), b - a, .006); m.box('street', .045, -.090, CORE + .002, .27, .085, .003); m.box('street', c, -.140, CORE + .002, b - a, .03, .003); m.box('rib', .045, -.040, CORE, .30, .018, .012)
    for y in (-.80, -.62, -.40, -.27): m.box('glow', a + .006, y, TOP + .030, .017, .017, .020); m.box('pane', a + .006, y, TOP, .008, .008, .03)
    for x in (-.115, .205): m.box('glow', x, -.120, CORE + .030, .017, .017, .020); m.box('pane', x, -.120, CORE, .008, .008, .03)
    Z = TOP; X0, X1, Y0, Y1 = B['s']; rows(m, r, X0 + .03, a - .008, Y0 + .035, Y1 - .025, Z, (.055, .09), lit=.05); rows(m, r, b + .008, X1 - .03, Y0 + .035, Y1 - .025, Z, (.055, .085), lit=.05)
    X0, X1, Y0, Y1 = B['se']; rows(m, r, X0 + .03, X1 - .03, Y0 + .035, -.345, Z, lit=.05); rows(m, r, X0 + .03, .665, -.32, Y1 - .025, Z); house(m, r, .785, -.232, Z, .19, .150, .125, win=True, k='tile')
    X0, X1, Y0, Y1 = B['e']; rows(m, r, X0 + .03, .715, Y0 + .035, Y1 - .025, Z, lit=.04); rows(m, r, .742, X1 - .03, Y0 + .035, .135, Z, lit=.04); house(m, r, .84, .245, Z, .185, .165, .130, win=True, k='tile2')
    X0, X1, Y0, Y1 = B['n']; rows(m, r, X0 + .03, X1 - .03, Y0 + .035, Y1 - .025, Z)
    X0, X1, Y0, Y1 = B['nw']; rows(m, r, X0 + .03, X1 - .03, Y0 + .035, .225, Z, lit=.05); rows(m, r, -.60, X1 - .03, .252, Y1 - .025, Z); rows(m, r, X0 + .03, -.625, .45, Y1 - .025, Z); house(m, r, -.728, .338, Z, .195, .165, .135, win=True, k='tile')
    for x, y, z in ((.735, -.205, .125), (.835, -.255, .125), (.80, .27, .13), (.885, .215, .13), (-.765, .36, .135), (-.69, .305, .135)): m.box('plas2', x, y, Z + z, .020, .020, .042)
    # 核心地块：塔，两边和后面几栋大一点的房
    bridge(m, .035, .10); Z = CORE
    for x, y, w, d, h in ((-.215, .16, .115, .16, .080), (-.215, .005, .115, .115, .065), (.240, .20, .065, .19, .075), (.240, .02, .065, .13, .060), (-.18, .288, .19, .070, .085), (.06, .288, .22, .070, .095)): house(m, r, x, y, Z, w, d, h, win=True, k='tile' if y > .1 else 'tile2')
    # 西南：三座长维修棚，山墙朝南开大门，门前一片空场
    X0, X1, Y0, Y1 = B['sw']; Z = TOP
    for i, (x, y, w, d, h) in enumerate(((-.862, -.42, .150, .38, .080), (-.694, -.42, .150, .38, .095), (-.526, -.50, .150, .22, .080))):
        m.box('plas2', x, y, Z, w, d, h); e_ = e = hip(m, 'shed', x, y, Z + h, w, d, 1., .008, .20); S = y - d / 2; n = round(d / .062); W = w / 2 + .008
        for q in range(n):
            for e in (-1, 1): Y = y - d / 2 + (q + .5) * d / n; a_, b_ = (.004, W - .012); p = [(x + e * X, Y + v, Z + h + e_h(X, w, e_)) for X, v in ((a_, -.020), (b_, -.020), (b_, .020), (a_, .020))]; m.add('shed2', p, [(0, 1, 2, 3) if e > 0 else (3, 2, 1, 0)])
        for u in (-.030, .030): m.box('pane', x + u, S - .002, Z, .044, .008, h * .74)
        m.box('edge', x, S - .006, Z + h * .78, .118, .016, .010)
    m.box('glow', -.664, -.612, Z + .012, .030, .008, .030)
    for x, y, w, d, k in ((-.88, -.685, .052, .026, 'shed'), (-.80, -.690, .052, .026, 'plas2'), (-.62, -.685, .060, .026, 'shed2'), (-.53, -.690, .052, .026, 'shed')): m.box(k, x, y, Z, w, d, .026)          # 等着修的车，只是几个小方块
    rows(m, r, -.600, X1 - .03, -.365, Y1 - .025, Z, lit=.04); rows(m, r, -.435, X1 - .03, Y0 + .035, -.390, Z, lit=.05)

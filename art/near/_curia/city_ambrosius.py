"""安布罗修修道院：照官方全景 Avg_39_i01.png 搭。一块搁浅多年的直边旧地块，中间一座石丘；丘上灰紫色的高塔群，满身竖条；
四周三段断开的高拱桥；脚下一大片铁皮棚屋，夹着十来块蓝篷布。没有自发光。"""
from citykit import *
# 本色不等于画出来的颜色：影子里的墙要填得浅，晒得到太阳的顶要填得深，经过成品的上色以后才落到清单给的那几个色上
MAT = {'wall': ('#c0bac7', .75, 0), 'pale': ('#e3dee7', .7, 0), 'mid': ('#9f98a7', .8, 0), 'wall2': ('#8e8798', .8, 0), 'deep': ('#6c6776', .85, 0), 'slot': ('#403c4a', .9, 0),          # 塔身朝南的面，都在影子里
       'cap': ('#94939d', .85, 0), 'top': ('#666671', .9, 0), 'slate': ('#34333e', .95, 0), 'slate2': ('#3c3b47', .95, 0), 'slated': ('#4a4753', .9, 0),          # 墙头、平顶、深色斜顶，晒得到太阳
       'white': ('#fbf8f2', .6, 0), 'arch': ('#b7b2bd', .8, 0), 'archd': ('#928c98', .85, 0), 'archl': ('#d5d0d9', .75, 0),
       'rock': ('#7c7875', .95, 0), 'rock2': ('#8a857f', .95, 0), 'bush': ('#75865d', .95, 0), 'bush2': ('#64744f', .95, 0), 'bush3': ('#87996b', .95, 0), 'bushl': ('#4c5a3c', .95, 0), 'bushl2': ('#5d6c47', .95, 0),
       'tin': ('#7e828b', .85, 0), 'tin2': ('#6d6a69', .9, 0), 'tin3': ('#90939b', .85, 0), 'tin4': ('#595b63', .9, 0), 'rib': ('#6a6d75', .85, 0), 'shack': ('#8a837c', .9, 0), 'shack2': ('#9a9187', .9, 0), 'dark': ('#5a5862', .9, 0), 'blue': ('#205488', .8, 0), 'blue2': ('#1c4b7a', .8, 0), 'rust': ('#643a30', .85, 0),
       'dust': ('#6a6663', .95, 0), 'lane': ('#837d77', .95, 0), 'edge': ('#5a5d64', .85, 0), 'rim': ('#6c6965', .85, 0), 'tread': ('#44454c', .9, 0)}
Z0 = .06                                                                                    # 旧地块的顶面
PLAT = [(-1.03, -.26), (-.76, -.80), (.36, -.96), (.82, -.80), (1.07, -.38), (1.02, .36), (.44, .80), (-.64, .78)]          # 旧地块：八条边，前面一条最长
MC, MR = (.02, .06), (.52, .47)                                                             # 石丘的中心和半径

class F:
    """一个局部坐标系：u 沿着墙走，v 朝里（正的往后），原点 (x,y)，转 a 弧度"""
    def __init__(s, m, x, y, a=0): s.m, s.x, s.y, s.a, s.c, s.s = m, x, y, a, math.cos(a), math.sin(a)
    def p(s, u, v): return (s.x + s.c * u - s.s * v, s.y + s.s * u + s.c * v)
    def box(s, k, u0, u1, v0, v1, z0, z1, taper=1.0): s.m.prism(k, [s.p(u0, v0), s.p(u1, v0), s.p(u1, v1), s.p(u0, v1)], z0, z1, taper)
    def hexa(s, k, lo, hi):
        """八个角随便给：lo、hi 各四个 (u,v,z)，逆时针"""
        s.m.add(k, [(*s.p(u, v), z) for u, v, z in lo + hi], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)])
    def lintel(s, k, u0, u1, v0, v1, zs, z1, pointed=0, n=10):
        """拱洞上面那一块：zs 起拱，z1 顶，洞宽 u0..u1；pointed 是尖拱多抬高的份"""
        c, r = (u0 + u1) / 2, (u1 - u0) / 2; H = lambda t: zs + r * (1 + pointed) * (math.sqrt(max(0, 1 - t * t)) if not pointed else (1 - abs(t) ** 1.7) ** .75)
        T = [-math.cos(i * math.pi / n) for i in range(n + 1)]
        for a, b in zip(T, T[1:]): A, B, ha, hb = c + a * r, c + b * r, H(a), H(b); s.hexa(k, [(A, v0, ha), (B, v0, hb), (B, v1, hb), (A, v1, ha)], [(A, v0, z1), (B, v0, z1), (B, v1, z1), (A, v1, z1)])
    def ring(s, k, u0, u1, v0, v1, zs, t, z0=None, pointed=0, n=10):
        """拱洞的一道边框，t 是框宽；给了 z0 就把两条腿也做出来"""
        c, r = (u0 + u1) / 2, (u1 - u0) / 2; T = [-math.cos(i * math.pi / n) for i in range(n + 1)]; H = lambda t_, R: zs + R * (1 + pointed) * (math.sqrt(max(0, 1 - t_ * t_)) if not pointed else (1 - abs(t_) ** 1.7) ** .75)
        for a, b in zip(T, T[1:]):
            q = [(c + a * r, H(a, r)), (c + b * r, H(b, r)), (c + b * (r + t), H(b, r + t)), (c + a * (r + t), H(a, r + t))]; s.hexa(k, [(q[0][0], v0, q[0][1]), (q[1][0], v0, q[1][1]), (q[1][0], v1, q[1][1]), (q[0][0], v1, q[0][1])], [(q[3][0], v0, q[3][1]), (q[2][0], v0, q[2][1]), (q[2][0], v1, q[2][1]), (q[3][0], v1, q[3][1])])
        if z0 is not None: s.box(k, u0 - t, u0, v0, v1, z0, zs); s.box(k, u1, u1 + t, v0, v1, z0, zs)

def lerp(P, t):
    for (a, p), (b, q) in zip(P, P[1:]):
        if t <= b: return p + (q - p) * (t - a) / (b - a)
    return P[-1][1]
def hill(x, y):
    """石丘的高度"""
    d = math.hypot((x - MC[0]) / MR[0], (y - MC[1]) / MR[1]); t = math.atan2(y - MC[1], x - MC[0]); d *= 1 + .06 * math.sin(3 * t + 1) + .05 * math.sin(7 * t); return Z0 + lerp([(0, .10), (.52, .10), (.74, .066), (1, -.02), (9, -.02)], d)

# ── 塔 ─────────────────────────────────────────
def strips(m, r, x0, x1, y, z0, z1, pitch=.027, out=.012, ks=('wall', 'pale', 'wall', 'mid'), jag=.0, foot=.0, side=None):
    """一面墙上的竖条：朝南（y 是墙面），side=±1 时是朝东/西的墙，这时 x0..x1 是南北、y 是墙面的 x"""
    n = max(1, round((x1 - x0) / pitch)); p = (x1 - x0) / n
    for i in range(n):
        c = x0 + (i + .5) * p; w = p * r.choice((.46, .55, .62)); o = out * r.choice((.7, 1, 1.5)); a, b = z0 + (r.uniform(0, foot) if foot else 0), z1 - (r.uniform(0, jag) if jag else 0); k = r.choice(ks)
        if side: m.box(k, y + side * o / 2, c, a, o, w, b - a)
        else: m.box(k, c, y - o / 2, a, w, o, b - a)
def shaft(m, r, x, y, w, d, z0, z1, core='deep', pitch=.027, out=.012, ks=('wall', 'pale', 'wall', 'mid'), jag=.0, cap=.022, corner=.03, top='top'):
    """一座方塔：暗的芯子，外面贴竖条，四角粗一点，墙头一圈看得见宽度的边"""
    X0, X1, Y0, Y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2; m.box(core, x, y, z0, w, d, z1 - z0 - cap); strips(m, r, X0 + corner, X1 - corner, Y0, z0, z1 - cap, pitch, out, ks, jag)
    for s, X in ((-1, X0), (1, X1)): strips(m, r, Y0 + corner, Y1 - corner, X, z0, z1 - cap, pitch, out, ks, jag, side=s)
    for a in (X0, X1):
        for b in (Y0, Y1): m.box('wall', a + (corner / 2 - .008) * (1 if a == X0 else -1), b + (corner / 2 - .008) * (1 if b == Y0 else -1), z0, corner, corner, z1 - z0 - cap)
    if cap: rimtop(m, x, y, w + .026, d + .026, z1 - cap, cap, .022, top)
def rimtop(m, x, y, w, d, z, h, t, roof='top', k='cap'):
    m.box(roof, x, y, z, w - .004, d - .004, h * .45)
    for s in (-1, 1): m.box(k, x, y + s * (d - t) / 2, z, w, t, h); m.box(k, x + s * (w - t) / 2, y, z, t, d - 2 * t, h)
def pin(m, k, x, y, z, w, h): m.box(k, x, y, z, w, w, h * .35); m.box(k, x, y, z + h * .35, w * 1.25, w * 1.25, h * .10); m.box(k, x, y, z + h * .45, w * .85, w * .85, h * .55, 0, .15)

def towers(m, r):
    # 最高的一座：左后方一整根，三道大壁柱分开，中间是细竖条；右后贴着一片略窄的板和一级矮下去的
    shaft(m, r, -.065, .20, .27, .25, .12, 1.25, core='mid', pitch=.0225, out=.010, ks=('wall', 'pale', 'wall', 'pale', 'mid'), corner=.034); rimtop(m, -.065, .20, .19, .17, 1.236, .020, .016, 'top', 'cap')
    for x, w, k in ((-.172, .030, 'pale'), (-.108, .022, 'wall'), (-.022, .022, 'wall'), (.042, .030, 'pale')): m.box(k, x, .20 - .125 - .010, .12, w, .022, 1.10)
    m.box('wall', -.065, .20 - .125 - .006, .12, .052, .012, 1.108); [m.box(k, -.065 + u, .20 - .125 - .013, .12, .010, .006, z - .12) for u, k, z in ((-.0165, 'pale', 1.215), (0, 'deep', 1.19), (.0165, 'pale', 1.215))]
    shaft(m, r, .105, .26, .07, .17, .12, 1.21, pitch=.022, corner=.016); shaft(m, r, .165, .27, .06, .13, .12, 1.10, pitch=.022, corner=.016)
    # 它前面矮一截的鼓身：正面往外鼓，竖条更密
    P = [(-.205 + .235 * t, .075 - .070 * math.sin(math.pi * t) ** .7) for t in [i / 9 for i in range(10)]] + [(.03, .20), (-.205, .20)]; m.prism('deep', P, .12, .765)
    for (a, b), (c, d) in zip(P[:9], P[1:10]):
        for t, k in ((.25, 'pale'), (.72, 'wall')): m.beam(r.choice((k, 'wall', 'mid')), (a + (c - a) * (t - .17), b + (d - b) * (t - .17) - .004, .12), (a + (c - a) * (t + .17), b + (d - b) * (t + .17) - .004, .12), .018, .645 - r.choice((0, 0, .03, .08)))
    m.prism('top', P, .765, .775); Q = [(-.09 + (x + .09) * 1.05, .10 + (y - .10) * 1.10) for x, y in P]; n = 9
    for i in range(n): a, b, c, d = Q[i], Q[i + 1], P[i + 1], P[i]; c = (-.09 + (c[0] + .09) * .92, .10 + (c[1] - .10) * .84); d = (-.09 + (d[0] + .09) * .92, .10 + (d[1] - .10) * .84); m.prism('cap', [a, b, c, d], .760, .788)
    # 第二座：右前方，深色平斜顶，正面两个又高又窄的尖拱龛，中间一道带尖山花的凸肚
    f = F(m, .165, -.115); W = .135; m.box('deep', .165, .015, .12, .27, .21, .78); zt = .90
    f.box('wall2', -W, -.088, .0, .03, .46, zt); f.box('wall2', .088, W, .0, .03, .46, zt); f.box('wall2', -.036, .036, .0, .03, .46, zt)
    for s in (-1, 1):
        u0, u1 = (-.088, -.036) if s < 0 else (.036, .088); f.lintel('wall2', u0, u1, .0, .03, .815, zt, .5); f.ring('pale', u0 + .004, u1 - .004, -.012, .012, .815, .012, .47, .5); f.ring('archl', u0 + .017, u1 - .017, .012, .024, .79, .008, .47, .5); f.box('slot', u0, u1, .026, .031, .46, .86); f.box('wall', (u0 + u1) / 2 - .0065, (u0 + u1) / 2 + .0065, .010, .028, .47, .80)
        f.box('pale', s * .118 - .0075, s * .118 + .0075, -.014, 0, .30, .90); f.box('wall', s * W - .012, s * W + .012, -.020, .02, .12, .875); f.box('pale', s * W - .014, s * W + .014, -.024, .02, .875, .888)
    f.box('mid', -.033, .033, -.030, 0, .46, .83); f.hexa('pale', [(-.035, -.032, .83), (.035, -.032, .83), (.035, .004, .83), (-.035, .004, .83)], [(-.004, -.032, .895), (.004, -.032, .895), (.004, .004, .895), (-.004, .004, .895)])
    for u in (-.020, 0, .020): f.box('slot', u - .005, u + .005, -.033, -.028, .48, .82)
    for u in (-.0105, .0105): f.box('pale', u - .0045, u + .0045, -.040, -.028, .47, .85)
    f.box('slated', -W - .010, W + .010, -.012, .246, .900, .945); f.box('pale', -W - .014, W + .014, -.018, .012, .884, .900)
    for i in range(5): a, b = -W - .012 + i * (2 * W + .024) / 5, -W - .012 + (i + 1) * (2 * W + .024) / 5; f.hexa('slate' if i % 2 else 'slate2', [(a, -.014, .945), (b, -.014, .945), (b, .250, .945), (a, .250, .945)], [(a, -.014, .952), (b, -.014, .952), (b, .250, 1.0), (a, .250, 1.0)])          # 平斜顶
    f.box('cap', -W - .012, W + .012, .238, .254, .90, 1.008)
    strips(m, r, -.10, .10, .30, .12, .89, .026, .014, side=1); strips(m, r, -.10, .10, .03, .77, .89, .026, .010, side=-1)
    # 它右边一级级退下去的扶壁和矮塔
    for y, z in ((-.09, .87), (-.02, .84), (.05, .87)): m.box('wall', .322, y, .10, .036, .034, z - .10); m.box('cap', .322, y, z, .044, .042, .012); m.box('cap', .322, y, z + .012, .030, .030, .045, 0, .2)
    shaft(m, r, .375, .03, .085, .16, .06, .60, pitch=.022, corner=.018); shaft(m, r, .43, .08, .06, .12, .06, .43, pitch=.022, corner=.016)
    # 左边矮下来的几级
    shaft(m, r, -.235, .17, .08, .20, .10, .80, pitch=.024, corner=.018); shaft(m, r, -.295, .15, .07, .17, .10, .665, pitch=.024, corner=.018)
    for i, (x, y, z) in enumerate(((-.335, .055, .56), (-.300, .035, .53), (-.265, .035, .575), (-.352, .10, .58), (-.352, .15, .56))): m.prism('wall' if i % 2 else 'pale', poly(8, .021, .39, x, y), .10, z); m.prism('pale', poly(8, .021, .39, x, y), z, z + .035, .25)
    m.box('mid', -.31, .12, .10, .085, .13, .44)
    # 最左一根细尖塔，一道飞扶壁连到主体
    x, y = -.500, .09; m.box('mid', x, y, .05, .054, .054, .30); m.box('wall', x, y, .35, .038, .038, .20)
    for z in (.36, .40, .44, .55): m.box('pale', x, y, z, .046, .046, .012)
    pin(m, 'pale', x, y, .56, .026, .16); m.box('wall', -.448, y, .05, .018, .026, .44); pin(m, 'pale', -.448, y, .49, .016, .10)
    A = [(-.485, .400), (-.478, .430), (-.462, .452), (-.440, .470), (-.410, .488), (-.360, .505)]; B = [(-.485, .455), (-.478, .468), (-.462, .484), (-.440, .500), (-.410, .518), (-.350, .545)]; g = F(m, 0, y)
    for (a, b), (c, d), (e, q), (h, k) in zip(A, A[1:], B, B[1:]): g.hexa('pale', [(a, -.013, b), (c, -.013, d), (c, .013, d), (a, .013, b)], [(e, -.013, q), (h, -.013, k), (h, .013, k), (e, .013, q)])

def pipe(m, k, x, y, b, h, w, d, tip=.030):
    """一根垂下来的壁柱：前面削成半圆，顶上一个小尖，下端收细"""
    P = [(x - w / 2, y + d / 2), (x - w / 2, y - d * .2), (x - w * .22, y - d / 2), (x + w * .22, y - d / 2), (x + w / 2, y - d * .2), (x + w / 2, y + d / 2)]; c = (x, y + d / 2); s = .5; m.prism(k, [(c[0] + (X - c[0]) * s, c[1] + (Y - c[1]) * s) for X, Y in P], b, b + .03, 1 / s, c); m.prism(k, P, b + .03, h, 1, c); m.box('wall', x, y, h, w * .95, d * .9, tip, 0, .2)
def podium(m, r):
    """塔中段正面：管风琴一样往下垂的壁柱，长短不一叠两层，再往下化进石丘"""
    m.box('deep', -.045, -.085, .10, .33, .19, .35); m.box('top', -.045, -.085, .45, .335, .20, .010); m.box('wall', -.045, -.184, .452, .345, .012, .020); m.box('slot', -.045, -.178, .425, .335, .010, .024)          # 台子和栏杆
    for i, h in enumerate((.385, .400, .360, .418, .395, .372, .422, .385, .408, .365, .418, .392, .376, .412, .398)): x = -.203 + i * .0226; pipe(m, ('mid', 'wall', 'mid', 'wall2', 'mid')[i % 5], x, -.194, (.115, .20, .15, .245, .12, .215, .165)[i % 7], h, .0140, .030, .022)
    for i, h in enumerate((.215, .0, .185, .240, .0, .200, .260, .0, .225, .180, .0, .245, .205)):
        if h: pipe(m, ('wall2', 'mid', 'archd')[i % 3], -.192 + i * .0245, -.222 - .014 * math.sin(i / 12 * math.pi), .07, h, .0150, .042, .020)
    for i in range(11): x = -.190 + i * .031; m.box(r.choice(('mid', 'rock2', 'rock')), x, -.262 - .025 * r.random(), .05, .022, .036, .07 + .07 * r.random(), 0, .5)
    # 第二座塔脚下：几根一直落到底的长壁柱
    for i, (x, z) in enumerate(((.145, .45), (.175, .47), (.205, .47), (.235, .46), (.265, .47), (.292, .44))): m.box(('pale', 'wall', 'mid')[i % 3], x, -.135 - .012 * (i % 2), .06, .017, .036, z - .06)
    m.box('mid', .21, -.09, .06, .19, .07, .40); m.box('pale', .165, -.142, .455, .29, .040, .013); m.box('slot', .165, -.140, .437, .27, .030, .018)
    # 左前方台子上的白色大雕饰：放射的长叶，中间套两道拱，底下几根弯下来的茎
    x, y, z = -.135, -.215, .535
    for i in range(15):
        a = math.radians(-30 + i * 250 / 14); L = (.088, .062, .078)[i % 3] * (1.10 if 5 < i < 13 else .85); u, v = math.cos(a), math.sin(a); w = .0105; b = .014; T = lambda s_, t_, o: (x + u * s_ - v * t_, y - o + (v * s_ + u * t_) * .45, z + v * s_ + u * t_); m.add('white', [T(b, 0, 0), T(L * .42, -w, .004), T(L, 0, 0), T(L * .42, w, .004), T(L * .42, 0, -.014)], [(0, 1, 2, 3), (1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)])
    m.prism('white', poly(10, .022, 0, x, y - .006), z - .02, z + .020, .4); g = F(m, x + .024, y - .006); g.ring('white', -.019, .019, -.014, .008, z + .020, .010, z - .06, .4)
    for d0, d1, zb, w in ((-.050, .004, .345, .024), (-.022, .020, .33, .020), (.008, .034, .36, .018)):          # 底下几片弯下来的长叶，上宽下尖
        Q = [(d0, -.014, .495, w), (d0 * .72 + d1 * .28, -.026, .455, w * .95), (d0 * .3 + d1 * .7, -.032, .405, w * .7), (d1, -.032, zb, .006)]
        for (a, b_, c, e), (a2, b2, c2, e2) in zip(Q, Q[1:]): m.add('wall', [(x + a - e / 2, y + b_ + .010, c), (x + a, y + b_, c), (x + a + e / 2, y + b_ + .010, c), (x + a2 - e2 / 2, y + b2 + .010, c2), (x + a2, y + b2, c2), (x + a2 + e2 / 2, y + b2 + .010, c2)], [(0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)])

# ── 拱桥、圆塔 ──────────────────────────────────
def viaduct(m, x0, y0, x1, y1, top, n, pier, spring, foot=-.02, d=.048, pointed=0):
    """一段断开的高拱桥：n 个洞，n+1 个墩，两头齐齐断掉"""
    L = math.hypot(x1 - x0, y1 - y0); f = F(m, x0, y0, math.atan2(y1 - y0, x1 - x0)); g = (L - pier * (n + 1)) / n; h = d / 2
    for i in range(n + 1):
        u = i * (pier + g); f.box('arch', u, u + pier, -h, h, foot, top); f.box('archd', u + pier * .36, u + pier * .64, -h - .004, h, foot, spring - .012); f.box('archl', u - .005, u + pier + .005, -h - .007, h + .007, spring - .012, spring + .002); f.box('archl', u - .004, u + pier + .004, -h - .006, h + .006, foot, Z0 + .022)
        if pier > .038: f.box('archd', u - .004, u + pier + .004, -h - .006, h + .006, spring - .050, spring - .038)
        if i < n: f.lintel('arch', u + pier, u + pier + g, -h, h, spring, top, pointed); f.ring('archl', u + pier + .001, u + pier + g - .001, -h - .006, -h + .004, spring, .010, None, pointed)
    f.box('cap', -.004, L + .004, -h - .011, h + .011, top, top + .013); f.box('top', -.002, L + .002, -h + .004, h - .004, top + .013, top + .0145); k = int(L / .0225)
    for i in range(k + 1):
        for v in (-h - .003, h + .003): u = min(L - .007, .007 + i * (L - .014) / k); f.box('cap', u - .0060, u + .0060, v - .006, v + .006, top + .013, top + .023)

def drum(m, x, y, h, R=.062):
    """独立的粗矮圆塔：两截，竖条，顶上一圈外挑的檐"""
    n = 12; z = Z0 - .02; m.prism('mid', poly(n, R, .26, x, y), z, h * .60); m.prism('cap', poly(n, R * 1.10, .26, x, y), h * .60, h * .60 + .013); m.prism('wall', poly(n, R * .82, .26, x, y), h * .60, h - .03); m.prism('cap', poly(n, R * .92, .26, x, y), h - .035, h - .012, 1.16); m.prism('cap', poly(n, R * 1.07, .26, x, y), h - .012, h); m.prism('top', poly(n, R * .80, .26, x, y), h, h + .006)
    for i in range(n): a = .26 + (i + .5) * 2 * math.pi / n; m.box(('pale', 'wall')[i % 2], x + R * .97 * math.cos(a), y + R * .97 * math.sin(a), z, .010, .016, h * .60 - z, a); m.box(('wall', 'pale')[i % 2], x + R * .80 * math.cos(a), y + R * .80 * math.sin(a), h * .62, .010, .013, h * .36 - .012, a)
    m.box('slot', x, y - R * .98, h * .40, .016, .012, .07)

# ── 石丘、灌木、地块 ───────────────────────────────
def ground(m, r):
    c = (0, 0); m.prism('edge', PLAT, -.3, Z0 - .004); m.prism('dust', PLAT, Z0 - .004, Z0)
    N, R = 44, [.0, .3, .5, .62, .74, .86, 1.0]; V = [(MC[0], MC[1], hill(*MC))]; q = []          # 石丘：一圈圈往外落的面
    for j, d in enumerate(R[1:]):
        for i in range(N): t = (i + .5 * (j % 2)) * 2 * math.pi / N; e = d * (1 + r.uniform(-.035, .035)); x, y = MC[0] + MR[0] * e * math.cos(t), MC[1] + MR[1] * e * math.sin(t); V.append((x, y, hill(x, y) + (r.uniform(-.012, .014) if .3 < d < 1 else 0) - (.02 if d == 1 else 0)))
    A, B = [], []
    for i in range(N): A.append((0, 1 + i, 1 + (i + 1) % N))
    for j in range(len(R) - 2):
        for i in range(N): a, b = 1 + j * N + i, 1 + j * N + (i + 1) % N; c_, d = a + N, b + N; (A if r.random() < .62 else B).extend([(a, c_, d), (a, d, b)] if j % 2 == 0 else [(a, c_, b), (b, c_, d)])
    m.add('rock', V, A); m.add('rock2', V, B)
    for _ in range(26):                                                                      # 塔脚的碎岩，一层层直立着
        t = r.uniform(-2.9, -.1); d = r.uniform(.60, .86); x, y = MC[0] + MR[0] * d * math.cos(t), MC[1] + MR[1] * d * math.sin(t); m.box(r.choice(('rock', 'rock2')), x, y, Z0 - .03, r.uniform(.03, .06), r.uniform(.02, .04), hill(x, y) - Z0 + .03 + r.uniform(.005, .035), .15 * r.choice((-1, 0, 1)), .72)
_ICO = None
def edge(m, r, S):
    """地块的边：一段段还在的包边（有棚子压着的地方没有），朝南几条边有竖肋和半埋的履带"""
    n = len(PLAT)
    for i in range(n):
        (x0, y0), (x1, y1) = PLAT[i], PLAT[(i + 1) % n]; L = math.hypot(x1 - x0, y1 - y0); f = F(m, x0, y0, math.atan2(y1 - y0, x1 - x0)); k = int(L / .05); south = y0 + y1 < .1
        for a in range(k):
            u = (a + .5) * L / k; p = f.p(u, .012)
            if any(clash((p[0], p[1], .05, .02, f.a), q) for q in S) or r.random() < .18: continue
            f.box('rim', a * L / k, (a + 1) * L / k, -.004, .016, Z0 - .012, Z0 + .012)
        if not south: continue
        k = int(L / .075); [f.box('rim', a * L / k - .007, a * L / k + .007, -.012, .01, -.2, Z0 - .006) for a in range(k + 1) if r.random() < .8]; f.box('dark', 0, L, -.004, .004, Z0 - .042, Z0 - .026); u = .13 + r.uniform(0, .05)
        while u < L - .12:
            w = r.choice((.075, .095)); q0 = r.choice((-.022, -.008, .0)); P = [(-w, .0), (-w * .82, .030), (w * .82, .030), (w, .0), (w * .8, -.05), (-w * .8, -.05)]; m.add('tread', [(*f.p(u + p, v), q + q0) for v in (-.054, -.004) for p, q in P], [(0, 5, 4, 3, 2, 1), (6, 7, 8, 9, 10, 11)] + [(b, (b + 1) % 6, (b + 1) % 6 + 6, b + 6) for b in range(6)]); c = int(w / .013)
            for b in range(c): q = -w * .78 + b * w * 1.56 / (c - 1); f.box('edge', u + q - .0065, u + q + .0065, -.058, -.002, q0 + .029, q0 + .036)
            u += w * 2 + r.uniform(.05, .26)
def ico():
    global _ICO
    if _ICO: return _ICO
    g = (1 + 5 ** .5) / 2; V = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]; l = math.sqrt(1 + g * g); _ICO = [tuple(c / l for c in v) for v in V], [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; return _ICO
def bush(m, r, x, y, z, s, k=None):
    """一团灌木：一堆压扁的小碎球叠着，上面的亮，底下的暗"""
    V, Q = ico()
    for i in range(9):
        a = i * 2.4 + r.uniform(-.4, .4); d = s * (.95 if i < 5 else .45) * r.uniform(.6, 1.1) if i < 8 else 0; q = s * r.uniform(.36, .56); h = s * ((.10, .42)[i >= 5] if i < 8 else .62) * r.uniform(.8, 1.2); c = (x + d * math.cos(a), y + d * math.sin(a), z + h); m.add((('bushl', 'bushl2')[r.random() < .4] if k else ('bush2', 'bush')[i % 2] if i < 5 else ('bush', 'bush3')[r.random() < .55]), [(c[0] + v[0] * q * r.uniform(.7, 1.3), c[1] + v[1] * q * r.uniform(.7, 1.3), c[2] + v[2] * q * .75 * r.uniform(.75, 1.25)) for v in V], Q)
def green(m, r):
    for t0, t1, n, d0, d1, s in ((-2.80, -1.62, 46, .60, 1.0, .040), (-1.62, -.95, 16, .70, .96, .030), (-.85, .10, 20, .68, .97, .032), (2.6, 3.4, 10, .7, .95, .03)):
        for i in range(n): t = t0 + (t1 - t0) * (i + r.random()) / n; d = r.uniform(d0, d1); x, y = MC[0] + MR[0] * d * math.cos(t), MC[1] + MR[1] * d * math.sin(t); bush(m, r, x, y, hill(x, y) - .005, s * r.uniform(.7, 1.3), x > .30 or x < -.36)          # 东西两头晒得到太阳，用深一档的绿
    for x, y, z in ((-.20, -.25, .14), (-.17, -.25, .19), (.27, -.165, .12), (.30, -.16, .20), (.31, -.15, .27), (.05, -.27, .12), (.40, -.07, .16), (.43, -.03, .24), (.40, -.06, .31)): bush(m, r, x, y, z, .022, x > .30)          # 爬到塔脚上的藤

# ── 棚屋 ────────────────────────────────────────
def clash(A, B, gap=.004):
    """两块长方形（中心、宽、深、转角）有没有压着：分离轴"""
    dx, dy = B[0] - A[0], B[1] - A[1]
    if math.hypot(dx, dy) > (math.hypot(A[2], A[3]) + math.hypot(B[2], B[3])) / 2 + gap: return False
    c = math.cos(B[4] - A[4]); s = math.sin(B[4] - A[4]); c, s = abs(c), abs(s)
    for P, Q in ((A, B), (B, A)):
        ca, sa = math.cos(P[4]), math.sin(P[4])
        if abs(dx * ca + dy * sa) > (P[2] + Q[2] * c + Q[3] * s) / 2 + gap or abs(-dx * sa + dy * ca) > (P[3] + Q[2] * s + Q[3] * c) / 2 + gap: return False
    return True
def shed(m, r, x, y, w, d, h, a, roof=None, big=False, kind=None):
    f = F(m, x, y, a); z = max(Z0, hill(x, y) - .004); W, D = w / 2, d / 2; e = .007; wall = r.choice(('shack', 'shack', 'shack2', 'dark')); roof = roof or r.choice(('tin', 'tin', 'tin', 'tin3', 'tin2', 'tin2', 'tin4')); kind = kind or r.choice(('mono', 'mono', 'monoN', 'gable', 'gable', 'gable', 'flat')); t = .008
    if kind in ('mono', 'monoN'):
        lo, hi = (h * .80, h * 1.10) if kind == 'mono' else (h * 1.10, h * .84); f.hexa(wall, [(-W, -D, z - .05), (W, -D, z - .05), (W, D, z - .05), (-W, D, z - .05)], [(-W, -D, z + lo), (W, -D, z + lo), (W, D, z + hi), (-W, D, z + hi)]); sl = (hi - lo) / d; A, B = z + lo - sl * e, z + hi + sl * e
        f.hexa(roof, [(-W - e, -D - e, A), (W + e, -D - e, A), (W + e, D + e, B), (-W - e, D + e, B)], [(-W - e, -D - e, A + t), (W + e, -D - e, A + t), (W + e, D + e, B + t), (-W - e, D + e, B + t)]); n = int(w / .030)
        if big or w > .085:
            for i in range(n): u = -W + (i + .5) * w / n; f.hexa('rib' if roof.startswith('tin') else roof, [(u - .0065, -D - e, A + t), (u + .0065, -D - e, A + t), (u + .0065, D + e, B + t), (u - .0065, D + e, B + t)], [(u - .0065, -D - e, A + t + .006), (u + .0065, -D - e, A + t + .006), (u + .0065, D + e, B + t + .006), (u - .0065, D + e, B + t + .006)])
        elif r.random() < .55 and w > .052 and roof.startswith('tin'):                                                  # 补过的铁皮：另一种颜色的一片压在上面
            u0 = r.choice((-W - e, -W * .1)); u1 = u0 + w * r.uniform(.42, .58); q = r.choice([k for k in ('tin', 'tin2', 'tin3', 'tin4', 'tin2') if k != roof]); v0, v1 = (-D - e - .003, D * .25) if r.random() < .6 else (-D * .25, D + e + .003); Z = lambda v: z + lo + (hi - lo) * (v + D) / d + t; f.hexa(q, [(u0, v0, Z(v0) - .002), (u1, v0, Z(v0) - .002), (u1, v1, Z(v1) - .002), (u0, v1, Z(v1) - .002)], [(u0, v0, Z(v0) + .006), (u1, v0, Z(v0) + .006), (u1, v1, Z(v1) + .006), (u0, v1, Z(v1) + .006)])
    elif kind == 'gable':
        lo, hi = z + h * .74, z + h * .74 + D * .62; f.box(wall, -W, W, -D, D, z - .05, lo); f.hexa(roof, [(-W - e, -D - e, lo - .006), (W + e, -D - e, lo - .006), (W + e, 0, hi), (-W - e, 0, hi)], [(-W - e, -D - e, lo + t - .006), (W + e, -D - e, lo + t - .006), (W + e, 0, hi + t), (-W - e, 0, hi + t)]); f.hexa(roof, [(-W - e, 0, hi), (W + e, 0, hi), (W + e, D + e, lo - .006), (-W - e, D + e, lo - .006)], [(-W - e, 0, hi + t), (W + e, 0, hi + t), (W + e, D + e, lo + t - .006), (-W - e, D + e, lo + t - .006)])
        f.hexa(wall, [(-W, -D, lo), (W, -D, lo), (W, D, lo), (-W, D, lo)], [(-W, -.002, hi), (W, -.002, hi), (W, .002, hi), (-W, .002, hi)])
    else:
        f.box(wall, -W, W, -D, D, z - .05, z + h); f.box(roof, -W - .003, W + .003, -D - .003, D + .003, z + h, z + h + .007); c = r.random()
        if c < .45 and w > .07: f.box('tin3', -W * .1, W * .7, -D * .3, D * .7, z + h, z + h + .030); f.box(r.choice(('tin', 'tin2')), -W * .2, W * .8, -D * .5, D * .8, z + h + .030, z + h + .037)
        elif c < .7: f.box('dark', -W * .6, -W * .6 + .018, 0, .018, z + h, z + h + .035)
    if r.random() < .30: s = r.choice((-1, 1)); o = r.uniform(.022, .034); f.hexa(r.choice(('tin2', 'tin', 'tin4')), [(-W * .8, -D - o, z + h * .52), (W * .5, -D - o, z + h * .52), (W * .5, -D, z + h * .66), (-W * .8, -D, z + h * .66)], [(-W * .8, -D - o, z + h * .52 + .007), (W * .5, -D - o, z + h * .52 + .007), (W * .5, -D, z + h * .66 + .007), (-W * .8, -D, z + h * .66 + .007)]); [f.box('dark', u - .0065, u + .0065, -D - o, -D - o + .012, z, z + h * .52) for u in (-W * .75, W * .42)]          # 屋檐外再搭一片
def tarp(m, r, x, y, w, d, h, a, k='blue'):
    """蓝篷布：四根杆子挑着，中间塌一点"""
    f = F(m, x, y, a); W, D = w / 2, d / 2; z = max(Z0, hill(x, y)) + h; N = 4; H = lambda u, v: z + .018 * v / D - .010 * (1 - (u / W) ** 2); [f.box('dark', u - .0065, u + .0065, v - .0065, v + .0065, Z0, z + (.012 if v > 0 else -.014)) for u in (-W + .01, W - .01) for v in (-D + .01, D - .01)]
    for i in range(N): u0, u1 = -W + i * w / N, -W + (i + 1) * w / N; f.hexa(k if i % 2 else 'blue2', [(u0, -D, H(u0, -D)), (u1, -D, H(u1, -D)), (u1, D, H(u1, D)), (u0, D, H(u0, D))], [(u0, -D, H(u0, -D) + .007), (u1, -D, H(u1, -D) + .007), (u1, D, H(u1, D) + .007), (u0, D, H(u0, D) + .007)])

BR = [(-.97, -.27, -.50, -.13, .32, 3, .064, .232, 0), (.40, -.235, .68, -.175, .345, 3, .032, .255, 0), (.735, -.19, 1.02, -.32, .44, 3, .056, .365, .35)]          # 三段拱桥：两头、顶高、几个洞、墩宽、起拱高、尖不尖
DR = [(-.660, .12, .47), (.565, .17, .50)]
BLUE = [(-.78, .06), (-.30, -.60), (-.12, -.79), (.46, -.33), (.56, -.36), (.42, -.42), (.66, -.30), (.62, -.52), (.20, -.52), (-.70, -.45), (.80, .10), (-.50, -.40), (.30, -.72)]
RUST = [(-.48, -.50), (.74, -.44), (.08, -.74)]
LANE = [((.0, -1.0), (-.015, -.40), .040), ((-1.0, -.605), (-.02, -.487), .034), ((.0, -.487), (1.05, -.613), .034)]          # 三条小街：往南一条，沿丘脚往东西各一条
def yard(q): a = math.atan2(q[3] - q[1], q[2] - q[0]); return ((q[0] + q[2]) / 2 - math.sin(a) * .085, (q[1] + q[3]) / 2 + math.cos(a) * .085, math.hypot(q[2] - q[0], q[3] - q[1]) - .02, .125, a)          # 桥北边一条空场
def slum(m, r):
    PL = [(x * 1.005, y * 1.005) for x, y in PLAT]; S = []; B = []
    for (ax, ay), (bx, by), w in LANE: B.append(((ax + bx) / 2, (ay + by) / 2, math.hypot(bx - ax, by - ay), w, math.atan2(by - ay, bx - ax)))
    for q in BR: B.append(((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, math.hypot(q[2] - q[0], q[3] - q[1]) + .03, .075, math.atan2(q[3] - q[1], q[2] - q[0]))); B.append(yard(q))
    for q in DR: B.append((q[0], q[1], .14, .14, 0))
    B.append((-.475, .09, .12, .07, 0))
    def free(x, y, w, d, a):
        f = F(m, x, y, a)
        for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2), (0, 0)):
            p = f.p(u, v); X, Y = (p[0] - MC[0]) / MR[0], (p[1] - MC[1]) / MR[1]
            if not inside(p, PL) or math.hypot(X, Y) < (.80 if abs(X) > .72 and Y > -.55 else .95): return False
        return not any(clash((x, y, w, d, a), q) for q in B) and not any(clash((x, y, w, d, a), q) for q in S)
    near = lambda T, x, y: min(math.hypot(b[0] - x, b[1] - y) for b in T); left = list(BLUE); red = list(RUST)
    def put(x, y, w, d, a, h):
        S.append((x, y, w, d, a)); b = min(left, key=lambda b: math.hypot(b[0] - x, b[1] - y), default=None); e = min(red, key=lambda b: math.hypot(b[0] - x, b[1] - y), default=None)
        if b and math.hypot(b[0] - x, b[1] - y) < .085 and w > .05: left.remove(b); (tarp(m, r, x, y, w + .012, d + .010, h, a) if r.random() < .55 else shed(m, r, x, y, w, d, h, a, 'blue', False, 'mono'))
        elif e and math.hypot(e[0] - x, e[1] - y) < .085 and w > .05: red.remove(e); shed(m, r, x, y, w, d, h, a, 'rust', False, 'mono')
        else: shed(m, r, x, y, w, d, h, a)
    for (ax, ay), (bx, by), w in LANE: P = [(ax + (bx - ax) * i / 60, ay + (by - ay) * i / 60) for i in range(61)]; P = [q for q in P if inside((q[0] * 1.02, q[1] * 1.02), PLAT)]; m.beam('lane', (*P[0], Z0), (*P[-1], Z0), w, .003)
    for q in BR: a = yard(q); m.box('lane', a[0], a[1], Z0, a[2], a[3] + .03, .004, a[4])
    HAND = [(-.235, -.700, .26, .125, .075, .12, 'tin', 'mono'), (.125, -.590, .16, .115, .085, -.12, 'tin3', 'flat'), (.46, -.645, .20, .10, .075, -.12, 'tin', 'mono'), (-.565, -.645, .17, .09, .07, .12, 'tin2', 'mono'), (-.33, -.480, .15, .085, .07, .12, 'tin', 'mono')]          # 几间大的，照官方图近处那几片大铁皮顶
    for q in HAND: S.append((q[0], q[1], q[2], q[3], q[5])); shed(m, r, *q[:6], q[6], True, q[7])
    g = F(m, HAND[1][0], HAND[1][1], HAND[1][5]); g.box('tin3', -.080, .080, -.058, .058, Z0 + .092, Z0 + .104); g.box('tin2', -.058, .058, -.036, .036, Z0 + .100, Z0 + .108)
    AREA = ((-.55, -.35, .12, lambda x, y: x < 0 and y < .42), (.55, -.35, -.12, lambda x, y: x >= 0 and y < .42), (0, .62, .0, lambda x, y: y >= .42))          # 三片，各顺着自己的街
    for ox, oy, a, ok in AREA:
        f = F(m, ox, oy, a); v = -.80
        for j in range(26):
            d = r.uniform(.060, .080); u = -.9 - r.uniform(0, .1)
            while u < .9:
                w = r.choice((.050, .060, .075, .080, .095, .12)); x, y = f.p(u + w / 2, v + d / 2 + r.uniform(-.005, .005))
                if ok(x, y) and free(x, y, w, d, a): put(x, y, w, d, a, r.choice((.046, .054, .060, .070, .084)))
                u += w + (.024 if r.random() < .10 else .008)
            v += d + (.026 if j % 2 else .009)
    for w, d in ((.085, .060), (.060, .048), (.046, .040)):                                  # 空处再塞小的
        for ox, oy, a, ok in AREA:
            f = F(m, ox, oy, a)
            for j in range(62):
                for i in range(84):
                    x, y = f.p(-1.05 + i * .025, -.80 + j * .025)
                    if ok(x, y) and free(x, y, w, d, a): put(x, y, w, d, a, r.choice((.038, .046, .054, .064)))
    return S

def build(m):
    r = random.Random(39); ground(m, r); green(m, random.Random(7)); towers(m, random.Random(11)); podium(m, random.Random(5))
    for q in BR: viaduct(m, *q[:8], pointed=q[8])
    for q in DR: drum(m, *q)
    edge(m, random.Random(3), slum(m, random.Random(23)))

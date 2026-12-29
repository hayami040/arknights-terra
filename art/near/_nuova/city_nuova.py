"""新沃尔西尼：一年前从老城分出去的移动城市。十二块方正地块拼成，抬在履带上；米白石头街屋沿方格街排满，西北一簇退台高楼，中间偏南是满是方柱的法院和空广场，它西北边一座双尖塔的楼，西南角港口，东南角卡车营地。
官方图：街 Avg_bg_56_g1、法院 Avg_bg_56_g5、港口 Avg_bg_56_g11、卡车营地 Avg_bg_56_g9；平台照《大地巡旅》2_015。地块怎么排没有官方俯瞰图，照剧情定。
箱子的蓝比派活表里的 #3f6f9e、#2e4f78 提亮一档：上色时影子里的深蓝会压成近黑。"""
from citykit import *
MAT = {'wall': ('#ede0d0', .7, 0), 'wallb': ('#c3b6a6', .75, 0), 'wallc': ('#8f8078', .8, 0), 'trim': ('#f4e9db', .65, 0), 'top': ('#b9b0a4', .75, 0), 'topd': ('#989086', .8, 0), 'topb': ('#a08c7a', .8, 0), 'tops': ('#77746f', .8, 0), 'sage': ('#a3aaa2', .7, 0), 'slate': ('#7a6d65', .7, 0), 'win': ('#474a50', .4, 0), 'void': ('#3b3734', .85, 0),
       'street': ('#8b8780', .7, 0), 'walk': ('#b4ada2', .75, 0), 'line': ('#e4dccf', .7, 0), 'yard': ('#5c5954', .85, 0), 'plaza': ('#a79f94', .6, 0), 'plazb': ('#938c83', .6, 0), 'wet': ('#969a98', .30, 0),
       'edge': ('#a29c94', .7, 0), 'hull': ('#85807a', .75, 0), 'hulld': ('#55534f', .8, 0), 'trackt': ('#4b4c4e', .85, 0), 'low': ('#34363a', .8, 0), 'track': ('#232426', .9, 0), 'port': ('#7c7e80', .8, 0),
       'blue': ('#4a80b4', .55, 0), 'navy': ('#3f6f9e', .55, 0), 'sky': ('#7fb0d8', .55, 0), 'white': ('#e6e4de', .6, 0), 'grey': ('#9aa0a3', .65, 0), 'yel': ('#d2a53a', .6, 0), 'red': ('#a8442f', .7, 0),
       'grass': ('#6b6a3a', .95, 0), 'grassb': ('#7f7a45', .95, 0), 'dirt': ('#a3967c', .95, 0), 'umb': ('#ef973f', .7, .25), 'glow': ('#ef973f', .7, 2.0)}
Z = .2                                                                                              # 平台面
XS, YS = (-.95, -.475, 0, .475, .95), (-.78, -.26, .26, .78); SEAM = .018
# 每块四边的小出入：(西, 南, 东, 北) 往外多少。港口整块往外凸
JOG = {(0, 0): (.06, .06, 0, 0), (1, 0): (0, .012, 0, 0), (2, 0): (0, 0, 0, 0), (3, 0): (0, .02, .014, 0), (0, 1): (0, 0, 0, 0), (3, 1): (0, 0, -.012, 0), (0, 2): (.018, 0, 0, .012), (1, 2): (0, 0, 0, -.012), (2, 2): (0, 0, 0, .024), (3, 2): (0, 0, .01, 0)}
def cell(i, j):
    w, s, e, n = JOG.get((i, j), (0, 0, 0, 0)); g = SEAM / 2; return XS[i] + (g if i else 0) - w, YS[j] + (g if j else 0) - s, XS[i + 1] - (g if i < 3 else 0) + e, YS[j + 1] - (g if j < 2 else 0) + n

# ── 小零件 ───────────────────────────────────────
def bx(m, k, x0, y0, x1, y1, z, h): m.box(k, (x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0, y1 - y0, h)
def flat(m, k, x0, y0, x1, y1, z): m.add(k, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)])
def sq(m, k, x, y, z, w, h): m.add(k, [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h)], [(0, 1, 2, 3)])            # 朝南的一块窗
def eq(m, k, x, y, z, w, h): m.add(k, [(x, y - w / 2, z), (x, y + w / 2, z), (x, y + w / 2, z + h), (x, y - w / 2, z + h)], [(0, 1, 2, 3)])            # 朝东的一块窗
def arch(m, k, x, y, z, w, h): r = w / 2; P = [(x - r, z), (x + r, z)] + [(x + r * math.cos(a), z + h - r + r * math.sin(a)) for a in (0, .8, 1.57, 2.34, 3.14)]; m.add(k, [(u, y, v) for u, v in P], [tuple(range(7))])
def rim(m, k, x0, y0, x1, y1, z, h, t):
    """女儿墙：一圈看得见宽度的亮边"""
    bx(m, k, x0, y0, x1, y0 + t, z, h); bx(m, k, x0, y1 - t, x1, y1, z, h); bx(m, k, x0, y0 + t, x0 + t, y1 - t, z, h); bx(m, k, x1 - t, y0 + t, x1, y1 - t, z, h)

# ── 房子 ─────────────────────────────────────────
def grid(m, r, x0, y0, x1, y1, z, h, lit=0, pitch=.0205, fl=.021, base=.022, sides='se'):
    """成行的窗：南墙和东墙；底层是一条深的店面"""
    n = max(2, round((x1 - x0) / pitch)); f = max(1, int((h - base - .012) / fl)); u = (x1 - x0) / n
    if 's' in sides:
        if base > .02: sq(m, 'win', (x0 + x1) / 2, y0 - .0012, z + .003, (x1 - x0) * .84, .012)
        for i in range(n):
            for q in range(f): sq(m, 'glow' if r.random() < lit else 'win', x0 + (i + .5) * u, y0 - .0012, z + base + (q + .16) * (h - base - .012) / f, u * .5, (h - base - .012) / f * .60)
    if 'e' in sides:
        n = max(2, round((y1 - y0) / .026)); u = (y1 - y0) / n
        for i in range(n):
            for q in range(f): eq(m, 'win', x1 + .0012, y0 + (i + .5) * u, z + base + (q + .16) * (h - base - .012) / f, u * .46, (h - base - .012) / f * .6)
def ribs(m, k, x0, y0, x1, y1, z, h, n, ne, t=.007, back='win'):
    """竖条墙面：暗的底上一根根壁柱，南面和东面"""
    u = (x1 - x0) / n; sq(m, back, (x0 + x1) / 2, y0 - .0012, z, (x1 - x0) * .97, h)
    for i in range(n + 1): m.box(k, x0 + i * u, y0 - t / 2, z, .013 if 0 < i < n else .018, t, h)
    u = (y1 - y0) / ne; eq(m, back, x1 + .0012, (y0 + y1) / 2, z, (y1 - y0) * .97, h)
    for i in range(ne + 1): m.box(k, x1 + t / 2, y0 + i * u, z, t, .013 if 0 < i < ne else .018, h)
TOPS = ('top',) * 6 + ('topd',) * 3 + ('topb', 'tops')
def crown(m, r, k, x0, y0, x1, y1, z, units=2, t=.0035, o=.0045):
    """屋顶：檐口、女儿墙、平顶，上面几样东西（机房、天窗）"""
    T = 'trim' if k == 'wall' else k; w, d = x1 - x0, y1 - y0; bx(m, T, x0 - o, y0 - o, x1 + o, y1 + o, z - .009, .009); flat(m, r.choice(TOPS), x0, y0, x1, y1, z + .0008); rim(m, k, x0 - o, y0 - o, x1 + o, y1 + o, z, .0045, t + o * .5)
    for _ in range(units if w > .036 and d > .036 else 0):
        if r.random() < .3: continue
        a, b = r.uniform(.28, .72), r.uniform(.30, .72); u, v = min(r.uniform(.014, .024), w * .4), min(r.uniform(.013, .020), d * .4)
        if r.random() < .25: bx(m, 'tops', x0 + w * a - u * .7, y0 + d * b - .005, x0 + w * a + u * .7, y0 + d * b + .005, z, .004)
        else: m.box(r.choice((k, 'top', 'topd')), x0 + w * a, y0 + d * b, z, u, v, r.uniform(.008, .017))
def shop(m, r, x0, y0, x1, y1, h, k, lit=0, face='grid', sides='se', z=Z + .004, units=2):
    """一栋街屋：墙、窗、挑出来的檐口、女儿墙、平顶"""
    bx(m, k, x0, y0, x1, y1, z, h); w, d = x1 - x0, y1 - y0
    if face == 'rib': ribs(m, k, x0, y0, x1, y1, z + .024, h - .036, max(2, round(w / .027)), max(2, round(d / .03)))
    elif face == 'loggia':                                                                                # 官方图左边那栋：高大的柱廊立在二层上
        ribs(m, 'trim', x0, y0, x1, y1, z + .030, h * .52, max(2, round(w / .034)), max(2, round(d / .034)), .010, 'void'); bx(m, 'trim', x0 - .010, y0 - .012, x1 + .010, y1, z + .024, .007); sq(m, 'win', (x0 + x1) / 2, y0 - .0012, z + .003, w * .86, .016)
    elif face == 'arch':
        n = max(2, round(w / .032)); u = w / n
        for i in range(n): arch(m, 'void', x0 + (i + .5) * u, y0 - .0012, z + .004, u * .60, h * .52); sq(m, 'win', x0 + (i + .5) * u, y0 - .0012, z + h * .66, u * .56, h * .18)
        grid(m, r, x0, y0, x1, y1, z, h, 0, sides='e')
    else: grid(m, r, x0, y0, x1, y1, z, h, lit, sides=sides)
    crown(m, r, k, x0, y0, x1, y1, z + h, units)
KS = ('wall',) * 7 + ('wallb', 'wallb', 'wallc')
def cuts(r, a, b, s):
    """把一段临街面切成几栋，宽窄不一"""
    n = max(1, round((b - a) / s)); q = [r.uniform(.7, 1.4) for _ in range(n)]; t = sum(q); o = [a]
    for v in q: o.append(o[-1] + (b - a) * v / t)
    return o
def pave(m, x0, y0, x1, y1): bx(m, 'walk', x0 - .011, y0 - .011, x1 + .011, y1 + .011, Z, .005)
def row(m, r, x0, x1, y0, y1, h, lit=0, faces=('grid',) * 5 + ('arch', 'rib')):
    """东西向的一排街屋：檐口大致齐平，隔几栋跳一栋高的，别家家不一样高（会读成土坯房）"""
    X = cuts(r, x0, x1, .066)
    for a, b in zip(X, X[1:]): shop(m, r, a, y0, b - .001, y1, h * tall(r), r.choice(KS), lit, r.choice(faces))
def tall(r): return r.uniform(.94, 1.06) if r.random() < .74 else r.choice((.78, 1.28, 1.42))
def court(m, r, x0, y0, x1, y1, h, lit=0, dp=.054):
    """一个街区：街屋沿四边排满，中间留天井。南边矮一点、北边高一点，前后都看得见"""
    pave(m, x0, y0, x1, y1); flat(m, 'yard', x0 + .02, y0 + .02, x1 - .02, y1 - .02, Z + .006); row(m, r, x0, x1, y0, y0 + dp, h * .84, lit); row(m, r, x0, x1, y1 - dp, y1, h * 1.12, lit * .5)
    if y1 - y0 > 2 * dp + .03:
        for s in (0, 1):
            Y = cuts(r, y0 + dp, y1 - dp, .075)
            for a, b in zip(Y, Y[1:]): shop(m, r, x1 - dp * .9 if s else x0, a, x1 if s else x0 + dp * .9, b - .001, h * tall(r), r.choice(KS), 0, sides='e')
def bars(m, r, x0, y0, x1, y1, h, lit=0, n=3):
    """一个街区：两三排背靠背的长条楼，中间是窄巷"""
    pave(m, x0, y0, x1, y1); flat(m, 'yard', x0, y0 + .02, x1, y1 - .02, Z + .006); g = .022; d = (y1 - y0 - g * (n - 1)) / n
    for i in range(n): row(m, r, x0, x1, y0 + i * (d + g), y0 + i * (d + g) + d, h * (.8 + .18 * i), lit * (i == 0))
def grand(m, r, x0, y0, x1, y1, h, k='wall', face='rib', plan='E'):
    """占一整个街区的大石楼。E：朝南开两道采光槽；H：南北两条加中间一道；T：往上退三层"""
    pave(m, x0, y0, x1, y1); w, d = x1 - x0, y1 - y0; f = lambda a, b, c, e, q, fc=face, u=2, z=Z + .004: shop(m, r, x0 + w * a, y0 + d * b, x0 + w * c, y0 + d * e, h * q, k, 0, fc, z=z, units=u)
    if plan == 'E': f(0, .50, 1, 1, 1, 'grid', 4); f(0, 0, .26, .50, .86); f(.37, 0, .63, .50, 1.0); f(.74, 0, 1, .50, .86); shop(m, r, x0 + w * .26, y0 + d * .1, x0 + w * .74, y0 + d * .5, .022, k, 0, units=0)
    elif plan == 'H': f(0, .62, 1, 1, 1.05, 'grid', 3); f(.30, .36, .70, .64, .9, 'grid', 1); f(0, 0, 1, .38, .86, face, 3); flat(m, 'yard', x0, y0 + d * .3, x1, y0 + d * .7, Z + .006)
    else: f(0, 0, 1, 1, .62, face, 0); f(.12, .18, .88, .94, .30, 'grid', 1, Z + .004 + h * .62); f(.30, .34, .72, .86, .22, 'grid', 1, Z + .004 + h * .92)

# ── 高楼 ─────────────────────────────────────────
def tower(m, r, x, y, w, d, top, k='wall', kind='step', z=Z + .004):
    """退台高楼：一层层往里收，墙面竖条。z 是裙房顶，top 是楼顶的绝对高度"""
    h = top - z; T = 'trim' if k == 'wall' else 'wall' if k in ('wallb', 'sage') else 'wallb'
    S = {'step': ((1.20, 0, .26), (1, .26, .64), (.76, .64, .86), (.50, .86, 1)), 'slab': ((1, 0, 1),), 'band': ((1, 0, .93), (.7, .93, 1)), 'pair': ((1.14, 0, .30), (1, .30, .88), (.72, .88, 1)), 'crown': ((1.22, 0, .24), (1, .24, .60), (.80, .60, .78), (.58, .78, .88))}[kind]
    for q, (f, a, b) in enumerate(S):
        W, E = w * f / 2, d * f / 2; za, hh = z + a * h, (b - a) * h; bx(m, k, x - W, y - E, x + W, y + E, za, hh); n, ne = max(2, round(2 * W / .027)), max(2, round(2 * E / .030))
        if kind == 'slab': grid(m, r, x - W, y - E, x + W, y + E, za, hh, .015, .0205, .024, .006)
        elif kind == 'band' and q == 0:                                                                     # 一层层横挑板的楼（官方图右边那栋）
            for i in range(int(hh / .026)): sq(m, 'win', x, y - E - .0012, za + i * .026 + .010, 2 * W * .94, .013); eq(m, 'win', x + W + .0012, y, za + i * .026 + .010, 2 * E * .92, .013); bx(m, k, x - W * .3, y - E - .006, x + W * .3, y + E, za + i * .026 + .001, .009)
        else: ribs(m, k, x - W, y - E, x + W, y + E, za + .003, hh - .015, n, ne, .006)
        o = .005; bx(m, T, x - W - o, y - E - o, x + W + o, y + E + o, za + hh - .009, .009); flat(m, r.choice(('top', 'top', 'topd')), x - W, y - E, x + W, y + E, za + hh + .0008); rim(m, k, x - W - o, y - E - o, x + W + o, y + E + o, za + hh, .006, .0075)
    f = S[-1][0]; t = z + S[-1][2] * h
    if kind == 'crown': m.box(k, x, y, t, w * .36, d * .36, h * .035); m.box(T, x, y, t + h * .035, w * .22, d * .22, h * .025); m.box('wallb', x, y, t + h * .060, w * .20, d * .20, h * .060, 0, .04)
    else: m.box('topd', x - w * f * .12, y + d * f * .08, t, w * f * .46, d * f * .42, .014)
def podium(m, r, c, h, k, *T):
    """裙房占满街区，高楼从上面立起来。T：(相对位置 u, v, 宽, 深, 顶, 颜色, 样式)"""
    x0, y0, x1, y1 = c; pave(m, *c); shop(m, r, x0, y0, x1, y1, h, k, 0, r.choice(('rib', 'arch', 'grid')), units=3)
    for u, v, w, d, top, kk, kind in T: tower(m, r, x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, w, d, top, kk, kind, Z + .004 + h)

# ── 法院 ─────────────────────────────────────────
def lawcourt(m, x, y):
    """横宽、平顶；南面和东面一排方柱，后面是深的门廊；转角厚墩往下撇，厚檐挑出来，檐上女儿墙是一条条竖槽、中间高一段，后面再退一层带檐的顶"""
    w, d = .35, .215; x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2; z = Z + .004; P = .054
    for q in range(3): bx(m, 'trim' if q % 2 == 0 else 'wallb', x0 + .012 - .012 * (3 - q), y0 - .017 * (3 - q), x1 - .012 + .012 * (3 - q), y1 + .006, z + .007 * q, .007)            # 台阶
    z += .021; H = .102; bx(m, 'void', x0 + .03, y0 + .046, x1 - .030, y1 - .01, z, H); bx(m, 'wallc', x0 + .01, y0 + .06, x1 - .060, y1, z, H)
    for u, v in ((x0, y0), (x1 - P, y0), (x0, y1 - .044), (x1 - P, y1 - .044)):
        bx(m, 'wallb', u, v, u + P, v + .044, z, H); bx(m, 'wall', u - .008, v - .012, u + P + .008, v + .050, z, .012); bx(m, 'wallb', u - .004, v - .006, u + P + .004, v + .046, z + .012, .020)
        if v == y0:
            for q in (.3, .7): sq(m, 'wallc', u + P * q, v - .0012, z + .034, .007, H - .040)
    a, b, n = x0 + P, x1 - P, 7
    for i in range(n): u = a + (b - a) * (i + .5) / n; m.box('trim', u, y0 + .006, z, .0170, .018, H); m.box('trim', u, y0 + .006, z, .022, .024, .008)
    a, b = y0 + .044, y1 - .044
    for i in range(4): v = a + (b - a) * (i + .5) / 4; m.box('trim', x1 - .010, v, z, .018, .0150, H)
    z += H; bx(m, 'wallb', x0 - .003, y0 - .003, x1 + .003, y1 + .003, z, .010); bx(m, 'trim', x0 - .016, y0 - .018, x1 + .016, y1 + .014, z + .010, .009); z += .019            # 厚檐
    bx(m, 'wallc', x0 + .012, y0 + .012, x1 - .012, y1 - .008, z, .014); flat(m, 'topd', x0 + .012, y0 + .012, x1 - .012, y1 - .008, z + .0145)
    for i in range(15): u = x0 + .012 + (w - .024) * i / 14; c = 3 < i < 11; m.box('trim' if c else 'wallb', u, y0 + (.002 if c else .006), z, .0145, .016, .032 if c else .020)
    for i in range(8): v = y0 + .030 + (d - .050) * i / 7; m.box('wallb', x1 - .006, v, z, .014, .0145, .020)
    bx(m, 'wallb', x0 + .070, y0 + .070, x1 - .055, y1 - .016, z, .032); bx(m, 'trim', x0 + .062, y0 + .062, x1 - .047, y1 - .008, z + .030, .007); flat(m, 'topd', x0 + .068, y0 + .068, x1 - .053, y1 - .014, z + .0378); rim(m, 'trim', x0 + .062, y0 + .062, x1 - .047, y1 - .008, z + .037, .004, .008)
    bx(m, 'wallb', x0 + .115, y0 + .098, x1 - .100, y1 - .040, z + .037, .010); flat(m, 'top', x0 + .120, y0 + .103, x1 - .105, y1 - .045, z + .0475)            # 后面高起来的一层和天窗

# ── 双尖塔的楼 ───────────────────────────────────
def spires(m, x, y):
    """长条楼身，朝南一头并立两座细高的尖塔，浅石塔身、深色尖顶，中间一道高拱门。不是教堂：没有十字"""
    z = Z + .004; L = .20; w = .082; y0 = y - L / 2; yb = y + L / 2; pave(m, x - .065, y0 - .016, x + .065, yb); H = .105; bx(m, 'wall', x - w / 2, y0 + .03, x + w / 2, yb, z, H); W = w / 2 + .005; ya, zt = y0 + .036, z + H; bx(m, 'trim', x - W, ya, x + W, yb + .005, zt - .008, .008)
    m.add('slate', [(x - W, ya, zt), (x + W, ya, zt), (x + W, yb + .005, zt), (x - W, yb + .005, zt), (x, ya, zt + .020), (x, yb - .02, zt + .020)], [(1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5)])
    for i in range(5):
        v = y0 + .062 + i * .033
        for s in (-1, 1): m.box('wall', x + s * (w / 2 + .006), v, z, .014, .011, H + .004)
        if i < 4: eq(m, 'void', x + w / 2 + .0012, v + .0165, z + .02, .014, .066)
    bx(m, 'wallb', x - .026, y0 + .010, x + .026, y0 + .036, z, .140); arch(m, 'void', x, y0 + .0088, z + .004, .026, .118); m.add('wallb', [(x - .022, y0 + .008, z + .140), (x + .022, y0 + .008, z + .140), (x, y0 + .008, z + .166), (x - .022, y0 + .036, z + .140), (x + .022, y0 + .036, z + .140), (x, y0 + .036, z + .166)], [(0, 1, 2), (1, 4, 5, 2), (3, 0, 2, 5), (4, 3, 5)])
    for s, t in ((-1, .635), (1, .610)):
        X = x + s * .047; Y = y0 + .021; q = .040; b = t - .170; m.box('wall', X, Y, z, q + .010, q + .010, .062); m.box('trim', X, Y, z + .062, q + .010, q + .010, .006, 0, .9); m.box('wall', X, Y, z, q, q, b - z)
        for za, hh in ((.076, .060), (.146, b - z - .160)): sq(m, 'win', X, Y - q / 2 - .0012, z + za, .0115, hh); eq(m, 'win', X + q / 2 + .0012, Y, z + za, .012, hh)
        sq(m, 'win', X, Y - q / 2 - .0062, z + .010, .0145, .042); m.box('trim', X, Y, b - .008, q + .012, q + .012, .010)
        for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.box('wall', X + a * .0195, Y + c * .0195, b + .002, .011, .011, .036, 0, .1)
        m.box('slate', X, Y, b + .002, .034, .034, t - b - .002, 0, .02)

# ── 平台 ─────────────────────────────────────────
def deck(m, r, i, j, k='street'):
    """一块地块。照书里的结构图：上沿亮边，中层是一大片墙板，只有几道肋、一组竖槽、几个小口；一道横缝；下层更暗；底下分开的宽履带伸出来"""
    x0, y0, x1, y1 = cell(i, j); bx(m, 'low', x0 + .03, y0 + .03, x1 - .03, y1 - .03, -.02, .10); bx(m, 'hulld', x0 + .016, y0 + .018, x1 - .016, y1 - .016, .055, .06); bx(m, 'hull', x0 + .008, y0 + .009, x1 - .008, y1 - .008, .104, .07); bx(m, 'edge', x0, y0, x1, y1, .168, Z - .168); flat(m, k, x0 + .010, y0 + .010, x1 - .010, y1 - .010, Z + .0006); rim(m, 'trim', x0, y0, x1, y1, Z, .005, .009)
    if j == 0:
        w = x1 - x0; ya = y0 + .009; f = r.choice((.10, .22, .74)); F = [f + q * .034 for q in range(5)]
        for q in (0, .335, .665, 1): X = x0 + .014 + (w - .028) * q; m.box('edge', X, y0 + .009, .055, .022, .018, .115)
        for q in F: sq(m, 'low', x0 + w * q, ya - .0012, .108, .0075, .056)                                 # 一组竖槽
        for q in range(16):
            X = (q + .5) / 16
            if any(abs(X - g) < .035 for g in F) or min(abs(X - g) for g in (0, .335, .665, 1)) < .04: continue
            v = r.random()
            if v < .55: sq(m, 'glow' if r.random() < .22 else 'low', x0 + w * X, ya - .0012, .142, .014, .013)
            if v > .35 and r.random() < .5: sq(m, 'hulld', x0 + w * X, ya - .0012, .110, .020, .018)
        for q in range(1, 15):                                                                              # 细一档的竖肋
            X = q / 15
            if min([abs(X - g) for g in F] + [abs(X - g) for g in (0, .335, .665, 1)]) > .036: m.box('edge', x0 + w * X, y0 + .008, .104, .0085, .008, .066)
        for q in range(12): m.box('hull', x0 + w * (q + .5) / 12, y0 + .017, .058, .008, .010, .044)
        for q in range(4): tread(m, x0 + w * (q + .5) / 4, y0 + .012, w / 4 * .72, .12)
    if i == 3:
        w = y1 - y0
        for q in (0, .335, .665, 1): m.box('edge', x1 - .009, y0 + .014 + (w - .028) * q, .055, .018, .022, .115)
        for q in range(14):
            if r.random() < .5: eq(m, 'low', x1 - .008 + .0012, y0 + (q + .5) * w / 14, r.choice((.112, .142)), .016, .015)
        for q in range(4): tread(m, x1 - .030, y0 + w * (q + .5) / 4, .12, w / 4 * .72)
    if i == 0:
        for q in range(4): tread(m, x0 + .012, y0 + (y1 - y0) * (q + .5) / 4, .12, (y1 - y0) / 4 * .72)
def tread(m, x, y, w, d): m.box('track', x, y, -.3, w, d, .325); m.box('trackt', x, y, .025, w * .97, d * .97, .010); m.box('track', x, y, .035, w * .93, d * .93, .010); m.box('trackt', x, y, .045, w * .88, d * .88, .016, 0, .86)
def lift(m, x, y0):
    """升降梯：从平台面通到地面的一道竖槽，两根导轨，一个小轿厢"""
    m.box('low', x, y0 + .004, -.28, .056, .022, .466)
    for s in (-1, 1): m.box('edge', x + s * .029, y0 - .006, -.28, .013, .020, .484)
    m.box('trim', x, y0 - .006, Z - .006, .078, .026, .012); m.box('white', x, y0 - .008, .055, .040, .014, .036); sq(m, 'glow', x, y0 - .0165, .062, .022, .018)

# ── 港口、营地、街上 ─────────────────────────────
def port(m, r):
    """箱子两排一组背靠背码齐，组和组之间是车道；一两台吊车跨在一组上"""
    x0, y0, x1, y1 = cell(0, 0); z = Z + .001; n = 8; px = (x1 - x0 - .06) / n
    for g in range(5):
        Y = y0 + .070 + g * .105
        if g < 4 or True: flat(m, 'line', x0 + .03, Y - .0525 - .003, x1 - .03, Y - .0525 + .003, z + .0004)
        for a in range(n):
            if (g * 5 + a * 3) % 17 == 4: continue
            for s in (0, 1):
                h = max(1, min(4, round((1.4, 2.4, 3.0, 3.0, 3.2)[g] + 1.1 * math.sin(a * .8 + g * 2.1) + r.uniform(-.6, .6)))); c = r.choices(('blue', 'sky', 'navy', 'white', 'grey'), (3.4, 3.2, 1, 5, .8))[0]
                for q in range(h):
                    if r.random() < .45: c = r.choices(('blue', 'sky', 'navy', 'white', 'grey', 'yel'), (3.4, 3.2, 1, 5, .8, .8))[0]
                    m.box(c, x0 + .03 + (a + .5) * px, Y + (s - .5) * .0245, z + q * .0215, px * .90, .0230, .0205)
    for X, g, s in ((.150, 1, 1), (.385, 2, -1), (.170, 4, 1)): gantry(m, x0 + X, y0 + .070 + g * .105, s)
    for X, k in ((.10, 'blue'), (.29, 'white'), (.44, 'blue')): truck(m, x0 + X, y0 + .024, 0, k)
def gantry(m, x, y, s):
    """黄色门式吊车：四条腿，顶上两根大梁，吊着一只箱子"""
    z = Z + .001; W, E, h = .076, .034, .165
    for a in (-1, 1):
        for b in (-1, 1): m.box('yel', x + a * W, y + b * E, z, .015, .013, h)
        m.box('yel', x + a * W, y, z, .017, 2 * E + .03, .015); m.box('yel', x + a * W, y, z + h - .012, .015, 2 * E, .012)
    for b in (-1, 1): m.box('yel', x, y + b * E, z + h, 2 * W + .05, .014, .016)
    X = x + s * .02; m.box('white', X, y, z + h + .012, .034, 2 * E + .016, .014); m.box('low', X, y, z + .098, .006, .006, h - .09); m.box('sky', X, y, z + .078, .052, .023, .021)
def truck(m, x, y, a, k='white'):
    """厢式卡车：深色底盘，长货厢，前面矮一截的车头"""
    c, s = math.cos(a), math.sin(a); z = Z + .003; m.box('low', x, y, z, .064, .020, .006, a); m.box(k, x - .009 * c, y - .009 * s, z + .006, .044, .023, .025, a); m.box('white', x + .0245 * c, y + .0245 * s, z + .005, .015, .021, .018, a); m.box('win', x + .0305 * c, y + .0305 * s, z + .013, .004, .017, .008, a)
def camp(m, r, x0, y0, x1, y1):
    """卡车营地：草地上白色厢式卡车围成一圈，中间三四顶小帐篷"""
    flat(m, 'grass', x0, y0, x1, y1, Z + .0024); cx, cy, A, B = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - .034, (y1 - y0) / 2 - .032
    for _ in range(26): u, v, f = r.uniform(x0 + .03, x1 - .03), r.uniform(y0 + .03, y1 - .03), r.uniform(.5, 1.2); m.prism(r.choice(('grassb', 'grassb', 'dirt')), [(u + a * .024 * f, v + b * .012 * f) for a, b in ((-1, -.4), (0, -1), (1, -.3), (.7, .8), (-.6, .9))], Z, Z + .0032)
    n = 12
    for i in range(n):
        t = 2 * math.pi * (i + .2) / n; c, s = math.cos(t), math.sin(t); p = lambda v: math.copysign(abs(v) ** .72, v); X, Y = cx + A * p(c), cy + B * p(s); e = t + .02; X2, Y2 = cx + A * p(math.cos(e)), cy + B * p(math.sin(e))
        if i != 8: truck(m, X, Y, math.atan2(Y2 - Y, X2 - X) + r.uniform(-.05, .05), 'white' if r.random() < .82 else 'grey')
    for u, v, k in ((-.050, .012, 'sky'), (.034, .030, 'red'), (.000, -.030, 'sky'), (.058, -.018, 'red')): X, Y = cx + u, cy + v; m.prism(k, poly(6, .021, .3, X, Y), Z, Z + .011, .85); m.prism(k, poly(6, .018, .3, X, Y), Z + .011, Z + .024, .15)
    for a, b, k in ((-.020, .052, 'white'), (.012, .056, 'red'), (.030, .058, 'blue')): m.box(k, cx + a, cy + b, Z + .010, .014, .004, .013)
def umbrellas(m, P):
    for x, y in P: m.box('low', x, y, Z, .004, .004, .014); m.prism('umb', poly(8, .0125, .2, x, y), Z + .013, Z + .022, .12)
def zebra(m, x, y, w, d, along):
    """斑马线，官方图路口很显眼"""
    n = max(2, round((w if along == 'x' else d) / .0150))
    for i in range(n):
        if along == 'x': flat(m, 'line', x - w / 2 + (i + .22) * w / n, y - d / 2, x - w / 2 + (i + .78) * w / n, y + d / 2, Z + .0016)
        else: flat(m, 'line', x - w / 2, y - d / 2 + (i + .22) * d / n, x + w / 2, y - d / 2 + (i + .78) * d / n, Z + .0016)

def build(m):
    r = random.Random(56)
    for i in range(4):
        for j in range(3): deck(m, r, i, j, 'port' if (i, j) == (0, 0) else 'street')
    bx(m, 'low', -.93, -.74, .93, .76, -.3, .40); lift(m, -.235, cell(1, 0)[1]); lift(m, .70, cell(3, 0)[1])
    # 街区的边界：两条南北大街在 x=0 和 x=.475，让得宽；东西街南侧让得宽，不被前面的楼挡住
    G = {0: (.028, .032), 1: (.032, .058), 2: (.058, .060), 3: (.060, .030)}; V = {0: (.034, .052), 1: (.030, .052), 2: (.030, .030)}
    B = lambda i, j: (cell(i, j)[0] + G[i][0], cell(i, j)[1] + V[j][0], cell(i, j)[2] - G[i][1], cell(i, j)[3] - V[j][1])
    def quads(i, j, nx, ny, st=.036):
        x0, y0, x1, y1 = B(i, j); w, d = (x1 - x0 - st * (nx - 1)) / nx, (y1 - y0 - st * (ny - 1)) / ny; return [[(x0 + a * (w + st), y0 + b * (d + st), x0 + a * (w + st) + w, y0 + b * (d + st) + d) for b in range(ny)] for a in range(nx)]
    # 西边两列、西北角：高楼从裙房上立起来
    q = quads(0, 2, 2, 2); podium(m, r, q[0][1], .080, 'wall', (.34, .56, .088, .095, .62, 'wall', 'step'), (.80, .42, .056, .105, .47, 'sage', 'slab')); podium(m, r, q[1][1], .095, 'wall', (.44, .52, .108, .100, .75, 'wall', 'crown')); podium(m, r, q[0][0], .070, 'wallb', (.27, .58, .078, .088, .53, 'sage', 'slab'), (.76, .42, .060, .072, .42, 'wall', 'pair')); court(m, r, *q[1][0], .115)
    q = quads(1, 2, 2, 2); podium(m, r, q[0][1], .080, 'wallb', (.45, .55, .096, .090, .57, 'wallc', 'step')); podium(m, r, q[1][1], .085, 'wall', (.33, .58, .074, .096, .50, 'wall', 'band'), (.80, .46, .054, .090, .38, 'wallb', 'slab')); bars(m, r, *q[0][0], .115); grand(m, r, *q[1][0], .125, 'wall', 'rib', 'E')
    q = quads(0, 1, 2, 2); podium(m, r, q[0][1], .075, 'wall', (.38, .55, .092, .095, .56, 'wall', 'pair')); grand(m, r, *q[1][1], .125, 'wall', 'rib', 'T'); court(m, r, *q[0][0], .085, .13); bars(m, r, *q[1][0], .076, .13)
    q = quads(1, 1, 2, 2); podium(m, r, q[0][1], .080, 'wall', (.45, .60, .084, .084, .45, 'wallb', 'step')); court(m, r, *q[0][0], .082, .13); c = q[1][1]; court(m, r, c[0], c[1] + .055, c[2], c[3], .072); c = q[1][0]; spires(m, (c[0] + c[2]) / 2 + .015, c[1] + .118)
    # 中东部：六七层的石头街屋，往东渐矮
    q = quads(2, 2, 2, 2); court(m, r, *q[0][1], .125); grand(m, r, *q[1][1], .125, 'wall', 'rib', 'T'); bars(m, r, *q[0][0], .10); court(m, r, *q[1][0], .095)
    q = quads(3, 2, 2, 2); court(m, r, *q[0][1], .10); bars(m, r, *q[1][1], .09); grand(m, r, *q[0][0], .105, 'wallb', 'grid', 'H'); court(m, r, *q[1][0], .08)
    q = quads(2, 1, 2, 2); bars(m, r, *q[0][1], .09); court(m, r, *q[1][1], .09); grand(m, r, *q[0][0], .085, 'wall', 'loggia', 'H'); court(m, r, *q[1][0], .072)
    q = quads(3, 1, 2, 2); court(m, r, *q[0][1], .085); court(m, r, *q[1][1], .075); bars(m, r, *q[0][0], .068); grand(m, r, *q[1][0], .080, 'wall', 'arch', 'E')
    q = quads(1, 0, 2, 2); bars(m, r, *q[0][1], .074, .13); court(m, r, *q[1][1], .09, .13); grand(m, r, *q[0][0], .092, 'wall', 'loggia', 'T'); court(m, r, *q[1][0], .085, .04)
    # 法院和广场：整块都空着
    x0, y0, x1, y1 = cell(2, 0); bx(m, 'plaza', x0 + .030, y0 + .014, x1 - .030, y1 - .040, Z, .004)
    for a in range(1, 6): flat(m, 'plazb', x0 + .03 + a * .068, y0 + .016, x0 + .03 + a * .068 + .0045, y1 - .30, Z + .0044)
    for b in range(3): flat(m, 'plazb', x0 + .032, y0 + .055 + b * .062, x1 - .032, y0 + .055 + b * .062 + .0045, Z + .0045)
    for u, v, a, b in ((.345, .105, .040, .017), (.225, .140, .034, .012), (.385, .170, .022, .012), (.130, .060, .030, .010)): G = [r.uniform(.6, 1.15) for k in range(14)]; g = lambda q: (lambda i, f: G[i % 14] + (G[(i + 1) % 14] - G[i % 14]) * (.5 - .5 * math.cos(math.pi * f)))(int(q), q - int(q)); m.prism('wet', [(x0 + u + a * g(k / 6) * math.cos(k / 6 * .4488), y0 + v + b * g(k / 6) * math.sin(k / 6 * .4488)) for k in range(84)], Z, Z + .0042)          # 推到跟前要看：水洼贴着地、边是圆的，取随机数的次数没变
    lawcourt(m, x0 + .222, -.402)
    for u in (.05, .11, .30, .36): m.box('trim', x0 + u + .02, y0 + .032, Z, .042, .013, .011)
    port(m, r)
    x0, y0, x1, y1 = cell(3, 0); camp(m, r, x0 + .085, y0 + .012, x1 - .012, y0 + .292); court(m, r, x0 + .060, y1 - .165, x0 + .235, y1 - .052, .060); court(m, r, x0 + .275, y1 - .160, x1 - .030, y1 - .052, .045)
    umbrellas(m, [(-.050, -.61 + k * .031) for k in range(4)] + [(.042, -.085 + k * .031) for k in range(3)] + [(.412 - k * .031, -.735) for k in range(3)])
    # 路口的斑马线、大街中线
    for X in (0, .475):
        for s in (-1, 1):
            for Y in (-.296, -.234, .224, .286): zebra(m, X + s * .030, Y, .044, .026, 'x')
        for k in range(26):
            Y = -.73 + k * .058
            if min(abs(Y + .26), abs(Y - .26)) > .06: flat(m, 'line', X + .024, Y, X + .032, Y + .03, Z + .0016); flat(m, 'line', X - .032, Y, X - .024, Y + .03, Z + .0016)

"""龙门：临水的一丛摩天楼。照官方正面图搭：最高那座顶上往外撇、带矮翼；两侧有双尖塔、斜切顶、收分的老楼、六边形玻璃楼；楼脚是码头、吊车、货栈；西北角几对巨大的斜支柱托着平桥。"""
from citykit import *
MAT = {'roof': ('#1a1d3c', .7, 0), 'wall': ('#56649c', .55, 0), 'pale': ('#8f9cc4', .6, 0), 'dark': ('#2a3060', .5, 0), 'deck': ('#6e7390', .8, 0), 'quay': ('#2c3050', .85, 0), 'lake': ('#263458', .14, 0), 'strut': ('#a08a7a', .8, 0), 'crane': ('#8a4a52', .7, 0),
       'win': ('#ffd9a0', .7, 1.5), 'cyan': ('#6fd0f0', .7, 1.7), 'mag': ('#e070d8', .7, 1.9), 'vio': ('#9a86f4', .7, 1.7), 'refl': ('#6a62c8', .3, .35), 'refm': ('#b060b0', .3, .4)}

def windows(m, r, x, y, w, d, z, h, k=None, dens=.5):
    """南墙和东墙上的窗：一格格横排，有的层亮有的层不亮"""
    n = max(3, round(w / .021)); fl = max(3, int(h / .034))
    for i in range(fl):
        if r.random() > dens: continue
        a = r.randint(0, n - 1); b = min(n, a + r.randint(1, 3)); X = x - w / 2 + (a + b) / 2 * w / n; m.box(k or ('win' if r.random() < .6 else 'cyan' if r.random() < .6 else 'vio'), X, y - d / 2 - .003, z + (i + .4) * h / fl, (b - a) * w / n * .8, .006, .013)
def fins(m, k, x, y, w, d, z, h, n):
    for i in range(n): m.box(k, x - w / 2 + (i + .5) * w / n, y - d / 2 - .006, z, w / n * .34, .014, h)

def tower(m, r, x, y, w, d, h, kind=None):
    z = .12; kind = kind or r.choice(['slab', 'slab', 'step', 'cut', 'fin', 'hex']); k = r.choice(['wall', 'wall', 'pale', 'dark'])
    if kind == 'step':                                                                      # 老式收分的楼
        for a, b, c in ((1, 0, .55), (.78, .55, .82), (.52, .82, .95), (.26, .95, 1.06)): m.box(k, x, y, z + b * h, w * a, d * a, (c - b) * h)
        windows(m, r, x, y, w, d, z, h * .55)
    elif kind == 'cut':                                                                     # 斜切顶
        m.box(k, x, y, z, w, d, h * .86); W, D = w / 2, d / 2; t = z + h * .86; m.add(k, [(x - W, y - D, t), (x + W, y - D, t), (x + W, y + D, t), (x - W, y + D, t), (x - W, y - D, t + h * .18), (x - W, y + D, t + h * .18)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]); windows(m, r, x, y, w, d, z, h * .86)
    elif kind == 'hex': m.prism(k, poly(6, w * .62, .3, x, y), z, z + h * .8); m.prism('dark', poly(6, w * .52, .3, x, y), z + h * .8, z + h * .84); windows(m, r, x, y, w * .7, w * 1.0, z, h * .8)
    else:
        m.box(k, x, y, z, w, d, h); m.box('dark', x, y, z + h, w * .62, d * .62, .03)
        if kind == 'fin': fins(m, 'pale' if k != 'pale' else 'wall', x, y, w, d, z, h * .97, max(3, round(w / .032)))
        windows(m, r, x, y, w, d, z, h, dens=.34 if kind == 'fin' else .46)
    if r.random() < .30: m.box(r.choice(['mag', 'cyan', 'vio']), x + r.choice((-1, 1)) * w * .42, y - d / 2 - .010, z + h * r.uniform(.25, .5), .018, .012, h * r.uniform(.22, .42))          # 竖招牌
    if h > .55 and r.random() < .5: m.box('dark', x, y, z + h, .014, .014, .13)

def build(m):
    r = random.Random(21); B = [(-1.06, -.12), (-.84, -.36), (-.80, -.47), (.52, -.50), (.60, -.40), (.98, -.30), (1.10, -.02), (.98, .40), (.60, .66), (.10, .76), (-.46, .72), (-.94, .44)]
    q = [(t, 1 + .07 * math.sin(t * 3 + 1) + .05 * math.sin(t * 7.3) + .025 * math.sin(t * 17 + 2)) for t in [math.pi + i * math.pi / 60 for i in range(61)]]; m.prism('lake', [(1.17 * k * math.cos(t), -.14 + .72 * k * math.sin(t) * (1 - .10 * math.cos(t))) for t, k in q] + [(.9, .1), (-.9, .1)], -.10, .012); m.prism('quay', B, -.3, .06); m.prism('quay', [(x * .93, y * .90 + .01) for x, y in B], .06, .12)
    for i, (X, w, l) in enumerate(((-.62, .10, .15), (-.22, .07, .11), (.10, .13, .13), (.44, .08, .17), (.80, .12, .14))): m.box('quay', X, -.50 - l / 2 + (.10 if X > .6 else 0), -.1, w, l + .06, .15); m.box('deck', X, -.50 - l / 2 + (.10 if X > .6 else 0), .05, w * .7, l, .008)          # 伸进水里的栈桥
    # 主楼：直上直下，顶上往外撇成平台，右边贴一条矮翼
    x, y = .05, .10; m.box('wall', x, y, .12, .22, .20, 1.02); fins(m, 'dark', x, y, .22, .20, .12, .98, 5); m.prism('pale', [(x - .11, y - .10), (x + .11, y - .10), (x + .11, y + .10), (x - .11, y + .10)], 1.14, 1.26, 1.34); m.box('roof', x, y, 1.26, .30, .275, .022); m.box('pale', x - .145, y + .01, .12, .075, .17, .80); m.box('dark', x + .15, y + .02, .12, .06, .15, .62)
    m.box('mag', x - .045, y - .143, 1.175, .085, .012, .040); m.box('cyan', x + .02, y - .112, .52, .13, .010, .10); m.box('vio', x + .02, y - .112, .34, .12, .010, .035); m.box('mag', x + .172, y - .062, .40, .020, .014, .26); windows(m, r, x, y, .20, .222, .2, .9, 'win', .45)
    # 走近了才看得见的：主楼南面、东面再分细一层竖肋、横缝，外撇的檐底加一排托架，灯标加框。另开一个随机数，原来那个的次数不变；楼顶那一面什么都不加
    r2 = random.Random(77)
    for i in range(23): m.box('dark', x - .11 + (i + .5) * .22 / 23, y - .1015, .12, .0022, .003, 1.0)
    for i in range(20): m.box('dark', x + .1115, y - .10 + (i + .5) * .20 / 20, .12, .003, .0022, 1.0)
    for i in range(30): z = .16 + i * .033; m.box('pale', x, y - .1012, z, .22, .0026, .0022)
    for i in range(70): m.box(r2.choice(['win', 'win', 'cyan', 'dark', 'dark']), x - .105 + r2.randrange(23) * .22 / 23 + .0048, y - .1022, .17 + r2.randrange(28) * .033, .0058, .0016, .012)
    for i in range(13): m.box('wall', x - .13 + i * .26 / 12, y - .137, 1.246, .004, .010, .013)
    for q in (0, 1): m.box('dark', x - .045, y - .146, 1.170 + q * .048, .093, .010, .0025)
    # 两座尖塔、右边一组斜顶
    for tx, ty, h in ((-.30, .30, .86), (-.42, .24, .62)): tower(m, r, tx, ty, .15, .13, h, 'step'); m.box('pale', tx - .018, ty, .12 + h, .012, .012, .22); m.box('pale', tx + .020, ty, .12 + h, .010, .010, .17)
    for tx, ty, w, h in ((.60, .30, .17, .74), (.76, .22, .15, .62), (.68, .06, .15, .50), (.36, .34, .17, .70), (-.70, .22, .16, .60), (-.12, .40, .13, .74)): tower(m, r, tx, ty, w, w * .86, h, 'cut' if tx > .5 else None)
    # 其余的楼沿街道排，越靠水越矮
    done = [(x, y, .20), (-.30, .30, .1), (-.42, .24, .1), (.60, .30, .1), (.76, .22, .1), (.68, .06, .1), (.36, .34, .1), (-.70, .22, .1), (-.12, .40, .1)]
    for j, gy in enumerate((.56, .42, .27, .12, -.04, -.18)):
        for i in range(16):
            gx = -.88 + i * .118 + (.05 if j % 2 else 0) + r.uniform(-.012, .012); q = r.uniform(.075, .105)
            if not inside((gx / .90, gy / .90), B) or any(abs(gx - a) < b + q * .30 and abs(gy - c) < b * .9 + .03 for a, c, b in done): continue
            c = math.exp(-((gx - .05) / .52) ** 2) * math.exp(-((gy - .26) / .30) ** 2); h = .12 + c * r.uniform(.28, .70) if r.random() < .85 else .10 + c * .2; tower(m, r, gx, gy, q, q * r.uniform(.8, 1.05), h)
    # 码头：货栈、吊车、集装箱、斜支柱
    for i in range(13): X = -.60 + i * .098; w = r.uniform(.06, .10); m.box(r.choice(['deck', 'dark', 'wall']), X, -.33 + r.uniform(-.02, .02), .12, w, .075, r.uniform(.04, .10)); m.box(r.choice(['win', 'win', 'cyan', 'mag']), X, -.373, .135, w * .7, .008, .016)
    for i in range(22): m.box(r.choice(['crane', 'deck', 'wall', 'dark']), -.52 + (i % 11) * .10 + r.uniform(-.01, .01), -.44 + (i // 11) * .035, .12, .055, .020, r.choice([.02, .04]))
    for X, s in ((-.46, 1), (.18, 1), (.66, -1)):
        for a in (-.035, .035): m.beam('crane', (X + a, -.45, .12), (X, -.45, .40), .020, .02)
        m.beam('crane', (X - .10 * s, -.45, .36), (X + .26 * s, -.52, .46), .020, .022); m.box('win', X + .25 * s, -.52, .475, .018, .018, .018)
    # 楼前横过去的平桥，和西边托着它的几对巨大斜柱
    D = [(-1.34, .30), (-1.02, .06), (-.72, -.13), (-.30, -.235), (.20, -.25), (.64, -.19), (1.0, -.02), (1.30, .20)]
    Zb = [.02, .14, .205, .205, .205, .205, .15, .02]
    for (p, a), (q, b) in zip(zip(D, Zb), list(zip(D, Zb))[1:]):
        m.beam('deck', (*p, a), (*q, b), .050, .018)
        for t in range(1, 6): t /= 6; m.box('win', p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - .02, a + (b - a) * t + .018, .012, .008, .010)
    for i, (X, Y) in enumerate(D[1:-1]): m.box('deck', X, Y, -.1, .030, .030, .31)
    for X, Y, h in ((-1.02, .34, .50), (-.84, .52, .62)):
        for dx, dy in ((-.13, -.04), (.13, -.04), (0, .10)): m.beam('strut', (X + dx, Y + dy, -.12), (X + dx * .22, Y + dy * .22, h), .066, .05)
        for q, (R, t) in enumerate(((.085, .030), (.115, .022), (.095, .018))): m.prism('strut', poly(9, R, 0, X, Y), h + .03 + q * .032, h + .03 + q * .032 + t, 1.12)
    # 水面上楼光的倒影，一条条竖的
    for i in range(34): X = r.gauss(.05, .42); L = r.uniform(.05, .16); abs(X) < .86 and m.box(r.choice(['refl', 'refl', 'refm', 'win']) if r.random() < .92 else 'cyan', X, -.66 - L * .5 + .05 * r.random(), .013, r.uniform(.010, .022), L, .002)
    for X, Y in ((-.42, -.70), (.28, -.72)): m.box('dark', X, Y, .012, .11, .030, .022); m.box('win', X - .02, Y, .034, .04, .018, .012)

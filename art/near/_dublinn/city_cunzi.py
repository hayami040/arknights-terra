"""伦蒂尼姆郊外的村子，只有几间屋：一长排米黄石头房、陡屋顶、烟囱、草垛、木栅栏。照 Avg_bg_34_g1_victoriavillage.png，屋顶参考《大地巡旅》2 章 12 页的素描。半径 1 在成品里约 100 像素"""
from citykit import *
MAT = {'wall': ('#a88f70', .8, 0), 'white': ('#c9c3b2', .8, 0), 'roof': ('#4a453d', .85, 0), 'moss': ('#5a6036', .9, 0), 'stack': ('#8a6f55', .8, 0), 'hay': ('#a48746', .95, 0), 'wood': ('#4a3b2c', .9, 0), 'glow': ('#ffc446', .7, 1.8), 'hedge': ('#27351f', .95, 0)}


def gable(m, x, y, z, w, d, h, a, k='roof'):
    """双坡顶：屋脊顺着宽边"""
    c, s = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + c * X - s * Y, y + s * X + c * Y, Z); W, D = w / 2 + .015, d / 2 + .025; m.add(k, [T(-W, -D, z), T(W, -D, z), T(W, D, z), T(-W, D, z), T(-W, 0, z + h), T(W, 0, z + h)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)])


def house(m, x, y, w, d, h, a, k='wall', r='roof', win=2, lit=0):
    m.box(k, x, y, -.3, w, d, .3 + h, a); gable(m, x, y, h, w, d, .15, a, r); c, s = math.cos(a), math.sin(a)
    for e in ((-1, 1) if w > .23 else (1,)): X = e * (w / 2 - .035); m.box('stack', x + c * X, y + s * X, h + .05, .045, .055, .17, a)
    for i in range(win): X = (i - (win - 1) / 2) * w / win; Y = -d / 2 - .004; m.box('glow' if i < lit else 'wood', x + c * X - s * Y, y + s * X + c * Y, h * .42, .040, .010, .05, a)


def build(m):
    r = random.Random(3)
    for i in range(6): x = -.62 + i * .205; y = .20 + .045 * i - .012 * i * i; house(m, x, y, .205, .17, .15 + .015 * (i % 2), .10 - .05 * i, 'white' if i == 1 else 'wall', 'moss' if i in (3, 4) else 'roof', 2, (1, 0, 2, 0, 1, 0)[i])
    for x, y, a, w, l in ((-.72, -.22, .5, .24, 1), (.60, -.16, -.45, .26, 0), (.12, -.52, .12, .25, 1), (-.28, .66, .2, .23, 0), (.42, .60, -.2, .24, 1), (-.30, -.62, .3, .18, 0)): house(m, x, y, w, .165, .13, a, 'wall', 'roof', 2, l)
    for x, y, s in ((-.42, -.24, .085), (.33, -.24, .075), (.80, .22, .08), (-.86, .30, .075)): m.prism('hay', poly(9, s, 0, x, y), -.2, s * .7, .86); m.prism('hay', poly(9, s * .86, 0, x, y), s * .7, s * 1.35, .3)
    for p, q in (((-.95, .02), (-.52, -.06)), ((-.52, -.06), (-.50, -.42)), ((.40, -.40), (.86, -.36)), ((.86, -.36), (.92, .02)), ((-.06, .44), (.72, .36))): m.beam('hedge', (*p, -.05), (*q, -.05), .05, .10)
    for _ in range(15):
        a, q = r.uniform(0, 6.28), r.uniform(.62, 1.0); x, y = q * math.cos(a), q * .8 * math.sin(a); s = r.uniform(.05, .085); m.prism('hedge', poly(7, s, r.random(), x, y), 0, s * 1.3, .9); m.prism('hedge', poly(7, s * .9, r.random(), x, y), s * 1.3, s * 2.1, .35)

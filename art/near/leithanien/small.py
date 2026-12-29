"""主笔自己搭的小地方共用的造型：双坡屋、尖塔、钟楼、树。只给 utica、fels、cun1～cun4 用"""
import math
from citykit import M, poly, inside


def gable(m, wall, roof, x, y, w, d, h, rh, a=0, z=-.25, eave=.12):
    """双坡顶的屋，屋脊沿 w；h 是檐口离地的高，rh 是屋顶高"""
    m.box(wall, x, y, z, w, d, h - z, a); ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D = w * (.5 + eave * .4), d * (.5 + eave); q = h - rh * eave * 1.2
    m.add(roof, [T(-W, -D, q), T(W, -D, q), T(W, D, q), T(-W, D, q), T(-W, 0, h + rh), T(W, 0, h + rh)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 2, 1, 0)]); W = w / 2; D = d / 2; m.add(wall, [T(-W, -D, h), T(-W, D, h), T(-W, 0, h + rh * .93), T(W, -D, h), T(W, D, h), T(W, 0, h + rh * .93)], [(1, 0, 2), (3, 4, 5)])


def cone(m, k, x, y, r, z0, z1, n=8, a=.39, r1=.0):
    m.prism(k, poly(n, r, a, x, y), z0, z1, max(r1 / r, .02))


def belfry(m, wall, roof, dark, x, y, w, h, tip, glow=None):
    """尖顶钟楼：方身、透空的钟室、尖顶、四角小尖"""
    m.box(wall, x, y, -.25, w, w, h + .25, 0, .94); m.box(wall, x, y, h, w * 1.14, w * 1.14, w * .14); c = h + w * .14; bh = w * .9; m.box(dark, x, y, c, w * .5, w * .5, bh)
    for i in (-1, 1):
        for j in (-1, 1): m.box(wall, x + i * w * .39, y + j * w * .39, c, w * .20, w * .20, bh); cone(m, roof, x + i * w * .50, y + j * w * .50, w * .12, c + bh, c + bh + tip * .34, 4, math.pi / 4)
    m.box(wall, x, y, c + bh, w * 1.10, w * 1.10, w * .12); cone(m, roof, x, y, w * .66, c + bh + w * .12, c + bh + tip, 4 if w > .06 else 6, math.pi / 4)
    if glow: m.box(glow, x, y - w * .27, c + bh * .2, w * .16, .008, bh * .5)


def tree(m, k, x, y, s, n=6, a=0, pine=False):
    if pine: m.prism(k, poly(n, s * .8, a, x, y), -.15, s * 2.6, .05)
    else: m.prism(k, poly(n, s * .8, a, x, y), -.15, s * .7, 1.25); m.prism(k, poly(n, s, a, x, y), s * .7, s * 1.5, .45)


def village(m, seed, big=(0, .10), turn=0.):
    """林间空地上的几间木屋：一座三角形大木屋顶当头，矮屋、棚子、木栅栏、原木堆。照 Avg_bg_bg_ltstrongpoint.png"""
    import random
    r = random.Random(seed); ca, sa = math.cos(turn), math.sin(turn); R = lambda x, y: (x * ca - y * sa, x * sa + y * ca); bx, by = R(*big)
    gable(m, 'wood', 'roof', bx, by, .50, .40, .16, .56, turn + math.pi / 2 + .05); m.box('win', bx + .01, by - .262, .30, .055, .012, .075, turn); m.box('win', bx - .07, by - .262, .07, .05, .012, .06, turn); m.box('win', bx + .10, by - .262, .07, .05, .012, .06, turn); m.box('stone', bx + .17, by + .10, .2, .065, .065, .50, turn)
    gable(m, 'wood', 'roof2', *R(big[0] - .44, big[1] + .02), .40, .28, .12, .13, turn); gable(m, 'wood', 'roof', *R(big[0] + .47, big[1] - .02), .42, .30, .13, .16, turn + .1)
    for x, y, w, d, a in ((-.52, -.36, .28, .20, .2), (.42, -.44, .30, .20, -.15), (-.05, .60, .34, .22, .1), (.58, .42, .24, .18, 1.5)): gable(m, 'wood', r.choice(['roof', 'roof2']), *R(x, y), w, d, .10, .13, turn + a); q = R(x, y - d * .54); r.random() < .6 and m.box('win', *q, .045, .04, .012, .045, turn + a)
    for i in range(15): a = math.pi * (1.06 + i * .058); x, y = .80 * math.cos(a), .74 * math.sin(a); abs(x) > .13 and m.box('log', x, y, -.1, .024, .024, .20)
    for i in range(5): m.beam('log', (*R(-.16 + i * .008, -.30 - i * .034), .012), (*R(.14 + i * .008, -.33 - i * .034), .012), .034, .034)
    for i in range(3): m.beam('log', (*R(-.15, -.315 - i * .034), .046), (*R(.15, -.345 - i * .034), .046), .034, .034)
VMAT = {'wood': ('#5c4a44', .85, 0), 'roof': ('#8b7a78', .85, 0), 'roof2': ('#6f6066', .85, 0), 'stone': ('#8a7a78', .9, 0), 'log': ('#b08e74', .9, .02), 'win': ('#e8b070', .7, 1.8)}

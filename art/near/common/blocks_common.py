"""试取景用的粗体块：还没搭城的时候先占位。nation.json 里每座城可以写 "block"：round 圆城、grid 方格新城、castle 高墙堡、tower 一簇高楼、spread 散开的矮房。不写就是 round。
只看城的大小、位置和谁是主角，不是成品。"""
import math, random
from citykit import poly, inside


def houses(m, r, pts, n, z, s, h, k='wall'):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    for _ in range(n):
        p = (r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys)))
        if inside(p, pts): m.box(k, *p, z, s * r.uniform(.6, 1.6), s * r.uniform(.6, 1.6), h * r.uniform(.4, 1.6))


def build(m, n, q):
    r = random.Random(sum(map(ord, n))); kind = q.get('block', 'round'); wall, deep, glow = q.get('pal', ('#a39a8c', '#38342f', '#ffbe72'))
    if kind == 'grid':
        o = [(-.95, -.8), (.95, -.8), (.95, .8), (-.95, .8)]; m.prism('deep', o, -.3, .06)
        for i in range(6):
            for j in range(5): x, y = -.78 + i * .312, -.62 + j * .31; h = .08 + .34 * math.exp(-(x * x + y * y) * 2.4) * r.uniform(.5, 1.4); m.box('wall', x, y, .06, .22, .2, h); m.box('glow', x, y - .104, .06 + h * .4, .12, .01, h * .16)
    elif kind == 'castle': o = poly(6, .8, .2); m.prism('deep', o, -.3, .08); m.wall('wall', o, 0, .3, .10); [m.prism('wall', poly(8, .11, 0, x * .98, y * .98), 0, .44) for x, y in o]; m.box('wall', 0, .1, .08, .5, .36, .42); m.box('wall', 0, .16, .5, .22, .22, .34); m.prism('wall', poly(4, .17, .785, 0, .16), .84, 1.06, .05); houses(m, r, poly(6, .66, .2), 90, .08, .06, .08); houses(m, r, poly(6, .62, .2), 26, .1, .02, .07, 'glow')
    elif kind == 'tower': o = poly(9, .9); m.prism('deep', o, -.3, .06); [m.box('wall', x, y, .06, w_, w_, (.12 + math.exp(-(x * x + y * y) * 5) * .8) * r.uniform(.6, 1.2)) for x, y, w_ in ((r.gauss(0, .36), r.gauss(0, .3), r.uniform(.06, .12)) for _ in range(120)) if x * x + y * y < .7]; houses(m, r, poly(9, .8), 40, .1, .02, .12, 'glow')
    elif kind == 'spread': houses(m, r, poly(12, .95), 150, -.05, .07, .14); houses(m, r, poly(12, .9), 26, .03, .02, .07, 'glow')
    else: o = poly(12, .95); m.prism('deep', o, -.3, .05); m.wall('wall', o, 0, .13, .06); m.wall('wall', poly(12, .5), 0, .18, .08); m.prism('wall', poly(10, .26), 0, .34, .9); m.box('wall', 0, 0, .3, .2, .2, .42, .4, .8); houses(m, r, poly(12, .86), 320, .05, .05, .07); houses(m, r, poly(12, .86), 60, .06, .016, .07, 'glow')
    return {'wall': (wall, .7, 0), 'deep': (deep, .8, 0), 'glow': (glow, .7, 2.2)}

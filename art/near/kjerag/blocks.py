"""试取景和占位用的粗体块。每个函数一座城，半径 1"""
import math, random
from citykit import M, poly, inside
PAL = dict(shengshan=('#a98a62', '#4a4038', '#ffce7a'), huxin=('#e6ebf2', '#5b7086', '#ffbe72'), tulikam=('#7a4a30', '#3c2c24', '#ffbe72'), hubian=('#8b6a55', '#3c3430', '#ffbe72'), gudi=('#8a4a30', '#3a2c26', '#ffbe72'), kuangqu=('#5d6068', '#2f3238', '#ffbe72'))


def gable(m, x, y, z, w, d, h, a=0, wall='wall', top='snow'):
    m.box(wall, x, y, z, w, d, h, a); ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D, e, r = w * .58, d * .62, z + h, h * .75
    m.add(top, [T(-W, -D, e), T(W, -D, e), T(W, D, e), T(-W, D, e), T(-W, 0, e + r), T(W, 0, e + r)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)])


def village(m, r, pts, n, s, h, a=0, z=0):
    P = []; xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    for _ in range(n * 14):
        if len(P) >= n: break
        p = (r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys)))
        if inside(p, pts) and all(math.hypot(p[0] - q[0], (p[1] - q[1]) * 1.2) > s * 1.7 for q in P): P.append(p); k = r.choice((.8, 1, 1.25)); gable(m, *p, z - .05, s * 1.35 * k, s * k, h * k + .05, a + r.choice((0, 0, 0, 1.57)))


def shengshan(m):
    r = random.Random(1); m.prism('deep', [(-.95, -.62), (.95, -.62), (.95, .2), (-.95, .2)], -.4, .02); m.prism('snow', [(-.93, -.6), (.93, -.6), (.93, .2), (-.93, .2)], .02, .03)
    m.box('deep', 0, -.02, 0, .95, .34, .16); m.box('snow', 0, -.02, .16, .95, .34, .01)
    for i in range(12): m.box('wall', 0, -.42 + i * .035, 0, .24, .04, .03 + i * .022)
    m.prism('wall', poly(6, .2), .3, .3); s = [(-.075, .3), (.075, .3), (.13, .46), (.10, .78), (-.10, .78), (-.13, .46)]; m.add('glow', [(x, y, z) for y in (.02, .07) for x, z in s], [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)])
    for x in (-.68, .68): gable(m, x, -.22, .02, .42, .3, .14)
    m.prism('deep', [(-.6, .2), (.6, .2), (.55, .75), (-.55, .75)], -.3, .34); m.box('wall', 0, .48, .34, .42, .3, .12); m.roof('snow', 0, .48, .46, .56, .44, .08, 0, .6, 0); m.box('wall', 0, .48, .5, .26, .18, .1); m.roof('snow', 0, .48, .6, .42, .3, .1, 0, .3, 0); m.prism('wall', poly(8, .05, 0, 0, .48), .68, .8); m.prism('snow', poly(8, .07, 0, 0, .48), .8, .88, .1)
    for x in (-.45, -.3, .3, .45): m.box('wall', x, .26, .34, .05, .05, .1); m.box('deep', x, .26, .44, .05, .05, .08, 0, .5)
def huxin(m):
    r = random.Random(2); o = [(q[0] * (.86 + .14 * math.sin(i * 2.1)), q[1] * (.80 + .16 * math.cos(i * 1.7))) for i, q in enumerate(poly(18, 1))]; m.prism('snow', o, -.3, .06, .92); m.prism('snow', poly(12, .5, 0, .1, .3), .05, .26, .7); m.box('wall', .1, .1, .1, .6, .34, .2); m.box('deep', .1, .3, .28, .34, .34, .12)
    for i in range(5): m.box('snow', .1, -.1 - i * .05, .06, .24, .05, .2 - i * .04)
    m.prism('deep', poly(8, .15, 0, .1, .3), .4, 1.15, .62); m.prism('deep', poly(8, .13, 0, .1, .3), 1.0, 1.3, .8); m.prism('deep', poly(8, .075, 0, .1, .3), 1.3, 1.5, .8); village(m, r, [(-.75, -.6), (.75, -.66), (.75, -.2), (-.7, .1)], 26, .1, .08)
    m.beam('deep', (.8, -.05, .03), (1.95, -.2, .03), .06, .03)
    m.d = {k: ([(x * .8, y * .8, z * .8) for x, y, z in v], f) for k, (v, f) in m.d.items()}
def tulikam(m):
    r = random.Random(3); m.prism('deep', poly(12, .97), -.3, .01); m.prism('snow', poly(12, .96), .01, .02)
    for j in range(9):
        for i in range(12):
            x, y = -.86 + i * .155 + (j % 2) * .03, -.72 + j * .18
            if x * x + y * y < .82 and not (abs(x) < .06): k = r.uniform(.8, 1.4); gable(m, x, y, .0, .125, .09, .09 * k)
    for x, y, h in ((.16, .5, .34), (-.2, .56, .3), (.3, .34, .26), (-.34, .38, .24)): m.box('red', x, y, 0, .15, .13, h); m.box('snow', x, y, h, .16, .14, .02); m.prism('deep', poly(6, .02, 0, x + .03, y), h, h + .12)
    m.box('deck', .82, -.32, .0, .3, .5, .04); m.box('deep', .74, -.3, .04, .14, .3, .12)
def hubian(m): r = random.Random(4); village(m, r, poly(12, .95), 46, .13, .12); [m.box('deck', x, y, 0, .2, .18, h) for x, y, h in ((.2, .3, .5), (-.1, .42, .4), (.42, .14, .34))]
def gudi(m): village(m, random.Random(5), poly(12, .95), 40, .15, .12)
def kuangqu(m):
    r = random.Random(6)
    for i, x in enumerate((-.3, -.1, .1, .3)):
        m.beam('deep', (x, -.95, .01), (x, .3, .01), .05, .02); m.beam('deep', (x, .3, .01), (-.62 + i * .06, .72, .01), .05, .02); [m.box('wall', x, -.85 + j * .24, .03, .1, .2, .11) for j in range(5) if r.random() < .7]
    for x in (-.5, .5): m.box('wall', x, -.1, 0, .12, .1, .5)
    m.box('red', 0, -.1, .5, 1.3, .13, .1); m.box('deep', -.55, .8, 0, .5, .16, .42); m.box('rock', .7, .35, 0, .3, .3, .2, 0, .4)

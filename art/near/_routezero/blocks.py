"""雷姆必拓试镜头用的粗体块，不是成品。只有几个大形：城有多大、谁是主角、彼此压不压。搭城的人可以拿来当起点。半径 1，+Y 北，观众在南。"""
import math, random
from citykit import M, poly, inside
PAL = {'tietun': ('#b8693a', '#394354', '#ffbe72'), 'dayongquan': ('#e6dcc6', '#6d4a48', '#6ba3c9'), 'taiyanggu': ('#8a4f33', '#2a2223', '#ffb060'), 'xiuzhazi': ('#8d6a4a', '#33363c', '#e0b850'),
       'pingtai': ('#4a4848', '#2b2c30', '#c7a446'), 'gangtie': ('#6d6e72', '#33363c', '#ffbe72'), 'yangcong': ('#a08058', '#5b6a35', '#e0883a'), 'wenmi': ('#8d6a4a', '#33363c', '#e0b850'), 'jing_lin': ('#383739', '#232226', '#5a5b62'), 'jing_xi': ('#383739', '#232226', '#5a5b62'), 'jing_dong': ('#383739', '#232226', '#5a5b62')}


def can(m, x, y, z, r, h, k='wall', n=18): m.prism(k, poly(n, r, 0, x, y), z, z + h, .97); [m.prism('deep', poly(n, r * 1.03, 0, x, y), z + h * f, z + h * f + .018) for f in (.3, .62, .9)]
def wheel(m, x, y, r, t=.09):
    v = [(x + r * math.cos(a), y + s, r + r * math.sin(a) - .02) for s in (-t / 2, t / 2) for a in [i * math.pi / 8 for i in range(16)]]; m.add('deep', v, [tuple(range(16)), tuple(range(31, 15, -1))] + [(i, i + 16, (i + 1) % 16 + 16, (i + 1) % 16) for i in range(16)])


def tietun(m):
    o = [(-.98, -.42), (-.80, -.56), (.84, -.56), (.98, -.40), (.98, .44), (.80, .58), (-.80, .58), (-.98, .44)]; m.prism('deep', o, .15, .27); m.prism('wall', [(x * .95, y * .93) for x, y in o], .27, .31)
    for i in range(11): wheel(m, -.82 + i * .164, -.50, .10)
    for x, y, r, h, k in ((-.02, .10, .27, .82, 'deep'), (.12, -.20, .25, .46, 'wall'), (-.46, .02, .20, .44, 'wall'), (.58, .06, .20, .46, 'deep'), (-.72, -.22, .11, .22, 'wall'), (.84, -.18, .09, .20, 'wall')): can(m, x, y, .30, r, h, k)
    for x, y, z, l in ((-.46, .02, .74, .14), (.58, .06, .76, .16), (-.02, .10, 1.12, .1)): m.box('deep', x, y, z, .02, .02, l); m.box('deep', x, y, z + l, .26, .12, .02)
    r = random.Random(2); [m.box('wall', r.uniform(-.9, .9), r.uniform(-.46, .46), .30, r.uniform(.04, .1), r.uniform(.04, .1), r.uniform(.03, .1)) for _ in range(150)]


def dayongquan(m):
    m.prism('deep', [(-.92, .16), (-.5, .02), (.45, .04), (.95, .2), (.7, .66), (-.1, .8), (-.8, .56)], -.3, .52, .62)
    for x, y, r, h in ((-.12, .0, .10, .34), (.10, -.04, .13, .26), (.32, .02, .08, .34), (-.34, -.04, .10, .20), (.52, -.02, .09, .22), (-.6, -.02, .07, .16), (.0, -.2, .07, .18)): m.prism('wall', poly(14, r, 0, x, y), -.1, h, .92); m.prism('wall', poly(14, r * 1.04, 0, x, y), h, h + .06, .4)
    r = random.Random(4); [m.box('wall', r.uniform(-.85, .85), r.uniform(-.34, -.08), -.05, .08, .06, r.uniform(.08, .15)) for _ in range(46)]; m.prism('glow', [(-.9, -.5), (-.4, -.44), (.3, -.5), (.86, -.42), (.8, -.8), (.2, -.94), (-.6, -.86)], -.3, .012); wheel(m, -.42, -.42, .13, .05); wheel(m, .3, -.44, .11, .05)


def taiyanggu(m):
    R = [(.66, -.02), (.50, .05), (.44, .0), (.40, -.14), (.35, -.14), (.32, -.28), (.27, -.28), (.24, -.42), (.20, -.42), (.18, -.55)]          # 坑：从外沿一级级往下
    for (a, za), (b, zb) in zip(R[:-1], R[1:]): P, Q = poly(28, a), poly(28, b); m.add('wall' if abs(za - zb) < .06 else 'deep', [(x, y, za) for x, y in P] + [(x, y, zb) for x, y in Q], [(i, (i + 1) % 28, 28 + (i + 1) % 28, 28 + i) for i in range(28)])
    m.prism('glow', poly(20, .19), -.56, -.54)
    for q in range(9): a = .5 + q * .33; m.box('wall', .82 * math.cos(a), .82 * math.sin(a), -.2, .24, .13, .42, a + math.pi / 2)
    m.prism('deep', poly(10, .26, 0, -.76, -.2), -.2, .3, .2); m.box('deep', .66, -.56, -.1, .5, .16, .3, .3); m.box('deep', .72, -.54, .2, .16, .1, .16, .3)


def xiuzhazi(m):
    r = random.Random(6)
    for _ in range(90):
        x, y = r.uniform(-.9, .9), r.uniform(-.7, .7)
        if x * x + y * y < .8: m.box(r.choice(('wall', 'wall', 'deep')), x, y, -.1, r.uniform(.12, .24), r.uniform(.1, .18), r.uniform(.14, .36))
    m.prism('deep', poly(12, .06, 0, .1, .1), 0, .84, .8); [m.box('glow', r.uniform(-.7, .7), r.uniform(-.6, .3), .3, .1, .02, .05) for _ in range(9)]
    for x in (-.9, -.72): m.box('deep', x, -.62, 0, .035, .035, .5)
    for a in (3.4, 4.0, 5.2, 5.8, .2): m.prism('wall', poly(12, .13, 0, .98 * math.cos(a), .9 * math.sin(a)), -.1, .09, .5)


def pingtai(m):
    m.box('deep', 0, 0, .26, 1.5, .8, .14); [wheel(m, -.6 + i * .30, -.38, .17, .12) for i in range(5)]; m.box('deep', .1, .05, .4, .9, .5, .26); m.box('deep', .3, .1, .66, .3, .3, .2)
    for x, y, h in ((.34, .1, .74), (.46, .1, .74), (-.06, .12, .95), (.0, .12, .95)): m.box('wall', x, y, .4, .06, .06, h)
    m.beam('glow', (-.4, -.1, .5), (-1.15, -.3, 1.0), .05, .05); m.box('glow', -.5, -.41, .3, .4, .03, .1)


def gangtie(m): m.box('deep', 0, 0, -.1, 1.6, 1.1, .24); r = random.Random(8); [m.box('wall', r.gauss(0, .3), r.gauss(0, .2), .1, .14, .14, r.uniform(.3, 1.1)) for _ in range(22)]
def yangcong(m): r = random.Random(9); [m.prism('wall', poly(12, .22, 0, r.uniform(-.8, .8), r.uniform(-.5, .5)), -.1, .16, .5) for _ in range(7)]; m.box('wall', .2, .3, 0, .07, .07, 1.2); [m.box('deep', -.1 + i * .3, -.8, -.1, .2, .5, .14) for i in range(3)]
def wenmi(m): r = random.Random(11); [m.box('wall', r.uniform(-.6, .6), r.uniform(-.5, .5), -.1, .34, .26, .34) for _ in range(6)]
def jing(m, s, n):
    r = random.Random(s)
    for i in range(n):
        a, q = r.uniform(0, 6.28), r.random() ** .6 * .8; h = (1.1 - q) * r.uniform(.5, 1.3) + .1; w = .05 + h * .11; x, y = q * math.cos(a), q * math.sin(a); t = h * .6; m.add('wall', [(x - w, y - w, -.2), (x + w, y - w, -.2), (x + w, y + w, -.2), (x - w, y + w, -.2), (x + math.cos(a) * t * .7, y + math.sin(a) * t * .7, h)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
def jing_lin(m): jing(m, 1, 60)
def jing_xi(m): jing(m, 2, 34)
def jing_dong(m): jing(m, 5, 44)

"""玻利瓦尔的粗体块：城的模型没到时占位，只看大小、位置、主次。"""
import math, random
from citykit import M, poly, inside
PAL = {'duosuoleisi': ('#e6dccb', '#4a4038', '#ffc070'), 'tekema': ('#cfc4b4', '#3c332c', '#ffb060'), 'zhongzhiyuan': ('#e0d6c4', '#5a3c26', '#ffb868'), 'shiyanchang': ('#b9c4cc', '#2a2f2e', '#bcd4ff'), 'daxinde': ('#b98f6c', '#4a3524', '#ffb060'), 'laounida': ('#b9a48e', '#4a3b30', '#ffb868')}
rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def duosuoleisi(m):
    r = random.Random(3); T = .26          # 甲板高
    O = [(-.98, -.60), (-.80, -.76), (.80, -.76), (.98, -.60), (.98, .56), (.82, .70), (-.82, .70), (-.98, .56)]
    m.prism('deep', O, -.02, T - .02); m.prism('wall', O, T - .03, T, 1.0)
    for i in range(12): m.box('deep', -.74 + i * .135, -.77, -.14, .10, .10, .16); m.box('glow', -.74 + i * .135, -.765, .10, .07, .012, .03)
    for i in range(7): [m.box('deep', s * .985, -.50 + i * .165, -.14, .09, .12, .16) for s in (-1, 1)]
    beach = [(-.80, -.44), (-.66, -.62), (.62, -.62), (.76, -.40), (.66, -.02), (.40, .16), (0, .22), (-.42, .16), (-.70, -.04)]
    m.prism('snow', beach, T, T + .012); sea = [(x * .86, -.20 + (y + .20) * .80) for x, y in beach]; m.prism('lake', sea, T + .012, T + .016)
    m.prism('wall', [(.02, -.30), (.24, -.40), (.28, -.36), (.26, -.31), (.05, -.22)], T, T + .05); m.box('wall', .17, -.33, T + .05, .11, .05, .03, -.42); m.box('glow', .05, -.262, T + .05, .025, .025, .06)
    for _ in range(46):
        x, y = r.uniform(.50, .94), r.uniform(-.38, .56)
        if not inside((x, y), beach): h = r.uniform(.10, .30) + .42 * math.exp(-(((x - .78) / .16) ** 2 + ((y - .16) / .22) ** 2)); m.box('wall', x, y, T, r.uniform(.05, .08), r.uniform(.05, .08), h); m.box('glow', x, y - .04, T + h * .35, .03, .01, h * .3)
    for _ in range(170):
        x, y = r.uniform(-.92, .5), r.uniform(-.55, .62)
        if not inside((x, y), [(a * 1.06, b * 1.1) for a, b in beach]) and math.hypot(x, y - .48) > .22: m.box('wall', x, y, T, r.uniform(.04, .08), r.uniform(.04, .07), r.uniform(.04, .14))
    m.prism('rock', poly(9, .24, 0, 0, .50), T, T + .22, .22); m.box('wall', 0, .50, T + .22, .05, .04, .15)


def tekema(m):
    r = random.Random(5); n = 30; P = poly(n, .86); m.prism('deep', poly(n, .9), -.3, .03)
    for i in range(n): x, y = P[i]; m.box('wall', x, y, 0, .165, .05, .34 + .02 * (i % 3), math.atan2(y, x) + math.pi / 2)
    for i in range(-3, 4):
        for j in range(-3, 4):
            if math.hypot(i, j) < 3.3: m.box('wall', i * .19, j * .19, .03, .15, .11, r.choice((.08, .11, .16)))
    m.box('wall', -.12, .20, .03, .10, .10, .44); m.prism('wall', poly(4, .07, .785, -.12, .20), .47, .66, .05); m.prism('wall', poly(4, .07, 0, .30, .05), .03, .34, .5)
    [m.box('glow', r.uniform(-.6, .6), r.uniform(-.6, .5), .08, .03, .012, .03) for _ in range(20)]


def farm(m, x, y, s, a=0):
    m.box('wall', x, y, 0, .30 * s, .15 * s, .10 * s, a); m.prism('red', [(x - .16 * s, y - .09 * s), (x + .16 * s, y - .09 * s), (x + .16 * s, y + .09 * s), (x - .16 * s, y + .09 * s)], .10 * s, .20 * s, .35)


def zhongzhiyuan(m):
    farm(m, -.10, .20, 1.5); farm(m, .34, .30, 1.1); farm(m, -.45, .35, .8)
    for x, y, h in ((.12, .42, .52), (.20, .40, .5), (-.24, .46, .42)): m.prism('deep', poly(10, .05, 0, x, y), 0, h)
    for i in range(11): m.box('rock', -.05, -.05 - i * .075, 0, 1.5 - .06 * i, .035, .03)


def shiyanchang(m):
    m.prism('deep', poly(14, .7), -.3, .05); m.prism('wall', poly(12, .34), .05, .10); m.prism('wall', poly(12, .22), .10, .55, .7); m.prism('wall', poly(16, .34), .80, .98); m.box('deep', .22, .02, .1, .08, .10, .72); m.box('deep', -.22, .02, .1, .06, .08, .72); m.prism('glow', poly(8, .07), .60, .76)


def low(m, seed, n, h=.10, stack=0):
    r = random.Random(seed)
    for _ in range(n):
        x, y = r.gauss(0, .42), r.gauss(0, .36)
        if math.hypot(x, y) < .95: m.box('wall', x, y, -.1, r.uniform(.07, .13), r.uniform(.06, .10), .1 + h * r.uniform(.6, 1.5))
    [m.box('glow', r.gauss(0, .4), r.gauss(0, .34), .02, .022, .02, .07) for _ in range(n // 5)]; [m.prism('deep', poly(8, .03, 0, .5 + i * .12, .3), 0, .42) for i in range(stack)]
def daxinde(m): low(m, 7, 110, .10, 3)
def laounida(m): low(m, 9, 140, .13)

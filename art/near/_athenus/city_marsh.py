"""边境沼地里的村子：低矮的茅顶屋架在水洼边上，几根倒木、草墩。只有一张通用背景，照它的水洼和倒木，屋子不编样子"""
import random, math
from huts import *


def build(m):
    r = random.Random(8); W = [('mud', 1)]; R = [('thatch', 3), ('r2', 1)]
    for x, y, a in ((-.55, .30, .2), (-.22, .42, -.1), (.12, .30, .3), (.46, .42, .1), (.66, .10, -.3), (-.70, -.05, .4), (-.10, .02, .1), (.30, -.05, -.2)): w = r.uniform(.24, .32); hut(m, r, x, y, w, w * .72, r.uniform(.11, .15), a, .03, W, R)
    for x, y, a in ((-.3, -.45, .5), (.25, -.55, -.3), (.62, -.32, .8), (-.75, -.42, -.2)): m.beam('mud', (x - .2 * math.cos(a), y - .2 * math.sin(a), .0), (x + .2 * math.cos(a), y + .2 * math.sin(a), .05), .035, .035); m.beam('mud', (x, y, .02), (x + .08 * math.cos(a + 1), y + .08 * math.sin(a + 1), .10), .02, .02)
    for _ in range(26): x, y = r.uniform(-1, 1), r.uniform(-.8, .6); tree(m, r, x, y, r.uniform(.035, .06), -.02, 'cyp2')

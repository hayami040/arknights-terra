"""小矿场：两座井架、一间工棚、几堆挖出来的土。位置和样子是主笔定的，没有官方画面。"""
import math, random
from citykit import *
from small import gable, headframe
MAT = {'wall': ('#a8947c', .8, 0), 'roof': ('#6f5a4a', .8, 0), 'steel': ('#6a5a4c', .6, 0), 'heap': ('#5f5044', .95, 0), 'heap2': ('#7a6552', .95, 0), 'glow': ('#ffc182', .7, 2.0)}


def heap(m, k, x, y, R, h, r): o = [(x + R * r.uniform(.8, 1.15) * math.cos(t * .6283), y + R * r.uniform(.7, 1.0) * math.sin(t * .6283)) for t in range(10)]; m.prism(k, o, -.2, h * .55, .62); m.prism(k, [(x + (a - x) * .60, y + (b - y) * .60) for a, b in o], h * .5, h, .28)
def build(m, seed=2):
    r = random.Random(seed); headframe(m, -.22, .14, 1.0, .25); headframe(m, .34, .30, .8, -.2); gable(m, 'wall', 'roof', .10, -.12, .44, .22, .15, .10, .1); gable(m, 'wall', 'roof', -.50, -.08, .24, .18, .12, .08, .4); m.box('glow', .16, -.235, .05, .06, .01, .05, .1)
    for x, y, R, h in ((.62, -.14, .30, .26), (-.62, .38, .26, .22), (.30, -.52, .26, .20), (-.24, -.50, .22, .15)): heap(m, r.choice(('heap', 'heap2')), x, y, R, h, r)

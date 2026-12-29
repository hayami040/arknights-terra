"""平原上的红瓦小村：照《大地巡旅》5_145 的海报，几间红瓦白墙的村舍、一座尖顶高塔、村边的树。"""
import math, random
from citykit import *
from small import gable, tree
MAT = {'wall': ('#efe6d4', .8, 0), 'roof': ('#955a46', .75, 0), 'roof2': ('#7e5042', .75, 0), 'dirt': ('#b98f60', .9, 0), 'tree': ('#45602e', .9, 0), 'tree2': ('#627a36', .9, 0), 'glow': ('#ffc182', .7, 2.2)}


def build(m):
    r = random.Random(5); H = [(-.30, .10, .30, .16, .13, .3), (.02, .22, .36, .17, .15, .1), (.38, .06, .28, .16, .12, -.2), (-.08, -.12, .26, .15, .12, .15), (-.52, -.16, .24, .14, .11, .5), (.24, -.26, .30, .15, .12, -.1), (.60, .30, .22, .14, .11, -.35), (-.62, .28, .22, .13, .10, .4), (-.30, -.42, .24, .14, .11, .1), (.62, -.20, .20, .13, .10, -.3)]
    for i, (x, y, w, d, h, a) in enumerate(H): gable(m, 'wall', 'roof' if i % 3 else 'roof2', x, y, w, d, h, d * .52, a); m.box('wall', x + .3 * w * math.cos(a), y + .3 * w * math.sin(a), h, .035, .035, d * .62, a); f = -d / 2 - .006; r.random() < .55 and m.box('glow', x - math.sin(a) * f, y + math.cos(a) * f, .05, .035, .012, .04, a)
    m.box('wall', .20, .02, -.05, .12, .12, .47, .1); m.box('wall', .20, .02, .42, .14, .14, .02, .1); m.prism('roof', [(.20 + .10 * math.cos(q), .02 + .10 * math.sin(q)) for q in (.885, 2.456, 4.027, 5.598)], .44, .74, .04); m.box('glow', .205, -.045, .34, .03, .01, .045, .1)
    for _ in range(34):
        a = r.uniform(0, 6.28); q = r.uniform(.30, .98); x, y = q * math.cos(a), q * .8 * math.sin(a)
        if all(math.hypot(x - h[0], y - h[1]) > .20 for h in H) and math.hypot(x - .2, y) > .16: tree(m, r.choice(('tree', 'tree', 'tree2')), x, y, r.uniform(.06, .10), r.uniform(.15, .26), r)

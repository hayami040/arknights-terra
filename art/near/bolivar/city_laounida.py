"""拉乌尼达，联合政府所在的大都市。官方没有画面：平顶矮楼排成方格，比王都新、比王都密，窗灯多一些；不编标志物。"""
import math, random
from citykit import *
from small import town, tree
MAT = {'wall': ('#d6cdbf', .8, 0), 'wall2': ('#b5a897', .8, 0), 'roof': ('#a06a50', .8, 0), 'roof2': ('#8a7a68', .8, 0), 'slab': ('#cbbfae', .8, 0), 'glass': ('#6f8790', .35, 0), 'tree': ('#4a6636', .9, 0), 'glow': ('#ffcc90', .7, 2.2)}


def build(m):
    r = random.Random(8); E = lambda x, y: max(0., 1 - max(0., max(abs(x * .97 + y * .22) / .92, abs(y * .97 - x * .22) / .80, math.hypot(x, y) / 1.02) + .05 * math.sin(4 * math.atan2(y, x)) - .60) / .36)
    town(m, 33, -.12, .165, .058, (.05, .06, .08, .10), 1.3, E, 6, .98, .046, flat=.72, lamps=60, wide=.03, cross=.30)
    ca, sa = math.cos(-.12), math.sin(-.12)
    for i in range(26):
        u, v = r.gauss(.06, .22), r.choice((-.165, 0, .165, .33)) + r.choice((-.030, .030)); x, y = ca * u - sa * v, sa * u + ca * v
        if abs(u) < .05: continue
        w, d, h = r.uniform(.055, .085), .052, r.uniform(.13, .24) * math.exp(-(u * u + v * v) * 1.6); k = r.choice(('wall', 'wall2', 'glass')); m.box(k, x, y, 0, w, d, h, -.12); m.box('slab', x, y, h, w * 1.05, d * 1.05, .010, -.12)
        for j in range(2):
            if r.random() < .6: q = (j - .5) * w * .5; m.box('glow', x + ca * q + sa * (d / 2 + .003), y + sa * q - ca * (d / 2 + .003), h * r.uniform(.3, .75), .017, .008, .024, -.12)
    for _ in range(30): a = r.uniform(0, 6.28); q = r.uniform(.74, 1.0); tree(m, 'tree', q * math.cos(a), q * .88 * math.sin(a), r.uniform(.022, .040), r.uniform(.05, .09), r)
    for i in range(9): tree(m, 'tree', ca * 0 - sa * (-.5 + i * .12), ca * (-.5 + i * .12), .018, .05, r)

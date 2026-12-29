"""大辛德拉卡托，王都。官方没有画面：只搭一团低矮的屋顶、几点窗灯，北边几间厂房和三根细烟囱（书里只说王国境内工业设备大都完好）。主笔自己搭的占位式小城，不是设定。"""
import math, random
from citykit import *
from small import town, gable, tree
MAT = {'wall': ('#d9cbb6', .8, 0), 'wall2': ('#b79f86', .8, 0), 'roof': ('#8a604e', .8, 0), 'roof2': ('#725244', .8, 0), 'slab': ('#c9b9a2', .8, 0), 'dirt': ('#7a5a42', .9, 0), 'brick': ('#70503f', .8, 0), 'steel': ('#5a5048', .6, 0), 'tree': ('#3f5a30', .9, 0), 'glow': ('#ffc182', .7, 2.2)}


def build(m):
    r = random.Random(4); E = lambda x, y: max(0., 1 - max(0., math.hypot(x / .92, y / .78) + .07 * math.sin(3 * math.atan2(y, x) + 1) - .52) / .42) * (1 if math.hypot(x - .02, y + .06) > .11 else 0)
    town(m, 21, .16, .148, .060, (.055, .07, .085, .11), 1.25, E, 6, .95, .062, flat=.22, lamps=34, wide=.022)
    for i, (x, y, w) in enumerate(((.22, .52, .30), (.24, .63, .26), (-.12, .60, .24))): gable(m, 'wall2', 'roof2', x, y, w, .085, .075, .035, .16)
    for x, y, h in ((.40, .60, .40), (.45, .55, .34), (-.02, .67, .36)): m.prism('brick', poly(8, .020, 0, x, y), -.05, h, .62)
    for _ in range(26): a = r.uniform(0, 6.28); q = r.uniform(.70, .98); tree(m, 'tree', q * math.cos(a), q * .84 * math.sin(a), r.uniform(.025, .045), r.uniform(.06, .10), r)
    [tree(m, 'tree', .02 + .07 * math.cos(t), -.06 + .06 * math.sin(t), .024, .06, r) for t in (0, 1.2, 2.5, 3.8, 5)]

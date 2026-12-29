"""北边移动城市的一块方地块：书里说边境的移动城市还有国防军守着，没有画面。一块直边厚底盘，上面几排平顶房，边上露出履带脚。"""
from small import *
def deck(m, r, w, d, n, lit=.2):
    m.box('steel2', 0, 0, -.3, w * .97, d * .97, .38); m.box('steel', 0, 0, .08, w, d, .10)
    for i in range(9): x = -w / 2 + w * (i + .5) / 9; m.box('steel2', x, -d / 2 - .012, .06, w / 9 * .55, .03, .09); m.box('dark', x, -d / 2 - .02, -.3, w / 9 * .72, .08, .34)
    cluster(m, r, [((-w * .42, -d * .26), (w * .42, -d * .26), n), ((-w * .42, d * .24), (w * .42, d * .24), n)], lambda x, y: .18, .13, 0, lit); m.box('steel', w * .36, d * .02, .18, .09, .09, .46); m.box('steel', -w * .40, d * .06, .18, .06, .06, .34)
def build(m): deck(m, random.Random(41), 1.7, 1.15, 7); chapel(m, .05, .02, .18, 1.0)

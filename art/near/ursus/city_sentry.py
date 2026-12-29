"""涅瓦湖东岸的岗哨：方塔加一排空窗的破楼，楼前一洼冻水。照 Avg_bg_66_g11_abandonedsentry.png。主笔自己搭的小地方，成品里约 130 像素宽"""
from citykit import *
MAT = {'wall': ('#5c625e', .8, 0), 'wall2': ('#474d4c', .85, 0), 'dark': ('#11161a', .9, 0), 'snow': ('#c3cddd', .9, 0), 'rail': ('#2b3236', .7, 0), 'ice': ('#7fa9b8', .15, 0), 'glow': ('#9fe6d2', .6, .9)}


def build(m):
    r = random.Random(3); x, y = -.42, .10
    for i, (w, h) in enumerate(((.36, .42), (.34, .38), (.33, .36), (.32, .30))): z = -.3 + sum(q for _, q in ((.36, .42), (.34, .38), (.33, .36), (.32, .30))[:i]); m.box('wall', x, y, z, w, w, h - .03); m.box('wall2', x, y, z + h - .03, w + .05, w + .05, .03); m.box('dark', x + .04, y - w / 2 - .004, z + h * .35, .07, .012, .12)
    z = 1.16; m.box('rail', x, y, z, .50, .50, .035); m.box('dark', x, y, z + .035, .36, .36, .20); [m.box('wall', x + a * .17, y + b * .17, z + .035, .05, .05, .20) for a in (-1, 1) for b in (-1, 1)]; m.box('wall2', x, y, z + .235, .44, .44, .045); m.box('snow', x, y, z + .28, .38, .38, .02); m.box('glow', x - .05, y - .185, z + .10, .09, .012, .06)
    for a in (-1, 1): m.box('rail', x + a * .24, y, z + .035, .02, .48, .09); m.box('rail', x, y + a * .24, z + .035, .48, .02, .09)
    m.box('rail', x + .12, y + .1, z + .30, .015, .015, .34)
    bx, bw, bd = .30, 1.02, .52                                      # 三层框架楼，窗都空了，东头塌掉一截
    m.box('dark', bx, .10, -.3, bw - .05, bd - .05, .92)
    for f in range(4): zz = -.02 + f * .205; ww = bw - (.18 if f == 3 else 0); m.box('wall', bx - (bw - ww) / 2, .10, zz, ww, bd, .055)
    for i in range(8):
        X = bx - bw / 2 + .03 + i * (bw - .06) / 7; h = .62 if i < 6 else .42; m.box('wall', X, .10 - bd / 2 + .02, 0, .045, .045, h); m.box('wall', X, .10 + bd / 2 - .02, 0, .045, .045, h)
        for f in range(3):
            if r.random() < .45 and i < 7: m.box('wall2', X + .07, .10 - bd / 2 + .03, .03 + f * .205, .10, .02, .09)
    m.box('snow', bx - .10, .12, .65, .74, .40, .02); m.box('wall2', bx + .1, .22, .65, .20, .14, .10); m.box('wall', -.10, -.22, 0, .30, .12, .16); m.box('snow', -.10, -.22, .16, .28, .10, .015)
    for i in range(6): m.box('rail', -.95 + i * .11, -.38 + i * .02, -.1, .014, .014, .26)
    m.prism('ice', [(.10 + .46 * math.cos(t * math.pi / 9) * (1 + .14 * math.sin(3 * t)), -.62 + .17 * math.sin(t * math.pi / 9)) for t in range(18)], -.1, .012)

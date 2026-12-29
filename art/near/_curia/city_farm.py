"""麦田里的农舍，照 Avg_bg_31_g3_mini12_farmland.png：几栋低长的灰棚、一栋红屋、几根电线杆。没有兰登修道院本身的画面，不搭"""
from citykit import *
MAT = {'wall': ('#a9a79f', .8, 0), 'roof': ('#8d949b', .6, 0), 'pale': ('#cfcfc8', .6, 0), 'red': ('#9c4335', .8, 0), 'pole': ('#5d5346', .9, 0), 'tree': ('#4c5c2c', .9, 0), 'dark': ('#4a4b4c', .8, 0)}
def barn(m, x, y, w, d, h, r, k='wall', t='roof', a=0.):
    """两坡顶长棚，屋脊顺着长边"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D = w / 2, d / 2; e = .02; m.box(k, x, y, -.3, w, d, h + .3, a)
    m.add(t, [T(-W - e, -D - e, h), T(W + e, -D - e, h), T(W + e, 0, h + r), T(-W - e, 0, h + r), T(W + e, D + e, h), T(-W - e, D + e, h)], [(0, 1, 2, 3), (3, 2, 4, 5)]); m.add(k, [T(-W, -D, h), T(-W, D, h), T(-W, 0, h + r), T(W, -D, h), T(W, D, h), T(W, 0, h + r)], [(1, 0, 2), (3, 4, 5)])
def build(m):
    r = random.Random(4); barn(m, -.55, .10, .66, .17, .12, .07, a=.06); barn(m, .12, .34, .54, .18, .13, .08, t='pale', a=.06); barn(m, .02, -.02, .42, .16, .12, .07, t='pale', a=.06); barn(m, .52, .02, .30, .19, .13, .11, 'red', 'red', a=.06); barn(m, .80, .30, .40, .22, .18, .12, 'wall', 'dark', a=.06); barn(m, -.10, -.42, .50, .15, .11, .06, a=.06)
    m.prism('pale', poly(10, .055, 0, .47, .33), -.3, .30); m.prism('roof', poly(10, .055, 0, .47, .33), .30, .36, .2)
    for x, y in ((-1.0, -.30), (-.40, -.62), (.32, -.70), (.98, -.52)): m.box('pole', x, y, -.3, .022, .022, .74); m.box('pole', x, y, .36, .15, .02, .02)
    for _ in range(26): t = r.uniform(0, 6.28); q = r.uniform(.05, .10); x, y = (.98 + r.uniform(-.1, .1)) * math.cos(t), (.62 + r.uniform(-.1, .1)) * math.sin(t); y > -.2 and m.prism('tree', poly(7, q, t, x, y), -.2, q * 1.7, .45)

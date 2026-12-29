"""城外聚落：泥岩带来的人落脚的几间棚屋，围着一堆篝火。没有本地的官方图（Avg_bg_bg_barracks 是通用图），只画几间屋。半径 1 约 128 像素。"""
from citykit import *
MAT = {'wall': ('#4a342b', .9, 0), 'wall2': ('#5d4436', .9, 0), 'dark': ('#1d1618', .95, 0), 'tin': ('#7a4528', .85, 0), 'tin2': ('#5b3322', .85, 0), 'cloth': ('#8d7f70', .95, 0), 'red': ('#6d2a22', .95, 0), 'wood': ('#3b2a22', .9, 0), 'fire': ('#ffb05a', .7, 3.2), 'win': ('#ffb45a', .7, 1.4), 'stone': ('#4b3f3c', .95, 0)}


def hut(m, r, x, y, a, w, d, h, tin):
    """单坡铁皮顶的棚屋：前高后低，檐挑出来，门洞是黑的"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D = w / 2, d / 2; hb = h * .74
    m.add(r.choice(['wall', 'wall2']), [T(-W, -D, -.2), T(W, -D, -.2), T(W, D, -.2), T(-W, D, -.2), T(-W, -D, h), T(W, -D, h), T(W, D, hb), T(-W, D, hb)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    e = .035; n = max(3, int(w / .075)); s = (h - hb) / d
    for i in range(n): u0, u1 = -W - e + (w + 2 * e) * i / n, -W - e + (w + 2 * e) * (i + .9) / n; k = tin if r.random() < .75 else ('tin' if tin == 'tin2' else 'tin2'); z0, z1 = h + (e * 1.6) * s + .012, hb - e * s + .012; m.add(k, [T(u0, -D - e * 1.6, z0), T(u1, -D - e * 1.6, z0), T(u1, D + e, z1), T(u0, D + e, z1), T(u0, -D - e * 1.6, z0 + .022), T(u1, -D - e * 1.6, z0 + .022), T(u1, D + e, z1 + .022), T(u0, D + e, z1 + .022)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)])
    q = T(-.16 * w, -D - .004, 0); m.box('dark', q[0], q[1], 0, .085, .012, h * .62, a); q = T(.24 * w, -D - .006, 0); m.box('win' if r.random() < .55 else 'dark', q[0], q[1], h * .42, .06, .012, .05, a)
    if r.random() < .6: q = T(W * .6, D * .2, 0); m.box('dark', q[0], q[1], h * .7, .03, .03, h * .55, a)


def build(m):
    r = random.Random(21)
    for x, y, a, w, d, h, t in ((-.62, .30, .10, .40, .28, .26, 'tin'), (-.16, .58, .02, .46, .28, .30, 'tin2'), (.36, .46, -.12, .38, .28, .25, 'tin'), (.76, .12, -.30, .34, .26, .23, 'tin2'), (-.78, -.20, .34, .32, .24, .21, 'tin2'), (.60, .80, -.1, .30, .22, .22, 'tin2')): hut(m, r, x, y, a, w, d, h, t)
    for i in range(7): a = i * .9; m.box('stone', .02 + .10 * math.cos(a), -.10 + .10 * math.sin(a), -.05, .05, .05, .08, a)
    for i in range(5): a = i * 1.26; m.beam('wood', (.02 + .07 * math.cos(a), -.10 + .07 * math.sin(a), .0), (.02, -.10, .09), .02, .02)
    m.prism('fire', poly(7, .052, 0, .02, -.10), 0, .13, .25)
    for x, y, a in ((-.24, -.20, .5), (.27, -.22, -.6), (.02, -.40, 0)): m.box('wood', x, y, .02, .22, .045, .035, a)          # 坐的木头
    m.add('cloth', [(-.40, .02, .19), (-.14, .06, .17), (-.18, .28, .22), (-.42, .24, .24)], [(0, 1, 2, 3)]); [m.box('wood', x, y, -.1, .014, .014, h) for x, y, h in ((-.40, .02, .29), (-.14, .06, .27))]
    m.add('red', [(.44, .20, .20), (.64, .16, .18), (.62, .02, .13), (.42, .06, .14)], [(0, 1, 2, 3)]); [m.box('wood', x, y, -.1, .014, .014, h) for x, y, h in ((.62, .02, .23), (.42, .06, .24))]
    for _ in range(16): a, q = r.uniform(0, 6.28), r.uniform(.35, .95); s = r.uniform(.04, .075); m.box(r.choice(['wood', 'wall2', 'stone']), q * math.cos(a), q * math.sin(a), -.05, s, s, .05 + s, a)

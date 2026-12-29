"""主笔自己搭的几个小地方共用的造型：平顶白方块房、又高又窄的礼拜堂。它们都没有官方画面，只搭成几撮房子，画少画淡。"""
from citykit import *
MAT = {'w1': ('#cfcabf', .8, 0), 'w2': ('#b7b2a7', .85, 0), 'w3': ('#dedad2', .8, 0), 'foot': ('#6c6d5b', .9, 0), 'roof': ('#4c5558', .8, 0), 'stone': ('#a9a59b', .85, 0), 'pane': ('#d9dcd8', .6, .05), 'dark': ('#2c2f2f', .95, 0), 'earth': ('#6a5c46', .95, 0), 'glow': ('#ffc98a', .7, 1.3), 'steel': ('#5a6468', .7, 0), 'steel2': ('#3b4448', .8, 0), 'green': ('#4d5736', .9, 0)}


def flat(m, r, x, y, z, w, d, h, a, lit=.0):
    k = r.choice(('w1', 'w1', 'w2', 'w3')); m.box(k, x, y, z - .3, w, d, h + .3, a); m.box('foot', x, y, z - .02, w * 1.02, d * 1.02, .02 + h * .10, a); t = min(w, d) * .14; ca, sa = math.cos(a), math.sin(a)
    for i, j, u, v in ((0, 1, w, t), (0, -1, w, t), (1, 0, t, d), (-1, 0, t, d)): X, Y = i * (w - t) / 2, j * (d - t) / 2; m.box('w3', x + ca * X - sa * Y, y + sa * X + ca * Y, z + h, u, v, t * .8, a)
    if r.random() < .3: X, Y = w * .2, d * .15; m.box(k, x + ca * X - sa * Y, y + sa * X + ca * Y, z + h, w * .42, d * .42, h * .5, a)
    if h > .06: X = r.uniform(-.25, .25) * w; m.box('dark' if r.random() > lit else 'glow', x + ca * X + sa * d * .505, y + sa * X - ca * d * .505, z + h * .42, w * .16, .006, h * .26, a)


def chapel(m, x, y, z, s=1.):
    """石墙、长条尖拱窗、陡屋顶，正面朝南"""
    w, d, h = .13 * s, .26 * s, .30 * s; m.box('stone', x, y, z - .3, w, d, h + .3); m.add('roof', [(x - w * .58, y - d / 2, z + h), (x + w * .58, y - d / 2, z + h), (x + w * .58, y + d / 2, z + h), (x - w * .58, y + d / 2, z + h), (x, y - d / 2, z + h + .20 * s), (x, y + d / 2, z + h + .20 * s)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)])
    tx = x + w * .5 + .035 * s; m.box('stone', tx, y - d * .36, z - .3, .075 * s, .075 * s, .46 * s + .3); m.prism('roof', poly(4, .062 * s, math.pi / 4, tx, y - d * .36), z + .46 * s, z + .80 * s, .06); m.box('pane', x, y - d / 2 - .003, z + .07 * s, .035 * s, .008, .18 * s); m.box('dark', tx, y - d * .36 - .038 * s, z + .30 * s, .028 * s, .008, .10 * s)


def cluster(m, r, spots, z=lambda x, y: 0., s=.1, a0=.1, lit=.12):
    """沿几条短街排房子：spots 是 (起点, 终点, 每边几栋)"""
    for (x0, y0), (x1, y1), n in spots:
        a = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0); nx, ny = -math.sin(a), math.cos(a)
        for i in range(n):
            for side in (-1, 1):
                if r.random() < .12: continue
                t = (i + .5 + r.uniform(-.12, .12)) / n; w = L / n * r.uniform(.62, .86); d = s * r.uniform(.8, 1.3); o = side * (d / 2 + s * .32); x, y = x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o; flat(m, r, x, y, z(x, y), w, d, s * r.uniform(.6, 1.5), a + r.choice((0, 0, 0, a0)), lit)

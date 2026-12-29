"""两座小寺院共用的几样：日式两坡弧面屋顶、台基、松"""
from citykit import *
MAT = {'tile': ('#2c2d2d', .42, 0), 'ridge': ('#5d5f5b', .5, 0), 'wood': ('#4b4339', .8, 0), 'plaster': ('#b9b2a4', .8, 0), 'ground': ('#8f8a7a', .9, 0), 'pine': ('#2f3a20', .9, 0), 'pine2': ('#4c5a2c', .9, 0), 'lamp': ('#fff0d6', .7, 1.3)}


def hall(m, x, y, z, w, d, h, rh):
    """屋脊东西走；坡面分五段，越往檐口越平"""
    m.box('ground', x, y, z - .2, w * .86, d * .86, .23); m.box('wood', x, y, z, w * .68, d * .62, h); m.box('plaster', x, y - d * .312, z + h * .25, w * .50, .012, h * .5); m.box('lamp', x + w * .14, y - d * .322, z + h * .3, w * .10, .01, h * .35)
    n = 6; W = w / 2; D = d / 2; prof = [(t, h + rh * (1 - t) ** 1.7) for t in [i / (n - 1) for i in range(n)]]
    for s in (-1, 1):
        v = []; f = []
        for t, q in prof: lift = .05 * rh * t; ex = W * (.90 + .10 * t); v += [(x - ex, y + s * D * t, z + q + lift), (x + ex, y + s * D * t, z + q + lift)]
        for i in range(n - 1): a = 2 * i; f.append((a, a + 1, a + 3, a + 2) if s < 0 else (a + 2, a + 3, a + 1, a))
        m.add('tile', v, f)
    for s in (-1, 1):          # 山墙
        q = [(x + s * W * .80, y - D * t, z + z_) for t, z_ in prof] + [(x + s * W * .80, y + D * t, z + z_) for t, z_ in prof[::-1]]; m.add('wood', q, [tuple(range(len(q)))])
    m.box('ridge', x, y, z + h + rh - .02, w * .94, .05, .05)


def steps(m, x, y):
    for i in range(4): m.box('ground', x, y - .10 * i, -.06 * i - .2, .26, .10, .2)


def pines(m, seed, pts):
    r = random.Random(seed)
    for x, y in pts:
        s = r.uniform(.8, 1.2); z = -.1; m.box('wood', x, y, z - .2, .05, .05, .5)
        for i, (q, h) in enumerate(((.24, .16), (.19, .30), (.13, .44), (.07, .56))): m.prism('pine2' if i % 2 else 'pine', poly(7, q * s, r.random() * 3, x + r.uniform(-.03, .03), y), z + h * s, z + (h + .17) * s, .35)

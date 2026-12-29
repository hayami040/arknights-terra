"""雪原上的小村：八间积雪的木屋、一堆火、几丛松。屋子照 Avg_bg_bg_snowconutry_4.png，火和灯照 Avg_bg_66_g14_ursusvillage.png。官方没标在哪，只当雪原里的一点暖光，不标名字"""
from citykit import *
MAT = {'wood': ('#4a3426', .85, 0), 'snow': ('#c6d0e0', .9, 0), 'win': ('#f0a040', .6, 1.3), 'fire': ('#ff9a3a', .6, 2.0), 'pine': ('#111d20', .9, 0), 'fence': ('#2f2620', .9, 0)}


def house(m, x, y, w, l, a, lit=True):
    """矮木屋：木墙，两面坡的厚雪顶，屋脊东西向，一根烟囱"""
    c, s = math.cos(a), math.sin(a); P = lambda X, Y, Z: (x + c * X - s * Y, y + s * X + c * Y, Z); h, e, k = .10, .035, .11; m.box('wood', x, y, -.1, w, l, h + .1, a)
    for q in (-1, 1): Y = q * (l / 2 + e); v = [P(-w / 2 - e, Y, h - .015), P(w / 2 + e, Y, h - .015), P(w / 2 + e, 0, h + k), P(-w / 2 - e, 0, h + k)]; v += [(X, Y_, Z - .035) for X, Y_, Z in v]; f = [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (3, 7, 4, 0)]; m.add('snow', v, f if q < 0 else [t[::-1] for t in f])
    for q in (-1, 1): m.add('wood', [P(q * w / 2, -l / 2, h - .02), P(q * w / 2, l / 2, h - .02), P(q * w / 2, 0, h + k - .03)], [(0, 1, 2) if q > 0 else (2, 1, 0)])
    m.box('wood', *P(w * .22, l * .12, 0)[:2], h, .045, .045, .16, a)
    if lit: [m.box('win', *P(X, -l / 2 - .006, 0)[:2], .02, .045, .014, .05, a) for X in (-w * .25, w * .22)]


def build(m):
    r = random.Random(8)
    for i, (x, y, w, l, a) in enumerate(((-.78, .22, .34, .22, .10), (-.34, .46, .30, .20, -.04), (.16, .52, .36, .22, .03), (.66, .34, .32, .21, -.12), (-.56, -.22, .30, .20, .06), (.92, -.10, .30, .20, -.10), (.46, -.30, .34, .22, .04), (-.05, .92, .28, .19, 0))): house(m, x, y, w, l, a, i not in (4, 7))
    m.box('fire', .02, .02, -.02, .07, .07, .10, .4, .3)
    for i in range(9): m.box('fence', -.98 + i * .11, -.62 - .012 * (i % 3), -.05, .018, .018, .10)
    for x0, y0, n, sx in ((-1.05, .62, 9, .16), (.86, .80, 11, .20), (-.45, .98, 7, .16)):
        for _ in range(n): h = r.uniform(.18, .34); m.prism('pine', poly(6, h * .28, 0, x0 + r.gauss(0, sx), y0 + r.gauss(0, .07)), -.1, h, .04)

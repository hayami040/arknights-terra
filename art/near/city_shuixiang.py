"""东南水乡：白墙黑瓦的小屋沿着两条弯弯的水巷排，几座小拱桥。照 活动预告_画中人_01.jpeg 左下角。半径 1 约 112 像素，一间屋十来个像素。"""
from citykit import *
MAT = {'wall': ('#e6dfd0', .85, .10), 'roof': ('#2a3033', .8, 0), 'roof2': ('#3a4245', .8, 0), 'water': ('#8d8268', .12, .10), 'win': ('#ffc98a', .7, 1.6), 'tree': ('#2b3c31', .9, 0), 'stone': ('#8d8a80', .9, 0)}
def house(m, r, x, y, a, w, d, h):
    m.box('wall', x, y, -.25, w, d, .25 + h, a); ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D, e = w * .60, d * .66, h + w * .30
    m.add(r.choice(['roof', 'roof', 'roof2']), [T(-W, -D, h), T(W, -D, h), T(W, D, h), T(-W, D, h), T(-W, 0, e), T(W, 0, e)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    if r.random() < .5: q = T(r.uniform(-.3, .3) * w, -d / 2 - .004, h * .4); m.box('win', q[0], q[1], h * .35, .022, .008, .022, a)
def build(m):
    r = random.Random(9); lanes = [[(-.95 + i * .1, -.10 + .26 * math.sin(i * .42)) for i in range(20)], [(-.35 + .30 * math.sin(i * .5), -.80 + i * .12) for i in range(14)]]
    for L in lanes:
        for p, q in zip(L, L[1:]): m.beam('water', (*p, -.08), (*q, -.08), .075, .10)
        for i, (p, q) in enumerate(zip(L, L[1:])):
            a = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = -math.sin(a), math.cos(a)
            for s in (-1, 1):
                for row in (0, 1, 2):
                    if r.random() < (.90, .62, .28)[row]: o = .125 + row * .165; x, y = p[0] + s * nx * o, p[1] + s * ny * o; math.hypot(x, y) < 1.0 and all(min(math.hypot(x - c[0], y - c[1]) for c in K) > .07 for K in lanes) and house(m, r, x, y, a + (0 if r.random() < .8 else math.pi / 2), r.uniform(.105, .150), r.uniform(.075, .10), r.uniform(.085, .14))
            if i in (4, 9, 14): m.beam('stone', (p[0] - nx * .07, p[1] - ny * .07, .03), (p[0], p[1], .06), .035, .018); m.beam('stone', (p[0], p[1], .06), (p[0] + nx * .07, p[1] + ny * .07, .03), .035, .018)
    for _ in range(46): a, q = r.uniform(0, 6.28), r.uniform(.2, 1.1); s = r.uniform(.035, .06); m.prism('tree', poly(6, s, a, q * math.cos(a), q * math.sin(a)), -.1, s * 1.7, .45)

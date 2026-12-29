"""沙尔-阿加德：萨尔贡首都。官方没有画面，书里只说它在绿洲里、较封闭、位置保密（5_170）。所以只搭一片看不清的平顶、一圈矮墙、树，几点金色反光；不给细节。
北边 y>.45 是大河，不占。"""
from citykit import *
MAT = {'top': ('#c2a58c', .85, 0), 'mid': ('#a98a6e', .85, 0), 'low': ('#8f7259', .9, 0), 'wall': ('#b0906f', .9, 0), 'gold': ('#d9a548', .45, .55), 'leaf': ('#3f6242', 1, 0), 'leaf2': ('#54713f', 1, 0), 'soil': ('#6d6a42', 1, 0)}


def build(m):
    r = random.Random(11); ring = [(-.74, -.10), (-.62, -.50), (-.18, -.70), (.36, -.66), (.74, -.34), (.72, .10), (.40, .36), (-.16, .40), (-.56, .26)]
    m.prism('soil', [(x * 1.22, y * 1.16) for x, y in ring], -.3, .004)
    for i, f in ((0, .8), (3, 1.), (4, .7), (7, .55)):          # 矮墙只剩几段，不成圈
        a, b = ring[i], ring[(i + 1) % len(ring)]; m.beam('wall', (*a, -.1), (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, -.1), .05, .17)
    for i in range(-7, 8):
        for j in range(-6, 5):
            x, y = i * .115 + r.uniform(-.02, .02), j * .10 - .12 + r.uniform(-.015, .015)
            if not inside((x, y), [(q[0] * .90, q[1] * .90) for q in ring]) or r.random() < .16: continue
            q = math.hypot(x - .06, (y + .10) * 1.15); h = (.05 + .30 * math.exp(-(q / .26) ** 2)) * r.uniform(.7, 1.25); w, d = r.uniform(.075, .115), r.uniform(.07, .10); k = 'top' if r.random() < .5 else 'mid'
            m.box('low', x, y, -.02, w, d, h, 0, .96); m.box(k, x, y, -.02 + h, w * 1.02, d * 1.02, .014)
            if q < .34 and r.random() < .30: m.box('gold', x, y, h - .006, w * .62, d * .62, .03, 0, .8)
    for x, y, w, d, h in ((.04, .02, .24, .17, .27), (.05, .03, .15, .11, .36)): m.box('mid', x, y, 0, w, d, h, 0, .86); m.box('top', x, y, h, w * .9, d * .9, .016)
    m.box('gold', .05, .03, .37, .10, .07, .05, 0, .5)
    for _ in range(210):          # 绿洲：城外一圈树，几团在墙里
        a = r.uniform(0, 6.283); q = r.uniform(.70, 1.12) if r.random() < .74 else r.uniform(.15, .7); x, y = q * math.cos(a) * .92, q * math.sin(a) * .84 - .12
        if y > .44: continue
        s = r.uniform(.045, .085); m.prism(r.choice(('leaf', 'leaf', 'leaf2')), poly(6, s, a, x, y), -.02, r.uniform(.05, .11), .55)

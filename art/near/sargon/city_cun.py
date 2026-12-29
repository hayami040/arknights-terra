"""没名字的村子：草野和河边几十间泥坯平顶房挤成一小堆，几棵树、一两块布棚。样子照书 5_173 的说法（泥坯墙、麻布棚），不标名字。三个村子共用，朝向靠 rot 变。"""
from citykit import *
MAT = {'top': ('#c9ac97', .85, 0), 'top2': ('#b99a80', .85, 0), 'mud': ('#a98667', .9, 0), 'dark': ('#3d2a24', 1, 0), 'red': ('#8a3f27', .9, 0), 'yel': ('#d9a22e', .9, 0), 'leaf': ('#46683f', 1, 0), 'leaf2': ('#5c7a48', 1, 0)}


def build(m, seed=4):
    r = random.Random(seed)
    for i in range(-5, 6):
        for j in range(-4, 5):
            x, y = i * .165 + r.uniform(-.03, .03), j * .17 + r.uniform(-.03, .03); q = math.hypot(x * .95, y * 1.2)
            if q > .86 or r.random() < .14 + q * .42: continue
            w, d, h = r.uniform(.13, .20), r.uniform(.12, .17), r.uniform(.10, .20) * (1.5 - q * .8); m.box('mud', x, y, -.12, w, d, h + .12); m.box(r.choice(('top', 'top', 'top2')), x, y, h, w * 1.03, d * 1.03, .022)
            if r.random() < .30: m.box('mud', x + w * .2, y + d * .2, h, w * .5, d * .5, h * .5); m.box('top', x + w * .2, y + d * .2, h * 1.5, w * .53, d * .53, .02)
            if r.random() < .5: m.box('dark', x, y - d / 2 - .003, 0, .035, .01, .07)
    for x, y, k in ((-.22, -.30, 'red'), (.24, -.12, 'yel'), (.02, .26, 'red'), (.40, -.38, 'red')): m.beam(k, (x - .10, y, .13), (x + .02, y - .01, .10), .10, .012); m.beam(k, (x + .02, y - .01, .10), (x + .13, y, .14), .10, .012)
    for _ in range(34):
        a = r.uniform(0, 6.283); q = r.uniform(.62, 1.0); s = r.uniform(.05, .10); x, y = q * math.cos(a), q * math.sin(a) * .8; m.prism(r.choice(('leaf', 'leaf2')), poly(6, s, a, x, y), -.05, r.uniform(.08, .16), .5)

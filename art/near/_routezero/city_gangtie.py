"""钢铁萝卜城：没有官方画面。原文只说在南边、高楼很多，设定集说有移动采矿城市。只搭一座小钢平台加一丛细高的铁灰楼，不加别的细节"""
from citykit import *
MAT = {'deck': ('#3f4146', .7, 0), 'dark': ('#232428', .8, 0), 'steel': ('#666a70', .6, 0), 'steel2': ('#4d525a', .6, 0), 'steel3': ('#7f7b74', .6, 0), 'rust': ('#8a4a30', .7, 0), 'top': ('#8a8278', .6, 0), 'street': ('#6e655b', .8, 0), 'glow': ('#ffbe72', .7, 1.4)}


def tower(m, r, x, y, w, h, k):
    """细高楼：分两三节往里收，腰上几道深色横缝，顶上一截设备间和天线"""
    z = .30; n = 3 if h > .6 else 2 if h > .34 else 1
    for i in range(n): q = 1 - .17 * i; s = h * (.52, .30, .18)[i] if n == 3 else h * (.66, .34)[i] if n == 2 else h; m.box(k, x, y, z, w * q, w * q * .92, s); m.box('top', x, y, z + s, w * q * 1.06, w * q * .98, .016); [m.box('dark', x, y - w * q * .47, z + s * f, w * q * .80, .012, .020) for f in (.25, .5, .75) if s > .16]; z += s + .016
    m.box('dark', x + w * .1, y, z, w * .34, w * .34, .05)
    if h > .5: m.box('dark', x + w * .1, y, z + .05, .016, .016, r.uniform(.08, .18))


def build(m):
    r = random.Random(12); o = [(-.95, -.36), (-.80, -.52), (.80, -.52), (.95, -.36), (.95, .42), (.80, .56), (-.80, .56), (-.95, .42)]; m.prism('dark', [(x * .86, y * .86) for x, y in o], -.1, .16); m.prism('deck', o, .16, .27); m.prism('street', [(x * .95, y * .93) for x, y in o], .27, .30)
    for i in range(7): x = -.72 + i * .24; m.add('dark', [(x + .11 * math.cos(a), y, .10 + .11 * math.sin(a)) for y in (-.56, -.44) for a in [k * math.pi / 6 for k in range(12)]], [tuple(range(12))] + [(k, k + 12, (k + 1) % 12 + 12, (k + 1) % 12) for k in range(12)])
    for x, y, w, h in ((.02, .14, .15, 1.08), (-.17, .20, .13, .84), (.20, .22, .13, .92), (-.05, -.06, .12, .70), (.36, .08, .12, .62), (-.33, .08, .12, .58), (.15, -.08, .11, .52), (-.46, .26, .11, .40), (.52, .24, .11, .44), (.06, .38, .12, .66), (-.24, .40, .11, .46), (.30, .42, .10, .38)): tower(m, r, x, y, w, h, r.choice(('steel', 'steel', 'steel2', 'steel3', 'rust')))
    for row, y in enumerate((-.40, -.26, .30, .44)):
        x = -.82
        while x < .80:
            w = r.uniform(.09, .20)
            if abs(x + w / 2) > (.30 if y > -.3 else .1) and r.random() < .74: h = r.uniform(.05, .17); m.box(r.choice(('steel2', 'steel', 'rust', 'dark', 'steel3')), x + w / 2, y, .30, w, .10, h); m.box(r.choice(('top', 'street', 'steel2', 'rust')), x + w / 2, y, .30 + h, w * 1.05, .11, .014); r.random() < .3 and m.box('glow', x + w / 2, y - .05, .33, .03, .01, .025)
            x += w + r.uniform(.02, .06)
    m.beam('rust', (-.84, -.47, .33), (.84, -.47, .33), .02, .03)

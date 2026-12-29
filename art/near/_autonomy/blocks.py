"""乌萨斯的粗体块：试镜头用，不是成品。城的模型（city_*.py）到了就不再用它。半径都是 1，+Y 北，观众在南。"""
import math, random
from citykit import M, poly, inside
PAL = {'junburg': ('#6d7a8c', '#1b2431', '#ffb45a'), 'zelgrad': ('#8b9696', '#2b3838', '#ffc98a'), 'bresk': ('#4a5b76', '#1f2a3c', '#ffc070'), 'mine': ('#57677c', '#232d3a', '#ffd9a0'), 'sentry': ('#4a4f4a', '#23292c', '#8fe0c4'), 'warship': ('#4b5866', '#20272f', '#ff4030')}


def blocks(m, r, o, n, z, s, h, k='wall', gap=.13):
    """成排的围合式楼"""
    y = -1.
    while y < 1:
        x = -1.
        while x < 1:
            if inside((x, y), o) and inside((x + s * .8, y + s * .6), o) and inside((x - s * .8, y - s * .6), o): q = h * r.uniform(.6, 1.5); m.box(k, x, y, z, s, s * .72, q); m.box('glow', x + s * .2, y - s * .37, z + q * .45, s * .3, .008, q * .14) if r.random() < .5 else 0
            x += s + .045
        y += s * .72 + .05


def onion(m, k, x, y, z, w, h):
    m.box('wall', x, y, z, w, w, h); [m.prism(k, poly(8, w * a, 0, x, y), z + h + w * z0, z + h + w * z1, b / a) for z0, z1, a, b in ((0, .35, .55, .82), (.35, .8, .82, .70), (.8, 1.5, .70, .16), (1.5, 2.3, .16, .02))]


def junburg(m):
    r = random.Random(3); o = [(-1, -.35), (-.72, -.70), (.62, -.78), (.96, -.40), (1, .35), (.66, .76), (-.6, .74), (-.98, .4)]; m.prism('deep', o, -.3, .16); m.wall('wall', o, -.3, .54, .05); inn = [(x * .93, y * .93) for x, y in o]; blocks(m, r, inn, 0, .16, .15, .10)
    for i in range(8):
        (x0, y0), (x1, y1) = o[i], o[(i + 1) % 8]; n = int(math.hypot(x1 - x0, y1 - y0) / .06)
        for j in range(n): m.box('deep', x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n, -.3, .022, .022, .51)
    m.prism('wall', poly(8, .30, .39, .05, .1), .16, .30); onion(m, 'glow', .05, .12, .30, .13, .46)
    for a in range(8): c, s_ = math.cos(a * .785), math.sin(a * .785); onion(m, 'glow', .05 + .19 * c, .12 + .17 * s_, .30, .075, .20 + .06 * (a % 2))
    for x, y, h in ((-.62, .3, .62), (.62, -.30, .66), (.70, .40, .5), (-.5, -.42, .5)): m.box('wall', x, y, .16, .07, .07, h)
    for x, y in ((-.42, .50), (-.24, .56), (.42, .55)): m.prism('wall', poly(10, .10, 0, x, y), .16, .60, .72)


def zelgrad(m):
    r = random.Random(5); o = [(-1, -.5), (.3, -.75), (1, -.3), (.9, .5), (-.2, .7), (-.95, .4)]; m.prism('deep', o, -.3, .04); blocks(m, r, o, 0, .04, .17, .14)
    for x, y in ((-.42, -.12), (.12, -.30)): m.prism('wall', poly(4, .17, .785, x, y), .04, .95, .12)
    m.prism('wall', poly(4, .46, .6, .35, .5), .0, .52, .62); m.box('wall', .1, .55, .5, .14, .14, .34); m.box('wall', .5, .5, .55, .5, .10, .16, .5)


def bresk(m):
    r = random.Random(6); o = [(-1, -.7), (.8, -.8), (1, .4), (.4, .8), (-.8, .7)]; m.prism('deep', o, -.3, .03)
    for i in range(6):
        for j in range(5):
            x, y = -.76 + i * .3, -.56 + j * .3
            if inside((x, y), o): h = r.choice((.18, .30, .42, .46)); m.box('wall', x, y, .03, .22, .12 if j % 2 else .20, h); m.box('glow', x + r.uniform(-.06, .06), y - (.062 if j % 2 else .102), .03 + h * r.uniform(.3, .7), .03, .008, .03)


def mine(m):
    r = random.Random(7)
    for _ in range(120):
        x, y = r.uniform(-.95, .95), r.uniform(-.8, .5); m.box('wall', round(x * 7) / 7, round(y * 9) / 9, 0, .13, .08, r.uniform(.04, .08))
    for x, y, a, L, h in ((.25, .10, 2.95, 1.15, .62), (-.45, .50, 3.5, .7, .46)):
        m.prism('wall', poly(4, .10, .785, x, y), 0, h, .5); c, s_ = math.cos(a), math.sin(a); m.beam('wall', (x - c * L * .35, y - s_ * L * .35, h), (x + c * L, y + s_ * L, h + .22), .05, .07)


def sentry(m):
    m.box('wall', -.3, .1, -.2, .34, .34, 1.5); m.box('wall', -.3, .1, 1.3, .42, .42, .2); m.box('wall', .35, .1, -.2, .95, .5, .62)


def warship(m):
    o = [(-1, 0), (-.7, -.17), (.8, -.2), (.98, -.1), (.98, .1), (.8, .2), (-.7, .17)]; m.prism('deep', o, 0, .10); m.prism('wall', o, .10, .26, 1.03); m.box('wall', .12, 0, .26, .5, .2, .14); m.box('wall', .1, 0, .4, .22, .14, .22); m.box('glow', .1, 0, .84, .03, .03, .03)
    for x in (-.02, .2, .5): m.box('wall', x, 0, .4, .025, .025, .44)
    for x in (-.55, -.3, .66): m.box('wall', x, 0, .26, .16, .13, .08); m.beam('wall', (x - .04, 0, .30), (x - .22, 0, .34), .02, .02)

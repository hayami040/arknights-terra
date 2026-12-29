"""萨米各处的粗体块：只为试镜头、占位，不是成品。半径 1，+Y 北，观众在南。"""
import math, random
from citykit import M as _M, poly
class M(_M): pass
PAL = {'chapat': ('#9a6d4a', '#3b2f28', '#ffb45a'), 'zedi': ('#8a6042', '#3a2d25', '#ff9d48'), 'zushu': ('#465d43', '#57483a', '#ffb45a'), 'yanku': ('#39414d', '#1a212b', '#d98f78'), 'shaosuo': ('#4a4038', '#2b2622', '#ffb45a'), 'dujia_e': ('#9a6d4a', '#3b2f28', '#ffb45a'), 'dujia_w': ('#9a6d4a', '#3b2f28', '#ffb45a'), 'yaosai': ('#59616e', '#2a313b', '#ffb45a')}


def shell(m, x, y, z, L, W, a, up=.12, sag=.05, k='wall', n=8):
    """倒扣小船一样的木壳：长 L 宽 W，两头翘起"""
    ca, sa = math.cos(a), math.sin(a); V = []; F = []
    for t in (0, 1):
        for i in range(n + 1):
            u = i / n * 2 - 1; w = W / 2 * (1 - abs(u) ** 2.4 * .92)
            for j in range(-2, 3): v = j / 2; X, Y, Z = u * L / 2, v * w, z + up * u * u + sag * (1 - v * v) - t * .02; V.append((x + ca * X - sa * Y, y + sa * X + ca * Y, Z))
    N = (n + 1) * 5
    for i in range(n):
        for j in range(4): q = i * 5 + j; F += [(q, q + 5, q + 6, q + 1), (N + q, N + q + 1, N + q + 6, N + q + 5)]
    m.add(k, V, F)


def house(m, x, y, L, W, a, tiers=1, z=0):
    for t in range(tiers): s = 1 - .2 * t; h = .13; m.box('deep', x, y, z, L * .55 * s, W * .55 * s, h, a); m.box('glow', x + math.sin(a) * W * .29 * s, y - math.cos(a) * W * .29 * s, z + .05, L * .34 * s, .012, .04, a); shell(m, x, y, z + h, L * s, W * s, a + .25 * (t % 2)); z += h + .05


def chapat(m):
    for p in ([(-.95, -.55), (-.2, -.85), (.55, -.85), (.95, -.35), (.7, -.2), (.2, -.45), (-.5, -.25), (-.85, -.1)], [(-.95, -.1), (-.6, -.1), (-.5, .55), (-.75, .75), (-1, .4)], [(.45, -.2), (.98, -.2), (.95, .45), (.5, .5)], [(-.3, .6), (.35, .55), (.3, .85), (-.25, .9)]): m.prism('wall', p, -.3, .05)
    m.box('wall', -.05, .05, .02, .09, .95, .035, .15); m.box('wall', .12, .12, .02, .75, .08, .035, .1)
    house(m, -.68, .18, .62, .40, .3, 4, .05); house(m, .72, .12, .66, .40, 2.8, 2, .05); house(m, .02, .72, .46, .36, .1, 1, .05); house(m, -.45, -.5, .52, .32, .5, 2, .05); house(m, .5, -.55, .62, .36, -.3, 2, .05); house(m, .02, -.68, .40, .26, .1, 1, .05); house(m, -.85, -.35, .34, .22, 1.1, 1, .05); house(m, .9, -.25, .3, .2, 1.2, 1, .05); house(m, -.5, .62, .36, .24, -.4, 1, .05); house(m, .55, .48, .34, .22, .5, 1, .05)


def trunk(m, x, y, h, r0, r1, k='deep', lean=(0, 0), z=-.2, n=9): m.add(k, [(x + r0 * math.cos(i * 6.2832 / n), y + r0 * math.sin(i * 6.2832 / n), z) for i in range(n)] + [(x + lean[0] + r1 * math.cos(i * 6.2832 / n), y + lean[1] + r1 * math.sin(i * 6.2832 / n), h) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def zedi(m):
    r = random.Random(5); trunk(m, .05, .12, 1.25, .24, .11, 'deep', (.05, .04))
    for a, z, L in ((.3, .85, .55), (2.7, .95, .6), (1.2, 1.1, .4), (4.0, 1.05, .45), (5.3, .9, .4)):
        for i in range(5): t0, t1 = i / 5, (i + 1) / 5; f = lambda t: (.08 + math.cos(a) * L * t, .14 + math.sin(a) * L * t, z + .28 * t ** .7); m.beam('deep', f(t0), f(t1), .05 * (1 - t0) + .01, .05 * (1 - t0) + .01)
    for i in range(15):
        a = i * 2.4; R = .32 + .62 * (i / 15) ** .8; x, y = .05 + R * math.cos(a), .08 + R * math.sin(a) * .9; z = .5 if i < 4 else .14; s = r.uniform(.22, .36); b = a + r.uniform(-.4, .4); ca, sa = math.cos(b), math.sin(b); P = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z)
        m.add('wall', [P(-s, 0, z + .20), P(s, 0, z + .30), P(-s * .7, -s * .62, z), P(s * .7, -s * .62, z + .04), P(-s * .7, s * .62, z), P(s * .7, s * .62, z + .04)], [(0, 2, 3, 1), (1, 5, 4, 0)]); m.box('glow', x, y - .02, z + .02, s * .5, .02, .06, b); m.box('wall', x, y, z - .04, s * 1.7, s * 1.3, .03, b)
    for i in range(9): a = i * .7 + .2; m.beam('wall', (.3 * math.cos(a), .3 * math.sin(a), .06), (math.cos(a) * r.uniform(.8, 1), math.sin(a) * r.uniform(.8, 1), .06), .07, .025)


def zushu(m):
    r = random.Random(6)
    for x, y, h, R in ((-.28, .05, .95, .62), (.42, -.02, .62, .48)):
        trunk(m, x, y, h, .26, .12, 'deep', (.06, 0))
        for i in range(9): a = i * 2.4; q = R * .62 * (i / 9) ** .5; z = h + .28 * R * math.cos(q * 3) + r.uniform(-.12, .12); s = R * r.uniform(.42, .62); m.prism('wall', poly(9, s, i, x + q * math.cos(a), y + q * math.sin(a) * .8), z - .10, z + .04, 1.15); m.prism('wall', poly(9, s * 1.15, i, x + q * math.cos(a), y + q * math.sin(a) * .8), z + .04, z + .24, .5)
    for i in range(8): a = 3.6 + i * .36; m.prism('deep', poly(4, .1, i, .85 * math.cos(a), .7 * math.sin(a)), 0, .26, .1)


def yanku(m):
    r = random.Random(7); s = .085
    for i in range(-11, 12):
        for j in range(-6, 7):
            x, y = (i + .5 * (j % 2)) * s * 1.75, j * s * 1.5 + .12; e = (x / .98) ** 2 + ((y - .12) / .62) ** 2
            if e > 1: continue
            gap = abs(x - .06 + (y - .1) * .15) < .10; h = (.60 * (1 - e) ** .55 * (.72 + .28 * math.exp(-((x + .2) / .4) ** 2)) + .05) * r.uniform(.88, 1.1)
            if gap: h = .06 + .5 * (y > .42) * 0
            m.prism('wall', poly(6, s * 1.0, .52, x, y), -.3, h); m.prism('deep', poly(6, s * .98, .52, x, y), h, h + .004)
    m.box('glow', .06, .5, .02, .12, .02, .3)


def shaosuo(m):
    trunk(m, 0, 0, .8, .09, .04)
    for a, z, L in ((.4, .5, .5), (2.6, .6, .55), (1.4, .75, .4), (4.4, .7, .35)): m.beam('deep', (0, 0, z), (L * math.cos(a), L * math.sin(a), z + .3), .04, .04)
    m.box('wall', .6, -.4, 0, .4, .3, .16)
def dujia_e(m): house(m, -.4, .2, .8, .5, .3, 1); house(m, .5, .1, .8, .5, 2.7, 1); house(m, 0, -.5, .8, .5, .1, 2)
def dujia_w(m): house(m, -.5, .1, .8, .5, .8, 1); house(m, .3, .4, .8, .5, 2.9, 1); house(m, .3, -.45, .8, .5, -.2, 2)
def yaosai(m): m.box('wall', -.5, 0, -.2, .7, .4, .5, .1, .9); m.box('wall', .35, .1, -.2, .8, .4, .42, -.1, .9); m.box('wall', 0, -.3, -.2, .3, .3, .7, .1, .85)

"""沉没的伊比利亚小镇：矮、碎、半埋着，只剩墙根、断拱、一截塔。没有官方画面，只取轮廓（《大地巡旅》说大静谧让半个国家沉进海里）"""
import math, random
from citykit import *
MAT = {'stone': ('#4b6468', .9, 0), 'dark': ('#2a3f45', .9, 0), 'top': ('#5b7674', .9, 0), 'weed': ('#275a4a', .95, 0)}


def broken(m, r, p, q, h, t=.045, gaps=.25):
    """一段残墙：高低参差，中间缺几口"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(2, int(L / .075)); a = math.atan2(q[1] - p[1], q[0] - p[0]); lv = r.uniform(.4, 1.)
    for i in range(n):
        lv = min(1., max(.12, lv + r.uniform(-.26, .24)))
        if r.random() < gaps * .5: continue
        f = (i + .5) / n; z = h * (.18 + .82 * lv); x, y = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f; m.box('stone', x, y, -.3, L / n * 1.02, t, .3 + z, a); m.box('top', x, y, z, L / n * 1.02, t * 1.08, .012, a)


def house(m, r, x, y, w, d, h, a):
    c, s = math.cos(a), math.sin(a); P = [(x + c * i * w / 2 - s * j * d / 2, y + s * i * w / 2 + c * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): r.random() < .9 and broken(m, r, P[i], P[(i + 1) % 4], h * r.uniform(.5, 1.1), gaps=.35)
    if w > .24: broken(m, r, ((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2), ((P[2][0] + P[3][0]) / 2, (P[2][1] + P[3][1]) / 2), h * .7)
    r.random() < .6 and m.box('dark', x, y, -.3, w * .5, d * .5, .3 + .02, a + r.uniform(-.2, .2))


def arches(m, x0, y0, x1, y1, n, h, r, miss=()):
    """一排断拱：柱子、拱，缺几孔"""
    dx, dy = (x1 - x0) / n, (y1 - y0) / n; a = math.atan2(dy, dx); L = math.hypot(dx, dy)
    for i in range(n + 1): k = h * (r.uniform(.45, .8) if i in miss or i - 1 in miss else 1); m.box('stone', x0 + dx * i, y0 + dy * i, -.3, .05, .055, .3 + k, a); m.box('top', x0 + dx * i, y0 + dy * i, k, .06, .065, .015, a)
    for i in range(n):
        if i in miss: continue
        P = [(x0 + dx * (i + .5) - math.cos(t) * dx * .5, y0 + dy * (i + .5) - math.cos(t) * dy * .5, h * .78 + math.sin(t) * L * .42) for t in [math.pi * j / 6 for j in range(7)]]
        for p, q in zip(P, P[1:]): m.beam('stone', p, q, .05, .04)
        m.box('top', x0 + dx * (i + .5), y0 + dy * (i + .5), h * .78 + L * .42, L * .9, .055, .035, a)


def stump(m, r, x, y, w, h, n=8):
    """一截断塔：上口斜着断开"""
    pts = poly(n, w, .3, x, y); inn = poly(n, w * .68, .3, x, y)
    for i in range(n): j = (i + 1) % n; k = h * (.62 + .38 * math.cos(2 * math.pi * i / n - 2.2)) * r.uniform(.88, 1.08); m.prism('stone', [pts[i], pts[j], inn[j], inn[i]], -.3, k); m.prism('top', [pts[i], pts[j], inn[j], inn[i]], k, k + .016)
    m.prism('dark', inn, -.3, h * .25)
    for z in (.30, .55): m.wall('top', poly(n, w * 1.07, .3, x, y), h * z, .02, .1)


def rubble(m, r, n, R):
    for _ in range(n): a, p = r.uniform(0, 6.28), R * math.sqrt(r.random()); s = r.uniform(.018, .05); m.box(r.choice(('stone', 'dark', 'top')), p * math.cos(a), p * math.sin(a), -.05, s, s * r.uniform(.5, 1), .05 + s * r.uniform(.2, .7), r.uniform(0, 3))


def street(m, r, P):
    """断路：一段一段的石板，中间断开"""
    for p, q in zip(P, P[1:]):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); n = int(L / .07)
        for i in range(n):
            if r.random() < .30: continue
            f = (i + .5) / n; m.box('dark', p[0] + (q[0] - p[0]) * f + r.uniform(-.01, .01), p[1] + (q[1] - p[1]) * f, -.05, .06, .10, .05 + r.uniform(.008, .022), a + r.uniform(-.06, .06))

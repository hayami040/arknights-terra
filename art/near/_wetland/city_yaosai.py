"""战士守的要塞：没有官方画面，只在雪山北脚压几块半埋在雪里的矮石头，不画墙、不点灯。"""
import random
from citykit import *
MAT = {'rock': ('#38424f', .95, 0), 'dark': ('#1d2530', .95, 0), 'snow': ('#cdd4df', .95, 0)}
def slab(m, r, x, y, w, d, h, a, k='rock'):
    """一块风化的石头：不规则八边形，顶上斜着、盖半边雪"""
    n = 9; ca, sa = math.cos(a), math.sin(a); P = []
    for i in range(n): t = i * 6.2832 / n; q = r.uniform(.78, 1.12); X, Y = w / 2 * q * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), d / 2 * q * math.copysign(abs(math.sin(t)) ** .7, math.sin(t)); P.append((x + ca * X - sa * Y, y + sa * X + ca * Y))
    tz = [h * r.uniform(.72, 1.08) for _ in P]; cx, cy = x, y; T = [(cx + (p[0] - cx) * .70, cy + (p[1] - cy) * .66, z) for p, z in zip(P, tz)]; m.add(k, [(px, py, -.4) for px, py in P] + T, [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    m.add('snow', [(cx + (p[0] - cx) * 1.0, cy + (p[1] - cy) * .96 + d * .03, p[2] + .018) for p in T], [tuple(range(n))])
def build(m):
    r = random.Random(3)
    for x, y, w, d, h, a in ((-.62, .10, .80, .50, .16, .12), (.22, .22, .96, .52, .20, -.10), (.86, -.04, .44, .40, .13, .2), (-.12, -.20, .52, .30, .10, .4), (-1.05, -.06, .36, .34, .09, -.3), (.48, -.26, .40, .26, .08, .1)): slab(m, r, x, y, w, d, h, a)

"""城南的沉没残镇：一排断拱、一截断塔，几处塌剩一两面的墙，半埋在沙里。离镜头近，墙要有高度，别看成一张平面图"""
from ruins import *


def corner(m, r, x, y, w, d, h, a):
    """只剩一个墙角：背后那面高，侧面往前塌下去"""
    c, s = math.cos(a), math.sin(a); q = lambda i, j: (x + c * i * w - s * j * d, y + s * i * w + c * j * d); n = 7
    for i in range(n): k = h * (1 - .55 * (i / (n - 1)) ** 1.3) * r.uniform(.82, 1.08); p = q(-.5 + (i + .5) / n, .5); m.box('stone', *p, -.3, w / n * 1.04, .07, .3 + k, a); m.box('top', *p, k, w / n * 1.04, .072, .012, a)
    for i in range(5): k = h * (1 - .20 * i) * r.uniform(.7, .95); p = q(-.5, .5 - (i + .5) / 6); m.box('stone', *p, -.3, .07, d / 6 * 1.04, .3 + k, a); m.box('top', *p, k, .072, d / 6 * 1.04, .012, a)
    p = q(.0, .5); m.box('dark', p[0] + s * .037, p[1] - c * .037, h * .22, w * .16, .012, h * .30, a)


def build(m):
    r = random.Random(52); A = -.20; T = lambda x, y: (x * math.cos(A) - y * math.sin(A), x * math.sin(A) + y * math.cos(A)); arches(m, *T(-.86, .16), *T(.36, .16), 5, .58, r, miss=(3,)); stump(m, r, *T(.66, .30), .19, 1.02)
    corner(m, r, *T(-.52, -.44), .46, .36, .40, A); corner(m, r, *T(.22, -.50), .40, .34, .50, A + .06); corner(m, r, *T(-.10, .74), .50, .34, .42, A - .04); corner(m, r, *T(.70, -.34), .30, .26, .28, A + .1)
    rubble(m, r, 90, .92)

"""莱塔尼亚的粗体块：试镜头用，城的模型没到时顶着用，不是成品。大形照 城的清单.md：主城双塔加柱廊环，大学一簇哥特尖塔，维谢海姆的上大下小音乐厅，乌提卡一座老塔加钟楼，北方城镇陡屋顶加一根尖塔，费尔斯一座旧塔。
半径都是 1，+Y 北，观众在南"""
import math, random
from citykit import M as _M, poly, inside
M = _M
PAL = {'cuilin': ('#ae9d92', '#4d4650', '#c99a66'), 'ludwig': ('#8d7f7c', '#3a2c2e', '#c99a66'), 'visheim': ('#8a8088', '#38323c', '#d86a50'), 'utica': ('#7d7274', '#3a3238', '#b98a5e'), 'north': ('#6f625e', '#2e272b', '#d09a5a'), 'fels': ('#6c6670', '#2c2a33', '#b98a5e')}


def gable(m, k, x, y, z, w, d, h, rh, a=0):
    """一间双坡顶的屋：屋脊沿 w 方向"""
    m.box(k, x, y, z, w, d, h, a); ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D = w * .54, d * .56; q = z + h
    m.add(k, [T(-W, -D, q), T(W, -D, q), T(W, D, q), T(-W, D, q), T(-W, 0, q + rh), T(W, 0, q + rh)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])


def spire(m, k, x, y, z, w, h, tip, n=8):
    """塔身加尖顶"""
    m.prism(k, poly(n, w, math.pi / n, x, y), z, z + h, .86); m.prism(k, poly(n, w * 1.05, math.pi / n, x, y), z + h, z + h + tip, .03)


def roofs(m, r, pts, step, h, skip=lambda x, y: False, k='wall', red=0.0, jit=.18):
    """顺着街排的低平屋顶，朝向一致"""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; y = min(ys)
    while y < max(ys):
        x = min(xs) + r.uniform(0, step)
        while x < max(xs):
            w = step * r.uniform(.7, 1.7)
            if inside((x + w / 2, y), pts) and not skip(x + w / 2, y): gable(m, 'red' if r.random() < red else k, x + w / 2, y + r.uniform(-jit, jit) * step * .4, .02, w * .88, step * .78, h * r.uniform(.6, 1.5), h * r.uniform(.3, .8), 0 if r.random() < .7 else math.pi / 2)
            x += w
        y += step * 1.08


def cuilin(m):
    r = random.Random(3); o = [(.97 * math.cos(a) * q, .97 * math.sin(a) * q) for a, q in zip([.1, .62, 1.12, 1.62, 2.2, 2.75, 3.3, 3.85, 4.4, 4.95, 5.55], [1, .97, 1, .95, 1, .98, 1, .96, 1, 1, .97])]; m.prism('deep', o, -.3, .02); m.wall('wall', o, -.05, .10, .018)
    cx, cy, R = 0, -.06, .40; ins = lambda x, y: math.hypot(x - cx, y - cy) < R + .05 or (abs(x) < .28 and .1 < y < .52)
    roofs(m, r, [(x * .96, y * .96) for x, y in o], .058, .035, ins, red=.05)
    for i in range(72):                                                  # 柱廊环，北边让出双塔
        a = math.radians(90 + 24 + i * (360 - 48) / 71); x, y = cx + R * math.cos(a), cy + R * math.sin(a); m.box('wall', x, y, 0, .013, .05, .105, a + math.pi / 2)
    for i in range(60):
        a0, a1 = (math.radians(90 + 22 + j * (360 - 44) / 60) for j in (i, i + 1)); P = lambda a, q: (cx + q * math.cos(a), cy + q * math.sin(a)); m.prism('wall', [P(a0, R - .028), P(a0, R + .028), P(a1, R + .028), P(a1, R - .028)][::-1], .10, .135)
    m.prism('deep', poly(40, R - .03, 0, cx, cy), 0, .012)
    x, y = -.135, .30; m.prism('wall', poly(16, .085, 0, x, y), 0, .16, .9); m.prism('wall', poly(16, .068, 0, x, y), .1, 1.14, .94); m.prism('wall', poly(16, .064, 0, x, y), 1.14, 1.22, 1.35); m.wall('wall', poly(16, .088, 0, x, y), 1.22, .05, .3); m.box('red', x, y - .078, .30, .13, .02, .07)
    x, y = .135, .33; m.prism('deep', poly(8, .10, .39, x, y), 0, .2, .85); m.prism('deep', poly(8, .058, .39, x, y), .15, .95, 1.42, (x, y)); m.prism('deep', poly(8, .082, .39, x, y), .95, 1.08, .55); m.prism('deep', poly(8, .042, .39, x, y), 1.08, 1.56, .03)
    m.beam('wall', (-.07, .305, .62), (.07, .325, .62), .035, .035)
    for q in range(9): a = q * .7; spire(m, 'wall', .135 + .13 * math.cos(a), .33 + .10 * math.sin(a), 0, .013, .14, .16, 6)
    for _ in range(46):
        a, q = r.uniform(0, 6.28), r.uniform(.52, .9); x, y = q * math.cos(a), q * math.sin(a)
        if not ins(x, y): spire(m, 'wall', x, y, 0, r.uniform(.010, .016), r.uniform(.07, .12), r.uniform(.08, .15), 6)
    for x, y, h in ((-.72, .30, .52), (.70, .20, .60), (.42, .72, .40), (-.40, .74, .36), (.78, -.28, .36), (-.76, -.26, .34)): spire(m, 'wall', x, y, 0, .034, h, h * .3)
    for _ in range(130):
        a, q = r.uniform(0, 6.28), r.uniform(.46, .9); x, y = q * math.cos(a), q * math.sin(a); ins(x, y) or m.box('glow', x, y, .02, .010, .010, .03)


def ludwig(m):
    r = random.Random(4); o = poly(9, .96, .2); m.prism('deep', o, -.3, .03); roofs(m, r, [(x * .92, y * .92) for x, y in o], .13, .07, lambda x, y: math.hypot(x * .9, y - .1) < .42)
    gable(m, 'wall', 0, .12, .02, .62, .26, .26, .16); gable(m, 'wall', -.02, .12, .02, .22, .60, .26, .16)
    for x, y, w, h, t in ((-.05, -.22, .085, .62, .72), (.24, .02, .06, .50, .58), (-.34, .16, .07, .46, .40), (.40, .26, .05, .36, .42), (.02, .40, .055, .5, .46), (-.52, -.12, .04, .26, .34)):
        spire(m, 'wall', x, y, .02, w, h, t); [spire(m, 'wall', x + sx * w, y + sy * w, .02, w * .22, h * 1.0, t * .28, 4) for sx in (-1, 1) for sy in (-1, 1)]
    for _ in range(12): m.box('glow', r.uniform(-.6, .6), r.uniform(-.7, .3), .04, .02, .02, .05)


def visheim(m):
    r = random.Random(6); o = [(-.95, -.55), (-.3, -.92), (.6, -.88), (.98, -.3), (.9, .5), (.35, .88), (-.55, .9), (-.98, .3)]; m.prism('deep', o, -.3, .03); roofs(m, r, [(x * .93, y * .93) for x, y in o], .12, .10, lambda x, y: abs(x) < .56 and -.66 < y < .46)
    y0 = -.02; m.prism('deep', poly(10, .16, 0, 0, y0), .03, .16, 1.0); m.prism('deep', poly(12, .20, 0, 0, y0), .16, .30, 2.0); m.prism('wall', poly(12, .36, 0, 0, y0), .30, .52); m.prism('wall', poly(12, .25, 0, 0, y0), .52, .74); m.prism('wall', poly(8, .13, 0, .03, y0), .74, .95); m.box('wall', .02, y0, .9, .09, .09, .22)
    for i in range(26): a = math.pi + i * math.pi / 25; m.box('wall', .37 * math.cos(a), y0 + .37 * math.sin(a), .32, .025, .025, .24, a)
    for a0, a1, R, z0, z1 in ((3.5, 4.5, .43, .24, .56), (4.75, 5.35, .43, .24, .60), (5.9, 6.9, .42, .26, .52), (3.9, 4.6, .29, .55, .80)):
        P = lambda a, q: (q * math.cos(a), y0 + q * math.sin(a)); n = 6
        for i in range(n): b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; m.prism('glow', [P(b0, R), P(b1, R), P(b1, R - .02), P(b0, R - .02)], z0, z1)


def utica(m):
    r = random.Random(7); o = poly(8, .95, .3); m.prism('deep', o, -.3, .03); roofs(m, r, [(x * .92, y * .92) for x, y in o], .14, .08, lambda x, y: math.hypot(x, y - .15) < .26)
    m.prism('wall', poly(8, .20, .39, 0, .15), 0, .3, .8); m.prism('wall', poly(8, .13, .39, 0, .15), .25, 1.05, .9); m.prism('wall', poly(8, .15, .39, 0, .15), 1.05, 1.15); m.prism('wall', poly(8, .12, .39, 0, .15), 1.15, 1.5, .05)
    for i in range(11): a = i * .571 + .2; q = r.uniform(.42, .78); spire(m, 'wall', q * math.cos(a), q * math.sin(a), 0, .045, r.uniform(.26, .40), r.uniform(.24, .34), 6)
    for _ in range(14): m.box('glow', r.uniform(-.6, .6), r.uniform(-.7, .3), .05, .025, .025, .05)


def north(m):
    r = random.Random(9); o = poly(11, .95, .1); roofs(m, r, o, .15, .09, lambda x, y: math.hypot(x, y - .05) < .22 or r.random() < .25); gable(m, 'wall', 0, .08, 0, .34, .2, .2, .16); spire(m, 'wall', .02, .02, 0, .07, .5, .85)
    for x, y in ((-.5, .3), (.48, -.25), (.4, .45)): spire(m, 'wall', x, y, 0, .035, .3, .34, 6)
    for _ in range(24): m.box('glow', r.uniform(-.8, .8), r.uniform(-.8, .6), .04, .025, .02, .05)


def fels(m):
    r = random.Random(12); m.prism('wall', poly(8, .32, .39), -.2, .4, .75); m.prism('wall', poly(8, .21, .39), .35, 1.5, .86); m.wall('wall', poly(8, .24, .39), 1.5, .14, .3); m.prism('wall', poly(8, .15, .39), 1.5, 1.95, .1); roofs(m, r, poly(7, .92, .5), .22, .14, lambda x, y: math.hypot(x, y) < .4 or r.random() < .35)
    for _ in range(5): m.box('glow', r.uniform(-.6, .6), r.uniform(-.7, -.2), .06, .04, .03, .06)

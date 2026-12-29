"""东国几座城和小地方的粗体块（试镜头用，不是成品）。大形照 docs/near-art/higashi.md 第 5 节和官方图定；半径都是 1，+X 东，+Y 北，观众在南。
材质只能用：wall deep glow red rock snow lake deck（scene.py 里写死的）。wall 是墙和浅色屋顶，deep 是黑瓦和暗墙，deck 是砂地和石板。"""
import math, random
from citykit import M, poly, inside
PAL = {'yuji': ('#8f918a', '#2c2d2d', '#ffe2b0'), 'jinja': ('#c9c8bd', '#2f322c', '#ffe2b0'), 'luhua': ('#8d8264', '#3c3a2c', '#ffd9a0'), 'suochuan': ('#7d8790', '#363d45', '#e8eef5'), 'shansi': ('#3a3d3c', '#2c2d2d', '#ffe2b0'), 'siyuan': ('#3a3d3c', '#2c2d2d', '#ffe2b0')}
BOARD = [(-.60, -.80), (.52, -.80), (.96, -.34), (.96, .52), (.74, .72), (-.70, .72), (-.94, .50), (-.94, -.46)]


def gable(m, k, x, y, z, w, d, h, a=0):
    """两坡顶：屋脊沿 w 方向"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D = w / 2, d / 2
    m.add(k, [T(-W, -D, z), T(W, -D, z), T(W, D, z), T(-W, D, z), T(-W, 0, z + h), T(W, 0, z + h)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)])


def cone(m, x, y, z, r, h, k='rock'): m.prism(k, poly(7, r, .3, x, y), z, z + h, .06)


def yuji(m):
    r = random.Random(7); m.prism('deep', BOARD, -.3, .07); m.wall('wall', BOARD, .07, .012, .035)
    # 大社：城中心偏北，一组最大的屋顶压在西北侧，浅色空地在东南侧，一圈柏树
    m.box('deck', .02, .12, .07, .60, .46, .012)
    for x, y, w, d, h, k in ((-.08, .26, .34, .16, .10, 'wall'), (-.08, .26, .22, .10, .19, 'wall'), (-.24, .10, .12, .22, .06, 'deep'), (.20, .28, .14, .10, .06, 'deep'), (.02, -.08, .16, .06, .05, 'deep')): m.box('deep', x, y, .08, w * .8, d * .75, h); m.roof(k, x, y, .08 + h, w, d, .08, ridge=.6)
    for i in range(46):
        a = i / 46 * 2 * math.pi; x, y = .02 + .37 * math.cos(a), .12 + .29 * math.sin(a)
        if (y > -.06 or abs(x) > .12) and not .3 < a < 1.5: cone(m, x, y, .07, .024, r.uniform(.06, .11))
    # 仁田街：从大社直通南沿，街上两道黑钢桁架，西侧一座橙红楼阁；东边高楼多，西南角让给锻冶町
    m.box('deck', .02, -.46, .07, .12, .66, .006)
    for y in (-.60, -.30):
        for x in (-.07, .11): m.box('deep', x, y, .07, .024, .03, .17)
        m.box('deep', .02, y, .21, .23, .03, .022); m.box('deep', .02, y, .275, .23, .03, .022); [m.beam('deep', (-.08 + .05 * i, y, .23), (-.03 + .05 * i, y, .28), .02, .015) for i in range(4)]
    for i, w in enumerate((.12, .105, .11, .09, .095, .065)): z = .07 + i * .062; m.box('red', -.12, -.46, z, w * .72, w * .72, .062); m.box('red', -.12, -.46, z + .05, w * 1.25, w * 1.25, .012)
    m.prism('red', poly(4, .065, math.pi / 4, -.12, -.46), .44, .52, .1)
    for x in [-.42 + .092 * i for i in range(15)]:
        for y in (-.70, -.60, -.50, -.40, -.30, -.20):
            if not inside((x, y), [(a * .93, b * .93) for a, b in BOARD]) or abs(x - .02) < .10 or (abs(x + .12) < .08 and abs(y + .46) < .07): continue
            g = math.exp(-((x - .50) / .24) ** 2) * math.exp(-((y + .34) / .24) ** 2) + .45 * math.exp(-((x + .30) / .14) ** 2); h = (.05 + .36 * g) * r.uniform(.55, 1.4); m.box('wall', x, y, .07, .066 * r.uniform(.8, 1.1), .066 * r.uniform(.8, 1.1), h); r.random() < .5 and m.box('glow', x, y - .036, .07 + h * .5, .03, .004, h * .16)
    for x, y, h in ((.42, -.36, .64), (.56, -.22, .52), (-.30, -.24, .46), (.68, -.40, .40)): m.box('wall', x, y, .07, .10, .09, h); m.box('deep', x, y, .07 + h, .06, .05, .03); m.box('glow', x + .01, y - .046, .07 + h * .6, .06, .006, .07)
    # 旧街：北边几排两层黑瓦木屋；东西两侧也是矮屋
    for j, y in enumerate((.66, .58, .50, .42)):
        x = -.62
        while x < .72:
            w = r.uniform(.07, .11)
            if not (abs(x) < .42 and y < .48): m.box('wall', x, y, .07, w * .9, .045, .035); gable(m, 'deep', x, y, .105, w, .062, .03)
            x += w + .012
    for sx in (-1, 1):
        for y in (.32, .22, .12, .02, -.08):
            x = .46
            while x < .90: w = r.uniform(.06, .10); m.box('wall', sx * x, y, .07, w * .9, .05, .05); gable(m, 'deep', sx * x, y, .12, w, .066, .028); x += w + .012
    # 锻冶町：西南角靠河，推平的泥地，一座快封顶的新楼，一台塔吊
    m.prism('deck', [(-.60, -.76), (-.44, -.76), (-.44, -.16), (-.90, -.16), (-.90, -.45)], .07, .075); m.box('wall', -.68, -.34, .07, .15, .13, .32); m.box('deep', -.68, -.34, .39, .11, .09, .03); m.box('red', -.54, -.42, .07, .018, .018, .52); m.beam('red', (-.46, -.44, .57), (-.86, -.36, .57), .016, .016)
    for i in range(150):                                                                     # 城下町：板脚下一圈矮房
        n = r.uniform(1.03, 1.10); e = r.randrange(8); p, q = BOARD[e], BOARD[(e + 1) % 8]; t = r.random(); x, y = (p[0] + (q[0] - p[0]) * t) * n, (p[1] + (q[1] - p[1]) * t) * n; m.box('deep', x, y, -.1, .04, .035, .13)


def jinja(m):
    r = random.Random(5); m.prism('deck', poly(14, .80), -.3, .03)
    for x, y, w, d, h, rh, k in ((-.18, .16, .74, .42, .14, .30, 'wall'), (-.10, .52, .36, .26, .20, .20, 'wall'), (.42, .44, .40, .22, .08, .14, 'wall'), (-.62, .10, .24, .26, .10, .22, 'red')): m.box('deep', x, y, .03, w * .72, d * .7, h); m.roof(k, x, y, .03 + h, w, d, rh, ridge=.5, lift=.3)
    for i in range(34):
        a = r.uniform(.1, math.pi + .5); q = r.uniform(.80, 1.0)
        cone(m, q * math.cos(a), q * math.sin(a), 0, .085, r.uniform(.10, .18) if .9 < a < 1.7 else r.uniform(.34, .60))
    cone(m, .34, .02, .03, .11, .52); m.prism('red', poly(9, .20, 0, -.62, -.16), .18, .46, .6); m.box('deep', -.62, -.16, 0, .03, .03, .2); m.prism('lake', poly(9, .19, 0, .56, -.42), .0, .035)


def luhua(m):
    N = math.pi / 2
    for x, y, w, d, h, a in ((-.30, .06, .62, .56, .56, N + .12), (.30, .22, .54, .48, .46, N + .02), (.52, -.30, .30, .26, .26, N + .15), (-.62, -.46, .26, .24, .24, N)): m.box('deep', x, y, -.1, w * .9, d * .62, .24, a); gable(m, 'wall', x, y, .06, w, d, h, a)
    r = random.Random(3); m.prism('deck', poly(11, .62, 0, 0, -.10), -.2, .02)
    for i in range(24): a = r.uniform(-.7, 3.9); q = r.uniform(.78, 1.0); m.prism('red', poly(7, r.uniform(.09, .15), 0, q * math.cos(a), q * math.sin(a)), .02, r.uniform(.2, .34), .5)


def suochuan(m):
    r = random.Random(9); o = [(-.90, -.62), (.70, -.62), (.94, -.30), (.94, .56), (-.72, .56), (-.90, .36)]; m.prism('deep', o, -.3, .10)
    for x in (-.62, -.24, .14, .52):
        for y in (-.36, .02, .36): m.box('wall', x, y, .10, .30, .22, .12 * r.uniform(.7, 1.4)); gable(m, 'deep', x, y, .24, .30, .24, .05)
    for x, y, h in ((-.44, .20, .52), (-.32, .20, .46), (.34, .22, .56)): m.prism('wall', poly(8, .035, 0, x, y), .1, h, .8)
    m.box('deep', .70, -.1, .1, .03, .03, .42); m.beam('deep', (.40, -.1, .50), (.86, -.1, .50), .03, .03)


def shansi(m): m.box('wall', 0, 0, -.1, .8, .5, .35); m.roof('deep', 0, 0, .25, 1.3, .9, .5, lift=.3); m.box('wall', .7, -.4, -.1, .4, .3, .3); m.roof('deep', .7, -.4, .2, .7, .5, .3, lift=.3)
siyuan = shansi

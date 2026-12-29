"""拉特兰试镜头用的粗体块。主城的外形就是远景那三格地砖：半径 1 = 20 个地图单位时，三个正六边形（边长 0.5）正好盖住三格。
搭城的人要用的大形也在这里：城墙、大教堂、圣像、街区各在哪。"""
import math, random
from citykit import M, poly, inside
R3 = math.sqrt(3) / 2
CEN = [(0, .5), (-.5 * R3, -.25), (.5 * R3, -.25)]                       # 北格、西南格、东南格的中心
def trefoil(s=1.0):
    """三格并起来的外轮廓，逆时针；s 是整体放大"""
    P = [(0, 1), (-.5 * R3, .75), (-.5 * R3, .25), (-R3, 0), (-R3, -.5), (-.5 * R3, -.75), (0, -.5), (.5 * R3, -.75), (R3, -.5), (R3, 0), (.5 * R3, .25), (.5 * R3, .75)]
    return [(x * s, y * s) for x, y in P]
PAL = {'laterano': ('#e9e6dc', '#5f7189', '#ffe3a0'), 'requiem': ('#b89a78', '#5f6b3a', '#ffe9b0'), 'ambrosius': ('#8f8a9c', '#4a4c58', '#ffd9a0'), 'farm': ('#a9a59c', '#8a3f34', '#ffe0a0'), 'mine': ('#8c8779', '#4c4a44', '#ffe0a0')}


def houses(m, r, pts, n, z, s, h, k='wall', cut=()):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    for _ in range(n):
        p = (r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys)))
        if inside(p, pts) and not any(math.hypot(p[0] - a, p[1] - b) < c for a, b, c in cut): m.box(k, *p, z, s * r.uniform(.6, 1.6), s * r.uniform(.6, 1.6), h * r.uniform(.4, 1.6))


def laterano(m):
    r = random.Random(3); o = trefoil(1.015); m.prism('wall', o, -.34, .05); q = trefoil(.94); n = len(o)
    for i in range(n): j = (i + 1) % n; m.prism('wall', [o[i], o[j], q[j], q[i]], .05, .11)
    m.prism('deep', trefoil(.93), .05, .056); cut = [(-.10, .50, .36), (.20, 0, .15)]
    for c in CEN: h = [(c[0] + x, c[1] + y) for x, y in poly(6, .42, math.pi / 6)]; houses(m, r, h, 260, .05, .055, .07, 'wall', cut); houses(m, r, h, 70, .05, .05, .09, 'deep', cut)
    m.box('wall', -.13, .58, .05, .42, .26, .32, 0, .86); m.box('wall', -.13, .45, .05, .18, .08, .38, 0, .7); m.box('deep', -.01, .73, .05, .13, .10, .54); m.box('wall', -.09, .73, .05, .04, .10, .47)
    m.prism('wall', poly(12, .02, 0, -.26, .30), .05, .42)
    m.prism('wall', poly(10, .11, 0, .20, 0), .05, .22, .8); m.prism('wall', poly(8, .07, 0, .20, 0), .22, .66, .45); m.prism('wall', poly(8, .035, 0, .20, 0), .66, .82, .6)
    for a in range(6): t = a * math.pi / 3 + .5; m.beam('wall', (.20, 0, .73), (.20 + .13 * math.cos(t), .06 * math.sin(t), .73 + .05 * math.sin(t) + .03), .03, .02)


def requiem(m):
    r = random.Random(5); m.box('wall', .1, .1, 0, .95, .34, .26); m.box('wall', .34, .02, 0, .20, .20, .52); m.prism('wall', poly(8, .05, 0, -.42, -.18), 0, 1.05, .3)
    p = poly(24, .20, 0, -.42, -.18); [m.beam('glow', (*p[i], .86), (*p[(i + 1) % 24], .86), .025, .025) for i in range(24)]; houses(m, r, poly(12, .8), 90, 0, .035, .04)


def ambrosius(m):
    r = random.Random(7); m.prism('deep', poly(18, .55), -.3, .16, .8)
    for x, y, w, h in ((-.06, .10, .22, 1.25), (.13, .06, .22, 1.02), (.0, .24, .3, .8), (-.24, .14, .14, .62), (.28, .16, .12, .66), (-.42, .10, .09, .5), (.5, .12, .09, .5)): m.box('wall', x, y, .05, w, w * .8, h, 0, .94)
    for x0, x1, y in ((-.95, -.45, -.18), (.42, .72, -.10), (.80, 1.0, -.22)):
        m.box('wall', (x0 + x1) / 2, y, .30, x1 - x0, .07, .06); k = max(2, round((x1 - x0) / .13)); [m.box('wall', x0 + (x1 - x0) * i / k, y, -.1, .035, .07, .42) for i in range(k + 1)]
    houses(m, r, poly(18, .98), 260, -.03, .07, .07, 'wall', [(0, .1, .4)]); houses(m, r, poly(18, .95), 50, -.03, .07, .08, 'deep', [(0, .1, .4)])


def farm(m):
    for x, y, w, d, h, k in ((-.5, .2, .6, .16, .16, 'wall'), (.2, .3, .5, .2, .2, 'wall'), (.62, -.05, .34, .2, .2, 'deep'), (-.1, -.3, .5, .16, .15, 'wall'), (.75, .35, .2, .2, .3, 'wall')): m.box(k, x, y, -.2, w, d, h + .2)


def mine(m):
    m.box('wall', 0, 0, -.2, .5, .4, .5); m.box('deep', .5, .2, -.2, .4, .3, .4); m.box('wall', -.5, -.3, -.2, .3, .5, .4); m.box('deep', -.1, .45, -.2, .14, .14, 1.0)

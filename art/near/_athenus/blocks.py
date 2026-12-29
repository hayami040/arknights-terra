"""米诺斯试镜头用的粗体块，不是成品。半径 1，+X 东，+Y 北，观众在南。雅赛努斯照 Avg_69_i01.png 和 5_178 的摆法：正中偏后高崖神殿，左小剧场，右大剧场，前面红瓦老城，右端引水桥，外圈白墙"""
import math, random
from citykit import M, poly, inside
PAL = {'athenus': ('#e4dfcf', '#4a4238', '#c9a56a'), 'ferry': ('#e4dfcf', '#6b5a48', '#fdbc95'), 'pasture': ('#dcd3bd', '#5a4a3a', '#b67d52'), 'corinthia': ('#c9b394', '#5b4f42', '#b67d52'), 'marsh': ('#7a6a58', '#33302c', '#7a6a58'), 'village': ('#c9b394', '#5b4f42', '#b67d52')}
# 外墙的轮廓：照三格版图的外沿，一后两前
WALL = [(.50, .80), (.0, 1.06), (-.50, .80), (-.52, .26), (-.99, -.04), (-1.0, -.62), (-.50, -.92), (.0, -.66), (.50, -.92), (.99, -.62), (.99, -.04), (.52, .26)]


def fan(m, k, x, y, r0, r1, a0, a1, n, z, dz):
    """扇贝形看台：一圈圈往外升"""
    for i in range(n):
        ra, rb = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        for j in range(14): t0, t1 = a0 + (a1 - a0) * j / 14, a0 + (a1 - a0) * (j + 1) / 14; m.prism(k, [(x + ra * math.cos(t0), y + ra * math.sin(t0)), (x + rb * math.cos(t0), y + rb * math.sin(t0)), (x + rb * math.cos(t1), y + rb * math.sin(t1)), (x + ra * math.cos(t1), y + ra * math.sin(t1))], -.1, z + dz * i)


def temple(m, x, y, z, w, d, h, a=0):
    ca, sa = math.cos(a), math.sin(a); P = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    m.box('wall', x, y, z, w * 1.12, d * 1.1, .03, a); m.box('deep', x, y, z + .03, w * .72, d * .8, h * .66, a)
    for i in range(7):
        for v in (-d * .46, d * .46): m.box('wall', *P(-w * .47 + w * .94 * i / 6, v), z + .03, w * .06, w * .06, h * .66, a)
    for i in range(1, 5):
        for u in (-w * .47, w * .47): m.box('wall', *P(u, -d * .46 + d * .92 * i / 5), z + .03, w * .06, w * .06, h * .66, a)
    z1 = z + .03 + h * .66; m.box('wall', x, y, z1, w * 1.06, d * 1.04, h * .10, a); z2 = z1 + h * .10; q = [P(-w * .55, -d * .54), P(w * .55, -d * .54), P(w * .55, d * .54), P(-w * .55, d * .54), P(0, -d * .54), P(0, d * .54)]
    m.add('wall', [(*q[i], z2) for i in range(4)] + [(*q[4], z2 + h * .26), (*q[5], z2 + h * .26)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)])


def houses(m, r, pts, n, z, s, h, roof='glow', hole=None):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    for _ in range(n):
        p = (r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys)))
        if inside(p, pts) and not (hole and inside(p, hole)): w, d, q = s * r.uniform(.7, 1.4), s * r.uniform(.7, 1.3), h * r.uniform(.6, 1.5); m.box('wall', *p, z, w, d, q, .2); m.box(roof, *p, z + q, w * 1.1, d * 1.1, h * .35, .2, .45)


def athenus(m):
    r = random.Random(7); m.prism('deep', WALL, -.3, .04); n = len(WALL)
    for i in range(n):
        (x0, y0), (x1, y1) = WALL[i], WALL[(i + 1) % n]; m.beam('wall', (x0, y0, -.2), (x1, y1, -.2), .05, .34); m.box('wall', x0, y0, -.2, .10, .10, .44)
    c = [(x * .47, .47 + y * .43) for x, y in poly(11, 1, .2)]; m.prism('rock', c, 0, .40, .94); m.wall('wall', [(x * .46, .47 + y * .42) for x, y in poly(16, 1)], .38, .06, .06)
    for i, q in enumerate((.34, .29, .24)): m.prism('wall', poly(28, q, 0, .02, .50), .40, .43 + .03 * i)
    temple(m, .02, .50, .49, .28, .38, .27, .35); m.box('wall', -.22, .70, .40, .22, .14, .38, .35); m.box('wall', .20, .34, .44, .025, .025, .46)
    houses(m, r, [(-.40, .22), (.40, .22), (.36, .34), (-.36, .34)], 24, .40, .06, .05, 'wall')
    fan(m, 'wall', -.70, -.12, .07, .22, 0, math.pi * 1.1, 6, .06, .018); fan(m, 'wall', .62, .0, .10, .31, -.3, math.pi * .95, 8, .10, .026); temple(m, .60, -.16, .06, .22, .12, .18, .1)
    houses(m, r, [(-.75, -.72), (-.45, -.82), (-.02, -.58), (.02, -.05), (-.36, -.05), (-.42, -.35)], 150, .04, .055, .07); houses(m, r, [(.12, -.60), (.50, -.82), (.92, -.56), (.92, -.24), (.20, -.26)], 90, .04, .065, .08); houses(m, r, [(-.92, .0), (-.55, .2), (-.52, .02), (-.80, -.1)], 26, .04, .05, .06)
    for x, y, h in ((.80, -.34, .52), (.88, -.42, .42), (.74, -.44, .36)): m.prism('snow', poly(12, .045, 0, x, y), 0, h)
    for i in range(11): x = .86 + i * .07; m.box('wall', x, .16 + i * .008, -.1, .018, .03, .30); m.box('wall', x + .035, .16 + i * .008, .19, .074, .035, .05)


def ferry(m):
    r = random.Random(3); m.box('wall', -.62, .0, -.05, .22, 1.5, .14); m.box('wall', -.2, -.25, -.05, .75, .12, .13); m.box('wall', -.2, .35, -.05, .75, .12, .13)
    for x, y, s in ((-.18, .05, 1.), (.10, -.55, .8), (.12, .68, .75)):
        m.box('deep', x, y, .02, .46 * s, .15 * s, .10); m.box('deep', x, y, .1, .02, .02, .7 * s); m.add('wall', [(x - .2 * s, y - .02, .2), (x + .2 * s, y - .02, .2), (x + .18 * s, y + .06, .72 * s), (x - .18 * s, y + .06, .72 * s)], [(0, 1, 2, 3), (3, 2, 1, 0)])
    houses(m, r, [(.52, -.85), (1.0, -.6), (1.0, .7), (.5, .8)], 60, .02, .15, .16)


def pasture(m):
    for x, y, w, h in ((.15, .35, .34, .2), (.45, .30, .30, .16), (.72, .38, .22, .2), (-.35, .45, .26, .15), (-.7, .3, .24, .14)): m.box('wall', x, y, 0, w, .24, h); m.box('glow', x, y, h, w * 1.05, .26, .03)
    for i in range(17): x = -.9 + i * .11; m.box('deep', x, -.45 + .12 * math.sin(i * .7), 0, .025, .025, .13); m.box('deep', x + .055, -.45 + .12 * math.sin(i * .7 + .35), .08, .11, .015, .02)


def corinthia(m): r = random.Random(5); houses(m, r, poly(10, .8), 46, 0, .16, .16); m.box('wall', -.1, -.85, -.05, .9, .10, .12)
def marsh(m): r = random.Random(6); houses(m, r, poly(8, .7), 12, 0, .2, .14, 'deep')
def village(m): r = random.Random(9); houses(m, r, poly(9, .8), 22, 0, .2, .17)

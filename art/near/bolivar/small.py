"""主笔自己搭的几处小地方共用的造型：双坡屋顶的房子、按街格排的矮房、井架、小树。没有官方画面的城只搭到“一团屋顶”，不编标志物。"""
import math, random
from citykit import poly, inside


def gable(m, wall, roof, x, y, w, d, h, rh, a=0, z=0., over=.12):
    """双坡顶：w 沿屋脊，d 跨屋脊，h 墙高，rh 屋顶高"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D = w / 2, d / 2; m.box(wall, x, y, z - .06, w, d, h + .06, a)
    m.add(wall, [T(-W, -D, z + h), T(-W, D, z + h), T(-W, 0, z + h + rh), T(W, -D, z + h), T(W, D, z + h), T(W, 0, z + h + rh)], [(0, 2, 1), (3, 4, 5)])
    e = 1 + over; W2, D2 = W * (1 + over * .5), D * e; q = z + h - rh * over; t = .010
    m.add(roof, [T(-W2, -D2, q), T(W2, -D2, q), T(W2, 0, z + h + rh + t), T(-W2, 0, z + h + rh + t), T(-W2, D2, q), T(W2, D2, q)], [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)])


def tree(m, k, x, y, r, h, rnd):
    for i in range(3): m.prism(k, poly(6, r * (1 - .26 * i), rnd.uniform(0, 1), x + rnd.uniform(-.2, .2) * r, y + rnd.uniform(-.2, .2) * r), h * (.18 + .24 * i), h * (.48 + .24 * i), .55)


def town(m, seed, a, pitch, depth, sizes, dens, edge, rows, cols, h, flat=.35, lamps=30, wide=None, cross=None):
    """街格上的矮房：一排排背靠背，街是空出来的。edge(x, y) 返回 0～1，越小越稀。wide 是主街的 (方向, 半宽)"""
    r = random.Random(seed); ca, sa = math.cos(a), math.sin(a); L = []
    for j in range(-rows, rows + 1):
        v = j * pitch + math.sin(j * 1.7) * .012; x0 = -cols
        while x0 < cols:
            w = r.choice(sizes) * r.uniform(.85, 1.2); gap = .008 if r.random() < .8 else .045; u = x0 + w / 2; x0 += w + gap
            for s in (-1, 1):
                vv = v + s * depth * .52; x, y = ca * u - sa * vv, sa * u + ca * vv
                if wide and abs(u) < wide or cross and abs((u + cross / 2) % cross - cross / 2) < w / 2 + .012 or r.random() > dens * edge(x, y): continue
                L.append((x, y, w, depth * r.uniform(.82, 1.0), h * r.uniform(.65, 1.45) * (1 + .7 * edge(x, y)), s))
    for x, y, w, d, hh, s in L:
        if r.random() < flat:
            k = r.choice(('wall', 'wall2')); m.box(k, x, y, -.06, w, d, hh * 1.25 + .06, a); m.box('slab', x, y, hh * 1.25, w * 1.04, d * 1.04, .010, a)
            if w > .07: m.box('wall2', x + .2 * w * ca, y + .2 * w * sa, hh * 1.25 + .01, w * .28, d * .34, .022, a)
        else: gable(m, r.choice(('wall', 'wall', 'wall2')), r.choice(('roof', 'roof', 'roof2')), x, y, w, d, hh * .8, d * .36, a)
        if r.random() < lamps / max(len(L), 1):
            f = -d / 2 - .003; m.box('glow', x + sa * -f, y + ca * f, hh * .3, .020, .008, .024, a)
    return L


def headframe(m, x, y, s, a=0):
    """井架：两条斜腿、两条直腿、顶上一个轮子"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y: (x + ca * X - sa * Y, y + sa * X + ca * Y)
    for i in (-1, 1): p, q, t = T(i * .10 * s, 0), T(i * .13 * s, -.42 * s), T(i * .07 * s, 0); m.beam('steel', (*p, 0), (*t, .78 * s), .035 * s, .035 * s); m.beam('steel', (*q, 0), (*t, .74 * s), .035 * s, .035 * s)
    m.box('steel', *T(0, 0), .74 * s, .24 * s, .10 * s, .05 * s, a); m.box('steel', *T(0, 0), .36 * s, .20 * s, .05 * s, .03 * s, a)
    c = T(0, 0); n = 12; R = .10 * s
    for i in range(n): t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; m.beam('steel', (c[0] + ca * R * math.cos(t0), c[1] + sa * R * math.cos(t0), .88 * s + R * math.sin(t0)), (c[0] + ca * R * math.cos(t1), c[1] + sa * R * math.cos(t1), .88 * s + R * math.sin(t1)), .03 * s, .025 * s)

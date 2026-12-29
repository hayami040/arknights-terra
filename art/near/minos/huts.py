"""主笔自己搭的小地方用的几样东西：三角顶小屋、尖柏、圆树、码头。没有官方画面的地方只用这些，不加地标"""
import math, random
WALLS = [('w1', 6), ('w2', 2.6), ('w3', 1.3), ('w4', 1.6)]; ROOFS = [('r1', 5), ('r2', 4), ('r3', 1.1)]
MAT = {'w1': ('#c9b394', .8, 0), 'w2': ('#e2ae8c', .8, 0), 'w3': ('#668c65', .8, 0), 'w4': ('#d6cfc0', .8, 0), 'r1': ('#a3725a', .75, 0), 'r2': ('#7f5a50', .75, 0), 'r3': ('#a9a69c', .7, 0), 'dark': ('#40384a', .9, 0), 'cyp': ('#3a4f2c', .9, 0), 'cyp2': ('#5b6a3a', .9, 0), 'leaf': ('#56693a', .9, 0), 'red': ('#b8402c', .6, 0), 'stone': ('#cfc7b5', .8, 0), 'pier': ('#8d8478', .85, 0), 'mud': ('#6b6258', .9, 0), 'thatch': ('#8a7a5c', .95, 0)}


def pick(r, q): return r.choices([a for a, _ in q], [b for _, b in q])[0]


def hut(m, r, x, y, w, d, h, a, z=0, walls=WALLS, roofs=ROOFS):
    """一栋：墙、三角顶，朝南的墙上一两个暗窗"""
    ca, sa = math.cos(a), math.sin(a); P = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v); W = pick(r, walls); R = pick(r, roofs); m.box(W, x, y, z - .25, w, d, h + .25, a); e = .10; zz = z + h; rh = min(w, d) * r.uniform(.34, .46); u, v = w / 2 * (1 + e), d / 2 * (1 + e)
    if w >= d: m.add(R, [(*P(-u, -v), zz), (*P(u, -v), zz), (*P(u, v), zz), (*P(-u, v), zz), (*P(-u, 0), zz + rh), (*P(u, 0), zz + rh)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    else: m.add(R, [(*P(-u, -v), zz), (*P(u, -v), zz), (*P(u, v), zz), (*P(-u, v), zz), (*P(0, -v), zz + rh), (*P(0, v), zz + rh)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)])
    for i in range(max(1, round(w / .07))):
        n = max(1, round(w / .07)); q = P(-w / 2 + w * (i + .5) / n, -d / 2 - .004); m.box('dark', *q, z + h * .45, w / n * .34, .012, h * .26, a)


def cypress(m, x, y, h, w, z=0, k='cyp'):
    n = 7; ring = lambda r_, z_: [(x + r_ * math.cos(i * 2 * math.pi / n), y + r_ * math.sin(i * 2 * math.pi / n), z_) for i in range(n)]; L = [ring(w * .7, z - .2 * h), ring(w, z + h * .28), ring(w * .72, z + h * .62)]; V = L[0] + L[1] + L[2] + [(x, y, z + h)]; F = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in (0, 1) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]; m.add(k, V, F)


def tree(m, r, x, y, s, z=0, k='leaf', fruit=0):
    n = 8; R = lambda q, h: [(x + s * q * r.uniform(.85, 1.15) * math.cos(i * 2 * math.pi / n), y + s * q * r.uniform(.85, 1.15) * math.sin(i * 2 * math.pi / n), z + h * s) for i in range(n)]; L = [R(.35, .1), R(1, .7), R(.92, 1.25), R(.45, 1.7)]; V = sum(L, []); F = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n))]; m.add(k, V, F)
    for _ in range(fruit): a = r.uniform(0, 6.28); q = r.uniform(.5, 1.0) * s; m.box('red', x + q * math.cos(a), y + q * math.sin(a), z + s * r.uniform(.9, 1.4), s * .22, s * .22, s * .22)


def lanes(r, n, rad, a, gap, dep, keep=lambda x, y: True, size=(.12, .2)):
    """沿着几条弯巷排房子：返回 (x, y, 宽, 深, 转角)。朝向基本一致"""
    out = []; ca, sa = math.cos(a), math.sin(a)
    for j in range(-9, 10):
        v = j * dep; u = -rad
        while u < rad:
            w = r.uniform(*size); d = r.uniform(size[0], (size[0] + size[1]) / 2); bend = .16 * math.sin(u * 2.1 + .6) + .05 * math.sin(u * 5 + j); x, y = ca * (u + w / 2) - sa * (v + bend), sa * (u + w / 2) + ca * (v + bend)
            if math.hypot(x, y) < rad * r.uniform(.78, 1.04) and keep(x, y) and r.random() < .90: out.append((x, y, w, d, a + .32 * math.cos(u * 2.1 + .6) + r.uniform(-.05, .05)))
            u += w + (gap if r.random() < .8 else gap * 4)
    r.shuffle(out); return out[:n]

"""荒原上零散的东西：源石晶簇、精炼炉、矿渣堆、瓶树、铁塔、矮棚。都往 citykit 的 M 里堆，单位是地图单位，原点在自己脚下，z 朝上。"""
import math, random
from citykit import poly
JING = {'jing': ('#3a3a3f', .42, 0), 'jing_l': ('#6a6a74', .36, 0), 'jing_d': ('#232228', .5, 0), 'slag': ('#2f2c2d', .9, 0)}
BING = {'jing': ('#b9cdd6', .25, 0), 'jing_l': ('#eef4f2', .2, 0), 'jing_d': ('#7f9db0', .3, 0), 'slag': ('#cfcabc', .8, 0)}          # 镜面里立着的透明结晶
WORKS = {'iron': ('#474a50', .65, 0), 'dark': ('#2c2d31', .75, 0), 'rust': ('#a5502c', .7, 0), 'tin': ('#85786a', .6, 0), 'yellow': ('#c7a446', .6, 0), 'slag': ('#302c2d', .92, 0), 'slag2': ('#51413b', .92, 0), 'white': ('#d8cdb8', .7, 0), 'tin2': ('#6d655c', .6, 0), 'shed': ('#5c382b', .7, 0)}
TREE = {'trunk': ('#a5674a', .8, 0), 'leaf': ('#4a5530', .9, 0), 'leaf2': ('#6a6438', .9, 0), 'twig': ('#5a4032', .9, 0)}


def spike(m, r, x, y, z, a, tilt, L, w, n=5):
    """一根源石：直边棱柱，中段最粗，尖头收得很利。a 朝哪边倒，tilt 倒多少（弧度），L 长，w 半粗"""
    d = (math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)); u = (-math.sin(a), math.cos(a), 0); v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); ph = r.uniform(0, 6.28); R = [(-.12, .80), (r.uniform(.16, .30), 1.), (r.uniform(.52, .66), .60)]; sq = [r.uniform(.72, 1.25) for _ in range(n)]
    P = [[(x + d[0] * L * t + (u[0] * math.cos(ph + i * 6.2832 / n) + v[0] * math.sin(ph + i * 6.2832 / n)) * w * q * sq[i], y + d[1] * L * t + (u[1] * math.cos(ph + i * 6.2832 / n) + v[1] * math.sin(ph + i * 6.2832 / n)) * w * q * sq[i], z + d[2] * L * t + (u[2] * math.cos(ph + i * 6.2832 / n) + v[2] * math.sin(ph + i * 6.2832 / n)) * w * q * sq[i]) for i in range(n)] for t, q in R]; tip = (x + d[0] * L, y + d[1] * L, z + d[2] * L)
    for i in range(n):
        j = (i + 1) % n; k = ('jing', 'jing', 'jing_l', 'jing_d')[r.randrange(4)]
        for A, B in zip(P[:-1], P[1:]): m.add(k, [A[i], A[j], B[j], B[i]], [(0, 1, 2, 3)])
        m.add(k, [P[-1][i], P[-1][j], tip], [(0, 1, 2)])


def cluster(m, seed, x, y, z, R, big, n=5, lean=None, gz=None):
    """一簇：几根粗长的斜着往外刺，根部挤满短的。R 簇的半径，big 最长一根多长"""
    r = random.Random(seed); g = gz or (lambda a, b: z); lean = r.uniform(0, 6.28) if lean is None else lean
    for i in range(n): a = lean + (i - (n - 1) / 2) * r.uniform(.55, .85) + r.uniform(-.25, .25); L = big * (1 if i == n // 2 else r.uniform(.45, .85)); q = r.uniform(.05, .30) * R; px, py = x + q * math.cos(a), y + q * math.sin(a); spike(m, r, px, py, g(px, py) - .3, a, r.uniform(.35, .95) if i != n // 2 else r.uniform(.5, .8), L, L * r.uniform(.10, .145))
    spike(m, r, x, y, g(x, y) - .3, lean + 3.0, .15, big * .72, big * .12)
    for i in range(int(16 + R * 7)): a = r.uniform(0, 6.28); q = R * (.18 + .82 * r.random() ** .8); px, py = x + q * math.cos(a), y + q * math.sin(a); L = big * r.uniform(.10, .32) * (1.25 - q / R * .7); spike(m, r, px, py, g(px, py) - .15, a + r.uniform(-.5, .5), r.uniform(.15, .9), L, L * r.uniform(.12, .2), 4)
    m.prism('slag', [(x + R * 1.05 * r.uniform(.8, 1.1) * math.cos(i * .524), y + R * .95 * r.uniform(.8, 1.1) * math.sin(i * .524)) for i in range(12)], z - 1.2, z + .35, .55)


def forest(m, seed, x, y, rx, ry, big, n, gz):
    """一小片林：十来根大的隔开站，脚下全是矮的"""
    r = random.Random(seed); P = []
    for _ in range(n * 30):
        a, q = r.uniform(0, 6.28), math.sqrt(r.random()); p = (x + rx * q * math.cos(a), y + ry * q * math.sin(a))
        if all(math.hypot(p[0] - s[0], p[1] - s[1]) > min(rx, ry) * .36 for s in P): P.append(p)
        if len(P) >= n: break
    for i, (px, py) in enumerate(P): L = big * r.uniform(.5, 1); a = r.uniform(-.9, .9) + (0 if px > x else 3.14); spike(m, r, px, py, gz(px, py) - .3, a, r.uniform(.12, .6), L, L * r.uniform(.09, .13)); [spike(m, r, px + r.gauss(0, .7), py + r.gauss(0, .7), gz(px, py) - .2, r.uniform(0, 6.28), r.uniform(.2, .9), L * r.uniform(.15, .42), L * .05, 4) for _ in range(6)]


def furnace(m, r, x, y, z, s=1.):
    """小精炼炉：铁灰筒身，细烟囱，不冒火"""
    m.prism('iron', poly(10, .52 * s, 0, x, y), z - .4, z + 1.1 * s, .86); m.prism('dark', poly(10, .47 * s, 0, x, y), z + 1.1 * s, z + 1.35 * s, .5); m.prism('iron', poly(7, .15 * s, 0, x + .62 * s, y + .2 * s), z - .3, z + 2.5 * s, .8); m.prism('rust', poly(10, .56 * s, 0, x, y), z + .55 * s, z + .68 * s); m.box('tin', x - .75 * s, y - .1 * s, z - .3, .8 * s, .7 * s, .3 + .55 * s)


def slag(m, r, x, y, z, R, h, k='slag'): m.prism(k, [(x + R * r.uniform(.82, 1.12) * math.cos(i * .571), y + R * r.uniform(.75, 1.0) * math.sin(i * .571)) for i in range(11)], z - .6, z + h, r.uniform(.12, .3), (x + R * r.uniform(-.2, .2), y + R * .1))


def tree(m, r, x, y, z, s=1.):
    """瓶树：树干胖得像酒瓶，树冠又平又小"""
    h = 1.75 * s; w = .30 * s
    for z0, z1, a, b in ((-.3, .25 * h, .82, 1.0), (.25 * h, .55 * h, 1.0, .82), (.55 * h, .78 * h, .82, .42)): m.prism('trunk', poly(8, w * a, 0, x, y), z + z0, z + z1, b / a)
    k = r.choice(('leaf', 'leaf', 'leaf2'))
    for i in range(5): a = i * 1.257 + r.uniform(-.3, .3); q = r.uniform(.25, .52) * s; m.beam('twig', (x, y, z + h * .74), (x + q * math.cos(a), y + q * math.sin(a), z + h * .95), .07 * s, .07 * s); m.prism(k, poly(7, r.uniform(.34, .5) * s, a, x + q * math.cos(a), y + q * math.sin(a)), z + h * .93, z + h * .93 + .2 * s, .72)


def pylon(m, x, y, z, h=3.4):
    """拉线铁塔：四条腿收拢，几层横担"""
    b, t = .55, .14
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.beam('dark', (x + i * b, y + j * b, z - .2), (x + i * t, y + j * t, z + h), .13, .13)
    for f in (.3, .55, .78): q = b + (t - b) * f; [m.beam('dark', (x + i * q, y - q, z + h * f), (x + i * q, y + q, z + h * f), .09, .09) for i in (-1, 1)]; [m.beam('dark', (x - q, y + j * q, z + h * f), (x + q, y + j * q, z + h * f), .09, .09) for j in (-1, 1)]
    m.box('dark', x, y, z + h * .86, 1.5, .1, .1); m.box('dark', x, y, z + h, .16, .16, .35)


def sheds(m, r, x, y, gz, n=5, a=.1, L=1.2):
    """荒地里几排低矮的工棚：双坡瓦楞顶，暗铁皮墙，旁边立着罐子和细烟囱"""
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    for j in range(2):
        u = -n * L * .55 + r.uniform(-.4, .2)
        while u < n * L * .55:
            w = L * r.uniform(.7, 1.7); d = r.uniform(.42, .60); h = r.uniform(.24, .46); v = j * 1.05 + r.uniform(-.06, .06)
            if r.random() < .80:
                px, py = T(u + w / 2, v); z = gz(px, py); m.box(r.choice(('iron', 'dark', 'dark', 'shed')), px, py, z - .5, w, d, .5 + h, a); P = [T(u - .05, v - d * .6), T(u + w + .05, v - d * .6), T(u + w + .05, v), T(u - .05, v), T(u + w + .05, v + d * .6), T(u - .05, v + d * .6)]; k = r.choice(('tin', 'tin2', 'tin2', 'tin', 'shed', 'dark')); e, t = z + h * .92, z + h * 1.5; m.add(k, [(*P[0], e), (*P[1], e), (*P[2], t), (*P[3], t), (*P[4], e), (*P[5], e)], [(0, 1, 2, 3), (3, 2, 4, 5), (1, 4, 2), (0, 3, 5)])
            elif r.random() < .7: px, py = T(u + w * .4, v); z = gz(px, py); m.prism('tin2', poly(9, .24, 0, px, py), z - .3, z + .62); m.prism('dark', poly(6, .07, 0, px + .4, py), z - .3, z + 1.3)
            u += w + r.uniform(.10, .30)

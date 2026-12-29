"""小地方共用：船壳屋顶的小木屋（两簇度假屋）和枯树（边境哨所）。形状照 Avg_bg_40_g7_samiresort.png，画得比察帕特简单。"""
import math, random
HUT = {'plank': ('#816149', .75, 0), 'warm': ('#bd7647', .7, 0), 'grey': ('#7a6a5c', .8, 0), 'under': ('#3b2a20', .85, 0), 'snow': ('#d3d9e2', .9, 0), 'glow': ('#ffb45a', .6, 2.6)}


def shell(m, r, x, y, z, L, W, a, up=.14, sag=.07, tip=.0, n=14, k=7):
    """一片倒扣小船样的薄木壳：两头尖、往上翘；木板顺着长边铺，偶尔一块颜色不同；朝上处落点雪"""
    ca, sa = math.cos(a), math.sin(a)
    def P(i, j, dz=0.): u = i / n * 2 - 1; v = j / k * 2 - 1; w = W / 2 * (1 - abs(u) ** 2.6) ** .8 + .012; X, Y = u * L / 2, v * w; Z = z + up * abs(u) ** 2.2 + tip * u + sag * (1 - v * v) * (1 - .6 * u * u) + dz; return (x + ca * X - sa * Y, y + sa * X + ca * Y, Z)
    for j in range(k):
        q = r.choice(('plank', 'plank', 'plank', 'warm', 'grey')); dz = r.uniform(-.004, .008)
        for i in range(n): m.add(q, [P(i, j, dz), P(i + 1, j, dz), P(i + 1, j + .92, dz), P(i, j + .92, dz)], [(0, 1, 2, 3)])
    for i in range(n): m.add('under', [P(i, 0, -.03), P(i + 1, 0, -.03), P(i + 1, k, -.03), P(i, k, -.03)], [(3, 2, 1, 0)]); [m.add('under', [P(i, j, .006), P(i + 1, j, .006), P(i + 1, j, -.032), P(i, j, -.032)], [(0, 1, 2, 3) if j else (3, 2, 1, 0)]) for j in (0, k)]
    for _ in range(3):          # 碎雪：一小片一小片连着的格子，边上缺口，不是方块
        i0, j0 = r.uniform(3, n - 4), r.uniform(k * .3, k * .75)
        for i in range(n * 2):
            for j in range(k * 3):
                u, v = i / 2, j / 3
                if ((u - i0) / 1.7) ** 2 + ((v - j0) / .95) ** 2 < r.uniform(.35, 1.1): m.add('snow', [P(u, v, .016), P(u + .52, v, .016), P(u + .52, v + .36, .016), P(u, v + .36, .016)], [(0, 1, 2, 3)])


def hut(m, r, x, y, L, W, a, tiers=1, lit=True):
    z = .10; c0, s0 = math.cos(a), math.sin(a)
    for j in range(6): v = (j / 5 - .5) * W * .98; e = r.uniform(-.03, .03) * L; m.box(r.choice(('plank', 'plank', 'grey')), x + c0 * e - s0 * v, y + s0 * e + c0 * v, z - .025, L * r.uniform(.84, .95), W * .175, .025, a)          # 平台：一条条木板
    for i in range(6):
        for v in (-.46, 0, .46): u = (i / 5 - .5) * L * .84; m.box('under', x + c0 * u - s0 * v * W, y + s0 * u + c0 * v * W, -.42, .028, .028, .42 + z - .02, a)          # 短桩，坡上也看得见是架起来的
    for t in range(tiers):
        s = 1 - .24 * t; h = .15; b = a + .22 * t; ca, sa = math.cos(b), math.sin(b); m.box('under', x, y, z, L * .60 * s, W * .56 * s, h + .03, b)
        for i in range(5): u = (i / 4 - .5) * L * .50 * s; v = -W * .285 * s; (r.random() < (.65 if lit else .2)) and m.box('glow', x + ca * u - sa * v, y + sa * u + ca * v, z + .035, L * .055 * s, .012, .075, b)
        shell(m, r, x, y, z + h, L * s, W * s, b, tip=r.uniform(-.03, .05)); z += h + .07


def branch(m, r, p, d, L, w, dep, k='bark'):
    """枯枝：一截一截硬折，越分越细"""
    n = math.hypot(math.hypot(d[0], d[1]), d[2]); d = tuple(v / n for v in d); q = tuple(p[i] + d[i] * L for i in range(3)); tube(m, k, p, q, w, w * .68)
    if dep == 0: return
    for _ in range(2 if dep > 1 else r.randint(1, 2)): e = (d[0] + r.gauss(0, .55), d[1] + r.gauss(0, .55), d[2] * .7 + r.uniform(.05, .6)); branch(m, r, q, e, L * r.uniform(.58, .82), w * .66, dep - 1, k)


def tube(m, k, p, q, r0, r1, n=6):
    d = [q[i] - p[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in d)) or 1; d = [v / L for v in d]; u = (d[1], -d[0], 0) if abs(d[2]) < .95 else (1, 0, 0); s = math.hypot(*u[:2]) or 1; u = [v / s for v in u]; v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]; V = []
    for c, r in ((p, r0), (q, r1)):
        for i in range(n): a = i * 6.2832 / n; V.append(tuple(c[j] + r * (math.cos(a) * u[j] + math.sin(a) * v[j]) for j in range(3)))
    m.add(k, V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

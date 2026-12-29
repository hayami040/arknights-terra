"""玉门：停在戈壁里的移动边城。四面竖板高墙（屏风卫）围成一圈，中间一座层层外挑的望楼高出墙头；墙角烽燧点火，左前一条沙渠往外吐沙。
墙的西南面受光、东南面背光，正南切掉一个角做城门。"""
import math, random
from mathutils import Vector, Matrix, Euler, noise

DECK = 2.6                                                                          # 平台面离地多高

class Pile:
    """同一种材质的零件堆进一个网格，最后一次交出去"""
    def __init__(s): s.d = {}
    def add(s, v, f, m): V, F = s.d.setdefault(m, ([], [])); n = len(V); V.extend(v); F.extend([tuple(i + n for i in q) for q in f])
    def box(s, c, size, m, yaw=0, pitch=0, roll=0, top=1.0):
        """方块，c 是中心；top 小于 1 时上面收窄"""
        M = Matrix.Translation(c) @ Euler((math.radians(pitch), math.radians(roll), math.radians(yaw))).to_matrix().to_4x4(); a, b, h = [q / 2 for q in size]
        v = [M @ Vector((x * a * (top if z > 0 else 1), y * b * (top if z > 0 else 1), z * h)) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        s.add(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    def stand(s, x, y, z, size, m, yaw=0, top=1.0, **k): s.box((x, y, z + size[2] / 2), size, m, yaw, top=top, **k)       # 立在 z 上
    def bar(s, p, q, w, h, m):
        """两点之间架一根梁"""
        p, q = Vector(p), Vector(q); d = q - p; L = d.length; X = d / L; Y = Vector((0, 0, 1)).cross(X); Y = Y.normalized() if Y.length > .01 else Vector((0, 1, 0)); Z = X.cross(Y); c = (p + q) / 2
        v = [c + X * (i * L / 2) + Y * (j * w / 2) + Z * (k * h / 2) for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.add(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    def prism(s, pts, z0, z1, m, grow=1.0):
        n = len(pts); cx = sum(p[0] for p in pts) / n; cy = sum(p[1] for p in pts) / n
        s.add([(*p, z0) for p in pts] + [(cx + (p[0] - cx) * grow, cy + (p[1] - cy) * grow, z1) for p in pts], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m)
    def eave(s, c, w, d, yaw, thick, rise, inset, top, edge, under, lift=.35, pitch=0, roll=0, ribs=0, neck=.6):
        """外挑的重檐：厚檐口、四角微翘、顶上缓坡收到一块平台。c 是檐口底面中心"""
        M = Matrix.Translation(c) @ Euler((math.radians(pitch), math.radians(roll), math.radians(yaw))).to_matrix().to_4x4(); n = 6; ring = []
        for (a, b), (e, f) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            for i in range(n): t = i / n; ring.append((a + (e - a) * t, b + (f - b) * t))
        N = len(ring); up = [min(abs(u), abs(v)) ** 5 * lift for u, v in ring]; hw, hd = w / 2, d / 2
        A = [M @ Vector((u * hw * neck, v * hd * neck, -.55)) for u, v in ring]
        C = [M @ Vector((u * hw * (1 + .03 * l), v * hd * (1 + .03 * l), thick + l)) for (u, v), l in zip(ring, up)]; D = [M @ Vector((u * (hw - inset), v * (hd - inset), thick + rise)) for u, v in ring]
        B2 = [M @ Vector((u * (hw - .5), v * (hd - .5), thick * .3 + l)) for (u, v), l in zip(ring, up)]; B1 = [M @ Vector((u * (hw - .5), v * (hd - .5), l)) for (u, v), l in zip(ring, up)]; B = [M @ Vector((u * hw, v * hd, thick * .3 + l)) for (u, v), l in zip(ring, up)]
        q = lambda o: [(i, (i + 1) % N, (i + 1) % N + N, i + N) for i in range(N)]
        s.add(A + B1, q(0), under); s.add(B1 + B2, q(0), '板乙'); s.add(B2 + B, q(0), under); s.add(B + C, q(0), edge); s.add(C + D, q(0) + [tuple(range(N, 2 * N))], top)
        for i in range(N):
            if ribs and i % ribs == 0: s.bar(C[i] + Vector((0, 0, .05)), D[i] + Vector((0, 0, .05)), .34, .16, '瓦')
        return M

def build(K):
    R = random.Random(35); P = Pile(); U = lambda a, b: R.uniform(a, b)
    mats = {k: K.paint('玉门-' + k, c, rough=r, vary=v, grain=g, spec=.3) for k, (c, r, v, g) in {
        '板甲': ('#957a63', .55, .2, .45), '板乙': ('#5a483e', .55, .2, .45), '板丙': ('#a8714a', .55, .25, .45), '门': ('#8a7a69', .5, .25, .5), '暗': ('#352a26', .8, .15, .5), '深': ('#1d1716', .9, .1, .5),
        '石': ('#a38a6c', .85, .16, .4), '檐': ('#4f3d35', .75, .2, .4), '口': ('#e2bf88', .7, .1, .6), '瓦': ('#43342f', .75, .18, .6), '板面': ('#7d6450', .9, .2, .3)}.items()}
    sand = K.paint('玉门-沙', '#b3804f', rough=.95, vary=.16, grain=.35, spec=.15); flow = K.paint('玉门-流沙', '#e0b57c', rough=.95, vary=.12, grain=.9, spec=.1); fire = K.glow('玉门-烽火', '#ff5518', 3.0); ember = K.glow('玉门-余火', '#ff5518', 2.2)

    # ---------- 平台：一整块钢甲板，外圈一段段舱体，底下是半埋的履带 ----------
    W, S1, S2, E, Nn = (-20.5, 1.5), (-6.5, -11.2), (1.5, -11.6), (20.5, -1.0), (3.0, 13.0)
    hull = [(-22.4, 2.2), (-18.6, -5.2), (-8, -14.2), (3.2, -14.6), (13.5, -10.4), (22.6, -2.4), (21.4, 3.6), (9.5, 13.6), (-2, 15.6), (-15, 10.2)]
    P.prism(hull, -3, 1.5, '深', 1.0); P.prism(hull, 1.35, DECK, '板乙', 1.0); P.prism([(x * .985, y * .985) for x, y in hull], DECK - .05, DECK + .12, '板面')
    for i in range(len(hull)): a, b = hull[i], hull[(i + 1) % len(hull)]; P.bar((*a, DECK - .1), (*b, DECK - .1), .5, .55, '石')
    def side(a, b, i0, i1, step, fn):
        a, b = Vector(a), Vector(b); L = (b - a).length; t = (b - a) / L; yaw = math.degrees(math.atan2(t.y, t.x)); n = int(L * (i1 - i0) / step)
        for i in range(n): fn(a + t * (L * i0 + (i + .5) * L * (i1 - i0) / n), yaw, i, L * (i1 - i0) / n)
    def tread(c, L, yaw, r=1.35, wd=2.4):
        """一组履带：两头圆的长条，外面一圈履齿"""
        M = Matrix.Translation((c[0], c[1], .55)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z'); q = []; h = L / 2 - r
        for i in range(9): a = math.pi / 2 - math.pi * i / 8; q.append((h + r * math.cos(a), r * math.sin(a)))
        for i in range(9): a = -math.pi / 2 - math.pi * i / 8; q.append((-h + r * math.cos(a), r * math.sin(a)))
        N = len(q); v = [M @ Vector((x, y * wd / 2, z)) for y in (-1, 1) for x, z in q]; P.add(v, [tuple(range(N)), tuple(range(N, 2 * N))[::-1]] + [(i, (i + 1) % N, (i + 1) % N + N, i + N) for i in range(N)], '暗')
        for x in [(-h + (2 * h) * i / 3) for i in range(4)]: P.box(M @ Vector((x, -wd / 2 - .1, 0)), (1.5, .4, 1.5), '板乙', yaw)
        for i in range(int(L / .95)): P.box(M @ Vector((-h + 2 * h * (i + .5) / int(L / .95), -.15, r + .08)), (.42, wd, .3), '板甲', yaw)
    for a, b, k in ((hull[0], hull[1], 1), (hull[1], hull[2], 2), (hull[3], hull[4], 1), (hull[4], hull[5], 1)):
        a, b = Vector(a), Vector(b); t = (b - a); L = t.length; t /= L; o = Vector((t.y, -t.x)); yaw = math.degrees(math.atan2(t.y, t.x))
        for i in range(k): c = a + t * (L * (i + .5) / k) + o * .5; tread(c, L / k * .84, yaw)
        for i in range(k + 1): c = a + t * (L * i / k + (1.4 if a.x < -22 and i == 0 else 0)) + o * .5; P.stand(c.x, c.y, -3, (2.2, 2.6, 5.9), '板甲', yaw, .9)                        # 履带之间的支撑舱
    for i in range(3, 9):                                                                                                  # 甲板边的护栏墩
        side(hull[i], hull[i + 1], 0, 1, 2.6, lambda c, y, j, w: P.stand(c.x, c.y, DECK, (w * .8, .5, .75), '板乙' if j % 3 else '石', y))

    # ---------- 屏风卫：每面墙像一扇折屏，几页一折，每页几块竖板 ----------
    def screen(a, b, leaves, lean=1):
        a, b = Vector(a), Vector(b); L = (b - a).length; t = (b - a) / L; o = Vector((t.y, -t.x)); yaw = math.degrees(math.atan2(t.y, t.x)); tot = sum(l[0] for l in leaves); at = 0
        P.box((*((a + b) / 2 - o * .9), DECK + 1.9), (L, .9, 3.8), '深', yaw)
        for k, (wd, h) in enumerate(leaves):
            wl = L * wd / tot; fold = 9 if k % 2 else -9; c = a + t * (at + wl / 2); at += wl; n = max(2, round(wl / 2.3)); T = Matrix.Rotation(math.radians(fold), 2) @ t; O = Vector((T.y, -T.x)); m = ('板甲', '板丙', '板乙')[k % 3]
            for i in range(n):
                w = wl / n; p = c + T * ((i + .5 - n / 2) * w) + O * (.0 if i % 2 else .38); z = h + U(-.3, .3) + (1.3 if R.random() < .2 else 0)
                P.stand(p.x, p.y, DECK - .9, (w * .97, .62, z + .9), m if R.random() < .72 else R.choice(('板甲', '板乙', '板丙')), yaw + fold + (6 if i % 2 else -6))
                f = p + O * .42 - T * (w * .46); P.stand(f.x, f.y, DECK - 1.2, (.4, .55, z + 1.2 + (.6 if i % 2 else -.8)), '板乙' if i % 2 else '暗', yaw + fold)
                if i % 2 == 0: P.stand(p.x, p.y, DECK + z, (w * .7, .95, .34), '石', yaw + fold)
            q = c - O * .75; P.box((q.x, q.y, DECK + h * .72), (wl, 1.5, .3), '石', yaw + fold)                                    # 墙后的马道
    screen(W, S1, [(2.2, 6.2), (3.1, 7.8), (2.6, 4.6), (2.0, 6.9)]); screen(S2, E, [(2.2, 7.6), (3.2, 5.7), (2.6, 7.0), (3.0, 4.9), (1.8, 6.2)])
    screen(E, (Nn[0] + 4.5, Nn[1] - 3), [(3, 4.6), (2, 5.4), (2, 4.2)]); screen((Nn[0] - 7, Nn[1] - 2.4), W, [(2, 4.4), (3, 5.2), (2.4, 4.3), (2, 5.0)])

    # ---------- 城门：一整块钢板，中间一道锁具，两边夹着最高的竖板 ----------
    g = (Vector(S1) + Vector(S2)) / 2; gy = math.degrees(math.atan2(S2[1] - S1[1], S2[0] - S1[0]))
    P.stand(g.x, g.y + .2, DECK - .6, (6.6, 1.1, 8.2), '门', gy); P.stand(g.x, g.y + .1, DECK + 7.5, (7.4, 1.7, .7), '石', gy)
    for i in range(4): P.stand(g.x, g.y - .48, DECK + .6 + i * 1.7, (1.5 if i % 2 else 2.3, .4, .62), '深', gy)
    for x in (-1.9, 1.9): P.stand(g.x + x, g.y - .42, DECK, (.22, .3, 7.4), '暗', gy)
    P.stand(g.x, g.y - .7, DECK + .1, (2.3, .3, .34), '余火', gy)
    for sx in (-1, 1):
        for i, (dx, h, w) in enumerate(((3.9, 8.7, 1.1), (4.9, 7.9, .8))): P.stand(g.x + sx * dx, g.y - .5 + i * .3, DECK - 1, (w, 1.7, h + 1), '板乙' if i else '板甲', gy)
        P.stand(g.x + sx * 5.6, g.y - 1.6, DECK, (1.7, 2.0, 2.5), '石', gy, .86); P.eave((g.x + sx * 5.6, g.y - 1.6, DECK + 2.6), 2.9, 3.0, gy, .3, .35, .7, '瓦', '口', '暗', .2)
    P.box((g.x, g.y - 6.3, .75), (5.6, 9.6, .7), '石', gy, pitch=17.5); P.box((g.x, g.y - 6.3, .82), (2.4, 9.5, .7), '板面', gy, pitch=17.5); [P.bar((g.x + sx * 3, g.y - 1.6, DECK + .35), (g.x + sx * 3.2, g.y - 10.9, -.35), .5, .9, '暗') for sx in (-1, 1)]       # 门前坡道

    # ---------- 望楼：粗重的楼板一层压一层往外挑，层层错开 ----------
    tx, ty, tw = 2.2, 6.2, -21; T = Matrix.Translation((tx, ty, 0)) @ Matrix.Rotation(math.radians(tw), 4, 'Z'); at = lambda x, y, z: T @ Vector((x, y, z))
    def core(x, y, z, w, d, h, m='暗', posts=0):
        P.box(at(x, y, z + h / 2), (w, d, h), m, tw)
        for i in range(posts):
            u = (i + .5) / posts - .5
            P.box(at(x + u * w * 1.05, y - d / 2 - .3, z + h / 2), (.5, .5, h), '石', tw)
        for i in range(max(0, posts - 2)): u = (i + .5) / (posts - 2) - .5; P.box(at(x + w / 2 + .3, y + u * d, z + h / 2), (.5, .5, h), '石', tw)
    P.box(at(0, 0, DECK + 1.0), (11.5, 9, 2.0), '石', tw, top=.92)
    for i in range(6): P.box(at(-4.9 + i * 1.95, -4.35, DECK + 1.0), (.8, 1.0, 2.0), '板甲', tw)                                 # 台基扶壁
    P.box(at(-1.6, -.4, 4.85), (17.0, 11.6, .5), '板乙', tw); P.box(at(-1.6, -.4, 5.15), (16.2, 10.8, .16), '板面', tw)                       # 木栈一样的大平台，斜撑托住
    for x in (-8.4, -5.4, -2.4, .6, 3.6): P.bar(at(x * .66, -4.2, DECK + .3), at(x, -5.8, 4.7), .42, .42, '暗')
    for y in (-3.6, -1, 1.6): P.bar(at(-5.2, y, DECK + .3), at(-9.4, y, 4.7), .42, .42, '暗')
    core(0, .2, 5.2, 9.8, 7.0, 1.2, '深', 7)
    def tier(x, y, z, w, d, dy, th, ri, ins, ro, cw, cd, nz, posts, pi=0):
        """一层：檐板，檐下的挑梁头，上面的楼身"""
        P.eave(at(x, y, z), w, d, tw + dy, th, ri, ins, '檐', '口', '深', .16, roll=ro, pitch=pi, neck=.6, ribs=2); Q = T @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(dy), 4, 'Z'); n, m = int(w / 2.7), int(d / 2.7)
        for j in range(n): P.box(Q @ Vector(((j + .5 - n / 2) * w * .95 / n, -d / 2 + .9, z - .3)), (1.0, 1.6, .9), '板乙', tw + dy)
        for j in range(m): P.box(Q @ Vector((w / 2 - .9, (j + .5 - m / 2) * d * .92 / m, z - .3)), (1.6, 1.0, .9), '板乙', tw + dy)
        if nz: z2 = z + th + ri - .15; core(x * .4, y + .2, z2, cw, cd, nz - z2 - .05, '深', posts)
        return Q
    Q = tier(.6, -.2, 5.9, 19.0, 12.8, 0, 1.8, .2, 2.2, 0, 7.6, 5.2, 9.7, 4)
    P.box(Q @ Vector((6.0, -2.2, 8.5)), (3.0, 3.6, 1.8), '暗', tw); P.box(Q @ Vector((6.0, -2.2, 9.5)), (3.7, 4.3, .55), '石', tw); P.box(Q @ Vector((-6.6, 1.0, 8.4)), (2.0, 4.4, 1.5), '板丙', tw)
    Q = tier(-2.4, .4, 9.4, 13.8, 9.0, 7, 1.6, .1, 1.8, 1.4, 5.6, 3.8, 12.4, 4)
    P.box(Q @ Vector((-4.3, 0, 11.4)), (2.0, 3.8, 1.2), '石', tw + 6)
    Q = tier(2.3, .5, 12.1, 12.4, 8.0, -7, 1.4, .1, 1.4, 0, 0, 0, 0, 0, 3)
    P.box(Q @ Vector((-1.4, .5, 13.8)), (5.2, 3.6, .9), '深', tw - 7); P.eave(Q @ Vector((-2.0, .3, 14.0)), 8.6, 5.6, tw - 2, 1.05, .25, 1.6, '檐', '口', '深', .12, roll=-5, neck=.6)
    P.box(Q @ Vector((3.9, -.4, 14.0)), (2.4, 3.2, 1.1), '石', tw - 7)
    P.box(at(5.9, 2.6, 8.4), (2.6, 2.6, 12.6), '板甲', tw + 4); P.box(at(5.9, 2.6, 14.9), (3.2, 3.2, .6), '石', tw + 4)                         # 竖井
    for k in range(4): P.bar(at(-6.4 + k * 1.5, -3.4, 7.7), at(-7.8 + k * 1.5, -4.0, 10.1), .8, .5, '石')                                   # 二层左边一排斜撑板

    # ---------- 烽燧：收分的高台，上头点着火 ----------
    def beacon(x, y, z, w, h, yaw, lit=True):
        P.stand(x, y, z, (w, w, h), '板甲', yaw, .66); r = w * .33
        for k in (0, 90, 180, 270):
            a = math.radians(yaw + k)
            for s in (-1, 1): p = Matrix.Rotation(a, 2) @ Vector((s * w * .47, -w * .47)); q = Matrix.Rotation(a, 2) @ Vector((s * r * .96, -r * .96)); P.bar((x + p.x, y + p.y, z), (x + q.x, y + q.y, z + h), .4, .4, '暗')
        P.eave((x, y, z + h + .1), w * 1.15, w * 1.15, yaw, .4, .1, .5, '石', '口', '暗', .16, neck=.55)
        a = math.radians(yaw); P.box((x + math.sin(a) * w * .43, y - math.cos(a) * w * .43, z + h * .62), (w * .42, .3, w * .42), '口', yaw)              # 挂牌
        for i in range(4): a = math.radians(yaw + 45 + 90 * i); P.stand(x + math.cos(a) * w * .52, y + math.sin(a) * w * .52, z + h + .5, (.36, .36, 1.0), '暗', yaw)
        if lit:
            for i, (dx, dy, s) in enumerate(((0, 0, 1), (.42, .1, .62), (-.38, -.12, .7))): fires.append((x + dx * w * .4, y + dy * w * .4, z + h + .55, w * .30 * s, w * .82 * s))
    fires = []; beacon(-20.4, 2.4, DECK, 4.2, 7.6, -38); beacon(19.8, .4, DECK, 3.6, 6.2, 27); beacon(-9.8, 9.6, DECK, 3.0, 5.4, -30, False)

    # ---------- 城里：长条屋、管排一样的高板楼、层叠的塔、栈桥 ----------
    def house(x, y, w, d, h, yaw, z=DECK):
        P.stand(x, y, z, (w, d, h), R.choice(('石', '板乙', '暗')), yaw); M = Matrix.Translation((x, y, z + h)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z'); a, b, e = w / 2 + .35, d / 2 + .45, d * .30; v = [M @ Vector(q) for q in ((-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, 0, e), (a, 0, e), (-a, -b, -.22), (a, -b, -.22), (a, b, -.22), (-a, b, -.22))]
        P.add(v, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (6, 7, 1, 0), (7, 8, 2, 1), (8, 9, 3, 2), (9, 6, 0, 3), (9, 8, 7, 6)], R.choice(('瓦', '瓦', '檐', '板乙'))); P.bar(v[4], v[5], .3, .3, '口')
    for x, y, w, d, h, yaw in ((-14, 1.6, 6.4, 2.6, 1.7, -38), (-10.4, -1.6, 5.2, 2.4, 2.4, -38), (-12.2, 5.0, 4.2, 2.2, 3.2, -38), (-7.6, 1.6, 3.4, 3.0, 3.6, -38), (-5.6, -4.6, 5.0, 2.2, 1.8, -38), (-7.8, 6.6, 3.6, 2.4, 2.2, 28), (-2.4, -1.4, 3.0, 2.4, 1.5, -21), (4.0, -4.4, 6.0, 2.4, 1.9, 27), (9.0, -.6, 5.4, 2.6, 2.5, 27), (14.2, .4, 4.6, 2.4, 1.8, 27), (5.2, -1.3, 2.4, 2.2, 1.4, 27), (12.4, 3.4, 3.4, 2.6, 3.0, -21), (-16.6, 4.0, 2.4, 2.4, 2.4, 20)): house(x, y, w, d, h, yaw)
    P.stand(1.6, -5.4, DECK, (7.4, 4.4, 2.8), '板甲', 14, .94); P.stand(1.6, -5.4, DECK + 2.8, (7.6, 4.6, .4), '石', 14); P.stand(2.8, -4.9, DECK + 3.2, (3.4, 2.2, 1.6), '暗', 14); P.eave((2.8, -4.9, DECK + 4.7), 4.8, 3.6, 14, .4, .5, 1.3, '瓦', '口', '暗', .25)
    for i in range(9): x, y = 10.4 + i * .86, 7.6 - i * .52; P.stand(x, y, DECK, (.62, 2.2, 6.8 - abs(i - 3) * .5 + U(-.2, .3)), '石' if i % 2 else '板丙', 30)               # 管排楼
    def spire(x, y, z, w, n, step, lean):
        for i in range(n): s = 1 - .62 * i / n; P.box((x + lean * i * .06, y, z + step * (i + .5)), (w * s, w * s, step * .62), '板丙' if i % 2 else '板乙', 27 + (9 if i % 2 else -7), pitch=(4 if i % 2 else -4), roll=(5 if i % 3 else -5)); P.box((x + lean * i * .06, y, z + step * (i + .5)), (w * s * .6, w * s * .6, step), '深', 27)
    spire(12.6, -2.6, DECK, 4.2, 10, 1.0, 1); spire(9.2, -4.6, DECK, 2.5, 8, .84, -1)
    P.bar((-19, 3.0, 6.6), (-5.4, 7.2, 6.6), 2.6, .8, '石'); P.bar((-19, 1.75, 7.2), (-5.0, 6.0, 7.2), .4, .6, '板乙')                                    # 栈桥接到烽燧
    for u in (.3, .62): P.stand(-19 + 13.6 * u, 3 + 4.2 * u, DECK, (1.3, 2.0, 3.7), '板乙', 17)
    P.stand(-12.4, 7.6, DECK, (1.2, 1.2, 9.0), '暗', 10); P.bar((-11.4, 7.8, DECK + 7.2), (-17.6, 9.6, DECK + 12.0), .75, .7, '板丙'); P.box((-10.4, 7.4, DECK + 7.4), (2.4, 1.6, 1.6), '石', 11); P.bar((-12.4, 7.6, DECK + 10.4), (-17.2, 9.5, DECK + 11.9), .28, .28, '暗'); P.stand(-12.4, 7.6, DECK + 9, (.6, .6, 1.5), '暗', 10)                    # 吊臂
    for x, y, yw in ((11.2, -9.0, 27), (16.2, -6.2, 27)): P.stand(x, y, DECK, (2.6, 2.4, .8), '石', yw); P.stand(x, y, DECK + .8, (2.0, 1.9, 1.3), '板乙', yw, .75); P.bar((x + .3, y - .6, DECK + 1.7), (x + 1.8, y - 3.6, DECK + 2.7), .62, .62, '暗')      # 城防炮

    # ---------- 沙渠：架在墩子上的宽槽，从墙根伸出来往外吐沙 ----------
    a, b = Vector((-13.6, -4.6)), Vector((-16.7, -9.5)); t = (b - a).normalized(); o = Vector((t.y, -t.x)); za, zb = 3.7, 2.9
    P.bar((*a, za - .5), (*b, zb - .5), 4.2, .7, '板乙'); [P.bar((*(a + o * s * 2.0), za + .1), (*(b + o * s * 2.0), zb + .1), .6, 1.4, '石') for s in (-1, 1)]
    for u in (.45, .92): c = a + (b - a) * u; P.stand(c.x, c.y, -3, (3.6, 1.3, 5.3), '板甲', math.degrees(math.atan2(o.y, o.x)))
    for s in (-1, 1): c = a + o * s * 2.6 - t * .2; P.stand(c.x, c.y, DECK - .8, (1.7, 2.4, 5.6), '石', math.degrees(math.atan2(o.y, o.x)), .9)
    c = a - t * .2; P.box((c.x, c.y, 7.1), (7.6, 2.6, 1.2), '石', math.degrees(math.atan2(o.y, o.x))); c = a - t * 1.0; P.box((c.x, c.y, 5.2), (4.4, 1.4, 3.6), '深', math.degrees(math.atan2(o.y, o.x)))                                          # 闸口
    v, f = [], []; path = [(-.2, za + .25), (.35, za * .6 + zb * .4 + .3), (.75, zb + .4)] + [(1 + .9 * q, zb + .35 - (zb + .9) * q * q * 1.0) for q in (0, .12, .24, .36)]; L = (b - a).length
    for k, (u, z) in enumerate(path):
        c = a + (b - a) * u; wd = 1.65 if u <= 1 else 1.65 + (u - 1) * 2.2
        for j in range(7): q = j / 6 * 2 - 1; p = c + o * q * wd; v.append((p.x, p.y, z + .22 * (1 - q * q) + .1 * noise.noise(Vector((k * .8, j * 1.3, 0)))))
    for k in range(len(path) - 1):
        for j in range(6): i = k * 7 + j; f.append((i, i + 1, i + 8, i + 7))
    objs = [K.mesh('玉门-流沙', v, f, flow, 180)]
    def dune(x, y, rx, ry, h, yaw, seed, m=sand):
        """被风堆起来的沙：一面缓一面陡"""
        v, f = [], []; nr, na = 7, 26; Q = Matrix.Rotation(math.radians(yaw), 2)
        for i in range(nr + 1):
            r = i / nr
            for j in range(na): a = 2 * math.pi * j / na; e = 1 + .10 * noise.noise(Vector((math.cos(a) * 1.4 + seed, math.sin(a) * 1.4, seed * 1.7))); p = Q @ Vector((math.cos(a) * r * rx * e + (1 - r) * rx * .22, math.sin(a) * r * ry * e)); v.append((x + p.x, y + p.y, -.55 + (h + .55) * (1 - r * r) ** 1.3 + .12 * noise.noise(Vector((p.x * .5, p.y * .5, seed)))))
        for i in range(nr):
            for j in range(na): a, b_ = i * na + j, i * na + (j + 1) % na; f.append((a, b_, b_ + na, a + na))
        objs.append(K.mesh('玉门-沙堆', v, f, m, 180))
    v, f = [], []; e = b + t * 1.0; na, nr = 12, 9                                                                          # 沙扇
    for k in range(nr + 1):
        r = k / nr
        for q in range(na + 1): g_ = (q / na * 2 - 1); a_ = g_ * .95 * (1 - .15 * r); L_ = 4.2 * (1 - .22 * g_ * g_) * (1 + .10 * noise.noise(Vector((g_ * 2.2, 3, 0)))); p = e + (t * math.cos(a_) + o * math.sin(a_)) * L_ * r + o * g_ * 1.5; v.append((p.x, p.y, (1.7 * (1 - r) ** 1.35 + 1.0 * (1 - r ** 3) + .16 * (1 - r) * math.sin(q * 2.1)) if k < nr else -.7))
    for k in range(nr):
        for q in range(na): i = k * (na + 1) + q; f.append((i, i + na + 1, i + na + 2, i + 1))
    objs.append(K.mesh('玉门-沙扇', v, f, flow, 180))
    dune(17.6, -8.6, 5.0, 2.0, 1.1, 38, 4); dune(21.4, 2.6, 2.2, 2.6, 1.1, 80, 6)

    # ---------- 擂台：门外右手的石台，四角立柱 ----------
    ax, ay, aw = 8.6, -16.0, 16; P.stand(ax, ay, -3, (8.2, 7.0, 3.7), '暗', aw); P.stand(ax, ay, .6, (7.4, 6.2, .9), '石', aw); P.stand(ax, ay, 1.45, (5.6, 4.6, .22), '口', aw)
    P.prism([(ax + 1.9 * math.cos(k * math.pi / 8), ay + 1.9 * math.sin(k * math.pi / 8)) for k in range(16)], 1.5, 1.76, '板乙'); P.prism([(ax + 1.35 * math.cos(k * math.pi / 8), ay + 1.35 * math.sin(k * math.pi / 8)) for k in range(16)], 1.5, 1.82, '口')
    rq = lambda x, y: Matrix.Rotation(math.radians(aw), 2) @ Vector((x, y)) + Vector((ax, ay))
    for sx in (-1, 1): p = rq(sx * 3.4, -2.8); P.stand(*p, .6, (.8, .8, 1.7), '板乙', aw); P.stand(*p, 2.3, (1.1, 1.1, .3), '口', aw)
    for x, h in ((-3.4, 3.6), (-1.5, 4.6), (1.5, 4.6), (3.4, 3.6)): p = rq(x, 2.9); P.stand(*p, .6, (.6, .7, h), '暗', aw)
    for x, w_, z in ((0, 3.6, 4.7), (-2.6, 2.6, 3.7), (2.6, 2.6, 3.7)): p = rq(x, 2.9); P.stand(*p, z - .9, (w_, .5, .8), '板丙', aw); P.eave((*p, z + .25), w_ + .7, 1.9, aw, .28, .45, .8, '瓦', '口', '暗', .25)
    p = Matrix.Rotation(math.radians(aw), 2) @ Vector((0, -4.0)); P.box((ax + p.x, ay + p.y, .35), (2.8, 2.0, .5), '石', aw, pitch=24)

    mats['余火'] = ember
    for m, (v, f) in P.d.items(): o_ = K.mesh('玉门-' + m, v, f, mats[m], None); objs.append(o_)
    v, f = [], []                                                                                                    # 火：几片扭着往上的尖
    for i, (x, y, z, r, h) in enumerate(fires):
        n = len(v); k = 7
        for lv, (s, u) in enumerate(((.75, 0), (1, .22), (.72, .5), (.3, .8))):
            for j in range(k): a = 2 * math.pi * j / k + lv * .5 + i; q = s * r * (1 + .25 * math.sin(a * 2 + i)); v.append((x + math.cos(a) * q + u * r * .9, y + math.sin(a) * q + u * r * .4, z + h * u))
        v.append((x + r * 1.5, y + r * .6, z + h)); f += [(n + l * k + j, n + l * k + (j + 1) % k, n + (l + 1) * k + (j + 1) % k, n + (l + 1) * k + j) for l in range(3) for j in range(k)] + [(n + 3 * k + j, n + 3 * k + (j + 1) % k, n + 4 * k) for j in range(k)]
    objs.append(K.mesh('玉门-火', v, f, fire, 60))
    return K.group('yumen', objs)

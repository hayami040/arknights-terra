"""露华村：苍暮山地脚下的小村，《落叶逐火》的主场。照官方图 Avg_bg_36_g1_easternvillageD（三角大草屋、石板空地、红枫）和 Avg_36_i02（几座屋怎么挨着、石像、粗管子）搭。
五座草屋：主屋、接在它东南的小一号三角屋、东北长青苔的、东南小的、西南四坡小棚；红枫从北、东、西三面托着，南边敞开。半径 1 = 204 像素。"""
from citykit import *
MAT = {
    # 草顶：亮、中、暗、青苔；草边是切口露出来的浅色草
    'th1': ('#cdbfa8', .8, 0), 'th2': ('#b5a692', .85, 0), 'th3': ('#998a7b', .9, 0), 'th4': ('#776a60', .95, 0), 'ts1': ('#75695f', .9, 0), 'ts2': ('#62574f', .95, 0), 'ts3': ('#4f4641', .95, 0), 'ts4': ('#3c3636', .95, 0),
    'moss1': ('#8a9450', .95, 0), 'moss2': ('#666f30', .95, 0), 'ms1': ('#59612f', .95, 0), 'ms2': ('#3f4520', .95, 0),
    'edge1': ('#ead9c4', .8, .06), 'edge2': ('#d3bfaa', .85, .04), 'edge3': ('#b09c8a', .9, .01), 'edge4': ('#84746a', .95, 0), 'soffit': ('#231d1a', 1, 0),
    # 木头
    'wood1': ('#6a5143', .85, 0), 'wood2': ('#523e34', .9, 0), 'wood3': ('#3c2d27', .9, 0), 'beam': ('#957860', .8, 0), 'pale': ('#a08b74', .85, 0), 'pale2': ('#846f5c', .85, 0), 'pent': ('#a58d76', .7, 0), 'pentd': ('#846d5b', .75, 0), 'lip': ('#c4b19c', .7, 0), 'dark': ('#191514', 1, 0),
    'shoji': ('#c9c2b2', .8, .05), 'glow': ('#ffe2b6', .7, 1.0),
    # 地
    'slab1': ('#9b9186', .5, 0), 'slab2': ('#8f857b', .5, 0), 'slab3': ('#81786f', .55, 0), 'crack': ('#3b3731', 1, 0), 'kerb': ('#8f857a', .8, 0),
    'g1': ('#7b8e60', 1, 0), 'g2': ('#5a6430', 1, 0), 'g3': ('#454b20', 1, 0), 'g4': ('#31351a', 1, 0), 'dirt': ('#6f6558', 1, 0), 'litter': ('#7d3a33', 1, 0), 'litter2': ('#a3403d', .9, 0), 'soil': ('#3f342b', 1, 0), 'crop': ('#7f9a48', .9, 0),
    'stone': ('#c4b39c', .7, .02), 'stone2': ('#a18f7a', .8, .01), 'rock1': ('#6d7376', .85, 0), 'rock2': ('#565c5f', .9, 0), 'pipe': ('#a7a9a2', .4, 0), 'pipe2': ('#7f827c', .5, 0),
    # 树
    'mp1': ('#e07a42', .85, .08), 'mp2': ('#cf5a33', .85, .05), 'mp3': ('#b5413c', .9, .03), 'mp4': ('#8a2f33', .95, .02), 'mp5': ('#5a2428', 1, 0), 'my1': ('#d6a848', .85, .04), 'my2': ('#b98a3a', .9, 0), 'my3': ('#7d5c2a', 1, 0),
    'bark': ('#5b4a40', .9, 0), 'bark2': ('#8b7767', .85, 0), 'pn1': ('#4c5222', .95, 0), 'pn2': ('#383d1c', 1, 0), 'pn3': ('#262a16', 1, 0)}

# ---------- 小工具 ----------
_R = random.Random(36); _T = [_R.random() for _ in range(4096)]
def _h(i, j, s): return _T[(i * 73 + j * 179 + s * 911) & 4095]
def vn(x, y, s=0):
    """0～1 的平滑噪声"""
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v)
    return (_h(i, j, s) * (1 - u) + _h(i + 1, j, s) * u) * (1 - v) + (_h(i, j + 1, s) * (1 - u) + _h(i + 1, j + 1, s) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .55 + vn(x * 2.1, y * 2.1, s + 1) * .3 + vn(x * 4.3, y * 4.3, s + 2) * .15
def sm(x, a, b): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def tube(m, k, P, rad, n=7):
    """沿折线的圆管"""
    rings = []
    for i, p in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; d = [b[j] - a[j] for j in range(3)]; l = math.sqrt(sum(c * c for c in d)) or 1; d = [c / l for c in d]
        q = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0); e = [d[1] * q[2] - d[2] * q[1], d[2] * q[0] - d[0] * q[2], d[0] * q[1] - d[1] * q[0]]; l = math.sqrt(sum(c * c for c in e)); e = [c / l for c in e]; f = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]]
        rr = rad[i] if isinstance(rad, (list, tuple)) else rad; rings.append([tuple(p[j] + rr * (e[j] * math.cos(t * 2 * math.pi / n) + f[j] * math.sin(t * 2 * math.pi / n)) for j in range(3)) for t in range(n)])
    N = len(P); m.add(k, [v for r in rings for v in r], [(i * n + t, i * n + (t + 1) % n, (i + 1) * n + (t + 1) % n, (i + 1) * n + t) for i in range(N - 1) for t in range(n)] + [tuple(range((N - 1) * n, N * n))])
class Bag:
    """一片片往里丢四边形，按材质攒"""
    def __init__(s, m): s.m, s.d = m, {}
    def q(s, k, *v): V, F = s.d.setdefault(k, ([], [])); n = len(V); V.extend(v); F.append(tuple(range(n, n + len(v))))
    def end(s):
        for k, (V, F) in s.d.items(): s.m.add(k, V, F)

# ---------- 地 ----------
def rim(a): return 1.02 - .05 * sm(-math.sin(a), .2, .9) + .12 * (vn(a * 1.9 + 9, .5, 4) - .5) + .14 * (vn(a * 5.1 + 3, 2.5, 5) - .5) + .08 * (vn(a * 14, 4.5, 6) - .5)
YARD = [(-.40, -.26), (-.45, -.50), (-.34, -.72), (-.09, -.86), (.18, -.90), (.40, -.82), (.51, -.58), (.48, -.22), (.42, .10), (.24, .22), (.10, .12)]
def gz(x, y):
    """地面高：中间平，往北往东缓缓抬起来，边上往下收"""
    q = math.hypot(x, y); a = math.atan2(y, x) % (2 * math.pi); z = .09 * sm(y, .45, 1.0) + .06 * sm(x, .62, 1.0) + .028 * (fb(x * 4, y * 4, 7) - .5) * sm(q, .45, .8)
    return z + .028 - .36 * sm(q / rim(a), .90, 1.14) - .05 * sm(vn(x * 7, y * 7, 8), .45, .9) * sm(q / rim(a), .72, .95)
def soil(m):
    b = Bag(m); n = 104; st = 2.3 / n; P = [[(-1.15 + i * st, -1.15 + j * st) for i in range(n + 1)] for j in range(n + 1)]; Z = [[gz(x, y) - .006 for x, y in r] for r in P]
    for j in range(n):
        for i in range(n):
            x, y = P[j][i]; x += st / 2; y += st / 2; q = math.hypot(x, y); a = math.atan2(y, x) % (2 * math.pi)
            if q > rim(a) * 1.13: continue
            f = fb(x * 5 + 2, y * 5, 11) + .16 * (vn(x * 26, y * 26, 12) - .5); near = red_near(x, y); k = 'g4' if f < .34 else 'g3' if f < .50 else 'g2' if f < .66 else 'g1'
            if near * .9 + (vn(x * 15, y * 15, 13) - .5) * .9 > .62: k = 'litter' if vn(x * 31, y * 31, 14) < .66 else 'litter2'
            elif -.75 < x < .8 and -.75 < y < .5 and fb(x * 6, y * 6, 15) > .55: k = 'dirt'
            b.q(k, *[(*P[v][u], Z[v][u]) for v, u in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))])
    b.end()
def grass(b, r, n=6400):
    for _ in range(n):
        a = r.uniform(0, 6.283); q = 1.12 * math.sqrt(r.random()); x, y = q * math.cos(a), q * math.sin(a); o = q / rim(a)
        if o > .92 and r.random() < (o - .90) / .20: continue
        up = 0
        if inside((x, y), YARD):
            if inside((x * 1.09 - .002, y * 1.05 + .022), YARD) or vn(x * 13, y * 13, 19) < .42: continue
            up = .012
        f = fb(x * 5 + 2, y * 5, 11) + r.uniform(-.14, .14) + .16 * sm(o, .82, 1.0); near = red_near(x, y); k = 'g4' if f < .34 else 'g3' if f < .50 else 'g2' if f < .64 else 'g1'
        if near * .9 + (vn(x * 15, y * 15, 13) - .5) * .9 > .60: k = 'litter' if r.random() < .6 else 'litter2' if r.random() < .7 else 'mp2'
        elif fb(x * 6, y * 6, 15) > .60: k = 'dirt'
        dab(b, r, k, (x, y, max(gz(x, y), .030 if up else .004) + up + r.uniform(-.001, .006)), (r.uniform(-.35, .35), r.uniform(-.35, .35), 1), r.uniform(.010, .021))
def cut(P, p, d):
    """凸多边形被一条线切成两块"""
    A, B = [], []; n = len(P); s = [(x - p[0]) * d[1] - (y - p[1]) * d[0] for x, y in P]
    for i in range(n):
        j = (i + 1) % n; (A if s[i] >= 0 else B).append(P[i])
        if s[i] * s[j] < 0: t = s[i] / (s[i] - s[j]); q = (P[i][0] + (P[j][0] - P[i][0]) * t, P[i][1] + (P[j][1] - P[i][1]) * t); A.append(q); B.append(q)
    return A, B
def shrink(P, t):
    n = len(P); cx, cy = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n; o = []
    for x, y in P: l = math.hypot(x - cx, y - cy); f = max(0, 1 - t * 1.25 / l); o.append((cx + (x - cx) * f, cy + (y - cy) * f))
    return o
def area(P): return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
def yard(m, r):
    """大石板：几道不规则的宽缝，板与板有一点高低；外沿缺缺角角，落进草里"""
    m.prism('crack', shrink(YARD, .06), -.05, .024); pc = [YARD]; E = list(zip(YARD, YARD[1:] + YARD[:1]))
    on = lambda p, e: abs((p[0] - e[0][0]) * (e[1][1] - e[0][1]) - (p[1] - e[0][1]) * (e[1][0] - e[0][0])) < 1e-7
    for t, a in ((.47, 9), (.50, 98), (.44, 118), (.50, -14), (.52, 76), (.46, 12), (.55, 100), (.48, -6), (.45, 84)):                  # 每次只切最大的那块，t 是切在哪，a 是缝的方向
        P = max(pc, key=area); pc.remove(P); d = (math.cos(math.radians(a)), math.sin(math.radians(a))); w = [p[0] * -d[1] + p[1] * d[0] for p in P]; c = min(w) + (max(w) - min(w)) * t; pc += list(cut(P, (-d[1] * c, d[0] * c), d))
    for P in pc:
        Q = []; n = len(P); cx, cy = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n
        for i in range(n):
            p, q = P[i], P[(i + 1) % n]; l = math.hypot(q[0] - p[0], q[1] - p[1])
            if l < .004: continue
            Q.append(p)
            if any(on(p, e) and on(q, e) for e in E):
                k = int(l / .045)
                for j in range(1, k + 1): t = (j + r.uniform(-.3, .3)) / (k + 1); g = r.choice((0, .012, .03, .05)) * r.uniform(.6, 1.2); x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; c = math.hypot(cx - x, cy - y); Q.append((x + (cx - x) / c * g, y + (cy - y) / c * g))
        Q = shrink(Q, .0065); m.prism(r.choice(('slab1', 'slab1', 'slab2', 'slab2', 'slab3')), Q, -.05, .034 + r.uniform(0, .006), .994)

# ---------- 草屋 ----------
SHADY = {'th1': 'ts1', 'th2': 'ts2', 'th3': 'ts3', 'th4': 'ts4', 'moss1': 'ms1', 'moss2': 'ms2'}                   # 朝西的坡背光，压一档，一面亮一面暗
class Frame:
    """一座屋自己的坐标：u 左右（东为正），v 前后（南是负），a 是整座转多少（正的朝东南偏）"""
    def __init__(s, x, y, a): s.x, s.y, s.a = x, y, a; s.c, s.s = math.cos(a), math.sin(a)
    def __call__(s, u, v, z): return (s.x + s.c * u - s.s * v, s.y + s.s * u + s.c * v, z)
    def box(s, m, k, u, v, z, w, d, h, t=1.0): p = s(u, v, 0); m.box(k, p[0], p[1], z, w, d, h, s.a, t)
    def beam(s, m, k, p, q, w, h): m.beam(k, s(*p), s(*q), w, h)
    def wall(s, b, k, u0, u1, z0, z1, v): b.q(k, s(u0, v, z0), s(u1, v, z0), s(u1, v, z1), s(u0, v, z1))
def pentroof(m, F, u0, u1, v, z, out, drop):
    """墙上伸出来的窄披檐：一块斜板，压着一根根竖条，前沿一条浅边"""
    b = Bag(m); n = max(3, round((u1 - u0) / .026)); t = .011
    for i in range(n):
        a, c = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; j = .006 * (vn(i * 1.7, z * 40, 17) - .5)
        b.q('pent' if vn(i * 1.3, z * 50, 18) > .38 else 'pentd', F(a, v - out - j, z - drop), F(c, v - out - j, z - drop), F(c, v, z), F(a, v, z)); b.q('lip', F(a, v - out - j, z - drop - t), F(c, v - out - j, z - drop - t), F(c, v - out - j, z - drop), F(a, v - out - j, z - drop))
    b.q('dark', F(u0, v - out, z - drop - t), F(u0, v, z - t), F(u1, v, z - t), F(u1, v - out, z - drop - t))
    for u in (u0, u1): b.q('beam', F(u, v - out, z - drop - t), F(u, v - out, z - drop), F(u, v, z), F(u, v, z - t))
    b.end(); k = max(2, round((u1 - u0) / .075))
    for i in range(k + 1): u = u0 + .005 + (u1 - u0 - .010) * i / k; F.beam(m, 'lip', (u, v - out, z - drop), (u, v, z), .010, .006)
def gassho(m, r, x, y, a, w, d, h, ze, th, moss=0, seed=1, ov=.018, step=.0095, pal=('wood1', 'wood2', 'wood3'), cross=.115):
    """又陡又高的三角草屋：屋脊前后走，山墙朝南。w 屋檐总宽，d 进深，h 屋脊高，ze 檐口高，th 草有多厚。返回坐标架和一个函数：高 z 处山墙里面的半宽"""
    F = Frame(x, y, a); W = w / 2; sl = math.atan2(h - ze, W); ns, nc = math.sin(sl), math.cos(sl); L = math.hypot(W, h - ze); nt = max(8, round(L / .017)); nv = max(8, round((d + 2 * ov) / step)); v0, v1 = -d / 2 - ov, d / 2 + ov; b = Bag(m)
    thick = lambda t: th * (1.08 - .16 * t)
    def P(s, t, v, dn=0):
        """草面上的点：t 从檐口到屋脊；草一层压一层，顺坡有一缕缕的起伏"""
        e = min(v - v0, v1 - v) / .034; lipz = .009 * (1 - sm(e, .55, 1.0)); j = t * 3.3 + .22 * (vn(v * 26 + s * 5, 1.5, seed + 3) - .5); f = j - math.floor(j); ledge = .0085 * (1 - f) * sm(e, .8, 1.3) if 0 < t < .97 else 0
        dd = dn + lipz + ledge + .0075 * (vn(v * 70 + s * 9, t * 5, seed) - .5) + .012 * (vn(v * 9 + s * 3, t * 4, seed + 1) - .5); u = W * (1 - t) + ns * dd * (1 if t < .985 else 0); return F(s * u, v, ze + (h - ze) * t + nc * dd)
    def meet(p, s): u, v, z = _loc(F, p); return p if u * s > 0 else F(0, v, z - abs(u) * math.tan(sl))
    for s in (-1, 1):
        G = [[P(s, i / nt, v0 + (v1 - v0) * j / nv) for j in range(nv + 1)] for i in range(nt + 1)]
        for i in range(nt):
            for j in range(nv):
                v = v0 + (v1 - v0) * (j + .5) / nv; t = (i + .5) / nt; f = .55 * vn(v * 75 + s * 9, t * 5.5, seed + 5) + .45 * fb(v * 9, t * 5 + s * 4, seed + 6); e = min(v - v0, v1 - v)
                if e < .024: k = 'edge1' if f > .50 else 'edge2'
                else:
                    k = 'th1' if f > .60 else 'th2' if f > .46 else 'th3' if f > .33 else 'th4'
                    if moss and fb(v * 7 + 3, t * 4.5 + s, seed + 7) + .25 * (f - .5) < moss * (1.12 - .45 * t): k = 'moss1' if f > .47 else 'moss2'
                    if s < 0: k = SHADY[k]
                q = (G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]); b.q(k, *(q if s > 0 else q[::-1]))
        for vv, o in ((v0, -1), (v1, 1)):                                                        # 山墙两头的厚草边：外圈浅、里圈深一点，切口参差
            n2 = max(8, round(L / .014)); prev = None
            for i in range(n2 + 1):
                t = i / n2; jt = lambda k: .005 * (vn(i * .9 + k * 7, s * 3 + 5, seed + 8) - .5); z = lambda dn, k: meet(P(s, t, vv + (0 if k == 0 else o * (.003 + jt(k))), -dn), s)
                row = [z(0, 0), z(thick(t) * .52, 1), z(thick(t) * (1 + .16 * (vn(i * .8, 3, seed + 9) - .5)), 2)]
                if t > .985: row = [F(0, vv, h), F(0, vv + o * .003, h - thick(1) * .52 / nc), F(0, vv + o * .003, h - thick(1) / nc)]
                if prev:
                    for c in (0, 1): q = (prev[c], row[c], row[c + 1], prev[c + 1]); f = vn(i * .55, c * 5 + s * 2, seed + 10); b.q(('edge1' if f > .30 else 'edge2') if c == 0 else ('edge2' if f > .62 else 'edge3' if f > .22 else 'edge4'), *(q if s * o > 0 else q[::-1]))
                    b.q('soffit', prev[2], row[2], F(*_loc(F, row[2], vv - o * .05)), F(*_loc(F, prev[2], vv - o * .05)))
                prev = row
        for j in range(nv):                                                                      # 檐口的切面
            va, vb = v0 + (v1 - v0) * j / nv, v0 + (v1 - v0) * (j + 1) / nv; tk = thick(0); q = (P(s, 0, va), P(s, 0, vb), P(s, 0, vb, -tk), P(s, 0, va, -tk)); b.q('edge2' if vn(va * 60, 2, seed + 11) > .5 else 'edge3', *(q[::-1] if s > 0 else q)); g = [_loc(F, p) for p in q[2:]]; b.q('soffit', q[3], q[2], F(g[0][0] - s * .09, g[0][1], g[0][2] + .02), F(g[1][0] - s * .09, g[1][1], g[1][2] + .02))
    b.end()
    inn = lambda z: max(0, W * (1 - (z - ze) / (h - ze)) - thick(.5) / ns) if z > ze else W - th * 1.5                # 高 z 处，草边里面还剩多宽
    # 屋脊：厚厚一卷草往两边坡上搭下来一截，边是参差的，隔一段绑一道
    b = Bag(m); rr = .020 + .020 * h; nr = round((v1 - v0 + .02) / .0085); A = [math.pi * (i / 4) for i in range(5)]; vr = lambda i: v0 - .010 + (v1 - v0 + .020) * i / nr
    def cap_ring(i):
        v = vr(i); g = rr * (1 + .22 * (vn(i * .35, 3, seed + 12) - .5)); o = [(g * math.cos(q), h - .010 + g * .9 * math.sin(q)) for q in A]; e = [(rr + .034 + .034 * vn(i * .8, s, seed + 14)) for s in (1, 2)]; dn = lambda x: h - x * math.tan(sl) + (.013 + .012 * math.sin(sl)) / nc
        return [F(e[0], v, dn(e[0]) - .006), F(e[0] - .003, v, dn(e[0]) + .004)] + [F(x, v, z) for x, z in o] + [F(-e[1] + .003, v, dn(e[1]) + .004), F(-e[1], v, dn(e[1]) - .006)]
    pr = cap_ring(0)
    for i in range(1, nr + 1):
        ring = cap_ring(i); tie = (i % max(9, round(cross / .0085))) in (4, 5)
        for c in range(len(ring) - 1): f = vn(i * .9, c, seed + 13); b.q(('edge4' if c < 4 else 'ts4') if tie else ('edge2' if f > .55 else 'th1' if f > .3 else 'th2') if c < 4 else ('edge3' if c < 5 and f > .4 else 'ts1' if f > .5 else 'ts2'), pr[c], ring[c], ring[c + 1], pr[c + 1])
        pr = ring
    for q, k in ((cap_ring(0), 'edge2'), (cap_ring(nr), 'edge3')):                             # 草卷两头只露一条厚边，下面才是人字草边
        q = q[1:-1]; lo = [(p[0], p[1], p[2] - .026 - .010 * (c in (2, 3, 4))) for c, p in enumerate(q)]; [b.q(k, lo[c], lo[c + 1], q[c + 1], q[c]) for c in range(len(q) - 1)]
    b.end()
    for u, z in ((0, h - thick(1) / nc - .014), (-.030, h - .030 * math.tan(sl) - thick(1) / nc - .016), (.030, h - .030 * math.tan(sl) - thick(1) / nc - .016)): F.beam(m, 'beam', (u, v0 - .012, z), (u, v0 + .06, z), .013, .012)          # 山墙尖上露出来的梁头
    # 山墙：竖木板，外面几根柱
    b = Bag(m); vw = -d / 2 + .010; u = -inn(ze) - .01
    while u < inn(ze) + .01:
        q = u + r.choice((.016, .020, .024)); top = lambda c: max(0, h - th * 1.0 / nc - abs(c) * math.tan(sl)) if abs(c) < W else 0; z0, z1 = min(top(u), h), min(top(q), h); k = pal[r.choices((0, 1, 2), (3, 4, 3))[0]]; b.q(k, F(u, vw, -.10), F(q, vw, -.10), F(q, vw, z1 + .012), F(u, vw, z0 + .012)); u = q
    b.q('dark', F(-W + .05, -vw, -.1), F(W - .05, -vw, -.1), F(0, -vw, h - .05))
    b.end(); F.box(m, 'wood3', 0, .012, -.10, (inn(ze)) * 2 - .02, d - .05, .10 + ze + .02)
    F.vw, F.inn, F.h, F.v0, F.W, F.sl = vw, inn, h, v0, W, sl; return F
def _loc(F, p, v=None):
    """世界坐标回到屋子自己的坐标"""
    X, Y = p[0] - F.x, p[1] - F.y; return (F.c * X + F.s * Y, v if v is not None else -F.s * X + F.c * Y, p[2])
def rail(m, F, z, w=.013, out=.010, k='beam', pad=0): n = F.inn(z) - pad; F.box(m, k, 0, F.vw - out / 2, z, 2 * n, out, w)
def post(m, F, u, z0, z1, k='beam', w=.011, out=.010): F.box(m, k, u, F.vw - out / 2, z0, w, out, z1 - z0)
def win(m, F, u, z, w, h, k='shoji', bars=1, fr='beam'):
    """窗：凹进去的暗框、纸窗、窗棂"""
    v = F.vw; F.box(m, 'dark', u, v - .002, z - .007, w + .016, .006, h + .014); F.box(m, k, u, v - .005, z, w, .006, h)
    for i in range(bars): F.box(m, fr if k != 'glow' else 'wood2', u + ((i + 1) / (bars + 1) - .5) * w, v - .0085, z, .0055, .005, h)
    F.box(m, fr, u, v - .008, z - .012, w + .022, .012, .007)

def main_house(m, r):
    F = gassho(m, r, -.28, .06, math.radians(-3), .64, .60, .61, .085, .050, moss=.10, seed=20)
    for z, k in ((.185, 'beam'), (.298, 'beam'), (.408, 'beam')): rail(m, F, z, k=k)
    for z0, z1, us in ((0, .185, (-.215, -.12, -.04, .04, .12, .215)), (.198, .298, (-.165, -.055, .055, .165)), (.311, .408, (-.095, 0, .095))):
        for u in us: post(m, F, u, z0, z1)
    # 三层窗。二层三扇、三层两扇纸窗加一扇暗的、顶上一对小的
    for u, k in ((-.110, 'shoji'), (0, 'shoji'), (.110, 'shoji')): win(m, F, u, .222, .062, .050, k, 2)
    for u, k in ((-.050, 'glow'), (.050, 'shoji')): win(m, F, u, .326, .044, .062, k, 1)
    for u, k in ((-.021, 'shoji'), (.021, 'dark')): win(m, F, u, .428, .026, .044, k, 0)
    # 一层：拉门、暗的门洞、一扇亮的
    F.box(m, 'dark', 0, F.vw - .003, .010, .070, .008, .125); F.box(m, 'glow', .016, F.vw - .006, .016, .024, .006, .104)
    for u in (-.080, .080): win(m, F, u, .020, .058, .100, 'pale2', 2, 'wood2')
    for u in (-.168, .168): win(m, F, u, .050, .060, .060, 'wood1', 3, 'beam')
    pentroof(m, F, -.232, .232, F.vw - .002, .196, .058, .032); pentroof(m, F, -.150, .150, F.vw - .002, .302, .032, .018)
    for u in (-.215, -.07, .07, .215): F.box(m, 'beam', u, F.vw - .048, -.05, .013, .013, .204)
    F.box(m, 'kerb', 0, F.vw - .055, -.05, .52, .13, .062)
    # 东边屋面：顺着草边一根铁皮水管，檐下一根横的，拐到墙脚（官方图右侧）
    tk = lambda t, v, o=.018: F(F.W * (1 - t) + math.sin(F.sl) * o, v, .085 + (F.h - .085) * t + math.cos(F.sl) * o); tube(m, 'pipe', [tk(t / 8, F.v0 + .050) for t in range(0, 8)], .0085); tube(m, 'pipe', [tk(.0, F.v0 + .05, .02), tk(0, .10, .02), tk(0, .28, .02)], .0095)
    q = F.vw - .030; tube(m, 'pipe', [F(.245, q, .175), F(.245, q, .10), F(.250, q - .01, .072), F(.285, q - .02, .066), F(.325, q - .03, .060), F(.335, q - .03, .040), F(.335, q - .03, -.04)], .0115); return F
def annex(m, r):
    """接在主屋东南的小一号三角屋：木板浅，山墙上两根弯管子绕上去（Avg_36_i02）"""
    F = gassho(m, r, .100, -.125, math.radians(-2), .36, .40, .355, .055, .042, moss=.0, seed=40, pal=('pale', 'pale2', 'wood1'), cross=.10)
    rail(m, F, .130); rail(m, F, .222); [post(m, F, u, 0, .130, 'wood1') for u in (-.10, -.035, .035, .10)]
    for u, k in ((-.046, 'shoji'), (.046, 'glow')): win(m, F, u, .156, .056, .048, k, 1, 'wood1')
    for u in (-.068, 0, .068): win(m, F, u, .018, .046, .072, 'wood2' if u else 'dark', 1, 'wood1')
    pentroof(m, F, -.135, .135, F.vw - .002, .134, .052, .022)
    sp = lambda x, v, o: F(x, v, F.h - x * math.tan(F.sl) + o); v = -.090                    # 一根粗管子：从墙脚上来，贴着东坡爬到屋脊边，再直着伸出去，顶上一个帽
    tube(m, 'pipe', [F(.206, v, -.04), F(.206, v, .070), F(.200, v, .100), sp(.170, v, .050), sp(.110, v, .044), sp(.075, v, .046), F(.056, v, .335), F(.050, v, .370), F(.050, v, .455)], .0165, 8); p = F(.050, v, 0); m.prism('pipe', poly(8, .030, 0, p[0], p[1]), .455, .474, .55)
    return F
def moss_house(m, r):
    F = gassho(m, r, .33, .49, math.radians(-5), .46, .44, .425, .070, .046, moss=.62, seed=60, cross=.11)
    rail(m, F, .160); rail(m, F, .272); [post(m, F, u, 0, .160) for u in (-.14, -.05, .05, .14)]; [post(m, F, u, .172, .272) for u in (-.085, .085)]
    win(m, F, 0, .192, .060, .060, 'glow', 1); [win(m, F, u, .025, .064, .080, k, 2) for u, k in ((-.095, 'wood2'), (0, 'dark'), (.095, 'wood2'))]
    pentroof(m, F, -.175, .175, F.vw - .002, .166, .064, .024); return F
def small_house(m, r):
    F = gassho(m, r, .640, -.300, math.radians(-7), .32, .32, .300, .055, .038, moss=.16, seed=80, cross=.10)
    rail(m, F, .112); [post(m, F, u, 0, .112) for u in (-.095, .010, .095)]; win(m, F, 0, .140, .046, .040, 'shoji', 1); win(m, F, -.040, .020, .046, .066, 'glow', 1); win(m, F, .050, .030, .040, .040, 'dark', 1)
    pentroof(m, F, -.118, .118, F.vw - .002, .118, .046, .018); pentroof(m, F, -.058, .058, F.vw - .002, .194, .026, .010); return F
def slope(b, F, A0, A1, B0, B1, seed, dark=False, th=.036, step=.0072):
    """一片平的草坡：从檐口线 A0→A1 到屋脊线 B0→B1（各是 (u,v,z)），一层压一层，一缕缕"""
    L = math.dist(A0, A1); n = max(4, round(L / step)); H = math.dist([(A0[i] + A1[i]) / 2 for i in range(3)], [(B0[i] + B1[i]) / 2 for i in range(3)]); k = max(5, round(H / .016)); ax, ay = A1[0] - A0[0], A1[1] - A0[1]; l = math.hypot(ax, ay); ox, oy = ay / l, -ax / l
    def P(i, j, dn=0):
        t = i / k; u = j / n; a = [A0[c] + (A1[c] - A0[c]) * u for c in range(3)]; e = [B0[c] + (B1[c] - B0[c]) * u for c in range(3)]; q = t * 2.6 + .2 * (vn(u * L * 26, 1, seed) - .5); d = .008 * (1 - q % 1) * (t < .95) + .008 * (vn(u * L * 80, t * 4, seed + 1) - .5) + .006 * (vn(u * L * 10, t * 3, seed + 2) - .5) - dn; return F(a[0] + (e[0] - a[0]) * t + ox * d * .6, a[1] + (e[1] - a[1]) * t + oy * d * .6, a[2] + (e[2] - a[2]) * t + d * .8)
    for i in range(k):
        for j in range(n): f = .5 * vn(j * .62, i * .22 + j * .013, seed + 3) + .45 * fb(j * .08, i * .16, seed + 4); q = 'th1' if f > .62 else 'th2' if f > .40 else 'th3' if f > .24 else 'th4'; b.q(SHADY[q] if dark else q, P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j))
    for j in range(n): f = vn(j * .5, 3, seed + 5); lo = lambda j: F(*(lambda q: (q[0] - ox * .010, q[1] - oy * .010, q[2] - th * (1 + .25 * (vn(j * .9, 1, seed + 6) - .5))))(_loc(F, P(0, j)))); b.q('edge1' if f > .4 else 'edge2', lo(j), lo(j + 1), P(0, j + 1), P(0, j))
def shed(m, r, x=-.67, y=-.42, a=math.radians(3), w=.40, d=.27, z=.105, h=.265):
    """四坡草顶小棚（官方图右边那座）：矮、长，坡是平的，屋脊长，压一条深色的脊；前面敞着，几根柱"""
    F = Frame(x, y, a); b = Bag(m); W, D, R = w / 2, d / 2, w * .34; p, q, g, e = (-W, -D, z), (W, -D, z), (W, D, z), (-W, D, z); s, t = (-R, 0, h), (R, 0, h)
    slope(b, F, p, q, s, t, 201); slope(b, F, g, e, t, s, 211); slope(b, F, q, g, t, t, 221); slope(b, F, e, p, s, s, 231, True); b.q('soffit', *[F(c[0], c[1], z - .030) for c in (p, e, g, q)]); b.end()
    for c, k in ((p, 'edge3'), (q, 'edge2'), (g, 'edge2'), (e, 'edge4')): o = (s if c[0] < 0 else t); F.beam(m, k, (c[0], c[1], z - .002), (o[0], o[1], h - .004), .026, .014)
    F.beam(m, 'ts4', (-R - .016, 0, h - .012), (R + .016, 0, h - .012), .050, .020); F.beam(m, 'edge2', (-R - .022, 0, h + .006), (R + .022, 0, h + .006), .026, .014)
    F.box(m, 'wood3', 0, .03, -.1, w * .80, d * .60, .1 + z - .02); F.box(m, 'pale2', -.095, -d * .27, -.1, .110, .012, .180); F.box(m, 'wood1', .11, -d * .27, -.1, .085, .010, .180)
    for u in (-.155, -.035, .055, .155): F.box(m, 'beam', u, -d * .42, -.1, .014, .014, .1 + z - .02)
    F.box(m, 'beam', 0, -d * .42, .040, .32, .012, .011); [F.box(m, k, u, -d * .36, -.02, .036, .03, .060) for u, k in ((.005, 'pale'), (.090, 'pale2'), (.125, 'wood1'))]

# ---------- 空地上的东西 ----------
def statue(m, x, y):
    """披甲持矛的石像，立在方座上"""
    m.box('stone2', x, y, -.05, .116, .116, .092, .05); m.box('stone', x, y, .042, .084, .084, .046, .05); m.box('stone2', x, y, .088, .100, .100, .010, .05); z = .098; pr = lambda k, dx, dy, r0, z0, z1, t, n=8: m.prism(k, [(x + dx + (p[0]) * 1.15, y + dy + p[1] * .85) for p in poly(n, r0, .2)], z + z0, z + z1, t)
    for s in (-1, 1): pr('stone2', s * .0115, 0, .0095, 0, .046, .85, 6)
    pr('stone', 0, 0, .025, .034, .062, .70); pr('stone', 0, 0, .017, .060, .092, 1.32); pr('stone', 0, 0, .025, .090, .100, .55); pr('stone', 0, -.001, .0115, .098, .120, .80)
    for s in (-1, 1): m.box('stone', x + s * .0075, y, z + .116, .007, .007, .016, 0, .2); m.beam('stone2', (x + s * .026, y, z + .088), (x + s * .033, y - .010, z + .052), .012, .012)
    m.box('stone2', x - .040, y - .012, z, .009, .009, .140, 0); m.box('stone', x - .040, y - .012, z + .136, .016, .009, .026, 0, .1)
def lantern(m, x, y, s=1.0):
    q = lambda k, r0, z0, z1, t=1, n=6: m.prism(k, poly(n, r0 * s, .3, x, y), z0 * s, z1 * s, t)
    q('stone2', .032, -.05, .040, .85); q('stone', .0135, .040, .094, .85, 8); q('stone2', .025, .092, .102, 1.12); q('stone', .019, .102, .130); q('stone2', .038, .128, .137, .92); q('stone', .035, .137, .156, .30); q('stone2', .009, .154, .174, .5); m.box('dark', x, y - .0175 * s, .108 * s, .015 * s, .004, .016 * s)
def plot(m, r, x=-.81, y=-.05, a=.10):
    """西边的菜地：石头围边，四条绿垄"""
    F = Frame(x, y, a); F.box(m, 'soil', 0, 0, -.1, .25, .26, .112)
    for s in (-1, 1): F.box(m, 'kerb', 0, s * .135, -.1, .285, .016, .124); F.box(m, 'kerb', s * .135, 0, -.1, .016, .27, .124)
    b = Bag(m)
    for i in range(4):
        u = -.09 + i * .06
        F.box(m, 'g2', u, 0, .010, .034, .24, .012, .8)
        for j in range(60): p = F(u + r.uniform(-.013, .013), r.uniform(-.115, .115), 0); dab(b, r, r.choice(('crop', 'crop', 'g1', 'g2')), (p[0], p[1], r.uniform(.022, .036)), (r.uniform(-.7, .7), r.uniform(-.4, .4), 1), r.uniform(.007, .012))
    b.end()
def rock(m, r, x, y, s, k='rock1'):
    n = 8; z = gz(x, y) - .02; A = [(x + s * r.uniform(.8, 1.15) * math.cos(i * 2 * math.pi / n), y + s * r.uniform(.7, 1.0) * math.sin(i * 2 * math.pi / n), z) for i in range(n)]; B = [(x + (p[0] - x) * r.uniform(.6, .85), y + (p[1] - y) * r.uniform(.6, .85), z + s * r.uniform(.55, .85)) for p in A]
    m.add(k, A + B, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n, n + 1, n + 2, n + 3, n + 4), (n, n + 4, n + 5, n + 6, n + 7)])

# ---------- 树 ----------
SUN = (.342, .940, .3057)                                                                          # 往太阳走一步，抬高多少
AIM = [(-.10, y, .33) for y in (-.18, 0, .16, .32)] + [(-.02, y, .17) for y in (-.18, .02, .22)] + [(.44, y, .22) for y in (.32, .48, .64)] + [(.50, y, .14) for y in (.34, .52)] + [(.72, -.38, .14), (.72, -.22, .14), (.19, -.2, .18)] + [(x, y, .0) for x in (.26, .34, .42) for y in (-.72, -.50, -.28, -.06)] + [(-.81, -.10, .02), (-.81, .04, .02)]   # 这些地方要晒得到太阳
def cap(x, y, rad):
    """(x,y) 处的树最高能到多少，才不挡上面那些地方的太阳"""
    h = 9
    for a, b, z in AIM:
        t = (x - a) * SUN[0] + (y - b) * SUN[1]
        if t > .05 and abs((x - a) * SUN[1] - (y - b) * SUN[0]) < rad: h = min(h, z + t * SUN[2] + .015)
    return h
MAPLES = []
def red_near(x, y): return max([0] + [1 - math.hypot(x - a, y - b) / (.10 + 1.0 * c) for a, b, c in MAPLES])
def plan(r):
    """先定每棵枫树站哪、多大：绕北、东、西三面排三圈，连成一片，挡太阳的地方换成矮枫丛；南边不站"""
    H = [(-.28, .06, .36, .33), (.10, -.12, .22, .26), (.33, .49, .26, .25), (.64, -.30, .19, .19), (-.67, -.42, .22, .17), (-.81, -.05, .17, .17)]; out = []
    for q0, sp, R0, a0, a1 in ((.93, 10.5, .128, -24, 192), (.77, 12, .118, -14, 182), (.62, 14, .105, -2, 176), (.50, 16, .095, 60, 120)):
        a = a0 + r.uniform(0, 4)
        while a < a1:
            for _ in range(5):
                t = math.radians(a + r.uniform(-3.5, 3.5)); q = q0 + r.uniform(-.05, .05); x, y = q * math.cos(t), q * math.sin(t); R = R0 * r.uniform(.80, 1.22)
                if any(abs(x - hx) < hw + R * .25 and abs(y - hy) < hd + R * .25 for hx, hy, hw, hd in H) or any(math.hypot(x - b, y - c) < (R + d) * .50 for b, c, d, _ in out): continue
                top = min(cap(x, y, R * .75), r.uniform(1.7, 2.5) * R + .13); R = min(R, top * .62)
                if top > .115: out.append((x, y, R, top)); break
            a += sp
    return out
def dab(b, r, k, p, n, s):
    """一片叶子似的色块：不规则四边形，法线大致是 n"""
    l = math.sqrt(sum(c * c for c in n)) or 1; n = [c / l for c in n]; q = (1, 0, 0) if abs(n[0]) < .8 else (0, 1, 0); e = [n[1] * q[2] - n[2] * q[1], n[2] * q[0] - n[0] * q[2], n[0] * q[1] - n[1] * q[0]]; l = math.sqrt(sum(c * c for c in e)); e = [c / l for c in e]; f = [n[1] * e[2] - n[2] * e[1], n[2] * e[0] - n[0] * e[2], n[0] * e[1] - n[1] * e[0]]; a = r.uniform(0, 6.28); V = []
    for i in range(5): t = a + i * 1.2566 + r.uniform(-.25, .25); w = s * r.uniform(.55, 1.1); V.append(tuple(p[j] + w * (e[j] * math.cos(t) + f[j] * math.sin(t)) for j in range(3)))
    b.q(k, *V)
def tuft(b, r, x, y, z, R, H, ks, n, s):
    """一团树冠：扁的，上面朝太阳那侧亮，底下和朝南的一侧暗。里面有个暗芯挡住漏光"""
    N = 8; A = [(x + R * .72 * math.cos(i * .785), y + R * .72 * math.sin(i * .785), z - H * .20) for i in range(N)]; B = [(x + R * .48 * math.cos(i * .785), y + R * .48 * math.sin(i * .785), z + H * .48) for i in range(N)]
    for i in range(N): b.q(ks[3], A[i], A[(i + 1) % N], B[(i + 1) % N], B[i])
    b.q(ks[2], *B); b.q(ks[3], *A[::-1])
    for i in range(n):
        c = r.uniform(-.42, 1); a = r.uniform(0, 6.283); q = math.sqrt(max(0, 1 - c * c)); d = (q * math.cos(a), q * math.sin(a), c); g = r.uniform(.84, 1.10) * (1 + .16 * math.sin(a * 3 + x * 40)); lit = d[0] * .33 + d[1] * .52 + d[2] * .75 + r.uniform(-.22, .22)
        k = ks[0] if lit > .62 else ks[1] if lit > .22 else ks[2] if lit > -.28 else ks[3]; dab(b, r, k, (x + R * g * d[0], y + R * g * d[1], z + H * g * d[2]), (d[0] * .8 + r.uniform(-.35, .35), d[1] * .8 + r.uniform(-.35, .35), d[2] + .55 + r.uniform(-.2, .3)), s * r.uniform(.8, 1.25))
RED = [('mp1', 'mp2', 'mp3', 'mp4'), ('mp2', 'mp3', 'mp3', 'mp4'), ('mp2', 'mp3', 'mp4', 'mp5'), ('mp3', 'mp3', 'mp4', 'mp5')]; YEL = ('my1', 'my2', 'my2', 'my3')
def maple(m, b, r, x, y, R, top, ks):
    """一棵枫：弯的主干分三四根枝，每根枝头托一层扁扁的叶子，高低错开"""
    g = gz(x, y); lean = r.uniform(-.03, .03); fork = (x + lean, y - .01, g + (top - g) * .28); tube(m, 'bark', [(x, y, g - .05), (x + lean * .4, y, g + (top - g) * .16), fork], [.014, .011, .009], 6); n = 5 if R < .10 else 7 if R < .13 else 8; a0 = r.uniform(0, 6.28)
    for i in range(n):
        f = i / (n - 1); a = a0 + i * 2.4; q = R * (.72 - .62 * f) * r.uniform(.85, 1.15); pr = R * r.uniform(.50, .66) * (1 - .12 * f); H = pr * r.uniform(.34, .48); z = g + (top - g) * (.40 + .52 * f) - .4 * H; px, py = x + lean + q * math.cos(a), y + q * math.sin(a)
        tube(m, 'bark2' if i % 2 else 'bark', [fork, ((fork[0] + px) / 2, (fork[1] + py) / 2, (fork[2] + z) / 2 - .008), (px, py, z)], [.008, .006, .004], 5); tuft(b, r, px, py, z, pr, H, ks, int(7000 * pr * pr) + 80, .0105)
def pine(m, b, r, x, y, h, R):
    """松和柏：一层层横枝，越往上越短，枝头微微下垂"""
    g = gz(x, y); tube(m, 'bark', [(x, y, g - .05), (x, y, g + h * .9)], [.013, .004], 5); n = max(7, round(h / .038)); a0 = r.uniform(0, 6)
    for i in range(n):
        f = i / n; z = g + h * (.16 + .80 * f); q = R * (1 - f) ** .85 + .012; c = 11 if f < .4 else 9 if f < .7 else 6
        for j in range(c):
            a = a0 + i * .8 + j * 2 * math.pi / c + r.uniform(-.3, .3); l = q * r.choice((.62, .8, .95, 1.05, 1.2)); w = l * r.uniform(.28, .44) + .008; ca, sa = math.cos(a), math.sin(a); dz = -l * r.uniform(.12, .42); k = 'pn1' if ca * .33 + sa * .6 > .1 and r.random() < .8 else 'pn2' if r.random() < .7 else 'pn3'
            T = lambda u, v, e: (x + ca * u - sa * v, y + sa * u + ca * v, z + e); b.q(k, T(0, 0, .018), T(l * .62, -w * .5, dz * .55), T(l, 0, dz), T(l * .62, w * .5, dz * .55)); b.q('pn3', T(0, 0, -.004), T(l * .62, w * .5, dz * .55 - .012), T(l, 0, dz), T(l * .62, -w * .5, dz * .55 - .012))
    b.q('pn1', (x - .009, y, g + h * .92), (x + .009, y, g + h * .92), (x, y + .003, g + h * 1.04))
def leaves(b, r, P, n, zf):
    """落叶：一片一片贴在地上，成堆，不匀撒"""
    for x, y, R in P:
        for _ in range(int(n * R)):
            a, q = r.uniform(0, 6.283), R * r.random() ** .8; u, v = x + q * math.cos(a) * 1.4, y + q * math.sin(a) * .8; dab(b, r, r.choices(('litter2', 'litter', 'mp2'), (5, 3, 2))[0], (u, v, zf(u, v) + r.uniform(.002, .005)), (r.uniform(-.2, .2), r.uniform(-.2, .2), 1), r.uniform(.007, .013))

def build(m):
    r = random.Random(2019); MAPLES[:] = []; T = plan(random.Random(77)); MAPLES[:] = [(x, y, R) for x, y, R, _ in T]
    soil(m); yard(m, r); main_house(m, r); annex(m, r); moss_house(m, r); small_house(m, r); shed(m, r); statue(m, .055, -.615); lantern(m, -.285, -.535, 1.0); plot(m, r)
    b = Bag(m); yel = {min(range(len(T)), key=lambda i: math.hypot(T[i][0] - a, T[i][1] - c)) for a, c in ((-.80, .28), (.90, .16), (.70, .62))}
    for i, (x, y, R, top) in enumerate(T): maple(m, b, r, x, y, R, top, YEL if i in yel else RED[max(0, min(3, int(fb(x * 2.6 + 1, y * 2.6, 33) * 5 - 1.25 + r.uniform(-.6, .6))))])
    for a, q, h, R in ((158, 1.0, .46, .10), (146, .99, .56, .11), (120, 1.02, .50, .105), (101, 1.03, .40, .09), (58, 1.03, .46, .10), (43, 1.0, .58, .115), (33, 1.02, .50, .10), (12, 1.0, .52, .11), (2, .97, .42, .09), (-24, .97, .40, .09), (178, .99, .40, .09)): x, y = q * math.cos(math.radians(a)), q * math.sin(math.radians(a)); pine(m, b, r, x, y, min(h, max(.2, cap(x, y, R * .7))), R)
    grass(b, r); leaves(b, r, [(.38, -.74, .15), (-.34, -.74, .16), (.52, -.06, .12), (-.02, -.84, .11), (.84, -.50, .14), (-.50, -.62, .12), (.20, .16, .08), (-.62, -.18, .08), (.30, -.88, .11), (-.12, -.74, .05)], 1100, lambda x, y: .040 if inside((x, y), YARD) else gz(x, y)); b.end()
    for x, y, s in ((.60, .26, .06), (.68, .20, .045), (.86, -.40, .05), (-.46, -.84, .05), (-.90, -.34, .045), (.64, -.68, .055), (.73, -.62, .035), (-.68, -.68, .04)): rock(m, r, x, y, s, r.choice(('rock1', 'rock2')))

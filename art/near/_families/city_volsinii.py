"""沃尔西尼：叙拉古老城。照官方俯瞰图 Avg_33_i14 搭：一大片挤满的矮红瓦，街是刻进去的细缝；左边一条直直的深街，尽头突然立起一簇灰高楼；
城心是 Avg_bg_33_g1_srcstreet 那座带两个小拱塔的旧楼和它前面的湿广场；东北一座大剧院（外形官方没画，只做大屋顶加舞台塔楼）。
地块全是四边形：四条南北向的街把城分成四列，每列斜着横切，再对半切，得到街区；街区沿边排一圈房子，中间留暗院子。瓦坡一律 12 到 14 度，再陡朝镜头那面会全黑。"""
from citykit import *
MAT = {'tile': ('#8f3820', .55, 0), 'tile2': ('#7a3524', .6, 0), 'tile3': ('#6f5a45', .6, 0), 'tile4': ('#5d5a42', .6, 0),
       'plaster': ('#a89c90', .8, 0), 'plaster2': ('#8d8176', .8, 0), 'plaster3': ('#a08a6c', .8, 0), 'trim': ('#b9ad9f', .75, 0), 'win': ('#22272b', .5, 0), 'arch': ('#1b1e21', .8, 0),
       'wet': ('#3f6f88', .3, 0), 'lane': ('#2b3034', .7, 0), 'glow': ('#ef973f', .7, 2.0), 'dim': ('#ef973f', .7, .7),
       'grey': ('#5d666c', .7, 0), 'grey2': ('#4b545a', .7, 0), 'rib': ('#3b4348', .7, 0), 'greytop': ('#87929a', .65, 0),
       'tree': ('#26331f', .95, 0), 'tent': ('#d9cebf', .7, 0), 'blue': ('#3f6f9e', .7, 0), 'green': ('#2f5a44', .7, 0), 'orange': ('#ef973f', .7, .45)}

# ---------- 小工具 ----------
mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
dist = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1])
mid = lambda Q: (sum(p[0] for p in Q) / len(Q), sum(p[1] for p in Q) / len(Q))
wave = lambda x, y, s=0.: .5 + .25 * (math.sin(x * 7 + y * 4 + s) + math.sin(y * 8 - x * 5 + s * 2.3))
def bil(Q, s, t): return mix(mix(Q[0], Q[1], s), mix(Q[3], Q[2], s), t)
def sub(Q, s0, s1, t0, t1): return [bil(Q, s0, t0), bil(Q, s1, t0), bil(Q, s1, t1), bil(Q, s0, t1)]
def inset(P, ts):
    """四边形（逆时针）每条边各往里收一点；ts 第 i 个管 P[i]→P[i+1]，负数是往外放"""
    n = len(P); L = []; o = []
    if not isinstance(ts, (list, tuple)): ts = [ts] * n
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y) or 1; L.append((x - (Y - y) / l * ts[i], y + (X - x) / l * ts[i], (X - x) / l, (Y - y) / l))
    for i in range(n):
        x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c
        if abs(k) < 1e-6: o.append((u, v)); continue
        s = ((u - x) * d - (v - y) * c) / k; o.append((x + a * s, y + b * s))
    return o
def rect(x, y, w, d, a=0): ca, sa = math.cos(a), math.sin(a); return [(x + ca * i * w / 2 - sa * j * d / 2, y + sa * i * w / 2 + ca * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def curve(pts):
    """x 是 y 的光滑函数，街的中线"""
    def f(y):
        i = 0
        while i < len(pts) - 2 and y > pts[i + 1][0]: i += 1
        (y0, x0), (y1, x1) = pts[i], pts[i + 1]; g = lambda j: (pts[min(j + 1, len(pts) - 1)][1] - pts[max(j - 1, 0)][1]) / (pts[min(j + 1, len(pts) - 1)][0] - pts[max(j - 1, 0)][0]); t = (y - y0) / (y1 - y0); h = y1 - y0
        return x0 * (2 * t ** 3 - 3 * t * t + 1) + g(i) * h * (t ** 3 - 2 * t * t + t) + x1 * (3 * t * t - 2 * t ** 3) + g(i + 1) * h * (t ** 3 - t * t)
    return f

# ---------- 房子 ----------
def roof(m, k, Q, z, axis=0, hip=1., over=.006, pitch=.24, gable='plaster'):
    """盖在任意四边形上的缓瓦顶。axis 0：脊顺着 Q[0]→Q[1]；hip 是两头斜进去多少（占半进深），0 就是两坡。返回脊两端"""
    if axis: Q = Q[1:] + Q[:1]
    E = inset(Q, -over); a, b = mix(E[0], E[3], .5), mix(E[1], E[2], .5); L = dist(a, b); D = (dist(E[0], E[3]) + dist(E[1], E[2])) / 4; f = min(.49, hip * D / L); p, q = mix(a, b, f), mix(a, b, 1 - f); h = pitch * (min(D, f * L) if hip > .2 else D)
    V = [(*c, z) for c in E] + [(*p, z + h), (*q, z + h)]; m.add(k, V, [(0, 1, 5, 4), (2, 3, 4, 5), (3, 2, 1, 0)]); m.add(k if hip > .2 else gable, V, [(1, 2, 5), (3, 0, 4)]); return (*p, z + h), (*q, z + h), E
def shed(m, k, Q, z0, z1, over=.004):
    """单坡：南边低、北边高，贴着院墙的小披屋"""
    E = inset(Q, -over); m.add(k, [(*E[0], z0), (*E[1], z0), (*E[2], z1), (*E[3], z1), (*E[2], z0 - .004), (*E[3], z0 - .004)], [(0, 1, 2, 3), (1, 4, 2), (0, 3, 5), (2, 4, 5, 3), (0, 5, 4, 1)])
def ridges(m, k, p, q, E, z, w=.0055):
    """大屋顶的脊和斜脊各压一道脊瓦，顶上那条窄边会吃光；z 是檐口高"""
    m.beam(k, (p[0], p[1], p[2] - .001), (q[0], q[1], q[2] - .001), w, .0032)
    for c, t in ((0, p), (3, p), (1, q), (2, q)): m.beam(k, (*mix(E[c], t, .03), z), (t[0], t[1], t[2] - .001), w * .9, .0026)
def onwall(m, k, p, q, f, z, w, h, e=.0009):
    """贴在 p→q 这面墙上的一块（窗、门、招牌），f 是位置 0~1，墙的外面在 p→q 的右手边"""
    L = dist(p, q); ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; nx, ny = uy, -ux; x, y = p[0] + (q[0] - p[0]) * f + nx * e, p[1] + (q[1] - p[1]) * f + ny * e; w /= 2
    m.add(k, [(x - ux * w, y - uy * w, z), (x + ux * w, y + uy * w, z), (x + ux * w, y + uy * w, z + h), (x - ux * w, y - uy * w, z + h)], [(0, 1, 2, 3)])
def windows(m, p, q, z0, z1, rows, sp=.019, w=.008, h=.011, k='win'):
    n = max(1, int(dist(p, q) / sp))
    for j in range(rows):
        for i in range(n): onwall(m, k, p, q, (i + .5) / n, z0 + (z1 - z0) * (j + .5) / rows - h / 2, w, h)
def blob(m, r, x, y, z, s, k='tree'):
    """一团树：三圈六边形，歪一点"""
    a = r.uniform(0, 1); V = [(x, y, z)]
    for f, g in ((.75, .25), (1., .75), (.62, 1.3)):
        for i in range(6): t = a + i * math.pi / 3 + g; q = s * f * r.uniform(.8, 1.15); V.append((x + q * math.cos(t), y + q * math.sin(t), z + s * g))
    V.append((x, y, z + s * 1.55)); F = []
    for c in (1, 7): F += [(c + i, c + (i + 1) % 6, c + 6 + (i + 1) % 6, c + 6 + i) for i in range(6)]
    F += [(13 + i, 13 + (i + 1) % 6, 19) for i in range(6)]; m.add(k, V, F)

RIM = [(0, .955), (18, .90), (38, .89), (56, .73), (72, .80), (90, .86), (106, .80), (124, .85), (143, .97), (158, .95), (176, .79), (194, .92), (212, .94), (230, .75), (246, .82), (262, .93), (280, .91), (300, .74), (317, .77), (334, .90), (348, .97), (360, .955)]      # 城外沿：方位角（东起逆时针）→ 半径
class City:
    def __init__(s, m): s.m = m; s.r = random.Random(29); s.lit = []; s.n = 0; s.blocks = 0; s.keep_out = []; s.at = []
    def edge(s, x, y):
        """离城边还有多远（负数在城外）。外沿是不规则的一团：往西北鼓出去托住高楼，南边、东边各伸一块"""
        t = math.degrees(math.atan2(y, x)) % 360; k = max(i for i in range(len(RIM) - 1) if RIM[i][0] <= t); (a, p), (b, q) = RIM[k], RIM[k + 1]; f = (t - a) / (b - a); f = f * f * (3 - 2 * f); t = math.radians(t)
        return p + (q - p) * f + .016 * math.sin(9 * t + 1.7) + .012 * math.sin(17 * t) - math.hypot(x, y)
    def tile(s): return s.r.choices(('tile', 'tile2', 'tile3', 'tile4'), (68, 25, 5, 2))[0]
    def house(s, Q, h, axis=0, hip=1., over=.0055, k=None, south=None, apron=True, extra=True):
        """一栋房：墙、缓瓦顶；south 是朝南露在外面的那条边（用来开窗），None 是不露"""
        m, r = s.m, s.r; s.n += 1; s.at.append((*mid(Q), max(dist(Q[0], Q[2]), dist(Q[1], Q[3])) / 2)); k = k or s.tile(); wk = r.choices(('plaster', 'plaster2', 'plaster3'), (6, 3, 1))[0]; pt = r.uniform(.215, .246)
        m.prism(wk, Q, -.02 if apron else -.3, h)
        if apron: m.prism('lane', inset(Q, -.022), -.3, .002 + r.random() * .002)
        p, q, E = roof(m, k, Q, h, axis, hip, over, pt, wk)
        if south:
            a, b = south; L = dist(a, b)
            if L > .026: n = max(1, int(L / r.uniform(.017, .024))); z = [h - .017] if h < .037 or r.random() < .3 else [h - .017, h - .035]; [onwall(m, 'win', a, b, (i + .5) / n, y, .0075, .0105) for i in range(n) for y in z if r.random() < .93]; s.lit.append((a, b, n, z))
        if not extra: return
        A = Q[1:] + Q[:1] if axis else Q; L, D = dist(A[0], A[1]), dist(A[0], A[3]); t = r.random(); g = math.atan2(q[1] - p[1], q[0] - p[0]); u = mix(p, q, r.uniform(.2, .8))
        if t < .13: m.box(wk, u[0], u[1], p[2] - .006, .007, .009, .014, g)                                                                                  # 烟囱
        elif t < .21 and D > .042 and L > .05: B = rect(u[0], u[1], D * .75, D * .5, g); m.prism(wk, B, p[2] - .012, p[2] + .007); roof(m, k, B, p[2] + .007, 0, 1., .004, pt, wk)       # 顶上加出来的一间
        elif t < .40 and L > .058:                                                                                                                            # 横插一道山墙，朝街或朝院
            c = r.uniform(.28, .72); w = r.uniform(.30, .42); lo, hi = ((-.05, .5) if r.random() < .7 else (.5, 1.05)); B = sub(A, max(0, c - w / 2), min(1, c + w / 2), lo, hi); hh = h + r.uniform(-.001, .004); m.prism(wk, B, h - .03, hh); roof(m, r.choice((k, k, 'tile2')), B, hh, 1, 0., .004, pt, wk)
        elif t < .47 and D > .04: s.patch(E, p, q, r)
        elif t < .53 and D > .04 and hip < .2: [s.patch(E, p, q, r, 'win', (f, f + .10, .45, .72)) for f in (.2, .45, .7)[:r.choice((2, 3))]]                                                       # 一排天窗
    def patch(s, E, p, q, r, k=None, at=None):
        """瓦面上补过的一块，颜色跳一档"""
        a, b = (E[0], E[1]); z = p[2]; f, g = sorted((r.uniform(.15, .8), r.uniform(.2, .85)))
        if g - f < .15: g = f + .2
        if at: f, g = at[:2]
        P = lambda u, v: (lambda lo, hi: (lo[0] + (hi[0] - lo[0]) * v, lo[1] + (hi[1] - lo[1]) * v))(mix(a, b, .18 + .64 * u), mix(p, q, u)); zz = lambda v: z - dist(mix(p, q, .5), mix(a, b, .5)) * .24 * (1 - v) + .0012; v0, v1 = at[2:] if at else r.choice(((.08, .55), (.35, .9), (.1, .9)))
        s.m.add(k or r.choice(('tile2', 'tile2', 'tile3', 'tile4', 'tile')), [(*P(f, v0), zz(v0)), (*P(g, v0), zz(v0)), (*P(g, v1), zz(v1)), (*P(f, v1), zz(v1))], [(0, 1, 2, 3)])
    def ok(s, Q):
        c = mid(Q); return not any(inside(c, P) or any(inside(mix(c, q, .86), P) for q in Q) or any(inside(mix(c, mix(Q[i], Q[i - 1], .5), .86), P) for i in range(4)) for P in s.keep_out)
    def lot(s, Q, h, axis, hip, south=None, deep=0):
        """放一栋：撞上留空的地方就劈成小的再试；越靠外越稀越矮"""
        r = s.r; c = mid(Q); e = s.edge(*c)
        if not s.ok(Q):
            if deep > 1: return
            a = dist(Q[0], Q[1]) > dist(Q[1], Q[2]); P = [sub(Q, 0, .48, 0, 1), sub(Q, .52, 1, 0, 1)] if a else [sub(Q, 0, 1, 0, .48), sub(Q, 0, 1, .52, 1)]
            for i, q in enumerate(P):
                if min(dist(q[0], q[1]), dist(q[1], q[2])) > .020: s.lot(q, h * r.uniform(.84, .96), 0 if dist(q[0], q[1]) >= dist(q[1], q[2]) else 1, hip, (q[0], q[1]) if south and (a or i == 0) else None, deep + 1)
            return
        if math.hypot(*c) > .938 or e < -.045 or (e < 0 and r.random() > .32) or (e < .08 and r.random() > .74): return
        if c[1] > .16 and 0 < c[0] - MAIN(c[1]) < .11: h = min(h, .031)                          # 主街斜出去那段，南边的房子压矮，街才看得见
        if e < .09: h *= .66 + 3 * max(0, e); g = max(0, .06 - e); w, d = dist(Q[0], Q[1]), dist(Q[1], Q[2]); Q = inset(Q, [min(d * .2, .16 * g + .002) , min(w * .2, .16 * g + .002)] * 2); return s.house(Q, max(.026, h), axis, hip, .0055, None, south, e > .05, e > .04)
        s.house(Q, h, axis, hip, .0055, None, south)
    def height(s, x, y): return .042 + .014 * wave(x, y, 1.3)
    def row(s, Q, ax, lead, south, h0):
        """一排挨着的房子，沿 Q[0]→Q[1] 切开。ax=1 说明这一排是南北走的。lead 是标准面宽"""
        r = s.r; L = (dist(Q[0], Q[1]) + dist(Q[3], Q[2])) / 2; D = (dist(Q[0], Q[3]) + dist(Q[1], Q[2])) / 2; n = max(1, round(L / lead)); cut = [0] + [(i + r.uniform(-.24, .24)) / n for i in range(1, n)] + [1]
        for i in range(n):
            w = (cut[i + 1] - cut[i]) * L; end = i in (0, n - 1); f, b = r.choice((0, 0, .003, .006, .010)) / D, r.choice((0, 0, .004, .010)) / D
            P = sub(Q, cut[i], cut[i + 1], f, 1 - b); turn = w < D * .9 or (w < D * 1.4 and r.random() < .4); h = h0 * r.uniform(.86, 1.12) * (1.30 if r.random() < .05 else 1)
            s.lot(P, h, 1 if turn else 0, r.choice((1., 1., 1.2)) if end or r.random() < .36 else 0., (P[0], P[1]) if south and not ax else None)
    # ---- 街区 ----
    def block(s, Q, mansion=0, sub_=False):
        r = s.r; W = (dist(Q[0], Q[1]) + dist(Q[3], Q[2])) / 2; H = (dist(Q[0], Q[3]) + dist(Q[1], Q[2])) / 2; h = s.height(*mid(Q)); lead = r.uniform(.056, .072); g = .002 / H
        if W < .03 or H < .03: return
        if not sub_: s.blocks += 1; all(s.edge(*q) > .10 for q in Q) and s.m.prism('lane', inset(Q, -.014), -.3, .0025)
        if mansion:
            w, d, mh = mansion; t = min(1, d / H); f = min(1, w / W); fit = lambda P: s.ok(P) and min(s.edge(*q) for q in P) > .03; left = r.random() < .5; left = left if fit(sub(Q, 0, f, 0, t) if left else sub(Q, 1 - f, 1, 0, t)) else not left
            if (1 - t) * H < .035: t = 1
            if (1 - f) * W < .035: f = 1
            s.palazzo(sub(Q, 0, f, 0, t) if left else sub(Q, 1 - f, 1, 0, t), mh); u = .006 / W
            if f < 1: s.block(sub(Q, f + u, 1, 0, t) if left else sub(Q, 0, 1 - f - u, 0, t), 0, True)
            if t < 1: s.block(sub(Q, 0, 1, t + .012 / H, 1), 0, True)
            return
        if H < .072: return s.row(Q, 0, lead, True, h)
        if W < .072: return s.row(rot(Q), 1, lead, False, h)
        if H < .125: k = r.uniform(.44, .56); s.row(sub(Q, 0, 1, 0, k - g), 0, lead, True, h); return s.row(sub(Q, 0, 1, k + g, 1), 0, lead * 1.05, False, h * 1.05)
        if W < .125: k = r.uniform(.44, .56); s.row(rot(sub(Q, 0, k - .003 / W, 0, 1)), 1, lead, False, h); return s.row(rot(sub(Q, k + .003 / W, 1, 0, 1)), 1, lead, False, h * 1.03)
        a, b = r.uniform(.044, .054) / H, r.uniform(.044, .056) / H; u, v = r.uniform(.040, .050) / W, r.uniform(.040, .050) / W                             # 围一圈，中间院子
        s.row(sub(Q, 0, 1, 0, a), 0, lead, True, h); s.row(sub(Q, 0, 1, 1 - b, 1), 0, lead, True, h * 1.05)
        s.row(rot(sub(Q, 0, u, a + g, 1 - b - g)), 1, lead * .9, False, h); s.row(rot(sub(Q, 1 - v, 1, a + g, 1 - b - g)), 1, lead * .9, False, h)
        C = sub(Q, u, 1 - v, a, 1 - b); cw, ch = W * (1 - u - v), H * (1 - a - b); quiet = s.edge(*mid(C)) > .08 and s.ok(C)
        if quiet: s.m.prism('lane', inset(C, -.01), -.3, .003)
        if ch > .118:                                                                                                                                          # 院子深的，中间再横一排，隔成两个小院
            k = r.uniform(.36, .46); t = .042 / ch; x0, x1 = r.choice(((0, .78), (.22, 1), (0, 1))); s.row(sub(C, x0, x1, k, k + t), 0, lead * .9, True, h * .88)
            if ch > .19: s.row(sub(C, .1, .9, k + t + .030 / ch, k + t + .072 / ch), 0, lead * .9, True, h * .85)
        elif cw > .125: k = r.uniform(.32, .56); s.row(rot(sub(C, k, k + .042 / cw, 0, 1)), 1, .056, False, h * .88)
        elif quiet and cw > .04:
            if r.random() < .6: P = sub(C, *r.choice(((0, .5), (.5, 1))), .5, 1); s.m.prism('plaster2', P, -.02, h * .55); shed(s.m, s.tile(), P, h * .55, h * .55 + .009)
            else: x, y = bil(C, r.uniform(.3, .7), r.uniform(.4, .7)); blob(s.m, r, x, y, .008, r.uniform(.013, .018))
    # ---- 大宅 ----
    def palazzo(s, Q, h):
        """整块长方体，出檐宽，墙上两三排小窗，檐下一条亮线脚"""
        m, r = s.m, s.r
        if not s.ok(Q) or min(s.edge(*q) for q in Q) < .03: return s.block(Q, 0, True)
        s.n += 1; m.prism('lane', inset(Q, -.024), -.3, .0035); Q = inset(Q, .003); wk = r.choice(('plaster', 'plaster', 'plaster3')); m.prism(wk, Q, -.02, h); m.prism('trim', inset(Q, -.003), h - .008, h - .003); m.prism('plaster2', inset(Q, -.0015), -.02, .018)
        k = r.choice(('tile', 'tile', 'tile2')); ax = 0 if dist(Q[0], Q[1]) >= dist(Q[1], Q[2]) * .95 else 1; p, q, E = roof(m, k, Q, h, ax, 1., .011, .24); ridges(m, k, p, q, E, h); a = math.atan2(q[1] - p[1], q[0] - p[0]); z = [h - .024, h - .046] + ([h - .068] if h > .088 else [])
        for i in range(4): u, v = Q[i], Q[(i + 1) % 4]; n = max(2, int(dist(u, v) / .0215)); [onwall(m, 'win', u, v, (j + .5) / n, y, .008, .0125) for j in range(n) for y in z]; i or s.lit.extend([(u, v, n, z)] * 2)
        for f in (r.uniform(.1, .35), r.uniform(.6, .9)): u = mix(p, q, f); m.box(wk, u[0], u[1], p[2] - .008, .008, .010, .017, a)
        t = r.random(); u = mix(p, q, r.uniform(.3, .7))
        if t < .35: B = rect(u[0], u[1], .055, .034, a); m.prism('plaster2', B, p[2] - .014, p[2] + .010); roof(m, k, B, p[2] + .010, 0, 1., .005)                                          # 顶上一间
        elif t < .7: s.patch(E, p, q, r); s.patch(E, p, q, r)
rot = lambda Q: Q[1:] + Q[:1]

# ---------- 地标 ----------
def twin(s, x, y, a):
    """双拱塔旧楼：两三层方楼身、缓四坡顶，底层三个大拱；左右两头各一个四面开拱的小方塔，小圆顶"""
    m = s.m; ca, sa = math.cos(a), math.sin(a); T = lambda X, Y: (x + ca * X - sa * Y, y + sa * X + ca * Y); W, D, h, b = .165, .10, .100, .020; R = lambda X, Y, w, d: rect(*T(X, Y), w, d, a)
    m.prism('plaster2', R(0, -.012, W + .035, D + .045), -.3, b); m.prism('trim', R(0, -.012 - D / 2 - .020, W + .035, .004), b, b + .006)                         # 一层高的台座和栏杆
    m.prism('plaster', R(0, 0, W, D), b, h); m.prism('trim', R(0, 0, W + .006, D + .006), h - .010, h - .004); m.prism('trim', R(0, 0, W + .004, D + .004), .064, .067); f = R(0, 0, W, D); p, q = f[0], f[1]
    for i in range(4): u = (i / 3 - .5) * (W - .012); m.prism('trim', R(u, -D / 2 - .002, .009, .006), b, h - .008)
    for i in range(3):
        c = (i + .5) / 3 * .92 + .04; w = .034; z = b; n = 7; V = [(-w / 2, z), (w / 2, z), (w / 2, z + .022)] + [(w / 2 * math.cos(t), z + .022 + w / 2 * math.sin(t)) for t in [math.pi * j / n for j in range(1, n)]] + [(-w / 2, z + .022)]
        m.add('arch', [(*T((c - .5) * W + X, -D / 2 - .0012), Z) for X, Z in V], [tuple(range(len(V)))]); onwall(m, 'win', p, q, c, .072, .013, .016)
    for e in ((f[1], f[2]), (f[3], f[0])): windows(m, *e, .024, h - .010, 3, .024)
    ridges(m, 'tile', *roof(m, 'tile', f, h, 0, 1., .013, .24), h)
    for sx in (-1, 1):
        X, Y, t = sx * (W / 2 - .013), -D / 2 + .020, .033; m.prism('plaster', R(X, Y, t, t), h - .02, h + .040); m.prism('trim', R(X, Y, t + .005, t + .005), h + .038, h + .043); z = h + .043
        for i in (-1, 1):
            for j in (-1, 1): m.prism('trim', R(X + i * (t / 2 - .0038), Y + j * (t / 2 - .0038), .0076, .0076), z, z + .042)
        for i, j, w, d in ((0, -1, t, .0076), (0, 1, t, .0076), (-1, 0, .0076, t), (1, 0, .0076, t)): m.prism('trim', R(X + i * (t / 2 - .0038), Y + j * (t / 2 - .0038), w, d), z + .033, z + .042)
        z += .042; m.prism('trim', R(X, Y, t + .007, t + .007), z, z + .005); z += .005; n = 8; C = T(X, Y); q = t * .48; ring = [(1, 0), (.88, .5), (.52, .88)]; V = [(C[0] + q * f_ * math.cos(a + i * 2 * math.pi / n), C[1] + q * f_ * math.sin(a + i * 2 * math.pi / n), z + q * g * .9) for f_, g in ring for i in range(n)] + [(*C, z + q)]
        m.add('plaster', V, [(c * n + i, c * n + (i + 1) % n, c * n + n + (i + 1) % n, c * n + n + i) for c in (0, 1) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)])
def theatre(s, x, y, a):
    """大剧院：长方的大屋顶，后半截（东头）高一级是舞台塔楼。官方没有外景，不加装饰，只有壁柱和窗"""
    m = s.m; ca, sa = math.cos(a), math.sin(a); T = lambda X, Y: (x + ca * X - sa * Y, y + sa * X + ca * Y); R = lambda X, Y, w, d: rect(*T(X, Y), w, d, a); m.prism('lane', R(0, 0, .42, .24), -.3, .0045)
    A = R(-.060, 0, .190, .170); h = .095; m.prism('plaster', A, -.02, h); m.prism('trim', inset(A, -.004), h - .010, h - .003); ridges(m, 'tile', *roof(m, 'tile', A, h, 0, .9, .013, .24), h)
    F = R(-.170, 0, .034, .125); m.prism('plaster', F, -.02, .066); roof(m, 'tile2', F, .066, 1, 1., .008, .24)                                                    # 前厅
    B = R(.100, 0, .135, .176); H = .160; m.prism('plaster', B, -.02, H); m.prism('trim', inset(B, -.004), H - .012, H - .003); m.prism('plaster2', inset(B, -.002), .088, .094); ridges(m, 'tile', *roof(m, 'tile', B, H, 0, .5, .012, .23), H)
    G = R(.182, -.01, .034, .13); m.prism('plaster2', G, -.02, .060); roof(m, 'tile2', G, .060, 1, 1., .006, .24)                                                 # 后台
    for Q, z, sp in ((A, h, .032), (B, H, .034)):
        for i in range(4):
            p, q = Q[i], Q[(i + 1) % 4]; n = max(2, round(dist(p, q) / sp)); g = math.atan2(q[1] - p[1], q[0] - p[0])
            for j in range(n + 1): u = mix(p, q, j / n); m.box('trim', u[0], u[1], -.02, .0075, .0075, z + .012, g)
            if i == 0: [onwall(m, 'glow' if (z < .1 and j in (1, 2, 4)) else 'win', p, q, (j + .5) / n, .034, .009, .022) for j in range(n)]; z > .1 and [onwall(m, 'win', p, q, (j + .5) / n, .108, .010, .026) for j in range(n)]
def tower(s, x, y, w, d, h, a=0, step=0, k='grey', strip=.46, dense=.014, roofbox=1):
    """灰高楼：方柱、平顶、竖条墙面，顶边亮一档"""
    m, r = s.m, s.r; m.box('lane', x, y, -.3, w + .05, d + .05, .3045, a); parts = [(w, d, h)] if not step else [(w, d, h * (1 - step)), (w * .72, d * .76, h)]; z = -.02
    for i, (W, D, H) in enumerate(parts):
        m.box(k, x, y, z, W, D, H - z, a); f = rect(x, y, W, D, a)
        for j in range(4):
            p, q = f[j], f[(j + 1) % 4]; L = dist(p, q); n = max(3, round(L / dense)); g = math.atan2(q[1] - p[1], q[0] - p[0]); z1 = max(z, .035)
            for c in range(n): onwall(m, 'rib', p, q, (c + .5) / n, z1, L / n * strip, H - .012 - z1, .0008)
            for c in range(n + 1): u = mix(p, q, c / n); m.box('greytop' if c in (0, n) and k == 'grey' else k, u[0], u[1], z, .0045, .0045, H - z, g)
        for c in range(4): p, q = f[c], f[(c + 1) % 4]; m.beam('greytop', (*p, H - .002), (*q, H - .002), .005, .006)
        m.box(k, x, y, H, W * .97, D * .97, .0025, a); z = H
    if roofbox: m.box(k, x + w * .1, y + d * .1, h, w * .36, d * .36, .014 * roofbox, a); m.box('greytop', x + w * .1, y + d * .1, h + .014 * roofbox, w * .38, d * .38, .003, a)
    s.keep_out.append(rect(x, y, w + .012, d + .012, a)); return rect(x, y, w, d, a), h
def tent(m, k, x, y, z, w, h, a=0):
    """小篷、伞：四角锥顶加一根柱"""
    R = rect(x, y, w, w, a); m.add(k, [(*p, z + h) for p in R] + [(x, y, z + h + w * .32)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]); m.box('arch', x, y, z, .004, .004, h, a)
def strip(m, k, f, y0, y1, hw, z, n=40):
    """顺着街中线铺一条路面，hw(y) 是半宽"""
    V = []
    for i in range(n + 1): y = y0 + (y1 - y0) * i / n; dx = (f(y + .01) - f(y - .01)) / .02; l = math.hypot(dx, 1); w = hw(y); V += [(f(y) - w / l, y + w * dx / l, z), (f(y) + w / l, y - w * dx / l, z)]
    m.add(k, V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)])

# ---------- 总装 ----------
MAIN = curve([(-1.1, .15), (-.64, .055), (-.36, .02), (-.05, .045), (.25, .17), (.60, .41), (1.1, .70)])
DW = curve([(-1.1, -.385), (-.62, -.425), (-.2, -.440), (.25, -.475), (1.1, -.530)]); DE = curve([(-1.1, .60), (-.45, .53), (0, .60), (.45, .75), (1.1, 1.02)])
COL = [curve([(-1.1, -1.08), (0, -1.10), (1.1, -1.08)]), DW, MAIN, DE, curve([(-1.1, 1.12), (0, 1.12), (1.1, 1.16)])]
def build(m):
    s = City(m); r = s.r
    # 灰高楼：全在西北角，最高的一根最靠西，影子才不盖住全城
    G = [tower(s, -.745, .375, .095, .080, .55, .06), tower(s, -.640, .455, .064, .064, .44, .06, 0, 'grey2', .5, .012), tower(s, -.795, .492, .066, .066, .33, .06, 0, 'grey2'), tower(s, -.705, .575, .082, .060, .40, .06, .14), tower(s, -.560, .585, .100, .052, .27, .06, 0, 'grey', .62, .017), tower(s, -.575, .335, .050, .062, .25, .06, 0, 'grey', .4, .012)]
    N = [tower(s, .05, .765, .120, .042, .170, -.05, 0, 'grey', .6, .016), tower(s, .225, .725, .075, .042, .125, -.05, 0, 'grey2'), tower(s, .635, .545, .100, .042, .155, -.32, 0, 'grey', .5, .014)]
    # 城心：旧楼、广场、剧院、公园
    PX, PY, PA = -.092, -.205, .05; twin(s, PX, PY, PA); PZ = [(-.185, -.430), (.045, -.440), (.050, -.262), (-.19, -.268)]; m.prism('wet', PZ, -.3, .007); m.prism('lane', rect(PX, PY + .02, .24, .19, PA), -.3, .0048); s.keep_out += [rect(PX, PY - .01, .205, .150, PA), inset(PZ, .004)]
    theatre(s, .345, .115, -.16); s.keep_out.append(rect(.345, .112, .405, .200, -.16))
    GX, GY = .645, -.245; GQ = rect(GX, GY, .19, .155, .08); s.keep_out.append(GQ); m.prism('lane', GQ, -.3, .004)
    # 街
    TOP = max(y / 100 for y in range(100) if s.edge(MAIN(y / 100), y / 100) > .06); BOT = min(-y / 100 for y in range(100) if s.edge(MAIN(-y / 100), -y / 100) > .03); hw = lambda y: .0215 + .0035 * math.sin(y * 9 + 1) + .002 * math.sin(y * 23) + .006 * max(0, min(1, (y - .15) / .15))
    strip(m, 'wet', MAIN, BOT, TOP, lambda y: hw(y) + .010, .0058, 60)
    # 街区
    want = [(-.62, -.42), (-.66, -.12), (-.30, .10), (-.22, .46), (.28, -.22), (.36, -.44), (.62, .36), (.80, .02), (-.36, -.42)]; B = []
    for c in range(4):
        q = (-1.10, -1.10); L, R = COL[c], COL[c + 1]
        while min(q) < 1.0:
            st = r.uniform(.24, .32); y = sum(q) / 2 + st; g = (L(y + .1) - L(y - .1) + R(y + .1) - R(y - .1)) / .4; t = -.85 * g + r.uniform(.03, .11) * (1 if (len(B) + c) % 2 else -1); w = R(y) - L(y)           # 横街大致垂直于这一列的走向，再各偏几度
            n = tuple(min(b + .42, max(b + .16, a)) for a, b in zip((y - t * w / 2, y + t * w / 2), q)); D = [(L(q[0]), q[0]), (R(q[1]), q[1]), (R(n[1]), n[1]), (L(n[0]), n[0])]
            ha = hw(sum(q) / 2 + .15); e = [.0110, {1: ha, 0: .015, 2: .012, 3: .0}[c], .0110, {2: ha, 1: .015, 3: .012, 0: 0.}[c]]
            if r.random() < .75 or w > .56:                                                     # 竖着切两块（宽的切三块）
                p = 3 if w > .60 else 2; f = [0] + [(i + r.uniform(-.12, .12)) / p for i in range(1, p)] + [1]; g = [0] + [min(.95, max(.05, u + r.uniform(-.08, .08))) for u in f[1:-1]] + [1]
                for i in range(p): B.append(inset([mix(D[0], D[1], f[i]), mix(D[0], D[1], f[i + 1]), mix(D[3], D[2], g[i + 1]), mix(D[3], D[2], g[i])], [e[0], e[1] if i == p - 1 else .009, e[2], e[3] if i == 0 else .009]))
            else:
                u, v = r.uniform(.42, .58), r.uniform(.42, .58); a, b = mix(D[0], D[3], u), mix(D[1], D[2], v); B += [inset([D[0], D[1], b, a], [e[0], e[1], .009, e[3]]), inset([a, b, D[2], D[3]], [.009, e[1], e[2], e[3]])]
            q = n
    big = {min(range(len(B)), key=lambda i: dist(mid(B[i]), p)): p for p in want}
    for i, Q in enumerate(B):
        if s.edge(*mid(Q)) > -.16: s.block(Q, (r.uniform(.135, .175), r.uniform(.095, .115), r.uniform(.075, .098)) if i in big else 0)
    # 主街上横跨的一栋过街楼，把水光打断一下
    y = -.60; x = MAIN(y); P = rect(x, y, .082, .040, .08); m.prism('plaster', P, .026, .056); roof(m, 'tile', P, .056, 0, 0., .005); [onwall(m, 'win', P[0], P[1], f, .036, .008, .0105) for f in (.2, .4, .6, .8)]
    # 推进副本：镜头最后落在广场中间（x -.13 到 .04、y -.45 到 -.30），这一块不放篷、灯、招牌；取随机数的次数和近景一样
    clear = lambda x, y: -.14 < x < .045 and -.45 < y < -.295
    # 四顶白篷整个拿掉：换图时按屋顶对齐，地上的东西会错开，篷子最显眼
    for y in (-.76, -.50, -.31, .05, .27, .44): x = MAIN(y) + r.choice((-1, 1)) * .010; w = r.uniform(-.3, .3); clear(x, y) or tent(m, 'orange', x, y, .006, .013, .012, w)
    for i in range(16):
        y = BOT + .05 + i * (TOP - BOT - .1) / 16 + r.uniform(-.02, .03); sd = 1 if i % 2 else -1; x = MAIN(y) + sd * (hw(y) - .002); q = r.choice(('blue', 'green', 'orange')), r.uniform(.018, .030); clear(x, y) or m.box(q[0], x, y, q[1], .012, .006, .013)
        if i % 2: y += .045; clear(MAIN(y) - sd * (hw(y) - .003), y) or m.box('glow', MAIN(y) - sd * (hw(y) - .003), y, .020, .0055, .0055, .006)
    for y in (-.66, -.41, -.12, .16, .39): x = DW(y) + r.choice((-1, 1)) * .009; m.box('glow', x, y, .022, .0055, .0055, .006)
    # 小公园
    m.prism('plaster2', poly(12, .021, 0, GX, GY - .012), -.02, .010); m.prism('wet', poly(12, .017, 0, GX, GY - .012), -.02, .0112); m.prism('plaster', poly(8, .005, 0, GX, GY - .012), 0, .024); m.prism('plaster', poly(8, .009, 0, GX, GY - .012), .020, .023)
    for i in range(46):
        x, y = bil(GQ, r.uniform(.04, .96), r.uniform(.04, .96))
        if dist((x, y), (GX, GY - .012)) > .036 and not (abs(x - GX) < .014 and y < GY): blob(m, r, x, y, .004, r.uniform(.013, .021))
    # 城边：零星小屋顺着附近的街巷朝向往外散，树一丛丛夹在中间，没有整齐的边
    far = lambda x, y, d: all(math.hypot(x - u, y - v) > d + w for u, v, w in s.at)
    for i in range(1500):
        t, e = r.uniform(-math.pi, math.pi), r.uniform(-.075, .02); R = s.edge(math.cos(t) * .5, math.sin(t) * .5) + .5 - e; x, y = R * math.cos(t), R * math.sin(t); w, d = r.uniform(.036, .062), r.uniform(.030, .040)
        if math.hypot(x, y) > .945 or abs(x - MAIN(y)) < .045 or not far(x, y, w * .5) or r.random() > (.2 if 1.0 < t < 2.0 else .5) or s.n > 700: continue
        a = .10 * math.sin(3 * x + 2 * y) + (math.pi / 2 if r.random() < .3 else 0); Q = rect(x, y, w, d, a)
        if not s.ok(Q): continue
        h = r.uniform(.024, .034); s.house(Q, h, 0, r.choice((0, 1.)), .005, None, (Q[0], Q[1]) if abs(a) < 1 else (Q[3], Q[0]), False, False)
        if r.random() < .55: sd = r.choice((-1, 1)); X, Y = sd * (w * .5 + .010), r.uniform(-.006, .006); s.house(rect(x + X * math.cos(a) - Y * math.sin(a), y + X * math.sin(a) + Y * math.cos(a), .024, d * .8, a), h * .8, 1, 0, .004, None, None, False, False)
    for i in range(2600):
        x, y = r.uniform(-1, 1), r.uniform(-1, 1); e = s.edge(x, y); w = r.uniform(.013, .023)
        if -.07 < e < .10 and wave(x * 2, y * 2, 4) > .42 and abs(x - MAIN(y)) > .04 and math.hypot(x, y) < .96 and far(x, y, w * .45 - .008) and s.ok(rect(x, y, .02, .02)): blob(m, r, x, y, -.004, w); s.at.append((x, y, w * .7))
    # 窗光：主街、广场、剧院附近密，别处零星
    def near(p): return max(0, min(abs(p[0] - MAIN(p[1])) if -.9 < p[1] < .7 else 1, dist(p, (PX, PY - .1)) - .1, dist(p, (.33, .1)) - .12))
    C = [q for q in s.lit if s.edge(*mix(q[0], q[1], .5)) > .05]; C = sorted(C, key=lambda q: r.random() ** (1 / (.10 + 1.6 * math.exp(-(near(mix(q[0], q[1], .5)) / .10) ** 2))))[-66:]
    for a, b, n, z in C:
        for i in r.sample(range(n), min(n, r.choice((1, 1, 1, 2)))): onwall(m, 'glow', a, b, (i + .5) / n, r.choice(z[:2]) - .0002, .0082, .0112, .0016)
    for Q, h in G + N[:1]:
        for _ in range(2): onwall(m, 'dim', Q[0], Q[1], r.uniform(.15, .85), r.uniform(.3, .9) * h, .008, .010, .0040)
    return s

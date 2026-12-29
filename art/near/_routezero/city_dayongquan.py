"""大涌泉镇：平顶红山脚下的白色温泉镇。照 references/near/rim-billiton/Avg_76_i01_1.png 搭全貌（平顶山、白圆筒房、晒亮的岸、两架红水车、湖），
白圆塔的齿环和土黄扁顶、泥屋、风车、招牌架照 Avg_bg_76_g4_dailytown.png，木栈桥、大水斗、瓶树照 Avg_bg_76_g3_bathhouse.png。
地面和湖面抬高了一点（水面 z=.025，清单写 .012），因为碾平的地形在湖这一片最高到 .0175，低了会从湖里冒出来。"""
from citykit import *
MAT = {'wall': ('#e3e1e2', .8, .11), 'wall2': ('#d3cec8', .8, .08), 'wall3': ('#b5aa99', .85, .04), 'dome': ('#a68159', .75, 0), 'dome2': ('#93704b', .75, 0), 'dome3': ('#b8966e', .75, 0),
       'ring': ('#343e52', .7, 0), 'tooth': ('#5b6980', .65, 0), 'slit': ('#3c4350', .7, 0), 'metal': ('#70767c', .5, 0), 'mud': ('#96704c', .9, 0), 'mud2': ('#80603f', .9, 0), 'mudw': ('#d2cabc', .85, .03),
       'rk1': ('#624349', .95, 0), 'rk2': ('#6e494b', .95, 0), 'rk3': ('#7d534d', .95, 0), 'rkl': ('#98745e', .95, 0), 'rkd': ('#46323b', .95, 0), 'top1': ('#69483f', .95, 0), 'top2': ('#785247', .95, 0), 'top3': ('#5a3d3b', .95, 0), 'tal': ('#7a5042', .95, 0),
       'sand': ('#bfab90', .9, 0), 'sand2': ('#a88e72', .9, 0), 'earth': ('#8d6f59', .95, 0), 'earth2': ('#775643', .95, 0), 'dry': ('#7d6648', .95, 0), 'quay': ('#c4b699', .9, 0), 'stone': ('#8a7a64', .9, 0),
       'lake': ('#2d5575', .15, 0), 'lake2': ('#467795', .15, 0), 'shoal': ('#90b4c2', .2, 0), 'deep': ('#25486a', .15, 0),
       'red': ('#9e402e', .7, .025), 'red2': ('#7e3328', .75, .02), 'orange': ('#a84a29', .6, .03), 'orange2': ('#7f3f27', .65, 0), 'wood': ('#80664f', .9, 0), 'wood2': ('#574439', .9, 0), 'white': ('#dbe3e2', .5, .32), 'dark': ('#4a4744', .8, 0),
       'bush': ('#665930', .95, 0), 'bush2': ('#4d4a2a', .95, 0), 'bush3': ('#3e472a', .95, 0), 'rust': ('#85452f', .95, 0), 'trunk': ('#8c5641', .85, 0), 'crown': ('#5f5434', .95, 0), 'crown2': ('#484128', .95, 0)}
WZ = .025                                                                                               # 水面

# ── 噪声和小工具 ─────────────────────────────────
_h = random.Random(83); _T = [_h.random() for _ in range(4096)]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u *= u * (3 - 2 * u); v *= v * (3 - 2 * v); q = i * 73 + j * 179 + s * 911
    a, b, c, d = _T[q & 4095], _T[(q + 73) & 4095], _T[(q + 179) & 4095], _T[(q + 252) & 4095]; return (a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .55 + vn(x * 2.1, y * 2.1, s + 1) * .3 + vn(x * 4.3, y * 4.3, s + 2) * .15
def sm(x, a, b): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def bump(x, c, w): return math.exp(-((x - c) / w) ** 2)
def lerp(P, t):
    if t <= P[0][0]: return P[0][1]
    for (a, p), (b, q) in zip(P, P[1:]):
        if t <= b: return p + (q - p) * (t - a) / (b - a)
    return P[-1][1]
def spline(P, n, closed=True):
    o = []; k = len(P); G = (lambda i: P[i % k]) if closed else (lambda i: P[min(k - 1, max(0, i))])
    for i in range(k if closed else k - 1):
        a, b, c, d = G(i - 1), G(i), G(i + 1), G(i + 2)
        for q in range(n): t = q / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    return o if closed else o + [P[-1]]
def nz(a, b, c, d):
    u, v = [c[i] - a[i] for i in (0, 1, 2)], [d[i] - b[i] for i in (0, 1, 2)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); return n[2] / (math.sqrt(sum(q * q for q in n)) + 1e-12)
def lathe(m, k, x, y, prof, n, a0=0, cap=True, kf=None, sq=1.0):
    """一圈圈的旋转体；prof 是 [(半径, 高)]，从下往上。kf(圈, 第几格) 可以给每格换材质"""
    R = [[(x + r * math.cos(a0 + 6.28318 * i / n), y + r * sq * math.sin(a0 + 6.28318 * i / n), z) for i in range(n)] for r, z in prof]
    for j in range(len(R) - 1):
        for i in range(n): e = (i + 1) % n; m.add(kf(j, i) if kf else k, [R[j][i], R[j][e], R[j + 1][e], R[j + 1][i]], [(0, 1, 2, 3)])
    if cap: m.add(k, R[-1], [tuple(range(n))])
def tube(m, k, P, r, n=6):
    """沿折线的圆管"""
    R = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = [b[j] - a[j] for j in range(3)]; L = math.sqrt(sum(q * q for q in d)) or 1; d = [q / L for q in d]; h = math.hypot(d[0], d[1]); u = (-d[1] / h, d[0] / h, 0) if h > 1e-4 else (1, 0, 0); v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); rr = r[i] if isinstance(r, (list, tuple)) else r
        R.append([tuple(p[j] + rr * (math.cos(t) * u[j] + math.sin(t) * v[j]) for j in range(3)) for t in [6.28318 * q / n for q in range(n)]])
    for A, B in zip(R, R[1:]): m.add(k, A + B, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    m.add(k, R[-1], [tuple(range(n))]); m.add(k, R[0], [tuple(range(n - 1, -1, -1))])
def bar(m, k, p, q, w, h=None):
    """任意方向的方杆"""
    h = h or w; d = [q[j] - p[j] for j in range(3)]; L = math.sqrt(sum(c * c for c in d)) or 1; d = [c / L for c in d]; f = math.hypot(d[0], d[1]); u = (-d[1] / f, d[0] / f, 0) if f > 1e-4 else (1, 0, 0); v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); C = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    m.add(k, [tuple(e[j] + a * w / 2 * u[j] + b * h / 2 * v[j] for j in range(3)) for e in (p, q) for a, b in C], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])

# ── 湖和地面 ─────────────────────────────────────
LAKE = spline([(-0.797, -.550), (-0.754, -.478), (-0.659, -.415), (-0.550, -.40), (-0.300, -.395), (0.000, -.40), (0.130, -.392), (0.270, -.410), (0.375, -.465), (0.520, -.460), (0.650, -.418), (0.774, -.45), (0.812, -.54), (0.783, -.67), (0.678, -.78), (0.510, -.865), (0.250, -.915), (-0.050, -.92), (-0.300, -.890), (-0.520, -.830), (-0.659, -.765), (-0.754, -.665)], 4)
SPIT = spline([(-1.100, -.560), (-0.726, -.565), (-0.550, -.600), (-0.300, -.622), (-0.060, -.615), (0.090, -.578), (0.215, -.545), (0.305, -.545), (0.240, -.592), (0.110, -.648), (-0.060, -.685), (-0.320, -.695), (-0.580, -.675), (-0.745, -.665), (-1.100, -.76)], 4)
def _sg(P): return [(a[0], a[1], b[0] - a[0], b[1] - a[1], 1 / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + 1e-12)) for a, b in zip(P, P[1:] + P[:1])]
_L, _S = _sg(LAKE), _sg(SPIT)
def _d(x, y, S, P):
    b = 9
    for x1, y1, dx, dy, q in S:
        t = ((x - x1) * dx + (y - y1) * dy) * q; t = 0 if t < 0 else 1 if t > 1 else t; e = (x - x1 - dx * t) ** 2 + (y - y1 - dy * t) ** 2
        if e < b: b = e
    return math.sqrt(b) * (-1 if inside((x, y), P) else 1)
def shore(x, y):
    """离岸线多远，水里是负的"""
    if y > -.33: return .07 + (y + .33) if abs(x) < .9 else .2
    a = _d(x, y, _L, LAKE); a += (.045 * (fb(x * 5.5, y * 5.5, 71) - .5) + .014 * (vn(x * 21, y * 21, 72) - .5)) * sm(y, -.40, -.50) if a < .12 else 0; return max(a, -_d(x, y, _S, SPIT)) if a < .03 and x < .45 else a
QUAY = spline([(-.70, -.352), (-.55, -.372), (-.42, -.372), (-.20, -.366), (.05, -.372), (.16, -.366), (.27, -.366), (.38, -.392), (.52, -.378), (.70, -.352)], 5, False)      # 水边一道矮石岸
def quayy(x): return lerp(QUAY, x) if -.70 < x < .70 else -.352
def rim(a): return .915 + .07 * (fb(math.cos(a) * 3 + 9, math.sin(a) * 3 + 4, 6) - .5) * 2 - .02 * max(0, math.cos(a)) ** 2
def edge(x, y):
    """离模型边缘多远，里面是负的；湖外面总留一圈岸"""
    e = math.hypot(x, y) - rim(math.atan2(y, x)); return min(e, _d(x, y, _L, LAKE) - .034 - .050 * fb(x * 5, y * 5, 12)) if y < -.36 and e > -.25 else e
def g0(x, y, s=None):
    """地面多高：湖里往下，岸上平，石岸以上抬一级，往山脚慢慢升，边缘收下去埋进地形"""
    s = shore(x, y) if s is None else s; z = WZ + (max(-.05, s * .5) if s < 0 else min(.009, s * .30)); q = y - quayy(x); z += .024 * sm(q, 0, .008) * sm(abs(x), .78, .66) + .012 * sm(q, .02, .10) + .045 * sm(y, -.16, .12) + .010 * (fb(x * 7, y * 7, 9) - .5) * sm(s, .01, .05)
    e = edge(x, y); return z - max(0, e + .025) * .8 - max(0, e - .015) * 1.3
def clip(P, lv, c=3):
    """按第 c 个数把一块面切成两半：大于 lv 的、小于 lv 的"""
    A, B = [], []
    for p, q in zip(P, P[1:] + P[:1]):
        (A if p[c] >= lv else B).append(p)
        if (p[c] >= lv) != (q[c] >= lv): t = (lv - p[c]) / (q[c] - p[c]); w = tuple(a + (b - a) * t for a, b in zip(p, q)); A.append(w); B.append(w)
    return A, B
def layers(m, P, L, c=3):
    """L 是 [(材质, 到哪个数为止), …]，从小到大一层层切开"""
    for k, lv in L:
        if len(P) < 3: return
        P, q = clip(P, lv, c); len(q) > 2 and m.add(k, [p[:3] for p in q], [tuple(range(len(q)))])
def path(x, y): return max(bump(x, .015 + .03 * math.sin(y * 14), .022), bump(x, -.47 - .10 * (y + .3), .018), bump(x, .455, .016)) * sm(y, -.36, -.30) * (1 - sm(y, -.02, .06))
def ground(m):
    h = .0125; N = 184; Y = [-1.10 + i * h for i in range(116)]; X = [-1.15 + i * h for i in range(N + 1)]; Q = []
    for y in Y:
        w = []
        for x in X:
            if x * x + y * y > 1.40: w.append(None); continue
            s = shore(x, y); e = edge(x, y); n1, n2 = fb(x * 6, y * 9, 21), fb(x * 13, y * 20, 24)          # 地面颜色的深浅：岸边、街、路最白，越往外越红
            f = n2 + .46 * sm(e, -.10, -.005) + .10 * sm(y, -.2, .1) - .8 * (1 - sm(s, .004, .030)) - .26 * bump(y, -.305, .045) * (1 - sm(e, -.15, 0)) - .6 * path(x, y) + (.10 if y < -.56 and s < .06 else 0); w.append((x, y, g0(x, y, s), f, s, s + .050 * (fb(x * 3.2, y * 7, 31) - .5) - .014 * sm(y, -.62, -.84), n1, e))
        Q.append(w)
    for j in range(len(Y) - 1):
        for i in range(N):
            P = [Q[j][i], Q[j][i + 1], Q[j + 1][i + 1], Q[j + 1][i]]
            if None in P: continue
            s = sum(p[4] for p in P) / 4; x, y = P[0][:2]
            if min(p[7] for p in P) > .20: continue
            if s > -.03: d = -.29 < y < -.10 and P[0][6] > .42 and s > .05 and path(x, y) < .4; layers(m, P, (('sand2', .40), ('dry', 9)) if d else (('sand', .47), ('sand2', .66), ('earth', .90), ('earth2', 9)))
            if s < .03: _, P = clip(P, .012, 4); layers(m, [(p[0], p[1], WZ, p[5]) for p in P], (('deep', -.080), ('lake', -.030), ('lake2', -.012), ('shoal', 9)))
    for a, b in zip(QUAY, QUAY[1:]):                                                                    # 石岸：白灰的压顶，石头墙身
        for k, z0, z1, o, t in (('stone', -.05, WZ + .026, 0, .02), ('quay', WZ + .026, WZ + .036, -.004, .026)): m.prism(k, [(a[0], a[1] + o), (b[0], b[1] + o), (b[0], b[1] + o + t), (a[0], a[1] + o + t)], z0, z1)
    r = random.Random(5)
    for _ in range(90):                                                                                  # 水面上一道道横的明暗，像风吹过
        x, y = r.uniform(-.78, .82), r.uniform(-.90, -.45); w = r.uniform(.05, .15); h_ = r.uniform(.006, .010)
        if all(-.5 < _d(x + d, y, _L, LAKE) < -.05 and shore(x + d, y) < -.045 for d in (-w, -w / 2, 0, w / 2, w)): m.add(r.choice(('lake2', 'lake2', 'lake')), [(x - w, y, WZ + .001), (x - w * .2, y - h_, WZ + .001), (x + w, y + .002, WZ + .001), (x + w * .1, y + h_, WZ + .001)], [(0, 1, 2, 3)])

# ── 平顶山 ───────────────────────────────────────
CREST = [(-.965, -.10), (-.935, -.02), (-.88, .05), (-.78, .12), (-.70, .23), (-.61, .42), (-.545, .565), (-.495, .620), (-.43, .598), (-.33, .545), (-.22, .530), (-.13, .528), (-.085, .505), (-.062, .455), (-.035, .458), (-.01, .515), (.08, .522), (.24, .515), (.285, .495), (.305, .425), (.40, .400), (.435, .390), (.452, .315), (.56, .298), (.60, .285), (.618, .205), (.72, .185), (.755, .170), (.775, .095), (.86, .070), (.915, .0), (.965, -.12)]          # 从南边看过去的山脊线，从官方图上量的
RUN = [(-.2, -.10), (.05, 0), (.10, .055), (.15, .095), (.255, .125), (.275, .195), (.385, .232), (.405, .300), (.53, .338), (.65, .37)]          # 墙面一级级往后退：多高退多少
def foot(x): return .135 + .20 * abs(x / .96) ** 3.2 - .055 * bump(x, -.50, .15) + .02 * bump(x, .08, .22) - .035 * bump(x, .60, .13) + .05 * (fb(x * 5, 0, 40) - .5)
def back(x): return .86 - .26 * abs(x / .96) ** 2.6 + .05 * (fb(x * 4, 3, 41) - .5)
def gul(x, z): n = fb(x * 9 + .35 * z, z * .9, 42); return 1 - abs(2 * n - 1)
def face(x, z):
    """山的南面：在 x、z 处凹进去多少"""
    w = z + .05 * (fb(x * 3.2, 1, 43) - .5) + .012 * (vn(x * 30, 2, 46) - .5); b = sm(fb(x * 4.2, z * 3, 44), .42, .66); g = gul(x, z); u = sm(z, .05, .16)
    return foot(x) + lerp(RUN, w) * (1 - b * .75) + b * .75 * max(-.1, (z - .05) * .70) + u * (.085 * g ** 7 + .030 * (.5 - fb(x * 27, z * 2.2, 45)) + .022 * (.5 - vn(x * 22, z * 17, 47))) - (1 - u) * .02 * vn(x * 24, z * 20, 48), g
def mountain(m, r):
    NX, NZ, NT = 360, 62, 46; X = [-.965 + 1.935 * i / NX for i in range(NX + 1)]; Q = []
    for x in X:
        s = lerp(CREST, x) + .014 * (fb(x * 16, 5, 49) - .5) + .010 * (vn(x * 45, 6, 50) - .5); c = []; yt = 0
        for j in range(NZ + 1): z = -.10 + (s + .10) * j / NZ; yt, g = face(x, z); yb = back(x); c.append((x, min(yt, yb), z, g))
        yt = c[-1][1]; yb = max(back(x), yt + .01)
        for j in range(1, NT + 1):                                                                        # 顶面：往北慢慢低下去，右边的台阶弯弯扭扭地往里走
            t = j / NT; y = yt + (yb - yt) * t; k = min(1, t * 5); xx = x - .38 * (y - yt) * sm(x, .18, .32) + k * (.10 * (fb(y * 5, 1, 51) - .5) + .03 * (vn(y * 17, 1, 52) - .5)); z = lerp(CREST, xx) * (1 - .10 * t) + k * (.030 * (fb(x * 8, y * 8, 53) - .5) - .034 * max(0, gul(x * .55 + y * .5 + 3, y) - .65) * 2.9 * sm(abs(x), 1, .8)) + (1 - k) * (s - lerp(CREST, x)); z -= .5 * sm(t, .9, 1) * .06; z = min(z, 2.4 * (.945 - x) - .05 + .05 * (fb(y * 9, x * 9, 59) - .5)); c.append((x, y, z, 0))
        c.append((x, yb + .10, -.3, 0)); Q.append(c)
    n = NZ + NT + 1
    for i in range(NX):
        for j in range(n):
            a, b, c, d = Q[i][j], Q[i + 1][j], Q[i + 1][j + 1], Q[i][j + 1]
            if max(a[2], b[2], c[2], d[2]) < -.06 and j < NZ: continue
            u = nz(a, b, c, d); x, y, z = a[:3]; e = fb(x * 13, y * 13 + z * 9, 55)
            if j >= NZ:
                st = u < .72; k = ('rk3' if e > .5 else 'rk2') if st else 'top3' if e < .36 else 'top2' if e > .60 else 'top1'
            else:
                q = z * 11.5 + 1.1 * fb(x * 2.6, 2, 56) + .25 * vn(x * 28, z * 6, 57); f = q - math.floor(q); w = int(math.floor(q)) % 3
                k = 'tal' if z < .13 + .05 * (e - .5) and u > .35 else 'rkd' if a[3] > .90 or (f < .13 and e > .40) else 'rkl' if w == 1 and f > .58 and e > .36 else ('rk3', 'rk1', 'rk2')[w] if e < .58 else ('rk2', 'rk3', 'rk1')[w]
                if u > .62 and z > .13: k = 'top2' if e > .5 else 'rkl'
            m.add(k, [a[:3], b[:3], c[:3], d[:3]], [(0, 1, 2, 3)])
    for _ in range(420):                                                                                 # 顶上和台阶上的矮灌木、石头
        x = r.uniform(-.8, .85); i = min(NX, max(0, int((x + .965) / 1.935 * NX))); j = r.choice((r.randint(NZ + 1, NZ + NT - 1), r.randint(8, 18), r.randint(8, 54))); p, q = Q[i][j], Q[i][j + 1]
        if (q[1] - p[1]) < .7 * abs(q[2] - p[2]) or fb(p[0] * 9, p[1] * 9 + p[2] * 5, 58) < .47: continue
        clump(m, r, p[0], p[1], p[2], r.uniform(.007, .013), r.choice(('bush2', 'bush3', 'bush', 'top3')))
    for _ in range(170): x = r.uniform(-.86, .9); z = r.uniform(.045, .10); y = face(x, z)[0] - r.uniform(0, .03); boulder(m, r, x, y, z - .01, r.uniform(.007, .018))
def boulder(m, r, x, y, z, s): a = r.uniform(0, 1); J = lambda: r.uniform(.75, 1.2); A = [(x + s * J() * math.cos(a + i * 1.2566), y + s * J() * math.sin(a + i * 1.2566), z) for i in range(5)]; B = [(x + (p[0] - x) * .62, y + (p[1] - y) * .62, z + s * J()) for p in A]; m.add(r.choice(('tal', 'rk3', 'rk2')), A + B, [(5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)])
def clump(m, r, x, y, z, s, k):
    a = r.uniform(0, 1); J = lambda: r.uniform(.82, 1.18); A = [(x + s * J() * math.cos(a + i * 1.0472), y + s * J() * math.sin(a + i * 1.0472), z - s * .3) for i in range(6)]; B = [(x + s * .7 * J() * math.cos(a + .5 + i * 1.0472), y + s * .7 * J() * math.sin(a + .5 + i * 1.0472), z + s * .62) for i in range(6)]
    m.add(k, A + B + [(x, y, z + s * .95)], [(i, (i + 1) % 6, 6 + i) for i in range(6)] + [((i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12) for i in range(6)])

# ── 房子 ─────────────────────────────────────────
def on(x, y, r, a, z, o=0): return (x + (r + o) * math.cos(a), y + (r + o) * math.sin(a), z)
def plate(m, k, x, y, r, a, z, w, h, o=.003):
    """贴在圆墙上的一小块：窗、门、补丁"""
    t = w / r / 2; m.add(k, [on(x, y, r, a - t, z, o), on(x, y, r, a + t, z, o), on(x, y, r, a + t, z + h, o), on(x, y, r, a - t, z + h, o)], [(0, 1, 2, 3)])
def silo(m, r, x, y, R, h, kind='crown', n=0):
    """白圆筒房：墙往上微收，顶下一圈深蓝灰齿环，盖土黄色扁圆顶。h 是连顶的总高"""
    z0 = g0(x, y) - .02; n = n or max(16, int(R * 260)); dh = {'crown': .36, 'band': .40, 'bullet': .74, 'cone': 1.5, 'needle': 3.6}[kind] * R; rh = {'crown': .040, 'band': .022, 'bullet': .026, 'cone': .030, 'needle': .016}[kind] * (.7 + 3 * R if R < .1 else 1); zt = h - dh; zr = zt - rh; k = .86 if kind != 'needle' else .80; Rt = R * k
    W = lambda z: R * (1.05 - .05 * min(1, (z - z0) / .03) - (1 - k) * (z - z0) / (zt - z0)); H = zr - z0; pan = r.randint(0, 99)
    lathe(m, 'wall', x, y, [(W(z0) * 1.02, z0 - .1), (W(z0) * 1.02, z0 + .02), (W(z0 + .03), z0 + .032), (W(z0 + H * .5), z0 + H * .5), (W(zr), zr)], n, cap=False, kf=lambda j, i: 'wall3' if j == 0 else 'wall2' if (i * 7 + j * 3 + pan) % 11 == 0 else 'wall')
    if H > .12: q = z0 + H * r.uniform(.46, .60); lathe(m, 'wall2', x, y, [(W(q), q - .002), (W(q) + .006, q), (W(q) + .006, q + .008), (W(q), q + .010)], n, cap=False)
    # 齿环
    if kind == 'crown':
        lathe(m, 'ring', x, y, [(Rt * .98, zr - .004), (Rt * .98, zt)], n, cap=False); lathe(m, 'tooth', x, y, [(Rt * 1.0, zr - .008), (Rt * 1.06, zr - .006), (Rt * 1.06, zr + .003), (Rt * .98, zr + .003)], n, cap=False); T = max(10, int(6.283 * Rt / .030))
        for i in range(T): a = 6.28318 * (i + .5) / T; c, s = math.cos(a), math.sin(a); m.box('tooth', x + Rt * 1.03 * c, y + Rt * 1.03 * s, zr, .020 if Rt < .06 else .024, .0135, rh + .001, a, 1.0)
    else: lathe(m, 'ring', x, y, [(Rt, zr - .004), (Rt * 1.05, zr), (Rt * 1.05, zt), (Rt, zt)], n, cap=False)
    # 顶
    e = 1.11 if kind == 'crown' else 1.08; P = [(Rt * e, zt - .003), (Rt * e, zt + .007), (Rt * e * .95, zt + .009)]
    if kind in ('crown', 'band', 'bullet'): p = 2 if kind != 'bullet' else 2.4; P += [(Rt * e * .93 * math.cos(t), zt + .009 + (dh - .009) * math.sin(t) ** (1 if p == 2 else .9)) for t in (.10, .32, .58, .85, 1.12, 1.36)]
    elif kind == 'cone': P += [(Rt * .62, zt + dh * .34), (Rt * .30, zt + dh * .62), (Rt * .05, h)]
    else: P += [(Rt * .92, zt + .012), (Rt * .40, zt + dh * .5), (Rt * .04, h)]
    white = kind in ('needle',); lathe(m, 'wall' if white else 'dome', x, y, P, n, kf=lambda j, i: 'wall' if j < 2 else ('wall' if white else 'dome2' if (i // 2 * 5 + pan) % 7 == 0 and j < 6 else 'dome3' if (i // 3 + pan) % 5 == 0 and j > 3 else 'dome'))
    if kind in ('crown', 'band') and R > .066: a = r.uniform(3.6, 5.8); q = .45 * Rt; m.prism('wall2', poly(8, .011, 0, x + q * math.cos(a), y + q * math.sin(a)), h - dh * .5, h + .010); m.prism('dome2', poly(8, .014, 0, x + q * math.cos(a), y + q * math.sin(a)), h + .010, h + .018, .5)
    if kind == 'bullet': m.prism('dome2', poly(8, .012, 0, x, y), h - .008, h + .012, .6)
    # 窗：一行竖长的缝，错开；门在南面
    for zf, w, hh, st in ((.74, .013, .030, .62), (.30, .013, .022, .80)):
        if H * zf < .05 or R < .035: continue
        c = max(1, int(R * 2.6 / .05)); o = r.uniform(-.2, .2)
        for i in range(-c, c + 1):
            a = -1.571 + o + i * st * (.09 / max(R, .06)) * .75
            if abs(a + 1.571) < 1.35 and r.random() < .82: z = z0 + H * zf; plate(m, 'slit', x, y, W(z), a, z, w, hh)
    if R > .05: a = -1.571 + r.uniform(-.5, .5); plate(m, 'slit', x, y, W(z0 + .03) + .004, a, z0 + .02, .020, .034)
    if R > .06:                                                                                          # 一根外挂的立管，一只小圆天线
        a = -1.571 + r.choice((-1, 1)) * r.uniform(.7, 1.1); q = z0 + H * .82; tube(m, 'metal', [on(x, y, W(z0), a, z0, .012), on(x, y, W(q), a, q, .010), on(x, y, W(q), a, q + .012, -.004)], .0065, 5); a = -1.571 + r.uniform(-.8, .8); z = z0 + H * .64; p = on(x, y, W(z), a, z, .010); c, s = math.cos(a), math.sin(a); m.add('wall3', [p] + [(p[0] + c * .006 - s * .015 * math.cos(t), p[1] + s * .006 + c * .015 * math.cos(t), p[2] + .015 * math.sin(t)) for t in [i * .7854 for i in range(8)]], [(0, i, i % 8 + 1) for i in range(1, 9)])
    return z0
def house(m, r, x, y, w, d, h, a=0, z=None, roof=None, win=True):
    """白墙小房：土黄屋面略挑出来，南墙一两排小窗"""
    z = g0(x, y) - .01 if z is None else z; m.box(r.choice(('wall', 'wall', 'wall2')), x, y, z - .03, w, d, h + .03, a); roof = roof or r.choice(('wall', 'wall', 'wall', 'wall2', 'dome', 'dome2', 'dome3')); T = z + h; ca, sa = math.cos(a), math.sin(a); L = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    if r.random() < .55: m.box(roof, x, y, T, w * 1.10, d * 1.14, .009, a); r.random() < .5 and m.box('wall2', *L(w * r.uniform(-.25, .25), d * .1), T + .009, .016, .016, .013, a)
    else: W, D, e = w * .56, d * .58, h * .10 + .014; V = [(*L(-W, -D), T), (*L(W, -D), T), (*L(W, D), T), (*L(-W, D), T), (*L(-W, 0), T + e), (*L(W, 0), T + e)]; m.add(roof, V, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)])
    if win:
        c = max(1, int(w / .026)); rows = max(1, int(h / .034))
        for j in range(rows):
            for i in range(c):
                if r.random() < .75: p = L((i - (c - 1) / 2) * w / c, -d / 2 - .002); m.box('slit', p[0], p[1], z + .012 + j * .032, .0125, .003, .0145, a)
def hall(m, r, x, y, w, d, h):
    """大厅：白墙平顶，女儿墙里一块土黄屋面，墙上只开几扇小窗"""
    z = g0(x, y) - .02; m.box('wall', x, y, z - .03, w, d, h + .03); m.box('dome', x, y, z + h, w - .018, d - .018, .003); T = z + h
    for a, b, p, q in ((0, -d / 2 + .004, w, .009), (0, d / 2 - .004, w, .009), (-w / 2 + .004, 0, .009, d), (w / 2 - .004, 0, .009, d)): m.box('wall', x + a, y + b, T, p, q, .011)
    m.box('wall2', x - w * .22, y + d * .12, T, .030, .024, .024); m.box('dome3', x - w * .22, y + d * .12, T + .024, .034, .028, .005); m.box('wall2', x, y - d / 2 - .002, z + h * .56, w * 1.0, .005, .008)
    for i in range(4): m.box('slit', x + (i - 1.5) * w / 4.2, y - d / 2 - .002, z + h * .70, .012, .003, .024)
    for i in (0, 2, 3): m.box('slit', x + (i - 1.5) * w / 4.2, y - d / 2 - .002, z + h * .26, .013, .003, .018)
def stack(m, r, x, y, a=0):
    """贴着山脚叠上去的两三户：后面的高一层"""
    w = r.uniform(.052, .082); d = r.uniform(.036, .046); h = r.uniform(.034, .050); z = g0(x, y) - .01; house(m, r, x, y, w, d, h, a, z); q = r.random()
    if q < .75: h2 = h + r.uniform(.026, .040); o = r.uniform(-.018, .018); house(m, r, x + o - math.sin(a) * d * .85, y + math.cos(a) * d * .85, w * r.uniform(.66, .92), d, h2, a, z)
    if q < .30: house(m, r, x + r.choice((-1, 1)) * w * .72, y + d * .3, w * .5, d * .9, h * .8, a, z)
def mudhut(m, r, x, y, R, a=-1.571):
    """矮圆的泥屋：扁圆顶半埋着，南面一段白墙开一扇圆窗"""
    z = g0(x, y) - .006; n = 18; lathe(m, 'mudw', x, y, [(R, z - .04), (R * .97, z + R * .42)], n, cap=False); k = lambda j, i: 'mud2' if (i // 2) % 5 == 0 else 'mud'; lathe(m, 'mud', x, y, [(R * 1.10, z + R * .36), (R * 1.08, z + R * .48), (R * .93, z + R * .70), (R * .66, z + R * .90), (R * .34, z + R * 1.0)], n, kf=k)
    for o in (-.42, .30): plate(m, 'slit', x, y, R, a + o, z + .010, .013, min(.018, R * .34), .004)
def bottle(m, r, x, y, h, R):
    """瓶树：树干胖，锈红；树冠又平又小，几团拼起来"""
    z = g0(x, y) - .01; t = R * .26; lathe(m, 'trunk', x, y, [(t * 1.35, z - .02), (t * 1.05, z + h * .10), (t * 1.12, z + h * .28), (t * .92, z + h * .50), (t * .62, z + h * .66), (t * .5, z + h * .72)], 10); c = 9; Z = z + h * .84
    for i in range(c): a = i * 6.283 / c + r.uniform(-.2, .2); q = R * (r.uniform(.62, .80) if i % 3 else r.uniform(.36, .5)); p = (x + q * math.cos(a), y + q * math.sin(a), Z + r.uniform(-.008, .008)); tube(m, 'trunk', [(x, y, z + h * .66), (x + q * .5 * math.cos(a), y + q * .5 * math.sin(a), z + h * .76), p], [t * .34, t * .26, t * .16], 5); pad(m, r, *p, R * r.uniform(.25, .38), h * r.uniform(.07, .10))
    pad(m, r, x, y, Z + h * .07, R * .40, h * .09)
def pad(m, r, x, y, z, R, h):
    n = 8; a0 = r.uniform(0, 1); J = [r.uniform(.72, 1.25) for _ in range(n)]; V = [[(x + R * f * J[i] * math.cos(a0 + i * 6.283 / n), y + R * f * J[i] * math.sin(a0 + i * 6.283 / n), z + h * g) for i in range(n)] for f, g in ((.55, -.35), (1, 0), (.86, .55), (.45, .95))]
    for j in range(3):
        for i in range(n): e = (i + 1) % n; m.add('crown2' if j == 0 or (i * 3 + j) % 7 == 0 else 'crown', [V[j][i], V[j][e], V[j + 1][e], V[j + 1][i]], [(0, 1, 2, 3)])
    m.add('crown', V[3], [tuple(range(n))])

# ── 水车、栈桥、大水斗、风车 ─────────────────────
def waterwheel(m, x, y, R, zc, fi, w):
    """水车。fi 是轮面朝向：0 正对南边。双层轮圈，八根辐条，外沿一圈桨板"""
    c, s = math.cos(fi), math.sin(fi); P = lambda r_, a, o: (x + r_ * math.cos(a) * c - o * s, y + r_ * math.cos(a) * s + o * c, zc + r_ * math.sin(a)); n = 40
    for o in (-w / 2, w / 2 - .012):
        for i in range(n):
            a, b = i * 6.28318 / n, (i + 1) * 6.28318 / n; v = [P(q, t, u) for u in (o, o + .012) for q in (R * .86, R * .97) for t in (a, b)]; m.add('red', v, [(2, 3, 1, 0), (4, 5, 7, 6), (2, 6, 7, 3), (0, 1, 5, 4)])
        for i in range(8 if o < 0 else 0): a = .20 + i * .785398; q = o + .006; u, v_ = P(R * .10, a, q), P(R * .88, a, q); bar(m, 'red', u, v_, .0125)
    for i in range(18): a = i * .349066 + .1; t = .035; v = [P(q, a + k * t, u) for u in (-w / 2 - .003, w / 2 + .003) for q, k in ((R * .92, -1), (R * 1.10, -1), (R * 1.10, 1), (R * .92, 1))]; m.add('red2', v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    for r_, a, b, k in ((R * .20, -w / 2 - .012, w / 2 + .012, 'red2'), (R * .08, -w / 2 - .026, w / 2 + .026, 'dark')): v = [P(r_, i * .7854, o) for o in (a, b) for i in range(8)]; m.add(k, v, [tuple(range(7, -1, -1)), tuple(range(8, 16))] + [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)])
    for o, kk in ((-w / 2 - .020, 1), (w / 2 + .020, 1)):                                              # 支架：前面一根立柱，后面人字撑
        p = P(0, 0, o); bar(m, 'wood2', (p[0], p[1], -.02), (p[0], p[1], zc + .008), .013)
        if o > 0: [bar(m, 'wood2', (p[0] + d * c, p[1] + d * s, -.02), (p[0], p[1], zc), .012) for d in (-R * .55, R * .55)]
def trestle(m, P, z, w, step=.060, rail=True, seed=1):
    """木栈桥：一条细桥面，桩子下水，一侧有栏杆"""
    r = random.Random(seed)
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / step)); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; vx, vy = -uy, ux; k = int(L / .017)
        for i in range(k): t0, t1 = i / k, (i + .84) / k; m.prism('wood' if r.random() < .7 else 'sand2', [(a[0] + ux * L * t + vx * o, a[1] + uy * L * t + vy * o) for t, o in ((t0, -w / 2), (t1, -w / 2), (t1, w / 2), (t0, w / 2))], z, z + .006)
        for o in (-w / 2, w / 2): m.beam('wood2', (a[0] + vx * o, a[1] + vy * o, z - .010), (b[0] + vx * o, b[1] + vy * o, z - .010), .008, .010)
        for i in range(n + 1):
            for o in (-w / 2, w / 2): p = (a[0] + ux * L * i / n + vx * o, a[1] + uy * L * i / n + vy * o); m.box('wood2', p[0], p[1], -.03, .0095, .0095, z + .03 + (.034 if rail and o > 0 else .008))
        if rail: o = w / 2; m.beam('wood', (a[0] + vx * o, a[1] + vy * o, z + .028), (b[0] + vx * o, b[1] + vy * o, z + .028), .007, .006)
def bucket(m, r, x, y):
    """往湖里倒水的大水斗：锈橙色圆筒斜扣在架子上，一道白水落进湖里"""
    g = WZ; m.prism('quay', poly(14, .068, 0, x, y + .01), -.05, g + .022, .94); m.prism('stone', poly(12, .050, .2, x, y + .015), g + .022, g + .040, .94); zc = .245; d = (-.44, -.86, -.12); L = math.sqrt(sum(q * q for q in d)); d = tuple(q / L for q in d); f = math.hypot(d[0], d[1]); u = (-d[1] / f, d[0] / f, 0); v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); C = (x - .005, y - .020, zc)
    P = lambda rr, a, t: tuple(C[j] + d[j] * t + rr * (math.cos(a) * u[j] + math.sin(a) * v[j]) for j in range(3)); n = 40; R = .051; A = [6.28318 * i / n for i in range(n)]; ring = lambda rr, t: [P(rr, a, t) for a in A]
    def sleeve(k, r0, t0, r1, t1, kf=None): X, Y = ring(r0, t0), ring(r1, t1); [m.add(kf(i) if kf else k, [X[i], X[(i + 1) % n], Y[(i + 1) % n], Y[i]], [(0, 1, 2, 3)]) for i in range(n)]
    sleeve('orange', R * .72, -.078, R * .96, -.05); sleeve('orange', R * .96, -.05, R, .050, lambda i: 'orange2' if i in (9, 10, 11, 12, 27, 28) else 'orange'); m.add('orange2', ring(R * .72, -.078), [tuple(range(n - 1, -1, -1))])
    for t in (-.045, .048): sleeve('orange2', R * 1.0, t - .006, R * 1.10, t - .006); sleeve('orange2', R * 1.10, t - .006, R * 1.10, t + .007); sleeve('orange2', R * 1.10, t + .007, R * .98, t + .007)
    sleeve('dark', R * .90, .055, R * .84, -.03); sleeve('orange', R * 1.10, .055, R * .90, .056); m.add('dark', ring(R * .84, -.03), [tuple(range(n))])
    for a, b in ((-.045, -.01), (.045, -.01), (-.045, .06), (.045, .06)): bar(m, 'metal', (x + a, y + b + .01, 0), (x + a * .75, y + b + .01, zc - .02), .013)       # 架子
    for z in (.085, .145, .200): m.box('orange2', x, y + .035, z, .105, .095, .009)
    m.prism('metal', poly(12, .024, 0, x + .012, y + .045), 0, zc + .045, .95); m.prism('dome', poly(12, .028, 0, x + .012, y + .045), zc + .045, zc + .060, .5)
    tube(m, 'orange', [(x + .062, y + .01, .03), (x + .062, y + .01, .19), (x + .050, y + .03, .235), (x + .02, y + .045, .245)], .0085); tube(m, 'orange2', [(x - .058, y + .05, .03), (x - .058, y + .05, .17), (x - .03, y + .05, .20)], .0075)
    for i in range(8): a = i * .7854; c, s = math.cos(a), math.sin(a); q = (x + .064, y - .030, .165); e = a + .5; m.add('orange', [q, (q[0] + .034 * c, q[1], q[2] + .034 * s), (q[0] + .034 * math.cos(e), q[1] - .003, q[2] + .034 * math.sin(e))], [(0, 1, 2)])       # 侧面的小叶轮
    m.prism('orange2', poly(8, .009, 0, x + .064, y - .034), .158, .172)
    # 水：从斗口下沿翻出来，越落越宽，落进湖里一圈白沫
    lip = P(R * .72, -1.571, .056); lip = min((P(R * .80, a, .056) for a in A), key=lambda p: p[2]); fx, fy = d[0] / f, d[1] / f; sx, sy = -fy, fx; T = [(0, .046, 0), (.012, .050, -.012), (.026, .054, -.05), (.036, .060, -.10), (.044, .068, lip[2] * -1 + WZ)]; B = []
    for o, w, dz in [(p, q * .84, c) for p, q, c in T]: z = lip[2] + .012 + dz if dz > -.15 else WZ; B.append([(lip[0] + fx * (o - q) + sx * w * e, lip[1] + fy * (o - q) + sy * w * e, z) for e, q in ((-1, .008), (-.55, 0), (-.1, .004), (.35, -.002), (.75, .003), (1, .010))])
    for A_, B_ in zip(B, B[1:]): m.add('white', A_ + B_, [(i, 6 + i, 7 + i, i + 1) for i in range(5)])
    for i in range(5): p = B[1][i]; q = B[-1][i]; e = r.uniform(.2, .8); a, b = ([B[j][i][k] * (1 - e) + B[j][i + 1][k] * e for k in range(3)] for j in (1, 4)); bar(m, 'shoal' if i == 2 else 'white', (a[0] + fx * .004, a[1] + fy * .004, a[2]), (b[0] + fx * .006, b[1] + fy * .006, b[2]), .010, .006)
    cx, cy = lip[0] + fx * .048, lip[1] + fy * .048; m.prism('shoal', [(cx + .115 * math.cos(t) * r.uniform(.85, 1.15), cy + .062 * math.sin(t) * r.uniform(.85, 1.15)) for t in [i * .3927 for i in range(16)]], WZ, WZ + .0012); m.prism('white', [(cx + .082 * math.cos(t) * r.uniform(.7, 1.2), cy + .036 * math.sin(t) * r.uniform(.7, 1.2)) for t in [i * .3927 for i in range(16)]], WZ, WZ + .003)
    for _ in range(16): t = r.uniform(0, 6.28); clump(m, r, cx + .07 * math.cos(t) * r.random(), cy + .022 * math.sin(t), WZ, r.uniform(.006, .012), 'white')
def windmill(m, x, y, h, R):
    z = g0(x, y); t = .030
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): bar(m, 'red2', (x + a * t, y + b * t, z - .02), (x + a * .006, y + b * .006, z + h), .0085)
    for f in (.35, .68): q = t * (1 - f) + .006 * f; m.box('red2', x, y, z + h * f, q * 2.1, q * 2.1, .007)
    c = (x, y - .016, z + h + .004); bar(m, 'dark', (x, y + .02, c[2]), (x, y - .018, c[2]), .009)
    for i in range(10): a, e = i * .62832, i * .62832 + .42; m.add('red' if i % 2 else 'orange2', [c, (c[0] + R * math.cos(a), c[1], c[2] + R * math.sin(a)), (c[0] + R * math.cos(e), c[1] - .005, c[2] + R * math.sin(e))], [(0, 1, 2)])

def build(m):
    r = random.Random(20); ground(m); mountain(m, r)
    # 白圆筒房：从左到右照官方图排，后排高，前排矮
    S = [(-.095, .035, .046, .430, 'cone'), (.000, .010, .094, .310, 'crown'), (.128, .035, .064, .410, 'bullet'), (.052, -.120, .052, .215, 'crown'), (-.148, -.158, .058, .135, 'band'), (.212, -.020, .048, .270, 'crown'), (.335, -.015, .090, .245, 'crown'), (.425, .070, .062, .285, 'crown'), (.572, -.012, .032, .355, 'needle'),
         (-.400, .020, .070, .240, 'crown'), (-.290, .055, .050, .300, 'crown'), (.655, .055, .058, .205, 'crown'), (.462, -.085, .056, .165, 'band'), (-.500, .060, .044, .175, 'band'), (.225, -.125, .046, .120, 'band'), (.070, .085, .030, .345, 'cone')]
    for x, y, R, h, k in S: silo(m, r, x, y, R, h, k)
    B = [(x, y, R + .012) for x, y, R, h, k in S]; free = lambda x, y, q: all(math.hypot(x - a, y - b) > c + q for a, b, c in B)
    hall(m, r, -.215, -.050, .150, .080, .135); hall(m, r, -.185, .020, .150, .065, .185); hall(m, r, .275, .080, .130, .075, .165); B += [(-.215, -.050, .080), (-.185, .015, .08), (.275, .080, .06)]
    T = [(-.318, -.165, .200, .074), (-.690, -.120, .175, .066), (.740, -.180, .185, .072)]
    for q in T: bottle(m, r, *q); B.append((q[0], q[1], .035))
    windmill(m, .620, -.262, .120, .042); windmill(m, -.800, -.250, .110, .040); B += [(.620, -.262, .04), (-.800, -.250, .04)]
    for x, y, R in ((-.060, -.205, .044), (.050, -.225, .034), (.135, -.205, .040), (.250, -.205, .040), (.540, -.180, .042), (-.420, -.195, .042), (-.560, -.200, .036), (.690, -.225, .034), (.360, -.215, .034)):
        if free(x, y, R * .6): mudhut(m, r, x, y, R); B.append((x, y, R + .008))
    # 小白房：一排一排贴着山脚，越往上越高
    for row, (y0, x0, x1) in enumerate(((-.145, -.79, -.28), (-.075, -.82, -.30), (-.005, -.81, -.46), (.060, -.78, -.56), (-.130, .55, .84), (-.060, .54, .86), (.010, .60, .87), (.080, .72, .86), (-.150, -.16, .34), (.105, -.16, .22))):
        x = x0
        while x < x1:
            w = r.uniform(.072, .100); y = y0 + .10 * max(0, abs(x) - .55) ** 1.0 + r.uniform(-.012, .012); a = .16 * (1 if x > 0 else -1) * min(1, max(0, abs(x) - .4) * 3)
            if free(x, y, .034) and y < foot(x) + .03 and r.random() < .92: stack(m, r, x, y, a); B.append((x, y, .034))
            x += w
    # 水边
    waterwheel(m, -.430, -.440, .120, WZ + .088, 0, .028); waterwheel(m, .230, -.445, .092, WZ + .066, .70, .026)
    trestle(m, [(-.265, -.435), (.130, -.435)], .078, .036); trestle(m, [(-.62, -.42), (-.62, -.52), (-.72, -.52)], .060, .040, rail=False, seed=3); trestle(m, [(-.09, -.455), (-.09, -.53)], .060, .05, rail=False, seed=4)
    m.beam('wood', (-.375, -.395, .150), (-.215, -.265, .125), .030, .012); m.beam('lake2', (-.375, -.395, .160), (-.215, -.265, .135), .016, .004); [m.box('wood2', -.375 + .16 * t, -.395 + .13 * t, 0, .011, .011, .150 - .025 * t) for t in (.05, .5, .95)]; m.prism('quay', poly(12, .030, 0, -.200, -.250), 0, .135); m.prism('lake2', poly(12, .022, 0, -.200, -.250), .135, .138)          # 水槽：把水车提上来的湖水送进镇里
    bucket(m, r, .505, -.425)
    for x, y, R in ((.735, -.338, .034), (.655, -.325, .024)): z = g0(x, y); m.prism('sand', poly(14, R * 1.35, 0, x, y), z - .03, z + .014, .92); m.prism('shoal', poly(14, R, 0, x, y), z, z + .0155)          # 岸上两只小热水池
    # 镇前的矮灌木：一丛一丛，几点锈红
    for _ in range(2600):
        x, y = r.uniform(-.95, .95), r.uniform(-.285, -.12) if r.random() < .8 else r.uniform(-.12, .12); s = r.uniform(.008, .016); d = fb(x * 7, y * 12, 61)
        if d < .47 or not free(x, y, s * .4) or abs(x - .015) < .028 or edge(x, y) > .02 or y > foot(x) + .02 or (y < -.255 and d < .60): continue
        clump(m, r, x, y, g0(x, y), s, r.choice(('bush', 'bush', 'bush', 'bush2', 'bush2', 'bush3', 'rust')) if y < -.1 else r.choice(('bush2', 'bush3', 'bush3', 'bush')))
    for _ in range(900):
        x = r.uniform(-.88, .88); y = foot(x) + r.uniform(-.10, .025); d = fb(x * 8 + 3, y * 8, 62)
        if d > .54 and free(x, y, 0): clump(m, r, x, y, g0(x, y) + max(0, y - foot(x)) * .8, r.uniform(.010, .020), r.choice(('bush3', 'bush3', 'bush2')))
    for _ in range(160):                                                                                 # 外圈的坡上：碎石和零星的灌木，把边打散
        a = r.uniform(0, 6.283); q = rim(a) + r.uniform(-.07, .015); x, y = q * math.cos(a), q * math.sin(a)
        if y < foot(x) and shore(x, y) > .03 and fb(x * 6, y * 6, 63) > .45: boulder(m, r, x, y, g0(x, y) - .006, r.uniform(.007, .016)) if r.random() < .45 else clump(m, r, x, y, g0(x, y), r.uniform(.008, .015), r.choice(('bush', 'bush2', 'bush2', 'bush3')))
    for _ in range(130): x, y = r.uniform(-.95, .95), r.uniform(-1.0, -.62); 0 < shore(x, y) < .09 and clump(m, r, x, y, g0(x, y), r.uniform(.007, .013), r.choice(('bush2', 'bush', 'bush', 'rust')))

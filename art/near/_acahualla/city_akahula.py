"""阿卡胡拉：雨林、弧形断崖、一排瀑布、水上的高脚屋。照官方图 references/near/sargon/Avg_bg_bg_aerialview.png（断崖、瀑布、弯角石峰）和 Avg_bg_bg_village.png（木屋）搭。
两座石峰照官方图相对着弯（尖朝中间）；崖顶的水分成几汪，单片最长 .42 以内；屋顶官方图看不准材质，只做浅色带竖纹的两坡顶。
顺序：弧线和水面的定义 → 林地 → 断崖和崖顶 → 瀑布 → 石峰 → 村子 → 树（树最后撒，给前面的东西让路）。"""
from citykit import *
MAT = {'soil': ('#141d11', 1, 0), 'under': ('#1a2814', 1, 0), 'grass': ('#5f7040', .95, 0), 'bank': ('#a08f70', 1, 0), 'mud': ('#5d5a3e', .95, 0),
       'leaf0': ('#1f3120', 1, 0), 'leaf1': ('#2f5239', 1, 0), 'leaf2': ('#3b6248', 1, 0), 'leaf3': ('#4d7a48', 1, 0), 'leaf4': ('#6a8f4e', 1, 0), 'leaf5': ('#8cab58', 1, 0), 'trunk': ('#8f846c', .9, 0),
       'rock0': ('#3b3d3a', 1, 0), 'rock1': ('#74766f', 1, 0), 'rock2': ('#9b9d97', 1, 0), 'rock3': ('#c6c8c2', 1, 0), 'rockg': ('#66774f', 1, 0),
       'fall0': ('#dfeeee', .8, .40), 'fall1': ('#c3dadc', .8, .32), 'fall2': ('#94b7bb', .8, .25), 'foam': ('#dfeeee', .8, .30), 'pale': ('#a4d3cf', .7, .08),
       'pool1': ('#4fada9', 1, 0), 'pool2': ('#34908f', 1, 0), 'pool3': ('#247478', 1, 0), 'up1': ('#36868b', 1, 0), 'up2': ('#2b767e', 1, 0),
       'lake1': ('#55816c', 1, 0), 'lake2': ('#42705e', 1, 0), 'lake3': ('#33594d', 1, 0),
       'thatch1': ('#d3cab5', .85, 0), 'thatch2': ('#b9af99', .85, 0), 'thatch3': ('#e0d9c8', .85, 0), 'wood1': ('#978567', 1, 0), 'wood2': ('#6f604d', 1, 0), 'wood3': ('#463c34', 1, 0), 'dark': ('#231a16', 1, 0), 'cloth': ('#4aa39c', .8, 0), 'tin1': ('#a89f92', .7, 0), 'tin2': ('#8d8073', .75, 0)}

# ── 噪声 ─────────────────────────────────────────
_h = random.Random(29); _T = [_h.random() for _ in range(4096)]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); a = i * 73 + j * 179 + s * 911
    return (_T[a & 4095] * (1 - u) + _T[(a + 73) & 4095] * u) * (1 - v) + (_T[(a + 179) & 4095] * (1 - u) + _T[(a + 252) & 4095] * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .58 + vn(x * 2.1, y * 2.1, s + 1) * .28 + vn(x * 4.3, y * 4.3, s + 2) * .14
def step(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def spline(P, n):
    o = []; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    return o + [P[-1]]

# ── 断崖的弧线：s 是沿弧走过的长度，n 朝碗里 ──────────
_A = spline([(-1.22, -.30), (-1.08, -.27), (-.95, -.13), (-.82, .11), (-.67, .31), (-.48, .44), (-.27, .525), (-.05, .625), (.14, .72), (.40, .79)], 14)
_S = [0.]
for _p, _q in zip(_A, _A[1:]): _S.append(_S[-1] + math.hypot(_q[0] - _p[0], _q[1] - _p[1]))
LEN = _S[-1]; _I = []                                                                         # 查表：弧长 → 第几段
for _k in range(1001): _I.append(max(i for i in range(len(_S) - 1) if _S[i] <= LEN * _k / 1000 or i == 0))
def arc(s):
    s = max(0., min(LEN - 1e-6, s)); i = min(_I[int(s / LEN * 1000)], len(_A) - 2)
    while i < len(_A) - 2 and _S[i + 1] <= s: i += 1
    t = (s - _S[i]) / (_S[i + 1] - _S[i]); (x, y), (X, Y) = _A[i], _A[i + 1]; l = _S[i + 1] - _S[i]
    return x + (X - x) * t, y + (Y - y) * t, (Y - y) / l, -(X - x) / l
def near(x, y):
    b = min(range(0, len(_A), 7), key=lambda i: (x - _A[i][0]) ** 2 + (y - _A[i][1]) ** 2); return min(range(max(0, b - 6), min(len(_A), b + 7)), key=lambda i: (x - _A[i][0]) ** 2 + (y - _A[i][1]) ** 2)
def side(x, y):
    """到弧线的距离，碗里是正的，崖顶那边是负的；还有弧上的位置"""
    i = near(x, y); X, Y, nx, ny = arc(_S[i]); d = (x - X) * nx + (y - Y) * ny; s = _S[i] + (x - X) * -ny + (y - Y) * nx; return d, s
ztop = lambda s: (.262 + .03 * (vn(s * 3.1, 0, 5) - .5)) * (.62 + .38 * step(.05, .50, s)) * (.55 + .45 * step(LEN, LEN - .16, s))
FALL = [(-.80, .14, .040, .12), (-.655, .32, .055, .16), (-.545, .40, .030, .12), (-.335, .50, .185, .24), (-.085, .61, .200, .26), (.075, .69, .040, .16), (.205, .74, .075, .20), (.325, .77, .032, .10)]      # x、y、宽、崖顶那段溪多长
FALL = [(side(x, y)[1], w, l) for x, y, w, l in FALL]
gapf = lambda s: min(abs(s - a) - w / 2 for a, w, l in FALL)                                  # 离最近的瀑布边多远，瀑布里是负的
def bulge(s):
    """崖线的进退：瀑布那里往里缩，之间的石头挺出来"""
    return .045 * (fb(s * 5.5, 0, 7) - .5) * 2 + .034 * step(-.005, .035, gapf(s)) - .014
def topw(s, d):
    """崖顶的水：在水里返回离岸多远（正），否则负。d 是离崖边多深"""
    b = -1
    for a, w, l in FALL:
        if d < l + .03 and abs(s - a) < w * .6 + .06: b = max(b, w / 2 * (1 - .45 * (d / l) ** 2) * min(1, (l - d) / .05 + .2) * (.86 + .3 * vn(d * 9, a * 7, 3)) - abs(s - a + (.05 if w > .1 else .09) * (vn(d * 6, a * 9, 4) - .5) * min(1, d / .06)))
    if -.62 < s - FALL[4][0] < .25 and .08 < d < .5: x, y, nx, ny = arc(s); x -= nx * d; y -= ny * d; b = max(b, -min(ell(x, y, -.425, .665, .112, .078, .55), ell(x, y, -.150, .775, .138, .078, .36)) - .040 * (fb(x * 10, y * 10, 19) - .5))      # 两汪，中间隔一溜树：单片水面不许超过 .42
    return b

# ── 林地上的水：小于 0 是水 ────────────────────────
STR = [(-.06, .30, .040), (.02, .20, .034), (.055, .11, .028), (.13, .045, .026), (.17, -.03, .030), (.25, -.12, .036)]; OUT = [(.47, -.30, .034), (.52, -.42, .028), (.47, -.52, .026), (.50, -.63, .026), (.62, -.71, .022), (.70, -.82, .012)]
def dline(x, y, P):
    b = 9
    for (a, c, w), (A, C, W) in zip(P, P[1:]): dx, dy = A - a, C - c; t = max(0, min(1, ((x - a) * dx + (y - c) * dy) / (dx * dx + dy * dy))); b = min(b, math.hypot(x - a - dx * t, y - c - dy * t) - w - (W - w) * t)
    return b
def ell(x, y, cx, cy, a, b, rot): c, s = math.cos(rot), math.sin(rot); u, v = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c; return (math.hypot(u / a, v / b) - 1) * min(a, b)
def pool(x, y): e = ell(x, y, -.180, .392, .208, .142, .43); return e if e > .2 else e + .035 * (fb(x * 9, y * 9, 12) - .5)
def lake(x, y): e = ell(x, y, .36, -.215, .208, .145, -.06); return e if e > .2 else e + .040 * (fb(x * 8, y * 8, 15) - .5)
PLUNGE = []
for _s, _w, _l in FALL:
    if _w < .1: _x, _y, _nx, _ny = arc(_s); _o = bulge(_s) + .055 + (.05 if _w == .055 else 0); PLUNGE.append((_x + _nx * _o, _y + _ny * _o, _w * .60 + .016, .030, math.atan2(_nx, -_ny)))
def water(x, y):
    p, l, r = min([pool(x, y)] + [ell(x, y, *q) for q in PLUNGE if abs(x - q[0]) < .15 and abs(y - q[1]) < .15]), lake(x, y), min(dline(x, y, STR), dline(x, y, OUT)); r += .014 * (fb(x * 14, y * 14, 17) - .5) if r < .2 else 0; b = min(p, l, r); return b, ('pool' if p == b else 'lake' if l == b or y < -.10 else 'run')
rim = lambda a: 1.0 + .13 * (fb(math.cos(a) * 2.6 + 4, math.sin(a) * 2.6 + 4, 21) - .5) * 2 - .05 * max(0, math.cos(a - .8)) ** 3         # 城的外沿，东北收一点，那边是海
WZ, FZ = .014, .026                                                                            # 水面、林地的高度
FEET = []; FOCUS = (-.332, -.765)

def floor(m):
    q = .0125; n = int(1.16 / q); C = {}
    def at(i, j):
        if (i, j) not in C:
            x, y = i * q, j * q; r = math.hypot(x, y) - rim(math.atan2(y, x)); w = water(x, y)[0] if abs(x) < .95 and -.95 < y < .76 else 9; C[i, j] = (x, y, WZ + max(-.030, w * .7) if w < .017 else FZ + .018 * (fb(x * 6, y * 6, 2) - .5) * step(0, .1, w) + (lift(x, y, w) if r < 0 and w < 9 and w > .02 else lift(x, y, 1) if r < 0 and w == 9 else 0) - max(0, r + .06) * .9, w, r)
        return C[i, j]
    for i in range(-n, n):
        for j in range(-n, n):
            P = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
            if max(p[2] for p in P) < -.05: continue
            x, y, w = P[0][0] + q / 2, P[0][1] + q / 2, max(p[3] for p in P)
            if side(x, y)[0] > -.08: e = fb(x * 11, y * 11, 6); v = math.hypot((x - .36) / 1.25, y + .19); m.add('bank' if w < .030 and e > .45 else 'mud' if w < .03 else 'grass' if v < .19 + .10 * e or w < .045 else 'under' if e > .55 else 'soil', [p[:3] for p in P], [(0, 1, 2, 3)])
    q = .009
    for i in range(int(-.90 / q), int(.86 / q)):
        for j in range(int(-.95 / q), int(.76 / q)):
            x, y = (i + .5) * q, (j + .5) * q
            if side(x, y)[0] < .008: continue
            w, k = water(x, y)
            if w > .020: continue
            e = fb(x * 16, y * 26, 31); f = min((math.hypot(x - a, y - b) - c for a, b, c in FEET), default=9) + .05 * (fb(x * 22, y * 22, 33) - .5); deep = -w + .03 * (e - .5)
            if k == 'pool': c = 'foam' if f < .018 else 'pale' if f < .046 or (f < .085 and e > .60) else 'pool1' if f < .100 or deep < .012 else 'pool2' if deep < .075 else 'pool3'
            elif k == 'run': e = fb(x * 34 + y * 12, y * 22, 35); c = 'pale' if e > .70 else 'pool1' if e > .48 else 'pool2'
            else: e = fb(x * 9 + 3, y * 46, 37); c = 'lake1' if deep < .012 or e > .60 else 'lake2' if deep < .065 or e > .47 else 'lake3'
            m.add(c, [(x + a * q / 2, y + b * q / 2, WZ) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)])

# ── 断崖 ─────────────────────────────────────────
def cliff(m, r):
    s = .14
    while s < LEN - .01:                                                                       # 一根一根的石柱，每根分三四截，下面的往外多伸一点，截口露一小块台面
        w = r.choice((.009, .012, .015, .021)); c = s + w / 2; K = r.choice((('rock1', 'rock0'), ('rock2', 'rock1'), ('rock2', 'rock1'), ('rock3', 'rock2'), ('rock3', 'rock3'), ('rock3', 'rockg'))); x, y, nx, ny = arc(c); wet = gapf(c) < .004; o = bulge(c) + (r.uniform(-.030, -.012) if wet else r.uniform(-.013, .020)); H = ztop(c) + (-.016 if wet else r.uniform(-.022, .004)); T = [0] + sorted(r.uniform(.18, .86) for _ in range(1 if wet else r.choice((2, 2, 3)))) + [1]; tx, ty = -ny, nx
        for i in range(len(T) - 1):
            u = o + (0 if wet else (1 - T[i]) * .026 + r.uniform(-.004, .005)); z0, z1 = -.05 + (H + .05) * T[i], -.05 + (H + .05) * T[i + 1]; bk = u - .020 if wet else min(-.035, u - .02); F = [(-w / 2, bk), (w / 2, bk), (w / 2, u - .007), (r.uniform(-.2, .3) * w, u), (-w / 2, u - .005)]
            m.prism(r.choice(('rock1', 'rock0')) if wet else K[0] if T[i] > .25 else K[1], [(x + tx * a + nx * b, y + ty * a + ny * b) for a, b in F][::-1], z0, z1)
            if not wet and i < len(T) - 2 and r.random() < .30: puff(m, r, x + nx * (u - .002), y + ny * (u - .002), z1 + .002, r.uniform(.008, .013), r.choice(('leaf2', 'leaf3', 'leaf4')))
        if not wet and gapf(c) > .012 and r.random() < .22:                                    # 从崖口垂下来的绿
            zz = H; l = r.uniform(.05, .16); k = r.choice(('leaf1', 'leaf2', 'leaf3'))
            while zz > H - l: puff(m, r, x + nx * (o + .010) + r.uniform(-.004, .004), y + ny * (o + .010), zz, r.uniform(.007, .012), k); zz -= .012
        s += w
def tdepth(s):
    """崖顶往后有多深：到外沿为止"""
    x, y, nx, ny = arc(s); d = .10
    while d < .62 and math.hypot(x - nx * d, y - ny * d) < 1.03 + .10 * (vn(s * 5, 1, 9) - .5): d += .02
    return max(d, .24)
def plateau(m):
    q = .0115; n = int(LEN / q); A = [arc(i * q) + (ztop(i * q), tdepth(i * q)) for i in range(n + 1)]
    def at(i, d):
        x, y, nx, ny, z, D = A[i]; s = i * q; d0 = d - bulge(s) * max(0, 1 - d / .05) if d < .05 else d; e = z + .05 * (fb(x * 4 + d * 3, y * 4 + d * 5, 8) - .4) * step(.05, .2, d) - step(D - .10, D + .14, d) * (z + .30); return (x - nx * d0, y - ny * d0, e)
    for i in range(int(.13 / q), n):
        for j in range(int((A[i][5] + .15) / q)):
            d = (j + .5) * q; s = (i + .5) * q; w = topw(s, d); P = [at(i, j * q), at(i + 1, j * q), at(i + 1, j * q + q), at(i, j * q + q)]
            if w > -.014:
                e = fb(s * 30, d * 11, 41); k = 'foam' if d < .013 + .02 * (e - .4) else 'pale' if d < .038 + .03 * (e - .5) else 'up1' if w < .010 or fb(P[0][0] * 8, P[0][1] * 44, 43) > .58 else 'up2'
                m.add(k, [(x, y, ztop((i + a) * q) - .003) for (x, y, z), a in zip(P, (0, 1, 1, 0))], [(0, 1, 2, 3)])
            W4 = [topw((i + a) * q, (j + b) * q) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
            m.add('mud' if -.016 < w and d > .02 else 'soil', [(x, y, z - (0 if v < -.010 else .022 * step(-.010, .010, v) if d > .05 else .03 * (v > 0))) for (x, y, z), v in zip(P, W4)], [(0, 1, 2, 3)])
def falls(m, r):
    for a, w, l in FALL:
        big = w > .1; n = max(3, round(w / .0085)); H = ztop(a); base = [r.random() for _ in range(n + 1)]; ledge = .5 if w == .055 else 0; T = [0, .015, .06, .14, .25, .38, .52, .66, .80, .92, 1]
        def pt(j, t, jit):
            s = a + (j / n - .5) * w * (1 + (.10 if big else .35) * t); x, y, nx, ny = arc(s); o = bulge(a if not big else s) + .006 + .034 * math.sqrt(t) + jit + (.022 * (vn(j * .28, t * 1.3, 57) - .5) if big else 0) + (.05 if ledge and t > .5 else 0); return x + nx * o, y + ny * o, ztop(s) + .001 - (ztop(s) - WZ) * t
        for j in range(n):
            for t0, t1 in zip(T, T[1:]): m.add('fall2', [pt(j, t0, -.0055), pt(j + 1, t0, -.0055), pt(j + 1, t1, -.0055), pt(j, t1, -.0055)], [(3, 2, 1, 0)])
        for j in range(n):
            jit = .007 * (base[j] - .5); T = [0, .015] + [v + .05 * (vn(j * 3.3, v * 9, 59) - .5) for v in (.07, .15, .26, .38, .52, .66, .80, .92)] + [1]
            for t0, t1 in zip(T, T[1:]):
                e = .62 * vn(a * 91 + j * .9, t0 * 2.2, 51) + .38 * base[j]; e += .20 * step(.75, 1, t0) + .22 * step(.10, 0, t0) - .05; k = 'fall0' if e > .47 else 'fall1' if e > .31 else 'fall2'
                m.add(k, [pt(j, t0, jit), pt(j + 1, t0, jit), pt(j + 1, t1, jit), pt(j, t1, jit)], [(3, 2, 1, 0)])
        if ledge:                                                                              # 这一道分两跌，中间垫一级石台
            for i in range(7): s = a + (i - 3) * .0125; x, y, nx, ny = arc(s); o = bulge(a) + .068 + r.uniform(-.010, .004); q = .0066; m.prism(r.choice(('rock2', 'rock3')), [(x - ny * k + nx * v, y + nx * k + ny * v) for k, v in ((-q, -.03), (-q, o), (q, o - .004), (q, -.03))], -.02, WZ + (ztop(s) - WZ) * .5 - .005 + r.uniform(-.006, 0 if abs(i - 3) < 3 else .012))
        for j in range(n + 1): x, y, z = pt(j, 1, 0); FEET.append((x, y, .012 if big else .004)); j % 2 == 0 and puff(m, r, x + r.uniform(-.006, .006), y - r.uniform(0, .010), WZ, r.uniform(.010, .020 if big else .012), 'foam')

# ── 小零件 ────────────────────────────────────────
C6 = [(math.cos(i * math.pi / 3), math.sin(i * math.pi / 3)) for i in range(6)]
F6 = [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12) for i in range(6)]
def puff(m, r, x, y, z, s, k, f=.56):
    """一小团叶子：扁的，上面收圆"""
    a = r.uniform(0, 1); c, q = math.cos(a), math.sin(a); J = [r.uniform(.80, 1.2) for _ in range(6)]; R = [(c * u - q * v, q * u + c * v) for u, v in C6]
    d = math.hypot(x - FOCUS[0], y - FOCUS[1])                                             # 只在这份推进用的副本里：镜头最后走近的那一圈，叶团磨圆、长出叶片。取随机数另开一个，位置和近景一样
    if d > .62: m.add(k, [(x + s * j * u, y + s * j * v, z - s * .30) for (u, v), j in zip(R, J)] + [(x + s * .80 * j * u, y + s * .80 * j * v, z + s * f * .66) for (u, v), j in zip(R, J)] + [(x, y, z + s * f)], F6); return
    if d < .34 and k[:4] == 'leaf': return leafy(m, x, y, z, s, int(k[4:]))
    n, lv = (14, 6) if d < .30 else (10, 4); D = random.Random(int((x * 7919 + y * 104729 + z * 1299709) * 1000)); ph = [D.uniform(0, 6.28) for _ in range(4)]; V, F = [], []
    def skin(t, b):                                                                       # t 从底到顶，b 绕一圈：一团不太圆的叶子
        w = 1 + .10 * math.sin(3 * b + ph[0] + 2 * t) + .07 * math.sin(5 * b + ph[1] - 5 * t) + .06 * math.sin(7 * t + ph[2]); q = (b / 6.2832 * 6) % 6; g = q - int(q); rad = J[int(q)] * (1 - g) + J[(int(q) + 1) % 6] * g; e = -.42 + t * 1.9927
        return (x + s * rad * w * math.cos(e) * math.cos(b), y + s * rad * w * math.cos(e) * math.sin(b), z + s * w * (f * math.sin(e) if e > 0 else .62 * math.sin(e)))
    for a_ in range(lv + 1):
        for b_ in range(n): V.append(skin(a_ / lv * .985, b_ * 6.2832 / n))
    F = [(a_ * n + b_, a_ * n + (b_ + 1) % n, (a_ + 1) * n + (b_ + 1) % n, (a_ + 1) * n + b_) for a_ in range(lv) for b_ in range(n)] + [tuple(lv * n + b_ for b_ in range(n))]; m.add(k, V, F)
    i0 = int(k[4:]) if k[:4] == 'leaf' and k[4:].isdigit() else 2
    for _ in range(int((300 if d < .34 else 46) * min(1, s / .014))):                       # 贴着表面的一片片叶子，深浅错开一档
        t, b = D.random() ** .7, D.uniform(0, 6.2832); p = skin(t * .97, b); L = s * D.uniform(.10, .19) * (.62 if d < .34 else 1); e = -.42 + t * 1.95; nx, ny, nz = math.cos(e) * math.cos(b), math.cos(e) * math.sin(b), math.sin(e); tx, ty = -math.sin(b), math.cos(b); up = (-math.sin(e) * math.cos(b), -math.sin(e) * math.sin(b), math.cos(e)); tw = D.uniform(-.9, .9); ct, st = math.cos(tw), math.sin(tw); lift = L * D.uniform(.25, .7)
        ax = [ct * u_ + st * v_ for u_, v_ in zip((tx, ty, 0), up)]; ay = [-st * u_ + ct * v_ for u_, v_ in zip((tx, ty, 0), up)]; P = lambda u_, v_, w_: tuple(p[i_] + ax[i_] * u_ * L * .5 + ay[i_] * v_ * L + (nx, ny, nz)[i_] * w_ for i_ in range(3))
        m.add('leaf%d' % max(0, min(5, i0 + D.choice((-1, 0, 0, 1)))), [P(0, .5, lift * .2), P(.55, -.1, lift * .7), P(0, -1, lift * 1.3), P(-.55, -.1, lift * .7)], [(0, 1, 2, 3)])
def rock(m, r, x, y, z, s, k):
    if math.hypot(x - FOCUS[0], y - FOCUS[1]) < .22: m = NOTHING                              # 走近那一圈的石头是几个大面，近看像纸板，不放
    n = 6; a = r.uniform(0, 1); P = [(x + s * r.uniform(.75, 1.2) * math.cos(a + i * 1.047), y + s * r.uniform(.7, 1.0) * math.sin(a + i * 1.047)) for i in range(n)]; m.prism(k, P, z - s * .6, z + s * r.uniform(.35, .8), .62)
LV = ('leaf0', 'leaf1', 'leaf2', 'leaf3', 'leaf4', 'leaf5')
# 只在这份推进用的副本里：镜头最后走近的那一圈树，用俯瞰那套模型（art/orgs/acahualla/forest/plants.py），推进去看到的和里面是同一种树
import importlib.util as _iu, pathlib as _pl
_s = _iu.spec_from_file_location('plants', _pl.Path(__file__).resolve().parents[2] / 'orgs/acahualla/forest/plants.py'); plants = _iu.module_from_spec(_s); _s.loader.exec_module(plants)
class _Nothing:
    def add(s, *a, **k): pass
    prism = box = beam = add
NOTHING, _MODELS = _Nothing(), {}
def leafy(m, x, y, z, s, k):
    """一小团灌木：俯瞰那套模型里的"""
    np = plants.np; D = random.Random(int((x * 7919 + y * 104729 + z * 1299709) * 1000)); near = math.hypot(x - FOCUS[0], y - FOCUS[1]) < .15; i = D.randrange(4) + 10 * near
    if ('b', i) not in _MODELS: _MODELS['b', i] = plants.shrub(60 + i, .17) if near else plants.bush(60 + i)
    v, q, t, mat = _MODELS['b', i]; a = D.uniform(0, 6.283); ca, sa = math.cos(a), math.sin(a); g = s / 1.35; P = np.stack([(v[:, 0] * ca - v[:, 1] * sa) * g + x, (v[:, 0] * sa + v[:, 1] * ca) * g + y, (v[:, 2] - .55) * g * .8 + z], 1); T = t[q].mean(1); lv = np.clip(np.floor(k + .4 + T * 2.2 + .5), 1, 5).astype(int); lv[mat == 1] = 0
    for c in range(6):
        w = q[lv == c]
        if len(w): u, j = np.unique(w, return_inverse=True); m.add('leaf%d' % c, [tuple(p) for p in P[u].tolist()], [tuple(f) for f in j.reshape(-1, 4).tolist()])
def real_tree(m, x, y, z, R, h, tone):
    np = plants.np; d = math.hypot(x - FOCUS[0], y - FOCUS[1]); near = d < .12; D = random.Random(int((x * 7919 + y * 104729) * 1000)); key = (near, D.randrange(5))
    if key not in _MODELS: _MODELS[key] = plants.tree(40 + key[1], ('dome', 'dome', 'dome', 'tall', 'dome')[key[1]], 3.0 if near else 1.15, .52 if near else .86)
    v, q, t, mat = _MODELS[key]; s = R / 6.0; a = D.uniform(0, 6.283); ca, sa = math.cos(a), math.sin(a); keep = mat < 2; q, mat = q[keep], mat[keep]; P = np.stack([(v[:, 0] * ca - v[:, 1] * sa) * s + x, (v[:, 0] * sa + v[:, 1] * ca) * s + y, (v[:, 2] - 12.2) * s + z + h * 1.02], 1); T = t[q].mean(1); lv = np.clip(np.floor(tone - .9 + T * 2.6 + .5), 1, 5).astype(int); lv[mat == 1] = 0
    for k in range(6):
        w = q[lv == k]
        if len(w): u, i = np.unique(w, return_inverse=True); m.add('leaf%d' % k, [tuple(p) for p in P[u].tolist()], [tuple(f) for f in i.reshape(-1, 4).tolist()])
def tree(m, r, x, y, z, R, h, tone):
    """一棵树：底下黑的一团，上面压着七八团小的，越高越亮"""
    if math.hypot(x - FOCUS[0], y - FOCUS[1]) < .34: real_tree(m, x, y, z, R, h, tone); m = NOTHING          # 走近的那一圈用真的叶子；下面照旧走一遍，只为把随机数用掉，后面的树位置才不变
    puff(m, r, x, y, z + h * .45, R * .92, 'leaf0', .75); n = 5 if R < .026 else 7 if R < .033 else 9 if R < .042 else 11; a0 = r.uniform(0, 6.28); L = lambda q: LV[max(1, min(5, int(tone + q + r.uniform(-.45, .75))))]
    for i in range(n): a = a0 + i * 6.283 / n + r.uniform(-.25, .25); d = R * r.uniform(.55, .80); puff(m, r, x + d * math.cos(a), y + d * math.sin(a), z + h * r.uniform(.52, .72), R * (r.uniform(.36, .50) if n < 9 else r.uniform(.28, .40)), L(0))
    for i in range(n // 2): a = a0 + i * 2.6 + .5; d = R * r.uniform(.12, .36); puff(m, r, x + d * math.cos(a), y + d * math.sin(a), z + h * r.uniform(.80, .95), R * r.uniform(.38, .52), L(1))

# ── 弯角石峰 ──────────────────────────────────────
def horn(m, r, x, y, h, L, dirx, a, seed):
    """官方图天边那种：一边是长着绿的缓坡，另一边是凹进去的白石头，尖往外探。dirx 是尖朝哪边（1 东 -1 西），L 是底宽"""
    ca, sa = math.cos(a), math.sin(a); N, K = 28, 26; V = []; out = [(0, -.60), (.10, -.47), (.35, -.27), (.56, -.07), (.71, .16), (.84, .38), (1, .70)]; inn = [(0, .50), (.11, .37), (.30, .29), (.52, .30), (.71, .39), (.84, .52), (1, .72)]
    def lp(P, t):
        for (a_, p), (b_, q) in zip(P, P[1:]):
            if t <= b_: return p + (q - p) * (t - a_) / (b_ - a_)
        return P[-1][1]
    T = [0, .03] + [i / K for i in range(1, K)] + [1]
    for t in T:
        A, B = lp(out, t) * L, lp(inn, t) * L; c, w = (A + B) / 2, (B - A) / 2; d = L * (.36 * (1 - t) ** .95 + .010); row = []
        for i in range(N):
            th = 2 * math.pi * i / N; g = 1 + ((.30 * (vn(i * 13.7 * .37, t * 2.2, seed) - .5) + .16 * (vn(i * 1.9, t * 9, seed + 1) - .5)) * (1 - t * .7)); u = (c + w * math.cos(th) * g) * dirx; v = d * math.sin(th) * g; row.append((x + ca * u - sa * v, y + sa * u + ca * v, h * t if t > 0 else -.05))
        V.append(row)
    for j in range(len(V) - 1):
        for i in range(N):
            t = T[j]; th = 2 * math.pi * (i + .5) / N; q = -math.cos(th); e = vn(i * .9, t * 5, seed + 4); g = q + .55 * (e - .5) > .05 + .25 * (t > .8); v_ = vn(i * .8 + 3 * t, t * 1.6, seed + 8); k = ('leaf4' if e > .42 else 'leaf3') if g else 'rock3' if v_ > .50 else 'rock2' if v_ > .30 else 'rock1'
            m.add(k, [V[j][i], V[j][(i + 1) % N], V[j + 1][(i + 1) % N], V[j + 1][i]], [(0, 1, 2, 3)])
            if g and t < .80 and r.random() < .62: p = V[j][i]; puff(m, r, p[0], p[1], p[2] - .004, r.uniform(.009, .017) * (1 - .55 * t), r.choice(('leaf2', 'leaf3', 'leaf4', 'leaf4', 'leaf5')))
    m.add('leaf4', V[-1], [tuple(range(N))])
HORN = [(.440, .595, .338, .31, 1, -.08), (.850, .285, .330, .30, -1, .10)]

# ── 村子 ─────────────────────────────────────────
HUT = [(.560, -.052, -24, .178, .114, 2), (.372, -.040, 5, .104, .074, 1), (.232, -.075, 18, .090, .068, 1), (.112, -.185, 40, .100, .072, 1), (.090, -.340, 64, .084, .064, 1), (.248, -.172, 16, .080, .062, 1), (.478, -.188, -14, .092, .068, 1),
       (.700, -.215, -42, .096, .070, 1), (.668, -.368, -66, .082, .062, 1), (.310, .088, 10, .080, .060, 1), (.758, -.040, -20, .088, .064, 1)]
def hut(m, r, x, y, deg, w, d, lv):
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); T = lambda u, v, z: (x + ca * u - sa * v, y + sa * u + ca * v, z); B = lambda k, u, v, z, W, D, H: m.box(k, *T(u, v, 0)[:2], z, W, D, H, a); p0 = .048; h = .034; f = -d / 2                      # 正面朝 -v
    for i in range(4 if w > .11 else 3):
        for v in (f - .020, 0, d / 2 - .008): B('wood2', (i / (3 if w > .11 else 2) - .5) * (w - .012), v, -.02, .0095, .0095, p0 + .02)
    B('wood1', 0, -.014, p0, w * 1.06, d + .034, .007); z = p0 + .007
    for l in range(lv):
        B('wood3', 0, .010, z, w * .94, d - .026, h); B('dark', -w * .04, f + .024, z, w * .74, .004, h * .92)                     # 屋身缩在后面，前面是黑的敞廊
        for i in range(int(w / .016)): r.random() < .55 and B('wood2', (i + .5) * .016 - w / 2 + .008, d / 2 - .0025, z, .007, .004, h)
        for u in (-w * .46, w * .46) + ((0,) if w > .11 else ()): B('wood1', u, f + .004, z, .008, .008, h)
        B('wood1', w * .02, f - .002, z + .011, w * .9, .004, .0045); r.random() < .8 and B(r.choice(('cloth', 'thatch3')), r.uniform(-.25, .25) * w, f + .001, z + .010, .018, .004, .013)
        B('wood2', w * r.choice((-.33, .33)), f + .012, z, w * .22, .016, h); z += h
        if l < lv - 1: B('wood1', 0, 0, z, w * 1.0, d + .006, .006); lean(m, r, T, w * .70, f - .034, f + .020, z - .004, z + .018, -w * .12, a); z += .006
    e, p, W = z - .004, math.tan(math.radians(25)) * (d / 2 + .014), w / 2 + .012; D = d / 2 + .014; n = max(6, round(2 * W / .0105)); k0 = 'thatch1'                                       # 屋顶：一条深一条浅的竖纹，檐口参差
    for i in range(n):
        u0, u1 = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n; k = r.choice(('thatch1', 'thatch1', 'thatch2', 'thatch3'))
        for q in (-1, 1): o = D + r.uniform(-.003, .005); ez = e - (o - D) * .4 + r.uniform(0, .0025); m.add(k, [T(u0, q * o, ez), T(u1, q * o, ez), T(u1, 0, e + p), T(u0, 0, e + p), T(u0, q * o, ez - .005), T(u1, q * o, ez - .005)], [(0, 1, 2, 3), (4, 5, 1, 0)])
    m.add('wood3', [T(-W + .014, -D + .02, e), T(-W + .014, D - .02, e), T(-W + .014, 0, e + p * .9), T(W - .014, -D + .02, e), T(W - .014, D - .02, e), T(W - .014, 0, e + p * .9)], [(0, 1, 2), (3, 4, 5)]); m.beam('thatch3', T(-W, 0, e + p - .001), T(W, 0, e + p - .001), .008, .004)
    s = w * r.choice((-.3, .3)); m.beam('wood1', T(s, f - .030, p0), T(s, f - .062, WZ), .020, .004)
def lean(m, r, T, w, v0, v1, z0, z1, u, a):
    n = max(4, round(w / .0105))
    for i in range(n): u0, u1 = u - w / 2 + w * i / n, u - w / 2 + w * (i + 1) / n; m.add(r.choice(('thatch1', 'thatch2', 'thatch3')), [T(u0, v0, z0), T(u1, v0, z0), T(u1, v1, z1), T(u0, v1, z1)], [(0, 1, 2, 3)])
def walk(m, p, q, z=.040, w=.017):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(L / .035)); m.beam('wood1', (*p, z), (*q, z), w, .005)
    for i in range(n + 1): t = i / n; m.box('wood2', p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, -.02, .008, .008, z + .02)
def boat(m, x, y, deg, L=.10, W=.019):
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a); n = 8; A, B, I = [], [], []
    for i in range(n + 1): t = i / n * 2 - 1; w = W / 2 * (1 - abs(t) ** 2.6) + .0012; z = WZ + .011 + .016 * abs(t) ** 3; u = t * L / 2; T = lambda v, z_: (x + ca * u - sa * v, y + sa * u + ca * v, z_); A.append(T(-w, z)); B.append(T(w, z)); I.append((T(-w * .7, WZ), T(w * .7, WZ), T(-w * .7, z - .005), T(w * .7, z - .005)))
    for i in range(n): m.add('wood2', [A[i], A[i + 1], I[i + 1][0], I[i][0], B[i], B[i + 1], I[i + 1][1], I[i][1]], [(3, 2, 1, 0), (4, 5, 6, 7)]); m.add('wood3', [I[i][2], I[i + 1][2], I[i + 1][3], I[i][3]], [(0, 1, 2, 3)]); m.add('wood1', [A[i], A[i + 1], I[i + 1][2], I[i][2], B[i], B[i + 1], I[i + 1][3], I[i][3]], [(0, 1, 2, 3), (7, 6, 5, 4)])
SCARP = [(-.45, -.23, .34, .12, .105, .9), (-.13, -.66, .26, -.22, .085, -1.2), (.83, -.50, .17, .35, .070, 1.5), (-.72, -.42, .20, .5, .080, 1.0)]      # x、y、长、朝向、高、弯多少
def scarp(x, y):
    """林子里的断坎把地面抬多高；还有离坎前面多近（正在坎前面时是 0～1）"""
    z, fr = 0, 0
    for a, b, L, g, h, c in SCARP:
        dx, dy = x - a, y - b
        if abs(dx) > .3 or abs(dy) > .3: continue
        u, v = dx * math.cos(g) + dy * math.sin(g), -dx * math.sin(g) + dy * math.cos(g); v -= c * u * u + .03 * (vn(u * 16, a * 9, 81) - .5); k = 1 - (2 * u / L) ** 2
        if k <= 0: continue
        if v > 0: z = max(z, h * k ** .6 * (1 - step(.03, .20, v)))
        elif v > -.10: fr = max(fr, k ** .5 * (1 + v / .10))
    return z, fr
def scarps(m, r):
    for a, b, L, g, h, c in SCARP:
        u = -L * .49
        while u < L * .49:
            w = r.choice((.008, .012, .018, .026)); q = u + w / 2; k = max(.05, 1 - (2 * q / L) ** 2) ** .6; v = c * q * q + .03 * (vn(q * 16, a * 9, 81) - .5) - r.uniform(-.004, .016); H = h * k * r.uniform(.72, 1.10) + FZ; P = lambda i, j: (a + i * math.cos(g) - j * math.sin(g), b + i * math.sin(g) + j * math.cos(g)); K = r.choice(('rock1', 'rock2', 'rock3', 'rock3')); hh = H * r.uniform(.35, .7)
            m.prism(K, [P(u, v + .03), P(u, v), P(q, v - .005), P(u + w, v + .001), P(u + w, v + .03)], -.02, H); m.prism('rock1' if K == 'rock2' else 'rock2', [P(u, v + .01), P(u, v - .007), P(q, v - .011), P(u + w, v - .006), P(u + w, v + .01)], -.02, hh)
            if r.random() < .3: puff(m, r, *P(q, v - .010), hh, r.uniform(.007, .012), r.choice(('leaf2', 'leaf3')))
            u += w
def village(m, r):
    for q in HUT: hut(m, r, *q)
    for p, q in (((.15, -.145), (.195, -.105)), ((.275, -.065), (.325, -.05)), ((.42, -.045), (.475, -.045)), ((.235, -.112), (.24, -.142)), ((.525, -.12), (.50, -.155)), ((.525, -.195), (.65, -.21)), ((.10, -.235), (.09, -.295)), ((.695, -.26), (.68, -.32)), ((.33, .05), (.35, .00)), ((.65, -.06), (.715, -.05))): walk(m, p, q)
    for i in range(7): m.box('wood1' if i % 3 else 'wood2', .385 + .013 * (i - 3), -.392 + .003 * (i % 2), .028, .0115, .056, .006, .06)      # 南岸的木码头
    for u in (-.04, 0, .04): m.box('wood2', .385 + u, -.368, -.02, .009, .009, .062)
    boat(m, .305, -.285, 20); boat(m, .425, -.332, -8, .092); boat(m, .570, -.290, 52, .085)
    for x, y in ((.36, -.235), (.36, -.13), (.545, -.33), (.18, -.255), (.225, -.31)): m.box('wood2', x, y, -.02, .008, .008, .066)
    for x, y, a, w, d in ((.840, -.120, -12, .082, .056), (.815, -.215, 10, .064, .048)):                                              # 林边两间铁皮棚
        b = math.radians(a); m.box('tin2', x, y, 0, w, d, .058, b); T = lambda u, v, z: (x + math.cos(b) * u - math.sin(b) * v, y + math.sin(b) * u + math.cos(b) * v, z)
        for i in range(8): u = -w / 2 - .006 + (w + .012) * i / 8; m.add('tin1' if i % 2 else 'tin2', [T(u, -d / 2 - .008, .056), T(u + (w + .012) / 8, -d / 2 - .008, .056), T(u + (w + .012) / 8, d / 2 + .008, .080), T(u, d / 2 + .008, .080)], [(0, 1, 2, 3)])

# ── 雨林 ─────────────────────────────────────────
_g = random.Random(5); GROVE = []
while len(GROVE) < 92:                                                                          # 林团的中心：x、y、色调、鼓多高
    _x, _y = _g.uniform(-1.25, 1.25), _g.uniform(-1.25, 1.2)
    if all((_x - a) ** 2 + (_y - b) ** 2 > .155 ** 2 for a, b, _, _ in GROVE) and math.hypot(_x, _y) < 1.3: GROVE.append((_x, _y, _g.choice((1.7, 2.2, 2.7, 3.1, 3.5, 4.0)), _g.uniform(.015, .075)))
_B = {}
for _q in GROVE:
    for _i in (-1, 0, 1):
        for _j in (-1, 0, 1): _B.setdefault((int(_q[0] // .3) + _i, int(_q[1] // .3) + _j), []).append(_q)
def grove(x, y):
    """林团：离团边多远（0 是黑沟）、色调、地面鼓起多高。团的边是云朵一样的弯"""
    u, v = x + .09 * (fb(x * 7, y * 7, 71) - .5), y + .09 * (fb(x * 7, y * 7, 74) - .5); D = sorted(((u - a) ** 2 + (v - b) ** 2, t, h) for a, b, t, h in _B.get((int(u // .3), int(v // .3)), GROVE))[:2]; e = math.sqrt(D[1][0]) - math.sqrt(D[0][0]); return e, D[0][1], D[0][2] * step(0, .11, e)
def lift(x, y, w):
    """林地鼓起来多高：水边、屋边、崖脚压平"""
    k = step(.02, .16, w) * step(.17, .32, math.hypot((x - .40) / 1.55, y + .18)) * step(.09, .18, math.hypot(x - .83, y + .165)) * step(.12, .24, math.hypot(x - .44, y - .60)) * step(.12, .24, math.hypot(x - .85, y - .285))
    if k <= 0: return 0
    k *= step(.05, .24, side(x, y)[0]); z, fr = scarp(x, y); return k * (z + grove(x, y)[2] * (1 - fr) * (.5 if z else 1))
def forest(m, r):
    G = {}
    def ok(x, y, R):
        i, j = int(x // .06), int(y // .06)
        return all((x - X) ** 2 + (y - Y) ** 2 > (.74 * (R + Q)) ** 2 for a in (-1, 0, 1, 2, -2) for b in (-1, 0, 1, 2, -2) for X, Y, Q in G.get((i + a, j + b), ()))
    put = lambda x, y, R: G.setdefault((int(x // .06), int(y // .06)), []).append((x, y, R))
    for t in range(9000):                                                                       # 崖顶
        s, d = r.uniform(.15, LEN), r.uniform(-.006, .62); D = tdepth(s)
        if d > D + .05: continue
        R = r.choice((.022, .028, .034, .040)) if d > .03 else r.uniform(.014, .024); x, y, nx, ny = arc(s); b = bulge(s); x -= nx * (d - (b if d < .05 else 0)); y -= ny * (d - (b if d < .05 else 0))
        if topw(s, max(0, d)) > -R * .75 or (d < .05 and gapf(s) < R * .8) or not ok(x, y, R): continue
        e, tn, _ = grove(x, y)
        if e < .012 and d > .05: R *= .6; tn -= 1
        put(x, y, R); X, Y = arc(s)[:2]; z = ztop(s) + .05 * (fb(X * 4 + d * 3, Y * 4 + d * 5, 8) - .4) * step(.05, .2, d) - step(D - .10, D + .14, d) * (ztop(s) + .30); tree(m, r, x, y, z - .012, R, R * r.uniform(1.1, 1.5), tn + .4)
    for t in range(17000):                                                                      # 碗里和外圈
        x, y = r.uniform(-1.2, 1.2), r.uniform(-1.2, .75); o = math.hypot(x, y) - rim(math.atan2(y, x))
        if o > .12 or (o > 0 and x < -.9): continue
        sd, s = side(x, y)
        if sd < .075: continue
        e, tn, _ = grove(x, y)
        if o > -.10 and e < .05 + o * .5: continue                                             # 外沿按林团散开，不切成圆边
        w = water(x, y)[0]; big = r.random() < .06; R = r.choice(((.018, .022, .026, .030), (.024, .030, .036, .042), (.032, .038, .046, .054))[int(tn * 7.3) % 3]) if not big else r.uniform(.036, .046); low = e < .016
        if .52 < x < 1 and .30 < y < .60: R = min(R, .024); big = False
        if low: R = min(R, .022); tn -= 1.1; big = False
        if w < .03 or sd < .11 + .05 * (gapf(s) < .02): R = min(R, .020); big = False
        if (lake(x, y) < .15 and y < -.28) or (w < .065 and -.10 < x < .24 and -.10 < y < .32): R = min(R, .019); big = False      # 水边靠观众这一侧压矮，水才露得出来
        if w < R * .72 or (lake(x, y) < .080 and y < -.28 and r.random() < .8): continue
        if any(math.hypot(x - hx, y - hy) < hw * .62 + R * .8 or (abs(x - hx - .02) < hw * .5 and -.16 < y - hy < 0 and R > .021) for hx, hy, _, hw, _, _ in HUT) or math.hypot((x - .83) / 1.1, y + .165) < .080 or (abs(x - .385) < .07 and abs(y + .40) < .05): continue
        if any(abs(x - hx + .04 * L * q) < L * .52 and -L * .34 < y - hy < L * .34 for hx, hy, h, L, q, a in HORN) or not ok(x, y, R): continue
        if scarp(x, y)[1] > .25 or (scarp(x, y)[1] > 0 and R > .024): continue
        put(x, y, R); h = R * r.uniform(1.4, 2.0) + (.030 if big else 0)
        if -.42 < x < .10 and pool(x, y) < .12 and y < .34: h *= .6; big = False                  # 潭南边的矮一点，别挡水
        z = FZ - .012 + lift(x, y, w) if o < -.08 else -.004
        if big: m.box('trunk', x, y, z, .007, .007, h * .8)
        tree(m, r, x, y, z, R, h, tn + (.9 if big else 0))

def build(m):
    r = random.Random(17); FEET.clear(); falls(m, r); floor(m); cliff(m, r); plateau(m)
    for x, y, h, L, q, a in HORN: horn(m, r, x, y, h, L, q, a, 71 + int(x * 10))
    village(m, r)
    for x, y, s, h in ((-.70, .12, .030, .21), (-.655, .175, .022, .16), (-.745, .065, .024, .15), (-.60, .215, .018, .12)):                  # 西头几根独立的石柱，顶上顶着草木
        for i in range(5): a = i * 1.257; m.prism(r.choice(('rock2', 'rock3', 'rock1')), poly(6, s * r.uniform(.5, .7), a, x + s * .5 * math.cos(a), y + s * .45 * math.sin(a)), -.03, h * r.uniform(.78, 1), .82)
        for i in range(5): a = i * 1.4; puff(m, r, x + s * .5 * math.cos(a), y + s * .5 * math.sin(a), h, s * r.uniform(.4, .6), r.choice(('leaf3', 'leaf4', 'leaf2')))
    for _ in range(26): a = r.uniform(0, 6.283); d = r.uniform(.9, 1.12); c, s = math.cos(.43), math.sin(.43); u, v = .205 * d * math.cos(a), .125 * d * math.sin(a); rock(m, r, -.175 + c * u - s * v, .385 + s * u + c * v, WZ, r.uniform(.008, .020), r.choice(('rock1', 'rock2', 'rock2', 'rock3')))
    scarps(m, r)
    forest(m, r)
    for _ in range(2600):
        s = r.uniform(.14, LEN); d = r.uniform(.0, tdepth(s) + .02); x, y, nx, ny = arc(s)
        if topw(s, d) > -.007: continue
        puff(m, r, x - nx * d, y - ny * d, ztop(s) + .05 * (fb(x * 4 + d * 3, y * 4 + d * 5, 8) - .4) * step(.05, .2, d) - step(tdepth(s) - .10, tdepth(s) + .14, d) * (ztop(s) + .30), r.uniform(.010, .017), r.choice(('leaf1', 'leaf2', 'leaf2', 'leaf3')))
    for _ in range(8000):                                                                       # 树缝里的矮灌木，盖住光秃的地
        x, y = r.uniform(-1.05, 1.05), r.uniform(-1.1, .72)
        if math.hypot(x, y) > rim(math.atan2(y, x)) - .05 or side(x, y)[0] < .05: continue
        w = water(x, y)[0]
        if w < .022 or any(math.hypot(x - q[0], y - q[1]) < q[3] * .62 for q in HUT) or math.hypot(x - .83, y + .165) < .06 or (abs(x - .385) < .06 and abs(y + .40) < .045): continue
        puff(m, r, x, y, FZ + lift(x, y, w), r.uniform(.011, .018), r.choice(('leaf1', 'leaf1', 'leaf2', 'leaf0')))
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('多的', set(m.d) - set(MAT), '没用的', set(MAT) - set(m.d), '最高', round(max(p[2] for v, f in m.d.values() for p in v), 3))

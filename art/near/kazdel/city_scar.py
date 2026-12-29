"""疤痕商场：一角断崖加一个石拱洞口，佣兵的地下市场藏在里面，地面上只看得见这个洞。照 references/near/kazdel/Avg_bg_bg_labentrance.png 搭（扁拱、浅灰旧石块、左边一堆浅色崩石、崖一级级往左降、洞前踩实的坡）；
崖的样子照 Avg_bg_bg_laccolith.png（平顶、直壁、竖沟、脚下碎石坡）。洞口在西南角朝西南；北、东、东南三面参差往下埋，接地形的断崖。没有炉火，靠朝天的面、朝东北的棱、壁上的竖沟读形。"""
from citykit import *
MAT = {'wall1': ('#4a332d', .95, 0), 'wall2': ('#64463b', .95, 0), 'wall3': ('#785546', .92, 0), 'wall4': ('#8f6955', .92, 0), 'rust': ('#7a4a30', .92, 0), 'crack': ('#1b1316', 1, 0), 'under': ('#231b1e', 1, 0),
       'top1': ('#6e341c', .92, 0), 'top2': ('#7c4527', .9, 0), 'top3': ('#592c1b', .95, 0), 'ash': ('#4a322c', .95, 0), 'ash2': ('#5c4137', .95, 0), 'edge': ('#915434', .85, 0), 'ledge': ('#7c4e35', .92, 0),
       'tal1': ('#523931', .95, 0), 'tal2': ('#6c4d3f', .95, 0), 'tal3': ('#8a644f', .92, 0), 'path1': ('#8a6a55', .95, 0), 'path2': ('#6f5142', .95, 0), 'path3': ('#a28168', .92, 0),
       'pale': ('#a98a70', .9, 0), 'palet': ('#c4a689', .88, 0), 'pale2': ('#93765f', .9, 0), 'paled': ('#6c5547', .95, 0), 'path4': ('#4c3730', .95, 0), 'hole': ('#0b0708', 1, 0), 'hole2': ('#191112', 1, 0),
       'em1': ('#e46e38', .9, 1.2), 'em2': ('#c4552a', .9, .50), 'em3': ('#94401f', .95, .22), 'em4': ('#5c2717', .95, .09), 'em5': ('#351812', 1, .03), 'black': ('#171017', .8, 0), 'blackt': ('#2b2229', .75, 0)}

# ── 噪声 ─────────────────────────────────────────
_h = random.Random(83); _T = [_h.random() for _ in range(4096)]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u *= u * (3 - 2 * u); v *= v * (3 - 2 * v); a = i * 73 + j * 179 + s * 911; T = _T
    return (T[a & 4095] * (1 - u) + T[(a + 73) & 4095] * u) * (1 - v) + (T[(a + 179) & 4095] * (1 - u) + T[(a + 252) & 4095] * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .6 + vn(x * 2.3, y * 2.3, s + 1) * .28 + vn(x * 5.1, y * 5.1, s + 2) * .12
hs = lambda i, s=0: _T[(i * 197 + s * 613 + 11) & 4095]
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def nz(a, b, c, d):
    """一个四边面朝上的程度"""
    u, v = [c[i] - a[i] for i in (0, 1, 2)], [d[i] - b[i] for i in (0, 1, 2)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); return n[2] / (math.sqrt(sum(q * q for q in n)) + 1e-12)

# ── 洞口：C 是洞口中点，T 顺着墙往东南，N 朝外（南偏西 40 度） ─────────
C = (-.30, -.20); _a = math.radians(40); N = (-math.sin(_a), -math.cos(_a)); T = (-N[1], N[0]); Z0 = .065; HW, SP, HH = .245, .135, .265          # 半宽、起拱高、拱顶高（都从洞口地面 Z0 算）
_r = HH - SP; RA = (HW * HW + _r * _r) / (2 * _r); ZC = Z0 + HH - RA; AM = math.asin(HW / RA); TOP = Z0 + HH + .075
W = lambda q, d, z: (C[0] + T[0] * q + N[0] * d, C[1] + T[1] * q + N[1] * d, z)                              # q 顺墙，d 往外
loc = lambda x, y: ((x - C[0]) * T[0] + (y - C[1]) * T[1], (x - C[0]) * N[0] + (y - C[1]) * N[1])
arch = lambda q: ZC + math.sqrt(max(0, RA * RA - q * q)) if abs(q) < HW else -1

def ln(x, s=0):
    """折线噪声：直来直去，出棱角"""
    i = math.floor(x); u = x - i; return hs(i, s) * (1 - u) + hs(i + 1, s) * u
def outline(P, ds, seed, amp, mouth):
    """控制点直线相连（不圆滑），等距取点，再推出豁口和凸角；洞口那一段保持平直"""
    n = len(P); D = [0]
    for i in range(n): D.append(D[-1] + math.dist(P[i], P[(i + 1) % n]))
    n = int(D[-1] / ds); O = []; j = 0
    for i in range(n):
        s = D[-1] * i / n
        while D[j + 1] < s: j += 1
        a, b = P[j], P[(j + 1) % len(P)]; t = (s - D[j]) / (D[j + 1] - D[j] + 1e-12); O.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    def nrm(O, w):
        R = []
        for i in range(n): a, b = O[i - w], O[(i + w) % n]; l = math.dist(a, b) or 1; R.append(((b[1] - a[1]) / l, -(b[0] - a[0]) / l))
        return R
    NN = nrm(O, 8); K = []; R = []; tot = D[-1]
    for i, ((x, y), (u, v)) in enumerate(zip(O, NN)):
        s = tot * i / n; k = 1
        if mouth: q, d = loc(x, y); k = 1 - (1 - sm(.26, .36, abs(q))) * (1 - sm(.06, .2, abs(d)))
        w = min(1, min(s, tot - s) / .12); e = (ln(s * 3.6, seed) - .5) * 1.0 + (ln(s * 10, seed + 1) - .5) * .34; o = amp * e * k * w; R.append((x + u * o, y + v * o)); K.append((s, k))
    return [(x, y, u, v, s, k) for (x, y), (u, v), (s, k) in zip(R, nrm(R, 4), K)]
def span(P, y):
    """横着切一刀，得到在多边形里面的几段"""
    X = []; n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        if (y1 > y) != (y2 > y): X.append(x1 + (x2 - x1) * (y - y1) / (y2 - y1))
    X.sort(); return list(zip(X[::2], X[1::2]))

LEDGE = (.185, .345)                                                                                              # 横的岩层线，全崖通着
def ground(x, y, seed, ash):
    """崖顶一处的颜色：落灰里露出一道道铁锈，都顺着东西向拖长"""
    w = fb(x * 1.7 + 9, y * 5.6, seed + 30); q = fb(x * 3.0 + 3, y * 9.5, seed + 31); return ('ash2' if q > .56 else 'ash') if w < ash else 'top2' if q > .60 else 'top3' if q < .43 else 'top1'
def mesa(m, P, z1, seed, amp=.10, tal=.10, mouth=False, ds=.0115, zb=0, dz=.0125, notch=.5, cap=.035, ash=.52, chute=(), ledge=1.0, off=1.0):
    """一块平顶直壁的崖：壁上宽窄不一的岩柱夹着竖沟，两条横的岩层台，几处塌成碎石坡（chute：x、y、宽），脚下碎石坡；顶是平的，边上有豁口"""
    O = outline(P, ds, seed, amp, mouth); n = len(O)
    def top(x, y): return z1 + (vn(x * 3.3, y * 3.3, seed + 3) - .5) * .022 + (vn(x * 15, y * 15, seed + 4) - .5) * .006
    CH = [max([0] + [math.exp(-(math.hypot(p[0] - a, p[1] - b) / w) ** 4) for a, b, w in chute]) for p in O]
    ZT = [top(x, y) - (.6 * notch * .12 * max(0, hs(int(s * 5.5), seed + 5) - .62) / .38 + .012 * hs(int(s * 17), seed + 6)) * (k if mouth else 1) - .05 * c for (x, y, u, v, s, k), c in zip(O, CH)]
    rows = max(3, int((z1 - zb) / dz)); V = [-3., -2., -1.] + [i / rows for i in range(rows + 1)]; G = []; GR = []; FT = []; COL = []; b = 0; bs = []                        # 岩柱：宽窄差得多
    while b < O[-1][4] + .3: bs.append(b); b += .026 + .12 * hs(len(bs), seed + 40) ** 2.2
    j = 0
    for x, y, u, w, s, k in O:
        while bs[j + 1] < s: j += 1
        COL.append((j, (s - bs[j]) / (bs[j + 1] - bs[j]), bs[j + 1] - bs[j]))
    NEAR = [sm(.30, .75, math.hypot(p[0] - C[0], p[1] - C[1])) for p in O]                                  # 洞口附近碎石坡收窄，让出坡道
    for v in V:
        row = []; gr = []
        for i_, ((x, y, u, w, s, k), zt, (c, f, wd), ch) in enumerate(zip(O, ZT, COL, CH)):
            z = zb + (zt - zb) * v if v >= 0 else .1 * v; up = zt - z; wv = .03 * (vn(s * 1.5, 0, seed + 8) - .5); e = min(f, 1 - f) * wd; jn = c + (f > .5); g = (1 - min(1, e / .012)) * (hs(jn, seed + 41) > .5) * (.45 + .55 * sm(0, .05, up))
            o = off * .046 * (hs(c, seed + 43) - .5) - .042 * g + .10 * up
            if hs(c, seed + 45) > .66 and wd < .13 and z < zb + (zt - zb) * (.45 + .45 * hs(c, seed + 42)): o += .026                              # 断在半腰的岩柱
            for i, L in enumerate(LEDGE):
                L += wv
                if zb < L - .05 and L < z1 - .06: lw = ledge * .085 * max(0, vn(s * 3.7 + 7 * i, i, seed + 46) - .40) / .6; o += lw * (z < L) - .010 * (0 < z - L < .022)
            o += (.008 if up < cap else -.006 if up < cap + .018 else 0) + .007 * (vn(s * 55, z * 40, seed) - .5)
            th = tal * (.10 + 1.0 * vn(s * 2.7, 0, seed + 12) ** 1.4 + .65 * ln(s * 9, seed + 14) + .5 * g + .3 * hs(c, seed + 44)); q = zb + th - z; t = min(max(0, q), th) * 1.3 + max(0, -z) * .25 + (.012 * (vn(s * 40, z * 40, seed + 13) - .5) if q > 0 else 0)
            if ch > .02: o = o * (1 - ch) + ch * (.95 * min(up, zt - zb + .03) * (1 - .25 * vn(s * 9, z * 9, seed + 47)) + .035 * (vn(s * 24, z * 24, seed + 48) - .5)); t *= 1 - ch
            if mouth: t *= .55 + .45 * NEAR[i_]
            if mouth: hang = ln(s * 4.3, 19); kk = k if z < TOP + .012 - .050 * max(0, hang - .35) else 1; o = o * kk + .058 * (hang - .25) * (1 - k) * (kk == 1); t *= k
            o += t; (q > .004 or ch > .5) and v >= 0 and FT.append((x + u * o, y + w * o, z, s, k)); row.append((x + u * o, y + w * o, z)); gr.append((g, q, ch))
        G.append(row); GR.append(gr)
    for r in range(len(V) - 1):
        for i in range(n):
            j = (i + 1) % n; a, b, cc, d = G[r][i], G[r][j], G[r + 1][j], G[r + 1][i]
            if mouth:
                q, e = loc((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); z = (a[2] + d[2]) / 2
                if abs(e) < .10 and abs(q) < HW + .02 and z < (arch(max(-HW + .001, min(HW - .001, q)))) + .02: continue
            up = nz(a, b, cc, d); g, q, ch = GR[r][i]; s = O[i][4]; w = vn(s * 8, a[2] * 5, seed + 20); c = COL[i][0]
            k = ('tal3' if w > .66 else 'tal2' if w > .34 else 'tal1') if q > .004 or ch > .45 else ('ledge' if w > .60 else 'ash2' if w > .4 else 'ash') if up > .55 else 'crack' if g > .5 else 'under' if up < -.3 else 'rust' if .72 < w and hs(c, seed + 9) > .5 else ('wall1', 'wall2', 'wall3', 'wall3', 'wall4', 'wall2')[int((hs(c, seed + 1) * .62 + w * .38) * 6)]
            m.add(k, [a, b, cc, d], [(0, 1, 2, 3)])
    E = [[(p[0] - q[2] * t, p[1] - q[3] * t, (p[2] if not t else top(p[0], p[1]) + .002)) for p, q in zip(G[-1], O)] for t in (0, .011, .034)]                                              # 崖顶的边：只有朝太阳的和零星几段是亮的
    for r in (0, 1):
        for i in range(n):
            j = (i + 1) % n; a, b, cc, d = E[r][i], E[r][j], E[r + 1][j], E[r + 1][i]; s = O[i][4]
            if nz(a, b, cc, d) < (.25 if r else 0): continue                                                        # 拐角处翻过去的碎片不要
            m.add('wall3' if nz(a, b, cc, d) < .55 else 'edge' if r == 0 and hs(int(s * 11), seed + 7) > (.15 if O[i][2] * .34 + O[i][3] * .94 > .25 else .70) else ground(a[0], a[1], seed, ash), [a, b, cc, d], [(0, 1, 2, 3)])
    I = [p[:2] for p in E[1]]; gx = .0155; x0, x1, y0, y1 = min(p[0] for p in I), max(p[0] for p in I), min(p[1] for p in I), max(p[1] for p in I); nx, ny = int((x1 - x0) / gx) + 2, int((y1 - y0) / gx) + 2; pt = {}
    def gp(i, j):
        if (i, j) not in pt: x, y = x0 + (i + .7 * (hs(i * 131 + j * 17, seed) - .5)) * gx, y0 + (j + .7 * (hs(i * 37 + j * 113, seed + 1) - .5)) * gx; pt[i, j] = (x, y, top(x, y))
        return pt[i, j]
    for j in range(ny):
        for a, b in span(I, y0 + (j + .5) * gx):
            for i in range(max(0, int((a - x0) / gx)), int((b - x0) / gx) + 1): q = [gp(i, j), gp(i + 1, j), gp(i + 1, j + 1), gp(i, j + 1)]; m.add(ground(*q[0][:2], seed, ash), q, [(0, 1, 2, 3)])
    return O, top, FT

# ── 石头 ─────────────────────────────────────────
def rock(m, r, x, y, z, s, k=('tal2', 'tal3', 'tal1'), h=.8, a=None, sq=.8):
    """一块崩下来的石头：棱不等分，顶面斜着，朝天的面浅一档"""
    n = r.choice((4, 5, 5, 6)); a = r.uniform(0, 6.28) if a is None else a; H = s * h * r.uniform(.75, 1.25); tx, ty = r.uniform(-.35, .35), r.uniform(-.35, .35); g = [r.uniform(.5, 1.6) for _ in range(n)]; t = 0; A = []; ca, sa = math.cos(a), math.sin(a); L = []; ox, oy = r.uniform(-.2, .2) * s, r.uniform(-.2, .2) * s
    for q in g: A.append(t * 2 * math.pi / sum(g)); t += q
    q = [r.uniform(.8, 1.12) for _ in range(n)]
    for zz, f in ((-.5 * s, .92), (H * .5, 1.0), (H, .70)):
        ring = []
        for i in range(n): u, v = s * f * q[i] * math.cos(A[i]) + (ox if zz == H else 0), s * f * q[i] * sq * math.sin(A[i]) + (oy if zz == H else 0); ring.append((x + ca * u - sa * v, y + sa * u + ca * v, z + zz + (tx * u + ty * v if zz > 0 else 0)))
        L.append(ring)
    for i in range(n): j = (i + 1) % n; m.add(k[0] if r.random() < .6 else k[2], [L[0][i], L[0][j], L[1][j], L[1][i]], [(0, 1, 2, 3)]); m.add(k[1] if r.random() < .5 else k[0], [L[1][i], L[1][j], L[2][j], L[2][i]], [(0, 1, 2, 3)])
    m.add(k[1], L[2], [tuple(range(n))])
def slab(m, r, x, y, z, w, d, h, a, tip, k):
    """斜靠着的大岩板：a 是往哪边倒，tip 是离竖直多少"""
    ca, sa = math.cos(a), math.sin(a); pts = []
    for zz, f in ((0, 1.0), (h * .7, .86), (h, .5)):
        for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)): u = u * f + r.uniform(-.08, .08) * w; v2 = v * f - zz * math.sin(tip); pts.append((x - sa * u + ca * v2, y + ca * u + sa * v2, z + zz * math.cos(tip) + (v * math.sin(tip) if zz else -.1)))
    m.add(k[0], pts, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]); m.add(k[1], pts, [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)] + [(8, 9, 10, 11)])
def spike(m, x, y, z, a, tilt, h, w):
    """源石刺：扁的黑刀片，根粗尖细"""
    dx, dy = math.cos(a), math.sin(a); st, ct = math.sin(tilt), math.cos(tilt); P = []
    for t, f in ((-.15, 1.0), (.45, .72), (.80, .36)):
        cx, cy, cz = x + dx * h * t * st, y + dy * h * t * st, z + h * t * ct
        for u, v in ((-1, 0), (0, -.42), (1, 0), (0, .42)): P.append((cx - dy * u * w * f + dx * v * w * f, cy + dx * u * w * f + dy * v * w * f, cz + (.12 * u) * w))
    P.append((x + dx * h * st - dy * w * .2, y + dy * h * st + dx * w * .2, z + h * ct))
    for j in (0, 4):
        for i in range(4): m.add('blackt' if i in (2, 3) else 'black', [P[j + i], P[j + (i + 1) % 4], P[j + 4 + (i + 1) % 4], P[j + 4 + i]], [(0, 1, 2, 3)])
    for i in range(4): m.add('blackt' if i in (2, 3) else 'black', [P[8 + i], P[8 + (i + 1) % 4], P[12]], [(0, 1, 2)])

# ── 石拱和洞 ─────────────────────────────────────
def block(m, Q, d0, d1, k='pale', kt='palet'):
    """正面看是多边形 Q（q,z，逆时针）的一块砌石，从墙里 d0 伸到墙外 d1；朝上的边浅一档"""
    n = len(Q); A, B = [W(q, d0, z) for q, z in Q], [W(q, d1, z) for q, z in Q]; m.add(k, B, [tuple(range(n))])
    for i in range(n): j = (i + 1) % n; m.add(kt if Q[j][0] < Q[i][0] - .4 * abs(Q[j][1] - Q[i][1]) else k, [B[i], A[i], A[j], B[j]], [(0, 1, 2, 3)])
def portal(m, r):
    n = 7; A = [-AM + 2 * AM * i / n + (r.uniform(-.035, .035) if 0 < i < n else 0) for i in range(n + 1)]; pt = lambda a, R: (R * math.sin(a), ZC + R * math.cos(a)); jt = [r.uniform(-.007, .009) for _ in range(n)]
    for i in range(n):                                                                                          # 楔形石：里边顺着拱，外边是平的；左边和中间各裂一道
        g, h = (.012 if i in (2, 5) else .004), (.012 if i in (1, 4) else .004); a, b = A[i] + g, A[i + 1] - h; sag = -.011 if i == 4 else 0; p0, p1 = pt(a, RA), pt(b, RA); up = TOP + jt[i] - (.016 if i > 4 else 0)
        q0, q1 = p0[0] + (up - p0[1]) * math.tan(a) * .30, p1[0] + (up - p1[1]) * math.tan(b) * .30; block(m, [(p0[0], p0[1] + sag), (p1[0], p1[1] + sag), (q1, up + sag + r.uniform(-.004, .004)), (q0, up + sag)], -.07, r.uniform(.028, .050), 'pale' if i % 3 else 'pale2')
    for s in (-1, 1):                                                                                           # 两边的石墩，三四层，外沿不齐；左边一直砌到顶，右边埋进崖里
        z = Z0 - .12; i = 0; zt = Z0 + SP
        while z < zt - .012:
            h = min(r.uniform(.050, .078), zt + .002 - z) if i else .13; w = r.uniform(.075, .120) if s < 0 else r.uniform(.05, .08); q = (-HW - w, -HW + r.uniform(-.004, .006)) if s < 0 else (HW - r.uniform(-.004, .006), HW + w); block(m, [(q[0], z), (q[1], z), (q[1], z + h - .006), (q[0], z + h - .006)], -.09, r.uniform(.030, .062), 'pale' if i % 2 else 'pale2'); z += h; i += 1
    for q0, q1, z0, z1, d in ((-.352, -.268, SP + .004, SP + .076, .052), (-.340, -.290, SP + .082, SP + .142, .038), (-.372, -.306, SP + .148, HH + .064, .046)): block(m, [(q0, Z0 + z0), (q1, Z0 + z0), (q1 - .018, Z0 + z1), (q0 + .006, Z0 + z1)], -.05, d, 'pale2' if z0 < SP + .05 else 'pale')
    for P in (((-.150, TOP), (-.142, TOP - .030), (-.158, TOP - .052), (-.146, TOP - .085)), ((.118, TOP - .012), (.108, TOP - .040), (.124, TOP - .070))):                                                   # 石头上裂开的两道
        for (q0, z0), (q1, z1) in zip(P, P[1:]): m.add('hole', [W(q0 - .004, .053, z0), W(q1 - .004, .053, z1), W(q1 + .004, .053, z1), W(q0 + .004, .053, z0)], [(0, 1, 2, 3)])
    zz = [Z0 - .02] + [Z0 + SP * f for f in (.35, .7)]; S = [(-HW - .012, z) for z in zz] + [(p[0] * 1.03, p[1] + .012) for p in (pt(-AM + 2 * AM * i / 14, RA) for i in range(15))] + [(HW + .012, z) for z in zz[::-1]]; D = [-.03, -.09, -.15, -.22, -.30, -.42]      # 洞壁
    for j in range(len(D) - 1):
        for i in range(len(S) - 1): m.add('hole', [W(S[i][0], D[j], S[i][1]), W(S[i + 1][0], D[j], S[i + 1][1]), W(S[i + 1][0], D[j + 1], S[i + 1][1]), W(S[i][0], D[j + 1], S[i][1])], [(0, 1, 2, 3)])
    m.add('hole', [W(q, D[-1], z) for q, z in S], [tuple(range(len(S)))]); f = (-HW + .03, -.145, Z0 + .02); lv = lambda e: 'em2' if e < .032 else 'em3' if e < .056 else 'em4' if e < .095 else 'em5' if e < .15 else 'hole'
    for j in range(16):                                                                                         # 左边洞壁
        for i in range(9): d, z = -.03 - .0165 * j, Z0 + .0155 * i; e = math.dist((-HW, d, z), f) * (.8 + .5 * vn(j * .5, i * .5, 60)); k = lv(e); k != 'hole' and m.add(k, [W(-HW + .003, d, z), W(-HW + .003, d - .0165, z), W(-HW + .003, d - .0165, z + .0155), W(-HW + .003, d, z + .0155)], [(0, 1, 2, 3)])
    for j in range(20):                                                                                         # 洞底
        for i in range(32): q, d = -HW - .02 + (2 * HW + .04) * i / 32, .02 - .0215 * j; e = math.dist((q, d, Z0), f) * (.9 + .6 * vn(i * .5, j * .5, 61)) * 1.25; k = 'hole2' if d > -.005 else lv(e); w = (2 * HW + .04) / 32; m.add(k, [W(q, d, Z0), W(q + w, d, Z0), W(q + w, d - .0215, Z0), W(q, d - .0215, Z0)], [(0, 1, 2, 3)])
    for q, d, w, h in ((-HW + .030, -.145, .020, .032), (-HW + .050, -.138, .013, .018)): x, y, _ = W(q, d, 0); m.box('em1', x, y, Z0, w, w, h, .7, .35)

def apron(m, r):
    """洞前踩实的缓坡：往西南铺开，边缘化进平地"""
    nq, nd = 64, 62; G = []
    for j in range(nd + 1):
        d = -.02 + .74 * j / nd; row = []
        for i in range(nq + 1): u = i / nq * 2 - 1; q = u * (.30 + .42 * d) - .10 * d; e = abs(u) ** 2.2; z = Z0 * (1 - sm(-.05, .62, d)) + .012 * (vn(q * 9, d * 22, 40) - .5) * min(1, d * 6 + .1) - .075 * sm(.55, 1.0, abs(u) + .30 * (vn(d * 9, u * 2, 41) - .5) + .75 * (vn(d * 3.3 + 4, (u > 0) * 5, 45) - .5) * sm(.1, .4, d)) * (1 - .6 * (1 - sm(0, .1, d))) - .06 * sm(.45, .74, d + .16 * (vn(q * 8, 1, 42) - .5)); row.append(W(q, d, z))
        G.append(row)
    for j in range(nd):
        for i in range(nq): w = fb(i * .10 + j * .03, j * .34, 43) - .42 * sm(.15, 1.0, j / nd + .35 * abs(i / nq * 2 - 1) ** 2); m.add('path3' if w > .50 else 'path1' if w > .36 else 'path2' if w > .20 else 'path4', [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]], [(3, 2, 1, 0)])

def build(m):
    r = random.Random(29); P = lambda q, d: W(q, d, 0)[:2]
    main = [P(-.40, 0), P(.32, 0), P(.37, .10), (.05, -.54), (.12, -.67), (.27, -.62), (.33, -.44), (.47, -.40), (.56, -.52), (.58, -.70), (.74, -.66), (.80, -.44), (.94, -.36), (1.04, -.16), (.94, .04), (.88, .20), (1.04, .44), (.84, .72), (.60, .74), (.40, .96), (.06, .84), (-.14, .95), (-.36, .78), (-.42, .52), (-.60, .44), (-.52, .22), (-.64, .12)]
    O, t1, F1 = mesa(m, main, .490, 3, mouth=True, amp=.13, tal=.085, chute=((.41, -.41, .085), (.88, -.40, .07), (-.50, .30, .07), (.95, .24, .08)))
    O2, t2, _ = mesa(m, [(.10, -.20), (.16, -.42), (.30, -.34), (.44, -.26), (.56, -.34), (.68, -.54), (.76, -.34), (.94, -.20), (.90, .04), (.80, .20), (.94, .44), (.78, .62), (.54, .66), (.44, .50), (.30, .44), (.26, .20), (.14, .12), (.20, -.02)], .585, 11, amp=.10, tal=.03, zb=.46, notch=.2, chute=((.12, -.26, .09), (.30, .40, .07)))
    _, t5, _ = mesa(m, [(-.38, .40), (-.20, .33), (-.06, .42), (.08, .34), (.20, .46), (.34, .60), (.34, .84), (.06, .78), (-.14, .86), (-.32, .72)], .525, 41, amp=.09, tal=.012, zb=.48, notch=.1)
    _, t6, _ = mesa(m, [(.48, .18), (.60, .02), (.74, .10), (.86, .02), (.80, .22), (.90, .42), (.74, .57), (.56, .60), (.50, .46), (.56, .32)], .618, 47, amp=.08, tal=.012, zb=.575, notch=.1)
    _, t3, F3 = mesa(m, [(-.40, .16), (-.38, .56), (-.52, .74), (-.74, .60), (-.76, .44), (-.84, .34), (-.70, .18), (-.58, .14)], .32, 23, amp=.10, tal=.08, notch=.2, chute=((-.80, .40, .08),))                              # 往左一级级降下去
    _, t4, _ = mesa(m, [(-.70, .24), (-.68, .56), (-.86, .70), (-1.00, .54), (-1.10, .44), (-.92, .26)], .175, 31, amp=.08, tal=.06, notch=.1, chute=((-1.05, .44, .07),))
    for t, pts in ((t1, ((.04, .02), (-.34, .26), (.02, .27))), (t2, ((.60, -.36), (.48, .06), (.80, -.12))), (t3, ((-.60, .38),))):                                  # 崖顶零星的落石
        for x, y in pts:
            for i in range(r.randint(3, 6)): a, b = x + r.uniform(-.05, .05), y + r.uniform(-.03, .03); rock(m, r, a, b, t(a, b), (.024, .015, .010, .009, .012, .008)[i], ('tal2', 'tal3', 'tal1'), .45)
    portal(m, r); apron(m, r)
    for q, g in ((-.30, .050), (-.215, .030), (.02, .034), (.06, .022), (.145, .046), (.20, .030), (.27, .052)): x, y, _ = W(q, .012, 0); rock(m, r, x, y, TOP - .002, g, ('wall3', 'wall4', 'wall2') if g < .05 else ('pale2', 'pale', 'paled'), .7)          # 从崖上掉下来、搁在拱顶上的石头
    for i in range(72):                                                                                         # 洞左边崩落的一堆浅色大石块：靠墙高，往外低
        u, v = r.random() ** 1.3, r.random(); big = i < 18; v = v * .55 if big else v; q = -.40 - .26 * u + .05 * v; d = .0 + .30 * v * (1 - .3 * u); s = (.096 if big else .052 if i < 40 else .026) * r.uniform(.8, 1.2); h = .30 * (1 - v) ** 1.2 * (1 - .65 * u); x, y, _ = W(q, d, 0); rock(m, r, x, y, h * (.7 if big else 1) - .01, s, ('pale', 'palet', 'pale2') if r.random() < .75 else ('paled', 'pale', 'paled'), .85)
    for q, d, z, g in ((.33, .075, .10, .100), (.40, .150, .05, .110), (.31, .165, .00, .075), (.46, .235, .00, .085), (.385, .055, .22, .070)): x, y, _ = W(q, d, 0); rock(m, r, x, y, z, g, ('wall3', 'tal3', 'wall2'), .9)       # 右边崩下来的大块，压住右边石墩
    for i in range(30): v = r.random(); u = r.random(); q = .27 + .22 * u; d = .03 + .30 * v; x, y, _ = W(q, d, 0); rock(m, r, x, y, .02 + .17 * (1 - v) ** 1.3 * (.4 + .6 * u), (.066 if i < 7 else .038 if i < 18 else .022) * r.uniform(.8, 1.2), ('wall3', 'tal3', 'wall4') if r.random() < .7 else ('tal1', 'tal2', 'wall2'), .8)
    FT = [p for p in F1 + F3 if p[1] < .35 and p[4] > .6 and math.hypot(p[0], p[1]) < 1.10]
    for i in range(620):                                                                                        # 碎石坡上的石头，大小三档，越往下越大
        x, y, z, s, k = FT[r.randrange(len(FT))]; b = r.random(); g = r.uniform(.8, 1.3) * (.036 if b < .05 and z < .05 else .021 if b < .28 else .011); rock(m, r, x + r.uniform(-.02, .02), y + r.uniform(-.02, .02), z - g * .1, g, ('tal2', 'tal3', 'tal1') if r.random() < .6 else ('wall2', 'wall4', 'tal1'), .75)
    for i in range(70): x, y, z, s, k = FT[r.randrange(len(FT))]; e = r.uniform(.04, .16); l = math.hypot(x - .25, y - .1); rock(m, r, x + (x - .25) / l * e, y + (y - .1) / l * e, .0, r.choice((.010, .012, .018, .026)), ('tal2', 'tal3', 'tal1'), .7)          # 滚远的
    for i in range(26): q, d = r.uniform(-.42, .42), r.uniform(.12, .62); x, y, _ = W(q, d, 0); abs(q) > .16 and rock(m, r, x, y, .03 * (1 - d), r.choice((.010, .014, .022)), ('paled', 'pale', 'paled') if q < 0 else ('tal2', 'tal3', 'tal1'), .7)
    spike(m, -.30, .60, .48, math.radians(165), .70, .22, .028); spike(m, .80, -.10, .58, math.radians(20), .80, .17, .022)
    for v, _ in m.d.values(): v[:] = [(x * .90, y * .90 - .02, z) for x, y, z in v]                                 # 平面整体收一成，落进半径 1 里；洞口宽 0.44

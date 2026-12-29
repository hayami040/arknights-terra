"""舒巴特-阿尔萨兰：绿洲营地。照 references/near/sargon/Avg_bg_47_g30_oasis2.png 搭：有屋脊的白色大帐篷、贴着它的高棕榈、后面的青水和一圈小帐篷、贴地的草；水岸看 Avg_bg_35_g16_desertoasis.png。
沙是主笔的地形，这里只铺水、湿沙岸、草、帐篷、棕榈和零碎。地形在 z=0 正好是平的，水面要略高于它（.004）才看得见，靠一圈隆起的湿沙岸兜住。材质名带“·”的是同一种布的背光面，由 cool 换上去。"""
from citykit import *
MAT = {'cloth': ('#cfc3b3', .85, 0), 'cloth2': ('#bfb3a3', .85, 0), 'white': ('#d8cbb9', .85, 0), 'back': ('#8d8478', .9, 0), 'cloth·': ('#d2cec7', .9, 0), 'cloth2·': ('#bdb8b0', .9, 0), 'white·': ('#dedad4', .9, 0), 'stripe': ('#7d6f60', .9, 0), 'dark': ('#1d1512', .95, 0), 'under': ('#3d2a24', .95, 0), 'green': ('#3f8f7a', .8, 0), 'orange': ('#d98a3a', .8, 0),
       'pole': ('#6e543c', .8, 0), 'crate': ('#7a5c40', .85, 0), 'crated': ('#4f3a2a', .9, 0), 'yellow': ('#d9a22e', .85, 0), 'red': ('#8a3f27', .85, 0),
       'trunk': ('#8d7a62', .9, 0), 'trunkd': ('#5b4a38', .9, 0), 'palm': ('#4f6e40', .75, 0), 'palm2': ('#39583a', .75, 0), 'palml': ('#748b4a', .75, 0), 'dry': ('#9a8748', .8, 0),
       'leaf': ('#4d7a48', .85, 0), 'leaf2': ('#3b6248', .85, 0), 'leafl': ('#6a8f4e', .85, 0), 'leafd': ('#202b1d', .95, 0), 'grass': ('#6f7643', .95, 0), 'grass2': ('#5a7442', .95, 0), 'grassd': ('#4a603b', .95, 0), 'grassy': ('#948c58', .95, 0),
       'shal': ('#58ab9e', .6, 0), 'mid': ('#2c8986', .6, 0), 'deep': ('#1f696d', .6, 0), 'refl': ('#1d5249', .6, 0), 'rip': ('#277a7a', .6, 0), 'wet': ('#9c7a60', .95, 0), 'wet2': ('#b3927a', .95, 0), 'rock': ('#b4917a', .9, 0), 'rockd': ('#8a6a55', .9, 0)}

# ── 噪声和曲线 ───────────────────────────────────
_h = random.Random(47); _T = [_h.random() for _ in range(4096)]
def _l(i, j, s): return _T[(i * 73 + j * 179 + s * 911) & 4095]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (_l(i, j, s) * (1 - u) + _l(i + 1, j, s) * u) * (1 - v) + (_l(i, j + 1, s) * (1 - u) + _l(i + 1, j + 1, s) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .55 + vn(x * 2.1, y * 2.1, s + 1) * .3 + vn(x * 4.3, y * 4.3, s + 2) * .15
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
def spline(P, n):
    """闭合的圆滑曲线"""
    o = []; N = len(P)
    for i in range(N):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o

# ── 水潭 ─────────────────────────────────────────
POND = spline([(-.205, .095), (-.180, .030), (-.110, -.028), (-.045, -.040), (.010, -.070), (.090, -.082), (.170, -.052), (.235, -.050), (.310, -.022), (.380, .035), (.405, .100), (.370, .165), (.318, .182), (.266, .158), (.222, .168), (.190, .208), (.140, .235), (.060, .240), (-.010, .262), (-.075, .238), (-.150, .205), (-.192, .160)], 5)
def shore(x, y):
    """到水岸的距离，水里是负的；离得远就不细算"""
    if not (-.55 < x < .75 and -.42 < y < .62): return .5
    b = 9
    for i in range(len(POND)): (x1, y1), (x2, y2) = POND[i - 1], POND[i]; dx, dy = x2 - x1, y2 - y1; t = clamp(((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy + 1e-12)); b = min(b, (x - x1 - dx * t) ** 2 + (y - y1 - dy * t) ** 2)
    return math.sqrt(b) * (-1 if inside((x, y), POND) else 1)
def layers(m, L, X0, Y0, st, z):
    """L 是 [(材质, 数表)…]，后面的盖住前面的；在同一个平面上把每格切开，不叠片，边上不留影子"""
    def cut(P, q):
        A, B = [], []
        for u, v in zip(P, P[1:] + P[:1]):
            (A if u[2][q] > 0 else B).append(u)
            if (u[2][q] > 0) != (v[2][q] > 0): t = u[2][q] / (u[2][q] - v[2][q]); w = (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t, [a + (b - a) * t for a, b in zip(u[2], v[2])]); A.append(w); B.append(w)
        return A, B
    for j in range(len(L[0][1]) - 1):
        for i in range(len(L[0][1][0]) - 1):
            P = [(X0 + a * st, Y0 + b * st, [F[b][a] for _, F in L]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; P = [cut(P, 0)[0]] if max(p[2][0] for p in P) > 0 else []
            for q in range(len(L) - 1, -1, -1):
                N = []
                for p in P:
                    A, B = cut(p, q); len(A) > 2 and m.add(L[q][0], [(x, y, z) for x, y, _ in A], [tuple(range(len(A)))]); len(B) > 2 and N.append(B)
                P = N
def field(m, kf, F, X0, Y0, st, zf):
    """F 是一张数表，大于 0 的地方铺成一片，边缘是顺的"""
    for j in range(len(F) - 1):
        for i in range(len(F[0]) - 1):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; v = [F[b][a] for a, b in c]
            if max(v) <= 0: continue
            P = []
            for q in range(4):
                (a, b), (c2, d), p, n = c[q], c[(q + 1) % 4], v[q], v[(q + 1) % 4]
                if p > 0: P.append((a, b, p))
                if (p > 0) != (n > 0): t = p / (p - n); P.append((a + (c2 - a) * t, b + (d - b) * t, 0))
            if len(P) > 2: m.add(kf(X0 + (i + .5) * st, Y0 + (j + .5) * st), [(X0 + a * st, Y0 + b * st, zf(p)) for a, b, p in P], [tuple(range(len(P)))])
def pond(m, r):
    st = .010; X0, Y0 = -.26, -.13; nx, ny = 70, 46; D = [[shore(X0 + i * st, Y0 + j * st) for i in range(nx)] for j in range(ny)]; n = lambda i, j, s, f=9: fb((X0 + i * st) * f, (Y0 + j * st) * f * 1.8, s) - .5
    G = lambda f: [[f(i, j, X0 + i * st, Y0 + j * st, D[j][i]) for i in range(nx)] for j in range(ny)]; W = []; put = lambda k, f: W.append((k, G(f)))
    put('shal', lambda i, j, x, y, d: .004 - d); put('mid', lambda i, j, x, y, d: -d - .012 + .034 * n(i, j, 3)); put('deep', lambda i, j, x, y, d: -d - .036 + .080 * n(i, j, 5)); put('rip', lambda i, j, x, y, d: min(-d - .030, .08 * (fb(x * 5, y * 21, 9) - .60)))          # 深浅三层，再横着抹几道
    put('refl', lambda i, j, x, y, d: min(-d - .004, shore(x, y + .012 + .055 * vn(x * 24, 0, 13) ** 1.5) if d < 0 and y > .02 else -1))                                                                                       # 北岸草木的倒影
    layers(m, W, X0, Y0, st, .0042); N = len(POND); R = []
    for i, (x, y) in enumerate(POND):                                                                       # 湿沙岸：外低、中间拱、里面没进水里
        (x0, y0), (x1, y1) = POND[i - 1], POND[(i + 1) % N]; L = math.hypot(x1 - x0, y1 - y0); a, b = (y0 - y1) / L, (x1 - x0) / L; s = 1 if shore(x + a * .01, y + b * .01) > 0 else -1; a, b = a * s, b * s; w = .034 + .034 * vn(i * .31, 0, 77); R.append([(x + a * o, y + b * o, z) for o, z in ((-.010, -.004), (.004, .0075), (w * .5, .0125), (w, .006), (w + .014, -.006))])
    for i in range(N): [m.add('wet' if k < 2 else 'wet2', [R[i][k], R[(i + 1) % N][k], R[(i + 1) % N][k + 1], R[i][k + 1]], [(0, 1, 2, 3)]) for k in range(4)]
    for x, y, s in ((-.105, -.055, .026), (-.070, -.064, .018), (.255, -.062, .024), (.290, -.058, .015), (.392, .150, .022), (.268, .146, .018), (.240, .152, .012), (-.185, .160, .020), (.165, -.045, .014)): stone(m, r, x, y, s)
def stone(m, r, x, y, s, z=0):
    n = 7; A = [i * 2 * math.pi / n + r.uniform(-.25, .25) for i in range(n)]; R = [s * r.uniform(.75, 1.2) for _ in A]; h = s * r.uniform(.55, .9); a = [(x + q * math.cos(t), y + q * .8 * math.sin(t), z - .01) for t, q in zip(A, R)]; b = [(x + q * .74 * math.cos(t), y + q * .60 * math.sin(t), z + h * r.uniform(.8, 1.1)) for t, q in zip(A, R)]; m.add('rockd', a + b, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); m.add('rock', b, [tuple(range(n))])

# ── 帐篷 ─────────────────────────────────────────
def at(x, y, a, s=1.0):
    ca, sa = math.cos(a), math.sin(a); return lambda X, Y, Z: (x + s * (ca * X - sa * Y), y + s * (sa * X + ca * Y), s * Z)
def sheet(m, T, k, f, U, V):
    """一张布：f(u,v) 给出局部坐标，k 是材质名或者 k(u,v)"""
    P = [[T(*f(u, v)) for u in U] for v in V]
    for j in range(len(V) - 1):
        for i in range(len(U) - 1): m.add(k if isinstance(k, str) else k((U[i] + U[i + 1]) / 2, (V[j] + V[j + 1]) / 2), [P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]], [(0, 1, 2, 3)])
lin = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
def pleat(m, T, k, path, zt, flare, amp=.007, pitch=.022, k2=None, zb=0):
    """一段打褶的帐墙：path 从左往右看是逆时针（外面在右手边）；下摆往外撇 flare"""
    S = [0]; [S.append(S[-1] + math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(path, path[1:])]; n = max(4, round(S[-1] / pitch) * 4); Q = []
    def pos(s):
        s = clamp(s, 0, S[-1])
        for i in range(len(path) - 1):
            if s <= S[i + 1] + 1e-9: t = (s - S[i]) / (S[i + 1] - S[i] + 1e-12); return [path[i][j] + (path[i + 1][j] - path[i][j]) * t for j in (0, 1)]
    for i in range(n + 1):
        s = S[-1] * i / n; (x, y), (x0, y0), (x1, y1) = pos(s), pos(s - .012), pos(s + .012); L = math.hypot(x1 - x0, y1 - y0) or 1; Q.append((x, y, (y1 - y0) / L, -(x1 - x0) / L, zt(s) if callable(zt) else zt))
    for i in range(n):
        v = []
        for q, o in ((Q[i], i), (Q[i + 1], i + 1)): x, y, a, b, z = q; e = amp * (0, 1, 0, -1)[o % 4]; v += [(x + a * (flare + e), y + b * (flare + e), zb), (x + a * e * .15, y + b * e * .15, z)]
        m.add(k2 if k2 and i % 4 in (1, 2) else k, [T(*p) for p in v], [(0, 2, 3, 1)])
def finial(m, T, X, Y, Z, h=.022): x, y, z = T(X, Y, Z); m.box('pole', x, y, z - .004, .0074, .0074, h)

def big(m, r):
    """主帐篷：前面山墙朝东南偏南，屋脊从山墙尖往后走，三根柱子之间布往下坠；坡面上陡下缓，坡脚接一圈缓檐，再接打褶的直墙"""
    T = at(-.34, -.18, math.radians(19)); E = .128; HW = .122; F0, B0, B1 = -.178, .120, .195; PO = [(F0, .300), (-.030, .268), (B0, .258)]
    def ridge(Y):
        for (a, p), (b, q) in zip(PO, PO[1:]):
            if Y <= b: t = (Y - a) / (b - a); return p + (q - p) * t - .062 * t * (1 - t)
        t = (Y - B0) / (B1 - B0); return E + (PO[-1][1] - E) * (1 - t) ** .8 if t < 1 else E
    hw = lambda v: HW * (.30 * v + .70 * v ** 1.75)                                                        # 上陡下缓
    seams = [F0, F0 + .013, -.102, -.036, -.025, .046, B0 - .004, B0 + .006, B1]
    U = sorted({round(u, 4) for a, b in zip(seams, seams[1:]) for u in lin(a, b, max(1, round((b - a) / .016)))}); V = [0, .05, .10, .145, .24, .36, .48, .60, .72, .84, .93, 1]
    def cl(u, v): return 'green' if u < F0 + .013 or -.036 < u < -.025 or .10 < v < .145 and u < B0 else 'cloth' if int((u - F0) / .0735) % 2 == 0 else 'cloth2'
    for s in (-1, 1):
        def roof(u, v, s=s): z = ridge(u); sag = .010 * math.sin(math.pi * clamp((u - F0) / (B0 - F0) * 2 % 1)) * math.sin(math.pi * v); return (s * (hw(v) - sag * .5) * (1 - .25 * clamp((u - B0) / (B1 - B0)) ** 2), u, E + (z - E) * (1 - v) - sag * .6 - (.006 * abs(math.sin(math.pi * (u - F0) / .0735)) if v == 1 else 0))
        sheet(m, T, cl, roof, U, V)
    # 山墙：三角形的布，绿边、里面套一个绿三角、一块橙色人字纹
    Z = lambda v: E + (.300 - E) * (1 - v); sheet(m, T, lambda u, v: 'cloth' if abs(u) < .5 else 'cloth2', lambda u, v: (u * hw(v), F0 + .006, Z(v)), lin(-1, 1, 8), V)
    y = F0 - .002; tri = lambda k, P, yy: m.add(k, [T(a, yy, b) for a, b in P], [tuple(range(len(P)))])
    for s in (-1, 1): sheet(m, T, 'green', lambda u, v, s=s: (s * max(0, hw(v) - .013 * u), y, Z(v)), [0, 1], V)
    a, b, c = (0, .236), (-.058, .140), (.058, .140); g = .012
    for p, q in ((a, b), (a, c)): tri('green', [p, q, (q[0] - math.copysign(g * 1.25, q[0]), q[1]), (0, p[1] - g * 1.9)], y)
    tri('orange', [(-.040, .176), (-.026, .190), (0, .170), (.026, .190), (.040, .176), (0, .146)], y - .002)
    # 坡脚的缓檐：吃到太阳，是一圈亮边
    side = lambda s: [(s * HW, F0 + .012), (s * HW, .150), (s * HW * .80, .188), (s * HW * .3, B1)]; out = lambda s: [(s * .160, F0 + .012), (s * .160, .165), (s * .118, .222), (s * .03, .235)]
    for s in (-1, 1):
        I, O = side(s), out(s)
        for i in range(3):
            for t in range(4): f = lambda P, t: tuple(P[i][j] + (P[i + 1][j] - P[i][j]) * t / 4 for j in (0, 1)); m.add('white', [T(*f(I, t), E - .002), T(*f(I, t + 1), E - .002), T(*f(O, t + 1), .104), T(*f(O, t), .104)], [(0, 1, 2, 3)])
    # 打褶的直帐墙：左边靠前掀开一角
    pleat(m, T, 'cloth', [(-.03, .230), (-.115, .218), (-.156, .160), (-.156, -.095)], .106, .016, k2='back'); pleat(m, T, 'white', [(.156, -.166), (.156, .160), (.115, .218), (-.03, .230)], .106, .016, k2='cloth2')
    m.add('dark', [T(-.140, -.166, 0), T(-.140, -.09, 0), T(-.140, -.09, .112), T(-.140, -.166, .112)], [(0, 1, 2, 3)]); m.add('white', [T(-.156, -.164, .108), T(-.156, -.092, .108), T(-.176, -.086, 0), T(-.170, -.112, .0)], [(0, 1, 2, 3)])
    m.add('dark', [T(-.155, -.160, 0), T(.155, -.160, 0), T(.125, -.160, .13), T(-.125, -.160, .13)], [(0, 1, 2, 3)])
    # 前帘：左边一大幅垂着，右边一幅掀开往外撇，中间露出黑的里面
    def curtain(x0, x1, b0, b1, n, fl, ks):
        for i in range(n):
            q = []
            for t in (i / n, (i + 1) / n): o = .007 * math.sin(round(t * n) * math.pi / 2); X, Bx = x0 + (x1 - x0) * t, b0 + (b1 - b0) * t; q.append([(X, F0 - .004, E + .006), (X + (Bx - X) * .30, F0 - .012 - fl * .25 + o * .5, E * .62), (Bx, F0 - .016 - fl + o, 0)])
            for j in (0, 1): m.add(ks[i % 4 > 1], [T(*q[0][j]), T(*q[1][j]), T(*q[1][j + 1]), T(*q[0][j + 1])], [(0, 1, 2, 3)])
    curtain(-.128, .016, -.166, -.034, 16, .018, ('white', 'cloth')); curtain(.016, .150, .088, .205, 14, .026, ('white', 'cloth')); m.add('dark', [T(-.05, -.222, .006), T(.11, -.222, .006), T(.11, -.10, .006), T(-.05, -.10, .006)], [(0, 1, 2, 3)])
    for Y in (F0 + .004, -.030, B0): finial(m, T, 0, Y, ridge(Y), .024)
    # 东侧搭出去的矮披棚
    sheet(m, T, lambda u, v: 'white' if int(u * 6) % 2 else 'cloth', lambda u, v: (.150 + .085 * v, -.085 + .215 * u, .106 - .034 * v - .008 * math.sin(math.pi * v)), lin(0, 1, 6), lin(0, 1, 3)); pleat(m, T, 'white', [(.150, -.085), (.235, -.085), (.235, .130), (.150, .130)], lambda s: .073 + .031 * max(0, 1 - s / .085, (s - .300) / .085), .010, k2='cloth2')

def ridgetent(m, x, y, a, L=.20, W=.12, H=.15, peaks=3, k=('cloth', 'white'), door=True):
    """屋脊帐：两头收成斜面，脊上几根小柱，布在柱间往下坠，下面一圈直墙往外撇"""
    T = at(x, y, a); E = H * .42; w, l = W / 2, L / 2; hip = W * .30; P = lin(-l + hip, l - hip, peaks - 1)
    def rz(u):
        for a_, b_ in zip(P, P[1:]):
            if a_ <= u <= b_: t = (u - a_) / (b_ - a_); return H - .010 * 4 * t * (1 - t)
        return E + (H - E) * clamp((l - abs(u)) / hip) ** .85
    U = sorted({round(u, 4) for a_, b_ in zip([-l] + P, P + [l]) for u in lin(a_, b_, 4)}); V = [0, .12, .3, .5, .7, .86, 1]
    for s in (-1, 1): sheet(m, T, lambda u, v: k[int((u + l) / (L / 5)) % 2], lambda u, v, s=s: (u, s * w * (.45 * v + .55 * v ** 1.6) * (1 - .10 * clamp((abs(u) - l + hip) / hip) ** 2), E + (rz(u) - E) * (1 - v)), U, V)
    ring = [(-l, -w), (l, -w), (l, w), (-l, w), (-l, -w)]; pleat(m, T, k[1], ring, E + .002, .012, .0035, .020, k2='cloth2'); [finial(m, T, u, 0, H) for u in P]
    if door: X = l * .30; m.add('dark', [T(X - .012, -w - .019, 0), T(X + .016, -w - .019, 0), T(X + .004, -w - .004, E * .92)], [(0, 1, 2)])
def pavilion(m, x, y, a, W=.13, H=.17, bays=1, k=('white', 'cloth'), shut=False):
    """尖顶方亭：每间一个尖，布从尖上往下兜，帐檐是一道道圆弧；敞着，底下是影子。shut 是四面有直墙的"""
    T = at(x, y, a); E = .062; w = W / 2; L = W * bays * (1 if bays == 1 else .72); l = L / 2; C = [-l + (i + .5) * L / bays for i in range(bays)]; b = l / bays
    def z(X, Y):
        f = 0
        for c in C: h = math.hypot((X - c) / b, Y / w); d = max(abs(X - c) / b, abs(Y) / w) * .55 + min(1.4, h) * .45 if bays == 1 else h * .92; f = max(f, clamp(1 - d) ** 1.55)
        s = (.30 * (1 - (Y / w) ** 2) if bays > 1 else 0) * (1 - clamp(abs(X) / l) ** 4); return E + (H - E) * (f + (1 - f) * s * .55)
    if bays > 1: sheet(m, T, lambda u, v: k[0], lambda u, v: (u, v, z(u, v)), lin(-l, l, 12 * bays), lin(-w, w, 14))
    else:
        def ray(t, q): a = 2 * math.pi * t; c, n = math.cos(a), math.sin(a); e = w / max(abs(c), abs(n)); return (c * e * q, n * e * q, z(c * e * q, n * e * q))
        sheet(m, T, lambda t, q: k[int(t * 16 + .5) % 2], ray, lin(0, 1, 32), [0, .06, .14, .24, .36, .5, .66, .83, 1])
    R = [(-l, -w), (l, -w), (l, w), (-l, w), (-l, -w)]
    if shut: pleat(m, T, 'white', R, E - .002, .006, .0035, .020, k2='cloth2'); m.add('dark', [T(-.012, -w - .014, 0), T(.014, -w - .014, 0), T(.002, -w - .006, E * .8)], [(0, 1, 2)])
    else: m.add('dark', [T(X, Y, .004) for X, Y in ((-l * .96, -w * .90), (l * .96, -w * .90), (l * .96, w * .96), (-l * .96, w * .96))], [(0, 1, 2, 3)]); [m.add('under', [T(*p, 0), T(*q, 0), T(*q, E), T(*p, E)], [(0, 1, 2, 3)]) for p, q in (((-l * .9, w * .9), (l * .9, w * .9)), ((-l * .9, w * .9), (-l * .9, -w * .2)), ((l * .9, w * .9), (l * .9, -w * .2)))]
    for p, q in zip(R, R[1:]):                                                                              # 圆弧帐檐
        n = max(2, round(math.hypot(q[0] - p[0], q[1] - p[1]) / .062)); s = lin(0, 1, n * 6); g = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        for t0, t1 in zip(s, s[1:]): d = lambda t: .010 + .015 * abs(math.sin(math.pi * t * n)); m.add(k[0], [T(*g(t0), E + .001), T(*g(t1), E + .001), T(*g(t1), E - d(t1)), T(*g(t0), E - d(t0))], [(0, 1, 2, 3)])
        if not shut:
            for i in range(n): X, Y = g(i / n); px, py, _ = T(X, Y, 0); m.box('pole', px, py, 0, .0085, .0085, E)
    [finial(m, T, c, 0, H - .003, .020) for c in C]

# ── 棕榈、灌木、草 ───────────────────────────────
def frond(m, k, o, az, el, L, W, drop, n=11):
    """一片羽叶：中脉往下弯，两边一根根小叶往前撇，边上是锯齿"""
    p = list(o); P = [tuple(p)]; D = []
    for i in range(n): e = el - drop * ((i + .5) / n) ** 1.25; d = (math.cos(e) * math.cos(az), math.cos(e) * math.sin(az), math.sin(e)); D.append(d); p = [p[j] + d[j] * L / n for j in (0, 1, 2)]; P.append(tuple(p))
    sx, sy = -math.sin(az), math.cos(az)
    for i in range(n):
        t = (i + .6) / n; w = W * math.sin(math.pi * (.16 + .80 * t)) ** .75; f = .9 * L / n + .30 * w
        for s in (-1, 1): a, b = P[i], P[i + 1]; q = (a[0] + D[i][0] * f + s * sx * w, a[1] + D[i][1] * f + s * sy * w, a[2] + D[i][2] * f - w * .42); q2 = (b[0] + D[i][0] * f * .62 + s * sx * w * .86, b[1] + D[i][1] * f * .62 + s * sy * w * .86, b[2] + D[i][2] * f * .62 - w * .36); c = tuple(a[j] + (b[j] - a[j]) * .80 for j in (0, 1, 2)); m.add(k, [a, c, q2, q], [(0, 1, 2, 3)])
def palm(m, r, x, y, h, L=.13, lean=(0, 0), n=12, t=.0078, z=0):
    N = 7; R = []
    for i in range(N + 1): q = i / N; cx, cy, rr = x + lean[0] * q ** 1.6, y + lean[1] * q ** 1.6, t * (1.35 - .5 * q if i else 1.7); R.append([(cx + rr * math.cos(a * math.pi / 3), cy + rr * math.sin(a * math.pi / 3), z - .02 + (h + .02) * q) for a in range(6)])
    for i in range(N): [m.add('trunk' if i % 2 else 'trunkd' if i == 0 else 'trunk', [R[i][a], R[i][(a + 1) % 6], R[i + 1][(a + 1) % 6], R[i + 1][a]], [(0, 1, 2, 3)]) for a in range(6)]
    crown(m, r, (x + lean[0], y + lean[1], z + h), L, n); m.prism('trunkd', poly(6, t * 1.9, 0, x + lean[0], y + lean[1]), z + h - .016, z + h + .006, .7)
def crown(m, r, o, L, n, W=.150):
    a0 = r.uniform(0, 6.28)
    for i in range(n):
        tier = i % 3; az = a0 + i * 2.399 + r.uniform(-.15, .15); el, drop, k = ((1.05, 1.55, 'palml'), (.62, 1.55, 'palm'), (.10, 1.20, 'palm2'))[tier]; k = 'dry' if tier == 2 and r.random() < .22 else r.choice((k, k, 'palm')); frond(m, k, o, az, el + r.uniform(-.14, .14), L * r.uniform(.86, 1.1) * (1, 1.05, .92)[tier], L * W, drop * r.uniform(.85, 1.15))
def bush(m, r, x, y, s, z=0):
    """一丛灌木：几个鼓包，外面一层小叶片，顶上亮、脚下黑"""
    n = 3 + int(s / .012); B = [(x + s * r.gauss(0, .62), y + s * r.gauss(0, .42), s * r.uniform(.30, .66)) for _ in range(n)]; [tuft(m, r, x + s * r.gauss(0, 1), y + s * r.gauss(0, .8), r.uniform(.010, .020), r.choice(('grass2', 'grassd', 'grass')), z) for _ in range(9)]
    for a, b, q in B:
        m.prism('leafd', poly(6, q * .95, r.random(), a, b), z - .01, z + q * .95, .55)
        for _ in range(int(12 + q * 900)):
            t, e = r.uniform(0, 6.283), math.asin(r.uniform(.05, 1)); u = (math.cos(e) * math.cos(t), math.cos(e) * math.sin(t), math.sin(e)); c = (a + u[0] * q, b + u[1] * q, z + u[2] * q * 1.15); g = r.uniform(.0065, .0115); d1 = [r.gauss(0, 1) for _ in range(3)]; k = sum(d1[j] * u[j] for j in range(3)) * .75; d1 = [d1[j] - k * u[j] for j in range(3)]; l = math.sqrt(sum(v * v for v in d1)) + 1e-9; d1 = [v / l * g for v in d1]; d2 = [(u[1] * d1[2] - u[2] * d1[1]) * .62, (u[2] * d1[0] - u[0] * d1[2]) * .62, (u[0] * d1[1] - u[1] * d1[0]) * .62]
            h = u[2] + r.uniform(-.25, .25); m.add('leafl' if h > .82 else 'leaf' if h > .42 else 'leaf2' if h > .12 else 'leafd', [tuple(c[j] + i * d1[j] + e2 * d2[j] for j in range(3)) for i, e2 in ((-1, 0), (0, -1), (1, 0), (0, 1))], [(0, 1, 2, 3)])
def tuft(m, r, x, y, h, k, z=0):
    for i in range(r.randint(4, 6)): a = r.uniform(0, 6.283); o = h * r.uniform(.35, .8); w = .0030; c, s = math.cos(a), math.sin(a); bx, by = x + r.uniform(-.004, .004), y + r.uniform(-.004, .004); m.add(k, [(bx - s * w, by + c * w, z), (bx + s * w, by - c * w, z), (bx + c * o, by + s * o, z + h * r.uniform(.7, 1.1))], [(0, 1, 2)])

# ── 零碎 ─────────────────────────────────────────
def fence(m, P, h=.030):
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L / .021)); a = math.atan2(y1 - y0, x1 - x0); [m.box('crate' if i % 2 else 'pole', x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, -.01, .012, .007, h + .01, a) for i in range(n + 1)]; m.beam('crated', (x0, y0, h * .55), (x1, y1, h * .55), .010, .007)
def crates(m, r, x, y, L):
    for dx, dy, w, h in L: a = .3; X, Y = x + dx, y + dy; m.box('crate', X, Y, -.01, w, w * .8, h + .01, a); m.box('crated', X, Y, h, w * .80, w * .60, .003, a)
def shed(m, x, y, a, w, d, h=.056):
    """木架子，顶上铺一半布、一半木条"""
    T = at(x, y, a); [m.box('pole', *T(i * w / 2, j * d / 2, 0)[:2], -.01, .008, .008, h + .01, a) for i in (-1, 0, 1) for j in (-1, 1)]; [m.beam('pole', T(-w / 2 - .006, j * d / 2, h), T(w / 2 + .006, j * d / 2, h), .008, .006) for j in (-1, 1)]
    [m.beam('crate', T(-w / 2 + (i + .5) * w / 6, -d / 2 - .006, h + .006), T(-w / 2 + (i + .5) * w / 6, d / 2 + .006, h + .006), .010, .004) for i in range(3)]; sheet(m, T, 'cloth', lambda u, v: (u, v, h + .010 - .010 * math.sin(math.pi * (u / (w / 2)))), lin(0, w / 2, 4), [-d / 2 - .008, d / 2 + .008]); crates(m, None, *T(-w * .2, 0, 0)[:2], ((0, 0, .026, .020),))
def line(m, a, b, cl, h=.058):
    """晾着的布"""
    for x, y in (a, b): m.box('pole', x, y, -.01, .008, .008, h + .012)
    n = len(cl); m.beam('pole', (*a, h), (*b, h), .006, .005)
    for i, k in enumerate(cl):
        g = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); t0, t1 = (i + .14) / n, (i + .90) / n; A, B = g(t0), g(t1); m.add(k, [(*A, h), (*B, h), (B[0] + .004, B[1] - .006, h * .30), (A[0] + .004, A[1] - .006, h * .36)], [(0, 1, 2, 3)])

TENTS = [('p3', -.70, .06, .10, dict(W=.115, H=.150, bays=3)), ('p', -.86, -.02, .15, dict(W=.115, H=.165, k=('cloth', 'stripe'))), ('r', .285, .385, -.06, dict(L=.22, W=.135, H=.165, peaks=4)), ('s', -.020, .400, .12, dict(W=.125, H=.170)), ('r', .125, .500, .10, dict(L=.13, W=.10, H=.115, peaks=2)),
         ('p', -.250, .400, -.10, dict(W=.115, H=.150)), ('r', .690, .250, .80, dict(L=.18, W=.115, H=.140, peaks=3)), ('p', .660, .010, .08, dict(W=.120, H=.160)), ('s', .505, -.210, -.10, dict(W=.115, H=.155)), ('r', .190, -.270, .30, dict(L=.17, W=.11, H=.130, peaks=3)), ('r', -.630, .340, .35, dict(L=.15, W=.105, H=.125, peaks=2)), ('p', -.720, -.320, -.12, dict(W=.110, H=.140))]
SPOT = [(x, y, .13 if k != 'p3' else .19) for k, x, y, a, d in TENTS] + [(-.34, -.18, .27)]
PATH = [((.02, -.75), (-.17, -.48)), ((-.17, -.48), (-.22, -.40)), ((-.17, -.48), (.02, -.17)), ((.02, -.17), (.36, -.16)), ((.36, -.16), (.55, .12)), ((-.62, -.10), (-.46, .26)), ((-.46, .26), (-.16, .33)), ((-.16, .33), (.20, .32)), ((-.62, -.10), (-.58, -.40)), ((-.58, -.40), (-.30, -.50))]
def lane(x, y):
    b = 9
    for (x1, y1), (x2, y2) in PATH: dx, dy = x2 - x1, y2 - y1; t = clamp(((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)); b = min(b, math.hypot(x - x1 - dx * t, y - y1 - dy * t))
    return b
BT = lambda x, y: (math.cos(.3316) * (x + .34) + math.sin(.3316) * (y + .18), -math.sin(.3316) * (x + .34) + math.cos(.3316) * (y + .18))
def green(x, y, d):
    """这里长不长草：大于 0 就长。水边、帐篷脚下多，走道和外圈少，边缘一团一团"""
    if d < .010: return -.2
    u, v = BT(x, y)
    if (-.06 < u < .13 and -.36 < v < 0) or (abs(u) < .15 and abs(v) < .2): return -.2
    e = fb(x * 4.4 + 7, y * 5.6 + 3, 11) + .15 * (vn(x * 19, y * 25, 15) - .5) + .13 * (vn(x * 36, y * 44, 17) - .5) - .60; e += .27 * math.exp(-(d / .14) ** 2) - .45 * clamp(1 - (d - .008) / (.012 + .075 * vn(x * 9, y * 9, 21)))
    for a, b, q in SPOT: e += .24 * math.exp(-((x - a) ** 2 + (y - b + q * .3) ** 2) / (q * q * .9))
    return e - .30 * math.exp(-(lane(x, y) / .036) ** 2) - .42 * max(0, math.hypot(x * .95, y * 1.1 + .02) - .46) + .10 * (vn(x * 6 + 3, y * 8, 27) - .5) + .20 * math.exp(-((x + .34) / .36) ** 2 - ((y + .52) / .12) ** 2) + .12 * math.exp(-((x + .80) / .16) ** 2 - ((y + .14) / .12) ** 2)
lift = lambda p: -.0025 + .013 * clamp(p * 7)                                                             # 草皮的边埋进沙里，不留一道厚边
def meadow(m, r):
    st = .0125; n = 146; X0, Y0 = -.91, -.80; F = [[0] * n for _ in range(n)]
    for j in range(n):
        for i in range(n): x, y = X0 + i * st, Y0 + j * st; F[j][i] = -.1 if math.hypot(x, y) > .90 else green(x, y, shore(x, y))
    def kf(x, y): e = fb(x * 12, y * 15, 31); return 'grassd' if e < .36 else 'grass2' if e < .47 else 'grass' if e < .64 else 'grassy'
    field(m, kf, F, X0, Y0, st, lift)
    for _ in range(15000):
        x, y = r.uniform(-.90, .90), r.uniform(-.78, .90); i, j = int((x - X0) / st), int((y - Y0) / st); f = F[j][i] if 0 <= i < n and 0 <= j < n else -1
        if f < -.03 or f < .02 and (r.random() < .5 or max(F[b][a] for a in range(max(0, i - 2), min(n, i + 3)) for b in range(max(0, j - 2), min(n, j + 3))) < .03): continue
        if any((x - a) ** 2 + (y - b) ** 2 < .0030 for a, b, _ in SPOT): continue
        e = fb(x * 12, y * 15, 31) + r.uniform(-.1, .1); tuft(m, r, x, y, r.uniform(.010, .021), 'grassd' if e < .40 else 'grass2' if e < .50 else 'grass' if e < .62 else 'grassy', max(0, lift(f)))
    return F
PALMS = [(-.455, .075, .46, .150, (-.012, .010), 15), (-.425, .100, .415, .140, (.030, .012), 14), (-.225, .030, .30, .115, (.020, .015), 12),
         (.500, .200, .42, .135, (.030, .010), 14), (.535, .160, .33, .120, (.050, -.012), 12), (.470, .245, .28, .115, (-.012, .020), 12), (-.160, .470, .26, .110, (-.025, .010), 12),
         (.680, -.270, .25, .110, (.020, -.010), 12), (-.770, .190, .26, .105, (.012, 0), 12), (-.030, -.470, .20, .095, (.02, 0), 11), (-.540, -.480, .22, .100, (-.02, 0), 11), (.420, .530, .28, .105, (.01, 0), 12), (.860, .120, .20, .090, (.015, 0), 11)]
def cool(m):
    """背着太阳的布换成冷一点的白：影子里被天光染成土色，官方图里帐篷的背光面是灰白的"""
    S = (.262, .720, .643); C = (0, -.725, .688)
    for k in ('cloth', 'cloth2', 'white'):
        V, F = m.d.pop(k)
        for f in F:
            P = [V[i] for i in f]; a, b, c = P[0], P[1], P[2]; u, v = [b[i] - a[i] for i in (0, 1, 2)], [c[i] - a[i] for i in (0, 1, 2)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); l = math.sqrt(sum(q * q for q in n)) + 1e-12; g = 1 if sum(p * q for p, q in zip(n, C)) > 0 else -1; m.add(k + ('·' if g * sum(p * q for p, q in zip(n, S)) / l < .12 else ''), P, [tuple(range(len(P)))])
def build(m):
    r = random.Random(47); pond(m, r); meadow(m, r); big(m, r)
    for k, x, y, a, d in TENTS: ridgetent(m, x, y, a, **d) if k == 'r' else pavilion(m, x, y, a, shut=k == 's', **d)
    for x, y, h, L, lean, n in PALMS: palm(m, r, x, y, h, L, lean, n)
    for x, y, L in ((-.500, .040, .075), (-.520, .000, .065), (-.140, .000, .055), (.420, .165, .065), (.470, .110, .060), (-.210, .215, .060), (.250, -.105, .055), (.010, .295, .055), (.245, .200, .048), (.600, -.060, .055), (-.640, -.180, .055), (.050, -.115, .045)): crown(m, r, (x, y, .022), L, 10, .19)      # 没有树干的矮棕榈
    for x, y, s in ((-.545, .060, .036), (-.475, .115, .030), (.262, .205, .032), (.310, .222, .028), (.225, .218, .028), (.180, .245, .024), (.445, .140, .036), (.430, .060, .028), (.475, .225, .036), (.385, .235, .030), (-.225, .190, .034), (-.245, .130, .026), (-.095, .300, .030), (.060, .295, .028), (.430, -.060, .030), (.300, -.105, .024), (-.150, -.060, .026),
                    (-.880, .120, .034), (-.800, .150, .028), (-.600, .180, .030), (.560, .400, .032), (.770, .110, .030), (.780, -.070, .026), (.600, -.300, .030), (.330, -.330, .026), (.060, -.330, .026), (-.080, -.560, .028), (-.480, -.500, .030), (-.820, -.200, .030), (-.420, .480, .030), (.160, .600, .030), (-.140, .560, .026), (.780, .330, .026), (.440, -.440, .024), (-.720, .420, .026)): bush(m, r, x, y, s)
    fence(m, [(-.590, -.080), (-.690, -.060), (-.790, -.085)]); fence(m, [(.500, -.050), (.560, -.075), (.650, -.075)]); fence(m, [(.390, .310), (.470, .330), (.520, .390)])
    crates(m, r, .050, -.140, ((0, 0, .036, .022), (.042, .008, .026, .018), (.018, -.032, .022, .016))); crates(m, r, -.560, -.120, ((0, 0, .030, .020), (.034, -.006, .024, .026))); crates(m, r, .470, .020, ((0, 0, .030, .022), (.030, -.016, .022, .016))); crates(m, r, .010, .345, ((0, 0, .028, .018), (.030, .006, .022, .022)))
    shed(m, .120, .345, .05, .115, .060); shed(m, -.420, .330, .25, .095, .055)
    line(m, (-.560, .190), (-.470, .215), ('white', 'yellow', 'cloth')); line(m, (.300, -.215), (.395, -.240), ('white', 'red', 'white'))
    cool(m)
    for x, y, s in ((-.480, -.440, .030), (-.440, -.455, .020), (.115, -.400, .022), (-.900, .060, .022), (.840, .060, .024), (.660, -.380, .020)): stone(m, r, x, y, s)
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print('面数', sum(len(f) for v, f in m.d.values()), '用时', round(time.time() - t, 2)); print({k: len(f) for k, (v, f) in m.d.items()}); print('没列的材质', set(m.d) - set(MAT)); print('最高', max(p[2] for v, f in m.d.values() for p in v))

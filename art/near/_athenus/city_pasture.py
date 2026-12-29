"""驮兽牧场（配城）。照 references/near/minos/Avg_bg_69_g2_pasture.png 搭，驮兽照 活动预告_荷谟伊智境_03.jpg 左上角。半径 1 约 227 像素。
北半边几间镶红瓦边的白方屋，南半边弯弯的木栅栏圈和高高的方木门框，一串驮兽从屋子之间的口子往北走。没有整块的底：地面留给地形，这里只放贴地的白石头、几截土路，和圈里踩秃的干草地。
地形不是绝对平的（主笔的 ground.npz 里大约高低 ±0.03，西南低、东北高），所以立着的东西都往下埋，贴地的东西沿着 G() 这个缓坡放；地形要是改平了，把 G 改成常数 0。"""
from citykit import *
MAT = {
    'wall': ('#dcd3bd', .85, 0), 'wall2': ('#cdc1a8', .88, 0), 'stain': ('#b89f86', .9, 0), 'top': ('#c9bea3', .9, 0), 'top2': ('#b8ab90', .9, 0), 'tile': ('#b67d52', .8, 0), 'tile2': ('#a97049', .85, 0), 'tile3': ('#996a59', .85, 0),
    'green': ('#668c65', .8, 0), 'door': ('#3c5a40', .8, 0), 'blue': ('#5d6b80', .8, 0), 'dark': ('#3a352f', .9, 0),
    'wood': ('#5a5248', .9, 0), 'wood2': ('#463f38', .9, 0), 'plank': ('#8b8275', .9, 0),
    'beast': ('#3d3230', .9, 0), 'beast2': ('#4c3d37', .9, 0), 'horn': ('#5e5347', .7, 0), 'cloth': ('#d6cbb4', .9, 0),
    'stone': ('#c3bbab', .9, 0), 'stone2': ('#a89f92', .9, 0), 'dirt': ('#c6bca6', .95, 0), 'dirt2': ('#b5aa92', .95, 0), 'dust': ('#b8ab8a', .95, 0), 'dust2': ('#a9a078', .95, 0),
    'leaf': ('#202a20', 1, 0), 'leaf2': ('#33422b', 1, 0), 'bush': ('#3a4d2f', 1, 0), 'bush2': ('#5d7040', 1, 0), 'trunk': ('#4a4038', .9, 0),
    'hay': ('#bfa566', .95, 0), 'hay2': ('#a38a50', .95, 0), 'grass': ('#bdb27c', .95, 0)}
G = lambda x, y: .018 * x + .012 * y - .008                                                          # 地势：东北高一点，西南低一点
def frame(x, y, a): ca, sa = math.cos(a), math.sin(a); return lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
def solid(m, k, T, u0, u1, v0, v1, lo, hi):
    """方块，底和顶都可以是斜面：lo、hi 是 (u, v) 到高度的函数"""
    q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; m.add(k, [(*T(*p), lo(*p)) for p in q] + [(*T(*p), hi(*p)) for p in q], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

# ---------- 白方屋 ----------
def house(m, r, x, y, a, w, d, h, su=0, sv=0, red='nsew', doors=(), wins=(), patch=()):
    """h 是屋顶中心的高，su、sv 是往东、往北每走 1 升多少（一面坡）；red 是哪几边的墙头镶红瓦，别的边是白墙头"""
    T = frame(x, y, a); W, D = w / 2, d / 2; H = lambda u, v: h + su * u + sv * v
    solid(m, 'wall', T, -W, W, -D, D, lambda u, v: -.3, lambda u, v: H(u, v) - .012)
    solid(m, 'top', T, -W + .012, W - .012, -D + .012, D - .012, lambda u, v: H(u, v) - .03, lambda u, v: H(u, v) - (.001 if red else .016))
    for side in 'nwes':                                                                       # 墙头：一片片瓦接起来，外沿低里沿高，南边的檐最宽
        o, t = ((.014, .026) if side == 's' else (.009, .015)) if side in red else (.001, .019); L = w if side in 'ns' else d; e = .009 if side in 'ns' and red else 0; n = max(3, round((L + 2 * e) / .026)) if side in red else 1
        for i in range(n):
            c = .024 if side in 'we' and 's' in red else 0; p, q = -L / 2 - e + c + (L + 2 * e - c) * i / n, -L / 2 - e + c + (L + 2 * e - c) * (i + 1) / n; k = 'wall' if side not in red else r.choice(('tile',) * 8 + ('tile2',) * 5 + ('tile3',)); up = (.005 if side == 'n' else .007) + r.uniform(-.001, .001) if side in red else .002; dn = .010 if side in red else 0
            b = {'s': (p, q, -D - o, -D + t), 'n': (p, q, D - t, D + o), 'w': (-W - o, -W + t, p, q), 'e': (W - t, W + o, p, q)}[side]; out = {'s': lambda u, v: v < -D, 'n': lambda u, v: v > D, 'w': lambda u, v: u < -W, 'e': lambda u, v: u > W}[side]
            solid(m, k, T, *b, lambda u, v: H(u, v) - .020, lambda u, v: H(u, v) + up - (dn if out(u, v) else 0))
    if red:                                                                                    # 屋面：刷白的瓦垄顺着坡往下排
        n = round((w - .03) / .027)
        for i in range(n): p = -W + .015 + (w - .03) * i / n; q = p + (w - .03) / n - .009; solid(m, 'top2' if r.random() < .22 else 'top', T, p, q, -D + .02, D - .008, lambda u, v: H(u, v) - .01, lambda u, v: H(u, v) + .0045)
    else:
        for i in range(3): p, q = r.uniform(-W + .03, W - .07), r.uniform(-D + .03, D - .06); solid(m, 'top2', T, p, p + r.uniform(.03, .05), q, q + r.uniform(.02, .04), lambda u, v: H(u, v) - .03, lambda u, v: H(u, v) - .0135)
    solid(m, 'stain', T, -W - .002, W + .002, -D - .002, D + .002, lambda u, v: -.3, lambda u, v: .014 + G(x, y) + .006 * math.sin(u * 37 + x * 9))
    for f, u, z, pw, ph, k in patch: _on(m, T, W, D, f, u, z, pw, ph, .0025, k)                  # 墙皮掉了露出的砖
    for f, u, dw, dh, k in doors:
        _on(m, T, W, D, f, u, 0, dw + .024, dh + .012, .004, 'green' if k == 'door' else 'wall2'); _on(m, T, W, D, f, u - dw * .24, .004, dw * .52, dh, .006, 'wall2'); _on(m, T, W, D, f, u + dw * .24, .004, dw * .52, dh, .007, k)
        _on(m, T, W, D, f, u + .004, dh + .016, dw + .07, .011, .014, 'wood')                 # 门上一根横木
    for f, u, z, s in wins: _on(m, T, W, D, f, u, z - .006, s + .016, s + .014, .004, 'green'); _on(m, T, W, D, f, u, z, s, s, .006, 'dark'); _on(m, T, W, D, f, u, z - .012, s + .026, .009, .012, 'wall')
def _on(m, T, W, D, f, u, z, w, h, out, k):
    """贴在墙上的一块：f 是哪面墙，u 是沿墙的位置，z 是离地多高，out 是凸出来多少"""
    b = {'s': (u - w / 2, u + w / 2, -D - out, -D + .002), 'e': (W - .002, W + out, u - w / 2, u + w / 2), 'w': (-W - out, -W + .002, u - w / 2, u + w / 2)}[f]
    g = G(*T(0, 0)); solid(m, k, T, *b, lambda *_: z + g, lambda *_: z + h + g)

# ---------- 木头 ----------
def post(m, x, y, h, t=.022, k='wood', a=0, lean=(0, 0)):
    z = G(x, y); ca, sa = math.cos(a), math.sin(a); q = [(x + (ca * i - sa * j) * t / 2, y + (sa * i + ca * j) * t / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.add(k, [(p[0] - lean[0] * .5, p[1] - lean[1] * .5, -.15) for p in q] + [(p[0] + lean[0], p[1] + lean[1], z + h) for p in q], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def gate(m, x, y, a, w, h, t=.021, k='wood2', over=.034):
    """高高的方门框：两根立柱一根横梁，没有门板"""
    T = frame(x, y, a); z = G(x, y) + h
    for s in (-1, 1): post(m, *T(s * w / 2, 0), h, t, k, a)
    p, q = T(-w / 2 - over, 0), T(w / 2 + over, 0); m.beam(k, (*p, z - .004), (*q, z + .004), t * 1.1, t * .9)
def hitch(m, x, y, a, w, h=.095):
    """拴驮兽的矮木架：两根粗柱，顶上一根横木"""
    T = frame(x, y, a); z = G(x, y) + h
    for s in (-1, 1): post(m, *T(s * w / 2, 0), h + .012, .026, 'wood', a)
    m.beam('wood2', (*T(-w / 2, 0), z - .034), (*T(w / 2, 0), z - .028), .020, .024)
def fence(m, r, pts, skip=(), board=(), lone=(), h=.098):
    """沿着一串点立桩，桩和桩之间两道横杆。skip 是空着的几档，board 是钉满板子的几档，lone 是只剩一道杆的"""
    n = len(pts)
    for i, (x, y) in enumerate(pts): post(m, x, y, h + r.uniform(-.010, .024), r.uniform(.017, .022), 'plank' if r.random() < .16 else 'wood', r.uniform(-.2, .2), (r.uniform(-.009, .009), r.uniform(-.009, .009)))
    for i in range(n - 1):
        if i in skip: continue
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; L = math.hypot(x1 - x0, y1 - y0); ex, ey = (x1 - x0) / L * .010, (y1 - y0) / L * .010; p, q = (x0 - ex, y0 - ey), (x1 + ex, y1 + ey); g0, g1 = G(*p), G(*q)
        if i in board:
            for j in range(4): k = 'plank' if r.random() < .3 else 'wood2' if r.random() < .5 else 'wood'; z = .004 + j * .0255; m.beam(k, (*p, z + g0 + r.uniform(-.002, .002)), (*q, z + g1 + r.uniform(-.002, .002)), .012, .0225)
        else:
            for z in ((.034, .074) if i not in lone else (.070,)): m.beam('wood' if r.random() < .75 else 'plank', (*p, z + g0 + r.uniform(-.006, .006)), (*q, z + g1 + r.uniform(-.006, .006)), .013, .016)
def ring(cx, cy, rx, ry, a0, a1, step=.088, wob=.07, ph=0.):
    """弯弯的一段圈：从角 a0 到 a1（度），按弧长等距取桩位"""
    P = []
    for i in range(241): t = math.radians(a0 + (a1 - a0) * i / 240); q = 1 + wob * math.sin(2 * t + ph) + wob * .6 * math.sin(3 * t + ph * 2.3); P.append((cx + rx * q * math.cos(t), cy + ry * q * math.sin(t)))
    S = [0]
    for p, q in zip(P, P[1:]): S.append(S[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    n = max(1, round(S[-1] / step)); out = []; j = 0
    for i in range(n + 1):
        while j < 240 and S[j] < S[-1] * i / n - 1e-9: j += 1
        out.append(P[j])
    return out

# ---------- 驮兽 ----------
def beast(m, r, x, y, a, s=.068, down=False):
    """从上往下看：后身大、肩窄，头小，一对弯角往两边撇；a 是头朝哪（弧度，0 朝东）"""
    T = frame(x, y, a); z = G(x, y); k = 'beast' if r.random() < .7 else 'beast2'; R = []; n = 9
    for t, w, c, hh in ((-.50, .07, .40, .08), (-.42, .20, .41, .17), (-.20, .27, .41, .22), (.05, .25, .43, .22), (.24, .20, .47, .20), (.38, .11, .47, .12)):
        R.append([(*T(t * s, w * s * math.cos(i * math.tau / n)), z + s * (c + hh * math.sin(i * math.tau / n))) for i in range(n)])
    for p, q in zip(R, R[1:]): m.add(k, p + q, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    m.add(k, R[0], [tuple(range(n))]); m.add(k, R[-1], [tuple(range(n))[::-1]])
    for t in (-.34, .20):
        for w in (-.13, .13): q = T(t * s, w * s); m.box(k, *q, -.05, s * .12, s * .11, .05 + z + s * .36, a)
    hz = z + s * (.24 if down else .47); hx = .50; q = T(hx * s, 0); m.box(k, *q, hz - s * .10, s * .26, s * .19, s * .20, a); q = T((hx + .02) * s, 0); m.box('cloth', *q, hz + s * .09, s * .21, s * .17, s * .05, a)
    for w in (-1, 1):
        P = [T(.46 * s, w * .06 * s), T(.45 * s, w * .30 * s), T(.55 * s, w * .45 * s), T(.70 * s, w * .42 * s)]; Z = [hz + s * .06, hz + s * .08, hz + s * .13, hz + s * .20]
        for i in range(3): m.beam('horn', (*P[i], Z[i]), (*P[i + 1], Z[i + 1]), s * (.13 - .03 * i), s * .11)

# ---------- 石头、草、树 ----------
def rock(m, r, x, y, R, h, k='stone', ax=1.0, a=0, n=9, top=.80, up=0.):
    """贴地的石板（h 小）或大圆石（h 大）：外沿往下斜着埋进地里"""
    J = [r.uniform(.68, 1.22) for _ in range(n)]; T = frame(x, y, a); z = G(x, y) + up; ringz = lambda f, h_, j: [(*T(R * f * J[i] * math.cos(i * math.tau / n) * ax, R * f * J[i] * math.sin(i * math.tau / n)), z + h_ + r.uniform(-j, j)) for i in range(n)]
    V = ringz(1.10, -.07, 0) + ringz(1.0, h * .45, h * .12) + ringz(top, h, h * .10) + [(*T(R * r.uniform(-.1, .1), R * r.uniform(-.1, .1)), z + h * 1.04)]
    m.add(k, V, [(g * n + i, g * n + (i + 1) % n, g * n + n + (i + 1) % n, g * n + n + i) for g in (0, 1) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)])
def blob(m, r, x, y, z, s, k, f=.8):
    """一团叶子：歪歪扭扭的多面体"""
    n = 6; a = r.uniform(0, 2); q = lambda p, h: [(x + s * p * r.uniform(.75, 1.25) * math.cos(a + i * math.tau / n + h), y + s * p * r.uniform(.75, 1.25) * math.sin(a + i * math.tau / n + h), z + s * f * h * r.uniform(.8, 1.2)) for i in range(n)]
    V = [(x, y, z - s * f)] + q(.85, -.45) + q(.95, .25) + [(x + s * r.uniform(-.2, .2), y + s * r.uniform(-.2, .2), z + s * f)]
    m.add(k, V, [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + i, 1 + (i + 1) % n, 1 + n + (i + 1) % n, 1 + n + i) for i in range(n)] + [(1 + n + i, 1 + n + (i + 1) % n, 1 + 2 * n) for i in range(n)])
def tree(m, r, x, y, h, R, n=420, lean=(0, 0)):
    """大圆树：一根斜着分杈的干，树冠由几大簇叶子攒成，簇和簇之间有缺口；朝天朝北的叶子颜色浅一档"""
    z = G(x, y); cx, cy, cz = x + lean[0], y + lean[1], z + h - R * .66; fork = (x + lean[0] * .5, y + lean[1] * .5, z + h * .30); m.beam('trunk', (x, y, -.1), fork, R * .25, .02)
    C = [(cx, cy, cz + R * .22, R * .60)] + [(cx + R * .56 * math.cos(i * 1.257 + x * 5) * r.uniform(.85, 1.15), cy + R * .56 * math.sin(i * 1.257 + x * 5), cz + R * r.uniform(-.22, .12), R * r.uniform(.40, .54)) for i in range(5)]
    for q in C[1:4]: m.beam('trunk', fork, (q[0], q[1], q[2] - R * .1), .020, .016)
    for i in range(n):
        X, Y, Z, q = C[0] if r.random() < .3 else r.choice(C[1:]); u = r.uniform(-.55, 1); t = r.uniform(0, math.tau); w = math.sqrt(1 - u * u); f = r.uniform(.78, 1.08)
        blob(m, r, X + q * w * f * math.cos(t), Y + q * w * f * math.sin(t), Z + q * .8 * u * f, R * r.uniform(.085, .15), 'leaf2' if u + .45 * w * math.sin(t) + r.uniform(-.35, .35) > .62 else 'leaf', .6)
def track(m, r, pts, k='dirt', up=.012):
    """土路：中间略微拱起，两边斜着埋进地里，露多宽由地面的起伏定，所以边是自然的"""
    P = []
    for (x0, y0, w0), (x1, y1, w1) in zip(pts, pts[1:]):
        n = max(1, round(math.hypot(x1 - x0, y1 - y0) / .016)); P += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, w0 + (w1 - w0) * i / n) for i in range(n)]
    P.append(pts[-1]); V = []; n = len(P)
    for i, (x, y, w) in enumerate(P):
        (xa, ya, _), (xb, yb, _) = P[max(0, i - 1)], P[min(n - 1, i + 1)]; L = math.hypot(xb - xa, yb - ya); nx, ny = (yb - ya) / L, -(xb - xa) / L; end = -.03 if i in (0, n - 1) else 0; wa, wb = (w * min(1, .35 + min(i, n - 1 - i) * .17) * (1 + .24 * math.sin(i * .31 + j + x * 9) + .14 * math.sin(i * .83 + j * 2) + r.uniform(-.04, .04)) for j in (0, 2))
        for o, z in ((-wa * 1.25, -.045), (-wa, .001), (-wa * .5, up), (wb * .5, up), (wb, .001), (wb * 1.25, -.045)): X, Y = x + nx * o, y + ny * o; V.append((X, Y, G(X, Y) + z + end))
    m.add(k, V, [(i * 6 + j, i * 6 + j + 1, i * 6 + j + 7, i * 6 + j + 6) for i in range(n - 1) for j in range(5)])
def bush(m, r, x, y, s):
    for i in range(20): t = r.uniform(0, math.tau); u = r.uniform(.1, 1); q = s * .85 * math.sqrt(1 - u * u * .9); blob(m, r, x + q * math.cos(t), y + q * math.sin(t), G(x, y) + s * 1.05 * u, s * r.uniform(.26, .40), 'bush2' if u > .55 and r.random() < .6 else 'bush')
def tuft(m, r, x, y, s):
    for i in range(6): a = r.uniform(0, math.tau); q = r.uniform(.1, .5) * s; X, Y = x + q * math.cos(a), y + q * math.sin(a); z = G(X, Y); m.add('grass', [(X - .007, Y, z - .03), (X + .007, Y, z - .03), (X, Y + .009, z - .03), (X + .6 * q * math.cos(a), Y + .6 * q * math.sin(a), z + s * r.uniform(.8, 1.3))], [(0, 1, 3), (1, 2, 3), (2, 0, 3)])

def yard(m, r, cx, cy, rx, ry, k='dust', up=.012, n=44):
    """圈里被踩秃的干草地：中间略拱，边上斜着埋进地里，边缘由地面起伏咬出来，不是一块圆垫子"""
    p = r.uniform(0, 6); E = [1 + .13 * math.sin(3 * t + p) + .09 * math.sin(5 * t + 2 * p) + .06 * math.sin(11 * t + p) + r.uniform(-.05, .05) for t in (i * math.tau / n for i in range(n))]; V = []
    for q, z in ((1.12, -.05), (.94, -.004), (.80, up * .7), (.60, up), (.40, up), (.20, up)):
        for i in range(n): t = i * math.tau / n; X, Y = cx + rx * q * E[i] * math.cos(t), cy + ry * q * E[i] * math.sin(t); V.append((X, Y, G(X, Y) + z + (.004 * math.sin(X * 31 + p) * math.sin(Y * 37) if z > 0 else 0)))
    V.append((cx, cy, G(cx, cy) + up)); m.add(k, V, [(g * n + i, g * n + (i + 1) % n, g * n + n + (i + 1) % n, g * n + n + i) for g in range(5) for i in range(n)] + [(5 * n + i, 5 * n + (i + 1) % n, 6 * n) for i in range(n)])
def heap(m, r, x, y, R, h):
    """一堆草料"""
    n = 12; V = []
    for q, z in ((1.05, -.1), (1.0, .10), (.84, .48), (.55, .82), (.22, 1.0)):
        for i in range(n): t = i * math.tau / n; f = q * r.uniform(.88, 1.12); V.append((x + R * f * math.cos(t), y + R * f * .85 * math.sin(t), G(x, y) + h * z * r.uniform(.92, 1.08) if z > 0 else -.1))
    F = [(g * n + i, g * n + (i + 1) % n, g * n + n + (i + 1) % n, g * n + n + i) for g in range(4) for i in range(n)] + [tuple(range(4 * n, 5 * n))]; m.add('hay', V, [q for i, q in enumerate(F) if i % 3]); m.add('hay2', list(V), [q for i, q in enumerate(F) if not i % 3])
def sign(m, x, y, a, w=.24, h=.135):
    """官方图右前方那面圆木拼的板墙，上面画着一头驮兽"""
    T = frame(x, y, a); z = G(x, y); n = 6
    for i in range(n): m.beam('plank', (*T(-w / 2, 0), z + .004 + i * h / n), (*T(w / 2, 0), z + .004 + i * h / n), .016 + .005 * (i % 2), h / n - .003)
    for s in (-1, 1): post(m, *T(s * (w / 2 + .008), 0), h + .035, .026, 'wood2', a)
    Q = lambda u, v: (*T(u * w, -.0125), z + v * h); face = lambda *P: m.add('wood2', [Q(*p) for p in P], [tuple(range(len(P)))])
    face((-.27, .40), (-.20, .34), (.06, .34), (.15, .46), (.13, .70), (.0, .76), (-.20, .70), (-.27, .58)); face((.10, .50), (.24, .40), (.29, .47), (.21, .70), (.11, .70))                        # 身子、头
    for u in (-.23, -.15, .02, .09): face((u, .12), (u + .045, .12), (u + .05, .42), (u - .005, .42))
    for P in (((.12, .66), (.06, .86), (.12, .95)), ((.20, .68), (.29, .84), (.26, .95))):
        for p, q in zip(P, P[1:]): m.beam('wood2', Q(*p), Q(*q), .005, .009)

def build(m):
    r = random.Random(69); A = math.radians(-9)
    # 屋子：左边一间单独的小白屋，中间一间最大的，接着一间矮的、一间高的，右后还露出一间
    house(m, r, .17, .33, A, .34, .25, .165, sv=.20, doors=(('s', .055, .056, .092, 'door'),), wins=(('s', -.10, .062, .030), ('e', .02, .07, .034)), patch=(('s', .125, .03, .05, .022, 'wall2'), ('e', -.06, .02, .06, .02, 'stain')))
    house(m, r, .440, .235, A, .22, .20, .118, red='', doors=(('s', .055, .044, .080, 'door'),), patch=(('s', -.07, .035, .034, .018, 'stain'), ('s', -.02, .016, .05, .014, 'wall2')))
    house(m, r, .635, .34, A, .19, .26, .188, su=-.26, wins=(('s', .02, .10, .028), ('e', -.03, .06, .030)), patch=(('s', -.05, .03, .045, .02, 'wall2'),))
    house(m, r, .87, .47, A, .20, .18, .120, sv=.14, wins=(('s', -.03, .055, .028),))
    house(m, r, -.47, .42, math.radians(-5), .24, .19, .120, sv=.12, red='s', doors=(('s', .03, .050, .076, 'blue'),), patch=(('s', -.07, .04, .04, .018, 'wall2'),))
    T = frame(.440, .235, A); m.beam('wood', (*T(-.07, -.112), .035), (*T(.02, -.112), .035), .018, .010)                       # 矮屋墙根的长凳
    fence(m, r, [(.340, .165), (.340, .245)], board=(0,)); fence(m, r, [(.755, .28), (.83, .30), (.90, .335)], board=(0,), lone=(1,))         # 屋子之间的木板墙
    for i in range(9):                                                                       # 屋前一排灌木
        if i != 3: bush(m, r, .04 + i * .070 + r.uniform(-.008, .008), .050 - i * .010 + r.uniform(-.008, .008), r.uniform(.038, .046))
    # 栅栏圈
    P1 = ring(-.57, -.20, .33, .25, 75, 398, ph=.6); fence(m, r, P1, skip=(5, 6, 12), board=(1, 2, 16), lone=(8, 14))
    P2 = ring(-.24, -.70, .22, .16, 120, 405, ph=2.1); fence(m, r, P2, skip=(4,), board=(6, 7), lone=(2,))
    P3 = ring(.565, -.39, .225, .175, 165, 460, ph=4.0); fence(m, r, P3, skip=(3, 8), board=(10, 11), lone=(5,))
    P4 = ring(-.765, .28, .13, .11, 30, 300, ph=1.0); fence(m, r, P4, skip=(3,), lone=(1,))
    yard(m, r, -.57, -.19, .29, .21); yard(m, r, -.24, -.69, .18, .125, 'dust2'); yard(m, r, .565, -.38, .19, .14); yard(m, r, -.765, .28, .10, .085, 'dust2'); yard(m, r, -.18, .30, .085, .22, 'dust2', .010)
    # 方门框
    gate(m, .15, -.80, .04, .29, .23); gate(m, -.17, .12, -.06, .19, .25); gate(m, -.20, .50, .08, .16, .20, .019); gate(m, -.37, -.02, -.45, .18, .21); gate(m, .47, -.22, .30, .19, .22)
    for x, y, a, w in ((-.10, -.36, .12, .15), (.38, -.58, -.10, .13), (-.72, -.64, .12, .15), (.36, -.79, .0, .085)): hitch(m, x, y, a, w)
    post(m, .36, -.785, .105, .020)
    for x, y, h in ((.06, -.44, .13), (.78, -.74, .10)): post(m, x, y, h, .024)
    sign(m, .56, -.80, -.06)
    # 土路和石头
    for k, up, P in (('dirt', .013, [(.07, -.99, .08), (.12, -.91, .10), (.17, -.80, .085), (.17, -.71, .06)]), ('dirt', .012, [(.17, -.66, .05), (.18, -.56, .065), (.20, -.44, .060), (.22, -.34, .05)]), ('dirt', .014, [(.21, -.31, .05), (.24, -.20, .075), (.20, -.10, .085), (.12, -.05, .06)]),
                     ('dirt2', .011, [(.05, -.06, .035), (-.05, -.03, .045), (-.12, .04, .035)]), ('dirt2', .011, [(.30, -.11, .03), (.38, -.12, .04), (.46, -.19, .03)]), ('dirt', .011, [(-.03, -.95, .035), (-.10, -.93, .045), (-.16, -.95, .03)])): track(m, r, P, k, up)
    for i in range(34):                                                                      # 左前一道露头的白石头，大小混着，往右越来越碎
        t = i / 33; x, y = -.90 + .56 * t, -.57 + .03 * t + .035 * math.sin(t * 9); q = r.random(); rock(m, r, x + r.uniform(-.03, .03), y + r.uniform(-.05, .05), (.048 if q > .75 else .030 if q > .35 else .019) * r.uniform(.85, 1.15), r.uniform(.012, .026), r.choice(('stone', 'stone2', 'stone2')) if q < .75 else 'stone', r.uniform(1.1, 1.8), r.uniform(-.3, .5), 8, r.uniform(.6, .85))
    for x, y, R, h in ((.38, -.94, .075, .018), (.47, -1.0, .055, .016), (.40, -1.02, .05, .020), (.44, -.885, .034, .040), (-.05, -.96, .05, .016), (-.12, -.99, .035, .022), (.33, .0, .05, .012), (.05, -.22, .045, .014), (.02, -.27, .03, .022), (.30, -.44, .035, .02)): rock(m, r, x, y, R, h, 'stone' if r.random() < .75 else 'stone2', 1.5, r.uniform(-.2, .5), 9)
    # 树
    tree(m, r, .96, -.03, .36, .185, 560, (-.045, .02)); tree(m, r, .42, .56, .28, .14, 380); tree(m, r, .73, .64, .24, .115, 300)
    # 驮兽
    for x, y, a in ((-.71, -.13, 60), (-.62, -.21, 75), (-.55, -.10, 50), (-.49, -.23, 95), (-.73, -.27, 40), (-.42, -.14, 70), (-.60, -.32, 80), (-.28, -.68, 100), (-.17, -.73, 80), (.52, -.33, 150), (.63, -.40, 130), (.50, -.45, 170), (-.775, .27, 85), (-.03, -.28, 160), (-.46, -.31, 110)): beast(m, r, x, y, math.radians(a), r.uniform(.068, .077), r.random() < .3)
    path = [(-.30, .04), (-.17, .16), (-.19, .32), (-.20, .52), (-.15, .70), (-.05, .86), (.03, 1.02)]; N = len(path) - 1
    for q, o in ((.03, 0), (.12, .01), (.20, -.02), (.29, .02), (.40, -.01), (.47, .02), (.60, -.03), (.63, .04), (.71, 0), (.83, -.02), (.86, .045), (.97, 0)):
        i = min(int(q * N), N - 1); f = q * N - i; p0, p1 = path[i], path[i + 1]; a = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); beast(m, r, p0[0] + (p1[0] - p0[0]) * f + o * math.sin(a), p0[1] + (p1[1] - p0[1]) * f - o * math.cos(a), a + r.uniform(-.2, .2), r.uniform(.068, .077))
    # 草料堆、枯草
    heap(m, r, -.585, .135, .060, .060); heap(m, r, -.75, -.06, .034, .032)
    for p in P1[::2] + P2[::2] + P3[::2]: tuft(m, r, p[0] + r.uniform(-.03, .03), p[1] - .02 + r.uniform(-.02, .02), r.uniform(.026, .040))
    for i in range(16): tuft(m, r, r.uniform(-.88, -.42), r.uniform(-.62, -.47), r.uniform(.030, .046))

"""泽地部族的集市（萨米配城）。照《大地巡旅》5_187 页顶那张和 Avg_bg_40_g5_samitribe 搭：
一棵没有叶子的巨树，折板屋一层层绑在树干上；四周架在浅水草甸上的折板屋、散开的长木板、细桩子。
一座折板屋 = 一条折线 + 两块平直的大木板 + 一个三角开口（里头一点火）+ 一个木平台。所有板子都是平面，没有曲线。"""
from citykit import *
MAT = {
    'w1': ('#816149', .8, 0), 'w2': ('#a06f49', .75, 0), 'w3': ('#bd7647', .7, 0), 'w4': ('#7a6a5c', .85, 0), 'w5': ('#694a36', .85, 0), 'w6': ('#88735f', .8, 0), 'w7': ('#5c4d42', .9, 0),      # 屋面板：旧木、新一点、迎光、风化灰、深
    'trim': ('#c98652', .7, 0), 'under': ('#3b2a20', .9, 0), 'rib': ('#6b4a34', .85, 0), 'deep': ('#241a14', .95, 0),
    'deck': ('#674836', .9, 0), 'deck2': ('#795339', .85, 0), 'deck3': ('#4c382b', .9, 0), 'walk': ('#5b4334', .9, 0), 'walk2': ('#73543f', .85, 0),
    'post': ('#4a3527', .9, 0), 'pole': ('#9a7657', .8, 0), 'rope': ('#5a4638', .9, 0),
    'bark': ('#6a5a4d', .9, 0), 'barkd': ('#2c241f', 1, 0), 'barkl': ('#8b7867', .85, 0), 'twig': ('#8e7c6b', .85, 0),
    'snow': ('#dfe1e7', .8, 0), 'snow2': ('#aeb6c4', .85, 0), 'fir': ('#18232b', 1, 0), 'fir2': ('#1f2c31', 1, 0),
    'red': ('#9e484b', .7, .12), 'fire': ('#ff9d48', .7, 2.4), 'ember': ('#ec7f33', .8, 1.0), 'hull': ('#4a3527', .8, 0)}
TX, TY = .03, .13                                                                     # 巨树的位置

# 脚下的地势（从 ground.npz 量的，百分之一半径；行是 y 从 1.2 到 -1.2，列是 x 从 -1.2 到 1.2，隔 .2）。只用来定平台和桩子多高
GT = [[-7, -6, -6, -10, -6, -6, -5, -3, -1, 1, 2, 5, 8], [-6, -6, -7, -8, -10, -5, -3, -2, -1, 2, 5, 6, 10], [-7, -8, -7, -6, -4, -7, -2, 0, 1, 3, 5, 7, 13], [-8, -8, -7, -5, -3, -2, 1, 1, 3, 4, 4, 6, 8], [-8, -7, -7, -5, -2, -1, 0, 1, 4, 4, 4, 7, 11], [-6, -5, -5, -3, -2, 0, 1, 2, 4, 4, 5, 9, 11], [-4, -3, -2, -2, 0, 0, 2, 0, 2, 3, 5, 9, 9], [-5, -2, -1, -2, -2, -1, -1, 0, 1, 3, 5, 7, 17], [-4, -3, -3, -2, -2, -2, 0, 0, 0, 2, 5, 6, 10], [-6, -7, -7, -7, -7, -2, -1, -1, 1, 2, 4, 8, 25], [-3, -7, -7, -7, -7, -7, 0, 0, 2, 4, 3, 16, 35], [-1, -4, -7, -7, -7, -7, 1, 0, 1, 2, 10, 25, 40], [-1, 0, 0, 0, 1, 4, 8, 8, 4, 10, 21, 27, 20]]
WATER = -0.067
def gz(x, y):
    u = max(0, min(11.999, (x + 1.2) / .2)); v = max(0, min(11.999, (1.2 - y) / .2)); i, j = int(u), int(v); u -= i; v -= j
    return ((GT[j][i] * (1 - u) + GT[j][i + 1] * u) * (1 - v) + (GT[j + 1][i] * (1 - u) + GT[j + 1][i + 1] * u) * v) / 100

add = lambda a, b, t=1: (a[0] + b[0] * t, a[1] + b[1] * t, a[2] + b[2] * t)
sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2])
mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
size = lambda a: math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) or 1e-9
def unit(a): l = size(a); return (a[0] / l, a[1] / l, a[2] / l)

def tube(m, k, P, R, n=6, cap=True):
    """沿一串点拉的圆管，每个点一个粗细：树枝、树根、桩子"""
    V = []; F = []; u = None
    for i, p in enumerate(P):
        d = unit(sub(P[min(i + 1, len(P) - 1)], P[max(i - 1, 0)])); u = unit(cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))) if u is None else unit(sub(u, tuple(q * (u[0] * d[0] + u[1] * d[1] + u[2] * d[2]) for q in d))); w = cross(d, u)
        for j in range(n): a = j * 2 * math.pi / n; V.append(add(add(p, u, R[i] * math.cos(a)), w, R[i] * math.sin(a)))
    for i in range(len(P) - 1): F += [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for j in range(n)]
    if cap: F += [tuple(range(n))[::-1], tuple(range(len(V) - n, len(V)))]
    m.add(k, V, F)
def gnarl(m, P, R, r):
    """带棱沟的粗枝：和树干一样，沟里深、棱上亮"""
    n = 21; V = []; u = None; ph = [r.uniform(.86, 1.06) for _ in range(7)]
    for i, p in enumerate(P):
        d = unit(sub(P[min(i + 1, len(P) - 1)], P[max(i - 1, 0)])); u = unit(cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))) if u is None else unit(sub(u, tuple(q * (u[0] * d[0] + u[1] * d[1] + u[2] * d[2]) for q in d))); w = cross(d, u)
        for j in range(n): a = j * 2 * math.pi / n + i * .16; q = R[i] * (.80 if j % 3 == 0 else 1.0) * ph[j // 3]; V.append(add(add(p, u, q * math.cos(a)), w, q * math.sin(a)))
    for k, js in (('barkd', (0,)), ('bark', (1, 2))): m.add(k, V, [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(len(P) - 1) for j in range(n) if j % 3 in js])
    m.add('bark', V[-n:], [tuple(range(n))])
def stick(m, k, p, q, w): tube(m, k, [p, q], [w / 2, w / 2 * .8], 4)
def board(m, k, p, q, w, t, roll=0):
    """两点之间一块长木板，p、q 是板面中线；w 宽，t 厚；roll 让板子往一边歪"""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1e-6; nx, ny = -dy / L * w / 2, dx / L * w / 2; e = roll * w / 2
    T = [(p[0] - nx, p[1] - ny, p[2] - e), (q[0] - nx, q[1] - ny, q[2] - e), (q[0] + nx, q[1] + ny, q[2] + e), (p[0] + nx, p[1] + ny, p[2] + e)]
    m.add(k, [(x, y, z - t) for x, y, z in T] + T, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)])

# ---------- 折板屋 ----------
def plate(m, r, A, B, C, p, s, pal, snow=.2, ribs=3, under='under'):
    """一块平直的大木板。A→B 是折线（后→前），C 是前外角，后外角由 p 定（所以永远是平面）。板子由顺着折线的长条拼成，每条再断成两三截；底面是深色加几根椽子"""
    D = add(A, sub(C, B), p); N = unit(cross(sub(B, A), sub(D, A))); N = N if N[2] > 0 else (-N[0], -N[1], -N[2]); W = size(sub(C, B)); n = max(3, round(W / .042)); t = .012
    pal = pal[0 if N[0] * .45 + N[1] * .6 + N[2] * .3 > .24 else 1]; P = lambda u, v, h=0: add(mix(mix(A, D, v), mix(B, C, v), u), N, h)
    m.add(under, [P(0, 0, -t), P(1, 0, -t), P(1, 1, -t), P(0, 1, -t)], [(0, 1, 2, 3)])
    for i in range(n):
        v0, v1 = i / n, (i + 1) / n - .06 / n; cut = sorted([0, 1] + [r.uniform(.15, .85) for _ in range(r.choice((1, 1, 2)))]); h0 = r.uniform(0, .004)
        for a, b in zip(cut, cut[1:]):
            h = h0 + r.uniform(0, .003); k = r.choices(pal[0], pal[1])[0]; q = [P(a + .004, v0), P(b - .004, v0), P(b - .004, v1), P(a + .004, v1)]
            m.add(k, [add(c, N, -t) for c in q] + [add(c, N, h) for c in q], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    e = min(.009, .022 * s)                                                                         # 前沿和外沿各压一条厚边：影子里看得见的那条直边
    for a, b, k in (((1, -.01), (1, 1.02), r.choice(('w3', 'trim', 'w2'))), ((-.02, 1), (1.01, 1), 'w5')):
        q0, q1 = P(*a), P(*b); d = unit(cross(N, sub(q1, q0))); V = [add(add(q, d, o * e), N, z) for q in (q0, q1) for o, z in ((-1, -t - .003), (1, -t - .003), (1, .004), (-1, .004))]; m.add(k, V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)])
    for i in range(ribs):                                                              # 底下的椽子：板子翘得陡的时候从南边看得到
        u = .16 + .72 * i / max(1, ribs - 1); q = [P(u - .02, .04, -t - .001), P(u + .02, .04, -t - .001), P(u + .02, .96, -t - .001), P(u - .02, .96, -t - .001)]; m.add('rib', q + [add(c, N, -.012) for c in q], [(4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5)])
    for _ in range(r.choice((1, 2, 2, 3)) if snow else 0):                                # 碎雪：几块不规则的斑，积在后半截和折线边上
        u, v = r.random() ** 1.4 * .62, r.uniform(.0, 1) ** 1.2; a, b = r.uniform(.10, .24), r.uniform(.12, .26) * min(1.4, .22 / W); g = [r.uniform(.45, 1.15) for _ in range(11)]
        q = [P(max(.0, min(.96, u + a * g[j] * math.cos(j * .5712))), max(.01, min(.97, v + b * g[j] * math.sin(j * .5712))), .009) for j in range(11)]; m.add('snow', q, [tuple(range(11))])
    return P

PALS = [((('w1', 'w2', 'w5'), (5, 3, .7)), (('w1', 'w5', 'w2'), (5, 3, .5))), ((('w4', 'w6', 'w1'), (5, 3, 1)), (('w4', 'w7', 'w1'), (5, 3, 1))), ((('w2', 'w3', 'w1'), (5, 3, 1)), (('w1', 'w2', 'w5'), (4, 3.4, 1)))]
# 上面三套：旧木、风化灰、新一点的木。每套两档，朝东朝北迎光的那块用亮的，另一块用暗的，折痕才看得出
HOOD = ((-.42, -.52, .10), (-.32, .46, .20), (.24, .62, 1.40), .34), ((-.84, .20, .0), .55)
def shape(kind, r, flip):
    """折线后端 A、前端 B、左右两块的前外角和后外角比例。单位是屋子的长"""
    j = lambda q: r.uniform(-q, q); f = -1 if flip else 1
    if kind == 'tent': A, B, L, R = (-.60, 0, .20), (.80 + j(.05), j(.05), .72 + j(.05)), ((.02, .66, .02), .16), ((.10, -.60, .26 + j(.05)), .20)                      # 帐篷：一块拖到地，一块短的翘着
    elif kind == 'lean': A, B, L, R = (-.60, -.20, .26), (.76, -.22, .46 + j(.04)), ((.16, .82, .88 + j(.06)), .24), ((.02, -.70, .02), .20)                     # 斜搭：一大块往外翘成尖角，一小块垂下去
    elif kind == 'horn': A, B, L, R = (-.55, -.06, .16), (.72, -.10, .36), ((.26, .46, 1.20 + j(.05)), .26), ((.06, -.68, .22), .22)                          # 立起来的一大块，看得到底下的椽子
    else: A, B, L, R = (-.50, 0, .42), (.95, j(.04), .22), ((.06, .74, .84 + j(.05)), .24), ((.10, -.70, .62 + j(.05)), .28)                                     # 倒折：折线在最低处朝前伸，两边往上翘
    g = lambda q: (q[0], q[1] * f, q[2]); return g(A), g(B), (g(L[0]), L[1]), (g(R[0]), R[1])
def hut(m, r, x, y, z, a, s, kind, pal=0, flip=False, fire=1, snow=.2, tree=None, red=0, posts=True):
    """x,y 平台中心，z 平台面，a 朝向（开口对着的方向），s 屋长。tree=(树心) 时不落地，用斜撑撑在树干上"""
    ca, sa = math.cos(a), math.sin(a); T = lambda q: (x + s * (ca * q[0] - sa * q[1]), y + s * (sa * q[0] + ca * q[1]), z + s * q[2]); A, B, (L, pl), (R, pr) = shape(kind, r, flip); pal = PALS[pal]
    n = max(5, round(s * .92 / .042)); w = .92 / n                                      # 平台：顺着朝向的一排板，前头参差
    for i in range(n):
        v = -.46 + w * (i + .5); f = .70 + r.uniform(-.09, .09); board(m, r.choices(('deck', 'deck2', 'deck3'), (4, 2.2, 2))[0], T((-.46 + r.uniform(-.05, .05), v, r.uniform(-.008, .008))), T((f, v, r.uniform(-.012, .012))), w * s * .90, .014)
    for u in (-.36, .10, .56): board(m, 'post', T((u, -.48, -.05)), T((u, .48, -.05)), .016, .018)                      # 托着平台的横梁
    if tree is None:
        for u in (-.36, .08, .56):
            for v in (-.42, -.14, .14, .42):
                p = T((u + r.uniform(-.04, .04), v, -.05)); stick(m, 'post', (p[0] + r.uniform(-.012, .012), p[1] + r.uniform(-.012, .012), -.3), p, .017)
    else:
        for v in (-.36, 0, .36): p = T((.46, v, -.06)); q = T((-.40, v * .3, -.06)); stick(m, 'rib', (q[0], q[1], q[2] - s * .66), p, .020)
    if kind == 'hood':                                                              # 5_187 左上那种：一大块板从后面掀起来立着，朝我们这面看得见椽子和火光；另一小块往后垂
        g = -1 if flip else 1; (A, B, C, p), (E, pe) = HOOD; F = lambda q: T((q[0], q[1] * g, q[2])); plate(m, r, F(A), F(B), F(C), p, s, pal, snow, 5, 'w5'); plate(m, r, F(A), F(B), F(E), pe, s, pal, snow)
        v = A[1] + .1; D3 = (A[0] + p * (C[0] - B[0]), A[1] + p * (C[1] - B[1]), A[2] + p * (C[2] - B[2]))
        for q0, q1 in (((.30, .44, 0), (.17, .60, 1.24)), ((.34, -.10, 0), (-.02, .10, .80)), ((-.05, -.42, 0), (D3[0], D3[1] + .03, D3[2] - .04))): stick(m, 'pole', F(q0), F(q1), .015)
        m.add('ember', [F((-.22, -.22, .01)), F((-.17, .26, .01)), F((-.09, .18, .28)), F((-.15, .06, .24))], [(0, 1, 2, 3)])
        for q, e in (((-.02, .12, 0), .020), ((.16, -.20, 0), .013), ((-.04, -.16, 0), .013)): c = F(q); m.box('fire', c[0], c[1], c[2], e, e, e * 1.7, a, .5)
        if red:
            for i in range(red): c = F(mix(C, mix(A, C, .5), .06 + i * .10)); l = .042 + .02 * (i % 2); m.add('red', [(c[0] - .006, c[1] - .012, c[2] - .01), (c[0] + .006, c[1] - .012, c[2] - .01), (c[0] + .005, c[1] - .012, c[2] - .01 - l), (c[0] - .005, c[1] - .012, c[2] - .01 - l)], [(0, 1, 2, 3)])
        return ()
    # 屋里：一块深色后墙，前面一点火
    g = -1 if flip else 1; uw = {'tent': .40, 'lean': .30, 'horn': .30, 'vee': .30}[kind]; plan = lambda C: ((lambda n: lambda u, v: A[2] - (n[0] * (u - A[0]) + n[1] * (v - A[1])) / n[2])(cross(sub(B, A), sub(C, A))))
    fv = lambda u: A[1] + (B[1] - A[1]) * (u - A[0]) / (B[0] - A[0]); zl, zr = plan(L), plan(R); top = lambda u, v: max(.05, (zl if (v - fv(u)) * L[1] > 0 else zr)(u, v) - .03)                   # 屋面底下有多高
    lo, hi = {'tent': (-.30, .30), 'lean': (-.34, .40), 'horn': (-.34, .32), 'vee': (-.40, .40)}[kind]; vs = sorted([lo + (hi - lo) * i / 6 for i in range(7)] + [fv(uw) * g]); W = [(v * g, min(.62, top(uw, v * g))) for v in vs]
    for (v0, h0), (v1, h1) in zip(W, W[1:]): m.add(r.choice(('w5', 'deck3', 'w7')), [T((uw, v0, 0)), T((uw, v1, 0)), T((uw - .04, v1, h1)), T((uw - .04, v0, h0))], [(0, 1, 2, 3)])
    for c, hw, hh in {'tent': ((0, .15, .34),), 'lean': ((.12, .17, .42),), 'horn': ((.10, .16, .46),), 'vee': ((-.25, .12, .26), (.25, .12, .26))}[kind]:                               # 三角门：里头是火光
        c *= g; hh = min(hh, top(uw, c) * .92); o = r.uniform(-.03, .03); m.add('ember' if fire else 'deep', [T((uw + .012, c - hw, .01)), T((uw + .012, c + hw, .01)), T((uw - .02, c + o + .02, hh)), T((uw - .02, c + o - .02, hh))], [(0, 1, 2, 3)])
        for q in (-1, 1): stick(m, 'post', T((uw + .02, c + q * hw, 0)), T((uw - .015, c + o - q * .02, hh + .03)), .011)
        if fire: p = T((uw + .04, c + r.uniform(-.05, .05), 0)); e = .017 if fire > 1 else .012; m.box('fire', p[0], p[1], p[2], e, e, e * 1.8, a, .5)
    if fire > 1: p = T((uw + .18, r.uniform(-.2, .2), 0)); m.box('fire', p[0], p[1], p[2], .013, .013, .016, a, .6)                  # 台子上另点一盏
    for (C, p), sn in (((L, pl), snow), ((R, pr), snow * .8)): plate(m, r, T(A), T(B), T(C), p, s, pal, sn)
    if s > .30 and kind in ('tent', 'lean'):                                            # 大屋再压一小块折板，横着戳出去
        h = -1 if L[2] > R[2] else 1; h *= 1 if L[1] > 0 else -1; plate(m, r, T((-.66, -.12 * h, .40)), T((-.06, -.02 * h, .58)), T((-.36, .92 * h, .38 + r.uniform(0, .12))), .12, s, pal, snow, 0)
    A3, B3 = T(A), T(B); d = sub(B3, A3); q = [add(A3, d, -.04), add(B3, d, .07)]
    if kind != 'vee': tube(m, 'trim', [add(c, (0, 0, 1), .004) for c in q], [.009, .006], 4)                               # 脊上一根压条，前头戳出去
    if posts:
        for C in (L, R):                                                              # 前角底下的撑杆，有的高出屋顶一截
            if C[2] > .12: p = T((C[0] - .10, C[1] * .86, C[2] - .06)); q = T((C[0] - .04, C[1] * .80, -.02)); stick(m, 'pole', q, p, .015)
        if kind == 'vee': stick(m, 'pole', T((.50, .05, 0)), T((.50, .0, .26)), .015)
    if red:                                                                          # 檐角挂的红编绳
        C = L if L[2] > R[2] else R
        for i in range(red): t = .04 + i * .075; p = mix(T(C), B3, t); l = .040 + .022 * (i % 2); m.add('red', [(p[0] - .006, p[1] - .004, p[2] - .012), (p[0] + .006, p[1] - .004, p[2] - .012), (p[0] + .005, p[1] - .004, p[2] - .012 - l), (p[0] - .005, p[1] - .004, p[2] - .012 - l)], [(0, 1, 2, 3)])
    return add(B3, d, .03), max(T(L), T(R), key=lambda q: q[2])                           # 前尖和最高的那个角，绳子系在这儿

# ---------- 巨树 ----------
RAD = lambda z: .130 + .112 * max(0, 1 - max(z, 0) / 1.05) ** 1.6
AXIS = lambda z: (TX + .035 * math.sin(z * 2.6) , TY + .03 * z)
def trunk(m, r):
    """竖棱和沟：每一列顶点顺着一道棱往上拧，沟里深色，棱上亮；底下张开成爪子"""
    H = [-.3, -.06, .0, .04, .08, .13, .19, .26, .34, .43, .52, .61, .70, .79, .88, .95, 1.00, 1.04, 1.06]; cols = []; g0 = 0
    ws = [r.uniform(.45, 1.7) for _ in range(19)]; t = sum(ws)
    for w in ws:                                                                     # 19 道棱，宽窄不一；每道棱 6 列：沟、坡、棱面、坡
        for f, h in ((0, 0), (.09, .55), (.32, .92), (.55, 1.0), (.78, .82), (.93, .45)): cols.append(((g0 + w * f) / t * 2 * math.pi, h, w))
        g0 += w
    n = len(cols); V = []; ph = r.uniform(0, 6)
    for z in H:
        cx, cy = AXIS(z); f = max(0, .24 - z) / .24 if z < .24 else 0; tw = .75 * z + .09 * math.sin(z * 6 + ph)
        for a, h, w in cols: b = a + tw; dome = 1 if z < 1 else .82 if z < 1.03 else .45 if z < 1.05 else .02; claw = max(0, math.cos(a * 3.5 + ph)) ** 1.6; q = dome * RAD(z) * (.84 + .19 * h * min(1.25, .35 + .7 * w) * (.72 + .38 * math.sin(z * 5.5 + a * 7)) + .035 * math.sin(z * 15 + a * 9)) * (1 + f ** 1.5 * (.10 + .95 * claw)); V.append((cx + q * math.cos(b), cy + q * math.sin(b), z))
    for k, js in (('barkd', (0, 5)), ('bark', (1, 4)), ('barkl', (2, 3))):
        m.add(k, V, [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(len(H) - 1) for j in range(n) if j % 6 in js])
    for a, l in ((-2.5, .34), (-1.9, .26), (-1.25, .30), (-.6, .36), (.1, .3), (2.9, .34), (2.2, .3)):                              # 地上爬开的根
        P = []; R = []
        for i in range(6): t = i / 5; b = a + .35 * math.sin(t * 3 + a * 5); q = .20 + l * t; x, y = AXIS(0)[0] + q * math.cos(b), AXIS(0)[1] + q * math.sin(b); P.append((x, y, max(gz(x, y), 0) + .06 * (1 - t) ** 2 - .01 - .03 * t)); R.append(.050 * (1 - t) + .012)
        gnarl(m, P, R, r); tube(m, 'snow', [add(c, (0, .3, 1), w * .46) for c, w in zip(P, R)][1:], [w * (.68 if i else .2) for i, w in enumerate(R[1:])], 6)
def bough(m, r, p, d, R, L, lv, top):
    """一根枯枝：一节一节扭着走，末梢分叉；像鹿角，先往外再往上收"""
    n = (9, 7, 5)[lv]; P = [p]; W = [R]; ds = []; k = (.30, .36, .42)[lv]
    for i in range(n):
        d = unit((d[0] + r.uniform(-k, k), d[1] + r.uniform(-k, k) * .6, d[2] + r.uniform(-k, k) * .7 + (.10 if i > n * .4 else -.05 if lv == 0 else .04))); p = add(p, d, L / n * r.uniform(.8, 1.2)); P.append(p); W.append(R * (1 - .66 * ((i + 1) / n) ** .8)); ds.append(d)
    if p[2] > top: P = [(x, y, z - (p[2] - top) * (i / n)) for i, (x, y, z) in enumerate(P)]
    if lv: tube(m, 'twig', P, W, (7, 5)[lv - 1])
    else: gnarl(m, P, W, r)
    if lv < 2: b = 3 - lv; tube(m, 'snow', [add(c, (-.1, .25, 1), w * .52) for c, w in zip(P, W)][b:], [w * (.60 if i else .2) for i, w in enumerate(W[b:])], 6)                        # 朝上的一面压一线雪
    if lv < 2:
        side = r.choice((-1, 1))
        for i in range(3 if lv == 0 else 2, n + 1):
            if i == n or r.random() < (.62 if lv == 0 else .5):
                side = -side
                for sgn in ((-1, 1) if i == n else (side,)):
                    e = ds[i - 1]; c = r.uniform(.45, .95) * sgn; q = unit((e[0] * math.cos(c) + e[2] * math.sin(c), e[1] + r.uniform(-.3, .3), -e[0] * math.sin(c) + e[2] * math.cos(c) + .15)); bough(m, r, P[i], q, W[i] * (.85 if i == n else .62), L * r.uniform(.36, .56), lv + 1, top)
def crown(m, r):
    for a, z, tilt, R, L, top in ((3.05, .84, .98, .092, .66, 1.38), (.02, .88, .94, .090, .66, 1.42), (1.7, .93, 1.25, .080, .50, 1.50), (-1.75, .92, 1.32, .084, .48, 1.50), (2.4, .93, 1.12, .074, .56, 1.46)):
        cx, cy = AXIS(z); d = (math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt) * .8, math.sin(tilt)); bough(m, r, (cx + d[0] * .07, cy + d[1] * .07, z), d, R, L, 0, top)
def skirt(m, r, z, a0, a1, w0, w1, drop=.03):
    """绕着树干的一圈挑台：放射状的板，外沿长短不齐，底下有斜撑"""
    n = round((a1 - a0) / .17); cx, cy = AXIS(z); R = RAD(z) * .9
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n; h = (a1 - a0) / n * .46; q = R + w0 + (w1 - w0) * (.5 + .5 * math.sin(i * 1.3)) + r.uniform(-.02, .02); z0, z1 = z + r.uniform(-.004, .004), z - drop + r.uniform(-.006, .006); v = [(cx + b * math.cos(a + g), cy + b * math.sin(a + g), c) for b, g, c in ((R, -h, z0), (q, -h, z1), (q, h, z1), (R, h, z0))]
        m.add(r.choices(('deck', 'deck2', 'deck3', 'w4'), (4, 2, 2, 1))[0], [(X, Y, Z - .014) for X, Y, Z in v] + v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)])
        if i % 2 == 0: stick(m, 'rib', (cx + R * math.cos(a), cy + R * math.sin(a), z - .13), (cx + (q - .02) * math.cos(a), cy + (q - .02) * math.sin(a), z1 - .014), .016)

# ---------- 栈道、散板、杆子、船、树 ----------
def walk(m, r, P, w=.05, gap=.07):
    """一段段搭起来的栈道：有的断开，有的斜着叠，宽窄不一"""
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / .15)); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for i in range(n):
            if r.random() < gap: continue
            for k in range(2 if r.random() < .35 else 1):
                t0, t1 = i / n - .012, (i + 1) / n + .012; o0, o1 = r.uniform(-.014, .014), r.uniform(-.014, .014); zz = lambda t: a[2] + (b[2] - a[2]) * t + r.uniform(-.007, .007) + k * .012; p, q = (a[0] + dx * L * t0 - dy * o0, a[1] + dy * L * t0 + dx * o0, zz(t0)), (a[0] + dx * L * t1 - dy * o1, a[1] + dy * L * t1 + dx * o1, zz(t1)); board(m, r.choices(('walk', 'walk2', 'deck3'), (4, 3, 2))[0], p, q, w * r.uniform(.72, 1.15), .012, r.uniform(-.1, .1))
            t = (i + .5) / n; x, y, z = a[0] + dx * L * t, a[1] + dy * L * t, a[2] + (b[2] - a[2]) * t
            for s in (-1, 1): stick(m, 'post', (x - dy * s * w * .5 + r.uniform(-.01, .01), y + dx * s * w * .5, -.3), (x - dy * s * w * .46, y + dx * s * w * .46, z + (.05 if r.random() < .3 else -.005)), .015)
def fan(m, r, x, y, a, spread, n, L, z, w=.055):
    """5_187 右下那堆：从一处往外散开的长木板，互相压着，中间漏出黑缝"""
    for i in range(n):
        t = (i + .5) / n - .5; b = a + spread * t + r.uniform(-.10, .10); q0, q1 = r.uniform(0, .07), L * r.uniform(.65, 1.1); ox = -math.sin(a) * t * n * w * .62; oy = math.cos(a) * t * n * w * .62; g = z + .010 * (i % 3)
        board(m, r.choices(('deck', 'deck2', 'deck3', 'walk2'), (3, 2, 2, 2))[0], (x + ox + q0 * math.cos(b), y + oy + q0 * math.sin(b), g), (x + ox + q1 * math.cos(b), y + oy + q1 * math.sin(b), g - .015 + r.uniform(-.01, .01)), w * r.uniform(.7, 1.15), .012, r.uniform(-.12, .12))
        for q in (q0 + .03, q1 - .03): X, Y = x + ox + q * math.cos(b), y + oy + q * math.sin(b); stick(m, 'post', (X, Y, -.3), (X, Y, g - .036), .015)
def pole(m, r, x, y, h, k='pole'): z = gz(x, y); stick(m, k, (x, y, -.3), (x + r.uniform(-.045, .045), y + r.uniform(-.03, .03), z + h), .016)
def boat(m, x, y, z, a, L, lamp):
    """两头尖、两头翘的小船"""
    ca, sa = math.cos(a), math.sin(a); n = 8; W = L * .13; V = []; F = []; T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, z + Z)
    for i in range(n + 1): u = i / n * 2 - 1; w = W * (1 - abs(u) ** 2.2); e = .028 + .032 * abs(u) ** 3; V += [T(u * L / 2, -w, e), T(u * L / 2 * .9, -w * .5, -.02), T(u * L / 2 * .9, w * .5, -.02), T(u * L / 2, w, e), T(u * L / 2, -w * .72, e - .006), T(u * L / 2, w * .72, e - .006), T(u * L / 2 * .92, 0, .006)]
    H, I, G = [], [], []
    for i in range(n): b, c = i * 7, i * 7 + 7; H += [(b, c, c + 1, b + 1), (b + 1, c + 1, c + 2, b + 2), (b + 2, c + 2, c + 3, b + 3)]; G += [(b, b + 4, c + 4, c), (b + 5, b + 3, c + 3, c + 5)]; I += [(b + 4, b + 6, c + 6, c + 4), (b + 6, b + 5, c + 5, c + 6)]
    m.add('hull', V, H); m.add('w2', V, G); m.add('deep', V, I)
    if lamp: m.box('fire', *T(L * .18, 0, .01)[:2], z + .02, .016, .016, .024, a)
def fine_boat(m, x, y, z, a, L):
    """推近用：近景那条小船的细版本，位置、朝向、长短不变。船形和里面首屏的长船一样：两头翘，船身一道道搭接的板，横梁上一盏提灯"""
    ca, sa = math.cos(a), math.sin(a); n = 36; k = 11; D = L * .105; B = L * .235; T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, z + Z)
    sheer = lambda u: D * (.62 + .66 * abs(u) ** 2.6); half = lambda u: B / 2 * max(1 - abs(u) ** 2.3, .015) ** .8
    for key, inn in (('hull', 0), ('w7', 1)):
        for sg in (-1, 1):
            V = []
            for i in range(n + 1):
                u = i / n * 2 - 1; top = sheer(u); keel = -.22 * D + (top + .22 * D) * .8 * abs(u) ** 5
                for j in range(k + 1): t = (j + 1) // 2 / ((k + 1) // 2); lip = 1 + (.035 if j % 2 else -.012) * (0 < j < k); w = half(u) * math.sin(t * math.pi / 2) ** .8 * lip * (.93 if inn else 1); h = keel + (top - keel) * (1 - math.cos(t * math.pi / 2)) ** .9; V.append(T(u * L / 2 * (.985 if inn else 1), sg * w, h * (.9 if inn else 1) + (.1 * D if inn else 0)))
            m.add(key, V, [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)])
    for sg in (-1, 1): tube(m, 'w2', [T((i / n * 2 - 1) * L / 2, sg * half(i / n * 2 - 1) * 1.02, sheer(i / n * 2 - 1) + .0003) for i in range(n + 1)], [L * .006] * (n + 1), 5)
    for u in (-.5, -.05, .42): w = half(u) * .96; tube(m, 'w1', [T(u * L / 2, -w, sheer(u) - .0006), T(u * L / 2, w, sheer(u) - .0006)], [L * .009] * 2, 5)
    c = lambda h: T(.42 * L / 2, 0, sheer(.42) + h * L); r = L * .013
    for h0, h1, q in ((0, .005, 1.3), (.046, .050, 1.25), (.050, .056, .8)): tube(m, 'deep', [c(h0), c(h1)], [r * q, r * q * .9], 10)
    tube(m, 'fire', [c(.006), c(.014), c(.026), c(.044)], [r * .5, r * .95, r * .95, r * .4], 10)
def fir(m, r, x, y, h):
    z = gz(x, y) - .02; stick(m, 'fir', (x, y, -.3), (x, y, z + h * .3), .025); n = 9
    for i in range(n):
        t = i / n; q = h * .17 * (1 - t) ** .85 + .008; k = 9; b = r.uniform(0, 6); z0 = z + h * (.10 + .84 * t); V = [(x, y, z0 + h * .16)]
        for j in range(2 * k): a = b + j * math.pi / k; e = q * (1 if j % 2 == 0 else .55) * r.uniform(.85, 1.15); V.append((x + e * math.cos(a), y + e * math.sin(a), z0 - (.02 if j % 2 == 0 else 0)))
        m.add('fir2' if i % 3 == 0 else 'fir', V, [(0, j + 1, (j + 1) % (2 * k) + 1) for j in range(2 * k)])
def crate(m, r, x, y, z, a): s = r.uniform(.022, .032); m.box(r.choice(('deck3', 'w1', 'w5')), x, y, z, s * 1.2, s, s * .8, a)

D = math.radians
# 树上：方位角（0 东，-90 南）、平台高、屋长、折法、哪种木色、左右翻、火
UP = [(-158, .27, .38, 'tent', 0, 1, 2), (-28, .36, .38, 'lean', 2, 1, 2), (-172, .55, .34, 'lean', 0, 0, 1), (-88, .47, .24, 'tent', 2, 0, 1), (-14, .66, .32, 'tent', 1, 0, 1), (-140, .80, .30, 'hood', 2, 1, 1)]
# 地上：离树的方位角、距离、屋长、折法、木色、翻、火、红绳
LOW = [(-115, .77, .24, 'tent', 1, 0, 1, 0), (-87, .88, .22, 'lean', 0, 0, 1, 0), (-61, .75, .26, 'tent', 2, 1, 1, 0), (-34, .74, .33, 'lean', 0, 1, 2, 4), (-4, .76, .25, 'vee', 0, 1, 1, 0), (18, .68, .27, 'hood', 0, 0, 1, 0), (42, .70, .24, 'lean', 1, 1, 0, 0),
       (-138, .73, .31, 'lean', 2, 0, 2, 4), (-161, .57, .22, 'tent', 0, 1, 1, 0), (-169, .77, .31, 'hood', 0, 1, 2, 3), (171, .59, .24, 'vee', 1, 0, 1, 0), (155, .74, .29, 'tent', 2, 0, 1, 0), (134, .67, .24, 'lean', 1, 0, 0, 0)]

def build(m):
    r = random.Random(187); trunk(m, r); crown(m, random.Random(23))
    skirt(m, r, .33, D(-190), D(-70), .06, .11); skirt(m, r, .60, D(-110), D(10), .05, .10); skirt(m, r, .80, D(-200), D(-90), .05, .09)
    for i, (az, z, s, kind, pal, fl, fire) in enumerate(UP):
        a = D(az); cx, cy = AXIS(z); q = RAD(z) + s * .30; tips = hut(m, r, cx + q * math.cos(a), cy + q * math.sin(a), z, D(-104) if kind == 'hood' else a, s, kind, pal, fl, fire, .22, tree=1, red=4 if i in (1, 4) else 0)
        if i in (1, 2, 4):                                                               # 从树干上牵到檐角的绳子，两头都系住
            for t, up in zip(tips, (.34, .26)): X, Y = AXIS(z + up); b = math.atan2(t[1] - Y, t[0] - X); g = RAD(z + up) * .94; stick(m, 'rope', (X + g * math.cos(b), Y + g * math.sin(b), z + up), t, .012)
    homes = []
    for az, d, s, kind, pal, fl, fire, red in LOW:
        x, y = TX + d * math.cos(D(az)), TY + d * math.sin(D(az)) * .94; f = (az + 90 + 180) % 360 - 180; a = D(f * .16 - 90 if kind == 'hood' else f * .62 - 90 + (18 if f > 0 else -18)); g = max(gz(x + i * s * .4, y + j * s * .4) for i in (-1, 0, 1) for j in (-1, 0, 1)); z = max(-.01, g + .085) + r.uniform(0, .03)
        hut(m, r, x, y, z, a, s, kind, pal, fl, fire, .22, red=red); homes.append((x, y, z, a, s))
        for _ in range(2): pole(m, r, x + r.choice((-1, 1)) * s * r.uniform(.5, .75), y + s * r.uniform(-.55, .2), z - gz(x, y) + r.uniform(.28, .46))
        if s > .3: fan(m, r, x + s * .55 * math.cos(a), y + s * .55 * math.sin(a), a, 1.2, 5, s * .62, z - .03)
        if fire: crate(m, r, x + s * .46 * math.cos(a + .5), y + s * .46 * math.sin(a + .5), z, a)
    fan(m, r, TX - .16, -.26, D(-114), 1.7, 11, .40, .085, .06); fan(m, r, TX + .20, -.22, D(-58), 1.1, 7, .30, .10, .055)            # 树脚前的集市空地
    walk(m, r, [(-.24, -.46, .07), (-.36, -.62, .01), (-.38, -.80, -.05)], .055); walk(m, r, [(-1.03, -.44, -.06), (-.70, -.72, -.06), (-.36, -.82, -.05), (-.07, -.90, .05)], .05); walk(m, r, [(-.70, -.72, -.06), (-.58, -.52, -.02)], .05)
    walk(m, r, [(.28, -.28, .12), (.46, -.32, .15), (.60, -.28, .18)]); walk(m, r, [(.38, -.58, .16), (.24, -.68, .14), (.12, -.74, .14)]); walk(m, r, [(-.44, -.05, .02), (-.58, .14, .0), (-.70, .32, -.04)])
    for (x, y, h) in ((-.54, -.62, .34), (-.90, -.50, .30), (-.26, -.88, .32), (.20, -.52, .40), (-.28, -.28, .42), (.52, -.62, .32), (.84, -.12, .28), (-.84, .22, .36)): pole(m, r, x, y, h)
    fine_boat(m, -.50, -.93, WATER + .012, .30, .20); boat(m, -.85, -.76, WATER + .025, -.75, .17, 0)
    for x, y, h in ((-.52, .66, .60), (-.40, .80, .44), (.52, .70, .64), (.74, .54, .48)): fir(m, r, x, y, h)

if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print('面数', sum(len(f) for _, f in m.d.values()), '用时', round(time.time() - t, 2)); Z = [p[2] for v, _ in m.d.values() for p in v]; X = [p[0] for v, _ in m.d.values() for p in v]; print('最高', round(max(Z), 2), '东西', round(min(X), 2), round(max(X), 2)); print('没登记的材质', [k for k in m.d if k not in MAT])

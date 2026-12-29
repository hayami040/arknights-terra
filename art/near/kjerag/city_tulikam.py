"""图里卡姆：谢拉格最大的城，在银心湖南端。只有一张官方街景 Avg_bg_24_g9_manoravenue.png：深色木楼挤成窄街，宽檐压雪，檐下挂红毯子，街尽头几栋砖楼、并排两根粗短的圆烟囱。
俯视的布局照“城的清单”：一条弯的主街从南口到湖边，横巷往两边分；北头砖楼；东南角车站、货场、小厂房（书里有、没有画面，做简单）。
房子沿着街一栋挨一栋排，朝向跟着街走；地面高低抄在 GT 表里，街和房子都跟着它落地。"""
from citykit import *
MAT = {'wood': ('#3a2a22', .85, 0), 'wood2': ('#5a3a28', .85, 0), 'wood3': ('#753b23', .8, 0), 'beam': ('#7a5540', .85, 0), 'plank': ('#8d6a4c', .85, 0), 'eave': ('#2a2220', .9, 0), 'bare': ('#573a2d', .9, 0), 'dark': ('#1d1a1c', 1, 0),
       'brick': ('#8a4b34', .8, .01), 'brick2': ('#6f3f30', .8, .01), 'orange': ('#a2643f', .75, .02), 'pipe': ('#4a4a50', .7, 0), 'stone': ('#6d7280', .9, 0),
       'snow': ('#c0cbdb', .9, 0), 'snow2': ('#abb9d0', .9, 0), 'snow3': ('#95a4c0', .9, 0), 'street': ('#3f4351', .7, 0), 'slush': ('#525869', .85, 0), 'rug': ('#94331f', .8, .22), 'rug2': ('#c2683c', .8, .20), 'cloth': ('#8f7a5e', .9, 0),
       'steel': ('#565d66', .7, 0), 'steel2': ('#3f454e', .7, 0), 'rail': ('#363a46', .6, 0), 'car': ('#4d3a32', .8, 0), 'car2': ('#434c4a', .8, 0), 'glass': ('#8ea2b8', .3, 0), 'pane': ('#20232b', .4, 0), 'lamp': ('#ffc070', .7, 1.25)}
FOLLOW = 1.0          # 地面表的倍数：地形以后真的压平了，改成 0 就全部落在 z=0
GT = (  # 城脚下地面比落地高度高多少，单位 .01；一行一个 y（+1.0 到 -1.0），一列一个 x（-1.0 到 +1.0）
    (-35, -35, -37, -37, -36, -31, -21, -14, -12, -12, -12, -10, -8, -5, -2, 1, 4, 8, 14, 17, 15),
    (-32, -32, -32, -29, -23, -17, -13, -12, -12, -13, -11, -9, -6, -4, -1, 2, 2, 3, 8, 15, 16),
    (-31, -28, -26, -23, -20, -18, -15, -13, -13, -11, -9, -7, -5, -3, 0, 2, 3, 2, 4, 12, 13),
    (-27, -22, -20, -19, -18, -16, -14, -12, -10, -9, -7, -6, -4, -2, 0, 2, 5, 4, 1, 6, 21),
    (-21, -18, -17, -16, -15, -13, -10, -9, -8, -7, -6, -5, -3, -2, 0, 2, 5, 7, 4, 2, 21),
    (-15, -14, -13, -13, -11, -10, -8, -7, -6, -5, -4, -4, -3, -2, -1, 2, 4, 7, 8, 3, 12),
    (-10, -10, -10, -9, -8, -7, -6, -5, -4, -3, -3, -3, -2, -2, -1, 1, 4, 6, 9, 7, -1),
    (-7, -8, -7, -7, -6, -5, -4, -4, -3, -2, -2, -2, -2, -2, -1, 1, 3, 6, 8, 10, 1),
    (-4, -5, -5, -5, -4, -4, -3, -3, -3, -3, -2, -2, -2, -1, -1, 1, 3, 5, 8, 11, 5),
    (-3, -3, -3, -3, -3, -3, -3, -3, -3, -3, -3, -2, -1, -1, 0, 1, 3, 6, 8, 10, 7),
    (-2, -2, -2, -2, -2, -3, -3, -3, -3, -3, -3, -2, -1, 0, 1, 2, 3, 5, 8, 10, 7),
    (-1, -1, -1, -1, -2, -2, -2, -2, -2, -2, -2, -2, -1, -1, 0, 2, 3, 5, 7, 9, 4),
    (-1, 0, 0, 0, -1, -1, -1, -1, -1, -2, -2, -1, -1, -1, 0, 2, 3, 5, 7, 7, 0),
    (-2, 1, 1, 1, 0, 0, 0, 0, 0, -1, -1, -1, -1, 0, 1, 2, 3, 5, 7, 5, -1),
    (-2, 1, 3, 2, 2, 2, 1, 1, 1, 0, 0, 0, 0, 1, 2, 3, 4, 6, 7, 1, -2),
    (-1, 0, 3, 4, 4, 3, 2, 1, 2, 1, 1, 1, 1, 2, 2, 4, 5, 7, 3, 0, 5),
    (5, 1, 0, 4, 6, 5, 4, 3, 3, 3, 3, 2, 2, 2, 3, 5, 6, 5, -1, 8, 25),
    (7, 6, 1, 0, 4, 6, 7, 6, 5, 5, 4, 4, 3, 3, 4, 6, 5, 0, 2, 19, 35),
    (-1, 8, 11, 6, -1, 2, 7, 8, 8, 7, 6, 5, 4, 4, 4, 3, -1, 5, 14, 22, 36),
    (-1, 12, 21, 18, 7, 3, 0, 3, 6, 7, 6, 4, 3, 2, -1, -2, -1, 7, 13, 20, 30),
    (-10, 9, 28, 29, 25, 14, 4, 0, 0, 2, 0, -1, -1, -2, 5, 7, 6, 15, 19, 18, 22),
)
def gz(x, y):
    u, v = min(19.999, max(0, (x + 1) * 10)), min(19.999, max(0, (1 - y) * 10)); i, j = int(u), int(v); u -= i; v -= j; return ((GT[j][i] * (1 - u) + GT[j][i + 1] * u) * (1 - v) + (GT[j + 1][i] * (1 - u) + GT[j + 1][i + 1] * u) * v) * .01 * FOLLOW

# ---------- 街 ----------
def curve(P, n=10):
    """过这几个点的一条平滑曲线"""
    o = []; Q = [P[0]] + list(P) + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)))
    return o + [tuple(P[-1])]
def walk(P, step):
    """沿曲线等距走：x, y, 朝向, 已经走了多远"""
    s = 0; want = 0
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        while want <= s + L and L > 0: t = (want - s) / L; yield a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.atan2(b[1] - a[1], b[0] - a[0]), want; want += step
        s += L
MAIN = curve([(.13, -.97), (.08, -.78), (-.02, -.58), (-.055, -.36), (.0, -.14), (.03, .08), (-.02, .26), (-.12, .40), (-.145, .58), (-.20, .76), (-.27, .93)])
LANES = [curve(p) for p in (
    [(-.05, -.46), (-.22, -.54), (-.42, -.52), (-.62, -.42), (-.84, -.36)],
    [(.01, -.06), (-.16, -.12), (-.36, -.08), (-.58, .04), (-.86, .07)],
    [(-.09, .36), (-.25, .30), (-.44, .33), (-.62, .43), (-.78, .56)],
    [(-.01, -.18), (.16, -.24), (.34, -.18), (.52, -.13), (.70, -.13), (.86, -.05)],
    [(.03, .12), (.18, .15), (.35, .24), (.50, .27), (.66, .23), (.84, .25)])]
BACK = [curve(p) for p in (
    [(-.34, -.84), (-.40, -.52), (-.35, -.08), (-.43, .33), (-.47, .58), (-.44, .80)],
    [(.18, -.80), (.21, -.50), (.17, -.23), (.27, .02), (.34, .24), (.35, .50), (.22, .82)],
    [(-.66, -.62), (-.62, -.42), (-.60, .04), (-.63, .43)])]
STREETS = [(MAIN, .086)] + [(p, .046) for p in LANES] + [(p, .026) for p in BACK]
RAIL = curve([(.97, -.475), (.87, -.455), (.775, -.375), (.725, -.24), (.70, -.05), (.665, .16), (.60, .38), (.51, .60), (.41, .78), (.325, .93)])
SIDE = [curve(p) for p in ([(.90, -.46), (.80, -.425), (.66, -.41), (.50, -.412), (.31, -.42)], [(.88, -.457), (.78, -.462), (.66, -.458), (.48, -.46), (.27, -.468)], [(.86, -.458), (.76, -.492), (.64, -.505), (.48, -.508), (.33, -.514)])]
YARD = [(.25, -.30), (.70, -.285), (.80, -.38), (.97, -.42), (.97, -.53), (.80, -.56), (.78, -.72), (.56, -.80), (.28, -.78), (.24, -.55)]
OUT = [(1, .90), (40, .86), (75, .90), (100, .93), (125, .90), (150, .86), (178, .90), (205, .92), (235, .86), (262, .92), (285, .93), (310, .86), (335, .84)]          # 城的边：方位角、离中心多远；不圆
def edge(x, y):
    """离城边多远：0 中心，1 边上"""
    a = math.degrees(math.atan2(y, x)) % 360; Q = OUT + [(361, .90)]
    for (p, u), (q, v) in zip(Q, Q[1:]):
        if p <= a <= q or a < 1: t = max(0, (a - p) / (q - p)); R = u + (v - u) * t; break
    return math.hypot(x, y) / (R * .965 + .050 * math.sin(math.radians(a) * 9 + 1) + .030 * math.sin(math.radians(a) * 17))

class Occ:
    """占地：.008 一格"""
    def __init__(s): s.g = set()
    def cells(s, x, y, a, w, d):
        ca, sa = math.cos(a), math.sin(a); R = (abs(ca) * w + abs(sa) * d) / 2, (abs(sa) * w + abs(ca) * d) / 2
        for i in range(int((x - R[0]) // .008), int((x + R[0]) // .008) + 1):
            for j in range(int((y - R[1]) // .008), int((y + R[1]) // .008) + 1):
                u, v = (i + .5) * .008 - x, (j + .5) * .008 - y
                if abs(u * ca + v * sa) <= w / 2 and abs(-u * sa + v * ca) <= d / 2: yield i, j
    def hit(s, *q): return any(c in s.g for c in s.cells(*q))
    def mark(s, *q): s.g.update(s.cells(*q))

# ---------- 房子 ----------
CAM = (.21, -.98)          # 从城这里看，镜头在南偏东 12 度
def quad(m, k, x, y, z, w, h, nx, ny):
    tx, ty = -ny * w / 2, nx * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
class Local:
    """转了 a 的局部坐标：X 沿屋脊，Y 横过屋脊"""
    def __init__(s, m, x, y, z, a): s.m, s.x, s.y, s.z, s.a, s.c, s.s = m, x, y, z, a, math.cos(a), math.sin(a)
    def __call__(s, X, Y, Z): return s.x + s.c * X - s.s * Y, s.y + s.s * X + s.c * Y, s.z + Z
    def box(s, k, X, Y, Z, w, d, h, a=0, taper=1.0): x, y, z = s(X, Y, Z); s.m.box(k, x, y, z, w, d, h, s.a + a, taper)
    def add(s, k, v, f): s.m.add(k, [s(*p) for p in v], f)
    def n(s, X, Y): return s.c * X - s.s * Y, s.s * X + s.c * Y
def slope(L, r, rk, sk, x0, x1, ya, za, yb, zb, th, te, seg=5, rough=.05, tk=.007):
    """一面坡：从屋脊 (ya, za) 到檐口 (yb, zb)。底下一层木板，上面一层雪，雪的下沿参差、露一条暗边；te 是雪盖到坡的几成"""
    q = [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)]; up = yb < ya; F = [(0, 3, 2, 1), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)]
    L.add(rk, q + [(x, y, z - tk) for x, y, z in q], F if up else [f[::-1] for f in F])
    e = .0045; xs = [x0 + e + (x1 - x0 - 2 * e) * i / seg for i in range(seg + 1)]; ts = [min(.97, te + r.uniform(-rough, rough)) for _ in xs]; V = []; at = lambda X, t, dz: (X, ya + (yb - ya) * t, za + (zb - za) * t + dz); c = 5; mid = r.uniform(.4, .6); jz = .0026 if rough > .04 else .0012
    for x, t in zip(xs, ts): V += [at(x, 0, th + r.uniform(-.4, .4) * jz), at(x + r.uniform(-.2, .2) * (x1 - x0) / seg * (x0 + e < x < x1 - e - 1e-6), t * mid, th + r.uniform(-1, 1) * jz), at(x, t, th * .85 + r.uniform(-.6, .6) * jz), at(x, t, -.001), at(x, 0, -.001)]       # 脊、半坡、雪沿、雪沿底、脊底
    F = []
    for i in range(seg): a, b = i * c, i * c + c; F += [(a + k, a + k + 1, b + k + 1, b + k) for k in range(3)]
    b = seg * c; F += [(0, 4, 3, 2, 1), (b, b + 1, b + 2, b + 3, b + 4)]
    L.add(sk, V, F if up else [f[::-1] for f in F])
    if te < .8 and rk != 'orange':
        for t in (te + .10, te + .22, te + .34):
            if t < .95: L.add('dark', [at(x0 + e, t, .0008), at(x1 - e, t, .0008), at(x1 - e, t + .045, .0008), at(x0 + e, t + .045, .0008)], [(0, 3, 2, 1) if up else (0, 1, 2, 3)])
def roof(L, r, W, D, h, rh, o, ox, oy, rk, sk, th=.011, cover=(.94, .94), rough=.05):
    """双坡雪顶：W、D 是墙的半长半宽，o 是屋脊偏多少"""
    for s, te in zip((-1, 1), cover): p = rh / (D - s * o); slope(L, r, rk, sk, -W - ox, W + ox, o, h + rh, s * (D + oy), h - p * oy, th, te, max(3, round(W * 2 / .022)), rough)
def pent(L, r, side, x0, x1, D, z, w, rk, sk, te=.9):
    """腰檐：墙上伸出去的一条窄坡顶，压着雪"""
    slope(L, r, rk, sk, x0, x1, side * D, z + w * .45, side * (D + w), z, .007, te, max(3, round((x1 - x0) / .02)), .08, .005)
def chimney(L, X, Y, z, h, s=.013, k='stone'): L.box(k, X, Y, z, s, s, h); L.box('dark', X, Y, z + h, s * .6, s * .6, .002); L.box('snow', X - s * .3, Y, z + h, s * .55, s * 1.1, .004)
def face(L, r, wins, X, Y, w, h, nx, ny, wk, fl=.031, z0=.0, dens=.62, trim='beam'):
    """一面看得见的墙：角柱、楼板线、窗。(X, Y) 墙面正中，(nx, ny) 外法线（局部）"""
    N = L.n(nx, ny)
    if N[0] * CAM[0] + N[1] * CAM[1] < .12: return
    tx, ty = -ny, nx; n = max(1, round(w / .021)); g = w / n; px = .004
    for i in range(n + 1):
        if 0 < i < n and i % 2: continue
        t = -w / 2 + i * g; L.box(trim if i in (0, n) else 'dark' if wk != 'wood' else 'wood2', X + tx * t + nx * px * .3, Y + ty * t + ny * px * .3, z0, .005 if nx == 0 else px, px if nx == 0 else .005, h - z0 - .009)
    k = max(1, int((h + .004) / fl))
    for f in range(k):
        z = f * fl
        if f: L.box(trim, X + nx * .001, Y + ny * .001, z - .003, w if nx == 0 else .004, .004 if nx == 0 else w, .004)
        for i in range(n):
            if r.random() > dens: continue
            t = -w / 2 + (i + .5) * g; p = L(X + tx * t + nx * .0022, Y + ty * t + ny * .0022, z + .009); quad(L.m, r.choice(('beam', 'plank', 'wood3')), p[0], p[1], p[2] - .0015, .0135, .0165, *N); wins.append((p[0] + N[0] * .0009, p[1] + N[1] * .0009, p[2], .0095, .0125, N))
def house(m, r, wins, x, y, a, w, d, h, side=0, tier=1, snowy=.86, cov=None):
    """一栋山地木屋。a 是屋脊方向，side 是临街的一侧（-1、1，0 不临街），tier 2 是大的"""
    z = gz(x, y); L = Local(m, x, y, z, a); W, D = w / 2, d / 2; rh = D * r.uniform(.50, .66); wk = r.choice(('wood', 'wood', 'wood2', 'wood2', 'wood3', 'wood3') if tier < 2 else ('wood', 'wood2', 'wood3')); u = r.random(); sk = 'snow' if u < .62 else 'snow2' if u < .90 else 'snow3'; rk = r.choice(('eave', 'bare', 'bare'))
    no = L.n(0, 1)[1]; o = -.14 * D * (1 if no > 0 else -1) * abs(no)                            # 屋脊略偏南，朝北那面坡长，吃得到太阳
    P = [(-D, -.3), (D, -.3), (D, h), (o, h + rh), (-D, h)]; L.add(wk, [(X, Y, Z) for X in (-W, W) for Y, Z in P], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in (0, 1, 4)])
    ox, oy = r.uniform(.009, .014), r.uniform(.013, .019); c = cov or [(r.uniform(.78, .94) if r.random() < snowy else r.uniform(.42, .72)) for _ in (0, 1)]; roof(L, r, W, D, h, rh, o, ox, oy, rk, sk, r.uniform(.009, .014), c)
    for s in (-1, 1): face(L, r, wins, 0, s * D, w, h, 0, s, wk)
    for s in (-1, 1): face(L, r, wins, s * W, 0, d, h, s, 0, wk)
    if side and h > .058: pent(L, r, side, -W * r.uniform(.8, 1), W * r.uniform(.8, 1), D, .030, r.uniform(.017, .023), 'eave', sk)
    if r.random() < (.75 if tier > 1 else .42): X, Y = W * r.uniform(-.6, .6), D * r.choice((-.4, .4)); chimney(L, X, Y, h, rh + .018 + r.uniform(0, .008))
    if tier > 1:                                                                                # 大的：往亮眼的一面伸出一间，自己有山墙和屋脊
        s = max((-1, 1), key=lambda s: L.n(0, s)[0] * CAM[0] + L.n(0, s)[1] * CAM[1]); X = W * r.choice((-.42, -.3, .3, .42)); g = r.uniform(.017, .022); e = .010; q = [(-g, h), (g, h), (0, h + rh * .82)]; Y = s * (D + e)
        L.box(wk, X, s * (D / 2 + e / 2), -.3, g * 2, D + e, .3 + h); L.add(wk, [(X + u, Y, v) for u, v in q] + [(X, 0, h + rh * .8)], [(0, 1, 2) if s < 0 else (2, 1, 0)]); Q = Local(m, *L(X, Y * .5, 0)[:2], z, a + math.pi / 2); roof(Q, r, (D + e) / 2, g, h, rh * .82, 0, .008, .009, rk, sk, .010, (.93, .95), .03); face(L, r, wins, X, Y, g * 2, h, 0, s, wk, dens=.9)
def shed(m, r, x, y, a, w, d, h):
    """贴在大房子边上的小披屋：单坡，一头高一头低"""
    z = gz(x, y); L = Local(m, x, y, z, a); W, D = w / 2, d / 2; up = h * 1.45; P = [(-D, -.3), (D, -.3), (D, up), (-D, h)]; L.add(r.choice(('wood', 'wood2', 'wood3')), [(X, Y, Z) for X in (-W, W) for Y, Z in P], [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in (0, 1, 3)])
    slope(L, r, 'eave', r.choice(('snow', 'snow2', 'snow3')), -W - .006, W + .006, D + .004, up + .004, -D - .008, h, .008, r.uniform(.86, .96), 3, .03, .005)
def brick(m, r, wins, x, y, a, w, d, h, twin=0, flip=0):
    """砖楼：砖墙、顶层钉木板、一格格窗；宽檐矮坡顶，雪压在上半截，檐口的橙木板露一圈；twin 是并排两根粗短的圆烟囱"""
    z = gz(x, y); L = Local(m, x, y, z, a); W, D = w / 2, d / 2; fl = .042; n = max(3, round(h / fl)); fl = h / n; rh = .032; L.box('brick', 0, 0, -.3, w, d, .3 + h - fl); L.box('orange', 0, 0, h - fl, w * 1.01, d * 1.01, fl)
    R = Local(m, x, y, z, a + (0 if flip else math.pi / 2)); A, C = (W, D) if flip else (D, W)            # 屋脊多数南北向，山墙对着我们；flip 的横过来
    R.add('orange', [(s * A, Y, Z) for s in (-1, 1) for Y, Z in ((-C, h), (C, h), (0, h + rh * .9))], [(2, 1, 0), (3, 4, 5)])
    ox, oy = .016, .024; roof(R, r, A, C, h, rh, 0, ox, oy, 'orange', 'snow', .010, (.74, .86), .07)
    for nx, ny, X, Y, l in ((0, -1, 0, -D, w), (1, 0, W, 0, d), (-1, 0, -W, 0, d)):
        N = L.n(nx, ny)
        if N[0] * CAM[0] + N[1] * CAM[1] < .05: continue
        c = max(3, round(l / .030)); g = l / c; tx, ty = -ny, nx
        for f in range(n):
            zf = f * fl; L.box('orange' if f == n - 1 else 'brick2' if f % 2 else 'beam', X + nx * .002, Y + ny * .002, zf - .003, l * 1.02 if nx == 0 else .006, .006 if nx == 0 else l * 1.02, .006)
            for i in range(c):
                if f == 0 and i == c // 2: continue
                t = -l / 2 + (i + .5) * g; p = L(X + tx * t + nx * .003, Y + ty * t + ny * .003, zf + fl * .24); quad(m, 'plank' if f == n - 1 else 'beam', p[0], p[1], p[2] - .002, .0185, fl * .60, *N); wins.append((p[0] + N[0] * .001, p[1] + N[1] * .001, p[2], .0125, fl * .50, N))
        if ny: L.box('pipe', W * .93, -D - .006, 0, .008, .008, h * .9); L.box('dark', 0, -D - .002, 0, .022, .008, .026); L.box('beam', 0, -D - .013, fl * 2 - .004, w * .5, .024, .005); L.box('wood2', 0, -D - .024, fl * 2, w * .5, .003, .010)          # 落水管、门、阳台
    if twin:
        for s in (-1, 1): X, Y = -W * .30 + s * .021, -D * .30; p = L(X, Y, 0); m.prism('pipe', poly(10, .0155, 0, *p[:2]), z + h, z + h + rh + .034); m.prism('steel2', poly(10, .0185, 0, *p[:2]), z + h + rh + .026, z + h + rh + .036); m.prism('dark', poly(10, .011, 0, *p[:2]), z + h + rh + .034, z + h + rh + .0365)
    else: chimney(L, W * .4, D * .3, h, rh + .03, .018, 'brick2')
    pent(L, r, -1, -W, W, D, fl * 1.0 - .002, .022, 'orange', 'snow2', .82)

# ---------- 街面、杂物 ----------
def ribbon(m, r, P, w, dz, k, k2=None):
    """贴地的一条街：边是毛的，中间湿黑、两边脏雪"""
    S = [q for q in walk(P, .022)]; V = []; ph = r.uniform(0, 6)
    for i, (x, y, a, t) in enumerate(S):
        nx, ny = -math.sin(a), math.cos(a); e = w / 2 * (1 + .22 * math.sin(t * 31 + ph) + r.uniform(-.12, .12)); f = w / 2 * (1 + .22 * math.sin(t * 23 + ph * 2) + r.uniform(-.12, .12)); c = .62 + .16 * math.sin(t * 40 + ph)
        for o in (-e, -e * c, f * c, f): X, Y = x + nx * o, y + ny * o; V.append((X, Y, gz(X, Y) + dz))
    for j, kk in ((0, k2 or k), (1, k), (2, k2 or k)): m.add(kk, V, [(i * 4 + j + 1, i * 4 + j, i * 4 + j + 4, i * 4 + j + 5) for i in range(len(S) - 1)])
def heap(m, r, x, y, a, w, d, h, k='snow2'):
    """一堆扫到墙根的雪"""
    ca, sa = math.cos(a), math.sin(a); P = [(math.cos(t) * w / 2 * r.uniform(.75, 1.1), math.sin(t) * d / 2 * r.uniform(.75, 1.1)) for t in [i * math.pi / 3.5 for i in range(7)]]; z = gz(x, y); m.prism(k, [(x + ca * u - sa * v, y + sa * u + ca * v) for u, v in P], z - .01, z + h, .45)
def rails(m, r, P):
    g = .011; S = list(walk(P, .014))
    for i, (x, y, a, t) in enumerate(S):
        if r.random() < .80 * min(1, (len(S) - i) / 9): m.box('rail' if r.random() < .35 else 'slush', x, y, gz(x, y) - .01, .0062, .034, .0205, a)
    for a, b in zip(S[::2], S[2::2]):
        if math.sin(a[3] * 17) + .6 * math.sin(a[3] * 41 + 1) > 1.15: continue                               # 雪盖住的几段
        for s in (-g, g): p, q = [(u[0] - math.sin(u[2]) * s, u[1] + math.cos(u[2]) * s) for u in (a, b)]; m.beam('rail', (*p, gz(*p) + .0115), (*q, gz(*q) + .0115), .0045, .005)
def crates(m, r, x, y, a, n, s=.013):
    for i in range(n):
        u, v = (i % 3 - 1) * s * 1.1, (i // 3 % 2) * s * 1.1; X, Y = x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v; up = s if i >= 6 else 0; h = s * r.uniform(.7, 1.1); m.box(r.choice(('beam', 'plank', 'wood3', 'cloth')), X, Y, gz(X, Y) + .005 + up, s, s, h, a)
        if r.random() < .5: m.box('snow', X, Y, gz(X, Y) + .005 + up + h, s * .9, s * .9, .003, a)
def hoist(m, x, y, a):
    """街边的木吊架：立柱、斜撑、斜着伸出去的吊臂、一根绳"""
    z = gz(x, y); c, s = math.cos(a), math.sin(a); p = lambda t, h: (x + c * t, y + s * t, z + h)
    m.box('plank', x, y, z, .008, .008, .062, a); m.beam('plank', p(-.012, .048), p(.036, .076), .007, .006); m.beam('beam', p(.022, 0), p(0, .046), .006, .005); m.box('dark', *p(.035, .030)[:2], z + .030, .003, .003, .045); m.box('beam', *p(.035, 0)[:2], z + .018, .014, .014, .012, a)
def stall(m, x, y, a, k='cloth'):
    z = gz(x, y); L = Local(m, x, y, z, a)
    for X in (-.018, .018):
        for Y in (-.010, .010): L.box('plank', X, Y, 0, .004, .004, .030 + (Y > 0) * .008)
    q = [(-.023, -.015, .030), (.023, -.015, .030), (.023, .013, .041), (-.023, .013, .041)]; L.add(k, q + [(X, Y, Z - .003) for X, Y, Z in q], [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)]); L.box('beam', 0, -.004, 0, .034, .012, .014)
def rug(m, x, y, z, nx, ny, w=.025, h=.040):
    """檐下挂的红毯子：暗红，中间一块花"""
    quad(m, 'rug', x, y, z, w, h, nx, ny); quad(m, 'rug2', x + nx * .0010, y + ny * .0010, z + h * .34, w * .34, h * .32, nx, ny)

def station(m, r, wins):
    a = -.02; x, y = .52, -.342; z = gz(x, y); L = Local(m, x, y, z, a)                             # 车站：一条长雪顶棚，中段站房
    L.box('stone', .0, -.030, -.3, .36, .036, .3 + .016); L.box('snow3', .0, -.018, .016, .34, .008, .003)
    L.box('wood2', 0, .012, -.3, .30, .044, .3 + .052); L.box('wood3', -.02, .008, .0, .085, .056, .062)
    for i in range(9): L.box('beam', -.148 + i * .037, -.038, .014, .005, .005, .046)
    roof(L, r, .155, .036, .058, .024, 0, .010, .016, 'eave', 'snow', .012, (.95, .95), .03); R = Local(m, *L(-.02, 0, 0)[:2], z, a + math.pi / 2); roof(R, r, .040, .040, .066, .026, 0, .014, .012, 'eave', 'snow', .011, (.93, .95), .03); L.add('wood3', [(-.06, -.042, .066), (.02, -.042, .066), (-.02, -.042, .090)], [(0, 1, 2)])
    for i in range(7): X = -.13 + i * .043; p = L(X, -.0105, .020); quad(m, 'beam', *p, .014, .020, *L.n(0, -1)); wins.append((p[0], p[1] - .001, p[2] + .002, .010, .015, L.n(0, -1)))
    for q in [RAIL] + SIDE: rails(m, r, q)
    def train(P, t0, n, kinds, l=.056):
        S = list(walk(P, .004))
        for i in range(n):
            X, Y, b, _ = S[min(len(S) - 1, int((t0 + i * (l + .008)) / .004))]; Q = Local(m, X, Y, gz(X, Y), b); k = kinds[i % len(kinds)]; Q.box('dark', 0, 0, .006, l * .9, .018, .012); Q.box(k, 0, 0, .014, l, .027, .026)
            for j in range(4): Q.box('steel2', -l * .38 + j * l * .253, 0, .015, .003, .0295, .023)
            Q.box('snow' if i % 3 else 'dark', 0, 0, .040, l * .92, .023, .004)
    train(SIDE[2], .13, 6, ('car', 'steel', 'car2', 'car', 'steel')); train(SIDE[1], .26, 3, ('car2', 'car', 'steel'))
    for q in ((.62, -.553, 9), (.55, -.560, 8), (.35, -.553, 7), (.29, -.375, 7), (.74, -.535, 6)): crates(m, r, *q[:2], a, q[2], .0145)
    for x, y, w, d, h, b in ((.385, -.660, .20, .095, .070, -.05), (.665, -.640, .14, .115, .092, .16)):                    # 小厂房：铁皮坡顶，脊上一条天窗
        z = gz(x, y); L = Local(m, x, y, z, b); W, D = w / 2, d / 2; P = [(-D, -.3), (D, -.3), (D, h), (0, h + .030), (-D, h)]; L.add('steel', [(X, Y, Z) for X in (-W, W) for Y, Z in P], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in (0, 1, 4)]); roof(L, r, W, D, h, .030, 0, .008, .010, 'steel2', 'snow2', .009, (.93, .95), .03)
        L.box('glass', 0, 0, h + .018, w * .72, .030, .024); L.box('snow', 0, 0, h + .042, w * .76, .038, .008); n = round(w / .025)
        for i in range(n + 1): L.box('steel2', -W + i * w / n, -D - .001, 0, .005, .005, h)
        for i in range(n):
            if i % 3 != 1: p = L(-W + (i + .5) * w / n, -D - .002, h * .42); quad(m, 'glass', *p, .013, .026, *L.n(0, -1))
            else: p = L(-W + (i + .5) * w / n, -D - .002, 0); quad(m, 'dark', *p, .018, h * .45, *L.n(0, -1))
    x, y = .530, -.590                                                                         # 高烟囱：砖座、越往上越细、两道箍、口上一圈雪
    m.box('brick2', x, y, -.3, .048, .048, .3 + gz(x, y) + .040); m.prism('pipe', poly(10, .0185, 0, x, y), -.05, .312, .60)
    for q, k in ((.17, .0150), (.25, .0132), (.302, .0132)): m.prism('steel2', poly(10, k, 0, x, y), q, q + .009)
    m.prism('snow', poly(10, .0118, 0, x, y), .311, .316); m.prism('dark', poly(8, .0068, 0, x, y), .316, .3175)

def build(m):
    r = random.Random(24); occ = Occ(); wins = []; n = 0
    for P, w in STREETS:
        for x, y, a, t in walk(P, .012): occ.mark(x, y, a, .020, w * .94)
    for x, y, a, t in walk(RAIL, .012): occ.mark(x, y, a, .020, .062)
    xs = [i * .008 + .004 for i in range(-130, 130)]; occ.g.update((int(x // .008), int(y // .008)) for x in xs for y in xs if .2 < x and y < -.2 and inside((x, y), YARD))
    # 北头的砖楼
    B = [(.035, .455, -.05, .150, .115, .210, 1, 0), (-.265, .440, .04, .135, .110, .185, 1, 0), (.205, .590, -.08, .105, .105, .235, 0, 0), (-.055, .700, .03, .150, .095, .170, 0, 1), (-.335, .660, .10, .110, .095, .165, 0, 0)]
    for x, y, a, w, d, h, tw, fp in B: occ.mark(x, y, a, w + .040, d + .040); brick(m, r, wins, x, y, a, w, d, h, tw, fp)
    def put(x, y, a, w, d, h, side=0, tier=1, snowy=.74, mg=.009, lim=1.02):
        nonlocal n
        q = [gz(x + i * .04, y + j * .04) for i in (-1, 1) for j in (-1, 1)]
        if edge(x, y) > lim or max(q) - min(q) > .055 or occ.hit(x, y, a, w + mg, d + mg * 1.7): return False          # 坡太陡的地方不放
        occ.mark(x, y, a, w + mg, d + mg * 1.7); house(m, r, wins, x, y, a, w, d, h, side, tier, snowy); n += 1; return True
    def row(P, w0, lo, hi, dep, wid, hgt, tier=0, skip=.04, second=False):
        """沿街一栋挨一栋：先试大的，放不下再缩"""
        S = list(walk(P, .006))
        for s in (1, -1):
            i = 0; want = lo
            while i < len(S):
                x, y, a, t = S[i]
                if r.random() < skip: i += 4; continue
                w = r.uniform(*wid); d = r.uniform(*dep); ok = False
                for k in (1, .8, .64):
                    ww = w * k; j = min(len(S) - 1, i + int(ww / 2 / .006)); X, Y, A, _ = S[j]; o = w0 / 2 + d / 2 + .004; cx, cy = X - math.sin(A) * o * s, Y + math.cos(A) * o * s; e = edge(cx, cy); h = r.uniform(*hgt) * (1.05 - .42 * max(0, e - .35)); turn = r.random() < .16 and ww > .06
                    if turn: ok = put(cx, cy, A + math.pi / 2, d, ww * .92, h, 0)
                    else: ok = put(cx, cy, A, ww, d, h, -s, 2 if tier and ww > .086 and r.random() < .7 else 1)
                    if ok: i += int((ww + .010) / .006) + 1; break
                if not ok: i += 2
    row(MAIN, .090, 0, 0, (.062, .080), (.070, .120), (.082, .112), 1, .02)
    for P in LANES: row(P, .050, 0, 0, (.054, .070), (.060, .104), (.064, .094), 1, .04)
    for P in BACK: row(P, .030, 0, 0, (.050, .064), (.056, .094), (.056, .082), 0, .06)
    # 街区里头：朝向跟最近的街，先大后小填满；越往外越稀
    ALL = [q for P, w in STREETS for q in walk(P, .03)]
    for w, d, st in ((.094, .064, .030), (.076, .054, .024), (.056, .044, .018)):
        g = int(1.9 / st); C = [(-.95 + (i + .5) * st, -.95 + (j + .5) * st) for i in range(g) for j in range(g)]; r.shuffle(C)
        for x, y in C:
            e = edge(x, y)
            if e > 1 or r.random() < max(0, e - .74) * 3.2: continue
            q = min(ALL, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2); a = q[2] + (math.pi / 2 if r.random() < .22 else 0); k = r.uniform(.88, 1.12); put(x, y, a, w * k, d * r.uniform(.92, 1.08), r.uniform(.056, .080) * (1.05 - .40 * max(0, e - .35)), 0, 1, .74, .013)
    N0 = n
    for k in range(900):
        t = r.uniform(0, 6.283); q = r.uniform(.80, .955); x, y = q * math.cos(t), q * math.sin(t); e = edge(x, y)
        if e > 1.0 and gz(x, y) < .12 and gz(x, y) > -.33 and n < N0 + 24: a = min(ALL, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)[2]; put(x, y, a, r.uniform(.044, .064), r.uniform(.036, .046), r.uniform(.034, .046), 0, 1, .8, .022, 1.25)
    st = .016; g = int(1.9 / st); C = [(-.95 + (i + .5) * st, -.95 + (j + .5) * st) for i in range(g) for j in range(g)]; r.shuffle(C); k = 0
    for x, y in C:                                                                          # 夹缝里的小披屋
        e = edge(x, y)
        if e > 1.04 or k > 85 or r.random() < max(0, e - .7) * 2.4: continue
        q = min(ALL, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2); a = q[2] + r.choice((0, 0, math.pi / 2)); a += math.pi if math.cos(a) < 0 else 0; w, d = r.uniform(.034, .050), r.uniform(.026, .034)
        if not occ.hit(x, y, a, w + .003, d + .003): occ.mark(x, y, a, w, d); shed(m, r, x, y, a, w, d, r.uniform(.026, .040)); k += 1
    build.k = k
    for (P, w), k in zip(STREETS, range(99)): ribbon(m, r, P, w * 1.05, .014 - k * .0004, 'street', 'slush')
    # 主街上的东西：墙根扫开的雪堆、货箱；吊架、摊棚、红毯子各占几处
    S = list(walk(MAIN, .021)); at = lambda t, o: (lambda q: (q[0] - math.sin(q[2]) * o, q[1] + math.cos(q[2]) * o, q[2]))(min(S, key=lambda q: abs(q[3] - t)))
    for x, y, a, t in S:
        for s in (-1, 1):
            u = r.random(); o = .034 * s; X, Y = x - math.sin(a) * o, y + math.cos(a) * o
            if u < .50: heap(m, r, X, Y, a, r.uniform(.024, .046), .017, r.uniform(.009, .016), r.choice(('snow', 'snow2')))
            elif u < .60: crates(m, r, X, Y, a, r.randint(2, 4), .010)
    for t, s in ((.16, 1), (.52, -1), (.80, 1), (1.12, -1), (1.36, 1)): x, y, a = at(t, .031 * s); hoist(m, x, y, a - s * math.pi / 2)
    for t, s in ((.28, -1), (.44, 1), (.70, -1), (.98, 1), (1.22, 1), (1.50, -1)): x, y, a = at(t, .028 * s); stall(m, x, y, a - s * math.pi / 2, r.choice(('cloth', 'plank', 'snow3')))
    for t, s in ((.10, -1), (.36, 1), (.58, 1), (.66, -1), (.90, -1), (1.08, 1), (1.30, -1)):
        x, y, a = at(t, .027 * s); z = gz(x, y) + .050; nx, ny = .28, -.96; rug(m, x, y, z, nx, ny); X, Y, _ = at(t, .050 * s); m.beam('eave', (X, Y, z + .040), (2 * x - X, 2 * y - Y, z + .040), .004, .004)
    for P in LANES:                                                                         # 横巷里也有扫开的雪和杂物，少一些
        for x, y, a, t in walk(P, .030):
            s = r.choice((-1, 1)); X, Y = x - math.sin(a) * .018 * s, y + math.cos(a) * .018 * s; u = r.random()
            if inside((x, y), YARD) or min(abs(q[0] - x) + abs(q[1] - y) for q in RAIL) < .05: continue
            if u < .40: heap(m, r, X, Y, a, r.uniform(.020, .036), .013, r.uniform(.007, .012))
            elif u < .50: crates(m, r, X, Y, a, r.randint(2, 3), .010)
    station(m, r, wins)
    # 灯：主街和横巷两边的窗里挑三十点
    near = lambda p, P, k: min((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 for q in P) < k * k
    M_ = list(walk(MAIN, .03)); L_ = [q for P in LANES for q in walk(P, .03)]; c1 = [i for i, p in enumerate(wins) if near(p, M_, .055)]; c2 = [i for i, p in enumerate(wins) if near(p, L_, .042)]; r.shuffle(c1); r.shuffle(c2); lit = set()
    for c, k, gap in ((c1, 22, .050), (c2, 46, .062)):                                      # 两盏之间隔开，不扎堆
        for i in c:
            if len(lit) < k and all((wins[i][0] - wins[j][0]) ** 2 + (wins[i][1] - wins[j][1]) ** 2 > gap * gap for j in lit) and wins[i][5][1] < -.5: lit.add(i)
    for i, (x, y, z, w, h, N) in enumerate(wins): quad(m, 'lamp' if i in lit else 'pane', x, y, z, w, h, *N)
    build.n = n; build.lit = len(lit)

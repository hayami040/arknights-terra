"""雅赛努斯：米诺斯的主城。照书页 5_178 大图和 Avg_69_i01 搭：正中偏后一块大石崖，崖顶一圈圈台阶围着三角顶的大殿，身后是在修的第一神殿；左边扇贝小剧场，右边弧形柱廊的大剧场接一长排引水桥；崖脚彩墙赭瓦的老城，外面一圈进进出出的矮白墙，底下一圈暗的底盘。"""
from citykit import *
MAT = {'marble': ('#e4dfcf', .62, 0), 'roofw': ('#e4dfcf', .5, .05), 'roofv': ('#cbc4b1', .6, .02), 'stone': ('#cfc7b2', .75, 0), 'stone2': ('#b3a992', .8, 0), 'stone3': ('#9f9179', .85, 0), 'gloom': ('#5d574c', .95, 0), 'seat': ('#d8c9a8', .75, 0), 'seat2': ('#a8987a', .85, 0), 'plaza': ('#a59c88', .9, 0),
       'rock0': ('#8b8782', .9, 0), 'rock1': ('#7d7a78', .9, 0), 'rock2': ('#68676b', .95, 0), 'rock3': ('#565762', .95, 0), 'rock4': ('#4a4c5a', 1, 0),
       'grass0': ('#c7c589', .95, 0), 'grass1': ('#aab068', .95, 0), 'grass2': ('#8f9a52', .95, 0), 'grass3': ('#6c7a42', 1, 0), 'dark0': ('#4c5c40', 1, 0), 'dark1': ('#3a4a35', 1, 0), 'dark2': ('#2e3b30', 1, 0), 'earth0': ('#94866f', .95, 0), 'earth1': ('#7b7060', .95, 0), 'earth2': ('#645d50', 1, 0),
       'ochre': ('#c9b394', .85, 0), 'ochre2': ('#b8a180', .85, 0), 'apricot': ('#f0bb98', .85, 0), 'green': ('#668c65', .85, 0), 'grey': ('#bdb5a5', .85, 0), 'win': ('#3b3630', .9, 0), 'shut': ('#3f5f50', .85, 0), 'shutb': ('#454f84', .8, 0),
       'tile0': ('#bd9468', .8, 0), 'tile1': ('#b0835a', .8, 0), 'tile2': ('#a07960', .85, 0), 'tile3': ('#927060', .85, 0), 'tiled': ('#5b4338', .9, 0), 'tilew': ('#d2ccbd', .75, 0), 'tileb': ('#7f8fa3', .7, 0), 'red': ('#a8402f', .8, 0), 'wood': ('#5a4838', .9, 0),
       'steel': ('#54565c', .6, 0), 'steel2': ('#8b8a86', .6, 0), 'silver': ('#b8b4aa', .35, 0), 'glass': ('#566272', .3, 0), 'hull0': ('#4a5163', .6, 0), 'hull': ('#3b4152', .65, 0), 'hull2': ('#303545', .7, 0), 'track': ('#262b38', .8, 0), 'track2': ('#343a49', .7, 0),
       'cyp': ('#25331c', 1, 0), 'cyp2': ('#485833', 1, 0), 'gold': ('#d0a94e', .7, .06), 'palm': ('#2d3e31', 1, 0), 'palm2': ('#53663f', 1, 0), 'bush': ('#3b4a2c', 1, 0), 'hedge': ('#4d5c36', 1, 0),
       'fl0': ('#2c316d', .9, 0), 'fl1': ('#4d55a2', .9, .03), 'fl2': ('#993c68', .9, 0), 'orange': ('#e08544', .8, .04), 'blue': ('#454f84', .8, .03), 'water': ('#7f9bb0', .2, 0)}
PI = math.pi; rad = math.radians
SUNV = (math.sin(rad(20)), math.cos(rad(20)))

# ---------- 造型 ----------
def fr(x, y, a=0): ca, sa = math.cos(a), math.sin(a); return lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
def ext(m, k, F, P, lo, hi, ax='u'):
    """把一条剖面（横向, z）沿局部的 u 或 v 方向拉长：屋顶、拱、楣都用它"""
    n = len(P); g = (lambda t, p: F(t, p)) if ax == 'u' else (lambda t, p: F(p, t)); A = [(*g(lo, p), z) for p, z in P]; B = [(*g(hi, p), z) for p, z in P]
    m.add(k, A + B, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
def off(pts, w, closed=False):
    """折线往两边各推开 w/2，拐角对齐"""
    n = len(pts); A, B = [], []
    for i in range(n):
        p = pts[i]; a = pts[i - 1] if (i or closed) else p; b = pts[(i + 1) % n] if (i < n - 1 or closed) else p
        d1 = (p[0] - a[0], p[1] - a[1]); d2 = (b[0] - p[0], b[1] - p[1]); l1, l2 = math.hypot(*d1), math.hypot(*d2); d1 = (d1[0] / l1, d1[1] / l1) if l1 > 1e-9 else None; d2 = (d2[0] / l2, d2[1] / l2) if l2 > 1e-9 else None; d1 = d1 or d2; d2 = d2 or d1
        t = (d1[0] + d2[0], d1[1] + d2[1]); l = math.hypot(*t); t = (t[0] / l, t[1] / l) if l > 1e-6 else d1; c = max(.45, t[0] * d1[0] + t[1] * d1[1]); e = w / 2 / c; A.append((p[0] + t[1] * e, p[1] - t[0] * e)); B.append((p[0] - t[1] * e, p[1] + t[0] * e))
    return A, B
def strip(m, k, pts, w, z0, h, closed=False):
    """一条有厚度的折线墙；z0 可以是每个点一个高"""
    A, B = off(pts, w, closed); n = len(pts); z = z0 if isinstance(z0, (list, tuple)) else [z0] * n; v = [(*A[i], z[i]) for i in range(n)] + [(*B[i], z[i]) for i in range(n)] + [(*A[i], z[i] + h) for i in range(n)] + [(*B[i], z[i] + h) for i in range(n)]; f = []
    for i in range(n if closed else n - 1): j = (i + 1) % n; f += [(2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (i, j, 2 * n + j, 2 * n + i), (n + j, n + i, 3 * n + i, 3 * n + j)]
    if not closed: f += [(n, 0, 2 * n, 3 * n), (n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1)]
    m.add(k, v, f)
def arc(m, k, cx, cy, r0, r1, a0, a1, z0, z1, n):
    """一段圆环（剧场的座位、台阶）"""
    v = []; N = n + 1
    for i in range(N): t = a0 + (a1 - a0) * i / n; c, s = math.cos(t), math.sin(t); v += [(cx + r0 * c, cy + r0 * s, z0), (cx + r1 * c, cy + r1 * s, z0), (cx + r0 * c, cy + r0 * s, z1), (cx + r1 * c, cy + r1 * s, z1)]
    f = []
    for i in range(n): p, q = 4 * i, 4 * i + 4; f += [(p + 2, p + 3, q + 3, q + 2), (p + 1, q + 1, q + 3, p + 3), (q, p, p + 2, q + 2)]
    if a1 - a0 < 2 * PI - .001: f += [(0, 1, 3, 2), (4 * n + 1, 4 * n, 4 * n + 2, 4 * n + 3)]
    m.add(k, v, f)
def cyl(m, k, x, y, z, r, h, n=8, taper=1., a=.2): m.prism(k, poly(n, r, a, x, y), z, z + h, taper)
def quad(m, k, x, y, z, w, h, n): tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
def column(m, x, y, z, r, h, a=0, k='marble', n=8, cap=True):
    """柱子：柱础、上细下粗的柱身、柱头"""
    c = min(.012, r * 1.3) if cap else 0; m.box('stone', x, y, z, r * 2.7, r * 2.7, .004, a); cyl(m, k, x, y, z + .004, r, h - c - .004, n, .84, a)
    if cap: m.prism(k, poly(n, r * .92, a, x, y), z + h - c, z + h - c * .45, 1.42); m.box(k, x, y, z + h - c * .45, r * 2.7, r * 2.7, c * .45, a)
def stub(m, r, x, y, z, R, h, k='stone', n=9, disc=False):
    """独立的石柱：断口是斜的，或者顶着一个圆盘"""
    P = poly(n, R, .3, x, y); Q = poly(n, R * .86, .3, x, y); a = r.uniform(0, 6.28); s = 0 if disc else R * .9; m.box('stone2', x, y, z - .02, R * 3, R * 3, .028, .3)
    m.add(k, [(px, py, z) for px, py in P] + [(px, py, z + h + s * math.cos(math.atan2(py - y, px - x) - a)) for px, py in Q], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    if h > .12: cyl(m, 'stone2', x, y, z + h * .45, R * 1.12, .005, n, 1, .3)
    if disc: m.box('stone', x, y, z + h - .001, R * 2.7, R * 2.7, .008, .3); cyl(m, 'marble', x, y, z + h + .007, R * 1.25, .008, 12)
def seg(p, q, t): return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
def along(p, q, sp, pad=0.):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, round((L - 2 * pad) / sp)); a = math.atan2(q[1] - p[1], q[0] - p[0])
    for i in range(n): t = (pad + (L - 2 * pad) * (i + .5) / n) / L; yield p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, a, (math.sin(a), -math.cos(a)), (L - 2 * pad) / n
def dseg(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))); return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)
def dpoly(p, P): return min(dseg(p, P[i], P[(i + 1) % len(P)]) for i in range(len(P)))
def hsh(i, j, s=0): n = (i * 374761393 + j * 668265263 + s * 974711) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535
def noise(x, y, s=0): i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); a, b, c, d = hsh(i, j, s), hsh(i + 1, j, s), hsh(i, j + 1, s), hsh(i + 1, j + 1, s); return (a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., (x - a) / (b - a))))
def frame(m, x, y, z, w, d, h, a=0, nz=3, t=.0055, k='steel', deck=None):
    """脚手架、钢架塔"""
    F = fr(x, y, a); C = [F(i * w / 2, j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for c in C: m.box(k, *c, z, t, t, h, a)
    for i in range(1, nz + 1):
        q, q0 = z + h * i / nz, z + h * (i - 1) / nz
        for j in range(4): p, s = C[j], C[(j + 1) % 4]; m.beam(k, (*p, q - t), (*s, q - t), t * .8, t * .8); (p, s) = (p, s) if (i + j) % 2 else (s, p); m.beam(k, (*p, q0), (*s, q - t), t * .7, t * .7)
        if deck and i in deck: m.box('stone2', x, y, q, w * 1.08, d * 1.08, .004, a)
def truss(m, p, q, z, h, n, t=.0055):
    """一段横着的钢桁架"""
    m.beam('steel', (*p, z), (*q, z), t, t); m.beam('steel', (*p, z + h), (*q, z + h), t, t)
    for i in range(n): a, b = seg(p, q, i / n), seg(p, q, (i + 1) / n); m.beam('steel', (*a, z), (*b, z + h), t * .7, t * .7); m.box('steel', *a, z, t, t, h)
    m.box('steel', *q, z, t, t, h)

# ---------- 只在推进副本里：剧场旁边的草和窗，走近了要看得出一根根、一格格。随机数另开一个，不动城的那一个 ----------
G2 = random.Random(909); close = lambda x, y, R=.42: math.hypot(x + .722, y + .065) < R
def bare(x, y):
    """剧场自己占的地方不长草；台基两头敞开的空地照样长"""
    X, Y = x + .722, y + .065; u, w = (X - Y) * .7071, (X + Y) * .7071; return math.hypot(X, Y) > .170 or (-.58 < math.atan2(Y, X) < 2.26 and math.hypot(X, Y) > .058 and not (abs(u) < .083 and .035 < w < .110))
BLADE = {'grass0': ('grass0', 'grass0', 'grass1'), 'grass1': ('grass0', 'grass1', 'grass1'), 'grass2': ('grass1', 'grass2', 'grass0'), 'grass3': ('grass2', 'grass1', 'grass3'), 'dark0': ('grass3', 'grass2', 'dark0'), 'dark1': ('grass3', 'dark0', 'dark1'), 'dark2': ('dark0', 'dark1')}
def blades(m, k, n, at, h):
    """一小丛草：at() 给落脚点 (x, y, z)，h 是高矮"""
    g = G2; D = {}
    for _ in range(n):
        x, y, z = at(); a, l, b, w = g.uniform(0, 6.28), g.uniform(*h), g.uniform(.2, .9), g.uniform(.00014, .00032); c, s = math.cos(a), math.sin(a); v, f = D.setdefault(g.choice(BLADE.get(k, (k,))), ([], [])); i = len(v); v += [(x - s * w, y + c * w, z), (x + s * w, y - c * w, z), (x + c * l * b * .4 + s * w * .7, y + s * l * b * .4 - c * w * .7, z + l * .6), (x + c * l * b * .4 - s * w * .7, y + s * l * b * .4 + c * w * .7, z + l * .6), (x + c * l * b, y + s * l * b, z + l * (1 - .3 * b))]; f += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]
    for q, (v, f) in D.items(): m.add(q, v, f)

def bloom(m, k, x, y, z, s, h):
    """一丛花：原来是一个小方块，换成十几片朝四面张开的花瓣，底下垫几片叶"""
    g = G2; D = {}
    for i in range(22): q = k if i < 15 else 'hedge'; a, b = g.uniform(0, 6.28), g.uniform(0, .62) * s; X, Y, Z = x + math.cos(a) * b, y + math.sin(a) * b, z + (h * g.uniform(.45, 1.05) if i < 15 else h * g.uniform(0, .4)); t, l = g.uniform(0, 6.28), s * g.uniform(.24, .44); c, e = math.cos(t) * l, math.sin(t) * l; v, f = D.setdefault(q, ([], [])); n = len(v); v += [(X - e * .4, Y + c * .4, Z), (X + e * .4, Y - c * .4, Z), (X + c, Y + e, Z + l * g.uniform(-.2, .7))]; f.append((n, n + 1, n + 2))
    for q, (v, f) in D.items(): m.add(q, v, f)
def leafy(m, v, F, n, size):
    """给一棵树的外壳上撒满小叶子：F 是 {料子: 面}"""
    g = G2
    for k, fs in F.items():
        V, Q = [], []
        for f in fs:
            P = [v[i] for i in f]
            for _ in range(n):
                a, b = g.random(), g.random(); p = [(P[0][q] * (1 - a) + P[1][q] * a) * (1 - b) + (P[-1][q] * (1 - a) + P[2][q] * a) * b for q in range(3)]; t, e = g.uniform(0, 6.28), g.uniform(-.2, 1.); c, s = math.cos(t) * size, math.sin(t) * size; l = g.uniform(.7, 1.5); i = len(V); V += [(p[0] - s * .28, p[1] + c * .28, p[2]), (p[0] + s * .28, p[1] - c * .28, p[2]), (p[0] + c * l, p[1] + s * l, p[2] + size * e * l)]; Q.append((i, i + 1, i + 2))
        Q and m.add(k, V, Q)

# ---------- 地形：城里的地面有坡 ----------
CONT = [(.0, -.665), (.10, -.735), (.26, -.795), (.31, -.86), (.47, -.935), (.56, -.90), (.72, -.80), (.80, -.785), (.965, -.65), (1.0, -.55), (.965, -.42), (1.02, -.36), (1.0, -.10), (.95, -.02), (.90, .06), (.875, .15), (.82, .25), (.73, .325), (.60, .37), (.53, .42), (.51, .52), (.525, .62), (.50, .80), (.36, .90), (.18, .98), (.0, 1.04), (-.20, .96), (-.36, .90), (-.50, .80), (-.52, .62), (-.49, .46), (-.53, .31), (-.62, .245), (-.72, .19), (-.80, .15), (-.92, .055), (-1.02, -.02), (-1.03, -.16), (-.975, -.20), (-.98, -.42), (-1.04, -.46), (-1.02, -.62), (-.93, -.71), (-.81, -.745), (-.78, -.80), (-.58, -.90), (-.47, -.935), (-.39, -.88), (-.23, -.80), (-.17, -.765), (-.05, -.69)]
CLIFF = [(.455, .50), (.47, .62), (.42, .76), (.33, .86), (.18, .93), (.0, .95), (-.18, .925), (-.34, .87), (-.44, .74), (-.475, .58), (-.462, .425), (-.33, .225), (-.195, .085), (-.03, .042), (.15, .050), (.288, .122), (.362, .235), (.400, .365)]
ZC, ZS = .370, .275                                                                                      # 崖顶
OLD = [(-.60, -.17), (-.42, -.21), (-.32, -.08), (-.12, -.10), (-.03, -.36), (.015, -.605), (-.06, -.645), (-.20, -.725), (-.40, -.835), (-.48, -.875), (-.56, -.83), (-.55, -.62), (-.50, -.44), (-.60, -.33)]
NEW = [(.31, -.33), (.52, -.27), (.66, -.21), (.80, -.10), (.945, -.10), (.955, -.36), (.91, -.44), (.935, -.60), (.79, -.73), (.55, -.855), (.47, -.875), (.33, -.80), (.27, -.62)]
MID = [(.02, -.06), (.27, -.02), (.33, -.16), (.30, -.36), (.25, -.62), (.12, -.68), (.07, -.60), (-.04, -.12)]
RA, RB = (-.385, .165), (-.545, -.16)                                                           # 左前方那道草坡：从崖顶滑到地面
def gz(x, y):
    """城里地面的高"""
    h = .050 * math.exp(-((x + .84) / .20) ** 2 - ((y + .36) / .26) ** 2) + .018 * math.exp(-((x + .70) / .12) ** 2 - ((y + .66) / .10) ** 2)
    e = math.hypot(x / .46, (y - .50) / .455)
    if y < .35: h += .085 * max(0, 1 - max(0, e - 1) / .42) ** 1.6 * (1 - sm(.20, .34, x)) * (1 - .0 * x)
    dx, dy = RB[0] - RA[0], RB[1] - RA[1]; L2 = dx * dx + dy * dy; t = ((x - RA[0]) * dx + (y - RA[1]) * dy) / L2; d = abs((x - RA[0]) * dy - (y - RA[1]) * dx) / math.sqrt(L2)
    if -.25 < t < 1.1 and d < .15: h = max(h, ZS * (1 - sm(-.05, 1.05, t) * .5 - max(0, min(1, t)) * .5) * (1 - sm(.045, .115, d)))
    return h
def ground(m, r):
    G = .0125; I = off(CONT, .05, True)[1]; nx, ny = int(2.12 / G), int(2.02 / G); Z = {}; V = {}
    I = I if inside((0, -.60), I) else off(CONT, .05, True)[0]
    def vert(i, j):
        if (i, j) not in V: x, y = -1.06 + (i + (hsh(i, j, 1) - .5) * .7) * G, -.97 + (j + (hsh(i, j, 2) - .5) * .7) * G; V[i, j] = (x, y, gz(x, y) + .010 * (noise(x * 22, y * 22, 5) - .5) * (1 if x < -.55 or .0 < x < .3 else .4))
        return V[i, j]
    for i in range(nx):
        for j in range(ny):
            x, y = -1.06 + (i + .5) * G, -.97 + (j + .5) * G
            if y > .30 or not inside((x, y), I) or inside((x, y), CLIFF): continue
            n = noise(x * 9, y * 9, 1) * .6 + noise(x * 31, y * 31, 2) * .4; o, w, c = inside((x, y), OLD), inside((x, y), NEW), inside((x, y), MID)
            if o: k = 'earth0' if n > .52 else 'earth1' if n > .36 else 'earth2'
            elif w: k = 'earth0' if n > .62 else 'plaza' if n > .45 else 'earth1'
            elif c or (-.3 < x < .34 and y > -.16): k = 'dark0' if n > .60 else 'dark1' if n > .38 else 'dark2'
            elif x < -.3: k = 'grass0' if n > .62 else 'grass1' if n > .48 else 'grass2' if n > .32 else 'grass3'
            else: k = 'grass3' if n > .55 else 'dark0' if n > .40 else 'dark1'
            Z.setdefault(k, []).append((i, j))
            if close(x, y) and k[:4] in ('gras', 'dark') and bare(x, y): A, B, C_, D_ = vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1); blades(m, k, 100, lambda: (lambda u, w: tuple((A[q] * (1 - u) + B[q] * u) * (1 - w) + (D_[q] * (1 - u) + C_[q] * u) * w - (.0002 if q == 2 else 0) for q in range(3)))(G2.random(), G2.random()), (.0013, .0040))
    for k, cs in Z.items():
        ix, v, f = {}, [], []
        for i, j in cs:
            q = []
            for c in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                if c not in ix: ix[c] = len(v); v.append(vert(*c))
                q.append(ix[c])
            f.append(tuple(q))
        m.add(k, v, f)

def tufts(m, r, n, box, ok, mats, a0, L=(.010, .022)):
    """草坡上顺着坡拖的一缕缕草，免得成片的光板"""
    for _ in range(n):
        x, y = r.uniform(box[0], box[1]), r.uniform(box[2], box[3])
        if not ok(x, y): continue
        a = a0 + (noise(x * 5, y * 5, 11) - .5) * 1.6; l, w, h = r.uniform(*L), r.uniform(.0035, .0065), r.uniform(.0035, .008); F = fr(x, y, a); z = gz(x, y) + .001; q = noise(x * 8, y * 8, 12); k = mats[min(len(mats) - 1, int((q * .7 + r.random() * .3) * len(mats)))]
        if close(x, y): blades(m, k, 26, lambda: (lambda u, v: (lambda q: (*q, gz(*q)))(F(u * l * .42, v * w * .8)))(G2.gauss(0, .5), G2.gauss(0, .5)), (.0030, .0075)); continue
        m.add(k, [(*F(-l / 2, 0), z), (*F(0, -w / 2), z), (*F(l / 2, 0), z), (*F(0, w / 2), z), (*F(-l * .1, 0), z + h)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])

# ---------- 树 ----------
def cypress(m, r, x, y, z, h, gold=False):
    R = h * .13; n = 7; zs = (0, .10, .34, .62, .84, 1); rs = (.55, .95, 1, .72, .38, .03); v = []; f = []
    for q, s in zip(zs, rs):
        for i in range(n): t = i * 2 * PI / n + q * 1.3; w = R * s * r.uniform(.82, 1.15); v.append((x + w * math.cos(t), y + w * math.sin(t), z + h * q))
    F = {'cyp': [], 'cyp2': [], 'gold': []}
    for l in range(len(zs) - 1):
        for i in range(n):
            j = (i + 1) % n; t = (i + .5) * 2 * PI / n + zs[l] * 1.3; lit = math.cos(t) * SUNV[0] + math.sin(t) * SUNV[1]; F['gold' if gold and l >= 2 and (l > 2 or lit > -.4) else 'cyp2' if lit > .1 or r.random() < .22 else 'cyp'].append((l * n + i, l * n + j, l * n + n + j, l * n + n + i))
    if close(x, y, .55): leafy(m, v, F, 26, .0032)
    for k, q in F.items():
        if q: m.add(k, list(v), q)
def blob(m, r, x, y, z, R, h, k=('bush', 'hedge')):
    """一丛矮树"""
    n = 7; v = []; F = {k[0]: [], k[1]: []}
    for q, s in ((0, .85), (.45, 1), (.82, .62), (1, .15)):
        for i in range(n): t = i * 2 * PI / n + q; w = R * s * r.uniform(.8, 1.2); v.append((x + w * math.cos(t), y + w * math.sin(t), z + h * q * r.uniform(.92, 1.08)))
    for l in range(3):
        for i in range(n): j = (i + 1) % n; F[k[1] if l >= 1 and r.random() < .55 else k[0]].append((l * n + i, l * n + j, l * n + n + j, l * n + n + i))
    F[k[1]].append(tuple(range(3 * n, 4 * n)))
    if close(x, y, .55): leafy(m, v, {q: [f[:4] for f in fs] for q, fs in F.items()}, 22, .0030)
    for q, f in F.items(): f and m.add(q, list(v), f)
def palm(m, r, x, y, z, h):
    m.box('wood', x, y, z, .0065, .0065, h, .3); s = r.uniform(0, 1)
    for i in range(9):
        t = s + i * 2 * PI / 9; c, q = math.cos(t), math.sin(t); L = h * .42 * r.uniform(.85, 1.1); w = .0055; P = [(0, h), (L * .5, h + .012), (L, h - L * .35)]; v = []
        if close(x, y, .6):                                                                # 走近了的棕榈：一根叶柄，两边一排细叶
            v, f = [], []
            for j in range(30):
                u = (j + .5) / 30; d = L * u; e = h + (.012 * 2 * u * 2 * (1 - u) * 2) * .5 + (.012 * (u * 2) if u < .5 else .012 + (-L * .35 - .012) * (u - .5) * 2); g_ = w * 2.6 * math.sin(math.pi * min(1, u * .9 + .12)) + .002
                for sd in (-1, 1): i0 = len(v); v += [(x + c * d, y + q * d, z + e), (x + c * (d + .0022), y + q * (d + .0022), z + e), (x + c * (d + g_ * .8) - q * sd * g_, y + q * (d + g_ * .8) + c * sd * g_, z + e - g_ * G2.uniform(.2, .7))]; f.append((i0, i0 + 1, i0 + 2))
            m.add('palm2' if i % 3 == 0 else 'palm', v, f); continue
        for d, e in P: v += [(x + c * d - q * w, y + q * d + c * w, z + e), (x + c * d + q * w, y + q * d - c * w, z + e)]
        m.add('palm2' if i % 3 == 0 else 'palm', v, [(0, 1, 3, 2), (2, 3, 5, 4)])
def rock(m, r, x, y, z, s, k='rock1'): n = r.choice((5, 6, 7)); P = [(x + s * r.uniform(.7, 1.1) * math.cos(i * 6.283 / n), y + s * r.uniform(.6, 1.) * math.sin(i * 6.283 / n)) for i in range(n)]; m.prism(k, P, z - s * .5, z + s * r.uniform(.4, .9), r.uniform(.5, .8))

# ---------- 神殿 ----------
def temple(m, x, y, z, W, L, a, nf, ns, hc, cr, rise, steps=3, st=.009, sw=.012, roof='roofw', rib='roofv', kc='marble', ribs=9, cella=(.62, .74), he=.030, eave=.012, acro=True):
    """三角顶、四面柱廊的神殿：W 是正面宽，L 是屋脊长，正面朝局部的 −v（a=0 时朝南）"""
    F = fr(x, y, a)
    for i in range(steps): g = (steps - i) * sw; m.box('marble' if i % 2 == 0 else 'stone', x, y, z + i * st - (.02 if i == 0 else 0), W + 2 * g, L + 2 * g, st + (.02 if i == 0 else 0), a)
    z1 = z + steps * st; U, V = W / 2 - cr * 1.4, L / 2 - cr * 1.4; m.box('gloom', x, y, z1, W * cella[0], L * cella[1], hc, a); C = [(-U + 2 * U * i / (nf - 1), s * V) for i in range(nf) for s in (-1, 1)] + [(s * U, -V + 2 * V * i / (ns - 1)) for i in range(1, ns - 1) for s in (-1, 1)]
    for u, v in C: column(m, *F(u, v), z1, cr, hc, a, kc)
    for s in (-1, 1): m.box('stone2', *F(s * W * cella[0] * .36, -L * cella[1] / 2 - .001), z1, W * .04, .006, hc, a)     # 殿门两侧的壁柱
    z2 = z1 + hc; m.box('stone', x, y, z2, W, L, he * .42, a); m.box('stone3', x, y, z2 + he * .42, W * .985, L * .99, he * .34, a)
    for s in (-1, 1):                                                                           # 楣上一排小竖块
        for i in range(2 * nf - 1): m.box('stone', *F(-U + 2 * U * i / (2 * nf - 2), s * (L / 2 - .001)), z2 + he * .42, cr * .9, .005, he * .34, a)
        for i in range(2 * ns - 1): m.box('stone', *F(s * (W / 2 - .001), -V + 2 * V * i / (2 * ns - 2)), z2 + he * .42, .005, cr * .9, he * .34, a)
    z3 = z2 + he * .76; Wo, Lo = W / 2 + eave, L / 2 + eave; m.box('marble', x, y, z3, 2 * Wo, 2 * Lo, he * .24, a); z4 = z3 + he * .24
    ext(m, 'stone3', F, [(-W / 2 + .004, z4), (W / 2 - .004, z4), (0, z4 + rise * .93)], -L / 2 + .006, L / 2 - .006, 'v')                                 # 山花往里凹
    t = max(.005, he * .2); ext(m, roof, F, [(-Wo, z4), (-Wo + t * 2.2, z4), (0, z4 + rise - t * .4), (Wo - t * 2.2, z4), (Wo, z4), (Wo, z4 + t * .7), (0, z4 + rise + t), (-Wo, z4 + t * .7)], -Lo, Lo, 'v')
    for i in range(ribs):
        v = -Lo + 2 * Lo * (i + .5) / ribs
        for s in (-1, 1): m.beam(rib, (*F(0, v), z4 + rise + t - .0005), (*F(s * Wo, v), z4 + t * .7 - .0005), .0032, .0022)
    m.beam('marble', (*F(0, -Lo), z4 + rise + t - .001), (*F(0, Lo), z4 + rise + t - .001), .009, .0045)
    for s in (-1, 1): m.beam('marble', (*F(s * (Wo - .003), -Lo), z4 + t * .7), (*F(s * (Wo - .003), Lo), z4 + t * .7), .006, .003)
    if acro:
        for v in (-1, 1): m.box('marble', *F(0, v * (Lo - .006)), z4 + rise + t, .012, .012, .014, a); [m.box('marble', *F(s * (Wo - .007), v * (Lo - .006)), z4 + t * .7, .010, .010, .010, a) for s in (-1, 1)]
    return z4 + rise
def arches(m, k, p, q, z0, zt, w, n, pier, crown=.012, kp=None, seg_=9):
    """一排真的透空的圆拱"""
    a = math.atan2(q[1] - p[1], q[0] - p[0]); L = math.hypot(q[0] - p[0], q[1] - p[1]); F = fr(*p, a); b = L / n; R = (b - pier) / 2; zs = zt - crown - R
    for i in range(n):
        c = (i + .5) * b; P = [(c - b / 2, zs), (c - R, zs)] + [(c - R * math.cos(PI * j / seg_), zs + R * math.sin(PI * j / seg_)) for j in range(1, seg_)] + [(c + R, zs), (c + b / 2, zs), (c + b / 2, zt), (c - b / 2, zt)]; ext(m, k, F, P, -w / 2, w / 2, 'v')
    for i in range(n + 1): W = pier if 0 < i < n else pier; m.box(kp or k, *F(i * b, 0), z0, W, w, zs - z0, a); m.box('marble', *F(i * b, 0), zs - .004, W + .006, w + .006, .006, a)
    return zs
def halfarch(m, x, y, z, h, R, a, a0, a1, w=.026, t=.018, legs=(1, 1), n=9):
    """独立的断拱：只剩一段的石头拱圈"""
    F = fr(x, y, a); zs = z + h - R - t
    for i in range(n):
        p, q = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + .93) / n; ext(m, 'marble' if i % 2 else 'stone', F, [(R * math.cos(p), zs + R * math.sin(p)), ((R + t) * math.cos(p), zs + (R + t) * math.sin(p)), ((R + t) * math.cos(q), zs + (R + t) * math.sin(q)), (R * math.cos(q), zs + R * math.sin(q))], -w / 2, w / 2, 'v')
    for s, g in zip((1, -1), legs):
        if g: u = s * (R + t / 2); H = (zs - z) * g; m.box('stone', *F(u, 0), z - .03, t * 1.5, w * 1.2, .05, a); m.box('stone', *F(u, 0), z, t, w, H, a); m.box('marble', *F(u, 0), z + H - .006, t * 1.5, w * 1.25, .008, a); m.box('stone2', *F(u, 0), z + H * .5, t * 1.2, w * 1.1, .006, a)

# ---------- 房子 ----------
def wins(m, r, x, y, z, w, d, h, a, k='win', sp=.0165):
    """朝我们这边的墙上开暗窗"""
    F = fr(x, y, a); ns = max(1, int(h / .0195))
    for i in range(4):
        b = a + i * PI / 2; n = (math.sin(b), -math.cos(b))
        if n[1] > -.22: continue
        W, D = (w, d) if i % 2 == 0 else (d, w); c = max(1, int((W - .006) / sp))
        for s in range(ns):
            for j in range(c):
                if r.random() < .10: continue
                u = ((j + .5) / c - .5) * (W - .004); door = s == 0 and j == c // 2; quad(m, 'wood' if door else k, x + n[0] * (D / 2 + .0008) - n[1] * u, y + n[1] * (D / 2 + .0008) + n[0] * u, z + (.001 if door else .006 + s * (h - .003) / ns), .0066, .012 if door else .0088, n)
                if close(x, y, .36) and not door:                                             # 走近了的窗：石头窗套、窗台、中梃
                    e = (-n[1], n[0]); X, Y, Z_ = x + n[0] * (D / 2 + .0012) - n[1] * u, y + n[1] * (D / 2 + .0012) + n[0] * u, z + .006 + s * (h - .003) / ns; A_ = math.atan2(e[1], e[0])
                    for o, dz, a_, b_ in ((-.0040, -.0008, .0014, .0104), (.0040, -.0008, .0014, .0104), (0, .0088, .0102, .0016), (0, -.0016, .0110, .0014)): m.box('stone2', X + e[0] * o, Y + e[1] * o, Z_ + dz, a_, .0024 if dz > -.001 else .0040, b_, A_)
                    m.box('wood', X, Y, Z_, .0005, .0012, .0088, A_); m.box('wood', X, Y, Z_ + .0044, .0066, .0012, .0005, A_)
def gable(m, x, y, z, w, d, h, a, wk, rk, rise=None, e=.0045, cap=True):
    """双坡小房：屋脊沿局部 u，檐口挑出来"""
    F = fr(x, y, a); rise = rise or d * .34; D = d / 2; ext(m, wk, F, [(-D, z), (D, z), (D, z + h), (0, z + h + rise), (-D, z + h)], -w / 2, w / 2, 'u'); s = rise / D * e; t = .0035
    ext(m, rk, F, [(-D - e, z + h - s), (0, z + h + rise), (D + e, z + h - s), (D + e, z + h - s + t), (0, z + h + rise + t), (-D - e, z + h - s + t)], -w / 2 - e * .8, w / 2 + e * .8, 'u')
    if cap: m.beam({'tile0': 'tile1', 'tile1': 'tile0', 'tile2': 'tile1', 'tile3': 'tile2', 'tilew': 'marble', 'roofw': 'marble', 'marble': 'marble'}.get(rk, 'tile2'), (*F(-w / 2 - e * .8, 0), z + h + rise + t - .001), (*F(w / 2 + e * .8, 0), z + h + rise + t - .001), .0045, .0028)
def hip(m, x, y, z, w, d, h, a, wk, rk, rise=None, e=.005):
    """四坡顶"""
    F = fr(x, y, a); rise = rise or d * .30; m.box(wk, x, y, z, w, d, h, a); W, D = w / 2 + e, d / 2 + e; q = max(.0, W - D); zt = z + h; v = [(*F(-W, -D), zt), (*F(W, -D), zt), (*F(W, D), zt), (*F(-W, D), zt), (*F(-W, -D), zt + .003), (*F(W, -D), zt + .003), (*F(W, D), zt + .003), (*F(-W, D), zt + .003), (*F(-q, 0), zt + rise), (*F(q, 0), zt + rise)]
    m.add(rk, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 9), (6, 7, 8, 9), (7, 4, 8)])
def flat(m, r, x, y, z, w, d, h, a, wk, tk, para=.006):
    """平顶：一圈女儿墙，顶上一间小屋"""
    F = fr(x, y, a); m.box(wk, x, y, z, w, d, h, a); m.box(tk, x, y, z + h, w * .98, d * .98, .001, a); P = [F(i * (w / 2 - .002), j * (d / 2 - .002)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; strip(m, wk if tk != 'tilew' else 'tilew', P, .0045, z + h, para, True)
    if w > .034 and r.random() < .7: u, v = r.choice((-1, 1)) * w * .22, d * .18; m.box(wk, *F(u, v), z + h, w * .32, d * .36, .012, a); m.box(tk, *F(u, v), z + h + .012, w * .36, d * .40, .0025, a)
def lean(m, x, y, z, w, d, h, a, wk, rk):
    """靠在大房子边上的一面坡矮屋"""
    F = fr(x, y, a); ext(m, wk, F, [(-d / 2, z), (d / 2, z), (d / 2, z + h), (-d / 2, z + h * .68)], -w / 2, w / 2, 'u'); ext(m, rk, F, [(-d / 2 - .004, z + h * .64), (d / 2, z + h), (d / 2, z + h + .0035), (-d / 2 - .004, z + h * .64 + .0035)], -w / 2 - .003, w / 2 + .003, 'u')
def home(m, r, x, y, w, d, h, a, new=False, wk=None, rk=None, kind=None):
    z = min(gz(x + i * w * .4, y + j * d * .4) for i in (-1, 1) for j in (-1, 1)) - .012; h += .012 + max(0, gz(x, y) - z - .012) * .5
    wk = wk or (r.choices(('grey', 'ochre', 'ochre2', 'apricot', 'green'), (26, 34, 22, 10, 7)) if new else r.choices(('ochre', 'ochre2', 'apricot', 'green', 'grey'), (44, 22, 16, 13, 5)))[0]
    rk = rk or (r.choices(('tilew', 'tile1', 'tile2', 'tile3', 'tileb'), (26, 28, 19, 22, 4)) if new else r.choices(('tile0', 'tile1', 'tile2', 'tile3', 'tilew', 'tileb'), (24, 30, 18, 14, 11, 3)))[0]
    kind = kind or r.choices(('gable', 'cross', 'hip', 'flat'), (24, 8, 14, 54) if new else (56, 14, 16, 14))[0]
    if kind == 'flat': flat(m, r, x, y, z, w, d, h, a, wk, rk if rk in ('tilew', 'tile3') else r.choice(('plaza', 'stone2', 'ochre2', 'earth0', 'grey')))
    elif kind == 'hip': hip(m, x, y, z, w, d, h, a, wk, rk) if w >= d else hip(m, x, y, z, d, w, h, a + PI / 2, wk, rk)
    else:
        gable(m, x, y, z, w, d, h, a, wk, rk) if w >= d else gable(m, x, y, z, d, w, h, a + PI / 2, wk, rk)
        if kind == 'cross' and w > .034: F = fr(x, y, a); s = r.choice((-1, 1)); gable(m, *F(s * w * .22, -d * .34), z, d * .7, w * .42, h * .86, a + PI / 2, wk, rk)
    if h > .050: wins(m, r, x, y, z + .012, w, d, h - .012, a, r.choices(('win', 'shut', 'shutb'), (7, 3, 1))[0])
    F = fr(x, y, a); q = r.random()
    if q < .28 and kind in ('gable', 'cross'): m.box('ochre2', *F(w * r.choice((-.28, .28)), d * .12), z + h, .0075, .0075, d * .30 + .010, a)
    elif q < .46 and not new: lean(m, *F(w * r.uniform(-.2, .2), -d / 2 - .009), z, w * .55, .018, .026, a, wk, r.choice(('tile1', 'tile3', 'tile2')))
def town(m, r, P, a0, size, keep, bend, new=False, blocks=(), hs=(.030, .046, .072), lane=.015, alley=(.11, .19)):
    """顺着弯街排房子：两排背靠背，隔一条巷。bend(u) 给出这一排往前后弯多少"""
    ca, sa = math.cos(a0), math.sin(a0); U = [x * ca + y * sa for x, y in P]; V = [-x * sa + y * ca for x, y in P]; v = min(V) - .06; row = 0; n = 0; trees = []
    while v < max(V) + .06:
        D = size * r.uniform(.84, 1.0); u = min(U) + r.uniform(0, size); run = 0; lim = r.uniform(*alley)
        while u < max(U):
            f = r.random(); big, mid = f < .09, f < .42; w = size * (r.uniform(1.25, 1.6) if big else r.uniform(.95, 1.2) if mid else r.uniform(.66, .92)); d = D * (1.05 if big else r.uniform(.84, 1.)); c = u + w / 2; b = bend(c); s = (bend(c + .01) - bend(c - .01)) / .02; a = a0 + math.atan(s); vv = v + b + (r.uniform(-.1, .1) * (D - d)); x, y = c * ca - vv * sa, c * sa + vv * ca; u += w + .0022; run += w
            if run > lim: u += .012; run = 0; lim = r.uniform(*alley); trees.append((x, y))
            G = fr(x, y, a)
            if not all(inside(G(i * w * .42, j * d * .42), P) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))): continue
            if any(math.hypot(x - bx, y - by) < br + w * .30 for bx, by, br in blocks) or r.random() > keep(x, y): continue
            h = (r.uniform(.8, 1.2) * hs[2] if big or (mid and r.random() < .22) else r.uniform(.8, 1.2) * hs[1] if mid else r.uniform(.75, 1.25) * hs[0]); home(m, r, x, y, w, d, h, a, new); n += 1
        row += 1; v += size * .985 + (lane if row % 2 == 0 else .002)
    return n, trees

# ---------- 石崖 ----------
def crag(m, r, top, z1, zb=-.03, step=.0115, flare=.030, mats=('rock0', 'rock1', 'rock2', 'rock3', 'rock4'), cut=lambda x, y: True, lv=15, run=(3, 4, 5, 6, 7, 9)):
    """直立的石崖：竖着裂成一块块，块与块之间是深缝，每块在不同的高处往外错一级"""
    S = []; n = len(top)
    for i in range(n):
        p, q = top[i], top[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1]); c = max(1, round(L / step)); nx, ny = (q[1] - p[1]) / L, -(q[0] - p[0]) / L
        S += [(p[0] + (q[0] - p[0]) * j / c, p[1] + (q[1] - p[1]) * j / c, nx, ny) for j in range(c)]
    N = len(S); D = []; T = []; i = 0
    while i < N:                                                                                # 沿崖边切成宽窄不一的竖块
        c = min(r.choice(run), N - i); o = r.choice((-.020, -.012, -.004, .002, .008, .014)); l1, l2 = r.uniform(.45, .85), r.uniform(.12, .42); e1, e2 = r.choice((0, .006, .014, .022)), r.choice((.004, .012, .024)); t = r.random()
        for j in range(c): D.append((o, l1, l2, e1, e2, -.030 if j == 0 else 0)); T.append(t)
        i += c
    zs = [zb + (z1 - zb) * (j / lv) for j in range(lv + 1)]; V = []
    for j, z in enumerate(zs):
        h = (z - zb) / (z1 - zb)
        for i, (x, y, nx, ny) in enumerate(S): o, l1, l2, e1, e2, ck = D[i]; d = o + (e1 if h < l1 else 0) + (e2 if h < l2 else 0) + flare * (1 - h) + ck * (1 - .5 * h) + (hsh(i // 2, j, 7) - .5) * .009; d = d if j < lv else max(-.005, min(d, .010)); V.append((x + nx * d, y + ny * d, z + (0 if j in (0, lv) else (hsh(i, j, 9) - .5) * .010)))
    F = {}
    for j in range(lv):
        for i in range(N):
            if not cut(S[i][0], S[i][1]): continue
            k = (i + 1) % N; h = (j + .5) / lv; q = (1 - h) * 3.6 + (T[i] - .5) * 2.3 + (hsh(i, j, 3) - .5) * .7 + (.9 if D[i][5] else 0) + (-.9 if ny_lit(S[i]) else 0); F.setdefault(mats[max(0, min(4, int(q + .3)))], []).append((j * N + i, j * N + k, j * N + N + k, j * N + N + i))
    for k, f in F.items():
        ix = {}; v = []; g = []
        for q in f:
            for c in q:
                if c not in ix: ix[c] = len(v); v.append(V[c])
            g.append(tuple(ix[c] for c in q))
        m.add(k, v, g)
    m.add('plaza', [V[lv * N + i] for i in range(N)], [tuple(range(N))]); return [V[lv * N + i][:2] for i in range(N)]
ny_lit = lambda s: s[2] * SUNV[0] + s[3] * SUNV[1] > .25
RC, RR = (.010, .500), .325                                                                     # 台阶圈的圆心、外半径
TC, TA = (.012, .537), .52                                                                      # 大殿的中心、转角
ZL = ZC + .064                                                                                  # 草地的高
def acropolis(m, r):
    E = crag(m, r, CLIFF, ZC, step=.0092, lv=20, run=(4, 5, 6, 8, 10, 13)); TF = fr(*TC, TA)
    S = [(-.455, .30), (-.475, .20), (-.43, .115), (-.33, .085), (-.245, .115), (-.27, .20), (-.36, .30)]; crag(m, r, S, ZS + .012, step=.012, flare=.022, lv=11)          # 左肩那块矮一截的台地
    A = [(-.445, .225), (-.425, .135), (-.335, .112), (-.262, .132)]                                # 台地上没有顶的柱廊，两张官方图都有
    m.box('stone', -.35, .165, ZS + .010, .17, .085, .008, -.10); strip(m, 'marble', [(-.43, .222), (-.275, .205)], .012, ZS + .018, .070)
    for i in range(9): x, y = seg((-.426, .140), (-.272, .124), i / 8); column(m, x, y, ZS + .018, .0062, .062, -.1)
    for i in range(4): x, y = seg((-.426, .140), (-.430, .215), i / 3); column(m, x, y, ZS + .018, .0062, .062, -.1)
    m.beam('marble', (-.434, .1405, ZS + .080), (-.310, .1275, ZS + .080), .016, .013); m.beam('marble', (-.4265, .135, ZS + .080), (-.431, .222, ZS + .080), .016, .013); m.box('stone', -.268, .165, ZS + .018, .012, .075, .050, -.1)
    # 崖边：石沿、矮栏杆、垂下来的草
    front = off(CLIFF, .026, True)[1]; n = len(E); k = len(front)
    for i in range(k):
        p, q = front[i], front[(i + 1) % k]
        if max(p[1], q[1]) > .77: continue
        m.beam('stone', (*p, ZC - .004), (*q, ZC - .004), .015, .009); m.beam('marble', (*p, ZC + .021), (*q, ZC + .021), .0078, .0055); m.box('stone', *p, ZC, .012, .012, .030, .3)
        for x, y, a, N, w in along(p, q, .0175, .006): m.box('marble', x, y, ZC, .0055, .0055, .022, a)
    for i in range(0, n, 2):
        x, y = E[i]
        if y < .42 and noise(i * .13, 3, 4) > .50: s = r.uniform(.008, .017); nx, ny = x - RC[0], y - RC[1]; l = math.hypot(nx, ny); blob(m, r, x + nx / l * .006, y + ny / l * .006, ZC - r.uniform(.022, .034), s, .030, ('dark0', 'grass3'))
    for t, q in ((38, .385), (52, .375), (20, .405), (64, .40), (150, .395), (75, .385), (30, .43), (142, .42)): x, y = RC[0] + q * math.cos(rad(t)), RC[1] + q * math.sin(rad(t)); blob(m, r, x, y, ZC - .003, r.uniform(.012, .020), r.uniform(.018, .030), ('hedge', 'grass3')); m.prism('grass3', poly(9, r.uniform(.022, .034), r.random(), x + .01, y - .012), ZC - .002, ZC + .003)
    for q, w in ((.352, .003), (.402, .003)): arc(m, 'stone3', *RC, q, q + w, rad(-12), rad(68), ZC - .004, ZC + .0012, 16); arc(m, 'stone3', *RC, q, q + w, rad(118), rad(196), ZC - .004, ZC + .0012, 16)
    for i in range(24): t = rad(-12 + 9.4 * i); (i < 9 or i > 14) and m.beam('stone3', (RC[0] + .33 * math.cos(t), RC[1] + .33 * math.sin(t), ZC - .003), (RC[0] + .43 * math.cos(t), RC[1] + .43 * math.sin(t), ZC - .003), .003, .0042)
    for x, y, w, d, h, a in ((.345, .705, .070, .044, .030, -.55), (.275, .790, .060, .040, .034, -.75), (.405, .600, .040, .034, .022, -.2), (-.395, .650, .056, .040, .034, 1.2)): hip(m, x, y, ZC - .002, w, d, h, a, 'stone2', 'roofw', d * .22)
    # 台阶圈
    arc(m, 'stone', *RC, .295, RR, 0, 2 * PI, ZC - .004, ZC + .030, 72); arc(m, 'marble', *RC, RR - .012, RR + .004, 0, 2 * PI, ZC + .030, ZC + .036, 72)
    for i in range(72):
        t = i * 2 * PI / 72 + .02
        if math.sin(t) < .3: m.box('marble' if i % 4 == 0 else 'stone2', RC[0] + (RR + .001) * math.cos(t), RC[1] + (RR + .001) * math.sin(t), ZC, .006, .006, .030, t)
    for i in range(4):
        q = RR - .014 - .0178 * (i + 1); z = ZC + .028 + .009 * i; arc(m, 'stone2', *RC, q - .002, q + .0178, 0, 2 * PI, ZC, z, 72); arc(m, 'marble' if i % 2 else 'stone', *RC, q, q + .0118, 0, 2 * PI, ZC, z + .007, 72)
    LR = RR - .014 - .0178 * 4 + .002; m.prism('grass3', poly(48, LR, 0, *RC), ZC, ZL)
    d = (math.sin(TA), -math.cos(TA)); p0 = TF(0, -.200)
    m.beam('stone', (p0[0], p0[1], ZL - .002), (p0[0] + d[0] * .05, p0[1] + d[1] * .05, ZL - .002), .046, .005)
    for i in range(9): s = .046 + i * .0125; x, y = p0[0] + d[0] * s, p0[1] + d[1] * s; m.box('marble' if i % 2 else 'stone', x, y, ZC - .002, .050, .0128, .066 - i * .0070, TA)
    for s in (-1, 1): a, b = TF(s * .029, -.245), TF(s * .029, -.352); m.beam('marble', (*a, ZL - .002), (*b, ZC + .006), .008, .010)
    maze(m, r, TF, LR, p0, d)
    # 大殿
    temple(m, *TC, ZL, .250, .345, TA, 8, 10, .162, .0076, .048, 3, .0095, .013, he=.034, eave=.013, ribs=11, cella=(.54, .72))
    # 身后偏左：在修的第一神殿
    x, y = TF(-.082, .288); W, L = .205, .160; F = fr(x, y, TA); z = ZC
    for i, (g, h) in enumerate(((.040, .026), (.026, .022), (.012, .020))): m.box('marble' if i != 1 else 'stone', x, y, z, W + g, L + g, h, TA); z += h
    m.box('gloom', x, y, z, W * .56, L * .46, .262, TA); m.box('stone2', *F(-W * .1, -L * .1), z, W * .34, L * .5, .258, TA); hc = .262; U, Q = W / 2 - .012, L / 2 - .012
    for i in range(7):
        for s in (-1, 1): column(m, *F(-U + 2 * U * i / 6, s * Q), z, .0074, hc, TA)
    for i in range(1, 4):
        for s in (-1, 1): column(m, *F(s * U, -Q + 2 * Q * i / 4), z, .0072, hc, TA)
    z += hc; m.box('stone', x, y, z, W + .004, L + .004, .014, TA); m.box('stone3', x, y, z + .014, W - .002, L - .002, .008, TA); m.box('marble', x, y, z + .022, W + .020, L + .020, .008, TA); m.box('roofv', x, y, z + .030, W - .02, L - .02, .002, TA); strip(m, 'marble', [F(i * (W / 2 + .004), j * (L / 2 + .004)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .010, z + .030, .008, True); m.box('gloom', *F(.02, 0), z + .0305, W * .42, L * .34, .002, TA)
    for i, h in ((0, .100), (1, .084), (2, .112), (4, .078)): X, Y = F(-U + 2 * U * (i + .5) / 6, -Q - .010); m.box('blue', X, Y, z - .004 - h, .0165, .003, h, TA)
    for i, h in ((0, .110), (1, .090), (2, .122), (3, .084)): X, Y = F(-U - .010, -Q + 2 * Q * (i + .5) / 4); m.box('blue', X, Y, z - .004 - h, .003, .0175, h, TA)
    frame(m, *F(W * .36, -L / 2 - .016), ZC + .060, W * .34, .026, z - ZC - .02, TA, 7, .0045, deck=(2, 4, 6)); frame(m, *F(W / 2 + .018, 0), ZC + .060, .026, L * .9, z - ZC - .04, TA, 7, .0045, deck=(3, 5)); truss(m, F(-W * .30, .02), F(W * .56, .02), z + .034, .030, 9, .0048); m.box('steel', *F(W * .50, .02), z + .030, .010, .010, .060, TA); m.beam('steel', (*F(W * .50, .02), z + .088), (*F(W * .16, .02), z + .064), .004, .004)
    # 大殿右后的小门廊
    F = fr(.262, .628, TA); m.box('marble', *F(0, 0), ZC + .03, .090, .060, .040, TA)
    for i in range(4):
        for s in (-1, 1): column(m, *F(-.036 + .024 * i, s * .022), ZC + .070, .0050, .070, TA)
    m.box('marble', *F(0, 0), ZC + .140, .092, .062, .012, TA); m.box('roofw', *F(0, 0), ZC + .152, .100, .070, .004, TA)
    # 正面右前角的细高石柱，顶上一个小人像
    x, y = .222, .336; m.box('marble', x, y, ZL - .01, .046, .046, .016, TA); m.box('stone', x, y, ZL + .006, .034, .034, .016, TA); cyl(m, 'stone', x, y, ZL + .022, .0128, .372, 10, .82)
    for z in (.10, .20, .30): cyl(m, 'marble', x, y, ZL + z, .0132 - z * .006, .006, 10)
    m.prism('marble', poly(10, .0105, 0, x, y), ZL + .390, ZL + .402, 1.6); m.box('marble', x, y, ZL + .402, .034, .034, .006, TA); cyl(m, 'stone', x, y, ZL + .408, .0072, .018, 7, .7); m.box('stone', x, y, ZL + .420, .020, .006, .006, TA); cyl(m, 'marble', x, y, ZL + .426, .0045, .009, 6)
    # 崖边散着的独立石柱和断拱
    for x, y, h, R in ((-.405, .455, .165, .0105), (-.385, .405, .075, .0125), (.395, .500, .170, .0105), (.415, .555, .115, .0115), (.372, .455, .085, .0125), (.405, .640, .140, .0105)): stub(m, r, x, y, ZC, R, h, 'stone', 9, h > .15)
    halfarch(m, -.105, .147, ZC, .118, .024, .30, PI * .28, PI, .018, .013, (0, 1), 7); halfarch(m, .368, .335, ZC, .125, .026, -.7, 0, PI * .66, .020, .014, (1, 0), 7)
    # 尖柏
    for x, y, h, g in ((-.272, .530, .170, 0), (-.268, .592, .205, 0), (-.300, .478, .120, 0), (.300, .560, .150, 1), (.335, .610, .185, 1), (.200, .700, .175, 1)): cypress(m, r, x, y, ZC + .02, h, bool(g))
    # 崖顶南沿的白房子：外圈一排贴着栏杆，里圈一排贴着台阶
    B = []; W = lambda t, q: (RC[0] + q * math.cos(rad(t)), RC[1] + q * math.sin(rad(t)))
    for t, q, w, d, h, kd in ((206, .392, .072, .046, .030, 'g'), (219, .400, .062, .044, .036, 'f'), (232, .382, .078, .046, .040, 'a'), (243, .408, .058, .040, .028, 'h'), (251.5, .372, .050, .040, .042, 'g'), (255, .422, .074, .036, .026, 'h'), (262, .372, .060, .042, .032, 'f'), (268.5, .412, .064, .048, .034, 'g'), (274, .368, .046, .036, .046, 'h'), (281, .412, .080, .050, .040, 'c'), (287, .366, .058, .036, .030, 'g'), (294, .412, .066, .046, .034, 'h'), (301, .372, .062, .040, .044, 'f'), (306.5, .422, .060, .044, .030, 'g'), (313, .374, .052, .038, .034, 'h'), (320, .410, .082, .050, .042, 'a'), (331, .386, .060, .042, .032, 'g'), (342, .378, .056, .042, .038, 'h'), (353, .384, .054, .040, .030, 'f'), (168, .398, .066, .046, .034, 'h'), (180, .392, .058, .044, .042, 'g'), (192, .372, .046, .034, .028, 'f')):
        x, y = W(t, q); a = rad(t + 90); a = round((a - .25) / .35) * .35 + .25; a = (a + PI / 2) % PI - PI / 2
        if not all(inside(fr(x, y, a)(i * w * .54, j * d * .54), front) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))): q -= .016; x, y = W(t, q)
        z = ZC - .002
        if kd == 'g': gable(m, x, y, z, w, d, h, a, 'stone2', 'roofw', d * .24)
        elif kd == 'h': hip(m, x, y, z, w, d, h, a, 'stone2', 'roofw', d * .24)
        elif kd == 'f': flat(m, r, x, y, z, w, d, h, a, 'stone2', 'tilew')
        elif kd == 'c': hip(m, x, y, z, w, d, h, a, 'stone', 'roofw', d * .20); hip(m, x, y, z + h, w * .55, d * .55, .018, a, 'stone2', 'roofw', d * .16)
        else:                                                                                   # 带拱廊的
            m.box('gloom', x, y, z, w * .9, d * .8, h, a); F = fr(x, y, a); p, q_ = F(-w / 2, -d / 2 + .004), F(w / 2, -d / 2 + .004); arches(m, 'stone', p, q_, z, z + h, .008, 4, .007, .006); m.box('stone2', *F(0, .004), z, w, d - .012, h - .002, a); hip(m, x, y, z + h, w, d, .003, a, 'marble', 'roofw', d * .2)
        if kd in 'gfhc' and h > .033: wins(m, r, x, y, z, w, d, h, a, 'gloom', .014)
    for t, q in ((214, .365), (238, .44), (277, .44), (310, .398), (326, .365), (347, .41), (200, .425), (160, .36)): x, y = W(t, q); blob(m, r, x, y, ZC - .004, r.uniform(.009, .014), .022) if r.random() < .6 else cypress(m, r, x, y, ZC - .004, .06)
def maze(m, r, TF, LR, p0, d):
    """草地上折来折去的白矮墙：先走一遍迷宫，再拆掉一半"""
    c = .0215; ok = lambda i, j: (lambda p: math.hypot(p[0] - RC[0], p[1] - RC[1]) < LR - .014 and not (abs(i * c) < .163 and abs(j * c) < .212) and not (abs(i * c) < .034 and j < 0))(TF(i * c, j * c)); N = {(i, j) for i in range(-14, 15) for j in range(-16, 17) if ok(i, j)}; seen = set(); W = []
    for s in sorted(N):
        if s in seen: continue
        st = [s]; seen.add(s)
        while st:
            i, j = st[-1]; q = [(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + a, j + b) in N and (i + a, j + b) not in seen]
            if not q: st.pop(); continue
            t = r.choice(q); seen.add(t); W.append(((i, j), t)); st.append(t)
    for p, q in W:
        if r.random() < .74: a, b = TF(p[0] * c, p[1] * c), TF(q[0] * c, q[1] * c); x, y = seg(a, b, .5); m.box('marble', x, y, ZL - .002, c + .006, .006, .013, TA + (0 if p[1] == q[1] else PI / 2))
    for i, j in sorted(N):
        if r.random() < .13: x, y = TF((i + .5) * c, (j + .5) * c); (i + 1, j + 1) in N and blob(m, r, x, y, ZL - .002, .0065, .012, ('hedge', 'grass3'))
def spurs(m, r):
    for P, h in (([(.10, .10), (.115, .035), (.165, .018), (.225, .038), (.24, .10)], .235), ([(.275, .16), (.285, .085), (.335, .085), (.372, .14), (.385, .23), (.34, .24)], .305), ([(-.205, .11), (-.20, .055), (-.155, .030), (-.105, .040), (-.095, .09)], .175), ([(-.06, .09), (-.05, .035), (-.02, .022), (.0, .05)], .120), ([(-.485, .36), (-.505, .26), (-.46, .24), (-.40, .30)], .24)):
        crag(m, r, P, h, step=.012, flare=.026, lv=9); C = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
        for _ in range(5): x, y = C[0] + r.uniform(-.035, .035), C[1] + r.uniform(-.035, .02); blob(m, r, x, y, h - .006, r.uniform(.010, .018), r.uniform(.012, .022), ('dark0', 'grass3'))
        for p in P[1:-1]: blob(m, r, p[0], p[1] - .004, h - r.uniform(.012, .03), r.uniform(.009, .014), .024, ('dark0', 'grass3'))
def cliff_foot(m, r):
    """崖脚：钢架、贴着崖的灰顶楼、半嵌在石头里的旧拱龛、碎石"""
    for x, y, w, d, h, n in ((-.055, .010, .034, .030, .230, 6), (.085, -.004, .030, .030, .290, 7), (.165, .022, .040, .030, .180, 4), (.245, .050, .034, .030, .250, 6), (-.225, .040, .030, .028, .170, 4)): frame(m, x, y, gz(x, y) - .01, w, d, h, .1, n, .0050, deck=(n - 2, n))
    truss(m, (-.055, .004), (.085, -.012), .200, .024, 8, .0045); truss(m, (.165, .018), (.245, .040), .150, .022, 5, .0045)
    for x, y, w, d, h, a, k, wk in ((-.215, -.015, .070, .048, .125, .12, 'flat', 'apricot'), (-.128, -.022, .088, .046, .110, .12, 'hip', 'grey'), (-.165, -.085, .046, .042, .100, .16, 'hip', 'grey'), (-.090, -.090, .044, .042, .088, .16, 'gable', 'green')):
        z = gz(x, y) - .012; (flat(m, r, x, y, z, w, d, h, a, wk, 'tilew', .007) if k == 'flat' else hip(m, x, y, z, w, d, h, a, wk, 'tilew') if k == 'hip' else gable(m, x, y, z, w, d, h, a, wk, 'tilew')); wins(m, r, x, y, z + .012, w, d, h - .012, a, 'win', .0150)
        for i in (1, 3): m.box('stone2', x, y, z + .012 + h * i / 5, w + .004, d + .004, .003, a)
    F = fr(.010, .040, .05); n = 10                                                              # 崖壁里的旧拱龛
    for k, R, dy in (('stone2', .050, 0), ('gloom', .038, -.006)): ext(m, k, F, [(-R, .05), (R, .05)] + [(R * math.cos(PI * i / n), .215 + R * math.sin(PI * i / n)) for i in range(n + 1)], dy - .014, .05, 'v')
    for x, y, s in ((.20, -.02, .030), (.285, .06, .036), (.255, -.01, .022), (.14, -.045, .020), (-.02, -.045, .018), (-.27, .055, .026), (.325, .045, .028), (.30, .005, .018), (.05, -.05, .015), (.18, -.07, .014), (.235, -.06, .017)): rock(m, r, x, y, gz(x, y), s, r.choice(('rock2', 'rock1', 'rock3')))

# ---------- 两座剧场 ----------
def big_theatre(m, r):
    C = (.555, .035); f = rad(238); a0, a1 = rad(-37), rad(110); arc(m, 'stone2', *C, .0, .300, a0, a1, -.02, .030, 36); m.prism('plaza', poly(30, .125, 0, *C), -.02, .030); m.prism('seat', poly(30, .080, 0, *C), .02, .034); m.prism('stone2', poly(30, .058, 0, *C), .02, .035); m.prism('seat', poly(30, .054, 0, *C), .02, .036)
    n = 10; dr = .0150; r0 = .088
    for i in range(n): q = r0 + dr * i; z = .036 + .0118 * (i + 1); arc(m, 'seat2', *C, q, q + dr + .001, a0, a1, .0, z - .004, 40); arc(m, 'seat', *C, q + .0048, q + dr, a0 + .004, a1 - .004, .01, z, 40)
    for t in (-20, 12, 44, 76, 100):                                                               # 座位里的几道直台阶
        for i in range(n * 2): q = r0 + dr * i / 2; s = .0075 / q; arc(m, 'marble' if i % 2 else 'stone2', *C, q, q + dr / 2, rad(t) - s, rad(t) + s, .02, .036 + .0059 * (i + 1) + .004, 1)
    R = r0 + dr * n; zg = .036 + .0118 * n; zt = zg + .058; arc(m, 'stone', *C, R - .001, .300, a0, a1, .0, zg + .003, 44); arc(m, 'gloom', *C, .283, .286, a0, a1, zg, zt, 44); arc(m, 'stone2', *C, .286, .300, a0, a1, -.30, zt, 44)
    k = 33
    for i in range(k + 1): t = a0 + (a1 - a0) * (i + .0) / k; t = min(max(t, a0 + .02), a1 - .02); column(m, C[0] + (R + .008) * math.cos(t), C[1] + (R + .008) * math.sin(t), zg + .003, .0056, zt - zg - .003, t, 'seat')
    arc(m, 'seat', *C, R - .006, .306, a0 - .02, a1 + .01, zt, zt + .010, 48); arc(m, 'marble', *C, R - .002, .270, a0 - .02, a1 + .01, zt + .010, zt + .013, 48); arc(m, 'marble', *C, .274, .309, a0 - .02, a1 + .01, zt + .010, zt + .014, 48); arc(m, 'marble', *C, .300, .309, a0 - .02, a1 + .01, zt + .014, zt + .019, 48)
    for i in range(26):                                                                         # 外墙：扶壁，上下两层暗的拱洞
        t = a0 + (a1 - a0) * (i + .5) / 26; nx, ny = math.cos(t), math.sin(t); s = (a1 - a0) / 52; b = t - s; m.box('stone', C[0] + .303 * math.cos(b), C[1] + .303 * math.sin(b), -.20, .012, .013, zt + .20, b)
        if ny < .45:
            for z, h in ((.012, .066), (.100, .062)): F = fr(C[0] + .3008 * nx, C[1] + .3008 * ny, t + PI / 2); W = .0082; m.add('gloom', [(*F(-W, 0), z), (*F(W, 0), z), (*F(W, 0), z + h * .7), (*F(W * .6, 0), z + h * .93), (*F(0, 0), z + h), (*F(-W * .6, 0), z + h * .93), (*F(-W, 0), z + h * .7)], [tuple(range(7))])
    arc(m, 'marble', *C, .298, .305, a0, a1, .086, .092, 44)
    for t in (a0,): x, y = C[0] + .195 * math.cos(t), C[1] + .195 * math.sin(t); m.box('stone', C[0] + .285 * math.cos(t), C[1] + .285 * math.sin(t), -.2, .050, .030, zt + .228, t); m.box('marble', C[0] + .285 * math.cos(t), C[1] + .285 * math.sin(t), zt + .028, .056, .036, .006, t)
    e = (math.cos(f), math.sin(f)); P = (C[0] + e[0] * .137, C[1] + e[1] * .137); a = f + PI                      # 开口横着的长门楼：屋脊顺着门楼走，山花朝右前方
    m.box('stone3', *P, -.05, .125, .335, .075, a); temple(m, *P, .022, .092, .305, a, 5, 15, .080, .0060, .018, 3, .0065, .009, 'roofw', 'roofv', ribs=11, he=.022, eave=.010, cella=(.45, .88))
    for t, s in ((-.172, 1), (.172, 1)): F = fr(*P, a); frame(m, *F(-.030 * s, t), -.0, .036, .030, .118, a, 4, .0045, deck=(3,))
    x, y = C[0] + .268 * math.cos(rad(127)), C[1] + .268 * math.sin(rad(127)); m.box('stone2', x, y, -.05, .118, .150, .175, -.40); m.box('stone', x, y, .125, .124, .156, .006, -.40)
    for i in range(6): X, Y = fr(x, y, -.40)(-.048 + .0192 * i, -.076); m.box('stone', X, Y, .0, .008, .006, .125, -.40)
    temple(m, x, y, .128, .088, .122, -.40, 6, 7, .082, .0060, .032, 2, .007, .008, 'roofw', 'roofv', ribs=6, he=.022, eave=.009)
    V = [(.432, .335), (.470, .368), (.492, .415), (.496, .465), (.482, .515), (.452, .550)]; strip(m, 'stone', V, .034, .215, .016); strip(m, 'marble', V, .030, .231, .003)     # 弯着接到石崖的高架廊
    for s in (0, 1): Q = off(V, .034)[s]; strip(m, 'marble', Q, .005, .231, .009)
    for i in range(len(V)): m.box('stone2', *V[i], -.05, .014, .020, .265, .6)
    for i in range(len(V) - 1): x, y = seg(V[i], V[i + 1], .5); m.box('marble', x, y - .019, .190, .010, .003, .020, 0)
def small_theatre(m, r):
    """推进副本里这座剧场由 theatre.py 另外垒（真的一块块石头），这里只留旁边两根断柱：它们用城的随机数，次数不能变"""
    C = (-.722, -.065); stub(m, r, C[0] + .20, C[1] - .145, .02, .0095, .085); stub(m, r, C[0] + .225, C[1] - .175, .02, .009, .055)

# ---------- 引水桥 ----------
def aqueduct(m, r):
    p, q = (.872, .158), (1.60, .240); zt = .206; arches(m, 'stone', p, q, -.30, zt, .026, 11, .0155, .012); a = math.atan2(q[1] - p[1], q[0] - p[0]); L = math.hypot(q[0] - p[0], q[1] - p[1]); F = fr(*p, a)
    m.box('marble', *F(L / 2, 0), zt, L, .034, .006, a); m.box('stone2', *F(L / 2, 0), zt + .006, L, .012, .001, a)
    for s in (-1, 1): m.box('marble', *F(L / 2, s * .0145), zt + .006, L, .005, .007, a)
    for i in range(23): m.box('marble', *F(L * (i + .25) / 22.5, 0), zt + .006, .0125, .036, .0125, a)
    for i in range(12): m.box('stone2', *F(L * i / 11, -.0145), .02, .010, .006, .10, a)                # 桥墩朝南的一道棱
    m.box('stone', .872, .158, -.3, .046, .050, .500, a); m.box('marble', .872, .158, .200, .054, .058, .010, a); m.box('stone', .872, .158, .210, .034, .038, .022, a)
    m.box('stone', *q, -.3, .040, .044, .500, a); m.box('marble', *q, .200, .050, .054, .012, a); m.box('stone', *q, .212, .030, .034, .024, a); m.box('marble', *q, .236, .036, .040, .006, a)
    halfarch(m, .905, .112, -.02, .32, .034, -.30, 0, PI, .030, .020, (1, 1), 11); m.box('stone2', .825, .300, -.1, .06, .06, .26, .3); halfarch(m, .825, .300, .155, .215, .040, -.5, PI * .36, PI, .028, .020, (0, 1), 8)

# ---------- 外墙 ----------
def disc(m, x, y, z, s, a): m.box('stone2', x, y, z, s, s, .006, a); cyl(m, 'stone', x, y, z + .006, s * .46, .009, 14); cyl(m, 'stone2', x, y, z + .015, s * .30, .001, 12)
def pier(m, x, y, h, s, a, top=True):
    m.box('stone2', x, y, -.02, s * 1.10, s * 1.10, .034, a); m.box('stone', x, y, -.02, s, s, h + .02, a); m.box('stone2', x, y, h * .62, s * 1.03, s * 1.03, .005, a); m.box('stone', x, y, h, s * 1.10, s * 1.10, .008, a)
    if top: disc(m, x, y, h + .008, s * .86, a)
def curtain(m, r, p, q, h, t, k='marble', face=True, z=-.02):
    """一段墙：石块墙面、扶壁、出挑的墙头石板"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); strip(m, 'stone3', [seg(p, q, i / max(1, round(L / .052))) for i in range(max(1, round(L / .052)) + 1)], t, z, h - z)
    for x, y, _, n, w in along(p, q, .052): m.box(k if r.random() < .30 else 'stone' if r.random() < .78 else 'stone2', x, y, h, w - .0015, t + .007, .0075 + r.uniform(-.001, .001), a)
    if not face: return
    for s in (-1, 1):
        nx, ny = math.sin(a) * s, -math.cos(a) * s
        if ny > .15: continue
        rows = 3; H = (h - .008 - z) / rows
        for j in range(rows):
            for x, y, _, n, w in along(p, q, .034 + .008 * ((j + 1) % 2)):
                e = r.choice((0, .0012, .0026)); m.box(r.choice(('stone2', 'stone2', 'stone3', 'stone3', 'rock0')), x + nx * (t / 2 + e - .003), y + ny * (t / 2 + e - .003), z + j * H, w - .0022, .008, H - .0020, a)
        for x, y, _, n, w in along(p, q, .115, .02): m.box('stone2', x + nx * (t / 2 + .003), y + ny * (t / 2 + .003), z, .013, .012, h * .86 - z, a)
def post(m, x, y, h, R=.0135, z=-.14): cyl(m, 'stone2', x, y, z, R * 1.25, .05, 9); cyl(m, 'stone', x, y, z, R, h - z, 9, .92); m.box('stone', x, y, h - .004, R * 2.5, R * 2.5, .007, .2); cyl(m, 'marble', x, y, h + .003, R * 1.2, .008, 12)
def cross(m, r, p, q, h, t=.034, d=.25, z=-.13):
    """横穿墙身的丁字短墙，里头那端顶着圆盘，外头那端立在一个方墩上"""
    curtain(m, r, p, q, h, t, 'marble', True, -.02); a = math.atan2(q[1] - p[1], q[0] - p[0]); disc(m, *seg(p, q, d), h + .007, t * 1.45, a); e = seg(p, q, .97); m.box('stone3', *e, z, t * 1.05, t * 1.05, h - z - .02, a); m.box('stone', *e, h * .4, t * 1.16, t * 1.16, .006, a)
def slot(m, p, q, w, h=.012): m.box('gloom', *seg(p, q, .5), 0, math.hypot(q[0] - p[0], q[1] - p[1]), w, h, math.atan2(q[1] - p[1], q[0] - p[0]))
def walls(m, r):
    """照 i01_城墙放大 一段一段摆：长的直墙，有的两道平行夹一条暗沟，隔一段一道横穿的丁字短墙，墩子和墙外的矮柱顶着圆盘"""
    for p, q, h, t in (
        ((-.985, -.462), (-.985, -.625), .094, .036), ((-.985, -.625), (-.800, -.742), .102, .036), ((-.812, -.776), (-.505, -.912), .092, .042), ((-.785, -.722), (-.430, -.876), .112, .025), ((-.478, -.900), (-.245, -.772), .108, .036), ((-.350, -.872), (-.190, -.790), .074, .030), ((-.212, -.746), (-.012, -.640), .100, .034),            # 左瓣南面
        ((.020, -.652), (.252, -.768), .096, .034), ((.262, -.775), (.312, -.838), .086, .034), ((.298, -.838), (.478, -.908), .108, .038), ((.295, -.782), (.500, -.868), .092, .024), ((.478, -.908), (.622, -.838), .104, .036), ((.602, -.858), (.768, -.765), .092, .042), ((.560, -.808), (.755, -.708), .112, .024), ((.755, -.742), (.930, -.640), .118, .052),       # 右瓣南面
        ((.930, -.648), (.962, -.548), .118, .050), ((.962, -.556), (.930, -.424), .126, .054), ((.930, -.436), (.985, -.350), .100, .034), ((.985, -.358), (.968, -.112), .098, .036), ((.945, -.330), (.938, -.150), .112, .022), ((.968, -.120), (.915, -.030), .092, .034), ((.915, -.036), (.872, .040), .100, .034),                          # 东面
        ((-.985, -.468), (-.944, -.425), .088, .034), ((-.944, -.430), (-.942, -.205), .100, .032), ((-.942, -.212), (-.992, -.155), .088, .034), ((-.992, -.162), (-.985, -.030), .104, .036), ((-.990, -.036), (-.895, .026), .092, .032), ((-.905, .012), (-.770, .118), .104, .034), ((-.785, .118), (-.605, .212), .090, .032), ((-.620, .196), (-.520, .272), .106, .034), ((-.522, .266), (-.492, .322), .100, .034),       # 西面
        ((-.492, .32), (-.458, .46), .10, .03), ((-.458, .46), (-.49, .62), .10, .03), ((-.49, .62), (-.465, .79), .10, .03), ((-.465, .79), (-.19, .93), .10, .03), ((-.19, .93), (.0, 1.0), .10, .03), ((.0, 1.0), (.17, .945), .10, .03), ((.17, .945), (.34, .87), .10, .03), ((.34, .87), (.47, .785), .10, .03), ((.47, .785), (.495, .62), .10, .03), ((.495, .62), (.482, .53), .10, .03)): curtain(m, r, p, q, h * .88, t * .80)
    for p, q, w in (((-.770, -.752), (-.500, -.878), .020), ((.330, -.822), (.480, -.884), .018), ((.600, -.828), (.750, -.748), .016), ((.968, -.330), (.958, -.150), .012)): slot(m, p, q, w)
    for p, q, h in (((-.768, -.650), (-.838, -.812), .118), ((-.462, -.822), (-.486, -.982), .120), ((-.252, -.690), (-.176, -.834), .112), ((.362, -.780), (.412, -.950), .116), ((.584, -.752), (.660, -.900), .112), ((.905, -.300), (1.030, -.292), .110), ((-.905, -.300), (-.985, -.312), .106)): cross(m, r, p, q, h * .88, .028)
    for x, y, h, s, a, d in ((-.985, -.628, .122, .064, .1, 1), (-.655, -.846, .110, .058, -.42, 1), (-.012, -.638, .122, .054, .48, 1), (.255, -.770, .118, .056, -.46, 1), (.478, -.908, .134, .062, .05, 1), (.760, -.752, .138, .060, .55, 1), (.934, -.642, .140, .064, .3, 1), (.932, -.430, .142, .060, .1, 0), (.985, -.352, .118, .052, .1, 1), (.968, -.114, .120, .054, .2, 1),
                          (-.944, -.426, .112, .048, .1, 0), (-.985, -.030, .124, .056, .4, 1), (-.775, .118, .120, .050, .6, 1), (-.520, .272, .126, .052, .4, 1)): pier(m, x, y, h * .90, s * .86, a, bool(d))
    m.box('gloom', -.592, -.874, .082, .046, .014, .0085, -.42)                                     # 官方图墙头上那个黑方洞
    for x, y, h in ((-.905, -.782, .050), (-.735, -.868, .040), (-.590, -.936, .055), (-.305, -.886, .035), (-.095, -.752, .050), (.135, -.782, .040), (.335, -.915, .045), (.555, -.935, .035), (.725, -.842, .050), (.870, -.742, .040), (1.005, -.640, .050), (1.040, -.200, .045), (-1.040, -.540, .045), (-1.052, -.090, .040)): post(m, x, y, h)
    for s in (-.024, .024): strip(m, 'stone', [(.930 + s, -.648), (.962 + s, -.552), (.930 + s, -.432)], .006, .130, .010)          # 东南角墙头能走人：两边有矮栏
    frame(m, .905, -.505, .0, .058, .058, .235, .05, 6, .0052, deck=(3, 6)); m.box('stone', .905, -.505, .239, .040, .040, .010, .05); frame(m, .842, -.668, -.02, .042, .042, .165, .5, 4, .0050, deck=(2, 4))
def gatepier(m, x, y, z, h, w, d, a):
    """孤零零的拱门墩：底下一个拱洞，上面一大块石头"""
    F = fr(x, y, a); R = w * .27; zs = z + h * .46; n = 10; m.box('stone2', *F(-w * .40, 0), z - .03, w * .34, d * 1.16, .044, a); m.box('stone2', *F(w * .40, 0), z - .03, w * .34, d * 1.16, .044, a)
    ext(m, 'stone', F, [(-w / 2, z), (-R, z), (-R, zs)] + [(-R * math.cos(PI * i / n), zs + R * math.sin(PI * i / n)) for i in range(1, n)] + [(R, zs), (R, z), (w / 2, z), (w / 2, z + h), (-w / 2, z + h)], -d / 2, d / 2, 'v')
    for s in (-1, 1): m.box('marble', *F(s * w * .385, 0), zs - .008, w * .27, d * 1.10, .008, a); m.box('stone2', *F(s * w * .44, -d / 2), z, w * .08, .008, h * .74, a)
    ext(m, 'marble', F, [((R + .000) * -math.cos(PI * i / n), zs + (R + .0) * math.sin(PI * i / n)) for i in range(n + 1)] + [((R + .008) * math.cos(PI * i / n), zs + (R + .008) * math.sin(PI * i / n)) for i in range(n + 1)], -d / 2 - .003, -d / 2 + .002, 'v')
    m.box('marble', x, y, z + h * .74, w * 1.12, d * 1.14, .010, a); m.box('stone', x, y, z + h * .74 + .010, w * 1.03, d * 1.04, h * .26, a); [m.box('stone2', *F(w * u, 0), z + h * .74 + .010, w * .07, d * 1.08, h * .26, a) for u in (-.46, -.16, .16, .46)]; m.box('marble', x, y, z + h + .009, w * 1.14, d * 1.16, .010, a)
def hull(m, r):
    """底盘：官方全景没画，做得克制：暗蓝灰的直边裙板、竖板缝、几组履带"""
    m.prism('hull2', CONT, -.30, -.012); O = off(CONT, .012, True); O = O[0] if inside(CONT[0], O[0]) else O[1]; strip(m, 'hull0', CONT, .030, -.020, .014, True); n = len(CONT)
    for i in range(n):
        p, q = CONT[i], CONT[(i + 1) % n]; a = math.atan2(q[1] - p[1], q[0] - p[0]); ny = -math.cos(a)
        if ny > .5: continue
        for x, y, _, N, w in along(p, q, .060): e = r.choice((.004, .007)); m.box('hull' if r.random() < .75 else 'hull0', x + N[0] * (e - .004), y + N[1] * (e - .004), -.108, w - .0065, .016, .084, a); r.random() < .35 and m.box('hull2', x + N[0] * (e + .004), y + N[1] * (e + .004), -.080, w * .5, .004, .020, a)
        m.beam('hull0', (*p, -.118), (*q, -.118), .030, .007)
    for i, t in ((0, .5), (1, .5), (3, .55), (5, .5), (7, .5), (9, .5), (12, .30), (12, .78), (38, .5), (40, .5), (42, .4), (44, .5), (46, .5), (48, .55), (35, .5)):
        p, q = CONT[i], CONT[(i + 1) % n]; a = math.atan2(q[1] - p[1], q[0] - p[0]); N = (math.sin(a), -math.cos(a)); c = seg(p, q, t); x, y = c[0] + N[0] * .016, c[1] + N[1] * .016; F = fr(x, y, a); w = .118
        m.box('track', x, y, -.30, w, .058, .172, a); m.box('track2', x, y, -.128, w * .9, .050, .008, a)
        for j in range(7): u = -w / 2 + w * (j + .5) / 7; m.box('track2', *F(u, -.030), -.30, w / 7 - .005, .008, .164, a); m.box('track2', *F(u, -.004), -.121, w / 7 - .006, .052, .004, a)

# ---------- 老城和新城之间 ----------
def corridor(m, r):
    """长廊梯：深色瓦顶的长廊，一节一节往下退，从崖脚通到拱门墩"""
    p, q = (-.078, -.118), (.066, -.575); n = 24; a = math.atan2(q[1] - p[1], q[0] - p[0]); L = math.hypot(q[0] - p[0], q[1] - p[1]) / n; z0 = [max(gz(*seg(p, q, i / n)), 0) for i in range(n + 1)]
    for i in range(n):
        x, y = seg(p, q, (i + .5) / n); z = z0[i]; F = fr(x, y, a); m.box('stone2', x, y, z - .03, L, .042, .034, a)
        for s in (-1, 1): m.box('wood' if i % 2 else 'stone', *F(0, s * .017), z, .0055, .0055, .036, a)
        m.box('gloom', x, y, z, L, .020, .034, a); ext(m, 'tiled' if i % 2 else 'tile3', F, [(-.027, z + .034), (.027, z + .034), (.027, z + .038), (0, z + .052), (-.027, z + .038)], -L / 2 - .001, L / 2 - .0035, 'u'); m.box('tile2', x, y, z + .050, L * .7, .005, .004, a)
    m.box('stone', *q, 0, .06, .052, .012, a)
def middle(m, r):
    """正中偏右：几乎没房子的暗草坡，散着断柱和碎石"""
    for x, y, h, R in ((.132, -.225, .090, .015), (.160, -.262, .040, .015), (.108, -.385, .075, .014), (.205, -.420, .050, .012), (.245, -.250, .060, .012), (.128, -.460, .030, .014)): stub(m, r, x, y, gz(x, y) - .005, R, h, 'stone', 9)
    for x, y, a in ((.175, -.330, .4), (.225, -.345, -.5), (.150, -.515, .9), (.095, -.300, 1.3)):                            # 倒在草里的柱身
        z = gz(x, y) + .006; F = fr(x, y, a); m.prism('stone2', [F(-.024, -.007), F(.024, -.006), F(.024, .006), F(-.024, .007)], z - .012, z + .008, .8)
    for _ in range(26): x, y = r.uniform(.03, .30), r.uniform(-.60, -.08); inside((x, y), MID) and rock(m, r, x, y, gz(x, y), r.uniform(.006, .013), r.choice(('rock2', 'rock3', 'stone3')))
    for _ in range(46): x, y = r.uniform(-.02, .31), r.uniform(-.64, -.06); inside((x, y), MID) and dseg((x, y), (-.078, -.118), (.066, -.575)) > .035 and blob(m, r, x, y, gz(x, y) - .005, r.uniform(.009, .017), r.uniform(.014, .028), ('dark2', 'dark0'))
    tufts(m, r, 1500, (-.10, .34, -.66, .02), lambda x, y: inside((x, y), MID) and not inside((x, y), CLIFF) and dseg((x, y), (-.078, -.118), (.066, -.575)) > .03, ('dark2', 'dark1', 'dark0', 'grass3'), -.9)
    tufts(m, r, 900, (.20, .50, -.36, .04), lambda x, y: not inside((x, y), MID) and not inside((x, y), NEW) and not inside((x, y), CLIFF) and dseg((x, y), (.355, .0), (.612, -.16)) > .075, ('dark1', 'dark0', 'grass3', 'grass2'), -.6)
    for x, y, h in ((.285, -.20, .075), (.300, -.235, .060), (.045, -.145, .065), (.285, -.46, .070)): cypress(m, r, x, y, gz(x, y) - .005, h)
    strip(m, 'earth1', [(.115, -.640), (.135, -.560), (.190, -.480), (.200, -.380), (.255, -.300), (.330, -.255)], .018, [.004, .004, .004, .006, .006, .004], .006)
    strip(m, 'stone2', [(.070, -.190), (.115, -.172), (.128, -.140)], .008, .02, .022); strip(m, 'stone2', [(.215, -.180), (.262, -.150)], .008, .015, .020)
def oldtown(m, r):
    a0 = .16; bend = lambda u: .020 * math.sin(u * 9 + 1.2) - .10 * (u + .28) ** 2
    lane = [[(-.50, -.80), (-.40, -.66), (-.36, -.50), (-.28, -.36), (-.26, -.18)], [(-.14, -.69), (-.17, -.55), (-.13, -.42), (-.17, -.28), (-.20, -.14)], [(-.55, -.56), (-.45, -.53), (-.36, -.50)]]; near = lambda x, y: min(dseg((x, y), L[i], L[i + 1]) for L in lane for i in range(len(L) - 1))
    BIG = [(-.225, -.415, .092, .056, .098, 'green', 'red', 'gable'), (-.375, -.735, .084, .052, .072, 'ochre', 'tile0', 'cross'), (-.075, -.330, .058, .048, .100, 'green', 'red', 'hip'), (-.420, -.560, .080, .054, .078, 'apricot', 'tile1', 'cross'), (-.115, -.585, .082, .050, .076, 'ochre', 'tilew', 'gable'), (-.285, -.625, .078, .056, .088, 'apricot', 'tile0', 'gable'), (-.300, -.265, .066, .050, .082, 'grey', 'tilew', 'gable')]
    for x, y, w, d, h, wk, rk, kd in BIG: home(m, r, x, y, w, d, h, a0, False, wk, rk, kd); wins(m, r, x, y, gz(x, y) + .004, w + .001, d + .001, h - .012, a0, 'shut' if wk == 'green' else 'win')
    B = [(x, y, (w + d) * .27) for x, y, w, d, *_ in BIG] + [(-.165, -.15, .055), (-.10, -.06, .05), (-.215, -.02, .05), (-.335, -.415, .026), (-.555, -.31, .045), (-.128, -.232, .030)]
    keep = lambda x, y: 0 if near(x, y) < .017 or dseg((x, y), (-.078, -.118), (.066, -.575)) < .046 or math.hypot(x + .165, y + .09) < .075 else (.80 + .20 * sm(-.12, -.34, y))
    n, T = town(m, r, OLD, a0, .0365, keep, bend, False, B, lane=.009, hs=(.028, .042, .066)); print('老城', n, '栋') if __name__ == '__main__' else None
    x, y = -.128, -.232; F = fr(x, y, a0); z = gz(x, y) + .040; m.add('red', [(*F(-.036, -.018), z), (*F(.036, -.022), z - .006), (*F(.034, .018), z + .004), (*F(-.034, .020), z + .008), (*F(0, 0), z - .006)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]); [m.box('wood', *F(u, v), z - .045, .0045, .0045, .045) for u in (-.032, .032) for v in (-.016, .016)]        # 红篷布
    for x, y in [(-.335, -.415), (-.52, -.66), (-.44, -.42), (-.19, -.52), (-.05, -.52), (-.37, -.31), (-.46, -.74), (-.24, -.70)]: cypress(m, r, x, y, gz(x, y) - .004, r.uniform(.07, .10))
    for L in lane:                                                                              # 巷子里的石板、墙头的橙花、小树
        for i in range(len(L) - 1):
            for x, y, a, N, w in along(L[i], L[i + 1], .022):
                m.box('plaza' if r.random() < .6 else 'earth0', x, y, gz(x, y) - .004, w * .92, .022, .010, a); q = r.random(); u = r.choice((-1, 1)) * .014; X, Y = x + N[0] * u, y + N[1] * u
                if q < .20: blob(m, r, X, Y, gz(X, Y), .007, .016)
                elif q < .42: m.box('orange', X, Y, gz(X, Y) + .012, .0075, .0065, .0055, a); m.box('bush', X, Y, gz(X, Y) + .002, .0085, .0075, .010, a)
                elif q < .50: m.box('shutb' if r.random() < .5 else 'red', X, Y, gz(X, Y) + .018, .016, .010, .0025, a)
    for x, y, h in ((-.50, -.115, .032), (-.475, -.075, .03), (-.52, -.09, .026), (-.485, -.155, .034), (-.445, -.095, .03), (-.53, -.14, .028), (-.455, -.13, .03)): home(m, r, x, y, r.uniform(.034, .044), .032, h, .5, False, None, 'tile2' if h > .03 else 'tile1', 'gable')      # 顺着草坡爬上去的几间
def newtown(m, r):
    a0 = -.24; bend = lambda u: -.05 * (u - .6) ** 2; T = [(.778, -.335, .039, .44), (.880, -.405, .036, .36), (.700, -.455, .036, .28)]
    BIG = [(.400, -.430, .110, .064, .056, 'grey', 'tilew', 'flat'), (.560, -.600, .100, .066, .070, 'ochre', 'tilew', 'flat'), (.480, -.760, .096, .058, .060, 'grey', 'tile2', 'hip'), (.690, -.680, .092, .060, .052, 'ochre2', 'tile1', 'hip'), (.590, -.350, .090, .054, .058, 'ochre2', 'tile3', 'flat'), (.840, -.240, .080, .060, .060, 'ochre', 'stone3', 'flat'), (.800, -.570, .084, .054, .050, 'grey', 'tilew', 'gable')]
    for x, y, w, d, h, wk, rk, kd in BIG: home(m, r, x, y, w, d, h, a0, True, wk, rk, kd)
    B = [(x, y, (w + d) * .29) for x, y, w, d, *_ in BIG] + [(x, y, R + .022) for x, y, R, _ in T] + [(.33, -.40, .040), (.885, -.55, .075), (.88, -.485, .045), (.835, -.69, .035)]
    lanes = [[(.30, -.52), (.50, -.50), (.70, -.56), (.86, -.60)], [(.62, -.27), (.64, -.48), (.60, -.82)]]; near = lambda x, y: min(dseg((x, y), L[i], L[i + 1]) for L in lanes for i in range(len(L) - 1)); stage = ((.33, .0), (.63, -.19)); keep = lambda x, y: 0 if near(x, y) < .022 or dseg((x, y), *stage) < .085 else .93
    n, _ = town(m, r, NEW, a0, .0425, keep, bend, True, B, (.032, .048, .070), .010, (.14, .24)); print('新城', n, '栋') if __name__ == '__main__' else None
    for L in lanes:
        for i in range(len(L) - 1):
            for x, y, a, N, w in along(L[i], L[i + 1], .030):
                m.box('plaza', x, y, -.003, w * .97, .026, .010, a)
                if r.random() < .34: u = r.choice((-1, 1)) * .017; (cypress if r.random() < .5 else lambda M_, r_, X, Y, Z, H: blob(M_, r_, X, Y, Z, .010, .022))(m, r, x + N[0] * u, y + N[1] * u, .0, .055)
    for x, y, R, h in T:                                                                        # 三栋银色圆柱高楼：竖着的细棱、几道环、收进去的顶
        m.prism('plaza', poly(16, R * 1.5, 0, x, y), -.02, .010); m.box('stone', x, y, .0, R * 2.5, R * 2.5, .016, -.24); cyl(m, 'glass', x, y, 0, R * .90, h - .006, 28); n = 15
        for i in range(n): t = i * 2 * PI / n; H = h - (.0, .010, .0, .018)[i % 4]; m.box('silver', x + R * .92 * math.cos(t), y + R * .92 * math.sin(t), .016, R * .18, R * .24, H - .016, t)
        for q in (h * .5,): cyl(m, 'silver', x, y, q, R * 1.01, .004, 28)
        arc(m, 'silver', x, y, R * .84, R * 1.02, 0, 2 * PI, h - .005, h + .004, 28); cyl(m, 'steel2', x, y, h - .004, R * .82, .004, 24); cyl(m, 'silver', x, y, h, R * .44, .014, 14); m.box('stone3', x + R * .42, y - R * .36, h, R * .4, R * .3, .008, .4)
    for x, y, k in ((.455, -.495, 'red'), (.545, -.512, 'shutb'), (.665, -.560, 'ochre'), (.735, -.572, 'red'), (.628, -.400, 'shutb'), (.622, -.620, 'orange')): F = fr(x, y, a0); m.box('wood', *F(-.014, 0), 0, .004, .004, .024, a0); m.box('wood', *F(.014, 0), 0, .004, .004, .024, a0); m.beam(k, (*F(0, -.011), .020), (*F(0, .011), .027), .036, .003)
    gatepier(m, .330, -.400, 0, .165, .062, .046, -.3)
def west(m, r):
    """左边那一瓣的西半：晒亮的草坡、断柱、脚手架包着的白塔、公共花园；小剧场旁边一片民居"""
    for x, y, h in ((-.700, -.700, .110), (-.665, -.735, .060), (-.640, -.690, .125), (-.880, -.655, .070), (-.905, -.280, .095)): stub(m, r, x, y, gz(x, y) - .005, .0125, h, 'stone', 9)
    x, y = -.552, -.305; z = gz(x, y) - .01; m.box('stone', x, y, z, .046, .046, .205, .15); m.box('stone2', x, y, z + .10, .049, .049, .006, .15); m.box('marble', x, y, z + .205, .056, .056, .008, .15); hip(m, x, y, z + .213, .046, .046, .004, .15, 'stone', 'roofw', .014); frame(m, x - .002, y - .002, z, .066, .064, .180, .15, 5, .0048, deck=(2, 4)); frame(m, x + .052, y + .044, z, .040, .040, .150, .15, 4, .0046, deck=(4,)); wins(m, r, x, y, z + .11, .046, .046, .07, .15)
    garden(m, r, -.800, -.452, .240, .10); I = [q for q in (off(CONT, .10, True)) if inside(q[0], CONT) or inside(q[3], CONT)][0]
    free = lambda x, y: inside((x, y), I) and not inside((x, y), OLD) and max(abs(x + .80), abs(y + .452)) > .136 and math.hypot(x + .722, y + .065) > .20 and not (x > -.42 and y > .02)
    tufts(m, r, 2600, (-1.0, -.42, -.86, .10), free, ('grass3', 'grass2', 'grass1', 'grass0', 'grass0'), .5); tufts(m, r, 700, (-.62, -.36, -.22, .14), lambda x, y: gz(x, y) > .05 and not inside((x, y), CLIFF), ('dark0', 'grass3', 'grass2', 'grass1'), 1.15, (.012, .028))
    for _ in range(60):
        x, y = r.uniform(-.98, -.56), r.uniform(-.80, -.20)
        if not inside((x, y), CONT) or dpoly((x, y), CONT) < .075 or inside((x, y), OLD) or max(abs(x + .80), abs(y + .452)) < .150 or math.hypot(x + .722, y + .065) < .23 or math.hypot(x + .555, y + .30) < .07: continue
        q = r.random(); blob(m, r, x, y, gz(x, y) - .005, r.uniform(.008, .016), r.uniform(.012, .024), ('grass3', 'hedge')) if q < .55 else rock(m, r, x, y, gz(x, y), r.uniform(.006, .012), r.choice(('stone2', 'stone3', 'rock0')))
    strip(m, 'plaza', [(-.700, -.560), (-.640, -.560), (-.600, -.500), (-.590, -.400), (-.545, -.375)], .020, [gz(-.70, -.56), .006, .006, .006, .006], .006); strip(m, 'plaza', [(-.800, -.330), (-.790, -.280), (-.740, -.245)], .020, [gz(-.8, -.33) + .002, gz(-.79, -.28) + .002, gz(-.74, -.245) + .002], .006)
    H = [(-.958, -.070), (-.955, -.130), (-.945, -.012), (-.905, .010), (-.910, -.178), (-.862, .034), (-.870, .078), (-.818, .062), (-.815, .108), (-.768, .088), (-.755, .136), (-.712, .118), (-.700, .160), (-.655, .140), (-.650, .188), (-.600, .160), (-.590, .205), (-.560, .130), (-.548, .180), (-.960, -.200)]
    for i, (x, y) in enumerate(H): w = r.uniform(.042, .054); home(m, r, x, y, w, r.uniform(.034, .040), r.choice((.030, .040, .052)), .52 if x > -.92 else 1.2, False, None, None)
    for x, y, h in ((-.930, -.215, .11), (-.900, -.225, .08), (-.505, .115, .09), (-.625, .205, .08), (-.955, -.560, .12), (-.935, -.590, .09)): cypress(m, r, x, y, gz(x, y) - .005, h)
def garden(m, r, x, y, s, a):
    """公共花园：白石路划开几块蓝紫花圃，正中一座喷泉"""
    F = fr(x, y, a); z = sum(gz(*F(i * s * .4, j * s * .4)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9 + .012; e = s * .5; k = e * .74; O = [F(u, v) for u, v in ((-e, -k), (-k, -e), (k, -e), (e, -k), (e, k), (k, e), (-k, e), (-e, k))]
    m.prism('stone3', O, -.05, z - .001); m.prism('plaza', O, z - .002, z); strip(m, 'hedge', O, .010, z - .012, .021, True); p, c, e = s * .058, s * .185, s * .455; h = math.asin(p / c); arcp = [(c * math.cos(PI / 2 - h - (PI / 2 - 2 * h) * t / 6), c * math.sin(PI / 2 - h - (PI / 2 - 2 * h) * t / 6)) for t in range(7)]
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                                           # 四块花圃，靠喷泉的一角挖成圆弧
        P = [(e, p), (e, e * .74), (e * .74, e), (p, e)] + arcp; P = [(u * i, v * j) for u, v in P]; P = P if i * j > 0 else P[::-1]; Q = [F(u, v) for u, v in P]; m.prism('hedge', Q, z, z + .009); m.prism('fl0', Q, z + .008, z + .011, .93); n = 13
        for u in range(n):
            for v in range(n):
                U, V = i * (p + (e - p) * (u + r.uniform(.2, .8)) / n), j * (p + (e - p) * (v + r.uniform(.2, .8)) / n)
                if r.random() < .16 or not inside((U * 1.05 - i * .003, V * 1.05 - j * .003), P) or math.hypot(U, V) < c + .006: continue
                q = noise(U * 60 + 7, V * 60, 6); k = 'fl2' if q > .74 else 'fl1' if r.random() < .52 else 'fl0' if r.random() < .84 else 'marble'; X, Y = F(U, V); bloom(m, k, X, Y, z + .010, .0062, r.uniform(.003, .008))
    for _ in range(420):                                                                        # 花从园子里漫到坡上
        t, q = r.uniform(0, 2 * PI), s * r.uniform(.54, .86); X, Y = x + q * math.cos(t), y + q * math.sin(t)
        if noise(X * 14, Y * 14, 21) > .56 and dpoly((X, Y), CONT) > .07 and X < -.60: bloom(m, 'fl1' if r.random() < .5 else 'fl0' if r.random() < .8 else 'fl2', X, Y, gz(X, Y) + .001, .0066, r.uniform(.003, .0055))
    cyl(m, 'stone', x, y, z, s * .125, .010, 20); cyl(m, 'water', x, y, z + .010, s * .105, .0012, 20); arc(m, 'marble', x, y, s * .108, s * .128, 0, 2 * PI, z + .008, z + .015, 20); cyl(m, 'stone', x, y, z + .008, .008, .022, 8, .7); cyl(m, 'marble', x, y, z + .028, .017, .005, 12, 1.15); cyl(m, 'marble', x, y, z + .033, .0062, .024, 7, .6)
    for u, v, h in ((-.44, .42, .10), (-.30, .46, .085), (.46, .36, .11), (.45, .18, .085), (-.46, -.20, .09)): cypress(m, r, *F(u * s, v * s), z - .002, h)
    for u, v, h in ((.42, -.43, .095), (-.44, -.44, .085), (.12, .46, .100)): palm(m, r, *F(u * s, v * s), z - .002, h)
    p = [F(u * s, .40 * s) for u in (-.14, -.02, .10, .22)]                                      # 花架
    for q in p: m.box('marble', *q, z, .006, .006, .036, a)
    strip(m, 'marble', [p[0], p[-1]], .012, z + .036, .005)

# ---------- 总装 ----------
SWL = lambda x, y: .052 * math.exp(-((x + .58) / .15) ** 2 - ((y + .89) / .12) ** 2) if y < -.55 and x < -.2 else 0.
def build(m):
    r = random.Random(178); hull(m, r); ground(m, r); acropolis(m, r); spurs(m, r); cliff_foot(m, r); big_theatre(m, r); small_theatre(m, r); aqueduct(m, r); walls(m, r); corridor(m, r); middle(m, r); oldtown(m, r); newtown(m, r); west(m, r); gatepier(m, .078, -.622, -.01, .210, .090, .052, .20)
    for k, (v, f) in m.d.items(): v[:] = [(x, y, z + .045 + SWL(x, y) if z > -.29 else z - .10) for x, y, z in v]      # 整体抬一点：地砖有起伏，不抬的话山地会从城里拱出来；西南角压着一个小丘，再抬一点
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没列的', set(m.d) - set(MAT), '没用的', set(MAT) - set(m.d))

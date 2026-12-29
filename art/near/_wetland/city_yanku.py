"""冬牙群山的岩窟：雪山半腰一面黑色六棱石柱崖，正中一道从顶裂到底、正对太阳的豁口。照 Avg_bg_40_g6_mountaincave.png（图是从洞里往外看，这里从外面看）。
做法：先撒点、分格（每格就是一根石柱的断面，紧挨着，五到七条边，和真的玄武岩一样），再按“片”定高低：一片里几乎一样高，片和片错开成大台阶。"""
from citykit import *
MAT = {'a': ('#2c343d', .82, 0), 'b': ('#434a55', .8, 0), 'c': ('#1d232b', .85, 0), 'd': ('#13161d', .95, 0), 'e': ('#646d7a', .78, 0), 'w': ('#665d58', .8, 0),
       'rose0': ('#5f5753', .85, .03), 'topa': ('#343a43', .9, 0), 'topb': ('#474d57', .85, 0), 'rose': ('#92837d', .8, .16), 'rose2': ('#b89d89', .75, .26), 'snow': ('#c9d0dc', .9, 0)}
AZ = math.radians(20); SX, SY = math.sin(AZ), math.cos(AZ)                      # 豁口的走向 = 太阳的方位
X0, Y0 = .02, .05                                                              # 豁口中线经过的一点
along = lambda x, y: (x - X0) * SX + (y - Y0) * SY                              # 沿豁口往北多远
across = lambda x, y: (x - X0) * SY - (y - Y0) * SX                             # 离中线多远，东为正
smooth = lambda t: (lambda u: u * u * (3 - 2 * u))(max(0, min(1, t)))

class Noise:
    """几层正弦叠的平缓起伏，大约 -1～1"""
    def __init__(s, seed, f): r = random.Random(seed); s.w = [(f * k * math.cos(t), f * k * math.sin(t), r.uniform(0, 6.28), 1 / k) for k in (.7, 1, 1.45, 2.1) for t in (r.uniform(0, 6.28), r.uniform(0, 6.28))]
    def __call__(s, x, y): return sum(c * math.sin(a * x + b * y + p) for a, b, p, c in s.w) / 2.4
N1, N2, N3 = Noise(3, 7), Noise(11, 13), Noise(29, 5)

# 大台阶：中心 x y，半径 x y，顶高。西高东低，中间高两头矮，两头略往南弯；前沿几块矮的是崖前的台阶，后面几块一级级往北降
MESA = [(-.17, .16, .16, .17, .64), (-.40, .12, .16, .17, .54), (-.60, .04, .14, .17, .40), (-.78, -.05, .12, .15, .26), (-.93, -.14, .10, .12, .13), (-.35, -.08, .12, .08, .36), (-.57, -.15, .12, .08, .22), (-.75, -.23, .10, .07, .11),
        (-.10, .40, .19, .11, .46), (-.42, .36, .15, .12, .36), (-.66, .28, .14, .11, .24), (-.18, .58, .17, .09, .26), (-.48, .54, .14, .09, .17), (-.86, .16, .10, .10, .12),
        (.27, .18, .13, .17, .50), (.46, .13, .12, .16, .40), (.64, .06, .12, .15, .28), (.81, -.02, .10, .12, .16), (.95, -.10, .08, .09, .08), (.38, -.06, .11, .08, .27), (.58, -.13, .11, .07, .15), (.36, .40, .13, .11, .34), (.56, .34, .13, .11, .22), (.44, .56, .13, .08, .17), (.76, .22, .10, .10, .12)]
half = lambda s: .072 + .020 * smooth(-(s + .02) / .14) + .008 * math.sin(s * 17)                                      # 豁口半宽：南口略敞
def mesa(x, y):
    """落在哪一级台阶上：返回 (离得多近，1 以内算在里面；顶高；离台阶边多远)"""
    x += .035 * N2(x, y); y += .035 * N1(y, x); b = min(MESA, key=lambda q: ((x - q[0]) / q[2]) ** 2 + ((y - q[1]) / q[3]) ** 2); n = math.hypot((x - b[0]) / b[2], (y - b[1]) / b[3]); return n, b[4], math.hypot(x - b[0], y - b[1]) * (1 - 1.08 / max(n, 1.08))

# ---------- 分格 ----------
def scatter(r, box, size):
    G = {}; P = []; x0, y0, x1, y1 = box; c = .07
    for _ in range(26000):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1); d = size(x, y)
        if d <= 0: continue
        i, j = int(x // c), int(y // c)
        if all((x - a) ** 2 + (y - b) ** 2 > (.42 * (d + e)) ** 2 for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b, e in G.get((i + u, j + v), ())): G.setdefault((i, j), []).append((x, y, d)); P.append((x, y, d))
    return P
def cells(P):
    c = .08; G = {}; O = []
    for x, y, d in P: G.setdefault((int(x // c), int(y // c)), []).append((x, y))
    for x, y, d in P:
        R = d * .80; Q = [(x + R * math.cos(t * math.pi / 4), y + R * math.sin(t * math.pi / 4)) for t in range(8)]; i, j = int(x // c), int(y // c)
        for a, b in sorted(((a, b) for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in G.get((i + u, j + v), ()) if (a, b) != (x, y)), key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)[:14]:
            nx, ny = a - x, b - y; k = (a * a + b * b - x * x - y * y) / 2; S = [p[0] * nx + p[1] * ny - k for p in Q]
            if max(S) <= 0: continue
            T = []
            for p, q, s, t in zip(Q, Q[1:] + Q[:1], S, S[1:] + S[:1]):
                if s <= 0: T.append(p)
                if (s < 0) != (t < 0) and s != t: w = s / (s - t); T.append((p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w))
            Q = T
        O.append(Q)
    return O
def tidy(Q, gap):
    """去掉太短的边，再往里收一点，留出柱子之间的黑缝"""
    T = [p for p, q in zip(Q, Q[1:] + Q[:1]) if math.hypot(p[0] - q[0], p[1] - q[1]) > .007]; Q = T if len(T) > 3 else Q
    n = len(Q); cx, cy = sum(p[0] for p in Q) / n, sum(p[1] for p in Q) / n; O = []
    for x, y in Q: l = math.hypot(x - cx, y - cy) or 1; k = max(.5, 1 - gap / l); O.append((cx + (x - cx) * k, cy + (y - cy) * k))
    return O, cx, cy

# ---------- 一根石柱 ----------
def column(m, r, Q, cx, cy, z0, h, k, top, tilt=(0, 0), lean=(0, 0), snow=0, low=(0, 0), warm=None):
    """一节一节接起来的柱身，节与节之间错开一点；顶面斜着断，朝北朝东的斜面吃得到光"""
    n = len(Q); Z = [z0]; z = max(z0, 0) + r.uniform(.03, .11)
    while z < h - .035: Z.append(z); z += r.uniform(.045, .13)
    Z.append(h)
    for i, (a, b) in enumerate(zip(Z, Z[1:])):
        q = r.uniform(.90, 1.0) if i else 1; ox, oy = (r.uniform(-.0018, .0018), r.uniform(-.0018, .0018)); last = i == len(Z) - 2; ring = lambda z, t, s: [(cx + (x - cx) * s + ox + lean[0] * z, cy + (y - cy) * s + oy + lean[1] * z, z + ((x - cx) * t[0] + (y - cy) * t[1])) for x, y in Q]
        A = ring(a, low if i == 0 else (0, 0), q); B = ring(b, tilt if last else (0, 0), q * (.985 if last else 1)); kk = k if r.random() < .84 else r.choice('abcb')
        W = [j for j in range(n) if warm and ((Q[(j + 1) % n][1] - Q[j][1]) * warm[0] - (Q[(j + 1) % n][0] - Q[j][0]) * warm[1]) > .55 * math.dist(Q[j], Q[(j + 1) % n]) and b > .06] if warm and r.random() < .85 else []          # 朝着光口的那一两个面带粉橙
        m.add(kk, A + B, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n) if j not in W] + ([tuple(range(n - 1, -1, -1))] if i == 0 and z0 > 0 else []))
        if W: m.add(r.choice(('rose0', 'rose', 'rose', 'rose', 'rose2')), A + B, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in W])
        if last: m.add(top, B, [tuple(range(n))])
        else: m.add('d', ring(b, (0, 0), 1.0), [tuple(range(n))])
    if snow:
        C = lambda s, u: [(cx + (x - cx) * s + lean[0] * h, cy + (y - cy) * s + lean[1] * h, h + u + ((x - cx) * tilt[0] + (y - cy) * tilt[1]) * s) for x, y in Q]; e = snow
        m.add('snow', C(1.16, -.004) + C(1.15, e * .6) + C(.98, e), [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [(n + j, n + (j + 1) % n, 2 * n + (j + 1) % n, 2 * n + j) for j in range(n)] + [tuple(range(2 * n, 3 * n))])
def stone(m, r, x, y, h, R, k, top):
    """半埋着的断桩碎石：底大口小，歪着断"""
    n = r.choice((5, 6, 6)); t0 = r.uniform(0, 6.28); rr = [R * r.uniform(.72, 1.12) for _ in range(n)]; a, b = r.uniform(-.55, .35), r.uniform(-.65, .15); ox, oy = r.uniform(-.3, .3) * R, r.uniform(-.3, .3) * R; ring = lambda z, u, w: [(x + ox * w + q * u * math.cos(t0 + i * 6.2832 / n), y + oy * w + q * u * math.sin(t0 + i * 6.2832 / n), z + w * q * u * (a * math.cos(t0 + i * 6.2832 / n) + b * math.sin(t0 + i * 6.2832 / n))) for i, q in enumerate(rr)]
    L = [ring(h - .32, 2.1, 0), ring(h - R * 1.1, 1.12, .4), ring(h, .82, 1)]; side = lambda o: [(o + i, o + (i + 1) % n, o + n + (i + 1) % n, o + n + i) for i in range(n)]; m.add(k, L[0] + L[1] + L[2], side(0) + side(n)); m.add(top, L[2], [tuple(range(n))])
def chunk(m, r, x, y, z, R, L, k, yaw, pitch, n=6):
    """躺着或斜靠着的断柱：轴向 yaw，抬起 pitch"""
    ax = (math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch)); u = (-math.sin(yaw), math.cos(yaw), 0); w = (-math.cos(yaw) * math.sin(pitch), -math.sin(yaw) * math.sin(pitch), math.cos(pitch)); t0 = r.uniform(0, 1); V = []; c1, c2 = r.uniform(-.5, .5), r.uniform(-.5, .5); rr = [R * r.uniform(.84, 1.08) for _ in range(n)]
    for e, c in ((-1, c1), (1, c2)):
        for i in range(n): t = t0 + i * 2 * math.pi / n; p, q = rr[i] * math.cos(t), rr[i] * math.sin(t); l = e * L / 2 + c * p; V.append(tuple(o + ax[j] * l + u[j] * p + w[j] * q for j, o in enumerate((x, y, z))))
    m.add(k, V, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

# ---------- 搭 ----------
def build(m):
    r = random.Random(17)
    # 片：一片里同高、同倾斜、同粗细
    F = [(x, y, r.random(), r.random(), r.random(), r.random()) for x, y in ((-1.2 + (i + .5 * (j % 2)) * .15 + r.uniform(-.045, .045), -1.0 + j * .125 + r.uniform(-.04, .04)) for i in range(17) for j in range(16))]
    patch = lambda x, y: min(F, key=lambda f: (x - f[0]) ** 2 + 1.4 * (y - f[1]) ** 2)
    floor = lambda s: .135 - .14 * max(0, .10 - s) - .35 * max(0, s - .42)          # 豁口里的地：从里往外缓缓低下去，比太阳的 10 度平，整条都晒得到
    lane = lambda s: half(s) + .02 * smooth(-(s + .2) / .3)                         # 光走的那一条，南边也别挡
    def size(x, y):
        q, h, o = mesa(x, y); s, t = along(x, y), across(x, y); e = abs(t) - half(s)
        if abs(x) > 1.10 or o > (.30 if y < .1 else .16 if abs(x) > .6 else .10): return 0
        f = patch(x, y); return .046 if e < 0 else .060 if q > 1.12 else .036 if e < .07 or f[2] < .36 else .046 if f[2] < .76 else .056
    P = scatter(r, (-1.12, -.80, 1.12, .85), size)
    for _ in range(2): P = [(sum(p[0] for p in Q) / len(Q), sum(p[1] for p in Q) / len(Q), d) for Q, (x, y, d) in zip(cells(P), P)]
    C = [(Q, d) for Q, (x, y, d) in zip(cells(P), P) if len(Q) > 3]; C = [tidy(Q, .0032) + (d,) for Q, d in C]
    for Q, x, y, d in C:
        f = patch(x, y); s, t = along(x, y), across(x, y); hw = half(s); edge = abs(t) - hw; near, base, out = mesa(x, y); nb, hb, _ = mesa(x, y - .08); face = base - (hb if nb < 1.05 else 0)
        tilt = (-.10 - .16 * (f[3] - .5) + r.uniform(-.05, .05), -.17 - .16 * (f[4] - .5) + r.uniform(-.06, .06)); lean = (.07 * (f[5] - .5), .05 * (f[3] - .5)) if edge > .12 else (0, 0); z0 = -.5; snow = 0; low = (0, 0); warm = None
        k = r.choices('abcew', (3.4, 1.6 + 2.6 * f[3], 4.6 - 3.4 * f[3], .7 + 1.8 * f[3] ** 2, 2.6 * max(0, 1 - max(edge, 0) / .30)))[0]; top = 'topb' if r.random() < .35 else 'topa'
        if edge < 0 and (near < 1.12 or s > -.2):                               # 豁口：底下是矮断柱铺成的地，斜面朝着太阳；靠北半截拱顶，从两壁悬出来
            if s > .62: continue
            column(m, r, Q, x, y, z0, floor(s) + r.uniform(-.012, .010), r.choice('ab'), 'topb', (tilt[0] * .5, tilt[1] * .6), (0, 0), .008 if r.random() < .45 else 0)
            w = (t + hw) / (2 * hw)
            if .17 < s < .35 and w < .50: zb = .29 + .26 * w + r.uniform(-.04, .03); column(m, r, Q, x, y, zb, min(.60, base + .05) - .10 * w + r.uniform(-.03, .01), k, top, tilt, (0, 0), .012 if f[5] > .5 else 0, (r.uniform(-.6, .6), r.uniform(-.6, .6)))
            continue
        if near < 1.08:                                                         # 崖身
            if base < .20 and N2(f[0] * 2, f[1] * 2) * .5 + .5 < (near - .35) * .8: continue          # 越往边上越稀，一片一片地缺
            if edge > .03 and N3(f[0], f[1]) + .6 * (f[5] - .5) + (-.22 if face > .10 else .12) > .08: snow = .014                                   # 雪一片一片盖：盖雪的那片齐平，连成一整块
            q = r.random(); h = base + .10 * (f[2] - .5) * min(1, base * 3) + r.gauss(0, .003 if snow else .008)
            if snow and q > .06: tilt = (-.09 - .14 * (f[3] - .5), -.15 - .14 * (f[4] - .5))
            else: snow = 0; h -= r.uniform(.02, .09) if q < .16 else -r.uniform(.012, .035) if q > .94 else 0
            if face > .10 and r.random() < .22: h -= r.uniform(.10, .55) * face; snow = snow if r.random() < .4 else 0                               # 崖面最外一排，有的断在半腰，高高低低
            if edge < .042:
                h *= 1 if r.random() < .82 else r.uniform(.45, .85)
                if r.random() < (.85 if t < 0 else .40) and -.24 < s < .42: warm = (.97, -.26) if t < 0 else (-.62, -.78)                         # 两壁边上一点粉橙
            elif face > .13 and f[4] > .62 and h > .24: z0 = h * (.36 + .3 * f[3]) + r.uniform(-.03, .03); low = (r.uniform(-.5, .5), r.uniform(-.2, .5)); column(m, r, Q, x, y, -.5, r.uniform(.03, .10), k, top, tilt)          # 崖面上断掉一截、悬着的柱子，底下是暗的凹处
        else:                                                                   # 崖脚的矮桩和碎块，一堆一堆往外散，越远越矮越碎
            g = out / (.26 if y < .1 else .18 if abs(x) > .6 else .13); c = N1(x, y) * .55 + .80 - g * .85
            if c < 0 or (abs(t) < lane(s) + .01 and s < 0 and c < .35): continue
            h = .23 * max(0, 1 - g / 1.0) ** 1.3 * (.35 + .8 * f[2]) * (.5 + 1.1 * base) - (.04 + .10 * smooth(-x / .6)) * min(1, g * 1.4) + r.uniform(-.02, .03); h = min(h, floor(s) - .01) if abs(t) < lane(s) and s < .1 else h
            if g > .50 or (g > .22 and r.random() < .5):
                if abs(t) < lane(s): continue
                h = .075 * (1 - g) + .05 * f[2] - .035 - .055 * smooth(-x / .6) + r.uniform(-.02, .02)
                for q in range(r.choice((1, 2, 2, 3))): stone(m, r, x + r.uniform(-.032, .032) * (q > 0), y + r.uniform(-.032, .032) * (q > 0), h - .016 * q, r.uniform(.024, .044) * (1 - .22 * q) * max(.5, 1.15 - g * .6), r.choice('aabbbe'), 'snow' if r.random() < .30 else top)
                continue
            a, b, u = r.uniform(-.5, .5), r.uniform(-.5, .3), max(.45, 1 - g * .5) * r.uniform(.8, 1); Q = [(x + (X - x) * u, y + (Y - y) * u) for X, Y in Q]; tilt = (tilt[0] + a * min(1, g * 2), tilt[1] + b * min(1, g * 2))
            if g > .15 and N3(f[0], f[1]) + .5 * (f[5] - .5) > .30: snow = .009
            if g < .95 and r.random() < .85 and abs(t) > lane(s):                # 躺在矮桩上的断柱和碎块
                for _ in range(r.choice((1, 2, 3))): R = r.uniform(.013, .031) * max(.55, 1 - g * .5); long = R > .015 and r.random() < .5; chunk(m, r, x + r.uniform(-.03, .03), y + r.uniform(-.03, .03), max(h, -.06) + R * .55, R, min(.115, R * r.uniform(3.2, 5.5)) if long else R * r.uniform(.9, 1.8), r.choice('aabbce'), r.uniform(0, 6.28), r.uniform(-.15, .4), r.choice((5, 6, 6)))
        column(m, r, Q, x, y, z0, h, k, top, tilt, lean, snow, low, warm)

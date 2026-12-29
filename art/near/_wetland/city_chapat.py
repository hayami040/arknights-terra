"""察帕特：楚阿维亚利湖边的度假小镇。照官方图 Avg_bg_40_g7_samiresort 搭：屋顶是又薄又长、两头翘起的木壳，一层压一层；
西边叠层楼最高，东边双壳大屋，北边圆厅，东南角一片大单坡长檐；中间留出湖面，宽栈道从南边的木平台伸进湖里。湖面由 terrain.py 画，这里不做水。"""
from citykit import *
MAT = {'w1': ('#816149', .8, 0), 'w2': ('#94694a', .78, 0), 'w3': ('#a3754f', .75, 0), 'w4': ('#bd7647', .7, 0), 'w5': ('#664b38', .85, 0), 'g1': ('#7a6a5c', .85, 0), 'g2': ('#87776a', .85, 0),
       'gap': ('#46342a', .95, 0), 'under': ('#4a3527', .9, 0), 'eave': ('#3b2a20', .85, 0), 'lip': ('#a3754f', .7, 0), 'deep': ('#3b2a20', .9, 0), 'post': ('#6b4a34', .8, 0), 'strut': ('#7a5439', .8, 0), 'pane': ('#262a2e', .35, 0),
       'd1': ('#8b694b', .78, 0), 'd2': ('#967152', .78, 0), 'd3': ('#7d5e45', .82, 0), 'd4': ('#a47752', .75, 0), 'band': ('#ae8b68', .72, 0), 'pile': ('#33261d', .9, 0),
       'glass': ('#6b7f86', .25, 0), 'copper': ('#a8623a', .5, 0), 'stone': ('#30353b', .8, 0), 'snow': ('#dfe1e7', .85, 0), 'snow2': ('#aeb6c4', .9, 0),
       'fir': ('#18232b', 1, 0), 'fir2': ('#1f2c31', 1, 0), 'frost': ('#a9b4c2', .95, 0),
       'glow': ('#ffb45a', .7, 2.3), 'glow2': ('#f09a42', .7, 2.0), 'strip': ('#f0a050', .7, .9)}
wave = lambda x, y, s=0: .5 + .25 * (math.sin(x * 13 + y * 6 + s) + math.sin(y * 15 - x * 8 + s * 2.3))
LIT = lambda x, y: wave(x * 1.4, y * 1.4, 1.7) > .52                                            # 亮的扎成堆，暗的也成堆

GREY = {1: .06, 3: .16, 4: .10, 2: -.05, 6: .06, 7: -.12, 11: -.14, 8: .05}                             # 每片大屋顶灰多灰少不一样，叠在一起才分得开
# ---------- 基本件 ----------
def rod(m, k, p, q, w, h=None):
    """任意方向的方木"""
    d = [q[i] - p[i] for i in range(3)]; L = math.sqrt(sum(c * c for c in d)) or 1; d = [c / L for c in d]; h = h or w
    s = (-d[1], d[0], 0) if math.hypot(d[0], d[1]) > .05 else (1, 0, 0); l = math.hypot(s[0], s[1]) or 1; s = (s[0] / l * w / 2, s[1] / l * w / 2, 0); t = [(d[1] * s[2] - d[2] * s[1]), (d[2] * s[0] - d[0] * s[2]), (d[0] * s[1] - d[1] * s[0])]; f = h / w; t = [c * f for c in t]
    v = [tuple(o[i] + a * s[i] + b * t[i] for i in range(3)) for o in (p, q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add(k, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])
def quad(m, k, x, y, z, w, h, n):
    tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
def tone(r, x, y, s=0):
    """屋面板的颜色：旧木为主，风化灰成片，偶尔一块新板"""
    g = wave(x * .8, y * .8, s + 4) + GREY.get(s, 0)
    if r.random() < (.60 if g > .66 else .10): return r.choice(('g1', 'g1', 'g2'))
    return r.choices(('w1', 'w2', 'w3', 'w4', 'w5'), (5, 3.2, 2.2 * (1.8 if g < .4 else 1), .8, 1.6))[0]

# ---------- 木壳屋顶 ----------
class Leaf:
    """一片木壳：u 沿长边 -1~1，v 横着 -1~1（a=0 时 -1 在南）。u0 是脊线最低处；upL/upR 两头翘多高；drop 檐口比脊低多少；v0 脊偏哪边；tilt 整片横着斜；tip 每头的 (幂, 幂)：大而小 = 圆头，小而大 = 尖头"""
    SHARP, MID, BLUNT, FLAT = (1.75, 1.32), (2.1, .95), (2.6, .66), (9, .35)
    def __init__(s, x, y, z, L, W, a, upL=.08, upR=.08, u0=0, drop=.05, v0=-.15, bend=0, tilt=0, tl=None, tr=None, wav=0, k=6, ph=0, pw=2.5): s.__dict__.update(locals()); s.ca, s.sa = math.cos(a), math.sin(a); s.tl = tl or s.SHARP; s.tr = tr or s.SHARP
    def hw(s, u): e, g = s.tl if u < 0 else s.tr; return s.W / 2 * max((1 - min(abs(u), 1) ** e), 0) ** g + .004
    def h(s, u, v):
        q = (s.u0 - u) / (1 + s.u0) if u < s.u0 else (u - s.u0) / (1 - s.u0); sv = (s.v0 - v) / (1 + s.v0) if v < s.v0 else (v - s.v0) / (1 - s.v0); sv = min(abs(sv), 1.3); f = .30 + .70 * (1 - min(abs(u), 1) ** 2)
        return s.z + (s.upL if u < s.u0 else s.upR) * q ** s.pw - s.drop * sv ** 1.6 * f - s.tilt * v * f + (s.wav * sv * sv * math.cos(u * s.k + s.ph) if s.wav else 0)
    def P(s, u, v, dz=0): X = u * s.L / 2; Y = s.bend * (1 - u * u) + v * s.hw(u); return (s.x + s.ca * X - s.sa * Y, s.y + s.sa * X + s.ca * Y, s.h(u, v) + dz)
    def uv(s, x, y): X = (x - s.x) * s.ca + (y - s.y) * s.sa; Y = -(x - s.x) * s.sa + (y - s.y) * s.ca; u = max(-1, min(1, 2 * X / s.L)); return u, (Y - s.bend * (1 - u * u)) / s.hw(u)
    def at(s, x, y): u, v = s.uv(x, y); return s.h(u, max(-1.2, min(1.2, v)))
class Sheet(Leaf):
    """东南角那片单坡长檐：西北头尖、东南头宽，边是直的；朝我们的南边高，越往东南越高"""
    def __init__(s, x, y, L, a, w0, w1, z0, z1, t0, t1, slant=.06): Leaf.__init__(s, x, y, z0, L, w1, a); s.w0, s.w1, s.z0, s.z1, s.t0, s.t1, s.slant = w0, w1, z0, z1, t0, t1, slant
    def hw(s, u): t = max(0, min(1, (u + 1) / 2)); return (s.w0 + (s.w1 - s.w0) * t ** .85) / 2
    def h(s, u, v): t = max(0, min(1, (u + 1) / 2)); return s.z0 + (s.z1 - s.z0) * t ** 1.3 - v * (s.t0 + (s.t1 - s.t0) * t) - .012 * (1 - v * v) * math.sin(math.pi * t) + .03 * max(0, .25 - t) ** 1 * 4 * .5
    def P(s, u, v, dz=0): X = u * s.L / 2 - s.slant * v * (u + 1) / 2; Y = v * s.hw(u); return (s.x + s.ca * X - s.sa * Y, s.y + s.sa * X + s.ca * Y, s.h(u, v) + dz)
def shell(m, r, f, t=.015, pw=.0128, pl=(.10, .27), snow=.5, warp=.03, seed=0, step=.04):
    """把一片 Leaf 铺成木板：底壳、一条条顺长边的板、一圈檐口、碎雪"""
    P = f.P; nu = max(8, int(f.L / step)); V = []; F = []; vs = [-1, -.6, -.2, .2, .6, 1]; nv = len(vs)
    for dz in (-.005, -t):
        for i in range(nu + 1):
            for v in vs: V.append(P(-1 + 2 * i / nu, v, dz))
    N = (nu + 1) * nv; top = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu) for j in range(nv - 1)]; m.add('gap', V[:N], top); m.add('under', V[N:], [q[::-1] for q in top])
    rows = max(5, round(f.W / pw)); hl = f.L / 2
    for j in range(rows):                                                                       # 一条条板，长短错开，深浅不一，偶尔翘起一头
        a = -1 + 2 * j / rows; b = -1 + 2 * (j + 1) / rows; g = (b - a) * .075; a += g; b -= g; u = -1 + .02; first = r.uniform(.3, 1)
        while u < .98:
            l = r.uniform(*pl) * first / hl; first = 1; e = min(u + l, .98); e = .98 if .98 - e < .03 / hl else e
            wd = (b - a) * f.hw((u + e) / 2); jo = 4 if wd < .0030 else 2 if wd < .0062 else 1
            if j % jo: u = e; continue
            bb = min(1, b + (b - a + 2 * g) * (jo - 1))
            n = max(1, math.ceil((e - u) * hl / step)); up = r.choice((0, 0, .0015, .003)); w = r.random(); lift = [0] * (n + 1)
            if w < warp: lift[-1 if w < warp / 2 else 0] = r.uniform(.006, .013)
            x, y, _ = P((u + e) / 2, (a + bb) / 2); k = tone(r, x, y, seed); g2 = .0012 / hl; V = []; F = []
            for i in range(n + 1):
                q = u + g2 + (e - u - 2 * g2) * i / n; V += [P(q, a, up + lift[i]), P(q, bb, up + lift[i]), P(q, a, -.006), P(q, bb, -.006)]
            for i in range(n): o = i * 4; F += [(o, o + 4, o + 5, o + 1), (o + 2, o + 6, o + 4, o), (o + 1, o + 5, o + 7, o + 3)]
            F += [(0, 1, 3, 2), (4 * n + 2, 4 * n + 3, 4 * n + 1, 4 * n)]; m.add(k, V, F); u = e
    O = [P(-1 + 2 * i / nu, -1) for i in range(nu + 1)] + [P(1 - 2 * i / nu, 1) for i in range(nu + 1)]; rim(m, O, t)
    if snow: drift(m, r, P, -.92, .92, -.80, .92, hl, f.hw, snow, seed)
def rim(m, O, t, o=.005, i=.006, top=.0045):
    n = len(O); cx = sum(p[0] for p in O) / n; cy = sum(p[1] for p in O) / n; V = []; F = []; G = []
    for j in range(n):
        a, b = O[j - 1], O[(j + 1) % n]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; nx, ny = dy / l, -dx / l; x, y, z = O[j]; V += [(x - nx * i, y - ny * i, z + top), (x + nx * o, y + ny * o, z + top), (x + nx * o * .4, y + ny * o * .4, z - t - .003), (x - nx * i, y - ny * i, z - t - .003)]
    for j in range(n): a = j * 4; b = (j + 1) % n * 4; G.append((a, a + 1, b + 1, b)); F += [(a + 1, a + 2, b + 2, b + 1), (a + 2, a + 3, b + 3, b + 2)]
    m.add('lip', V, G); m.add('eave', V, F)
def drift(m, r, P, u0, u1, v0, v1, su, sv, amt, seed, k='snow'):
    """碎雪：顺着板缝一条条积着，边缘参差，东一块西一块；amt 越大越多"""
    n = max(4, int((v1 - v0) * sv(0) / .0085))
    for j in range(n):
        a, b = v0 + (v1 - v0) * j / n, v0 + (v1 - v0) * (j + 1.35) / n; du = .012 / su; u = u0 + r.uniform(0, .5) * du; run = None
        while u < u1 + du:
            x, y, z = P(u, (a + b) / 2); on = u < u1 and .74 * wave(x * 2.3, y * 2.6, seed * .9 + 1) + .26 * wave(x * 7 + 1, y * 9, seed) > .87 - .32 * amt and sv(u) * (b - a) > .0035
            if on and run is None: run = u - r.uniform(0, .4) * du
            if not on and run is not None:
                e = u + (r.uniform(-.2, .3) if r.random() < .8 else r.uniform(.3, 1.8)) * du
                if e - run > du * 2.1:
                    c = max(3, math.ceil((e - run) * su / .03)); V = []; o = r.uniform(-.15, .15) * (b - a)
                    for i in range(c + 1): q = run + (e - run) * i / c; g = (b - a) * .44 if i in (0, c) else 0; V += [P(q, a + o + g, .0045), P(q, b + o - g, .0045), P(q, a + o + g, 0)]
                    qm = (run + e) / 2; A, B = P(qm, a), P(qm, b); m.add(k if (A[2] - B[2]) * (1 if B[1] > A[1] else -1) > -.0008 else 'snow2', V, [(3 * i, 3 * i + 3, 3 * i + 4, 3 * i + 1) for i in range(c)] + [(3 * i, 3 * i + 2, 3 * i + 5, 3 * i + 3) for i in range(c)])
                run = None
            u += du
class Disc:
    """圆的、椭圆的屋面：R(θ) 是外缘，(1-ρ) 决定往中心升多高；lift(θ) 是外缘起伏"""
    def __init__(s, x, y, z, A, B, a=0, p=2.0, peak=.05, pk=1.2, lift=None, off=(0, 0)): s.__dict__.update(locals()); s.ca, s.sa = math.cos(a), math.sin(a); s.lift = lift or (lambda t: 0)
    def R(s, t): return ((abs(math.cos(t)) / s.A) ** s.p + (abs(math.sin(t)) / s.B) ** s.p) ** (-1 / s.p)
    def P(s, t, q, dz=0): R = s.R(t) * q; X, Y = R * math.cos(t) + s.off[0] * (1 - q), R * math.sin(t) + s.off[1] * (1 - q); return (s.x + s.ca * X - s.sa * Y, s.y + s.sa * X + s.ca * Y, s.z + s.peak * max(0, 1 - q) ** s.pk + s.lift(t) * q ** 2.2 + dz)
    def at(s, x, y): X = (x - s.x) * s.ca + (y - s.y) * s.sa; Y = -(x - s.x) * s.sa + (y - s.y) * s.ca; t = math.atan2(Y, X); return s.P(t, min(1.1, math.hypot(X, Y) / s.R(t)))[2]
def dome(m, r, f, t=.015, pw=.020, rings=(.0, .2, .4, .6, .8, 1), snow=.5, seed=0):
    """圆屋面：板子从中心往外放射，一圈压一圈"""
    P = f.P; n = 40; K = 6; V = [P(i * 2 * math.pi / n, max(q / K, .01), -.006) for q in range(K + 1) for i in range(n)]; F = [(q * n + i, (q + 1) * n + i, (q + 1) * n + (i + 1) % n, q * n + (i + 1) % n) for q in range(K) for i in range(n)]; m.add('gap', V, F); m.add('under', [(x, y, z - t) for x, y, z in V], [q[::-1] for q in F]); C = 2 * math.pi * (f.A * .5 + f.B * .5)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]; c = max(8, round(C * b / pw)); ph = r.random(); lim = r.uniform(.0, .02)
        for j in range(c):
            t0, t1 = (j + ph + .07) * 2 * math.pi / c, (j + ph + .93) * 2 * math.pi / c; up = r.choice((0, .0015, .003)); q0, q1 = max(a - .02, .001), b + (r.uniform(-.02, .02) if b < 1 else 0); qm = (q0 + q1) / 2; x, y, _ = P((t0 + t1) / 2, qm)
            V = [P(t0, q0, up), P(t1, q0, up), P(t0, qm, up + .001), P(t1, qm, up + .001), P(t0, q1, up + .004), P(t1, q1, up + .004), P(t0, q1, -.005), P(t1, q1, -.005), P(t0, q0, -.005), P(t1, q0, -.005)]
            m.add(tone(r, x, y, seed), V, [(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5), (0, 8, 6, 4, 2), (1, 3, 5, 7, 9)])
    rim(m, [P(i * 2 * math.pi / 48, 1) for i in range(48)], t)
    if snow: drift(m, r, lambda u, v, dz=0: P(u, (v + 1) / 2, dz), -.5, 3.7, -.5, .9, (f.A + f.B) * .33, lambda u: (f.A + f.B) / 4, snow * .9, seed)

# ---------- 木构架墙和窗 ----------
def frame(m, r, pts, z0, top, bay=.036, win=.05, sill=.014, lit=None, all=False):
    """一圈木构架墙：竖柱、横档、竖长的窗。z0 可以是数或函数（坐在下面那层屋面上），top 是上面那层屋面的函数"""
    lit = lit or LIT; n = len(pts); Z = z0 if callable(z0) else (lambda x, y: z0)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L < 1e-4: continue
        nx, ny = (q[1] - p[1]) / L, -(q[0] - p[0]) / L; c = max(1, round(L / bay)); w = L / c; see = ny < .35 or all
        for j in range(c):
            A = [p[0] + (q[0] - p[0]) * e for e in (j / c, (j + 1) / c)]; B = [p[1] + (q[1] - p[1]) * e for e in (j / c, (j + 1) / c)]; za, zb = Z(A[0], B[0]), Z(A[1], B[1]); ta, tb = top(A[0], B[0]) - .012, top(A[1], B[1]) - .012
            m.add('deep', [(A[0], B[0], za - .03), (A[1], B[1], zb - .03), (A[1], B[1], max(tb, zb)), (A[0], B[0], max(ta, za))], [(0, 1, 2, 3)])
            rod(m, 'post', (A[0] + nx * .003, B[0] + ny * .003, za - .03), (A[0] + nx * .003, B[0] + ny * .003, max(ta, za)), .0115)
            if not see: continue
            x, y = (A[0] + A[1]) / 2, (B[0] + B[1]) / 2; zc = (za + zb) / 2 + sill; h = min(win, (ta + tb) / 2 - zc - .006); ww = w - .0125
            if h < .014: continue
            on = lit(x, y) != (r.random() < .12); k = r.choice(('glow', 'glow', 'glow2')) if on else 'pane'; quad(m, k, x + nx * .0025, y + ny * .0025, zc, ww, h, (nx, ny))
            if h > .03: m.add('post', [(A[0] + nx * .006, B[0] + ny * .006, zc + h * .62), (A[1] + nx * .006, B[1] + ny * .006, zc + h * .62), (A[1] + nx * .006, B[1] + ny * .006, zc + h * .62 + .0055), (A[0] + nx * .006, B[0] + ny * .006, zc + h * .62 + .0055)], [(0, 1, 2, 3)])
            m.add('strut', [(A[0] + nx * .008, B[0] + ny * .008, zc - .006), (A[1] + nx * .008, B[1] + ny * .008, zc - .006), (A[1] + nx * .008, B[1] + ny * .008, zc), (A[0] + nx * .008, B[0] + ny * .008, zc), (A[0], B[0], zc), (A[1], B[1], zc)], [(0, 1, 2, 3), (3, 2, 5, 4)])
def body(f, us, vf=-.80, vb=.45, n=4, cut=.0):
    """屋顶底下那圈墙的位置：前墙贴着南檐，后墙收进去"""
    A = [f.P(us[0] + (us[1] - us[0]) * i / n, vf + cut * abs(i / n * 2 - 1) ** 2)[:2] for i in range(n + 1)]; return A + [f.P(us[1], vb)[:2], f.P(us[0], vb)[:2]]
def lean(m, f, B, n, z, out=.020, v=-.965, k='strut', w=.012):
    """屋前一排往外斜的柱子，顶着檐口：B 是墙的那圈点，前 n 段是朝南的墙"""
    for i in range(n * 2 + 1):
        t = i / 2; j = min(int(t), n - 1); q = t - j; x, y = B[j][0] + (B[j + 1][0] - B[j][0]) * q, B[j][1] + (B[j + 1][1] - B[j][1]) * q; u, _ = f.uv(x, y); s = -1 if i % 2 else 1; e = f.P(max(-.97, min(.97, u + .035 * s)), v, -.014); rod(m, k, (x + (e[0] - x) * .35, y + (e[1] - y) * .35, z(x, y) if callable(z) else z), e, w)
def struts(m, f, base, us, v=-.5, z=None, k='strut', w=.011):
    """从屋脚斜着撑到翘起来的檐口底下"""
    for (bx, by), u in zip(base, us): e = f.P(u, v, -.014); rod(m, k, (bx, by, z(bx, by) if callable(z) else z), e, w)

# ---------- 平台、栈道、护栏 ----------
def span(P, nx, ny, s):
    """凸多边形被直线 n·p=s 截出来的一段（沿 (-ny,nx) 的坐标）"""
    o = []
    for i in range(len(P)):
        (x, y), (X, Y) = P[i], P[(i + 1) % len(P)]; a, b = x * nx + y * ny - s, X * nx + Y * ny - s
        if (a > 0) != (b > 0): t = a / (a - b); px, py = x + (X - x) * t, y + (Y - y) * t; o.append(-px * ny + py * nx)
    return (min(o), max(o)) if len(o) >= 2 else None
def deck(m, r, P, z, ang, w=.0172, pl=(.10, .26), pal=('d1', 'd1', 'd2', 'd3'), edge=True, piles=.05, snow=0, t=.022):
    """一块木平台：P 是凸多边形（逆时针），ang 是板子的走向；底下密排短桩"""
    nx, ny = -math.sin(ang), math.cos(ang); m.prism('gap', P, z - t, z - .004); S = [x * nx + y * ny for x, y in P]; s = min(S) + r.uniform(0, .004)
    while s < max(S) - .004:
        e = min(s + w * .88, max(S) - .001); a, b = span(P, nx, ny, s + .0005), span(P, nx, ny, e - .0005)
        if a and b:
            lo = min(a[0], b[0]); hi = max(a[1], b[1]); u = lo - r.uniform(0, .1)
            while u < hi:
                v = u + r.uniform(*pl); c = [(max(a[0], u), min(a[1], v - .003)), (max(b[0], u), min(b[1], v - .003))]
                if c[0][1] - c[0][0] > .002 or c[1][1] - c[1][0] > .002:
                    c = [(i, max(i, j)) for i, j in c]; h = z + r.choice((0, 0, .001, .002)); Q = [(-ny * i + nx * o, nx * i + ny * o) for i, o in ((c[0][0], s), (c[0][1], s), (c[1][1], e), (c[1][0], e))]; m.add(r.choice(pal), [(x, y, z - .006) for x, y in Q] + [(x, y, h) for x, y in Q], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
                u = v
        s += w
    n = len(P)
    if edge:
        for i in range(n): p, q = P[i], P[(i + 1) % n]; m.beam('w5', (p[0], p[1], z - t), (q[0], q[1], z - t), .012, t + .003)
    if piles:
        for i in range(n):
            p, q = P[i], P[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1]); c = max(1, int(L / piles)); X, Y = (q[1] - p[1]) / L, -(q[0] - p[0]) / L
            if Y > .5: continue
            for j in range(c): e = (j + .5) / c; m.box('pile', p[0] + (q[0] - p[0]) * e - X * .006, p[1] + (q[1] - p[1]) * e - Y * .006, -.3, .013, .013, .3 + z - t, 0)
def path(m, r, pts, z, w=.09, bw=.0175, skip=.0, pal=('d1', 'd2', 'd3', 'd4'), piles=.075, dz=0):
    """栈道：横铺的板，两边各一根顺梁，底下成对的桩"""
    for p, q in zip(pts[:-1], pts[1:]):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; a = math.atan2(dy, dx); c = int(L / bw)
        m.beam('gap', (p[0], p[1], z - .016), (q[0], q[1], z - .016), w * .86, .010)
        for s in (-1, 1): m.beam('w5', (p[0] - dy * s * w * .40, p[1] + dx * s * w * .40, z - .022), (q[0] - dy * s * w * .40, q[1] + dx * s * w * .40, z - .022), .012, .016)
        for i in range(c):
            if r.random() < skip: continue
            f = (i + .5) / c; o = r.uniform(-.006, .006); m.box(r.choice(pal), p[0] + (q[0] - p[0]) * f - dy * o, p[1] + (q[1] - p[1]) * f + dx * o, z - .006, bw * .84, w + r.uniform(-.008, .008), .006 + r.choice((0, 0, .001, .0025)), a)
        k = max(1, int(L / piles))
        for i in range(k):
            f = (i + .5) / k
            for s in (-1, 1): m.box('pile', p[0] + (q[0] - p[0]) * f - dy * s * w * .42, p[1] + (q[1] - p[1]) * f + dx * s * w * .42, -.3, .013, .013, .3 + z + (.012 if (i + s) % 3 == 0 else -.01), a)
def rail(m, r, pts, z, h=.044, light=.6, gap=()):
    """低矮的玻璃护栏：铜色细立柱、薄玻璃、脚下一条暖光（断开的，不连成一条亮线）"""
    for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
        if i in gap: continue
        L = math.hypot(q[0] - p[0], q[1] - p[1]); c = max(1, round(L / .10)); n = ((q[1] - p[1]) / L, -(q[0] - p[0]) / L); a = math.atan2(q[1] - p[1], q[0] - p[0])
        for j in range(c + 1): f = j / c; m.box('copper', p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, z, .009, .009, h + .004, a)
        for j in range(c):
            f = (j + .5) / c; x, y = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f; m.box('glass', x, y, z + .009, L / c - .012, .004, h - .014, a); m.box('copper', x, y, z + h - .003, L / c, .006, .005, a); m.box('w5', x, y, z, L / c, .014, .008, a)
            if r.random() < light: 
                for s in (-1, 1): m.box('strip', x + n[0] * s * .009, y + n[1] * s * .009, z + .001, L / c * .72, .0035, .003, a)

def bench(m, x, y, L, a, z=.094):
    for o in (-.0085, .0085): m.box('d4' if o > 0 else 'w3', x - math.sin(a) * o, y + math.cos(a) * o, z + .012, L, .014, .006, a)
    for s in (-.4, .4): m.box('deep', x + math.cos(a) * L * s, y + math.sin(a) * L * s, z, .012, .028, .012, a)
def dust(m, r, Q, z, amt, seed):
    """平台上角落里没扫净的雪：Q 是四个角，前两点那条边的方向就是雪的走向"""
    f = lambda u, v, dz=0: tuple(((1 - u) * (1 - v) * Q[0][i] + (1 + u) * (1 - v) * Q[1][i] + (1 + u) * (1 + v) * Q[2][i] + (1 - u) * (1 + v) * Q[3][i]) / 4 for i in (0, 1)) + (z + dz,)
    drift(m, r, f, -1, 1, -1, 1, math.dist(Q[0], Q[1]) / 2, lambda u: math.dist(Q[1], Q[2]) / 2, amt, seed)

# ---------- 树 ----------
def fir(m, r, x, y, h, R, z=.02):
    """近黑的针叶树：一层层锯齿边的裙，树梢挂霜"""
    m.box('pile', x, y, -.1, .016, .016, h * .5 + .1, 0, .6); n = 9; lx, ly = r.uniform(-.02, .02), r.uniform(-.015, .015)
    for i in range(n):
        f = i / n; c = 11; q = R * (1 - f) ** .85 * r.uniform(.86, 1.12) + .006; z0 = z + h * (.12 + .84 * f); hh = h * (.24 - .08 * f); ph = r.random() * 6; cx, cy = x + lx * f, y + ly * f; V = [(cx, cy, z0 + hh)]
        for j in range(c * 2): a = ph + j * math.pi / c; w = q * (r.uniform(.88, 1.2) if j % 2 == 0 else r.uniform(.42, .58)); V.append((cx + w * math.cos(a), cy + w * math.sin(a), z0 - (.022 * h if j % 2 == 0 else -.03 * h)))
        F = [(0, 1 + j, 1 + (j + 1) % (2 * c)) for j in range(2 * c)]; m.add('fir' if i % 2 else 'fir2', V, F)
        if r.random() < .75:                                                                    # 朝北朝东的枝头一点霜
            for j in range(2 * c):
                a = (ph + j * math.pi / c) % 6.2832
                if .1 < a < 2.6 and r.random() < .35 + .3 * f: P0, P1, P2 = V[0], V[1 + j], V[1 + (j + 1) % (2 * c)]; mix = lambda A, B, t: tuple(A[k] + (B[k] - A[k]) * t + (.002 if k == 2 else 0) for k in range(3)); m.add('frost', [mix(P0, P1, .55), mix(P0, P1, 1), mix(P0, P2, 1), mix(P0, P2, .55)], [(0, 1, 2, 3)])

# ---------- 几栋大的 ----------
DZ = .09                                                                                        # 平台顶面
rad = math.radians
def tower(m, r):
    """西边的叠层楼：四层，上面的一层比一层往北收，每层转一点；第二层尖头远远伸到湖上，第三层圆头翘起，顶上一顶尖帽"""
    f1 = Leaf(-.665, -.085, .262, .86, .43, rad(17), .06, .05, .05, .040, -.45, tl=Leaf.MID); f2 = Leaf(-.645, .01, .392, .98, .36, rad(-9), .05, .085, -.2, .038, -.45, bend=-.03)
    f3 = Leaf(-.650, .07, .520, .74, .33, rad(16), .06, .150, -.15, .048, -.45, bend=-.025, tl=Leaf.MID, tr=Leaf.BLUNT)
    f4 = Disc(-.700, .125, .640, .275, .165, rad(-14), 1.5, .165, 1.7, lambda t: .075 * max(0, math.cos(t)) ** 2.5 + .035 * max(0, -math.cos(t)) ** 3 - .016 * max(0, -math.sin(t)) ** 2, (-.045, .0))
    B1 = body(f1, (-.60, .56), -.88, .4, 7, .1); frame(m, r, B1, DZ, f1.at, win=.075); shell(m, r, f1, seed=1); lean(m, f1, B1, 7, DZ); B2 = body(f2, (-.50, .34), -.88, .4, 7, .08); frame(m, r, B2, f1.at, f2.at); shell(m, r, f2, seed=2)
    B3 = body(f3, (-.58, .50), -.88, .4, 6, .08); frame(m, r, B3, f2.at, f3.at); shell(m, r, f3, seed=3); B4 = [f4.P(i * 2 * math.pi / 16 + math.pi, .84)[:2] for i in range(16)]; frame(m, r, B4, f3.at, f4.at, win=.045, sill=.008, bay=.034); dome(m, r, f4, seed=4, rings=(0, .16, .34, .52, .70, .86, 1), pw=.016)
    struts(m, f1, [B1[7], B1[7], B1[6], B1[0], B1[0]], [.80, .72, .86, -.80, -.70], -.5, DZ); struts(m, f2, [(-.38, -.12), (-.35, -.10), (-.34, -.06), (-.37, -.02), (-.41, -.14)], [.62, .72, .82, .74, .52], -.6, DZ, w=.013); struts(m, f3, [B3[6], B3[6], B3[6]], [.74, .84, .66], -.3, f2.at, w=.012)
    for x, y, L, W, a, z in ((-.50, -.335, .20, .080, 10, .170), (-.73, -.390, .19, .080, 20, .165), (-.92, -.36, .14, .07, 24, .16)): awning(m, r, x, y, L, W, a, z)
    f = Leaf(-.375, -.225, .175, .34, .13, rad(24), .02, .045, -.2, .012, -.2, tl=Leaf.BLUNT); shell(m, r, f, .012, snow=.3, seed=5); [rod(m, 'strut', (*f.P(u * .8, v)[:2], -.3), f.P(u, v, -.01), .012) for u in (-.7, -.2, .3, .72) for v in (-.6, .5)]       # 朝湖伸出去的一片矮檐
def awning(m, r, x, y, L, W, a, z, k=2):
    """一块平平的小檐板，三根斜柱撑着"""
    f = Leaf(x, y, z, L, W, rad(a), .008, .012, 0, .006, .5, tilt=-.014, tl=Leaf.FLAT, tr=Leaf.FLAT); shell(m, r, f, .011, snow=.25, pl=(.08, .2), seed=k); [rod(m, 'strut', (*f.P(u * .94, -.5)[:2], -.1), f.P(u, -.8, -.01), .012) for u in (-.8, 0, .8)]
def hall(m, r):
    """东边的双壳大屋：下面一片长而低，西头尖尖地伸向湖；上面一片高高翘起像翅膀；南脚几片波浪小棚"""
    f1 = Leaf(.595, .02, .235, .94, .38, rad(-6), .18, .07, .25, .050, -.4, bend=-.03, tr=Leaf.MID); f2 = Leaf(.655, .115, .362, .78, .29, rad(5), .20, .085, .30, .055, -.4, bend=-.035, tl=Leaf.BLUNT, tr=Leaf.SHARP)
    B1 = body(f1, (-.44, .64), -.88, .5, 8, .05); frame(m, r, B1, DZ, f1.at, win=.075); shell(m, r, f1, seed=6); lean(m, f1, B1, 8, DZ); B2 = body(f2, (-.52, .52), -.88, .4, 6, .05); frame(m, r, B2, f1.at, f2.at); shell(m, r, f2, seed=7)
    struts(m, f1, [B1[0], B1[0], B1[0], B1[-1]], [-.62, -.72, -.54, -.66], -.3, DZ, w=.013); struts(m, f2, [B2[0], B2[0], B2[0]], [-.70, -.80, -.62], -.5, f1.at, w=.012)
    f = Leaf(.70, -.215, .170, .42, .15, rad(-4), 0, .01, 0, .006, .3, tilt=-.012, tl=Leaf.FLAT, tr=Leaf.FLAT, wav=.034, k=9.4, ph=.4); shell(m, r, f, .012, snow=.2, step=.018, seed=8); [rod(m, 'strut', (*f.P(u, -.75)[:2], -.1), f.P(u, -.75, -.01), .012) for u in (-.95, -.60, -.27, .06, .40, .73, .95)]
    awning(m, r, .385, -.185, .19, .085, 14, .165, 5); awning(m, r, .965, -.17, .15, .085, -24, .180, 6)
def rotunda(m, r):
    """北边的圆厅：三层薄屋面同心叠着，檐下一整圈窗"""
    x, y = .05, .74; w = lambda s, a: (lambda t: a * math.sin(3 * t + s) + a * .6 * math.sin(7 * t + s * 3)); D = [Disc(x, y, .182, .255, .200, .06, 2.25, .022, 1, w(.5, .007)), Disc(x + .026, y + .016, .238, .198, .150, -.10, 2.25, .020, 1, w(2, .007)), Disc(x + .008, y + .030, .284, .128, .094, .12, 2.25, .018, 1, w(3, .004))]
    c = lambda f, q, n: [f.P(-math.pi + i * 2 * math.pi / n, q)[:2] for i in range(n)]
    frame(m, r, c(D[0], .91, 40), DZ, D[0].at, win=.07, lit=lambda X, Y: -.12 < X < .03 or X > .20); dome(m, r, D[0], seed=8); frame(m, r, c(D[1], .91, 28), D[0].at, D[1].at, win=.035, sill=.006); dome(m, r, D[1], seed=9, rings=(0, .5, .75, 1)); frame(m, r, c(D[2], .86, 18), D[1].at, D[2].at, win=.024, sill=.005); dome(m, r, D[2], seed=10, rings=(0, .5, 1))
def lodge(m, r):
    """东南角一大片单坡长檐：南边高、北边低，尖头指着湖；敞开的一面朝我们，露出一排椽子、斜撑和屋里的灯"""
    f = Sheet(.560, -.560, .90, rad(-21), .035, .50, .185, .275, .012, .108); shell(m, r, f, .018, snow=.35, pl=(.14, .34), seed=11, pw=.0145)
    B = [f.P(u, v)[:2] for u, v in ((-.25, -.42), (.15, -.58), (.55, -.62), (.88, -.58), (.88, .6), (-.25, .6))]; frame(m, r, B, DZ, f.at, win=.095, bay=.038, sill=.016, lit=lambda x, y: wave(x * 3, y * 3, .4) > .33)
    for i in range(30): u = -.72 + i * 1.66 / 29; rod(m, 'strut', f.P(u, -1.05, -.027), f.P(u, -.35, -.027), .010, .014)                                  # 椽子
    for v in (-.62, -.88): n = 9; [rod(m, 'post', f.P(-.6 + 1.5 * i / n, v, -.042), f.P(-.6 + 1.5 * (i + 1) / n, v, -.042), .013) for i in range(n)]
    for u, du in ((-.40, .14), (-.16, -.12), (.08, .12), (.34, -.12), (.58, .12), (.84, -.12)): p = f.P(u, -.70); rod(m, 'strut', (p[0], p[1], DZ), f.P(u + du, -.92, -.035), .018); rod(m, 'post', (p[0], p[1], DZ), f.P(u - du * .6, -.66, -.035), .014)

def cabin(m, r, x, y, L, W, a, z=.178, up=.05, two=0, lit=None, dk=True, seed=0, tip=None):
    """小的船壳屋：一片壳（或叠两片）、一圈窗、脚下自己的小平台"""
    a = rad(a); tl, tr = tip or (Leaf.SHARP, Leaf.MID); f = Leaf(x, y, z, L, W, a, up, up * .8, r.uniform(-.15, .15), .02 + W * .10, -.4, tl=tl, tr=tr); B = body(f, (-.38, .40), -.90, .42, 4, .05); frame(m, r, B, DZ - .01, f.at, win=.05, bay=.028, lit=lit); shell(m, r, f, .013, pw=.0125, seed=seed, pl=(.08, .2))
    if two: g = Leaf(x + .01, y + W * .16, z + .085, L * .74, W * .74, a + rad(two), up * 1.1, up, 0, .032, -.3, tl=tr, tr=tl); frame(m, r, body(g, (-.44, .44), -.88, .4, 3, .05), f.at, g.at, win=.045, bay=.030, sill=.008, lit=lit); shell(m, r, g, .013, pw=.0125, seed=seed + 1, pl=(.08, .2))
    if dk: ca, sa = math.cos(a), math.sin(a); w, d = L * .37, W * .62; deck(m, r, [(x + ca * i * w - sa * j * d, y + sa * i * w + ca * j * d) for i, j in ((-1, -1.25), (1, -1.25), (1, .8), (-1, .8))], DZ - .010 - seed % 7 * .0014, a, pal=('d1', 'd3', 'w1', 'w2'))

def build(m):
    r = random.Random(1906)
    # 平台：先铺几栋大的脚下
    deck(m, r, [(-.98, -.30), (-.60, -.42), (-.40, -.36), (-.33, -.10), (-.42, .16), (-.62, .28), (-.92, .26), (-1.0, .02)], DZ, rad(12), pal=('d1', 'd3', 'w2'))
    deck(m, r, [(.27, -.24), (.62, -.32), (.98, -.24), (1.0, .10), (.88, .26), (.44, .26), (.32, .12)], DZ, rad(-6), pal=('d1', 'd3', 'w2'))
    deck(m, r, poly(14, .29, .2, .05, .72), DZ, 0, pal=('d1', 'd3', 'w2')); deck(m, r, [(.26, -.55), (.58, -.80), (.93, -.99), (1.0, -.84), (.99, -.56), (.60, -.37), (.28, -.41)], DZ, rad(-17), pal=('d1', 'd2', 'w2'))
    # 正南的大平台：几块斜着的三角和梯形，板子各有各的走向，之间压一条浅色的边
    A, B, C, D, E, F, G, H, I, J = (-.37, -.82), (-.10, -.96), (.19, -.93), (.25, -.66), (.13, -.30), (-.20, -.27), (-.35, -.42), (-.10, -.50), (.04, -.72), (.21, -.46)
    for P, a in (((A, B, I, H), 20), ((B, C, I), -52), ((C, D, I), 78), ((D, J, H, I), 48), ((J, E, H), 20), ((E, F, H), 4), ((F, G, H), -38), ((G, A, H), 66)): deck(m, r, list(P), DZ + .004, rad(a), pal=('d2', 'd2', 'd1', 'd4'), edge=False, piles=0)
    for p, q in ((A, H), (H, I), (H, E), (I, C), (I, D)): m.beam('band', (*p, DZ - .004), (*q, DZ - .004), .016, .012)
    O = [A, B, C, D, J, E, F, G]
    for i in range(8): p, q = O[i], O[(i + 1) % 8]; m.beam('w5', (*p, DZ - .02), (*q, DZ - .02), .014, .027); L = math.hypot(q[0] - p[0], q[1] - p[1]); [m.box('pile', p[0] + (q[0] - p[0]) * (j + .5) / int(L / .05), p[1] + (q[1] - p[1]) * (j + .5) / int(L / .05), -.3, .013, .013, .37, 0) for j in range(int(L / .05))]
    tower(m, r); hall(m, r); rotunda(m, r); lodge(m, r)
    # 栈道：从南平台伸到湖心，折一个直角往东接大屋；西边一段贴着水的低栈道
    N = (.07, .115); path(m, r, [(-.035, -.29), (.055, .06)], DZ, .10); deck(m, r, [(N[0] - .085, N[1] - .07), (N[0] + .075, N[1] - .085), (N[0] + .095, N[1] + .045), (N[0] - .01, N[1] + .095), (N[0] - .09, N[1] + .05)], DZ, rad(15), pal=('d2', 'd4', 'd1')); path(m, r, [(.15, .10), (.36, .075)], DZ, .085)
    path(m, r, [(-.37, -.085), (-.20, -.135), (-.02, -.120)], .045, .075, skip=.05, pal=('d1', 'd3', 'w1')); path(m, r, [(-.02, .46), (.02, .33)], .055, .07, skip=.04, pal=('d1', 'd3', 'w1'))
    m.box('stone', N[0], N[1] + .01, DZ, .046, .046, .012, .3); m.box('stone', N[0], N[1] + .01, DZ + .012, .027, .024, .07, .3); m.box('stone', N[0] - .003, N[1] + .01, DZ + .075, .036, .030, .028, .3)      # 湖心那块暗色的石柱
    rail(m, r, [(-.35, -.43), (-.20, -.28), (-.10, -.285)], DZ + .004); rail(m, r, [(.05, -.295), (.13, -.305), (.205, -.44)], DZ + .004); rail(m, r, [(-.36, -.815), (-.11, -.95)], DZ + .004, light=.5); rail(m, r, [(-.04, -.95), (.185, -.925)], DZ + .004, light=.35)
    rail(m, r, [(.325, .06), (.28, -.225), (.40, -.27)], DZ, light=.4); rail(m, r, [(-.415, -.345), (-.345, -.17)], DZ, light=.4); rail(m, r, [(-.12, .50), (-.05, .455)], DZ, light=.5); rail(m, r, [(.06, .44), (.17, .465)], DZ, light=.5)
    for x, y, w, d, z in ((.175, -.235, .10, .045, .075), (.195, -.185, .10, .045, .058), (.215, -.135, .09, .040, .042)): ca, sa = math.cos(.18), math.sin(.18); deck(m, r, [(x + ca * i * w / 2 - sa * j * d / 2, y + sa * i * w / 2 + ca * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z, .18, pal=('d2', 'd4', 'd1'), w=.014)          # 栈道东边一级级下到水面的木台阶
    for i in range(3): nx, ny = .976, -.217; a, b = .004 + i * .034, .036 + i * .034; deck(m, r, [(C[0] + nx * a, C[1] + ny * a), (C[0] + nx * b, C[1] + ny * b), (D[0] + nx * b, D[1] + ny * b), (D[0] + nx * a, D[1] + ny * a)], .082 - i * .013, math.atan2(D[1] - C[1], D[0] - C[0]), pal=('d2', 'd4', 'd1'), w=.016)
    for x, y, L, a in ((-.235, -.375, .10, 47), (-.29, -.76, .11, -27), (-.175, -.835, .11, -27), (.165, -.42, .09, -61), (.075, -.875, .10, 7), (-.02, .52, .08, -20), (.12, .525, .08, 14), (-.40, -.29, .07, 66)): bench(m, x, y, L, rad(a))
    for Q, a, k in ((((-.36, -.80), (-.12, -.93), (-.10, -.86), (-.33, -.74)), .55, 3), (((-.33, -.44), (-.20, -.30), (-.16, -.34), (-.29, -.48)), .5, 5), (((.02, -.90), (.18, -.90), (.20, -.80), (.02, -.84)), .4, 9), (((-.12, .50), (.20, .48), (.20, .55), (-.12, .56)), .4, 4), (((.30, -.22), (.60, -.29), (.60, -.24), (.31, -.17)), .5, 7), (((.60, -.79), (.93, -.97), (.95, -.90), (.62, -.74)), .4, 2)): dust(m, r, Q, DZ + .006, a, k)
    # 西南三栋中等的
    cabin(m, r, -.50, -.51, .52, .20, 18, .208, .08, -16, seed=12); cabin(m, r, -.77, -.61, .44, .18, 32, .20, .07, seed=13, tip=(Leaf.MID, Leaf.SHARP)); cabin(m, r, -.60, -.80, .44, .175, 12, .195, .07, seed=14, tip=(Leaf.BLUNT, Leaf.SHARP))
    # 小的，两三栋一簇，朝着湖
    for i, (x, y, L, W, a, two) in enumerate(((-.28, .75, .29, .125, -26, 0), (-.38, .88, .25, .11, -21, 0), (-.80, .47, .32, .14, 32, 0), (-.93, .36, .25, .115, 38, 0), (.41, .56, .30, .13, 24, 0), (.59, .64, .27, .12, 30, 0), (.43, .73, .25, .11, 22, 0), (.62, .79, .22, .10, 28, 0), (.85, .44, .28, .125, 48, 0), (.95, .31, .23, .11, 54, 0), (-.95, -.31, .27, .12, 58, 0), (-.97, -.50, .24, .11, 52, 0), (-.83, -.83, .24, .11, 26, 0), (.93, -.33, .24, .11, -40, 0))): cabin(m, r, x, y, L, W, a, .168 + .008 * (i % 3), .05, two, seed=20 + i, tip=((Leaf.SHARP, Leaf.BLUNT), (Leaf.MID, Leaf.SHARP), (Leaf.SHARP, Leaf.MID))[i % 3])
    for P in (((-.42, -.58), (-.35, -.62)), ((-.62, -.44), (-.66, -.52)), ((-.20, .74), (-.10, .73)), ((.26, .67), (.33, .61)), ((.72, .26), (.76, .40)), ((.86, -.26), (.84, -.40))): path(m, r, list(P), .075, .055, skip=.06, pal=('d1', 'd3', 'w1'))
    q = random.Random(77)
    for x, y, h in ((-.62, .84, .46), (-.76, .72, .38), (-.98, .58, .42), (-1.03, .14, .36), (.27, .96, .44), (.16, 1.02, .36), (.78, .84, .48), (.89, .68, .37), (1.03, .12, .40), (1.03, -.10, .33), (-1.04, -.10, .40)): fir(m if (x, y) not in ((.78, .84), (.89, .68)) else M(), q, x, y, h, h * .22)          # 推近用：这两棵正挡在集市脚下的浅水前面，不画；随机数照取，其余的树不变

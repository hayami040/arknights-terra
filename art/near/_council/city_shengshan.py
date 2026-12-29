"""喀兰圣山：谢拉格的主城。左前是圣山广场（照 Avg_bg_24_g6_square）：木板广场、两层木台、陡台阶、台阶顶上的盾形金木牌、左右两座大木屋；
右后高一级是蔓珠院（照 Avg_bg_24_g2_temple_indoor）：两层厚雪檐的主殿加八角小塔、三圈圆石台、戴梯形石帽的方柱、平顶柱廊。背后的山由地形做，这里没有。"""
from citykit import *
MAT = {
    'snow': ('#b6c2d4', .9, 0), 'snow2': ('#9eabc0', .9, 0), 
    'snowg': ('#e4dccd', .9, .10), 'deep': ('#3a2a22', .85, 0), 'dark': ('#242317', .95, 0), 'old': ('#8d7a68', .8, 0), 'mid': ('#5f4c3e', .85, 0), 'red': ('#753b23', .85, 0), 'red2': ('#5a3222', .9, 0),
    'log': ('#a08763', .8, 0), 'logd': ('#7a654b', .85, 0), 'beam': ('#4a372a', .85, 0),
    'sign': ('#d2ae7c', .7, .14), 'sign2': ('#b58a56', .7, .11), 'sign3': ('#e8d2ac', .7, .16), 'crack': ('#5a3820', .9, .02), 'mark': ('#4b5c9f', .7, .05),
    'twall': ('#b9a693', .85, .06), 'tstone': ('#8a8580', .85, 0), 'tstone2': ('#6b6a70', .9, 0), 'under': ('#3f3a3a', .9, 0), 'black': ('#1d1b1d', 1, 0),
    'court': ('#636975', .6, 0), 'court2': ('#7b808b', .7, 0), 'pool': ('#7fa3cf', .2, .10),
    'gold': ('#ffcf80', .7, 1.5), 'glow': ('#ffc070', .7, 1.2), 'lat': ('#ffbb6a', .7, 1.9), 'latd': ('#ffb060', .7, .85), 'band': ('#a98d62', .7, 0), 'gilt': ('#e0aa52', .34, .16), 'ice': ('#c6d6ea', .12, 0), 'rock': ('#3d414d', .95, 0), 'rock2': ('#565b69', .95, 0), 'pine': ('#1f2a24', 1, 0), 'pine2': ('#2a332a', 1, 0)}

P, S1, S2, S3 = .07, .155, .235, .312          # 广场面、下层木台、上层木台、台阶顶
T2, C = .155, .255                              # 蔓珠院：矮的一级石台、院子的地面
CX = -.26                                       # 台阶和木牌的中线
GX, GY = [-1.0 + .2 * i for i in range(11)], [-.8 + .2 * i for i in range(8)]                 # 台地外面的地势（2026-12-28 从主笔的 ground.npz 量的），只用来定散房子和树坐多高
GZ = [(-10, -4, 6, -3, -3, -3, 0, -8, -14, -20, -13), (-20, -5, -2, -2, 0, -1, 0, 0, 1, -10, -9), (-9, -6, -1, 1, 1, 2, 1, 0, 0, 1, 0), (-12, -6, -2, 1, 1, 1, 1, 1, 2, 3, 3), (-16, -7, -2, 0, 0, 0, 1, 2, 3, 4, 5), (-23, -12, -6, -3, 0, 0, 1, 3, 4, 8, 2), (-31, -20, -14, -8, -4, -2, 1, 5, 9, 10, 3), (-58, -37, -14, -14, -12, -7, 0, 7, 10, 24, 31)]
def ground(x, y):
    u, v = min(max((x + 1) / .2, 0), 9.999), min(max((y + .8) / .2, 0), 6.999); i, j = int(u), int(v); u -= i; v -= j; return ((GZ[j][i] * (1 - u) + GZ[j][i + 1] * u) * (1 - v) + (GZ[j + 1][i] * (1 - u) + GZ[j + 1][i + 1] * u) * v) / 100


class Fr:
    """局部坐标：原点 (x,y,z)，转 a；X 沿屋脊"""
    def __init__(s, m, x, y, z, a=0): s.m, s.x, s.y, s.z, s.a, s.c, s.s = m, x, y, z, a, math.cos(a), math.sin(a)
    def p(s, X, Y, Z): return (s.x + s.c * X - s.s * Y, s.y + s.s * X + s.c * Y, s.z + Z)
    def sub(s, X, Y, Z, da=0): return Fr(s.m, *s.p(X, Y, Z), s.a + da)
    def box(s, k, X, Y, Z, w, d, h, t=1.): x, y, z = s.p(X, Y, Z); s.m.box(k, x, y, z, w, d, h, s.a, t)
    def beam(s, k, p, q, w, h): s.m.beam(k, s.p(*p), s.p(*q), w, h)
    def face(s, k, *pts): s.m.add(k, [s.p(*q) for q in pts], [tuple(range(len(pts)))])
    def ext(s, k, sec, x0, x1):
        """把剖面 [(Y,Z)] 沿 X 拉长"""
        n = len(sec); s.m.add(k, [s.p(x, y, z) for x in (x0, x1) for y, z in sec], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])


def wob(r, amp=1.):
    """一条平滑的随机曲线，约 -1～1"""
    q = [(r.uniform(14, 26), r.random() * 6.3, .5), (r.uniform(36, 60), r.random() * 6.3, .32), (r.uniform(80, 120), r.random() * 6.3, .18)]; return lambda x: amp * sum(a * math.sin(f * x + b) for f, b, a in q)
def mound(m, r, k, x, y, z, rx, ry, h, a=0, n=0):
    """一摊雪：边弯弯的，中间鼓"""
    n = n or (14 if rx < .03 else 26); ca, sa = math.cos(a), math.sin(a); b = [r.random() * 6.3 for _ in range(3)]; j = [1 + .15 * math.sin(2 * t + b[0]) + .09 * math.sin(3 * t + b[1]) + .06 * math.sin(5 * t + b[2]) for t in (i * 2 * math.pi / n for i in range(n))]; V = []; R = ((1, -.004), (.98, h * .22), (.91, h * .50), (.77, h * .77), (.55, h * .94), (.26, h))
    for f, g in R:
        for i in range(n): t = i * 2 * math.pi / n; X, Y = rx * f * j[i] * math.cos(t), ry * f * j[i] * math.sin(t); V.append((x + ca * X - sa * Y, y + sa * X + ca * Y, z + g))
    m.add(k, V, [(q * n + i, q * n + (i + 1) % n, q * n + n + (i + 1) % n, q * n + n + i) for q in range(len(R) - 1) for i in range(n)] + [tuple(range((len(R) - 1) * n, len(R) * n))])
def lip(m, r, p, q, z, w=.014, h=.010, k='snow', gap=.0, amp=.38, flat=.45):
    """沿一条边压着的一条雪：连着的，宽窄厚薄慢慢变；gap 是断开的多少"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); 
    if L < .012: return
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; n = max(3, round(L / .010)); A, B, H, G = wob(r), wob(r), wob(r), wob(r); V = []; F = []; c = 6; on = []
    for i in range(n + 1):
        u = L * i / n; e = min(1, .35 + min(u, L - u) / .016); wa, wb, hh = w * (.95 + amp * A(u)) * e, w * (.95 + amp * B(u)) * e, h * (1 + 1.4 * amp * H(u)) * e; on.append(G(u) * .5 + .5 > gap); x, y = p[0] + ux * u, p[1] + uy * u
        for o, g in ((-wa, -.004), (-wa * .92, hh * .55), (-wa * flat, hh), (wb * flat, hh), (wb * .92, hh * .55), (wb, -.004)): V.append((x + uy * -o * -1, y - ux * -o * -1, z + g))
    for i in range(n):
        if on[i] and on[i + 1]: F += [(i * c + j, i * c + j + 1, i * c + c + j + 1, i * c + c + j) for j in range(c - 1)]
        if on[i] and (i == 0 or not on[i - 1]): F.append(tuple(i * c + j for j in range(c)))
        if on[i + 1] and on[i] and (i == n - 1 or not (on[i + 1] and on[min(i + 2, n)])): F.append(tuple((i + 1) * c + j for j in range(c))[::-1])
    m.add(k, V, F)
def cap(f, r, k, X, Y, z, w, d, h):
    """盖在方东西顶上的一块雪：平顶、边收圆、略歪"""
    n = 20; b = [r.random() * 6.3 for _ in range(2)]; V = []; R = ((1, -.002), (1.02, h * .45), (.94, h * .82), (.72, h))
    for g, e in R:
        for i in range(n): t = i * 2 * math.pi / n; c, q = math.cos(t), math.sin(t); j = g * (1 + .035 * math.sin(3 * t + b[0]) + .03 * math.sin(5 * t + b[1])); V.append(f.p(X + w / 2 * j * math.copysign(abs(c) ** .42, c), Y + d / 2 * j * math.copysign(abs(q) ** .42, q), z + e * (1 + .18 * math.sin(2 * t + b[1]))))
    f.m.add(k, V, [(q * n + i, q * n + (i + 1) % n, q * n + n + (i + 1) % n, q * n + n + i) for q in range(len(R) - 1) for i in range(n)] + [tuple(range((len(R) - 1) * n, len(R) * n))])
def drift(m, r, k, x, y, w, d, z, h):
    """一刀雪：长条，两头收圆，边略歪（东西向）"""
    n = 5; T = [(-.5, 0), (-.46, .34), (-.30, .5), (0, .5), (.30, .5), (.46, .34), (.5, 0), (.46, -.34), (.30, -.5), (0, -.5), (-.30, -.5), (-.46, -.34)]; o = [(x + X * w + r.uniform(-.004, .004), y + Y * d * r.uniform(.8, 1.2)) for X, Y in T][::-1]; m.prism(k, o, z, z + h, .93)
def pine(m, r, x, y, z, h):
    k = r.choice(('pine', 'pine', 'pine2')); n = 7; R = h * r.uniform(.27, .33); m.box('deep', x, y, z - .05, h * .09, h * .09, .05 + h * .2)
    for i in range(4):
        z0, z1, q = z + h * (.10 + .21 * i), z + h * (.46 + .18 * i), R * (1 - .23 * i); a = r.random() * 6; o = [(x + q * r.uniform(.8, 1.15) * math.cos(a + t * 2 * math.pi / n), y + q * r.uniform(.8, 1.15) * math.sin(a + t * 2 * math.pi / n)) for t in range(n)]; m.add(k, [(X, Y, z0) for X, Y in o] + [(x, y, z1)], [(t, (t + 1) % n, n) for t in range(n)])
        if r.random() < .95: s = q * r.uniform(.58, .84); dx, dy = r.uniform(-.1, .22) * q, r.uniform(-.05, .3) * q; m.add('snow', [(x + dx + s * r.uniform(.7, 1.2) * math.cos(a + t * 2 * math.pi / n), y + dy + s * r.uniform(.7, 1.2) * math.sin(a + t * 2 * math.pi / n), z0 + (z1 - z0) * .40) for t in range(n)] + [(x, y, z1 + h * .012)], [(t, (t + 1) % n, n) for t in range(n)])
def rock(m, r, x, y, z, s, h):
    n = 6; a = r.random() * 6; o = [(s * r.uniform(.7, 1.2) * math.cos(a + i * 2 * math.pi / n), s * .8 * r.uniform(.7, 1.2) * math.sin(a + i * 2 * math.pi / n)) for i in range(n)]; dx, dy = r.uniform(-.2, .2) * s, r.uniform(0, .3) * s; k = r.choice(('rock', 'rock', 'rock2')); V = [(x + X, y + Y, z - .1) for X, Y in o] + [(x + X * .85 + dx * .4, y + Y * .85 + dy * .4, z + h * r.uniform(.45, .7)) for X, Y in o] + [(x + X * .42 + dx, y + Y * .42 + dy, z + h) for X, Y in o]
    m.add(k, V, [(q * n + i, q * n + (i + 1) % n, q * n + n + (i + 1) % n, q * n + n + i) for q in (0, 1) for i in range(n)] + [tuple(range(2 * n, 3 * n))]); mound(m, r, 'snow', x + dx, y + dy, z + h, s * .55, s * .45, h * .16, 0, 7)


# ---------- 屋顶 ----------
def loft(m, k, S, close=True):
    """把一排剖面（点数一样）连成一张面，两头封上"""
    n = len(S[0]); V = [p for s in S for p in s]; m.add(k, V, [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(len(S) - 1) for j in range(n if close else n - 1)] + ([tuple(range(n))[::-1], tuple(range((len(S) - 1) * n, len(S) * n))] if close else []))
def gable_roof(f, r, L, D, z, rh, o=0., th=.014, edge='beam', seg=.017, slip=.0):
    """双坡雪顶：下面一层深色木板露出檐边，上面一整张厚雪，雪边弯、厚薄有起伏，偶尔滑掉一角露出木板。返回某处屋面的高度"""
    A, B = -D / 2, D / 2; f.ext(edge, [(A - .005, z - .009), (o, z + rh - .009), (B + .005, z - .009), (B + .005, z + .002), (o, z + rh + .002), (A - .005, z + .002)], -L / 2 - .004, L / 2 + .004); n = max(4, round(L / seg)); E, G, T, U = wob(r), wob(r), wob(r), wob(r); S = []; top = z + rh; b = lambda y: z + rh * (1 - abs(y - o) / ((B - o) if y > o else (o - A)))
    for i in range(n + 1):
        x = -L / 2 + L * i / n; e = .003 + .005 * E(x) + max(0, E(x * .7 + 3) - .45) * slip; g = .002 + .004 * G(x); t = lambda q, x=x: th * (1 + .24 * T(x + q * .012) + .16 * U(x * .5 + q * .05)); ya, yb = A + e, B - g; sec = [(ya, b(ya)), (ya + .001, b(ya) + t(0) * .75), (ya + .010, b(ya + .010) + t(0) * 1.15)]
        sec += [(y, b(y) + t(q)) for q in (.25, .5, .75) for y in (ya + (o - ya) * q,)] + [(o - .010, b(o - .010) + t(.9) * 1.05), (o, top + t(1) * 1.10), (o + .010, b(o + .010) + t(1.1) * 1.05)] + [(y, b(y) + t(2 - q)) for q in (.66, .33) for y in (yb + (o - yb) * q,)] + [(yb - .008, b(yb - .008) + t(2) * 1.1), (yb, b(yb))]
        S.append([f.p(x, y, h) for y, h in sec])
    loft(f.m, 'snow', S); return b
def lean(f, r, L, out, z, rise, th=.010, edge='beam', seg=.016, bare=0.):
    """贴着墙的一条披檐：f 的 -Y 朝外，墙在 Y=0"""
    f.ext(edge, [(0, z + rise - .007), (-out - .004, z - .007), (-out - .004, z + .002), (0, z + rise + .002)], -L / 2 - out * .6, L / 2 + out * .6); W = L + out * 1.2; n = max(3, round(W / seg)); E, T = wob(r), wob(r); S = []
    for i in range(n + 1):
        x = -W / 2 + W * i / n; e = .003 + .004 * E(x) + max(0, E(x + 1.7) - .5) * bare; t = th * (1 + .4 * T(x)); S.append([f.p(x, y, h) for y, h in ((0, z + rise), (-out + e, z + rise * e / out), (-out + e, z + rise * e / out + t * .8), (-out + e + .008, z + rise * (e + .008) / out + t * 1.1), (0, z + rise + t))])
    loft(f.m, 'snow', S)
def hip_roof(f, r, W, D, z, prof, edge='under', eth=.013, per=9, k='snow'):
    """四坡厚雪顶：prof [(往里收多少, 多高)]；檐口是直的，雪边略歪、面上有起伏"""
    f.box(edge, 0, 0, z, W + .012, D + .012, eth); rings = []; z += eth; J = [wob(r) for _ in range(4)]; N = [wob(r) for _ in range(4)]
    for q, (a, h) in enumerate([(0, -.002)] + prof):
        X, Y = W / 2 - a, D / 2 - a; g = max(0, 1 - q * .35); R = []
        for i in range(4 * per):
            s, t = divmod(i, per); u = -1 + 2 * t / per; c = min(1, (1 - abs(u)) * 5 + .25); e = (.0045 * J[s](u * .2) - .001) * g; x, y = ((u * X, -Y - e), (X + e, u * Y), (-u * X, Y + e), (-X - e, -u * Y))[s]; R.append(f.p(x, y, z + h + (.0026 * N[s](u * .22 + q * .012) * c * max(.25, 1 - q * .16) if q else 0)))
        rings.append(R)
    n = 4 * per; f.m.add(k, [p for R in rings for p in R], [(q * n + i, q * n + (i + 1) % n, q * n + n + (i + 1) % n, q * n + n + i) for q in range(len(rings) - 1) for i in range(n)] + [tuple(range((len(rings) - 1) * n, len(rings) * n))])


# ---------- 木屋 ----------
def cabin(m, r, x, y, z, w, d, h, a, wk='red', lit=0, stone=True):
    """山地小木屋：石脚、木墙、宽檐雪顶。w 沿屋脊"""
    f = Fr(m, x, y, z, a); L, D = w + .030, d + .036; rh = D * r.uniform(.27, .32); o = -.05 * D; f.box('rock2', 0, 0, -.3, w + .008, d + .008, .308); rz = gable_roof(f, r, L, D, h, rh, o, .012, 'deep', .015)
    f.ext(wk, [(-d / 2, 0), (d / 2, 0), (d / 2, rz(d / 2) - .008), (o, h + rh - .008), (-d / 2, rz(-d / 2) - .008)], -w / 2, w / 2)
    for i in (-1, 1): f.box('beam', i * (w / 2), -d / 2, 0, .008, .008, h); f.box('beam', i * (w / 2), d / 2, 0, .008, .008, h)
    f.box('black', r.uniform(-.2, .2) * w, -d / 2, .002, .013, .004, h * .62)
    for i in range(lit): f.box('glow', (r.uniform(.2, .36) if i else -r.uniform(.2, .36)) * w, -d / 2, h * .28, .010, .005, .011)
    if r.random() < .4: X = r.uniform(-.3, .3) * w; f.box('rock', X, d * .16, h, .014, .014, rh + .022); f.box('snow', X, d * .16, h + rh + .022, .015, .015, .004)
def lodge(m, r, x, y, a, wk, wk2, face, lit):
    """广场边的大木屋：两层，腰上一圈窄披檐，檐出得很宽，朝广场的山墙露着木构架。face=1 山墙在 +X 那头，-1 在 -X"""
    f = Fr(m, x, y, P, a); W, D = .355, .225; z1, z2, ze = .012, .088, .194; RL, RD, rh, o = W + .060, D + .080, .078, -.010
    f.box('rock2', 0, 0, -.35, W + .05, D + .05, .35 + z1); lip(m, r, f.p(-W / 2 - .02, -D / 2 - .022, 0)[:2], f.p(W / 2 + .02, -D / 2 - .022, 0)[:2], P + z1 - .003, .012, .009)
    f.box('dark', 0, 0, z1, W - .012, D - .012, ze - z1 + .01)
    for z0, z3, kk in ((z1, z2, wk2), (z2, ze, wk)):                                               # 原木墙：一根根横着
        n = round((z3 - z0) / .0135); t = (z3 - z0) / n
        for i in range(n): e = r.choice((0, .002)); f.box(kk if (i + (z0 > .05)) % 3 else (wk2 if kk == wk else 'mid'), 0, 0, z0 + i * t, W + e, D + e, t - .0035)
    for s in (-1, 1):                                                                              # 立柱
        for i in range(8): X = -W / 2 + W * i / 7; f.box('beam', X, s * (D / 2 + .003), 0, .0095, .009, ze + .012)
        for Y in (-D / 6, D / 6): f.box('beam', s * (W / 2 + .003), Y, 0, .009, .0095, ze + .02)
    for sd, (L, dd) in enumerate(((W, D), (D, W), (W, D), (D, W))):                                # 披檐四面
        g = f.sub(0, 0, 0, sd * math.pi / 2).sub(0, -dd / 2, 0); lean(g, r, L, .036, z2 - .010, .018, .010, 'beam', .014, .03)
        if sd in (0, 1 if face > 0 else 3):                                                        # 一层是带栏杆的外廊
            for i in range(round(L / .05) + 1): g.box('old' if wk == 'log' else 'beam', -L / 2 + L * i / round(L / .05), -.036, 0, .0075, .0075, z2 - .012)
            g.box('old' if wk == 'log' else 'beam', 0, -.036, z1 + .024, L + .05, .005, .006); g.box('beam', 0, -.022, z1 - .004, L + .05, .036, .007)
        n = round(L / .062)                                                                        # 二层窗、一层门窗
        for i in range(n):
            X = -L / 2 + L * (i + .5) / n; on = r.random() < lit
            if sd != 2: g.box('beam', X, -.001, z2 + .024, .031, .010, .044); g.box('glow' if on else 'black', X, -.0035, z2 + .029, .021, .010, .033); g.box('beam', X, -.0050, z2 + .029, .0035, .010, .033); g.box('beam', X, -.0050, z2 + .046, .021, .010, .0035); on2 = r.random() < lit * .6; g.box('glow' if on2 else 'black', X, -.002, z1 + .010, .016, .010, .036)
    rz = gable_roof(f, r, RL, RD, ze + .004, rh, o, .016, 'beam', .015, .05)
    for s in (-1, 1):                                                                              # 山墙：三角木墙、压边板、中柱、横梁、一道弯撑
        X = s * W / 2; f.ext(wk2 if s == face else 'mid', [(-D / 2, ze), (D / 2, ze), (D / 2, rz(D / 2) - .010), (o, ze + rh - .008), (-D / 2, rz(-D / 2) - .010)], X - .004, X + .004)
        E = s * (RL / 2 - .004)
        for y0 in (-RD / 2, RD / 2): f.beam('beam', (E, y0, ze - .012), (E, o, ze + rh - .012), .011, .012)
        f.beam('beam', (E, -RD * .30, ze + rh * .32), (E, RD * .30, ze + rh * .32), .009, .009); f.box('beam', E, o, ze + rh * .32, .010, .010, rh * .62)
        for q in (-1, 1): f.beam('old', (E, q * RD * .22, ze + rh * .36), (E, q * RD * .05 + o, ze + rh * .74), .007, .008); f.beam('beam', (X, q * RD * .36, ze - .03), (E, q * RD * .40, ze + .010), .009, .009)
        f.box('black', X + s * .004, o, ze + .010, .006, .050, .026)


# ---------- 挡土墙 ----------
def stone_wall(m, r, pts, z0, z1, ks=('tstone', 'tstone2', 'rock2'), course=.026, buttress=.0, bk='tstone', cope=True, out=.0):
    """沿折线（外侧在右手边）垒的石墙：错缝的石块，隔一段一根扶壁，墙头压雪"""
    for p, q in zip(pts, pts[1:]):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = math.sin(a), -math.cos(a); n = max(1, round((z1 - z0) / course)); t = (z1 - z0) / n
        for j in range(n):
            u = -r.uniform(0, .02)
            while u < L:
                w = r.uniform(.028, .066); c = u + w / 2; u += w + .0035
                if c < .006 or c > L - .004: continue
                e = r.uniform(.001, .008); f = c / L; m.box(r.choice(ks), p[0] + (q[0] - p[0]) * f + nx * (e - .010), p[1] + (q[1] - p[1]) * f + ny * (e - .010), z0 + j * t, w, .020, t - .0035, a)
        if buttress:
            k = max(1, round(L / buttress))
            for i in range(k): f = (i + .5) / k; x, y = p[0] + (q[0] - p[0]) * f + nx * .006, p[1] + (q[1] - p[1]) * f + ny * .006; m.box(bk, x, y, z0 - .1, .022, .026, z1 - z0 + .106, a, .9); m.box('snow', x, y, z1 + .004, .024, .026, .007, a, .8)
        if cope: lip(m, r, p, q, z1 - .001, .013, .011, 'snow', .06)
def timber_wall(m, r, pts, z0, z1):
    """木石挡土墙：下面垒石，外面一根根立木，高低不齐，墙头压雪"""
    stone_wall(m, r, pts, z0, z1 - .012, ('rock', 'rock2', 'tstone2'), .024, 0, cope=False)
    for p, q in zip(pts, pts[1:]):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = math.sin(a), -math.cos(a); u = r.uniform(0, .012)
        while u < L:
            w = r.uniform(.010, .017); f = min(1, u / L); run = math.sin(u * 23 + p[0] * 31) > -.25
            if run: m.box(r.choice(('deep', 'mid', 'mid', 'red2', 'old')), p[0] + (q[0] - p[0]) * f + nx * .010, p[1] + (q[1] - p[1]) * f + ny * .010, -.3, w, .013, .3 + z1 + r.uniform(-.022, .012), a)
            u += w + .003
        m.beam('beam', (p[0] + nx * .004, p[1] + ny * .004, z1 - .012), (q[0] + nx * .004, q[1] + ny * .004, z1 - .012), .020, .012); lip(m, r, p, q, z1 - .001, .014, .012, 'snow', .08)


# ---------- 广场 ----------
PLAZA = [(-1.0, -.10), (-1.01, -.24), (-.955, -.355), (-.83, -.425), (-.70, -.455), (-.63, -.545), (-.47, -.56), (-.40, -.635), (-.17, -.655), (-.08, -.60), (.10, -.615), (.19, -.69), (.44, -.70), (.62, -.655), (.735, -.56), (.76, -.40), (.70, -.24), (.66, .0), (.1, .2), (-.70, .24), (-.80, .10), (-.93, .04)]
wave = lambda x, y, s=0.: math.sin(x * 9 + y * 6 + s) + math.sin(y * 17 - x * 5 + s * 2.3) + .6 * math.sin(x * 21 + y * 11 + s)
def planks(m, r, poly_, x0, x1, y0, y1, z, step=.0215, amt=.0, ks=('deep', 'deep', 'mid', 'red2', 'old')):
    """一条木一条雪：木板东西向，雪填在板缝里、成片盖住一部分"""
    y = y0; j = 0; E = list(zip(poly_, poly_[1:] + poly_[:1]))
    while y < y1:
        xs = sorted(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in E if (a[1] > y) != (b[1] > y)); j += 1
        for lo, hi in zip(xs[::2], xs[1::2]):
            lo, hi = max(lo, x0), min(hi, x1); x = lo - r.uniform(0, .1)
            while x < hi:
                L = r.uniform(.05, .24); a, b = max(x, lo), min(x + L, hi); x += L + .003
                if b - a < .008: continue
                v = wave((a + b) / 2, y, 1.3) + (.9 if j % 2 else -.9) + amt + r.uniform(-.5, .5)
                if v > .35: drift(m, r, 'snow', (a + b) / 2, y, b - a + .02, step * r.uniform(1.1, 1.8), z, .0065 + .003 * r.random())
                else:
                    m.box(r.choice(ks), (a + b) / 2, y, z, b - a, step - .004, .0055 + .002 * r.random())
                    if v > -.1: drift(m, r, 'snow2', (a + b) / 2 + r.uniform(-.01, .01), y, (b - a) * .8, step * .7, z, .0085)
        y += step
def plaza(m, r):
    m.prism('dark', PLAZA, -.3, P - .004); planks(m, r, PLAZA, -1.0, .76, -.69, .2, P - .006); timber_wall(m, r, PLAZA[:18], -.06, P + .006)
    for x, y, rx, ry in ((-.50, -.46, .07, .035), (-.02, -.50, .09, .035), (.07, -.33, .06, .03), (-.44, -.27, .06, .022), (-.13, -.27, .05, .02), (-.30, -.55, .10, .03), (-.55, -.36, .05, .03), (.14, -.45, .06, .04), (-.36, -.40, .05, .018)): mound(m, r, 'snow', x, y, P, rx, ry, .012, r.uniform(-.15, .15), 11)
    for x, y, s, h in ((-.66, -.50, .030, .05), (-.60, -.52, .022, .032), (-.70, -.47, .02, .03), (.15, -.61, .028, .045), (.20, -.64, .034, .05), (.09, -.60, .018, .028), (-.44, -.60, .02, .03)): rock(m, r, x, y, P - .01, s, h)          # 广场两个前角的黑石头，官方图里就有
def boards(m, r, x0, x1, y, z0, z1, ks, w=(.010, .019), dep=.008, jit=.012):
    """一排竖木板（朝南的脸）"""
    x = x0
    while x < x1 - .004:
        q = min(r.uniform(*w), x1 - x); m.box(r.choice(ks), x + q / 2, y - r.uniform(0, dep), z0, q - .003, .016, z1 - z0 - r.uniform(0, jit)); x += q
def stage(m, r):
    x0, x1 = -.665, .145; y0 = -.062; m.box('dark', (x0 + x1) / 2, .08, -.2, x1 - x0 - .01, .27, .2 + S1 - .006)
    for a, b in ((x0, CX - .09), (CX + .09, x1)):                                                 # 下层的脸：竖木桩、几个暗的开间
        u = a; i = 0
        while u < b - .02:
            w = min(r.uniform(.055, .085), b - u); red = u > .02; op = i % 3 == 1 and not red
            if op: m.box('black', u + w / 2, y0 + .012, P, w, .02, S1 - P - .014); m.beam('mid', (u + .008, y0, P), (u + w - .008, y0, S1 - .03), .008, .009); m.box('mid', u + w / 2, y0, P, w, .012, .018); mound(m, r, 'snow2', u + w * .5, y0, P + .018, w * .4, .010, .010)
            else: boards(m, r, u, u + w, y0 + .002, P - .02, S1 - .012, ('red', 'red2', 'mid', 'old') if red else ('deep', 'deep', 'dark', 'mid', 'red2'))
            m.box('beam' if i % 2 else 'mid', u, y0 - .008, P - .02, .014, .014, S1 - P + .012); u += w; i += 1
    m.box('deep', (x0 + x1) / 2, y0 + .06, S1 - .010, x1 - x0 + .03, .15, .010); Q = [(x0 - .012, y0 - .012), (x1 + .012, y0 - .012), (x1 + .012, .2), (x0 - .012, .2)]; planks(m, r, Q, x0 - .01, x1 + .01, y0 - .004, .03, S1 - .003, .017, .8)
    for a, b in ((x0 - .008, -.60), (.08, x1 + .008)): planks(m, r, [(a, .02), (b, .02), (b, .21), (a, .21)], a, b, .03, .205, S1 - .003, .017, 1.0)
    for a, b in ((x0 - .012, CX - .088), (CX + .088, x1 + .012)): lip(m, r, (a, y0 - .010), (b, y0 - .010), S1 - .001, .012, .012, 'snow', .05); lip(m, r, (a + .02, y0 + .02), (b - .02, y0 + .02), S1, .014, .014, 'snow', .5)
    lip(m, r, (x0 - .008, y0), (x0 - .008, .2), S1 - .001, .012, .012); lip(m, r, (x1 + .004, y0), (x1 + .004, .2), S1 - .001, .014, .016)
    x0, x1 = -.605, .085; y0 = .012; m.box('dark', (x0 + x1) / 2, .135, S1 - .02, x1 - x0 - .02, .16, S2 - S1 + .01)                                # 上层：一排细柱撑着台面，柱子后面是黑的
    for a, b in ((x0, CX - .086), (CX + .086, x1)):
        n = 4
        for i in range(n + 1):
            X = a + (b - a) * i / n; sl = -.012 if (i == 0 and a == x0) else .012 if (i == n and b == x1) else 0; m.box('old' if i % 2 else 'mid', X, y0 + .004, S1, .0105, .0105, S2 - S1 - .008)
            if sl: m.beam('mid', (X + sl * 2.6, y0 - .004, S1), (X, y0 + .004, S2 - .014), .010, .010)
        boards(m, r, a + .012, b - .012, y0 + .046, S1, S1 + .040, ('old', 'deep', 'log', 'dark', 'dark'), (.012, .020), .006, .022); lip(m, r, (a + .02, y0 + .02), (b - .02, y0 + .02), S1, .018, .016, 'snow', .45)
        m.box('mid', (a + b) / 2, .11, S2 - .010, b - a + .03, .21, .010); planks(m, r, [(a - .016, y0 - .01), (b + .016, y0 - .01), (b + .016, .22), (a - .016, .22)], a - .012, b + .012, y0 + .004, .205, S2 - .003, .0175, 1.1, ('mid', 'red2', 'old'))
        lip(m, r, (a - .012, y0 - .002), (b + .012, y0 - .002), S2 - .002, .013, .014, 'snow', .04); lip(m, r, (a, .075), (b, .075), S2, .016, .009, 'snow', .6)
    lip(m, r, (x0 - .012, y0), (x0 - .012, .2), S2 - .002, .012, .013); lip(m, r, (x1 + .012, y0), (x1 + .012, .2), S2 - .002, .012, .013)
def stairs(m, r):
    n = 14; y0, y1 = -.205, .060; dy, dz = (y1 - y0) / n, (S3 - P) / n; hw = lambda i: .096 - .014 * i / n
    m.box('dark', CX, .13, P, .17, .14, S3 - P - .004)
    for i in range(n):
        y, z, w = y0 + i * dy, P + i * dz, hw(i); m.box('dark', CX, (y + .2) / 2, z - .02 if i else P - .05, w * 2 - .006, .2 - y, dz + .012 if i else .06)
        m.box(r.choice(('old', 'old', 'mid', 'logd')), CX + r.uniform(-.003, .003), y + dy * .5, z + dz - .008, w * 2 + r.uniform(-.004, .010), dy * .92, .0085)          # 踏板
        x = -w + r.uniform(0, .02)                                                                 # 踏板上断断续续的雪
        while x < w - .02:
            L = min(r.uniform(.04, .13), w - x)
            if r.random() < .74: drift(m, r, 'snow', CX + x + L / 2, y + dy * .62, L, dy * .78, z + dz - .001, .0055)
            x += L + r.uniform(.006, .02)
    for s in (-1, 1): m.beam('deep', (CX + s * (hw(0) + .006), y0 - .004, P - .01), (CX + s * (hw(n) + .006), y1, S3 - .004), .012, .012); m.box('mid', CX + s * (hw(0) + .006), y0 - .006, P - .02, .017, .017, .045); m.box('snow', CX + s * (hw(0) + .006), y0 - .006, P + .025, .018, .018, .006)
def podium(m, r):
    """台阶顶上：牌脚两边垒着的木墩和雪堆"""
    m.box('mid', CX, .135, S2, .40, .13, S3 - S2 - .034)
    for s in (-1, 1):
        for X, Y, w, d, h, k in ((.115, .100, .052, .07, .064, 'log'), (.170, .108, .050, .07, .052, 'red'), (.150, .165, .10, .05, .086, 'logd'), (.225, .125, .046, .07, .040, 'old'), (.262, .150, .034, .05, .028, 'red')):
            x = CX + s * X; m.box('dark', x, Y, S2, w - .004, d - .004, h - .002); boards(m, r, x - w / 2, x + w / 2, Y - d / 2 + .006, S2, S2 + h, (k, k, 'old', 'mid'), (.009, .014), .003, .004); m.box(k, x + s * w / 2, Y, S2, .006, d, h - .003); cap(Fr(m, x, Y, S2), r, 'snow', 0, 0, h - .001, w + .006, d + .006, .012)
    m.box('snow', CX, .10, S3 - .006, .19, .09, .007)
def tablet(m, r):
    """盾形大木牌：上沿平而窄，两侧往下外扩，再收成窄底。下半是一整块板、刻着蓝色的山形徽记，上半是一排压一排的竖木片"""
    H, zb, yb, TL = .372, S3 - .004, .088, .10; hw = lambda t: .056 + (.103 - .056) * t / .27 if t < .27 else .103 - (.103 - .066) * (t - .27) / .73
    pt = lambda x, t, e: (CX + x, yb - e + t * H * TL, zb + t * H)                                                                    # e 往南凸多少；整块略往后仰
    def plate(k, P_, e0, e1): n = len(P_); m.add(k, [pt(x, t, e) for e in (e1, e0) for x, t in P_], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], [(t * H, x, e) for e in (e1, e0) for x, t in P_])
    O = [(-hw(0), 0), (hw(0), 0), (.103, .27), (hw(1), 1), (-hw(1), 1), (-.103, .27)]; plate('crack', O, -.030, 0)
    plate('sign2', [(-hw(0) + .004, .006), (hw(0) - .004, .006), (.099, .27), (.0985, .315), (-.0985, .315), (-.099, .27)], 0, .0045)
    seams = [.325, .50, .675, .83, .995]                                                                                               # 四排木片，接缝错开
    for a, b in zip(seams, seams[1:]):
        x = -.1
        while x < .1:
            w = r.uniform(.013, .024); X0, X1 = x, min(x + w - .0032, .1); x += w; A, B = a + r.uniform(-.016, .010), b + r.uniform(-.012, .014)
            if b > .99: B = .993
            Q = []
            for X in (X0, X1): q = abs(X); lim = 1 if q <= .066 else .27 + (.103 - q) / (.103 - .066) * .73; Q.append(min(B, lim - .004))
            if min(Q) < A + .03: continue
            plate(r.choice(('sign', 'sign', 'sign3', 'sign2')), [(X0, A), (X1, A), (X1, Q[1]), (X0, Q[0])], 0, r.uniform(.003, .010))
    for s in (-1, 1): plate('sign2' if s > 0 else 'crack', [(s * (hw(0) - .008), 0), (s * hw(0), 0), (s * .103, .27), (s * .093, .27)][::s], -.012, .010)          # 下半截两条斜边框
    e = .0075                                                                                                                           # 徽记：三个连着的尖峰，中间高，尖峰里是蓝的
    for x, w, h in ((-.045, .048, .115), (.045, .048, .115), (0, .062, .200)):
        plate('crack', [(x - w / 2 - .009, .052), (x + w / 2 + .009, .052), (x, .052 + h + .058)], .004, e); plate('sign3', [(x - w / 2 - .003, .060), (x + w / 2 + .003, .060), (x, .060 + h + .024)], e, e + .0022); plate('mark', [(x - w / 2 + .003, .062), (x + w / 2 - .003, .062), (x, .060 + h - .004)], e + .0022, e + .0040)
    plate('sign3', [(-.070, .040), (.070, .040), (.070, .052), (-.070, .052)], .004, e + .003)
    A, B = pt(-.070, 1, -.013), pt(.070, 1, -.013); lip(m, r, A[:2], B[:2], A[2] - .002, .019, .016)
    for x, t, w in ((-.066, .655, .017), (.052, .490, .018), (-.052, .322, .020), (.020, .820, .014)): q = pt(x, t, .009); mound(m, r, 'snowg', q[0], q[1], q[2], w, .006, .007, 0, 12)
    for s in (-1, 1): mound(m, r, 'snow', CX + s * .086, .078, S3 - .008, .034, .030, .024)


# ---------- 蔓珠院 ----------
TX, TY = .435, .345
BASE2 = [(.150, -.245), (.38, -.262), (.60, -.250), (.74, -.262), (.855, -.17), (.905, -.02), (.90, .22), (.84, .46), (.17, .40)]
COURT = [(.168, -.150), (.30, -.168), (.375, -.168), (.375, -.155), (.495, -.155), (.495, -.168), (.70, -.172), (.795, -.105), (.822, .05), (.80, .36), (.72, .58), (.20, .60), (.150, .40), (.150, .05)]
def pier(m, r, x, y, s=1., z=C):
    """方石柱，柱顶一圈出檐，扣一个上窄下宽的梯形石帽，帽脚积雪"""
    w = .040 * s; m.box('tstone2', x, y, z, w * 1.35, w * 1.35, .012 * s); m.box('tstone', x, y, z + .012 * s, w, w, .058 * s); m.box('twall', x, y - w * .5, z + .020 * s, w * .5, .004, .038 * s); m.box('tstone', x, y, z + .070 * s, w * 1.30, w * 1.30, .010 * s); m.box('snow', x, y, z + .080 * s, w * 1.22, w * 1.22, .009 * s, 0, .86); m.box('under', x, y, z + .084 * s, w * 1.0, w * 1.0, .062 * s, 0, .52); m.box('snow', x, y, z + .146 * s, w * .60, w * .60, .008 * s, 0, .7); mound(m, r, 'snow', x + w * .3, y - w * .7, z, w * .9, w * .5, .010)
def colonnade(m, r, p, q, z, w=.066, h=.066):
    """平顶柱廊：两排方柱、深色木顶、顶上压雪"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); f = Fr(m, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z, a); n = max(2, round(L / .058))
    for i in range(n + 1):
        for s in (-1, 1): X = -L / 2 + L * i / n; f.box('tstone', X, s * w * .36, 0, .0125, .0125, h); f.box('tstone', X, s * w * .36, h - .010, .020, .020, .010)
    f.box('deep', 0, 0, h, L + .035, w + .014, .009); a, b = f.p(-L / 2 - .016, 0, 0), f.p(L / 2 + .016, 0, 0); lip(m, r, a[:2], b[:2], z + h + .008, w * .50, .012, 'snow', 0, .09, .86)
def temple(m, r):
    f = Fr(m, TX, TY, C)
    f.box('tstone2', 0, 0, -.02, .44, .34, .030); f.box('tstone', 0, 0, .008, .40, .30, .010); W, D = .352, .258; f.box('twall', 0, 0, .016, W, D, .096)
    for i in range(7):                                                                             # 墙上的方壁柱、暗窗
        X = -W / 2 + W * i / 6; f.box('tstone', X, -D / 2 - .003, .016, .017, .012, .090)
        if i < 6: f.box('black', X + W / 12, -D / 2, .038, .018, .006, .042)
    for s in (-1, 1):
        for i in range(5): Y = -D / 2 + D * i / 4; f.box('tstone', s * (W / 2 + .003), Y, .016, .012, .017, .090)
    hip_roof(f, r, .462, .368, .098, [(.002, .010), (.010, .015), (.045, .031), (.088, .050)], 'under', .011, 26, gone_at=((-.180, -.178, .019),))
    y = -.204; f.box('twall', 0, (y - .09) / 2, .012, .226, -y - .09, .102)                      # 门廊：伸到檐口外面的一块，平檐压雪
    for X in (-.102, -.058, .058, .102): f.box('tstone', X, y - .002, .010, .020, .018, .098); f.box('tstone2', X, y - .003, .010, .026, .022, .012); f.box('tstone2', X, y - .003, .096, .026, .022, .010)
    f.box('under', 0, y - .001, .012, .086, .014, .092); f.box('tstone', 0, y - .005, .012, .076, .014, .084); f.box('black', 0, y - .008, .012, .058, .014, .072); f.box('red2', 0, y - .0100, .012, .034, .012, .060); f.box('tstone', 0, y - .010, .088, .020, .014, .022)
    for X in (-.080, .080): f.box('under', X, y + .001, .034, .014, .010, .046)
    f.box('under', 0, (y - .10) / 2 - .004, .108, .256, .13, .012); f.box('tstone', 0, (y - .10) / 2 - .006, .118, .270, .138, .006)
    a, b = f.p(-.136, (y - .10) / 2 - .008, 0), f.p(.136, (y - .10) / 2 - .008, 0); lip(m, r, a[:2], b[:2], C + .124, .070, .013, 'snow', 0, .07, .90)
    for i in range(4): f.box('tstone' if i % 2 else 'twall', 0, y - .012 - .011 * i, -.004, .150 + .012 * i, .012, .020 - .005 * i)          # 门前台阶
    for s in (-1, 1): f.box('tstone', s * .100, y - .030, -.004, .026, .052, .030); mound(m, r, 'snow', TX + s * .106, TY + y - .032, C + .025, .022, .030, .013)
    w, d, z = .292, .208, .140; f.box('under', 0, 0, .10, w, d, .118)                              # 上层：檐下一圈深色开窗，暖色短柱
    for i in range(6): X = -w / 2 + w * i / 5; f.box('twall', X, -d / 2 - .003, z, .013, .012, .072)
    for i in range(5): X = -w / 2 + w * (i + .5) / 5; f.box('black', X, -d / 2 - .001, z + .012, .042, .006, .040)
    for s in (-1, 1):
        for i in range(4): f.box('twall', s * (w / 2 + .003), -d / 2 + d * i / 3, z, .012, .013, .072)
    f.box('tstone', 0, 0, z - .004, w + .018, d + .018, .010)
    for i in range(14): X = -.178 + .356 * i / 13; f.box('beam', X, 0, .202, .009, .300, .010)          # 檐下的椽头
    hip_roof(f, r, .384, .296, .210, [(.002, .010), (.010, .017), (.040, .040), (.068, .060), (.092, .075), (.118, .086)], 'under', .012, 26, gone_at=((.112, -.142, .024),))
    x, y = f.p(0, .0, 0)[:2]; z = C + .296; o8 = lambda R_: poly(8, R_, math.pi / 8, x, y); m.prism('tstone2', o8(.0545), z - .05, z + .0095); m.prism('tstone', o8(.0525), z + .0095, z + .0135)
    for a_, l_ in ((-2.1, .017), (-1.35, .012), (-.5, .018), (3.4, .016)): mound(m, random.Random(int(a_ * 10) + 77), 'snow', x + .056 * math.cos(a_), y + .056 * math.sin(a_), z - .002, l_ * 1.25, .013, .0095, a_ + math.pi / 2)          # 八角小塔
    m.prism('under', o8(.036), z, z + .062)
    for i in range(8):                                                                             # 小塔：八根暗红角柱，八面花格窗，两层小雪顶，金顶
        t = i * math.pi / 4; q = t + math.pi / 8; m.prism('red', poly(8, .0048, 0, x + .0405 * math.cos(q), y + .0405 * math.sin(q)), z + .004, z + .060); m.prism('twall', poly(8, .0066, 0, x + .0405 * math.cos(q), y + .0405 * math.sin(q)), z, z + .008); m.prism('twall', poly(8, .0064, 0, x + .0405 * math.cos(q), y + .0405 * math.sin(q)), z + .051, z + .058)
        pane(m, 'lat', x + .0372 * math.cos(t), y + .0372 * math.sin(t), z + .012, t + math.pi / 2, .0225, .038, .0056)
    m.prism('under', o8(.064), z + .056, z + .066)
    for i in range(24): t = (i + .5) * TAU_ / 24; m.beam('red2', (x + .040 * math.cos(t), y + .040 * math.sin(t), z + .052), (x + .0585 * math.cos(t), y + .0585 * math.sin(t), z + .0505), .0032, .0048)
    cone(m, random.Random(31), x, y, z + .066, .0625, ((1, .0065), (.93, .0098), (.80, .0135), (.55, .0245), (0, .046)), 'snow', .012)
    m.prism('under', o8(.028), z + .080, z + .116)
    for i in range(8): t = i * math.pi / 4; q = t + math.pi / 8; m.prism('red', poly(6, .0032, 0, x + .0295 * math.cos(q), y + .0295 * math.sin(q)), z + .080, z + .115); pane(m, 'latd', x + .0275 * math.cos(t), y + .0275 * math.sin(t), z + .092, t + math.pi / 2, .0165, .020, .0052)
    m.prism('under', o8(.046), z + .112, z + .120)
    for i in range(16): t = (i + .5) * TAU_ / 16; m.beam('red2', (x + .028 * math.cos(t), y + .028 * math.sin(t), z + .108), (x + .0415 * math.cos(t), y + .0415 * math.sin(t), z + .1070), .0026, .0040)
    cone(m, random.Random(32), x, y, z + .120, .0450, ((1, .0055), (.93, .0085), (.78, .0125), (.50, .0235), (.18, .0375), (0, .041)), 'snow', .008)
    prof = ((.0072, .150), (.0092, .1535), (.0092, .1560), (.0060, .1590), (.0066, .1625), (.0082, .1665), (.0066, .1705), (.0034, .1735), (.0046, .1755), (.0030, .1780), (.0018, .1850), (.0003, .1940)); k = 16; m.add('gilt', [(x + R_ * math.cos(i * TAU_ / k), y + R_ * math.sin(i * TAU_ / k), z + h) for R_, h in prof for i in range(k)], [(j * k + i, j * k + (i + 1) % k, j * k + k + (i + 1) % k, j * k + k + i) for j in range(len(prof) - 1) for i in range(k)])
TAU_ = 2 * math.pi
def pane(m, k, x, y, z, a, w, h, step):
    """一扇花格窗：木框，中间透光的花格。a 是窗面横着的方向，朝它的右手边"""
    c, s = math.cos(a), math.sin(a); T = lambda u, v, e=0.: (x + c * u + s * e, y + s * u - c * e, z + v); H = step * 166 / 72; m.add(k, [T(-w / 2, 0), T(w / 2, 0), T(w / 2, h), T(-w / 2, h)], [(0, 1, 2, 3)], [(u / step, v / H, 0) for u, v in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))]); b = min(.0022, w * .09)
    for u in (-w / 2, w / 2): m.box('red2', *T(u, 0)[:2], z - b, b, b * 1.6, h + 2 * b, a)
    for v in (-b, h): m.box('red2', *T(0, 0)[:2], z + v, w + b, b * 1.6, b, a)
def band(m, p, q, z, h):
    """檐板上一条刻花：三座山叠一个圆，一段接一段"""
    L = math.dist(p, q); n = max(1, round(L / (3 * h))); m.add('band', [(*p, z), (*q, z), (*q, z + h), (*p, z + h)], [(0, 1, 2, 3)], [(0, 0, 0), (n, 0, 0), (n, 1, 0), (0, 1, 0)])
def temple_more(m):
    """主殿走近了看得见的木作：檐板刻花、两层梁头、暗红柱、花格窗、门扇、门楣上的徽"""
    q = random.Random(4107); f = Fr(m, TX, TY, C)
    for W, D, z, h in ((.384, .296, .2105, .0110), (.462, .368, .0985, .0100)):
        X, Y = W / 2 + .0066, D / 2 + .0066
        for a, b in (((-X, -Y), (X, -Y)), ((X, -Y), (X, Y)), ((X, Y), (-X, Y))): band(m, f.p(*a, 0)[:2], f.p(*b, 0)[:2], C + z, h)
        n = round(W / .0155)
        for i in range(n): x = -W / 2 + W * (i + .5) / n; [(f.box('red2', x, s * (D / 2 - .012), z - .0095, .0058, .040, .0085), f.box('old', x, s * (D / 2 + .0082), z - .0085, .0044, .0016, .0062)) for s in (-1, 1)]
        n = round(D / .0155)
        for i in range(n): y = -D / 2 + D * (i + .5) / n; [(f.box('red2', s * (W / 2 - .012), y, z - .0095, .040, .0058, .0085), f.box('old', s * (W / 2 + .0082), y, z - .0085, .0016, .0044, .0062)) for s in (-1, 1)]
    w, d, z = .292, .208, .140
    for i in range(6):                                                                              # 上层：暗红圆柱，柱顶两层托木伸到檐下
        x = -w / 2 + w * i / 5; X, Y = f.p(x, -d / 2 - .010, 0)[:2]; m.prism('red', poly(12, .0056, 0, X, Y), C + z + .004, C + z + .062); m.prism('tstone', poly(8, .0082, 0, X, Y), C + z - .002, C + z + .006); f.box('red2', x, -d / 2 - .014, z + .046, .012, .026, .006); f.box('red2', x, -d / 2 - .020, z + .053, .0085, .040, .006)
        if i < 5: pane(m, 'lat' if i in (1, 3) else 'latd', *f.p(x + w / 10, -d / 2 - .0055, 0)[:2], C + z + .010, 0, .044, .046, .0062); f.box('snow', x + w / 10, -d / 2 - .010, z + .0065, .043, .009, .0028)
    for s in (-1, 1):
        for i in range(3): Y = -d / 2 + d * (i + .5) / 3; pane(m, 'latd', *f.p(s * (w / 2 + .0055), Y, 0)[:2], C + z + .010, s * math.pi / 2, .044, .046, .0062)
    y = -.204
    for x in (-.043, .043): X, Y = f.p(x, y - .013, 0)[:2]; m.prism('red', poly(14, .0062, 0, X, Y), C + .012, C + .100); m.prism('tstone', poly(8, .0092, 0, X, Y), C + .004, C + .018); m.prism('tstone', poly(8, .0088, 0, X, Y), C + .096, C + .106)          # 门廊前两根红柱
    for s in (-1, 1):                                                                               # 两扇门：竖板、横档、铜环
        for i in range(3): f.box('red2', s * (.0028 + i * .0056), y - .0168, .012, .0050, .0022, .058)
        for h in (.020, .042, .062): f.box('beam', s * .0085, y - .0182, h, .0160, .0014, .0028)
        X, Y, Z = f.p(s * .0034, y - .0192, .040); m.prism('gilt', poly(10, .0013, 0, X, Y), Z, Z + .0024)
    band(m, f.p(-.036, y - .0125, 0)[:2], f.p(.036, y - .0125, 0)[:2], C + .0985, .0100); X0, X1 = f.p(-.130, -.2235, 0), f.p(.130, -.2235, 0); band(m, X0[:2], X1[:2], C + .1085, .0095)
    for x in (-.115, -.092, -.069, -.046, -.023, 0, .023, .046, .069, .092, .115): f.box('red2', x, -.2220, .1015, .0062, .018, .0070)
    for x in (-.080, .080): pane(m, 'latd', *f.p(x, y - .0050, 0)[:2], C + .036, 0, .0125, .042, .0052)
    for i in range(6): x = -.352 / 2 + .352 * (i + .5) / 6; abs(x) > .118 and pane(m, 'latd', *f.p(x, -.258 / 2 - .0068, 0)[:2], C + .040, 0, .017, .038, .0055)
    for x, y0, a, l in ((-.150, -.196, .2, .05), (.158, -.200, -.1, .045), (.0, -.262, 0, .05)): mound(m, q, 'snow', *f.p(x, y0, 0)[:2], C, l, .016, .012, a)
def tablet_more(m):
    """金木牌近看：木片上再劈出一层层薄片、裂缝、夹在缝里的雪"""
    q = random.Random(911); H, zb, yb, TL = .372, S3 - .004, .088, .10; pt = lambda x, t, e: (CX + x, yb - e + t * H * TL, zb + t * H); lim = lambda t: (.103 - (.103 - .066) * (t - .27) / .73) - .005
    def slip(k, x, t, w, h, e0, e1, sk):
        P = [(x - w / 2, t), (x + w / 2, t + q.uniform(-.006, .006)), (x + w / 2 * sk, t + h), (x - w / 2 * sk, t + h - q.uniform(0, .008))]; V = [pt(X, T, e) for e in (e1, e0) for X, T in P]; m.add(k, V, [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], [(T * H, X, e) for e in (e1, e0) for X, T in P])
    for row in range(6):
        t = .335 + row * .105; x = -lim(t) + q.uniform(0, .01)
        while x < lim(t):
            w = q.uniform(.0040, .0100); h = q.uniform(.070, .165); c = x + w / 2; x += w + q.uniform(.002, .020)
            if c + w / 2 < lim(min(1, t + h)) and t + h < .99: slip(q.choice(('sign', 'sign2', 'sign', 'sign2')), c, t + q.uniform(-.02, .02), w, h, .006, q.uniform(.0095, .0128), q.uniform(.72, 1.02))
    for _ in range(0):
        t = q.uniform(.33, .93); x = q.uniform(-1, 1) * lim(t) * .92; w = q.uniform(.006, .018); e = pt(x, t, .0118); mound(m, q, 'snowg', e[0], e[1], e[2], w, .0045, .0048, 0, 12)
    for i in range(7): x = -.080 + i * .0265; m.beam('crack', pt(x, .012, .0046), pt(x + q.uniform(-.002, .002), .045, .0046), .0012, .0010)
def cloister(m, r):
    m.prism('tstone2', BASE2, -.3, T2 - .004); m.prism('court', COURT, 0, C - .003); m.prism('snow', BASE2, T2 - .006, T2)
    stone_wall(m, r, BASE2[:2], P, T2, buttress=0); stone_wall(m, r, BASE2[1:8], -.02, T2, buttress=.13); stone_wall(m, r, [COURT[-1]] + COURT[:3], T2, C, ('tstone', 'tstone', 'tstone2', 'twall'), .025, .085); stone_wall(m, r, [(.150, .40), (.150, .05), (.168, -.150)], T2 - .02, C, ('tstone', 'tstone2'), .025, .0); stone_wall(m, r, COURT[5:11], T2 - .02, C, ('tstone', 'tstone', 'tstone2', 'twall'), .025, .10)
    for i in range(15):                                                                            # 院子的石板：两种深浅，湿的
        for j in range(21):
            x, y = .16 + i * .048 + (j % 2) * .02, -.155 + j * .034
            if all(inside((x + a, y + b), COURT) for a in (-.026, .026) for b in (-.018, .018)) and r.random() < .8: m.box(r.choice(('court', 'court2', 'court2')), x, y, C - .004, .045, .031, .0035 + .003 * r.random())
    X, Y = TX, .012
    for R_, z, k in ((.108, .010, 'tstone2'), (.100, .017, 'tstone'), (.072, .026, 'tstone2'), (.066, .032, 'tstone'), (.036, .038, 'tstone2'), (.031, .043, 'twall')): m.prism(k, poly(28, R_, 0, X, Y), C - .01, C + z)
    for a, b, R_, z in ((.4, 1.9, .085, .017), (2.6, 3.7, .086, .017), (4.6, 5.3, .084, .017), (1.0, 2.8, .050, .032)):                          # 圈台上断断续续的雪
        n = 6
        for i in range(n): t = a + (b - a) * (i + .5) / n; mound(m, r, 'snow', X + R_ * math.cos(t), Y + R_ * math.sin(t), C + z, (b - a) * R_ / n * .7, .010, .006, t + math.pi / 2, 7)
    for x, y, rx, ry in ((.315, -.085, .036, .016), (.575, -.02, .030, .018), (.470, -.128, .040, .010), (.305, .055, .022, .014)): m.prism('pool', [(x + rx * q * math.cos(t), y + ry * q * math.sin(t)) for t, q in ((i * .628, r.uniform(.75, 1.2)) for i in range(10))], C, C + .0055)
    for x, y, rx, ry in ((.27, -.02, .045, .022), (.60, .07, .05, .022), (.63, -.10, .05, .02), (.36, .105, .04, .014), (.24, -.12, .03, .016), (.53, .11, .045, .013), (.68, .02, .03, .04), (.40, -.135, .03, .01), (.72, .32, .05, .07), (.70, .46, .05, .05), (.19, .30, .03, .06), (.20, .43, .022, .03)): mound(m, r, 'snow', x, y, C, rx, ry, .012, r.uniform(-.2, .2), 11)
    for x, y, rx, ry, h in ((.32, -.21, .05, .016, .012), (.56, -.21, .06, .016, .012), (.84, -.06, .03, .06, .014), (.865, .12, .025, .07, .014), (.76, -.21, .05, .025, .012)): mound(m, r, 'snow', x, y, T2 - .001, rx, ry, h)
    for x, y in ((.285, .068), (.268, -.108), (.590, .068), (.612, -.108), (.690, -.115)): pier(m, r, x, y)
    colonnade(m, r, (.196, -.105), (.186, .235), C); colonnade(m, r, (.752, -.05), (.752, .26), C)
    for y0, y1, z0, z1, x, w, n in ((-.355, -.240, P, T2, .205, .080, 6), (-.262, -.158, T2, C, .435, .112, 6)):                       # 折线石阶：先往北上到矮台，沿台子往东走，再往北上进院子
        for i in range(n): y = y0 + (y1 - y0) * i / n; h = z0 + (z1 - z0) * (i + 1) / n; m.box('tstone', x, (y + y1 + .02) / 2, z0 - .02, w, y1 + .02 - y, h - z0 + .02 - .004); m.box('twall' if i % 2 else 'tstone', x, y + (y1 - y0) / n / 2, h - .005, w + .004, (y1 - y0) / n * .9, .005); r.random() < .6 and m.box('snow', x + r.uniform(-.25, .25) * w, y + (y1 - y0) / n * .6, h, w * r.uniform(.3, .6), (y1 - y0) / n * .5, .004)
        for s in (-1, 1): m.beam('tstone', (x + s * (w / 2 + .009), y0 - .004, z0 - .02), (x + s * (w / 2 + .009), y1 + .01, z1 - .01), .016, .030); m.beam('snow', (x + s * (w / 2 + .009), y0 - .002, z0 + .010), (x + s * (w / 2 + .009), y1 + .01, z1 + .020), .016, .006)


# ---------- 散的房子、树 ----------
WEST = [(-.905, .10, 0), (-.765, .185, 1), (-.93, .265, 0), (-.80, .345, 1), (-.655, .325, 0), (-.665, .50, 1), (-.50, .575, 0), (-.27, .60, 1)]
EAST = [(.975, -.26, 1), (.995, -.09, 0), (.99, .10, 1), (.93, .335, 0), (.865, -.36, 0), (.985, -.43, 1), (.875, -.525, 0), (.745, -.70, 1)]
SOUTH = [(-.845, -.565, 0), (-.725, -.625, 1), (-.585, -.690, 0)]
TREES = [(-.98, .16, .12), (-.86, .19, .11), (-.70, .11, .13), (-.73, .29, .12), (-.86, .29, .14), (-.72, .43, .13), (-.58, .43, .15), (-.55, .50, .12), (-.42, .50, .15), (-.38, .57, .13), (-.18, .53, .16), (-.12, .60, .14), (-.02, .55, .16), (.06, .48, .15), (.10, .57, .14), (.03, .62, .12), (-.24, .47, .13),
         (.855, .06, .13), (.865, .15, .15), (.87, .27, .13), (.85, .40, .15), (.93, .43, .13), (.90, .01, .10), (.80, -.215, .10), (.70, -.215, .11), (.865, -.27, .13), (.93, -.33, .10), (.80, -.44, .12), (.92, -.55, .12), (.70, -.72, .11), (.84, -.60, .10), (-.93, -.50, .12), (-.80, -.52, .10), (-.66, -.60, .11), (-.99, -.02, .11), (-1.0, -.44, .10), (.30, -.215, .085), (.60, -.215, .09), (.13, .52, .15), (.02, .43, .12), (-.33, .50, .14)]
def around(m, r):
    for L, a, ks in ((WEST, -.30, ('red', 'red2', 'red')), (EAST, .34, ('red', 'red', 'mid')), (SOUTH, -.22, ('red', 'red2'))):
        for i, (x, y, t) in enumerate(L): k = r.choice((.92, 1, 1.12)); cabin(m, r, x, y, min(ground(x + i, y + j) for i in (-.05, 0, .05) for j in (-.06, 0, .05)) + .012, .108 * k, .078 * k, .050 * k, a + (math.pi / 2 if t else 0), ks[i % len(ks)], r.choice((0, 0, 1, 1)))
    for x, y, h in TREES: z = T2 if (.8 < x < .9 or .28 < x < .72) and -.23 < y < .42 else ground(x, y); pine(m, r, x, y, z, h * r.uniform(.9, 1.1))
    for x, y, s, h in ((.90, -.18, .04, .07), (.86, -.12, .03, .05), (.93, .02, .035, .06), (.89, .33, .04, .07), (-.98, -.32, .03, .05), (.76, -.30, .03, .06), (-.84, -.485, .025, .04)): rock(m, r, x, y, ground(x, y) + .02, s, h)
def build(m):
    r = random.Random(7); plaza(m, r); stage(m, r); stairs(m, r); podium(m, r); tablet(m, r)
    lodge(m, r, -.775, -.210, -.58, 'log', 'logd', 1, .20); lodge(m, r, .490, -.465, .52, 'logd', 'mid', -1, .20)
    cloister(m, r); temple(m, r); around(m, r); temple_more(m); tablet_more(m)


import fine; fine.install(globals())          # 雪檐、雪堆、松树换成近看的做法，见 fine.py

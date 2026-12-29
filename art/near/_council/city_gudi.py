"""谢拉格谷地的镇子：一条压实的宽雪街，两边大坡顶的黑木屋对着砖红的方屋，街尽头一座矮房子带左右两个小尖塔。
照 references/near/kjerag/Avg_bg_24_g7_thoroughfare.png 搭。成品里半径 1 是 211 像素，3 像素约 0.014。"""
from citykit import *
MAT = {'snow': ('#b2bed3', .9, 0), 'snow2': ('#9aa8c4', .9, 0), 'edge': ('#7f8fb2', .9, 0),                                  # 屋顶的雪、薄一点的雪、檐口的雪边
       'black': ('#24201c', .85, 0), 'black2': ('#35271f', .85, 0), 'trim': ('#5b4431', .8, 0), 'barge': ('#4a3224', .8, 0), 'rail': ('#6e5138', .8, 0), 'under': ('#1f1b18', .9, 0),
       'brick': ('#88483a', .9, 0), 'brick2': ('#733f34', .9, 0), 'brick3': ('#99604d', .9, 0), 'timber': ('#4a3426', .8, 0), 'ochre': ('#93735f', .9, 0), 'ochre2': ('#7f604e', .9, 0), 'spire': ('#785747', .85, 0),
       'orange': ('#a1614a', .9, 0), 'pale': ('#94857b', .9, 0), 'blue': ('#8c95a3', .8, 0), 'rust': ('#66503f', .9, 0),
       'pane': ('#4d5c70', .2, 0), 'dark': ('#191a1e', .5, 0), 'glow': ('#ffc070', .7, 1.2),
       'stone': ('#6b6f66', .9, 0), 'stone2': ('#585c58', .9, 0), 'stone3': ('#7d7f76', .9, 0), 'log': ('#7a5a3d', .9, 0), 'cut': ('#a98a62', .9, 0), 'post': ('#38302a', .9, 0),
       'pack': ('#606e99', .85, 0), 'pack2': ('#7583aa', .85, 0), 'rut': ('#3e4870', .85, 0), 'path': ('#7c89ad', .9, 0), 'berm': ('#a9b6d0', .9, 0),
       'pine': ('#20241f', .95, 0), 'pine2': ('#2f352a', .95, 0)}

# ---------- 地面 ----------
GROUND = ((808, 739, 685, 577, 556, 514, 469, 411, 302, 231, 174, 149, 110, 177, 220, 235, 220, 229, 208, 199, 185, 153, 150, 145, 123),
          (628, 670, 616, 533, 392, 402, 406, 297, 220, 118, 40, 34, 30, 56, 73, 106, 129, 204, 195, 190, 183, 165, 162, 157, 146),
          (570, 562, 505, 508, 367, 273, 204, 127, 46, 42, 48, 67, 69, 61, 64, 46, 42, 86, 96, 117, 148, 174, 174, 165, 168),
          (564, 489, 430, 375, 187, 76, 46, 48, 71, 102, 111, 112, 106, 94, 84, 74, 62, 64, 60, 44, 63, 123, 170, 163, 173),
          (531, 373, 268, 167, 55, 26, 85, 141, 144, 130, 115, 92, 84, 73, 61, 57, 53, 52, 60, 38, 38, 68, 99, 121, 110),
          (513, 281, 111, 28, 67, 140, 164, 150, 127, 100, 85, 73, 62, 49, 46, 38, 30, 35, 42, 44, 31, 23, 37, 65, 88),
          (358, 138, 15, 46, 160, 168, 149, 119, 99, 82, 64, 56, 43, 30, 22, 16, 20, 30, 35, 32, 39, 40, 12, 25, 57),
          (163, 27, 10, 138, 173, 145, 113, 89, 67, 52, 42, 35, 27, 15, 5, 5, 7, 14, 15, 21, 18, 36, 21, 11, 27),
          (86, 14, 107, 170, 150, 118, 88, 61, 47, 35, 24, 13, 6, -7, -14, -13, -13, -13, -8, -1, 4, 12, 28, -2, -2),
          (-4, 22, 141, 158, 124, 99, 72, 48, 30, 17, 10, 5, -7, -21, -22, -22, -26, -30, -22, -16, -2, -5, 3, 20, -22),
          (12, 45, 142, 139, 90, 71, 48, 29, 16, 3, -5, -5, -10, -21, -34, -37, -33, -38, -33, -29, -20, -24, -24, -2, -24),
          (-8, 44, 135, 114, 74, 43, 27, 13, 2, -8, -23, -20, -18, -28, -39, -43, -50, -46, -35, -41, -40, -37, -43, -36, -19),
          (9, 47, 121, 104, 56, 27, 15, 0, -9, -16, -37, -36, -27, -32, -40, -45, -49, -45, -44, -42, -57, -57, -52, -49, -32),
          (28, 34, 93, 82, 53, 22, 3, -5, -11, -28, -42, -52, -39, -39, -46, -46, -47, -46, -47, -52, -60, -58, -64, -63, -55),
          (-16, 18, 64, 67, 41, 20, 3, -20, -29, -39, -52, -48, -50, -49, -41, -39, -44, -50, -58, -54, -66, -78, -68, -68, -79),
          (-26, 0, 44, 55, 29, 8, -5, -26, -42, -50, -55, -52, -60, -51, -43, -41, -53, -56, -55, -65, -78, -80, -73, -62, -78),
          (16, -6, 17, 35, 23, -1, -12, -31, -46, -51, -52, -59, -54, -60, -49, -47, -58, -64, -68, -74, -80, -86, -90, -78, -81),
          (42, 0, 1, 23, 14, -6, -14, -35, -52, -55, -60, -65, -61, -61, -57, -58, -68, -71, -79, -89, -95, -93, -103, -101, -103),
          (43, 12, -3, 10, 3, -15, -23, -37, -51, -58, -63, -62, -61, -64, -63, -68, -78, -81, -100, -96, -93, -98, -110, -117, -121),
          (69, 32, 3, -13, 0, -8, -31, -43, -51, -59, -62, -60, -65, -68, -72, -78, -89, -98, -105, -102, -94, -107, -125, -132, -132),
          (57, 5, 1, -11, -8, -8, -32, -39, -42, -54, -60, -63, -68, -75, -76, -86, -91, -97, -99, -97, -99, -119, -140, -141, -144),
          (41, 4, -12, -18, -25, -16, -25, -39, -44, -50, -62, -70, -64, -73, -80, -79, -86, -104, -105, -105, -110, -134, -153, -160, -164),
          (24, -16, -23, -25, -27, -14, -25, -42, -37, -41, -40, -65, -51, -77, -79, -79, -76, -93, -119, -120, -125, -148, -170, -179, -176),
          (22, -19, -41, -36, -16, -16, -15, -14, -36, -36, -47, -82, -63, -84, -105, -111, -107, -94, -136, -144, -139, -145, -182, -196, -194),
          (9, -12, -46, -34, -16, 0, -2, 3, -31, -37, -37, -88, -96, -103, -113, -132, -123, -115, -134, -154, -153, -157, -163, -189, -203))
def gz(x, y):
    """镇子脚下的地有多高（以 z=0 为准）：街、墙贴着它铺，房子按它落"""
    u, v = min(max((x + 1.2) * 10, 0), 23.999), min(max((y + 1.2) * 10, 0), 23.999); i, j = int(u), int(v); f, g = u - i, v - j; G = GROUND
    return ((G[j][i] * (1 - f) + G[j][i + 1] * f) * (1 - g) + (G[j + 1][i] * (1 - f) + G[j + 1][i + 1] * f) * g) / 1000
S = [(.27, -1.06), (.10, -.93), (.0, -.74), (-.005, -.48), (.04, -.18), (.105, .10), (.18, .34), (.235, .49)]                                     # 街的中线，从南到北
def curve(P, n=8):
    o = []; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o + [P[-1]]
STREET = curve(S)
def lean(y):
    """街在这个纬度往东偏多少（弧度）：房子顺着街摆"""
    p = min(range(len(STREET) - 1), key=lambda i: abs(STREET[i][1] - y)); a, b = STREET[max(p - 2, 0)], STREET[min(p + 3, len(STREET) - 1)]; return math.atan2(b[0] - a[0], b[1] - a[1])
def sx(y): p = min(STREET, key=lambda q: abs(q[1] - y)); return p[0]

# ---------- 小工具 ----------
def frame(x, y, a, z=0.):
    ca, sa = math.cos(a), math.sin(a); return lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, z + Z)
def bx(m, k, T, x0, x1, y0, y1, z0, z1):
    m.add(k, [T(x0, y0, z0), T(x1, y0, z0), T(x1, y1, z0), T(x0, y1, z0), T(x0, y0, z1), T(x1, y0, z1), T(x1, y1, z1), T(x0, y1, z1)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)])
def both(m, k, v): n = len(v); m.add(k, v, [tuple(range(n)), tuple(range(n))[::-1]])
def win(m, T, face, off, s, z, w, h, k='pane', fr='trim', e=.005, bar=0):
    """墙上一扇窗。face 是朝哪面（房子自己的坐标：'x-' 前，'x+' 后，'y+' 左，'y-' 右），off 是那面墙离中心多远，s 沿墙的位置"""
    g = 1 if face[1] == '+' else -1
    def b(kk, a0, a1, z0, z1, o): p, q = sorted((g * (off - .004), g * (off + o))); bx(m, kk, T, *((p, q, a0, a1) if face[0] == 'x' else (a0, a1, p, q)), z0, z1)
    b(fr, s - w / 2 - e, s + w / 2 + e, z - e, z + h + e, .004); b(k, s - w / 2, s + w / 2, z, z + h, .0055)
    for i in range(bar): c = s - w / 2 + w * (i + 1) / (bar + 1); b(fr, c - .0022, c + .0022, z, z + h, .007)
def ribbon(m, r, k, P, w, lift, off=0., wob=.10, t0=0., t1=1., tip=0., t=0.):
    """贴着地铺的一条带子：边缓缓地弯。w、off（往左偏多少）可以是沿线 0～1 的函数；t0～t1 只铺其中一段；tip 是两头收尖的长度；t 给厚度"""
    n = len(P); L, R = [], []; ph = [r.uniform(0, 6.28) for _ in range(6)]; wv = lambda q, u: wob * (.5 * math.sin(u * 17 + ph[q]) + .32 * math.sin(u * 41 + ph[q + 1]) + .18 * math.sin(u * 83 + ph[q + 2]))
    for i, p in enumerate(P):
        u = i / (n - 1)
        if u < t0 - 1e-6 or u > t1 + 1e-6: continue
        a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]; d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d; ww = w(u) if callable(w) else w; oo = off(u) if callable(off) else off; e = min(1, (min(u - t0, t1 - u) + 1e-4) / tip) ** .6 if tip else 1
        for S_, o in ((L, oo + ww / 2 * e * (1 + wv(0, u))), (R, oo - ww / 2 * e * (1 + wv(3, u)))): x, y = p[0] + nx * o, p[1] + ny * o; S_.append((x, y, gz(x, y) + lift))
    for i in range(len(L) - 1):
        q = [R[i], R[i + 1], L[i + 1], L[i]]; m.add(k, q, [(0, 1, 2, 3)])
        if t: lo = [(x, y, z - t - .01) for x, y, z in q]; m.add(k, q + lo, [(4, 5, 1, 0), (6, 7, 3, 2)])
def blot(m, r, k, x, y, rx, ry, lift, a=0.):
    """踩实的一小块院子：边不整齐"""
    n = 14; ca, sa = math.cos(a), math.sin(a); v = []
    for i in range(n): q = r.uniform(.72, 1.12); X, Y = rx * q * math.cos(i * 6.2832 / n), ry * q * math.sin(i * 6.2832 / n); px, py = x + ca * X - sa * Y, y + sa * X + ca * Y; v.append((px, py, gz(px, py) + lift))
    m.add(k, v + [(x, y, gz(x, y) + lift)], [(i, (i + 1) % n, n) for i in range(n)])

# ---------- 屋顶 ----------
def slope(m, r, T, x0, x1, ye, ze, zr, side, t, bare=.12, rim=.013, sub='under'):
    """坡屋顶的一面：从檐口 (ye,ze) 到屋脊 (0,zr)。下面是深色木板，雪压在上面，四边留出一条暗边；雪的下沿参差，偶尔滑掉一截。side 1 是左坡，-1 是右坡"""
    f = lambda u: (ye * (1 - u), ze + (zr - ze) * u); w = 1 if side < 0 else -1; fl = lambda F: F if w > 0 else [g[::-1] for g in F]; P = lambda x, u, dz=0.: T(x, side * f(u)[0], f(u)[1] + dz)
    q = [P(x0, 0), P(x1, 0), P(x1, 1), P(x0, 1)]; lo = [P(x0, 0, -.014), P(x1, 0, -.014), P(x1, 1, -.014), P(x0, 1, -.014)]; m.add(sub, q, fl([(0, 1, 2, 3)])); m.add('barge', q + lo, fl([(4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3), (7, 6, 5, 4)]))
    x0, x1 = x0 + rim, x1 - rim; n = max(5, round((x1 - x0) / .022)); xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; ph = r.uniform(0, 6.28); U = [.085 + .022 * math.sin(i * .9 + ph) + r.uniform(-.012, .012) for i in range(n + 1)]
    if r.random() < bare * 2: c, d, e = r.uniform(.15, .85) * n, r.uniform(1., 2.4), r.uniform(.10, .26); U = [u + e * max(0, 1 - abs(i - c) / d) ** .5 for i, u in enumerate(U)]
    top = [[P(x, u + (1 - u) * j, t) for x, u in zip(xs, U)] for j in (0, 1)]; low = [P(x, u) for x, u in zip(xs, U)]
    for i in range(n): m.add('snow', [top[0][i], top[0][i + 1], top[1][i + 1], top[1][i]], fl([(0, 1, 2, 3)])); m.add('edge', [low[i], low[i + 1], top[0][i + 1], top[0][i]], fl([(0, 1, 2, 3)]))
    for i, x in ((0, x0), (n, x1)): m.add('edge', [P(x, U[i]), P(x, 1), top[1][i], top[0][i]], fl([(0, 1, 2, 3)] if i else [(3, 2, 1, 0)]))
    if bare > .3:                                                            # 雪化开的一道道，露出底下的旧瓦（官方图里街尾那座长屋）
        for u in (.20, .28, .36, .44, .52, .60, .68):
            a = x0 + r.uniform(.0, .03)
            while a < x1 - .02:
                l = r.uniform(.018, .075)
                if r.random() < .86 - 1.0 * abs(u - .40): b = min(a + l, x1 - .004); v = [P(a, u + .008, t + .0014), P(b, u + .010, t + .0014), P(b - .006, u + .036, t + .0014), P(a + .007, u + .038, t + .0014)]; m.add('rust', v, fl([(0, 1, 2, 3)]))
                a += l + r.uniform(.005, .022)
def gable(m, r, T, l, w, h, rise, over=.030, front=.014, back=.026, t=.013, bare=.12):
    """双坡雪顶。l 顺屋脊，w 进深，h 檐下墙高；over 檐口伸出多少，front、back 前后山墙那头伸出多少"""
    s = rise / (w / 2); ye = w / 2 + over; ze = h - over * s
    for side in (1, -1): slope(m, r, T, -l / 2 - front, l / 2 + back, ye, ze, h + rise, side, t, bare)
    bx(m, 'snow', T, -l / 2 - front + .013, l / 2 + back - .013, -.006, .006, h + rise + t - .008, h + rise + t + .003)
def hip(m, r, T, l, w, z, rise, over=.028, t=.014, ridge=.35, tip=False):
    """四坡雪顶：檐下一圈暗木板"""
    X, Y = l / 2 + over, w / 2 + over; R = max(l / 2 - w / 2 * (1 - ridge), l * .06)
    for k, dz, q, b in (('barge', -.012, 1., .014), ('snow', .0025, .91, t)):
        e = [(-X * q, -Y * q), (X * q, -Y * q), (X * q, Y * q), (-X * q, Y * q)]; v = [T(a, c, z + dz) for a, c in e] + [T(a, c, z + dz + b) for a, c in e] + [T(-R, 0, z + dz + b + rise), T(R, 0, z + dz + b + rise)]; m.add(k, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 9, 8), (5, 6, 9), (6, 7, 8, 9), (7, 4, 8)])
    if tip: bx(m, 'stone3', T, -.013, .013, -.012, .012, z + rise * .8, z + rise + .034); bx(m, 'snow', T, -.015, .015, -.014, .014, z + rise + .034, z + rise + .042)
def chimney(m, T, X, Y, z0, z1, w=.026): bx(m, 'stone2', T, X - w / 2, X + w / 2, Y - w / 2, Y + w / 2, z0, z1); bx(m, 'snow', T, X - w * .6, X + w * .6, Y - w * .6, Y + w * .6, z1, z1 + .008)

# ---------- 房子 ----------
def sit(x, y, l, w, a):
    """房子落在多高：四角和中心里最低的，再抬一点点"""
    ca, sa = math.cos(a), math.sin(a); return min(gz(x + ca * i * l / 2 - sa * j * w / 2, y + sa * i * l / 2 + ca * j * w / 2) for i in (-1, 0, 1) for j in (-1, 0, 1)) + .006
def heiwu(m, x, y, l, w, h, rise, a, seed, big=False, lit=0, bare=.12, chim=True, balcony=True, wall='black'):
    """大坡顶黑木屋：屋脊顺着 a，前山墙（朝南那头）带木阳台，屋顶占整栋的三分之二，檐口拖得很低"""
    r = random.Random(seed); T = frame(x, y, a, sit(x, y, l, w, a)); L, W = l / 2, w / 2; s = rise / W
    P = [(-W, -.3), (W, -.3), (W, h), (0, h + rise - .006), (-W, h)]; n = 5; v = [T(-L, p, q) for p, q in P] + [T(L, p, q) for p, q in P]; m.add(wall, v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    bx(m, 'stone2', T, -L - .006, L + .006, -W - .006, W + .006, -.3, .012); gable(m, r, T, l, w, h, rise, .030 if big else .022, .016 if big else .012, .036 if big else .024, .015 if big else .012, bare)
    u = 1. if big else .74; zb = h + (.028 if big else .006); hw = W * (.80 if big else .74)                                            # 前山墙：楼下一排玻璃窗，楼上阳台，山尖里一扇小窗
    np_ = 4 if big else 2; ww = hw * 1.7 / np_
    for i in range(np_): win(m, T, 'x-', L, -hw * .85 + ww * (i + .5), .018, ww * .72, max(zb - .036, .03), 'glow' if lit and i == lit - 1 else 'pane', 'trim', .004)
    if balcony:
        d = .040 * u; bx(m, 'trim', T, -L - d, -L, -hw, hw, zb - .004, zb + .004); bx(m, 'rail', T, -L - d - .004, -L - d + .003, -hw, hw, zb + .008, zb + .026 * u + .004); bx(m, 'snow', T, -L - d - .005, -L - d + .004, -hw, hw, zb + .026 * u + .004, zb + .026 * u + .009)
        for q in (-1, 1): bx(m, 'rail', T, -L - d, -L, q * hw - .003, q * hw + .003, zb + .008, zb + .026 * u + .004); bx(m, 'trim', T, -L - d - .003, -L - d + .006, q * hw - .005, q * hw + .005, -.1, zb)
        win(m, T, 'x-', L, 0, zb + .012, W * .52, .030 * u, 'dark', 'trim', .003, 1)
    if big: win(m, T, 'x-', L, 0, zb + .074, .040, .024, 'pane', 'trim', .004)
    for q in ('y+', 'y-'):                                                   # 长边：檐下一排窗，拖得低，只露半截
        k = max(2, round(l / .075))
        for i in range(k): win(m, T, q, W, -L + l * (i + .5) / k, .014, l / k * .56, max(h - .034 * s - .014, .022), 'pane' if r.random() < .8 else 'dark', 'trim', .003)
    if chim: X = L * r.choice((-.35, .3, .45)); Y = W * .30 * r.choice((-1, 1)); chimney(m, T, X, Y, h, h + rise + .030, .028 if big else .022)
def hongwu(m, x, y, l, w, h, rise, a, seed, big=False, lit=0, wall='brick', tip=True, steps=True):
    """砖红方屋：石头台基，檐下一圈短木撑，木框窗，矮四坡雪顶。正面朝南（-y）"""
    r = random.Random(seed); T = frame(x, y, a, sit(x, y, l, w, a)); L, W = l / 2, w / 2; bx(m, 'stone', T, -L - .012, L + .012, -W - .012, W + .012, -.3, .020); bx(m, 'snow2', T, -L - .012, L + .012, -W - .012, -W, .020, .023); bx(m, wall, T, -L, L, -W, W, .0, h); u = 1.25 if big else .9
    for i in range(int(26 * l * h / .02)):                                       # 砖墙上深浅不一的几块
        c, z, s, g = r.uniform(-.9, .9), r.uniform(.03, h - .03), r.uniform(.010, .030) * u, r.choice(('y-', 'y-', 'x-', 'x+')); q = L if g[0] == 'y' else W; e = W if g[0] == 'y' else L; k = 1 if g[1] == '+' else -1; c = max(-q + s, min(q - s, c * q)); p0, p1 = sorted((k * (e - .002), k * (e + .0016))); bx(m, r.choice(('brick2', 'brick3')) if wall == 'brick' else 'ochre2', T, *((c - s, c + s, p0, p1) if g[0] == 'y' else (p0, p1, c - s, c + s)), z, z + .008 * u)
    zt = h - .034 * u
    for g, q, e in (('y-', L, W), ('y+', L, W), ('x-', W, L), ('x+', W, L)):
        k = 1 if g[1] == '+' else -1; p0, p1 = sorted((k * e, k * (e + .009))); F = lambda c0, c1, z0, z1, kk, a0=p0, a1=p1: bx(m, kk, T, *((c0, c1, a0, a1) if g[0] == 'y' else (a0, a1, c0, c1)), z0, z1)
        F(-q, q, zt - .005, zt + .002, 'timber'); n = max(3, round(2 * q / (.046 * u)))
        for i in range(n + 1): c = -q + .005 + (2 * q - .010) * i / n; F(c - .0042 * u, c + .0042 * u, zt, h, 'trim')
        F(-q, q, h - .008, h + .001, 'timber')
    if big: win(m, T, 'y-', W, -L * .30, h * .42, .082, .044, 'dark', 'timber', .010, 2); win(m, T, 'y-', W, L * .52, h * .40, .040, .046, 'glow' if lit else 'dark', 'timber', .008, 1); win(m, T, 'x-', L, W * .34, h * .42, .070, .042, 'dark', 'timber', .009, 2); win(m, T, 'x-', L, -W * .45, .022, .036, .060, 'black2', 'timber', .006)
    else:
        n = 2
        for i in range(n): win(m, T, 'y-', W, (i - .5) * l * .50, h * .36, .034 * u, .036 * u, 'glow' if lit == i + 1 else 'dark', 'timber', .006, 1)
        win(m, T, 'x-', L, .0, h * .36, .034, .034, 'dark', 'timber', .006, 1); win(m, T, 'y-', W, 0, .02, .024, .046, 'black2', 'timber', .004)
    if steps:
        for i in range(3): bx(m, 'stone3', T, L * .05, L * .05 + .05 * u, -W - .026 - .010 * (2 - i), -W, -.1, .006 + .006 * i)
    hip(m, r, T, l, w, h, rise, .026 if big else .020, .015 if big else .012, .35, tip)
def jintou(m, x, y, a):
    """街尽头的矮房子：四坡雪顶，左右各一个小尖塔，前面一道廊檐"""
    T = frame(x, y, a, sit(x, y, .44, .16, a)); r = random.Random(77); h = .122; bx(m, 'stone', T, -.262, .262, -.115, .09, -.3, .016); bx(m, 'snow2', T, -.262, .262, -.115, .09, .016, .019)
    bx(m, 'ochre', T, -.13, .13, -.075, .075, 0, h); bx(m, 'timber', T, -.132, .132, -.080, .080, h - .030, h - .024); bx(m, 'brick', T, -.131, .131, -.077, .077, h - .024, h)
    for i in range(4): win(m, T, 'y-', .075, -.0945 + .063 * i, .026, .034, .034, 'glow' if i == 2 else 'dark', 'timber', .005)
    for i in range(3): win(m, T, 'y-', .077, -.07 + .07 * i, h - .022, .026, .014, 'pane', 'timber', .003)
    v = [T(-.135, -.108, .062), T(.135, -.108, .062), T(.135, -.074, .072), T(-.135, -.074, .072)]; lo = [(p, q, z - .007) for p, q, z in v]; m.add('snow', v, [(0, 1, 2, 3)]); m.add('blue', v + lo, [(4, 5, 1, 0), (7, 4, 0, 3), (5, 6, 2, 1), (7, 6, 5, 4)])
    for i in range(5): bx(m, 'timber', T, -.128 + .064 * i - .004, -.128 + .064 * i + .004, -.106, -.098, 0, .058)
    hip(m, r, T, .26, .15, h, .052, .022, .014, .3, False); bx(m, 'ochre2', T, -.012, .012, -.012, .012, h + .05, h + .105); bx(m, 'snow', T, -.014, .014, -.014, .014, h + .105, h + .112)
    for q in (-1, 1):
        c = q * .212; T_ = T; T = lambda X, Y, Z, T_=T_: T_(X, Y - .030, Z); bx(m, 'ochre', T, c - .034, c + .034, -.040, .040, 0, .118); bx(m, 'timber', T, c - .037, c + .037, -.043, .043, .078, .084); win(m, T, 'y-', .040, c, .030, .026, .034, 'dark', 'timber', .005); win(m, T, 'y-', .040, c, .090, .020, .018, 'dark', 'timber', .003)
        bx(m, 'barge', T, c - .044, c + .044, -.050, .050, .116, .124); e = [(c - .043, -.049), (c + .043, -.049), (c + .043, .049), (c - .043, .049)]; m.add('snow', [T(p, s, .124) for p, s in e] + [T(c + (p - c) * .52, s * .52, .152) for p, s in e], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        m.add('spire', [T(c + (p - c) * .66, s * .66, .148) for p, s in e] + [T(c, 0, .275)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]); T = T_
    [(bx(m, 'ochre2', T, a, b, -.04, .04, 0, .062), bx(m, 'barge', T, a, b, -.046, .046, .062, .066), bx(m, 'snow', T, a, b, -.040, .042, .066, .076)) for a, b in ((-.182, -.128), (.128, .182))]
def xiaofang(m, x, y, l, w, h, a, wall, seed, top='snow', lit=0, low=True):
    """坡上散着的平顶小方房子：平顶压雪、檐口一条暗边；low 是矮的缓坡"""
    r = random.Random(seed); T = frame(x, y, a, sit(x, y, l, w, a)); L, W = l / 2, w / 2; bx(m, wall, T, -L, L, -W, W, -.3, h); n = max(2, round(l / .05))
    for i in range(n): win(m, T, 'y-', W, -L + l * (i + .5) / n, h * .34, l / n * .46, h * .34, 'glow' if lit == i + 1 else 'dark', 'timber', .003)
    win(m, T, 'x-', L, 0, h * .34, w * .3, h * .34, 'dark', 'timber', .003); bx(m, 'barge', T, -L - .012, L + .012, -W - .012, W + .012, h - .002, h + .006)
    if low: X, Y = L + .010, W + .010; v = [T(p, q, h + z) for z in (.006, .015) for p, q in ((-X, -Y), (X, -Y), (X, Y), (-X, Y))] + [T(-X, 0, h + .015 + w * .20), T(X, 0, h + .015 + w * .20)]; m.add(top, v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (6, 7, 8, 9), (5, 6, 9), (7, 4, 8)])
    else: bx(m, top, T, -L - .010, L + .010, -W - .010, W + .010, h + .006, h + .018); bx(m, 'stone2', T, L * .3, L * .3 + .018, -.009, .009, h, h + .036); bx(m, 'snow', T, L * .3 - .002, L * .3 + .020, -.011, .011, h + .036, h + .042)

# ---------- 院子里的东西 ----------
def shiqiang(m, P, seed, h=.052, t=.030):
    """石头垒的矮墙，一块一块的，顶上压雪"""
    r = random.Random(seed)
    for a, b in zip(P, P[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(d / .030)); an = math.atan2(b[1] - a[1], b[0] - a[0])
        for i in range(n):
            f = (i + .5) / n; x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f; z = gz(x, y); hh = h * r.uniform(.82, 1.12); m.box(r.choice(('stone', 'stone', 'stone2', 'stone3')), x, y, z - .1, d / n * .94, t * r.uniform(.86, 1.1), hh * .55 + .1, an); m.box(r.choice(('stone', 'stone2', 'stone3')), x + r.uniform(-.003, .003), y, z + hh * .55, d / n * .86, t * r.uniform(.8, 1.), hh * .45, an)
            if r.random() < .74: m.box('snow', x, y, z + hh, d / n * .92, t * .74, .009, an, .8)
def chaidui(m, x, y, a, l=.07, seed=0):
    """柴垛：码齐的木头，断面发亮，顶上压雪"""
    T = frame(x, y, a, gz(x, y)); r = random.Random(seed); bx(m, 'log', T, -l / 2, l / 2, -.013, .013, -.05, .026)
    for i in range(int(l / .012)): bx(m, 'cut' if r.random() < .6 else 'log', T, -l / 2 + .002 + i * .012, -l / 2 + .011 + i * .012, -.0145, .0145, .002 + .011 * (i % 2), .012 + .011 * (i % 2))
    bx(m, 'snow', T, -l / 2 - .004, l / 2 + .004, -.018, .018, .026, .036)
def song(m, x, y, h, rad, seed):
    """贴着房子的深色针叶树：四层，枝梢参差，挂一点雪"""
    r = random.Random(seed); z = gz(x, y); m.box('post', x, y, z - .05, .010, .010, h * .3 + .05)
    for j, (lo, up, k) in enumerate(((.10, .48, 1.), (.28, .66, .80), (.47, .84, .58), (.66, 1., .36))):
        n = 9; a0 = r.uniform(0, 6.28); ring = []
        for i in range(n * 2): q = rad * k * (r.uniform(.86, 1.18) if i % 2 == 0 else r.uniform(.52, .68)); a = a0 + i * math.pi / n; ring.append((x + q * math.cos(a), y + q * math.sin(a), z + h * lo - (.012 * r.random() if i % 2 == 0 else -.006)))
        for i in range(n * 2): m.add('snow2' if r.random() < .13 else 'pine2' if r.random() < .3 else 'pine', [ring[i], ring[(i + 1) % (n * 2)], (x, y, z + h * up)], [(0, 1, 2)])
def ganzi(m, x, y, h=.17):
    """木电线杆，光杆，不拉线；横担会看成十字架，不做"""
    z = gz(x, y); m.box('post', x, y, z - .1, .0125, .0125, h + .1); m.box('snow', x, y, z + h, .014, .014, .006)
def jieche(m, x, y, a):
    """街边的雪橇车：装着货箱"""
    T = frame(x, y, a, gz(x, y)); bx(m, 'timber', T, -.034, .034, -.014, .014, .008, .014); bx(m, 'log', T, -.028, .010, -.012, .012, .014, .034); bx(m, 'snow2', T, -.029, .011, -.013, .013, .034, .039); bx(m, 'timber', T, .03, .06, -.012, -.009, .012, .015); bx(m, 'timber', T, .03, .06, .009, .012, .012, .015)

# ---------- 摆 ----------
NS = math.pi / 2
def layout():
    """每栋房子：(种类, x, y, l, w, h, rise, a, 其他)。黑屋的 l 顺着街；红屋、小房的 l 东西向"""
    g = lambda y: NS - lean(y); e = lambda y: -lean(y); H, R, X = 'heiwu', 'hongwu', 'xiaofang'
    B = lambda x, y, seed, k=1., **q: (H, x, y, .185 * k, .142 * k, .074 * k, .100 * k, g(y), dict(seed=seed, **q)); C = lambda x, y, seed, k=1., **q: (R, x, y, .138 * k, .128 * k, .142 * k, .040 * k, e(y), dict(seed=seed, **q)); F = lambda x, y, wall, seed, k=1., **q: (X, x, y, .118 * k, .084 * k, .066 * k, 0, e(y), dict(wall=wall, seed=seed, **q)); K = lambda x, y, seed, k=1., **q: (H, x, y, .235 * k, .145 * k, .104 * k, .086 * k, e(y), dict(seed=seed, balcony=False, **q)); P = lambda x, y, seed, t=0: (X, x, y, .058, .046, .042, 0, g(y) if t else e(y), dict(wall='black2', seed=seed))
    return [(H, -.250, -.540, .32, .24, .086, .172, g(-.5), dict(big=True, seed=1, lit=2)), (R, .225, -.525, .225, .205, .180, .062, e(-.4), dict(big=True, seed=2)),
            B(-.205, -.060, 3, 1.04), C(-.085, .165, 4, lit=1), K(-.075, .455, 5, 1.04, bare=.6),                                  # 街西
            B(.345, -.105, 6, 1.06, lit=1, bare=.2), C(.300, .190, 7), B(.562, .428, 8),                              # 街东
            B(-.560, -.290, 9), B(-.500, .080, 10, 1.05, bare=.2), C(-.745, -.010, 11, .92, tip=False), B(-.335, .390, 12), B(-.730, .350, 13, .9, balcony=False), B(-.265, .715, 14, .9),          # 第二排西
            B(.590, -.430, 15, 1.04), B(.665, -.040, 16), C(.600, .195, 17, .92, tip=False), (H, .425, -.830, .178, .136, .070, .096, g(-.45), dict(seed=18, balcony=False)), K(.800, .475, 19, .84), B(.900, -.290, 20, .9, balcony=False),          # 第二排东
            F(.930, .035, 'pale', 30), F(.985, .185, 'ochre', 40, .95, low=False), F(.930, .345, 'orange', 31, 1.05, lit=2), F(.975, .640, 'pale', 32, low=False), F(.845, .770, 'pale', 38, .95), F(.650, .830, 'ochre', 33, top='blue'), F(.400, .985, 'pale', 34, 1.12, low=False),          # 外沿的小方房，三三两两
            F(.110, .965, 'brick3', 35), F(-.050, .905, 'pale', 43, .92, low=False), F(-.500, .815, 'pale', 36, top='blue'), F(-.640, .655, 'ochre', 37, 1.08, low=False), F(-.930, .215, 'pale', 39, .95, low=False), F(-.955, .045, 'pale', 44, .85), (X, .885, -.580, .112, .080, .062, 0, e(-.45), dict(wall='pale', seed=41)), (X, .745, -.765, .108, .077, .060, 0, e(-.45), dict(wall='ochre', seed=42, low=False)),
            P(.415, -.585, 51), P(-.375, -.165, 53, 1), P(.448, .215, 54, 1), P(-.610, .215, 55), P(-.455, -.600, 56, 1)]                                     # 院里的小棚
def build(m):
    r = random.Random(5); w = lambda t: .150 - .045 * t; P = curve(S, 20); W = lambda t: w(t) * (.35 + .65 * min(1, t / .16))
    ribbon(m, r, 'pack', P, W, .010, wob=.16)                                                     # 压实的宽雪街
    for k, o, ww, wb in (('pack2', -.040, .030, .012), ('pack2', .012, .026, .014), ('pack2', .044, .020, .010), ('rut', -.030, .0090, .006), ('rut', -.012, .0090, .006), ('rut', .024, .0100, .007), ('rut', .042, .0085, .007), ('rut', .004, .0070, .022)):          # 长长的车辙，有深有浅、断断续续，有一道斜着穿过去
        t = r.uniform(0, .05)
        while t < .93: l = r.uniform(.14, .40); ph = r.uniform(0, 6); ribbon(m, r, k, P, ww, .0118 if k == 'pack2' else .0134, off=lambda u, o=o, ph=ph, wb=wb: o * (.55 + .45 * min(1, u / .16)) * (1 - .25 * u) + wb * math.sin(u * 9 + ph), wob=.35, t0=t, t1=min(t + l, .985), tip=.07); t += l + r.uniform(.0, .08)
    for i in range(3, len(P) - 4, 2):                                                                # 街边扫开的雪堆
        for q_ in (-1, 1):
            if r.random() < .62: u = i / (len(P) - 1); a, b = P[i], P[i + 1]; d = math.hypot(b[0] - a[0], b[1] - a[1]); o = q_ * (W(u) / 2 + r.uniform(.002, .014)); x, y = a[0] - (b[1] - a[1]) / d * o, a[1] + (b[0] - a[0]) / d * o; blot(m, r, 'berm', x, y, r.uniform(.022, .046), r.uniform(.009, .015), .012, math.atan2(b[1] - a[1], b[0] - a[0]))
    blot(m, r, 'berm', .268, .508, .235, .078, .009, -lean(.36)); blot(m, r, 'pack', .268, .510, .205, .060, .012, -lean(.36))                             # 尽头的空场
    for k, x, y, l, d, h, rs, a, q in layout():
        if k == 'heiwu': heiwu(m, x, y, l, d, h, rs, a, **q)
        elif k == 'hongwu': hongwu(m, x, y, l, d, h, rs, a, **q)
        else: xiaofang(m, x, y, l, d, h, a, **q)
        if k == 'heiwu': c, s = math.cos(a), math.sin(a); blot(m, r, 'path', x - c * (l * .5 + .050), y - s * (l * .5 + .050), d * .50, .042, .009, a - NS)
        elif k == 'hongwu': blot(m, r, 'path', x + math.sin(a) * (d * .5 + .045), y - math.cos(a) * (d * .5 + .045), l * .50, .036, .009, a)
        if k != 'xiaofang' and abs(x - sx(y)) > .3: e_ = -.06 - (l if k == 'heiwu' else d) * .5; q_ = 1 if x < sx(y) else -1; ribbon(m, r, 'path', curve([(x, y + e_), ((x + sx(y)) / 2, y + e_ - .03), (sx(y + e_) - q_ * .05, y + e_ + .01)], 8), .024, .0085, wob=.3, tip=.12)
    jintou(m, .280, .665, -lean(.36))
    shiqiang(m, [(.086, -.385), (.098, -.330), (.112, -.235)], 1, .080, .044); shiqiang(m, [(.112, -.235), (.215, -.255), (.40, -.275), (.445, -.36)], 2, .056)
    shiqiang(m, [(-.108, -.325), (-.30, -.280), (-.385, -.30), (-.42, -.42)], 3, .056); shiqiang(m, [(-.100, .055), (-.265, .070), (-.33, .15), (-.32, .24)], 4); shiqiang(m, [(.195, .045), (.40, .035), (.47, .06)], 5); shiqiang(m, [(-.76, -.21), (-.66, -.155), (-.47, -.130)], 6); shiqiang(m, [(.74, .09), (.80, .12), (.79, .30), (.70, .34)], 7); shiqiang(m, [(-.02, .315), (-.20, .315), (-.225, .43)], 8); shiqiang(m, [(.59, .29), (.62, .50), (.59, .62)], 9); shiqiang(m, [(.50, -.66), (.62, -.63), (.76, -.60)], 10); shiqiang(m, [(-.60, .46), (-.50, .52), (-.42, .60)], 11)
    for i, (x, y, a, l) in enumerate(((-.420, -.655, 1.5, .07), (.390, -.690, .1, .06), (-.325, .020, 1.5, .07), (.470, -.150, 1.5, .07), (-.200, .225, 1.3, .05), (.420, .110, .1, .06), (-.625, .030, 1.5, .06), (.395, .33, 1.4, .06), (.74, -.36, .2, .05), (-.460, .33, 1.4, .05))): chaidui(m, x, y, a, l, i)
    for i, (x, y, h, q) in enumerate(((-.455, -.175, .19, .052), (-.480, -.735, .15, .042), (-.250, .290, .17, .046), (.505, .000, .18, .050), (.405, .310, .15, .042), (-.610, .140, .18, .050), (-.215, .565, .16, .044), (.690, .640, .17, .046), (.790, -.150, .18, .050), (.545, .985, .16, .044), (-.085, .760, .17, .046), (-.835, .300, .16, .044), (.740, -.600, .16, .045), (-.390, .600, .15, .042), (-.690, -.190, .18, .050), (.860, .420, .15, .042), (-.600, .440, .15, .040), (-.395, .215, .14, .038), (.300, -.770, .16, .044), (-.84, .115, .14, .04), (1.030, .270, .14, .038), (-.555, .720, .15, .042), (.770, .885, .15, .042), (.250, .960, .15, .042))): song(m, x, y, h, q, i)
    for x, y in ((.092, -.70), (-.082, -.40), (.128, -.110), (.005, .285), (.305, .365)): ganzi(m, x, y)
    jieche(m, .035, -.60, 1.5); jieche(m, .185, .50, .4)

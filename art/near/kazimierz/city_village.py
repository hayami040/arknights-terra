"""茨沃涅克城外的村庄：十几栋陡橙瓦的石头房子沿一条反 S 的弯路排开，路边一条小溪，溪东一栋三层的大房子。
照 Avg_bg_31_g5_mini12_village_n.png（夜）和 _ref/村庄白天_5章117页.jpg（白天）搭。成品里半径 1 是 214 像素，3 像素约 0.014。

别处借房子：from city_village import house, MAT, NS
  house(m, x, y, w, d, h, a, lit=False, chimney=True, dormer=0)
  (x, y) 中心；w 是顺着屋脊的长，d 是进深，h 是墙高（到屋檐）；a 是屋脊方向：0 是东西向，NS（90 度）是南北向，加几度就是往西北偏。
  lit 亮的是朝南那面墙上的一扇窗；chimney 写 True 在屋脊的 +X 头，写 -1～1 的数就是在屋脊上的位置，False 没有。
  房子自己的坐标：X 顺着屋脊，-X 那头叫“前”；a=NS 时前山墙朝南，+Y 的坡朝西，-Y 的坡朝东。
  后面还有几个可不写的：z 地面高（默认 0），u 细部放大倍数（一座城半径 1 的像素越少，u 越大；滴水村 155 像素，写 1.35），
  wing 哪一侧伸出一段横翼（1 西 -1 东 0 没有），old 瓦有多旧（0 新 1 旧 2 很旧），sky 天窗几块，rise 屋顶高，side 阁楼窗、天窗开在哪面坡（1 西 -1 东，东坡是亮的），shed 哪一侧带单坡棚（1 西 -1 东 0 没有），seed 种子。"""
from citykit import *
MAT = {'tile': ('#a2582f', .95, 0), 'tile2': ('#8a4524', .95, 0), 'tile3': ('#b4652f', .95, 0), 'old': ('#8c5236', .95, 0), 'old2': ('#744330', .95, 0), 'ridge': ('#bd7a48', .9, 0),
       'wall': ('#8b8273', .9, 0), 'wall2': ('#7b7468', .9, 0), 'quoin': ('#9d9584', .85, 0), 'foot': ('#4c4a43', .95, 0), 'beam': ('#3a2a20', .85, 0), 'barge': ('#6b5642', .8, 0), 'plank': ('#5c4938', .85, 0),
       'chim': ('#6f695e', .9, 0), 'frame': ('#6a4e36', .8, 0), 'pane': ('#26302f', .25, 0), 'glass': ('#3c4c4e', .18, 0), 'curtain': ('#8d8a78', .9, .05), 'door': ('#46301f', .85, 0),
       'glow': ('#f0c878', .7, 1.15), 'dim': ('#c9a566', .7, .55), 'lamp': ('#f6d692', .7, 1.5), 'bulb': ('#f0c878', .7, 110),
       'road': ('#3a3c3c', .7, 0), 'road2': ('#323535', .6, 0), 'verge': ('#3b3c30', .95, 0), 'water': ('#0e1514', .12, 0), 'glint': ('#7d8f86', .3, .10), 'warm': ('#b8965a', .3, .30), 'rock': ('#a9a79b', .85, 0), 'bank': ('#6d6a60', .9, 0),
       'tree': ('#182220', .95, 0), 'tree2': ('#22302a', .95, 0), 'grass': ('#2b3322', .95, 0), 'soil': ('#322c20', 1, 0), 'crop': ('#3a4229', .95, 0), 'crop2': ('#343b27', .95, 0), 'post': ('#4a3b2e', .9, 0), 'car': ('#161b1b', .3, 0)}
NS = math.pi / 2

# ---------- 地面 ----------
GROUND = (                                                                       # 千分之一；从南（y=-1.2）到北、从西到东，每格 0.2。村子脚下的地形改了以后跑一次：art/r.sh art/near/kazimierz/_tmp_village/bake.py write
          (9, -23, -99, -94, -112, -106, -93, -128, -195, -115, -95, -83, -13),
          (9, -5, -51, -14, -13, -61, -145, -150, -177, -152, -78, 18, 43),
          (48, 7, 0, 12, 8, -11, -20, -117, -128, -84, -10, 25, 67),
          (56, 32, 7, -6, 0, 1, 4, 8, -16, 6, 9, 32, 82),
          (62, 35, 6, -17, -13, 6, -1, -1, 4, 17, 24, 26, 55),
          (45, 20, -2, -12, -11, -9, -3, 0, 6, 9, 10, 24, 57),
          (5, 7, -4, -15, -21, -19, -12, 0, 0, 6, 7, 19, 60),
          (-27, -18, -21, -32, -28, -28, -28, -14, -10, 1, 7, 18, 56),
          (-51, -45, -37, -42, -37, -47, -34, -24, -9, -7, -3, 20, 57),
          (-76, -72, -63, -63, -65, -59, -47, -34, -18, -14, -14, -14, -26),
          (-91, -102, -101, -90, -88, -74, -56, -42, -39, -34, -51, -86, -127),
          (-174, -137, -132, -125, -113, -102, -85, -62, -50, -52, -62, -76, -67),
          (-132, -249, -308, -187, -153, -138, -113, -73, -20, -51, -87, -68, -70))
def gz(x, y):
    """村子脚下的地有多高（以 z=0 为准）：路、溪、菜地贴着它铺，房子按它落"""
    u, v = min(max((x + 1.2) * 5, 0), 11.999), min(max((y + 1.2) * 5, 0), 11.999); i, j = int(u), int(v); f, g = u - i, v - j; G = GROUND
    return ((G[j][i] * (1 - f) + G[j][i + 1] * f) * (1 - g) + (G[j + 1][i] * (1 - f) + G[j + 1][i + 1] * f) * g) / 1000


# ---------- 小工具 ----------
def frame(x, y, a, z=0):
    ca, sa = math.cos(a), math.sin(a); return lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, z + Z)
def lbox(m, k, T, x0, x1, y0, y1, z0, z1):
    """房子自己坐标里的一个盒子"""
    m.add(k, [T(x0, y0, z0), T(x1, y0, z0), T(x1, y1, z0), T(x0, y1, z0), T(x0, y0, z1), T(x1, y0, z1), T(x1, y1, z1), T(x0, y1, z1)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)])
def slabq(m, k, a, b, c, d, t, ke=None):
    """一块有厚度的斜板：上表面四角 a b c d（逆时针），往下厚 t；ke 是侧边的材质"""
    lo = [(p[0], p[1], p[2] - t) for p in (a, b, c, d)]; m.add(k, [a, b, c, d], [(0, 1, 2, 3)]); m.add(ke or k, [a, b, c, d] + lo, [(1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4), (7, 6, 5, 4)])
def window(m, T, face, at, z, w, h, k='pane', out=.004, bar=True):
    """face：'x-' 'x+' 是前后山墙，'y+' 'y-' 是两侧；at=(离中心多远的那面墙, 沿墙的位置)"""
    off, s = at; sg = 1 if face[1] == '+' else -1
    def bx(kk, w_, z0, z1, o0, o1): a0, a1 = sorted((sg * (off + o0), sg * (off + o1))); lbox(m, kk, T, *((a0, a1, s - w_ / 2, s + w_ / 2) if face[0] == 'x' else (s - w_ / 2, s + w_ / 2, a0, a1)), z0, z1)
    e = .0045; bx('frame', w + 2 * e, z - e, z + h + e, -.004, out); bx(k, w, z, z + h, 0, out + .0015)
    if bar and w > .02: bx('frame', .003 if k == 'pane' else .0045, z, z + h, 0, out + .0025); k != 'pane' and bx('frame', w, z + h * .60, z + h * .60 + .0035, 0, out + .0025)
def blob(m, k, r, x, y, z, s, flat=1., rough=.22):
    """一团叶子或一块石头：八面体细分一次，点推歪一点"""
    P = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]; F = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]; mid = {}; V = list(P)
    def mp(i, j):
        q = (min(i, j), max(i, j))
        if q not in mid: a = [(P[i][n] + P[j][n]) / 2 for n in range(3)]; l = math.sqrt(sum(c * c for c in a)); V.append(tuple(c / l for c in a)); mid[q] = len(V) - 1
        return mid[q]
    G = []
    for a, b, c in F: ab, bc, ca = mp(a, b), mp(b, c), mp(c, a); G += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
    t = r.random() * 6.28; ct, st = math.cos(t), math.sin(t); O = []
    for X, Y, Z in V: j = s * (1 + r.uniform(-rough, rough)); O.append((x + (X * ct - Y * st) * j, y + (X * st + Y * ct) * j, z + Z * j * flat))
    m.add(k, O, G)


# ---------- 房子 ----------
def roof2(m, r, T, x0, x1, d, h, rise, u, tiles, over=.013, t=.010, kick=0., brk=1.):
    """陡的双坡顶：上段很陡，檐口那一段略往外翘；瓦按一条条竖着分，颜色有新有旧。返回坡面高度函数"""
    yb, zb, ye = d / 2 * brk, h + rise * kick, d / 2 + over * u; ze = zb - (ye - yb) * (.85 if brk > .99 else .72) * rise / (d / 2); n = max(3, round((x1 - x0) / (.021 * u))); zt = h + rise
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; k = r.choice(tiles)
        for s in (1, -1):
            c = r.uniform(.25, .75) if r.random() < .55 else 0; yc, zc = yb * c, zt + (zb - zt) * c                 # 有的竖条上半截新、下半截旧
            q = [T(a, s * ye, ze), T(b, s * ye, ze), T(b, s * yb, zb), T(a, s * yb, zb)]; m.add(k, q, [(1, 0, 3, 2)] if s > 0 else [(0, 1, 2, 3)]); L = [(yb, zb, yc, zc, k)] + ([(yc, zc, 0, zt, r.choice(tiles))] if c else [])
            for y0, z0, y1, z1, kk in L: q = [T(a, s * y0, z0), T(b, s * y0, z0), T(b, s * y1, z1), T(a, s * y1, z1)]; m.add(kk, q, [(1, 0, 3, 2)] if s > 0 else [(0, 1, 2, 3)])
    for s in (1, -1):                                                          # 檐口、山墙两头的封边板，和朝下的底面
        p = [(s * ye, ze), (s * yb, zb), (0, zt)]
        for X in (x0, x1):
            v = [T(X, y, z) for y, z in p] + [T(X, y, z - t * u * 1.25) for y, z in p]; o = [(0, 1, 4, 3), (1, 2, 5, 4)]; m.add('barge', v, [q[::-1] for q in o] if (s > 0) == (X == x1) else o)
            w = .009 * u * (1 if X == x0 else -1); v = [T(X, y, z + .002 * u) for y, z in p] + [T(X + w, y, z + .002 * u) for y, z in p]; o = [(0, 1, 4, 3), (1, 2, 5, 4)]; m.add('barge', v, o + [q[::-1] for q in o])
        v = [T(X, y, z) for X in (x0, x1) for y, z in ((s * ye, ze), (s * ye, ze - t * u))]; m.add('barge', v, [(0, 2, 3, 1), (1, 3, 2, 0)]); v = [T(X, y, z - t * u) for X in (x0, x1) for y, z in p]; m.add('beam', v, [(0, 3, 4, 1), (1, 4, 5, 2), (1, 4, 3, 0), (2, 5, 4, 1)])
    lbox(m, 'ridge', T, x0, x1, -.0055 * u, .0055 * u, zt - .006 * u, zt + .005 * u)
    return lambda y: ze + (zb - ze) * (ye - abs(y)) / (ye - yb) if abs(y) > yb else zb + (zt - zb) * (yb - abs(y)) / yb
def gablewall(m, k, T, x0, x1, d, h, rise, z0=-.3, kick=.0, brk=.995, t=.008):
    """石墙连两头的山尖"""
    y, yb = d / 2, d / 2 * brk; P = [(-y, z0), (y, z0), (y, h), (yb, h + rise * kick - t), (0, h + rise - t), (-yb, h + rise * kick - t), (-y, h)]; n = len(P); v = [T(x0, a, b) for a, b in P] + [T(x1, a, b) for a, b in P]; m.add(k, v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
def stack(m, T, X, Y, top, u=1., w=.024, l=.030, z0=0.):
    """石烟囱，顶上一圈压檐"""
    w, l = w * u, l * u; lbox(m, 'chim', T, X - l / 2, X + l / 2, Y - w / 2, Y + w / 2, z0, top); lbox(m, 'quoin', T, X - l * .62, X + l * .62, Y - w * .66, Y + w * .66, top - .009 * u, top - .002 * u); lbox(m, 'foot', T, X - l * .30, X + l * .30, Y - w * .28, Y + w * .28, top - .002 * u, top + .004 * u)
def dormers(m, r, T, w, d, h, rise, roofz, n, side, u, tiles, lit=False):
    """坡上的小阁楼窗：小山墙朝外，自己有一个小双坡顶"""
    ww, hh = .034 * u, .026 * u; yf = d / 2 * .70; z = roofz(yf) - .004 * u; top = min(z + hh + .026 * u, h + rise - .004)
    for i in range(n):
        X = (i - (n - 1) / 2) * min(.062 * u, w * .8 / n) + (.0 if n > 1 else .012 * u); s = side; a, b = X - ww / 2, X + ww / 2; ys = (s * yf, 0.); c = z + hh; v = [T(x, y, q) for y in ys for x, q in ((a, z), (b, z), (b, c), (X, top - .004 * u), (a, c))]; f = [(0, 1, 2, 3, 4), (5, 6, 1, 0), (6, 7, 2, 1), (0, 4, 9, 5)]; m.add('plank', v, f + [q[::-1] for q in f])
        o = .006 * u; y0 = s * (yf + .010 * u)
        for q in (1, -1): E, R = (X + q * (ww / 2 + o), c - .005 * u), (X, top); slabq(m, r.choice(tiles), *([T(E[0], y0, E[1]), T(E[0], 0, E[1]), T(R[0], 0, R[1]), T(R[0], y0, R[1])] if q * s < 0 else [T(E[0], 0, E[1]), T(E[0], y0, E[1]), T(R[0], y0, R[1]), T(R[0], 0, R[1])]), .006 * u, 'barge')
        lbox(m, 'ridge', T, X - .0045 * u, X + .0045 * u, *sorted((y0, s * d * .12)), top - .004 * u, top + .003 * u); window(m, T, 'y+' if s > 0 else 'y-', (yf, X), z + .006 * u, ww * .56, hh * .80, 'glow' if lit and i == 0 else 'pane', bar=False)
def boxdormer(m, r, T, X, d, h, rise, roofz, side, u, tiles, ww=.036, hh=.038):
    """坡上的单坡阁楼窗：顶面缓缓往外斜，两侧是木板"""
    s, ww, hh = side, ww * u, hh * u; S = rise / (d / 2); yf = d / 2 * .74; z = roofz(yf); c = z + hh; k = .20; y1 = max(.004, (h + rise - c - k * yf) / (S - k)); z1 = c + k * (yf - y1); a, b = X - ww / 2, X + ww / 2
    for x in (a, b): v = [T(x, s * yf, z - .004), T(x, s * yf, c), T(x, s * y1, z1)]; m.add('barge', v, [(0, 1, 2), (2, 1, 0)])
    v = [T(a, s * yf, z - .004), T(b, s * yf, z - .004), T(b, s * yf, c), T(a, s * yf, c)]; m.add('plank', v, [(0, 1, 2, 3), (3, 2, 1, 0)]); o = .006 * u; ye = yf + .011 * u; ze = c - k * .011 * u; n = 1
    for i in range(n): A, B = a - o + (ww + 2 * o) * i / n, a - o + (ww + 2 * o) * (i + 1) / n; P = [T(A, s * ye, ze + .005 * u), T(B, s * ye, ze + .005 * u), T(B, s * y1, z1 + .005 * u), T(A, s * y1, z1 + .005 * u)]; slabq(m, r.choice(tiles), *(P if s < 0 else [P[1], P[0], P[3], P[2]]), .006 * u, 'barge')
    window(m, T, 'y+' if s > 0 else 'y-', (yf, X), z + .008 * u, ww * .62, hh * .62, bar=False)
def skylights(m, T, w, d, roofz, n, side, u, at=0.):
    """平躺在坡上的天窗"""
    y0, y1 = d / 2 * .60, d / 2 * .28; ww = .030 * u
    for i in range(n):
        X = at + (i - (n - 1) / 2) * .038 * u; q = lambda e, dz: [T(X - ww / 2 - e, side * (y0 + e * .5), roofz(y0 + e * .5) + dz), T(X + ww / 2 + e, side * (y0 + e * .5), roofz(y0 + e * .5) + dz), T(X + ww / 2 + e, side * (y1 - e * .5), roofz(y1 - e * .5) + dz), T(X - ww / 2 - e, side * (y1 - e * .5), roofz(y1 - e * .5) + dz)]
        for k, e, dz in (('beam', .004 * u, .003 * u), ('glass', 0, .0045 * u)): v = q(e, dz); m.add(k, v, [(1, 0, 3, 2)] if side > 0 else [(0, 1, 2, 3)])
def leanto(m, r, T, x0, x1, y0, dep, hi, lo, u, tiles, side, open_=True, over=.010):
    """贴在长边上的单坡棚：side 哪一侧；open_ 时下面是柱子，不然是木板墙"""
    s = side; ye = y0 + dep + over * u; n = max(2, round((x1 - x0) / (.022 * u)))
    for i in range(n): a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; P = [T(a, s * ye, lo), T(b, s * ye, lo), T(b, s * y0, hi), T(a, s * y0, hi)]; slabq(m, r.choice(tiles), *(P if s < 0 else [P[1], P[0], P[3], P[2]]), .008 * u, 'barge')
    if open_:
        for X in (x0 + .010 * u, (x0 + x1) / 2, x1 - .010 * u): lbox(m, 'post', T, X - .005 * u, X + .005 * u, s * (y0 + dep) - .005 * u, s * (y0 + dep) + .005 * u, -.2, lo)
    else: ya, yb = sorted((s * y0, s * (y0 + dep))); lbox(m, 'plank', T, x0 + .006, x1 - .006, ya, yb, -.2, lo - .002)
def house(m, x, y, w, d, h, a, lit=False, chimney=True, dormer=0, z=0., u=1., old=0, sky=0, rise=None, side=-1, shed=0, wing=0, seed=None, wall=None, door=True):
    r = random.Random(seed if seed is not None else round(x * 977 + y * 1301 + w * 311) & 0xffff); T = frame(x, y, a, z); rise = rise or d * .74; tiles = (['tile', 'tile', 'tile2', 'tile3'], ['tile2', 'tile', 'old', 'tile2'], ['old', 'old2', 'old', 'tile2'])[old]; ox = .015 * u; W, D = w / 2, d / 2; wk = wall or r.choice(('wall', 'wall2'))
    gablewall(m, wk, T, -W, W, d, h, rise); lbox(m, 'foot', T, -W - .004, W + .004, -D - .004, D + .004, -.3, .010 * u); rz = roof2(m, r, T, -W - ox, W + ox, d, h, rise, u, tiles)
    for X in (-W, W):                                                         # 墙角的木柱、山墙上的横梁：影子里的墙靠它们分层
        for Y in (-D, D): lbox(m, 'beam', T, X - .005 * u, X + .005 * u, Y - .005 * u, Y + .005 * u, -.05, h - .014 * u)
        lbox(m, 'beam', T, X - .004 * u, X + .004 * u, -D * .92, D * .92, h - .008 * u, h + .001 * u)
    ws, hs = .021 * u, .023 * u; zt = h * .36                                  # 山墙：下面两扇（或一门一窗），山尖里一扇小的
    q = r.random() < .5
    for f in ('x-', 'x+'):
        for i, s in enumerate((-.27, .27)):
            if door and f == 'x-' and (i == 1) == q: window(m, T, f, (W, s * d), 0, .018 * u, h * .68, 'door', bar=False); X0 = -W - .015 * u; slabq(m, 'old', T(X0, s * d + .013 * u, h * .70), T(X0, s * d - .013 * u, h * .70), T(-W, s * d - .013 * u, h * .82), T(-W, s * d + .013 * u, h * .82), .004 * u, 'barge')
            else: window(m, T, f, (W, s * d), zt, ws, hs, 'glow' if lit and f == 'x-' and abs(math.cos(a)) < .7 else 'pane')
        window(m, T, f, (W, 0), h + rise * .26, ws * .70, hs * .74, bar=False)
    k = max(1, int(w / (.075 * u))); sf = None if abs(math.cos(a)) < .7 else 'y-' if math.cos(a) > 0 else 'y+'                                            # 长边：一排窗
    for s in ('y+', 'y-'):
        for i in range(k):
            if shed and (s == 'y+') == (shed > 0) or wing and (s == 'y+') == (wing > 0) and i >= k / 2: continue
            X = -W + w * (i + .5) / k; front = s == sf
            if front and door and k > 1 and i == k - 1: window(m, T, s, (D, X), 0, .018 * u, h * .72, 'door', bar=False)
            else: window(m, T, s, (D, X), .010 * u if front else zt - .004, ws, hs * .9, 'glow' if lit and front and i == 0 else 'pane')
    if wing:                                                                  # 横翼：从一侧伸出一段，屋脊和主屋垂直、低一点
        g = 1 if wing > 0 else -1; wd, e, wh = min(d * .86, w * .52), D + .052 * u, h * .94; T2 = frame(*T(W * .34, 0, 0)[:2], a + g * NS, z); gablewall(m, wk, T2, D * .4, e, wd, wh, wd * .74); roof2(m, r, T2, D * .30, e + ox, wd, wh, wd * .74, u, tiles); window(m, T2, 'x+', (e, -.24 * wd), zt, ws, hs); window(m, T2, 'x+', (e, .24 * wd), zt, ws, hs); window(m, T2, 'x+', (e, 0), wh + wd * .20, ws * .7, hs * .74, bar=False)
        for Y in (-wd / 2, wd / 2): lbox(m, 'beam', T2, e - .005 * u, e + .005 * u, Y - .005 * u, Y + .005 * u, -.05, wh - .014 * u)
        lbox(m, 'beam', T2, e - .004 * u, e + .004 * u, -wd * .46, wd * .46, wh - .008 * u, wh + .001 * u); lbox(m, 'foot', T2, D, e + .004, -wd / 2 - .004, wd / 2 + .004, -.3, .010 * u)
    if chimney: stack(m, T, W * .74 * (1 if chimney is True else chimney), .0, h + rise + .030 * u, u)
    if dormer and abs(math.cos(a)) > .7: dormers(m, r, T, w, d, h, rise, rz, dormer, side, u, tiles)          # 屋脊东西向：小山墙朝着我们，用双坡的
    elif dormer:
        for i in range(dormer): boxdormer(m, r, T, (i - (dormer - 1) / 2) * .066 * u - .01 * u, d, h, rise, rz, side, u, tiles)
    if sky: skylights(m, T, w, d, rz, sky, side if sky and abs(math.cos(a)) < .7 else -1, u, -.018 * u)
    if shed: leanto(m, r, T, -W * .95, W * .35, D, .050 * u, h - .004, h * .66, u, tiles, 1 if shed > 0 else -1, open_=r.random() < .6)
    return T, rz


# ---------- 三栋有名有姓的 ----------
def bighouse(m, x, y, a, z=0.):
    """溪东那栋三层的：屋顶从三层一直压到二层，前山墙的尖上骑着烟囱；二层两扇大窗，山尖里一排三扇小窗；门前一座双坡木门廊，廊下亮灯；东边带一间单坡的木屋"""
    r = random.Random(5); T = frame(x, y, a, z); w, d, h, rise = .240, .180, .128, .134; W, D = w / 2, d / 2; tiles = ['tile', 'tile2', 'tile', 'tile3']
    gablewall(m, 'wall', T, -W, W, d, h, rise, kick=.28, brk=.74); lbox(m, 'foot', T, -W - .005, W + .005, -D - .005, D + .005, -.3, .012); rz = roof2(m, r, T, -W - .026, W + .018, d, h, rise, 1.1, tiles, over=.026, t=.013, kick=.28, brk=.74)
    for X in (-W, W):
        for Y in (-D, D): lbox(m, 'beam', T, X - .006, X + .006, Y - .006, Y + .006, -.05, h - .016)
        for zz in (.066, h + .002): lbox(m, 'barge' if X < 0 else 'beam', T, X - .005, X + .005, -D, D, zz - .0045, zz + .0045)
    for s in (-.24, .24): window(m, T, 'x-', (W, s * d), .080, .040, .036, 'glow' if s > 0 else 'dim'); lbox(m, 'grass', T, -W - .012, -W, s * d - .022, s * d + .022, .070, .078)
    for s in (-.20, 0, .20): window(m, T, 'x-', (W, s * d), h + .016, .014, .024, bar=False)
    for s in ('y+', 'y-'):
        for X in (-.07, 0, .07): window(m, T, s, (D, X), .084, .022, .028); window(m, T, s, (D, X), .022, .022, .028)
    stack(m, T, -W + .012, 0, h + rise + .036, 1.25, z0=h + rise * .5); stack(m, T, W * .62, 0, h + rise + .026, 1.)
    boxdormer(m, r, T, .012, d, h, rise, rz, -1, 1., ['tile3', 'tile3'], .046, .046)
    # 门廊：一座矮的双坡木顶，四根柱子，偏在西半边
    c, pw, dep = .030, .108, .066; X0, X1 = -W - dep, -W; Tp = frame(*T(0, c, 0)[:2], a, z); roof2(m, r, Tp, X0 - .010, X1, pw, .050, .040, 1., tiles, over=.012, kick=.30)
    for X in (X0 + .004, X1 - .012):
        for Y in (-pw / 2 + .004, pw / 2 - .004): lbox(m, 'post', Tp, X - .006, X + .006, Y - .006, Y + .006, -.2, .050)
    lbox(m, 'post', Tp, X0, X0 + .008, -pw / 2, pw / 2, .046, .054); lbox(m, 'bank', Tp, X0 - .012, X1, -pw / 2 - .008, pw / 2 + .008, -.2, .008)
    lbox(m, 'quoin', Tp, -W - .003, -W + .002, -pw * .44, pw * .44, .010, .052); window(m, Tp, 'x-', (W, -.010), .010, .022, .036, 'glow', out=.006, bar=False); bulb(m, Tp, X0 + .030, 0, .046, .020, 90)
    # 东边的单坡木屋
    leanto(m, r, T, -W * .92, W * .25, D, .070, .070, .044, 1., tiles, -1, open_=False); window(m, T, 'y-', (D + .070, -.03), .014, .024, .022); window(m, T, 'x-', (W * .92 - .006, -D - .036), .012, .026, .024); return T
def lefthouse(m, x, y, a, z=0.):
    """路西那栋长的（官方图左边）：大坡朝着路，坡上并排两块天窗，脊的东头一根烟囱；西头一间矮棚，棚口停着一辆黑车"""
    T, rz = house(m, x, y, .205, .130, .062, a, rise=.092, chimney=False, z=z, sky=2, side=-1, seed=3, wall='wall', door=False); stack(m, T, .062, 0, .062 + .092 + .034, 1.15); W, D = .1025, .065; r = random.Random(8)
    for X in (-.005, .042): window(m, T, 'y-', (D, X), .016, .032, .030, 'curtain')
    X0, X1 = -W - .082, -W; Tp = frame(*T(0, .010, 0)[:2], a, z); P = [Tp(X0 - .008, -.050, .030), Tp(X1, -.050, .046), Tp(X1, .040, .046), Tp(X0 - .008, .040, .030)]; slabq(m, 'old', *P, .008, 'barge')
    for Y in (-.044, .034): lbox(m, 'post', Tp, X0, X0 + .010, Y - .005, Y + .005, -.2, .030)
    lbox(m, 'car', Tp, X0 + .014, X1 - .004, -.066, -.030, .005, .019); lbox(m, 'car', Tp, X0 + .028, X1 - .006, -.063, -.033, .019, .031); return T
def farhouse(m, x, y, a, z=0.):
    """路拐弯处那栋（官方图中间）：大坡朝路，坡上并排两个阁楼窗，脊的西头一根烟囱，西边接一段矮的敞棚"""
    T, rz = house(m, x, y, .160, .118, .056, a, z=z, dormer=2, side=-1, seed=12, wall='wall', chimney=-1); r = random.Random(4); W = .080; X0, X1 = -W - .105, -W; Tp = frame(*T(0, .006, 0)[:2], a, z); roof2(m, r, Tp, X0, X1, .084, .036, .044, 1., ['tile2', 'old', 'tile'], over=.010)
    for X in (X0 + .012, (X0 + X1) / 2):
        for Y in (-.037, .037): lbox(m, 'post', Tp, X - .005, X + .005, Y - .005, Y + .005, -.2, .036)
    lbox(m, 'plank', Tp, X0 + .02, X1, .030, .038, -.2, .034); return T
def shack(m, x, y, w, d, h, a, z=0.):
    """木板小棚：放柴放工具的，屋顶旧，比房子小一半"""
    T = frame(x, y, a, z); r = random.Random(round(x * 700 + y * 300) & 0xffff); gablewall(m, 'plank', T, -w / 2, w / 2, d, h, d * .62, -.2); roof2(m, r, T, -w / 2 - .007, w / 2 + .007, d, h, d * .62, .72, ['old', 'old2', 'old2']); lbox(m, 'beam', T, -w / 2 - .003, -w / 2, -d * .22, d * .22, 0, h * .8)
def path(m, r, p, q, w=.016):
    """从路边到门口的一条土路，窄、断断续续"""
    l = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(2, round(l / .020)); nx, ny = -(q[1] - p[1]) / l, (q[0] - p[0]) / l; b = r.uniform(-.02, .02); R = []
    for i in range(n + 1): t = i / n; c = b * math.sin(t * 3.14); W = w / 2 * r.uniform(.7, 1.2); R.append([(p[0] + (q[0] - p[0]) * t + nx * (c + s * W), p[1] + (q[1] - p[1]) * t + ny * (c + s * W)) for s in (1, -1)])
    for A, B in zip(R, R[1:]): m.add('verge', [(X, Y, gz(X, Y) + .010) for X, Y in (A[1], B[1], B[0], A[0])], [(0, 1, 2, 3)])


# ---------- 路、溪、树、杆 ----------
def spline(P, n=14):
    """过每个点的平滑曲线"""
    Q = [P[0]] + P + [P[-1]]; o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o + [P[-1]]
def resample(L, s):
    o = [L[0]]; left = s
    for p, q in zip(L, L[1:]):
        l = math.hypot(q[0] - p[0], q[1] - p[1]); t = left
        while t <= l: o.append((p[0] + (q[0] - p[0]) * t / l, p[1] + (q[1] - p[1]) * t / l)); t += s
        left = t - l
    return o
def normals(L):
    o = []
    for i in range(len(L)): p, q = L[max(i - 1, 0)], L[min(i + 1, len(L) - 1)]; l = math.hypot(q[0] - p[0], q[1] - p[1]) or 1; o.append((-(q[1] - p[1]) / l, (q[0] - p[0]) / l))
    return o
def ribbon(m, L, half, z, pick, side=.05):
    """沿线铺一条带子：half(i) 返回左右各多宽，pick(i, j) 返回这一格的材质（None 不铺）；横着分三格"""
    N = normals(L); R = []
    for i, (p, n) in enumerate(zip(L, N)): a, b = half(i); R.append([(p[0] + n[0] * t, p[1] + n[1] * t) for t in (a, a * .35, -b * .35, -b)])
    for i in range(len(L) - 1):
        for j in range(3):
            k = pick(i, j)
            if not k: continue
            q = [R[i][j + 1], R[i + 1][j + 1], R[i + 1][j], R[i][j]]; m.add(k, [(x, y, gz(x, y) + z) for x, y in q], [(0, 1, 2, 3)])
        for j, o in ((0, 1), (3, 0)): p, q = R[i][j], R[i + 1][j]; v = [(p[0], p[1], gz(*p) + z), (q[0], q[1], gz(*q) + z), (q[0], q[1], gz(*q) - side), (p[0], p[1], gz(*p) - side)]; pick(i, 1) and m.add(pick(i, 1), v, [(0, 1, 2, 3)] if o else [(3, 2, 1, 0)])
def tree(m, r, x, y, s, k='tree'):
    """一丛圆冠的阔叶树：三四个大小不一的圆冠挤在一起，贴着地长，外面满是小叶团"""
    z = gz(x, y); a0 = r.uniform(0, 6.28); C = [(0, 0, 1.)] + [(math.cos(a0 + i * 2.2) * s * r.uniform(.75, 1.05), math.sin(a0 + i * 2.2) * s * r.uniform(.7, 1.0), r.uniform(.60, .82)) for i in range(r.choice((2, 3)))]
    for cx, cy, q in C:
        q *= s; X, Y = x + cx, y + cy; m.prism('beam', poly(5, q * .13, 0, X, Y), z - .2, z + q * .8, .8); blob(m, k, r, X, Y, z + q * .84, q * .80, .86, .10)
        for _ in range(52): t, e = r.uniform(0, 6.28), math.asin(r.uniform(-.55, 1)); l = q * .84 * math.cos(e); blob(m, r.choice((k, 'tree2', 'tree2')), r, X + l * math.cos(t), Y + l * math.sin(t), z + q * .84 + q * .74 * math.sin(e), q * r.uniform(.13, .26), .8, .28)
def bush(m, r, x, y, s, k='tree2'):
    for _ in range(4): a, q = r.uniform(0, 6.28), r.uniform(0, .8) * s; blob(m, k, r, x + q * math.cos(a), y + q * math.sin(a), gz(x, y) + s * .35, s * r.uniform(.5, .8))
def bulb(m, T, X, Y, z, s, power=0):
    """朝下的一小片很亮的光，上面有罩子挡着，镜头看不见它，只看得见它照亮的地和墙"""
    m.add('bulb', [T(X - s / 2, Y - s / 2, z), T(X + s / 2, Y - s / 2, z), T(X + s / 2, Y + s / 2, z), T(X - s / 2, Y + s / 2, z)], [(3, 2, 1, 0)])
def lamp(m, x, y, a):
    """木杆路灯：灯头伸向 a 那一边，灯下的地真的被照亮"""
    z = gz(x, y); T = frame(x, y, a, z); lbox(m, 'post', T, -.006, .006, -.006, .006, -.2, .125); lbox(m, 'post', T, 0, .046, -.004, .004, .114, .120); lbox(m, 'lamp', T, .032, .050, -.009, .009, .104, .114); bulb(m, T, .041, 0, .1035, .018)
def pole(m, x, y, a):
    z = gz(x, y); T = frame(x, y, a, z); lbox(m, 'post', T, -.006, .006, -.006, .006, -.2, .185); lbox(m, 'post', T, -.004, .004, -.030, .030, .160, .168); lbox(m, 'post', T, -.004, .004, -.020, .020, .142, .149)
def fence(m, P, h=.026):
    for p, q in zip(P, P[1:]):
        l = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, round(l / .036)); a = math.atan2(q[1] - p[1], q[0] - p[0])
        for i in range(n + 1): t = i / n; X, Y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; m.box('post', X, Y, gz(X, Y) - .1, .010, .010, .1 + h, a)
        for f in (.45, .88): m.beam('barge', (*p, gz(*p) + h * f), (*q, gz(*q) + h * f), .006, .006)
def field(m, r, x, y, a, w, n, sp=.024):
    """条状菜地：松过的土上一垄垄小菜团，贴着地势，两头参差"""
    T = frame(x, y, a); D = .022; e = [(-w * r.uniform(.40, .54), w * r.uniform(.40, .54)) for _ in range(n)]
    for i in range(n):
        Y = (i - (n - 1) / 2) * sp; X, q = e[i]; k = r.choice(('crop', 'crop2', 'crop')); g = r.uniform(.0065, .0085)
        while X < q:
            P = [T(X, Y - sp / 2, 0), T(X + D, Y - sp / 2, 0), T(X + D, Y + sp / 2, 0), T(X, Y + sp / 2, 0)]; m.add('soil', [(u, v, gz(u, v) + .005) for u, v, _ in P], [(0, 1, 2, 3)])
            for f in (.5,):
                if r.random() < .92: u, v, _ = T(X + D * f + r.uniform(-.002, .002), Y + r.uniform(-.002, .002), 0); blob(m, k, r, u, v, gz(u, v) + .007, g * r.uniform(.85, 1.35), .8)
            X += D


ROAD = [(-.95, -.60), (-.72, -.53), (-.45, -.42), (-.24, -.27), (-.08, -.10), (.02, .07), (.10, .22), (.27, .34), (.50, .42), (.74, .47), (.95, .50)]
BROOK = [(.42, .26), (.30, .15), (.18, .02), (.09, -.13), (-.02, -.27), (-.15, -.38), (-.30, -.50)]
def build(m):
    r = random.Random(21); road = resample(spline(ROAD), .022); brook = resample(spline(BROOK), .020)
    near = lambda p, L: min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in L)
    # 路：灰石色，边上时宽时窄，颜色一块块深浅不同
    e = [[.030 + .005 * math.sin(i * .37 + s) + r.uniform(-.005, .005) for i in range(len(road))] for s in (0, 2)]; tone = [[r.random() for _ in range(3)] for _ in road]
    nr = len(road); en = lambda i: min(i, nr - 2 - i); fr = lambda i: min(1, .45 + i / 11, .45 + (nr - 1 - i) / 11); ribbon(m, road, lambda i: (e[0][i] * fr(i), e[1][i] * fr(i)), .0085, lambda i, j: None if en(i) < 5 and tone[i][j] < (.75 if j != 1 else .45) - en(i) * .12 else 'verge' if (j != 1 or en(i) < 4) and tone[i][j] < .24 + max(0, 5 - en(i)) * .15 else 'road2' if tone[i // 2][j] < .45 else 'road')
    # 溪：近黑的水，两头收窄；中段一道石头护岸、一堆白石头，水面几道反光
    nb = len(brook); f = lambda i: min(1, i / 6, (nb - 1 - i) / 7) ** .6; ew = [[(.029 + r.uniform(-.004, .005)) * f(i) + .002 for i in range(nb)] for _ in (0, 1)]; ribbon(m, brook, lambda i: (ew[0][i], ew[1][i]), .011, lambda i, j: 'water'); N = normals(brook); on = lambda i, s: (brook[i][0] + N[i][0] * s * .028, brook[i][1] + N[i][1] * s * .028)
    for _ in range(34):                                                        # 溪边的草一丛一丛，盖住水边；中间留空
        i, s = r.randrange(1, nb - 1), r.choice((1, -1, -1))
        if s > 0 and 8 < i < 30: continue
        c = r.randint(3, 7)
        for _ in range(c): j = min(max(i + r.randint(-1, 1), 0), nb - 1); X, Y = on(j, s * (f(j) + r.uniform(-.12, .55))); X += r.uniform(-.008, .008); blob(m, r.choice(('grass', 'grass', 'tree2')), r, X, Y, gz(X, Y) + .003, r.uniform(.005, .012), .75)
    for i in range(9, 29): A, B = on(i, 1.32), on(i + 1, 1.32); m.beam('bank', (*A, gz(*A) - .1), (*B, gz(*B) - .1), .015, .124 + r.uniform(-.002, .002))
    for i, s, k in ((14, .45, .017), (15, -.35, .021), (16, .35, .017), (16, -1.0, .015), (17, .9, .014), (13, -.8, .014), (17, -.1, .013), (22, -.7, .012), (24, -.95, .010)): X, Y = on(i, s); blob(m, 'rock', r, X, Y, gz(X, Y) + .012, k, .75)
    for c, sp, k, n in ((17, 1.6, 'glint', 9), (20, 1.8, 'warm', 8), (20, 2.5, 'glint', 5), (27, 1.5, 'glint', 3), (11, 1.2, 'glint', 3)):          # 反光是一小撮横着的碎光，集中在石头下面和门廊跟前；顺着水流排会像车道线
        for _ in range(n): i = min(max(round(r.gauss(c, sp)), 1), nb - 2); X, Y = on(i, r.uniform(-.75, .75)); l = r.uniform(.004, .011); w = r.uniform(.0025, .0045); m.add(k, [(u, v, gz(u, v) + .0116) for u, v in ((X - l, Y - w * .3), (X, Y - w), (X + l, Y - w * .1), (X + l * .6, Y + w * .8), (X - l * .5, Y + w))], [(0, 1, 2, 3, 4)])
    # 房子。屋脊只有两套方向：一套正南北，一套偏西北 14 度；朝路的两栋大坡房和它们垂直
    A, B, E = NS, NS + math.radians(14), math.radians(20); G = lambda fn, x, y, *q, **k: fn(m, x, y, *q, z=gz(x, y), **k)
    G(bighouse, .340, -.055, B); G(lefthouse, -.330, -.080, E); G(farhouse, .015, .380, B - NS)
    for x, y, w, d, h, a, k in ((-.860, -.385, .135, .104, .050, B, dict(old=1, chimney=.2)), (-.640, -.280, .165, .116, .054, B, dict(wing=-1, lit=True, seed=6)), (-.700, -.745, .160, .114, .054, B, dict(shed=1)),
                                (-.145, .130, .145, .108, .052, B, dict(old=1, sky=1)), (-.520, .140, .225, .124, .056, B, dict(old=2, chimney=False, wall='plank')), (-.270, .430, .155, .112, .054, A, dict(old=1, chimney=-.7)),
                                (.235, .520, .165, .116, .054, A, dict(sky=2, side=-1)), (.415, .610, .130, .100, .048, A, dict(old=2, chimney=.1)), (.690, .620, .175, .118, .055, B, dict(wing=-1, old=1)),
                                (.590, .210, .165, .116, .055, B, dict(dormer=1)), (.860, .315, .140, .106, .050, A, dict(old=1, chimney=-.5)), (.640, -.150, .150, .110, .052, A, dict(old=2, shed=1)), (.270, -.420, .175, .120, .056, A, dict(wing=-1)), (-.030, -.530, .160, .114, .054, B, dict(old=1, shed=-1, chimney=-.75))): G(house, x, y, w, d, h, a, **k)
    for x, y, w, d, h, a in ((-.555, -.060, .070, .050, .034, B), (.450, -.330, .080, .052, .036, A), (.790, .690, .060, .046, .032, B), (-.545, -.715, .070, .050, .032, B), (-.390, .330, .075, .050, .034, A)): w and G(shack, x, y, w, d, h, a)
    for p, q in (((-.650, -.500), (-.675, -.370)), ((-.880, -.590), (-.880, -.460)), ((-.690, -.560), (-.670, -.650)), ((-.330, -.350), (-.300, -.170)), ((-.030, -.040), (-.120, .050)), ((.150, .270), (.070, .305)), ((.300, .360), (.245, .430)), ((.700, .460), (.710, .520)), ((.560, .420), (.575, .305)), ((.860, .490), (.860, .390))): path(m, r, p, q)
    # 灯、杆
    lamp(m, -.235, -.205, math.radians(-50)); lamp(m, .085, .265, math.radians(-40)); lamp(m, -.520, -.505, math.radians(110))
    for x, y, a in ((-.80, -.505, .3), (-.40, -.345, .7), (.035, .150, 1.1), (.395, .430, .4), (.80, .525, .1)): pole(m, x, y, a)
    # 树
    for x, y, s in ((-.445, .035, .055), (-.690, .010, .050), (-.100, .560, .058), (.110, .660, .050), (.545, .740, .056), (.480, .080, .055), (.500, -.060, .046), (.770, .050, .052), (.120, -.590, .056), (.440, -.500, .054), (-.500, -.800, .052), (-.930, -.200, .046), (-.440, .560, .050), (.900, .560, .044)): tree(m, r, x, y, s)
    for _ in range(60):
        x, y = r.uniform(-.95, .95), r.uniform(-.85, .8)
        if math.hypot(x, y) < .98 and .05 < near((x, y), road) < .30 and near((x, y), brook) > .05: bush(m, r, x, y, r.uniform(.010, .017))
    # 栅栏和菜地
    fence(m, [(-.480, -.390), (-.420, -.350), (-.370, -.305)]); fence(m, [(-.760, -.480), (-.735, -.400), (-.780, -.330)]); fence(m, [(.300, .400), (.355, .425), (.365, .500)]); fence(m, [(.640, .390), (.740, .410), (.780, .370)]); field(m, r, -.235, -.660, math.radians(14), .24, 6); field(m, r, .860, -.030, math.radians(14), .20, 5)

"""另外七家，加教堂和填街区的普通楼。坐标直接是世界里的米。每家返回攒好的面；SEAT 是牌子立在哪，SIGN 是机构名落在哪块平地上。
依据写在每家的说明里；没写依据的是自己定的。"""
import math, random
from kit import G
from parts import *
SEAT, SIGN = {}, {}
quad4 = lambda: ((-1, -1), (1, -1), (1, 1), (-1, 1))

def tier(g, k, t, x0, y0, x1, y1, z0, z1, nx, ny, glass='w1', r=None, lit=.9, top=.5, pier=.95, band=0):
    """高楼的一层体块：通高的竖墩，中间是一格格窗和横挡"""
    core(g, k, x0, y0, x1, y1, z0, z1, .7); f = max(1, round((z1 - z0 - 1.4) / 3.5))
    for P, a, b, n in ((south(y0), x0, x1, nx), (east(x1), y0, y1, ny), (west(x0), y0, y1, ny)):
        s = (b - a) / n
        for i in range(n + 1): u = a + s * i; w = pier * (.9 if 0 < i < n else 1.3) / 2; bx(g, k + '@.05', P, max(a, u - w), min(b, u + w), -.6, .16, z0, z1 - .5)
        for i in range(n):
            u0, u1 = a + s * i, a + s * (i + 1); h = (z1 - z0 - 1.4) / f
            for j in range(f):
                z = z0 + .5 + j * h; bx(g, t, P, u0, u1, -.62, -.22, z + h * .70, z + h); on = glass if r is None or r.random() < lit else 'w0'; g.add(on, [P(u0, -.55, z), P(u1, -.55, z), P(u1, -.55, z + h * .7), P(u0, -.55, z + h * .7)], [(0, 1, 2, 3)]); c = (u0 + u1) / 2; bx(g, 'frame', P, c - .04, c + .04, -.55, -.46, z, z + h * .7); bx(g, 'frame', P, u0, u1, -.55, -.47, z + h * .33, z + h * .33 + .06)
        bx(g, k, P, a, b, -.62, .02, z1 - .95, z1)
    cornice(g, t, x0, y0, x1, y1, z1, top, .45, .45 if band else 0, k); g.box('roof', x0, y0, z1 + .3, x1, y1, z1 + .47); parapet(g, k, x0, y0, x1, y1, z1 + .45, .7)

# ───────── 市政厅：退台高楼，照大街尽头那种竖条石楼；窗配白百叶照市政办公室；门口车位停满（CG-ST4） ─────────
def cityhall():
    g = G(); r = random.Random(21); x0, x1, y0, y1, H = -121., -79.8, 18., 52., 12.2; core(g, 'lime', x0, y0, x1, y1, 0, H, 1.1)
    for P, a, b, n in ((south(y0), x0, x1, 10), (east(x1), y0, y1, 8)):
        openings(g, 'rust', P, a, b, 0, 7.4, n, 2.45, 5.4, .75, .8, True, 'w1', trim='limel', bars=(1, 3)); openings(g, 'lime', P, a, b, 7.75, H, n, 1.35, 2.5, 8.5, .4, False, 'w1', trim='limel', bars=(1, 2), shutters='shutter')
        bx(g, 'limel@.05', P, a - .2, b + .2, -.3, .35, 7.35, 7.78); s = (b - a) / n
        for i in range(n + 1): u = a + s * i; bx(g, 'limel@.05', P, u - .42, u + .42, -.2, .30, .0, H - .1); bx(g, 'limel@.04', P, u - .58, u + .58, -.2, .42, 0, .8); bx(g, 'limel@.04', P, u - .56, u + .56, -.2, .42, H - .7, H - .1)
    cornice(g, 'limel', x0, y0, x1, y1, H, .75, .55, .45, 'lime'); parapet(g, 'lime', x0 - .1, y0 - .1, x1 + .1, y1 + .1, H + .5, 1.0, .5, 'limel'); rooftop(g, r, x0 + .5, y0 + .5, x1 - .5, y1 - .5, H + .56, ['ac', 'vent', 'ac2', 'hatch', 'pipe', 'ac'], keep=(-110, 18, -80, 48))
    cx, cy = -96.0, 38.6; z = H + .5
    for w, d, h, nx, ny in ((20.5, 17.5, 8.2, 7, 6), (14.6, 12.6, 7.6, 5, 4)): tier(g, 'lime', 'limel', cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, z, z + h, nx, ny, r=r, lit=.86, band=1); z += h + .45
    w, d = 7.2, 6.4; g.box('limel@.08', cx - w / 2, cy - d / 2, z, cx + w / 2, cy + d / 2, z + 5.6)                # 钟室
    for P, c, hw in ((south(cy - d / 2), cx, w / 2), (east(cx + w / 2), cy, d / 2)):
        Q = lambda R, o, n=28: [P(c + R * math.cos(2 * math.pi * i / n), o, z + 2.9 + R * math.sin(2 * math.pi * i / n)) for i in range(n)]
        g.add('bronze', Q(2.15, .10), [tuple(range(28))]); g.add('dial', Q(1.90, .14), [tuple(range(28))])
        for i in range(12): a = math.pi * i / 6; g.tube('iron', [P(c + 1.50 * math.cos(a), .17, z + 2.9 + 1.50 * math.sin(a)), P(c + 1.76 * math.cos(a), .17, z + 2.9 + 1.76 * math.sin(a))], .05, 4)
        for a, L, q in ((1.05, 1.0, .09), (2.35, 1.5, .06)): g.tube('iron', [P(c, .20, z + 2.9), P(c + L * math.cos(a), .20, z + 2.9 + L * math.sin(a))], q, 5)
        for e in (-1, 1): bx(g, 'lime@.05', P, c + e * (hw - .35) - .35, c + e * (hw - .35) + .35, 0, .3, z, z + 5.4)
    cornice(g, 'limel', cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, z + 5.6, .55, .45, .35, 'lime'); g.hull('patina', [(cx + a * 3.7, cy + b * 3.3) for a, b in quad4()], z + 6.05, z + 9.4, .18); g.lathe('iron', cx, cy, [(.16, z + 9.3), (.10, z + 11.5), (.02, z + 12.4)], 8)
    # 正门：三级台阶、铜门、阳台、三面旗
    ex = -94.4; g.box('limel@.05', ex - 5.2, y0 - 1.9, 0, ex + 5.2, y0 + .2, .32); g.box('limel@.05', ex - 4.6, y0 - 1.2, .32, ex + 4.6, y0 + .2, .62); g.box('limel@.07', ex - 5.4, y0 - 2.0, 7.5, ex + 5.4, y0, 8.0)
    for u in (-4.7, -1.75, 1.75, 4.7): g.box('limel@.05', ex + u - .38, y0 - 1.7, .3, ex + u + .38, y0 - .9, 7.5); g.box('limel@.04', ex + u - .54, y0 - 1.86, 6.9, ex + u + .54, y0 - .75, 7.5)
    for i in range(24): g.lathe('limel', ex - 5.1 + i * 10.2 / 23, y0 - 1.75, [(.10, 8.0), (.15, 8.25), (.08, 8.5), (.12, 8.85)], 8)
    g.box('limel@.03', ex - 5.4, y0 - 1.95, 8.85, ex + 5.4, y0 - 1.55, 9.05)
    for i, c in enumerate(('flagr', 'flagw', 'flagr')):
        u = ex - 3.2 + i * 3.2; g.tube('iron', [(u, y0 - .1, 9.6), (u, y0 - 3.4, 12.0)], .06, 6); n = 7; V = []
        for j in range(n): t = j / (n - 1); yy, zz = y0 - .9 - 2.4 * t, 10.2 + 1.7 * t; V += [(u + .10 * math.sin(t * 7 + i), yy, zz), (u + .25 * math.sin(t * 6 + i * 2), yy - .1, zz - 2.3)]
        g.add(c, V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n - 1)])
    SEAT['伺夜'] = (-94.5, 26.6, H + .56); SIGN['新沃尔西尼市政厅'] = (-94.4, 12.6, 0); return g

# ───────── 威尼斯家族：大街左边那栋，二层高拱柱廊、斜挂的灯箱、底下橱窗；后面是车行的锯齿天窗 ─────────
def venice():
    g = G(); r = random.Random(31); y0, y1, ym, H = 17.4, 49., 31., 16.6; W = ((20., 34.), (40., 54.), (60., 74.))
    for q, (a, b) in enumerate(W):
        core(g, 'grey', a, y0, b, ym, 0, H, 1.3); P = south(y0); openings(g, 'greyl', P, a, b, 0, 5.2, 3, 3.5, 3.9, .35, .7, False, 's1', trim=None, bars=(2, 0), sill=False); bx(g, 'greyl@.05', P, a - .15, b + .15, -.3, .45, 5.0, 5.75)
        openings(g, 'grey', P, a, b, 5.75, 14.2, 3, 3.0, 7.0, 6.5, 1.25, True, 'w1', trim='greyl', bars=(2, 4), sill=False)
        for i in range(4):
            u = a + (b - a) * i / 3; u = min(max(u, a + .5), b - .5); X, Y, _ = P(u, .25, 0); g.lathe('greyl', X, Y, [(.62, 5.75), (.62, 6.3), (.44, 6.5), (.40, 7.0), (.36, 12.0), (.42, 12.3), (.62, 12.9), (.62, 13.2)], 16); bx(g, 'greyl@.04', P, u - .62, u + .62, -.2, .95, 13.2, 14.2); bx(g, 'greyl@.05', P, u - .52, u + .52, -.1, .35, 0, 5.0)
        openings(g, 'grey', P, a, b, 14.2, H, 6, 1.0, 1.3, 14.7, .3, False, 'w1', trim=None, bars=None, sill=False)
        for S, vis in ((east(b), q < 2), (west(a), q > 0)):
            openings(g, 'grey', S, y0, ym, 0, H - .0, 4, 1.7, 9.6, 5.0, .4, True, 'w1', trim='greyl', bars=(1, 5))
        cornice(g, 'greyl', a, y0, b, ym, H, .8, .6, .55, 'grey'); parapet(g, 'grey', a - .1, y0 - .1, b + .1, ym, H + .55, .9, .5, 'greyl'); g.quad('roof', (a, y0, H + .62), (b, y0, H + .62), (b, ym + 1, H + .62), (a, ym + 1, H + .62))
        for i in (0, 1):                                                        # 斜着挂的灯箱
            u = (a + b) / 2 - 2.6 + i * 5.2; g.add('bronze', [(u - 1.5, y0 - .45, 5.0), (u + 1.5, y0 - .45, 5.0), (u + 1.5, y0 - 1.25, 6.7), (u - 1.5, y0 - 1.25, 6.7), (u - 1.5, y0 - .1, 5.0), (u + 1.5, y0 - .1, 5.0), (u + 1.5, y0 - .1, 6.8), (u - 1.5, y0 - .1, 6.8)], [(0, 1, 2, 3), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)]); g.add('boxlight', [(u - 1.3, y0 - .55, 5.13), (u + 1.3, y0 - .55, 5.13), (u + 1.3, y0 - 1.29, 6.58), (u - 1.3, y0 - 1.29, 6.58)], [(0, 1, 2, 3)]) if q == 1 else None
        thing(g, 'ac2', b - 2.2, ym - 2.0, H + .62, r); thing(g, 'vent', a + 1.6, ym - 1.8, H + .62, r)
    for a, b in ((34., 40.), (54., 60.)):                                       # 两道天井：铜框车库门
        g.box('grey', a - .2, ym - 1.0, 0, b + .2, ym + 1, H); g.box('bronze@.04', a + .5, ym - 1.2, 0, b - .5, ym - .95, 4.8); g.box('door', a + .75, ym - 1.28, 0, b - .75, ym - 1.15, 4.5); [g.box('bronze@.02', a + .75, ym - 1.34, .7 + i * .75, b - .75, ym - 1.2, .8 + i * .75) for i in range(5)]; openings(g, 'grey', south(ym - 1.0), a, b, 5.5, H - .4, 2, 1.2, 2.6, 6.4, .3, False, 'w1', trim='greyl', bars=(1, 2)); g.quad('w1', (a + 1.2, ym - 1.02, 11.0), (b - 1.2, ym - 1.02, 11.0), (b - 1.2, ym - 1.02, 13.8), (a + 1.2, ym - 1.02, 13.8)); g.box('bronze@.03', a + .6, ym - 2.3, 4.9, b - .6, ym - 1.0, 5.1)
    g.box('grey@.08', 20, ym, 0, 74, y1, H); openings(g, 'grey', east(74.), ym, y1, 0, H, 5, 1.7, 9.0, 5.0, .4, True, 'w1', trim='greyl', bars=(1, 4)); openings(g, 'grey', west(20.), ym, y1, 0, H, 5, 1.7, 9.0, 5.0, .4, True, 'w1', trim='greyl', bars=(1, 4)); cornice(g, 'greyl', 20, ym, 74, y1, H, .8, .6); g.box('roof', 20, ym, H + .4, 74, y1, H + .64); parapet(g, 'grey', 19.9, ym, 74.1, y1 + .1, H + .55, .9, .5, 'greyl')
    n = 6; s = 7.4                                                              # 车行的锯齿天窗，玻璃朝南
    for i in range(n):
        u0 = 24.6 + i * 7.6; u1 = u0 + 6.6; a, b, z = ym + 4.6, y1 - 2.0, H + .64; m = 3; d = (b - a) / m
        for j in range(m): p, q = a + j * d, a + (j + 1) * d; g.add('zinc', [(u0, p, z + 2.3), (u1, p, z + 2.3), (u1, q, z + .3), (u0, q, z + .3)], [(0, 1, 2, 3)]); g.add('saw', [(u0, p - .05, z + .3), (u1, p - .05, z + .3), (u1, p - .02, z + 2.2), (u0, p - .02, z + 2.2)], [(0, 1, 2, 3)]); [g.add('grey', [(u, p, z), (u, q, z), (u, q, z + .3), (u, p, z + 2.3)], [(0, 1, 2, 3)]) for u in (u0, u1)]; [g.tube('lead', [(u0 + 6.6 * e / 5, p - .08, z + .3), (u0 + 6.6 * e / 5, p - .06, z + 2.3)], .06, 4) for e in range(6)]
    SEAT.update({'老威尼斯': (27, 25.2, H + .64), '安东尼奥': (47, 25.2, H + .64), '卡尔': (67, 25.2, H + .64)}); SIGN['威尼斯家族'] = (47, 12.7, 0); return g

# ───────── 教堂样的双尖塔楼：大街正中那座，尖拱窗、扶壁、深石板尖顶 ─────────
def church():
    g = G(); cx, y0, y1 = 103., 24., 60.; hw, H = 6.4, 17.; g.box('grey@.06', cx - hw, y0 + 3, 0, cx + hw, y1, H)
    g.add('slate', [(cx - hw - .5, y0 + 3, H - .3), (cx + hw + .5, y0 + 3, H - .3), (cx + hw + .5, y1, H - .3), (cx - hw - .5, y1, H - .3), (cx, y0 + 3, H + 7.5), (cx, y1, H + 7.5)], [(1, 2, 5, 4), (3, 0, 4, 5), (0, 1, 4), (2, 3, 5)])
    lancet = lambda P, c, z0, w, h, k='w1': (g.add(k, [P(c - w / 2, .02, z0), P(c + w / 2, .02, z0), P(c + w / 2, .02, z0 + h - w), P(c + w * .28, .02, z0 + h - w * .35), P(c, .02, z0 + h), P(c - w * .28, .02, z0 + h - w * .35), P(c - w / 2, .02, z0 + h - w)], [tuple(range(7))]), [g.tube('greyl', [P(c + e * (w / 2 + .1), .1, z0), P(c + e * (w / 2 + .1), .1, z0 + h - w), P(c + e * (w * .32), .1, z0 + h - w * .3), P(c, .1, z0 + h + .15)], .13, 5) for e in (-1, 1)], bx(g, 'frame', P, c - .05, c + .05, .0, .08, z0, z0 + h - .3))
    for i in range(6):
        v = y0 + 9 + i * 5; 
        for S in (west(cx - hw), east(cx + hw)): lancet(S, v + 2.4, 4.0, 1.9, 9.5); bx(g, 'greyl@.06', S, v - .5, v + .5, 0, 1.7, 0, 11.5); bx(g, 'greyl@.06', S, v - .42, v + .42, 0, 1.0, 11.5, 15.0); X, Y, _ = S(v, .7, 0); g.hull('greyl', [(X + a * .4, Y + b * .4) for a, b in quad4()], 15, 18.2, .1)
    for e, top in ((-1, 57.), (1, 54.)):
        X, Y, q = cx + e * 5.0, y0 + 3.2, 3.1; b = 31.5; g.box('grey@.08', X - q, Y - q, 0, X + q, Y + q, b)
        for a, c in quad4(): g.box('greyl@.07', X + a * q - .75, Y + c * q - .75, 0, X + a * q + .75, Y + c * q + .75, 24); g.box('greyl@.06', X + a * q - .5, Y + c * q - .5, 24, X + a * q + .5, Y + c * q + .5, b + 1.0); g.hull('greyl', [(X + a * q + i * .5, Y + c * q + j * .5) for i, j in quad4()], b + 1.0, b + 6.0, .06)
        for z in (8.5, 17.5, 25.0, b - .3): g.box('greyl@.05', X - q - .3, Y - q - .3, z, X + q + .3, Y + q + .3, z + .5)
        for P, c in ((south(Y - q), X), (west(X - q), Y), (east(X + q), Y)): lancet(P, c, 1.2, 2.0, 6.4, 'void'); lancet(P, c, 10.0, 2.2, 6.6); lancet(P, c - .85, 18.8, 1.1, 5.4, 'void'); lancet(P, c + .85, 18.8, 1.1, 5.4, 'void'); lancet(P, c, 25.8, 2.0, 5.0, 'void')
        n = 8; R = lambda s, z: [(X + s * q * 1.02 * math.cos(math.pi / 8 + 2 * math.pi * i / n), Y + s * q * 1.02 * math.sin(math.pi / 8 + 2 * math.pi * i / n), z) for i in range(n)]; g.loft('slate', [R(1.0, b + .2), R(.72, b + 5), R(.05, top)]); g.lathe('iron', X, Y, [(.12, top - .4), (.05, top + 2.0)], 6)
        for i in range(n):
            for t in range(1, 7): s = 1.0 - .15 * t; z = b + .2 + (top - b) * t * .15; a = math.pi / 8 + 2 * math.pi * i / n; g.cbox('greyl', X + s * q * math.cos(a) * .98, Y + s * q * math.sin(a) * .98, z, .3, .3, .5)
    g.box('grey@.06', cx - 2.2, y0 + 1.6, 0, cx + 2.2, y0 + 4, 21); P = south(y0 + 1.6); lancet(P, cx, .4, 3.0, 8.6, 'door'); lancet(P, cx, 10.5, 3.2, 8.6); g.add('greyl', [(cx - 2.6, y0 + 1.3, 20.8), (cx + 2.6, y0 + 1.3, 20.8), (cx, y0 + 1.3, 25.5), (cx - 2.6, y0 + 4, 20.8), (cx + 2.6, y0 + 4, 20.8), (cx, y0 + 4, 25.5)], [(0, 1, 2), (1, 4, 5, 2), (3, 0, 2, 5)]); [g.box('greyl@.05', cx - 4 - i * .5, y0 - .6 - i * .5, 0, cx + 4 + i * .5, y0 + 2, .5 - i * .16) for i in range(3)]
    return g

# ───────── 萨卢佐酒业：酒窖那张的红砖拱和连排拱顶；院里酒桶、铜罐、木箱 ─────────
def winery():
    g = G(); r = random.Random(41); x0, x1, y0, ym, y1, H = -66., -22., -37.6, -28.2, -18.6, 8.6; core(g, 'brick', x0, y0, x1, ym, 0, H, 1.0); P = south(y0)
    openings(g, 'lime', P, x0, x1, 0, 6.6, 9, 3.3, 5.0, .35, .75, True, 'w1', trim='brickl', bars=(2, 3), sill=False); openings(g, 'brick', P, x0, x1, 6.6, H, 18, 1.0, 1.0, 7.1, .3, False, 'w1', trim='limel', bars=None, sill=True); bx(g, 'limel@.04', P, x0 - .1, x1 + .1, -.2, .25, 6.4, 6.75)
    for i in range(10): u = x0 + (x1 - x0) * i / 9; u = min(max(u, x0 + .4), x1 - .4); bx(g, 'brick@.05', P, u - .48, u + .48, -.1, .38, 0, H); bx(g, 'limel@.04', P, u - .58, u + .58, -.1, .48, 0, .7)
    for S in (east(x1), west(x0)): openings(g, 'brick', S, y0, ym, 0, H, 2, 2.4, 4.6, 1.0, .5, True, 'w1', trim='brickl', bars=(1, 3))
    cornice(g, 'limel', x0, y0, x1, ym, H, .5, .45, .4, 'brick'); parapet(g, 'brick', x0 - .05, y0 - .05, x1 + .05, ym, H + .42, .75, .42, 'limel'); rooftop(g, r, x0 + .4, y0 + .4, x1 - .4, ym + .4, H + .5, ['vent', 'pipe'], 'terrace', keep=(-62, -38, -26, -29)); n = 5; w = (x1 - x0) / n
    for i in range(n):                                                          # 五道拱顶
        a = x0 + i * w; c = a + w / 2; m = 14; R = w / 2 - .15; A = [(c - R * math.cos(math.pi * j / m), 5.6 + R * .92 * math.sin(math.pi * j / m)) for j in range(m + 1)]
        for (p, h), (q, k) in zip(A, A[1:]): g.add('zinc', [(p, ym, h), (q, ym, k), (q, y1, k), (p, y1, h)], [(0, 1, 2, 3)])
        for v in range(7): yy = ym + .4 + v * (y1 - ym - .8) / 6; g.tube('metal', [(p, yy, h + .04) for p, h in A], .07, 5)
        g.box('brick', a, ym, 0, a + w, y1, 5.7); g.add('brick', [(p, ym + .01, h) for p, h in A] + [(p, y1 - .01, h) for p, h in A], [tuple(range(m + 1)), tuple(range(m + 1, 2 * m + 2))]); g.box('gutter', a - .22, ym, 5.7, a + .22, y1, 6.1); g.lathe('metal', c, (ym + y1) / 2, [(.45, 9.4), (.45, 10.6), (.75, 10.7), (.6, 11.1), (.05, 11.4)], 12)
    # 院子
    for sx, k in ((-1, 0), (1, 1)):
        bxx = -56.6 if sx < 0 else -28.6
        for row_ in range(2):
            for j in range(5 - row_): barrel(g, bxx - 3.0 + row_ * .55 + j * 1.35 * 1.05, -41.0, row_ * 1.05 * 1.0, math.pi / 2, 1.35)
        for j in range(4): barrel(g, bxx - 3.2 + j * 1.5, -43.6 + .3 * (j % 2), 0, None, 1.25)
        for j in range(3): g.cbox('crate@.03', bxx + 4.6 + (j % 2) * .2, -41.2 - j * 1.4, 0, 1.3, 1.1, .8, .1 * j); g.cbox('crate@.03', bxx + 4.7, -41.3, .8, 1.2, 1.0, .75, .2) if j == 0 else None
    for x in (-50.6, -37.4): g.lathe('copper', x, -39.6, [(.9, 0), (1.05, .5), (1.05, 2.6), (.8, 3.3), (.3, 3.9), (.22, 5.0)], 20); g.lathe('iron', x, -39.6, [(1.08, .9), (1.08, 1.0)], 20); g.lathe('iron', x, -39.6, [(1.08, 2.1), (1.08, 2.2)], 20); g.tube('copper', [(x, -39.6, 4.9), (x + .1, -39.4, 5.3), (x + .1, -37.9, 5.3)], .16, 8)
    SEAT.update({'贝洛内': (-57.4, -29.7, H + .5), '阿尔贝托': (-44, -29.7, H + .5), '埃里奥': (-30.6, -29.7, H + .5)}); SIGN['萨卢佐酒业'] = (-46.4, -42.4, 0); return g

# ───────── 维尔蒂酒庄：老石头房子红瓦顶，柏树，几行“略显冷清的葡萄园”，门外一辆等人的黑车（CG-ST3） ─────────
def estate():
    m = G(); g = m; r = random.Random(51); y0, y1 = -58.8, -50.4; x0, xm, x1 = -76., -61.4, -49.4; h = 5.2; core(g, 'old', x0, y0, xm, y1, 0, h, .5); P = south(y0)
    openings(g, 'old', P, x0, xm, 0, h, 4, 1.25, 2.1, 1.5, .4, False, 'w1', trim='limel', bars=(1, 2), shutters='shutterg'); openings(g, 'old', east(xm), y0, y1, 0, h, 2, 1.1, 1.8, 1.5, .4, False, 'w1', trim='limel', bars=(1, 1)); g.add('old', [(xm, y0, h), (xm, y1, h), (xm, (y0 + y1) / 2, h + 2.9)], [(0, 1, 2)]); g.add('old', [(x0, y1, h), (x0, y0, h), (x0, (y0 + y1) / 2, h + 2.9)], [(0, 1, 2)])
    ym = (y0 + y1) / 2; tiles(g, x0 - .5, xm + .5, y0 - .7, h - .25, ym, h + 3.0); tiles(g, x0 - .5, xm + .5, y1 + .7, h - .25, ym, h + 3.0); g.tube('tile', [(x0 - .5, ym, h + 3.1), (xm + .5, ym, h + 3.1)], .24, 8); g.cbox('old@.04', -72, ym + 1.6, h + 1.2, 1.3, 1.0, 3.2); g.cbox('tilec', -72, ym + 1.6, h + 4.4, 1.6, 1.3, .2)
    H = 6.8; core(g, 'old', xm, y0 - .6, x1, y1, 0, H, .5); openings(g, 'old', south(y0 - .6), xm, x1, 0, H, 3, 2.0, 3.6, .3, .6, True, 'w1', trim='limel', bars=(1, 2), sill=False); openings(g, 'old', east(x1), y0 - .6, y1, 0, H, 2, 1.2, 2.0, 2.6, .4, True, 'w1', trim='limel', bars=(1, 2)); cornice(g, 'limel', xm, y0 - .6, x1, y1, H, .35, .3); parapet(g, 'old', xm, y0 - .6, x1, y1, H + .28, .7, .4, 'tilec'); g.quad('terrace', (xm, y0 - .6, H + .34), (x1, y0 - .6, H + .34), (x1, y1, H + .34), (xm, y1, H + .34))
    for x in (-60.6, -50.2): g.lathe('tilec', x, y0 + .4, [(.25, H + .34), (.42, H + .9), (.36, H + .95)], 10); g.lathe('leaf', x, y0 + .4, [(.4, H + .9), (.5, H + 1.3), (.1, H + 1.8)], 8)
    g = G(); X0 = -125.4                                                   # 房子左右对调：平台在西，红瓦在东，牌子不挡酒业的院子
    for key, (V, F) in m.d.items(): g.add(key, [(X0 - x, y, z) for x, y, z in V], [tuple(reversed(f)) for f in F])
    # 葡萄架：木桩、铁丝、一丛丛叶子，缺几棵
    for j in range(4):
        y = -62.6 - j * 1.95
        for i in range(8): g.cbox('wood', -77 + i * 4.1, y, 0, .14, .14, 1.75)
        for z in (.9, 1.6): g.tube('iron', [(-77, y, z), (-48.3, y, z)], .018, 4)
        for i in range(42):
            if r.random() < (.10 if j < 2 else .30): continue
            x = -76.6 + i * .68; s = r.uniform(.95, 1.5); g.lathe(r.choice(('vine', 'vine', 'vined')), x + r.uniform(-.1, .1), y + r.uniform(-.12, .12), [(.10, .5), (.42 * s, .85), (.50 * s, 1.25), (.36 * s, 1.65), (.05, 1.85 + .15 * s)], 7); g.lathe('grape', x + .1, y - .42 * s, [(.03, .62), (.13, .8), (.10, 1.0)], 6) if r.random() < .3 else None
        g.box('soil', -77.4, y - .5, 0, -48, y + .5, .05)
    for x, y in ((-79.6, -52), (-79.4, -58), (-79.6, -65.5), (-46.6, -51.5), (-46.2, -58.0)): s = r.uniform(.9, 1.15); g.lathe('wood', x, y, [(.18, 0), (.16, 1.0)], 7); g.lathe('cypress', x, y, [(.35, .7), (1.05 * s, 1.8), (1.10 * s, 3.4), (.78 * s, 5.6), (.35, 7.6), (.03, 9.0 * s)], 11)
    SEAT['露彼娜'] = (-68.8, -51.8, H + .36); SIGN['维尔蒂酒庄'] = (-62.6, -72.6, 0); return g

# ───────── 黑绒幕乐团：小剧场，灯泡雨棚，海报灯箱，门口两幅黑绒幕，后面黑色的吊景塔 ─────────
def theatre():
    g = G(); r = random.Random(61); x0, x1, y0, ym, y1, H = -40., -20., -63.4, -55.2, -49.2, 9.2; core(g, 'plum', x0, y0, x1, ym, 0, H, 1.2); P = south(y0); cx = -30.
    openings(g, 'limel', P, x0, x1, 0, 4.7, 5, 2.7, 3.7, .15, .9, False, 's1', trim=None, bars=(1, 0), sill=False); openings(g, 'plum', P, x0, x1, 4.7, H, 5, 1.7, 2.9, 5.4, .5, True, 'w1', trim='limel', bars=(1, 2))
    for i in range(6): u = x0 + (x1 - x0) * i / 5; u = min(max(u, x0 + .4), x1 - .4); bx(g, 'limel@.05', P, u - .36, u + .36, -.1, .34, 0, H); bx(g, 'gold@.03', P, u - .5, u + .5, -.1, .46, H - .55, H - .1)
    for S in (east(x1), west(x0)): openings(g, 'plum', S, y0, ym, 0, H, 2, 1.4, 2.8, 5.2, .4, True, 'w1', trim='limel', bars=(1, 2))
    cornice(g, 'limel', x0, y0, x1, ym, H, .6, .45, .35, 'gold'); g.quad('terrace', (x0, y0, H + .5), (x1, y0, H + .5), (x1, ym, H + .5), (x0, ym, H + .5)); parapet(g, 'plum', x0, y0, x1, ym, H + .42, .7, .4, 'limel')
    m = 16; A = [(cx - 4.4 * math.cos(math.pi * j / m), H + 1.1 + 1.9 * math.sin(math.pi * j / m)) for j in range(m + 1)]; g.loft('limel@.03', [[(p, y0 - .35, h) for p, h in A][::-1], [(p, y0 + .15, h) for p, h in A][::-1]]); g.lathe('gold', cx, y0 - .4, [(.05, H + 1.2), (.5, H + 1.6), (.05, H + 2.3)], 12)      # 正中的弧形山花
    # 雨棚：三面灯泡、黑底发亮的字板（不写字）
    a, b, yf = cx - 6.6, cx + 6.6, y0 - 3.4; g.box('ink@.05', a, yf, 4.5, b, y0, 5.6); g.box('sheet', a + .7, yf - .06, 4.72, b - .7, yf + .02, 5.38); g.box('gold@.03', a - .1, yf - .1, 5.58, b + .1, y0, 5.75); g.box('gold@.03', a - .1, yf - .1, 4.38, b + .1, y0, 4.52)
    for i in range(30): u = a + (b - a) * i / 29; [g.lathe('lampy', u, yf - .12, [(.02, z - .11), (.10, z), (.02, z + .11)], 7) for z in (4.62, 5.50)]
    for i in range(6): v = yf + (y0 - yf) * i / 5.5; [g.lathe('lampy', u, v, [(.02, 5.0), (.10, 5.1), (.02, 5.2)], 7) for u in (a - .08, b + .08)]
    for i in range(5):
        for j in range(3): g.lathe('lampy', a + 1.3 + i * 2.65, yf + .7 + j * 1.0, [(.10, 4.36), (.02, 4.28)], 7)
    for s in (-1, 1):                                                           # 黑绒幕，一褶一褶
        V = []; n = 26
        for i in range(n + 1): u = cx + s * (1.0 + i * .085); d = .12 * math.sin(i * 1.55); V += [(u, y0 - .35 + d, 4.35), (u + s * .5 * (1 - i / n), y0 - .35 + d, .1)]
        g.add('velvet', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]); g.box('gold@.03', cx + s * 7.2 - .95, y0 - .5, 1.0, cx + s * 7.2 + .95, y0 - .3, 3.9); g.box('poster', cx + s * 7.2 - .8, y0 - .54, 1.15, cx + s * 7.2 + .8, y0 - .48, 3.75)
    g.box('carpet', cx - 1.3, y0 - 6.0, .0, cx + 1.3, y0, .03); [g.tube('gold', [(cx + s * 1.6, y0 - 4.0 - q, 0), (cx + s * 1.6, y0 - 4.0 - q, 1.0)], .05, 6) for s in (-1, 1) for q in (0, 1.6)]; [g.tube('velvet', [(cx + s * 1.6, y0 - 4.0, .95), (cx + s * 1.6, y0 - 4.8, .7), (cx + s * 1.6, y0 - 5.6, .95)], .06, 6) for s in (-1, 1)]
    Z = 12.6; g.box('ink@.08', x0 + 2.4, ym, 0, x1 - 2.4, y1, Z); g.box('ink@.05', x0 + 2.1, ym - .3, Z, x1 - 2.1, y1 + .3, Z + .4); g.quad('roof', (x0 + 2.4, ym, Z + .42), (x1 - 2.4, ym, Z + .42), (x1 - 2.4, y1, Z + .42), (x0 + 2.4, y1, Z + .42)); [g.box('inkl', x0 + 3.2 + i * 2.35, ym - .06, 10.2, x0 + 3.5 + i * 2.35, ym, Z - .3) for i in range(7)]; thing(g, 'sky', cx + 3.2, (ym + y1) / 2, Z + .42, r); thing(g, 'ac', cx - 3.6, (ym + y1) / 2, Z + .42, r)
    SEAT['复奏'] = (cx, -57.4, H + .5); SIGN['黑绒幕乐团'] = (cx, -72.6, 0); return g

# ───────── 德蒙塔诺裁缝店：深色木橱窗、红雨棚，砖楼拱窗照大街右边那栋；屋顶晾着布料，一扇给裁剪间采光的天窗 ─────────
def tailor():
    g = G(); r = random.Random(71); x0, x1, y0, y1, H = 19.6, 49.4, -39.6, -20.6, 9.6; core(g, 'brickd', x0, y0, x1, y1, 0, H, 1.2); P = south(y0); cx = 34.5
    openings(g, 'brickd', P, x0, x1, 4.6, H, 8, 1.7, 3.2, 5.4, .5, True, 'w1', trim='limel', bars=(1, 2))
    openings(g, 'mahog', P, x0, x1, 0, 4.6, 5, 4.7, 3.2, .75, .9, False, 's1', trim=None, bars=(2, 0), sill=False); bx(g, 'mahog@.05', P, x0 - .1, x1 + .1, -.2, .35, 4.1, 4.85); bx(g, 'gold', P, x0 + .3, x1 - .3, .35, .37, 4.38, 4.46)
    for i in range(6): u = x0 + (x1 - x0) * i / 5; u = min(max(u, x0 + .45), x1 - .45); bx(g, 'mahog@.05', P, u - .42, u + .42, -.1, .40, 0, 4.3); bx(g, 'mahogl@.03', P, u - .25, u + .25, .40, .46, .5, 3.7)
    for i in range(5):                                                          # 橱窗里的假人和布卷
        c = x0 + (x1 - x0) * (i + .5) / 5
        if i == 2: g.box('door', c - 1.0, y0 - .15, 0, c + 1.0, y0 + .5, 3.3); g.box('s1', c - .7, y0 - .18, 1.2, c + .7, y0 - .14, 3.0); g.box('limel@.04', c - 1.5, y0 - 1.0, 0, c + 1.5, y0, .22); continue
        for q in (-1.2, .2, 1.4): k = r.choice(('suit1', 'suit2', 'suit3')); X, Y = c + q, y0 + .45; g.lathe('wood', X, Y, [(.05, .8), (.05, 1.5)], 6); g.lathe(k, X, Y, [(.22, 1.4), (.17, 1.9), (.25, 2.3), (.10, 2.5)], 10); g.lathe('wood', X, Y, [(.05, 2.5), (.07, 2.62)], 8)
    for a, b in ((x0 + .4, x0 + 11.6), (x1 - 11.6, x1 - .4)): awning(g, 'awnred', a, b, y0 - .35, 4.75, 1.45, .75, .3)
    awning(g, 'awnred', cx - 2.6, cx + 2.6, y0 - .35, 4.9, 1.8, .8, .3)
    g.tube('iron', [(x0 + .2, y0, 6.6), (x0 + .2, y0 - 2.0, 6.6)], .05, 5); sc = lambda px, pz: (x0 + .2, y0 - 1.35 + px, 5.55 + pz); [g.tube('gold', [sc(-.35 * s, .8), sc(.28 * s, -.45)], .07, 6) for s in (-1, 1)]; [g.tube('gold', [sc(.28 * s + .22 * math.cos(q), -.66 + .22 * math.sin(q)) for q in [i * math.pi / 5 for i in range(11)]], .05, 5) for s in (-1, 1)]     # 剪刀招牌
    for S in (east(x1), west(x0)): openings(g, 'brickd', S, y0, y1, 0, H, 5, 1.4, 3.0, 5.4, .4, True, 'w1', trim='limel', bars=(1, 2))
    cornice(g, 'limel', x0, y0, x1, y1, H, .65, .5, .45, 'brickd'); parapet(g, 'brickd', x0, y0, x1, y1, H + .46, .85, .45, 'limel'); rooftop(g, r, x0 + .4, y0 + .4, x1 - .4, y1 - .4, H + .54, ['tank', 'vent', 'hatch', 'ac2', 'pipe', 'chim'], keep=(19, -40, 50, -25.2)); z = H + .54
    g.box('stoned@.04', 29.4, -25.0, z, 39.6, -21.8, z + .5); g.add('saw', [(29.6, -24.9, z + .5), (39.4, -24.9, z + .5), (39.4, -22.0, z + 1.9), (29.6, -22.0, z + 1.9)], [(0, 1, 2, 3)]); g.add('mahog', [(29.6, -22, z + .5), (39.4, -22, z + .5), (39.4, -22, z + 1.9), (29.6, -22, z + 1.9)], [(0, 1, 2, 3)]); [g.tube('lead', [(29.6 + i * .98, -24.9, z + .54), (29.6 + i * .98, -22, z + 1.94)], .05, 4) for i in range(11)]
    for j, (a, b, y) in enumerate(((31.4, 37.8, -32.6), (31.4, 37.8, -29.4))):   # 晾着的布料
        for x in (a, b): g.tube('steel', [(x, y, z), (x, y, z + 2.5)], .06, 6)
        g.tube('iron', [(a, y, z + 2.45), ((a + b) / 2, y, z + 2.32), (b, y, z + 2.45)], .02, 4); u = a + .5; i = j * 2
        while u < b - 1.2:
            w = r.uniform(1.0, 1.7); hh = r.uniform(1.4, 2.0); k = ('clo1', 'clo2', 'clo3', 'clo4', 'clo5')[i % 5]; V = []; n = 6
            for e in range(n + 1): V += [(u + w * e / n, y, z + 2.36), (u + w * e / n, y + .16 * math.sin(e * 1.7 + i), z + 2.36 - hh)]
            g.add(k, V, [(2 * e, 2 * e + 1, 2 * e + 3, 2 * e + 2) for e in range(n)]); u += w + .3; i += 1
    SEAT.update({'翁贝托': (25.4, -31.2, z), '裁度': (43.8, -31.2, z)}); SIGN['德蒙塔诺裁缝店'] = (34.5, -45.2, 0); return g

# ───────── 卡车互助会：卡车营地那张——草地、白卡车、蓝帐篷、红三角帐、折叠椅、烤炉、晾衣绳、木电线杆 ─────────
def truck(g, x, y, a, k, r):
    h = G(); L = 6.6; h.box(k + '@.06', -L / 2 - 1.2, -1.25, 1.15, L / 2 - 1.2, 1.25, 3.85); [h.box('truckd', -L / 2 - 1.1 + i * .82, s * 1.255 - .015, 1.25, -L / 2 - 1.02 + i * .82, s * 1.255 + .015, 3.75) for i in range(8) for s in (-1, 1)]; h.box('truckd@.04', -L / 2 - 1.2, -1.0, .72, L / 2 + 1.7, 1.0, 1.12)
    [h.box('truckd', -L / 2 - 1.0 + i * 1.05, -1.2, 3.85, -L / 2 - .94 + i * 1.05, 1.2, 3.9) for i in range(7)]
    c = [(L / 2 - 1.0, .75), (L / 2 + 1.35, .75), (L / 2 + 1.40, 1.7), (L / 2 + 1.05, 2.95), (L / 2 + .7, 3.15), (L / 2 - 1.0, 3.15)]; h.loft('truckw@.09', [[(p, s * 1.18, z) for p, z in c] for s in (1, -1)]); h.add('glass', [(L / 2 + 1.425, -1.02, 1.75), (L / 2 + 1.425, 1.02, 1.75), (L / 2 + 1.10, .98, 2.88), (L / 2 + 1.10, -.98, 2.88)], [(0, 1, 2, 3)]); [h.box('glass', L / 2 - .15, s * 1.19 - .01, 1.75, L / 2 + .95, s * 1.19 + .01, 2.7) for s in (-1, 1)]; h.box('truckd@.03', L / 2 + 1.36, -.85, .85, L / 2 + 1.45, .85, 1.5); h.loft('truckw@.05', [[(p, s * .95, z) for p, z in ((L / 2 - 1.0, 3.15), (L / 2 + .4, 3.15), (L / 2 - .9, 3.8))] for s in (1, -1)])
    for px in (-L / 2 - .1, -L / 2 + 1.0, L / 2 + .55):
        for s in (-1, 1): h.tube('tyre', [(px, s * .92, .5), (px, s * 1.22, .5)], .5, 14); h.tube('chrome', [(px, s * 1.2, .5), (px, s * 1.25, .5)], .24, 10)
    for s in (-1, 1): h.box('thead', L / 2 + 1.38, s * .92 - .16, .95, L / 2 + 1.46, s * .92 + .16, 1.2); h.box('ttail', -L / 2 - 1.24, s * 1.0 - .14, .85, -L / 2 - 1.18, s * 1.0 + .14, 1.05)
    if r.random() < .6: q = r.choice(('graf1', 'graf2')); [h.box(q, -L / 2 - .4 + r.random(), s * 1.275 - .01, 1.7, -L / 2 + 3.4, s * 1.275 + .01, 3.3) for s in (-1, 1)]
    c_, t = math.cos(a), math.sin(a)
    for key, (V, F) in h.d.items(): g.add(key, [(x + p * c_ - q * t, y + p * t + q * c_, z) for p, q, z in V], F)
    return (x + (L / 2 + 1.6) * c_, y + (L / 2 + 1.6) * t, a)
THEAD = []
def camp():
    g = G(); r = random.Random(81); x0, x1, y0, y1 = -114., -68.2, -49.4, -17.2; g.box('grass', x0, y0, -.2, x1, y1, .06); [g.box('limel@.04', *q) for q in ((x0 - .3, y0 - .3, 0, x1 + .3, y0, .22), (x0 - .3, y1, 0, x1 + .3, y1 + .3, .22), (x1, y0, 0, x1 + .3, y1, .22))]
    for _ in range(620): x, y = r.uniform(x0 + .4, x1 - .4), r.uniform(y0 + .3, y1 - .3); s = r.uniform(.16, .42); g.lathe(r.choice(('tuft1', 'tuft2', 'tuft3')), x, y, [(s * .5, .04), (s, .10), (s * .5, .16 + s * .5), (.01, .24 + s * .7)], 5)
    cx, cy, A, B = -90., -33.2, 18.6, 12.6; n = 12; p = lambda v: math.copysign(abs(v) ** .74, v)
    for i in range(n):
        t = 2 * math.pi * (i + .2) / n; X, Y = cx + A * p(math.cos(t)), cy + B * p(math.sin(t)); e = t + .02; a = math.atan2(cy + B * p(math.sin(e)) - Y, cx + A * p(math.cos(e)) - X) + r.uniform(-.07, .07)
        if i != 8: THEAD.append(truck(g, X, Y, a, r.choice(('truckw', 'truckw', 'truckg', 'truckg2')), r))
    dome = lambda x, y, R, k: (g.lathe(k, x, y, [(R, .06), (R * .96, R * .35), (R * .74, R * .72), (R * .40, R * .92), (.03, R)], 6), [g.tube('tentd', [(x + R * f * math.cos(q) * 1.01, y + R * f * math.sin(q) * 1.01, h * R + .02) for f, h in ((1, .04), (.96, .35), (.74, .72), (.4, .92), (0, 1.0))], .035, 5) for q in [i * math.pi / 3 for i in range(6)]], g.add('void', [(x - R * .32, y - R * .90, .08), (x + R * .32, y - R * .90, .08), (x, y - R * .80, R * .62)], [(0, 1, 2)]))
    dome(-89.4, -30.6, 1.95, 'tentb'); dome(-78.4, -39.4, 1.7, 'tentb2')
    for x, y, a in ((-101.4, -38.4, -.2), (-85.6, -41.0, .25)):                  # 红三角帐，前面支一片檐
        h = G(); h.add('tentr', [(-1.5, -1.9, .06), (1.5, -1.9, .06), (0, -1.9, 2.0), (-1.5, 1.9, .06), (1.5, 1.9, .06), (0, 1.9, 2.0)], [(1, 4, 5, 2), (3, 0, 2, 5), (4, 3, 5)]); h.add('void', [(-1.3, -1.86, .08), (1.3, -1.86, .08), (0, -1.86, 1.8)], [(0, 1, 2)]); h.add('tentr', [(-1.1, -1.9, 1.4), (1.1, -1.9, 1.4), (1.3, -3.6, 1.75), (-1.3, -3.6, 1.75)], [(0, 1, 2, 3)]); [h.tube('steel', [(s * 1.3, -3.6, .06), (s * 1.3, -3.6, 1.75)], .035, 5) for s in (-1, 1)]; c, t = math.cos(a), math.sin(a)
        for key, (V, F) in h.d.items(): g.add(key, [(x + p_ * c - q * t, y + p_ * t + q * c, z) for p_, q, z in V], F)
    tx, ty = -88.6, -39.0; g.cbox('metal@.02', tx, ty, .72, 1.8, .9, .05); [g.tube('steel', [(tx + a * .8, ty + b * .35, .06), (tx + a * .8, ty + b * .35, .72)], .03, 4) for a, b in quad4()]; [g.lathe(k, tx + q, ty + e, [(.06, .77), (.06, 1.0), (.03, 1.1)], 6) for k, q, e in (('oak', -.4, .1), ('awnred', .2, -.2), ('leaf', .5, .15))]
    for x, y, a in ((tx - 1.8, ty, 0), (tx + 1.8, ty + .2, math.pi), (tx - .2, ty - 1.5, 1.5), (-91.4, -34.4, -.6)): c, t = math.cos(a), math.sin(a); g.cbox('chair', x, y, .46, .62, .62, .06, a); g.cbox('chair', x - .32 * c, y - .32 * t, .5, .06, .62, .62, a); [g.tube('steel', [(x + p_ * .26, y + q * .26, .06), (x - p_ * .26, y + q * .26, .48)], .025, 4) for p_, q in quad4()]
    g.lathe('iron', -91.6, -37.6, [(.05, .7), (.34, .8), (.40, 1.0), (.36, 1.2), (.10, 1.35), (.04, 1.42)], 14); [g.tube('steel', [(-91.6 + .15 * math.cos(q), -37.6 + .15 * math.sin(q), .8), (-91.6 + .42 * math.cos(q), -37.6 + .42 * math.sin(q), .06)], .03, 4) for q in (.5, 2.6, 4.7)]
    for (a, b) in (((-98.2, -41.6), (-91.2, -41.0)),):                          # 晾衣绳
        for q in (a, b): g.tube('wood', [(*q, 0), (*q, 2.5)], .06, 6)
        g.tube('iron', [(*a, 2.4), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2.2), (*b, 2.4)], .02, 4)
        for i in range(8): t = .08 + i * .115; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; k = ('awnred', 'clo2', 'truckw', 'clo4', 'awnred', 'clo3', 'truckw', 'clo5')[i]; g.add(k, [(x, y, 2.3), (x + .58, y + .05, 2.28), (x + .54, y - .08, 1.35), (x + .04, y - .1, 1.32)], [(0, 1, 2, 3)])
    poles = [(-113.0, -15.0), (-90.0, -15.4), (-69.6, -15.0)]
    for x, y in poles: g.tube('wood', [(x, y, 0), (x, y, 8.6)], [.17, .12], 8); [g.cbox('wood', x, y, z, .14, 2.2, .14) for z in (7.4, 8.1)]
    for (a, b), (c, d) in zip(poles, poles[1:]):
        for e in (-.95, .95):
            for z in (7.6, 8.3): g.tube('iron', [(a + (c - a) * t, b + (d - b) * t + e, z - 1.2 * 4 * t * (1 - t)) for t in [i / 10 for i in range(11)]], .022, 4)
    SEAT.update({'伊雷妮': (-96.0, -33.6, .06), '索默尔': (-82.6, -33.6, .06)}); SIGN['卡车互助会'] = (-91.0, -53.2, 0); return g

# ───────── 填街区的普通楼 ─────────
KINDS = (('lime', 'limel'), ('grey', 'greyl'), ('brickd', 'limel'), ('lime', 'limel'), ('brick', 'limel'), ('limed', 'lime'), ('grey', 'greyl'), ('brickd', 'greyl'))
def plain_house(g, r, x0, y0, x1, y1, h, faces, shop=False, k=None):
    a, t = k or r.choice(KINDS); core(g, a, x0, y0, x1, y1, 0, h, .5); base = 3.9 if h > 7 else 0; style = r.choice((0, 0, 1, 2)); fl = max(1, round((h - base - .7) / 3.3)); fh = (h - base - .3) / fl
    for f in faces:
        P, u0, u1 = {'s': (south(y0), x0, x1), 'e': (east(x1), y0, y1), 'w': (west(x0), y0, y1)}[f]; n = max(1, round((u1 - u0) / (2.5 if style != 2 else 3.4)))
        if base:
            m = max(1, round((u1 - u0) / 4.2)); openings(g, a, P, u0, u1, 0, base, m, (u1 - u0) / m * .74, 2.7, .55, .5, style == 1, 's0' if f == 's' else 'w0', r, .8, bars=(1, 0), sill=False); bx(g, t + '@.04', P, u0, u1, -.1, .2, base - .25, base + .1)
            if f == 's' and shop and r.random() < .75: awning(g, r.choice(('awnred', 'awncream', 'awngreen', 'awncream')), u0 + .5, u1 - .5, y0 - .05, base - .3, 1.5, .7, .25)
        for j in range(fl): z = base + j * fh; openings(g, a, P, u0, u1, z, z + fh + (.3 if j == fl - 1 else 0), n, 1.15 if style != 2 else 2.0, min(fh * .60, 2.1), z + fh * .22, .34, style == 1 and j == fl - 1, 'wx', r, .13, trim=t if style != 2 else None, bars=(1, 1), sill=True)
    cornice(g, t, x0 + .05, y0, x1 - .05, y1, h, .42 + .15 * r.random(), .4, .35 if r.random() < .6 else 0, a); parapet(g, a, x0, y0, x1, y1, h + .38, r.uniform(.5, .95), .36, t); S = r.sample(('ac', 'ac2', 'vent', 'hatch', 'sky', 'pipe', 'chim', 'vent', 'dish', 'duct', 'ac2'), 3 + (x1 - x0 > 9)); rooftop(g, r, x0 + .3, y0 + .3, x1 - .3, y1 - .3, h + .44, (['tank'] if h > 11 and r.random() < .4 else []) + S, r.choice(('roof', 'roof', 'roofd', 'roofb')))
def split(r, a, b, s): n = max(1, round((b - a) / s)); q = [r.uniform(.75, 1.35) for _ in range(n)]; o = [a]; [o.append(o[-1] + (b - a) * v / sum(q)) for v in q]; return o
def block(seed, x0, y0, x1, y1, h, shop=False, deep=8.0):
    """一个街区：沿街四面排满，中间留天井；南面矮一点、北面高一点。只做镜头看得见的墙"""
    g = G(); r = random.Random(seed); side = 'e' if (x0 + x1) / 2 < -2 else 'w'; g.box('yard', x0, y0, -.02, x1, y1, .05); X = split(r, x0, x1, 9.5); hh = lambda f: h * f * r.choice((1, 1, .94, 1.06, 1.22, .84))
    for rowy, f in (((y0, y0 + deep), .86), ((y1 - deep, y1), 1.12)):
        X = split(r, x0, x1, 9.5)
        for i, (a, b) in enumerate(zip(X, X[1:])): plain_house(g, r, a, rowy[0], b, rowy[1], hh(f), 's' + (side if (i == len(X) - 2 if side == 'e' else i == 0) or r.random() < .5 else ''), shop and rowy[0] == y0)
    if y1 - y0 > 2 * deep + 7:
        for a, b in ((x0, x0 + deep), (x1 - deep, x1)):
            Y = split(r, y0 + deep, y1 - deep, 9.5)
            for c, d in zip(Y, Y[1:]): plain_house(g, r, a, c, b, d, hh(1), side)
        for _ in range(3): thing(g, 'vent', r.uniform(x0 + deep + 1, x1 - deep - 1), r.uniform(y0 + deep + 1, y1 - deep - 1), .05, r)
    return g
def tower(seed, x, y, w, d, top, k, t):
    g = G(); r = random.Random(seed); z = 0
    for f, e in ((1.18, .30), (1.0, .66), (.78, .86), (.54, 1.0)): a, b = w * f / 2, d * f / 2; tier(g, k, t, x - a, y - b, x + a, y + b, z, top * e, max(3, round(2 * a / 2.9)), max(3, round(2 * b / 2.9)), 'wx', r, .16, band=1); z = top * e + .45
    thing(g, 'tank', x, y, z, r); return g

def tree(g, r, x, y, s=1.0):
    """一棵街树：树干加七八团叶子"""
    g.tube('wood', [(x, y, 0), (x + .1, y, 2.2 * s)], [.16 * s, .11 * s], 6)
    for i in range(9): a, q = r.uniform(0, 6.3), r.uniform(0, 1.15) * s; R = r.uniform(.75, 1.15) * s; X, Y, z = x + q * math.cos(a), y + q * math.sin(a), (2.6 + r.uniform(0, 1.6)) * s; g.lathe(r.choice(('tree1', 'tree2')), X, Y, [(R * .4, z - R * .8), (R * .92, z - R * .3), (R, z + R * .1), (R * .7, z + R * .62), (.03, z + R * .95)], 8)
def greens(tall=False):
    """天井里的树、门前的街树"""
    g = G(); r = random.Random(91)
    for x0, y0, x1, y1, n in ((23, -82, 41, -69, 7), (72, -86, 108, -75, 8), (-122, -102, -94, -74, 7), (-62, 144, -24, 162, 8), (23, 138, 62, 158, 8), (-122, 72, -86, 116, 9), (-66, -98, -60, -96, 0)) if tall else ((23, -82, 41, -67, 7), (72, -86, 108, -75, 8), (-126, -86, -93, -70, 6), (23, 75, 50, 91, 6), (80, 77, 118, 91, 7), (-120, 76, -92, 92, 5), (-62, 77, -24, 93, 7)):
        for _ in range(n): tree(g, r, r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(.9, 1.35))
    for x, y in ((55.5, -20), (55.5, -28), (55.5, -36), (79, 21), (79, 29), (79, 37), (112, -20), (112, -32), (-14.6, -23), (-14.6, -33), (-14.6, -45), (-14.6, -57)): tree(g, r, x, y, r.uniform(.85, 1.05)); g.box('soil', x - .8, y - .8, 0, x + .8, y + .8, .03)
    return g

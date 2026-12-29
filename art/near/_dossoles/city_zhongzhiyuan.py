"""种植园。照 references/near/bolivar/Avg_bg_75_mini01_plantation.png 搭：左后方白墙红褐折顶的谷仓、三根圆筒粮仓，右边白顶敞棚、白栅栏、墨绿方顶凉亭，前面一垄垄的菜地。
田和路放在 (u, v) 里：u 沿垄 (0.94,-0.34)，v 朝北偏东，正对太阳；低光横扫过垄，朝北的缓坡亮、沟暗。"""
from citykit import *
MAT = {
    'white': ('#e8e2d4', .75, 0), 'white2': ('#cfc7b6', .8, 0), 'cream': ('#d9c79c', .8, 0), 'trim': ('#f0eadc', .7, 0),
    'roof': ('#8f5848', .8, 0), 'roof2': ('#814d40', .85, 0), 'roof3': ('#9d6555', .8, 0), 'crease': ('#b39080', .8, 0), 'door': ('#7c5c44', .85, 0), 'hay': ('#c8984c', .8, 0), 'pane': ('#3a3a3c', .4, 0), 'glow': ('#ffc98a', .7, 1.9),
    'silo': ('#a89c80', .7, 0), 'silo2': ('#9a8e73', .75, 0), 'seam': ('#7d735d', .85, 0), 'metal': ('#7f7a6e', .5, 0), 'metal2': ('#656158', .55, 0), 'dome': ('#c4c0b4', .45, 0), 'rim': ('#e8c49a', .5, .38),
    'gaz': ('#1f4a38', .6, 0), 'gaz2': ('#2c6049', .6, 0), 'wood': ('#8a6a4c', .85, 0), 'iron': ('#4b4540', .7, 0), 'rust': ('#8a4a34', .8, 0),
    'soil': ('#7d543a', .95, 0), 'soil2': ('#8b5d42', .95, 0), 'furrow': ('#403018', 1, 0), 'road': ('#b99a74', .9, 0), 'yard2': ('#97784f', .95, 0), 'rut': ('#a48662', .95, 0), 'hose': ('#cfc4b0', .8, 0),
    'grass': ('#655a30', 1, 0), 'grass2': ('#876a3e', 1, 0), 'dirt': ('#7c5539', 1, 0), 'straw': ('#c98f60', .95, 0),
    'leaf': ('#779f4b', .7, 0), 'leaf2': ('#547838', .75, 0), 'leafy': ('#b5b03c', .7, 0), 'tip': ('#a4b254', .7, 0.04), 'tipl': ('#e0b878', .7, .24), 'soill': ('#dfa67c', .9, 0.16), 'purp': ('#6b3440', .8, 0), 'purp2': ('#93504c', .8, 0), 'bush': ('#40592f', .85, 0), 'bush2': ('#5a7c3e', .8, 0),
    'ripe': ('#cd8a62', .85, 0), 'ripe2': ('#e6b596', .85, 0.05), 'ripe3': ('#8d5a44', .9, 0), 'tree': ('#3e5530', .95, 0), 'tree2': ('#5a7640', .9, 0), 'trunk': ('#5a4838', .95, 0)}

UX, UY = .94, -.34
P = lambda u, v: (u * UX - v * UY, u * UY + v * UX)                          # (u, v) → (x, y)
noise = lambda x, y: (math.sin(x * 3.1 + y * 1.7 + .6) + math.sin(x * -2.3 + y * 4.1 + 2.1) + math.sin(x * 6.3 + y * 5.2 + 4.0) * .6 + math.sin(x * 8.9 - y * 7.1 + 1.2) * .4) / 3
reach = lambda x, y: math.hypot((x - .01) / 1.02, (y + .03) / .93) + .13 * noise(x * 1.9 + 3, y * 1.9 + 1) + .035 * noise(x * 7, y * 7)          # 离中心多远，1 是边缘，边是歪的
LAND = lambda e: .008 - .020 * max(0, min(1, (e - .78) / .26)) ** 1.6       # 比周围抹平的地高一线，到边上沉下去

class Loc:
    """局部坐标：先在原点搭好，再转 a 放到 (x, y)"""
    def __init__(s, m, x, y, a=0): s.m, s.x, s.y, s.c, s.s = m, x, y, math.cos(a), math.sin(a)
    def T(s, p): return (s.x + s.c * p[0] - s.s * p[1], s.y + s.s * p[0] + s.c * p[1], p[2])
    def add(s, k, v, f): s.m.add(k, [s.T(p) for p in v], f)
    def box(s, k, x, y, z, w, d, h, tw=1., td=1.):
        a, b = w / 2, d / 2; s.add(k, [(x + i * a, y + j * b, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x + i * a * tw, y + j * b * td, z + h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    def ext(s, k, prof, x0, x1):
        """把 (y, z) 剖面从 x0 拉到 x1；剖面从 +X 看是逆时针"""
        n = len(prof); s.add(k, [(x, y, z) for x in (x0, x1) for y, z in prof], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

SX, SY = math.sin(math.radians(20)), math.cos(math.radians(20)); TALL = []    # 挡光的东西：(x, y, 半径, 高)，太阳离地 9 度
def sunny(x, y, z=.03):
    """这一点晒不晒得到太阳（只算庄院自己挡的）"""
    for ox, oy, R, h in TALL:
        d = (ox - x) * SX + (oy - y) * SY
        if d > 0 and z + .158 * (d - R * .5) < h and abs((ox - x) * SY - (oy - y) * SX) < R: return False
    return True

# ---------- 房子 ----------
def barn(m, r, x, y, a, L, W, hw, hb, hr, front, side=0, glow=(), base=None, cup=1):
    """折两道坡的谷仓，脊沿局部 X。hw 墙头、hb 折点、hr 脊；front 是哪头的山墙给人看（±1）；side 是朝南长墙上的窗数"""
    q = Loc(m, x, y, a); w = W / 2; b = w * .60; o = .016; e = .014; t = .013
    q.ext('white', [(-w, -.3), (w, -.3), (w, hw), (b - .004, hb - .006), (0, hr - .008), (-b + .004, hb - .006), (-w, hw)], -L / 2, L / 2)
    if base: q.box(base, 0, 0, -.3, L + .006, W + .006, .3 + hw * .58)
    n = max(3, round(L / .052)); X = [-L / 2 - o + (L + 2 * o) * i / n for i in range(n + 1)]
    for s in (-1, 1):
        for i in range(n):                                                      # 屋面一块块拼，深浅略不同
            for j, (p0, p1) in enumerate((((w + e, hw - .014), (b, hb)), ((b, hb), (0, hr)))):
                k = r.choice(('roof', 'roof', 'roof2', 'roof3' if j else 'roof2')); pr = [(s * p0[0], p0[1]), (s * p0[0], p0[1] + t), (s * p1[0], p1[1] + t), (s * p1[0], p1[1])]; q.ext(k, pr if s < 0 else pr[::-1], X[i], X[i + 1])
        for _ in range(int(L * 46) if side else 0):                                            # 晒褪、补过的铁皮：顺坡的一小条一小条
            j = r.random() < .45; p0, p1 = ((b, hb), (0, hr)) if j else ((w + e, hw - .014), (b, hb)); f0 = r.uniform(0, .4); f1 = f0 + r.uniform(.35, .58); c = r.uniform(-L / 2, L / 2 - .02); y0, z0, y1, z1 = p0[0] + (p1[0] - p0[0]) * f0, p0[1] + (p1[1] - p0[1]) * f0 + t, p0[0] + (p1[0] - p0[0]) * f1, p0[1] + (p1[1] - p0[1]) * f1 + t
            pr = [(s * y0, z0 - .004), (s * y0, z0 + .0018), (s * y1, z1 + .0018), (s * y1, z1 - .004)]; q.ext(r.choice(('roof3', 'roof3', 'roof')), pr if s < 0 else pr[::-1], c, c + r.uniform(.006, .014))
        for sx in (-1, 1):                                                      # 山墙封檐板：白，厚一点，接光
            for p0, p1 in (((w + e, hw - .016), (b, hb)), ((b, hb), (0, hr))):
                pr = [(s * p0[0], p0[1] - .003), (s * p0[0], p0[1] + t + .005), (s * p1[0], p1[1] + t + .005), (s * p1[0], p1[1] - .003)]; q.ext('trim', pr if s < 0 else pr[::-1], *sorted((sx * (L / 2 + o - .002), sx * (L / 2 + o + .010))))
        pr = [(s * (b - .006), hb + t), (s * (b + .007), hb + t - .006), (s * (b + .007), hb + t + .003), (s * (b - .006), hb + t + .008)]; q.ext('crease', pr if s > 0 else pr[::-1], -L / 2 - o, L / 2 + o)      # 折线上一道浅边
    q.box('trim', 0, 0, hr + t - .006, L + 2 * o, .018, .012)                  # 脊
    for i in range(cup): c = (i - (cup - 1) / 2) * L * .42; q.box('white', c, 0, hr + .004, .030, .030, .034); q.box('roof2', c, 0, hr + .038, .040, .040, .018, .15, .15)
    if front:                                                                   # 山墙：大门、窗、干草门
        g = lambda k, yy, z, wd, h, d=.006: q.box(k, front * (L / 2 + d / 2), yy, z, d, wd, h)
        g('trim', 0, 0, W * .36, hw * .88, .006); g('door', 0, 0, W * .31, hw * .82, .009); g('pane', 0, 0, .010, hw * .80, .0105)
        g('hay', 0, hb - .012, W * .17, hr - hb - .004, .008)
        for s in (-1, 1): g('glow' if s in glow else 'pane', s * W * .33, hw * .34, .024, .026, .008); g('pane', s * W * .24, hw + .012, .026, .028, .008); g('hay', s * W * .24 + .019, hw + .012, .008, .028, .009)
        q.box('white2', front * (L / 2 + .004), 0, hw - .004, .012, W, .008)
    for i in range(side):
        c = (i - (side - 1) / 2) * L / side * .92; big = side > 3 and i == side // 2 + 1
        if big: q.box('door', c, -w - .004, 0, .050, .010, hw * .80)
        else: q.box('trim', c, -w - .003, hw * .34, .034, .008, .036); q.box('glow' if i in glow else 'pane', c, -w - .006, hw * .34 + .005, .024, .006, .026)
def cottage(m, r, x, y, a, L, W, h, k='white', glow=1):
    q = Loc(m, x, y, a); w = W / 2; hr = h + W * .42; o = .014; q.ext(k, [(-w, -.3), (w, -.3), (w, h), (0, hr - .006), (-w, h)], -L / 2, L / 2)
    for s in (-1, 1):
        pr = [(s * (w + o), h - .012), (s * (w + o), h), (0, hr + .010), (0, hr - .002)]; q.ext('roof3' if s > 0 else 'roof', pr if s < 0 else pr[::-1], -L / 2 - o, L / 2 + o)
    q.box('trim', 0, 0, hr + .003, L + 2 * o, .013, .010); q.box('white2', L * .28, W * .12, h, .020, .020, hr - h + .026)
    for i in (-1, 0, 1): q.box('door' if i == 0 else 'glow' if (i > 0) == (glow > 0) and glow else 'pane', i * L * .30, -w - .003, 0 if i == 0 else h * .38, .024, .006, h * .72 if i == 0 else .026)
def silo(m, r, x, y, R, h, metal=0, chute=1):
    n = 28; C = lambda R, z, j=0: [(x + R * (1 - (.055 if metal and (i // 2) % 2 else 0)) * math.sin(i * math.tau / n), y + R * (1 - (.055 if metal and (i // 2) % 2 else 0)) * math.cos(i * math.tau / n), z) for i in range(n)]
    def band(k, R0, z0, R1, z1, only=None):
        for i in range(n):
            j = (i + 1) % n; kk = k if not only else only(i); a, b = C(R0, z0), C(R1, z1); m.add(kk, [a[i], a[j], b[j], b[i]], [(1, 0, 3, 2)])
    hb = h - R * .92; z = 0; band('metal2' if metal else 'silo2', R, -.3, R, 0)
    if metal: band('metal', R, 0, R, hb, lambda i: 'metal2' if (i // 2) % 2 else 'metal')
    else:
        k = 0
        while z < hb - .01: d = min(hb, z + .046); band('silo' if k % 3 else 'silo2', R, z, R, d - .009); band('seam', R * .965, d - .009, R * .965, d); z = d; k += 1
    band('dome', R * 1.05, hb - .006, R * 1.05, hb + .010); A = [(R * 1.05 * math.cos(t * math.pi / 10), hb + .010 + R * .95 * math.sin(t * math.pi / 10)) for t in range(6)]
    for (r0, z0), (r1, z1) in zip(A, A[1:]): band('dome', r0, z0, max(r1, .002), z1)
    if chute:                                                                   # 东侧那道浅色的铁皮筒，官方图里就有：一条亮边
        t = math.radians(122); q = Loc(m, x + (R + .006) * math.sin(t), y + (R + .006) * math.cos(t), math.pi / 2 - t + math.pi / 2); q.box('rim', 0, 0, -.1, .017, .020, .1 + hb + R * .30); q.box('metal2', -.014, 0, -.1, .010, .016, .1 + hb + R * .1)
def shed(m, x, y, a, L, W, h):
    """只有柱子和顶的白色长棚"""
    q = Loc(m, x, y, a); w = W / 2; hr = h + W * .16
    for i in range(5):
        c = (i - 2) * L * .225
        for s in (-1, 1): q.box('iron', c, s * w * .78, -.2, .010, .010, .2 + h)
        q.box('iron', c, 0, h - .014, .008, W * .8, .010)
    for s in (-1, 1): pr = [(s * w, h - .004), (s * w, h + .008), (0, hr + .012), (0, hr)]; q.ext('trim' if s > 0 else 'white', pr if s < 0 else pr[::-1], -L / 2, L / 2)
    for s, i in [(s, i) for s in (-1, 1) for i in range(1, 6)]: c = -L / 2 + L * i / 6; pr = [(s * w, h + .006), (s * w, h + .0095), (0, hr + .0135), (0, hr + .010)]; q.ext('white2', pr if s < 0 else pr[::-1], c - .004, c + .004)
    q.box('trim', 0, 0, hr + .006, L, .014, .010); q.box('rust', -L * .2, .01, 0, .06, .05, .022); q.box('cream', L * .16, 0, 0, .08, .05, .026)
def gazebo(m, x, y, a, w, h):
    q = Loc(m, x, y, a); q.box('trim', 0, 0, -.1, w * 1.30, w * 1.22, .112); b = w / 2 - .008
    for i in (-1, 1):
        for j in (-1, 1): q.box('trim', i * b, j * b, 0, .010, .010, h)
    q.box('gaz2', 0, 0, h - .018, w + .004, w + .004, .020); q.box('gaz', 0, 0, h + .002, w + .010, w + .010, w * .50, .03, .03)
    for i in (-1, 1):                                                         # 四道脊压一条浅边
        for j in (-1, 1): p, t = q.T((i * (w / 2 + .004), j * (w / 2 + .004), h + .001)), q.T((0, 0, h + w * .50 - .002)); m.beam('gaz2', p, t, .008, .005)
    q.box('wood', 0, -.01, .012, .050, .030, .026)
    for s in (-1, 1): q.box('trim', s * .052, -.01, .012, .024, .026, .014); q.box('trim', s * .066, -.01, .020, .006, .026, .026)
def tractor(m, x, y, a):
    q = Loc(m, x, y, a); q.box('rust', .016, 0, .014, .040, .024, .020); q.box('iron', -.014, 0, .012, .026, .030, .040); q.box('rust', -.014, 0, .052, .032, .036, .006)
    for c, R in ((-.018, .020), (.030, .013)):
        for s in (-1, 1): v = [(c + R * math.cos(i * .785), s * .022 + o, R + R * math.sin(i * .785)) for o in (-.005, .005) for i in range(8)]; q.add('pane', v, [tuple(range(8))[::-1], tuple(range(8, 16))] + [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)])
def fence(m, pts, skip=()):
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, round(L / .062)); a = math.atan2(q[1] - p[1], q[0] - p[0])
        for j in range(n + 1): t = j / n; m.box('trim', p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, -.05, .012, .012, .096, a)
        if i not in skip:
            for z in (.010, .029): m.beam('trim', (*p, z), (*q, z), .008, .011)

# ---------- 树和庄稼 ----------
def blob(m, r, k, x, y, z, s, h, n=6, top=.5):
    """不规则的一团叶子"""
    a = r.uniform(0, 2); J = lambda f, q: [(x + s * f * r.uniform(.78, 1.22) * math.cos(a + i * math.tau / n), y + s * f * r.uniform(.78, 1.22) * math.sin(a + i * math.tau / n), z + h * q * r.uniform(.85, 1.15)) for i in range(n)]
    m.add(k, J(.62, 0) + J(1, .38) + J(top, .82) + [(x + s * r.uniform(-.2, .2), y + s * r.uniform(-.2, .2), z + h)], [(g * n + i, g * n + (i + 1) % n, g * n + n + (i + 1) % n, g * n + n + i) for g in (0, 1) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)])
def tree(m, r, x, y, s, h):
    m.box('trunk', x, y, -.05, s * .22, s * .22, .05 + h * .45); n = 17
    for i in range(n): a = i * 2.4 + r.uniform(-.3, .3); d = s * (.12 + .80 * (i / n) ** .55) * (1 if i else 0); f = 1 - d / s * .8; blob(m, r, 'tree2' if r.random() < .22 + .4 * f * (math.sin(a) > -.2) else 'tree', x + d * math.cos(a), y + d * math.sin(a), h * (.20 + .44 * f) * r.uniform(.85, 1.12), s * r.uniform(.27, .40), h * r.uniform(.26, .36), 6, .6)
def tuft(m, r, ks, x, y, z, R, H, n):
    """一棵叶菜：几片向外翻的长叶子。ks = (朝南背光的, 中间的, 朝北透亮的)"""
    a = r.uniform(0, 6.28)
    for i in range(n):
        t = a + i * math.tau / n + r.uniform(-.25, .25); c, s = math.cos(t), math.sin(t); L = R * r.uniform(.8, 1.25); w = L * r.uniform(.22, .32); hh = H * r.uniform(.75, 1.25); f = lambda d, o, q: (x + c * d - s * o, y + s * d + c * o, z + q); k = s + r.uniform(-.45, .45)
        c_ = ks[0] if k < -.25 else ks[1] if k < .45 else ks[2]; V = [f(L * .06, 0, 0), f(L * .42, -w, hh * .80), f(L * .40, 0, hh * .66), f(L * .42, w, hh * .80), f(L * .80, -w * .8, hh * .92), f(L * .80, 0, hh * .80), f(L * .80, w * .8, hh * .92), f(L * 1.15, 0, hh * .50)]
        if c_ == 'tipl': m.add('tip', V, [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2)]); m.add('tipl', V, [(2, 5, 6, 3), (4, 7, 5), (5, 7, 6)])
        else: m.add(c_, V, [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3), (4, 7, 5), (5, 7, 6)])
def plume(m, r, x, y, z, R, H):
    """熟透的粉橙作物：一蓬散开的细穗，外圈暗、当中和朝北的亮"""
    for i in range(12):
        a = i * 2.4 + r.uniform(-.3, .3); d = R * (.15 + .85 * (i / 12) ** .6); cx, cy = x + d * math.cos(a), y + d * math.sin(a); w = R * r.uniform(.20, .30); h = H * r.uniform(.7, 1.15) * (1.1 - .45 * d / R); lx, ly = d * .55 * math.cos(a), d * .55 * math.sin(a); b = r.uniform(0, 2); q = math.sin(a) * d / R + r.uniform(-.6, .6)
        v = [(cx + w * .5 * math.cos(b + j * 2.094), cy + w * .5 * math.sin(b + j * 2.094), z) for j in range(3)] + [(cx + lx * .6 + w * math.cos(b + j * 2.094), cy + ly * .6 + w * math.sin(b + j * 2.094), z + h * .62) for j in range(3)] + [(cx + lx, cy + ly, z + h)]
        m.add('ripe3' if q < -.40 else 'ripe' if q < .22 else 'ripe2', v, [(j, (j + 1) % 3, 3 + (j + 1) % 3, 3 + j) for j in range(3)] + [(3 + j, 3 + (j + 1) % 3, 6) for j in range(3)])

def field(m, r, quad, kind, pitch, h, da=0, lim=1.0):
    """一块田。quad 是 (u, v) 四角；垄沿 u 走、转 da 弧度；垄是南陡北缓的一道土脊，低光照亮朝北的缓坡"""
    Q = [P(*c) for c in quad]; cx, cy = sum(p[0] for p in Q) / 4, sum(p[1] for p in Q) / 4; a = math.atan2(UY, UX) + da; c, s = math.cos(a), math.sin(a); W = lambda u, v: (cx + c * u - s * v, cy + s * u + c * v)
    loc = [((x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c) for x, y in Q]; v0, v1 = min(p[1] for p in loc), max(p[1] for p in loc); u0, u1 = min(p[0] for p in loc), max(p[0] for p in loc); st = .024; n = max(1, round((v1 - v0) / pitch)); p = (v1 - v0) / n
    for i in range(n):
        v = v0 + (i + .5) * p; j0, j1 = r.uniform(0, .045), r.uniform(0, .045); S = []; run = []; k = int((u1 - u0) / st)
        for j in range(k + 1):
            u = u0 + j * st; x, y = W(u, v); ok = inside((u, v), loc) and inside((u - j0, v), loc) and inside((u + j1, v), loc) and reach(x, y) < lim
            if ok: run.append(u)
            if run and (not ok or j == k): S.append(run); run = []
        for run in S:
            if len(run) < 3: continue
            ph = r.uniform(0, 9); hz = lambda u: h * (1 + .22 * math.sin(u * 61 + ph) + .14 * math.sin(u * 137 + ph * 2)); V = []; m_ = len(run)
            f0, f1 = W(run[0] - .01, v - p * .55), W(run[-1] + .01, v - p * .55); f2, f3 = W(run[-1] + .01, v + p * .55), W(run[0] - .01, v + p * .55)
            cut = [run[t] for t in range(0, m_ - 1, 4)] + [run[-1]]                  # 沟底：深色，分段铺，好跟着地势沉下去
            for ua, ub in zip(cut, cut[1:]): m.add('furrow', [(*W(ua, v - p * .55), .0015), (*W(ub, v - p * .55), .0015), (*W(ub, v + p * .55), .0015), (*W(ua, v + p * .55), .0015)], [(0, 1, 2, 3)])
            [use(*W(u, v), p * .5) for u in run]
            for t, u in enumerate(run): e = min(1, (min(t, m_ - 1 - t) + .15) / 1.5); z = hz(u) * e; w = 1 + .10 * math.sin(u * 47 + ph); V += [(*W(u, v - p * .43 * w), .001), (*W(u, v - p * .27), z * .82 + .001), (*W(u, v - p * .14), z + .001), (*W(u, v + p * .12), z * .62 + .001), (*W(u, v + p * .40 * w), .001)]
            m.add('soil2' if (i + int(ph)) % 3 == 0 else 'soil', V, [(5 * t + g, 5 * t + 5 + g, 5 * t + 6 + g, 5 * t + 1 + g) for t in range(m_ - 1) for g in range(4)])
            if kind == 'bare' or r.random() < .5:                                   # 晒得到的地方，垄顶压一道断断续续的亮边
                for t in range(m_ - 1):
                    A, B = V[5 * t + 2], V[5 * t + 7]; C_, D_ = V[5 * t + 3], V[5 * t + 8]
                    if math.sin(run[t] * 23 + ph) > -.55 and sunny(A[0], A[1], A[2]): f = .42; up = lambda a, b: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f + .001); m.add('soill', [(A[0], A[1], A[2] + .001), (B[0], B[1], B[2] + .001), up(B, D_), up(A, C_)], [(0, 1, 2, 3)])
            u = run[0] + .012; top = lambda u: hz(u) * .8
            while u < run[-1] - .008:
                x, y = W(u, v - p * .10 + r.uniform(-.004, .004)); z = top(u); sun = sunny(x, y, z + .02); lit = sun and math.sin(u * 11 + ph) + .7 * math.sin(u * 27 + ph * 3) > -.45; T_ = 'tipl' if lit and r.random() < .85 else 'tip'
                if kind == 'broad': R = p * r.uniform(.40, .54); miss = noise(x * 7 + 2, y * 7) < -.62; miss or tuft(m, r, ('leaf2', 'leafy', 'leafy') if r.random() < (.75 if i % 6 == 2 else .05) else ('leaf2', 'leaf', T_), x, y, z, R, R * .95, 9); u += p * r.uniform(.56, .70)
                elif kind == 'lettuce': R = p * r.uniform(.36, .44); r.random() < .95 and tuft(m, r, ('purp', 'purp', 'purp2') if i % 3 == 1 else ('leaf', 'leafy', T_) if i % 3 == 0 else ('leaf2', 'leaf', T_), x, y, z, R, R * .85, 8); u += p * r.uniform(.66, .76)
                elif kind == 'low': R = p * r.uniform(.36, .48); r.random() < .92 and tuft(m, r, ('bush', 'leaf2', T_ if lit else 'leaf'), x, y, z, R, R * .70, 7); u += p * r.uniform(.46, .60)
                elif kind == 'coffee': R = p * r.uniform(.32, .40); r.random() < .95 and (blob(m, r, 'bush', x, y, z * .4, R, .046 * r.uniform(.8, 1.2), 7), tuft(m, r, ('bush', 'bush2', 'tipl' if lit and r.random() < .8 else 'leaf'), x, y, z * .4 + .022, R * .95, .024, 7)); u += R * r.uniform(1.5, 1.9)
                elif kind == 'ripe': R = p * r.uniform(.33, .42); plume(m, r, x, y, z * .4, R, .044 * r.uniform(.8, 1.2)); u += R * r.uniform(1.05, 1.4)
                elif kind == 'bare': r.random() < .08 and tuft(m, r, ('leaf2', 'leaf', 'leaf'), x, y, z, p * .24, p * .24, 5); u += .05
                else: break

# ---------- 地面和路 ----------
def ground(m):
    """一整张薄皮：草和土混着，离中心越远越低，边自己沉进外面的田里"""
    g = .030; I = range(-42, 43); J = range(-42, 36); G = {(i, j): (i * g + .3 * g * math.sin(j * 2.1 + i), j * g + .3 * g * math.sin(i * 1.7 + j * .6)) for i in I for j in J}; E = {q: reach(*p) for q, p in G.items()}
    for k in ('grass', 'grass2', 'dirt'):
        V, F, ix = [], [], {}
        for i in I[:-1]:
            for j in J[:-1]:
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; x, y = G[i, j]; t = noise(x * 2.6 + 1, y * 3.1 + 5) + .5 * noise(x * 9, y * 9)
                if min(E[c] for c in q) > 1.12 or ('grass2' if t > .22 else 'dirt' if t < -.42 else 'grass') != k: continue
                for c in q:
                    if c not in ix: ix[c] = len(V); V.append((*G[c], -.004 - 1.2 * max(0, E[c] - 1.0)))
                F.append(tuple(ix[c] for c in q))
        m.add(k, V, F)
def bend(L, n=6):
    Q = [L[0]] + L + [L[-1]]; o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; o += [tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)) for t in (k / n for k in range(n))]
    return o + [L[-1]]
def strip(m, r, k, pts, w, z, jag=.12, st=.05):
    """一条贴地的路，边是毛的"""
    L = [(p, q) for p, q in zip(pts, pts[1:])]; V = []
    for (x0, y0), (x1, y1) in L:
        d = math.hypot(x1 - x0, y1 - y0); n = max(1, round(d / st)); nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        for i in range(n + (x1 == pts[-1][0] and y1 == pts[-1][1])):
            t = i / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if reach(x, y) > 1.02: continue
            a, b = (w / 2 * (1 + r.uniform(-jag, jag)) for _ in (0, 1)); V.append(((x - nx * a, y - ny * a, z), (x + nx * b, y + ny * b, z)))
    m.add(k, [p for q in V for p in q], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(V) - 1)])
ROADS = [(bend([P(-1.10, -.060), P(-.6, -.098), P(0, -.10), P(.5, -.105), P(1.1, -.075)]), .080), (bend([P(-.06, -.10), P(-.050, -.45), P(-.080, -.75), P(-.10, -1.05)]), .056), (bend([P(-.05, -.10), P(.06, .02), (.12, .14), (.10, .26), (.06, .34)]), .056)]
def roads(m, r):
    for L, w in ROADS:
        strip(m, r, 'road', L, w, .003, .14, .03); D = [(q[0] - p[0], q[1] - p[1]) for p, q in zip(L, L[1:])]; D.append(D[-1])
        for o in (-.013, .013): strip(m, r, 'rut', [(x - dy / math.hypot(dx, dy) * o, y + dx / math.hypot(dx, dy) * o) for (x, y), (dx, dy) in zip(L, D)], .008, .0042, .5, .03)
    n = 120; Y = []
    for i in range(n): t = i * math.tau / n; f = 1 + .05 * math.sin(t * 5) + .06 * math.sin(t * 9 + 1) + .035 * math.sin(t * 23) + .025 * math.sin(t * 41 + 2); Y.append((-.18 + .66 * math.cos(t) * f, .315 + .150 * math.sin(t) * f - .05 * math.cos(t)))
    for k, g, z in (('yard2', 1.07, .0012), ('road', .97, .002)): m.add(k, [(-.18 + (x + .18) * g, .315 + (y - .315) * (g + (g - 1) * 1.6), z) for x, y in Y], [tuple(range(n))])
def weeds(m, r):
    """田边、墙脚、路边的草：一丛丛，草尖是桃色"""
    for _ in range(5200):
        x, y = r.uniform(-1.08, 1.08), r.uniform(-1.0, .90); e = reach(x, y); c = noise(x * 5, y * 5 + 3)
        if e > 1.04 or c < -.15 or r.random() > .30 + .6 * c or (int(x // .02), int(y // .02)) in USED: continue
        R = r.uniform(.012, .022); tuft(m, r, ('grass', 'grass2', 'straw'), x, y, -.002, R, R * r.uniform(.8, 1.4), 4)
USED = set()
def use(x, y, R):
    for i in range(int((x - R) // .02), int((x + R) // .02) + 1):
        for j in range(int((y - R) // .02), int((y + R) // .02) + 1): USED.add((i, j))

def build(out):
    m = M(); r = random.Random(20); USED.clear(); ground(m); roads(m, r); a = -.10
    for L, w in ROADS:
        for p, q in zip(L, L[1:]): [use(p[0] + (q[0] - p[0]) * t / 4, p[1] + (q[1] - p[1]) * t / 4, w * .45) for t in range(4)]
    for x, y, R in ((-.55, .30, .10), (-.35, .30, .11), (-.12, .28, .11), (.12, .30, .10), (.30, .30, .10), (.68, .34, .17), (-.70, .34, .12), (-.35, .45, .15)): use(x, y, R)
    TALL[:] = [(-.70, .40, .085, .16), (-.70, .30, .085, .16), (-.55, .47, .095, .19), (-.42, .46, .095, .19), (-.29, .45, .095, .19), (-.16, .44, .095, .19), (-.04, .50, .105, .20), (-.05, .32, .105, .20), (.170, .395, .054, .55), (.272, .425, .056, .53), (-.26, .68, .048, .52), (.225, .335, .07, .055), (.43, .53, .09, .13), (.62, .34, .10, .085), (.78, .33, .10, .085)] + [(P(.61, -.235)[0], P(.61, -.235)[1], .095, .15)]
    # 庄院：西北
    barn(m, r, -.70, .345, a - math.pi / 2, .23, .155, .095, .150, .185, 1, 0, (1,), cup=0)
    cottage(m, r, -.875, .43, a - math.pi / 2, .12, .085, .10, 'cream', 0); m.beam('wood', (-.93, .33, .0), (-.915, .40, .07), .020, .010)
    barn(m, r, -.355, .455, a, .50, .19, .085, .165, .222, 0, 6, (1, 4), base='cream', cup=2)
    barn(m, r, -.045, .395, a - math.pi / 2, .30, .215, .095, .175, .238, 1, 0, (-1,), base='cream', cup=1)
    silo(m, r, .170, .395, .054, .55); silo(m, r, .272, .425, .052, .53, 1, 1); silo(m, r, -.26, .68, .046, .52)
    q = Loc(m, .225, .335, a); q.box('white', 0, 0, -.2, .15, .055, .25); q.box('white2', 0, 0, .05, .16, .066, .008); [q.box('pane', (i - 1) * .045, -.029, .018, .026, .006, .020) for i in range(3)]
    tractor(m, -.555, .29, -.5); q = Loc(m, -.475, .285, -.35); q.box('wood', 0, 0, .016, .060, .036, .016); q.box('iron', -.018, 0, 0, .012, .044, .018); q.box('iron', .018, 0, 0, .012, .044, .018)
    shed(m, .70, .34, a, .36, .15, .085); cottage(m, r, .60, .52, a, .15, .09, .062, 'white', 1)
    x, y = P(.61, -.235); gazebo(m, x, y, -.22, .175, .118); use(x, y, .13)
    # 田
    field(m, r, [(-.62, -.045), (-.09, -.045), (-.12, .045), (-.50, .00)], 'low', .050, .014)
    field(m, r, [(.12, -.045), (1.05, -.03), (1.05, .135), (.22, .145)], 'ripe', .066, .020, .02)
    field(m, r, [(.27, .175), (1.05, .160), (1.0, .36), (.35, .32)], 'low', .060, .022, .02)
    field(m, r, [(-.005, -.50), (.47, -.51), (.485, -.155), (-.005, -.155)], 'broad', .068, .022, -.02)
    field(m, r, [(.51, -.70), (1.05, -.60), (1.05, -.345), (.505, -.365)], 'lettuce', .064, .022, .05)
    field(m, r, [(.755, -.33), (1.08, -.32), (1.08, -.145), (.745, -.155)], 'low', .058, .020, .03)
    field(m, r, [(-.03, -1.02), (.50, -1.02), (.48, -.545), (-.025, -.535)], 'bare', .070, .024, -.04)
    field(m, r, [(-.95, -.50), (-.105, -.475), (-.10, -.155), (-1.05, -.145)], 'coffee', .072, .018, .03)
    field(m, r, [(-.80, -1.0), (-.13, -.98), (-.11, -.515), (-.85, -.54)], 'broad', .066, .022, .0)
    strip(m, r, 'hose', [P(-.02, -.518), P(.25, -.522), P(.47, -.532), P(.495, -.45), P(.497, -.30), P(.52, -.17)], .013, .012, .1)
    # 栅栏、牌子、树
    fence(m, [P(.10, -.052), P(.35, -.050), P(.60, -.050), P(1.0, -.040)]); fence(m, [(.40, .235), (.62, .215), (.86, .175)], ()); fence(m, [(-.98, .17), (-.80, .135)])
    x, y = P(.02, -.165); m.box('trim', x, y, 0, .008, .008, .04); m.box('trim', x, y, .038, .036, .012, .034)
    for x, y, s, h in ((.40, .52, .062, .150), (.475, .47, .055, .125), (.37, .60, .055, .13), (.455, .60, .05, .12), (-.60, .80, .055, .125), (-.51, .84, .06, .14), (-.40, .81, .05, .11), (-.12, .82, .055, .13), (-.03, .79, .05, .11), (.90, .50, .05, .11), (.08, .74, .05, .10), (.985, .37, .042, .09)): tree(m, r, x, y, s, h)
    for u, v, s, h in ((-.115, -.165, .050, .115), (-.13, -.515, .046, .10), (.505, -.62, .040, .085), (-.56, -.518, .046, .10)): tree(m, r, *P(u, v), s, h)
    weeds(m, r)
    for k, (v, f) in m.d.items(): out.add(k, [(x, y, z + LAND(reach(x, y)) if z > -.1 else z) for x, y, z in v], f)

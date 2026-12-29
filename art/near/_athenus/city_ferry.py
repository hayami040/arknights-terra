"""特尔斐渡口。照官方图 references/near/minos/Avg_bg_69_g1_rivercrossing.png 搭：三条鼓着大白帆的木船、伸进运河的长石码头、小快艇、对岸一片彩墙的房子；对岸的颜色和层数看 Avg_69_i02.png。
运河走 X −0.19 到 0.19，水由地形画，这里只放船和码头头。西岸是渡口（地面按现在的地形抬了 0.05 到 0.12，见 zw），东岸是民居，一级级往上退。
三面帆的影子朝南偏西倒，正好盖住河：长码头要晒到太阳，只能摆在帆脚正下方（Y −0.01 那条）。"""
from citykit import *
MAT = {
    'stone': ('#b3a992', .85, 0), 'stone2': ('#a49a84', .85, 0), 'stone3': ('#958b76', .9, 0), 'lip': ('#d9d3c1', .8, 0), 'side': ('#8f8169', .9, 0), 'rust': ('#7c5d47', .9, 0), 'iron': ('#2b2b2e', .6, 0),
    'hull': ('#2f271c', .7, 0), 'hull2': ('#4b3b29', .7, 0), 'rim': ('#6a4e36', .7, 0), 'keel': ('#d8d2c4', .7, 0), 'deck': ('#836344', .8, 0), 'deck2': ('#6b5139', .8, 0), 'bow': ('#54549f', .7, 0), 'mast': ('#75644f', .7, 0),
    's0': ('#7c7667', .85, 0.08), 's1': ('#8f8877', .85, 0.11), 's2': ('#a29a87', .85, 0.15), 's3': ('#b4ab96', .85, 0.20), 's4': ('#c4bba5', .85, 0.25), 's5': ('#d2c9b3', .85, 0.30), 's6': ('#ddd5c0', .85, 0.36), 's7': ('#e4dfcf', .85, 0.44),
    'boat': ('#dcdcd6', .5, 0), 'inn': ('#8a7258', .8, 0), 'glass': ('#3a4148', .4, 0),
    'ochre': ('#c9b394', .85, 0), 'ochre2': ('#b3a582', .85, 0), 'apri': ('#eeb08a', .85, 0), 'apri2': ('#d58d66', .85, 0), 'green': ('#668c65', .85, 0), 'white': ('#d6cfbf', .85, 0),
    'tile': ('#996b51', .8, 0), 'tile2': ('#8a604b', .8, 0), 'tile3': ('#7d5850', .8, 0), 'flat': ('#a8927a', .9, 0), 'flatw': ('#b5ad9c', .9, 0), 'flatt': ('#8b6b5a', .9, 0), 'flatb': ('#7e8a98', .9, 0), 'trim': ('#bcb4a3', .85, 0),
    'win': ('#4a4038', .6, 0), 'shut': ('#7d6a55', .8, 0), 'vio': ('#454f84', .8, 0), 'red': ('#b0503c', .8, 0), 'cloth': ('#ded8c8', .8, 0),
    'lane': ('#a29377', .95, 0), 'tree': ('#25331c', 1, 0), 'tree2': ('#485833', 1, 0), 'palm': ('#2d3e31', .9, 0), 'palm2': ('#55683c', .9, 0), 'trunk': ('#6f5c46', .9, 0), 'crate': ('#8a6a48', .85, 0)}

def fr(x, y, a=0, z=0):
    """局部坐标：原点 (x,y,z)，转 a 弧度"""
    ca, sa = math.cos(a), math.sin(a); return lambda X, Y, Z=0: (x + ca * X - sa * Y, y + sa * X + ca * Y, z + Z)
def bx(m, k, T, X, Y, Z, w, d, h):
    v = [T(X + i * w / 2, Y + j * d / 2, q) for q in (Z, Z + h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add(k, v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def quad(m, k, *p): m.add(k, list(p), [(0, 1, 2, 3)])
sm = lambda t: max(0, min(1, t)) ** 2 * (3 - 2 * max(0, min(1, t)))

# ---------- 大帆船 ----------
def hull(m, T, L, W, N=24):
    """船头朝 −Y。白的下半截，一圈深木带子，舷边一道浅木，里面是甲板"""
    st = []
    for i in range(N + 1):
        t = i / N; w = W / 2 * max(.10, (1 - abs(2 * t - 1) ** 2.5)) ** .72; y = -L / 2 + L * t; sh = .066 + .034 * max(0, (.30 - t) / .30) ** 1.6 + .058 * max(0, (t - .66) / .34) ** 1.8; st.append((y, w, sh))
    lev = [(.50, lambda s: -.16), (.80, lambda s: -.05), (.95, lambda s: .004 + (s - .066) * .55), (1.0, lambda s: s)]
    for (y0, w0, s0), (y1, w1, s1), i in zip(st, st[1:], range(N)):
        for s in (-1, 1):
            for j in range(3):
                (a, f), (b, g) = lev[j], lev[j + 1]; k = 'keel' if j < 2 else ('hull' if i % 2 else 'hull2') if .12 < i / N < .9 else 'hull'
                quad(m, k, T(s * w0 * a, y0, f(s0)), T(s * w1 * a, y1, f(s1)), T(s * w1 * b, y1, g(s1)), T(s * w0 * b, y0, g(s0)))
            o, n = 1.10, .80                                                                             # 舷边：外沿、顶面、内沿
            quad(m, 'rim', T(s * w0, y0, s0 - .012), T(s * w1, y1, s1 - .012), T(s * w1 * o, y1, s1 + .008), T(s * w0 * o, y0, s0 + .008)); quad(m, 'rim', T(s * w0 * o, y0, s0 + .008), T(s * w1 * o, y1, s1 + .008), T(s * w1 * n, y1, s1 + .008), T(s * w0 * n, y0, s0 + .008)); quad(m, 'hull', T(s * w0 * n, y0, s0 + .008), T(s * w1 * n, y1, s1 + .008), T(s * w1 * n, y1, s1 - .02), T(s * w0 * n, y0, s0 - .02))
        for j in range(5): a, b = -.8 + 1.6 * j / 5, -.8 + 1.6 * (j + 1) / 5; quad(m, 'deck' if j % 2 == 0 else 'deck2', T(w0 * a, y0, s0 - .018), T(w0 * b, y0, s0 - .018), T(w1 * b, y1, s1 - .018), T(w1 * a, y1, s1 - .018))
    return st
def sail(m, T, W, H, z0, slope, B, n=4, foot=.13, lit=0.):
    """一面鼓起来的方帆：往 −Y 鼓，肚子在中间偏下，比横桁宽；n 幅布，幅与幅之间一道折；上沿挂在斜的横桁上"""
    nu, nv = n * 14, 40
    def p(u, v):
        zt = z0 + H + slope * (u - .5) * W; zb = z0 + foot * H * (1 - (2 * u - 1) ** 2); q = math.sin(math.pi * v ** .9); x0 = -W * (.455 + .05 * v + .045 * q); x1 = W * (.465 - .005 * v + .095 * q)
        e = math.sin(math.pi * min(1, .02 + .95 * v) ** 1.12); y = -B * e * (1 - abs(2 * u - 1) ** 2.4) - .010 * abs(math.sin(math.pi * n * u)) * e - .012 * v; return (x0 + (x1 - x0) * u, y, zt + (zb - zt) * v)
    def tone(u, v):
        f = u * n % 1; q = 7.3 - 6.5 * (max(0, abs(u - .36) - .10) ** 1.5) * 1.9 - 2.4 * sm((v - .60) / .36) - 1.0 * sm((.13 - v) / .13); q -= 1.5 * f ** 4 - .2                           # 圆肚子：左中最亮，往两边、往下转暗；幅与幅之间一道暗折
        q -= 1.9 * sm((u * .9 + (1 - v) * .75 - 1.00 + lit) / .04); return min(7, max(0, int(q + .5)))                                                          # 右上角一片影子，边是斜的（官方图里最显眼的那道）
    P = [[p(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu): quad(m, 's%d' % tone((i + .5) / nu, (j + .5) / nv), T(*P[j + 1][i]), T(*P[j + 1][i + 1]), T(*P[j][i + 1]), T(*P[j][i]))
    a, b = p(-.05, 0), p(1.06, 0); m.beam('rim', T(a[0], .006, a[2] - .006), T(b[0], .006, b[2] - .006), .017, .017)
    for i in range(7): q = p((i + .4) / 6.8, 0); bx(m, 'hull', T, q[0], .004, q[2] - .011, .014, .022, .025)                                  # 横桁上一个个绑帆的木环
def ship(m, x, y, a, W, H, top, slope, B, sa, L=.42, lit=0., z0=.130):
    T = fr(x, y, a); st = hull(m, T, L, .12); m0 = .02
    bx(m, 'bow', T, 0, -L / 2 - .004, -.09, .020, .030, .235); bx(m, 'bow', T, 0, -L / 2 + .012, .10, .015, .035, .022)                            # 蓝紫的船头板
    for p, q in (((0, L / 2 - .01, .08), (0, L / 2 + .020, .15)), ((0, L / 2 + .020, .15), (0, L / 2 + .012, .195)), ((0, L / 2 + .012, .195), (0, L / 2 - .018, .215))): m.beam('hull2', T(*p), T(*q), .018, .020)          # 船尾往上卷
    bx(m, 'hull2', T, 0, .125, .05, .062, .075, .045); bx(m, 'rim', T, 0, .125, .095, .074, .088, .010); bx(m, 'hull', T, 0, -.085, .046, .045, .060, .014); bx(m, 'side', T, .0, -.03, .046, .055, .035, .018)      # 船尾小舱、舱口、盖布
    m.prism('mast', [T(px, py + m0)[:2] for px, py in poly(7, .0085)], .02, top, .7); c = T(0, m0); S = fr(c[0], c[1], sa); sail(m, S, W, H, z0, slope, B, lit=lit)
    bx(m, 'hull', S, 0, 0, top - .035, .030, .020, .014); m.add('vio', [S(.004, 0, top - .004), S(.004, 0, top - .034), S(.060, -.012, top - .022)], [(0, 1, 2)])
def launch(m, x, y, a, L=.14, W=.054, top=0):
    """小快艇：白船身，尖头朝 −Y，前半截白甲板，后半截木色的舱，一块深色风挡"""
    T = fr(x, y, a); N = 12; st = [(-L / 2 + L * i / N, W / 2 * min(1, math.sin(min(1, .06 + 1.7 * i / N) * math.pi / 2)) * (1 - .12 * max(0, i / N - .6)), .006 + .016 * (1 - i / N) ** 2) for i in range(N + 1)]
    for i, ((y0, w0, s0), (y1, w1, s1)) in enumerate(zip(st, st[1:])):
        for s in (-1, 1):
            quad(m, 'boat', T(s * w0 * .75, y0, -.15), T(s * w1 * .75, y1, -.15), T(s * w1, y1, s1), T(s * w0, y0, s0)); quad(m, 'boat', T(s * w0, y0, s0), T(s * w1, y1, s1), T(s * w1 * .68, y1, s1 + .002), T(s * w0 * .68, y0, s0 + .002))
        k, z = ('boat', .002) if i < 5 or i == N - 1 else ('inn', -.012); quad(m, k, T(-w0 * .68, y0, s0 + z), T(w0 * .68, y0, s0 + z), T(w1 * .68, y1, s1 + z), T(-w1 * .68, y1, s1 + z))
    w = st[-1][1]; quad(m, 'boat', T(-w, L / 2, .006), T(w, L / 2, .006), T(w * .8, L / 2, -.15), T(-w * .8, L / 2, -.15)); bx(m, 'glass', T, 0, -L * .06, .004, W * .66, .015, .022); L > .1 and bx(m, 'boat', T, 0, L * .20, -.006, W * .40, .020, .016); bx(m, 'iron', T, 0, L / 2 + .004, -.02, .016, .014, .034)
    if top: [bx(m, 'iron', T, i * W * .34, j, .0, .013, .013, .046) for i in (-1, 1) for j in (.0, L * .32)]; bx(m, 'cloth', T, 0, L * .16, .044, W * .92, L * .42, .008)

# ---------- 房子 ----------
def gable(m, wall, roof, T, w, d, h, rise, ax='y', o=.012, th=.011):
    """两面坡：ax='y' 屋脊顺着河，山墙朝我们"""
    A, B = (w, d) if ax == 'y' else (d, w); R = (lambda a, b, z: T(a, b, z)) if ax == 'y' else (lambda a, b, z: T(-b, a, z)); a, b = A / 2, B / 2; g = rise / a
    m.add(wall, [R(-a, -b, h), R(a, -b, h), R(0, -b, h + rise), R(-a, b, h), R(a, b, h), R(0, b, h + rise)], [(0, 1, 2), (4, 3, 5)])
    n = max(3, round((B + 2 * o) / .030)); rnd = random.Random(int(w * 9e4) + int(h * 7e3)); alt = {'tile': ('tile', 'tile', 'tile2'), 'tile2': ('tile2', 'tile2', 'tile'), 'tile3': ('tile3', 'tile3', 'tile2')}.get(roof, (roof,))
    for s in (-1, 1):
        for i in range(n):
            q0, q1 = -b - o + (B + 2 * o) * i / n, -b - o + (B + 2 * o) * (i + 1) / n; v = [R(s * (a + o), q, h - o * g + z) for z in (0, th) for q in (q0, q1)] + [R(0, q, h + rise + z) for z in (0, th) for q in (q0, q1)]; m.add(rnd.choice(alt), v, [(2, 3, 7, 6), (0, 1, 3, 2), (0, 2, 6, 4), (1, 5, 7, 3)])
def panes(m, T, w, d, z0, h, k='win', n=None, west=True, fh=.047, pw=.015, ph=.024, r=None):
    """南墙和朝河的西墙上的暗窗。给了 r 就是民居：偶尔缺一扇，底层一扇门"""
    n = n or max(2, round(w / .038)); fl = max(1, round(h / fh)); f = h / fl; nw = max(1, round(d / .045)); door = r.randrange(n) if r else -1
    for j in range(fl):
        z = z0 + f * (j + .30)
        for i in range(n):
            X = -w / 2 + w * (i + .5) / n
            if j == 0 and i == door: quad(m, 'win', T(X - .010, -d / 2 - .002, z0), T(X + .010, -d / 2 - .002, z0), T(X + .010, -d / 2 - .002, z0 + .034), T(X - .010, -d / 2 - .002, z0 + .034)); continue
            if r and r.random() < .10: continue
            quad(m, k, T(X - pw / 2, -d / 2 - .002, z), T(X + pw / 2, -d / 2 - .002, z), T(X + pw / 2, -d / 2 - .002, z + ph), T(X - pw / 2, -d / 2 - .002, z + ph))
        for i in range(nw) if west else (): Y = -d / 2 + d * (i + .5) / nw; quad(m, k, T(-w / 2 - .002, Y + pw * .7, z), T(-w / 2 - .002, Y - pw * .7, z), T(-w / 2 - .002, Y - pw * .7, z + ph), T(-w / 2 - .002, Y + pw * .7, z + ph))
def house(m, r, x, y, z, w, d, h, a, wall, roof, kind, win=False):
    T = fr(x, y, a, z); bx(m, wall, T, 0, 0, -.3 - z, w, d, h + .3 + z); win and panes(m, T, w, d, 0, h, 'win' if wall in ('green', 'apri2') or r.random() < .72 else r.choice(('vio', 'green', 'shut')), max(2, round(w / r.choice((.034, .038, .046)))), r=r, pw=r.choice((.014, .015, .018)), ph=r.choice((.020, .024, .028)))
    if kind == 'flat':
        t = .013; bx(m, roof, T, 0, 0, h, w - t, d - t, .004)
        e = 'white' if wall == 'white' else r.choice(('trim', wall, wall))
        for X, Y, p, q in ((0, -d / 2 + t / 2, w + .006, t), (0, d / 2 - t / 2, w + .006, t), (-w / 2 + t / 2, 0, t + .003, d - 2 * t), (w / 2 - t / 2, 0, t + .003, d - 2 * t)): bx(m, e, T, X, Y, h - .002, p, q, .015)
        q = r.random()
        if q < .30: s = r.choice((-1, 1)); bx(m, wall, T, s * w * .22, d * .20, h, w * .34, d * .40, .026); bx(m, 'trim', T, s * w * .22, d * .20, h + .026, w * .38, d * .46, .006)
        elif q < .48: bx(m, r.choice(('cloth', 'red', 'vio')), T, r.uniform(-.12, .12) * w, 0, h + .024, w * .46, d * .5, .007); [bx(m, 'trim', T, i * w * .18, j * d * .2, h, .013, .013, .024) for i in (-1, 1) for j in (-1, 1)]
        elif q < .60: [bx(m, 'tree2', T, i * w * .24, d * .22, h, w * .30, .022, .018) for i in (-1, 1)]
    else:
        gable(m, wall, roof, T, w, d, h, (w if kind == 'y' else d) * .5 * r.uniform(.44, .56), kind)
        if r.random() < .35: bx(m, 'trim', T, w * .22, d * .1, h, .018, .018, .060)

# ---------- 树 ----------
def blob(m, r, x, y, z, s, k=None):
    """一团树冠：三圈八边，鼓的，边缘有点毛"""
    a = r.uniform(0, 1); h = s * r.uniform(1.15, 1.6); J = lambda: r.uniform(.84, 1.16); k = k or r.choice(('tree', 'tree', 'tree2')); V = [(x + s * f * J() * math.cos(a + g + i * .7854), y + s * f * J() * math.sin(a + g + i * .7854), z + h * t) for f, g, t in ((.55, 0, -.6), (.95, .2, .22), (.92, .6, .58), (.55, .9, .90)) for i in range(8)]
    m.add(k, V + [(x, y, z + h)], [(j * 8 + i, j * 8 + (i + 1) % 8, j * 8 + 8 + (i + 1) % 8, j * 8 + 8 + i) for j in range(3) for i in range(8)] + [(24 + i, 24 + (i + 1) % 8, 32) for i in range(8)])
def clump(m, r, x, y, z, R, n, s=.034):
    for _ in range(n): a, q = r.uniform(0, 6.283), R * math.sqrt(r.random()); blob(m, r, x + q * math.cos(a), y + q * math.sin(a) * .8, z, s * r.uniform(.75, 1.25))
def cypress(m, x, y, z, h, w=.022):
    for t0, t1, a, b in ((0, .12, .4, .9), (.12, .45, .9, 1.), (.45, .75, 1., .66), (.75, 1., .66, .08)): c = [(x + w * a * math.cos(i * 1.0472), y + w * a * math.sin(i * 1.0472), z + h * t0) for i in range(6)] + [(x + w * b * math.cos(i * 1.0472), y + w * b * math.sin(i * 1.0472), z + h * t1) for i in range(6)]; [m.add('tree2' if i in (0, 1) else 'tree', [c[i], c[(i + 1) % 6], c[6 + (i + 1) % 6], c[6 + i]], [(0, 1, 2, 3)]) for i in range(6)]
def palm(m, r, x, y, z, h, s=.066):
    lx, ly = r.uniform(-.02, .02), r.uniform(-.015, .015); m.beam('trunk', (x, y, z - .05), (x + lx, y + ly, z + h), .015, .012); X, Y, Z = x + lx, y + ly, z + h; a0 = r.uniform(0, 1); n = 11
    for i in range(n):
        a = a0 + i * 6.2832 / n; q = s * r.uniform(.82, 1.15); c, d = math.cos(a), math.sin(a); P = [(X + c * q * t, Y + d * q * t, Z + .010 + u) for t, u in ((0, 0), (.38, .020), (.75, .006), (1.05, -.034))]; k = 'palm2' if d > .1 or i % 4 == 0 else 'palm'; e = [.004, .0105, .008, .001]
        A = [(p[0] - d * w, p[1] + c * w, p[2]) for p, w in zip(P, e)]; B = [(p[0] + d * w, p[1] - c * w, p[2]) for p, w in zip(P, e)]; [quad(m, k, A[t], B[t], B[t + 1], A[t + 1]) for t in range(3)]

# ---------- 西岸：渡口 ----------
def zw(x, y):
    """西岸地面多高：地形在这边往西、往北抬，石板跟着抬"""
    return .046 + .042 * sm((-.24 - x) / .40) + .036 * sm((y - .14) / .30)
def west(m, r):
    edge = lambda y: -.375 - .20 * math.exp(-((y - .13) / .23) ** 4) - .10 * math.exp(-((y + .50) / .13) ** 4) + .02 * math.sin(y * 9)                      # 石板地往西铺到哪
    n = 27; d = 1.80 / n; step = lambda y: -.13 < y < .10
    for i in range(n):
        y = -.93 + d * (i + .5); x = -.222; e = edge(y) + r.uniform(-.03, .03)
        while x > e:
            w = r.uniform(.065, .10); c = x - w / 2; k = r.choice(('stone', 'stone', 'stone2', 'stone2', 'stone3')); far = sm((e + .12 - c) / .12); m.box(k, c, y, -.30, w - .003, d - .003, .30 + zw(c, y) - .032 * far + r.uniform(-.002, .002)); x -= w
    for i in range(20):                                                                              # 岸边那道厚石沿
        y = -.93 + .0945 * (i + .5); m.box('lip', -.213, y, -.30, .032, .089, .317 + zw(-.22, y))
        if i % 3 == 1: m.box('iron', -.214, y, zw(-.22, y) + .012, .017, .017, .028)
    m.box('side', -.29, -.03, -.30, .13, 1.79, .300 + .03)
    def jetty(y0, L, a, z=.022):
        T = fr(-.20, y0, a, z); w = .074; bx(m, 'side', T, L / 2 - .02, 0, -.30, L + .04, w, .300); bx(m, 'rust', T, L / 2 - .02, 0, -.30, L + .046, w + .006, .262); c = round(L / .05)
        for i in range(c): bx(m, r.choice(('stone', 'lip', 'stone', 'stone2')), T, L * (i + .5) / c, 0, 0, L / c - .003, w, .012 + r.uniform(0, .003))
        for i in range(max(2, round(L / .085))): q = max(2, round(L / .085)); bx(m, 'iron', T, L * (i + .72) / q, (w / 2 - .010) * (1 if i % 2 else -1), .012, .015, .015, .022)          # 码头边稀稀几个黑系船柱
    jetty(.425, .17, .08); jetty(-.010, .235, .11); jetty(-.215, .165, .08)
    # 渡口房子：山墙朝我们，前面一排柱子，三角顶
    X, Y, A = -.50, .235, .06; Z = zw(X, Y) - .004; T = fr(X, Y, A, Z); w, D, hc = .185, .27, .118
    bx(m, 'stone2', T, 0, -.015, -.3, w + .07, D + .07, .310); bx(m, 'lip', T, 0, -.008, .010, w + .035, D + .035, .013); bx(m, 'white', T, 0, .035, .023, w - .035, D - .085, hc); bx(m, 'win', T, 0, -.0745, .023, .034, .004, .070)
    for i in range(6): bx(m, 'lip', T, -w / 2 + .010 + (w - .020) * i / 5, -D / 2 + .010, .023, .017, .017, hc)
    for i in range(1, 7): [bx(m, 'lip', T, s * (w / 2 - .010), -D / 2 + .010 + (D - .02) * i / 6, .023, .017, .017, hc) for s in (-1, 1)]
    bx(m, 'lip', T, 0, 0, .023 + hc, w + .014, D + .014, .020); G = fr(X, Y, A, Z + .043 + hc); gable(m, 'white', 'tile', G, w, D, 0, .052, 'y', .013, .012)
    for s in (-1, 1): m.beam('lip', G(s * (w / 2 + .013), -D / 2 - .012, -.004), G(0, -D / 2 - .012, .053), .014, .013)                              # 山墙上沿的白边
    # 三间小屋
    for x, y, w, d, h, wall, roof, k in ((-.80, .46, .15, .12, .115, 'ochre', 'tile', 'x'), (-.745, -.235, .13, .13, .135, 'apri', 'tile2', 'y'), (-.885, -.15, .12, .11, .10, 'ochre2', 'flat', 'flat')): house(m, r, x, y, zw(x, y) - .015, w, d, h, .06, wall, roof, k, True)
    for x, y, h in ((-.350, -.30, .17), (-.425, -.60, .15), (-.335, .47, .18), (-.675, .36, .15)): palm(m, r, x, y, zw(x, y), h)
    for x, y, h in ((-.915, .35, .19), (-.955, .39, .15), (-.63, -.32, .17), (-.66, .60, .16)): cypress(m, x, y, zw(x, y) - .05, h + .05)
    clump(m, r, -.80, .60, zw(-.8, .6) - .03, .07, 6, .034); clump(m, r, -.93, -.29, .07, .05, 5, .028); clump(m, r, -.54, -.70, .05, .05, 5, .026)
    for x, y, s, k in ((-.30, -.17, .034, 'crate'), (-.335, -.16, .028, 'deck2'), (-.31, -.135, .026, 'crate'), (-.29, .30, .032, 'crate'), (-.275, -.83, .034, 'crate'), (-.31, -.82, .026, 'deck2'), (-.36, .02, .030, 'crate')): m.box(k, x, y, zw(x, y) - .01, s, s, s * .9 + .01, .1)
    for x, y, k in ((-.465, -.46, 'cloth'), (-.375, -.45, 'vio'), (-.31, .56, 'cloth')): z = zw(x, y); m.box(k, x, y, z + .058, .070, .055, .008, .06, .8); [m.box('mast', x + i * .026, y + j * .020, z - .01, .013, .013, .068) for i in (-1, 1) for j in (-1, 1)]

# ---------- 东岸：彩墙的民居 ----------
L1 = [(.395, -.84), (.56, -.88), (.74, -.84), (.90, -.66), (1.00, -.46), (1.03, .06), (1.00, .54), (.86, .78), (.62, .87), (.395, .82)]
L2 = [(.545, -.62), (.76, -.63), (.90, -.44), (1.0, .06), (.93, .50), (.76, .72), (.545, .70)]
L3 = [(.705, -.36), (.88, -.34), (.985, .06), (.90, .46), (.80, .60), (.705, .56)]
def east(m, r):
    m.box('side', .235, -.02, -.30, .085, 1.66, .294)
    for i in range(24): y = -.85 + .0692 * (i + .5); m.box(r.choice(('stone2', 'stone', 'stone3')), .238, y, -.02, .066, .065, .022 + r.uniform(0, .003)); m.box('lip', .203, y, -.3, .020, .066, .310)
    for P, z in ((L1, .05), (L2, .10), (L3, .15)): m.prism('side', P, -.3, z - .002); m.prism('lane', [(p[0] + (.006 if p[0] < .75 else -.006), p[1]) for p in P], z - .01, z)
    lvl = lambda x, y: next((z for P, z in ((L3, .15), (L2, .10), (L1, .05)) if inside((x, y), P)), 0)
    WALLS = ['ochre'] * 6 + ['ochre2'] * 4 + ['apri'] * 4 + ['apri2'] + ['green'] * 4 + ['white'] * 3; A = .05
    cols = [(.330, .105), (.470, .125), (.622, .130), (.780, .130), (.925, .115)]; special = {(1, 7), (2, 7), (0, 5), (1, 5), (2, 9), (2, 8), (3, 3)}; trees = {(2, 3), (3, 6), (1, 2)}
    bag, kinds = [], []
    for c, (x0, w0) in enumerate(cols):
        for i in range(12):
            y = -.80 + (i // 2) * .278 + (i % 2) * .116 + .10 * (x0 - .33) + r.uniform(-.008, .008); x = x0 + r.uniform(-.008, .008); z = lvl(x, y)
            if c == 0 and not -.82 < y < .80 or c > 0 and not all(inside((x + p, y + q), L1) for p in (-.03, .03) for q in (-.02, .02)): continue
            if (c, i) in special: continue
            if (c, i) in trees:                                                                # 房子中间的几丛树，长得和两层楼一样高
                for _ in range(11): blob(m, r, x + r.uniform(-.055, .055), y + r.uniform(-.045, .045), z + r.uniform(.0, .085), r.uniform(.030, .044))
                continue
            if not bag: bag = WALLS[:]; r.shuffle(bag)
            wall = bag.pop(); w, d = w0 * r.uniform(.88, 1.06), r.uniform(.090, .108); fl = r.choice((3, 3, 4) if c == 0 else (3, 4, 4, 5) if c < 4 else (2, 3, 4)) - (i % 2 == 0) * r.choice((0, 1, 1)); h = .047 * max(2, fl) + r.uniform(-.004, .008)
            if not kinds: kinds = ['flat'] * 9 + ['y'] * 8 + ['x'] * 3; r.shuffle(kinds)
            kind = kinds.pop(); roof = r.choice(('flat', 'flatt', 'flat', 'flatw', 'flatb')) if kind == 'flat' else r.choice(('tile', 'tile', 'tile2', 'tile3')); house(m, r, x, y, z, w, d, h, A, wall, roof, kind, i < 3 or r.random() < .88)
    # 官方图里点得出名字的几栋
    T = fr(.545, .245, A, .05); bx(m, 'apri2', T, 0, 0, -.1, .165, .13, .315); bx(m, 'trim', T, 0, 0, .215, .185, .15, .014); bx(m, 'apri2', T, 0, .005, .229, .15, .115, .085); bx(m, 'trim', T, 0, .005, .314, .172, .137, .014); bx(m, 'flatt', T, 0, .005, .328, .14, .105, .003)      # 橙色的大楼，两道檐
    panes(m, T, .165, .13, .0, .10, n=4); panes(m, T, .165, .13, .105, .10, n=7, fh=.10, pw=.012, ph=.056); panes(m, fr(.545, .25, A, .05), .15, .115, .232, .075, n=4, fh=.07, ph=.034)
    T = fr(.415, -.005, A, .0); bx(m, 'apri', T, 0, 0, -.1, .27, .105, .235); bx(m, 'trim', T, 0, 0, .133, .285, .12, .012); bx(m, 'flatt', T, 0, 0, .145, .26, .095, .004); panes(m, T, .27, .105, .085, .045, n=9, pw=.016, ph=.022); panes(m, T, .27, .105, .0, .075, n=7, fh=.08, pw=.022, ph=.040)      # 临河的长条橙楼，底下一排门洞
    x = .60; y = .60; T = fr(x, y, A, .10); bx(m, 'green', T, -.045, .0, -.1, .060, .10, .40); bx(m, 'trim', T, -.045, 0, .30, .066, .106, .012); bx(m, 'white', T, .030, -.01, -.1, .085, .12, .32); bx(m, 'flatw', T, .03, -.01, .22, .095, .13, .012)
    for z in (.03, .085, .14, .195): bx(m, 'win', T, .030, -.071, z, .070, .002, .020)
    for z in range(6): bx(m, 'win', T, -.045, -.051, .02 + z * .046, .040, .002, .020)
    bx(m, 'vio', T, .068, -.072, .0, .015, .003, .215)
    T = fr(.785, -.335, A, .15); bx(m, 'white', T, 0, 0, -.1, .14, .12, .27); bx(m, 'flatb', T, 0, 0, .17, .152, .132, .012); panes(m, T, .14, .12, .0, .16, 'win', n=4)
    # 树、河边的小遮阳篷、泊着的小船
    for x, y, R, n in ((.93, -.70, .07, 8), (.80, -.88, .05, 6), (1.02, -.46, .05, 5), (.86, -.60, .045, 6), (.815, -.735, .045, 6), (1.03, .30, .06, 8), (.90, .72, .07, 8), (.70, -.91, .06, 6), (.44, .90, .05, 5), (1.05, -.18, .05, 6)): clump(m, r, x, y, 0, R, n, .036)
    for i in range(5): m.box(('stone2', 'stone')[i % 2], .700, -.845 - .017 * i, -.3, .060, .018, .345 - .010 * i, .05)
    for i in range(13): y = -.78 + i * .122 + r.uniform(-.012, .012); k = ('cloth', 'red', 'cloth', 'vio', 'cloth')[i % 5]; m.add(k, [(.222, y - .028, .036), (.222, y + .028, .036), (.268, y + .028, .058), (.268, y - .028, .058)], [(0, 1, 2, 3)]); [m.box('mast', .226, y + s * .022, .0, .013, .013, .036) for s in (-1, 1)]
    cypress(m, .262, -.94, -.03, .15, .018)

def build(m):
    r = random.Random(23); west(m, r); east(m, random.Random(7))
    ship(m, -.088, .70, .17, .30, .35, .53, .30, .100, -.06, lit=-.10); ship(m, .098, .105, .23, .36, .455, .62, .34, .125, -.12); ship(m, -.080, -.745, .18, .30, .345, .52, .27, .100, -.05, lit=-.05)
    for x, y, a, l, t in ((-.105, .108, 1.72, .14, 0), (-.110, -.108, 1.66, .13, 0), (.110, -.255, .55, .15, 1), (.125, -.50, -.10, .15, 0), (.108, .52, .30, .15, 0), (.105, -.93, .45, .14, 0)): launch(m, x, y, a, l, .054, t)
    for y in (.67, -.66, -.77): launch(m, .168, y, .05, .085, .034)

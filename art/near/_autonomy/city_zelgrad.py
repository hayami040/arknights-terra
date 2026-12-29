"""泽尔格勒：照 Avg_bg_73_g1_exurbstreet_d（两座 A 字尖塔、斜墙、薄板楼）和 Avg_bg_73_g5_megastructure（松林后面的红白巨物）搭。
从南到北：雪地和弯道 → 两座尖塔和斜墙 → 薄板楼、十层板楼、工地 → 长石墙 → 空旷的保密区 → 公路、松林 → 巨物。底下是几块直边的大地块，拼着，留缝。"""
from citykit import *
MAT = {
    'leg': ('#bfcac6', .8, .13), 'blade': ('#b4beb8', .8, .05), 'con': ('#84928f', .8, .02), 'cond': ('#455b5b', .85, .01), 'teal': ('#4f6f6b', .85, .03), 'pale': ('#a09a92', .8, .03), 'pale2': ('#b7b4ab', .8, .04),
    'dark': ('#10181a', .9, 0), 'mech': ('#2f4142', .7, 0), 'tube': ('#7d9a94', .6, .05), 'rib': ('#8a7263', .75, .05), 'beam': ('#6f7a7a', .7, .02),
    'snow': ('#c3cddd', .9, 0), 'snow2': ('#aeb2b6', .9, 0), 'snowg': ('#8b8d8f', .9, 0), 'dirt': ('#55585a', .9, 0), 'road': ('#26302f', .25, 0), 'puddle': ('#67808c', .15, 0), 'hedge': ('#3b2d27', .95, 0),
    'stone': ('#87938e', .5, .01), 'stoned': ('#5b6967', .7, .01), 'res': ('#75817f', .85, .01), 'resw': ('#a3aaa2', .85, .02), 'resd': ('#4b5a5b', .85, 0), 'win': ('#172022', .5, 0),
    'red': ('#83574f', .85, .035), 'redd': ('#5a403d', .85, .025), 'gray': ('#838d90', .85, .02), 'grayd': ('#56626a', .85, .01), 'pine': ('#16211f', 1, 0), 'pine2': ('#1f2f2b', 1, 0), 'pinesn': ('#7f8d9c', .95, 0),
    'hull': ('#262d2f', .85, 0), 'truss': ('#4a5557', .75, 0), 'wheel': ('#14181a', .8, 0), 'hub': ('#59636a', .7, 0), 'crane': ('#74766b', .7, .02), 'lit': ('#e8c890', .7, 1.1), 'dim': ('#c9a06a', .7, .45), 'cold': ('#dcecff', .7, 1.1)}
Z0 = .08                                                                                   # 城面（甲板）高

# ---------- 造型函数 ----------
def hx(m, k, b, t):
    """八个角的块：底面四点、顶面四点，都逆时针"""
    m.add(k, list(b) + list(t), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def bx(m, k, x0, x1, y0, y1, z0, z1): m.box(k, (x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0)
def ext(m, k, o, u, P, d):
    """竖直面里的一块轮廓 P=[(沿 u 的距离, z)]，往 u 的左手边（u 朝东就是朝北）拉厚 d"""
    ux, uy = u; nx, ny = -uy * d, ux * d; n = len(P); a = [(o[0] + ux * s, o[1] + uy * s, z) for s, z in P]
    m.add(k, a + [(x + nx, y + ny, z) for x, y, z in a], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
def cone(m, k, x, y, z, r, h, n=6, a=0): p = poly(n, r, a, x, y); m.add(k, [(u, v, z) for u, v in p] + [(x, y, z + h)], [(i, (i + 1) % n, n) for i in range(n)])
def bar(m, k, p, q, w):
    """任意方向的方杆，桁架用"""
    d = [b - a for a, b in zip(p, q)]; L = math.sqrt(sum(c * c for c in d)); d = [c / L for c in d]; u = (-d[1], d[0], 0) if abs(d[2]) < .95 else (1, 0, 0); l = math.hypot(u[0], u[1]); u = [c / l for c in u]; v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); h = w / 2
    f = lambda o: [tuple(o[i] + (a * u[i] + b * v[i]) * h for i in range(3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hx(m, k, f(p), f(q))
def ribbon(m, k, P, w, z, off=0):
    """贴地的一条路"""
    n = len(P); L, R = [], []
    for i in range(n):
        a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l; x, y = P[i]; L.append((x + nx * (off + w / 2), y + ny * (off + w / 2), z)); R.append((x + nx * (off - w / 2), y + ny * (off - w / 2), z))
    m.add(k, R + L, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
def smooth(P, k=6):
    """折线变弯道"""
    o = []; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for j in range(k): t = j / k; o.append(tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return o + [P[-1]]
def flat(m, r, k, x, y, z, w, d, h, junk=2, rim=.006):
    """平顶楼：深色女儿墙一圈，里面一层雪，雪上几处黑"""
    m.box(k, x, y, z, w, d, h); m.box('resd', x, y, z + h, w, d, .006); m.box('snow', x, y, z + h, w - 2 * rim, d - 2 * rim, .008)
    for i in range(junk): u, v = r.uniform(-.38, .38) * w, r.uniform(-.2, .2) * d; s = r.uniform(.012, .018); m.box('resd', x + u, y + v, z + h + .006, s, s, .014); m.box('snow', x + u, y + v, z + h + .02, s * .7, s * .7, .002)

# ---------- 两座 A 字尖塔 ----------
def spire(m, r, x, y, z, H, B, D, lw, brown=False):
    b1, l1 = .022, .015; W = lambda t: B * (1 - t) + b1 * t; Y = lambda t: D * (1 - t) + b1 * t; lwt = lambda t: lw * (1 - t) + l1 * t; T = lambda X, Yy, t: (x + X, y + Yy, z + H * t); rec = lambda t: -(Y(t) - .050 * (1 - t) - .004)      # rec：凹槽底面在哪
    def seg(k, x0, x1, dep, t0, t1):
        """贴着凹槽底面往外凸的一块；x0、x1 是占槽宽的比例"""
        g = lambda t: W(t) - lwt(t) * .5; f = lambda t: [T(x0 * g(t), rec(t) - dep, t), T(x1 * g(t), rec(t) - dep, t), T(x1 * g(t), rec(t) + .004, t), T(x0 * g(t), rec(t) + .004, t)]; hx(m, k, f(t0), f(t1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = lambda t: [T(min(sx * W(t), sx * (W(t) - lwt(t))), min(sy * Y(t), sy * (Y(t) - lwt(t))), t), T(max(sx * W(t), sx * (W(t) - lwt(t))), min(sy * Y(t), sy * (Y(t) - lwt(t))), t), T(max(sx * W(t), sx * (W(t) - lwt(t))), max(sy * Y(t), sy * (Y(t) - lwt(t))), t), T(min(sx * W(t), sx * (W(t) - lwt(t))), max(sy * Y(t), sy * (Y(t) - lwt(t))), t)]
            hx(m, 'leg', f(-.05), f(1))
            # 腿脚：往外撇的扶壁，和往里收的斜撑，中间露三角洞
            q = .34; P = [(sx * (W(q) - .006), z + H * q), (sx * (W(0) - .012), z), (sx * (W(0) + .075), z), (sx * (W(.1) + .030), z + H * .1)]; ext(m, 'con', (x, y + sy * Y(0) * .80 - .014), (1, 0), P if sx < 0 else P[::-1], .028)
            q = .27; a, b = T(sx * (W(q) - lwt(q) * .8), sy * (Y(q) - .012), q), T(sx * (W(0) - lw - .062), sy * (Y(0) - .012), 0); w = .017; hx(m, 'leg', [(b[0] - w / 2, b[1] - w / 2, b[2]), (b[0] + w / 2, b[1] - w / 2, b[2]), (b[0] + w / 2, b[1] + w / 2, b[2]), (b[0] - w / 2, b[1] + w / 2, b[2])], [(a[0] - w / 2, a[1] - w / 2, a[2]), (a[0] + w / 2, a[1] - w / 2, a[2]), (a[0] + w / 2, a[1] + w / 2, a[2]), (a[0] - w / 2, a[1] + w / 2, a[2])])
        f = lambda t: [T(min(sx * (W(t) - .006), sx * (W(t) - .018)), -Y(t) + .01, t), T(max(sx * (W(t) - .006), sx * (W(t) - .018)), -Y(t) + .01, t), T(max(sx * (W(t) - .006), sx * (W(t) - .018)), Y(t) - .01, t), T(min(sx * (W(t) - .006), sx * (W(t) - .018)), Y(t) - .01, t)]; hx(m, 'cond', f(.22), f(1))
    g = lambda t: [T(-W(t) + lwt(t) * .4, rec(t), t), T(W(t) - lwt(t) * .4, rec(t), t), T(W(t) - lwt(t) * .4, Y(t) - .01, t), T(-W(t) + lwt(t) * .4, Y(t) - .01, t)]; hx(m, 'dark', g(.02), g(.99))
    # 凹槽里：两边叠着机器一样的方块，正中一排竖管子
    t = .10
    while t < .84:
        dt = r.uniform(.030, .055)
        for s in (-1, 1):
            a, b = r.uniform(.42, .52), r.uniform(.72, .98)
            if r.random() < .82: seg('mech' if r.random() < .7 else 'cond', *((a, b) if s > 0 else (-b, -a)), r.uniform(.008, .020) * (1 - t * .6), t, t + dt * .78)
        t += dt
    if brown:
        for i in range(3): c = (i - 1) * .24; seg('rib', c - .085, c + .085, .020, .12, .90)
        for s in (-1, 1): seg('leg', s * .50 - .05, s * .50 + .05, .040, .0, .80)
        for q in (.30, .46, .62): seg('beam', -.44, .44, .028, q, q + .014)
    else:
        for i in range(4): c = (i - 1.5) * .215; seg('tube', c - .072, c + .072, .022, .20, .93)
        for q in (.50, .72): seg('mech', -.45, .45, .027, q, q + .014)
    w = W(.30) * .72; m.box('pale', x, y + rec(.30) - .022, z + H * .295, w * 2, .034, .013); m.box('mech', x, y + rec(.1) - .012, z, B * .86, .05, H * .12); m.box('con', x, y + rec(.1) - .020, z + H * .12, B * .98, .07, .010)
    for i in (-1, 0, 1): m.box('dark', x + i * B * .27, y + rec(.1) - .0375, z, B * .17, .004, H * .085)
    m.box('dim', x, y + rec(.1) - .040, z + .004, B * .10, .004, H * .05); c = .30 if brown else .425; seg('dim', c - .035, c + .035, .012, .34, .80)                      # 凹槽里一条很暗的灯
    # 塔尖：四条腿并成一根，顶上斜切，切口朝东北，吃得到光
    e = b1 * 1.05; hx(m, 'leg', [T(-e, -e, .97), T(e, -e, .97), T(e, e, .97), T(-e, e, .97)], [T(-e * .6, -e * .6, 1.065), T(e * .6, -e * .6, 1.05), T(e * .6, e * .6, 1.025), T(-e * .6, e * .6, 1.04)]); m.box('con', x - .003, y - .003, z + H * 1.03, .010, .010, H * .07)

# ---------- 斜墙 ----------
def panels(m, p, q, n, h, k='pale', lean=.030, kick=.055, z=Z0, back=.09, th=.016):
    """一片片倾斜的混凝土拼板：上面往后仰，下摆往外踢，下沿切成一排三角缺口。p 到 q 从左到右，朝右手边"""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = uy, -ux; w = L / n; T = lambda s, o, zz: (p[0] + ux * s + nx * o, p[1] + uy * s + ny * o, z + zz); hk = h * .42
    hx(m, 'dark', [T(0, 0, -.01), T(L, 0, -.01), T(L, -back, -.01), T(0, -back, -.01)], [T(0, -lean - .012, h - .012), T(L, -lean - .012, h - .012), T(L, -back, h - .012), T(0, -back, h - .012)]); hx(m, 'snow', [T(.004, -lean - th, h - .014), T(L - .004, -lean - th, h - .014), T(L - .004, -back, h - .014), T(.004, -back, h - .014)], [T(.004, -lean - th, h - .006), T(L - .004, -lean - th, h - .006), T(L - .004, -back, h - .006), T(.004, -back, h - .006)])
    for i in range(n):
        a, b = i * w + .003, (i + 1) * w - .003; dh = .012 * ((i * 7) % 3 - 1)
        hx(m, k, [T(a, 0, hk), T(b, 0, hk), T(b, -th, hk), T(a, -th, hk)], [T(a, -lean, h + dh), T(b, -lean, h + dh), T(b, -lean - th, h + dh), T(a, -lean - th, h + dh)])
        c, d = a + w * .24, b - w * .24; hx(m, 'pale2' if k == 'pale' else k, [T(c, kick, 0), T(d, kick, 0), T(d, kick - th, 0), T(c, kick - th, 0)], [T(a, .002, hk), T(b, .002, hk), T(b, -th, hk), T(a, -th, hk)])
        for j in (-.12, .12): v = (i + .5) * w + w * .5 + j * w * .7; v < L and m.box('mech', *T(v, .012, 0)[:2], z, .012, .012, hk * .6, math.atan2(uy, ux))
    return L

def slab(m, r):
    """西边那座尖塔背后的大斜块：青色混凝土，立着几片刀一样的扶壁，墙脚一圈斜铺的板"""
    x0, x1 = -.815, -.415; f0, f1, bk = -.330, -.245, -.150; h = lambda x: .235 + (x - x0) / (x1 - x0) * .13
    n = 4; w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * w + .003, x0 + (i + 1) * w - .003; hx(m, 'teal', [(a, f0, Z0 - .02), (b, f0, Z0 - .02), (b, bk, Z0 - .02), (a, bk, Z0 - .02)], [(a, f1, Z0 + h(a)), (b, f1, Z0 + h(b)), (b, bk, Z0 + h(b) - .055), (a, bk, Z0 + h(a) - .055)]); hx(m, 'snow', [(a + .006, f1 + .012, Z0 + h(a) - .006), (b - .006, f1 + .012, Z0 + h(b) - .006), (b - .006, bk - .006, Z0 + h(b) - .052), (a + .006, bk - .006, Z0 + h(a) - .052)], [(a + .006, f1 + .012, Z0 + h(a) + .000), (b - .006, f1 + .012, Z0 + h(b) + .000), (b - .006, bk - .006, Z0 + h(b) - .046), (a + .006, bk - .006, Z0 + h(a) - .046)])
    F = lambda x, zz: f0 + (f1 - f0) * zz / h(x)
    for x, t, w_, o in ((-.777, .62, .016, .055), (-.672, 1.10, .020, .085), (-.635, .58, .014, .06), (-.530, .84, .018, .075), (-.464, 1.10, .018, .06)):                 # 刀片扶壁：贴着斜面立着，越往上越窄
        H = h(x) * t; ext(m, 'blade', (x + w_ / 2, 0), (0, 1), [(F(x, 0) - o, Z0 - .01), (F(x, 0) + .02, Z0 - .01), (F(x, H) + .02, Z0 + H), (F(x, H) - .012, Z0 + H)], w_)
    for a, b in ((-.825, -.695), (-.655, -.545), (-.51, -.43)):                                                                     # 墙脚斜铺的板
        hx(m, 'con', [(a + .050, f0 - .100, Z0 - .01), (b - .006, f0 - .100, Z0 - .01), (b, f0 + .01, Z0 + .070), (a, f0 + .01, Z0 + .050)], [(a + .050, f0 - .100, Z0 + .008), (b - .006, f0 - .100, Z0 + .008), (b, f0 + .01, Z0 + .088), (a, f0 + .01, Z0 + .068)])
def sawtooth(m, r, x0, x1, y0, y1, h, n, k='con'):
    """东边斜墙后面的厂房：顶上一排斜着的薄片"""
    bx(m, 'cond', x0, x1, y0, y1, Z0 - .02, Z0 + h); w = (x1 - x0) / n
    for i in range(n): a = x0 + i * w; ext(m, k, (a, y0 + .004), (1, 0), [(0, Z0 + h - .002), (w * .92, Z0 + h - .002), (w * .16, Z0 + h + w * 1.05), (0, Z0 + h + w * 1.05)], y1 - y0 - .008)

# ---------- 楼 ----------
def shafts(m, x, y, z, S):
    """几根方柱并在一起的薄板楼，柱间一道深缝，顶斜切，切口朝北偏东"""
    for dx, dy, w, d, h in S:
        b = lambda s, zz: [(x + dx + i * w * s / 2, y + dy + j * d * s / 2, z + zz) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; lo = b(1.32, 0); hi = b(.94, h); hi = [(p[0], p[1], p[2] + c) for p, c in zip(hi, (.022, .004, -.024, -.006))]; hx(m, 'con', lo, hi)
        f = b(.80, h); hx(m, 'snow', [(p[0], p[1], p[2] - .004 + c) for p, c in zip(f, (.019, .004, -.020, -.005))], [(p[0], p[1], p[2] + .004 + c) for p, c in zip(f, (.019, .004, -.020, -.005))])
def block(m, r, x, y, w, d, h, st=0, lit=.0, z=Z0):
    """十层板楼：正面一段段竖的开间，浅的是凸出来的阳台，窗小而密"""
    k = ('res', 'resw', 'cond', 'pale')[st]; flat(m, r, k, x, y, z, w, d, h, 3, .005); n = max(3, round(w / .030)); u = w / n; f = y - d / 2; N = max(4, round(h / .023))
    for i in range(n):
        c = x - w / 2 + (i + .5) * u; o = (i + st) % 3 == 1
        if o: m.box('resw' if st != 1 else 'pale', c, f - .003, z, u * .80, .010, h - .006)
        for j in range(N):
            zz = z + h * (.06 + .92 * j / N); L = r.random() < lit
            if o: m.box('lit' if L else 'win', c, f - .0085, zz, u * .62, .003, .0085)
            else: [m.box('lit' if L and e < 0 else 'win', c + e * u * .23, f - .001, zz, u * .26, .003, .011) for e in (-1, 1)]
def shell(m, r, x, y, w, d, h, n):
    """没封顶的楼：楼板和柱子"""
    for i in range(n + 1): m.box('con' if i < n else 'stoned', x, y, Z0 + h * i / n, w, d, .008)
    for a in range(4):
        for b in (-1, 0, 1): m.box('stoned', x + (a / 3 - .5) * (w - .014), y + b * (d - .014) / 2, Z0, .012, .012, h + (.022 if (a + b) % 2 else .0))
    m.box('dark', x, y, Z0, w * .8, d * .7, h * .97)
def crane(m, x, y, h, L, a, back=.09):
    c, s = math.cos(a), math.sin(a); m.box('crane', x, y, Z0, .015, .015, h); m.box('beam', x, y, Z0, .05, .05, .014); z = Z0 + h; bar(m, 'crane', (x - c * back, y - s * back, z), (x + c * L, y + s * L, z), .013); bar(m, 'crane', (x, y, z), (x, y, z + .06), .013); bar(m, 'crane', (x, y, z + .058), (x + c * L * .6, y + s * L * .6, z + .004), .008); bar(m, 'crane', (x, y, z + .058), (x - c * back, y - s * back, z), .008); m.box('resd', x - c * back * .8, y - s * back * .8, z - .022, .032, .026, .024, a); bar(m, 'beam', (x + c * L * .75, y + s * L * .75, z), (x + c * L * .75, y + s * L * .75, z - .10), .006)
def pine(m, r, x, y, z, h, sn=True):
    a = r.uniform(0, 1); w = h * r.uniform(.24, .31); k = 'pine' if r.random() < .7 else 'pine2'; cone(m, k, x, y, z, w, h * .72, 6, a); cone(m, k, x, y, z + h * .34, w * .72, h * .66, 6, a + .5)
    if sn: cone(m, 'pinesn', x, y, z + h * .76, w * .36, h * .26, 5, a + .5)
def lamp(m, x, y, z=Z0, on=False): m.box('beam', x, y, z, .008, .008, .085); m.prism('beam', poly(6, .010, 0, x, y), z + .080, z + .092, 1.7); m.prism('dim' if on else 'pinesn', poly(6, .011 if on else .014, 0, x, y), z + .092, z + .096)

# ---------- 底盘 ----------
PLOTS = [[(-.97, -.46), (-.81, -.69), (.005, -.69), (.005, -.135), (-.97, -.135)], [(.026, -.76), (.60, -.76), (.785, -.62), (.785, -.135), (.026, -.135)], [(-1.0, -.11), (-.125, -.11), (-.125, .20), (-1.0, .20)], [(-.10, -.11), (.93, -.11), (.93, .20), (-.10, .20)], [(-.95, .225), (.88, .225), (.82, .61), (-.84, .61)], [(.835, -.57), (1.00, -.57), (1.06, -.51), (1.06, -.155), (.835, -.155)]]
def plot(m, r, P):
    m.prism('snowg', P, Z0 - .012, Z0); m.prism('hull', P, -.30, Z0 - .012, 1.0); n = len(P)
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]; L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = uy, -ux
        if ny > .5: continue                                                                # 朝北的边看不见
        a = math.atan2(uy, ux); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; m.box('truss', cx + nx * .003, cy + ny * .003, Z0 - .014, L, .012, .016, a); m.box('truss', cx + nx * .004, cy + ny * .004, Z0 - .052, L, .010, .010, a)
        q = max(1, int(L / .055))
        for j in range(q + 1): s = L * j / q; m.box('truss', x0 + ux * s + nx * .005, y0 + uy * s + ny * .005, -.06, .012, .012, Z0 + .05, a)
        g = max(1, int(L / .20))
        for j in range(g):
            for w in (-.040, 0, .040): s = L * (j + .5) / g + w; o = (x0 + ux * s + nx * .030, y0 + uy * s + ny * .030); ext(m, 'wheel', o, (ux, uy), [(.019 * math.cos(t * math.pi / 4 + .39), .002 + .019 * math.sin(t * math.pi / 4 + .39)) for t in range(8)], .035); ext(m, 'hub', (o[0] + nx * .002, o[1] + ny * .002), (ux, uy), [(.007 * math.cos(t * math.pi / 2), .002 + .007 * math.sin(t * math.pi / 2)) for t in range(4)], .01)

# ---------- 巨物 ----------
GX, GY, GA, GS = -.19, .835, math.radians(-9), .82
def GT(x, y, z): x *= GS; y *= GS; return GX + math.cos(GA) * x - math.sin(GA) * y, GY + math.sin(GA) * x + math.cos(GA) * y, z * GS + .040
def giant(m, r):
    T = GT
    def frus(k, B, z0, z1, S, k2, ribs=.034, w=.017, dep=.012):
        """四面往里斜的壳；B 是底的 x0 x1 y0 y1，S 是西东南北四面每升高 1 往里收多少，k2 是竖肋的材质。返回顶面"""
        x0, x1, y0, y1 = B; H = z1 - z0; a, b, c, d = (q * H for q in S); C = (x0 + a, x1 - b, y0 + c, y1 - d); f = lambda B, z: [T(B[0], B[2], z), T(B[1], B[2], z), T(B[1], B[3], z), T(B[0], B[3], z)]; hx(m, k, f(B, z0), f(C, z1))
        def rib(a0, a1, b0, b1, F):
            """a 是底边的两头，b 是顶边的两头：肋顺着斜面走，两头收拢"""
            n = max(1, round((a1 - a0) / ribs))
            for j in range(n): t = (j + .5) / n; p, q = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t; hx(m, k2, [F(p - w / 2, dep, 0), F(p + w / 2, dep, 0), F(p + w / 2, -.004, 0), F(p - w / 2, -.004, 0)], [F(q - w / 2, dep, 1), F(q + w / 2, dep, 1), F(q + w / 2, -.004, 1), F(q - w / 2, -.004, 1)])
        rib(x0 + .012, x1 - .012, C[0] + .012, C[1] - .012, lambda u, o, t: T(u, y0 + c * t - o, z0 + H * t)); rib(y0 + .012, y1 - .012, C[2] + .012, C[3] - .012, lambda u, o, t: T(x1 - b * t + o, u, z0 + H * t)); return C
    # 东半截：矮一点，侧面是一块块大板，不是细肋；和主体之间一道深缝
    S = (.0, .60, .44, .24); E = frus('grayd', (.20, .58, -.19, .19), -.10, .245, S, 'gray', .085, .056); E = frus('redd', (E[0], E[1] + .008, E[2] - .008, E[3] + .008), .245, .345, tuple(q * .8 for q in S), 'red', .085, .050, .012); f = lambda e, z: [T(E[0], E[2] - e, z), T(E[1] + e, E[2] - e, z), T(E[1] + e, E[3] + e, z), T(E[0], E[3] + e, z)]; hx(m, 'redd', f(.010, .343), f(.010, .358)); hx(m, 'snow', f(-.012, .355), f(-.012, .363))
    S = (.16, .10, .44, .24); C = frus('grayd', (-.27, .225, -.20, .20), -.10, .225, S, 'gray'); C = frus('redd', (C[0] - .010, C[1] + .006, C[2] - .010, C[3] + .010), .225, .375, tuple(q * .8 for q in S), 'red', .034, .020, .014)
    f = lambda e, z: [T(C[0] - e, C[2] - e, z), T(C[1] + e, C[2] - e, z), T(C[1] + e, C[3] + e, z), T(C[0] - e, C[3] + e, z)]; hx(m, 'red', f(.014, .372), f(.014, .392)); hx(m, 'snow', f(-.010, .388), f(-.010, .396))
    D = frus('grayd', (-.45, -.26, -.17, .16), -.10, .17, (.40, .0, .46, .2), 'gray'); D = frus('redd', (D[0] - .008, D[1], D[2] - .008, D[3]), .17, .275, (.3, .0, .3, .1), 'red', .034, .020, .014); hx(m, 'red', *[[T(D[0] - .01, D[2] - .01, z), T(D[1], D[2] - .01, z), T(D[1], D[3], z), T(D[0] - .01, D[3], z)] for z in (.272, .288)]); hx(m, 'snow', *[[T(D[0] + .01, D[2] + .01, z), T(D[1], D[2] + .01, z), T(D[1], D[3] - .01, z), T(D[0] + .01, D[3] - .01, z)] for z in (.285, .292)])
    return C, D
def giant_top(m, r, C, D):
    """顶上：积雪的平台、西头的“锤头”塔、背上指向东北上方的粗桁架长臂"""
    T = GT; B = lambda k, x0, x1, y0, y1, z0, z1: hx(m, k, [T(x0, y0, z0), T(x1, y0, z0), T(x1, y1, z0), T(x0, y1, z0)], [T(x0, y0, z1), T(x1, y0, z1), T(x1, y1, z1), T(x0, y1, z1)])
    n = 8
    for i in range(n): x = C[0] + (C[1] - C[0]) * (i + .5) / n; B('red', x - .012, x + .012, C[2] - .016, C[2] + .004, .390, .410)
    B('redd', C[1] - .10, C[1] - .04, C[2] + .03, C[3] - .02, .39, .425); B('snow', C[1] - .095, C[1] - .045, C[2] + .035, C[3] - .025, .425, .430)
    # 西头：细脖子顶一个方锤头
    cx, cy = (D[0] + D[1]) / 2 - .005, (D[2] + D[3]) / 2; B('red', cx - .050, cx + .055, cy - .050, cy + .055, .285, .345); B('redd', cx - .034, cx + .038, cy - .036, cy + .038, .345, .425); B('red', cx - .076, cx + .076, cy - .068, cy + .074, .415, .585); B('redd', cx - .040, cx + .020, cy - .084, cy - .060, .400, .530); B('red', cx - .030, cx + .004, cy - .090, cy - .080, .420, .515); B('snow', cx - .068, cx + .068, cy - .060, cy + .066, .585, .591)
    # 长臂：上下弦加斜腹杆，中段套一个厚箱子，头上一个方块
    p, q = (-.14, .0, .405), (.355, .19, .725); P = lambda t, u, v: T(p[0] + (q[0] - p[0]) * t + u * -.35, p[1] + (q[1] - p[1]) * t + u * .94, p[2] + (q[2] - p[2]) * t + v); hw, hh = .042, .080; n = 8
    for u in (-hw, hw):
        for v in (0, hh): bar(m, 'red' if v else 'grayd', P(-.06, u, v), P(.94, u, v), .015)
        for i in range(n - 1): a, b = i / n, (i + 1) / n; bar(m, 'red', P(a, u, 0 if i % 2 else hh), P(b, u, hh if i % 2 else 0), .010)
    for i in range(n): bar(m, 'grayd', P(i / n, -hw, hh), P(i / n, hw, hh), .010)
    f = lambda t, w, a, b: [P(t, -w, a), P(t, w, a), P(t, w, b), P(t, -w, b)]; hx(m, 'red', f(.42, .052, -.016, .100), f(.84, .046, -.006, .096)); [hx(m, 'redd', f(t, .056, .008, .108), f(t + .035, .054, .008, .107)) for t in (.47, .555, .64, .725, .81)]; hx(m, 'redd', f(.89, .058, -.036, .100), f(1.04, .050, -.026, .106)); hx(m, 'red', f(.99, .036, -.066, .0), f(1.07, .032, -.050, .0))
    for t in (.26, .36): bar(m, 'red', T(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, .385), P(t, 0, .03), .022)

def forest(m, r):
    """巨物前面和两边的松林：一格一棵，略错开"""
    far = lambda x: .90 - .46 * max(0, x - .34) - .8 * max(0, -.62 - x) + .02 * math.sin(x * 17); near = lambda x: .640 + .014 * math.sin(x * 9) + .008 * math.sin(x * 23); s = .027; X = [-.88 + i * s for i in range(65)]
    m.prism('pine', [(x, near(x) - .012) for x in X[::6]] + [(x, max(near(x) + .05, far(x)) - .02) for x in X[::-6]], -.30, .008)
    for i, x0 in enumerate(X):
        for j in range(16):
            y0 = near(x0) + j * s * .95; x, y = x0 + r.uniform(-.011, .011) + (j % 2) * s / 2, y0 + r.uniform(-.009, .009)
            if y > max(near(x) + .045, far(x)) or (-.53 < x < .24 and y > .775) or r.random() < .05: continue
            g = max(0, 1 - (max(0, abs(x + .14) - .34) / .16) ** 2); pine(m, r, x, y, -.01 + g * min(.10, .85 * max(0, y - .665)), r.uniform(.080, .125) + .020 * g, r.random() < .6)

def build(m):
    r = random.Random(11); [plot(m, r, P) for P in PLOTS]
    # 路：南边一条带隔离带的弯道，从两座塔中间岔进去，绕过薄板楼，进石墙的门；松林前面还有一条
    A = smooth([(-.98, -.405), (-.72, -.475), (-.32, -.515), (.08, -.540), (.50, -.555), (.80, -.515), (1.06, -.44)]); ribbon(m, 'dirt', A, .140, Z0 + .002); ribbon(m, 'road', A, .044, Z0 + .004, .028); ribbon(m, 'road', A, .044, Z0 + .004, -.028); ribbon(m, 'snow2', A, .010, Z0 + .008)
    B = smooth([(.038, -.505), (.038, -.36), (.030, -.22), (-.040, -.085), (-.062, .03), (-.062, .24)]); ribbon(m, 'dirt', B, .072, Z0 + .003); ribbon(m, 'road', B, .044, Z0 + .005)
    ribbon(m, 'road', [(-.846, .580), (.822, .580)], .040, Z0 + .003); [m.beam('stone', (a, .606, Z0), (b, .606, Z0), .012, .020) for a, b in ((-.84, -.34), (-.20, .36), (.46, .80))]
    ground(m, r)
    spire(m, r, -.240, -.295, Z0, .84, .165, .140, .046, True); spire(m, r, .315, -.375, Z0, .69, .165, .135, .048, False); slab(m, r)
    panels(m, (.500, -.405), (.775, -.375), 4, .215); sawtooth(m, r, .505, .775, -.265, -.150, .165, 9)
    shafts(m, .095, .01, Z0, [(-.044, .010, .050, .060, .45), (.008, -.010, .046, .070, .485), (.056, .006, .044, .055, .42), (.120, .05, .040, .05, .34), (.160, .045, .036, .05, .30)]); panels(m, (.005, -.098), (.265, -.098), 4, .10, 'con', .02, .040, back=.05)
    # 十层板楼：西边三排半，东边两排半
    for y, W in ((.150, ((-.985, .21), (-.755, .24), (-.495, .19), (-.285, .14))), (.065, ((-.985, .18), (-.785, .24), (-.525, .22), (-.285, .14))), (-.020, ((-.985, .24), (-.725, .20), (-.505, .21))), (-.205, ((-.955, .13),)), (-.290, ((-.955, .13),)), (.151, ((.305, .19), (.515, .24), (.775, .145))), (.066, ((.325, .20), (.545, .20))), (-.019, ((.345, .17), (.535, .19)))):
        for x, w in W: block(m, r, x + w / 2, y, w, .040, r.uniform(.150, .205), r.choice((0, 0, 0, 1, 1, 2, 2, 3)), .065)
    shell(m, r, .845, .045, .13, .06, .13, 5); crane(m, .775, .085, .33, .22, .35); shell(m, r, .935, -.265, .15, .07, .10, 3); shell(m, r, .925, -.375, .11, .06, .05, 1); crane(m, 1.015, -.33, .36, .24, 2.75)
    for y in (-.20, -.32, -.455): bar(m, 'beam', (.775, y, Z0 - .03), (.845, y, Z0 - .03), .018)                              # 接驳：小地块和大地块之间的钢梁
    # 广场和工地的零碎：矮台阶、树、料堆
    for i in range(3): bx(m, 'snowg' if i % 2 else 'con', .075 + i * .012, .255 - i * .012, -.165 + i * .012, -.150 + .012 * i, Z0, Z0 + .006 + .006 * i)
    for x, y in ((.285, -.13), (.300, -.165), (.27, -.175), (-.09, -.17), (-.075, -.145), (-.115, -.15), (.29, .03), (-.10, .02), (.80, -.03)): pine(m, r, x, y, Z0, r.uniform(.045, .07))
    for x, y, w, d, hh in ((.735, -.060, .07, .035, .030), (.835, -.075, .08, .030, .024), (.885, -.020, .05, .03, .030), (.885, -.455 + .03, .05, .025, .020)): m.box('resd', x, y, Z0, w, d, hh); m.box('snow2', x, y, Z0 + hh, w * .9, d * .85, .005)
    # 石墙：又高又光，板缝很细
    x0, x1, h = -.965, .895, .235; bx(m, 'stone', x0, x1, .222, .268, Z0 - .02, Z0 + h); bx(m, 'snow', x0, x1, .229, .262, Z0 + h, Z0 + h + .004)
    for i in range(1, 16): x = x0 + (x1 - x0) * i / 16; bx(m, 'stoned', x - .003, x + .003, .2205, .2225, Z0, Z0 + h)
    bx(m, 'stoned', -.105, -.018, .216, .223, Z0, Z0 + .105); bx(m, 'dark', -.090, -.033, .213, .217, Z0, Z0 + .09); bx(m, 'cold', -.075, -.048, .211, .214, Z0 + .096, Z0 + .101)
    giant_top(m, r, *giant(m, r)); forest(m, r)
    for x, y, w, d, hh in ((-.60, .515, .13, .05, .060), (-.42, .500, .09, .05, .075), (.12, .515, .17, .055, .060), (.40, .505, .10, .05, .080), (.60, .520, .12, .045, .050)): flat(m, r, 'stoned', x, y, Z0, w, d, hh, 2); bx(m, 'win', x - w * .42, x + w * .42, y - d / 2 - .001, y, Z0 + hh * .62, Z0 + hh * .80)
    for x, y in ((-.40, .4735), (.10, .4860), (.42, .4785)): m.box('cold', x, y, Z0 + .045, .018, .004, .010)

def ground(m, r):
    """城面上的雪地：深浅几块、绿篱、小树、路灯"""
    def drift(k, x0, y0, x1, y1, w, z, side=1):
        """一条雪堆：一边齐，一边是锯齿一样的风吹边"""
        L = math.hypot(x1 - x0, y1 - y0); n = max(4, int(L / .022)); ux, uy = (x1 - x0) / L, (y1 - y0) / L; A_, B_ = [], []; q = r.uniform(0, 6)
        for i in range(n + 1): t = i / n; e = min(1, 5 * t, 5 * (1 - t)); o = side * w * e * (.55 + .30 * math.sin(i * .9 + q) + r.uniform(-.2, .2)); x, y = x0 + ux * L * t, y0 + uy * L * t; A_.append((x, y, Z0 + z)); B_.append((x - uy * o, y + ux * o, Z0 + z))
        m.add(k, A_ + B_, [(i, i + 1, n + 2 + i, n + 1 + i) if side > 0 else (n + 1 + i, n + 2 + i, i + 1, i) for i in range(n)])
    for a in ((-.90, -.560, -.45, -.600, .035, -1), (-.42, -.602, -.03, -.625, .030, -1), (.05, -.628, .42, -.645, .035, -1), (.45, -.645, .76, -.612, .025, -1), (-.80, -.685, -.35, -.685, .045, 1), (-.30, -.685, -.01, -.685, .030, 1), (.05, -.755, .58, -.755, .045, 1), (-.60, -.650, -.28, -.640, .018, 1), (.18, -.700, .46, -.690, .018, 1), (-.96, -.44, -.96, -.15, .03, -1), (.07, -.15, .28, -.15, .04, -1), (.80, -.145, .80, -.14, .01, 1)): drift('snow2', *a[:5], .0025, a[5])
    for a in ((-.70, -.632, -.40, -.628, .012, 1), (.08, -.690, .22, -.684, .012, 1), (-.20, -.655, -.05, -.655, .010, 1)): drift('dirt', *a[:5], .003, a[5])
    P = smooth([(-.98, -.405), (-.72, -.475), (-.32, -.515), (.08, -.540), (.50, -.555), (.80, -.515), (1.06, -.44)], 12)
    for i, l, o in ((5, 5, .022), (13, 4, -.030), (19, 6, .030), (26, 5, -.022), (34, 6, .026), (42, 5, -.032), (48, 6, .022), (57, 5, -.026)): ribbon(m, 'puddle', P[i:i + l], .006, Z0 + .0065, o)
    # 石墙北边：车压出来的路，几块扫开的地
    ribbon(m, 'dirt', smooth([(-.062, .26), (-.062, .38), (-.02, .455), (.28, .468), (.72, .462)]), .024, Z0 + .002); ribbon(m, 'dirt', smooth([(-.062, .38), (-.12, .452), (-.40, .458), (-.76, .470)]), .024, Z0 + .002); ribbon(m, 'dirt', [(-.20, .455), (-.235, .57)], .020, Z0 + .002); ribbon(m, 'dirt', [(.27, .47), (.29, .57)], .020, Z0 + .002)
    for a in ((-.83, .553, -.42, .553, .03, -1), (-.30, .553, -.02, .553, .022, -1), (.02, .553, .26, .553, .02, -1), (.32, .553, .80, .553, .03, -1), (-.90, .27, -.20, .27, .10, 1), (.02, .27, .84, .27, .12, 1)): drift('snow', *a[:5], .0015, a[5])
    for x0, x1, y0, y1 in ((-.80, -.42, -.412, -.440), (-.12, .0, -.462, -.468), (.10, .20, -.487, -.490), (.47, .775, -.494, -.482)):                  # 路边一排枯灌木
        n = int((x1 - x0) / .018)
        for i in range(n): t = i / n; m.box('hedge', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, Z0, .021, .018, r.uniform(.012, .022)); r.random() < .5 and m.box('snow2', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, Z0 + .018, .014, .010, .006)
    for x, y in ((-.79, -.445), (-.60, -.455), (-.56, -.462), (-.375, -.47), (.535, -.480), (.600, -.470), (.672, -.465), (.745, -.455), (-.93, -.36), (-.90, -.38), (.12, -.47), (.09, -.455), (-.52, -.60), (-.49, -.625), (-.20, -.60), (.26, -.71), (.30, -.70), (.55, -.70), (-.70, -.60)): pine(m, r, x, y, Z0, r.uniform(.045, .075))
    for i, (x, y) in enumerate(((-.86, -.375), (-.68, -.565), (-.50, -.43), (-.30, -.595), (-.02, -.462), (.12, -.625), (.24, -.482), (.42, -.638), (.60, -.478), (.72, -.60), (.02, -.24), (.105, -.30))): lamp(m, x, y, on=i in (1, 4, 9))
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(sum(len(f) for _, f in m.d.values()), '面', round(time.time() - t, 2), '秒', [k for k in m.d if k not in MAT])

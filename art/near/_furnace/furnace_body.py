"""推近用的炉身外墙：一层压一层的铆接铁板、凹进去有炭火的窗、走道、竖管、炉沿上铺的钢板。只有推进那几档用，近景那张（art/near/kazdel/）不动。
窗的位置和高低照近景那座（city_kazdel.py 里的 G、SH），炉子的轮廓也不变，近景换到第 1 档才接得上；这里换的是每一样东西怎么搭、什么料子。
样子照官方图：references/near/kazdel/Avg_49_i02.png（窗、竖脊、右边烧穿的洞）、Avg_bg_49_g5_furnaceplatform.png（炉沿上的条状钢板、格栅、透火的舱口）。
单位是城的半径（1 = 地图上 12），角度 0 是东、-90 正对镜头。料子在 furnace_skin.py。"""
import math, random
RAD = math.radians
KEYS = {'iron': 'iron_a', 'iron2': 'iron_b', 'iron3': 'iron_c', 'hotiron': 'hotiron_a', 'throat': 'throat_a', 'stone': 'iron_s', 'slit': 'fire_n', 'slit2': 'fire_n', 'slit3': 'fire_n', 'hot': 'fire_n'}
MOUTH = {**KEYS, 'iron': 'iron_m', 'iron2': 'iron_n', 'iron3': 'iron_n'}          # 炉口里面：钢梁、竖筋，横竖都有，花纹不能按圆周走
HEAT = {'hot': 'fire_4', 'slit': 'fire_3', 'slit2': 'fire_2', 'slit3': 'fire_1'}
MAT = {k: ('#1a1412', 1, 0) for k in ('iron_a', 'iron_b', 'iron_c', 'iron_d', 'iron_g', 'iron_s', 'iron_t', 'iron_m', 'iron_n', 'hotiron_a', 'throat_a', 'iron_k', 'iron_p', 'fire_n', 'fire_1', 'fire_2', 'fire_3', 'fire_4', 'fire_h', 'fire_g')}
pol = lambda d, r: (r * math.cos(RAD(d)), r * math.sin(RAD(d)))


class Named:
    """炉身用自己的一套料子：同一个名字换成炉身那种，城里别处的铁不受影响。细管子也多分几个面"""
    def __init__(s, m, keys=KEYS): s.m, s.keys = m, keys
    def add(s, k, v, f): s.m.add(s.keys.get(k, k), v, f)
    def __getattr__(s, n):
        import citykit
        return lambda *a, **kw: getattr(citykit.M, n)(s, *a, **kw)


# ---------- 小零件 ----------
def rivet(m, k, d, R, z, s, up=.62):
    """墙上的一颗铆钉：矮矮的圆顶"""
    c, q = math.cos(RAD(d)), math.sin(RAD(d)); v = []
    for e, g in ((0, 1.), (up * .7, .82), (up, .42)): v += [((R + e * s) * c - s * g * math.cos(t) * q, (R + e * s) * q + s * g * math.cos(t) * c, z + s * g * math.sin(t)) for t in (i * math.pi / 4 for i in range(8))]
    m.add(k, v, [(j * 8 + i, j * 8 + (i + 1) % 8, j * 8 + 8 + (i + 1) % 8, j * 8 + 8 + i) for j in (0, 1) for i in range(8)] + [tuple(range(16, 24))])
def stud(m, k, x, y, z, s, up=.62):
    """平面上的一颗铆钉"""
    v = []
    for e, g in ((0, 1.), (up * .7, .82), (up, .42)): v += [(x + s * g * math.cos(t), y + s * g * math.sin(t), z + e * s) for t in (i * math.pi / 4 for i in range(8))]
    m.add(k, v, [(j * 8 + i, j * 8 + (i + 1) % 8, j * 8 + 8 + (i + 1) % 8, j * 8 + 8 + i) for j in (0, 1) for i in range(8)] + [tuple(range(16, 24))])
def arc(m, k, R0, R1, z0, z1, a, b, step=1.6, tilt=0., cut=0.):
    """墙上的一块弧形板。tilt：上沿往外翘多少；cut：外沿上下各倒掉一点角"""
    n = max(1, math.ceil((b - a) / step)); v, f = [], []; c = min(cut, (z1 - z0) * .3)
    prof = [(R0, z0), (R1 - c, z0), (R1, z0 + c), (R1 + tilt, z1 - c), (R1 + tilt - c, z1), (R0 + tilt, z1)] if c else [(R0, z0), (R1, z0), (R1 + tilt, z1), (R0 + tilt, z1)]; p = len(prof)
    for i in range(n + 1): d = RAD(a + (b - a) * i / n); v += [(r * math.cos(d), r * math.sin(d), z) for r, z in prof]
    f = [tuple(range(p)), tuple(range(n * p, n * p + p))[::-1]] + [(i * p + j, (i + 1) * p + j, (i + 1) * p + (j + 1) % p, i * p + (j + 1) % p) for i in range(n) for j in range(p)]; m.add(k, v, f)
def tube(m, k, P, r, n=9):
    """一根弯管：P 是一串点"""
    from city_kazdel import norm, cross
    v, f = [], []; N = len(P)
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(N - 1, i + 1)]; w = norm(tuple(b[j] - a[j] for j in range(3))); u = norm(cross(w, (0, 0, 1))) if abs(w[2]) < .97 else (1, 0, 0); q = cross(w, u); v += [tuple(p[j] + r * (math.cos(t) * u[j] + math.sin(t) * q[j]) for j in range(3)) for t in (e * 2 * math.pi / n for e in range(n))]
    m.add(k, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(N - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((N - 1) * n, N * n))])
def hoop(m, k, R, z, a, b, r, n=8, step=2.5): c = max(1, math.ceil((b - a) / step)); tube(m, k, [(*pol(a + (b - a) * i / c, R), z) for i in range(c + 1)], r, n)
def riser(m, k, d, R, z0, z1, r, r_, joints=True):
    """贴着墙的一根竖管，隔一截一道法兰，几处抱箍"""
    x, y = pol(d, R); tube(m, k, [(x, y, z0), (x, y, z1)], r, 12); z = z0 + r_.uniform(.01, .05)
    while joints and z < z1 - .008: tube(m, 'iron_d', [(x, y, z), (x, y, z + .0034)], r * 1.55, 12); m.box('iron_k', *pol(d, R - r * 1.6), z + .0004, r * 2.4, r * 2.6, .0026, RAD(d + 90)); z += r_.uniform(.045, .10)


# ---------- 铁板 ----------
def sheet(m, r, a, b, z0, z1, R, t=.0024, k=None, tilt=0., rivets=True, ribs=None):
    """一块铆在墙上的铁板：四边一圈铆钉，大块的中间压两三道筋"""
    k = k or r.choices(('iron_a', 'iron_b', 'iron_c', 'iron_t'), (5, 4, 2, 2))[0]; arc(m, k, R - .002, R + t, z0, z1, a, b, tilt=tilt, cut=.0006); wide = (b - a) * RAD(1) * R; high = z1 - z0; s = .00105 if high > .016 else .0008; gap = s * r.uniform(5.2, 7.5); e = math.degrees(s * 2.2 / R)
    if rivets and not 14 < ((a + b) / 2) % 360 < 166 and wide > s * 7 and high > s * 6:
        n = max(1, round((wide - s * 5) / gap)); [rivet(m, 'iron_d', a + e + (b - a - 2 * e) * i / n, R + t + tilt * u, z, s) for i in range(n + 1) for z, u in ((z0 + s * 2.2, .1), (z1 - s * 2.2, .9)) if r.random() < .95]
        n = max(1, round((high - s * 5) / gap)); [rivet(m, 'iron_d', d, R + t + tilt * i / n, z0 + s * 2.2 + (high - s * 4.4) * i / n, s) for i in range(1, n) for d in (a + e, b - e) if r.random() < .95]
    if (r.random() < .30 if ribs is None else ribs) and wide > .018 and high > .018:
        for i in range(1, max(2, int(wide / .0095))): d = a + (b - a) * i / max(2, int(wide / .0095)); arc(m, k, R, R + t + .0022, z0 + s * 5, z1 - s * 5, d - .22, d + .22, 1, tilt=tilt, cut=.0007)


# ---------- 窗 ----------
def window(m, r, z, a, b, h, heat, kind, R0, R1):
    """一道透火的窗：往里凹，底下是一层斜着的炭火；上面有过梁，下面有窗台，外面立着栅条。镜头斜着往下看，正好看进去"""
    bed = HEAT[heat]; n = max(2, math.ceil((b - a) / 1.)); row = 7; v = []
    for i in range(n + 1):
        d = RAD(a + (b - a) * i / n)
        for j in range(row): t = j / (row - 1); q = R1 - .0016 + (R0 - R1) * min(1, t * 1.2); y = z + .0002 + h * (.62 * min(1, t * 1.2) + (.40 * (t - 1 / 1.2) * 6 if t > 1 / 1.2 else 0)) + (r.uniform(-.05, .05) * h if 0 < j < row - 1 else 0); v.append((q * math.cos(d), q * math.sin(d), y))
    m.add(bed, v, [(i * row + j, (i + 1) * row + j, (i + 1) * row + j + 1, i * row + j + 1) for i in range(n) for j in range(row - 1)])
    for _ in range(int((b - a) * (.55 if kind != 'arc' else .22))):                                          # 炭块：火上的黑影子
        d, t = r.uniform(a + .5, b - .5), r.uniform(.04, .6) ** 1.3; q = R1 - .002 + (R0 - R1) * t; s = r.uniform(.0013, .0036) * (h / .026) ** .5; m.prism('iron_k', [(pol(d, q)[0] + s * g * math.cos(e), pol(d, q)[1] + s * g * math.sin(e)) for e in (i * math.pi / 3 + r.uniform(-.3, .3) for i in range(6)) for g in (r.uniform(.6, 1.1),)], z + h * .55 * t, z + h * .55 * t + s * r.uniform(.7, 1.3), .6)
    arc(m, 'hotiron_a', R0 - .002, R1 + .0012, z + h, z + h + .0064, a - 1.2, b + 1.2, cut=.0008); arc(m, 'iron_b', R1 - .002, R1 + .0030, z + h + .0052, z + h + .0112, a - 1.8, b + 1.8, cut=.0008)          # 过梁两层
    arc(m, 'hotiron_a', R0 - .002, R1 + .0040, z - .0064, z - .0001, a - 1.4, b + 1.4, cut=.0008); arc(m, 'iron_c', R1 + .0030, R1 + .0072, z - .0086, z - .0036, a - 2.2, b + 2.2, cut=.0010)          # 窗台，前面再一道边
    e = math.degrees(.0036 / R1); [arc(m, 'hotiron_a', R0 - .002, R1 + .0022, z - .002, z + h + .002, *q, cut=.0006) for q in ((a - e, a), (b, b + e))]
    d = a + r.uniform(1., 2.) if not 14 < ((a + b) / 2) % 360 < 166 else b
    while d < b: rivet(m, 'iron_d', d, R1 + .0030, z + h + .0082, .00095); r.random() < .9 and rivet(m, 'iron_d', d + .3, R1 + .0072, z - .0061, .0009); d += r.uniform(1.9, 2.3)
    bar = lambda d, w, lo, hi, out=0., k='iron_k': arc(m, k, R1 - .0045 + out, R1 + .0002 + out, z + h * lo, z + h * hi, d - w / 2, d + w / 2, 2, cut=.0004)
    d = a + r.uniform(3, 6)
    while d < b - 2.5: bar(d, r.uniform(.62, 1.1), -.02, 1.02, .0024, r.choice(('hotiron_a', 'iron_b'))); d += r.uniform(6, 13) if kind != 'arc' else r.uniform(10, 19)          # 粗的立柱，远处也看得见
    if kind == 'comb':          # 从过梁垂下来的一排细齿，长短不一
        d = a + .4
        while d < b - .3: deep = r.choices((.62, .40, -.02), (6, 2, 2))[0]; r.random() < .93 and bar(d, .30, deep, 1.0); d += .84
        arc(m, 'iron_k', R1 - .0050, R1 - .0036, z + h * .66, z + h * .73, a, b)
    elif kind == 'grid':          # 立着的栅条，中间一道横档
        d = a + .8
        while d < b - .4: r.random() < .94 and bar(d + r.uniform(-.1, .1), .40, -.02, 1.02); d += 1.62
        arc(m, 'iron_k', R1 - .0052, R1 - .0034, z + h * .44, z + h * .52, a, b)
    elif kind == 'dent':          # 一格一格的粗齿
        d = a + 1.
        while d < b - .6: bar(d, 1.05, -.02, 1.02); d += 2.5
    elif kind == 'arc' and r.random() < .7: g = r.uniform(.3, .7); arc(m, 'iron_k', R1 - .0050, R1 - .0036, z + h * .70, z + h * .77, a + (b - a) * g, b)


def holes(m, r, R):
    """右边沿烧穿的一片洞：大小不一、边上卷起来，官方图里最乱的那一块"""
    seen = []
    for _ in range(900):
        d, z, s = r.uniform(-32, -2), r.uniform(.948, 1.150), r.choice((.0040, .006, .0085, .0115)) * r.uniform(.8, 1.2); w = math.degrees(s / R)
        if any(math.hypot((d - e) * RAD(1) * R, z - y) < s + q + .0022 for e, y, q in seen) or len(seen) > 58: continue
        seen.append((d, z, s)); n = 11; t0 = r.uniform(0, 6); g = [r.uniform(.74, 1.12) for _ in range(n)]; tall = r.uniform(.8, 1.5)
        ring = lambda f, out: [((R + out) * math.cos(RAD(d + w * f * g[i] * math.cos(t0 + i * 2 * math.pi / n))), (R + out) * math.sin(RAD(d + w * f * g[i] * math.cos(t0 + i * 2 * math.pi / n))), z + s * f * g[i] * tall * math.sin(t0 + i * 2 * math.pi / n)) for i in range(n)]
        m.add('fire_h', ring(1.02, .0008), [tuple(range(n))]); v = ring(1.34, .0004) + ring(1.20, .0036) + ring(1.0, .0040) + ring(.94, .0006); m.add('hotiron_a', v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)])


# ---------- 炉头 ----------
def head(m, r, G, clear):
    """往外鼓的那一圈。先一层满铺的底板，再贴铁板、开窗、挂走道"""
    R1 = .2345; tiers = [.896, .950, .992, 1.040, 1.092, 1.142, 1.1880]
    for i, (z, a, b, k, h) in enumerate(G): window(m, r, z, a, b, h, k, 'comb' if k == 'hot' else ('arc', 'grid', 'arc', 'arc', 'grid', 'arc')[i % 6] if h > .017 else 'grid', .2085, R1)
    hole = lambda d, z: -37 < (d + 180) % 360 - 180 < 1 and .930 < z < 1.160
    for lo, hi in zip(tiers, tiers[1:]):          # 底板和面板：一层一层错开缝，挡着窗的那块不要，换成窗上下的窄条
        for deep, w0, w1, chance in ((.2290, 9, 17, 1.), (.2322, 6, 15, .62)):
            d = r.uniform(0, 8); end = d + 360
            while d < end - .5:
                w = min(r.uniform(w0, w1), end - d); z0, z1 = lo + .0008, hi - .0008
                if r.random() < chance:
                    if clear(d + w / 2, z0, z1 - z0, w / 2 + 1.6): sheet(m, r, d + .12, d + w - .12, z0, z1, deep, tilt=r.uniform(0, .0016))
                    else:
                        for q in range(6):
                            y0, y1 = z0 + (z1 - z0) * q / 6, z0 + (z1 - z0) * (q + 1) / 6
                            if clear(d + w / 2, y0 - .006, y1 - y0 + .014, w / 2 + 1.6): sheet(m, r, d + .12, d + w - .12, y0, y1, deep, rivets=False)
                d += w
    holes(m, r, .2362)
    for i in range(30):          # 后来补上去的板，歪着，大小不一
        d, z, w, h = r.uniform(-184, 4), r.uniform(.90, 1.16), r.uniform(4, 10), r.uniform(.014, .034)
        if clear(d, z, h, w / 2 + 1) and not hole(d, z): sheet(m, r, d - w / 2, d + w / 2, z, z + h, r.uniform(.2350, .2362), .0028, r.choice(('iron_t', 'iron_c', 'iron_b')), r.uniform(-.0012, .0030), True, False)
    for z, a, b, k, h in G[:13]:          # 有几块板垂下来挡住一截窗：窗才有长有短、有断有续
        if b - a > 20 and r.random() < .75: w = r.uniform(3.4, 6.5); d = r.uniform(a + 5, b - 6 - w); sheet(m, r, d, d + w, z - .0035, z + h + .006, R1 + .0034, .0022, r.choice(('hotiron_a', 'iron_c')), r.uniform(.0005, .003), True, False)
    for z in tiers[:-1]:          # 走道：格栅板、栏杆、下面的斜撑
        d = r.uniform(0, 20)
        while d < 366:
            w = r.uniform(14, 46); q = r.uniform(.2460, .2520)
            if all(clear(d + w * t, z - .030, .034, 2) and not hole(d + w * t, 1.) for t in (0, .25, .5, .75, 1)):
                arc(m, 'iron_g', .2300, q, z + .0010, z + .0034, d, d + w); arc(m, 'iron_b', q - .0012, q + .0010, z - .0016, z + .0046, d, d + w, cut=.0005)
                hoop(m, 'iron_d', q - .0008, z + .0172, d, d + w, .00062, 6); hoop(m, 'iron_b', q - .0008, z + .0110, d, d + w, .00046, 6); e = d + .3
                while e < d + w: tube(m, 'iron_b', [(*pol(e, q - .0008), z + .003), (*pol(e, q - .0008), z + .0176)], .00066, 6); r.random() < .5 and m.beam('iron_a', (*pol(e, .232), z - .014), (*pol(e, q - .002), z - .0004), .0022, .0022); e += 2.6
            d += w + r.uniform(6, 26)
    for i in range(46):          # 阀门箱、接线盒：小，带盖板和铆钉
        d, z = r.uniform(0, 360), r.uniform(.885, 1.165); w, h, t = r.uniform(.008, .016), r.uniform(.008, .020), r.uniform(.004, .009)
        if clear(d, z - .012, h + .022, 4) and not hole(d, z): e = math.degrees(w / .235 / 2); arc(m, r.choice(('iron_a', 'iron_b', 'iron_t')), .230, .2355 + t, z, z + h, d - e, d + e, 2, cut=.0012); arc(m, 'iron_c', .230, .2355 + t + .0010, z + h * .18, z + h * .82, d - e * .7, d + e * .7, 2, cut=.0005); [rivet(m, 'iron_d', d + e * .84 * sx, .2355 + t, z + h * (.5 + .4 * sz), .0007) for sx in (-1, 1) for sz in (-1, 1)]
    for i in range(26):          # 一束束贴墙走的竖管
        d, z0 = r.uniform(0, 360), r.uniform(.89, .97); z1 = r.uniform(1.07, 1.19)
        if clear(d + 1.6, z0, z1 - z0, 4) and not hole(d, 1.): [riser(m, r.choice(('iron_b', 'iron_c', 'iron_a')), d + e * 1.35, .2392, z0 + r.uniform(0, .02), z1 - r.uniform(0, .03), r.uniform(.0017, .0030), r) for e in range(r.choice((1, 2, 3)))]
    spine(m, r)


def spine(m, r):
    """正面偏左那道竖脊：两根工字钢夹着梯子一样的横档，外面铆着一块块形状不一的板，顶上收成往上钩的角（官方图里那道发白的脊）"""
    D = -88.; foot = lambda z: .196 + .046 * max(0, min(1, (z - .82) / .10)) ** 1.2
    z = .824
    while z < 1.196:          # 芯：横档和斜拉条
        q = foot(z); arc(m, 'iron_a', q - .012, q, z, z + .0150, D - 3.1, D + 3.1); arc(m, r.choice(('iron_b', 'iron_c')), q - .006, q + .0052, z + .0050, z + .0092, D - 2.7, D + 2.7, cut=.0008); z += .0152
    for e in (-3.2, 3.2):
        zz = [.824 + .375 * i / 9 for i in range(10)]
        for y0, y1 in zip(zz, zz[1:]): p, q = foot(y0), foot(y1); [arc(m, k, p - .008 + o, p + o + .0022, y0, y1 + .0002, D + e - w, D + e + w, 2, tilt=q - p) for k, o, w in (('iron_b', .0100, .62), ('iron_a', .0066, .28), ('iron_b', .0030, .62))]
    z = .846
    while z < 1.176:          # 外面的板，一块压一块，歪的
        h = r.uniform(.022, .044); w = r.uniform(1.9, 4.2); o = D + r.uniform(-1.4, 1.4); q = foot(z) + .0105 + r.uniform(0, .003); sheet(m, r, o - w, o + w, z, z + h, q, .0032, r.choice(('iron_t', 'iron_c', 'iron_t', 'iron_b')), r.uniform(-.002, .005) + foot(z + h) - foot(z), True, r.random() < .5); z += h * r.uniform(.55, 1.25)
    for e, q0 in ((-1.4, .0190), (1.6, .0185)): tube(m, 'iron_c', [(*pol(D + e + .5 * math.sin(i * 1.3), foot(.84 + .34 * i / 8) + q0), .84 + .34 * i / 8) for i in range(9)], .0021, 10)
    hook(m, D, [(.246, 1.150), (.2555, 1.180), (.2540, 1.206), (.2460, 1.232), (.2330, 1.252), (.2180, 1.262)], .0230, .0150); hook(m, D + 4.4, [(.246, 1.158), (.2530, 1.182), (.2500, 1.204), (.2420, 1.222), (.2330, 1.232)], .0088, .0070); hook(m, D - 4.2, [(.246, 1.150), (.2515, 1.176), (.2490, 1.196), (.2430, 1.212)], .0080, .0062)
def hook(m, d, P, w, t):
    """一只钩起来的铁角：根宽尖细，外面一道棱"""
    n = len(P); v = []; c, s = math.cos(RAD(d)), math.sin(RAD(d))
    for i, (R, z) in enumerate(P):
        g = (1 - i / (n - 1)) ** .8 * .94 + .06; a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]; L = math.hypot(b[0] - a[0], b[1] - a[1]); nr, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        for u, o in ((-w / 2, 0), (-w * .18, t * .62), (0, t), (w * .18, t * .62), (w / 2, 0), (0, -t * .45)): q = R + nr * o * g; v.append((q * c - u * g * s, q * s + u * g * c, z + nz * o * g))
    m.add('iron_t', v, [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(n - 1) for j in range(6)] + [tuple(range(6))[::-1], tuple(range((n - 1) * 6, n * 6))])


# ---------- 炉沿 ----------
RI, RO, TOP, FALL = .1915, .2470, 1.2425, .040
top = lambda q: TOP - (q - RI) / (RO - RI) * FALL
def deck(m, k, r0, r1, a, b, lift, t=.002, step=1.5, tip=0.):
    """炉沿坡面上的一块板。tip：往外那头翘多少"""
    n = max(1, math.ceil((b - a) / step)); c = .0006; v = []; prof = [(r0, top(r0) + lift - t), (r0, top(r0) + lift - c), (r0 + c, top(r0 + c) + lift), (r1 - c, top(r1 - c) + lift + tip), (r1, top(r1) + lift - c + tip), (r1, top(r1) + lift - t)]; p = 6
    for i in range(n + 1): d = RAD(a + (b - a) * i / n); v += [(q * math.cos(d), q * math.sin(d), z) for q, z in prof]
    m.add(k, v, [tuple(range(p)), tuple(range(n * p, n * p + p))[::-1]] + [(i * p + (j + 1) % p, (i + 1) * p + (j + 1) % p, (i + 1) * p + j, i * p + j) for i in range(n) for j in range(p)])
def rim(m, r):
    """照熔炉平台那张：里沿一圈格栅，外面两圈条状钢板错缝铺着，几块翘起来，几处小舱口透着火，压着几根管子和放射的工字钢"""
    deck(m, 'iron_k', RI - .001, RO - .001, 0, 360, -.0034, .012, 2); arc(m, 'iron_a', RO - .010, RO - .0010, 1.1760, top(RO) - .001, 0, 360)
    arc(m, 'iron_b', RI - .0006, RI + .0052, TOP - .010, TOP + .0030, 0, 360, cut=.0012); d = 0.
    while d < 360: deck(m, 'iron_d' if r.random() < .3 else 'iron_b', RI + .0050, RI + .0128, d, d + .74, .0004, .003, 2); d += 1.25          # 格栅的齿
    deck(m, 'iron_b', RI + .0126, RI + .0150, 0, 360, .0014, .004); hatch = [(-124, 'b'), (-52, 'a'), (-20, 'b'), (38, 'a'), (100, 'b'), (150, 'a'), (-164, 'a'), (-101, 'a')]
    for ring, r0, r1, w0, w1 in (('a', RI + .0152, .2262, 4.5, 12), ('b', .2268, RO, 7, 17)):
        d = r.uniform(0, 6); end = d + 360
        while d < end - .4:
            w = min(r.uniform(w0, w1), end - d); w = end - d if end - d - w < 3 else w; mid = (d + w / 2 + 180) % 360 - 180; open_ = [q for q, g in hatch if g == ring and abs((q - mid + 180) % 360 - 180) < w / 2 + 1.6]; lift = r.uniform(-.0010, .0012); tip = r.choices((0, .0022, .0045), (8, 2, 1))[0]; k = r.choices(('iron_a', 'iron_b', 'iron_g', 'iron_c', 'iron_t'), (5, 4, 3, 2, 1.4))[0]; s = .0010
            if r.random() < .28: q = r0 + (r1 - r0) * r.uniform(.38, .62); deck(m, k, r0, q - .0003, d + .10, d + w - .10, lift); deck(m, r.choice(('iron_a', 'iron_b', 'iron_c')), q + .0003, r1, d + .10, d + w - .10, r.uniform(-.0010, .0012), tip=tip)
            else: deck(m, k, r0, r1, d + .10, d + w - .10, lift, tip=tip)
            n = max(1, round(w * RAD(1) * r1 / .0072))
            for i in range(n + 1):
                for q, u in ((r0 + .0021, 0), (r1 - .0021, 1)): e = d + .10 + math.degrees(.0021 / q); e += (w - .2 - 2 * math.degrees(.0021 / q)) * i / n; r.random() < .93 and stud(m, 'iron_d', *pol(e, q), top(q) + lift + tip * u - .0001, s)
            for i in range(1, 4): [stud(m, 'iron_d', *pol(e, r0 + (r1 - r0) * i / 4), top(r0 + (r1 - r0) * i / 4) + lift + tip * i / 4 - .0001, s) for e in (d + .10 + math.degrees(.0021 / r1), d + w - .10 - math.degrees(.0021 / r1)) if r.random() < .93]
            d += w
    for q, g in hatch:          # 舱口：一圈框，里面透火，盖子掀在旁边
        r0, r1 = (RI + .0190, .2215) if g == 'a' else (.2312, .2415); w = r.uniform(1.7, 2.6); deck(m, 'iron_k', r0 - .0016, r1 + .0016, q - w - .4, q + w + .4, .0040, .0045); deck(m, 'fire_g', r0, r1, q - w, q + w, .0043, .001); [deck(m, 'iron_b', *e, .0056, .0032) for e in ((r0 - .0016, r0, q - w - .4, q + w + .4), (r1, r1 + .0016, q - w - .4, q + w + .4), (r0, r1, q - w - .4, q - w), (r0, r1, q + w, q + w + .4))]
        for i in range(1, 5): e = q - w + 2 * w * i / 5; deck(m, 'iron_k', r0, r1, e - .13, e + .13, .0052, .0012)
        deck(m, 'iron_t', r0 - .001, r1 + .001, q + w + .7, q + 3 * w + 1.1, .0040, .0016, tip=.003)
    for i in range(15):          # 放射的工字钢，把板压住
        d = i * 24 + r.uniform(-4, 4); e = .42
        if all(not -4 < (d - q + 180) % 360 - 180 < 10.5 for q, _ in hatch): deck(m, 'iron_b', RI + .0150, RO + .0012, d - e, d + e, .0022, .004); deck(m, 'iron_a', RI + .0150, RO + .0006, d - .16, d + .16, .0052, .004); deck(m, 'iron_b', RI + .0150, RO + .0014, d - e, d + e, .0064, .0013); [stud(m, 'iron_d', *pol(d + u, q), top(q) + .0064, .0008) for q in (.2095, .2160, .2225, .2290, .2355, .2420) for u in (-.27, .27)]
    for a, w, q in ((-150, 46, .2242), (-150, 40, .2266), (-74, 38, .2242), (18, 60, .2240), (24, 44, .2264), (112, 50, .2246)):          # 顺着炉沿走的管子和卡子
        c = 30; tube(m, r.choice(('iron_c', 'iron_b')), [(*pol(a + w * i / c, q), top(q) + (.0088 if 0 < i < c else .001)) for i in range(c + 1)], .00105, 10); [deck(m, 'iron_d', q - .0019, q + .0019, a + w * i / 6 - .25, a + w * i / 6 + .25, .0102, .008) for i in range(1, 6)]
    d = 0.
    while d < 360:          # 外沿的立面：一条压边，隔一截一个支座，铆钉
        w = r.uniform(5, 11); arc(m, r.choice(('iron_a', 'iron_b', 'iron_c')), RO - .004, RO + .0012, 1.1772, top(RO) - .0016, d + .1, d + w - .1, cut=.0008); arc(m, 'iron_b', RO - .002, RO + .0050, 1.1840, top(RO) - .0004, d + w - .5, d + w + .5, 2, cut=.0012); n = max(1, round(w / 1.7)); [rivet(m, 'iron_d', d + .8 + (w - 1.6) * i / n, RO + .0012, z, .0009) for i in range(n + 1) for z in (1.1795, top(RO) - .0040)]; d += w
    arc(m, 'iron_b', RO - .002, RO + .0030, 1.1745, 1.1782, 0, 360, cut=.0009)
def socket(m, d, z):
    """横伸的长刺插在墙上的那只座：两层板、一圈粗铆钉"""
    for e, o, h, k in ((5.4, .0040, .046, 'iron_a'), (4.0, .0085, .034, 'iron_b')): arc(m, k, .226, .2380 + o, z - h * .5, z + h * .5, d - e, d + e, 1.5, cut=.0016)
    [rivet(m, 'iron_d', d + 4.7 * u, .2420, z + .0195 * v, .0016) for u in (-1, -.33, .33, 1) for v in (-1, 1)]; [rivet(m, 'iron_d', d + 4.7 * u, .2420, z, .0016) for u in (-1, 1)]; [arc(m, 'iron_a', .238, .2560, z - .016, z + .016, d + u * 2.6 - .5, d + u * 2.6 + .5, 1, cut=.004) for u in (-1, 1)]
def pole_foot(m, d, R, z):
    """竖管从炉沿里伸出来的地方：底座、两道箍。管身和箍单独一种料子（iron_p），最近两档里会拿掉，见 furnace_skin.py"""
    x, y = pol(d, R); z = top(R); tube(m, 'iron_b', [(x, y, z - .004), (x, y, z + .0050)], .0100, 14); tube(m, 'iron_d', [(x, y, z + .0050), (x, y, z + .0080)], .0072, 14); [stud(m, 'iron_d', x + .0084 * math.cos(t), y + .0084 * math.sin(t), z + .005, .0009) for t in (i * math.pi / 3 for i in range(6))]
    for h in (.050, .094): tube(m, 'iron_p', [(x, y, z + h), (x, y, z + h + .0042)], .0062, 12)


def girders(m, r):
    """架在炉口上那几根钢梁：上下加宽成工字钢，两排铆钉，搭在炉沿上的地方有座"""
    for a, b, w in ((158, 20, .012), (-150, 66, .010), (158, 66, .008)):
        p, q = pol(a, .19), pol(b, .19); L = math.hypot(q[0] - p[0], q[1] - p[1]); at = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); nx, ny = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
        for z, h, e in ((1.2078, .0018, .0034), (1.1950, .0018, .0034)): m.beam('iron_n', (*p, z), (*q, z), w + e, h)
        n = int(L / .0085); [stud(m, 'iron_n', at((i + .5) / n)[0] + nx * w * .42 * u, at((i + .5) / n)[1] + ny * w * .42 * u, 1.2095, .00085) for i in range(n) for u in (-1, 1)]
        for t in (.04, .96, .33, .66): x, y = at(t); m.box('iron_n', x, y, 1.1946, w * 2.1, w * 1.5, .0165, math.atan2(q[1] - p[1], q[0] - p[0])); [stud(m, 'iron_n', x + nx * w * .5 * u + ny * w * .8 * -v, y + ny * w * .5 * u + nx * w * .8 * v, 1.2110, .0009) for u in (-1, 1) for v in (-1, 0, 1)]


# ---------- 直筒 ----------
def shaft(m, r, SH, free):
    """炉身下半截：铁板、栅条窗、炉门。只在远处几档看得见，比炉头粗一档"""
    up = {'slit3': 'slit2', 'slit2': 'slit', 'slit': 'hot', 'hot': 'hot'}; [window(m, r, z, a, b, h, up[k], 'dent', .1420, .1640) for z, a, b, k, h in SH]          # 远处才看得见，亮一档才接得上近景
    for lo, hi in zip((.44, .505, .560, .618, .672, .738, .792), (.505, .560, .618, .672, .738, .792, .840)):
        d = r.uniform(0, 8); end = d + 360
        while d < end - 1:
            w = min(r.uniform(9, 22), end - d)
            for q in range(4): y0, y1 = lo + (hi - lo) * q / 4, lo + (hi - lo) * (q + 1) / 4; free(SH, d + w / 2, y0 - .004, y1 - y0 + .008, w / 2 + 1.5) and not (abs((d + w / 2 + 63 + 180) % 360 - 180) < 12 + w / 2 and .55 < y1 and y0 < .63) and sheet(m, r, d + .15, d + w - .15, y0 + .0006, y1 - .0006, .1590, .0024, ribs=False)
            d += w
    window(m, r, .574, -70, -56, .038, 'hot', 'arc', .1420, .1640); [m.box('iron_b', *pol(d, .1665), .562, .008, .010, .062, RAD(d + 90)) for d in (-72.6, -53.4)]; arc(m, 'iron_c', .160, .1745, .5560, .5650, -75, -51, cut=.001)          # 炉门

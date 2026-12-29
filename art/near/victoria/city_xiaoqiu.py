"""小丘郡：照官方图 references/near/victoria/Avg_bg_21_G3_victoria_street_d.png 搭。北边一长栋红砖大楼，两个前角各一座八角角楼顶浅色小圆顶；前面朝南敞开的石板广场，偏西一根方石柱，偏东一座白石像；
东北角一座大拱门正对太阳，光从门洞里斜着照进广场；四周是红砖排楼，曼萨尔顶带老虎窗，底层一溜浅色斜篷。底下是直边的移动城市平台。"""
from citykit import *
MAT = {'brick': ('#6b3b2e', .8, 0), 'brickl': ('#8a4a36', .8, 0), 'brickd': ('#54302a', .85, 0), 'brickb': ('#754334', .8, 0), 'deep': ('#3f2620', .9, 0), 'trim': ('#a39a88', .75, 0), 'trimd': ('#7d7466', .8, 0),
       'dome': ('#c9cbbd', .55, 0), 'domed': ('#9fa397', .6, 0), 'stone': ('#a8a89e', .75, 0), 'stoned': ('#74756d', .8, 0), 'white': ('#d3d5c8', .6, 0),
       'slate': ('#38383a', .6, 0), 'slate2': ('#424142', .6, 0), 'slate3': ('#2f3032', .6, 0), 'lead': ('#504f4c', .6, 0), 'ridge': ('#67635b', .7, 0), 'awn': ('#c8c4b0', .7, 0), 'awnd': ('#4c5a52', .75, 0), 'pot': ('#96745c', .8, 0),
       'slabl': ('#a8ab9c', .8, 0), 'slabl2': ('#9fa294', .8, 0), 'slabl3': ('#b0b3a4', .8, 0), 'slabd': ('#6d706a', .8, 0), 'slabd2': ('#666963', .8, 0), 'slabd3': ('#737670', .8, 0),
       'road': ('#4b4d49', .85, 0), 'pave': ('#80827a', .85, 0), 'vine': ('#46532f', .95, 0), 'vine2': ('#5e6a3c', .95, 0),
       'hull': ('#827f74', .75, 0), 'hulld': ('#65635b', .8, 0), 'iron': ('#2c2f34', .6, 0), 'ironl': ('#4a4e52', .55, 0), 'black': ('#17181a', .9, 0),
       'pane': ('#59605c', .35, 0), 'paneb': ('#8d958b', .35, 0), 'paned': ('#2b2624', .5, 0), 'glow': ('#ffc446', .7, 2.2)}
D = .135                                  # 平台面高
SUN = math.radians(20); SX, SY = math.sin(SUN), math.cos(SUN)   # 太阳在北偏东 20 度

# ── 造型函数 ─────────────────────────────────────
class Fr:
    """一栋楼自己的坐标：u 顺着楼的长边，v 往后；正面朝 -v"""
    def __init__(s, x, y, a=0): s.x, s.y, s.a, s.c, s.s = x, y, a, math.cos(a), math.sin(a)
    def __call__(s, u, v): return s.x + s.c * u - s.s * v, s.y + s.s * u + s.c * v
    def at(s, u, v, a=0): return Fr(*s(u, v), s.a + a)
def bx(m, k, f, u, v, z, w, d, h, t=1.0): m.box(k, *f(u, v), z, w, d, h, f.a, t)
def ex(m, k, f, p, u0, u1):
    """(v,z) 截面顺着楼的长边拉长"""
    n = len(p); m.add(k, [(*f(u0, v), z) for v, z in p] + [(*f(u1, v), z) for v, z in p], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
def on(f, side, s, o):
    """墙面上的一点：side 是哪一面，s 顺着墙，o 是墙离中心多远"""
    return f(*{'S': (s, -o), 'N': (-s, o), 'E': (o, s), 'W': (-o, -s)}[side])
def win(m, k, f, side, s, o, z, w, h, arch=0):
    """贴在墙上的一扇窗；arch 是拱顶的高"""
    p = [(s - w / 2, z), (s + w / 2, z)] + ([(s + w / 2 * math.cos(q * math.pi / 6), z + h - arch + arch * math.sin(q * math.pi / 6)) for q in range(7)] if arch else [(s + w / 2, z + h), (s - w / 2, z + h)]); m.add(k, [(*on(f, side, a, o), b) for a, b in p], [tuple(range(len(p)))])
def ring(m, k, n, a, x, y, P):
    """绕竖轴的多边形筒：P 是一串 (半径, 高)"""
    c, s = [math.cos(a + i * 2 * math.pi / n) for i in range(n)], [math.sin(a + i * 2 * math.pi / n) for i in range(n)]; m.add(k, [(x + r * c[i], y + r * s[i], z) for r, z in P for i in range(n)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)] + [tuple((len(P) - 1) * n + i for i in range(n))])
def clip(p, a, b, c):
    """多边形留下 a*x + b*y >= c 的一半"""
    o = []
    for i in range(len(p)):
        q, s = p[i - 1], p[i]; e, g = a * q[0] + b * q[1] - c, a * s[0] + b * s[1] - c
        if e * g < 0: t = e / (e - g); o.append((q[0] + (s[0] - q[0]) * t, q[1] + (s[1] - q[1]) * t))
        if g >= 0: o.append(s)
    return o

# ── 窗：亮的成片 ─────────────────────────────────
def lamp(r, u, z, lit):
    """这一扇亮不亮：按位置分片，一片里要么多亮要么少亮"""
    q = math.sin(u * 23.1 + z * 9.7) + math.sin(u * 9.3 - z * 31 + 1.7); p = lit * (2.2 if q > .7 else .8 if q > -.3 else .15); t = r.random(); return 'glow' if t < p else 'pane' if t < p + .42 else 'paned'
def grid(m, r, f, side, o, L, z, n, fh, pitch, w, h, lit, u0=0, sill=True, arch=0):
    c = max(1, round(L / pitch)); q = L / c
    for j in range(n):
        for i in range(c): s = u0 - L / 2 + (i + .5) * q; win(m, lamp(r, f.x + s, z + j * fh + f.y, lit), f, side, s, o + .0015, z + j * fh, w, h, arch)

# ── 排楼 ─────────────────────────────────────────
BR = ('brick', 'brick', 'brickb', 'brickd', 'brickb')
def chimney(m, f, u, v, z, h, w=.018, d=.032, n=2):
    bx(m, 'brickb', f, u, v, z, w, d, h); bx(m, 'trimd', f, u, v, z + h, w + .006, d + .006, .007)
    for i in range(n): bx(m, 'pot', f, u, v + (i - (n - 1) / 2) * d / n, z + h + .007, .009, .009, .013)
def awning(m, f, u, v, z, w, k='awn', out=.038): ex(m, k, f, [(v, z), (v - out * .45, z - .007), (v - out, z - .024), (v - out, z - .032), (v, z - .010)], u - w / 2, u + w / 2)
def vines(m, r, g, u, o, z, h):
    """窗外的花藤：贴着墙的一丛，下宽上窄，边是碎的"""
    n = max(3, int(h / .012))
    for q in range(n):
        t = q / n; w = .036 * (1 - .65 * t) * r.uniform(.7, 1.2); c = u + .010 * math.sin(q * 1.7 + u * 90); p = [(c + w * .5 * math.cos(a + .4) * r.uniform(.8, 1.2), z + h * (t + .5 / n) + .011 * math.sin(a + .4)) for a in [i * 1.0472 for i in range(6)]]; m.add('vine' if r.random() < .7 else 'vine2', [(*g(a, -o - .004 - .003 * (q % 2)), b) for a, b in p], [tuple(range(6))])
def row(m, r, f, n, w, d, fl, kind='mansard', shop=False, back=True, lit=.15, fh=.046, vine=.0, chim=.75, dorm=True, dz=0, side=True):
    """一排连着的房子：n 户，每户宽 w、进深 d、fl 层；kind 是 mansard 或 gable。檐口高低两三户一变，变的地方才有出头的山墙和烟囱"""
    L = n * w; z0 = D + dz; o = d / 2; bx(m, 'pave', f, 0, -.006, D - .02, L + .036, d + .052, .027); t = 'trimd' if shop else 'brickl'
    seg, i = [], 0
    while i < n: c = min(r.choice((1, 2, 2, 3)), n - i); seg.append((i, c, r.choice(BR), r.choice((-.008, 0, .006)))); i += c
    for i0, c, k, dh in seg:
        H = fl * fh + (.012 if shop else 0) + dh; ze = z0 + H; W = c * w; U = (i0 + c / 2) * w - L / 2; zs = z0 + (.058 if shop else fh); u0, u1 = U - W / 2, U + W / 2
        bx(m, k, f, U, 0, D - .01, W, d, ze - D + .01); bx(m, t, f, U, 0, zs - .006, W, d + .009, .007); bx(m, t, f, U, 0, ze - .004, W, d + .020, .011)
        if fl > 3: bx(m, 'brickl', f, U, 0, zs + fh * (fl - 2) - .003, W, d + .007, .007)
        for i in range(c):
            g = f.at(u0 + (i + .5) * w, 0)
            for sd, vis in (('S', 1), ('N', back)):
                if not vis: continue
                grid(m, r, g, sd, o, w * .84, zs + (.010 if fh > .04 else .006), fl - 1, fh, .0265 if w > .06 else .024, .0145, min(.025, fh * .56), lit)
                if sd == 'S' and shop: win(m, 'deep', g, sd, 0, o + .001, z0 + .004, w * .92, .046); [win(m, 'glow' if r.random() < lit * 1.6 else 'pane' if r.random() < .5 else 'paned', g, sd, q * w * .22, o + .002, z0 + .008, w * .32, .026) for q in (-1, 1)]; awning(m, g, 0, -o, z0 + .057, w * .86, 'awnd' if r.random() < .14 else 'awn')
                elif w < .06: win(m, lamp(r, g.x, g.y, lit), g, sd, w * .16, o + .0015, z0 + .008, .015, .018); win(m, 'deep', g, sd, -w * .24, o + .001, z0, .014, .027)
                else: win(m, 'deep', g, sd, w * .28 * r.choice((-1, 1)), o + .001, z0, .016, .034); win(m, lamp(r, g.x, g.y, lit), g, sd, 0, o + .0015, z0 + .012, .017, .022)
            if c > 1 and i: bx(m, 'brickd', f, u0 + i * w, 0, z0, .006, d + .006, ze - z0 - .006)      # 户和户之间的落水管
            if vine and r.random() < vine: vines(m, r, g, r.uniform(-.25, .25) * w, o, z0, (ze - z0) * r.uniform(.55, .9))
        ze += .007; ks = r.choice(('slate', 'slate2', 'slate2', 'slate3'))
        if kind == 'mansard':
            h = .044; ex(m, 'slate', f, [(-o + .006, ze), (o - .006, ze), (o - .026, ze + h), (-o + .026, ze + h)], u0, u1); e = o - .024; ex(m, ks, f, [(-e, ze + h - .001), (e, ze + h - .001), (e, ze + h + .004), (0, ze + h + .022), (-e, ze + h + .004)], u0, u1); ex(m, 'ridge', f, [(-.007, ze + h + .016), (.007, ze + h + .016), (.004, ze + h + .027), (-.004, ze + h + .027)], u0, u1); pr = [(-o + .001, ze - .01), (o - .001, ze - .01), (o - .020, ze + h + .008), (0, ze + h + .030), (-o + .020, ze + h + .008)]; zt = ze + h + .008
            for q in (-1, 1):
                if r.random() < .55: bx(m, 'paneb', f, U + r.uniform(-.3, .3) * W, q * e * .5, ze + h + .010, .020, .018, .008)
            for i in range(c if dorm else 0):
                for q in (-1, 1):
                    if q > 0 and not back: continue
                    g = f.at(u0 + (i + .5) * w, 0); v = q * (o - .022); bx(m, 'trimd', g, 0, v, ze, .029, .028, .028); win(m, lamp(r, g.x, g.y + .3, lit), g, 'S' if q < 0 else 'N', 0, o - .0075, ze + .005, .017, .020); ex(m, 'slate', g.at(0, v, math.pi / 2), [(-.018, ze + .027), (.018, ze + .027), (0, ze + .041)], -.017, .017)
        else:
            h = d * .40; ex(m, ks, f, [(-o - .008, ze - .004), (o + .008, ze - .004), (0, ze + h)], u0, u1); ex(m, 'ridge', f, [(-.008, ze + h - .006), (.008, ze + h - .006), (.004, ze + h + .005), (-.004, ze + h + .005)], u0, u1); pr = [(-o, ze - .012), (o, ze - .012), (.003, ze + h + .008), (-.003, ze + h + .008)]; zt = ze + h - .014
        for e, end in ((u0, i0 == 0), (u1, i0 + c == n)):
            a = e + (.006 if e == u0 else -.006); ex(m, 'brickb', f, pr, a - .005, a + .005)
            if (end or e == u1) and r.random() < chim: chimney(m, f, a, r.choice((-1, 1)) * d * (.16 if kind == 'mansard' else .12), zt, r.choice((.026, .034, .042)), n=r.choice((2, 3)) if w > .06 else 2, d=.034 if w > .06 else .024, w=.018 if w > .06 else .015)
    if side: [grid(m, r, f, sd, L / 2 + .001, d * .62, z0 + (.064 if shop else fh + .008), fl - 1, fh, .036, .0145, min(.025, fh * .56), lit) for sd in ('E', 'W')]

def corner(m, r, f, n, w, d, sides='SW'):
    """官方图右边那栋：四层红砖，三道浅色腰线，顶层一排带浅框的拱窗，中间三扇一组的窗，大曼萨尔顶上一排浅石大老虎窗，底层大斜篷"""
    L = n * w; o = d / 2; fh = .056; z = [D, D + .066, D + .066 + fh, D + .066 + fh * 2, D + .070 + fh * 3]; ze = z[4]
    bx(m, 'pave', f, 0, -.006, D - .02, L + .050, d + .070, .027); bx(m, 'brick', f, 0, 0, D - .01, L, d, ze - D + .01)
    for a, h, e in ((z[1] - .004, .008, .010), (z[2], .007, .009), (z[3] - .002, .009, .012), (ze - .006, .014, .026)): bx(m, 'trim', f, 0, 0, a, L + e, d + e, h)
    for sd in sides:
        l, q = (L, o) if sd in 'SN' else (d, L / 2); c = round(l / w); b = l / c; g = f.at(0, 0, {'S': 0, 'W': -math.pi / 2, 'E': math.pi / 2, 'N': math.pi}[sd])
        for i in range(c + 1): bx(m, 'brickl', g, -l / 2 + i * b, -q - .003, D, .014, .012, ze - D - .006)
        for i in range(c):
            u = -l / 2 + (i + .5) * b
            for e in (-1, 1): win(m, 'trim', g, 'S', u + e * b * .22, q + .002, z[3] + .012, .029, .040, .012); win(m, lamp(r, u * 2, 1.1, .22), g, 'S', u + e * b * .22, q + .003, z[3] + .014, .018, .034, .009)
            for j in (1, 2): win(m, 'deep', g, 'S', u, q + .002, z[j] + .012, b * .76, .036); [win(m, lamp(r, u + e * .3, j * 1.3, .26), g, 'S', u + e * b * .25, q + .003, z[j] + .014, .0165, .032) for e in (-1, 0, 1)]
            win(m, 'deep', g, 'S', u, q + .002, D + .004, b * .84, .050); [win(m, 'glow' if (i + (e > 0)) % 3 == 0 else 'pane', g, 'S', u + e * b * .21, q + .003, D + .008, b * .32, .026) for e in (-1, 1)]
            ex(m, 'awn', g, [(-q, D + .062), (-q - .020, D + .056), (-q - .044, D + .036), (-q - .044, D + .027), (-q - .020, D + .048), (-q, D + .054)], u - b * .42, u + b * .42)
    h = .056; ze += .008; b, t = .008, .036; V = [(s1 * (L / 2 - e), s2 * (o - e), a) for e, a in ((b, ze), (t, ze + h)) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add('slate', [(*f(u, v), a) for u, v, a in V], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); bx(m, 'trimd', f, 0, 0, ze + h - .004, L - t * 2 + .010, d - t * 2 + .010, .009); a, b_ = L / 2 - t, o - t; m.add('slate2', [(*f(u, v), z_) for u, v, z_ in ((-a, -b_, ze + h + .004), (a, -b_, ze + h + .004), (a, b_, ze + h + .004), (-a, b_, ze + h + .004), (-a + .05, 0, ze + h + .026), (a - .05, 0, ze + h + .026))], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)]); ex(m, 'ridge', f, [(-.007, ze + h + .020), (.007, ze + h + .020), (.004, ze + h + .031), (-.004, ze + h + .031)], -a + .05, a - .05)
    for sd in sides:
        l, q = (L, o) if sd in 'SN' else (d, L / 2); c = round(l / w); b = l / c; g = f.at(0, 0, {'S': 0, 'W': -math.pi / 2, 'E': math.pi / 2, 'N': math.pi}[sd])
        for i in range(c): u = -l / 2 + (i + .5) * b; bx(m, 'trim', g, u, -q + .028, ze, .048, .036, .042); [win(m, lamp(r, u * 3, 2.2, .3), g, 'S', u + e * .0105, q - .0085, ze + .007, .0145, .028) for e in (-1, 1)]; ex(m, 'trimd', g.at(u, -q + .030, math.pi / 2), [(-.029, ze + .041), (.029, ze + .041), (0, ze + .060)], -.024, .024)
    for u, v in ((-.36, .030), (.02, .030), (.36, .030)): chimney(m, f, u * L, v, ze + h, .040, .030, .036, 3)

# ── 大楼 ─────────────────────────────────────────
def tower(m, r, x, y, R):
    """前角的八角角楼：下面三层小方窗，两道檐，上面一截鼓座开长窗，浅色带肋的小圆顶"""
    a0 = math.pi / 8; ap = R * math.cos(a0); f = Fr(x, y); z1, z2, z3, zt = D + .084, D + .256, D + .322, D + .458
    ring(m, 'brick', 8, a0, x, y, [(R, D - .01), (R, zt)]); ring(m, 'brickd', 8, a0, x, y, [(R + .010, D - .01), (R + .010, z1 - .006)])
    for z, o, h, k in ((z1 - .006, .018, .010, 'brickl'), (z2 - .004, .020, .013, 'brickl'), (z3 - .002, .024, .014, 'brickl'), (zt - .008, .010, .012, 'brickl')): ring(m, k, 8, a0, x, y, [(R + o * .5, z), (R + o, z + h * .5), (R + o, z + h)])
    for i in range(8):                                                                       # 八个角上的壁柱
        t = a0 + i * math.pi / 4; X, Y = x + math.cos(t) * (R - .003), y + math.sin(t) * (R - .003); m.box('brickl', X, Y, D, .017, .017, zt - D - .006, t)
    for i in range(8):
        t = -math.pi / 2 + i * math.pi / 4; g = Fr(x, y, t + math.pi / 2)
        if math.sin(t) > .8: continue
        for j in range(3): win(m, 'glow' if (i, j) in ((0, 1), (7, 2)) or r.random() < .10 else 'paneb', g, 'S', 0, ap + .003, D + (.022, .104, .176)[j], .022, .034)
        win(m, 'trimd', g, 'S', 0, ap + .002, z3 + .024, .036, .091, .016); win(m, 'glow' if i in (0, 1) else 'paneb', g, 'S', 0, ap + .004, z3 + .030, .024, .080, .012); bx(m, 'brickd', g, 0, -ap - .004, z3 + .032, .004, .004, .074); [bx(m, 'brickd', g, 0, -ap - .004, z3 + q, .024, .004, .004) for q in (.052, .076)]
    Q = R * .97; P = [(Q * math.cos(q * math.pi / 14), zt + .004 + Q * 1.02 * math.sin(q * math.pi / 14)) for q in range(7)]; ring(m, 'domed', 8, a0, x, y, [(R + .004, zt), (R + .004, zt + .012), (Q, zt + .012)]); ring(m, 'dome', 16, 0, x, y, P)
    for i in range(8):                                                                       # 圆顶上的肋
        t = a0 + i * math.pi / 4; q = [(x + (p + .003) * math.cos(t), y + (p + .003) * math.sin(t), z + .001) for p, z in P]; [m.beam('white', q[j], q[j + 1], .011, .006) for j in range(6)]
    zz = P[-1][1]; ring(m, 'white', 8, a0, x, y, [(.026, zz - .006), (.026, zz + .004), (.018, zz + .006), (.018, zz + .020), (.022, zz + .021), (.006, zz + .034)]); m.box('trim', x, y, zz + .030, .010, .010, .028)

BXC, BW, BY0, BY1 = -.085, .80, .205, .535       # 大楼中心 x、宽、前墙、后墙
def hall(m, r):
    f = Fr(BXC, (BY0 + BY1) / 2); o = (BY1 - BY0) / 2; W = BW; tx = W / 2 - .055; z1, z2, z3, z4 = D + .084, D + .256, D + .322, D + .408; iw = (tx - .090) * 2
    bx(m, 'pave', f, 0, -.012, D - .02, W + .09, o * 2 + .085, .026); bx(m, 'pave', f, 0, -o - .030, D, iw, .050, .012)      # 门前两级台阶
    bx(m, 'brick', f, 0, 0, D - .01, W - .02, o * 2, z3 - D + .01); bx(m, 'brickd', f, 0, -.006, D - .01, W - .012, o * 2, z1 - D)
    for z, e, h, k in ((z1 - .006, .012, .011, 'brickl'), (z2, .016, .012, 'brickl'), (z3, .024, .016, 'brickl')): bx(m, k, f, 0, 0, z, W - .02 + e * 2, o * 2 + e * 2, h)
    # 正面：五段里的中间一段，四扇通高的拱窗陷在成对的壁柱之间，窗下一排栏杆；底层一排小拱门
    n = 4; q = iw / n
    bx(m, 'deep', f, 0, -o - .001, z1 + .005, iw, .004, z2 - z1 - .004)
    for i in range(n + 1):
        u = -iw / 2 + i * q
        for e in ((-1, 1) if 0 < i < n else (1,) if i == 0 else (-1,)): bx(m, 'brickl', f, u + e * .0125, -o - .008, z1 + .004, .015, .020, z2 - z1 - .004); bx(m, 'brickb', f, u + e * .0125, -o - .009, z2 - .012, .019, .024, .012)
        bx(m, 'brickb', f, u, -o - .012, D, .034, .018, z1 - D - .004)
    for i in range(n):
        u = -iw / 2 + (i + .5) * q; win(m, 'trimd', f, 'S', u, o + .0040, z1 + .018, .046, .146, .023); win(m, 'glow' if i in (1, 2) else 'paneb', f, 'S', u, o + .0050, z1 + .020, .034, .138, .017)
        bx(m, 'brickd', f, u, -o - .005, z1 + .02, .005, .004, .124); [bx(m, 'brickd', f, u, -o - .005, z1 + z, .034, .004, .005) for z in (.046, .073, .100, .127)]
        bx(m, 'trimd', f, u, -o - .010, z1 + .005, q - .046, .010, .020); win(m, 'deep', f, 'S', u, o + .0085, D + .006, .040, .062, .020); win(m, 'glow' if i == 2 else 'paned', f, 'S', u, o + .0095, D + .008, .026, .050, .013)
    for s in (-1, 1):                                                                        # 两边窄的一段：壁柱
        for e in (0, 1): bx(m, 'brickl', f, s * (iw / 2 + .012 + e * .018), -o - .004, z1, .011, .012, z2 - z1)
    # 檐壁：两条凹进去的长格
    for i in range(3): bx(m, 'deep', f, (i - 1) * iw / 3, -o - .001, z2 + .024, iw / 3 - .020, .004, .024)
    # 半层：退进去，小方窗，前面一道栏杆
    ob = o - .022; bx(m, 'brickb', f, 0, 0, z3 + .014, W - .07, ob * 2, z4 - z3 - .014); bx(m, 'brickl', f, 0, 0, z4 - .003, W - .05, ob * 2 + .018, .012)
    for i in range(6): u = -iw / 2 + (i + .5) * iw / 6; win(m, 'glow' if i == 4 else 'paneb', f, 'S', u, ob + .003, z3 + .026, .024, .030); bx(m, 'brickl', f, u + iw / 12, -ob - .004, z3 + .014, .012, .010, z4 - z3 - .018)
    for i in range(9): bx(m, 'brickb', f, -iw / 2 + .02 + i * (iw - .04) / 8, -o - .010, z3 + .016, .014, .014, .020)
    bx(m, 'brickl', f, 0, -o - .010, z3 + .034, iw, .016, .007)
    # 屋顶：暗的缓坡四坡顶，西半边立一个浅色玻璃天窗盒子，几组烟囱
    a, b, zr, e = W / 2 - .045, ob - .010, z4 + .009, .105; V = [(-a, -b, zr), (a, -b, zr), (a, b, zr), (-a, b, zr), (-a + e, 0, zr + .062), (a - e, 0, zr + .062)]
    m.add('slate', [(*f(u, v), z) for u, v, z in V], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)]); ex(m, 'ridge', f, [(-.009, zr + .054), (.009, zr + .054), (.005, zr + .069), (-.005, zr + .069)], -a + e, a - e)
    for i in range(4): bx(m, 'paneb', f, .035 + i * .052, -.066, zr + .026, .030, .030, .012)
    bx(m, 'domed', f, -.13, -.02, zr + .020, .20, .085, .056); bx(m, 'white', f, -.13, -.02, zr + .076, .212, .097, .007); [bx(m, 'domed', f, -.13 + (i - 2) * .042, -.02, zr + .083, .008, .097, .005) for i in range(5)]; [win(m, 'pane' if i != 3 else 'glow', f.at(-.13, -.02), 'S', -.08 + i * .032, .0440, zr + .048, .021, .022) for i in range(6)]
    for u, v, d_ in ((.085, .035, .036), (.215, .020, .036), (-.275, .035, .036)): chimney(m, f, u, v, zr + .030, .062, .024, d_, 2)
    # 两侧和后面
    for side, l, e in (('W', o, W / 2 - .01), ('E', o, W / 2 - .01)):
        for i in range(5): s = (-.10 + i * .055) * (1 if side == 'E' else -1); g = f; [win(m, lamp(r, s, z, .22), g, side, s, e + .002, z, .020, .034) for z in (D + .022, D + .104, D + .176, D + .268)]; [bx(m, 'brickl', f, (e + .003) * (1 if side == 'E' else -1), s * (1 if side == 'E' else -1) + .0275, z1, .010, .012, z2 - z1)]
    for s in (-1, 1): tower(m, r, BXC + s * (tx + .008), BY0 + .036, .088)
    # 后翼：往北低下去的两级，山墙出头
    for u, w, d, h in ((-.24, .24, .09, .255), (.20, .26, .09, .235)):
        g = f.at(u, o + .035); bx(m, 'brick', g, 0, 0, D, w, d, h); ex(m, 'slate', g, [(-d / 2, D + h), (d / 2, D + h), (0, D + h + .045)], -w / 2, w / 2); [ex(m, 'brickl', g, [(-d / 2, D + h - .01), (d / 2, D + h - .01), (0, D + h + .060)], e - .006, e + .006) for e in (-w / 2, w / 2)]

# ── 东北角的大拱门 ───────────────────────────────
GX, GY = .558, .262
def gate(m, r):
    f = Fr(GX, GY, -SUN); w, op, sp, H, d = .225, .150, .110, .262, .056; R = op / 2; n = 10; A = [(R * math.cos(math.pi * i / n), D + sp + R * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for s in (-1, 1): u = s * (op + (w - op) / 2) / 2; bx(m, 'brick', f, u, 0, D - .01, (w - op) / 2, d, H + .01); bx(m, 'brickl', f, s * (w / 2 - .010), -d / 2 - .003, D, .020, .012, H - .01); bx(m, 'trimd', f, u, 0, D + sp - .008, (w - op) / 2 + .006, d + .012, .010)
    for (u0, z0), (u1, z1) in zip(A, A[1:]):
        for v0, v1 in ((-d / 2, d / 2),): m.add('brick', [(*f(u, v), z) for u, v, z in ((u0, v0, z0), (u1, v0, z1), (u1, v0, D + H), (u0, v0, D + H), (u0, v1, z0), (u1, v1, z1), (u1, v1, D + H), (u0, v1, D + H))], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1)])
        k = 1.20; Q = [(u * (k if j else 1), D + sp + (z - D - sp) * (k if j else 1)) for j in (0, 1) for u, z in ((u0, z0), (u1, z1))]; m.add('trim', [(*f(u, v), z) for v in (-d / 2 - .010, -d / 2 + .004) for u, z in (Q[0], Q[1], Q[3], Q[2])], [(0, 1, 2, 3), (0, 4, 5, 1), (3, 2, 6, 7)])
    bx(m, 'trim', f, 0, 0, D + H - .030, w + .014, d + .016, .009); bx(m, 'brickb', f, 0, 0, D + H, w, d, .016); bx(m, 'trim', f, 0, 0, D + H + .014, w + .022, d + .022, .012)
    for s in (-1, -.34, .34, 1): bx(m, 'trimd', f, s * (w / 2 - .012), 0, D + H + .026, .016, .016, .022, .55)
    chimney(m, f, -.045, .012, D + H + .024, .040, .060, .026, 1)

# ── 广场 ─────────────────────────────────────────
SQ = (-.505, .560, -.600, .150)               # 广场 x0 x1 y0 y1
LA, LB = .075, .292                           # 斜带的两条边（y=0 处的 x），都顺着太阳的方向：西边亮、中间暗、东边亮
OB, ST = (-.285, -.035), (.215, -.215)
def square(m, r):
    x0, x1, y0, y1 = SQ; m.box('pave', (x0 + x1) / 2, (y0 + y1) / 2, D - .02, x1 - x0 + .024, y1 - y0 + .024, .026); z = D + .009; g = SX / SY; ny = 16; h = (y1 - y0) / ny
    for j in range(ny):
        w = .071; o = (j % 2) * w / 2
        for i in range(-1, 17):
            a, b, c, d = max(x0, x0 + i * w - o), min(x1, x0 + (i + 1) * w - o), y0 + j * h, y0 + (j + 1) * h
            if b - a < .004: continue
            p = [(a, c), (b, c), (b, d), (a, d)]; t = r.random(); q = 0 if t < .5 else 1 if t < .78 else 2; l, k = ('slabl', 'slabl2', 'slabl3')[q], ('slabd', 'slabd2', 'slabd3')[q]
            for k, v in ((l, clip(p, -1, g, -LA)), (k, clip(clip(p, 1, -g, LA), -1, g, -LB)), (l, clip(p, 1, -g, LB))):
                if len(v) > 2: m.add(k, [(X, Y, z) for X, Y in v], [tuple(range(len(v)))])
def obelisk(m):
    """方石柱：外撇的脚，一道腰线，往上收，柱头外挑一圈，再上一截细的，顶上横出两个小耳"""
    x, y = OB; q = math.pi / 4; s2 = math.sqrt(2) / 2; R = lambda P, k='stone': ring(m, k, 4, q, x, y, [(w * s2, D + z) for w, z in P])
    R([(.200, .006), (.200, .014)], 'slabd'); R([(.134, .012), (.134, .024)], 'stoned'); R([(.112, .020), (.082, .042), (.061, .072), (.054, .104)]); R([(.064, .104), (.064, .112)], 'stoned'); R([(.051, .112), (.036, .276)]); R([(.036, .276), (.056, .294), (.056, .304)], 'stone'); R([(.032, .304), (.027, .366)]); m.box('stoned', x, y, D + .348, .058, .016, .010); R([(.020, .366), (.006, .380)])
def statue(m):
    """白石像：黑铁栏杆围着的黑台，浅色方台座，披袍的人，朝西的一只手举过头"""
    x, y = ST; m.box('iron', x, y, D, .250, .215, .030); m.box('ironl', x, y, D + .030, .240, .205, .004)
    for a, b, w, d in ((0, -.100, .236, .009), (0, .100, .236, .009), (-.115, 0, .009, .200), (.115, 0, .009, .200)): m.box('iron', x + a, y + b, D + .062, w, d, .008); m.box('iron', x + a, y + b, D + .036, w, d, .006)
    for i in range(9):
        u = -.115 + i * .02875; [m.box('iron', x + u, y + v, D + .030, .009, .009, .036) for v in (-.100, .100)]
        if 0 < i < 8: v = -.100 + i * .025; [m.box('iron', x + s * .115, y + v, D + .030, .009, .009, .036) for s in (-1, 1)]
    m.box('trim', x, y, D + .030, .100, .090, .014); m.box('white', x, y, D + .044, .082, .074, .078); m.box('white', x, y, D + .120, .098, .088, .012); z = D + .132
    P = [(.036, .027, 0), (.037, .029, .034), (.032, .026, .070), (.034, .025, .100), (.035, .021, .116), (.014, .013, .125)]; n = 8; V = [(x + .004 + a * math.cos(i * math.pi / 4 + .39), y + b * math.sin(i * math.pi / 4 + .39), z + h) for a, b, h in P for i in range(n)]
    m.add('white', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(P) - 1) for i in range(n)] + [tuple((len(P) - 1) * n + i for i in range(n))])
    ring(m, 'white', 8, 0, x + .002, y, [(.012, z + .120), (.016, z + .131), (.016, z + .142), (.008, z + .153)])
    m.beam('white', (x - .024, y - .004, z + .096), (x - .037, y - .006, z + .136), .018, .018); m.beam('white', (x - .037, y - .006, z + .134), (x - .032, y - .006, z + .186), .016, .012); m.beam('white', (x + .030, y - .010, z + .104), (x + .010, y - .028, z + .068), .018, .016)
    for e in (-.014, .004, .022): m.beam('domed', (x + e, y - .029, z + .002), (x + e * .6 + .010, y - .024, z + .092), .006, .006)
def furniture(m, r):
    g = SX / SY; L = lambda y: LA - .004 + g * y
    for i in range(9): y = .070 - i * .073; ring(m, 'stone', 8, 0, L(y), y, [(.015, D + .008), (.015, D + .016), (.0105, D + .018), (.0095, D + .042)]); ring(m, 'trim', 8, 0, L(y), y, [(.0135, D + .042), (.0135, D + .050), (.010, D + .053)])
    for x, y, a in ((-.37, -.30, 0), (-.20, -.38, 0), (-.40, -.47, 0), (.505, -.30, math.pi / 2), (.505, -.50, math.pi / 2), (-.02, -.50, 0)): f = Fr(x, y, a); [bx(m, 'stone', f, e * .021, 0, D + .008, .018, .026, .015) for e in (-1, 1)]; bx(m, 'black', f, 0, 0, D + .008, .030, .020, .012); bx(m, 'trim', f, 0, 0, D + .022, .064, .031, .010)
    for x, y in ((-.44, -.20), (.10, .07)):                                                  # 卖吃食的小推车
        m.box('white', x, y, D + .018, .046, .030, .026); [m.box('iron', x + s * .020, y - .012, D + .044, .006, .006, .030) for s in (-1, 1)]; [m.box('iron', x + s * .020, y + .012, D + .044, .006, .006, .030) for s in (-1, 1)]; m.box('white', x, y, D + .072, .056, .040, .010, 0, .55); m.box('iron', x, y - .016, D + .006, .034, .005, .018)
def lamps(m):
    f = Fr(GX, GY, -SUN)                                                                     # 拱门后面的大街：两条人行道
    for u in (-.080, .080): bx(m, 'pave', f, u, .300, D - .01, .022, .53, .016)
    for x, y, on_ in ((-.535, -.52, 1), (-.535, -.30, 0), (-.535, -.08, 1), (-.535, .14, 1), (-.545, .36, 1), (-.545, .56, 0), (.590, -.46, 1), (.590, -.22, 1), (.590, .02, 0), (-.30, -.63, 1), (.02, -.63, 0), (.34, -.63, 1), (*f(-.080, .16), 1), (*f(-.080, .36), 0), (*f(.080, .26), 1), (*f(.080, .46), 1)):
        m.box('iron', x, y, D, .018, .018, .016); m.box('iron', x, y, D + .016, .010, .010, .062); m.box('glow' if on_ else 'pane', x, y, D + .078, .013, .013, .015); m.box('iron', x, y, D + .093, .020, .020, .007, 0, .5)

# ── 平台 ─────────────────────────────────────────
OUT = [(-.95, -.66), (-.89, -.72), (.89, -.72), (.95, -.66), (.95, .71), (.84, .82), (-.84, .82), (-.95, .71)]
def deck(m, r):
    sh = lambda k: [(x * (1 - k / .95), y * (1 - k / .77)) for x, y in OUT]; m.prism('black', sh(.050), -.3, .076); m.prism('hull', OUT, .074, D - .010); m.prism('hulld', sh(-.010), D - .022, D - .010); m.prism('road', sh(.004), D - .012, D); m.prism('hulld', sh(-.004), .068, .080)
    n = len(OUT)
    for i in range(n):
        p, q = OUT[i], OUT[(i + 1) % n]; dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); a = math.atan2(dy, dx); f = Fr((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, a)      # -v 朝外
        bx(m, 'hull', f, 0, .010, D - .004, L, .016, .020); c = max(1, round(L / .078))
        for j in range(c):
            u = -L / 2 + (j + .5) * L / c; bx(m, 'hulld' if j % 4 else 'trimd', f, u, -.004, .076, .016 if j % 4 else .026, .016, D - .088)
        bx(m, 'black', f, 0, -.001, D - .030, L, .004, .008)
        for j in range(c):
            if j % 5 in (1, 3) and L > .3: bx(m, 'iron' if j % 5 == 1 else 'hulld', f, -L / 2 + (j + 1) * L / c, -.002, .082, .040, .008, .018)
        if L < .5: continue
        c = round(L / .24); w = L / c                                                      # 履带：一节一节，两头削角
        for j in range(c):
            u = -L / 2 + (j + .5) * w; l = w / 2 - .016; P = [(-l, .006), (-l + .028, -.030), (l - .028, -.030), (l, .006), (l, .030), (l - .026, .060), (-l + .026, .060), (-l, .030)]; g = f.at(u, .026)
            m.add('iron', [(*g(a_, v), z) for v in (-.030, .05) for a_, z in P], [tuple(range(8)), tuple(range(15, 7, -1))] + [(i_, 8 + i_, 8 + (i_ + 1) % 8, (i_ + 1) % 8) for i_ in range(8)])
            for t in range(5): bx(m, 'ironl', g, -l + .036 + t * (2 * l - .072) / 4, -.032, -.008, .021, .010, .054)
    f = Fr(0, -.72)                                                                          # 朝南两处升降梯井
    for u in (-.34, .47):
        bx(m, 'iron', f, u, -.008, -.10, .100, .020, D + .100); bx(m, 'black', f, u, -.010, -.10, .070, .020, D + .090); bx(m, 'hull', f, u - .046, -.012, -.10, .014, .024, D + .112); bx(m, 'hull', f, u + .046, -.012, -.10, .014, .024, D + .112); bx(m, 'hulld', f, u, -.014, .030, .066, .020, .034); bx(m, 'glow', f, u, -.026, .046, .020, .003, .012)
        bx(m, 'iron', f, u, .034, D, .100, .048, .046); bx(m, 'lead', f, u, .034, D + .046, .112, .060, .008); bx(m, 'glow', f, u + .02, .0095, D + .016, .018, .002, .014)

# ── 街区 ─────────────────────────────────────────
def small(m, r, x, y, n, fl=2, a=0, vine=.4): row(m, r, Fr(x, y, a), n, .047, .054, fl, 'gable', vine=vine, fh=.037, chim=.6, lit=.17)
def bush(m, r, x, y):
    for _ in range(r.choice((1, 2, 3))): X, Y, q = x + r.uniform(-.022, .022), y + r.uniform(-.008, .008), r.uniform(.009, .015); m.prism('vine', poly(6, q, r.random(), X, Y), D, D + q * 1.5, .5)
def town(m, r):
    q = math.pi / 2
    corner(m, r, Fr(.785, -.500), 4, .076, .150)                                             # 东南角：官方图右边那栋
    row(m, r, Fr(.722, -.060, -q), 6, .080, .120, 4, shop=True); row(m, r, Fr(-.785, -.400), 4, .074, .124, 4, shop=True, lit=.2)
    for y, n, fl in ((-.150, 4, 4), (.145, 3, 3), (.445, 4, 4)): row(m, r, Fr(-.700, y, q), n, .074, .120, fl, shop=True)
    row(m, r, Fr(-.700, .695, q), 2, .070, .110, 3, shop=True)
    # 后面两三层的小排屋：一排排屋脊东西向，中间隔着后院，院里有点绿
    for i in range(10):
        y = -.262 + i * .108; small(m, r, -.862, y, 3, 2 + (i % 4 == 2)); i < 9 and i % 3 != 1 and bush(m, r, -.862 + r.uniform(-.04, .04), y + .052)
    for i in range(6):
        y = -.335 + i * .108; small(m, r, .866, y, 3, 2 + (i % 3 == 1)); i % 3 != 2 and bush(m, r, .866 + r.uniform(-.04, .04), y + .052)
    # 大楼和拱门之间的一栋，拱门后面大街两边
    row(m, r, Fr(.418, .335), 1, .082, .125, 3, shop=True)
    for i in range(4):
        y = .462 + i * .098; w0 = .385; e = GX + (y - GY) * SX / SY - .100; n = int((e - w0) / .047 + .35); small(m, r, w0 + n * .0235, y, n, 2 + (i == 1))
        y = .330 + i * .112; e = GX + (y - GY) * SX / SY + .104; n = int((.940 - e) / .047 + .35); small(m, r, .940 - n * .0235, y, n, 2 + (i == 2))
    # 大楼背后
    row(m, r, Fr(-.075, .725), 11, .074, .115, 4, lit=.1)
    # 西南角的矮排屋
    row(m, r, Fr(-.712, -.620), 8, .052, .074, 2, 'gable', vine=.75, lit=.16, fh=.040)

def build(m):
    r = random.Random(21); deck(m, r); square(m, r); hall(m, r); gate(m, r); obelisk(m); statue(m); furniture(m, r); lamps(m); town(m, r)

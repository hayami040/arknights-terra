"""伊比利亚之眼（大灯塔）：礁石上一根近黑的粗高塔，塔脚一束参差的竖棱方柱，旁边几座小塔和一道细拱桥。
照 Avg_bg_27_g19_lighthouse_front.png（正面）和 Avg_27_i27.png（仰视塔脚）。塔顶官方没画，做得简单。半径 1 约 254 像素，礁石只占到 0.56。"""
from citykit import *
MAT = {'hull': ('#33393d', .72, .025), 'groove': ('#1c2023', .9, 0), 'rib': ('#353b3f', .7, .055), 'ribe': ('#404546', .62, .09), 'top': ('#3e4344', .6, .03),
       'pil': ('#394044', .72, .040), 'pild': ('#2b3033', .78, .014), 'seam': ('#464c4d', .7, .10), 'door': ('#0d0f11', 1, 0), 'cell': ('#aebcbd', .5, .22), 'slab': ('#7c7f68', .75, .06),
       'rock': ('#2a2c2a', .85, 0), 'rock2': ('#474b46', .85, .012), 'rock3': ('#5d625d', .85, .015), 'moss': ('#727c49', .95, 0), 'moss2': ('#464b39', .95, 0), 'salt': ('#c9ccc8', .8, .03),
       'skin': ('#33393d', .85, .012), 'skin2': ('#2a2f33', .9, .008),          # 只用于推进：塔身的竖棱、缝、铁箍压成几乎一个颜色，塔脚各处的亮面也压暗（rib、ribe、top、seam、pil），推到跟前才化得成底。近景那份没改
       'lamp': ('#ffc078', .6, 1.8), 'frame': ('#22272a', .7, 0)}
FRONT = math.radians(-100)                                              # 正门朝南略偏西，正对镜头
VIEW = math.radians(-115)                                               # 镜头从这个方位看过来（塔在画面右边，看见的是南面和西南面）
P = lambda a, r: (r * math.cos(a), r * math.sin(a))

# ---------- 小工具 ----------
def tilt(m, sub, x, y, z, ang, to):
    """把 sub（自己的脚在原点）朝方位角 to 倒 ang 弧度，再放到 (x,y,z)"""
    c, s = math.cos(ang), math.sin(ang); ux, uy = math.cos(to), math.sin(to)
    def f(p): q = p[0] * ux + p[1] * uy; t = -p[0] * uy + p[1] * ux; q, h = q * c + p[2] * s, -q * s + p[2] * c; return (x + q * ux - t * uy, y + q * uy + t * ux, z + h)
    for k, (v, F) in sub.d.items(): m.add(k, [f(p) for p in v], F)
def hsh(i, j, s): n = (i * 374761393 + j * 668265263 + s * 982451653) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535
def vn(x, y, s):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (hsh(i, j, s) * (1 - u) + hsh(i + 1, j, s) * u) * (1 - v) + (hsh(i, j + 1, s) * (1 - u) + hsh(i + 1, j + 1, s) * u) * v
fbm = lambda x, y, s: (vn(x, y, s) * 4 + vn(x * 2.1, y * 2.1, s + 1) * 2 + vn(x * 4.3, y * 4.3, s + 2)) / 7

def column(m, x, y, z0, z1, w, d, a, body='pil', led='rib', knock=0., step=.55, n=3):
    """一根竖棱方柱：下半截略宽，上半截退一级，四面贴竖条，顶上一块平的亮面，有的再顶一个小方块"""
    H = z1 - z0; zs = z0 + H * step; ca, sa = math.cos(a), math.sin(a)
    m.box(body, x, y, z0, w * 1.10, d * 1.10, zs - z0, a); m.box(led, x, y, zs, w * 1.10, d * 1.10, .003, a); m.box('groove', x, y, zs + .003, w * .94, d * .94, .010, a); m.box(body, x, y, zs + .010, w, d, z1 - zs - .010, a); m.box('top', x, y, z1, w * .98, d * .98, .006, a)
    for za, zb, k in ((z0, zs - .012, 1.10), (zs + .022, z1 - .012, 1.0)):
        if zb - za < .03: continue
        for ux, uy, L, D in ((ca, sa, w, d), (-sa, ca, d, w)):
            for sg in (-1, 1):
                nx, ny = (-uy * sg, ux * sg); q = max(2, round(L * n / .055)); e = (nx * math.cos(.35) + ny * math.sin(.35)) > .55
                for i in range(q): t = ((i + .5) / q - .5) * L * k; m.box('ribe' if e else 'rib', x + ux * t + nx * (D * k / 2 + .002), y + uy * t + ny * (D * k / 2 + .002), za, L * k / q * .52, .006, zb - za, math.atan2(uy, ux))
    if knock: m.box(body, x, y, z1 + .006, w * .62, d * .62, knock, a); m.box('top', x, y, z1 + .006 + knock, w * .66, d * .66, .005, a)

# ---------- 礁石 ----------
OUT = [(-.62, .04), (-.57, .20), (-.40, .30), (-.20, .40), (.04, .43), (.22, .36), (.40, .32), (.57, .18), (.67, -.02), (.66, -.18), (.46, -.30), (.34, -.38), (.17, -.37), (.05, -.46), (-.12, -.39), (-.24, -.45), (-.40, -.37), (-.54, -.33), (-.60, -.16)]
def edge(x, y):
    """离礁石轮廓多远，里面是正的"""
    d = 9
    for i in range(len(OUT)): (a, b), (c, e) = OUT[i], OUT[(i + 1) % len(OUT)]; u, v = c - a, e - b; t = max(0, min(1, ((x - a) * u + (y - b) * v) / (u * u + v * v))); d = min(d, math.hypot(x - a - u * t, y - b - v * t))
    return d if inside((x, y), OUT) else -d
def reef(x, y):
    q = edge(x, y) + (fbm(x * 7 + 3, y * 7 + 5, 11) - .5) * .20; r = math.hypot(x, y); h = -.12 + min(1, max(0, (q + .05) / .12)) * .15
    n = fbm(x * 5.2, y * 7.5, 23); h += (n - .40) * .20 * min(1, max(0, (q + .02) / .10)); st = .030; k = h / st; f = k - math.floor(k); h = (math.floor(k) + min(1, f * 1.9)) * st if h > .012 else h          # 压成一层层的石台
    if r < .25: h = max(h, .050)
    return min(h, .115)
def rocks(m):
    r = random.Random(8); g = .0185; N = 37; V = {}
    for i in range(-N, N + 1):
        for j in range(-N, N + 1): x = (i + (j % 2) * .5) * g + r.uniform(-.3, .3) * g; y = j * g * .9 + r.uniform(-.3, .3) * g; V[i, j] = (x, y, reef(x, y))
    for i in range(-N, N):
        for j in range(-N, N):
            a, b, c, d = V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1]
            for T in (((a, b, d), (b, c, d)) if j % 2 == 0 else ((a, b, c), (a, c, d))):
                z = [p[2] for p in T]; lo, hi = min(z), max(z); X, Y = sum(p[0] for p in T) / 3, sum(p[1] for p in T) / 3
                if hi < -.05: continue
                u = fbm(X * 12 + 9, Y * 12, 41)
                if hi < .014:
                    if u > .59 and hi > -.026: m.add('salt', [(p[0], p[1], .006 + .003 * (p[2] > -.03)) for p in T], [(0, 1, 2)])
                    continue
                w = fbm(X * 5 + 4, Y * 6 + 1, 57); k = 'salt' if lo < .002 and u > .57 else 'moss' if hi - lo < .010 and w > .62 and u > .47 else 'moss2' if w > .60 and u > .42 else 'rock3' if hi - lo < .008 and u > .44 else 'rock2' if u > .47 else 'rock'; m.add(k, list(T), [(0, 1, 2)])
    for x, y, s in ((-.60, -.26, .035), (-.52, -.32, .022), (-.44, -.40, .028), (.02, -.52, .030), (.10, -.55, .018), (.34, -.42, .034), (.43, -.38, .020), (.55, -.24, .026), (-.62, .14, .022), (-.30, .42, .030), (-.18, -.47, .018), (.62, .12, .024), (-.65, -.20, .016)): boulder(m, r, x, y, s)
def boulder(m, r, x, y, s, k='rock2', z=0.):
    n = 7; R = [[(x + s * q * r.uniform(.8, 1.2) * math.cos(t * 6.2832 / n + .3), y + s * q * r.uniform(.8, 1.2) * math.sin(t * 6.2832 / n + .3), z + s * h * r.uniform(.8, 1.2)) for t in range(n)] for h, q in ((-4, 1.3), (.1, 1.12), (.75, .72))]; R[0] = [(a, b, -.3) for a, b, _ in R[0]]
    for a, b in zip(R, R[1:]): m.add(k, a + b, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    m.add('rock2' if r.random() < .5 else k, R[2] + [(x, y, z + s * 1.0)], [(i, (i + 1) % n, n) for i in range(n)])
    if z == 0.: q = R[1]; w = lambda i, k: (x + (q[i % n][0] - x) * k, y + (q[i % n][1] - y) * k, .005); m.add('salt', [w(4, .9), w(4, 1.45), w(5, 1.35), w(6, 1.2), w(6, .9)], [(0, 1, 2, 3, 4)])

# ---------- 塔脚 ----------
def foot(m):
    m.prism('groove', poly(28, .172), -.1, .60); m.prism('top', poly(28, .172), .60, .606); m.prism('pil', poly(28, .150), .60, .622)
    r = random.Random(21)                                               # 三圈柱子，越靠里越高；正门两边留空
    for R, n, off, zs, w in ((.128, 10, .31, (.57, .64, .60), .070), (.180, 12, .26, (.42, .55, .47, .52), .078), (.226, 13, .24, (.27, .40, .31, .36, .24), .072)):
        for i in range(n):
            a = FRONT + off + i * 2 * math.pi / n; q = abs((a - FRONT + math.pi) % (2 * math.pi) - math.pi)
            if q < (.36 if R > .15 else .30): continue
            h = zs[i % len(zs)] + r.uniform(-.015, .015); x, y = P(a, R * r.uniform(.97, 1.04)); column(m, x, y, -.05, h, w * r.uniform(.88, 1.14), w * r.uniform(.9, 1.15), a + math.pi / 2, 'pil' if (i + n) % 2 else 'pild', led='top' if i % 3 == 0 else 'rib', knock=r.choice((0, 0, .03, .045)), step=r.uniform(.42, .7))
    for s, h, w in ((-.66, .69, .080), (.64, .70, .084), (-1.15, .645, .07), (1.18, .655, .07)): a = FRONT + s; x, y = P(a, .165); column(m, x, y, -.05, h, w, w, a + math.pi / 2, 'pil', knock=.035, step=.62)          # 正面左右两束最高的，盖过接缝
    a = FRONT; nx, ny = P(a, 1); tx, ty = -ny, nx                       # 正门：一块宽面板、一道细长拱门、上面一个十字线脚
    on = lambda t, d: (nx * d + tx * t, ny * d + ty * t)
    m.box('pil', *on(0, .150), 0, .135, .06, .585, a + math.pi / 2); m.box('top', *on(0, .150), .585, .139, .064, .006, a + math.pi / 2)
    for t in (-.060, -.040, .040, .060): m.box('rib', *on(t, .182), .05, .009, .006, .52, a + math.pi / 2)
    m.box('rib', *on(0, .182), .455, .118, .006, .010, a + math.pi / 2); m.box('rib', *on(0, .182), .36, .060, .005, .009, a + math.pi / 2); m.box('rib', *on(0, .182), .36, .009, .005, .2, a + math.pi / 2)
    D = .184; w = .017; A = [on(t, D) for t in (-w, w)]; top = [(*on(w * math.cos(k * math.pi / 6), D), .295 + w * 1.3 * math.sin(k * math.pi / 6)) for k in range(7)]; m.add('door', [(*A[0], .10), (*A[1], .10)] + top, [tuple(range(9))])
    for t in (-w - .006, w + .006): m.box('ribe', *on(t, D), .10, .007, .008, .20, a + math.pi / 2)
    for t, d, w_, h in ((-.075, .225, .07, .15), (.005, .235, .10, .10), (.080, .228, .066, .165), (.03, .262, .08, .06), (-.05, .262, .06, .075)): m.box('pild', *on(t, d), -.05, w_, .05, h + .05, a + math.pi / 2 + t); m.box('top', *on(t, d), h, w_ * .96, .047, .004, a + math.pi / 2 + t)          # 门前的残台
    for i in range(30): a = i * 2 * math.pi / 30; m.box('seam', *P(a, .134), .622, .012, .010, .046, a)                                                       # 接缝：一圈浅灰短柱
    m.prism('groove', poly(24, .122), .60, .69)

# ---------- 塔身 ----------
def shaft(m):
    Z0, Z1 = .668, 1.48; R = lambda z: .140 - (z - Z0) / (Z1 - Z0) * .0225; m.prism('hull', poly(40, .152), Z0, Z0 + .022); m.prism('top', poly(40, .152), Z0 + .022, Z0 + .026)
    r = random.Random(5); cuts = (Z0 + .026, .985, 1.27, Z1)
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])): m.prism('skin2', poly(40, R(a) - .006), a, b, (R(b) - .006) / (R(a) - .006)); (i and (m.prism('skin', poly(40, R(a) + .0115), a - .012, a), m.prism('skin', poly(40, R(a) + .0115), a, a + .003)))
    n = 48
    for i in range(n):
        t = i * 2 * math.pi / n; wide = i % 8 == 0; lit = math.cos(t - math.radians(-28)) > .80
        for a, b in zip(cuts, cuts[1:]):
            c = b - .014 - (0 if wide else r.choice((0, 0, 0, .02, .05))); k = 'ribe' if lit else 'rib' if wide or r.random() < .22 else 'hull'; k = 'skin'; w = .019 if wide else .0105; dp = .012 if wide else .008
            p, q = (*P(t, R(a) - .003), a), (*P(t, R(c) - .003), c); ux, uy = P(t, 1); vx, vy = -uy * w / 2, ux * w / 2; o = lambda s, e, S: (s[0] + ux * e + vx * S, s[1] + uy * e + vy * S, s[2])
            m.add(k, [o(p, dp, -1), o(p, dp, 1), o(q, dp, 1), o(q, dp, -1), o(p, -.004, -1), o(p, -.004, 1), (*o(q, -.004, 1)[:2], c + .008), (*o(q, -.004, -1)[:2], c + .008)], [(0, 1, 2, 3), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7)])

# ---------- 塔顶（官方没画，做简单） ----------
def head(m):
    m.prism('hull', poly(24, .116), 1.455, 1.495, 1.18); m.prism('hull', poly(24, .140), 1.492, 1.510); m.prism('pild', poly(24, .140), 1.510, 1.513); m.wall('rib', poly(24, .140), 1.511, .004, .10)
    m.prism('frame', poly(12, .070), 1.51, 1.532); m.prism('lamp', poly(12, .057), 1.530, 1.612)
    for i in range(6): a = FRONT + math.pi / 6 + i * math.pi / 3; m.box('frame', *P(a, .058), 1.530, .009, .009, .082, a)
    m.prism('hull', poly(12, .070), 1.610, 1.618); m.prism('rib', poly(12, .068), 1.618, 1.672, .10); m.prism('frame', poly(6, .007), 1.665, 1.70, .5)

# ---------- 旁边的小塔 ----------
def antenna(m, x, y, z, hs):
    for i, (dx, dy, h) in enumerate(hs): m.box('frame', x + dx, y + dy, z, .012, .012, h)
def around(m):
    r = random.Random(3)
    column(m, -.455, .02, -.05, .39, .078, .078, .06, 'pil', step=.45); column(m, -.378, .050, -.05, .335, .066, .070, .06, 'pild', step=.5)                     # 西边一对
    antenna(m, -.455, .02, .39, ((-.02, .015, .06), (.012, -.01, .045), (.022, .02, .07))); antenna(m, -.378, .050, .335, ((.01, .01, .05), (-.015, -.01, .035)))
    x, y, a = .275, -.215, -.08; column(m, x, y, -.05, .30, .115, .105, a, 'pil', step=.36, n=3); m.prism('pild', poly(12, .040, 0, x, y), .30, .345); m.prism('top', poly(12, .041, 0, x, y), .345, .350); antenna(m, x, y, .345, ((-.018, .01, .06), (.012, .0, .04)))
    ca, sa = math.cos(a), math.sin(a)
    for i in range(5): t = (i - 2) * .0205; m.box('cell', x + ca * t + sa * .0565, y + sa * t - ca * .0565, .205, .0135, .010, .040, a)              # 五个亮格
    s = M(); column(s, 0, 0, -.12, .36, .078, .072, .2, 'pil', step=.4); antenna(s, 0, 0, .36, ((-.018, .012, .05), (.016, -.01, .07), (.008, .018, .035))); s.box('pild', .004, .03, .20, .062, .05, .135, .2); tilt(m, s, .632, -.125, 0, .43, math.radians(178))                      # 最东一座歪着
    p, q = (.325, -.205), (.505, -.140); L = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; z = .262; n = 5; m.beam('pil', (*p, z), (*q, z), .030, .010); m.beam('rib', (*p, z + .010), (*q, z + .010), .024, .003)            # 细拱桥：桥面，南边一溜拱
    for i in range(n + 1): t = L * i / n; m.beam('ribe', (p[0] + ux * (t - .005) + uy * .016, p[1] + uy * (t - .005) - ux * .016, z - .040), (p[0] + ux * (t + .005) + uy * .016, p[1] + uy * (t + .005) - ux * .016, z - .040), .010, .042)
    for i in range(n):                                                  # 拱肩
        for e, f in ((0, .26), (.74, 1)): t0, t1 = L * (i + e) / n, L * (i + f) / n; m.beam('rib', (p[0] + ux * t0 + uy * .015, p[1] + uy * t0 - ux * .015, z - .016), (p[0] + ux * t1 + uy * .015, p[1] + uy * t1 - ux * .015, z - .016), .008, .017)
    s = M(); column(s, 0, 0, -.12, .19, .088, .080, .1, 'pild', step=.5); antenna(s, 0, 0, .19, ((-.022, .01, .035), (.0, .018, .045), (.024, -.008, .03))); tilt(m, s, -.405, -.235, .02, .42, math.radians(8))                 # 西南水边倒了一半的断柱
    s = M(); s.box('slab', 0, 0, -.1, .034, .018, .30, .1); tilt(m, s, -.115, -.305, .03, .36, math.radians(25))                                         # 门前斜插的一块浅色长板
    m.prism('pild', poly(12, .052, 0, -.262, -.055), -.05, .155); m.prism('top', poly(12, .053, 0, -.262, -.055), .155, .161); m.prism('pild', poly(12, .030, 0, -.262, -.055), .161, .19)            # 西脚的矮圆仓
    for _ in range(26): a = r.uniform(0, 6.28); q = r.uniform(.27, .46); s_ = r.uniform(.012, .026); x, y = q * math.cos(a), q * .85 * math.sin(a); z = reef(x, y); z > .03 and boulder(m, r, x, y, s_, r.choice(('rock', 'rock2', 'pild')), z)

def build(m): rocks(m); foot(m); shaft(m); head(m); around(m)

"""纳斯尔纱（塔拉首府）：照官方图 Avg_bg_59_g3_dragonsquare_d（红龙广场）和 Avg_bg_59_g1_citystreets_d（街）搭。
一片高低起伏的石头城，一级级台地往中间偏北抬上去：最高处是素墙的堡垒，南门口长廊、大台阶，台阶下是红褐灰三色方砖的红龙广场，正中一座铁龙骨架。
房子是塔楼一样的方墩子：上半截挑出来、底下一排牛腿，陡屋顶带老虎窗，角上挂小尖塔。外圈老石墙，墙外是移动城市的平台边；西边挂一块农田，东南挂一块缺了角没人修的旧地块。"""
from citykit import *
MAT = {
    'lite': ('#cba386', .85, 0), 'wall': ('#a7866e', .85, 0), 'mid': ('#8a6b58', .85, 0), 'dark': ('#5b4a40', .88, 0), 'pink': ('#bf9482', .85, 0), 'rose': ('#8d5f50', .85, 0),
    'red': ('#7c3427', .82, 0), 'red2': ('#94442f', .82, 0), 'slate': ('#3e3d40', .85, 0), 'slate2': ('#4d4a4c', .85, 0), 'ridge': ('#7b716b', .8, 0), 'rridge': ('#a55a43', .8, 0), 'lead': ('#6d6158', .85, 0),
    'brick': ('#a85a36', .85, 0), 'hole': ('#26201d', .9, 0), 'ground': ('#77675a', .92, 0), 'street': ('#8d857e', .8, 0), 'kerb': ('#ab9886', .85, 0),
    'tileA': ('#80543f', .75, 0), 'tileB': ('#743a28', .75, 0), 'tileC': ('#8b7c73', .75, 0), 'joint': ('#3a2c26', .9, 0), 'iron': ('#642e25', .5, 0), 'iron2': ('#823c2d', .5, 0),
    'body': ('#7f7369', .8, 0), 'rib': ('#665c54', .8, 0), 'deep': ('#242324', .8, 0), 'track': ('#45413f', .6, 0), 'wheel': ('#6e6660', .55, 0), 'steel': ('#4a4644', .6, 0),
    'blue': ('#2a4590', .6, 0), 'awn': ('#8d979c', .7, 0), 'f1': ('#494e31', .95, 0), 'f2': ('#6b7038', .95, 0), 'f3': ('#a08c50', .95, 0), 'soil': ('#4b3d30', .95, 0), 'leaf': ('#8a6a30', .95, 0), 'twig': ('#57432f', .95, 0),
    'glow': ('#ffc070', .7, 2.2)}
DECK = .12; LIFT = .02
OUT = [(-.68, -.36), (-.48, -.70), (.04, -.84), (.58, -.71), (.87, -.22), (.80, .42), (.36, .79), (-.32, .80), (-.68, .46), (-.75, .04)]
CEN = (sum(p[0] for p in OUT) / len(OUT), sum(p[1] for p in OUT) / len(OUT))
shr = lambda P, k, c=CEN: [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in P]
WALL = shr(OUT, .935)
L1 = [(-.50, -.24), (-.24, -.49), (.18, -.53), (.52, -.38), (.68, -.02), (.62, .38), (.32, .66), (-.30, .68), (-.55, .40), (-.61, .04)]
L2 = [(-.40, -.02), (-.27, -.20), (.02, -.245), (.30, -.20), (.47, .02), (.47, .40), (.26, .67), (-.30, .69), (-.47, .36)]
LW = [(-.52, .16), (-.42, .11), (-.30, .17), (-.31, .38), (-.40, .42), (-.52, .32)]
LE = [(.27, .20), (.37, .10), (.52, .14), (.55, .30), (.44, .40), (.29, .38)]
LC = [(-.335, .335), (.235, .335), (.285, .50), (.20, .705), (-.28, .71), (-.365, .52)]
LEV = [(L1, .165), (L2, .21), (LW, .285), (LE, .280), (LC, .33)]
def tz(x, y): return max([DECK] + [z for P, z in LEV if inside((x, y), P)])

# ---- 小坐标架：在一座楼自己的 (u,v) 里堆 ----
class F:
    def __init__(s, m, x, y, z, a=0): s.m, s.x, s.y, s.z, s.a, s.c, s.s = m, x, y, z, a, math.cos(a), math.sin(a)
    def p(s, u, v, z): return (s.x + s.c * u - s.s * v, s.y + s.s * u + s.c * v, s.z + z)
    def box(s, k, u, v, z, w, d, h, t=1.0): x, y, _ = s.p(u, v, 0); s.m.box(k, x, y, s.z + z, w, d, h, s.a, t)
    def pr(s, k, pts, z0, z1, t=1.0): s.m.prism(k, [s.p(u, v, 0)[:2] for u, v in pts], s.z + z0, s.z + z1, t)
    def f(s, k, *q): s.m.add(k, [s.p(*i) for i in q], [tuple(range(len(q)))])
    def side(s, i, w, d):
        """第 i 面墙（0 南 1 东 2 北 3 西）：返回 (t,z,凸出)->点，t 从墙中间量"""
        if i == 0: return lambda t, z, o=0: (t, -d / 2 - o, z)
        if i == 1: return lambda t, z, o=0: (w / 2 + o, t, z)
        if i == 2: return lambda t, z, o=0: (-t, d / 2 + o, z)
        return lambda t, z, o=0: (-w / 2 - o, -t, z)
    def quad(s, k, S, t, z, w, h, o=.0014): s.f(k, S(t - w / 2, z, o), S(t + w / 2, z, o), S(t + w / 2, z + h, o), S(t - w / 2, z + h, o))
    def gable(s, k, kw, u, v, z, w, d, h, along='u', eave=.007, rk='ridge'):
        """双坡顶：山墙是墙的颜色，屋面有厚度，脊上一条平的窄边接光"""
        W, D = (w, d) if along == 'u' else (d, w); G = (lambda a, b, c: (u + a, v + b, c)) if along == 'u' else (lambda a, b, c: (u - b, v + a, c)); L = W / 2; H = D / 2
        for q in (-1, 1): e = [G(q * L, -H, z), G(q * L, H, z), G(q * L, 0, z + h)]; s.f(kw, *(e if q > 0 else e[::-1]))
        e = eave; dz = h * e / H; t = .007; L += e * .7; r = .0045
        for q in (-1, 1): A = [G(-L, q * (H + e), z - dz), G(L, q * (H + e), z - dz), G(L, q * r, z + h + t), G(-L, q * r, z + h + t)]; Bb = [(x, y, c - t * 1.3) for x, y, c in A]; A, Bb = (A, Bb) if q < 0 else (A[::-1], Bb[::-1]); V = [s.p(*i) for i in A + Bb]; s.m.add(k, V, [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)])
        s.box(rk, *((u, v) if along == 'u' else (u, v)), z + h + t - .003, *((2 * L, .011) if along == 'u' else (.011, 2 * L)), .006)
    def hip(s, k, u, v, z, w, d, h, rl=.3, rw=.012, eave=.009, rk='ridge', flare=.30):
        """陡的四坡顶：檐口往外撇一点，顶上一条平脊"""
        W, D = w / 2 + eave, d / 2 + eave; L = max(w * rl / 2, rw / 2); R = [(W, D, z - .004), (W * (1 - flare) + L * flare * .4, D * (1 - flare), z + h * .30), (L, rw / 2, z + h)]
        if d > w: R[1] = (W * (1 - flare), D * (1 - flare) + d * rl / 2 * flare * .4, z + h * .30); R[2] = (rw / 2, max(d * rl / 2, rw / 2), z + h)
        for (a, b, c), (e, f, g) in zip(R, R[1:]):
            P = [(u - a, v - b, c), (u + a, v - b, c), (u + a, v + b, c), (u - a, v + b, c)]; Q = [(u - e, v - f, g), (u + e, v - f, g), (u + e, v + f, g), (u - e, v + f, g)]
            for i in range(4): j = (i + 1) % 4; s.f(k, P[i], P[j], Q[j], Q[i])
        s.box(rk, u, v, z + h - .002, 2 * R[2][0] + .002, 2 * R[2][1] + .002, .006)
    def crown(s, k, u, v, z, w, d, over=.006, ph=.011, mh=.011, pitch=.022, top='lead', corb=True, teeth=True):
        """挑出来的墙头：一排牛腿、一圈矮墙、垛口，里面是屋顶平台"""
        W, D = w + 2 * over, d + 2 * over; t = .011; corb and s.box('dark', u, v, z - .012, w + over, d + over, .012); s.box(k, u, v, z, W, D, .004); s.box(top, u, v, z + .004, W - 2 * t, D - 2 * t, .002)
        for a, b, c, e in ((0, -D / 2 + t / 2, W, t), (0, D / 2 - t / 2, W, t), (-W / 2 + t / 2, 0, t, D), (W / 2 - t / 2, 0, t, D)):
            s.box(k, u + a, v + b, z, c, e, ph); L = max(c, e); n = max(2, round(L / pitch))
            for i in range(n + 1 if teeth else 0): q = -L / 2 + .0065 + i * (L - .013) / n; s.box(k, u + a + (q if c > e else 0), v + b + (0 if c > e else q), z + ph, *((.012, t) if c > e else (t, .012)), mh)
    def corbels(s, u, v, z, w, d, over, S=(0, 1, 3), pitch=.018):
        for i in S:
            L = w if i in (0, 2) else d; n = max(2, round(L / pitch)); g = s.side(i, w, d)
            for j in range(n): t = -L / 2 + (j + .5) * L / n; a, b, _ = g(t, 0, over / 2); s.box('dark', u + a, v + b, z - .016, *((.007, over) if i in (0, 2) else (over, .007)), .016)

def drum(m, k, x, y, z0, z1, r, n=12, head=True, roof=None, rh=.1, over=.010, a=.13, slit=None, cap=None):
    """圆塔：塔身往上略收，顶上挑出一圈，垛口或尖顶"""
    m.prism(k, poly(n, r * 1.04, a, x, y), z0, z1 - .03, .96); R = r + over
    m.prism('dark', poly(n, r * 1.0, a, x, y), z1 - .03, z1 - .016, R / r * .97); m.prism(k, poly(n, R, a, x, y), z1 - .016, z1 + .012)
    if roof:
        q = R + .009; rk = 'rridge' if roof[0] == 'r' else 'ridge'; m.prism(roof, poly(n, q, a, x, y), z1 + .010, z1 + .012 + rh * .22, .74); m.prism(roof, poly(n, q * .74, a, x, y), z1 + .012 + rh * .22, z1 + .012 + rh, .10); m.box(rk, x, y, z1 + rh, .009, .009, .028, 0, .5)
    else:
        m.prism('lead', poly(n, R - .011, a, x, y), z1 + .012, z1 + .014); cap and (m.prism(cap, poly(n, R - .013, a, x, y), z1 + .012, z1 + .012 + R * 1.25, .08), m.box('ridge', x, y, z1 + .010 + R * 1.25, .009, .009, .014)); c = max(5, round(2 * math.pi * R / .025))
        for i in range(c): t = a + i * 2 * math.pi / c; m.box(k, x + (R - .0055) * math.cos(t), y + (R - .0055) * math.sin(t), z1 + .010, .011, .012, .012, t)
    if r > .035:
        m.prism('dark', poly(n, r * 1.03, a, x, y), z0 + (z1 - z0) * .56, z0 + (z1 - z0) * .56 + .008); q = random.Random(int(x * 1000) * 31 + int(y * 1000))
        for _ in range(16): i = q.randrange(n); t0, t1 = a + i * 2 * math.pi / n, a + (i + 1) * 2 * math.pi / n; e = q.uniform(.0, .5); g = e + q.uniform(.3, .5); A = [(x + r * 1.036 * math.cos(t), y + r * 1.036 * math.sin(t)) for t in (t0, t1)]; P = [(A[0][0] + (A[1][0] - A[0][0]) * u, A[0][1] + (A[1][1] - A[0][1]) * u) for u in (e, g)]; z = q.uniform(z0 + .02, z1 - .05); m.add(q.choice(('lite', 'mid', 'rose', 'mid')), [(*P[0], z), (*P[1], z), (*P[1], z + .012), (*P[0], z + .012)], [(0, 1, 2, 3)])
    if slit:
        for z in slit: m.box('hole', x, y - r * .985, z, .010, .008, .020)

def windows(f, r, w, d, z0, z1, S=(0,), lit=.16, step=.026, fh=.046, big=False):
    """一层层的竖窗；亮的少"""
    for i in S:
        L = w if i in (0, 2) else d; g = f.side(i, w, d); n = max(1, int((L - .012) / step)); nf = max(1, int((z1 - z0) / fh))
        for j in range(nf):
            for q in range(n):
                if r.random() < .22: continue
                t = (q + .5 - n / 2) * L * .86 / n; on = r.random() < lit; f.quad('glow' if on else 'hole', g, t, z0 + (j + .30) * (z1 - z0) / nf, .0115 if on or big else .0095, .018)
def stones(f, r, S, L, z0, z1, n, ks=('lite', 'mid', 'wall')):
    """墙面上深深浅浅的大石块，破掉一整块平板"""
    for _ in range(n): w, h = r.uniform(.014, .030), r.choice((.011, .011, .016)); t = r.uniform(-1, 1) * max(0, L / 2 - w / 2 - .002); f.quad(r.choice(ks), S, t, r.uniform(z0, max(z0, z1 - h)), w, h, .0008)
def patch(f, r, S, t, z, w, h):
    """墙上补的橙红砖：错着缝的几块"""
    n = max(2, round(h / .011))
    for j in range(n):
        x0, x1 = -w / 2 + r.uniform(0, w * .35), w / 2 - r.uniform(0, w * .4); f.quad('brick', S, t + (x0 + x1) / 2, z + j * .0118, x1 - x0, .0105, .0010)
def dormer(f, r, u, v, z, kw, k, lit, w=.020, h=.024, dep=.034):
    """朝南的老虎窗：小山墙、小屋顶"""
    f.box(kw, u, v + dep / 2, z, w, dep, h); f.gable(k, kw, u, v + dep / 2, z + h, w, dep, w * .62, 'v', .004, 'rridge' if k[0] == 'r' else 'ridge'); f.f('glow' if lit else 'hole', (u - .005, v - .0012, z + .004), (u + .005, v - .0012, z + .004), (u + .005, v - .0012, z + h - .002), (u - .005, v - .0012, z + h - .002))
def stack(f, u, v, z, h, k='wall'): f.box(k, u, v, z, .017, .013, h); f.box('dark', u, v, z + h, .021, .017, .005); f.box('red2', u, v, z + h + .005, .010, .007, .008)

def house(m, r, x, y, z, a, w, d, h, near):
    """一户：方墩子，墙有竖条，一半人家上半截挑出来；屋顶陡，板岩或红瓦，少数平顶带垛口"""
    f = F(m, x, y, z, a); k = r.choice(('wall', 'wall', 'wall', 'mid', 'mid', 'lite', 'lite', 'pink', 'rose')); q = r.random(); roof = 'slate' if q < .30 else 'slate2' if q < .47 else 'red' if q < .72 else 'red2' if q < .84 else None
    S = [i for i in range(4) if math.cos(a + (-math.pi / 2, 0, math.pi / 2, math.pi)[i] + math.pi / 2) > .6]; f.box(k, 0, 0, -.10, w, d, h + .10); jet = h > .10 and r.random() < .5; W, D = w, d
    if jet:
        o = .006; zj = h * r.uniform(.52, .68); f.corbels(0, 0, zj, w, d, o, S); W, D = w + 2 * o, d + 2 * o; f.box(r.choice((k, k, 'lite', 'pink')), 0, 0, zj, W, D, h - zj)
    else:
        for i in S:
            L = w if i in (0, 2) else d; g = f.side(i, w, d)
            for t in (-L / 2 + .005, L / 2 - .005): u, v, _ = g(t, 0, .002); f.box('dark' if k != 'dark' else 'mid', u, v, -.08, .009, .009, h + .075)
    [stones(f, r, f.side(i, W, D), W if i in (0, 2) else D, (zj if jet else 0) + .004, h - .006, 3, ('lite', 'wall', 'mid', 'rose')) for i in S]
    windows(f, r, W, D, max(.02, h - .10), h - .004, S, .13); r.random() < .14 and [patch(f, r, f.side(i, W, D), r.uniform(-.2, .2) * w, h * r.uniform(.3, .6), w * .6, min(.05, h * .4)) for i in S]
    if roof is None: te = min(w, d) > .043 and r.random() < .55; f.crown(k, 0, 0, h, W, D, ph=.011 if te else .007, top='lead' if te else r.choice(('slate2', 'lead', 'mid')), teeth=te); (not te or r.random() < .4) and (f.box('mid', w * .10, d * .12, h, w * .46, d * .42, .022), f.box(r.choice(('red', 'slate')), w * .10, d * .12, h + .022, w * .54, d * .5, .012, .45)); return
    rk = 'rridge' if roof[0] == 'r' else 'ridge'; ns = abs(math.sin(a)) > .7; f.box('dark', 0, 0, h - .006, W + .006, D + .006, .008)
    if q * 100 % 1 < .34: H = min(W, D) * r.uniform(.95, 1.3); f.hip(roof, 0, 0, h, W, D, H, r.uniform(.1, .4), rk=rk); s_ = 0
    else: al = 'v' if (r.random() < .62) != ns else 'u'; H = (W if al == 'v' else D) * r.uniform(.70, .95); f.gable(roof, k, 0, 0, h, W, D, H, al, rk=rk); s_ = al
    if r.random() < .5: stack(f, r.choice((-1, 1)) * W * .30, D * .22, h + H * .25, H * .75 + .012, 'mid')

# ---- 平台 ----
def norm(p, q): L = math.hypot(q[0] - p[0], q[1] - p[1]); return (q[0] - p[0]) / L, (q[1] - p[1]) / L, L
def plat(m, P, top, sc=.955, tracks=True, body='body', lift=()):
    """移动城市的平台：上面一条浅的城体侧壁带加强肋，下面缩进去的黑铁动力层，露出一排宽履带"""
    c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); m.prism('deep', shr(P, sc - .03, c), -.3, top - .05); m.prism(body, P, top - .054, top - .010); m.prism('kerb' if body == 'body' else 'rib', shr(P, 1.006, c), top - .012, top)
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]; ux, uy, L = norm(p, q); nx, ny = uy, -ux
        if ny > .55: continue
        a = math.atan2(uy, ux); n = max(1, round(L / .062))
        for j in range(n): t = (j + .5) * L / n; m.box('rib', p[0] + ux * t + nx * .005, p[1] + uy * t + ny * .005, top - .066, .013, .013, .056, a)
        if tracks:
            n = max(1, round(L / .165)); b = .150
            for j in range(n):
                t = (j + .5) * L / n; o = -.008; sec = [(-b / 2 + .02, -.036), (b / 2 - .02, -.036), (b / 2, -.012), (b / 2, .016), (b / 2 - .02, .038), (-b / 2 + .02, .038), (-b / 2, .016), (-b / 2, -.012)]; Q = lambda s_, z, e: (p[0] + ux * (t + s_) + nx * (o + e), p[1] + uy * (t + s_) + ny * (o + e), z + top - .100); V = [Q(s_, z, 0) for s_, z in sec] + [Q(s_, z, -.05) for s_, z in sec]; m.add('track', V, [tuple(range(8))] + [(i_, 8 + i_, 8 + (i_ + 1) % 8, (i_ + 1) % 8) for i_ in range(8)])
                for s_ in (-.046, 0, .046): W_ = [Q(s_ + .015 * math.cos(g * math.pi / 4 + .39), .001 + .015 * math.sin(g * math.pi / 4 + .39), .003) for g in range(8)]; m.add('wheel', W_, [tuple(range(8))])
def lift(m, x, y, a, top):
    """升降梯：侧壁上一条竖框，一只轿厢停在半路"""
    f = F(m, x, y, 0, a); f.box('hole', 0, .0, -.06, .06, .016, top + .05); f.box('steel', -.033, -.012, -.08, .011, .016, top + .125); f.box('steel', .033, -.012, -.08, .011, .016, top + .125); f.box('steel', 0, -.012, top + .036, .077, .016, .011); f.box('lite', 0, -.014, .012, .046, .014, .032); f.f('glow', (-.013, -.0225, .020), (.013, -.0225, .020), (.013, -.0225, .034), (-.013, -.0225, .034))

# ---- 街 ----
def spline(P, n=6):
    o = []; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o + [P[-1]]
def ring(k, wob, seed, a0, a1, n=40):
    """沿城墙往里缩的弯街，从方位 a0 到 a1（度）"""
    o = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n); dx, dy = math.cos(t), math.sin(t); R = 9
        for j in range(len(WALL)):
            (x1, y1), (x2, y2) = WALL[j], WALL[(j + 1) % len(WALL)]; ex, ey = x2 - x1, y2 - y1; D = dx * ey - dy * ex
            if abs(D) < 1e-9: continue
            u = ((x1 - CEN[0]) * ey - (y1 - CEN[1]) * ex) / D; v = ((x1 - CEN[0]) * dy - (y1 - CEN[1]) * dx) / D
            if u > 0 and -1e-6 <= v <= 1 + 1e-6: R = min(R, u)
        R = R * .8 + .2 * .78; R *= k * (1 + wob * math.sin(3 * t + seed) + wob * .6 * math.sin(7 * t + seed * 2.3)); o.append((CEN[0] + R * dx, CEN[1] + R * dy))
    return o
MAIN = spline([(.225, -.735), (.225, -.63), (.165, -.54), (.075, -.465), (.005, -.385), (-.03, -.29), (-.03, -.17)])
STR = [(MAIN, .032), (ring(.838, .008, 1.0, -222, 42), .013), (ring(.700, .016, 2.2, -226, 46), .014), (ring(.565, .02, .6, -215, 35), .014), (ring(.415, .02, 1.6, -205, 25), .014),
       (spline([(-.21, -.045), (-.36, -.055), (-.50, -.095), (-.66, -.06)]), .016), (spline([(.15, .0), (.32, -.03), (.50, .05), (.66, .02), (.80, .06)]), .016), (spline([(.13, -.15), (.26, -.30), (.42, -.40), (.52, -.60)]), .014), (spline([(-.22, -.14), (-.30, -.30), (-.42, -.42), (-.46, -.60)]), .014),
       (spline([(.27, .36), (.42, .46), (.52, .60)]), .014), (spline([(-.36, .40), (-.48, .50), (-.50, .62)]), .014)]
def pdist(x, y, P):
    b = 9
    for (x1, y1), (x2, y2) in zip(P, P[1:]): dx, dy = x2 - x1, y2 - y1; t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy + 1e-12))); b = min(b, (x - x1 - dx * t) ** 2 + (y - y1 - dy * t) ** 2)
    return math.sqrt(b)
def corners(R):
    x, y, w, d, a = R; c, s = math.cos(a), math.sin(a); return [(x + c * i * w / 2 - s * j * d / 2, y + s * i * w / 2 + c * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def hit(A, B, g=.004):
    """两块转过的矩形叠没叠上"""
    if math.hypot(A[0] - B[0], A[1] - B[1]) > (math.hypot(A[2], A[3]) + math.hypot(B[2], B[3])) / 2: return False
    P, Q = corners(A), corners(B)
    for a in (A[4], A[4] + math.pi / 2, B[4], B[4] + math.pi / 2):
        c, s = math.cos(a), math.sin(a); p = [x * c + y * s for x, y in P]; q = [x * c + y * s for x, y in Q]
        if max(p) - g <= min(q) or max(q) - g <= min(p): return False
    return True

# ---- 标志物 ----
def arcade(f, u0, u1, z, h, n, ow, oh, lit, dep=.020, k='wall', portal=None):
    """一排拱：拱洞是空的，里面暗，亮几盏"""
    f.f('hole', (u0, dep + .02, z), (u1, dep + .02, z), (u1, dep + .02, z + h), (u0, dep + .02, z + h)); p = (u1 - u0) / n
    for i in range(n):
        c = u0 + (i + .5) * p; w, H = (ow * 1.45, oh * 1.32) if i == portal else (ow, oh); sp = H - w / 2; A = [(c - w / 2, z), (c - w / 2, z + sp)] + [(c - w / 2 * math.cos(t * math.pi / 8), z + sp + w / 2 * math.sin(t * math.pi / 8)) for t in range(1, 8)] + [(c + w / 2, z + sp), (c + w / 2, z)]; T = [(c - p / 2, z), (c - p / 2, z + h)] + [(c - p / 2 + p * t / 8, z + h) for t in range(1, 8)] + [(c + p / 2, z + h), (c + p / 2, z)]
        for (a, b), (e, g), (a2, b2), (e2, g2) in zip(A, T, A[1:], T[1:]): f.f(k, (e, 0, g), (a, 0, b), (a2, 0, b2), (e2, 0, g2)); f.f('dark', (a, 0, b), (a, dep, b), (a2, dep, b2), (a2, 0, b2))
        if i in lit: f.f('glow', (c - w * .30, dep + .018, z + .008), (c + w * .30, dep + .018, z + .008), (c + w * .30, dep + .018, z + sp), (c - w * .30, dep + .018, z + sp))
def castle(m, r):
    """堡垒：几座素墙方墩楼挤在一起，南面长廊，大台阶下到广场"""
    z = .33
    def pile(x, y, w, d, top, k, kind, rh=.1, roof='slate', lit=.08):
        f = F(m, x, y, z, 0); h = top - z; f.box(k, 0, 0, -.12, w, d, h + .12); f.box('dark', 0, 0, -.12, w + .012, d + .012, .15); n = max(2, round(w / .05))
        for i in range(n + 1): u = -w / 2 + .006 + i * (w - .012) / n; f.box('mid' if k != 'mid' else 'dark', u, -d / 2 - .003, 0, .012, .012, h - .02)
        stones(f, r, f.side(0, w, d), w, .01, h - .02, 14); f.box('dark', 0, 0, h * .55, w + .006, d + .006, .008); windows(f, r, w - .02, d, h * .60, h - .02, (0,), lit, .034, .06); windows(f, r, w - .02, d, h * .25, h * .5, (0,), lit, .04, .06)
        f.corbels(0, 0, h, w, d, .010, (0, 1, 3), .022); f.crown(k, 0, 0, h, w, d, .010, .014, .018, .032, corb=False)
        if kind == 'spire': f.box(k, 0, 0, h, w * .74, d * .74, .035); f.hip(roof, 0, 0, h + .035, w * .74, d * .74, rh, .06, .012); dormer(f, r, 0, -d * .34, h + .040, k, roof, True, .026, .030)
        elif kind == 'hip': f.box(k, 0, 0, h, w - .03, d - .03, .018); f.hip(roof, 0, 0, h + .018, w - .03, d - .03, rh, .4); [dormer(f, r, u, -d * .40, h + .022, k, roof, r.random() < .4) for u in ((-w * .2, w * .2) if w > .12 else (0,))]
        return f
    pile(-.205, .605, .12, .12, .60, 'mid', 'hip', .105); pile(.03, .62, .12, .11, .57, 'mid', 'crown'); pile(.185, .535, .115, .13, .475, 'wall', 'hip', .085); pile(-.255, .465, .125, .14, .555, 'wall', 'crown'); pile(.078, .465, .125, .125, .53, 'lite', 'crown'); pile(-.085, .49, .175, .165, .655, 'wall', 'spire', .19)
    drum(m, 'mid', -.318, .405, .2, .60, .026, 10, True, 'red', .105, .008); drum(m, 'lite', .010, .405, .3, .70, .027, 10, True, 'slate', .095, .008, slit=(.50, .60)); drum(m, 'wall', .245, .475, .2, .50, .028, 10, True, None, 0, .008); drum(m, 'mid', -.275, .69, .2, .55, .03, 10, True, None)
    f = F(m, -.03, .342, z, 0); arcade(f, -.29, .255, 0, .088, 11, .031, .062, (1, 2, 4, 5, 7, 9), portal=5); f.box('wall', -.0175, .034, .086, .551, .070, .010); V = [(-.297, -.010, .094), (.262, -.010, .094), (.262, .068, .128), (-.297, .068, .128)]; f.f('slate2', *V); f.f('dark', (-.297, -.010, .086), (.262, -.010, .086), (.262, -.010, .094), (-.297, -.010, .094)); f.box('ridge', -.0175, .066, .124, .559, .011, .008)
    for i in range(12): f.box('mid', -.29 + i * .545 / 11, -.004, -.04, .011, .011, .126)
    f.box('lite', .0, -.004, .06, .070, .030, .050); f.gable('slate', 'lite', 0, .010, .108, .070, .056, .040, 'v', .005); m.beam('kerb', (-.33, .336, .324), (.235, .336, .324), .012, .012)
    for i in range(6): m.box('kerb' if i % 2 else 'lite', -.03, .332 - i * .0205 - .20 * 0, .20, .25 + i * .012, .0215, .116 - i * .0195)          # 大台阶
    for s_ in (-1, 1):
        x = -.03 + s_ * .168; m.beam('wall', (x, .336, .31), (x, .205, .195), .022, .036); m.box('mid', x, .200, .19, .030, .030, .062); m.box('kerb', x, .200, .252, .036, .036, .008)
def bar(m, k, p, q, a, b=None):
    """骨头：一头粗一头细的方条"""
    b = b or a; d = [q[i] - p[i] for i in range(3)]; L = math.sqrt(sum(i * i for i in d)) or 1; d = [i / L for i in d]; u = (0, 0, 1) if abs(d[2]) < .85 else (0, 1, 0); e = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]; l = math.sqrt(sum(i * i for i in e)); e = [i / l for i in e]; g = [e[1] * d[2] - e[2] * d[1], e[2] * d[0] - e[0] * d[2], e[0] * d[1] - e[1] * d[0]]
    V = [tuple(P[i] + (e[i] * s_ + g[i] * t) * w / 2 for i in range(3)) for P, w in ((p, a), (q, b)) for s_, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add(k, V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])
def dragon(m, x, y, z):
    """红龙骨骸雕塑：铁铸，昂头，两片骨架一样的翼。没有官方画面，只有大形"""
    m.prism('mid', poly(8, .078, .39, x, y), z, z + .014); m.prism('kerb', poly(8, .068, .39, x, y), z + .014, z + .024, .98); m.prism('wall', poly(8, .044, .39, x, y), z + .024, z + .070, .86); m.prism('kerb', poly(8, .046, .39, x, y), z + .070, z + .078)
    for i in range(20): t = i * math.pi / 10; m.box('dark' if i % 2 else 'lite', x + .072 * math.cos(t), y + .072 * math.sin(t), z + .010, .012, .012, .012, t)
    B = lambda k, p, q, a, b=None: bar(m, k, (x + p[0], y + p[1], z + .075 + p[2]), (x + q[0], y + q[1], z + .075 + q[2]), a, b)
    chain = lambda k, P, W: [B(k, p, q, a, b) for p, q, a, b in zip(P, P[1:], W, W[1:])]
    chain('iron', [(.004, .012, .022), (-.006, .006, .060), (-.004, -.006, .098), (.012, -.014, .134), (.016, -.020, .166), (.006, -.024, .188)], [.034, .040, .040, .024, .018, .018]); chain('iron', [(.010, -.022, .190), (-.018, -.030, .190), (-.044, -.034, .180)], [.026, .024, .010]); B('iron', (-.010, -.028, .178), (-.036, -.032, .166), .010, .006); B('iron2', (.010, -.016, .196), (.036, -.006, .216), .010, .006); B('iron2', (.012, -.024, .194), (.038, -.026, .206), .010, .006)
    chain('iron', [(.006, .010, .024), (.036, .012, .010), (.056, -.006, .002), (.050, -.034, -.010), (.020, -.050, -.022)], [.028, .020, .016, .012, .007])
    for s_ in (-1, 1): chain('iron', [(s_ * .012, .004, .030), (s_ * .032, -.012, .020), (s_ * .026, -.018, .0)], [.022, .016, .014]); chain('iron', [(s_ * .012, -.010, .094), (s_ * .030, -.026, .070), (s_ * .028, -.040, .058)], [.014, .010, .008])
    for s_ in (-1, 1):
        w = (s_ * .094, .006, .184); chain('iron', [(s_ * .010, .004, .104), (s_ * .044, .010, .140), w], [.026, .020, .018]); B('iron2', w, (s_ * .105, .002, .210), .011, .006)
        for q in ((.212, .000, .158), (.190, -.004, .096), (.138, -.004, .058), (.082, .0, .040)): e = (s_ * q[0], q[1], q[2]); g = tuple(w[i] * .45 + e[i] * .55 + (0, 0, .012)[i] for i in range(3)); chain('iron2', [w, g, e], [.015, .013, .008])
def plaza(m, r):
    """红龙广场：红、褐、灰三色方砖"""
    X0, X1, Y0, Y1, z = -.205, .145, -.180, .205, .21; m.box('joint', (X0 + X1) / 2, (Y0 + Y1) / 2, z - .01, X1 - X0, Y1 - Y0, .012); n, k = 11, 12; w, d = (X1 - X0) / n, (Y1 - Y0) / k
    for i in range(n):
        for j in range(k): q = r.random() + .10 * math.sin(i * .9 + j * 1.7); m.box('tileB' if q < .40 else 'tileA' if q < .72 else 'tileC', X0 + (i + .5) * w, Y0 + (j + .5) * d, z, w - .003, d - .003, .004 + .001 * (q > .7))
    for a, b, c, e in ((-.03, Y0 - .006, .35, .012), (X0 - .006, .0125, .012, .39), (X1 + .006, .0125, .012, .39)): m.box('kerb', a, b, z - .02, c, e, .030)
    for i in range(9): x = X0 + .01 + i * .04; abs(x + .03) > .03 and m.box('dark', x, Y0 + .012, z, .012, .012, .026)
    dragon(m, -.03, .072, z + .004); shop(m, -.170, -.140, z + .004, 0, .044); shop(m, .112, -.150, z + .004, 0, .044)
def manor(m, r, x, y, a, w, d, h, roof, bays=(), k='wall', rh=.12, ori=None, z=None, dorm=2, lit=.2):
    """广场边的大塔楼房：照官方图左右两栋，方墩子、挑出的上半截、角上的圆角凸楼、陡屋顶、老虎窗、墙上挂一只木窗箱"""
    z = tz(x, y) if z is None else z; f = F(m, x, y, z, a); zj = h * .60; f.box('mid' if k != 'mid' else 'dark', 0, 0, -.08, w, d, zj + .08); f.box('dark', 0, 0, -.08, w + .014, d + .014, .105); f.corbels(0, 0, zj, w, d, .009, (0, 1, 3), .020); W, D = w + .018, d + .018; f.box(k, 0, 0, zj, W, D, h - zj); f.box('dark', 0, 0, h - .006, W + .010, D + .010, .009)
    stones(f, r, f.side(0, W, D), W, zj + .004, h - .012, 9, ('lite', 'mid', 'pink')); stones(f, r, f.side(0, w, d), w, .03, zj - .02, 8, ('wall', 'dark', 'rose')); windows(f, r, W, D, zj + .006, h - .008, (0, 3), lit, .028, .05, True); windows(f, r, w, d, .03, zj - .02, (0, 3), lit, .034, .05); f.hip(roof, 0, 0, h, W, D, rh, .42, rk='rridge' if roof[0] == 'r' else 'ridge')
    for i in range(dorm): dormer(f, r, (i - (dorm - 1) / 2) * W * .42, -D * .46, h + .010, 'lite', roof, r.random() < .5, .024, .028, .045)
    for u, v, kind in bays: X, Y, _ = f.p(u * w / 2, v * d / 2, 0); drum(m, k, X, Y, z + h * .30, z + h + .012, .024, 10, True, kind, .085, .006); m.prism('dark', poly(10, .010, .13, X, Y), z + h * .30 - .03, z + h * .30, 2.4)
    if ori is not None: f.box('pink', ori, -D / 2 - .012, zj - .012, .056, .030, .056); f.box('slate2', ori, -D / 2 - .016, zj + .044, .066, .040, .010); f.corbels(ori, -D / 2 + .002, zj - .012, .056, .030, .010, (0,), .014); [f.f('glow' if i != 1 else 'hole', (ori + i * .017 - .005, -D / 2 - .0285, zj + .010), (ori + i * .017 + .005, -D / 2 - .0285, zj + .010), (ori + i * .017 + .005, -D / 2 - .0285, zj + .028), (ori + i * .017 - .005, -D / 2 - .0285, zj + .028)) for i in (-1, 0, 1)]
    stack(f, w * .30, d * .12, h + rh * .5, rh * .62, 'mid'); return f
def hall(m, r, x, y, a, w, d, h, roof, k, pots):
    """一长条的老厅堂：陡屋顶一道长脊，南边两角各一座小尖塔，后头三只粗烟囱（官方图最左边那栋）"""
    z = tz(x, y); f = F(m, x, y, z, a); rk = 'rridge' if roof[0] == 'r' else 'ridge'; f.box(k, 0, 0, -.08, w, d, h + .08); f.box('dark', 0, 0, h - .008, w + .010, d + .010, .010); n = round(w / .026)
    for i in range(n + 1): u = -w / 2 + .005 + i * (w - .01) / n; f.box('dark', u, -d / 2 - .003, -.05, .009, .009, h + .035)
    stones(f, r, f.side(0, w, d), w, 0, h - .01, 8); windows(f, r, w, d, .02, h - .012, (0, 3), .2, .026, .05); H = d * 1.05; f.gable(roof, k, 0, 0, h, w, d, H, 'u', .010, rk)
    for i in (-1, 0, 1): dormer(f, r, i * w * .28, -d * .42, h + .010, 'lite', roof, r.random() < .35, .020, .022, .036)
    for s_ in (-1, 1): X, Y, _ = f.p(s_ * w / 2, -d / 2, 0); drum(m, k, X, Y, z - .06, z + h + .020, .017, 8, True, roof, .075, .006)
    for i in range(pots): u = w * (-.30 + i * .17); f.box('mid', u, d * .30, h, .026, .026, H * .75); f.pr('lite', poly(8, .013, .39, u, d * .30), h + H * .75, h + H * 1.12); f.pr('mid', poly(8, .017, .39, u, d * .30), h + H * 1.12, h + H * 1.22)
def shop(m, x, y, z, a=0, w=.056):
    """蓝铺面：蓝墙板、浅色披檐"""
    f = F(m, x, y, z, a); f.box('blue', 0, 0, 0, w, .022, .036); f.f('hole', (-w * .28, -.0124, .006), (w * .1, -.0124, .006), (w * .1, -.0124, .018), (-w * .28, -.0124, .018)); f.box('awn', 0, .002, .036, w + .006, .024, .006)

def citywall(m, r):
    """石头老墙：墙头有宽度，外沿一排垛口，转角圆塔，南门两座"""
    P = WALL; n = len(P); t = .042; zt = .245
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]; ux, uy, L = norm(p, q); nx, ny = uy, -ux; a = math.atan2(uy, ux); c = ((p[0] + q[0]) / 2 - nx * t / 2, (p[1] + q[1]) / 2 - ny * t / 2)
        gate = i == 2; segs = [(0, L)] if not gate else [(0, .155), (.245, L)]                       # 南门在 (.04,-.84) 往东
        for s0, s1 in segs:
            C = (p[0] + ux * (s0 + s1) / 2 - nx * t / 2, p[1] + uy * (s0 + s1) / 2 - ny * t / 2); m.box('wall', *C, DECK - .02, s1 - s0, t, zt - DECK + .02, a); m.box('mid', C[0] + nx * .006, C[1] + ny * .006, DECK - .01, s1 - s0, t, .035, a); m.box('kerb', C[0], C[1], zt - .001, s1 - s0, t - .02, .003, a); m.box('wall', C[0] + nx * (t / 2 - .002), C[1] + ny * (t / 2 - .002), zt - .012, s1 - s0, .014, .024, a); m.box('mid', C[0] - nx * (t / 2 - .004), C[1] - ny * (t / 2 - .004), zt, s1 - s0, .009, .009, a)
            for j in range(int((s1 - s0) / .026)): s_ = s0 + (j + .5) * .026; m.box('wall' if r.random() < .75 else 'lite', p[0] + ux * s_ + nx * -.002, p[1] + uy * s_ + ny * -.002, zt + .010, .0145, .013, .013, a)
            if ny < .3:
                stones(F(m, *C, 0, a), r, lambda t_, z_, o=0: (t_, -t / 2 - o, z_), s1 - s0, .162, .232, int((s1 - s0) * 60), ('lite', 'mid', 'mid', 'rose', 'dark'))
                for j in range(int((s1 - s0) / .105)):
                    s_ = s0 + (j + .6) * .105; m.box('mid', p[0] + ux * s_ + nx * .006, p[1] + uy * s_ + ny * .006, DECK - .01, .020, .020, .100, a, .8); X, Y = p[0] + ux * (s_ + .05) + nx * .0012, p[1] + uy * (s_ + .05) + ny * .0012; s_ + .06 < s1 and r.random() < .7 and m.box('hole', X, Y, .178, .010, .004, .024, a)
                    if r.random() < .22: patch(F(m, p[0] + ux * (s_ + .05), p[1] + uy * (s_ + .05), 0, a), r, lambda t_, z_, o=0: (t_, -o - .0005, z_), 0, .150, .055, .045)
    for i, (x, y) in enumerate(P): k = {4: 'red', 8: 'slate2', 1: 'slate'}.get(i); drum(m, ('wall', 'mid', 'lite', 'wall', 'mid')[i % 5], x, y, DECK - .02, (.33, .36, .30, .345, .375, .32, .35, .31, .37, .33)[i], (.042, .038, .046, .040, .038, .044, .04, .04, .04, .042)[i], 12, True, k, .10, .008, slit=(.19, .27), cap=('slate2', None, 'red', None, None, 'slate', 'red', None, None, 'slate2')[i])
    ux, uy, L = norm(P[2], P[3]); a = math.atan2(uy, ux); f = F(m, P[2][0] + ux * .20 + uy * -.02, P[2][1] + uy * .20 + ux * .02, DECK, a)          # 南门楼
    f.box('mid', 0, .012, .085, .10, .062, .085); f.crown('mid', 0, .012, .165, .10, .062); arc = F(m, *f.p(0, -.022, 0)[:2], DECK, a); arcade(arc, -.045, .045, 0, .090, 1, .048, .070, (), .03, 'mid')
    for s_ in (-1, 1): g = F(m, *f.p(s_ * .070, -.004, 0)[:2], DECK, a); g.box('wall' if s_ < 0 else 'lite', 0, 0, -.02, .050, .058, .195 + .02 * (s_ > 0)); g.crown('wall', 0, 0, .175 + .02 * (s_ > 0), .050, .058); windows(g, r, .050, .058, .06, .17, (0,), .3, .03, .05); s_ < 0 and g.hip('red', 0, 0, .18, .042, .050, .062, .1, rk='rridge')

def farm(m, r):
    """西边挂的农业地块：低一点的平台，一条条田，一间谷仓，两座短桥接过来"""
    P = [(-.795, -.29), (-.80, .02), (-.755, .27), (-.90, .34), (-1.03, .12), (-1.03, -.22), (-.91, -.35)]; top = .085; plat(m, P, top); c = (-.91, .0); I = shr(P, .90, c); m.prism('soil', I, top - .002, top + .003); a = .10; ca, sa = math.cos(a), math.sin(a); K = ['f2', 'f1', 'f3', 'f1', 'f2', 'f3', 'f1', 'f2', 'f3']
    for i in range(-3, 4):
        for j in range(-8, 9):
            u, v, w, d = i * .050 + (.012 if j % 2 else 0), j * .046, .046, .042; x, y = c[0] + ca * u - sa * v, c[1] + sa * u + ca * v; n = sum(inside(q, I) for q in corners((x, y, w, d, a)))
            if n < 4:
                for e in (1, -1):
                    X, Y = x + ca * e * w * .25, y + sa * e * w * .25
                    if all(inside(q, I) for q in corners((X, Y, w * .5, d, a))): x, y, w, n = X, Y, w * .5, 4; break
            if n < 4 or hit((x, y, w, d, a), (-.925, .235, .07, .05, .15)) or hit((x, y, w, d, a), (-.855, -.255, .05, .044, .1)): continue
            k = K[(i * 2 + j * 5 + 40) % 9]; m.box(k, x, y, top, w, d, .008 if k != 'f3' else .005, a)
            if (i + j) % 3 == 0: [m.box({'f1': 'soil', 'f2': 'f1', 'f3': 'soil'}[k], x - sa * t * .012, y + ca * t * .012, top, w * .92, .006, .009, a) for t in (-1, 0, 1)]
    f = F(m, -.925, .235, top, .15); f.box('rose', 0, 0, 0, .062, .040, .036); f.gable('red', 'rose', 0, 0, .036, .062, .040, .030, 'u', rk='rridge'); f = F(m, -.855, -.255, top, .1); f.box('wall', 0, 0, 0, .040, .034, .030); f.gable('slate2', 'wall', 0, 0, .030, .040, .034, .026, 'v')
    for x0, x1, y in ((-.80, -.735, .10), (-.80, -.715, -.17)): m.beam('kerb', (x0 - .02, y, top - .004), (x1, y + .01, DECK - .006), .036, .012); [m.beam('steel', (x0 - .02, y + s_ * .016, top + .008), (x1, y + .01 + s_ * .016, DECK + .006), .007, .009) for s_ in (-1, 1)]
def wreck(m, r):
    """东南挂的旧地块：缺了角，一直没人修"""
    p, q = OUT[3], OUT[4]; ux, uy, L = norm(p, q); nx, ny = uy, -ux; M_ = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); T = lambda s_, o: (M_[0] + ux * s_ + nx * o, M_[1] + uy * s_ + ny * o); a = math.atan2(uy, ux); top = .078
    P = [T(*i) for i in ((-.15, .055), (-.15, .16), (-.10, .21), (-.035, .205), (-.02, .165), (.015, .175), (.03, .135), (.075, .145), (.13, .105), (.13, .055))]; plat(m, P, top, .93, False, 'dark'); m.prism('ground', shr(P, .94, T(-.01, .12)), top - .002, top + .002)
    for s_, o, w, d, h, k in ((-.11, .085, .050, .044, .070, 'mid'), (-.055, .090, .046, .050, .095, 'dark'), (.075, .085, .055, .040, .060, 'rose'), (-.095, .150, .044, .044, .050, 'dark')):
        f = F(m, *T(s_, o), top, a); f.box(k, 0, 0, 0, w, d, h); windows(f, r, w, d, .01, h, (0, 3), 0)
        if s_ != -.095: f.gable('slate' if k != 'rose' else 'red', k, 0, 0, h, w, d, .036, 'u' if k == 'dark' else 'v')
        else: f.box('hole', 0, 0, h, w - .014, d - .014, .001); f.box(k, -w / 2 + .006, 0, h, .012, d, .018); f.box(k, 0, d / 2 - .006, h, w * .5, .012, .012)
    for s_, o, h in ((-.03, .20, .030), (.02, .165, .02), (.045, .145, .045), (-.155, .19, .02)): bar(m, 'steel', (*T(s_, o - .03), top - .03), (*T(s_ + .02, o + .025), top - .05 + h * .3), .012)          # 断口露出的梁
    for s_ in (-.08, .06): m.beam('steel', (*T(s_, .0), DECK - .03), (*T(s_, .07), top - .012), .020, .012)
    for i in range(7): x, y = T(r.uniform(-.03, .06), r.uniform(.11, .15)); m.box('mid', x, y, top, r.uniform(.012, .022), .014, r.uniform(.008, .016), a)

def build(m):
    r = random.Random(59); plat(m, OUT, DECK); lift(m, *[(OUT[1][i] * .40 + OUT[2][i] * .60) for i in (0, 1)], math.atan2(OUT[2][1] - OUT[1][1], OUT[2][0] - OUT[1][0]), DECK); lift(m, *[(OUT[2][i] * .30 + OUT[3][i] * .70) for i in (0, 1)], math.atan2(OUT[3][1] - OUT[2][1], OUT[3][0] - OUT[2][0]), DECK)
    m.prism('ground', shr(OUT, .975), DECK - .002, DECK + .001); below = DECK
    for P, z in LEV:                                                                                       # 台地：石头挡土墙，沿口一条浅边
        c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); m.prism('mid', P, DECK - .01, z - .008); m.prism('kerb', shr(P, 1.008, c), z - .010, z); m.prism('ground', shr(P, .985, c), z - .001, z + .001)
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]; ux, uy, L = norm(p, q)
            if ux > -.2:
                for j in range(int(L / .05)): s_ = (j + .5) * .05; m.box('dark', p[0] + ux * s_ + uy * .004, p[1] + uy * s_ - ux * .004, z - .055, .014, .014, .046, math.atan2(uy, ux))
    for P, hw in STR:                                                                                      # 街面：湿的灰石板，主街上隔一段一道浅石条
        for (x1, y1), (x2, y2) in zip(P, P[1:]): z = tz((x1 + x2) / 2, (y1 + y2) / 2); m.beam('street', (x1, y1, z), (x2, y2, z), hw * 2, .003)
    acc = 0
    for (x1, y1), (x2, y2) in zip(MAIN, MAIN[1:]):
        ux, uy, L = norm((x1, y1), (x2, y2)); z = tz((x1 + x2) / 2, (y1 + y2) / 2); m.box('kerb', (x1 + x2) / 2, (y1 + y2) / 2, z, .060, .011, .0055, math.atan2(uy, ux) - math.pi / 2)
    for i in range(3, len(MAIN) - 2, 5):
        (x, y), (x2, y2) = MAIN[i], MAIN[i + 1]; ux, uy, L = norm((x, y), (x2, y2)); s_ = 1 if i % 2 else -1; X, Y = x - uy * .027 * s_, y + ux * .027 * s_; z = tz(X, Y); m.box('dark', X, Y, z, .011, .011, .034); m.box('glow', X, Y, z + .034, .0105, .0105, .0105)
    castle(m, r); plaza(m, r); citywall(m, r); farm(m, r); wreck(m, r)
    BUSY = [(-.292, -.03, .16, .10, 0), (.238, -.03, .16, .10, 0), (-.03, -.012, .37, .46, 0), (-.03, .52, .66, .40, 0), (-.03, .27, .37, .14, 0)]                    # 已经占掉的地方：(x,y,宽,深,角)
    for q in (dict(x=-.292, y=.085, a=.0, w=.135, d=.125, h=.215, roof='slate2', bays=((-1, -1, None), (1, -1, 'slate')), rh=.125, ori=None, dorm=1), dict(x=.238, y=.085, a=.0, w=.145, d=.120, h=.205, roof='slate', bays=((1, -1, 'red'),), k='wall', rh=.115, ori=-.030, dorm=2),
              dict(x=-.280, y=-.130, a=.06, w=.100, d=.080, h=.105, roof='red', bays=((-1, -1, 'red'),), k='lite', rh=.075, dorm=1), dict(x=.222, y=-.140, a=-.05, w=.105, d=.080, h=.100, roof='red2', bays=(), k='pink', rh=.072, dorm=2),
              dict(x=.40, y=.23, a=-.12, w=.120, d=.110, h=.195, roof='red', bays=((-1, -1, 'red'), (1, 1, 'red')), k='lite', rh=.11, dorm=2), dict(x=-.415, y=.25, a=.10, w=.115, d=.105, h=.190, roof='slate', bays=((1, -1, 'red'),), k='pink', rh=.10, dorm=2)):
        manor(m, r, **q); BUSY.append((q['x'], q['y'], q['w'] + .03, q['d'] + .04, q['a']))
    for q in (dict(x=-.455, y=.025, a=.10, w=.150, d=.072, h=.125, roof='slate', k='mid', pots=3), dict(x=.515, y=-.275, a=1.05, w=.165, d=.076, h=.130, roof='slate', k='lite', pots=0), dict(x=-.30, y=-.395, a=-.62, w=.130, d=.066, h=.100, roof='red', k='rose', pots=2)):
        hall(m, r, **q); BUSY.append((q['x'], q['y'], q['w'] + .03, q['d'] + .03, q['a']))
    shop(m, .215, .006, .21, 0, .060); shop(m, .290, -.640, DECK, .1, .05); shop(m, .050, -.300, .165, 0, .048)
    BUSY += [(.290, -.645, .06, .05, .1), (.050, -.31, .06, .05, 0)]
    for x, y, zt, rr, k, roof, rh in ((x, y, zt, rr * .84, k, roof, rh * 1.15) for x, y, zt, rr, k, roof, rh in ((.47, .02, .50, .034, 'lite', 'red', .115), (-.585, .095, .46, .032, 'wall', 'red', .11), (.36, -.30, .41, .031, 'wall', 'red2', .105), (-.34, -.28, .42, .032, 'lite', 'red', .11), (.665, -.20, .38, .034, 'mid', None, 0), (-.215, -.525, .37, .028, 'wall', 'red2', .10), (.33, -.555, .36, .030, 'lite', 'red', .10), (.60, .30, .44, .033, 'wall', 'red', .11), (-.56, .30, .43, .030, 'mid', None, 0), (.42, .50, .47, .032, 'lite', 'red2', .11), (-.44, .52, .45, .032, 'wall', 'red', .11), (.115, -.32, .37, .024, 'mid', None, 0))):   # 散在各处的细塔
        n = 12 if roof != 'red2' else 4; drum(m, k, x, y, tz(x, y) - .06, zt, rr, n, True, roof, rh, .009, a=.13 if n > 4 else .785, slit=(zt - .10,), cap='slate2' if roof is None else None); BUSY.append((x, y, rr * 2.1, rr * 2.1, 0))
    for x, y, w, h, k, kind in ((-.17, -.44, .050, .20, 'wall', 'c'), (.255, -.42, .052, .22, 'lite', 's'), (.40, -.135, .056, .25, 'pink', 'c'), (-.42, -.175, .052, .24, 'mid', 's'), (.56, .13, .054, .24, 'wall', 's'), (-.60, .16, .048, .22, 'lite', 'c'), (-.43, -.39, .050, .19, 'pink', 's'), (.46, -.50, .050, .19, 'mid', 'c'), (.30, .55, .058, .24, 'mid', 's'), (.70, -.02, .048, .20, 'lite', 'c'), (-.408, .125, .048, .24, 'lite', 'c'), (.355, .005, .046, .22, 'mid', 'c')):   # 方塔楼：垛口或陡尖顶，比四邻高一截
        P = min((P for P, _ in STR[1:]), key=lambda P: pdist(x, y, P)); i = min(range(len(P) - 1), key=lambda i: (P[i][0] - x) ** 2 + (P[i][1] - y) ** 2); a = math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]) % (math.pi / 2); a -= math.pi / 2 * (a > math.pi / 4); f = F(m, x, y, tz(x, y), a); f.box(k, 0, 0, -.08, w, w, h + .08); f.box('dark', 0, 0, h * .62, w + .006, w + .006, .007); [f.box('dark', s_ * (w / 2 - .005), -w / 2 - .002, -.06, .009, .008, h + .04) for s_ in (-1, 1)]; stones(f, r, f.side(0, w, w), w, .05, h - .01, 7); windows(f, r, w, w, .06, h - .012, (0, 3), .18, .026, .05); f.corbels(0, 0, h, w, w, .008, (0, 1, 3), .016)
        if kind == 'c': f.crown(k, 0, 0, h, w, w, .008, corb=False); f.box('mid', w * .16, w * .16, h, w * .42, w * .42, .032)
        else: q = r.choice(('slate', 'red', 'slate2')); f.box(k, 0, 0, h, w + .016, w + .016, .018); f.hip(q, 0, 0, h + .018, w + .012, w + .012, .085, .08, rk='rridge' if q == 'red' else 'ridge')
        BUSY.append((x, y, w + .012, w + .012, a))
    for x, y in ((-.185, -.215), (.125, -.215), (-.235, -.215), (.175, -.215), (.168, .185), (-.225, .19), (-.232, .285), (.172, .285), (-.40, .60), (-.36, .655), (.27, .73), (.34, .70), (.05, .74), (-.12, .745)):   # 广场边、堡垒后头几棵快落光叶子的树
        z = tz(x, y); m.box('twig', x, y, z - .01, .011, .011, .034); s_ = r.uniform(.017, .024); k = 'leaf' if r.random() < .55 else 'twig'; m.prism(k, poly(6, s_, r.random(), x, y), z + .020, z + .036, 1.2); m.prism(k, poly(6, s_ * 1.2, r.random(), x, y), z + .036, z + .058, .45); BUSY.append((x, y, .030, .030, 0))
    IN = shr(WALL, .935); main = [(P, hw) for P, hw in STR]
    for si, (P, hw) in enumerate([STR[4], STR[3], STR[2], STR[1], STR[0]] + STR[5:]):                              # 房子沿街一排排接着，共用山墙
        S = [0]
        for p, q in zip(P, P[1:]): S.append(S[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        def at(s_):
            for i in range(len(P) - 1):
                if s_ <= S[i + 1]: t = (s_ - S[i]) / (S[i + 1] - S[i] + 1e-9); return P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t, math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0])
            return None
        for sd in (-1, 1):
            s_ = .01
            while s_ < S[-1] - .03:
                w = r.choice((.034, .040, .044, .050, .058)); d = r.uniform(.048, .056); e = at(s_ + w / 2)
                if not e: break
                x, y, a = e; x, y = x - math.sin(a) * sd * (hw + d / 2 + .002), y + math.cos(a) * sd * (hw + d / 2 + .002); R = (x, y, w, d, a); ok = False
                for dd in (d, .038):
                    R = (e[0] - math.sin(a) * sd * (hw + dd / 2 + .002), e[1] + math.cos(a) * sd * (hw + dd / 2 + .002), w, dd, a); C = corners(R)
                    if all(inside(c, IN) for c in C) and not any(hit(R, b) for b in BUSY) and all(pdist(*c, Q) > h_ - .002 for c in C + [R[:2]] for Q, h_ in main): ok = True; break
                if ok:
                    x, y = R[:2]; g = math.exp(-((x + .04) ** 2 / .16 + (y - .32) ** 2 / .22)); z = tz(x, y); h = .085 + .085 * g + r.choice((0, 0, .015, .03, .05, .085)) * (.6 + .6 * g); y < -.05 and abs(x + .03) < .20 and y > -.30 and (h := min(h, .10)); pdist(x, y, MAIN) < .10 and (h := min(h, (.070 if x < min(MAIN, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[0] else .105) + .02 * r.random())); BUSY.append(R); house(m, r, x, y, z, a if abs(a) < math.pi / 2 else a - math.pi * (1 if a > 0 else -1), w - .001, R[3], h, g); s_ += w
                else: s_ += .008
    for _ in range(5000):                                                                                  # 街坊里头的空当：小一号的房子，朝向跟最近的街
        x, y = r.uniform(-.76, .88), r.uniform(-.80, .80)
        if not inside((x, y), IN): continue
        w, d = r.uniform(.030, .046), r.uniform(.030, .044); b = min(((pdist(x, y, P), i) for i, (P, _) in enumerate(STR))); P = STR[b[1]][0]; i = min(range(len(P) - 1), key=lambda i: (P[i][0] - x) ** 2 + (P[i][1] - y) ** 2); a = math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]); a = math.atan2(math.sin(a), abs(math.cos(a))) if math.cos(a) > 0 else math.atan2(-math.sin(a), -math.cos(a)); q = (x, y, w, d, a); C = corners(q)
        if any(hit(q, o, .002) for o in BUSY) or not all(inside(c, IN) for c in C) or any(pdist(*c, Q) < h_ - .002 for c in C + [(x, y)] for Q, h_ in main): continue
        g = math.exp(-((x + .04) ** 2 / .16 + (y - .32) ** 2 / .22)); BUSY.append(q); house(m, r, x, y, tz(x, y), a, w, d, .055 + (.06 * g + r.choice((0, .01, .02, .04)) if pdist(x, y, MAIN) > .11 else .01), g)
    for k, (V, _) in m.d.items(): V[:] = [(x, y, z + LIFT if z > -.29 else z) for x, y, z in V]           # 底盘抬高一点，露出履带
    global N; N = len(BUSY)

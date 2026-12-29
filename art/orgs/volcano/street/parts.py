"""风情街上的东西，每个函数往 G 里添面。照 references/near/siesta 的 g13（第一印象）、g1/g2（风情街昼夜）、g7（高楼）、g9（纯白火山店内）和先导 PV 0:34、1:07、1:40。"""
import math, random
from mathutils import Vector, noise
from kit import G, rr, smooth, grow, along
PI = math.pi

def tubeloop(g, k, P, z, r=.05, n=6): Q = [(x, y, z) for x, y in P]; Q.append(Q[0]); g.tube(k, Q, r, n)

# ── 植物、石头 ──
def palm(g, x, y, z, h, seed, lean=(.0, .0), size=1., n=22):
    r = random.Random(seed); P, R = [], []; m = 26
    for i in range(m + 1): t = i / m; P.append((x + lean[0] * t * t * h + math.sin(t * 3 + seed) * .12, y + lean[1] * t * t * h, z + h * t)); R.append((.30 - .13 * t + (.16 * (1 - t / .10) if t < .10 else 0)) * (1.10 if i % 2 else .94) * size)
    g.tube('trunk', P, R, 9); top = Vector(P[-1])
    for i in range(n):
        dead = i >= n - 4; az = i * 2.399 + r.uniform(-.2, .2); el = (-1.0 - r.random() * .3) if dead else 1.35 - 1.65 * (i / (n - 4)) ** .8 + r.uniform(-.12, .12); L = (r.uniform(3.3, 4.2) if not dead else 2.3) * size; k = 'frondd' if dead else r.choice(('frond', 'frond', 'frond2')); p = top.copy(); st = 24; d = L / st; droop = r.uniform(.050, .075) * (1.4 if dead else 1); S = []
        for j in range(st + 1): dirv = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); S.append((p.copy(), dirv)); p = p + dirv * d; el -= droop * (.4 + 1.3 * j / st)
        g.tube(k, [q for q, _ in S], [.045 * size * (1 - .8 * j / st) for j in range(st + 1)], 4)
        for j in range(3, st + 1):
            q, dv = S[j]; t = j / st; side = dv.cross(Vector((0, 0, 1))).normalized(); up = side.cross(dv).normalized(); ll = (.30 + .95 * math.sin(PI * min(1, t * .92 + .05)) ** .7) * size * r.uniform(.85, 1.1); w = .055 * size
            for s in (-1, 1):
                a = (side * s * .80 + dv * .62 - up * (.10 + .30 * r.random())).normalized(); mid = q + a * ll * .55; end = q + a * ll - Vector((0, 0, ll * r.uniform(.18, .42))); e = dv * w; g.add(k, [q - e, q + e, mid + e * 1.15, end, mid - e * 1.15], [(0, 1, 2, 4), (4, 2, 3)])
def cactus(g, x, y, z, h, r=.42):
    def column(P, R):
        n = 24; rings = []
        for i, p in enumerate(P):
            t = (Vector(P[min(i + 1, len(P) - 1)]) - Vector(P[max(i - 1, 0)])).normalized(); u = t.cross(Vector((0, 1, 0))).normalized(); v = t.cross(u); rings.append([Vector(p) + (u * math.cos(a) + v * math.sin(a)) * R[i] * (1.0 if j % 2 else .80) for j, a in enumerate(2 * PI * j / n for j in range(n))])
        g.loft('cactus', rings)
    m = 14; column([(x, y, z + h * i / m) for i in range(m + 1)] + [(x, y, z + h + r * .5)], [r * (.86 + .2 * math.sin(PI * i / m)) for i in range(m + 1)] + [r * .3])
    for s, at, up, out in ((-1, .38, .36, 1.05), (1, .50, .30, .95), (1, .30, .20, .8)):
        y2 = y + (.35 if at < .4 and s > 0 else -.1); P = [(x + s * r * .6, y2, z + h * at)] + [(x + s * (r + out * math.sin(a)), y2, z + h * at + .5 * (1 - math.cos(a))) for a in (.4, .8, 1.2, 1.57)] + [(x + s * (r + out), y2, z + h * at + .6 + h * up * i / 5) for i in range(1, 6)]; column(P + [(P[-1][0], y2, P[-1][2] + .18)], [r * .62] * len(P) + [r * .2])
def rock(g, x, y, z, s, seed, flat=.72, k='rock'):
    """大白石头：几个大切面，棱磨圆"""
    r = random.Random(seed); C = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.70, .98)) for _ in range(15)]; n, m = 40, 24; P = []
    for i in range(m + 1):
        row = []
        for j in range(n + 1):
            a, b = PI * i / m, 2 * PI * j / n; d = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), -math.cos(a))); R = 1.
            for q, h in C:
                c = d.dot(q)
                if c > .05: R = min(R, h / c)
            R = R * .86 + .12 + .035 * noise.noise(d * 3 + Vector((seed, 0, 0))); row.append((x + d.x * R * s, y + d.y * R * s * .9, z + d.z * R * s * flat))
        P.append(row)
    g.grid(k, P)
def bush(g, x, y, z, s, seed, k='bush'):
    r = random.Random(seed)
    for _ in range(int(150 * s)):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, .8)) + .15)).normalized(); c = Vector((x, y, z)) + Vector((d.x * s * .6, d.y * s * .6, d.z * s * .7)) * r.uniform(.6, 1.05); a = (d + Vector((r.gauss(0, .5), r.gauss(0, .5), r.gauss(0, .4)))).normalized(); u = a.cross(Vector((0, 0, 1))).normalized() * .055 * (1 + s * .5); L = r.uniform(.25, .5) * (.6 + s * .4); g.add(k, [c - u * .4, c + u * .4, c + a * L * .5 + u, c + a * L, c + a * L * .5 - u], [(0, 1, 2, 4), (4, 2, 3)])
def agave(g, x, y, z, s, seed):
    r = random.Random(seed)
    for i in range(24):
        az, el = i * 2.399, 1.35 - 1.05 * (i / 24) ** .7; d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); u = Vector((-math.sin(az), math.cos(az), 0)); L = s * r.uniform(.85, 1.1); P = []
        for j in range(6): t = j / 5; w = .10 * s * (.8 + .8 * t) * (1 - t) ** .6 + .004; q = Vector((x, y, z)) + d * L * t - Vector((0, 0, .10 * s * t * t)); P.append([tuple(q - u * w), tuple(q - Vector((0, 0, w * .35))), tuple(q + u * w)])
        g.grid('agave', P)

# ── 沙滩上的零碎 ──
def umbrella(g, x, y, z=0, s=1., ks=('ured', 'ucream'), h=2.9, tilt=0.):
    n = 8; R = 1.55 * s; g.tube('white', [(x, y, z), (x, y, z + h + .22)], .035, 7); c = (x + tilt * .2, y, z + h + .08); E = [(x + R * math.cos(2 * PI * (i + .5) / n), y + R * math.sin(2 * PI * (i + .5) / n), z + h - .52 - tilt * math.cos(2 * PI * (i + .5) / n)) for i in range(n)]
    for i in range(n):
        a, b = E[i], E[(i + 1) % n]; k = ks[i % 2]; M = lambda p, t, sag: tuple(p[q] + (c[q] - p[q]) * t for q in range(2)) + (p[2] + (c[2] - p[2]) * t - sag,); g.grid(k, [[a, b], [M(a, .35, .05), M(b, .35, .05)], [M(a, .7, .04), M(b, .7, .04)], [c, c]]); m = 5
        g.grid(k, [[tuple(a[q] + (b[q] - a[q]) * j / m for q in range(3)) for j in range(m + 1)], [(a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m, a[2] + (b[2] - a[2]) * j / m - .16 - .10 * math.sin(PI * j / m)) for j in range(m + 1)]]); g.tube('white', [a, tuple(c[q] + (a[q] - c[q]) * .02 for q in range(3))], .012, 4)
    g.lathe('white', x, y, [(.26, z), (.26, z + .05), (.06, z + .09)], 14)
def table(g, x, y, z=0, k='red', seats=3, a=0., top='white'):
    g.lathe('chrome', x, y, [(.24, z), (.22, z + .03), (.035, z + .06), (.035, z + .70), (.12, z + .72)], 14); g.lathe(top, x, y, [(.42, z + .72), (.44, z + .74), (.44, z + .76), (.42, z + .775)], 24)
    for i in range(seats): b = a + 2 * PI * i / seats; chair(g, x + .82 * math.cos(b), y + .82 * math.sin(b), z, b + PI, k)
def chair(g, x, y, z, a, k='red'):
    g.cbox(k + '@.02', x, y, z + .43, .42, .42, .06, a); c, s = math.cos(a), math.sin(a); g.cbox(k + '@.02', x - .20 * c, y - .20 * s, z + .52, .05, .40, .38, a); [g.tube('chrome', [(x + u * c - v * s, y + u * s + v * c, z), (x + u * .85 * c - v * .85 * s, y + u * .85 * s + v * .85 * c, z + .44)], .012, 4) for u in (-.19, .19) for v in (-.18, .18)]; [g.tube('chrome', [(x - .19 * c - v * s, y - .19 * s + v * c, z + .44), (x - .22 * c - v * s, y - .22 * s + v * c, z + .92)], .012, 4) for v in (-.17, .17)]
def lounger(g, x, y, z, a, k='white', pad='ucream'):
    c, s = math.cos(a), math.sin(a); prof = [(-.95, .36), (-.5, .30), (0, .30), (.42, .36), (.75, .66), (.98, .98)]; T = lambda u, v, h: (x + u * c - v * s, y + u * s + v * c, z + h)
    g.grid(pad, [[T(u, v, h + .04) for v in (-.30, 0, .30)] for u, h in prof]); g.grid(k, [[T(u, v, h) for v in (-.34, .34)] for u, h in prof]); [g.tube(k, [T(u, v, h) for u, h in prof], .028, 6) for v in (-.34, .34)]; [g.tube(k, [T(u, v, 0), T(u, v, h)], .022, 5) for u, h in ((-.8, .34), (.35, .34)) for v in (-.32, .32)]
def surfboard(g, x, y, z, L, a, lean, k, k2, roll=0.):
    """立着的冲浪板：a 是朝哪面，lean 是往后靠多少"""
    c, s = math.cos(a), math.sin(a); R, Q = [], []
    for i in range(15):
        t = i / 14; w = .275 * (math.sin(PI * (t * .93 + .035)) ** .55) * (1 - .12 * t); th = .035 * math.sin(PI * (t * .9 + .05)) ** .5 + .004; b = -lean * t * L + .10 * (t - .45) ** 2 * L * .5; cx = roll * t * L
        T = lambda u, o: (x + (u + cx) * c - (b + o) * s, y + (u + cx) * s + (b + o) * c, z + t * L); R.append([T(w * math.cos(q), th * math.sin(q)) for q in [2 * PI * j / 10 for j in range(10)]]); Q.append([T(w * .20 * math.cos(q), (th + .006) * math.sin(q)) for q in [2 * PI * j / 6 for j in range(6)]])
    g.loft(k, R); g.loft(k2, Q)
def ring(g, x, y, z, R=.42, r=.13, k='ured', k2='ucream', tilt=None):
    n, m = 32, 10
    for i in range(n):
        A = [2 * PI * (i + q) / n for q in (0, 1)]; P = [[(x + (R + r * math.cos(b)) * math.cos(a), y + (R + r * math.cos(b)) * math.sin(a), z + r * math.sin(b)) if tilt is None else (x + (R + r * math.cos(b)) * math.cos(a), y + r * math.sin(b) + tilt * (R + r * math.cos(b)) * math.sin(a), z + (R + r * math.cos(b)) * math.sin(a)) for b in [2 * PI * j / m for j in range(m + 1)]] for a in A]; g.grid(k if (i // 4) % 2 else k2, P)
def planter(g, x, y, z, r=.5, h=.6, k='terra'): g.lathe(k, x, y, [(r * .72, z), (r * .95, z + h * .86), (r * 1.06, z + h * .86), (r * 1.06, z + h), (r * .92, z + h), (r * .9, z + h * .9), (.02, z + h * .9)], 24)
def rail(g, P, h=1.0, k='rail', post=1.7, bars=(1.0, .55), w=.07):
    for x, y, a in along(P, post, False): g.cbox(k + '@.01', x, y, P_z(P), w * 1.5, w * 1.5, h + .06, a)
    for b in bars: g.tube(k, [(x, y, P_z(P) + h * b) for x, y, *_ in P], w * .5, 6)
P_z = lambda P: P[0][2] if len(P[0]) > 2 else 0

# ── 泳池、栈道 ──
def pool(g, P, zw, zk, deep=1.5, kerb=.55, wall='kerb', lip=True):
    """P 是水边；zk 是池沿多高，zw 是水面"""
    Q = grow(P, kerb); n = len(P); lo = zw - deep; g.loft(wall, [[(x, y, zk) for x, y in Q], [(x, y, zk + .02) for x, y in grow(P, kerb * .85)], [(x, y, zk + .02) for x, y in grow(P, kerb * .12)], [(x, y, zk - .04) for x, y in P], [(x, y, zw - .02) for x, y in P]], (False, False)); g.loft('poolwall', [[(x, y, zw + .10) for x, y in grow(P, -.005)], [(x, y, lo) for x, y in grow(P, -.005)]], (False, False)); g.loft(wall, [[(x, y, min(0, zw) - 1.2) for x, y in Q], [(x, y, zk) for x, y in Q]], (False, False))
    cx, cy = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n
    return dict(P=P, zw=zw, lo=lo)
def boardwalk(g, A, B, w=5.0, z=.35, seed=1, rails=(1, 1), gap=.035, foot=-3.):
    """木栈道：一块块横板，长短、高低不齐，底下白墩子，两边木栏杆"""
    r = random.Random(seed); a, b = Vector(A), Vector(B); d = (b - a); L = d.length; d.normalize(); s = Vector((d.y, -d.x)); ang = math.atan2(d.y, d.x); t = 0
    while t < L:
        q = r.uniform(.24, .34); c = a + d * (t + q / 2); o = r.uniform(-.10, .10); g.cbox('plank@.012', c.x + s.x * o * .5, c.y + s.y * o * .5, z - .07 + r.uniform(-.012, .012), q - gap, w + abs(o), .09, ang + r.uniform(-.004, .004)); t += q
    for e in (-1, 0, 1): c = a + d * L / 2 + s * e * w * .42; g.cbox('beam', c.x, c.y, z - .42, L, .22, .34, ang)
    for i in range(int(L / 3.6) + 1):
        for e in (-1, 1): c = a + d * (i * 3.6 + .8) + s * e * w * .40; g.cbox('kerb@.04', c.x, c.y, foot, .95, .75, z - .42 - foot, ang, .96)
    for e, on in zip((-1, 1), rails):
        if not on: continue
        for i in range(int(L / 2.1) + 1): c = a + d * (i * 2.1 + .15) + s * e * w * .47; g.cbox('post@.012', c.x, c.y, z, .13, .13, 1.12, ang)
        for h, k in ((1.06, .11), (.62, .07)): c = a + d * L / 2 + s * e * w * .47; g.cbox('post@.01', c.x, c.y, z + h, L, .10, k, ang)

# ── 店面 ──
def fascia(g, sh, z, out, bands, under='cream', depth0=0.):
    """一圈往外挑的檐：先底面，再一条条色带。bands 是 (料子, 高, 比 out 缩进多少)"""
    g.skirt(under, sh, [(depth0, z - .02), (out, z)], (False, False)); h = z
    for k, dz, cut in bands: g.skirt(k + '@.02', sh, [(out - cut, h), (out - cut, h + dz)], (True, True)); h += dz
    return h
def windows(g, sh, z0, z1, step, k='chrome', gl='glass', inset=.05, t=.09, only=None, rails=()):
    g.skirt(gl, sh, [(-inset, z0), (-inset, z1)], (False, False)); P = sh(0)
    for x, y, a in along(P, step):
        if only and not only(x, y): continue
        g.cbox(k, x, y, z0, t, t * 1.4, z1 - z0, a)
    for z in (z0, z1 - .07, *rails): g.skirt(k, sh, [(.02, z), (.02, z + .07)], (False, False)); 
def awning(g, x0, y0, x1, y1, z, out, ks=('ured', 'ucream'), drop=.75, step=.42):
    """从 (x0,y0) 到 (x1,y1) 的墙上挑出来的条纹雨棚，朝右手边挑"""
    a, b = Vector((x0, y0)), Vector((x1, y1)); L = (b - a).length; d = (b - a) / L; s = Vector((d.y, -d.x)); n = max(3, round(L / step))
    for i in range(n):
        p, q = a + d * L * i / n, a + d * L * (i + 1) / n; k = ks[i % 2]; rows = [[(v.x + s.x * out * t, v.y + s.y * out * t, z - drop * t ** 1.25) for v in (p, q)] for t in (0, .35, .7, 1)]; g.grid(k, rows); e = [Vector(v) for v in rows[-1]]; m = 5; g.grid(k, [[tuple(e[0].lerp(e[1], j / m)) for j in range(m + 1)], [tuple(e[0].lerp(e[1], j / m) - Vector((0, 0, .20 + .08 * math.sin(PI * j / m)))) for j in range(m + 1)]])
    for v in (a, b): g.tube('white', [(v.x, v.y, z - drop - .1), (v.x + s.x * out, v.y + s.y * out, z - drop)], .025, 5)
def roofstuff(g, r, x0, y0, x1, y1, z, n=3):
    for _ in range(n):
        x, y = r.uniform(x0 + 1, x1 - 1), r.uniform(y0 + .8, y1 - .8); k = r.random()
        if k < .4: g.cbox('metal@.04', x, y, z, 1.5, 1.1, .9); g.lathe('dark', x, y, [(.36, z + .91), (.02, z + .92)], 14); g.lathe('metal', x, y, [(.42, z + .9), (.44, z + .98), (.36, z + .96)], 14)
        elif k < .6: g.tube('metal', [(x, y, z), (x, y, z + .9), (x + .3, y, z + 1.1)], .13, 8)
        elif k < .8: g.cbox('metal@.05', x, y, z + .2, 2.4, .5, .45); g.cbox('dark', x, y, z, .1, .4, .2)
        else: g.lathe('metal', x, y, [(.22, z), (.22, z + .6), (.42, z + .65), (.38, z + .9), (.04, z + 1.0)], 12)
def shop(g, r, x, y, w, d, h, wall, trim, floors=1, corner=1.2, sign=None, terrace=False, aw=None, z=0):
    """池子对岸一座平顶店：圆角墙身、一条横窗、挑檐、女儿墙，顶上有露台或设备"""
    sh = rr(x - w / 2, y - d / 2, x + w / 2, y + d / 2, (corner, corner, 0, 0)); fh = h / floors
    for f in range(floors):
        a, b = z + f * fh, z + (f + 1) * fh; g.skirt(wall + '@.03', sh, [(0, a), (0, a + fh * .26)], (True, True)); g.skirt('panew', sh, [(-.22, a + fh * .26), (-.22, a + fh * .74)], (False, False)); g.skirt(wall + '@.03', sh, [(0, a + fh * .74), (0, b)], (True, True)); step = r.uniform(1.5, 2.4)
        for i, (px, py, an) in enumerate(along(sh(-.08), step)): g.cbox(trim if i % 3 else wall, px, py, a + fh * .26, .16 if i % 3 else .8, .28, fh * .48, an)
        g.skirt(trim + '@.02', sh, [(r.choice((.35, .9, 1.4)) if f < floors - 1 or r.random() < .5 else .5, b - .16), (r.choice((.35, .5)), b + .06)], (True, True))
    top = z + h; g.skirt(trim + '@.03', sh, [(.55, top - .05), (.60, top + .22), (.50, top + .30)], (True, True)); g.skirt(wall + '@.02', sh, [(.10, top + .3), (.10, top + .75)], (False, False)); g.skirt(wall, sh, [(-.15, top + .75), (-.15, top + .3)], (False, False)); g.skirt(trim, sh, [(.15, top + .74), (.15, top + .84), (-.2, top + .84)], (False, False)); fl = sh(-.12); g.add('roof', [(px, py, top + .34) for px, py in fl], [tuple(range(len(fl)))])
    if aw: awning(g, x - w * .4, y - d / 2 - .02, x + w * .15, y - d / 2 - .02, z + fh * .82, 1.5, aw)
    if terrace:
        for i in range(max(1, int(w / 4))): umbrella(g, x - w / 2 + 2 + i * 3.8, y - d * .15 + r.uniform(-.6, .6), top + .34, .9, r.choice((('ured', 'ucream'), ('uteal', 'ucream'), ('uyel', 'ucream')))); lounger(g, x - w / 2 + 3.6 + i * 3.8, y - d * .25, top + .34, PI / 2 + r.uniform(-.2, .2))
    else: roofstuff(g, r, x - w / 2, y - d / 2, x + w / 2, y + d / 2, top + .34, r.randint(1, 3))
    if sign: k, sw, sh_ = sign; g.box('dark@.03', x - sw / 2, y - d / 2 + .3, top + 1.2, x + sw / 2, y - d / 2 + .55, top + 1.2 + sh_); g.box(k, x - sw / 2 + .12, y - d / 2 + .26, top + 1.32, x + sw / 2 - .12, y - d / 2 + .31, top + 1.08 + sh_); [g.tube('dark', [(x + e * sw * .35, y - d / 2 + .5, top + .3), (x + e * sw * .35, y - d / 2 + .5, top + 1.3)], .06, 6) for e in (-1, 1)]
def block(g, r, x, y, w, d, h, wall, z=0):
    """远一点的四五层砖楼：一层层横窗用真的凹口，底层一圈骑楼"""
    n = max(2, round(h / 3.4)); fh = h / n; g.box(wall, x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h); m = max(2, round(w / 2.6)); s = w / m
    for f in range(n):
        for i in range(m): cx = x - w / 2 + (i + .5) * s; ww = s * (.56 if f else .74); g.box('panec', cx - ww / 2, y - d / 2 - .02, z + f * fh + (fh * .30 if f else .3), cx + ww / 2, y - d / 2 + .02, z + f * fh + fh * .82); g.box('sill', cx - ww / 2 - .1, y - d / 2 - .16, z + f * fh + fh * .22, cx + ww / 2 + .1, y - d / 2, z + f * fh + fh * .28) if f else None
        if f: g.box('sill', x - w / 2 - .06, y - d / 2 - .10, z + f * fh - .06, x + w / 2 + .06, y, z + f * fh + .06)
        md = max(1, round(d / 3)); [g.box('panec', sx - .02, y - d / 2 + (j + .5) * d / md - .7, z + f * fh + fh * .30, sx + .02, y - d / 2 + (j + .5) * d / md + .7, z + f * fh + fh * .82) for j in range(md) for sx in (x - w / 2, x + w / 2)]
    g.box('sill@.05', x - w / 2 - .35, y - d / 2 - .35, z + h, x + w / 2 + .35, y + d / 2 + .1, z + h + .45); roofstuff(g, r, x - w / 2, y - d / 2, x + w / 2, y + d / 2, z + h + .45, 2)
    if r.random() < .35: a = r.uniform(-.3, .3) * w; g.lathe('trunk', x + a, y, [(1.2, z + h + 2.0), (1.2, z + h + 4.4), (1.35, z + h + 4.4), (.05, z + h + 5.4)], 14); [g.tube('dark', [(x + a + p, y + q, z + h + .4), (x + a + p, y + q, z + h + 2.1)], .08, 4) for p in (-.8, .8) for q in (-.8, .8)]
def tower(g, r, cx, cy, th, R, H, W, D):
    """火山形楼群里的一栋（g7、g13）：从半腰开始往外撇，越往下越远；几片刀一样的白肋从顶上一路滑到地；塔身玻璃一条深一条浅，顶上高低错开"""
    o = Vector((math.cos(th), math.sin(th))); s = Vector((-o.y, o.x)); flare = r.uniform(26, 38); m = 30; bay = r.randint(2, 3); ts = [i / m for i in range(m + 1)]; tips = [r.uniform(.80, .96) for _ in range(bay)]; tips[r.randrange(bay)] = 1.
    def at(u, dep, z): q = max(0, 1 - z / (H * .82)); out = R + dep + flare * q ** 2.5; p = Vector((cx, cy)) + o * out + s * u * (1 + .22 * q ** 2); return (p.x, p.y, z)
    for b in range(bay):
        u0, u1 = -W / 2 + W * b / bay + .5, -W / 2 + W * (b + 1) / bay - .5; hh = H * tips[b]; dd = r.uniform(-1.5, 1.5); g.loft(r.choice(('tglass', 'tglass2')), [[at(u0, -D / 2, t * hh), at(u1, -D / 2, t * hh), at(u1, D / 2 + dd, t * hh), at(u0, D / 2 + dd, t * hh)][::-1] for t in ts]); n = int(hh / 4.2)
        for i in range(4, n): z = i * 4.2; g.loft('rib', [[at(u0 - .1, -D / 2 - .1, q), at(u1 + .1, -D / 2 - .1, q), at(u1 + .1, D / 2 + dd + .35, q), at(u0 - .1, D / 2 + dd + .35, q)][::-1] for q in (z, z + .5)])
        if r.random() < .5: p = at((u0 + u1) / 2, D * .1, hh); g.loft('rib', [[at(u0 - 1.4, -D / 2, hh + q), at(u1 + 1.4, -D / 2, hh + q), at(u1 + 1.4, D / 2 + 2.6, hh + q), at(u0 - 1.4, D / 2 + 2.6, hh + q)][::-1] for q in (.6, 1.6)])
    for b in range(bay + 1):
        u = -W / 2 + W * b / bay; tip = H * min(1.07, max(tips[max(0, b - 1)], tips[min(bay - 1, b)]) + r.uniform(.0, .06)); g.loft('rib', [[at(u - .55, -D / 2 - .4, t * tip), at(u + .55, -D / 2 - .4, t * tip), at(u + .55, D / 2 + 1.0 + 4.6 * (1 - t) ** .8, t * tip), at(u - .55, D / 2 + 1.0 + 4.6 * (1 - t) ** .8, t * tip)][::-1] for t in ts])
    if r.random() < .45: p = at(0, 0, H); g.tube('rib', [(p[0], p[1], H * .98), (p[0], p[1], H * 1.15)], [.45, .12], 6)
def car(g, x, y, a, k='car'):
    """红敞篷：一段段截面连成车身，前后翼子板鼓起来；a 是车头朝哪"""
    c, s = math.cos(a), math.sin(a); W_ = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z); q = G()
    U = [(-2.12, .55, .42, .60), (-2.05, .74, .30, .74), (-1.80, .82, .26, .84), (-1.30, .84, .25, .88), (-.80, .84, .22, .86), (-.20, .82, .21, .82), (.40, .82, .21, .84), (.90, .82, .24, .90), (1.35, .80, .25, .88), (1.80, .76, .28, .80), (2.05, .66, .33, .68), (2.14, .46, .42, .58)]; R = []
    for u, w, z0, z1 in U: R.append([W_(u, v * w, z0 + (z1 - z0) * h) for v, h in ((-.86, 0), (.86, 0), (1.0, .22), (1.02, .50), (.96, .80), (.80, .96), (.40, 1.03), (0, 1.05), (-.40, 1.03), (-.80, .96), (-.96, .80), (-1.02, .50), (-1.0, .22))])
    q.loft(k + '@.03', R)
    for fu in (-1.28, 1.32):
        for e in (-1, 1):
            F = []
            for i in range(11): t = i / 10; b = math.sin(PI * t) ** .6; u = fu - .72 + 1.44 * t; F.append([W_(u, e * (.62 + .30 * b * math.cos(p) * (1 if math.cos(p) > 0 else .4)), .58 + .40 * b * math.sin(p)) for p in [PI * j / 9 - .25 for j in range(10)]])
            q.grid(k, F); n = 22; hub = lambda rr_, o: [W_(fu + rr_ * math.cos(2 * PI * j / n), e * o, .33 + rr_ * math.sin(2 * PI * j / n)) for j in range(n)]; q.loft('tyre@.03', [hub(.33, .62), hub(.33, .86)] if e > 0 else [hub(.33, .86), hub(.33, .62)][::-1]); q.loft('ucream', [hub(.25, .868), hub(.25, .872)]); q.loft('chrome@.01', [hub(.17, .872), hub(.12, .90), hub(.02, .91)])
    q.loft('dark', [[W_(u, v, z) for u, v in ((-1.05, -.62), (.42, -.62), (.42, .62), (-1.05, .62))] for z in (.865, .895)]); [q.loft('seat@.05', [[W_(u + o * .10, v, z) for u, v in ((-.72, v0), (-.50, v0), (-.50, v0 + .50), (-.72, v0 + .50))] for o, z in ((0, .70), (-1, 1.12))]) for v0 in (-.56, .06)]; [q.loft('ucream@.04', [[W_(u, v, z) for u, v in ((-.60, v0), (-.05, v0), (-.05, v0 + .50), (-.60, v0 + .50))] for z in (.72, .92)]) for v0 in (-.56, .06)]
    q.grid('carglass', [[W_(.44, v, .90) for v in (-.68, 0, .68)], [W_(.14, v * .9, 1.26) for v in (-.68, 0, .68)]]); q.tube('chrome', [W_(.44, -.70, .88), W_(.14, -.62, 1.27), W_(.14, .62, 1.27), W_(.44, .70, .88)], .022, 6); q.tube('dark', [W_(.14 + .15 * math.cos(p), .32 + .17 * math.sin(p), 1.04 + .06 * math.cos(p)) for p in [2 * PI * j / 14 for j in range(15)]], .014, 5)
    for u, z, w in ((2.16, .42, .70), (-2.15, .46, .70)): q.tube('chrome', [W_(u - .22 * (1 if u > 0 else -1), -w - .06, z), W_(u, -w * .8, z), W_(u + .03 * (1 if u > 0 else -1), 0, z), W_(u, w * .8, z), W_(u - .22 * (1 if u > 0 else -1), w + .06, z)], .045, 8)
    for e in (-1, 1): q.add('chrome', *ball_(W_(2.02, e * .54, .70), .13)); q.add('lamp', *ball_(W_(2.08, e * .54, .70), .10)); q.add('neonr', *ball_(W_(-2.08, e * .56, .68), .07)); q.tube('chrome', [W_(-1.9, e * .865, .60), W_(1.8, e * .84, .58)], .014, 5)
    for key, (V, F) in q.d.items(): g.add(key, V, F)
def ball_(p, r, n=10, m=7): V = [(p[0] + r * math.sin(PI * i / m) * math.cos(2 * PI * j / n), p[1] + r * math.sin(PI * i / m) * math.sin(2 * PI * j / n), p[2] - r * math.cos(PI * i / m)) for i in range(m + 1) for j in range(n)]; return V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)]

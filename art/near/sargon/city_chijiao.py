"""赤角小镇：照官方街景 references/near/sargon/Avg_bg_bg_deserttownD.png 推的俯瞰。几百年的泥坯方房一间压一间，挤成一个土堆；正中白圆顶；
小广场北边一栋带柱廊的两层楼，楼东边的街上横拉着一条条暗红长布。房子先在一张方格纸 (u,v) 上切地块，再由 W() 整张揉弯，所以墙贴着墙、街是弯的，朝向又一致。"""
from citykit import *
MAT = {
    'w1': ('#bb9878', .88, 0), 'w2': ('#c6a587', .88, 0), 'w3': ('#ab8768', .9, 0), 'w4': ('#cdb299', .88, 0), 'stain': ('#94705a', .92, 0), 'mud': ('#93705a', .92, 0), 'w5': ('#d2c0ab', .85, 0), 'w6': ('#9a785d', .9, 0), 'lime': ('#d3bfa9', .85, 0),
    'cap': ('#cfb49e', .88, 0), 'r1': ('#c9ac97', .88, 0), 'r2': ('#bd9d84', .9, 0), 'r3': ('#ad8b71', .9, 0),
    'white': ('#dccfbe', .7, 0), 'whited': ('#b7a797', .8, 0), 'niche': ('#a8947f', .85, 0), 'gold': ('#a4741c', .6, 0),
    'dark': ('#2e1f1b', .95, 0), 'hole': ('#3d2a24', .95, 0), 'wood': ('#543a2e', .85, 0), 'shut': ('#7a6353', .85, 0),
    'red': ('#6e200f', 1, 0), 'red2': ('#5c1a0e', 1, 0), 'yellow': ('#b8862a', .95, 0), 'orange': ('#94571f', .95, 0), 'tan': ('#9c7d5c', .9, 0), 'brown': ('#5e3f2f', .9, 0),
    'g1': ('#b3937c', .95, 0), 'g2': ('#ab8b74', .95, 0), 'g3': ('#bb9b85', .95, 0)}

# ── 噪声、揉弯、地面 ─────────────────────────────
_h = random.Random(41); _T = [_h.random() for _ in range(4096)]
def _l(i, j, s): return _T[(i * 73 + j * 179 + s * 911) & 4095]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); a, b = x - i, y - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (_l(i, j, s) * (1 - a) + _l(i + 1, j, s) * a) * (1 - b) + (_l(i, j + 1, s) * (1 - a) + _l(i + 1, j + 1, s) * a) * b
def ss(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
A0 = .17; CA, SA = math.cos(A0), math.sin(A0)
def W(u, v):
    x = u + .050 * math.sin(2.3 * v + .7) + .022 * math.sin(5.1 * v + 1.9 + 1.2 * u); y = v + .050 * math.sin(2.0 * u + 2.4) + .020 * math.sin(5.3 * u + v)
    return CA * x - SA * y, SA * x + CA * y
def g(u, v):
    """地面：中间堆高，广场压平，外圈落回沙地"""
    r = math.hypot(u / .92, (v - .10) / .86); z = .215 * ss(.96, .08, r); k = ss(.10, .0, max(-.15 - u, u - .32, v / 3.2, -.60 - v)); return z * (1 - k) + .05 * k
def P(u, v, z): x, y = W(u, v); return (x, y, z)

# ── 一栋土坯房 ───────────────────────────────────
class H:
    """uv 里的一块地 → 四角削圆、下宽上窄的泥坯方体，顶上一圈看得见宽度的女儿墙"""
    def __init__(s, u0, u1, v0, v1, z1, k='w1', z0=-.30, ch=.006, bat=.05): s.u0, s.u1, s.v0, s.v1, s.z1, s.z0, s.k, s.ch, s.bat, s.dz = u0, u1, v0, v1, z1, z0, k, min(ch, (u1 - u0) * .2, (v1 - v0) * .2), bat, (0, 0, 0, 0)
    def ring(s, z, o=0, j=0):
        a, b, c, d, q = s.u0 - o, s.u1 + o, s.v0 - o, s.v1 + o, s.ch; return [P(x, y, z + j * s.dz[i // 2]) for i, (x, y) in enumerate(((b - q, c), (b, c + q), (b, d - q), (b - q, d), (a + q, d), (a, d - q), (a, c + q), (a + q, c)))]
    def b(s, z): return s.bat * (s.z1 - z)
    def body(s, m, ph=.011, pt=.013, roof='r1', cap='cap'):
        n = 8; lip = pt * .15; A, B, C, D = s.ring(s.z0, s.b(s.z0)), s.ring(s.z1, 0, 1), s.ring(s.z1, -pt, 1), s.ring(s.z1 - ph, -pt - lip); m.add(s.k, A + B, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); m.add(cap, B + C, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); m.add(s.k, C + D, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); m.add(roof, D, [tuple(range(n))]); return s
    def at(s, side, q, z, o=0):
        """side 墙面上的点：q 是沿墙的 u 或 v，o 是离墙面多远"""
        e = s.b(z) + o; return P(q, s.v0 - e, z) if side == 'S' else P(s.u1 + e, q, z) if side == 'E' else P(s.u0 - e, q, z) if side == 'W' else P(q, s.v1 + e, z)
    def span(s, side): return (s.u0, s.u1) if side in 'SN' else (s.v0, s.v1)
    def poly(s, m, k, side, pts, o=.003):
        if side in 'WN': pts = pts[::-1]
        m.add(k, [s.at(side, q, z, o) for q, z in pts], [tuple(range(len(pts)))])
    def pane(s, m, k, side, c, z, w, h, arch=0, o=.004):
        """窗或门。arch 是拱的高度"""
        p = [(c - w / 2, z), (c + w / 2, z), (c + w / 2, z + h - arch)] + ([(c + w / 2 * math.cos(t), z + h - arch + arch * math.sin(t)) for t in (.6, 1.15, 1.571, 1.99, 2.54)] if arch else []) + [(c - w / 2, z + h - arch)]; s.poly(m, k, side, p, o)
    def ledge(s, m, k, side, a, b, z, h, o):
        """墙上挑出来的一道檐线"""
        f = lambda q, zz, oo: s.at(side, q, zz, oo); v = [f(a, z, 0), f(b, z, 0), f(b, z, o), f(a, z, o), f(a, z + h, 0), f(b, z + h, 0), f(b, z + h, o), f(a, z + h, o)]; m.add(k, v, [(4, 7, 6, 5), (3, 2, 6, 7), (0, 1, 2, 3), (0, 3, 7, 4), (1, 5, 6, 2)])
    def blot(s, m, r, k, side, c, z, w, h, o=.002):
        """墙上补的一块泥：不规则的多边形"""
        n = 8; a, b = s.span(side); s.poly(m, k, side, [(max(a + .012, min(b - .012, c + w / 2 * r.uniform(.7, 1.1) * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)))), min(s.z1 - .004, z + h / 2 * r.uniform(.7, 1.1) * math.copysign(abs(math.sin(t)) ** .6, math.sin(t)))) for t in [.2 + i * 2 * math.pi / n for i in range(n)]], o)

def detail(m, r, h, zg, size, sides='SEW', door=.5):
    """墙面：补丁、墙脚的褐、窗、门、檐下的梁头"""
    for sd in sides:
        a, b = h.span(sd); L = b - a; T = h.z1 - zg
        if L < .04 or T < .03: continue
        n = max(3, int(L / .035)); s = [(a + .010 + (L - .02) * i / n) for i in range(n + 1)]; h.poly(m, 'stain', sd, [(s[0], zg - .06), (s[-1], zg - .06)] + [(q, zg + T * r.uniform(.06, .24)) for q in s[::-1]], .0012)
        for _ in range(int(L * T * 60 + r.random() * 1.2)): h.blot(m, r, r.choice([k for k in ('w1', 'w3', 'w4', 'mud', 'lime') if k != h.k]), sd, r.uniform(a + .03, b - .03), r.uniform(zg + .04, h.z1 - .02), r.uniform(.04, .10), r.uniform(.03, .07))
        if size > 1 and r.random() < .7:
            k = max(2, int(L / .046)); [h.pane(m, 'hole', sd, a + L * (i + .5) / k, h.z1 - .034, .013, .012, 0, .0045) for i in range(k)]
        row = 0; z = h.z1 - .034 - r.uniform(.034, .046)
        while z > zg + (.075 if row else .03):
            k = max(1, int(L / r.uniform(.055, .085)))
            for i in range(k):
                if r.random() < .62:
                    c = a + L * (i + .5) / k + r.uniform(-.006, .006); w, hh = r.uniform(.019, .026), r.uniform(.028, .036); ar = .010 if r.random() < .4 else 0
                    if r.random() < .35: h.pane(m, 'w4', sd, c, z - .006, w + .016, hh + .013, ar, .003)
                    h.pane(m, 'shut' if r.random() < .28 else 'hole', sd, c, z, w, hh, ar, .005)
            z -= r.uniform(.066, .080); row += 1
        if r.random() < door and T > .07 and sd != 'W': c = r.uniform(a + L * .25, b - L * .25); q = 1 if T > .12 else .72; ar = r.choice((0, .014)); r.random() < .5 and h.pane(m, 'w4', sd, c, zg - .03, .044 * q, .03 + .064 * q, ar, .0035); h.pane(m, r.choice(['dark', 'dark', 'wood']), sd, c, zg - .03, .029 * q, .03 + .054 * q, ar * .8, .006)

def post(m, u, v, z0, z1, w=.009, k='wood'): x, y = W(u, v); m.box(k, x, y, z0, w, w, z1 - z0, A0)
def cloth(m, r, k, p, q, w, sag, n=10, k2=None):
    """横拉的长布：p、q 是两头中点 (u,v,z)，中间往下垂，两边略卷"""
    du, dv = q[0] - p[0], q[1] - p[1]; L = math.hypot(du, dv); nu, nv = -dv / L, du / L; V = []; f0 = r.uniform(0, 6)
    for i in range(n + 1):
        t = i / n; z = p[2] + (q[2] - p[2]) * t - sag * 4 * t * (1 - t); ww = w * (1 - .16 * math.sin(math.pi * t)) * r.uniform(.94, 1.05); wv = .006 * math.sin(t * 9 + f0)
        for j, dz in ((-1, .004), (0, -.004), (1, .004)): V.append(P(p[0] + du * t + nu * ww / 2 * j, p[1] + dv * t + nv * ww / 2 * j + wv, z + dz))
    for i in range(n): m.add(k2 if k2 and i % 4 == 3 else k, V[i * 3:i * 3 + 6], [(0, 3, 4, 1), (1, 4, 5, 2)])
def tent(m, r, k, u, v, w, d, z, h, tilt=.02, sag=.010, back=True):
    """四根木柱撑一块布的棚子"""
    n = 5; V = [P(u + w * (i / n - .5), v + d * (j / 3 - .5), z + h + tilt * (j / 3 - .5) * 2 - sag * math.sin(math.pi * i / n) * math.sin(math.pi * j / 3) * 2 + r.uniform(-.002, .002)) for j in range(4) for i in range(n + 1)]; m.add(k, V, [(j * 6 + i, j * 6 + i + 1, j * 6 + i + 7, j * 6 + i + 6) for j in range(3) for i in range(n)])
    f = V[:6]; m.add(k, f + [(x, y, zz - .012 - .004 * (i % 2)) for i, (x, y, zz) in enumerate(f)], [(6 + i, 7 + i, i + 1, i) for i in range(5)])           # 前沿垂下来的布边
    for i in (-1, 1):
        for j in (-1, 1): post(m, u + i * (w / 2 - .005), v + j * (d / 2 - .005), z - .05, z + h + tilt * j + .008)
def barrel(m, u, v, z, s=.017): x, y = W(u, v); m.prism('wood', poly(8, s, 0, x, y), z - .03, z + s * 2.0, .92); m.prism('brown', poly(8, s * .8, 0, x, y), z + s * 2.0, z + s * 2.0 + .003)
def crate(m, r, u, v, z, s=.028): x, y = W(u, v); m.box(r.choice(['wood', 'shut']), x, y, z - .03, s, s * .9, .03 + s * .8, A0)

# ── 手摆的几栋 ───────────────────────────────────
def hall(m, r):
    """广场北边的两层柱廊楼：底层四开间，柱子后面是黑的，檐口挑布棚；二层一排百叶窗，上下两道檐线"""
    u0, u1, v0, v1 = -.13, .19, -.20, -.035; z = .05; F1, TOP = z + .136, z + .240; H(u0 + .01, u1 - .01, v0 + .055, v1, F1 + .01, 'dark').body(m)
    up = H(u0, u1, v0, v1, TOP, 'w2', F1, .006, .02); up.body(m, .020, .018, 'r1'); m.add('hole', [P(u0, v0, F1), P(u1, v0, F1), P(u1, v1, F1), P(u0, v1, F1)], [(3, 2, 1, 0)])
    for a, b in ((u0, u0 + .032), (u1 - .036, u1)): H(a, b, v0, v1 - .01, F1 + .004, 'w4', ch=.004, bat=.03).body(m)
    k = 4; a, b = u0 + .032, u1 - .036
    for i in range(k + 1):
        c = a + (b - a) * i / k; x, y = W(c, v0 + .011); m.prism('white', poly(8, .0092, 0, x, y), z - .03, F1 - .012, .92); m.box('white', x, y, F1 - .016, .026, .024, .018, A0); m.box('white', x, y, z - .03, .024, .022, .034, A0)
    for sd in 'SE': q0, q1 = up.span(sd); up.ledge(m, 'w4', sd, q0 - .004, q1 + .004, F1, .013, .008); up.ledge(m, 'cap', sd, q0 - .006, q1 + .006, TOP - .013, .013, .009)
    for i in range(5):
        c = u0 + .032 + (u1 - u0 - .064) * i / 4; up.pane(m, 'w4', 'S', c, F1 + .024, .034, .052, .012, .003); up.pane(m, 'shut' if i % 2 == 0 else 'hole', 'S', c, F1 + .026, .023, .046, .010, .005)
    for i in range(3): c = v0 + .04 + .06 * i; up.pane(m, 'hole' if i == 1 else 'shut', 'E', c, F1 + .026, .024, .046, .010, .005)
    n = 12; V = []
    for i in range(n + 1): c = u0 + .012 + (u1 - u0 - .02) * i / n; w = .0035 * math.sin(i * 1.9); V += [P(c, v0 - .004, F1 + .012), P(c, v0 - .034 + w * .4, F1 - .002 + w), P(c, v0 - .035 + w * .4, F1 - .013 + w)]
    m.add('tan', V, [(i * 3 + 1, i * 3 + 4, i * 3 + 3, i * 3) for i in range(n)]); m.add('orange', V, [(i * 3 + 2, i * 3 + 5, i * 3 + 4, i * 3 + 1) for i in range(n)])
    q = H(-.124, -.020, -.115, -.040, TOP + .046, 'w1', TOP - .03); q.body(m, .008, .012, 'r2'); q.pane(m, 'dark', 'S', -.05, TOP - .02, .024, .050)
    e = H(u0, u1, v0, v1, F1 + .004, 'w4', ch=.004, bat=.03); e.pane(m, 'dark', 'E', -.145, z + .012, .046, .078, 0, .004); e.pane(m, 'dark', 'E', -.072, z - .03, .036, .110, .018, .004); return TOP

DC = (-.013, .250); DZ = .300
def dome(m, r):
    """白圆顶：一座方台，台上斜放的方座四面各一个大拱，拱里开小拱窗；圆顶下沿一圈金黄的尖三角"""
    b = H(-.205, .180, .055, .445, DZ, 'w4', ch=.012, bat=.03); b.body(m, .018, .018, 'r1')
    for sd in 'SEW':
        q0, q1 = b.span(sd); n = 7; b.ledge(m, 'cap', sd, q0, q1, DZ - .012, .012, .007)
        for i in range(n): c = q0 + (q1 - q0) * (i + .5) / n; b.pane(m, 'dark', sd, c, DZ - .064, .024, .042, .012, .004)
    cx, cy = W(*DC); a0 = A0 - .10; S = .150; z0, z1 = DZ - .03, DZ + .056; m.box('white', cx, cy, z0, S * 2, S * 2, z1 - z0, a0); R = .104; Ri = .078
    for k in range(4):
        a = a0 + k * math.pi / 2; c, s = math.cos(a), math.sin(a); T = lambda d, t, z: (cx + c * d - s * t, cy + s * d + c * t, z); n = 14; th = [math.pi * i / n for i in range(n + 1)]; zc = z1 - .020; o = S + .026
        ro = [T(o, -R * math.cos(t), zc + R * math.sin(t)) for t in th]; ri = [T(o, -Ri * math.cos(t), zc + Ri * math.sin(t)) for t in th]; rb = [T(.03, -R * math.cos(t), zc + R * math.sin(t)) for t in th]; rn = [T(S + .008, -Ri * math.cos(t), zc + Ri * math.sin(t)) for t in th]
        q = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; m.add('white', ro + ri, q); m.add('white', rb + ro, q); m.add('whited', ri + rn, q); m.add('niche', rn, [tuple(range(n + 1))])
        lo = [T(o, -R, z0), T(o, -Ri, z0), T(o, Ri, z0), T(o, R, z0), T(o, -R, zc), T(o, -Ri, zc), T(o, Ri, zc), T(o, R, zc)]; m.add('white', lo, [(0, 1, 5, 4), (2, 3, 7, 6)]); m.add('white', [T(.05, R, z0), T(.05, R, zc), T(.05, -R, z0), T(.05, -R, zc)] + lo, [(7, 0, 1, 11), (2, 4, 8, 3)])
        m.add('niche', [T(S + .008, -Ri, z0), T(S + .008, Ri, z0), T(S + .008, Ri, zc), T(S + .008, -Ri, zc)], [(0, 1, 2, 3)])
        for t, hh in ((-.043, .034), (0, .056), (.043, .034)):
            m.add('dark', [T(S + .011, t + a, zc + b) for a, b in ((-.012, -.026), (.012, -.026), (.012, hh - .012), (.006, hh - .003), (0, hh), (-.006, hh - .003), (-.012, hh - .012))], [tuple(range(7))])
    RD, HD, zb = .150, .137, z1 + .022; m.prism('white', poly(64, RD + .004, 0, cx, cy), z1 - .02, zb + .004); n, k = 96, 26
    D = lambda a, e, o=0: (cx + (RD + o) * math.cos(e) ** .92 * math.cos(a), cy + (RD + o) * math.cos(e) ** .92 * math.sin(a), zb + (HD + o) * math.sin(e)); V = [D(2 * math.pi * i / n, .5 * math.pi * j / k * .985) for j in range(k + 1) for i in range(n)]
    m.add('white', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)] + [tuple(k * n + i for i in range(n))])
    N = 10
    for i in range(N):
        a = a0 + math.pi / 4 + 2 * math.pi * (i + .5) / N; e0, e1 = .24, .90; w = .185; g1 = lambda sg, t, o: D(a + sg * max(0, w * (1 - t) + o * (1 - .3 * t) + .03 * t) / max(.35, math.cos(e0 + (e1 - e0) * t)) * math.cos(e0), e0 + (e1 - e0) * t, .006)
        for sg in (-1, 1):
            q = 9; L = [g1(sg, j / q, .0) for j in range(q + 1)] + [g1(sg, j / q, -.092) for j in range(q + 1)]; m.add('gold', L, [((j, j + 1, q + 2 + j, q + 1 + j) if sg > 0 else (q + 1 + j, q + 2 + j, j + 1, j)) for j in range(q)])
    q = [D(2 * math.pi * i / n, e, .004) for e in (1.285, 1.32) for i in range(n)]; m.add('gold', q, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

def tower(m, r, u, v, s, z1):
    """圆顶右后方那座小白塔：塔头一圈竖缝，压一块平板"""
    h = H(u - s / 2, u + s / 2, v - s / 2, v + s / 2, z1, 'w4', ch=.005, bat=.03); h.body(m)
    for sd in 'SEW':
        a, b = h.span(sd); [h.pane(m, 'dark', sd, a + s * (i + .5) / 4, z1 - .060, .012, .046, 0, .004) for i in range(4)]; h.ledge(m, 'white', sd, a, b, z1 - .076, .010, .006)
    H(u - s / 2 - .012, u + s / 2 + .012, v - s / 2 - .012, v + s / 2 + .012, z1 + .014, 'white', z1 - .004, .004, 0).body(m, .003, .010, 'white')

# ── 街和地块 ─────────────────────────────────────
VOID = [(-.15, .32, -.58, -.20), (.19, .32, -.20, .36), (.24, .54, .36, .42), (.49, .54, .42, 1.2), (-.47, -.15, -.345, -.265), (-.47, -.345, -.345, .20), (-.47, -.26, .20, .26), (-.32, -.26, .26, 1.2),
        (.02, .14, -.80, -.58), (-.05, .07, -1.3, -.80), (.32, .68, -.085, -.030), (.63, .68, -.030, .25), (.63, 1.2, .25, .30), (-.80, -.47, -.06, -.005), (-.80, -.745, -.45, -.06), (-.64, -.15, -.50, -.45), (-.69, -.64, -1.2, -.45), (.42, .475, -1.2, -.085)]
SOLID = [(-.15, .19, -.20, .45), (-.215, -.15, -.075, .45), (.36, .44, .45, .53), (-.345, -.155, -.265, -.075)]
class Town:
    def __init__(s, m, r): s.m, s.r, s.hs = m, r, []
    def top(s, u, v):
        for h in s.hs:
            if h.u0 - .008 < u < h.u1 + .008 and h.v0 - .008 < v < h.v1 + .008: return h.z1
    def edge(s, u, v): x, y = W(u, v); a = math.atan2(y, x); return math.hypot(x, y) - (.80 + .20 * (vn(math.cos(a) * 1.7 + 7, math.sin(a) * 1.7 + 3, 2) - .5) - .05 * max(0, -math.sin(a)))
    def cut(s, u0, u1, v0, v1, dep=0):
        """把一块地切开：先沿街和大楼的边切，再切到想要的大小"""
        r = s.r; w, d = u1 - u0, v1 - v0
        if w < .036 or d < .036: return
        for a, b, c, e in VOID + SOLID:
            if u0 < b - 1e-6 and u1 > a + 1e-6 and v0 < e - 1e-6 and v1 > c + 1e-6:
                for q in (a, b):
                    if u0 + 1e-6 < q < u1 - 1e-6: s.cut(u0, q, v0, v1, dep + 1); s.cut(q, u1, v0, v1, dep + 1); return
                for q in (c, e):
                    if v0 + 1e-6 < q < v1 - 1e-6: s.cut(u0, u1, v0, q, dep + 1); s.cut(u0, u1, q, v1, dep + 1); return
                return
        e = s.edge((u0 + u1) / 2, (v0 + v1) / 2); T = r.choice((.31, .29, .26, .20)) if e < -.34 else r.choice((.28, .23, .18, .15)) if e < -.12 else r.choice((.18, .15, .13, .11))
        if max(w, d) > T or max(w, d) / min(w, d) > 2.0:
            t = r.uniform(.34, .66)
            lo = .074; ok = lambda L: L > 2 * lo; tt = lambda L: max(lo / L, min(1 - lo / L, t))
            if (w * r.uniform(.8, 1.25) > d or not ok(d)) and ok(w): t = tt(w); s.cut(u0, u0 + w * t, v0, v1, dep + 1); s.cut(u0 + w * t, u1, v0, v1, dep + 1); return
            if ok(d): t = tt(d); s.cut(u0, u1, v0, v0 + d * t, dep + 1); s.cut(u0, u1, v0 + d * t, v1, dep + 1); return
        if e > .24 or r.random() < ss(-.16, .20, e) * .97: return
        s.house(u0, u1, v0, v1, e)
    def house(s, u0, u1, v0, v1, e):
        r, m = s.r, s.m; q = lambda: r.choice((.0, .002, .004, .009)); a, b, c, d = u0 + q(), u1 - q(), v0 + q(), v1 - q(); w, dd = b - a, d - c; A = w * dd; cu, cv = (a + b) / 2, (c + d) / 2; zg = g(cu, cv); size = 2 if A > .021 else 1 if A > .0085 else 0
        h = (r.uniform(.07, .12), r.uniform(.09, .19), r.uniform(.13, .22))[size] * (1.24 - .66 * ss(-.55, .02, e))
        if v1 < -.56 and v1 > -.75 and -.22 < u1 and u0 < .36: h = min(h, r.uniform(.06, .085))                     # 广场南边压低，别挡住广场
        if abs(cu - DC[0]) < .32 and .42 < cv < .85: h = min(h, .13)
        if v1 > -.36 - .02 and v1 < -.33 and u1 > -.34 and u0 < -.15: h = min(h, .085)                            # 别挡住西边的大拱门
        k = r.choice(('w1', 'w1', 'w2', 'w2', 'w3', 'w3', 'w4', 'w5' if size < 2 else 'w4', 'w6')); o = H(a, b, c, d, zg + h, k); o.dz = [r.uniform(-.006, .006) for _ in range(4)]; roof = r.choice(('r1', 'r1', 'r2', 'r2', 'r3')); ph = r.choice((.003, .007, .009, .012)) if size else r.choice((.002, .005, .008)); o.body(m, ph, (.009, .012, .014)[size], roof, r.choice(('cap', 'cap', k))); s.hs.append(o); o.e, o.zg, o.size = e, zg, size; detail(m, r, o, zg, size); s.roof(o, size, r)
    def roof(s, o, size, r):
        """房顶上：再叠一间、一块布、一个梯口"""
        m = s.m; w, d = o.u1 - o.u0, o.v1 - o.v0; z = o.z1 - .012
        if size and r.random() < (.85 if size > 1 else .38):
            ww, dd = max(.066, w * r.uniform(.42, .70)), max(.062, d * r.uniform(.44, .72)); i, j = r.choice((0, 1)), r.choice((0, 1, 1)); ww = w - .002 if r.random() < .22 else ww; dd = d - .002 if ww < w * .8 and r.random() < .25 else dd
            a = o.u0 + .001 + i * (w - ww - .002); c = o.v0 + .001 + j * (d - dd - .002); ww, dd = min(ww, w - .002), min(dd, d - .002); a = o.u0 + .001 + i * (w - ww - .002); c = o.v0 + .001 + j * (d - dd - .002); hh = r.uniform(.045, .095) * (.75 if size < 2 else 1); t = H(a, a + ww, c, c + dd, o.z1 + hh, r.choice(('w1', 'w2', 'w3', 'w4')), z - .01); t.body(m, .010, .011, r.choice(('r1', 'r1', 'r2'))); detail(m, r, t, z, 0, 'SEW', 0)
            if r.random() < .7: t.pane(m, 'dark', 'S', a + ww * r.uniform(.3, .7), z, .024, .048, 0, .006)
            if size > 1 and ww * dd > .008 and r.random() < .55: p = r.choice((0, 1)); t2 = H(a + (ww * .48 if p else .001), a + (ww - .001 if p else ww * .52), c + dd * .40, c + dd - .001, t.z1 + r.uniform(.04, .065), 'w2', t.z1 - .03); t2.body(m, .009, .010, 'r2'); t2.pane(m, 'hole', 'S', (t2.u0 + t2.u1) / 2, t.z1 - .008, .022, .036, 0, .005)
            if size > 1 and ww < w * .8 and r.random() < .30: u = o.u1 - (w - ww) / 2 if i == 0 else o.u0 + (w - ww) / 2; tent(m, r, r.choice(('tan', 'whited', 'orange')), u, o.v0 + d * .42, min(.10, (w - ww) * .8), min(.08, d * .45), z, .036, .006, .006)
        elif size and r.random() < .12: tent(m, r, r.choice(('tan', 'whited')), (o.u0 + o.u1) / 2 + w * .1, (o.v0 + o.v1) / 2, w * .5, d * .5, z, .034, .006, .006)
        elif r.random() < .22: x, y = W(o.u0 + w * r.uniform(.3, .7), o.v0 + d * r.uniform(.35, .65)); m.box('hole', x, y, z, .026, .024, .006, A0)

def ground(m):
    """踩实的地：边上参差，慢慢沉进沙里"""
    N, K = 240, 64; V = []
    for j in range(K + 1):
        for i in range(N):
            a = 2 * math.pi * i / N; R = 1.02 + .26 * (vn(math.cos(a) * 2.1 + 9, math.sin(a) * 2.1 + 5, 6) - .5) + .10 * (vn(math.cos(a) * 6 + 9, math.sin(a) * 6 + 5, 8) - .5); t = j / K; q = R * t; u, v = q * math.cos(a), q * math.sin(a); z = g(u, v) + .008 * (vn(u * 9, v * 9, 3) - .5); V.append(P(u, v, z - .055 * ss(.80, 1.0, t) + .004))
    for j in range(K):
        for i in range(N):
            a, b, c, d = j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i; x, y, _ = V[a]; n = vn(x * 6, y * 6, 11) * .6 + vn(x * 15, y * 15, 12) * .4; m.add('g1' if n < .5 else 'g3' if n > .62 else 'g2', [V[a], V[d], V[c], V[b]], [(0, 1, 2, 3)])

def ruin(m, r, u, v, a, L, h, turn=0, whole=0):
    """塌了一半的矮泥墙：墙头缺一口、高一段低一段，两头断开；turn 再拐一段"""
    n = max(5, int(L / .022)); t = .0095; ca, sa = math.cos(a), math.sin(a); V = []; sd = u * 13 + v * 7; gap = .3 + .5 * vn(sd, 1, 4)
    for i in range(n + 1):
        q = i / n; k = h if whole else h * (.84 + .28 * vn(q * L * 12, sd, 17)) * (1 - .7 * math.exp(-((q - gap) / .06) ** 2)) * (.6 if i in (0, n) else 1); c = u + ca * L * q, v + sa * L * q; zg = max(0, g(*c))
        V += [P(c[0] + sa * t * 1.4, c[1] - ca * t * 1.4, -.25), P(c[0] + sa * t, c[1] - ca * t, zg + k), P(c[0] - sa * t, c[1] + ca * t, zg + k), P(c[0] - sa * t * 1.4, c[1] + ca * t * 1.4, -.25)]
    for i in range(n): b = V[i * 4:i * 4 + 8]; m.add('w3' if vn(i * .5, sd, 3) < .5 else 'w1', b, [(0, 4, 5, 1), (2, 6, 7, 3)]); m.add('cap', b, [(1, 5, 6, 2)])
    m.add('w3', V[:4], [(0, 1, 2, 3)]); m.add('w3', V[-4:], [(3, 2, 1, 0)])
    if turn: ruin(m, r, u, v, a + turn, L * .7, h)
def yard(m, r, h, sd):
    """屋子前面圈一小块院子：三面矮墙"""
    a, b = h.span(sd); D = r.uniform(.07, .11); q = (h.v0, -1) if sd == 'S' else (h.u1, 1) if sd == 'E' else (h.u0, -1); o = q[0] + q[1] * D; hh = r.uniform(.026, .036); p = [(a + .01, q[0]), (a + .01, o), (b - .01, o), (b - .01, q[0])] if sd == 'S' else [(q[0], a + .01), (o, a + .01), (o, b - .01), (q[0], b - .01)]
    for (x0, y0), (x1, y1) in zip(p, p[1:]): ruin(m, r, x0, y0, math.atan2(y1 - y0, x1 - x0), math.hypot(x1 - x0, y1 - y0), hh, whole=1)
def stair(m, h, sd, r):
    """贴着外墙上屋顶的土台阶"""
    a, b = h.span(sd); n = 7; L = min(b - a - .012, .016 * n); a = b - .006 - L if r.random() < .5 else a + .006; up = r.random() < .5; w = .024
    for i in range(n):
        q0, q1 = a + L * i / n, a + L * (i + 1) / n; k = (i + 1 if up else n - i) / n; z = h.zg + (h.z1 - h.zg - .004) * k; o = [h.at(sd, q, zz, d) for zz in (-.05, z) for q, d in ((q0, w), (q1, w), (q1, 0), (q0, 0))]
        if sd == 'W': o = [o[k] for k in (1, 0, 3, 2, 5, 4, 7, 6)]
        m.add('cap', o, [(4, 5, 6, 7)]); m.add(h.k, o, [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)])

def lean(m, r, h, sd, k):
    """靠着屋墙搭的披棚：布一边钉在墙上，另一边搭在两根斜木柱上"""
    a, b = h.span(sd); L = min(b - a - .01, r.uniform(.08, .12)); c = r.uniform(a + L / 2, b - L / 2); D = r.uniform(.055, .075); zt = min(h.z1 - .012, h.zg + .085); zf = max(h.zg, 0) + .042; n = 6; V = []
    for j in range(4):
        for i in range(n + 1): t = j / 3; V.append(h.at(sd, c - L / 2 + L * i / n, zt + (zf - zt) * t - .007 * math.sin(math.pi * t) - .006 * t * math.sin(math.pi * i / n) + r.uniform(-.0015, .0015), .002 + D * t))
    if sd == 'W': V = [V[j * (n + 1) + n - i] for j in range(4) for i in range(n + 1)]
    m.add(k, V, [((j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1, j * (n + 1) + i) for j in range(3) for i in range(n)])
    f = V[3 * (n + 1):]; m.add(k, f + [(x, y, z - .010 - .004 * (i % 2)) for i, (x, y, z) in enumerate(f)], [(n + 1 + i, n + 2 + i, i + 1, i) for i in range(n)])
    for q in (-1, 1): p = h.at(sd, c + q * (L / 2 - .006), 0, D - .002); m.box('wood', p[0], p[1], -.05, .009, .009, zf + .058, A0)

def build(m):
    r = random.Random(23); ground(m); T = Town(m, r); top = hall(m, r); dome(m, r); tower(m, r, .40, .49, .080, .335)
    gate = H(-.342, -.160, -.262, -.078, .275, 'w1'); gate.body(m, .020, .017, 'r2'); detail(m, r, gate, g(-.25, -.27), 2, 'EW', 0); T.hs += [gate, H(-.13, .19, -.20, -.035, top), H(-.205, .180, .055, .445, DZ)]                     # 西边开大拱门的一栋
    zg = g(-.25, -.30); gate.pane(m, 'w4', 'S', -.214, zg - .03, .092, .142, .044, .003); gate.pane(m, 'wood', 'S', -.214, zg - .03, .070, .130, .034, .006); gate.pane(m, 'dark', 'S', -.214, zg - .03, .006, .120, 0, .007); gate.pane(m, 'hole', 'S', -.285, .195, .024, .036, .01); gate.pane(m, 'hole', 'S', -.320, .105, .030, .070, .014)
    gate.ledge(m, 'w4', 'S', -.336, -.166, zg + .128, .010, .006); H(-.335, -.25, -.16, -.085, .335, 'w4', .24).body(m, .014, .014, 'r1')
    T.cut(-1.12, 1.12, -1.12, 1.12)
    for u0, u1, v0, v1, dz in ((.50, .60, -.115, .0, .10), (-.61, -.52, -.095, .030, .10), (-.45, -.36, -.535, -.415, .08)):
        zg = g((u0 + u1) / 2, (v0 + v1) / 2); b = H(u0, u1, v0, v1, zg + dz + .085, r.choice(('w2', 'w4', 'w3')), zg + dz - .02, bat=.0); b.body(m, .008, .012, 'r1'); m.add('dark', [P(u0, v0, zg + dz - .02), P(u1, v0, zg + dz - .02), P(u1, v1, zg + dz - .02), P(u0, v1, zg + dz - .02)], [(3, 2, 1, 0)]); [b.pane(m, 'hole', sd, sum(b.span(sd)) / 2 + q, zg + dz + .028, .020, .032, .008, .005) for sd in 'SE' for q in (-.024, .024)]
    def across(k, uL, vL, uR, vR, w=.060, sag=.026, up=.022, lo=0):
        """在两边的房顶之间横拉一条布，两头用短杆撑起来；哪边没有房子就不拉"""
        a, b = T.top(uL, vL), T.top(uR, vR)
        if a is None or b is None: return
        e = [(u, v, max(z, lo) + up) for u, v, z in ((uL, vL, a), (uR, vR, b))]
        for (u, v, z1), z in zip(e, (a, b)): post(m, u, v, z - .04, z1 + .006, .009)
        cloth(m, r, k, e[0], e[1], w, sag)
    # 楼东边的街：一条接一条（官方图右边那一组）
    across('red', .178, -.170, .338, -.235, lo=.255); across('red2', .178, -.070, .338, -.120, lo=.255); across('red', .170, .075, .338, .020, lo=.27); across('yellow', .170, .200, .338, .150, .052, lo=.27); across('red', .170, .335, .338, .270, lo=.27)
    # 广场西口，西街，南街，北边
    across('red', -.330, -.240, -.225, -.380, .058, .030, lo=.215)
    across('red', -.485, -.130, -.330, -.190, lo=.23); across('yellow', -.485, .010, -.330, -.030, .050, lo=.23); across('red2', -.485, .140, -.330, .100, lo=.23)
    across('red', .000, -.625, .158, -.670, up=.034, lo=.09); across('red2', .000, -.730, .158, -.760, up=.034, lo=.08)
    # 广场：左右各一个布棚摊子（官方图左褐右橙），木桶、箱子
    z = .05; tent(m, r, 'brown', -.090, -.470, .105, .085, z, .074, .014, .014); tent(m, r, 'orange', .262, -.420, .090, .080, z, .070, .012, .010); tent(m, r, 'tan', .250, -.535, .085, .066, z, .060, .010, .010)
    for u, v in ((-.030, -.520), (-.012, -.500), (-.125, -.400), (.205, -.390), (.19, -.51), (.172, -.525)): barrel(m, u, v, z)
    for u, v in ((-.01, -.545), (.205, -.455), (-.115, -.29), (.29, -.27)): crate(m, r, u, v, z)
    # 外圈：靠墙的披棚和塌了的残墙，散进沙里
    busy = lambda u, v: T.top(u, v) is not None or any(a < u < b and c < v < d for a, b, c, d in VOID[:10]); n = n1 = n2 = 0
    for h in list(T.hs):
        if not hasattr(h, 'e'): continue
        q = r.random(); far = h.e > -.24
        if not far and q > .5: continue
        for sd in r.sample('SEW', 3):
            a, b = h.span(sd); c = (a + b) / 2; f = lambda t, d: {'S': (c + t, h.v0 - d), 'E': (h.u1 + d, c + t), 'W': (h.u0 - d, c + t)}[sd]; ok = lambda D: not any(busy(*f(t, d)) for t in (-(b - a) * .45, 0, (b - a) * .45) for d in (.022, D * .6, D))
            if b - a < .075 or not ok(.034): continue
            if far and q < .42 and ok(.07): lean(m, r, h, sd, r.choice(('tan', 'brown', 'tan', 'brown', 'tan', 'orange'))); n += 1; break
            if far and q < .74 and ok(.12): yard(m, r, h, sd); n1 += 1; break
            if sd == 'S' and h.size and h.z1 - h.zg > .09 and (q > .74 or q < .5) and n2 < 6: stair(m, h, sd, r); n2 += 1; break
    for u, v, a, L, h, t in ((-.97, -.02, -1.4, .20, .06, 0), (-.84, -.60, -.3, .22, .065, 1.9), (-.34, -.95, .1, .22, .055, 0), (.20, -.92, .0, .20, .05, 1.4), (.60, -.80, .5, .20, .06, 0), (.93, -.38, 1.8, .24, .065, 0), (.99, .06, 1.5, .16, .045, 0), (.74, .60, .1, .16, .045, 0), (-.72, .62, .9, .22, .06, -1.5), (-.93, .30, 1.2, .16, .05, 0), (.10, .93, .1, .22, .055, 0)):
        if T.top(u, v) is None: ruin(m, r, u, v, a, L, h, t)
    build.info = f'房 {len(T.hs)} 大中小 {[sum(getattr(h, "size", -1) == q for h in T.hs) for q in (2, 1, 0)]} 披棚 {n} 院 {n1} 台阶 {n2}'

if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print('面', sum(len(f) for _, f in m.d.values()), '用时 %.2f' % (time.time() - t), '最高 %.3f' % max(p[2] for v, _ in m.d.values() for p in v), '没列', set(m.d) - set(MAT), '没用', set(MAT) - set(m.d), build.info)

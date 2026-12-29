"""北方城镇：冬灵山脉脚下的老镇，配城，不标名字。照 Avg_ac11_2（木架陡屋顶夹着一条正街，远处一根细长尖塔，左边圆顶教堂和带小圆顶的钟楼）和 Avg_bg_bg_ltstreet1（尖塔脚下一圈小尖塔、长身子教堂、带烟囱的石头公寓）。
半径 1 约 226 像素，3 像素约 0.013。太阳在北偏东 20 度、高 8 度：屋脊南北向的陡屋顶，东坡吃得到光；南边的房子一排比一排略高，屋顶才不会全埋在前一排的影子里。"""
from citykit import *
MAT = {'soil': ('#3c3336', .95, 0), 'soil2': ('#4b4043', .95, 0), 'street': ('#75696a', .42, 0), 'plaza': ('#7b6f70', .42, 0),
       'wall': ('#7d706a', .85, 0), 'wall2': ('#5e5250', .85, 0), 'plaster': ('#94867c', .85, 0), 'stone': ('#6d6468', .85, 0), 'stone2': ('#857b7e', .8, 0), 'log': ('#4d3f3a', .9, 0),
       'beam': ('#2e2422', .9, 0), 'dark': ('#231d22', .9, 0), 'roofa': ('#4a4148', .8, 0), 'roofb': ('#5a4a4a', .8, 0), 'roofc': ('#3f3a44', .8, 0), 'roofd': ('#645758', .8, 0), 'roofr': ('#62332e', .85, 0), 'slate': ('#5b5866', .7, 0),
       'spire': ('#6f6a78', .65, 0), 'rib': ('#8f899a', .6, 0), 'church': ('#7a7079', .8, 0), 'trim': ('#a0959b', .7, 0), 'snow': ('#cfc9d6', .8, 0),
       'treea': ('#5a342e', .95, 0), 'treeb': ('#42262a', .95, 0), 'fir': ('#2d2a30', .95, 0), 'glow': ('#e0a24e', .7, 2.3), 'glow2': ('#d98a3c', .7, 1.5)}
G = .03                                                                                          # 镇子的地面：底盘只露一点边
ROOF = ('roofa', 'roofa', 'roofb', 'roofb', 'roofc')

# ---------- 街 ----------
MAIN = [(.03, -1.0), (-.012, -.82), (-.03, -.62), (-.005, -.42), (.022, -.27), (.012, -.12)]
LANES = [([(-.04, -.71), (-.34, -.715), (-.58, -.655), (-.69, -.605)], .058), ([(.02, -.70), (.34, -.665), (.58, -.595), (.73, -.525)], .058),
         ([(-.01, -.40), (-.38, -.405), (-.66, -.345), (-.84, -.28)], .062), ([(.01, -.39), (.38, -.350), (.68, -.265), (.88, -.18)], .062),
         ([(-.08, -.09), (-.42, -.085), (-.66, -.035), (-.88, .04)], .058), ([(.12, -.07), (.46, -.020), (.70, .045), (.87, .115)], .058),
         ([(-.72, .35), (-.36, .40), (0, .455), (.36, .43), (.70, .40)], .055), ([(-.40, -.74), (-.41, -.40), (-.44, -.07), (-.42, .40)], .044), ([(.36, -.67), (.40, -.33), (.47, 0), (.46, .43)], .044)]
PLAZA = [(-.17, -.155), (-.06, -.205), (.12, -.20), (.235, -.14), (.25, -.03), (.16, .03), (-.17, .0), (-.215, -.07)]
MARKET = [(-.275, -.70), (-.02, -.70), (-.03, -.935), (-.265, -.925), (-.270, -.79), (-.275, -.775)]                 # 镇口的小集市
OUT = [(-.50, -.80), (-.42, -.82), (-.40, -.95), (-.06, -.97), (-.05, -1.03), (.12, -1.03), (.13, -.95), (.33, -.93), (.35, -.82), (.55, -.79), (.65, -.70), (.80, -.58), (.77, -.38), (.92, -.29), (.90, -.06), (.86, .02), (.93, .19), (.90, .42), (.73, .44), (.69, .61), (.46, .65), (.42, .58), (.20, .60), (.16, .74), (-.16, .72), (-.20, .58), (-.50, .60), (-.54, .50), (-.78, .46), (-.80, .28), (-.70, .20), (-.90, .13), (-.94, -.08), (-.80, -.16), (-.86, -.36), (-.71, -.45), (-.75, -.60), (-.64, -.72)]
REG = [(x * 1.10 + .015 * math.sin(i * 2.3), y * 1.07) for i, (x, y) in enumerate(OUT)]                  # 底盘外面一圈还能零星放几间，直接站在野地上

def dseg(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))); return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)
dline = lambda p, L: min(dseg(p, a, b) for a, b in zip(L, L[1:]))
def ribbon(m, k, L, w, z, w1=None):
    """弯街：一段段接起来，拐角补一个小圆片"""
    n = len(L); w1 = w1 or w
    for i, (p, q) in enumerate(zip(L, L[1:])):
        a, b = w + (w1 - w) * i / (n - 1), w + (w1 - w) * (i + 1) / (n - 1); dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy); nx, ny = -dy / l / 2, dx / l / 2
        m.prism(k, [(p[0] - nx * a, p[1] - ny * a), (q[0] - nx * b, q[1] - ny * b), (q[0] + nx * b, q[1] + ny * b), (p[0] + nx * a, p[1] + ny * a)], z - .02, z)
        i and m.prism(k, poly(10, a / 2, 0, *p), z - .02, z)
def walk(L, step=.004):
    """沿街一小步一小步走：里程、点、朝向"""
    s = 0
    for p, q in zip(L, L[1:]):
        l = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(l / step)); a = math.atan2(q[1] - p[1], q[0] - p[0])
        for i in range(n): yield s + l * i / n, (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n), a
        s += l

# ---------- 占地 ----------
def rect(x, y, w, d, a): c, s = math.cos(a), math.sin(a); return [(x + c * i * w / 2 - s * j * d / 2, y + s * i * w / 2 + c * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def hit(A, B):
    for P in (A, B):
        for i in range(len(P)):
            (x, y), (u, v) = P[i], P[(i + 1) % len(P)]; n = (v - y, x - u); f = [p[0] * n[0] + p[1] * n[1] for p in A]; g = [p[0] * n[0] + p[1] * n[1] for p in B]
            if max(f) <= min(g) + 1e-9 or max(g) <= min(f) + 1e-9: return False
    return True

# ---------- 房子 ----------
class At:
    """局部坐标：-Y 是正面（山墙朝街那面）"""
    def __init__(s, m, x, y, z, a): s.m, s.x, s.y, s.z, s.a, s.c, s.n = m, x, y, z, a, math.cos(a), math.sin(a)
    def P(s, X, Y, Z): return (s.x + s.c * X - s.n * Y, s.y + s.n * X + s.c * Y, s.z + Z)
    def add(s, k, v, f): s.m.add(k, [s.P(*q) for q in v], f)
    def box(s, k, X, Y, Z, w, d, h, a=0, taper=1.0): x, y, z = s.P(X, Y, Z); s.m.box(k, x, y, z, w, d, h, s.a + a, taper)
    def extr(s, k, prof, y0, y1):
        """X-Z 平面里的轮廓（正面看逆时针）沿 Y 拉长"""
        n = len(prof); s.add(k, [(X, y0, Z) for X, Z in prof] + [(X, y1, Z) for X, Z in prof], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)])
    def bar(s, k, f, p, q, w, t=.004):
        """贴在一面墙上的木条：f 把墙面坐标 (u, z) 变成局部坐标，o 是离墙多远"""
        du, dz = q[0] - p[0], q[1] - p[1]; l = math.hypot(du, dz) or 1; nu, nz = -dz / l * w / 2, du / l * w / 2; c = [(p[0] - nu, p[1] - nz), (q[0] - nu, q[1] - nz), (q[0] + nu, q[1] + nz), (p[0] + nu, p[1] + nz)]
        s.add(k, [f(u, z, t) for u, z in c] + [f(u, z, 0) for u, z in c], [(0, 1, 2, 3), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)])
    def pane(s, k, f, u, z, w, h, t=.003): s.add(k, [f(u - w / 2, z, t), f(u + w / 2, z, t), f(u + w / 2, z + h, t), f(u - w / 2, z + h, t)], [(0, 1, 2, 3)])

def prof(W, h, rh, e, t=0):
    """带小飞檐的陡坡：上段陡，檐口缓一点往外撇"""
    return [(W / 2 + e, h - e * .75 + t), (W * .40, h + rh * .235 + t), (0, h + rh + t * 1.6), (-W * .40, h + rh * .235 + t), (-W / 2 - e, h - e * .75 + t)]

def house(m, r, x, y, a, w, d, h, rh, wk, rk, timber=0, lit=0, chim=1, dorm=0, snow=.8, jet=0, hide=0):
    """一间房：w 山墙宽，d 进深，h 墙高，rh 屋顶高；屋脊沿局部 Y。lit 是朝南那面亮几扇窗"""
    o = At(m, x, y, G, a); W, D = w / 2, d / 2; e = .010 if w > .075 else .007
    if jet: o.box(wk, 0, 0, -.3, w - .016, d - .016, h * .5 + .3); z0 = h * .48                       # 上层挑出来
    else: z0 = -.3
    o.extr(wk, [(-W, z0), (W, z0), (W, h), (0, h + rh * .97), (-W, h)], -D, D)
    A, B = prof(w, h, rh, e), prof(w, h, rh, e, .009); o.extr(rk, B + A[::-1], -D - .008, D + .008)
    faces = [(lambda u, z, t: (u, -D - t, z), -a_n(a, 0), w, True), (lambda u, z, t: (-u, D + t, z), -a_n(a, 2), w, True), (lambda u, z, t: (W + t, u, z), -a_n(a, 1), d, False), (lambda u, z, t: (-W - t, -u, z), -a_n(a, 3), d, False)]
    f, _, L, gab = max(faces, key=lambda q: q[1]); b = .0115 if w > .085 else .009
    if gab:
        zc = h + rh * .36; uc = W * (1 - .36)
        if timber:
            o.bar('beam', f, (-W, h), (W, h), b); o.bar('beam', f, (-uc, zc), (uc, zc), b * .8)
            for s in (-1, 1): o.bar('beam', f, (s * (W - b / 2), z0 if z0 > 0 else 0), (s * (W - b / 2), h), b); o.bar('beam', f, (s * W * .30, h), (s * W * .30, zc), b * .8)
            if timber > 1:
                for s in (-1, 1): o.bar('beam', f, (s * W * .92, h * .52), (s * W * .36, h), b * .8)
                o.bar('beam', f, (0, zc), (0, h + rh * .86), b * .8)
        elif w > .085: o.bar('stone2' if wk != 'log' else 'beam', f, (-W, h), (W, h), .008, .003)
        ww, wh = (.0135, .024) if w > .085 else (.011, .017); n = 3 if w > .125 else 2 if w > .08 else 1; q = [(0, h + rh * .10, ww, wh)] + [((i - (n - 1) / 2) * w * .30, h * .50, ww, wh) for i in range(n)] + ([((i - (n - 1) / 2) * w * .30, h * .12, ww, wh) for i in range(n)] if h > .085 else [])
    else:
        if timber:
            for i in range(max(2, int(L / .032)) + 1): u = -L / 2 + b / 2 + (L - b) * i / max(2, int(L / .032)); o.bar('beam', f, (u, 0), (u, h - .004), b * .8)
            o.bar('beam', f, (-L / 2, h * .5), (L / 2, h * .5), b * .7)
        n = max(2, int(L / .036)); q = [((i - (n - 1) / 2) * L / n, h * .52, .012, .020) for i in range(n)] + ([((i - (n - 1) / 2) * L / n, h * .1, .012, .020) for i in range(n)] if h > .085 else [])
    see = [i for i, v in enumerate(q) if v[1] + v[3] * .4 > hide]; on = set(r.sample(see, min(lit, len(see))))
    for i, (u, z, a1, b1) in enumerate(q): (i in on or r.random() < .75) and o.pane(('glow' if r.random() < .75 else 'glow2') if i in on else 'dark', f, u, z, a1, b1, .0045)
    sl = lambda X: h + rh * (1 - abs(X) / W * (.765 / .80)) + .0125                                         # 屋面在 X 处多高
    if w > .06 and wk != 'log' and rk != 'roofr':                                                                                   # 旧屋面：一道道深浅不一的补瓦，顺着坡往下淌
        for sd in (-1, 1):
            Y = -D + r.uniform(0, .02)
            while Y < D - .012:
                v = min(r.uniform(.012, .030), D - Y); x0, x1 = W * r.uniform(.04, .22), W * r.uniform(.68, .79); k = r.choice([q for q in ROOF if q != rk] * 2 + ['roofd']); o.add(k, [(sd * x0, Y, sl(x0) - .0015), (sd * x1, Y, sl(x1) - .0015), (sd * x1, Y + v, sl(x1) - .0015), (sd * x0, Y + v, sl(x0) - .0015)], [(0, 1, 2, 3) if sd > 0 else (3, 2, 1, 0)]); Y += v + r.uniform(.012, .045)
    if r.random() < snow:                                                                         # 屋脊两边窄窄一条薄雪，断断续续
        for k in range(1 if d < .1 else 2):
            y0 = -D - .008 + (d + .016) * k / (1 if d < .1 else 2); y1 = y0 + (d + .016) / (1 if d < .1 else 2) * r.uniform(.72, 1); s = r.uniform(.0075, .012) * (1 if w > .085 else .75) * .85; o.extr('snow', [(s, sl(s) - .001), (s, sl(s) + .003), (0, sl(0) + .006), (-s, sl(s) + .003), (-s, sl(s) - .001)], y0, y1)
    for i in range(chim): X, Y = r.choice((-1, 1)) * w * r.uniform(.14, .2), (r.uniform(-.36, -.1) if i else r.uniform(.05, .36)) * d; c = .017 if w > .085 else .013; o.box('stone', X, Y, h + rh * .5, c, c * 1.1, rh * .5 + r.uniform(.022, .036)); o.box('snow' if r.random() < .5 else 'stone2', X, Y, h + rh + .024, c * 1.25, c * 1.3, .005)
    for i in range(dorm):                                                                         # 老虎窗：从坡面上探出来的小山墙
        sd = 1 if r.random() < .5 else -1; Y = (i - (dorm - 1) / 2) * d * .42
        if not gab: sd = 1 if (faces[2][1] > faces[3][1]) else -1
        X = sd * W * .56; z = sl(X) - .006; u, v = .0125, .026; pr = [(u, z - .02), (u, z + .012), (0, z + .030), (-u, z + .012), (-u, z - .02)]; q0 = lambda yy, zz, xx: (xx, Y + yy, zz)
        x0, x1 = X + sd * .012, X - sd * .035; V = [q0(p, zz, x0) for p, zz in pr] + [q0(p, zz, x1) for p, zz in pr]; F = [tuple(range(5)), (0, 1, 6, 5), (3, 4, 9, 8)]; o.add(wk, V, F if sd < 0 else [t[::-1] for t in F])
        pr2 = [(u + .005, z + .009), (0, z + .037), (-u - .005, z + .009)]; V = [q0(p, zz, x0 + sd * .005) for p, zz in pr2] + [q0(p, zz, x1) for p, zz in pr2]; o.add(rk, V, [(0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 1)])
        if not gab: o.pane('glow' if r.random() < .3 * (lit > 0) else 'dark', (lambda uu, zz, t: (x0 + sd * .002, Y + uu, zz)), 0, z - .008, .013, .018)
def a_n(a, i):
    """四面墙的外法线朝北分量：0 前 1 右 2 后 3 左"""
    return (-math.cos(a), math.sin(a), math.cos(a), -math.sin(a))[i]

# ---------- 教堂 ----------
def cone(m, k, n, r0, r1, z0, z1, x, y, a=None): m.prism(k, poly(n, r0, math.pi / n if a is None else a, x, y), G + z0, G + z1, r1 / r0)
def pinn(m, x, y, z, w, h, t, a=0, k='church', c='rib'):
    """小尖塔：方身、一道檐、长尖顶"""
    m.box(k, x, y, G + z, w, w, h, a); m.box('trim', x, y, G + z + h, w * 1.3, w * 1.3, .006, a); m.box(c, x, y, G + z + h + .006, w * 1.12, w * 1.12, t, a, .04)
def tower(m, x, y, a):
    """主尖塔：方身，四角小尖塔，八角长尖锥占一半以上"""
    o = At(m, x, y, G, a); w = .118; H = .47
    o.box('church', 0, 0, -.03, w, w, H + .03)
    for i in (-1, 1):
        for j in (-1, 1): o.box('church', i * w * .5, j * w * .5, -.03, .030, .030, .40, 0); o.box('trim', i * w * .5, j * w * .5, .37, .034, .034, .006); X, Y, _ = o.P(i * w * .47, j * w * .47, 0); pinn(m, X, Y, .376, .025, H - .33, .155, a)
    for z in (.15, .30, .455): o.box('trim', 0, 0, z, w + .010, w + .010, .008)
    f = lambda u, z, t: (u, -w / 2 - t, z)
    for u in (-.022, .022): o.pane('dark', f, u, .325, .017, .10, .002); o.pane('dark', f, u, .185, .015, .085, .002)
    o.pane('glow2', f, .022, .20, .010, .030, .003)
    for i in (-1, 1):                                                                             # 角上的扶壁一级级收进去
        for j in (-1, 1): o.box('stone2', i * (w * .5 + .016), j * (w * .5 + .010), -.03, .024, .024, .24); o.box('trim', i * (w * .5 + .016), j * (w * .5 + .010), .21, .028, .028, .006)
    q = At(m, *o.P(0, -w / 2 - .012, 0)[:2], G, a); q.extr('church', [(-.036, -.03), (.036, -.03), (.036, .062), (0, .118), (-.036, .062)], -.014, .02); q.extr('slate', [(.042, .056), (.042, .063), (0, .130), (-.042, .063), (-.042, .056), (0, .121)], -.018, .014); g = lambda u, z, tt: (u, -.0145 - tt, z); q.pane('dark', g, 0, 0, .036, .058, .002); q.pane('glow2', g, 0, 0, .014, .040, .003)      # 大门
    o.box('trim', 0, 0, H, w * .98, w * .98, .012); R = .066; zs = H + .012; A = a + math.pi / 8
    cone(m, 'church', 8, R * .96, R * .94, zs, zs + .055, x, y, A); cone(m, 'trim', 8, R * 1.10, R * 1.06, zs + .055, zs + .064, x, y, A)
    top = 1.35 - G; z1 = zs + .064; cone(m, 'spire', 8, R * 1.06, R * .84, z1, z1 + .09, x, y, A); cone(m, 'spire', 8, R * .84, .004, z1 + .09, top, x, y, A)
    for i in range(8):                                                                            # 八条棱，亮边靠它
        t = A + i * math.pi / 4; c, s = math.cos(t), math.sin(t); P = lambda q, z: (x + c * q, y + s * q, G + z); w0 = .0055
        for (q0, h0), (q1, h1) in (((R * 1.06, z1), (R * .84, z1 + .09)), ((R * .84, z1 + .09), (.004, top))):
            u = lambda q, h, j, g: (x + c * (q + g) - s * j, y + s * (q + g) + c * j, G + h); V = [u(q0, h0, -w0, 0), u(q0, h0, 0, w0), u(q0, h0, w0, 0), u(q1, h1, -w0 * .4, 0), u(q1, h1, 0, w0 * .5), u(q1, h1, w0 * .4, 0)]; m.add('rib', V, [(0, 1, 4, 3), (1, 2, 5, 4)])
    for i in range(4):                                                                            # 尖锥脚下四个小老虎窗
        t = a + i * math.pi / 2 - math.pi / 2; c, s = math.cos(t), math.sin(t); q = At(m, x + c * R * .86, y + s * R * .86, G + z1, t + math.pi / 2); q.box('church', 0, 0, -.004, .026, .03, .040); q.extr('spire', [(.017, .036), (0, .086), (-.017, .036)], -.019, .02); q.pane('dark', lambda u, z, tt: (u, -.0155 - tt, z), 0, .006, .012, .028)
    m.box('rib', x, y, G + top - .03, .009, .009, .03, 0, .3)
def dome(m, k, x, y, z, R, n=14, h=1.0, ribs=0):
    Z = [(math.cos(t), math.sin(t) * h) for t in (0, .28, .56, .84, 1.12, 1.36)]
    for (c0, s0), (c1, s1) in zip(Z, Z[1:]): cone(m, k, n, R * c0, R * c1, z + R * s0, z + R * s1, x, y)
    for i in range(ribs):
        t = i * 2 * math.pi / ribs + .2; c, s = math.cos(t), math.sin(t)
        for (c0, s0), (c1, s1) in zip(Z, Z[1:]): m.beam('rib', (x + c * R * c0, y + s * R * c0, G + z + R * s0 - .003), (x + c * R * c1, y + s * R * c1, G + z + R * s1 - .003), .008, .008)
def rotunda(m, x, y):
    """圆顶礼拜堂：圆鼓身一圈壁柱长窗，半圆顶，顶上小亭子"""
    R = .112; m.prism('church', poly(20, R, 0, x, y), 0, G + .125); m.prism('trim', poly(20, R * 1.07, 0, x, y), G + .125, G + .134); m.prism('church', poly(20, R * .93, 0, x, y), G + .134, G + .165); m.prism('trim', poly(20, R * .99, 0, x, y), G + .165, G + .172)
    for i in range(20):
        t = i * math.pi / 10; m.box('stone2', x + R * math.cos(t), y + R * math.sin(t), G, .012, .012, .125, t)
        if math.sin(t + math.pi / 20) < -.1: u = t + math.pi / 20; m.box('glow2' if i in (12, 15) else 'dark', x + R * .985 * math.cos(u), y + R * .985 * math.sin(u), G + .038, .006, .014, .052, u)
    dome(m, 'slate', x, y, .172, R * .93, 20, .98, 10); z = .172 + R * .90; cone(m, 'trim', 8, .024, .022, z - .008, z + .004, x, y); cone(m, 'church', 8, .015, .015, z + .004, z + .034, x, y); cone(m, 'slate', 8, .020, .003, z + .034, z + .066, x, y); m.box('rib', x, y, G + z + .06, .006, .006, .03, 0, .4)
def belfry(m, x, y, a):
    """细钟楼：方身，镂空的钟室，上面收一圈再顶一个小圆顶"""
    o = At(m, x, y, G, a); w = .072; o.box('church', 0, 0, -.03, w, w, .30)
    for z in (.12, .265): o.box('trim', 0, 0, z, w + .012, w + .012, .008)
    f = lambda u, z, t: (u, -w / 2 - t, z); o.pane('dark', f, 0, .15, .016, .08, .002); o.pane('glow2', f, 0, .05, .013, .034, .002)
    for i in (-1, 1):
        for j in (-1, 1): o.box('church', i * .026, j * .026, .273, .017, .017, .085)
        o.box('church', i * .034, 0, .273, .006, .014, .085)
    o.box('dark', 0, 0, .273, .03, .03, .083); o.box('trim', 0, 0, .356, w + .010, w + .010, .009)
    for i in (-1, 1):
        for j in (-1, 1): X, Y, _ = o.P(i * .031, j * .031, 0); m.box('rib', X, Y, G + .365, .013, .013, .045, a, .15)
    cone(m, 'church', 8, .027, .026, .365, .405, x, y, a); cone(m, 'trim', 8, .032, .031, .405, .411, x, y, a); dome(m, 'slate', x, y, .411, .030, 10, 1.25, 0); cone(m, 'trim', 6, .009, .008, .445, .463, x, y); m.box('rib', x, y, G + .463, .008, .008, .05, 0, .2)
def nave(m, r, x, y, a, w, d, h, rh):
    """教堂长身子：(x,y) 是南山墙的中点，屋脊往北伸；山墙上圆窗和三扇长窗，两边扶壁"""
    cx, cy = x - math.sin(a) * d / 2, y + math.cos(a) * d / 2; o = At(m, cx, cy, G, a); W, D = w / 2, d / 2
    for s in (-1, 1): o.box('church', s * (W + .022), .01, -.03, .05, d - .03, h * .50 + .03); o.extr('slate', sorted_ccw([(s * (W + .052), h * .48), (s * (W + .050), h * .48 + .010), (s * W, h * .78), (s * W, h * .48)]), -D + .02, D - .004)      # 侧廊
    o.extr('church', [(-W, -.03), (W, -.03), (W, h), (0, h + rh), (-W, h)], -D, D); A, B = prof(w, h, rh, .012), prof(w, h, rh, .012, .010); o.extr('slate', B + A[::-1], -D + .010, D + .006)
    f = lambda u, z, t: (u, -D - t, z); pts = [(.030 * math.cos(i * math.pi / 6), h + rh * .16 + .030 * math.sin(i * math.pi / 6)) for i in range(12)]
    o.add('trim', [f(u * 1.28, h + rh * .16 + (z - h - rh * .16) * 1.28, .003) for u, z in pts], [tuple(range(12))]); o.add('glow2', [f(u, z, .005) for u, z in pts], [tuple(range(12))])
    for i in range(6): t = i * math.pi / 6; o.bar('beam', f, (-.03 * math.cos(t), h + rh * .16 - .03 * math.sin(t)), (.03 * math.cos(t), h + rh * .16 + .03 * math.sin(t)), .004, .007)
    for i in (-1, 0, 1): o.pane('dark' if i else 'glow2', f, i * w * .27, h * .24, .015, h * .46, .003)
    o.bar('trim', f, (-W, h * .80), (W, h * .80), .008, .006); o.bar('trim', f, (-W, h), (0, h + rh * 1.0), .012, .008); o.bar('trim', f, (0, h + rh * 1.0), (W, h), .012, .008)
    for s in (-1, 1): X, Y, _ = o.P(s * W, -D + .008, 0); pinn(m, X, Y, -.03, .024, h + .055, .085, a)
    n = 6
    for i in range(1, n + 1):                                                                    # 飞扶壁：外面一根墩子，斜撑搭到高墙上
        Y = -D + d * i / (n + .4)
        for s in (-1, 1): o.box('stone2', s * (W + .054), Y, -.03, .018, .016, h * .70 + .03); X0, Y0, Z0 = o.P(s * (W + .054), Y, h * .60); X1, Y1, Z1 = o.P(s * W, Y, h * .92); m.beam('trim', (X0, Y0, Z0), (X1, Y1, Z1), .010, .010); X, Y2, _ = o.P(s * (W + .054), Y, 0); m.box('rib', X, Y2, G + h * .70, .017, .017, .036, a, .1)
    for k in range(3): s = .012; y0 = -D + .012 + (d - .02) * k / 3; sl = lambda X: h + rh * (1 - abs(X) / W * .956) + .014; o.extr('snow', [(s, sl(s) - .002), (s, sl(s) + .003), (0, sl(0) + .006), (-s, sl(s) + .003), (-s, sl(s) - .002)], y0, y0 + (d - .02) / 3 * r.uniform(.8, 1))
    X, Y, _ = o.P(0, D * .42, 0); m.box('slate', X, Y, G + h + rh - .01, .022, .022, .04, a); m.box('spire', X, Y, G + h + rh + .03, .028, .028, .10, a, .05)
def sorted_ccw(P): return P if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) > 0 else P[::-1]
def keep(m, x, y, a):
    """圆顶和尖塔中间那座方楼：四坡顶，六扇亮窗（Avg_ac11_2 里看得很清楚）"""
    o = At(m, x, y, G, a); o.box('church', 0, 0, -.03, .098, .10, .335); o.box('trim', 0, 0, .305, .108, .11, .007); o.add('slate', [(-.058, -.060, .311), (.058, -.060, .311), (.058, .060, .311), (-.058, .060, .311), (-.018, 0, .405), (.018, 0, .405)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)]); f = lambda u, z, t: (u, -.05 - t, z)
    for i in (-1, 0, 1):
        for j in (0, 1): o.pane('glow' if (i, j) != (1, 0) else 'dark', f, i * .025, .235 + j * .033, .013, .022, .002)

# ---------- 几栋特别的 ----------
def guild(m, r, x, y, a):
    """正街尽头西边的行会大屋：山墙上一排通高的亮长窗、一个圆窗，两角和山尖都有小尖塔（Avg_ac11_2 左边那栋）"""
    w, d, h, rh = .165, .20, .135, .135; o = At(m, x, y, G, a); W, D = w / 2, d / 2; o.extr('wall2', [(-W, -.03), (W, -.03), (W, h), (0, h + rh), (-W, h)], -D, D); A, B = prof(w, h, rh, .010), prof(w, h, rh, .010, .009); o.extr('roofc', B + A[::-1], -D + .008, D + .008); f = lambda u, z, t: (u, -D - t, z)
    for i in range(5): o.pane(('glow2', 'glow', 'glow2', 'dark', 'glow2')[i], f, (i - 2) * .0275, h * .44, .0125, h * .50, .004)
    for i in range(6): o.bar('stone', f, ((i - 2.5) * .0275, 0), ((i - 2.5) * .0275, h * 1.02), .0095, .008)
    for z in (h * .36, h * 1.02): o.bar('stone2', f, (-W, z), (W, z), .008, .009)
    pts = [(.024 * math.cos(i * math.pi / 5), h + rh * .30 + .024 * math.sin(i * math.pi / 5)) for i in range(10)]; o.add('stone2', [f(u * 1.3, h + rh * .3 + (z - h - rh * .3) * 1.3, .003) for u, z in pts], [tuple(range(10))]); o.add('dark', [f(u, z, .005) for u, z in pts], [tuple(range(10))])
    o.bar('stone2', f, (-W, h), (0, h + rh), .012, .009); o.bar('stone2', f, (0, h + rh), (W, h), .012, .009)
    for X, z, hh in ((-W, -.03, h + .06), (W, -.03, h + .06), (0, h + rh - .03, .045)): u, v, _ = o.P(X, -D, 0); pinn(m, u, v, z, .021, hh, .075, a, 'wall2', 'stone2')
    sl = lambda X: h + rh * (1 - abs(X) / W * .956) + .013; s = .011; o.extr('snow', [(s, sl(s) - .002), (s, sl(s) + .003), (0, sl(0) + .006), (-s, sl(s) + .003), (-s, sl(s) - .002)], -D + .03, D * .8)
def tenement(m, r, x, y, a, w, d, h, n, lit, hide=0):
    """石头老公寓：四层，朝街一排阶梯山墙，墙顶立着粗烟囱（Avg_bg_bg_ltstreet1 左边那栋）"""
    o = At(m, x, y, G, a); o.box('stone', 0, 0, -.03, w, d, h + .03); b = w / n; f = lambda u, z, t: (u, -d / 2 - t, z); rh = b * .62
    o.extr('stone', [(-.0, 0)] and [(-w / 2, h), (w / 2, h), (w / 2, h + .001), (-w / 2, h + .001)], -d / 2, d / 2)
    for i in range(n):
        u = (i - (n - 1) / 2) * b; q = At(m, *o.P(u, 0, 0)[:2], G, a); q.extr('stone', [(-b / 2, h - .002), (b / 2, h - .002), (0, h + rh)], -d / 2, d / 2); A, B = prof(b, h, rh, .004), prof(b, h, rh, .004, .008); q.extr('roofb', B + A[::-1], -d / 2 + .010, d / 2 + .006)
        for s in (-1, 1): q.bar('stone2', f, (s * b / 2, h), (0, h + rh), .012, .006)
        q.box('stone', 0, -d / 2 + .014, h + rh * .6, .024, .020, rh * .4 + .032); q.box('stone2', 0, -d / 2 + .014, h + rh + .032, .029, .025, .006); q.pane('dark', f, 0, h + .008, .013, .020, .004)
        sl = lambda X: h + rh * (1 - abs(X) / (b / 2) * .956) + .012; s = .009; q.extr('snow', [(s, sl(s) - .002), (s, sl(s) + .003), (0, sl(0) + .005), (-s, sl(s) + .003), (-s, sl(s) - .002)], -d / 2 + .03, d / 2)
    c = n * 2; F = 4 if h > .13 else 3; L = [(i, j) for i in range(c) for j in range(F)]; see = [k for k, (i, j) in enumerate(L) if .012 + j * (h - .012) / F > hide]; on = set(r.sample(see, min(lit, len(see))))
    for k, (i, j) in enumerate(L): o.pane('glow' if k in on else 'dark', f, (i - (c - 1) / 2) * w / c, .012 + j * (h - .012) / F, .0135, .021, .003)
    for j in range(1, F): o.bar('stone2', f, (-w / 2, .006 + j * (h - .012) / F), (w / 2, .006 + j * (h - .012) / F), .005, .004)
def turret(m, x, y, h, t, R=.024):
    """街角的小尖顶"""
    m.prism('stone', poly(8, R, .39, x, y), 0, G + h); m.prism('stone2', poly(8, R * 1.2, .39, x, y), G + h, G + h + .007); m.prism('roofr' if x < 0 else 'slate', poly(8, R * 1.15, .39, x, y), G + h + .007, G + h + t, .05); m.box('dark', x, y - R * .93, G + h * .62, .012, .006, .026)

# ---------- 镇子边上 ----------
def tree(m, r, x, y, s, k):
    """一棵树：两截瘦尖的树冠，和主笔地形上的林子一个样"""
    a = r.uniform(0, 1); h = s * r.uniform(2.4, 3.4); m.prism(k, poly(6, s, a, x, y), -.12, h * .16, 1); m.prism(k, poly(6, s, a, x, y), h * .16, h * .58, .42); m.prism(k, poly(6, s * .66, a + .5, x, y), h * .50, h, .05)
def fence(m, L, h=-.010):
    for p, q in zip(L, L[1:]):
        l = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(l / .019)); a = math.atan2(q[1] - p[1], q[0] - p[0]); m.beam('log', (*p, .006), (*q, .006), .006, .007)
        for i in range(n + 1): m.box('log', p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, -.2, .0075, .0075, .2 + G + h, a)
def leanto(m, x, y, a, w, d, h0, h1, k='roofr'):
    """披屋、货摊：一面斜坡顶，檐下一道暖光"""
    o = At(m, x, y, G, a); o.box('log', 0, d * .12, -.2, w * .94, d * .70, h0 * .9 + .2); o.add(k, [(-w / 2, -d / 2, h0), (w / 2, -d / 2, h0), (w / 2, d / 2, h1), (-w / 2, d / 2, h1), (-w / 2, -d / 2, h0 - .008), (w / 2, -d / 2, h0 - .008), (w / 2, d / 2, h1 - .008), (-w / 2, d / 2, h1 - .008)], [(0, 1, 2, 3), (1, 0, 4, 5), (2, 1, 5, 6), (0, 3, 7, 4), (3, 2, 6, 7)])
    for s in (-1, 1): o.box('beam', s * w * .46, -d * .42, -.2, .008, .008, h0 + .19)

def build(m):
    r = random.Random(41); used = []; todo = []; ok = lambda R: not any(hit(R, q[0]) for q in used); take = lambda R, h=0: used.append((R, h))
    m.prism('soil', OUT, -.3, G - .012); m.prism('soil2', [(x * .975, y * .975) for x, y in OUT], -.1, G - .004)
    for L, w in LANES: ribbon(m, 'street', L, w, G)
    ribbon(m, 'street', MAIN, .135, G + .001, .095); m.prism('plaza', PLAZA, -.1, G + .002); m.prism('plaza', MARKET, -.1, G + .002)
    # 教堂一组：从左到右是钟楼、圆顶、方楼、尖塔、长身子
    T, RO, BE, KE, NV = (.035, .085), (-.125, .085), (-.236, .165), (-.050, .20), (.172, .075)
    nave(m, r, *NV, .12, .150, .33, .155, .150); tower(m, *T, .04); rotunda(m, *RO); belfry(m, *BE, -.08); keep(m, *KE, .02)
    take(rect(NV[0] - math.sin(.12) * .165, NV[1] + math.cos(.12) * .165, .29, .36, .12), .3); take(rect(*T, .16, .16, .04), 1); take(rect(*RO, .24, .24, 0), .3); take(rect(*BE, .10, .10, 0), .5); take(rect(*KE, .12, .12, 0), .4); take(PLAZA); take(MARKET)
    m.box('stone2', .03, -.115, G, .045, .045, .010); m.box('stone', .03, -.115, G + .01, .018, .018, .05, 0, .7); m.box('trim', .03, -.115, G + .06, .012, .012, .022, 0, .3)      # 广场中间的小碑
    # 几栋特别的：行会大屋对着镇口的小集市，正脸没有东西挡
    guild(m, r, -.178, -.565, -.04); take(rect(-.178, -.565, .19, .225, -.04), .26); tenement(m, r, .212, -.500, .06, .185, .125, .155, 2, 5, .05); take(rect(.212, -.500, .195, .14, .06), .22); tenement(m, r, .330, -.135, .16, .19, .115, .125, 2, 3, .04); take(rect(.330, -.135, .20, .125, .16), .2); tenement(m, r, -.300, -.205, -.05, .16, .11, .115, 2, 2, .05); take(rect(-.300, -.205, .17, .12, -.05), .18)
    house(m, r, .158, -.812, .10, .138, .165, .112, .150, 'plaster', 'roofa', 2, 4, 1, 1, 1, True); take(rect(.158, -.812, .145, .18, .10), .27)                        # 右边：木架大屋，屋顶比墙高
    house(m, r, -.335, -.872, -.10, .112, .135, .104, .150, 'wall', 'roofc', 0, 3, 1, 0, 1, False); take(rect(-.335, -.872, .12, .15, -.10), .26); take(rect(-.17, -.86, .20, .26, 0))                      # 左边：木板墙的尖山墙
    leanto(m, .262, -.835, .10, .066, .105, .040, .072); take(rect(.262, -.835, .07, .11, .10), .08)
    for x, y, a, k in ((-.215, -.835, .0, 'roofb'), (-.120, -.870, .1, 'roofr'), (-.165, -.900, -.1, 'roofb')): leanto(m, x, y, a, .046, .038, .028, .038, k); m.box('glow', x, y - .012, G + .016, .012, .010, .008)
    for x, y, h, t in ((-.090, -.460, .13, .13), (.345, .225, .12, .12), (-.52, -.13, .11, .115), (.56, -.40, .11, .12)): turret(m, x, y, h, t); take(rect(x, y, .055, .055, 0), .2)
    street = [(L, w / 2) for L, w in LANES] + [(MAIN, .056)]
    def free(R):
        C = R + [((R[i][0] + R[(i + 1) % 4][0]) / 2, (R[i][1] + R[(i + 1) % 4][1]) / 2) for i in range(4)]; return all(inside(p, REG) for p in C) and all(dline(p, L) > w - .004 for L, w in street for p in C) and ok(R)
    def put(x, y, a, w, d, kind, R):
        """先记下来，等全镇占完地再盖：那时才知道哪面墙露得出来"""
        k = 1 + .10 * max(-1, min(1, -y / .7)); wk = r.choice(('plaster', 'plaster', 'wall', 'wall', 'wall2') if kind else ('wall', 'wall2', 'log', 'log')); tb = 0 if wk == 'log' else (2 if r.random() < (.8, .7)[kind == 1] else 0) if kind else (1 if r.random() < .3 else 0)
        h = {2: r.uniform(.076, .096), 1: r.uniform(.050, .066), 0: r.uniform(.030, .042)}[kind] * k; rh = min(w, .13) / 2 * math.tan(math.radians(r.uniform(55, 61))) * (1.05 if kind else 1); rk = 'roofr' if r.random() < .012 else r.choice(ROOF); take(R, h + rh); todo.append((x, y, a, w, d, h, rh, wk, rk, tb, kind))
    # 正街两边：一栋挨一栋，越往北街越窄，朝南的山墙和朝街的侧面都露出来
    W = list(walk(MAIN)); end = W[-1][0]
    for s in (-1, 1):
        t = .055 if s < 0 else .035
        while t < end - .14:
            _, p, a = min(W, key=lambda q: abs(q[0] - t)); half = .066 - .018 * t / end; nx, ny = math.sin(a) * s, -math.cos(a) * s; f, dp = r.uniform(.080, .108), r.uniform(.11, .150); ew = r.random() < .30; b = a - math.pi / 2 + s * .07; done = False
            for q in (1, .82, .66):
                F, D = f * q, dp * q; X, Y = p[0] + nx * (half + D / 2), p[1] + ny * (half + D / 2); R = rect(X, Y, D + .004, F + .004, b)
                if free(R): put(X, Y, b + (math.pi / 2 * s if ew else 0), F if ew else D * .95, D if ew else F, 2 if q > .7 else 1, R); t += F + .007; done = True; break
            if not done: t += .012
    # 横街：北侧的房子高一档，山墙朝街；南侧的矮一档，让后面露出来；背后再填小的。最南边那几排没有东西挡，正脸做足
    for n, (L, sw) in enumerate(LANES):
        W = list(walk(L)); end = W[-1][0]; vert = n >= 7
        for s, row in ((1, 0), (-1, 0), (1, 1), (-1, 1), (1, 2)):
            t = .02 + r.uniform(0, .02)
            while t < end:
                _, p, a = min(W, key=lambda q: abs(q[0] - t)); far = math.hypot(*p); front = n < 2 and s < 0 and row == 0; kind = 1 if (s > 0 and row == 0 and not vert and far < .84) or (front and r.random() < .8) else 0
                if kind and r.random() < .2 and far < .72: kind = 2
                w = {2: r.uniform(.105, .125), 1: r.uniform(.078, .102), 0: r.uniform(.052, .074)}[kind]; d = {2: .145, 1: r.uniform(.105, .13), 0: r.uniform(.066, .092)}[kind]; turn = r.random() < (.08 if row == 0 else .13); b = a + (0 if s > 0 else math.pi) + r.uniform(-.05, .05); done = False
                for q in (1, .8, .64):
                    w1, d1 = w * q, d * q; off = sw / 2 + .003 + d1 / 2 + (row * .108 + r.uniform(0, .012) if row else r.uniform(0, .006)); X, Y = p[0] - math.sin(a) * s * off, p[1] + math.cos(a) * s * off; R = rect(X, Y, w1 + .002, d1 + .003, b)
                    if free(R):
                        out = not inside((X, Y), OUT)
                        if r.random() > (.62 if out else .10 if row else .02): put(X, Y, b + (math.pi / 2 if turn else 0), d1 if turn else w1, w1 if turn else d1, 0 if (turn or w1 < .068) else kind, R)
                        t += w1 + r.choice((.003, .004, .006, .018)); done = True; break
                if not done: t += .010
    # 盖房子：先看正南面被前头的屋顶挡到多高，亮窗只点在露得出来的地方，正街两边多，别处零星
    for x, y, a, w, d, h, rh, wk, rk, tb, kind in todo:
        hide = 0
        for u in (-.25, 0, .25):
            X = x + u * w
            for i in range(1, 12): q = d * .5 * abs(math.cos(a)) + w * .5 * abs(math.sin(a)) + i * .022; Y = y - q; hide = max([hide] + [H - i * .022 * .95 for R, H in used if H and inside((X, Y), R)])
        if kind and hide < h + rh * .25 and r.random() < .72: tb = 2; wk = r.choice(('plaster', 'plaster', 'wall'))      # 露得出山墙的，多半是浅墙深木架
        near = dline((x, y), MAIN) < .24; big = 2 if hide < h * .3 else 1; lit = (big if near else 1) + (kind == 2 and near) if r.random() < (.62 if near and hide < h + rh * .3 else .13) else 0
        house(m, r, x, y, a, w, d, h, rh, wk, rk, tb, lit, 1 + (kind == 2 and r.random() < .5) if kind else (r.random() < .45), max(1, int(d / .055)) if abs(math.cos(a)) < .6 else (r.random() < .75) + (kind == 2) if kind else 0, .72 if kind else .55, kind == 2 and wk == 'plaster', hide)      # 屋脊横着的，朝南坡面大，开老虎窗破开
    # 路灯：正街一串，稀稀的
    for i, (t, s) in enumerate(((.07, 1), (.22, -1), (.36, 1), (.50, -1), (.63, 1), (.76, -1))):
        _, p, a = min(walk(MAIN), key=lambda q: abs(q[0] - t)); half = .050 - .012 * t; x, y = p[0] + math.sin(a) * s * half, p[1] - math.cos(a) * s * half; m.box('beam', x, y, G, .006, .006, .050); m.box('glow', x, y, G + .048, .011, .011, .013); m.box('beam', x, y, G + .061, .016, .016, .006, 0, .3)
    # 镇子外圈：木屋带一截栅栏，散进林子边
    for x, y, a, side in ((-1.00, .02, .5, -1), (.98, -.16, -.3, 1), (.98, .30, .3, 1), (-.84, .52, -.2, -1), (-.30, .70, .1, -1), (.34, .72, -.15, 1), (.86, -.50, .5, 1), (-.80, -.68, -.5, -1), (.50, -.90, .25, 1), (-.52, -.86, -.2, -1), (-.98, -.30, -.2, -1)):
        w, d = r.uniform(.064, .080), r.uniform(.08, .105); R = rect(x, y, w, d, a)
        if ok(R):
            house(m, r, x, y, a, w, d, .024, .072, 'log', r.choice(('roofb', 'roofc')), 0, 1 if r.random() < .25 else 0, 0, 0, .8); take(R, .1); o = At(m, x, y, 0, a); r.random() < .7 and fence(m, [o.P(side * X, Y, 0)[:2] for X, Y in ((w * .6, d * .5), (w * .6 + .060, d * .55), (w * .6 + .070, -d * .5), (w * .6 + .01, -d * .6))])
    # 树：一丛一丛咬进镇子边上的缺口，院子里零星几棵
    for x, y, n, sx, sy in ((-.68, -.82, 9, .10, .06), (.74, -.76, 9, .10, .06), (.88, .02, 6, .06, .05), (.98, .08, 5, .06, .06), (-.84, .22, 7, .07, .05), (-.96, -.20, 7, .06, .07), (-.32, .66, 6, .10, .04), (.32, .66, 6, .09, .04), (.84, .54, 7, .08, .07), (-.68, .58, 7, .10, .05), (-.02, .80, 7, .14, .04), (.42, -.90, 5, .05, .05), (.88, -.42, 5, .05, .06), (-.40, -.92, 5, .06, .05), (0, 0, 22, .6, .6)):
        for _ in range(n * 6):
            if n <= 0: break
            u, v = x + r.uniform(-1, 1) * sx, y + r.uniform(-1, 1) * sy; s = r.uniform(.015, .025)
            if math.hypot(u, v) > 1.12 or not ok(rect(u, v, s * 1.7, s * 1.7, 0)) or any(dline((u, v), L) < w + s for L, w in street): continue
            tree(m, r, u, v, s, r.choice(('treea', 'treea', 'treeb', 'treeb', 'fir'))); take(rect(u, v, s * 1.3, s * 1.3, 0)); n -= 1

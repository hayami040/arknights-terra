"""路德维格大学：红叶里的老大学。照官方图 references/near/leithanien/Avg_bg_44_g3_ludwigsuniv_outside.png 搭：中轴石板路、喷泉、台阶，迎面一座方身主塔（长尖锥带小齿），左后一根针塔，最左双塔教堂（平头、镂空长窗），右后平顶方楼，右边带山花圆窗的门楼，左边一段柱廊；断墙残拱长在红叶里。
整座校园顺时针转 10 度（TURN）：太阳在北偏东 20 度、高 8 度，这样每面东墙都朝我们侧过来一点，又还吃得到光，塔身右边就有一条亮边。下面的 u、v 都是转之前的校园坐标，u 往东，v 往北。"""
from citykit import *
MAT = {'stone': ('#968987', .8, .018), 'stonel': ('#ab9c93', .75, .018), 'stoned': ('#72666a', .85, .016), 'spire': ('#74686c', .8, .012), 'shade': ('#4d4347', .9, 0), 'rim': ('#c8b6a8', .7, .012), 'slot': ('#251c20', .9, 0),
       'slate': ('#534c57', .75, .020), 'slate2': ('#433c46', .8, .012), 'slate3': ('#625659', .8, .020), 'hull': ('#5f5254', .85, .014), 'hulld': ('#332a2e', .9, 0),
       'path': ('#aea098', .7, .028), 'path2': ('#9b8e86', .75, .025), 'lane': ('#6c605e', .85, .01), 'water': ('#726f86', .15, .045),
       'litter': ('#4f2e29', 1, .02), 'litter2': ('#3b2322', 1, .012), 'litter3': ('#6e3f34', 1, .024), 'leaf': ('#693c33', 1, .028), 'leafb': ('#854838', 1, .045), 'leafd': ('#4d2a24', 1, .012), 'hedge': ('#302b28', 1, 0), 'trunk': ('#241a19', 1, 0),
       'glow': ('#e0a868', .7, 1.7), 'glowd': ('#a4805d', .7, .7), 'lamp': ('#e0c49a', .7, 3.2)}      # 石头、板岩比清单给的提亮半档，再带一丁点自发光：上色以后南半边会沉成一团黑，这样影子里的墙和屋顶还分得开
TURN = math.radians(-10); Z = .07; T = .11                                                        # 板面高；大台阶上面的高
RIM = [(.34, -.98), (.86, -.62), (1.02, .22), (.70, .76), (.0, 1.0), (-.606, .803), (-1.03, -.048), (-.90, -.56), (-.32, -.97)]      # 西北那条长边对着首都的城墙
S, E_ = (0, -1), (1, 0)                                                                              # 看得见的只有南墙和东墙，细节只做这两面

# ---------- 工具 ----------
_h = random.Random(5); _T = [_h.random() for _ in range(4096)]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); q = lambda a, b: _T[(a * 73 + b * 179 + s * 911) & 4095]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v
def clip(P, a, b, c):
    """多边形留下 a*x+b*y<c 的一半"""
    o = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]; d, e = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if d <= 0: o.append(p)
        if d * e < 0: t = d / (d - e); o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return o
def inset(P, t):
    o = P; n = len(P)
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y); a, b = (Y - y) / l, -(X - x) / l; o = clip(o, a, b, a * x + b * y - t)
    return o
def edge_d(p, P=RIM):
    """离板边多远，里面是正的"""
    return min(((p[0] - x) * (y - Y) + (p[1] - y) * (X - x)) / math.hypot(X - x, Y - y) for (x, y), (X, Y) in ((P[i], P[(i + 1) % len(P)]) for i in range(len(P))))
def lan(m, k, x, y, z, w, h, n, tip=.3, e=.0015):
    """贴在墙上的尖头长窗，n 是墙的外法线"""
    tx, ty = -n[1] * w / 2, n[0] * w / 2; x += n[0] * e; y += n[1] * e; s = z + h * (1 - tip) if tip < 1 else z; s = max(s, z + h - w * 1.1); m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, s), (x, y, z + h), (x - tx, y - ty, s)], [(0, 1, 2, 3, 4)])
def disc(m, k, x, y, z, r, n, e=.002, N=14, r0=0):
    P = [(x + n[0] * e - n[1] * q * math.cos(a), y + n[1] * e + n[0] * q * math.cos(a), z + q * math.sin(a)) for q in ((r, r0) if r0 else (r,)) for a in [i * 2 * math.pi / N for i in range(N)]]; m.add(k, P, [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)] if r0 else [tuple(range(N))])
ARC = lambda u: math.sqrt(max(0, 4 - (1 + min(1, abs(u))) ** 2)) / math.sqrt(3)
def arcwall(m, k, p, q, z, h, t, ops, n=6, ruin=None):
    """一道墙，上面真的挖出尖拱洞。ops: (离 p 多远, 宽, 洞底, 拱脚, 拱尖)，高度都从 z 算起；ruin(s) 给出残墙的顶"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; nx, ny = -dy * t / 2, dx * t / 2; top = ruin or (lambda s: h)
    def piece(s0, s1, a0, a1, b0, b1, ends=(0, 0)):
        if max(b0 - a0, b1 - a1) < .001: return
        b0, b1 = max(a0, b0), max(a1, b1); v = [(p[0] + dx * s + i * nx, p[1] + dy * s + i * ny, z + g) for s, a, b in ((s0, a0, b0), (s1, a1, b1)) for g in (a, b) for i in (-1, 1)]; m.add(k, v, [(0, 4, 6, 2), (1, 3, 7, 5), (2, 6, 7, 3), (0, 1, 5, 4)] + ([(0, 2, 3, 1)] if ends[0] else []) + ([(4, 5, 7, 6)] if ends[1] else []))
    def solid(a, b):
        c = max(1, int((b - a) / .02)) if ruin else 1
        for i in range(c): s0, s1 = a + (b - a) * i / c, a + (b - a) * (i + 1) / c; piece(s0, s1, 0, 0, top(s0), top(s1), (i == 0, i == c - 1))
    e = 0
    for c, w, zb, zs, za in ops:
        solid(e, c - w / 2); e = c + w / 2
        for i in range(n): s0, s1 = c - w / 2 + w * i / n, c - w / 2 + w * (i + 1) / n; f = lambda s: zs + (za - zs) * ARC((s - c) * 2 / w); piece(s0, s1, f(s0), f(s1), top(s0), top(s1)); zb > 0 and piece(s0, s1, 0, 0, zb, zb)
    solid(e, L)
def openbox(m, k, x, y, z, w, d, h, t, nx, ny, frac=.60, zb=.0, za=.92):
    """四面都是镂空长窗的一段塔身，中间是空的，光能穿过去"""
    for (p, q, L, n) in (((x - w / 2, y - d / 2), (x + w / 2, y - d / 2), w, nx), ((x - w / 2, y + d / 2), (x + w / 2, y + d / 2), w, nx), ((x - w / 2, y - d / 2), (x - w / 2, y + d / 2), d, ny), ((x + w / 2, y - d / 2), (x + w / 2, y + d / 2), d, ny)):
        pad = L * .17; g = (L - 2 * pad) / n; arcwall(m, k, p, q, z, h, t, [(pad + g * (i + .5), g * frac, zb * h, h * za - g * frac * .9, h * za) for i in range(n)], 4)
def pinn(m, x, y, z, w, h, tip, k='stonel', teeth=True):
    """小尖塔：方柱、四面小山花、尖锥，锥边上几个小齿"""
    m.box(k, x, y, z, w, w, h); m.box(k, x, y, z + h - .004, w * 1.35, w * 1.35, .007); m.prism(k, poly(4, w * .68, math.pi / 4, x, y), z + h, z + h + tip, .06)
    if teeth:
        for t in (.22, .48): q = w * .52 * (1 - t); [m.box(k, x + i * q, y + j * q, z + h + tip * t, w * .34, w * .34, w * .4) for i in (-1, 1) for j in (-1, 1)]
def spire(m, x, y, z, r, h, k='spire', kt='stonel', n=8, step=.036, ts=.0125, slots=0, cross=True):
    """长尖锥：棱上一排小齿，下半截开细长的透光口，尖上一个十字"""
    a0 = math.pi / n; m.prism(k, poly(n, r, a0, x, y), z, z + h, .035); N = int(h / step)
    for i in range(n):
        a = a0 + i * 2 * math.pi / n; ca, sa = math.cos(a), math.sin(a); m.add(kt, [(x + ca * r * 1.02 - sa * .003, y + sa * r * 1.02 + ca * .003, z), (x + ca * r * 1.02 + sa * .003, y + sa * r * 1.02 - ca * .003, z), (x + ca * r * 1.07, y + sa * r * 1.07, z), (x, y, z + h)], [(0, 2, 3), (2, 1, 3)])
        for j in range(1, N):
            t = j / N; q = r * (1 - t * .965) + ts * .25; s = ts * (1 - .45 * t); front = sa < -.5; s *= .72 if front else 1; m.box('rim' if ca > .3 and not front else k if front else kt, x + ca * q, y + sa * q, z + h * t, s, s, s * .9, a, .5)
    f = math.cos(math.pi / n)
    for lv in range(slots):
        t = .035 + .115 * lv; q0, q1 = (r * f * (1 - (t + e) * .965) + .0015 for e in (0, .080)); w = r * .17 * (1 - t)
        for i in range(n):
            a = i * 2 * math.pi / n; ca, sa = math.cos(a), math.sin(a)
            if sa < .1: m.add('shade', [(x + ca * q0 - sa * e * w, y + sa * q0 + ca * e * w, z + h * t) for e in (-1, 1)] + [(x + ca * q1, y + sa * q1, z + h * (t + .080))], [(0, 1, 2)])
    for t in (.36, .64): q = r * (1 - t * .965) * 1.12; m.prism(kt, poly(n, q, a0, x, y), z + h * t, z + h * t + .007)
    if cross: m.box(kt, x, y, z + h - .02, .006, .006, .05); m.box(kt, x, y, z + h + .008, .017, .005, .005)
def gable(m, k, rk, x, y, z, w, d, h, rh, ns=False, o=.005):
    """双坡屋。ns=True 屋脊南北向。w 是东西宽，d 是南北深"""
    W, D, q = w / 2, d / 2, z + h; m.box(k, x, y, z, w, d, h); f = (lambda X, Y, Q: (x + Y, y + X, Q)) if ns else (lambda X, Y, Q: (x + X, y + Y, Q)); A, B = (D, W) if ns else (W, D)
    m.add(k, [f(s * A, t * B, q) for s in (-1, 1) for t in (-1, 1)] + [f(-A, 0, q + rh), f(A, 0, q + rh)], [(0, 1, 4), (2, 3, 5)]); e = o * rh / B; m.add(rk, [f(s * (A + o * .6), t * (B + o), q - e + .002) for s in (-1, 1) for t in (-1, 1)] + [f(-A - o * .6, 0, q + rh + .002), f(A + o * .6, 0, q + rh + .002)], [(0, 2, 5, 4), (1, 3, 5, 4)])
def chimney(m, x, y, z, h): m.box('stoned', x, y, z, .013, .013, h); m.box('stonel', x, y, z + h, .017, .017, .004)

# ---------- 树 ----------
def lump(m, r, k, x, y, z, s, h):
    a = r.uniform(0, 1); J = lambda: r.uniform(.78, 1.2); P = [(x + s * q * J() * math.cos(a + o + i * 1.2566), y + s * q * J() * math.sin(a + o + i * 1.2566), z + h * e) for q, o, e in ((.86, 0, -.35), (1, .63, .25), (.62, 0, .78)) for i in range(5)]
    m.add(k, P + [(x + s * .1 * J(), y, z + h)], [(i, (i + 1) % 5, 5 + i) for i in range(5)] + [((i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)] + [(5 + i, 5 + (i + 1) % 5, 10 + (i + 1) % 5) for i in range(5)] + [(5 + i, 10 + (i + 1) % 5, 10 + i) for i in range(5)] + [(10 + i, 10 + (i + 1) % 5, 15) for i in range(5)])
def tree(m, r, x, y, z, s, tall=1.0):
    """一棵红叶树：里面一团暗的，外面贴许多朝外的小碎叶片，浅的在顶上"""
    b = vn(x * 6, y * 6, 3) + r.uniform(-.16, .16); ks = ('leafd', 'leaf', 'leafb') if b > .50 else ('leafd', 'leaf', 'leaf') if b > .34 else ('leafd', 'leafd', 'leaf'); H = s * r.uniform(1.2, 2.3) * tall; e = s * r.uniform(.95, 1.35); m.box('trunk', x, y, z, .007, .007, H); lump(m, r, 'leafd', x, y, z + H, s * .82, e * .82); n = 30
    for i in range(n):
        t = 1 - 1.45 * (i + .5) / n; a = i * 2.4 + r.uniform(-.4, .4); q = math.sqrt(max(0, 1 - t * t)); o = r.uniform(.80, 1.16); d = (q * math.cos(a), q * math.sin(a), t); c = (x + s * o * d[0], y + s * o * d[1], z + H + .1 * e + e * .9 * o * t); u = (-math.sin(a), math.cos(a), r.uniform(-.5, .5)); v = (-d[2] * math.cos(a) + r.uniform(-.5, .5), -d[2] * math.sin(a) + r.uniform(-.5, .5), q * .9 + r.uniform(-.2, .3)); g = s * r.uniform(.24, .42); k = ks[2] if t > .35 else ks[1] if t > -.1 else ks[0]
        m.add(k if r.random() < .78 else r.choice(ks), [tuple(c[w] + g * (A * u[w] + B * v[w]) for w in (0, 1, 2)) for A, B in ((-1.0, -.3), (.1, -.9), (1.05, .1), (.25, 1.0), (-.6, .65))], [(0, 1, 2, 3, 4)])

# ---------- 塔 ----------
def stage(m, x, y, z, w, h, k='stone', core='stoned', fin=.020, pier=.23):
    """一段方塔身：内芯退进去，四角壁柱，外面再贴往外探的扶壁"""
    m.box(core, x + w * .01, y, z, w * .90, w * .88, h); p = w * pier
    for i in (-1, 1):
        for j in (-1, 1):
            m.box('stonel' if i > 0 else k, x + i * (w - p) / 2, y + j * (w - p) / 2, z, p, p, h)
            if fin: m.box(k, x + i * (w / 2 - p * .35), y + j * (w / 2 + fin / 2), z, p * .42, fin, h * .82); (i < 0 or j < 0) and m.box('rim' if i > 0 else k, x + i * (w / 2 + fin / 2), y + j * (w / 2 - p * .35), z, fin, p * .42, h * .82)      # 东墙北头不放扶壁：太阳几乎贴着墙照过来，放了整面东墙都在它影子里
def band(m, x, y, z, w, h=.010, k='stonel'): m.box(k, x, y, z, w, w, h)
def faces(x, y, w): return ((x, y - w * .44, S, (1, 0)), (x + w * .46, y, E_, (0, 1)))
def maintower(m, x, y):
    """主塔：方身，四角小刺，八角过渡，很长的尖锥"""
    w = .19; z = T; m.box('shade', x, y, z - .02, w * 1.42, w * 1.42, .034)
    stage(m, x, y, z, w * 1.06, .135, fin=.026); band(m, x, y, z + .130, w * 1.12)
    lan(m, 'slot', x, y - w * .467, z, .042, .085, S); m.box('stonel', x, y - w * .50, z + .085, .066, .016, .010); [m.box('stonel', x + i * .028, y - w * .50, z, .010, .016, .088) for i in (-1, 1)]; lan(m, 'slot', x + w * .489, y, z + .03, .04, .09, E_)
    a = z + .140; stage(m, x, y, a, w, .145, fin=.022); band(m, x, y, a + .14, w * 1.05)
    for fx, fy, n, t in faces(x, y, w): [(lan(m, 'slot', fx + t[0] * o, fy + t[1] * o, a + .015, .022, .110, n), m.box('stone', fx + t[0] * o * 2.05, fy + t[1] * o * 2.05, a, .007, .007, .14)) for o in (-.021, .021)]; [m.box('stonel', fx, fy, a, .010, .010, .14) for _ in (0,)]
    b = a + .15; stage(m, x, y, b, w * .97, .078, fin=.018); band(m, x, y, b + .073, w * 1.02)
    for fx, fy, n, t in faces(x, y, w * .97):
        for row in (0, 1): [lan(m, 'slot', fx + t[0] * o, fy + t[1] * o, b + .010 + row * .032, .0115, .024, n) for o in (-.042, -.021, 0, .021, .042)]
    c = b + .083; H = .160; openbox(m, 'stone', x, y, c, w * .93, w * .93, H, .022, 2, 2, .66, .04, .90); m.box('shade', x, y, c, w * .8, w * .8, .006)
    for i in (-1, 1):
        for j in (-1, 1): m.box('stone', x + i * w * .47, y + j * w * .47, c, .032, .032, H + .01); pinn(m, x + i * w * .47, y + j * w * .47, c + H, .025, .040, .105)
    band(m, x, y, c + H, w * 1.03, .012); d = c + H + .012
    for i in range(-2, 3): [m.box('stonel', x + i * .033 * p + q * w * .5, y + i * .033 * (1 - p) - q * 0 - (w * .5 if p else 0), d, .010, .010, .018) for p, q in ((1, 0), (0, 1))]
    for (n, t) in ((S, (1, 0)), (E_, (0, 1)), ((-1, 0), (0, 1)), ((0, 1), (1, 0))):                                          # 四面尖山花
        px, py = x + n[0] * w * .36, y + n[1] * w * .36; m.add('stonel', [(px - t[0] * .04 + n[0] * e, py - t[1] * .04 + n[1] * e, d) for e in (0, .014)] + [(px + t[0] * .04 + n[0] * e, py + t[1] * .04 + n[1] * e, d) for e in (0, .014)] + [(px + n[0] * e, py + n[1] * e, d + .095) for e in (0, .014)], [(0, 2, 4), (1, 3, 5), (0, 1, 5, 4), (2, 3, 5, 4)]); lan(m, 'slot', px + n[0] * .014, py + n[1] * .014, d + .008, .022, .050, n)
    R = w * .385; m.prism('stone', poly(8, R, math.pi / 8, x, y), d, d + .072, .95); [lan(m, 'slot', x + R * .915 * math.cos(q), y + R * .915 * math.sin(q), d + .008, .018, .054, (math.cos(q), math.sin(q))) for q in (-math.pi / 4, -3 * math.pi / 4)]
    m.prism('stonel', poly(8, R * 1.05, math.pi / 8, x, y), d + .072, d + .080)
    for i in range(8): q = math.pi / 8 + i * math.pi / 4; pinn(m, x + R * 1.02 * math.cos(q), y + R * 1.02 * math.sin(q), d + .040, .013, .042, .055, teeth=False)
    spire(m, x, y, d + .080, R * .94, 1.318 - d - .080, step=.036, ts=.0140, slots=3)
def needle(m, x, y):
    """针塔：方座、八角细身、一圈小刺、更细的尖锥"""
    w = .108; stage(m, x, y, T - .01, w, .24, fin=.016); band(m, x, y, T + .225, w * 1.08); [lan(m, 'slot', fx + t[0] * o, fy + t[1] * o, T + .05, .015, .15, n) for fx, fy, n, t in faces(x, y, w) for o in (-.018, .018)]
    z = T + .235; [pinn(m, x + i * w * .44, y + j * w * .44, z, .020, .035, .075) for i in (-1, 1) for j in (-1, 1)]; R = w * .40
    m.prism('stone', poly(8, R, math.pi / 8, x, y), z, z + .22, .95); [m.box('stonel', x + R * math.cos(q), y + R * math.sin(q), z, .010, .010, .225, q) for q in [math.pi / 8 + i * math.pi / 4 for i in range(8)]]
    for h in (.02, .115): [lan(m, 'slot', x + R * .93 * math.cos(q), y + R * .93 * math.sin(q), z + h, .017, .082, (math.cos(q), math.sin(q))) for q in (0, -math.pi / 4, -math.pi / 2, -3 * math.pi / 4)]; m.prism('stonel', poly(8, R * 1.10, math.pi / 8, x, y), z + h + .086, z + h + .094)
    z += .22; m.prism('stonel', poly(8, R * 1.18, math.pi / 8, x, y), z, z + .010); [pinn(m, x + R * 1.08 * math.cos(q), y + R * 1.08 * math.sin(q), z + .01, .011, .022, .040, teeth=False) for q in [math.pi / 8 + i * math.pi / 4 for i in range(8)]]
    spire(m, x, y, z + .01, R * .90, 1.0 - z - .01, step=.032, ts=.0105, slots=2)
def flattower(m, x, y):
    """右后方的平顶方楼：上半截一对镂空长窗，城垛，一角的楼梯塔高出一头"""
    w = .165; z = Z; stage(m, x, y, z, w, .33, fin=.018); band(m, x, y, z + .16, w * 1.05); band(m, x, y, z + .325, w * 1.05)
    for fx, fy, n, t in faces(x, y, w): [lan(m, 'slot', fx + t[0] * o, fy + t[1] * o, z + .175, .020, .13, n) for o in (-.022, .022)]
    c = z + .335; H = .195; openbox(m, 'stone', x, y, c, w * .96, w * .96, H, .022, 2, 2, .62, .05, .92); m.box('shade', x, y, c, w * .8, w * .8, .006); [m.box('stone', x + i * w * .47, y + j * w * .47, c, .034, .034, H + .02) for i in (-1, 1) for j in (-1, 1)]
    band(m, x, y, c + H, w * 1.06, .012); m.box('slate2', x, y, c + H + .010, w * .94, w * .94, .004); e = c + H + .012
    for i in range(-3, 4):
        for a, b in ((i * .0245, -w * .50), (i * .0245, w * .50), (-w * .50, i * .0245), (w * .50, i * .0245)): m.box('stonel', x + a, y + b, e, .014, .014, .020)
    for i, j, h in ((-1, -1, .030), (1, -1, .030), (-1, 1, .030), (1, 1, .075)): m.box('stone', x + i * w * .47, y + j * w * .47, e, .036, .036, h); m.box('stonel', x + i * w * .47, y + j * w * .47, e + h, .042, .042, .007)
def twintower(m, x, y, h=.60):
    """双塔教堂的一座塔：下面实，上面一整段又高又窄的镂空长窗，平头，顶上一圈小尖刺"""
    w = .135; z = Z; stage(m, x, y, z, w, .24, fin=.022); band(m, x, y, z + .12, w * 1.06); band(m, x, y, z + .235, w * 1.07)
    for fx, fy, n, t in faces(x, y, w): [lan(m, 'slot', fx + t[0] * o, fy + t[1] * o, z + .132, .013, .095, n) for o in (-.026, 0, .026)]
    lan(m, 'slot', x, y - w * .44, z, .034, .10, S); a = z + .245; H = h - .245
    openbox(m, 'stone', x, y, a, w * .92, w * .92, H * .48, .018, 3, 3, .64, .03, .93); band(m, x, y, a + H * .48, w * 1.0, .010); openbox(m, 'stone', x, y, a + H * .48 + .01, w * .90, w * .90, H * .52 - .01, .018, 3, 3, .64, .05, .93); m.box('shade', x, y, a, w * .8, w * .8, .005)
    for i in (-1, 1):
        for j in (-1, 1): m.box('stone', x + i * w * .46, y + j * w * .46, a, .027, .027, H + .01); (i < 0 or j < 0) and m.box('rim' if i > 0 else 'stone', x + i * w * .56, y + j * w * .46, a, .018, .014, H * .7); m.box('stone', x + i * w * .46, y + j * w * .56, a, .014, .018, H * .7); pinn(m, x + i * w * .47, y + j * w * .47, a + H, .024, .032, .095)
    band(m, x, y, a + H, w * 1.04, .012); m.box('slate2', x, y, a + H + .011, w * .86, w * .86, .003)
    for i in (-1, 0, 1): [pinn(m, x + p, y + q, a + H + .01, .012, .014, .042, teeth=False) for p, q in ((i * .031, -w * .5), (i * .031, w * .5), (-w * .5, i * .031), (w * .5, i * .031))]
def smallspire(m, x, y, z, w, h, tip, n=8):
    """零散的小尖塔"""
    m.box('stone', x, y, z, w, w, h); [m.box('stonel', x + i * w * .5, y + j * w * .5, z, w * .24, w * .24, h * .98) for i in (-1, 1) for j in (-1, 1)]
    for fx, fy, nn, t in ((x, y - w / 2, S, 0), (x + w / 2, y, E_, 0)): lan(m, 'slot', fx, fy, z + h * .52, w * .34, h * .36, nn)
    band(m, x, y, z + h, w * 1.22, .008); [pinn(m, x + i * w * .52, y + j * w * .52, z + h, w * .22, w * .3, w * .8, teeth=False) for i in (-1, 1) for j in (-1, 1)]; spire(m, x, y, z + h + .006, w * .54, tip, k='slate', kt='stoned', step=.045, ts=.010, cross=False)

# ---------- 教堂身子 ----------
def buttress(m, x, y, n, z, hp, hw, reach, pin=True):
    """一道飞扶壁：外面一根墩子顶着小尖刺，斜梁搭到墙上。n 是朝外的方向，(x,y) 是墙根"""
    px, py = x + n[0] * reach, y + n[1] * reach; w, d = (.013, .034) if n[1] else (.034, .013); m.box('stone', px, py, z, w, d, hp * .62); m.box('stone', px - n[0] * .004, py - n[1] * .004, z, w * (.95 if n[1] else .7), d * (.7 if n[1] else .95), hp); pin and pinn(m, px - n[0] * .004, py - n[1] * .004, z + hp, .015, .014, .048, teeth=False)
    for q in (0, .055): m.beam('stonel', (px, py, z + hp - .018 - q), (x, y, z + hw - q), .011, .014)
def seams(m, k, X, Y, dx, dy, L, c, z0, z1):
    """大屋面上顺坡的竖缝：从屋脊 (X,Y,z1) 到檐口 (X+dx,Y+dy,z0)，沿屋脊排 c 道"""
    for i in range(c): o = (i + .5) * L / c - L / 2; a, b = (0, o) if dx else (o, 0); m.beam(k, (X + a, Y + b, z1), (X + a + dx, Y + b + dy, z0), .005, .005)
def nave_ns(m, r, x, v0, v1, z):
    """双塔教堂的身子：屋脊南北向，东坡迎光，两边侧廊加一排飞扶壁"""
    w, a = .155, .285; L = v1 - v0; yc = (v0 + v1) / 2; h, rh = .30, .125; gable(m, 'stoned', 'slate', x, yc, z, w, L, h, rh, True); m.box('stonel', x, yc, z + h + rh - .002, .009, L, .010); [m.box('stonel', x + i * w / 2, yc, z + h - .010, .012, L, .012) for i in (-1, 1)]
    for i in (-1, 1): m.box('stoned', x + i * (w + a) / 4, yc, z, (a - w) / 2, L, .125); X0, X1 = x + i * (a / 2 + .006), x + i * w / 2; m.add('slate3', [(X0, v0, z + .124), (X0, v1, z + .124), (X1, v1, z + .175), (X1, v0, z + .175)], [(0, 1, 2, 3)]); m.box('stonel', x + i * a / 2, yc, z + .118, .010, L, .010)
    n = 7; b = L / n
    for i in range(n + 1):
        y = v0 + b * i
        for s in (-1, 1): buttress(m, x + s * w / 2, y, (s, 0), z, .205, .285, .098)
        if i < n: [lan(m, 'slot', x + w / 2, y + b * (.5 + o), z + .185, .016, .105, E_) for o in (-.19, .19)]; lan(m, 'slot', x + a / 2, y + b * .5, z + .02, .026, .085, E_)
    seams(m, 'slate2', x, yc, w / 2, 0, L, 14, z + h, z + h + rh)
    for y in [v0 + b * (i + .5) for i in (0, 1, 2, 5, 6)]: X = x + w * .25; q = z + h + rh * .38; m.box('stoned', X + .006, y, q, .024, .020, .020); m.add('slate3', [(X - .02, y, q + .034), (X + .021, y, q + .034), (X - .02, y - .013, q + .019), (X + .021, y - .013, q + .019), (X - .02, y + .013, q + .019), (X + .021, y + .013, q + .019)], [(0, 1, 3, 2), (0, 1, 5, 4), (1, 3, 5)])      # 东坡上的小天窗
    A = [(x + q * math.cos(t), v1 + q * .8 * math.sin(t)) for q in (w / 2,) for t in [i * math.pi / 5 for i in range(6)]]; m.prism('stoned', A, z, z + h * .92); m.add('slate', [(px, py, z + h * .92) for px, py in A] + [(x, v1, z + h + rh)], [(i, i + 1, 6) for i in range(5)])      # 北头的圆室
    yt = v0 + L * .62; gable(m, 'stoned', 'slate', x, yt, z, .37, .115, .285, .11); m.box('stonel', x, yt, z + .285 + .11, .37, .010, .009); [seams(m, 'slate2', x + s_ * .13, yt, 0, -.0575, .11, 4, z + .285, z + .395) for s_ in (-1, 1)]      # 横厅
    [lan(m, 'slot', x + s * .125 + o, yt - .0575, z + .13, .017, .13, S) for s in (-1, 1) for o in (-.024, .008)]; disc(m, 'slot', x + .185, yt, z + .24, .028, E_); lan(m, 'slot', x + .185, yt, z + .05, .04, .12, E_); [pinn(m, x + i * .185, yt + j * .056, z + .26, .018, .040, .075) for i in (-1, 1) for j in (-1, 1)]
    m.prism('slate2', poly(8, .026, 0, x, yt), z + h + rh - .05, z + h + rh + .04); spire(m, x, yt, z + h + rh + .04, .026, .17, k='slate', kt='stoned', step=.045, ts=.009, cross=False)      # 屋脊正中的小尖塔
def hall_ew(m, r, x0, x1, y, z):
    """主塔东边的大厅：屋脊东西向，南面一排长窗和飞扶壁正对我们"""
    w, a = .150, .27; L = x1 - x0; xc = (x0 + x1) / 2; h, rh = .285, .072; seams(m, 'slate2', xc, y, 0, -w / 2, L, 20, z + h, z + h + rh); gable(m, 'stoned', 'slate', xc, y, z, L, w, h, rh); m.box('stonel', xc, y, z + h + rh - .001, L, .008, .009); m.box('stonel', xc, y - w / 2, z + h - .010, L, .012, .013)
    m.box('stoned', xc, y, z, L, a, .115); [m.add('slate3', [(x0, y + s * (a / 2 + .005), z + .114), (x1, y + s * (a / 2 + .005), z + .114), (x1, y + s * w / 2, z + .165), (x0, y + s * w / 2, z + .165)], [(0, 1, 2, 3)]) for s in (-1, 1)]; m.box('stonel', xc, y - a / 2, z + .108, L, .010, .010)
    n = 7; b = L / n
    for i in range(n + 1):
        x = x0 + b * i; buttress(m, x, y - w / 2, S, z, .20, .275, .098)
        if i < n: [lan(m, 'slot', x + b * (.5 + o), y - w / 2, z + .175, .0155, .105, S) for o in (-.19, .19)]; lan(m, 'slot', x + b * .5, y - a / 2, z + .02, .026, .08, S); m.box('stonel', x + b * .5, y - w / 2, z + .17, .006, .008, .115)
        if i < n: q = z + h - .004; X = x + b * .5; W = b * .36; m.add('stone', [(X - W, y - w / 2 - .005, q), (X + W, y - w / 2 - .005, q), (X, y - w / 2 - .005, q + .052)], [(0, 1, 2)]); m.add('slate3', [(X - W, y - w / 2 - .007, q), (X + W, y - w / 2 - .007, q), (X, y - w / 2 - .007, q + .055), (X, y - .012, q + .055)], [(0, 2, 3), (1, 2, 3)])      # 屋檐上一排小山花
    m.box('stone', x1, y, z, .020, w * 1.02, h + .02); m.add('stone', [(x1 + e, y + s * w * .53, z + h) for e in (-.01, .012) for s in (-1, 1)] + [(x1 + e, y, z + h + rh + .03) for e in (-.01, .012)], [(0, 1, 4), (2, 3, 5), (0, 2, 5, 4), (1, 3, 5, 4)]); disc(m, 'slot', x1 + .011, y, z + .24, .030, E_); lan(m, 'slot', x1 + .011, y, z + .04, .05, .14, E_); [pinn(m, x1, y + s * w * .52, z + h - .02, .020, .045, .085) for s in (-1, 1)]
def facade(m, x, y, z):
    """两塔中间的正脸：玫瑰窗、一排小拱、三角山花、大门"""
    w = .125; m.box('stone', x, y, z, w, .05, .33); m.add('stone', [(x - w / 2, y - .025, z + .33), (x + w / 2, y - .025, z + .33), (x, y - .025, z + .43), (x - w / 2, y + .02, z + .33), (x + w / 2, y + .02, z + .33), (x, y + .02, z + .43)], [(0, 1, 2), (3, 4, 5), (0, 2, 5, 3), (1, 2, 5, 4)]); n = (x, y - .025)
    disc(m, 'stonel', *n, z + .245, .044, S, .004, r0=.034); disc(m, 'slot', *n, z + .245, .034, S, .002); [m.beam('stonel', (x - .032 * math.cos(a), n[1] - .004, z + .245 - .032 * math.sin(a) - .002), (x + .032 * math.cos(a), n[1] - .004, z + .245 + .032 * math.sin(a) - .002), .004, .004) for a in (.0, 1.05, 2.09)]
    [lan(m, 'slot', x + i * .021, n[1], z + .135, .012, .045, S) for i in range(-2, 3)]; m.box('stonel', x, n[1] - .004, z + .190, w, .012, .008); m.box('stonel', x, n[1] - .004, z + .122, w, .014, .008); lan(m, 'slot', x, n[1], z, .046, .105, S); [m.box('stonel', x + i * .032, n[1] - .008, z, .010, .018, .095) for i in (-1, 1)]; m.box('stonel', x, y, z + .425, .010, .02, .045)

# ---------- 台阶上那一排：门楼、柱廊 ----------
def gatehouse(m, x, y, z):
    """门楼：壁柱、大拱门、门上圆窗、弧形山花，顶上一尊像"""
    w, d, h = .175, .085, .165; m.box('stoned', x, y, z, w, d, h); f = y - d / 2; m.box('stonel', x, f - .006, z + h - .004, w * 1.08, .022, .012); m.box('slate3', x, y, z + h, w * .98, d, .010)
    for o in (-.078, -.052, .052, .078): m.box('stonel', x + o, f - .006, z, .012, .014, h)
    N = 12; R = w * .54; P = [(x + R * math.cos(math.pi * i / N), z + h + .008 + .070 * math.sin(math.pi * i / N) ** .8) for i in range(N + 1)]                    # 弧形山花
    m.add('stone', [(px, f - .008, pz) for px, pz in P] + [(px, f + .040, pz) for px, pz in P], [tuple(range(N + 1))] + [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)]); [m.beam('stonel', (P[i][0], f - .012, P[i][1] - .004), (P[i + 1][0], f - .012, P[i + 1][1] - .004), .014, .010) for i in range(N)]
    disc(m, 'stonel', x, f, z + h + .036, .027, S, .012, r0=.018); disc(m, 'glowd', x, f, z + h + .036, .018, S, .010); m.box('stonel', x, f, z + h + .075, .012, .012, .020); m.box('stone', x, f, z + h + .095, .010, .010, .026, 0, .6)
    lan(m, 'slot', x, f, z, .056, .125, S); [m.box('stonel', x + i * .036, f - .008, z, .010, .018, .10) for i in (-1, 1)]; m.box('stonel', x, f - .008, z + .13, .10, .016, .009); m.box('glowd', x - .062, f - .010, z + .07, .008, .008, .012); m.box('glowd', x + .062, f - .010, z + .07, .008, .008, .012)
def sidewing(m, x0, x1, y, z, h=.125):
    """平顶的侧楼：一排盲拱，女儿墙上有栏杆柱"""
    w = x1 - x0; xc = (x0 + x1) / 2; d = .09; m.box('stoned', xc, y, z, w, d, h); m.box('stonel', xc, y - d / 2, z + h - .004, w, .016, .012); m.box('slate3', xc, y, z + h, w, d, .006); n = max(2, int(w / .032))
    for i in range(n): lan(m, 'slot', x0 + w * (i + .5) / n, y - d / 2, z + .015, .017, .085, S)
    for i in range(n + 1): m.box('stone', x0 + w * i / n, y - d / 2 - .004, z, .010, .012, h); m.box('stonel', x0 + w * i / n, y - d / 2, z + h + .006, .009, .009, .018)
def colonnade(m, x0, x1, y, z):
    """空的柱廊：能看见柱子后面的影子"""
    h, d, n = .105, .075, 9; w = x1 - x0; xc = (x0 + x1) / 2; m.box('shade', xc, y, z - .01, w, d, .014); m.box('stonel', xc, y, z + h, w + .012, d + .012, .014); m.box('slate3', xc, y, z + h + .013, w - .01, d - .014, .003)
    for i in range(n + 1): [m.box('stonel', x0 + .006 + (w - .012) * i / n, y + s * (d / 2 - .006), z, .0115, .0115, h) for s in (-1, 1)]; m.box('stonel', x0 + .006 + (w - .012) * i / n, y - d / 2, z + h + .014, .009, .009, .016)
    m.box('shade', xc, y + d * .34, z, w, .006, h)

# ---------- 学院 ----------
def rowwin(m, r, k, x0, x1, y, z, h, lit=.03, st=.021, n=S):
    """南墙上一排窗"""
    c = max(1, int(abs(x1 - x0) / st))
    for i in range(c): q = x0 + (x1 - x0) * (i + .5) / c; lan(m, r.choice(('glow', 'glowd')) if r.random() < lit else k, *((q, y) if n[1] else (y, q)), z, .0095, h, n)
def dormers(m, r, x0, x1, y0, z0, y1, z1, st=.052, p=.6):
    """朝南坡上的老虎窗，小屋脊南北向，东边那片迎光"""
    c = int((x1 - x0) / st)
    for i in range(c):
        if r.random() > p: continue
        x = x0 + (x1 - x0) * (i + .5) / c; y = y0 + (y1 - y0) * .22; z = z0 + (z1 - z0) * .22; e = z1 - .002; w = .0115; yb = y0 + (y1 - y0) * .92; m.add('stone', [(x - w, y, z), (x + w, y, z), (x + w, y, e - .012), (x, y, e), (x - w, y, e - .012)], [(0, 1, 2, 3, 4)]); m.add('slate3', [(x - w - .002, y - .002, e - .014), (x + w + .002, y - .002, e - .014), (x, y - .002, e + .001), (x, yb, e + .001), (x - w - .002, yb, e - .014), (x + w + .002, yb, e - .014)], [(0, 2, 3, 4), (1, 2, 3, 5)]); lan(m, 'slot', x, y, z + .002, .008, e - z - .008, S)
def court(m, r, u0, u1, v0, v1, h=.095, dp=.075, rk='slate', wk='stone', rh=None, turret=None, lit=.09):
    """口字形的学院：四面楼围一个小院，缓坡屋顶"""
    rh = rh or dp * .27; z = Z; R = lambda t: [(u0 + t, v0 + t), (u1 - t, v0 + t), (u1 - t, v1 - t), (u0 + t, v1 - t)]; O, I = R(0), R(dp); m.prism('shade', R(-.008), z - .01, z + .008)
    for i in range(4): j = (i + 1) % 4; m.add(wk, [(*O[i], z), (*O[j], z), (*O[j], z + h), (*O[i], z + h)], [(0, 1, 2, 3)]); m.add('stoned', [(*I[i], z), (*I[j], z), (*I[j], z + h), (*I[i], z + h)], [(0, 1, 2, 3)])
    A, B, C = R(-.007), R(dp / 2), R(dp + .005); e = z + h
    for i in range(4): j = (i + 1) % 4; m.add(rk, [(*A[i], e), (*A[j], e), (*B[j], e + rh), (*B[i], e + rh), (*C[i], e), (*C[j], e)], [(0, 1, 2, 3), (3, 2, 5, 4)])
    for a, b, c, d in ((u0, u1, v0, S), ): m.box('stonel', (u0 + u1) / 2, v0 - .003, e - .008, u1 - u0 + .008, .010, .008); m.box('stonel', u1 + .003, (v0 + v1) / 2, e - .008, .010, v1 - v0, .008)
    for q in (0, 1): zz = z + .012 + q * h * .46; rowwin(m, r, 'slot', u0 + .01, u1 - .01, v0, zz, h * .30, lit); rowwin(m, r, 'slot', v0 + .01, v1 - .01, u1, zz, h * .30, 0, n=E_)
    rowwin(m, r, 'slot', u0 + dp + .008, u1 - dp - .008, v1 - dp, z + h * .5, h * .34, lit * 1.5)
    n = max(2, int((u1 - u0) / .062)); [m.box('stonel', u0 + (u1 - u0) * i / n, v0 - .006, z, .010, .014, h * .93) for i in range(n + 1)]
    dormers(m, r, u0 + dp * .5, u1 - dp * .5, v0 - .007, e, v0 + dp / 2, e + rh); u1 - u0 > 3 * dp and dormers(m, r, u0 + dp, u1 - dp, v1 - dp - .005, e, v1 - dp / 2, e + rh)
    for i in range(4): p, q = B[i], B[(i + 1) % 4]; m.beam('stoned', (*p, e + rh - .003), (*q, e + rh - .003), .008, .007)
    for _ in range(int((u1 - u0 + v1 - v0) / .075)):
        t = r.random(); s = r.randrange(4); p, q = B[s], B[(s + 1) % 4]; chimney(m, p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, e + rh * .5, rh * .5 + r.uniform(.018, .034))
    if turret is not None: x, y = O[turret]; m.prism('stone', poly(8, .026, math.pi / 8, x, y), z, e + .040); m.prism('stonel', poly(8, .030, math.pi / 8, x, y), e + .036, e + .044); m.prism('slate2', poly(8, .029, math.pi / 8, x, y), e + .044, e + .135, .03); [lan(m, 'slot', x + .0245 * n_[0], y + .0245 * n_[1], e + .004, .011, .026, n_) for n_ in (S, E_, (.7071, -.7071), (-.7071, -.7071))]
    return (u0 + dp, v0 + dp, u1 - dp, v1 - dp)
def wing(m, r, x, y, w, d, h, ns=False, rk='slate', wk='stone', lit=.10, slope=.52):
    """单独一栋长条楼"""
    b = (w if ns else d) / 2; rh = b * slope; gable(m, wk, rk, x, y, Z, w, d, h, rh, ns); m.prism('shade', [(x - w / 2 - .008, y - d / 2 - .008), (x + w / 2 + .008, y - d / 2 - .008), (x + w / 2 + .008, y + d / 2 + .008), (x - w / 2 - .008, y + d / 2 + .008)], Z - .01, Z + .008)
    for q in (0, 1): rowwin(m, r, 'slot', x - w / 2 + .008, x + w / 2 - .008, y - d / 2, Z + .012 + q * h * .46, h * .30, lit); rowwin(m, r, 'slot', y - d / 2 + .008, y + d / 2 - .008, x + w / 2, Z + .012 + q * h * .46, h * .30, 0, n=E_)
    if ns: lan(m, 'slot', x, y - d / 2, Z + h, .013, rh * .6, S)
    else: dormers(m, r, x - w / 2 + .01, x + w / 2 - .01, y - d / 2 - .005, Z + h, y, Z + h + rh); m.box('stonel', x, y - d / 2 - .003, Z + h - .008, w, .010, .008)
    for _ in range(max(1, int((w + d) / .11))): t = r.uniform(-.42, .42); chimney(m, x + (0 if ns else t * w), y + (t * d if ns else 0), Z + h + rh * .6, rh * .4 + r.uniform(.016, .03))

# ---------- 地面 ----------
LANES = [((.455, -.86), (.455, .62), .026), ((-.315, -.90), (-.315, -.20), .024), ((-.88, -.205), (-.25, -.205), .024), ((.45, -.215), (.93, -.02), .0), ((-.70, .655), (.66, .655), .024), ((.45, .0), (.90, .0), .022), ((-.70, .655), (-.72, -.20), .020), ((.70, .0), (.70, .62), .020), ((.46, -.435), (.90, -.435), .022)]
RUIN = []; BLD = []                                                                                             # 占住的矩形 (u0, v0, u1, v1)，树不长进去
def seg_d(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))); return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)
AX, YS = .09, -.205                                                                                  # 中轴、台阶的上沿
def deck(m, r):
    """城底：几块厚板拼起来，块之间一道暗缝；边是直墙，墙头一条亮边"""
    m.prism('hulld', inset(RIM, .02), -.3, Z - .02); cuts = [[(1, 0, -.315 - .008), (0, 1, .655)], [(-1, 0, .315 - .008), (1, 0, .455 - .008), (0, 1, .655)], [(-1, 0, -.455 - .008), (0, 1, .655)], [(0, -1, -.655 - .016)]]
    for i, C in enumerate(cuts):
        P = RIM
        for a, b, c in C: P = clip(P, a, b, c)
        m.prism('hull', P, -.3, Z - (.006 if i % 2 else 0)); m.prism('litter', inset(P, .02), Z - .01, Z + .001)
        for (x, y), (X, Y) in ((P[j], P[(j + 1) % len(P)]) for j in range(len(P))):
            if edge_d(((x + X) / 2, (y + Y) / 2)) > .02: continue
            L = math.hypot(X - x, Y - y); a = math.atan2(Y - y, X - x); nx, ny = math.sin(a), -math.cos(a); P2 = lambda t, o: (x + (X - x) * t + nx * o, y + (Y - y) * t + ny * o)
            m.beam('stone', (*P2(0, -.007), Z - .006), (*P2(1, -.007), Z - .006), .014, .013); m.beam('hulld', (*P2(0, .001), .030), (*P2(1, .001), .030), .006, .009); m.beam('hulld', (*P2(0, .001), -.045), (*P2(1, .001), -.045), .006, .009); t = .06
            while t < .97:                                                                         # 墙面疏疏几道竖棱、几块凸出来的舱板、几点小窗光
                wd = r.choice((.010, .010, .012, .05, .07)); wd < .02 and m.box('hull', *P2(t, .003), -.3, wd, .014, .3 + Z - .008, a); wd > .02 and t + wd / L < .97 and m.box('hull', *P2(t + wd / L / 2, .002), -.032, wd, .012, .058, a)
                if ny < .3 and vn(x * 3 + t * 2.2, y * 3, 41) > .62: [m.box('glowd', *P2(t + (.012 + .017 * o) / L, .002), hz, .0085, .006, .008, a) for o, hz in ((0, r.choice((.043, .012))), (1, r.choice((-.02, .012)))) if r.random() < .34]
                t += (wd + r.uniform(.035, .10)) / L
    x, y = .86, -.62; a = math.radians(-24); ca, sa = math.cos(a), math.sin(a); F = lambda s, o, z: (x + ca * s - sa * o, y + sa * s + ca * o, z); V = [F(-.12, -.10, -.05), F(-.12, .10, -.05), F(-.12, -.10, Z + .012), F(-.12, .10, Z + .012), F(.02, -.052, -.12), F(.02, .052, -.12), F(.03, -.052, Z + .028), F(.03, .052, Z + .028), F(.125, -.016, Z - .01), F(.125, .016, Z - .01), F(.155, -.014, Z + .075), F(.155, .014, Z + .075)]     # 东南角翘出去的一截，像船头
    m.add('hull', V, [(2, 3, 7, 6), (6, 7, 11, 10), (0, 2, 6, 4), (4, 6, 10, 8), (1, 3, 7, 5), (5, 7, 11, 9), (8, 9, 11, 10), (4, 5, 9, 8)]); [m.beam('stonel', V[i], V[j], .012, .014) for i, j in ((2, 6), (6, 10), (3, 7), (7, 11))]; m.box('stonel', *F(.150, 0, 0)[:2], Z + .06, .012, .012, .085, a); m.box('hull', *F(-.012, 0, 0)[:2], Z + .016, .036, .040, .030, a); m.box('stoned', *F(-.012, 0, 0)[:2], Z + .044, .042, .046, .006, a); m.box('glowd', *F(.007, 0, 0)[:2], Z + .030, .004, .009, .009, a)
    for t in (.15, .40, .65, .88):
        for i, j in ((6, 10), (7, 11)): m.box('stonel', *(V[i][w] + (V[j][w] - V[i][w]) * t for w in (0, 1)), V[i][2] + (V[j][2] - V[i][2]) * t, .007, .007, .026, a)
    m.beam('hulld', F(.05, -.05, Z + .036), F(.05, .05, Z + .036), .006, .004); [m.box('hulld', *F(q, 0, 0)[:2], -.10 + q * .5, .016, .030 - q * .1, .10, a) for q in (.06, .09, .12)]
def ground(m, r):
    """落叶铺的地：一格一格深浅不同；几条小路；中轴的石板路，边上被落叶盖住"""
    for _ in range(5200):
        x, y = r.uniform(-1.03, 1.03), r.uniform(-1.03, 1.03); q = r.uniform(.009, .024)
        if edge_d((x, y)) < .03 + q: continue
        e = vn(x * 9, y * 9, 1) * .6 + vn(x * 23, y * 23, 2) * .4 + r.uniform(-.08, .08); a = r.uniform(0, 1); m.add('litter3' if e > .58 else 'litter2' if e < .46 else 'litter', [(x + q * r.uniform(.6, 1.2) * math.cos(a + i * 1.0472), y + q * r.uniform(.6, 1.2) * math.sin(a + i * 1.0472), Z + .0015 + r.uniform(0, .002)) for i in range(6)], [tuple(range(6))])
    for a, b, w in LANES:
        if w: L = math.hypot(b[0] - a[0], b[1] - a[1]); c = int(L / .03); [r.random() < .86 and edge_d((a[0] + (b[0] - a[0]) * (i + .5) / c, a[1] + (b[1] - a[1]) * (i + .5) / c)) > .04 and m.beam('lane' if r.random() < .8 else 'path2', (a[0] + (b[0] - a[0]) * i / c, a[1] + (b[1] - a[1]) * i / c, Z + .003), (a[0] + (b[0] - a[0]) * (i + 1) / c, a[1] + (b[1] - a[1]) * (i + 1) / c, Z + .003), w * r.uniform(.8, 1.05), .005) for i in range(c)]
    y, row = -.955, 0
    while y < -.20:                                                                                  # 石板一行行错缝，边上参差，被落叶盖掉一些
        x = AX - .078 + (row % 2) * -.017
        while x < AX + .066:
            w = r.choice((.026, .034, .034, .042)); c = x + w / 2; wear = abs(c - AX) / .070 + .7 * (vn(c * 14, y * 14, 7) - .5); wear < 1.02 and math.hypot(c - AX, y + .47) > .125 and m.box('path' if vn(c * 31, y * 31, 8) > .40 else 'path2', c, y, Z + .001, w - .003, .0255, .008 + r.uniform(-.001, .001)); x += w
        y += .0285; row += 1
    for q, c in ((.066, 13), (.093, 19), (.120, 25)):
        for i in range(c): a0, a1 = (i + .5 * (c % 3 == 1)) * 2 * math.pi / c, (i + .93 + .5 * (c % 3 == 1)) * 2 * math.pi / c; (q < .11 or r.random() < .78) and m.prism('path' if r.random() < .65 else 'path2', [(AX + v * math.cos(a), -.47 + v * math.sin(a)) for v, a in ((q - .0125, a0), (q + .0125, a0), (q + .0125, (a0 + a1) / 2), (q + .0125, a1), (q - .0125, a1))], Z + .001, Z + .009)
    for _ in range(170):                                                                             # 吹到路上的落叶
        y = r.uniform(-.96, -.22); x = AX + r.choice((-1, 1)) * (.074 - abs(r.gauss(0, .024))); q = r.uniform(.005, .012); a = r.uniform(0, 1); m.add(r.choice(('litter', 'litter3', 'leaf')), [(x + q * r.uniform(.6, 1.2) * math.cos(a + i * 1.2566), y + q * r.uniform(.6, 1.2) * math.sin(a + i * 1.2566), Z + .0112) for i in range(5)], [tuple(range(5))])
def steps(m):
    """通到塔脚的宽台阶和上面的平台"""
    n = 5
    for i in range(n): d = .018 * (n - i); m.box('path2' if i % 2 else 'stone', AX + .0, YS - d / 2 + .02, Z - .01, .46 + .012 * (n - i), d + .04, .01 + (T - Z) * (i + 1) / n)
    m.prism('stoned', [(-.29, YS), (.45, YS), (.45, .13), (-.29, .13)], Z - .01, T)
    [m.box('stone', AX + s * .262, YS - .04, Z, .030, .10, T - Z + .02) for s in (-1, 1)]; [statue(m, AX + s * .262, YS - .07, T + .02, .8) for s in (-1, 1)]
def statue(m, x, y, z, s=1.0): m.box('stoned', x, y, z, .022 * s, .022 * s, .042 * s); m.box('stonel', x, y, z + .042 * s, .027 * s, .027 * s, .005); m.prism('stone', poly(6, .0095 * s, 0, x, y), z + .046 * s, z + .092 * s, .6); m.box('stone', x, y, z + .090 * s, .010 * s, .010 * s, .011 * s)
def lampost(m, x, y): m.box('trunk', x, y, Z, .006, .006, .062); m.box('lamp', x, y, Z + .050, .0095, .0095, .013); m.prism('trunk', poly(4, .010, .78, x, y), Z + .063, Z + .078, .1)
def fountain(m, x, y):
    """两层的石头喷泉"""
    m.prism('stone', poly(12, .040, 0, x, y), Z, Z + .012); m.prism('stone', poly(12, .034, 0, x, y), Z + .012, Z + .030, 1.42); m.prism('water', poly(12, .043, 0, x, y), Z + .029, Z + .0315); m.wall('stonel', poly(12, .050, 0, x, y), Z + .028, .008, .14); m.prism('stone', poly(8, .010, 0, x, y), Z + .03, Z + .070, .8); m.prism('stonel', poly(10, .012, 0, x, y), Z + .066, Z + .080, 2.1); m.prism('water', poly(10, .021, 0, x, y), Z + .079, Z + .0815); m.box('stonel', x, y, Z + .08, .007, .007, .026)
def ruins(m, r):
    """院子西边长在树里的残墙和断拱"""
    f = lambda a, s: (lambda t: max(.012, a(t) + .030 * (vn(t * 26, s, 9) - .5) + (.018 if vn(t * 61, s, 11) > .55 else 0)))
    arcwall(m, 'stone', (-.265, -.375), (-.035, -.375), Z, .16, .022, [(.045, .050, 0, .076, .122), (.115, .050, 0, .076, .122), (.185, .048, 0, .070, .112)], 6, f(lambda t: .155 if t < .10 else .155 - (t - .10) * .5 if t < .14 else .150 - (t - .14) * 1.5, 1))
    arcwall(m, 'stone', (-.265, -.375), (-.265, -.62), Z, .15, .022, [(.060, .050, 0, .070, .112), (.135, .048, 0, .066, .104)], 6, f(lambda t: .15 - t * .35, 2))
    arcwall(m, 'stone', (-.265, -.62), (-.125, -.62), Z, .15, .022, [(.045, .050, 0, .072, .114)], 6, f(lambda t: .10 + .5 * t if t < .09 else .145 - (t - .09) * 2.2, 3))
    arcwall(m, 'stone', (.235, -.505), (.405, -.505), Z, .15, .022, [(.050, .048, 0, .070, .112), (.118, .048, 0, .070, .112)], 6, f(lambda t: .03 + 1.2 * t if t < .09 else .142, 6)); arcwall(m, 'stone', (.405, -.505), (.405, -.33), Z, .15, .022, [(.05, .048, 0, .066, .106)], 6, f(lambda t: .142 - t * .6, 7))
    [m.box('stone', x + r.uniform(-.02, .02), y + r.uniform(-.02, .02), Z, .014, .012, r.uniform(.008, .016)) for x, y in ((-.06, -.40), (-.03, -.36), (-.12, -.64), (.24, -.52), (.22, -.49)) for _ in range(3)]; RUIN.extend(((-.27, -.40, -.03, -.355), (-.285, -.62, -.245, -.375), (-.27, -.645, -.12, -.60), (.23, -.53, .41, -.485)))
# ---------- 总装 ----------
def campus(m):
    r = random.Random(17); BLD.clear(); RUIN.clear(); use = BLD.append; deck(m, r); ground(m, r); steps(m); inner = []
    cx = -.46; ty = -.075                                                                            # 双塔教堂
    [twintower(m, cx + s * .125, ty, h) for s, h in ((-1, .53), (1, .55))]; facade(m, cx, ty - .02, Z); nave_ns(m, r, cx, ty + .06, .52, Z); use((-.67, -.18, -.25, .66))
    maintower(m, AX, -.02); needle(m, -.155, .13); hall_ew(m, r, AX + .09, .60, .20, Z + .01); flattower(m, .36, .455); use((-.30, -.33, .47, .36)); use((.25, .33, .47, .56))
    gatehouse(m, .285, -.085, T); sidewing(m, .185, .20, -.075, T); sidewing(m, .37, .445, -.075, T, .115); colonnade(m, -.265, -.015, -.115, T); m.box('stoned', -.04, .075, T, .115, .12, .20); sidewing(m, -.10, .0, .06, T, .205); m.box('stoned', -.02, .22, Z, .22, .11, .19); m.box('slate3', -.02, .22, Z + .19, .22, .11, .006)
    smallspire(m, .645, .20, Z, .062, .30, .24); use((.60, .13, .70, .27)); wing(m, r, .085, .43, .33, .085, .15); use((-.10, .37, .26, .49)); wing(m, r, -.17, .40, .085, .24, .15, True); use((-.23, .27, -.11, .54))
    for a in ((-.87, -.42, -.55, -.255, .100, .078, 'slate', 'stone', None, 1), (.50, .84, -.395, -.045, .100, .075, 'slate3', 'stone', None, 2), (.50, .72, -.675, -.468, .085, .060, 'slate', 'stoned', None, None), (.745, .935, .035, .285, .085, .060, 'slate', 'stone', None, None), (-.05, .27, .70, .885, .095, .061, 'slate3', 'stone', None, 0), (-.41, -.13, .695, .845, .085, .052, 'slate', 'stoned', None, None)):
        q = court(m, r, a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7], a[8], a[9]); inner.append(q); use((a[0], a[2], a[1], q[1])); use((a[0], q[3], a[1], a[3])); use((a[0], a[2], q[0], a[3])); use((q[2], a[2], a[1], a[3]))
    for x, y, w, d, h, ns, rk in ((-.50, -.655, .24, .075, .080, False, 'slate3'), (-.40, -.79, .070, .15, .075, True, 'slate'), (-.875, -.07, .080, .20, .085, True, 'slate3'), (.60, .54, .085, .17, .085, True, 'slate'), (.40, .78, .16, .075, .080, False, 'slate'), (.34, -.81, .15, .070, .070, False, 'slate'), (.60, .33, .10, .07, .080, False, 'slate3'), (-.09, -.885, .15, .065, .070, False, 'slate3')): wing(m, r, x, y, w, d, h, ns, rk); use((x - w / 2, y - d / 2, x + w / 2, y + d / 2))
    smallspire(m, -.555, -.655, Z + .06, .046, .15, .17); smallspire(m, -.05, .80, Z, .048, .17, .19); smallspire(m, .935, -.05, Z, .040, .17, .15)
    fountain(m, AX, -.47); use((AX - .06, -.53, AX + .06, -.41)); ruins(m, r)
    for y in (-.86, -.72, -.60, -.35): [statue(m, AX + s * .098, y, Z) for s in (-1, 1)]
    for x, y in ((AX - .092, -.655), (AX + .092, -.40), (AX + .092, -.79)): lampost(m, x, y)
    for s in (-1, 1): m.box('stone', AX + s * .094, -.945, Z, .026, .026, .085); m.box('stonel', AX + s * .094, -.945, Z + .085, .034, .034, .007); m.prism('stonel', poly(4, .016, .785, AX + s * .094, -.945), Z + .092, Z + .115, .1)      # 南口的门柱
    for s in (-1, 1):
        for a, b in ((-.92, -.56), (-.39, -.31)): m.box('hedge', AX + s * .122, (a + b) / 2, Z, .018, b - a, .020)
    g = .035; n = int(1.05 / g)                                                                      # 红叶：院子两边、楼之间、最外一圈，成片
    for i in range(-n, n):
        for j in range(-n, n):
            x, y = (i + .5 * (j % 2)) * g + r.uniform(-.010, .010), j * g + r.uniform(-.010, .010); d = edge_d((x, y))
            if d < .022 or (abs(x - AX) < .115 and y < -.2) or any(a - .020 < x < c + .020 and b - .020 < y < e + .020 for a, b, c, e in BLD) or any(a - .004 < x < c + .004 and b - .032 < y < e + .010 for a, b, c, e in RUIN) or any(w and seg_d((x, y), a, b) < w / 2 + .016 for a, b, w in LANES): continue
            f = vn(x * 7, y * 7, 21); yard = -.29 < x < .43 and y < -.24
            if f < (.24 if d < .17 else .43 if yard else .38): continue
            tree(m, r, x, y, Z, r.uniform(.020, .031), 1.25 if d < .16 else 1.0)
def build(m):
    t = M(); campus(t); c, s = math.cos(TURN), math.sin(TURN)
    for k, (v, f) in t.d.items(): m.add(k, [(x * c - y * s, x * s + y * c, z) for x, y, z in v], f)
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没定义', set(m.d) - set(MAT), '没用到', set(MAT) - set(m.d)); print('最高', max(p[2] for v, f in m.d.values() for p in v), '最远', max(math.hypot(p[0], p[1]) for v, f in m.d.values() for p in v))

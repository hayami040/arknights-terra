"""尚蜀：石灰岩峰林围着的山城。照官方俯瞰图 references/near/yan/Avg_25_i09.png 搭：北面一座平顶主峰，西边成组的高楼，往湖边矮成一片屋顶，湖东一道 S 形双层高架桥，东南角梯田。"""
from citykit import *
MAT = {'wall': ('#5d7388', .7, 0), 'walld': ('#46586a', .75, 0), 'walll': ('#7b8c98', .7, 0), 'slab': ('#93a2aa', .7, 0), 'seam': ('#26323d', .8, 0), 'top': ('#a3aeb1', .7, 0),
       'rock': ('#526062', .9, 0), 'crack': ('#3a464a', .95, 0), 'hall': ('#c0c9cb', .7, 0), 'rock2': ('#5f6c6d', .9, 0), 'rock3': ('#6a7472', .9, 0), 'moss': ('#34463a', .95, 0), 'snow': ('#cdd6da', .7, 0), 'tree': ('#2b3c31', .95, 0), 'tree2': ('#3b4f3e', .95, 0),
       'ground': ('#3c4a47', .95, 0), 'road': ('#6d7b80', .8, 0), 'bank': ('#8b9693', .85, 0), 'lake': ('#6b8296', .14, .10), 'paddy': ('#3d5648', .5, 0),
       'tile': ('#3f5560', .6, 0), 'wood': ('#4b3a36', .7, 0), 'plaster': ('#8f9aa0', .8, 0), 'redw': ('#8e302b', .75, 0), 'red': ('#fa3f3f', .7, .7), 'deck': ('#b9bdb8', .7, 0), 'pier': ('#76817f', .8, 0),
       'glow': ('#e9af75', .7, 2.4), 'glowd': ('#d2935a', .7, 1.0)}

# ── 噪声 ─────────────────────────────────────────
_h = random.Random(71); _T = [_h.random() for _ in range(4096)]
def _l(i, j, s): return _T[(i * 73 + j * 179 + s * 911) & 4095]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (_l(i, j, s) * (1 - u) + _l(i + 1, j, s) * u) * (1 - v) + (_l(i, j + 1, s) * (1 - u) + _l(i + 1, j + 1, s) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .55 + vn(x * 2.1, y * 2.1, s + 1) * .3 + vn(x * 4.3, y * 4.3, s + 2) * .15
def rn(t, f, y, s):
    """绕一圈首尾相接的噪声"""
    a = t % (2 * math.pi) / (2 * math.pi); k = a * a * (3 - 2 * a); return fb(a * f, y, s) * (1 - k) + fb((a - 1) * f, y, s) * k
def lerp(P, t):
    for (a, p), (b, q) in zip(P, P[1:]):
        if t <= b: return p + (q - p) * (t - a) / (b - a)
    return P[-1][1]
def spline(P, n):
    o = []; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    return o + [P[-1]]

# ── 地形：湖、地面、石峰 ─────────────────────────
_c = [(-.34, -.60), (-.20, -.52), (.02, -.45), (.22, -.36), (.40, -.27), (.55, -.27), (.66, -.36), (.66, -.48), (.56, -.56), (.46, -.62), (.38, -.70), (.22, -.74), (.04, -.71), (-.12, -.70), (-.26, -.66), (-.34, -.60)]
LAKE = spline(_c, 5)[:-1]
def sd(x, y, P=LAKE):
    """到湖岸的距离，湖里是负的"""
    b = 9
    for i in range(len(P)): (x1, y1), (x2, y2) = P[i - 1], P[i]; dx, dy = x2 - x1, y2 - y1; t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy + 1e-12))); b = min(b, (x - x1 - dx * t) ** 2 + (y - y1 - dy * t) ** 2)
    return math.sqrt(b) * (-1 if inside((x, y), P) else 1)
def g0(x, y):
    """地面高度：西北往山上抬，边缘往下收"""
    z = .03 + .20 * math.exp(-((x + .74) / .24) ** 2 - ((y - .40) / .24) ** 2) + .06 * math.exp(-((x + .82) / .34) ** 2 - ((y + .12) / .42) ** 2); a = math.atan2(y, x); R = 1.06 + .16 * (rn(a, 9, 0, 5) - .5) - .06 * max(0, -math.sin(a)) - .03 * math.cos(a); r = math.hypot(x, y) - R + .16
    return z + .03 * (fb(x * 5, y * 5, 9) - .5) * min(1, max(0, r + .3) * 4) - max(0, r) * 1.15

DOME = [(-.3, 1.62), (0, 1.36), (.08, 1.14), (.18, 1.0), (.42, .93), (.62, .84), (.76, .72), (.87, .54), (.95, .32), (1, .10)]
MESA = [(-.2, 1.60), (0, 1.38), (.07, 1.18), (.15, 1.06), (.30, .96), (.45, .90), (.50, .80), (.72, .72), (.86, .68), (.94, .60), (.98, .44), (1, .20)]
CONE = [(-.3, 1.7), (0, 1.40), (.10, 1.14), (.22, .98), (.42, .84), (.60, .70), (.75, .54), (.88, .36), (.96, .20), (1, .07)]
class Peak:
    def __init__(s, x, y, r, h, seed, P=DOME, ky=.86, snow=0, lean=(0, 0), green=.5): s.x, s.y, s.r, s.h, s.s, s.P, s.ky, s.snow, s.lean, s.green = x, y, r, h, seed, P, ky, snow, lean, green; s.z0 = g0(x, y) - .03
    def at(s, a, t):
        """方位 a、高度比例 t 处的岩面"""
        b = a + .12 * (t - .5) * (rn(a, 3, 0, s.s + 9) - .5) * 2; c = min(1, max(0, (1.02 - t) * 6)) * min(1, max(.25, (t + .15) * 4)); g = rn(b, 11, t * .7, s.s + 3); g = 1 - abs(2 * g - 1); rib = rn(b, 34, t * 3.5, s.s + 5); q = t * 8.5 + 1.6 * rn(a, 4, 0, s.s + 13); st = q - math.floor(q); st = st * st * st - .5
        k = lerp(s.P, t) * (1 + .50 * (rn(b, 5, t * .8, s.s) - .5) * (.5 + .5 * c)) - c * (.22 * g ** 6 + .13 * (.5 - rib) + .045 * st) + c * .16 * (rn(a, 9, t * 11, s.s + 7) - .5); R = s.r * k; w = (fb(t * 2.5, 0, s.s + 20) - .5) * s.r * .30
        return s.x + s.lean[0] * t + w + R * math.cos(a), s.y + s.lean[1] * t + R * s.ky * math.sin(a), s.z0 + s.h * (t + (.09 * (fb(math.cos(a) * 1.3 + 5, math.sin(a) * 1.3 + t, s.s + 30) - .5) if t > .6 else 0))
    def hit(s, x, y, pad=0): return math.hypot(x - s.x, (y - s.y) / s.ky) < s.r * 1.12 + pad
    def build(s, m, r):
        N = max(30, int(s.r * 330)); K = max(14, int(s.h * 48)); T = [-.2, -.08, 0, .06] + [.12 + .80 * i / K for i in range(K + 1)] + [.955, .985, 1]; V = [[s.at(2 * math.pi * i / N, t) for i in range(N)] for t in T]; V[0] = [(x, y, min(z, -.22)) for x, y, z in V[0]]; C = tuple(sum(p[k] for p in V[-1]) / N for k in (0, 1, 2)); s.topz = C[2]; s.c = C; F = {}
        for j in range(len(T) - 1):
            for i in range(N):
                a, b, c, d = V[j][i], V[j][(i + 1) % N], V[j + 1][(i + 1) % N], V[j + 1][i]; n = up(a, b, c, d); th = 2 * math.pi * i / N; q = rn(th, 16, T[j] * .8, s.s + 11); e = fb(a[0] * 16, a[1] * 16 + a[2] * 7, s.s)
                g = rn(th + .12 * (T[j] - .5) * (rn(th, 3, 0, s.s + 9) - .5) * 2, 11, T[j] * .7, s.s + 3); g = 1 - abs(2 * g - 1); k = 'snow' if s.snow and T[j] > .84 and n > .36 and fb(a[0] * 8 + 3, a[1] * 8 + a[2] * 4, s.s + 50) < s.snow else 'moss' if n > .60 or (n > .44 and e > .62 - .3 * s.green) or (T[j] < .1 and e > .35) else 'crack' if g > .86 and .05 < T[j] < .9 else 'rock' if q < .43 else 'rock2' if q < .56 else 'rock3'; m.add(k, [a, b, c, d], [(0, 1, 2, 3)])
        m.add('snow' if s.snow else 'moss', V[-1] + [C], [(i, (i + 1) % N, N) for i in range(N)])
        for _ in range(int(15000 * s.r * s.r * (.6 + s.h) + 90)):                                        # 树：长在缓坡、台阶和坡脚上，成片，留出岩面
            a, t = r.uniform(0, 6.283), r.choice((r.uniform(-.06, .16), r.uniform(-.04, .12), r.uniform(.1, .7), r.uniform(.2, .75), r.uniform(.70, .97), r.uniform(.8, .97))); p = s.at(a, t); q = s.at(a, t + .02); n = (math.hypot(q[0] - p[0], q[1] - p[1]) * (1 if (q[0] - p[0]) * math.cos(a) + (q[1] - p[1]) * math.sin(a) < 0 else 0)) / (abs(q[2] - p[2]) + 1e-6); e = fb(p[0] * 13, p[1] * 13 + p[2] * 9, s.s + 40)
            if (s.snow and t > .84 and r.random() < .7) or e < .60 - .14 * s.green - .16 * min(1, n) - (.10 if t < .12 else 0) or (n < .30 and r.random() < .85): continue
            tree(m, r, p[0], p[1], p[2], r.uniform(.008, .016))
def up(a, b, c, d):
    u, v = [c[i] - a[i] for i in (0, 1, 2)], [d[i] - b[i] for i in (0, 1, 2)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); return n[2] / (math.sqrt(sum(q * q for q in n)) + 1e-12)
def tree(m, r, x, y, z, s, k=None):
    """一小团树冠：矮的多面团"""
    a = r.uniform(0, 1); h = s * r.uniform(.8, 1.35); J = lambda: r.uniform(.82, 1.18); A = [(x + s * J() * math.cos(a + i * 1.0472), y + s * J() * math.sin(a + i * 1.0472), z - s * .25) for i in range(6)]; B = [(x + s * .72 * J() * math.cos(a + .52 + i * 1.0472), y + s * .72 * J() * math.sin(a + .52 + i * 1.0472), z + h * .62) for i in range(6)]
    m.add(k or ('tree' if r.random() < .68 else 'tree2'), A + B + [(x, y, z + h)], [(i, (i + 1) % 6, 6 + i) for i in range(6)] + [((i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12) for i in range(6)])

PEAKS = [Peak(-.01, .45, .205, .92, 3, MESA, .80, .60, (-.02, .0), .25), Peak(.215, .54, .120, .46, 14, DOME, .9, 0, (.01, 0), .6), Peak(-.205, .55, .105, .56, 25, MESA, .9, 0, (.03, 0), .5),
         Peak(-.50, .62, .175, .54, 31, DOME, .86, .46, (0, 0), .75), Peak(-.96, .36, .215, .62, 47, CONE, 1.0, .50, (.03, 0), .6), Peak(-1.08, .0, .15, .34, 52, DOME, 1, 0, (0, 0), .9), Peak(-.76, .60, .10, .34, 58, CONE, 1, 0, (0, 0), .8), Peak(-.80, -.44, .085, .13, 60, DOME, .8, 0, (0, 0), .1), Peak(-.60, -.60, .06, .08, 62, DOME, .8, 0, (0, 0), .1),
         Peak(.49, .66, .155, .68, 66, MESA, .86, .50, (.02, 0), .45), Peak(.66, .58, .10, .36, 71, DOME, .9, 0, (0, 0), .7), Peak(.98, .40, .145, .48, 83, DOME, .9, 0, (-.01, 0), .7), Peak(1.04, .07, .115, .26, 95, CONE, .9, 0, (0, 0), .9), Peak(.24, .98, .12, .46, 104, DOME, .9, 0, (0, 0), .5), Peak(-.28, .98, .13, .44, 113, CONE, .9, 0, (0, 0), .5)]

# ── 楼 ───────────────────────────────────────────
FI = .28; CF, SF = math.cos(FI), math.sin(FI)                                                             # 街巷顺着北岸斜，全城一个朝向
xy = lambda u, v: (CF * u - SF * v, SF * u + CF * v); uv = lambda x, y: (CF * x + SF * y, -SF * x + CF * y)
class City:
    def __init__(s, m, r): s.m, s.r, s.R = m, r, []
    def box(s, k, u, v, z, w, d, h, t=1.0): x, y = xy(u, v); s.m.box(k, x, y, z, w, d, h, FI, t)
    def free(s, u, v, w, d, gap=.006, lake=.035):
        x, y = xy(u, v)
        for a, b, c, e in s.R:
            if abs(u - a) < (w + c) / 2 + gap and abs(v - b) < (d + e) / 2 + gap: return False
        return not any(p.hit(x, y, (w + d) * .2) for p in PEAKS) and all(sd(*xy(u + i * w / 2, v + j * d / 2)) > lake for i in (-1, 1) for j in (-1, 1)) and abs(road(u, v)) > .008 + min(w, d) / 2
    def take(s, u, v, w, d): s.R.append((u, v, w, d))
    def win(s, k, u, v, z, w, h):
        """南墙上一扇亮窗"""
        s.m.add(k, [(*xy(u - w / 2, v), z), (*xy(u + w / 2, v), z), (*xy(u + w / 2, v), z + h), (*xy(u - w / 2, v), z + h)], [(0, 1, 2, 3)])
    def ewin(s, k, u, v, z, w, h): s.m.add(k, [(*xy(u, v - w / 2), z), (*xy(u, v + w / 2), z), (*xy(u, v + w / 2), z + h), (*xy(u, v - w / 2), z + h)], [(0, 1, 2, 3)])
    def slab(s, u, v, w, d, h, k, live=.2, cap=True):   # live 是亮灯的多少
        """居民塔楼：几条竖向的楼体夹着暗缝，一层层出挑的楼板，平顶出檐"""
        r = s.r; x, y = xy(u, v); z = g0(x, y) - .03; H = h + .03; n = 2 if w < .058 else 3; g = .010; bw = (w - g * (n - 1)) / n; s.box('seam', u, v + d * .08, z, w - .004, d * .72, H + .012); f = .031; nf = int((H - .05) / f); col = [r.random() < .42 for _ in range(n * 2)]
        for i in range(n):
            c = u - w / 2 + bw / 2 + i * (bw + g); dh = 0 if n == 2 else (-.02 if i != 1 else .012); s.box(k, c, v, z, bw, d, H + dh)
            for j in range(nf):
                zz = z + .045 + j * f; s.box('slab' if k != 'walld' else 'walll', c, v, zz, bw + .006, d + .010, .0085)
                for q in range(2):
                    if r.random() < (live * 1.9 if col[i * 2 + q] else live * .25): s.win('glow' if r.random() < .7 else 'glowd', c + (q - .5) * bw * .5, v - d / 2 - .001, zz + .0105, min(.0105, bw * .42), .015)
            if cap: s.box('top', c, v, z + H + dh, bw + .012, d + .014, .008)
        if r.random() < .6: s.box(k, u + r.uniform(-.2, .2) * w, v + .1 * d, z + H, w * .34, d * .4, r.uniform(.018, .034))
        s.take(u, v, w, d)
    def shaft(s, u, v, w, d, h, k, live=.2):
        """细高楼：四角竖棱，中间一道凹槽，顶上收一级"""
        r = s.r; x, y = xy(u, v); z = g0(x, y) - .03; H = h + .03; s.box(k, u, v, z, w * .86, d * .86, H); e = w * .26
        for i in (-1, 1):
            for j in (-1, 1): s.box('walll' if k == 'wall' else 'wall', u + i * (w - e) / 2, v + j * (d - e) / 2, z, e, e, H * (1 if i * j > 0 else .95) + .006)
        for j in range(1, int(H / .062)): s.box('slab', u, v, z + j * .062, w * .94, d * .94, .009)
        s.box('top', u, v, z + H, w * .7, d * .7, .02); r.random() < .4 and s.box('slab', u, v, z + H + .02, .009, .009, r.uniform(.03, .06))
        for j in range(int(H / .024)):
            if r.random() < live * 1.5: s.win('glow', u, v - d * .43 - .001, z + .03 + j * .024, w * .34, .012)
        s.take(u, v, w, d)
    def block(s, u, v, w, d, h, k, live=.2):
        """中等的楼：女儿墙围着的平顶，横向的窗带"""
        r = s.r; x, y = xy(u, v); z = g0(x, y) - .03; H = h + .03; s.box(k, u, v, z, w, d, H); t = .007; q = 'slab' if r.random() < .5 else 'walll'
        for a, b, c, e in ((0, -d / 2, w + .004, t), (0, d / 2, w + .004, t), (-w / 2, 0, t, d), (w / 2, 0, t, d)): s.box(q, u + a, v + b, z + H, c, e, .010)
        for j in range(int((H - .035) / .028)):
            zz = z + .040 + j * .028; s.box('seam', u, v - d / 2, zz, w * .88, .003, .010)
            for i in range(max(2, int(w / .017))):
                if r.random() < live: s.win('glow' if r.random() < .75 else 'glowd', u - w * .4 + (i + .5) * w * .8 / max(2, int(w / .017)), v - d / 2 - .0022, zz - .001, .0105, .012)
        if w > .04: s.box('walll', u + r.uniform(-.2, .2) * w, v + r.uniform(-.1, .2) * d, z + H, w * .3, d * .3, r.uniform(.012, .022))
        s.take(u, v, w, d)
    def hall(s, u, v, w, d, h, live=.3):
        """宽平顶的大楼：薄屋面挑出来，底下一圈暗玻璃"""
        x, y = xy(u, v); z = g0(x, y) - .03; H = h + .03; s.box('walld', u, v, z, w, d, H * .62); s.box('seam', u, v, z + H * .62, w * .9, d * .86, H * .38); s.box('hall', u, v, z + H, w + .022, d + .022, .011); s.box('walll', u - w * .22, v + d * .12, z + H + .011, w * .3, d * .4, .014); s.box('slab', u, v, z + H * .34, w + .010, d + .012, .008)
        for zz in (z + H * .66, z + H * .42):
            for i in range(int(w / .016)):
                if s.r.random() < live: s.win('glow', u - w * .42 + i * .016, v - d * (.43 if zz > z + H * .6 else .5) - .001, zz, .010, .011)
        s.take(u, v, w, d)
    def house(s, u, v, w, d, h, live=.16):
        """小房子：双坡顶或平顶，一律顺着街"""
        r = s.r; x, y = xy(u, v); z = g0(x, y) - .02; H = h + .02; k = r.choice(('wall', 'walll', 'walld', 'plaster')); s.box(k, u, v, z, w, d, H); W, D = w / 2 + .003, d / 2 + .004
        if r.random() < .60: e = z + H; p = min(d * .42, .014); A = [(*xy(u + i * W, v + j * D), e) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.m.add(r.choice(('tile', 'tile', 'walld', 'wall', 'walll')), A + [(*xy(u - W, v), e + p), (*xy(u + W, v), e + p)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
        else: s.box(r.choice(('top', 'hall', 'slab')), u, v, z + H, w + .004, d + .004, .005)
        if r.random() < live: s.win('glow' if r.random() < .7 else 'glowd', u + r.uniform(-.2, .2) * w, v - d / 2 - .001, z + .024, .0105, max(.009, H - .030))
        s.take(u, v, w, d)
    def lou(s, u, v, w, d, n=2, k='plaster', th=.040, lamps=False, a=0):
        """重檐老楼：一层墙一层瓦檐，往上收"""
        x, y = xy(u, v); z = g0(x, y); m = s.m; A = FI + a; s.box('bank', u, v, z - .05, w * 1.14, d * 1.22, .062); z += .012
        for i in range(n):
            q = 1 - .17 * i; W, D = w * q, d * q; m.box(k, x, y, z, W * .86, D * .80, th, A); last = i == n - 1
            for j in range(int(W * .8 / .017)):
                c = -W * .38 + (j + .5) * W * .76 / int(W * .8 / .017)
                if s.r.random() < .72: s.win('glow', u + c, v - D * .40 - .0012, z + .010, .010, th * .46)
                s.box('wood', u + c + .0085, v - D * .40, z, .004, .004, th)
            m.roof('tile', x, y, z + th * .86, W * 1.18, D * 1.34, th * (1.0 if last else .62), A, .62 if last else .8, .30)
            if last: m.box('slab', x, y, z + th * 1.80, W * .74, .007, .008, A)
            if lamps:
                for j in range(4 if i else 0): c = -W * .5 + j * W * .333; s.box('red', u + c, v - D * .60, z + th * .54, .0072, .0072, .010)
            z += th * 1.18
        s.take(u, v, w * 1.2, d * 1.3)
ROADS = [('v', -.300), ('v', -.105), ('v', .105), ('u', -.62), ('u', -.34), ('u', -.02), ('u', .27), ('u', .52)]
def road(u, v): return min((abs(v - c) if a == 'v' else abs(u - c)) for a, c in ROADS)

def valley(m, r):
    """谷地地面：起伏的一块，边缘自然收下去；湖挖掉"""
    n = 116; S = 1.28; G = [[(lambda x, y: (x, y, (lambda e: g0(x, y) if e > .012 else -.06)(sd(x, y) if -.45 < x < .78 and -.86 < y < -.15 else 1)))(-S + 2 * S * i / n, -S + 2 * S * j / n) for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n):
            q = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]
            if max(p[2] for p in q) < -.2: continue
            e = fb(q[0][0] * 7, q[0][1] * 7, 33); m.add('ground' if e < .52 else 'moss', q, [(0, 1, 2, 3)])
def lake(m, r):
    n = len(LAKE); m.add('lake', [(x, y, .014) for x, y in LAKE], [tuple(range(n))]); O, I = [], []
    for i in range(n): (x0, y0), (x1, y1) = LAKE[i - 1], LAKE[(i + 1) % n]; L = math.hypot(x1 - x0, y1 - y0); w = .013 + .016 * vn(i * .5, 0, 77); O.append((LAKE[i][0] + (y1 - y0) / L * w * -1, LAKE[i][1] + (x1 - x0) / L * w)); I.append(LAKE[i])
    s = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(LAKE, LAKE[1:])) < 0 else -1
    if s < 0: O = [(2 * p[0] - q[0], 2 * p[1] - q[1]) for p, q in zip(I, O)]
    for i in range(n): j = (i + 1) % n; z = .036; m.add('bank', [(*I[i], -.02), (*I[j], -.02), (*I[j], z), (*I[i], z), (*O[i], z + .002), (*O[j], z + .002), (*O[i], -.02), (*O[j], -.02)], [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 7, 6)])
    m.beam('deck', (.17, -.375, .03), (.20, -.435, .03), .012, .008); m.beam('deck', (.195, -.43, .03), (.285, -.395, .03), .012, .008)      # 北岸伸进湖里的折角栈桥
    a, b = (-.29, -.44, .055), (-.42, -.76, .075); m.beam('deck', a, b, .030, .010); [m.beam('pier', (a[0] + (b[0] - a[0]) * t + e, a[1] + (b[1] - a[1]) * t, .055 + .02 * t), (a[0] + (b[0] - a[0]) * (t + .125) + e, a[1] + (b[1] - a[1]) * (t + .125), .0575 + .02 * t), .005, .020) for t in [i / 8 for i in range(8)] for e in (-.0135, .0135)]
    for i in range(5): t = .12 + i * .19; m.box('pier', a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -.05, .022, .012, .11, -.4)                 # 湖西头的直桥
    for x, y, q in ((.03, -.675, .020), (.10, -.700, .014), (-.02, -.69, .013), (.30, -.71, .016)): m.prism('rock3', [(x + q * r.uniform(.8, 1.2) * math.cos(t), y + q * r.uniform(.7, 1) * math.sin(t)) for t in [i * .9 for i in range(7)]], -.02, .03 + q * .9, .55)
def bridge(m, r):
    """湖东的双层高架：S 形，上层宽下层窄，细墩子"""
    P = spline([(.02, -.135), (.22, -.115), (.44, -.130), (.64, -.175), (.80, -.265), (.865, -.385), (.82, -.500), (.72, -.580), (.665, -.680), (.70, -.790), (.79, -.885), (.90, -.98)], 7); n = len(P)
    def strip(P, z, w, k, th, rail):
        N = []
        for i in range(len(P)): (x0, y0), (x1, y1) = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; L = math.hypot(x1 - x0, y1 - y0); N.append((-(y1 - y0) / L, (x1 - x0) / L))
        side = lambda i, o, zz: (P[i][0] + N[i][0] * o, P[i][1] + N[i][1] * o, zz)
        for i in range(len(P) - 1):
            for a, b, zb, zt, kk in ((-w / 2, w / 2, 0, th, k), (-w / 2 - .004, -w / 2 + .005, -.004, th + rail, 'deck'), (w / 2 - .005, w / 2 + .004, -.004, th + rail, 'deck')): z0, z1 = z(i), z(i + 1); m.add(kk, [side(i, a, z0 + zb), side(i + 1, a, z1 + zb), side(i + 1, b, z1 + zb), side(i, b, z0 + zb), side(i, a, z0 + zt), side(i + 1, a, z1 + zt), side(i + 1, b, z1 + zt), side(i, b, z0 + zt)], [(4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 2, 1, 0)])
        return N, side
    hi = lambda i: .060 + .085 * min(1, i / 12) - .125 * max(0, (i - n + 15) / 15) ** 1.4; lo = lambda i: .055 + .012 * min(1, i / 12) - .09 * max(0, (i - n + 19) / 19) ** 1.4; N, side = strip(P, hi, .050, 'deck', .012, .011); Q = [side(i, -.018, 0)[:2] for i in range(n)]; strip(Q[4:], lo, .042, 'pier', .010, .008)
    for i in range(3, n, 3):
        for o in (-.016, .016): x, y, _ = side(i, o, 0); m.box('pier', x, y, -.08, .011, .011, hi(i) + .08, math.atan2(N[i][1], N[i][0]))
        m.beam('pier', side(i, -.028, hi(i) - .010), side(i, .028, hi(i) - .010), .012, .010)
    for i in range(2, n, 3): x, y, z = side(i, .026 if i % 2 else -.026, hi(i) + .022); m.box('glow', x, y, z, .0075, .0075, .009)
    R = spline([(.36, -.075), (.58, -.080), (.80, -.060), (1.02, .05)], 6); strip(R, lambda i: .10, .030, 'deck', .010, .009); [m.box('pier', x, y, -.08, .012, .012, .18) for x, y in R[2::4]]      # 往东岔出去的一条
def paddies(m, r):
    """东南角梯田：七层顺着坡弯的薄台，田埂亮，里面水田"""
    cx, cy = .60, -.97; n = 7; A = [math.radians(52 + 140 * i / 44) for i in range(45)]
    def f(a, k): return max(.05, (.375 - .042 * k) * (1 + .60 * (vn(a * 1.5 + 3, k * .20, 61) - .5)) + .030 * abs(math.sin(a * (3.1 + .35 * k) + k * 1.9)))
    P = lambda a, k, e=0: (cx + 1.10 * (f(a, k) - e) * math.cos(a), cy + .98 * (f(a, k) - e) * math.sin(a))
    for k in range(n):
        z = .020 + .012 * k; o, q, w = [P(a, k) for a in A], [P(a, k, .0085) for a in A], [P(a, k + 1, -.004) for a in A]; ok = [sd(*p) > .004 for p in o]; cut = {int(vn(k * 7.3, j, 9) * 44) for j in range(2)}
        for i in range(44):
            if not (ok[i] and ok[i + 1]): continue
            j = i + 1; m.add('bank', [(*o[i], z - .05), (*o[j], z - .05), (*o[j], z + .005), (*o[i], z + .005), (*q[i], z + .005), (*q[j], z + .005), (*q[i], z), (*q[j], z)], [(1, 0, 3, 2), (2, 3, 4, 5), (5, 4, 6, 7)]); m.add('bank' if i in cut else 'lake' if vn(i * .13 + k * 5.1, k, 5) > .50 else 'paddy', [(*q[i], z), (*q[j], z), (*w[j], z), (*w[i], z)], [(0, 1, 2, 3)])
    m.add('moss', [(*P(a, n - 1, .008), .020 + .012 * (n - 1)) for a in A] + [(cx, cy, .06)], [(i, i + 1, 45) for i in range(44)])
    for _ in range(46): a = r.choice(A); e = r.uniform(.2, 1); tree(m, r, cx + f(a, n) * e * math.cos(a), cy + f(a, n) * e * math.sin(a), .09, r.uniform(.011, .018))
def pavilion(m, x, y, z, w):
    """主峰顶的两重檐凉亭"""
    m.prism('bank', poly(8, w * .86, .39, x, y), z - .05, z + .012); z += .012
    for i in (-1, 1):
        for j in (-1, 1): m.box('wood', x + i * w * .36, y + j * w * .36, z, .010, .010, w * .56)
    m.box('glow', x, y + w * .1, z, w * .30, w * .2, w * .30); m.roof('tile', x, y, z + w * .52, w * 1.42, w * 1.36, w * .40, 0, .34, .13); m.box('wood', x, y, z + w * .72, w * .54, w * .54, w * .22); m.roof('tile', x, y, z + w * .90, w * .98, w * .94, w * .56, 0, .05, .10); m.box('slab', x, y, z + w * 1.42, .009, .009, .022)
def stairs(m, p):
    """峰腰上的栈道：从坡脚绕着南壁盘上去"""
    n = 40; Q = [p.at(math.radians(200 + 150 * i / n), .14 + .60 * i / n) for i in range(n + 1)]; Q = [tuple(sum(Q[max(0, min(n, i + k))][j] for k in range(-4, 5)) / 9 for j in (0, 1, 2)) for i in range(n + 1)]
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        o = lambda q: (p.x + (q[0] - p.x) * 1.10, p.y + (q[1] - p.y) * 1.10, q[2]); A, B = o(a), o(b); m.beam('deck', A, (B[0], B[1], A[2]), .024, .006)
        if i % 3 == 0: m.beam('wood', (A[0], A[1], A[2] - .035), (A[0], A[1] - .001, A[2] - .035), .006, .035)

def town(m, r):
    c = City(m, r); L = c
    # 湖边老楼：重檐、青瓦；一座红楼
    for u, v, w, d, n, k, lamp in ((-.155, -.395, .165, .070, 2, 'plaster', 0), (.040, -.385, .100, .074, 3, 'redw', 1), (.185, -.388, .120, .060, 2, 'plaster', 0), (-.310, -.385, .080, .058, 2, 'plaster', 0), (.335, -.352, .085, .056, 2, 'plaster', 0), (-.055, -.312, .100, .052, 2, 'plaster', 0)): c.lou(u, v, w, d, n, k, .046, lamps=bool(lamp))
    # 宽平顶
    for u, v, w, d, h in ((-.18, -.02, .15, .085, .14), (.12, .03, .125, .08, .10), (.36, .03, .15, .085, .085), (-.12, .20, .13, .075, .17), (.40, -.19, .12, .06, .06), (-.45, -.20, .11, .07, .12)): c.hall(u, v, w, d, h)
    # 西边成组的塔楼：每组同一个样子排成一排
    for u, v, n, w, d, h, k in ((-.79, .07, 2, .064, .050, .50, 'walld'), (-.60, .13, 3, .062, .048, .55, 'wall'), (-.43, .03, 2, .064, .050, .54, 'walld'), (-.42, .22, 3, .052, .044, .46, 'wall'), (-.76, -.09, 3, .058, .046, .40, 'wall'), (-.545, -.065, 2, .056, .046, .44, 'wall'), (-.20, .10, 2, .056, .046, .38, 'wall'), (-.22, .25, 2, .048, .042, .44, 'walld'), (-.40, -.155, 2, .058, .046, .32, 'walld'), (-.72, -.225, 2, .052, .044, .27, 'walld'), (-.12, -.155, 2, .048, .040, .24, 'walll')):
        g = r.choice((.022, .030, .036)); q0 = r.choice((.04, .10, .20, .34))
        for i in range(n):
            q = u + (i - (n - 1) / 2) * (w + g); hh = min(.56, h * r.uniform(.76, 1.10)); c.free(q, v, w, d) and c.slab(q, v, w, d, hh, k, q0 * r.uniform(.5, 1.4))
    # 中段的细高楼
    for u, v, w, h, k in ((.02, -.17, .036, .26, 'walld'), (.085, -.20, .032, .20, 'wall'), (.06, .20, .040, .44, 'wall'), (.115, .19, .034, .34, 'walld'), (.17, .20, .036, .30, 'wall'), (.19, -.16, .032, .19, 'walld'), (.22, .13, .034, .24, 'wall'), (.31, .17, .036, .27, 'walld'), (.37, .19, .032, .22, 'wall'), (-.10, -.20, .034, .24, 'wall'), (.32, -.16, .030, .14, 'wall'), (.46, .16, .034, .19, 'walld'), (-.92, -.06, .038, .34, 'wall'), (-.07, .10, .036, .30, 'walld')): c.free(u, v, w, w) and c.shaft(u, v, w, w * .94, h, k, r.uniform(.15, .4))
    # 中等的楼填在后面，越往东越矮
    for v in [-.27 + i * .054 for i in range(13)]:
        u = -.98 + r.uniform(0, .03)
        while u < .66:
            w, d = r.uniform(.032, .056), r.uniform(.030, .042); t = max(0, min(1, (.35 - u) / 1.0)); h = .045 + .085 * t * r.uniform(.3, 1.5) + (.10 * t if v > .10 else 0); q = r.random()
            if v > -.25 and q < (.14 + .40 * t) * (1.5 if v > .05 else .8) and fb(u * 4, v * 4, 91) > .36 and c.free(u + w / 2, v, w, d): (c.block if q > .10 else c.shaft)(u + w / 2, v, w, d, h * (1 if q > .10 else 1.5), r.choice(('wall', 'walld', 'wall', 'walll')), r.choice((.04, .10, .22)))
            u += w + .009
    # 贴着岸的低矮屋顶，一排排
    for v in [-.62 + i * .0285 for i in range(36)]:
        u = -.98 + r.uniform(0, .02)
        while u < .80:
            w, d = r.uniform(.018, .040), r.uniform(.017, .021); x, y = xy(u + w / 2, v); e = fb(x * 5 + 3, y * 5, 21); far = max(0, x - .50) * 1.3 + max(0, v - .16) * 1.0 + max(0, -.50 - v) * 1.5 + max(0, -.80 - x) * 1.6
            if e > .37 + far and g0(x, y) > .01 and c.free(u + w / 2, v, w, d, .0035, .026): c.house(u + w / 2, v, w, d, r.uniform(.012, .030), .20 if v < -.2 else .12)
            u += w + .007
    # 街和路灯
    for a, k in ROADS:
        L = [(-.92 + i * .03, k) if a == 'v' else (k, -.36 + i * .03) for i in range(54 if a == 'v' else 24)]
        for p, q in zip(L, L[1:]):
            A, B = xy(*p), xy(*q)
            if any(sd(*t) < .03 or any(z.hit(*t) for z in PEAKS) or t[0] > .72 or g0(*t) < .02 for t in (A, B)): continue
            m.beam('road', (*A, g0(*A) - .002), (*B, g0(*B) - .002), .013, .006)
            if r.random() < (.55 if k in (-.300, -.105) and a == 'v' else .25): m.box('glow' if r.random() < .6 else 'glowd', *A, g0(*A) + .010, .0078, .0078, .009)
    # 环湖的灯
    for i in range(0, len(LAKE), 2):
        x, y = LAKE[i]
        (x0, y0), (x1, y1) = LAKE[i - 1], LAKE[(i + 1) % len(LAKE)]; L = math.hypot(x1 - x0, y1 - y0); k = .014 if sd(x - (y1 - y0) / L * .014, y + (x1 - x0) / L * .014) > 0 else -.014; x, y = x - (y1 - y0) / L * k, y + (x1 - x0) / L * k
        if r.random() < (.9 if y > -.55 and x < .5 else .4 if x > .3 else 0): m.box('glow', x, y, .038, .0078, .0078, .010)
    return c
def woods(m, r, c):
    """空地和四周的树：成片，越靠边越密"""
    for _ in range(11000):
        x, y = r.uniform(-1.12, 1.12), r.uniform(-.98, 1.05); z = g0(x, y); e = fb(x * 6, y * 6, 88); rim = min(1, max(0, math.hypot(x, y) - .55) * 1.8)
        if z < -.05 or e < .56 - .20 * rim - (.24 if x > .42 and y > -.42 else .20 if y > .26 or x < -.86 else .10 if x < -.6 or y < -.66 else 0) or sd(x, y) < .026 or math.hypot(x - .66, y + .86) < .30: continue
        u, v = uv(x, y)
        if any(abs(u - a) < w / 2 + .010 and abs(v - b) < d / 2 + .010 for a, b, w, d in c.R) or road(u, v) < .014 and x < .7: continue
        tree(m, r, x, y, z, r.uniform(.011, .020))
def build(m):
    r = random.Random(42); valley(m, r); lake(m, r); [p.build(m, r) for p in PEAKS]; p = PEAKS[0]; pavilion(m, p.c[0], p.c[1], p.topz, .072); stairs(m, PEAKS[3]); bridge(m, r); paddies(m, r); woods(m, r, town(m, r))
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print('面数', sum(len(f) for v, f in m.d.values()), '用时', round(time.time() - t, 2)); print({k: len(f) for k, (v, f) in m.d.items()})

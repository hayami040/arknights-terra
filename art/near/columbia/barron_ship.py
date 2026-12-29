"""巴伦基地：废弃军舰（西半边，楔形船艏）和采矿作业平台（东半边，四组履带）拼成的移动基地，黑钢国际的总部。书 6_021。
样子照 references/near/columbia/Avg_42_i04.png（楔形船身、船底的大拱、伸出去的削角长臂、一层层挑出来的带栏杆平台、船舷上的白 BS、几点红灯）
和 references/orgs/blacksteel/Avg_bg_42_g11_blacksteelplatform.png（带黄双线的车道、成对斜举的平行吊臂、管线、百叶、装甲车、暖黄的灯）。
近景（art/near/columbia）和推进图（art/near/_blacksteel）用同一份，料子在 barron_skin.py。单位是城的半径（1 = 地图上 8.2）；西半边脚下的地是 0，东半边低一级，约 -.25。
里面的随机数都有固定种子：改一处不会把别处挪位。"""
import math, random
from citykit import poly
KEYS = ('hull', 'hull2', 'hull3', 'under', 'deck', 'deck2', 'dark', 'trim', 'pale', 'yellow', 'rust', 'road', 'steel', 'track', 'pipe', 'c1', 'c2', 'c3', 'c4', 'glass')
MAT = {**{k: ('#30393f', .7, 0) for k in KEYS}, 'win': ('#ffb562', .7, 2.2), 'dimwin': ('#c98a4a', .7, .8), 'lamp': ('#ffe2b0', .7, 3.2), 'red': ('#ff3b22', .7, 3.4)}
sub = lambda a, b: tuple(p - q for p, q in zip(a, b)); add = lambda a, b, k=1.: tuple(p + q * k for p, q in zip(a, b)); mul = lambda a, k: tuple(p * k for p in a); dot = lambda a, b: sum(p * q for p, q in zip(a, b)); size = lambda a: math.sqrt(dot(a, a)) or 1e-9; unit = lambda a: mul(a, 1 / size(a)); cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); lerp = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))

# ---------- 船身的线。正对镜头的那面船舷（FLANK）是一整块平面：BS 和推进的落点都在它上面 ----------
X0, X1 = -.60, .34          # 平直的那一段从哪到哪
hw = lambda x: .20 + (x - X0) * .055          # 甲板半宽
kw = lambda x: hw(x) + .10          # 折线那里的半宽，比甲板宽：上半截船舷往里收，朝着天，才接得到光
ZD, ZK, ZB = .56, .27, .13          # 甲板、折线、船底
TIPD, TIPK = (-1.05, 0, .685), (-.955, 0, .40)          # 船艏尖
BS = (-.566, .038, .398)          # 船舷上的 BS：从 X0 往东多远起（负数就是 x 坐标）、离折线多高、多宽
LAND = (-.030, .150)          # 推进的落点：x、离折线多高


class Patch:
    """空间里的一块四边形，当成一张纸来贴东西：a 横着走多远，b 往上走多远，c 离面多高"""
    def __init__(s, p00, p10, p11, p01): s.q = (p00, p10, p11, p01); s.A = (size(sub(p10, p00)) + size(sub(p11, p01))) / 2; s.B = (size(sub(p01, p00)) + size(sub(p11, p10))) / 2; s.n = unit(cross(sub(p11, p00), sub(p01, p10)))
    def pt(s, a, b, c=0.):
        u, v = a / s.A, b / s.B; e = lerp(lerp(s.q[0], s.q[1], u), lerp(s.q[3], s.q[2], u), v); return add(e, s.n, c)
    def plate(s, m, k, a0, b0, a1, b1, t=.002, c=.0008, base=0.):
        """一块倒了边的板"""
        lo = [s.pt(a, b, base) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; mid = [s.pt(a, b, base + t - c * .7) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; hi = [s.pt(a, b, base + t) for a, b in ((a0 + c, b0 + c), (a1 - c, b0 + c), (a1 - c, b1 - c), (a0 + c, b1 - c))]
        m.add(k, lo + mid + hi, [(8, 9, 10, 11)] + [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for j in (0, 1) for i in range(4)])
    def flat(s, m, k, a0, b0, a1, b1, c=0.): m.add(k, [s.pt(a, b, c) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], [(0, 1, 2, 3)])
    def shape(s, m, k, pts, t, base=0.):
        n = len(pts); m.add(k, [s.pt(a, b, base) for a, b in pts] + [s.pt(a, b, base + t) for a, b in pts], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    def rivet(s, m, k, a, b, r=.0013, base=0.):
        v = []
        for e, g in ((0, 1.), (.45, .84), (.68, .42)): v += [s.pt(a + r * g * math.cos(i * math.pi / 4), b + r * g * math.sin(i * math.pi / 4), base + e * r) for i in range(8)]
        m.add(k, v, [(j * 8 + i, j * 8 + (i + 1) % 8, j * 8 + 8 + (i + 1) % 8, j * 8 + 8 + i) for j in (0, 1) for i in range(8)] + [tuple(range(16, 24))])
    def ring(s, m, k, a, b, r0, r1, t, base=0., n=16):
        v = []; [v.extend([s.pt(a + r0 * c, b + r0 * q, base), s.pt(a + r0 * c, b + r0 * q, base + t), s.pt(a + r1 * c, b + r1 * q, base + t), s.pt(a + r1 * c, b + r1 * q, base)]) for c, q in ((math.cos(i * 2 * math.pi / n), math.sin(i * 2 * math.pi / n)) for i in range(n))]
        m.add(k, v, [(i * 4 + j, i * 4 + j + 1, ((i + 1) % n) * 4 + j + 1, ((i + 1) % n) * 4 + j) for i in range(n) for j in range(3)])
    def disc(s, m, k, a, b, r, c=0., n=16): m.add(k, [s.pt(a + r * math.cos(i * 2 * math.pi / n), b + r * math.sin(i * 2 * math.pi / n), c) for i in range(n)], [tuple(range(n))])


def tube(m, k, P, r, n=8):
    v = []; N = len(P)
    for i, p in enumerate(P):
        w = unit(sub(P[min(N - 1, i + 1)], P[max(0, i - 1)])); u = unit(cross(w, (0, 0, 1))) if abs(w[2]) < .97 else (1, 0, 0); q = cross(w, u); v += [add(add(p, u, r * math.cos(t)), q, r * math.sin(t)) for t in (e * 2 * math.pi / n for e in range(n))]
    m.add(k, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(N - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((N - 1) * n, N * n))])
def bar(m, k, p, q, w, h=None, up=(0, 0, 1)):
    """任意方向的一根方钢，p、q 是中心线"""
    h = h or w; d = unit(sub(q, p)); u = cross(d, up) if abs(dot(d, up)) < .97 else (1, 0, 0); u = unit(u); v = cross(u, d); a, b = mul(u, w / 2), mul(v, h / 2); C = [add(add(e, a, i), b, j) for e in (p, q) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add(k, C, [(0, 3, 2, 1), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
def rail(m, P, h=.011, step=.016, k='steel', r=.0008):
    """栏杆：两道横杆，隔一截一根立柱"""
    for a, b in zip(P[:-1], P[1:]):
        L = size(sub(b, a)); n = max(1, round(L / step)); [bar(m, k, lerp(a, b, i / n), add(lerp(a, b, i / n), (0, 0, 1), h), r * 1.7) for i in range(n + 1)]; [bar(m, k, add(a, (0, 0, 1), h * f), add(b, (0, 0, 1), h * f), r * 1.7) for f in (.55, 1.)]
def truss(m, k, p, q, w, n, t=.004, up=(0, 0, 1)):
    """四根主杆加斜撑的桁架，p 到 q 是中心线，w 是边长（一个数，或者两头各一个）"""
    w0, w1 = w if isinstance(w, tuple) else (w, w); d = unit(sub(q, p)); u = unit(cross(d, up)) if abs(dot(d, up)) < .97 else (1, 0, 0); v = cross(u, d); C = lambda f: [add(add(lerp(p, q, f), u, i * (w0 + (w1 - w0) * f) / 2), v, j * (w0 + (w1 - w0) * f) / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): bar(m, k, C(0)[i], C(1)[i], t)
    for s in range(n):
        a, b = C(s / n), C((s + 1) / n)
        for i in range(4): j = (i + 1) % 4; bar(m, k, a[i], a[j], t * .7); bar(m, k, *((a[i], b[j]) if (s + i) % 2 else (a[j], b[i])), t * .65)
    [bar(m, k, C(1)[i], C(1)[(i + 1) % 4], t * .8) for i in range(4)]
def ladder(m, P, a, b0, b1, w=.007, c=.004):
    """贴在一块面上的直梯，外面几道护圈"""
    [bar(m, 'steel', P.pt(a + s * w / 2, b0, c), P.pt(a + s * w / 2, b1, c), .0012) for s in (-1, 1)]; n = int((b1 - b0) / .005); [bar(m, 'steel', P.pt(a - w / 2, b0 + i * .005, c), P.pt(a + w / 2, b0 + i * .005, c), .0008) for i in range(1, n)]


# ---------- 船壳上的零件 ----------
def clad(m, P, r, rows, keys=(('hull', 5), ('hull2', 3), ('hull3', 2)), long=(.055, .12), rivets=True, skip=(), t=(.0012, .0030), gap=.0011):
    """把一块面铺成一张张船板：横向几排、每排长短不一、厚薄差一点，四边一圈铆钉。skip 里的框（a0,b0,a1,b1）空出来，装门和百叶"""
    P.flat(m, 'dark', 0, 0, P.A, P.B, .0002); b = 0.; ks, ws = zip(*keys)
    for h in rows:
        h *= P.B; a = -r.uniform(0, long[0])
        while a < P.A:
            L = r.uniform(*long); a0, a1 = max(0., a), min(P.A, a + L); a += L; k = r.choices(ks, ws)[0]; th = r.uniform(*t); q = r.random()
            if a1 - a0 < .012: a1 = min(P.A, a0 + .012)
            hit = [z for z in skip if a0 < z[2] and a1 > z[0] and b < z[3] and b + h > z[1]]; P.plate(m, k, a0 + gap / 2, b + gap / 2, a1 - gap / 2, b + h - gap / 2, th)
            if rivets and a1 - a0 > .02:
                e, s = .0036, .0082; n = max(1, round((a1 - a0 - 2 * e) / s)); mm = max(1, round((h - 2 * e) / s)); at = [(a0 + e + (a1 - a0 - 2 * e) * i / n, b + y) for i in range(n + 1) for y in (e, h - e)] + [(x, b + e + (h - 2 * e) * i / mm) for i in range(1, mm) for x in (a0 + e, a1 - e)]
                [P.rivet(m, 'trim', x, y, .00115, th) for x, y in at if r.random() < .965 and not any(z[0] - .003 < x < z[2] + .003 and z[1] - .003 < y < z[3] + .003 for z in hit)]
                if q < .16 and not hit and a1 - a0 > .045: [P.plate(m, 'trim', a0 + .008, b + h * f - .0011, a1 - .008, b + h * f + .0011, .0034, base=th) for f in (.36, .64)]          # 压两道加强筋
                elif q > .90 and not hit: x, y = r.uniform(a0 + .014, a1 - .014), b + h * r.uniform(.35, .65); P.plate(m, 'hull3', x - .009, y - .007, x + .009, y + .007, .0012, base=th); [P.rivet(m, 'trim', x + i * .0072, y + j * .0052, .0009, th + .0012) for i in (-1, 0, 1) for j in (-1, 1)]          # 后来补上去的一块
        b += h
def port(m, P, a, b, r=.0062, lit=True, base=.003): P.disc(m, 'win' if lit else 'glass', a, b, r * .8, base + .0006); P.ring(m, 'trim', a, b, r * .78, r * 1.25, .0022, base); [P.rivet(m, 'steel', a + r * 1.02 * math.cos(i * math.pi / 3), b + r * 1.02 * math.sin(i * math.pi / 3), .0006, base + .0022) for i in range(6)]
def door(m, P, a, b, w=.022, h=.036, base=.002, k='hull3'):
    """检修门：门框、门、把手、门上一盏小灯"""
    P.plate(m, 'dark', a - w / 2 - .003, b - .001, a + w / 2 + .003, b + h + .003, .0012, base=base); P.plate(m, k, a - w / 2, b, a + w / 2, b + h, .0030, .0012, base); P.plate(m, 'trim', a - w * .30, b + h * .62, a + w * .30, b + h * .82, .0008, base=base + .003); P.ring(m, 'steel', a + w * .18, b + h * .42, .0016, .0026, .0012, base + .003, 10); [P.plate(m, 'trim', a - w / 2 - .0015, b + h * f - .002, a - w / 2 + .003, b + h * f + .002, .0016, base=base + .003) for f in (.22, .78)]; P.plate(m, 'lamp', a - .003, b + h + .0065, a + .003, b + h + .0085, .003, base=base)
def louvre(m, P, a0, b0, a1, b1, n=7, base=.002, k='trim'):
    P.plate(m, 'dark', a0, b0, a1, b1, .0006, base=base); e = .0024; [P.plate(m, k, *z, .0036, base=base) for z in ((a0 - e, b0 - e, a1 + e, b0), (a0 - e, b1, a1 + e, b1 + e), (a0 - e, b0, a0, b1), (a1, b0, a1 + e, b1))]
    for i in range(n): y0, y1 = b0 + (b1 - b0) * (i + .15) / n, b0 + (b1 - b0) * (i + .80) / n; m.add('hull3', [P.pt(a0, y0, base + .0034), P.pt(a1, y0, base + .0034), P.pt(a1, y1, base + .0008), P.pt(a0, y1, base + .0008)], [(0, 1, 2, 3)])
def windows(m, P, b0, b1, a0, a1, n, r, lit=.55, base=.001):
    """一排窗：有的亮着"""
    w = (a1 - a0) / n; P.plate(m, 'dark', a0 - .002, b0 - .002, a1 + .002, b1 + .002, .0008, base=base)
    for i in range(n): q = r.random(); P.plate(m, 'win' if q < lit * .6 else 'dimwin' if q < lit else 'glass', a0 + w * (i + .12), b0, a0 + w * (i + .88), b1, .0004, .0001, base + .0010)
    P.plate(m, 'trim', a0 - .004, b1 + .002, a1 + .004, b1 + .0055, .0060, base=base)
def pipes(m, P, r, a0, a1, bs, rr=.0032, c=.007):
    """横着走的一把管子，一截一个抱箍，半路拐下去"""
    for i, b in enumerate(bs):
        x = a0 + (a1 - a0) * r.uniform(.55, .95); y = b - r.uniform(.03, .06); tube(m, 'pipe', [P.pt(a0, b, c), P.pt(x - .006, b, c), P.pt(x - .0015, b - .0015, c), P.pt(x, b - .006, c), P.pt(x, y, c)], rr * r.uniform(.75, 1.15)); z = a0 + .012
        while z < x - .012: P.plate(m, 'trim', z - .0016, b - rr * 1.5, z + .0016, b + rr * 1.5, c + rr * 1.2); z += r.uniform(.026, .04)


# ---------- 站得住的部分 ----------
def crawler(m, x, y, z, L, h, w, shoe=.0105):
    """一条履带：两头圆的一圈履带板，朝南那面看得见驱动轮和一排负重轮"""
    R = h / 2; s0 = L / 2 - R; loop = []; n = int((4 * s0 + 2 * math.pi * R) / shoe); T = 4 * s0 + 2 * math.pi * R
    def at(d):
        d %= T
        if d < 2 * s0: return -s0 + d, h, (0, 1)
        d -= 2 * s0
        if d < math.pi * R: t = math.pi / 2 - d / R; return s0 + R * math.cos(t), R + R * math.sin(t), (math.cos(t), math.sin(t))
        d -= math.pi * R
        if d < 2 * s0: return s0 - d, 0., (0, -1)
        d -= 2 * s0; t = -math.pi / 2 - d / R; return -s0 + R * math.cos(t), R + R * math.sin(t), (math.cos(t), math.sin(t))
    for i in range(n):
        (a, b, u), (c, d, v) = at(i * T / n), at((i + .84) * T / n); q = .0045; e = [(x + a, z + b), (x + c, z + d), (x + c + v[0] * q, z + d + v[1] * q), (x + a + u[0] * q, z + b + u[1] * q)]
        if max(p[1] for p in e) < z + .004: continue
        V = [(X, y + s * w / 2, Z) for s in (-1, 1) for X, Z in e]; m.add('track', V, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i_, i_ + 4, (i_ + 1) % 4 + 4, (i_ + 1) % 4) for i_ in range(4)])
    side = [at(i * T / 40) for i in range(40)]; m.add('dark', [(x + a * .97, y + s * w * .40, z + R + (b - R) * .93) for s in (-1, 1) for a, b, _ in side], [tuple(range(40))[::-1], tuple(range(40, 80))])
    F = Patch((x - L / 2, y - w * .40, z), (x + L / 2, y - w * .40, z), (x + L / 2, y - w * .40, z + h), (x - L / 2, y - w * .40, z + h))
    for sx in (-1, 1): a = L / 2 + sx * s0; F.ring(m, 'trim', a, R, R * .55, R * .80, w * .10, 0, 18); F.ring(m, 'steel', a, R, R * .12, R * .30, w * .13, 0, 12); [F.plate(m, 'trim', a + R * .42 * math.cos(t) - .002, R + R * .42 * math.sin(t) - .002, a + R * .42 * math.cos(t) + .002, R + R * .42 * math.sin(t) + .002, w * .08) for t in (i * math.pi / 3 for i in range(6))]
    k = max(3, int(2 * s0 / (R * .85))); [(F.ring(m, 'hull3', L / 2 - s0 + 2 * s0 * (i + .5) / k, R * .56, R * .10, R * .40, w * .09, 0, 14)) for i in range(k)]; F.plate(m, 'hull2', L / 2 - s0 * .92, h * .56, L / 2 + s0 * .92, h * .80, w * .12, .002); [F.rivet(m, 'trim', L / 2 - s0 * .86 + s0 * 1.72 * i / 11, h * .68, .0016, w * .12) for i in range(12)]
def truck(m, x, y, gz, r):
    """采矿平台的一组行走机构：两条履带夹一根粗千斤顶"""
    for s in (-1, 1): crawler(m, x, y + s * .068, gz - .012, .30, .135, .070)
    m.box('hull2', x, y, gz + .055, .17, .075, .085); m.box('trim', x, y, gz + .135, .20, .20, .022); m.prism('hull3', poly(16, .056, 0, x, y), gz + .155, gz + .20); m.prism('steel', poly(16, .036, 0, x, y), gz + .20, .16)
    for z in (gz + .215, gz + .245): m.prism('trim', poly(16, .043, 0, x, y), z, z + .009)
    for sx in (-1, 1): bar(m, 'hull3', (x + sx * .080, y - .072, gz + .155), (x + sx * .118, -.300, .342) if y < 0 else (x + sx * .118, y - .055, .16), .017); bar(m, 'hull3', (x + sx * .080, y + .072, gz + .155), (x + sx * .115, y + .050, .16), .017)
    for sx in (-1, 1): tube(m, 'steel', [(x + sx * .045, y - .085, gz + .155), (x + sx * .060, -.250, .342) if y < 0 else (x + sx * .062, y - .075, .16)], .0075)          # 顶住甲板下面那道桁架，不悬空


def arch(m, r):
    """船身和支腿之间那道大拱。南面做细，北面同一个轮廓"""
    xc, w, h, z0 = -.272, .218, .185, .045; a0, a1 = -.655, .085; N = 36; P = [(a0, z0), (a0, ZK)]; X = lambda i: xc + w * math.cos(math.pi - math.pi * i / N); Z = lambda i: z0 + h * math.sin(math.pi * i / N) ** .82
    for s in (-1, 1):
        y = lambda x: s * (kw(min(max(x, X0), X1)) - .012); k, dp = 'hull2', .10
        def quad(k_, p, q, dy): m.add(k_, [(p[0], y(p[0]) + s * dy, p[1]), (q[0], y(q[0]) + s * dy, q[1]), (q[0], y(q[0]) + s * dy, q[2]), (p[0], y(p[0]) + s * dy, p[2])], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)])
        for i in range(N):
            p, q = (X(i), Z(i), ZK), (X(i + 1), Z(i + 1), ZK); quad(k, p, q, 0)
            m.add('pale', [(p[0], y(p[0]), p[1]), (q[0], y(q[0]), q[1]), (q[0], y(q[0]) - s * dp, q[1]), (p[0], y(p[0]) - s * dp, p[1])], [(0, 1, 2, 3)])          # 拱的内侧，浅色
            c = lambda i_, g: (xc + (w + g) * math.cos(math.pi - math.pi * i_ / N), z0 + (h + g) * math.sin(math.pi * i_ / N) ** .82); u0, u1, v0, v1 = c(i, .002), c(i + 1, .002), c(i, .019), c(i + 1, .019)
            m.add('pale', [(u0[0], y(u0[0]) + s * .003, u0[1]), (u1[0], y(u1[0]) + s * .003, u1[1]), (v1[0], y(v1[0]) + s * .010, v1[1]), (v0[0], y(v0[0]) + s * .010, v0[1])], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)]); m.add('trim', [(v0[0], y(v0[0]) + s * .010, v0[1]), (v1[0], y(v1[0]) + s * .010, v1[1]), (v1[0], y(v1[0]), v1[1] + .003), (v0[0], y(v0[0]), v0[1] + .003)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)])          # 拱口一圈浅色的边
        for u, v in ((a0, xc - w), (xc + w, a1)): m.prism(k, [(u, y(u)), (v, y(v)), (v, y(v) - s * dp), (u, y(u) - s * dp)][::1 if s < 0 else -1], z0, ZK)
        for u, v in ((a0, xc - w), (xc + w, a1)):          # 支腿外面的板、加强肋、检修门
            F = Patch((u, y(u) - .0004, z0), (v, y(v) - .0004, z0), (v, y(v) - .0004, ZK), (u, y(u) - .0004, ZK))
            if s < 0: clad(m, F, r, (.5, .5), long=(.05, .09)); [F.plate(m, 'trim', F.A * f - .003, .004, F.A * f + .003, F.B - .004, .010) for f in (.06, .94)]; door(m, F, F.A * .5, .008, base=.0028)
            x = (u + v) / 2; crawler(m, x, y(x) - s * .045, -.030, v - u + .10, .088, .075); m.box('hull3', x, y(x) - s * .045, .045, v - u + .03, .055, .03)
        if s < 0:
            for i in range(5, 32, 3): p, z = X(i), Z(i) + .022; bar(m, 'trim', (p, y(p) - .003, z), (p, y(p) - .003, ZK - .004), .0045, .006)          # 拱上面的竖肋


def hull(m, r):
    """楔形船艏、往里收的船舷、甲板"""
    D = [TIPD, (X0, -hw(X0), ZD), (X1, -hw(X1), ZD), (X1, hw(X1), ZD), (X0, hw(X0), ZD)]; K = [TIPK, (X0, -kw(X0), ZK), (X1, -kw(X1), ZK), (X1, kw(X1), ZK), (X0, kw(X0), ZK)]; B = [(-.80, 0, ZB + .09), (X0, -.17, ZB), (X1, -.22, ZB), (X1, .22, ZB), (X0, .17, ZB)]
    for i in range(5): j = (i + 1) % 5; m.add('hull2', [K[i], K[j], D[j], D[i]], [(0, 1, 2, 3)]); m.add('under', [B[i], B[j], K[j], K[i]], [(0, 1, 2, 3)])
    m.add('under', B, [tuple(range(5))[::-1]]); m.add('deck', D, [(0, 1, 4), (1, 2, 3, 4)])
    # 船舷：正对镜头这面
    F = flank(); at = lambda x: (x - X0) * F.A / (X1 - X0); zone = [(at(.125), .055, at(.205), .115), (at(.235), .055, at(.262), .100), (at(.115), .175, at(.31), .215)]
    clad(m, F, r, (.27, .25, .25, .23), skip=zone); louvre(m, F, at(.125), .058, at(.205), .112, 6); door(m, F, at(.249), .058); [port(m, F, at(.132 + i * .034), .196, lit=i in (1, 2, 4)) for i in range(6)]; ladder(m, F, at(.292), .02, .27, c=.007); [(F.plate(m, 'dark', at(x) - .010, b - .007, at(x) + .010, b + .007, .0022, base=.003), F.plate(m, 'red', at(x) - .0075, b - .0045, at(x) + .0075, b + .0045, .0040, .0012, .004)) for x, b in ((.268, .262), (.312, .262))]          # 舷侧两盏红灯，照 i04
    for x in (-.585, .098, .327): F.plate(m, 'trim', at(x) - .0035, 0, at(x) + .0035, F.B, .0085, .0015)          # 通高的加强肋
    for z in (.006, F.B - .010): F.plate(m, 'trim', 0, z - .0035, F.A, z + .0035, .0065, .0015)          # 上下两道护舷
    tube(m, 'steel', [F.pt(at(x), .012 + .0008 * math.sin(x * 40), .011) for x in [X0 + (X1 - X0) * i / 60 for i in range(61)]], .0024)
    # 船艏南面、北面
    G = Patch(TIPK, K[1], D[1], TIPD); clad(m, G, r, (.27, .25, .25, .23), long=(.05, .10)); [port(m, G, G.A * (.60 + .085 * i), G.B * .66, .0058, lit=i != 1) for i in range(4)]; G.plate(m, 'dark', G.A * .20 - .010, G.B * .80 - .007, G.A * .20 + .010, G.B * .80 + .007, .0022, base=.003); G.plate(m, 'red', G.A * .20 - .0075, G.B * .80 - .0045, G.A * .20 + .0075, G.B * .80 + .0045, .0040, .0012, .004); G.plate(m, 'trim', 0, -.003, G.A, .004, .0065, .0015); G.plate(m, 'trim', 0, G.B - .013, G.A, G.B - .006, .0065, .0015)
    G.ring(m, 'steel', G.A * .33, G.B * .36, .009, .016, .006); G.disc(m, 'dark', G.A * .33, G.B * .36, .009, .0035); bar(m, 'steel', G.pt(G.A * .33, G.B * .34, .010), G.pt(G.A * .33, G.B * .10, .012), .006); [bar(m, 'steel', G.pt(G.A * .33, G.B * .10, .012), G.pt(G.A * .33 + q * .018, G.B * .17, .012), .006) for q in (-1, 1)]          # 锚
    H = Patch(K[4], TIPK, TIPD, D[4]); clad(m, H, r, (.34, .33, .33), rivets=False); clad(m, Patch(K[3], K[4], D[4], D[3]), r, (.34, .33, .33), rivets=False)
    bar(m, 'trim', add(TIPK, (.004, 0, -.01)), add(TIPD, (.002, 0, .012)), .012)          # 艏柱
    # 甲板边上一圈矮舷墙，后半段换栏杆
    E = lambda x, s: (x, s * (hw(x) - .006), ZD); tip = lambda f, s: add(lerp((X0, s * (hw(X0) - .006), ZD), add(TIPD, (.02, 0, 0)), f), (0, 0, 0))
    for s in (-1, 1):
        P = [tip(1, s), tip(.66, s), tip(.33, s), tip(0, s), E(-.44, s)]
        for a, b in zip(P[:-1], P[1:]): bar(m, 'hull3', add(a, (0, 0, .012)), add(b, (0, 0, .012)), .006, .026); bar(m, 'trim', add(a, (0, 0, .026)), add(b, (0, 0, .026)), .010, .004)
        rail(m, [E(-.44, s), E(-.2, s), E(.02, s), E(.335, s)])
def flank(): return Patch((X0, -kw(X0), ZK), (X1, -kw(X1), ZK), (X1, -hw(X1), ZD), (X0, -hw(X0), ZD))


def car(m, x, y, z, a, k='c3', s=1.):
    """装甲车：车头、车厢、六个轮子"""
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v: (x + ca * u * s - sa * v * s, y + sa * u * s + ca * v * s); m.box(k, *T(-.006, 0), z + .005 * s, .030 * s, .015 * s, .0125 * s, a, .93); m.box(k, *T(.0165, 0), z + .005 * s, .012 * s, .0145 * s, .0095 * s, a, .84); m.box('glass', *T(.0185, 0), z + .0105 * s, .009 * s, .0128 * s, .0035 * s, a, .9); m.box('dark', *T(0, 0), z + .003 * s, .044 * s, .012 * s, .003 * s, a)
    for u in (-.015, -.004, .016): m.box('track', *T(u, 0), z, .0082 * s, .0172 * s, .0078 * s, a)
    m.box('trim', *T(-.008, 0), z + .0175 * s, .012 * s, .008 * s, .002 * s, a); m.box('lamp', *T(.0232, .0045), z + .007 * s, .0012, .002, .002, a); m.box('lamp', *T(.0232, -.0045), z + .007 * s, .0012, .002, .002, a)
def container(m, x, y, z, a, k):
    m.box(k, x, y, z, .044, .017, .018, a); ca, sa = math.cos(a), math.sin(a)
    for i in range(9): u = -.019 + i * .00475; m.box(k, x + ca * u + sa * .0088, y + sa * u - ca * .0088, z + .0015, .0022, .0012, .015, a)
    m.box('trim', x, y, z + .0175, .045, .018, .001, a)
def decks(m, r):
    """船身甲板：带黄双线的车道、舱盖、绞盘、集装箱、停着的装甲车、灯杆"""
    z = ZD; Q = random.Random(41)
    # 甲板分成一格一格
    for i in range(17):
        x = -.86 + i * .058; w = hw(max(x, X0)) if x > X0 else hw(X0) * (x - TIPD[0]) / (X0 - TIPD[0]); up = 0 if x > X0 else (X0 - x) / (X0 - TIPD[0]) * (TIPD[2] - ZD)
        x < .0 and bar(m, 'dark', (x, -w * .93, z + up + .0006), (x, w * .93, z + up + .0006), .0016, .0012)
    for y in (-.135, .135): bar(m, 'dark', (-.62, y, z + .0006), (.0, y, z + .0006), .0016, .0012)
    m.box('road', -.325, 0, z, .60, .094, .0030)
    for y in (-.0022, .0022): m.box('yellow', -.325, y, z + .003, .60, .0021, .0004)
    for y in (-.043, .043): m.box('pale', -.325, y, z + .003, .60, .0012, .0004)
    for i in range(6): m.box('yellow', -.628, -.038 + i * .0152, z + .003, .012, .0055, .0004, .7)
    for s in (-1, 1): rail(m, [(-.60, s * .051, z), (-.03, s * .051, z)], .008, .02)
    for u, y, a, k in ((-.50, -.022, 0, 'c3'), (-.42, -.022, 0, 'c3'), (-.12, .022, math.pi, 'c1'), (-.30, .022, math.pi, 'c3')): car(m, u, y, z + .003, a, k)
    for i in range(4): car(m, -.36 + i * .040, .105, z, 1.35, 'c1' if i % 2 else 'c3', .95)          # 北侧停车位
    for i in range(5): m.box('pale', -.38 + i * .040, .105, z, .0011, .045, .0005, -.22)
    # 南侧：两组舱盖、绞盘、集装箱
    for x in (-.55, -.485): m.box('trim', x, -.122, z, .054, .074, .007); [m.box('hull3', x - .013 + .026 * i, -.140 + .035 * j, z + .007, .023, .031, .0025) for i in (0, 1) for j in (0, 1)]
    for i, (x, y, k, n) in enumerate(((-.40, -.100, 'c2', 2), (-.40, -.121, 'c3', 1), (-.40, -.142, 'c1', 2), (-.345, -.103, 'c4', 1), (-.345, -.124, 'c3', 2), (-.29, -.112, 'c1', 1))): [container(m, x + Q.uniform(-.002, .002), y, z + j * .0185, Q.uniform(-.03, .03), k if j == 0 else Q.choice(('c1', 'c3', 'c2'))) for j in range(n)]
    for x, y in ((-.225, -.12), (-.16, -.125)): m.box('hull3', x, y, z, .044, .05, .020, 0, .9); m.box('dark', x, y, z + .020, .034, .038, .001); [m.box('trim', x - .014 + i * .007, y, z + .021, .003, .038, .002) for i in range(5)]
    # 船艏：两座绞盘、系缆桩、一根斜杆
    f = lambda x: (X0 - x) / (X0 - TIPD[0]) * (TIPD[2] - ZD)
    for y in (-.045, .045): m.prism('steel', poly(14, .016, 0, -.715, y), z + f(-.715), z + f(-.715) + .018); m.prism('trim', poly(14, .020, 0, -.715, y), z + f(-.715) + .018, z + f(-.715) + .022); bar(m, 'steel', (-.725, y, z + f(-.725) + .006), (-.93, y * .25, z + f(-.93) + .008), .0035)
    m.box('hull3', -.80, 0, z + f(-.80) - .002, .06, .05, .018, 0, .85); tube(m, 'steel', [(-.985, 0, z + f(-.985)), (-.985, 0, z + f(-.985) + .075)], .0022); m.box('red', -.985, 0, z + f(-.985) + .075, .016, .016, .016)
    for x in (-.52, -.34, -.16):          # 灯杆：灯头朝着车道
        tube(m, 'steel', [(x, .060, z), (x, .060, z + .060), (x, .048, z + .066)], .0016, 6); m.box('lamp', x, .044, z + .0635, .010, .010, .0022)


def bridge(m, r):
    """舰桥：三层往上收，顶上一圈窗，雷达桅；车道从底下的门洞钻过去"""
    z = ZD; Q = random.Random(9)
    def tier(x0, x1, y0, y1, z0, z1, rows, top='deck2', lean=.0):
        P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; m.prism('hull2', P, z0, z1); F = Patch((x0, y0 - .0003, z0), (x1, y0 - .0003, z0), (x1, y0 - .0003, z1), (x0, y0 - .0003, z1)); clad(m, F, Q, rows, long=(.04, .08)); W = Patch((x0 - .0003, y1, z0), (x0 - .0003, y0, z0), (x0 - .0003, y0, z1), (x0 - .0003, y1, z1)); clad(m, W, Q, rows, long=(.05, .09), rivets=False); m.box(top, (x0 + x1) / 2, (y0 + y1) / 2, z1, x1 - x0 + .012, y1 - y0 + .012, .006); rail(m, [(x0, y0, z1 + .006), (x1, y0, z1 + .006), (x1, y1, z1 + .006), (x0, y1, z1 + .006), (x0, y0, z1 + .006)], .010, .016); return F, W
    F, W = tier(.0, .30, -.175, .175, z, z + .135, (.5, .5)); windows(m, F, .092, .106, .014, .165, 12, Q); louvre(m, F, .195, .03, .275, .085, 6); door(m, F, .10, .004); door(m, F, .045, .004); pipes(m, F, Q, .13, .29, (.118, .110), .0028)
    m.box('dark', -.0005, 0, z, .004, .100, .062); m.box('lamp', -.004, 0, z + .066, .004, .080, .004); m.box('yellow', -.003, 0, z + .072, .003, .106, .007); [m.box('dark', -.0050, -.046 + i * .0154, z + .072, .002, .007, .007, 0) for i in range(7)]
    F, W = tier(.035, .27, -.130, .135, z + .141, z + .245, (.5, .5)); windows(m, F, .060, .074, .012, .222, 16, Q, .7); door(m, F, .06, .004); ladder(m, F, .205, .002, .10, c=.006)
    # 驾驶室：往外挑，斜窗
    x0, x1, y0, y1, a, b = .065, .245, -.115, .10, z + .251, z + .320; m.prism('hull3', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], a, a + .022); V = [(x0 - .006, y0 - .006, a + .022), (x1 + .006, y0 - .006, a + .022), (x1 + .006, y1, a + .022), (x0 - .006, y1, a + .022), (x0 - .016, y0 - .018, b), (x1 + .010, y0 - .018, b), (x1 + .010, y1, b), (x0 - .016, y1, b)]; m.add('hull2', V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    F = Patch(V[0], V[1], V[5], V[4]); windows(m, F, .012, .036, .006, F.A - .006, 13, Q, 1.1); F = Patch(V[3], V[0], V[4], V[7]); windows(m, F, .012, .036, .006, F.A - .006, 9, Q, 1.1); m.box('deck2', (x0 + x1) / 2, -.01, b, .215, .245, .006); rail(m, [(x0 - .012, y0 - .014, b + .006), (x1 + .006, y0 - .014, b + .006), (x1 + .006, y1, b + .006)], .009)
    # 雷达桅、烟囱、天线
    b += .006; m.box('hull3', .12, .02, b, .05, .05, .030, 0, .8); truss(m, 'steel', (.12, .02, b + .02), (.12, .02, 1.155), (.036, .014), 7, .0036); m.box('trim', .12, .02, b + .115, .075, .05, .004); m.box('pale', .12, -.012, b + .125, .085, .008, .020, .25); m.box('trim', .12, .02, 1.085, .055, .012, .003); m.box('pale', .12, .012, 1.09, .058, .006, .012, -.3); tube(m, 'steel', [(.12, .02, 1.15), (.12, .02, 1.20)], .0016, 6); m.box('red', .12, .02, 1.192, .018, .018, .018)
    for x, h in ((.095, .045), (.148, .06)): tube(m, 'steel', [(x, .02, b + .118), (x, .02, b + .118 + h)], .0012, 5)
    for x, y, q in ((.205, .055, .017), (.185, -.06, .012)): m.prism('pale', poly(14, q, 0, x, y), b, b + .010, .9); [m.prism('pale', poly(14, q * math.cos(t0), 0, x, y), b + .010 + q * math.sin(t0), b + .010 + q * math.sin(t1), math.cos(t1) / max(.02, math.cos(t0))) for t0, t1 in ((0, .5), (.5, .95), (.95, 1.35))]
    m.prism('hull3', [(.235, .015), (.292, .015), (.300, .09), (.232, .09)], z + .14, z + .385, .82); m.prism('dark', [(.240, .024), (.285, .024), (.291, .08), (.238, .08)], z + .380, z + .388); m.prism('yellow', [(.2325, .012), (.2935, .012), (.3015, .093), (.2300, .093)], z + .315, z + .335, .985)


def arm(m, r):
    """伸向西北的削角长臂：末端一盏红灯，垂一根缆。不能再长：近景上左边就是“359号基地”和它后面的箭头"""
    a, b = (.03, .150, .765), (-.405, .218, .780); d = unit(sub(b, a)); L = size(sub(b, a)); u = unit(cross(d, (0, 0, 1))); u = u if u[1] < 0 else mul(u, -1); v = (0, 0, 1); Q = random.Random(77)
    S = [(0, .070, -.068, .060), (.10, .070, -.072, .060), (.60, .066, -.066, .058), (.80, .062, -.056, .056), (.93, .046, -.018, .050), (1., .026, .012, .038)]; R = []
    for f, w, lo, hi in S: c = lerp(a, b, f); R.append([add(add(c, u, i * w), v, j) for i, j in ((1, lo), (1, hi * .45), (.72, hi), (-.72, hi), (-1, hi * .45), (-1, lo))])
    for p, q in zip(R[:-1], R[1:]): m.add('hull', p + q, [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in (0,)]); m.add('hull2', p + q, [(i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6)[::-1] for i in range(1, 6)])
    m.add('hull3', R[-1], [tuple(range(6))]); m.add('hull3', R[0], [tuple(range(6))[::-1]])
    for (p, q), n in zip(zip(R[:4], R[1:5]), (2, 9, 4, 2)): P = Patch(q[0], p[0], p[1], q[1]); clad(m, P, Q, (1.,), long=(.05, .085), rivets=n > 1); T = Patch(q[2], p[2], p[3], q[3]); clad(m, T, Q, (.5, .5), keys=(('deck2', 1), ('hull3', 1)), long=(.06, .12), rivets=False)
    P = Patch(R[2][0], R[1][0], R[1][1], R[2][1]); [P.plate(m, 'dark', P.A * f - .022, P.B * .30, P.A * f + .022, P.B * .74, .0036) for f in (.17, .39, .61, .83)]; [[P.plate(m, 'trim', P.A * f - .0205 + i * .0095, P.B * .32, P.A * f - .0178 + i * .0095, P.B * .72, .0044) for i in range(5)] for f in (.17, .39, .61, .83)]
    rail(m, [add(lerp(a, b, .10), add(mul(u, .046), (0, 0, .060))), add(lerp(a, b, .84), add(mul(u, .044), (0, 0, .056)))], .009, .02); tube(m, 'pipe', [add(lerp(a, b, f), add(mul(u, .012), (0, 0, .062))) for f in (.04, .3, .6, .82)], .0036)
    e = lerp(a, b, .93); m.box('red', e[0] - .01, e[1] - .03, e[2] + .044, .020, .020, .017); bar(m, 'trim', add(e, (0, 0, -.03)), add(e, (0, 0, -.055)), .022); tube(m, 'steel', [add(e, (0, 0, -.05)), add(e, (0, 0, -.38))], .0022, 6); m.box('yellow', e[0], e[1], e[2] - .425, .020, .014, .035); tube(m, 'steel', [add(e, (0, 0, -.425)), add(e, (.008, 0, -.440)), add(e, (.004, 0, -.452)), add(e, (-.006, 0, -.448))], .0028, 6)
    m.box('hull3', .045, .148, .70, .085, .13, .115, -.18); [tube(m, 'steel', [(.12, .02, 1.05), add(lerp(a, b, f), (0, 0, .06))], .0016, 5) for f in (.40, .74)]          # 根部的座和两根拉索


def platform(m, r):
    """采矿作业平台：甲板、底下的机器舱、一圈桁架梁、四组履带、挑出去的几层走台"""
    Q = random.Random(23); x0, x1, y0, y1 = .30, .945, -.335, .420; zt = .46
    for x, y, g in ((.445, -.205, -.285), (.800, -.205, -.245), (.445, .285, -.25), (.800, .285, -.25)): truck(m, x, y, g, Q)
    m.box('hull2', (x0 + x1) / 2, .055, .15, .60, .60, .25); m.box('under', (x0 + x1) / 2, .055, .11, .54, .54, .05); m.box('deck', (x0 + x1) / 2, (y0 + y1) / 2, zt - .035, x1 - x0, y1 - y0, .035)
    F = Patch((.3225, -.2455, .15), (.9225, -.2455, .15), (.9225, -.2455, .40), (.3225, -.2455, .40)); clad(m, F, Q, (.34, .33, .33), long=(.05, .10)); windows(m, F, .150, .166, .03, .20, 10, Q, .8); louvre(m, F, .235, .10, .315, .20, 8); louvre(m, F, .02, .035, .085, .10, 6); door(m, F, .125, .020); door(m, F, .36, .020); pipes(m, F, Q, .10, .40, (.225, .215, .205), .0034); [port(m, F, .40 + i * .034, .165, lit=i % 3 != 1) for i in range(5)]
    E = Patch((.9225, -.245, .15), (.9225, .355, .15), (.9225, .355, .40), (.9225, -.245, .40)); clad(m, E, Q, (.5, .5), rivets=False)
    # 甲板边梁：正面一圈桁架
    S = Patch((x0, y0, .395), (x1, y0, .395), (x1, y0, zt), (x0, y0, zt)); S.plate(m, 'hull3', 0, .035, S.A, S.B, .004, .0012); [S.rivet(m, 'trim', .008 + i * .0125, .056, .0013, .004) for i in range(int(S.A / .0125))]; S.plate(m, 'yellow', .0, .0405, .30, .0500, .0044, .0002); [S.shape(m, 'dark', [(.012 + i * .020, .0405), (.022 + i * .020, .0405), (.030 + i * .020, .0500), (.020 + i * .020, .0500)], .0002, .0045) for i in range(13)]
    for y in (y0 + .012, y0 + .085): bar(m, 'trim', (x0, y, .345), (x1, y, .345), .010, .012); [bar(m, 'trim', (x0 + .0405 * i, y, .345 if i % 2 else .425), (x0 + .0405 * (i + 1), y, .425 if i % 2 else .345), .007) for i in range(16)]
    for i in range(9): bar(m, 'trim', (x0 + .02 + i * .076, y0 + .012, .345), (x0 + .02 + i * .076, -.245, .290), .008)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1))): rail(m, [(*a, zt), (*b, zt)], .012, .018)
    # 南边、东边挑出去的走台，一层比一层低
    def ledge(a0, a1, b0, b1, z, sides, legs=True):
        m.box('deck2', (a0 + a1) / 2, (b0 + b1) / 2, z - .008, a1 - a0, b1 - b0, .008); m.box('trim', (a0 + a1) / 2, b0 + .002, z - .014, a1 - a0, .005, .016); rail(m, [(p, q, z) for p, q in sides], .012, .015); n = max(2, round((a1 - a0) / .07)); [bar(m, 'trim', (a0 + .006 + (a1 - a0 - .012) * i / n, b0 + .008, z - .010), (a0 + .006 + (a1 - a0 - .012) * i / n, min(b1 + .02, -.24), z - .070), .006) for i in range(n + 1)]
    ledge(.560, .985, -.400, -.335, .335, [(.56, -.34), (.56, -.40), (.985, -.40), (.985, -.30)]); ledge(.690, 1.030, -.355, -.245, .215, [(.69, -.25), (.69, -.355), (1.03, -.355), (1.03, -.20)]); ledge(.945, 1.030, -.300, .280, .335, [(1.03, -.30), (1.03, .28)]); 
    for (a, b, c), (d, e, f) in (((.60, -.345, .335), (.70, -.345, .455)), ((.80, -.300, .215), (.90, -.300, .335))):          # 层与层之间的斜梯
        [bar(m, 'steel', (a, b + s * .008, c), (d, e + s * .008, f), .0022, .006) for s in (-1, 1)]; [m.box('trim', a + (d - a) * i / 14, b, c + (f - c) * i / 14, .007, .015, .0012) for i in range(1, 14)]; rail(m, [(a, b - .008, c), (d, e - .008, f)], .011, .02)
    for x in (.60, .74, .88, .97): m.box('lamp', x, -.398, .322, .012, .006, .003)
    m.box('red', 1.026, -.35, .222, .018, .018, .018); m.box('red', .940, y0, zt + .012, .017, .017, .017)
    top(m, zt)


def top(m, z):
    """平台甲板上：井架、钻杆、泥浆罐、传送带、成对的斜吊臂、车道接过来的一段"""
    Q = random.Random(31); m.box('road', .62, -.265, z, .64, .078, .003); [m.box('yellow', .62, -.265 + s * .002, z + .003, .64, .0020, .0004) for s in (-1, 1)]; [m.box('pale', .62, -.265 + s * .036, z + .003, .64, .0012, .0004) for s in (-1, 1)]; car(m, .43, -.283, z + .003, 0, 'c3'); car(m, .50, -.283, z + .003, 0, 'c1'); car(m, .82, -.247, z + .003, math.pi, 'c3')
    for i in range(12): m.box('dark', .33 + i * .055, .05, z + .0002, .0016, .70, .0010)
    # 井架
    x, y = .640, .125; m.box('hull2', x, y, z, .200, .185, .050); m.box('deck2', x, y, z + .050, .215, .20, .006); rail(m, [(x - .105, y - .098, z + .056), (x + .105, y - .098, z + .056), (x + .105, y + .098, z + .056)], .010); W = Patch((x - .1, y - .0930, z), (x + .1, y - .0930, z), (x + .1, y - .0930, z + .05), (x - .1, y - .0930, z + .05)); clad(m, W, Q, (1.,), long=(.04, .07)); door(m, W, .05, .004, base=.003); louvre(m, W, .10, .012, .17, .040, 4, .003)
    truss(m, 'steel', (x, y, z + .056), (x, y, 1.125), (.150, .046), 9, .0062); m.box('trim', x, y, 1.122, .066, .066, .012); rail(m, [(x - .033, y - .033, 1.134), (x + .033, y - .033, 1.134), (x + .033, y + .033, 1.134), (x - .033, y + .033, 1.134), (x - .033, y - .033, 1.134)], .010, .012); m.box('hull3', x, y, 1.134, .030, .030, .022); m.box('red', x, y - .012, 1.156, .018, .018, .018); tube(m, 'steel', [(x, y, z + .05), (x, y, 1.12)], .0055); m.box('yellow', x, y, .87, .036, .030, .045); m.box('hull3', x, y, .66, .058, .05, .018)
    for q in (-.02, .02): tube(m, 'steel', [(x + q, y, .91), (x + q * .5, y, 1.12)], .0016, 5)
    m.box('lamp', x - .055, y - .072, z + .072, .012, .008, .008); m.box('lamp', x + .058, y - .072, z + .072, .012, .008, .008)
    # 罐、管子
    for i, (a, b, q, h) in enumerate(((.40, .330, .040, .085), (.49, .335, .036, .105), (.40, .235, .030, .070))): m.prism('hull3', poly(20, q, 0, a, b), z, z + h); m.prism('trim', poly(20, q * 1.03, 0, a, b), z + h * .48, z + h * .54); m.prism('deck2', poly(20, q, 0, a, b), z + h, z + h + .012, .35); ladder(m, Patch((a - .02, b - q, z), (a + .02, b - q, z), (a + .02, b - q, z + h), (a - .02, b - q, z + h)), .02, .002, h)
    [tube(m, 'pipe', [(.40, .20, z + .012 + k * .009), (.40 + .02 * k, .10, z + .012 + k * .009), (.54, .10 - k * .014, z + .012 + k * .009), (.57, .10 - k * .014, z + .012 + k * .009)], .0042) for k in range(3)]
    # 机房、散热格栅
    m.box('hull2', .400, .015, z, .150, .150, .070); W = Patch((.325, -.0605, z), (.475, -.0605, z), (.475, -.0605, z + .07), (.325, -.0605, z + .07)); clad(m, W, Q, (.5, .5), long=(.035, .07)); windows(m, W, .042, .054, .01, .085, 5, Q, .8); door(m, W, .120, .003); m.box('deck2', .400, .015, z + .070, .158, .158, .005)
    for i in range(3): m.prism('trim', poly(16, .019, 0, .355 + i * .045, .035), z + .075, z + .087); m.prism('dark', poly(16, .015, 0, .355 + i * .045, .035), z + .0872, z + .0876); [m.box('trim', .355 + i * .045, .035, z + .0876, .034, .002, .001, t) for t in (0, 1.05, 2.1)]
    # 集装箱和料堆
    for a, b, k in ((.86, -.10, 'c2'), (.86, -.121, 'c1'), (.86, -.142, 'c3'), (.81, -.11, 'c3'), (.81, -.131, 'c4')): container(m, a, b, z, 0, k); Q.random() < .5 and container(m, a, b, z + .0185, .02, Q.choice(('c1', 'c3')))
    for i in range(9): tube(m, 'rust' if i % 3 else 'steel', [(.545, -.06 - i * .0085, z + .005), (.715, -.06 - i * .0085, z + .005)], .0038, 7)
    # 成对的斜吊臂：从东北角的转台举出去
    a = (.800, .300, z); m.prism('hull3', poly(20, .062, 0, a[0], a[1]), z, z + .030); m.prism('trim', poly(20, .052, 0, a[0], a[1]), z + .030, z + .042); m.box('hull2', a[0], a[1], z + .042, .085, .110, .060, .25); m.box('win', a[0] - .024, a[1] - .056, z + .068, .022, .003, .018, .25)
    d = (.275, .040, .265)
    for s in (-1, 1):
        p = (a[0] + .02 - s * .010, a[1] + s * .034, z + .075); q = add(p, d); Lp = add(p, mul(d, -.16)); bar(m, 'hull', Lp, q, .026, .044); bar(m, 'trim', add(Lp, (0, 0, .023)), add(q, (0, 0, .023)), .030, .005); bar(m, 'trim', add(Lp, (0, 0, -.021)), add(q, (0, 0, -.021)), .030, .005)
        [bar(m, 'trim', add(add(p, d, f), (-.004, -.0145, -.018)), add(add(p, d, f), (.006, -.0145, .018)), .003) for f in (.1, .25, .4, .55, .7, .85)]
    for f in (.30, .62, .94): c = add((a[0] + .02, a[1], z + .075), d, f); bar(m, 'trim', add(c, (-.010, .034, 0)), add(c, (.010, -.034, 0)), .012)
    e = add((a[0] + .02, a[1], z + .075), d, .97); m.box('red', e[0], e[1], e[2] + .024, .018, .018, .018); tube(m, 'steel', [e, add(e, (0, 0, -.30))], .0018, 6); m.box('yellow', e[0], e[1], e[2] - .325, .016, .012, .026)


def build(m):
    r = random.Random(12); hull(m, r); arch(m, r); decks(m, r); bridge(m, r); arm(m, r); platform(m, r)

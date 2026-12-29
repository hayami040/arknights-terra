"""神社：御机城北郊林子里、结缘的那座。照官方图 references/near/higashi/Avg_bg_64_g7_jinja_indoor.png 搭：
大弧线的两坡屋面，山墙朝东南，檐下一条粗稻草绳；架空木台一圈栏杆；左边一间暗红的尖顶侧殿和一棵红树；右边一棵高柏；白砂地上耙出一圈圈砂纹。
太阳在北偏东 20 度、高 17 度：砂地的北偏东方向（东北角的屋和树）压低，光才照得进来。
红树在侧殿左后方、池塘在东南；砂地伸到半径 0.88 左右，旁边的地形从 0.95 以外再抬高，才不会盖住砂地和池塘。"""
from citykit import *
MAT = {'roof': ('#d2d0c7', .42, 0), 'roof2': ('#e0ddd5', .40, 0), 'roof3': ('#c9b6b0', .45, 0), 'roof4': ('#bdb7ac', .45, 0), 'rim': ('#f7f6f5', .5, 0), 'fascia': ('#7d7166', .7, 0), 'under': ('#28231c', .9, 0), 'rafter': ('#a8988a', .8, 0),
       'wood': ('#4b4339', .8, 0), 'woodd': ('#2f2a22', .85, 0), 'woodl': ('#6e6255', .75, 0), 'board': ('#5b5046', .75, 0), 'rail': ('#d3c1b3', .7, 0), 'floor': ('#665a4d', .7, 0), 'panel': ('#a79d92', .8, 0), 'plaster': ('#c4bbb0', .8, 0), 'glow': ('#fff0d6', .7, 1.2),
       'redw': ('#8a403e', .75, 0), 'redd': ('#4a2826', .85, 0), 'redr': ('#8a5a55', .5, 0), 'redr2': ('#734641', .5, 0), 'straw': ('#e4d2b2', .9, 0), 'straw2': ('#b39a76', .9, 0),
       'sand': ('#efe7db', .9, 0), 'sand2': ('#cbbfb0', .9, 0), 'path': ('#cdbaa6', .6, 0), 'path2': ('#bcb1aa', .55, 0), 'path3': ('#b09f8f', .6, 0), 'stone': ('#d6c8b8', .8, 0), 'stoned': ('#9a8d80', .85, 0), 'rock': ('#7c786c', .85, 0), 'rock2': ('#97917f', .85, 0),
       'moss': ('#4c5222', .95, 0), 'moss2': ('#5f6c38', .95, 0), 'moss3': ('#7b8e60', .95, 0), 'soil': ('#3a3524', .95, 0), 'water': ('#2f3a30', .15, 0), 'koi': ('#d8602c', .5, .15), 'lily': ('#d7c95e', .7, .1), 'pad': ('#66784a', .7, 0),
       'ced0': ('#2c2a20', .95, 0), 'ced1': ('#38382a', .95, 0), 'ced2': ('#474c26', .95, 0), 'ced3': ('#66733f', .9, 0), 'bark': ('#4a4036', .9, 0), 'pale': ('#cfc4ae', .8, 0), 'pale2': ('#8f8674', .8, 0),
       'leaf': ('#c1494a', .8, .04), 'leaf2': ('#a3403d', .85, .03), 'leaf3': ('#d9a7a0', .8, .05), 'leaf4': ('#d2706b', .8, .05), 'leaf5': ('#f0d3cc', .8, .03), 'leafd': ('#6e2c2c', .9, .02),
       'fol': ('#3f4a22', .95, 0), 'fol2': ('#5d6b34', .95, 0), 'fol3': ('#7b8e60', .95, 0), 'fol4': ('#93a068', .95, 0)}

# ── 小工具 ───────────────────────────────────────
_h = random.Random(71); _T = [_h.random() for _ in range(4096)]
def _l(i, j, s): return _T[(i * 73 + j * 179 + s * 911) & 4095]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (_l(i, j, s) * (1 - u) + _l(i + 1, j, s) * u) * (1 - v) + (_l(i, j + 1, s) * (1 - u) + _l(i + 1, j + 1, s) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .6 + vn(x * 2.1, y * 2.1, s + 1) * .4
def sm(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def tube(m, k, P, R, n=6):
    """沿折线的一根圆管，粗细逐点给"""
    V = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = [b[j] - a[j] for j in (0, 1, 2)]; L = math.sqrt(sum(q * q for q in d)) or 1; d = [q / L for q in d]; u = (d[1], -d[0], 0) if abs(d[2]) < .95 else (1, 0, 0); L = math.sqrt(sum(q * q for q in u)) or 1; u = [q / L for q in u]; w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        V += [tuple(p[j] + R[i] * (math.cos(6.2832 * q / n) * u[j] + math.sin(6.2832 * q / n) * w[j]) for j in (0, 1, 2)) for q in range(n)]
    m.add(k, V, [(i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q) for i in range(len(P) - 1) for q in range(n)] + [tuple(range(n)), tuple(range(len(V) - n, len(V)))])
class Fr:
    """一栋房子自己的坐标：X 顺着屋脊（+X 是朝外的山墙），Y 往两边坡"""
    def __init__(s, m, x, y, deg, z=0): s.m, s.x, s.y, s.a, s.z = m, x, y, math.radians(deg), z; s.c, s.s = math.cos(s.a), math.sin(s.a)
    def p(s, X, Y, Z): return s.x + s.c * X - s.s * Y, s.y + s.s * X + s.c * Y, s.z + Z
    def box(s, k, X, Y, z, w, d, h, t=1.0): x, y, z = s.p(X, Y, z); s.m.box(k, x, y, z, w, d, h, s.a, t)
    def beam(s, k, p, q, w, h): s.m.beam(k, s.p(*p), s.p(*q), w, h)
    def strip(s, k, A, B):
        """两条折线之间的一条面"""
        n = len(A); s.m.add(k, [s.p(*q) for q in A] + [s.p(*q) for q in B], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])

# ── 屋顶：往里凹的弧线，到檐口往外撇 ─────────────
class Roof:
    def __init__(s, f, L, D, ze, H, pw=2.2, mix=.88, sag=.022, ext=.05, th=.022, tones=('roof', 'roof2', 'roof3', 'roof4'), seed=1, rim=.022, X0=0): s.f, s.L, s.D, s.ze, s.H, s.pw, s.mix, s.sag, s.ext, s.th, s.tones, s.seed, s.rim, s.X0 = f, L, D, ze, H, pw, mix, sag, ext, th, tones, seed, rim, X0
    def z(s, t, q): return s.ze + s.H * (s.mix * (1 - q) ** s.pw + (1 - s.mix) * (1 - q)) + s.sag * abs(t) ** 2.6 * (1 - .35 * q)
    def P(s, t, q, side, dz=0): return s.X0 + t * s.L / 2 * (1 + s.ext * (1 - q)), side * q * s.D / 2, s.z(t, q) + dz
    def build(s, gables=(1,), board=.036, inset=.075, wall=.62, gk='woodd', bk='board', raf=.036):
        f, ns = s.f, 11; nx = max(6, int(s.L / .0155)); Q = [(i / ns) ** .92 for i in range(ns + 1)]; T = [-1 + 2 * i / nx for i in range(nx + 1)]; A, B, C, E = s.tones
        for side in (-1, 1):
            for i in range(nx):
                for j in range(ns):
                    o = vn(i * 1.7, side, s.seed + 9) * .5; e = vn(i * .55 + 5 * side, Q[j] * 1.1 + o, s.seed) * .7 + vn(i * 1.31, Q[j] * 1.6 + o * 3, s.seed + 5) * .3; k = B if e > .66 else C if e < .27 else E if e < .38 else A
                    f.m.add(k, [f.p(*s.P(T[i], Q[j], side)), f.p(*s.P(T[i + 1], Q[j], side)), f.p(*s.P(T[i + 1], Q[j + 1], side)), f.p(*s.P(T[i], Q[j + 1], side))], [(0, 1, 2, 3)])
            for i in range(nx): f.strip('under', [s.P(T[i], q, side, -s.th) for q in Q], [s.P(T[i + 1], q, side, -s.th) for q in Q])
            w = s.rim; tr = 1 - 2 * w / s.L                                                          # 亮边：山墙两条、檐口一条，都比屋面高一点
            for e in (-1, 1):
                O = [s.P(e, q, side, .007) for q in Q]; f.strip('rim', O, [s.P(e * tr, q, side, .007) for q in Q]); f.strip('rim', O, [s.P(e, q, side, -.006) for q in Q]); f.strip('fascia', [s.P(e, q, side, -.006) for q in Q], [s.P(e, q, side, -s.th - .004) for q in Q]); f.strip('fascia', [s.P(e * tr, q, side, .007) for q in Q], [s.P(e * tr, q, side, -.002) for q in Q])
            O = [s.P(t, 1, side, .004) for t in T]; f.strip('rim', O, [s.P(t, 1 - 2 * w * .8 / s.D, side, .005) for t in T]); f.strip('rim', O, [s.P(t, 1, side, -.005) for t in T]); f.strip('fascia', [s.P(t, 1, side, -.005) for t in T], [s.P(t, 1, side, -s.th - .004) for t in T])
            if raf:
                n = int(s.L * .94 / raf)
                for i in range(n): t = -.94 + 1.88 * (i + .5) / n; x, y, z = s.P(t, .955, side, -s.th - .016); f.box('rafter', x, y, z, .014, .030, .013)
            for e in gables:                                                                         # 破风板：跟着弧线走的一条厚板
                U = [s.P(e, q, side, -s.th) for q in Q]; U = [(x - e * .014, y, z) for x, y, z in U]; D_ = [(x, y, z - board * (1.15 - .45 * q)) for (x, y, z), q in zip(U, Q)]; f.strip(bk, U, D_); f.strip('woodl', D_, [(x - e * .018, y, z) for x, y, z in D_]); f.strip('woodd', [(x - e * .018, y, z) for x, y, z in U], [(x - e * .018, y, z) for x, y, z in D_])
        for e in gables:                                                                             # 山墙里面那片三角
            X = s.X0 + e * (s.L / 2 - inset); qs = [q * wall for q in (0, .12, .25, .4, .55, .7, .85, 1)]; top = [(X, sd * q * s.D / 2, s.z(e * .8, q) - s.th) for sd, L_ in ((-1, qs[::-1]), (1, qs[1:])) for q in L_]; f.strip(gk, top, [(x, y, s.ze - .03) for x, y, z in top])
    def ridge(s, k='rim', w=.030, h=.026, horn=.05):
        """屋脊压一条厚脊，两头各一块鬼瓦，正殿的再斜着挑出一根"""
        T = [-1 + i / 6 for i in range(13)]; f = s.f; P = [s.P(t, 0, 1, -.006) for t in T]
        for a, b in zip(P, P[1:]): f.beam('fascia', a, b, w, h * .55); f.beam(k, (a[0], a[1], a[2] + h * .55), (b[0], b[1], b[2] + h * .55), w * 1.2, h * .45)
        for e in (-1, 1): x, y, z = P[-1 if e > 0 else 0]; f.box('woodl', x - e * .010, 0, z - .016, .024, w * 1.6, h + .024); f.box(k, x - e * .010, 0, z + h + .008, .030, w * 1.8, .008); horn and f.beam(k, (x - e * .02, 0, z + h + .012), (x + e * horn, 0, z + h + .040), .016, .013)

# ── 正殿 ─────────────────────────────────────────
AX = -64                                                                                              # 屋脊的朝向：正殿的山墙朝南偏东 26 度
HC = (-.14, .17)
def hall(m):
    f = Fr(m, *HC, AX, .03); L, D, ze, H = .66, .58, .20, .235; fl = .072; R = Roof(f, L, D, ze, H, seed=3, sag=.026); R.build(gables=(1, -1), board=.044, inset=.058, wall=.66); R.ridge()
    W, B = L + .03, D + .055; r = random.Random(4)                                                                                         # 木台比屋檐还宽一点，从上面看得见一圈栏杆
    f.box('floor', 0, 0, fl - .014, W, B, .014); [f.box('woodl', 0, s * B / 2, fl - .026, W + .01, .014, .026) for s in (-1, 1)]; [f.box('woodl', s * W / 2, 0, fl - .026, .014, B, .026) for s in (-1, 1)]; f.box('under', 0, 0, -.02, W * .9, B * .86, fl)
    for i in range(12):
        X = -W / 2 + .012 + (W - .024) * i / 11; [f.box('woodd', X, s * (B / 2 - .006), -.03, .018, .018, fl + .006) for s in (-1, 1)]
    for i in range(1, 9): [f.box('woodd', s * (W / 2 - .006), -B / 2 + B * i / 9, -.03, .018, .018, fl + .006) for s in (-1, 1)]
    def rail(p, q, n):
        for z in (.022, .044): f.beam('rail', (*p, fl + z), (*q, fl + z), .013, .009 if z < .04 else .012)
        for i in range(n + 1): t = i / n; f.box('rail', p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, fl, .016, .016, .056 + (.022 if i in (0, n) else 0))
    e = .008; gap = .095; rail((-W / 2 + e, -B / 2 + e), (W / 2 - e, -B / 2 + e), 11); rail((-W / 2 + e, B / 2 - e), (W / 2 - e, B / 2 - e), 11); rail((W / 2 - e, -B / 2 + e), (W / 2 - e, -gap), 4); rail((W / 2 - e, gap), (W / 2 - e, B / 2 - e), 4); rail((-W / 2 + e, -B / 2 + e), (-W / 2 + e, B / 2 - e), 9)
    for i in range(4): f.box('stone' if i % 2 else 'path2', W / 2 + .018 + i * .024, 0, -.02, .026, gap * 2, fl + .010 - i * .020)          # 正面台阶
    xf = L / 2 - .068; b = D * .56; x0 = -L / 2 + .06; h = ze - fl + .03; w = xf - .05 - x0; X0 = (xf - .05 + x0) / 2; n = 8                 # 屋身：柱子之间嵌白板和木板，最前面一间敞着
    f.box('woodd', X0, 0, fl, w, b - .02, h)
    for s in (-1, 1):
        for i in range(n + 1): f.box('wood', x0 + w * i / n, s * b / 2, fl, .018, .018, h)
        f.box('wood', X0, s * b / 2, fl + h * .62, w, .016, .012); f.box('woodl', X0, s * b / 2, fl + .004, w, .016, .010)
        for i in range(n):
            X = x0 + w * (i + .5) / n; f.box('panel' if i % 4 != 2 else 'wood', X, s * (b / 2 - .006), fl + .016, w / n - .020, .008, h * .62 - .018); f.box('plaster', X, s * (b / 2 - .006), fl + h * .62 + .013, w / n - .020, .008, h * .38 - .03)
            if (i, s) in ((5, -1), (1, -1), (6, 1)): f.box('glow', X, s * (b / 2 - .001), fl + .024, w / n - .036, .008, h * .40)
    for y in (-.165, -.062, .062, .165): f.box('wood', xf, y, fl, .024, .024, h + (.05 if abs(y) < .1 else 0)); f.box('woodl', xf + .006, y, ze - .004, .034, .040, .014)          # 山墙这一面：四根柱、横梁、斗拱
    f.box('woodl', xf + .006, 0, ze + .010, .024, .40, .020); f.box('woodl', xf + .010, 0, ze + .078, .02, .235, .016); f.box('woodl', xf + .010, 0, ze + .03, .018, .024, .17); [f.beam('woodl', (xf + .012, s * .015, ze + .150), (xf + .012, s * .105, ze + .09), .014, .014) for s in (-1, 1)]; [f.box('rail', xf + .018, s * .066, ze + .032, .016, .026, .030) for s in (-1, 1)]
    f.box('wood', xf - .046, 0, fl, .01, .22, h * .80); f.box('under', xf - .040, 0, fl, .006, .055, h * .7); [f.box('glow', xf - .040, s * .068, fl + .02, .006, .034, h * .34) for s in (-1, 1)]; [f.box('woodd', xf - .044, s * .150, fl, .012, .08, h) for s in (-1, 1)]
    f.m.add('woodl', [f.p(L / 2 + .012, y, R.z(1, 0) - .026 - z) for y, z in ((-.022, 0), (.022, 0), (.034, .044), (0, .084), (-.034, .044))], [(0, 1, 2, 3, 4)])                       # 破风板正中的悬鱼
    xr = L / 2 - .022; N = 26; zr = lambda t: ze + .010 - .034 * (1 - t * t); g = lambda t: .011 + .017 * max(0, 1 - t * t) ** .7            # 稻草绳：中间粗两头细，一股深一股浅，挂四个大穗子
    for q, k in ((0, 'straw'), (1, 'straw'), (2, 'straw2')):                                                                                # 三股拧成一根
        P, Q = [], []
        for i in range(61): t = -1 + i / 30; e = t * 13 + q * 2.0944; P.append(f.p(xr + .50 * g(t) * math.cos(e), t * .185, zr(t) + .50 * g(t) * math.sin(e))); Q.append(g(t) * .66)
        tube(m, k, P, Q, 6)
    for j, t in enumerate((-.60, -.20, .20, .60)):
        x, y, z = xr + .016, t * .185, zr(t) - .012; tube(m, 'straw', [f.p(x, y, z), f.p(x, y, z - .026), f.p(x + .002, y, z - .070), f.p(x + .002, y, z - .076)], [.010, .014, .027, .019], 8); tube(m, 'straw2', [f.p(x, y, z - .016), f.p(x, y, z - .026)], [.0165, .0175], 8)
def side(m):
    """西边暗红的侧殿：尖的凹弧顶"""
    f = Fr(m, *Fr(m, *HC, AX).p(-.005, -.485, 0)[:2], AX + 4, .03); R = Roof(f, .30, .31, .14, .25, pw=3.0, mix=.95, sag=.012, tones=('redr', 'redr', 'redr2', 'redr2'), seed=8, rim=.018); R.build(gables=(1, -1), board=.030, inset=.05, wall=.7, gk='redd', bk='redw', raf=.036); R.ridge(w=.022, h=.016, horn=0)
    f.box('redw', 0, 0, -.02, .22, .19, .17); f.box('redd', .112, 0, 0, .006, .07, .11)
    for i in range(5): [f.box('redd', -.11 + .055 * i, s * .096, 0, .014, .014, .15) for s in (-1, 1)]
    for y in (-.09, .09): f.box('redd', .112, y, 0, .016, .016, .15)
    f.box('floor', .145, 0, -.02, .06, .20, .035)
def rear(m):
    """后殿：小一号，压在正殿右后方；山墙同一个朝向"""
    f = Fr(m, .20, .60, AX, .03); R = Roof(f, .36, .32, .16, .165, pw=2.3, seed=12, rim=.018, sag=.016); R.build(gables=(1, -1), board=.028, inset=.06, wall=.6, raf=.036); R.ridge(w=.024, h=.018, horn=0); w, b = .26, .19
    f.box('woodd', 0, 0, -.02, w, b, .20)
    for s in (-1, 1):
        for i in range(6): f.box('wood', -w / 2 + w * i / 5, s * b / 2, 0, .016, .016, .165)
        for i in range(5): f.box('panel', -w / 2 + w * (i + .5) / 5, s * b / 2, .02, w / 5 - .02, .008, .075); f.box('plaster', -w / 2 + w * (i + .5) / 5, s * b / 2, .108, w / 5 - .02, .008, .04)
    for y in (-.09, -.03, .03, .09): f.box('wood', w / 2 + .004, y, 0, .016, .016, .165)
    f.box('panel', w / 2, 0, .02, .008, .05, .09); f.box('woodl', w / 2 + .006, 0, .15, .014, .2, .014)
def east(m):
    """东边的长屋：矮，光要从它头上过去；中间一段回廊接到正殿"""
    f = Fr(m, .62, .50, 24, .03); R = Roof(f, .44, .25, .075, .085, pw=1.9, mix=.8, seed=21, rim=.018, sag=.010); R.build(gables=(1, -1), board=.022, inset=.045, wall=.6, raf=.036); R.ridge(w=.022, h=.014, horn=0); w, b = .36, .15; f.box('woodd', 0, 0, -.02, w, b, .10)
    for i in range(8): f.box('wood', -w / 2 + w * i / 7, -b / 2, 0, .014, .014, .08)
    for i in range(7): i != 3 and f.box('plaster' if i % 3 else 'panel', -w / 2 + w * (i + .5) / 7, -b / 2, .012, w / 7 - .018, .008, .05)
    f.box('floor', 0, -b / 2 - .03, -.01, w, .05, .018); f.beam('rail', (-w / 2, -b / 2 - .054, .034), (w / 2, -b / 2 - .054, .034), .012, .010); [f.box('rail', -w / 2 + w * i / 8, -b / 2 - .054, .0, .013, .013, .042) for i in range(9)]
    g = Fr(m, .245, .315, 24, .03); R = Roof(g, .36, .13, .070, .045, pw=1.6, mix=.7, seed=25, rim=.016, sag=0, ext=0); R.build(gables=(), raf=0); g.box('woodd', 0, .02, -.02, .34, .05, .09); [g.box('wood', -.16 + .064 * i, -.045, -.02, .014, .014, .09) for i in range(6)]; g.beam('rail', (-.16, -.046, .026), (.16, -.046, .026), .012, .010)

# ── 地面：砂地、苔、参道、池塘 ───────────────────
SC = (0, -.16)                                                                                        # 砂地的中心；边界用极坐标给，地面的网顺着它走，边才光滑
_S = [(-.92, -.10), (-.84, -.30), (-.66, -.55), (-.34, -.62), (-.10, -.74), (.16, -.83), (.50, -.76), (.70, -.68), (.84, -.44), (.88, -.16), (.84, .14), (.66, .29), (.40, .32), (.10, .46), (-.30, .54), (-.62, .46), (-.86, .22)]
def _b():
    A = sorted((math.atan2(y - SC[1], x - SC[0]) % 6.2832, math.hypot(x - SC[0], y - SC[1])) for x, y in _S); return [(A[-1][0] - 6.2832, A[-1][1])] + A + [(A[0][0] + 6.2832, A[0][1])]
_B = _b()
def sandr(a):
    """砂地在方位 a 上的边界半径"""
    a %= 6.2832
    for (p, u), (q, v) in zip(_B, _B[1:]):
        if a <= q: t = (a - p) / (q - p); r = u + (v - u) * t * t * (3 - 2 * t); break
    return r + .075 * (vn(math.cos(a) * 4.3 + 9, math.sin(a) * 4.3 + 9, 31) - .5) + .034 * (vn(math.cos(a) * 14 + 30, math.sin(a) * 14 + 30, 32) - .5)
def insand(x, y): return math.hypot(x - SC[0], y - SC[1]) < sandr(math.atan2(y - SC[1], x - SC[0]))
PX, PY = .525, -.405                                                                                  # 池塘的中心
POND = [(PX + .205 * math.cos(a) * (1 + .16 * math.sin(3 * a + .6)), PY + .165 * math.sin(a) * (1 + .13 * math.cos(2 * a))) for a in (i * 2 * math.pi / 26 for i in range(26))]
RAKE = [(.42, .10, .17, .44, -150, -28), (PX, PY, .205, .32, 208, 330), (.02, -.95, .16, .44, 38, 128), (-.42, -.36, .115, .30, 165, 352)]      # 圆心、内外半径、从几度到几度
def furrow(m):
    """砂纹：两头收尖的弧，一道压下去的暗沟挨着一道鼓起来的软埂，一笔一道"""
    f = Fr(m, *HC, AX)
    def lay(R):
        n = len(R); at = lambda q, dq, z: (q[0] + q[2] * (q[4] + dq), q[1] + q[3] * (q[4] + dq), z); L = [[at(q, sd * .0125 * q[5], .0305) for q in R] for sd in (-1, 1)]; m.add('sand2', L[0] + L[1], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
        L = [[at(q, .028 + d * q[5], .0302 + h * q[5]) for q in R] for d, h in ((-.016, 0), (-.009, .0048), (0, .0066), (.009, .0048), (.016, 0))]; m.add('sand', sum(L, []), [(k * n + i, k * n + i + 1, k * n + n + i + 1, k * n + n + i) for k in range(4) for i in range(n - 1)])
    for cx, cy, r0, r1, a0, a1 in RAKE:
        for i in range(int((r1 - r0) / .056 + .4)):
            q = r0 + .028 + i * .056; n = int((a1 - a0) * q / 1.1) + 4; b0, b1 = a0 + 9 * vn(i * 3.1, cx * 9, 3), a1 - 9 * vn(i * 3.7, cx * 9, 5); run = []; runs = [run]
            for j in range(n + 1):
                a = math.radians(b0 + (b1 - b0) * j / n); c, sn = math.cos(a), math.sin(a); x, y = cx + c * q, cy + sn * q; dx, dy = x - HC[0], y - HC[1]; X, Y = f.c * dx + f.s * dy, -f.s * dx + f.c * dy
                if not insand(cx + c * (q + .055), cy + sn * (q + .055)) or not insand(x - .02 * c, y - .02 * sn) or pondq(x, y) < 1.25 or (X > .35 and abs(Y) < .095) or (abs(X) < .37 and abs(Y) < .34):
                    if run: run = []; runs.append(run)
                    continue
                run.append([cx, cy, c, sn, q, 1])
            for run in runs:
                if len(run) > 4:
                    for j, e in enumerate(run): t = j / (len(run) - 1); e[5] = min(1, t * 5 + .02, (1 - t) * 5 + .02) ** .6
                    lay(run)
def rim(a): return .97 + .05 * math.sin(3 * a + 1) + .04 * math.sin(7 * a) - .03 * max(0, -math.sin(a))
def g0(x, y):
    r = math.hypot(x, y); R = rim(math.atan2(y, x)); return .03 + .045 * sm(.80, .98, r) * fb(x * 7, y * 7, 9) - .34 * max(0, (r - R + .02) / .30) ** 1.35
_pr = [(math.atan2(y - PY, x - PX) % 6.2832, math.hypot(x - PX, y - PY)) for x, y in POND]
def pondq(x, y):
    """离池塘中心有多远，岸线上是 1"""
    d = math.hypot(x - PX, y - PY)
    if d > .32: return 9
    a = math.atan2(y - PY, x - PX) % 6.2832; return d / min(_pr, key=lambda q: abs((q[0] - a + 3.1416) % 6.2832 - 3.1416))[1]
def ground(m):
    N = 400; V, F, G = {}, {}, {}
    def put(k, i, j, P): v = V.setdefault(k, {}); F.setdefault(k, []).append(tuple(v.setdefault(q, len(v)) for q in ((i, j), ((i + 1) % N, j), ((i + 1) % N, j + 1), (i, j + 1)))); [G.setdefault(q, P(*q)) for q in ((i, j), ((i + 1) % N, j), ((i + 1) % N, j + 1), (i, j + 1))]
    B = [sandr(i / N * 6.2832) for i in range(N)]; C = [(math.cos(i / N * 6.2832), math.sin(i / N * 6.2832)) for i in range(N)]; J = 84; O = 26
    def P(i, j):
        c, s = C[i]
        if j <= J: r = B[i] * (.04 + .96 * j / J); x, y = SC[0] + c * r, SC[1] + s * r; return x, y, .030 - .06 * sm(1.10, .86, pondq(x, y))
        a = i / N * 6.2832; lo, hi = B[i], B[i]
        while math.hypot(SC[0] + c * hi, SC[1] + s * hi) < rim(math.atan2(SC[1] + s * hi, SC[0] + c * hi)) + .27 and hi < 1.6: hi += .02
        t = (j - J + (.8 * (vn(i * 1.0, j * 1.0, 91) - .5) if j < J + O else 0)) / O; r = lo + (hi - lo) * t; a += (vn(i * 1.0, j * 1.0, 92) - .5) * .016; c, s = math.cos(a), math.sin(a); x, y = SC[0] + c * r, SC[1] + s * r; return x, y, max(-.3, g0(x, y) + (.010 if j > J else 0) * (1 + vn(x * 20, y * 20, 77)))
    for i in range(N):
        for j in range(J + O):
            if j < J: r = B[i] * (.04 + .96 * (j + .5) / J); k = 'sand'
            else: x, y, _ = G.get((i, j)) or P(i, j); e = fb(x * 8, y * 8, 40) + .25 * (vn(x * 40, y * 40, 44) - .5); k = 'soil' if e < .30 else 'moss' if e < .44 else 'moss2' if e < .60 else 'moss3'
            put(k, i, j, P)
    m.add('sand', [(SC[0] + C[i][0] * B[i] * .04, SC[1] + C[i][1] * B[i] * .04, .030) for i in range(N)], [tuple(range(N))])
    for k in F: m.add(k, [G[q] for q in V[k]], F[k])
def lantern(m, x, y, h=.13, a=.5):
    z = .028; q = h / .13
    for w, z0, t, tp in ((.050, 0, .014, 1), (.034, .014, .010, .8), (.019, .024, .046, 1), (.036, .070, .009, 1.1), (.028, .079, .022, 1), (.054, .100, .014, .45), (.014, .113, .017, .6)): m.box('stone', x, y, z + z0 * q, w * q, w * q, t * q, a, tp)
    m.box('stoned', x, y, z + .082 * q, .030 * q, .016 * q, .014 * q, a)
def lion(m, x, y, a, s=1):
    """石座上蹲着的狛犬：只有座、身、头、尾四块"""
    f = Fr(m, x, y, a, .028); f.box('stone', 0, 0, 0, .062 * s, .052 * s, .012); f.box('stone', 0, 0, .012, .050 * s, .042 * s, .040); f.box('stoned', 0, 0, .052, .058 * s, .048 * s, .008); f.box('stone', -.006, 0, .060, .040 * s, .028 * s, .034, .62); f.box('stone', .008, 0, .086, .026 * s, .026 * s, .026, .8); f.box('stone', -.022, 0, .070, .012, .018, .034, .5)
def path(m):
    """参道：从正殿台阶顺着山墙的轴往外，两边镶边"""
    f = Fr(m, *HC, AX, 0); r = random.Random(6); x = .440
    while x < 1.02:
        w = r.uniform(.040, .060); c = r.uniform(-.018, .018)
        for y0, y1 in ((-.052, c), (c, .052)): f.box(r.choice(('path', 'path', 'path2', 'path3')), x + w / 2, (y0 + y1) / 2, 0, w - .005, y1 - y0 - .005, .040)
        x += w
    for s in (-1, 1): f.beam('stone', (.440, s * .060, .0), (1.045, s * .060, .0), .014, .044)
    for i in range(4): f.box('path' if i % 2 else 'path2', 1.070 + i * .030, 0, -.12, .032, .134, .142 - i * .022)
    f.box('path2', .80, .0, 0, .10, .24, .037)
    for X, Y, fn in ((.50, .115, 0), (.50, -.115, 0), (.80, .110, 1), (.80, -.110, 1)): px, py, _ = f.p(X, Y, 0); lantern(m, px, py, .15, math.radians(AX)) if fn else lion(m, px, py, AX, 1.05)
def pond(m):
    r = random.Random(9); m.add('water', [(x, y, .024) for x, y in POND], [tuple(range(len(POND)))])
    for i in range(38):
        a = i / 38 * 6.2832 + r.uniform(-.10, .10); s = r.choice((.010, .013, .017, .023, .032)) * (.75 + .6 * vn(i * .4, 3, 8)); q = 1.05 + r.uniform(-.03, .07)
        if vn(i * .55, 7, 12) < .30: continue
        i0 = POND[int(a / 6.2832 * 26) % 26]; x, y = PX + (i0[0] - PX) * q, PY + (i0[1] - PY) * q; m.prism(r.choice(('rock', 'rock2', 'rock2')) if r.random() < .8 else 'moss2', [(x + s * r.uniform(.7, 1.15) * math.cos(b), y + s * .85 * r.uniform(.7, 1.15) * math.sin(b)) for b in (k * 1.0472 + a for k in range(6))], 0, .032 + s * r.uniform(.25, .75), .62)
    for x, y, a in ((.47, -.47, .4), (.53, -.40, 2.7), (.60, -.50, .1), (.66, -.42, 1.2), (.52, -.53, -.3), (.63, -.36, 2.2)): f = Fr(m, x + PX - .56, y + PY + .44, math.degrees(a), .027); m.add('koi', [f.p(*q, 0) for q in ((.024, 0), (.012, .0085), (-.010, .0065), (-.018, .002), (-.028, .010), (-.026, -.008), (-.018, -.002), (-.010, -.0065), (.012, -.0085))], [tuple(range(9))])
    for x, y, fl in ((.70, -.47, 1), (.665, -.505, 0), (.43, -.41, 1), (.455, -.375, 0), (.575, -.565, 1), (.725, -.42, 0)): x += PX - .56; y += PY + .44; m.prism('pad', poly(7, .021, x * 9, x, y), .023, .028); fl and m.prism('lily', poly(6, .014, 0, x, y), .028, .043, .55)

# ── 树 ───────────────────────────────────────────
PAD = [(.08, .02), (.30, .17), (.46, .15), (.58, .27), (.76, .16), (.86, .19), (1.02, .02), (.90, -.13), (.74, -.12), (.62, -.27), (.44, -.17), (.28, -.18)]
def bough(m, k, x, y, z, a, l, droop, wd, r):
    """一枝柏叶：边缘带齿的一片，往外垂，梢头又翘一点"""
    ca, sa = math.cos(a), math.sin(a); V = [(x + ca * .5 * l, y + sa * .5 * l, z - droop * .42 * l + .012)]
    for u, v in PAD: u, v = u * r.uniform(.88, 1.12), v * wd * r.uniform(.75, 1.3); V.append((x + l * (ca * u - sa * v), y + l * (sa * u + ca * v), z - l * droop * (u ** 1.2 - .25 * u ** 4) - abs(v) * l * .30))
    n = len(PAD); m.add(k, V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)])
def cedar(m, r, x, y, R, h, lift=.10, dense=1.0, fine=False):
    z0 = g0(x, y) - .01; m.prism('bark', poly(6, .010 + R * .09, 0, x, y), z0, z0 + h * .8, .3); n = max(7, int(h / .036 * dense)); tw = r.uniform(0, 6)
    for i in range(n):
        t = i / (n - 1); l = R * ((1 - t) ** .78 * .95 + .10) * r.uniform(.82, 1.14); z = z0 + h * (lift + (1 - lift) * t) - .01; q = 8 if t < .4 else 7 if t < .75 else 5
        for j in range(q):
            a = tw + i * 2.4 + j * 6.2832 / q + r.uniform(-.25, .25); s = math.sin(a) * .8 + math.cos(a) * .3; e = r.random() + .22 * s + .25 * t; k = 'ced0' if e < .34 else 'ced1' if e < .72 else 'ced2' if e < 1.12 else 'ced3'; L = l * r.uniform(.78, 1.12); D = r.uniform(.28, .55); zz = z + r.uniform(-.010, .010); bough(m, k, x, y, zz, a, L, D, .62 if fine else 1.0, r)
            if fine:                                                                                                       # 近看得清的几棵：主枝两边再分出小枝，边缘才碎得像柏叶
                for w in (-1, 1): u = r.uniform(.30, .48); bough(m, r.choice((k, 'ced1', 'ced2' if e > .5 else 'ced0')), x + math.cos(a) * L * u, y + math.sin(a) * L * u, zz - L * D * u * .8 + .006, a + w * r.uniform(.45, .75), L * r.uniform(.42, .58), D, .8, r)
    m.prism('ced2', poly(5, R * .12, 0, x, y), z0 + h * .94, z0 + h * 1.05, .05)
def leaf(m, k, p, d, s, r):
    """一片剪纸似的叶团，朝着 d 那边"""
    u = (d[1], -d[0], 0.); L = math.hypot(*u) or 1; u = (u[0] / L, u[1] / L, 0) if L > .05 else (1, 0, 0); w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); a0 = r.uniform(0, 6)
    m.add(k, [tuple(p[j] + s * c * (math.cos(a0 + i * 1.0472) * u[j] + math.sin(a0 + i * 1.0472) * w[j]) for j in (0, 1, 2)) for i, c in enumerate([r.uniform(.55, 1.3) for _ in range(6)])], [tuple(range(6))])
def redtree(m, x, y):
    """全座唯一一棵红的：浅色弯枝干撑着几团高低错开的树冠，顶上透光发粉，越往下越红"""
    r = random.Random(17); z = .02; T = lambda P: [(x + a, y + b, z + c) for a, b, c in P]
    tube(m, 'pale', T([(.05, -.05, -.03), (.040, -.04, .05), (.01, -.03, .12), (.03, -.02, .19), (-.01, .0, .28), (-.03, .02, .40)]), [.029, .022, .019, .016, .012, .007]); tube(m, 'pale2', T([(.040, -.04, .05), (.08, -.05, .13), (.10, -.04, .21), (.14, .0, .30), (.16, .02, .37)]), [.016, .015, .012, .009, .005])
    tube(m, 'pale', T([(.02, -.02, .16), (-.05, -.04, .22), (-.11, -.03, .25), (-.17, .0, .33)]), [.013, .011, .009, .005]); tube(m, 'pale', T([(.10, -.04, .21), (.15, -.07, .23), (.21, -.07, .26)]), [.010, .008, .004])
    for cx, cy, cz, R, n, up in ((-.03, .06, .475, .115, 250, .5), (-.145, .04, .395, .105, 220, .2), (.09, .05, .430, .105, 220, .35), (-.05, -.06, .355, .080, 140, -.1), (.175, .0, .320, .080, 140, -.15), (-.225, -.03, .295, .075, 130, -.3), (.075, -.08, .325, .062, 90, -.3), (.03, .13, .38, .09, 120, .1), (-.14, .13, .32, .08, 100, 0), (-.13, -.10, .275, .060, 80, -.45), (.215, -.05, .265, .050, 60, -.45)):
        c = (x + cx, y + cy, z + cz); m.add('leafd', [(c[0] + R * .60 * math.cos(q * 1.0472) * k, c[1] + R * .60 * math.sin(q * 1.0472) * k, c[2] + R * .38 * h) for k, h in ((.7, -.7), (1, 0), (.7, .75)) for q in range(6)], [(j * 6 + q, j * 6 + (q + 1) % 6, j * 6 + 6 + (q + 1) % 6, j * 6 + 6 + q) for j in (0, 1) for q in range(6)] + [tuple(range(12, 18)), tuple(range(6))])
        for _ in range(n):
            a, u = r.uniform(0, 6.2832), r.uniform(-.8, 1); h = math.sqrt(1 - u * u); d = (h * math.cos(a), h * math.sin(a), u); q = R * (r.uniform(.72, 1.06) if r.random() < .8 else r.uniform(1.05, 1.32)); s = r.choice((.009, .013, .017, .024)) * r.uniform(.8, 1.2) * (1 if q < R * 1.05 else .6); e = u * .55 + .30 * d[1] + up + .9 * (vn(c[0] * 12 + d[0] * 1.8, c[1] * 12 + d[1] * 1.8 + d[2] * 2, 60) - .5) + r.uniform(-.15, .15); k = 'leaf5' if e > .95 else 'leaf3' if e > .58 else 'leaf4' if e > .28 else 'leaf' if e > -.35 else 'leaf2' if e > -.75 else 'leafd'
            leaf(m, k, (c[0] + d[0] * q, c[1] + d[1] * q, c[2] + d[2] * q * .58), (d[0] * .55 + r.uniform(-.3, .3), d[1] * .55 + r.uniform(-.3, .3), d[2] * .6 + .5), s, r)
    for _ in range(46): a, q = r.uniform(0, 6.2832), abs(r.gauss(0, .10)); leaf(m, r.choice(('leaf', 'leaf3', 'leaf2')), (x + .02 + q * 1.3 * math.cos(a), y - .05 + q * .8 * math.sin(a), .037), (0, .02, 1), r.uniform(.007, .012), r)
def bush(m, r, x, y, z, s, k0=0):
    """一丛灌木：碎叶团，顶上亮底下暗，和坡上的林子一个画法"""
    m.prism('fol', poly(6, s * .8, k0, x, y), z - .02, z + s * .55, .6)
    for _ in range(int(20 + s * 420)): a, u = r.uniform(0, 6.2832), r.uniform(-.15, 1); h = math.sqrt(1 - u * u); d = (h * math.cos(a), h * math.sin(a), u); e = u * .8 + .3 * d[1] + r.uniform(-.3, .3); leaf(m, 'fol4' if e > .95 else 'fol3' if e > .66 else 'fol2' if e > .24 else 'fol', (x + d[0] * s, y + d[1] * s, z + d[2] * s * .85), (d[0] * .6, d[1] * .6, d[2] * .6 + .4), r.uniform(.008, .016), r)
def islet(m, x, y):
    r = random.Random(31); P = [(x + .105 * (1 + .22 * math.sin(3 * a + 1)) * math.cos(a), y + .070 * (1 + .2 * math.cos(2 * a)) * math.sin(a)) for a in (i * .3142 for i in range(20))]; m.prism('moss2', P, .0, .036, 1); m.prism('moss3', [(x + (u - x) * .82, y + (v - y) * .82) for u, v in P], .03, .046, .8)
    for a, b, s, h in ((.055, .012, .022, .075), (.080, -.010, .016, .036), (-.070, .010, .015, .030)): m.prism('rock2' if s > .02 else 'rock', [(x + a + s * r.uniform(.75, 1.1) * math.cos(q * 1.0472), y + b + s * .8 * r.uniform(.75, 1.1) * math.sin(q * 1.0472)) for q in range(6)], .02, .034 + h, .55)
    bush(m, r, x - .035, y + .028, .04, .026); bush(m, r, x + .02, y + .034, .04, .020)
def bare(m, x, y, s=1, fl=0):
    """官方图右边那棵浅色的秃树"""
    z = .02
    for P, R in (([(0, 0, -.02), (.008, 0, .05), (-.012, 0, .10), (.004, 0, .16), (-.006, .0, .22)], [.017, .013, .012, .008, .004]), ([(-.010, 0, .09), (-.045, 0, .13), (-.050, 0, .19), (-.075, 0, .25)], [.009, .008, .006, .004]), ([(.0, 0, .12), (.05, .0, .15), (.085, 0, .145), (.13, 0, .17)], [.008, .007, .006, .004]), ([(.05, 0, .15), (.065, 0, .20), (.10, 0, .235)], [.006, .005, .003])): tube(m, 'pale', [(x + a * s * (-1 if fl else 1), y + b * s, z + c * s) for a, b, c in P], [q * s for q in R], 5)
def tall(m, x, y):
    """官方图最前面那棵：浅色树干斜着往上，细枝伸得很开"""
    z = .02
    for k, P, R in (('pale', [(0, 0, -.02), (-.006, 0, .05), (-.026, .01, .11), (-.034, .01, .17), (-.062, .02, .24), (-.074, .02, .32), (-.112, .03, .40)], [.021, .016, .013, .011, .008, .0055, .002]), ('pale2', [(-.008, 0, .045), (.030, -.01, .11), (.034, -.01, .19), (.062, 0, .27), (.058, 0, .36), (.078, 0, .44)], [.013, .011, .009, .007, .005, .002]),
                    ('pale', [(-.034, .01, .17), (-.085, 0, .195), (-.125, 0, .19), (-.175, 0, .215)], [.007, .006, .0045, .002]), ('pale', [(.034, -.01, .19), (.080, -.01, .215), (.110, -.01, .20), (.150, -.01, .235)], [.006, .0055, .0045, .002]), ('pale', [(-.074, .02, .32), (-.050, .02, .37), (-.054, .02, .42)], [.005, .0035, .002])): tube(m, k, [(x + a, y + b, z + c) for a, b, c in P], R, 6)
def forest(m):
    r = random.Random(23); P = [(.47, .13, .185, .565, .15)]                                                               # 正殿东侧单独一棵最高的，影子横过砂地
    for x, y, R, h in ((-.90, .40, .13, .50), (-.76, .60, .15, .62), (-.55, .74, .13, .52), (-.36, .84, .15, .58), (-1.10, .30, .12, .46), (-.17, .90, .12, .46), (.03, .92, .12, .42), (-.62, .92, .14, .60), (-.90, .72, .13, .54), (-1.06, .46, .12, .52), (-1.0, -.32, .10, .30), (-.90, -.46, .085, .22), (.97, -.02, .13, .42), (1.02, -.24, .11, .38), (.93, -.42, .09, .27), (-.05, 1.04, .13, .50), (-.30, 1.04, .13, .56), (-.48, .98, .11, .46), (-.44, .66, .11, .40), (-.66, .46, .10, .36), (-.24, .74, .09, .32), (-.70, 1.0, .12, .48), (-.16, 1.12, .13, .56), (-.46, 1.12, .13, .52), (.12, 1.02, .11, .40)): P.append((x, y, R * r.uniform(.92, 1.1), h, .08))
    for x, y in ((.24, .95), (.40, .92), (.53, .84), (.70, .78), (.84, .66), (1.0, .50), (1.10, .30), (.60, .97), (.78, .92), (.34, 1.04), (.92, .78), (1.04, .58), (.48, 1.03)): P.append((x + r.uniform(-.02, .02), y + r.uniform(-.02, .02), r.uniform(.075, .105), r.uniform(.18, .27) + .10 * (x < .3), .04))
    for x, y, R, h, l in P: cedar(m, r, x, y, R, h, l, 1.15 if R > .16 else 1, R > .16 or x > .9)
    for i in range(210):                                                                                                    # 砂地四周的灌木：压住边，别像一只盘子；南边和西南最密
        a = i / 210 * 6.2832 + r.uniform(-.02, .02); q = sandr(a); w = vn(i * .33, 2, 55); o = r.uniform(.0, .10) if w > .35 else r.uniform(.05, .16); x, y = SC[0] + (q + o) * math.cos(a), SC[1] + (q + o) * math.sin(a); X, Y = HC[0] + 1.06 * math.cos(math.radians(AX)), HC[1] + 1.06 * math.sin(math.radians(AX))
        if math.hypot(x - X, y - Y) < .11 or (.3 < x < .9 and .25 < y < .7) or (y > .3 and x < .5): continue
        bush(m, r, x, y, max(-.3, g0(x, y)), r.uniform(.020, .050) * (.7 + .7 * w))
    for x, y, R, h in ((-.80, -.52, .07, .17), (-.60, -.72, .075, .20), (-.30, -.78, .06, .13), (.80, -.66, .07, .16), (-.96, -.14, .08, .20)): cedar(m, r, x, y, R, h, .04)
UP = .028                                                                                              # 整座再垫高一点，砂地和池塘才不会被旁边的地形盖住
def build(m):
    redtree(m, -.87, .13); bare(m, .80, .10); islet(m, -.42, -.36); tall(m, -.43, -.375); ground(m); furrow(m); path(m); pond(m); hall(m); side(m); rear(m); east(m); forest(m)
    for V, _ in m.d.values(): V[:] = [(x, y, z + UP) for x, y, z in V]

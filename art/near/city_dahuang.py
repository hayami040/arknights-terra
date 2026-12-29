"""大荒城（农业城）。照官方俯瞰图 references/near/yan/Avg_47_i03.png 搭。
所有东西都放在 (u, v) 网格里：v 就是 +Y，u 是在坝脚处的 X；F() 把网格往南微微撑开，水渠、田、房子共用这一套方向，所以都是齐的。"""
from citykit import *
MAT = {
    'con': ('#c9c6bb', .75, 0), 'white': ('#dedbd0', .7, 0), 'mid': ('#9a988f', .8, 0), 'dark': ('#5b5d5a', .85, 0), 'road': ('#86857d', .85, 0),
    'pane': ('#b7b3a7', .8, 0), 'water': ('#718b8e', .25, .11), 'paddy': ('#e3cf9f', .25, .30), 'paddy2': ('#c1b5a5', .25, .24), 'rice': ('#c09c50', .9, .06), 'rice2': ('#a3833f', .9, .04), 'sprout': ('#72874c', .9, 0), 'sprout2': ('#566b3c', .9, 0),
    'plant': ('#3d6049', .9, 0), 'tree': ('#253b28', 1, 0), 'tree2': ('#3a542b', 1, 0), 'ground': ('#33452f', 1, 0), 'ground2': ('#465636', 1, 0), 'silt': ('#837f6a', .9, 0),
    'lamp': ('#ffd59a', .6, 1.9)}

SPREAD = .13; V0 = .52                                                      # 往南每走 1，横向撑开 13%
F = lambda u, v: (u * (1 + SPREAD * (V0 - v)), v)
def slab(m, k, u, a, b, v0, v1, z0, z1, za=None, zb=None):
    """顺着 u 这条线的一条长板：横向从 a 到 b（不随撑开变宽），v0 到 v1；za、zb 是南端的底和顶，不写就和北端一样高"""
    za = z0 if za is None else za; zb = z1 if zb is None else zb; (x0, y0), (x1, y1) = F(u, v0), F(u, v1)
    v = [(x0 + a, y0, z0), (x1 + a, y1, za), (x1 + b, y1, za), (x0 + b, y0, z0), (x0 + a, y0, z1), (x1 + a, y1, zb), (x1 + b, y1, zb), (x0 + b, y0, z1)]
    m.add(k, v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
def cell(m, k, u0, u1, v0, v1, z0, z1):
    """网格里的一块（田、房子），跟着撑开"""
    m.prism(k, [F(u0, v0), F(u1, v0), F(u1, v1), F(u0, v1)], z0, z1)
def box(m, k, u, v, z0, w, d, h, taper=1.0): x, y = F(u, v); m.box(k, x, y, z0, w, d, h, 0, taper)
def extrude(m, k, p, q, prof):
    """把一个剖面 [(往南多远, 高)] 从 p 拉到 q：坝身、坡面、三角扶壁都用它"""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); nx, ny = dy / L, -dx / L; n = len(prof)
    m.add(k, [(x + nx * o, y + ny * o, z) for x, y in (p, q) for o, z in prof], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])

def trough(m, u, w, v0, v1, z0, z1, n=1, wall=.011, k='con', step=.088, pier=True, off=0):
    """高架水渠：底板 + 两边的槽壁 + 槽里一线水 + 一排细墩子。n 是并排几道水"""
    a, b = off - w / 2, off + w / 2
    slab(m, k, u, a, b, v0, v1, z0 - .014, z0, z1 - .014, z1); cw = (w - wall * (n + 1)) / n
    for i in range(n + 1): s = a + i * (cw + wall); slab(m, k, u, s, s + wall, v0, v1, z0, z0 + .018, z1, z1 + .018)
    for i in range(n): s = a + wall + i * (cw + wall); slab(m, 'water', u, s, s + cw, v0, v1, z0, z0 + .010, z1, z1 + .010)
    if pier:
        c = max(1, round((v0 - v1) / step))
        for i in range(c + 1): t = (i + .3) / (c + .6); v = v0 + (v1 - v0) * t; x, y = F(u, v); m.box('mid', x + off, y, -.3, w * .5, .016, .3 + z0 + (z1 - z0) * t - .022)

noise = lambda x, y: (math.sin(x * 3.1 + y * 1.7 + .6) + math.sin(x * -2.3 + y * 4.1 + 2.1) + math.sin(x * 6.3 + y * 5.2 + 4.0) * .6 + math.sin(x * 8.9 - y * 7.1 + 1.2) * .4) / 3
LAND = lambda e: .018 - .058 * max(0, min(1, (e - .74) / .34)) ** 1.4                          # 地面：中间平，到边上沉进地形里，边就没了
def reach(x, y): return math.hypot(x / 1.32, (y + .27) / (.93 if y < -.27 else 1.25)) + .22 * noise(x * 1.5 + 3, y * 1.6 + 1)       # 离中心多远，1 是边缘；边缘是歪的

# ---------- 坝 ----------
TOP = .20; GZ = .86
def dam(m):
    out = [(-1.2, .54), (-.60, .56), (-.15, .69)]
    for s in (-1, 1):
        A, B, C = [(x * -s, y) for x, y in out]
        for p, q, inner in ((A, B, 0), (B, C, 1)):
            if s > 0: p, q = q, p                                                       # 始终从西往东，南面才朝南
            dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); at = lambda t: (p[0] + dx * t / L, p[1] + dy * t / L)
            extrude(m, 'mid' if inner else 'pane', p, q, [(-.045, -.3), (-.045, TOP), (.032, TOP), (.105, 0), (.105, -.3)] if not inner else [(-.045, -.3), (-.045, TOP), (.03, TOP), (.04, -.3)])
            extrude(m, 'road', p, q, [(-.03, TOP - .01), (-.03, TOP + .003), (.022, TOP + .003), (.022, TOP - .01)])
            for o in (-.045, .026): extrude(m, 'white', p, q, [(o, TOP - .012), (o, TOP + .013), (o + .012, TOP + .013), (o + .012, TOP - .012)])        # 坝顶两道矮墙
            n = round(L / .098); g = L / n
            for i in range(n + 1):
                t = i * g
                if inner:
                    if i < n: extrude(m, 'con', at(t + .009), at(t + g - .009), [(.03, TOP - .004), (.045, TOP - .004), (.15, -.02), (.15, -.3), (.03, -.3)])       # 靠闸房这段：一块块大斜板，板间留黑缝
                elif 0 < i < n or (i == n) == (s > 0):
                    a, b = at(max(0, t - .013)), at(min(L, t + .013)); extrude(m, 'con', a, b, [(.02, TOP - .02), (.052, TOP - .02), (.205, 0), (.205, -.3), (.02, -.3)]); extrude(m, 'white', at(max(0, t - .016)), at(min(L, t + .016)), [(-.045, TOP), (-.045, TOP + .035), (.055, TOP + .035), (.055, TOP - .035), (.0, TOP - .035)])      # 两头：三角扶壁顶着方墩头
def gate(out):
    m = M()
    m.box('mid', 0, .70, -.3, .34, .19, .60)                                              # 闸房主体
    for s in (-1, 1):
        extrude(m, 'con', (s * .155 - .032, .70), (s * .155 + .032, .70), [(-.10, -.3), (-.10, .345), (.085, .345), (.17, -.02), (.17, -.3)])         # 两根厚翼柱，南面是斜的
        extrude(m, 'white', (s * .155 - .032, .70), (s * .155 + .032, .70), [(-.10, .345), (-.10, .357), (.085, .357), (.085, .345)])
        X = sorted((s * .187, s * .30)); m.add('con', [(s * .187, .60, .30), (s * .30, .555, .10), (s * .30, .555, -.3), (s * .187, .60, -.3), (s * .187, .66, .30), (s * .30, .63, .10), (s * .30, .63, -.3), (s * .187, .66, -.3)], [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (4, 7, 6, 5)])       # 斜翼墙，往外一路低下去
        for i in range(2): m.box('con', s * (.048 + i * .05), .612, -.3, .022, .03, .56)                                      # 中间几道竖墩
        m.box('dark', s * .070, .64, .30, .085, .10, .012)
    m.box('con', 0, .70, .30, .27, .15, .035); m.box('dark', 0, .705, .335, .22, .11, .038)
    for i in range(5): m.box('white', -.10 + i * .05, .652, .335, .020, .018, .040)
    m.box('white', 0, .70, .373, .30, .135, .032); m.box('mid', 0, .72, .405, .20, .07, .03); m.box('white', 0, .72, .435, .235, .085, .018)
    for x in (-.075, -.025, .025, .075): m.box('lamp', x, .650, .345, .016, .012, .016)
    for x in (-.012, .012): m.box('lamp', x, .600, .205, .012, .012, .014)
    for k, (v, f) in m.d.items(): out.add(k, [(x, y, z * GZ if z > 0 else z) for x, y, z in v], f)

# ---------- 水渠 ----------
OUT = [  # u, 宽, 从, 到, 后面断开的几截
    (-.24, .036, .50, -1.08, ()), (.24, .036, .50, -1.04, ()),
    (-.61, .036, .48, -.44, ((-.54, -.68),)), (-.735, .042, .47, -.62, ((-.74, -.90),)), (-.87, .042, .46, -.82, ()), (-1.0, .034, .34, -.20, ((-.32, -.46),)), (-1.11, .032, .40, .02, ((-.10, -.24),)),
    (.60, .038, .48, -.70, ()), (.73, .042, .47, -.92, ()), (.86, .042, .46, -.80, ()), (.985, .034, .30, -.22, ((-.34, -.48),)), (1.10, .032, .36, -.02, ((-.14, -.28),))]
def channels(m):
    H = lambda v: .112 - .016 * (V0 - v)                                                  # 渠面往南一点点低下去
    HM = lambda v: .118 if v > -.30 else .118 - .100 * ((-.30 - v) / .82) ** 1.25; K = [.55, -.30, -.52, -.72, -.90, -1.12]
    for hi, lo in zip(K, K[1:]):                                                         # 正中主渠：实心的梯形长堤，顶上三道水；往南越走越低，最后贴着地把水放进塘里
        m.add('con', [(-.15, hi, -.3), (-.15, lo, -.3), (.15, lo, -.3), (.15, hi, -.3), (-.072, hi, HM(hi)), (-.072, lo, HM(lo)), (.072, lo, HM(lo)), (.072, hi, HM(hi))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)])
        trough(m, 0, .160, hi, lo, HM(hi) + .014, HM(lo) + .014, n=3, wall=.0135, k='white', pier=False)
    for i in range(12):                                                                  # 堤坡的分缝：隔一块换一种灰，略微凸出来
        v = -.28 - i * .042
        for s in (-1, 1): z = HM(v) - .002; m.add('pane', [(s * .073, v - .013, z), (s * .073, v + .013, z), (s * .153, v + .013, -.29), (s * .153, v - .013, -.29)], [(0, 1, 2, 3)])
    for s in (-1, 1):                                                                    # 北半截两边加宽的肩，南头斜着收
        P = [(s * .078, .56), (s * .078, -.36), (s * .122, -.27), (s * .122, .56)]; m.prism('con', P if s < 0 else P[::-1], -.3, .092); P = [(s * .116, .56), (s * .116, -.272), (s * .124, -.262), (s * .124, .56)]; m.prism('white', P if s < 0 else P[::-1], .092, .106)
    for u, w, a, b, bits in OUT:
        trough(m, u, w, a, b, H(a), H(b))
        x, y = F(u, b - .035); m.box('mid', x, y, -.3, w * .72, .018, .3 + H(b) * .72)                                          # 断头外面还立着一根秃墩
        for c, d in bits: trough(m, u, w, c, d, H(c) - .01, H(d) - .03, step=.045)
    for s, off, w in ((-1, (-.062, 0, .062), .044), (1, (-.075, -.025, .025, .075), .036)):                                    # 中线两侧各一组并排短渠
        for i, o in enumerate(off): trough(m, s * .425, w, .47, -.27 - (i * 7 % 3) * .035, .108, .096, off=o, step=.095)
        for v, w2 in ((.27, .25), (-.03, .285)):                                         # 横跨在上面的白色平台
            x, y = F(s * .425, v)
            for i in (-1, 1): m.box('mid', x + i * (w2 / 2 - .018), y, -.3, .024, .085, .43)
            m.box('white', x, y, .128, w2, .105, .032); m.box('con', x, y + .004, .160, w2 - .035, .072, .008); m.box('white', x - s * w2 * .2, y + .012, .166, .07, .04, .022); m.box('mid', x + s * w2 * .22, y + .008, .166, .045, .034, .012)
            for i in range(3): m.box('lamp', x + (i - 1) * w2 * .28, y - .046, .114, .014, .012, .010)
        a, b = sorted((s * .17, s * .61)); m.beam('con', (*F(a, -.19), .126), (*F(b, -.19), .126), .016, .014)                                 # 横穿过去的细连廊
def hub(out):
    """压在主渠上的白色大平台，两层，两翼伸出去"""
    y = .165; m = M()
    for x in (-.20, -.135, .135, .20): m.box('mid', x, y, -.3, .03, .12, .46)
    m.box('con', 0, y, .160, .47, .125, .030); m.box('white', 0, y - .004, .190, .47, .133, .012); m.box('mid', 0, y + .008, .202, .30, .085, .030); m.box('white', 0, y + .008, .232, .33, .10, .014); m.box('con', 0, y + .015, .246, .15, .058, .022); m.box('white', 0, y + .015, .268, .17, .068, .010)
    for s in (-1, 1): m.box('white', s * .195, y + .01, .202, .055, .07, .024); m.box('con', s * .262, y - .012, .150, .06, .085, .030); m.box('white', s * .262, y - .012, .180, .066, .092, .01)
    for x in (-.115, -.069, -.023, .023, .069, .115): m.box('lamp' if abs(x) < .1 else 'dark', x, y - .037, .208, .018, .012, .015)
    for k, (v, f) in m.d.items(): out.add(k, [(x, y, z - .022 if z > 0 else z) for x, y, z in v], f)

# ---------- 地面、田、树、房子 ----------
class Used:
    def __init__(s): s.g = set()
    def mark(s, u0, u1, v0, v1, e=0): s.g |= {(i, j) for i in range(int((u0 - e) // .02), int((u1 + e) // .02) + 1) for j in range(int((v0 - e) // .02), int((v1 + e) // .02) + 1)}
    def hit(s, u0, u1, v0, v1): return any((i, j) in s.g for i in range(int(u0 // .02), int(u1 // .02) + 1) for j in range(int(v0 // .02), int(v1 // .02) + 1))
def ground(m, r):
    """深绿的地：一整张薄皮，离中心越远越低，边缘自己沉进外面的地形里，所以看不到底板的边"""
    g = .026; I = range(-62, 63); J = range(-54, 22); Z = lambda e: LAND(e) - 1.3 * max(0, e - 1.0)
    P = {(i, j): (i * g + .3 * g * math.sin(j * 2.1 + i), j * g + .3 * g * math.sin(i * 1.7 + j * .6)) for i in I for j in J}; E = {q: reach(*p) for q, p in P.items()}; ix = {}
    for k in ('ground', 'ground2'):
        V, F_ = [], []; ix = {}
        for i in I[:-1]:
            for j in J[:-1]:
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if min(E[c] for c in q) > 1.14 or ('ground2' if noise(i * g * 2, j * g * 2 + 5) > .26 else 'ground') != k: continue
                for c in q:
                    if c not in ix: ix[c] = len(V); V.append((*P[c], Z(E[c]) + .003 * noise(P[c][0] * 9, P[c][1] * 9)))
                F_.append(tuple(ix[c] for c in q))
        m.add(k, V, F_)
def field(out, r, u0, u1, v0, v1, kind):
    """一块方田：一圈窄埂，里面是水、嫩绿或金黄；稻子分成几垄，水面上斜着映一片暗的"""
    m = M(); field_(m, r, u0, u1, v0, v1, kind)                                            # 先按平地做，再贴着地面的坡放下去
    for k, (v, f) in m.d.items(): out.add(k, [(x, y, z + LAND(reach(x, y)) - .018 if z > 0 else z) for x, y, z in v], f)
def field_(m, r, u0, u1, v0, v1, kind):
    e = .007; cell(m, 'mid' if r.random() < .6 else 'pane', u0, u1, v0, v1, -.1, .0245); u0 += e; u1 -= e; v0 += e; v1 -= e
    if kind == 'paddy':
        cell(m, 'paddy', u0, u1, v0, v1, .01, .0255); h = v1 - v0; a = r.uniform(.3, .65); b = a + r.uniform(-.14, .14)
        m.prism('paddy2', [F(u0, v0), F(u1, v0), F(u1, v0 + h * b), F(u0, v0 + h * a)], .01, .0261); return
    n = max(2, round((u1 - u0) / .019)); w = (u1 - u0) / n; cell(m, kind + '2', u0, u1, v0, v1, .01, .0268)
    for i in range(n): cell(m, kind, u0 + w * i + .0022, u0 + w * (i + 1) - .0022, v0, v1, .01, .0278)
def fields(m, r, used):
    S = [(.155, .218), (.264, .425), (.429, .585), (.625, .708), (.758, .845), (.885, .980), (1.005, 1.09), (1.12, 1.21)]             # 渠和渠之间的一条条地，一块接一块往南排
    for s in (-1, 1):
        for a, b in S:
            v = .16 if a > .7 else -.22 if a > .6 else -.56 if a > .24 else -.46
            while v > -1.12:
                if r.random() < .12: v -= r.uniform(.04, .08); continue                 # 隔几块空一段，长树
                d = r.uniform(.06, .125); u0, u1 = (a, b) if s > 0 else (-b, -a); um, vm = (u0 + u1) / 2, v - d / 2; x, y = F(um, vm); e = reach(x, y); wood = noise(um * 2.2 + 1, vm * 2.2) + max(0, -.70 - vm) * .5
                if e < .92 and wood < .52 and not used.hit(u0, u1, v - d, v) and r.random() < 1.1 - .8 * max(0, e - .5):
                    q = noise(um * 3.3 + 7, vm * 3.3 + 2) + r.uniform(-.4, .4); kind = 'rice' if q > .02 else 'paddy' if q > -.30 else 'sprout'
                    if b - a > .12 or r.random() < .3: mid = um + r.uniform(-.016, .016); field(m, r, u0, mid + .003, v - d, v, kind); field(m, r, mid - .003, u1, v - d, v, kind if r.random() < .6 else 'paddy')
                    else: field(m, r, u0, u1, v - d, v, kind)
                    used.mark(u0, u1, v - d, v)
                v -= d - .005
def tree(m, r, x, y, s, k, z=0):
    n = 6; a = r.uniform(0, 2); h = s * r.uniform(.85, 1.35); ring = lambda f, q: [(x + s * f * r.uniform(.8, 1.2) * math.cos(a + i * math.tau / n), y + s * f * r.uniform(.8, 1.2) * math.sin(a + i * math.tau / n), z + q * r.uniform(.85, 1.15)) for i in range(n)]
    m.add(k, ring(1, -.03) + ring(1, h * .42) + ring(.55, h * .88) + [(x + s * r.uniform(-.15, .15), y + s * r.uniform(-.15, .15), z + h)], [(g * n + i, g * n + (i + 1) % n, g * n + n + (i + 1) % n, g * n + n + i) for g in (0, 1) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)])
def trees(m, r, used):
    seen = {}
    for _ in range(90000):
        u, v = r.uniform(-1.35, 1.35), r.uniform(-1.32, .42)
        if (abs(u) < .128 and v > -1.14) or (abs(u) < .60 and v > -.46): continue
        x, y = F(u, v); e = reach(x, y); wood = noise(u * 2.2 + 1, v * 2.2) + max(0, -.70 - v) * .5; clump = noise(x * 4.3, y * 4.7 + 2)
        p = .6 if abs(u) < .20 else 1 if wood > .20 else .85 if clump > .04 else .12
        if e > .90: p *= max(0, 1 - (e - .90) / .26) * (1.2 if clump > 0 else .25)
        if r.random() > p: continue
        s = r.uniform(.012, .023) * (1.2 if clump > .3 else 1); c = (int(x // .0165), int(y // .0165))
        if used.hit(u - s * .6, u + s * .6, v - s * .6, v + s * .6) or c in seen: continue
        seen[c] = 1; tree(m, r, x, y, s, 'tree2' if noise(x * 5, y * 5) + r.uniform(-.35, .35) > .12 else 'tree', LAND(e) - .004)
def river(m, r, used):
    """一条弯弯的浅滩从渠底下穿过去：两边是灰白的滩地，中间一线水"""
    c = lambda x: -.62 + .085 * math.sin(x * 3.4 + .5) + .04 * math.sin(x * 7.1) + .06 * x; n = 60; X = [-.95 + i * 1.95 / n for i in range(n + 1)]; end = lambda x: min(1, .15 + (1.02 - abs(x)) * 3)
    for k, z, up, dn in (('silt', .0225, lambda x: .026 + .070 * max(0, math.sin(x * 5.1 + 1)) ** 2 + .006 * math.sin(x * 31), lambda x: .026 + .070 * max(0, math.sin(x * 4.4 + 4.4)) ** 2 + .006 * math.sin(x * 27)), ('water', .0245, lambda x: .015 + .010 * math.sin(x * 9), lambda x: .014 + .009 * math.sin(x * 13))):
        for a, b in zip(X, X[1:]):
            m.prism(k, [(a, c(a) - dn(a) * end(a)), (b, c(b) - dn(b) * end(b)), (b, c(b) + up(b) * end(b)), (a, c(a) + up(a) * end(a))], -.2, z)
            if k == 'silt': q = 1 + SPREAD * (V0 - c(a)); used.mark(a / q, b / q, c(a) - dn(a) * .7, c(a) + up(a) * .7)
    for k, a, b, z in (('silt', .20, .075, .001), ('water', .165, .055, .003)): m.prism(k, [(a * math.cos(t * .449) * r.uniform(.8, 1.2), -1.15 + b * math.sin(t * .449) * r.uniform(.8, 1.2)) for t in range(14)], -.2, z)
    used.mark(-.13, .13, -1.20, -1.10)
def planter(m, u, v, z, w=.058, d=.046):
    """悬空的方形种植箱：浅灰箱体，底小口大，里面深绿"""
    x, y = F(u, v); m.box('mid', x, y, z - .034, w * .8, d * .8, .034, 0, 1.25); m.box('con', x, y, z, w, d, .010); m.box('plant', x, y, z + .004, w - .017, d - .015, .010); m.box('dark', x, y, -.3, .014, .014, .3 + z - .04)
def planters(m, r):
    for s in (-1, 1):
        for i in range(6):                                                               # 主渠两边挨着的两列
            for u in (.158, .291):
                if r.random() < .9: planter(m, s * u, .03 - i * .064, .085)
        for v in ((-.40, -.46, -.62, -.68, -.90) if s > 0 else (-.36, -.42, -.55, -.74, -.80)):                                  # 细渠上挂的一串串
            planter(m, s * .24 + .052, v, .085)
            if r.random() < .7: planter(m, s * .24 - .052, v - .02, .078)
        for v in (-.34, .02): planter(m, s * .605 - s * .055, v, .08); planter(m, s * .605 + s * .055, v - .02, .08)
def houses(m, r):
    v = .47
    while v > -.54:
        d = r.choice((.022, .026, .032)); u = .135
        while u < (.98 if v > .18 else .72 if v > -.20 else .60):
            w = r.choice((.020, .024, .026, .030, .045, .062)); um = u + w / 2; pr = (.96 if v > -.30 else .72) * (1 if um < .6 else .5) * (.55 if v < -.44 else 1)
            for s in (-1, 1):
                if (abs(v - .165) < .06 and um < .29) or (abs(um - .425) < .105 and -.33 < v < .44) or any(abs(um - q) < w / 2 + .012 for q in (.24, .605, .733, .865, .99)) or (um < .33 and -.32 < v < .07) or r.random() > pr: continue
                h = r.choice((.018, .024, .030, .040)) if w < .04 else r.choice((.026, .046)); k = r.choice(('con', 'white', 'white', 'pane', 'pane')); cell(m, k, *sorted((s * u, s * (u + w))), v - d, v, -.2, .02 + h)
                if w >= .04: cell(m, 'mid', *sorted((s * (u + .006), s * (u + w - .006))), v - d + .006, v - .005, .02 + h, .023 + h); r.random() < .7 and cell(m, 'white', *sorted((s * (u + .01), s * (u + .024))), v - d * .7, v - d * .3, .02 + h, .034 + h)
            u += w + r.choice((.005, .006, .008, .018))
        v -= d + r.choice((.010, .012, .020))
def build(m):
    r = random.Random(47); used = Used(); dam(m); gate(m); channels(m); hub(m); ground(m, r); houses(m, r); planters(m, r)
    river(m, r, used); fields(m, r, used)
    for u, w, a, b, bits in OUT: used.mark(u - w / 2, u + w / 2, b, a)
    trees(m, r, used)

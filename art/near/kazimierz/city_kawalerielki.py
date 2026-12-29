"""大骑士领（卡瓦莱利亚基）：卡西米尔的首都，夜里的移动城市。
楼照 Avg_bg_bg_kxstreet.png（斜边楼、玻璃楼、弧面大屏楼、尖塔、方直细楼、矮宽楼、收分楼），灯照 Avg_bg_bg_23_G07.png，竞技场照 Avg_bg_bg_arena_1.png，底盘照《大地巡旅》2 章 15 页的剖面。
逆光、夜景：楼顶黑，亮的是街沟、朝南的屏和成组的窗。"""
from citykit import *
S_, C_ = math.sin, math.cos
MAT = {  # 名字: (颜色, 粗糙度, 自发光)
    # 楼
    'body': ('#232d2f', .55, 0), 'pale': ('#2c383b', .55, 0), 'deep': ('#1b2324', .6, 0), 'edge': ('#46524f', .6, 0), 'rib': ('#36423f', .6, 0), 'roof': ('#161d1d', 1, 0), 'mech': ('#232b2b', 1, 0), 'steel': ('#8d9a92', .5, .10), 'black': ('#0c1010', .9, 0), 'trim': ('#73837b', .5, .07),
    # 老房子
    'old1': ('#2e2624', .9, 0), 'old2': ('#3a2c2a', .9, 0), 'old3': ('#332b26', .9, 0), 'tile1': ('#262d2c', .7, 0), 'tile2': ('#323a38', .65, 0), 'tile3': ('#3a3432', .7, 0), 'stone': ('#5a4e46', .9, 0),
    # 底盘
    'deck': ('#1d2526', .9, 0), 'curb': ('#2f3b3c', .8, 0), 'hull': ('#3a4747', .75, 0), 'hull2': ('#4a5856', .75, 0), 'pit': ('#0d1212', .95, 0), 'foot': ('#2f3a39', .9, 0), 'road': ('#151b1c', .24, 0), 'rust': ('#7a3a28', .8, .05), 'mark': ('#6d7a72', .8, .12),
    'hw': ('#e3cf9a', .7, .66), 'hc': ('#4fb39a', .7, .50), 'ho': ('#d8532a', .7, .46), 'hw2': ('#9c8a62', .7, .34), 'hc2': ('#2f7768', .7, .34), 'ho2': ('#86371f', .7, .40), 'hdim': ('#121818', .9, 0),
    # 灯：窗
    'w1': ('#d8c8a0', .7, .62), 'w2': ('#8fb8bc', .7, .55), 'w3': ('#a88ab8', .7, .55), 'd1': ('#d8c8a0', .7, .13), 'd2': ('#8fb8bc', .7, .12), 'd3': ('#a88ab8', .7, .13), 'shop': ('#c2a35f', .7, .60), 'lamp': ('#e2c995', .7, .75), 'white': ('#e9efe6', .7, 1.2),
    # 灯：招牌和屏
    'mag': ('#e52ae5', .7, .85), 'mag2': ('#c0408c', .7, .62), 'mag3': ('#b15e88', .7, .40), 'mag4': ('#6e2a5c', .7, .40), 'cy': ('#22b7d8', .7, .75), 'cy2': ('#2390ac', .7, .50), 'cy3': ('#1d5c6c', .7, .40), 'org': ('#d9772f', .7, .62), 'yel': ('#c9c46e', .7, .50), 'lil': ('#cdbfe0', .7, .62), 'ink': ('#151a1c', .8, .0), 'emb': ('#f2efe6', .7, 1.0), 'inL': ('#4a1838', .7, .30), 'inR': ('#113f49', .7, .32),
    'gap1': ('#d02cc4', .7, .50), 'gap2': ('#9a2f86', .7, .36), 'gap3': ('#54244c', .7, .30), 'floor1': ('#e6a2dc', .7, .70), 'floor2': ('#8d3a80', .7, .26), 'floor3': ('#6b5630', .7, .22), 'burst': ('#f3d3ee', .7, 1.25),
    # 藏在灯罩下面、只照人不露面的灯
    'dwarm': ('#ffc070', .7, 34), 'dmag': ('#ff50e0', .7, 34), 'dcy': ('#60d8ff', .7, 30), 'dwhite': ('#c4f2f0', .7, 85), 'dacid': ('#d8d870', .7, 24), 'dwall': ('#c4d6c4', .7, 75), 'dpink': ('#ff6a80', .7, 26),
    # 尖塔
    'sail': ('#27312f', .55, 0), 'sail2': ('#3a4641', .5, 0),
    # 竞技场
    'seat': ('#33403f', .8, 0), 'seat2': ('#27312f', .8, 0), 'aisle': ('#55635f', .8, 0), 'turf': ('#2f5c4a', .9, .20), 'turf2': ('#234438', .9, .13), 'line': ('#a9d8d2', .7, .50), 'led': ('#8fdce6', .7, .60), 'rim': ('#a6dfe4', .7, .58), 'canopy': ('#3f4b48', .8, 0),
    # 感染者聚集区
    'tin1': ('#4a3a30', .85, 0), 'tin2': ('#3c4540', .85, 0), 'tin3': ('#2f4248', .85, 0), 'tin4': ('#5a4a34', .85, 0), 'pink': ('#c0506a', .7, .85), 'pink2': ('#8a3850', .7, .45), 'acid': ('#b6c04a', .7, .8), 'cloth1': ('#6a3a38', .9, .04), 'cloth2': ('#4a6a78', .9, .04),
    'sign': ('#3f7a5c', .7, .22), 'signb': ('#2f55a0', .7, .32)}
ZD = .18                                                                                        # 城面高
A0 = math.atan2(.09, .97)                                                                       # 大街的走向，城南半边的房子都跟着它
A, B, C, D = (.12, -.95), (.03, .05), (-.36, .90), (.42, .92)                                   # 南北大街、西北街、东北街
OUT = [(-.88, -.45), (-.60, -.785), (.075, -.90), (.47, -.90), (.915, -.36), (.915, .30), (.79, .66), (.42, .89), (-.62, .83), (-.88, .56)]   # 底盘外形，逆时针
WEST = -.80                                                                                     # 对接边让出来的一条
NOTCH = (-.27, -.035, .20, .435)                                                                # 四个对接口的 y

# ---------- 小工具 ----------
def loc(x, y, a=0):
    ca, sa = C_(a), S_(a); return lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
def clip(P, a, b, off=0.):
    """凸多边形只留有向线 a→b 左边、再往左退 off 的那一半"""
    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l; f = lambda p: (p[0] - a[0]) * nx + (p[1] - a[1]) * ny - off; o = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]; fp, fq = f(p), f(q)
        if fp >= 0: o.append(p)
        if fp * fq < 0: t = fp / (fp - fq); o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return o
def inset(P, t):
    n = len(P); Q = P
    for i in range(n): Q = clip(Q, P[i], P[(i + 1) % n], t)
    return Q
def dline(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))); return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)
lerp = lambda a, b, t: a + (b - a) * t
def cuts(P):
    """把多边形切成竖条，条里上下两条边都是直的：贴到弧面上用"""
    us = sorted({round(p[0], 5) for p in P}); us = sorted(set(us) | {round(us[0] + i * .012, 5) for i in range(1, int((us[-1] - us[0]) / .012) + 1)}); o = []
    for a, b in zip(us, us[1:]):
        if b - a < 1e-4: continue
        def hits(u):
            h = []
            for i in range(len(P)):
                (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
                if (x1 <= u) != (x2 <= u): h.append((y1 + (y2 - y1) * (u - x1) / (x2 - x1), i))
            return sorted(h)
        mid = hits((a + b) / 2)
        def at(i, u): (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]; return y1 + (y2 - y1) * (u - x1) / (x2 - x1)
        for (_, i), (_, j) in zip(mid[::2], mid[1::2]): o.append(((a, at(i, a)), (b, at(i, b)), (b, at(j, b)), (a, at(j, a))))
    return o

class Wall:
    """一面墙：u 沿墙（从左到右，看着墙时），z 高，e 往外凸多少。平墙和弧面同一套写法"""
    def __init__(s, m, at, w, seg=0): s.m, s.at, s.w, s.seg = m, at, w, seg
    def quad(s, k, u0, u1, z0, z1, e=.002):
        n = max(1, math.ceil((u1 - u0) / s.seg)) if s.seg else 1
        for i in range(n): p, q = s.at(lerp(u0, u1, i / n), e), s.at(lerp(u0, u1, (i + 1) / n), e); s.m.add(k, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [(0, 1, 2, 3)])
    def rib(s, k, u0, u1, z0, z1, e=.005):
        n = max(1, math.ceil((u1 - u0) / s.seg)) if s.seg else 1
        for i in range(n):
            a, b = lerp(u0, u1, i / n), lerp(u0, u1, (i + 1) / n); p, q, P, Q = s.at(a, -.001), s.at(b, -.001), s.at(a, e), s.at(b, e)
            s.m.add(k, [(*P, z0), (*Q, z0), (*q, z0), (*p, z0), (*P, z1), (*Q, z1), (*q, z1), (*p, z1)], [(0, 1, 5, 4), (4, 5, 6, 7), (3, 2, 1, 0)] + ([(1, 2, 6, 5)] if i == n - 1 else []) + ([(3, 0, 4, 7)] if i == 0 else []))
    def poly(s, k, P, e=.003):
        if not s.seg: s.m.add(k, [(*s.at(u, e), z) for u, z in P], [tuple(range(len(P)))]); return
        for q in cuts(P): s.m.add(k, [(*s.at(u, e), z) for u, z in q], [(0, 1, 2, 3)])
    def frame(s, k, u0, u1, z0, z1, t=.004, e=.005):
        s.rib(k, u0 - t, u1 + t, z1, z1 + t * 1.2, e); s.rib(k, u0 - t, u1 + t, z0 - t * 1.2, z0, e); s.rib(k, u0 - t, u0, z0, z1, e); s.rib(k, u1, u1 + t, z0, z1, e)
def down(m, k, x, y, z, q=.012, a=0, pole=None):
    """朝下照的灯：上面有罩子，从高处只看见一个小黑点和它照亮的地。pole 是灯杆立在哪、从多高立起，另有一根横臂伸到灯头"""
    if pole: m.box('edge', pole[0], pole[1], pole[2], .0055, .0055, z - pole[2] + .003, a); m.beam('edge', (pole[0], pole[1], z + .001), (x, y, z + .001), .0045, .004)
    P = [loc(x, y, a)(i * q / 2, j * q / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.add(k, [(*p, z) for p in P], [(3, 2, 1, 0)]); m.box('mech', x, y, z + .001, q + .003, q + .003, .003, a)
def walls(m, x, y, w, d, a):
    """看得见的墙：南面总有；转了角度的还有西面或东面"""
    T = loc(x, y, a); o = [Wall(m, lambda u, e: T(u, -d / 2 - e), w)]
    if a > .05: o.append(Wall(m, lambda u, e: T(-w / 2 - e, -u), d))
    if a < -.05: o.append(Wall(m, lambda u, e: T(w / 2 + e, u), d))
    return o

# ---------- 屏和招牌 ----------
def panel(W, u0, u1, z0, z1, kind, e=.006, frame='ink'):
    """一块屏：黑框、底色，再加一两个简单的色块。kind 是图案"""
    w, h = u1 - u0, z1 - z0; U = lambda t: u0 + w * t; Z = lambda t: z0 + h * t; W.rib(frame, u0 - .004, u1 + .004, z0 - .004, z1 + .004, e - .001); q = lambda k, a, b, c, d_, i=1: W.quad(k, U(a), U(b), Z(c), Z(d_), e + .0012 * i)
    if kind == 'mag': q('mag2', 0, 1, 0, 1, 0); W.poly('mag3', [(U(.0), Z(.0)), (U(.45), Z(.0)), (U(.8), Z(1)), (U(.35), Z(1))], e + .0012); q('lil', .12, .5, .16, .28, 2)
    elif kind == 'magv': q('mag', 0, 1, .55, 1, 0); q('mag2', 0, 1, 0, .55, 0); q('lil', .2, .8, .60, .72)
    elif kind == 'cy': q('cy2', 0, 1, 0, 1, 0); W.poly('cy', [(U(0), Z(.35)), (U(1), Z(.7)), (U(1), Z(1)), (U(0), Z(1))], e + .0012)
    elif kind == 'cyv': q('cy', 0, 1, .4, 1, 0); q('cy2', 0, 1, 0, .4, 0); q('ink', .2, .8, .44, .52)
    elif kind == 'half':
        for k, a, b in (('cy', .80, 1), ('cy2', .60, .80), ('cy3', .50, .60), ('mag4', .40, .50), ('mag2', .16, .40), ('mag', 0, .16)): q(k, 0, 1, a, b, 0)
        W.poly('emb', [(U(.5), Z(.33)), (U(.76), Z(.46)), (U(.76), Z(.66)), (U(.5), Z(.72)), (U(.24), Z(.66)), (U(.24), Z(.46))], e + .0012); W.poly('mag4', [(U(.5), Z(.42)), (U(.62), Z(.50)), (U(.62), Z(.61)), (U(.38), Z(.61)), (U(.38), Z(.50))], e + .0024); q('lil', .12, .88, .24, .275); q('lil', .25, .75, .18, .20)
    elif kind == 'zig':                                                                         # G07 左边高楼上那种白折线
        q('mag4', 0, 1, 0, 1, 0)
        for t in (.08, .56): W.poly('mag3', [(U(.04), Z(t + .34)), (U(.30), Z(t)), (U(.5), Z(t + .26)), (U(.7), Z(t)), (U(.96), Z(t + .34)), (U(.80), Z(t + .34)), (U(.68), Z(t + .17)), (U(.5), Z(t + .40)), (U(.32), Z(t + .17)), (U(.20), Z(t + .34))], e + .0012)
    elif kind == 'org':
        q('org', 0, 1, 0, 1, 0)
        for t in (.36, .64): W.poly('ink', [(U(t + .13 * C_(i * .785)), Z(.5 + .22 * S_(i * .785))) for i in range(8)], e + .0012)
    elif kind == 'yel': q('yel', 0, 1, 0, 1, 0); W.poly('lil', [(U(.18), Z(.15)), (U(.75), Z(.15)), (U(.85), Z(.45)), (U(.6), Z(.65)), (U(.3), Z(.6))], e + .0012)
    elif kind == 'x':                                                                           # kxstreet 弧面楼脚下那块白底黑叉
        q('lil', 0, 1, 0, 1, 0); W.poly('ink', [(U(.16), Z(.1)), (U(.36), Z(.1)), (U(.84), Z(.9)), (U(.64), Z(.9))], e + .0012); W.poly('ink', [(U(.64), Z(.1)), (U(.84), Z(.1)), (U(.36), Z(.9)), (U(.16), Z(.9))], e + .002)
    elif kind == 'dia':                                                                         # 斜边楼的菱形暖黄屏：外框是斜的，里面几块三角
        P = [(U(0), Z(.16)), (U(1), Z(0)), (U(1), Z(.84)), (U(0), Z(1))]; W.poly('ink', [(U(-.05), Z(.10)), (U(1.05), Z(-.08)), (U(1.05), Z(.90)), (U(-.05), Z(1.08))], e); W.poly('shop', P, e + .0012); W.poly('ink', [(U(.10), Z(.55)), (U(.62), Z(.50)), (U(.50), Z(.18))], e + .0024); W.poly('ink', [(U(.70), Z(.74)), (U(.92), Z(.68)), (U(.92), Z(.34))], e + .0024); W.poly('yel', [(U(.24), Z(.48)), (U(.50), Z(.46)), (U(.46), Z(.28))], e + .0036)
    elif kind == 'grey': q('d2', 0, 1, 0, 1, 0); q('mark', 0, 1, .55, 1); W.poly('w2', [(U(0), Z(.30)), (U(.22), Z(.62)), (U(.42), Z(.40)), (U(.66), Z(.80)), (U(1), Z(.44)), (U(1), Z(.24)), (U(.6), Z(.34)), (U(.3), Z(.16))], e + .0024)
    elif kind == 'white': q('lil', 0, 1, 0, 1, 0); q('mag3', .1, .9, .12, .3); q('cy2', .1, .5, .7, .85)
def pick(r): return r.choices(('mag', 'magv', 'half', 'cy', 'cyv', 'yel', 'white', 'zig'), (6, 6, 1.6, 1.4, 1.6, .6, 1, 2))[0]
def blade(m, x, y, z, w, h, k, a=0):
    """伸到街上的竖招牌：朝南一面亮"""
    T = loc(x, y, a); m.box('ink', x, y + .003, z - .003, w + .005, .005, h + .006, a); W = Wall(m, lambda u, e: T(u, -e), w); k2 = {'mag': 'mag2', 'cy': 'cy2', 'shop': 'yel', 'lil': 'mag3'}[k]; W.quad(k, -w / 2, w / 2, z + h * .34, z + h, .001); W.quad(k2, -w / 2, w / 2, z, z + h * .28, .001)
def board(m, x, y, z, w, h, kind, a=0):
    """楼顶立着的广告牌：两根腿一块屏"""
    T = loc(x, y, a)
    for s in (-.36, .36): m.box('mech', *T(s * w, .006), z, .006, .006, .02 + h * .8, a)
    m.box('ink', *T(0, .004), z + .014, w + .006, .005, h + .006, a); panel(Wall(m, lambda u, e: T(u, -e), w), -w / 2, w / 2, z + .017, z + .017 + h, kind, .002)

# ---------- 楼 ----------
WARM, COOL, LILA = ('w1', 'd1'), ('w2', 'd2'), ('w3', 'd3')
def tint(r): return r.choices((WARM, COOL, LILA), (5, 3, 2))[0]
def windows(W, r, z0, z1, zones=3, base=.05, fh=.0195, cw=.0125, e=.002, u0=None, u1=None, col=None):
    """窗：先划几片亮着的办公区，片里大半亮；片外零星几点。一片里颜色基本一致"""
    u0 = -W.w / 2 + .006 if u0 is None else u0; u1 = W.w / 2 - .006 if u1 is None else u1; nc = max(1, int((u1 - u0) / cw)); nf = int((z1 - z0) / fh); cw = (u1 - u0) / nc
    if nf < 1: return
    Zs = []
    for _ in range(zones): f = r.randint(0, nf - 1); c = r.randint(0, nc - 1); Zs.append((f, f + r.choice((1, 1, 2, 3, 5)), c - r.randint(0, 2), c + r.randint(2, max(2, nc)), col or tint(r), r.uniform(.6, .95)))
    own = col or tint(r)
    for f in range(nf):
        for c in range(nc):
            k = None
            for a, b, p, q, t, dn in Zs:
                if a <= f < b and p <= c < q and r.random() < dn: k = t[0] if r.random() < .62 else t[1]; break
            if not k and r.random() < base * 3: k = own[1] if r.random() < .72 else own[0]
            if k: W.quad(k, u0 + (c + .16) * cw, u0 + (c + .84) * cw, z0 + (f + .28) * fh, z0 + (f + .80) * fh, e)
def crown(m, r, x, y, w, d, z, a, mast=.3, k='edge', mech=True):
    """楼顶：一圈女儿墙（月光勾出来的亮边）、黑顶、机房、天线"""
    T = loc(x, y, a); t = .0065 if min(w, d) > .05 else .0045; h = .009 if min(w, d) > .05 else .006; mast = mast if min(w, d) > .045 else 0
    for u, v, p, q in ((0, -d / 2 + t / 2, w + .003, t), (0, d / 2 - t / 2, w + .003, t), (-w / 2 + t / 2, 0, t, d), (w / 2 - t / 2, 0, t, d)): m.box(k, *T(u, v), z - .003, p, q, h, a)
    m.box('roof', x, y, z - .002, w - t, d - t, .003, a)
    if mech and min(w, d) > .026:
        q = r.uniform(.30, .5); X, Y = T(r.uniform(-.14, .14) * w, r.uniform(.0, .16) * d); m.box('mech', X, Y, z, w * q, d * q * .8, r.uniform(.012, .026), a); X, Y = T(-.26 * w * r.choice((-1, 1)), -.2 * d); min(w, d) > .045 and m.box('mech', X, Y, z, .014, .014, .012, a)
        if r.random() < mast: m.box('edge', X, Y, z, .0065, .0065, r.uniform(.04, .08), a); 
def relief(m, W, z0, z1, style, k='rib'):
    n = max(2, round(W.w / .024)); s = W.w / n
    if style == 'fin':
        for i in range(n + 1): u = -W.w / 2 + i * s; W.rib(k, max(-W.w / 2, u - .0032), min(W.w / 2, u + .0032), z0, z1, .0055)
    elif style == 'band':
        for i in range(int((z1 - z0) / .0195) + 1): W.rib(k, -W.w / 2, W.w / 2, z0 + i * .0195 - .002, z0 + i * .0195 + .004, .005)
    elif style == 'grid':
        for i in range(0, n + 1, 2): u = -W.w / 2 + i * s; W.rib(k, max(-W.w / 2, u - .0032), min(W.w / 2, u + .0032), z0, z1, .005)
        for i in range(int((z1 - z0) / .078) + 1): W.rib(k, -W.w / 2, W.w / 2, z0 + i * .078, z0 + i * .078 + .006, .006)
    else:
        for s_ in (-1, 1): W.rib(k, s_ * W.w / 2 - (.007 if s_ > 0 else 0), s_ * W.w / 2 + (.007 if s_ < 0 else 0), z0, z1, .004)
def tower(m, r, x, y, w, d, z1, a=0, style=None, body=None, zones=3, base=.05, steps=None, scr=None, z0=ZD, mast=.3, shop=True, col=None):
    """普通高楼：steps 是往上一级级收的 [(缩放, 到多高的比例)]"""
    style = style or r.choice(('fin', 'band', 'grid', 'plain')); body = body or r.choice(('body', 'body', 'body', 'pale', 'deep')); H = z1 - z0; steps = steps or [(1, 1)]; zb = z0
    for i, (f, t) in enumerate(steps):
        zt = z0 + H * t; W_, D_ = w * f, d * f; m.box(body, x, y, zb - .02, W_, D_, zt - zb + .018, a)
        for W in walls(m, x, y, W_, D_, a): relief(m, W, zb + (.03 if i == 0 and shop else .004), zt - .004, style); windows(W, r, zb + (.034 if i == 0 else .008), zt - .010, max(1, round(zones * (zt - zb) / H)), base, col=col)
        crown(m, r, x, y, W_, D_, zt, a, mast if i == len(steps) - 1 else 0, mech=i == len(steps) - 1); zb = zt
    if shop:                                                                                    # 贴地一圈暖黄的店面
        W = walls(m, x, y, w, d, a)[0]; n = max(1, int(w / .022))
        for i in range(n):
            if r.random() < .55: u = -w / 2 + (i + .5) * w / n; W.quad('shop' if r.random() < .85 else 'mag2', u - w / n * .38, u + w / n * .38, z0 + .004, z0 + .017, .003)
        W.rib('edge', -w / 2 - .004, w / 2 + .004, z0 + .021, z0 + .027, .010)
    if scr: kind, u0, u1, p, q = scr; panel(walls(m, x, y, w, d, a)[0], u0 * w / 2, u1 * w / 2, p, q, kind, .009)
def cylinder(m, r, x, y, R, z1, band=2, n=20):
    """圆筒楼：一圈圈横窗"""
    m.prism('body', poly(n, R, 0, x, y), ZD - .02, z1); m.prism('edge', poly(n, R + .004, 0, x, y), z1 - .004, z1 + .006); m.prism('roof', poly(n, R - .004, 0, x, y), z1, z1 + .0075); m.prism('mech', poly(10, R * .5, 0, x, y), z1, z1 + .03, .9)
    W = Wall(m, lambda u, e: (x + (R + e) * S_(u / R), y - (R + e) * C_(u / R)), R * 2.8, .02)
    for i in range(int((z1 - ZD) / .039)): W.rib('rib', -R * 1.4, R * 1.4, ZD + .03 + i * .039, ZD + .036 + i * .039, .005)
    windows(W, r, ZD + .03, z1 - .012, 5, .06, .0195, .014)

# ---------- 老房子 ----------
def old(m, r, x, y, w, d, h, a, turret=False, lit=.5, z=ZD, flip=False):
    """石头老房子：山墙朝南，陡顶；大一点的角上带细尖顶的小塔楼"""
    T = loc(x, y, a); k = r.choice(('old1', 'old2', 'old3')); rk = r.choice(('tile1', 'tile2', 'tile2', 'tile3')); W, D_ = w / 2, d / 2; zt = z + h; o = .003
    if flip: v = [T(-W, -D_), T(W, -D_), T(W, D_), T(-W, D_)]; rh = d * .75; rg = [T(-W, 0), T(W, 0)]; m.add(k, [(*p, z - .01) for p in v] + [(*p, zt) for p in v] + [(*p, zt + rh) for p in rg], [(0, 1, 5, 4), (1, 2, 6, 9, 5), (2, 3, 7, 6), (3, 0, 4, 8, 7)]); m.add(rk, [(*p, zt) for p in v] + [(*p, zt + rh + .003) for p in rg], [(0, 1, 5, 4), (2, 3, 4, 5)])
    else:
        v = [T(-W, -D_), T(W, -D_), T(W, D_), T(-W, D_)]; rh = w * r.uniform(.8, 1.05); rg = [T(0, -D_), T(0, D_)]; m.add(k, [(*p, z - .01) for p in v] + [(*p, zt) for p in v] + [(*p, zt + rh) for p in rg], [(0, 1, 5, 8, 4), (1, 2, 6, 5), (2, 3, 7, 9, 6), (3, 0, 4, 7)])
        e = [T(-W - o, -D_ - o), T(W + o, -D_ - o), T(W + o, D_), T(-W - o, D_)]; g = [T(0, -D_ - o), T(0, D_)]; m.add(rk, [(*p, zt - .004) for p in e] + [(*p, zt + rh + .002) for p in g], [(1, 2, 5, 4), (3, 0, 4, 5)]); m.add('stone', [(*T(s * (W + o), -D_ - o), zt - .005) for s in (-1, 1)] + [(*T(s * (W - .004), -D_ - o), zt - .005) for s in (-1, 1)] + [(*T(0, -D_ - o), zt + rh + .003), (*T(0, -D_ - o), zt + rh - .007)], [(0, 2, 5, 4), (3, 1, 4, 5)])
        m.beam('stone', (*T(0, -D_ - o), zt + rh - .001), (*T(0, D_), zt + rh - .001), .0055, .005)
        if d > .036: m.box('stone', *T(W * .5 * r.choice((-1, 1)), D_ * .5), zt + rh * .3, .008, .010, rh * .7 + .006, a)
    Wl = Wall(m, lambda u, e_: T(u, -D_ - e_), w); n = max(1, int(w / .013))
    for f in range(max(1, int(h / .02))):
        for i in range(n):
            if r.random() < lit * .5: u = -W + (i + .5) * w / n; Wl.quad(r.choice(('w1', 'w1', 'd1', 'd1', 'd3', 'w3')), u - .0035, u + .0035, z + .008 + f * .02, z + .018 + f * .02, .002)
    if turret: s_ = r.choice((-1, 1)); pinnacle(m, k, rk, *T(s_ * W * .90, -D_ * .90), z, h + rh * .45, .0115, a); r.random() < .6 and Wl.quad('w1', s_ * W * .90 - .003, s_ * W * .90 + .003, zt + rh * .1, zt + rh * .1 + .011, .013)
def pinnacle(m, k, rk, x, y, z, h, R, a=0, H=.062):
    """细尖顶的小塔楼：六角塔身、一圈石檐、下宽上细的尖顶"""
    m.prism(k, poly(6, R, a, x, y), z, z + h); m.prism('stone', poly(6, R + .0035, a, x, y), z + h, z + h + .005); m.prism(rk, poly(6, R + .002, a, x, y), z + h + .005, z + h + .005 + H * .36, .45); m.prism('edge', poly(6, (R + .002) * .45, a, x, y), z + h + .005 + H * .36, z + h + H, .16)
def gothic(m, r, x, y, w, d, h, a=A0, z=ZD):
    """G07 街两边那种大块的石头老楼：陡坡顶、四角尖塔、一排高窗"""
    T = loc(x, y, a); m.box('old1', x, y, z - .01, w, d, h + .01, a); m.box('stone', x, y, z + h, w + .008, d + .008, .006, a); m.box('stone', x, y, z + h * .45, w + .005, d + .005, .005, a); P = [T(i * w / 2, j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; H = w * .72; e = [T(0, -d * .20), T(0, d * .20)]; m.add('tile2', [(*p, z + h + .006) for p in P] + [(*p, z + h + H) for p in e], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]); m.beam('edge', (*e[0], z + h + H - .002), (*e[1], z + h + H - .002), .006, .006)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): pinnacle(m, 'old2', 'tile2', *T(i * w * .47, j * d * .47), z, h + .016, .0120, a, .070 if j < 0 else .058)
    X, Y = T(0, -d / 2 - .002); m.add('old3', [(*T(-w * .24, -d / 2 - .004), z + h * .9), (*T(w * .24, -d / 2 - .004), z + h * .9), (*T(0, -d / 2 - .004), z + h + w * .34)], [(0, 1, 2)]); W = Wall(m, lambda u, e_: T(u, -d / 2 - e_), w); n = max(3, int(w / .017))
    for i in range(n):
        u = (i + .5) * w * .78 / n - w * .39; W.rib('stone', u - .0085, u - .0055, z + .02, z + h, .004)
        for f in (0, 1): r.random() < .60 and W.quad(r.choice(('w1', 'w1', 'd1', 'w3')), u - .0035, u + .0035, z + h * (.52 if f else .20), z + h * (.80 if f else .38), .003)
    W.quad('shop', -.012, .012, z + .002, z + .015, .006); W.quad('w1', -.0045, .0045, z + h * .97, z + h * 1.10, .006)

# ---------- 底盘 ----------
BEAT = [0, 0, 0]
def cell(W, u0, u1, z0, z1, k, R=.0125, dep=.009):
    """侧壁上一格圆角大窗洞：洞四周是壁板，往里退一段，洞底亮或不亮"""
    n = 4; c = [(u1 - R, z0 + R, -90), (u1 - R, z1 - R, 0), (u0 + R, z1 - R, 90), (u0 + R, z0 + R, 180)]; H = [(x + R * C_(math.radians(a + 90 * i / (n - 1))), y + R * S_(math.radians(a + 90 * i / (n - 1)))) for x, y, a in c for i in range(n)]; N = len(H)
    W.m.add('hull2', [(*W.at(u, .002), z) for u, z in H] + [(*W.at(u, -dep), z) for u, z in H], [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]); W.m.add(k, [(*W.at(u, -dep), z) for u, z in H], [tuple(range(N))]); return H
def plate(W, u0, u1, z0, z1, holes):
    """带洞的壁板：一行一行，洞与洞之间补上"""
    for (a, b, c, d_), H in holes:
        O = []
        for u, z in H:                                                                          # 洞边每个点往外推到这一格的边上
            du, dz = u - (a + b) / 2, z - (c + d_) / 2; O.append((a if abs(du) * (d_ - c) > abs(dz) * (b - a) and du < 0 else b if abs(du) * (d_ - c) > abs(dz) * (b - a) else u, d_ if abs(du) * (d_ - c) <= abs(dz) * (b - a) and dz > 0 else c if abs(du) * (d_ - c) <= abs(dz) * (b - a) else z))
        N = len(H); V = [(*W.at(u, .002), z) for u, z in H] + [(*W.at(u, .002), z) for u, z in O]; W.m.add('hull', V, [(i, N + i, N + (i + 1) % N, (i + 1) % N) for i in range(N)])
        for cu, cz in ((a, c), (b, c), (b, d_), (a, d_)):                                       # 四个角
            i = min(range(N), key=lambda i: abs(H[i][0] - cu) + abs(H[i][1] - cz) if True else 0); W.m.add('hull', [(*W.at(cu, .0018), cz)] + [(*W.at(*q[:1], .0018), q[1]) for q in (O[(i - 1) % N], O[i], O[(i + 1) % N])], [(0, 1, 2, 3)])
def side(m, r, p, q, full=True):
    """底盘的一段侧壁：三层窗洞、加强筋、升降梯竖槽、履带脚"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); tx, ty = (q[0] - p[0]) / L, (q[1] - p[1]) / L; nx, ny = ty, -tx; W = Wall(m, lambda u, e: (p[0] + tx * u + nx * e, p[1] + ty * u + ny * e), L); Z = (.040, .083, .124, .163)
    W.quad('pit', 0, L, .03, ZD, -.022); W.rib('hull2', 0, L, .163, ZD + .008, .004); W.rib('edge' if full else 'rib', 0, L, ZD + .002, ZD + .010, .016 if full else .007); W.rib('hull2', 0, L, .032, .042, .006)
    if not full: W.quad('hull', 0, L, .04, .163, .002)
    else:
        for j in range(int(L / .055)):                                                          # 檐下的灯
            if r.random() < .80: c = (j + .5) * .055; P = [W.at(c - .011, .007), W.at(c + .011, .007), W.at(c + .011, .0125), W.at(c - .011, .0125)]; m.add('dwall', [(*p_, ZD + .001) for p_ in P], [(0, 1, 2, 3)])
        u = .012; i = 0
        while u < L - .03:
            g = min(r.choice((.150, .165, .180)), L - u - .012)
            if L - u - g < .09: g = L - u - .012
            if i % 3 == 1 and g > .1:                                                           # 升降梯的竖槽：四五根竖片，中间一个小轿厢
                s = .050; W.quad('black', u, u + s, .042, .163, -.012)
                for j in range(4): W.rib('hull2', u + (j + .5) * s / 4 - .003, u + (j + .5) * s / 4 + .003, .042, .163, .004)
                W.quad('hw', u + s * .27, u + s * .48, .115, .127, -.004); u += s + .010; g -= s + .010
                W.rib('edge', u - .009, u - .002, .036, .168, .010)
            for row in range(3):
                ws = {2: r.choice(([1, 1, 1], [1, 1, 1], [1.6, 1])), 1: r.choice(([.5, 1.2], [1.2, .5], [.8, .8, .8])), 0: r.choice(([1], [1], [.6, 1.1]))}[row] if g > .10 else [1]; ws = [w * g / sum(ws) for w in ws]; a = u; hs = []
                for w in ws:
                    BEAT[row] += 1; c_ = '..o.....O....o..o......O..o.' if row == 0 else '.C...c....C....c.C....c...C.' if row == 1 else 'WW..w....WWW......w.W...ww....WW.....w'; c_ = c_[BEAT[row] % len(c_)]; on = c_ != '.'; k = {'.': 'hdim', 'o': 'ho2', 'O': 'ho', 'c': 'hc2', 'C': 'hc', 'w': 'hw2', 'W': 'hw'}[c_]; b = a + w; H = cell(W, a + .0055, b - .0055, Z[row] + .004, Z[row + 1] - .004, k); hs.append(((a, b, Z[row], Z[row + 1]), H))
                    if on:                                                                      # 洞里的东西：上层一排排小楼板，中层架子，下层一排滚筒
                        if row == 2: W.rib('hull', a + .012, b - .012, Z[2] + .017, Z[2] + .021, -.003)
                        for j in range(int(w / .022)): W.rib('hdim' if row != 2 else 'hull', a + .014 + j * .022, a + .014 + j * .022 + (.006 if row else .010), Z[row] + .005, Z[row] + (.012 if row == 2 else .015), -.004)
                    a = b
                plate(W, u, u + g, Z[row], Z[row + 1], hs)
            u += g; W.rib('edge', u - .0045, u + .0045, .036, .170, .012); i += 1; u += .002
    n = max(2, int(L / .092)); s = L / n
    for i in range(n):                                                                          # 履带脚：两层梯形块，露在壁外一点，和壁之间一道暗缝
        c = (i + .5) * s; o = .012 if nx > .8 or nx < -.8 else .026
        for z0, z1, g, f in ((-.3, .012, 1., .92), (.014, .028, .86, .86)):
            hw = s * .40 * g; P = [W.at(c - hw, o * g), W.at(c + hw, o * g), W.at(c + hw, -.06), W.at(c - hw, -.06)]; m.prism('foot', P, z0, z1, f)
        W.rib('hull2', c - s * .15, c + s * .15, .022, .034, o * .5)
def chassis(m, r, L):
    """侧壁一段段拼成：地块之间的缝把它断开，断口里漏光"""
    m.prism('pit', inset(OUT, .045), -.3, .095); V = ((*[A, B], .037), (*L[2], .013))
    for i in range(len(OUT) - 1):                                                               # 西边的对接边单独做
        p, q = OUT[i], OUT[i + 1]; l = math.hypot(q[0] - p[0], q[1] - p[1]); X = []
        for a, b, g in V:
            dx, dy = b[0] - a[0], b[1] - a[1]; k = (q[0] - p[0]) * dy - (q[1] - p[1]) * dx
            if i < 5 and abs(k) > 1e-6: t = ((a[0] - p[0]) * dy - (a[1] - p[1]) * dx) / k; g = g * math.hypot(dx, dy) / abs(k) * l; 0 < t * l - g and t * l + g < l and X.append((t * l, g))
        at = lambda u: (p[0] + (q[0] - p[0]) * u / l, p[1] + (q[1] - p[1]) * u / l); u = 0; n = ((q[1] - p[1]) / l, -(q[0] - p[0]) / l)
        for c, g in sorted(X):
            side(m, r, at(u), at(c - g)); u = c + g; W = Wall(m, lambda u_, e: (at(c + u_)[0] + n[0] * e, at(c + u_)[1] + n[1] * e), g * 2); W.quad('gap2', -g, g, .045, .10, -.030); W.quad('gap1', -g, g, .10, ZD - .012, -.030)
            for s in (-1, 1): e0, e1 = W.at(s * g, .003), W.at(s * g, -.05); m.add('hull2', [(*e0, .03), (*e1, .03), (*e1, ZD), (*e0, ZD)], [(0, 1, 2, 3)]); m.box('edge', *W.at(s * (g + .009), -.008), ZD, .016, .016, .034 if g > .03 else .018); m.box('lamp', *W.at(s * (g + .009), -.008), ZD + (.034 if g > .03 else .018), .010, .010, .007)
            for z in (.075, .125): W.rib('hull', -g, g, z, z + .009, -.012)                     # 两块之间的连接杆
        side(m, r, at(u), q, full=i < 5)
def piers(m, r):
    for i in range(6):
        p, q, t = OUT[i - 1], OUT[i], OUT[(i + 1) % len(OUT)]; a0, a1 = math.atan2(q[1] - p[1], q[0] - p[0]), math.atan2(t[1] - q[1], t[0] - q[0]); a = (a0 + a1) / 2 if i else a1 / 2 - math.pi / 4; T = loc(*((q[0] * .995, q[1] * .992) if 0 < i < 4 else (q[0] * .962, q[1] * .97)), a)
        x, y = T(0, .006); m.box('hull', x, y, .026, .046, .036, ZD - .012, a); m.box('hull2', x, y, ZD - .010, .054, .044, .012, a); m.box('mech', x, y, ZD + .002, .030, .024, .018, a); m.box('lamp', *T(0, -.004), ZD + .020, .010, .008, .006, a); m.prism('foot', [T(u, v) for u, v in ((-.040, -.034), (.040, -.034), (.040, .05), (-.040, .05))], -.3, .022, .9)
        for s in (-1, 1): m.box('black', *T(s * .011, -.0125), .050, .006, .002, .100, a)
    I = inset(OUT, .030)
    for i in range(len(I)):
        p, q = I[i], I[(i + 1) % len(I)]; L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int(L / .075)
        if p[0] < WEST and q[0] < WEST: continue
        for j in range(n): t = (j + .5) / n; r.random() < .7 and m.box('w1', lerp(p[0], q[0], t), lerp(p[1], q[1], t), ZD + .004, .0065, .0065, .008)
def docks(m, r):
    """西边：笔直的对接边，四个方缺口，缺口里是一排锈红的圆接口"""
    x0, x1 = OUT[0][0], WEST; ys = [OUT[0][1]] + [v for n in NOTCH for v in (n - .045, n + .045)] + [OUT[-1][1]]
    for a, b in zip(ys[::2], ys[1::2]):
        m.prism('deck', [(x0, a), (x1, a), (x1, b), (x0, b)], -.02, ZD); m.box('edge', x0 + .004, (a + b) / 2, ZD - .012, .010, b - a, .020)
        for y in (a, b): m.box('edge', (x0 + x1) / 2, y + (.003 if y == a else -.003), ZD - .004, x1 - x0, .007, .009)
        n = max(1, int((b - a) / .045))
        for i in range(n): i % 2 == 0 and m.box('w1', x0 + .016, a + (i + .5) * (b - a) / n, ZD, .007, .007, .006)
    for i, y in enumerate(NOTCH):
        m.box('pit', x0 + .04, y, -.1, .08, .09, .16)
        for j in range(4): Y = y - .0255 + j * .017; P = [(x0 + .022 + .038 * C_(t * .5236), .134 + .038 * S_(t * .5236)) for t in range(12)]; m.add('rust', [(u, Y - .0058, z) for u, z in P] + [(u, Y + .0058, z) for u, z in P], [tuple(range(12)), tuple(range(23, 11, -1))] + [(t, (t + 1) % 12, 12 + (t + 1) % 12, 12 + t) for t in range(12)])
        m.box('hull2', x0 + .070, y, .06, .02, .086, ZD - .06)                                  # 接口后面的座
        for s in (-1, 1): m.box('mark', x1 + .035, y + s * .034, ZD + .0005, .13, .006, .001); (m.box('mech', x0 + .012, y + s * .052, ZD, .010, .010, .020), m.box('white', x0 + .012, y + s * .052, ZD + .020, .009, .009, .006), down(m, 'dwarm', x0 + .040, y + s * .054, ZD + .040, .007, 0, (x0 + .052, y + s * .054, ZD)))
        m.box('mark', x1 + .10, y, ZD + .0005, .007, .068, .001)
        m.box('mech', x1 + .02, y + .064, ZD, .03, .022, .03); m.box('w1', x1 + .02, y + .052, ZD + .012, .014, .002, .008)

# ---------- 几座认得出的楼 ----------
def slant(m, r, x=-.455, y=.205):
    """斜边楼：西边外墙从半腰往下撇开成一条弧，东边直；墙上窗很少，亮着几组；低处一块菱形边的暖黄屏"""
    z1 = .845; w, d = .125, .135; ys, yn = y - d / 2, y + d / 2; xe = x + w / 2; zk = .56; xw = lambda z: x - w / 2 - (.125 * ((zk - z) / (zk - ZD)) ** 1.75 if z < zk else 0) + .014 * max(0, (z - zk) / (z1 - zk)); N = 16; zs = [ZD - .02] + [lerp(ZD, z1, i / N) for i in range(1, N + 1)]
    for a, b in zip(zs, zs[1:]): p, q = xw(a), xw(b); m.add('deep', [(p, ys, a), (xe, ys, a), (xe, yn, a), (p, yn, a), (q, ys, b), (xe, ys, b), (xe, yn, b), (q, yn, b)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); m.add('trim', [(p - .004, ys - .004, a), (p + .005, ys - .004, a), (q + .005, ys - .004, b), (q - .004, ys - .004, b), (p - .004, yn, a), (q - .004, yn, b)], [(0, 1, 2, 3), (4, 0, 3, 5)])      # 斜边上一道亮棱
    W = Wall(m, lambda u, e: (x + u, ys - e), w)
    for i in range(15): z = ZD + .045 + i * .041; W.rib('rib', xw(z) - x + .006, w / 2, z, z + .005, .004)          # 横缝
    W.rib('rib', .010, .018, ZD + .02, z1 - .004, .007); W.rib('rib', w / 2 - .007, w / 2, ZD, z1, .006)             # 南墙分成两片，右片是斜格
    for i in range(11): z = ZD + .26 + i * .034; W.poly('rib', [(.020, z), (.020, z + .006), (w / 2 - .008, z + .034), (w / 2 - .008, z + .028)], .003)
    for u, z, n in ((-.028, .765, 3), (-.040, .640, 4), (-.038, .555, 3), (-.052, .455, 3), (-.092, .375, 3), (-.115, .295, 4), (.028, .700, 2)):                      # 一组组亮着的窗，别处全黑
        for i in range(n): W.quad('w1' if r.random() < .8 else 'yel', u + i * .0115, u + i * .0115 + .0085, z, z + .015, .005)
        if n > 2: W.quad('d1', u + .004, u + .024, z + .021, z + .029, .005)
    panel(W, -.022, .076, .275, .395, 'dia', .012); crown(m, r, (xw(z1) + xe) / 2, y, xe - xw(z1), d, z1, 0, 1); m.box('mech', x + .01, y + .02, z1, .05, .05, .035)
def glass(m, r, x=-.275, y=.285):
    """玻璃楼：细高，竖条玻璃，顶上一道圆弧肩，斜插一根白钢架"""
    w, d, z1 = .118, .11, .925; ys, yn = y - d / 2, y + d / 2; top = lambda u: z1 - (.115 * (1 - math.sqrt(max(0, 1 - ((u + .1) / 1.1) ** 2))) if u > -.1 else (-.1 - u) * .03); us = [-1, -.55, -.1, .15, .34, .5, .63, .74, .84, .92, .97, 1]
    for a, b in zip(us, us[1:]): p, q = x + a * w / 2, x + b * w / 2; za, zb = top(a), top(b); m.add('pale', [(p, ys, ZD - .02), (q, ys, ZD - .02), (q, ys, zb), (p, ys, za), (p, yn, za), (q, yn, zb)], [(0, 1, 2, 3)]); m.add('roof', [(p, ys, za), (q, ys, zb), (q, yn, zb), (p, yn, za)], [(0, 1, 2, 3)]); m.beam('edge', (p, ys + .002, za - .004), (q, ys + .002, zb - .004), .008, .010)
    m.add('pale', [(x + w / 2, ys, ZD), (x + w / 2, yn, ZD), (x + w / 2, yn, top(1)), (x + w / 2, ys, top(1)), (x - w / 2, ys, ZD), (x - w / 2, yn, ZD), (x - w / 2, yn, top(-1)), (x - w / 2, ys, top(-1))], [(0, 1, 2, 3), (4, 5, 6, 7)]); W = Wall(m, lambda u, e: (x + u, ys - e), w)
    for i in range(7): u = -w / 2 + i * w / 6; W.rib('rib', max(-w / 2, u - .003), min(w / 2, u + .003), ZD + .02, top(u * 2 / w) - .006, .006)
    windows(W, r, ZD + .20, z1 - .10, 5, .12, .0195, .0098, col=COOL); W.quad('w2', -.05, .035, .838, .846, .007)
    a, b = (x - w * .62, ys - .012, .765), (x + w * .24, ys - .012, .900)                      # 斜插的白钢架：两根弦杆加腹杆
    for o in (0, .026): m.beam('steel', (a[0], a[1], a[2] + o), (b[0], b[1], b[2] + o), .010, .009)
    for i in range(6): t = i / 5; X, Z = lerp(a[0], b[0], t), lerp(a[2], b[2], t); m.box('steel', X, a[1], Z, .007, .008, .032)
    m.box('white', b[0], b[1] - .004, b[2] + .008, .014, .010, .016)
def helmet(W, cu, cz, w, h, e):
    """马头盔徽记：骑士头盔的侧影朝右，盔顶斜插三根长枪（离竖直 16 度）"""
    P = lambda L: [(cu + (u - .5) * w, cz + (v - .5) * h) for u, v in L]
    W.poly('emb', P([(.09, .02), (.88, .02), (.84, .10), (.70, .21), (.685, .36), (.605, .495), (.665, .535), (.755, .455), (.845, .485), (.865, .570), (.765, .705), (.675, .805), (.605, .870), (.580, .990), (.490, .880), (.375, .825), (.275, .710), (.230, .570), (.245, .450), (.215, .350), (.115, .200)]), e)          # 一整块侧影：耳、额、吻、颈甲、肩甲
    for q in ([(.52, .650), (.53, .695), (.685, .640), (.665, .590)], [(.215, .400), (.24, .455), (.69, .290), (.685, .240)], [(.135, .225), (.165, .280), (.50, .045), (.42, .035)], [(.625, .035), (.68, .035), (.715, .185), (.67, .215)]): W.poly('inL', P(q), e + .0014)          # 眼缝和三道甲片的缝
    t = math.tan(math.radians(16)) * h / w
    for u, v0, v1 in ((.665, .86, 1.0), (.770, .74, 1.0), (.885, .62, 1.0)): du = (v1 - v0) * t; W.poly('emb', P([(u, v0), (u + .058, v0), (u + du + .042, v1 - .035), (u + du + .034, v1), (u + du - .012, v1 - .035)]), e)
def arc(m, r, x=-.150, y=.135):
    """弧面大屏楼：南面一整片鼓出来的弧面，顶边往东斜下去；弧面上半嵌大屏，上青下洋红，中间亮框里是马头盔徽记"""
    hw, sag = .118, .042; R = (hw * hw + sag * sag) / (2 * sag); yf = y - .030; yb = y + .075; at = lambda u, e=0: ((x + u * (1 + e / R)), yf - (math.sqrt(max(0, R * R - u * u)) - (R - sag)) * (1 + e / R) - e * .0); top = lambda u: .845 - .055 * ((u + hw) / (2 * hw)) ** 1.5; N = 16; us = [lerp(-hw, hw, i / N) for i in range(N + 1)]
    at = lambda u, e=0: (x + u + e * u / R, yf - (math.sqrt(R * R - u * u) - (R - sag)) - e * math.sqrt(1 - (u / R) ** 2))
    for a, b in zip(us, us[1:]): p, q = at(a), at(b); m.add('deep', [(*p, ZD - .02), (*q, ZD - .02), (*q, top(b)), (*p, top(a))], [(0, 1, 2, 3)]); m.add('roof', [(*p, top(a)), (*q, top(b)), (q[0], yb, top(b)), (p[0], yb, top(a))], [(0, 1, 2, 3)]); m.beam('edge', (*p, top(a) - .004), (*q, top(b) - .004), .010, .014)
    for s in (-1, 1): X = x + s * hw; zt = top(s * hw); m.add('body', [(X, yf, ZD), (X, yb, ZD), (X, yb, zt), (X, yf, zt)], [(0, 1, 2, 3)]); m.beam('edge', (X - s * .004, yf, zt - .003), (X - s * .004, yb, zt - .003), .007, .011)
    m.box('mech', x - .02, y + .035, .80, .10, .05, .055); m.box('mech', x + .06, y + .04, .78, .04, .04, .04); m.box('edge', x - .05, y + .05, .85, .0065, .0065, .07)
    W = Wall(m, at, hw * 2, .02)
    for s in (-1, 1): W.rib('edge', s * hw - (.008 if s > 0 else 0), s * hw + (.008 if s < 0 else 0), ZD, top(s * hw) - .006, .006)
    # 大屏：点阵灯，靠中间亮，往四边散掉
    z0, z1, fu, fz0, fz1 = .415, .800, .074, .508, .730; nc, nz = 16, 26
    for i in range(nc):
        for j in range(nz):
            u = lerp(-.095, .095, (i + .5) / nc); z = lerp(z0, z1, (j + .5) / nz)
            if z > top(u) - .022 or (abs(u) < fu + .012 and fz0 - .012 < z < fz1 + .012): continue
            f = max(0, 1 - abs(u) / .125) * (1 - abs(z - .62) / .30) + r.uniform(-.12, .12); up = z > .615 + r.uniform(-.02, .02); k = (('cy', 'cy2', 'cy3') if up else ('mag', 'mag2', 'mag4'))[0 if f > .30 else 1 if f > .14 else 2]; W.quad(k, u - .0046, u + .0046, z - .0055, z + .0055, .003)
    W.quad('inL', -fu, 0, fz0, fz1, .005); W.quad('inR', 0, fu, fz0, fz1, .005); W.frame('emb', -fu, fu, fz0, fz1, .0075, .009); helmet(W, 0, (fz0 + fz1) / 2, fu * 2 - .008, fz1 - fz0 - .012, .0075)
    windows(W, r, ZD + .055, z0 - .02, 3, .10, .0195, .0135)
    panel(W, .042, .102, .235, .312, 'x', .008); panel(W, -.098, -.035, .215, .262, 'cy', .008)
    m.box('old1', x, yf - .038, ZD - .01, hw * 2 + .03, .050, .040); F = Wall(m, lambda u, e: (x + u, yf - .063 - e), hw * 2 + .03)
    for i in range(10): r.random() < .75 and F.quad('shop', -.125 + i * .0255, -.125 + i * .0255 + .019, ZD + .005, ZD + .020, .002)
    F.rib('edge', -.135, .135, ZD + .026, ZD + .032, .006)
def horn(m, k, x, y, z, R, H, lean, bow=0., n=9, e=2.1):
    """一根往上甩的尖角：底宽，往上很快收细，尖头弯过去"""
    L = 14; V = []; F = []
    for i in range(L + 1):
        t = i / L; q = R * ((1 - t) ** e * .93 + .07 * (1 - t)) + .0012; cx = x + lean * t * t + bow * math.sin(math.pi * t); V += [(cx + q * C_(a * 2 * math.pi / n), y + q * .8 * S_(a * 2 * math.pi / n), z + H * t) for a in range(n)]
    for i in range(L):
        for a in range(n): b = (a + 1) % n; F.append((i * n + a, i * n + b, i * n + n + b, i * n + n + a))
    m.add(k, V, F)
def spire(m, r, x=.040, y=.085):
    """尖塔：街尽头一团帆形的屋面，往上甩出几根弯的尖角。背后是全城最亮的光，它是剪影"""
    m.prism('sail', poly(10, .088, 0, x, y), ZD - .02, ZD + .014); m.prism('sail2', poly(10, .090, 0, x, y), ZD + .012, ZD + .017)
    horn(m, 'sail', x - .006, y, ZD + .01, .058, .325, -.036, .016, e=1.75); horn(m, 'sail', x + .044, y - .006, ZD + .01, .040, .190, .034, -.014, e=1.8); horn(m, 'sail', x - .046, y - .004, ZD + .01, .032, .170, -.018, .010, e=1.8); horn(m, 'sail2', x + .068, y - .01, ZD + .008, .030, .085, .022, -.012); horn(m, 'sail2', x - .074, y - .012, ZD + .008, .026, .060, -.022, .006); horn(m, 'sail', x + .010, y - .038, ZD + .006, .045, .070, .020, 0)
def blaze(m, r):
    """街尽头那一团光：整面楼被照透，贴地发白，往上往两边一格格散成洋红，再暗下去"""
    x, y = .055, .235; w = .215; H = .27; m.box('deep', x, y + .03, ZD - .02, w, .06, H + .02); W = Wall(m, lambda u, e: (x + u, y - e), w); nc, nz = 17, 19
    for i in range(nc):
        for j in range(nz):
            u = (i + .5) / nc - .5; z = (j + .5) / nz; f = 1.12 - math.hypot(u * 1.75, z * .98) + r.uniform(-.09, .09); k = 'burst' if f > .60 else 'floor1' if f > .42 else 'mag3' if f > .26 else 'mag4' if f > .10 else None
            if k: W.quad(k, u * w - w / nc * .42, u * w + w / nc * .42, ZD + .002 + z * H - H / nz * .40, ZD + .002 + z * H + H / nz * .40, .002)
    crown(m, r, x, y + .03, w, .06, ZD + H, 0, 0); m.prism('floor1', poly(12, .075, 0, x - .01, y - .065), ZD - .006, ZD - .003)
    for u in (-.075, .085): m.box('body', x + u, y - .012, ZD, .018, .03, .20); W.quad('mag', u - .006, u + .006, ZD + .05, ZD + .16, .030)
def column(m, r, x=.245, y=.225):
    """方直细楼：四方柱子，通身细横线，顶上南面一小块方屏"""
    tower(m, r, x, y, .104, .104, .970, 0, 'band', 'pale', 6, .07, col=None, mast=0); W = walls(m, x, y, .104, .104, 0)[0]; W.rib('black', -.048, .048, .875, .953, .007); W.quad('mag2', -.043, .043, .881, .947, .009); W.quad('mag', -.043, .043, .881, .897, .0095); W.poly('emb', [(-.036, .890), (-.006, .890), (.006, .914), (.036, .914), (.036, .940), (.004, .940), (-.010, .916), (-.036, .916)], .0105)
    for z in (.46, .70): W.rib('edge', -.052, .052, z, z + .010, .009)                          # 设备层的两道粗线
def wide(m, r, x=.462, y=.070):
    """矮宽楼：右上角圆的，南面三块屏"""
    w, d, z1 = .215, .125, .520; ys, yn = y - d / 2, y + d / 2; Rr = .05; us = [-w / 2, w / 2 - Rr] + [w / 2 - Rr + Rr * S_(i * math.pi / 12) for i in range(1, 7)]; top = lambda u: z1 if u <= w / 2 - Rr else z1 - Rr + math.sqrt(max(0, Rr * Rr - (u - w / 2 + Rr) ** 2))
    for a, b in zip(us, us[1:]): za, zb = top(a), top(b); m.add('body', [(x + a, ys, ZD - .02), (x + b, ys, ZD - .02), (x + b, ys, zb), (x + a, ys, za)], [(0, 1, 2, 3)]); m.add('roof', [(x + a, ys, za), (x + b, ys, zb), (x + b, yn, zb), (x + a, yn, za)], [(0, 1, 2, 3)]); m.beam('edge', (x + a, ys + .002, za - .004), (x + b, ys + .002, zb - .004), .008, .010)
    m.add('body', [(x + s * w / 2, q, z) for s in (-1, 1) for q, z in ((ys, ZD), (yn, ZD), (yn, top(s * w / 2)), (ys, top(s * w / 2)))], [(0, 1, 2, 3), (4, 5, 6, 7)]); W = Wall(m, lambda u, e: (x + u, ys - e), w); relief(m, W, ZD + .03, z1 - .055, 'band'); windows(W, r, ZD + .034, z1 - .02, 4, .10)
    panel(W, -.100, -.050, .350, .505, 'cyv', .009); panel(W, .010, .078, .440, .500, 'white', .009); W.quad('mag2', .012, .076, .444, .496, .0125); W.quad('lil', .018, .046, .462, .478, .0137); panel(W, -.022, .085, .275, .335, 'yel', .009); m.box('mech', x - .03, y + .02, z1, .08, .05, .022); m.box('mech', x - .08, y - .02, z1, .03, .02, .016)
    W.rib('edge', -w / 2 - .004, w / 2 + .004, ZD + .024, ZD + .031, .011); [W.quad('shop', -.10 + i * .026, -.10 + i * .026 + .019, ZD + .005, ZD + .019, .002) for i in range(8) if i not in (2, 5)]
def stepped(m, r, x=.640, y=.215):
    """收分楼：横条很密，一级级往上收，顶是尖的，半腰一块橙屏"""
    zb = ZD
    for w, zt in ((.150, .36), (.132, .455), (.108, .525), (.080, .575), (.050, .605)):
        d = w * .92; m.box('pale', x, y, zb - .01, w, d, zt - zb + .01, -.08); 
        for W in walls(m, x, y, w, d, -.08): relief(m, W, zb + .004, zt - .002, 'band', 'edge' if zt > .5 else 'rib'); windows(W, r, zb + .006, zt - .006, 2, .14)
        crown(m, r, x, y, w, d, zt, -.08, 0, mech=False); zb = zt
    m.prism('edge', [loc(x, y, -.08)(u, v) for u, v in ((-.022, -.02), (.022, -.02), (.022, .02), (-.022, .02))], .605, .655, .06); T = loc(x, y, -.08); W = Wall(m, lambda u, e: T(u, -.069 - e), .15); panel(W, -.012, .070, .285, .345, 'org', .010); panel(W, -.066, -.028, .225, .262, 'cy', .008)

# ---------- 竞技场 ----------
AX, AY = -.432, -.325
def arena(m, r):
    """敞口的圆角长方碗：六级看台、长方场地、外沿一圈亮线、西端吊着记分屏、四角灯柱"""
    a = .02; T = loc(AX, AY, a); z = ZD
    def ring(hw, hd, rd, n=5):
        """圆角长方形一圈点，每一段再切成 宽的座位 + 窄的过道"""
        P = []; E = [(hw - rd, -hd, hw - rd, -hd + rd, -90), (hw, hd - rd, hw - rd, hd - rd, 0), (-hw + rd, hd, -hw + rd, hd - rd, 90), (-hw, -hd + rd, -hw + rd, -hd + rd, 180)]; S0 = [(-hw + rd, -hd), (hw, -hd + rd), (hw - rd, hd), (-hw, hd - rd)]
        for (x1, y1, cx, cy, a0), (x0, y0), k in zip(E, S0, (8, 4, 8, 4)):
            for i in range(k):
                for f in (0, .80): t = (i + f) / k; P.append((lerp(x0, x1, t), lerp(y0, y1, t)))
            for i in range(n):
                for f in (0, .80): t = math.radians(a0 + 90 * (i + f) / n); P.append((cx + rd * C_(t), cy + rd * S_(t)))
        return P
    N = 6; I, O = (.158, .078, .028), (.243, .172, .105); hz = lambda v, t: .012 + t * (.088 + .032 * max(-1, min(1, v / .15)))            # 北边高、南边矮，看得进碗里
    R = [ring(*(lerp(p, q, i / N) for p, q in zip(I, O))) for i in range(N + 1)]; n = len(R[0]); X = lambda p, h: (*T(*p), z + h)
    m.prism('black', [T(*p) for p in ring(.25, .18, .11)], z - .01, z + .001)
    for i in range(N):
        h0 = [hz(p[1], (i - 1) / N) if i else 0. for p in R[i]]; h1 = [hz(p[1], i / N) for p in R[i]]
        for j in range(n):
            k = (j + 1) % n; m.add('led' if i == 0 else 'aisle' if j % 2 else 'seat2', [X(R[i][j], h0[j]), X(R[i][k], h0[k]), X(R[i][k], h1[k]), X(R[i][j], h1[j])], [(0, 1, 2, 3)])
            m.add('aisle' if j % 2 else 'seat' if i % 2 else 'seat2', [X(R[i][j], h1[j]), X(R[i][k], h1[k]), X(R[i + 1][k], h1[k]), X(R[i + 1][j], h1[j])], [(0, 1, 2, 3)])
    P0, P1, P2 = R[N], ring(.250, .179, .110), ring(.258, .187, .116)
    for j in range(n):                                                                          # 外沿：一圈细亮线，外墙有竖筋
        k = (j + 1) % n; h = [hz(P0[q][1], 1.12) for q in (j, k)]; m.add('rim', [X(P0[j], h[0]), X(P0[k], h[1]), X(P1[k], h[1] + .001), X(P1[j], h[0] + .001)], [(0, 1, 2, 3)]); m.add('seat2', [X(P0[j], h[0] - .02), X(P0[k], h[1] - .02), X(P0[k], h[1]), X(P0[j], h[0])], [(0, 1, 2, 3)]); m.add('edge', [X(P1[j], h[0]), X(P1[k], h[1]), X(P2[k], h[1] - .004), X(P2[j], h[0] - .004)], [(0, 1, 2, 3)]); m.add('body' if j % 2 == 0 else 'edge', [X(P2[j], h[0] - .004), X(P2[k], h[1] - .004), X(P2[k], -.01), X(P2[j], -.01)], [(0, 1, 2, 3)])
    B0, B1 = ring(.226, .152, .094), ring(.286, .212, .134)                                     # 北半边和两头的顶棚：一道弯月形的浅色板，下面有柱子
    for j in range(n):
        k = (j + 1) % n; f = lambda p: max(0., min(1., (p[1] + .005) / .10)); a_, b_ = f(B0[j]), f(B0[k])
        if a_ <= 0 and b_ <= 0: continue
        q = lambda i, w, c: (lerp(P1[i][0], (B0 if c == 0 else B1)[i][0], w), lerp(P1[i][1], (B0 if c == 0 else B1)[i][1], w)); H = lambda i, w, c: hz(P1[i][1], 1.12) + .016 + .026 * w + (.010 if c == 0 else -.006); m.add('canopy' if j % 2 == 0 else 'edge', [X(q(j, a_, 0), H(j, a_, 0)), X(q(k, b_, 0), H(k, b_, 0)), X(q(k, b_, 1), H(k, b_, 1)), X(q(j, a_, 1), H(j, a_, 1))], [(0, 1, 2, 3)])
        if j % 2: m.box('edge', *T(*P1[j]), z + hz(P1[j][1], 1.1), .006, .006, .036)
    m.box('turf', *T(0, 0), z, .305, .146, .004, a)                                             # 场地：两条长道，几道直线分区
    for u, v, w, d in ((-.075, -.036, .13, .058), (.082, .036, .11, .058)): m.box('turf2', *T(u, v), z + .003, w, d, .0022, a)
    for u, v, w, d in ((0, -.071, .306, .0065), (0, .071, .306, .0065), (-.150, 0, .0065, .146), (.150, 0, .0065, .146), (0, 0, .306, .0065), (.018, 0, .0065, .146), (-.095, .035, .0065, .07), (.095, -.035, .0065, .07)): m.box('line', *T(u, v), z + .003, w, d, .004, a)
    # 记分屏：倒锥形的圆盘，从西头看台两角伸出两道桁架挑着，盘沿一圈亮
    sx = -.108; zc = z + .200; cx, cy = T(sx, 0)
    for s in (-1, 1):
        p, q = T(-.225, s * .125), T(sx - .010, s * .012); m.box('edge', *p, z, .014, .014, .185, a)
        for o, w_ in ((0, .008), (.024, .007)): m.beam('edge', (*p, z + .170 + o), (*q, zc + .004 + o * .5), w_, .007)
        for i in range(7): t = i / 7; X_, Y_ = lerp(p[0], q[0], t), lerp(p[1], q[1], t); m.box('edge', X_, Y_, lerp(z + .17, zc + .004, t), .0065, .0065, lerp(.028, .014, t), a)
    m.prism('mech', poly(14, .027, 0, cx, cy), zc - .050, zc - .010, 1.62); m.prism('rim', poly(18, .0500, 0, cx, cy), zc - .010, zc - .004); m.prism('canopy', poly(18, .0455, 0, cx, cy), zc - .004, zc + .003); m.prism('mech', poly(14, .034, 0, cx, cy), zc + .003, zc + .018, .55)
    for i in range(7):
        t0, t1 = math.radians(-165 + i * 21.4 + 2), math.radians(-165 + (i + 1) * 21.4 - 2); q = lambda t, r_, h: (cx + r_ * C_(t), cy + r_ * S_(t), h); m.add(('cy', 'cy', 'mag2', 'emb', 'cy', 'mag2', 'cy')[i], [q(t0, .0295, zc - .046), q(t1, .0295, zc - .046), q(t1, .0430, zc - .014), q(t0, .0430, zc - .014)], [(0, 1, 2, 3)])
    for su in (-1, 1):                                                                          # 四角的灯柱，只亮灯头
        for sv in (-1, 1):
            X_, Y_ = T(su * .258, sv * .196); m.box('edge', X_, Y_, z - .01, .0125, .0125, .285, a); p, q = T(su * .240, sv * .175); down(m, 'dwhite', p, q, z + .262, .022, a); m.box('mech', X_, Y_, z, .024, .024, .02, a); T2 = loc(X_, Y_, a); m.box('mech', X_, Y_, z + .268, .062, .010, .036, a)
            for i in range(4):
                for j in range(2): m.box('white', *T2(-.0225 + i * .015, -.0055), z + .272 + j * .016, .0105, .006, .0115, a)

# ---------- 感染者聚集区 ----------
def slums(m, r, P):
    """铁皮棚、露天铁楼梯、架在半空的平台，一层层乱叠；地面比旁边低，深处透出粉红"""
    c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); T = loc(c[0], c[1], A0); z = .115; m.prism('road', P, .08, z); xs = [((p[0] - c[0]) * C_(A0) + (p[1] - c[1]) * S_(A0), -(p[0] - c[0]) * S_(A0) + (p[1] - c[1]) * C_(A0)) for p in P]; U = max(abs(p[0]) for p in xs) - .012; V0, V1 = min(p[1] for p in xs) + .03, max(p[1] for p in xs) - .02
    m.box('pink2', *T(-.01, .035), z + .001, .045, .06, .002, A0); Wn = Wall(m, lambda u, e: T(u, V1 - .055 - e), .16); m.box('old1', *T(0, V1 - .04), z, .17, .03, .075, A0); Wn.quad('pink', -.055, .035, z + .003, z + .050, .002); Wn.quad('pink2', .040, .075, z + .003, z + .035, .002)
    [down(m, 'dpink', *T(u, v), .160, .018, A0) for u, v in ((-.01, .055), (.012, .01), (-.012, -.045), (.02, -.09), (-.05, -.12), (.07, -.12))]; [down(m, 'dacid', *T(u, v), zz, .014, A0) for u, v, zz in ((-.035, .088, .300), (.035, .10, .325), (.050, -.012, .275), (-.055, -.02, .255), (-.02, -.10, .235), (.09, -.055, .235))]
    def shed(u, v, zb, w, d, h, k, k2, a=0.):
        a += A0; X, Y = T(u, v); m.box(k, X, Y, zb, w, d, h, a); q = loc(X, Y, a); o = .005; m.add(k2, [(*q(-w / 2 - o, -d / 2 - o), zb + h), (*q(w / 2 + o, -d / 2 - o), zb + h), (*q(w / 2 + o, d / 2 + o), zb + h + .014), (*q(-w / 2 - o, d / 2 + o), zb + h + .014)], [(0, 1, 2, 3)]); n = max(2, int(w / .013))
        for i in range(n): u_ = -w / 2 + (i + .5) * w / n; m.add('mech', [(*q(u_ - .0022, -d / 2 - o), zb + h + .0012), (*q(u_ + .0022, -d / 2 - o), zb + h + .0012), (*q(u_ + .0022, d / 2 + o), zb + h + .0152), (*q(u_ - .0022, d / 2 + o), zb + h + .0152)], [(0, 1, 2, 3)])          # 瓦楞
        W = Wall(m, lambda t, e: q(t, -d / 2 - e), w); r.random() < .55 and W.quad(r.choice(('pink2', 'd1', 'w1', 'pink2')), -w * .3, w * .05, zb + h * .3, zb + h * .75, .002); W.rib('mech', w * .12, w * .34, zb, zb + h * .8, .003)
    def slab(u, v, zb, w, d):
        m.box('tin4', *T(u, v), zb, w, d, .006, A0); m.box('edge', *T(u, v - d / 2), zb + .001, w, .004, .006, A0)
        for i in (-1, 1):
            for j in (-1, 1): m.box('tin1', *T(u + i * (w / 2 - .005), v + j * (d / 2 - .005)), z, .0065, .0065, zb - z, A0)
    def stair(u, v, z0, z1, L, dr):
        """一跑露天铁楼梯，东西向，踏步一格格看得见"""
        n = 7
        for i in range(n): t = (i + .5) / n; m.box('edge', *T(u + dr * (t - .5) * L, v), lerp(z0, z1, t), L / n * .8, .022, .003, A0)
        for o in (-.011, .011): p, q = T(u - dr * L / 2, v + o), T(u + dr * L / 2, v + o); m.beam('mech', (*p, z0 - .004), (*q, z1 - .004), .005, .006); o < 0 and m.beam('edge', (*p, z0 + .016), (*q, z1 + .016), .004, .005)
    L = [(-.070, .115, .185, .085, .070), (.052, .125, .215, .095, .062), (-.078, .020, .160, .066, .075), (.074, .030, .175, .064, .080), (-.066, -.085, .150, .080, .062), (.066, -.080, .165, .074, .070), (-.052, .105, .262, .070, .055), (.062, .118, .285, .060, .050), (.076, .018, .245, .052, .055), (-.082, .008, .225, .052, .050)]
    for i, (u, v, zb, w, d) in enumerate(L):
        if abs(u) + w / 2 > U + .02: u = math.copysign(U + .02 - w / 2, u)
        slab(u, v, zb, w, d); shed(u + r.uniform(-.008, .008), v + .008, zb + .006, w * r.uniform(.6, .8), d * .62, r.uniform(.026, .038), r.choice(('tin1', 'tin2', 'tin3', 'old2')), r.choice(('tin2', 'tin3', 'tin4', 'tin1')), r.choice((0, 0, .08, -.10)))
    for u, v, w, d in ((-.02, -.135, .05, .035), (.045, -.145, .045, .04), (-.085, -.150, .045, .035), (.0, .070, .035, .03)): shed(u, v, z, w, d, .034, r.choice(('tin1', 'tin2')), r.choice(('tin3', 'tin4')))
    for q in ((-.020, .078, .125, .190, .070, 1), (.018, .068, .190, .262, .070, -1), (-.030, -.045, .118, .160, .055, -1), (.030, -.028, .118, .178, .060, 1), (-.052, .058, .190, .230, .050, -1), (.040, .080, .225, .290, .060, 1)): stair(*q)
    for u, v, zb in ((-.052, .085, .325), (.066, .100, .350)): m.box('acid', *T(u, v), zb - .012, .020, .004, .009, A0); m.box('mech', *T(u + .012, v), zb - .04, .005, .005, .05, A0)
    for i in range(7): u = -.026 + i * .0095; m.box(('cloth1', 'cloth2', 'tin4', 'cloth2', 'cloth1', 'cloth1', 'cloth2')[i], *T(u, -.066), .183, .0075, .002, .016, A0)
    m.beam('mech', (*T(-.034, -.066), .199), (*T(.036, -.066), .199), .003, .003)

# ---------- 街和地块 ----------
def lane(a, b, w): return lambda x, y: dline((x, y), a, b) < w
def blocks():
    """城面切成七块，块之间留缝"""
    Q = clip(inset(OUT, .012), (WEST, .9), (WEST, -.9)); s = (.03 - (-.04 + 0), 0); W1, W2 = .036, .027; p = lambda x, y, dx, dy: ((x, y), (x + dx, y + dy)); u = (C_(A0), S_(A0)); v = (-S_(A0), C_(A0)); G = .013
    w = clip(clip(Q, A, B, W1), B, C, W2); e = clip(clip(Q, B, A, W1), D, B, W2); n = clip(clip(Q, C, B, W2), B, D, W2)
    l4, l5, l6, l7 = p(.04, -.052, *u), p(.045, -.090, *u), p(.385, -.6, *v), p(.24, -.470, *u); rev = lambda l: (l[1], l[0]); se = clip(e, *rev(l5), G); sl = clip(se, *l6, G)
    return dict(nw=clip(w, *l4, G), sw=clip(w, *rev(l4), G), n=n, ne=clip(e, *l5, G), se=clip(se, *rev(l6), G), mid=clip(sl, *l7, G), slum=clip(sl, *rev(l7), G)), (l4, l5, l6, l7)
def glow_line(m, r, a, b, w, ks, z=.097):
    """缝底的光：一段亮一段暗，不是一根匀的灯管"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); t = 0
    while t < 1: q = min(1, t + r.uniform(.05, .16) / L); p0, p1 = [(lerp(a[0], b[0], k), lerp(a[1], b[1], k)) for k in (t, q - .004)]; m.beam(r.choice(ks), (*p0, z), (*p1, z), w, .002); t = q
def streets(m, r, L):
    ends = {0: ((-.80, None), (.0, None)), 1: ((.08, None), (.90, None))}
    for i, (p, q) in enumerate(L[:2]): dx, dy = q[0] - p[0], q[1] - p[1]; f = lambda x: (x, p[1] + (x - p[0]) * dy / dx); glow_line(m, r, f(ends[i][0][0]), f(ends[i][1][0]), .024, ('gap1', 'gap1', 'gap2', 'gap2', 'gap3'))
    p, q = L[2]; v = (q[0] - p[0], q[1] - p[1]); a, b = (p[0] - v[0] * .29, p[1] - v[1] * .29), (p[0] + v[0] * .52, p[1] + v[1] * .52); glow_line(m, r, a, b, .024, ('gap1', 'gap2', 'gap2', 'gap3'))
    for i in range(7): t = (i + .5 + r.uniform(-.2, .2)) / 7; m.box('hull', lerp(a[0], b[0], t), lerp(a[1], b[1], t), ZD - .010, .036, r.choice((.016, .024, .040)), .011, A0)          # 搭在缝上的桥; p, q = L[3]; f = lambda x: (x, p[1] + (x - p[0]) * (q[1] - p[1]) / (q[0] - p[0])); glow_line(m, r, f(.12), f(.37), .024, ('gap2', 'gap3'))
    for a, b, w in ((loc(*A, A0)(0, .066), B, .076), (B, loc(*B, 0)(-.352, .768), .056), (B, loc(*B, 0)(.366, .815), .056)): m.beam('road', (a[0], a[1], .09), (b[0], b[1], .09), w, ZD - .098)
    zr = ZD - .008; W = loc(*A, A0); L_ = math.hypot(B[0] - A[0], B[1] - A[1])                   # 南北大街：路两边是店面漏出来的暖光，越往北越紫越亮，尽头发白
    v = .07
    while v < L_ - .02:
        l = r.uniform(.035, .075); t = v / L_
        for s in (-1, 1):
            if r.random() < .5: m.box(r.choices(('floor3', 'floor2', 'floor1'), (max(0, 1.1 - t * 1.3), .4 + t, max(0, t * 2.2 - 1.2)))[0], *W(s * .030, v + l / 2), zr, .009, l * .86, .0015, A0)
            down(m, r.choices(('dwarm', 'dmag', 'dcy'), (1.3 - t, .6 + t, .25))[0], *W(s * .022, v + l / 2), ZD + .050, .012, A0, (*W(s * .035, v + l / 2), ZD - .01))
        v += l
    for i in range(4):
        for j in range(22): t = j / 21; f = t * 1.12 + r.uniform(-.12, .12) - abs(i - 1.5) * .12; k = 'burst' if f > 1.02 else 'floor1' if f > .74 else 'gap1' if f > .48 else 'floor2' if f > .22 else None; k and m.box(k, *W((i - 1.5) * .0145, lerp(.70, L_ + .01, t)), zr, .0147, .0148, .001, A0)
    for i in range(5): m.box('mark', *W(-.026 + i * .013, .305), zr, .007, .026, .0018, A0)      # 斑马线
    for i in range(34):                                                                         # 车灯
        v = r.uniform(.04, L_ - .10); s = r.choice((-1, 1)); m.box('lamp' if s > 0 else 'mag2', *W(s * .010, v), zr, .0085, .010, .005, A0)
    for a, b in ((B, C), (B, D)): [down(m, r.choice(('dmag', 'dmag', 'dwarm', 'dcy')), lerp(a[0], b[0], t / 12) + (.008 if t % 2 else -.008), lerp(a[1], b[1], t / 12), ZD + .06, .015, 0, (lerp(a[0], b[0], t / 12) + (.024 if t % 2 else -.024), lerp(a[1], b[1], t / 12), ZD - .01)) for t in range(2, 12)], glow_line(m, r, (lerp(a[0], b[0], .10), lerp(a[1], b[1], .10)), b, .020, ('floor2', 'floor2', 'gap3', 'floor3', 'gap2', 'road'), zr)
def viaduct(m, r):
    """楼前横过去的高架路，照 kxstreet 前景那座：暗的，几块绿牌一块蓝牌，零星几点灯"""
    P = [(-.79, -.090), (-.44, -.052), (-.05, -.022), (.36, .008), (.62, .020), (.86, .075)]; z = ZD + .082
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / .08)); an = math.atan2(b[1] - a[1], b[0] - a[0]); m.beam('hull', (*a, z), (*b, z), .036, .012)
        for s in (-1, 1): o = (-math.sin(an) * s * .017, math.cos(an) * s * .017); m.beam('edge', (a[0] + o[0], a[1] + o[1], z + .010), (b[0] + o[0], b[1] + o[1], z + .010), .005, .010)
        for i in range(n): t = (i + .5) / n; x, y = lerp(a[0], b[0], t), lerp(a[1], b[1], t); m.box('hull', x, y, ZD - .01, .014, .020, .094, an); i % 2 and down(m, r.choice(('dmag', 'dwarm')), x + .035, y - .004, z - .004, .014, an); r.random() < .5 and m.box(r.choice(('lamp', 'lamp', 'mag2')), x + .02, y, z + .012, .009, .006, .005, an)
    for x, w, k in ((-.30, .05, 'sign'), (.075, .036, 'sign'), (.150, .036, 'sign'), (.265, .05, 'sign'), (.355, .080, 'signb')): i = next(i for i in range(5) if P[i][0] <= x <= P[i + 1][0]); t = (x - P[i][0]) / (P[i + 1][0] - P[i][0]); y = lerp(P[i][1], P[i + 1][1], t) - .021; m.box('ink', x, y, z + .001, w + .005, .004, .031); m.box(k, x, y - .003, z + .004, w, .003, .025)
def avenue(m, r, occ):
    """大街两旁：带尖塔楼的老房子一栋挨一栋，墙上挑出竖招牌，南端矮、北端高"""
    W = loc(*A, A0); L_ = math.hypot(B[0] - A[0], B[1] - A[1])
    for s in (-1, 1):
        v = .075; i = 0
        while v < L_ - .10:
            d = r.uniform(.048, .066); t = v / L_; h = lerp(.050, .105, t) * r.uniform(.8, 1.2); w = .052; x, y = W(s * (.040 + w / 2), v + d / 2)
            if s > 0 and -.505 < y < -.445 or (y > -.115 and s > 0) or (y > -.085 and s < 0): v += .03; continue
            old(m, r, x, y, w, d - .004, h, A0, i % 2 == 0, .7); occ.append((x, y, w / 2 + .006, d / 2))
            if r.random() < .78: k = r.choices(('mag', 'cy', 'shop', 'lil'), (6, 1.3, 1, 1.2))[0]; q = r.uniform(.013, .020); blade(m, *W(s * (.040 - q / 2 - .001), v + .008), ZD + .022, q, min(h * .8, r.uniform(.034, .062)), k, A0)
            if r.random() < .30: X, Y = W(s * (.040 + w / 2), v + .006); board(m, X, Y, ZD + h * .9, .036, .022, pick(r), A0)
            v += d; i += 1

# ---------- 填满 ----------
HERO = [(-.52, .205, .15, .08), (-.275, .285, .068, .065), (-.150, .115, .135, .105), (.040, .085, .10, .07), (.055, .265, .108, .05), (.245, .225, .060, .060), (.462, .070, .115, .070), (.640, .215, .083, .078)]
LOW = [(-.66, -.36, .205, .275), (-.285, -.02, .06, .415), (-.10, .155, .03, .20), (.18, .31, .173, .34), (.34, .58, .008, .24), (.55, .73, .146, .22), (-.34, -.21, .23, .42), (-.395, -.275, .078, .21)]
BOWL = (-.71, -.15, -.505, .225)                                                                # 竞技场南沿：更往南的楼不许探进碗里          # 前面不许挡的：x 从、到，墙的 y，墙上最低要露出来的 z
def cap(x, y):
    z = 1. - .42 * max(0, y - .22) if -.35 < x < .45 else max(.40, .60 - .5 * max(0, abs(x - .05) - .45))
    for a, b, yh, zl in LOW:
        if a - .03 < x < b + .03 and y < yh: z = min(z, zl + .93 * max(0, yh - y - .02) if yh - y > .35 else zl)
    a, b, yh, zl = BOWL; z = min(z, zl + .93 * (yh - y)) if a < x < b and y < yh else z
    return z
def free(x, y, w, d, occ): return not any(abs(x - a) < w / 2 + c and abs(y - b) < d / 2 + e for a, b, c, e in occ)
def fits(P, x, y, w, d, a):
    T = loc(x, y, a); return all(inside(T(i * w / 2, j * d / 2), P) for i in (-1, 1) for j in (-1, 1))
def town(m, r, P, a, occ, tall=0., size=1., lit=.4, hue=0., front=False):
    """老城：一排排屋脊南北向的房子，两排背靠背，隔一条南北向的小巷；巷子从南边看得进去"""
    P = inset(P, .006); c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); T = loc(*c, a); u = min((x - c[0]) * C_(a) + (y - c[1]) * S_(a) for x, y in P) + .001; col = 1 if front else 0
    while u < .75:
        w = r.uniform(.034, .042) * size; v = -.75 + r.uniform(0, .03); run = 0
        while v < .75:
            d = r.choice((.030, .036, .042, .052)) * size; x, y = T(u + w / 2, v + d / 2); v += d + .0025; run += d
            if run > .17: v += .020; run = 0
            if not fits(P, x, y, w, d, a) or not free(x, y, w, d, occ): continue
            g = .5 + .25 * (S_(x * 9 + y * 4) + S_(y * 12 - x * 6 + 1)); z1 = cap(x, y)
            if r.random() < tall * (.3 + 1.4 * g): h = min(r.uniform(.10, .20), z1 - ZD); s_ = r.random() < .30; tower(m, r, x, y, w * 1.02, d, ZD + h, a, None, None, 1, .10, mast=.12); s_ and board(m, x, y - d * .3, ZD + h, w * 1.05, .026, pick(r), a)
            else: old(m, r, x, y, w, d, r.uniform(.026, .046) + .024 * g, a, r.random() < .10, lit, flip=r.random() < .10)
        if col % 2: 
            v = -.75                                                                            # 巷子里的灯：一段一段，暖的多，靠大街的带紫
            while v < .75:
                l = r.uniform(.03, .10); x, y = T(u + w + .012, v + l / 2); v += l + .01
                if fits(P, x, y, .012, l, a) and free(x, y, .01, l, occ) and r.random() < .72: (r.random() < .35 and m.box(r.choices(('floor3', 'floor2', 'gap3'), (4, 1.6 + hue, 2))[0], x, y, ZD + .0005, .009, l, .0012, a), down(m, r.choices(('dwarm', 'dmag', 'dcy'), (3.2, .9 + hue, .5))[0], x, y, ZD + .046, .012, a), r.random() < .3 and m.box('lamp', x + .004, y + .015, ZD, .0065, .0065, .012, a))
            u += .024
        u += w + .002; col += 1
def skyline(m, r, P, a, occ, zone, dens=.9, pitch=(.092, .098)):
    """高楼中楼：沿街排，留缝，高低错开；越靠城心越高"""
    P = inset(P, .010); c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); T = loc(*c, a); L = []
    for j in range(-10, 11):
        for i in range(-10, 11): u = i * pitch[0] + (pitch[0] * .5 if j % 2 else 0) + r.uniform(-.008, .008); v = j * pitch[1] + r.uniform(-.008, .008); L.append((u, v, r.random(), r.random(), r.random()))
    for u, v, q0, q1, q2 in L:
        x, y = T(u, v); w = lerp(.052, .082, q0); d = w * lerp(.8, 1.15, q1)
        if not fits(P, x, y, w, d, a) or not free(x, y, w + .014, d + .014, occ) or r.random() > dens: continue
        g = math.exp(-((x - .03) / .40) ** 2 - ((y - .36) / .30) ** 2); z1 = min(cap(x, y), ZD + .09 + zone * g * lerp(.35, 1.0, q2 ** 1.3) + .07 * q1); z1 = max(z1, ZD + .06); H = z1 - ZD; n = 1 + round(H * 6)
        st = [(1, .62), (.78, .86), (.52, 1)] if q2 > .80 and H > .2 else [(1, .88), (.62, 1)] if q2 < .22 and H > .18 else None; s = None
        if r.random() < (.52 if H > .12 else .20): k = pick(r); sw = r.uniform(.45, .80); sh = r.uniform(.028, .055) * (1.7 if k in ('magv', 'cyv', 'zig', 'half') else 1); zt = ZD + H * (st[0][1] if st else 1) - .014; sh = min(sh, H * .5); o = r.uniform(-1, 1) * (1 - sw); s = (k, o - sw, o + sw, zt - sh - r.random() * H * .3, 0); s = (*s[:4], s[3] + sh)
        tower(m, r, x, y, w, d, z1, a, None, None, n, r.uniform(.03, .09), st, s)
        if not st and r.random() < .34: q = loc(x, y, a); hh = r.uniform(.03, .055); W_, D_ = w / 2 - .002, d / 2 - .002; m.add('mech', [(*q(-W_, -D_), z1), (*q(W_, -D_), z1), (*q(W_, D_), z1), (*q(-W_, D_), z1), (*q(-W_, -D_), z1 + hh), (*q(-W_, D_), z1 + hh)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)]); m.beam('edge', (*q(-W_, -D_), z1 + hh - .003), (*q(-W_, D_), z1 + hh - .003), .007, .008); m.beam('edge', (*q(-W_, -D_), z1 + hh - .004), (*q(W_, -D_), z1 - .002), .006, .008)
        occ.append((x, y, w / 2, d / 2))
        if r.random() < .22: k = r.choices(('mag', 'cy', 'lil'), (5, 2.5, 1))[0]; h = r.uniform(.04, .07); blade(m, *loc(x, y, a)(w / 2 + .010, -d / 2 + .004), ZD + .04 + r.random() * H * .3, .014, min(h, H * .5), k, a)

def build(m):
    BEAT[:] = [0, 0, 0]; r = random.Random(1097); B_, L = blocks(); occ = [*HERO, (AX, AY, .285, .215)]; chassis(m, r, L); piers(m, r); docks(m, r)
    for k, P in B_.items():
        if k == 'slum': continue
        m.prism('deck', P, .06, ZD); I = inset(P, .008)
        if len(I) == len(P): [m.prism('curb', [P[i], P[(i + 1) % len(P)], I[(i + 1) % len(P)], I[i]], ZD - .004, ZD + .003) for i in range(len(P))]
    streets(m, r, L); slant(m, r); glass(m, r); arc(m, r); blaze(m, r); spire(m, r); column(m, r); wide(m, r); stepped(m, r); arena(m, r); slums(m, r, B_['slum']); viaduct(m, r); avenue(m, r, occ)
    occ += [(x, lerp(-.09, .075, (x + .79) / 1.65), .05, .034) for x in [-.78 + i * .05 for i in range(34)]]
    for x, y, w, d, h in ((-.062, -.165, .070, .062, .105), (.170, -.190, .066, .062, .100), (.545, -.215, .072, .064, .095), (.300, -.300, .062, .058, .085), (-.045, -.480, .062, .058, .075), (.500, -.560, .066, .060, .085), (-.330, -.640, .064, .058, .070), (.690, -.360, .062, .060, .080), (.345, .070, .060, .056, .085), (-.690, .080, .062, .060, .080)): gothic(m, r, x, y, w, d, h); occ.append((x, y, w / 2 + .006, d / 2 + .006))
    for i, y in enumerate((-.375, -.315, -.215, -.150, .02, .075, .135, .26, .315, .37, .50)): x = -.768; w, d, h = .046, r.uniform(.040, .052), r.uniform(.022, .038); m.box(r.choice(('hull', 'tin2', 'tin3')), x, y, ZD, w, d, h); m.box('edge', x, y, ZD + h, w + .004, .006, .004); m.box('mech', x - .008, y + .01, ZD + h, .014, .014, .010); r.random() < .5 and m.box('d1', x, y - d / 2 - .001, ZD + h * .3, .02, .002, h * .4)          # 对接边后面的货栈
    board(m, -.335, .085, ZD + .010, .092, .050, 'grey'); occ.append((-.335, .085, .055, .014))
    # 点名放的几座：G07 街尽头的一对（圆顶高楼、挂红蓝竖屏的方楼），远处的圆筒楼，把天际线撑起来
    tower(m, r, -.055, .430, .092, .090, .900, 0, 'band', 'body', 7, .10, [(1, .93), (.7, 1)], ('half', -.7, .7, .70, .80), mast=1); occ.append((-.055, .43, .05, .05))
    tower(m, r, .118, .395, .098, .088, .800, 0, 'fin', 'deep', 6, .08, None, ('half', -.62, .62, .545, .745)); occ.append((.118, .395, .055, .05))
    cylinder(m, r, .355, .470, .058, .760); occ.append((.355, .47, .062, .062)); cylinder(m, r, -.175, .565, .054, .690); occ.append((-.175, .565, .06, .06))
    tower(m, r, .235, .420, .078, .080, .640, 0, 'grid', 'body', 5, .06, None, ('magv', -.5, .1, .50, .62)); occ.append((.235, .42, .045, .045))
    tower(m, r, -.400, .420, .100, .085, .660, .06, 'fin', 'body', 5, .06, [(1, .8), (.7, 1)], ('zig', -.6, .5, .42, .56)); occ.append((-.40, .42, .055, .05))
    skyline(m, r, B_['n'], 0, occ, .62); skyline(m, r, B_['nw'], .07, occ, .46); skyline(m, r, B_['ne'], -.08, occ, .52, .95)
    town(m, r, B_['sw'], A0, occ, .12, hue=1); town(m, r, B_['mid'], A0, occ, .42, 1.05, hue=2); town(m, r, B_['se'], A0, occ, .30, 1.05, hue=1, front=True); town(m, r, B_['ne'], -.08, occ, .2, .95); town(m, r, B_['nw'], .07, occ, .2, .95)

if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); n = sum(len(f) for _, f in m.d.values()); zs = max(v[2] for V, _ in m.d.values() for v in V); xs = [v[0] for V, _ in m.d.values() for v in V]; ys = [v[1] for V, _ in m.d.values() for v in V]; print(n, '面', round(time.time() - t, 2), '秒 最高', round(zs, 3), 'X', round(min(xs), 3), round(max(xs), 3), 'Y', round(min(ys), 3), round(max(ys), 3)); print('缺材质', set(m.d) - set(MAT), '没用到', set(MAT) - set(m.d))

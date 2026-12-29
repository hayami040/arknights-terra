"""御机：南院行在御机大社，东国主城。没有官方俯瞰图，照几张街景合成：一块边缘平直的移动城板；中心大社（弧线屋面加白砂空地）；仁田街正对镜头，两道黑钢三角桁架、橙红楼阁；街东一簇高楼；
北边和两翼是黑瓦木屋的旧街；西南角锻冶町（没封顶的新楼和塔吊）；板脚下一圈城下町。
官方图：Avg_bg_64_g1_jindastreet_d（仁田街）、g5_kajistreet_d（旧街）、g13_rooftop 和 Avg_64_i04（楼顶）、g7_jinja_indoor（屋面）、g3_jindaalley（后巷小神社）。"""
from citykit import *
MAT = {'board': ('#6f6a64', .55, 0), 'hull': ('#34393b', .7, 0), 'hull2': ('#454b4c', .7, 0), 'under': ('#101314', .95, 0), 'track': ('#1d2122', .8, 0), 'wheel': ('#33393a', .7, 0), 'edge': ('#b4b0a7', .6, 0),
       'stone': ('#bcb1aa', .45, 0), 'lane': ('#bdb3aa', .45, .02), 'asph': ('#cfc6bb', .30, .03), 'white': ('#dcd8cf', .65, 0), 'teal': ('#4f7a66', .7, 0), 'leaf': ('#66743f', .95, 0), 'rock': ('#6c6a60', .85, 0), 'pud': ('#8a9ba0', .08, .03), 'line': ('#e6e1d8', .6, 0), 'mud': ('#6f6558', .85, 0), 'mud2': ('#5a5147', .8, 0), 'sand': ('#dad6ce', .85, .02), 'sand2': ('#b9b2a7', .9, 0),
       'steel': ('#26282a', .45, 0), 'steelk': ('#0d0e0f', .98, 0), 'steel2': ('#3b3e40', .45, 0), 'steel3': ('#5d554e', .55, 0), 'cream': ('#c6bab0', .7, 0), 'cream2': ('#a89d93', .75, 0), 'brown': ('#705646', .75, 0), 'brown2': ('#57453a', .8, 0), 'grey': ('#8b8983', .75, 0), 'slat': ('#2a2524', .7, 0), 'slat2': ('#4a3f39', .7, 0),
       'glass': ('#1f2629', .25, 0), 'glass2': ('#4d5a5e', .2, 0), 'rail': ('#55534f', .7, 0), 'rim': ('#d2cac0', .6, 0), 'roofg': ('#7d7871', .5, 0), 'roofg2': ('#5c5954', .5, 0), 'ac': ('#aaa69d', .6, 0), 'tank': ('#9c958a', .55, 0), 'ant': ('#c9c4b8', .5, 0),
       'tile': ('#2c2d2d', .42, 0), 'tile2': ('#3b3d3c', .40, 0), 'tile3': ('#5d5f5b', .38, 0), 'ridge': ('#5a5c58', .4, 0), 'tilew': ('#4b443c', .45, 0), 'tileg': ('#3f4636', .5, 0), 'wood': ('#4d4038', .8, 0), 'woodk': ('#332b26', .85, 0), 'woodl': ('#7a6856', .8, 0), 'plas': ('#a59a8d', .8, 0), 'ochre': ('#8a4a1e', .8, 0),
       'shr': ('#8f8a82', .40, 0), 'shr2': ('#6d6b66', .42, 0), 'eave': ('#dcd6cc', .5, .02), 'rope': ('#b79d68', .8, 0),
       'pav': ('#4f1a13', .8, .02), 'pavd': ('#2c0f0d', .9, .02), 'pavr': ('#5c2118', .96, .015), 'pavl': ('#742c1f', .96, .02), 'pave': ('#c58a62', .6, .08), 'crane': ('#6f3322', .7, .03), 'conc': ('#a8a298', .8, 0), 'scaf': ('#6e675a', .65, 0),
       'sgo': ('#bf5517', .6, .30), 'sgw': ('#e4dfd4', .6, .32), 'sgy': ('#d19a2e', .6, .24), 'sgb': ('#3f5f96', .6, .40), 'sgg': ('#68d743', .6, .24), 'sgr': ('#a32a26', .6, .22), 'sgk': ('#7c8f63', .7, .10),
       'cyp': ('#2f3520', .95, 0), 'cyp2': ('#4c5222', .95, 0), 'glow': ('#fff0d6', .7, 1.35), 'glowd': ('#ecd2a8', .7, .7)}
BOARD = [(-.60, -.80), (.52, -.80), (.96, -.34), (.96, .52), (.74, .72), (-.70, .72), (-.94, .50), (-.94, -.46)]
Z = .08                                                                                            # 板顶
rad = math.radians

class F:
    """一栋房子自己的坐标：X 顺着正面，-Y 朝观众；a 是转多少弧度"""
    def __init__(s, m, x, y, a=0): s.m, s.x, s.y, s.a, s.c, s.s = m, x, y, a, math.cos(a), math.sin(a)
    def p(s, X, Y): return s.x + s.c * X - s.s * Y, s.y + s.s * X + s.c * Y
    def t(s, X, Y, z): return s.x + s.c * X - s.s * Y, s.y + s.s * X + s.c * Y, z
    def box(s, k, X, Y, z, w, d, h, t=1.0, a=0): s.m.box(k, *s.p(X, Y), z, w, d, h, s.a + a, t)
    def pts(s, k, P, fs): s.m.add(k, [s.t(*q) for q in P], fs)
    def sw(s, k, X, Y, z, w, h): s.pts(k, [(X - w / 2, Y, z), (X + w / 2, Y, z), (X + w / 2, Y, z + h), (X - w / 2, Y, z + h)], [(0, 1, 2, 3)])          # 朝南的一块
    def ew(s, k, X, Y, z, w, h): s.pts(k, [(X, Y - w / 2, z), (X, Y + w / 2, z), (X, Y + w / 2, z + h), (X, Y - w / 2, z + h)], [(0, 1, 2, 3)])          # 朝东
    def ww(s, k, X, Y, z, w, h): s.pts(k, [(X, Y + w / 2, z), (X, Y - w / 2, z), (X, Y - w / 2, z + h), (X, Y + w / 2, z + h)], [(0, 1, 2, 3)])          # 朝西
    def beam(s, k, p, q, w, h): s.m.beam(k, s.t(*p), s.t(*q), w, h)
    def sub(s, X, Y, a=0): return F(s.m, *s.p(X, Y), s.a + a)

def gab(f, X, Y, z, w, d, rh, k, wk, a=0, o=0, over=.006, th=.0045, ridge='ridge', ribs=0):
    """两坡顶：屋脊顺 X，o 是屋脊往南偏多少；两片有厚度的瓦面、山墙、一条屋脊"""
    g = f.sub(X, Y, a); W, D = w / 2 + over, d / 2 + over; e = z - rh * over / (d / 2); r = -o * d; R = z + rh
    for s in (-1, 1):
        A = [(-W, s * D, e), (W, s * D, e), (W, r, R), (-W, r, R)]; B = [(x, y, q + th) for x, y, q in A]; Q = [(0, 1, 5, 4), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)]; g.pts(k, A + B, Q if s < 0 else [q[::-1] for q in Q])
        for i in range(ribs): x = -W + (i + .5) * 2 * W / ribs; g.pts('tile3' if k != 'tile3' else 'ridge', [(x - .0014, s * D, e + th), (x + .0014, s * D, e + th), (x + .0014, r, R + th), (x - .0014, r, R + th), (x, s * D, e + th + .002), (x, r, R + th + .002)], [(0, 4, 5, 3), (4, 1, 2, 5)] if s < 0 else [(3, 5, 4, 0), (5, 2, 1, 4)])
    for s in (-1, 1): x = s * w / 2; T = [(x, -d / 2, z), (x, d / 2, z), (x, r, R)]; g.pts(wk, T, [(0, 1, 2) if s > 0 else (2, 1, 0)])
    if ridge: g.box(ridge, 0, r, R + th * .4, 2 * W, .0055, .0050)

# ── 旧街的两层黑瓦木屋 ───────────────────────────
TILES = ('tile', 'tile', 'tile2', 'tile2', 'tile3', 'tile3', 'tilew', 'tileg')
def machiya(m, r, x, y, w, d, a=0, z=Z, fl=2, lit=.12, low=1.0, ribs=True):
    """木屋：底层、一圈披檐、缩进去的二层、两坡瓦顶。w 顺屋脊"""
    f = F(m, x, y, a); k = r.choice(TILES); wk = r.choice(('wood', 'wood', 'woodk', 'slat2')); h1 = .020 * low; D2 = d * (.74 if fl > 1 else 1); f.box(wk, 0, 0, z - .01, w, d, h1 + .01); top = z + h1
    if fl > 1:
        for s in (-1, 1): f.pts(k, [(-w / 2 - .002, s * (d / 2 + .006), top - .003), (w / 2 + .002, s * (d / 2 + .006), top - .003), (w / 2 + .002, s * D2 / 2, top + .006), (-w / 2 - .002, s * D2 / 2, top + .006), (-w / 2 - .002, s * (d / 2 + .006), top - .006), (w / 2 + .002, s * (d / 2 + .006), top - .006)], [(0, 1, 2, 3), (4, 5, 1, 0)] if s < 0 else [(3, 2, 1, 0), (0, 1, 5, 4)])
        h2 = .0175 * low * (fl - 1); f.box(r.choice((wk, 'plas', 'wood', wk)), 0, 0, top, w, D2, h2); top += h2
    gab(f, 0, 0, top, w, D2, D2 * .40, k, 'plas' if r.random() < .3 else 'ochre' if r.random() < .06 else 'woodl', 0, .10, ribs=int(w / .0125) if ribs else 0)
    if ribs and w > .046 and r.random() < .30:                                                     # 朝街伸出一截，山墙对着街，屋顶成丁字
        X = r.choice((-.27, .27, .22)) * w; ww = min(.030, w * .44); L = d * .60 + .006; rh = min(ww * .42, D2 * .40 - .001); f.box(wk, X, -d / 2 + L / 2 - .010, z, ww - .004, L, top - z); gab(f, X, -d / 2 + L / 2 - .010, top, L, ww, rh, k, r.choice(('plas', 'plas', 'woodl')), math.pi / 2, 0, over=.004, ribs=4); f.sw(r.choice(('slat', 'slat', 'glow')), X, -d / 2 - .0115, top - .010, ww * .4, .008)
    elif ribs and w > .058 and r.random() < .35: X = r.uniform(-.2, .2) * w; f.box('woodk', X, -d * .06, top + D2 * .30, w * .26, D2 * .20, D2 * .10 + .008); gab(f, X, -d * .06, top + D2 * .40 + .007, w * .28, D2 * .24, .006, k, 'woodl', 0, .1, over=.004)
    n = max(2, int(w / .015)); q = w / n                                                             # 正面：竖木条、格窗、一两扇亮的
    for i in range(n):
        c = -w / 2 + (i + .5) * q; f.sw('glow' if fl == 1 and r.random() < lit * .7 else r.choice(('plas', 'woodl', 'slat', 'slat')), c, -d / 2 - .0006, z + .003, q * .62, h1 * .62)
        if fl > 1: f.sw('glow' if r.random() < lit else r.choice(('slat', 'slat', 'glass2')), c, -D2 / 2 - .0006, top - .0115 * low, q * .60, .0075 * low)
    for s, fn in ((1, f.ew), (-1, f.ww)): fn(r.choice(('slat', 'plas')), s * (w / 2 + .0006), 0, top - .012 * low, D2 * .4, .008 * low)
def bush(m, r, x, y, s, z=Z):
    """一团矮树：几个大小不一的扁团"""
    for i in range(3): a = r.uniform(0, 6.28); q = s * r.uniform(.62, 1); u, v = x + s * .5 * math.cos(a) * (i > 0), y + s * .5 * math.sin(a) * (i > 0); P = [(u + q * r.uniform(.8, 1.15) * math.cos(t), v + q * r.uniform(.8, 1.15) * math.sin(t)) for t in [j * .898 for j in range(7)]]; k = r.choice(('cyp', 'cyp2', 'leaf')); m.prism(k, [(u + (b - u) * .7, v + (c - v) * .7) for b, c in P], z, z + q * .5, 1.4); m.prism(k, P, z + q * .5, z + q * r.uniform(1.2, 1.7), .45)
def kura(m, r, x, y, w, d, a, h=.036):
    """白墙黑瓦的仓房"""
    f = F(m, x, y, a); f.box('white', 0, 0, Z - .01, w, d, h + .01); f.box('slat', 0, 0, Z - .01, w + .002, d + .002, .010 + h * .28); gab(f, 0, 0, Z + h, w, d, d * .42, r.choice(('tile', 'tile2')), 'white', 0, .08, ribs=int(w / .012)); f.sw('slat', 0, -d / 2 - .0012, Z + h * .52, .008, .008)
def block(m, r, fr, x0, x1, y0, y1, turn=0, d=.042, gap=.004, fl=2, low=1.0, miss=.10, hold=()):
    """一块街坊：一排排紧挨着的木屋，偶尔夹一栋山墙朝街的、一座白墙仓房、一小块院子。turn=0 屋脊东西，1 屋脊南北；fr 是这一片的坐标架"""
    L, D = (y1 - y0, x1 - x0) if turn else (x1 - x0, y1 - y0); n = max(1, round(D / (d + .008))); dd = D / n - .008
    for j in range(n):
        v = -D / 2 + (j + .5) * D / n; u = -L / 2
        while u < L / 2 - .028:
            q = r.random(); alt = q < .24 and dd > .034; w = min(r.uniform(.034, .046) if alt else r.uniform(.042, .086), L / 2 - u); w = L / 2 - u if L / 2 - u - w < .032 else w; c = u + w / 2; u += w + gap + (r.choice((.008, .014, .022)) if r.random() < .22 else 0); o = r.uniform(-.0065, .0065)
            X, Y = (x0 + x1) / 2 + (v + o if turn else c), (y0 + y1) / 2 + (c if turn else v + o); x, y = fr.p(X, Y); a = fr.a + (math.pi / 2 if turn else 0)
            if not inside((x, y), INNER): continue
            if q > 1 - miss: [bush(m, r, x + r.uniform(-.3, .3) * w * math.cos(a), y + r.uniform(-.3, .3) * w * math.sin(a), r.uniform(.009, .014)) for _ in range(2 + (w > .06))]; continue
            if q > .93 - miss and low > .9: kura(m, r, x, y, w * .86, dd * .86, a); continue
            hh = low * r.choice((.70, .85, 1.0, 1.0, 1.14, 1.34 if low > .9 else 1.0)); machiya(m, r, x, y, dd * r.uniform(.98, 1.06) if alt and w < dd * 1.25 else w - .002, w - .002 if alt and w < dd * 1.25 else dd * r.uniform(.74, 1.02), a + (math.pi / 2 if alt and w < dd * 1.25 else 0), fl=1 if r.random() < .16 else fl, low=hh)
def pole(m, r, x, y, a=0, h=.085):
    f = F(m, x, y, a); f.box('woodl', 0, 0, Z, .006, .006, h); f.box('woodl', 0, 0, Z + h * .90, .034, .005, .0045); f.box('woodl', 0, 0, Z + h * .74, .026, .005, .0045); f.box('ac', .006, 0, Z + h * .58, .007, .007, .011)

# ── 高楼 ─────────────────────────────────────────
def zigzag(f, X, Y, z, h, w=.020, s=.021):
    """贴在外墙上的铁楼梯：一层一折"""
    n = int(h / s)
    for j in range(n):
        a, b = (-w / 2, w / 2) if j % 2 else (w / 2, -w / 2); zz = z + j * s; f.pts('ac', [(X + a, Y - .0085, zz), (X + a, Y - .0085, zz + .0046), (X + b, Y - .0085, zz + s + .0046), (X + b, Y - .0085, zz + s)], [(0, 3, 2, 1) if a < b else (0, 1, 2, 3)]); f.box('grey', X, Y - .0045, zz + s - .002, w + .006, .009, .0030)
    for e in (-1, 1): f.box('steel2', X + e * (w / 2 + .002), Y - .0085, z, .0036, .0036, n * s + .010)
def dress(f, w, d, h, r, z=Z):
    """给中高的楼添零碎：外挂铁楼梯、二层的横招牌、墙角的竖招牌"""
    if h > .10 and r.random() < .42: zigzag(f, r.choice((-1, 1)) * (w / 2 - .013), -d / 2 - .002, z, h * r.uniform(.75, .98))
    if r.random() < .38: k = r.choice(('sgo', 'sgw', 'sgo', 'sgb', 'teal', 'sgy')); f.box('steel', 0, -d / 2 - .004, z + .021, w * .80, .005, .0115); f.sw(k, 0, -d / 2 - .0072, z + .0225, w * .76, .0088); [f.sw('sgw' if k != 'sgw' else 'slat', (i - 1.5) * w * .13, -d / 2 - .0076, z + .0245, w * .075, .0048) for i in range(4)]
    if h > .09 and r.random() < .30: X = r.choice((-1, 1)) * (w / 2 + .007); L = min(h * .5, r.uniform(.040, .075)); blade(f.m, *f.p(X, -d / 2 + .010), z + h - L - .010, .0135, L, r.choice(('sgo', 'sgo', 'sgo', 'sgw', 'sgy', 'sgb')), None, f.a)
def top(f, w, d, z, r, big=False, rim='rim', bare=False):
    """平顶：女儿墙一圈亮边、楼梯间、水箱、空调、天线"""
    t = .0058; f.box(r.choice(('roofg', 'roofg', 'roofg2')), 0, 0, z, w - .004, d - .004, .0012)
    for a, b, c, e in ((0, -d / 2 + t / 2, w, t), (0, d / 2 - t / 2, w, t), (-w / 2 + t / 2, 0, t, d - 2 * t), (w / 2 - t / 2, 0, t, d - 2 * t)): f.box(rim, a, b, z, c, e, .0065)
    if r.random() < .5: u, v = r.uniform(-.2, .2) * w, r.uniform(-.2, .2) * d; f.pts('pud', [(u + w * .17 * r.uniform(.6, 1.2) * math.cos(i * .785), v + d * .13 * r.uniform(.6, 1.2) * math.sin(i * .785), z + .0016) for i in range(8)], [tuple(range(8))])          # 雨后楼顶的积水
    if bare or min(w, d) < .034: return
    Q = [(i * w * .23, j * d * .22) for i in (-1, 1) for j in (-1, 1)]; r.shuffle(Q); (a, b), q2, q3, q4 = Q; pw, pd, ph = w * .36, d * .34, r.uniform(.016, .026)
    f.box(r.choice(('cream2', 'grey', 'brown')), a, b, z, pw, pd, ph); f.box(rim, a, b, z + ph, pw + .004, pd + .004, .0032); f.sw('slat', a + pw * .15, b - pd / 2 - .0006, z + .002, .006, .011)
    x, y = f.p(*q2)
    if r.random() < .75:                                                                            # 圆水箱，架在四条短腿上
        R = min(.0125, w * .16); f.box('steel2', *q2, z, R * 1.5, R * 1.5, .006); f.m.prism('tank', poly(8, R, .39, x, y), z + .006, z + .006 + R * 1.5); f.m.prism(rim, poly(8, R * 1.06, .39, x, y), z + .006 + R * 1.5, z + .009 + R * 1.5, .5)
    else: f.box('tank', *q2, z, w * .26, d * .2, .012)
    for i in range(3): f.box('ac', q3[0] + (i - 1) * .0105, q3[1], z, .0078, .009, .0065)
    if big or r.random() < .30: mast(f, *q4, z, r.uniform(.05, .085) * (1.15 if big else .8))
def mast(f, X, Y, z, h):
    """通讯天线：细杆、横撑，上半截挂三片长条板（照 Avg_64_i04）"""
    f.box('steel2', X, Y, z, .0052, .0052, h); f.box('steel2', X, Y, z + h * .42, .022, .004, .0035); f.box('steel2', X, Y, z + h * .66, .022, .004, .0035)
    for i, e in ((-1, 0), (1, .006), (0, -.004)): f.box('ant', X + i * .0095, Y - .003, z + h * .36 + e, .0062, .0045, h * .40)
def lit(r, p): return 'glow' if r.random() < p * .7 else 'glowd' if r.random() < p * .4 else None
def balc(f, w, d, h, r, k='cream', p=.10, z=Z, bare=False):
    """一层层阳台：浅色的框和楼板，中间凹进去的暗窗，下半截是栏杆（照街西第二栋）"""
    f.box('glass', 0, 0, z, w - .010, d - .010, h); n = max(3, int(h / .0215)); s = h / n; e = .009; c = [-w / 2 + e / 2, w / 2 - e / 2] + ([r.choice((-.12, .1, 0)) * w] if w > .056 else [])
    for i in c: f.box(k, i, 0, z, e if abs(i) > w * .3 else .007, d + .001, h)
    for j in range(n):
        zz = z + j * s; f.box(k, 0, 0, zz, w, d, s * .36); f.sw('rail', 0, -d / 2 + .0012, zz + s * .36, w - .012, s * .24); f.ew('rail', w / 2 - .0012, 0, zz + s * .36, d - .012, s * .24); f.ww('rail', -w / 2 + .0012, 0, zz + s * .36, d - .012, s * .24); m = max(2, int(w / .016))
        for i in range(m):
            q = lit(r, p)
            if q: f.sw(q, -w / 2 + e + (i + .5) * (w - 2 * e) / m, -d / 2 + .0040, zz + s * .60, (w - 2 * e) / m * .72, s * .36)
    f.box(k, 0, 0, z + h, w + .004, d + .004, .008); top(f, w + .004, d + .004, z + h + .008, r, bare=bare)
def office(f, w, d, h, r, k='cream', p=.10, z=Z, bare=False):
    """横向长条窗的写字楼，一侧一道竖的楼梯间"""
    f.box(k, 0, 0, z, w, d, h); n = max(3, int(h / .0200)); s = h / n; sd = r.choice((-1, 1)); m = max(3, int(w * .72 / .0125)); W = w * .72; c = -sd * w * .09
    for j in range(n):
        zz = z + j * s + s * .34
        for i in range(m): f.sw(lit(r, p) or ('glass2' if r.random() < .22 else 'glass'), c - W / 2 + (i + .5) * W / m, -d / 2 - .0008, zz, W / m * .86, s * .48)
        f.ew('glass', w / 2 + .0008, 0, zz, d * .8, s * .46); f.ww('glass', -w / 2 - .0008, 0, zz, d * .8, s * .46)
        if j % 3 == 2: f.box('teal' if k == 'white' else 'rim', 0, 0, zz + s * .54, w + .004, d + .004, .0028)
    x = sd * w * .385; f.box('cream2' if k != 'cream2' else 'brown', x, -d * .06, z, w * .21, d * 1.0, h + .014); [f.sw('glass', x, -d * .56 - .0008, z + (j + .5) * s, .0052, .0065) for j in range(n)]; top(f, w, d, z + h, r, bare=bare)
def apt(f, w, d, h, r, k='brown', p=.12, z=Z, bare=False):
    """竖墙垛夹着小窗的公寓，外墙挂空调和管子"""
    f.box(k, 0, 0, z, w, d, h); n = max(3, int(h / .0195)); s = h / n; m = max(2, round(w / .0175)); q = w / m; kk = {'brown': 'brown2', 'cream': 'cream2', 'grey': 'cream2', 'cream2': 'cream', 'brown2': 'brown'}.get(k, 'grey')
    for i in range(m + 1): f.box(kk, -w / 2 + i * q, -d / 2 - .0015, z, .0055, .005, h + .004)
    for i in range(max(2, round(d / .0175)) + 1): [f.box(kk, e * w / 2, -d / 2 + i * d / max(2, round(d / .0175)), z, .005, .0055, h + .004) for e in (-1, 1)]
    for j in range(n):
        for i in range(m):
            X = -w / 2 + (i + .5) * q; f.sw(lit(r, p) or r.choice(('glass', 'glass', 'glass', 'glass2')), X, -d / 2 - .0008, z + (j + .36) * s, q * .52, s * .50)
            if r.random() < .16: f.box('ac', X, -d / 2 - .003, z + (j + .05) * s, .0068, .0055, .0050)
        f.ew('glass', w / 2 + .0008, 0, z + (j + .36) * s, d * .7, s * .42); f.ww('glass', -w / 2 - .0008, 0, z + (j + .36) * s, d * .7, s * .42)
    if r.random() < .6: f.box('ac', w * r.choice((-.5, .5)), -d * .36, z, .0052, .0052, h * .94)
    f.box(kk, 0, 0, z + h, w + .006, d + .006, .006); top(f, w + .004, d + .004, z + h + .006, r, bare=bare)
def slats(f, w, d, h, r, p=.05, z=Z, bare=False):
    """近黑的竖木条墙，窄长窗（照街西第一栋）"""
    f.box('slat', 0, 0, z, w, d, h); n = max(4, round(w / .0120)); q = w / n; op = [r.random() < .55 for _ in range(n)]; B = max(1, round(h / .075)); s = h / B
    for i in range(n + 1): f.box('slat2', -w / 2 + i * q, -d / 2 - .0018, z + .024, .0046, .0050, h - .024)
    for i in range(round(d / .013) + 1): [f.box('slat2', e * w / 2, -d / 2 + i * .013, z + .024, .005, .0046, h - .024) for e in (-1, 1)]
    for b in range(B):
        f.box('brown', 0, 0, z + b * s + .024, w + .009, d + .009, .0055)
        for i in range(n):
            if op[i]: f.sw(lit(r, p) or r.choice(('glass2', 'glass', 'glass')), -w / 2 + (i + .5) * q, -d / 2 - .0008, z + b * s + .036, q * .55, s * .62)
    for i in range(3): f.sw('glowd' if r.random() < .4 else 'glass', (i - 1) * w * .3, -d / 2 - .0008, z + .004, w * .2, .015)
    f.box('slat2', 0, 0, z + h, w + .008, d + .008, .006); top(f, w + .008, d + .008, z + h + .006, r, bare=bare)
MOSA = ('........', '.rr.....', '.gr...w.', '.gw..ww.', '..w..yw.', 'oowggyy.', 'oowgggy.', '........')
def mesh(f, w, d, h, r, z=Z):
    """铁网墙上拼着彩色方块的楼（照街西第三栋）"""
    f.box('slat', 0, 0, z, w, d, h); K = dict(r='sgr', g='sgk', w='sgw', y='sgy', o='sgo'); q = w * .94 / 8; [f.sw(K[c], -w * .47 + (i + .5) * q, -d / 2 - .0014, z + h * .96 - (j + 1) * q, q * .90, q * .86) for j, row in enumerate(MOSA) for i, c in enumerate(row) if c != '.']
    for i in range(9): f.box('slat2', -w * .47 + i * q, -d / 2, z + .03, .0022, .002, h - .032)
    for j in range(int(h / .0125)): [f.sw('rim', e * w * .485, -d / 2 - .0012, z + .006 + j * .0125, .0055, .0055) for e in (-1, 1)]
    f.sw('glass', w * .1, -d / 2 - .001, z, w * .5, .024); f.box('steel2', 0, 0, z + h, w + .006, d + .006, .005); top(f, w + .004, d + .004, z + h + .005, r)
def shop(f, w, d, h, r, z=Z):
    """临街的矮店：黑木墙、一层层往外挑的暗檐、顶上晒台和空调（照街东那排）"""
    f.box('slat', 0, 0, z, w, d, h); n = max(1, round(h / .030)); s = h / n
    for j in range(n):
        zz = z + (j + 1) * s - .004
        for e in (-1, 1): f.pts('tile2', [(e * (w / 2 + .013), -d / 2, zz - .006), (e * (w / 2 + .013), d / 2, zz - .006), (e * w / 2, d / 2, zz + .003), (e * w / 2, -d / 2, zz + .003)], [(0, 1, 2, 3) if e > 0 else (3, 2, 1, 0)])
        f.pts('tile2', [(-w / 2, -d / 2 - .011, zz - .006), (w / 2, -d / 2 - .011, zz - .006), (w / 2, -d / 2, zz + .003), (-w / 2, -d / 2, zz + .003)], [(0, 1, 2, 3)]); [f.sw(lit(r, .22) or r.choice(('glass', 'woodl', 'slat2')), (i - 1) * w * .31, -d / 2 - .0008, zz - s * .70, w * .24, s * .50) for i in range(3)]
    q = r.random()
    if q < .45: gab(f, 0, 0, z + h, w, d, .30 * min(w, d), r.choice(TILES), 'woodl', math.pi / 2 if d > w else 0, .08, ribs=5) if d <= w else gab(f, 0, 0, z + h, d, w, .30 * w, r.choice(TILES), 'woodl', math.pi / 2, 0, ribs=5)
    else: top(f, w, d, z + h, r, rim='grey', bare=q < .65); q < .65 and [f.box('ac', (i - .5) * .014, r.uniform(-.2, .2) * d, z + h, .009, .010, .008) for i in range(2)]
TYPES = dict(balc=balc, office=office, apt=apt)
def tower(m, r, x, y, w, d, h, kind, k=None, a=0, p=.10, step=0):
    """step：顶上缩进去的一截占多高"""
    f = F(m, x, y, a)
    if kind in ('mesh', 'shop'): (mesh if kind == 'mesh' else shop)(f, w, d, h, r); return f
    def one(f, w, d, h, z, bare): slats(f, w, d, h, r, p * .5, z, bare) if kind == 'slats' else TYPES[kind](f, w, d, h, r, k or 'cream', p, z, bare)
    if step: q = h * (1 - step); one(f, w, d, q, Z, True); one(f.sub(r.choice((-1, 1)) * w * .10, d * .07), w * .74, d * .78, h * step - .008, Z + q + .008, False)
    else: one(f, w, d, h, Z, False)
    dress(f, w, d, h * (1 - step), r); return f
def blade(m, x, y, z, w, h, k, r=None, a=0):
    """挂在楼侧面、伸到街上的竖招牌：窄长一块，里面一列看不出字的浅色块"""
    f = F(m, x, y, a); f.box('steel', 0, .001, z - .002, w + .004, .006, h + .004); f.sw(k, 0, -.0032, z, w, h); f.ew(k, w / 2 + .0024, .001, z, .005, h); f.ww(k, -w / 2 - .0024, .001, z, .005, h); f.box(k, 0, .001, z + h + .002, w + .003, .005, .002); n = max(2, int(h / .0155)); c = 'sgw' if k != 'sgw' else 'sgo'
    for i in range(n): f.sw(c, 0, -.0036, z + (i + .22) * h / n, w * .46, h / n * .56)
def board_sign(f, X, Y, z, w, h, k, r):
    """大广告牌：背后有架子，画面是几块颜色，没有字"""
    for i in (-.42, -.14, .14, .42): f.box('steel2', X + i * w, Y + .006, z, .0052, .0052, h + .012)
    f.box('steel', X, Y, z + .010, w + .006, .006, h + .006); f.sw(k, X, Y - .0034, z + .013, w, h); c = 'sgw' if k != 'sgw' else 'sgo'
    f.sw(c, X - w * .24, Y - .0038, z + .013 + h * .20, w * .30, h * .60); f.sw(c, X + w * .20, Y - .0038, z + .013 + h * .58, w * .42, h * .20); f.sw('slat', X + w * .13, Y - .0038, z + .013 + h * .22, w * .28, h * .18); f.box('rim', X, Y, z + .016 + h, w + .006, .006, .003)

# ── 大社 ─────────────────────────────────────────
def curve(t, rise): return rise * ((1 - t) ** 1.75 * .97 + .03) + rise * .05 * max(0, t - .7) ** 2 / .09
def kiri(f, X, Y, z, w, d, rise, k='shr', a=0, rope=False, wall=0, lift=.10):
    """神社的两坡顶：坡面往里凹，檐口又往外撇，屋脊两头略翘；山墙边一圈浅色的厚破风板。z 是檐口高"""
    g = f.sub(X, Y, a); W, D = w / 2, d / 2; N, M_ = 8, 8; P = lambda i, t, s: (W * i * (1 - .05 * t), s * D * t, z + curve(t, rise) + lift * rise * abs(i) ** 3 * (1 - .4 * t))
    for s in (-1, 1):
        V = [P(-1 + 2 * i / M_, j / N, s) for j in range(N + 1) for i in range(M_ + 1)]; q = lambda i, j: j * (M_ + 1) + i; fs = [(q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)) for j in range(N) for i in range(M_)]; g.pts(k, V, fs if s < 0 else [e[::-1] for e in fs])
        g.pts('woodk', [(x, y, v - .012) for x, y, v in V], [e[::-1] for e in fs] if s < 0 else fs)
        for i in range(M_): A, B = P(-1 + 2 * i / M_, 1, s), P(-1 + 2 * (i + 1) / M_, 1, s); e = [(*A[:2], A[2] - .008), (*B[:2], B[2] - .008), B, A]; g.pts('eave', e, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)])
        for e in (-1, 1):
            for j in range(N): A, B = P(e, j / N, s), P(e, (j + 1) / N, s); x = .005 * e; g.pts('eave', [(A[0] + x, A[1], A[2] - .013), (B[0] + x, B[1], B[2] - .013), (B[0] + x, B[1], B[2] + .002), (A[0] + x, A[1], A[2] + .002), (A[0] - x, A[1], A[2] + .002), (B[0] - x, B[1], B[2] + .002)], [q if e * s > 0 else q[::-1] for q in ((0, 1, 2, 3), (3, 2, 5, 4))])
        for i in range(1, int(w / .017)):                                                            # 屋面一道道竖缝
            u = -1 + 2 * i / int(w / .017); C = [P(u, j / N, s) for j in range(N + 1)]; e = .0020; g.pts('shr2' if k == 'shr' else 'tile2', [(x - e, y, v + .0013) for x, y, v in C] + [(x + e, y, v + .0013) for x, y, v in C], [(j, j + 1, N + 2 + j, N + 1 + j) if s < 0 else (N + 1 + j, N + 2 + j, j + 1, j) for j in range(N)])
    for e in (-1, 1):                                                                              # 山墙
        x = e * (W - .020); T = [(x, s * D * .92 * t, z + curve(t, rise) - .012) for s, ts in ((-1, [1 - j / 6 for j in range(7)]), (1, [(j + 1) / 6 for j in range(6)])) for t in ts]; n = len(T); T += [(x, D * .92, z - .02 - wall), (x, -D * .92, z - .02 - wall)] if wall else []; g.pts('wood', T, [tuple(range(n + (2 if wall else 0)))[::-1] if e > 0 else tuple(range(n + (2 if wall else 0)))])
        for zz, ww in ((.06, .62), (.34, .30)): g.box('woodl', x + e * .003, 0, z + rise * zz, .005, D * 2 * ww, .0055)
        g.box('woodl', x + e * .003, 0, z, .005, .006, rise * .78)
    R = [P(-1 + 2 * i / M_, 0, 1) for i in range(M_ + 1)]
    for A, B in zip(R, R[1:]): g.beam('shr2' if k == 'shr' else 'tile3', (A[0], 0, A[2] - .003), (B[0], 0, B[2] - .003), .013, .011); g.beam('eave', (A[0], 0, A[2] + .008), (B[0], 0, B[2] + .008), .0075, .0035)
    for e in (-1, 1): x, _, v = P(e, 0, 1); g.box('eave', x + e * .003, 0, v - .012, .009, .017, .028); g.box('eave', x + e * .006, 0, v + .014, .008, .008, .009)
    if rope:                                                                                       # 粗稻草绳挂在朝南的山墙前（a=90° 时 -X 朝南）
        x = -W + .004; n = 6; Q = [(x, D * .66 * (-1 + 2 * i / n), z + .010 - .012 * (1 - (-1 + 2 * i / n) ** 2)) for i in range(n + 1)]; [g.beam('rope', A, B, .010, .009) for A, B in zip(Q, Q[1:])]; [g.box('rope', x, D * .66 * c, z - .020 - .006 * (1 - c * c), .008, .010, .020, .6) for c in (-.6, -.2, .2, .6)]
def skirt(f, X, Y, z, w, d, w2, d2, rise, k='shr'):
    """歇山下面那圈四面披檐，也是凹的"""
    N = 4; R = []
    for j in range(N + 1): t = 1 - j / N; a, b = w2 / 2 + (w - w2) / 2 * t, d2 / 2 + (d - d2) / 2 * t; v = z + rise * (1 - t) ** 1.5; c = .006 * t ** 3; R.append([(X - a, Y - b, v + c), (X, Y - b, v), (X + a, Y - b, v + c), (X + a, Y, v), (X + a, Y + b, v + c), (X, Y + b, v), (X - a, Y + b, v + c), (X - a, Y, v)])
    for A, B in zip(R, R[1:]): f.pts(k, A + B, [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)])
    f.pts('eave', [(x, y, v - .009) for x, y, v in R[0]] + R[0], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]); f.pts('woodk', [(x, y, v - .009) for x, y, v in R[0]], [tuple(range(8))[::-1]])
def hallbody(f, X, Y, z, w, d, h, r, base=.012, p=.3):
    """殿身：石基、架空木台、一圈浅栏杆、柱子和白墙格子"""
    f.box('stone', X, Y, z - .01, w + .050, d + .046, .010 + base * .5); z += base * .5; f.box('woodk', X, Y, z, w + .026, d + .024, base * .8); f.box('woodl', X, Y, z + base * .8, w + .032, d + .030, .003); z += base * .8 + .003; f.box('woodk', X, Y, z, w, d, h)
    for a, b, c, e in ((0, -(d + .028) / 2, w + .030, .0040), (0, (d + .028) / 2, w + .030, .0040), (-(w + .028) / 2, 0, .0040, d + .028), ((w + .028) / 2, 0, .0040, d + .028)): f.box('plas', X + a, Y + b, z, c, e, .0068)
    n = max(3, round(w / .021)); q = w / n
    for i in range(n + 1): f.box('wood', X - w / 2 + i * q, Y - d / 2 - .001, z, .0052, .005, h)
    for i in range(n): f.sw(lit(r, p) or r.choice(('plas', 'plas', 'slat')), X - w / 2 + (i + .5) * q, Y - d / 2 - .0008, z + h * .20, q * .62, h * .46)
    for i in range(max(2, round(d / .024))): m = max(2, round(d / .024)); f.ew(r.choice(('plas', 'slat')), X + w / 2 + .0008, Y - d / 2 + (i + .5) * d / m, z + h * .20, d / m * .6, h * .46)
    return z + h
def kairo(f, x0, y0, x1, y1, r, w=.024, h=.024, k='tile2'):
    """回廊：一条窄长的瓦顶，两边露柱子"""
    L = math.hypot(x1 - x0, y1 - y0); g = f.sub((x0 + x1) / 2, (y0 + y1) / 2, math.atan2(y1 - y0, x1 - x0)); g.box('woodk', 0, 0, Z, L, w * .55, h); n = max(2, int(L / .024)); [g.box('plas', -L / 2 + (i + .5) * L / n, 0, Z, .005, w * .62, h) for i in range(n)]; gab(g, 0, 0, Z + h, L, w, .011, k, 'woodl', 0, .1, over=.005, ribs=int(L / .014))
def cyp(m, r, x, y, h, z=Z, R=None):
    """柏树：几层横枝叠成塔形，边缘参差"""
    R = R or h * .24; n = 4 if h > .05 else 3; a = r.uniform(0, 6); m.box('woodk', x, y, z - .01, .005, .005, h * .3)
    for j in range(n):
        q = R * (1 - .70 * j / n) * r.uniform(.88, 1.12); z0 = z + h * (.12 + .82 * j / n); z1 = z0 + h * (.36 if j < n - 1 else .30); b = a + j * .7; P = [(x + q * (1.12 if i % 2 else .72) * r.uniform(.85, 1.12) * math.cos(b + i * math.pi / 5), y + q * (1.12 if i % 2 else .72) * r.uniform(.85, 1.12) * math.sin(b + i * math.pi / 5)) for i in range(10)]; m.prism('cyp' if r.random() < .6 else 'cyp2', P, z0, z1, .16, (x, y))
def lantern(m, x, y, z=Z, s=1.0, k='plas'):
    f = F(m, x, y); f.box(k, 0, 0, z, .011 * s, .011 * s, .004 * s); f.box(k, 0, 0, z, .0055 * s, .0055 * s, .017 * s); f.box(k, 0, 0, z + .015 * s, .010 * s, .010 * s, .007 * s); f.box(k, 0, 0, z + .022 * s, .015 * s, .015 * s, .005 * s, .3)
def taisha(m, r):
    f = F(m, 0, 0); x0, x1, y0, y1 = -.315, .315, -.115, .365; f.box('stone', 0, .125, Z - .01, x1 - x0, y1 - y0, .016); z = Z + .006; f.box('sand', .115, .10, z, .375, .40, .0025)
    f.box('stone', .02, -.02, z, .040, .17, .0045); f.box('stone', -.02, .045, z, .12, .034, .0045)                     # 参道：从南门进来，往西拐到拜殿
    for c, e, q, K in ((.205, .135, .020, (.034, .054, .073)), (.118, .255, .012, (.024, .040)), (.255, -.030, .013, (.026, .043))):         # 白砂里立几块石头，砂纹绕着它一圈圈宽而软
        for i, R0 in enumerate(K):
            A = [j * math.pi / 14 for j in range(28)]; w = lambda t: R0 * (1 + .16 * math.sin(2 * t + e * 40) + .07 * math.sin(3 * t + c * 30)); I = [(c + w(t) * 1.12 * math.cos(t), e + w(t) * .92 * math.sin(t)) for t in A]; O = [(c + (w(t) + .009) * 1.12 * math.cos(t), e + (w(t) + .009) * .92 * math.sin(t)) for t in A]
            for j in range(28): k = (j + 1) % 28; Q = [I[j], O[j], O[k], I[k]]; all(-.068 < x - .115 + .0 < .182 and -.095 < y < .297 for x, y in Q) and m.prism('sand2', Q, z, z + .0044)
        m.prism('leaf', [(c + q * 1.5 * r.uniform(.8, 1.15) * math.cos(t), e + q * 1.1 * r.uniform(.8, 1.15) * math.sin(t)) for t in [j * .785 for j in range(8)]], z, z + .006, .8)
        for u, v, k in ((0, 0, 1), (.9, -.5, .55), (-.8, -.6, .45)): m.prism('rock', [(c + u * q + q * .62 * k * r.uniform(.7, 1.2) * math.cos(t), e + v * q + q * .5 * k * r.uniform(.7, 1.2) * math.sin(t)) for t in [j * 1.047 for j in range(6)]], z, z + q * (2.3 if k == 1 else 1.3 * k), .45)
    # 正殿（西北）：两重屋顶；拜殿在它前面，山墙朝南；两殿之间一段接着
    t = hallbody(f, -.125, .235, z, .255, .105, .040, r); skirt(f, -.125, .235, t, .345, .185, .205, .085, .040); f.box('woodk', -.125, .235, t + .030, .195, .078, .024); [f.sw('plas', -.125 + (i - 3) * .026, .235 - .0398, t + .043, .015, .009) for i in range(7)]; kiri(f, -.125, .235, t + .055, .270, .150, .072, wall=0)
    f.box('woodk', -.085, .150, z, .070, .07, .050); gab(f, -.085, .150, z + .050, .09, .085, .024, 'shr2', 'wood', math.pi / 2, 0)
    t = hallbody(f, -.085, .060, z, .125, .085, .036, r, p=.5); kiri(f, -.085, .057, t, .150, .190, .078, a=math.pi / 2, rope=True, wall=.010)
    for i in range(3): f.box('stone', -.085, -.012 - i * .007, z, .044, .008, .014 - i * .0045)
    # 配殿：西边两座、东北角一座矮的
    t = hallbody(f, -.255, .075, z, .060, .120, .026, r); kiri(f, -.255, .075, t, .175, .100, .040, 'shr2', math.pi / 2, wall=.006); t = hallbody(f, -.215, -.045, z, .110, .050, .022, r); kiri(f, -.215, -.045, t, .165, .088, .034, 'shr2', 0, wall=.006)
    t = hallbody(f, .225, .318, z, .090, .034, .014, r, base=.008); kiri(f, .225, .318, t, .130, .062, .022, 'shr2', 0, wall=.004)
    # 回廊和门
    kairo(f, -.300, .345, .150, .345, r); kairo(f, -.303, -.10, -.303, .33, r); kairo(f, -.29, -.103, -.045, -.103, r); kairo(f, .085, -.103, .305, -.103, r, h=.018); kairo(f, .303, -.09, .303, .12, r, h=.014)
    for e in (-1, 1): f.box('woodk', .02 + e * .034, -.103, Z, .011, .026, .044)
    f.box('woodk', .02, -.103, Z + .034, .080, .020, .010); kiri(f, .02, -.103, Z + .046, .120, .062, .030, 'shr2', 0); [lantern(m, .02 + e * .030, y, z, 1.0) for e in (-1, 1) for y in (-.065, -.030, .005)]; [lantern(m, .02 + e * .072, -.128, Z, 1.1) for e in (-1, 1)]
    # 外围一圈矮柏：西北高、东边压低，太阳才照得到空地
    for x, y in [(-.338, -.10 + i * .034) for i in range(15)] + [(-.31 + i * .034, .388) for i in range(20)] + [(-.355, .0 + i * .06) for i in range(6)]: cyp(m, r, x + r.uniform(-.006, .006), y + r.uniform(-.005, .005), r.uniform(.065, .105) if x < .02 else r.uniform(.034, .046))
    for i in range(12): cyp(m, r, .338 + r.uniform(-.005, .005), -.09 + i * .036, r.uniform(.034, .052))
    for x, y, h in ((-.20, .335, .09), (-.27, .30, .10), (-.03, .333, .08), (.285, .285, .045), (.28, .02, .040), (-.165, -.075, .05), (-.285, -.055, .06), (.09, .325, .05), (.12, .335, .042)): cyp(m, r, x, y, h, z)

# ── 仁田街 ───────────────────────────────────────
AX, AW = .02, .12
def truss(m, y, z0=Z, clear=.150, H=.118):
    """横跨大街的黑钢桁架：两片桁架并排，上下粗梁，中间斜撑拼成三角形；两头落在格构柱上，梁下两块红白牌（照仁田街白天图）"""
    f = F(m, AX, y); L = .250; zb, zt = z0 + clear, z0 + clear + H; b = .021; n = 4; q = (L - .03) / n; V = .0125
    for e in (-V, V):
        f.box('steel', 0, e, zb, L * .88, .0115, b); f.box('steel', 0, e, zt - b * .3, L + .055, .0125, b * 1.2); f.box('steelk', 0, e, zt + b * .9, L + .059, .0155, .0035); f.box('steel2', 0, e, zb + b, L * .88, .0145, .003); N = [(-L / 2 + .015 + i * q, zb + b if i % 2 else zt - b * .3) for i in range(n + 1)]
        for (a, c), (a2, c2) in zip(N, N[1:]):
            d = (a2 - a, c2 - c); l = math.hypot(*d); nx, nz = -d[1] / l * .0088, d[0] / l * .0088; P = [(a - nx, c - nz), (a2 - nx, c2 - nz), (a2 + nx, c2 + nz), (a + nx, c + nz)]; f.pts('steel3', [(u, e - .005, v) for u, v in P] + [(u, e + .005, v) for u, v in P], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (1, 0, 4, 5)])
        f.box('steel3', 0, e, zb + b, .010, .010, H - b)
    for i in range(6): x0, x1 = -L / 2 + i * L / 6, -L / 2 + (i + 1) * L / 6; s_ = 1 if i % 2 else -1; f.beam('steel2', (x0, -V * s_, zt + b * .5), (x1, V * s_, zt + b * .5), .0070, .006)
    for i in range(4): f.box('steel2', -L / 2 + i * L / 3, 0, zt + b * .4, .0085, 2 * V, .008); f.box('steel', -L * .4 + i * L * .8 / 3, 0, zb, .0085, 2 * V, .010)
    for e in (-1, 1):
        X = e * .088; f.box('steel', X, 0, z0, .034, .066, .010)
        for u in (-1, 1):
            for v in (-1, 1): f.box('steel', X + u * .0095, v * V, z0, .0078, .009, clear + H * .9)
        for j in range(5): a, c = z0 + .012 + j * .028, z0 + .040 + j * .028; f.pts('steel2', [(X - .010 * (-1) ** j, -V - .005, a), (X - .010 * (-1) ** j, -V - .005, a + .006), (X + .010 * (-1) ** j, -V - .005, c), (X + .010 * (-1) ** j, -V - .005, c - .006)], [(0, 3, 2, 1) if j % 2 == 0 else (0, 1, 2, 3)]); f.box('steel2', X, 0, c, .024, .054, .004)
        f.box('steel', X - e * .014, 0, z0 + clear - .022, .030, .054, .022, 1)
        s = f.sub(e * .066, -.036); w = .070; s.box('steel', 0, .002, zb - .013, w + .005, .006, .019); s.sw('sgw', 0, -.0014, zb - .0105, w, .014); [s.sw('sgr', i * w * .38, -.0018, zb - .0105, w * .22, .014) for i in (-1, 1)]; [s.sw('slat', i * w * .085, -.0018, zb - .0070, w * .05, .007) for i in (-1.5, -.5, .5, 1.5)]
        s.sw('sgr', -e * .018, -.0014, zb - .024, .020, .009)
def eave(f, z, wi, di, wo, do, r, k, ext, up=.008, th=.0065):
    """一层挑檐：里口贴着墙，外口挑出去、略往上翻；ext 是哪几个角戳得更远（角的序号: 倍数）。上面亮，外沿一条浅边"""
    I = [(i * wi / 2, j * di / 2) for i, j in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))]; tx, ty = r.uniform(-.05, .05), r.uniform(-.03, .03); O = []
    for n, (i, j) in enumerate(((-1, -1), (-.15, -1), (1, -1), (1, .1), (1, 1), (.1, 1), (-1, 1), (-1, -.1))): q = ext.get(n, .95 if n % 2 == 0 else .88); x, y = i * wo / 2 * q, j * do / 2 * q; O.append((x, y, z + up * (1.7 if n in ext else 1) + tx * x + ty * y))
    A = [(x, y, z) for x, y in I]; e = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]; f.pts(k, A + O, [q[::-1] for q in e]); f.pts('pavd', [(x, y, v - th) for x, y, v in A + O], e); f.pts('pave', [(x, y, v - th) for x, y, v in O] + O, e)
def pavilion(m, x, y, r):
    """橙红楼阁：一摞歪着往外戳的木片。照仁田街白天图中间那座：底层一圈灰褐的平檐，往上四层暗红的墙隔着橙红的挑檐，方向长短参差、越往上越窄，顶上一间人字顶的小阁，再顶一只倒锥和一个橙色的头"""
    f = F(m, x, y, rad(-4)); z = Z; f.box('stone', 0, 0, z - .01, .125, .115, .014); z += .004
    f.box('pavd', 0, 0, z, .092, .080, .050); [f.sw(k, X, -.0408, z + .005, .016, .028) for X, k in ((-.028, 'glow'), (-.006, 'slat'), (.018, 'glowd'))]; [f.box('pav', X, -.0405, z, .006, .005, .050) for X in (-.040, -.017, .007, .031, .042)]; f.ew('glowd', .0468, -.01, z + .006, .02, .028)
    f.box('brown2', 0, -.002, z + .050, .152, .136, .0055, 1, rad(5)); f.box('pave', 0, -.002, z + .0535, .155, .139, .0025, 1, rad(5)); f.box('brown', 0, -.002, z + .0555, .149, .133, .0025, .98, rad(5)); z += .058
    for i, (w, d, h, t, a, wo, do, ext) in enumerate(((.070, .060, .058, 1.04, -8, .142, .104, {0: 1.14, 3: 1.22}), (.062, .054, .062, 1.06, 10, .130, .094, {2: 1.18, 7: 1.26}), (.054, .048, .063, 1.10, -13, .114, .084, {0: 1.18, 3: 1.16}), (.048, .042, .062, 1.10, 8, .098, .074, {2: 1.16, 7: 1.24}))):
        g = f.sub((-.003, .004, -.003, .002)[i], (.002, -.001, .002, 0)[i], rad(a)); g.box('pavd', 0, 0, z, w, d, h, t); W, D = w * t, d * t; e = d / 2 * (1 + (t - 1) * .45)
        for q in range(4): u = (q - 1.5) * w * .25; g.sw(('slat', 'glow', 'pav', 'slat', 'glowd')[(q + i * 2) % 5], u, -e - .0014, z + h * .22, w * .14, h * .46)
        for u in (-1, 1): g.box('pav', u * w * .47, -d * .47, z, .0062, .0062, h, 1); g.box('pav', u * w * .47, d * .47, z, .0062, .0062, h, 1)
        g.box('pav', 0, 0, z + h - .009, W * 1.05, D * 1.05, .009); eave(g, z + h, W * .9, D * .9, wo, do, r, 'pavl', ext)
        for b, E, o in ((-24, .036, .010), (200, .030, .004)) if i % 2 == 0 else ((158, .034, .012), (12, .028, -.003)):          # 斜着戳出去的尖木片，和檐一个颜色
            c, q = math.cos(rad(b)), math.sin(rad(b)); x0, y0 = c * wo * .47, q * do * .47; P = [(x0 - q * .010, y0 + c * .010, z + h + .005), (x0 + q * .010, y0 - c * .010, z + h + .005), (c * (wo * .5 + E), q * (do * .5 + E), z + h + .012 + o)]; g.pts('pavl', [(u, v, t_ + .005) for u, v, t_ in P], [(1, 2, 0)]); g.pts('pavd', P, [(0, 2, 1)]); g.pts('pave', P + [(u, v, t_ + .005) for u, v, t_ in P], [(1, 2, 5, 4), (2, 0, 3, 5)])
        z += h + .0045
    g = f.sub(-.001, 0, rad(-9)); g.box('pav', 0, 0, z - .004, .058, .054, .038, 1.05); [g.box('pavd', (i - 2) * .0125, -.0285, z, .0036, .003, .032) for i in range(5)]; g.sw('sgb', .011, -.0296, z + .013, .010, .013)
    gab(g, 0, 0, z + .034, .062, .066, .030, 'pavl', 'pav', math.pi / 2, 0, over=.012, th=.006, ridge='pave'); W = [(.0075 * math.cos(q * math.pi / 4 + .39), -.0316, z + .043 + .0075 * math.sin(q * math.pi / 4 + .39)) for q in range(8)]; g.pts('glowd', W, [tuple(range(8))])
    x, y = g.p(.006, .014); m.prism('pav', poly(8, .008, 0, x, y), z + .054, z + .082, 2.2); m.prism('pavr', poly(8, .0178, 0, x, y), z + .082, z + .087); g.box('sgo', -.005, -.004, z + .064, .016, .013, .022, .8); g.box('sgw', -.018, .004, z + .062, .0045, .012, .030)
def diamonds(m, x, y, z, q=.0135):
    """一串菱形招牌，照仁田街白天图里桁架右边柱子上那组"""
    f = F(m, x, y); f.box('steel', 0, .004, Z, .0055, .0055, z - Z + q * 5)
    for i, j, k, c in ((0, 0, 'sgb', 'sgw'), (1, 1, 'sgw', 'sgb'), (0, 2, 'sgr', 'sgw'), (1, 3, 'teal', 'sgw'), (-1, 1, 'sgw', 'teal'), (-1, 3, 'sgr', 'sgw'), (0, 4, 'teal', 'sgw')):
        X, V = i * q, z + j * q; [f.pts(k_, [(X, -o, V - h), (X + h, -o, V), (X, -o, V + h), (X - h, -o, V)], [(0, 1, 2, 3)]) for k_, h, o in (('steel', q * .98, .0), (k, q * .84, .0008))]; f.sw(c, X, -.0016, V - q * .16, q * .72, q * .34)
def street(m, r):
    f = F(m, 0, 0); y0, y1 = -.797, -.12; Y = (y0 + y1) / 2; L = y1 - y0; f.box('stone', AX, Y, Z - .01, AW, L, .014); f.box('asph', AX, Y, Z, .074, L, .0052); z = Z + .0052
    for e in (-1, 1): f.box('line', AX + e * .0325, Y, z, .0042, L, .0008); f.box('steel2', AX + e * .0415, Y, Z, .0045, L - .02, .010)
    for y in (-.715, -.415, -.150): [f.box('line', AX + (i - 2.5) * .0105, y, z, .0062, .030, .0009) for i in range(6)]
    for x, y, w, d in ((.004, -.665, .030, .040), (.036, -.545, .024, .046), (.006, -.500, .026, .022), (.030, -.360, .034, .030), (.002, -.255, .024, .044), (.040, -.215, .020, .026), (.024, -.765, .026, .020)): m.prism('pud', [(x + w / 2 * r.uniform(.7, 1.15) * math.cos(t), y + d / 2 * r.uniform(.7, 1.15) * math.sin(t)) for t in [i * .698 for i in range(9)]], z, z + .0012)
    for x, y, k in ((.004, -.58, 'cream'), (.036, -.47, 'steel2'), (.003, -.345, 'grey'), (.036, -.640, 'cream2'), (.037, -.285, 'glass2'), (.004, -.205, 'cream')): f.box(k, x, y, z, .0135, .027, .0065); f.box('glass', x, y + .001, z + .0065, .0118, .016, .0052, .84)
    for i in range(8):                                                                              # 有小屋顶的街灯
        for e in (-1, 1):
            y = -.775 + i * .090 + (e + 1) * .018
            if min(abs(y + .60), abs(y + .30)) < .035: continue
            x = AX + e * .0515; f.box('steel', x, y, Z, .0055, .0055, .026); f.box('glow', x, y, Z + .019, .0072, .0072, .009); f.box('tile', x, y, Z + .028, .018, .018, .007, .2)
    truss(m, -.60); truss(m, -.30); pavilion(m, -.130, -.462, r)
    diamonds(m, .128, -.632, Z + .072)
    f.box('steel', -.052, -.535, Z, .005, .005, .092); f.box('steel', -.076, -.535, Z, .005, .005, .092); [f.box('sgw', -.064 + (i - .5) * .0095, -.537, Z + .020 + j * .0125, .0078, .0060, .0092) for i in range(2) for j in range(6)]                 # 一排排白灯笼的架子
    for x, y, z, w, h, k in ((-.040, -.700, .140, .020, .082, 'sgo'), (-.042, -.634, .110, .016, .052, 'sgw'), (-.040, -.350, .165, .019, .090, 'sgo'), (-.041, -.262, .130, .016, .056, 'sgb'), (-.040, -.205, .125, .017, .050, 'sgy'), (.084, -.720, .110, .016, .046, 'sgw'), (.083, -.660, .112, .019, .062, 'sgo'), (.084, -.530, .118, .016, .056, 'sgy'), (.083, -.455, .112, .019, .070, 'sgo'), (.084, -.385, .118, .015, .048, 'sgb'), (.083, -.215, .110, .018, .056, 'sgo')): blade(m, x, y, z, w, h, k)

# ── 街两边的楼 ───────────────────────────────────
class Site:
    """占地登记：大楼先放，小楼再往空里填"""
    def __init__(s): s.R = []
    def take(s, x, y, w, d): s.R.append((x, y, w, d))
    def free(s, x, y, w, d, g=.008): return not any(abs(x - a) < (w + c) / 2 + g and abs(y - b) < (d + e) / 2 + g for a, b, c, e in s.R)
def downtown(m, r):
    S = Site(); S.take(AX, -.46, AW + .004, .72); S.take(-.130, -.462, .135, .125); S.take(-.245, -.682, .125, .10); S.take(.62, -.120, .66, .030); S.take(.322, -.46, .030, .62)
    f = F(m, 0, 0); f.box('stone', .505, -.120, Z - .01, .85, .034, .0135); f.box('stone', .322, -.455, Z - .01, .034, .64, .0134); f.box('stone', -.245, -.140, Z - .01, .41, .030, .0135)
    def put(x, y, w, d, h, kind, k=None, a=0, p=.10, step=0): S.take(x, y, w * (1.1 if a else 1), d * (1.1 if a else 1)); return tower(m, r, x, y, w, d, h, kind, k, a, p, step)
    # 街西：南头一栋黑木条、一栋阳台楼，往北压低，让出橙红楼阁；楼阁背后两三栋中高的
    put(-.092, -.706, .078, .060, .145, 'slats'); put(-.090, -.634, .072, .060, .088, 'balc', 'cream2'); put(-.090, -.566, .066, .052, .044, 'shop'); put(-.232, -.578, .100, .062, .150, 'mesh')
    A = put(-.222, -.352, .078, .066, .330, 'office', 'cream'); put(-.105, -.345, .064, .060, .215, 'slats'); put(-.318, -.420, .070, .064, .235, 'balc', 'cream2', 0, .10, .25); put(-.100, -.215, .066, .058, .110, 'apt', 'brown'); put(-.205, -.225, .074, .058, .165, 'apt', 'grey'); put(-.318, -.262, .066, .070, .180, 'office', 'brown'); put(-.330, -.560, .062, .058, .140, 'apt', 'brown'); put(-.395, -.340, .056, .060, .120, 'balc', 'cream')
    board_sign(A, 0, -.018, Z + .330, .092, .052, 'sgo', r)
    # 街东：临街一排矮黑店，后面抬起来；最高的一簇在 (.40~.70, -.45~-.15)
    y = -.722
    for d, h, k in ((.062, .046, 'shop'), (.056, .034, 'shop'), (.066, .050, 'shop'), (.058, .038, 'shop'), (.070, .052, 'shop'), (.060, .036, 'shop'), (.066, .048, 'shop'), (.066, .036, 'shop')): put(.122, y + d / 2 - .02, .062, d, h, k); y += d + .010
    q = rad(7); T1 = put(.445, -.330, .088, .080, .535, 'office', 'cream', q, .14, .16); T2 = put(.572, -.205, .078, .072, .440, 'apt', 'brown', q, .14, .20); T3 = put(.672, -.352, .080, .074, .375, 'balc', 'cream', q, .12); T4 = put(.548, -.452, .072, .066, .300, 'slats', None, q, .10); put(.350, -.205, .070, .064, .270, 'balc', 'cream2', q); put(.775, -.235, .070, .066, .255, 'apt', 'grey', q, .12, .28); put(.355, -.450, .066, .062, .225, 'apt', 'brown', q); put(.665, -.490, .070, .060, .205, 'office', 'cream2', q, .10, .30); put(.780, -.400, .062, .064, .180, 'slats', None, q); put(.460, -.565, .070, .060, .190, 'balc', 'cream', q)
    B = put(.235, -.600, .125, .088, .105, 'office', 'cream2'); B.box('cream', .01, .012, Z + .105, .075, .046, .026); B.box('rim', .01, .012, Z + .131, .081, .052, .004); put(.610, -.590, .155, .046, .150, 'balc', 'brown', q); put(.240, -.330, .062, .110, .165, 'office', 'white', 0, .10); put(.840, -.170, .110, .060, .105, 'office', 'grey', q)
    board_sign(T3, 0, -.018, Z + .375 + .008, .096, .056, 'sgg', r); f = T1; f.box('steel', -.012, -.0425, Z + .300, .050, .005, .150); f.sw('sgo', -.012, -.0454, Z + .304, .044, .142); [f.sw('sgw', -.012, -.0458, Z + .316 + i * .032, .024, .019) for i in range(4)]
    # 剩下的空地：一排排中小楼和老瓦房，前后错开，高低参差
    env = lambda x, y: .050 + .175 * math.exp(-((x - .52) / .22) ** 2 - ((y + .32) / .19) ** 2) + .045 * math.exp(-((x + .26) / .12) ** 2 - ((y + .4) / .2) ** 2)
    def fill(fr, u0, u1, v0, v1, ok, pit=.082, small=False):
        v = v0
        while v < v1:
            u = u0 + r.uniform(0, .03)
            while u < u1:
                w, d = (r.uniform(.036, .060), r.uniform(.034, .042)) if small else (r.uniform(.044, .076), r.uniform(.046, .066)); x, y = fr.p(u + w / 2, v + r.uniform(-.008, .008)); u0_, u = u, u + w + r.choice((.008, .010, .012, .022))
                if not ok(x, y) or not all(inside((x + i * (w / 2 + .02), y + j * (d / 2 + .02)), INNER) for i in (-1, 1) for j in (-1, 1)): u = u0_ + .012; continue
                if not S.free(x, y, w, d):
                    w, d = .036, .034
                    if not S.free(x, y, w, d, .005): u = u0_ + .012; continue
                h = .045 * r.uniform(.8, 1.3) if small else min(env(x, y) * r.uniform(.55, 1.45), max(.05, .80 * (x - w / 2 - .02)) if x > 0 else 1); S.take(x, y, w, d)
                if h < .070 and r.random() < .62: machiya(m, r, x, y, max(w, d * .9), d * .88, fr.a, fl=2 if h < .06 else 3); continue
                if h < .055: tower(m, r, x, y, w, d, .045 + h * .3, 'shop', None, fr.a); continue
                k = r.choices(('balc', 'office', 'apt', 'slats'), (3, 3, 4, 1.5))[0]; tower(m, r, x, y, w, d, h, k, r.choice(('cream', 'cream', 'cream2', 'brown', 'brown', 'grey', 'white')), fr.a, .12, r.choice((0, 0, .25, .32)) if h > .12 else 0)
            v += pit
    fill(F(m, 0, 0), .165, .33, -.750, -.12, lambda x, y: True, .072); fill(F(m, .33, -.75, q), 0, .75, -.02, .66, lambda x, y: x > .32 and y < -.125, .072); fill(F(m, 0, 0), -.425, -.05, -.640, -.13, lambda x, y: x < -.05 and (y > -.62), .070); fill(F(m, 0, 0), -.40, -.05, -.655, -.60, lambda x, y: True, .07)
    fill(F(m, 0, 0), .16, .93, -.765, -.14, lambda x, y: True, .021, True); fill(F(m, 0, 0), -.43, -.05, -.765, -.16, lambda x, y: y > -.745, .021, True)
    # 后巷里的小神社：黑瓦，门口两盏白灯
    f = F(m, -.245, -.680); f.box('stone', 0, 0, Z - .01, .115, .085, .014); t = hallbody(f, 0, .010, Z + .004, .048, .034, .018, r, base=.008); kiri(f, 0, .010, t, .084, .058, .026, 'tile2', 0, wall=.004); f.box('rope', 0, -.012, t - .004, .036, .004, .005)
    for e in (-1, 1): f.box('woodk', e * .030, -.030, Z, .005, .005, .020); f.box('glow', e * .030, -.030, Z + .016, .0085, .0085, .010); cyp(m, r, -.245 + e * .048, -.665, .045)

# ── 锻冶町 ───────────────────────────────────────
KAJI = [(-.580, -.742), (-.445, -.742), (-.445, -.150), (-.884, -.150), (-.884, -.438)]
def kajimachi(m, r):
    f = F(m, 0, 0); m.prism('mud', KAJI, Z - .01, Z + .004); f.box('stone', -.27, -.752, Z - .01, .47, .038, .0142); f.box('asph', -.27, -.755, Z, .47, .026, .0055)          # 大街南头往西的宽路
    for i in range(13): x, y = r.uniform(-.86, -.47), r.uniform(-.70, -.18); inside((x, y), [(a * .97, b * .97) for a, b in KAJI]) and m.prism('mud2', [(x + r.uniform(.03, .07) * math.cos(t), y + r.uniform(.015, .035) * math.sin(t)) for t in [j * .785 for j in range(8)]], Z, Z + .0052)
    [m.beam('mud2', (-.455, -.745 + e, Z), (-.60, -.52 + e, Z), .010, .0055) for e in (0, .026)]; [m.beam('mud2', (-.60, -.52 + e, Z), (-.62, -.25 + e, Z), .010, .0055) for e in (0, .02)]
    # 快封顶的新楼：下半截有外墙，最上三层还是柱子和楼板，外面一圈脚手架
    X, Y, w, d, H = -.690, -.345, .150, .120, .320; g = F(m, X, Y, rad(3)); s = .032; n = 10; cl = 6; nx, ny = 5, 4
    g.box('conc', 0, 0, Z - .01, w + .02, d + .02, .016)
    for j in range(n + 1): g.box('rim' if j > cl else 'conc', 0, 0, Z + j * s - .003, w + .004, d + .004, .0075)
    g.box('brown', 0, 0, Z, w - .003, d - .003, cl * s); g.box('glass', .01, .01, Z + cl * s, w * .34, d * .4, (n - cl) * s)
    for j in range(cl):
        for i in range(7): g.sw('glass' if r.random() < .8 else 'conc', (i - 3) * w / 7.2, -d / 2 - .0006, Z + j * s + .009, w * .095, .017)
    for i in range(nx):
        for j in range(ny): g.box('conc', (i / (nx - 1) - .5) * (w - .010), (j / (ny - 1) - .5) * (d - .010), Z + cl * s, .0082, .0082, (n - cl) * s + (.018 if (i + j) % 2 else .010))
    for e, L in ((-1, w), (1, w)):                                                                 # 南北两面和东西两面的脚手架
        yy = e * (d / 2 + .013)
        for i in range(8): g.box('scaf', -w / 2 - .010 + i * (w + .020) / 7, yy, Z, .0050, .0050, H + .012)
        for j in range(1, n + 1): g.box('scaf', 0, yy, Z + j * s - .008, w + .026, .010 if j % 2 else .006, .0042)
    for e in (-1, 1):
        xx = e * (w / 2 + .013)
        for i in range(6): g.box('scaf', xx, -d / 2 - .010 + i * (d + .020) / 5, Z, .0050, .0050, H + .012)
        for j in range(1, n + 1): g.box('scaf', xx, 0, Z + j * s - .008, .010 if j % 2 else .006, d + .026, .0042)
    [g.beam('scaf', (-w / 2 - .01 + i * .058, -d / 2 - .0165, Z + j * .10), (-w / 2 + .048 + i * .058, -d / 2 - .0165, Z + (j + 1) * .10), .004, .0045) for i in range(3) for j in range(3) if (i + j) % 2 == 0]
    crane(m, -.548, -.440, .500, rad(166))
    # 剩下的几间老瓦房、工棚、材料堆、围挡
    for x, y, w, d, a in ((-.86, -.205, .066, .044, 0), (-.79, -.195, .058, .044, 0), (-.850, -.390, .052, .042, .25), (-.520, -.625, .066, .046, .06), (-.500, -.205, .060, .044, 0), (-.560, -.690, .050, .040, -.05)): machiya(m, r, x, y, w, d, a, low=.9)
    for x, y, a in ((-.500, -.555, 0), (-.500, -.520, 0), (-.640, -.600, .3)): f.sub(x, y, a).box('ac', 0, 0, Z, .048, .022, .018); f.sub(x, y, a).box('grey', 0, 0, Z + .018, .050, .024, .003); f.sub(x, y, a).sw('glass', .008, -.0116, Z + .006, .012, .007)
    for x, y, a, k in ((-.60, -.560, .2, 'woodl'), (-.770, -.505, -.3, 'conc'), (-.52, -.345, 1.4, 'woodl'), (-.60, -.215, .1, 'crane')): [f.sub(x, y, a).box(k, 0, (i - 1) * .008, Z, .056, .0062, .006 + .005 * (i == 1)) for i in range(3)]
    for x, y, q in ((-.715, -.560, .026), (-.810, -.330, .020), (-.575, -.300, .018)): m.prism('mud2', [(x + q * r.uniform(.8, 1.2) * math.cos(t), y + q * r.uniform(.7, 1) * math.sin(t)) for t in [i * .785 for i in range(8)]], Z, Z + q * .8, .25)
    for x, y, w, d in ((-.76, -.44, .07, .030), (-.63, -.49, .05, .034), (-.51, -.44, .034, .05), (-.80, -.28, .05, .026)): m.prism('pud', [(x + w / 2 * r.uniform(.6, 1.2) * math.cos(t), y + d / 2 * r.uniform(.6, 1.2) * math.sin(t)) for t in [i * .698 for i in range(9)]], Z, Z + .0062)
    for i in range(21): f.box('ac' if i % 5 else 'cream2', -.4465, -.715 + i * .0265, Z, .0045, .0245, .020)
def crane(m, x, y, h, a):
    """塔吊：格构塔身，横着的长臂，粗到看得清"""
    f = F(m, x, y, a); k = 'crane'; b = .0115; f.box('conc', 0, 0, Z - .01, .048, .048, .020); n = int(h / .031); s = h / n
    for i in (-1, 1):
        for j in (-1, 1): f.box(k, i * b, j * b, Z, .0070, .0070, h)
    for j in range(n):
        z0, z1 = Z + j * s, Z + (j + 1) * s; e = 1 if j % 2 else -1
        for u, v in (((-e * b, -b), (e * b, -b)), ((-e * b, b), (e * b, b)), ((-b, -e * b), (-b, e * b)), ((b, -e * b), (b, e * b))): f.beam(k, (*u, z0), (*v, z1), .0048, .0050)
        j % 2 or f.box(k, 0, 0, z1 - .002, 2 * b + .007, 2 * b + .007, .0042)
    z = Z + h; f.box(k, 0, 0, z, .036, .036, .010); f.box('glass2', .016, -.022, z - .006, .016, .013, .017); L, C, q, w = .345, .115, .024, .0095
    for e in (-1, 1): f.beam(k, (-C, e * w, z + .010), (L, e * w, z + .010), .0062, .0062)
    f.beam(k, (0, 0, z + .010 + q), (L, 0, z + .010 + q * .8), .0066, .0066); N = 13
    for i in range(N):
        x0, x1 = i * L / N, (i + .5) * L / N
        for e in (-1, 1): f.beam(k, (x0, e * w, z + .013), (x1, 0, z + .011 + q), .0046, .0050); f.beam(k, (x1, 0, z + .011 + q), (x0 + L / N, e * w, z + .013), .0046, .0050)
        f.box(k, x0, 0, z + .010, .005, 2 * w + .006, .0045)
    f.box('conc', -C + .012, 0, z - .012, .028, .030, .030); f.box(k, 0, 0, z, .012, .012, .072); f.beam(k, (0, 0, z + .070), (L * .62, 0, z + q + .012), .0046, .0048); f.beam(k, (0, 0, z + .070), (-C + .01, 0, z + .014), .0046, .0048)
    f.box('steel2', L * .70, 0, z + .003, .014, .016, .008); f.box('steel2', L * .70, 0, z - .100, .0040, .0040, .105); f.box('conc', L * .70, 0, z - .108, .030, .010, .010)

# ── 旧街、板、城下町 ─────────────────────────────
INNER = [(-.578, -.745), (.497, -.745), (.905, -.318), (.905, .497), (.720, .665), (-.680, .665), (-.885, .477), (-.885, -.438)]
def ringroad(m, r):
    """贴着板边的一圈路：浅色，里侧零星几棵树、几盏灯"""
    ring(m, 'stone', off(BOARD, .021), .031, Z - .01, .0132); ring(m, 'asph', off(BOARD, .027), .019, Z - .01, .0146); P = off(BOARD, .058); n = len(P)
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1]); k = int(L / .034)
        for j in range(k):
            t = (j + .5) / k; x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            if abs(x - AX) < .09 or (i in (6, 7) and y < -.14): continue
            u = r.random(); u < .34 and bush(m, r, x, y, r.uniform(.008, .012)); u > .90 and lampost(m, x, y)
def lampost(m, x, y): m.box('steel', x, y, Z, .0055, .0055, .028); m.box('glow', x, y, Z + .021, .0072, .0072, .009); m.box('tile', x, y, Z + .030, .017, .017, .007, 0, .2)
def oldtown(m, r):
    f = F(m, 0, 0); N = F(m, 0, 0)
    # 北边：一条略弯的东西主街，两边的街坊顺着它转，南北小巷互相错开
    P = [(-.90, .492), (-.62, .528), (-.30, .548), (.085, .536), (.36, .508), (.66, .530), (.905, .498)]; yy = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(P, P[1:]) if x <= b[0] + 1e-6)
    for a, b in zip(P, P[1:]): m.beam('lane', (*a, Z - .01), (*b, Z - .01), .044, .0135)
    f.box('lane', .085, .55, Z - .01, .046, .265, .0137)
    for up, X in ((0, (-.900, -.655, -.445, -.225, .058)), (0, (.112, .300, .480, .700, .905)), (1, (-.900, -.560, -.330, -.085, .058)), (1, (.112, .395, .590, .905))):
        for a, b in zip(X, X[1:]):
            c = (a + b) / 2; t = math.atan2(yy(b - .02) - yy(a + .02), b - a - .04); lo, hi = (.408, yy(c) - .026) if not up else (yy(c) + .026, .668); fr = F(m, c, (lo + hi) / 2, t * .9); W, D = b - a - .024, hi - lo; turn = 1 if (r.random() < .30 and W > .10) else 0
            if turn: k = W * r.choice((.45, .55)); block(m, r, fr, -W / 2, -W / 2 + k - .006, -D / 2, D / 2, 1, low=.82 if 0 < c < .42 else 1.0); block(m, r, fr, -W / 2 + k + .006, W / 2, -D / 2, D / 2, 0, low=.82 if 0 < c < .42 else 1.0)
            else: block(m, r, fr, -W / 2, W / 2, -D / 2, D / 2, 0, low=.82 if 0 < c < .42 else 1.0)
            b < .85 and abs(b - .058) > .01 and f.box('lane', b, (lo + hi) / 2, Z - .01, .020, D + .03, .0132)
    for x, e in ((-.52, -1), (-.38, 1), (-.13, -1), (.03, 1), (.19, -1), (.33, 1), (.50, -1), (.61, 1), (-.70, 1), (.79, -1)): pole(m, r, x, yy(x) + e * .017, 0)
    pole(m, r, .066, .44, math.pi / 2); pole(m, r, .104, .625, math.pi / 2)
    # 西边：中间一条南北石板路，两排房子对着它
    W = F(m, -.63, .14, rad(-4)); W.box('lane', 0, 0, Z - .01, .046, .53, .0136); W.box('lane', 0, .02, Z - .01, .55, .046, .0132)
    for a, b, c, d, t in ((-.070, -.026, .048, .250, 1), (.026, .070, .048, .250, 1), (-.070, -.026, -.255, -.008, 1), (.026, .070, -.255, -.008, 1), (-.285, -.078, .048, .142, 0), (-.285, -.196, .150, .255, 1), (-.186, -.078, .152, .250, 0), (.078, .186, .048, .250, 0), (.196, .278, .048, .160, 1), (.196, .278, .168, .250, 0), (-.285, -.170, -.255, -.008, 0), (-.160, -.078, -.130, -.008, 0), (-.160, -.078, -.255, -.140, 1), (.078, .275, -.112, -.008, 0), (.078, .180, -.255, -.122, 0), (.190, .275, -.255, -.122, 1)): block(m, r, W, a, b, c, d, t)
    for v in (-.20, -.08, .09, .20): pole(m, r, *W.p(.018 if v > 0 else -.018, v), W.a + math.pi / 2)
    # 东边：同样的房子，路偏一点
    G = F(m, .63, .14, rad(7)); G.box('lane', .02, 0, Z - .01, .046, .53, .0136); G.box('lane', 0, -.03, Z - .01, .56, .046, .0132)
    for a, b, c, d, t in ((-.050, -.006, .000, .250, 1), (.046, .090, .000, .250, 1), (-.050, -.006, -.265, -.058, 1), (.046, .090, -.265, -.058, 1), (-.265, -.160, .000, .250, 0), (-.150, -.058, .000, .120, 1), (-.150, -.058, .128, .250, 0), (.098, .205, .000, .250, 0), (.215, .300, .000, .118, 1), (.215, .300, .126, .250, 0), (-.265, -.058, -.265, -.058, 0), (.098, .205, -.265, -.058, 0), (.215, .300, -.265, -.058, 1)): block(m, r, G, a, b, c, d, t)
    for v in (-.21, -.10, .05, .17): pole(m, r, *G.p(.038 if v > 0 else .002, v), G.a + math.pi / 2)
def off(P, t):
    """多边形整圈往里缩 t（负数往外）"""
    n = len(P); L = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y); L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    o = []
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k; o.append((x + a * s, y + b * s))
    return o
def ring(m, k, P, t, z, h):
    I = off(P, t); n = len(P)
    for i in range(n): j = (i + 1) % n; m.prism(k, [P[i], P[j], I[j], I[i]], z, z + h)
def deck(m, r):
    """城板：平直的边，板顶一圈亮边和护栏，板侧分段，底下收进去，影子里一排履带轮子"""
    m.prism('board', off(BOARD, .016), Z - .03, Z); m.prism('hull', off(BOARD, .006), .018, Z - .002); m.prism('under', off(BOARD, .046), -.32, .020); ring(m, 'edge', BOARD, .020, Z - .012, .018); ring(m, 'hull2', off(BOARD, -.007), .011, .012, .014); ring(m, 'grey', off(BOARD, -.003), .006, Z - .026, .006)
    n = len(BOARD)
    for i in range(n):
        p, q = BOARD[i], BOARD[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); f = F(m, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, a); k = max(2, round(L / .125)); s = L / k
        for j in range(k):                                                                         # 一段一段的侧板：竖缝、凹进去的面、几个小口
            X = -L / 2 + (j + .5) * s; f.box('hull2' if j % 2 else 'hull', X, .001, .026, s * .84, .012, .026); f.box('hull2', X - s / 2, -.003, .012, .012, .018, .058); f.box('under', X, -.002, .028, s * .70, .012, .010)
            if r.random() < .34: f.sw('glowd', X + r.choice((-.3, .3)) * s, -.0083, .029, .008, .007)
            T = [(X + u * s * .42, v) for u, v in ((-1, -.045), (-.82, -.092), (.82, -.092), (1, -.045), (.82, .010), (-.82, .010))]; f.pts('track', [(u, .012, v) for u, v in T] + [(u, .055, v) for u, v in T], [tuple(range(6))] + [(b, (b + 1) % 6, 6 + (b + 1) % 6, 6 + b)[::-1] for b in range(6)])
            for u in (-.27, 0, .27): f.pts('wheel', [(X + u * s + .019 * math.cos(b * math.pi / 4), .0105, -.030 + .019 * math.sin(b * math.pi / 4)) for b in range(8)], [tuple(range(8))]); f.pts('hull2', [(X + u * s + .008 * math.cos(b * math.pi / 4), .0098, -.030 + .008 * math.sin(b * math.pi / 4)) for b in range(8)], [tuple(range(8))])
        c = int(L / .030); [f.box('steel2', -L / 2 + (j + .5) * L / c, .0035, Z + .006, .0050, .0045, .013) for j in range(c)]; f.box('grey', 0, .0035, Z + .017, L, .0050, .0036)
def castletown(m, r):
    """城下町：板脚下贴着板边一圈矮瓦房，南边和西边多；挤，但有长短、有朝外的山墙、有空当。脚下的石基埋得很深，地势高低都接得上"""
    n = len(BOARD); D = (3, 3, 2, 0, 0, 2, 3, 3); G = (-.004, -.002, .004, .045, .010, -.022, -.014, .010)          # 每条边几排、地面多高（照现在的地形量的）
    for i in range(n):
        p, q = BOARD[i], BOARD[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); f = F(m, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, a); ph = r.uniform(0, 6)
        for j in range(D[i]):
            u = -L / 2 + r.uniform(0, .05)
            while u < L / 2 - .02:
                turn = r.random() < .34; w = r.uniform(.024, .030) if turn else r.uniform(.030, .058); c = u + w / 2; u += w + r.choice((.003, .005, .008, .014, .026)); den = .5 + .5 * math.sin(c * 9 + ph + j * .5)
                if den < (.08, .30, .56)[j] + (0 if i in (0, 5, 6, 7) else .16): continue
                v = -.036 - j * .041 + r.uniform(-.007, .004); x, y = f.p(c, v)
                if math.hypot(x, y) > 1.07: continue
                if r.random() < .09: F(m, x, y, a).box('under', 0, 0, -.32, .030, .026, .32 + G[i]); [bush(m, r, x + r.uniform(-.010, .010), y + r.uniform(-.008, .008), r.uniform(.009, .013), G[i]) for _ in range(2)]; continue
                z = G[i] + r.uniform(-.004, .006); b = a + rad(r.uniform(-5, 5)); d = r.uniform(.025, .032); F(m, x, y, b).box('woodk', 0, 0, -.32, w * .98, (.038 if turn else d), z + .32)
                machiya(m, r, x, y, .038 if turn else w, w if turn else d, b + (math.pi / 2 if turn else 0), z=z, fl=1 if r.random() < .5 else 2, lit=.30, low=r.choice((.74, .9, 1.0, 1.18)))

def build(m):
    deck(m, random.Random(1)); ringroad(m, random.Random(8)); oldtown(m, random.Random(2)); taisha(m, random.Random(3)); street(m, random.Random(4)); downtown(m, random.Random(5)); kajimachi(m, random.Random(6)); castletown(m, random.Random(7))

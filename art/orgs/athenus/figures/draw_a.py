"""帕拉斯、缇缇、摆渡人、佩里安德洛斯、调香师"""
from kit import *


# ---------------- 帕拉斯：翻倒的苹果箱，她头上那朵两片叶子的小红花，她酿的酒 ----------------
def apple(f, x, y, r, a=0, leafy=False):
    fn = lambda g: move(rot(zoom(g, r), a), x, y)
    body = P('M0 -.8 C.2 -1.02 1 -1.02 1 -.08 C1 .6 .55 1 .16 .96 L0 .9 L-.16 .96 C-.55 1 -1 .6 -1 -.08 C-1 -1.02 -.2 -1.02 0 -.8 Z')
    f.put(fn(body), fn(L('M-.64 .28 A.68 .68 0 0 1 -.3 -.6')), gap=2.4)
    f.put(strip(fn(L('M0 -.62 L.06 -.95 L.26 -1.24')), 2.6), gap=1.5)
    if leafy: f.put(fn(leaf(.1, -1.0, -28, 1.15, .62)), gap=1.6)


def pallas():
    f = Fig()
    def crate(fn, w, h, planks, nails=(0, 1)):
        f.put(fn(R(0, -h, w, h)))
        t = h / planks; post = 15
        f.cut(*[fn(L([(post, -i * t), (w - post, -i * t)])) for i in range(1, planks)], fn(L([(post, 0), (post, -h)])), fn(L([(w - post, 0), (w - post, -h)])), w=2.6)
        for i in range(planks):
            y = -i * t - t / 2; s = 1 if i % 2 else -1
            f.cut(fn(L([(post + 9, y + 3 * s), (w * .52, y + 3 * s)])), fn(L([(w * .62, y - 4 * s), (w - post - 8, y - 4 * s)])), w=2)
            f.cut(*[fn(ring(x, y, 2.4)) for x in [(post / 2, w - post / 2)[k] for k in nails]], w=2)
    crate(lambda g: move(g, 10, GROUND), 96, 96, 3, (0,))
    ang, w, h = 118, 112, 118
    low = w * math.sin(math.radians(ang)) - h * math.cos(math.radians(ang))
    crate(lambda g: move(rot(g, ang), 141, GROUND - low), w, h, 4)

    for x, y, r, a, lf in [(246, 128, 17, 40, 0), (228, 152, 17, 95, 0), (258, 158, 17, 10, 0), (216, 184, 17, 150, 0), (243, 186, 17, 60, 0), (273, 186, 17, -15, 1),
                           (205, 220, 16, 200, 0), (234, 221, 17, 20, 0), (265, 220, 17, 120, 0), (296, 221, 16, 75, 0), (327, 222, 16, -20, 1)]:
        apple(f, x, y, r, a, lf)

    # 小红花：两片叶子，红得看不见褶
    fx, fy = 268, 72
    f.put(strip(f'M{fx} {fy} Q{fx+3} {fy+22} {fx-6} {fy+58}', 4), gap=1.6)
    f.put(leaf(fx + 1, fy + 34, -30, 38, 18), L([(fx + 8, fy + 30), (fx + 29, fy + 18)]), gap=2)
    f.put(leaf(fx, fy + 38, 206, 38, 18), L([(fx - 7, fy + 34.6), (fx - 28, fy + 24)]), gap=2)
    head = P('M-7 8 L-24 0 L-27 -20 L-14 -17 L-8 -32 L2 -20 L14 -31 L17 -15 L29 -12 L22 5 L8 9 Z')
    f.put(move(head, fx, fy), gap=2.4)
    f.red(move(head.buffer(-3.2, **MITRE), fx, fy))
    f.cut(move(L('M0 5 L-15 -11 M0 5 L-6 -19 M0 5 L9 -18 M0 5 L19 -6'), fx, fy), w=2)

    # 酒壶：三瓣口
    j = lambda g: move(zoom(g, 1.2, 1.2), 378, GROUND)
    f.put(j(strip('M9 -112 C24 -140 47 -118 39 -90 C36 -80 30 -74 22 -70', 7)))
    f.put(j(P('M-17 0 L-17 -6 L-9 -12 C-22 -22 -32 -40 -32 -58 C-32 -76 -20 -85 -12 -93 L-9 -108 L-21 -121 L-5 -118 L4 -125 L15 -118 L11 -106 L12 -93 C20 -85 32 -76 32 -58 C32 -40 22 -22 9 -12 L17 -6 L17 0 Z')))
    f.cut(*[j(L([(-40, y), (40, y)])) for y in (-81, -68, -53, -42)], j(L([(-14, -94), (14, -94)])), j(L([(-20, -7), (20, -7)])))
    f.cut(j(zig(-33, 33, -65.5, -55.5, 7)), w=2.2)
    f.cut(*[j(L([(x, -40), (x * .34, -15)])) for x in (-25, -15, -5, 5, 15, 25)], w=2.2)
    f.cut(*[j(L([(x * .6, -92), (x, -82)])) for x in (-20, -12, -4, 4, 12, 20)], w=2.2)
    f.red(j(R(-40, -53, 80, 11)))
    return f


# ---------------- 缇缇：米奥蹲在工程师手记上，绷带一样的长带，她自己做的圣甲虫法杖 ----------------
def ribbon(f, front, back, w):
    """一条翻来翻去的带子：正面黑底两道长线，反面是一道道横纹。front / back 是一段段的弧线，从后往前画"""
    for d in back:
        g = strip(d, w); f.put(g, gap=1.8)
        f.cut(*[L([(x - 20 * math.cos(math.radians(a + 62)), y - 20 * math.sin(math.radians(a + 62))), (x + 20 * math.cos(math.radians(a + 62)), y + 20 * math.sin(math.radians(a + 62)))]) for x, y, a in along(d, step=9.5)[1:-1]], inside=g, w=2.2)
    for d in front:
        g = strip(d, w)
        if d == front[-1]:                                 # 带子的末端斜着剪一刀
            x, y, a = along(d, 40)[-1]; g = g.difference(move(rot(P([(-w * .75, -w), (w * .1, w), (w * 2, w), (w * 2, -w)]), a), x, y))
        f.put(g, gap=2)
        c = LineString(pts(d)); f.cut(c.parallel_offset(w * .17, 'left'), c.parallel_offset(w * .17, 'right'), inside=g, w=2)


def titi():
    f = Fig()
    def book(x, y, w, h, spine, a=0, ox=None):
        fn = lambda g: rot(g, a, (ox or x + w / 2, y + h))
        f.put(fn(R(x, y, w, h)), gap=2.2)
        s = (lambda u: x + u) if spine < 0 else (lambda u: x + w - u)
        f.cut(*[fn(L([(s(25), y + h * t), (s(w - 5), y + h * t)])) for t in (.36, .66)], w=2.2)
        f.cut(*[fn(L([(s(u), y), (s(u), y + h)])) for u in (8, 17)], w=2.4)
    book(192, 217, 184, 21, -1); book(206, 196, 152, 19, 1); book(198, 174, 168, 20, -1); book(222, 154, 134, 18, 1, -1.2, 340)

    # 尾巴搭在书外面
    f.put(taper('M314 144 C344 138 366 150 371 174 C375 194 370 208 384 218 C396 226 412 216 408 200', 17, 7), gap=2.6)
    f.cut(*[L(q) for q in ([(359, 164), (378, 154)], [(366, 178), (384, 173)], [(366, 193), (384, 193)], [(370, 208), (386, 201)], [(381, 224), (390, 208)])], w=2.6)
    # 米奥
    body = P('M250 153 L250 118 L247 100 L243 93 L233 91 L228 83 L229 77 L236 64 L238 50 L235 14 L256 41 L271 40 L289 12 L290 52 L286 72 L292 84 C314 96 328 122 328 153 Z')
    f.put(body)
    f.cut(L('M272 153 L275 128 L264 108'), L('M329 148 L284 148 C273 132 284 112 306 111'), w=2.8)
    f.cut(L('M244 48 L242.5 30 L252 45 M275 45 L283 29 L282.5 50'), w=2.2)
    f.cut(L('M240 71 L250 63 L261 68 L250 73.5 Z'), L('M228 83.5 L237 83.5 L242 79'), w=2)
    for k in range(3): f.cut(L([(240, 95 + k * 6.4), (300, 77 + k * 6.4)]), w=2.4)
    f.cut(*[L([(303 + 4.2 * k, 106 + 9 * k), (312 + 3.6 * k, 101 + 9 * k)]) for k in range(3)], w=2)
    f.cut(L('M261 153 L262 134'), w=2.2)
    f.red(P([(240, 95), (300, 77), (300, 89.8), (240, 107.8)]))

    # 法杖：圆头着地，杆子搁在书角上
    cx, cy, a = 58, 196, -15.4
    sh = lambda g: move(rot(g, a), cx, cy)
    f.put(sh(R(38, -5, 124, 10)), *[sh(L([(x, -6), (x, 6)])) for x in (66, 72, 120, 126)], gap=2.6)
    f.put(sh(P([(160, -7), (178, -12), (171, 0), (178, 12), (160, 7)])), gap=1.6)
    f.put(sh(P([(34, -12), (50, -8), (50, 8), (34, 12)])), sh(L([(42, -12), (42, 12)])), gap=2)
    f.put(C(cx, cy, 42).difference(C(cx, cy, 28)))
    for k in range(7):
        t = math.radians(a + 360 / 7 * (k + .5)); x, y = cx + 35 * math.cos(t), cy + 35 * math.sin(t)
        f.put(C(x, y, 8.8), ring(x, y, 4.2), gap=2, w=2.2)
    f.put(C(cx, cy, 26), gap=1)
    bug = lambda g: move(rot(g, a + 90), cx, cy)
    beetle = U(E(0, 4, 9, 12.5), P('M-7.5 -8 L-4.5 -15 L4.5 -15 L7.5 -8 Z'))
    f.red(C(cx, cy, 23.4).difference(bug(beetle).buffer(1.4)))
    f.cut(bug(L('M0 -6 V16 M-8.6 -5 H8.6')), bug(L('M-9 0 L-15.5 -5 L-14 -12 M9 0 L15.5 -5 L14 -12 M-9.5 5 L-18 5 M9.5 5 L18 5 M-7 12 L-13 17 M7 12 L13 17')), w=2.2)

    # 长带：从杖头上翻着升起来
    ribbon(f, ['M126 176 C98 168 54 140 61 117', 'M142 96 C150 80 120 56 62 62', 'M36 30 C60 8 104 10 160 32 L204 20'],
              ['M58 126 C62 104 120 112 142 90', 'M70 62 C40 64 26 44 40 26'], 15)
    ribbon(f, ['M340 162 C366 150 398 142 404 122', 'M356 84 C348 64 372 40 424 46'], ['M404 130 C406 104 362 108 356 78'], 15)
    return f


# ---------------- 摆渡人：渡船，和那把带锯齿、装着马达的船桨 ----------------
def ferry():
    f = Fig()
    # 桨：先画，尾巴压在船舷里面
    a = -24
    o = lambda g: move(rot(g, a), 62, 196)
    f.put(o(R(0, -5.5, 184, 11)))
    f.cut(*[o(L([(x, -6), (x + 9, 6)])) for x in (60, 68, 76, 100, 108, 116, 140, 148, 156)], w=2.4)
    blade = [(246, -16)]
    n = 9
    for i in range(n): x = 252 + i * 11.4; blade += [(x, -16), (x + 9.6, -26), (x + 11.4, -16)]
    tip = 252 + n * 11.4
    blade += [(tip + 8, -14), (tip + 16, -4), (tip + 14, 8), (tip + 4, 17)]
    for i in range(n): x = tip - i * 11.4; blade += [(x, 17), (x - 9.6, 27), (x - 11.4, 17)]
    blade += [(246, 17)]
    f.put(o(P(blade)))
    f.cut(o(L([(250, -10), (tip + 3, -10), (tip + 9, -2), (tip + 7, 6), (tip, 11), (250, 11)])), w=2.4)
    f.cut(o(L([(262, .5), (tip - 22, .5)])), *[o(ring(tip - 10, .5, 3.4))], w=2.4)
    # 前把手
    f.put(o(strip([(238, 18), (238, -44), (252, -52), (266, -44), (266, -22)], 7)), gap=2.4)
    motor = P([(176, -13), (190, -27), (228, -32), (250, -22), (254, 20), (240, 34), (196, 28), (178, 14)])
    f.put(o(motor))
    f.cut(o(L([(184, -10), (252, -16)])), o(ring(219, 8, 11)), o(L([(212, 8), (226, 8)])), o(L([(219, 1), (219, 15)])), *[o(L([(190, y), (202, y - .4)])) for y in (0, 7, 14, 21)], *[o(L([(236, y), (247, y)])) for y in (0, 7, 14)], w=2.2)
    f.red(o(C(219, 8, 8.6)))
    # 桨叉
    f.put(P([(186, 180), (189, 152), (178, 132), (184, 129), (193, 144), (203, 122), (209, 124), (198, 151), (201, 180)]), L([(186, 166), (202, 166)]), gap=2.4)

    top = 'M46 92 C48 130 70 170 122 176 L330 176 C362 172 384 150 396 112'
    bot = 'M24 96 C24 160 60 214 122 222 L330 222 C384 216 412 176 420 116'
    hull = P(pts(top) + pts(bot)[::-1])
    f.put(hull)
    f.cut(*between(top, bot, (.17, .32)), w=2.6)
    f.cut(*between(top, bot, (.55, .76), t0=.1, t1=.78), w=2.2)
    f.cut(*[L([(x, 192), (x, 200)]) for x in range(130, 330, 22)], w=2.2)
    # 船头的眼
    eye = P('M340 197 Q354 177 382 176 Q374 200 346 206 Z'); f.clear(eye.buffer(5)); f.cut(eye.exterior, ring(362, 189, 4.4), w=2.4)
    # 船尾翘起的三根
    for d in ('M31 98 C22 70 32 42 60 28', 'M37 97 C36 74 48 56 72 48', 'M43 96 C46 82 58 72 80 69'):
        f.put(taper(d, 8, 4.4), gap=1.8)
    f.put(P([(20, 88), (50, 84), (50, 98), (22, 102)]), L([(18, 93.5), (52, 90)]), gap=2)
    # 船头的卷
    f.put(taper('M408 122 C412 100 424 92 422 82 C418 72 404 78 408 88', 15, 5), gap=2.2)

    # 水：一排往前跑的浪
    n, w = 14, 408 / 14
    def wave(x):
        return move(zoom(P('M0 26 L0 21 C5 20 9 10 15 4 C20 -1 29 1 28.5 9 C28 15 21 16 20 11 C21 9 23 9 24 10 C24 6 20 5 18 9 C15 15 20 20 29.2 21 L29.2 26 Z'), w / 29.2, 1), x, 212)
    f.put(U([wave(16 + i * w) for i in range(n)]), gap=2.6)
    f.cut(L([(10, 235.4), (430, 235.4)]), w=2)
    return f


# ---------------- 佩里安德洛斯：做戏服的珍贵布匹，和纺它的棉花 ----------------
def peri():
    f = Fig()
    # 架子
    for x in (150, 312):
        f.put(P([(x - 9, 238), (x - 5, 44), (x + 5, 44), (x + 9, 238)]), L([(x, 60), (x, 230)]))
    f.put(P([(128, 30), (334, 30), (342, 37), (334, 44), (128, 44), (120, 37)]), *[L([(x, 30), (x, 44)]) for x in (134, 139, 323, 328)])

    def roll(x, y, r, turns=3):
        f.put(C(x, y, r), gap=2.4)
        N = turns * 30; q = lambda t: r - 5.5 - (r - 9) * t / N
        f.cut(LineString([(x + q(t) * math.cos(t / 30 * 2 * math.pi + 2.6), y + q(t) * math.sin(t / 30 * 2 * math.pi + 2.6)) for t in range(N + 1)]), w=2.6)
    roll(38, 207, 31); roll(103, 207, 31)
    # 最上面那卷的布头，拉起来搭过横杆
    top, bot = 'M70 118 C112 116 122 58 176 22 L186 22', 'M71 138 C128 136 146 78 186 46 L186 46'
    lead = P(pts(top) + pts(bot)[::-1]); f.put(lead, gap=2.4)
    f.cut(*between(top, bot, (.2, .8)), inside=lead, w=2.2)
    m = along('M71 128 C120 126 134 68 184 33', 17)
    f.cut(LineString([(x + (4.6 if i % 2 else -4.6) * -math.sin(math.radians(a)), y + (4.6 if i % 2 else -4.6) * math.cos(math.radians(a))) for i, (x, y, a) in enumerate(m)]), inside=lead, w=2.2)
    roll(70.5, 150, 31.5)

    # 垂下来的大幅：四道褶，每道褶的下摆各斜各的
    folds = [('M170 22 L186 104 L176 206', 'M208 22 L216 108 L204 224'), ('M208 22 L216 108 L204 224', 'M238 22 L252 110 L238 210'),
             ('M238 22 L252 110 L238 210', 'M270 22 L276 112 L272 226'), ('M270 22 L276 112 L272 226', 'M302 22 L294 108 L306 208')]
    for i, (a, b) in enumerate(folds):
        A, B = pts(a), pts(b); g = P(A + B[::-1]); f.put(g, gap=1.5)
        lift = lambda t0, t1: between(A, B, ())
        def across(t):                                     # 横在这道褶上的一条线，跟着褶子斜
            la, lb = LineString(A), LineString(B)
            p, q = la.interpolate(t, True), lb.interpolate(t, True); return (p.x, p.y), (q.x, q.y)
        for t in (.10, .60, .66, .84, .90): f.cut(L(list(across(t))), inside=g, w=2.2)
        # 中间一条锯齿，靠下摆一排短流苏
        (x0, y0), (x1, y1) = across(.80); (u0, v0), (u1, v1) = across(.70)
        k = 4; z = []
        for s in range(k + 1):
            p = s / k; z.append((x0 + (x1 - x0) * p, y0 + (y1 - y0) * p))
            if s < k: p = (s + .5) / k; z.append((u0 + (u1 - u0) * p, v0 + (v1 - v0) * p))
        f.cut(L(z), inside=g, w=2.2)
        (x0, y0), (x1, y1) = across(.93); (u0, v0), (u1, v1) = across(1)
        f.cut(*[L([(x0 + (x1 - x0) * p, y0 + (y1 - y0) * p), (u0 + (u1 - u0) * p, v0 + (v1 - v0) * p + 2)]) for p in (.2, .4, .6, .8)], inside=g, w=2)
        f.cut(*between(A, B, (.5,) if i % 2 else (.36, .68), t0=.13, t1=.55), inside=g, w=2.2)
        (x0, y0), (x1, y1) = across(.60); (u0, v0), (u1, v1) = across(.66)
        f.red(P([(x0, y0), (x1, y1), (u1, v1), (u0, v0)]).intersection(g))

    # 棉花
    f.put(taper('M384 238 C380 190 392 130 377 74', 7, 4), gap=2)
    f.put(taper('M385 196 C398 186 406 176 403 166', 5, 3.4), gap=0)
    f.put(taper('M385 170 C372 160 362 152 356 142', 5, 3.4), gap=0)
    f.black = [U(f.black[-3:])] + f.black[:-3]
    def boll(x, y, r, a=0):
        """棉桃：棉絮留白，只勾一圈黑；底下是深色的萼片"""
        fn = lambda g: move(rot(zoom(g, r), a), x, y)
        f.hole(fn(U(E(0, -.5, .7, .66), E(-.68, .14, .58, .62), E(.68, .14, .58, .62))), gap=3)
        for g in (E(0, -.5, .7, .66), E(-.68, .14, .58, .62), E(.68, .14, .58, .62), E(0, .3, .54, .6)):
            g = fn(g); f.hole(g); f.put(g.difference(g.buffer(-2.6)), gap=0)
        for d in ('M0 1.7 C-.8 1.7 -1.5 1.2 -1.7 .1 L-1.05 .62 L-.62 .5 L-.34 1.02 Z', 'M0 1.7 C.8 1.7 1.5 1.2 1.7 .1 L1.05 .62 L.62 .5 L.34 1.02 Z', 'M-.42 1.62 L0 .62 L.42 1.62 L0 1.78 Z'): f.put(fn(P(d)), gap=1.8)
    boll(376, 44, 19, -4); boll(404, 142, 16, 12); boll(350, 120, 15, -10)
    for x, y, a in ((384, 214, 28), (384, 222, 200)):
        d = P('M0 0 L10 -9 L22 -15 L24 -7 L38 -6 L28 1 L34 11 L20 8 L10 8 Z')
        f.put(move(rot(zoom(d, .95), a - 40 if a < 90 else a - 10), x, y), move(rot(L('M4 0 L30 -3 M12 -1 L20 -10 M14 -1 L26 7'), a - 40 if a < 90 else a - 10), x, y), gap=2, w=2)
    return f


# ---------------- 调香师：米诺斯古典样子的双耳花瓶，插着波罗尼；一直带着的香氛瓶，一盒香丸 ----------------
def perfumer():
    f = Fig()
    X = 214
    def flower(x, y, r, a=0):
        petal = P('M0 0 C-.34 -.28 -.46 -.62 0 -1.06 C.46 -.62 .34 -.28 0 0 Z')
        g = U([move(rot(zoom(petal, r), a + 90 * k), x, y) for k in range(4)])
        f.put(g.buffer(-.2), gap=2.2)
        f.cut(*[move(rot(L([(0, -r * .34), (0, -r * .8)]), a + 90 * k), x, y) for k in range(4)], w=2)
        f.put(C(x, y, r * .23), gap=2)
    def bell(x, y, a, r=9):
        f.put(move(rot(P(f'M-2 0 L2 0 C{r*.9} {r*.3} {r*.8} {r*1.1} {r*.95} {r*1.7} L{r*.4} {r*1.35} L0 {r*1.8} L{-r*.4} {r*1.35} L{-r*.95} {r*1.7} C{-r*.8} {r*1.1} {-r*.9} {r*.3} -2 0 Z'), a), x, y), move(rot(L([(0, r * .3), (0, r * 1.2)]), a), x, y), gap=2, w=2)
    stems = ['M206 112 C196 70 130 40 40 62', 'M209 112 C200 60 170 30 118 22', 'M214 112 C212 70 206 50 200 30', 'M219 112 C224 64 250 34 292 26', 'M222 112 C232 76 290 46 384 58',
             'M203 114 C180 92 120 92 70 118', 'M225 114 C248 94 300 90 350 112']
    for i, d in enumerate(stems):
        f.under(taper(d, 4.4, 3), gap=0)
    f.black = [U(f.black)]
    for i, d in enumerate(stems):
        a = along(d, step=17.5)
        for k, (x, y, t) in enumerate(a[2:-1]):
            if i == 2 and k > 2: continue
            for s in (-1, 1):
                f.put(leaf(x, y, t + s * 42, 19 if i < 5 else 17, 8), gap=1.3)
    for x, y, r, a in ((36, 64, 27, 20), (112, 32, 25, 40), (201, 34, 27, 5), (298, 33, 25, 30), (394, 62, 27, 10), (150, 66, 17, 15), (262, 64, 17, 35)):
        flower(x, y, r, a)
    for x, y, a in ((66, 118, 20), (354, 111, -20), (92, 62, 12), (330, 58, -8)): bell(x, y, a, 11)

    # 花瓶
    v = lambda g: move(g, X, GROUND)
    for s in (1, -1):
        h = strip('M12 -112 C34 -122 54 -112 50 -90 L44 -76', 7.5)
        f.put(v(h if s > 0 else flip(h, 0)))
    f.put(v(P('M-24 0 L-24 -7 L-12 -13 C-34 -26 -50 -44 -50 -62 C-50 -80 -26 -86 -18 -94 L-15 -114 L-25 -120 L-25 -128 L25 -128 L25 -120 L15 -114 L18 -94 C26 -86 50 -80 50 -62 C50 -44 34 -26 12 -13 L24 -7 L24 0 Z')))
    f.cut(*[v(L([(-60, y), (60, y)])) for y in (-120, -94.5, -78, -53, -44)], v(L([(-24, -7), (24, -7)])))
    f.cut(*[v(L(q)) for q in key(-50, 50, -73, -58, 6)], w=2.4)
    f.cut(*[v(L([(x, -42), (x * .36, -15)])) for x in (-32, -19, -6.4, 6.4, 19, 32)], w=2.4)
    f.cut(*[v(L([(x * .55, -93), (x, -79)])) for x in (-29, -17.5, -6, 6, 17.5, 29)], w=2.2)
    f.cut(v(zig(-14, 14, -111, -100, 3)), w=2.2)
    f.red(v(R(-60, -53, 120, 9)))

    # 香氛瓶
    b = lambda g: move(g, 334, GROUND)
    f.put(b(P('M-22 0 L-34 -22 L-26 -52 L-10 -62 L10 -62 L26 -52 L34 -22 L22 0 Z')))
    f.cut(b(L('M-34 -22 L-12 -30 L12 -30 L34 -22 M-12 -30 L-10 -62 M12 -30 L10 -62 M-12 -30 L-14 0 M12 -30 L14 0')), w=2.4)
    f.put(b(R(-8, -73, 16, 8)), gap=2)
    f.put(b(P('M0 -100 L11 -88 L6 -76 L-6 -76 L-11 -88 Z')), b(L('M-11 -88 L11 -88 M0 -100 L-3 -88 M0 -100 L3 -88')), gap=2, w=2)
    # 香丸盒：盖子往后掀着
    c = lambda g: move(g, 88, GROUND)
    f.put(c(P([(-40, -30), (-52, -72), (32, -72), (44, -30)])), c(L([(-33, -36), (-43, -65), (26, -65), (34, -36)])), w=2.4)
    for k in range(5): f.put(c(C(-28 + 15 * k, -36, 6.6)), c(L(f'M{-31.4+15*k} -36 A3.6 3.6 0 0 1 {-28+15*k} -39.6')), gap=2, w=2)
    f.put(c(P([(-42, 0), (-42, -29), (46, -29), (46, 0)])), c(L([(-42, -22), (46, -22)])), c(L([(-42, -7), (46, -7)])), c(zig(-42, 46, -18.5, -10.5, 8)), gap=2.6, w=2.2)
    return f


ALL = dict(帕拉斯=pallas, 缇缇=titi, 摆渡人=ferry, 佩里安德洛斯=peri, 调香师=perfumer)

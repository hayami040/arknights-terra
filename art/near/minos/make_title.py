"""标题字“米诺斯”，自己画的刻石字：笔画细而硬，两头带凿出来的小方脚，中间一道棱，左上半边亮、右下半边暗（卡第 8 节）。
米上面两点是一对弯牛角（国徽两边的角）；诺沉下去一截，草字头的横伸到斯的左竖上。用法：python3 art/near/minos/make_title.py → title.svg"""
import math, pathlib
LIT, DIM = [], []; U = (-.5, -.87)          # 光从左上来：面朝它的半边亮


def quad(pts): return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'Z'
def put(a, nx, ny): (LIT if nx * U[0] + ny * U[1] > 0 else DIM).append(quad(a))


def bar(p, q, w, s=1, e=1, foot=.62):
    """直笔：s、e 是两头要不要脚"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); n = (-d[1], d[0]); h = w / 2; f = w * .55; P = lambda t, v: (p[0] + d[0] * t + n[0] * v, p[1] + d[1] * t + n[1] * v)
    for sg in (1, -1):
        a = [P(0, 0)] + ([P(0, sg * h * (1 + foot)), P(f * .22, sg * h * (1 + foot)), P(f, sg * h)] if s else [P(0, sg * h)]) + ([P(L - f, sg * h), P(L - f * .22, sg * h * (1 + foot)), P(L, sg * h * (1 + foot))] if e else [P(L, sg * h)]) + [P(L, 0)]; put(a, n[0] * sg, n[1] * sg)


def curve(P0, P1, P2, P3, w0, w1, n=22, foot=0, tail=0):
    """弯笔：三次曲线，粗细从 w0 到 w1；foot 起笔带脚，tail 收笔带脚"""
    C = []; T = []
    for i in range(n + 1): t = i / n; u = 1 - t; C.append(tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(P0, P1, P2, P3))); T.append(tuple(3 * u * u * (b - a) + 6 * u * t * (c - b) + 3 * t * t * (d - c) for a, b, c, d in zip(P0, P1, P2, P3)))
    L = [0]
    for a, b in zip(C, C[1:]): L.append(L[-1] + math.dist(a, b))
    def half(i): t = i / n; h = (w0 + (w1 - w0) * t) / 2; a = L[i] / (w0 * .6); b = (L[-1] - L[i]) / max(w1 * .6, 1); return h * (1 + foot * max(0, 1 - a) + tail * max(0, 1 - b))
    mean = [sum(v) for v in zip(*((-t[1] / (math.hypot(*t) or 1), t[0] / (math.hypot(*t) or 1)) for t in T))]
    for sg in (1, -1):
        E = []
        for i in range(n + 1): a = T[i]; l = math.hypot(*a) or 1; h = half(i); E.append((C[i][0] - a[1] / l * sg * h, C[i][1] + a[0] / l * sg * h))
        put(C + E[::-1], mean[0] * sg, mean[1] * sg)


V, H = 88, 68
def mi(x, y):
    p = lambda a, b: (x + a, y + b)
    bar(p(40, 452), p(840, 452), H); curve(p(398, 418), p(250, 420), p(120, 330), p(112, 60), 118, 6); curve(p(482, 418), p(630, 420), p(760, 330), p(768, 60), 118, 6)
    curve(p(414, 486), p(350, 660), p(220, 790), p(44, 872), 78, 60, tail=.5); curve(p(466, 486), p(530, 660), p(660, 790), p(836, 872), 78, 60, tail=.5); bar(p(440, 40), p(440, 900), V)
def nuo(x, y, reach):
    p = lambda a, b: (x + a, y + b)
    curve(p(96, 40), p(140, 80), p(180, 130), p(204, 178), 50, 84); bar(p(20, 318), p(214, 318), H, 1, 0); bar(p(190, 284), p(190, 800), V, 0, 0); curve(p(190, 792), p(230, 780), p(262, 748), p(312, 682), 74, 16)
    bar(p(322, 152), (reach, y + 152), H, 1, 0); bar(p(478, 30), p(478, 274), V * .92); bar(p(738, 30), p(738, 274), V * .92); bar(p(330, 398), p(900, 398), H); curve(p(596, 300), p(560, 500), p(470, 660), p(300, 770), 84, 34, foot=.4)
    bar(p(488, 560), p(488, 880), V * .92, 0, 1); bar(p(820, 560), p(820, 880), V * .92, 0, 1); bar(p(452, 578), p(856, 578), H, 0, 0); bar(p(488, 806), p(820, 806), H, 0, 0)
def si(x, y):
    p = lambda a, b: (x + a, y + b)
    bar(p(20, 178), p(484, 178), H); bar(p(130, 40), p(130, 656), V * .92, 1, 0); bar(p(374, 40), p(374, 656), V * .92, 1, 0); bar(p(130, 330), p(374, 330), H * .92, 0, 0); bar(p(130, 482), p(374, 482), H * .92, 0, 0); bar(p(0, 650), p(504, 650), H)
    curve(p(166, 706), p(150, 780), p(100, 840), p(24, 886), 78, 26); curve(p(322, 706), p(342, 760), p(378, 806), p(428, 846), 48, 80)
    curve(p(912, 48), p(820, 110), p(720, 140), p(596, 150), 80, 60, foot=.4); curve(p(600, 126), p(606, 480), p(606, 720), p(520, 900), 88, 30); bar(p(600, 420), p(950, 420), H, 0, 1); bar(p(786, 420), p(786, 900), V, 0, 1)


mi(20, 20); X = 1880; nuo(930, 92, X + 130); si(X, 20)
W = X + 980
pathlib.Path(__file__).with_name('title.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 1000" fill="currentColor">\n' + ''.join(f'<path data-color="{c}" d="{d}"/>\n' for c, D in (('#a7a3b4', DIM), ('#f1ecdf', LIT)) for d in D) + '</svg>\n'); print(W, len(LIT), len(DIM))

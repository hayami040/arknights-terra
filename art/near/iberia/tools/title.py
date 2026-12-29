"""生成标题字 title.svg：伊比利亚。细高的字，四个字的水线对齐；水上是带旧金的白，水下换成海青，一截一截错开，越往下越碎。
笔画全是自己排的凸多边形。跑法：art/r.sh art/near/iberia/tools/title.py"""
import math
W0, GAP, WL = 470, 205, 655          # 每个字多宽、字距、水线高度
TOP, SUB = '#f1ead2', ['#8fc0c2', '#7fb3b7', '#6fa4aa', '#669da5', '#5b939b']


def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def bar(x0, x1, y, t, cl=0, cr=16): return [(x0, y), (x1, y), (x1 - cr, y + t), (x0 + cl, y + t)]          # 横：右端收一个小斜切
def post(x, w, y0, y1, c=18): return [(x, y0 + c), (x + w, y0), (x + w, y1), (x, y1)]                    # 竖：顶上斜切
def strip(P, wd):
    """沿折线的一笔，wd 是每个点的宽度；拆成一段段凸四边形"""
    o = []
    L, R = [], []
    for i, (x, y) in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l; w = wd[i] / 2; L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    for i in range(len(P) - 1): o.append([L[i], L[i + 1], R[i + 1], R[i]])
    return o
def bez(a, b, c, d, n=22): return [tuple((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * c[i] + t ** 3 * d[i] for i in (0, 1)) for t in (j / n for j in range(n + 1))]
def lin(a, b, n): return [a + (b - a) * i / n for i in range(n + 1)]


V, H = 58, 36          # 竖粗、横细
YI = [post(78, V, 235, 1000)] + strip(bez((178, 0), (150, 120), (90, 250), (0, 345)), lin(56, 22, 22)) \
   + [bar(212, 420, 96, H, 0, 0), [(420, 96), (442, 96), (442, 560), (398, 560), (398, 132)][0:4], rect(388, 96, 438, 560), bar(172, 470, 306, H, 14, 20), bar(212, 438, 524, H, 0, 0)] \
   + strip(bez((306, 100), (306, 440), (306, 760), (168, 1000)), lin(54, 20, 22))
YI = [p for i, p in enumerate(YI) if len(p) == 4 or i != 0]
BI = [post(28, V, 40, 905), bar(80, 214, 372, H, 0, 16)] + strip(bez((20, 962), (80, 925), (160, 880), (232, 800)), lin(62, 16, 22)) \
   + [post(262, V, 0, 905)] + strip(bez((291, 860), (291, 965), (320, 968), (386, 968)), lin(V, 46, 22)) + strip(bez((380, 968), (446, 968), (448, 940), (454, 775)), lin(46, 14, 22)) + strip(bez((462, 230), (420, 320), (370, 390), (300, 440)), lin(54, 18, 22))
LI = strip(bez((236, 18), (180, 58), (110, 84), (30, 98)), lin(50, 18, 22)) + [bar(0, 286, 226, H, 12, 18), rect(118, 70, 118 + V, 1000)] + strip(bez((140, 262), (118, 400), (70, 520), (0, 610)), lin(46, 14, 22)) + strip(bez((168, 300), (200, 380), (240, 440), (284, 486)), lin(20, 46, 22)) \
   + [post(322, 46, 150, 640), post(412, V, 0, 930)] + strip(bez((441, 900), (441, 975), (430, 990), (346, 968)), lin(V, 16, 22))
def needle(x0, x1, y, t): m = (x0 + x1) / 2; return [[(x0, y), (m, y - t / 2), (x1, y), (m, y + t / 2)]]          # “亚”的长横：两头收尖，像罗盘的指针
YA = needle(-46, 516, 58, 62) + [rect(140, 66, 140 + V, 900), rect(272, 66, 272 + V, 900)] + strip(bez((34, 300), (58, 400), (84, 510), (92, 640)), lin(22, 54, 22)) + strip(bez((452, 296), (436, 410), (410, 520), (378, 640)), lin(56, 16, 22)) + needle(-34, 504, 905, 74)


def clip(p, y0, y1):
    for s, yy in ((1, y0), (-1, y1)):
        q = []
        for i in range(len(p)):
            a, b = p[i], p[(i + 1) % len(p)]; fa, fb = s * (a[1] - yy), s * (b[1] - yy)
            if fa >= 0: q.append(a)
            if fa * fb < 0: t = fa / (fa - fb); q.append((a[0] + (b[0] - a[0]) * t, yy))
        p = q
        if len(p) < 3: return []
    return p


def cut(G, y):
    """这一行上所有笔画占的区间，并在一起"""
    I = []
    for p in G:
        xs = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(p, p[1:] + p[:1]) if (a[1] - y) * (b[1] - y) < 0]
        if len(xs) >= 2: I.append([min(xs), max(xs)])
    I.sort(); o = []
    for a, b in I:
        if o and a <= o[-1][1] + .5: o[-1][1] = max(o[-1][1], b)
        else: o.append([a, b])
    return o


def wave(t): return (5 + 13 * t) * math.sin(2 * math.pi * (1.1 * t + 1.9 * t * t) + .4) + 5          # t 是水下的深浅 0～1：越深晃得越厉害、越密
def gap(t): f = (t * 7.5) % 1; return t > .30 and f < .10 + .46 * (t - .30)                           # 三成深以下开始断，断口越来越宽


pad = 60; top = []; sub = [[] for _ in SUB]; h = 3.
for g, G in enumerate((YI, BI, LI, YA)):
    ox = pad + g * (W0 + GAP); top += [[(x + ox, y) for x, y in q] for q in (clip(p, 0, WL) for p in G) if q]; y = WL + 9
    while y < 1000:
        t = (y - WL) / (1000 - WL)
        if not gap(t): sub[min(int(t * len(SUB)), len(SUB) - 1)] += [(a + ox + wave(t), b + ox + wave(t), y) for a, b in cut(G, y + h / 2)]
        y += h
w = pad * 2 + 4 * W0 + 3 * GAP; f = lambda q: ' '.join(f'{x:.1f},{y:.1f}' for x, y in q)
body = [f'<polygon fill="{TOP}" points="{f(q)}"/>' for q in top] + [f'<path data-color="{c}" fill="{c}" d="' + ''.join(f'M{a:.1f} {y:.1f}H{b:.1f}V{y + h:.1f}H{a:.1f}Z' for a, b, y in S) + '"/>' for c, S in zip(SUB, sub)]
open('art/near/iberia/title.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 1000">\n' + '\n'.join(body) + '\n</svg>\n'); print('title.svg', w, len(body))

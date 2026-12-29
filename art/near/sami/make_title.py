"""画“萨米”两个字：竖排，长在林子里的宋体。横细竖粗；草字头往上分叉成一对角，转弯都是硬折；米的中竖往下拉长变淡，像水里的倒影；右侧挂几根霜针。"""
import math, random
R = random.Random(4); OUT = []; W, H = 1000, 2560
f = lambda P: ' '.join(f'{"M" if i == 0 else "L"}{x:.1f} {y:.1f}' for i, (x, y) in enumerate(P)) + ' Z'
def add(P, col=None): OUT.append(f'<path d="{f(P)}"' + (f' data-color="{col}"' if col else '') + '/>')
def rib(P, w):
    """折线变粗细：P 点，w 每点的宽；转角硬折"""
    n = len(P); L = []; Q = []
    for i in range(n):
        a = P[max(0, i - 1)]; b = P[min(n - 1, i + 1)]; d1 = (P[i][0] - a[0], P[i][1] - a[1]) if i else None; d2 = (b[0] - P[i][0], b[1] - P[i][1]) if i < n - 1 else None; u = lambda d: (d[0] / math.hypot(*d), d[1] / math.hypot(*d))
        if d1 and d2: p, q = u(d1), u(d2); t = (p[0] + q[0], p[1] + q[1]); t = u(t); s = 1 / max(.55, t[0] * p[0] + t[1] * p[1])
        else: t = u(d1 or d2); s = 1
        nx, ny = -t[1] * w[i] / 2 * s, t[0] * w[i] / 2 * s; L.append((P[i][0] + nx, P[i][1] + ny)); Q.append((P[i][0] - nx, P[i][1] - ny))
    return L + Q[::-1]
def hb(x0, x1, y, t=26, cap=1.):
    """宋体的横：细，右头一个三角"""
    c = 62 * cap; add([(x0, y - t * .35), (x0 + 16, y - t / 2), (x1 - c * 1.5, y - t / 2), (x1 - c * .62, y - t / 2 - c * .72), (x1 + c * .30, y - t * .1), (x1 + c * .22, y + t / 2), (x0 + 8, y + t / 2)])
def vb(x, y0, y1, w, foot=0):
    """宋体的竖：粗，头上一个斜切的角"""
    add([(x - w / 2 - 20, y0), (x - w * .1, y0 + 4), (x + w / 2 + 6, y0 + 34), (x + w / 2, y0 + 62), (x + w / 2, y1 - foot), (x + w * .1, y1), (x - w / 2, y1 - foot * .5 - 12), (x - w / 2, y0 + 52)])
def frost(x, y0, y1, n, L=46, sg=1):
    """右侧挂的霜针"""
    y = y0
    while y < y1:
        m = R.randint(1, 4)
        for j in range(m): l = L * R.uniform(.35, 1.2) * (1 - .18 * j); h = R.uniform(4, 8); add([(x - 4 * sg, y - h), (x + l * sg, y - l * .42), (x - 4 * sg, y + h * .8)]); y += R.uniform(11, 20)
        y += R.uniform(40, 130)
def twig(P, w): add(rib(P, w))
# —— 萨 ——  草字头：横加两竖，竖往上长成一对角
hb(70, 905, 470, 26)
for s, x in ((-1, 345), (1, 655)):
    X = lambda d: x + s * d
    twig([(X(-4), 562), (X(-2), 470), (X(8), 372), (X(66), 290), (X(74), 196), (X(150), 112), (X(158), 14)], [70, 66, 60, 50, 42, 30, 10])
    twig([(X(66), 292), (X(4), 226), (X(0), 142), (X(-34), 92)], [40, 30, 22, 7])
    twig([(X(75), 200), (X(26), 142), (X(30), 62)], [30, 20, 6])
    twig([(X(112), 154), (X(196), 160), (X(228), 110)], [28, 20, 6])
    twig([(X(38), 330), (X(140), 326), (X(204), 264), (X(206), 216)], [34, 28, 20, 6])
# 左耳
vb(158, 628, 1268, 78, 26)
add([(150, 628), (372, 628), (400, 602), (438, 640), (418, 668), (330, 830), (404, 896), (430, 966), (416, 1046), (366, 1092), (300, 1098), (268, 1052), (322, 1050), (350, 1010), (350, 950), (318, 890), (236, 838), (232, 822), (342, 654), (150, 654)])
# 产
twig([(688, 604), (716, 640), (728, 694)], [16, 56, 40]); hb(474, 940, 708, 24, .92)
twig([(572, 736), (612, 788), (628, 846)], [14, 54, 34]); twig([(846, 734), (812, 800), (764, 858)], [56, 38, 10]); hb(520, 948, 884, 24, .92)
twig([(556, 880), (552, 1010), (518, 1130), (454, 1226), (392, 1284)], [74, 70, 54, 34, 6])
# —— 米 ——
o = 1330
twig([(262, o + 96), (330, o + 190), (362, o + 300)], [16, 72, 44]); twig([(764, o + 84), (716, o + 190), (634, o + 304)], [74, 54, 10]); hb(64, 912, o + 372, 28, 1.05)
vb(500, o + 6, o + 1010, 88, 0)
twig([(470, o + 384), (400, o + 520), (290, o + 640), (170, o + 736), (62, o + 796)], [44, 58, 50, 36, 6])
add([(536, o + 384), (560, o + 380), (650, o + 520), (760, o + 634), (870, o + 712), (968, o + 752), (964, o + 776), (850, o + 806), (820, o + 812), (720, o + 720), (620, o + 590)])
frost(196, 690, 1230, 9, 44); frost(543, o + 60, o + 330, 5, 38); frost(543, o + 470, o + 990, 10, 48); frost(588, 910, 1060, 4, 38)
# 倒影：中竖和左耳的竖往下变淡
for i in range(9): y0 = o + 1002 + i * 26; q = i / 8; col = '#' + ''.join(f'{round(u + (v - u) * q ** .8):02x}' for u, v in zip((200, 208, 222), (66, 86, 112))); w = 86 - 5.6 * i; j = R.uniform(-4, 4); add([(500 - w / 2 + j, y0), (500 + w / 2 + j, y0 + 2), (500 + w / 2 - 3 + j, y0 + 27), (500 - w / 2 + 3 + j, y0 + 27)], col)
for x, y, h in ((210, o + 800, 120), (806, o + 822, 128), (330, o + 700, 150), (690, o + 760, 160)): add([(x - 7, y), (x + 7, y), (x + 4, y + h), (x - 4, y + h)], '#50637f')
# 树叶间漏在字上的斑：同一笔里深浅不匀
def dap(x0, x1, y0, y1, n, c):
    for _ in range(n): x, y = R.uniform(x0, x1), R.uniform(y0, y1); a = R.uniform(-.5, .5); L, h = R.uniform(16, 40), R.uniform(5, 12); P = [(-L, 0), (-L * .3, -h), (L * .6, -h * .7), (L, h * .2), (L * .1, h)]; SP.append(([(x + X * math.cos(a) - Y * math.sin(a), y + X * math.sin(a) + Y * math.cos(a)) for X, Y in P], c))
SP = []; dap(130, 186, 720, 1230, 9, '#a9b7ca'); dap(470, 532, o + 60, o + 340, 5, '#a9b7ca'); dap(470, 532, o + 420, o + 960, 11, '#a9b7ca'); dap(530, 580, 910, 1080, 4, '#a9b7ca'); dap(640, 860, o + 500, o + 740, 7, '#b4c0d0'); dap(300, 420, o + 500, o + 640, 3, '#b4c0d0')
# 斑只能落在笔画里：用多边形求交
from shapely.geometry import Polygon
from shapely.ops import unary_union
import re
polys = [Polygon([(float(a), float(b)) for a, b in re.findall(r'[ML]([-\d.]+) ([-\d.]+)', s)]).buffer(0) for s in OUT if 'data-color' not in s]; U = unary_union(polys)
for P, c in SP:
    q = Polygon(P).buffer(0).intersection(U)
    for g in (getattr(q, 'geoms', None) or [q]):
        if g.area > 60 and g.geom_type == 'Polygon': add(list(g.exterior.coords)[:-1], c)
open('art/near/sami/title.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="currentColor">\n' + '\n'.join(OUT) + '\n</svg>\n'); print(len(OUT))

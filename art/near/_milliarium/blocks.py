"""试镜头用的粗体块，只看大小、位置、谁是主角。弯梁所在的穹顶面写在 dome()，搭城的人和上色都照它"""
import math, random
from citykit import M, poly
PAL = {'milliarium': ('#5a6c70', '#101c20', '#e8d488'), 'can_w': ('#3b5257', '#16262b', '#e8d488'), 'can_n': ('#3b5257', '#16262b', '#e8d488')}
HD, AD = .48, .98; RS = (AD * AD + HD * HD) / (2 * HD)
dome = lambda p: math.sqrt(max(RS * RS - p * p, 0)) - (RS - HD)          # 离圆心 p 处穹顶多高


def milliarium(m):
    r = random.Random(5); m.prism('deep', poly(48, 1.0), -.3, .035); m.wall('wall', poly(48, 1.0), .03, .035, .03); T = (-.35, .30); B = (.42, -.40)
    A = -.42; ca, sa = math.cos(A), math.sin(A)
    for c in (-.76, -.50, .16, .43, .69):          # 弯梁：平行的五道，从左上往右下斜着跨过穹顶（照 Avg_27_i38）
        w = math.sqrt(1.05 ** 2 - c * c); P = []
        for j in range(33): s = -1 + j / 16; X = s * w; Y = c + .06 * (1 - s * s); x, y = X * ca - Y * sa, X * sa + Y * ca; P.append((x, y, max(dome(math.hypot(x, y)), -.10)))
        for p, q in zip(P, P[1:]): m.beam('deep', p, q, .036, .03)
    def road(P, w): [m.beam('glow', (*a, .036), (*b, .036), w, .008) for a, b in zip(P, P[1:])]
    road([(.03, .07), B, (.70, -.68)], .022)
    for (cx, cy), n, R0 in ((T, 11, .42), (B, 8, .30)):
        m.prism('wall', poly(20, .07, 0, cx, cy), .03, .05)
        for i in range(n): a = 2 * math.pi * i / n + .2; L = R0 * r.uniform(.7, 1.15); f = r.uniform(.05, .11); road([(cx + math.cos(a) * t * L - math.sin(a) * math.sin(t * 7 + i) * f * t, cy + math.sin(a) * t * L + math.cos(a) * math.sin(t * 7 + i) * f * t) for t in [k / 10 for k in range(2, 11)]], .012)
        for q in (.18, .30, .42): R_ = R0 * q * 2; road([(cx + R_ * (1 + .12 * math.sin(5 * t + q * 9)) * math.cos(t), cy + R_ * (1 + .12 * math.sin(5 * t + q * 9)) * math.sin(t)) for t in [k * 2 * math.pi / 28 for k in range(29)]], .010)
    m.prism('snow', poly(8, .05, 0, *T), .04, .20, .45); m.prism('snow', poly(8, .024, 0, *T), .20, .38, .12); m.wall('wall', poly(24, .11, 0, 0, .17), .03, .06, .3)
    for _ in range(2600):
        a, p = r.uniform(0, 6.283), math.sqrt(r.random()) * .93; x, y = p * math.cos(a), p * math.sin(a); d = min(math.hypot(x - T[0], y - T[1]) / .42, math.hypot(x - B[0], y - B[1]) / .32); hi = d < 1.0 and r.random() < .10 and p < .8; h = r.uniform(.07, .15) if hi else r.uniform(.025, .05); w = r.uniform(.018, .034)
        if math.hypot(x - T[0], y - T[1]) > .1: m.box('wall', x, y, .03, w, w, h * (1 - .4 * p)); r.random() < .16 and m.box('glow', x, y - w * .52, .035, w * .6, .003, h * .4)

"""维谢海姆：主体是夕照厅。照官方图 Avg_bg_28_g7/g8 搭：黑石台阶 → 短粗的脚 → 倒扣的百叶钟 → 两层竖管的退台 → 顶上五根高低错开的方柱；外面离开一小段包着弧形的半透明板，红的透光、灰蓝的不透。四周是四层石头公寓围成的街块。
全城先在自己的坐标里搭（观众正对 -Y，太阳在 +Y），最后整个转 -17 度，这样南北向的巷子正好顺着太阳，光漏得下来。"""
from citykit import *
TURN = math.radians(-17)
# —— 推进用的副本改过这里（近景成品没动）：正中那片大红板走近了会见格子，从第 3 档起一档比一档匀，第 4、5 档加细竖棱。
# 深浅差留几成：第 1、2 档十成，第 3 档七成半，第 4 档四成半，第 5 档一成半。别的板、别的东西、取随机数的次数都没变
import sys as _sys
_tag = _sys.argv[_sys.argv.index('--tag') + 1] if '--tag' in _sys.argv else '1'
EVEN = {'3': .75, '4': .45, '5': .15}.get(_tag, 1.0)
def _toward(a, b, k): f = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]; return '#' + ''.join('%02x' % round(y + (x - y) * k) for x, y in zip(f(a), f(b)))
MAT = {'hull': ('#3a3238', .85, 0), 'rib': ('#4a4046', .85, 0), 'rimw': ('#a8988c', .7, 0), 'deck': ('#38323a', .8, 0), 'seam': ('#16131a', .95, 0),
       'pave': ('#25222b', .55, 0), 'pave2': ('#302c36', .50, 0), 'pave3': ('#1b1920', .40, 0), 'pool': ('#6c6a7a', .16, 0), 'kerb': ('#5c5660', .8, 0), 'hedge': ('#2b3329', .95, 0), 'leaf': ('#5a3a30', .95, 0),
       'refl': ('#40222a', .35, .10), 'refl2': ('#52282b', .35, .13), 'post': ('#2f2a30', .7, 0), 'white': ('#f0e6da', .6, 2.3),
       'step': ('#2c2932', .75, 0), 'stepl': ('#55505c', .7, 0), 'butt': ('#7a7682', .7, 0), 'foot': ('#2a2630', .8, 0), 'louv': ('#7a7480', .7, 0), 'warm': ('#b4623e', .7, .42),
       'conc': ('#85838d', .75, 0), 'concl': ('#a8a5ad', .7, 0), 'core': ('#1e1b22', .85, 0), 'roof1': ('#3b3843', .8, 0), 'pipe': ('#74727f', .6, 0), 'pipeh': ('#a19fab', .55, 0), 'cap': ('#8e878c', .6, 0), 'slit': ('#bd7348', .7, .46),
       'pil': ('#7f7d88', .65, 0), 'pil2': ('#605e6a', .65, 0),
       'r0': ('#e08a60', .5, .60), 'r1': ('#d4604a', .5, .56), 'r2': ('#cc5444', .5, .48), 'r3': ('#c04a3e', .5, .39), 'r4': ('#ae3e38', .5, .31), 'r5': ('#963636', .5, .23), 'r6': ('#803036', .5, .17), 'r7': ('#744058', .5, .14),
       'm0': ('#b48a9c', .45, .13), 'm1': ('#9c6c84', .45, .12), 'm2': ('#84526a', .45, .11), 'mg': ('#6a4256', .5, .10),
       'rg': ('#8a342f', .6, .26), 'redge': ('#d0584a', .5, .5), 'rback': ('#6e2c30', .6, .14), 'rback2': ('#5a262c', .6, .09), 'rrim': ('#e0a090', .55, .06),
       'g0': ('#b4b2c2', .4, .10), 'g1': ('#9c9bae', .4, .08), 'g2': ('#84849a', .4, .06), 'g3': ('#947488', .45, .10), 'gg': ('#5e5e72', .5, .03), 'gback': ('#62627a', .5, 0), 'gback2': ('#52526a', .5, 0), 'grim': ('#d6d2d8', .5, 0),
       'apt': ('#7a706c', .8, 0), 'apt2': ('#675e5c', .8, 0), 'apt3': ('#8a7e76', .8, 0), 'ochre': ('#6e5636', .85, 0), 'green': ('#46544a', .85, 0), 'brick': ('#683a2e', .85, 0), 'corn': ('#968a82', .75, 0), 'win': ('#2c272d', .5, 0),
       'tile': ('#4d4246', .85, 0), 'tile2': ('#5e5254', .85, 0), 'tile3': ('#40383e', .85, 0), 'redt': ('#782320', .8, 0), 'chim': ('#6b5a55', .85, 0), 'court': ('#221e25', .95, 0), 'spire': ('#9a8e84', .7, 0), 'spirer': ('#77696c', .75, 0), 'glow': ('#e0a868', .7, 2.0)}
HERO_C, HERO_E = '#cc5444', .46                                                                # 都往这种红靠
for _i in range(8): _c, _r, _e = MAT['r%d' % _i]; MAT['h%d' % _i] = (_toward(_c, HERO_C, EVEN), _r, HERO_E + (_e - HERO_E) * EVEN)
MAT['hback'] = (_toward(MAT['rback'][0], HERO_C, EVEN), .6, HERO_E + (MAT['rback'][2] - HERO_E) * EVEN); MAT['hback2'] = (_toward(MAT['rback2'][0], HERO_C, EVEN), .6, HERO_E + (MAT['rback2'][2] - HERO_E) * EVEN); MAT['hg'] = (_toward(MAT['rg'][0], HERO_C, EVEN), .6, HERO_E + (MAT['rg'][2] - HERO_E) * EVEN); MAT['hrib'] = (_toward('#b04438', HERO_C, .55), .5, .40)
BOW = (-.80, -1.0); HX, HY, D = .02, .05, .07                                                                       # 音乐厅的中心、城的板面高
A = lambda deg: math.radians(deg)
def H(r, deg, ox=0, oy=0): return HX + ox + r * math.cos(A(deg)), HY + oy + r * math.sin(A(deg))
lerp = lambda a, b, t: a + (b - a) * t
def inset(P, t):
    n = len(P); L = []; o = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y) or 1; L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k if abs(k) > 1e-6 else 0; o.append((x + a * s, y + b * s) if abs(k) > 1e-6 else (u, v))
    return o
area = lambda P: sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))) / 2
def clip(P, a, b, c):
    """留下 ax+by<=c 的那一半"""
    o = []; n = len(P)
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]; f, g = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if f <= 0: o.append(p)
        if f * g < 0: t = f / (f - g); o.append((lerp(p[0], q[0], t), lerp(p[1], q[1], t)))
    return o
def edges(P): return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def ring(m, k, P, t, z, h, slope=0):
    I = inset(P, t); n = len(P)
    for i in range(n):
        j = (i + 1) % n; v = [(*P[i], z), (*P[j], z), (*I[j], z), (*I[i], z)]; m.add(k, v + [(x, y, q + h - (slope * t if e > 1 else 0)) for e, (x, y, q) in enumerate(v)], [(4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6)])
def quad(m, k, x, y, z, w, h, n):
    tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
def rect(x, y, w, d, a=0): ca, sa = math.cos(a), math.sin(a); return [(x + ca * i * w / 2 - sa * j * d / 2, y + sa * i * w / 2 + ca * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def tilt(m, ks, kt, P, z0, z1, s=.32):
    """顶面朝太阳斜下去的柱子：南边高北边低，逆光时顶面才亮"""
    n = len(P); cy = sum(p[1] for p in P) / n; m.add(ks, [(x, y, z0) for x, y in P] + [(x, y, z1 - s * (y - cy)) for x, y in P], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); m.add(kt, [(x, y, z1 - s * (y - cy)) for x, y in P], [tuple(range(n))])

# ---------- 夕照厅 ----------
def panel(m, r, R, a0, a1, zb, zt, tint, ox=0, oy=0, flare=(0, 0), hot=0, thick=.013, lean=0, hero=False):
    """一片弧形板：R 半径，a0→a1 逆时针，zb/zt 是两头的底和顶；tint 一串色块（r 红 g 灰蓝 m 粉紫），flare 两头往外翘多少，lean 顶往外倒多少，hot 越大越亮"""
    L = A(a1 - a0) * R; nf = len(tint); per = max(2, round(L / nf / .024)); n = nf * per
    rad = lambda t: R + flare[0] * max(0, 1 - t * 1.6) ** 1.6 + flare[1] * max(0, t * 1.6 - .6) ** 1.6
    B = lambda t: lerp(zb[0], zb[1], t); T = lambda t: lerp(zt[0], zt[1], t); f0 = [r.uniform(-.8, .8) for _ in tint]; f1 = [r.uniform(-1.2, 1.2) for _ in tint]
    def P(t, q, v, dz=0): x, y = H(rad(t) + q + lean * v, lerp(a0, a1, t), ox, oy); return (x, y, lerp(B(t), T(t), v) + dz)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; f = i // per; k = tint[f]; rows = max(3, round((T(t0) - B(t0)) / .026)); u = (i % per + .5) / per; F = [(0, 1, 2, 3)]
        m.add('hg' if hero else k + 'g', [P(t0, -.002, 0), P(t1, -.002, 0), P(t1, -.002, 1), P(t0, -.002, 1)], F); m.add(('hback' if hero else 'gback' if k == 'g' else 'rback') + ('2' if (i + f) % 3 == 0 else ''), [P(t0, -thick, 0), P(t1, -thick, 0), P(t1, -thick, 1), P(t0, -thick, 1)], F)
        m.add('grim' if k == 'g' else 'rrim', [P(t0, .001, 1), P(t1, .001, 1), P(t1, -thick - .003, 1, -.005), P(t0, -thick - .003, 1, -.005)], F); m.add('redge', [P(t0, 0, 0), P(t1, 0, 0), P(t1, -thick, 0), P(t0, -thick, 0)], F)
        u0, u1 = lerp(t0, t1, .17 if i % per == 0 else .05), lerp(t0, t1, .95); e = r.uniform(-.3, .3)
        for j in range(rows):
            v = (j + .5) / rows; g = .10 if j % 3 == 2 else 0
            if k == 'r': q = v * 6.0 + f0[f] * 1.25 + f1[f] * (u - .5) * (1.5 - v) + e + r.uniform(-.35, .35) + 1.3 - hot; c = 'r%d' % max(0, min(7, round(q)))
            elif k == 'm': q = 1 + f0[f] * .5 + e + r.uniform(-.3, .3) + (.5 - v) * 1.6; c = 'r5' if v < .22 else 'm%d' % max(0, min(2, round(q)))
            else: q = f0[f] * .5 + e + r.uniform(-.2, .2) + (.5 - v) * f1[f] * .5 + (u - .5) * f1[f] * .4; c = 'g3' if v < .30 and q < .1 else 'g0' if q > .28 else 'g1' if q > -.2 else 'g2'
            m.add('h' + c[1:] if hero else c, [P(u0, 0, j / rows), P(u1, 0, j / rows), P(u1, 0, (j + 1 - g) / rows), P(u0, 0, (j + 1 - g) / rows)], F)
    if hero and _tag in '45':
        for q in range(n * 3 + 1): t = q / (n * 3); w = .0016 if q % 3 else .0024; m.add('hrib', [P(max(0, t - w), .0035, .01), P(min(1, t + w), .0035, .01), P(min(1, t + w), .0035, .99), P(max(0, t - w), .0035, .99)], [(0, 1, 2, 3)])
    for t in (0, 1): m.add('redge', [P(t, .002, 0), P(t, -thick - .002, 0), P(t, -thick - .002, 1), P(t, .002, 1)], [(0, 1, 2, 3)])
def pipes(m, r, p, q, zb, zt, sp=.0305, w=.0195, warm=.3, head=.045):
    """一排竖直的方管，上沿从 zt[0] 斜到 zt[1]，头上粗一点浅一点，缝里漏一点暖光"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(2, round(L / sp)); a = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = math.sin(a), -math.cos(a)
    for i in range(n):
        t = (i + .5) / n; x, y = lerp(p[0], q[0], t), lerp(p[1], q[1], t); z = lerp(zt[0], zt[1], t) + r.choice((-.006, 0, 0, .006)); m.box('pipe', x, y, zb, w, w, z - head - zb, a); tilt(m, 'pipeh', 'cap', rect(x + nx * .002, y + ny * .002, w * 1.16, w * 1.3, a), z - head, z)
        if r.random() < warm: s = t + .5 / n; h = r.uniform(.3, .75) * (z - zb); quad(m, 'slit', lerp(p[0], q[0], s) - nx * .006, lerp(p[1], q[1], s) - ny * .006, zb + .01, L / n - w, h, (nx, ny))
def stack(m, P, z0, z1, k='conc', kt='concl', t=.016):
    m.prism(k, P, z0, z1); ring(m, kt, P, t, z1 - .004, .008, .3)
def bent(m, r, L, zb, zt, warm, **kw):
    """沿一条折线排管子，zt 是每个拐点上的管顶高，warm 是每一段漏多少暖光"""
    for i in range(len(L) - 1): pipes(m, r, L[i], L[i + 1], zb, (zt[i], zt[i + 1]), warm=warm[i], **kw)
def hall(m, r):
    # 台阶：几层长方的黑石板，错开着叠
    for i, (x, y, w, d, c) in enumerate(((.02, -.03, 1.02, .84, .10), (-.05, -.03, .82, .74, .085), (.05, .0, .66, .60, .07), (0, .01, .46, .42, .055))):
        q = rect(HX + x, HY + y, w, d); P = [(q[0][0] + c, q[0][1]), (q[1][0] - c * 1.6, q[1][1]), (q[1][0], q[1][1] + c), (q[2][0], q[2][1] - c), (q[2][0] - c, q[2][1]), (q[3][0] + c, q[3][1]), (q[3][0], q[3][1] - c), (q[0][0], q[0][1] + c)]; m.prism('step', P, D - .01, D + .014 * (i + 1)); ring(m, 'stepl', P, .012, D + .014 * (i + 1) - .003, .005, .3)
    z = D + .056
    for a, w, r1 in ((238, .085, .37), (261, .062, .36), (300, .055, .30)): p, q = H(r1, a), H(.10, a); m.beam('butt', (*p, z - .030), (*q, z + .085), w, .014); m.beam('step', (*p, z - .075), (*q, z + .040), w * .96, .046)
    m.prism('foot', poly(8, .115, A(22.5), HX, HY), z - .02, z + .07); ring(m, 'stepl', poly(8, .125, A(22.5), HX, HY), .02, z + .035, .012, .3)
    Z1, Z2, Z3 = .430, .600, .730                                                                # 三层的底
    # 倒扣的钟：一层层斜的百叶板，上大下小，缝里透一点暖光
    n = 18; k = 7
    for i in range(k):
        t = i / (k - 1); R = .135 + .215 * t ** .92; Z = z + .012 + t * (Z1 - z - .062); tl = lambda X, Y: Z + (X - HX) * .10 * (1 - t) - (Y - HY) * .04 * (1 - t); O = poly(n, R, A(11), HX + .006 * i, HY - .002 * i); I = [tuple(p) for p in poly(n, R - .030, A(11), HX + .006 * i, HY - .002 * i)]
        m.add('louv', [(x, y, tl(x, y)) for x, y in O] + [(x, y, tl(x, y) + .013) for x, y in O], [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [tuple(range(n, 2 * n)), tuple(range(n - 1, -1, -1))])
        for j in range(n):                                                                       # 百叶缝里漏出来的暖光，断断续续
            if i % 2 and 180 < (j + .5) * 360 / n + 11 < 356 and r.random() < .62: m.add('warm', [(*(lerp(HX, q, 1.006) if e == 0 else lerp(HY, q, 1.006) for e, q in enumerate(O[J])), tl(*O[J]) + h) for J, h in ((j, .001), ((j + 1) % n, .001), ((j + 1) % n, .011), (j, .011))], [(0, 1, 2, 3)])
        if i < k - 1: m.add('warm' if i in (1, 2, 4) else 'core', [(x, y, Z) for x, y in I] + [(x, y, Z + .042) for x, y in I], [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)])
    # 第一层：多边形的芯、右前方叠着的混凝土阳台、阳台上的竖管
    K = [H(q, a) for q, a in ((.335, 268), (.337, 282), (.322, 316), (.355, 350), (.345, 8), (.34, 50), (.33, 95), (.34, 140), (.345, 180), (.335, 214), (.33, 242))]; m.prism('core', K, Z1 - .02, Z2 - .03); m.prism('roof1', inset(K, -.012), Z2 - .035, Z2 - .012); ring(m, 'concl', inset(K, -.014), .018, Z2 - .016, .010, .3)
    S = lambda *q: [H(b, a) for b, a in q]
    stack(m, S((.20, 270), (.370, 270), (.385, 294), (.405, 322), (.405, 350), (.20, 350)), Z1 - .005, Z1 + .034)                   # 长的一道
    for a in range(272, 350, 6): x, y = H(.350, a); m.box('pipe', x, y, Z1 - .045, .012, .02, .042, A(a + 90))      # 阳台底下那一排短栅
    m.prism('core', S((.18, 262), (.330, 262), (.345, 292), (.360, 322), (.355, 350), (.18, 350)), Z1 - .045, Z1)
    stack(m, S((.20, 270), (.380, 270), (.395, 287), (.375, 303), (.20, 303)), Z1 + .034, Z1 + .064); stack(m, S((.20, 270), (.365, 270), (.375, 282), (.20, 284)), Z1 + .064, Z1 + .092); stack(m, S((.30, 336), (.402, 337), (.40, 350), (.30, 350)), Z1 + .034, Z1 + .078)
    bent(m, r, S((.354, 281), (.340, 316), (.372, 351)), Z1 + .032, (.785, .725, .640), (.4, .15)); c = H(.350, 278.5); tilt(m, 'conc', 'cap', rect(*c, .030, .034, A(8)), Z1 + .03, .790)
    for a in range(-4, 266, 6): x, y = H(.350, a); m.box('pipe', x, y, Z1, .020, .022, Z2 - Z1 - .016 + r.choice((-.012, 0, .014)), A(a + 90))
    # 第二层：偏后偏左的小一圈，正面和左后都是竖管；里面再退一排，一级一级往柱子上收
    ox, oy = -.015, .030; V = lambda *q: [H(b, a, ox, oy) for b, a in q]; K2 = V((.262, 240), (.285, 281), (.228, 313), (.265, 345), (.250, 20), (.250, 60), (.250, 110), (.250, 160), (.250, 205)); m.prism('core', K2, Z2 - .03, Z3 - .02); m.prism('roof1', K2, Z3 - .024, Z3 - .010)
    bent(m, r, V((.300, 184), (.290, 226), (.308, 281), (.290, 345)), Z2 - .02, (.800, .825, .775, .735), (.1, .75, .25), head=.045)
    for a in range(-12, 180, 11): x, y = H(.262, a, ox, oy); tilt(m, 'pipe', 'cap', rect(x, y, .022, .024, A(a + 90)), Z2, Z3 + r.choice((-.01, .01, .03)))
    bent(m, r, V((.215, 210), (.230, 274), (.232, 344)), Z3 - .02, (.850, .815, .770), (.4, .4), head=.035)
    for i in range(7): x, y = H(.320, 259 + i * 3.6, ox, oy); m.box('pipeh', x, y, Z2 + .02 - i * .002, .011, .055, .046 - i * .004, A(8))                # 两层之间那排斜出来的短管
    # 顶上：一排并着的方石柱，中间偏左那根最高，往右一根比一根矮
    for x, y, w, d_, zt, k in ((-.016, .010, .106, .112, 1.10, 'pil'), (.074, -.020, .100, .108, 1.018, 'pil2'), (.140, .010, .062, .086, .930, 'pil'), (.183, .040, .042, .066, .848, 'pil2'), (-.092, .060, .066, .080, .955, 'pil2'), (.085, .085, .084, .070, .90, 'pil')):
        X, Y = HX + x, HY + y; m.box(k, X, Y, Z3 - .03, w, d_, zt - .07 - Z3 + .03); tilt(m, k, 'cap', rect(X, Y, w, d_), zt - .07, zt, .20)
        if w > .06: m.add('roof1', [(x_, y_, zt - .20 * (y_ - Y) + .0012) for x_, y_ in rect(X, Y - .002, w - .030, d_ - .034)], [(0, 1, 2, 3)])          # 顶上凹下去一块，只留一圈亮边
        for s_ in (-1, 1): m.box('pipeh', X + s_ * (w / 2 - .006), Y - d_ / 2 - .002, Z3 - .03, .013, .010, zt - Z3 + .012)                          # 棱边提亮一点，两根柱子才分得开
    for x, y, zt in ((.030, -.062, .955), (.116, -.040, .87), (.163, .000, .80)): m.box('slit', HX + x, HY + y, Z3 - .01, .009, .012, zt - Z3)                                                                    # 柱子之间的暖光缝
    # 弧形板。第一层左前方四片，前后错开、高低错开
    panel(m, r, .420, 236, 275, (.352, .365), (.600, .650), 'rrrr', hot=1.2, lean=-.008, hero=True)             # 正中那片大红的
    panel(m, r, .432, 205, 268, (.290, .318), (.364, .380), 'grmgrr', hot=.6)                       # 它下面的裙边
    panel(m, r, .470, 203, 234, (.375, .365), (.665, .635), 'ggm', lean=.012)                        # 压在外面的灰蓝大板
    panel(m, r, .462, 183, 199, (.335, .325), (.640, .660), 'rg', lean=.01)
    panel(m, r, .448, 158, 180, (.420, .385), (.690, .640), 'rrr', flare=(.100, 0), hot=-.6, lean=.02)  # 最左边往外翘的那片
    # 第二层左边的大弧板，顶一直高到第二层管子腰上
    panel(m, r, .340, 202, 252, (.570, .585), (.755, .815), 'mgrr', ox, oy, hot=.3); panel(m, r, .350, 180, 197, (.610, .600), (.800, .775), 'r', ox, oy, flare=(.03, 0), hot=-.4)
    # 右边：第二层一大片灰蓝的，第一层窄条红灰相间，底下一道橙红的裙边
    panel(m, r, .350, 325, 378, (.585, .600), (.775, .815), 'gmgg', ox, oy + .01, lean=.01); panel(m, r, .330, 316, 323, (.590, .590), (.750, .755), 'r', ox, oy, hot=.2)
    panel(m, r, .440, 344, 352, (.350, .355), (.690, .695), 'r', hot=.6); panel(m, r, .456, 354, 371, (.335, .345), (.665, .645), 'gg'); panel(m, r, .450, 373, 383, (.360, .365), (.680, .670), 'r', flare=(0, .03), hot=-.4)
    panel(m, r, .425, 322, 351, (.300, .312), (.372, .392), 'rrrm', hot=1.0)
    # 顶层柱子左边的几片
    qx, qy = -.030, -.020; panel(m, r, .190, 178, 232, (.770, .770), (.900, 1.005), 'gmgr', qx, qy, hot=.2); panel(m, r, .208, 222, 262, (.755, .750), (.885, .900), 'rrr', qx, qy, hot=.8); panel(m, r, .204, 264, 278, (.750, .750), (.860, .866), 'r', qx, qy, hot=-1.6); panel(m, r, .235, 164, 177, (.780, .780), (.915, .880), 'r', qx, qy, flare=(.03, 0), hot=-.8)
    # 背后几片，只从缝里和边上露出来
    panel(m, r, .445, 28, 60, (.36, .36), (.60, .66), 'ggrg'); panel(m, r, .445, 102, 146, (.34, .36), (.60, .68), 'rggr')

# ---------- 老城 ----------
WALLS = ('apt', 'apt', 'apt2', 'apt3', 'apt2'); ODD = ('ochre', 'green', 'brick')
def windows(m, r, p, q, z, h, lit, budget):
    """一面墙上一排排的窗；budget[0] 是全城还剩几盏灯"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (math.sin(a), -math.cos(a)); c = int((L - .012) / .026)
    if n[1] > -.25 or c < 1: return
    fl = max(2, round(h / .036))
    for i in range(c):
        t = (i + .5) / c * (L - .012) / L + .006 / L; x, y = lerp(p[0], q[0], t) + n[0] * .0012, lerp(p[1], q[1], t) + n[1] * .0012
        for j in range(fl):
            on = budget[0] > 0 and r.random() < lit; budget[0] -= on; quad(m, 'glow' if on else 'win', x, y, z + (j + .28) * h / fl, .0125, .0195 if j else .024, n)
def house(m, r, p, q, ip, iq, z, h, lit, budget, odd):
    """街块上的一栋：外墙 p→q，里墙 ip→iq，缓坡顶，屋脊偏南，北坡长"""
    k = r.choice(ODD) if r.random() < odd else r.choice(WALLS); rk = r.choices(('tile', 'tile2', 'tile3', 'redt'), (5, 4, 3, .35))[0]; a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (math.sin(a), -math.cos(a)); z1 = z + h; f = .5 + .17 * n[1]
    m.prism(k, [p, q, iq, ip], z - .02, z1); o = .005; P, Q = (p[0] + n[0] * o, p[1] + n[1] * o), (q[0] + n[0] * o, q[1] + n[1] * o); IP, IQ = (ip[0] - n[0] * o, ip[1] - n[1] * o), (iq[0] - n[0] * o, iq[1] - n[1] * o); d = math.hypot((ip[0] + iq[0] - p[0] - q[0]) / 2, (ip[1] + iq[1] - p[1] - q[1]) / 2); rh = d * .24
    g = lambda u, v, t: (lerp(u[0], v[0], t), lerp(u[1], v[1], t)); R0, R1 = g(P, IP, f), g(Q, IQ, f); m.add('corn', [(*P, z1 - .009), (*Q, z1 - .009), (*IQ, z1 - .009), (*IP, z1 - .009), (*P, z1), (*Q, z1), (*IQ, z1), (*IP, z1)], [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]); m.add(rk, [(*P, z1), (*Q, z1), (*IQ, z1), (*IP, z1), (*R0, z1 + rh), (*R1, z1 + rh)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    windows(m, r, p, q, z, h - .012, lit, budget); windows(m, r, iq, ip, z, h - .012, lit * .6, budget)
    if r.random() < .8: t = r.choice((.12, .88)); x, y = lerp(R0[0], R1[0], t), lerp(R0[1], R1[1], t); tilt(m, 'chim', 'chim', rect(x, y, .014, .022, a), z1, z1 + rh + r.uniform(.016, .026))
def block(m, r, P, z, h, budget, lit=.03, odd=.12, dep=.066):
    """四边围着天井的街块；太窄就做成一栋"""
    P = [p for i, p in enumerate(P) if math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) > .012]
    if len(P) < 3 or area(P) < .006: return
    I = inset(P, dep); ok = area(I) > .0012 and all((I[(i + 1) % len(P)][0] - I[i][0]) * (P[(i + 1) % len(P)][0] - P[i][0]) + (I[(i + 1) % len(P)][1] - I[i][1]) * (P[(i + 1) % len(P)][1] - P[i][1]) > 0 for i in range(len(P)))
    if ok: m.prism('court', I, z - .02, z + .002)
    else:                                                                                        # 窄的、斜角的地块：一整栋，四坡缓顶
        rk = r.choice(('tile', 'tile2', 'tile3')); z1 = z + h; m.prism(r.choice(WALLS), P, z - .02, z1); O = inset(P, -.005); m.prism('corn', O, z1 - .009, z1); m.prism(rk, O, z1, z1 + .020, .40); x, y = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
        for p, q in edges(P): windows(m, r, p, q, z, h - .012, lit, budget)
        for u in (-.030, .034): tilt(m, 'chim', 'chim', rect(x + u, y + .01, .014, .022), z1, z1 + .036)
        return
    for i, (p, q) in enumerate(edges(P)):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, round(L / r.uniform(.085, .125))); T = [0] + sorted((j + r.uniform(-.14, .14)) / n for j in range(1, n)) + [1]; ip, iq = I[i], I[(i + 1) % len(P)]; g = lambda u, v, t: (lerp(u[0], v[0], t), lerp(u[1], v[1], t))
        for a, b in zip(T, T[1:]): house(m, r, g(p, q, a), g(p, q, b), g(ip, iq, a), g(ip, iq, b), z, h + r.choice((-.012, 0, 0, 0, .008)), lit, budget, odd)
def spire(m, x, y, z, w, h, tip, k='spire'):
    m.box(k, x, y, z, w, w, h); m.box('corn', x, y, z + h - .008, w * 1.25, w * 1.25, .010); m.prism('spirer', rect(x, y, w * 1.12, w * 1.12), z + h, z + h + tip, .06); m.prism('cap', rect(x, y, .009, .009), z + h + tip * .86, z + h + tip * 1.0, .6); quad(m, 'win', x, y - w / 2 - .001, z + h - .040, w * .4, .026, (0, -1))
    for sx in (-1, 1):
        for sy in (-1, 1): m.prism('corn', rect(x + sx * w * .52, y + sy * w * .52, .008, .008), z + h, z + h + tip * .34, .2)
def dome(m, x, y, z, w, h):
    m.box('spire', x, y, z, w, w, h); m.box('corn', x, y, z + h - .006, w * 1.22, w * 1.22, .010); q = [(.56, 0), (.60, .012), (.50, .026), (.30, .038), (.10, .044)]
    for (a, b), (c, d) in zip(q, q[1:]): m.prism('spirer', poly(8, w * a, .39, x, y), z + h + b, z + h + d, c / a)
    m.prism('corn', poly(6, .007, 0, x, y), z + h + .042, z + h + .070, .3); quad(m, 'win', x, y - w / 2 - .001, z + h - .040, w * .4, .026, (0, -1))
def town(m, r, O):
    T = inset(O, .040); budget = [46]; street = .017
    W = clip(clip(T, 1, 0, -.505), -.35, -1, .985); E = clip(T, -1, 0, -.575); N = lambda a, b: clip(clip(clip(T, 0, -1, -.505), -1, 0, -a), 1, 0, b)
    for Z, ang, U, V, lit in ((W, 2, (-.745,), (-.40, -.13, .15, .42, .66), .050), (N(-.505, -.275), -2, (), (.70,), .02), (N(-.225, .280), -2, (.03,), (.70,), .02), (N(.330, .575), -2, (), (.70,), .02), (E, 5, (.775,), (-.38, -.12, .15, .42), .050)):
        ca, sa = math.cos(A(ang)), math.sin(A(ang)); U = (-9, *U, 9); V = (-9, *V, 9)
        for u0, u1 in zip(U, U[1:]):
            for v0, v1 in zip(V, V[1:]):
                P = clip(clip(clip(clip(Z, ca, sa, u1), -ca, -sa, -u0), -sa, ca, v1), sa, -ca, -v0)
                if len(P) > 2 and area(P) > .012: block(m, r, inset(P, street), D, r.uniform(.150, .162) if ang == -2 else r.uniform(.108, .128), budget, lit)
    for x, y, w, h, t in ((-.745, .29, .040, .140, .088), (.36, .70, .036, .145, .085), (.78, .02, .038, .140, .090), (-.62, -.27, .032, .140, .085), (-.42, .70, .034, .145, .085), (-.755, -.265, .038, .135, .090), (.775, -.375, .036, .140, .085), (.905, .15, .030, .140, .085)): spire(m, x, y, D, w, h, t)
    for x, y, w, h in ((-.30, .60, .044, .150), (.665, .29, .040, .145), (-.86, .02, .040, .140)): dome(m, x, y, D, w, h)

# ---------- 板面、广场 ----------
def plate(m, r, O):
    m.prism('hull', O, -.3, D - .004); m.prism('deck', inset(O, .02), D - .02, D)
    for p, q in edges(O):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (math.sin(a), -math.cos(a)); u = .01
        while u < L - .03:
            w = min(r.choice((.03, .05, .08, .12)), L - u - .005); t = (u + w / 2) / L; x, y = lerp(p[0], q[0], t), lerp(p[1], q[1], t); e = r.choice((0, .004, .008)); m.box('rib', x + n[0] * (e - .01), y + n[1] * (e - .01), -.3, w - .008, .025, .3 + D - r.choice((.012, .012, .03)), a)
            if n[1] < .2 and r.random() < .34: quad(m, 'glow', x + n[0] * (e + .004), y + n[1] * (e + .004), D - r.uniform(.042, .068), .008, .008, n)
            u += w
    ring(m, 'rimw', inset(O, -.006), .024, D - .012, .030, .34)
    x, y = BOW; c = math.atan2(-.55, -.42)                                                       # 城角翘出去的一截船头
    F = lambda f, s, z: (x + math.cos(c) * f - math.sin(c) * s, y + math.sin(c) * f + math.cos(c) * s, z)
    v = [F(-.16, -.105, D - .02), F(-.16, .105, D - .02), F(.012, 0, D - .02)]; w = [F(-.16, -.105, D + .010), F(-.16, .105, D + .010), F(.030, 0, D + .056)]; m.add('rib', v + w, [(0, 2, 5, 3), (2, 1, 4, 5)]); m.add('deck', w, [(0, 2, 1)])
    for a, b in ((w[0], w[2]), (w[2], w[1])): m.beam('rimw', a, b, .018, .012)
    q = F(-.075, 0, D + .026); spire(m, q[0], q[1], q[2] - .01, .030, .070, .080)
def plaza(m, r, O):
    P = clip(clip(clip(inset(O, .03), 1, 0, .555), -1, 0, .485), 0, 1, .49); m.prism('pave', P, D - .01, D + .001); y = -1.0; row = 0
    while y < .49:                                                                               # 大小不一的石板，深浅三种
        d = r.choice((.050, .065, .085)); x = -.5 + r.uniform(-.1, 0)
        while x < .56:
            w = r.choice((.06, .09, .13, .17)); Q = rect(x + w / 2, y + d / 2, w - .005, d - .005); k = r.choices((None, 'pave2', 'pave3'), (5, 3, 3))[0]
            if k and all(inside(p, P) for p in Q): m.prism(k, Q, D, D + .0025)
            x += w
        y += d
    for i in range(46):                                                                          # 湿石板上红板的倒影：顺着看过去的方向一条条断开，越远越少
        u = r.random() ** 1.5; x = HX + r.choice((-.185, -.135, -.085, -.035, .015)) + r.gauss(0, .008); y0 = -.415 - u * .42; w = r.uniform(.012, .026); l = r.uniform(.05, .15) * (1.2 - u * .7); m.prism('refl2' if r.random() < .55 - u * .55 else 'refl', rect(x, y0 - l / 2, w, l), D, D + .0032)
    low = lambda x, y, w, d, h=.016: (m.prism('kerb', rect(x, y, w, d), D, D + h), ring(m, 'corn', rect(x, y, w, d), .010, D + h - .002, .004, .3))
    low(-.40, -.40, .13, .10); m.box('hedge', -.40, -.40, D, .108, .078, .026); low(-.40, -.62, .13, .20); m.box('hedge', -.40, -.62, D, .108, .178, .024); low(.44, -.34, .16, .12); m.box('hedge', .44, -.34, D, .136, .096, .026); low(.40, -.63, .20, .24, .010); m.box('pool', .40, -.63, D, .172, .212, .013)
    for x, y, h in ((-.30, -.52, .175), (.305, -.44, .150), (-.33, -.20, .135), (.30, -.76, .165)):                                    # 方柱路灯：顶上半边是一块白光，外沿一排短齿
        tilt(m, 'post', 'corn', rect(x, y, .026, .026), D, D + h); m.box('white', x + .010, y - .014, D + h - .050, .012, .006, .040)
        for i in range(4): m.box('post', x + .022, y - .006, D + h - .048 + i * .011, .016, .016, .005)
    for x, y, s in ((-.455, -.30, .030), (-.46, -.08, .026), (-.45, .10, .03), (.515, -.20, .03), (.52, -.02, .026), (.51, .16, .03), (-.44, -.50, .024), (.42, -.33, .026), (-.40, -.60, .026), (.49, -.36, .022)):          # 几丛矮树
        for _ in range(6): X, Y, q = x + r.gauss(0, s * .5), y + r.gauss(0, s * .5), s * r.uniform(.45, .7); Z = D + .024 + r.uniform(0, s * .8); f = r.uniform(0, 1); m.prism('leaf', poly(5, q * .7, f, X, Y), Z, Z + q * .5, 1.45); m.prism('leaf', poly(5, q * 1.01, f, X, Y), Z + q * .5, Z + q * 1.3, .4)
def build(m):
    t = M(); r = random.Random(28); O = [(-.72, -.76), BOW, (-.52, -.88), (.36, -.95), (.80, -.68), (1.0, -.08), (.87, .60), (.28, .95), (-.52, .90), (-.96, .42), (-1.0, -.36)]; plate(t, r, O)
    for x0, y0, x1, y1 in ((-.495, -.88, -.495, .90), (.565, -.82, .565, .77), (-.97, .497, .88, .497)): t.beam('seam', (x0, y0, D - .003), (x1, y1, D - .003), .012, .006)
    plaza(t, r, O); town(t, r, O); hall(t, r); c, s = math.cos(TURN), math.sin(TURN)
    for k, (v, f) in t.d.items(): m.add(k, [(x * c - y * s, x * s + y * c, z) for x, y, z in v], f)

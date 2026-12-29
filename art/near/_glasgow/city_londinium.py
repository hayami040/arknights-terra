"""伦蒂尼姆：维多利亚主城。照《大地巡旅》5_004 天际线、Avg_bg_55_g6（主塔近看）、Avg_bg_27_g4（城墙和长炮）、Avg_bg_27_g9（工厂天桥）搭。
五块厚平台拼成：正中主塔和市中心，西南红砖工厂，东北农田，西北、东南是街区；外圈斜墙、圆筒墙墩、黑铁炮座上的长炮。平台轮廓抄 blocks.py 的 LON。"""
from citykit import *
MAT = {'stone': ('#7f7b6e', .8, 0), 'stone2': ('#857f6f', .8, 0), 'stone3': ('#696659', .85, 0), 'cope': ('#8f8a78', .75, 0), 'shade': ('#4b4d46', .9, 0), 'pane': ('#24292b', .5, 0),
       'slate': ('#3b3f42', .7, 0), 'slate2': ('#50534f', .75, 0), 'lead': ('#5a6a5e', .7, 0), 'ridge': ('#74756d', .75, 0), 'dome': ('#363d42', .55, 0), 'dome2': ('#6a7a70', .6, 0),
       'street': ('#3a3c38', .6, 0), 'pave': ('#55544c', .8, 0), 'yard': ('#2b2f26', 1, 0), 'lawn': ('#4a5230', 1, 0), 'tree': ('#36432a', 1, 0), 'tree2': ('#7c6930', 1, 0),
       'tower': ('#9da08c', .75, 0), 'towerd': ('#62675a', .85, 0), 'towerl': ('#bcbfa8', .65, 0),
       'wall': ('#666e75', .8, 0), 'wallh': ('#868d93', .7, 0), 'walld': ('#3a4045', .9, 0), 'hull': ('#7a7c78', .8, 0), 'hulld': ('#4d504e', .9, 0), 'iron': ('#2c2f34', .7, 0), 'iron2': ('#1b1d20', .9, 0), 'steel': ('#5b6066', .55, 0), 'truss': ('#858a8a', .6, 0),
       'girder': ('#8f5a3c', .7, 0), 'girder2': ('#74462f', .8, 0), 'girderd': ('#4b3027', .85, 0), 'girderl': ('#a8704c', .6, 0), 'rusty': ('#5d3220', .95, 0), 'rusty2': ('#a2623a', .95, 0),
       'brick': ('#75402c', .85, 0), 'brick2': ('#603628', .85, 0), 'brickd': ('#402922', .9, 0), 'saw': ('#6d4535', .8, 0), 'rust': ('#5b3a30', .85, 0), 'floor': ('#3f3731', .9, 0), 'glass': ('#36524f', .35, .05), 'rail': ('#75736a', .75, 0),
       'f1': ('#494e31', 1, 0), 'f2': ('#6b7038', 1, 0), 'f3': ('#a08c50', 1, 0), 'hedge': ('#2c3822', 1, 0), 'barn': ('#6b4030', .9, 0),
       'crane': ('#a08e58', .7, 0), 'flag': ('#24365f', .8, .03), 'ochre': ('#b07a30', .7, .04), 'clock': ('#e8e0bd', .6, .75), 'glow': ('#ffc446', .7, 2.2), 'warm': ('#e8a845', .7, .8)}
LON = {'core': [(-.40, -.40), (.22, -.44), (.44, -.24), (.46, .22), (.26, .42), (-.32, .44), (-.50, .20), (-.52, -.18)],
       'works': [(-.60, -.70), (-.20, -.84), (.10, -.80), (.12, -.51), (-.42, -.47), (-.60, -.24), (-.90, -.28), (-.90, -.44)],
       'nw': [(-.98, -.20), (-.60, -.16), (-.57, .22), (-.36, .50), (-.44, .72), (-.74, .60), (-.96, .24)],
       'farm': [(-.28, .52), (.30, .49), (.53, .27), (.84, .34), (.80, .56), (.44, .80), (-.10, .86), (-.36, .74)],
       'se': [(.19, -.79), (.52, -.74), (.86, -.46), (.98, -.06), (.88, .26), (.53, .19), (.51, -.27), (.27, -.50), (.19, -.52)]}
OUT = {'core': (), 'works': (0, 1, 6, 7), 'nw': (4, 5, 6), 'farm': (3, 4, 5, 6), 'se': (0, 1, 2, 3)}       # 哪几条边是城的外沿（第 i 点到第 i+1 点）
D0 = .13                                                                                                # 平台面
UP = .028                                                                                              # 整座抬高多少，下面所有高度都没算它
STACKS = [(-.470, -.505, .498), (-.425, -.530, .433), (-.285, -.500, .468), (-.625, -.335, .453), (-.838, -.325, .428)]      # 冒汽的烟囱口（我的坐标，半径 1）；白汽由主笔上色时画

# ---------- 小工具 ----------
sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
def unit(v): l = math.sqrt(sum(x * x for x in v)) or 1; return tuple(x / l for x in v)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def bar(m, k, p, q, w, d=None, up=(0, 0, 1)):
    """任意两点之间的一根方杆，w 横着的宽，d 另一个方向的厚"""
    d = d or w; t = unit(sub(q, p)); up = (0, 1, 0) if abs(sum(a * b for a, b in zip(t, up))) > .98 else up; s = unit(cross(t, up)); u = cross(s, t); c = [tuple(s[i] * a * w / 2 + u[i] * b * d / 2 for i in range(3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.add(k, [tuple(p[i] + e[i] for i in range(3)) for e in c] + [tuple(q[i] + e[i] for i in range(3)) for e in c], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])
def inset(P, t):
    n = len(P); L = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y); L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    o = []
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k if abs(k) > 1e-6 else 0; o.append((x + a * s, y + b * s) if abs(k) > 1e-6 else (u, v))
    return o
edges = lambda P: [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def area(P): return sum(a[0] * b[1] - b[0] * a[1] for a, b in edges(P)) / 2
def peri(P): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in edges(P))
def cen(P): return sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
def ring(m, k, P, t, z, h):
    I = inset(P, t); n = len(P)
    for i in range(n): j = (i + 1) % n; m.prism(k, [P[i], P[j], I[j], I[i]], z, z + h)
def along(p, q, sp, pad=0):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, round((L - 2 * pad) / sp)); a = math.atan2(q[1] - p[1], q[0] - p[0])
    for i in range(n): t = (pad + (L - 2 * pad) * (i + .5) / n) / L; yield p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, a, (math.sin(a), -math.cos(a))
def quad(m, k, x, y, z, w, h, n):
    """贴在墙上的一块窗：n 是墙的外法线"""
    tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
def clip(P, p, n):
    """留下半平面 (x-p)·n >= 0 的那部分"""
    o = []; f = lambda q: (q[0] - p[0]) * n[0] + (q[1] - p[1]) * n[1]
    for a, b in edges(P):
        fa, fb = f(a), f(b)
        if fa >= 0: o.append(a)
        if fa * fb < 0: t = fa / (fa - fb); o.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    c = []
    for q in o:
        if not c or math.hypot(q[0] - c[-1][0], q[1] - c[-1][1]) > .004: c.append(q)
    while len(c) > 2 and math.hypot(c[0][0] - c[-1][0], c[0][1] - c[-1][1]) < .004: c.pop()
    return c if len(c) > 2 and area(c) > 1e-5 else []
def cut(Ps, p, q, gap):
    """一条街把街坊切成两边，gap 是街宽"""
    a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (-math.sin(a), math.cos(a)); o = []
    for P in Ps: o += [clip(P, (p[0] + s * n[0] * gap / 2, p[1] + s * n[1] * gap / 2), (s * n[0], s * n[1])) for s in (1, -1)]
    return [P for P in o if P]
def parcels(r, P, size, gap=.020):
    """一刀一刀把地切成街坊：总是横着切最长的方向，刀口略歪，街就不会是棋盘"""
    if area(P) < size * size * .30: return [P]
    e = max(edges(P), key=lambda e: math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1])); a = math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]); ca, sa = math.cos(a), math.sin(a); U = [x * ca + y * sa for x, y in P]; V = [-x * sa + y * ca for x, y in P]; lu, lv = max(U) - min(U), max(V) - min(V)
    if max(lu, lv) < size: return [P]
    j = r.uniform(-.07, .07); t = r.uniform(.40, .60)
    if lu >= lv: c = min(U) + lu * t; v = (min(V) + max(V)) / 2; p = (c * ca - v * sa, c * sa + v * ca); b = a + math.pi / 2 + j
    else: c = min(V) + lv * t; u = (min(U) + max(U)) / 2; p = (u * ca - c * sa, u * sa + c * ca); b = a + j
    o = []
    for Q in cut([P], p, (p[0] + math.cos(b), p[1] + math.sin(b)), gap): o += parcels(r, Q, size, max(.013, gap * .84))
    return o
wave = lambda x, y, s=0: .5 + .25 * (math.sin(x * 11 + y * 5 + s) + math.sin(y * 13 - x * 7 + s * 2.3))
def hit(x, y, B, pad=0): return any(math.hypot(x - bx, y - by) < br + pad for bx, by, br in B)
def tree(m, r, x, y, z, s=.012, k=None):
    k = k or ('tree2' if r.random() < .22 else 'tree'); a = r.random() * 3; h = s * r.uniform(1.5, 2.0); m.prism(k, poly(6, s * .62, a, x, y), z, z + h * .42, 1.5); m.prism(k, poly(6, s * .93, a, x, y), z + h * .42, z + h, .45)

# ---------- 房子 ----------
def facade(m, r, p, q, z, h, lit, dx=.0135, dz=.0195, w=.0072, wh=.0105, shop=False, k='cope', pil=None):
    """一面墙：檐口一条亮边，窗一排排，底层是店面。背对观众的墙不做"""
    a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (math.sin(a), -math.cos(a)); L = math.hypot(q[0] - p[0], q[1] - p[1]); e = .0025; mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    m.box(k, mid[0] + n[0] * e / 2, mid[1] + n[1] * e / 2, z + h - .0045, L, e + .002, .0045, a)
    if n[1] > .35 or L < .012: return
    z0 = z + (.022 if h > .045 else .010)
    if h > .045: m.box(k, mid[0] + n[0] * .001, mid[1] + n[1] * .001, z + .0165, L, .003, .0030, a)
    c = list(along(p, q, dx, .003)); rows = max(1, int((z + h - .006 - z0) / dz)); st = (z + h - .006 - z0) / rows
    if pil:
        for x, y, b, _ in list(along(p, q, dx * 2, 0)): m.box(pil, x + n[0] * .001 - n[1] * dx, y + n[1] * .001 + n[0] * dx, z, .0045, .005, h - .004, a)
    for i, (x, y, b, _) in enumerate(c):
        for j in range(rows):
            g = r.random() < lit * (.25 + 1.6 * wave(x * 2.3, y * 2.3 + j * .4, 4)); quad(m, 'glow' if g else 'pane', x + n[0] * .0012, y + n[1] * .0012, z0 + st * j + (st - wh) * .4, w, min(wh, st * .72), n)
        if shop and h > .045 and r.random() < .75: quad(m, 'glow' if r.random() < .30 else 'pane', x + n[0] * .0012, y + n[1] * .0012, z + .002, dx * .78, .0125, n)
def chimney(m, x, y, z, a, w=.009, d=.020, h=.018, k='brick2'): m.box(k, x, y, z, w, d, h, a); m.box('brickd', x, y, z + h, w * .55, d * .85, .004, a)
def row(m, r, p, q, z, D, h, st, wk, rk, lit, shop=False):
    """一排联排屋：共用山墙，屋脊顺着街；脊往南偏一点，朝北那面坡长，吃得到逆光"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); u = (math.cos(a), math.sin(a)); v = (-u[1], u[0]); T = lambda s, t, Z: (p[0] + u[0] * s + v[0] * t, p[1] + u[1] * s + v[1] * t, Z); c = T(L / 2, D / 2, 0); H = z + h
    m.box(wk, c[0], c[1], z, L, D, h, a); f = .5 - .16 * v[1]                                          # v 朝北时脊靠近街
    if st == 'gable': rh = D * .40; pr = [(-.003, H - .001), (D * f, H + rh), (D + .003, H - .001)]
    elif st == 'mansard': rh = .026; pr = [(-.0025, H), (.0065, H + .0175), (D * f, H + rh), (D - .0065, H + .0175), (D + .0025, H)]
    else:
        rh = .004; m.box(rk, c[0], c[1], H, L - .008, D - .008, .0012, a)
        for s, t, w, d in ((L / 2, .002, L, .0045), (L / 2, D - .002, L, .0045), (.002, D / 2, .0045, D), (L - .002, D / 2, .0045, D)): x, y, _ = T(s, t, 0); m.box('cope', x, y, H, w, d, .0045, a)
        for i in range(max(1, int(L / .045))):
            x, y, _ = T(L * (i + r.uniform(.3, .7)) / max(1, int(L / .045)), D * r.uniform(.4, .65), 0); m.box(r.choice(('stone3', 'slate2', 'lead')), x, y, H, r.uniform(.012, .022), D * .42, r.uniform(.006, .012), a)
        pr = None
    if pr:
        n = len(pr); m.add(rk, [T(0, *t) for t in pr] + [T(L, *t) for t in pr], [(i, i + n, i + 1 + n, i + 1) for i in range(n - 1)]); m.add(wk, [T(.0004, *t) for t in pr] + [T(L - .0004, *t) for t in pr], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))])
        bar(m, 'ridge', T(.002, D * f, H + rh + .0006), T(L - .002, D * f, H + rh + .0006), .0045, .0032)
        k = max(1, round(L / .038))
        for i in range(k + 1):                                                                         # 山墙头和烟囱
            s = min(max(L * i / k, .003), L - .003); x, y, _ = T(s, D * f, 0)
            if st == 'mansard': bar(m, 'stone3', T(s, .004, H + .017), T(s, D * f, H + rh + .002), .004, .004); bar(m, 'stone3', T(s, D * f, H + rh + .002), T(s, D - .004, H + .017), .004, .004)
            if r.random() < .50: chimney(m, x, y, H + rh * .55, a, .0090, .019, .008 + rh * .45, r.choice(('brick2', 'stone3', 'stone', 'brickd')))
        if st == 'mansard' and u[0] > -.2:                                                             # 朝观众那面坡上的老虎窗
            for i in range(int(L / .017)): x, y, _ = T((i + .5) * L / int(L / .017), .0035, 0); m.box('cope', x, y, H + .003, .0075, .007, .0095, a); g = (u[1], -u[0]); quad(m, 'glow' if r.random() < lit else 'pane', x + g[0] * .0042, y + g[1] * .0042, H + .004, .005, .007, g)
    facade(m, r, p, q, z, h, lit, shop=shop); b0, b1 = T(L, D, 0)[:2], T(0, D, 0)[:2]; facade(m, r, b0, b1, z, h, lit * .8); e0, e1 = T(0, D, 0)[:2], T(0, 0, 0)[:2]
    facade(m, r, e0, e1, z, h, lit * .6); facade(m, r, T(L, 0, 0)[:2], T(L, D, 0)[:2], z, h, lit * .6)
def lump(m, r, P, z, h, wk, rk, lit, shop=False, mans=True):
    """街角的小地块：整块一栋，顺着地形的形状（像熨斗楼）"""
    m.prism(wk, P, z, z + h)
    for p, q in edges(P): facade(m, r, p, q, z, h, lit, shop=shop)
    t = min(.009, area(P) / peri(P) * .7); I = inset(P, t)
    if mans and area(I) > 1e-5:
        n = len(P); E = inset(P, -.002); m.add(rk, [(*p, z + h) for p in E] + [(*p, z + h + .018) for p in I], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))]); ring(m, 'cope', I, .0035, z + h + .017, .0035); x, y = cen(P); chimney(m, x, y, z + h + .018, math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]), .010, .022, .012) if area(P) < 1.6e-3 else None
    if area(P) > 1.6e-3:                                                                               # 大楼：天窗、机房，边上一排大烟囱墩，顶上带一溜烟囱管
        e = max(edges(I), key=lambda e: math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1])); a = math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]); top = z + h + (.018 if mans else 0); x, y = cen(P); v = (-math.sin(a), math.cos(a)); m.box('stone', x, y, top, .034, .022, .012, a); m.box('cope', x, y, top + .012, .037, .025, .002, a)
        for t in (-1, 1): X, Y = x + math.cos(a) * .030 * t + v[0] * .008, y + math.sin(a) * .030 * t + v[1] * .008; m.box('glass', X, Y, top, .014, .022, .006, a)
        for i in (.22, .78): X, Y = e[0][0] + (e[1][0] - e[0][0]) * i + v[0] * .006, e[0][1] + (e[1][1] - e[0][1]) * i + v[1] * .006; m.box('brick2', X, Y, top - .012, .030, .011, .032, a); m.box('stone3', X, Y, top + .020, .033, .013, .003, a); [m.box('brickd', X + math.cos(a) * o, Y + math.sin(a) * o, top + .023, .0045, .006, .007, a) for o in (-.011, -.0037, .0037, .011)]
    if not mans: ring(m, 'cope', P, .005, z + h, .005); x, y = cen(P); m.box('slate2', x, y, z + h, .02, .018, .010, math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]))
def rotunda(m, r, x, y, z, R, h, lit, k='stone2', cap='lead'):
    """转角的圆楼：上面一圈柱廊，顶一个小圆顶"""
    m.prism(k, poly(12, R, 0, x, y), z, z + h); m.prism('cope', poly(12, R * 1.10, 0, x, y), z + h * .66, z + h * .66 + .004); m.prism('cope', poly(12, R * 1.14, 0, x, y), z + h, z + h + .004); m.prism(cap, poly(12, R * .92, 0, x, y), z + h + .004, z + h + .004 + R * .5, .80); m.prism(cap, poly(12, R * .74, 0, x, y), z + h + .004 + R * .5, z + h + .004 + R * .92, .35); m.prism('cope', poly(6, R * .18, 0, x, y), z + h + R * .9, z + h + R * 1.35, .5)
    for i in range(12):
        a = (i + .5) * math.pi / 6; n = (math.cos(a), math.sin(a)); d = R * math.cos(math.pi / 12) + .001
        if n[1] < .3:
            for j in range(max(1, int(h / .021))): quad(m, 'glow' if r.random() < lit else 'pane', x + n[0] * d, y + n[1] * d, z + .008 + j * .021, .0072, .012, n)
def block(m, r, B, z, h, lit, kind, R=(), green=.35):
    """一个街坊：沿街一圈联排屋，中间空出天井"""
    B = inset(B, .0035); A = area(B)
    if A < 2.4e-4: return
    m.prism('pave', inset(B, -.0025), z - .004, z + .0025); z += .0025; c = cen(B); wr = 2 * A / peri(B)
    if any(math.hypot(c[0] - x, c[1] - y) < q * .8 for x, y, q in R): return
    if wr < .030:
        if not hit(*c, R, .018): lump(m, r, B, z, h * r.uniform(.9, 1.25), r.choice(('stone', 'stone2', 'stone3')), r.choice(('slate', 'slate', 'slate2', 'lead')), lit, True, r.random() < .7)
        return
    D = min(.031, wr * .60); I = inset(B, D); area(I) > 1e-4 and m.prism('lawn' if r.random() < green else 'yard', I, z, z + .001)
    if area(I) > 3e-4:
        for _ in range(int(area(I) / 4e-4) + 1): x, y = pick(r, I); not hit(x, y, R, .01) and tree(m, r, x, y, z, r.uniform(.009, .013))
    n = len(B); base = r.choice(('stone', 'stone', 'stone2', 'stone3')); st0 = 'mansard' if kind == 'mansion' else 'gable'
    for i in range(n):
        p, q = B[i], B[(i + 1) % n]; L = math.hypot(q[0] - p[0], q[1] - p[1]); u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); s = D * .98 if L > D * 1.7 else L; e = L
        while s < e - .018:
            w = min(r.uniform(.055, .125), e - s); w = e - s if e - s - w < .03 else w; a, b = (p[0] + u[0] * s, p[1] + u[1] * s), (p[0] + u[0] * (s + w - .001), p[1] + u[1] * (s + w - .001)); s += w; o = (-u[1] * D / 2, u[0] * D / 2)
            if any(hit(x + o[0], y + o[1], R, .016) for x, y in (a, b, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))) or r.random() < .035: continue
            st = r.choices((st0, 'gable', 'mansard', 'flat'), (5, 1.6, 1.4, 1.5))[0]; row(m, r, a, b, z, D, h * r.uniform(.84, 1.16), st, base if r.random() < .7 else r.choice(('stone', 'stone2', 'stone3')), r.choice(('slate', 'slate', 'slate', 'slate2', 'lead')), lit, r.random() < .4)
def pick(r, P):
    """多边形里随便一点"""
    c = cen(P); i = r.randrange(len(P)); a, b = P[i], P[(i + 1) % len(P)]; s, t = r.random(), math.sqrt(r.random()) * .85; return c[0] + (a[0] + (b[0] - a[0]) * s - c[0]) * t, c[1] + (a[1] + (b[1] - a[1]) * s - c[1]) * t

# ---------- 塔 ----------
def sq(w, c=.24, x=0, y=0, a=0):
    """切掉四角的方形"""
    h = w / 2; k = h * (1 - c * 2); P = [(k, -h), (h, -k), (h, k), (k, h), (-k, h), (-h, k), (-h, -k), (-k, -h)]; ca, sa = math.cos(a), math.sin(a); return [(x + ca * p - sa * q, y + sa * p + ca * q) for p, q in P]
def pier(m, r, x, y, z, w, d, z1, lit=.12, a=0, k='tower', kd='towerd', kl='towerl', sp=.0155, band=.052, cap=True):
    """方楼：竖肋、横带，肋之间是暗的窗槽，零星亮灯"""
    m.box(kd, x, y, z, w - .004, d - .004, z1 - z - .002, a)
    for i in range(4):
        b = a + i * math.pi / 2; n = (math.sin(b), -math.cos(b)); W, D = (w, d) if i % 2 == 0 else (d, w); c = max(2, round(W / sp)); px, py = x + n[0] * D / 2, y + n[1] * D / 2
        for j in range(c + 1): s = (j / c - .5) * (W - .006); m.box(k if 0 < j < c else kl if n[1] < 0 else k, px - n[1] * s, py + n[0] * s, z, .0062, .008, z1 - z, b)
        for j in range(1, int((z1 - z) / band) + 1): z1 - z - j * band > .02 and m.box(k, px + n[0] * .001, py + n[1] * .001, z1 - j * band, W, .008, .006, b)
        if n[1] < .35:
            for j in range(c):
                s = ((j + .5) / c - .5) * (W - .006)
                for t in range(int((z1 - z) / (band / 2))):
                    if r.random() < lit * (.3 + 1.5 * wave(x * 9 + s * 20, (z + t * band / 2) * 3)): quad(m, 'glow', px - n[1] * s - n[0] * .0012, py + n[0] * s - n[1] * .0012, z + .008 + t * band / 2, .0075, .011, n)
    if cap: m.box(kl, x, y, z1 - .003, w + .005, d + .005, .006, a); m.box(kd, x, y, z1 + .003, w - .012, d - .012, .0006, a); m.box(k, x + w * .1, y + d * .1, z1, w * .42, d * .42, .014, a)
def frustum(m, k, A, B, z0, z1): n = len(A); m.add(k, [(*p, z0) for p in A] + [(*p, z1) for p in B], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))])
def shaft(m, r, x, y, L, ribs, lit, band=.048):
    """主塔的一节：L 是 [(高, 宽)…]，竖肋跟着弧线走"""
    for (z0, w0), (z1, w1) in zip(L, L[1:]):
        frustum(m, 'towerd', sq(w0 - .006, .20, x, y), sq(w1 - .006, .20, x, y), z0, z1)
        for i in range(4):
            b = i * math.pi / 2; n = (math.sin(b), -math.cos(b)); P = lambda w, s, o=0: (x + n[0] * (w / 2 + o) - n[1] * s * w * .30, y + n[1] * (w / 2 + o) + n[0] * s * w * .30)
            for j in range(ribs): s = -1 + 2 * j / (ribs - 1); e = j in (0, ribs - 1); bar(m, 'towerl' if e else 'tower', (*P(w0, s), z0), (*P(w1, s), z1), .0085 if e else .0062, .009, (n[0], n[1], 0))
            c = math.pi / 4 + b; nc = (math.sin(c), -math.cos(c)); g = lambda w, s: (x + nc[0] * w * .5 * 1.131 - nc[1] * s * w * .14, y + nc[1] * w * .5 * 1.131 + nc[0] * s * w * .14)
            for s in (-.62, 0, .62): bar(m, 'tower', (*g(w0, s), z0), (*g(w1, s), z1), .0062, .009, (nc[0], nc[1], 0))
            if n[1] < .35:
                t = z0 + .006
                while t < z1 - .012:
                    w = w0 + (w1 - w0) * (t - z0) / (z1 - z0)
                    for j in range(ribs - 1):
                        s = -1 + 2 * (j + .5) / (ribs - 1)
                        if r.random() < lit * (.2 + 1.7 * wave(j * .23, t * 4, 2)): quad(m, 'glow', *P(w, s, -.0004), t, .0070, .0105, n)
                    t += .0165
    z = L[0][0] + band; W = lambda z: next(w0 + (w1 - w0) * (z - z0) / (z1 - z0) for (z0, w0), (z1, w1) in zip(L, L[1:]) if z0 <= z <= z1)
    while z < L[-1][0] - band * .5: m.prism('tower', sq(W(z) + .006, .20, x, y), z, z + .006); z += band
    z, w = L[-1]; m.prism('towerl', sq(w + .012, .20, x, y), z - .006, z + .003); m.prism('towerd', sq(w - .004, .20, x, y), z + .003, z + .0035)
def main_tower(m, r):
    X, Y = 0, .04; Z = D0
    shaft(m, r, X, Y, [(Z, .375), (.160, .318), (.205, .270), (.27, .230), (.36, .202), (.460, .190)], 10, .13)       # 往外撇的塔脚
    shaft(m, r, X, Y, [(.460, .170), (.590, .159)], 9, .15); shaft(m, r, X, Y, [(.590, .149), (.705, .141)], 8, .12)
    shaft(m, r, X, Y, [(.705, .110), (.92, .102), (1.118, .098)], 6, .055, .068)
    m.prism('tower', sq(.098, .2, X, Y), 1.120, 1.152, .64); m.prism('towerl', sq(.067, .2, X, Y), 1.151, 1.155); m.prism('tower', sq(.044, .2, X, Y), 1.155, 1.166); m.prism('tower', sq(.052, .2, X, Y), 1.166, 1.194, .18); bar(m, 'towerl', (X, Y, 1.185), (X, Y, 1.213), .0085)
    for i in range(8):                                                                                  # 塔脚的弧形扶壁
        b = (i // 2) * math.pi / 2; n = (math.sin(b), -math.cos(b)); s = (.062, -.062)[i % 2]; C = [(Z, .262), (Z + .018, .216), (Z + .05, .178), (Z + .11, .143), (Z + .20, .114), (Z + .32, .097)]
        for (z0, d0), (z1, d1) in zip(C, C[1:]): bar(m, 'towerl', (X + n[0] * d0 - n[1] * s, Y + n[1] * d0 + n[0] * s, z0), (X + n[0] * d1 - n[1] * s, Y + n[1] * d1 + n[0] * s, z1), .011, .020, (n[0], n[1], 0))
    for x, y, w, d, z1 in ((-.112, .004, .046, .084, .655), (-.152, -.016, .040, .066, .480), (-.132, .072, .064, .052, .560), (-.190, .022, .040, .074, .365), (-.176, -.074, .036, .038, .262),      # 西侧，一级级往外落
                           (.110, .010, .044, .076, .590), (.104, .074, .048, .048, .670), (.150, -.020, .040, .060, .430), (.154, .056, .048, .056, .505), (.190, .014, .040, .074, .330), (.176, -.076, .036, .040, .275),      # 东侧
                           (0, .150, .140, .054, .560), (-.02, .200, .190, .046, .320)): pier(m, r, X + x, Y + y, Z, w, d, z1, .12)
    for x, y, z0, z1 in ((-.092, -.052, .30, .815), (-.112, -.034, .65, .935), (-.132, -.006, .65, .850), (-.098, .034, .65, .895)):      # 西侧的细尖杆
        bar(m, 'towerl', (X + x, Y + y, z0), (X + x, Y + y, z1 - .05), .0125); bar(m, 'towerl', (X + x, Y + y, z1 - .05), (X + x, Y + y, z1), .007)
        for z in (.735, .785): z < z1 - .04 and bar(m, 'tower', (X + x, Y + y, z), (X - .05, Y + y, z), .006)
    for x, y, z0, z1 in ((.098, .020, .58, .690), (.124, -.012, .58, .650), (.114, .084, .665, .770)): bar(m, 'towerl', (X + x, Y + y, z0), (X + x, Y + y, z1), .0085)      # 东肩上几根短的
    for z, x in ((.47, .130), (.52, .130), (.56, .130)): m.box('tower', X + x + .012, Y - .01, z, .036, .040, .006)
    m.box('stone2', X, Y - .235, Z, .105, .050, .040); m.box('cope', X, Y - .235, Z + .040, .112, .056, .005); m.box('towerd', X, Y - .235, Z + .045, .080, .034, .010)       # 正门的门厅，一排柱子
    for i in range(7): m.box('cope', X - .045 + i * .015, Y - .264, Z, .0065, .0065, .038); i < 6 and quad(m, 'glow' if i in (1, 2, 3, 4) else 'pane', X - .0375 + i * .015, Y - .2605, Z + .003, .0075, .026, (0, -1))
    m.box('cope', X, Y - .280, Z, .125, .024, .006); m.box('cope', X, Y - .296, Z, .140, .016, .003)
def sqtower(m, r, x, y, w, z1, kind, a=0, k=('stone2', 'shade', 'cope')):
    """矮一大截的方塔：顶上收一两层"""
    H = z1 - D0; b = D0 + H * (.76 if kind != 'flat' else .97); pier(m, r, x, y, D0, w, w, b, .20, a, *k, sp=.0145, band=.046, cap=kind == 'flat')
    if kind == 'flat': return
    m.box(k[2], x, y, b - .003, w + .006, w + .006, .006, a); t = b + H * .12; pier(m, r, x, y, b, w * .72, w * .72, t, .1, a, *k, sp=.013, band=.04, cap=False); m.box(k[2], x, y, t - .002, w * .72 + .006, w * .72 + .006, .005, a)
    if kind == 'step': m.box(k[0], x, y, t, w * .46, w * .46, z1 - t - .012, a); m.box(k[2], x, y, z1 - .012, w * .52, w * .52, .004, a); bar(m, k[2], (x, y, z1 - .01), (x, y, z1 + .035), .007)
    else: m.prism('lead', [(x + math.cos(a + i * math.pi / 2 + math.pi / 4) * w * .52, y + math.sin(a + i * math.pi / 2 + math.pi / 4) * w * .52) for i in range(4)], t + .003, z1 - .01, .12); bar(m, k[2], (x, y, z1 - .02), (x, y, z1 + .035), .007)
def clock(m, r, x, y):
    """尖顶钟楼：方塔身、大一圈的钟室、陡的四坡尖顶"""
    Z, w = D0, .066; m.box('stone3', x, y, Z, .110, .100, .040); ring(m, 'cope', [(x - .055, y - .05), (x + .055, y - .05), (x + .055, y + .05), (x - .055, y + .05)], .006, Z + .040, .005)
    pier(m, r, x, y, Z, w, w, .335, .10, 0, 'stone2', 'shade', 'cope', sp=.0135, band=.050, cap=False); m.box('cope', x, y, .330, w + .016, w + .016, .007)
    m.box('stone2', x, y, .337, w + .010, w + .010, .064); m.box('cope', x, y, .401, w + .022, w + .022, .006)
    for i in range(4): b = i * math.pi / 2; c = b + math.pi / 4; m.box('cope', x + math.cos(c) * (w + .010) * .707, y + math.sin(c) * (w + .010) * .707, .337, .010, .010, .080, 0); n = (math.sin(b), -math.cos(b)); d = (w + .010) / 2; O = lambda R, e: [(x + n[0] * (d + e) - n[1] * R * math.cos(t), y + n[1] * (d + e) + n[0] * R * math.cos(t), .369 + R * math.sin(t)) for t in [(j + .5) * math.pi / 5 for j in range(10)]]; m.add('pane', O(.0290, .0014), [tuple(range(10))]); m.add('clock', O(.0245, .0024), [tuple(range(10))]); bar(m, 'pane', (x + n[0] * (d + .0034), y + n[1] * (d + .0034), .369), (x + n[0] * (d + .0034), y + n[1] * (d + .0034), .388), .0035); bar(m, 'pane', (x + n[0] * (d + .0034), y + n[1] * (d + .0034), .369), (x + n[0] * (d + .0034) - n[1] * .012, y + n[1] * (d + .0034) + n[0] * .012, .373), .0035)
    S = lambda q: poly(4, q * .7071, math.pi / 4, x, y); frustum(m, 'lead', S(w + .020), S(w * .74), .407, .432); m.box('cope', x, y, .432, w * .70, w * .70, .005); m.box('shade', x, y, .437, w * .52, w * .52, .012); frustum(m, 'lead', S(w * .68), S(.004), .449, .540); bar(m, 'cope', (x, y, .53), (x, y, .565), .0055)
def dome(m, r, x, y, R, z, drum, k, wk, cols=14, n=20):
    """圆顶：鼓座一圈柱子、半球带肋、小亭子、尖"""
    m.prism('shade', poly(n, R * .90, 0, x, y), z, z + drum); m.prism('cope', poly(n, R * 1.12, 0, x, y), z, z + .006); m.prism('cope', poly(n, R * 1.10, 0, x, y), z + drum - .006, z + drum + .001)
    for i in range(cols): t = 2 * math.pi * i / cols; m.box(wk, x + math.cos(t) * R, y + math.sin(t) * R, z, .0068, .0068, drum - .003, t)
    q = z + drum; L = [(R * math.cos(t), q + R * 1.06 * math.sin(t)) for t in [i * math.pi / 2 / 7 for i in range(7)]] + [(R * .16, q + R * 1.05)]
    for (a, z0), (b, z1) in zip(L, L[1:]): frustum(m, k, poly(n, a, 0, x, y), poly(n, b, 0, x, y), z0, z1)
    for i in range(10):
        t = 2 * math.pi * i / 10
        for (a, z0), (b, z1) in zip(L[:-1], L[1:]): bar(m, 'slate2' if k == 'dome' else 'cope', (x + math.cos(t) * a, y + math.sin(t) * a, z0), (x + math.cos(t) * b, y + math.sin(t) * b, z1), .0045, .004, (math.cos(t), math.sin(t), .01))
    z = q + R * 1.05; m.prism('cope', poly(8, R * .24, 0, x, y), z - .002, z + .004); m.prism(wk, poly(8, R * .15, 0, x, y), z, z + R * .34); m.prism('cope', poly(8, R * .20, 0, x, y), z + R * .34, z + R * .38); m.prism(k, poly(8, R * .17, 0, x, y), z + R * .38, z + R * .60, .2); bar(m, 'cope', (x, y, z + R * .55), (x, y, z + R * .85), .006); return z
def scaffold(m, x, y, R, z0, z1, a0, a1, st=.028, na=9, k='steel'):
    """圆顶外面搭的半圈脚手架"""
    A = [math.radians(a0 + (a1 - a0) * i / na) for i in range(na + 1)]; Z = [z0 + (z1 - z0) * i / max(1, round((z1 - z0) / st)) for i in range(max(1, round((z1 - z0) / st)) + 1)]; P = lambda a, e, z: (x + math.cos(a) * (R + e), y + math.sin(a) * (R + e), z)
    for a in A:
        for e in (0, .016): bar(m, k, P(a, e, z0), P(a, e, z1 + .010), .0042)
    for z in Z[1:]:
        for a, b in zip(A, A[1:]): bar(m, k, P(a, .016, z), P(b, .016, z), .0045); bar(m, k, P(a, 0, z), P(b, 0, z), .0035)
def crane(m, x, y, z, h, a, L=.15):
    """塔吊：细桅杆，长臂短臂，两根拉索"""
    t = z + h; u = (math.cos(a), math.sin(a)); bar(m, 'crane', (x, y, z), (x, y, t + .035), .0085); E = lambda s, q: (x + u[0] * s, y + u[1] * s, q); bar(m, 'crane', E(-.05, t), E(L, t), .0075, .0085); bar(m, 'crane', E(0, t + .035), E(L * .7, t + .004), .0045); bar(m, 'crane', E(0, t + .035), E(-.045, t + .004), .0045); m.box('iron', *E(-.045, 0)[:2], t - .012, .016, .013, .014, a); bar(m, 'iron', E(L * .8, t), E(L * .8, t - .05), .004)
def unfinished(m, r, x, y, w, d, h, a):
    """还没修好的楼：楼板、柱子、一面脚手架"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y: (x + ca * X - sa * Y, y + sa * X + ca * Y); n = int(h / .024)
    for i in range(n): m.box('stone2', x, y, D0 + .021 + i * .024, w, d, .004, a)
    for i in range(5):
        for j in (-.5, 0, .5): X, Y = T((i / 4 - .5) * (w - .008), j * (d - .008)); m.box('stone3', X, Y, D0, .007, .007, n * .024 + r.choice((0, .010, .016)), a)
    m.box('stone', *T(-w * .26, d * .05), D0, w * .44, d * .8, h * .86, a)
    for i in range(7): X, Y = T((i / 6 - .5) * w * 1.06, -d / 2 - .010); bar(m, 'steel', (X, Y, D0), (X, Y, D0 + h + .012), .0045)
    for i in range(n): bar(m, 'crane', (*T(-w * .54, -d / 2 - .009), D0 + .022 + i * .024), (*T(w * .54, -d / 2 - .009), D0 + .022 + i * .024), .012, .003)

# ---------- 平台、城墙、长炮 ----------
def track(m, x, y, a, n, L=.088):
    """一段履带的侧面：两头圆，里面几个轮子"""
    u = (math.cos(a), math.sin(a)); pr = [(-L / 2 + .014, -.03), (L / 2 - .014, -.03), (L / 2, -.012), (L / 2, .026), (L / 2 - .014, .042), (-L / 2 + .014, .042), (-L / 2, .026), (-L / 2, -.012)]; F = lambda o: [(x + u[0] * s - n[0] * o, y + u[1] * s - n[1] * o, z) for s, z in pr]; m.add('iron', F(0) + F(.034), [tuple(range(8))] + [(i, i + 8, (i + 1) % 8 + 8, (i + 1) % 8) for i in range(8)])
    for s in (-.026, 0, .026): m.add('steel', [(x + u[0] * (s + .0095 * math.cos(t)) + n[0] * .0012, y + u[1] * (s + .0095 * math.cos(t)) + n[1] * .0012, .008 + .0125 * math.sin(t)) for t in [i * math.pi / 4 for i in range(8)]], [tuple(range(8))])
def clipout(P, name, t):
    """把外沿那几条边往里收 t"""
    for i in OUT[name]: p, q = LON[name][i], LON[name][(i + 1) % len(LON[name])]; L = math.hypot(q[0] - p[0], q[1] - p[1]); n = (-(q[1] - p[1]) / L, (q[0] - p[0]) / L); P = clip(P, (p[0] + n[0] * t, p[1] + n[1] * t), n)
    return P
def deck(m, r, name):
    """平台：上面一条浅色侧壁，下面缩进去的黑铁动力层，露一排履带"""
    P = LON[name]; I = inset(P, .034); m.prism('iron2', I, -.3, .056); Q = clipout(P, name, .040); m.prism('hulld', Q, .052, D0 - .001); m.prism('pave', inset(Q, .004), D0 - .002, D0 + .0005); m.prism('floor' if name == 'works' else 'street', clipout(inset(P, .040), name, .082), D0, D0 + .001)
    for i, (p, q) in enumerate(edges(P)):
        o = i in OUT[name]; L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (math.sin(a), -math.cos(a)); mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        if L < .06: continue
        for x, y, b, _ in along(p, q, .100, .012): track(m, x - n[0] * .010, y - n[1] * .010, b, n, min(.088, L * .8))
        if not o:
            m.box('hull', mx - n[0] * .002, my - n[1] * .002, .056, L, .008, .020, a); m.box('hull', mx - n[0] * .002, my - n[1] * .002, D0 - .024, L, .009, .022, a)
            for x, y, b, _ in along(p, q, .042, .008): m.box('hull', x, y, .056, .009, .010, D0 - .058, b)
            m.box('rail', mx - n[0] * .010, my - n[1] * .010, D0, L - .02, .0065, .013, a)                 # 靠缝的边只有矮护栏
            for x, y, b, _ in along(p, q, .075, .01): m.box('rail', x - n[0] * .010, y - n[1] * .010, D0, .008, .009, .0145, b)
W0, WT, WH = .034, .072, .205                                                                          # 墙往里斜多少、墙头里沿在哪、墙头高
def rampart(m, r, name):
    P = LON[name]; A = inset(P, W0); B = inset(P, WT); n = len(P)
    for i in OUT[name]:
        j = (i + 1) % n; p, q, a, b, c, d = P[i], P[j], A[i], A[j], B[i], B[j]; N = unit((q[1] - p[1], p[0] - q[0])); L = math.hypot(q[0] - p[0], q[1] - p[1]); an = math.atan2(q[1] - p[1], q[0] - p[0])
        m.add('wall', [(*p, .056), (*q, .056), (*b, WH), (*a, WH)], [(0, 1, 2, 3)]); m.add('wallh', [(*a, WH), (*b, WH), (*d, WH), (*c, WH)], [(0, 1, 2, 3)]); m.add('walld', [(*d, D0), (*c, D0), (*c, WH), (*d, WH)], [(0, 1, 2, 3)]); m.add('walld', [(*p, .056), (*a, WH), (*c, WH), (*c, .056)], [(0, 1, 2, 3)]); m.add('walld', [(*q, .056), (*b, WH), (*d, WH), (*d, .056)], [(0, 1, 2, 3)])
        F = lambda t, z, o=0: (lambda k: (p[0] + (q[0] - p[0]) * t + ((a[0] - p[0]) * (1 - t) + (b[0] - q[0]) * t) * k + N[0] * o, p[1] + (q[1] - p[1]) * t + ((a[1] - p[1]) * (1 - t) + (b[1] - q[1]) * t) * k + N[1] * o, z))((z - .056) / (WH - .056))
        bar(m, 'wallh', F(0, WH + .003, -.004), F(1, WH + .003, -.004), .008, .009); bar(m, 'wall', F(.02, WH + .002, -.036), F(.98, WH + .002, -.036), .005, .009)                         # 墙头外沿一道矮挡，里沿一道栏
        bar(m, 'wallh', F(0, .108, .001), F(1, .108, .001), .006, .006); bar(m, 'hulld', F(0, .064, .001), F(1, .064, .001), .006, .012)
        k = max(2, round(L / .062))
        for s in range(k + 1): t = min(max(s / k, .01), .99); bar(m, 'wallh' if s % 3 == 0 else 'wall', F(t, .056, .002), F(t, WH - .002, .002), .013, .012, (N[0], N[1], 0))
        for s in range(k):                                                                            # 板缝、射孔、几盏灯
            t = (s + .5) / k; e = r.random()
            if N[1] < .4: e < .55 and bar(m, 'walld', F(t, .118, .0008), F(t, .188, .0008), .007 if e < .3 else .022, .001, (N[0], N[1], 0)); e > .72 and [bar(m, 'walld', F(t + o / L, .140, .0008), F(t + o / L, .172, .0008), .006, .001, (N[0], N[1], 0)) for o in (-.014, 0, .014)]; r.random() < .22 and bar(m, 'glow', F(t + .012 / L, .080, .001), F(t + .012 / L, .087, .001), .009, .002, (N[0], N[1], 0))
            s % 2 and bar(m, 'walld', F(t, .076, .0006), F(t, .098, .0006), .034, .001, (N[0], N[1], 0))
        for x, y, b_, nn in along(F(.12, WH)[:2], F(.88, WH)[:2], .11): r.random() < .5 and m.box(r.choice(('hulld', 'iron', 'wall')), x - N[0] * .022, y - N[1] * .022, WH, r.uniform(.014, .034), .014, r.uniform(.008, .013), an)
        if L > .3 and N[1] < .2 and (name, i) in (('works', 0), ('se', 1)):                                                                      # 地块边上的升降梯
            t = .27 if name != 'se' else .30; x, y, _ = F(t, .1); m.box('walld', x + N[0] * .004, y + N[1] * .004, -.02, .034, .034, .165, an); [m.box('wallh', x + N[0] * .010 + math.cos(an) * s, y + N[1] * .010 + math.sin(an) * s, -.02, .007, .032, .185, an) for s in (-.018, .018)]; m.box('wallh', x + N[0] * .010, y + N[1] * .010, .165, .046, .036, .010, an); quad(m, 'warm', x + N[0] * .0225, y + N[1] * .0225, .075, .013, .012, N)
def bastion(m, r, x, y, R=.094, h=.226):
    """圆筒墙墩：往里收的大灰筒，竖缝，顶上一圈亮沿，里面是低下去的平台"""
    n = 24; k = .66; T = R * k; H = h - .006; m.prism('wall', poly(n, R, 0, x, y), -.02, H, k); ring(m, 'wallh', poly(n, T * 1.03, 0, x, y), T * .09, H - .004, .009); m.prism('hull', poly(n, T * .95, 0, x, y), H, H + .002); a = math.atan2(y, x); q = lambda z: R + (T - R) * (z + .02) / (h + .02)
    ring(m, 'wall', poly(n, T * .66, 0, x, y), T * .08, H, .004); m.box('hulld', x - math.cos(a) * T * .62, y - math.sin(a) * T * .62, H, .020, .036, .016, a); m.box('wallh', x - math.cos(a) * T * .62, y - math.sin(a) * T * .62, H + .016, .023, .039, .003, a)
    for z in (.108, h - .050): m.prism('wallh', poly(n, q(z) * 1.022, 0, x, y), z, z + .005)
    for i in range(n):
        t = (i + .5) * 2 * math.pi / n; u = (math.cos(t), math.sin(t)); c = math.cos(math.pi / n)
        if u[1] < .5 and i % 2 == 0: bar(m, 'walld', (x + u[0] * q(.12) * c, y + u[1] * q(.12) * c, .12), (x + u[0] * q(h - .055) * c, y + u[1] * q(h - .055) * c, h - .055), .0065, .002, (u[0], u[1], 0))
        if u[1] < .2 and i % 4 == 1: quad(m, 'glow' if r.random() < .4 else 'pane', x + u[0] * (q(h - .036) * c + .002), y + u[1] * (q(h - .036) * c + .002), h - .036, .008, .009, u)
def pylon(m, r, p, d, N, w=.070, h=.230):
    """缝口的方墙墩：城墙断在这里，斜着收头。p 是缝口的角，d 是墙从这里往哪走，N 朝外"""
    G = lambda s, t, z: (p[0] + d[0] * s - N[0] * t, p[1] + d[1] * s - N[1] * t, z); v = [G(-.004, -.020, .02), G(w, -.020, .02), G(w, .092, .02), G(-.004, .092, .02), G(.008, .018, h), G(w - .012, .018, h), G(w - .012, .086, h), G(.008, .086, h)]; F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]; m.add('wall', v, F); c = [(v[i][0], v[i][1]) for i in (4, 5, 6, 7)]; c = c if area(c) > 0 else c[::-1]; ring(m, 'wallh', c, .010, h - .002, .010); f = lambda s, z: G(-.004 + s * (w + .004) + (.012 if s < .5 else -.012) * (z - .02) / (h - .02), -.020 + .038 * (z - .02) / (h - .02) - .001, z)
    for t in (.07, .93): bar(m, 'wallh', f(t, .03), f(t, h - .002), .009, .010, (N[0], N[1], 0))
    for t in (.33, .5, .67): bar(m, 'walld', f(t, .125), f(t, .196), .007, .002, (N[0], N[1], 0))
    bar(m, 'wallh', f(0, .108), f(1, .108), .006, .008); r.random() < .8 and bar(m, 'glow', f(.5, .212), f(.5, .220), .008, .004, (N[0], N[1], 0))
def gun(m, x, y, deg, L=.25, up=21):
    """架在黑铁多边形炮座上的长炮：斜裙座、转台、方炮管、挑起来的炮口，挂一面蓝旗"""
    a = math.radians(deg); e = math.radians(up); u = (math.cos(a), math.sin(a)); v = (-u[1], u[0]); Z = WH - .02; P = lambda s, t, z: (x + u[0] * s + v[0] * t, y + u[1] * s + v[1] * t, z); O = lambda R: poly(8, R, a + math.pi / 8, x, y)
    m.prism('iron', O(.066), D0 - .01, Z + .012); frustum(m, 'iron', O(.040), O(.066), .07, D0 - .01); m.prism('steel', O(.069), Z + .012, Z + .017); frustum(m, 'iron', O(.060), O(.026), Z + .017, Z + .066); C = (lambda s, h, t=0: (x + u[0] * (s * math.cos(e) - h * math.sin(e)) + v[0] * t, y + u[1] * (s * math.cos(e) - h * math.sin(e)) + v[1] * t, Z + .070 + s * math.sin(e) + h * math.cos(e)))
    for i in range(8): b = a + math.pi / 8 + i * math.pi / 4; c = (math.cos(b), math.sin(b)); bar(m, 'steel', (x + c[0] * .061, y + c[1] * .061, Z + .018), (x + c[0] * .027, y + c[1] * .027, Z + .067), .0055)
    m.box('iron', x, y, Z + .058, .046, .052, .022, a)
    for t in (-.021, .021): bar(m, 'iron', P(.036, t * 1.6, Z + .018), C(.075, -.012, t * .5), .009, .012); bar(m, 'steel', P(-.052, t * 1.7, Z + .020), C(-.020, .004, t), .007)
    bar(m, 'iron', C(-.060, .004), C(.060, .004), .040, .042); bar(m, 'iron', C(.05, .006), C(L * .62, .006), .027, .031); bar(m, 'iron', C(L * .60, .005), C(L * .90, .005), .022, .024); bar(m, 'iron', C(L * .88, .007), C(L, .007), .029, .032); bar(m, 'iron', C(L * .90, .024), C(L * 1.02, .040), .008, .018)
    bar(m, 'steel', C(-.055, .0265), C(L * .9, .0235), .012, .004); bar(m, 'ochre', C(L * .36, .006), C(L * .47, .006), .0285, .0325); bar(m, 'steel', C(.06, .0175, .0145), C(L * .9, .014, .0125), .003, .003)
    q = C(L * .86, -.010); m.add('flag', [(q[0] - u[0] * .010, q[1] - u[1] * .010, q[2]), (q[0] + u[0] * .010, q[1] + u[1] * .010, q[2]), (q[0] + u[0] * .012, q[1] + u[1] * .012, q[2] - .052), (q[0] + u[0] * .001, q[1] + u[1] * .001, q[2] - .064), (q[0] - u[0] * .008, q[1] - u[1] * .008, q[2] - .050)], [(0, 1, 2, 3, 4)])
def bridge(m, p, q, w=.040):
    """缝上的短桥：桥面、两边栏杆、四个桥头墩、底下的拱"""
    a = math.atan2(q[1] - p[1], q[0] - p[0]); u = (math.cos(a), math.sin(a)); v = (-u[1], u[0]); p, q = (p[0] - u[0] * .014, p[1] - u[1] * .014), (q[0] + u[0] * .014, q[1] + u[1] * .014); bar(m, 'pave', (*p, D0 - .003), (*q, D0 - .003), w, .014)
    for s in (-1, 1):
        o = (v[0] * s * w / 2, v[1] * s * w / 2); bar(m, 'cope', (p[0] + o[0], p[1] + o[1], D0 + .011), (q[0] + o[0], q[1] + o[1], D0 + .011), .006, .014); bar(m, 'hull', (p[0] + o[0] * .8, p[1] + o[1] * .8, D0 - .045), ((p[0] + q[0]) / 2 + o[0] * .8, (p[1] + q[1]) / 2 + o[1] * .8, D0 - .012), .007, .010); bar(m, 'hull', (q[0] + o[0] * .8, q[1] + o[1] * .8, D0 - .045), ((p[0] + q[0]) / 2 + o[0] * .8, (p[1] + q[1]) / 2 + o[1] * .8, D0 - .012), .007, .010)
        for e in (p, q): m.box('stone2', e[0] + o[0] * 1.2, e[1] + o[1] * 1.2, D0, .015, .015, .034, a); m.box('cope', e[0] + o[0] * 1.2, e[1] + o[1] * 1.2, D0 + .034, .019, .019, .004, a); s > 0 and m.box('glow', e[0] + o[0] * 1.2, e[1] + o[1] * 1.2, D0 + .038, .006, .006, .006, a)

# ---------- 工厂 ----------
def hall(m, r, x, y, w, L, h, a, kind, k='brick', teeth=6):
    """红砖长厂房：南头一面山墙，两侧壁柱和高窗；屋顶是锯齿形（朝北的斜面吃光）或双坡带天窗"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z=0: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, l = w / 2, L / 2; H = D0 + h; m.box(k, x, y, D0, w, L, h, a)
    C = [T(-W, -l)[:2], T(W, -l)[:2], T(W, l)[:2], T(-W, l)[:2]]
    for i, (p, q) in enumerate(edges(C)):
        b = math.atan2(q[1] - p[1], q[0] - p[0]); n = (math.sin(b), -math.cos(b)); S = math.hypot(q[0] - p[0], q[1] - p[1]); c = list(along(p, q, .024, .004)); m.box('cope' if i == 0 else 'brick2', (p[0] + q[0]) / 2 + n[0] * .001, (p[1] + q[1]) / 2 + n[1] * .001, H - .006, S, .006, .006, b)
        for x_, y_, b, _ in c: m.box('brick2', x_ - n[1] * S / len(c) / 2, y_ + n[0] * S / len(c) / 2, D0, .0065, .008, h - .004, b); n[1] < .35 and (quad(m, 'glow' if r.random() < .32 else 'pane', x_ + n[0] * .0012, y_ + n[1] * .0012, D0 + h * .42, .0105, h * .38, n), quad(m, 'pane', x_ + n[0] * .0012, y_ + n[1] * .0012, D0 + .004, .012, h * .20, n))
    if kind == 'saw':
        t = L / teeth
        for i in range(teeth):
            y0 = -l + i * t; z1 = H + .019; v = [T(-W, y0, H), T(W, y0, H), T(W, y0 + t, H), T(-W, y0 + t, H), T(-W, y0 + t * .10, z1), T(W, y0 + t * .10, z1)]; m.add('saw', v, [(4, 5, 2, 3)]); m.add(k, v, [(1, 2, 5), (3, 0, 4)]); m.add('steel', v, [(0, 1, 5, 4)]); bar(m, 'cope', v[4], v[5], .0045, .0045)
            g = (sa, -ca); c = int(w / .017)
            for j in range(c): X = (-W + .006) + (j + .5) * (w - .012) / c; X_, Y_, _ = T(X, y0 + t * .04); m.add('glow' if r.random() < .16 else 'glass', [T(X - .0065, y0 + t * .012 - .0006, H + .0035), T(X + .0065, y0 + t * .012 - .0006, H + .0035), T(X + .0065, y0 + t * .085 - .0006, H + .0155), T(X - .0065, y0 + t * .085 - .0006, H + .0155)], [(0, 1, 2, 3)])
    else:
        z1 = H + w * .34; v = [T(-W - .003, -l - .003, H), T(0, -l - .003, z1), T(W + .003, -l - .003, H), T(-W - .003, l + .003, H), T(0, l + .003, z1), T(W + .003, l + .003, H)]; m.add('rust', v, [(0, 1, 4, 3), (1, 2, 5, 4)]); m.add(k, v, [(0, 2, 1), (3, 4, 5)]); bar(m, 'cope', T(-W - .002, -l - .004, H + .002), T(0, -l - .004, z1 + .003), .007, .006); bar(m, 'cope', T(W + .002, -l - .004, H + .002), T(0, -l - .004, z1 + .003), .007, .006)
        m.box('steel', x, y, z1 - w * .10, w * .30, L * .84, w * .16, a); m.add('slate2', [T(-w * .19, -L * .43, z1 + w * .06), T(0, -L * .43, z1 + w * .13), T(w * .19, -L * .43, z1 + w * .06), T(-w * .19, L * .43, z1 + w * .06), T(0, L * .43, z1 + w * .13), T(w * .19, L * .43, z1 + w * .06)], [(0, 1, 4, 3), (1, 2, 5, 4), (0, 2, 1)])
        O = [T(.0095 * math.cos(t), -l - .0045, H + w * .12 + .0095 * math.sin(t)) for t in [i * math.pi / 5 for i in range(10)]]; m.add('glow', O, [tuple(range(10))])
        for s in (-1, 1): bar(m, 'pane', T(s * w * .152, -L * .40, z1 + w * .02), T(s * w * .152, L * .40, z1 + w * .02), .002, w * .07)
def stack(m, x, y, z1, R=.0225, k='brick'):
    """锥形高烟囱：方墩座、收分的筒、两道箍、熏黑的口"""
    m.box('brick2', x, y, D0, R * 2.5, R * 2.5, .045); m.box('cope', x, y, D0 + .045, R * 2.6, R * 2.6, .004); h = z1 - D0; t = .50; m.prism(k, poly(12, R, 0, x, y), D0, z1, t); q = lambda f: R * (1 - (1 - t) * f)
    for f in (.55, .80): m.prism('brickd', poly(12, q(f) * 1.12, 0, x, y), D0 + h * f, D0 + h * f + .006)
    m.prism('brickd', poly(12, q(.9) * 1.04, 0, x, y), D0 + h * .90, z1 - .010, .95); m.prism('cope', poly(12, q(1) * 1.36, 0, x, y), z1 - .011, z1 - .003); m.prism('iron2', poly(12, q(1) * 1.05, 0, x, y), z1 - .004, z1 + .001)
def shed(m, r, x, y, w, L, a, h=.030):
    """长条玻璃铁架拱顶：半圆长筒，一道道肋，南头一面扇形亮窗"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, l = w / 2, L / 2; H = D0 + h; n = 10; A = [math.pi * i / n for i in range(n + 1)]; k = round(L / .021); hr = W * .92
    m.box('stone3', x, y, D0, w + .006, L, h, a)
    for i in range(k):
        y0, y1 = -l + L * i / k, -l + L * (i + 1) / k
        for j in range(n): c = [(-W * math.cos(A[j]), H + hr * math.sin(A[j])), (-W * math.cos(A[j + 1]), H + hr * math.sin(A[j + 1]))]; m.add('warm' if r.random() < .10 and 1 < j < 8 else 'glass', [T(c[0][0], y0, c[0][1]), T(c[0][0], y1, c[0][1]), T(c[1][0], y1, c[1][1]), T(c[1][0], y0, c[1][1])], [(0, 1, 2, 3)])
    for i in range(k + 1):
        Y = -l + L * i / k; e = i % 3 == 0
        for j in range(n): g = lambda t: T(-(W + .001) * math.cos(t), Y, H + (hr + .001) * math.sin(t)); bar(m, 'cope' if i in (0, k) else 'steel', g(A[j]), g(A[j + 1]), .008 if i in (0, k) else .0055 if e else .0042, .005, (0, 0, 1) if 1 < j < 8 else (ca, sa, 0))
    for j in (2, 4, 5, 6, 8): t = A[j]; bar(m, 'steel' if j != 5 else 'cope', T(-(W + .001) * math.cos(t), -l, H + hr * math.sin(t)), T(-(W + .001) * math.cos(t), l, H + hr * math.sin(t)), .0045, .0045)
    for s in (-1, 1): bar(m, 'cope', T(s * (W + .004), -l, H + .001), T(s * (W + .004), l, H + .001), .007, .007)
    F = lambda q, t, o: T(-W * q * math.cos(t), -l - o, H + hr * q * math.sin(t))                       # 南头的扇形窗
    m.add('brick2', [F(1.04, t, .003) for t in A] + [T(W * 1.04, -l - .003, D0), T(-W * 1.04, -l - .003, D0)], [tuple(range(n + 3))])
    for j in range(n): f = .06; t0, t1 = A[j] + f, A[j + 1] - f; m.add('glow' if j not in (0, 3, 9) else 'warm', [F(.36, t0, .0045), F(.86, t0, .0045), F(.86, t1, .0045), F(.36, t1, .0045)], [(0, 1, 2, 3)])
    for j in range(5): X = (j - 2) * w * .18; m.add('pane' if j % 2 else 'glow', [T(X - .0055, -l - .0045, D0 + .003), T(X + .0055, -l - .0045, D0 + .003), T(X + .0055, -l - .0045, D0 + h * .8), T(X - .0055, -l - .0045, D0 + h * .8)], [(0, 1, 2, 3)])
def truss(m, p, q, z, h=.036, w=.030, n=8):
    """横在两栋厂房之间的铁桁架天桥。_glasgow 自己改的（2026-12-29 打磨）：推进最后停在它上面，所以换成锈红的钢梁：两根宽上弦（人就坐在这上面）、竖杆、交叉斜杆、节点板、铆钉、底下的走道格栅"""
    a = math.atan2(q[1] - p[1], q[0] - p[0]); v = (-math.sin(a), math.cos(a)); G = lambda t, s, Z: (p[0] + (q[0] - p[0]) * t + v[0] * s * w / 2, p[1] + (q[1] - p[1]) * t + v[1] * s * w / 2, Z); L = math.hypot(q[0] - p[0], q[1] - p[1]); top = z + h; n = 9; r = random.Random(77)
    bar(m, 'iron', G(0, 0, z - .002), G(1, 0, z - .002), w * .9, .003); [bar(m, 'iron2', G((i + .5) / 46, -.86, z + .0005), G((i + .5) / 46, .86, z + .0005), .0009, .0014) for i in range(46)]
    for s in (-1, 1):
        for k, zz, wide, tall in (('girder', top, .0088, .0070), ('girder2', z + .002, .0070, .0060)):
            bar(m, k, G(-.02, s, zz), G(1.02, s, zz), wide, .0012); bar(m, k, G(-.02, s, zz - tall), G(1.02, s, zz - tall), wide, .0012); bar(m, 'girderd', G(-.02, s, zz - tall / 2), G(1.02, s, zz - tall / 2), .0018, tall)          # 工字梁：上下翼缘和中间的腹板
        for i in range(n + 1): bar(m, 'girder2', G(i / n, s, z), G(i / n, s, top - .006), .0034, .0034)
        for i in range(n):
            bar(m, 'girderd', G(i / n, s, z + .003), G((i + 1) / n, s, top - .009), .0022, .0022); bar(m, 'girder2', G((i + 1) / n, s * .985, z + .003), G(i / n, s * .985, top - .009), .0022, .0022)
        for i in range(n + 1):
            c = G(i / n, s * 1.03, 0); m.box('girder2', c[0], c[1], top - .0155, .0095, .0012, .0085, a); m.box('girder2', c[0], c[1], z + .001, .0095, .0012, .0085, a)
            for d in (-.0032, 0, .0032): e = G(i / n + d / L, s, 0); m.prism('girderl', poly(8, .00062, 0, e[0] + v[0] * s * .0030, e[1] + v[1] * s * .0030), top + .0006, top + .0011, .7); m.prism('girderl', poly(8, .00062, 0, e[0] - v[0] * s * .0030, e[1] - v[1] * s * .0030), top + .0006, top + .0011, .7)
        for i in range(44):                                                                                          # 上翼缘起锈：不规则的一块块，贴着面
            c = G(r.uniform(0, 1), s + r.uniform(-.04, .04), 0); R = r.uniform(.0008, .0026) * (1 + (r.random() < .2)); P = [(c[0] + math.cos(a) * R * 1.9 * e * math.cos(b) - math.sin(a) * R * e * math.sin(b), c[1] + math.sin(a) * R * 1.9 * e * math.cos(b) + math.cos(a) * R * e * math.sin(b)) for b, e in ((k * 6.283 / 13, r.uniform(.55, 1.15)) for k in range(13))]; m.prism(('rusty', 'girderd', 'rusty2', 'rusty')[i % 4], P, top + .0006, top + .00066)
        for t in (0, 1): bar(m, 'girderd', G(t, s, D0), G(t, s, top), .008)
    for i in range(n + 1): bar(m, 'girder2', G(i / n, -1, top - .003), G(i / n, 1, top - .003), .0036, .0030)
    for i in range(n): bar(m, 'girderd', G(i / n, -1, top - .005), G((i + 1) / n, 1, top - .005), .0018, .0018); bar(m, 'girderd', G((i + 1) / n, -1, top - .0055), G(i / n, 1, top - .0055), .0018, .0018)
    c = G(.5, -1.10, 0); m.box('ochre', c[0], c[1], z + .012, L * .20, .003, .014, a)
def column(m, x, y, z1, R=.019, a=0):
    """炼塔：粗钢筒，东边靠着一副铁格架子，隔一段从架子上伸出一块短平台"""
    m.prism('steel', poly(12, R, 0, x, y), D0, z1); m.prism('hull', poly(12, R * 1.08, 0, x, y), z1 - .012, z1 - .006); m.prism('iron', poly(12, R * .98, 0, x, y), z1, z1 + .012, .5); m.prism('hull', poly(12, R * 1.06, 0, x, y), D0 + (z1 - D0) * .5, D0 + (z1 - D0) * .5 + .005); bar(m, 'steel', (x - R * 1.35, y - .006, D0), (x - R * 1.35, y - .006, z1 - .02), .0065)
    k = max(3, round((z1 + .03 - D0) / .034)); t = (z1 + .03 - D0) / k; A, B, S, N = x + R * 1.25, x + R * 2.5, y - R * .75, y + R * .75
    for X in (A, B):
        for Y in (S, N): bar(m, 'iron', (X, Y, D0), (X, Y, z1 + .03), .0055)
    for i in range(k):
        z = D0 + i * t; bar(m, 'iron', (A, S, z), (B, S, z + t), .0045) if i % 2 else bar(m, 'iron', (B, S, z), (A, S, z + t), .0045); bar(m, 'iron', (A, S, z + t), (B, S, z + t), .0045); bar(m, 'iron', (B, S, z + t), (B, N, z + t), .0045)
        if i % 2: m.box('crane', x + R * .4, S - .004, z + t, R * 3.6, .012, .003)
def tank(m, x, y, R, h, k='hull'): m.prism(k, poly(14, R, 0, x, y), D0, D0 + h); m.prism('cope', poly(14, R * 1.04, 0, x, y), D0 + h, D0 + h + .004); m.prism(k, poly(14, R * .96, 0, x, y), D0 + h + .004, D0 + h + .012, .3)

# ---------- 五块 ----------
BR = [((-.52, .0), (-.585, .005)), ((.455, .02), (.525, .02)), ((.335, -.345), (.385, -.395)), ((-.19, .435), (-.19, .518)), ((.37, .32), (.42, .372)), ((-.24, -.413), (-.24, -.480)), ((-.75, -.262), (-.75, -.180)), ((.112, -.655), (.19, -.655))]
def core(m, r):
    R = [(0, .04, .232), (-.27, -.14, .066), (.12, -.26, .108), (.36, .0, .056), (-.40, .05, .054), (0, -.21, .070), (-.31, .22, .040), (.28, .17, .040), (.16, .33, .036), (.375, -.13, .036)] + [(p[0], p[1], .026) for p, q in BR if inside((p[0] * .97, p[1] * .97), LON['core'])]
    P = inset(LON['core'], .036); m.prism('pave', poly(24, .245, 0, 0, .04), D0, D0 + .003); S = cut([P], (-.050, -.45), (-.012, -.10), .050); S = cut(S, (-.52, -.095), (.46, -.155), .026); S = cut(S, (-.5, .21), (.46, .27), .022)
    for Q in S:
        for B in parcels(r, Q, .165):
            x, y = cen(B); d = math.hypot(x, y - .04); g = math.exp(-d * d * 14)
            if d < .33 and r.random() < .62 and 2 * area(B) / peri(B) > .036 and not hit(x, y, R, .02):                          # 主塔脚下那圈换成高一点的楼
                Bi = inset(B, .004); m.prism('pave', Bi, D0, D0 + .0025); lump(m, r, inset(Bi, .004), D0 + .002, r.uniform(.12, .17), r.choice(('stone', 'stone2')), 'slate', .26, True, r.random() < .5); continue
            block(m, r, B, D0, r.uniform(.052, .074) + .045 * g, .24, r.choice(('mansion', 'terrace')), R)
    for t in range(9):                                                                                     # 主街两排路灯和树
        f = t / 8; x, y = -.050 + .032 * f, -.415 + .20 * f
        for s in (-1, 1): m.box('glow' if t % 2 else 'cope', x + s * .019, y, D0, .0055, .0055, .012 if t % 2 else .004); t % 2 == 0 and tree(m, r, x + s * .020, y, D0, .008)
    main_tower(m, r); clock(m, r, -.27, -.14)
    x, y = .12, -.26                                                                                       # 大圆顶：底下是十字形的石头教堂
    m.box('stone', x, y, D0, .215, .085, .060); m.box('stone', x, y, D0, .100, .190, .060); gable_roof(m, x, y, D0 + .060, .215, .085, .026, 0); gable_roof(m, x, y, D0 + .060, .190, .100, .028, math.pi / 2)
    for p, q in edges([(x - .05, y - .095), (x + .05, y - .095), (x + .05, y + .095), (x - .05, y + .095)]) + edges([(x - .1075, y - .0425), (x + .1075, y - .0425), (x + .1075, y + .0425), (x - .1075, y + .0425)]): facade(m, r, p, q, D0, .060, .3, .016, .034, .008, .022)
    for i in range(6): m.box('cope', x - .040 + i * .016, y - .102, D0, .007, .007, .050)
    m.box('cope', x, y - .102, D0 + .050, .098, .012, .010); m.prism('stone2', poly(20, .082, 0, x, y), D0 + .060, D0 + .098); ring(m, 'cope', poly(20, .083, 0, x, y), .006, D0 + .098, .004); dome(m, r, x, y, .074, D0 + .098, .044, 'dome', 'cope', 18); scaffold(m, x, y, .086, D0 + .001, D0 + .236, -50, 58, .0335, 6)
    for s in (-1, 1): rotunda(m, r, x + s * .040, y - .088, D0 + .055, .012, .034, 0, 'stone2', 'dome')
    for x, y, q in ((.36, .0, .040), (-.40, .05, .038)): m.box('stone2', x, y, D0, .092, .088, .052); [facade(m, r, p, s, D0, .052, .25) for p, s in edges([(x - .046, y - .044), (x + .046, y - .044), (x + .046, y + .044), (x - .046, y + .044)])]; ring(m, 'cope', [(x - .046, y - .044), (x + .046, y - .044), (x + .046, y + .044), (x - .046, y + .044)], .006, D0 + .052, .005); dome(m, r, x, y, q, D0 + .052, .030, 'dome2', 'cope', 12, 16)
    sqtower(m, r, -.31, .22, .058, .500, 'step'); sqtower(m, r, .28, .17, .056, .485, 'spire'); sqtower(m, r, .16, .33, .060, .400, 'flat'); sqtower(m, r, .375, -.13, .050, .390, 'step')
    for x, y in ((-.096, -.372), (.006, -.378), (-.36, -.105), (.23, -.115)): rotunda(m, r, x, y, D0, .024, .082, .2)
    crane(m, .235, .235, D0, .36, 2.6, .15)
def gable_roof(m, x, y, z, w, d, h, a, k='slate2'):
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D = w / 2 + .003, d / 2 + .003; v = [T(-W, -D, z), T(W, -D, z), T(W, D, z), T(-W, D, z), T(-W, 0, z + h), T(W, 0, z + h)]; m.add(k, v, [(0, 1, 5, 4), (2, 3, 4, 5)]); m.add('stone', v, [(1, 2, 5), (3, 0, 4)])
    for s, t in ((4, 0), (4, 3), (5, 1), (5, 2)): bar(m, 'cope', v[t], v[s], .006, .006)
def works(m, r):
    a = math.radians(-4)
    shed(m, r, .022, -.640, .098, .225, a, .034); shed(m, r, -.094, -.638, .098, .225, a, .034)
    for x, y, w, L, h, k, c in ((-.225, -.632, .096, .215, .084, 'saw', 'brick'), (-.340, -.606, .090, .205, .092, 'gable', 'brick2'), (-.588, -.500, .098, .205, .080, 'saw', 'brick'), (-.696, -.440, .086, .165, .092, 'gable', 'brick'), (-.784, -.402, .070, .115, .072, 'saw', 'brick2')): hall(m, r, x, y, w, L, h, math.radians(-14 if x < -.5 else -7), k, c, max(3, round(L / .042)))
    truss(m, (-.545, -.565), (-.386, -.590), D0 + .068, .044, .034, 6)
    for x, y, z in STACKS + [(-.160, -.505, .383)]: stack(m, x, y, z - UP)
    column(m, -.700, -.310, .345, .020); column(m, -.765, -.315, .285, .017); [tank(m, *t) for t in ((-.566, -.325, .024, .034), (-.522, -.385, .021, .028), (-.470, -.670, .024, .028), (-.428, -.690, .017, .036))]
    bar(m, 'steel', (-.70, -.31, .20), (-.565, -.325, .20), .008); bar(m, 'steel', (-.70, -.31, .185), (-.565, -.325, .185), .008); bar(m, 'steel', (-.522, -.385, .175), (-.47, -.505, .175), .008)
def wards(m, r):
    B0 = [(q[0], q[1], .026) for p, q in BR] + [(p[0], p[1], .026) for p, q in BR]
    for Q in ([(-.98, -.20), (-.60, -.16), (-.57, .22), (-.963, .24)], [(-.96, .24), (-.57, .22), (-.36, .50), (-.44, .72), (-.74, .60)]):
        for B in parcels(r, shrink(Q, 'nw'), .180): block(m, r, B, D0, r.uniform(.044, .060), .07, r.choice(('terrace', 'terrace', 'mansion')), B0 + [(-.80, .10, .04)], .5)
    R = B0 + [(.68, -.36, .045), (.70, .03, .062), (.80, -.14, .062)]
    for Q in ([(.51, -.27), (.925, -.25), (.98, -.06), (.88, .26), (.53, .19)], [(.19, -.79), (.52, -.74), (.86, -.46), (.925, -.25), (.51, -.27), (.27, -.50), (.19, -.54)]):
        for B in parcels(r, shrink(Q, 'se'), .175): block(m, r, B, D0, r.uniform(.050, .070), .17, r.choice(('terrace', 'mansion')), R, .3)
    sqtower(m, r, .68, -.36, .058, .440, 'step', -.3); sqtower(m, r, -.80, .10, .046, .340, 'spire'); unfinished(m, r, .70, .03, .092, .060, .110, .1); crane(m, .765, .06, D0, .25, 3.5, .14)
    x, y = .80, -.14; m.box('stone', x, y, D0, .100, .070, .060); [facade(m, r, p, q, D0, .060, .2) for p, q in edges([(x - .05, y - .035), (x + .05, y - .035), (x + .05, y + .035), (x - .05, y + .035)])]; gable_roof(m, x, y, D0 + .060, .100, .070, .022, 0); [rotunda(m, r, x + s * .040, y - .030, D0, .021, .105, .1, 'stone2', 'dome2') for s in (-1, 1)]      # 一对圆顶小塔（天际线图右边那两座）
def shrink(Q, name):
    """街区往里收：外沿让开城墙，靠缝的边让开护栏"""
    P = LON[name]; o = Q
    for i, (p, q) in enumerate(edges(P)):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = (-(q[1] - p[1]) / L, (q[0] - p[0]) / L); t = WT + .014 if i in OUT[name] else .034
        if all((x - p[0]) * n[0] + (y - p[1]) * n[1] > -.03 for x, y in Q): o = clip(o, (p[0] + n[0] * t, p[1] + n[1] * t), n)
    return o
def farm(m, r):
    P = LON['farm']; m.prism('hedge', inset(P, .02), D0, D0 + .002); i = 0
    for Q in ([(-.36, .74), (-.28, .52), (.05, .505), (.07, .845), (-.10, .86)], [(.05, .505), (.30, .49), (.53, .27), (.60, .69), (.44, .80), (.07, .845)], [(.53, .27), (.84, .34), (.80, .56), (.60, .69)]):
        for B in parcels(r, shrink(Q, 'farm'), .175, .012):
            B = inset(B, .004)
            if area(B) < 6e-4: continue
            x, y = cen(B); i += 1
            if math.hypot(x - .70, y - .43) < .085: farmyard(m, r, x, y); continue
            k = ('f1', 'f2', 'f3', 'f2', 'f1', 'f3', 'f2')[i % 7]; m.prism(k, B, D0, D0 + .006); alt = {'f1': 'hedge', 'f2': 'f1', 'f3': 'f2'}[k]; e = max(edges(B), key=lambda e: math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1])); a = math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]); n = (-math.sin(a), math.cos(a))
            for j in range(1, 14):                                                                         # 垄
                p = (e[0][0] + n[0] * j * .015, e[0][1] + n[1] * j * .015); X = []
                for u, v in edges(B):
                    f, g = ((t[0] - p[0]) * n[0] + (t[1] - p[1]) * n[1] for t in (u, v))
                    if f * g < 0: t = f / (f - g); X.append((u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t))
                if len(X) == 2: bar(m, alt, (*X[0], D0 + .007), (*X[1], D0 + .007), .0055, .004)
            for u, v in edges(B):
                for x_, y_, _, _ in along(u, v, .034): r.random() < .28 and tree(m, r, x_, y_, D0, r.uniform(.008, .013), 'tree')
def farmyard(m, r, x, y):
    for X, Y, w, d, h, a, k, rk in ((.0, .035, .075, .034, .036, .1, 'barn', 'slate2'), (-.052, -.005, .070, .032, .034, 1.65, 'barn', 'slate2'), (.02, -.028, .070, .026, .026, .1, 'stone2', 'slate')): m.box(k, x + X, y + Y, D0, w, d, h, a); gable_roof(m, x + X, y + Y, D0 + h, w, d, d * .5, a, rk)
    for X in (0, .022): m.prism('hull', poly(10, .0105, 0, x + .052 + X, y + .02), D0, D0 + .060); m.prism('cope', poly(10, .0115, 0, x + .052 + X, y + .02), D0 + .060, D0 + .070, .3)
    for i in range(4): m.prism('f3', poly(7, .010, 0, x - .02 + i * .022, y - .060), D0, D0 + .014, .5)
GUNS = [(-.972, .02, 176), (-.850, .42, 142), (-.750, -.57, 194), (-.400, -.77, 238), (.690, -.60, -50), (.920, -.26, -6), (.620, .68, 38)]
def build(m):
    r = random.Random(17)
    for n in LON: deck(m, r, n); rampart(m, r, n)
    for n, P in LON.items():
        A = inset(P, .050); k = len(P); O = OUT[n]
        for i in range(k):
            e, f = i in O, (i - 1) % k in O; u = unit(sub(P[(i + 1) % k], P[i])); w = unit(sub(P[(i - 1) % k], P[i]))
            if e and f: bastion(m, r, *A[i])
            elif e: pylon(m, r, P[i], u, (u[1], -u[0]))
            elif f: pylon(m, r, P[i], w, (-w[1], w[0]))
    for p, q in BR: bridge(m, p, q); a = math.atan2(q[1] - p[1], q[0] - p[0]); [bar(m, 'iron', (p[0] - math.sin(a) * s, p[1] + math.cos(a) * s, z), (q[0] - math.sin(a) * s, q[1] + math.cos(a) * s, z), .030, .034) for s, z in ((.045, .045), (-.045, .045))]
    for x, y, d in GUNS: l = math.hypot(x, y); gun(m, x - x / l * .052, y - y / l * .052, d)
    core(m, random.Random(23)); works(m, random.Random(5)); wards(m, random.Random(11)); farm(m, random.Random(3))
    for k, (v, f) in m.d.items(): v[:] = [(x, y, z + UP if z > -.29 else z) for x, y, z in v]                 # 整座抬一点，履带才露得出地面
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print('没定义的', set(m.d) - set(MAT), '没用上的', set(MAT) - set(m.d))

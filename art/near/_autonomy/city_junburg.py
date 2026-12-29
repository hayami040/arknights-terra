"""圣骏堡：乌萨斯的主城，一座移动城市。布局照《大地巡旅》第 5 章 32 页的俯瞰图：一条斜穿全城的大道，东侧和南侧是围成长方框的板楼（雪顶、黑墙），
西侧两三栋整面竖条的黑方楼，套着钢架和圆环的工业塔，北缘冷却塔；教堂照 Avg_bg_79_g16（尖锥主塔、一圈高低不同的洋葱头、西边第二簇）；外墙照 Avg_bg_79_g13（竖条钢板墙、墙头探出来的机房）。
街区整体转了 AL 度，和大道对齐；(u,v) 是转过的坐标：u 沿楼的长边（往东南），v 沿大道（往东北）。主笔要调的数都在最上面。"""
from citykit import *
E5, E4, E3, E2, E1 = .27, .15, .09, .045, .02                  # 教堂五档金色的自发光，从亮到暗；整簇太亮或太暗就一起乘一个数
EWIN, ELAMP, ECOLD = 1.0, 1.2, 1.4                            # 窗、街灯、墙头探照灯的自发光
FOOT = -.115                                                  # 轮子踩着的地面高度：现在城南、城东的地面比落地高度低 0.11
MAT = {
    'snow': ('#b4bfcf', .9, 0), 'snow2': ('#98a4b5', .9, 0), 'yard': ('#93a0b0', .95, 0), 'street': ('#5c6977', .9, 0), 'road': ('#343c45', .8, 0), 'walk': ('#7d8896', .9, 0),
    'wall': ('#54524c', .85, 0), 'wallb': ('#655f54', .85, 0), 'wallc': ('#43413b', .85, 0), 'edge': ('#262624', .85, 0), 'win': ('#171816', .5, 0), 'fin': ('#7a7264', .8, 0), 'fincore': ('#1f1f1d', .7, 0),
    'steela': ('#585a5d', .6, 0), 'steelb': ('#38393c', .65, 0), 'steelc': ('#6d6e70', .6, 0), 'steeld': ('#232528', .8, 0), 'head': ('#858d97', .7, 0), 'hull': ('#15181b', .95, 0), 'tyre': ('#565b60', .8, 0), 'rim': ('#a9b0b8', .7, 0),
    'tower': ('#262a2e', .8, 0), 'towerb': ('#3b4044', .8, 0), 'cage': ('#1f2327', .8, 0), 'cool': ('#2a343f', .9, 0), 'coolb': ('#1f2832', .9, 0), 'crim': ('#5c6673', .9, 0), 'fir': ('#141b1a', 1, 0), 'frost': ('#8894a4', .9, 0),
    'g5': ('#ffdcae', .6, E5), 'g4': ('#ee9f52', .6, E4), 'g3': ('#e08d40', .6, E3), 'g2': ('#b0622a', .65, E2), 'g1': ('#84451f', .7, E1), 'g0': ('#3a1f12', .8, .03),
    'plaza': ('#6b4a30', .9, .012), 'plazab': ('#9a7448', .9, .03), 'stone': ('#94734f', .85, .02), 'gsnow': ('#d2b48c', .9, .03), 'pal': ('#7a5a3a', .8, .03), 'arch': ('#5b6a78', .6, 0),
    'glow': ('#f0a850', .7, EWIN), 'glow2': ('#e8823a', .7, EWIN * .8), 'white': ('#e9e2d0', .7, EWIN * .7), 'lamp': ('#ffb866', .7, ELAMP), 'cold': ('#dfefff', .6, ECOLD), 'flag': ('#a8342c', .8, .10)}
AL = math.radians(-28); CA, SA = math.cos(AL), math.sin(AL)
R = lambda u, v: (u * CA - v * SA, u * SA + v * CA)
UV = lambda x, y: (x * CA + y * SA, -x * SA + y * CA)
HULL = [(-.79, -.700), (.78, -.700), (.945, -.55), (.945, .54), (.81, .702), (-.71, .702), (-.965, .48), (-.965, -.50)]
DECK = .10; AV = (.205, .335)                                 # 城面高度；大道的 u 范围
CH = (-.035, .110); CW = (-.300, -.010)                        # 教堂主簇、西边第二簇的中心（uv）

# ---------- 造型小工具 ----------
def B(m, k, u, v, z, w, d, h, t=1.0): x, y = R(u, v); m.box(k, x, y, z, w, d, h, AL, t)
def inset(P, t):
    n = len(P); L = []; o = []
    for i in range(n): (x, y), (X, Y) = P[i], P[(i + 1) % n]; l = math.hypot(X - x, Y - y); L.append((x - (Y - y) / l * t, y + (X - x) / l * t, (X - x) / l, (Y - y) / l))
    for i in range(n): x, y, a, b = L[i - 1]; u, v, c, d = L[i]; k = a * d - b * c; s = ((u - x) * d - (v - y) * c) / k; o.append((x + a * s, y + b * s))
    return o
def quad(m, k, x, y, z, w, h, n):
    """贴在墙上的一块：中心线 (x,y)，n 是墙的外法线"""
    tx, ty = -n[1] * w / 2, n[0] * w / 2; m.add(k, [(x - tx, y - ty, z), (x + tx, y + ty, z), (x + tx, y + ty, z + h), (x - tx, y - ty, z + h)], [(0, 1, 2, 3)])
def archq(m, k, x, y, z, w, h, n):
    """拱形的门窗洞"""
    tx, ty = -n[1] * w / 2, n[0] * w / 2; P = [(-1, 0), (1, 0), (1, .62), (.72, .86), (0, 1), (-.72, .86), (-1, .62)]; m.add(k, [(x + tx * a, y + ty * a, z + h * b) for a, b in P], [tuple(range(7))])
def gablet(m, k, x, y, z, w, h, n, t=.008, k2=None):
    """小三角山墙（教堂屋檐上一圈圈的那种）：一片有厚度的尖拱"""
    tx, ty = -n[1] * w / 2, n[0] * w / 2; P = [(-1, 0), (1, 0), (.86, .45), (0, 1), (-.86, .45)]; f = [(x + tx * a, y + ty * a, z + h * b) for a, b in P]; g = [(p[0] - n[0] * t, p[1] - n[1] * t, p[2]) for p in f]; m.add(k, f + g, [(0, 1, 2, 3, 4), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)])
    if k2: m.add(k2, [(x + tx * a * .55 + n[0] * .0008, y + ty * a * .55 + n[1] * .0008, z + h * b * .62) for a, b in P], [(0, 1, 2, 3, 4)])
def rod(m, k, p, q, w):
    """任意方向的一根方杆"""
    d = [q[i] - p[i] for i in range(3)]; L = math.sqrt(sum(c * c for c in d)) or 1; d = [c / L for c in d]; a = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)
    s = [d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0]]; l = math.sqrt(sum(c * c for c in s)); s = [c / l * w / 2 for c in s]; t = [d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]]
    m.add(k, [tuple(e[i] + a * s[i] + b * t[i] for i in range(3)) for e in (p, q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)])
def torus(m, k, x, y, z, r, t, h, n=16):
    """一圈环：半径 r、厚 t、高 h"""
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; c = [(math.cos(q), math.sin(q)) for q in (a, b)]; v = [(x + c[j][0] * s, y + c[j][1] * s, zz) for zz in (z, z + h) for s in (r - t, r) for j in (0, 1)]
        m.add(k, v, [(4, 6, 7, 5), (2, 3, 7, 6), (1, 0, 4, 5), (0, 1, 3, 2)])
def lathe(m, x, y, prof, n, mat, a0=0.):
    """转出来的形体：prof 是 (半径, 高) 从下到上，半径也可以是 f(j)；mat(i,j) 返回第 i 圈第 j 面的材质"""
    C = [(math.cos(a0 + 2 * math.pi * j / n), math.sin(a0 + 2 * math.pi * j / n)) for j in range(n)]; rr = lambda r, j: r(j % n) if callable(r) else r
    for i in range(len(prof) - 1):
        (r0, z0), (r1, z1) = prof[i], prof[i + 1]
        for j in range(n): c, d = C[j], C[(j + 1) % n]; a0_, a1_, b0, b1 = rr(r0, j), rr(r0, j + 1), rr(r1, j), rr(r1, j + 1); m.add(mat(i, j), [(x + c[0] * a0_, y + c[1] * a0_, z0), (x + d[0] * a1_, y + d[1] * a1_, z0), (x + d[0] * b1, y + d[1] * b1, z1), (x + c[0] * b0, y + c[1] * b0, z1)], [(0, 1, 2, 3)])
def along(p, q, sp, pad=0):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int((L - 2 * pad) / sp)); a = math.atan2(q[1] - p[1], q[0] - p[0])
    for i in range(n): t = (pad + (L - 2 * pad) * (i + .5) / n) / L; yield p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, a, (math.sin(a), -math.cos(a))
G = lambda l: 'g%d' % max(0, min(5, l))
NU, NV = (CA, SA), (SA, -CA)                                    # 看得见的两面墙：朝 +u（东南偏东）、朝 -v（西南偏南）
FACES = ((1, 0), (0, 1), (-1, 0), (0, -1))

# ---------- 板楼 ----------
def windows(m, r, u, v, z, L, h, face, lit, inner=False):
    """一面墙上的窗：face 0 = 朝 +u，1 = 朝 -v。大多数是黑的，亮的成小簇"""
    n = NU if face == 0 else NV; c = max(2, int((L - .012) / .0125)); rows = max(2, int((h - .018) / .021)); hot = set()
    for _ in range(int(c * rows * lit + r.random())):
        a, b = r.randrange(c), r.randrange(rows); hot |= {(a, b)} | ({(a + 1, b)} if r.random() < .5 else set()) | ({(a, b - 1)} if r.random() < .25 else set())
    for i in range(c):
        s = ((i + .5) / c - .5) * (L - .010); x, y = R(u, v + s) if face == 0 else R(u + s, v); x += n[0] * .0009; y += n[1] * .0009
        for j in range(rows):
            zz = z + .012 + j * (h - .018) / rows; on = (i, j) in hot; quad(m, r.choice(('glow', 'glow', 'glow', 'glow2', 'white')) if on else 'win', x, y, zz, .0078 if on else .0066, .0085 if on else .0095, n)
def wing(m, r, u, v, w, d, h, z, lit, faces=(0, 1), wk=None):
    """一条板楼：墙、一段段的分缝、深色檐口、雪顶（一段一段略有高低，段中间是通风口）"""
    wk = wk or r.choice(('wall', 'wall', 'wallb', 'wallc')); B(m, wk, u, v, z, w, d, h - .008); B(m, 'edge', u, v, z + h - .010, w + .004, d + .004, .011); lng = w >= d; L = w if lng else d; T = d if lng else w; k = max(1, round(L / .054))
    for i in range(k):
        s = ((i + .5) / k - .5) * L; l = L / k; dz = r.choice((0, 0, .001, .002)); a, b = (l - .004, T - .007) if lng else (T - .007, l - .004); p, q = (u + s, v) if lng else (u, v + s)
        B(m, 'edge', p, q, z + h, a + .0035, b + .0055, .001 + dz); B(m, 'snow' if r.random() < .86 else 'snow2', p, q, z + h + .001, a, b, .0025 + dz); t = z + h + .0035 + dz
        for _ in range(r.choice((0, 1, 1, 2))): f, g = r.uniform(-.3, .3), r.choice((-.18, 0, .18)); B(m, 'edge', p + a * (f if lng else g), q + b * (g if lng else f), t, *((.0110, .0080) if lng else (.0080, .0110)), .0032)
        if r.random() < .16: f = r.uniform(-.2, .2); B(m, 'yard', p + a * (f if lng else 0), q + b * (0 if lng else f), t - .0002, a * (.4 if lng else .6), b * (.6 if lng else .4), .0006)          # 扫开的一片
        if i and wk != 'fin':                                                                     # 段与段之间墙上的竖缝
            s0 = (i / k - .5) * L
            if lng and 1 in faces: B(m, 'edge', u + s0, v - d / 2, z, .004, .003, h - .01)
            if not lng and 0 in faces: B(m, 'edge', u + w / 2, v + s0, z, .003, .004, h - .01)
    if 0 in faces: windows(m, r, u + w / 2, v, z, d, h, 0, lit)
    if 1 in faces: windows(m, r, u, v - d / 2, z, w, h, 1, lit)
def court(m, r, u0, u1, v0, v1, h, lit, kind='O', t=.040):
    """围成长方框的板楼，中间是空院子"""
    uc, vc, W, D = (u0 + u1) / 2, (v0 + v1) / 2, u1 - u0, v1 - v0; z = DECK + .003; B(m, 'yard', uc, vc, DECK, W + .012, D + .012, .003); q = lambda: h * r.choice((1, 1, .94, 1.05)); wk = r.choice(('wall', 'wall', 'wallb', 'wallc'))
    if D < .10 or W < .10: wing(m, r, uc, vc, W, min(D, .05), h, z, lit, wk=wk); return
    a, b = r.uniform(0, .012), r.uniform(0, .012)
    if kind == '=': wing(m, r, uc, v0 + t / 2, W, t, q(), z, lit, wk=wk); wing(m, r, uc, v1 - t / 2, W, t, q(), z, lit, wk=wk); B(m, 'snow2', uc, vc, z, W * .9, D - 2 * t - .02, .001)
    else:
        wing(m, r, uc + a, v1 - t / 2, W - 2 * a, t, q(), z, lit, wk=wk); wing(m, r, u0 + t / 2, vc, t, D - 2 * t + .002, q(), z, lit, (0,), wk)
        if kind == 'O': wing(m, r, u1 - t / 2, vc, t, D - 2 * t + .002, q(), z, lit, (0,), wk)
        if kind == 'O' or kind == 'U': wing(m, r, uc - b, v0 + t / 2, W - 2 * b, t, q(), z, lit, wk=wk)
        B(m, 'snow2', uc, vc, z, W - 2 * t - .012, D - 2 * t - .012, .001)
    if W > .2 and D > .13 and r.random() < .7: e = uc + r.uniform(-.05, .05); B(m, 'wallc', e, vc, z, .032, .022, .020); B(m, 'snow', e, vc, z + .020, .029, .019, .003); m.prism('tower', poly(6, .0045, 0, *R(e + .010, vc)), z + .02, z + .062)
    if W > .16 and D > .13:
        for _ in range(r.randrange(3, 9)): x, y = R(uc + r.uniform(-.5, .5) * (W - 2 * t - .03), vc + r.uniform(-.5, .5) * (D - 2 * t - .03)); tree(m, r, x, y, z)
def tree(m, r, x, y, z, k='frost'):
    """挂霜的行道树：细高"""
    q = r.uniform(.0050, .0072); h = r.uniform(.017, .025); a = r.random(); m.prism('fir', poly(4, .0016, a, x, y), z, z + h * .35); m.prism(k, poly(6, q * .55, a, x, y), z + h * .25, z + h * .5, 1.8); m.prism(k, poly(6, q, a, x, y), z + h * .5, z + h, .25)
def shed(m, r, u, v, w, d, h, rot=True):
    """小矮房：锅炉房、车库"""
    z = DECK
    if rot: B(m, r.choice(('wall', 'wallc', 'wallb')), u, v, z, w, d, h); B(m, 'snow' if r.random() < .8 else 'snow2', u, v, z + h, w - .003, d - .003, .003)
    else: x, y = u, v; m.box(r.choice(('wall', 'wallc', 'wallb')), x, y, z, w, d, h); m.box('snow' if r.random() < .8 else 'snow2', x, y, z + h, w - .003, d - .003, .003)
def finblock(m, r, u, v, w, d, h):
    """整面竖条的大黑楼（官方图左边那两三栋）：底座、一根根通天的竖条、压得很厚的檐口、雪顶上一间机房"""
    z = DECK; B(m, 'yard', u, v, z, w + .04, d + .04, .003); B(m, 'fincore', u, v, z, w * .94, d * .94, h * .16); B(m, 'fin', u, v, z + h * .13, w + .006, d + .006, .008); B(m, 'fincore', u, v, z + h * .16, w, d, h * .84)
    for f, L, n in ((0, d, NU), (1, w, NV), (2, d, (-CA, -SA)), (3, w, (-SA, CA))):
        c = round(L / .0155)
        for i in range(c + 1):
            s = (i / c - .5) * (L - .005); p = (u + w / 2, v + s) if f == 0 else (u + s, v - d / 2) if f == 1 else (u - w / 2, v + s) if f == 2 else (u + s, v + d / 2); big = i % 4 == 0; B(m, 'fin', *p, z + h * .16, *((.006, .0085 if big else .005) if f % 2 == 0 else (.0085 if big else .005, .006)), h * .80)
        if f < 2:
            for i in range(c):
                s = ((i + .5) / c - .5) * (L - .005); x, y = R(u + w / 2 + .0008, v + s) if f == 0 else R(u + s, v - d / 2 - .0008)
                if r.random() < .34: quad(m, r.choice(('glow', 'white', 'glow')), x, y, z + h * .20, .0085, .0065, n)
                for j in (.42, .60, .78):
                    if r.random() < .07: quad(m, r.choice(('glow', 'glow2', 'white')), x, y, z + h * j, .0085, .007, n)
    B(m, 'edge', u, v, z + h * .955, w + .012, d + .012, .014); t = z + h * .955 + .017; [B(m, 'snow' if (i + j) % 5 else 'snow2', u + (i - 1) * (w + .004) / 3, v + (j - .5) * (d + .004) / 2, t - .003, (w + .004) / 3 - .004, (d + .004) / 2 - .004, .003) for i in range(3) for j in range(2)]
    B(m, 'wallc', u - w * .12, v + d * .08, t, w * .42, d * .40, .018); B(m, 'snow', u - w * .12, v + d * .08, t + .018, w * .40, d * .37, .003)
    for a, b in ((.34, -.3), (.34, .2), (-.38, -.32), (.1, -.34), (.18, .36), (-.42, .38), (-.16, -.36)): B(m, 'edge', u + w * a, v + d * b, t, .013, .010, .007)

# ---------- 教堂 ----------
def onion(m, x, y, z, S, lv, a0=0., lobes=12, spike=True):
    """洋葱头：底收、肚子鼓、往上收成尖，竖向的瓣一亮一暗；从下往上打的光，下面亮上面暗。返回顶点高度"""
    P = ((.60, 0), (.74, .07), (.93, .24), (1.0, .46), (.96, .68), (.82, .90), (.61, 1.10), (.40, 1.28), (.23, 1.46), (.12, 1.66), (.055, 1.86)); D = (0, .02, .05, .07, .07, .06, .05, .03, .01, 0, 0); n = lobes * 2
    lathe(m, x, y, [((lambda j, q=q, d=d: S * (q if j % 2 else q - d)), z + S * h) for (q, h), d in zip(P, D)], n, lambda i, j: G(lv + (1 if i < 3 else 0 if i < 5 else -1 if i < 8 else -2) - (1 if ((j + 1) // 2) % 2 else 0)), a0)
    top = z + S * 1.86
    if spike: m.prism(G(lv + 1), poly(6, S * .10, 0, x, y), top - S * .05, top + S * .10, .8); m.prism(G(lv + 1), poly(5, S * .055 + .0008, 0, x, y), top + S * .1, top + S * .62, .12)
    return top + S * .62
def drum(m, x, y, z0, z1, q, lv, n=12, a0=0., skirt=1.22):
    """顶着洋葱头的圆塔：粗一圈的下段、一圈小尖拱、上段一根根壁柱和细长窗、三道线脚"""
    h = z1 - z0; za = z0 + h * .40; zb = z0 + h * .58; w = 2 * math.pi * q * skirt / n
    lathe(m, x, y, [(q * skirt, z0), (q * skirt, z0 + (za - z0) * .5), (q * skirt, za)], n, lambda i, j: G(lv - i - (1 if j % 2 else 0)), a0); torus(m, G(lv + 1), x, y, za - .003, q * skirt * 1.07, q * .4, .006, n)
    lathe(m, x, y, [(q * skirt * 1.0, za), (q, zb)], n, lambda i, j: G(lv - 2), a0); lathe(m, x, y, [(q, zb - .004), (q, zb + (z1 - zb) * .45), (q, z1)], n, lambda i, j: G(lv + (1 if i == 0 else 0) - (1 if j % 2 else 0)), a0)
    for j in range(n):
        a = a0 + 2 * math.pi * (j + .5) / n; c = (math.cos(a), math.sin(a)); s = math.cos(math.pi / n)
        if c[0] * .42 - c[1] * .91 < -.25: continue                                              # 背面看不见
        gablet(m, G(lv + 1), x + c[0] * q * skirt * 1.02, y + c[1] * q * skirt * 1.02, za + .003, w * .98, (zb - za) * .95, c, q * .2, G(lv - 2))
        if j % 2: archq(m, 'g0', x + c[0] * (q * s + .001), y + c[1] * (q * s + .001), zb + (z1 - zb) * .22, 2 * math.pi * q / n * .55, (z1 - zb) * .55, c)
        elif h > .16: archq(m, 'g1', x + c[0] * (q * skirt * s + .001), y + c[1] * (q * skirt * s + .001), z0 + (za - z0) * .2, w * .5, (za - z0) * .6, c)
    torus(m, G(lv + 1), x, y, zb - .004, q * 1.09, q * .3, .005, n); torus(m, G(lv), x, y, z1 - .008, q * 1.12, q * .4, .008, n); torus(m, G(lv - 2), x, y, z1 - .013, q * 1.05, q * .3, .005, n)
def chapel(m, u, v, z0, z1, q, S, lv, n=12): x, y = R(u, v); drum(m, x, y, z0, z1, q, lv, n, AL); return onion(m, x, y, z1, S, lv, AL, 12 if S > .038 else 9)
def tiers(m, u, v, w, d, z, h, lv, arches=True, gables=True, roof='gsnow'):
    """带拱券的裙楼：一圈壁柱和拱洞、线脚、檐口上一排小尖拱，顶上积雪"""
    B(m, G(lv), u, v, z, w, d, h * .5); B(m, G(lv - 1), u, v, z + h * .5, w, d, h * .5); B(m, G(lv + 1), u, v, z + h * .60, w + .006, d + .006, .004); B(m, G(lv + 1), u, v, z + h - .004, w + .010, d + .010, .006); B(m, roof, u, v, z + h + .002, w - .004, d - .004, .003)
    for f, L, n in ((0, d, NU), (1, w, NV)):
        c = max(2, round(L / .024))
        for i in range(c):
            s = ((i + .5) / c - .5) * L; x, y = R(u + w / 2 + .001, v + s) if f == 0 else R(u + s, v - d / 2 - .001)
            if arches: archq(m, 'g0' if i % 3 else 'g5', x, y, z + h * .08, L / c * .52, h * .48, n)
            if gables: X, Y = x + n[0] * .003, y + n[1] * .003; gablet(m, G(lv + (i % 2)), X, Y, z + h + .002, L / c * .96, .021, n, .010, G(lv - 2))
            X, Y = R(u + w / 2, v + s + L / c / 2) if f == 0 else R(u + s + L / c / 2, v - d / 2); m.box(G(lv + 1), X, Y, z, .005, .005, h * .6, AL)
def tent(m, u, v, z, w, h, lv): x, y = R(u, v); P = [R(u + w / 2 * a, v + w / 2 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.prism(G(lv), P, z, z + h, .06); m.prism(G(lv + 2), poly(5, .003, 0, x, y), z + h * .95, z + h * 1.25, .2)
def church(m, r):
    z = DECK
    for i, (g, k) in enumerate(((.045, 'stone'), (.022, 'stone'), (0, 'stone'))):                      # 三级石台
        B(m, k, -.124, .085, z + i * .016, .545 + 2 * g, .390 + 2 * g, .016); B(m, 'gsnow', -.124, .085, z + .016 + i * .016, .545 + 2 * g - .006, .390 + 2 * g - .006, .0015)
    z += .048; cu, cv = CH; P = lambda s, t: (cu + s, cv + t)
    tiers(m, cu, cv, .325, .285, z, .050, 3); tiers(m, cu, cv, .245, .215, z + .050, .042, 3); t = z + .092
    for du, dv, z1, q, S, lv in ((0, -.128, .405, .036, .056, 4), (.130, -.004, .385, .032, .047, 3), (.100, -.100, .285, .025, .036, 4), (.004, .142, .515, .032, .047, 3), (.102, .100, .350, .025, .036, 3), (-.150, .000, .550, .031, .046, 3), (-.102, -.102, .350, .027, .039, 3), (-.09, .09, .47, .026, .038, 2)): chapel(m, cu + du, cv + dv, z + .02, z1, q, S, lv)
    x, y = R(cu, cv); a8 = AL + math.pi / 8                                                        # 主塔：八角塔身三层往里收，每层脚下一圈尖拱，上面是高尖锥顶，顶端一个小洋葱头
    for i, (q, z0, z1) in enumerate(((.066, t, .46), (.055, .46, .59), (.046, .59, .675))):
        lathe(m, x, y, [(q, z0), (q, z0 + (z1 - z0) * .5), (q, z1)], 8, lambda k, j: G(3 - k - (1 if j % 2 else 0)), a8); torus(m, 'g5', x, y, z1 - .006, q * 1.10, q * .4, .007, 8); torus(m, 'g2', x, y, z1 - .013, q * 1.04, q * .3, .007, 8)
        for j in range(8):
            a = a8 + math.pi / 4 * (j + .5); c = (math.cos(a), math.sin(a)); s = math.cos(math.pi / 8); w = 2 * q * math.sin(math.pi / 8)
            m.box('g5' if i == 0 else 'g4', x + math.cos(a8 + math.pi / 4 * j) * q, y + math.sin(a8 + math.pi / 4 * j) * q, z0, .006, .006, z1 - z0 - .01, a8 + math.pi / 4 * j)
            if c[0] * .42 - c[1] * .91 < -.2: continue
            archq(m, 'g0', x + c[0] * (q * s + .001), y + c[1] * (q * s + .001), z0 + (z1 - z0) * (.45 if i == 0 else .40), w * .42, (z1 - z0) * .36, c); nq = (.055, .046, .048)[i]
            for e in (-.25, .25): gablet(m, 'g4', x + c[0] * (nq * s + .010) - c[1] * w * e, y + c[1] * (nq * s + .010) + c[0] * w * e, z1, w * .50, .024, c, .010, 'g1')
    for zz, q in ((t + .085, .0665), (.525, .0555), (.632, .0465)): torus(m, 'g4', x, y, zz, q * 1.05, q * .3, .005, 8)
    for j in range(8):                                                                             # 塔身上半截的一对细窗，锥顶上的小老虎窗
        a = a8 + math.pi / 4 * (j + .5); c = (math.cos(a), math.sin(a)); s8 = math.cos(math.pi / 8)
        if c[0] * .42 - c[1] * .91 < -.2: continue
        for q, zz, hh, w in ((.066, .418, .026, .009), (.055, .553, .022, .008), (.046, .643, .018, .007)): [archq(m, 'g0', x + c[0] * (q * s8 + .001) - c[1] * w * e, y + c[1] * (q * s8 + .001) + c[0] * w * e, zz, w, hh, c) for e in (-.85, .85)]
        gablet(m, 'g5', x + c[0] * (.0385 * s8 + .004), y + c[1] * (.0385 * s8 + .004), .722, .016, .026, c, .012, 'g0')
    for zz, q in ((.772, .0335), (.852, .0225)): torus(m, 'g4', x, y, zz - .002, q * 1.07, q * .4, .005, 8)
    lathe(m, x, y, [(.049, .675), (.045, .690), (.0335, .772), (.0225, .852), (.0125, .925)], 8, lambda k, j: G((4, 4, 3, 2)[k] - (1 if j % 2 else 0)), a8)                                                    # 尖锥顶，下亮上沉
    for j in range(8): a = a8 + math.pi / 4 * j; c = (math.cos(a), math.sin(a)); rod(m, 'g4', (x + c[0] * .047, y + c[1] * .047, .682), (x + c[0] * .0125, y + c[1] * .0125, .925), .0045)
    lathe(m, x, y, [(.0135, .920), (.0135, .945)], 8, lambda k, j: 'g4', a8); torus(m, 'g5', x, y, .922, .017, .008, .005, 8); torus(m, 'g5', x, y, .940, .016, .008, .005, 8); onion(m, x, y, .945, .0270, 3, AL, 8)
    # 西边第二簇：五个小洋葱头挤在一起
    wu, wv = CW; tiers(m, wu, wv, .165, .165, z, .060, 3); tiers(m, wu, wv, .118, .118, z + .060, .026, 3, False)
    for du, dv, z1, q, S, lv in ((0, 0, .365, .026, .037, 4), (.046, -.046, .270, .019, .028, 4), (-.046, -.046, .295, .019, .028, 3), (.046, .048, .300, .019, .028, 3), (-.046, .048, .320, .019, .028, 3)): chapel(m, wu + du, wv + dv, z + .06, z1, q, S, lv, 10)
    # 两簇之间的长廊，三角屋顶；台前两座小门廊
    lu, lv_, lw, ld = -.262, .125, .10, .14; B(m, 'g3', lu, lv_, z, lw, ld, .046); B(m, 'g4', lu, lv_, z + .044, lw + .006, ld + .006, .004); e = [(*R(lu - lw / 2, lv_ - ld / 2), z + .048), (*R(lu + lw / 2, lv_ - ld / 2), z + .048), (*R(lu + lw / 2, lv_ + ld / 2), z + .048), (*R(lu - lw / 2, lv_ + ld / 2), z + .048), (*R(lu, lv_ - ld / 2), z + .092), (*R(lu, lv_ + ld / 2), z + .092)]; m.add('gsnow', e, [(1, 2, 5, 4), (3, 0, 4, 5)]); m.add('g3', e, [(0, 1, 4), (2, 3, 5)])
    for du, dv, w in ((-.215, -.075, .12),): B(m, 'g3', cu + du * .62, cv - .128, z, w, .07, .044); B(m, 'g4', cu + du * .62, cv - .128, z + .042, w + .006, .076, .004); B(m, 'gsnow', cu + du * .62, cv - .128, z + .046, w, .07, .003); [archq(m, 'g5' if i % 2 else 'g0', *R(cu + du * .62 + (i - 2) * .023, cv - .128 - .036), z + .006, .012, .026, NV) for i in range(5)]
    for du, dv in ((.155, -.150), (.155, .140)): B(m, 'g3', cu + du, cv + dv, z, .040, .040, .046); B(m, 'g5', cu + du, cv + dv, z + .044, .046, .046, .004); tent(m, cu + du, cv + dv, z + .048, .044, .055, 3); [archq(m, 'g0', *R(cu + du + a, cv + dv + b), z + .004, .018, .032, n) for a, b, n in ((.0208, 0, NU), (0, -.0208, NV))]
    for u, v in ((-.045, -.088), (-.075, -.095), (-.115, -.088), (-.150, -.094), (-.19, -.10), (-.375, .115), (-.385, .15), (.132, .06), (.134, .185)): fir(m, r, u, v, z, .075)
def fir(m, r, u, v, z, h):
    x, y = R(u, v); h *= r.uniform(.75, 1.15)
    for a, b, q in ((0, .55, .017), (.3, .8, .013), (.58, 1, .009)): m.prism('fir', poly(6, q, r.random(), x, y), z + h * a, z + h * b, .12)
def clock(m, u, v, h, lv=2):
    """钟楼：方塔身、钟面、敞开的钟室、尖锥顶、顶上一颗星"""
    z = DECK; x, y = R(u, v); s = h / .35; B(m, 'pal', u, v, z, .078, .078, .035); B(m, 'gsnow', u, v, z + .035, .074, .074, .003)
    for w, a, b, l in ((.050, .035, .120, lv), (.044, .120, .185, lv - 1), (.034, .185, .215, lv), (.030, .215, .245, lv - 1)):
        a, b = z + a * s, z + b * s; B(m, G(l), u, v, a, w, w, (b - a) * .5); B(m, G(l - 1), u, v, (a + b) / 2, w, w, (b - a) / 2); B(m, G(lv + 1), u, v, b - .004, w + .008, w + .008, .005)
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): B(m, G(lv + 1), u + i * w * .5, v + j * w * .5, a, .006, .006, b - a)
    for n, (a, b) in ((NU, (1, 0)), (NV, (0, -1))):
        X, Y = R(u + a * .0265, v + b * .0265); archq(m, 'g0', X, Y, z + .050 * s, .014, .05 * s, n); X, Y = R(u + a * .0232, v + b * .0232); c = z + .152 * s; m.add('g5', [(X - n[1] * .0145 * math.cos(q), Y + n[0] * .0145 * math.cos(q), c + .0145 * math.sin(q)) for q in [i * math.pi / 5 for i in range(10)]], [tuple(range(10))]); quad(m, 'g1', X + n[0] * .0008, Y + n[1] * .0008, c, .003, .010, n)
        for e in (-.007, .007): X, Y = R(u + a * .0178 + b * e, v + b * .0178 + a * e); archq(m, 'g0', X, Y, z + .189 * s, .009, .021 * s, n)
    P = lambda w: [R(u + w / 2 * a, v + w / 2 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; a = z + .245 * s; m.prism('g2', P(.036), a, a + .078 * s, .16); [rod(m, 'g3', (*R(u + .018 * i, v + .018 * j), a), (*R(u + .003 * i, v + .003 * j), a + .078 * s), .004) for i, j in ((-1, -1), (1, -1), (1, 1))]
    t = a + .080 * s; m.prism('g5', poly(4, .0085, 0, x, y), t + .006, t + .016, .05); m.add('g5', [(x + .0085, y, t + .006), (x, y + .0085, t + .006), (x - .0085, y, t + .006), (x, y - .0085, t + .006), (x, y, t - .003)], [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)])
def palace(m, r, u, v0, v1, h):
    """教堂东边沿着大道的长楼：一排排窗，灯多一点"""
    w = .046; v, d = (v0 + v1) / 2, v1 - v0; z = DECK; B(m, 'pal', u, v, z, w, d, h); B(m, 'g2', u, v, z + h * .48, w + .004, d + .004, .003); B(m, 'g3', u, v, z + h, w + .008, d + .008, .004); B(m, 'gsnow', u, v, z + h + .004, w, d, .004); c = round(d / .013)
    for i in range(c):
        s = ((i + .5) / c - .5) * (d - .006); B(m, 'edge', u, v + s, z + h + .008, .012, .006, .005) if i % 3 == 1 else 0
        for j in (.14, .60): x, y = R(u + w / 2 + .001, v + s); archq(m, 'glow' if r.random() < .36 else 'g0', x, y, z + h * j, .0078, h * .30, NU)
    for i in range(3):
        for j in (.14, .60): x, y = R(u + (i - 1) * .014, v0 - .001); archq(m, 'glow' if r.random() < .3 else 'g0', x, y, z + h * j, .0078, h * .30, NV)

# ---------- 工业 ----------
def itower(m, r, x, y, H, s=1.0, cage=(.06, .60), coil=.30, posts=6, top=True):
    """套着钢架和圆环的高塔：芯子一节粗一节细，外面立着几根通天的钢柱，一圈圈环，中间一段环排得很密"""
    z = DECK; q = .0185 * s; prof = []; zz = 0; i = 0; m.box('towerb', x, y, z, q * 4.4, q * 4.4, .022, AL); m.box('snow2', x, y, z + .022, q * 4.2, q * 4.2, .003, AL)
    for a, b, k in ((0, .16, 1.35), (.16, .20, 1.0), (.20, .44, 1.12), (.44, .47, .80), (.47, .66, .95), (.66, .69, 1.3), (.69, .84, .74), (.84, .88, 1.05), (.88, 1, .66)): prof += [(q * k, z + H * a), (q * k, z + H * b)]
    lathe(m, x, y, prof, 8, lambda i, j: 'tower' if (i // 2 + j) % 3 else 'towerb', AL); m.prism('snow2', poly(8, q * .64, AL, x, y), z + H - .001, z + H + .003)
    for i in range(0, len(prof), 2):                                                               # 芯子上的竖肋，免得像火箭
        for j in range(8): c = AL + math.pi / 4 * j; m.box('towerb', x + math.cos(c) * prof[i][0], y + math.sin(c) * prof[i][0], prof[i][1], .005, .005, prof[i + 1][1] - prof[i][1], c)
    for a, k in ((.16, 1.34), (.44, 1.1), (.69, 1.28), (.88, 1.03)): torus(m, 'snow2', x, y, z + H * a, q * k, q * .35, .003, 10)
    R0 = q * 2.35; c0, c1 = z + H * cage[0], z + H * cage[1]
    for i in range(posts):
        a = AL + 2 * math.pi * i / posts; X, Y = x + math.cos(a) * R0, y + math.sin(a) * R0; e = c1 + (H * .10 if i % 3 == 0 else 0); rod(m, 'cage', (X, Y, c0 - .05), (X, Y, e), .0085)
        b = AL + 2 * math.pi * (i + 1) / posts; X2, Y2 = x + math.cos(b) * R0, y + math.sin(b) * R0; k = max(2, int((c1 - c0) / (R0 * 1.9)))
        if i % 2 == 0: [rod(m, 'cage', *(((X, Y, c0 + (c1 - c0) * j / k), (X2, Y2, c0 + (c1 - c0) * (j + 1) / k)) if j % 2 else ((X2, Y2, c0 + (c1 - c0) * j / k), (X, Y, c0 + (c1 - c0) * (j + 1) / k))), .0055) for j in range(k)]
    for a in (.06, cage[1] * .45, cage[1]): torus(m, 'cage', x, y, z + H * a, R0 * 1.06, .006, .007, 14); torus(m, 'snow2', x, y, z + H * a + .007, R0 * 1.05, .004, .0015, 14)
    for i in range(5): torus(m, 'cage', x, y, z + H * (coil + i * .026), R0 * (1.0 - .04 * (i % 2)), .0055, .006, 14)                    # 密排的那一段
    if top:                                                                                         # 顶上那截再套一个小笼子，高出芯子一头，口上两道环
        for i in range(4): c = AL + .4 + math.pi / 2 * i; X, Y = x + math.cos(c) * q * 1.75, y + math.sin(c) * q * 1.75; rod(m, 'cage', (X, Y, z + H * .68), (X, Y, z + H * 1.07), .0066)
        for a in (.92, 1.02, 1.06): torus(m, 'cage', x, y, z + H * a, q * 1.9, .006, .0075, 14)
        torus(m, 'snow2', x, y, z + H * 1.06 + .0075, q * 1.88, .004, .0015, 14)
    torus(m, 'cage', x, y, z + H * .80, q * 2.1, .008, .010, 14); torus(m, 'snow2', x, y, z + H * .80 + .010, q * 2.08, .006, .002, 14)
    for a in (0, 2.1, 4.2): c = (math.cos(a), math.sin(a)); rod(m, 'cage', (x + c[0] * q * .7, y + c[1] * q * .7, z + H * .805), (x + c[0] * q * 1.75, y + c[1] * q * 1.75, z + H * .805), .005)
def slim(m, x, y, H, s=1.0, ring=True):
    z = DECK; q = .0135 * s; prof = []
    for i in range(6): a, b = i / 6, (i + 1) / 6; prof += [(q * (1.25 if i % 2 == 0 else .95), z + H * a), (q * (1.25 if i % 2 == 0 else .95), z + H * b)]
    lathe(m, x, y, prof, 8, lambda i, j: 'towerb' if j % 3 == 0 else 'tower', AL); m.prism('snow', poly(8, q * .92, AL, x, y), z + H - .001, z + H + .003)
    if ring:
        for a in (.35, .52, .70, .86, 1.04): torus(m, 'cage', x, y, z + H * a, q * 1.95, .0055, .006, 12)
        for i in range(3): a = AL + 2.09 * i; rod(m, 'cage', (x + math.cos(a) * q * 1.85, y + math.sin(a) * q * 1.85, z), (x + math.cos(a) * q * 1.85, y + math.sin(a) * q * 1.85, z + H * 1.06), .0055)
def cooling(m, x, y, w, h, a=0.):
    """冷却塔：方的、切了角，下大上小、腰往里收，口上平；口沿一圈积雪，中间是黑洞"""
    z = DECK; O8 = [(-1, -.62), (-.62, -1), (.62, -1), (1, -.62), (1, .62), (.62, 1), (-.62, 1), (-1, .62)]; ca, sa = math.cos(a), math.sin(a); C = lambda k: [(x + (ca * i - sa * j) * w * k / 2, y + (sa * i + ca * j) * w * k / 2) for i, j in O8]; f = lambda A, B_, e: (A[0] + (B_[0] - A[0]) * e, A[1] + (B_[1] - A[1]) * e)
    K = ((0, 1.02), (.10, .95), (.30, .83), (.55, .735), (.80, .69), (.94, .685), (.945, .75), (1.0, .75))
    for (a0, k0), (a1, k1) in zip(K, K[1:]):
        P, Q = C(k0), C(k1)
        for i in range(8):
            j = (i + 1) % 8; n = 7 if i % 2 else 2
            for e in range(n): m.add('cool' if (e + i) % 2 else 'coolb', [(*f(P[i], P[j], e / n), z + h * a0), (*f(P[i], P[j], (e + 1) / n), z + h * a0), (*f(Q[i], Q[j], (e + 1) / n), z + h * a1), (*f(Q[i], Q[j], e / n), z + h * a1)], [(0, 1, 2, 3)])
    ring = lambda k, A, B_, z0, z1: [m.add(k, [(*A[i], z0), (*A[(i + 1) % 8], z0), (*B_[(i + 1) % 8], z1), (*B_[i], z1)], [(0, 1, 2, 3)]) for i in range(8)]
    ring('crim', C(.75), C(.60), z + h, z + h); ring('coolb', C(.60), C(.56), z + h, z + h * .97); ring('hull', C(.56), C(.44), z + h * .97, z + h * .84); m.prism('hull', C(.44), z + h * .83, z + h * .84)
    for i in range(0, 8, 2): m.box('coolb', *C(1.02)[i], z, .012, .012, h * .10, a)
    m.box('wallc', x + w * .30, y - w * .60, z, w * .5, w * .16, .030, a); m.box('snow2', x + w * .30, y - w * .60, z + .030, w * .48, w * .14, .003, a)
def crane(m, x, y, H, a, L):
    """塔吊：方格塔身、长臂和配重"""
    z = DECK; s = .0085; c = (math.cos(a), math.sin(a))
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): rod(m, 'cage', (x + i * s, y + j * s, z), (x + i * s, y + j * s, z + H), .0048)
    k = int(H / .022)
    for i in range(k): e = 1 if i % 2 else -1; [rod(m, 'cage', (x + p[0] * s * -e, y + p[1] * s * -e, z + H * i / k), (x + p[0] * s * e + p[2] * s, y + p[1] * s * e + p[3] * s, z + H * (i + 1) / k), .003) for p in ((1, 0, 0, -1), (0, 1, 1, 0))]
    t = z + H; P = lambda d, h: (x + c[0] * d, y + c[1] * d, t + h); rod(m, 'cage', P(-L * .36, 0), P(L, 0), .0058); rod(m, 'cage', P(0, .018), P(L * .92, .010), .0045); k = int(L / .018); [rod(m, 'cage', P(L * i / k, 0 if i % 2 else .014), P(L * (i + 1) / k, .013 if i % 2 else 0), .0032) for i in range(k)]
    rod(m, 'cage', P(0, 0), P(0, .055), .006); rod(m, 'cage', P(0, .055), P(L * .62, .012), .0032); rod(m, 'cage', P(0, .055), P(-L * .33, .004), .0032); m.box('towerb', *P(-L * .30, 0)[:2], t - .010, .024, .014, .016, a); m.box('towerb', x, y, t - .012, .022, .022, .014, a)
def stacks(m, x, y, H):
    m.box('wallc', x, y, DECK, .16, .055, .055, 0); m.box('snow', x, y, DECK + .055, .154, .049, .003, 0)
    for i in range(4): X = x - .048 + i * .032; m.prism('tower', poly(8, .0085, 0, X, y), DECK + .05, DECK + H, .72); torus(m, 'towerb', X, y, DECK + H * .93, .0085, .004, .006, 8); m.prism('snow', poly(8, .0060, 0, X, y), DECK + H, DECK + H + .002)
def scaffold(m, r, u, v, w, d, h, z):
    """只剩钢骨的黑架子（官方图里戳在教堂左前方的那堆）"""
    n = 5
    for i in range(n):
        for j in (0, 1): p = R(u + (i / (n - 1) - .5) * w, v + (j - .5) * d); rod(m, 'cage', (*p, z), (*p, z + h * r.uniform(.6, 1.15)), .006)
    for q in (.3, .55, .8):
        for j in (0, 1): rod(m, 'cage', (*R(u - w / 2, v + (j - .5) * d), z + h * q), (*R(u + w / 2, v + (j - .5) * d), z + h * (q + .03)), .0045)

# ---------- 外墙和底盘 ----------
def undercarriage(m, r, p, q):
    """墙脚往里收，下面成组的履带：一组四个轮子，外面箍一圈履带板"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (math.sin(a), -math.cos(a)); t = (math.cos(a), math.sin(a)); W = .150; k = max(1, int(L / (W + .035)))
    for i in range(k):
        s = (i + .5) / k * L; H = .100; z0 = FOOT - .012; q_ = H / 2; pts = [(s + e * (W / 2 - q_) + q_ * math.cos(b), z0 + q_ + q_ * math.sin(b)) for e, bs in ((1, (-90, -45, 0, 45, 90)), (-1, (90, 135, 180, 225, 270))) for b in map(math.radians, bs)]
        F = lambda u, z, o: (p[0] + t[0] * u + n[0] * o, p[1] + t[1] * u + n[1] * o, z); N = len(pts); m.add('tyre', [F(*c, .006) for c in pts] + [F(*c, -.05) for c in pts], [tuple(range(N))] + [(j, j + N, (j + 1) % N + N, (j + 1) % N) for j in range(N)])
        m.add('hull', [F(s + (c[0] - s) * .88, z0 + q_ + (c[1] - z0 - q_) * .76, .0068) for c in pts], [tuple(range(N))])
        for j in range(4): u = s + (j - 1.5) * (W - .072) / 3 * 1.05; m.add('rim', [F(u + .0175 * math.cos(b), z0 + q_ + .0175 * math.sin(b), .0085) for b in [c * math.pi / 5 for c in range(10)]], [tuple(range(10))]); m.add('hull', [F(u + .0065 * math.cos(b), z0 + q_ + .0065 * math.sin(b), .0092) for b in [c * math.pi / 3 for c in range(6)]], [tuple(range(6))])
        for e in (-.35, .35): x, y, _ = F(s + e * W, 0, -.018); m.box('steelb', x, y, z0 + H * .7, .026, .034, .06, a)
def bulwark(m, r, p, q, vis):
    """一段竖条钢板墙：几块一段，段与段高低进出不一；每段是一条条宽窄不同的竖板，深浅交替。墙头是积雪的走道，外沿一道钢边"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); n = (math.sin(a), -math.cos(a)); t = (math.cos(a), math.sin(a)); s = 0; P = lambda u, o: (p[0] + t[0] * u + n[0] * o, p[1] + t[1] * u + n[1] * o); T = .034; out = []; last = None
    while s < L - 1e-6:
        l = min(r.choice((.13, .17, .21, .26)), L - s); l = L - s if L - s - l < .09 else l; h = r.choice([c for c in (.222, .236, .252) if c != last]); last = h; o = r.choice((0, .006, .012)); u = s; out.append((s, l, h, o))
        m.box('steeld', *P(s + l / 2, o - T / 2), .0, l, T, h - .004, a); m.box('head', *P(s + l / 2, o - .001), h - .008, l, .010, .012, a); m.box('head', *P(s + l / 2, o - T + .003), h - .006, l, .006, .008, a); m.box('snow', *P(s + l / 2, o - T / 2 + .001), h - .005, l, T - .012, .003, a)
        m.box('steeld', *P(s + l / 2, o + .004), -.004, l - .004, .022, .016, a); m.box('steelc', *P(s + l / 2, o + .008), .012, l - .004, .020, .004, a)                                        # 墙脚的踢脚线
        k = 0
        while u < s + l - .004:
            w = min(r.choice((.020, .026, .034, .042)), s + l - u); w = s + l - u if s + l - u - w < .014 else w; e = (0, .007)[k % 2] + r.choice((0, .002)); m.box(('steelb', 'steela', 'steelb', 'steelc')[k % 4 if r.random() < .8 else 0], *P(u + w / 2, o + e / 2), .014, w - .0015, e + .004, h - .024, a); u += w; k += 1
        s += l
    if vis: undercarriage(m, r, (p[0] - n[0] * .006, p[1] - n[1] * .006), (q[0] - n[0] * .006, q[1] - n[1] * .006))
    return out, P, a, n
def lattice(m, k, x, y, a, w, d, z0, z1, t=.0058):
    c, s = math.cos(a), math.sin(a); Q = [(x + c * i * w / 2 - s * j * d / 2, y + s * i * w / 2 + c * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = max(2, round((z1 - z0) / max(w, .026)))
    for p in Q: rod(m, k, (*p, z0), (*p, z1), t)
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n
        for j in range(4): rod(m, k, (*Q[j], z), (*Q[(j + 1) % 4], z), t * .8)
        if i < n: [rod(m, k, (*Q[j + (i % 2)], z), (*Q[(j + 1 - (i % 2)) % 4], z + (z1 - z0) / n), t * .7) for j in (0, 1)]
def works(m, r, x, y, a, n, w, kind='long', side=1, light=True):
    """墙头探出去的大块头工事，照 g13 那三种：long 低而长、一头带斜坡的廊子；mass 又高又重、整面竖肋、顶上一级级退；deck 挑出去的平台加一座钢塔。都有一半悬在墙外，底下斜撑"""
    c = (math.cos(a), math.sin(a)); P = lambda u, o: (x + c[0] * u + n[0] * o, y + c[1] * u + n[1] * o); X = lambda k, u, o, z, l, d, h, t=1.: m.box(k, *P(u, o), z, l, d, h, a, t); V = lambda u, o, z: (*P(u, o), z)
    def ribs(u0, u1, o, z, h, sp=.016, k='steela'):
        q = max(2, round((u1 - u0) / sp)); [X(k, u0 + (u1 - u0) * i / q, o, z, .0048, .006, h) for i in range(q + 1)]
    def lit(u0, u1, o, z, p=.4, sp=.016):
        q = max(1, round((u1 - u0) / sp))
        for i in range(q):
            e = P(u0 + (u1 - u0) * (i + .5) / q, o + .0032); quad(m, ('glow' if r.random() < .5 else 'white') if r.random() < p else 'win', *e, z, .0095, .0075, n)
    if kind == 'long':
        z, h, d = .212, .050, .070; X('steelb', 0, .014, z, w, d, h); X('steeld', 0, .014, z + h * .30, w + .002, d + .003, h * .30); ribs(-w / 2 + .004, w / 2 - .004, .014 + d / 2, z, h, .020); lit(-w / 2 + .01, w / 2 - .01, .014 + d / 2, z + h * .34, .18, .020); X('steelc', 0, .014, z + h, w + .006, d + .006, .004); X('snow', 0, .010, z + h + .004, w - .004, d - .012, .003)
        for i in range(4): u = (i / 3 - .5) * (w - .02); rod(m, 'steela', V(u, .044, z), V(u, .012, z - .070), .0075)
        u = side * w * .22; X('steelb', u, .004, z + h, w * .40, d * .62, .034); X('snow', u, .004, z + h + .034, w * .38, d * .55, .003); X('steeld', u, .004 + d * .31, z + h + .010, w * .36, .003, .012); v = [V(u - side * w * .20, .004 + e * d * .31, z + h + zz) for e in (-1, 1) for zz in (0, .034)] + [V(u - side * w * .44, .004 + e * d * .31, z + h) for e in (-1, 1)]; m.add('snow2', v, [(1, 3, 5, 4) if side > 0 else (3, 1, 4, 5)]); m.add('steelb', v, [(2, 3, 5), (0, 4, 1)] if side < 0 else [(3, 2, 5), (4, 0, 1)])
        rod(m, 'cage', V(-side * w * .36, .0, z + h), V(-side * w * .36, .0, z + h + .060), .005)
    elif kind == 'mass':
        z, h, d = .165, .130, .074; X('steelb', 0, .016, z, w, d, h); ribs(-w / 2, w / 2, .016 + d / 2, z - .02, h + .02, .0135, 'steelc'); X('steeld', 0, .016, z + h * .60, w + .010, d + .012, .014); lit(-w / 2, w / 2, .016 + d / 2 + .004, z + h * .615, .25, .0135); X('steelc', 0, .016, z + h, w + .008, d + .008, .005); X('snow', 0, .016, z + h + .005, w, d, .003)
        u = side * w * .12; X('steeld', u, .010, z + h + .008, w * .62, d * .66, .024); X('snow', u, .010, z + h + .032, w * .58, d * .58, .003); X('steelb', u + side * w * .1, .006, z + h + .035, w * .26, d * .34, .018); rod(m, 'cage', V(-side * w * .34, .02, z + h), V(-side * w * .34, .02, z + h + .075), .005); rod(m, 'cage', V(-side * w * .22, .0, z + h), V(-side * w * .22, .0, z + h + .05), .0045)
        for i in (-1, 1): v = [V(i * w * .36 + e, o, zz) for e in (-.007, .007) for o, zz in ((.052, z), (.010, z), (.010, z - .085))]; m.add('steelb', v, [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3)])
    else:
        z, d = .225, .085; X('steelc', 0, .022, z, w, d, .010); X('snow', 0, .022, z + .010, w - .006, d - .006, .0025); [rod(m, 'steela', V(u, .058, z), V(u, .012, z - .075), .0075) for u in (-w * .42, 0, w * .42)]; [rod(m, 'cage', V(-w / 2, o, z + .024), V(w / 2, o, z + .024), .004) for o in (.063,)]
        X('steelb', -side * w * .22, .016, z + .010, w * .42, d * .62, .036); X('snow', -side * w * .22, .016, z + .046, w * .40, d * .55, .003); lit(-side * w * .22 - w * .19, -side * w * .22 + w * .19, .016 + d * .31, z + .022, .3); lattice(m, 'steela', *P(side * w * .30, .030), a, .036, .034, .0, .345, .0062); X('steeld', side * w * .30, .030, .345, .042, .040, .007); X('crim', side * w * .30, .030, .352, .034, .032, .002); rod(m, 'cage', V(side * w * .30, .030, .352), V(side * w * .30, .030, .385), .0045)
    if light: spot(m, *P(-side * w * .40, .040), {'long': .266, 'mass': .300, 'deck': .236}[kind], a, n)
def spot(m, x, y, z, a, n): m.box('steeld', x, y, z, .013, .013, .010, a); m.box('cold', x + n[0] * .002, y + n[1] * .002, z + .010, .0095, .0095, .0085, a)
def walls(m, r):
    m.prism('hull', inset(HULL, .052), -.30, .02); m.prism('street', inset(HULL, .02), .015, DECK); vis = (1, 1, 1, 0, 0, 0, 1, 1); E = []; M_ = len(HULL)
    for i in range(M_): E.append(bulwark(m, r, HULL[i], HULL[(i + 1) % M_], vis[i]))
    for i, (x, y) in enumerate(HULL):                                                              # 转角：两块斜包的厚板，和墙一样高，不做角楼
        (px, py), (qx, qy) = HULL[i - 1], HULL[(i + 1) % M_]; a = (math.atan2(y - py, x - px) + math.atan2(qy - y, qx - x)) / 2 if i else math.atan2(qy - y, qx - x) - .5; k = .988; m.box('steelb', x * k, y * k, .0, .060, .040, .246, a); m.box('head', x * k, y * k, .246, .062, .042, .004, a); m.box('snow2', x * k, y * k, .250, .054, .028, .002, a)
    def at(i, u): (x, y), (X, Y) = HULL[i], HULL[(i + 1) % M_]; return x + (X - x) * u, y + (Y - y) * u, E[i][2], E[i][3]
    for i, u, w, k, s in ((0, .085, .13, 'deck', -1), (0, .27, .19, 'long', -1), (0, .655, .105, 'mass', 1), (0, .775, .18, 'long', 1), (0, .93, .12, 'deck', 1), (2, .20, .105, 'mass', -1), (2, .47, .20, 'long', 1), (2, .80, .13, 'deck', -1), (4, .42, .20, 'long', 1), (4, .74, .11, 'mass', 1), (6, .55, .20, 'long', 1)): works(m, r, *at(i, u), w, k, s, i in (0, 2))
    for i, u in ((0, .54), (1, .5)): x, y, a, n = at(i, u); spot(m, x - n[0] * .004, y - n[1] * .004, .250, a, n)
    for i, u in ((0, .365), (0, .555), (0, .855), (2, .63)):                                              # 墙头的红旗
        x, y, a, n = at(i, u); x -= n[0] * .01; y -= n[1] * .01; rod(m, 'cage', (x, y, .23), (x, y, .335), .005); e = (.94, .34); X = [(x + e[0] * .032 * s, y + e[1] * .032 * s, zz) for s, zz in ((0, .333), (.5, .336), (1, .330), (1, .308), (.5, .314), (0, .311))]; m.add('flag', X, [(0, 1, 4, 5), (1, 2, 3, 4)])
    # 大道出南墙的闸门
    gx = R(.27, 0); y = HULL[0][1]; k = (y - gx[1]) / CA; x = gx[0] - SA * k
    for s in (-1, 1):
        m.box('steelb', x + s * .100, y - .004, .0, .040, .060, .262, 0); m.box('crim', x + s * .100, y - .004, .262, .036, .056, .003, 0); [m.box('steelc', x + s * .100 + e * .0125, y - .035, .0, .006, .006, .255, 0) for e in (-1, 0, 1)]
    m.box('steeld', x, y - .002, .0, .165, .046, .200, 0); m.box('steelc', x, y - .006, .200, .240, .056, .030, 0); m.box('steeld', x, y - .0345, .208, .200, .002, .012, 0); m.box('snow', x, y - .004, .230, .236, .048, .003, 0); m.box('hull', x, y - .023, .02, .150, .006, .165, 0)
    for e in range(-3, 4): m.box('steelb' if e % 2 else 'steela', x + e * .021, y - .027, .02, .017, .005, .150 if e else .155, 0)
    for e in (-1, 1): quad(m, 'lamp', x + e * .080, y - .036, .180, .008, .008, (0, -1))

# ---------- 总装 ----------
def avenue(m, r):
    uc = sum(AV) / 2; W = AV[1] - AV[0]; v0, v1 = -.560, .860; L = v1 - v0; ys, yn = HULL[0][1] + .018, HULL[4][1] - .018; cut = lambda u, y: R(u, (y - u * SA) / CA)          # 两头齐着城墙内侧切，不戳出墙外
    for k, w, z, h in (('walk', W + .034, DECK, .003), ('road', W - .012, DECK + .003, .001)): m.prism(k, [cut(uc - w / 2, ys), cut(uc + w / 2, ys), cut(uc + w / 2, yn), cut(uc - w / 2, yn)], z, z + h)
    for o, k, w, a, b in ((0, 'yard', .0055, .05, .15), (-.034, 'street', .009, .06, .22), (.034, 'street', .009, .06, .22), (-.052, 'street', .006, .03, .10), (.052, 'yard', .006, .03, .09)):
        v = v0
        while v < v1 - .03: l = min(r.uniform(a, b), v1 - v); B(m, k, uc + o + r.uniform(-.002, .002), v + l / 2, DECK + .004, w, l, .0008); v += l + r.uniform(.015, .05)
    for v in (-.292, .325): B(m, 'road', uc, v, DECK + .0035, W + .036, .034, .001)
    for i in range(int(L / .043)):
        v = v0 + .02 + i * .043
        for s in (-1, 1):
            if r.random() < .80: x, y = R(uc + s * W / 2, v); rod(m, 'cage', (x, y, DECK), (x, y, DECK + .016), .003); m.box('lamp', x, y, DECK + .016, .0055, .0055, .0055, AL)
            for e in (.012, .026):
                if r.random() < .78: tree(m, r, *R(uc + s * (W / 2 + .013), v + e), DECK + .003)
def arcade(m, r, u, v0, v1):
    """大道西边那条低矮的长廊，斜顶，窗里亮着各色的灯（官方图左下角最暖的一条）"""
    w, h, k = .026, .030, int((v1 - v0) / .036)
    for i in range(k):
        v = v0 + (i + .5) * (v1 - v0) / k; l = (v1 - v0) / k - .002; dz = r.choice((0, .003)); B(m, 'wallc', u, v, DECK, w, l, h + dz); p = [(*R(u - w * .55, v - l / 2), DECK + h + dz + .010), (*R(u + w * .62, v - l / 2), DECK + h + dz), (*R(u + w * .62, v + l / 2), DECK + h + dz), (*R(u - w * .55, v + l / 2), DECK + h + dz + .010)]; m.add('snow2' if i % 3 else 'edge', p, [(0, 1, 2, 3)])
        for j in (-.25, .25):
            for z in (.005, .017):
                if r.random() < .55: x, y = R(u + w / 2 + .001, v + j * l); quad(m, r.choice(('glow', 'glow', 'glow2', 'white')), x, y, DECK + z, .0085, .0075, NU)
def plaza(m, r):
    """教堂前的广场：压实的雪地被教堂照成金褐色，越近越亮；铺地的分格、雪堆、几排小树"""
    z = DECK; B(m, 'snow2', -.165, .010, z, .73, .63, .0015); B(m, 'plaza', -.165, .008, z + .0015, .69, .59, .001); B(m, 'plazab', -.124, .062, z + .0025, .665, .505, .001)
    for i in range(12): B(m, 'plaza', -.44 + i * .052, -.215, z + .0035, .0035, .115, .0004)
    for v in (-.18, -.225): B(m, 'plaza', -.16, v, z + .0035, .60, .0035, .0004)
    for i in range(20):                                                                             # 广场上没扫净的雪，被照成金色
        u, v = r.uniform(-.46, .12), r.choice((r.uniform(-.27, -.16), r.uniform(-.25, -.19))); w = r.uniform(.018, .042); t = r.uniform(.25, .45); m.prism('gsnow' if v > -.235 else 'snow2', [R(u + w * a * r.uniform(.75, 1.15), v + w * t * b * r.uniform(.75, 1.15)) for a, b in poly(9, 1)], z + .003, z + .005, .9)
    for i in range(26):
        u, v = r.choice(((r.uniform(-.44, .10), r.uniform(-.285, -.265)), (r.uniform(-.505, -.47), r.uniform(-.12, .24)))); x, y = R(u, v); q = r.uniform(.010, .018); m.prism('gsnow' if v > -.2 else 'snow2', poly(7, q, r.random(), x, y), z, z + q * .55, .35)
    for i in range(9): x, y = R(-.41 + i * .058, -.150); rod(m, 'cage', (x, y, z), (x, y, z + .022), .003); m.box('lamp', x, y, z + .022, .006, .006, .006, AL)
def build(m):
    r = random.Random(1101); walls(m, r); avenue(m, r); I = inset(HULL, .060); z = DECK
    plaza(m, r); church(m, r)
    palace(m, r, .163, -.045, .115, .060); palace(m, r, .163, .140, .270, .056)
    for u, v, h in ((.150, -.262, .30), (-.475, -.215, .32), (.150, .345, .33), (-.555, .010, .34)): clock(m, u, v, h)
    au, av = -.115, -.198                                                                            # 广场南端缺了一角的方石拱：两条腿、一道横梁，西头那角缺了一块
    for e, h in ((-1, .030), (1, .044)): B(m, 'arch', au + e * .019, av, z, .015, .016, h)
    B(m, 'arch', au + .008, av, z + .034, .037, .016, .016); B(m, 'arch', au - .018, av, z + .030, .018, .016, .008); B(m, 'gsnow', au + .008, av, z + .050, .034, .013, .002)
    F = [(.075, -.440, .155, .130, .180), (-.125, -.425, .155, .130, .165), (-.345, -.440, .140, .125, .150)]; [finblock(m, r, *f) for f in F]; arcade(m, r, .175, -.64, -.32)
    C = [(-.560, .535, .200, .36), (-.315, .585, .180, .30), (.255, .580, .195, .34), (.845, .575, .150, .22)]; [cooling(m, *c) for c in C]; stacks(m, -.01, .625, .33)
    IT = [(-.745, -.270, .61, 1.2), (.665, -.385, .58, 1.2), (-.850, .215, .42, .95)]; [itower(m, r, *t) for t in IT]
    SL = [(.800, -.115, .46, 1.0), (.862, -.045, .40, .9), (.55, .555, .38, .9)]; [slim(m, *t) for t in SL]
    CR = [(-.875, -.415, .41, 1.75, .17), (.800, .235, .40, 2.75, .20)]; [crane(m, *c) for c in CR]; B(m, 'wallc', -.30, -.275, z, .11, .055, .05); B(m, 'snow', -.30, -.275, z + .05, .106, .051, .003); scaffold(m, r, -.30, -.275, .085, .036, .10, z + .05)
    BAN = [(x, y, w * .72) for x, y, w, h in C] + [(x, y, .062) for x, y, *_ in IT] + [(x, y, .034) for x, y, *_ in SL + CR] + [(-.01, .625, .085)]
    def free(u0, u1, v0, v1, g=.0):
        for a in (0, .5, 1):
            for b in (0, .5, 1):
                if not inside(R(u0 + (u1 - u0) * a, v0 + (v1 - v0) * b), I): return False
        if u1 > AV[0] - .018 and u0 < AV[1] + .018: return False
        if u1 > -.545 and u0 < .21 and v1 > -.315 and v0 < .335: return False
        if u1 > -.600 and u0 < -.50 and v1 > -.05 and v0 < .07: return False
        for u, v, w, d, h in F:
            if u1 > u - w / 2 - .022 and u0 < u + w / 2 + .022 and v1 > v - d / 2 - .022 and v0 < v + d / 2 + .022: return False
        if u1 > .155 and u0 < .195 and v0 < -.31: return False
        for x, y, q in BAN:
            u, v = UV(x, y); du, dv = max(u0 - u, 0, u - u1), max(v0 - v, 0, v - v1)
            if math.hypot(du, dv) < q: return False
        return True
    BU, BV, SU, SV = .258, .178, .029, .026; done = []
    def put(u0, u1, v0, v1):
        d = math.hypot((u0 + u1) / 2, (v0 + v1) / 2); near = max(0, 1 - d / .75); h = r.uniform(.074, .094) + .014 * near; h = h * .88 if u0 < AV[1] + .05 and u0 > AV[0] else h; W, D = u1 - u0, v1 - v0; k = 'O' if W < .13 else r.choices(('O', 'U', '=', 'C'), (7, 2, .6, 1.2))[0]; court(m, r, u0, u1, v0, v1, h, .018 + .060 * near, k, .033 if D > .13 else .030); done.append((u0, u1, v0, v1))
    for side in (1, -1):
        for i in range(0, 6):
            u0 = AV[1] + .024 + i * (BU + SU) if side > 0 else AV[0] - .024 - (i + 1) * BU - i * SU; u1 = u0 + BU
            for j in range(-9, 9):
                v0 = -.27 + j * (BV + SV) + (.0 if side > 0 else .02) + (.05 if i % 2 and side > 0 else 0); v1 = v0 + BV
                if free(u0, u1, v0, v1): put(u0, u1, v0, v1); continue
                hit = False
                for a0, a1 in ((0, .62), (.38, 1), (0, .47), (.53, 1)):
                    if free(u0 + BU * a0, u0 + BU * a1, v0, v1): put(u0 + BU * a0, u0 + BU * a1, v0, v1); hit = True; break
                if hit: continue
                for b0, b1 in ((0, .45), (.55, 1)):
                    for a0, a1 in ((0, 1), (0, .6), (.4, 1), (0, .3), (.35, .65), (.7, 1)):
                        if free(u0 + BU * a0, u0 + BU * a1, v0 + BV * b0, v0 + BV * b1): put(u0 + BU * a0, u0 + BU * a1, v0 + BV * b0, v0 + BV * b1); break
    def clear(u0, u1, v0, v1, g=.024): return free(u0, u1, v0, v1) and not any(u1 + g > a0 and u0 - g < a1 and v1 + g > b0 and v0 - g < b1 for a0, a1, b0, b1 in done)
    for W, D, step in ((.24, .165, .02), (.18, .165, .02), (.18, .135, .02), (.135, .15, .02), (.24, .034, .015), (.17, .034, .015), (.034, .15, .015), (.10, .034, .015), (.034, .09, .015), (.06, .034, .012)):
        v = -1.0
        while v < 1.0:
            u = -1.2
            while u < 1.2:
                if clear(u, u + W, v, v + D):
                    if D >= .12 and W >= .12: put(u, u + W, v, v + D)
                    else:
                        x, y = R(u + W / 2, v + D / 2); tall = .05 < W < .11 and x < -.25 and r.random() < .5; h = r.uniform(.14, .185) if tall else r.uniform(.060, .100); B(m, 'yard', u + W / 2, v + D / 2, DECK, W + .012, D + .012, .003); wing(m, r, u + W / 2, v + D / 2, W, D, h, DECK + .003, .045); done.append((u, u + W, v, v + D))
                    u += W + .024
                u += step
            v += step
    for i in range(46):                                                                             # 楼与墙之间剩下的碎地：一排排长条的库房，和楼同一个朝向
        for j in range(76):
            u, v = -1.25 + i * .056, -1.05 + j * .0275; l = r.choice((.042, .046, .030))
            if r.random() < .5 and clear(u - l / 2, u + l / 2, v - .009, v + .009, .016): shed(m, r, u, v, l, .0165, r.choice((.018, .022, .030)))
if __name__ == '__main__':
    import time; t = time.time(); m = M(); build(m); print(round(time.time() - t, 2), '秒', sum(len(f) for v, f in m.d.values()), '面', {k: len(f) for k, (v, f) in m.d.items()}); print(set(m.d) - set(MAT), set(MAT) - set(m.d)); P = [p for v, f in m.d.values() for p in v]; print([(round(min(p[i] for p in P), 3), round(max(p[i] for p in P), 3)) for i in range(3)])

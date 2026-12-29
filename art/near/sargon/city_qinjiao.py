"""沁礁镇（萨尔贡配城）。地上冷清，地下热闹。
地下的集市照 references/near/sargon/Avg_bg_bg_srgmarket.png：岩洞、洞里的光、破布棚、木桶。
地上的废弃庭院照 Avg_bg_bg_nobleD.png：大白圆顶、尖拱回廊、带竖槽的方塔、高棕榈、方水池。
没有官方俯瞰图，镇子的摆法是推的。脚下的六角坑是地形里现成的，这里给它砌一圈岩壁、铺坑底、开三个洞。"""
from citykit import *
MAT = {
    'adobe': ('#b08c6c', .9, 0), 'adobe2': ('#9e795b', .9, 0), 'adobe3': ('#c09e80', .9, 0), 'roof': ('#c6a88f', .9, 0), 'roof2': ('#b99a80', .9, 0), 'hole': ('#3d2a24', .95, 0), 'wood': ('#6b4b36', .9, 0),
    'court': ('#c2a28a', .8, 0), 'court2': ('#a88670', .85, 0), 'trim': ('#d3baa3', .75, 0), 'ochre': ('#b18a4c', .85, 0), 'recess': ('#4c342a', .95, 0), 'white': ('#d8cbb9', .7, 0), 'white2': ('#cbbba6', .75, 0), 'base': ('#8a674e', .95, 0), 'tile': ('#93694a', .8, 0), 'pave': ('#c4a893', .85, 0), 'pave2': ('#b3957f', .85, 0),
    'rock': ('#a67d5e', .95, 0), 'rock2': ('#8d654b', .95, 0), 'rock3': ('#75513d', .95, 0), 'seam': ('#b0896a', .95, 0), 'cave': ('#4a3026', .95, 0), 'lip': ('#ae8c73', .95, 0), 'floor': ('#6b4a3a', .95, 0), 'floor2': ('#7f5b46', .95, 0), 'floor3': ('#96705a', .95, 0),
    'sand': ('#bb9d87', .95, 0), 'sand2': ('#ae917b', .95, 0),
    'water': ('#66c6cf', .5, 0), 'leaf': ('#4d6f40', .9, 0), 'leaf2': ('#3b5a3e', .9, 0), 'leaf3': ('#6b8547', .9, 0), 'dry': ('#7d7a48', .95, 0), 'trunk': ('#7a5a42', .9, 0),
    'cloth': ('#80684c', .9, 0), 'cloth2': ('#a85a45', .9, 0), 'cloth3': ('#7fa3a0', .9, 0), 'cloth4': ('#9c8262', .9, 0),
    'fire': ('#ffac62', .8, 7.0), 'lamp': ('#ffb45e', .7, 2.4)}
R = random.Random
noise = lambda x, y: (math.sin(x * 3.1 + y * 1.7 + .6) + math.sin(x * -2.3 + y * 4.1 + 2.1) + math.sin(x * 6.3 + y * 5.2 + 4.0) * .6 + math.sin(x * 8.9 - y * 7.1 + 1.2) * .4) / 3
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
def smooth(a, b, v): t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t)
def loc(x, y, a=0): ca, sa = math.cos(a), math.sin(a); return lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)          # 局部坐标：u 顺着正面，v 往里

# ---------- 坑：一圈岩壁、三个洞、坑底 ----------
FLOOR = -.18
RIM = [(-.605, -.675), (-.615, -.245), (-.365, -.10), (-.01, -.10), (.265, -.235), (.280, -.635), (-.19, -.92)]                   # 顺时针：西墙、西北、正北、东北、东墙、南边两条
def loop():
    p = RIM
    for f in (.06, .22): p = [q for i in range(len(p)) for a, b in [(p[i], p[(i + 1) % len(p)])] for q in ((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), (b[0] + (a[0] - b[0]) * f, b[1] + (a[1] - b[1]) * f))]
    seg = [math.dist(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]; L = sum(seg); n = round(L / .0095); out = []; i = 0; acc = 0
    for k in range(n):
        t = k * L / n
        while acc + seg[i] < t: acc += seg[i]; i += 1
        f = (t - acc) / seg[i]; a, b = p[i], p[(i + 1) % len(p)]; out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    nor = []
    for k in range(n): a, b = out[(k - 4) % n], out[(k + 4) % n]; d = math.dist(a, b); nor.append((-(b[1] - a[1]) / d, (b[0] - a[0]) / d))
    return out, nor, L / n
CAVES = [(-.19, -.10, .118, .150, .140), (-.478, -.166, .064, .108, .088), (.118, -.162, .064, .110, .090)]                  # 洞口中心、半宽、高、深
def pit(m):
    r = R(5); P, N, ds = loop(); n = len(P)
    near = lambda x, y: min(range(n), key=lambda k: math.dist(P[k], (x, y))); C = [(near(x, y), w, h, d) for x, y, w, h, d in CAVES]
    north = [smooth(-.36, -.13, P[k][1]) for k in range(n)]
    top = [.008 + .068 * north[k] + (.004 + .006 * north[k]) * noise(P[k][0] * 7, P[k][1] * 7) for k in range(n)]
    Z = [0, .10, .20, .28, .30, .40, .50, .60, .64, .66, .76, .86, .93, 1.0]; layer = lambda f: 0 if f < .29 else 1 if f < .65 else 2                    # 横着分三层
    blocks = []
    for l in range(3):                                                                                                       # 每层竖着裂成宽窄不一的块，每块前后错开一点
        b = []; k = 0
        while k < n: q = max(3, round(r.uniform(.028, .085) / ds)); b += [(r.uniform(-1, 1), r.random(), k, q)] * q; k += q
        blocks.append(b[:n])
    def cave(k, f):
        """在洞里返回深度和离洞口边多远"""
        for c, w, h, d in C:
            u = ((k - c + n // 2) % n - n // 2) * ds / w
            if abs(u) < 1:
                hh = h * (1 - abs(u) ** 3.2) ** .6 * (1 + .10 * math.sin(u * 7 + c)); z = f * (top[k] - FLOOR)
                if z < hh: return d
        return 0
    off = lambda l, k: (.030, .010, .0)[l] * (.6 + .5 * noise(P[k][0] * 5 + l * 3, P[k][1] * 5)) + .013 * blocks[l][k][0] * (.5 + .5 * north[k]) - (.012 if blocks[l][k][2] == k else 0)
    V = {}
    def pt(k, j, l):
        k %= n
        if (k, j, l) not in V:
            f = Z[j]; d = cave(k, f); o = -d if d else off(l, k) + .005 * noise(k * .5, f * 9 + l); z = FLOOR - .02 + f * (top[k] - FLOOR + .02) + (.004 * noise(k * .7, f * 5) if 0 < j < len(Z) - 1 else 0); V[k, j, l] = ((P[k][0] - N[k][0] * o, P[k][1] - N[k][1] * o, z), d > 0)
        return V[k, j, l]
    for k in range(n):
        for j in range(len(Z) - 1):
            l = layer((Z[j] + Z[j + 1]) / 2); l1 = layer((Z[min(j + 1, len(Z) - 2)] + Z[min(j + 2, len(Z) - 1)]) / 2); q = [pt(k, j, l), pt(k + 1, j, l), pt(k + 1, j + 1, l1), pt(k, j + 1, l1)]; inn = sum(c for _, c in q); s = blocks[l][k][1]; f0 = (Z[j] + Z[j + 1]) / 2
            m.add('cave' if inn >= 3 else 'rock3' if inn else 'seam' if .64 < f0 < .76 and s > .25 else (('rock3', 'rock2', 'rock3'), ('rock2', 'rock2', 'rock3', 'rock'), ('rock', 'rock', 'rock2', 'seam'))[l][int(s * (3 if l == 0 else 4))], [c for c, _ in q], [(0, 3, 2, 1)])
    # 坑沿外面：一圈岩石的边，往外慢慢变成沙，最后沉到地面底下
    D = [0, .012, .03, .055, .09, .13, .18, .24, .31, .40]; wide = [1 if north[k] > .6 else .42 + .58 * north[k] if P[k][0] < .1 else .60 + .40 * north[k] for k in range(n)]; wide = [sum(wide[(k + i) % n] for i in range(-16, 17)) / 33 for k in range(n)]
    G = {}
    for k in range(n):
        for j, d in enumerate(D):
            w = d * wide[k]; j0 = pt(k, len(Z) - 1, 2)[0]; x, y = (j0[0], j0[1]) if j == 0 else (P[k][0] + N[k][0] * w, P[k][1] + N[k][1] * w); e = clamp(d + (.035 + .05 * (1 - north[k])) * noise(x * 4, y * 4), 0, 9); nk = north[k]
            hi = top[k] * (1 - smooth(.02, .17, d)) + .022 * smooth(.02, .17, d) - .085 * smooth(.26, .42, e); lo = top[k] + (.006 - top[k]) * smooth(0, .06, d) + .006 * noise(x * 4 + 2, y * 4) - .070 * smooth(.10, .42, e); z = lo + (hi - lo) * nk + .004 * noise(x * 6, y * 6) * smooth(0, .05, d); G[k, j] = (x, y, top[k] if j == 0 else z)          # 北边是一块平台；南边和西边只是一道坑沿，缓缓没进沙里
    for k in range(n):
        for j in range(len(D) - 1):
            x, y, _ = G[k, j]; b = blocks[2][k]; g = D[j] + .06 * noise(x * 9 + 2, y * 9) + .03 * b[0]; m.add(('rock', 'lip', 'seam')[int(b[1] * 3)] if g < .012 + .022 * north[k] else 'lip' if g < .022 + .035 * north[k] else 'sand2' if g < .10 * north[k] or noise(x * 7, y * 7 + 3) > .35 else 'sand', [G[k, j], G[(k + 1) % n, j], G[(k + 1) % n, j + 1], G[k, j + 1]], [(0, 3, 2, 1)])
    # 坑底：踩实的褐土
    g = .016; ins = [(P[k][0] + N[k][0] * .16, P[k][1] + N[k][1] * .16) if any(abs((k - c + n // 2) % n - n // 2) * ds < w * 1.1 for c, w, _, _ in C) else (P[k][0] + N[k][0] * .02, P[k][1] + N[k][1] * .02) for k in range(n)]; zf = lambda x, y: FLOOR + .006 * noise(x * 9, y * 9)
    for i in range(-46, 22):
        for j in range(-60, 12):
            if inside(((i + .5) * g, (j + .5) * g), ins): x, y = (i + .5) * g, (j + .5) * g; ally = abs(x + .185 + .02 * math.sin(y * 9)) + .022 * noise(x * 14, y * 14) + .014 * noise(x * 41, y * 37); m.add('floor3' if ally < .050 or (y > -.10 and noise(x * 20, y * 20) > -.3) else 'floor2' if noise(x * 6, y * 6 + 1) + .4 * noise(x * 33, y * 29) > .05 else 'floor', [(a * g, b * g, zf(a * g, b * g)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], [(0, 1, 2, 3)])
    for c, w, h, d in C:                                                                                                      # 洞里的灯火：藏在洞顶后面，照亮洞底，自己从外面看不见
        T = loc(*P[c], math.atan2(N[c][1], N[c][0]) - math.pi / 2); z = FLOOR + h * .80; lo_, zb = (.52, .44) if w > .1 else (.70, .64)
        m.add('fire', [(*T(u, v), z) for u, v in ((-w * .5, d * lo_), (w * .5, d * lo_), (w * .5, d * .92), (-w * .5, d * .92))], [(0, 3, 2, 1)]); m.add('fire', [(*T(-w * .5, d * .93), FLOOR + h * zb), (*T(w * .5, d * .93), FLOOR + h * zb), (*T(w * .5, d * .93), z), (*T(-w * .5, d * .93), z)], [(0, 1, 2, 3)])
        for i in range(4 if w > .1 else 2): u = r.uniform(-.7, .7) * w; v = r.uniform(.1, .6) * d; q = r.uniform(.016, .026); m.box('wood', *T(u, v), FLOOR - .01, q, q, q + .012, r.random())
        if w > .1:
            for u, v, zz in ((-.66, .014, .46), (.40, .050, .36)): x, y = T(u * w, v); m.box('lamp', x, y, FLOOR + h * zz, .011, .011, .013)
    return P, N

def tarp(m, k, T, w, d, zf, zb, r, sag=.010, z0=FLOOR, poles='fb', hem=.020, patch=None, ridge=0):
    """一块拉起来的旧布：前沿高 zf、后沿高 zb，中间往下垂，边上长短不一，补着别的颜色"""
    I, J = 6, 5; dz = [r.uniform(-.006, .006) for _ in range(4)]; edge = [r.uniform(-.007, .007) for _ in range(I + 1)]
    def at(i, j): u, v = i / I, j / J; z = zf + (zb - zf) * v + (dz[0] * (1 - u) + dz[1] * u) * (1 - v) + (dz[2] * (1 - u) + dz[3] * u) * v - sag * 4 * u * (1 - u) * (.55 + .45 * math.sin(math.pi * v)) - sag * 1.3 * v * (1 - v) * 2 + ridge * (1 - abs(2 * v - 1)); return (*T((u - .5) * w * (1 - .06 * math.sin(math.pi * v)), (v - .5) * d + (edge[i] if j == 0 else 0)), z)
    P = [[at(i, j) for i in range(I + 1)] for j in range(J + 1)]; pi, pj = r.randrange(I - 1), r.randrange(J - 1)
    for j in range(J):
        for i in range(I): m.add(patch if patch and pi <= i <= pi + 1 and pj <= j <= pj + 1 else k, [P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]], [(0, 1, 2, 3)])
    for i in range(I): a, b = P[0][i], P[0][i + 1]; e = hem * r.uniform(.3, 1.4); m.add(k, [(a[0], a[1], a[2] - e), (b[0], b[1], b[2] - e * r.uniform(.6, 1.2)), b, a], [(0, 1, 2, 3)])
    for i, j, c in ((0, 0, 'f'), (I, 0, 'f'), (0, J, 'b'), (I, J, 'b')):
        if c in poles and P[j][i][2] - z0 > .02: x, y, z = P[j][i]; m.box('wood', x, y, z0 - .02, .0065, .0065, z - z0 + .018)
def barrel(m, x, y, z, q, h): m.prism('wood', poly(8, q, .3, x, y), z - .01, z + h * .5, 1.08); m.prism('trunk', poly(8, q * 1.08, .3, x, y), z + h * .5, z + h, .90); m.prism('hole', poly(8, q * .72, .3, x, y), z + h - .002, z + h + .002)
def jar(m, x, y, z, q): m.prism('adobe2', poly(8, q * .6, 0, x, y), z - .005, z + q * 1.0, 1.65); m.prism('adobe2', poly(8, q, 0, x, y), z + q * 1.0, z + q * 2.1, .55); m.prism('hole', poly(8, q * .42, 0, x, y), z + q * 2.1, z + q * 2.1 + .002)
def goods(m, r, x, y, z, n, sx=.03, sy=.02, a=0):
    """一堆货：木桶、箱子、罐子、布包"""
    T = loc(x, y, a); done = []
    for _ in range(n * 6):
        if len(done) >= n: break
        u, v = r.uniform(-sx, sx), r.uniform(-sy, sy); q = r.uniform(.010, .016)
        if any(math.dist((u, v), c[:2]) < (q + c[2]) * .95 for c in done): continue
        done.append((u, v, q)); X, Y = T(u, v); c = r.random()
        if c < .42: barrel(m, X, Y, z, q * .88, q * 2.0)
        elif c < .72: m.box(r.choice(('wood', 'trunk', 'cloth')), X, Y, z - .01, q * 1.9, q * 1.6, .01 + q * r.uniform(1.1, 1.8), a + r.uniform(-.15, .15))
        elif c < .86: jar(m, X, Y, z, q * .9)
        else: bush(m, r, r.choice(('cloth4', 'cloth', 'cloth2')), X, Y, z - .004, q, q * 1.2)
def market(m):
    """坑底的集市：正对大洞口留一条走道，两边是高低错落的破布棚，前后叠着；货堆在棚边"""
    r = R(12); H = math.pi / 2; z = FLOOR
    S = [  # 颜色 x y 沿走道多长 往里多深 转角 前高 后高 补丁
        ('cloth', -.300, -.230, .085, .090, H + .10, .062, .086, 'cloth4'), ('cloth4', -.312, -.345, .120, .105, H - .06, .058, .082, 'cloth2'), ('cloth2', -.425, -.385, .095, .080, .22, .050, .074, None), ('cloth', -.300, -.475, .105, .095, H + .08, .064, .080, None), ('cloth4', -.415, -.500, .100, .085, .12, .048, .072, 'cloth'), ('cloth', -.525, -.420, .075, .070, .35, .046, .064, None),
        ('cloth', -.060, -.330, .115, .100, -H + .05, .060, .084, 'cloth3'), ('cloth3', -.070, -.445, .085, .085, -H - .08, .066, .078, None), ('cloth4', .055, -.375, .105, .085, -.20, .048, .074, 'cloth'), ('cloth', .045, -.475, .095, .080, -.10, .052, .072, 'cloth4'), ('cloth4', -.065, -.560, .115, .095, -H + .12, .058, .078, None), ('cloth', -.300, -.600, .110, .090, H, .054, .076, None), ('cloth2', .165, -.445, .080, .070, -.30, .046, .062, None)]
    for k, x, y, w, d, a, zf, zb, pt in S:
        T = loc(x, y, a); rg = r.random() < .45; tarp(m, k, T, w, d, z + zf * .80, z + (zf * .84 if rg else zb), r, patch=pt, sag=.006 if rg else .010, ridge=.026 if rg else 0); m.box('wood', *T(0, -d * .22), z - .01, w * .78, d * .26, .034, a)                  # 棚下一张摊子
        for i in range(4): u = (-.36 + i * .24 + r.uniform(-.04, .04)) * w; q = r.uniform(.011, .015); m.box(r.choice(('cloth4', 'cloth2', 'adobe3', 'cloth3')), *T(u, -d * .24), z + .023, q, q, r.uniform(.008, .013), a)
        goods(m, r, *T(r.choice((-1, 1)) * w * .60, -d * .30), z, 3, .018, .022, a)
    tarp(m, 'cloth2', loc(-.040, -.215, -.30), .095, .100, z + .008, z + .102, r, sag=.018, poles='b', hem=0); m.box('wood', -.012, -.165, z - .02, .008, .008, .13)               # 斜斜拉到地上的那块粉布
    for x, y, n in ((-.480, -.265, 5), (.115, -.265, 5), (-.395, -.180, 3), (.205, -.330, 4), (-.545, -.330, 3), (.150, -.540, 4), (-.180, -.660, 4), (-.265, -.160, 3)): goods(m, r, x, y, z, n, .040, .022)
    # 坑东侧折返的坡道：贴着东壁两折上到镇子，断一截
    A, B, C = (.130, -.640, FLOOR), (.175, -.345, -.095), (.285, -.575, .020)
    def ramp(p, q, w, miss=()):
        K = 11
        for i in range(K):
            if i in miss: continue
            a, b = [[p[c] + (q[c] - p[c]) * t for c in range(3)] for t in (i / K, (i + .93) / K)]; m.beam('rock3', (a[0], a[1], FLOOR - .05), (b[0], b[1], FLOOR - .05), w, a[2] - FLOOR + .05 + (b[2] - a[2]) * .5); m.beam('floor2', (a[0], a[1], (a[2] + b[2]) / 2 - .004), (b[0], b[1], (a[2] + b[2]) / 2 - .004), w * .8, .006)
    ramp(A, B, .040); m.box('rock3', .205, -.330, FLOOR - .05, .105, .060, .05 + .088, -.1); m.box('floor2', .205, -.330, -.094, .09, .046, .003, -.1); ramp((.236, -.345, -.090), C, .038, (6,))

# ---------- 地上：土坯房 ----------
WALLS = ('adobe', 'adobe2', 'adobe3')
def house(m, r, x, y, w, d, h, a, annex=None, z0=-.10):
    """平顶土坯房：墙往上收一点，顶上一圈女儿墙，墙上有补丁、门洞、小窗"""
    k = r.choice(WALLS); T = loc(x, y, a); t = .011; m.box(k, x, y, z0, w * 1.02, d * 1.02, h - .012 - z0, a, .955); m.box('base', x, y, z0, w * 1.035, d * 1.035, .014 - z0 + r.uniform(0, .008), a, .99); m.box('roof' if r.random() < .6 else 'roof2', x, y, h - .013, w * .95, d * .95, .002, a)
    W, D = w * .975, d * .975
    for u, v, ww, dd in ((0, -D / 2 + t / 2, W, t), (0, D / 2 - t / 2, W, t), (-W / 2 + t / 2, 0, t, D - 2 * t), (W / 2 - t / 2, 0, t, D - 2 * t)): m.box(k, *T(u, v), h - .014, ww, dd, .014 + (r.uniform(0, .006) if dd == t else 0), a)
    f = -d / 2 + .0005; door = r.uniform(-.3, .3) * w; m.box('hole', *T(door, f), -.02, .023, .008, .080, a); m.box('wood', *T(door, f - .001), .060, .031, .009, .005, a)
    for u in (-.36, -.12, .13, .37):
        if abs(u * w - door) > .026 and r.random() < .62: m.box('hole', *T(u * w, f + .001), h * r.uniform(.48, .60), .013, .007, .017, a)
    for _ in range(2):                                                                                                       # 补丁：另一种土色，贴在南墙和东墙上
        q = r.choice([c for c in WALLS if c != k]); pw = w * r.uniform(.22, .42); u = r.uniform(-.5, .5) * (w - pw); zz = r.uniform(.0, .45) * h; m.box(q, *T(u, f + .002), zz, pw, .008, h * r.uniform(.25, .45), a)
    q = r.choice([c for c in WALLS if c != k]); m.box(q, *T(w / 2 - .003, r.uniform(-.2, .2) * d), r.uniform(0, .3) * h, .008, d * r.uniform(.3, .5), h * .4, a)
    for v in (-.12, .15):
        if r.random() < .5: m.box('hole', *T(w / 2 - .001, v * d), h * .52, .007, .012, .017, a)
    if r.random() < .55 and w > .11: u = r.choice((-1, 1)) * w * .22; m.box(r.choice(('cloth4', 'cloth', 'wood', 'cloth4')), *T(u, r.uniform(-.1, .1) * d), h - .012, w * r.uniform(.24, .36), d * r.uniform(.3, .5), .004, a)          # 房顶上晾的席子
    if r.random() < .35: jar(m, *T(r.uniform(-.32, .1) * w, r.uniform(-.25, .28) * d), h - .012, r.uniform(.007, .010))
    if w > .13 and annex != 'e' and r.random() < .40:                                                                          # 贴着东墙上房顶的土台阶
        st = 4
        for i in range(st): m.box(k, *T(w / 2 + .013, (-.42 + .80 * (i + .5) / st) * d), z0, .024, .80 * d / st, -z0 + (h - .015) * (i + 1) / st, a)
    if annex == 'top': house_top(m, r, T, w, d, h, a, k)
    elif annex: s = 1 if annex == 'e' else -1; aw, ad, ah = w * .52, d * .74, h * r.uniform(.52, .68); X, Y = T(s * (w / 2 + aw / 2 - .006), -d * .10); house(m, r, X, Y, aw, ad, ah, a)
def house_top(m, r, T, w, d, h, a, k):
    ww, dd, hh = w * .46, d * .52, r.uniform(.040, .055); u, v = r.choice((-1, 1)) * w * .22, d * .18; x, y = T(u, v); m.box(k, x, y, h - .014, ww, dd, hh + .014, a, .97); m.box('roof', x, y, h + hh, ww * .80, dd * .80, .002, a)
    for e in (-1, 1): m.box(k, *T(u, v + e * (dd / 2 - .006)), h + hh - .002, ww * .97, .009, .009, a); m.box(k, *T(u + e * (ww / 2 - .006), v), h + hh - .002, .009, dd * .97, .009, a)
    m.box('hole', *T(u, v - dd / 2), h + .002, .015, .006, .026, a)
def lowwall(m, k, p, q, h, r):
    """矮土墙，墙头高低不平，塌了几处"""
    L = math.dist(p, q); n = max(2, round(L / .026))
    for i in range(n):
        if r.random() < .10: continue
        a, b = [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, -.06) for t in (i / n, (i + 1) / n)]; m.beam(k, a, b, .014, .06 + h * r.uniform(.6, 1.05))
TOWN = [  # x, y, 宽, 深, 高, 附房；北边一片
    (-.63, .10, .15, .115, .105, 'w'), (-.41, .245, .165, .12, .13, 'top'), (-.155, .265, .12, .11, .09, 'e'), (.055, .245, .10, .11, .115, None),
    (-.83, .285, .12, .11, .085, None), (-.63, .37, .17, .125, .15, 'top'), (-.405, .475, .13, .115, .10, 'w'), (-.085, .49, .155, .125, .155, 'top'),
    (-.755, .59, .115, .105, .08, 'e'), (-.50, .69, .165, .12, .125, 'w'), (-.235, .715, .12, .11, .10, None), (-.01, .73, .14, .12, .13, 'w'), (-.36, .91, .11, .095, .08, None), (.13, .93, .12, .10, .085, 'e'), (.73, .86, .13, .10, .09, None)]
EAST = [
    (.60, -.03, .145, .115, .125, 'top'), (.775, .06, .12, .105, .09, None), (.445, -.215, .11, .105, .09, None), (.655, -.195, .165, .125, .15, 'top'), (.895, -.135, .115, .105, .085, 'w'),
    (.485, -.43, .14, .115, .11, 'e'), (.755, -.415, .115, .105, .095, None), (.46, -.665, .11, .10, .08, None), (.67, -.64, .14, .11, .105, 'e'), (.935, -.345, .10, .09, .07, None), (.86, .235, .125, .105, .10, 'e'), (.42, -.88, .10, .09, .065, None), (.92, -.60, .09, .085, .06, None)]
def town(m):
    r = R(31)
    for g, a in ((TOWN, .10), (EAST, -.09)):
        for x, y, w, d, h, x2 in g: house(m, r, x, y, w, d, h, a + r.uniform(-.035, .035), x2, z0=-.02 if y < .2 and x < .2 else -.10)
    for p, q, h in (((-.735, .175), (-.555, .195), .030), ((-.52, .56), (-.36, .575), .028), ((-.36, .575), (-.352, .66), .028), ((-.90, .20), (-.735, .175), .026), ((-.86, .68), (-.70, .70), .024), ((.38, -.56), (.56, -.575), .030), ((.80, -.26), (.99, -.28), .026), ((.565, -.30), (.57, -.52), .026), ((.80, -.50), (.80, -.70), .026), ((-.15, .86), (.04, .875), .026), ((-.93, .02), (-.80, -.03), .028), ((.60, -.80), (.75, -.79), .024)): lowwall(m, r.choice(WALLS), p, q, h, r)
    m.prism('adobe3', poly(10, .026, 0, -.265, .455), -.05, .040); m.prism('hole', poly(10, .017, 0, -.265, .455), .039, .042)                 # 空地上的井
    for x, y, a, k, w in ((-.36, .155, .10, 'cloth', .085), (.605, -.120, -.09, 'cloth4', .085), (-.075, .375, .10, 'cloth4', .08), (.52, -.54, -.09, 'cloth', .08)): tarp(m, k, loc(x, y, a), w, .062, .058, .076, r, z0=0)
    for x, y in ((-.52, .19), (-.30, .39), (-.02, .185), (.60, -.09), (.40, -.32), (.62, -.51), (-.56, .52), (.80, .10)):
        for _ in range(2): barrel(m, x + r.uniform(-.02, .02), y + r.uniform(-.015, .015), .01, r.uniform(.008, .012), .022)
def ground(m):
    """镇子脚下踩实的沙：不规则的几片，边上沉进地里"""
    g = .022; bl = lambda x, y, X, Y, a, b: ((x - X) / a) ** 2 + ((y - Y) / b) ** 2
    e = lambda x, y: math.sqrt(min(bl(x, y, -.30, .44, .68, .55), bl(x, y, .57, -.26, .38, .64), bl(x, y, .36, .42, .37, .42))) + .20 * noise(x * 2.6 + 1, y * 2.6)
    P, _, _ = loop(); P = P[::6]; Z = lambda q, x, y: .024 + .012 * smooth(.5, .8, x) + .003 * noise(x * 8, y * 8) - .085 * smooth(.62, 1.12, q)
    for i in range(-56, 58):
        for j in range(-52, 52):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; c = [(a * g, b * g) for a, b in q]; E = [e(*p) for p in c]
            if min(E) > 1.08 or any(inside(p, P) for p in c) or min(math.dist(c[0], p) for p in P) < .05: continue
            m.add('sand2' if noise(c[0][0] * 4 + 5, c[0][1] * 4) > .10 else 'sand', [(*p, Z(t, *p)) for p, t in zip(c, E)], [(0, 1, 2, 3)])

# ---------- 废弃庭院 ----------
def arch(w, h, n=5, spring=.52):
    """尖拱的轮廓：从左脚到右脚，(u, z)"""
    s = h * spring; out = [(-w / 2, 0)]
    for i in range(n + 1): t = i / n; out.append((-w / 2 * (1 - t ** 1.7), s + (h - s) * math.sin(t * math.pi / 2) ** .92))
    return out + [(-u, z) for u, z in out[-2::-1]]
def arcade(m, T, L, n, z0, h, k='court', dep=.030, open_=.70, rise=.80, back='recess', head='trim', t=.010, spand=None):
    """一排尖拱：T(u,v) 里 u 沿着墙、v 往里。前面一层带洞的墙，后面退进去 dep 是暗的里墙"""
    p = L / n; A = arch(p * open_, h * rise)
    m.add(back, [(*T(-L / 2, dep), z0), (*T(L / 2, dep), z0), (*T(L / 2, dep), z0 + h), (*T(-L / 2, dep), z0 + h)], [(0, 1, 2, 3)])
    for i in range(n):
        c = -L / 2 + p * (i + .5); a, b = c - p / 2, c + p / 2; F = lambda u, z, v=0: (*T(u, v), z0 + z); w = p * open_ / 2
        m.add(k, [F(a, 0), F(c - w, 0), F(c - w, h), F(a, h), F(c + w, 0), F(b, 0), F(b, h), F(c + w, h)], [(0, 1, 2, 3), (4, 5, 6, 7)])
        for (u, z), (u1, z1) in zip(A, A[1:]):
            if u1 > u + 1e-6: m.add(spand or k, [F(c + u, z), F(c + u1, z1), F(c + u1, h), F(c + u, h)], [(0, 1, 2, 3)])
            m.add('court2', [F(c + u, z), F(c + u1, z1), F(c + u1, z1, t), F(c + u, z, t)], [(0, 3, 2, 1)])
    if head: q = [T(-L / 2 - .004, -.007), T(L / 2 + .004, -.007), T(L / 2 + .004, dep), T(-L / 2 - .004, dep)]; m.prism(head, q, z0 + h - .001, z0 + h + .009)
def palm(m, r, x, y, h, z=.0, s=1.0):
    lx, ly = r.uniform(-.10, .10) * h, r.uniform(-.05, .05) * h; at = lambda t: (x + lx * t * t, y + ly * t * t, z + h * t); K = 5
    for i in range(K): a, b = at(i / K), at((i + 1) / K); w0, w1 = [.0085 * (1 - .35 * i_ / K) for i_ in (i, i + 1)]; m.add('trunk', [(a[0] + w0 * c, a[1] + w0 * d, a[2]) for c, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(b[0] + w1 * c, b[1] + w1 * d, b[2]) for c, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    X, Y, Z = at(1); n = 17; o = r.random(); m.prism('trunk', poly(6, .011, 0, X, Y), Z - .012, Z + .004, 1.2)
    for i in range(n):                                                                                                       # 一圈细长的叶子，上面一层翘着，下面一层垂着
        lowr = i % 2; a = (i + o + r.uniform(-.25, .25)) * 2 * math.pi / n; L = s * r.uniform(.060, .078) * (.86 if lowr else 1); up = r.uniform(.05, .3) if lowr else r.uniform(.5, .95); ca, sa = math.cos(a), math.sin(a); V = []
        for j in range(6): t = j / 5; q = L * (t ** .92); w = s * .0066 * (.6 + 2.2 * t * (1 - t)) * (1 if j < 5 else .1); zz = Z + L * (up * t - (up + (.85 if lowr else .50)) * t * t); V += [(X + ca * q - sa * w, Y + sa * q + ca * w, zz - w * .6), (X + ca * q, Y + sa * q, zz + w * .5), (X + ca * q + sa * w, Y + sa * q - ca * w, zz - w * .6)]
        m.add('leaf2' if lowr else ('leaf', 'leaf3')[i // 2 % 2], V, [(j * 3 + c, j * 3 + c + 1, j * 3 + c + 4, j * 3 + c + 3) for j in range(5) for c in (0, 1)])
def bush(m, r, k, x, y, z, q, h):
    n = 7; o = r.random() * 6; rows = [(1.0, 0), (1.08, .38), (.74, .80), (.0, 1.0)]; V = [(x + q * f * (1 + .22 * math.sin(i * 2.4 + o + g * 5)) * math.cos(i * 6.283 / n + o), y + q * f * (1 + .22 * math.sin(i * 2.4 + o + g * 5)) * math.sin(i * 6.283 / n + o), z + h * g) for f, g in rows for i in range(n)]
    m.add(k, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)])
def tower(m, x, y, w, h):
    """方塔：四面全是竖槽，顶上往外挑一块厚平板"""
    m.box('recess', x, y, -.1, w * .78, w * .78, h * .86 + .1); m.box('court', x, y, -.1, w * 1.06, w * 1.06, .1 + h * .34); m.box('trim', x, y, h * .34, w * 1.12, w * 1.12, .009); n = 5; b = w * .115
    for i in range(n):
        u = (i / (n - 1) - .5) * (w - b)
        for dx, dy in ((u, -(w - b) / 2), (u, (w - b) / 2), ((w - b) / 2, u), (-(w - b) / 2, u)): m.box('court', x + dx, y + dy, h * .34, b, b, h * .50)
    m.box('court', x, y, h * .82, w * 1.02, w * 1.02, h * .05); m.box('court2', x, y, h * .87, w * 1.08, w * 1.08, h * .025); m.box('trim', x, y, h * .895, w * 1.36, w * 1.36, h * .105 - .006); m.box('court', x, y, h - .006, w * 1.20, w * 1.20, .006)
def dome(m, x, y, z, q, h):
    prof = lambda t: (q * math.cos(t * math.pi / 2) ** .92, z + h * math.sin(t * math.pi / 2)); n, K = 56, 16; g = [prof(i / K) for i in range(K)] + [(.004, z + h)]; r = R(4); f = [[] for _ in range(2)]
    for j in range(K):
        tone = [r.random() for _ in range(n // 4 + 1)]
        for i in range(n): f[tone[(i + j * 2) % n // 4] > .70].append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))          # 石料一层一层，深浅略有不同
    V = [(x + a * math.cos(i * 2 * math.pi / n), y + a * math.sin(i * 2 * math.pi / n), b) for a, b in g for i in range(n)]; m.add('white', V, f[0]); m.add('white2', V, f[1])
    S = lambda a, t, o=.0022: (x + (prof(t)[0] + o) * math.cos(a), y + (prof(t)[0] + o) * math.sin(a), prof(t)[1] + o)
    N = 16
    for i in range(N):                                                                                                       # 圆顶下半圈一个个褐色尖拱花纹，中间是白的
        c = (i + .5) * 2 * math.pi / N; w = math.pi / N * .86
        for s in (-1, 1):
            for j in range(4): t, t1 = .06 + j * .085, .06 + (j + 1) * .085; f, f1 = 1 - j / 4, 1 - (j + 1) / 4; m.add('tile', [S(c + s * w * f, t), S(c + s * w * max(0, f - .48), t), S(c + s * w * max(0, f1 - .48), t1), S(c + s * w * f1, t1)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)])
    for t in (.46,):                                                                                                      # 花纹上面收一圈线脚
        m.add('court', [S(i * 2 * math.pi / n, t + e, .0016) for e in (0, .022) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    m.prism('trim', poly(8, .012, 0, x, y), z + h - .004, z + h + .014, .4)
def vault(m, x, y0, y1, z, q):
    n = 8; A = [(x - q * math.cos(i * math.pi / n), z + q * math.sin(i * math.pi / n)) for i in range(n + 1)]; m.add('court', [(a, y, b) for y in (y0, y1) for a, b in A], [(i + n + 1, i + 1 + n + 1, i + 1, i) for i in range(n)] + [tuple(range(n, -1, -1))]); B = [(x + (a - x) * .72, z + (b - z) * .72) for a, b in A]; m.add('recess', [(a, y0 - .001, b) for a, b in B], [tuple(range(n, -1, -1))])
CX, CY = .42, .38
def courtyard(m):
    r = R(8); x0, x1, y0, y1 = CX - .275, CX + .275, CY - .225, CY + .225; dp = .072
    m.box('court2', CX, CY, -.12, .59, .49, .136); m.box('pave', CX, CY, .010, .575, .475, .012); m.box('pave2', CX, y0 - .034, -.1, .16, .05, .116)                         # 石台基，南边正中两级台阶
    g = .022
    for i in range(9):                                                                                                       # 院里铺石的深浅
        for j in range(6):
            if r.random() < .42: m.box('pave2' if r.random() < .6 else 'trim', CX - .176 + i * .044, CY - .135 + j * .044, g - .004, .041, .041, .0052)
    for i in range(7):                                                                                                       # 门前残留的一段石板路
        for j in (-1, 0, 1):
            if r.random() < .72: m.box(r.choice(('pave', 'pave2', 'trim')), CX + j * .034 - i * .006, y0 - .078 - i * .034, -.04, .031, .031, .068 + r.uniform(0, .004))
    def wing(T, L, n, up=True, k='court'):
        """两层回廊：下层一排尖拱，上层退进去一点，再一排"""
        h1 = .070; q = [T(-L / 2, .030), T(L / 2, .030), T(L / 2, dp), T(-L / 2, dp)]; m.prism('court2', q, -.05, g + h1); arcade(m, T, L, n, g, h1)
        q = [T(-L / 2, 0), T(L / 2, 0), T(L / 2, dp), T(-L / 2, dp)]; m.prism('court', q, g + h1 + .002, g + h1 + .008)
        if up:
            U = lambda u, v: T(u, v + .014); z = g + h1 + .008; h2 = .052; arcade(m, U, L, n, z, h2, dep=.024, rise=.84); m.prism('court2', [T(-L / 2, .036), T(L / 2, .036), T(L / 2, dp), T(-L / 2, dp)], z, z + h2); m.prism('court', [T(-L / 2, .008), T(L / 2, .008), T(L / 2, dp), T(-L / 2, dp)], z + h2 + .006, z + h2 + .011); m.prism('trim', [T(-L / 2, .008), T(L / 2, .008), T(L / 2, .018), T(-L / 2, .018)], z + h2 + .010, z + h2 + .018); m.prism('trim', [T(-L / 2, dp - .010), T(L / 2, dp - .010), T(L / 2, dp), T(-L / 2, dp)], z + h2 + .010, z + h2 + .018)
    ly = .45 - .055; my = y0 + .055 + ly / 2
    wing(lambda u, v: (x0 + dp - v, my - u), ly, 7); wing(lambda u, v: (x1 - dp + v, my + u), ly, 7)                                                            # 西、东两翼，正面朝院里
    for s, X in ((-1, x0), (1, x1)): arcade(m, (lambda u, v, X=X, s=s: (X - s * v + s * .002, my + s * u)), ly, 7, g, .070, dep=.004, back='recess', head='trim')           # 两翼朝外的一面
    for s in (-1, 1): c = CX + s * (.275 + .05) / 2; T = lambda u, v, c=c: (c + u, y0 + v); L = .275 - .05; arcade(m, T, L, 5, g, .058); m.prism('court', [T(-L / 2, .0), T(L / 2, .0), T(L / 2, .055), T(-L / 2, .055)], g + .058, g + .066); m.prism('court2', [T(-L / 2, .030), T(L / 2, .030), T(L / 2, .055), T(-L / 2, .055)], 0, g + .058); m.prism('trim', [T(-L / 2, -.004), T(L / 2, -.004), T(L / 2, .006), T(-L / 2, .006)], g + .064, g + .073)       # 南边只有一层，矮，让出院子
    for s in (-1, 1): m.box('court', CX + s * .046, y0 + .024, 0, .022, .058, .120); m.box('trim', CX + s * .046, y0 + .024, .120, .030, .066, .010)
    m.box('court', CX, y0 + .024, .096, .092, .046, .018); m.box('trim', CX, y0 + .024, .114, .10, .054, .008)                                                    # 正门
    # 北边正房：下层尖拱，上面一排细长拱窗，再上面是大白圆顶
    fy = y1 - .115; bw = .345
    for s in (-1, 1): wing(lambda u, v, s=s: (CX + s * (bw / 2 + (.275 - bw / 2) / 2) + u, fy + .02 + v), .275 - bw / 2, 2)
    T = lambda u, v: (CX + u, fy + v); m.box('court2', CX, fy + .03 + .145, -.1, bw, .29, .1 + g + .080); arcade(m, T, bw, 7, g, .080, dep=.030, open_=.64, rise=.84, spand='ochre'); m.prism('court', [T(-bw / 2, 0), T(bw / 2, 0), T(bw / 2, .32), T(-bw / 2, .32)], g + .087, g + .094)
    z = g + .094; w2 = bw * .92; U = lambda u, v: (CX + u, fy + .034 + v); m.box('court', CX, fy + .048 + .131, z, w2, .262, .064); arcade(m, U, w2, 9, z, .064, dep=.0134, open_=.46, rise=.84, t=.009, head=None); m.box('trim', CX, fy + .172, z + .064, w2 + .016, .288, .010); zz = z + .074
    m.box('court', CX, fy + .172, zz, w2 - .004, .270, .006); dy = fy + .034 + .150; m.prism('court', poly(40, .158, 0, CX, dy), zz, zz + .016); m.prism('trim', poly(40, .163, 0, CX, dy), zz + .014, zz + .021); dome(m, CX, dy, zz + .021, .156, .165)
    for s in (-1, 1): X = CX + s * .222; vault(m, X, fy + .080, fy + .18, g + .125, .040); m.box('court', X, fy + .135, -.05, .088, .12, .05 + g + .125); tower(m, CX + s * .232, fy + .245, .088, .50)
    # 方水池、花坛、棕榈
    px, py = CX + .015, CY - .035; m.box('trim', px, py, 0, .236, .146, .040); m.box('recess', px, py, .036, .212, .122, .0045); m.box('water', px, py, .037, .208, .118, .0055)
    for X, Y, w, d in ((CX - .165, CY + .045, .055, .085), (CX + .168, CY + .035, .050, .095)):
        m.box('trim', X, Y, 0, w, d, .031); m.box('hole', X, Y, .028, w - .010, d - .010, .0045)
        for _ in range(9): bush(m, r, r.choice(('leaf', 'leaf2', 'leaf3')), X + r.uniform(-.42, .42) * w, Y + r.uniform(-.42, .42) * d, .028, r.uniform(.011, .018), r.uniform(.018, .034))
    for X, Y, h in ((CX - .160, CY + .060, .30), (CX - .115, CY + .100, .24), (CX + .160, CY + .070, .31), (CX + .185, CY - .005, .25), (CX - .172, CY - .085, .26)): palm(m, r, X, Y, h - .06, .02)
def wild(m):
    """镇外的零碎：石头、枯草、镇口一两棵棕榈"""
    r = R(77)
    for x, y, h in ((.13, .10, .20), (.71, .085, .19), (-.24, .40, .18), (-.29, .37, .22)): palm(m, r, x, y, h, 0, .92)
    P, N, _ = loop()
    for _ in range(60): k = r.randrange(len(P)); d = r.uniform(.010, .085) ; x, y = P[k][0] + N[k][0] * d, P[k][1] + N[k][1] * d; q = r.uniform(.008, .024) * (1.15 - d * 4); bush(m, r, r.choice(('lip', 'rock', 'rock', 'seam')), x, y, .0 + .03 * smooth(-.36, -.13, y), q, q * r.uniform(1.4, 2.2))
    for _ in range(40):                                                                                                      # 坑脚下掉下来的石头
        k = r.randrange(len(P)); d = r.uniform(.03, .07); x, y = P[k][0] - N[k][0] * d, P[k][1] - N[k][1] * d
        if min(math.dist((x, y), c[:2]) - c[2] for c in CAVES) > .03: q = r.uniform(.008, .022); bush(m, r, r.choice(('rock', 'rock2', 'rock3')), x, y, FLOOR - .01, q, q * r.uniform(1.0, 1.7))
    n = 0
    while n < 60:
        x, y = r.uniform(-1.05, 1.12), r.uniform(-1.05, 1.08); e = math.hypot(x, y)
        if e < .55 or e > 1.15 or (abs(x - CX) < .33 and abs(y - .46) < .36) or any(abs(x - q_[0]) < .13 and abs(y - q_[1]) < .11 for q_ in TOWN + EAST) or noise(x * 3 + 4, y * 3) < .12 or inside((x, y), RIM): continue
        n += 1; q = r.uniform(.008, .017); bush(m, r, r.choice(('dry', 'dry', 'leaf3', 'lip')), x, y, .0, q, q * 1.5 + .015)
def build(m): ground(m); pit(m); market(m); town(m); courtyard(m); wild(m)

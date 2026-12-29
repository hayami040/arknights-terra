"""箱子地块：汐斯塔城外一块没铺完的钢地块，兼当货场。照 references/near/siesta/Avg_bg_41_g5_siestaunbuiltland_d.png 搭：
一排龙门吊（四条腿、两根并排的大梁、梁头伸出去；后面两座带 A 字架和斜拉杆）错开着排到远处；吊车脚边是锈红两层叠着的涂鸦集装箱和一只浅绿的；
西边、西北边是灰蓝铁皮仓库；地上是灰白旧石板，西半边露泥长草；东头和南边还没铺板，露着钢梁。灯照 …g6_siestaunbuiltland_n.png。"""
from citykit import *
MAT = {
    'under': ('#17141c', 1, 0), 'hull': ('#3a3444', .8, 0), 'seam': ('#25202e', .9, 0), 'lip': ('#6b6172', .7, 0), 'joist': ('#4e4350', .75, 0), 'plate': ('#7b727f', .7, 0), 'plate2': ('#6c6472', .75, 0),
    'dust': ('#8f858a', .95, 0), 'slab': ('#a89da1', .85, 0), 'slab2': ('#998f95', .9, 0), 'slab3': ('#b9aeb0', .8, 0), 'mud': ('#7a6a68', 1, 0), 'mud2': ('#6a5b5c', 1, 0), 'grass': ('#6f6e42', 1, 0), 'grass2': ('#58573a', 1, 0), 'grass3': ('#8d8550', 1, 0),
    'steel': ('#61453d', .7, 0), 'steeld': ('#392b2c', .8, 0), 'steell': ('#94664f', .65, 0), 'far': ('#5b4744', .75, 0), 'fard': ('#3a2e30', .8, 0), 'farl': ('#87675f', .7, 0), 'rust': ('#7e4738', .8, 0), 'rod': ('#33262f', .8, 0),
    'red': ('#a8402c', .7, 0), 'redd': ('#74291f', .8, 0), 'redl': ('#c2563c', .65, 0), 'old': ('#79463c', .75, 0), 'oldd': ('#50302b', .8, 0), 'oldl': ('#94604f', .7, 0), 'grn': ('#a9bfa0', .7, 0), 'grnd': ('#75896d', .8, 0), 'grnl': ('#c9dabd', .65, 0), 'mos': ('#7a8a74', .75, 0), 'mosd': ('#525f4d', .8, 0), 'mosl': ('#93a38a', .7, 0),
    'blu': ('#596875', .7, 0), 'blud': ('#3d4854', .8, 0), 'blul': ('#738390', .65, 0), 'org': ('#a27038', .7, 0), 'orgd': ('#6e4c2a', .8, 0), 'orgl': ('#b98a58', .65, 0), 'brn': ('#665049', .8, 0), 'brnd': ('#473834', .85, 0), 'brnl': ('#836a62', .7, 0),
    'wall': ('#56607a', .8, 0), 'walld': ('#3c475c', .85, 0), 'walll': ('#74829a', .7, 0), 'roof': ('#4c566a', .75, 0), 'roof2': ('#626f85', .7, 0), 'patch': ('#6e585c', .8, 0), 'door': ('#131119', 1, 0), 'pane': ('#8399ae', .7, 0),
    'tag': ('#e9dfd8', .8, 0), 'tag2': ('#d3aeb2', .8, 0), 'tagk': ('#2c2430', .9, 0), 'wood': ('#9a7a62', .85, 0),
    'lamp': ('#ffc26a', .6, 2.0), 'spot': ('#ffcb85', .6, 24)}          # spot 藏在灯罩底下、朝下照，镜头看不见，只看得见它照亮的一小圈地
Z = .066                                                               # 台面
CX, CY = .14, .15; NX, NY = 14, 8; X0, Y0 = -.98, -.60                    # 地块的格子
OPEN = {(9, 0), (10, 0), (11, 0), (12, 0), (11, 1), (12, 1), (12, 2), (13, 2), (13, 3), (13, 4), (12, 5), (13, 5), (13, 7), (3, 0)}          # 只有钢梁，没铺板
BARE = {(13, 0), (13, 1)}                                                                                                               # 连梁都没架齐
IRON = {(10, 1), (11, 2), (12, 3), (12, 4), (11, 5), (12, 6), (13, 6), (12, 7), (8, 0), (10, 2)}                                              # 铺了钢板，还没铺石板
def cell(x, y): return int((x - X0) // CX), int((y - Y0) // CY)
def paved(x, y): c = cell(x, y); return 0 <= c[0] < NX and 0 <= c[1] < NY and c not in OPEN and c not in BARE

def slab(m, k, P, z0, dz):
    """一块石板：四个角各有各的高度"""
    n = len(P); m.add(k, [(x, y, Z - .004) for x, y in P] + [(x, y, z0 + d) for (x, y), d in zip(P, dz)], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
def face(m, k, P): m.add(k, P, [tuple(range(len(P)))])
def tilt(m, k, x0, x1, y0, y1, z0, z1, back):
    """长方块，顶面朝北低下去 back：低太阳从北边来，斜一点的顶才吃得到光"""
    m.add(k, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1 - back), (x0, y1, z1 - back)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

# ---------- 地块 ----------
def deck(m):
    r = random.Random(11); m.prism('under', [(-.97, -.59), (.97, -.59), (.97, .59), (-.97, .59)], -.3, .022)
    for i in range(NX):
        for j in range(NY):
            x, y = X0 + i * CX, Y0 + j * CY; c = (i, j)
            if c in OPEN or c in BARE: continue
            m.box('hull', x + CX / 2, y + CY / 2, -.3, CX, CY, .3 + Z - .010)
            if c in IRON:
                for a in (0, 1):
                    for b in (0, 1): k = r.choice(('plate', 'plate2', 'plate')); m.box(k, x + CX * (.25 + .5 * a), y + CY * (.25 + .5 * b), Z - .012, CX * .5 - .006, CY * .5 - .006, .012 + r.uniform(0, .004))
            else: m.box('dust', x + CX / 2, y + CY / 2, Z - .012, CX, CY, .012)
    solid = lambda i, j: 0 <= i < NX and 0 <= j < NY and (i, j) not in OPEN and (i, j) not in BARE
    for i in range(NX):                                                     # 台边：一道亮口、一段段直板、竖缝
        for j in range(NY):
            if not solid(i, j): continue
            x, y = X0 + i * CX, Y0 + j * CY
            if not solid(i, j - 1): m.box('lip', x + CX / 2, y + .004, Z - .014, CX, .016, .018); m.box('seam', x + CX / 2, y - .001, .012, CX * .72, .004, .026); m.box('seam', x + .004, y - .002, -.3, .012, .006, .3 + Z - .014); m.box('joist', x + CX * .5, y - .003, -.3, .018, .012, .3 + Z - .016)
            if not solid(i + 1, j): m.box('lip', x + CX - .004, y + CY / 2, Z - .014, .016, CY, .018)
            if not solid(i, j + 1): m.box('lip', x + CX / 2, y + CY - .004, Z - .014, CX, .014, .020)
            if not solid(i - 1, j): m.box('lip', x + .004, y + CY / 2, Z - .014, .014, CY, .018)
    for (i, j) in OPEN:                                                      # 没铺板的格子：四边大梁、中间一根小梁，底下是暗的
        x, y = X0 + i * CX, Y0 + j * CY
        for a in (0, 1): m.box('joist', x + CX * a, y + CY / 2, Z - .030, .020, CY + .02, .026)
        for b in (0, 1): m.box('joist', x + CX / 2, y + CY * b, Z - .030, CX + .02, .020, .026)
        m.box('hull', x + CX / 2, y + CY / 2, Z - .034, .012, CY, .018)
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)): m.box('joist', x + CX * a, y + CY * b, -.3, .024, .024, .3 + Z - .004)
    for y, L in ((-.60, .10), (-.45, .06), (-.30, .12)): m.box('joist', .84 + L / 2, y, Z - .030, L, .020, .026)                       # 东南角伸出来的断梁
    for x, y, h in ((.98, -.60, .13), (.98, -.45, .20), (.98, -.30, .24), (.98, -.15, .16), (.98, 0, .20), (.98, .15, .13), (.98, .60, .26), (.84, .60, .20), (.84, -.60, .10), (-.965, -.585, .15), (.70, -.60, .07)):
        m.box('joist', x, y, -.3, .024, .024, .3 + Z + h); m.box('hull', x, y, Z + h, .026, .026, .006)
    m.beam('joist', (.98, -.45, Z + .15), (.98, -.30, Z + .15), .016, .018); m.beam('joist', (.84, .60, Z + .16), (.98, .60, Z + .16), .016, .018); m.beam('rod', (.84, .60, Z + .02), (.98, .60, Z + .15), .012, .014); m.beam('joist', (.98, -.15, Z + .12), (.98, 0, Z + .12), .016, .018)

def bare(x, y):
    """泥和草露出来多少：西边多、东边少，成片；吊车底下那条斜着的路（顺着阳光的方向）是干净的石板"""
    n = math.sin(x * 9.1 + y * 6.3 + 1.0) + math.sin(x * -5.2 + y * 13.1 + 2.0) * .8 + math.sin(x * 17 + y * 11 + .4) * .5; road = max(0, 1 - abs(x - .02 - .36 * (y - .2)) / .17); return n * .20 + .26 - .42 * (x + .35) - road * .55
def stones(m):
    r = random.Random(23); y = Y0 + .012
    for _ in range(900):                                                     # 泥：一摊摊不规则的，贴着地
        x, y_ = r.uniform(-.94, .62), r.uniform(-.56, .52); b = bare(x, y_)
        if b < .16 or not all(paved(x + a, y_ + c) and cell(x + a, y_ + c) not in IRON for a in (-.05, .05) for c in (-.035, .035)): continue
        q = r.uniform(.6, 1.1); w = [r.uniform(.55, 1.2) for _ in range(17)]; m.prism('mud' if r.random() < .7 else 'mud2', [(x + .050 * q * k * math.cos(i * .3696), y_ + .024 * q * k * math.sin(i * .3696)) for i, k in enumerate(w)], Z - .004, Z + .0015 + .001 * r.random())
    while y < .59:
        h = r.uniform(.050, .095); x = X0 + .012 - r.uniform(0, .05)
        while x < .97:
            w = r.uniform(.07, .18); cx, cy = x + w / 2, y + h / 2; ok = all(paved(a, b) and cell(a, b) not in IRON for a, b in ((x + .006, y + .006), (x + w - .006, y + .006), (x + .006, y + h - .006), (x + w - .006, y + h - .006)))
            b = bare(cx, cy)
            if ok and r.random() > b * 1.5:
                g = .003 + .003 * r.random() + max(0, b) * .010; j = lambda: r.uniform(-.008, .008); P = [(x + g + j() * .6, y + g + j()), (x + w - g + j() * .6, y + g + j()), (x + w - g + j() * .6, y + h - g + j()), (x + g + j() * .6, y + h - g + j())]
                for a in ((0, 2) if r.random() < .3 else (r.randrange(4),) if r.random() < .7 else ()):          # 缺一两个角
                    a = P.index(P[a]); p, q, s = P[a - 1], P[a], P[(a + 1) % len(P)]; t = r.uniform(.15, .42); P = P[:a] + [(q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t), (q[0] + (s[0] - q[0]) * t, q[1] + (s[1] - q[1]) * t)] + P[a + 1:]
                tx, ty = r.gauss(0, .03), r.gauss(.045, .035); z = Z + .004 + .004 * r.random(); slab(m, r.choices(('slab', 'slab2', 'slab3'), (5, 3, 2))[0], P, z, [(px - cx) * tx - (py - cy) * ty for px, py in P])
            x += w
        y += h
def tuft(m, r, x, y, s=1.0):
    """一片草：东西向拉长的矮垫子，上面密密一层短叶"""
    L, D = .052 * s * r.uniform(.8, 1.4), .021 * s * r.uniform(.8, 1.2); w = [r.uniform(.65, 1.15) for _ in range(10)]; m.prism('grass', [(x + L * k * math.cos(i * .6283), y + D * k * math.sin(i * .6283)) for i, k in enumerate(w)], Z - .004, Z + .008, .72)
    for _ in range(int(120 * s)):
        a, q = r.uniform(0, 6.283), r.random() ** .5 * .95; bx, by = x + q * L * math.cos(a), y + q * D * math.sin(a); h = r.uniform(.010, .025) * (.75 + .35 * s) * (1.15 - .5 * q); lx, ly = r.uniform(-.009, .009), r.uniform(-.004, .006); w = .0030
        m.add(r.choices(('grass', 'grass2', 'grass3'), (6, 2, 3))[0], [(bx - w, by, Z), (bx + w, by, Z), (bx + lx + w * .5, by + ly, Z + h), (bx + lx - w * .5, by + ly, Z + h)], [(0, 1, 2, 3)])
def grass(m, keep):
    r = random.Random(31); n = 0
    for _ in range(4000):
        x, y = r.uniform(-.95, .60), r.uniform(-.57, .50)
        if n > 74: break
        if not all(paved(x + a, y + b) for a in (-.07, .07) for b in (-.02, .02)) or cell(x, y) in IRON or r.random() > max(0, bare(x, y)) ** 1.4 * 1.8 or any(a - .02 < x < b + .02 and c - .015 < y < d + .015 for a, b, c, d in keep): continue
        tuft(m, r, x, y, r.uniform(.6, 1.25)); n += 1
    for x, y, s in ((.17, -.525, 1.2), (.215, -.505, .9), (.06, -.545, 1.1), (.115, -.56, .8), (-.13, -.52, 1.0), (.20, -.47, .7), (-.08, -.565, .8), (.02, -.50, .7)): tuft(m, r, x, y, s)          # 浅绿箱子脚下那一丛

# ---------- 龙门吊 ----------
def girder(m, xa, xb, y, zt, d, w, ta=.07, tb=.07, c='steel'):
    """一根大梁：上下翼缘、中间腹板，两头底下斜着收"""
    P = [(xa, zt - d * .42), (xa + ta, zt - d), (xb - tb, zt - d), (xb, zt - d * .42), (xb, zt), (xa, zt)]; n = len(P); y0, y1 = y - w / 2, y + w / 2
    m.add(c, [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    r = random.Random(int((y + zt) * 5000)); e = [xa - .004] + sorted(r.uniform(xa + .05, xb - .05) for _ in range(5)) + [xb + .004]
    for a, b in zip(e, e[1:]): tilt(m, r.choices((c + 'l', c, 'rust'), (6, 3, 2))[0], a, b, y0 - .006, y1 + .006, zt - .004, zt + .008, .009)
    m.box(c + 'd', (xa + ta + xb - tb) / 2, y, zt - d - .004, xb - tb - xa - ta, w + .010, .008)
def lampat(m, x, y, z, w=.026):
    """灯罩 + 露在外面的一点亮 + 藏在底下朝下照的光"""
    m.box('rod', x, y, z, w + .008, .024, .012); m.box('lamp', x, y - .013, z - .006, w * .7, .004, .014); face(m, 'spot', [(x - w / 2, y - .009, z - .002), (x + w / 2, y - .009, z - .002), (x + w / 2, y + .009, z - .002), (x - w / 2, y + .009, z - .002)])
def crane(m, x, y, H, span, L, R, g, lw, pylon=0, trolley=None, load=None, lamp=None, stairs=False, hang=None, k=.045, house=0, c='steel'):
    """x,y 中心；H 梁顶；span 两边腿的间距；L、R 梁头伸出多少；g 前后两根梁的间距；k 后排腿往里收一点，四条腿才都看得见；c 颜色，远的灰一点"""
    cd, cl = c + 'd', c + 'l'; d, w = lw * .98, lw * .62; xl, xr, y0, y1 = x - span / 2, x + span / 2, y - g / 2, y + g / 2; zt = H; xa, xb = xl - L, xr + R; F = [(xl, y0), (xr, y0)]; B = [(xl + k, y1), (xr - k, y1)]
    for (fx, fy), (bx, by) in zip(F, B):                                       # 腿、脚下的横梁和轮箱
        m.beam(cd, (fx, fy - .030, Z + .012), (bx, by + .035, Z + .012), lw * .75, .022)
        for px, py in ((fx, fy - .020), (bx, by + .022)): m.box('rod', px, py, Z, lw * 1.25, .034, .020)
        tall = pylon and fx == xl
        for (px, py), q in (((fx, fy), 1), ((bx, by), .80)):
            t = pylon if tall else zt + .004; m.box(c if q == 1 else cd, px, py, Z + .015, lw * q, lw * q, t - Z - .015, 0, .94 if not tall else .74)
            if q == 1: m.box(cl, px + lw * .41, py - lw * .47, Z + .03, lw * .20, lw * .10, zt - d - Z - .035)                             # 腿东侧一道亮边
            for z in (Z + (zt - Z) * .40, Z + (zt - Z) * .72): m.box(cd, px, py, z, lw * q * 1.10, lw * q * 1.10, .008)
        m.beam(cd, (fx, fy, zt - d * .75), (bx, by, zt - d * .75), w, d * .5)
    for yy in (y0, y1): girder(m, xa, xb, yy, zt, d, w, c=c)
    for t, q in ((xa + .010, .018), (xb - .010, .018), *((xa + L * f, .014) for f in ((.36, .68) if L > .10 else (.5,))), *((xb - R * f, .014) for f in ((.36, .68) if R > .10 else (.5,)))): tilt(m, c, t - q / 2, t + q / 2, y0, y1, zt - d * .55, zt - .002, .010)          # 梁头之间的横档
    n = max(3, round(span / .055))                                                                 # 主跨上的走道栏杆
    for i in range(n + 1): m.box('rod', xl + span * i / n, y1 + w * .5, zt + .006, .008, .008, .024)
    m.box('rod', x, y1 + w * .5, zt + .026, span + .01, .009, .008)
    if house: hx = xr + R * .30; m.box(cd, hx, y, zt, .084, g * .95, .010); tilt(m, 'brn', hx - .034, hx + .034, y - g * .40, y + g * .40, zt + .008, zt + .044, .014); m.box('door', hx - .010, y - g * .40 - .001, zt + .018, .030, .004, .014)
    if trolley is not None:
        tx = trolley; tilt(m, 'brn', tx - .034, tx + .034, y0 - w * .2, y1 + w * .2, zt + .004, zt + .024, .012); m.box(cd, tx, y, zt - d - .018, .054, g * .5, .020); zl = load if load is not None else zt - d - .10
        for q in (-1, 1): m.box('rod', tx + q * .026, y - .012, zl, .0085, .0085, zt - d - .01 - zl)
        m.box('rust', tx, y - .012, zl - .010, .112, .040, .013)
        if hang: can(m, tx, y - .012, zl - .010 - .0505, hang)
    if pylon:                                                                                      # A 字架：两根高柱、顶上一根横梁、成对的斜拉杆
        for (px, py), q in ((F[0], 1), (B[0], .8)):
            for ex in (x + span * .06, xr + R * .25, xa + L * .22): m.beam('rod', (px, py, pylon - .026), (ex, py, zt), .0105, .012)
        m.beam(c, (xl, y0 - lw * .3, pylon - .022), (xl + k, y1 + lw * .3, pylon - .022), lw * .62, .020); m.beam(cl, (xl, y0 - lw * .3, pylon - .002), (xl + k, y1 + lw * .3, pylon - .002), lw * .62, .004); m.box(cl, xl - lw * .1, y0, pylon - .010, lw * 1.05, lw * .7, .014)
        m.beam(cd, (xl, y0, (zt + pylon) / 2), (xl + k, y1, (zt + pylon) / 2), lw * .4, .014)
    if stairs:
        sx = xr + lw * .5 + .020; n = 6; dz = (zt - d - Z) / n
        for i in range(n): a, b = (sx - .014, sx + .020) if i % 2 else (sx + .020, sx - .014); m.beam('rod', (a, y0, Z + .01 + i * dz), (b, y0, Z + .01 + (i + 1) * dz), .018, .010); m.box(cd, b, y0, Z + .01 + (i + 1) * dz, .018, .024, .008)
        for q in (-.018, .024): m.box('rod', sx + q, y0 + .012, Z, .008, .008, zt - d - Z)
    if lamp: q, f = lamp; px, py = F[q]; lampat(m, px, py - lw * .5 - .016, Z + (zt - Z) * f)
# ---------- 集装箱 ----------
KEEP = []
def can(m, x, y, z, k, along=0, L=.12, W=.05, H=.05, tag=None, r=None):
    """一只集装箱。along=0 长边东西向（朝镜头的是长侧板），1 长边南北向（朝镜头的是箱门）"""
    w, d = (L, W) if not along else (W, L); m.box(k, x, y, z, w, d, H)
    y0 = y - d / 2; kd, kl = k + 'd', k + 'l'
    if not along:
        n = round(w / .0205)
        for i in range(n): m.box(kd, x - w / 2 + .008 + (w - .016) * (i + .5) / n, y0 - .0005, z + .006, .0085, .004, H - .014)
    else:
        m.box(kd, x, y0 - .0005, z + .005, .005, .004, H - .012); [m.box(kd, x + s * w * .27, y0 - .0005, z + .007, .006, .004, H - .018) for s in (-1, 1)]
    for s in (-1, 1): m.box(kl if s > 0 else k, x + s * (w / 2 - .003), y0 - .001, z, .007, .005, H)
    m.box(kl, x, y0 + .001, z + H - .007, w + .001, .006, .0078); m.box(k, x, y0 - .001, z, w, .005, .006)
    for i in range(1, round(d / .05) if along else round(w / .04)): m.box(kd, *((x, y0 + d * i / round(d / .05)) if along else (x - w / 2 + w * i / round(w / .04), y)), z + H - .003, *((w - .012, .006) if along else (.006, d - .012)), .0036)          # 箱顶的横筋
    if tag == 1: graffiti(m, x - w * .46, w * .92, y0 - .0052, z, H)
    if tag == 2:                                                                                                                                # 浅绿箱上的黑色潦草线
        x0, W_ = x - w * .40, w * .80; q = [(.0, .20), (.08, .55), (.20, .25), (.32, .60), (.46, .22), (.58, .58), (.72, .28), (.86, .52), (1.0, .24)]
        for (a, b), (c, e) in zip(q, q[1:]): X, Y = x0 + a * W_, x0 + c * W_; face(m, 'tagk', [(X, y0 - .0052, z + H * b), (Y, y0 - .0052, z + H * e), (Y, y0 - .0052, z + H * (e + .13)), (X, y0 - .0052, z + H * (b + .13))])
    if tag == 3: face(m, 'tag', [(x + w * .16, y0 - .0052, z + H * .50), (x + w * .38, y0 - .0052, z + H * .50), (x + w * .38, y0 - .0052, z + H * .76), (x + w * .16, y0 - .0052, z + H * .76)])                       # 货主的牌子
    if z <= Z + .001: KEEP.append((x - w / 2, x + w / 2, y - d / 2, y + d / 2))
def yard(m):
    big = dict(L=.152, W=.062, H=.062); hx, hy = -.050, -.440                          # 最显眼的一组：锈红两层，右前方一只浅绿的
    can(m, hx, hy, Z, 'red', **big); can(m, hx + .003, hy, Z + .062, 'red', tag=1, **big); can(m, hx + .144, hy - .045, Z, 'grn', tag=2, **big); lampat(m, hx + .150, hy - .072, Z + .070, .040)
    r = random.Random(41)
    def block(xs, ys, hs, ks, along=0):
        """一垛：xs、ys 是格点，hs 是每格摞几层（先走 x 再走 y），ks 是这一垛的主色"""
        i = 0
        for y in ys:
            for x in xs:
                for q in range(hs[i % len(hs)]): can(m, x + r.uniform(-.004, .004), y, Z + .05 * q, r.choices(*zip(*ks))[0], along, tag=3 if not along and r.random() < .22 else None)
                i += 1
    P = .126; Q = .056
    R_, G_, U_ = (('old', 5), ('brn', 1), ('blu', 3), ('mos', 2)), (('mos', 5), ('blu', 4)), (('blu', 7), ('mos', 2), ('old', 2), ('org', 1))          # 锈红别太多，不然和吊车糊成一片
    E_ = [.290, .290 + P, .575, .575 + P]                                          # 东边货场：两列一组，中间留走道
    block(E_[:3], [-.270, -.270 + Q], [1, 2, 3, 2, 3, 2], R_)                             # 南排锈红
    block(E_, [-.100, -.100 + Q], [2, 3, 1, 2, 0, 2, 3, 1], U_)                            # 中排灰蓝
    block(E_, [.070, .070 + Q], [1, 2, 2, 1, 2, 1, 3, 2], R_)                              # 后排
    block(E_[:3], [.240], [1, 1, 2], G_)
    block([.445, .445 + P], [.405, .405 + Q], [1, 2, 2, 2], G_)                              # 第四座吊车底下
    block([.690 + Q * i for i in range(3)], [.260, .395], [2, 1, 2, 2, 2, 1], U_, 1)            # 东北角，长边南北向
    block([-.62, -.62 + P], [.17, .17 + Q], [2, 1, 2, 2], R_); block([-.62], [.03], [1], U_)    # 仓库门前
    block([-.665 + Q * i for i in range(2)], [-.13], [1, 2], G_, 1)
    block([-.84 + Q * i for i in range(3)], [-.495], [1, 2, 1], (('blu', 4), ('old', 3)), 1); can(m, -.64, -.52, Z, 'old'); can(m, -.64, -.52 + Q, Z, 'brn')
    block([-.125 + Q * i for i in range(3)], [.500], [2, 1, 1], G_, 1); can(m, -.36, .345, Z, 'old'); can(m, -.36, .345 - Q, Z, 'blu')    # 北边路口、仓库墙根
    can(m, .485, -.375, Z, 'org')
    for i, (x, y) in enumerate(((.335, -.40), (.350, -.385), (.342, -.392))): m.box('joist', x, y, Z + .012 * i, .10, .012 if i < 2 else .02, .012)          # 等着铺的钢梁
    KEEP.append((.26, .42, -.42, -.36))
    for i in range(3): m.box('plate', .63, -.375 + .004 * i, Z + .010 * i, .09, .07, .008)
# ---------- 仓库 ----------
def graffiti(m, x0, w, y, z, h):
    """锈红箱子上那一大片白涂鸦：官方图上就认不出是什么字，只有尖尖的上沿和几道露出锈红的缝"""
    f = lambda k, P, o: face(m, k, [(x0 + w * u, y - o, z + h * v) for u, v in P])
    f('tag', [(.03, .08), (.30, .12), (.50, .05), (.70, .10), (.86, .07), (.90, .80), (.80, .92), (.72, .74), (.63, .90), (.55, .72), (.47, .96), (.40, .76), (.33, .94), (.26, .72), (.18, .74), (.10, .95), (.03, .66)], 0)
    f('tag2', [(.42, .08), (.60, .08), (.60, .36), (.42, .42)], .0004); f('tag2', [(.70, .52), (.88, .50), (.89, .76), (.80, .86), (.71, .70)], .0004)
    for P in ([(.155, .10), (.185, .10), (.200, .52), (.165, .60)], [(.29, .42), (.36, .56), (.31, .74)], [(.385, .06), (.415, .06), (.405, .60), (.39, .66)], [(.52, .46), (.57, .52), (.53, .68)], [(.615, .06), (.645, .06), (.655, .50), (.635, .76)], [(.76, .10), (.785, .10), (.785, .42), (.75, .50)]): f('redd', P, .0008)

def shed(m, x0, x1, y0, y1, h, doors=(), panes=(), tags=(), light=None, across=False):
    """灰蓝铁皮房：立面竖条，平顶略往北斜，檐口一道亮边；across 屋顶的接缝东西向（南北长的那种）"""
    KEEP.append((x0, x1, y0 - .01, y1)); m.box('wall', (x0 + x1) / 2, (y0 + y1) / 2, Z - .01, x1 - x0, y1 - y0, h + .01); n = round((x1 - x0) / .025); g = (x1 - x0) / n
    for i in range(n): m.box('walld', x0 + g * (i + .5), y0 - .001, Z, g * .42, .006, h - .008)
    m.box('walld', (x0 + x1) / 2, y0 - .002, Z, x1 - x0, .008, .010)
    X0_, X1_, Y0_, Y1_ = x0 - .010, x1 + .010, y0 - .012, y1 + .008; r = random.Random(int((x0 + y0 * 3) * 997)); L = Y1_ - Y0_ if across else X1_ - X0_; n = max(3, round(L / .040)); drop = .012; T = lambda y: Z + h + .014 - drop * (y - Y0_) / (Y1_ - Y0_)
    tilt(m, 'roof', X0_, X1_, Y0_, Y1_, Z + h, Z + h + .014, drop); m.box('roof2', (x0 + x1) / 2, y0 - .009, Z + h + .002, x1 - x0 + .022, .009, .015)
    def sheet(k, a, b, c, d, up): m.add(k, [(a, c, T(c) + up), (b, c, T(c) + up), (b, d, T(d) + up), (a, d, T(d) + up)], [(0, 1, 2, 3)])
    for i in range(n):                                                                       # 一张张铁皮：新旧不一，换过几张
        a, b = L * i / n, L * (i + 1) / n; k = r.choices((None, 'roof2', 'wall', 'patch'), (6, 2, 2, 1.4))[0]; lo, hi = sorted((r.random(), r.random())); lo, hi = (0, 1) if r.random() < .5 else (lo * .5, .5 + hi * .5)
        if across: k and sheet(k, X0_ + (X1_ - X0_) * lo, X0_ + (X1_ - X0_) * hi, Y0_ + a, Y0_ + b, .0010); i and sheet('walld', X0_, X1_, Y0_ + a - .0025, Y0_ + a + .0025, .0018)
        else: k and sheet(k, X0_ + a, X0_ + b, Y0_ + .008 + (Y1_ - Y0_ - .008) * lo, Y0_ + .008 + (Y1_ - Y0_ - .008) * hi, .0010); i and sheet('walld', X0_ + a - .0025, X0_ + a + .0025, Y0_ + .008, Y1_, .0018)
    for X, w, q in doors: m.box('walll', X, y0 - .004, Z, w + .022, .010, h * q + .012); m.box('door', X, y0 - .007, Z, w, .010, h * q); m.box('walll', X, y0 - .012, Z + h * q + .004, w + .030, .022, .008)
    for X, w in panes: m.box('pane', X, y0 - .004, Z + h * .34, w, .008, h * .42)
    for X, w, k in tags:                                                                     # 刷在铁皮上的一大块浅蓝，上面黑的白的两团涂鸦
        m.box('pane', X, y0 - .004, Z + h * .12, w, .009, h * .66); Y = y0 - .0092
        for kk, cx, q, lo, hi in (('tagk', .66, .30, .16, .74), ('tag', .67, .19, .28, .64), ('tagk', .22, .10, .22, .56), ('tag', .36, .07, .34, .66)): Y -= .0004; px = X - w / 2 + w * cx; face(m, kk, [(px + w * q * math.cos(a) * u, Y, Z + h * ((lo + hi) / 2 + (hi - lo) / 2 * math.sin(a) * u)) for a, u in ((.2, 1), (.9, .8), (1.6, 1.05), (2.4, .85), (3.2, 1), (4.0, .9), (4.9, .95), (5.6, .8))])
    if light: lampat(m, light, y0 - .022, Z + h * .86, .026)
def sheds(m):
    shed(m, -.95, -.66, .37, .55, .125, doors=((-.735, .050, .66),), panes=((-.905, .05),), tags=((-.815, .085, 'tag'),))
    shed(m, -.655, -.40, .41, .55, .105, doors=((-.50, .060, .70),), light=-.50)
    shed(m, -.395, -.17, .43, .55, .092, doors=((-.30, .045, .70),), tags=((-.225, .07, 'tag'),))
    shed(m, -.95, -.81, .07, .30, .090, across=True); shed(m, -.957, -.803, -.15, .06, .112, across=True); shed(m, -.95, -.81, -.36, -.16, .098, doors=((-.850, .044, .66),), tags=((-.908, .06, 'tag'),), across=True)          # 西边那一长条，南北向，屋顶高低三段
    for x, y, h in ((-.90, -.25, .110), (-.90, -.05, .124), (-.90, .20, .102)): m.box('walld', x, y, Z + h, .036, .030, .014); m.box('roof2', x, y, Z + h + .014, .042, .036, .004)          # 屋顶的风口
    r = random.Random(77)                                                     # 墙根的碎石板和几根斜插的木条
    for i in range(9): x, y, q = -.735 + r.uniform(-.045, .045), -.05 + r.uniform(-.06, .06), r.uniform(.016, .030); slab(m, 'slab2' if i % 2 else 'mud', [(x + q * math.cos(a + i), y + q * .8 * math.sin(a + i)) for a in (0, 1.3, 2.6, 4.2)], Z + .012 + .003 * i % .02, [r.uniform(-.004, .012) for _ in range(4)])
    m.beam('wood', (-.745, -.06, Z + .01), (-.715, -.04, Z + .055), .010, .008); m.beam('wood', (-.72, -.02, Z + .01), (-.765, -.03, Z + .05), .010, .008)

def build(m):
    KEEP.clear(); deck(m); sheds(m); yard(m)
    crane(m, -.49, -.335, .50, .42, .11, .11, .125, .044, trolley=-.43, load=.290, hang='blu', lamp=(1, .60), stairs=True)
    crane(m, -.14, -.05, .375, .36, .14, .13, .115, .038, pylon=.54, trolley=-.38, load=.25, lamp=(1, .70), house=1)
    crane(m, .18, .21, .365, .34, .13, .13, .110, .035, pylon=.52, trolley=.15, load=.23, house=1, c='far')
    crane(m, .50, .445, .355, .34, .12, .12, .105, .033, trolley=.42, lamp=(1, .70), c='far')
    stones(m); grass(m, KEEP)

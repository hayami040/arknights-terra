"""湖边的镇子和车站：照官方图 Avg_bg_45_g8（街）和 Avg_bg_45_g6（湖滨路）搭。一条宽街斜着穿过镇子；街两边和外围是宽檐雪顶的木楼，中间到东北是方盒子砖石楼；东北一栋三段的高楼是远处最好认的东西；南沿一条弯的石板路立着一排铁灯柱；西南角小车站停着暗红的客车。"""
from citykit import *
MAT = {'snow': ('#c3ccd8', .9, 0), 'snowd': ('#8f9fbd', .9, 0), 'snowb': ('#aebbd1', .9, 0), 'street': ('#484d5e', .85, 0), 'streetd': ('#383d4d', .8, 0), 'wet': ('#7f95b8', .35, 0), 'pave': ('#545967', .85, 0),
       'wood': ('#3a2a22', .85, 0), 'woodl': ('#4e362a', .85, 0), 'red': ('#753b23', .8, 0), 'redl': ('#8f4c2c', .8, 0), 'eave': ('#241d1b', .9, 0), 'awn': ('#2d3038', .8, 0), 'bloom': ('#a8452f', .8, .08),
       'st': ('#5a6072', .8, 0), 'stl': ('#747b8f', .8, 0), 'st2': ('#6f7484', .8, 0), 'st2l': ('#8b91a3', .8, 0), 'brick': ('#6a4538', .85, 0), 'brickl': ('#8a6150', .85, 0), 'pale': ('#83838a', .85, 0), 'palel': ('#a09d9c', .85, 0), 'rim': ('#99a0b0', .8, 0),
       'tow': ('#666c80', .75, 0), 'towl': ('#8b91a5', .75, 0), 'glass': ('#7da0cc', .3, .10), 'glassl': ('#a9c4e4', .3, .10), 'win': ('#262c3a', .5, 0), 'winl': ('#8097b8', .35, 0), 'glow': ('#ffc070', .7, 1.3),
       'iron': ('#2a2c33', .7, 0), 'lamp': ('#e9d9b4', .6, .5), 'car': ('#45211f', .7, 0), 'carl': ('#582a26', .7, 0), 'rail': ('#2e2b2c', .8, 0), 'tie': ('#4a4442', .9, 0), 'twig': ('#5b5a66', .9, 0), 'frost': ('#d5deea', .9, .06)}
# 脚下的地势（千分之一，行从南到北、列从西到东，-1.1 到 1.1，格距 .1），由 _tmp_hubian/table.py 量出来：房子和街都顺着它走。地形改了要重量
GT = [[105,82,71,71,77,55,19,7,7,18,28,53,71,84,107,117,142,177,213,264,316,374,442], [146,121,117,121,114,74,20,-2,-10,-13,-10,6,18,29,50,57,77,124,189,259,317,378,446], [224,186,169,143,94,40,-7,-22,-26,-25,-21,-16,-13,-10,-2,1,6,44,121,222,304,387,455], [288,235,174,99,33,-2,-20,-22,-23,-20,-13,-6,-2,2,11,10,2,4,41,142,253,372,434], [287,197,99,20,-8,-13,-14,-14,-17,-15,-7,2,10,18,30,34,34,24,8,34,125,265,357], [233,107,25,-7,-4,-4,-9,-11,-16,-13,-4,5,13,22,30,38,50,55,38,9,31,143,265], [174,46,1,3,9,5,-5,-12,-18,-13,-5,2,11,20,27,36,54,70,74,43,11,69,208], [116,15,10,20,16,8,-3,-13,-18,-14,-7,0,7,13,21,33,50,70,89,82,40,39,162], [73,8,23,26,15,4,-5,-11,-16,-15,-9,-3,-1,3,14,26,41,60,84,93,61,25,111], [41,15,30,24,9,-1,-7,-10,-17,-20,-17,-16,-14,-7,4,15,32,54,76,91,73,21,60], [23,20,30,17,2,-5,-10,-14,-22,-28,-27,-27,-23,-16,-6,6,25,47,67,81,72,26,35], [13,21,28,15,1,-7,-15,-18,-26,-35,-39,-35,-28,-22,-15,-4,14,37,56,68,65,30,25], [6,17,25,16,3,-8,-18,-22,-29,-40,-47,-43,-36,-30,-22,-12,4,24,43,57,59,32,25], [3,11,20,13,2,-9,-19,-25,-30,-39,-48,-48,-43,-37,-27,-17,-2,12,26,43,47,28,35], [5,0,7,4,-4,-12,-20,-26,-29,-35,-42,-46,-44,-38,-28,-21,-13,-5,5,19,24,20,53], [21,-4,-2,-2,-9,-18,-27,-31,-30,-32,-36,-40,-40,-37,-31,-26,-23,-19,-10,2,8,17,67], [54,5,-7,-11,-20,-27,-33,-37,-35,-33,-34,-37,-38,-39,-37,-32,-30,-28,-22,-12,-3,20,77], [94,25,-8,-24,-32,-35,-37,-40,-39,-35,-35,-38,-40,-43,-42,-39,-37,-36,-31,-24,-14,23,78], [117,46,-4,-32,-38,-38,-39,-40,-41,-41,-41,-41,-42,-44,-46,-47,-46,-43,-37,-33,-21,18,57], [120,65,12,-26,-42,-45,-43,-42,-45,-48,-49,-48,-47,-48,-50,-52,-52,-49,-46,-41,-25,4,26], [98,58,17,-20,-44,-52,-51,-50,-50,-54,-55,-53,-52,-54,-55,-54,-52,-52,-52,-46,-32,-13,0], [54,18,-9,-32,-51,-61,-67,-66,-63,-61,-61,-60,-59,-60,-58,-53,-51,-49,-51,-48,-45,-38,-24], [-6,-37,-58,-64,-73,-83,-93,-97,-93,-85,-81,-79,-75,-71,-57,-44,-45,-44,-51,-57,-60,-59,-46]]
def G(x, y):
    a, b = (min(max(v, -1.1), 1.0999) for v in (x, y)); a, b = (a + 1.1) / .1, (b + 1.1) / .1; i, j = min(int(a), 21), min(int(b), 21); a, b = a - i, b - j; return ((GT[j][i] * (1 - a) + GT[j][i + 1] * a) * (1 - b) + (GT[j + 1][i] * (1 - a) + GT[j + 1][i + 1] * a) * b) / 1000
A = math.radians(60)                                        # 宽街的方向；全镇的房子都顺着它或垂直于它
def smooth(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
CA, SA = math.cos(A), math.sin(A); O = (.02, .00)
def pq(p, q): return O[0] + p * CA - q * SA, O[1] + p * SA + q * CA
def ipq(x, y): x, y = x - O[0], y - O[1]; return x * CA + y * SA, -x * SA + y * CA

# ---------- 房子 ----------
def frame(x, y, a): c, s = math.cos(a), math.sin(a); return lambda X, Y, Z: (x + c * X - s * Y, y + s * X + c * Y, Z)
def body(m, x, y, z, w, d, h, a, k, kl):
    """方盒子：朝西南的一面暗、朝东南的一面亮一档，两面分得开"""
    T = frame(x, y, a); W, D = w / 2, d / 2; V = [T(i * W, j * D, zz) for zz in (z - .10, z + h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for f, (nx, ny) in (((0, 1, 5, 4), (math.sin(a), -math.cos(a))), ((1, 2, 6, 5), (math.cos(a), math.sin(a))), ((2, 3, 7, 6), (-math.sin(a), math.cos(a))), ((3, 0, 4, 7), (-math.cos(a), -math.sin(a)))): m.add(kl if nx > 0 else k, [V[i] for i in f], [(0, 1, 2, 3)])
    m.add(k, V[4:], [(0, 1, 2, 3)])
def faces(x, y, w, d, a):
    """看得见的两面墙：外法线、墙宽、到中心的距离"""
    for i in range(4):
        b = a + i * math.pi / 2; n = (math.sin(b), -math.cos(b))
        if n[1] < -.15: yield n, (w, d)[i % 2], (d, w)[i % 2] / 2
def pane(m, k, x, y, n, D, s, z, w, h, o=.0015):
    """贴在墙上的一块：s 是沿墙的位置"""
    t = (-n[1], n[0]); X, Y = x + n[0] * (D + o), y + n[1] * (D + o); m.add(k, [(X + t[0] * (s + i * w / 2), Y + t[1] * (s + i * w / 2), z + j * h) for i, j in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(0, 1, 2, 3)])
def windows(m, r, x, y, z, w, d, h, a, fl=.044, sp=.034, ww=.019, wh=.024, lit=.03, first=0, sky=.12):
    """一层层整齐的方窗"""
    for n, W, D in faces(x, y, w, d, a):
        c = max(2, round((W - .012) / sp)); L = max(1, round((h - .006) / fl))
        for j in range(first, L):
            for i in range(c): pane(m, 'glow' if r.random() < lit else 'winl' if r.random() < sky else 'win', x, y, n, D, (i - (c - 1) / 2) * (W - .012) / c, z + (j + .28) * h / L, ww, wh)
def flat(m, r, x, y, w, d, h, a, k='st', kl='stl', hut=True, lit=.03, **o):
    """平顶砖石楼：底层深一条，墙头一圈石檐，顶上积雪，压一间小机房或一对烟囱"""
    z = G(x, y); body(m, x, y, z, w, d, h, a, k, kl); m.box('rim', x, y, z + h - .004, w + .014, d + .014, .012, a); m.box('snow', x, y, z + h + .006, w - .004, d - .004, .006, a); windows(m, r, x, y, z + .036, w, d, h - .040, a, lit=lit, **o)
    for n, W, D in faces(x, y, w, d, a): pane(m, 'win', x, y, n, D, 0, z + .004, W * .82, .024, .002); pane(m, 'rim', x, y, n, D, 0, z + .032, W, .006, .003)
    T = frame(x, y, a)
    if hut:                                                   # 小机房：大小、位置每栋不同，有的只是一道天窗
        i = int(abs(x * 977 + y * 613)) % 4; q, e, u, v, t = ((.24, .30, .40, .36, .026), (-.26, .26, .30, .34, .034), (.0, .22, .62, .22, .014), (.27, -.05, .26, .60, .022))[i]; X, Y, _ = T(w * q, d * e, 0); m.box(kl, X, Y, z + h, w * u, d * v, t, a); m.box('snow', X, Y, z + h + t, w * u + .003, d * v + .003, .006, a)
    else:
        for s in (-.5, .5): X, Y, _ = T(-w * .28 + s * .034, d * .22, 0); m.box('brick', X, Y, z + h, .018, .018, .040, a); m.box('snow', X, Y, z + h + .040, .018, .018, .004, a)
def hip(m, x, y, z, w, d, h, a, k='snow', ridge=None, ov=.018):
    """四坡雪顶，檐口压一条暗边"""
    T = frame(x, y, a); W, D = w / 2 + ov, d / 2 + ov; R = max(0, W - D) if ridge is None else ridge
    for kk, dz, q in (('eave', 0, 1.), (k, .010, .97)): m.add(kk, [T(-W * q, -D * q, z - .006 + dz * .2), T(W * q, -D * q, z - .006 + dz * .2), T(W * q, D * q, z - .006 + dz * .2), T(-W * q, D * q, z - .006 + dz * .2), T(-W * q, -D * q, z + dz), T(W * q, -D * q, z + dz), T(W * q, D * q, z + dz), T(-W * q, D * q, z + dz), T(-R, 0, z + h + dz), T(R, 0, z + h + dz)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 9), (6, 7, 8, 9), (7, 4, 8), (3, 2, 1, 0)])
def gable(m, x, y, z, w, d, h, a, k='wood', kl='red', pitch=.36, ov=.020, top='snow'):
    """宽檐坡顶楼：屋脊沿 w；檐口伸出去，厚雪压在暗檐上"""
    body(m, x, y, z, w, d, h, a, k, kl); T = frame(x, y, a); W, D, rh = w / 2, d / 2, d * pitch; e = z + h
    for s in (-1, 1): n = (math.cos(a) * s, math.sin(a) * s); m.add(kl if n[0] > 0 else k, [T(s * W, -D, e), T(s * W, D, e), T(s * W, 0, e + rh)], [(0, 1, 2)])
    sl = rh / D; W, D = W + ov, D + ov; lo = e - ov * sl
    for kk, dz, q, t in (('eave', .002, 1., .012), (top, .015, .975, .012)):
        V = [T(-W * q, -D * q, lo + dz), T(W * q, -D * q, lo + dz), T(W * q, D * q, lo + dz), T(-W * q, D * q, lo + dz), T(-W * q, 0, e + rh + dz), T(W * q, 0, e + rh + dz)] + [T(-W * q, -D * q, lo + dz - t), T(W * q, -D * q, lo + dz - t), T(W * q, D * q, lo + dz - t), T(-W * q, D * q, lo + dz - t), T(-W * q, 0, e + rh + dz - t), T(W * q, 0, e + rh + dz - t)]
        for i, fs in enumerate(([(0, 1, 5, 4), (6, 7, 1, 0)], [(2, 3, 4, 5), (8, 9, 3, 2)], [(7, 11, 5, 1), (11, 8, 2, 5), (10, 6, 0, 4), (9, 10, 4, 3)])): m.add('snowb' if kk == 'snow' and i == (0 if math.cos(a) * .77 - math.sin(a) * .28 > 0 else 1) else kk, V[:], fs)          # 背着太阳的那面坡偏蓝，两面分得开
def timber(m, r, x, y, w, d, h, a, fancy=False, lit=.05, red=False):
    """木楼：两三层，朝街一面有门脸；fancy 的有雨篷，篷顶压雪、摆一排橘红的花"""
    z = G(x, y); k, kl = r.choice((('red', 'wood'), ('woodl', 'wood'), ('red', 'woodl'), ('red', 'wood'), ('woodl', 'red')) if math.cos(a) > .3 and math.sin(a) > .3 else (('wood', 'red'), ('eave', 'red'), ('wood', 'woodl'))) if not red else ('redl', 'red'); gable(m, x, y, z, w, d, h, a, k, kl, r.uniform(.30, .38), r.uniform(.018, .026)); L = max(1, round(h / .042))
    for n, W, D in faces(x, y, w, d, a):
        c = max(2, round(W / .036))
        for j in range(L):
            for i in range(c):
                if r.random() < .80: pane(m, 'glow' if r.random() < lit else 'win' if kl == 'red' or n[0] < 0 else 'winl' if r.random() < .3 else 'win', x, y, n, D, (i - (c - 1) / 2) * W / c, z + .010 + j * h / L, .017, .021)
        if L > 1: pane(m, 'redl' if n[0] > 0 else 'red', x, y, n, D, 0, z + h / L - .003, W, .007, .003)
        if fancy:
            t = (-n[1], n[0]); b = [(x + n[0] * (D + o) + t[0] * s * W * .46, y + n[1] * (D + o) + t[1] * s * W * .46, zz) for s, o, zz in ((-1, .034, z + .030), (1, .034, z + .030), (1, 0, z + .044), (-1, 0, z + .044))]; m.add('awn', [(p, q, u - .006) for p, q, u in b] + b, [(0, 1, 5, 4), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)]); m.add('snow', [(p * .5 + b[3 - i][0] * .5 if i < 2 else p, q * .5 + b[3 - i][1] * .5 if i < 2 else q, (u + b[3 - i][2]) / 2 + .005 if i < 2 else u + .005) for i, (p, q, u) in enumerate(b)], [(0, 1, 2, 3)])
            for i in range(max(2, round(W / .035))):
                if r.random() < .35: continue
                s = (i + .5) / max(2, round(W / .035)) - .5; m.box('bloom', x + n[0] * (D + .006) + t[0] * s * W * .86, y + n[1] * (D + .006) + t[1] * s * W * .86, z + .046, .020, .012, .011, math.atan2(t[1], t[0]))
    if r.random() < .45: T = frame(x, y, a); X, Y, _ = T(w * .24, d * .12, 0); m.box('brick', X, Y, z + h, .016, .016, d * .36 + .022, a); m.box('snow', X, Y, z + h + d * .36 + .022, .018, .018, .005, a)

def tower(m, r, x, y, a):
    """高楼：左边一片宽的，中间一条窄的最高，右肩低一截；楼前贴一块带玻璃的低段"""
    z = G(x, y); T = frame(x, y, a)
    for X, Y, w, d, h in ((-.050, .010, .090, .120, .505), (.022, .000, .060, .110, .600), (.078, .012, .056, .100, .400)):
        px, py, _ = T(X, Y, 0); body(m, px, py, z, w, d, h, a, 'tow', 'towl'); m.box('rim', px, py, z + h - .002, w + .010, d + .010, .010, a); m.box('snow', px, py, z + h + .007, w - .002, d - .002, .008, a)
        for n, W, D in faces(px, py, w, d, a):
            c = max(2, round(W / .030)); L = round(h / .046)
            for i in range(c): pane(m, 'win', px, py, n, D, (i - (c - 1) / 2) * W / c, z + .05, .010, h - .075, .0012)          # 一条条竖着的窗带
            for j in range(2, L): pane(m, 'tow' if n[0] < 0 else 'towl', px, py, n, D, 0, z + j * h / L, W, .016, .0022)
    for X, Y, w, d, h in ((-.020, -.092, .130, .070, .285), (.070, -.080, .060, .060, .225)):
        px, py, _ = T(X, Y, 0); body(m, px, py, z, w, d, h, a, 'glass', 'glassl'); m.box('snow', px, py, z + h, w + .004, d + .004, .008, a)
        for n, W, D in faces(px, py, w, d, a):
            for j in range(1, round(h / .030)): pane(m, 'towl', px, py, n, D, 0, z + j * .030, W, .008, .002)
def longhall(m, r, x, y, w, d, h, a):
    """左后方那栋长楼：一排排窄窗，顶上并排两座四坡雪顶"""
    z = G(x, y); body(m, x, y, z, w, d, h, a, 'st', 'stl'); m.box('rim', x, y, z + h - .003, w + .012, d + .012, .010, a); windows(m, r, x, y, z + .010, w, d, h - .014, a, .046, .026, .012, .026, .02); T = frame(x, y, a)
    for s in (-1, 1): X, Y, _ = T(s * w * .25, 0, 0); hip(m, X, Y, z + h + .006, w * .47, d, .068, a, ov=.010)
def mansard(m, r, x, y, w, d, h, a):
    """折坡顶的楼：陡的下半截开圆窗，上半截平，压雪"""
    z = G(x, y); body(m, x, y, z, w, d, h, a, 'brick', 'brickl'); m.box('rim', x, y, z + h, w + .014, d + .014, .009, a); m.box('snowd', x, y, z + h + .009, w + .004, d + .004, .044, a, .84); m.box('snow', x, y, z + h + .053, w * .86, d * .86, .010, a, .7); windows(m, r, x, y, z + .008, w, d, h - .012, a, lit=.04)
    for n, W, D in faces(x, y, w, d, a):
        for i in range(3): pane(m, 'win', x, y, n, D, (i - 1) * W * .28, z + h + .016, .020, .022, -.001)
def rowhouse(m, r, x, y, w, d, h, a):
    """浅色联排：缓坡雪顶，屋脊上成对的烟囱"""
    z = G(x, y); gable(m, x, y, z, w, d, h, a, 'pale', 'palel', .24, .012); windows(m, r, x, y, z + .008, w, d, h - .010, a, .046, .036, .018, .025, .04); T = frame(x, y, a)
    for s in (-.30, .24):
        for q in (-.014, .014): X, Y, _ = T(s * w + q, d * .10, 0); m.box('brick', X, Y, z + h, .014, .014, d * .24 + .034, a)

# ---------- 地上的东西 ----------
def strip(m, k, P, w, dz, seed=0, wob=.12, step=.035, fade=0):
    """沿折线铺一条路面，边参差不齐，顺着地势走；fade 是尾巴上收窄的步数，雪把路盖没了"""
    r = random.Random(seed); Q = []
    for (a, b), (c, d) in zip(P, P[1:]): n = max(1, round(math.hypot(c - a, d - b) / step)); Q += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
    Q.append(P[-1]); V = []
    for i, (x, y) in enumerate(Q): p, q = Q[max(i - 1, 0)], Q[min(i + 1, len(Q) - 1)]; dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l; f = min(1., (len(Q) - 1 - i + .4) / fade) if fade else 1.; V += [(x + nx * s, y + ny * s, G(x + nx * s, y + ny * s) + dz) for s in (w * f / 2 * r.uniform(1 - wob, 1 + wob), -w * f / 2 * r.uniform(1 - wob, 1 + wob))]
    B = [(x, y, z - .05) for x, y, z in V]; n = len(V); m.add(k, V + B, [(2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i) for i in range(len(Q) - 1)] + [(2 * i, 2 * i + 2, n + 2 * i + 2, n + 2 * i) for i in range(len(Q) - 1)] + [(2 * i + 3, 2 * i + 1, n + 2 * i + 1, n + 2 * i + 3) for i in range(len(Q) - 1)])
def offset(P, o):
    R = []
    for i, (x, y) in enumerate(P): p, q = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy); R.append((x - dy / l * o, y + dx / l * o))
    return R
def curve(P, k=6):
    o = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(k): t = j / k; o.append(tuple(.5 * (2 * b[z] + (c[z] - a[z]) * t + (2 * a[z] - 5 * b[z] + 4 * c[z] - d[z]) * t * t + (3 * b[z] - a[z] - 3 * c[z] + d[z]) * t ** 3) for z in (0, 1)))
    return o + [P[-1]]
def walk(P, sp, start=0.):
    """沿折线等距取点：x, y, 朝向"""
    t = start; acc = 0
    for (a, b), (c, d) in zip(P, P[1:]):
        l = math.hypot(c - a, d - b)
        while t <= acc + l: f = (t - acc) / l; yield a + (c - a) * f, b + (d - b) * f, math.atan2(d - b, c - a); t += sp
        acc += l
def frost(m, r, x, y, s):
    """挂霜的树：圆冠发白，枝子透出来一点暗"""
    z = G(x, y); m.box('twig', x, y, z - .02, .010, .010, s * .9 + .02)
    for i in range(5):
        a = i * 1.26 + r.random(); q = s * (.26 if i else 0); R = s * r.uniform(.30, .40); X, Y, Zc = x + math.cos(a) * q, y + math.sin(a) * q, z + s * (.95 + (.25 if i == 0 else r.uniform(-.1, .1)))
        m.prism('frost', poly(7, R, a, X, Y), Zc - R * .75, Zc, 1.12); m.prism('frost', poly(7, R * 1.12, a, X, Y), Zc, Zc + R * .8, .45)
    m.prism('twig', poly(6, s * .30, 0, x, y), z + s * .55, z + s * .72, 1.3)
def lamp(m, x, y, a):
    """铁灯柱：石墩、细柱、尖顶灯笼"""
    z = G(x, y); m.box('pave', x, y, z - .03, .030, .030, .054, a); m.box('snow', x, y, z + .024, .030, .030, .004, a); m.box('iron', x, y, z + .024, .0135, .0135, .080, a); m.box('iron', x, y, z + .044, .019, .019, .008, a); m.box('lamp', x, y, z + .104, .022, .022, .020, a, 1.3); m.box('iron', x, y, z + .124, .034, .034, .014, a, .25)

MAIN = curve([(-.43, -.66), (-.33, -.52), (-.18, -.30), (.02, .00), (.17, .27), (.27, .50), (.33, .70)])          # 斜穿全镇的宽街，从车站到东北
CROSS = curve([(-.60, .33), (-.44, .26), (-.24, .15), (.02, .00), (.28, -.16), (.50, -.31), (.68, -.47)])         # 横街，东南头通到湖滨路
PROM = curve([(-.16, -.80), (.04, -.86), (.27, -.84), (.50, -.74), (.70, -.57), (.80, -.37)])                     # 南沿的湖滨石板路
TRACK = curve([(-.305, -.95), (-.325, -.86), (-.40, -.77), (-.53, -.71), (-.68, -.67), (-.81, -.645)])            # 铁轨：南边 (-.30,-.92) 接主笔的线
def dist(P, x, y):
    b = 9.
    for (p, q), (s, t) in zip(P, P[1:]): dx, dy = s - p, t - q; f = max(0, min(1, ((x - p) * dx + (y - q) * dy) / (dx * dx + dy * dy))); b = min(b, math.hypot(x - p - f * dx, y - q - f * dy))
    return b

BOX = lambda x, y: ((x - .21) / .47) ** 2 + ((y - .30) / .42) ** 2 < 1                       # 中间到东北：方盒子砖石楼
def build(m):
    r = random.Random(451); done = []
    def free(x, y, R): return all(math.hypot(x - a, y - b) > R + c for a, b, c in done)
    # ---- 街：踩脏的湿雪加石板，路边堆着铲开的雪 ----
    strip(m, 'street', MAIN, .112, .012, 1, fade=7); strip(m, 'street', CROSS[13:], .068, .011, 2); strip(m, 'street', CROSS[:14][::-1], .068, .011, 2, fade=4); strip(m, 'pave', PROM, .078, .013, 3, .05); x, y = .02, .00; m.prism('street', [(a, b) for a, b in poly(11, .125, .2, x, y)], -.08, G(x, y) + .014)
    for o, k, w, i0, i1, s in ((.018, 'streetd', .012, 1, -9, 4), (-.022, 'streetd', .012, 1, -9, 5), (.034, 'snowd', .012, 2, 10, 6), (.030, 'snowd', .009, 14, 22, 8), (-.004, 'snowd', .010, 5, 13, 9), (-.036, 'snowd', .012, 12, 24, 10)): strip(m, k, offset(MAIN, o)[i0:i1], w, .0155, s, .6)
    for P, o in ((MAIN, .064), (MAIN, -.064), (CROSS, .043), (CROSS, -.043), (PROM, .050)):          # 铲到路边的雪：一段一段的矮雪埂，不是一粒一粒的
        L = [(x, y) for x, y, a in walk(offset(P, o), .022, .02) if dist(CROSS if P is MAIN else MAIN, x, y) > .075 and x > -.55 and y < .50]; i = 0
        while i < len(L) - 2:
            for (a, b), (c, d) in zip(L[i:i + r.randint(3, 8)], L[i + 1:]):
                if math.hypot(c - a, d - b) < .04: m.beam('snow', (a, b, G(a, b) - .02), (c, d, G(c, d) - .02), r.uniform(.013, .021), .032 + r.uniform(0, .010))
            i += r.randint(6, 11)
    ca, sa = math.cos(A), math.sin(A)
    for x, y, s, t in ((-.215, -.395, .062, .020), (.075, .020, .070, .026)): m.prism('wet', [(x + ca * math.cos(q) * s * w - sa * math.sin(q) * t * w, y + sa * math.cos(q) * s * w + ca * math.sin(q) * t * w) for q, w in ((0, 1.), (.7, .8), (1.5, 1.1), (2.4, .7), (3.1, 1.1), (3.9, .8), (4.7, 1.), (5.5, .9))], -.05, G(x, y) + .0175)          # 街面的积水，映一点天
    # ---- 几栋要紧的楼 ----
    tower(m, r, .505, .560, A - .35); done.append((.505, .545, .145)); longhall(m, r, -.185, .600, .290, .110, .185, A - math.pi / 2); done += [(-.25, .635, .075), (-.12, .565, .075)]; mansard(m, r, .150, .125, .135, .115, .165, A); done.append((.150, .125, .066)) if False else done.append((.235, .115, .0))
    # 街两边的方盒子楼：越往北越高，前面的不挡后面的
    for p, q, w, d, h, k, hut in ((.215, .155, .120, .125, .200, 'st', 1), (.375, .150, .135, .120, .245, 'st2', 0), (.545, .150, .140, .115, .225, 'st', 1), (.230, -.180, .130, .115, .190, 'st2', 1), (.395, -.170, .125, .120, .235, 'st', 0), (.700, -.165, .135, .115, .230, 'st2', 1), (.190, .310, .125, .110, .175, 'brick', 0), (.350, .300, .120, .115, .215, 'st', 1), (.150, -.335, .130, .115, .165, 'st', 0), (.300, -.325, .120, .110, .200, 'st2', 1), (.190, -.480, .125, .110, .165, 'st2', 0), (.355, -.480, .120, .115, .185, 'brick', 1), (.500, -.600, .115, .115, .170, 'st', 1)):
        x, y = pq(p, q)
        if not free(x, y, .055): continue
        flat(m, r, x, y, w, d, h * r.uniform(.94, 1.06), A, k, k + 'l', bool(hut), **({'sp': .052, 'ww': .034, 'fl': .052, 'wh': .032, 'lit': .0} if h in (.225, .200) else {})); done.append((x, y, .066))
    x, y = pq(.085, -.170); mansard(m, r, x, y, .125, .115, .150, A); done.append((x, y, .070))
    for p, q, w, d, h, t in ((.080, .165, .125, .090, .100, 0), (.055, .300, .150, .090, .095, 1), (.055, -.330, .140, .090, .095, 1)):
        x, y = pq(p, q)
        if free(x, y, .055): rowhouse(m, r, x, y, w, d, h, A + (math.pi / 2 if t else 0)); done.append((x, y, .070))
    # 街边带雨篷的木楼：最大的几栋，照官方图左边那栋
    for p, q, w, d, h, t in ((-.150, .150, .150, .105, .095, 0), (-.140, -.175, .145, .100, .080, 0), (-.340, .145, .150, .100, .090, 0), (-.350, -.180, .130, .095, .072, 0)): x, y = pq(p, q); timber(m, r, x, y, w, d, h, A + (math.pi / 2 if t else 0), True, .08); done.append((x, y, .076))
    # ---- 车站：坡顶站房、站台雨棚、两节暗红的客车 ----
    a = math.radians(-17); x, y = -.60, -.575; z = G(x, y); gable(m, x, y, z, .210, .085, .070, a, 'red', 'redl', .34, .020); windows(m, r, x, y, z + .006, .210, .085, .060, a, .06, .038, .018, .030, .12); done.append((x, y, .125)); T = frame(x, y, a); X, Y, _ = T(-.04, -.004, 0); m.box('red', X, Y, z + .07, .048, .098, .046, a); hip(m, X, Y, z + .114, .048, .098, .038, a, ridge=0, ov=.010)
    for k, Yo, zz, w, d, h in (('pave', -.066, -.06, .30, .030, .076), ('snow', -.068, .016, .295, .016, .004), ('eave', -.062, .052, .27, .036, .006), ('snow', -.060, .058, .266, .030, .008)): X, Y, _ = T(.01, Yo, 0); m.box(k, X, Y, z + zz, w, d, h, a)
    for i in range(6): X, Y, _ = T(-.12 + i * .052, -.070, 0); m.box('wood', X, Y, z + .01, .008, .008, .044, a)
    for i, (px, py, b) in enumerate(walk(TRACK, .036, .02)): m.box('tie', px, py, G(px, py) - .03, .012, .050, .037, b) if i % 7 != 4 else None
    for o in (-.013, .013): strip(m, 'rail', offset(TRACK, o), .008, .012, 7, .25)
    for px, py, b in list(walk(TRACK, .172, .335))[:2]:
        z = G(px, py) + .012; body(m, px, py, z + .012, .156, .048, .046, b, 'car', 'car'); m.box('carl', px, py, z + .055, .159, .051, .005, b); m.box('snow', px, py, z + .060, .154, .040, .009, b, .86); m.box('iron', px, py, z, .146, .036, .012, b)
        for n, W, D in faces(px, py, .156, .048, b):
            if W > .1:
                for i in range(6): pane(m, 'winl' if i % 3 else 'glow', px, py, n, D, (i - 2.5) * .024, z + .031, .015, .015)
                pane(m, 'carl', px, py, n, D, 0, z + .021, W, .005, .002)
    # ---- 成片的木楼：顺着两条街的方向一排排排开，越往外越疏 ----
    n = 0; ROW = (-.87, -.725, -.58, -.44, -.30, -.165, .145, .285, .43, .575, .72, .86)
    for ps in range(2):                                     # 第二遍用小一号的屋子补空
        for j, q in enumerate(ROW if ps == 0 else [q + .070 for q in ROW] + list(ROW)):
            p = -.98 + (j * 37 % 11) * .011
            while p < .98:
                big = r.random() < .22 and ps == 0; turn = not big and r.random() < (.34 if q > 0 else .24); w = r.uniform(.128, .150) if big else r.uniform(.078, .096) if turn else r.uniform(.088, .116); d = r.uniform(.088, .098) if big else r.uniform(.062, .078); w, d = w * (1 - .12 * ps), d * (1 - .10 * ps); cw = d if turn else w; x, y = pq(p + cw / 2, q + r.uniform(-.020, .020)); p += (cw + r.choice((.050, .058, .068, .120))) if ps == 0 else .03; R = math.hypot(x / .93, (y + .02) / .88); edge = R + .09 * math.sin(math.atan2(y, x) * 5 + 1) + .05 * math.sin(math.atan2(y, x) * 11)
                if edge > .97 or (edge > .76 and r.random() < (.45 if ps == 0 else .93)) or not free(x, y, .058 + .003 * ps) or dist(MAIN, x, y) < (.112 if q > 0 else .135) or dist(CROSS, x, y) < .086 or dist(PROM, x, y) < .100 or dist(TRACK, x, y) < .10 or (x < -.25 and y < -.66) or (dist(PROM, x, y) < .4 and y < -.80 + .55 * max(0, x - .2)): continue
                if ps and r.random() < .30: continue
                stone = BOX(x, y); done.append((x, y, .055 - .008 * ps)); n += 1
                if stone: flat(m, r, x, y, .110 - .02 * ps, .096 - .014 * ps, r.uniform(.11, .15) + .05 * smooth(0, .6, y), A, *r.choice((('st', 'stl'), ('st2', 'st2l'))), r.random() < .5)
                else: timber(m, r, x, y, w, d, (r.uniform(.080, .096) if big else r.uniform(.046, .078)) * (1 - .12 * ps), A + (math.pi / 2 if turn else 0) + r.uniform(-.05, .05) - .10 * smooth(.5, .9, math.hypot(x, y)) * (1 if x < 0 else -1), big and n % 2 == 0, .05, n % 5 == 2)
    # ---- 湖滨：灯柱在里侧，矮栏杆在外侧 ----
    for x, y, a in walk(offset(PROM, -.028), .160, .06): lamp(m, x, y, a)
    E = offset(PROM, -.045)
    for x, y, a in walk(E, .052, .02): m.box('iron', x, y, G(x, y) - .02, .008, .008, .044, a)
    for (a, b), (c, d) in zip(E, E[1:]): m.beam('iron', (a, b, G(a, b) + .018), (c, d, G(c, d) + .018), .005, .004)
    # ---- 挂霜的树 ----
    for x, y in ((-.085, .010), (.120, -.010), (-.245, -.225), (.075, .240), (-.02, -.75), (.20, -.735), (.40, -.665), (.585, -.565), (-.43, -.48), (-.27, -.67), (.36, .62), (-.33, .33), (.385, -.165), (-.90, -.40)): frost(m, r, x, y, r.uniform(.052, .066))
    # print('木楼和补的石楼', n, '全镇', len(done))

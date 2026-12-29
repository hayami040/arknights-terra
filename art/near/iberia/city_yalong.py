"""雅隆镇：断崖顶上的白房小镇。照官方图 references/near/iberia/Avg_bg_57_g13_ibtown_d.png 搭：
白房顺着坡一排排往上贴，左边一块露头的灰岩，坡顶一道暗色的破堡垒，坡下是小广场和高脚石盆；南面一整条粉灰断崖，崖下就是盐漠。头顶没有龙骨（那是盐风城）。
地形、房子、崖面都从 Z(x, y) 和 LIP(x) 这两个函数来：Z 是地面多高，LIP 是崖边在哪。"""
from citykit import *
MAT = {
    'w1': ('#dfd9d9', .8, 0), 'w2': ('#c9c3ba', .8, 0), 'w3': ('#aeb0b0', .85, 0), 'w4': ('#e9e4d8', .8, 0), 'foot': ('#7f8171', .9, 0), 'stain': ('#a5a49c', .9, 0),
    'top': ('#d6d0c6', .85, 0), 'top2': ('#bdb9b0', .85, 0), 'win': ('#39424a', .6, 0), 'door': ('#4a4744', .7, 0), 'glow': ('#ffc98a', .7, 1.3),
    'fort': ('#5d544e', .95, 0), 'fortd': ('#463f3b', .95, 0), 'fortl': ('#81756a', .95, 0), 'fort2': ('#544b46', .95, 0), 'hole': ('#26221f', 1, 0),
    'stone': ('#c6c2b8', .85, 0), 'slate': ('#5a6467', .7, 0), 'pane': ('#d3d8da', .5, 0), 'recess': ('#59605f', .9, 0),
    'cob': ('#5a646b', .92, 0), 'pool': ('#b9c6c8', .2, 0), 'cobl': ('#747b7e', .9, 0), 'basin': ('#3f4b4e', .6, 0), 'basinl': ('#5d6a6b', .5, 0),
    'cliff': ('#cfa192', .95, 0), 'cliffl': ('#e2c3b8', .95, 0), 'cliffd': ('#a77c6e', .95, 0), 'crack': ('#5f4841', 1, 0), 'brown': ('#8a5c3c', .95, 0), 'brownd': ('#6c4731', .95, 0),
    'rock': ('#8d8f8c', .95, 0), 'rockd': ('#6b6d69', .95, 0), 'rockl': ('#a9a8a1', .95, 0), 'scrub': ('#5c5e4a', 1, 0), 'lane': ('#85837c', .9, 0), 'laned': ('#6d6e6b', .9, 0), 'lane2': ('#979389', .9, 0), 'cobd': ('#4b555c', .92, 0), 'earth': ('#93887a', .95, 0), 'dry': ('#8a7c66', .95, 0), 'salt': ('#dfd9d9', .9, 0)}

# ── 噪声和小工具 ─────────────────────────────────
_h = random.Random(57); _T = [_h.random() for _ in range(4096)]
def _l(i, j, s): return _T[(i * 73 + j * 179 + s * 911) & 4095]
def vn(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (_l(i, j, s) * (1 - u) + _l(i + 1, j, s) * u) * (1 - v) + (_l(i, j + 1, s) * (1 - u) + _l(i + 1, j + 1, s) * u) * v
def fb(x, y, s=0): return vn(x, y, s) * .55 + vn(x * 2.1, y * 2.1, s + 1) * .3 + vn(x * 4.3, y * 4.3, s + 2) * .15
def lerp(P, t):
    if t <= P[0][0]: return P[0][1]
    for (a, p), (b, q) in zip(P, P[1:]):
        if t <= b: return p + (q - p) * (t - a) / (b - a)
    return P[-1][1]
def sm(x, a, b): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)

# ── 崖边：五块大岩，前后错开；每块再裂成宽窄不一的竖片 ─────
BLOCKS = [(-1.02, -.44, -.52), (-.80, -.57, -.60), (-.50, -.745, -.685), (-.10, -.60, -.63), (.27, -.71, -.775), (.66, -.56, -.60), (.90, -.44, -.36), (1.06, -.34, -.34)]        # 西头 x、这一块西端的 y、东端的 y
def edge(x):
    """大岩块的前沿"""
    for i in range(len(BLOCKS) - 1):
        a, y0, y1 = BLOCKS[i]; b = BLOCKS[i + 1][0]
        if x <= b or i == len(BLOCKS) - 2:
            t = max(0, min(1, (x - a) / (b - a))); y = y0 + (y1 - y0) * t
            if i < len(BLOCKS) - 2 and x > b - .028: k = (x - b + .028) / .028; y += (BLOCKS[i + 1][1] - y) * k
            return y
def _cols():
    r = random.Random(5); o, x = [], -1.06
    while x < 1.1:
        w = r.choice((.022, .032, .045, .06, .085, .12)) * r.uniform(.85, 1.15); o.append((x, w, r.uniform(0, .050), r.uniform(-.38, .38), r.uniform(-.022, .012), r.choice((.35, .55, .66, .78, .88, 2)), r.uniform(.014, .040), r.uniform(-.02, .03), r.random(), r.random() < .58)); x += w      # 起点、宽、凸出多少、正面偏多少、顶高差、断阶在多高、断阶凸多少、往外倾、颜色、右边那条缝深不深
    return o
COLS = _cols()
SKEW = lambda x, v: x + (.055 * math.sin(x * 3.7 + 1) + .02) * (1 - v)                 # 裂缝从上到下斜着走
def col(x):
    for c in COLS:
        if x < c[0] + c[1]: return c
    return COLS[-1]
def disp(x, v):
    """崖面比 edge 往外凸多少；v 是 0 崖脚到 1 崖顶"""
    X = SKEW(x, v); c = col(X); x0, w, d, tilt, dz, brk, bd, lean, _, deep = c; u = X - x0 - w / 2; s = d + tilt * u + (.055 + lean) * (1 - v) + (bd if v < brk + .10 * (vn(x * 30, 0, 9) - .5) else 0) + .018 * (vn(X * 40, v * 1.6, 5) - .5) + .016 * (vn(x * 22, v * 8, 7) - .5)
    if deep and w / 2 - u < .0075: s -= .030
    if w > .055 and abs(u - w * .16 * math.sin(x0 * 40)) < .0032 and v > .25 + .3 * vn(x0 * 30, 0, 3): s -= .012
    return s
LIP = lambda x: edge(x) - disp(x, 1)
CRACK = lambda x, v: (lambda X: (lambda c: c[9] and c[0] + c[1] - X < .0085)(col(X)))(SKEW(x, v))

# ── 地面高度 ─────────────────────────────────────
BOW = lambda x: .23 * x * x - .035 * math.sin(x * 4.2 + .8)                          # 等高线往南鼓出来，两头往北收
PROF = [(-.80, .160), (-.62, .172), (-.40, .212), (-.10, .290), (.15, .365), (.32, .420), (.42, .452), (.49, .525), (.58, .540), (.66, .47), (.76, .28), (.88, .04), (1.02, -.24), (1.15, -.45)]
DROP = [(.54, 0), (.70, .030), (.80, .080), (.89, .185), (.98, .33), (1.10, .62)]                                                      # 东西两头往下走多少：缓坡，慢慢埋进地里
PLAZA = (.055, -.315, .215)
KNOBS = [(-.560, .375, .155, .115, .235, 11), (.575, .165, .125, .080, .085, 12), (-.115, .075, .080, .050, .050, 13), (-.72, -.02, .085, .065, .06, 14), (.12, .545, .40, .13, .030, 15), (-.83, .20, .10, .11, .05, 16), (-.80, .50, .13, .11, .08, 17), (-.33, .56, .13, .08, .05, 21), (.80, .36, .15, .13, .08, 18), (.46, .74, .18, .11, .06, 19), (.86, -.12, .10, .12, .05, 20), (-.43, -.24, .065, .045, .045, 22)]       # 露头的岩石：x、y、半宽、半深、高、种子；最后一块垫在堡垒底下
def knob(x, y):
    o = 0
    for a, b, rx, ry, h, s in KNOBS:
        e = math.hypot((x - a) / rx, (y - b) / ry)
        if e > 1.25: continue
        e += .46 * (fb(x * 8, y * 8, s) - .5)
        if e < 1: g = 1 - abs(2 * fb(x * 14, y * 19, s + 3) - 1); k = sm(1 - e, 0, .46) * (.60 + .56 * g); q = k * 4 + 1.6 * vn(x * 7, y * 7, s + 6); f = q - math.floor(q); o += h * (k + (sm(f, .62, 1) - f) * .17 + .13 * (vn(x * 42, y * 42, s) - .5) * sm(1 - e, 0, .2))
    return o
def Z(x, y, rough=True):
    q = y - BOW(x); a = abs(x); k = 5 if x > 0 else 0; z = lerp(PROF, q); w = .16 * (fb(y * 2.6 + k, 0, 21) - .5); up_ = sm(a + w, .34 if x < 0 else .42, .90)
    if z > .17: z = .17 + (z - .17) * (1 - (.80 if x < 0 else .62) * up_)
    if rough and q > .42: z += (.17 * (fb(x * 4.6, 3.3, 61) - .46) - .02) * sm(q, .42, .54) * sm(abs(x - .10), .34, .46)
    if rough: a += w + .15 * (.5 - abs(2 * vn(y * 5.5 + k, x * 1.3, 23) - 1)) * sm(a, .62, .9)
    z -= lerp(DROP, a)
    if rough: z += .030 * (fb(x * 8, y * 8, 31) - .5) * (2 if q > .6 or a > .80 else .4) + knob(x, y)
    w = 1 - sm(math.hypot((x - PLAZA[0]) / 1.15, y - PLAZA[1]), .13, .20); return z + (PLAZA[2] - z) * w

def up(a, b, c, d):
    u, v = [c[i] - a[i] for i in (0, 1, 2)], [d[i] - b[i] for i in (0, 1, 2)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); L = math.sqrt(sum(q * q for q in n)) + 1e-12; return n[0] / L, n[1] / L, n[2] / L
def cliff(m):
    """南面断崖：一张竖着的岩面，顶边和地面共用一条线"""
    X = [-1.0 + i * .0058 for i in range(int(2.0 / .0058) + 1)]; K = 30; G = []
    for x in X: zt = max(-.30, Z(x, LIP(x) + .012) + col(x)[4]); G.append([(x, edge(x) - disp(x, k / K), -.34 + (zt + .34) * k / K) for k in range(K + 1)])
    for i in range(len(X) - 1):
        
        for k in range(K):
            q = [G[i][k], G[i + 1][k], G[i + 1][k + 1], G[i][k + 1]]; n = up(*q); x, y, z = q[0]; v = (k + .5) / K; c = col(SKEW(x + .003, v)); cr = CRACK(x + .003, v); e = fb(SKEW(x, v) * 34, z * 3.5, 41); b = .030 + .050 * (fb(x * 7, 0, 43) - .5) + .02 * (c[8] - .5)
            kk = 'crack' if cr and z < G[i][K][2] - .012 else ('brownd' if e < .42 else 'brown') if z < b else 'cliffl' if n[2] > .42 or n[0] > .50 or (e > .66 and c[8] > .30) or c[8] > .80 else 'cliffd' if n[0] < -.36 or e < .33 or c[8] < .24 else 'cliff'; m.add(kk, q, [(0, 1, 2, 3)])
def ground(m):
    """山体：从崖边一直铺到北坡，四面埋进地里"""
    n = 236; R = 150; X = [-1.0 + 2.0 * i / n for i in range(n + 1)]; N = 1.02; G = []
    for x in X:
        y0 = LIP(x); c = []
        for j in range(R + 1): t = j / R; y = y0 + (N - y0) * (t ** 1.12); z = Z(x, y); c.append((x, y, z + (col(x)[4] * (1 - j / 4) if j < 4 else 0)))
        G.append(c)
    for i in range(n):
        for j in range(R):
            q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]
            if max(p[2] for p in q) < -.36: continue
            nz = up(*q)[2]; x, y, z = q[0]; e = fb(x * 10, y * 10, 51); g = fb(x * 24, y * 24, 55); kn = knob(x, y); d = y - LIP(x); Q = y - BOW(x)
            if kn > .115 + .07 * (e - .5): k = 'rockd' if g < .52 else 'scrub' if g < .68 else 'rock'          # 山头是暗的
            elif kn > .012: k = ('rockl' if g > .46 else 'rock' if g > .36 else 'rockd') if nz < .66 else ('rockd' if g < .56 else 'scrub' if g < .66 else 'rock')
            elif d < .10 + .08 * (e - .5): k = 'cliffl' if e > .52 else 'cliff'
            elif Q < .47 and abs(x) < .80: k = 'laned' if e < .44 else 'lane'
            else: c = fb(y * 17 + .8 * e, x * 3.2, 63); k = ('rockl' if c > .60 else 'rock' if c > .34 else 'rockd') if nz < .70 else 'rock' if c < .40 else 'dry' if e > .50 else 'earth'
            m.add(k, q, [(0, 1, 2, 3)])
def stones(m, r):
    """崖脚的碎石：几堆，顶上落着白盐"""
    for cx, n in ((-.82, 5), (-.33, 9), (-.07, 7), (.20, 8), (.46, 5), (.71, 8), (-.55, 6)):
        for _ in range(n):
            x = cx + r.gauss(0, .055); q = r.choice((.013, .018, .026, .036)); y = LIP(x) - .070 - r.uniform(0, .06) - q * .5; k = r.choice(('brown', 'brownd', 'cliffd', 'cliff', 'cliff')); a = r.uniform(0, 1); h = q * r.uniform(.5, 1.1); P = [(x + q * r.uniform(.75, 1.2) * math.cos(a + i * 1.05), y + q * .8 * r.uniform(.75, 1.2) * math.sin(a + i * 1.05)) for i in range(6)]; m.prism(k, P, 0, h, .62); m.prism(k, [(x + (u - x) * 1.9, y + (v - y) * 1.9) for u, v in P], -.3, 0, 1 / 1.9, (x, y))

# ── 房子 ─────────────────────────────────────────
class Town:
    def __init__(s, m, r): s.m, s.r, s.g, s.n, s.v, s.lit = m, r, set(), 0, 0, []
    # 占位：一张 0.01 的格子
    def cells(s, x, y, w, d, a, e=0):
        ca, sa = math.cos(a), math.sin(a); W, D = w / 2 + e, d / 2 + e; nx, ny = max(2, int(2 * W / .008)), max(2, int(2 * D / .008))
        for i in range(nx + 1):
            for j in range(ny + 1): u, v = -W + 2 * W * i / nx, -D + 2 * D * j / ny; yield round((x + ca * u - sa * v) * 100), round((y + sa * u + ca * v) * 100)
    def free(s, x, y, w, d, a, e=-.007): return not any(c in s.g for c in s.cells(x, y, w, d, a, e))
    def take(s, x, y, w, d, a, e=-.003): s.g.update(s.cells(x, y, w, d, a, e))
    # 房子自己的坐标：u 朝东、v 朝北、原点在房子中心
    def at(s, x, y, a): s.o = (x, y, a, math.cos(a), math.sin(a))
    def P(s, u, v): x, y, a, ca, sa = s.o; return x + ca * u - sa * v, y + sa * u + ca * v
    def box(s, k, u, v, z, w, d, h, t=1.0): s.m.box(k, *s.P(u, v), z, w, d, h, s.o[2], t)
    def face(s, k, u, v, z, w, h, arch=False):
        """南墙上贴一块：窗、门、拱门。v 是墙面的位置"""
        v -= .0014; L = [(u - w / 2, z), (u + w / 2, z)]
        if arch: L += [(u + w / 2 * math.cos(t), z + h - w / 2 + w / 2 * math.sin(t)) for t in [math.pi * i / 6 for i in range(7)]]
        else: L += [(u + w / 2, z + h), (u - w / 2, z + h)]
        s.m.add(k, [(*s.P(a, v), b) for a, b in L], [tuple(range(len(L)))])
    def side(s, k, u, v, z, w, h):
        """西墙上贴一块"""
        u -= .0014; s.m.add(k, [(*s.P(u, v + w / 2), z), (*s.P(u, v - w / 2), z), (*s.P(u, v - w / 2), z + h), (*s.P(u, v + w / 2), z + h)], [(0, 1, 2, 3)])
    def body(s, k, u, v, z0, z1, w, d, par=True):
        """一个平顶方块：墙脚一道暗边，顶上一圈矮女儿墙"""
        s.box(k, u, v, z0, w, d, z1 - z0)
        if par:
            t, h = .009, (.010 if w > .095 else .0065); q = k if s.r.random() < .7 else 'w4'
            for a, b, c, e in ((0, -d / 2 + t / 2, w, t), (0, d / 2 - t / 2, w, t), (-w / 2 + t / 2, 0, t, d - 2 * t), (w / 2 - t / 2, 0, t, d - 2 * t)): s.box(q, u + a, v + b, z1, c, e, h)
            s.box('top' if s.r.random() < .65 else 'top2', u, v, z1, w - 2 * t, d - 2 * t, .002)
    def foot(s, u, v, z, w, d, h=.012): s.box('foot', u, v, z - .05, w + .003, d + .003, .05 + h)
    def windows(s, u, v, z, w, h, dens=.52):
        """南墙的窗，一层一排"""
        r = s.r; n = max(1, int(w / .027)); f = max(1, int((h + .012) / .046))
        for j in range(f):
            for i in range(n):
                if r.random() > dens: continue
                c = u + (i - (n - 1) / 2) * w / n + r.uniform(-.004, .004)
                if j == 0 and h > .045 and r.random() < .5: s.face('door', c, v, z + .004, r.choice((.013, .015)), .028)
                else: s.face('win', c, v, z + .016 + j * .044 + r.uniform(-.003, .003), r.choice((.0105, .0125)), r.choice((.012, .016, .019)))
    def vault(s, k, u, v, z, w, d, rise):
        """半圆拱顶，南头一道高出来的拱形山墙"""
        A = [math.pi * i / 9 for i in range(10)]; a = [(u + w / 2 * math.cos(t), z + rise * math.sin(t)) for t in A]; n = len(a); V = [(*s.P(p, v - d / 2), q) for p, q in a] + [(*s.P(p, v + d / 2), q) for p, q in a]
        s.m.add('top', V, [(i, n + i, n + i + 1, i + 1)[::-1] for i in range(n - 1)] + [tuple(range(n, 2 * n))[::-1]]); W, H = w / 2 + .004, rise + .009; b = [(u + W * math.cos(t), z + H * math.sin(t)) for t in A]; V = [(*s.P(p, v - d / 2 - .003), q) for p, q in b] + [(*s.P(p, v - d / 2 + .008), q) for p, q in b]; s.m.add(k, V, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + i + 1, i + 1)[::-1] for i in range(n - 1)] + [(0, n - 1, 2 * n - 1, n)])
    def stair(s, k, u0, u1, v, z0, z1, d=.017):
        """贴着南墙的外楼梯：一级级的实心台阶"""
        n = max(3, int(abs(z1 - z0) / .011))
        for i in range(n): t = (i + .5) / n; s.box(k, u0 + (u1 - u0) * t, v - d / 2, z0 - .03, abs(u1 - u0) / n + .0005, d, .03 + (z1 - z0) * (i + 1) / n)
    def tone(s, q): return s.r.choice(('w1', 'w1', 'w4', 'w2', 'w1') if q > .12 else ('w1', 'w2', 'w2', 'w3', 'w4', 'w1', 'w3'))
    def base(s, x, y, w, d, a): s.at(x, y, a); return min(Z(*s.P(i * w / 2, j * d / 2)) for i in (-1, 0, 1) for j in (-1, 0, 1))
    def house(s, x, y, w, d, h, a, kind=None):
        r = s.r; z = s.base(x, y, w, d, a); zt = min(Z(x, y) + h, z + h * 1.22 + .012); q = y - BOW(x); k = s.tone(q); kind = kind or r.choice(('flat',) * 5 + ('step',) * 4 + ('wing',) * 2); S = -d / 2; s.foot(0, 0, z, w, d); hh = zt - z; lo = zt
        if kind == 'flat' or w < .05: s.body(k, 0, 0, z - .04, zt, w, d); s.windows(0, S, z, w, hh); r.random() < .35 and s.box(s.tone(q), r.uniform(-.2, .2) * w, d * .12, zt, w * .38, d * .42, r.uniform(.020, .034))
        elif kind == 'step':                                          # 前低后高，低的那截是露台
            lo = z + max(.045, hh * r.uniform(.45, .62)); e = r.choice((-1, 1)); s.body(k, 0, 0, z - .04, lo, w, d); W, D = w * r.uniform(.58, .72), d * .62; U, V = e * (w - W) / 2, (d - D) / 2; s.body(s.tone(q) if r.random() < .3 else k, U, V, lo, zt, W, D); s.windows(0, S, z, w, lo - z); s.windows(U, V - D / 2, lo, W, zt - lo); r.random() < .30 and s.stair('w4', -e * w * .05, -e * w * .46, S, z, lo + .004)
        elif kind == 'wing':                                          # 一高一矮两截并排
            W = w * .5; e = r.choice((-1, 1)); lo = z + hh * .66; s.body(k, e * (w - W) / 2, 0, z - .04, zt, W, d); s.body(s.tone(q), -e * W / 2, .004, z - .04, lo, w - W, d - .008); s.windows(e * (w - W) / 2, S, z, W, hh); s.windows(-e * W / 2, S + .008, z, w - W, lo - z)
        elif kind == 'vault':                                         # 官方图右上：拱形山墙的高屋，旁边搭一截平顶
            W = min(.058, w * .60); e = r.choice((-1, 1)); U = e * (w - W) / 2; e1 = zt - .012; s.box(k, U, 0, z - .04, W, d, e1 - z + .04); s.vault(k, U, 0, e1, W, d, W * .46); lo = z + hh * .70; s.body(s.tone(q), -e * W / 2, .005, z - .04, lo, w - W, d - .010); s.face('win', U, S, e1 - .020, .013, .026, True); s.face('door', U, S, z + .004, .015, .030); s.windows(-e * W / 2, S + .010, z, w - W, lo - z)
        if hh > .07 and r.random() < .40 and kind in ('flat', 'step'): u = r.uniform(-.35, .35) * w; L = hh * r.uniform(.3, .5); s.box('stain', u, S, lo - L, .006, .0022, L)
        s.take(x, y, w, d, a); s.n += 1; s.lit.append((x, y, a, w, d, z, hh))
    def rows(s):
        """顺着等高线一排排排过去，下头的房子大而高，上头的小"""
        r = s.r; q = -.60; gap = 0
        while q < .405:
            big = 1 - sm(q, -.45, .30); D = .056 + .014 * big; x = -.94 + r.uniform(0, .05)
            while x < .92:
                w = r.choice((.050, .058, .066, .080, .102)) * (.88 + .18 * big); c = x + w / 2; y = q + BOW(c) + r.uniform(-.007, .007)
                if s.put(c, y, w, D * r.uniform(.90, 1.10), big): gap += 1; x += w + (r.uniform(.016, .026) if gap % 6 == 5 else .001)
                else: x += .010
            q += D + .014
        for _ in range(5200):                                         # 空当里再塞小的，挤紧
            q = r.uniform(-.62, .42); x = r.uniform(-.90, .90); s.put(x, q + BOW(x), r.choice((.046, .054, .064, .078)), r.uniform(.044, .060), 1 - sm(q, -.45, .30), .002)
    def put(s, c, y, w, d, big, e=-.007):
        r = s.r; a = max(-.33, min(.33, math.atan(BOW(c + .02) / .04 - BOW(c - .02) / .04))); h = min(w * 1.25 + .012, (.070 + .046 * big) * r.choice((.72, .85, 1, 1, 1.15, 1.35)))
        if not s.ok(c, y, w, d, a, e): return False
        s.house(c, y, w, d, h, a, 'vault' if s.n - s.v >= 10 and w > .060 else None); s.v = s.n if s.n - s.v >= 10 and w > .060 else s.v; return True
    def ok(s, x, y, w, d, a, e=-.007):
        z = Z(x, y); E = max(LIP(x - w / 2), LIP(x), LIP(x + w / 2))
        if y - d / 2 < E + .035 or z < .03 or knob(x, y) > .055 or knob(x, y - d * .4) > .075: return False
        if abs(x) > .77 and s.r.random() < (abs(x) - .77) * 6: return False
        if not s.free(x, y, w, d, a, e): return False
        s.at(x, y, a); q = [Z(*s.P(i * w / 2, j * d / 2)) for i in (-1, 1) for j in (-1, 1)]; return max(q) - min(q) < .078

SQ = [(-.090, -.395), (-.105, -.300), (-.060, -.215), (.050, -.190), (.165, -.205), (.205, -.290), (.200, -.385), (.140, -.440), (.130, -.570), (.056, -.578), (.042, -.594), (-.034, -.574), (-.040, -.440)]

# ── 标志物 ───────────────────────────────────────
def plaza(m, t):
    x, y, z = PLAZA; r = random.Random(8); m.prism('cob', SQ, z - .06, z + .004); t.take(x, y, .27, .20, 0); t.take(.050, -.515, .24, .15, 0)
    for _ in range(150):                                                                  # 石板地：深浅不一的小块，绕着石盆排
        R = r.uniform(.062, .17); b = r.uniform(0, 6.283); p, q = x + 1.15 * R * math.cos(b), y + R * math.sin(b)
        if inside((p, q), SQ) and inside((p + .012 * math.cos(b), q + .012 * math.sin(b)), SQ): m.box(r.choice(('cobl', 'cobd', 'cobd')), p, q, z, .013, r.uniform(.014, .030), .0052, b)
    m.prism('basinl', poly(16, .062, 0, x, y), z, z + .011); m.prism('basin', poly(16, .047, 0, x, y), z + .011, z + .021); m.prism('basin', poly(8, .017, 0, x, y), z + .02, z + .060, .78); m.prism('basin', poly(16, .020, 0, x, y), z + .054, z + .078, 2.35); m.prism('basinl', poly(16, .048, 0, x, y), z + .078, z + .085); m.prism('basin', poly(8, .013, 0, x, y), z + .085, z + .104, .75)
    m.add('pool', [(x + .038 * math.cos(i * .3927), y + .038 * math.sin(i * .3927), z + .0856) for i in range(16)], [tuple(range(16))])
def ruin(m, r, p, q, z0, H, t=.036, step=.026, jag=.010, k=None):
    """一道残墙：从 p 到 q，H 是 [(走到几成, 顶多高)]，墙头一截截参差"""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); a = math.atan2(q[1] - p[1], q[0] - p[0]); u = 0; ca, sa = math.cos(a), math.sin(a)
    while u < L - .003:
        w = min(L - u, step * r.choice((.45, .7, 1, 1.5))); w = L - u if L - u - w < .008 else w; c = u + w / 2; x, y = p[0] + ca * c, p[1] + sa * c; h = max(z0 + .012, lerp(H, c / L) + r.uniform(-jag, jag) - (jag * 2.2 if r.random() < .16 else 0)); T = t
        m.box(k or 'fort', x, y, z0 - .12, w + .0006, T, h - z0 + .12, a); m.box('fortl', x, y, h, w + .0006, T, .006, a); u += w
def tower(m, r, x, y, z0, w, h, jag, tops=(0, 0, 0, 0), t=.028):
    """方的断塔：四面墙高低不同，里头空。tops 是南、东、北、西四面墙比 h 低多少"""
    e = w / 2 - t / 2; d = w / 2
    for (p, q), c in zip((((x - d, y - e), (x + d, y - e)), ((x + e, y - e), (x + e, y + e)), ((x - d, y + e), (x + d, y + e)), ((x - e, y - e), (x - e, y + e))), tops): ruin(m, r, p, q, z0, [(0, h - c), (1, h - c)], t, .030, jag)
    m.box('hole', x, y, z0, w - .05, w - .05, h - z0 - .06)
def fort(m, r):
    """坡顶的破堡垒：剪影照官方图，西头斜着塌下来，左三分之一一座方塔，中间一个塌口，右边一座更高的双头塔，东头一根细残柱"""
    b = .53
    for p, q, h in (((-.262, .448), (-.238, .452), .05), ((-.318, .444), (-.286, .447), .035), ((.466, .572), (.500, .585), .06), ((.520, .60), (.545, .612), .035)): z = Z(*p); ruin(m, r, p, q, z - .02, [(0, z + h), (1, z + h * .7)], .030, .016, .006)      # 墙往两头接着倒下去的几截
    ruin(m, r, (-.225, .450), (-.095, .488), b, [(0, .560), (.3, .630), (.55, .700), (1, .728)]); ruin(m, r, (-.015, .492), (.040, .490), b, [(0, .735), (.6, .715), (1, .620)]); ruin(m, r, (.040, .488), (.105, .488), b, [(0, .575), (.5, .548), (1, .585)]); ruin(m, r, (.105, .490), (.165, .494), b, [(0, .655), (.5, .735), (1, .775)]); ruin(m, r, (.255, .505), (.425, .545), b, [(0, .765), (.3, .742), (.62, .736), (.9, .71), (1, .695)])
    tower(m, r, -.054, .500, b, .100, .812, .007, (0, .02, .045, .0)); tower(m, r, .210, .508, b, .118, .850, .010, (0, .03, .07, .0)); m.box('fort', .238, .474, .82, .056, .042, .090); m.box('fortl', .238, .474, .910, .056, .042, .006); m.box('fort', .251, .474, .91, .028, .038, .034); m.box('fortl', .251, .474, .944, .028, .038, .005)
    m.box('fort', .432, .556, b - .12, .034, .036, .39); m.box('fortl', .432, .556, b + .27, .034, .036, .006); m.box('fort2', .438, .556, b + .27, .018, .030, .035)
    ruin(m, r, (.425, .575), (.40, .695), b, [(0, .66), (.5, .60), (1, .63)]); ruin(m, r, (.39, .70), (.21, .700), b - .02, [(0, .63), (.6, .61), (1, .55)]); ruin(m, r, (-.02, .68), (-.20, .600), b - .04, [(0, .58), (.5, .61), (1, .55)]); ruin(m, r, (-.215, .585), (-.225, .465), b - .02, [(0, .56), (.6, .54), (1, .55)]); ruin(m, r, (.155, .53), (.155, .64), b, [(0, .62), (.4, .58), (1, .56)])
    for x, h in ((.292, .15), (.350, .13), (.402, .11)): m.box('fort2', x, .505 + (x - .25) * .23 - .022, b - .14, .020, .024, .14 + h, .22, .86)      # 南墙外的扶壁
    m.box('fort2', -.150, .452, b - .14, .020, .024, .25, .28, .86); m.box('fort2', -.106, .452, b - .14, .020, .022, .36, 0, .86); m.box('fort2', .262, .452, b - .14, .020, .022, .40, 0, .86)
    def hole(x, y, z, w, h): L = [(x - w / 2, z), (x + w / 2, z)] + [(x + w / 2 * math.cos(c), z + h - w / 2 + w / 2 * math.sin(c)) for c in [math.pi * i / 5 for i in range(6)]]; m.add('hole', [(a, y, c) for a, c in L], [tuple(range(8))])
    for x, y, z, w, h in ((-.056, .4500, .725, .016, .040), (.200, .4500, .765, .018, .044), (.222, .4500, .665, .014, .030), (-.040, .4500, .635, .013, .026)): hole(x, y, z, w, h)
    for x in (.322, .376): hole(x, .505 + (x - .25) * .23 - .022, .620, .015, .034)
    hole(-.128, .4585, .600, .015, .034)
    for _ in range(90):                                                                  # 墙面上补过的石块，深一块浅一块
        x = r.uniform(-.20, .42); y = .450 + max(0, x + .02) * .0 ; z = r.uniform(.56, .80); w = r.uniform(.010, .022); k = r.choice(('fortl', 'fort2', 'fort2')); a = x - .210; c = x + .054
        if abs(a) < .050: m.box(k, x, .4490, z, w, .003, .009)
        elif abs(c) < .042 and z < .77: m.box(k, x, .4500, z, w, .003, .009)
        elif x > .27 and z < .70: m.box(k, x, .505 + (x - .255) * .235 - .0185, z, w, .003, .009, .23)
    for _ in range(52):                                                                  # 院里院外的落石
        x, y = r.uniform(-.26, .46), r.choice((r.uniform(.54, .66), r.uniform(.41, .46), r.uniform(.42, .46))); s = r.uniform(.012, .028); m.box(r.choice(('fort', 'fort2', 'fortl', 'rock')), x, y, Z(x, y) - .02, s, s * .8, .02 + s * .7, r.uniform(0, .6))
def chapel(m, t):
    """礼拜堂：又高又窄，尖顶，长条尖拱窗，窗上蒙着白灰"""
    x, y = -.36, .10; a = -.05; w, d = .092, .170; t.at(x, y, a); z = min(Z(*t.P(i * .05, j * .11)) for i in (-1, 1) for j in (-1, 0, 1)); B = lambda k, u, v, z0, W, D, h, p=1.0: t.box(k, u, v, z0, W, D, h, p); g = z
    B('foot', 0, 0, g - .06, w + .010, d + .010, .078); B('stone', 0, .02, g - .05, w, d - .04, .05 + .235)
    e, W, D = g + .235, w / 2 + .007, (d - .04) / 2 + .005; V = [(*t.P(i * W, .02 + j * D), e) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(*t.P(0, .02 - D), e + .125), (*t.P(0, .02 + D), e + .125)]; m.add('slate', V, [(1, 2, 5, 4), (3, 0, 4, 5), (0, 3, 2, 1)]); m.add('stone', [V[0], V[1], V[4], V[2], V[3], V[5]], [(0, 1, 2), (3, 4, 5)])
    s = .062; v = -d / 2 + .012; top = g + .345; B('stone', 0, v, g - .05, s, s, .05 + .345)                                # 正面的细方塔，顶上一根陡尖
    for i in (-1, 1): B('stone', i * s / 2, v - s / 2, g - .05, .013, .013, .05 + .325)
    B('stone', 0, v, top - .004, s + .014, s + .014, .012); P = [t.P(i * (s / 2 + .004), v + j * (s / 2 + .004)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m.prism('slate', P, top + .008, .90, .05, t.P(0, v))
    def lancet(u, v, z, w, h):
        for k, p, o in (('recess', w, 0), ('pane', w - .006, .0012)): L = [(u - p / 2, z), (u + p / 2, z), (u + p / 2, z + h - p), (u, z + h), (u - p / 2, z + h - p)]; m.add(k, [(*t.P(q, v - .0015 - o), c) for q, c in L], [(0, 1, 2, 3, 4)])
    f = v - s / 2; lancet(0, f, g + .075, .022, .130); lancet(0, f, g + .235, .020, .085); t.face('door', 0, f, g + .006, .022, .048, True)
    for i in range(3):                                                                    # 西边的长窗和扶墙垛
        q = -.030 + i * .042
        for k, p, o in (('recess', .018, 0), ('pane', .011, .0012)): c = -w / 2 - .0015 - o; L = [(q + p / 2, g + .05), (q - p / 2, g + .05), (q - p / 2, g + .19), (q, g + .205), (q + p / 2, g + .19)]; m.add(k, [(*t.P(c, u), h) for u, h in L], [(0, 1, 2, 3, 4)])
    t.take(x, y - .01, w + .03, d + .05, a)
def edge_ruins(m, t, r):
    """崖边：断掉的墙、缺了前脸的半间屋、半截楼梯。这里往南的街当年掉进海里了"""
    W = lambda p, q, h: [m.box(k, p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, Z(p[0], p[1]) - .06, math.hypot(q[0] - p[0], q[1] - p[1]) / n + .0006, .013, .06 + max(.012, h * c), math.atan2(q[1] - p[1], q[0] - p[0])) for n in (max(3, int(math.hypot(q[0] - p[0], q[1] - p[1]) / .014)),) for i in range(n) for u, c, k in (((i + .5) / n, r.choice((1, .85, .7, .45, 1)) * (1 - .5 * i / n), r.choice(('w2', 'w3', 'w2', 'w1'))),)]
    for x, w, d, h in ((-.405, .092, .080, .090), (-.250, .076, .070, .068), (.420, .100, .080, .094), (.575, .078, .070, .072), (-.655, .078, .065, .066), (-.565, .070, .060, .050)):
        y = max(LIP(x - w / 2), LIP(x), LIP(x + w / 2)) + d / 2 - .002; t.at(x, y, 0); z = Z(x, y); D = d * .52; V = d / 2 - D / 2; k, q = r.choice((('w2', 'w1'), ('w1', 'w2'), ('w3', 'w2'))); s = r.choice((-1, 1))
        W1 = w * r.uniform(.52, .64); U1 = s * (w - W1) / 2; U2 = -s * W1 / 2; W2 = w - W1; lo = h * r.uniform(.48, .62); F = V - D / 2
        t.body(k, U1, V, z - .08, z + h, W1, D); t.box(k, U2, V, z - .08, W2, D, .08 + lo); t.box(q, U2 - s * (W2 / 2 - .006), V, z + lo, .012, D, h * .18); t.box('w3', 0, -D / 2 + .004, z - .08, w, d - D, .088)
        t.face('recess', U1 + s * .003, F, z + .010, W1 - .020, h * .40); t.face('recess', U1 - s * .002, F, z + .018 + h * .42, W1 - .024, h * .36); t.face('win', U1 + s * W1 * .15, F - .001, z + .012, .014, .026); r.random() < .7 and t.face('win', U1, F - .001, z + .022 + h * .46, .012, .015); t.face('win', U2, F, z + .012, .014, .026)
        for c, l, g in ((s, 3, .74), (-s, 1, .40)):                                         # 两侧墙往崖口一级级矮下去
            for i in range(l): t.box(q, c * (w / 2 - .006), F - (i + .5) * (d - D) / 3, z - .05, .012, (d - D) / 3 + .0005, .05 + h * (g - i * .24))
        t.take(x, y, w, d, 0, .006)
    for p, q, h in (((-.165, -.655), (-.10, -.600), .05), ((.135, -.560), (.225, -.580), .055), ((-.100, -.560), (-.045, -.560), .045), ((-.045, -.585), (-.045, -.50), .035), ((.125, -.60), (.125, -.52), .04), ((.30, -.70), (.345, -.72), .05), ((-.53, -.66), (-.485, -.70), .04), ((.64, -.60), (.70, -.575), .05)): W(p, q, h)
    for x0, dx, n, z1 in ((.045, .0125, 9, .165), (.60, -.012, 8, .15)):                                       # 贴着崖面往下走、走到一半断掉的石阶
        for i in range(n): x = x0 + dx * i; z = z1 - .0125 * i; y = min(LIP(x), LIP(x + dx)) - .004; m.box('w2' if i % 2 else 'w3', x, y, z - .030, abs(dx) + .001, .034, .030)
def lanes(m, t):
    """三条上坡的石阶巷：从崖口过广场到礼拜堂，从广场到堡垒，东边一条"""
    for P in ([(-.04, -.21), (-.13, -.08), (-.235, .02), (-.27, .16), (-.25, .34), (-.20, .42)], [(.13, -.20), (.19, -.06), (.185, .10), (.12, .24), (.085, .41)], [(.36, -.50), (.40, -.30), (.44, -.10), (.40, .10), (.335, .27), (.30, .42)], [(-.45, -.50), (-.42, -.28), (-.50, -.08), (-.56, .10)]):
        for p, q in zip(P, P[1:]):
            L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(L / .013)); a = math.atan2(q[1] - p[1], q[0] - p[0])
            for i in range(n): u = (i + .5) / n; x, y = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u; z = Z(x, y); m.box('lane2' if i % 2 else 'lane', x, y, z - .05, L / n + .001, .022, .055, a); t.take(x, y, L / n, .024, a, -.004)

def bigs(t):
    """广场边的几座大屋，照官方图右半边：带大拱门的长屋、拱形山墙的高屋、外楼梯、露台"""
    s = t; r = t.r
    def put(x, y, w, d, a): z = s.base(x, y, w, d, a); s.take(x, y, w, d, a, .006); s.foot(0, 0, z, w, d, .014); s.n += 1; return z
    z = put(.305, -.325, .150, .105, .05)                                                 # 东：两截的大屋，底层一个大拱门，外楼梯贴在前面
    s.body('w2', 0, 0, z - .05, z + .080, .150, .105); s.body('w2', -.028, .020, z + .08, z + .165, .092, .062); s.box('w3', .050, .018, z + .08, .046, .060, .075); s.vault('w3', .050, .018, z + .150, .046, .060, .020); s.face('win', -.036, -.0525, z + .004, .044, .056, True); s.face('win', -.040, -.011, z + .100, .022, .040, True); s.face('win', -.004, -.011, z + .112, .0115, .0165); s.face('win', .050, -.012, z + .106, .013, .024, True); s.stair('w4', .008, .066, -.0525, z, z + .080, .020); s.face('win', -.066, -.0525, z + .034, .0115, .0165)
    z = put(.150, -.130, .120, .080, .02)                                                 # 北：拱形山墙的高屋，照进光的那座
    s.box('w4', -.030, 0, z - .05, .056, .080, .05 + .128); s.vault('w4', -.030, 0, z + .128, .056, .080, .027); s.body('w1', .029, .006, z - .05, z + .092, .062, .066); s.face('door', -.022, -.040, z + .066, .016, .040); s.face('win', -.042, -.040, z + .020, .013, .020); s.face('door', -.018, -.040, z + .004, .015, .030); s.windows(.029, -.027, z, .062, .09, 1); s.stair('w4', -.034, -.074, -.028, z, z + .056, .018)
    z = put(-.185, -.330, .105, .100, -.04)                                               # 西：贴着广场的三层楼，顶上出一道平檐，前面一截露台
    s.body('w3', 0, .012, z - .05, z + .175, .105, .076); s.box('w4', 0, .012, z + .160, .114, .085, .010); s.body('w2', 0, -.036, z - .05, z + .060, .105, .030); s.windows(0, -.026, z + .055, .105, .11, .9); s.windows(0, -.050, z, .105, .05, 1)
    z = put(-.075, -.135, .100, .078, -.03); s.body('w2', 0, 0, z - .05, z + .115, .100, .078); s.body('w1', .020, .012, z + .115, z + .160, .056, .050); s.face('win', -.020, -.039, z + .004, .034, .046, True); s.windows(.022, -.039, z + .02, .05, .09, 1); s.windows(.020, -.013, z + .115, .056, .045, 1)
    z = put(.300, -.465, .130, .078, .04); s.body('w1', 0, 0, z - .05, z + .100, .130, .078); s.box('w1', -.036, .006, z + .10, .054, .062, .030); s.vault('w1', -.036, .006, z + .130, .054, .062, .024); s.windows(0, -.039, z, .130, .10, .9); s.face('win', -.036, -.026, z + .112, .013, .024, True)
    z = put(-.200, -.480, .115, .080, -.05); s.body('w2', 0, 0, z - .05, z + .090, .115, .080); s.body('w1', -.022, .012, z + .09, z + .150, .070, .054); s.face('win', .032, -.040, z + .004, .032, .044, True); s.windows(-.022, -.040, z, .06, .09, 1); s.windows(-.022, -.015, z + .09, .07, .06, 1)
def low_walls(m, t, r):
    """巷子边、广场边的矮墙"""
    z = PLAZA[2]
    for (p, q), h in (((SQ[0], SQ[-1]), .020), ((SQ[6], SQ[7]), .020), ((SQ[5], SQ[6]), .016), ((SQ[7], SQ[8]), .012), ((SQ[-1], SQ[-2]), .012)):
        n = max(2, int(math.hypot(q[0] - p[0], q[1] - p[1]) / .03)); m.beam('w3', (*p, z - .08), (*q, z - .08), .013, .08 + h); [m.box('w2', p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, z - .05, .018, .018, .056 + h) for i in range(0, n + 1, 2)]
def lamps(t, r):
    """亮着的窗，只有几点"""
    def seen(q):
        """从南边斜上方看过来，这扇窗有没有被前面的房子挡住"""
        zw = q[5] + max(.02, q[6] * .52); return all(o is q or abs(o[0] - q[0]) > (o[3] + .012) / 2 or not 0 < q[1] - q[4] / 2 - o[1] < .30 or o[5] + o[6] + .012 < zw + .95 * (q[1] - q[4] / 2 - o[1] - o[4] / 2) for o in t.lit)
    ok = [q for q in t.lit if seen(q) and q[3] > .046]
    for x, y in ((-.16, -.20), (.42, -.34), (.56, -.10), (-.52, -.36), (.04, .06), (-.22, .30), (.36, .24)):
        b = min(ok, key=lambda q: math.hypot(q[0] - x, q[1] - y)); t.at(*b[:3]); t.face('glow', r.uniform(-.2, .2) * b[3], -b[4] / 2 - .001, b[5] + max(.02, b[6] * .52), .0125, .018)

def build(m):
    r = random.Random(17); t = Town(m, r); ground(m); cliff(m); stones(M(), r);          # 主笔改：崖脚碎石在整图里露成高锥子，不要了；仍然调用一次，免得后面的随机数变，镇子换样
    plaza(m, t); fort(m, r); t.take(.10, .53, .72, .17, .03); chapel(m, t); edge_ruins(m, t, r); bigs(t); lanes(m, t); low_walls(m, t, r); t.rows(); lamps(t, r)
    build.houses = t.n

"""特科马：一圈白色水泥竖板拼的弯高墙，墙里平顶的现代水泥楼，一座尖顶钟楼、三座菱形小塔，墙外一座拱桥。
照官方图 references/near/bolivar/Avg_bg_75_mini02_street.png（城里的街）和 Avg_bg_75_mini03_highland.png（远看的长屋顶和高架桥）搭；钟楼、菱形小塔只有剧情文字，画得简单。
太阳离地 9 度：北墙的影子盖住半座城，所以屋顶边、墙头都往北斜一点接光，北面留一个城门让一道光顺着大街照进来。"""
from citykit import *
MAT = {'wall': ('#ded8cd', .75, 0), 'wall2': ('#d2cbbf', .75, 0), 'plinth': ('#b9b1a6', .8, 0), 'seam': ('#4a423b', .9, 0), 'white': ('#e6e0d6', .7, 0),
       'conc': ('#b3a89c', .75, 0), 'conc2': ('#938b84', .8, 0), 'concl': ('#c4bbaf', .75, 0), 'slab': ('#d3ccc1', .7, 0), 'roof': ('#cbc5bb', .75, 0), 'roof2': ('#a9a29a', .8, 0), 'cap': ('#8c7468', .8, 0),
       'dark': ('#2b2622', .85, 0), 'glass': ('#58757f', .3, 0), 'glassd': ('#2f3f49', .3, 0), 'glasso': ('#bd845a', .35, 0), 'unit': ('#8f877c', .8, 0),
       'road': ('#6a5f56', .85, 0), 'pave': ('#92877a', .85, 0), 'plaza': ('#aa9d8c', .85, 0), 'lot': ('#9d927f', .9, 0), 'track': ('#9f8d70', .9, 0), 'earth': ('#7d6c47', .95, 0), 'bank': ('#5d5034', .95, 0), 'ditch': ('#2c2620', .9, 0),
       'bridge': ('#8a7f72', .85, 0), 'deck': ('#574f47', .9, 0), 'red': ('#b24a30', .75, 0), 'spire': ('#94604e', .75, 0), 'face': ('#efe6d2', .6, .25),
       'bush': ('#4c5c33', .95, 0), 'bushl': ('#7f8a3e', .95, 0), 'pine': ('#2c3a26', .95, 0), 'pine2': ('#40502f', .95, 0), 'trunk': ('#4a3a2c', .9, 0),
       'glow': ('#ffc98a', .7, 2.1), 'glowd': ('#f0ad6c', .7, 1.1)}

ROT = -math.radians(10); C0 = (0, .12); CA, SA = math.cos(ROT), math.sin(ROT); SUN = (.342, .940)      # 街格顺时针偏 10 度：东墙露给观众又照得到光
P = lambda u, v: (C0[0] + CA * u - SA * v, C0[1] + SA * u + CA * v)
UV = lambda x, y: (CA * (x - C0[0]) + SA * (y - C0[1]), -SA * (x - C0[0]) + CA * (y - C0[1]))
def spline(P_, n):
    """首尾相接的顺滑曲线"""
    o = []; N = len(P_)
    for i in range(N):
        a, b, c, d = (P_[(i + k) % N] for k in (-1, 0, 1, 2))
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return o
def clip(S, u0, v0, u1, v1):
    """多边形裁进一个长方形"""
    for ax, lim, sg in ((0, u0, 1), (0, u1, -1), (1, v0, 1), (1, v1, -1)):
        o = []
        for i in range(len(S)):
            a, b = S[i - 1], S[i]; A, B = (a[ax] - lim) * sg, (b[ax] - lim) * sg
            if (A < 0) != (B < 0): t = A / (A - B); o.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if B >= 0: o.append(b)
        S = o
        if len(S) < 3: return []
    return S

# ── 城墙的平面：扁一点的圈，东边一段、西南一段是直的 ──
RING = spline([(.03, -.505), (.30, -.470), (.50, -.365), (.66, -.175), (.735, .03), (.760, .26), (.735, .46), (.60, .625), (.36, .725), (.08, .762), (-.24, .737), (-.50, .655), (-.68, .50), (-.765, .29), (-.768, .08), (-.70, -.075), (-.53, -.245), (-.355, -.415), (-.255, -.470), (-.12, -.500)], 12)
CUM = [0.]
for _i in range(len(RING)): _a, _b = RING[_i], RING[(_i + 1) % len(RING)]; CUM.append(CUM[-1] + math.hypot(_b[0] - _a[0], _b[1] - _a[1]))
LEN = CUM[-1]
def at(s):
    """沿墙走 s：位置、切向、朝外的法向"""
    s %= LEN; lo, hi = 0, len(RING)
    while hi - lo > 1: k = (lo + hi) // 2; lo, hi = (k, hi) if CUM[k] <= s else (lo, k)
    a, b = RING[lo], RING[(lo + 1) % len(RING)]; L = CUM[lo + 1] - CUM[lo]; t = (s - CUM[lo]) / L; d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), d, (d[1], -d[0])
near = lambda x, y: min(range(int(LEN / .005)), key=lambda k: (at(k * .005)[0][0] - x) ** 2 + (at(k * .005)[0][1] - y) ** 2) * .005
TH = .046; NG, SG = near(*P(.035, .62)), near(.555, -.30)          # 墙厚；北门、东南门在墙上的位置
INNER = [UV(p[0] - n[0] * (TH + .032), p[1] - n[1] * (TH + .032)) for p, d, n in (at(k * LEN / 150) for k in range(150))]

def m_bush(m, r, x, y, z, q, k=None):
    """一小团灌木"""
    a = r.uniform(0, 1); A = [(x + q * r.uniform(.8, 1.2) * math.cos(a + i * 1.047), y + q * r.uniform(.8, 1.2) * math.sin(a + i * 1.047), z - .01) for i in range(6)]; B = [(x + q * .66 * math.cos(a + .5 + i * 1.047), y + q * .66 * math.sin(a + .5 + i * 1.047), z + q * r.uniform(.7, 1.1)) for i in range(6)]
    m.add(k or ('bushl' if r.random() < .16 else 'bush'), A + B, [(i, (i + 1) % 6, 6 + i) for i in range(6)] + [((i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(6, 12))])
class T:
    def __init__(s, m, r): s.m, s.r, s.L = m, r, []
    def b(s, k, u, v, z, w, d, h, t=1.0): x, y = P(u, v); s.m.box(k, x, y, z, w, d, h, ROT, t)
    def hexa(s, k, lo, hi): s.m.add(k, [(*P(u, v), z) for u, v, z in lo + hi], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    def bar(s, k, u, v, z, w, d, h, e=.005, ew=0):
        """顶面斜着接光的一条边：朝北低 e，或者朝东低 ew"""
        A = [(u - w / 2, v - d / 2), (u + w / 2, v - d / 2), (u + w / 2, v + d / 2), (u - w / 2, v + d / 2)]; H = [z + h + e + ew, z + h + e, z + h, z + h + ew]; s.hexa(k, [(*a, z) for a in A], [(*a, q) for a, q in zip(A, H)])
    def win(s, k, u, v, z, w, h): s.m.add(k, [(*P(u - w / 2, v), z), (*P(u + w / 2, v), z), (*P(u + w / 2, v), z + h), (*P(u - w / 2, v), z + h)], [(0, 1, 2, 3)])
    def ewin(s, k, u, v, z, d, h): s.m.add(k, [(*P(u, v - d / 2), z), (*P(u, v + d / 2), z), (*P(u, v + d / 2), z + h), (*P(u, v - d / 2), z + h)], [(0, 1, 2, 3)])
    def top(s, u, v, z, w, d, k='slab', rk='roof', out=.005, t=.0115, h=.008, n=2):
        """平屋顶：挑檐一圈，女儿墙接光，里面低一级，放几台设备"""
        r = s.r; W, D = w + 2 * out, d + 2 * out; s.b(rk, u, v, z - .004, W - .004, D - .004, .0055)
        s.bar(k, u, v - D / 2 + t / 2, z - .006, W, t, h + .006, .0035); s.bar(k, u, v + D / 2 - t / 2, z - .006, W, t, h + .006, .0035); s.bar(k, u - W / 2 + t / 2, v, z - .006, t, D - 2 * t, h + .006, 0, .003); s.bar(k, u + W / 2 - t / 2, v, z - .006, t, D - 2 * t, h + .006, 0, .003)
        for i in range(n):
            a, b = r.uniform(.014, .026), r.uniform(.013, .020)
            if w > a + .03 and d > b + .03: s.b(r.choice(('unit', 'conc2', 'roof2', 'slab')), u + r.uniform(-.5, .5) * (w - a - .026), v + r.uniform(-.5, .5) * (d - b - .026), z, a, b, r.uniform(.008, .016))
        if n and w > .08 and r.random() < .5: s.b('glassd', u + r.uniform(-.1, .1) * w, v + d * .12, z, w * .36, .012, .006)
    def eave(s, u, v, z, w, d, k='slab', out=.011, n=1):
        """挑出来的薄平檐：没有女儿墙，一片板盖住，底下一道暗缝"""
        r = s.r; s.b('dark', u, v, z - .005, w - .006, d - .006, .006); s.bar(k, u, v, z, w + 2 * out, d + 2 * out, .0065, .0035); s.b('roof2' if k != 'roof2' else 'roof', u, v + .001, z + .005, w - .004, d - .006, .0045)
        for i in range(n):
            a, b = r.uniform(.016, .034), r.uniform(.012, .018)
            if w > a + .02: s.b(r.choice(('unit', 'conc2', 'slab')), u + r.uniform(-.5, .5) * (w - a - .016), v + r.uniform(-.4, .5) * (d - b - .016), z + .009, a, b, r.uniform(.007, .013))
    def lamp(s, u, v, z, w, h): s.L.append((u, v, z, w, h))                                 # 记下可以亮灯的窗，最后挑十几扇

    # ── 几种楼，都从街景图里来 ──
    def glassbox(s, u, v, w, d, h, side=-1, pylon=True):
        """街景图正中那栋：底层退进去，上面一个挑出来的框，框里竖条玻璃，薄屋檐往前伸，边上一片高白板"""
        r = s.r; f = v - d / 2; z1, z2 = h * .27, h * .92; s.b('conc2', u, v + .010, 0, w * .96, d - .024, z1); s.win('dark', u + side * w * .22, f + .0015, .003, w * .46, z1 - .006); s.win('conc', u - side * w * .24, f + .0012, .003, w * .42, z1 * .74); s.lamp(u + side * w * .12, f + .0008, .004, .030, z1 * .6)
        for i in range(3): s.b('concl', u + side * w * (.02 + i * .20), f - .010, 0, .009, .009, z1)
        s.b('conc', u, v + .008, z1, w, d - .016, z2 - z1); s.bar('slab', u, v - .010, z1 - .004, w + .012, d + .026, .008, .004)      # 楼板往前挑
        fw = w * .74; u0 = u - side * (w - fw) / 2 + side * .005; n = max(4, int(fw / .0128)); tone = r.randint(0, 6); s.win('glassd', u0, f - .0005, z1 + .007, fw, z2 - z1 - .009)
        for i in range(n): q = (i + tone) % 11; k = 'glasso' if q in (2, 7, 8) else 'glass' if q in (0, 3, 4, 6, 10) else 'glassd'; s.b(k, u0 - fw / 2 + (i + .5) * fw / n, f - .002, z1 + .007, fw / n * .72, .005, z2 - z1 - .009)
        for i in range(max(2, int(w * .22 / .0135))): s.b('white', u + side * (w / 2 - .008 - i * .0135), f - .008, z1 + .005, .0075, .018, z2 - z1 - .005)
        for e in (-1, 1): s.b('slab', u + e * (w / 2 + .002), v - .005, z1, .008, d + .014, z2 - z1 + .004)
        s.top(u, v - .004, z2 + .006, w + .010, d + .016, 'slab', 'roof', .004, .0125, .008, 0); q = z2 + .006
        for i in range(1, 6): s.b('roof2', u - w / 2 + i * w / 6, v - .004, q, .0055, d - .004, .004)                       # 屋檐上一格格的分缝
        s.b('roof2', u + side * w * .08, v + d * .10, q, w * .42, d * .34, .018); s.bar('slab', u + side * w * .08, v + d * .10 - d * .15, q + .018, w * .43, .013, .003); s.b('unit', u - side * w * .32, v + d * .10, q, .030, .026, .013)
        if pylon: s.b('white', u + side * (w / 2 + .020), f + .012, 0, .017, .046, h * 1.34); s.bar('slab', u + side * (w / 2 + .020), f + .012, h * 1.34, .019, .048, .003, .007)
    def louver(s, u, v, w, d, h, side=-1):
        """街景图左边那栋：一大面素墙，上半截挂一个横百叶的长盒子，檐口一条深色压顶"""
        f = v - d / 2; s.b('conc', u, v, 0, w, d, h); lw = w * .74; z = h * .54; lh = h * .32; s.b('dark', u + side * w * .05, f - .002, z, lw, .008, lh); n = max(2, int(lh / .0135))
        for i in range(n): s.b('unit', u + side * w * .05, f - .007, z + .003 + i * (lh - .003) / n, lw - .008, .008, (lh - .003) / n * .5)
        for e in (-1, 1): s.b('conc2', u + side * w * .05 + e * lw / 2, f - .006, z - .003, .007, .013, lh + .008)
        s.b('conc2', u + side * w * .05, f - .006, z + lh, lw + .008, .014, .0055); s.win('dark', u - side * w * .28, f - .001, .003, w * .24, h * .28); s.b('slab', u - side * w * .28, f - .007, h * .30, w * .30, .018, .006); s.lamp(u - side * w * .28, f - .0016, .006, w * .13, h * .18)
        for i in range(1, int(w / .026)): s.win('conc2', u - w / 2 + i * w / int(w / .026), f - .0008, .004, .0036, h * .50)
        s.top(u, v, h, w, d, 'cap', s.r.choice(('roof', 'roof2')), .005, .012, .010)
    def step(s, u, v, w, d, h, side=1):
        """街景图左二那栋：一高一矮两块错开，横向的深缝，底层车库门"""
        f = v - d / 2; w1, w2 = w * .58, w * .50; a, b = u - side * (w - w1) / 2, u + side * (w - w2) / 2; h2 = h * .62; ff = v + d * .07 - d * .43; s.b('conc', a, v + d * .07, 0, w1, d * .86, h); s.b('concl', b, v - d * .07, 0, w2, d * .86, h2); g = f
        for i in range(max(1, int((h - .012) / .032))): zz = h - .026 - i * .032; s.win('dark', a, ff - .001, zz, w1 * .84, .014); s.b('slab', a, ff - .003, zz - .0055, w1 * .94, .011, .0055); s.lamp(a + w1 * .2, ff - .0016, zz + .001, .015, .012)
        s.b('dark', b, g + .002, h2 * .58, w2 * .82, .008, h2 * .24); s.b('slab', b, g - .005, h2 * .48, w2 + .006, .018, .007); s.win('dark', b, g - .001, .003, w2 * .54, h2 * .38)
        s.top(a, v + d * .07, h, w1, d * .86, 'slab', 'roof', .005, .0115, .008, 1); s.eave(b, v - d * .07, h2, w2, d * .86, 'roof2', .006, 0) if s.r.random() < .5 else s.top(b, v - d * .07, h2, w2, d * .86, 'slab', 'roof2', .005, .0115, .008, 1)
    def fin(s, u, v, w, d, h, k='conc', gl=('glass', 'glassd', 'glasso', 'glassd', 'glass', 'glassd', 'glassd')):
        """竖条幕墙的高楼：白竖板夹着玻璃，顶上一片薄檐"""
        f = v - d / 2; z0 = .026; s.b('conc2', u, v + .004, 0, w * .94, d - .010, z0); s.b(k, u, v, z0, w, d, h - z0); n = max(3, int(w / .0175)); s.win('dark', u, f + .0085, .003, w * .78, z0 - .006); j0 = s.r.randint(0, 6)
        for i in range(n): c = u - w / 2 + (i + .5) * w / n; s.win(gl[(i * 3 + j0) % 7], c, f - .001, z0 + .007, w / n * .62, h - z0 - .016); s.lamp(c, f - .0032, z0 + .012 + (h - z0 - .03) * s.r.random(), w / n * .6, .013)
        for i in range(n + 1): c = u - w / 2 + i * w / n; s.b('slab', c, f - .0025, z0, .0068, .011, h - z0)
        for j in range(1, int((h - z0) / .036)): s.b('conc2', u, f - .001, z0 + j * .036, w * .98, .004, .006)
        s.b('slab', u, v - .002, z0 - .004, w + .008, d + .010, .007); s.eave(u, v - .002, h, w, d, 'slab', .011, 0); e = s.r.choice((-.14, .14)); s.b('conc', u + w * e, v + d * .12, h + .008, w * .46, d * .42, .018); s.bar('slab', u + w * e, v + d * .12, h + .026, w * .50, d * .46, .003, .005)
    def flat(s, u, v, w, d, h, k=None):
        """普通的平顶水泥楼：一层层横窗带和楼板"""
        r = s.r; k = k or r.choice(('conc', 'conc', 'conc2', 'conc2', 'concl')); f = v - d / 2; s.b(k, u, v, 0, w, d, h); n = max(1, round((h - .014) / .029)); fh = (h - .010) / n
        for j in range(n):
            z = .010 + j * fh; cells = max(2, int(w / .0195)); s.b('slab' if k != 'concl' else 'conc', u, f - .002, z + fh * .72, w + .004, .009, .006)
            for i in range(cells):
                c = u - w / 2 + (i + .5) * w / cells
                if r.random() < .82: s.win(r.choice(('glassd', 'dark', 'dark', 'glass')), c, f - .001, z + fh * .12, w / cells * .62, fh * .54)
                s.lamp(c, f - .0016, z + fh * .12, w / cells * .62, fh * .54)
        if r.random() < .55: s.eave(u, v, h, w, d, r.choice(('slab', 'roof', 'roof2')))
        else: s.top(u, v, h, w, d, r.choice(('slab', 'slab', 'cap')) if w > .06 else 'slab', r.choice(('roof', 'roof2', 'roof2')), .005, .0115, .008, r.choice((0, 1, 2, 3)))
    def hall(s, u, v, w, d, h, n=1, k='conc'):
        """远景图里那种低平的长屋顶：缓坡，北坡接光；一排几跨"""
        f = v - d / 2; D = d / n; p = D * .14; s.b(k, u, v, 0, w - .008, d - .008, h)
        for i in range(n):
            c = f + (i + .5) * D; A = [(u - w / 2, c - D / 2, h), (u + w / 2, c - D / 2, h), (u + w / 2, c + D / 2, h), (u - w / 2, c + D / 2, h)]; B = [(u - w / 2, c - .003, h + p), (u + w / 2, c - .003, h + p), (u + w / 2, c + .003, h + p), (u - w / 2, c + .003, h + p)]; s.hexa('roof' if (i + n) % 2 else 'roof2', A, B)
            s.b('slab', u, c - D / 2 + .003, h - .005, w + .003, .008, .007); s.b('conc2', u, c, h + p - .001, w * .92, .009, .005)
            for j in range(int(w / .034)): s.hexa('glassd', *[[(u - w / 2 + .017 + j * .034 + a, c + b * D, h + p * (1 - 2 * b) + q) for a, b in ((-.0065, .14), (.0065, .14), (.0065, .38), (-.0065, .38))] for q in (-.002, .0015)])
        cells = int(w / .022)
        for i in range(cells): s.win('dark' if i % 4 else 'conc2', u - w / 2 + (i + .5) * w / cells, f + .003, .003 if i % 4 == 2 else h * .5, .014, h * .66 if i % 4 == 2 else h * .26)
        s.lamp(u + w * .2, f + .0025, .006, .015, h * .5)
    def shed(s, u, v, w, d, h, k='red', lit=False):
        """小棚：几根柱子托一片薄顶；街景图里那个红檐的"""
        for i in (-1, 1): s.b('concl', u + i * (w / 2 - .006), v - d / 2 + .006, 0, .007, .007, h)
        s.b('conc2', u, v + d * .2, 0, w * .86, d * .5, h); lit and s.win('glow', u, v + d * .2 - d * .25 - .001, .004, w * .5, h * .6); s.bar(k, u, v, h, w, d, .007, .004)
    def bush(s, x, y, z, q, k=None): m_bush(s.m, s.r, x, y, z, q, k)
    def hedge(s, u0, v0, u1, v1, q=.0085):
        n = max(1, int(math.hypot(u1 - u0, v1 - v0) / (q * 1.25)))
        for i in range(n + 1): s.bush(*P(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n), .018, q * s.r.uniform(.85, 1.15))
    def tree(s, x, y, z, q):
        s.m.box('trunk', x, y, z - .02, .006, .006, q + .02); s.bush(x, y, z + q * .9, q * .80, 'bush'); s.bush(x + q * .3, y + q * .3, z + q * 1.35, q * .55, 'pine2')
    def pine(s, x, y, z, h):
        """针叶树：几层锯齿边的伞，越往上越小"""
        r = s.r; s.m.box('trunk', x, y, z - .05, .009, .009, h * .3 + .05); n = 5; w = h * .20
        for j in range(n):
            t = j / n; R = w * (1 - t * .80) * r.uniform(.88, 1.12); z0 = z + h * (.14 + .80 * t * .92); a = r.uniform(0, 1); N = 12; O = [(x + R * (1.12 if i % 2 else .70) * r.uniform(.86, 1.14) * math.cos(a + i * 2 * math.pi / N), y + R * (1.12 if i % 2 else .70) * math.sin(a + i * 2 * math.pi / N), z0 - (.018 if i % 2 else 0) * h * 3) for i in range(N)]
            s.m.add('pine' if j < 3 or r.random() < .5 else 'pine2', O + [(x, y, z0 + h * .30 * (1 - t * .35))], [(i, (i + 1) % N, N) for i in range(N)] + [tuple(range(N - 1, -1, -1))])

def city_wall(m, r, t):
    """竖板一块块拼成的墙：板和板之间有深缝，板头高低差一点，墙头往有太阳的一边斜"""
    lit = lambda n: n[0] * SUN[0] + n[1] * SUN[1]
    def plate(c, d, n, w, H, off, k, back=False):
        a, b = (c[0] + n[0] * off, c[1] + n[1] * off), (c[0] + n[0] * (off - TH), c[1] + n[1] * (off - TH)); q = lit(n); e = .013 * abs(q); zo, zi = (H - e, H) if q > 0 else (H, H - e); V = [(a[0] - d[0] * w / 2, a[1] - d[1] * w / 2), (a[0] + d[0] * w / 2, a[1] + d[1] * w / 2), (b[0] + d[0] * w / 2, b[1] + d[1] * w / 2), (b[0] - d[0] * w / 2, b[1] - d[1] * w / 2)]
        m.add(k, [(x, y, -.3) for x, y in V] + [(*V[0], zo), (*V[1], zo), (*V[2], zi), (*V[3], zi)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    spans = [(NG + .072, SG - .078 + (LEN if SG < NG else 0)), (SG + .078, NG - .072 + (LEN if NG < SG else 0))]; prev = 0
    for s0, s1 in spans:
        n = round((s1 - s0) / .071); W = [r.uniform(.88, 1.14) for _ in range(n)]; f = (s1 - s0) / sum(W); s = s0
        for i, w in enumerate(W):
            w *= f; c, d, nn = at(s + w / 2); H = .256 - .006 * nn[1]; j = r.choice([q for q in (0, .004, .009, .014) if q != prev]); prev = j; o = r.choice((-.004, 0, .003)); plate(c, d, nn, w - .0072, H + j, o, 'wall' if r.random() < .72 else 'wall2')
            for sg, oo in ((1, o + .007), (-1, o - TH - .007)):                      # 墙脚一排矮块，照街景图墙的下半截
                q = (c[0] + nn[0] * (oo - sg * .007), c[1] + nn[1] * (oo - sg * .007)); m.box('plinth', q[0], q[1], -.3, w * .86, .016, .3 + (.052 if i % 2 else .074), math.atan2(d[1], d[0]))
            s += w
        N = int((s1 - s0) / .03)
        for i in range(N): c, d, nn = at(s0 + (i + .5) * (s1 - s0) / N); m.box('seam', c[0] - nn[0] * TH / 2, c[1] - nn[1] * TH / 2, -.3, (s1 - s0) / N * 1.12, TH - .018, .535, math.atan2(d[1], d[0]))
    def fr(s):
        c, d, n = at(s); a = math.atan2(d[1], d[0]); return (lambda k, x, y, z, w, dd, h, tt=1.0: m.box(k, c[0] + d[0] * x + n[0] * y, c[1] + d[1] * x + n[1] * y, z, w, dd, h, a, tt)), a
    b, _ = fr(NG)                                                                         # 北门：两根门墩，中间敞开，让光进来
    for e in (-1, 1): b('white', e * .083, -TH / 2, -.3, .026, .070, .577); b('plinth', e * .083, -TH / 2, -.3, .034, .080, .33)
    b, _ = fr(SG)                                                                         # 东南门：平顶门楼
    for e in (-1, 1): b('wall', e * .091, -.012, -.3, .036, .114, .562); b('plinth', e * .091, -.010, -.3, .044, .126, .34)
    b('dark', 0, -.030, -.02, .150, .020, .190); b('conc', 0, -.012, .158, .150, .104, .110); b('slab', 0, .000, .152, .160, .124, .010); b('dark', 0, .041, .196, .128, .006, .030); b('slab', 0, -.004, .262, .238, .146, .010); b('roof2', 0, -.004, .271, .214, .122, .003); [b('slab', x, -.004, .272, .0055, .122, .004) for x in (-.072, -.036, 0, .036, .072)]; b('unit', .055, -.03, .272, .036, .030, .014)
    [b('glow', x, .0445, .202, .017, .003, .018) for x in (-.045, .012)]; b('glass', .046, .0445, .200, .020, .003, .022); [b('glowd', e * .058, .054, .100, .012, .004, .016) for e in (-1, 1)]; b('unit', -.05, -.02, .272, .05, .034, .012); b('red', .146, .078, .058, .066, .052, .008); b('conc', .146, .068, -.05, .048, .030, .108); b('glow', .146, .0835, .018, .022, .003, .022)
    for x, y in ((-.72, .40), (.735, .20), (-.42, -.31)):                                 # 墙头三座小岗亭
        b, a = fr(near(x, y)); z = .270; b('conc', 0, -TH / 2, z - .02, .062, .054, .056); b('dark', 0, -TH / 2, z + .016, .065, .057, .012); b('slab', 0, -TH / 2 + .003, z + .034, .070, .066, .007); b('unit', .014, -TH / 2 - .008, z + .041, .018, .016, .010)
    c, d, n = at(near(.60, .60)); x, y = c[0] - n[0] * TH / 2, c[1] - n[1] * TH / 2; dish(m, x - .02, y, .262, .043); m.box('conc2', x + .045, y - .035, .24, .013, .013, .150); m.box('slab', x + .045, y - .035, .33, .036, .011, .011); m.box('slab', x + .045, y - .035, .362, .024, .011, .009)
def dish(m, x, y, z, R):
    """圆的卫星天线：一只浅碗，斜着朝南边的天"""
    m.box('conc', x, y, z - .01, .046, .040, .022); m.box('conc2', x, y, z, .016, .016, .040); f = (-.80, -.42, .52); L = math.sqrt(sum(q * q for q in f)); f = tuple(q / L for q in f); a = (-f[1], f[0], 0); L = math.hypot(*a[:2]); a = (a[0] / L, a[1] / L, 0); b = (f[1] * a[2] - f[2] * a[1], f[2] * a[0] - f[0] * a[2], f[0] * a[1] - f[1] * a[0]); O = (x, y, z + .052); N = 18; V = [O]
    for rr, dp in ((.55, .30), (1, 1)): V += [tuple(O[k] + R * rr * (a[k] * math.cos(t) + b[k] * math.sin(t)) + f[k] * R * .42 * dp for k in (0, 1, 2)) for t in [i * 2 * math.pi / N for i in range(N)]]
    m.add('white', V, [(0, 1 + i, 1 + (i + 1) % N) for i in range(N)] + [(1 + i, 1 + N + i, 1 + N + (i + 1) % N, 1 + (i + 1) % N) for i in range(N)]); q = tuple(O[k] + f[k] * R * .95 for k in (0, 1, 2)); m.box('unit', q[0], q[1], q[2] - .005, .011, .011, .011); m.beam('unit', tuple(O[k] + b[k] * R * .7 + f[k] * R * .2 for k in (0, 1, 2)), q, .006, .006)

def clock(t, u, v):
    """钟楼：白水泥方身，竖棱夹着一条深色长窗，四面钟，尖顶。只有文字，没有画面，所以只做大形"""
    w = .064; t.b('slab', u, v, 0, .124, .124, .012); t.b('slab', u, v, .012, .104, .104, .010); t.b('conc2', u, v, .02, w - .012, w - .012, .40); e = .017
    for i in (-1, 1):
        for j in (-1, 1): t.b('wall', u + i * (w - e) / 2, v + j * (w - e) / 2, .02, e, e, .385)
    t.win('dark', u, v - w / 2 + .0055, .036, .016, .27); t.ewin('dark', u + w / 2 - .0055, v, .036, .016, .27)
    for z in (.085, .140, .195, .250): t.b('slab', u, v, z, w - .006, w - .006, .007)
    t.b('slab', u, v, .322, w + .008, w + .008, .007); t.b('wall', u, v, .329, w + .002, w + .002, .076)                                 # 钟面这一段略宽
    x, y = P(u, v); cz = .367
    for sg in ('s', 'e'):
        N = 18; R = .0265; f = lambda a, q, o: (*(P(u + R * q * math.cos(a), v - w / 2 - .002 - o) if sg == 's' else P(u + w / 2 + .002 + o, v + R * q * math.cos(a))), cz + R * q * math.sin(a))
        t.m.add('dark', [f(i * 2 * math.pi / N, 1.16, 0) for i in range(N)], [tuple(range(N))]); t.m.add('face', [f(i * 2 * math.pi / N, 1, .0015) for i in range(N)], [tuple(range(N))])
        for a, L in ((math.radians(118), .80), (math.radians(20), .56)): p, q = (math.cos(a), math.sin(a)), (-math.sin(a) * .0034, math.cos(a) * .0034); H = [(p[0] * R * L * k + q[0] * j, p[1] * R * L * k + q[1] * j) for k, j in ((0, -1), (1, -1), (1, 1), (0, 1))]; t.m.add('dark', [(*(P(u + h[0], v - w / 2 - .0052) if sg == 's' else P(u + w / 2 + .0052, v + h[0])), cz + h[1]) for h in H], [(0, 1, 2, 3)])
    t.b('slab', u, v, .405, w + .014, w + .014, .008); t.b('dark', u, v, .413, w - .020, w - .020, .036)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): (i or j) and t.b('wall', u + i * (w / 2 - .007), v + j * (w / 2 - .007), .413, .011, .011, .036)
    t.b('slab', u, v, .449, w + .010, w + .010, .007); a = math.pi / 4 + ROT; t.m.prism('spire', poly(4, .047, a, x, y), .456, .604, .03, (x, y)); t.b('white', u, v, .592, .007, .007, .030)
def rhomb(t, u, v, h, R=.040):
    """菱形的小塔：平面转 45 度的白水泥尖柱，往上收一点，朝南两面各一道竖缝，尖顶"""
    x, y = P(u, v); q = lambda f: poly(4, R * f, ROT, x, y); m = t.m; b = h * .70; m.prism('slab', q(1.45), 0, .010, 1, (x, y)); m.prism('wall', q(1.06), .010, b, .82, (x, y)); m.prism('cap', q(.82), b, b + .008, 1, (x, y)); m.prism('white', q(.92), b + .008, b + .016, 1, (x, y)); m.prism('wall2', q(.88), b + .016, h, .04, (x, y))
    for sg in (-1, 1):                                                                    # 朝东南、西南两面各一道竖窗
        F = lambda z: 1.06 * (1 - .18 * (z - .010) / (b - .010)) + .012
        c = lambda e, z: (x + CA * sg * R * F(z) * (.5 + e) + SA * R * F(z) * (.5 - e), y + SA * sg * R * F(z) * (.5 + e) - CA * R * F(z) * (.5 - e), z)
        for z0, z1 in ((.05, b * .46), (b * .54, b - .022)): m.add('glassd', [c(-.12, z0), c(.12, z0), c(.12, z1), c(-.12, z1)], [(0, 1, 2, 3)])

def bridge(m, r):
    """城南的拱形高架桥：单排瘦墩，半圆拱，照远景图；桥面压暗"""
    a, b = (-1.0, -.720), (1.0, -.880); L = math.hypot(b[0] - a[0], b[1] - a[1]); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = -dy, dx; ang = math.atan2(dy, dx); W = .046; n = 10; e0 = .075; S = (L - 2 * e0) / n; pw = .031; R = (S - pw) / 2; zs = .168 - R; top = .184
    pt = lambda s, o, z: (a[0] + dx * s + nx * o, a[1] + dy * s + ny * o, z); bx = lambda k, s, o, z, w, d, h, tt=1.0: m.box(k, *pt(s, o, 0)[:2], z, w, d, h, ang, tt)
    for i in range(n):
        c = e0 + (i + .5) * S; K = 12; A = [(c - R * math.cos(k * math.pi / K), zs + R * math.sin(k * math.pi / K)) for k in range(K + 1)]; A = [(c - S / 2, zs)] + A + [(c + S / 2, zs)]
        for (s0, z0), (s1, z1) in zip(A, A[1:]): m.add('bridge', [pt(s0, -W / 2, z0), pt(s1, -W / 2, z1), pt(s1, -W / 2, top), pt(s0, -W / 2, top), pt(s0, W / 2, z0), pt(s1, W / 2, z1), pt(s1, W / 2, top), pt(s0, W / 2, top)], [(0, 1, 2, 3), (5, 4, 7, 6), (4, 5, 1, 0)])
        for (s0, z0), (s1, z1) in zip(A[1:-1], A[2:-1]): f = 1.12; g = lambda s, z: (c + (s - c) * f, zs + (z - zs) * f); m.add('plinth', [pt(s0, -W / 2 - .004, z0), pt(s1, -W / 2 - .004, z1), pt(*(g(s1, z1)[0], -W / 2 - .004, g(s1, z1)[1])), pt(*(g(s0, z0)[0], -W / 2 - .004, g(s0, z0)[1]))], [(0, 1, 2, 3)])       # 拱圈一道浅边
    for i in range(n + 1): s = e0 + i * S; bx('bridge', s, 0, -.3, pw, W + .004, .3 + zs); bx('plinth', s, 0, zs - .008, pw + .010, W + .014, .009); bx('bridge', s, 0, -.3, pw + .014, W + .020, .3 + .020)
    for s, sg in ((e0 / 2 - .02, -1), (L - e0 / 2 + .02, 1)): bx('bridge', s, 0, -.3, e0 + .02, W + .012, .3 + top)
    m.beam('deck', pt(-.05, 0, top), pt(L + .05, 0, top), W + .010, .009)
    for o in (-1, 1): m.beam('bridge', pt(-.05, o * (W / 2 + .001), top), pt(L + .05, o * (W / 2 + .001), top), .008, .018)
    for sg, s0 in ((-1, 0), (1, L)):                                              # 两头的路堤：一个土坡包住桥台，往外落回地里，毛面，长着灌木
        st = .021; NI, NJ = range(-9, 13), range(-14, 15); J = {(i, j): r.uniform(-.010, .010) for i in NI for j in NJ}
        def z(i, j):
            u, o = i * st, max(0, abs(j * st) - .036); f = max(0, u) / .25; return top - (top + .06) * f ** 1.2 - 1.15 * math.hypot(o, 1.3 * max(0, -u)) + (J[i, j] if o > .01 or u < 0 else 0) - .004
        G = {(i, j): pt(s0 + sg * i * st, j * st, max(-.3, z(i, j))) for i in NI for j in NJ}
        for i in NI[:-1]:
            for j in NJ[:-1]:
                q = [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]
                if max(p[2] for p in q) > -.18: m.add('deck' if abs(j + .5) < 1.6 and i >= 0 else 'earth', q, [(0, 1, 2), (0, 2, 3)])
        for _ in range(80):
            i, j = r.choice(NI), r.choice(NJ)
            if abs(j) > 2 and G[i, j][2] > -.12: m_bush(m, r, G[i, j][0], G[i, j][1], G[i, j][2] - .002, r.uniform(.009, .019))
def ribbon(m, k, P_, w, z, zb=-.12, j=0, r=None):
    """贴地的一条：路、沟"""
    N = len(P_); E = []
    for i in range(N): (x0, y0), (x1, y1) = P_[max(0, i - 1)], P_[min(N - 1, i + 1)]; L = math.hypot(x1 - x0, y1 - y0); ww = w[i] if isinstance(w, (list, tuple)) else w; a, b = ((r.uniform(1 - j, 1 + j) if j else 1) for _ in (0, 1)); E.append(((P_[i][0] - (y1 - y0) / L * ww / 2 * a, P_[i][1] + (x1 - x0) / L * ww / 2 * a), (P_[i][0] + (y1 - y0) / L * ww / 2 * b, P_[i][1] - (x1 - x0) / L * ww / 2 * b)))
    for (a, b), (c, d) in zip(E, E[1:]): m.add(k, [(*b, z), (*d, z), (*c, z), (*a, z), (*b, zb), (*d, zb), (*c, zb), (*a, zb)], [(0, 1, 2, 3), (4, 5, 1, 0), (6, 7, 3, 2)])

def outside(m, r, t):
    """墙外：停车的空地、墙脚灌木、东北坡的针叶树、出城的路、桥北的浅沟"""
    blob = lambda k, x, y, a, b, z, n=11: m.prism(k, [(x + a * r.uniform(.82, 1.12) * math.cos(i * 2 * math.pi / n), y + b * r.uniform(.82, 1.12) * math.sin(i * 2 * math.pi / n)) for i in range(n)], -.1, z)
    c, d, n = at(SG); g = lambda q, e=0: (c[0] + n[0] * q + d[0] * e, c[1] + n[1] * q + d[1] * e); ribbon(m, 'track', [g(-.10), g(.02), g(.10), (.69, -.50), (.715, -.62), (.722, -.75), (.728, -.88), (.76, -.97)], [.11, .11, .08, .060, .056, .054, .050, .040], .010)
    c2, d2, n2 = at(NG); ribbon(m, 'track', [(c2[0] - n2[0] * .1, c2[1] - n2[1] * .1), (c2[0] + n2[0] * .06, c2[1] + n2[1] * .06), (c2[0] + n2[0] * .16 + .02, c2[1] + n2[1] * .16), (.26, .99)], [.12, .10, .07, .05], .010)
    lot = lambda x, y, w, dd, a: m.prism('lot', [(x + math.cos(a) * i * w / 2 - math.sin(a) * j * dd / 2 + r.uniform(-.008, .008), y + math.sin(a) * i * w / 2 + math.cos(a) * j * dd / 2 + r.uniform(-.008, .008)) for i, j in ((-1, -1), (-.2, -1.1), (.5, -1), (1, -.9), (1.05, .1), (1, 1), (.1, 1.05), (-1, 1))], -.1, .008)
    def cars(x, y, a, n, gap=.024):
        for i in range(n):
            if r.random() < .8: X, Y = x + math.cos(a) * i * gap, y + math.sin(a) * i * gap; big = r.random() < .22; h = .015 if big else .009; A = a + math.pi / 2; m.box(r.choice(('white', 'cap', 'glass', 'unit', 'slab', 'red')), X, Y, .006, .036 if big else .027, .014, h, A); big or m.box('dark', X, Y, .006 + h, .014, .012, .005, A)
    lot(.615, -.475, .13, .085, .55); cars(.572, -.525, .55, 5); lot(-.565, -.345, .16, .075, -.83); cars(-.625, -.318, -.83, 6)
    for _ in range(330):                                                                  # 墙脚灌木：成丛，有的地方没有
        s = r.uniform(0, LEN); c, d, n = at(s)
        if min(abs(s - SG), abs(s - NG)) < .13 or math.sin(s * 5.1) + .6 * math.sin(s * 11.3 + 1) < -.15: continue
        q = r.uniform(.016, .055) * (1 + .6 * r.random()); x, y = c[0] + n[0] * q, c[1] + n[1] * q
        if math.hypot(x + .565, y + .345) < .10 or math.hypot(x - .615, y + .475) < .08: continue
        t.bush(x, y, .004, r.uniform(.010, .020))
    D = [(-.66 + i * .096, -.668 - .0077 * i + .012 * math.sin(i * 1.7)) for i in range(12)]; ribbon(m, 'bank', D, [.02] + [.070] * 10 + [.02], .010, j=.25, r=r); ribbon(m, 'ditch', D, [.01] + [.044] * 10 + [.01], .013, .0, j=.25, r=r)
    for x, y in D[1:-1]:
        for _ in range(r.choice((2, 4, 5, 7))): t.bush(x + r.uniform(-.055, .055), y + r.choice((-1, 1)) * r.uniform(.024, .046), .008, r.uniform(.008, .017))
    for x, y, h in ((.86, .40, .20), (.79, .50, .24), (.90, .52, .18), (.76, .63, .21), (.85, .66, .25), (.66, .72, .17), (.95, .33, .16), (.72, .78, .19), (-.80, .56, .17), (-.87, .47, .21), (-.72, .66, .15)): t.pine(x, y, .0, h)

U = ((-.68, -.475), (-.445, -.262), (-.232, -.050), (.050, .232), (.262, .445), (.475, .68)); V = ((.392, .60), (.217, .364), (.042, .189), (-.152, -.004), (-.312, -.180), (-.60, -.340))     # 街格：六列六排
# 每一格里有哪几栋：(种类, 左, 下, 右, 上, 高, 其它)，左右上下是占这一格的比例
CELLS = {
    (1, 0): [('H', .25, 0, 1, .50, .056, 1)], (2, 0): [('B', 0, 0, .42, .42, .096), ('L', .50, 0, 1, .46, .118), ('B', .1, .55, .8, .78, .066)], (3, 0): [('F', 0, 0, .40, .44, .172), ('H', .48, 0, 1, .42, .060, 1), ('B', .3, .56, .9, .78, .080)], (4, 0): [('B', 0, 0, .62, .40, .084)],
    (0, 1): [('S', .42, 0, 1, .60, .086, -1)], (1, 1): [('B', 0, 0, 1, .32, .098), ('S', 0, .48, .46, 1, .112), ('B', .56, .50, 1, .92, .070)], (2, 1): [('F', .62, 0, 1, .44, .186), ('S', 0, 0, .52, .52, .092, 1), ('H', 0, .64, 1, 1, .058, 1)], (3, 1): [('L', 0, 0, .50, .58, .124, 1), ('B', .58, 0, 1, .44, .080), ('B', .0, .70, 1, 1, .098)], (4, 1): [('S', 0, 0, .52, .66, .132, 1), ('B', .62, .08, 1, .52, .068), ('H', .1, .76, .9, 1.02, .052, 1)], (5, 1): [('H', 0, 0, .62, .82, .054, 2)],
    (0, 2): [('H', .22, 0, 1, .94, .056, 3)], (1, 2): [('L', 0, 0, .52, .56, .112), ('F', .62, 0, 1, .50, .148), ('B', 0, .68, 1, 1, .072)],
    (5, 2): [('L', .0, .1, .44, .9, .104, 1), ('B', .56, .3, 1, .9, .070)],
    (0, 3): [('B', .10, .52, .92, .92, .080), ('H', .18, 0, 1, .42, .050, 1)], (1, 3): [('S', 0, .1, .54, .82, .104, 1), ('B', .64, 0, 1, .40, .062), ('B', .64, .54, 1, 1, .088)], (2, 3): [('G', 0, 0, .56, .58, .084, 1, False), ('B', .68, 0, 1, .50, .066)], (3, 3): [('L', .55, .10, 1, .74, .098, 1), ('B', 0, .06, .44, .52, .072)], (4, 3): [('B', 0, 0, .36, .80, .118), ('G', .48, .22, 1, .92, .090, -1, False)], (5, 3): [('H', 0, 0, .78, 1, .054, 3)],
    (0, 4): [('H', .52, .1, 1, .9, .050, 2)], (1, 4): [('H', 0, 0, 1, 1, .056, 3)], (2, 4): [('B', 0, 0, .40, .60, .112), ('S', .50, 0, 1, .78, .128, 1)], (3, 4): [('F', 0, 0, .46, .66, .158), ('B', .56, 0, 1, .46, .086), ('B', .56, .62, 1, 1, .060)], (4, 4): [('L', 0, 0, .56, .74, .106, 1), ('B', .66, 0, 1, .62, .072)], (5, 4): [('B', .0, .1, .50, .6, .074)],
    (1, 5): [('B', .3, .66, 1, .98, .070)], (2, 5): [('H', 0, .64, 1, 1, .060, 2), ('B', .3, .36, 1, .56, .066)], (3, 5): [('L', 0, .62, .52, 1, .098), ('B', .62, .66, 1, 1, .080), ('H', .0, .34, .9, .54, .050, 1)], (4, 5): [('B', 0, .70, .6, 1, .074)]}
def town(m, r, t):
    m.prism('road', [P(*p) for p in [UV(q[0] - n[0] * .03, q[1] - n[1] * .03) for q, d, n in (at(k * LEN / 90) for k in range(90))]], -.3, .008)
    for i, (u0, u1) in enumerate(U):
        for j, (v0, v1) in enumerate(V):
            if (i, j) in ((3, 2), (4, 2)): u0, u1 = ((.050, .330), (.362, .445))[i - 3]             # 玻璃大楼占宽一点的一格
            S = clip(INNER, u0, v0, u1, v1); S and m.prism('plaza' if (i, j) in ((2, 2), (3, 2), (2, 3)) else 'pave', [P(*p) for p in S], -.02, .016)
    z = .014; t.m = L = M(); hed = []                                                     # 楼都抬到人行道上
    for (i, j), B in CELLS.items():
        (u0, u1), (v0, v1) = U[i], V[j]; W, D = u1 - u0, v1 - v0
        for kind, a, b, c, d, h, *e in B:
            q = (u0 + a * W, v0 + b * D, u0 + c * W, v0 + d * D)
            ok = lambda q: all(inside(p, INNER) for p in ((q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])))
            for _ in range(9):                                                            # 伸进墙里的，往城中心那头收短
                if ok(q): break
                w, dd = q[2] - q[0], q[3] - q[1]; q = (q[0] + (.07 * w if q[0] < -.3 else 0), q[1] + (.05 * dd if q[1] < -.3 else 0), q[2] - (.07 * w if q[2] > .3 else 0), q[3] - (.05 * dd if q[3] > .3 else 0))
            if not ok(q) or q[2] - q[0] < .034 or q[3] - q[1] < .026: continue
            {'G': t.glassbox, 'L': t.louver, 'S': t.step, 'F': t.fin, 'B': t.flat, 'H': t.hall}[kind]((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, q[2] - q[0], q[3] - q[1], h, *e); r.random() < .42 and hed.append((q[0] + .006, q[1] - .0125, q[2] - .006, q[1] - .0125))
    t.glassbox(.196, .122, .212, .104, .148); t.fin(.404, .128, .066, .070, .164); t.flat(.404, .062, .070, .030, .060)     # 第三排：玻璃大楼
    clock(t, -.150, .138); t.flat(-.211, .150, .036, .062, .062, 'concl'); t.shed(-.085, .030, .052, .034, .028, 'red', True)
    for a in ((-.352, .204, .040, .018, .022, 'cap'), (.090, .024, .040, .018, .022, 'slab', True), (-.205, -.133, .050, .026, .024, 'slab'), (.075, -.130, .046, .024, .024, 'cap'), (.56, .204, .046, .022, .022, 'roof2'), (-.60, -.02, .05, .026, .024, 'slab'), (.36, -.166, .040, .020, .020, 'cap'), (.50, -.33, .046, .026, .024, 'slab', True)): t.shed(*a)
    rhomb(t, -.460, .206, .320); rhomb(t, .460, .204, .350, .042); rhomb(t, .0, -.440, .300)
    t.m = m
    for k, (VV, F) in L.d.items(): m.add(k, [(x, y, q + z if q > 0 else q) for x, y, q in VV], F)
    for a in hed: t.hedge(*a)                                                             # 绿篱：街景图里楼脚下一条条的
    for a in ((.10, .058, .30, .058), (-.226, .048, -.226, .110), (-.205, -.030, -.125, -.030)): t.hedge(*a)
    for u, v in ((-.205, .052), (-.178, .052), (-.151, .052), (-.062, .165), (.066, .052), (.318, .062), (-.062, -.10), (.062, -.02), (.062, -.30), (-.062, -.33), (-.27, .11), (.254, .30), (.47, -.02), (-.47, -.10)): t.tree(*P(u, v), .016, r.uniform(.013, .019))
    for u, v, a in ((-.024, .43, 0), (-.024, .33, 0), (.024, .24, 0), (.024, .10, 0), (-.024, .02, 0), (-.026, -.05, 0), (.024, -.13, 0), (.024, -.17, 0), (-.024, -.25, 0), (-.20, .018, 1), (-.33, .026, 1), (.16, .012, 1), (.27, .026, 1), (.40, .012, 1), (-.45, .012, 1), (.20, .378, 1), (-.24, .203, 1), (.247, -.10, 0), (-.247, -.22, 0), (-.247, .29, 0), (.46, -.12, 0), (-.46, .10, 0), (.15, -.166, 1), (-.34, -.326, 1)): x, y = P(u, v); A = ROT + (0 if a else math.pi / 2); big = r.random() < .2; m.box(r.choice(('white', 'cap', 'glass', 'unit', 'slab')), x, y, .006, .034 if big else .024, .013, .014 if big else .009, A); big or m.box('dark', x, y, .015, .012, .011, .005, A)
    for u, v in ((.575, .360), (.60, .335), (.55, .385), (.515, .405), (.480, .425), (.46, .455), (-.56, .33), (-.585, .295), (-.535, .365), (-.50, .40), (-.655, .10), (-.655, .04), (.655, .02), (.41, .47), (-.40, .47), (-.36, .485)): q = UV(*P(u, v)); inside(q, INNER) and t.tree(*P(u, v), .012, r.uniform(.014, .021))
    for i in range(5): x, y = P(.520 + i * .024, .305); inside((.520 + i * .024, .33), INNER) and (m.box('white' if i % 2 else 'unit', x, y, .014, .015, .040, .017, ROT), m.box('cap', x + .001, y - .026, .014, .014, .011, .013, ROT))      # 停着的货车
    r.shuffle(t.L); on = []                                                               # 窗灯：零星二十来点，彼此隔开
    for u, v, zz, w, h in t.L:
        if len(on) < 22 and all(math.hypot(u - a, v - b) > .085 for a, b in on): on.append((u, v)); t.win('glow' if r.random() < .68 else 'glowd', u, v - .0032, zz + z, w, max(h, .012))

def build(m):
    r = random.Random(24); t = T(m, r); town(m, r, t); city_wall(m, r, t); bridge(m, r); outside(m, r, t)

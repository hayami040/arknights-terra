"""五拨人的聚落：依娜姆商会的水上木屋，嘉维尔意志的棚屋，森蚺的神庙和“大丑”，杜林人的歪脚楼和至简的沙堡，燧石崖下的几间屋。旗也在这里挂。
照 references/near/sargon/Avg_bg_bg_village.png、village_2.png、temple_1.png，references/orgs/acahualla/Avg_bg_bg_temple_2.png；歪脚楼、破布、沙堡照至简干员密录 1 的描写。单位米。"""
import bpy, math, random, pathlib, numpy as np
from mathutils import Vector
from world import *; from kit import G, N
OUT = pathlib.Path(__file__).resolve().parents[4] / 'out/orgs/acahualla/forest'
def mats():
    M = {}
    def wood(k, a, b): n = N(k); q = n.noise(.5, 5, .6, k=(1, 1, .12)); return n.done(n.ramp(q, (.3, a), (.7, b)), .85, n.bump(q, .05, .6))
    M['plank'] = wood('木板', '#6d5239', '#b08d62'); M['post'] = wood('木柱', '#4d3b2a', '#8a7050'); M['pale'] = wood('旧木', '#8b7a62', '#cbb894')
    def flat(k, c, r=.8, metal=0): n = N(k); q = n.noise(1.2, 5, .6); return n.done(n.mix(n.ramp(q, (.35, .35), (.65, 0.)), c, '#5b5245', 'MULTIPLY'), r, metal=metal)
    n = N('茅草'); q = n.noise(.7, 6, .7, k=(1, 1, .3)); M['thatch'] = n.done(n.ramp(q, (.3, '#a8895a'), (.7, '#ecd9a6')), .95, n.bump(q, .2, .8)); M['tin'] = flat('铁皮', '#d6cdb8', .45); M['dark'] = flat('暗', '#1b1612', .9); M['teal'] = flat('青布', '#3fa79b'); M['blue'] = flat('蓝布', '#3f5bd0'); M['yellow'] = flat('黄布', '#ffcb26'); M['white'] = flat('白布', '#f0ebdc'); M['red'] = flat('红布', '#cf4a35')
    n = N('庙石'); q = n.noise(3, 6, .65); e = n.split(n.nor)[2]; c = n.ramp(q, (.3, '#8a7552'), (.55, '#c6ab7c'), (.75, '#e6d2a4')); c = n.mix(n.mul(n.ramp(n.noise(2.2, 5), (.46, 0.), (.60, 1.)), n.ramp(e, (.4, .25), (.8, .9))), c, '#5b7a37'); M['stone'] = n.done(c, .9, n.bump(q, .3, .8))
    n = N('沙堡'); q = n.noise(1.6, 6, .6); M['sand'] = n.done(n.ramp(q, (.3, '#dcc48e'), (.7, '#fff0c8')), .95, n.bump(q, .1, .6)); M['steel'] = flat('钢', '#c9d2d6', .3, .9); M['machine'] = flat('黄漆', '#e2a91c', .5); M['iron'] = flat('铁', '#3a3836', .5, .6); M['lamp'] = flat('灯板', '#e9eef0', .3)
    return M
def gz(x, y): return float(land(np.array([float(x)]), np.array([float(y)]))[0])
def hut(g, x, y, a, w=9., d=6.5, up=3.2, h=3.6, roof='thatch', seed=0, bent=0., cloth=None, z=None, s=1.):
    """一间吊脚屋：柱子、平台、栏杆、板墙、门窗、两坡顶、梯子、一块布棚。a 是屋脊朝向"""
    r = random.Random(seed); z = gz(x, y) if z is None else z; c, t = math.cos(a), math.sin(a); w, d, up, h = w * s, d * s, up * s, h * s; P = lambda u, v, q: (x + c * u - t * v, y + t * u + c * v, z + q)
    for i in range(4):
        for j in range(3):
            u, v = (i / 3 - .5) * w * .94, (j / 2 - .5) * d * .94; k = bent * s; g.tube('post', [P(u + r.uniform(-k, k), v + r.uniform(-k, k), -3), P(u + r.uniform(-k, k) * 1.4, v + r.uniform(-k, k), up * .5), P(u, v, up)], .20 * s, 6)
    def slab(k, u0, v0, q0, u1, v1, q1): g.loft(k, [[P(u0, v0, q0), P(u1, v0, q0), P(u1, v1, q0), P(u0, v1, q0)], [P(u0, v0, q1), P(u1, v0, q1), P(u1, v1, q1), P(u0, v1, q1)]])
    slab('plank', -w / 2 - .5 * s, -d / 2 - 1.5 * s, up, w / 2 + .5 * s, d / 2 + .3 * s, up + .28 * s); n = int(w / (.55 * s)); lo = up + .28 * s; H = lo + h
    for i in range(n):                                                                       # 一条条竖板，高低不齐
        u0 = -w / 2 + w * i / n; 
        for v in (-d / 2, d / 2 - .18 * s):
            if v < 0 and (i in (n // 2, n // 2 + 1)): continue
            slab('plank' if r.random() < .7 else 'pale', u0 + .03, v, lo, u0 + w / n - .03, v + .18 * s, H - r.uniform(0, .12) * s)
    for u in (-w / 2, w / 2 - .18 * s): slab('plank', u, -d / 2, lo, u + .18 * s, d / 2, H)
    slab('dark', -w / 2 + .2, -d / 2 + .25 * s, lo, w / 2 - .2, d / 2 - .25, H - .1); [slab('dark', q * w - .55 * s, -d / 2 - .06 * s, lo + 1.3 * s, q * w + .55 * s, -d / 2 + .02, lo + 2.3 * s) for q in (-.32, .30)]
    R, e, o, m = h * .62, 1.1 * s, .9 * s, 13                                                 # 屋顶：一条条压着的草或铁皮，檐口参差
    for i in range(m):
        u0, u1 = -w / 2 - o + (w + 2 * o) * i / m, -w / 2 - o + (w + 2 * o) * (i + 1.06) / m; k = roof if r.random() < .88 else ('pale' if roof == 'tin' else 'thatch')
        for q in (-1, 1): f = r.uniform(-.25, .25) * s; b = d / 2 + e + f; y1 = H + .1 - e * R / (d / 2) * .9 + r.uniform(-.06, .06) * s; g.loft(k, [[P(u0, 0, H + R), P(u1, 0, H + R), P(u1, q * b, y1), P(u0, q * b, y1)][::q], [P(u0, 0, H + R + .22 * s), P(u1, 0, H + R + .22 * s), P(u1, q * b, y1 + .20 * s), P(u0, q * b, y1 + .20 * s)][::q]])
    for q in (-w / 2, w / 2): g.add('plank', [P(q, -d / 2, H), P(q, d / 2, H), P(q, 0, H + R)], [(0, 1, 2)])
    g.tube('post', [P(-w / 2 - o - .3, 0, H + R + .2 * s), P(w / 2 + o + .3, 0, H + R + .2 * s)], .16 * s, 6); f = -d / 2 - 1.4 * s
    for i in range(6): u = (i / 5 - .5) * (w + .8 * s); g.tube('post', [P(u, f, up), P(u, f, up + 1.3 * s)], .07 * s, 5)
    g.tube('post', [P(-w / 2 - .4 * s, f, up + 1.25 * s), P(w / 2 + .4 * s, f, up + 1.25 * s)], .07 * s, 5)
    for q in (-.45, .45): g.tube('pale', [P(w * .22 + q * s, f - .1, up + .3), P(w * .22 + q * s, f - 1.5 * s, -.3)], .09 * s, 5)
    for i in range(6): q = i / 6; g.tube('pale', [P(w * .22 - .45 * s, f - .1 - 1.4 * s * q, up - up * q), P(w * .22 + .45 * s, f - .1 - 1.4 * s * q, up - up * q)], .06 * s, 4)
    if cloth:                                                                                # 布棚：四角拴着，中间塌下去
        u0, u1 = sorted((r.uniform(-.5, -.1) * w, r.uniform(.05, .5) * w)); A = [[P(u0 + (u1 - u0) * i / 8, -d / 2 - 3.2 * s * j / 5, H - .3 - .9 * s * j / 5 - .55 * s * math.sin(math.pi * i / 8) * math.sin(math.pi * (j + 1) / 7)) for i in range(9)] for j in range(6)]; g.add(cloth, [p for q in A for p in q], [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(5) for j in range(8)]); [g.tube('post', [P(u, -d / 2 - 3.2 * s, 0), P(u, -d / 2 - 3.2 * s, H - 1.1 * s)], .07 * s, 5) for u in (u0, u1)]
def dock(g, x0, y0, x1, y1, w=2.4, z=1.1):
    L = math.hypot(x1 - x0, y1 - y0); c, t = (x1 - x0) / L, (y1 - y0) / L; n = int(L / .8); r = random.Random(int(L * 7))
    for i in range(n): u = (i + .5) * L / n; g.cbox('pale' if i % 4 else 'plank', x0 + c * u, y0 + t * u, z + r.uniform(-.05, .05), L / n * .86, w * r.uniform(.94, 1.06), .16, math.atan2(t, c))
    for i in range(0, int(L / 4) + 1): u = min(L, i * 4); [g.tube('post', [(x0 + c * u - t * q, y0 + t * u + c * q, -4), (x0 + c * u - t * q, y0 + t * u + c * q, z + .9)], .16, 6) for q in (-w / 2, w / 2)]
def boat(g, x, y, a, L=7.):
    c, t = math.cos(a), math.sin(a); R = []
    for i in range(9): u = (i / 8 - .5) * L; k = max(.04, (1 - (2 * i / 8 - 1) ** 2)) ** .6; q = .75 * k; rise = .7 * abs(2 * i / 8 - 1) ** 3; R.append([(x + c * u - t * v, y + t * u + c * v, z) for v, z in ((-q, .55 + rise), (-q * .7, -.1 + rise * .6), (q * .7, -.1 + rise * .6), (q, .55 + rise), (q * .8, .5 + rise), (q * .5, .15 + rise * .6), (-q * .5, .15 + rise * .6), (-q * .8, .5 + rise))])
    g.loft('plank', R)
def temple(g, x, y, z, s=1.):
    """阶梯神庙，顶上塌了；两边堆着音箱，插着灯架（temple_2）"""
    r = random.Random(4); lv = [(23, 3.4), (19.5, 3.2), (16, 3.2), (12.5, 3.0), (9.4, 3.0)]; q = z - 4; q1 = q
    for i, (b, h) in enumerate(lv):
        h += 4 if i == 0 else 0; n = max(4, int(b * 2 / 4.2))
        for a in range(4):
            for j in range(n):
                if i > 2 and r.random() < .22: continue
                u = -b + 2 * b * (j + .5) / n; v = -b + 1.2; X, Y = ((u, v), (-v, u), (-u, -v), (v, -u))[a]; g.cbox('stone', x + X * s, y + Y * s, q * 1. + r.uniform(-.1, .1), 2 * b / n * .97 * s, 2.7 * s * r.uniform(.92, 1.06), h * s * r.uniform(.94, 1.02), a * math.pi / 2 + r.uniform(-.02, .02))
        g.cbox('stone', x, y, q, 2 * (b - 1) * s, 2 * (b - 1) * s, (h - .3) * s); q += h * s
    for i in range(24): f = i / 24; g.cbox('stone', x + r.uniform(-.06, .06), y - (24.5 - 15.5 * f) * s, z - 1.5, 7. * s, 1.3 * s, (1.5 + (q - z) * f + .35) * 1.)
    [g.loft('stone', [[(x + e * 4.2 * s - .8, y - 26 * s, z - 1), (x + e * 4.2 * s + .8, y - 26 * s, z - 1), (x + e * 4.2 * s + .8, y - 9 * s, z - 1), (x + e * 4.2 * s - .8, y - 9 * s, z - 1)], [(x + e * 4.2 * s - .8, y - 26 * s, z + 1.2), (x + e * 4.2 * s + .8, y - 26 * s, z + 1.2), (x + e * 4.2 * s + .8, y - 9 * s, q + 1), (x + e * 4.2 * s - .8, y - 9 * s, q + 1)]]) for e in (-1, 1)]
    for u, h in ((-6.4, 6.2), (-3.2, 4.6), (3.0, 2.2), (6.3, 6.6)): g.cbox('stone', x + u * s, y - 5 * s, q, 1.9 * s, 1.9 * s, h * s, r.uniform(-.1, .1))
    for i in range(5): a = r.uniform(-.5, .5); g.loft('stone', [[(x + (-7 + 3.2 * i + u) * s, y + (-4 + v) * s, q + (2 + .8 * (i % 3) + u * a * .8 + k) * s) for u, v in ((-2.4, -4), (2.4, -4), (2.4, 4), (-2.4, 4))] for k in (0, .8)])
    for i in range(46): a = r.uniform(-2.9, .1); d = r.uniform(17, 34) * s; k = r.uniform(.6, 2.4) * s; g.cbox('stone', x + d * math.cos(a), y + d * math.sin(a) * .8, gz(x + d * math.cos(a), y + d * math.sin(a) * .8) - .3, k, k * r.uniform(.6, 1.2), k * r.uniform(.5, 1.), r.uniform(0, 3))
    def speaker(X, Y, Z, w, h): 
        g.cbox('iron', X, Y, Z, w, w * .8, h); [(g.lathe if False else None) for _ in ()]
        for k, R in ((.68, .36), (.28, .40)):
            cz = Z + h * k; n = 12; P = [[(X + math.cos(b) * R * w * e, Y - w * .41 - f, cz + math.sin(b) * R * w * e) for b in [2 * math.pi * j / n for j in range(n)]] for e, f in ((1, 0), (1, .10), (.8, .12), (.25, -.02))]; g.loft('lamp' if k > .5 else 'white', P[:3], (False, False)); g.loft('dark', P[2:], (False, True))
    for e in (-1, 1):
        for i in range(5):
            for j in range(3 - i // 2): speaker(x + e * (9.5 + i * 3.3) * s, y - (25.5 - i * .5) * s, z + j * 3.4 * s + .2, 2.9 * s, 3.2 * s)
        X = x + e * 27 * s; Y = y - 18 * s; g.tube('iron', [(X, Y, z - 6), (X, Y, z + 25 * s)], .35 * s, 6); [g.cbox('lamp', X + i * 1.7 * s, Y - .5, z + (24 + j * 1.7) * s, 1.45 * s, .5, 1.4 * s) for i in (-1, 0, 1) for j in (0, 1)]
    X0 = x + 13 * s; [g.tube('iron', [(X0 + i * 3 * s, y - 6 * s, z), (X0 + i * 3 * s, y - 6 * s, z + 21 * s)], .16, 5) for i in range(4)]; [g.tube('iron', [(X0, y - 6 * s, z + j * 3.4 * s), (X0 + 9 * s, y - 6 * s, z + j * 3.4 * s)], .13, 5) for j in range(1, 7)]; [g.tube('iron', [(X0 + (j % 3) * 3 * s, y - 6 * s, z + j * 3.4 * s), (X0 + (j % 3 + 1) * 3 * s, y - 6 * s, z + (j + 1) * 3.4 * s)], .11, 5) for j in range(6)]
def machine(g, x, y, z, a, s=1.):
    """森蚺拼出来的“大丑”：履带、黄壳子、锯齿盘、烟囱（Avg_ac12_4 的剪影）"""
    c, t = math.cos(a), math.sin(a); P = lambda u, v, q: (x + (c * u - t * v) * s, y + (t * u + c * v) * s, z + q * s)
    def bx(k, u, v, q, w, d, h, top=1.): g.loft(k, [[P(u + i * w / 2 * f, v + j * d / 2 * f, q + e) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for f, e in ((1, 0), (top, h))])
    for v in (-3.4, 3.4): g.loft('iron', [[P(5.2 * math.cos(b) * (1 if abs(math.cos(b)) > .5 else 1.1), v + e, 1.7 + 1.7 * math.sin(b)) for b in [2 * math.pi * j / 18 for j in range(18)]] for e in (-1.1, 1.1)])
    bx('machine', 0, 0, 2.6, 9, 5.4, 3.4, .92); bx('machine', -1.2, 0, 6, 5.2, 4.6, 3.6, .8); bx('dark', .9, 0, 7, 1.6, 4., 1.6); bx('iron', -3.6, 0, 6, 2.2, 3.4, 2.6)
    for v in (-1.2, 1.2): g.tube('iron', [P(-3.8, v, 8), P(-3.9, v, 12.5), P(-4.6, v, 13.4)], .42 * s, 8)
    for v in (-4.3, 4.3): g.tube('machine', [P(1.5, v, 6.4), P(5.6, v, 9.6), P(9.4, v, 6.4)], .75 * s, 8)
    n = 28; R = [P(9.6 + (3.6 if j % 2 else 2.9) * math.cos(2 * math.pi * j / n), 4.3 + 0, 6.2 + (3.6 if j % 2 else 2.9) * math.sin(2 * math.pi * j / n)) for j in range(n)]; g.loft('steel', [[(p[0] + t * e, p[1] - c * e, p[2]) for p in R] for e in (-.35 * s, .35 * s)]); bx('iron', 10, -4.3, 4., 3., 2.6, 3.4, .7)
def castle(g, x, y, z, s=1.):
    """至简用沙堆的“新际崖城”：圆形广场、街、简洁的白房子，角上露着钢架"""
    r = random.Random(12); g.lathe('sand', x, y, [(17 * s, z - 1), (16 * s, z + .7), (0.1, z + .8)], 40); g.lathe('sand', x, y, [(5.4 * s, z + .5), (5.2 * s, z + 1.5), (4.4 * s, z + 1.5), (4.2 * s, z + 1.1), (.1, z + 1.1)], 30)
    for i in range(34):
        a = i * 2.39996; d = (6.4 + 9.2 * ((i + 1) / 34) ** .7) * s; h = (1.6 + 7.5 * r.random() ** 2.2 * (1 - .4 * i / 34)) * s; w = r.uniform(1.5, 3.1) * s; X, Y = x + d * math.cos(a), y + d * math.sin(a); g.cbox('sand', X, Y, z + .4, w, w * r.uniform(.7, 1.5), h, a, r.uniform(.90, 1.)); 
        if i % 3 == 0: g.cbox('sand', X, Y, z + .4 + h, w * .6, w * .6, h * .3, a)
    for k in range(3): g.tube('sand', [(x + (11 - k * .4) * s * math.cos(b) * .5 - 3 * s, y + 4 * s + k, z + 1 + 8.5 * s * math.sin(b)) for b in [math.pi * i / 14 for i in range(15)]], .55 * s, 8)
    for i in range(3):
        for j in range(3): X, Y = x + (11 + i * 1.7) * s, y - (6 - j * 1.7) * s; g.tube('steel', [(X, Y, z), (X, Y, z + 7.2 * s)], .10 * s, 5)
    for q in range(1, 5):
        for j in range(3): g.tube('steel', [(x + 11 * s, y - (6 - j * 1.7) * s, z + q * 1.7 * s), (x + 14.4 * s, y - (6 - j * 1.7) * s, z + q * 1.7 * s)], .08 * s, 5); g.tube('steel', [(x + (11 + j * 1.7) * s, y - 6 * s, z + q * 1.7 * s), (x + (11 + j * 1.7) * s, y - 2.6 * s, z + q * 1.7 * s)], .08 * s, 5)
def parasol(g, x, y, k, s=1.): z = gz(x, y); g.tube('pale', [(x, y, z), (x, y, z + 3 * s)], .08 * s, 5); g.lathe(k, x, y, [(2.1 * s, z + 2.5 * s), (1.1 * s, z + 3.05 * s), (.05, z + 3.3 * s)], 10)
def totem(g, x, y, h=13., k='yellow'):
    z = gz(x, y); r = random.Random(int(x)); g.lathe('post', x, y, [(.9, z - 1), (.8, z + h * .3), (.95, z + h * .32), (.75, z + h * .6), (.9, z + h * .62), (.6, z + h)], 10); [g.cbox(k if i % 2 else 'white', x, y - .75, z + h * (.2 + .2 * i), 1.3, .3, .9) for i in range(4)]; g.loft('pale', [[(x + u, y + v, z + h * .84 + abs(u) * .35) for u, v in ((-3.4, -.2), (3.4, -.2), (3.4, .2), (-3.4, .2))], [(x + u, y + v, z + h * .92 + abs(u) * .5) for u, v in ((-3.4, -.2), (3.4, -.2), (3.4, .2), (-3.4, .2))]])

def build(link, birds=True):
    M = mats(); g = G(); rnd = random.Random(3)
    # 依娜姆商会：潟湖边一圈水上木屋、码头、船
    for i, (x, y, a, s, roof, c) in enumerate(((-140, 330, -.25, 1.05, 'thatch', 'white'), (-124, 337, .10, 1.25, 'tin', 'teal'), (-107, 333, .05, 1.0, 'thatch', None), (-92, 322, .45, 1.1, 'tin', 'white'), (-150, 314, -.9, .95, 'tin', 'teal'), (-116, 350, 0, 1.0, 'thatch', None))): hut(g, x, y, a, 10, 6.5, 3.4, 3.6, roof, 10 + i, .15, c, z=max(-.6, gz(x, y)), s=s)
    dock(g, -128, 326, -126, 306); dock(g, -126, 312, -112, 309); dock(g, -98, 316, -108, 305); [boat(g, x, y, a) for x, y, a in ((-133, 312, .4), (-118, 304, 2.6), (-104, 312, 1.1), (-140, 302, -.3))]
    # 嘉维尔意志：台地上几间棚屋，一根图腾柱
    for i, (x, y, a, s) in enumerate(((-256, 606, .3, 1.4), (-236, 624, -.2, 1.7), (-206, 612, .15, 1.45), (-222, 594, -.4, 1.2), (-272, 624, .1, 1.3), (-186, 628, .3, 1.4), (-196, 594, .2, 1.2))): hut(g, x, y, a, 10, 7, 1.2, 3.8, 'tin' if i % 3 else 'thatch', 30 + i, .1, ('yellow', None, 'white')[i % 3], s=s)
    totem(g, -240, 588, 19)
    # 燧石部族：崖脚下几间，大一号才看得见
    for i, (x, y, a) in enumerate(((-150, 1030, .2), (-122, 1022, -.15), (-94, 1034, .1), (-70, 1048, -.3), (-136, 1050, 0))): hut(g, x, y, a, 10, 7, 2.6, 4, ('thatch', 'tin')[i % 2], 50 + i, .1, ('teal', None)[i % 2], s=1.9)
    # 森蚺：神庙和大丑
    temple(g, 196, 462, gz(196, 440), .92); machine(g, 168, 424, gz(168, 424), -2.2, 1.15)
    # 杜林人：歪脚楼一片，前面沙滩上是沙堡
    k = 0
    for x, y, a in ((-14, 516, .2), (4, 528, -.1), (24, 520, .15), (46, 532, -.2), (66, 522, .1), (86, 508, -.3), (14, 503, -.15), (36, 507, .25), (76, 494, .05), (-6, 496, -.3), (58, 502, -.1)): hut(g, x, y, a, 9, 6.5, rnd.uniform(3, 6), 3.4, ('tin', 'thatch', 'tin')[k % 3], 70 + k, .85, ('blue', 'yellow', 'white', None)[k % 4], s=rnd.uniform(1.0, 1.25)); k += 1
    castle(g, 36, 462, gz(36, 462), 1.1)
    for x, y, q in ((-10, 462, 'yellow'), (2, 452, 'blue'), (72, 456, 'yellow'), (84, 468, 'white'), (64, 446, 'blue'), (12, 444, 'white'), (90, 484, 'yellow')): parasol(g, x, y, q, 1.35)
    [boat(g, x, y, a, 6) for x, y, a in ((-18, 440, .3), (56, 424, -.2), (118, 446, .9))]
    for i, (X, Y, d, s) in enumerate(((846, 652, 300, 1.25), (872, 668, 305, 1.0), (900, 660, 312, 1.1), (884, 690, 298, 1.3), (922, 684, 318, .9), (830, 690, 292, 1.35), (640, 700, 285, 1.3), (662, 716, 288, 1.1), (1040, 470, 420, 1.5), (1062, 462, 426, 1.4)) if birds else ()):          # 瀑布边的白鸟
        q = d / WIDE_['F']; x, z = (X - 720) * q, WIDE_['CAM'] - (Y - WIDE_['HOR']) * q; a = rnd.uniform(-.7, .7); c, t = math.cos(a), math.sin(a); up = rnd.uniform(-.2, 1.1); P = lambda u, v, w: (x + (c * u - t * v) * s, d + (t * u + c * v) * s, z + w * s)
        for e in (-1, 1): g.add('white', [P(0, .45, 0), P(0, -.45, 0), P(e * 1.0, -.10, .55 * up), P(e * 1.0, .42, .55 * up)], [(0, 1, 2, 3)]); g.add('white', [P(e * 1.0, .42, .55 * up), P(e * 1.0, -.10, .55 * up), P(e * 2.2, -.45, .25 * up)], [(0, 1, 2)])
        g.add('white', [P(-.16, .5, 0), P(.16, .5, 0), P(.14, -.9, -.05), P(-.14, -.9, -.05)], [(0, 1, 2, 3)])
    g.put(M, '聚落'); [link(o) for o in flags(M)]
def flags(M):
    out = []; g = G()
    for k, (cx, top, w, h, d) in FLAG.items():
        x, d, z, w, h = flag_at(k); r = np.random.default_rng(sum(map(ord, k))); nu, nv = 60, 120; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); ph = r.uniform(0, 6, 4); fold = (.030 + .045 * v) * w * np.sin(u * 17 + ph[0] + 1.3 * np.sin(v * 2 + ph[1])) + .05 * w * v * np.sin(u * 6.5 + ph[2] - v * 2.2) + .14 * w * v ** 1.5 * np.sin(v * 3.6 + ph[3]); X = x + (u - .5) * w * (1 - .05 * v) + .03 * w * np.sin(v * 3 + ph[1]) * v; Y = d + fold - .06 * w; Z = z - v * h
        me = bpy.data.meshes.new('旗' + k); I = np.arange(nu * nv).reshape(nv, nu); f = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], f.tolist()); me.update(); uv = me.uv_layers.new(name='uv'); L = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', L); uv.data.foreach_set('uv', np.stack([u.reshape(-1)[L], 1 - v.reshape(-1)[L]], 1).reshape(-1).astype(np.float32)); [setattr(p, 'use_smooth', True) for p in me.polygons]
        n = N('旗' + k); im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(str(OUT / f'flag_{k}.png')); uvn = n.new('ShaderNodeUVMap', uv_map='uv'); n.t.links.new(uvn.outputs[0], im.inputs[0]); c = im.outputs[0]; n.done(c, .85, spec=.1); t = n.new('ShaderNodeBsdfTranslucent'); n.set(t.inputs[0], c); m = n.new('ShaderNodeMixShader'); m.inputs[0].default_value = .38; n.t.links.new(n.b.outputs[0], m.inputs[1]); n.t.links.new(t.outputs[0], m.inputs[2]); tr = n.new('ShaderNodeBsdfTransparent'); m2 = n.new('ShaderNodeMixShader'); n.set(m2.inputs[0], im.outputs[1]); n.t.links.new(tr.outputs[0], m2.inputs[1]); n.t.links.new(m.outputs[0], m2.inputs[2]); o = next(e for e in n.t.nodes if e.type == 'OUTPUT_MATERIAL'); n.t.links.new(m2.outputs[0], o.inputs[0]); me.materials.append(n.m); out.append(bpy.data.objects.new('旗' + k, me))
        b = w * .60; s = max(.35, w * .022); g.tube('post', [(x - b, d, z + s), (x - b * .4, d, z + s * .7), (x + b * .4, d, z + s * .8), (x + b, d, z + s * 1.1)], s, 8); back = w * .9
        for e in (-.52, -.18, .18, .52): g.tube('pale', [(x + e * w, d, z + s), (x + e * w * .9, d + back * .5, z + w * .55), (x + e * w * .8, d + back, z + w * .62)], s * .28, 5)
        for i in range(9): e = (i / 8 - .5) * w * .96; g.tube('white', [(x + e, d - s, z - .2), (x + e, d - s * .4, z + s * 1.6), (x + e, d + s, z + s)], s * .22, 5)
    g.put(M, '旗杆'); return out

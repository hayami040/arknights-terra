"""路口：柏油、标线、路缘石、人行道，街上的灯、红绿灯、铁柱、石球、伞、车、行人。照 Avg_bg_56_g1（大街）和 g5（法院门前）。"""
import math, random
from kit import G
R, ROAD = 9.2, -.16                             # 半条街宽；路面比人行道低多少

def ground(OUT):
    g = G(); g.quad('asphalt', (-260, -260, ROAD), (260, -260, ROAD), (260, 260, ROAD), (-260, 260, ROAD)); L = ROAD + .006
    f = lambda k, x0, y0, x1, y1, z=L: g.quad(k, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
    for sx in (-1, 1):
        for sy in (-1, 1): a, b = sx * R, sx * 230; c, d = sy * R, sy * 230; g.box('walk', min(a, b), min(c, d), -.3, max(a, b), max(c, d), 0)
    # 路缘石：一块块接起来，路口是圆角
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(34):
                t = R + 2.6 + i * 2.4
                g.box('curb@.03', min(sx * t, sx * (t + 2.34)), min(sy * (R - .02), sy * (R + .42)), -.3, max(sx * t, sx * (t + 2.34)), max(sy * (R - .02), sy * (R + .42)), .035); g.box('curb@.03', min(sx * (R - .02), sx * (R + .42)), min(sy * t, sy * (t + 2.34)), -.3, max(sx * (R - .02), sx * (R + .42)), max(sy * t, sy * (t + 2.34)), .035)
            c = (sx * (R + 2.6), sy * (R + 2.6)); n = 6; P = lambda r, q: (c[0] - sx * r * math.cos(q), c[1] - sy * r * math.sin(q))
            for i in range(n):
                q0, q1 = [math.pi / 2 * (i + e) / n for e in (.02, .98)]; V = [P(2.62, q0), P(2.62, q1), P(2.18, q1), P(2.18, q0)]; V = V if sx * sy > 0 else V[::-1]; g.hull('curb@.03', V, -.3, .035)
            q = [P(2.62, math.pi / 2 * i / 8) for i in range(9)]; corner = (sx * R, sy * R); V = [corner] + q; V = V if sx * sy < 0 else V[::-1]; g.add('asphalt', [(x, y, .002) for x, y in V], [tuple(range(len(V)))])
    # 斑马线、停止线、车道线
    for sg in (-1, 1):
        for i in range(9): u = -R + 1.35 + i * (2 * R - 2.7) / 9; w = (2 * R - 2.7) / 9 * .56; f('line', u, min(sg * 10.4, sg * 14.0), u + w, max(sg * 10.4, sg * 14.0)); f('line', min(sg * 10.4, sg * 14.0), u, max(sg * 10.4, sg * 14.0), u + w)
        f('line', min(0, -sg * (R - .8)), min(sg * 15.2, sg * 15.75), max(0, -sg * (R - .8)), max(sg * 15.2, sg * 15.75)); f('line', min(sg * 15.2, sg * 15.75), min(0, sg * (R - .8)), max(sg * 15.2, sg * 15.75), max(0, sg * (R - .8)))
        for i in range(24): t = 17.4 + i * 7.2; f('line', -.13, min(sg * t, sg * (t + 3.8)), .13, max(sg * t, sg * (t + 3.8)))
        for i in range(24):
            t = 54 + i * 7.2; f('line', min(sg * t, sg * (t + 3.8)), -.13, max(sg * t, sg * (t + 3.8)), .13)
        for e in (-1, 1): f('line', min(sg * 16.2, sg * 200), e * (R - 1.5) - .07, max(sg * 16.2, sg * 200), e * (R - 1.5) + .07); f('line', e * (R - 1.5) - .07, min(sg * 16.2, sg * 200), e * (R - 1.5) + .07, max(sg * 16.2, sg * 200))
    f('star', -56, -14, 56, 14, L + .004); f('word', -56, -14, 56, 14, L + .003)
    # 井盖、雨水口
    for x, y in ((5.2, 6.1), (-5.6, -4.4), (-26, 5.6), (24.5, -5.2), (4.4, -26), (-4.7, 30)): g.lathe('iron', x, y, [(.52, L), (.52, L + .012), (.44, L + .016), (.40, L + .010)], 20)
    for x, y, a in ((-17, 8.75, 0), (17, -8.75, 0), (8.75, 18, 1), (-8.75, -18, 1), (40, 8.75, 0), (-44, -8.75, 0)):
        for i in range(7): u = -.9 + i * .3; g.cbox('iron', x + (u if not a else 0), y + (u if a else 0), L, .16 if not a else .62, .62 if not a else .16, .02)
    return g

LAMPS, HEADS = [], []                           # 夜里要真的发光的：路灯、车头灯
def lamp(g, x, y, h=5.6):
    """g5 门前那种单头铁灯：花盆形的底，细杆，上大下小的四面玻璃罩"""
    LAMPS.append((x, y, h)); g.lathe('iron', x, y, [(.36, 0), (.36, .18), (.24, .34), (.27, .70), (.17, 1.0), (.11, 1.3), (.085, h - 1.5), (.14, h - 1.42), (.08, h - 1.34), (.10, h - 1.1), (.20, h - 1.02)], 12)
    g.cbox('bulb', x, y, h - 1.0, .34, .34, .72, 0, 1.55); g.cbox('iron', x, y, h - .28, .66, .66, .07); g.cbox('iron', x, y, h - .21, .60, .60, .30, 0, .25); g.lathe('iron', x, y, [(.05, h + .09), (.07, h + .16), (.01, h + .34)], 8)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): g.tube('iron', [(x + a * .18, y + b * .18, h - 1.0), (x + a * .28, y + b * .28, h - .27)], .028, 5)

def signal(g, x, y, dx, dy, go='green'):
    """g1 那盏黄壳红绿灯：立柱、一根往外弯出去的臂，拉两根细索"""
    L = 7.2; H = 7.0; g.lathe('iron', x, y, [(.34, 0), (.34, .5), (.20, .7), (.14, 2.0), (.12, H + 1.6), (.03, H + 1.9)], 12); P = [(x + dx * L * t, y + dy * L * t, H - .9 + 2.3 * math.sin(t * math.pi * .56)) for t in [i / 12 for i in range(13)]]; g.tube('iron', P, [.13 - .06 * i / 12 for i in range(13)], 8)
    for t in (5, 9): g.tube('iron', [(x, y, H + 1.5), P[t]], .022, 4)
    ex, ey, ez = P[-1]; w = .52; g.cbox('signal@.05', ex, ey, ez - 1.95, w, w, 1.7); g.cbox('signal@.03', ex, ey, ez - .27, .3, .3, .2)
    for i, c in enumerate(('red', 'amber', 'green')):
        z = ez - .52 - i * .54
        for a, b in ((dy, dx), (-dy, -dx), (0, -1)): n = math.hypot(a, b) or 1; a, b = a / n, b / n; cx, cy = ex + a * (w / 2 + .01), ey + b * (w / 2 + .01); g.tube(c + ('on' if c == go else ''), [(cx, cy, z), (cx + a * .03, cy + b * .03, z)], .17, 12); g.tube('signal', [(cx, cy, z + .10), (cx + a * .28, cy + b * .28, z + .16)], [.19, .17], 10) if c != go else None
    g.cbox('signgreen', x + dx * 1.3, y + dy * 1.3 - .02, 3.9, 1.9 if dx else .08, .08 if dx else 1.9, .42)

def parasol(g, x, y, r):
    g.tube('iron', [(x, y, 0), (x, y, 2.5)], .045, 6); n = 8; a0 = r.random(); Q = lambda q, z: [(x + q * math.cos(a0 + 2 * math.pi * i / n), y + q * math.sin(a0 + 2 * math.pi * i / n), z) for i in range(n)]; g.loft('cloth', [Q(1.62, 2.02), Q(1.60, 2.22), Q(.75, 2.72), Q(.05, 2.98)]); g.lathe('tablecloth', x, y, [(.52, .30), (.50, .74), (.48, .76)], 14)
    for i in range(3): q = a0 + 2.1 * i; u, v = x + 1.02 * math.cos(q), y + 1.02 * math.sin(q); g.cbox('iron', u, v, .40, .42, .42, .06, q); g.cbox('iron', u + .2 * math.cos(q), v + .2 * math.sin(q), .44, .06, .42, .48, q)

def car(g, x, y, a, body, taxi=False, long=1.0):
    """老派方头轿车：车身、收进去的座舱、玻璃、轮子、灯"""
    h = G(); L, Wd = 4.9 * long, 1.92; prof = [(-.5, .34), (-.5, .82), (-.40, .92), (.18, .94), (.44, .86), (.5, .74), (.5, .34)]; h.loft(body + '@.10', [[(px * L, s * Wd / 2 * (1 if pz < .85 else .96), pz) for px, pz in prof] for s in (1, -1)])
    cab = [(-.36, .92), (-.27, 1.44), (.03, 1.47), (.17, .94)]; h.loft('glass@.04', [[(px * L, s * (Wd / 2 - .10 - (.17 if pz > 1.2 else 0)), pz) for px, pz in cab] for s in (1, -1)]); h.loft(body + '@.05', [[(px * L, s * (Wd / 2 - .26), pz) for px, pz in ((-.275, 1.43), (-.268, 1.50), (.022, 1.53), (.035, 1.46))] for s in (1, -1)])
    for px in (-.12,): h.box(body, px * L - .06, -Wd / 2 + .09, .9, px * L + .06, Wd / 2 - .09, 1.46)
    for px in (-.31, .30):
        for s in (-1, 1): h.tube('tyre', [(px * L, s * (Wd / 2 - .20), .34), (px * L, s * (Wd / 2 + .02), .34)], .34, 14); h.tube('chrome', [(px * L, s * (Wd / 2 + .0), .34), (px * L, s * (Wd / 2 + .035), .34)], .17, 10)
    for s in (-1, 1): h.box('head', L / 2 - .02, s * .66 - .2, .60, L / 2 + .02, s * .66 + .2, .78); h.box('tail', -L / 2 - .02, s * .70 - .16, .62, -L / 2 + .02, s * .70 + .16, .78)
    h.box('chrome@.03', L / 2 - .03, -Wd / 2 + .05, .38, L / 2 + .10, Wd / 2 - .05, .52); h.box('chrome@.03', -L / 2 - .10, -Wd / 2 + .05, .38, -L / 2 + .03, Wd / 2 - .05, .52)
    if taxi: h.cbox('taxisign@.02', -.12 * L, 0, 1.53, .28, .74, .22); [h.box('tyre', i * .24 - 1.2, s * (Wd / 2 + .004) - .004, .66, i * .24 - 1.08, s * (Wd / 2 + .004) + .004, .78) for i in range(10) for s in (-1, 1)]
    c, t = math.cos(a), math.sin(a); HEADS.append((x + c * (L / 2 + .15), y + t * (L / 2 + .15), a))
    for k, (V, F) in h.d.items(): g.add(k, [(x + px * c - py * t, y + px * t + py * c, ROAD + pz) for px, py, pz in V], F)

def person(g, x, y, a, coat, r, z=0.0, hat=True):
    """路人：大衣、肩、头、帽子，只有二十来像素高"""
    c, t = math.cos(a), math.sin(a); E = lambda q, w, d: [(x + (w * math.cos(u) * -t + d * math.sin(u) * c), y + (w * math.cos(u) * c + d * math.sin(u) * t), z + q) for u in [2 * math.pi * i / 10 for i in range(10)]]; st = r.uniform(.12, .24)
    for s in (-1, 1): g.tube('trouser', [(x + c * st * s, y + t * st * s, z), (x - t * .10 * s, y + c * .10 * s, z + .72)], .085, 6)
    g.loft(coat, [E(.48, .27, .20), E(.95, .22, .15), E(1.38, .26, .15), E(1.50, .12, .10)]); g.lathe('skin', x, y, [(.05, z + 1.46), (.10, z + 1.55), (.11, z + 1.64), (.07, z + 1.74)], 8)
    if hat: g.lathe('hat', x, y, [(.21, z + 1.70), (.21, z + 1.72), (.12, z + 1.73), (.11, z + 1.84), (.02, z + 1.86)], 10)

def furniture(court_front):
    g = G(); r = random.Random(5)
    for i in range(-6, 8):
        x = 17 + i * 13.5 if i >= 0 else -17 + (i + 1) * 13.5
        (lamp(g, x, R + 1.7) if not any(a < x < b for a, b in ((-56, -35), (-110, -80), (36, 58))) else None)      # 机构名落的地方不立灯; lamp(g, x + 5, -R - 1.7)
    for i in range(-3, 4):
        y = (27 + i * 15) if i >= 0 else (-27 + (i + 1) * 15)
        for s in (-1, 1): lamp(g, s * (R + 1.5), y + s * 3)
    for sx in (-1, 1):
        for sy in (-1, 1): lamp(g, sx * (R + 1.5), sy * (R + 4.6))                 # 路口四角各一盏
    signal(g, R + 1.6, -R - 6.4, -1, 0); signal(g, -R - 1.6, R + 6.4, 1, 0)
    # 法院门前：石球连着一道矮石凳，一排细铁柱，橙色的箱子
    for x in (-74, -65.7, -57.4, -33.6, -25.3, -17.0): g.lathe('ball', x, R + 3.4, [(.40, 0), (.42, .16), (.30, .2)] + [(.78 * math.sin(q), .94 - .78 * math.cos(q)) for q in [.35 + 2.75 * j / 9 for j in range(10)]], 20)
    for x in (-74, -65.7, -33.6, -25.3): g.box('ball@.04', x + 1.2, R + 3.15, .42, x + 7.1, R + 3.65, .60); [g.cbox('ball@.03', x + q, R + 3.4, 0, .5, .44, .42) for q in (1.9, 6.4)]      # 正中空出来：台阶的入口，机构名也落在这块平地上
    for x in [-75 + i * 5.4 for i in range(4)] + [-32.2 + i * 5.4 for i in range(4)]: g.lathe('iron', x, R + .85, [(.07, 0), (.07, .92), (.10, .94), (.10, 1.02), (.03, 1.08)], 8)
    g.cbox('orange@.06', -19.5, R + 3.0, 0, .9, .8, 1.5); g.cbox('orange@.06', 13.6, -R - 3.6, 0, .9, .8, 1.5)
    for i in range(5): parasol(g, 15.2 + i * 3.9, -R - 4.4 - .5 * (i % 2), r)
    for i in range(3): g.cbox('planter@.05', 14 + i * 7.2, -R - 1.5, 0, 2.6, .8, .7); [g.lathe('leaf', 14 + i * 7.2 - 1.0 + q * .5, -R - 1.5 + r.uniform(-.1, .1), [(.30, .66), (.38, .9), (.22, 1.15 + r.random() * .2), (.03, 1.3)], 7) for q in range(5)]
    # 排水沟（g5 广场上那条铁篦子）
    for i in range(110): g.cbox('iron', -76 + i * .55, court_front - 1.5, .0, .30, .7, .012)
    # 车、行人
    car(g, 4.7, -31, math.pi / 2, 'taxi', True); car(g, -4.7, 27, -math.pi / 2, 'black'); car(g, -4.7, -62, -math.pi / 2, 'black'); car(g, 4.8, 82, math.pi / 2, 'cream'); car(g, 36, 6.6, math.pi, 'black', long=1.18); car(g, 43.4, 6.6, math.pi, 'black', long=1.18); car(g, 50.8, 6.6, math.pi, 'black', long=1.18); car(g, -60, -4.6, 0, 'cream'); car(g, -66, 5.6, math.pi, 'black'); car(g, 112, -4.6, 0, 'grey'); [car(g, -117.0 + i * 5.7, 7.5, 0, k) for i, k in enumerate(('black', 'grey', 'cream', 'black', 'grey', 'black', 'cream'))]; car(g, -43.6, -64.5, 1.45, 'black')
    coats = ('coat1', 'coat2', 'coat3', 'coat4')
    for x, y, a, z in ((-11.8, 2.4, 1.5, ROAD), (-12.6, 4.9, 1.5, ROAD), (3.4, 12.0, 0, ROAD), (-2.2, -12.1, 3.1, ROAD), (12.1, -3.6, -1.6, ROAD), (-22, 12.2, .2, 0), (-24.2, 12.6, .1, 0), (-60.5, 11.6, 3.0, 0), (24, 13.2, 3.1, 0), (33.5, -12.0, 0, 0), (13.2, 15.2, .8, 0), (-13.4, -14.6, 2.2, 0), (-47.5, 17.5, 1.2, .9), (-37, 19.2, -1.9, 1.75), (-36.0, 19.3, -1.6, 1.75), (-68, 13.8, .4, 0)): person(g, x, y, a, r.choice(coats), r, z, r.random() < .7)
    return g

def walkers(g, off={}):
    """别处的行人：剧场门口、市政厅、车行、裁缝店、营地、街角。off 是竖窗里各家搬了多远，站在门口的人跟着搬"""
    r = random.Random(17); coats = ('coat1', 'coat2', 'coat3', 'coat4')
    for x, y, a in ((-32.2, -68.6, 1.5), (-31.2, -68.8, 1.6), (-28.4, -67.4, 1.4), (-26.2, -69.4, 2.4), (-35.5, -69.6, .6), (-99.5, 14.6, 1.5), (-90.2, 14.2, 1.7), (-87.6, 12.2, 3.0), (-106.5, 13.4, .1), (27.5, 14.6, 1.4), (44.2, 15.0, 1.6), (45.3, 14.8, 1.5), (62.0, 12.6, 3.1), (68.4, 14.2, .2), (28.4, -42.6, 1.5), (34.0, -41.8, 1.6), (41.8, -43.0, .3), (48.2, -46.6, 2.8), (55.0, -44.0, 1.5), (66.2, -45.4, 0), (-41.2, -40.6, 2.6), (-46.8, -39.8, .4), (-45.2, -66.2, 1.2), (-14.8, -28.4, 1.5), (-14.2, -39.6, -1.5), (-13.8, -50.6, 1.5), (14.6, -29.8, -1.5), (15.4, -48.6, 1.5), (14.0, 33.6, 1.5), (15.2, 44.0, -1.5), (-93.2, -38.8, .3), (-86.4, -38.2, 2.9), (-90.2, -40.6, 1.5), (-74.2, -36.0, 2.2)):
        dx, dy = off.get('city' if x < -80 and y > 10 else 'truck' if x < -70 and -45 < y < -20 else 'band' if x < 0 and y < -66 else '', (0, 0))
        person(g, x + dx, y + dy, a, r.choice(coats), r, .06 if x < -68 and y < -17 else 0, r.random() < .6)

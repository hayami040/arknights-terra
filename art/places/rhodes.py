"""罗德岛本舰。照《大地巡旅》6 章 58 页（侧面）、60 页（俯视）量的：长 60、宽 30、甲板高 11，一单位合 10 米。船头朝 -X，左舷在 -Y。
船头：悬空架子里一根粗圆柱；两块平顶机库；长甲板；船尾白圆顶；左舷一条跑道；两侧成排履带；一道橙红灯带；黄色天线。"""
import math, random
from mathutils import Vector, Matrix

class Pile:
    def __init__(s): s.d = {}
    def add(s, v, f, m): V, F = s.d.setdefault(m, ([], [])); n = len(V); V.extend(v); F.extend([tuple(i + n for i in q) for q in f])
    def box(s, x0, x1, y0, y1, z0, z1, m, tx=0, ty=0):
        """tx、ty：上面往里收多少"""
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0 + tx, y0 + ty, z1), (x1 - tx, y0 + ty, z1), (x1 - tx, y1 - ty, z1), (x0 + tx, y1 - ty, z1)]
        s.add(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    def bar(s, p, q, w, m):
        p, q = Vector(p), Vector(q); d = (q - p).normalized(); a = d.cross(Vector((0, 0, 1))); a = a.normalized() if a.length > .01 else Vector((1, 0, 0)); b = d.cross(a)
        v = [c + a * i * w / 2 + b * j * w / 2 for c in (p, q) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.add(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], m)
    def tube(s, x, y, z0, z1, r, m, r1=None, n=28):
        r1 = r if r1 is None else r1; a = [2 * math.pi * i / n for i in range(n)]
        s.add([(x + r * math.cos(t), y + r * math.sin(t), z0) for t in a] + [(x + r1 * math.cos(t), y + r1 * math.sin(t), z1) for t in a], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m)

def build(K):
    P = Pile(); R = random.Random(3)
    # 底盘和下层：船头那截低平的裙板一直伸到最前面
    P.box(-30, -14, -9, 9, .7, 4.0, 'dark', .3, .2); P.box(-22, 28.5, -10.4, 10.4, 1.6, 5.6, 'dark'); P.box(-28.5, 29, -10.9, 10.9, 3.7, 4.3, 'edge')
    # 履带：两侧各七组，斜撑连着船身，底下露一点暖光
    for sy in (-1, 1):
        for i, x in enumerate((-19, -12.4, -5.6, 1.2, 8, 15.4, 25)):
            y = sy * 12.6; P.box(x - 2.5, x + 2.5, y - 1.5, y + 1.5, 0, 1.9, 'track', .7, .1); P.box(x - 1.7, x + 1.7, y - 1.1, y + 1.1, 1.9, 2.7, 'dark'); [P.bar((x + q, y, 2.6), (x + q * 2.0, sy * 10.2, 5.2), .55, 'edge') for q in (-1.1, 1.1)]
            if i in (1, 2, 3, 5): P.box(x - 1.2, x + 1.2, y + sy * 1.45 - .1, y + sy * 1.45 + .12, .3, 1.5, 'warm')
    # 主船身：中段甲板，两舷各抬一道厚边
    P.box(-14, 13, -10.6, 10.6, 5.6, 10.0, 'hull', 0, .25); P.box(-14, 13, -8.6, 8.6, 10.0, 10.25, 'deck')
    for sy in (-1, 1):
        a, b = sorted((sy * 8.6, sy * 10.8)); P.box(-14.2, 13.4, a, b, 10.0, 11.1, 'hull', 0, .1)
        for x in range(-13, 13, 4): P.box(x, x + 2.7, sy * 10.62 - .12, sy * 10.62 + .12, 6.6, 8.6, 'dark')                                       # 舷侧的凹板
        for x in range(-12, 13, 2):
            if R.random() < .62: P.box(x, x + .5, sy * 10.72 - .1, sy * 10.72 + .1, 9.0, 9.35, 'win')
        P.box(-29, 6, sy * 10.95 - .14, sy * 10.95 + .14, 3.95, 4.5, 'line')                                                                  # 橙红灯带
        # 船头两块平顶机库
        a, b = sorted((sy * 3.8, sy * 10.8)); P.box(-23.2, -14.2, a, b, 5.0, 10.6, 'hull', .15, .15); P.box(-22.7, -14.7, a + .5, b - .5, 10.6, 11.0, 'roof'); [P.box(-22.6 + j * 2.6, -22.45 + j * 2.6, a + .5, b - .5, 11.0, 11.06, 'dark') for j in range(1, 3)]; P.box(-23.5, -23.1, a + .8, b - .8, 6.0, 9.4, 'dark')
        P.box(-15.9, -14.9, a + 1.2, a + 1.7, 11.0, 11.3, 'lamp')
        # 悬空架子的两根长梁
        P.box(-27.6, -9.5, sy * 3.0 - .5, sy * 3.0 + .5, 9.6, 10.8, 'dark'); P.bar((-26, sy * 3, 9.6), (-21, sy * 3, 4.4), .7, 'dark')
    for x in range(-25, -10, 2): P.bar((x, -2.6, 10.2), (x, 2.6, 10.2), .38, 'edge')
    P.bar((-14.4, -2.5, 10.9), (-10.0, 2.5, 10.9), .32, 'yellow'); P.bar((-14.4, 2.5, 10.9), (-10.0, -2.5, 10.9), .32, 'yellow'); P.box(-10, -9.2, -3.6, 3.6, 9.6, 11.4, 'dark')
    # 船头的横梁和圆柱
    P.box(-27.6, -26.6, -10.4, 9.6, 9.7, 10.5, 'dark'); P.box(-29.0, -28.4, -8.0, 8.0, 9.9, 10.3, 'edge'); P.tube(-28.0, 0, 4.6, 12.8, 1.55, 'hull'); P.tube(-28.0, 0, 12.8, 13.4, 1.85, 'edge'); P.tube(-28.0, 0, 9.4, 10.0, 1.62, 'line'); P.tube(-28.0, 0, 4.0, 5.2, 1.95, 'edge')
    for j in range(4): P.box(-29.6, -28.8, -6.8 + j * .95, -6.4 + j * .95, 9.9, 11.0, 'lamp' if j % 2 else 'edge')
    # 甲板上的东西：停机坪、集装箱、炮位、线
    P.box(6.3, 10.3, 2.0, 4.1, 10.26, 10.32, 'yellow'); P.box(6.5, 10.1, 2.2, 3.9, 10.32, 10.36, 'dark'); [P.box(a, a + 1.2, 2.85, 3.25, 10.36, 10.40, 'white') for a in (6.8, 8.6)]
    for x, y in ((-3.5, -6), (3.6, -6.2), (-.4, 7.0)): [P.box(x + i * .75, x + i * .75 + .6, y + j * .75, y + j * .75 + .6, 10.25, 10.85, 'crate') for i in range(3) for j in range(3)]
    for x, y in ((6.2, -5.4), (8.0, 7.6)): P.tube(x, y, 10.25, 11.1, 1.15, 'hull'); P.bar((x, y, 11.2), (x - 3.0, y - .6, 11.8), .32, 'edge')
    for y in (-2.4, .6): P.box(-6, 8, y, y + .14, 10.26, 10.30, 'white')
    for _ in range(34): x, y = R.uniform(-12, 11), R.uniform(-8, 8); a, b, c = R.uniform(.5, 1.7), R.uniform(.4, 1.2), R.uniform(.25, .9); P.box(x, x + a, y, y + b, 10.25, 10.25 + c, R.choice(('hull', 'edge', 'roof')))
    # 船尾：台阶一样叠上去，正中白圆顶，最后一根立柱
    P.box(12, 29.6, -10.6, 10.6, 5.2, 9.8, 'hull', 0, .2); P.box(28.4, 30, -8.6, 8.6, 6.8, 10.4, 'hull'); P.box(12.6, 28.8, -9.8, 9.8, 9.8, 11.2, 'hull', .3, .3); P.box(14, 26.8, -7.2, 7.2, 11.2, 12.2, 'roof', .4, .4)
    P.tube(21.8, 0, 12.2, 15.2, 2.55, 'hull'); P.tube(21.8, 0, 15.2, 15.6, 2.3, 'white', 2.1); P.box(18.6, 25, -3.3, -2.8, 12.2, 13.8, 'dark'); P.box(18.6, 25, 2.8, 3.3, 12.2, 13.8, 'dark'); P.box(28.4, 29.3, -.6, .6, 10.4, 15.0, 'dark'); P.box(13.2, 17.6, -4.6, 4.6, 12.2, 13.0, 'hull', .3, .3); P.bar((13.4, -3, 13.2), (9.6, -3.4, 13.6), .4, 'edge'); P.bar((25.2, 1.8, 13), (28, 2.6, 13.8), .5, 'edge')
    for y in (-8.4, -5.6, 5.0, 7.8): P.box(15 + R.random() * 6, 19 + R.random() * 6, y, y + .9, 11.2, 12.0, 'edge')
    for i in range(9): P.box(14 + i * 1.6, 14.7 + i * 1.6, -10.72, -10.5, 8.0, 8.4, 'win')
    # 左舷的跑道，比主甲板低一截
    P.box(-17, 14, -15.4, -11.0, 5.2, 7.2, 'hull', 0, .2); P.box(-3, 13.4, -14.6, -11.8, 7.2, 7.28, 'track'); [P.box(-2 + i * 2.6, -.6 + i * 2.6, -13.28, -13.12, 7.28, 7.32, 'white') for i in range(6)]; [P.box(-16.4, -4, y, y + .12, 7.2, 7.27, 'yellow') for y in (-14.4, -12.0)]; P.tube(-7.6, -13.2, 7.2, 7.3, 1.1, 'yellow'); P.tube(-7.6, -13.2, 7.3, 7.34, .85, 'track')
    P.box(-17, 14, -15.55, -15.35, 6.1, 6.4, 'line')
    # 天线：两根黄的、几根黑的，船尾上空一只系着缆绳的信标
    P.bar((-17, -7.6, 11), (-17, -7.6, 18.6), .34, 'yellow'); P.bar((-13.6, -10.4, 8.6), (-13.6, -10.4, 13.4), .30, 'yellow'); P.bar((16, 3.4, 12), (16, 3.4, 16.8), .18, 'dark'); P.bar((21.8, 0, 15.6), (21.8, 0, 17.2), .18, 'dark'); P.box(-7, -6.4, -8, -7.4, 11, 11.8, 'yellow')
    P.tube(16.6, -1, 18.4, 22.0, .62, 'yellow'); P.tube(16.6, -1, 22.0, 22.5, .72, 'dark'); [P.bar((16.6, -1, 18.8), (16.6 + math.cos(t), -1 + math.sin(t), 17.5), .28, 'yellow') for t in (0, 2.1, 4.2)]
    c = [Vector((16.6, -1, 17.8)), Vector((17.4, -1, 15.6)), Vector((18.2, -.8, 13.6)), Vector((19.4, -.6, 13.2))]; [P.bar(a, b, .16, 'dark') for a, b in zip(c, c[1:])]
    M = {'hull': K.paint('舰_身', '#6d7073', .62, .10, .5, .4), 'roof': K.paint('舰_顶', '#8b8a88', .66, .08, .6, .35), 'deck': K.paint('舰_甲板', '#5a5d61', .7, .12, .7, .3), 'dark': K.paint('舰_暗', '#2c2f33', .6, .1, .8, .4), 'edge': K.paint('舰_边', '#4a4e53', .5, .1, .8, .5), 'track': K.paint('舰_履带', '#1d1f22', .8, .1, 1, .2), 'crate': K.paint('舰_箱', '#a8702c', .7, .15, 1, .3),
         'yellow': K.paint('舰_黄', '#f2c230', .5, .04, 1, .4, emit=.55), 'white': K.paint('舰_白', '#eceae4', .5, .04, 1, .4, emit=.25), 'line': K.glow('舰_灯带', '#ff5a26', 5.0), 'warm': K.glow('舰_履带光', '#ffb050', 7.0), 'win': K.glow('舰_窗', '#ffd08a', 4.0), 'lamp': K.glow('舰_灯', '#ffd24a', 3.0)}
    return K.group('罗德岛', [K.mesh('罗德岛_' + n, v, f, M[n]) if hasattr(K, 'mesh') else None for n, (v, f) in P.d.items()])

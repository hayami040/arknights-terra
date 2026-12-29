"""罗德岛脚下的荒地：船北那个陷到海平面下的小坑填平；船脚抹平；很低的长沙垄；船后一条压平的宽道；船边棱角分明的黑褐碎岩。山、江、海岸、版图不动，也不加山和水。
船身坐标 (X, Y)：X 船头 -1、船尾 +1，Y 负是左舷；1 = 船的半径。"""
import numpy as np


def ship(g):
    """每个格子在船身坐标里的位置"""
    q = g.L['cities']['ship']; a = np.radians(q.get('rot', 0)); dx, dy = (g.xx - q['at'][0]) / q['r'], -(g.yy - q['at'][1]) / q['r']; return dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)


def before(g):
    """坑：远景的水陆数据记作陆地，只是高度陷下去了，抬到和四周一样"""
    pit = g.spot(809, 559.5, 9, 9, 4) * (g.d > 0); lift = np.maximum(g.H, 2.5 * g.V); g.H = g.H + (lift - g.H) * np.clip(pit * 1.3, 0, 1)


def shape(g):
    X, Y = ship(g); r, n = g.ramp, g.noise; plain = (1 - r(g.hill, .04, .26)) * (1 - r(g.pl, .05, .4)) * g.land
    # 船脚：抹成一块平地，边上慢慢接回去
    foot = (1 - r(np.abs(X), 1.0, 1.22)) * (1 - r(np.abs(Y), .56, .80)); q = g.L['cities']['ship']; z0 = float(np.percentile(g.H[(np.abs(X) < .9) & (np.abs(Y) < .45)], 60)); g.H = g.H + (z0 - g.H) * foot
    # 船后压出来的道：两条履带各压一道，边缘散，越往后越被风埋掉
    wob = n(.05, 21, 3) * .05; t = X - 1.0; keep = r(t, -.15, .05) * (1 - r(t, .85, 1.75)); lane = lambda c, w: 1 - r(np.abs(Y + wob * r(t, 0, 1) - c), w * .72, w * 1.25); tr = np.clip(np.maximum(lane(-.36, .13), lane(.42, .13)) + lane(.03, .55) * .45, 0, 1) * keep * plain
    # 沙垄：长、低，顺着东西向躺着，朝北那面缓、朝南那面陡，天光正好勾在垄顶上
    calm = (1 - foot) * (1 - tr); mask = plain * calm * (.45 + .55 * r(n(.014, 22, 2), -.6, .6)); g.dunes(mask, seed=23, a=(.24, .97), long=17., high=2.7); g.dunes(mask * r(n(.05, 27, 3), .1, .8) * .10, seed=26, a=(.10, .99), long=2.6, high=1.0)
    g.H = g.H - tr * .22 * g.S
    # 履带板的印子：横在道上，浅浅的
    g.H = g.H + tr * (lane(-.36, .11) + lane(.42, .11)) * np.sin(X * 36 * 2.1 + wob * 9) * .05 * g.S
    h1, h2 = g.blur(g.H, .45 * g.S), g.blur(g.H, 2.4 * g.S); crest = r((h1 - h2) / g.S, .12, .50) * (1 - foot)          # 垄顶：比四周高出来的那一窄条，给 paint.py 勾亮边
    # 碎岩：几处扎堆，方方正正切出来的块，越近船越大
    pile = np.zeros_like(g.H)
    for x, y, a, w in ((-1.26, .62, .17, 1.), (.45, -.88, .13, .85), (1.36, -.62, .15, .9), (-.30, -1.02, .13, .6), (.80, -.80, .10, .7)): pile = np.maximum(pile, w * np.exp(-(np.hypot(X - x, (Y - y) * 1.25) / a) ** 2))
    pile = pile * plain * (1 - foot * .85); on = r(pile + n(.09, 31, 4) * .30, .34, .62) * r(pile, .10, .25)
    def block(acc, dx, dy, k, s):
        """一块石头：五个斜面加一个歪的顶面围出来的多面体；k 是这块自己的随机数"""
        q = lambda i: (k * (11.3 + 7.7 * i)) % 1; size = .16 + .30 * q(9) ** 1.5; h = size * (.50 + .55 * q(8)) + (dx * (q(6) - .5) + dy * (q(7) - .8)) * 1.1
        for i in range(5): t = 6.283 * (i + .8 * q(i)) / 5; h = np.minimum(h, (size - dx * np.cos(t) - dy * np.sin(t)) * (1.3 + 2.4 * q(i + 10)))
        h = np.maximum(h, 0); return [h] if acc is None else [np.maximum(acc[0], h)]
    big = g.cells(block, .17, 33)[0] * r(on + pile * .6, .45, .75) * 8.6; mid = g.cells(block, .34, 34)[0] * r(on, .55, .9) * 3.6; small = g.cells(block, .95, 35)[0] * r(on + pile * .5, .55, 1.0) * 1.2; rock = np.maximum(np.maximum(big, mid), small) * .82; g.H = g.H + rock * g.S
    return dict(trail=tr, foot=foot, stone=r(rock, .04, .16), sand=plain * .6, crest=crest, smooth=plain * .85)

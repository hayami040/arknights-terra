"""卡兹戴尔自己的地貌：城脚抹平；湖和城之间的矮丘压低、盖灰；南边磨成平顶台地和竖直崖壁；北边东边的平原上有风刮出来的锈地、碎石；城的辙印。
山、湖、海岸的位置不动。照 docs/near-art/kazdel.md 第 4 节"""
import numpy as np


def pad(g, x, y, r, h, soft=3.5):
    """把城脚下抹成高 h 的平地，往外 soft 个单位过渡回原来的地势；水面不动"""
    q = np.hypot(g.xx - x, g.yy - y) + g.noise(.10, 131, 3) * .65; m = (1 - g.ramp(q, r, r + soft)) * g.ramp(g.d, .2, 1.8); g.H = g.H + (h - g.H) * m; g.mt = g.mt * (1 - m); return m


def before(g):
    xx, yy, ramp = g.xx, g.yy, g.ramp
    g.hills = ramp(xx, 837, 843) * (1 - ramp(xx, 872, 880)) * ramp(yy, 302, 309) * (1 - ramp(yy, 348, 354)) * ramp(g.d, .3, 2.5)          # 湖和城之间的矮丘
    g.south = ramp(yy + g.noise(.06, 141, 3) * 1.6, 349.5, 353.5) * ramp(g.d, .4, 2.2); g.old = g.blur(g.H, .8)                               # 南边断崖；留一份原来的地势当台地的底稿
    low = g.blur(g.H, 1.3) * .62 + .30; g.H = g.H + (low - g.H) * g.hills * .80; g.mt = g.mt * (1 - .55 * g.hills) * (1 - .80 * g.south)
    pad(g, 868, 337, 12.6, 1.35, 4.5)          # 移动城市
    pad(g, 820, 315, 6.2, .62, 2.6)            # 女妖河谷：湖西北岸的一小块谷底
    pad(g, 890.4, 356, 5.6, .85, 1.8)            # 疤痕商场的崖脚
    g.away = ramp(np.hypot(xx - 868, yy - 337), 12.5, 15.5); g.scar = 1 - ramp(np.hypot(xx - 890.2, yy - 356.2), 4.9, 6.3)


MESA = [(835.5, 357.6, 8.6, 3.5, -4, 3.0), (852.5, 360.4, 5.6, 2.5, 6, 2.3), (861.8, 354.6, 2.3, 1.5, 10, 1.9), (903.5, 351.8, 7.6, 3.5, -10, 2.5), (898.5, 363.4, 6.2, 2.0, 5, 2.2), (880.5, 363.9, 3.2, 1.2, -5, 1.3), (822.5, 353.0, 3.0, 2.0, 0, 1.6), (897., 286.5, 5.2, 1.7, -4, 1.3), (912.5, 291.5, 3.0, 1.3, 6, 1.1), (880., 281.5, 4.0, 1.5, 3, 1.3)]          # 中心 x、y，半长、半宽，转角，高：落在远景原来就高的那两片（x 827–868、892–915，y 352 以下）；最后三座是北边天边的小台地，只比平原高一点，沉在烟里


def mesas(g):
    """平顶台地：竖直的崖壁，壁上有竖沟，中间一道岩阶，脚下有碎石坡。照 Avg_bg_bg_laccolith"""
    ramp = g.ramp; base = .85 + g.noise(.06, 139, 4) * .22; T = base + 0; wall = 0 * T; top = 0 * T; wx, wy = g.noise(.055, 140, 4) * 1.5, g.noise(.055, 141, 4) * 1.1; flute = (g.noise(.24, 143, 2, True) - .5) * 1.25 + (g.noise(.70, 144, 2, True) - .5) * .18
    for x, y, rx, ry, a, h in MESA:
        a = np.deg2rad(a); u, v = (g.xx + wx - x) * np.cos(a) + (g.yy + wy - y) * np.sin(a), -(g.xx + wx - x) * np.sin(a) + (g.yy + wy - y) * np.cos(a); r = np.hypot(u / rx, v / ry); q = (1 - r) * (rx * ry) / np.maximum(np.hypot(ry * u / rx, rx * v / ry) / np.maximum(r, 1e-3), 1e-3)          # 大约是离崖边多远，里面为正
        s1 = ramp(q + flute * .55, -.10, .12); s2 = ramp(q + flute * .8 - .42, -.10, .12); skirt = ramp(q + flute * .4, -1.5, .1) ** 1.6 * .30 * h; t = base + np.maximum(skirt, h * (.46 * s1 + .54 * s2)); T = np.maximum(T, t); wall = np.maximum(wall, np.maximum(4 * s1 * (1 - s1), 4 * s2 * (1 - s2))); top = np.maximum(top, s2)
    T = np.minimum(T, g.blur(g.old, .8) + 3.3 * g.V)          # 总表定的：山最多比现有地形高 4（按远景的高度算，框小要乘 V）
    T = T + top * (g.noise(.12, 146, 4) * .10 + g.noise(.5, 147, 3) * .03); m = np.maximum(g.south, ramp(top + (T - base) * .5 * (g.yy < 300), .0, .25)) * (1 - g.scar) * ramp(g.d, .4, 2.2); g.H = g.H + (T - g.H) * m; g.top = top * m; return m, wall * m


def shape(g):
    xx, yy, ramp, S = g.xx, g.yy, g.ramp, g.S; m, wall = mesas(g); flat = (1 - ramp(g.hill, .06, .30)) * g.land * (1 - m); soft = np.clip(flat + g.hills * .6, 0, 1)
    # 风把灰刮走、露出锈土的地方：长条、边上有一道小坎
    n = g.noise(.060, 151, 5, a=.16, sx=.40, sy=1.5) + g.noise(.24, 152, 4, a=.16, sx=.5, sy=1.4) * .30; rust = ramp(n, .12, .24); g.H = g.H - rust * soft * (.13 + .09 * ramp(g.noise(.05, 165, 3), -.4, .6)) + (g.noise(.30, 153, 4, a=.16, sx=.5, sy=1.7) * .045 + g.noise(.05, 154, 3) * .22) * soft * g.away
    # 辙印：身后（东边）两条又宽又浅的压痕，边缘化开；城西一小段被灰盖住
    ruts = 0 * n; cle = 0 * n
    for y0 in (342.6, 346.2):
        c = y0 + (xx - 880) * .035 + np.sin((xx - 880) * .10) * .5; e = np.abs(yy - c + g.noise(.12, 155, 3) * .35); b = (1 - ramp(e, .45, 1.25)) * ramp(xx, 877, 881) * (.55 + .45 * ramp(g.noise(.07, 156, 3), -.5, .5)); ruts = np.maximum(ruts, b); cle = cle + b * np.sin((xx + (yy - c) * .3) * 2 * np.pi / .78)
        w = (1 - ramp(np.abs(yy - c + 3), .4, 1.2)) * ramp(xx, 846, 850) * (1 - ramp(xx, 853, 856)) * .35; ruts = np.maximum(ruts, w)
    g.H = g.H - ruts * g.land * .20 + cle * g.land * .035
    # 碎石：大小两档，崖脚和锈地多
    def fn(acc, dx, dy, r, s): d = np.hypot(dx, dy * 1.25); t = np.clip(1 - d / (.10 + .30 * r ** 3), 0, 1) ** .6 * (r > .35) * (.25 + r); return [t] if acc is None else [np.maximum(acc[0], t)]
    foot = np.clip(g.blur(wall, .7) * 2.4, 0, 1) * m; st = np.clip(foot + rust * soft * .30 + .05 * soft, 0, 1) * ramp(g.noise(.11, 157, 3), -.25, .5) * g.land * g.away * (1 - ruts); a, b = g.cells(fn, 1.1, 158)[0], g.cells(fn, 2.6, 159)[0]; stone = np.maximum(a * .30, b * .14) * st; g.H = g.H + stone
    # 湖边芦苇、平原上的枯草：只留个范围，颜色在 paint.py 里点
    reed = ramp(g.d, .1, .5) * (1 - ramp(g.d, 1.0, 2.6)) * ramp(g.noise(.22, 160, 3), -.25, .3); grass = soft * ramp(g.noise(.13, 161, 4), .34, .60) * ramp(g.noise(.9, 162, 2), -.05, .5) * g.away * (1 - ruts); g.H = g.H + reed * ramp(g.noise(2.2, 163, 2), 0, .6) * .16 * g.land + grass * ramp(g.noise(2.6, 164, 2), 0, .7) * .10
    return dict(rust=rust, soft=soft, mesa=m, top=g.top, wall=wall, ruts=ruts, stone=np.clip(stone * 5, 0, 1), reed=reed, grass=grass, hills=g.hills, smooth=0 * n)

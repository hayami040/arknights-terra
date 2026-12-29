"""汐斯塔的地貌。山、海岸、版图不动，只在现成的地形上加细节：
- 坐城的两处抹平（flat）：六边形、箱子地块脚下。搭城的人按这个高度搭的，别改
- 火山：东岸那座现成的小山，顶上挖口、坡上刻沟，口沿最高 17（按远景的高度写）
- 火山西脚的旧城：缓坡上留街道方格的浅痕
- 城西北的航道压痕、岸上的石板和草
- 火山南边海里几簇露头的礁石：剧情里广播劝人别去戏水，说海面下有暗礁和暗流（SL-2 小蓝孩/BEG）"""
import numpy as np
VX, VY = 538.3, 484.2          # 火山口的中心
RIM, FOOT, TOP = 4.3, 8.6, 17.0          # 口沿半径、山脚半径、口沿高
YARD = (513.6, 486.3, 5.0, 3.1, 7.2)          # 箱子地块：中心、东西半宽、南北半宽、台面多高
LANE = [(499, 501), (486, 489.5), (474, 480), (458, 470)]          # 移动城市走的航道，往西北出画
REEF = [(541.4, 497.4, .95, .85), (542.7, 497.8, .60, .55), (540.1, 498.3, .46, .36), (543.8, 499.1, .40, .30), (541.6, 498.9, .26, .20), (534.4, 500.9, .58, .48), (535.3, 501.3, .36, .30), (533.1, 501.8, .32, .22), (536.4, 502.3, .24, .16), (547.2, 503.0, .70, .56), (548.5, 503.9, .46, .36), (546.0, 504.4, .30, .20), (526.0, 496.7, .38, .30), (526.8, 497.2, .24, .16)]          # 礁石：x、y、半径、高
HUTS = [(540.4, 490.6, .55), (546.2, 489.6, .5)]          # 两处观测站
OLD = (529.0, 486.6, 4.0, 4.6, .22)          # 旧城：中心、东西和南北半宽、街道转多少弧度


def flat(g, k=1.0):
    """两处坐城的地方抹平：六边形里一块，箱子地块脚下一块。冲沟会再刻出沟来，所以冲沟之后还要抹一次"""
    lvl = 5.6 * g.V; m = g.ramp(g.blur(g.own * 1., .5), .55, .98) * .97; g.H = g.H + (lvl + g.noise(.12, 211, 4) * .10 * g.S - g.H) * m * k
    x, y, a, b, h = YARD; w = g.noise(.07, 212, 4) * 1.1; near = np.maximum(np.maximum(np.abs(g.xx - x) - a, np.abs(g.yy - y) - b), 0)
    m = (1 - g.ramp(near + w * g.ramp(near, .15, 1.0), .15, 1.9)) * g.ramp(g.d, .15, 1.0); g.H = g.H + (h * g.V - g.H) * m * k; return m


def before(g): flat(g, .8)


def cone(g):
    """火山的剖面：外坡凹着抬上去，口沿一圈，里面塌下去。返回 (高度, 离心距离, 0～1 的山体范围, 方位角)"""
    a = np.arctan2(g.yy - VY, (g.xx - VX) / 1.16); r = np.hypot((g.xx - VX) / 1.16, g.yy - VY)
    r = r * (1 + .05 * np.sin(a * 3 + .6) + .035 * np.sin(a * 5 + 2.1)) + g.noise(.05, 201, 4) * .42
    t = np.clip((r - RIM) / (FOOT - RIM), 0, 1); out = 1.2 + (TOP - 1.2) * (1 - t) ** 1.45
    lip = .97 + .07 * np.sin(a * 2 - .9) + .05 * np.sin(a * 5 + 1.) - .20 * np.exp(-((a - 1.85) / .40) ** 2) + g.noise(.16, 206, 3) * .03          # 口沿高低不齐，朝南偏西缺一块，看得进去
    pit = TOP * .40 + (TOP - TOP * .40) * np.clip((r / RIM - .30) / .70, 0, 1) ** 2.1; h = np.where(r > RIM, out, pit) * (.92 + (lip - .92) * g.ramp(r, RIM * .30, RIM * .85))
    return h * g.V, r, 1 - g.ramp(r, FOOT - .8, FOOT + 1.2), a


def groove(g, a, n, seed, wob):
    """从山口往下散开的一道道沟：0 在沟底，1 在脊上。相位用两层花纹推歪，沟会并到一起、有宽有窄，不像车轮的辐条"""
    return np.abs(np.sin(a * n / 2 + g.noise(.035, seed, 3) * wob * 1.9 + g.noise(.11, seed + 50, 4) * wob * .8))


def shape(g):
    ramp = g.ramp; yard = flat(g); h, r, m, a = cone(g); m = m * ramp(g.d, .1, 1.6); sea = ramp(g.d, 0, 2.2)
    big, mid = groove(g, a, 15, 203, 1.5), groove(g, a, 37, 204, 2.0); rib = big ** .75 * .64 + mid ** .8 * .36
    side = ramp(r, RIM * 1.0, RIM * 1.30) * (1 - ramp(r, FOOT * .78, FOOT * 1.06)); h = h - (1 - rib) * side * 5.2 * g.V          # 坡上的竖沟，越往下越宽
    inn = (r < RIM) * ramp(r, RIM * .34, RIM * .62) * (1 - ramp(r, RIM * .92, RIM)); step = np.abs(((r + g.noise(.09, 207, 5) * .75) / .62) % 1 - .5) * 2; h = h - inn * ((1 - mid) * 1.5 + step * .8 * ramp(g.noise(.10, 208, 4), -.5, .4)) * g.V          # 口里：一圈圈塌下去的台阶
    top = np.minimum(h, h * sea + .35 * g.V); g.H = g.H + (top - g.H) * m
    # 旧城：山西脚压成缓坡，刻出街道
    ox, oy, ow, oh, oa = OLD; u = (g.xx - ox) * np.cos(oa) + (g.yy - oy) * np.sin(oa); v = -(g.xx - ox) * np.sin(oa) + (g.yy - oy) * np.cos(oa); site = (1 - ramp(np.hypot(u / ow, v / oh) + g.noise(.09, 221, 4) * .22, .62, 1.05)) * ramp(g.d, .5, 1.6)
    slope = (2.6 + 3.2 * ramp(g.xx, 526, 533.5)) * g.V; g.H = g.H + (slope + g.noise(.14, 222, 4) * .10 * g.S - g.H) * site * .92
    def street(q, s, w): f = np.abs((q / s) % 1 - .5) * s; return 1 - ramp(f, w * .5, w * 1.25)
    lost = ramp(g.noise(.11, 223, 4), -.55, .25); lane_ = np.maximum(street(u + g.noise(.08, 224, 3) * .10, 1.02, .13), street(v + g.noise(.08, 225, 3) * .10, .78, .12)); big_ = np.maximum(street(u, 3.06, .24), street(v + .2, 3.12, .22)); grid = np.maximum(lane_, big_) * site * lost; g.H = g.H - grid * .17
    blk = np.floor(u / 1.02) * 7.3 + np.floor(v / .78) * 3.1; pad = ramp(np.sin(blk * 12.9898) % 1, .45, .5) * site * lost * (1 - np.maximum(lane_, big_)); g.H = g.H + pad * .07          # 有的街块地基还高一点
    for x, y, w in HUTS: b = 1 - ramp(np.hypot(g.xx - x, (g.yy - y) * 1.15), w, w * 1.75); z = float(g.H[(np.hypot(g.xx - x, g.yy - y) < w * .8)].mean()); g.H = g.H + (z - g.H) * b          # 观测站脚下平出一小块
    # 航道：宽而浅的压痕，两边化开
    q = g.path(LANE); wob = g.noise(.04, 231, 4) * 1.6; lane = (1 - ramp(q + wob, 2.6, 6.4)) * g.land * (1 - ramp(g.own, .2, .8)) * (1 - ramp(g.hill, .2, .6)); g.H = g.H - lane * .20 - lane * np.abs(np.sin(q * 1.9 + wob)) * .06
    # 石板和草
    open_ = g.land * (1 - m) * (1 - site) * (1 - ramp(g.slope(), .5, 1.0)); slab = ramp(g.noise(.10, 241, 5) + g.noise(.34, 242, 3) * .35, .02, .34) * open_; g.H = g.H + slab * .035
    turf = ramp(g.noise(.085, 244, 5) + .22, .0, .42) * open_ * (1 - slab * .85) * (1 - lane * .75) * (1 - yard * .3)
    def tuft(acc, dx, dy, k, s): t = np.sqrt(np.maximum(.30 * (.4 + .8 * k) - (dx * dx * 1.6 + dy * dy), 0)); return [t] if acc is None else [np.maximum(acc[0], t)]
    g.H = g.H + turf * g.cells(tuft, 2.2, 245)[0] * .26 * g.S
    return dict(yard=yard, vol=m, volr=r.astype(np.float32), rib=(side * (1 - rib)).astype(np.float32), pit=((1 - ramp(r, RIM * .90, RIM * 1.0)) * m).astype(np.float32), old=site, grid=grid, lane=lane, slab=slab, turf=turf, smooth=np.clip(open_ * .8 + site * .8, 0, 1))


def after(g):
    """海里的礁石：只有一两个单位宽，缩回远景大小就看不见了"""
    w = g.noise(.34, 261, 5) * .75 + g.noise(1.1, 263, 3) * .22; jag = g.noise(.8, 262, 4, True) ** 1.4; rock = np.zeros_like(g.H); near = np.full_like(g.H, 9.)
    for n, (x, y, r, h) in enumerate(REEF):
        a = .5 + n * 1.7; u, v = (g.xx - x) * np.cos(a) + (g.yy - y) * np.sin(a), -(g.xx - x) * np.sin(a) + (g.yy - y) * np.cos(a); q = np.hypot(u / 1.30, v / .85) / r + w
        rock = np.maximum(rock, h * np.clip(1 - q, 0, 1) ** .8 * (.35 + 1.15 * jag)); near = np.minimum(near, (q - 1) * r)
    wet = g.d < -.1; g.H = np.where(wet & (rock > .02), np.maximum(g.H, rock), g.H); return dict(reef=(near * wet + 9. * ~wet).astype(np.float32))

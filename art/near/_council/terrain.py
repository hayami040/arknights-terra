"""谢拉格自己的地貌。山、湖、版图的位置不动：圣山和东、西两条短脊在远景已有的山上提高、加岩面；城脚下整平一小块；格子的台子放矮。
高度：近景把山压到真实的六成左右（V），圣山压得少一些，所以提高以后的绝对高度仍不超过远景现有高度加 4。"""
import numpy as np


def massif(g, x, y, top, slope, west, ridges, cap, foot=11., seed=5, band=1.5):
    """一座有棱的大山。top 山尖的绝对高度（地图单位）；slope 每走一个单位降多少，west 是朝西那面的；ridges [(方位角度, 宽, 缓多少)]，0 是正东、逆时针；cap 每一处最高到多少（远景现在的高度加 4）；foot 山脚离山尖多远"""
    dx, dy = g.xx - x, -(g.yy - y); d = np.hypot(dx, dy) + .02; wob = g.noise(.09, seed, 4) * .5; th = np.arctan2(dy, dx) + wob * .4 * g.ramp(d, .3, 4); R = 0 * d; w = np.exp(-(np.abs((th - np.pi + np.pi) % (2 * np.pi) - np.pi) / .75) ** 2); s = slope + (west - slope) * w
    for deg, wd, k in ridges: q = np.abs((th - np.radians(deg) + np.pi) % (2 * np.pi) - np.pi); R = np.maximum(R, k * np.exp(-q / wd))
    flu = np.abs(((th * 9 / np.pi + wob * 1.6) % 1) - .5) * 2; T = top - s * (np.sqrt(d * d + .16) - .4) * (1 - R) - (1 - flu) ** 1.3 * 1.25 * g.ramp(d, .6, 3.5) * (1 - g.ramp(d, 8, 11)) + (g.noise(.13, seed + 1, 5, True) - .5) * 1.7 * g.ramp(d, .5, 4)          # 一道道往下跑的棱和沟
    wv = g.noise(.045, seed + 2, 3) * .6; t = T / band + wv; fl = np.floor(t); st = (fl + .34 * (t - fl) + .66 * g.ramp(t - fl, .55, .95)) * band - wv * band; T = T + (st - T) * .85          # 一层层横着的岩阶：平台吃到光，立面沉在蓝影里，照官方广场图里那座山
    T = np.minimum(T, cap); m = 1 - g.ramp(d, foot * .7, foot); g.H = g.H + (np.maximum(T, g.H) - g.H) * m; g.mt = np.where(m * (T > g.H - .5) > .3, np.minimum(g.mt, .35), g.mt); return m


def lift(g, x, y, r, high, deg=0., k=1.):
    """把已有的山提高：长轴 r 沿 deg，短轴 r*k；high 是远景高度"""
    a = np.radians(deg); dx, dy = g.xx - x, -(g.yy - y); b = np.clip(1 - np.hypot((dx * np.cos(a) + dy * np.sin(a)) / r, (-dx * np.sin(a) + dy * np.cos(a)) / (r * k)), 0, 1); g.H = g.H + b ** .8 * high * g.V * g.ramp(g.mt, .15, .6)


def pad(g, x, y, rx, ry, z, soft=.3):
    """城脚下整平：椭圆里压到同一个高度（地图单位），边上过渡；里面不再长山脊"""
    q = np.hypot((g.xx - x) / rx, (g.yy - y) / ry) + g.noise(.12, 9, 3) * .05; m = 1 - g.ramp(q, 1, 1 + soft); g.H = g.H + (z - g.H) * m; g.mt = g.mt * (1 - m); return m


PADS = [(473.8, 367.4, 7.0, 4.9, 5.0), (463.5, 382.2, 5.3, 5.0, 3.6), (495.4, 367.6, 4.7, 4.2, 2.2), (496.8, 357.2, 4.6, 3.9, 1.9), (472, 351, 3.7, 3.2, 3.2)]          # 圣山、图里卡姆、谷地镇子、矿区、湖边镇子
STREAMS = [[(477, 361.4), (473.4, 361.7), (470.6, 361.0), (467.6, 361.2)], [(446.8, 366.4), (449.6, 367.4), (452.2, 366.5), (455.6, 367.4)], [(447, 342), (451.5, 345.2), (453.2, 349.5), (456.6, 353.4), (458.3, 359.8)], [(481, 334), (474.8, 337.6), (467.6, 341.5), (462.4, 347.8), (460.6, 354.2), (460.4, 359.8)]]          # 冻住的细溪，都进湖
RAILS = [[(475.4, 398), (475.9, 392.4), (475.6, 389.0), (473.6, 386.6), (471.0, 385.5), (468.4, 384.7)], [(465.2, 377.4), (465.4, 372.5), (466.0, 368.4), (467.0, 364.8), (469.3, 362.6), (470.3, 359.4), (470.7, 356.4), (470.9, 354.2)], [(466.1, 367.6), (465.8, 365.2), (464.8, 363.8)], [(478.6, 350.2), (481.4, 349.2), (485.6, 349.2), (489.4, 351.4)], [(496.9, 361.2), (497.2, 363.0), (496.2, 364.4)]]          # 主线、湖东岸、上岛、去隧道、矿区到谷地
HUTS = [(493.5, 341.4), (463.0, 330.6), (468, 335.4), (477.5, 331.6), (487, 336.2), (496, 332.6), (484.5, 343.2), (458.6, 341.8)]          # 佩尔罗契家的石头小屋，一簇五到八栋
CABINS = [(443.2, 350.2), (449.8, 344.6), (445.4, 375.4)]          # 布朗陶家的木屋
FAR = [(505.4, 346.4), (506.6, 372.6)]          # 盆地外零星几户
SHADE = [(452.6, 370.0, 3.6), (451.6, 376.6, 3.8), (468.0, 376.2, 2.7), (471.4, 382.2, 2.6), (476.2, 384.6, 2.8), (479.8, 380.0, 2.8), (485.2, 374.4, 2.8), (487.6, 367.4, 2.4)]          # 头像脚下补的林子（影子盖不满的地方）


def before(g):
    V = g.V; cap = g.blur(g.H, .5) / V + 3.2; pl = g.pl * (g.blur(g.own, .5) > .02); low = (g.H - 5.6 * V * pl) / (1 - .55 * pl); edge = g.ramp(g.blur(4 * pl * (1 - pl), .5), .02, .2); low = low + (g.blur(low, 1.2) - low) * edge; g.H = np.where(g.riv > .05, g.H, low + g.ramp(g.blur(pl, 1.7), .1, .95) * 5.6 * V * .40)          # 两格地砖放矮、边放缓：这国没有严格的国境，不留台子
    lift(g, 488, 353, 7, 2.5, 30, .5); lift(g, 446, 364, 9, 4, -15, .6)
    massif(g, 481.2, 358.0, 15.6, 1.75, 2.5, [(30, .34, .50), (-58, .30, .30), (-105, .22, .25), (118, .25, .2), (205, .2, .25)], cap)
    for q in PADS: pad(g, *q)
    pad(g, 472.7, 374.0, 2.7, 1.5, 4.5, .5)          # 圣山台地正南有个小山尖，从镜头看顶住广场的边


def near(g, P, k=1.):
    """离城脚的椭圆多近：里面 1，外面 0"""
    o = 0 * g.H
    for x, y, rx, ry, z in P: o = np.maximum(o, 1 - g.ramp(np.hypot((g.xx - x) / rx, (g.yy - y) / ry), .86 * k, 1.08 * k))
    return o


def shape(g):
    xx, yy, S, V, ramp, noise = g.xx, g.yy, g.S, g.V, g.ramp, g.noise; h = g.blur(g.H, .35) / V; lake = ramp(-g.H, -.06, .02) * (np.hypot((xx - 461) / 10, (yy - 367) / 12) < 1); shore = g.blur(lake, .6); town = near(g, PADS); slp = g.slope(.8); vic = (g.nat == g.L['vic']) * 1.
    g.C = np.full_like(g.C, .50) * (1 + noise(.12, 31, 4) * .05)[..., None]
    n1, n2, n3 = noise(.030, 41, 5), noise(.075, 42, 5), noise(.22, 43, 3)
    # 山：远景高度 7.5 以上算山上，全白；上缘参差
    high = ramp(h + n2 * 2.2 + n3 * .8, 6.6, 7.6); foot = ramp(h + n2, 3.2, 4.6) * (1 - high)
    # 林子：西边布朗陶家最密，山脚一圈，湖的东岸和北岸两条窄带，头像脚下几片；东边和东南最少
    west = np.maximum((1 - ramp(xx + n1 * 7 + (yy - 355) * .02, 449, 457)) * ramp(yy + n1 * 4, 313, 319), np.exp(-(np.hypot((xx - 443.5) / 16.0, (yy - 330.3) / 10.8)) ** 8)); hole = ramp(n2 + n1 * .5, .06, .40) * (1 - np.exp(-(np.hypot((xx - 443.5) / 16.5, (yy - 330.3) / 11)) ** 8));          # 左上角铺满，标题字压在林子上
    w = west * (1 - .9 * hole)
    east = ramp(xx + (yy - 366) * .25 + n1 * 3, 484, 492); w = np.maximum(w, foot * ramp(n1 * .8 + n2, -.35, .20) * (1 - .72 * east))
    belt = np.exp(-((g.path([(464.6, 367.2), (463.4, 371), (463.2, 375)]) - .2) / .95) ** 2) * ramp(n2, -.5, .1); belt = np.maximum(belt, np.exp(-(g.path([(456.2, 359.4), (460, 357.8), (464, 357.6)]) / 1.1) ** 2) * ramp(n2, -.35, .2)); w = np.maximum(w, belt)
    lots = ramp(noise(.050, 47, 4), .47, .66) * (1 - ramp(yy + n1 * 4, 346, 352)) * (1 - .4 * east); w = np.maximum(w, lots)
    ps = 0 * h
    for x, y, r in SHADE: ps = np.maximum(ps, ramp(1.12 - np.hypot(xx - x, (yy - y) * 1.15) / r + n2 * .55 + n3 * .12, .0, .30))
    w = np.maximum(w, ps)
    rail = np.full(xx.shape, 1e9, np.float32)
    along = 0 * h; run = 0.
    for p in RAILS:
        for a, b in zip(p[:-1], p[1:]):          # 离铁路多远、走到第几个单位（画枕木用）
            L = float(np.hypot(b[0] - a[0], b[1] - a[1])); t = np.clip(((xx - a[0]) * (b[0] - a[0]) + (yy - a[1]) * (b[1] - a[1])) / L ** 2, 0, 1); q = np.hypot(xx - a[0] - t * (b[0] - a[0]), yy - a[1] - t * (b[1] - a[1])); along = np.where(q < rail, run + t * L, along); rail = np.minimum(rail, q); run += L
    bed = (1 - ramp(rail, .16, .62)) * (1 - ramp(near(g, PADS, 1.06), 0, .3)) * (1 - ramp(shore, .02, .3)) * ramp(np.hypot(xx - 473.8, yy - 367.2), 6.9, 7.5); g.H = g.H + (g.blur(g.H, 1.1) - g.H) * bed          # 路基：坡上削平一条
    st = np.full(xx.shape, 1e9, np.float32); wob = noise(.32, 51, 3) * .42
    for p in STREAMS: st = np.minimum(st, g.path(p))
    st = np.abs(st + wob); huts = 0 * h
    for x, y in HUTS + CABINS + FAR: huts = np.maximum(huts, 1 - ramp(np.hypot(xx - x, (yy - y) * 1.3), 1.7, 2.4))
    clear = np.maximum(np.exp(-(np.hypot((xx - 461) / 2.9, (yy - 359.2) / 3.2)) ** 6), np.exp(-(np.hypot((xx - 474.2) / 2.6, (yy - 345.4) / 3.2)) ** 6)); clear = np.maximum(clear, np.maximum(np.exp(-(np.hypot((xx - 492.2) / 1.5, (yy - 358.6) / 2.0)) ** 6), np.exp(-(np.hypot((xx - 492.9) / 1.5, (yy - 354.4) / 1.5)) ** 6)))          # 神像背后、湖边镇子的高楼背后不种树，剪影才认得出
    free = (1 - clear) * (1 - ramp(shore, .02, .2)) * (1 - town) * (1 - vic) * ramp(rail, .28, .6) * ramp(st, .15, .4) * (1 - high * (1 - ps)) * (1 - ramp(slp, 1.5, 2.2) * (1 - .6 * ps)) * (1 - huts); wood = ramp(np.clip(w, 0, 1) * free, .22, .62)
    # 雪田：北边平原，一块一块，田垄方向各不相同，雪盖不严
    fx, fy = xx + n1 * .7, yy + n1 * .6; a = .32; u, v = fx * np.cos(a) + fy * np.sin(a), -fx * np.sin(a) + fy * np.cos(a); cu, cv_ = np.floor(u / 6.4 + np.floor(v / 4.2) * .37), np.floor(v / 4.2); rnd = np.abs(np.sin(cu * 12.9898 + cv_ * 78.233) * 43758.5453) % 1; fu, fv = u / 6.4 + cv_ * .37 - cu, v / 4.2 - cv_; bound = np.minimum(np.minimum(fu, 1 - fu) * 6.4, np.minimum(fv, 1 - fv) * 4.2); ph = np.where(rnd < .5, u * .35 + v, u - v * .3) / .98; rid = .5 + .5 * np.cos(2 * np.pi * ph)
    zone = ramp(yy + n1 * 3, 322, 327) * (1 - ramp(yy + n1 * 3, 344, 350)) * ramp(xx + n1 * 3, 455, 459) * (1 - ramp(xx + n1 * 4, 500, 506)) * (1 - ramp(h + n2 * .5, 4.4, 5.6)) * (rnd > .16); field = zone * ramp(bound, .18, .42) * (1 - wood) * (1 - huts) * ramp(rail, .3, .6) * ramp(st, .3, .8) * (1 - town); hedge = zone * (1 - ramp(bound, .06, .24)) * ramp(n3 + n2, -.4, .3)
    g.dunes((1 - ramp(h, 4.2, 6)) * (1 - np.maximum(zone, wood)) * (1 - town) * (1 - vic) * (1 - huts) * ramp(shore * -1, -.05, 0) * np.maximum(ramp(xx, 486, 494), 1 - ramp(yy, 350, 358)) * .34, a=(.80, .60), long=5.2)          # 平地上风吹出来的雪垄
    g.H = g.H + field * (rid - .5) * .16 * g.land
    grass = ramp(noise(.16, 53, 4, a=.25, sx=.45, sy=1.7) + noise(.5, 54, 3, a=.25, sx=.5, sy=1.6) * .5, .34, .70) * (1 - high) * (1 - wood) * (1 - town) * (1 - field) * (np.exp(-(st / 1.6) ** 2) * .9 + ramp(shore, .004, .05) * .7 + .16) * (1 - vic)          # 河边、村边露出来的草
    ice = (1 - ramp(h, 5.2, 6.4)) * (1 - ramp(st, .10, .26)) * ramp(noise(.16, 55, 3), -.62, -.1) * (1 - lake) * (1 - town * .9); g.H = g.H - ice * .12 * g.land
    return dict(wood=wood, high=high, foot=foot, field=field, rid=field * rid, hedge=hedge, grass=grass, ice=ice, lake=lake, rail=np.minimum(rail, 9), along=along, vic=vic, padz=town)

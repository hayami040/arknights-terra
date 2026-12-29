"""叙拉古的地貌：密林盖满东部的山，西南一片干荒原，城落在林子围出来的平地上。山、湖、海岸、版图不动，只加细节。
版图的砖是直边陡坎，框小放大后像棋盘：坎外堆成缓坡，坡上长树，直边被林子和山势破开。照 docs/near-art/siracusa.md 第 4 节"""
import numpy as np, cv2
CLEAR = [(786.5, 356.8, 1.5, .9), (792.8, 358.4, 1.3, .8), (766.3, 398.8, 2.1, 1.1)]          # 伐木空地，最后一块开成了小田


RIM = [(0, .955), (18, .90), (38, .89), (56, .73), (72, .80), (90, .86), (106, .80), (124, .85), (143, .97), (158, .95), (176, .79), (194, .92), (212, .94), (230, .75), (246, .82), (262, .93), (280, .91), (300, .74), (317, .77), (334, .90), (348, .97), (360, .955)]          # 沃尔西尼的外沿，抄自 city_volsinii.py：方位角（东起逆时针）→ 半径。黑林长进凹口里


def far(m, res): """离遮罩多远（地图单位）"""; return cv2.distanceTransform((m < .5).astype(np.uint8), cv2.DIST_L2, 5) * res


def shape(g):
    ramp, noise, S, V, res, xx, yy = g.ramp, g.noise, g.S, g.V, g.res, g.xx, g.yy; L = g.L; dry = ramp(g.d, 0, 1.2)
    out = far(g.own, res); inn = far(1 - g.own, res); tile = (g.pl > .5) * 1.; dt = far(tile, res); n1, n2 = noise(.07, 201, 4), noise(.20, 202, 4); rid = noise(.13, 203, 5, True)
    ein = far(1 - tile, res); g.H = g.H - np.where((tile > .5) & (g.d > 1), (1 - ramp(ein, 0, 2.6 + n1 * 1.1)) * (.46 + .34 * n2 + .30 * rid + .25 * n1), 0) * dry          # 坎沿磨圆、啃出缺口
    # 一、坎外的地垫成坡：从砖面往外慢慢落下去，有宽有窄，坡上带小沟
    s = .8; top = g.blur(g.H * tile, s) / np.maximum(g.blur(tile, s), 1e-3); top = np.where(g.blur(tile, s) > .02, top, 0); top = np.maximum(top, g.blur(g.H * tile, 2.2) / np.maximum(g.blur(tile, 2.2), 1e-3) * ramp(dt, 1.0, 2.0) * (g.blur(tile, 2.2) > .004)); fall = dt * (.27 + .15 * n1) + (1 - rid) * .5 * ramp(dt, .3, 2.2) + n2 * .16 * ramp(dt, 0, 1); g.H = np.where((tile < .5) & (g.riv < .3), np.maximum(g.H, (top - fall)) * dry + g.H * (1 - dry), g.H)
    lip = np.exp(-((dt + ein) / .8) ** 2) * dry * (g.d > 1.5); g.H = g.H + (g.blur(g.H, .55) - g.H) * lip          # 坎沿两边揉顺，不留一条直棱
    # 二、湖边的坎削成林坡：水线不动，只把岸上的地压低
    wet = (g.H < 0) & (g.d < 0) & (g.pl < .5); dw = far(wet * 1., res)          # 有的砖直接盖在湖上，离岸距离是负的，要按离水面多远算
    cap = .10 * V + dw * np.clip(.40 + .30 * n1 + .26 * n2, .12, 1.) + (rid - .55) * .55 * ramp(dw, .15, 1.3) + n2 * .12 * ramp(dw, .2, 1.5); near = (dw > 0) & (dw < 6) & (g.riv < .3); g.H = np.where(near, np.minimum(g.H, np.maximum(cap, .06)), g.H)
    # 三、哪里是城、哪里是荒原、哪里是林子
    town = np.zeros_like(g.H)
    for n, q in L['cities'].items():
        rr = np.hypot(xx - q['at'][0], yy - q['at'][1]) / q['r']; hero = n == 'volsinii'
        if hero: rr = rr / np.interp(np.degrees(np.arctan2(q['at'][1] - yy, xx - q['at'][0])) % 360, *zip(*RIM))
        town = np.maximum(town, 1 - ramp(rr + n1 * (.04 if hero else .07), 1.01 if hero else .97, 1.13))
    for n in ('nuova', 'montelupe'): q = L['cities'][n]; town = np.maximum(town, 1 - ramp(np.hypot((xx - q['at'][0]) / (q['r'] * 1.12), (yy - q['at'][1] - q['r'] * .30) / (q['r'] * 1.02)) + n1 * .08, .92, 1.10))          # 移动城市南边留一片空地，履带才露得出来
    small = np.zeros_like(g.H)
    for n, q in L['hamlets'].items(): small = np.maximum(small, 1 - ramp(np.hypot(xx - q['at'][0], yy - q['at'][1]) / q['r'], .9, 1.28))
    waste = ramp(750.5 - xx + (yy - 394) * .25 + n1 * 2.6, -1.5, 3.5) * ramp(yy + n1 * 1.5, 384, 388); clear = np.zeros_like(g.H)
    for x, y, a, b in CLEAR: clear = np.maximum(clear, 1 - ramp(np.hypot((xx - x) / a, (yy - y) / b) + n2 * .22, .85, 1.12))
    wide = 1 - ramp(out + n1 * 2.4 - rid * 1.6, .6, 3.6)          # 林子漫出国境一两个单位，直边就看不见了
    # 四、圆缓的山头：城外的平地起伏起来，一层压一层
    roll = ramp(noise(.043, 204, 3), -.45, 1.05) * 1.15 + ramp(noise(.10, 205, 4), -.3, 1.2) * .34; g.H = g.H + roll * wide * dry * (1 - town) * (1 - small) * (1 - waste * .72) * (1 - ramp(g.hill, .3, .8) * .5) * ramp(g.d, .8, 3.5) * (g.riv < .2)
    for q in [*L['cities'].values(), *L['hamlets'].values()]:          # 城脚下压平
        (x, y), r = q['at'], q['r']; w = 1 - ramp(np.hypot(xx - x, yy - y) / r + n1 * .06, .95, 1.42 if r > 4 else 2.7); m = np.hypot(xx - x, yy - y) < r * .9; g.H = g.H + (float(np.median(g.H[m])) + (g.H - float(np.median(g.H[m]))) * .22 - g.H) * w * dry
    for n in ('nuova', 'montelupe'): q = L['cities'][n]; (x, y), r = q['at'], q['r']; m = np.hypot(xx - x, yy - y) < r * .9; w = 1 - ramp(np.hypot((xx - x) / (r * 1.15), (yy - y - r * .55) / (r * .72)), .80, 1.25); lo = float(np.median(g.H[m])) - .02 * r; g.H = g.H + np.minimum(lo - g.H, 0) * w * dry
    # 山形的明暗：树冠会把坡面打碎，另存一份不带树的，上色时让山头一层压一层
    az, el = np.deg2rad(L['SUN']['az']), np.deg2rad(L['SUN']['el']); B = g.blur(g.H, .55); gy, gx = np.gradient(B, res); nz = 1 / np.sqrt(1 + gx * gx + gy * gy); lit = (-gx * np.sin(az) * np.cos(el) + gy * np.cos(az) * np.cos(el) + np.sin(el)) * nz; ridge = B - g.blur(g.H, 2.6)
    # 五、密林：一团一团的树冠，大小两档；山尖和空地不长
    steep = np.hypot(*np.gradient(g.blur(g.H, .45), res)); gap = ramp(noise(.095, 206, 4), -1.05, -.62); wood = wide * (1 - waste) * (1 - town) * (1 - small) * (1 - clear) * gap * ramp(g.d, .35, 1.1) * (g.riv < .1) * (1 - ramp(steep, .95, 1.6)); edge = np.exp(-((dt + ein) / 1.1) ** 2) * ramp(xx, 724, 727); few = waste * np.maximum(ramp(noise(.16, 207, 4), .62, .85) * g.own, edge * ramp(noise(.22, 212, 3), -.25, .15)) * (1 - town); wood = np.clip(np.maximum(wood, few * .8), 0, 1)
    def fn(acc, dx, dy, r, s_): t = np.maximum(1 - np.sqrt(dx * dx + dy * dy) / (.50 + .34 * r), 0) * (.55 + .75 * r); return [t] if acc is None else [np.maximum(acc[0], t)]
    a = g.cells(fn, 1.30, 61)[0]; b = g.cells(fn, .72, 63)[0]; crown = np.maximum(a ** .75, b ** .8 * 1.25); w = ramp(wood, .25, .7); g.H = g.H + w * (crown * 1.25 + .15) * S
    # 六、荒原：草浪和裸岩
    grass = noise(.42, 208, 4, a=.35, sx=.35, sy=1.6); g.H = g.H + waste * (1 - w) * g.land * grass * .10 * S * 2.2
    fx, fy = xx - 766.3, yy - 398.8; row = np.sin((fx * .35 + fy) * 2 * np.pi / .34); field = np.exp(-(np.hypot(fx / 1.5, fy / .75)) ** 4); g.H = g.H + field * row * .035          # 伐出来的一小块田
    rock = g.rocks(np.clip(waste * g.own * (1 - town) * (1 - w), 0, 1), seed=211)
    return dict(wood=w, waste=waste, rock=rock, field=field, row=row, clear=clear, crown=crown * w, out=np.minimum(out, 20), inn=np.minimum(inn, 20), townw=town, form=lit, ridge=ridge)

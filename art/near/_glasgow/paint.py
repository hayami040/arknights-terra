"""维多利亚的颜色：阴天，大片湿草绿，田块和树篱，云影，一条云缝光，砖红和窗灯。份数照 docs/near-art/victoria.md 第 2、3 节：草五成半、雾灰青两成、砖红不到一成、金半成"""
import importlib, numpy as np
from overlay import grad, hexc, mix, fbm
from thick import ramp, G, lum
from compose import screen
import vic
GOLD = '#e8b665'


def gap(c):
    """云缝漏下来的那条光：东西向，沿 y 441–449、x 548–604；另给王城遗址一小块。0～1"""
    x, y = c.mx, c.my; n = c.noise(.05, 601, 4) * .9; n2 = c.noise(.16, 602, 4); mid = 445.4 - (x - 576) * .03 + n; s = np.exp(-(np.abs(y - mid) / 4.6) ** 3.2) * ramp(x + n2 * 1.2, 546.5, 554) * (1 - ramp(x + n2 * 1.4, 600, 608)); s = s * (.80 + .20 * ramp(n2, -1., .8)); q = c.L['cities']['wangcheng']['at']; return np.clip(s, 0, 1), np.exp(-(np.hypot((x - q[0] + (y - q[1]) * .25) / 7.6, (y - q[1]) / 5.2)) ** 2.6) * (.82 + .18 * ramp(n2, -1, 1))


def shades(c):
    """云影：大块的明和暗，边缘软"""
    return ramp(c.noise(.021, 611, 4, .75, 1.35) + .28 * c.noise(.07, 612, 3), -.55, .95)


def colour(c):
    x, y, k, own, land, l = c.mx, c.my, c.k, c.own, c.land, c.l; tara, scarp, rock, hedge, farm, upl, pool, marsh, wood, black, hum = (c.at(q) for q in ('tara', 'scarp', 'rock', 'hedge', 'farm', 'upl', 'pool', 'marsh', 'wood', 'black', 'hum'))
    c.gap, c.gap2 = g, g2 = gap(c); c.cloud = cl = shades(c); mt = G(c.mt, 1.5 * k); n0, n1 = c.noise(.09, 621, 5), c.noise(.42, 622, 4); bl = fbm(c.X + c.Y * .9, c.Y, .85, 624, 3, .30, 1.9); far = 1 - ramp(y, 398, 424)
    l2 = l * (.58 + .52 * cl) * (1 - .10 * far) + (g * .21 + g2 * .19) * (.45 + 1.0 * l) - np.clip(c.gully, 0, 1) * .06 + n0 * .016 + n1 * .010 + bl * .020 * (1 - ramp(mt, .2, .7))
    l2 = l2 * (1 - .20 * ramp(y, 476, 488)) * (1 - .13 * ramp(x, 612, 636) * (1 - g2))          # 南边两瓣和东边压一档，亮处留给伦蒂尼姆那条光
    for q in c.L['people'].values(): l2 = l2 * (1 - .20 * c.spot(q[0], q[1] - 1.2, 4.6, 4.2, 3))          # 头像底下的草再沉一点，橙边才清楚
    l2 = np.clip(l2, 0, 1); c.l2 = l2
    grass = grad(l2, [(0, '#121b19'), (.16, '#223028'), (.32, '#39452c'), (.46, '#525a32'), (.58, '#6b6d3a'), (.72, '#8d8549'), (.86, '#c2ac62'), (1, '#ead592')])
    cool = grad(l2, [(0, '#121c1c'), (.18, '#22332f'), (.34, '#38493a'), (.48, '#4f6044'), (.62, '#6b7a55'), (.80, '#98a077'), (1, '#d3d2a6')])
    dry = grad(l2, [(0, '#17191a'), (.18, '#2f2e24'), (.34, '#4d472e'), (.48, '#6b6038'), (.62, '#8b7b48'), (.80, '#b9a165'), (1, '#e6d196')])
    Y = mix(grass, cool, np.clip(ramp(n0, -.2, 1.4) * .55 + far * .35, 0, .8)); Y = mix(Y, dry, ramp(c.noise(.05, 623, 4), .35, 1.5) * .42)
    # 塔拉：荒草和石楠，偏褐偏紫，没有方块田
    moor = grad(l2, [(0, '#151619'), (.18, '#29292a'), (.34, '#453f33'), (.48, '#5e553b'), (.62, '#7c6f49'), (.82, '#ab9a6c'), (1, '#dccd9d')]); hea = grad(l2, [(0, '#17141a'), (.25, '#33292f'), (.45, '#544045'), (.65, '#7a6160'), (1, '#c2a898')]); t0 = c.noise(.11, 631, 4); Y = mix(Y, moor, tara * (.62 + .33 * ramp(t0, -.8, .8))); Y = mix(Y, hea, tara * ramp(c.noise(.13, 632, 4), .20, 1.1) * .78)
    # 方块田：每块一个颜色，犁沟淡淡一道
    r, r2, d, hed, ph = vic.fields(x, y); fl = farm * (1 - ramp(np.clip(-d + .16, 0, 1), 0, .1)); f0 = np.clip(l2 / .44, .15, 1.75)[..., None]
    for a, b, q, w in ((0, .20, '#304826', .90), (.20, .34, '#536532', .82), (.34, .47, '#91803f', .84), (.47, .56, '#5c402e', .88), (.56, .66, '#70752f', .75), (.66, .76, '#ad9750', .85), (.76, .86, '#3d5238', .82)): Y = mix(Y, np.clip(hexc(q) * f0 * .96, 0, 1), fl * ((r >= a) & (r < b)) * w)
    u1, _, ud, _, _ = vic.fields(x + 31, y + 17, 1.45)
    for a, b, q, w in ((0, .3, '#3a4d2c', .60), (.3, .5, '#5e6a38', .50), (.5, .66, '#7d7544', .55), (.66, .8, '#4c4a34', .50)): Y = mix(Y, np.clip(hexc(q) * f0 * .98, 0, 1), upl * ((u1 >= a) & (u1 < b)) * w)
    fur = np.cos(ph * 2 * np.pi / .34); Y = Y * (1 + fl * (r2 > .25) * fur * .085 * ramp(k, .6, 1.5))[..., None]
    # 台地坡脚、露出的石头、山
    Y = Y * (1 - scarp * .22)[..., None]; stone = grad(np.clip(l2 * 1.12, 0, 1), [(0, '#15181a'), (.25, '#33383a'), (.48, '#5d605a'), (.70, '#8f8f80'), (1, '#dcd3b6')]); Y = mix(Y, stone, np.clip(rock * .8, 0, .85)); hill = grad(np.clip(l2 * .98, 0, 1), [(0, '#10181a'), (.18, '#1f2c2a'), (.34, '#34422f'), (.50, '#535d3c'), (.66, '#777a55'), (.84, '#aaa47c'), (1, '#e2d5a8')]); Y = mix(Y, hill, ramp(mt, .12, .55) * .85); Y = mix(Y, stone, ramp(mt, .45, .95) * ramp(1 - c.up, .22, .50) * .55)
    # 湿地：芦苇的穗子米黄，比草亮
    reed = grad(np.clip(l2 * 1.05 + ramp(c.noise(.9, 641, 3, 2.2, .6), .2, 1.6) * .16, 0, 1), [(0, '#1a2321'), (.25, '#3b4230'), (.48, '#77744a'), (.70, '#aea36c'), (1, '#e6d9a4')]); Y = mix(Y, reed, np.clip(marsh * 1.1, 0, 1) * ramp(c.noise(.28, 642, 4), -.7, .7) * .85)
    # 树篱、树：近黑的绿；黑林：树干近黑、叶子金黄、林下发紫
    lt = np.clip(l2 + (l - G(l, 4 * k)) * .55, 0, 1); Y = mix(Y, grad(lt, [(0, '#0b1313'), (.20, '#15221b'), (.38, '#26381f'), (.56, '#46562a'), (.74, '#77793c'), (1, '#c2b468')]), np.clip(wood * .95 + hedge * .92, 0, .95)); b1, b2 = c.noise(.55, 651, 4), c.noise(.14, 652, 4); ll = np.clip(l2 * .92 + b1 * .05 - .03, 0, 1); leaf = grad(ll, [(0, '#121118'), (.18, '#231f2b'), (.30, '#43342a'), (.44, '#7a5a28'), (.60, '#b48835'), (.80, '#dcb352'), (1, '#f6dc90')]); rust = grad(ll, [(0, '#121118'), (.18, '#241d27'), (.32, '#4a2f27'), (.48, '#7c4a2a'), (.66, '#ab7038'), (1, '#e6c07a')]); Y = mix(Y, mix(leaf, rust, ramp(b2, -.1, 1.1) * .75), np.clip(black, 0, 1)); Y = mix(Y, hexc('#3b3148') * (.5 + l2[..., None]), np.clip(G(black, 2.2 * k) - black, 0, 1) * .8)
    # 伦蒂尼姆压过的草印：身后两道，车头前面两道淡的，又宽又淡
    q = c.L['cities']['londinium']; X, r0 = q['at'][0], q['r']; wob = c.noise(.10, 661, 3) * .35
    for o in (-3.4, 3.2): m = np.exp(-(np.abs(y - q['at'][1] - o - wob) / 1.35) ** 4) * (ramp(x, X + r0 * .9, X + r0) * (1 - ramp(x, X + r0 + 2.5, X + r0 + 8.5)) + ramp(x, 550, 556) * (1 - ramp(x, X - r0, X - r0 * .9)) * .6) * ramp(n1, -1.6, .4); Y = mix(Y, Y * hexc('#a7a08a') * 1.12, m * .55)
    # 村口的土路，短短两截，断断续续
    for P, wd in (([(568.0, 474.4), (570.4, 472.2), (572.6, 470.6), (575.4, 470.0), (578.2, 468.4)], .17), ([(602.4, 439.4), (606.5, 438.9), (610.2, 438.2)], .24)): dd = c.path(P); Y = mix(Y, hexc('#8d7f66') * (.35 + 1.25 * l2[..., None]), np.exp(-(dd / wd) ** 4) * ramp(n1, -1.3, -.2) * .75)
    return dict(land=Y, own=own, light=l2)


def water(c, C):
    """海湾：深青，靠近云缝光的地方泛一点灰亮；河细、暗、断续；水洼映着天的灰青"""
    k, x, y = c.k, c.mx, c.my; s1, s2, s3 = c.haze(.026, 701, 5, .16, 3.0), c.haze(.075, 702, 4, .22, 3.2), c.haze(.010, 703, 3, .5, 1.6); d = np.clip(c.d, -40, 0) / c.S; S = mix(c.full('#101d22'), hexc('#2a4a4e'), np.clip(np.exp(d / 7) * .75 + s2 * .07 + .10, 0, 1)); bay = c.spot(594, 480, 15, 17); sheen = np.clip(ramp(s1 + s3 * .5, .15, 1.7) * (.13 + .42 * bay) + ramp(s2, .6, 1.9) * .10 * (.4 + bay), 0, 1); S = S + sheen[..., None] * hexc('#93a39c') * .62; sm = G(c.sea * 1., .7 * k); C = mix(C, S, sm)
    nt = 1 - G(c.town * 1., .5 * k); dr = c.riv; brk = ramp(c.noise(.30, 711, 4) + .35 * c.noise(.12, 712, 3), -.95, -.15); isl = np.hypot((x - 616) / 4.2, (y - 422.6) / 3.6) < 1; wat = np.clip(dr, 0, 1) * np.where(isl, 1, brk) * (1 - sm) * nt; f = np.clip(c.l2 * 1.5, .25, 1.25)[..., None]; f = np.where(isl[..., None], np.maximum(f, .92), np.maximum(f, .74)); R = mix(c.full('#1d3638'), hexc('#4d6e6b'), np.clip(.40 + .30 * s1 + .22 * s2, 0, 1)) * f; gl = ramp(c.noise(.55, 713, 3) + s2 * .4, .75, 1.7) * np.where(isl, .55, .5); R = R + (gl * (.35 + .5 * c.gap))[..., None] * hexc('#a9b2a4'); R = mix(R, hexc('#8c9a92') * (.60 + .42 * f), isl * np.clip(.22 + .55 * ramp(s1 + .6 * s2, -.5, 1.2) + .35 * ramp(424 - y, 0, 3.4), 0, .82))
    C = mix(C, R, wat * .92); bank = np.clip(G(wat, 1.6 * k) - wat, 0, 1) * c.land; C = C * (1 - bank * .34)[..., None]
    p = c.at('pool') * nt; P = mix(c.full('#2c3f40'), hexc('#8b9890'), np.clip(.42 + .30 * s1 + .20 * s2 + .25 * (c.cloud - .5), 0, 1)) * np.clip(.55 + c.l2 * .9, .4, 1.1)[..., None]; C = mix(C, P, p * .92); ed = np.clip(G(p, 1.3 * k) - p, 0, 1); C = C * (1 - ed * .6)[..., None]; c.ground = C; return C, np.maximum(wat, p)


def city(c, B):
    """伦蒂尼姆压在云缝光的东半段：朝天的面吃到一点金，影子偏冷绿。王城遗址也有一小块光"""
    ru = c.is_city('wangcheng'); dc = c.D['Diffuse Color']; gr = ru * (1 - ramp(dc[..., 2] / np.maximum(dc[..., 1], .01), .53, .60)); h = c.z - c.at('H'); q = c.L['cities']['wangcheng']; e = np.hypot(c.mx - q['at'][0], c.my - q['at'][1]) / q['r']; f = np.clip(gr * np.maximum(1 - ramp(h, .35, 1.3), ramp(e, .46, .72)), 0, 1)[..., None]; out = (e > 1.04) & (e < 1.45) & c.land          # 遗址自带的草坡和外面的草接上：换成四周草地的平均色，只留它自己的明暗
    if out.any() and ru.any(): lb = lum(B); base_ = float(np.median(lb[f[..., 0] > .5])) if (f[..., 0] > .5).any() else .3; tgt = c.ground[out].mean(0) * np.array([1.20, 1.15, 1.10], np.float32) * np.clip(.74 + .30 * G(np.where(ru, lb, base_), 1.2 * c.k) / max(base_, .05), .6, 1.16)[..., None]; tgt = tgt * (1 + .13 * np.clip(c.noise(.20, 671, 5), -1.6, 1.6))[..., None]; B = B + (np.clip(tgt, 0, 1) - B) * f * .92
    me = c.is_city('londinium'); top = ramp(c.up, .35, .85); lt = ramp(c.lit, .10, .55); g = np.clip(.30 + .70 * c.gap, 0, 1); a = (me * g * (.10 + .55 * lt + .22 * top))[..., None]; B = B * (1 + a * hexc('#ffd9a0') * .80); a2 = (ru * (.10 + .7 * lt + .25 * top) * (1 - .8 * f[..., 0]))[..., None]; B = B * (1 + a2 * hexc('#ffdc9c') * .7); sh = (1 - ramp(lum(B), .04, .42))[..., None] * c.town[..., None]; st = lum(B)[..., None]; lo = (me * .46)[..., None] * (1 - np.clip(c.D['Emission'][..., :3].max(-1) * 4, 0, 1))[..., None]; B = B + (st * hexc('#fff0dc') * 1.05 - B) * lo; return B + sh * np.array([-.002, .005, .009], np.float32)


def stacks(c):
    """冒汽的烟囱口在画面上的位置。烟囱的坐标写在各城文件顶上的 STACKS（半径 1）；城还没到就用粗体块的"""
    out = []
    for n, dflt in (('londinium', [(-.71 + i * .155, -.66, .47 + .05 * (i % 3)) for i in range(5)]), ('kaladun', [(.52, .30, .95), (.66, .16, .80), (.40, .42, .70)])):
        S = dflt
        if (c.L['home_dir'] / f'city_{n}.py').exists() and not c.L['draft']:
            try:
                m = importlib.import_module('city_' + n)
                if not getattr(m, 'STACKS', None): import citykit; m.build(citykit.M())          # 有的模型搭的时候才填这张表
                S = m.STACKS or dflt
            except Exception as e: print('注意：读不到', n, '的烟囱口', e)
        q = c.L['cities'][n]; r, (x, y) = q['r'], q['at']; a = np.deg2rad(q.get('rot', 0)); H = c.W['H']; res, X0, Y0 = (float(c.W[t]) for t in ('res', 'X0', 'Y0')); gz = lambda u, v: float(H[min(max(int((v - Y0) / res), 0), H.shape[0] - 1), min(max(int((u - X0) / res), 0), H.shape[1] - 1)]); z = max(.3 * c.V, float(np.percentile([gz(x + r * f * np.cos(t), y + r * f * np.sin(t)) for t in np.linspace(0, 6.28, 16) for f in (.3, .6, .9)], q.get('sit', 70)))); from overlay import plane
        pz = plane(c.D)
        for X, Y, Z in (S if n == 'londinium' else S[:3:2]): u, v = X * np.cos(a) - Y * np.sin(a), X * np.sin(a) + Y * np.cos(a); out.append((n, *pz([[x + u * r, y - v * r]], z + Z * r * q.get('hz', 1))[0], r))
    return out


def steam(c):
    """工厂的白汽：从烟囱口斜着往东飘，越远越大越淡，有边，被光照亮的一面偏金。返回浓度和受光"""
    A = np.zeros((c.h, c.w), np.float32); W = A.copy(); k = c.k; rg = np.random.default_rng(12); n1, n2, n3 = c.haze(.030, 721, 4), c.haze(.075, 722, 4), c.haze(.16, 723, 3)
    for j, (n, px, py, r) in enumerate(stacks(c)):
        big = n == 'londinium'; ln = (122 if big else 84) * rg.uniform(.72, 1.15) * k; m = 22; slope = rg.uniform(.40, .62)
        for i in range(m):
            t = (i + .3) / m; cx = px + ln * t ** 1.2; cy = py - ln * (t ** .66) * slope + np.sin(t * 6 + j * 1.7) * 3.2 * k * t; rad = (2.2 + (15.5 if big else 11) * t ** .92) * k * (1 + .22 * np.sin(i * 2.4 + j)); x0, x1, y0, y1 = (int(np.clip(v, 0, z)) for v, z in ((cx - 1.8 * rad, c.w), (cx + 1.8 * rad, c.w), (cy - 1.8 * rad, c.h), (cy + 1.8 * rad, c.h)))
            if x1 <= x0 or y1 <= y0: continue
            q_ = np.s_[y0:y1, x0:x1]; dx, dy = (c.xx[q_] - cx) / rad, (c.yy[q_] - cy) / rad; q = np.hypot(dx, dy * 1.1) + (n1[q_] * .16 + n2[q_] * .15 + n3[q_] * .07) * (.35 + t); b = (1 - ramp(q, .55, 1.05)) * (1 - t) ** .62 * (.95 if t > .06 else .55); A[q_] = 1 - (1 - A[q_]) * (1 - b * .52); W[q_] = np.maximum(W[q_], b * ramp(-dy * .8 + dx * .35 + .22 * n2[q_], -.35, .85))
    return A, W


def air(c, C):
    """贴地的冷雾：待在海湾、河谷、西边山脚、台地脚下；绕开头像。云缝光最后再提一遍。工厂的汽是暖的、有边的，往上走"""
    k, x, y, u, v = c.k, c.mx, c.my, c.u, c.v; f1, f2 = c.noise(.030, 731, 5, .8, 1.7), c.haze(.0075, 732, 5, .45, 2.4); w = ramp(f1 * .7 + f2 * .7, -.6, 1.3); z = c.z; low = 1 - ramp(z, 3.4, 6.0)
    dW, dE = c.path(vic.XY(vic.WEST)), c.path(vic.XY(vic.EAST)); fg = c.spot(594, 474, 14, 12) * .74 + np.exp(-(dW / 4.6) ** 2) * .54 + np.exp(-(dE / 2.8) ** 2) * .26 + ramp(c.mt, .06, .4) * (1 - ramp(c.mt, .5, .9)) * low * .56 + c.spot(560, 484, 11, 5) * .36 + (1 - ramp(y, 396, 416)) * .34 + c.spot(620, 494, 24, 5) * .30 + c.at('scarp') * .10 + c.at('marsh') * .16; fg = fg * (.25 + .95 * w)
    for q in c.L['people'].values(): fg = fg * (1 - .80 * c.spot(q[0], q[1] - 1.8, 5.6, 5.2, 3))
    fg = np.clip(fg * np.where(c.town, .30 * (1 - ramp(z, 4.5, 8)), 1), 0, .60); fg = G(fg.astype(np.float32), 2.2 * k) * (1 - c.wat * .4); tint = mix(c.full('#6f7d78'), hexc('#a3aca1'), np.clip(.30 + .55 * w + .3 * (c.cloud - .5), 0, 1)) * (.70 + .30 * c.cloud[..., None]); gr = np.maximum(c.own_paint, np.clip(c.spot(594, 474, 17, 14) * 1.3, 0, 1)); C = mix(C, tint, fg * (.35 + .65 * gr))
    nt = 1 - c.town * .72; s = np.clip(c.gap * nt * (1 - .35 * ramp(c.at('wood') + c.at('hedge'), .2, .9)), 0, 1); warm = np.clip(mix(C * hexc('#ffdca6') * 1.35, hexc('#e8b665') * (.10 + 1.45 * c.l2[..., None]), np.full(s.shape, .50, np.float32)), 0, 1); C = mix(C, warm, np.clip(s * .72, 0, .72)); C = screen(C, (s * (.09 + .50 * ramp(c.lit, .12, .52)) * .52)[..., None] * hexc(GOLD)); C = screen(C, (c.gap2 * nt * (.06 + .42 * ramp(c.lit, .12, .52)) * .55)[..., None] * hexc('#e9c98a'))
    C = C * (1 - .15 * (1 - np.clip(c.own_paint, 0, 1)) * c.land)[..., None]          # 邻国再沉一点，国土才跳得出来
    A, W = steam(c); st = mix(c.full('#8f958f'), hexc('#f0dfbd'), np.clip(W * 1.35, 0, 1)); C = mix(C, st, np.clip(A * .92, 0, .86)); return C, np.maximum(fg, A * .5)

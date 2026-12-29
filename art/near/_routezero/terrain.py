"""雷姆必拓的地貌：硬地上的平顶红岩台地、露天矿坑、大裂谷、带沿的热泉池、车辙、镜面、峡湾两岸的陡崖。山、水、海岸、版图的位置不动，只加走近才看得见的细节。
城脚：远景的国土格子是一块块抬起来的台面，城跨在台面和低地之间会悬空，所以先碾平；太阳谷挖出深坑，坑壁由城的模型自带。"""
import numpy as np, cv2
FLAT = 5.6                                                                          # 台面在远景里的高度，城脚都碾到这一档
PIT_LEVEL = 11.4                                                                   # 坑沿在远景里的高度；远景那座山顶是 14，坑沿不高过它
PADS = {'tietun': (1.02, .30), 'dayongquan': (1.02, .28), 'xiuzhazi': (1.08, .34), 'pingtai': (1.12, .5), 'pingtai2': (1.0, .7), 'gangtie': (1.0, .6), 'yangcong': (.9, .6), 'wenmi': (1.1, .9)}          # 平到半径的几倍，再用多宽一圈缓坡接回原地面
PIT = dict(mouth=.44, floor=.22, deep=.56)                                          # 太阳谷的坑，按城的半径算
RIFT = [(884.5, 551, .5), (884, 555.5, 1.5), (887, 560, 1.15), (886.5, 564.5, 1.95), (890, 569, 1.5), (890, 574, 2.0), (894, 579, 1.55), (894, 585, 1.9), (896, 592, 1.2)]          # 大裂谷 (x, y, 半宽)，全宽不超过 4；下半截往东让了三四个单位，给暴行朝外的线腾地方
RIFT2 = [[(887, 560, .8), (891, 562.5, .75), (894, 562, .35), (897, 565, .1)], [(890, 569, .7), (886.5, 571.5, .5), (884.5, 574.5, .1)], [(890, 574, .6), (895, 575.5, .5), (898.5, 579, .1)]]
POOLS = [(913.5, 549, 2.5, 1.9, .86), (949, 527, 3.1, 2.2, .62), (903, 562, 1.8, 1.1, .8), (962, 480.5, 2.1, 1.2, .7), (817, 508, 2.3, 1.4, .7), (846, 531, 2.7, 1.7, .7), (806.5, 449, 1.8, .8, .8)]          # 带沿的热泉池 (x, y, 半径, 沿高, 扁)
MINES = [(833, 562, 6.4, 3.4), (929, 574, 4.8, 2.8)]          # 露天矿坑 (x, y, 半径, 堆土的坑沿多高)。低地离海面只有一两个单位，往下挖不深，所以把坑沿堆高
ROAD = [(836, 457), (834.5, 466), (835.5, 477), (842, 485.5), (853, 489), (864, 493.5), (869, 505), (876, 516), (889, 522.5), (905, 526.5), (917, 536), (931, 541.5), (944, 541), (956, 540), (972, 551), (984, 561), (996, 572)]          # 零号公路
TRAIL = [(929, 500), (941, 501.5), (953, 502), (966, 505.5), (979, 507), (993, 503), (1010, 496)]                  # 大铁屯身后的车辙
LOOPS = [(812, 522, 12, .6)]          # 绕着走的车辙：圆心、半径、扁
TRACKS = [[(852, 515), (846, 526), (833, 537), (822, 549), (815, 566), (814, 584)], [(905, 533), (912, 541), (926, 549), (936, 561), (940, 584)], [(818, 499), (822, 512), (836, 519), (853, 521), (866, 531), (869, 548), (862, 566), (858, 586)], [(934, 516), (944, 521), (957, 523), (972, 519), (984, 524), (1004, 527)], [(803, 493), (795, 508), (797, 530), (806, 552)]]          # 载重车来回碾出来的几股


def stroke(g, P):
    """沿折线的带宽度的一道：返回 离中线多远 ÷ 当地半宽"""
    P = np.array(P, float); o = np.full(g.xx.shape, 1e9, np.float32)
    for a, b in zip(P[:-1], P[1:]): v = (b - a)[:2]; t = np.clip(((g.xx - a[0]) * v[0] + (g.yy - a[1]) * v[1]) / (v @ v), 0, 1); o = np.minimum(o, np.hypot(g.xx - a[0] - t * v[0], g.yy - a[1] - t * v[1]) / np.maximum(a[2] + (b[2] - a[2]) * t, .05))
    return o


def places(g): return {**g.L['cities'], **g.L['hamlets']}


def padmask(g):
    o = np.zeros_like(g.H)
    for n, (f, e) in PADS.items():
        q = places(g).get(n)
        if q: (x, y), r = q['at'], q['r']; t = np.hypot(g.xx - x, g.yy - y) / r + g.noise(.12, 31, 3) * .05; o = np.maximum(o, (1 - g.ramp(t, f, f + e)) * (1 - g.ramp(g.mt, .25, .6) * g.ramp(t, .8, 1)))
    return o


def pads(g):
    for n, (f, e) in PADS.items():
        q = places(g).get(n)
        if not q: continue
        (x, y), r = q['at'], q['r']; t = np.hypot(g.xx - x, g.yy - y) / r + g.noise(.12, 31, 3) * .05; m = (1 - g.ramp(t, f, f + e)) * (1 - g.ramp(g.mt, .25, .6) * g.ramp(t, .8, 1)); lev = FLAT * g.V if q.get('pad') is None else q['pad'] * g.V; g.H = g.H + (lev - g.H) * m * .97


def mesas(g):
    """国土格子的边从整齐的六边形棱改成两级剥落的岩台；位置还是那一圈，只是参差"""
    o = (g.own > .5).astype(np.uint8); sd = (cv2.distanceTransform(o, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - o, cv2.DIST_L2, 5)) * g.res; t = sd + (g.noise(.10, 11, 3) * 1.5 + g.noise(.42, 12, 4) * .8) * g.S; g.sd = sd
    ps = .42 * g.ramp(t, -1.7 * g.S, -1.0 * g.S) + .58 * g.ramp(t, .1 * g.S, .8 * g.S); near = g.ramp(sd, -5 * g.S, -3 * g.S) * (1 - g.ramp(sd, 3 * g.S, 5 * g.S)) * (1 - g.pad) * (1 - g.ramp(g.mt, .3, .6)); low = g.blur(np.where(g.pl < .2, g.H, 1.7 * g.V), 1.5); new = low + (FLAT * g.V - low) * ps + g.noise(.5, 13, 3) * .12 * g.S; g.H = g.H + (new - g.H) * near * g.ramp(g.d, 1, 3)


def before(g): g.pad = padmask(g); pads(g); mesas(g)


def shape(g):
    H0, S, V = g.H.copy(), g.S, g.V; dry = g.land; flat = (1 - g.ramp(g.hill, .06, .25)) * (1 - g.pad)
    # 山：一层层横的岩层，顶上磨平。只改台阶，不改山的位置和高低次序
    st = 2.3 * S; warp = g.noise(.05, 21, 3) * .7 + g.noise(.3, 22, 3) * .16; q = g.H / st + warp; f = np.floor(q); fr = q - f; stair = (f + g.ramp(fr, .46, .80) * .94 + fr * .06 - warp) * st; rock = g.ramp(g.hill, .12, .40) * (1 - g.pad * .9) * dry; g.H = g.H + (stair - g.H) * rock * .86; crack = g.noise(.55, 23, 4, True, sx=1.0, sy=.35); wall = g.ramp(g.slope(.5), .55, 1.3) * dry; g.H = g.H - np.clip(crack - .55, 0, .5) * wall * 1.5 * S
    # 平地：长长的低浪和干河床
    g.H = g.H + g.noise(.035, 24, 4) * .55 * S * flat * dry; wash = g.ramp(g.noise(.022, 25, 4, True, a=.5, sx=.6), .80, .93) * flat * dry; g.H = g.H - wash * .5 * S
    # 大裂谷
    w = g.noise(.30, 26, 4) * .28 + g.noise(1.1, 27, 3) * .12; a = stroke(g, RIFT) + w
    for r in RIFT2: a = np.minimum(a, stroke(g, r) + w)
    cut = 1 - (.45 * g.ramp(a, .30, .55) + .55 * g.ramp(a, .80, 1.08)); g.H = np.where(cut > .003, np.maximum(g.H - cut * (4.6 * V + .35 * np.maximum(g.H - 4 * V, 0)), .28 * V), g.H); rift = cut
    # 带沿的热泉池
    pool = np.zeros_like(g.H); lip = pool.copy(); mine = pool.copy()
    for i, (x, y, r, h, sq) in enumerate(POOLS):
        t = np.hypot((g.xx - x) / r, (g.yy - y) / (r * sq)) + g.noise(.13, 41 + i, 4) * .34; b = float(np.median(g.H[np.abs(t - 1.6) < .15])); top = b + h * V; cone = (1 - g.ramp(t, 1.10, 1.95)) ** 1.4; g.H = g.H + (top + g.noise(.8, 51, 3) * .1 * S - g.H) * cone; ins = 1 - g.ramp(t, .90, 1.0); g.H = g.H + (top - .32 * V - g.H) * ins; pool = np.maximum(pool, ins); lip = np.maximum(lip, (1 - g.ramp(t, 1.05, 1.9)) * (1 - ins))
    # 露天矿坑：堆高的坑沿里四级台阶往下，坑底一汪积水
    for i, (x, y, r, h) in enumerate(MINES):
        t = np.hypot((g.xx - x) / r, (g.yy - y) / (r * .86)) + g.noise(.09, 141 + i, 4) * .22; b = float(np.median(g.H[np.abs(t - 1.7) < .15])); top = b + h * V; out_ = (1 - g.ramp(t, .98, 1.62)) ** 1.3; g.H = g.H + (top + g.noise(.4, 143, 3) * .35 * S - g.H) * out_; s_ = np.clip((.94 - t) / .70, 0, 1) * 4; f_ = np.floor(s_); st_h = np.clip((f_ + g.ramp(s_ - f_, .0, .34)) / 4, 0, 1); low_ = .34 * V; g.H = np.where(t < .95, top - (top - low_) * st_h, g.H); pool = np.maximum(pool, 1 - g.ramp(t + g.noise(.2, 145 + i, 3) * .1, .19, .23)); mine = np.maximum(mine, 1 - g.ramp(t, .90, 1.0)); lip = np.maximum(lip, 0)
    # 镜面：几片极平的浅水，薄薄一层，不下沉
    def vor(acc, dx, dy, r, s_): t = dx * dx + dy * dy; return [t, t * 0 + 9, r] if acc is None else [np.minimum(acc[0], t), np.minimum(np.maximum(acc[0], t), acc[1]), np.where(t < acc[0], r, acc[2])]
    X_, Y_ = g.X, g.Y; g.X, g.Y = (X_ + g.noise(.13, 66, 4) * 3.4).astype(np.float32), (Y_ + g.noise(.13, 67, 4) * 3.4).astype(np.float32); f1, f2, rr = g.cells(vor, .118, 64); g.X, g.Y = X_, Y_          # 先把坐标揉一揉，格子边才是弯的
    gap = np.sqrt(f2) - np.sqrt(f1) + g.noise(.20, 61, 5) * .115 + g.noise(.05, 65, 3) * .03; mir = g.ramp(gap, .09, .17) * (rr > .16) * g.ramp(g.spot(965, 549, 19, 7.4, 4) + g.noise(.11, 63, 5) * .24 * g.spot(965, 549, 22, 9.5, 6), .40, .52) * dry * (g.riv < .01) * g.ramp(g.d, 1, 2); n_, lab, st_, _ = cv2.connectedComponentsWithStats((mir > .5).astype(np.uint8))          # 干裂的盐壳：一格一片浅水，格边是白的结晶埂
    for lim in (.20, .27, .34):          # 单片长边不超过 10：太长的那片把格边放宽，断成几片
        big = np.isin(lab, [q for q in range(1, n_) if max(st_[q, 2], st_[q, 3]) * g.res > 9.8])
        if not big.any(): break
        mir = np.where(big, mir * g.ramp(gap, lim - .05, lim + .03), mir); n_, lab, st_, _ = cv2.connectedComponentsWithStats((mir > .5).astype(np.uint8))
    for q in range(1, n_):
        if max(st_[q, 2], st_[q, 3]) * g.res > 9.8 or st_[q, 4] * g.res ** 2 < 1.0: mir[lab == q] = 0
    print('镜面', sum(1 for q in range(1, n_) if mir[lab == q].any()), '片，最长', round(max([st_[q, 2] * g.res for q in range(1, n_) if mir[lab == q].any()] or [0]), 1)); mir = g.blur(mir, .10)
    pan = g.blur(np.maximum(mir, 1.25 * g.spot(965, 549, 19.5, 8.4, 4)), 1.2); g.H = g.H + (1.5 * V - g.H) * np.clip(pan, 0, 1) * .96
    # 车辙：大铁屯身后两道宽的，野地里绕圈的细的
    dt = stroke(g, [(x, y, 1) for x, y in TRAIL]) + g.noise(.10, 65, 3) * .5 * S; band = np.exp(-((dt - 3.6) / 1.75) ** 4); fade = 1 - g.ramp(g.xx, 978, 1006) * .75; rut = band * fade * (.55 + .45 * np.cos(dt * 5.2)) * (g.xx > 926); ring = np.zeros_like(rut)
    for x, y, r, sq in LOOPS: t = np.hypot(g.xx - x, (g.yy - y) / sq) + g.noise(.06, 66, 3) * 2.2; ring = np.maximum(ring, np.exp(-((t - r) / 2.6) ** 4) * (.5 + .5 * np.cos(t * 4.4)) * g.ramp(g.noise(.05, 67, 3), -.5, .25))
    for i, T in enumerate(TRACKS): t = stroke(g, [(x, y, 1) for x, y in T]) + g.noise(.05, 170 + i, 3) * 1.6; ring = np.maximum(ring, np.exp(-(t / 3.0) ** 4) * (.5 + .5 * np.cos(t * 4.6 + 1.3)) * g.ramp(g.noise(.06, 180 + i, 3), -.75, .1) * .9)
    free = flat * dry * (1 - np.clip(pool + lip + pan + cut * 3 + g.blur(mine, 1.2) * 2, 0, 1)); clear = 1 - g.ramp(g.pad, .0, .5) * .0; rut = rut * dry * (1 - g.ramp(g.hill, .2, .5)); ring = ring * free * clear; g.H = g.H - (rut * .34 + ring * .20) * S
    # 公路：贴地碾平，两边略低
    rd = stroke(g, [(x, y, 1) for x, y in ROAD]) + g.noise(.22, 68, 3) * .22 * S; road = 1 - g.ramp(rd, .55 * S, .95 * S); sm = g.blur(g.H, 1.4); g.H = g.H + (sm - g.H) * (1 - g.ramp(rd, .9 * S, 2.2 * S)) * (1 - g.ramp(cut, 0, .1))
    # 头像脚下的矿坑：两级台阶，坑底暗
    seat = np.zeros_like(g.H); bench = seat.copy()
    for i, (n, (x, y)) in enumerate(sorted(g.L['people'].items())):
        t = np.hypot((g.xx - x) / 1.12, (g.yy - y + .6 * S)) / (6.4 * S) + g.noise(.11, 71 + i, 5) * .30; dig = .42 * (1 - g.ramp(t, .90, 1.0)) + .58 * (1 - g.ramp(t, .62, .74)); dig *= 1 - np.clip(pool, 0, 1); b = float(np.median(g.H[(t > 1.05) & (t < 1.25)])); g.H = g.H + (np.minimum(g.H, b + .5 * S) - g.H) * np.minimum(dig * 2, 1); g.H = np.maximum(g.H - dig * 2.5 * S, np.where(dig > .01, .3 * V, -99)); seat = np.maximum(seat, dig)
    # 峡湾两岸：灰白陡崖。只抬水边的岸，水不动
    rv = g.blur(np.clip(g.riv, 0, 1), .25); bank = g.blur(g.ramp(g.riv, .4, .9), 1.7); cliff = g.ramp(bank, .05, .22) * (1 - g.ramp(rv, .03, .20)) * g.ramp(g.xx, 978, 990) * g.ramp(g.yy, 540, 552); g.H = g.H + cliff * (2.6 + 1.1 * g.noise(.3, 81, 3)) * V; pale = np.maximum(cliff, g.ramp(g.xx + (g.yy - 560) * .9 + g.noise(.05, 82, 4) * 9, 984, 1003) * g.ramp(g.yy, 532, 552)) * (g.d > 0)
    # 国土台地朝太阳的那条边：断成一段一段，给上色用
    gy, gx = np.gradient(g.blur(g.sd, .6), g.res); az = np.deg2rad(20); face = np.clip(-(gx * np.sin(az) - gy * np.cos(az)), 0, 1); edge = np.exp(-((g.sd - .35 * S + g.noise(.42, 12, 4) * .8 * S) / (.42 * S)) ** 2) * face * g.ramp(g.noise(.09, 83, 4), -.35, .15) * (1 - g.pad) * (1 - np.clip(g.hill * 2, 0, .7))
    g.fade = np.maximum(g.fade, g.ramp(g.d, -1, 1) * g.ramp(g.xx, 770, 800) * g.ramp(g.yy, 405, 440) * .97)          # 远景在东边和四周有一片压黑，近景里这是本国的亮地
    # 灌木：低处和池边一片片，近看是一粒粒小圆丘
    def fn(acc, dx, dy, r, s): t = np.sqrt(np.maximum(.15 * (.4 + .9 * r) - (dx * dx + dy * dy), 0)); return [t] if acc is None else [np.maximum(acc[0], t)]
    where = np.clip(g.ramp(g.noise(.045, 91, 5), .18, .55) + g.blur(lip, 2.2) * .8 + wash * .5, 0, 1) * free * (1 - g.ramp(rd, 1.2 * S, 0 * S)) * (1 - rut) * (1 - pale) * (1 - np.clip(seat * 4, 0, 1)); dot = g.cells(fn, 1.15, 92)[0]; bush = g.ramp(dot, .04, .16) * where; g.H = g.H + dot * where * 1.5 * S
    return dict(pool=pool, lip=lip, mirror=mir, pan=np.clip(pan, 0, 1), smooth=np.clip(pan + pool, 0, 1), rift=rift, rut=np.maximum(rut, ring), road=road, seat=seat, pale=pale, bush=bush, wash=wash, strata=rock, padm=g.pad, sd=g.sd, edge=edge, mine=mine)


def after(g):
    q = g.L['cities'].get('taiyanggu')
    if not q: return {}
    (x, y), r = q['at'], q['r']; t = np.hypot(g.xx - x, g.yy - y) / r; ring = (1 - g.ramp(t, .74, 1.12)); lev = PIT_LEVEL * g.V; g.H = g.H + (lev - g.H) * ring * .94          # 坑边一圈厂房要站得平
    bump = g.spot(x + .70 * r, y + .80 * r, 2.6, 2.0, 4); g.H = g.H + (np.minimum(g.H, lev - .03 * r) - g.H) * bump          # 船尾东南的小鼓包，挡履带
    hole = 1 - g.ramp(t, PIT['floor'] + .06, PIT['mouth'] + .07); g.H = np.maximum(g.H - hole * (PIT['deep'] + .10) * r, np.where(hole > .02, .25, -99)); return dict(pit=hole)

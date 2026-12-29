"""拉特兰的地貌，照卡第 4 节。山、国界、水陆的位置不动，只加：城脚找平、西北高原、东南的大块田和一条弯河、矮树、南边的缓坡。
国土只有三格，全被城占了，所以这里的田、河、高原都在国界外面；颜色铺到哪由 spread 这一层定，paint.py 照着铺。"""
import numpy as np, cv2
TOP, FOOT = 4.4, 1.3          # 城里的地面、城墙外的地面有多高（场景里的绝对高度）。城墙露出来的高度靠这两个数的差
PADS = [(743.5, 452.5, 10.2, .75, 1.15), (753, 483.5, 10.2, 1.14, 1.42)]          # 安魂教堂、安布罗修修道院：脚下找平，屋子才不悬空（最后两个数：找平到半径的几成、到几成松手）。安魂教堂的花草是按这组数贴地的，别改
RIVER = [(786, 422, .6), (779, 433, .7), (776, 443, .75), (781, 452, .8), (777, 462, .85), (768.5, 470, .9), (768, 479, .95), (773, 487, 1.0), (770.5, 496, 1.05), (764.5, 503, 1.1), (766, 511, 1.2), (773, 517, 1.3), (771, 526, 1.4), (762, 534, 1.5), (764, 546, 1.6)]          # 最宽处 3.2，不超过 4
ROADS = [[(726.8, 484.6), (731, 486), (737, 484.2), (743.5, 485.4)], [(718.6, 473.2), (722.5, 469), (724.5, 463.5), (730, 460.2), (735.5, 459)], [(709.3, 490), (711.5, 496.5), (719, 502.5), (729, 508), (741, 509.5), (752, 513.5), (764.5, 510)], [(767, 509), (774, 504.5), (779, 499.5)], [(700.3, 466), (694, 459.5), (684, 456), (675, 450.5), (668.5, 448)]]          # 白石路：城东到修道院、城北到安魂教堂、南门到农舍、城西北到矿场


def smooth(P, n=6):
    """把折线变成顺的弯线（过每个点）"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(n) / n: o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-1]]
RIVER = smooth(RIVER); ROADS = [smooth(p, 5) for p in ROADS]


def dist_own(g):
    """离国界多远（地图单位），外面为正、里面为负"""
    m = (g.own > .5).astype(np.uint8); return (cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5)) * g.res


def hash2(a, b, s):
    """两个整数 → 0～1 的固定随机数"""
    q = np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453; return (q - np.floor(q)).astype(np.float32)


def fields(g, a=-.20, Lu=21., Lv=12.5):
    """又长又直的大块田。先分成一片一片，每片里再切成平行的长条，横的竖的都有。返回（每块的随机数, 离田埂多远, 离地界多远, 这块横着还是竖着）"""
    x, y = g.xx - 760, g.yy - 500; c, s = np.cos(a), np.sin(a); u, v = x * c + y * s, -x * s + y * c; j = np.floor(v / Lv); u2 = u + hash2(j, 0, 1) * Lu; i = np.floor(u2 / Lu); pu, pv = u2 - i * Lu, v - j * Lv; o = hash2(i, j, 2) < .42; n = np.where(o, np.round(Lu / (2.6 + 1.6 * hash2(i, j, 3))), np.round(Lv / (2.3 + 1.5 * hash2(i, j, 3)))); L, p = np.where(o, Lu, Lv), np.where(o, pu, pv); w = L / n; k = np.floor(p / w); q = p - k * w
    return hash2(i * 7 + k, j * 13 + k * 3, 5), np.minimum(q, w - q), np.minimum(np.minimum(pu, Lu - pu), np.minimum(pv, Lv - pv)), o


def before(g):
    """城墙外的山脚压平，别埋住城墙；西北抬成高原；挖弯河"""
    g.dd = dist_own(g); near = 1 - g.ramp(g.dd, 1.4, 4.6); g.H = g.H + (FOOT - g.H) * near; g.mt = g.mt * (1 - near)
    e = np.maximum((g.xx - 704) * .92 + (g.yy - 452) * .30, (g.yy - 457) * 1.0 + (g.xx - 690) * .12) + g.noise(.055, 31, 4) * 3.2 + g.noise(.2, 32, 3) * .7          # 高原的边：小于 0 在高原上
    g.high = 1 - g.ramp(e, -1.9, .3); g.H = g.H + g.high * 3.1 * g.V * g.ramp(g.dd, 3, 7); g.scarp = np.exp(-((e + .8) / 1.2) ** 2)
    g.river(RIVER)


def shape(g):
    ramp, noise, xx, yy = g.ramp, g.noise, g.xx, g.yy; near = 1 - ramp(g.dd, .8, 2.6); g.H = g.H + (FOOT - g.H) * near; g.H = g.H + (TOP - g.H) * ramp(-g.dd, .9, 1.6); out = ramp(g.dd, 1.5, 4)
    for x, y, r, a, b in PADS: q = np.hypot(xx - x, yy - y) / r; m = 1 - ramp(q, a, b); g.H = g.H + (float(np.median(g.H[1 - ramp(q, .75, 1.15) > .9])) - g.H) * m * .9
    pad = np.max([1 - ramp(np.hypot(xx - x, yy - y) / r, .95, 1.25) for x, y, r, *_ in PADS], 0); river = g.path([p[:2] for p in RIVER]); road = np.min([g.path(p) for p in ROADS], 0); hill = ramp(g.hill, .06, .22)
    roll = ramp(yy + noise(.03, 33, 3) * 6, 497, 512) * (1 - ramp(xx, 728, 744)); g.H = g.H + (np.maximum(noise(.035, 34, 3), -.25) * 3.0 + .75 + noise(.09, 35, 3) * .6) * roll * g.V * out          # 南边的缓坡
    # 田：东南平原，再沿河往北铺一点
    f = np.exp(-(np.hypot((xx - 777) / 40, (yy - 502) / 25)) ** 5); f = np.maximum(f, np.exp(-(np.hypot((xx - 786) / 15, (yy - 468) / 20)) ** 4) * .9); f = ramp(f + noise(.07, 36, 3) * .16, .35, .6) * (1 - pad) * (1 - hill) * ramp(g.dd, 5, 8) * ramp(river, 1.6, 2.6) * (1 - roll * .9)
    rnd, eb, bb, way = fields(g); wheat = ramp(rnd, .52, .54) * (1 - ramp(rnd, .985, .99)) * np.exp(-(np.hypot((xx - 772) / 34, (yy - 505) / 21)) ** 4); g.H = g.H + f * ((rnd - .5) * .20 + wheat * .16) * ramp(eb, .06, .22) - f * .16 * (1 - ramp(eb, .05, .2))
    # 树：地界上一排排矮树、河边、小石丘和山脚、安魂教堂后头一片林子
    row = f * (1 - ramp(bb, .28, .62)) * ramp(noise(.11, 37, 3), -.12, .1); bank = np.exp(-((river - 2.1) / .9) ** 2) * ramp(noise(.09, 38, 3), .02, .2); wood = np.maximum.reduce([g.spot(746, 437, 13, 4.5, 3), g.spot(731, 468, 6, 7, 3) * .8, hill * .75 * ramp(yy, 470, 480), g.spot(690, 514, 20, 7, 3) * .7, g.spot(722, 521, 12, 5, 3) * .7, g.spot(712, 441, 7, 5, 3) * .6]); copse = ramp(noise(.13, 43, 3), .50, .72) * (1 - f) * (1 - hill) * ramp(g.dd, 3, 6) * (1 - ramp(np.hypot((xx - 731) / 76, (yy - 474) / 69), .80, .95))          # 草地上零散的小树丛
    def fn(acc, dx, dy, r, s): t = np.sqrt(np.maximum(.42 * (.55 + .7 * r) - (dx * dx + dy * dy), 0)); return [t] if acc is None else [np.maximum(acc[0], t)]
    crown = g.cells(fn, .95, 66)[0]; tree = np.clip(np.maximum(ramp(wood * ramp(noise(.075, 39, 5), .02, .32), .15, .5), np.maximum(np.maximum(row, bank), copse)), 0, 1) * out * (1 - pad * .9) * ramp(river, 1.2, 1.7) * ramp(road, .5, 1.1) * g.land; g.H = g.H + tree * crown * 1.15 * g.S
    path = (1 - ramp(road + noise(.5, 40, 3) * .10, .12, .30)) * (.45 + .55 * ramp(noise(.22, 41, 3), -.5, .1)) * (1 - hill * .5) * ramp(river, .9, 1.6) * (1 - ramp(f, .1, .5)); flower = np.clip(np.maximum(np.exp(-(np.hypot((xx - 743.5) / 17, (yy - 454) / 12)) ** 3), np.exp(-((g.dd - 7) / 5) ** 2) * .75), 0, 1) * out * (1 - f) * (1 - hill) * (1 - tree)
    other = g.blur(((g.nat > 0) & (g.own < .5)).astype(np.float32), .35); sp = np.hypot((xx - 731) / 76, (yy - 474) / 69) + noise(.045, 42, 4) * .10; spread = (1 - ramp(sp, .82, 1.14)) * (1 - other)          # 颜色铺到哪：以城和东边两座教堂为中心的一个椭圆，软着退成灰；邻国的地砖一格不染
    g.C = g.C + (np.float32([.27, .28, .24]) - g.C) * (spread * (1 - hill * .55))[..., None]
    return dict(field=f, rnd=rnd, edge=eb, wheat=wheat * f, tree=tree, high=g.high, scarp=g.scarp, path=path, flower=flower, spread=spread, roll=roll, way=way)


def after(g):
    """南边缓坡的低处别低过海面，不然会露出一点点海"""
    dry = g.riv < .02; g.H = np.where(dry & (g.H < .45), .45 + (g.H - .45) * .08, g.H); return {}

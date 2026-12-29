"""维多利亚的地貌：两条窄河、台地南沿的小湖、浅水洼、台地的平顶缓坡、起伏的草地、方块田的树篱、黑林。山、海岸、版图不动。依据和取舍见 docs/near-art/进度-维多利亚近景.md"""
import numpy as np, cv2
from overlay import fbm
import vic


def valley(g, P, top, end, wide=2.6):
    """河从小山里过：把河两边的地顺成一条往下走的浅谷，不然河会爬坡"""
    Q = np.array(P, float); best = np.full(g.xx.shape, 1e9, np.float32); z = np.zeros_like(best); n = len(Q) - 1
    for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])):
        v = (b - a)[:2]; t = np.clip(((g.xx - a[0]) * v[0] + (g.yy - a[1]) * v[1]) / (v @ v), 0, 1); d = np.hypot(g.xx - a[0] - t * v[0], g.yy - a[1] - t * v[1]); m = d < best; best = np.where(m, d, best); z = np.where(m, top + (end - top) * (i + t) / n, z)
    tgt = z + np.maximum(best - .7, 0) * .75; k = np.exp(-(best / wide) ** 4); g.H = np.where(g.H > tgt, g.H + (tgt - g.H) * k, g.H); return best


def crowns(g, wood, high, f=1.75, seed=61):
    """连成一片的林子：g.trees 会按花纹挖掉大半，黑林要密，自己鼓树冠"""
    def fn(acc, dx, dy, r, s): t = np.sqrt(np.maximum(.46 * (.5 + .8 * r) - (dx * dx + dy * dy), 0)) * (.7 + .6 * r); return [t] if acc is None else [np.maximum(acc[0], t)]
    c = g.cells(fn, f, seed)[0]; g.H = g.H + g.blur(g.ramp(wood, .15, .55), .15) * c * high * g.S; return g.ramp(wood, .15, .5) * g.ramp(c, .05, .35)


def before(g):
    valley(g, vic.WEST, 4.2, 2.75); valley(g, vic.WEST2, 3.3, 3.2, 1.6); valley(g, vic.EAST[-24:-6], 3.1, 2.6, 2.2); valley(g, vic.EAST[-7:], 2.6, .5, 1.9)
    h0 = g.H.copy()
    for P in (vic.WEST, vic.WEST2, vic.EAST): g.river(P)
    g.H = g.H + (h0 - g.H) * .62          # g.river 按大江挖得深，窄河会成一道裂缝；填回来一多半，只留浅浅一道
    # 台地下的小湖：水面和谷地差不多高，不能用 g.lake（它会一直挖到海平面，成了一个坑）
    m = np.zeros((g.h, g.w), np.uint8); cv2.fillPoly(m, [np.round((np.array(vic.LAKE, float) - [g.X0, g.Y0]) / g.res * 16).astype(np.int32)], 1, 8, 4); dd = (cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5)) * g.res + g.noise(.16, 95, 4) * .45; k = 1 - g.ramp(dd, .4, 2.6); g.H = g.H + (np.where(dd < .1, 3.0, np.minimum(g.H, 3.05 + dd * .12)) - g.H) * k; w = 1 - g.ramp(dd, -.12, .08); g.riv = np.maximum(g.riv, w); g.land = g.land * g.ramp(dd, .2, 1.6); g._added(w > .05)


def shape(g):
    x, y, S, ramp = g.xx, g.yy, g.S, g.ramp; L = g.L; own = g.own; land = g.land; C = L['cities']; flat = 1 - ramp(g.hill, .08, .4); clear = np.ones_like(g.H)
    for q in (*C.values(), *L['hamlets'].values()): clear = np.minimum(clear, ramp(np.hypot(x - q['at'][0], y - q['at'][1]) + fbm(x, y, .2, 371, 3) * .5, q['r'] * .95, q['r'] * 1.1 + 1.6))
    # 草地的起伏：大而缓；塔拉更碎更野
    tara = vic.TARA(x, y) * own; roll = g.noise(.040, 301, 4) * 2.6 + g.noise(.11, 302, 3) * .7; g.H = g.H + (roll + tara * g.noise(.14, 303, 4) * .9) * S * land * flat * clear * own
    # 台地：北边两级平顶，坡脚往南，边缘弯弯曲曲
    p = (424 - y) / 9 + g.noise(.034, 311, 3) * .75 + ramp(x, 566, 584) * .5 - .5 - ramp(x, 640, 650) * .6; st = ramp(p, .40, .56) * .95 + ramp(p, 1.25, 1.42) * 1.05; up = ramp(x, 566, 578) * flat * own * land * (.25 + .75 * ramp(g.noise(.07, 312, 3), -.35, .35)); g.H = g.H + st * up * S * 1.7; scarp = np.clip(4 * ramp(p, .36, .60) * (1 - ramp(p, .36, .60)) + 4 * ramp(p, 1.21, 1.46) * (1 - ramp(p, 1.21, 1.46)), 0, 1) * up
    # 西南的矮丘：坡面圆，露一点石头
    hum = ramp(x, 550, 556) * (1 - ramp(x, 588, 592)) * ramp(y, 464, 470) * own * land * clear; g.H = g.H + hum * ramp(g.noise(.075, 321, 3), -.1, .9) * 2.4 * S; rock = ramp(g.noise(.30, 322, 4, True), .80, .92) * ramp(g.noise(.05, 323, 3), .05, .5) * np.clip(hum + tara * .9, 0, 1) * land * clear; g.H = g.H + rock * g.noise(.8, 324, 3, True) * .9 * S
    k = g.spot(556.8, 486.2, 4.4, 2.3, 3) * .85; g.H = g.H + (np.minimum(g.H, 2.95) - g.H) * k * (g.d > .3)          # 卡拉顿码头南边的一道小脊压低一点，别挡住码头
    # 方块田和树篱
    farm = vic.farmland(x, y) * own * flat * land * clear; r, r2, d, hed, ph = vic.fields(x, y); g.H = g.H + (g.blur(g.H, 1.1) - g.H) * farm * .7; tr = g.noise(1.1, 331, 3); hedge = farm * hed * (1 - ramp(d, .10, .30)) * ramp(tr, -.55, -.05); upl = vic.upland(x, y) * own * flat * land * clear; R2, r3, d2, hed2, _ = vic.fields(x + 31, y + 17, 1.45); hedge = np.maximum(hedge, upl * (R2 * 0 + 1) * hed2 * (1 - ramp(d2, .10, .28)) * ramp(tr, -.45, .0)); g.H = g.H + g.blur(hedge, .05) * (.55 + .6 * ramp(tr, .1, .7)) * S * 1.25
    # 水洼：地压平
    w, m = vic.pools(x, y); w = w * own * land * flat; m = m * own * land; g.H = g.H + (g.blur(g.H, 1.6) - .10 * S - g.H) * np.clip(w * 1.0 + m * .55, 0, 1); 
    # 树：田里零星几团，台地坡脚一条，河边一段一段；再就是黑林
    dW, dE = g.path(vic.XY(vic.WEST)), g.path(vic.XY(vic.EAST)); bank = np.maximum(np.exp(-((dW - 1.1) / .7) ** 2), np.exp(-((dE - 1.1) / .7) ** 2)) * ramp(g.noise(.16, 341, 3), .0, .45); can = np.clip(farm * ramp(g.noise(.05, 342, 3), .1, .7) * .8 + bank * 1.2 + scarp * ramp(g.noise(.09, 343, 3), -.2, .4) + hum * .75 + own * flat * .85 * ramp(g.noise(.05, 344, 3), .0, .6) * (1 - tara * .5) * (1 - farm) + ramp(g.hill, .2, .5) * own * .35 * ramp(g.noise(.09, 346, 3), .1, .6), 0, 1) * own * (1 - m * .8)
    wood = g.trees(can, (land, clear, 1 - w), seed=88, high=1.0); g.H = g.H + g.noise(.26, 351, 4) * .34 * S * land * flat * clear * own * (1 - farm * .6) * (1 - m); q = C['nasiersha']; bw = vic.blackwood(x, y, q['at'], q['r']) * own * land * (1 - ramp(g.hill, .5, .9))
    for n in ('苇草', '死芒', '风笛'):
        a = L['people'].get(n)
        if a: bw = bw * ramp(np.hypot(x - a[0], (y - a[1] - .6) * 1.15), 2.2, 3.9)
    c2 = C['xiaoqiu']; bw = bw * ramp(np.hypot(x - c2['at'][0], y - c2['at'][1]), c2['r'] * 1.12, c2['r'] * 1.3); black = crowns(g, bw * land * clear * ramp(g.noise(.13, 345, 4), -.75, -.35), 1.0)
    return dict(tara=tara, scarp=scarp, rock=rock, hedge=np.clip(g.blur(hedge, .04) * 1.3, 0, 1), farm=farm, upl=upl, pool=w, marsh=m, wood=wood, black=black, hum=hum)

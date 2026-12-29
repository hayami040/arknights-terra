"""萨米自己的地貌，照 docs/near-art/sami.md 第 4 节：从北到南冻原、冬牙群山、黑森林、沼泽四级；沼泽里没冻的水面；察帕特脚下整平一块。
水面和沼泽一样高（不挖到海平面），高度记在 layers['water']。山只在国土里现成的脊上加高，不超过 4。海岸、版图不动。"""
import numpy as np, cv2
# 岸线都写成地图坐标。湖是察帕特的中庭，跟着城走：城心 (464.5,156.5)、半径 10
CX, CY, CR = 464.5, 156.5, 10
LAKE = [(CX + x * CR, CY - y * CR) for x, y in ((-.54, .58), (-.36, .54), (-.16, .44), (.08, .46), (.26, .36), (.30, .12), (.20, -.12), (.02, -.26), (-.18, -.28), (-.34, -.16), (-.40, .06), (-.52, .20), (-.58, .40))]
POND = [(449.2, 146.2), (450.2, 144.2), (452.6, 143.0), (455.6, 142.9), (458.2, 143.8), (459.2, 145.4), (458.0, 147.2), (455.6, 148.6), (452.8, 148.9), (450.2, 148.0)]          # 泽地水塘，远山站在这里
MERE = [(468.2, 146.2), (469.6, 144.9), (471.8, 145.2), (473.6, 146.0), (475.6, 147.6), (474.6, 148.9), (472.2, 148.8), (469.8, 148.2)]          # 集市脚下的浅水
CHAN = [[(459.6, 151.6, .55), (458.4, 149.8, .42), (457.4, 147.8, .5)], [(458.6, 145.4, .4), (461.8, 146.3, .26), (464.2, 145.6, .32), (466.4, 146.5, .26), (469.0, 146.4, .4)], [(450.4, 146.8, .40), (447.6, 147.9, .26), (445.4, 146.4, .22), (441.8, 146.9, .10)]]
PEAKS = [(484.0, 111.5, 7.5, 4.0, 11), (491.5, 114.8, 8.0, 4.0, 13), (497.5, 120.5, 7.0, 3.6, 15), (469.0, 112.8, 6.5, 3.4, 17), (461.5, 112.4, 7.0, 3.2, 19), (453.0, 114.8, 6.5, 3.0, 21)]          # 冬牙群山：东高西低连成一道；岩窟豁口正北留空，光要从那里穿过来
HOLE = (-8, -18)          # 国土正中那格空洞（481,130）


def dist(g, pts, wob):
    m = np.zeros((g.h, g.w), np.uint8); cv2.fillPoly(m, [np.round((np.array(pts, float) - [g.X0, g.Y0]) / g.res * 16).astype(np.int32)], 1, 8, 4)
    return (cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5)) * g.res + g.noise(.16, 95, 4) * wob * g.S


def before(g):
    from hexgrid import hexes
    _, corners, _ = hexes(g.L['hex_file']); m = np.zeros((g.h, g.w), np.uint8); cv2.fillPoly(m, [np.round((corners(*HOLE, 1.004) - [g.X0, g.Y0]) / g.res * 16).astype(np.int32)], 1, 8, 4); g.hole = g.blur(m * 1., .5); up = g.hole * (1 - np.clip(g.pl, 0, 1)); g.H = g.H * (1 - .55 * up) + up * 5.6 * g.V          # 空洞抬到和四周的地砖一样高：林子要平平地铺过去
    flat = np.hypot((g.xx - 459) / 7, (g.yy - 146) / 5) < 1; g.zw = zw = float(np.median(g.H[flat])) - .12          # 沼泽的水面高度
    dd = np.minimum(np.minimum(dist(g, LAKE, .9), dist(g, POND, 1.5)), dist(g, MERE, 1.5))
    for P in CHAN:
        P = np.array(P, float); c = np.full(g.xx.shape, 1e9, np.float32)
        for a, b in zip(P[:-1], P[1:]): v = (b - a)[:2]; t = np.clip(((g.xx - a[0]) * v[0] + (g.yy - a[1]) * v[1]) / (v @ v), 0, 1); c = np.minimum(c, np.hypot(g.xx - a[0] - t * v[0], g.yy - a[1] - t * v[1]) - (a[2] + (b[2] - a[2]) * t))
        dd = np.minimum(dd, c + g.noise(.42, 23, 4) * .75 * g.S)          # 岸线参差，别画成一条匀线
    g.dd = g.blur(dd, .10); q = np.hypot((g.xx - CX) / 1.02, g.yy - CY - .4) / CR + g.noise(.06, 24, 3) * .06; g.shelf = shelf = 1 - g.ramp(q, 1.0, 1.32)          # 察帕特脚下：整平一块，比水面高一点
    q = g.L['cities']['zedi']; e = np.hypot(g.xx - q['at'][0], g.yy - q['at'][1]) / q['r'] + g.noise(.06, 25, 3) * .05; g.flat2 = f2 = 1 - g.ramp(e, 1.02, 1.55); lim = zw + .30 + .045 * np.maximum(q['at'][1] + 4 - g.yy, 0) + .02 * np.maximum(g.xx - q['at'][0], 0); g.H = g.H + (np.minimum(g.H, lim) - g.H) * f2; g.mt = g.mt * (1 - f2 * .92)          # 集市脚下的雪丘压平，不然东南角的屋脚埋在雪里
    for x, y, r, h, s in PEAKS: g.peak(x, y, r, h, seed=s, sharp=1.3)
    g.H = g.H + (zw + .38 - g.H) * shelf; g.mt = g.mt * (1 - shelf * .96); wet = 1 - g.ramp(dd, .3, 2.2); g.mt = g.mt * (1 - wet); g._added(dd < 0)


def shape(g):
    own = np.maximum(g.own, g.hole); L = g.L; C = L['cities']; out_ = cv2.distanceTransform((own < .5).astype(np.uint8), cv2.DIST_L2, 5) * g.res + g.noise(.07, 40, 4) * 2.6; near = 1 - g.ramp(out_, .3, 8.5)          # near：颜色漫出国境的一圈，大约半格
    wy = g.yy + g.noise(.05, 31, 4) * 3.4 * g.S + g.noise(.16, 32, 3) * 1.2 * g.S; cliff = np.exp(-(np.hypot((g.xx - 478) / 15, (g.yy - 119.0) / 4.2)) ** 4) * g.ramp(g.hill, .02, .2); snow = 1 - np.clip(g.ramp(g.slope(.6) + g.noise(.22, 30, 4, True) * .35, .62, 1.15) + cliff * .9 * g.ramp(g.noise(.20, 29, 4), -.9, .1), 0, 1)          # cliff：岩窟脚下那道背光的黑崖，托头像
    # 黑森林：y 123–138，西边从国界铺到东边国界，东头顺坡长上去；疏密靠花纹
    east = g.ramp(g.xx, 484, 494); top = 122.2 - 1.2 * east; bot = 137.6 + 2.6 * east + 1.2 * g.ramp(452 - g.xx, 0, 12); band = g.ramp(wy, top - 1.2, top + 1.4) * (1 - g.ramp(wy, bot - 1.0, bot + 1.6)); wood = band * g.ramp(own, .35, .8) * (.62 + .38 * g.ramp(g.noise(.09, 33, 4), -.5, .3))
    wood = np.maximum(wood, .30 * g.ramp(own, .5, .9) * g.ramp(g.noise(.075, 34, 4), .30, .62) * g.ramp(wy, 104, 110) * (1 - band) * (1 - g.ramp(wy, 150, 156)) * (1 - g.ramp(g.slope(1.2), .7, 1.2)))          # 林子外边零星几丛
    for n, r0, r1 in (('chapat', 1.02, 1.12), ('zedi', .86, .98), ('zushu', .60, .74), ('yanku', .74, .86)): q = C[n]; e = np.hypot(g.xx - q['at'][0], (g.yy - q['at'][1]) * (1.5 if n == 'yanku' else 1)) / q['r']; wood = wood * g.ramp(e, r0, r1)
    wood = wood * g.ramp(np.hypot(g.xx - 454.6, (g.yy - 135.4) * 1.3), 3.0, 4.2)          # 族树前面留一小片空地
    for x, y, r in ((467.4, 128.6, 1.7), (485.6, 136.0, 1.5)): wood = wood * g.ramp(np.hypot(g.xx - x, (g.yy - y) * .8), r * .7, r * 1.15)          # 原初森林的空地、白鹿那块
    az = np.deg2rad(20.); dx, dy = g.xx - 475.35, g.yy - 114.23; wood = wood * np.maximum(g.ramp(np.abs(dx * np.cos(az) + dy * np.sin(az)), .9, 1.7), g.ramp(g.yy, 124.2, 125.2))          # 岩窟豁口漏出来的那条光上不长树
    wood = wood * g.ramp(g.dd, .3, 1.0) * g.ramp(g.d, 1, 2.5); fw = g.blur(band * own, .5)
    tundra = own * (1 - g.ramp(wy, 105, 110)); st = g.ramp(g.noise(.17, 35, 5, a=.18, sx=.34, sy=2.1), .12, .62) * tundra * g.ramp(g.noise(.04, 36, 3), -.6, .2)          # 冻原：黑石头和枯草一条一条露出来
    marsh = own * g.ramp(wy, 136, 141) * (1 - g.ramp(g.hill, .12, .4)); logs = g.ramp(g.noise(.30, 37, 4, a=-.12, sx=.30, sy=2.4), .55, .95) * marsh * g.ramp(g.dd, .15, .6); reed = g.ramp(g.noise(.12, 38, 4, a=.05, sx=.5, sy=1.8), .25, .8) * marsh * (1 - g.ramp(g.dd, 1.2, 4.2)) * g.ramp(g.dd, 0, .4)
    m = g.ramp(-g.dd, -.06, .10); lin = lambda *c: np.array(c, np.float32); mixc = lambda A, c, t: A + (lin(*c) - A) * t[..., None]
    keep = np.maximum(near, own); C_ = mixc(g.C, (.62, .66, .74), keep); C_ = mixc(C_, (.085, .10, .135), keep * (1 - snow) * g.ramp(g.hill, .04, .3)); C_ = mixc(C_, (.16, .13, .11), np.clip(st * .8 + reed * .5 + logs * .7, 0, 1)); C_ = mixc(C_, (.045, .05, .065), np.clip(fw, 0, 1) * .8); g.C = mixc(C_, (.052, .075, .115), m)
    g.H = g.H - st * .10 * g.S + logs * .22 * g.S + g.land * own * (1 - band) * g.ramp(g.noise(.10, 39, 4, a=.3, sx=.6, sy=1.6), .1, .9) * .34 * g.S * (1 - m)          # 雪垄
    return dict(water=m, smooth=np.clip(m + g.shelf * .5, 0, 1), forest=wood, floor=np.clip(fw, 0, 1), snow=snow, tundra=st, marsh=marsh, logs=logs, reed=reed, near=near, hole=g.hole, shelf=g.shelf)


def after(g):
    # 岩窟的豁口正对太阳（北偏东 20°）。豁口南边垫一条缓坡，坡比光平，穿过来的光才落得到雪上（搭岩窟的人算的）
    q = g.L['cities']['yanku']; R_, (cx, cy) = q['r'], q['at']; at = lambda x, y: float(g.H[int((y - g.Y0) / g.res), int((x - g.X0) / g.res)]); base = max(.3 * g.V, float(np.percentile([at(cx + R_ * f * np.cos(t), cy + R_ * f * np.sin(t)) for t in np.linspace(0, 6.28, 16) for f in (.3, .6, .9)], q.get('sit', 70)))); az = np.deg2rad(20.)
    dx, dy = g.xx - 475.35, g.yy - 114.23; s = (dx * np.sin(az) - dy * np.cos(az)) / R_; w = np.abs(dx * np.cos(az) + dy * np.sin(az)); m = (1 - g.ramp(w, .85, 2.2)) * g.ramp(s, -1.62, -1.40) * (1 - g.ramp(s, -.22, -.12)); g.H = g.H + (base + R_ * (.12 - .14 * (.10 - s)) - g.H) * m
    k = g.spot(479.3, 116.3, 1.7, 1.5); g.H = g.H + (np.minimum(g.blur(g.H, 1.6), base + .3) - g.H) * k * (g.H > base)          # 戳进东侧崖脚的雪尖压平
    dd = g.dd; b = g.ramp(dd, -.02, .62); land = np.maximum(g.H, g.zw + .10); t = np.clip((dd - .62) / .8, 0, 1); g.H = np.where(dd < 0, g.zw, g.zw + (land - g.zw) * b * (1 - t) + (g.H - g.zw) * t).astype(np.float32); print('沼泽水面高度', round(g.zw, 3), '最高的山', round(float(g.H[g.own > .5].max()), 2))

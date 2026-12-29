"""东国自己的地貌：圆顶苔山一座座分开、山脚留平地给雾；御机西边一条河、露华村西北一片湖；河滩苇草；北边石头多。
照 docs/near-art/higashi.md 第 4 节。山和平地的位置照远景，圆顶最多比原来高 1.5 个场景单位（合远景 4）。"""
import numpy as np, cv2
RIVER = [(1033.4, 156.5, .35), (1034.6, 160.5, .75), (1036.6, 164.2, 1.0), (1036.2, 168.6, 1.1), (1037.3, 173.2, 1.2), (1037.0, 178.4, 1.25), (1036.0, 183.0, 1.3), (1036.8, 187.6, 1.35), (1036.0, 192.4, 1.4), (1033.8, 197.0, 1.4), (1033.6, 203.5, 1.4)]
LAKE = [(1044.6, 148.2, .9), (1046.0, 147.4, 1.75), (1047.6, 147.6, 1.9), (1049.0, 148.4, 1.2)]          # 约 6×3.8；当宽一截的江来挖，水面留在山上，不沉到海平面
PADS = {'yuji': (1.12, 1.0), 'jinja': (1.05, .95), 'luhua': (1.05, .95), 'suochuan': (1.05, .8)}

LIFT = {'jinja': (.20, .95, 1.12), 'luhua': (.12, .70, .92)}          # 抬多高、从哪抬到哪（半径）


def smooth(P, n=8):
    """几个点之间补成圆弯"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(q) for q in o + [Q[-2]]]


def before(g):
    z = float(np.median(g.H[g.spot(1046.8, 147.8, 2.2) > .5])); g.H = g.H + (z - g.H) * np.clip(g.spot(1046.8, 147.8, 4.6, 3.8, 4), 0, 1); g.river(smooth(RIVER)); g.river(smooth(LAKE))


def domes(g, f, seed, hmin=.45):
    """一座座圆顶小山：每格一座，取最高的那座，所以山和山之间是谷，不会糊成一片。返回 0～1 的高度"""
    wx, wy = g.noise(.11, seed + 5, 3) * .30, g.noise(.11, seed + 6, 3) * .30
    def fn(acc, dx, dy, r, s):
        q = np.hypot((dx + wx[s]) * (.80 + .35 * ((r * 7.3) % 1)), (dy + wy[s]) * (.95 + .4 * ((r * 3.7) % 1))) / (.50 + .22 * ((r * 11.1) % 1)); t = np.clip(1 - q * q, 0, 1) ** .85 * (hmin + (1 - hmin) * r); return [t] if acc is None else [np.maximum(acc[0], t)]
    return g.cells(fn, f, seed)[0]


def shape(g):
    xx, yy, ramp, noise, S = g.xx, g.yy, g.ramp, g.noise, g.S; L = g.L
    near = ramp(g.blur(g.own, 1.6), .06, .75); bank = np.exp(-(np.maximum(1031.2 - xx, xx - 1040.5) / 3.0).clip(0) ** 2) * ramp(yy, 165, 172) * (1 - ramp(yy, 194, 201)); near = np.maximum(near, bank * .9)
    pad = np.zeros_like(xx)
    for n, (a, b) in PADS.items():
        q = L['cities'][n]; r = np.hypot(xx - q['at'][0], (yy - q['at'][1]) * (1.12 if n != 'jinja' else 1)) / q['r']; pad = np.maximum(pad, (1 - ramp(r, a * .92, a * 1.28)) * b)
    # 本国的山先磨圆（共用部分补的尖棱在这里不要），再长出圆顶
    base = g.blur(g.H, 1.5); g.H = g.H + (base - g.H) * near * .86 * g.land
    for n in PADS:          # 城脚下削平：往这一圈的中间高度靠
        q = L['cities'][n]; r = np.hypot(xx - q['at'][0], yy - q['at'][1]) / q['r']; m = (1 - ramp(r, .92, 1.5)) * g.land; z = float(np.percentile(g.H[r < .9], 62)); g.H = g.H + (z - g.H) * m * .92
    big, mid = domes(g, .066, 31), domes(g, .15, 47); wet = ramp(g.blur(g.riv, .8) + (g.d < .2) * 1., .02, .35); wet = np.maximum(wet, g.spot(1046.8, 147.8, 3.6, 2.9, 6)); free = near * (1 - pad) * (1 - wet) * g.land * (1 - bank * .75)
    north = 1 - ramp(yy, 146, 168); hill = big * 2.0 + mid * .55 * (.4 + .6 * (1 - big)); g.H = g.H + free * (hill - .62)
    q = L['hamlets']['shansi']['at']; pk = np.clip(1 - np.hypot(xx - q[0], yy - q[1]) / 4.6, 0, 1); g.H = g.H + (ramp(pk, 0, .9) * .88) * g.own          # 山寺那座山：连圆顶一起，比远景高出不到 4 个远景单位
    over = np.maximum(g.H - (g.blur(g.up('H'), 1.0) + 3.1) * g.V, 0); g.H = g.H - over * .92 * g.own          # 定稿规定：加高不超过远景 4 个单位，树冠再占一点，山头封在 3.1
    low = 1 - ramp(hill, .35, 1.15)          # 山脚：雾待的地方
    # 树：迎光的坡上成团；枫林集中在露华村背后一整片；人站的地方不长
    clear = np.ones_like(xx)
    for x, y in L['people'].values(): clear = clear * (1 - np.exp(-(np.hypot((xx - x) / 2.0, (yy - y) / 1.7)) ** 4))
    q = L['cities']['luhua']; mx = np.exp(-(np.hypot((xx - q['at'][0] - .8) / 10.0, (yy - q['at'][1] + 4.6) / 6.0)) ** 4) * ramp(g.blur(g.own, .8), .25, .7) * (1 - np.clip(pad * 1.3, 0, 1)) * (1 - wet) * clear * ramp(xx, 1049.6, 1051.4)
    def crowns(f, seed):
        def fn(acc, dx, dy, r, s): t = np.sqrt(np.maximum(.40 * (.24 + 1.15 * r * r) - (dx * dx + dy * dy), 0)); return [t, r * (t > 0)] if acc is None else [np.maximum(acc[0], t), np.where(t > acc[0], r, acc[1])]
        return g.cells(fn, f, seed)
    c1, id1 = crowns(1.02, 61); green = free * clear * (1 - mx) * ramp(noise(.10, 79, 5) + .34 * hill - .30 * north + .30 * ramp(yy, 186, 194) + .14 * ramp(xx, 1050, 1056) * ramp(yy, 158, 164), .02, .34); wood = ramp(green, .18, .5); red = ramp(mx + noise(.22, 83, 3) * .22, .42, .62)
    c3, _ = crowns(1.75, 67); soft = g.blur(np.maximum(wood, red), .10); tree = np.maximum(c1 * 1.05, c3 * .62); tree = tree * np.clip(1 + .42 * noise(2.1, 69, 3) + .25 * noise(.8, 70, 2), .45, 1.5); g.H = g.H + soft * tree * .66          # 大小两档树冠套着长，不排成一串一样大的珠子
    # 苔：短而厚的小包；北边苔薄、露石头
    c2, _ = crowns(2.6, 71); moss = near * (1 - np.maximum(wood, red)) * (1 - pad * .55) * (1 - wet) * g.land; g.H = g.H + moss * (c2 * .13 + .05 * noise(.7, 72, 4))
    def stone(acc, dx, dy, r, s): t = np.clip(1 - np.maximum(np.abs(dx + dy * .3) * 1.5, np.abs(dy - dx * .2) * 1.9) / (.26 + .34 * ((r * 5.1) % 1)), 0, 1) * (r > .90); return [t] if acc is None else [np.maximum(acc[0], t)]
    st = g.cells(stone, .52, 91)[0] * free * clear * np.clip(.35 + .9 * north, 0, 1) * (1 - wood) * (1 - red); st = st * ramp(noise(.09, 93, 3), -.1, .35); g.H = g.H + ramp(st, 0, .6) * .22 + st * .22
    # 河滩：半人高的苇草，顺风倒
    reed = np.clip(np.exp(-(np.clip(g.path(RIVER) - 1.0, 0, 9) / 1.9) ** 2) * ramp(yy, 160, 168) * (1 - wet) * (1 - np.clip(pad * .8, 0, 1)) * near, 0, 1) * clear; g.H = g.H + reed * (.10 * noise(1.5, 101, 3, True, a=.35, sx=.6, sy=1.6) + .05)
    # 航道：锁川出城往东南一道宽而浅的压痕，两边化进苔里
    way = np.exp(-(g.path([(1014.5, 136), (1016.5, 140), (1017.2, 145), (1019.5, 151), (1024.5, 156)]) / 1.25) ** 4) * ramp(yy, 136.5, 139.5) * (1 - ramp(yy, 150, 156)) * free; g.H = g.H - way * .16
    for n, (up, r0, r1) in LIFT.items():          # 神社、村子的底座边上培一圈土，不然像一个盘子搁在地上
        q = L['cities'][n]; r = np.hypot(xx - q['at'][0], yy - q['at'][1]) / q['r']; g.H = g.H + up * ramp(r + noise(.3, 111, 3) * .05, r0, r1) * (1 - ramp(r, r1 + .10, r1 + .6)) * (1 - wet)
    od = cv2.distanceTransform((g.own < .5).astype(np.uint8), cv2.DIST_L2, 5) * g.res          # 离国土多远，雾围着国土一圈，靠它
    return dict(near=near, low=low * near, dome=np.clip(hill / 2.0, 0, 1), od=od, wood=wood * (1 - red), red=red, tone=id1, stone=np.clip(st * 3, 0, 1), reed=reed, way=way, pad=pad, bank=bank)

"""伊比利亚的地貌：陆上几座城脚下抹平；尖山磨圆（位置、高低次序不变）；盐漠是一片平滩，北边一道崖；峡道和三条水道只画成湿滩，高低不动；岸边一圈黑礁石；北边枯草丘；聚落边几小块田。
坐标照 docs/near-art/iberia.md 第 4 节。没有新增水面。"""
import numpy as np
# 印刷版地图上压在格子底下的峡道和三条水道（卡第 4 节），走向都往西北斜。(折线, 半宽)
WET = [([(671, 661), (661, 652), (649, 639)], 4.2), ([(698, 646), (690, 632), (679, 614)], 3.4), ([(717, 641), (711, 622), (704, 603), (702, 590)], 3.2), ([(731, 601), (724, 584), (715, 564)], 2.8)]
FLAT = {'granfaro': 1.22, 'yanfeng': 1.36, 'peierduoni': 1.5, 'beidi': 1.35, 'beidi2': 1.35}          # 抹平到半径的几倍
LEVEL = {'yalong': 6.6}
SALT = (724.5, 623.5, 13.6, 11.6)          # 盐漠：中心和两个半轴


def before(g):
    L = g.L; P = {**L['cities'], **L['hamlets']}; H = g.H; land = g.d >= 0
    # 盐漠：先压成平滩，再在雅隆镇脚下抬一道崖
    x, y, a, b = SALT; q = np.hypot((g.xx - x) / a, (g.yy - y) / b) + g.noise(.09, 201, 4) * .10; g.salt0 = m = (1 - g.ramp(q, .80, 1.12)) * (g.own > .3); H = H + (4.35 + g.noise(.05, 202, 3) * .25 - H) * m
    p = P['yalong']; d = np.hypot(g.xx - p['at'][0], g.yy - p['at'][1]) / p['r'] + g.noise(.12, 203, 4) * .05; up = (1 - g.ramp(d, .82, 1.10)) * (1 - g.ramp(g.yy, p['at'][1] + p['r'] * .70, p['at'][1] + p['r'] * .86)); H = np.where(up > 0, H + (6.4 - H) * up, H)
    foot = g.spot(745.5, 612.5, 8.5, 6., 4) * land; H = np.where(foot > 0, H + (np.maximum(H, 5.3) - H) * foot, H)          # 雅隆镇崖脚东南角太低，搭城的人埋在地下的碎石会露成高锥子，垫平
    for n, k in FLAT.items():
        p = P[n]; d = np.hypot(g.xx - p['at'][0], g.yy - p['at'][1]) / p['r'] + g.noise(.12, 204, 4) * .06; w = 1 - g.ramp(d, k * .82, k * 1.12); in_ = (d < k) & land; lv = float(np.percentile(H[in_], 40)) if n != 'granfaro' else 4.5; H = H + (lv - H) * w * land
    g.H = np.where(land, H, g.H); g.city = np.max([1 - g.ramp(np.hypot(g.xx - p['at'][0], g.yy - p['at'][1]) / p['r'], .8, 1.15) for n, p in P.items() if n not in ('gangdu', 'dengta', 'canlou', 'yanmo')], axis=0).astype(np.float32); g.hill0 = g.blur(g.mt, 1.0)
    keep = 1 - np.clip(np.maximum(g.city, m), 0, 1); g.mt = g.mt * keep                          # 抹平的地方不再算山，冲沟和山脊不往上长


def shape(g):
    xx, yy, ramp, noise, S = g.xx, g.yy, g.ramp, g.noise, g.S; own, land, d = g.own, g.land, g.d; H0 = g.H.copy()
    inn = g.blur(own, .8); round_ = inn * ramp(g.hill, .05, .4) * .72; sm = g.blur(g.H, 1.5 * S); g.H = g.H + (sm - g.H) * round_ * land          # 尖山磨圆，只在本国
    salt = np.clip(g.salt0 * land, 0, 1)
    # 湿滩：走向照印刷版，边是弯弯曲曲的，断成几截，不成一条线
    isle_ = g.spot(607, 592, 8.5, 7, 4); wet = np.zeros_like(g.H); wb = noise(.10, 210, 4)
    for i, (P, r) in enumerate(WET): dd = g.path(P) + wb * 2.6 + noise(.30, 211 + i, 3) * .8; wet = np.maximum(wet, (1 - ramp(dd, r * .35, r * 1.0)) * ramp(noise(.055, 215 + i, 3), -.75, -.15))
    calm = 1 - np.max([g.spot(x, y, r, r * .8) for x, y, r in ((701.8, 607.3, 8), (718.3, 597.3, 8))], axis=0); keep = (1 - np.clip(g.city * 1.2, 0, 1)) * (1 - ramp(g.salt0, .2, .7)); wet = np.maximum(wet, isle_ * ramp(noise(.10, 219, 4), -.1, .5)); wet = np.clip(wet * calm * keep * own, 0, 1) * ramp(d, .3, 1.2)
    low = g.blur(g.H, 1.2 * S); g.H = g.H + (low - .12 * S - g.H) * wet * .85          # 只抹平湿滩里的细碎，不挖
    # 盐碱：低处、近岸多，山上和北边少
    near = np.exp(-np.clip(d, 0, 60) / (13 * S)); north = 1 - ramp(yy + noise(.05, 220, 3) * 7, 558, 596); hill = np.clip(ramp(g.hill0, .16, .55), 0, 1); isle = g.spot(607, 591, 15, 15, 6); base = .74 + .42 * near - .60 * hill - .74 * north + .9 * isle + .42 * noise(.045, 221, 4) + .22 * noise(.16, 222, 4); alk = ramp(base, .22, .60) * own * land * (1 - salt)
    # 盐壳：一片一片的薄硬壳，边上翘一点
    def fn(acc, dx, dy, r, s):
        t = dx * dx + dy * dy
        if acc is None: return [t, np.full_like(t, 9.), r + 0 * t]
        a, b, c = acc; n = t < a; return [np.where(n, t, a), np.where(n, a, np.minimum(b, t)), np.where(n, r, c)]
    X0, Y0 = g.X, g.Y; a = .35; wx, wy = noise(.07, 224, 3) * 2.2, noise(.07, 225, 3) * 1.6; U, Q = X0 + wx, Y0 + wy; g.X, g.Y = (U * np.cos(a) + Q * np.sin(a)) * .72, (-U * np.sin(a) + Q * np.cos(a)) * 1.3          # 顺着一个方向拉长，像刮刀一片片刮上去
    f1, f2, rid = g.cells(fn, .36, 223); e1 = np.sqrt(f2) - np.sqrt(f1); g1, g2, rid2 = g.cells(fn, .85, 226); e2 = np.sqrt(g2) - np.sqrt(g1); g.X, g.Y = X0, Y0; crust = ramp(e1, .02, .12); sal = np.maximum(alk, salt); shard = np.clip(rid * .7 + rid2 * .3, 0, 1)
    rough = .30 + .70 * ramp(noise(.040, 229, 3), -.5, .6); g.H = g.H + sal * rough * ((rid - .5) * .30 + (rid2 - .5) * .18 - (1 - crust) * .13 + ramp(e2, .02, .12) * .06) * S * (1 - .45 * salt)          # 有的地方碎、有的地方平，别一片鱼鳞
    # 盐漠的盐壳是大块的多边形，边上鼓起一道白棱（真的盐滩就是这样）
    h1, h2, rh = g.cells(fn, .30, 227); eh = np.sqrt(h2) - np.sqrt(h1); ridge = salt * (1 - ramp(eh, .03, .13)) * ramp(noise(.12, 228, 3), -.9, .1); g.H = g.H + ridge * .24 * S
    # 枯草丘：细细的草浪；北边和中部的坡上
    grass = np.clip((north * .9 + hill * .8) * (1 - alk) * (1 - salt) * (1 - wet), 0, 1) * own * land; g.H = g.H + grass * (noise(.42, 230, 4, a=.5, sx=.55, sy=1.6) * .30 + noise(1.1, 231, 3) * .10) * S
    # 田：聚落边上几小块，规整的小格，田边有沟
    fld = np.zeros_like(g.H); line = fld.copy()
    for (x, y, rx, ry, a) in ((709.5, 648, 4.2, 4.6, .25), (703.5, 560, 5.5, 3.2, -.15), (694, 566, 5.5, 4., .2), (727, 590, 4.6, 3.6, -.3)):
        u = (xx - x) * np.cos(a) + (yy - y) * np.sin(a); v = -(xx - x) * np.sin(a) + (yy - y) * np.cos(a); m = (np.abs(u) < rx) & (np.abs(v) < ry); m = g.blur(m * ramp(noise(.25, 240, 3), -.5, .1), .25); uu, vv = u / 2.3, v / 1.5; e = np.minimum(np.abs(uu - np.round(uu)) * 2.3, np.abs(vv - np.round(vv)) * 1.5); fld = np.maximum(fld, m); line = np.maximum(line, m * (1 - ramp(e, .10, .30)))
    ok = own * land * (1 - g.city) * (1 - ramp(g.hill, .15, .5)) * (1 - salt) * (1 - wet); fld, line = fld * ok, line * ok; g.H = g.H + (g.blur(g.H, 1.) - g.H) * fld * .8 - line * .16 * S
    # 岸边一圈黑礁石：本国岸线外那一窄条，碎块、低
    coast = (1 - ramp(d, 1.6 * S, 5.2 * S)) * ramp(d, -.1, .3) * ramp(g.blur(own, 2.6), .06, .30) * (1 - own) ; f1, f2, rid = g.cells(fn, .95, 241); rk = np.sqrt(np.clip(.62 * (.5 + rid) - f1, 0, 1)); g.H = np.where((d >= 0), np.maximum(g.H * (1 - coast * .35), .1), g.H) + coast * rk * 1.5 * S
    g.H = np.where(d >= 0, g.H, H0)
    return dict(salt=salt, alk=alk, wet=wet, grass=grass, fld=fld, line=line, reef=np.clip(coast * 1.6, 0, 1), smooth=np.clip(salt * .8 + wet + g.city * .5, 0, 1), crust=crust, shard=shard, ridge=ridge, hill0=hill)

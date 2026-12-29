"""米诺斯自己的地貌（照 docs/near-art/minos.md 第 4 节）：山南脚切成几片的浅水、特尔斐河、采石场、花田的田块、晒亮的草地、小块熟麦和葡萄架、雪。山和版图不动，山不加高"""
import numpy as np, cv2

# 湖：滩地里的四片浅水，单片长边都不到 10 个单位（定稿总表的上限）
POOLS = [[(418.4, 460.4), (419.8, 458.2), (422.6, 457.0), (425.6, 456.6), (427.6, 457.6), (426.4, 459.0), (427.2, 460.6), (424.6, 461.0), (423.0, 462.6), (420.6, 462.4)],
         [(429.6, 456.4), (432.4, 455.2), (435.4, 455.6), (437.6, 454.8), (439.0, 456.4), (437.0, 458.0), (434.6, 458.0), (432.4, 459.6), (430.4, 458.6)],
         [(424.2, 465.2), (425.6, 463.4), (428.6, 462.4), (431.6, 462.6), (433.2, 464.0), (432.8, 466.0), (430.2, 466.6), (429.4, 468.4), (426.6, 468.0), (424.8, 467.2)],
         [(420.6, 468.8), (422.6, 470.4), (425.4, 471.2), (427.2, 473.2), (426.6, 476.4), (424.3, 476.6), (422.6, 473.6), (420.4, 471.0)],
         [(434.6, 461.4), (437.6, 460.2), (440.4, 461.0), (441.4, 463.4), (440.0, 466.4), (438.6, 465.0), (436.6, 464.6), (435.2, 463.4)],
         [(431.8, 470.6), (434.2, 469.6), (437.2, 470.0), (438.4, 471.4), (435.8, 472.2), (433.0, 472.0)],
         [(428.6, 460.6), (430.6, 460.4), (431.2, 461.2), (429.4, 461.6)],
         [(411.91, 503.7), (411.86, 504.04), (411.18, 504.39), (410.71, 504.71), (409.72, 504.49), (408.98, 504.35), (408.71, 504.03), (408.51, 503.7), (408.21, 503.25), (408.84, 503.08), (409.81, 502.75), (410.67, 502.66), (411.6, 503.11), (412.02, 503.27)],
         [(418.52, 504.6), (418.28, 504.96), (417.97, 505.52), (416.88, 505.5), (415.85, 505.62), (414.86, 505.51), (414.49, 505.02), (414.19, 504.6), (414.77, 504.2), (414.9, 503.97), (416.02, 503.56), (416.83, 503.6), (417.7, 503.86), (418.72, 504.22)],
         [(420.8, 500.8), (420.79, 501.12), (420.21, 501.52), (419.62, 501.63), (418.89, 501.47), (418.51, 501.37), (417.73, 501.18), (417.91, 500.8), (418.09, 500.45), (418.52, 500.1), (418.89, 499.83), (419.68, 499.83), (420.07, 500.21), (420.99, 500.4)]]          # 末三个是沼地村边的水洼
# 特尔斐河：冰舌底下出山，进湖；从湖西南角出来，过渡口那一段放宽成运河（最宽 3），再往东南流过科林尼亚故城南边
UPPER = [(431.0, 441.0, .22), (431.6, 445.0, .28), (430.4, 448.6, .32), (431.4, 452.4, .38), (433.4, 456.6, .5)]
CANAL = [(425.0, 475.6, .8), (425.5, 478.4, 1.35), (425.5, 485.0, 1.5), (425.6, 491.0, 1.5), (426.6, 494.6, 1.35), (430.4, 497.4, 1.15), (436.6, 498.6, 1.05), (443.0, 498.9, 1.1), (449.4, 500.4, 1.15), (456.0, 503.6, 1.3), (464.0, 507.0, 1.5)]
QUARRY = (407.6, 451.6)          # 采石场：西南伸出的矮坡上挪平的一块


def poly(g, P):
    m = np.zeros((g.h, g.w), np.uint8); cv2.fillPoly(m, [np.round((np.array(P, float) - [g.X0, g.Y0]) / g.res * 16).astype(np.int32)], 1, 8, 4)
    return (cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5)) * g.res          # 离岸多远，水里是负的


def before(g):
    """浅水：地面只轻轻压平，不挖低；江用现成的工具"""
    w = (g.noise(.12, 95, 4) * 1.0 + g.noise(.40, 96, 3) * .38) * np.where(g.yy > 497, .45, 1); pool = np.zeros_like(g.H)
    for P in POOLS: d = poly(g, P) + w; pool = np.maximum(pool, g.ramp(-d, -.08, .16))
    flat = g.blur(g.H, 3.) - .12; near = g.ramp(g.blur(pool, 1.1), .02, .5); g.H = g.H + (flat - g.H) * near; g.riv = np.maximum(g.riv, pool); g._added(pool); g.pool = pool
    a = g.river(UPPER); b = g.river(CANAL); g.stream, g.canal = a, b
    x, y = QUARRY; q = g.spot(x, y, 5.2, 3.6, 4) * (1 - g.pl) + g.noise(.14, 31, 3) * .12; q = np.clip(q, 0, 1) * (g.spot(x, y, 7, 5, 6) > .3); g.H = g.H + (g.blur(g.H, 2.5) - g.H) * g.ramp(q, .25, .7); g.quarry = q          # 挪平的一块，切面和方料在 scene_hook 里


def shape(g):
    xx, yy, ramp, noise = g.xx, g.yy, g.ramp, g.noise; S = g.S; hill = g.hill; slp = g.slope(2.); cx, cy = 399.3, 479.5
    other = g.blur(((g.nat > 0) & (g.own < .5)) * 1., .5); rc = np.hypot(xx - cx, yy - cy)
    # 本国颜色铺到哪：城外归它管的村镇、牧场、湖和荷谟伊山（书 5_185、5_179），再往外软着褪成灰；别国的格子整格不进
    r = np.hypot((xx - 401) / 66, (yy - 470) / 50) + noise(.030, 11, 4) * .10; realm = 1 - ramp(r, .78, 1.16); mount = np.maximum(g.spot(432, 431, 25, 24, 4), g.spot(456, 461, 16, 18, 4)); realm = np.maximum(realm, mount * .96) * (1 - ramp(g.blur(other, 1.4), .04, .55)) * (1 - ramp(other, .02, .4)); realm = np.maximum(realm, g.own)
    yard = np.zeros_like(g.H)
    for k, q in {**g.L['cities'], **g.L['hamlets']}.items():          # 屋子脚下是踩实的土，不是花
        if k in ('corinthia', 'village', 'village2', 'village3', 'village4', 'marsh'): yard = np.maximum(yard, ramp(g.spot(*q['at'], q['r'] * 1.02, q['r'] * .98, 4) + noise(.12, 98, 4) * .30, .38, .62))
        if k == 'ferry': yard = np.maximum(yard, ramp(g.spot(q['at'][0] + .4, q['at'][1], q['r'] * 1.12, q['r'] * 1.05, 6) + noise(.12, 99, 4) * .25, .40, .60))
    water = np.clip(g.riv, 0, 1); shore = np.clip(ramp(g.blur(g.pool, 1.7) + noise(.14, 97, 4) * .10, .05, .30), 0, 1) * (1 - ramp(hill, .10, .35)); plain = (1 - ramp(hill, .04, .22)) * (1 - ramp(slp, .5, 1.1)) * g.land
    # 田块：弯着绕开城，边缘弯。band 是第几条，cell 是条里第几块；每块有自己的垄向和花期
    warp = noise(.022, 41, 3) * 9; v = xx * .34 + yy * .94 + warp + 5 * np.sin((xx - 330) / 15); f = v / 8.2; band = np.floor(f); fr = f - band; u = xx * .95 - yy * .30 + noise(.022, 43, 3) * 8; cut = u / 14. + band * .41; cell = np.floor(cut); fc = cut - cell; T = np.random.default_rng(5).random((3, 97, 89)).astype(np.float32); ib, ic = band.astype(int) % 97, cell.astype(int) % 89; h, h2, h3 = T[0][ib, ic], T[1][ib, ic], T[2][ib, ic]
    edge = np.minimum(np.minimum(fr, 1 - fr) * 8.2, np.minimum(fc, 1 - fc) * 14.) + noise(.22, 44, 3) * .30; hedge = 1 - ramp(edge, .10, .34)
    # 晒亮的草地：几条宽窄不一的，从西边、北边、东南边穿过来
    def swath(P, w, seed): return 1 - ramp(g.path(P) + noise(.045, seed, 4) * 2.4 + noise(.2, seed + 1, 3) * .5, w - .5, w + .5)
    grass = np.maximum.reduce([swath([(314, 475), (332, 470.5), (346, 466), (358, 466.5)], 2.1, 45), swath([(358, 466.5), (366, 456), (380, 452.5), (392, 456)], 2.3, 47), swath([(356, 497.5), (368, 495.5), (377, 492), (380, 484)], 1.7, 49), swath([(382, 437), (398, 432.5), (412, 436)], 2.0, 57), swath([(429, 503.5), (440, 504.5), (456, 499.5), (462, 492)], 1.8, 59), swath([(441, 487), (449, 489.5), (460, 486)], 1.2, 65), swath([(411, 466), (413, 458), (416, 452)], 1.2, 67)]); grass = np.maximum(grass, ramp(noise(.030, 69, 4), .42, .56) * ramp(noise(.16, 70, 3), -.5, .2)); grass = np.maximum(grass, ramp(h, .93, .935) * ramp(edge, .1, .4))
    x, y = g.L['cities']['pasture']['at']; pen = ramp(g.spot(x, y + .6, 10.4, 8.8, 4) + noise(.09, 72, 4) * .28, .36, .56); grass = np.maximum(grass, pen)          # 牧场脚下是晒亮的草，深色的驮兽和栅栏才看得见
    for n_, (px_, py_) in g.L['people'].items(): grass = grass * (1 - g.spot(px_, py_ - 3.2, 4.6, 4.2, 4))          # 头像底下留给花田，圈才看得清
    wheat = np.zeros_like(grass)
    ix, iy = (lambda x: int((x - g.X0) / g.res)), (lambda y: int((y - g.Y0) / g.res))
    for x, y, a, b in ((344.5, 484, 5.0, 3.2), (360.5, 479.5, 4.6, 3.0), (434.5, 489.0, 3.4, 2.4), (451.5, 495.4, 4.0, 2.0), (367.5, 447.5, 4.2, 2.4), (333, 468, 4, 2.6)): same = (band == band[iy(y), ix(x)]) & (cell == cell[iy(y), ix(x)]); wheat = np.maximum(wheat, g.blur(same * 1., .12) * ramp(edge, .10, .40) * ramp(g.spot(x, y, a, b, 4) + noise(.09, 48, 4) * .30, .40, .52))          # 熟麦：跟着田块的边走
    vine = ramp(g.spot(341.5, 489.5, 3.4, 2.2, 3) + noise(.12, 49, 3) * .2, .42, .56) + ramp(g.spot(439.5, 484.2, 3.0, 1.6, 3) + noise(.12, 50, 3) * .2, .42, .56)
    grass = np.clip(grass, 0, 1) * plain * (1 - water); wheat = wheat * plain * (1 - water); vine = np.clip(vine, 0, 1) * plain * (1 - water)
    yard = yard * (1 - water) * (1 - ramp(hill, .1, .3)); flower = plain * (1 - yard * .94) * (1 - water) * (1 - grass) * (1 - wheat) * (1 - vine) * (1 - shore * .9)
    # 花垄：一垄约 0.62 个单位，每块田一个方向，跟着地势微微弯
    a = (h2 - .5) * 2.2 + .25; ph = (v * np.cos(a) + u * np.sin(a)) / .62 + noise(.35, 51, 2) * .16; rows = .5 + .5 * np.sin(ph * 2 * np.pi); g.H = g.H + flower * realm * ramp(edge, .15, .5) * (rows - .5) * .15; g.H = g.H + hedge * flower * realm * .16 + wheat * (.16 + .05 * noise(1.6, 52, 2)) + vine * np.sin((xx * .8 + yy * .6) / .70 * 2 * np.pi) * .12
    g.H = g.H + grass * noise(.30, 53, 4, a=.3, sx=.5, sy=1.7) * .16                                                    # 草地带浅沟
    # 树：山脚和田边几丛
    wood = g.trees(np.clip(plain * .55 + ramp(hill, .04, .2) * (1 - ramp(hill, .4, .7)) * .8, 0, 1) * ramp(realm, .3, .8), (1 - ramp(g.spot(cx, cy, 23, 23, 6), .1, .5), 1 - np.clip(grass * .8, 0, 1), 1 - wheat, 1 - shore, 1 - ramp(g.quarry, .03, .12), 1 - ramp(g.spot(373.6, 457.8, 12.5, 12, 6), .1, .5), 1 - ramp(slp, .6, 1.1), ramp(noise(.05, 54, 3), .0, .5)), 55, .75)
    flower = flower * (1 - wood); grass = grass * (1 - wood)
    # 雪：主山最高的四分之一，加两道冰舌；东边那座只有尖上一顶
    hs = g.blur(g.H, .5); hb = g.blur(g.H, 2.2); n = noise(.10, 61, 5) * .8 + noise(.4, 62, 4) * .35; top = ramp(hb + n * .9, 5.1, 6.0) * np.maximum(g.spot(436, 424, 27, 20, 4), .0); tongue = np.maximum(1 - ramp(g.path([(430, 431), (430.6, 436), (431.2, 440.5)]) + noise(.2, 63, 3) * .7, .5, 1.5), 1 - ramp(g.path([(441, 431), (440.6, 437), (443, 442)]) + noise(.2, 64, 3) * .7, .3, 1.2)) * ramp(hill, .3, .6); east = ramp(hb + n * .9, 5.7, 6.6) * g.spot(456, 459, 8, 8, 4)
    snow = np.clip(np.maximum(np.maximum(top, tongue * .95), east), 0, 1) * realm; g.H = g.H + (g.blur(g.H, .55) - g.H) * snow * .55 + snow * .10
    return dict(realm=realm, other=other, yard=yard, flower=flower, grass=grass, wheat=wheat, vine=vine, wood=wood, snow=snow, shore=shore * (1 - water), pool=g.pool, canal=g.canal, stream=g.stream, quarry=g.quarry, edge=np.clip(edge / 4, 0, 1), hedge=hedge * flower, rows=rows, bloom=h3, smooth=np.clip(water + shore * .5, 0, 1), tint=h, vrow=.5 + .5 * np.sin((xx * .8 + yy * .6) / .70 * 2 * np.pi))


def after(g):
    """城南墙外的低丘挨着墙的一圈压低，露出城墙脚和底盘；离墙四五个单位以外照旧"""
    far = cv2.distanceTransform((g.own < .5).astype(np.uint8), cv2.DIST_L2, 5) * g.res; m = (1 - g.ramp(far, 1.0, 5.2)) * g.ramp(g.yy, 482, 488) * (g.own < .5); cap = 1.55 + g.noise(.12, 32, 3) * .12; g.H = np.where(g.H > cap, g.H + (cap - g.H) * m, g.H)

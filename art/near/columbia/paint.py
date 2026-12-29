"""哥伦比亚自己的颜色，照 docs/near-art/columbia.md 第 2、3、6 节：天光青绿在影子、水、玻璃和远处的空气里；地是秋草和裸土各一半；白楼最亮；骸骨荒原灰暗。上午十点，晴，没有雾"""
import numpy as np
from overlay import grad, hexc, mix, seg_dist
from thick import ramp, G, lum, srgb
from compose import screen
ROAD = [[(292, 302.5), (306, 301), (322, 300.4), (338, 298.8), (352, 297), (362, 298)], [(414, 283), (421, 288), (432, 283.6), (447, 280.6), (463, 276)]]          # 一条横贯东西的商路，走向是自己定的


def colour(c):
    k, mx, my = c.k, c.mx, c.my; A = {q: np.clip(c.at(q), 0, 1) for q in ('wild', 'west', 'east', 'bone', 'pond', 'wet', 'stone', 'can', 'crack', 'wash', 'wood', 'grove', 'bush', 'rock')}; c.A = A; west, east, bone, wet, stone = (A[q] for q in ('west', 'east', 'bone', 'wet', 'stone')); mt = ramp(G(c.mt, 2 * k), .04, .30)
    n1, n2, n3 = c.noise(.020, 5, 4, 1, 1.3), c.noise(.075, 6, 5, 1, 1.8), c.noise(.30, 7, 4, 1, 2.2); c.cloud = cloud = ramp(n1 + .25 * c.noise(.05, 8, 3), -.95, .75)          # 薄云影：一片明一片暗
    beam = c.spot(388, 288, 74, 52); l2 = np.clip(c.l * (.80 + .28 * cloud + .12 * beam) + n3 * .034 - np.clip(c.gully, 0, 1) * .05, 0, 1); plain = (1 - mt); l2 = l2 * (1 - .10 * plain * (1 - .5 * cloud)); l2 = l2 * (1 - .34 * bone) * (1 - .20 * (1 - np.clip(c.own, 0, 1)) * np.maximum(mt, ramp(my, 352, 366)))
    # 裸土：偏灰褐，压得暗；西边带一点红褐，东边是砂岩黄褐
    dirt = grad(l2, [(0, '#122327'), (.20, '#2b3b3b'), (.34, '#48483e'), (.52, '#6c5b45'), (.70, '#917554'), (.86, '#b99b74'), (1, '#e0cda8')]); red = grad(l2, [(0, '#142327'), (.20, '#303c3b'), (.34, '#4e493f'), (.52, '#735a48'), (.70, '#97765b'), (.86, '#b99b7c'), (1, '#dfceb4')]); sand = grad(l2, [(0, '#122429'), (.20, '#2e3f3f'), (.34, '#524e40'), (.52, '#7d6648'), (.70, '#a5875e'), (.86, '#ccb086'), (1, '#ecdcbb')])
    Y = mix(dirt, red, west * np.clip(.20 + .5 * n2, 0, .7)); Y = mix(Y, sand, east * np.clip(.35 + .45 * n2, 0, .85))
    ly = lum(Y)[..., None]; Y = ly + (Y - ly) * (1 - .26 * west[..., None]); grit = ramp(n3 * .7 + .8 * n2, .10, 1.05) * west * (1 - mt * .7); Y = mix(Y, grad(l2, [(0, '#1a2c33'), (.5, '#5d7678'), (1, '#b4c6c2')]), grit * .50)          # 青灰碎石
    # 秋草：中间连成片，越靠近水越密越绿；东西两边只有一簇簇
    grass = grad(l2, [(0, '#0e2126'), (.20, '#263c36'), (.34, '#474d2f'), (.50, '#787233'), (.66, '#a89c49'), (.82, '#cdbf6d'), (1, '#ebe0a2')]); dry = grad(l2, [(0, '#12242a'), (.20, '#2d3d39'), (.34, '#504a34'), (.50, '#7c693f'), (.66, '#a68f56'), (.82, '#cbb67e'), (1, '#eadfb4')])
    mid = (1 - west) * (1 - east); cover = np.clip(mid * ramp(n2 + .35 * n1, -1.0, .25) * .95 + (west * .30 + east * .42) * ramp(n2 + .4 * n3, .25, .85) + wet * .9, 0, 1) * (1 - bone); g_ = mix(dry, grass, np.clip(.32 + .38 * c.noise(.05, 9, 4) + wet * .7, 0, 1)); Y = mix(Y, g_, cover * (1 - .45 * mt)); c.cover = cover
    tip = ramp(c.noise(.55, 10, 4, 1, 2.6), .45, 1.3) * cover * ramp(l2, .42, .75) * (1 - mt); Y = mix(Y, hexc('#c9bd74') * (.55 + .5 * l2[..., None]), tip * .55)
    # 山：影子青绿，朝光褐；东部的山是一层层砂岩横纹
    hill = grad(l2, [(0, '#0f2126'), (.16, '#213c42'), (.30, '#40616a'), (.44, '#68695c'), (.60, '#90795a'), (.78, '#bfa17a'), (1, '#e9d8b4')]); Y = mix(Y, hill, mt * .82 * (1 - bone))
    z = c.z / (c.S * 1.0) + c.noise(.05, 11, 4) * 1.1; band = .5 + .5 * np.sin(z * 4.4) * np.cos(z * 1.7 + 1.1); Y = mix(Y, Y * mix(c.full('#a9785c') * 1.32, hexc('#f0d2a0') * 1.20, ramp(band, .25, .75)), stone * .72)
    Y = mix(Y, grad(l2, [(0, '#0c1f25'), (.4, '#2a4148'), (.75, '#6b5b47'), (1, '#a98a63')]), A['can'] * .8); Y = Y * (1 - .34 * A['crack'] * (1 - mt) * .8)[..., None]; Y = mix(Y, Y * hexc('#8fa5a4') * 1.15, A['wash'] * .5)
    Y = mix(Y, grad(l2, [(0, '#0c1d1f'), (.35, '#1d3a36'), (.62, '#435239'), (.85, '#7f8450'), (1, '#b8b578')]), A['wood'] * .95); Y = mix(Y, grad(l2, [(0, '#0d2022'), (.35, '#27423b'), (.62, '#5a6138'), (.85, '#98934f'), (1, '#c8bd78')]), A['grove'] * .80); Y = mix(Y, grad(l2, [(0, '#12242a'), (.35, '#33443f'), (.65, '#75623c'), (1, '#b59a62')]), A['bush'] * .75)
    # 骸骨荒原：灰土，薄云影
    c.gray = [(0, '#191f22'), (.25, '#343b3e'), (.45, '#575756'), (.68, '#7d7a72'), (1, '#b3aea2')]; Y = mix(Y, grad(l2, c.gray), bone * .92); Y = mix(Y, Y * hexc('#b39a80') * 1.25, A['rock'] * bone * .5)
    # 商路：比地面深一点的褐色车道，粗细不匀，断几处；浅色的会和米白关系线混
    r = np.full(mx.shape, 1e9, np.float32)
    for P in ROAD: r = np.minimum(r, seg_dist(mx, my, P))
    r = r + c.noise(.22, 12, 3) * .16; m = (1 - ramp(r, .40, .72)) * ramp(c.noise(.07, 13, 3), -.75, -.15) * (1 - A['pond']) * (1 - mt); Y = mix(Y, hexc('#8c795d') * (.36 + .66 * l2[..., None]), m * .85); c.road = m; c.rcol = hexc('#7f6c52') * (.34 + .66 * l2[..., None])
    for q, x, y in (('farma', 306, 247), ('farmb', 309, 352), ('farmc', 283, 276), ('farmd', 424, 300), ('farme', 386, 372)):          # 定居点旁边几块收过的田
        u, v = (mx - x) * .96 + (my - y) * .28, -(mx - x) * .28 + (my - y) * .96; f = (np.abs(u) < 6.4) * (np.abs(v) < 4.2) * (np.minimum(np.abs(np.mod(u, 3.2) - 1.6), np.abs(np.mod(v, 2.1) - 1.05)) < 5) * (np.mod(u, 3.2) > .28) * (np.mod(v, 2.1) > .24); t = np.mod(np.floor(u / 3.2) * 7 + np.floor(v / 2.1) * 3, 5) / 4; Y = mix(Y, mix(hexc('#8d7a3e') * np.ones_like(Y), hexc('#c4b06a'), t) * (.40 + .72 * l2[..., None]), G(f * 1., .6 * k) * .55 * (1 - mt) * c.land)
    return dict(land=Y, own=A['wild'], light=l2)


def water(c, C):
    """湖和河：都染青绿，和草地差不多亮，只有几点反光。国外的水照远景的灰"""
    k, A = c.k, c.A; s1, s2 = c.haze(.030, 31, 5, .22, 3.0), c.haze(.085, 32, 4, .25, 3.4); w0 = np.clip(c.at('wild'), 0, 1); own = np.clip(G(w0, 6 * k) * 1.4, 0, 1)
    base = mix(c.full('#24565f'), hexc('#498990'), np.clip(.45 + .30 * s1 + .16 * s2, 0, 1)); grey = mix(c.full('#1b2930'), hexc('#3b515a'), np.clip(.35 + .3 * s1 + .15 * s2, 0, 1)); glint = ramp(s2 + .4 * s1, 1.05, 1.9); sea = mix(grey, base * .84 + (glint * .45)[..., None] * hexc('#cfeae4'), own); sm = G(c.sea * 1., .7 * k); C = mix(C, sea, sm)
    p = A['pond'] * c.land * (1 - G(c.town * 1., .5 * k)); lip = np.clip(G(p, 2.4 * k) - p, 0, 1); C = C * (1 - .55 * lip[..., None]); pc = base * .90 + (glint * .38)[..., None] * hexc('#cfeae4'); C = mix(C, pc, p * .96)
    s = np.clip(c.at('stream'), 0, 1) * c.land * (1 - p) * (1 - G(c.town * 1., .5 * k)); C = C * (1 - .30 * np.clip(G(s, 1.8 * k) - s, 0, 1)[..., None]); C = mix(C, hexc('#3b6f77') * (.72 + .40 * np.clip(.5 + s1 * .4, 0, 1)[..., None]), s * .80); return C, np.clip(np.maximum(p, s * .6), 0, 1)


def city(c, B):
    k = c.k
    """只有特里蒙是最亮的冷白；另外几座的白压一档、偏青，骸骨和麦克斯特区再淡一档"""
    for q, m, t in (('rhine', .82, '#e6f0f0'), ('propeller', .82, '#eef0ea'), ('mansfield', .82, '#e6eeea'), ('base359', 1.0, '#f0f0ea'), ('bones', .92, '#ecebe6'), ('maxdc', .74, '#dbe8ea'), ('lanka', .78, '#e6eeee')):
        if q in c.index: i = c.is_city(q)[..., None]; B = np.where(i, B * m * hexc(t) / .94, B)
    i = c.is_city('trimount')[..., None]; g_ = lum(B)[..., None]; B = np.where(i, B + (g_ * np.array([1.012, 1.0, .985], np.float32) - B) * (.55 * ramp(g_, .35, .8)), B)          # 主城的白收掉薄荷味，留冷白
    i = c.is_city('rhine'); q = i * ramp(B[..., 1] - B[..., 2], .04, .14); B = np.where(i[..., None], B + (B * hexc('#a59a78') * 1.28 - B) * q[..., None], B)          # 草坪压成秋天的橄榄黄，和拉特兰的青草分开
    i = c.is_city('bones')[..., None]; B = np.where(i, B + (lum(B)[..., None] * np.array([1.0, .985, .94], np.float32) - B) * .7, B)          # 骨头是灰白，不带青
    alb = lum(np.maximum(c.D['Diffuse Color'][..., :3], 0)); dc = G(alb, .5 * k); me = c.is_city('bones'); near_ = (np.clip(c.at('bone'), 0, 1) > .9) & c.land; irr = lum(c.raw) / np.maximum(alb, .02) * float(np.median(alb[near_]) if near_.any() else .3); e_ = c.L.get('exposure', 2.35)
    ls = np.clip(srgb(irr * e_ / (1 + irr * 1.05)), 0, 1) * (.80 + .28 * c.cloud) * .66 * .9; soil = me * ramp(dc, .044, .052) * (1 - ramp(dc, .085, .11)); B = mix(B, grad(ls, c.gray), G(soil * 1., .6 * k) * .95 * me)          # 骨头根边的土：按受到的光重算明暗，用荒原同一种灰，看不出接缝
    for q in c.index:
        if q.startswith(('farm', 'road')): i = c.is_city(q)[..., None]; g_ = lum(B)[..., None]; B = np.where(i, B + (g_ * hexc('#d8c9ae') - B) * .55 * .80, B)          # 荒地上的小东西沉一档，别抢
    lb = lum(B)[..., None]; sh = (1 - ramp(lb, .10, .52)) * c.town[..., None]; B = np.where(c.town[..., None], B + sh * np.array([-.014, .006, .014], np.float32), B); i = c.is_city('barron')[..., None]; g_ = lum(B)[..., None]; warm = ramp(B[..., :1] - B[..., 2:], -.02, .06); return np.where(i, B + (g_ * np.array([.90, .995, 1.09], np.float32) - B) * .42 * (1 - warm), B)          # 最后一步：巴伦基地是冷黑的钢，青绿收掉四成；灯、黄漆不动


def air(c, C):
    """干净的空气：越往北越浅越青，边缘不糊；没有雾"""
    k = c.k; f = 1 - ramp(c.v, .02, .46); w = np.maximum(c.own_paint, .0); C = mix(C, hexc('#70b0b8') * (.60 + .52 * c.light[..., None]), np.clip(f ** 1.3 * .46 * w * (1 - .85 * c.town), 0, .5)); ray = np.exp(-((c.u - .62 + c.v * .12) / .42) ** 2) * (1 - ramp(c.v, .0, .55)); C = screen(C, np.clip(ray * .20 * (.3 + .7 * w), 0, .3)[..., None] * hexc('#cfe6e0')); dust = np.clip(c.spot(375, 396.5, 17, 6.2, 2) * ramp(c.haze(.010, 51, 5, .5, 2.2) + .4 * c.noise(.07, 52, 4), -.7, 1.0) * np.where(c.is_city('bones'), 1 - ramp(c.z, 5.4, 8.2), 1), 0, 1); C = mix(C, hexc('#8d8b84') * (.55 + .45 * c.light[..., None]), G(dust, 3 * k) * .42)          # 骨架下半截笼着一层尘
    lc = lum(C)[..., None]; C = lc + (C - lc) * (1 + .13 * w * (1 - c.town))[..., None]; return np.clip(C, 0, 1), np.zeros((c.h, c.w), np.float32)


def after(c, C):
    """秋草：厚涂之后再用斜着的短笔扫，一簇十来笔，根深尖亮。只扫有草的地方，成片出现，越近笔越长"""
    import cv2
    k, h, w = c.k, c.h, c.w; r = np.random.default_rng(7); clump = ramp(c.noise(.13, 41, 4, 1, 1.7) + .35 * c.noise(.035, 42, 3), -.05, .75); gate = c.cover * (1 - ramp(G(c.mt, 2 * k), .05, .3)) * (1 - ramp(G(c.town * 1., 4 * k), .02, .2)) * (1 - np.clip(G(c.wat, 2 * k) * 3, 0, 1)) * c.land * ramp(c.at('wild'), .5, .9) * clump * (1 - c.road); n = 9000
    X, Y = r.uniform(0, w, n), h * r.uniform(.09, .76, n); ok = r.random(n) < gate[Y.astype(int), X.astype(int)]; X, Y = X[ok], Y[ok]; o = np.argsort(Y); X, Y = X[o], Y[o]; q = 11; m = len(X) * q; sz = (3.0 + 6.2 * np.repeat(Y, q) / h) * k; off = r.normal(0, .55, m); x = np.repeat(X, q) + off * sz * 1.5; y = np.repeat(Y, q) + r.normal(0, .16, m) * sz; ln = sz * r.uniform(.65, 1.25, m); an = np.radians(76 - off * 20 + r.normal(0, 9, m)); dx, dy = np.cos(an) * ln, -np.sin(an) * ln
    C = mix(C, C * .72, np.clip(G(c.road, 2.2 * k) - c.road, 0, 1) * .8); C = mix(C, c.rcol, c.road * .62)          # 商路再描一遍，不然被大笔盖没
    A = np.zeros((h, w), np.uint8); B = A.copy(); D = A.copy(); P = lambda u, v: (int(round(u * 16)), int(round(v * 16)))
    for u, v in zip(X, Y): z = (3.0 + 6.2 * v / h) * k; cv2.ellipse(D, P(u + .5 * z, v + .1 * z), (int(z * 1.7 * 16), int(z * .42 * 16)), 0, 0, 360, 255, -1, cv2.LINE_AA, 4)
    for i in range(m): b = P(x[i] + dx[i] * .5, y[i] + dy[i] * .52); cv2.line(A, P(x[i], y[i]), b, 255, max(1, round(.9 * k)), cv2.LINE_AA, 4); cv2.line(B, b, P(x[i] + dx[i], y[i] + dy[i]), 255, max(1, round(.8 * k)), cv2.LINE_AA, 4)
    A, B, D = (G(t / 255., s_ * k)[..., None] for t, s_ in ((A, .35), (B, .30), (D, 1.4))); l = np.clip(c.light, 0, 1)[..., None]; C = C * (1 - .24 * D); C = C * (1 - .22 * A); return C + (np.clip(C * 1.22 + hexc('#ada365') * (.05 + .15 * l), 0, 1) - C) * np.clip(B * 1.2, 0, 1) * .75

"""东国自己的颜色：雨后清晨的苔庭。透光的苔绿、绕着山脚走的青雾、一小片枫红；北边雾冷、苔薄，南边雾青、苔厚。
色值照 docs/near-art/higashi.md 第 2、3、6 节"""
import numpy as np, cv2
from overlay import grad, hexc, mix, seg_dist, plane, bow, away, heights
from thick import ramp, G, lum
from compose import screen


def lines_mask(c):
    """关系线在画面上走过的地方，软边一条。雾在这里让开，线才看得清"""
    if hasattr(c, '_lm'): return c._lm
    L, W = c.L, c.W; pz, gz = plane(c.D), heights(W, L); S, V, k = c.S, c.V, c.k; m = np.zeros((c.h, c.w), np.uint8); P = L['people']; UP = 7 * S; s = np.linspace(0, 1, 80)
    for a, b, xy in [(t[0], t[1], None) for t in L['ties']] + [(t[0], t[1], t[3]) for t in L['out']]:
        p, q = np.array(P[a], float), np.array(P[b], float) if xy is None else away(P[a], xy, L.get('out_len', 62) * S); g, hb = bow(p, q, s, *L.get('curve', {}).get(f'{a}–{b}', [0, .2])); z = gz(p) * (1 - s) + (gz(q) if xy is None else 3 * V) * s; r = np.nan_to_num(pz(g, z + UP + hb), nan=-9e3).clip(-9000, 9000); cv2.polylines(m, [np.round(r).astype(np.int32)], False, 255, max(1, round(16 * k)), cv2.LINE_AA)
    h = np.zeros((c.h, c.w), np.float32)
    for n, q in P.items(): x, y = pz([q], gz(q) + UP)[0]; h = np.maximum(h, np.exp(-(np.hypot((c.xx - x) / (62 * k), (c.yy - y - 10 * k) / (66 * k))) ** 3))
    c._lm = np.clip(G(m / 255., 11 * k) * 1.5, 0, 1); c._hm = h; return c._lm


def colour(c):
    mx, my, k, own = c.mx, c.my, c.k, c.own; wood, red, tone, stone, reed, way, pad, bank, low, dome, od = (c.at(q) for q in ('wood', 'red', 'tone', 'stone', 'reed', 'way', 'pad', 'bank', 'low', 'dome', 'od')); c.od, c.low, c.dome, c.red_, c.pad = od, low, dome, red, pad
    north = 1 - ramp(my + c.noise(.03, 12, 3) * 3, 144, 168); c.north = north; cloud = ramp(c.noise(.020, 5), -.9, 1.0); lit = c.lit
    l2 = np.clip(c.l * (.92 + .28 * cloud) + .11 * dome * (1 - pad) - .10 * low - .025, 0, 1); n1, n2, n3 = c.noise(.26, 21, 4), c.noise(.9, 22, 3), c.noise(2.6, 23, 3)
    moss = grad(np.clip(l2 + n1 * (.035 + .040 * pad) + n2 * (.02 + .022 * pad) + n3 * .012, 0, 1), [(0, '#15180b'), (.16, '#2c2c13'), (.36, '#4c5222'), (.56, '#6f7f3f'), (.74, '#93a35c'), (.90, '#c9cb86'), (1, '#efe6b0')])
    thin = grad(l2, [(0, '#191c16'), (.2, '#30332a'), (.42, '#565c47'), (.62, '#7f8768'), (.82, '#b0b592'), (1, '#dcdcc6')]); Y = mix(moss, thin, np.clip(north * .55 + stone * .2 + n1 * .12 * north, 0, .75))          # 北边苔薄，灰绿
    leaf = grad(np.clip(l2 + (tone - .5) * .12 + n3 * .035, 0, 1), [(0, '#10140a'), (.2, '#22280f'), (.42, '#43511f'), (.62, '#6b7f3a'), (.80, '#9bb062'), (1, '#dfe2a0')]); pine = grad(l2, [(0, '#0f140e'), (.3, '#232c1c'), (.6, '#46543a'), (.85, '#7b8e60'), (1, '#c2c99a')]); Y = mix(Y, mix(leaf, pine, ((tone * 13.7) % 1 > .6) * .85), np.clip(wood * 1.1, 0, .95))
    warm = (wood > .3) * ((tone * 29.3) % 1 > .93) * ramp(my, 142, 150) * (1 - ramp(my, 172, 180)); Y = mix(Y, grad(l2, [(0, '#1c130a'), (.35, '#5c3c1c'), (.65, '#a5702e'), (1, '#e6c070')]), warm * .7)          # 林子里零星几棵先黄的
    mr = grad(np.clip(l2 * 1.05 + (tone - .5) * .16, 0, 1), [(0, '#1c0909'), (.18, '#411716'), (.42, '#7d2c2a'), (.62, '#a3403d'), (.82, '#c4613f'), (1, '#e6a878')]); my_ = grad(l2, [(0, '#231108'), (.3, '#6d3a19'), (.6, '#b4682c'), (.85, '#dfa04c'), (1, '#f5d58c')]); Y = mix(Y, mix(mr, my_, ((tone * 17.1) % 1 > .80) * .8), np.clip(red * 1.15, 0, 1))
    Y = mix(Y, grad(l2, [(0, '#1b1c1c'), (.3, '#3a3d3b'), (.6, '#767c75'), (.85, '#b3b9ae'), (1, '#e3e5dc')]), np.clip(stone * 1.1, 0, .9))
    Y = mix(Y, grad(np.clip(l2 + n2 * .06, 0, 1), [(0, '#1b1b0f'), (.25, '#3a3a1e'), (.5, '#6e6a3a'), (.75, '#a39b63'), (1, '#ddd3a0')]), np.clip(reed * .85, 0, .9))
    Y = mix(Y, grad(l2, [(0, '#1e1f16'), (.4, '#5b5c42'), (.75, '#98977a'), (1, '#d5d3bc')]), way * .45); Y = Y * (1 - .30 * np.clip(c.gully, 0, 1) * (1 - wood))[..., None]
    up = np.roll(own, int(round(3.2 * k)), 0); brim = G(np.clip(own - up, 0, 1) * (1 - ramp(my, 158, 166)) * (1 - c.town), .7 * k) * ramp(c.noise(.16, 27, 3), -.9, .5); Y = mix(Y, hexc('#dcdca6'), np.clip(brim * .85, 0, .8)); Y = Y + (G(brim, 5 * k) * .30)[..., None] * hexc('#b9bf72')          # 国界朝太阳那边不描线，化成坡顶一线晨光
    spill = np.clip(np.maximum(own, bank * .92), 0, 1); spill = np.maximum(spill, .55 * np.exp(-(od / 1.6) ** 2)); return dict(land=np.clip(Y, 0, 1), own=spill.astype(np.float32), light=l2)


def water(c, C):
    """河和湖：映着青白的雾，岸边压一道暗，几条横着的亮纹"""
    k = c.k; sm = G(c.sea * 1., .7 * k); riv = np.clip(c.riv * 1.25, 0, 1) * (1 - sm) * (1 - G(c.town * 1., .5 * k)); wat = np.clip(np.maximum(riv, sm), 0, 1); s1, s2 = c.haze(.018, 9, 4, .45, 2.4), c.haze(.06, 19, 4, .35, 2.4)
    deep = G(wat, 9 * k); v = np.clip(.16 + .30 * ramp(deep, .5, 1.0) + .20 * s1 + .10 * s2 + .22 * ramp(178 - c.my, 0, 16), 0, 1); W = grad(v, [(0, '#26322a'), (.3, '#4a5a4e'), (.6, '#8b9c8a'), (.82, '#b9c6b2'), (1, '#dfe5de')]); C = mix(C, W, wat * .97); bank = np.clip(G(wat, 1.8 * k) - wat, 0, 1) * c.land; return C * (1 - bank * .95)[..., None], wat



def city(c, B):
    """主次：露华村的枫红收一档、晒到太阳的石板压一点，别抢御机；锁川再冷一点"""
    me = c.is_city('luhua') * 1.; dc = c.D['Diffuse Color']; red = ((dc[..., 0] > dc[..., 1] * 2.2) & (dc[..., 0] > .05)) * me; B = B * (1 - np.clip(G(red, .6 * c.k), 0, 1)[..., None] * np.array([.20, .10, .06], np.float32)); hot = ramp(lum(B), .62, .92) * me; B = B * (1 - .22 * hot)[..., None]
    yj = c.is_city('yuji'); q = c.L['cities']['yuji']; l = lum(B); plaza = c.spot(q['at'][0] + 1.4, q['at'][1] - 2.2, 4.2, 4.0, 4); rr = np.hypot(c.mx - q['at'][0], c.my - q['at'][1]) / q['r']; cap = .64 - .16 * ramp(rr, .66, .84) + .24 * plaza; over = np.maximum(l - cap, 0) * yj; B = B * (1 - over * .72 / np.maximum(l, .05))[..., None]          # 御机：晒白的板边、环路压下来，只留大社前的白砂最亮
    zt = float(np.median(c.z[yj])); low = yj * ramp(zt - .15 - c.z, 0, .35); B = B * (1 + low[..., None] * np.array([.42, .32, .18], np.float32))          # 板脚下的城下町在影子里，提一档
    q = (c.is_city('suochuan') * 1.)[..., None]; return B * (1 - q * np.array([.10, .05, .0], np.float32))


def air(c, C):
    """雾：平地上最浓，绕着山脚，国土外头围一圈；山顶、城、头像底下和线经过的地方让开。北冷南青"""
    k, my, z = c.k, c.my, c.z; f1, f2 = c.noise(.030, 31, 5, .8, 1.7), c.haze(.0065, 32, 5, .45, 2.4); lm = lines_mask(c); hm = c._hm; own = np.clip(c.own_paint, 0, 1); mx = c.mx
    out_ = (1 - own) * (1 - G(c.town * 1., k)) * (1 - c.wat); lo_ = lum(C); C = C * (1 - out_ * (.46 - .22 * ramp(lo_, .25, .6)))[..., None] * (1 + out_[..., None] * (np.array([.96, 1.05, .98], np.float32) - 1))          # 邻国再沉一档，雾才有形状
    sea = 1 - ramp(z + f1 * .35, 1.0, 3.1)          # 国外：低处全是雾，山脊露出来，像水里的石头
    ring = np.exp(-(np.clip(c.od - 1, 0, 99) / 20) ** 2) * np.clip(1 - .75 * c.spot(998, 190, 13, 15, 4), 0, 1); outer = (.22 + .78 * sea) * ring * ramp(f1 * .7 + f2, -1.6, .35) * .94
    eb = G(c.own, 12 * k); edge = np.clip(4 * eb * (1 - eb), 0, 1) * ramp(f1 + f2 * .5, -.7, .9) * .62; inner = c.low * ramp(f1 + f2 * .6, -.45, 1.15) * .60 * (1 - c.pad * .75); hem = np.exp(-(c.od / 2.2) ** 2) * (1 - own) * .35; swirl = .5 + .5 * np.sin((c.dome * 9 + f1 * 1.1) * 2.2); inner = inner * (.72 + .28 * swirl)
    wat = G(c.wat, 5 * k) * ramp(f1, -.3, 1.1) * .34 * ramp(172 - my, -8, 14); fg = np.maximum(outer * (1 - own * .94) + hem, np.maximum(inner * own, wat)); ends = np.maximum(c.spot(1033.4, 157, 3.2, 2.4), c.spot(1033.8, 201, 6, 4.0)) * .8; fg = np.maximum(np.maximum(fg, ends), edge * (1 - c.pad))
    fg = np.where(c.town, fg * np.clip(1 - (z - 3.6) / 1.2, 0, .5) * np.where(c.is_city('yuji'), .3, 1), fg); fg = np.clip(G(fg, 2.2 * k), 0, .86) * (1 - .72 * lm) * (1 - .9 * hm)
    so = c.spot(1012, 131.5, 8.5, 6.5, 3) * ramp(f1 + f2, -1.6, .6); fg = np.maximum(fg, so * np.where(c.is_city('suochuan'), .30 + .34 * np.clip(1 - (z - float(np.median(z[c.is_city('suochuan')]))) / .8, 0, 1), .50) * (1 - .9 * hm))          # 锁川没有官方画面，画淡：泡在冷雾里，只露上半截
    cold = np.clip(1 - ramp(my, 143, 170), 0, 1); tint = mix(np.broadcast_to(hexc('#a5bf9f'), C.shape), hexc('#9bb0bb'), cold * .85); tint = mix(tint, hexc('#d9dfde'), np.clip(.05 + .22 * f2 + .30 * ramp(f1, .2, 1.4), 0, .6)); C = mix(C, tint * (.96 + .16 * np.clip(f2, -1, 1) + .16 * np.exp(-(c.od / 8) ** 2))[..., None], fg)
    warm = np.exp(-((c.u - .66) / .30) ** 2) * (1 - ramp(c.v, .02, .42)) * fg * ramp(f2 + f1 * .4, -.5, 1.1); C = screen(C, (warm * .34)[..., None] * hexc('#ecd9a2'))          # 太阳那一边的雾顶透一点微暖
    ray = np.exp(-((c.u - .60 + c.v * .10) / .42) ** 2) * (1 - ramp(c.v, 0, .62)) * .20 * (.75 + .35 * c.haze(.0045, 44, 3, .9, .25)); C = screen(C, np.clip(ray, 0, .4)[..., None] * hexc('#e6e2c0')); return C, fg


def after(c, C):
    """厚涂把树冠抹成了一道道垂下来的笔印：按渲染的明暗把树冠、石头、苇草的疙瘩提回来一点"""
    k = c.k; m = np.clip(c.at('wood') + c.red_ + c.at('stone') * .8 + c.at('reed') * .5 + .22 * c.own, 0, 1) * c.land * (1 - G(c.wat, 1.5 * k)); hp = c.l - G(c.l, 4.5 * k); lo = lum(C)[..., None]; C = C * (1 + (np.clip(hp, -.20, .24) * 1.35 * m)[..., None]); return np.clip(C, 0, 1).astype(np.float32)

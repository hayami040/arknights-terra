"""炎国自己的颜色：金色平原、西边沙地、南边青绿、大荒城的田、夕阳里的江、岁陵的裂口。原样搬自 art/near/paint_near.py，颜色照 docs/near-art/yan.md 第 2 节"""
import numpy as np, cv2
from overlay import seg_dist, grad, hexc, mix, fbm
from thick import ramp, G, lum
from compose import screen
RIVER = [(950, 188), (975, 191), (993, 202), (995, 214), (980, 226), (962, 233), (951, 250), (953, 270), (967, 279), (985, 275), (1000, 284), (1014, 297), (1028, 309), (1039, 321), (1047, 336)]; RIVER2 = [(1052, 279), (1056, 290), (1057, 302), (1061, 318), (1062, 334), (1066, 350)]


def colour(c):
    """墨打底，朝光的坡、脊、梯田边是金，影子里带一点冷"""
    mx, my, k, l, own, land = c.mx, c.my, c.k, c.l, c.own, c.land; mt, gully = c.mt, c.gully; pad, wood, sand, rock = (c.at(q) for q in ('pad', 'wood', 'sand', 'rock'))
    c.cloud = cloud = ramp(fbm(mx, my, .016, 5, 4, 1, 1.3), -.9, 1.0); beam = np.exp(-(np.hypot((mx - 1036) / 80, (my - 262) / 48)) ** 2); l2 = np.clip(l * (.74 + .28 * cloud + .30 * beam) - np.clip(gully, 0, 1) * .05, 0, 1); plain = (1 - ramp(G(mt, 3 * k), .02, .22)) * own; l2 = l2 * (1 - .26 * plain * (1 - .45 * sand) * (1 - ramp(my, 296, 316)))          # 城和城之间沉一档，城才跳得出来
    Y = grad(l2, [(0, '#0f1719'), (.22, '#1e2626'), (.38, '#453627'), (.54, '#93693a'), (.70, '#cf9b54'), (.86, '#f0c68a'), (1, '#ffe6bd')]); dune = grad(l2, [(0, '#2c2119'), (.32, '#754f33'), (.62, '#cda27a'), (.84, '#ecc79b'), (1, '#fbe4c4')]); Y = mix(Y, dune, np.clip(sand * 1.1 + ramp(956 - mx, 0, 22) * own * .7, 0, 1)); Y = mix(Y, Y * hexc('#a8795a') * 1.25, rock * .6)
    south = ramp(my, 296, 318); grass = grad(l2, [(0, '#0f1a1a'), (.32, '#28392f'), (.56, '#64734a'), (.76, '#b7a765'), (1, '#f0dba4')]); Y = mix(Y, grass, south * .82 * (1 - sand)); Y = mix(Y, grad(l2, [(0, '#0d1615'), (.35, '#22332a'), (.62, '#4f6141'), (.85, '#9c9552'), (1, '#dcc583')]), wood * .85)
    s0 = fbm(mx, my, .21, 61, 4, 1, 1); Y = mix(Y, mix(np.broadcast_to(hexc('#8b7b5a'), Y.shape), hexc('#f2d6a0'), np.clip(.35 + .4 * s0 + l * .5, 0, 1)), pad * .50)                       # 梯田里的水反着天光
    crop = ramp(fbm(np.floor(mx / 2.1 + my / 9), np.floor(my / 1.5), .37, 62, 1), .2, .8) * own * (1 - sand) * (1 - ramp(mt, .02, .12)) * np.exp(-(np.hypot((mx - 992) / 34, (my - 262) / 17)) ** 4) * land; Y = mix(Y, Y * hexc('#8fa070') * 1.5, crop * .5)                                    # 大荒城外的田块
    return dict(land=Y, own=np.maximum(own, sand * .92 * ramp(mx, 878, 914)), light=l2)


def water(c, C):
    mx, my, k, xx, yy, d, riv, sea, town, land = c.mx, c.my, c.k, c.xx, c.yy, c.d, c.riv, c.sea, c.town, c.land
    c.r1, c.r2 = r1, r2 = seg_dist(mx, my, RIVER), seg_dist(mx, my, RIVER2); s1 = fbm(xx / k, yy / k, .030, 9, 5, .16, 3.0); s2 = fbm(xx / k, yy / k, .075, 19, 4, .22, 3.2); bay = np.exp(-(np.hypot((mx - 1048) / 26, (my - 348) / 34)) ** 2)
    S = mix(np.broadcast_to(hexc('#0d1a21'), C.shape), hexc('#27434c'), np.clip(np.exp(np.clip(d, -60, 0) / 10) * .6 + s2 * .08, 0, 1)); S = S + (np.clip(ramp(s1, .1, 1.5) * (bay * .95 + .05) + ramp(s2, .5, 1.8) * bay * .4, 0, 1))[..., None] * hexc('#eec07e') * .62 + (bay * .12)[..., None] * hexc('#f0c283'); sm = G(sea * 1., .7 * k); C = mix(C, S, sm)
    inside = np.clip(ramp(my + (mx - 960) * .3, 212, 236), 0, 1); wat = np.clip(np.maximum(riv * np.where(r2 < 6, ramp(.62 + .055 * np.maximum(my - 285, 0) ** .75 + .34 * fbm(mx, my, .30, 71, 3) - r2, 0, .45), 1) * (1 - sm * (r2 < 6)), G((sea & (r1 < 11) & (my < 350)) * 1., 1.1 * k) * np.exp(-(np.maximum(my - 322, 0) / 16) ** 2)), 0, 1) * (1 - G(town * 1., .5 * k))
    core = np.exp(-(r1 / (1.0 + ramp(my, 284, 330) * 3.4)) ** 2); glit = grad(np.clip(.30 + .36 * core + .22 * s1 + .16 * s2, 0, 1), [(0, '#7a5230'), (.35, '#b57c3e'), (.62, '#e2ae68'), (.85, '#ffd99c'), (1, '#fff0cf')]); small = (r2 < 6) * 1.; glit = mix(glit, mix(np.broadcast_to(hexc('#4a4a3c'), C.shape), glit, np.clip(.38 + .55 * ramp(s2 + s1 * .5, -.4, 1.3) * ramp(1.3 - r2, 0, 1.2), 0, 1)), small); C = mix(C, mix(np.broadcast_to(hexc('#5d7078'), C.shape), glit, inside), wat * .96); C = screen(C, (G(wat * inside * (1 - .6 * small), 7 * k) * .42)[..., None] * hexc('#e0a050')); bank = np.clip(G(wat, 1.6 * k) - wat, 0, 1) * land; return C * (1 - bank * .9)[..., None], wat


def city(c, B):
    """百灶：北半边压暗，宫殿的红提一点"""
    dc = c.D['Diffuse Color']; me = c.is_city('baizao'); red = (dc[..., 0] > .25) & (dc[..., 1] < .12); B = B * (1 - .30 * ramp(262 - c.my, 0, 20) * me * (1 - G(red * 1., .6 * c.k)))[..., None]; return np.where((red & me)[..., None], B * 1.12, B)


def air(c, C):
    """太阳在北边天上偏右，低低压过来；雾贴江谷、石峰脚、坡下，越低越浓"""
    mx, my, k, xx, yy, u, v, ow = c.mx, c.my, c.k, c.xx, c.yy, c.u, c.v, c.own_paint; r1, r2, mt, wat, town, cloud = c.r1, c.r2, c.mt, c.wat, c.town, c.cloud; sand = c.at('sand')
    ray = np.exp(-((u - .60 + v * .10) / .34) ** 2) * (1 - ramp(v, .0, .62)) * (.80 + .30 * fbm(xx / k * .9 + yy / k * .35, yy / k * .2, .004, 44, 3)); C = screen(C, np.clip(ray * c.L.get('ray', .55) * (.35 + .65 * G(ow, 40 * k)), 0, .6)[..., None] * hexc('#e8b070'))
    z = c.z; f1 = fbm(mx, my, .024, 31, 5, .7, 1.8); f2 = fbm(xx / k, yy / k, .008, 32, 5, .4, 2.6); low = 1 - ramp(z, 5.0, 9.5); fg = np.maximum(np.exp(-(r1 / 13) ** 2), np.exp(-(r2 / 6) ** 2) * .5) * ramp(f1 + f2 * .5, -.2, 1.3) * .56 + np.exp(-(np.hypot((mx - 991) / 34, (my - 291) / 11)) ** 2) * .46 + np.exp(-(np.hypot((mx - 1060) / 44, (my - 309) / 8)) ** 2) * .20 + ramp(mt, .1, .5) * low * ramp(f1, .0, 1.2) * .42 + sand * ramp(f1 + f2, .5, 1.8) * .30
    fg = np.clip(fg * ramp(my, 205, 240) * np.where(town, np.clip(1 - (z - 6.) / 5, 0, .55), 1), 0, .62); fg = G(fg, 2.0 * k) * (1 - wat * .72); tint = mix(np.broadcast_to(hexc('#b19fa7'), C.shape), hexc('#dcb58c'), np.clip(ramp(f2, -.4, 1.2) * .55 + sand * .7, 0, 1)); return mix(C, tint * (.62 + .38 * cloud[..., None]), fg), fg


def after(c, C):
    """主楼的楼顶：越走近越黑，最后整片化成夜色（书 5_210 里就是一整块黑）。然后是岁陵：地上裂开的口子，外沿焦黑，里头透暗红"""
    roof = G((c.is_city('longmen') & (c.D['Position'][..., 2] > 26.2) & (c.up > .9)) * 1., .5 * c.k) * ramp(c.zoom, 1.6, 9.); C = mix(C, hexc('#15172f') * (1 + .03 * fbm(c.X, c.Y, 1.6, 5, 3))[..., None], roof * .97)
    h, w = C.shape[:2]; k = c.k; sx, sy = c.L['marks']['suiling']; r = np.random.default_rng(3); u = np.linspace(-1, 1, 41); wob = np.cumsum(r.normal(size=41)) * .16; wob -= np.linspace(wob[0], wob[-1], 41); mid = np.stack([sx + u * 5.8, sy - u * 1.6 + wob + r.uniform(-.30, .30, 41)], -1); wd = (1 - np.abs(u) ** 1.6) * .62 * r.uniform(.35, 1.3, 41); P = [np.concatenate([mid - np.stack([0 * wd, wd], -1), (mid + np.stack([0 * wd, wd], -1))[::-1]])]
    for i, a in ((12, 1.0), (21, -.9), (29, .8)): t = np.linspace(0, 1, 9); b = mid[i] + np.stack([t * 2.6 * np.sign(a) * .7, t * 2.2 * a + r.uniform(-.12, .12, 9)], -1); q = (1 - t) * .22; P.append(np.concatenate([b - np.stack([q, 0 * q], -1), (b + np.stack([q, 0 * q], -1))[::-1]]))
    m = c.shape(P, .3); C = C * (1 - np.clip(G(m, 3.4 * k) * 1.7, 0, .88)[..., None]); C = screen(C, (G(m, 8 * k) * .9)[..., None] * hexc('#b15d47')); core = ramp(G(m, .8 * k), .35, .95); return mix(C, hexc('#b15d47') * (.42 + .62 * core)[..., None], m * .92)

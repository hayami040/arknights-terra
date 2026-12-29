"""雷姆必拓的颜色：近正午的硬光。晒白的赭红硬地、锈红的岩壁、蓝影子、黑源石、一池池水蓝、亮的海。照 docs/near-art/rim-billiton.md 第 2、3、6 节"""
import numpy as np, cv2
from overlay import grad, hexc, mix, seg_dist
from thick import ramp, G, lum
from compose import screen


STEAM = [(913.5, 549, 78, 15, '#eef0ea', .85), (806.5, 449, 62, 12, '#eef0ea', .75), (949, 527, 40, 12, '#e6e8e4', .35)]          # 地图坐标、画面上多高多宽（1600 宽的像素）、颜色、浓度


def colour(c):
    mx, my, k, S, l = c.mx, c.my, c.k, c.S, c.l; at = c.at; up = c.up; steep = 1 - ramp(up, .55, .93); c.steep = steep
    n1, n2, n3 = c.noise(.016, 5, 4, 1, 1.2), c.noise(.06, 6, 5), c.noise(.022, 8, 5, .5, 2.2); c.n1 = n1
    shade = 1 - ramp(l, .30, .62); c.shade = shade                                    # 影子里：映天光，发蓝
    hero = np.exp(-(np.hypot((mx - 901) / 58, (my - 500) / 42)) ** 2)
    rel = np.clip(c.lit - .82, -.4, .2) * (1 - shade); l2 = np.clip(l * (.86 + .07 * n1) + rel * .55 - np.clip(c.gully, 0, 1) * .05 - .05 * (1 - hero), 0, 1); c.l2 = l2
    # 开阔的硬地：主色掺晒白，一大片一大片深浅不同
    dry = grad(l2, [(0, '#1f2233'), (.20, '#3f3743'), (.38, '#77503f'), (.54, '#ab7a59'), (.68, '#c59d7b'), (.80, '#d9bc9c'), (1, '#f3e6d0')])
    red = grad(l2, [(0, '#1d1f30'), (.20, '#402b36'), (.38, '#7a3d2c'), (.54, '#a9573b'), (.68, '#c27850'), (.80, '#d99b73'), (1, '#f0cfaa')])
    zone = np.clip(ramp(n2 + n1 * .6, -.1, 1.5) * .50 + ramp(c.at('sd') / S + n2 * 3, -7, 3) * .42 + ramp(G(c.mt, 5 * k), .05, .5) * .5, 0, 1); Y = mix(dry, red, zone)
    white = ramp(n3, .35, 1.3) * (1 - steep) * ramp(l, .5, .75); Y = mix(Y, np.clip(Y * 1.12 + hexc('#cdaf95') * .16, 0, 1), white * .7)                       # 晒白的泥滩，横着的亮条
    Y = mix(Y, Y * hexc('#a58a5c') * 1.45, np.clip(at('wash') * .55, 0, 1))
    speck = c.noise(.9, 33, 3); clay = c.noise(.30, 34, 4, .55, 1.7); Y = Y * (1 - (ramp(speck, .9, 1.9) * .16 + ramp(clay, .5, 1.6) * .10) [..., None] * (1 - shade)[..., None]); Y = mix(Y, Y * hexc('#8e7263') * 1.25, ramp(c.noise(.045, 35, 5, .8, 1.6), .55, 1.4) * .45)
    # 岩壁：一层层横的岩层，深红、土黄、紫褐交替
    z = c.z / S; band = z * 1.15 + c.noise(.05, 31, 3) * .5 + c.noise(.4, 32, 3) * .12; b = band - np.floor(band); idx = np.floor(band).astype(int) % 5; pal = np.stack([hexc(q) for q in ('#8a4f33', '#b0603c', '#6b3a34', '#c08558', '#97472f')]); strata = pal[idx] * (.62 + .80 * l2)[..., None] * (1 - .30 * ((b < .16) | (b > .93)))[..., None]; Y = mix(Y, np.clip(strata, 0, 1), np.clip(steep * 1.15, 0, .92)); mesa = c.at('strata') * (1 - steep); Y = mix(Y, mix(red, np.clip(red * 1.08 + .03, 0, 1), ramp(n2, 0, 1)), mesa * .6)
    # 大裂谷：壁红，谷底黑
    rf = at('rift'); Y = mix(Y, np.clip(hexc('#7e3322') * (.55 + .9 * l2[..., None]), 0, 1), ramp(rf, .04, .4) * .85); Y = mix(Y, c.full('#1b1416'), ramp(rf, .62, .96) * .90)
    # 南边的结晶地：灰蓝发白
    pale = at('pale'); py = grad(np.clip(l2 + .05 * n2, 0, 1), [(0, '#1d2836'), (.3, '#48586a'), (.55, '#8b99a4'), (.8, '#c3c9c8'), (1, '#eceadf')]); Y = mix(Y, py, np.clip(pale * 1.1, 0, .92))
    # 车辙、公路
    rut = at('rut'); Y = Y * (1 - (np.clip(rut, 0, 1) * .34)[..., None]); rd = at('road'); gap = ramp(c.noise(.35, 41, 4), -1.5, -.6) * ramp(c.noise(.09, 42, 3), -1.3, -.6); Y = mix(Y, np.clip(hexc('#5a4a44') * (.45 + .75 * l2[..., None]), 0, 1), rd * gap * .80)
    ed = np.clip(at('edge'), 0, 1); Y = mix(Y, hexc('#f0a070'), ramp(ed, .25, .8) * .62 * (1 - shade))
    # 灌木、池沿
    bs = at('bush'); Y = mix(Y, grad(l2, [(0, '#161c1e'), (.35, '#2f3a26'), (.6, '#59643a'), (.85, '#8f9150'), (1, '#c4bb7c')]), np.clip(bs, 0, 1) * .85); lp = np.clip(at('lip'), 0, 1); rn = c.noise(.35, 51, 3); sin_ = np.sin(lp * 22 + rn * 1.2) * .5 + .5; Y = mix(Y, mix(np.clip(hexc('#a87a4a') * (.35 + .8 * l2[..., None]), 0, 1), np.clip(hexc('#7c7446') * (.35 + .8 * l2[..., None]), 0, 1), np.clip(ramp(rn, -.3, .8) * .7 + sin_ * .3, 0, 1)), ramp(lp, .30, .85) * .62); Y = mix(Y, np.clip(hexc('#e2cda4') * (.4 + .75 * l2[..., None]), 0, 1), ramp(lp, .90, 1.) * .55)
    mn = at('mine'); Y = mix(Y, Y * hexc('#b8806a') * 1.12, mn * (1 - steep) * .7); Y = Y * (1 - .34 * ramp(1.5 - c.z / S, -.6, 1.0) * mn)[..., None]          # 露天矿坑越往下越暗
    # 矿坑：头像要坐在暗处
    st = at('seat'); Y = mix(Y, np.clip(hexc('#5e3429') * (.5 + .8 * l2[..., None]), 0, 1), ramp(st, .05, .42) * .70); Y = mix(Y, c.full('#332a29'), ramp(st, .55, .98) * .86)
    # 影子发蓝
    cool = np.clip(shade * (1 - steep * .55) * (1 - ramp(rf, .3, .8)), 0, 1); Y = mix(Y, np.clip(lum(Y)[..., None] * .6 + hexc('#3d4c66') * .62, 0, 1), cool * .58)
    # 颜色铺到海边；往左、往下、海湾北岸慢慢退回灰
    own = ramp(mx + (my - 500) * .12 + n1 * 5, 774, 800) * (1 - ramp(my + n1 * 4, 574, 598)) * (1 - .80 * ramp(434 - my + (mx - 900) * .10 + n1 * 3, 0, 9) * ramp(mx, 876, 892)) * (1 - .8 * ramp(411 - my + n1 * 4, 0, 18)); own = np.clip(np.maximum(own, c.own), 0, 1)
    c.own2 = own; return dict(land=np.clip(Y, 0, 1), own=own, light=l2)


def water(c, C):
    """近正午的亮海：深水蓝灰，近岸天蓝，一道道横的碎光"""
    k, S, l = c.k, c.S, c.l; d = np.clip(c.d, -90 * S, 0) / S; s1, s2, s3 = c.haze(.022, 9, 5, .14, 2.6), c.haze(.06, 19, 4, .2, 3.0), c.haze(.012, 29, 4, .5, 1.4)
    near = np.exp(d / 4.5); mid = np.exp(d / 22); W = mix(c.full('#2c5068'), hexc('#4b7f9f'), np.clip(mid * .80 + s3 * .22 + .06, 0, 1)); W = mix(W, hexc('#83b2c8'), np.clip(near * .85 + s2 * .05, 0, 1) * .80); W = W * (1 + .06 * s2 + .05 * s1)[..., None]; glint = ramp(s1 + .4 * s2, 1.05, 2.1) * (.25 + .5 * mid) * ramp(c.v, .02, .3); W = screen(np.clip(W, 0, 1), glint[..., None] * hexc('#dff0f4') * .50); foam = ramp(near, .80, .97) * ramp(s2 + s1, -.6, .9); W = mix(W, hexc('#e6efe9'), foam * .5); sm = G(c.sea * 1., .7 * k); C = mix(C, W, sm)
    wat = np.clip(c.riv, 0, 1) * (1 - sm) * (1 - G(c.town * 1., .5 * k)); r = mix(c.full('#3b7390'), hexc('#7fb4cc'), np.clip(.35 + .30 * s1 + .2 * s2, 0, 1)); C = mix(C, r, wat * .94)
    po = c.at('pool') * c.land; t = np.clip(.5 + .28 * c.noise(.25, 61, 4) + .2 * s2, 0, 1); C = mix(C, mix(mix(c.full('#2f6b8c'), hexc('#5b9dbf'), t), hexc('#a5d0d6'), ramp(1 - G(po, 2.2 * k), .12, .5) * .75), ramp(po, .35, .75) * .96)                       # 热泉池：每片红土里一小处水蓝
    mi = c.at('mirror') * c.land; pan = c.at('pan') * c.land * (1 - mi); C = mix(C, np.clip(mix(c.full('#e9dfca'), hexc('#b9c4c6'), ramp(c.noise(.10, 65, 4, .5, 1.7), -.2, 1.3) * .7) * (.42 + .62 * l[..., None]), 0, 1), np.clip(pan * ramp(c.noise(.12, 64, 4, .5, 1.6), -1.5, .1) * .82, 0, 1)); cl = c.haze(.010, 62, 5, .30, 2.6) + .5 * c.haze(.035, 63, 4, .25, 2.8); sky = mix(mix(c.full('#7894aa'), hexc('#b4c6cf'), ramp(cl, -1.0, -.1)), hexc('#efe3c8'), ramp(cl, -.15, .75) * .90); C = mix(C, sky, ramp(mi, .3, .7) * .95); eg = np.clip(G(mi, 2.0 * k) - mi, 0, 1) * c.land; C = mix(C, hexc('#f1e9d6'), np.clip(eg * 1.5, 0, .75))
    return C, np.clip(np.maximum(wat, np.maximum(ramp(po, .4, .8), ramp(mi, .4, .8)) * .9), 0, 1)


def city(c, B):
    """背光的墙：上半截映天光偏蓝，下半截被红土反上来的光染暗橙"""
    l = lum(B); up = c.up; wall = (1 - ramp(up, .2, .7)) * c.town; dark = wall * (1 - ramp(l, .25, .6)); B = B + dark[..., None] * np.array([-.012, .004, .030], np.float32); B = B * (1 + dark[..., None] * np.array([.05, -.01, -.03], np.float32) * (1 - ramp(c.z, 4, 14))[..., None]); deck = c.is_city('tietun') * ramp(up, .5, .9) * (1 - ramp(l, .16, .42)); B = B * (1 + .55 * deck)[..., None] + deck[..., None] * np.array([.020, .016, .014], np.float32); return near_deck(c, B)          # 大铁屯平台左前那片街落在大桶影子里，提一档


END = (904.473, 506.043, 22.806)          # 推进最后停的地方，和 push.json 的 end 一样
WOOD = '#c49e70'                         # 化成的木桌色


def near_deck(c, B):
    """推到跟前才看得见的：桶顶钢板的磨花、水渍、锈、铆钉。按地图坐标画，几档之间对得上"""
    show = float(ramp(np.float32(c.zoom), 2.5, 9))
    if show <= 0: return B
    deck = c.is_city('tietun') * ramp(c.up, .85, .97) * np.exp(-(np.hypot(c.mx - END[0], c.my - END[1]) / 9) ** 6) * show; f = lambda s, n, o=5, ax=1., ay=1.: c.noise(s, n, o, ax, ay)
    a = np.deg2rad(8); X = (c.mx - END[0]) * np.cos(a) + (c.my - END[1]) * np.sin(a); Y = -(c.mx - END[0]) * np.sin(a) + (c.my - END[1]) * np.cos(a)
    wear, stain, scratch, fine = f(.9, 201), f(.35, 202, 5), f(3., 203, 4, .35, 3.), f(9., 204, 4)
    B = B * (1 + deck * (.085 * wear + .05 * fine + .05 * scratch))[..., None]; B = mix(B, B * hexc('#a9683f') * 1.45, deck * ramp(stain + .4 * wear, .55, 1.7) * .55); B = mix(B, B * hexc('#7e6450') * 1.3, deck * ramp(scratch + .5 * fine, 1.0, 2.2) * .35)
    step = .42; gx, gy = X / step - np.round(X / step), Y / step - np.round(Y / step); bolt = np.hypot(gx, gy) * step; far = ramp(np.hypot(X, Y), .55, .8); size = .030; B = mix(B, B * .62, deck * far * (1 - ramp(bolt, size, size * 1.5)) * .7); B = mix(B, np.clip(B * 1.25, 0, 1), deck * far * (1 - ramp(np.hypot(gx + .02, gy + .02) * step, size * .3, size * .8)) * .5)
    return B


def air(c, C):
    """空气干，没有雾。远处被热气漂白；尘土只在沙墙、城脚；几缕白汽"""
    k, S, mx, my = c.k, c.S, c.mx, c.my; far = ramp(446 - my, 0, 60); C = mix(C, hexc('#a9b4c2'), np.clip(far * .42, 0, .42)); f1 = c.haze(.010, 71, 5, .6, 1.6); fg = np.zeros_like(c.l)
    q = c.L['cities']['tietun']; x, y = q['at']; r = q['r']; foot = np.exp(-(np.hypot((mx - x) / (r * 1.10), (my - y - r * .52) / (r * .26))) ** 4) * (1 - c.town) * ramp(f1, -.8, 1.0); C = mix(C, hexc('#c9a582'), np.clip(foot * .34, 0, .5)); fg = np.maximum(fg, foot * .3)
    for i, (px_, py_, hh, ww, col, op) in enumerate(STEAM):          # 间歇泉的水汽：根部细而白，往上散开，被风带向东
        q = c.px([[px_, py_]], .4 * S)[0]; hh, ww = hh * k, ww * k; t = np.clip((q[1] - c.yy) / hh, 0, 1.2); cx = q[0] + (t ** 1.5) * hh * .22 + c.haze(.03, 72 + i, 3) * 6 * k * t; wd = ww * (.16 + .84 * t ** .9); pl = np.exp(-((c.xx - cx) / wd) ** 2) * ramp(t, 0, .04) * (1 - ramp(t, .45, 1.1)) * ramp(c.haze(.045, 82 + i, 4, 1, .7) + 1.0 * (1 - t), -.8, .9); C = mix(C, hexc(col), np.clip(pl * op, 0, .85)); fg = np.maximum(fg, pl * .3)
    c.hp = C - np.dstack([G(C[..., i], 5 * k) for i in range(3)]); c.C0 = C
    return np.clip(C, 0, 1), fg


def after(c, C):
    """厚涂的大笔会把岩层、裂谷、车辙这些细纹抹平：把描之前的细部按需要加回一部分"""
    m = np.clip(np.maximum(c.steep * .95, np.maximum(ramp(c.at('rift'), .02, .3), np.maximum(c.at('rut') * .55, np.maximum(ramp(c.at('mirror'), .2, .8) * .2, np.maximum(c.at('lip') * .6, c.at('bush') * .5))))) * c.land * (.25 + .75 * c.own2), 0, 1); C = np.clip(C + c.hp * (.12 + .78 * G(m, .8 * c.k))[..., None] * c.land[..., None], 0, 1)
    # 落点四周慢慢压到木桌色，化的时候才不会突然变暗。按离落点多远压，不按哪一档压：同一点在各档里颜色一样，叠起来没有方框
    near = 1 - ramp(np.hypot(c.mx - END[0], c.my - END[1]), .45, 3.6); t = near * float(ramp(np.float32(np.log2(max(c.zoom, 1))), 1.5, 3.4)); l = lum(C)[..., None]; wood = hexc(WOOD) * np.clip(.62 + .42 * l, .25, 1.06); return mix(C, np.clip(wood, 0, 1), t.astype(np.float32))

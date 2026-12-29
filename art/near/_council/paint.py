"""谢拉格自己的颜色：日照雪、群青雪影、近黑的针叶林、雪盖不严的田、蓝宝石的湖冰。颜色照 docs/near-art/kjerag.md 第 2 节"""
import numpy as np, cv2
from overlay import grad, hexc, mix, fbm
from thick import ramp, G, lum
from compose import screen


def fin(C, ow=1.):
    """compose 最后那道收尾对颜色做了什么（本国的部分）"""
    l = lum(C)[..., None]; C = np.clip(l + (C - l) * (1 + .11 * ow), 0, 1); C = C + (ramp(C, .0, .86) - C) * .30; return 1 - (1 - np.clip(C, 0, 1)) ** (1.10 + .14 * ow)


def pre(col):
    """卡里的色值 → 收尾之前该填什么，画出来才正好是卡里的颜色"""
    t = hexc(col).astype(np.float64); x = t.copy()
    for _ in range(60): x = np.clip(x + (t - fin(x[None])[0]) * .7, 0, 1)
    return '#' + ''.join(f'{int(round(v * 255)):02x}' for v in x)


LAD = lambda s: [(a, pre(b)) for a, b in s]
SNOW = LAD([(0, '#131d58'), (.12, '#25347c'), (.27, '#3d4f99'), (.40, '#5165ab'), (.50, '#7b8ec6'), (.59, '#adbce1'), (.68, '#d4dbec'), (.80, '#e5e8f0'), (.90, '#f1f1f1'), (1, '#fdf6ee')])
PINE = LAD([(0, '#070d22'), (.28, '#101a33'), (.52, '#1c2226'), (.78, '#38392a'), (1, '#74809c')])
FIELD = LAD([(0, '#1f2436'), (.35, '#34374a'), (.60, '#46463e'), (.82, '#5f5d4c'), (1, '#8a8470')])
ROCK = LAD([(0, '#10142c'), (.20, '#1d223c'), (.38, '#30344f'), (.58, '#4d5068'), (.80, '#7f7d84'), (1, '#aca69f')])


def colour(c):
    k, mx, my, l = c.k, c.mx, c.my, c.l; at = c.at; wood, high, field, rid, hedge, grass, ice, rail = (at(q) for q in ('wood', 'high', 'field', 'rid', 'hedge', 'grass', 'ice', 'rail')); vic = G((np.round(at('nat', cv2.INTER_NEAREST)) == c.L['vic']) * 1., .8 * k); tree = c.land & (c.z - at('H') > .10) & (G((wood > .02) * 1., 2 * k) > .02); tr = G(tree * 1., .4 * k)
    c.cloud = ramp(c.noise(.022, 5, 4, 1, 1.5), -.9, .8); n1, n2 = c.noise(.09, 7, 4), c.noise(.5, 8, 3)
    e = np.clip(l, 0, 1); z = c.z; plain = 1 - ramp(at('H') / c.V, 4.5, 8.5); s = e * (.70 + .36 * c.cloud * plain + .28 * (1 - plain)) + n2 * .012 + n1 * .014; s = np.where(c.sea & (at('lake') < .02), .34, s); s = s * (.93 + .10 * c.spot(478.5, 362.5, 15, 12)); shan = c.spot(481.2, 359.5, 10.5, 8.5, 6) * ramp(z, 5.2, 7.5); top = c.spot(481.2, 358.2, 5.5, 5.5, 4) * ramp(z + n1 * .8, 10.4, 13.6)
    bnd = c.noise(.05, 12, 3) * .5 + z * 1.15; bnd = ramp(np.abs(bnd - np.round(bnd)), .16, .34); s = np.clip(s + high * (np.clip(c.gully, 0, 1.2) - .35) * .06 + high * .03 * fbm(c.X * .8, z / c.V * 1.2, .5, 14, 3) + high * (1 - shan) * ramp(c.up, .52, .84) * .085 + shan * (ramp(c.up, .46, .78) * .16 + .05 * n1 + (bnd - .5) * .13 * (1 - top)) + top * (.17 + .20 * ramp(c.up, .35, .7)), 0, 1)          # 圣山：岩阶的平台亮一档，山尖发白
    s = s * (1 - .40 * c.spot(461.0, 359.6, 2.5, 2.6, 4) * (z < 6)); Y = grad(s, SNOW); steep = ramp(1 - c.up, .34, .58) * np.maximum(high, shan); rk = fbm(c.X * 1.5 + c.Y * .35, z / c.V * .42 + c.X * .10, .50, 9, 4) * 1.0 + (1 - np.clip(c.gully, 0, 1.2)) * .55 - .25 + (bnd - .5) * .9 * shan; Y = mix(Y, grad(np.clip(s * 1.0, 0, 1), ROCK), np.clip(steep * ramp(rk, .42, .80) * .84 * (1 - top * .75), 0, 1))
    Y = mix(Y, grad(np.clip(s, 0, 1), FIELD), np.clip(field * (1 - ramp(rid / np.maximum(field, .05), .36, .62)) * .80 + hedge * .8, 0, .9)); Y = mix(Y, grad(np.clip(s * .82, 0, 1), FIELD), ramp(grass + n2 * .06, .34, .56) * .74); Y = mix(Y, mix(c.full(pre('#245288')), hexc(pre('#8fb0d6')), np.clip(.25 + .5 * n1, 0, 1)), ice * .72)
    Y = mix(Y, grad(np.clip(s * .55, 0, 1), PINE), np.clip(ramp(wood, .15, .6) * (1 - tr) * .90, 0, 1)); T = grad(np.clip(e * 1.35 + n2 * .05, 0, 1), PINE); white = ramp(c.D['Diffuse Color'][..., :3].min(-1), .30, .42) * tree * (c.zoom > 1.6); T = mix(T, grad(np.clip(s, 0, 1), SNOW), np.maximum(ramp(c.up, .50, .80) * ramp(n2 + n1 * .6, .35, 1.2) * ramp(e, .3, .6) * .6 * (c.zoom <= 1.6), white * .82)); Y = mix(Y, T, tr)
    # 铁路：雪里两道压暗的辙，断断续续
    gr = G((c.land & (~tree)) * 1., .4 * k) * (1 - c.at('padz')); wear = ramp(c.noise(.20, 71, 3), -1.0, -.45); al = c.at('along', cv2.INTER_NEAREST) / .17; tie = (1 - ramp(np.abs(al - np.round(al)), .16, .30)) * (1 - ramp(rail, .15, .19)); rut = 1 - ramp(np.abs(rail - .105), .016, .046); Y = mix(Y, grad(np.clip(s * .9, 0, 1), SNOW) * .86, (1 - ramp(rail, .20, .34)) * gr * .5); Y = mix(Y, hexc(pre('#2c2a3c')), np.clip(np.maximum(rut * .80, tie * .52) * wear * gr, 0, .82))
    c.vicm = vic; return dict(land=Y, own=np.clip(1 - vic, 0, 1) * (1 - .0 * l), light=np.clip(s, 0, 1) * .5)


def water(c, C):
    """湖冰：底子深蓝，一层薄薄的亮，细白裂纹只在湖里；岸边一圈碎雪"""
    k = c.k; H = c.at('H'); lake = G((c.sea & (c.at('lake') > .02)) * 1., .6 * k); s1, s2 = c.noise(.10, 9, 5, .6, 1.6), c.noise(.36, 10, 4, .6, 1.5); base = mix(c.full(pre('#235a9e')), hexc(pre('#3d74bd')), np.clip(.70 + .45 * s1, 0, 1)); base = mix(base, hexc(pre('#7fb0ea')), np.clip(ramp(s2 + s1 * .6, .55, 1.7) * .55, 0, 1)); base = base * (.62 + .55 * np.clip(c.l / .30, 0, 1))[..., None] if False else base
    sh = 1 - ramp(G(np.minimum(lum(c.raw), .03), .8 * k), .0045, .0145); base = mix(base, hexc(pre('#16305e')), sh * .82); ck = np.minimum(np.abs(c.noise(.13, 61, 3)), np.abs(c.noise(.21, 62, 3) + .15)); base = mix(base, hexc(pre('#dfe9f6')), (1 - ramp(ck, .004, .020)) * ramp(c.noise(.2, 63, 3), -.3, .5) * .55); d = -H; base = mix(base, hexc(pre('#c9d6ea')), (1 - ramp(d + s2 * .10, .05, .34)) * .75); return mix(C, base, lake), lake * 0.


def city(c, B):
    """城里的雪顶用和雪地同一条颜色：受光是暖白，背光是群青。木头和砖提一点暖，金木牌再亮一档"""
    a = c.D['Diffuse Color'][..., :3]; mx, mn = a.max(-1), a.min(-1); snow = ramp(mn, .30, .46) * c.town; hero = c.is_city('shengshan'); l = np.clip(lum(B), 0, 1)
    warm = ramp((a[..., 0] - a[..., 2]) / np.maximum(mx, .02), .22, .6) * c.town * (1 - snow); w = lum(B)[..., None]; B = mix(B, np.clip((w + (B - w) * np.where(hero, .98, .80)[..., None]) * np.where(hero, 1.10, 1.02)[..., None], 0, 1), warm); gold = ramp(a[..., 0], .30, .46) * ramp((a[..., 0] - a[..., 2]) / np.maximum(mx, .02), .28, .44) * hero * (c.D['Emission'][..., 0] > .03) * (c.D['Emission'][..., 0] < .8); B = mix(B, grad(np.clip(l, 0, 1), [(0, '#46301c'), (.40, '#8a6234'), (.70, '#c4924c'), (.90, '#deb26a'), (1, '#efcf95')]), gold * .80)          # 金木牌：再亮也是金的，不发白
    B = mix(B, grad(np.clip(l * np.where(hero, 1.04, .98), 0, 1), SNOW), snow * np.where(hero, .52, .66))
    # 走近了：雪面的起伏在背光里也看得出来。天光在太阳那边亮一点，朝那边的坡提亮、背着的压暗；只取比周围多出来的那点朝向，整片的深浅不变
    N = c.D['Normal']; m = snow * hero; near = ramp(c.zoom, 1.3, 3.2); face = N[..., 0] * np.sin(c.az) + N[..., 1] * np.cos(c.az); rel = np.zeros_like(face)
    for s_, w_ in ((4, .16), (14, .34), (44, .80), (110, .45)): g = G(m, s_ * c.k); rel += w_ * (face - G(face * m, s_ * c.k) / np.maximum(g, 1e-3))
    lit = ramp(l, .55, .85); return B * (1 + np.clip(rel * (1.0 - .62 * lit), -.17, .17) * m * near)[..., None]


def air(c, C):
    """北边平原淡进薄雪雾；湖边薄薄一层；圣山尖上一缕被风吹向东的雪烟"""
    k = c.k; f1, f2 = c.noise(.018, 31, 5, .6, 1.8), c.haze(.007, 32, 5, .35, 2.4); no = (1 - ramp(c.my + f1 * 2.2, 321, 338)) ** 1.3 * .62; ea = ramp(c.mx - (c.my - 350) * .1, 497, 516) * (1 - ramp(c.my, 372, 384)) * .30 * ramp(f1 + f2, -.8, .8); lk = np.exp(-(c.path([(456.4, 361.5), (462, 359.4), (468, 360.4)]) / 1.7) ** 2) * ramp(f1 + f2 * .6, -.2, 1.2) * .22
    fg = np.clip(np.maximum(no * (.82 + .22 * f1), ea) + lk, 0, .72) * (1 - .55 * c.town); C = mix(C, mix(c.full(pre('#93a2cf')), hexc(pre('#dfe0ea')), np.clip(.35 + .3 * f2 + .22 * f1, 0, 1)), G(fg, 2 * k))
    x0, y0 = c.px([[481.2, 358.0]], .1)[0]; t = (c.xx - x0) / k; wv = c.haze(.012, 35, 4, .8, 1.6); mid = y0 / k - 2 - np.maximum(t, 0) * .10 + 10 * np.sin(t / 58.) * ramp(t, 10, 120) + wv * 7 * ramp(t, 0, 60); wd = 4 + np.maximum(t, 0) * .15; pl = np.exp(-(np.abs(c.yy / k - mid) / wd) ** 1.6) * ramp(t, -7, 6) * (1 - ramp(t, 60, 205)) * np.clip(.62 + .42 * c.haze(.035, 36, 4, .35, 2.2), 0, 1); C = screen(C, G(pl, 1.0 * k)[..., None] * hexc('#eef1fb') * .95)
    return C, G(fg, 2 * k)

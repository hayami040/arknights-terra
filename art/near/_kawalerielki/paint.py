"""卡西米尔的颜色，照 docs/near-art/kazimierz.md 第 2、3、6 节：近黑带绿的夜草、风翻亮的草尖、首都漏到草上的洋红和青。邻国和湖是不带绿的中性灰，压到夜里。"""
import numpy as np, cv2
from overlay import grad, hexc, mix
from thick import ramp, G, lum
from compose import screen
NIGHT = [(0, '#0f1918'), (.14, '#1a2522'), (.32, '#2b3320'), (.50, '#454a27'), (.68, '#6f7538'), (.85, '#a0a860'), (1, '#c0c47e')]          # 夜影 #1a2323、夜草 #292f1f、草尖 #81915b 都落在这条梯子上
MAG, CYAN, WARM, WINE = '#c23f9c', '#22b7d8', '#c2a35f', '#a8284f'
WIND = .90          # 风向：从西北往东南，草往这边倒（弧度，x 向东、y 向南）


def heart(c, n):
    """离这座城的中心多远（以半径为 1），和地面朝着它的程度"""
    q = c.L['cities'][n]; dx, dy = q['at'][0] - c.mx, q['at'][1] - c.my; d = np.hypot(dx, dy) + 1e-3; N = c.D['Normal']; t = .5 * q['r'] / np.maximum(d, .3 * q['r']); f = np.clip((N[..., 0] * dx / d - N[..., 1] * dy / d + N[..., 2] * t) / np.sqrt(1 + t * t), 0, 1); return d / q['r'], f, np.arctan2(dy, dx)


def grass(c, f, seed, long=7.):
    """顺风倒的长草：又细又长的一丝丝，约 -1～1"""
    from overlay import fbm
    ca, sa = np.cos(WIND), np.sin(WIND); a, b = c.X * ca + c.Y * sa, -c.X * sa + c.Y * ca; return fbm(a, b, f, seed, 4, 1 / long, 1.0)


def colour(c):
    k, own, wood, field, rows, crest, rut, gust, flat = c.k, c.own, *(np.clip(c.at(q), 0, 1) for q in ('wood', 'field', 'rows', 'crest', 'rut', 'gust', 'flat'))
    c.wood, c.flat = wood, flat; c.patch = ramp(c.noise(.045, 77, 4), -.7, .6); c.blade = bl = grass(c, .62, 21); big = c.noise(.018, 5, 4); mid = grass(c, .16, 22, 4.)
    l = c.l; hill = 1 - flat
    l2 = l * (.65 + .22 * ramp(big, -.9, .9)) + (bl * .070 + mid * .065) * (.35 + l) - np.clip(c.gully, 0, 1) * .07; l2 = l2 * (1 - .30 * flat * (1 - gust * .5)) + crest * (.27 + .14 * bl) * ramp(l, .15, .4)          # 平原沉一档，只有浪尖提起来
    edge = np.clip(c.lit - G(c.lit, 5 * k), 0, 1) * hill * own; l2 = l2 + edge * ramp(l, .2, .5) * .55          # 坡顶一条细边
    l2 = np.clip(l2, 0, .90); Y = grad(l2, NIGHT)
    f2 = np.clip(l2 * .9 + (rows - .5) * .20 + .03, 0, 1); Y = mix(Y, grad(f2, [(0, '#12170f'), (.3, '#292c18'), (.6, '#4d4f29'), (1, '#83834e')]), field * .72)
    Y = mix(Y, Y * .52 + hexc('#0d1412') * .22, rut * .62); w2 = np.clip(l * .85 - .05, 0, 1); Y = mix(Y, grad(w2, [(0, '#0c1615'), (.30, '#182b25'), (.60, '#34492f'), (1, '#8c9a5c')]), wood)
    # 灯真照到的地（村里的路灯、茨沃涅克的墙灯）：发暖，不发绿
    li = c.raw / np.maximum(c.D['Diffuse Color'][..., :3], .03); wm = G(ramp(li[..., 0] / (li[..., 2] + 2e-3), 2.0, 3.6), .8 * k) * (1 - c.town); Y = mix(Y, grad(np.clip(l * .92, 0, 1), [(0, '#12120c'), (.35, '#3a2f1a'), (.65, '#80683a'), (1, '#dcbc7c')]), wm * .9)
    # 首都的光：一格半以内的草被染亮，朝着城的坡更亮，看得出草丝
    d, f, a = heart(c, 'kawalerielki'); q = np.maximum(d - .86, 0); fall = np.exp(-(q / .52) ** 1.35) * (1 - c.town); tex = np.clip(.46 + .62 * f + .52 * bl + .26 * mid, .08, 1.8) * (1 - .55 * wood) * (.55 + .45 * ramp(c.noise(.05, 9, 4), -.8, .7)); cy = ramp(np.cos(a * 1.0 + 2.2) + .35 * c.noise(.04, 12, 3), .35, 1.0) * .75
    glow = hexc(MAG) * (1 - cy)[..., None] + hexc('#1fa9b4') * .80 * cy[..., None]; g = lum(Y)[..., None]; Y = mix(Y, g * (glow / np.maximum(lum(glow)[..., None], .05)) * .62 + Y * .12, np.clip(fall * 1.05, 0, .88)); Y = screen(Y, glow * (fall * tex * .98)[..., None]);          # 先把草的绿退掉再加光，不然洋红压在黄绿上会发灰
    Y = screen(Y, hexc('#e52ae5') * (np.exp(-(q / .17) ** 2) * tex * .34 * (1 - c.town))[..., None]); c.hero_fall = fall
    d, f, _ = heart(c, 'dzwonek'); q = np.maximum(d - .80, 0); Y = screen(Y, hexc(WINE) * (np.exp(-(q / .24) ** 1.6) * np.clip(.4 + .7 * f + .4 * bl, .1, 1.5) * .34 * (1 - c.town))[..., None])
    return dict(land=Y, own=own, light=l2 * .3)


def water(c, C):
    """湖不是本国的：近黑的中性灰。只有紧挨首都的一段竖着拖几笔洋红和青"""
    k, mx, my = c.k, c.mx, c.my; s1, s2 = c.haze(.030, 9, 5, .16, 3.0), c.haze(.075, 19, 4, .22, 3.2); S = mix(c.full('#13171a'), hexc('#2c3236'), np.clip(np.exp(np.clip(c.d, -60, 0) / (5 * c.S)) * .55 + .16 + s2 * .10 + s1 * .08, 0, 1)); moon = np.exp(-((mx - np.interp(my, [240, 262, 300, 314], [615, 607, 592, 588])) / 2.4) ** 2) * ramp(s2 + s1 * .6, -.1, 1.3); S = S + (np.clip(ramp(s1, .5, 1.7) * .05 + moon * .17, 0, 1))[..., None] * np.array([.94, 1.0, 1.03], np.float32)          # 月亮在水上只留一道灰的反光
    e = mx - np.interp(my, [264, 272, 280, 288, 292], [598, 589.5, 590, 589, 586.5]); seg = np.exp(-(np.maximum(e, 0) / 6.0) ** 1.7) * ramp(my, 266, 272.5) * (1 - ramp(my, 283 - e * .4, 292 - e * .5)); col = c.haze(.050, 33, 3, 1.6, .10); cut = c.haze(.050, 35, 4, .35, 3.4); m = np.clip(ramp(col, -.05, .85) * ramp(cut + (e < 2.2) * .35, -.15, .85), 0, 1) * seg; cyan = ramp(c.haze(.040, 37, 3, 1.6, .08), .30, .55); S = screen(S, (hexc(MAG) * (1 - cyan)[..., None] + hexc(CYAN) * .9 * cyan[..., None]) * (m * .66)[..., None]); S = screen(S, hexc(MAG) * (seg * .13)[..., None])
    sm = G(c.sea * 1., .7 * k); C = mix(C, S, sm); wat = np.clip(c.riv, 0, 1) * (1 - sm) * (1 - G(c.town * 1., .5 * k)); C = mix(C, mix(c.full('#26292b'), hexc('#4a4e50'), np.clip(.25 + .25 * s1 + .2 * s2, 0, 1)), wat * .96); return C, wat


def city(c, B):
    """暗部提一档，墙上的竖条和侧壁才看得见；月光的绿退掉一点，灯的颜色不动"""
    em = np.clip(G(c.D['Emission'][..., :3].max(-1), .6 * c.k) * 3, 0, 1); lift = np.where(c.is_city('dzwonek'), .84, np.where(c.is_city('kawalerielki'), .93, .93)); B = np.clip(B, 0, 1); q = B ** lift[..., None].astype(np.float32); g = lum(q)[..., None]; q = q + (g * np.array([.97, 1.0, 1.0], np.float32) - q) * (.30 * c.is_city('dzwonek') + .22 * c.is_city('kawalerielki') + .3 * c.is_city('factory'))[..., None]; return mix(q, B, em)


def air(c, C):
    """邻国压到夜里；远处淡一层；没有雾"""
    k = c.k; o = np.clip(np.maximum(c.own_paint, G(c.town * 1., k)), 0, 1); g = lum(C)[..., None]; E = (g + (C - g) * .35) * .86 * np.array([.945, .975, 1.055], np.float32) + np.array([.026, .030, .035], np.float32); C = g + (C - g) * 1.17; C = C * o[..., None] + E * (1 - o)[..., None] * (1 - c.sea)[..., None] + C * ((1 - o) * c.sea)[..., None]
    me = c.is_city('kawalerielki'); em = np.clip(c.D['Emission'][..., :3], 0, 1.2) * me[..., None]; b = np.dstack([G(em[..., i], 15 * k) * .75 + G(em[..., i], 38 * k) * .85 for i in range(3)]); near = np.clip(G(me * 1., 5 * k), 0, 1); C = screen(C, b * (near * np.where(me, .74, .55) * (1 - .55 * c.up * me))[..., None])          # 街沟里漏上来的光：城里一层，城边薄一层；楼顶少给，保持黑
    return C, np.zeros((c.h, c.w), np.float32)


def after(c, C):
    """厚涂之后补细处：林子和坡脊被大笔抹掉的明暗补回来一点；再一根根画顺风倒的长草，浪尖和首都光晕里最密。只画在看得见的草地上"""
    k, r = c.k, np.random.default_rng(8); fine = (c.l - G(c.l, 2.6 * k)) * c.own * c.land * (.55 + .75 * c.wood); C = np.clip(C + (fine * .62)[..., None] * (C + .05) / (lum(C)[..., None] + .08), 0, 1)
    x0, y0, x1, y1 = c.L['foot']; W = c.W; res, X0, Y0 = (float(W[q]) for q in ('res', 'X0', 'Y0')); n = int(230000 * k ** 1.25); x, y = r.uniform(max(x0, 490), min(x1, 636), n), r.uniform(206, 316, n)
    at = lambda a: W[a][np.clip(((y - Y0) / res).astype(int), 0, W['H'].shape[0] - 1), np.clip(((x - X0) / res).astype(int), 0, W['H'].shape[1] - 1)]; ok = at('own') > .6
    for q in ('wood', 'field', 'rut'): ok &= at(q) < .3
    px = lambda q, z=0.: np.concatenate([c.px(q[i:i + 30000], z) for i in range(0, len(q), 30000)])          # remap 一次最多三万多个点
    if not ok.any(): return C.astype(np.float32)          # 推近到画面里没有草地了
    x, y = x[ok], y[ok]; p = px(np.stack([x, y], -1)); ix, iy = np.round(p[:, 0]).astype(int), np.round(p[:, 1]).astype(int); ok = (ix > 3) & (ix < c.w - 4) & (iy > 3) & (iy < c.h - 4); x, y, ix, iy = x[ok], y[ok], ix[ok], iy[ok]
    crest, patch = at('crest'), c.patch[iy, ix]; see = (np.hypot(c.mx[iy, ix] - x, c.my[iy, ix] - y) < .5) & ~c.town[iy, ix]; b = lum(C)[iy, ix]; see &= r.random(len(x)) < np.clip(.10 + crest * .9 + c.hero_fall[iy, ix] * .5 + b * 1.1 * patch + (y - 262) / 160 * patch, .04, 1)
    x, y, crest, b = (q[see] for q in (x, y, crest, b));
    m = len(x)
    if not m: return C.astype(np.float32)
    a = WIND + r.normal(0, .13, m) + .25 * np.sin(x * .21 + y * .13); L_ = r.gamma(3.2, .22, m).clip(.22, 1.7) * (1 + .35 * crest); bend = r.normal(.05, .16, m)
    P = [px(np.stack([x + np.cos(a + bend * t) * L_ * t, y + np.sin(a + bend * t) * L_ * t], -1), .03) for t in (0, .33, .66, 1)]; P = np.round(np.stack(P, 1) * 16).astype(np.int32); up = r.random(m) < .52 + .4 * crest; q = G(C, 1.6 * k)
    for hi in (True, False):          # 先亮后暗；每类再分粗细深浅五档，根比梢粗
        s = np.nonzero(up == hi)[0]
        for j, (wd, op) in enumerate(((.5, .20), (.5, .32), (.62, .30), (.62, .44), (.95, .40))):
            M = np.zeros((c.h, c.w), np.uint8); t = s[j::5]; cv2.polylines(M, list(P[t]), False, 170, max(1, round(k * wd)), cv2.LINE_AA, 4); cv2.polylines(M, list(P[t][:, :3]), False, 255, max(1, round(k * wd * 1.25)), cv2.LINE_AA, 4); M = (M.astype(np.float32) / 255 * op * (1 - c.town))[..., None]
            C = C + (np.clip(q * 1.72 + np.array([.016, .021, .007], np.float32), 0, 1) - C) * M if hi else C * (1 - M * .55)
    return C.astype(np.float32)

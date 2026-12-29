"""罗德岛近景的颜色：天亮前的荒地是一整片夜航蓝，船自己亮着黄灯和橙灯，船尾拖一条尘。色值照 docs/near-art/rhodes.md 第 2、3、6 节。
没有国土，所以整片地都上本国色；伊比利亚、雷姆必拓露出来的几块格子只压成灰蓝。"""
import numpy as np, cv2
from overlay import grad, hexc, mix
from thick import ramp, G, srgb, lum
from compose import screen


def ship(c):
    """每个像素在船身坐标里的位置（X 船头 -1、船尾 +1；Y 负是左舷；1 = 船的半径）"""
    q = c.L['cities']['ship']; a = np.radians(q.get('rot', 0)); dx, dy = (c.mx - q['at'][0]) / q['r'], -(c.my - q['at'][1]) / q['r']; return dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)


def at_ship(c, X, Y):
    """船身坐标 → 地图坐标"""
    q = c.L['cities']['ship']; a = np.radians(q.get('rot', 0)); X, Y = np.asarray(X, float), np.asarray(Y, float); return np.stack([q['at'][0] + (X * np.cos(a) - Y * np.sin(a)) * q['r'], q['at'][1] - (X * np.sin(a) + Y * np.cos(a)) * q['r']], -1)


def colour(c):
    """地。冷光只认蓝色那一路（灯几乎没有蓝），橙光单独留着，等下再叠上去，不会被夜航蓝吃掉"""
    k = c.k; X, Y = c.sx, c.sy = ship(c); R, B = c.raw[..., 0], c.raw[..., 2]; cold = srgb(B * 3.6 / (1 + B * 2.0)); c.warm = np.clip(R - B * .72, 0, 4) * c.land
    trail, stone, sand = c.at('trail'), c.at('stone'), c.at('sand'); tile = c.at('pl'); mt = c.mt; far = 1 - ramp(c.my, 505, 560)
    big = c.noise(.014, 5, 4, .7, 1.6); l = np.clip(cold * (.80 + .20 * ramp(big, -.9, 1.)), 0, 1); l = l * (1 - .30 * trail) * (1 - .16 * far)
    # 沙：影子是夜航蓝，不用灰；亮处只在垄顶
    cr = np.clip(c.at('crest') * sand / .6, 0, 1); ld = c.land * 1.; sm = G(l * ld, 2.6 * k) / np.maximum(G(ld, 2.6 * k), .05); ls = l + (sm - l) * np.clip(sand * 1.3, 0, 1)          # 沙面抹平，只留坡；别把船的亮度抹进来
    l1 = np.clip((ls - .24) * 1.02 + .20 + cr * ramp(ls, .32, .54) * .26, 0, 1)
    ny = G(c.D['Normal'][..., 1] * ld, 1.6 * k) / np.maximum(G(ld, 1.6 * k), .05); dim = 1 - ramp(ls, .34, .50); l1 = np.clip(l1 + dim * (np.clip(ny, -.25, .25) * .55 + .035 + .05 * cr), 0, 1)          # 船影里天光均匀，沙会平成一块，像水：按坡朝不朝北补一点明暗
    Y1 = grad(l1, [(0, '#070b18'), (.15, '#0d152f'), (.28, '#172241'), (.38, '#282e46'), (.49, '#443f48'), (.60, '#645a50'), (.71, '#94866f'), (.84, '#beb298'), (1, '#e8decb')])          # 干沙：影子是夜航蓝，亮处偏灰褐，和水、和雪分开（照 desert03_n）
    # 山和乱石：再暗一档；受光面走黑褐、灰，和碎岩一家；蓝底白棱会像浪
    Y2 = grad(np.clip(l * 1.06, 0, 1), [(0, '#050918'), (.20, '#0a102b'), (.34, '#161b33'), (.46, '#2b2b39'), (.60, '#514b4a'), (.78, '#898780'), (1, '#c0c4c4')]); C = mix(Y1, Y2, np.clip(ramp(G(mt, 2 * k), .04, .30) + c.gully * .3, 0, 1))
    # 船边的碎岩：黑褐色
    nx, nz = c.D['Normal'][..., 0], c.D['Normal'][..., 2]; face = np.clip(l * 1.02 - .02 + .15 * ramp(nx, -.75, .75) * (nz < .88) + .10 * ramp(nz, .55, .95), 0, 1)          # 每个切面按朝向分深浅，不然影子里糊成一团
    C = mix(C, grad(face, [(0, '#05060a'), (.24, '#0c0d12'), (.36, '#1d1b1b'), (.48, '#383330'), (.62, '#625a52'), (.76, '#97938c'), (.90, '#c0c3c2'), (1, '#dadcda')]), stone * .85)
    s = c.noise(.24, 61, 4, .35, 2.4); C = C * (1 + (s * .05 * sand * ramp(l, .15, .5))[..., None])          # 沙面上顺风的细道
    C = mix(C, C * hexc('#8c96a6') * 1.15, np.clip(tile * .9, 0, 1)); own = np.clip(1 - .55 * ramp(tile, .3, .8), 0, 1); c.keep = own          # 邻国的格子只留一层灰蓝
    c.base = C; c.lig = l; c.l1 = l1; return dict(land=C, own=own, light=l * .5)


def water(c, C):
    """没有水。共用脚本会按一个大圆把主城脚下压黑，船不是圆的，那一圈盖掉重来：贴着船身压暗，再把灯照到沙上的橙光叠回去"""
    k = c.k; X, Y = c.sx, c.sy; C = mix(c.grey, c.base, c.keep); d = np.hypot(np.maximum(np.abs(X) - .98, 0), np.maximum(np.abs(Y + .02) - .47, 0)); C = mix(C, hexc('#070d1b'), np.exp(-(d / .20) ** 1.5) * .72 * c.land)
    w = c.warm; q = np.clip(srgb(w * 1.42 / (1 + w * 1.0)), 0, 1); q = q * (.80 + .20 * ramp(c.noise(.10, 63, 4, .6, 1.6), -.8, .8)); amber = grad(q, [(0, '#000000'), (.18, '#24110a'), (.42, '#6b3210'), (.66, '#b25f1d'), (.86, '#e0922f'), (1, '#ffc472')])
    return screen(C, amber * ramp(q, .02, .20)[..., None]), (c.at('stone') * c.land * .9).astype(np.float32)          # 借“水”那一层交出碎岩的范围：厚涂会给它单独分块、多留一点棱角


def city(c, B):
    """船：朝天的面留住天光的灰蓝，影子里再沉一点；黄漆提鲜"""
    dc = srgb(np.maximum(c.D['Diffuse Color'], 0)); yel = np.clip((dc[..., 0] - dc[..., 2]) * 2.2 - .45, 0, 1) * (dc[..., 1] > dc[..., 0] * .62); l0 = lum(B); sh = (1 - ramp(l0, .05, .36))[..., None]; cool = np.clip((B[..., 2] - B[..., 0]) / (B[..., 2] + .02) * 1.6, 0, 1)[..., None]; g = hexc('#4a535c'); grey = l0[..., None] * g / lum(g)
    B = mix(B, grey, cool * (.42 + .34 * sh)); B = B * (1 + .42 * sh) + sh * hexc('#0a0e14') * .5          # 影子里的船身是带一点冷的灰（卡里 #4a535c），不是蓝漆；橙光照到的地方不动
    l = lum(B)[..., None]; B = np.where(yel[..., None] > 0, l + (B - l) * (1 + .22 * yel[..., None]), B); return B * (1 + .10 * yel[..., None]) * (1 - np.clip((B[..., 0] - B[..., 2]) / (B[..., 0] + .03) * 1.5, 0, 1)[..., None] * np.array([0, .02, .34], np.float32) * (1 - ramp(l0, .5, .8))[..., None])          # 橙光照到的墙别发粉


def puffs(c, P, seed, up=.55):
    """一团团的尘。P 每行：船身坐标 X、Y，离地高（船的半径为 1），半径（同上），浓度，热度（1 橙、0 冷）。从远到近一团压一团，返回颜色和浓度"""
    r = np.random.default_rng(seed); k, h, w = c.k, c.h, c.w; A = np.zeros((h, w), np.float32); D = np.zeros((h, w, 3), np.float32); q = c.L['cities']['ship']['r']; xy = at_ship(c, P[:, 0], P[:, 1]); s0 = c.px(xy, P[:, 2] * q + 0.); s1 = c.px(xy + [1, 0], P[:, 2] * q); sc = np.hypot(*(s1 - s0).T) * q; n1 = c.haze(.013, seed, 5, .7, 1.5); n2 = c.haze(.045, seed + 1, 4, .7, 1.6); top, mid, low, cold = hexc('#bf9e7d'), hexc('#7a5a44'), hexc('#8a4417'), hexc('#1a2440')
    for i in np.argsort(-xy[:, 1] * -1.):
        x, y = s0[i]; R = P[i, 3] * sc[i]; x0, x1, y0, y1 = int(max(x - 2 * R, 0)), int(min(x + 2 * R, w)), int(max(y - 1.7 * R, 0)), int(min(y + 1.7 * R, h))
        if x1 <= x0 or y1 <= y0: continue
        s = np.s_[y0:y1, x0:x1]; u0, v0 = c.xx[s] - x, c.yy[s] - y; u, v = (u0 * .94 - v0 * .34) / (R * 1.55), (u0 * .34 + v0 * .94) / (R * .74); rr = np.hypot(u, v) + n1[s] * .20 + n2[s] * .10; a = (1 - ramp(rr, .25, 1.12)) * P[i, 4]; lit = np.clip(.5 - v * up - n1[s] * .22 - n2[s] * .14 + u * .10, 0, 1)
        hot = P[i, 5]; col = mix(mix(np.broadcast_to(mix(mid * .55, low, np.float32(hot)), a.shape + (3,)), mid, ramp(lit, .10, .50)), top, ramp(lit, .55, 1.0)); col = mix(col, cold, np.full(a.shape, np.clip(1 - P[i, 4] * 1.25, 0, .75), np.float32)); D[s] = D[s] * (1 - a[..., None]) + col * a[..., None]; A[s] = A[s] * (1 - a) + a
    return D, A


def air(c, C):
    """尘：从船尾贴地往东北拖，近处厚、底下橙、顶上浅褐，越远越散，化进夜色；左舷履带边再贴一层薄的。北边头像那一带罩一层薄的夜色，沙垄别和人、线抢"""
    k = c.k; X, Y = c.sx, c.sy; r = np.random.default_rng(7); P = []
    for i in range(90):
        t = ((i + r.random()) / 90) ** 1.1; R = .055 + .12 * t + r.random() * .05; P.append((.98 + t * 1.45, .02 + r.normal() * (.15 + .10 * t), R * (.10 + r.random() * .45), R, (.80 * (1 - t) ** .9 + .05) * r.uniform(.5, 1.), max(0, 1 - t * 1.9) * r.uniform(.5, 1)))
    D, A = puffs(c, np.array(P), 41); out = 1 - G(c.town * 1., 1.2 * k); A = A * out; D = D * out[..., None]; C = C * (1 - A[..., None]) + D
    # 履带边的浮尘：被橙光照着
    f = c.noise(.055, 44, 5, .7, 1.4); near = np.exp(-(np.maximum(-.50 - Y, 0) / .16) ** 1.4) * ramp(-Y, .40, .50) * ramp(X, -1.05, -.45) * (1 - ramp(X, .80, 1.25)); th = np.clip(near * ramp(f, -.6, .9) * .42, 0, .5) * c.land; glow = np.clip(srgb(c.warm * .8), 0, 1); C = mix(C, mix(np.broadcast_to(hexc('#2a2530'), C.shape), hexc('#b25f1d'), np.clip(glow * 1.3, 0, 1)), th)
    veil = np.clip(ramp(-c.my, -556, -508) * .44, 0, .44) * (1 - c.town); C = mix(C, hexc('#1f2942'), veil * (.7 + .3 * ramp(c.haze(.006, 45, 4, .5, 2.2), -.6, .8)))
    c.dust = A; flat = (c.at('sand') > .18) & c.land; N = c.D['Normal'].copy(); N[flat] = (0, 0, 1); c.D = {**c.D, 'Normal': N}          # 沙上一律横着下笔；照坡度下笔会把垄背戳成一排竖刺
    return C, np.clip(np.maximum(A, th), 0, 1)


def after(c, C):
    """厚涂以后补一点飞起来的沙粒，只在尘的边上"""
    k = c.k; rip = np.sin((c.my * .97 + c.mx * .22 + c.noise(.05, 66, 4) * 1.6) * 6.283 / .78); sd = c.at('sand') / .6 * c.land * (1 - G(c.town * 1., 3 * k)) * (1 - c.at('stone')) * (1 - np.clip(c.dust * 1.6, 0, 1)); C = C * (1 + (rip * .10 * sd * (.55 + .45 * ramp(c.l1, .26, .46)) * ramp(c.noise(.035, 67, 3), -.9, .5))[..., None])          # 沙纹：夜里很浅，只在受光的坡上
    r = np.random.default_rng(9); h, w = C.shape[:2]; e = G(c.dust, 10 * k); m = np.zeros((h, w), np.float32); n = 420; x, y = r.uniform(.7 * w, w, n), r.uniform(.15 * h, .62 * h, n); a = e[y.astype(int), x.astype(int)]; keep = (a > .04) & (a < .55) & (r.random(n) < .5)
    for i in np.nonzero(keep)[0]: cv2.circle(m, (int(x[i] * 16), int(y[i] * 16)), int(r.uniform(.5, 1.2) * k * 16), float(r.uniform(.15, .5)), -1, cv2.LINE_AA, 4)
    return mix(C, hexc('#bf9e7d'), np.clip(G(m, .7 * k) * 1.5, 0, .6) * (1 - c.town))

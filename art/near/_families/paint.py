"""叙拉古的颜色：黑密林、湿红瓦、雨青的湖和水光、西南的荒草黄、一座放晴的白城。色值照 docs/near-art/siracusa.md 第 2、3、6 节"""
import numpy as np, cv2
from overlay import grad, hexc, mix, fbm
from thick import ramp, G, lum, srgb
from compose import screen
FOREST = [(0, '#071011'), (.11, '#0c1b19'), (.25, '#15271c'), (.40, '#223b28'), (.56, '#37543c'), (.74, '#47727a'), (.91, '#5a92aa'), (1, '#78a7ba')]
MEADOW = [(0, '#0d1411'), (.25, '#1a2319'), (.5, '#2e3823'), (.75, '#525a3a'), (1, '#8d9c8a')]
WASTE = [(0, '#19130c'), (.24, '#3b2c18'), (.50, '#6d532c'), (.74, '#977840'), (.90, '#bb9d65'), (1, '#dac897')]
TILE = [(0, '#1a0d09'), (.11, '#37180e'), (.24, '#562816'), (.42, '#6f3824'), (.58, '#844832'), (.75, '#976551'), (.90, '#9d9a96'), (1, '#c0d2d7')]
RAIN = '#5d879e'


def rainy(c):
    """哪里在下雨：1 是雨里，0 是晴。新沃尔西尼和西南荒原没有雨，从东往西变稀"""
    q = c.L['cities']['nuova']; x, y = q['at']; n = c.noise(.05, 11, 4); dry = 1 - ramp(np.hypot(c.mx - x, c.my - y) / q['r'] + n * .10, 1.15, 1.75); west = ramp(753 - c.mx + n * 2.2, -1, 6) * ramp(c.my + n, 383, 389); return np.clip(1 - np.maximum(dry, west), 0, 1)


def colour(c):
    k = c.k; wood, waste, rock, clear, crown, out = (c.at(q) for q in ('wood', 'waste', 'rock', 'clear', 'crown', 'out')); c.wood, c.waste = wood, waste; c.rain = rain = rainy(c); n0, n1, n2 = c.noise(.016, 5), c.noise(.07, 12, 4), c.noise(.24, 13, 4)
    form = ramp(c.at('form'), .04, .62); ridge = ramp(c.at('ridge'), -.30, .42); shape = .62 * form + .38 * ridge; l = c.l; soft = G(l, 4 * k); l2 = np.clip((soft + (l - soft) * 1.12) * (.86 + .18 * ramp(n0, -.9, 1)) - np.clip(c.gully, 0, 1) * .05, 0, 1); lf = np.clip((l2 * (.42 + .95 * shape) + (shape - .45) * .16) * (1 - .14 * ramp(c.my, 384, 396)), 0, 1)          # 山头朝光的一面提起来，背光的沉下去，才看得出一层压一层
    F = grad(np.clip(lf + crown * .02, 0, 1), FOREST); F = F * (.98 + n1 * .08)[..., None]; F = mix(F, F * hexc('#8f9a4f') * 1.9, np.clip(ramp(n1, .5, 1.3) * .35, 0, 1))          # 偶尔一团偏黄的树
    M = grad(l2, MEADOW); W = grad(np.clip(l2 * 1.02 + n2 * .05, 0, 1), WASTE); W = mix(W, W * hexc('#8a8f5a') * 1.6, ramp(n1, .1, 1.1) * .45); W = mix(W, grad(l2, [(0, '#1b1a19'), (.4, '#4c453e'), (.75, '#8b8074'), (1, '#cfc5b4')]), rock * .7)
    M = M * .74; Y = mix(M, W, waste); Y = mix(Y, F, ramp(wood, .15, .6)); Y = mix(Y, grad(l2, [(0, '#1c1a12'), (.4, '#4b4128'), (.75, '#8a7a4c'), (1, '#c3b98d')]), clear * .75 * (1 - wood))
    # 雨青：山沟和朝光的树冠蒙一层，黑林才不是死黑
    veil = np.clip(ramp(l2, .42, .95) * .30 + ramp(c.up, .55, .95) * ramp(n1 + n0 * .5, -.3, 1.2) * .13, 0, .5) * rain * (1 - waste) * (.3 + .7 * wood); Y = screen(Y, veil[..., None] * hexc('#4d86a4') * .62)
    # 荒原上两条旧车辙：宽、淡、断断续续
    for pts, s in (([(733, 394.6), (737, 396.4), (741, 397.7), (745, 397.9)], 3), ([(744, 398.6), (746.8, 400.2), (748.6, 402.6), (749.4, 405)], 4)): r = np.minimum(np.abs(c.path(pts) - .26), 9); Y = Y * (1 - np.exp(-(r / .13) ** 2) * waste * .34 * ramp(c.noise(.20, 20 + s, 3), -.1, .8))[..., None]
    fd, rw = c.at('field'), c.at('row'); Y = mix(Y, mix(grad(l2, [(0, '#17160e'), (.5, '#46402a'), (1, '#94885c')]), grad(l2, [(0, '#141b10'), (.5, '#3f5228'), (1, '#93a565')]), ramp(rw, -.3, .5)), np.clip(fd, 0, 1) * .85)          # 伐出来的一小块田
    y0 = lum(Y)[..., None]; Y = np.clip(y0 + (Y - y0) * 1.10, 0, 1)          # 林子和荒原提一点鲜
    own = np.clip(np.maximum(c.own, (1 - ramp(out + n1 * 1.1 + n2 * .5, .1, 1.7)) * .96), 0, 1); return dict(land=Y, own=own, light=l2)


def water(c, C):
    k = c.k; h1, h2, h3 = c.haze(.012, 21, 5, .22, 2.6), c.haze(.035, 22, 5, .14, 3.2), c.haze(.09, 23, 4, .2, 3.0); far = 1 - ramp(c.my, 344, 378); mine = 1 - ramp(c.mx, 806, 812)
    d = np.clip(-c.d, 0, 30); S = mix(c.full('#2f4b58'), hexc('#1c303b'), np.clip(ramp(d, .1, 4.5) * .85 + h1 * .16, 0, 1)); S = mix(S, hexc(RAIN), np.clip(far * .42 + ramp(h1 + h2 * .3, -.1, 1.3) * .46, 0, .85)); S = S + (ramp(h2, .5, 1.7) * .14 + ramp(h3 + h1 * .5, .7, 1.9) * .10)[..., None] * hexc('#cfe0e2')
    gl = np.exp(-(np.hypot((c.mx - 763) / 7.5, (c.my - 357) / 8)) ** 2); S = S + (gl * (ramp(h2 + h1 * .4, .0, 1.3) * .30 + ramp(h3, .2, 1.4) * .16))[..., None] * hexc('#dbe8e6')
    grey = mix(c.full('#1d2830'), hexc('#3a4a55'), np.clip(.35 + h2 * .2, 0, 1)); S = mix(grey, S, mine); sm = G(c.sea * 1., .7 * k); C = mix(C, S, sm); bank = np.clip(G(c.sea * 1., 2.0 * k) - c.sea, 0, 1) * c.land; C = C * (1 - bank * .75)[..., None]
    wat = np.clip(c.riv, 0, 1) * (1 - sm) * (1 - G(c.town * 1., .5 * k)); r = mix(c.full('#2c4450'), hexc('#6d93a3'), np.clip(.40 + .30 * h2 + .2 * h3, 0, 1)); return mix(C, r, wat * .96), wat


def city(c, B):
    """瓦：朝镜头的一面是正的瓦红，朝北的一面蒙一层雨青；湿街发青；新城放晴"""
    a = np.clip(c.D['Diffuse Color'], 0, 1); r, g, b = a[..., 0], a[..., 1], a[..., 2]; red = c.town * ramp(r - np.maximum(g, b) * 2.1, .0, .06) * ramp(r, .05, .12) * (1 - (np.clip(c.D['Emission'][..., 0], 0, 1) > .1)); wet = c.town * ramp(b - r * 1.9, .02, .07) * ramp(g - r * 1.2, .0, .05)
    l = lum(B); hero = c.is_city('volsinii') * 1.; mt = c.is_city('montelupe') * 1.; T = grad(np.clip(l * (.98 + .20 * hero - .10 * mt), 0, 1), TILE); n1, n2 = c.noise(2.6, 31, 3), c.noise(1.1, 38, 3); T = T * (1 + n1 * .13)[..., None]; T = mix(T, lum(T)[..., None] * hexc('#6b5049') / lum(hexc('#6b5049')), ramp(n2 + n1 * .5, .55, 1.4) * .55); T = mix(T, T * hexc('#e8c9a0') * 1.12, ramp(-n2 + n1 * .4, .7, 1.5) * .5)          # 瓦色一片一片地不匀：有的发灰褐，有的偏赭
    # 瓦：近处一垄垄顺着坡往下，一排压一排，每片深浅不一；一片瓦在画面上不到几个像素时不画，远的几档和近景才接得上
    N = c.D['Normal']; sx, sy = N[..., 0], N[..., 1]; sl = np.maximum(np.hypot(sx, sy), 1e-3); ppu = c.w / (2 * c.L['camera']['dist'] * np.tan(np.radians(c.L['camera'].get('fov', 46.5)) / 2)); wide, long_ = .044, .062; seen = ramp(wide * ppu, 5, 15) * ramp(sl, .12, .3)
    a, d = (-c.mx * sy + c.my * sx) / sl / wide, (c.mx * sx + c.my * sy) / sl / long_; ia, id_ = np.floor(a), np.floor(d); fa, fd = a - ia, d - id_; own = np.modf(np.abs(np.sin(ia * 12.9898 + id_ * 78.233) * 43758.5453))[0]
    barrel = np.sin(fa * np.pi); course = ramp(fd, .72, 1); tile = 1 + ((barrel - .64) * .46 - course * .34 + (own - .5) * .30) * seen; T = T * np.clip(tile, .3, 1.5)[..., None]; T = T + (np.clip(barrel, 0, 1) ** 10 * (1 - course) * ramp(l, .35, .8) * seen * .10)[..., None] * hexc('#cfe0e2')          # 雨水顺着瓦背流，瓦脊上一线亮
    plain = c.town * (1 - red) * (1 - wet); st = c.noise(5.5, 51, 4) * .05 + c.noise(1.3, 52, 3) * .04; B = B * (1 + st * plain * ramp(ppu, 90, 320))[..., None]          # 墙面的雨渍
    B = mix(B, T, red * .94); olive = c.town * (np.abs(r - g) < .022) * (b < g * .72) * (r > .08) * (r < .135); B = B * mix(np.ones(B.shape), np.array([1.16, .97, .86]), olive); c.wetst = wet
    gl = ramp(c.noise(1.5, 36, 3) + c.noise(.5, 37, 3) * .7, -.15, 1.1) * ramp(l, .10, .55)
    # 推进副本：越推近，湿地上的反光和明暗越淡，最后只剩一种暗青石地
    near = np.clip(1.9 * c.L['camera']['dist'] / 95, 0, 1) ** 2.4; tone = l * .50 * near + .27 * (1 - near) + (gl - .5) * .03 * (1 - near)
    # 石板缝：只在最近一档看得见，照 Avg_bg_33_g2 的湿石路，横缝长竖缝错开
    q = c.L['cities']['volsinii']['at']; U, V = (c.mx - q[0]) * np.cos(.05) + (c.my - q[1]) * np.sin(.05), (c.my - q[1]) * np.cos(.05) - (c.mx - q[0]) * np.sin(.05); row = np.floor(V / .085); line = lambda t, w: np.exp(-((t - np.round(t)) / w) ** 2)
    seam = np.clip(line(V / .085, .035) + line(U / .19 + row * .37 + np.sin(row * 7.1) * .2, .017), 0, 1) * ramp(1 - near, .985, 1); slab = np.sin(np.floor(U / .19 + row * .37 + np.sin(row * 7.1) * .2) * 12.9 + row * 78.2) * ramp(1 - near, .985, 1); tone = tone - seam * .075 + slab * .020
    B = mix(B, grad(np.clip(tone + gl * .62 * near, 0, 1), [(0, '#0e1418'), (.30, '#1c2c34'), (.52, '#3a5a69'), (.75, '#6f97a8'), (1, '#d3e2e2')]), wet * (.85 + .15 * (1 - near))); return B


def air(c, C):
    k, u, v = c.k, c.u, c.v; rain = c.rain; f1, f2 = c.noise(.024, 31, 5, .8, 1.7), c.haze(.008, 32, 5, .5, 2.4); land = (c.idx != 2) * 1.
    zb = G(c.z * c.land, 26 * k) / np.maximum(G(c.land * 1., 26 * k), .05); hollow = ramp(zb - G(c.z, 5 * k), .0, .42); fg = np.maximum(c.wood, .3 * c.own) * hollow * ramp(f1 + f2 * .5, -.7, .9) * .62 * ramp(c.mx, 752, 764) * (1 - c.waste); fg = fg * (1 - G(c.town * 1., 3 * k)); fg = G(np.clip(fg, 0, .42), 7 * k) * (1 - G(c.town * 1., 1.5 * k)); C = mix(C, hexc('#86a3ae') * (.80 + .20 * ramp(f2, -1, 1))[..., None], fg)
    ow = G(c.own_paint, 1.2 * k); gy = np.gradient(ow, axis=0); up = ramp(gy, .004 / k, .05 / k); line = np.exp(-((ow - .5) / .24) ** 2) * up * (1 - G(c.sea * 1., 2 * k)) * (1 - G(c.town * 1., 1.5 * k)) * ramp(c.noise(.09, 35, 4), -1.1, .2); C = screen(C, (G(line, 3 * k) * .35 + line * .30)[..., None] * hexc('#7fa6b4'))          # 林缘朝光的细亮边，跟着林子的毛边走
    off = (1 - np.clip(G(np.maximum(c.own_paint, c.sea * 1.), 14 * k), 0, 1))[..., None]; C = C * (1 - off * (1 - hexc('#bccfcf') * 1.0))          # 国界外再沉一点
    band = np.clip(.55 + .45 * fbm(c.xx / k + c.yy / k * .17, c.yy / k * .03, .011, 33, 4), 0, 1.2); top = (1 - ramp(v, -.02, .30)) * band; C = mix(C, hexc('#6d8f9f'), np.clip(top * .46, 0, .55) * np.where(c.mx > 812, .5, 1)); 
    # 云缝里漏下来的天光：北边斜着几道，照亮湖心；老城北半边一片雾光，照 Avg_33_i14.png
    ray = np.exp(-((u - .565 + v * .16) / .15) ** 2) * (1 - ramp(v, .04, .56)) * (.55 + .55 * fbm(c.xx / k + c.yy / k * .42, c.yy / k * .05, .0085, 44, 3)); C = screen(C, np.clip(ray * .34, 0, .5)[..., None] * hexc('#b7cdd0'))
    q = c.L['cities']['volsinii']; mist = c.spot(q['at'][0] - 1, q['at'][1] - 5.5, 8.5, 4.6) * (.75 + .25 * f2); C = screen(C, np.clip(mist * .13, 0, .3)[..., None] * hexc('#a9c3ca'))
    return C, np.clip(fg + top * .2, 0, .6)


def after(c, C):
    """雨线：细、断、长短不齐，上端往右偏十度；只落在暗处。湖面布满小圈"""
    k, w, h = c.k, c.w, c.h; r = np.random.default_rng(7); m = np.zeros((h, w), np.float32); n = 2300; xs, ys = r.uniform(0, w, n), r.uniform(-20 * k, h, n); L = r.uniform(6, 26, n) * k; A = r.uniform(.2, 1, n) ** 1.4; th = max(1, round(.6 * k)); P8 = lambda x, y: (int(round(x * 16)), int(round(y * 16)))
    for x, y, q, a in zip(xs, ys, L, A):
        if not (0 <= int(x) < w and c.rain[min(max(int(y), 0), h - 1), int(x)] > .5): continue
        for t0, t1, g in ((0, .25, .45), (.25, .8, 1), (.8, 1, .5)): cv2.line(m, P8(x + (1 - t0) * q * .176, y + t0 * q), P8(x + (1 - t1) * q * .176, y + t1 * q), float(a * g), th, cv2.LINE_AA, 4)
    dark = 1 - ramp(G(lum(C), 3 * k), .30, .58); C = mix(C, hexc('#b9cfd6'), np.clip(m, 0, 1) * dark * c.rain * .26)
    rg = np.zeros((h, w), np.float32); ys, xs = np.nonzero(c.sea & (c.mx < 806)); p = r.choice(len(xs), 340) if len(xs) else [];
    t = np.linspace(0, 2 * np.pi, 48)
    for i in p:
        a = r.uniform(1.6, 5.2) * k * (.7 + .5 * ys[i] / h); f0, span = r.uniform(0, 6.28), r.uniform(.45, 1.); tt = f0 + t * span; q = np.round(np.stack([xs[i] + a * np.cos(tt), ys[i] + a * .46 * np.sin(tt)], -1) * 16).astype(np.int32); cv2.polylines(rg, [q], False, float(r.uniform(.25, .9)), th, cv2.LINE_AA, 4)
    C = mix(C, hexc('#d5e4e6'), np.clip(rg, 0, 1) * c.sea * .22)
    for x, y, d in ((739.0, 396.0, 1), (740.0, 396.4, 1), (738.5, 396.9, 1), (741.6, 397.1, -1)):          # 荒草里三四个很小的狼影：书 5_156 的“狼群”
        q = np.array([(-.30, .02), (-.22, .13), (-.05, .12), (.10, .16), (.17, .25), (.22, .17), (.31, .13), (.22, .08), (.16, .02), (.16, -.12), (.11, -.12), (.09, .01), (-.10, .0), (-.14, -.12), (-.19, -.12), (-.17, .03)]); m = c.px([[x, y]], .1)[0]; sc = np.hypot(*(c.px([[x + .5, y]], .1) - c.px([[x - .5, y]], .1))[0]); p = m + q * [d, -1] * sc * .62; z = np.zeros((h, w), np.float32); cv2.fillPoly(z, [np.round(p * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); C = mix(C, hexc('#1c1710'), z * .82)
    return C

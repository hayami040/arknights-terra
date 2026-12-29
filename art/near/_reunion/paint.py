"""乌萨斯自己的颜色：冻蓝的雪原、湖东岸的苔原、结冰的涅瓦湖、北边黑雾上的极光、西岸的探照灯。颜色照美术卡第 2、3、6 节。"""
import numpy as np, cv2
from scipy import ndimage as N
from overlay import seg_dist, grad, hexc, mix, fbm, plane
from thick import ramp, G, lum, srgb
from compose import screen
from terrain import NEVA
SNOW = [(0, '#0d1826'), (.16, '#16263a'), (.34, '#263f5a'), (.50, '#385a79'), (.66, '#6484ae'), (.80, '#94aed6'), (.92, '#bdd0ee'), (1, '#e9f1ff')]
DUSK = [(0, '#121728'), (.18, '#222a45'), (.38, '#3c4a70'), (.56, '#677398'), (.74, '#93a0c8'), (.90, '#c3cdea'), (1, '#eef0ff')]
STONE = [(0, '#080d13'), (.25, '#10181f'), (.48, '#222d36'), (.70, '#46545f'), (1, '#97a6b4')]
MOSS = [(0, '#090f14'), (.25, '#131c1c'), (.48, '#29331f'), (.70, '#525a30'), (1, '#9ba077')]
PINE = [(0, '#070d13'), (.30, '#0f1b22'), (.55, '#1d3038'), (.78, '#4a6377'), (1, '#a9bdd8')]


def colour(c):
    """雪分迎光和背光两种蓝：迎光偏冷白，背光偏蓝紫；苔原露黑石头和黄绿苔；针叶林近黑"""
    k, own, mx, my = c.k, c.own, c.mx, c.my; c.cloud = ramp(c.noise(.015, 5, 4, 1, 1.3), -.9, 1.); rock, wood, cone, rut, tun, steep = (np.clip(c.at(q), 0, 1.5) for q in ('rock', 'wood', 'cone', 'rut', 'tundra', 'steep'))
    e = c.raw / np.maximum(c.D['Diffuse Color'][..., :3], .03) * .62; il = np.clip(lum(srgb(e * 2.35 / (1 + e * 1.05))), 0, 1)          # 光照本身，不算东西的深浅
    beam = np.exp(-(np.hypot((mx - 640) / 62, (my - 198) / 34)) ** 2); edge = c.spot(596, 256, 24, 20, 4) + c.spot(716, 262, 30, 20, 4) + c.spot(495, 172, 16, 20, 4) * .5
    l2 = np.clip(c.l * (.64 + .20 * c.cloud + .22 * beam) * (1 - .40 * np.clip(edge, 0, 1)) - np.clip(c.gully, 0, 1) * .05 + (c.noise(.9, 13, 3, .5, 1.7) * .018 + c.noise(.20, 14, 4) * .016) * own, 0, 1); c.l2 = l2
    fl = own * (1 - ramp(tun, .05, .3)) * (1 - ramp(wood, .05, .3)) * (1 - ramp(rut, .1, .4)) * ramp(c.up, .90, .97); l2 = l2 + (G(l2, 5 * k) - l2) * fl * .55; crust = ramp(c.noise(.05, 16, 4, 1, 1.5), .05, .55) * fl; l2 = l2 * (1 - .15 * crust); l2 = np.where(l2 > .42, .42 + (l2 - .42) * .86, l2); side = np.clip(ramp(c.noise(.03, 11, 4), -.7, .9) * .75 + (1 - ramp(c.lit, .12, .42)) * .35, 0, 1); Y = mix(grad(l2, SNOW), grad(l2, DUSK), side * .8); Y = mix(Y, Y * hexc('#8fb4d6') * 1.25, crust * .35)          # crust：风刮薄了的硬壳，比新雪暗、偏冰蓝
    dirt = np.clip(rock * 1.1 + tun * ramp(c.noise(.8, 12, 3), .5, 1.1) * .5, 0, 1); moss = mix(grad(np.clip(il * .78, 0, 1), STONE), grad(np.clip(il * .78, 0, 1), MOSS), ramp(c.noise(.16, 15, 4), -.3, .7)); Y = mix(Y, moss, dirt * .94)
    Y = mix(Y, grad(np.clip(il * (.50 + .28 * ramp(cone, .3, 1.)), 0, 1), PINE), np.clip(wood * 1.15, 0, 1)); Y = mix(Y, Y * hexc('#5d7090') * 1.15, np.clip(rut * .8, 0, .7)); Y = mix(Y, Y * hexc('#7c8aa6') * 1.1, steep * .5)
    # 火光：切尔诺伯格南边的诊所和补给点灯最多
    fire = sum(np.exp(-(np.hypot(mx - q['at'][0], my - q['at'][1]) / (q['r'] * .62)) ** 2) + .4 * np.exp(-(np.hypot(mx - q['at'][0], my - q['at'][1]) / (q['r'] * 1.5)) ** 2) for n, q in {**c.L['hamlets'], 'village_诊所': {'at': [708.5, 211.5], 'r': 3.6}}.items() if n.startswith('village')); Y = screen(Y * (1 - .35 * np.clip(fire, 0, 1))[..., None], (fire * .52 * (1 - c.town))[..., None] * hexc('#e08d40'))
    return dict(land=Y, own=np.clip(own * 1.02, 0, 1), light=l2)


def water(c, C):
    """涅瓦湖结了冰：天光、裂纹、西岸映城的金、东岸映极光的绿。别的湖照远景的灰"""
    mx, my, k = c.mx, c.my, c.k; town, land = c.town, c.land
    s1, s2 = c.haze(.030, 9, 5, .16, 3.0), c.haze(.075, 19, 4, .22, 3.2); sm = G(c.sea * 1., .7 * k); S = mix(c.full('#141c26'), hexc('#3a4a5c'), np.clip(np.exp(np.clip(c.d, -60, 0) / (9 * c.S)) * .55 + s2 * .08 + .05, 0, 1)); S = S + np.clip(ramp(s1, .2, 1.5), 0, 1)[..., None] * hexc('#5f7894') * .20; C = mix(C, S, sm)
    wat = np.clip(c.riv, 0, 1) * (1 - sm) * (1 - G(town * 1., .5 * k)); wat = ramp(wat, .25, .75) * (my < 214)
    r = c.path(NEVA); mid = np.interp(my, [q[1] for q in NEVA], [q[0] for q in NEVA]); off = mx - mid; gl = np.clip(.40 + .24 * s1 + .13 * s2 + .16 * np.exp(-(off / 1.5) ** 2), 0, 1); I = grad(gl, [(0, '#0f1d2c'), (.30, '#22405a'), (.52, '#44708f'), (.74, '#8fb4d2'), (.92, '#d2e4f6'), (1, '#f4faff')])
    big, e1 = plates(c, 3.4, 91, 1.15, .8); sml, e2 = plates(c, 1.15, 97, .7, 1.25); c.floe = (big, e1, sml, e2); I = I * (.72 + .46 * big + .14 * sml)[..., None]; snowy = ramp(big + c.noise(.4, 93, 3) * .12, .62, .74); I = mix(I, I * .55 + hexc('#b9cde8') * .42, snowy * .8); I = mix(I, hexc('#12263a'), (1 - ramp(e1, .06, .26)) * .32)          # 裂开的冰，大块上积了薄雪
    gold = ramp(-off, -.6, 2.6) * ramp(my, 164, 176) * (1 - ramp(my, 200, 211)); I = screen(I * (1 - .35 * gold[..., None]), (gold * (.62 + .38 * ramp(s2, -.2, 1.2)))[..., None] * hexc('#e08d40'))
    green = np.clip(ramp(off, -1.4, 1.6) * (1 - ramp(my, 178, 200)) * ramp(my, 148, 164), 0, 1); I = I * (.50 + .50 * ramp(my, 142, 167))[..., None]; I = screen(I * (1 - .30 * green[..., None]), (green * (.42 + .25 * ramp(s1, -.3, 1.)))[..., None] * hexc('#159b7f'))
    red = np.exp(-(np.hypot((mx - 571) / 3., (my - 183) / 5.)) ** 2) * ramp(s2, .2, 1.2); I = screen(I, (red * .5)[..., None] * hexc('#c03a30'))
    far = sm * ramp(c.riv, .2, .8) * ramp(my, 136, 157) * (my < 172); c.far = far; C = mix(C, I, far * .92)          # 国境外那一截湖面低一级，颜色慢慢退成灰，别在国境上切一刀
    C = mix(C, I, wat * .97); C = screen(C, (G(wat, 7 * k) * .16)[..., None] * hexc('#7fa8d0')); bank = np.clip(G(wat, 1.6 * k) - wat, 0, 1) * land; c.r = r; return C * (1 - bank * .8)[..., None], wat


GOLD = [(0, '#1c0f0c'), (.22, '#5e3018'), (.42, '#b5662c'), (.60, '#e89a48'), (.78, '#ffcb80'), (.92, '#ffe9bf'), (1, '#fff6e0')]


def city(c, B):
    """影子里的蓝收一点，别像塑料；教堂的橙改成官方图那种奶金色；泽尔格勒的红巨物压暗一档"""
    l = lum(B)[..., None]; blue = ramp(B[..., 2] - B[..., 0], .04, .30)[..., None]; B = B + (l * np.array([.93, 1., 1.13], np.float32) - B) * blue * .52; warm = ramp(B[..., 0] - B[..., 2], .05, .22)[..., None]; me = c.is_city('junburg')[..., None]
    at, r = c.L['cities']['junburg']['at'], c.L['cities']['junburg']['r']; core = np.clip(np.exp(-(np.hypot((c.mx - at[0] + .05 * r) / (.44 * r), (c.my - at[1] + .12 * r) / (.42 * r))) ** 6), 0, 1)[..., None]; g = grad(np.clip(l[..., 0] * 1.22 + .015, 0, 1), GOLD); B = np.where(me, mix(B, g, (warm * core)[..., 0] * .72), B * (1 - .10 * warm))
    z = c.is_city('zelgrad')[..., None] * warm * (1 - np.clip(c.D['Emission'][..., :1], 0, 1)); return B + (l * np.array([1.12, .97, .95], np.float32) - B) * z * .30


def steam(c, C):
    """圣骏堡冷却塔和细烟囱上的汽，往东飘散。塔口的位置抄自 city_junburg.py"""
    q = c.L['cities']['junburg']; r, (x0, y0) = q['r'], q['at']; W = c.W; res, X0, Y0 = (float(W[a]) for a in ('res', 'X0', 'Y0')); H = W['H']; zz = c.zoom; g = lambda x, y: H[min(max(int((y - Y0) / res), 0), H.shape[0] - 1), min(max(int((x - X0) / res), 0), H.shape[1] - 1)]; seen = X0 < x0 < X0 + H.shape[1] * res and Y0 < y0 < Y0 + H.shape[0] * res; base = float(np.percentile([g(x0 + r * f * np.cos(t), y0 + r * f * np.sin(t)) for t in np.linspace(0, 6.28, 16) for f in (.3, .6, .9)], q.get('sit', 70))); pz = plane(c.D); k = c.k; n = fbm(c.xx / k - (c.v * 1000) * .35, c.yy / k, .030, 61, 5, 1., 1.); n2 = fbm(c.xx / k, c.yy / k, .011, 62, 4, 1., 1.)
    for X, Y, Z, w0, L_, a in ((-.56, .535, .46, 9, 105, .70), (-.315, .585, .40, 8, 90, .58), (.255, .58, .44, 9, 120, .72), (.845, .575, .32, 6, 66, .5), (-.01, .625, .43, 5, 66, .42)) if seen else ():          # 推近以后圣骏堡在画面外，不画它的汽
        p = pz([[x0 + X * r, y0 - Y * r]], base + Z * r)[0]; t = (p[1] - c.yy) / (L_ * k); u = np.clip(t, 0, 1.4); o = (c.xx - p[0] - (u ** 1.35 * 46 + n2 * 9 * u) * k) / ((w0 + 26 * u) * k); d = np.exp(-o ** 2 * 1.1) * ramp(t, -.06, .05) * (1 - ramp(t, .45, 1.25)) * np.clip(.80 + n * .42, .15, 1.2); C = mix(C, mix(np.broadcast_to(hexc('#8fa6c6'), C.shape), hexc('#c9a27a'), np.clip((1 - u * 2.2) * .35, 0, 1)), np.clip(d * a, 0, .7))
    # 切尔诺伯格工厂的烟：薄、灰，往东飘。烟囱口的位置抄自 city_chernobog.py
    q = c.L['cities']['chernobog']; r, (x0, y0) = q['r'], q['at']; base = q.get('base') or float(np.percentile([g(x0 + r * f * np.cos(t), y0 + r * f * np.sin(t)) for t in np.linspace(0, 6.28, 16) for f in (.3, .6, .9)], q.get('sit', 70))); ca, sa = np.cos(-.12), np.sin(-.12)
    for X, Y, Z, w0, L_, a in ((-.771, .227, .475, 2.6, 30, .46), (-.602, .227, .515, 3.0, 38, .52), (-.603, -.151, .375, 2.4, 26, .36)):          # 烟按推近的倍数放大，和近景同一个大小
        L_, w0, k = L_ * zz, w0, c.k; X, Y = X * ca - Y * sa, X * sa + Y * ca; p = pz([[x0 + X * r, y0 - Y * r]], base + Z * r)[0]; t = (p[1] - c.yy) / (L_ * k); k = k * zz; u = np.clip(t, 0, 1.4); o = (c.xx - p[0] - (u ** 1.35 * 24 + n2 * 5 * u) * k) / ((w0 + 9 * u) * k); d = np.exp(-o ** 2 * 1.1) * ramp(t, -.06, .05) * (1 - ramp(t, .4, 1.25)) * np.clip(.80 + n * .42, .15, 1.2); C = mix(C, np.broadcast_to(hexc('#77859b'), C.shape), np.clip(d * a, 0, .6))
    return C


def curtain(c, pts, high, seed, drift):
    """一道极光：pts 是下沿在画面上的走向（占宽、占高），往上拖成竖丝"""
    x, y = c.u, c.v; px = np.array([p[0] for p in pts]); py = np.array([p[1] for p in pts]); t = np.interp(x, px, py) + .010 * np.sin(x * 41 + seed) + .006 * np.sin(x * 97 + seed * 2); up = (t - y) / high; ends = ramp(x, px[0], px[0] + .10) * (1 - ramp(x, px[-1] - .12, px[-1]))
    ray = .55 + .45 * ramp(fbm(c.xx / c.k + (t - y) * 1600 * drift, c.yy / c.k * .02, .055, seed, 4, 1., 1.), -.5, 1.0); fold = .6 + .4 * ramp(fbm(c.xx / c.k, c.yy * 0, .008, seed + 5, 3, 1., 1.), -.6, .9); body = ramp(up, -.10, .10) * np.exp(-np.clip(up, 0, 9) * 1.9); edge = np.exp(-((up - .07) / .10) ** 2)
    return (body * ray * fold * ends).astype(np.float32), (edge * ray * fold * ends).astype(np.float32), up


def air(c, C):
    """北边沉进黑雾，雾上挂几道极光；贴地一层薄雪雾；圣骏堡墙头的探照灯扫过冰面"""
    k, u, v, mx, my, ow = c.k, c.u, c.v, c.mx, c.my, c.own_paint
    night = np.clip((1 - ramp(v, .02, .30)) * .80 * (1 - .8 * ow) * (1 - c.town), 0, 1); C = mix(C, hexc('#0a121d'), night)
    for pts, h, sd, dr, a in (([(.30, .185), (.42, .120), (.55, .150), (.68, .100), (.80, .128)], .20, 3, .10, .85), ([(.44, .235), (.56, .215), (.66, .172), (.78, .205)], .13, 8, -.12, .50), ([(.20, .085), (.34, .050), (.50, .070), (.62, .040)], .10, 13, .08, .45)):
        b, e, up = curtain(c, pts, h, sd, dr); keep = 1 - c.town; q = mix(np.broadcast_to(hexc('#159b7f'), C.shape), hexc('#5a4a9a'), ramp(up, .7, 2.0) * .7); C = screen(C, (b * a * keep)[..., None] * q); C = screen(C, (e * a * .62 * keep)[..., None] * hexc('#6fe6bd'))
    gnd = np.exp(-(((u - .56) / .26) ** 2 + ((v - .27) / .12) ** 2)); C = screen(C, (gnd * .16 * (.4 + c.l) * (1 - c.town))[..., None] * hexc('#159b7f'))          # 极光落在北坡上的一点绿
    f1, f2 = c.noise(.024, 31, 5, .7, 1.8), c.haze(.008, 32, 5, .4, 2.6); low = 1 - ramp(c.z, 5.6 * c.V, 8.6 * c.V); fg = np.clip(ow * low * ramp(f1 + f2 * .5, .1, 1.6) * .34 + np.exp(-(c.r / 9) ** 2) * ramp(f1 + f2, -.2, 1.3) * .16 + ramp(c.mt, .1, .5) * low * ramp(f1, .0, 1.2) * .22, 0, .5); fg = np.where(c.town, fg * np.clip(1 - (c.z - 6) / 5, 0, .5), fg); fg = G(fg, 2 * k) * (1 - c.wat * .75); C = mix(C, mix(np.broadcast_to(hexc('#5d7ba6'), C.shape), hexc('#93a8d2'), ramp(f2, -.4, 1.2) * .6) * (.55 + .45 * c.cloud[..., None]), fg)
    return steam(c, C), fg


def ice(c, C):
    """冰面的裂纹：厚涂会把细线抹掉，所以在它之后画。大块之间的缝宽一点，小缝断断续续，缝边上推起一道亮冰"""
    m = np.maximum(ramp(c.wat, .5, .95), c.far * .8) * (1 - c.town); e1, e2 = c.floe[1], c.floe[3]; br = ramp(c.noise(.16, 94, 3), -.15, .35); wv = .22 + 1.25 * ramp(c.noise(.42, 95, 3), -.7, .8); e1 = e1 / wv + np.abs(c.noise(1.1, 96, 2)) * .03; cr = np.maximum((1 - ramp(e1, .06, .19)) * (.35 + .65 * br), (1 - ramp(e2, .02, .08)) * ramp(c.noise(.13, 99, 2), .25, .7) * .5); lip = np.clip(1 - ramp(np.abs(e1 - .30), .0, .14), 0, 1) * ramp(c.noise(.5, 98, 2), -.1, .6); C = mix(C, hexc('#0b1a29'), np.clip(cr * m * .64, 0, 1)); return screen(C, (lip * m * .30)[..., None] * hexc('#e2eeff'))


def plates(c, size, seed, sx=1., sy=1.):
    """碎冰的块：每个像素属于哪一块（一个 0～1 的随机数）、离块边多远（地图单位）。只在湖那一小片上算"""
    ys, xs = np.nonzero(c.riv > .05)
    if not ys.size: return np.zeros(c.riv.shape), np.ones(c.riv.shape)          # 推近以后画面里没有江，没有冰可画
    y0, y1, x0, x1 = max(ys.min() - 4, 0), ys.max() + 5, max(xs.min() - 4, 0), xs.max() + 5; J = np.random.default_rng(seed).random((3, 256, 256)); X = (c.mx[y0:y1, x0:x1] + c.noise(.25, seed + 1, 2)[y0:y1, x0:x1] * .25) * sx / size; Y = (c.my[y0:y1, x0:x1] + c.noise(.25, seed + 2, 2)[y0:y1, x0:x1] * .25) * sy / size; ix, iy = np.floor(X).astype(int), np.floor(Y).astype(int); P = []
    for a in range(-2, 3):
        for b in range(-2, 3): cx, cy = (ix + a) % 256, (iy + b) % 256; P.append((np.hypot(ix + a + J[0, cy, cx] - X, iy + b + J[1, cy, cx] - Y), J[2, cy, cx]))
    D = np.stack([q[0] for q in P]); I = np.stack([q[1] for q in P]); o = np.argsort(D, 0)[:2]; d1, d2 = np.take_along_axis(D, o, 0); idn = np.zeros((c.h, c.w), np.float32); ed = np.full((c.h, c.w), 9., np.float32); idn[y0:y1, x0:x1] = np.take_along_axis(I, o[:1], 0)[0]; ed[y0:y1, x0:x1] = (d2 - d1) * size * .5; return idn, ed


def after(c, C):
    """探照灯：东墙和南墙头的冷白灯，散成软的光锥落到冰面和对岸，越远越淡。宽而软，不会读成关系线。灯在哪直接从模型的冷白自发光里找"""
    k = c.k; C = ice(c, C); h, w = C.shape[:2]; E = c.D['Emission'][..., :3]; m = c.is_city('junburg') & (E[..., 2] > .3) & (E[..., 2] >= E[..., 0] * .95); lab, n = N.label(N.binary_dilation(m, iterations=round(2 * k))); lamp = sorted(N.center_of_mass(m, lab, range(1, n + 1)), key=lambda q: q[0]); east = [q for q in lamp if q[1] > .236 * w]; aim = [(16, 3.5), (17, -1.5), (14.5, -6), (15, -11), (9, -13), (6, -14)]
    for (y, x), (dx, dy) in zip(east, aim):
        X, Y = c.mx[round(y), round(x)], c.my[round(y), round(x)]; p = np.array([x, y]); q = c.px([[X + dx, Y - dy]], .2)[0]; d = q - p; L_ = np.hypot(*d); t = ((c.xx - p[0]) * d[0] + (c.yy - p[1]) * d[1]) / L_ ** 2; o = np.abs((c.xx - p[0]) * d[1] - (c.yy - p[1]) * d[0]) / L_; wd = (.8 + 15 * np.clip(t, 0, 1.2)) * k; b = np.exp(-(o / wd) ** 2) * ramp(t, -.01, .02) * (1 - ramp(t, .55, 1.10)) * (1 - .62 * np.clip(t, 0, 1)); C = screen(C, (b * .46)[..., None] * hexc('#cfe2ff')); sp = np.exp(-(((c.xx - q[0]) / (20 * k)) ** 2 + ((c.yy - q[1]) / (9 * k)) ** 2)); C = screen(C, (sp * .26)[..., None] * hexc('#dbe9ff'))
        C = screen(C, (np.exp(-((c.xx - x) ** 2 + (c.yy - y) ** 2) / (3.2 * k) ** 2) * .7)[..., None] * hexc('#eef5ff'))
    # 切尔诺伯格外圈的探照灯：短、软，朝城外的雪地扫。灯塔的位置抄自 city_chernobog.py 的 ring()
    q = c.L['cities']['chernobog']; r, (x0, y0) = q['r'], q['at']
    for a, dx, dy in ((3.75, -9, -2.5), (4.42, -7.5, -6), (3.0, -9.5, 2.5)):
        X, Y = x0 + (.965 * np.cos(a) + .01) * r, y0 - (.90 * np.sin(a) + .03) * r; p = c.px([[X, Y]], .095 * r)[0]; e = c.px([[X + dx, Y - dy]], .2)[0]; d = e - p; L_ = np.hypot(*d); t = ((c.xx - p[0]) * d[0] + (c.yy - p[1]) * d[1]) / L_ ** 2; o = np.abs((c.xx - p[0]) * d[1] - (c.yy - p[1]) * d[0]) / L_; k = c.k * c.zoom; wd = (.6 + 9 * np.clip(t, 0, 1.2)) * k
        C = screen(C, (np.exp(-(o / wd) ** 2) * ramp(t, -.01, .02) * (1 - ramp(t, .5, 1.1)) * (1 - .6 * np.clip(t, 0, 1)) * .34)[..., None] * hexc('#cfe2ff')); C = screen(C, (np.exp(-(((c.xx - e[0]) / (12 * k)) ** 2 + ((c.yy - e[1]) / (5.5 * k)) ** 2)) * .20)[..., None] * hexc('#dbe9ff')); C = screen(C, (np.exp(-((c.xx - p[0]) ** 2 + (c.yy - p[1]) ** 2) / (2.4 * k) ** 2) * .7)[..., None] * hexc('#eef5ff'))
    return C

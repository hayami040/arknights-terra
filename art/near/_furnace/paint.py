"""卡兹戴尔的颜色：焦黑打底，风刮开的地方露铁锈；大炉的火把城外一圈地染橙；烟紫只在烟里；西边一小片湖和金林。照 docs/near-art/kazdel.md 第 2、3、6 节。
不画国境线：颜色铺满取景框，四角软边褪回远景的灰。"""
import numpy as np, cv2
from overlay import grad, hexc, mix, fbm
from thick import ramp, G, lum
from compose import screen, GZ
CITY = (868, 337); FIRE = '#f9c46b'


def frame(c):
    """本国颜色铺到哪：中间全满，四角用不规则的软边褪灰"""
    n = c.haze(.0042, 201, 4) * .5; r = np.hypot((c.u - .54) / .66, (c.v - .53) / .66) + n * .085; return np.clip(1 - ramp(r, .80, 1.10), 0, 1)


def fire(c):
    """炉火照到哪、多亮：从渲染里量红比蓝多出多少（天光下红蓝之比各处差不多，多出来的就是炉光），离城心 20 以外收掉；南边早一点收，不照到泥岩"""
    R = c.raw; far = c.land & (np.hypot(c.mx - CITY[0], c.my - CITY[1]) > 30); q0 = .7238          # 近景那张量出来的，推近了远处不在画面里，直接用这个数
    w = np.clip(R[..., 0] - R[..., 2] * q0 * 1.05, 0, None); dx, dy = c.mx - CITY[0], c.my - CITY[1]; q = np.hypot(dx, dy) + c.noise(.09, 202, 4) * .7 + ramp(dy, 4, 16) * 2.4; return ramp(GZ(c, w, 3.0), .001, .052) * (1 - ramp(q, 14.5, 20.0))


def colour(c):
    mx, my, k = c.mx, c.my, c.k; rust, soft, mesa, wall, ruts, stone, reed, grass, hills = (c.at(q) for q in ('rust', 'soft', 'mesa', 'wall', 'ruts', 'stone', 'reed', 'grass', 'hills')); top = c.at('top'); c.fire = f = fire(c)
    big = ramp(c.noise(.016, 203, 5, 1, 1.3), -.9, 1.0); fine = c.noise(.11, 204, 4, .5, 1.6); l = np.clip(c.l * (.86 + .30 * big), 0, 1); up = c.up; edge = ramp(c.lit, .30, .62)          # edge：朝着太阳的坎
    l = np.clip(l + (l - G(c.l, 16 * k)) * .45, 0, 1); away = ramp(np.hypot(mx - CITY[0], my - CITY[1]), 14, 28); L2 = np.clip(l * 1.25 * (1 - .17 * away * soft) + .035 + fine * .020, 0, 1); L2 = np.where(mesa > .02, np.minimum(L2, G(L2, 7 * k) + .09), L2); L2 = L2 - np.clip(L2 - .56, 0, 1) * .72 * np.clip(mesa * 1.5, 0, 1)          # 台地边上零星几个尖吃到太阳，像小火苗，压掉          # 离城远的平原压一档，城才跳得出来
    char = grad(L2, [(0, '#0c080b'), (.16, '#171017'), (.32, '#251b1f'), (.48, '#372a2c'), (.62, '#4f3e3c'), (.80, '#86705f'), (1, '#dccaab')])
    iron = grad(L2, [(0, '#13090a'), (.16, '#26120f'), (.32, '#442013'), (.48, '#662f19'), (.62, '#8a4726'), (.80, '#a87750'), (1, '#e2c69c')])
    show = np.clip(rust * soft * (.45 + .55 * ramp(fine, -.9, .8)) + top * ramp(c.noise(.07, 207, 4, .6, 1.4), -.3, .9) * .8 + wall * ramp(c.noise(.5, 205, 3, 1.6, .3), .1, 1.0) * .45 + (1 - soft) * (1 - mesa) * ramp(up, .72, .95) * .22, 0, 1); Y = mix(char, iron, show)
    ash = soft * (1 - rust) * ramp(c.noise(.05, 206, 4, .5, 1.5), -.1, 1.1); Y = mix(Y, Y * hexc('#c6b6c2') * 1.38, ash * .55)          # 灰：比焦黑浅一点、冷一点
    Y = mix(Y, Y * hexc('#8a7a76') * 1.15, hills * .55 * (1 - rust))                                                                  # 湖和城之间盖满灰的低坡
    Y = Y * (1 - np.clip(c.gully * .5, 0, .45))[..., None] * (1 - ruts * (.40 + .20 * np.sin(mx * 2 * np.pi / .78)))[..., None]; Y = mix(Y, Y * hexc('#b08a78') * 1.5, np.clip(stone, 0, 1) * .5)
    face = mesa * (1 - ramp(up, .40, .75)); streak = c.noise(.42, 208, 3, 2.0, .22); wallc = grad(np.clip(L2 * 1.9 + .10 + streak * .055, 0, 1), [(0, '#150e11'), (.25, '#2a1b1d'), (.5, '#49302a'), (.8, '#7c4a30'), (1, '#b58a62')]); Y = mix(Y, wallc, face * .85)          # 崖壁：竖笔往下拉，别黑成一片
    nx = c.D['Normal'][..., 0]; side = ramp(nx, -.55, .60); steep = (1 - ramp(up, .55, .88)) * c.land; Y = Y * (1 + steep * (side - .42) * .95)[..., None]; Y = Y + (steep * side * (1 - f) * .020)[..., None] * hexc('#b58a62')          # 背光的陡面全靠天光，分不出块面：朝东的一侧提亮、朝西的压暗
    dry = grad(L2, [(0, '#17110f'), (.3, '#3a2e20'), (.55, '#5f4f33'), (1, '#b09a6c')]); Y = mix(Y, dry, np.clip(grass * .55 + reed * .85, 0, .9))
    Y = Y + edge[..., None] * hexc('#e1d0b3') * (.055 * (1 - f))[..., None]                                                            # 台地北沿那条淡黄细边
    tex = np.clip(.55 + fine * .16 + (rust - .5) * .16 + (L2 - .42) * 1.1, .15, 1.1); near = np.exp(-np.maximum(np.hypot(mx - CITY[0], my - CITY[1]) - 13, 0) / 4.2); hot = grad(np.clip(f * tex * (.38 + .85 * near), 0, 1), [(0, '#1a0e0b'), (.25, '#4b2718'), (.5, '#7e4628'), (.75, '#ad6638'), (1, '#dd8f54')]); warm = Y * np.array([1.22, .88, .62], np.float32); c.hot = np.maximum(hot, warm); Y = mix(Y, c.hot, ramp(f, 0, .30) * .95)
    return dict(land=Y, own=frame(c), light=L2)


def water(c, C):
    """湖：暗水，浅处发灰，靠天光一两道横的反光；岸边浮一层白雾"""
    C = mix(C, c.hot, ramp(c.fire, 0, .45) * .80 * c.land)                                                                       # 共用程序会把主城脚下压成墨色，把炉火照到的地方补回来
    t = hexc('#c47642'); w = np.clip(np.exp(-(np.hypot(c.mx - CITY[0], c.my - CITY[1]) / 19) ** 6), 0, 1) * c.land * .55; C = mix(C, lum(C)[..., None] / float(lum(t)) * t, w * ramp(c.fire, 0, .3))          # 火光照在铁锈上会红得像岩浆，往橙褐里收
    d = np.clip(c.d, -30, 0); s1, s2 = c.haze(.022, 9, 4, .14, 2.6), c.haze(.070, 19, 4, .20, 3.0); S = mix(c.full('#15161d'), hexc('#3f404e'), np.clip(np.exp(d / 1.6) * .55 + .14 + s1 * .10 + s2 * .035, 0, 1)); sky = ramp(c.haze(.0068, 10, 4, .42, 3.0), .25, 1.6) * (.60 + .40 * ramp(s2, -.8, 1.2)); S = S + (sky * .24)[..., None] * hexc('#b9b2c4')
    gold = np.exp(-(np.hypot((c.mx - 827) / 6, (c.my - 318) / 7)) ** 2) * ramp(s2 + s1 * .4, .2, 1.4); S = S + gold[..., None] * hexc('#a87c3e') * .30; sm = G(c.sea * 1., .7 * c.k); C = mix(C, mix(c.grey, S, np.clip(frame(c) * 1.2, 0, 1)), sm); return C, np.zeros_like(sm)


def city(c, B):
    """主城：炉火再亮一档。河谷：崖顶那块朝太阳的草皮太亮，压一压"""
    em = lum(np.clip(c.D['Emission'][..., :3], 0, 2)) * c.is_city('kazdel'); B = screen(B, np.clip(em, 0, 1.2)[..., None] * hexc('#ff9c4a') * .38 + (GZ(c, em, 7) * .55 + GZ(c, em, 22) * .60)[..., None] * hexc('#e4682e') * c.is_city('kazdel')[..., None])          # 炉口和亮缝再亮一档，光晕染到旁边的黑铁上
    me = c.is_city('valley'); return np.where(me[..., None], B * (1 - .34 * ramp(lum(B), .40, .70))[..., None], B)


def air(c, C):
    """烟：炉口往上冒一柱黑烟，被风往东吹散，铺满画面上沿；底下被炉火烧橙。湖面和河谷是白雾"""
    k, u, v = c.k, c.u, c.v; f1, f2 = c.haze(.0065, 211, 5, 1, 1.9), c.haze(.018, 212, 5, 1, 1.5); fx, fy = .57722, .32518          # 炉口在近景那张图里的位置
    grain = c.haze(.22, 215, 2)                                                                                                     # 喷出来的细颗粒，不是光滑的雾
    top = (1 - ramp(v + f1 * .050 + f2 * .012, .015, .27)) * (.66 + .30 * ramp(f1 + f2 * .4, -1, 1.2))                               # 上沿的烟幕
    t0 = (fy - .012 - v) / max(fy, .01); t = np.clip(t0, 0, 1.3); cx = fx + .004 + .016 * t + .080 * t ** 1.7 + .010 * np.sin(t * 6.5); wd = .036 + .105 * t ** .95; puff = f1 * .30 + f2 * .42 + grain * .10; body = 1 - np.abs(u - cx + f1 * .012 * (1 + t)) / wd; plume = ramp(body * 1.45 + puff * .55, .10, .62) * ramp(t0 + f2 * .010, -.05, .015) * (1 - ramp(t, .85, 1.25) * .5)          # 一柱翻滚的烟，边上一团一团，不是一条直带
    fg = np.clip(np.maximum(top, plume * (.95 - .30 * t)), 0, .94); lightp = np.clip(.40 + .30 * f2 + .14 * f1 + t * .10 + np.clip((cx - u) / wd, -1, 1) * .26, 0, 1); tint = mix(c.full('#2a232b'), hexc('#8d889c'), lightp); tint = mix(tint, mix(c.full('#5f5f73'), hexc('#a29cae'), ramp(f1 + f2 * .5, -.5, 1.5)), np.clip(top * 1.1 - plume * .6, 0, 1))
    under = np.exp(-(t / .15) ** 1.3) * ramp(plume, .05, .6); tint = mix(tint, mix(c.full('#5e2616'), hexc('#ffa460'), np.clip(.35 + puff * .8 - t * .6, 0, 1)), np.clip(under * 1.05, 0, .90)); C = mix(C, tint, G(fg, 1.4 * k) * (1 - c.is_city('kazdel') * .75))
    m1 = c.haze(.010, 213, 5, .5, 2.4); lake = np.exp(-(np.hypot((c.mx - 829) / 11, (c.my - 322) / 17)) ** 4) * ramp(m1 + f2 * .3, -.1, 1.4) * .50 * (1 - c.town); C = mix(C, mix(c.full('#8f8e9c'), hexc('#c4c1c6'), ramp(m1, 0, 1.5)), G(lake, 3 * k)); C = 1 - (1 - np.clip(C, 0, 1)) ** (1.16 + .10 * c.is_city('kazdel')[..., None]); g = lum(C)[..., None]; return np.clip(g + (C - g) * 1.10, 0, 1), np.clip(fg + lake, 0, 1)


def lumps(x, y, seed):
    """离最近的一团中心多远（一格一团）"""
    i, j = np.floor(x), np.floor(y); best = np.full(x.shape, 9., np.float32); h = lambda a, b, n: np.modf(np.abs(np.sin(a * 127.1 + b * 311.7 + n * 74.7 + seed)) * 43758.5453)[0]
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): p, q = i + a, j + b; best = np.minimum(best, (p + .5 + .42 * np.sin(h(p, q, 1) * 6.283) - x) ** 2 + (q + .5 + .42 * np.sin(h(p, q, 2) * 6.283) - y) ** 2)
    return np.sqrt(best).astype(np.float32)


def after(c, C):
    """炉口喷出来的火星：位置照近景那一张，跟着镜头放大；镜头钻进火星里以后淡掉"""
    r = np.random.default_rng(31); k = c.k; z = c.zoom; show = 1 - float(ramp(np.float32(z), 2.5, 7)); m = np.zeros((c.h, c.w), np.float32); n = 150; t = r.random(n) ** 1.7
    X = (r.normal(0, 1, n) * (.018 + .050 * t) + .012 + .105 * t ** 1.4) * c.w; Y = -(.005 + .27 * t + r.normal(0, .010, n)) * c.h; S = r.uniform(.45, 1.25, n) * (1 - .45 * t) * k * z; A = r.uniform(.25, 1, n) * (1 - .80 * t); (fx, fy), = c.px([CITY], 15.5)
    for x, y, s, a in zip(fx + X * z, fy + Y * z, S, A):
        d = r.uniform(-.6, .9), -r.uniform(.5, 2.6)
        if show > 0 and 4 < x < c.w - 4 and 4 < y < c.h - 4: cv2.line(m, (int(x * 16), int(y * 16)), (int((x + d[0] * s * 1.6) * 16), int((y + d[1] * s * 1.6) * 16)), float(a), max(1, round(s * 1.3)), cv2.LINE_AA, 4)
    # 炉口里面照界面的炉心画（site/orgs/furnace/fire.js）：一团团白金色的火，炉渣是结了壳的炭，缝里透红。推得越近越像，最后几档收成界面那一种火色（FIRE），好化进去
    ZF = float(np.median(c.z[(np.abs(c.z - 15.122) < .3) & c.is_city('kazdel') & (lum(np.clip(c.D['Emission'][..., :3], 0, 3)) > .5)])); town = c.is_city('kazdel'); top = (np.abs(c.z - ZF) < .022) & town & (c.up > .9); lz = np.log2(max(z, 1)); far = np.hypot(c.mx - 868.07, c.my - 336.8); mouth = 2.2; top = top & (far < mouth * 1.06); print('放大', round(float(z), 2))          # 炉口半径，第 5 档量的；外墙上同样高的窗缝不算
    come = float(ramp(np.float32(lz), .7, 2.1)); w = float(ramp(np.float32(lz), 3.4, 5.1)); X, Y = (c.mx - 868.07) / mouth, (c.my - 336.8) / mouth
    if come > 0:
        body = np.clip(c.noise(3.2, 77, 5) * .25 + .5, 0, 1); wx, wy = c.noise(2.4, 78, 3) * .06, c.noise(2.4, 79, 3) * .06; puff, crumb = 1 - ramp(lumps(X * 4.6 + wx * 4.6, Y * 4.6 + wy * 4.6, 5), .05, .62), 1 - ramp(lumps(X * 10 + wx * 10, Y * 10 + wy * 10, 6), .05, .60)
        hot = np.maximum(.50 + .30 * puff + .20 * crumb * (.4 + .6 * puff) + .62 * (body - .5), .50) + .08; blaze = grad(np.clip(hot, 0, 1.1) / 1.1, [(0, '#cc2b04'), (.36, '#ff780f'), (.52, '#ffb038'), (.66, '#ffd277'), (.82, '#fff2c7'), (1, '#fffef5')])
        blaze = mix(blaze, hexc(FIRE) * (1 + .028 * (c.noise(2.2, 77, 4) * .5)[..., None]), np.float32(w)); C = mix(C, np.clip(blaze, 0, 1), np.clip(G(top.astype(np.float32), .8 * k), 0, 1) * come)
        slag = town & (far < mouth * 1.04) & (c.z > ZF + .020) & (c.z < ZF + .50) & (lum(np.clip(c.D['Emission'][..., :3], 0, 3)) < 50); flat = ramp(c.up, .45, .8); grit = np.clip(c.noise(9., 81, 4) * .25 + .5, 0, 1); vein = 1 - ramp(np.abs(c.noise(3.4, 82, 4, 1, 1)), .02, .30)
        rim = np.clip(G(top.astype(np.float32), 5 * k * min(z, 12) ** .5) * 1.6, 0, 1); crust = mix(hexc('#1b0f0b'), hexc('#4e2e20'), grit * flat); crust = crust + (vein * flat * .55)[..., None] * hexc('#ff6a18') + ((1 - flat) * (.35 + .65 * rim))[..., None] * hexc('#ff8a26') * .85 + (rim * flat * .55)[..., None] * hexc('#ff7a1e'); C = mix(C, np.clip(crust, 0, 1), np.clip(G(slag.astype(np.float32), .7 * k), 0, 1) * come * .94)
    # 窗边的铁烤得发红：官方图里不是一圈匀的光晕，是一粒粒的红，越靠窗越密
    P = c.D['Position']; x, y = P[..., 0] + c.D['origin'][0] - 868., c.D['origin'][1] - P[..., 1] - 337.; q = np.hypot(x, y); wall = town & (q > 2.2) & (q < 3.3) & (c.z > 11.8) & (c.up < .8)
    if come > 0 and wall.any():
        e = np.clip(lum(np.clip(c.D['Emission'][..., :3], 0, 1.4)), 0, 1) * wall; near = np.clip(GZ(c, e.astype(np.float32), 5.0) * 1.9, 0, 1) * wall * (1 - ramp(e, .05, .3)); arc = np.arctan2(x, -y) * 2.85; g = fbm(arc, c.z, 62, 91, 3); red = near * (.10 + .75 * ramp(g, .55 - near * 1.1, 1.5 - near * .8)); C = screen(C, (G(red.astype(np.float32), .5 * k) * come)[..., None] * hexc('#d8461a') * .62)
    m *= show; C = screen(C, (GZ(c, m, 2.6) * .9)[..., None] * hexc('#e46e38')); return mix(C, hexc('#ffc27a'), np.clip(GZ(c, m, .35) * 1.1, 0, 1))

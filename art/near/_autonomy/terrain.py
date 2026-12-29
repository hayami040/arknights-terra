"""乌萨斯自己的地貌：雪原和雪垄、湖东岸和北伸那一块的苔原、窄条针叶林、东边的低丘、几段车辙。山、湖岸、版图不动。
依据：美术卡第 4 节；苔原 Avg_bg_66_g8_farnorthtundra_aurora.png，车辙 Avg_bg_79_g15_mskoutside.png，低丘照书 5_037（西平、中间丘陵）"""
import numpy as np
NEVA = [(573.5, 137), (572, 150), (569, 163), (565.5, 172), (565.5, 183), (567.8, 192), (566.5, 201), (563.5, 211)]          # 涅瓦湖的中线，照远景的江层描的
FOREST = [([(575, 199), (579, 205), (584, 212)], 3.2), ([(574, 176), (578, 180), (580.5, 186)], 1.7), ([(609, 164), (622, 163.5), (634, 157), (640, 150)], 2.4), ([(588, 219), (596, 217.5), (603, 214)], 2.6), ([(664, 173), (678, 178), (690, 184), (704, 189)], 2.6), ([(712, 177), (720, 181), (728, 185)], 2.2), ([(695, 236), (690, 244), (687, 252)], 3.0), ([(636, 224), (634, 214), (630, 206)], 1.6), ([(752, 178), (748, 186), (752, 194)], 3.0), ([(676, 196), (686, 199), (694, 197)], 1.8), ([(706, 201), (716, 203), (722, 200)], 1.8), ([(716, 226), (722, 231), (729, 232)], 2.4), ([(712, 214), (718, 218)], 1.5), ([(664, 186), (669, 190)], 1.4), ([(730, 206), (738, 209), (744, 206)], 2.0), ([(690, 262), (694, 270), (692, 280)], 2.6), ([(586, 252), (594, 246)], 2.0)]
RUT = [[(650, 209), (640, 206.5), (630, 208), (619, 205.5), (609, 199), (600, 192.5)], [(676, 220), (690, 213), (703, 204), (715, 193), (722, 178), (727, 168)], [(655, 208), (656, 199), (661, 189), (668, 181)]]          # 车辙：泽尔格勒往军舰、往矿区、往北
CLEAR = [(616, 207, 9), (636, 203, 8), (650, 166, 7), (614, 170, 7), (618, 186, 7), (583, 201, 6), (655, 226, 19), (592, 185, 16), (730, 150, 19), (730, 118, 19), (711.5, 202.5, 19)]          # 头像和城：不长树


def before(g):
    """两座远北城前面挡住视线的几个小山尖，削低一截（位置不动，只往四周的平均高度靠；最多降 3 左右），不然布列斯克的西南角和矿坑全被挡住"""
    m = np.clip(g.spot(716.5, 128.5, 7, 8, 3) * .62 + g.spot(722, 155.5, 4.5, 3.6, 3) * .6 + g.spot(740, 161.8, 5, 3, 3) * .55, 0, .65) * (1 - g.own * .5); g.H = g.H + (np.minimum(g.H, g.blur(g.H, 5) * .78) - g.H) * m


def shape(g):
    xx, yy, ramp, noise, own = g.xx, g.yy, g.ramp, g.noise, g.own; S = g.S; flat = 1 - ramp(g.hill, .06, .34)
    clear = np.ones_like(g.H)
    for x, y, r in CLEAR: clear *= 1 - g.spot(x, y, r, p=6)
    # 东边的低丘：越往右越多，高不过 1.6
    hill = ramp(xx + noise(.03, 21, 3) * 10, 672, 722) * own * g.land * clear; g.H = g.H + hill * ramp(noise(.055, 22, 4), -.35, .75) * 1.5 * S
    # 苔原：雪盖不住黑石头，雪一条一条
    lake = g.path(NEVA); east = (1 - ramp(lake + noise(.08, 31, 4) * 6, 6, 26)) * ramp(xx - np.interp(yy, [137, 163, 183, 211], [573, 569, 566, 564]), 0, 3); north = np.clip(g.spot(650, 140, 17, 17, 3) + g.spot(735, 146, 26, 16, 3) * .8, 0, 1)
    tun = np.clip(np.maximum(east, north) * own * 1.05, 0, 1); bump = noise(.22, 33, 5, True); stripe = noise(.10, 34, 4, a=.5, sx=.45, sy=1.7); g.H = g.H + tun * g.land * ((bump - .45) * 1.5 + noise(.6, 35, 3) * .20) * S
    rock = ramp(tun * .62 + (bump - .5) * .9 + noise(.55, 36, 4) * .34 - ramp(stripe, .05, .5) * .75, .30, .46) * ramp(tun, .08, .3)
    # 雪原：长雪垄加细波纹，迎风缓背风陡
    snow = own * (1 - tun * .75) * flat * g.land; g.dunes(snow * .17, seed=41, a=(.80, .60), long=13., high=1.7); g.H = g.H + snow * noise(.055, 42, 4) * .55 * S; g.dunes(snow * .03 * ramp(noise(.03, 44, 3), -.2, .5), seed=43, a=(.95, .30), long=3.4, high=.9)
    st = noise(.42, 45, 4, a=.62, sx=.30, sy=2.1); g.H = g.H + snow * (st * .034 * (.4 + ramp(noise(.05, 47, 3), -.5, .7)) + noise(1.3, 46, 3, a=.62, sx=.5, sy=1.6) * .035) * S          # 风刮出来的雪棱
    # 雪里露出来的黑礁石，零星几处
    reef = ramp(noise(.13, 48, 4, True), .80, .90) * ramp(noise(.028, 49, 3), -.05, .5) * snow * clear; reef = g.blur(reef, .25 * S); g.H = g.H + reef * (1.0 + noise(.7, 51, 3)) * 1.1 * S
    # 车辙：两道沟，断断续续
    rut = np.zeros_like(g.H)
    for i, P in enumerate(RUT):
        d = g.path(P) + noise(.12, 50 + i, 3) * .5; two = np.exp(-((d - .62) / .20) ** 2); rut = np.maximum(rut, two * ramp(noise(.14, 55 + i, 3), -.5, .1))
    rut = rut * own * g.land * flat; g.H = g.H - rut * .22 * S
    # 针叶林：窄条，像锯齿
    wood = np.zeros_like(g.H)
    for i, (P, wd) in enumerate(FOREST): wood = np.maximum(wood, 1 - ramp(g.path(P) + noise(.20, 60 + i, 4) * 1.5, wd * .55, wd))
    wood = wood * own * g.land * clear * ramp(noise(.35, 72, 3), -.75, -.2)
    def fn(acc, dx, dy, r, s):
        t = np.clip(1 - np.hypot(dx, dy) / (.40 + .28 * r), 0, 1) * (.65 + .75 * r); return [t] if acc is None else [np.maximum(acc[0], t)]
    cone = g.cells(fn, 1.05, 77)[0]; tree = ramp(wood, .35, .7) * cone; g.H = g.H + tree * 2.7 * S
    # 底色：雪亮、苔原暗、树近黑；边上的砖棱也落了雪
    col = np.array([.80, .84, .90], np.float32); C = g.C; own3 = (own * .94)[..., None]; C = C + (col * (.94 + .10 * noise(.3, 81, 4))[..., None] - C) * own3; dark = lambda C, m, q: C + (np.array(q, np.float32) - C) * np.clip(m, 0, 1)[..., None]
    C = dark(C, rock * .92, (.10, .105, .09)); C = dark(C, ramp(wood, .3, .7) * (.45 + .55 * ramp(cone, .0, .3)), (.035, .05, .055)); steep = ramp(g.slope(.6), 1.15, 2.1) * own * (1 - ramp(wood, .2, .5)); C = dark(C, steep * .55, (.17, .19, .22)); C = dark(C, rut * .5, (.36, .40, .47)); g.C = np.clip(C, 0, 1)
    return dict(snow=snow, tundra=tun, rock=np.clip(rock, 0, 1), wood=ramp(wood, .3, .7), cone=np.clip(cone, 0, 1.5) * ramp(wood, .3, .7), rut=rut, steep=steep)

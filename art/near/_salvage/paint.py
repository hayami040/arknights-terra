"""伊比利亚的颜色：青色的海占大头，岸上是盐白，北边枯草，盐漠和崖壁一点粉岩；金只在港都。色值照 docs/near-art/iberia.md 第 2 节。清晨逆光，影子偏青灰。"""
import numpy as np, cv2
from overlay import grad, hexc, mix, seg_dist, plane, hexes, borders, lines
from thick import ramp, G, lum
from compose import screen
BRINE = [(728.6, 614.6), (727.4, 618.4), (725.4, 621.6), (725.9, 625.4), (724.6, 629.0), (724.2, 633.6)]          # 盐漠里那道红褐的卤水沟，全图只有这一道
# 灯塔的小暖点（卡第 3 节第二层光）：旧海岸线上零星还亮着的，不连线。(x, y, 大小)
LAMPS = [(633.5, 571, .8), (644, 588, 1.), (648.6, 634.5, .7), (697.5, 640.5, .8), (702.4, 633.5, .7), (752.6, 667.5, 1.), (759, 677, .9), (749.5, 684, .8), (762.5, 690, .8), (646.5, 667, .7)]



def hz(c, f, seed, o=5, ax=1.0, ay=1.0):
    """推近用：水纹贴在近景那张图的位置上（c.u、c.v），每一档才对得上；走近了补几层更细的"""
    from overlay import fbm
    return fbm(c.u * 1600, c.v * 1000, f, seed, o + int(round(np.log2(max(c.zoom, 1)) * .8)), ax, ay)


END = (689.5, 683.2)          # 最后停在这片海上
def calm(c, W):
    """越近，终点那片海越静：浪尖和倒影收掉，剩深青和很淡的长波纹，最后接得上界面的底色 #08222e"""
    z = float(np.clip((np.log2(max(c.zoom, 1)) - .6) / 3.2, 0, 1)); r = 11. ; m = np.exp(-(np.hypot((c.mx - END[0]) / (r * 1.5), (c.my - END[1] - 3.2) / r)) ** 4) * z
    s = hz(c, .10, 71, 4, .22, 2.6) * .5 + hz(c, .42, 72, 4, .28, 2.4) * .5; Q = grad(np.clip(.5 + s * .16, 0, 1), [(0, '#091c26'), (.5, '#0c252f'), (1, '#133c48')]); return mix(W, Q, m * .97)


def colour(c):
    k, l, land, own = c.k, c.l, c.land, c.own; salt, alk, wet, grass, fld, line, reef, crust, hill, shard, ridge = (np.clip(c.at(q), 0, 1) for q in ('salt', 'alk', 'wet', 'grass', 'fld', 'line', 'reef', 'crust', 'hill0', 'shard', 'ridge'))
    n1, n2, n3 = c.noise(.05, 5, 4), c.noise(.16, 6, 4), c.noise(.6, 7, 3); cloud = ramp(c.noise(.018, 8, 3), -.7, .8); beam = np.maximum(c.spot(684, 648, 30, 17), c.spot(725, 622, 16, 14)); l2 = np.clip(l * (.70 + .17 * cloud + .22 * beam - .07 * c.spot(642, 690, 26, 30, 4)) - np.clip(c.gully, 0, 1) * .06, 0, 1)          # 云影：城和盐漠一带亮，别处沉一档
    earth = grad(l2, [(0, '#12191b'), (.20, '#2d3233'), (.40, '#5e493b'), (.60, '#8f6d52'), (.80, '#bd9778'), (1, '#ead4b4')]); gr = grad(l2, [(0, '#111a1b'), (.20, '#29312b'), (.42, '#584a2c'), (.64, '#8f7145'), (.84, '#c3a46c'), (1, '#eedcae')])
    Y = mix(earth, gr, np.clip(grass * 1.1, 0, 1)); Y = mix(Y, Y * hexc('#8a9696') * 1.45, np.clip(ramp(n2, .3, 1.4) * .45 * hill, 0, 1))          # 坡上露出来的灰石头
    # 盐碱地：白壳一片一片，像刮刀刮上去，每片一个颜色，露出底下的褐土；朝阳的一面偏金，背光的偏青灰
    ls = np.where(l2 < .44, .44 - (.44 - l2) * .62, l2); ls = np.clip(ls * 1.02 + (shard - .5) * .24 + n3 * .02, 0, 1); sw = grad(ls, [(0, '#18262d'), (.18, '#43545b'), (.36, '#75868b'), (.50, '#a9adab'), (.64, '#d6d1cb'), (.80, '#efe7dc'), (1, '#fffaee')]); pk = ramp(shard, .46, .50) * (1 - ramp(shard, .60, .64)) + ramp(shard, .78, .82) * (1 - ramp(shard, .90, .94)); sw = mix(sw, sw * hexc('#eebba4') * 1.13, pk * ramp(n1 + n2 * .5, -.9, .3) * .85); shore = ramp(-c.d, -15 * c.S, -2 * c.S)
    bare = np.clip(ramp(.30 + n1 * .12 + n2 * .07 - shard, .02, .10) * .72 + (1 - crust) * .22, 0, .85) * (1 - .55 * shore); Y = mix(Y, sw, np.clip(alk * 1.15 * (1 - bare), 0, 1) * .95)
    # 盐漠：全国最白的一块地，带一点粉，盐壳的棱是白的
    ds = grad(np.clip(l2 * 1.10 + (shard - .5) * .12, 0, 1), [(0, '#2b3238'), (.22, '#5d6468'), (.42, '#9d938c'), (.60, '#cfc3bd'), (.76, '#e8dfda'), (1, '#fffaf2')]); ds = mix(ds, ds * hexc('#dbb3a0') * 1.12, np.clip(ramp(n1 + n2 * .5, .3, 1.3) * .5, 0, 1)); ds = mix(ds, hexc('#fffaf0') * (.35 + .72 * l2)[..., None], ridge * .75); ds = ds * (1 - .26 * c.spot(728.1, 626.6, 3.6, 3.0, 3))[..., None]; Y = mix(Y, ds, np.clip(salt * 1.05, 0, 1))          # 盐船背后的地压一点，白帆才跳得出来
    # 粉岩：只在盐漠边和雅隆镇脚下的陡坎
    st = 1 - ramp(c.up, .72, .93); near = np.clip(np.maximum(c.spot(726, 616, 21, 17, 4), c.spot(708, 618, 11, 13, 4) * ramp(n1 + n2 * .4, -.5, .5)), 0, 1); pink = grad(l2, [(0, '#2a2422'), (.22, '#74442f'), (.46, '#b87c65'), (.68, '#d9a692'), (.86, '#ecc8b9'), (1, '#f8e4d8')]); Y = mix(Y, pink, np.clip(near * own * (st * .95 + hill * .72) * (1 - salt * .7), 0, .95))
    d = seg_dist(c.mx, c.my, BRINE) + n3 * .28 + n2 * .22; wd = .75 + .35 * np.sin(c.my * 1.3); br = (1 - ramp(d, wd * .5, wd * 1.5)) * ramp(salt, .3, .7); Y = mix(Y, mix(c.full('#d9a184'), hexc('#b77759'), ramp(-d, -wd * 1.1, -.2)) * (.55 + .6 * l2)[..., None], br * .85); Y = mix(Y, Y * hexc('#8f4a35') * 1.5, (1 - ramp(d, .05, .5)) * br * .55)
    # 田：几小块，灰绿，沟是暗的
    fc = grad(l2, [(0, '#121a17'), (.35, '#3a4530'), (.65, '#75804f'), (1, '#c3c08a')]); Y = mix(Y, fc, fld * .78); Y = Y * (1 - line * .45)[..., None]
    # 湿滩：薄薄一层水反着天光，边上一圈盐渍
    s1, s2 = hz(c, .022, 21, 4, .22, 3.0), hz(c, .07, 22, 4, .28, 3.0); wm = ramp(wet + n2 * .16 + s2 * .07, .42, .74); wl = np.clip(.40 + .22 * s1 + .18 * s2 + (l - .45) * .5, 0, 1); wc = grad(wl, [(0, '#33474a'), (.35, '#5f7a7c'), (.6, '#93a7a3'), (.82, '#cdd3c6'), (1, '#f4f0dc')]); Y = mix(Y, Y * hexc('#8fa3a3') * .86, ramp(wet, .12, .5) * .8); Y = mix(Y, wc, wm * .74); ring = np.clip(G(wm, 2.0 * k) - wm, 0, 1) * 2.0 * land; Y = mix(Y, hexc('#e8e2d4') * (.40 + .65 * l2)[..., None], np.clip(ring * ramp(n3, -.8, .4), 0, .7) * own)
    # 黑礁石，朝上的面一点黄绿的苔
    rk = grad(l2, [(0, '#0d1416'), (.35, '#22292a'), (.65, '#4c5048'), (1, '#a4a489')]); rk = mix(rk, rk * hexc('#a3b45c') * 1.9, ramp(n2, -.1, .9) * c.up * .55); Y = mix(Y, rk, reef * (1 - own))
    # 城脚下的地压暗，城才跳得出来；棘刺、瑰盐脚下压到褐黑
    for n, a in (('granfaro', .52), ('yalong', .34), ('yanfeng', .50), ('peierduoni', .35), ('beidi', .3), ('beidi2', .3)):
        q = {**c.L['cities'], **c.L['hamlets']}[n]; dd = np.hypot((c.mx - q['at'][0]), (c.my - q['at'][1]) * 1.0) / q['r']; Y = Y * (1 - a * np.exp(-(dd / 1.22) ** 5) * (1 - salt) * (1 - c.town))[..., None]
    for n, r in (('棘刺', 8.5), ('瑰盐', 8.)):
        p = c.L['people'].get(n)
        if p: Y = mix(Y, Y * hexc('#8a6a50') * .78, c.spot(p[0], p[1] - 1.5, r * 1.15, r * .9, 3) * .85)
    # 海也是本国的颜色（海青是主色），own 铺到岸外；离岸远了、往南交给阿戈尔时淡掉
    seaown = G(c.sea * 1., .7 * k) * np.exp(-(np.maximum(-c.d / c.S - 26, 0) / 14) ** 2) * (1 - .6 * ramp(c.my, 684, 700)); return dict(land=Y, own=np.maximum.reduce([own, reef * .96, seaown]), light=l2)


def edge(c, C):
    """靠陆的那几段国界：一道断断续续的盐渍；靠海的不画线，那边是浪花。所以 nation.json 里 rim 写了 false"""
    k = c.k; ho, corners, _ = hexes(c.L['hex_file']); ho = {q: x for q, x in ho.items() if x == c.L['id']}; cen = np.array([np.array(corners(*q)).mean(0) for q in ho]); sun = np.array([np.sin(c.az), -np.cos(c.az)]); M = np.zeros((c.h, c.w), np.float32); D = M.copy(); W = c.W; res, X0, Y0 = (float(W[q]) for q in ('res', 'X0', 'Y0')); dv = lambda p: float(W['d'][int(np.clip((p[1] - Y0) / res, 0, W['d'].shape[0] - 1)), int(np.clip((p[0] - X0) / res, 0, W['d'].shape[1] - 1))])
    for a, b in borders(ho, corners)[c.L['id']]:
        e = b - a; nr = np.array([e[1], -e[0]]) / np.hypot(*e); m_ = (a + b) / 2; nr = nr if nr @ (m_ - cen[np.hypot(*(cen - m_).T).argmin()]) > 0 else -nr
        if min(dv(a + (b - a) * t + nr * r) for t in (.15, .5, .85) for r in (1., 2.5, 4.)) < .8: continue
        p = c.px(a + (b - a) * np.linspace(0, 1, 9)[:, None], .25 * c.S)
        if not ((p > -2000) & (p < 2 * c.w + 2000)).all(): continue
        g = lines(c.h, c.w, list(zip(p[:-1], p[1:])), 1.7 * k); f = float(nr @ sun); M = np.maximum(M, g * (.45 + .55 * max(f, 0))) if f > -.3 else M; D = np.maximum(D, g) if f <= -.3 else D
    free = (1 - G(c.town * 1., .6 * k)) * (1 - G(c.sea * 1., .8 * k)); br = ramp(c.noise(.35, 51, 3), -.9, .5); C = C * (1 - np.clip(G(D * free, 3 * k) * 1.2, 0, .45))[..., None]; C = mix(C, hexc('#dfe0d8'), np.clip(G(M * free, 2.6 * k) * .8, 0, .30)); return mix(C, hexc('#ece8dc'), M * free * br * .78)


def water(c, C):
    k, sea, town, d, mx, my, S = c.k, c.sea, c.town, c.d, c.mx, c.my, c.S; s0, s1, s2, s3 = hz(c, .0085, 8, 4, .30, 2.2), hz(c, .028, 9, 5, .20, 2.6), hz(c, .075, 19, 4, .30, 2.8), hz(c, .21, 29, 3, .45, 2.2)
    dd = np.clip(-d, 0, 60) / S; shal = np.exp(-dd / 5.5); south = ramp(my + s0 * 3, 655, 684); inner = (1 - ramp(mx + (my - 600) * .25, 648, 668)) * (1 - ramp(my, 634, 650)); inner = np.maximum(inner, 1 - ramp(my, 628, 642)); bay = c.spot(701, 641, 8, 13, 4)
    lift = np.clip(.375 + .16 * inner - .42 * south + .30 * shal * (1 - .5 * south) + .10 * s0 + .10 * s1 + .055 * s2, 0, 1); W = grad(lift, [(0, '#071f25'), (.16, '#0d333c'), (.34, '#1a525d'), (.52, '#357682'), (.70, '#5d99a3'), (.86, '#9bbfc0'), (1, '#d3e2dc')])
    W = W * (.86 + .20 * np.clip(c.l * 2.2, 0, 1))[..., None]                                                                   # 山和城的影子落在水上
    silver = np.clip(inner * (.25 + .75 * (1 - ramp(my, 560, 612))) + bay * .95 + c.spot(700, 600, 1, 1) * 0, 0, 1); gl = np.clip(ramp(s1 + s2 * .5, .15, 1.5) * .75 + ramp(s2 + s3 * .4, .7, 1.9) * .4, 0, 1); W = screen(W, (gl * (silver * .52 + .06 * (1 - south) + .025))[..., None] * hexc('#dfe9e2'))
    tx, ty, ts = .04, .375, .14; dim = np.exp(-(np.hypot((c.u - tx - ts * .72) / (ts * 1.05), (c.v - ty - ts * .5) / (ts * .95))) ** 4); W = W * (1 - .34 * dim)[..., None]                    # 标题字底下的海压一档
    g = c.L['cities']['gangdu']; a = np.deg2rad(g['rot']); X, Y_ = (mx - g['at'][0]) / g['r'], -(my - g['at'][1]) / g['r']; hx, hy = X * np.cos(a) + Y_ * np.sin(a), -X * np.sin(a) + Y_ * np.cos(a); hd = np.hypot(hx / 1.0, hy / .54); W = W * (1 - .50 * np.exp(-(np.maximum(hd - .72, 0) / .52) ** 3))[..., None]          # 港都船身周围的水沉下去
    tm = G(town * 1., 1. * k); ref = np.exp(-(np.hypot((hx + .05) / .85, (hy + .62) / .34)) ** 2) * ramp(s2 + s1 * .6, -.1, 1.2); W = screen(W, (ref * .34)[..., None] * hexc('#e9dcae'))                                   # 白塔和金塔的倒影碎在城南的水上
    W = calm(c, W)
    # 浪花：岸边一圈碎白，外海零星的浪尖
    ft = np.hypot(hz(c, .05, 41, 3), 0) * .55; fo = np.clip(1 - np.abs(dd - .55 - ft * 1.1) / .55, 0, 1) * ramp(hz(c, .12, 42, 3), -.55, .5) + np.clip(1 - np.abs(dd - 2.3 - ft * 1.8) / .35, 0, 1) * ramp(hz(c, .10, 43, 3), .1, 1.) * .55; W = mix(W, hexc('#e6ece6'), np.clip(fo * (.80 - .30 * south), 0, .85))
    hull = np.clip(G(tm * c.is_city('gangdu'), 2.6 * k) * 2.4, 0, 1) * (1 - tm) * ramp(hz(c, .14, 45, 3), -.7, .4); reefy = np.clip(G(c.is_city('dengta') * 1., 2.6 * k) * 2.4, 0, 1) * (1 - tm) * ramp(hz(c, .14, 46, 3), -.7, .4); W = mix(W, hexc('#dfe8e3'), np.clip(hull * .62 + reefy * .7, 0, .8))
    cap = ramp(s2 * .8 + s3 * .7 + s1 * .4, 1.35, 1.9) * (.55 - .25 * south) / c.zoom ** .8; W = mix(W, hexc('#cfdcd8'), np.clip(cap, 0, .6))
    sm = G(sea * 1., .7 * k); return edge(c, mix(C, W, sm)), np.zeros_like(sm)


def city(c, B):
    """港都的金往暖里带一点，别发绿；盐风城的锈压下来，全城灰白"""
    g = np.clip(((B[..., 0] + B[..., 1]) / 2 - B[..., 2] - .10) / .18, 0, 1) * c.is_city('gangdu'); B = B * (1 + g[..., None] * (np.array([1.03, .95, .95], np.float32) - 1)); l_ = lum(B); w = (c.town & ~c.is_city('dengta') & ~c.is_city('canlou'))[..., None] * 1.; B = B * (1 + w * (mix(np.broadcast_to(np.float32([.91, .998, 1.045]), B.shape), np.float32([1.05, .98, .94]), ramp(l_, .18, .56)) - 1)); lb = lum(B)[..., None]; y = c.is_city('yanfeng')[..., None]          # 白墙两面：朝阳偏金，背光偏青灰
    return np.where(y, (lb + (B - lb) * .82) * np.array([.97, .985, 1.0], np.float32), B)


def air(c, C):
    """薄雾横着铺三条：内海两条、海湾一条；别处是清的"""
    k = c.k; f1, f2 = hz(c, .006, 31, 4, .35, 2.4), hz(c, .018, 32, 4, .3, 3.0); fg = np.zeros((c.h, c.w), np.float32)
    for x, y, rx, ry, a in ((640, 565, 60, 4.0, .62), (632, 601, 27, 2.6, .40), (699, 640, 12, 3.2, .42), (650, 640, 12, 2.4, .36)): fg = np.maximum(fg, np.exp(-(((c.mx - x) / rx) ** 2 + ((c.my - y - f1 * 1.6) / ry) ** 2)) * a)
    fg = fg * ramp(f1 + f2 * .6, -.9, .9) * np.where(c.sea, 1, 1 - ramp(c.z, 1.5, 6)) * np.where(c.town, .4, 1); fg = G(fg, 3 * k); C = mix(C, hexc('#cdd8d5'), fg)
    mist = c.spot(749.5, 651, 13, 15, 3) * (1 - ramp(c.own, .2, .6)) * c.land * ramp(f1 + f2 * .5, -1.3, .8); C = mix(C, hexc('#8b9ca3'), G(mist, 4 * k) * .46 * (1 - G(c.town * 1., .8 * k)))          # 大灯塔背后的山罩一层薄雾，近黑的塔才看得清
    ray = np.exp(-((c.u - .60 + c.v * .12) / .40) ** 2) * (1 - ramp(c.v, 0, .55)); return screen(C, (ray * .13)[..., None] * hexc('#f2dfb8')), fg


def after(c, C):
    """灯塔的小暖点：旧海岸线上零零星星的，不连光带"""
    pz = plane(c.D); k = c.k; H = np.zeros((c.h, c.w), np.float32); P = H.copy(); R = H.copy()
    for x, y, s in LAMPS:
        (px, py), (qx, qy) = pz([[x, y]], 0.)[0], pz([[x, y]], 1.0 * s)[0]
        if not (0 < qx < c.w and 0 < qy < c.h): continue
        q16 = lambda a: round(a * 16); cv2.ellipse(P, (q16(px), q16(py + .6 * k)), (q16(3.2 * s * k), q16(1.3 * s * k)), 0, 0, 360, 1., -1, cv2.LINE_AA, 4); cv2.line(P, (q16(px), q16(py)), (q16(qx), q16(qy)), 1., max(1, round(1.7 * k)), cv2.LINE_AA, 4); cv2.circle(H, (q16(qx), q16(qy)), q16(1.5 * s * k), 1., -1, cv2.LINE_AA, 4); cv2.line(R, (q16(px), q16(py + 3 * k)), (q16(px), q16(py + 15 * s * k)), 1., max(1, round(1.6 * k)), cv2.LINE_AA, 4)
    C = mix(C, hexc('#162023'), np.clip(P, 0, 1) * .9); C = screen(C, (np.clip(G(R, 1.2 * k) * ramp(hz(c, .35, 47, 2, .3, 1.6), -.4, .8), 0, 1) * .42)[..., None] * hexc('#ffb765')); C = screen(C, (np.clip(G(H, 4.5 * k) * 9 + G(H, 12 * k) * 24, 0, .74))[..., None] * hexc('#ffad58')); return mix(C, hexc('#fff0cc'), np.clip(H, 0, 1))

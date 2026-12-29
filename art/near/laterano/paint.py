"""拉特兰的颜色，照卡第 2、3、6 节：初夏近正午，草绿打底，影子发蓝，麦金只在东南的田里，白石只在城和路上。
国土只有三格，颜色照 terrain.py 的 spread 层往国界外铺，软着退成灰；邻国的地砖不染"""
import numpy as np, cv2
from overlay import grad, hexc, mix
from thick import ramp, G, lum
from compose import screen
SHADE = [(730, 424, 26, 5), (684, 517, 30, 9), (792, 474, 11, 9), (752, 521, 20, 5)]          # 云影落在哪：北边天际、左下角标题底下、东边、南边
CLOUD = [(1.0, .015, .19, .20), (-.01, .0, .17, .125), (1.02, 1.03, .13, .17)]          # 白云在画面哪几个角（画面比例）
LV = [(0, 0), (.28, .12), (.45, .27), (.60, .40), (.70, .50), (.776, .60), (.81, .72), (1, 1)]          # 太阳高，平地都挤在 0.78 附近：把它摊开，平地落在中间调，起伏才看得见


def shadow(c):
    """云影：几片边缘软的暗，形状让花纹去咬，别像一块圆斑；压住画面四周，也给头像和标题垫底"""
    n = c.noise(.035, 51, 5, 1, 1.5); m = np.max([c.spot(x, y, a, b, 2) for x, y, a, b in SHADE], 0); return np.clip(ramp(m * (1 + n * .55) + n * .10, .34, .74), 0, 1)


def puffs(c, x, y, a, b, seed):
    """一朵积云：先放几个大球，再一个挨一个往边上长小球，连成一团。朝太阳（画面上方偏右）的一侧亮，底下发蓝。返回（范围, 明暗）"""
    r = np.random.default_rng(seed); w, h, k = c.w, c.h, c.k; H = np.zeros((h, w), np.float32); lit = np.zeros((h, w), np.float32); far = lambda p: np.hypot((p[0] / w - x) / a, (p[1] / h - y) / b); B = [(x * w, y * h, 62 * k, 0.)]
    while len(B) < 260:
        i = int(r.integers(len(B))); px, py, pr, _ = B[i]; t = r.uniform(0, 6.28); R = max(9 * k, pr * r.uniform(.45, .92)); q = (px + np.cos(t) * pr * .95, py + np.sin(t) * pr * .62); d = far(q)
        if d < 1 and r.random() < 1.15 - d: B.append((*q, min(R, (50 - 38 * d) * k + 5 * k), d))
    for cx, cy, R, d in B:
        x0, x1, y0, y1 = (int(np.clip(v, 0, m)) for v, m in ((cx - R, w), (cx + R + 1, w), (cy - R, h), (cy + R + 1, h)))
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx, dy = (xx - cx) / R, (yy - cy) / (R * .80); z = np.sqrt(np.maximum(1 - dx * dx - dy * dy, 0)); top = z * R + (1 - d) * 46 * k; g = H[y0:y1, x0:x1]; up = (z > 0) & (top > g); g[up] = top[up]; q = np.clip(.36 - dy * .50 + dx * .18 + z * .16 + (1 - d) * .10, 0, 1); lit[y0:y1, x0:x1][up] = q[up]
    return np.clip(G((H > 0) * 1., 1.2 * k), 0, 1), G(lit, 2.2 * k)


def colour(c):
    k, l, mt = c.k, c.l, c.mt; field, rnd, edge, wheat, tree, high, scarp, path, flower, spread, roll, way = (c.at(q) for q in ('field', 'rnd', 'edge', 'wheat', 'tree', 'high', 'scarp', 'path', 'flower', 'spread', 'roll', 'way'))
    n1, n2, n3 = c.noise(.03, 52, 4), c.noise(.12, 53, 5), c.noise(.6, 54, 3, 1.0, 2.2); c.cs = cs = shadow(c); hill = ramp(G(mt, 2 * k), .08, .35)
    l2 = np.clip(np.interp(l, *zip(*LV)) * (1 + .07 * n1 + .06 * n2) - np.clip(c.gully, 0, 1) * .06, 0, 1).astype(np.float32); l3 = l2 * (1 - .34 * cs)
    Y = grad(l3, [(0, '#1c2930'), (.20, '#2e3f3a'), (.38, '#4d5829'), (.56, '#727b33'), (.70, '#979a4a'), (.86, '#c4bd76'), (1, '#eae2b8')])          # 草
    Y = mix(Y, Y * hexc('#9db083') * 1.40, np.clip(ramp(n1 + n2 * .4, .1, 1.1) * .50, 0, 1)); Y = mix(Y, Y * hexc('#d8b884') * 1.28, np.clip(ramp(-n1 + n2 * .5, .3, 1.4) * .50, 0, 1))
    Y = mix(Y, lum(Y)[..., None] * np.float32([1.04, 1.02, .80]), np.full(l.shape, .26, np.float32))          # 收一点鲜，收尾那步还会再提
    H = grad(l3, [(0, '#2a2f2c'), (.22, '#424330'), (.40, '#686238'), (.56, '#8d8344'), (.74, '#b5a75f'), (1, '#e8dcb0')]); H = H * (1 + n3 * .07)[..., None]; Y = mix(Y, H, high * .88)          # 西北高原：黄绿的矮草，风吹出一道道纹
    R = grad(l3, [(0, '#1d2833'), (.25, '#34444f'), (.40, '#4b5a5e'), (.54, '#737a64'), (.70, '#a39f80'), (1, '#e6dfc6')]); Y = mix(Y, R, hill * (1 - tree) * .9)          # 山：背光面是影子蓝，朝光面露出石头
    crop = [('#4a5a2b', '#66773a', '#97a354'), ('#58642d', '#7c8540', '#b0b064'), ('#3c5029', '#546b36', '#7f934e'), ('#6d5f36', '#93804b', '#c0ab74')]; F = Y
    for i, q in enumerate(crop): F = mix(F, grad(l3, [(0, '#23302c'), (.30, q[0]), (.58, q[1]), (.86, q[2]), (1, '#eeeac0')]), ((rnd * 1.92 >= i * .25) & (rnd * 1.92 < (i + 1) * .25 + (i == 3))) * 1.)
    W_ = grad(l3, [(0, '#4a3e2c'), (.26, '#77653d'), (.42, '#a6864a'), (.55, '#cba45c'), (.70, '#dfbd7c'), (1, '#f8e6b8')]); F = mix(F, W_ * (1 + n3 * .05)[..., None], ramp(wheat, .3, .6)); F = F * (1 - .30 * (1 - ramp(edge, .06, .20)))[..., None]; Y = mix(Y, F, field * .95)
    T = grad(np.clip(l3 * 1.0, 0, 1), [(0, '#17231f'), (.28, '#263823'), (.50, '#3e522b'), (.74, '#6f7f3f'), (1, '#b4b870')]); Y = mix(Y, T, tree * .92)
    Y = mix(Y, Y * hexc('#7c97bd') * 1.30 + hexc('#4b5f73') * .16, cs * .80); Y = mix(Y, Y * hexc('#8b8a78') * 1.1, scarp * .55); Y = mix(Y, hexc('#a8996c') * (.50 + .5 * l3)[..., None], path * .42)          # 影子发蓝；土路细、断断续续、压暗，免得读成关系线
    for p in c.L['people'].values(): Y = mix(Y, Y * hexc('#5f7050') * 1.25, np.clip(c.spot(p[0], p[1] - 1.2, 6.2, 5.6, 3) * .75, 0, 1))          # 头像脚下压到暗草色
    c.flower = flower; return dict(land=Y, own=spread, light=l3)


def water(c, C):
    """弯河：映着天的蓝，中间几道亮，两岸一线暗。外海这一国看不见"""
    s1, s2 = c.haze(.05, 55, 4, .5, 2.4), c.haze(.14, 56, 3, .6, 2.4); wat = np.clip(c.riv * 1.25, 0, 1) * ramp(c.at('spread'), .10, .55) * (1 - G(c.town * 1., .5 * c.k)) * c.land; w = grad(np.clip(.42 + .20 * s1 + .13 * s2 - .25 * c.cs, 0, 1), [(0, '#2c4a66'), (.35, '#4a789c'), (.62, '#80abc8'), (.85, '#cbdfe8'), (1, '#f3f6f0')]); bank = np.clip(G(wat, 1.5 * c.k) - wat, 0, 1) * c.land; C = C * (1 - bank * .75)[..., None]; g = lum(w)[..., None] * .55; return mix(C, mix(np.repeat(g, 3, -1), w, np.clip(c.own_paint * 1.3, 0, 1)), wat * .95), wat


def city(c, B):
    """大教堂的布褶最亮，圣像其次；修道院压暗压冷一档。按材质的颜色认：材质带一点颜色起伏，门槛要宽，再把小洞补上，不然提亮会变成一粒粒白点"""
    k = c.k; dc = c.D['Diffuse Color']; me = c.is_city('laterano'); near = lambda h, t: cv2.morphologyEx(((np.abs(dc - hexc(h) ** 2.2).max(-1) < t) & me).astype(np.float32), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); drape = G(near('#f6f1e6', .06), .5 * k); saint = np.clip(G(near('#eef1ee', .05), .5 * k) - drape, 0, 1); l = lum(B)
    fold = np.clip((l - G(l, 5 * k)) * 1.7 + (l - G(l, 1.6 * k)) * .9, -.24, .12) * drape; B = B * (1 + .10 * drape + .10 * saint + fold)[..., None]; B = B - (np.clip(-fold, 0, 1) * .5)[..., None] * np.float32([.55, .40, .10])          # 布褶的凹处压暗、带一点蓝，褶子才立得起来
    B = B * (1 - .42 * np.clip(G(saint, 3.5 * k) * 1.8, 0, 1) * (1 - saint) * me)[..., None]          # 圣像背后压暗一圈，翅膀不和白墙糊在一起
    blue = np.clip((B[..., 2] - B[..., 0]) * 2.6 - .25, 0, 1) * me * (1 - saint) * (1 - drape); B = mix(B, l[..., None] * hexc('#6f93b8') * 1.75, blue * .55)          # 蓝屋顶收一点鲜，往卡里的灰蓝靠
    am = c.is_city('ambrosius'); return np.where(am[..., None], B * np.float32([.93, .95, 1.02]), B)


def air(c, C):
    """远处一层淡蓝；画面右上、右下角各一朵边缘清楚的白云，盖住颜色退成灰的地方，云影已经落在地上"""
    k, u, v = c.k, c.u, c.v; far = 1 - ramp(c.my, 412, 450); C = mix(C, hexc('#8fa6b8') * .92, far * .26 * c.own_paint)
    m = np.zeros((c.h, c.w), np.float32); lit = m.copy()
    for i, (x, y, a, b) in enumerate(CLOUD): p, q = puffs(c, x, y, a, b, 70 + i); lit = np.where(p > m, q, lit); m = np.maximum(m, p)
    drop = cv2.warpAffine(G(m, 7 * k), np.float32([[1, 0, -26 * k], [0, 1, 58 * k]]), (c.w, c.h), borderMode=cv2.BORDER_REPLICATE); C = mix(C, C * hexc('#6f87a6') * 1.1, drop * .66 * (1 - m)); c.cloud, c.clit = m, lit
    c.pre = C
    return C, np.clip(np.maximum(far * .2, m * .5), 0, 1)


def finish(c, C):
    """和 compose.py 收尾那几步一样的提亮、提鲜，用来得到没上笔触的目标色"""
    ow = c.own_paint; C = np.clip(mix(c.full('#0a0f13'), C, np.clip(c.fade, 0, 1) ** 1.5), 0, 1); lc = lum(C)[..., None]; C = np.clip(lc + (C - lc) * (1 + .11 * np.maximum(ow, G(c.town * 1., 2 * c.k)))[..., None], 0, 1); C = C + (ramp(C, .0, .86) - C) * .30; return np.clip(1 - (1 - np.clip(C, 0, 1)) ** (1.10 + .14 * ow[..., None]), 0, 1).astype(np.float32)


def after(c, C):
    """白花：一粒一粒点上去，厚涂之后再点，免得被大笔抹掉。白云也在这里：四角会被压暗，先把压暗的量除掉，云才是白的"""
    k = c.k; t = c.town.astype(np.float32); n_ = lambda q: 2 * round(q * k) + 1; ring = np.clip(G(cv2.dilate(t, np.ones((n_(3), n_(3)), np.uint8)), .8 * k) - cv2.erode(t, np.ones((n_(.5), n_(.5)), np.uint8)), 0, 1); C = mix(C, finish(c, c.pre), ring * .85)          # 细笔会从白墙边上戳出去，留下一排梳齿：贴着城的一圈换回没上笔触的底
    r = np.random.default_rng(8); m = np.zeros((c.h, c.w), np.float32)
    f = c.flower * (1 - .92 * c.spot(743.5, 455.5, 11.5, 9.5, 4)) * (1 - c.town)          # 墓园里的花在模型里，这里让开
    f = f * (1 - np.clip(c.wat * 2, 0, 1)) * c.land; n = c.noise(.35, 57, 4); p = f * ramp(n + c.noise(1.3, 58, 2) * .4, .30, 1.2); ys, xs = np.nonzero(p[::2, ::2] > .12); i = r.permutation(len(xs))[:6500]; q = p[::2, ::2][ys[i], xs[i]]; keep = r.random(len(i)) < q * 1.1; N = int(keep.sum())
    for x, y, a in zip(xs[i][keep] * 2 + r.uniform(-1.5, 1.5, N), ys[i][keep] * 2 + r.uniform(-1.5, 1.5, N), r.uniform(.45, 1.35, N)): cv2.ellipse(m, (int(x * 16), int(y * 16)), (int(1.15 * a * k * 16), int(.75 * a * k * 16)), 0, 0, 360, 1., -1, cv2.LINE_AA, 4)
    C = mix(C, hexc('#f1eee2') * (1 - .30 * c.cs)[..., None], np.clip(m, 0, 1) * .74 * np.clip(c.own_paint, 0, 1))
    lit = np.clip(c.clit + .075 * c.haze(.035, 61, 4, .8, 2.) + .03 * c.haze(.16, 62, 3, .6, 2.), 0, 1); w = grad(lit, [(0, '#6f8aab'), (.25, '#93a9c2'), (.45, '#bccad6'), (.62, '#e4e6e2'), (.80, '#f7f3ea'), (1, '#fffdf6')]); vg = np.clip(1 - .40 * (((c.u - .5) / .66) ** 2 + ((c.v - .48) / .66) ** 2) ** 1.7, .25, 1); return mix(C, w / vg[..., None] * .90, c.cloud * .98)

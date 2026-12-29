"""萨尔贡自己的地貌：大河上游、城脚整平、沙丘、露石头的荒原、三片草野、田、山以东的雨林、南边的焦沙和盐碱。山、江、海岸、版图不动。
返回的层：lee 沙丘背阴面，crest 丘脊亮边，stone 石头，grass 草野，field 河边的田，wood 雨林，crown 树冠的高低，scorch 焦沙，salt 盐碱，wet 河边的湿沙。范围都是 0～1"""
import json, pathlib, numpy as np
J = json.loads((pathlib.Path(__file__).parent / 'nation.json').read_text()); CITY = J['cities']
UP = [(386, 503, .15), (384, 512, .6), (383, 520, .95), (378, 537, 1.05), (375, 546, 1.1), (366, 555, 1.2), (360, 561, 1.35), (354, 570, 1.4), (350, 577, 1.4), (346, 584, 1.4), (341, 586, 1.4), (335, 586, 1.4)]          # x、y、半宽
DOWN = [(336, 585), (324, 592), (311, 601), (298, 613), (288, 624), (281, 638), (275, 655), (265, 677), (259, 688)]
FLAT = dict(menat=(6.5, 1.0), chijiao=(6.4, .95), aersa=(6.6, .85), akahula=(6.5, .95), shaer=(5.9, 1.05))          # 城脚整平到多高、范围是半径的几倍；沁礁脚下有个现成的坑，不填
CLIFF = [(461, 602), (465, 590), (471, 583), (484, 579), (494, 577)]          # 阿卡胡拉断崖的背后：把山坡接上去，最多比原来高 4


def before(g):
    """上游走的低谷比地砖低四格，河到城下会掉进沟里：只沿河两岸垫高，垫到和地砖差不多平，高出原来不超过 4"""
    c = g.path([(x, y) for x, y, _ in UP]); z = 6.3 + .7 * g.ramp(-g.yy, -556, -520); w = 1 - g.ramp(c, 5, 15); g.H = np.where(g.H < z * g.V, g.H + (z * g.V - g.H) * w, g.H); g.river(UP)


def dunes(g, mask, seed=41, tries=6000):
    """新月形沙丘：风从北来，迎风坡缓，背风的凹面朝南，自己罩着一道褐影；挨得近的连成弯弯的一串。
    起伏做得很矮：坡一陡，厚涂的笔就顺坡往下拉，丘脊会毛成一排刺；明暗交给 paint.py。返回（背阴面, 丘脊的亮边）"""
    r = np.random.default_rng(seed); lee, top, H = np.zeros_like(g.H), np.zeros_like(g.H), np.zeros_like(g.H); done = []; x1, y1 = g.X0 + g.w * g.res, g.Y0 + g.h * g.res; wob = g.noise(.12, seed + 3, 3)
    for _ in range(tries):
        x, y = r.uniform(236, 540), r.uniform(436, 706); R = r.choice((3.4, 5.0, 7.0, 9.5), p=(.30, .32, .24, .14)) * r.uniform(.85, 1.15); a = r.normal(-.22, .16)
        if not (g.X0 < x < x1 and g.Y0 < y < y1): continue
        m = lambda X, Y: mask[int(np.clip((Y - g.Y0) / g.res, 0, g.h - 1)), int(np.clip((X - g.X0) / g.res, 0, g.w - 1))]
        if min(m(x, y), m(x - R, y), m(x + R, y), m(x, y + R * .6), m(x, y - R * .6)) < .42 or any(np.hypot((x - q[0]) / 1.25, y - q[1]) < (R + q[2]) * .66 for q in done): continue
        done.append((x, y, R)); u0, u1, v0, v1 = (int(np.clip(z, 0, n)) for z, n in ((((x - 2 * R) - g.X0) / g.res, g.w), (((x + 2 * R) - g.X0) / g.res, g.w), (((y - 2 * R) - g.Y0) / g.res, g.h), (((y + 2 * R) - g.Y0) / g.res, g.h))); w = (slice(v0, v1), slice(u0, u1))
        dx, dy = (g.xx[w] - x) / R, (g.yy[w] - y) / R; c, s_ = np.cos(a), np.sin(a); p, q = (dx * c + dy * s_) / 1.35, -dx * s_ + dy * c; n = wob[w] * .16; A = 1 - np.hypot(p, q + n * .5); B = 1 - np.hypot(p / 1.02, (q - .62) / .92 + n)          # A 整个沙丘，B 背风挖掉的凹面；B 的边就是丘脊
        body = g.ramp(A, 0, .55); inn = g.ramp(B, -.012, .02) * g.ramp(A, .0, .12); lee[w] = np.maximum(lee[w], inn * (1 - g.ramp(B, .04, .52)) ** 1.2 * mask[w]); top[w] = np.maximum(top[w], (1 - inn) * np.exp(-np.maximum(-B, 0) / .10) * g.ramp(A, .03, .20) * mask[w]); H[w] = np.maximum(H[w], body * (1 - inn * .8) * R * .085)
    g.H = g.H + H * mask * g.land; print('沙丘', len(done)); return lee, top


def crowns(g, mask, f, high, seed, big=.42):
    """树冠：一团一团鼓起来，挤在一起"""
    def fn(acc, dx, dy, r, s): t = np.sqrt(np.maximum(big * (.55 + .7 * r) - (dx * dx + dy * dy), 0)) * (.75 + .5 * r); return [t] if acc is None else [np.maximum(acc[0], t)]
    t = g.cells(fn, f, seed)[0]; g.H = g.H + t * mask * high * g.S; return t


def shape(g):
    xx, yy, ramp, noise, blur = g.xx, g.yy, g.ramp, g.noise, g.blur; n1, n2 = noise(.030, 31, 4), noise(.09, 32, 4); g.land = g.land * 1.; river = np.minimum(g.path([(x, y) for x, y, _ in UP]), g.path(DOWN)); hill = ramp(g.hill, .06, .35); mine = np.maximum(ramp(g.blur(g.own, .5), .45, .95), ramp(yy + n1 * 7 + n2 * 2, 512, 532))          # 只动自己的地，邻国一点不碰
    # 雨林：山以东一整片，边缘一团一团咬进来；山的东坡也长满，西坡只到半山
    line = 452 + (yy - 600) * -.10 + n1 * 11 + n2 * 4 - 7 * g.spot(462, 560, 22, 30) - 9 * g.spot(454, 602, 16, 20); wood = ramp(xx, line - 1.5, line + 2.5) * ramp(yy + n1 * 8, 516, 528) * g.land
    delta = g.spot(268, 672, 26, 24) * ramp(n1 + n2 * .6, -.35, .15) * ramp(yy, 645, 660) * g.land * (1 - wood); patch = ramp(noise(.07, 35, 4) + .55 * g.spot(336, 664, 20, 11) - .62, 0, .3) * ramp(g.spot(336, 664, 26, 15), .25, .6) * ramp(yy, 640, 655) * (1 - ramp(xx, 330, 352)) * g.land          # 阿尔萨兰南边也有一小片雨林
    (ax, ay), ar = CITY['aersa']['at'], CITY['aersa']['r']; camp = ramp(np.hypot(xx - ax, yy - ay) / ar + n2 * .10, 1.02, 1.30); patch = patch * camp          # 营地脚下是沙，绿的只留它自己搭的那几块草
    # 草野：河两岸、山的西脚、三角洲边上
    bank = 1 - ramp(river + n1 * 3 + n2 * 2, 7, 15); foot = ramp(xx + n1 * 9, 388, 402) * (1 - ramp(xx, line - 6, line + 2)) * ramp(yy + n1 * 7, 540, 556) * (1 - ramp(yy + n1 * 8, 622, 642)); grass = np.clip(np.maximum(bank, foot * ramp(n2 + n1 * .5, -.55, .10)) + delta * .5, 0, 1) * (1 - hill * .75) * (1 - wood) * g.land * mine * camp
    (cx, cy), R = CITY['menat']['at'], CITY['menat']['r']; q = np.hypot(xx - cx, yy - cy) / R; field = np.clip((1 - ramp(q + n1 * .10 + n2 * .05, 1.18, 1.42)) + (1 - ramp(river + n1 * 2.5, 5, 9)) * ramp(yy, 560, 575) * (1 - ramp(yy, 622, 632)), 0, 1) * (1 - hill) * (1 - wood) * g.land * ramp(q + n2 * .06, .76, .98); grass = grass * ramp(q + n2 * .06, .76, .98)          # 城里露出来的地是浅沙，田在城外
    # 焦沙：x 300 以东、y 665 以南
    scorch = ramp(yy + n1 * 9, 655, 678) * ramp(xx + n1 * 8, 296, 318) * (1 - wood); salt = scorch * ramp(noise(.11, 37, 4), .22, .42) * (1 - hill) * ramp(yy, 662, 672)
    open_ = mine * g.land * (1 - hill) * (1 - wood) * (1 - np.clip(grass * 1.3, 0, 1)) * (1 - np.clip(field * 1.5, 0, 1))
    near = np.ones_like(xx)
    for n, c in {**CITY, **J.get('hamlets', {})}.items():
        near *= ramp(np.hypot(xx - c['at'][0], yy - c['at'][1]) / c['r'], .9, 1.35)
    west = 1 - ramp(xx + n1 * 10 - 22 * ramp(-yy, -530, -505), 312, 330); south = ramp(yy + n1 * 5, 618, 630) * ramp(xx, 330, 345); stony = np.clip(g.spot(266, 624, 34, 40) + g.spot(410, 536, 56, 20) + g.spot(300, 484, 60, 12) * .6 + ramp(n1, .35, .8) * .6, 0, 1)
    dn = open_ * near * np.clip(west * (1 - stony * .9) + south * .9 + scorch * .5, 0, 1); lee, crest = dunes(g, dn)
    g.H = g.H + dn * np.sin((g.X * .35 + g.Y * .93 + noise(.06, 45, 3) * 4) * 5.2) * .035 * g.S          # 最近一层的沙纹
    # 露石头的荒原：碎石、矮石台，不抬地
    bare = open_ * near * np.clip(stony + .25, 0, 1) * (1 - dn * .8); st = ramp(noise(.13, 51, 5, True), .74, .90) * ramp(n1 + n2 * .7, -.3, .5) * bare; st = blur(st, .22 * g.S); g.H = g.H + st * (1.0 + noise(.6, 52, 3) * .5) * 1.05 * g.S
    def peb(acc, dx, dy, r, s): t = np.maximum(.10 * r ** 3 - (dx * dx + dy * dy), 0) ** .5; return [t] if acc is None else [np.maximum(acc[0], t)]
    p = g.cells(peb, .75, 53)[0] * np.clip(bare * 1.4 + hill * .4 + scorch * .3, 0, 1) * g.land * mine * (1 - wood) * near; g.H = g.H + p * 2.6 * g.S; stone = np.clip(np.maximum(st, ramp(p, .02, .08)), 0, 1)
    # 树：雨林是连成片的树冠，间着更高的；草野和河边零星几棵
    clear = np.ones_like(xx)
    for q_ in J['people'].values(): clear *= ramp(np.hypot(xx - q_[0], yy - q_[1]) + n2 * 1.2, 4.6, 6.6)          # 人站的地方树冠分开一圈，露出林底
    full = np.clip(wood + delta * .8 + patch, 0, 1) * ramp(river, 2.2, 3.2); c1 = crowns(g, full * clear, 1.15, .50, 61, .50); c2 = crowns(g, full * clear * ramp(noise(.10, 62, 3), .0, .35), .66, .70, 63, .40)
    few = np.clip(grass * ramp(noise(.16, 64, 4), .18, .42) * .9 + field * ramp(noise(.20, 65, 3), .30, .50), 0, 1) * (1 - full) * ramp(river, 2.4, 3.4) * near ** .3; c3 = crowns(g, few, 1.35, .95, 66, .36)
    crown = np.clip(np.maximum(np.maximum(c1 * full, c2 * full * ramp(noise(.10, 62, 3), .0, .35) * 1.25), c3 * few) * clear, 0, 1); tree = np.clip(np.maximum(full, ramp(c3 * few, .12, .3)), 0, 1); wet = (1 - ramp(river + n2 * .5, 2.2, 4.2)) * g.land
    # 地面底色：只管渲染时的明暗和单看一座城时的样子，成品的颜色在 paint.py
    C = np.empty(g.C.shape, np.float32); C[:] = np.array([.79, .67, .58]) ** 2.2
    for m, q_ in ((stone * .8, (.55, .42, .34)), (hill * .8, (.58, .44, .35)), (grass * .8, (.46, .48, .28)), (field * .7, (.36, .36, .22)), (scorch * .7, (.74, .50, .30)), (tree, (.28, .42, .27)), ((1 - clear) * full, (.17, .20, .12)), (np.clip(g.riv, 0, 1), (.15, .40, .41))): C = C + (np.array(q_, np.float32) ** 2.2 - C) * np.clip(m, 0, 1)[..., None]
    w = np.maximum(g.own, ramp(yy, 508, 530))[..., None]; g.C = g.C + (C - g.C) * w
    return dict(lee=lee, crest=crest, stone=stone, grass=grass, field=field, wood=wood, tree=tree, crown=crown, scorch=scorch, salt=salt, wet=wet, hole=(1 - clear) * full, sand=dn)


def after(g):
    for n, (h, f) in FLAT.items():
        if n not in CITY: continue
        (x, y), r = CITY[n]['at'], CITY[n]['r']; d = np.hypot(g.xx - x, g.yy - y) / r + g.noise(.09, 61, 3) * .05; w = 1 - g.ramp(d, f, f + .22); g.H = g.H + ((h - 1.2 * np.clip(g.riv, 0, 1)) * g.V - g.H) * w
    c = g.path(CLIFF); (x, y), r = CITY['akahula']['at'], CITY['akahula']['r']; out = g.ramp(np.hypot((g.xx - x) * 1., (g.yy - y) * 1.) / r, .80, .98); up = np.exp(-(c / 7.5) ** 2) * out * g.ramp(g.d, 1, 6); g.H = g.H + np.clip(12.2 * g.V - g.H, 0, 4 * g.V) * up
    return {}

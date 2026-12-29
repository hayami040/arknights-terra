"""哥伦比亚自己的地貌，照 docs/near-art/columbia.md 第 4 节：中部的几片小湖和细河（只在近景，地面不挖低），西部干裂荒地和矮灌木，东部砂岩横纹、窄谷、龟裂纹和林带，最南两格压平成低地荒漠。
山的位置、海岸、版图不动。湖和河都是贴着地面画的层，不改水陆。"""
import numpy as np, cv2
# 湖：每处切成两三片，(x, y, 半宽, 半高)，单片长边不超过 10 个单位
PONDS = [(340.0, 254.4, 3.7, 3.9), (347.6, 256.0, 3.0, 4.3), (343.6, 260.2, 1.9, 1.1),
         (351.0, 303.4, 3.6, 4.9), (359.0, 301.6, 3.4, 3.2), (357.6, 308.6, 3.9, 1.7),
         (350.8, 320.4, 3.5, 4.0), (357.8, 323.0, 2.7, 3.2)]
# 河：一条主河把湖串起来，两条更细的汇进来；半宽都不到 1
RIVERS = [([(343, 261), (345.5, 267), (344.6, 273), (348, 280), (349.4, 288), (352.6, 294), (353, 299)], .62),
          ([(353.4, 308), (354.6, 312), (352.6, 316)], .62), ([(353, 325), (350, 331), (347.2, 338), (348.6, 346), (353.4, 351), (356.4, 356.5)], .66),
          ([(334, 331), (338.6, 327.4), (342.8, 326), (347.6, 321.6)], .42), ([(399, 317), (391, 315.6), (384, 319.6), (376, 317.4), (368, 321.4), (360.4, 320.4)], .40)]
CANYON = [(399, 243), (407, 247), (415, 244.4), (424, 248), (433, 245.6), (443, 249), (452, 247.4)]


def before(g):
    """骸骨荒原两格周围是乱石，书里是低地荒漠：格子里压平"""
    m = np.maximum(np.clip(g.own, 0, 1) * (g.yy > 382), g.spot(374, 393, 14.5, 9.5, 6) * g.ramp(g.d, 1.5, 5)); m = g.blur(m, .5);          # 骨架四周多压平一圈，像从荒漠里露出来的
    keep = 5.6 * g.V + g.noise(.05, 5, 3) * .5 * g.S; g.H = g.H + (keep - g.H) * np.clip(m * 1.15, 0, 1); g.mt = g.mt * (1 - np.clip(m * 1.2, 0, 1)); g.layers['bone'] = np.clip(m * 1.1, 0, 1)


def shape(g):
    xx, yy, S, ramp, noise, own, land, hill = g.xx, g.yy, g.S, g.ramp, g.noise, g.own, g.land, g.hill; bone = g.layers['bone']; flat = 1 - ramp(hill, .05, .3)
    # 颜色往国境外漫两格（一格约 17），别国的格子不沾
    out = cv2.distanceTransform((own < .5).astype(np.uint8), cv2.DIST_L2, 5) * g.res; import json, nation; ids = json.load(open(nation.ROOT / 'out/terra_ids.json')); me = ids.index('columbia') + 1; other = g.blur(((g.nat > 0) & (g.nat != me)) * 1., .8); wild = .80 * np.clip(1 - ramp(out + noise(.05, 11, 4) * 8, 5, 33), 0, 1) * (1 - ramp(other, .25, .7)) * (1 - ramp(g.blur(((g.nat > 0) & (g.nat != me)) * 1., 7), .10, .38)); gap = g.spot(410, 283, 22, 26, 4); wild = np.maximum(np.maximum(wild, own), gap * (1 - ramp(other, .25, .7)) * .95)          # 特里蒙东边那个缺口是无主荒地，三面都是本国，照本国画
    n0 = noise(.028, 12, 4); west = 1 - ramp(xx + n0 * 13 - ramp(yy, 330, 350) * 16, 316, 338); east = ramp(xx + n0 * 13 - (yy > 300) * 14, 398, 416)
    # 湖
    q = np.full(g.H.shape, 9., np.float32); wob = noise(.11, 13, 4) * .30 + noise(.34, 14, 3) * .13
    for x, y, a, b in PONDS: q = np.minimum(q, np.hypot((xx - x) / a, (yy - y) / b) - 1)
    pond = ramp(-(q + wob), -.05, .10); wet = 1 - ramp(q + wob, .0, 1.15)
    # 河：弯、断续
    st = np.zeros_like(q); bank = np.zeros_like(q); wx = noise(.20, 15, 3) * 1.1
    for P, w in RIVERS:
        d = g.path(P) + wx * .5; ww = w * (.75 + .5 * ramp(noise(.10, 16, 3), -.5, .7)); st = np.maximum(st, ramp(ww - d, -.10, .28) * (.35 + .65 * ramp(noise(.055, 17, 3) + .30, -.25, .15))); bank = np.maximum(bank, 1 - ramp(d, .4, 3.2))
    st = st * (1 - pond) * land; sm = g.blur(g.H, 2.2); g.H = g.H + (sm - .30 * S - g.H) * np.clip(pond + st * .8, 0, 1) * flat; wet = np.clip(np.maximum(wet, bank * .75) * flat, 0, 1)
    # 东部：砂岩台阶和窄谷
    stone = np.clip(hill * 1.3, 0, 1) * east * (yy < 285) * wild; s2 = g.blur(g.H, .7 * S); step = 1.25 * S; f = s2 / step + noise(.07, 18, 3) * .5; fr = f - np.floor(f); led = (np.floor(f) + ramp(fr, .55, .95) - noise(.07, 18, 3) * .5) * step; g.H = g.H + (led - g.H) * stone * .62
    cd = g.path(CANYON) + noise(.16, 19, 4) * 1.7; can = (1 - ramp(cd, .5, 1.9)) * land; g.H = g.H - can * 2.6 * S * (.5 + .5 * ramp(noise(.05, 20, 2), -.4, .2))
    # 龟裂纹：只在东西两侧的平地上，成片出现
    def vor(acc, dx, dy, r, s):
        e = np.sqrt(dx * dx + dy * dy)
        if acc is None: return [e, np.full_like(e, 9.)]
        a, b = acc; return [np.minimum(a, e), np.minimum(np.maximum(a, e), b)]
    a, b = g.cells(vor, .72, 21); crack = (1 - ramp(b - a, .02, .16)) * ramp(noise(.30, 28, 3), -.45, .35) * ramp(noise(.035, 22, 3) + .10 * east, .16, .46) * np.maximum(east * .95, west * .75) * flat * own * (1 - bone); g.H = g.H - crack * .12 * S
    # 西部：浅浅的干水沟、散石
    wash = ramp(noise(.045, 23, 5, True, a=.35, sx=.7, sy=1.5), .84, .94) * west * flat * wild; g.H = g.H - wash * .30 * S
    # 灌木和林子：矮灌木一团团散在西边和东边；湖边一圈湿林；最东边一条窄林带
    belt = g.spot(457, 262, 5.6, 15, 4) * ramp(noise(.09, 24, 3), -.55, -.1); wood = g.trees(np.clip(belt * 2.2 * land, 0, 1), (), 79, 1.35) if True else 0
    grove = g.trees(np.clip((wet * .85 + ramp(hill, .15, .5) * .42 * (1 - east * .7) * (1 - west * .5)) * wild * (1 - bone) * (1 - pond) * (1 - st), 0, 1), (land,), 83, .85)
    def dot(acc, dx, dy, r, s): t = np.sqrt(np.maximum(.078 * r ** 2.2 - (dx * dx * (1 + r) + dy * dy * (2 - r)), 0)); return [t] if acc is None else [np.maximum(acc[0], t)]
    bu = g.cells(dot, .52, 84)[0]; bm = np.maximum(west, east * .8) * wild * (1 - bone) * (1 - pond) * (.25 + .75 * ramp(noise(.04, 25, 3), -.3, .4)) * land; g.H = g.H + bu * bm * 1.9 * S; bush = ramp(bu * bm, .02, .10)
    # 骸骨荒原：顺风的沟槽、几道风蚀岩
    gv = noise(.10, 26, 4, True, a=.5, sx=.35, sy=1.8); g.H = g.H + bone * (gv - .5) * .9 * S; rock = g.rocks(bone * (1 - g.spot(374, 392.5, 10, 9, 4)), 27, .5)
    # 城脚下把冒头的小丘削平，免得地块被土埋掉一角（只在城的圈里，圈外不动）
    for n, q in {**g.L['cities'], 'barron': g.L['hamlets']['barron'], 'lanka': g.L['hamlets']['lanka']}.items():
        if n == 'bones': continue
        x, y, r = *q['at'], q['r']; ix = lambda a, b: g.H[int(np.clip((b - g.Y0) / g.res, 0, g.h - 1)), int(np.clip((a - g.X0) / g.res, 0, g.w - 1))]; lv = float(np.percentile([ix(x + r * f_ * np.cos(t), y + r * f_ * np.sin(t)) for t in np.linspace(0, 6.28, 16) for f_ in (.3, .6, .9)], q.get('sit', 70))); dd = np.hypot(xx - x, yy - y) / r; g.H = g.H - np.maximum(g.H - lv + (.22 if n == 'base359' else .05), 0) * (1 - ramp(dd, .98, 1.22))
    return dict(wild=wild, west=west, east=east, bone=bone, pond=pond, wet=wet, stream=st, stone=stone, can=can, crack=crack, wash=wash, wood=wood, grove=grove, bush=bush, rock=rock)

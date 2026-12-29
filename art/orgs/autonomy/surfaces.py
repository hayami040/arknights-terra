"""活动室的料子：墙（石头、灰缝、抹灰、剥落、毛石墙脚）、木板、木头断面、粗布、织毯、木雕的脸。都是算出来的，没有用官方图的像素。
每样出三种图：颜色、高低、（墙另有）粗糙。room.py 拿高低图把墙真的顶起来，火光擦过去才有影子。
用法：art/r.sh art/orgs/autonomy/surfaces.py [墙] [炉] [木] [布] [脸]      什么都不写就是全部
产物：out/orgs/autonomy/tex/"""
import math, pathlib, sys
import cv2, numpy as np
from scipy.spatial import cKDTree
OUT = pathlib.Path(__file__).resolve().parents[3] / 'out/orgs/autonomy/tex'; OUT.mkdir(parents=True, exist_ok=True)
PPU = 240                                                                        # 1 个单位（设计稿 100 像素）画多少像素
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32)
mix = lambda a, b, m: a + (b - a) * np.asarray(m, np.float32)[..., None]
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def fbm(h, w, cell, seed, o=5, gain=.5, aspect=1.):
    """平滑的随机花纹，大约 -1～1；cell 是一个起伏多少像素，aspect 是横向拉长几倍"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for k in range(o):
        cx, cy = max(cell * aspect / 2 ** k, 1.), max(cell / 2 ** k, 1.); gx, gy = int(w / cx) + 4, int(h / cy) + 4; g = r.uniform(-1, 1, (gy, gx)).astype(np.float32)
        M = np.array([[cx, 0, -cx * r.uniform(.5, 1.5)], [0, cy, -cy * r.uniform(.5, 1.5)]], np.float32); out += a * cv2.warpAffine(g, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); t += a * a; a *= gain
    return out / math.sqrt(t) * 1.75
def facets(h, w, cell, seed, tilt=1.):
    """凿出来的小面：每一小块朝自己的方向歪一点，块和块之间是硬棱"""
    s = 3; H, W = h // s + 1, w // s + 1; r = np.random.default_rng(seed); n = int(h * w / cell ** 2) + 8; p = np.c_[r.uniform(0, w, n), r.uniform(0, h, n)]; yy, xx = np.mgrid[0:H, 0:W] * float(s); q = np.c_[(xx + fbm(H, W, cell / s, seed + 1, 3) * cell * .22).ravel(), (yy + fbm(H, W, cell / s, seed + 2, 3) * cell * .22).ravel()]; _, i = cKDTree(p).query(q); g = r.normal(0, tilt, (n, 2)); d = ((q - p[i]) * g[i]).sum(1) / cell + r.normal(0, .25, n)[i]
    return cv2.resize(d.reshape(H, W).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
def save(name, colour=None, height=None, rough=None):
    if colour is not None: cv2.imwrite(str(OUT / f'{name}_色.png'), (np.clip(colour[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8))
    if height is not None: cv2.imwrite(str(OUT / f'{name}_高.png'), (np.clip(height, 0, 1) * 65535).astype(np.uint16))
    if rough is not None: cv2.imwrite(str(OUT / f'{name}_糙.png'), (np.clip(rough, 0, 1) * 255 + .5).astype(np.uint8))
    print(name, (colour if colour is not None else height).shape[:2][::-1])


# ---------- 墙 ----------
def wall(shape):
    tall = shape == 'tall'; F = dict(x0=-90, x1=910, cx=410, floor=880, wain=786, top=62, split=300, fire=372) if tall else dict(x0=-440, x1=1880, cx=720, floor=646, wain=566, top=62, split=420, fire=514)
    X, Z = lambda x: (x - F['cx']) / 100, lambda y: (F['floor'] - y) / 100; w0, w1, lo, hi = X(F['x0']), X(F['x1']), -.2, Z(F['top']) + .7; w, h = round((w1 - w0) * PPU), round((hi - lo) * PPU); wt = Z(F['wain']); split = X(F['split'])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x = w0 + (xx + .5) / PPU; z = hi - (yy + .5) / PPU; r = np.random.default_rng(17 if tall else 11); f = lambda cell, seed, o=5, gain=.5, aspect=1.: fbm(h, w, cell * PPU, seed, o, gain, aspect)
    # —— 底下整面都是石墙：一皮一皮砌，大小不一，边是凿出来的
    fine, grit, mid, big = f(.035, 3, 3, .6), f(.012, 4, 2, .7), f(.16, 5, 5, .55), f(1.3, 6, 5); wx = f(.42, 7, 3) * .034 + f(.09, 8, 3) * .011; wz = f(.42, 9, 3) * .030 + f(.09, 10, 3) * .011
    H = np.zeros((h, w), np.float32); C = np.zeros((h, w, 3), np.float32); stone = np.zeros((h, w), np.float32); hewn = facets(h, w, .17 * PPU, 21, .9); hewn2 = facets(h, w, .06 * PPU, 22, .8)
    sand = hx('#cbb9a0') * (1 + (.05 * mid + .07 * fine + .10 * grit)[..., None]); C[:] = mix(sand, hx('#8d7c69'), step(.1, 1.3, f(.5, 23)) * .5); H[:] = .0045 * fine + .0030 * grit + .012 * mid
    tones = ['#bdab95', '#cbb8a0', '#b0a08f', '#d0b998', '#a89c8e', '#c0a785', '#d6c4ab', '#b19d87']; blocks = []
    u = wt - .35
    while u < hi + .1:
        a = r.uniform(.30, .50); e = w0 - r.uniform(0, .6)
        while e < w1:
            b = r.uniform(.46, 1.25) * (1. if a > .36 else 1.15)
            if b < .72 and a > .42 and r.random() < .5: k = r.uniform(.42, .58); blocks += [(e, u, b, a * k), (e, u + a * k, b, a * (1 - k))]          # 有的地方两块薄的叠一块厚的
            else: blocks.append((e, u, b, a))
            e += b
        u += a
    for e, u, b, a in blocks:
        c0, c1 = int(max(0, (e - .12 - w0) * PPU)), int(min(w, (e + b + .12 - w0) * PPU)); r0, r1 = int(max(0, (hi - u - a - .12) * PPU)), int(min(h, (hi - u + .12) * PPU))
        if c1 <= c0 or r1 <= r0: continue
        s = (slice(r0, r1), slice(c0, c1)); gap = r.uniform(.018, .034); px, pz = x[s] + wx[s] - e - b / 2, z[s] + wz[s] - u - a / 2; lean = r.uniform(-.05, .05); pz = pz + px * lean; rr = r.uniform(.03, .10); qx, qz = np.abs(px) - b / 2 + gap + rr, np.abs(pz) - a / 2 + gap + rr
        for sx in (-1, 1):
            for sz in (-1, 1):
                if r.random() < .30: k = r.uniform(.05, .16); qx = np.maximum(qx, (sx * px - b / 2 + sz * pz - a / 2 + k) * .72 + rr + gap)          # 缺掉的角
        d = -(np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - rr); m = step(-.004, .010, d); lift = r.uniform(.055, .105)
        dome = 1 - np.exp(-np.maximum(d, 0) / r.uniform(.022, .045)); hh = lift * dome + (px * r.uniform(-.05, .05) + pz * r.uniform(-.08, .08)) * dome + hewn[s] * .016 * dome + hewn2[s] * .005 + mid[s] * .010 + fine[s] * .0045 - step(1.05, 1.9, fine[s] + .5 * mid[s]) * .014 + grit[s] * .0015
        H[s] = H[s] * (1 - m) + np.maximum(hh, .006) * m; t = hx(tones[r.integers(len(tones))]) * r.uniform(.88, 1.10); t = t * (1 + (.09 * mid[s] + .075 * fine[s] + .06 * hewn[s] + .05 * grit[s])[..., None]); t = mix(t, hx('#7a6a59'), step(.35, 1.5, mid[s] + r.uniform(-.4, .4)) * .45); t = mix(t, hx('#c98f55'), step(.7, 1.8, f_(big, s) + mid[s] * .6 + r.uniform(-.6, .3)) * .26); t = mix(t, hx('#d6c5ab'), step(.0, .05, .05 - d) * step(-.4, .8, fine[s] + mid[s]) * .55)          # 棱边磨得发白，有的地方泛锈黄
        C[s] = mix(C[s], t, m); stone[s] = np.maximum(stone[s], m)
    lime = step(.55, 1.25, f(.55, 31, 6, .6) + .35 * mid - 6 * np.maximum(H - .05, 0)) * .75; C = mix(C, hx('#c6b6a0') * (1 + (.05 * grit + .04 * fine)[..., None]), lime); H = H * (1 - .25 * lime) + .012 * lime          # 抹缝的石灰糊到石头面上
    # —— 抹灰：盖在石头外面的一层，左边和几处已经掉了
    edge = split + .55 * (f(1.15, 41, 5, .55) * .55 + .35 * np.sin(z * 1.35 + 1.1)); keep = (x - edge) + .05 * mid + .022 * fine
    holes = [(X(700), hi - .95, .34, .16), (X(818), Z(300), .20, .30), (X(90), Z(690), .3, .2)] if tall else [(X(1388), Z(96), .52, .36), (X(818), Z(66), .34, .17), (X(1148), Z(556), .46, .20), (X(1010), Z(66), .20, .10), (X(1520), Z(300), .5, .8)]
    for cx, cz, a, b in holes: q = np.hypot((x - cx) / a, (z - cz) / b); keep = np.minimum(keep, (q - 1) * min(a, b) + .075 * f(.34, 43, 5, .6) + .02 * fine)
    top = step(-.004, .012, keep); under = step(-.004, .012, keep + .045 + .030 * f(.3, 44, 4))          # 面灰底下还有一层粗灰，边上露出一圈
    trowel = fbm(h, w, .10 * PPU, 45, 4, .55, 6.) * .6 + fbm(h, w, .30 * PPU, 46, 3, .5, 3.) * .5
    level = .118; Hu = level - .022 + .010 * mid + .005 * fine + .003 * grit; Ht = level + .018 * big + .0026 * trowel + .0007 * fine + .0004 * grit
    pits = step(1.6, 2.1, f(.05, 50, 3, .6) + .5 * f(.4, 51, 3)); Ht -= pits * .004
    # 细裂纹：从剥落的边和窗角、梁底往外走，越走越细
    crack = np.zeros((h, w), np.uint8); starts = [(X(1330), Z(110), 2.6), (X(1356), Z(150), 3.4), (X(850), Z(74), -1.3), (X(1168), Z(118), 2.4), (X(1318), Z(262), -.9), (X(1108), Z(545), 1.9), (X(1440), Z(420), 2.2), (X(640), Z(70), -1.8), (X(1040), Z(68), -1.2)] if not tall else [(X(700), hi - 1.1, -1.4), (X(790), Z(330), 3.0), (X(560), Z(80), -1.7), (X(330), Z(640), .3)]
    def walk(a, b, th, wide, n):
        for i in range(n):
            q = .035; th += r.normal(0, .24); c, e = a + math.cos(th) * q, b + math.sin(th) * q; p = lambda s, t: (int((s - w0) * PPU * 16), int((hi - t) * PPU * 16)); cv2.line(crack, p(a, b), p(c, e), int(255 * min(1, wide * (1 - i / n) + .15)), 1, cv2.LINE_AA, 4); a, b = c, e
            if r.random() < .05 and n > 14: walk(a, b, th + r.choice((-1, 1)) * r.uniform(.5, 1.1), wide * .6, n // 2)
    for a, b, th in starts: walk(a, b, th, r.uniform(.6, 1.), int(r.uniform(26, 52)))
    ck = G(crack.astype(np.float32) / 255, .7) * 1.25; Ht -= np.clip(ck, 0, 1) * .010
    # 颜色：暖白的灰，一块块补过的深浅，檐下和墙脚的水渍，刷淡了的四瓣花
    P = hx('#d6c6ae') * (1 + (.030 * big + .022 * mid + .018 * trowel + .014 * fine)[..., None]); P = mix(P, hx('#c9b292'), step(-.2, 1.6, f(1.1, 52, 4) + .2 * trowel) * .50); P = mix(P, hx('#e6dac6'), step(.2, 1.7, f(.9, 53, 4, .5)) * .40)
    drip = fbm(h, w, .9 * PPU, 54, 5, .6, .10); P = mix(P, hx('#a98c69'), np.clip(step(.35, 1.6, drip + .4 * big) * (step(Z(F['top']) - 1.6, Z(F['top']), z) * .55 + step(wt + .75, wt, z) * .60), 0, 1)); P = mix(P, hx('#8a7055'), step(wt + .32, wt - .02, z + .05 * mid) * .40)
    gx, gz = (x * 1.55) % 1 * 2 - 1, (z * 1.55) % 1 * 2 - 1; flower = np.zeros((h, w), np.float32)
    for cx, cy in ((0, 0), (1, 1), (-1, 1), (1, -1), (-1, -1)):
        for t in range(4): a = t * math.pi / 2 + math.pi / 4; u_ = (gx - cx) * math.cos(a) + (gz - cy) * math.sin(a); v_ = -(gx - cx) * math.sin(a) + (gz - cy) * math.cos(a); flower = np.maximum(flower, np.clip((1 - ((u_ - .34) / .25) ** 2 - (v_ / .115) ** 2) * 3.2, 0, 1))
    worn = step(-.9, 1.1, f(1.1, 55, 4, .5) + .10 * trowel); P = mix(P, hx('#bda283'), G(flower, 1.2) * worn * .26); P = mix(P, hx('#6f5a45'), np.clip(ck * 1.1, 0, .62)); P = mix(P, hx('#b8a084'), pits * .3)
    U = hx('#a98f70') * (1 + (.10 * grit + .08 * fine + .08 * mid)[..., None]); C = mix(C, U, under); H = H * (1 - under) + np.maximum(Hu, H * .6) * under; C = mix(C, P, top); H = H * (1 - top) + Ht * top; rim = step(.040, .0, np.abs(keep - .012)) * step(-.3, .6, fine + mid); C = mix(C, hx('#efe5d2'), rim * .5 * top)          # 掉了灰的边上露出新茬
    # —— 墙脚的毛石：大小不一的圆石头，缝抹得深
    dado = (z < wt - .02) & (x > split - .2); n = []
    for k in range(3):
        a = split - .4 + r.uniform(0, .3)
        while a < w1 + .4: b = r.uniform(.36, .80); n.append((a + b / 2, (k + .5) * wt / 3 * 1.02 + r.uniform(-.05, .05), b)); a += b
    p = np.array(n); s = (slice(int((hi - wt) * PPU) - 4, h), slice(None)); X_, Z_ = x[s] + wx[s] * 1.5, z[s] + wz[s] * 1.5; q = np.c_[X_.ravel() * .62, Z_.ravel()]; dist, idx = cKDTree(p[:, :2] * (.62, 1)).query(q, k=2); d = ((dist[:, 1] - dist[:, 0]) / 2).reshape(X_.shape).astype(np.float32) - .016 - .010 * step(-.5, 1, fine[s]); i = idx[:, 0].reshape(X_.shape); rs = np.random.default_rng(5); tilt = rs.normal(0, .10, (len(p), 2)); up = rs.uniform(.07, .14, len(p)); tone = np.array([hx(t) for t in ('#8d877f', '#7d7771', '#9a9389', '#86796b', '#a39a8d', '#757370')])[rs.integers(0, 6, len(p))] * rs.uniform(.86, 1.12, (len(p), 1)).astype(np.float32)
    m = step(-.003, .010, d); dome = np.sqrt(np.clip(d / .085, 0, 1)); hh = up[i].astype(np.float32) * dome + ((X_ - p[i, 0]) * tilt[i, 0] + (Z_ - p[i, 1]) * tilt[i, 1]).astype(np.float32) * dome + hewn[s] * .010 * dome + mid[s] * .009 + fine[s] * .004; seam = hx('#8f8170') * (1 + (.12 * grit[s] + .09 * fine[s])[..., None]); t = tone[i] * (1 + (.12 * mid[s] + .09 * fine[s] + .05 * grit[s])[..., None]); t = mix(t, hx('#5c544b'), step(.4, 1.5, mid[s] + .4 * big[s]) * .5); t = mix(t, hx('#b8ae9f'), step(.4, 1.3, fine[s] - .5 * mid[s]) * .25); C[s] = np.where(dado[s][..., None], mix(seam, t, m), C[s]); H[s] = np.where(dado[s], (.0045 * fine[s] + .003 * grit[s] + .006 * mid[s]) * (1 - m) + np.maximum(hh, .004) * m, H[s])
    # —— 炉子上方熏黑的一片，贴着梁一道灰
    fx = X(F['fire']); soot = np.exp(-(np.abs(x - fx - .10 * np.sin(z * 2)) / (.85 + .16 * np.maximum(z - 1.4, 0))) ** 2.4) * step(4.4, 1.3, z + .22 * f(.9, 61, 3)) * (.86 + .12 * f(.45, 62, 4)); C = C * (1 - .26 * np.clip(soot, 0, 1))[..., None] * mix(np.ones(3, np.float32), np.array([1., .95, .88], np.float32), np.clip(soot, 0, 1)); C = C * (1 - .30 * step(Z(F['top']) - .45, Z(F['top']) + .02, z + .10 * f(.4, 63, 4)))[..., None]
    rough = np.clip(.93 - .10 * stone * (1 - top) + .03 * fine, .6, 1); save(f'墙_{shape}', C, np.clip(H / .30 + .05, 0, 1), rough); save(f'墙细_{shape}', height=np.clip((H - G(H, 3.4)) / .06 + .5, 0, 1))
f_ = lambda a, s: a[s]


# ---------- 炉子正面 ----------
ARCH = dict(w=2.46, h=1.32, half=.76, spring=.60, crown=.97)                      # 炉身宽高；炉口半宽、起拱的高、拱顶的高
def arch(x):
    """炉口上沿在 x 处有多高"""
    a = ARCH; rise = a['crown'] - a['spring']; R = (a['half'] ** 2 + rise ** 2) / (2 * rise); return np.sqrt(np.maximum(R * R - np.asarray(x) ** 2, 0)) - R + a['crown']
def hearth():
    """一整面砌好的石头：炉口上面一圈楔形的拱石，两边是立着的大石，其余填小石头；靠近炉口熏黑"""
    a = ARCH; k = 400; pad = .06; w, h = round((a['w'] + pad * 2) * k), round((a['h'] + pad) * k); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x = (xx + .5) / k - a['w'] / 2 - pad; z = a['h'] + pad - (yy + .5) / k; f = lambda cell, seed, o=5, gain=.5: fbm(h, w, cell * k, seed, o, gain); r = np.random.default_rng(23)
    rise = a['crown'] - a['spring']; R = (a['half'] ** 2 + rise ** 2) / (2 * rise); cz = a['crown'] - R; full = math.asin(a['half'] / R); seeds = []; ring = R + .125
    for t in np.linspace(-full * .97, full * .97, 11): seeds.append((ring * math.sin(t), cz + ring * math.cos(t), 0))
    for s in (-1, 1):
        for z0 in (.06, .30, .52): seeds.append((s * (a['half'] + .135 + r.uniform(-.015, .015)), z0 + r.uniform(-.02, .02), 1))
        for z0 in (.02, .21, .41, .60, .79): seeds.append((s * (1.12 + r.uniform(-.03, .03)), z0 + r.uniform(-.03, .03), 2))
    u = -1.12
    while u < 1.2: seeds.append((u, 1.245 + r.uniform(-.03, .03), 2)); u += r.uniform(.24, .40)
    for u in (-1.10, -.86, .84, 1.08): seeds.append((u, 1.02 + r.uniform(-.04, .04), 2))
    p = np.array(seeds); wx, wz = f(.30, 1, 3) * .012 + f(.06, 2, 3) * .005, f(.30, 3, 3) * .011 + f(.06, 4, 3) * .005; X_, Z_ = x + wx, z + wz; dist, idx = cKDTree(p[:, :2]).query(np.c_[X_.ravel(), Z_.ravel()], k=2); far = np.linalg.norm(p[idx[:, 0], :2] - p[idx[:, 1], :2], axis=1); d = ((dist[:, 1] ** 2 - dist[:, 0] ** 2) / (2 * np.maximum(far, 1e-3))).reshape(h, w).astype(np.float32); i = idx[:, 0].reshape(h, w)
    inside = np.where(np.abs(x) < a['half'], arch(x) - z, -1).astype(np.float32); side = np.where(z < a['spring'], a['half'] - np.abs(x), -1).astype(np.float32); hole = np.maximum(np.where(z > a['spring'] - .02, inside, -1), side); near = np.where(z > a['spring'], np.hypot(x, z - cz) - R, np.abs(x) - a['half']); d = np.minimum(d - .012 - .004 * f(.05, 5, 3), near + .004); mid, fine, grit, hewn, hewn2 = f(.13, 6), f(.030, 7, 3, .6), f(.010, 8, 2, .7), facets(h, w, .13 * k, 9, .9), facets(h, w, .045 * k, 10, .9)
    m = step(-.003, .008, d); dome = 1 - np.exp(-np.maximum(d, 0) / .024); n = len(p); tilt = r.normal(0, .10, (n, 2)); up = np.where(p[:, 2] == 0, r.uniform(.11, .14, n), r.uniform(.055, .10, n)); tone = np.array([hx(t) for t in ('#b3a392', '#a29280', '#bfae9a', '#978a7d', '#b8a488', '#a69a90')])[r.integers(0, 6, n)] * r.uniform(.86, 1.10, (n, 1)).astype(np.float32)
    H = (.004 * fine + .003 * grit + .008 * mid) * (1 - m) + np.maximum(up[i].astype(np.float32) * dome + ((X_ - p[i, 0]) * tilt[i, 0] + (Z_ - p[i, 1]) * tilt[i, 1]).astype(np.float32) * dome + hewn * .013 * dome + hewn2 * .0045 * dome + mid * .007 + fine * .0032 - step(1.1, 1.9, fine + .5 * mid) * .010, .004) * m
    C = mix(hx('#9c8b77') * (1 + (.10 * grit + .08 * fine + .06 * mid)[..., None]), tone[i] * (1 + (.11 * mid + .08 * fine + .06 * hewn + .05 * grit)[..., None]), m); C = mix(C, hx('#6f6154'), step(.4, 1.5, mid + .3 * fine) * .35 * m); C = mix(C, hx('#c9baa3'), step(.045, .004, d) * step(-.3, .8, fine + mid) * .42 * m)
    soot = np.clip(np.exp(-np.maximum(near, 0) / (.055 + .13 * step(.35, 1.0, z))) * (.85 + .25 * f(.12, 12, 4)), 0, 1); C = C * (1 - .42 * soot)[..., None]; save('炉面', C, np.clip(H / .20 + .05, 0, 1)); save('炉面细', height=np.clip((H - G(H, 3.)) / .04 + .5, 0, 1))


# ---------- 木头 ----------
def wood():
    """十四条木板拼在一张图上：红是明暗，绿是管孔、裂口，蓝是节疤；另一张是高低。真按年轮切：树心在板下面某处，一圈圈被板面切开"""
    W, B, N = 3072, 256, 14; V, H = [], []
    for i in range(N):
        r = np.random.default_rng(300 + i); y, x = np.mgrid[0:B, 0:W].astype(np.float32); sway = fbm(1, W, 900, 400 + i, 3)[0] * r.uniform(6, 20); one = np.interp(np.arange(W), np.arange(W), sway).astype(np.float32); yc = (r.uniform(-60, 60) if i % 3 else r.choice((-1, 1)) * r.uniform(220, 520)); zc = r.uniform(26, 150) if i % 3 else r.uniform(200, 420); wide = r.uniform(8.5, 15)
        Y = y - B / 2 - yc - one[None] - fbm(B, W, 60, 410 + i, 3, .5, 6) * 3; Z = zc + r.uniform(-.03, .03) * (x - W / 2) + fbm(1, W, 1100, 420 + i, 2)[0][None] * 26; R = np.hypot(Y, Z) + fbm(B, W, 22, 430 + i, 4, .55, 12) * 2.6 + fbm(B, W, 3, 440 + i, 3, .6, 60) * 1.1; knots = np.zeros((B, W), np.float32); crack = np.zeros((B, W), np.uint8)
        for _ in range(r.integers(1, 4)):                                         # 节疤：年轮绕着它走
            kx, ky, kr = r.uniform(100, W - 100), r.uniform(40, B - 40), r.uniform(8, 19); d = np.hypot((x - kx) / 2.4, y - ky); R += kr * 2.4 * np.exp(-(d / (kr * 1.7)) ** 1.3); d = np.hypot((x - kx) / 1.3, y - ky) + fbm(B, W, 12, 450 + i, 3) * kr * .14; knots = np.maximum(knots, 1 - step(kr * .55, kr * 1.05, d))
        t = np.random.default_rng(460 + i); bumps = np.cumsum(t.uniform(.6, 1.6, 4000)).astype(np.float32); q = np.interp(np.maximum(R, 0) / wide, bumps - bumps[0], np.arange(4000)).astype(np.float32); ring = np.floor(q); g = q - ring; each = t.uniform(-1, 1, 4096).astype(np.float32)[ring.astype(int) & 4095]
        late = step(.45, .95, g) * (1 - step(.97, 1., g)); early = (1 - step(.03, .5, g)); fibre = fbm(B, W, 2.4, 470 + i, 2, .7, 90); streak = fbm(B, W, 16, 480 + i, 4, .55, 70); cloud = fbm(B, W, 110, 490 + i, 3, .5, 5)
        v = .55 + .13 * early - .20 * late * (.75 + .35 * each) + .035 * each + .075 * fibre + .075 * streak + .06 * cloud; v -= knots * (.30 + .10 * np.sin(q * 6.28))
        n = 1400; px, py = r.uniform(0, W, n), r.uniform(0, B, n)
        for a, b in zip(px, py): L = r.gamma(2., 7.); cv2.line(crack, (int(a * 16), int(b * 16)), (int((a + L) * 16), int((b + r.normal(0, .4)) * 16)), int(r.uniform(60, 190)), 1, cv2.LINE_AA, 4)
        for _ in range(r.integers(2, 5)):                                         # 顺着纹的干裂
            a, b, L = r.uniform(0, W), r.uniform(20, B - 20), r.uniform(120, 520); pts = []
            for k in np.linspace(0, 1, 24): b += r.normal(0, .8); pts.append((a + L * k, b))
            for k, (p0, p1) in enumerate(zip(pts, pts[1:])): cv2.line(crack, *(tuple(int(c * 16) for c in p) for p in (p0, p1)), 255, 1 + int(5 < k < 17), cv2.LINE_AA, 4)
        c = crack.astype(np.float32) / 255; V.append(np.dstack([np.clip(v, 0, 1), np.clip(c, 0, 1), knots])); H.append(np.clip(.60 + .11 * early - .06 * late + .06 * fibre + .05 * streak + .06 * cloud - .55 * c - .12 * knots, 0, 1))
    save('木', np.concatenate(V), np.concatenate(H))
    # 断面：一圈圈年轮，从树心裂开几道，外面一圈皮
    n = 768; yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32) - n / 2) / (n / 2); a = np.arctan2(yy, xx); R = np.hypot(xx + .06, yy - .04) + fbm(n, n, 130, 7, 4) * .022; r = np.random.default_rng(8); bumps = np.cumsum(r.uniform(.55, 1.5, 200)).astype(np.float32); q = np.interp(R * 30, bumps, np.arange(200)); g = q - np.floor(q); v = .66 - .26 * step(.45, .97, g) * (.7 + .5 * r.uniform(-1, 1, 400)[np.floor(q).astype(int)]) + .05 * fbm(n, n, 5, 9, 3) - .16 * step(.75, .1, R) * .6; c = np.zeros((n, n), np.float32)
    for k in range(9): t = r.uniform(-3.14, 3.14); L = r.uniform(.35, .95); d = np.abs((a - t + math.pi) % (2 * math.pi) - math.pi + .05 * np.sin(R * 14 + k)) * R; c = np.maximum(c, np.clip(1 - d / np.maximum(.013 * (1.1 - R / L), 1e-4), 0, 1) * (R < L) * (R > .04))
    bark = step(.90, .93, R + fbm(n, n, 24, 12, 3) * .012); save('断面', np.dstack([np.clip(v * (1 - .55 * bark), 0, 1), np.clip(c, 0, 1), bark]), np.clip(.6 - .08 * step(.45, .97, g) + .03 * fbm(n, n, 4, 10, 2) - .5 * c + .12 * bark, 0, 1))


# ---------- 布 ----------
def threads(n, per, seed):
    """平纹布：经线、纬线一上一下，粗细不匀。n 像素一张，per 根线"""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); s = n / per; wob = fbm(n, n, s * 5, seed, 3) * s * .16; u, v = (xx + wob) / s, (yy + fbm(n, n, s * 5, seed + 1, 3) * s * .16) / s; r = np.random.default_rng(seed + 2); i, j = np.floor(u).astype(int) % 512, np.floor(v).astype(int) % 512; fat, fat2 = r.uniform(.78, 1.12, 512).astype(np.float32), r.uniform(.78, 1.12, 512).astype(np.float32); du, dv = np.abs(u % 1 - .5) * 2, np.abs(v % 1 - .5) * 2; over = (i + j) % 2 == 0
    warp = np.sqrt(np.clip(1 - (du / fat[i]) ** 2, 0, 1)) * (.62 + .38 * np.where(over, np.cos(dv * 1.5), -.5 * np.cos(dv * 1.5) + .1)); weft = np.sqrt(np.clip(1 - (dv / fat2[j]) ** 2, 0, 1)) * (.62 + .38 * np.where(~over, np.cos(du * 1.5), -.5 * np.cos(du * 1.5) + .1)); h = np.maximum(warp, weft); tone = np.where(warp > weft, r.uniform(-1, 1, 512)[i], r.uniform(-1, 1, 512)[j]).astype(np.float32); return h.astype(np.float32), tone
def kilim(name, base, ink, ink2, kind, n=768, cells=(36, 44)):
    """织出来的花：一针一针的格子，斜线是台阶状的，线有粗细深浅，用旧了褪色"""
    cw, ch = cells; j, i = np.mgrid[0:ch, 0:cw].astype(np.float32); u, v = (i + .5) / cw, (j + .5) / ch; g = np.zeros((ch, cw), int)
    if kind == 0:
        z = np.abs(((v * 3) % 1) - .5) * .40; [g.__setitem__(np.abs(u - c - z) < .055, k) for c, k in ((.26, 1), (.40, 2), (.54, 1))]
    elif kind == 1: e = np.abs(u - .5) * 1.35 + np.abs(v - .5) * 1.5; g[np.abs(e - .62) < .075] = 1; g[np.abs(e - .40) < .055] = 2; g[e < .16] = 1
    elif kind == 2: e = np.abs(((u * 2) % 1) - .5) + np.abs(((v * 3) % 1) - .5); g[np.abs(e - .42) < .10] = 1; g[e < .15] = 2
    else: e = np.abs(((u * 6) % 1) - .5) * .6 + np.abs(v - .5) * 1.7; g[np.abs(e - .55) < .09] = 1; g[np.abs(v - .5) > .42] = 2; g[e < .20] = 2
    g[(np.minimum(v, 1 - v) < 2.2 / ch)] = 1
    r = np.random.default_rng(60 + kind); K = cv2.resize(g.astype(np.uint8), (n, n), interpolation=cv2.INTER_NEAREST); jit = cv2.resize(r.normal(0, 1, (ch, cw)).astype(np.float32), (n, n), interpolation=cv2.INTER_NEAREST); h, tone = threads(n, ch * 2, 70 + kind); C = np.array([hx(c) for c in (base, ink, ink2)])[K]; C = C * (1 + (.05 * jit + .09 * tone + .20 * (h - .72))[..., None]); fade = step(.2, 1.4, fbm(n, n, 260, 80 + kind, 5)); C = mix(C, hx('#b9a688'), fade * .28); C = C * (1 + .06 * fbm(n, n, 90, 90 + kind, 4))[..., None]; save(name, C, h)
def cloths():
    n = 1024; h, tone = threads(n, 72, 5); save('粗布', np.dstack([np.clip(.62 + .11 * tone + .30 * (h - .72) + .05 * fbm(n, n, 200, 6, 4), 0, 1)] * 3), h)
    kilim('墙贴0', '#c2a372', '#6d5236', '#e6d3a4', 0); kilim('墙贴1', '#d0b684', '#7d5f3d', '#a06a3a', 1); kilim('墙贴2', '#9a7a50', '#e0ca98', '#5a4230', 2); kilim('桌旗', '#b98a4a', '#7a5630', '#e2c98c', 3, cells=(60, 40)); kilim('台布', '#b3935a', '#74552f', '#dcc694', 2, cells=(30, 44))


# ---------- 木雕的脸 ----------
def face():
    """刷了深褐漆的木头，毛是一刀刀刻出来的，刻口露出浅木色。五官照官方，不加表情，六只用同一张"""
    S = 8; W, H = 140 * S, 200 * S; r = np.random.default_rng(5); cut = np.zeros((H, W), np.float32); m = lambda: np.zeros((H, W), np.uint8); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / S
    def tuft(x, y, a, l=6., wide=1.7):                                            # 一刀：下刀重、收刀轻
        t = m(); pts = [(x + math.sin(a) * l * k + math.cos(a) * .5 * math.sin(k * 3.1), y + math.cos(a) * l * k) for k in np.linspace(0, 1, 8)]
        for k, (p, q) in enumerate(zip(pts, pts[1:])): cv2.line(t, *(tuple(int(c * S * 16) for c in e) for e in (p, q)), 255, max(1, round(wide * S * (1.15 - .75 * abs(k / 6 - .35)))), cv2.LINE_AA, 4)
        np.maximum(cut, t.astype(np.float32) / 255, out=cut)
    for rad, n in ((34, 13), (43, 15), (52, 17)):
        for i in range(n):
            t = math.pi * (i / (n - 1) * 1.7 - .35) + math.pi; x, y = 70 + rad * 1.02 * math.cos(t), 62 + rad * .92 * math.sin(t)
            if 16 < x < 124 and 12 < y < 92 and not (abs(x - 70) < 30 and 40 < y): tuft(x, y, math.atan2(x - 70, 26) + r.normal(0, .06), r.uniform(4, 6.5), r.uniform(1.4, 2.))
    for sx in (-1, 1):
        for j in range(5): tuft(70 + sx * (42 - j * 3.2), 132 + j * 6.4, sx * -.5, 9, 2.)
    for i in range(9): tuft(38 + i * 8, 176 + (i % 2) * 6, r.uniform(-.25, .25), 5.5)
    for x, y in ((58, 118), (70, 122), (82, 118)): tuft(x, y, r.normal(0, .1), 5, 1.5)
    grain = fbm(W, H, 5, 21, 4, .6, 26).T; ring = np.sin((np.abs(xx - 70) * .55 + fbm(H, W, 420, 22, 4) * 5 + fbm(W, H, 40, 23, 3, .5, 14).T * 1.2) * 1.5); lac = hx('#614439') * (1 + (.085 * grain + .05 * ring + .07 * fbm(H, W, 300, 24, 4))[..., None]); lac = mix(lac, hx('#43302a'), step(96, 118, yy) * .32); worn = step(1.25, 1.8, fbm(H, W, 90, 25, 6, .62) + .3 * grain) * np.clip(step(40, 62, np.hypot((xx - 70), (yy - 60) * 1.1)) + .0, 0, 1); lac = mix(lac, hx('#9a6a4c'), worn * .55); bare = hx('#d8bd95') * (1 + (.08 * grain)[..., None]); C = mix(lac, bare, step(.25, .75, cut)); hgt = .55 + .025 * grain - .30 * step(.0, .9, G(cut, 2.)) - .05 * worn
    ell = lambda x, y, a, b, soft=.05: step(1 + soft, 1 - soft, np.hypot((xx - x) / a, (yy - y) / b) + .012 * grain)
    def paint(mask, c, up=.03): nonlocal C, hgt; C = mix(C, hx(c) * (1 + (.05 * grain)[..., None]), mask); hgt = hgt * (1 - mask) + (.55 + up + .012 * grain) * mask
    paint(ell(70, 72, 23, 16), '#e6d6bb'); paint(ell(70, 65, 8, 5.4), '#33201e', .09); line = m()
    cv2.line(line, (70 * S, 69 * S), (70 * S, 76 * S), 255, 11, cv2.LINE_AA); [cv2.ellipse(line, (int(c * S), 76 * S), (int(4.6 * S), 5 * S), 0, a, b, 255, 11, cv2.LINE_AA) for c, a, b in ((65.4, 20, 165), (74.6, 15, 160))]; k = line.astype(np.float32) / 255; C = mix(C, hx('#33201e'), k); hgt -= .10 * k
    for x in (44, 96): paint(ell(x, 54, 6.6, 7.6), '#e8dcc6', .02); paint(ell(x, 55, 5, 6, .04), '#1f1211', .10); C = mix(C, hx('#fbf3e4'), ell(x - 1.6, 52.6, 1.4, 1.7, .1))
    save('熊', C, np.clip(hgt, 0, 1), np.clip(.30 + .35 * step(.2, .8, cut) + .22 * worn + .05 * grain, .1, 1))


want = sys.argv[1:] or ['墙', '炉', '木', '布', '脸']
if '炉' in want: hearth()
if '木' in want: wood()
if '布' in want: cloths()
if '脸' in want: face()
if '墙' in want: wall('wide'); wall('tall')

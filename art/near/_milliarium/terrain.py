"""阿戈尔的海底：没有海面，把水下的地按离岸远近重新放低，海岸以上一格不动。做法照 docs/near-art/aegir.md 第 4 节，深度是为了看得清的夸张。
高度按远景写再乘 V；细碎起伏按炎国尺度写再乘 S。返回的层给 paint.py 用"""
import numpy as np
CITY = (742, 696.5)
BED, BASIN, SHELF = 16.0, 18.5, 36.0                  # 平台、城底、南坡底，都是海面以下多少（远景高度）
FIELDS = [([(735.4, 721.6), (740.6, 722.8), (740.0, 727.0), (734.6, 725.6)], .24), ([(741.6, 723.0), (748.0, 723.2), (747.8, 727.8), (741.0, 727.3)], .08), ([(749.0, 723.0), (754.2, 721.8), (755.2, 725.9), (749.0, 727.5)], -.14)]          # 藻田：四角、垄的方向


def poly_in(g, P, soft=.12):
    """凸四边形里面 1、外面 0，边上化开"""
    P = np.array(P, float); c = P.mean(0); m = np.full(g.xx.shape, 1e9, np.float32)
    for a, b in zip(P, np.roll(P, -1, 0)): n = np.array([b[1] - a[1], a[0] - b[0]]); n = n / np.hypot(*n); n = n if n @ (c - a) > 0 else -n; m = np.minimum(m, (g.xx - a[0]) * n[0] + (g.yy - a[1]) * n[1])
    return g.ramp(m, 0, soft), m


def gullies(g, H, mask, seed=140):
    """顺着坡往下的沟，一档比一档细。和 ground.py 里山上用的是同一种，这里给淹在水下的陡坎"""
    S, res, ramp = g.S, g.res, g.ramp; B = g.blur(H, .8 * S); gy, gx = np.gradient(B, res); add = np.zeros_like(H)
    for j, (f, a) in enumerate(((.20, 1.15), (.42, .62), (.85, .32), (1.7, .15))):
        sl = np.hypot(gx, gy) + 1e-4; tx, ty = -gy / sl, gx / sl; k = 2 * np.pi
        def fn(acc, dx, dy, r, s): q = np.exp(-(dx * dx + dy * dy) * 2.2); p = (dx * tx[s] + dy * ty[s]) * k + r * .9; c, n = np.cos(p) * q, np.sin(p) * q; return [c, n, q] if acc is None else [acc[0] + c, acc[1] + n, acc[2] + q]
        c, n, q = g.cells(fn, f, seed + j); c, n = c / q, n / q; m = a * ramp(sl, .15, .9) * mask; add += m * (c - .35); dc = -n * k * f * m; gx = gx + dc * tx; gy = gy + dc * ty
    return add


def stones(g, mask, f, seed, high):
    """散石：每格一块，大小不一，压扁、有棱"""
    def fn(acc, dx, dy, r, s): R = .18 + .34 * r * r; t = np.sqrt(np.maximum(R * R - (dx * dx * (1 + r) + dy * dy * (2 - r) + .35 * np.abs(dx * dy)), 0)) * (r > .35); return [t] if acc is None else [np.maximum(acc[0], t)]
    t = g.cells(fn, f, seed)[0] * mask; g.H = g.H + t * high * g.S / f; return np.clip(t * 4, 0, 1)


def after(g):
    S, V, ramp, noise = g.S, g.V, g.ramp, g.noise; xx, yy = g.xx, g.yy; off = np.maximum(-g.d, 0); wet = ramp(-g.d, -.2, .4)
    r = np.hypot(xx - CITY[0], yy - CITY[1]); town = 1 - ramp(r, 21, 26)
    # 一、陡坎：离岸几格以内从 0 滑到平台；坎脚一道一道往外伸，像山脚插进海床
    foot = noise(.085, 11, 4, True); q = np.clip(off / (2.8 + 4.4 * foot), 0, 1); wall = 1 - (1 - q) ** 1.9
    # 二、平台：缓的大包、翻起来的壳状礁石
    swell = noise(.030, 12, 4) * 1.7 * S; k = noise(.075, 13, 5) + noise(.03, 14, 3) * .6; reef = ramp(k, .05, .42) * (1 - town)
    lay = noise(.11, 15, 4) * 1.5 + noise(.045, 16, 3) * 2.6; st = .55; fr = lay / st - np.floor(lay / st); shell = (np.floor(lay / st) + ramp(fr, .0, .14) * .9 + .1 * fr) * st; shell = shell - lay.min()
    bed = -BED * V + swell + reef * (.4 + shell * .42) * 1.1 * S
    # 三、南坡
    fall = ramp(yy + noise(.05, 17, 3) * 5, 750, 772) * ramp(off, 3, 8); bed = bed - fall * (SHELF - BED) * V
    bed = bed + (-BASIN * V + noise(.2, 18, 3) * .10 * S - bed) * town
    H = wall * bed; H = g.H * (1 - wet) + np.minimum(H, g.H) * wet; g.H = g.blur(H, .22)
    # 四、坎上的沟和一层层的岩带。陆地那半边也补一点，免得上缘像抹过的布
    sl = g.slope(1.0); cliff = ramp(sl, .28, .95) * (.45 + .55 * ramp(-g.d, -1.2, .3)) * (1 - town); add = gullies(g, g.H, cliff); g.H = g.H + add * S * 1.25
    z = g.H / (1.55 * S) + noise(.06, 21, 4) * .8; fz = z - np.floor(z); step = (np.floor(z) + ramp(fz, .30, .92)); g.H = g.H + (step - z) * 1.55 * S * cliff * .30 * ramp(noise(.09, 32, 3), -.3, .4); band = cliff * (1 - ramp(np.abs(fz - .16), .02, .16)) * ramp(noise(.09, 32, 3), -.2, .5)
    # 五、散石：坎脚一堆，礁石边一堆，越远越稀
    talus = np.clip(ramp(off, 1.6, 3.4) * (1 - ramp(off, 5.5, 10)) * ramp(noise(.06, 22, 3), -.35, .3) + reef * .55 * ramp(noise(.09, 23, 3), -.1, .5), 0, 1) * (1 - town) * wet
    s1 = stones(g, talus, .62, 24, .95); s2 = stones(g, np.clip(talus * 1.2 + .25 * wet * (1 - town) * ramp(noise(.12, 25, 3), .1, .5), 0, 1), 1.6, 26, .9)
    # 六、沙：城边和礁石之间的空地上一道道细沙纹
    sand = wet * (1 - reef) * (1 - cliff) * ramp(r, 20.8, 22) * ramp(off, 1.2, 3); w = noise(.05, 27, 3) * 4; g.H = g.H + sand * (np.sin((g.X * .35 + g.Y * .94 + w) * 5.2) * .075 + noise(.55, 19, 4) * .10) * S
    # 七、藻：矮丛，一团一团，长在礁石背上
    weed = ramp(noise(.10, 28, 5), .12, .5) * reef * (1 - cliff) * wet * (1 - fall)
    def fn(acc, dx, dy, r_, s): t = np.sqrt(np.maximum(.30 * (.5 + .8 * r_) - (dx * dx + dy * dy), 0)); return [t] if acc is None else [np.maximum(acc[0], t)]
    tuft = g.cells(fn, 2.3, 29)[0]; g.H = g.H + g.blur(ramp(weed, .2, .6), .15) * tuft * .75 * S
    # 八、藻田：三块规整的田，一垄一垄
    field = np.zeros_like(g.H); row = field.copy()
    for P, a in FIELDS: m, _ = poly_in(g, P); u = -xx * np.sin(a) + yy * np.cos(a); ph = .5 + .5 * np.cos(2 * np.pi * u / .46); field = np.maximum(field, m); row = np.maximum(row, m * ph)
    flat = -BED * V - .25 * S; g.H = g.H + (flat + row * .55 * S * (.75 + .4 * noise(1.1, 30, 2)) - g.H) * g.blur(field, .1) * wet
    # 九、城底下一律压平，坎脚不许伸进来；最后补最细的一层
    under = wet * (1 - ramp(r, 20.8, 23.2)); g.H = g.H + (np.minimum(g.H, -BASIN * V + noise(.2, 18, 3) * .10 * S) - g.H) * under
    dry = (1 - wet) * (1 - g.pl * .6); steep = ramp(g.slope(1.6), .10, .50); g.H = g.H + dry * (noise(.42, 33, 4, True) - .5) * .55 * S * steep          # 露在“海面”以上的山，近看也要有石头的碎面；平的台地上不加，不然一道道像海面的浪
    lump = noise(.042, 34, 3); knoll = dry * (1 - steep); hump = ramp(lump, .0, .42) ** .8; g.H = g.H + knoll * hump * 3.4 * S; g.H = g.H + gullies(g, g.H, knoll * ramp(hump, .02, .3) * (1 - ramp(hump, .85, 1)), 150) * S * .9; stones(g, knoll * ramp(hump, .3, .0) * ramp(noise(.07, 36, 3), -.2, .4), .36, 37, .9)          # 台地：一团团矮丘和石头
    g.H = g.H + wet * (1 - town) * (1 - field) * (noise(.8, 20, 4) * .12 + reef * noise(1.0, 31, 3, True) * .16) * S
    return dict(knoll=knoll, reef=reef * wet, fall=fall * wet, bed=wet * ramp(off, 1.5, 5), town0=town, cliff=cliff, cut=np.clip(-add, 0, 2), band=band, stone=np.maximum(s1, s2), weed=ramp(weed, .2, .6), field=field * wet, row=row * wet, sandy=sand)

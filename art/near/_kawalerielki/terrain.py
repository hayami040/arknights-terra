"""卡西米尔的地貌，照 docs/near-art/kazimierz.md 第 4 节：平原在中间，四周是磨圆的低丘；草浪、针叶林、田垄、车辙、村和工厂之间的暗沟。山、水、国界的位置不动。
地图距离按本国实际大小写；g 的工具按炎国尺度写。"""
import json, pathlib, numpy as np
N = json.loads((pathlib.Path(__file__).resolve().parent / 'nation.json').read_text()); CT = {**N['cities'], **N['hamlets']}
RUT = [[(555.5, 266), (548, 262.5), (538, 263.5), (527, 270)], [(556, 263), (551, 250), (546, 234), (545, 214)], [(574, 262), (581, 250), (590, 238), (606, 229), (622, 224)]]          # 公路和航道压出来的车辙：官方图上从首都放出去的细线
GULLY = [(498, 281), (506, 283), (511, 285.5), (516, 290)]          # 村和工厂之间的河谷，只是一道暗沟


def pad(g, n, a=1.05, b=1.4): q = CT[n]; d = np.hypot(g.xx - q['at'][0], g.yy - q['at'][1]) / q['r']; return 1 - g.ramp(d, a, b)


def before(g):
    """本国的坡磨圆；两座移动城市停的地方是平的"""
    g.H0 = g.H.copy(); o = g.own * g.ramp(g.d, 1, 4); g.H = g.H + (g.blur(g.H, 1.1) - g.H) * o * .75; g.mt = g.mt * (1 - .52 * o)
    s = g.spot(569.5, 250, 7, 13, 3) * o; g.H = g.H + (g.blur(g.H, 3.) - g.H) * s; g.mt = g.mt * (1 - .5 * s)          # 首都正北那道直上直下的坡脚，磨顺一点
    for n in ('kawalerielki', 'dzwonek'): g.mt = g.mt * (1 - pad(g, n) * .96)
    for n in ('village', 'dishui'): g.mt = g.mt * (1 - pad(g, n, .9, 1.4) * .7)


def shape(g):
    xx, yy, ramp, S, V = g.xx, g.yy, g.ramp, g.S, g.V; own = g.own; land = own * g.land; C = {n: pad(g, n) for n in CT}; hill = ramp(g.hill, .05, .30)
    # 河谷
    v = g.path(GULLY) + g.noise(.12, 31, 4) * 1.6; cut = np.exp(-(v / 1.7) ** 2) * g.land * ramp(g.pl, .2, .8); g.H = g.H - cut * 1.1 * V
    # 城脚
    for n in ('kawalerielki', 'dzwonek'):
        q = CT[n]; m = np.hypot(xx - q['at'][0], yy - q['at'][1]) < q['r'] * .95; z = float(np.percentile(g.H[m & (own > .5)], 45)); g.H = g.H + (z - g.H) * C[n] * ramp(g.d, .4, 4.)
    for n in ('village', 'dishui'):
        q = CT[n]; k = pad(g, n, .9, 1.45); o = np.clip(own, 0, 1); sm = g.blur(g.H * o, 5.) / np.maximum(g.blur(o, 5.), .05); g.H = g.H + (sm - g.H) * k * own
    busy = np.clip(sum(C.values()), 0, 1); flat = land * (1 - hill * .75) * (1 - busy)
    # 草浪：风从西北来，一道道缓起伏，背风一侧陡一点，脊上那一线是翻亮的草尖
    wp = g.noise(.030, 41, 4) * 6.5 + g.noise(.11, 42, 3) * 1.1; ph = (g.X * .62 + g.Y * .78 + wp) / 9.5; fr = ph - np.floor(ph); gust = ramp(g.noise(.022, 43, 4), -.35, .45); wave = np.where(fr < .74, ramp(fr, 0, .74), 1 - ramp(fr, .74, 1)); g.H = g.H + wave * flat * gust * .62 * S; crest = np.where(fr < .72, np.exp(-((fr - .72) / .17) ** 2), np.exp(-((fr - .72) / .05) ** 2)) * flat * gust
    # 田垄：村口几块条状的地
    field = np.zeros_like(g.H); rows = np.zeros_like(g.H)
    for x, y, w, h, a in ((527.4, 267.6, 4.0, 2.2, .35), (523.4, 263.6, 3.8, 2.0, .35), (508.5, 271.5, 4.2, 2.3, -.25), (521.5, 224.5, 4.6, 2.6, .15), (519.5, 229.6, 4.4, 2.0, .15), (514.5, 230.2, 2.2, 2.0, .15)):
        c, s = np.cos(a), np.sin(a); u, w_ = (xx - x) * c + (yy - y) * s, -(xx - x) * s + (yy - y) * c; e = g.noise(.4, 47, 3) * .25; m = (1 - ramp(np.abs(u) + e, w - .35, w)) * (1 - ramp(np.abs(w_) + e, h - .3, h)) * land; field = np.maximum(field, m); rows = np.where(m > .02, .5 + .5 * np.sin(w_ * 2 * np.pi / .62 + g.noise(.2, 48, 3) * .5), rows)
    g.H = g.H + field * (rows - .5) * .11 * S
    # 车辙：宽、断断续续、边上化开
    rut = np.zeros_like(g.H)
    for i, p in enumerate(RUT): d = g.path(p) + g.noise(.05, 51 + i, 3) * .9; rut = np.maximum(rut, (1 - ramp(np.abs(np.abs(d) - .42), .10, .42)) * ramp(g.noise(.055, 61 + i, 3), -.38, .12))
    rut = rut * flat * (1 - field); g.H = g.H - rut * .16 * S
    # 林子长在哪（树是 scene_hook.py 种的）：正北边沿、西北坡脚、东北坡上几丛、首都东边临湖一窄条、茨沃涅克脚下
    n1 = g.noise(.075, 83, 5); w = np.zeros_like(g.H)
    for x, y, rx, ry, a in ((551, 212.5, 23, 3.4, 1.), (534, 213, 9, 4.2, .9), (572, 218, 7, 4, .9), (521, 236.5, 7, 4.2, .95), (504, 233, 7, 3.2, .8), (523, 219, 4, 4, .7), (604, 219, 9, 5, .85), (618, 233, 10, 4, .8), (601, 236, 7, 3.4, .7), (587.6, 285, 2.3, 9, 1.05), (545, 299.5, 5, 2.6, .8), (563, 301.5, 9, 2.2, .85), (500, 280.5, 4.5, 3, .8), (537.5, 280.5, 2.5, 3.5, .7)): w = np.maximum(w, a * g.spot(x, y, rx, ry, 2.6))
    wood = ramp(w + n1 * .42, .52, .74) * ramp(w, .22, .40) * land * (1 - np.clip(C['kawalerielki'] * 1.2 + C['factory'], 0, 1)) * (1 - pad(g, 'village', .9, 1.15)) * (1 - pad(g, 'dishui', .8, 1.05)) * (1 - pad(g, 'dzwonek', 1.0, 1.05)) * (1 - field)
    return dict(wood=wood, field=field, rows=rows, crest=crest * (1 - field) * (1 - ramp(wood, .1, .5)), rut=rut, cut=cut, flat=flat, gust=gust * flat)

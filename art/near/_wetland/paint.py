"""萨米自己的颜色，照 docs/near-art/sami.md 第 2、3、6 节：冰灰白的雪、近黑的林子、暖的旧木、沼泽上的紫雾；太阳贴在雪山背后，影子是蓝灰的。
雪的明暗不用渲染的颜色，用“光照强弱”（渲染 ÷ 本色）来分：影子里 0.05 上下，太阳照到的 0.3 以上。"""
import json, pathlib, numpy as np, cv2
from overlay import grad, hexc, mix
from thick import ramp, G, lum
from compose import screen
HERE = pathlib.Path(__file__).resolve().parent


def holes(c):
    """国土正中的空洞不描国界：把那一格当成萨米的，只给画版图亮边那一步用"""
    j = json.load(open(c.L['hex_file'])); j['cells'].append([-8, -18, 'sami']); f = c.L['out_dir'] / '_hex_补洞.json'; json.dump(j, open(f, 'w')); c.L['hex_file'] = f


def edge(c, C):
    """版图的边：共用的那一步会在背光边画一道黑线，雪漫出国境以后那道黑线像裂缝，所以关掉（rim 写 false），这里只画朝太阳的几条，断断续续像霜"""
    from overlay import hexes, borders, lines
    k = c.k; ho, corners, _ = hexes(c.L['hex_file']); ho = {q: n for q, n in ho.items() if n == 'sami'}; cen = np.array([np.array(corners(*q)).mean(0) for q in ho]); sun = np.array([np.sin(c.az), -np.cos(c.az)]); M = np.zeros((c.h, c.w), np.float32)
    for a, b in borders(ho, corners)['sami']:
        e = b - a; nr = np.array([e[1], -e[0]]) / np.hypot(*e); m_ = (a + b) / 2; nr = nr if nr @ (m_ - cen[np.hypot(*(cen - m_).T).argmin()]) > 0 else -nr; q = float(nr @ sun)
        if q > .05: p = c.px(a + (b - a) * np.linspace(0, 1, 15)[:, None], .25 * c.S); M = np.maximum(M, lines(c.h, c.w, list(zip(p[:-1], p[1:])), 1.4 * k) * (.3 + .7 * q))
    M = M * (1 - G(c.town * 1., .6 * k)) * (1 - G(c.sea * 1., .8 * k)) * (.20 + .80 * ramp(c.noise(.35, 61, 4), -.4, .8)) * (1 - .92 * np.clip(G(c.tree * 1., 3 * k) * 1.8, 0, 1)); C = screen(C, (G(M, 4 * k) * .45)[..., None] * hexc('#86a3c4')); return mix(C, hexc('#c3d3e4'), M * .55)


def stripe(p, q):
    """顺着太阳方向的长条花纹：p 横着量，q 顺着影子量（炎国尺度）"""
    from overlay import fbm
    return fbm(p, q, .55, 62, 3, 1., .055)


def colour(c):
    k, S = c.k, c.S; at = c.at; holes(c); dc = np.maximum(lum(c.D['Diffuse Color']), .012); e = lum(c.raw) / dc; e = np.where(c.town, .06, e); c.tree = tr = c.idx == 3
    n1 = c.noise(.05, 41, 5, 1, 1.4); n2 = c.noise(.018, 42, 4, 1, 1.3); su = ramp(e, .11, .80); p = c.mx * .94 + c.my * .342; q = -c.mx * .342 + c.my * .94; from_ = np.exp(-((c.my - 144.6) / 5.4) ** 4) * at('marsh') * (c.idx == 1); gap = ramp(cv2.GaussianBlur(c.noise(0.0, 1, 1) * 0 + stripe(p / c.S, q / c.S), (0, 0), .7 * k), .15, .80); su = np.maximum(su, from_ * gap * .80 * (1 - at('water'))); tr_ = c.path([(455.6, 127.0), (454.6, 131.0), (453.2, 135.2), (451.8, 139.8), (450.6, 143.5)]); su = su * (1 - .94 * np.exp(-(tr_ / 1.7) ** 4) * (1 - ramp(c.my, 137.5, 143.5) * (.35 + .65 * ramp(c.noise(.42, 64, 3), -.5, .6)))); su = su * (1 - .30 * (1 - ramp(c.my, 101, 112))); amb = np.clip(e / .085, 0, 1.25); amb = np.where(tr, amb, .5 * amb + .5 * G(amb, 1.2 * k)); c.su = su
    t = np.clip(.50 * amb ** .8 + .56 * su + .035 * n1 + .05 * n2 * (1 - su), 0, 1); own = np.maximum(c.own, at('hole')); near = np.maximum(at('near'), own); snow, floor, forest, tun, marsh, logs, reed = (at(q) for q in ('snow', 'floor', 'forest', 'tundra', 'marsh', 'logs', 'reed'))
    Y = grad(t, [(0, '#263145'), (.18, '#4b586e'), (.36, '#7a849b'), (.50, '#9ba4b6'), (.66, '#bcc4d1'), (.84, '#dfe1e7'), (1, '#f3f6fa')])
    vio = np.clip(ramp(c.my, 134, 148) * .55 + .25 * ramp(n2, -.2, 1.0), 0, .7) * (1 - su); Y = mix(Y, Y * hexc('#d2bfdc') * 1.17, vio * .92)          # 沼泽那头的雪影带紫
    rock = np.clip((1 - snow) * ramp(c.mt, .05, .35) * 1.1 + .0, 0, 1) * (1 - .55 * su * ramp(c.up, .6, .95)); R = grad(t, [(0, '#0d141e'), (.25, '#1c2737'), (.45, '#3b4a62'), (.70, '#5f6e89'), (1, '#b9c1d0')]); Y = mix(Y, R, rock * .92)
    Y = mix(Y, Y * hexc('#5c6474') * 1.05, np.clip(c.gully * .9, 0, .75) * np.minimum(near * 1.5, 1) * (1 - .5 * su))          # 冲沟里露黑石
    Y = mix(Y, grad(t, [(0, '#17181d'), (.4, '#3f3c3c'), (.75, '#7d7062'), (1, '#b6a48c')]), np.clip(tun * .78, 0, .85))          # 冻原：石头和枯草
    Y = mix(Y, grad(t, [(0, '#1b1a1d'), (.4, '#4c4240'), (.75, '#8d735c'), (1, '#c9a27a')]), np.clip(reed * .55 + logs * .5, 0, .7))          # 枯草、倒木
    Y = mix(Y, grad(t, [(0, '#0b121a'), (.5, '#16202b'), (.8, '#5d6a80'), (1, '#c2cad8')]), np.clip(floor * .86, 0, 1) * (1 - .35 * su))          # 林子里的地
    # 树：近黑，偏冷的青黑；朝太阳的梢头一线霜白
    col = c.D['Diffuse Color']; frost = (lum(col) > .45) & tr; ts = np.clip(ramp(e, .03, .42), 0, 1); N = grad(ts, [(0, '#0a1119'), (.35, '#121d28'), (.65, '#31424f'), (1, '#a9bccd')]); FR = grad(np.clip(ramp(e, .02, .35), 0, 1), [(0, '#33435a'), (.4, '#66778f'), (1, '#cdd7e4')]); far = 1 - ramp(c.my, 112, 138); N = mix(N, hexc('#26364a'), far * .35); Y = np.where(tr[..., None], np.where(frost[..., None], FR, N), Y)
    lY = lum(Y)[..., None]; Y = np.clip(lY + (Y - lY) * np.where(tr, 1.12, 1.02 + .32 * vio)[..., None], 0, 1)          # 冷灰里沼泽那头把紫提浓一点，别的地方不加蓝（加了就像谢拉格和乌萨斯）
    ow = np.clip(np.maximum(own, .74 * near), 0, 1); ow = np.where(tr, 1, ow); return dict(land=Y.astype(np.float32), own=ow.astype(np.float32), light=t.astype(np.float32))


def city(c, B):
    """旧木提暖、族树提绿；岩窟保持冷黑"""
    k = c.k; l = lum(B)[..., None]; w = np.clip(G((c.is_city('chapat') | c.is_city('zedi') | c.is_city('dujia_e') | c.is_city('dujia_w')) * 1., .5 * k), 0, 1); dc = c.D['Diffuse Color']; wood = (dc[..., 0] > dc[..., 2] * 1.35) * w; B = np.where(wood[..., None] > .5, np.clip(l + (B - l) * 1.36, 0, 1), B); sn = G((c.town & (dc.min(-1) > .40)) * 1., .55 * k); B = mix(B, grad(np.clip(lum(B), 0, 1), [(0, '#3a4252'), (.35, '#5f697e'), (.62, '#8a93a6'), (.82, '#c4cad6'), (1, '#f1f3f7')]), sn * .92); t = c.is_city('zushu') & (dc[..., 1] > dc[..., 0] * 1.05); return np.where(t[..., None], np.clip(l + (B - l) * 1.25, 0, 1), B)


def water(c, C):
    """科罗萨湖：国界外，暗水，不上萨米的颜色，留给标题字。沼泽里的水：暗蓝，映一点天光和窗光"""
    k = c.k; s1 = c.haze(.026, 9, 5, .14, 3.0); s2 = c.haze(.07, 19, 4, .20, 3.2); d = np.clip(c.d, -60 * c.S, 0) / c.S
    K = mix(c.full('#1a2738'), hexc('#33455e'), np.clip(np.exp(d / 14) * .60 + .20 + s1 * .10 + s2 * .05, 0, 1)); K = K + (np.clip(ramp(s1, .7, 2.0) * .09 + ramp(s2, 1.2, 2.4) * .04, 0, 1))[..., None] * hexc('#8fa6c4'); ice = np.exp(-(np.clip(-c.d, 0, 9) / (2.0 * c.S)) ** 1.5) * ramp(c.noise(.45, 51, 5), -.7, .6); K = mix(K, hexc('#7f8ea8'), ice * .5); C = C * (1 - .34 * np.exp(-np.maximum(c.d, 0) / 2.2) * (c.idx == 1) * (1 - np.clip(c.own, 0, 1)))[..., None]; C = mix(C, K, G(c.sea * 1., .7 * k))
    w = c.at('water') * (c.idx == 1); w = G(w, .6 * k); W = mix(c.full('#1f2e44'), hexc('#3b4f6b'), np.clip(.40 + .30 * s1 + .16 * s2, 0, 1)); W = W + ramp(s1 + s2 * .4, .6, 1.9)[..., None] * hexc('#b2acce') * .20
    q = c.L['cities']['chapat']; g = np.exp(-(np.hypot(c.mx - q['at'][0], c.my - q['at'][1]) / (q['r'] * .72)) ** 4); W = W + (g * (.10 + .42 * ramp(s2, .1, 1.5)))[..., None] * hexc('#c9813f') * .55          # 湖面映着檐下的灯
    inn = np.clip((G(w, 13 * k) - .5) * 2, 0, 1); W = W * (1.10 - .34 * inn)[..., None]; W = mix(W, hexc('#93a0b6'), (1 - ramp(inn, .10, .62)) * ramp(c.noise(.55, 66, 4) + .5 * s2, -.1, .9) * .60 * (1 - g))          # 岸边一圈碎的薄冰，中间没冻
    C = mix(C, W, w * .97); bank = np.clip(G(w, 2.0 * k) - w, 0, 1) * (c.idx == 1); C = C * (1 - bank * .55)[..., None]; c.pool = w; return edge(c, C), w


def air(c, C):
    """雾：贴着沼泽和林子南沿，发紫；山北一道雪雾；太阳在山背后，漏过来一层薄薄的白光"""
    k, S = c.k, c.S; f1 = c.noise(.030, 31, 5, .7, 1.9); f2 = c.haze(.007, 32, 5, .4, 2.6); z = c.z; zw = 2.55 * c.V / .389; low = 1 - ramp(z, zw + .25, zw + 2.3)
    em = np.clip(lum(c.D['Emission'][..., :3]), 0, 1.4) * c.town * (~c.is_city('zushu')); sp = G(em, 16 * k) * 1.8 + G(em, 46 * k) * 2.3; C = screen(C, np.clip(sp, 0, .75)[..., None] * hexc('#f08a34') * (.25 + .75 * np.clip(c.light, 0, 1))[..., None] * (c.idx != 2)[..., None] * np.where(c.town, .22, 1.)[..., None])
    own = np.maximum(c.own_paint, 0); m = np.exp(-((c.my - 142.0 - 1.4 * f1) / 5.2) ** 2) * ramp(f1 + f2 * .6, -.9, 1.2) * low * own; edge = np.exp(-((c.my - 137.5) / 2.6) ** 2) * ramp(f1 + f2 * .4, -.5, 1.0) * (1 - ramp(z, zw + .8, zw + 3.0)) * own; q = c.L['cities']['chapat']; e = np.hypot(c.mx - q['at'][0], c.my - q['at'][1]) / q['r']; hz = c.spot(467.4, 128.2, 4.6, 2.6) * .50 + c.spot(485.6, 135.2, 3.2, 2.2) * .50 + c.spot(475.5, 129.0, 7.5, 4.2) * .42; deep = np.exp(-((c.my - 130.5) / 6.5) ** 4) * ramp(f1 * 1.2 + f2 * .5, .2, 1.7) * .30 * own * (1 - ramp(z, zw + 1.6, zw + 4.2)); fg = np.clip(.95 * m + .66 * edge + hz * (.55 + .45 * ramp(f1, -.8, .8)) + deep, 0, .78) * ramp(e, .82, 1.15); fg = np.where(c.town, fg * .45, fg); fg = G(fg, 2.2 * k) * (1 - .45 * c.pool)
    C = mix(C, mix(c.full('#a898d4'), hexc('#dcdaea'), np.clip(c.su * .8 + .25 * f1, 0, 1)) * (.80 + .20 * c.light[..., None]), fg)
    sn = np.exp(-((c.my - 97.0) / 6.0) ** 2) * ramp(f1 * .6 + f2, -.4, 1.4) * .50; sn = G(np.where(c.town, 0, sn), 5 * k) * np.clip(c.at('near') * 1.2 + .25, 0, 1); C = mix(C, hexc('#aeb9cb'), sn)
    st = 0
    for x, y, h, s in ((458.6, 155.0, 5.2, 3), (471.6, 153.6, 4.0, 5), (465.2, 148.8, 3.6, 7)):          # 桑拿的白汽，从檐边冒几缕
        (px, py), = c.px([[x, y]], 4.2 * S / .389); H = h * 15 * k * c.zoom; r = np.clip((py - c.yy) / H, 0, 1); st = st + np.exp(-((c.xx - px - (18 * r ** 1.4 + 7 * np.sin(r * 5 + s)) * k * c.zoom) / ((2.5 + 13 * r) * k * c.zoom)) ** 2) * ramp(r, 0, .12) * (1 - ramp(r, .35, 1.)) * (.5 + .5 * ramp(c.haze(.05, 70 + s, 4, 1.3, .7), -.8, 1.0)) * (c.yy < py)
    C = screen(C, np.clip(st * .42, 0, .5)[..., None] * hexc('#e6e4f0')); ray = np.exp(-((c.u - .56 + c.v * .16) / .30) ** 2) * (1 - ramp(c.v, .02, .60)); C = screen(C, np.clip(ray * .16 * (.5 + .5 * G(own, 30 * k)), 0, .5)[..., None] * hexc('#dfe8f4')); return C, np.maximum(fg, sn * .6)


def dusk(c, C):
    """推近用：村脚的水一档一档暗下去，最后停在界面的底色 #2f3b44。近景里它映着天光，很亮，直接化成夜里的水太突然。
    2026-12-29 换掉横道子：原来是贴在画面上拉长的花纹，近看像拉丝的金属板。现在从第 3 档起是静水：地图坐标里的细波、桩子和船荡开的圈、栈道和船的倒影，几档之间对得上"""
    def soft(f, seed, tall=1.):          # 平滑的起伏，-1～1。共用的 fbm 在格子边上斜率会跳一下，拿来算水面就露出一道横缝
        g = np.random.default_rng(seed).uniform(-1, 1, (900, 900)).astype(np.float32); a, b = (c.mx - 460) * f + 3, (c.my - 118) * f * tall + 3; i, j = np.floor(a).astype(int), np.floor(b).astype(int); a, b = (a - i).astype(np.float32), (b - j).astype(np.float32); a, b = (t * t * t * (t * (t * 6 - 15) + 10) for t in (a, b)); i %= 899; j %= 899; return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
    q = float(np.log2(max(c.zoom, 1))); t = float(np.clip((q - 2.2) / 2.8, 0, 1)); t = t * t * (3 - 2 * t); m = float(np.clip((q - 2.3) / .9, 0, 1)); m = m * m * (3 - 2 * m)
    if m <= 0: return C
    pool = np.clip(c.pool, 0, 1); (x0, y0), (x1, _) = c.px([[473.5, 148.3], [474.5, 148.3]], .05); one = float(np.hypot(x1 - x0, 0)); X, Y = c.mx, c.my; fine = float(np.clip((one - 160) / 700, 0, 1))          # one：地图上一格在画面里多少像素
    calm = ramp(soft(.9, 76), -.6, .7); H = .0085 * soft(1.1, 71) + .0032 * soft(2.4, 77) + (.25 + .75 * calm) * (.0016 * soft(5.3, 72, 1.15) + .00055 * soft(11., 78, 1.2) + .00022 * fine * soft(24., 73, 1.2)); foot = c.town & (c.D['Position'][..., 2] < 3.81 + .05) & (G(pool, 5 * c.k) > .02); up = 1 / np.sin(np.deg2rad(c.L['pitch'])); d = cv2.distanceTransform(1 - cv2.resize(foot.astype(np.uint8), None, fx=1, fy=up, interpolation=cv2.INTER_NEAREST), cv2.DIST_L2, 5) if foot.any() else np.full((8, 8), 1e6, np.float32); d = cv2.resize(d, (c.w, c.h), interpolation=cv2.INTER_LINEAR) / one          # 圈只从真的入水的地方荡开：桩脚、船身
    H = H + .0016 * np.cos(d * 2 * np.pi / (.050 + .05 * np.clip(d, 0, .5))) * np.exp(-d / .11) * (.35 + .65 * ramp(soft(3., 74), -.5, .6))
    gy, gx = np.gradient(G(H.astype(np.float32), .5 * c.k)); gx, gy = gx * one, gy * one; W = (c.full('#42546c') * (1 - t) + hexc('#2f3b44') * t) * (1 + .06 * soft(.5, 75) + .03 * soft(1.3, 79))[..., None]; tilt = -1.9 * gy - .8 * gx; W = W * (1 + .15 * np.tanh(tilt / .07))[..., None] + (.022 * ramp(tilt, .06, .22))[..., None] * hexc('#a9b8cc')
    # 倒影：看得见的栈道、桩子、船，每一点翻到水面底下，落在画面哪里就画在哪里
    P = c.D['Position']; o = c.D['origin']; pick = c.town & (P[..., 2] < 3.81 + 1.5) & (P[..., 2] > 3.81); yy, xx = np.nonzero(pick)
    if len(yy):
        z = P[yy, xx, 2]; order = np.argsort(-z); yy, xx, z = yy[order], xx[order], z[order]; mirror = np.stack([P[yy, xx, 0], P[yy, xx, 1], 2 * 3.81 - z, np.ones_like(z)], -1) @ np.array(c.D['proj'], np.float32).T; u = (mirror[:, 0] / mirror[:, 3] * .5 + .5) * c.w; v = (.5 - mirror[:, 1] / mirror[:, 3] * .5) * c.h; R = np.zeros((c.h, c.w, 3), np.float32); A = np.zeros((c.h, c.w), np.float32); iu, iv = u.astype(int), v.astype(int); ok = (iu >= 0) & (iv >= 0) & (iu < c.w - 1) & (iv < c.h - 1); iu, iv, col = iu[ok], iv[ok], C[yy[ok], xx[ok]]
        for a, b in ((0, 0), (0, 1), (1, 0), (1, 1)): R[iv + a, iu + b] = col; A[iv + a, iu + b] = 1
        _, part = cv2.connectedComponents(c.town.astype(np.uint8)); boat = pick & ~np.isin(part, np.unique(part[0])); bv, bu = iv[boat[yy[ok], xx[ok]]], iu[boat[yy[ok], xx[ok]]]; B = np.zeros_like(A); B[bv, bu] = 1          # 小船单独一块，不和伸出画面上沿的栈道相连
        full = cv2.morphologyEx(B, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(.045 * one) + 1,) * 2)); gap = (full > 0) & (A == 0); R[gap] = hexc('#1d2127'); A = np.maximum(A, full)          # 船从上面看不见底，倒影里补成一整块暗的
        A2 = G(A, 1.0 * c.k); R = G(R * A[..., None], 1.0 * c.k) / np.maximum(A2, 1e-3)[..., None]; k_ = 26 * c.k * min(1., one / 900); mx_, my_ = (c.xx + gx * k_ * .5).astype(np.float32), (c.yy + gy * k_).astype(np.float32); R = cv2.remap(R, mx_, my_, cv2.INTER_LINEAR); A2 = cv2.remap(A2, mx_, my_, cv2.INTER_LINEAR); W = mix(W, R * .42 + hexc('#141c22') * .25, np.clip(A2 * 1.3, 0, 1) * .62)
    em = G(np.clip(lum(c.D['Emission'][..., :3]), 0, 1.4), 22 * c.k); W = W + (em * np.clip(.55 + 5 * gy, .2, 1.5))[..., None] * hexc('#f3b66e') * .55; W = W * (1 - .38 * np.exp(-d / .045))[..., None]; shore = np.clip(1 - G(pool, 3 * c.k), 0, 1); W = W * (1 - .30 * ramp(shore, .02, .5))[..., None]
    return mix(C, np.clip(W, 0, 1), pool * m)


def after(c, C):
    """黑森林正中藏一只白鹿（5_192，祖灵安玛）：很小、很淡，站在树干之间的雾里"""
    C = dusk(c, C); k = c.k * c.zoom; (x0, y0), = c.px([[485.6, 136.6]], .1); s = 21 * k          # 推近用：跟着镜头一起变大，出了画面就不画
    if not (-3 * s < x0 < c.w + 3 * s and -3 * s < y0 < c.h + 3 * s): return C
    q = lambda P: np.round((np.array(P, float) * [s, -s] + [x0, y0]) * 16).astype(np.int32); m = np.zeros((c.h, c.w), np.uint8)
    cv2.fillPoly(m, [q([(-.31, .36), (-.27, .47), (-.18, .53), (.02, .50), (.20, .52), (.31, .49), (.35, .40), (.33, .27), (.36, .13), (.34, 0), (.30, 0), (.31, .13), (.25, .27), (.23, .12), (.22, 0), (.18, 0), (.18, .28), (-.06, .29), (-.11, .27), (-.12, 0), (-.16, 0), (-.17, .24), (-.21, .12), (-.22, 0), (-.26, 0), (-.25, .28)])], 255, cv2.LINE_AA, 4); cv2.fillPoly(m, [q([(-.29, .40), (-.36, .60), (-.45, .57), (-.51, .59), (-.49, .64), (-.38, .70), (-.31, .71), (-.27, .67), (-.17, .50)])], 255, cv2.LINE_AA, 4)
    body = m.astype(np.float32); m = np.zeros((c.h, c.w), np.uint8)
    for P in ([(-.36, .70), (-.50, .84), (-.57, 1.0), (-.52, 1.14)], [(-.50, .84), (-.64, .86), (-.69, .94)], [(-.56, .97), (-.67, 1.06)], [(-.30, .71), (-.16, .86), (-.08, 1.0), (-.11, 1.15)], [(-.16, .86), (-.03, .87), (.02, .95)], [(-.09, .98), (.02, 1.08)]): cv2.polylines(m, [q(P)], False, 255, max(1, round(.8 * k)), cv2.LINE_AA, 4)
    m = np.maximum(G(body / 255., .75 * k), G(m / 255., .75 * k) * .50) * (.35 + .65 * ramp(y0 - c.yy, 0, .40 * s)); C = mix(C, hexc('#8f9cb8'), np.clip(G(m, 12 * k) * 1.0, 0, .30)); return mix(C, hexc('#c6d0de'), np.clip(m, 0, 1) * .42)

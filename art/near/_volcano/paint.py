"""汐斯塔自己的颜色，照 docs/near-art/siesta.md 第 2、3、6 节：晚霞粉紫打底，火山盖着白灰，海是暗紫、只在水道和西边海湾里碎着几片粉光，青和红都在城里。
亮的次序：新城 > 池水和招牌 > 火山口沿那道粉边 > 平地 > 海。火山是大块头，朝镜头的一面压在中间偏暗"""
import numpy as np, cv2
from overlay import grad, hexc, mix
from thick import ramp, G, lum
from compose import screen
import json, pathlib
PUSH_END = json.loads((pathlib.Path(__file__).parent / 'push.json').read_text())['end']
HEADS = lambda c: list(c.L.get('people', {}).values())


def calm(c, r=1.0):
    """四个头像、标题底下要压暗、不放反光的地方（0～1）"""
    m = np.zeros((c.h, c.w), np.float32); T = c.L.get('title')
    for q in HEADS(c): x, y = c.px([q], 5 * c.S)[0]; m = np.maximum(m, np.exp(-(np.hypot((c.xx - x) / (84 * r * c.k), (c.yy - y - 14 * c.k) / (70 * r * c.k))) ** 3))
    if T: w = T['size'] * c.h * 3.276; x, y = T['at'][0] * c.w + w / 2, T['at'][1] * c.h + T['size'] * c.h / 2; m = np.maximum(m, np.exp(-(np.hypot((c.xx - x) / (w * .66), (c.yy - y) / (T['size'] * c.h * .95))) ** 4) * .9)
    return m


def crests(c):
    """逆光的山脊：前面的坡挡住后面更远的地方，那条边就是脊。返回 0～1 的一道细边"""
    dp = np.minimum(c.D['Depth'], 1e4).astype(np.float32); o = np.zeros_like(dp)
    for n in (1, 2, 3): s = max(1, round(n * c.k)); up = np.vstack([dp[:1].repeat(s, 0), dp[:-s]]); o = np.maximum(o, ramp(up - dp, .35 + .25 * n, 1.6 + .5 * n) * (1 - .22 * (n - 1)))
    return G(o * c.land, .55 * c.k)


def colour(c):
    k = c.k; own = c.own; vol, rib, pit, old, grid, lane, slab, turf, r = (c.at(q) for q in ('vol', 'rib', 'pit', 'old', 'grid', 'lane', 'slab', 'turf', 'volr')); g = np.clip(c.gully, 0, 1)
    cloud = ramp(c.noise(.014, 5, 4, 1, 1.3), -1.0, 1.0); far = ramp(482 - c.my, 0, 24); city = c.spot(503.2, 500.2, 17, 15, 2)
    # 平地：暗端是蓝紫，亮端才到粉。离城越远越沉
    l2 = np.clip(c.l * (.74 + .30 * cloud) - g * .05, 0, 1) * (1 - .24 * far) * (1 - .10 * ramp(c.mx, 520, 552)); n = c.D['Normal']; form = G((n[..., 0] * .85 + n[..., 2] * .35).astype(np.float32), 1.2 * k); steep = ramp(1 - n[..., 2], .06, .35) * c.land; l2 = np.clip(l2 + (form - .22) * .34 * steep - .10 * g * steep, 0, 1)          # 坡上全在影子里，靠朝东朝西的面分出沟和脊
    P = grad(l2, [(0, '#1d1832'), (.20, '#352c54'), (.40, '#5f4670'), (.58, '#8c5b80'), (.76, '#c5809e'), (.90, '#f09fbb'), (1, '#ffd0d6')])
    stone = grad(l2, [(0, '#28213f'), (.25, '#4d4468'), (.48, '#86708f'), (.70, '#bd97a9'), (.88, '#ecc3c6'), (1, '#ffe6dd')]); P = mix(P, stone, slab * .62)          # 岸上灰白的石板
    grass = grad(l2, [(0, '#1b1a2c'), (.25, '#383548'), (.48, '#67594f'), (.70, '#97805a'), (.90, '#cdae7c'), (1, '#ead09c')]); P = mix(P, grass, turf * .50)          # 黄绿的草，在粉紫光里压暗
    P = mix(P, grad(l2, [(0, '#1f1930'), (.35, '#4b3850'), (.65, '#84596a'), (1, '#d79f9c')]), lane * .62)          # 航道：草矮、土露
    # 火山和旧城上的灰：比周围的紫淡、白一点，才读得出是灰盖着的；山口里压暗
    edge = c.noise(.10, 31, 5); high = 1 - ramp(r, 5.6, 9.2); ash = ramp(8.35 - rib * 2.0 + edge * .85 + c.noise(.32, 34, 3) * .30 - r, -.55, .75) * ramp(vol, .12, .45); la = np.clip(c.l * .92 + (form - .30) * .26 * ramp(vol, .2, .8) + .05, 0, 1); la = la * (1 - .30 * rib) * (1 - .24 * ramp(r, 5.5, 9))
    A = grad(la, [(0, '#262040'), (.18, '#463e62'), (.32, '#756a89'), (.46, '#a698b0'), (.60, '#d3bac7'), (.74, '#f2c6cd'), (.88, '#fbe4e1'), (1, '#fff3ea')]); inside = grad(np.clip(la * .72 + c.noise(.16, 37, 4) * .035, 0, 1), [(0, '#1f1936'), (.30, '#453a66'), (.55, '#75659a'), (.80, '#d0a6c4'), (1, '#ffe3e2')]); A = mix(A, inside, pit * .94)
    A = mix(A, hexc('#40356a') * (.7 + .6 * la[..., None]), np.clip(rib * 1.35 - .22, 0, 1) * .62)          # 沟里留深紫
    foot = np.clip(ramp(r, 6.2, 8.0) * (1 - ramp(r, 9.4, 11.5)) * ramp(c.mx, 526, 531), 0, 1) * (1 - own); mo = np.clip(c.l * .9 + (form - .3) * .18 + edge * .03, 0, 1); P = mix(P, grad(mo, [(0, '#1d2033'), (.25, '#363c4c'), (.48, '#5f665f'), (.72, '#92907a'), (1, '#d8c6a6')]), foot * np.clip(.62 + edge * .25, .2, .85) * (1 - np.clip(old * 1.2, 0, 1)))          # 靠水的山脚、背阴的沟里剩一点灰绿
    crest = ramp(c.l, .42, .72) * ramp(vol, .3, .7); A = mix(A, grad(c.l, [(0, '#c0668f'), (.5, '#f58fb4'), (.75, '#ffc3ce'), (1, '#fff0e4')]), crest * .85); A = mix(A, A * hexc('#e8c4d4') * 1.04, .5 * (1 - high)); P = mix(P, A, ash)
    dust = np.clip(old * 1.1, 0, 1); lo = np.clip(c.l * 1.0 + .02, 0, 1); O = grad(lo, [(0, '#2a2342'), (.25, '#5a506f'), (.48, '#91839d'), (.70, '#cbb3c1'), (1, '#f8e4e2')]); P = mix(P, O, dust * .86 * (1 - vol * .6)); P = mix(P, hexc('#4a3c62') * 1.0 * np.ones_like(P), grid * .80)          # 旧城：灰底下透出街道
    thin = np.exp(-np.maximum(r - 8, 0) / 5) * ramp(c.mx, 522, 527) * (1 - ash) * (1 - dust) * ramp(edge, -.3, .8); P = mix(P, O * .92, thin * .45)          # 往外飘薄薄一层灰
    lip = np.exp(-((r - 4.42) / .20) ** 2) * ramp(vol, .3, .8) * ramp(c.up, .25, .8) * ramp(edge, -.9, .5); cr = np.clip(crests(c) * (.55 + .45 * ramp(edge, -.6, .7)) * (1 - .5 * far), 0, 1); c.cr = cr; P = screen(P, (G(np.maximum(cr, lip * .7), 3.2 * k) * .34)[..., None] * hexc('#e0668f')); P = mix(P, hexc('#ffb9cc') * np.ones_like(P), np.clip(cr * .62 + lip * .50, 0, .80)); P = mix(P, hexc('#fff0e6') * np.ones_like(P), np.clip(np.maximum(cr, lip) * ash - .45, 0, .5))          # 朝太阳的脊和山口沿上那道粉边
    so = G(own.astype(np.float32), 5 * k); brink = np.clip(so * (1 - so) * 4, 0, 1) * c.land; P = P * (1 - brink * (.30 + .30 * ramp(c.noise(.20, 36, 4), -.5, .6)))[..., None]          # 版图的直边压暗、断开，不让它读成一条路
    wet = np.exp(-(np.clip(c.d, 0, 9) / .55) ** 2) * c.land * (1 - own); P = P * (1 - (.20 + .16 * ramp(edge, -.6, .8)) * wet)[..., None]; bank = np.exp(-((np.clip(c.d, 0, 9) - .75) / .28) ** 2) * (1 - own) * ramp(edge, -.4, .8); P = mix(P, P * 1.32 + hexc('#3a2436') * .25, bank * .6)          # 岸边湿的一圈暗，往里翻起一道亮边，水陆才分得清
    rk = (c.d < -.05) & c.land; P = np.where(rk[..., None], mix(grad(np.clip(c.l * .8 + (form - .2) * .35, 0, 1), [(0, '#191428'), (.35, '#3a3152'), (.65, '#7d6890'), (1, '#e9b6c6')]), hexc('#ffb6c8') * np.ones_like(P), np.clip(cr * 1.1 + ramp(c.lit, .25, .7) * ramp(c.l, .3, .6) * .5, 0, .85)), P)          # 礁石
    c.P0 = P
    # 邻国：维多利亚的地砖留灰；北边和东边的无主地淡淡沾一点紫
    vic = np.clip(c.at('pl') * (1 - G(own, 2 * k)), 0, 1) * ramp(c.mx, 530, 540); ow = np.clip(1 - vic * 1.15, 0, 1) * (1 - .55 * ramp(474 - c.my, 0, 14)) * (1 - .45 * ramp(c.mx - (c.my - 484) * .1, 549, 556)); ow = np.maximum(ow, np.maximum(own, ash * .96)); P = P * (1 - .20 * ramp(np.hypot((c.u - .42) / .60, (c.v - .50) / .62), .75, 1.35))[..., None]
    return dict(land=P, own=ow, light=l2)


def water(c, C):
    k = c.k; hx, hy = c.L['cities']['xincheng']['at']; foot = np.exp(-(np.hypot(c.mx - hx, c.my - hy) / 10.6) ** 6) * c.land; C = mix(C, c.P0 * .66, foot * .55)          # 城脚压墨以后，空岸上的石板和草还一半回来
    cm = calm(c); c.cm = cm; near = np.exp(np.clip(c.d, -30, 0) / 1.3); f = c.S * 60
    a, b, e = c.haze(.0085, 9, 4, .30, 1.6), c.haze(.030, 19, 5, .17, 3.0), c.haze(.085, 29, 4, .22, 3.0); swell = c.haze(.012, 39, 4, .5, 1.8)
    S = mix(c.full('#221c3d'), hexc('#573d69'), np.clip(.48 + swell * .30 + b * .09 + e * .05 + a * .08, 0, 1)); S = mix(S, hexc('#8d5685'), np.clip(ramp(498 - c.my, -8, 26) * (.52 + b * .10 + e * .08) + near * (.10 + .16 * ramp(b, -.2, 1.2)) + ramp(swell + a * .5, .2, 1.6) * .16, 0, .72))          # 远处被天光托亮一点，近处沉下去
    # 倒影：从镜头看过去的视线在水面弹起来，往北往上走，碰到山就是山的倒影
    W = c.W; H, vo, ri, x0, y0, res = W['H'], W['vol'], W['rib'], float(W['X0']), float(W['Y0']), float(W['res']); q = c.L['camera']; p = np.deg2rad(c.L['pitch']); cx, cy, cz = q['target'][0], q['target'][1] + q['dist'] * np.cos(p), q['dist'] * np.sin(p)
    Y, X = np.nonzero(c.sea); px, py = c.mx[Y, X] + e[Y, X] * .05, c.my[Y, X] + (b[Y, X] * .16 + e[Y, X] * .12); dx, dy = px - cx, py - cy; L_ = np.hypot(dx, dy); dx, dy, tn = dx / L_, dy / L_, cz / L_; hit = np.zeros(len(X), bool); hv = np.zeros(len(X), np.float32); hr = hv.copy()
    for t in np.geomspace(.06, 9, 46): i, j = np.clip(((py + dy * t - y0) / res).astype(int), 0, H.shape[0] - 1), np.clip(((px + dx * t - x0) / res).astype(int), 0, H.shape[1] - 1); new = ~hit & (H[i, j] > t * tn); hv[new] = vo[i, j][new]; hr[new] = ri[i, j][new]; hit |= new
    mir = np.zeros((c.h, c.w), np.float32); mir[Y, X] = hit; ash = np.zeros_like(mir); ash[Y, X] = hit * hv * (1 - .55 * hr); mir = G(mir, 1.6 * k); ash = G(ash, 7 * k); brk = .70 + .30 * ramp(b + e * .5, -.8, .8); wave = ramp(b + e * .9, -.7, .9)
    S = mix(S, hexc('#2b2347') * np.ones_like(S), np.clip(mir * (1 - ash) * brk * .74, 0, .78)); S = mix(S, hexc('#8877ad') * np.ones_like(S), np.clip(ash * wave * .40, 0, .5))
    glow = c.spot(519, 467, 8.5, 12, 2) * (.72 + .22 * b + .16 * a); S = screen(S, (np.clip(glow, 0, 1) * .30)[..., None] * hexc('#e0789f'))          # 太阳那头的水面，晚霞映得最亮
    # 粉色反光：只在两处成片——新旧两城之间的水道（朝太阳）、西边的海湾；别处零星几笔，长短粗细都不齐
    strait = c.spot(521.8, 483, 5.0, 13.5, 2) * ramp(503 - c.my, 0, 9) + c.spot(531, 498.5, 12, 3.4, 2) * .55; bay = c.spot(494.0, 508.8, 6.5, 4.6, 2) * .82; zone = np.clip(strait + bay, 0, 1); patch = ramp(a, -.35, .75)
    gl = np.clip(ramp(b + e * .55 + (zone - .5) * .85, .22, 1.20) * zone * (.40 + .75 * patch) + ramp(b * .8 + e * .8 + a * .5, 1.25, 2.2) * .30, 0, 1) * (1 - np.clip(cm * 1.25, 0, 1)); gl = gl * (1 - ramp(c.my, 507, 520) * .55 * (c.mx > 497))
    S = screen(S, (gl * .36)[..., None] * hexc('#c9709c')); S = screen(S, (ramp(gl, .42, 1.0) * (.17 + .32 * ramp(c.haze(.022, 61, 4, 1.0, 2.2), -.5, .8)))[..., None] * hexc('#fc9bc0')); S = screen(S, (ramp(gl, .82, 1.15) * .16)[..., None] * hexc('#ffd2cc'))
    S = mix(S, hexc('#332c52') * (.90 + .10 * b[..., None]), np.clip(cm * .80, 0, .8)); rf = c.at('reef'); halo = np.exp(-((np.clip(rf, 0, 9) - .05) / .10) ** 2) * ramp(c.noise(.55, 42, 4), -.1, 1.0) + np.exp(-np.clip(rf, 0, 9) / .55) * .28 * ramp(b + e, -.2, 1.2); S = screen(S, np.clip(halo * .50, 0, .5)[..., None] * hexc('#f0b4ca')); foam = np.exp(-((c.d + .10) / .10) ** 2) * ramp(c.noise(.42, 41, 3), -.5, .8); S = screen(S, (foam * .42)[..., None] * hexc('#f3b8cc'))
    refl = np.exp(-(np.hypot((c.mx - 503.2) / 10.5, (c.my - 508.5) / 7.5)) ** 2) * ramp(c.my, 503, 509); S = screen(S, (refl * (.03 + .10 * ramp(b + e, .1, 1.4)))[..., None] * hexc('#49aba4'))          # 城南水面沾一点池水的青
    return mix(C, S, G(c.sea * 1., .7 * k)), np.zeros_like(c.l)


def city(c, B):
    """新城：高楼和屋顶朝太阳的上沿描一道粉边；新街的小楼收拢一点，别碎成一片，把楼群和池子让出来"""
    k = c.k; me = c.is_city('xincheng'); x, y = c.L['cities']['xincheng']['at']; dp = np.minimum(c.D['Depth'], 1e4).astype(np.float32); o = np.zeros_like(dp)
    for n in (1, 2): s = max(1, round(n * k)); o = np.maximum(o, ramp(np.vstack([dp[:1].repeat(s, 0), dp[:-s]]) - dp, .5 * n, 2.2 * n) * (1.15 - .15 * n))
    em = lum(np.clip(c.D['Emission'][..., :3], 0, 1)); o = G(o * me, .5 * k) * (1 - ramp(em, .02, .2)); B = mix(B, hexc('#ffc6d4') * np.ones_like(B), np.clip(o * .72, 0, .8))
    old = (1 - ramp(c.my, y + .4, y + 1.6)) * me * ramp(np.hypot((c.mx - x) / 1.15, c.my - (y - 2.2)), 3.0, 4.2) * (1 - ramp(em, .02, .2)); soft = np.dstack([G(B[..., i] * me, 7 * k) for i in range(3)]) / np.maximum(G(me * 1., 7 * k), .05)[..., None]; B = mix(B, B * .55 + soft * .40, old * .62)
    return B


def finish(c, C):
    """compose.py 收尾那几步，照抄。只用来把城的边补清楚"""
    ow = c.own_paint; C = mix(c.full('#0a0f13'), C, np.clip(c.fade, 0, 1) ** 1.5); C = np.clip(C, 0, 1); lc = lum(C)[..., None]; C = lc + (C - lc) * (1 + .11 * np.maximum(ow, G(c.town * 1., 2 * c.k)))[..., None]; C = np.clip(C, 0, 1); C = C + (ramp(C, .0, .86) - C) * .30; return np.clip(1 - (1 - np.clip(C, 0, 1)) ** (1.10 + .14 * ow[..., None]), 0, 1)


def air(c, C):
    """空气潮：北边远处压一层淡紫，太阳那头（画面上方偏右）漫下来一点粉，山脚水边贴着薄雾"""
    k = c.k; ow = c.own_paint; q = c.haze(.005, 44, 4, .5, 1.6); veil = np.exp(-((c.u - .60 + c.v * .12) / .36) ** 2) * (1 - ramp(c.v, .0, .55)) * (.8 + .25 * q); C = screen(C, np.clip(veil * .26 * (.4 + .6 * G(ow, 30 * k)), 0, .5)[..., None] * hexc('#d987a8'))
    f1 = c.noise(.020, 51, 5, .7, 1.8); f2 = c.haze(.008, 52, 5, .4, 2.6); shore = np.exp(-(np.clip(c.d, -20, 20) / 1.6) ** 2); fg = shore * ramp(f1 + f2 * .5, .1, 1.5) * .20 + ramp(474 - c.my, 0, 16) * .34 + c.spot(521, 497, 5, 3) * ramp(f1, -.3, 1.) * .16
    fg = np.clip(fg * (1 - c.town * .9) * (1 - c.cm), 0, .5); fg = G(fg.astype(np.float32), 2.4 * k); keep = c.town | (c.cm > .8); f_ = .83 + .24 * ramp(lum(C), .10, .44); C = C * np.where(keep, 1, f_)[..., None] * (1 - .15 * ramp(c.v, .52, 1.0) * c.sea)[..., None]          # 暗处再沉一档，和炎国那张的黑接得上
    c.pre = mix(C, mix(c.full('#6c5a8c'), hexc('#b57a9c'), np.clip(ramp(f2, -.4, 1.2) * .6, 0, 1)), fg); return c.pre, fg


def after(c, C):
    return pool(c, lights(c, C))


def pool(c, C):
    """推到跟前那一池水。模型里的水纹是一段段折线，远看像水，近看像剪纸，所以走近以后这一池整片重画：
    池底深浅两色的方砖（最后化成盒墙的底色）、岸边浅中间深、光在水底织成的网。都按水面上的位置算，几档之间同一处花纹不变。只认水的颜色，石头、泳圈、人不动"""
    from scipy.spatial import cKDTree
    near = ramp(np.log2(max(c.zoom, 1)), 1.9, 2.9)
    if near <= 0: return C
    at = PUSH_END['at']; dc = c.D['Diffuse Color'][..., :3]; blue = (dc[..., 1] > dc[..., 0] * 2.0) & (dc[..., 2] > dc[..., 0] * 1.8) & (np.abs(c.D['Position'][..., 2] - at[2]) < .06)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(blue.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))); q = np.argmin(np.hypot(c.mx - at[0], c.my - at[1]) + (~blue) * 9.); w = lab == lab.flat[q]
    if lab.flat[q] == 0: return C
    a = G(w.astype(np.float32), .6 * c.k); ys, xs = np.where(a > .01); X, Y = c.mx[ys, xs].astype(np.float64), c.my[ys, xs].astype(np.float64)
    # 离岸多远：按水面上的距离量，不按画面上的
    edge = cv2.morphologyEx(w.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0; near_kerb = cv2.dilate((~blue & (dc.min(-1) > .25) & (dc[..., 0] > dc[..., 2] * .8) & (np.abs(c.D['Position'][..., 2] - at[2]) < .14)).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; ey, ex = np.where(edge & near_kerb)
    d = cKDTree(np.stack([c.mx[ey, ex], c.my[ey, ex]], 1)[:: max(1, len(ey) // 6000)]).query(np.stack([X, Y], 1), workers=2)[0] if len(ey) else np.full(len(X), 9.)
    r = np.random.default_rng(6); f = [(r.uniform(2, 5), r.uniform(0, 6.28), r.uniform(0, 6.28)) for _ in range(8)]
    wx = sum(np.sin(k * (X * np.cos(t) + Y * np.sin(t)) * 2.2 + h) / k for k, t, h in f[:4]) * .035; wy = sum(np.sin(k * (X * np.cos(t) + Y * np.sin(t)) * 2.2 + h) / k for k, t, h in f[4:]) * .035
    def web(size, t):
        """水底织成的光网，和里面那条街的水（site/orgs/volcano/street.js 的 net）是同一个算式"""
        px, py = np.mod(X / size + wx * .8, 2 * np.pi) - 250., np.mod(Y / size + wy * .8, 2 * np.pi) - 250.; ix, iy, q = px.copy(), py.copy(), np.ones(len(X))
        for n in range(4): s = t * (1 - 3.5 / (n + 1)); ix, iy = px + np.cos(s - ix) + np.sin(s + iy), py + np.sin(s - iy) + np.cos(s + ix); q += 1 / np.maximum(np.hypot(px / (np.sin(ix + s) / .005), py / (np.cos(iy + s) / .005)), 1e-6)
        return np.clip(np.abs(1.17 - (q / 4) ** 1.4) ** 8, 0, 1.6)
    mottle = .5 + .5 * np.sin(X * 3.1 + wx * 40) * np.sin(Y * 2.7 + wy * 40); light = web(.155, 11.) * (.35 + .65 * mottle) + web(.29, 4.3) * .35
    # 池底：小方砖、浅色的缝，透过水看有一点晃
    size = .070; tx, ty = (X + wx * .30) / size, (Y + wy * .30) / size; line = np.maximum(np.exp(-(np.abs(tx - np.round(tx)) / .045) ** 2), np.exp(-(np.abs(ty - np.round(ty)) / .045) ** 2)); own = np.mod(np.floor(tx + .5) * 12.9898 + np.floor(ty + .5) * 78.233, 1.7) / 1.7
    deep, shallow = hexc('#1d938f'), hexc('#3fc4bd'); k = np.exp(-(d / .20) ** 1.6)[:, None]; last = float(ramp(np.log2(c.zoom), 3.4, 5.0)); deep = deep * (1 - .50 * last) + hexc('#339193') * .50 * last
    W = (deep * (1 - k) + shallow * k) * (1 + .06 * (own - .5))[:, None] * (.95 + .10 * mottle)[:, None]; W = W + (hexc('#9ee6dd') - W) * (line * .26 * (1 - .5 * last))[:, None]
    W = W + (hexc('#c9fff4') - W) * np.clip(light * (.62 - .22 * last), 0, .85)[:, None]
    # 石头和岸投在水上的暗处照旧：用原来画出来的明暗
    m = (a[ys, xs] * near)[:, None]; C = C.copy(); C[ys, xs] = C[ys, xs] * (1 - m) + W.astype(np.float32) * m; return C


def lights(c, C):
    """旧城灰底下透出来的街道浅痕；草丛里零星的粉色光点，像萤火虫"""
    k = c.k; t_ = c.town.astype(np.uint8); r_ = max(2, round(3.2 * k)); band = G(cv2.dilate(t_, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r_ + 1,) * 2)).astype(np.float32), .7 * k) * (1 - G(t_ * 1., .4 * k)); C = mix(C, finish(c, c.pre), np.clip(band * 1.1, 0, .92))          # 城外沿一圈细笔戳出来的毛边，用没描过的底盖回去
    gr = c.at('grid') * c.land * (1 - G(c.town * 1., 1.2 * k)) * ramp(c.noise(.30, 71, 4), -1.2, .2); gr = G(gr.astype(np.float32), .6 * k); C = C * (1 - .50 * gr)[..., None] + (.50 * gr)[..., None] * hexc('#3b2f55'); hi = np.clip(np.roll(gr, max(1, round(1.6 * k)), 0) - gr, 0, 1); C = screen(C, (hi * .22)[..., None] * hexc('#f6d8e0'))
    k = c.k; r = np.random.default_rng(12); W = c.W; t, x0, y0, res = W['turf'], float(W['X0']), float(W['Y0']), float(W['res']); m = np.zeros((c.h, c.w), np.float32)
    for x, y in np.stack([r.uniform(488, 516, 900), r.uniform(478, 512, 900)], -1):
        i, j = int((y - y0) / res), int((x - x0) / res)
        if not (0 <= i < t.shape[0] and 0 <= j < t.shape[1]): continue          # 推近以后地形只裁了一小块，外面的光点不画
        if t[i, j] < .55 or r.random() < .45: continue
        px, py = c.px([[x, y]], float(W['H'][i, j]) + .12)[0]; u, v = int(px), int(py)
        if 2 < u < c.w - 3 and 2 < v < c.h - 3 and c.land[v, u]: m[v, u] = max(m[v, u], r.uniform(.4, 1))
    s = 1.05 * k; m1 = G(m, s) * s * s * 6.3; return screen(C, (np.clip(m1, 0, 1) * .85)[..., None] * hexc('#ff9fcb') + (np.clip(G(m, 4 * k) * 16 * k * k * 3, 0, 1) * .22)[..., None] * hexc('#e0609c'))

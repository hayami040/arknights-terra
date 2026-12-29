"""阿戈尔的颜色：深墨青的海底，城自己发光，光往外越走越弱；穹顶那层膜在这里画（弯梁是模型）。色值照 docs/near-art/aegir.md 第 2、3、6 节"""
import math, numpy as np, cv2
from overlay import grad, hexc, mix, heights
from thick import ramp, G, lum, srgb
from compose import screen
from blocks import HD, AD, RS          # 穹顶面：半径 AD、高 HD 的球冠，和模型里的弯梁同一个面
from lamps import LAMPS
DEEP, INK, TEAL, GREEN, GOLD, COPPER = '#0c232b', '#1c3e47', '#3a7a8e', '#71bb89', '#d9cb82', '#a76641'
PIT = '#0d151a'; HOLE = (.42, -.40)          # 圆广场压到的颜色；它的圆心，城的坐标
TOWER = (-.35, .30, .37)               # 信标塔尖，光柱从这里往上


def town(c):
    """城的位置：圆心、半径、落地高度（和 scene.py 的 base 同一种算法）"""
    q = c.L['cities']['milliarium']; gz = heights(c.W, c.L); x, y = q['at']; r = q['r']; z = float(np.percentile([gz((x + r * f * math.cos(t), y + r * f * math.sin(t))) for t in np.linspace(0, 6.28, 16) for f in (.3, .6, .9)], q.get('sit', 70))); return x, y, r, z


def colour(c):
    x, y, r, z = c.t = town(c); k, mx, my = c.k, c.mx, c.my; dd = c.dd = np.hypot(mx - x, my - y); at = c.at
    reef, weed, field, row, sandy, stone, cut, band, cliff, fall = (np.clip(at(q), 0, 1) for q in ('reef', 'weed', 'field', 'row', 'sandy', 'stone', 'cut', 'band', 'cliff', 'fall'))
    big = c.noise(.030, 5, 4); l = np.clip(c.l * (.92 + .16 * ramp(big, -.9, 1)), 0, 1)
    far_ = ramp(dd, r + 6, r + 34); l = np.clip(l + (l - G(l, 14 * k)) * .75 * far_ * (1 - .55 * sandy) * (1 - .75 * ramp((y - my), 24, 52)), 0, 1); fall_ = .74 + .34 * np.exp(-np.maximum(dd - r, 0) / 24); l = np.clip(l * fall_ * (1 - .20 * cut) * (1 - .12 * band) + sandy * .015 - reef * .01, 0, 1)          # 光往外走得比物理上更快：近处亮、远处沉
    Y = grad(l, [(0, '#06141a'), (.09, '#0a1e26'), (.24, '#14343f'), (.42, '#235361'), (.60, '#377c8b'), (.76, '#5aa3a6'), (.90, '#93cbb8'), (1, '#d2ebcd')])
    Y = mix(Y, grad(l, [(0, '#071520'), (.24, '#15324a'), (.5, '#27597a'), (.76, '#5593ac'), (1, '#b5dcdc')]), ramp(c.noise(.045, 6, 4), .0, 1.1) * .45)          # 青里掺一点蓝，免得一片死青
    Y = mix(Y, grad(l, [(0, '#061a16'), (.3, '#113b36'), (.6, '#2d7263'), (1, '#9ed2a8')]), np.clip(weed * .75, 0, 1))                                    # 礁石背上的藻
    Y = mix(Y, grad(np.clip(l * .9 + row * .16 + .05, 0, 1), [(0, '#07201c'), (.25, '#10393a'), (.5, '#26695a'), (.8, '#5fa583'), (1, '#b3dba8')]), field * .85)          # 藻田
    Y = mix(Y, Y * hexc('#cfe0d2') * 1.12, stone * (1 - weed) * .45)
    near = np.exp(-(np.maximum(dd - r, 0) / (r * .50)) ** 1.4); Y = mix(Y, Y * hexc('#9adcae') * 1.42, near * .45)                                              # 贴着穹顶那圈带一点绿
    ang = np.arctan2(y - my, mx - x); port = np.exp(-(np.maximum(dd - r, 0) / 3.2) ** 1.3) * np.exp(-((ang + .78) / .34) ** 2); Y = screen(Y, (port * (.25 + l) * .75)[..., None] * hexc('#c87a45'))          # 港口的铜光漏到海床上
    Y = Y * (1 - .55 * np.exp(-(np.maximum(dd - r * 1.0, 0) / .55) ** 2) * (dd > r * .97))[..., None]                                                          # 圆盘边压一圈窄黑影
    return dict(land=Y, own=np.ones((c.h, c.w), np.float32), light=l)


def city(c, B):
    """城的最外一圈像素里混着一半海床的亮光，乘了城的提亮倍数会变成一圈白点：换成旁边城里的颜色"""
    K = np.ones((3, 3), np.uint8); t = c.is_city('milliarium').astype(np.uint8); edge = (t > 0) & (cv2.erode(t, K) == 0); B = np.where(edge[..., None], cv2.erode(B.astype(np.float32), K), B); old = c.is_city('can_n') | c.is_city('can_s') | c.is_city('can_w'); lo = lum(B); lo = np.clip((lo * .92 + .13 + .05 * c.up) * (.86 + .22 * ramp(c.noise(.30, 44, 3), -.8, .8)), 0, 1); Y = grad(lo, [(0, '#06141a'), (.2, '#12303a'), (.5, '#33707c'), (.8, '#83bdb2'), (1, '#cfe8cc')]) * (.55 + .5 * np.exp(-np.maximum(c.dd - c.t[2], 0) / 26))[..., None]; return np.where(old[..., None], Y, B)          # 残镇用海床同一条色阶，不发黄


def water(c, C): return C, np.zeros((c.h, c.w), np.float32)


def rays(c):
    """每个像素看出去的方向、镜头位置（场景坐标：以取景中心为原点，北是 +Y）"""
    q = c.L['camera']; p = math.radians(c.L['pitch']); t = math.tan(math.radians(q['fov']) / 2); o = np.array([0, -math.cos(p), math.sin(p)]) * q['dist']; a = ((c.xx + .5) / c.w - .5) * 2 * t; b = (.5 - (c.yy + .5) / c.h) * 2 * t * c.h / c.w; d = np.stack([a, math.cos(p) + b * math.sin(p), -math.sin(p) + b * math.cos(p)], -1); n = np.linalg.norm(d, axis=-1, keepdims=True); return o, (d / n).astype(np.float32)


def dome(c):
    """穹顶那层膜：和球冠求交，近的一面和远的一面分开。返回两面的 (在不在, 迎着看还是擦着看, 膜上的坐标)"""
    x, y, r, z = c.t; o, d = rays(c); tx, ty = c.L['camera']['target']; ce = np.array([x - tx, ty - y, z + (HD - RS) * r]); R = RS * r; w = o - ce; b = d @ w; q = b * b - (w @ w - R * R); ok = q > 0; s = np.sqrt(np.maximum(q, 0)); scene = np.linalg.norm(c.D['Position'] - o, axis=-1); out = []
    for t in (-b - s, -b + s):
        P = o + d * t[..., None]; hit = ok & (P[..., 2] > z + .02 * r) & (t < scene + .05); N = (P - ce) / R; out.append((hit.astype(np.float32), np.clip(np.abs((N * d).sum(-1)), 0, 1), (P[..., 0] - ce[0]) / r, (P[..., 1] - ce[1]) / r, (P[..., 2] - z) / r))
    return out


def pit(c):
    """圆广场的地面，0 到 1。只认地面那种料子，伸进来的直路、挡在前面的楼不算"""
    x, y, r, z = c.t; d = np.hypot((c.mx - x) / r - HOLE[0], (y - c.my) / r - HOLE[1]); base = c.D['Diffuse Color'][..., :3]; same = np.abs(base - np.median(base[d < .02], axis=0)).max(-1) < .012 if (d < .02).any() else np.zeros(d.shape, bool)
    return G((same & (d < .075)).astype(np.float32), .5 * c.k)


END = (750.32, 705.0)                  # 推进停下的那一点


def pool(c, C, p):
    """圆广场里的静水：底色就是界面的底色，四周亮着的路、桥头、楼翻过来映在水里，跟着几毫米高的水纹轻轻晃。越靠近停下的那一点倒影越淡，最后只剩底色。
    做法照泽地部族的 dusk()：看得见的每一点翻到水面底下，落在画面哪里就画在哪里"""
    x, y, r, z = c.t; W = np.broadcast_to(hexc(PIT), C.shape).astype(np.float32).copy(); inside = p > .02
    if inside.sum() < 400: return W
    (x0, _), (x1, _) = c.px([[END[0] - .5, END[1]], [END[0] + .5, END[1]]], z + .0315 * r - heights(c.W, c.L)(END)); one = float(abs(x1 - x0))          # 地图上一格在画面里多少像素
    def soft(f, seed, tall=1.):          # 平滑的起伏，-1～1
        g = np.random.default_rng(seed).uniform(-1, 1, (600, 600)).astype(np.float32); a, b = (c.mx - 740) * f + 3, (c.my - 690) * f * tall + 3; i, j = np.floor(a).astype(int), np.floor(b).astype(int); a, b = (a - i).astype(np.float32), (b - j).astype(np.float32); a, b = (t * t * t * (t * (t * 6 - 15) + 10) for t in (a, b)); i %= 599; j %= 599; return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
    H = .022 * soft(2.1, 71) + .0075 * soft(5.3, 72, 1.2) + .0022 * soft(13., 73, 1.3); H = np.where(inside, H, 0).astype(np.float32); gy, gx = np.gradient(H); gx, gy = gx * one, gy * one
    P = c.D['Position']; level = z + .0315 * r; town_ = c.is_city('milliarium'); pick = town_ & (P[..., 2] > level + .001 * r) & (P[..., 2] < level + .16 * r) & (np.hypot(c.mx - x - HOLE[0] * r, c.my - y + HOLE[1] * r) < 4.2); yy, xx = np.nonzero(pick)
    if not len(yy): return W
    h = P[yy, xx, 2]; order = np.argsort(-h); yy, xx, h = yy[order], xx[order], h[order]; q = np.stack([P[yy, xx, 0], P[yy, xx, 1], 2 * level - h, np.ones_like(h)], -1) @ np.array(c.D['proj'], np.float32).T; u = ((q[:, 0] / q[:, 3] * .5 + .5) * c.w).astype(int); v = ((.5 - q[:, 1] / q[:, 3] * .5) * c.h).astype(int); ok = (u >= 0) & (v >= 0) & (u < c.w - 1) & (v < c.h - 1); u, v, col = u[ok], v[ok], C[yy[ok], xx[ok]]
    R = np.zeros(C.shape, np.float32); A = np.zeros(p.shape, np.float32)
    for a, b in ((0, 0), (0, 1), (1, 0), (1, 1)): R[v + a, u + b] = col; A[v + a, u + b] = 1
    K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, int(.05 * one)) + 1,) * 2); full = cv2.morphologyEx(A, cv2.MORPH_CLOSE, K); A2 = G(A, 1.4 * c.k); R = G(R * A[..., None], 1.4 * c.k) / np.maximum(A2, 1e-3)[..., None]; A2 = np.maximum(A2, G(full, 1.4 * c.k) * .85)          # 从上面看不见的底面，倒影里是暗的一块
    k_ = .085 * one; mx_, my_ = (c.xx + gx * k_ * .6).astype(np.float32), (c.yy + gy * k_).astype(np.float32); R = cv2.remap(R, mx_, my_, cv2.INTER_LINEAR); A2 = cv2.remap(A2, mx_, my_, cv2.INTER_LINEAR)
    far = ramp(np.hypot(c.mx - END[0], (c.my - END[1]) * 1.25), .60, 1.02); W = mix(W, R * .80, np.clip(A2, 0, 1) * .86 * far)
    em = np.clip(c.D['Emission'][..., :3], 0, 1.4) * town_[..., None]; glow = np.dstack([G(em[..., i].astype(np.float32), .24 * one) for i in range(3)]); W = W + glow * hexc('#ffe9a8') * (far * np.clip(.45 + 2.6 * gy, .10, 1.1))[..., None] * .95          # 路的光洒在水上，水纹朝它的一面亮
    edge_ = np.clip(1 - G(p.astype(np.float32), .035 * one), 0, 1); return np.clip(W * (1 - .22 * ramp(edge_, .05, .5) * far)[..., None], 0, 1)


def scales(u, v, n=7.5):
    """鳞片纹：一排排正弦线，隔行错半拍，峰谷相接，围出一片片鳞。返回离最近那条线多远"""
    u, v = u * n, v * n * 1.05; best = np.full(u.shape, 9., np.float32); k = np.floor(v)
    for j in (-1, 0, 1, 2): g = k + j; best = np.minimum(best, np.abs(v - g - .5 * np.sin(np.pi * u + np.pi * (g % 2))))
    return best


def air(c, C):
    x, y, r, z = c.t; dd, k = c.dd, c.k; land = 1 - c.is_city('milliarium') * 1.; gz = heights(c.W, c.L)
    # 能见度：离城越远越化进深青；谷里的水厚，山尖先露出来，远山才一层层退开
    low = 1 - ramp(c.z, z + 1, z + 9.5); far = ramp((y - c.my) / 100, .10, .75); vis = ramp(dd, r + 34, r + 72) * .42; C = mix(C, hexc(DEEP), np.clip(vis, 0, .9) * land)
    C = mix(C, hexc('#15414c'), np.clip(far * (.16 + .66 * low), 0, .8) * land); C = mix(C, hexc('#16444f'), np.clip(low * ramp(dd, r + 8, r + 40) * .30 * (.6 + .5 * ramp(c.haze(.006, 33, 4, .6, 1.6), -.6, .9)), 0, .5) * land)
    C = mix(C, hexc('#0f2f39'), np.clip(c.at('knoll') * ramp(y - c.my, 6, 30), 0, 1) * .34 * land)          # 东北的台地压平一点，别像夜里的海面
    # 从海面透下来的一丝光：只勾北边高处朝北偏东的山脊
    ridge = ramp(c.lit, .34, .75) * ramp(c.z, z + 6.5, z + 11) * (1 - ramp(c.my, 676, 700)) * land; C = screen(C, (ridge * .24)[..., None] * hexc('#7fc0c4'))
    # 城照亮的那团水
    halo = np.exp(-np.maximum(dd - r, 0) / (r * .55)) * land; C = screen(C, (G(halo.astype(np.float32), 9 * k) * .17)[..., None] * hexc('#4a9aa0'))
    # 路网和窗的灯把城里的空气也染上一点金
    em = np.clip(c.D['Emission'][..., :3], 0, 1.4) * c.is_city('milliarium')[..., None]; C = screen(C, np.dstack([G(em[..., i], 3.2 * k) * .34 + G(em[..., i], 15 * k) * .62 for i in range(3)]) * hexc('#fff0c8'))
    # 膜：远的一面先画，近的一面后画；正对着看几乎是透的，越擦着看越绿，所以北沿拱起来那一弯最显
    for i, (hit, nv, u, v, h) in reversed(list(enumerate(dome(c)))):
        e = (1 - nv) ** 1.5; dl = scales(u, v); ln = np.exp(-(dl / .055) ** 2); body = ramp(dl, .5, .05); glow = ramp(c.haze(.009, 41, 3), -.6, .9); foot = np.exp(-(h / .06) ** 2); warm = np.clip(ramp(c.haze(.013, 42, 3), .1, 1.) * .8, 0, .8)
        if i: C = screen(C, (G(hit, .7 * k) * (.04 + .12 * e))[..., None] * hexc(GREEN)); continue
        C = screen(C, G(hit * (.05 + .80 * e * (.62 + .38 * body) + .10 * foot), .7 * k)[..., None] * hexc('#57a585')); C = screen(C, (G(hit * ln, .55 * k) * (.055 + 1.15 * e) * (.35 + .65 * glow))[..., None] * mix(np.broadcast_to(hexc('#8fe6b8'), C.shape), hexc('#d8e08a'), warm))
    # 头像底下垫一块暗，像水里的影子
    for q in c.L['people'].values():
        a = c.px([q], 7 * c.S)[0]; e = np.exp(-(((c.xx - a[0]) / (50 * k)) ** 2 + ((c.yy - a[1] - 12 * k) / (56 * k)) ** 2) ** 1.5); C = mix(C, hexc(DEEP), e * .62)
    # 只在推进的副本里：城东南小团中心那块暗的圆广场，压掉糊上去的灯光和穹顶反光，推到最后才是一整片暗
    p = pit(c); C = C * (1 - p[..., None]) + pool(c, C, p) * p[..., None]
    return C, np.zeros((c.h, c.w), np.float32)


def after(c, C):
    """灯柱的灯头和一小群一小群的鱼，厚涂以后再点，不会被笔抹掉"""
    k = c.k; x, y, r, z = c.t; h, w = C.shape[:2]
    # 信标塔的光柱：厚涂以后再画，不然会被笔触抹出毛边
    tz = heights(c.W, c.L)
    tx, ty = x + TOWER[0] * r, y - TOWER[1] * r; T = c.px([[tx, ty]], TOWER[2] * r + z - tz((tx, ty)))[0]; up = (T[1] - c.yy) / k; w1 = 1.5 + .010 * np.maximum(up, 0); b = np.exp(-((c.xx - T[0]) / k / w1) ** 2) * .62 + np.exp(-((c.xx - T[0]) / k / (w1 * 3.6)) ** 2) * .20; b = b * (up > 0) * np.exp(-(np.maximum(up, 0) / 150) ** 1.4); C = screen(C, b[..., None] * hexc('#d8f2ee')); C = screen(C, (np.exp(-((c.xx - T[0]) ** 2 + (c.yy - T[1]) ** 2) / (15 * k) ** 2) * .45)[..., None] * hexc('#bfe6e4'))
    dot, halo = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    D = np.linalg.norm(c.D['Position'], axis=-1); P = c.px([q[:2] for q in LAMPS], 0); T = np.array([c.px([q[:2]], q[3])[0] for q in LAMPS])
    for (gx, gy), (tx, ty), q in zip(P, T, LAMPS):
        i, j = int(round(ty)), int(round(tx))
        if not (2 < i < h - 2 and 2 < j < w - 2) or np.hypot(c.mx[i, j] - q[0], c.my[i, j] - q[1]) > 4.5: continue          # 被山挡住的不画
        cv2.line(C, (round(gx * 16), round(gy * 16)), (round(tx * 16), round(ty * 16)), tuple(float(v) for v in hexc('#0f2a32')), max(1, round(.7 * k)), cv2.LINE_AA, 4); cv2.circle(dot, (round(tx * 16), round(ty * 16)), round(1.35 * k * 16), float(.55 + .45 * q[2]), -1, cv2.LINE_AA, 4); cv2.circle(halo, (round(tx * 16), round(ty * 16)), round(2.2 * k * 16), float(q[2]), -1, cv2.LINE_AA, 4)
    C = screen(C, (G(halo, 4 * k) * 3.4 + G(halo, 12 * k) * 5)[..., None] * hexc('#6fb6bd')); C = mix(C, hexc('#e4f6f3'), np.clip(dot, 0, 1)); rng = np.random.default_rng(8); m = np.zeros((h, w), np.float32)
    for sx, sy, n, a in ((752.5, 674.6, 9, .1), (722.5, 684.6, 7, 2.6)):          # 鱼群：中心、几条、朝哪游
        o = c.px([[sx, sy]], 5.5 * c.S)[0]
        for _ in range(n): q = o + rng.normal(size=2) * [17 * k, 7 * k]; b = a + rng.normal() * .12; s = rng.uniform(2.6, 4.2) * k; d = np.array([math.cos(b), -math.sin(b) * .6]); p = np.array([-d[1], d[0]]); cv2.fillPoly(m, [np.round(np.array([q + d * s, q + p * s * .30, q - d * s * .7, q - d * s * 1.25 + p * s * .34, q - d * s * 1.25 - p * s * .34, q - d * s * .7, q - p * s * .30]) * 16).astype(np.int32)], 1., cv2.LINE_AA, 4)
    return mix(C, hexc('#0a242b'), G(m, .35 * k) * .72)

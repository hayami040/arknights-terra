"""米诺斯自己的颜色：蓝紫花田、晒亮的草、山分蓝紫的脚和灰蓝的身子、峰顶的雪、浅水和特尔斐河、山口漏下来的斜光。色值照 docs/near-art/minos.md 第 2 节"""
import numpy as np, cv2
from overlay import grad, hexc, mix, seg_dist
from thick import ramp, G, lum
from compose import screen


def dots(c, f, seed, thr, size=.5):
    """贴在地上的小点（花尖、白花）：f 是每单位几格，thr 是多大比例的格子有点"""
    x, y = c.mx * f, c.my * f; i, j = np.floor(x).astype(int), np.floor(y).astype(int); R = np.random.default_rng(seed).random((3, 256, 256)).astype(np.float32); a, b, q = R[0][j % 256, i % 256], R[1][j % 256, i % 256], R[2][j % 256, i % 256]
    d = np.hypot(x - i - .25 - .5 * a, (y - j - .25 - .5 * b) * 1.0); return (1 - ramp(d, size * .55, size)) * (q < thr)


def colour(c):
    k, l, S = c.k, c.l, c.S; at = c.at; flower, grass, wheat, vine, wood, snow, shore, quarry, realm, edge, tint = (np.clip(at(q), 0, 1) for q in ('flower', 'grass', 'wheat', 'vine', 'wood', 'snow', 'shore', 'quarry', 'realm', 'edge', 'tint')); mt = c.mt
    big = ramp(c.noise(.016, 5, 4, 1, 1.3), -1.0, 1.1); pool_ = np.exp(-(np.hypot((c.mx - 396) / 50, (c.my - 466) / 30)) ** 2.4); l2 = np.clip(l * (.80 + .26 * big) * (.86 + .27 * pool_), 0, 1); shade = 1 - ramp(l, .20, .46); tl = np.exp(-(np.hypot((c.u - .18) / .20, (c.v - .885) / .125)) ** 4); l2 = l2 * (1 - .42 * tl)          # 落在地上的影子
    # 花田：垄顶是花，垄沟是暗的叶子和土；每块田花期不同，深浅不一。成片的只用 #2c316d，#4d55a2 只点花尖
    rows, bloom, hedge = c.at('rows'), c.at('bloom'), np.clip(c.at('hedge'), 0, 1); n1, n2 = c.noise(1.1, 21, 3), c.noise(.09, 22, 4); lf = np.clip(l2 * (.80 + .34 * bloom) + n1 * .05 + n2 * .05, 0, 1)
    F = grad(lf, [(0, '#0e1029'), (.26, '#1d2049'), (.50, '#2e3069'), (.74, '#42447e'), (.92, '#605f9a'), (1, '#8a87b6')]); leaf = grad(np.clip(l2 + n1 * .05, 0, 1), [(0, '#0c1424'), (.3, '#1a2738'), (.55, '#2e403f'), (.8, '#5a6a4a'), (1, '#8d9560')])
    late = ramp(bloom, .86, .88); top = ramp(rows + n1 * .22 + n2 * .10, .30, .62) * (1 - late * .72); F = mix(leaf, F, np.clip(.30 + .70 * top, 0, 1) * (1 - hedge * .85)); near_ = ramp(l, .30, .60) * ramp(top, .3, .9)
    t = dots(c, 5.2, 31, .46, .55) * (.35 + .65 * ramp(n2, -.7, .7)); F = mix(F, hexc('#5a62ac'), t * near_ * .62); t = dots(c, 3.9, 32, .13, .55); F = mix(F, hexc('#a3a8d8'), t * near_ * .62)
    # 太阳照着城和它四周最亮的一片，往外沉；亮处的花略偏暖紫
    F = mix(F, F * np.array([1.16, 1.06, .98], np.float32), pool_ * ramp(l, .4, .7) * .8); rose = ramp(tint, .40, .41) * (1 - ramp(tint, .475, .485)) * ramp(np.sin((rows * .5 + edge * 9 + n2) * 2.0), .1, .9); F = mix(F, grad(lf, [(0, '#1c0d22'), (.5, '#5c2650'), (.8, '#993c68'), (1, '#c4708e')]), rose * top * .62); t = dots(c, 3.1, 33, .05, .5); F = mix(F, mix(c.full('#e4dfcf'), hexc('#e08544'), (np.floor(c.mx * 3.1) % 3 == 0) * 1.), t * near_ * .7)
    # 草：晒亮的黄绿，影子里回到蓝紫
    g1 = c.noise(.30, 23, 4, .6, 1.8); GR = grad(np.clip(l2 + g1 * .06, 0, 1), [(0, '#141a30'), (.26, '#2b3a45'), (.44, '#666c44'), (.62, '#aba569'), (.80, '#c9c48a'), (1, '#ebe3b8')]); t = dots(c, 3.4, 34, .12, .5) * ramp(l, .4, .7); GR = mix(GR, hexc('#f0ecd8'), t * .7)
    WH = grad(np.clip(l2 + c.noise(1.2, 24, 2) * .05, 0, 1), [(0, '#2a2436'), (.35, '#75683f'), (.62, '#bda964'), (.85, '#d3c786'), (1, '#efe4b8')]); VI = grad(np.clip(l2 * (.72 + .34 * c.at('vrow')), 0, 1), [(0, '#101a2a'), (.35, '#2a3f38'), (.62, '#5d7348'), (.85, '#97a068'), (1, '#c7c589')]); WO = grad(l2, [(0, '#0b1222'), (.3, '#182a33'), (.55, '#2b4438'), (.8, '#5f7446'), (1, '#a9ab6a')])
    SH = grad(np.clip(l2 + c.noise(.4, 25, 4, .4, 2.0) * .10, 0, 1), [(0, '#1f2338'), (.3, '#54556a'), (.55, '#918b7a'), (.78, '#beb497'), (1, '#e4dcc4')])
    # 山：脚和沟是蓝紫，往上退成灰蓝，朝光的棱露白大理石
    zz = c.z / c.V; hill = ramp(c.my, 488, 494) * (c.mx < 412); up = ramp(zz + c.noise(.07, 26, 4) * 1.6, 5.0, 10.5) * (1 - hill); foot = grad(l2, [(0, '#0e1130'), (.25, '#1f2350'), (.45, '#30356a'), (.66, '#535a80'), (.84, '#98999f'), (1, '#e4dfcf')]); body = grad(l2, [(0, '#1c2538'), (.25, '#384660'), (.46, '#5d6f8b'), (.64, '#929ba8'), (.80, '#cdc8bb'), (1, '#efe9da')]); M = mix(foot, body, up); rib = ramp(c.noise(.30, 29, 4, 2.2, .7), .15, 1.1); M = mix(M, hexc('#aeb0b4') * (.35 + 1.0 * l2)[..., None], rib * (.24 + .24 * up + .10 * hill)); M = mix(M, hexc('#3a4252') * (.5 + 1.2 * l2)[..., None], hill * .42); M = mix(M, foot * .72, np.clip(c.gully, 0, 1) * .60); gr = lum(M)[..., None] * np.array([.97, 1.0, 1.07], np.float32); M = M + (gr - M) * (.10 + .34 * up)[..., None]; moss = (1 - tl * .8) * np.clip((1 - up) * ramp(c.noise(.05, 27, 4), -.2, .8) * .55 + hill * (.45 + .4 * ramp(c.noise(.07, 28, 4), -.5, .6)), 0, 1) * ramp(l, .28, .55); M = mix(M, GR * (1 - .26 * hill)[..., None], np.minimum(moss, .62))
    SN = grad(np.clip(l * 1.05 + .06, 0, 1), [(0, '#505c72'), (.26, '#808da0'), (.44, '#b2b9c1'), (.60, '#dedcd6'), (.78, '#f3eee1'), (1, '#fffaf0')]); QU = grad(np.clip(l2 * 1.05, 0, 1), [(0, '#3b4066'), (.3, '#75749a'), (.55, '#b9b0a0'), (.78, '#e4dfcf'), (1, '#fbf6e8')])
    plain = np.clip(flower + grass + wheat + vine + wood * .9 + shore, 0, 1); Y = mix(M, F, np.clip(1 - ramp(mt, .06, .30), 0, 1)); YD = grad(np.clip(l2 + c.noise(.5, 36, 4) * .06, 0, 1), [(0, '#24223a'), (.3, '#524a52'), (.55, '#8f8468'), (.78, '#b9ac86'), (1, '#e0d5b2')]); YD = mix(YD, GR, ramp(c.noise(.16, 37, 4), .0, .9) * .6); Y = mix(Y, F, flower); Y = mix(Y, YD, np.clip(at('yard'), 0, 1) * .92); Y = mix(Y, GR, grass * (1 - tl * .75) * (1 - .85 * hill)); Y = mix(Y, WH, wheat); Y = mix(Y, VI, vine); Y = mix(Y, SH, shore * (1 - flower * .5)); Y = mix(Y, WO, wood * .92); Y = mix(Y, QU, np.clip(quarry * 1.6 - .25, 0, 1)); Y = mix(Y, SN, snow * .96)
    Y = mix(Y, F * .92 + hexc('#2c316d') * .10, shade * (1 - ramp(mt, .1, .4)) * (1 - shore) * .40)                                  # 影子一律往蓝紫走
    return dict(land=Y, own=np.clip(realm, 0, 1), light=l2)


def water(c, C):
    k = c.k; pool, canal, stream = (np.clip(c.at(q), 0, 1) for q in ('pool', 'canal', 'stream')); town = G(c.town * 1., .5 * k); fresh_ = c.sea & (c.d > 0); w1 = np.clip(np.maximum(c.riv, G(fresh_ * 1., .7 * k)), 0, 1) * (1 - town); near = np.clip(c.at('realm'), 0, 1)
    s1, s2 = c.haze(.030, 9, 5, .14, 3.0), c.haze(.085, 19, 4, .20, 3.0); lit = ramp(G(c.l, 2 * k), .25, .6); inn = ramp(G(w1, 7 * k), .55, .98); dk = np.clip(.62 - .34 * inn + .13 * s1 + .10 * s2 + .10 * c.noise(.12, 35, 3), 0, 1); W = grad(dk, [(0, '#2b3a55'), (.30, '#455a75'), (.55, '#6b869e'), (.80, '#9aaaa8'), (1, '#c6c6b4')]) * (.60 + .44 * lit)[..., None]; W = mix(W, hexc('#eceee6'), ramp(s1 * .7 + s2 * .7, .80, 1.5) * lit * .80)          # 中间深、岸边浅，横着几道碎亮
    rim_ = np.clip(G(w1, 2.2 * k) - w1, 0, 1) * c.land * (1 - town); C = mix(C, hexc('#ddd5bb') * (.5 + .5 * lit)[..., None], np.clip(rim_ * pool_edge(c, pool) * 1.6, 0, .55)); C = C * (1 - np.clip(G(w1, 1.2 * k) - w1, 0, 1) * (1 - np.clip(G(pool, 6 * k) * 3, 0, 1)) * .75 * c.land)[..., None]; C = mix(C, W, w1 * .96 * (.25 + .75 * near))
    sm = G((c.sea & (c.d <= 0)) * 1., .7 * k); C = mix(C, mix(c.full('#0e161f'), hexc('#2a3b48'), np.clip(.4 + s1 * .2, 0, 1)), sm); return C, w1


def pool_edge(c, pool): return np.clip(G(pool, 5 * c.k) * 2.5, 0, 1)


def city(c, B):
    """神殿那座石崖顶上的白最亮；老城向阳的墙和瓦偏橙，收一点；底盘和崖面沉进蓝紫"""
    me = c.is_city('athenus'); dc = c.D['Diffuse Color']; al = lum(dc); warm = np.clip((dc[..., 0] - dc[..., 2]) / np.maximum(dc[..., 0], .02), 0, 1); base = np.percentile(c.z[me], 3) if me.any() else 0; hi = ramp((c.z - base) / c.S, 13, 17) * me; white = ramp(al, .34, .56) * (1 - ramp(warm, .30, .5))
    lb = lum(B)[..., None]; B = lb + (B - lb) * (1 - .26 * ramp(warm, .42, .66) * (c.idx >= 10))[..., None]; red = ramp(dc[..., 0] - dc[..., 1], .10, .30) * ramp(dc[..., 0], .15, .35) * (dc[..., 1] < .12) * me; B = mix(B, np.repeat(lum(B)[..., None], 3, -1) * np.array([1.25, .95, .85], np.float32), red * .45); B = B * (1 + .10 * hi * white - .09 * me * (1 - hi) * white)[..., None]; dark = me * (1 - ramp(lum(B), .05, .30)); return mix(B, B * .85 + hexc('#1e2350') * .22, dark * .7)


def air(c, C):
    """晨雾刚散：山脚和湖上薄薄一层；太阳从山背后过来，山脊缺口漏下两三道斜光"""
    k, u, v, l = c.k, c.u, c.v, c.light; near = np.clip(c.at('realm'), 0, 1); z = c.z / c.V; f1 = c.noise(.024, 31, 5, .7, 1.8); f2 = c.haze(.008, 32, 5, .4, 2.6); lake = np.exp(-(np.hypot((c.mx - 429) / 17, (c.my - 455) / 9)) ** 2); valley = ramp(c.mt, .05, .4) * (1 - ramp(z, 4.5, 9)); fg = (lake * .34 + valley * .30 + np.exp(-(np.hypot((c.mx - 392) / 24, (c.my - 448) / 7)) ** 2) * .30) * ramp(f1 + f2 * .5, -.3, 1.3); fg = np.clip(fg, 0, .5) * np.where(c.town, .25, 1) * near; fg = G(fg.astype(np.float32), 2.5 * k) * (1 - c.wat * .5); C = mix(C, mix(c.full('#8f97bd'), hexc('#d9d3c6'), np.clip(ramp(f2, -.4, 1.2) * .6 + l * .3, 0, 1)), fg)
    a = u + v * .30; R = sum(w * np.exp(-((a - p) / s) ** 2) for p, s, w in ((.69, .030, .9), (.755, .016, .6), (.60, .022, .5))) * (1 - ramp(v, .10, .56)) * (.75 + .3 * f2); C = screen(C, np.clip(R * .40 * (.3 + .7 * near), 0, .45)[..., None] * hexc('#f3e6c4')); return C, fg

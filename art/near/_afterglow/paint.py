"""莱塔尼亚的颜色：日落前几分钟，紫影子漫过红叶林，光只剩几道窄缝和塔顶。颜色照 docs/near-art/leithanien.md 第 2 节。
做法：把渲染里的直射光和天光拆开（渲染的明暗 ÷ 地面本色 − 天光），直射光只在几道窄缝里放行，影子用带颜色的暗梯子画，不用黑"""
import copy, numpy as np, cv2
from overlay import grad, hexc, mix, seg_dist
from thick import ramp, G, lum
from compose import screen, rim as edge
AZ = np.deg2rad(20); CA, SA = np.cos(AZ), np.sin(AZ)
TOWER = (668., 352.2)                                                    # 双塔中点（地图坐标）；两塔左右各 2.2
SLIT = [(18.5, 5.6, 330, 362, 1.0), (-29.5, 4.4, 322, 349, .95), (44.5, 3.6, 366, 384, .85), (2.5, 3.2, 300, 331, .7), (-12., 3.0, 306, 334, .6), (63, 3.4, 330, 352, .75), (-47, 3.4, 346, 373, .85), (31.5, 2.8, 312, 333, .8), (56, 2.6, 371, 388, .75)]          # 光缝：离双塔那条轴线多远、半宽、从哪到哪（y）、多亮


def along(c, x=TOWER[0], y=TOWER[1]):
    """以双塔为原点，沿太阳方向转过来的坐标：p 横着量，q 顺着影子往南偏西量"""
    dx, dy = c.mx - x, c.my - y; return dx * CA + dy * SA, -dx * SA + dy * CA


def light(c):
    E = lum(c.raw) / np.maximum(lum(np.maximum(c.D['Diffuse Color'][..., :3], 0)), .02); vis = np.clip((E - .085) / (3.0 * np.maximum(c.lit, .03)), 0, 1); sky = np.clip(E / .085, .35, 1.1); sky = sky + (.86 - sky) * ramp(vis, .0, .04); p, q = along(c); n1, n2 = c.noise(.10, 11, 4), c.noise(.028, 12, 4); beam = np.zeros_like(p)
    for a, w, y0, y1, s in SLIT: d = np.abs(p - a + n1 * .55 + n2 * .9); b = (1 - ramp(d, w * .72, w * 1.18)) * ramp(c.my + n1 * 1.2, y0 - 3, y0 + 3) * (1 - ramp(c.my + n1 * 1.2, y1 - 4, y1 + 4)); beam = np.maximum(beam, b * s * (.74 + .26 * ramp(c.noise(.075, 14, 4), -.9, .5)))
    # 双塔的长影子：城的屋顶把南边的地全挡暗了，塔影分不出来。这里照塔的位置把亮地和两道影子重新算一遍，影子收在国境
    south = ramp(q, 19.5, 23) * (1 - ramp(q, 40, 52)) * (1 - ramp(np.abs(p + 1.5 + n1 * .7), 9.5, 14)) * .95; sh = np.zeros_like(p)
    for a, w in ((-2.3, 1.5), (2.3, 1.4)): sh = np.maximum(sh, 1 - ramp(np.abs(p - a - q * .0 + n1 * .10), w * (.62 - q * .004), w * (1.05 + q * .012)))
    c.tower = sh = sh * ramp(q, 2, 9) * (1 - ramp(q, 36, 50)); south = south * (1 - sh * .97); beam = np.maximum(beam, south); free = c.lit * np.maximum(vis, np.minimum(beam, 1) * .92); c.beam, c.vis = beam, vis
    sun = free * (.10 + .90 * np.clip(beam, 0, 1)) + c.lit * vis * .12 * ramp(c.mt, .1, .4); return np.clip(sun / .27, 0, 1.5), sky


def colour(c):
    k, own = c.k, c.own; sun, sky = light(c); red, pine, field, row, snow, rift, lip, crown, tone = (c.at(n) for n in ('red', 'pine', 'field', 'row', 'snow', 'rift', 'lip', 'crown', 'tone')); mt = ramp(c.mt, .06, .4); cloud = ramp(c.noise(.016, 5, 4, 1, 1.3), -1.0, 1.0); patch = c.noise(.05, 21, 5); fine = c.noise(.5, 22, 3)
    c.cloud = cloud; form = np.clip(c.lit / .27, 0, 1.5) * (1 - .8 * c.vis); t = np.clip(.345 * np.clip(sky, 0, 1.15) * (.62 + .50 * cloud) + .11 * form + .84 * sun + .035 * fine * own, 0, 1)
    wood = np.clip(red + pine, 0, 1); tw = np.clip(t + (crown - .46) * .20 * wood, 0, 1)          # 树冠有高低，缝里是近黑的土
    Y = grad(t, [(0, '#1f192b'), (.18, '#383049'), (.34, '#5a5070'), (.52, '#8a6e86'), (.72, '#d79f9b'), (1, '#f8d3bb')]); Y = mix(Y, Y * hexc('#d8a898') * 1.12, ramp(patch, .1, 1.1) * .5)
    R = grad(tw, [(0, '#110a10'), (.16, '#231319'), (.32, '#48262a'), (.50, '#743b35'), (.72, '#c17a67'), (1, '#f4bf9d')]); R = mix(R, R * hexc('#e0a078') * 1.35, ramp(tone, .70, .98) * .55); R = mix(R, R * hexc('#9a6a78') * 1.18, ramp(patch, .2, 1.2) * .6)
    R = mix(R, grad(tw, [(0, '#120d17'), (.32, '#3d2a3e'), (.52, '#694660'), (1, '#e8b5a4')]), np.clip(.50 - sun * .9 - c.at('meadow') * .3, 0, .5) * (1 - .75 * c.spot(676, 359, 34, 25, 3)))          # 影子里的红叶被天光染紫，城边的还红
    P = grad(tw, [(0, '#0a0b14'), (.16, '#121522'), (.32, '#212536'), (.50, '#403f57'), (.72, '#927a8c'), (1, '#e4b5ac')])
    F = grad(np.clip(t + row * .022, 0, 1), [(0, '#33283a'), (.18, '#574557'), (.34, '#85666c'), (.52, '#b88a78'), (.72, '#ecbd98'), (1, '#ffe6c4')])
    K = grad(np.clip(t * 1.02 - np.clip(c.gully, 0, 1) * .10, 0, 1), [(0, '#17141f'), (.18, '#342f42'), (.34, '#594f66'), (.52, '#8a7180'), (.72, '#d9a29b'), (1, '#f8d3bd')])
    W = grad(t, [(0, '#3f3d5e'), (.18, '#66638c'), (.34, '#9893ba'), (.52, '#c6b5ca'), (.72, '#f4cfc8'), (1, '#fff3e6')])
    plot, hedge = c.at('plot', cv2.INTER_NEAREST), c.at('hedge'); F = mix(F, F * hexc('#c2aaa6') * .92, ramp(plot, .42, .46) * .8); F = mix(F, F * hexc('#a89ab4') * .84, ramp(plot, .74, .78) * .85); F = mix(F, mix(P, R, ramp(tone, .5, .6)) * 1.05, np.clip(hedge * 1.1, 0, 1) * .8)          # 收过的麦茬、翻过的土、还没割的草
    Y = mix(Y, K, mt * .85); Y = mix(Y, F, field); Y = mix(Y, R, np.clip(red * 1.1, 0, 1) * .96); Y = mix(Y, P, np.clip(pine * 1.1, 0, 1) * .94); Y = mix(Y, W, snow * .95)
    Y = mix(Y, np.broadcast_to(hexc('#07060a'), Y.shape), np.clip(rift * 1.3, 0, 1)); Y = mix(Y, Y * hexc('#8a6a70') * .8, lip * .5)
    # 雨云底下
    f = c.spot(634, 317, 17, 13); Y = Y * (1 - .34 * f)[..., None]; Y = mix(Y, Y * hexc('#8f93b8') * 1.4, f * .55)
    out = np.clip(G(own, 5 * k) * 1.25 - own, 0, 1) * .55 * c.land; Yl = lum(Y)[..., None]; c.dusk = np.maximum(own, out)          # 描边的紫往里化开，也往外淡淡漫一点
    return dict(land=mix(Y, grad(np.clip(c.l * .9, 0, 1), [(0, '#1b1826'), (.4, '#4b4560'), (1, '#a99ab8')]), out * (1 - own)), own=np.maximum(own, out * .5), light=np.clip(t * .9, 0, 1))


def water(c, C):
    """东边的湖接住霞光；别处的水还是远景的灰青"""
    k = c.k; q = c.L['water']; s1, s2 = c.haze(.030, 9, 5, .16, 3.0), c.haze(.075, 19, 4, .22, 3.2); d = np.clip(c.d, -60 * c.S, 0) / c.S; S = mix(c.full(q['deep']), hexc(q['shallow']), np.clip(np.exp(d / 10) * .6 + s2 * .08, 0, 1)); S = S + np.clip(ramp(s1, .1, 1.5) * q['shine'], 0, 1)[..., None] * hexc(q['glint']) * .6
    lake = np.clip(c.spot(752, 362, 34, 26, 6) * 1.0, 0, 1); s3 = c.haze(.030, 29, 5, .34, 2.4); s4 = c.haze(.0035, 28, 3, 1.0, 1.6); glow = np.clip(.27 + (.10 * s1 + .10 * s2 + .11 * s3) * (.55 + .45 * np.clip(s4, -1, 1)) + .08 * s4 + .22 * ramp(s1 + s3 * .6, .55, 1.6) * c.spot(757, 358, 15, 7) + .24 * ramp(c.my, 384, 350) + .10 * np.exp(d / 5), 0, 1); P = grad(glow, [(0, '#2a2238'), (.25, '#574560'), (.5, '#8f6a80'), (.75, '#cf9a99'), (1, '#f2c6b2')]); S = mix(S, P, lake); sm = G(c.sea * 1., .7 * k); C = mix(C, S, sm); c.lake = lake * sm; shore = np.clip(G(c.sea * lake, 2.2 * k) - c.sea * lake, 0, 1) * c.land; C = C * (1 - shore * .55)[..., None]
    # 版图边：不留完整的一圈，断成几截霞粉的短边
    L0 = c.L; c.L = {**L0, 'rim': {'glow': '#a8748a', 'line': '#eab4a6'}}; wat = np.zeros((c.h, c.w), np.float32); C2, M = edge(c, C, wat); c.L = L0; gate = ramp(c.noise(.085, 77, 4) + .25 * c.noise(.3, 78, 2), .12, .55); c.M = M * gate; C = C + (C2 - C) * (.12 + .88 * gate)[..., None]; return C, wat


def city(c, B):
    """主城：白塔再提亮；夕照厅的红收住，别成灯箱"""
    dc = np.maximum(c.D['Diffuse Color'][..., :3], 0); me = c.is_city('cuilin'); white = me * ramp(lum(dc), .55, .72); z = c.D['Position'][..., 2] / (c.L['cities']['cuilin']['r']); top = ramp(z, .25, 1.0); B = B * (1 - white * (.36 - .22 * top) + me * (1 - white) * top * .35)[..., None]; B = B * (1 + (np.array([1.02, .985, 1.05], np.float32) - 1) * white[..., None])
    v = c.is_city('visheim') & (dc[..., 0] > dc[..., 1] * 2.2); return np.where(v[..., None], B * .82, B)


def air(c, C):
    k, xx, yy, u, v, mx, my = c.k, c.xx, c.yy, c.u, c.v, c.mx, c.my; ow = c.own_paint; z = c.z
    # 北边天上偏右漏过来的霞光
    ray = np.exp(-((u - .62 + v * .16) / .30) ** 2) * (1 - ramp(v, .0, .66)) * (.75 + .30 * c.haze(.004, 44, 3, 1.0, .5)); C = screen(C, np.clip(ray * .34 * (.40 + .60 * G(ow, 40 * k)), 0, .5)[..., None] * hexc('#d99a9c'))
    C = C * (1 + (np.array([1.015, .990, 1.022], np.float32) - 1) * ((1 - ow) * (c.land | c.town))[..., None])          # 邻国的灰在紫旁边会显得发绿，往回拨一点
    # 林子低处的薄雾
    f1, f2 = c.noise(.024, 31, 5, .7, 1.8), c.haze(.008, 32, 5, .4, 2.6); wood = np.clip(c.at('red') + c.at('pine'), 0, 1); far = 1 - ramp(my, 296, 345); fg = (ramp(f1 + f2 * .5, .15, 1.5) * (.30 + .22 * far) * (.55 + .45 * wood) + far * .10) * ow; ring = np.exp(-(np.abs(np.hypot(mx - 668, (my - 357)) - 16.5) / 3.2) ** 2) * ramp(f1 + f2, -.4, 1.2) * .30; fg = np.maximum(fg, ring); fg = np.where(c.town, fg * np.clip(1 - (z - 3.2) / 2.2, 0, .6), fg); fg = G(np.clip(fg, 0, .55), 2.2 * k) * (1 - c.beam * .55); tint = mix(c.full('#837694'), hexc('#c79aa6'), np.clip(ramp(f2, -.2, 1.4) * .4 + c.beam * .5, 0, 1)); C = mix(C, tint * (.60 + .36 * c.cloud[..., None]), fg)
    # 费尔斯头上一小团雨云：一颗颗鼓包堆起来，朝太阳的右上沿镶一点霞粉
    x, y = c.px([[634.5, 311.5]], 12 * c.S)[0]; r_ = np.random.default_rng(5); H = np.zeros_like(xx)
    for _ in range(46): a, b = r_.normal() * 66, abs(r_.normal()) * -15 + 9; q = r_.uniform(15, 34) * (1 - min(abs(a) / 210, .55)); H = np.maximum(H, np.sqrt(np.maximum(1 - ((xx - x - a * k) ** 2 + ((yy - y - b * k) * 1.55) ** 2) / (q * k) ** 2, 0)) * q)
    n = c.haze(.05, 51, 4) * 1.6 + c.haze(.018, 52, 3) * 2.2; body = ramp(G(H, 2.2 * k) + n, 4.5, 13) * (c.zoom < 9); hs = (G(H, 2.6 * k) + n * .8).astype(np.float32); gx, gy = cv2.Sobel(hs, cv2.CV_32F, 1, 0, scale=.125) * k, cv2.Sobel(hs, cv2.CV_32F, 0, 1, scale=.125) * k; lit = np.clip(.34 - gx * .42 + gy * .62, 0, 1.2) * ramp(y + 26 * k - yy, -10 * k, 44 * k); cc = grad(np.clip(lit, 0, 1), [(0, '#26243a'), (.35, '#3f3b56'), (.65, '#75647c'), (1, '#d3a3a2')])
    c.rain = (x, y); keep = 1 - G((c.is_city('fels') & (z > 6.5)) * 1., .8 * k); cl = body * keep; C = mix(C, cc, cl * .93); c.crisp = C.astype(np.float32); return C, np.maximum(fg, cl * .3)


def finish(c, C):
    """和 compose.colour 的收尾一样，给 after 里把双塔的硬边找回来用"""
    ow = c.own_paint; C = np.clip(C, 0, 1); q = lum(C)[..., None]; C = np.clip(q + (C - q) * (1 + .11 * np.maximum(ow, G(c.town * 1., 2 * c.k)))[..., None], 0, 1); C = C + (ramp(C, .0, .86) - C) * .30; return 1 - (1 - np.clip(C, 0, 1)) ** (1.10 + .14 * ow[..., None])


def _after(c, C):
    """双塔的边收干净（笔锋会戳出去一圈毛）；雨是云底下几缕斜丝，很淡"""
    k = c.k; me = c.is_city('cuilin') & (c.D['Position'][..., 2] > 3.2 + .36 * 16); keep = np.clip(G(cv2.dilate(me.astype(np.float32), np.ones((3, 3), np.uint8), iterations=max(1, round(2.2 * k))), .8 * k), 0, 1) * .72; C = mix(C, finish(c, c.crisp), keep); x, y = c.rain; s = c.haze(.35, 81, 2, 1.0, .06) ; xs = c.xx + (c.yy - y) * .30; n = cv2.remap(np.random.default_rng(8).random((1, 4096)).astype(np.float32), ((xs / k * .9) % 4096).astype(np.float32), np.zeros_like(c.xx), cv2.INTER_LINEAR); m = ramp(n, .80, .97) * np.exp(-((c.xx - x) / (120 * k)) ** 4) * ramp(c.yy, y + 8 * k, y + 30 * k) * (1 - ramp(c.yy, y + 60 * k, y + 135 * k)) * (.6 + .4 * np.clip(s, -1, 1)); return mix(C, hexc('#a7a3c4'), np.clip(m, 0, 1) * .26)


def after(c, C):
    """推进用的副本加的：走到跟前（第 4、5 档）时，正中那片红板不要雨丝和笔触留下的污点；越近稍暗一点，化进界面时不刺眼"""
    C = _after(c, C)
    if c.zoom < 9: return C
    dc = np.maximum(c.D['Diffuse Color'][..., :3], 0); v = G((c.is_city('visheim') & (dc[..., 0] > dc[..., 1] * 2.2)).astype(np.float32), .8 * c.k)
    return mix(C, finish(c, c.crisp) * (.94 if c.zoom < 18 else .86), v)

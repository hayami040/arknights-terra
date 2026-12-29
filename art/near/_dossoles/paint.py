"""玻利瓦尔的颜色：雨后落日，桃金的平原一垄亮一垄暗，湿红土，最南一条浓绿的雨林，树海中心泛雾蓝。照 docs/near-art/bolivar.md 第 2、3、6 节。"""
import numpy as np
from overlay import grad, hexc, mix, hexes, borders, lines
from thick import ramp, G, lum
from compose import screen


def colour(c):
    mx, my, k, l, own, land = c.mx, c.my, c.k, c.l, c.own, c.land; mt, gully = c.mt, c.gully; A = {q: c.at(q) for q in ('fld', 'row', 'rowh', 'k0', 'k1', 'k2', 'k3', 'k4', 'tone', 'jung', 'crown', 'jr', 'heart', 'wood', 'pine', 'stone', 'high', 'dry', 'dent', 'pud', 'rail', 'jsoft', 'wcr')}; fld, jung = A['fld'], np.clip(A['jung'], 0, 1)
    c.cloud = cloud = ramp(c.noise(.020, 5, 4, 1, 1.5), -.8, 1.0); patch = ramp(c.noise(.045, 6, 4, .8, 1.6), -.9, 1.1); hill = ramp(G(mt, 2 * k), .10, .5)
    # 低光扫过平原：山影里也不沉死，亮的地方一片片断开
    sweep = np.clip(.55 * c.spot(262, 296, 46, 26) + .50 * c.spot(219, 304, 24, 22) + .35 * c.spot(286, 322, 26, 22), 0, .8) * (.45 + .75 * cloud)
    l2 = np.clip(l * (.84 + .22 * cloud) + (.18 + .28 * sweep) * (1 - .58 * hill) - np.clip(gully, 0, 1) * .07, 0, 1); c.l2 = l2; light = np.clip(.46 + 1.07 * l2, .3, 1.55)[..., None]
    # 草地：影子里是橄榄色的湿草，迎光的草尖才是桃金；草往一个方向倒
    blade = c.noise(1.5, 14, 3, .55, 1.5) * .5 + c.noise(3.6, 15, 2, .5, 1.6) * .5; lg = np.clip(l2 + blade * (.055 + .06 * ramp(l2, .2, .6)) * (1 - .4 * fld), 0, 1)
    Y = grad(lg, [(0, '#1c160e'), (.18, '#33291a'), (.34, '#594026'), (.48, '#8a5a38'), (.62, '#bd774b'), (.76, '#dc9764'), (.88, '#edbd8d'), (1, '#f8dfb4')])
    green = grad(lg, [(0, '#171a0e'), (.2, '#2f361b'), (.40, '#56602c'), (.58, '#8c803c'), (.76, '#cd9f5e'), (.9, '#ecc790'), (1, '#f6dfb0')]); Y = mix(Y, green, np.clip(patch * .70 * (.45 + .55 * ramp(my, 262, 318)) + .14 + .34 * hill * (1 - ramp(l, .45, .75)), 0, .85) * (1 - fld) * (1 - A['dry'] * .8) * (1 - A['high'] * .6))
    # 高原和东边干地
    dry = grad(l2, [(0, '#241912'), (.25, '#54392a'), (.5, '#94674b'), (.72, '#c4906a'), (1, '#efcfa6')]); Y = mix(Y, dry, np.clip(A['high'] * .75 + A['dry'] * .85, 0, .9)); Y = mix(Y, Y * hexc('#8f9a98') * 1.35, np.clip(A['dry'] * ramp(mx, 296, 312) * ramp(c.noise(.4, 8, 3), .1, .9), 0, .6)); Y = mix(Y, np.clip(hexc('#b59a80') * light * 1.05, 0, 1), A['stone'] * .55)
    # 田：垄顶亮、垄沟是湿红土
    r = np.clip(A['rowh'], 0, 1); t = A['tone'][..., None]; leaf = ramp(c.noise(2.6, 9, 3), -.6, 1.0); soil = mix(c.full('#402c1b'), hexc('#6e4630'), np.clip(l2 * 1.2, 0, 1))
    def crop(a, b, tip, q): return np.clip(mix(mix(c.full(a), hexc(b), np.clip(.25 + .75 * leaf, 0, 1)), hexc(tip), np.clip(ramp(r, .62, 1.0) * q * (.35 + .9 * ramp(l2, .18, .62)), 0, 1)) * light, 0, 1)
    top = [crop('#ba6b45', '#d6895a', '#efc294', .66), crop('#66702f', '#93933a', '#cfc45c', .50), crop('#344d2a', '#50703a', '#9cab58', .42), crop('#77733a', '#a68c4a', '#e6ba80', .58), crop('#754631', '#8e553c', '#c98a64', .50)]; F = np.zeros_like(Y); wsum = np.zeros_like(l)
    for i, q in enumerate(top): F += q * A[f'k{i}'][..., None]; wsum += A[f'k{i}']
    F = F / np.maximum(wsum, 1e-3)[..., None]; F = F * (.90 + .24 * t); Y = mix(Y, mix(soil, F, ramp(r, .16, .62)), np.clip(fld * 1.05, 0, 1) * ramp(wsum, .2, .6))
    # 树：田埂的、香蕉林、坡上的针叶
    w = np.clip(A['wood'], 0, 1); tree = grad(np.clip(.40 * A['wcr'] + .55 * l2 + .16 * leaf - .12, 0, 1), [(0, '#13170d'), (.22, '#232c19'), (.42, '#3b4a2a'), (.60, '#64703c'), (.80, '#ab9a5a'), (1, '#ecc991')]); Y = mix(Y, tree, w * .92); Y = mix(Y, tree * hexc('#93a08a') * 1.05, A['pine'] * w * .8)
    # 雨林和树海：越往树海中心越暗、越冷，不给桃金
    v = np.clip(.40 * A['crown'] ** 1.3 + .30 * l2 + .20 * leaf + .20 * (ramp(c.noise(4.2, 16, 3, .8, 1.4), -.5, .9) - .5) + .14 * A['jr'] + .14 * (cloud - .5) - .10, 0, 1); J = grad(v, [(0, '#0b0f08'), (.22, '#161c11'), (.40, '#27321b'), (.58, '#43512b'), (.76, '#707b3e'), (.90, '#a39a56'), (1, '#cdb877')]); J = mix(J, hexc('#e8c98c'), np.clip(ramp(l, .55, .95) * ramp(A['crown'], .45, .9) * .38, 0, .42)); D = grad(v, [(0, '#0c100a'), (.3, '#151c11'), (.6, '#25321d'), (1, '#4d5c3c')]); J = mix(J, D, np.clip(A['heart'] * .95, 0, .8)); Y = mix(Y, grad(l2, [(0, '#10130b'), (.4, '#262a17'), (1, '#6d6a3a')]), ramp(A['jsoft'], .05, .5)); Y = mix(Y, J, jung)
    c.back = np.clip(jung * .68 + fld * .34 + w * .60, 0, .70) * (1 - c.town)          # 厚涂之后掺回多少没抹过的底：大笔一抹就看不出是林子和垄
    # 零碎：水洼反天光，铁路是一条暗的断线，航道浅浅压一道
    Y = mix(Y, hexc('#e9c3a0'), A['pud'] * .75); rl = A['rail'] * ramp(c.noise(.35, 12, 2), -.9, .3) * (1 - w * .8); Y = mix(Y, hexc('#33241a'), np.clip(rl * .62, 0, 1)); Y = Y * (1 - .10 * A['dent'] * own)[..., None]
    peach = np.clip((1 - jung) * (1 - w) * (1 - .75 * A['k1'] - .8 * A['k2']) * (.55 + .45 * ramp(l2, .15, .6)), 0, 1); Y = mix(Y, np.clip(Y * np.array([1.06, .960, 1.00], np.float32), 0, 1), peach)          # 收尾会往黄里带，先往桃色拨回来，和炎的金分开
    halo = np.clip(G(own, 24 * k) * 1.35, 0, 1) ** 1.3 * .50; ow = np.clip(np.maximum(np.maximum(own, halo * land), jung * .97), 0, 1); ow = np.maximum(ow, ramp(G(A['jsoft'], 4 * k), .1, .6) * .75)
    return dict(land=np.clip(Y, 0, 1), own=ow, light=l2)


def city(c, B):
    """多索雷斯的海：把五级色阶抹成连续的，深处再沉一点；别的不动"""
    dc = c.D['Diffuse Color']; me = c.is_city('duosuoleisi'); m = (me & (dc[..., 2] > dc[..., 0] * 2.2) & (dc[..., 2] > .035) & (c.up > .9)).astype(np.float32); s = 4.5 * c.k; w = np.maximum(G(m, s), 1e-3)[..., None]; q = np.dstack([G(B[..., i] * m, s) for i in range(3)]) / w; f = lum(B)[..., None] / np.maximum(lum(q)[..., None], .02); q = q * np.clip(1 + (f - 1) * .55, .6, 1.6)          # 颜色抹匀，光影留一半多
    c.waves = m; return mix(B, q, m)


def finish(c, C):
    """和 compose.py 里的收尾一样的调子：存一份没上笔触的底，厚涂之后林子和田里掺回去一点"""
    C = mix(c.full('#0a0f13'), C, np.clip(c.fade, 0, 1) ** 1.5); C = np.clip(C, 0, 1); q = lum(C)[..., None]; ow = np.maximum(c.own_paint, G(c.town * 1., 2 * c.k)); C = np.clip(q + (C - q) * (1 + .11 * ow)[..., None], 0, 1); C = C + (ramp(C, .0, .86) - C) * .30; return 1 - (1 - np.clip(C, 0, 1)) ** (1.10 + .14 * c.own_paint[..., None])


def quiet(c, C):
    """版图亮边有几小段会被看成多出来的关系线：树海里那截、贴着佩德洛那条线的一截，和多索雷斯北边、西边从头像底下露出来的几截。把这几段用周围的颜色补掉"""
    k = c.k; ho, corners, _ = hexes(c.L['hex_file']); ho = {q: x for q, x in ho.items() if x == c.L['id']}; m = np.zeros((c.h, c.w), np.float32)
    for a, b in borders(ho, corners)[c.L['id']]: p = c.px(a + (b - a) * np.linspace(0, 1, 9)[:, None], .25 * c.S); m = np.maximum(m, lines(c.h, c.w, list(zip(p[:-1], p[1:])), 11 * k))
    z = np.maximum(ramp(G(c.at('jsoft'), 3 * k), .08, .35), (((c.mx > 194) & (c.mx < 256) & (c.my < 268)) | ((c.mx > 194) & (c.mx < 206) & (c.my < 277)) | ((c.my > 353) & (c.mx < 292))) * 1.)
    for q in c.L['people'].values(): x, y = c.px([q], 7 * c.S)[0]; z = np.maximum(z, 1 - ramp(np.hypot(c.xx - x, c.yy - y) / k, 62, 92))          # 头像边上也别有线头
    m = G(np.clip(m * z, 0, 1) * (1 - c.town), 1.5 * k); free = np.clip(1 - m * 1.6, 0, 1) * (1 - c.town) + 1e-4; w = G(free, 7 * k); q = np.dstack([G(C[..., i] * free, 7 * k) for i in range(3)]) / np.maximum(w, 1e-4)[..., None]; return mix(C, q, np.clip(m * 1.5, 0, 1) * (1 - c.town))


def air(c, C):
    """低光从北边天上压过来，桃色的薄雾贴在平原远处；树海里是冷雾"""
    C = quiet(c, C)
    k, u, v, xx, yy = c.k, c.u, c.v, c.xx, c.yy; ow = G(c.own_paint, 30 * k); ray = np.exp(-((u - .56 + v * .16) / .36) ** 2) * (1 - ramp(v, .02, .66)) * (.80 + .30 * c.haze(.004, 44, 3, .9, .35)); C = screen(C, np.clip(ray * c.L.get('ray', .40) * (.30 + .70 * ow), 0, .55)[..., None] * hexc('#eaa277'))
    f1 = c.noise(.030, 31, 5, .7, 1.8); f2 = c.haze(.008, 32, 5, .4, 2.6); jung = np.clip(c.at('jung'), 0, 1); cold = np.clip(c.at('heart') * ramp(f1 * .7 + f2 * .9, .1, 1.7) * .26 + jung * ramp(f1, .5, 1.6) * .05, 0, .28) * (1 - .6 * c.town); C = mix(C, hexc('#5c7480') * (.66 + .30 * c.cloud[..., None]), G(cold, 2 * k))
    warm = np.clip(ow * (1 - jung) * ramp(270 - c.my, -34, 34) * ramp(f1 + f2 * .6, .1, 1.6) * .30, 0, .3) * np.where(c.town, .15, 1); warm = G(warm, 2 * k); C = mix(C, hexc('#d9a583') * (.60 + .36 * c.cloud[..., None]), warm); c.crisp = finish(c, C); return C, np.maximum(cold, warm)


# ---------- 只有推进用的副本才有的：海面不接影子和光带，水色一档一档靠到界面那块布的青蓝 ----------
TIDE = [(.0908, '#57596c'), (.133, '#5c7484'), (.174, '#619a9c'), (.246, '#66b3ad'), (.332, '#68c8bc')]          # 本色的蓝有多亮 → 成品里该是什么颜色；最后一档是近景图上浅湾晒亮的地方
CLOTH = '#27cde3'          # 布，和 site/orgs/dossoles 的底色一致
SHARE = [0, .25, .5, .75, 1]          # 第 1 到 5 档各靠过去几成


def tide(c, C):
    dc = c.D['Diffuse Color']; k = c.k; me = c.is_city('duosuoleisi'); water = (me & (dc[..., 2] > dc[..., 0] * 2.2) & (dc[..., 2] > .035) & (c.up > .9)).astype(np.float32)
    if water.max() == 0: return C
    blue = G(dc[..., 2] * water, 4.5 * k) / np.maximum(G(water, 4.5 * k), 1e-3); keys = [q for q, _ in TIDE]; base = np.dstack([np.interp(blue, keys, [hexc(h)[i] for _, h in TIDE]) for i in range(3)]).astype(np.float32)
    level = int(str(c.L['wdir'].parent.name).split('_')[-1]); share = SHARE[level - 1]; base = base + (hexc(CLOTH) - base) * share
    # 笔触：横着的淡痕，走近了变大、变淡；明暗差压在 ΔE 6 以内
    z = 2 ** (level - 1); mark = (c.haze(.020 / z ** .3, 71, 4, .10, 3.0) * .55 + c.haze(.060 / z ** .3, 72, 4, .16, 3.0) * .45); base = base * (1 + np.clip(mark, -1.6, 1.6) * .020 * (1 - .45 * share))[..., None]
    vg = np.clip(1 - .40 * (((c.u - .5) / .66) ** 2 + ((c.v - .48) / .66) ** 2) ** 1.7, .25, 1)[..., None]          # 存图前还要压一遍暗角，先还回去
    return mix(C, np.clip(base / np.maximum(vg, .5) if share == 1 else base, 0, 1), G(water, .55 * k))


def after(c, C):
    """厚涂抹平了的树冠和垄，掺回去一点；再把海面换掉"""
    return tide(c, mix(C, c.crisp, G(c.back, .6 * c.k)))

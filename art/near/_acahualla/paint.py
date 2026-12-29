"""萨尔贡自己的颜色：午后的亮沙、褐影、青绿的河、河边的田和草野、山以东的雨林、南边的焦沙。颜色照 docs/near-art/sargon.md 第 2 节，光照第 3 节。
明暗不用共用的 c.l：太阳高，共用那条曲线会把沙地全推到最亮。这里用“受光多少”自己算：平地迎着太阳是 .72，正对太阳是 .9，影子里是 .1 上下"""
import numpy as np, cv2
from overlay import grad, hexc, mix, seg_dist
from thick import ramp, G, lum
from compose import screen
from overlay import hexes, borders, lines
RIVER = [(386, 503), (383, 520), (378, 537), (375, 546), (366, 555), (360, 561), (354, 570), (350, 577), (346, 584), (341, 586), (335, 586), (324, 592), (311, 601), (298, 613), (288, 624), (281, 638), (275, 655), (265, 677), (259, 688)]
SAND = [(0, '#2b1b16'), (.12, '#47302a'), (.32, '#8d6550'), (.50, '#c59b7e'), (.68, '#e6c8ae'), (.84, '#f0d8c3'), (1, '#fae9d9')]
ROCK = [(0, '#1f1512'), (.12, '#3a2721'), (.34, '#6b4a3a'), (.55, '#94705a'), (.75, '#bd9a7e'), (1, '#e0c4a8')]
GRASS = [(0, '#1f2314'), (.14, '#363b20'), (.40, '#5f6838'), (.65, '#858c4f'), (.85, '#a5a767'), (1, '#c8c48c')]
WOOD = [(0, '#0f160e'), (.14, '#1b2618'), (.34, '#33482f'), (.55, '#4a7050'), (.72, '#669b62'), (.88, '#8cb56c'), (1, '#bcd08c')]
SCORCH = [(0, '#24140f'), (.12, '#452a1e'), (.34, '#83502f'), (.52, '#a96d42'), (.72, '#c98b56'), (.88, '#dca66f'), (1, '#efc592')]


def shade(c):
    """受光多少，0～1：渲染的光除掉地面自己的颜色"""
    dc = np.maximum(lum(c.D['Diffuse Color'][..., :3]), .012); s = lum(c.raw) / dc; flat = np.median(s[c.land & (c.up > .985) & (s > .6)]); return np.where(c.land, 1 - np.exp(-1.28 * s / flat), c.l).astype(np.float32)


def fields(c):
    """河边的田：一片一片，片里分成窄长的条，条的方向每片不一样。返回颜色和田埂"""
    a, b = c.X * .985 + c.Y * .17 + c.noise(.05, 91, 3) * .5, -c.X * .17 + c.Y * .985 + c.noise(.05, 92, 3) * .5; R = np.random.default_rng(5).random((6, 97, 97)).astype(np.float32); ix = np.floor(a / 8.8); i = (ix % 97).astype(int); t = b / 6.4 + R[0, i, 7]; iy = np.floor(t); j = (iy % 97).astype(int); q = lambda n: R[n, i, j]; fx, fy = (a / 8.8 - ix) * 8.8, (t - iy) * 6.4; w = 1.1 + 1.1 * q(1); u = np.where(q(2) > .45, fx, fy) / w; k = np.floor(u); r = R[3, (i * 5 + j * 11 + k.astype(int) * 17) % 97, (j * 3 + k.astype(int) * 7) % 97]
    fam = np.stack([np.stack([hexc(z) for z in f]) for f in (('#7c8a48', '#8f9853', '#687a3e'), ('#5c7240', '#4f6539', '#6d8247'), ('#a88f64', '#bda373', '#927b54'), ('#b0a35e', '#99984f', '#c0b06c'))]); col = fam[np.clip((q(4) * 4).astype(int), 0, 3), np.clip((r * 3).astype(int), 0, 2)]
    e = np.maximum(1 - ramp(np.minimum(np.minimum(fx, 8.8 - fx), np.minimum(fy, 6.4 - fy)), .10, .34), (1 - ramp(np.minimum(u - k, 1 - (u - k)) * w, .02, .16)) * .45); return col, e


def colour(c):
    mx, my, at = c.mx, c.my, c.at; L = c.L; l = c.sh = shade(c); n1, n2, n3 = c.noise(.014, 5), c.noise(.05, 6, 5), c.noise(.12, 7, 4, .5, 2.2)
    stone, grass, field, tree, crown, scorch, salt, wet, hole, lee = (at(q) for q in ('stone', 'grass', 'field', 'tree', 'crown', 'scorch', 'salt', 'wet', 'hole', 'lee')); hill = ramp(c.mt, .10, .42); wood = at('wood')
    l2 = np.clip(l * (1 + .10 * n1 * .6 + .035 * n2), 0, 1)
    C = grad(l2, SAND); C = mix(C, C * hexc('#e9c6a8') * 1.02, np.clip(ramp(n1, -.2, 1.1) * .55, 0, 1)); C = mix(C, C * hexc('#d9ae90'), np.clip(ramp(n3 + n2 * .4, .35, 1.3) * .50, 0, 1))          # 大片沙：浅的、粉一点的、背风的几种，不是一张白纸
    crest = at('crest'); C = mix(C, C * hexc('#94674f') * .98, np.clip(lee * 1.05, 0, .94)); C = mix(C, hexc('#fdeee0') * (.30 + .85 * l2[..., None]), np.clip(crest * .62, 0, .66))          # 沙丘：丘脊一道利的线，一边亮一边褐
    red = grad(np.clip(l2 * 1.02, 0, 1), SCORCH); C = mix(C, red, np.clip(scorch * (.82 + .2 * n2), 0, 1)); C = mix(C, mix(hexc('#8a6d5a') * np.ones_like(C), hexc('#e9ddd0'), l2 * 1.05), np.clip(salt * ramp(n2 + .3, -.4, .5), 0, 1) * .8)
    rk = grad(np.clip(l2 * .96, 0, 1), ROCK); C = mix(C, rk, np.clip(np.maximum(hill * ramp(c.up, .995, .90), stone * .85), 0, 1)); C = mix(C, C * hexc('#8a6a55'), np.clip(c.gully * .55, 0, .6) * hill)
    gr = grad(np.clip(l2 * (.92 + .10 * n2), 0, 1), GRASS); C = mix(C, gr, np.clip(grass * (.50 + .55 * ramp(n2 + n3 * .6, -.7, .7)), 0, .94))
    fc, e = fields(c); fl = fc * (.20 + 1.0 * l2[..., None]) * (1 + .10 * n2)[..., None]; fl = fl * (1 - .30 * e)[..., None]; c.crop = fl, np.clip(field * (1 - tree * .8) * ramp(n2 * .55 + field * 1.7, .45, 1.0), 0, .95); C = mix(C, *c.crop)
    C = mix(C, hexc('#8d6a52') * (.25 + l2[..., None]), np.clip(wet * (1 - field * .4), 0, .85))
    tall = ramp(crown, .10, .72); corner = ramp(mx + (my - 600) * .5, 478, 508) * ramp(my, 640, 662); lw = np.clip((.15 + .80 * l2) * (.40 + .78 * tall ** 1.3) * (1 + .10 * n2 + .12 * n1) * (1 - .50 * corner), 0, 1); wd = grad(lw, WOOD); warm = ramp(n1 + n2 * .5, -.1, 1.3); wd = mix(wd, wd * np.array([1.22, 1.06, .80], np.float32), warm * .55); wd = mix(wd, wd * np.array([.98, .82, .60], np.float32), (1 - wood) * .85); wd = mix(wd, hexc('#202b1d') * (.55 + .6 * l2[..., None]), np.clip((1 - ramp(crown, .02, .20)) * .75 + hole, 0, 1)); C = mix(C, wd, np.clip(tree * 1.05, 0, 1))
    dry = wood * hill * (1 - tree); C = mix(C, wd, dry * .6)
    hz = ramp(-my, -560, -470); C = mix(C, hexc('#e4cdbb') * (.42 + .72 * l2[..., None]), hz * .40 * (1 - tree))          # 往北去的远沙：两档浅色，发虚
    own = np.clip(np.maximum(c.own, ramp(my + n1 * 7 + n2 * 2, 507, 530) * (1 - ramp(mx + n1 * 5 - (my - 520) * .2, 470, 486) * ramp(-my, -536, -524))), 0, 1); cx, cy = L['cities']['menat']['at']; q = np.hypot(mx - cx, my - cy) / L['cities']['menat']['r']; C = C * (1 - .16 * np.exp(-(q / 1.75) ** 4) * (1 - np.exp(-(q / 1.05) ** 8)))[..., None]; C = C * (1 - .09 * c.spot(396, 640, 60, 26) * (1 - tree))[..., None]          # 正南那片沙是最大的一块亮地，压一点，别抢主城
    return dict(land=C, own=own, light=l2)


def water(c, C):
    """河和湖：青绿，岸边浅一圈；东北的内海：深青，近岸绿松石，贴岸一道白"""
    C = mix(C, c.crop[0] * .92, c.crop[1] * .72 * c.land)          # 主城脚下那圈墨色把田盖住了，补回来：深，但看得见一块一块的田
    (cx, cy), R = c.L['cities']['menat']['at'], c.L['cities']['menat']['r']; q = np.hypot(c.mx - cx, c.my - cy) / R; C = mix(C, hexc('#d9b896') * (.26 + .92 * c.light[..., None]), (1 - ramp(q + .06 * c.noise(.09, 32), .78, 1.0)) * .82 * c.land)          # 城里的地是浅沙，不跟着变墨
    k, S = c.k, c.S; mx, my = c.mx, c.my; s1, s2 = c.haze(.030, 9, 5, .16, 3.0), c.haze(.075, 19, 4, .22, 3.2); d = np.clip(-c.d, 0, 60 * S) / S
    ours = ramp(mx, 440, 462) * ramp(my + s1 * 4, 512, 545); lake = (1 - ramp(mx, 300, 330)); warm = np.clip(np.maximum(ours, lake), 0, 1)
    grey = mix(c.full('#101d24'), hexc('#2a454d'), np.clip(np.exp(-d / 10) * .6 + s2 * .08, 0, 1)); sea = mix(c.full('#17434f'), hexc('#2a6f73'), np.clip(np.exp(-d / 7) * .85 + s1 * .10 + s2 * .06, 0, 1)); sea = mix(sea, hexc('#4f9f94'), np.clip(np.exp(-d / 1.6) * .6, 0, 1)); sea = sea + np.clip(ramp(s1 + s2 * .4, .6, 2.1) * .10, 0, .3)[..., None] * hexc('#cfe6d8'); foam = np.exp(-((d - .35) / .28) ** 2) * ramp(s2 + s1 * .4, -.4, .6); sea = mix(sea, hexc('#dfeee2'), foam * .38)
    sm = G(c.sea * 1., .7 * k); C = mix(C, mix(grey, sea, warm), sm)
    wat = np.clip(c.riv * 1.25, 0, 1) * (1 - sm) * (1 - G(c.town * 1., .5 * k)); far = ramp(my, 506, 536); deep = ramp(G(wat, 2.2 * k), .55, .97); r = mix(c.full('#5a9a88'), hexc('#2f7674'), deep); r = r + (.07 * s1 + .05 * s2)[..., None] + (ramp(s1 + s2 * .6, .7, 1.9) * .22)[..., None] * hexc('#dff0e2'); w = wat * (.35 + .65 * far); C = mix(C, r, w * .97); return C, np.clip(wat * far, 0, 1)


def city(c, B):
    """沙漠里几座城的墙收一点橙，回到卡里的灰黄；阿卡胡拉的树和外面的林子调成一个绿；首都蒙一层光，看不清"""
    lb = lum(B)[..., None]; warm = ramp(B[..., 0] - B[..., 2], .10, .34) * ramp(.62 - np.abs(B[..., 0] - B[..., 1]) * 2, .10, .40) * c.town * (1 - c.is_city('akahula')); B = mix(B, lb * np.array([1.12, .985, .80], np.float32), warm * .42)
    dc = c.D['Diffuse Color'][..., :3]; green = c.is_city('akahula') * ramp(dc[..., 1] - np.maximum(dc[..., 0], dc[..., 2]), .005, .04); B = mix(B, np.clip(B * np.array([1.04, 1.16, 1.22], np.float32) + .010, 0, 1), green); m = c.is_city('shaer') * 1.; red = c.is_city('chijiao') * ramp(dc[..., 0] - 2.2 * dc[..., 1], .02, .10); B = mix(B, np.clip(B * np.array([1.45, 1.12, 1.05], np.float32), 0, 1), red); return mix(B, hexc('#d9b98c') * (.40 + .72 * lum(B)[..., None]), m * .32)


def air(c, C):
    """瀑布脚下的水汽；南边地平线的热气；北边远处淡下去"""
    k = c.k; f1 = c.haze(.010, 31, 5, .7, 1.4); (x, y), r = c.L['cities']['akahula']['at'], c.L['cities']['akahula']['r']; m = np.exp(-(np.hypot((c.mx - (x - .24 * r)) / (.36 * r), (c.my - (y - .38 * r)) / (.17 * r))) ** 2) * (.62 + .40 * f1); far = ramp(-c.my, -548, -470) * c.own_paint * (.40 + .15 * f1); fg = np.clip(np.maximum(m * .80, far * .45), 0, .5); fg = G(fg, 3 * k); tint = mix(c.full('#e2ece6'), hexc('#c9bfba'), ramp(-c.mx, -450, -400)); return mix(C, tint, fg), fg


def after_near(c, C):
    """版图朝着米诺斯那一侧的亮边。共用的亮边会把每一格的边都描出来，而格子之间的空地也是萨尔贡的地，描了像在自家地上画线，所以关掉了，只在北边描"""
    L, k = c.L, c.k; ho, corners, _ = hexes(L['hex_file']); mine = {q: x for q, x in ho.items() if x == L['id']}; cen = np.array([np.array(corners(*q)).mean(0) for q in mine]); sun = np.array([np.sin(c.az), -np.cos(c.az)]); M = np.zeros((c.h, c.w), np.float32)
    for a, b in borders(mine, corners)[L['id']]:
        e = b - a; nr = np.array([e[1], -e[0]]) / np.hypot(*e); m = (a + b) / 2; nr = nr if nr @ (m - cen[np.hypot(*(cen - m).T).argmin()]) > 0 else -nr; f = float(nr @ sun)
        if f < .05 or m[1] > 522 or m[0] > 366: continue
        s = np.linspace(0, 1, 9)[:, None]; p = c.px(a + (b - a) * s, .25 * c.S)
        if ((p > -2000) & (p < 2 * c.w + 2000)).all(): M = np.maximum(M, lines(c.h, c.w, list(zip(p[:-1], p[1:])), 1.5 * k) * (.25 + .75 * f))
    M = M * (1 - G(c.town * 1., .6 * k)) * (1 - .8 * ramp(c.mt, .1, .4)); C = screen(C, (G(M, 3 * k) * .55)[..., None] * hexc('#c99a6c')); return mix(C, hexc('#f6dcc0'), M * .72)


def dusk(c, C):
    """推进专用：钻进树冠以后，树底下不是死黑，慢慢透出地图上那种深绿 #495139，最后才化得过去。只提暗处，越近提得越多"""
    near = float(np.clip((np.log2(330 / c.L['camera']['dist']) - 2.2) / 2.0, 0, 1)); near = near * near * (3 - 2 * near)
    if near <= 0: return C
    l = C @ np.array([.3, .59, .11], np.float32); k = np.clip(1 - l / .30, 0, 1)[..., None] * near * .86; return (C * (1 - k) + np.array([.247, .278, .190], np.float32) * k).astype(np.float32)


def after(c, C): return dusk(c, after_near(c, C))

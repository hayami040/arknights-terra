"""炎国近景成品：上色、江面反光、雾 → 一笔一笔厚涂 → 关系线、头像、字。
用法：art/r.sh art/near/paint_near.py 渲染.npz 名单.json 输出.png [--nopaint 不上笔触，看颜色] [--bare 不放人和字]
地形的各层来自 out/near/world_f.npz。颜色照 docs/near-art/yan.md 第 2 节。"""
import json, pathlib, sys, time, numpy as np, cv2
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE), str(ROOT / 'art/c'), str(ROOT / 'art')]
import brush
from thick import ramp, srgb, lum, G, flow, segments
from thick_comp import hexc, mix, fbm
from terra_comp import view, hexes, borders, lines
from sketch import load, seg_dist, grad, RIVER, RIVER2, GLOW, overlay
screen = lambda C, L: 1 - (1 - C) * (1 - np.clip(L, 0, .97)); NOP = '--nopaint' in sys.argv

def colour(D, W, L, k):
    """画之前的目标色。返回颜色、水的范围、雾、笔要细到什么程度"""
    px, at, mx, my = view(D, W); h, w = mx.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w, yy / h; idx = np.round(D['Object Index']).astype(int); sea = idx == 2; town = idx >= 10; land = idx == 1
    c = np.maximum(D['Combined'][..., :3], 0); d, riv, own, mt, gully, pad, wood, sand, rock, terr = (at(q) for q in ('d', 'riv', 'yan', 'mt', 'gully', 'pad', 'wood', 'sand', 'rock', 'terr')); fade = np.where(sea, 1, at('fade')); far = 1 - ramp(my, 110, 235); n = D['Normal']; up = np.clip(n[..., 2], 0, 1)
    T = srgb(c * 2.35 / (1 + c * 1.05)).astype(np.float32); l = np.clip(lum(T), 0, 1); az, el = np.deg2rad(20), np.deg2rad(17); lit = np.clip(n[..., 0] * np.sin(az) * np.cos(el) + n[..., 1] * np.cos(az) * np.cos(el) + n[..., 2] * np.sin(el), 0, 1)
    # 邻国：远景那种灰
    E = mix(np.repeat(l[..., None], 3, -1), T, np.full((h, w), .45, np.float32)) * hexc('#b0bbc6') * .80; E = mix(E, E * hexc('#8e99a6') * 1.1, np.clip(gully * .5, 0, .6)); E = mix(E, hexc('#4d5d6b'), np.clip(far ** 1.4 * .62, 0, .7))
    # 炎：墨打底，朝光的坡、脊、梯田边是金，影子里带一点冷
    cloud = ramp(fbm(mx, my, .016, 5, 4, 1, 1.3), -.9, 1.0); beam = np.exp(-(np.hypot((mx - 1036) / 80, (my - 262) / 48)) ** 2); l2 = np.clip(l * (.74 + .28 * cloud + .30 * beam) - np.clip(gully, 0, 1) * .05, 0, 1); plain = (1 - ramp(G(mt, 3 * k), .02, .22)) * own; l2 = l2 * (1 - .26 * plain * (1 - .45 * sand) * (1 - ramp(my, 296, 316)))          # 城和城之间沉一档，城才跳得出来
    Y = grad(l2, [(0, '#0f1719'), (.22, '#1e2626'), (.38, '#453627'), (.54, '#93693a'), (.70, '#cf9b54'), (.86, '#f0c68a'), (1, '#ffe6bd')]); dune = grad(l2, [(0, '#2c2119'), (.32, '#754f33'), (.62, '#cda27a'), (.84, '#ecc79b'), (1, '#fbe4c4')]); Y = mix(Y, dune, np.clip(sand * 1.1 + ramp(956 - mx, 0, 22) * own * .7, 0, 1)); Y = mix(Y, Y * hexc('#a8795a') * 1.25, rock * .6)
    south = ramp(my, 296, 318); grass = grad(l2, [(0, '#0f1a1a'), (.32, '#28392f'), (.56, '#64734a'), (.76, '#b7a765'), (1, '#f0dba4')]); Y = mix(Y, grass, south * .82 * (1 - sand)); Y = mix(Y, grad(l2, [(0, '#0d1615'), (.35, '#22332a'), (.62, '#4f6141'), (.85, '#9c9552'), (1, '#dcc583')]), wood * .85)
    s0 = fbm(mx, my, .21, 61, 4, 1, 1); Y = mix(Y, mix(np.broadcast_to(hexc('#8b7b5a'), Y.shape), hexc('#f2d6a0'), np.clip(.35 + .4 * s0 + l * .5, 0, 1)), pad * .50)                       # 梯田里的水反着天光
    crop = ramp(fbm(np.floor(mx / 2.1 + my / 9), np.floor(my / 1.5), .37, 62, 1), .2, .8) * own * (1 - sand) * (1 - ramp(mt, .02, .12)) * np.exp(-(np.hypot((mx - 992) / 34, (my - 262) / 17)) ** 4) * land; Y = mix(Y, Y * hexc('#8fa070') * 1.5, crop * .5)                                    # 大荒城外的田块
    ow = np.maximum(own, sand * .92 * ramp(mx, 878, 914)); C = mix(E, Y, ow)
    for q, p in L['cities'].items():
        r = p['r']; dd = np.hypot(mx - p['at'][0], my - p['at'][1]) / r
        if q == 'baizao': C = C + (hexc('#1b211f') - C) * (np.exp(-(dd / 1.26) ** 6) * .82 * (1 - town))[..., None]
        C = screen(C, hexc(GLOW[q]) * (np.exp(-(dd / 1.12) ** 2) * (.30 if q == 'baizao' else .42) * (.35 + l2))[..., None])
    # 水
    r1, r2 = seg_dist(mx, my, RIVER), seg_dist(mx, my, RIVER2); s1 = fbm(xx / k, yy / k, .030, 9, 5, .16, 3.0); s2 = fbm(xx / k, yy / k, .075, 19, 4, .22, 3.2); bay = np.exp(-(np.hypot((mx - 1048) / 26, (my - 348) / 34)) ** 2); shore = np.exp(np.clip(d, -60, 0) / 3.2)
    S = mix(np.broadcast_to(hexc('#0d1a21'), C.shape), hexc('#27434c'), np.clip(np.exp(np.clip(d, -60, 0) / 10) * .6 + s2 * .08, 0, 1)); S = S + (np.clip(ramp(s1, .1, 1.5) * (bay * .95 + .05) + ramp(s2, .5, 1.8) * bay * .4, 0, 1))[..., None] * hexc('#eec07e') * .62 + (bay * .12)[..., None] * hexc('#f0c283'); sm = G(sea * 1., .7 * k); C = mix(C, S, sm)
    inside = np.clip(ramp(my + (mx - 960) * .3, 212, 236), 0, 1); wat = np.clip(np.maximum(riv * np.where(r2 < 6, ramp(.62 + .055 * np.maximum(my - 285, 0) ** .75 + .34 * fbm(mx, my, .30, 71, 3) - r2, 0, .45), 1) * (1 - sm * (r2 < 6)), G((sea & (r1 < 11) & (my < 350)) * 1., 1.1 * k) * np.exp(-(np.maximum(my - 322, 0) / 16) ** 2)), 0, 1) * (1 - G(town * 1., .5 * k))
    core = np.exp(-(r1 / (1.0 + ramp(my, 284, 330) * 3.4)) ** 2); glit = grad(np.clip(.30 + .36 * core + .22 * s1 + .16 * s2, 0, 1), [(0, '#7a5230'), (.35, '#b57c3e'), (.62, '#e2ae68'), (.85, '#ffd99c'), (1, '#fff0cf')]); small = (r2 < 6) * 1.; glit = mix(glit, mix(np.broadcast_to(hexc('#4a4a3c'), C.shape), glit, np.clip(.38 + .55 * ramp(s2 + s1 * .5, -.4, 1.3) * ramp(1.3 - r2, 0, 1.2), 0, 1)), small); C = mix(C, mix(np.broadcast_to(hexc('#5d7078'), C.shape), glit, inside), wat * .96); C = screen(C, (G(wat * inside * (1 - .6 * small), 7 * k) * .42)[..., None] * hexc('#e0a050')); bank = np.clip(G(wat, 1.6 * k) - wat, 0, 1) * land; C = C * (1 - bank * .9)[..., None]
    # 版图的边：朝太阳的亮成金线，背光的沉进墨里
    ho, corners, _ = hexes(); ho = {q: x for q, x in ho.items() if x == 'yan'}; cen = np.array([np.array(corners(*q)).mean(0) for q in ho]); sun = np.array([np.sin(az), -np.cos(az)]); M = np.zeros((h, w), np.float32); dk = M.copy()
    for a, b in borders(ho, corners)['yan']:
        e = b - a; nr = np.array([e[1], -e[0]]) / np.hypot(*e); m_ = (a + b) / 2; nr = nr if nr @ (m_ - cen[np.hypot(*(cen - m_).T).argmin()]) > 0 else -nr; f = float(nr @ sun); s = np.linspace(0, 1, 9)[:, None]; p = px(a + (b - a) * s, .25); g = lines(h, w, list(zip(p[:-1], p[1:])), 1.5 * k)
        if f > .05: M = np.maximum(M, g * (.25 + .75 * f))
        else: dk = np.maximum(dk, g)
    free = (1 - G(town * 1., .6 * k)) * (1 - G(sea * 1., .8 * k)) * (1 - np.clip(G(wat, 4 * k) * 3, 0, 1)); M *= free; dk *= free; C = C * (1 - np.clip(G(dk, 3 * k) * 1.4, 0, .5))[..., None]; C = screen(C, (G(M, 3 * k) * .75)[..., None] * hexc('#c98f4c')); C = mix(C, hexc('#f4d09a'), M * .80)
    # 城：本色、受光、窗里的灯
    gain = np.full((h, w), 2.2, np.float32)
    for i, q in enumerate(L['cities']): gain[idx == 10 + i] = L.get('gain', {}).get(q, 2.2)
    B = c * gain[..., None]; B = srgb(B / (1 + B * .55)).astype(np.float32); B = B * np.array([1.05, .985, .90], np.float32); sh = 1 - ramp(lum(B), .05, .5); B = B + sh[..., None] * np.array([-.006, .004, .016], np.float32); red = (D['Diffuse Color'][..., 0] > .25) & (D['Diffuse Color'][..., 1] < .12); B = B * (1 - .30 * ramp(262 - my, 0, 20) * (idx == 10) * (1 - G(red * 1., .6 * k)))[..., None]; B = np.where((red & (idx == 10))[..., None], B * 1.12, B); B = np.clip(B, 0, 1); lb = lum(B)[..., None]; B = np.clip(lb + (B - lb) * 1.10, 0, 1); B = B + (ramp(B, .02, .96) - B) * .35; C = mix(C, B, G(town * 1., .40 * k)); em = np.clip(D['Emission'][..., :3], 0, 1.6) * town[..., None]; C = screen(C, np.dstack([G(em[..., i], 2.2 * k) * .50 + G(em[..., i], 9 * k) * .55 for i in range(3)]))
    # 太阳在北边天上偏右，低低压过来
    ray = np.exp(-((u - .60 + v * .10) / .34) ** 2) * (1 - ramp(v, .0, .62)) * (.80 + .30 * fbm(xx / k * .9 + yy / k * .35, yy / k * .2, .004, 44, 3)); C = screen(C, np.clip(ray * L.get('ray', .55) * (.35 + .65 * G(ow, 40 * k)), 0, .6)[..., None] * hexc('#e8b070'))
    # 雾：贴江谷、石峰脚、坡下；越低越浓
    z = np.maximum(D['Position'][..., 2], 0); f1 = fbm(mx, my, .024, 31, 5, .7, 1.8); f2 = fbm(xx / k, yy / k, .008, 32, 5, .4, 2.6); low = 1 - ramp(z, 5.0, 9.5); fg = np.maximum(np.exp(-(r1 / 13) ** 2), np.exp(-(r2 / 6) ** 2) * .5) * ramp(f1 + f2 * .5, -.2, 1.3) * .56 + np.exp(-(np.hypot((mx - 991) / 34, (my - 291) / 11)) ** 2) * .46 + np.exp(-(np.hypot((mx - 1060) / 44, (my - 309) / 8)) ** 2) * .20 + ramp(mt, .1, .5) * low * ramp(f1, .0, 1.2) * .42 + sand * ramp(f1 + f2, .5, 1.8) * .30
    fg = np.clip(fg * ramp(my, 205, 240) * np.where(town, np.clip(1 - (z - 6.) / 5, 0, .55), 1), 0, .62); fg = G(fg, 2.0 * k) * (1 - wat * .72); tint = mix(np.broadcast_to(hexc('#b19fa7'), C.shape), hexc('#dcb58c'), np.clip(ramp(f2, -.4, 1.2) * .55 + sand * .7, 0, 1)); C = mix(C, tint * (.62 + .38 * cloud[..., None]), fg)
    C = mix(np.broadcast_to(hexc('#0a0f13'), C.shape), C, np.clip(fade, 0, 1) ** 1.5); C = np.clip(C, 0, 1); lc = lum(C)[..., None]; C = lc + (C - lc) * (1 + .11 * np.maximum(ow, G(town * 1., 2 * k)))[..., None]; C = np.clip(C, 0, 1) * 1.0; C = C + (ramp(C, .0, .86) - C) * .30; C = 1 - (1 - np.clip(C, 0, 1)) ** (1.10 + .14 * ow[..., None])          # 收尾：炎国提亮、提鲜，邻国只轻轻带一下
    return np.clip(C, 0, 1).astype(np.float32), wat, M, fg, town, idx, (px, mx, my)

def crack(C, L, px, k):
    """岁陵：地上裂开的口子，外沿焦黑，里头透暗红"""
    h, w = C.shape[:2]; sx, sy = L['suiling']; r = np.random.default_rng(3); u = np.linspace(-1, 1, 41); wob = np.cumsum(r.normal(size=41)) * .16; wob -= np.linspace(wob[0], wob[-1], 41); mid = np.stack([sx + u * 5.8, sy - u * 1.6 + wob + r.uniform(-.30, .30, 41)], -1); wd = (1 - np.abs(u) ** 1.6) * .62 * r.uniform(.35, 1.3, 41); P = [np.concatenate([mid - np.stack([0 * wd, wd], -1), (mid + np.stack([0 * wd, wd], -1))[::-1]])]
    for i, a in ((12, 1.0), (21, -.9), (29, .8)): t = np.linspace(0, 1, 9); b = mid[i] + np.stack([t * 2.6 * np.sign(a) * .7, t * 2.2 * a + r.uniform(-.12, .12, 9)], -1); q = (1 - t) * .22; P.append(np.concatenate([b - np.stack([q, 0 * q], -1), (b + np.stack([q, 0 * q], -1))[::-1]]))
    m = np.zeros((h, w), np.uint8); [cv2.fillPoly(m, [np.round(px(p, .3) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4) for p in P]; m = m.astype(np.float32) / 255; C = C * (1 - np.clip(G(m, 3.4 * k) * 1.7, 0, .88)[..., None]); C = screen(C, (G(m, 8 * k) * .9)[..., None] * hexc('#b15d47')); core = ramp(G(m, .8 * k), .35, .95); return mix(C, hexc('#b15d47') * (.42 + .62 * core)[..., None], m * .92)

def main():
    t0 = time.time(); L = load(sys.argv[2]); D = dict(np.load(sys.argv[1])); W = np.load(ROOT / 'out/near/world_f.npz'); h, w = D['Depth'].shape; k = w / 1600; T, wat, M, fg, town, idx, (px, mx, my) = colour(D, W, L, k); print('颜色', round(time.time() - t0, 1)); C = T
    if not NOP:
        ang = flow(D); ang = np.where((idx == 2) | (wat > .5) | (fg > .42), ang * .12, ang).astype(np.float32); seg = segments(D) * 2 + (G(wat, .5 * k) > .5); g = lum(T); e = G(np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)), 5 * k); det = np.clip(e / np.percentile(e, 80), .55, 1.6) * (1 - .35 * fg); ct = G(town * 1., 4 * k); det = np.maximum(det, ct * 1.5)
        C, hg = brush.paint(T, ang, seg, det.astype(np.float32), sizes=[s * k for s in (30, 17, 9.5, 5.6, 3.5, 2.3, 1.6)], need=(0, .022, .017, .014, .013, .012, .012), jitter=.8); C = brush.relief(C, hg, .045, k); keep = np.clip(.26 + G(town * 1., .5 * k) * .50 + G(M, .8 * k) * 1.4 + wat * .30, 0, .90); C = mix(C, T, keep); print('厚涂', round(time.time() - t0, 1))
    C = crack(C.astype(np.float32), L, px, k); yy, xx = np.mgrid[0:h, 0:w]; vg = np.clip(1 - .40 * (((xx / w - .5) / .66) ** 2 + ((yy / h - .48) / .66) ** 2) ** 1.7, .25, 1); C = np.ascontiguousarray((C * vg[..., None]).astype(np.float32)); C = C + (G(np.random.default_rng(1).normal(size=(h, w)).astype(np.float32), .6 * k) * .014)[..., None]
    if '--bare' not in sys.argv: C, REC = overlay(C, L, D, W, idx, k); json.dump(REC, open(pathlib.Path(sys.argv[1]).with_suffix('.boxes.json'), 'w'), ensure_ascii=False, default=float)
    Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)).save(sys.argv[3]); print('好了', round(time.time() - t0, 1))

if __name__ == '__main__': main()

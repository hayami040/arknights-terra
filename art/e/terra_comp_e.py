"""远景 E 版：D 版只换北边的尽头（2026-12-28 用户选的甲版），其余和 art/d/terra_comp_d.py 一样。用法：r.sh art/e/terra_comp_e.py 渲染.npz 输出.png
名单和位置仍在 art/d/terra_d.json，位置框仍写到 out/terra_d_boxes.json。"""
import json, pathlib, sys, time, numpy as np, cv2
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'art')); sys.path.insert(0, str(HERE))
import inspect, terra_comp
import lettering
from thick import ramp, srgb, lum, G
from thick_comp import hexc, mix, fbm
from terra_comp import view, borders, lines, paste, shade, emblem, token
_ns = dict(vars(terra_comp)); exec(inspect.getsource(terra_comp.hexes).replace('out/terra_hex.json', 'out/terra_hex_d.json'), _ns); hexes = _ns['hexes']          # 国界用照书改过的那份

def plane(D):
    """把某个固定高度的平面投到画面上：absolute z"""
    P, o = D['proj'], D['origin']; h, w = D['Depth'].shape
    def f(xy, z):
        xy = np.asarray(xy, float).reshape(-1, 2); v = np.stack([xy[:, 0] - o[0], o[1] - xy[:, 1], np.broadcast_to(z, (len(xy),)).astype(float), np.ones(len(xy))], -1) @ P.T; return np.stack([(v[:, 0] / v[:, 3] * .5 + .5) * w, (.5 - v[:, 1] / v[:, 3] * .5) * h], -1)
    return f


def bow(a, b, s, side, arch):
    """关系线在地面上的走法和离地高度：side 往旁边弯多少，arch 拱多高，都按两人距离算"""
    s = np.asarray(s, float)[:, None]; v = b - a; dist = np.hypot(*v); return a + v * s + np.array([v[1], -v[0]]) * side * 4 * s * (1 - s), (4 * s * (1 - s) * dist * arch)[:, 0]


def north_edge(T, D, mx, my, u, v, fade, near, pz, h, w, k):
    """北边的尽头：天在山后面亮，冰原一层层退到天边，陆地融进去。以前地形数据到官方图上沿就断，断口看得见，天又比山暗"""
    n1 = fbm(mx, my, .020, 71, 5, .7, 1.4); fade = np.clip(fade, 0, 1) ** 1.5 * ramp(my + n1 * 16, 6, 96)
    hy = float(pz([[620, 8]], 0)[0, 1]) / h                                     # 陆地的数据到这里为止
    warm = np.exp(-((u - .585) / .30) ** 2); side = np.exp(-((u - .55) / .46) ** 4)
    hor = mix(np.broadcast_to(hexc('#1c2a37'), T.shape), hexc('#c39a78'), np.clip(warm * .92, 0, 1))
    up = np.clip(hy - v, 0, 1); dn = np.clip(v - hy, 0, 1); e = np.exp(-up / (.030 + .055 * warm)) * np.exp(-dn / .16); e2 = np.exp(-up / .15) * np.exp(-dn / .3)
    deep = hexc('#070b11'); sky = deep + (hexc('#1b2a3a') - deep) * (e2 * (.35 + .65 * side))[..., None]; sky = sky + (hor - sky) * (e * (.10 + .90 * side))[..., None]
    x = np.arange(w) / k                                                        # 冰原一层层退到天边
    for q, (lift, amp, sd, dark) in enumerate([(.024, .016, 5, .10), (.011, .015, 23, .19), (-.004, .012, 31, .28)]):
        r = fbm(np.tile(x[None], (4, 1)).astype(np.float32), np.full((4, w), sd * 37., np.float32), .008 + .004 * q, sd, 6, .8, 1.25)[1]; top = hy - lift * side[0] - amp * np.clip(r, -1, 1.6) * side[0]
        m = np.clip((v - top[None]) * h / (1.6 * k), 0, 1) * np.exp(-np.clip(v - top[None], 0, 1) / .055) * side; sky = mix(sky, sky * (1 - dark) + hexc('#16222e') * dark * .7, m)
    a = (1 - ramp(my, 40, 400)) ** 1.5; hz = mix(np.broadcast_to(hexc('#26384a'), T.shape), hexc('#a98a72'), np.clip(warm * .95, 0, 1)) * .82; T = mix(T * (1 - .28 * a[..., None]), hz, np.clip(a * .78, 0, .8))
    low = np.clip(fbm(mx, my, .012, 15, 5, .8, 1.7), 0, 2) * .5; T = mix(T, hz, np.clip(low * (1 - ramp(my, 60, 300)) * .30, 0, .5))
    return mix(sky, T, fade), sky


def main():
    t0 = time.time(); L = json.load(open(sys.argv[3] if len(sys.argv) > 3 else ROOT / 'art/d/terra_d.json')); D = dict(np.load(sys.argv[1])); W = np.load(ROOT / 'out/terra_world_d.npz'); h, w = D['Depth'].shape; k = w / 1600; px, at, mx, my = view(D, W); pz = plane(D); gz = lambda q: float(max(0, cv2.remap(W['H'], np.float32([[(q[0] - float(W['X0'])) / float(W['res'])]]), np.float32([[(q[1] - float(W['Y0'])) / float(W['res'])]]), cv2.INTER_LINEAR)[0, 0])); N, P = L['nations'], L['people']
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w, yy / h; sea = D['Object Index'] == 2; fade = at('fade'); d = at('d'); near = ramp(my, 60, 720)
    size = lambda x, y: float(np.hypot(*(pz([[x + 6, y]], 5)[0] - pz([[x - 6, y]], 5)[0])) / 12)                       # 这一点上一个地图单位有多少像素
    # 光：一大片晨光从大陆背后压过来，中间最亮，四周沉下去
    c = np.maximum(D['Combined'][..., :3], 0); cx, cy = L.get('pool', [700, 330]); pool = np.exp(-(((mx - cx) / 300) ** 2 + ((my - cy) / 165) ** 2)); cl = fbm(mx, my, .0052, 5, 5, 1, 1.35); lit = np.clip(.20 + 1.75 * pool * (.76 + .24 * cl) + .10 * ramp(cl, .1, 1.4), .10, 2.1); c = c * (lit[..., None] ** np.array([1.0, 1.08, 1.0], np.float32))
    T = srgb(c * 1.5 / (1 + c * .72)).astype(np.float32); l = lum(T)[..., None]; T = l + (T - l) * .62; T = np.clip(T * np.array([.955, 1.0, 1.045], np.float32) + (1 - ramp(l, .05, .4)) * np.array([-.006, .004, .024], np.float32), 0, 1); T = mix(T, ramp(T, .01, .95), np.full((h, w), .6, np.float32))
    # 海：朝着光的方向有一条碎金
    lk = at('lake'); calm = 1 - np.clip(cv2.dilate(np.nan_to_num(lk).astype(np.float32), np.ones((13, 13), np.uint8)), 0, 1)          # 内陆的湖不加长光条：光条比湖还宽，会被湖岸裁成一块白方斑
    s1 = fbm(xx / k, yy / k, .02, 9, 4, .22, 3.4); S = mix(np.broadcast_to(hexc('#0a1620'), T.shape), hexc('#2a4a5e'), np.clip(ramp(-d, 24, 0) * .7 + pool * .5, 0, 1)); S = S + (np.clip(ramp(s1, .1, 1.7) * (pool * 2.2 + .08) * calm, 0, 1))[..., None] * hexc('#ffd9a8') * .80; soft = np.clip(G(sea.astype(np.float32), .8 * k), 0, 1); T = mix(T, S * .8 + T * .5, soft)
    # 迎着太阳的水面会闪：按镜头、水面、太阳三者的角度算，不是随手画的
    c0 = L['camera']; pit = np.deg2rad(c0['pitch']); az, el = np.deg2rad(L['sun']['az']), np.deg2rad(L['sun']['el']); vw = np.stack([c0['target'][0] - mx, my - (c0['target'][1] + c0['dist'] * np.cos(pit)), np.full_like(mx, c0['dist'] * np.sin(pit))], -1); vw /= np.linalg.norm(vw, axis=-1, keepdims=True); hv = vw + np.array([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)], np.float32); tilt = np.rad2deg(np.arccos(np.clip(hv[..., 2] / np.linalg.norm(hv, axis=-1), 0, 1))); path = np.exp(-(np.maximum(tilt - tilt[sea].min(), 0) / L.get('glint', 5.0)) ** 2)
    s2 = fbm(xx / k, yy / k, .05, 19, 4, .30, 3.0); s3 = fbm(xx / k, yy / k, .011, 29, 4, .5, 2.4); shore = np.exp(np.clip(d, -60, 0) / 13.0) * np.clip(.55 + .5 * fbm(mx, my, .05, 39, 4, 1, 1.3), .1, 1); river = at('riv')
    W2 = mix(np.broadcast_to(hexc('#0b1a26'), T.shape), hexc('#2f566c'), np.clip(shore * .42 + path * .70 + ramp(s3, .2, 1.8) * .14, 0, 1)); W2 = W2 + (np.clip(ramp(s2, .15, 1.7) * path * 1.25 + ramp(s1, .1, 1.7) * path * .45 * calm + path ** 2 * .10, 0, 1))[..., None] * hexc('#ffdcb0') * .78; W2 = mix(W2, mix(np.broadcast_to(hexc('#3f7390'), T.shape), hexc('#a9cad8'), np.clip(pool * .5 + ramp(s2, .3, 1.8) * .35, 0, 1)), np.clip(lk, 0, 1) * .62); T = mix(T, np.maximum(T, W2), soft)
    rc = mix(np.broadcast_to(hexc('#4f8aa8'), T.shape), hexc('#cfe6ee'), np.clip(ramp(fbm(mx, my, .09, 43, 4, .8, 1.4), -.3, 1.5), 0, 1)); rc = rc * np.clip(.42 + pool * 1.1 + path * .5, 0, 1)[..., None]; T = mix(T, rc, np.clip(river, 0, 1) * .88)
    # 罗德岛本舰：保住自己的颜色，灯带和履带的光晕开；船尾一道扬尘
    ship = (D['Object Index'] >= 10).astype(np.float32); sq = L['places']['rhodes']; ra = np.deg2rad(sq['rot']); ux, uy = np.cos(ra), -np.sin(ra); al = (mx - sq['at'][0]) * ux + (my - sq['at'][1]) * uy - 27 * sq['scale']; ac = -(mx - sq['at'][0]) * uy + (my - sq['at'][1]) * ux; wid = 13 + np.maximum(al, 0) * .30; dust = np.exp(-(ac / wid) ** 2) * ramp(al, -8, 10) * (1 - ramp(al, 18, 88)); dust = dust * np.clip(.62 + .42 * fbm(mx, my, .055, 33, 5, .7, 1.2), 0, 1.2); T = mix(T, hexc('#d9b28a') * (.42 + .5 * pool[..., None]), np.clip(dust * .62, 0, .8) * (1 - ship))
    sc_ = np.maximum(D['Combined'][..., :3], 0); sc_ = sc_ * L.get('ship_light', 2.1) + np.array([.012, .016, .022], np.float32); sc_ = srgb(sc_ / (1 + sc_ * .55)).astype(np.float32); T = mix(T, sc_, G(ship, .35 * k)); em = np.maximum(D['Emission'][..., :3], 0) * ship[..., None]; em = em / (1 + em) if em.any() else em; T = 1 - (1 - T) * (1 - np.clip(np.dstack([G(em[..., i], 2.2 * k) * .9 + G(em[..., i], 7 * k) * .8 for i in range(3)]), 0, .9))
    # 远处的晨雾，没探明的地方沉进暗里
    T0 = T
    haze = np.clip((1 - near) ** 2.6 * .58 + ramp(fbm(mx, my, .012, 15, 5, .8, 1.7), .5, 2) * .16, 0, .8); hz = mix(np.broadcast_to(hexc('#3b5268'), T.shape), hexc('#d9b48e'), np.clip(np.exp(-((u - .60) / .30) ** 2) * (1 - near) ** 2.2 * .95, 0, 1)); T = mix(T, hz, haze * np.clip(fade * 1.3, 0, 1)); hy = float(pz([[620, 40]], 0)[0, 1]) / h; up_ = np.where(v > hy, np.exp(-np.clip(v - hy, 0, 1) / .055), 1); band = up_ ** 1.6 * np.exp(-np.clip(hy - v, 0, 1) / .040) * np.exp(-((u - .60) / .42) ** 2); sky = mix(np.broadcast_to(hexc('#060a0f'), T.shape), hexc('#14202b'), np.clip(up_ * np.exp(-np.clip(hy - v, 0, 1) / .16), 0, 1)); sky = 1 - (1 - sky) * (1 - band[..., None] * hexc('#f2b27c') * .40); T = mix(sky, T, np.clip(fade, 0, 1) ** 1.7)
    T = mix(north_edge(T0, D, mx, my, u, v, fade, near, pz, h, w, k)[0], T, ramp(my, 250, 420) * np.isfinite(my))          # 只换北边，中部以下照 D 版
    C = T.astype(np.float32); own, corners, _ = hexes(); E = borders(own, corners); nat = at('nat', cv2.INTER_NEAREST).round().astype(int); ids = json.load(open(ROOT / 'out/terra_ids.json')); by = {q['id']: q['color'] for q in N.values() if q.get('id')}
    for n, segs in E.items():
        col = hexc(by[n]); area = (nat == ids.index(n) + 1).astype(np.float32); inner = area * np.clip(1 - G(area, 8 * k), 0, 1) * 1.5; C = C + (col * (.16 + 1.0 * lum(C)[..., None]) - C) * (area * .16 + np.clip(inner, 0, .6))[..., None]
        p = [(px([a], .2)[0], px([b], .2)[0]) for a, b in segs]; m = lines(h, w, p, 1.1 * k); glow = (.35 + .65 * np.clip(pool * 1.3, 0, 1)); C = 1 - (1 - C) * (1 - (G(m, 2.8 * k) * .9 * glow)[..., None] * col * .75); C = mix(C, col * .75 + .25, np.clip(m, 0, 1) * .9 * glow)
    # 徽记印在地上：跟着山势走，大，但是淡
    for n, q in N.items():
        if q.get('ship'): continue                                                      # 罗德岛有真的船，不用徽记
        a = emblem(q.get('logo', n), 420); ah, aw = a.shape; H = q.get('gh', q['h'] * 1.5); st = 1.30; gx, gy = q.get('gat', q['at']); hw, hh = H * aw / ah / 2, H * st / 2; dst = pz([[gx - hw, gy - hh], [gx + hw, gy - hh], [gx + hw, gy + hh], [gx - hw, gy + hh]], 6.0).astype(np.float32); m = cv2.warpPerspective(cv2.GaussianBlur(a, (0, 0), 1.0), cv2.getPerspectiveTransform(np.float32([[0, 0], [aw, 0], [aw, ah], [0, ah]]), dst), (w, h), flags=cv2.INTER_AREA)
        C = C * (1 - G(m, 2.4 * k)[..., None] * .42); C = mix(C, hexc('#fff6e6') * (.60 + .40 * np.clip(lum(C)[..., None] * 2.4, 0, 1)), m * (.50 + .30 * np.clip(pool * 1.3, 0, 1)))
    print('太阳和水面的夹角，全图最小、炎国湾里', float(tilt[sea].min()), float(np.median(tilt[sea & (np.hypot(mx - 985, my - 410) < 25)])), float(np.median(tilt[sea & (np.hypot(mx - 560, my - 560) < 25)]))); print('地', round(time.time() - t0, 1))
    # 城市的灯
    r = np.random.default_rng(6); A = np.zeros((h, w), np.float32)
    for x, y, s in L['cities']:
        q = np.stack([x + r.normal(0, 2.2 * s ** .5, int(14 * s)), y + r.normal(0, 2.2 * s ** .5, int(14 * s))], -1)
        for (a, b) in px(q, .6):
            if 1 < a < w - 2 and 1 < b < h - 2: cv2.circle(A, (int(a * 8), int(b * 8)), int(k * r.uniform(.35, .7) * 8), float(r.uniform(.4, 1)), -1, cv2.LINE_AA, 3)
    C = 1 - (1 - C) * (1 - np.clip(np.clip(A, 0, 1)[..., None] * hexc('#ffdca4') * .7 + (G(A, 2.8 * k) * 2.4)[..., None] * hexc('#f0a552') + (G(A, 12 * k) * 8)[..., None] * hexc('#c4702c'), 0, .96))
    # 关系线：真的有高度，两头亮、中间淡；地上有影子
    up = {n: q.get('up', 26) for n, q in P.items()}; REC = {'k': k, 'box': [], 'line': []}
    for t in L['ties']:
        a, b = (np.array(P[z]['at'], float) for z in t[:2]); dist = np.hypot(*(b - a)); wt = t[3] if len(t) > 3 else 1; s = np.linspace(0, 1, 150)[:, None]; g, hb = bow(a, b, s[:, 0], *L.get('curve', {}).get(t[0] + '–' + t[1], [0, L.get('arch', .17)])); hgt = (up[t[0]] * (1 - s) + up[t[1]] * s)[:, 0] + hb; zz = gz(a) * (1 - s[:, 0]) + gz(b) * s[:, 0]; p = pz(g, zz + hgt); f = pz(g, zz * .6); REC['line'].append([t[0], t[1], p[::3].tolist()]); sh = lines(h, w, list(zip(f[:-1], f[1:])), 1.6 * k); C = C * (1 - G(sh, 2.4 * k)[..., None] * .5)
        mid = 1 - .62 * (4 * s[:, 0] * (1 - s[:, 0])) ** 1.4 * ramp(np.float32(dist), 120, 420); th = np.array([size(*q) for q in g[::10]]).repeat(10)[:150]; m = np.zeros((h, w), np.float32)
        for i in range(0, 149, 7): j = min(149, i + 7); m = np.maximum(m, lines(h, w, list(zip(p[i:j], p[i + 1:j + 1])), max(.7, .92 * th[i] / k * .78) * k * wt) * float(mid[i]))
        C = 1 - (1 - C) * (1 - (G(m, 3.2 * k) * 1.5)[..., None] * hexc('#f0a860') * .8); C = mix(C, hexc('#fff1d6'), np.clip(m * 1.05, 0, 1))
    C = np.ascontiguousarray(C.astype(np.float32)); print('线', round(time.time() - t0, 1)); items = [('n', n, q['at'][1]) for n, q in N.items()] + [('p', n, q['at'][1]) for n, q in P.items()]
    for kind, n, _ in sorted(items, key=lambda z: z[2]):
        if kind == 'n':
            q = N[n]; gx, gy = q.get('gat', q['at']); H = q.get('gh', q['h'] * 1.55) * 1.34; x, y = px([q.get('label', [gx, gy + H / 2 + 5])])[0]; sc = size(gx, gy) / k; t, pad = lettering.text(n, round(q['t'] * .84 * sc ** .8 * k), 900, .10); X, Y = round(x - t.shape[1] / 2), round(y) - pad; REC['box'].append(['国名', n, X + pad, Y + pad, X + t.shape[1] - pad, Y + t.shape[0] - pad]); shade(C, t, X, Y, 5 * k, .7); shade(C, t, X, Y, 1.4 * k, .5); paste(C, np.dstack([np.broadcast_to(hexc('#f6efe2'), t.shape + (3,)), t * .96]), X, Y); continue
        q = P[n]; sc = size(*q['at']) / k; s = 34 * sc ** .78 * k; tk = token(q.get('img', n), s, N[q['nation']]['color'], s / 50); th, tw = tk.shape[:2]; g = px([q['at']], .3)[0]; x, y = px([q['at']], up[n])[0]; col = hexc(N[q['nation']]['color'])
        rr = np.zeros((h, w), np.float32); cv2.ellipse(rr, (int(g[0]), int(g[1])), (int(9 * sc * k), int(5.4 * sc * k)), 0, 0, 360, 1, -1, cv2.LINE_AA); C = 1 - (1 - C) * (1 - (G(rr, 2.6 * k) * .55)[..., None] * col); C = np.ascontiguousarray(C.astype(np.float32)); cv2.line(C, tuple(np.round(g).astype(int)), (round(x), round(y)), tuple(float(z) for z in col * .6 + .35), max(1, round(.8 * k * sc)), cv2.LINE_AA)
        X, Y = round(x - tw / 2), round(y - th / 2); REC['box'].append(['头像', n, X, Y, X + tw, Y + th]); shade(C, tk[..., 3], X, Y + round(3 * k), 5 * k, .75); paste(C, tk, X, Y); t, pad = lettering.text(n, round(10.6 * sc ** .7 * k), 900, .05); X2, Y2 = round(x - t.shape[1] / 2), round(y + th / 2 + 2 * k) - pad; REC['box'].append(['人名', n, X2 + pad, Y2 + pad, X2 + t.shape[1] - pad, Y2 + t.shape[0] - pad]); shade(C, t, X2, Y2, 3 * k, .85); shade(C, t, X2, Y2, 1 * k, .6); paste(C, np.dstack([np.broadcast_to(hexc('#ece7dc'), t.shape + (3,)), t]), X2, Y2)
    sy, sx = np.nonzero(D['Object Index'] >= 10); REC['box'].append(['船', '罗德岛', int(sx.min()), int(sy.min()), int(sx.max()), int(sy.max())]); json.dump(REC, open(ROOT / 'out/terra_d_boxes.json', 'w'), ensure_ascii=False, default=float)
    vg = np.clip(1 - .34 * (((u - .52) / .70) ** 2 + ((v - .46) / .74) ** 2) ** 1.6, .3, 1); C = C * vg[..., None] + (G(np.random.default_rng(1).normal(size=(h, w)).astype(np.float32), .6 * k) * .010)[..., None]; Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)).save(sys.argv[2]); print('好了', round(time.time() - t0, 1))

if __name__ == '__main__': main()

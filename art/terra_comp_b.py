"""远景 B 版：低机位、逆光、徽记印在地上、关系线从人身上飞起来。用法：R terra_comp_b.py 渲染.npz 输出.png
头像沿用定稿的六边形做法（terra_comp.token），只按远近缩放。名单和位置在 terra_b.json。"""
import json, pathlib, sys, time, numpy as np, cv2
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE))
import lettering
from thick import ramp, srgb, lum, G
from thick_comp import hexc, mix, fbm
from terra_comp import view, hexes, borders, lines, paste, shade, emblem, token

def plane(D):
    """把某个固定高度的平面投到画面上：absolute z"""
    P, o = D['proj'], D['origin']; h, w = D['Depth'].shape
    def f(xy, z):
        xy = np.asarray(xy, float).reshape(-1, 2); v = np.stack([xy[:, 0] - o[0], o[1] - xy[:, 1], np.broadcast_to(z, (len(xy),)).astype(float), np.ones(len(xy))], -1) @ P.T; return np.stack([(v[:, 0] / v[:, 3] * .5 + .5) * w, (.5 - v[:, 1] / v[:, 3] * .5) * h], -1)
    return f


def main():
    t0 = time.time(); L = json.load(open(HERE / 'terra_b.json')); D = dict(np.load(sys.argv[1])); W = np.load(ROOT / 'out/terra_world_b.npz'); h, w = D['Depth'].shape; k = w / 1600; px, at, mx, my = view(D, W); pz = plane(D); gz = lambda q: float(max(0, cv2.remap(W['H'], np.float32([[(q[0] - float(W['X0'])) / float(W['res'])]]), np.float32([[(q[1] - float(W['Y0'])) / float(W['res'])]]), cv2.INTER_LINEAR)[0, 0])); N, P = L['nations'], L['people']
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w, yy / h; sea = D['Object Index'] == 2; fade = at('fade'); d = at('d'); near = ramp(my, 60, 720)
    size = lambda x, y: float(np.hypot(*(px([[x + 6, y]])[0] - px([[x - 6, y]])[0])) / 12)                       # 这一点上一个地图单位有多少像素
    # 光：一大片晨光从大陆背后压过来，中间最亮，四周沉下去
    c = np.maximum(D['Combined'][..., :3], 0); cx, cy = L.get('pool', [700, 330]); pool = np.exp(-(((mx - cx) / 300) ** 2 + ((my - cy) / 165) ** 2)); cl = fbm(mx, my, .0052, 5, 5, 1, 1.35); lit = np.clip(.20 + 1.75 * pool * (.76 + .24 * cl) + .10 * ramp(cl, .1, 1.4), .10, 2.1); c = c * (lit[..., None] ** np.array([1.0, 1.08, 1.0], np.float32))
    T = srgb(c * 1.5 / (1 + c * .72)).astype(np.float32); l = lum(T)[..., None]; T = l + (T - l) * .62; T = np.clip(T * np.array([.955, 1.0, 1.045], np.float32) + (1 - ramp(l, .05, .4)) * np.array([-.006, .004, .024], np.float32), 0, 1); T = mix(T, ramp(T, .01, .95), np.full((h, w), .6, np.float32))
    # 海：朝着光的方向有一条碎金
    s1 = fbm(xx / k, yy / k, .02, 9, 4, .22, 3.4); S = mix(np.broadcast_to(hexc('#0a1620'), T.shape), hexc('#2a4a5e'), np.clip(ramp(-d, 24, 0) * .7 + pool * .5, 0, 1)); S = S + (np.clip(ramp(s1, .1, 1.7) * (pool * 2.2 + .08), 0, 1))[..., None] * hexc('#ffd9a8') * .80; T = np.where(sea[..., None], S * .8 + T * .5, T)
    # 远处的晨雾，没探明的地方沉进暗里
    haze = np.clip((1 - near) ** 2.6 * .58 + ramp(fbm(mx, my, .012, 15, 5, .8, 1.7), .5, 2) * .16, 0, .8); hz = mix(np.broadcast_to(hexc('#3b5268'), T.shape), hexc('#d9b48e'), np.clip(np.exp(-((u - .60) / .30) ** 2) * (1 - near) ** 2.2 * .95, 0, 1)); T = mix(T, hz, haze * np.clip(fade * 1.3, 0, 1)); hy = float(pz([[620, 40]], 0)[0, 1]) / h; up_ = np.where(v > hy, np.exp(-np.clip(v - hy, 0, 1) / .055), 1); band = up_ ** 1.6 * np.exp(-np.clip(hy - v, 0, 1) / .040) * np.exp(-((u - .60) / .42) ** 2); sky = mix(np.broadcast_to(hexc('#060a0f'), T.shape), hexc('#14202b'), np.clip(up_ * np.exp(-np.clip(hy - v, 0, 1) / .16), 0, 1)); sky = 1 - (1 - sky) * (1 - band[..., None] * hexc('#f2b27c') * .40); T = mix(sky, T, np.clip(fade, 0, 1) ** 1.7)
    C = T.astype(np.float32); own, corners, _ = hexes(); E = borders(own, corners); nat = at('nat', cv2.INTER_NEAREST).round().astype(int); ids = json.load(open(ROOT / 'out/terra_ids.json')); by = {q['id']: q['color'] for q in N.values() if q.get('id')}
    for n, segs in E.items():
        col = hexc(by[n]); area = (nat == ids.index(n) + 1).astype(np.float32); inner = area * np.clip(1 - G(area, 8 * k), 0, 1) * 1.5; C = C + (col * (.16 + 1.0 * lum(C)[..., None]) - C) * (area * .16 + np.clip(inner, 0, .6))[..., None]
        p = [(px([a], .2)[0], px([b], .2)[0]) for a, b in segs]; m = lines(h, w, p, 1.1 * k); glow = (.35 + .65 * np.clip(pool * 1.3, 0, 1)); C = 1 - (1 - C) * (1 - (G(m, 2.8 * k) * .9 * glow)[..., None] * col * .75); C = mix(C, col * .75 + .25, np.clip(m, 0, 1) * .9 * glow)
    # 徽记印在地上：跟着山势走，大，但是淡
    for n, q in N.items():
        a = emblem(q.get('logo', n), 420); ah, aw = a.shape; H = q.get('gh', q['h'] * 1.5); st = 1.30; gx, gy = q.get('gat', q['at']); hw, hh = H * aw / ah / 2, H * st / 2; dst = pz([[gx - hw, gy - hh], [gx + hw, gy - hh], [gx + hw, gy + hh], [gx - hw, gy + hh]], 6.0).astype(np.float32); m = cv2.warpPerspective(cv2.GaussianBlur(a, (0, 0), 1.0), cv2.getPerspectiveTransform(np.float32([[0, 0], [aw, 0], [aw, ah], [0, ah]]), dst), (w, h), flags=cv2.INTER_AREA)
        C = C * (1 - G(m, 2.4 * k)[..., None] * .42); C = mix(C, hexc('#fff6e6') * (.60 + .40 * np.clip(lum(C)[..., None] * 2.4, 0, 1)), m * (.50 + .30 * np.clip(pool * 1.3, 0, 1)))
    print('地', round(time.time() - t0, 1))
    # 城市的灯
    r = np.random.default_rng(6); A = np.zeros((h, w), np.float32)
    for x, y, s in L['cities']:
        q = np.stack([x + r.normal(0, 2.2 * s ** .5, int(14 * s)), y + r.normal(0, 2.2 * s ** .5, int(14 * s))], -1)
        for (a, b) in px(q, .6):
            if 1 < a < w - 2 and 1 < b < h - 2: cv2.circle(A, (int(a * 8), int(b * 8)), int(k * r.uniform(.35, .7) * 8), float(r.uniform(.4, 1)), -1, cv2.LINE_AA, 3)
    C = 1 - (1 - C) * (1 - np.clip(np.clip(A, 0, 1)[..., None] * hexc('#ffdca4') * .7 + (G(A, 2.8 * k) * 2.4)[..., None] * hexc('#f0a552') + (G(A, 12 * k) * 8)[..., None] * hexc('#c4702c'), 0, .96))
    # 关系线：真的有高度，两头亮、中间淡；地上有影子
    up = {n: q.get('up', 26) for n, q in P.items()}
    for t in L['ties']:
        a, b = (np.array(P[z]['at'], float) for z in t[:2]); dist = np.hypot(*(b - a)); wt = t[3] if len(t) > 3 else 1; s = np.linspace(0, 1, 150)[:, None]; g = a + (b - a) * s; hgt = (up[t[0]] * (1 - s) + up[t[1]] * s + 4 * s * (1 - s) * dist * L.get('arch', .17))[:, 0]; zz = gz(a) * (1 - s[:, 0]) + gz(b) * s[:, 0]; p = pz(g, zz + hgt); f = pz(g, zz * .6); sh = lines(h, w, list(zip(f[:-1], f[1:])), 1.6 * k); C = C * (1 - G(sh, 2.4 * k)[..., None] * .5)
        mid = 1 - .62 * (4 * s[:, 0] * (1 - s[:, 0])) ** 1.4 * ramp(np.float32(dist), 120, 420); th = np.array([size(*q) for q in g[::10]]).repeat(10)[:150]; m = np.zeros((h, w), np.float32)
        for i in range(0, 149, 7): j = min(149, i + 7); m = np.maximum(m, lines(h, w, list(zip(p[i:j], p[i + 1:j + 1])), max(.7, .92 * th[i] / k * .78) * k * wt) * float(mid[i]))
        C = 1 - (1 - C) * (1 - (G(m, 3.2 * k) * 1.5)[..., None] * hexc('#f0a860') * .8); C = mix(C, hexc('#fff1d6'), np.clip(m * 1.05, 0, 1))
    C = np.ascontiguousarray(C.astype(np.float32)); print('线', round(time.time() - t0, 1)); items = [('n', n, q['at'][1]) for n, q in N.items()] + [('p', n, q['at'][1]) for n, q in P.items()]
    for kind, n, _ in sorted(items, key=lambda z: z[2]):
        if kind == 'n':
            q = N[n]; gx, gy = q.get('gat', q['at']); H = q.get('gh', q['h'] * 1.55) * 1.34; x, y = px([[gx, gy + H / 2 + 5]])[0]; sc = size(gx, gy) / k; t, pad = lettering.text(n, round(q['t'] * .84 * sc ** .8 * k), 900, .10); X, Y = round(x - t.shape[1] / 2), round(y) - pad; shade(C, t, X, Y, 5 * k, .7); shade(C, t, X, Y, 1.4 * k, .5); paste(C, np.dstack([np.broadcast_to(hexc('#f6efe2'), t.shape + (3,)), t * .96]), X, Y); continue
        q = P[n]; sc = size(*q['at']) / k; s = 34 * sc ** .78 * k; tk = token(q.get('img', n), s, N[q['nation']]['color'], s / 50); th, tw = tk.shape[:2]; g = px([q['at']], .3)[0]; x, y = px([q['at']], up[n])[0]; col = hexc(N[q['nation']]['color'])
        rr = np.zeros((h, w), np.float32); cv2.ellipse(rr, (int(g[0]), int(g[1])), (int(9 * sc * k), int(5.4 * sc * k)), 0, 0, 360, 1, -1, cv2.LINE_AA); C = 1 - (1 - C) * (1 - (G(rr, 2.6 * k) * .55)[..., None] * col); C = np.ascontiguousarray(C.astype(np.float32)); cv2.line(C, tuple(np.round(g).astype(int)), (round(x), round(y)), tuple(float(z) for z in col * .6 + .35), max(1, round(.8 * k * sc)), cv2.LINE_AA)
        X, Y = round(x - tw / 2), round(y - th / 2); shade(C, tk[..., 3], X, Y + round(3 * k), 5 * k, .75); paste(C, tk, X, Y); t, pad = lettering.text(n, round(10.6 * sc ** .7 * k), 900, .05); X2, Y2 = round(x - t.shape[1] / 2), round(y + th / 2 + 2 * k) - pad; shade(C, t, X2, Y2, 3 * k, .85); shade(C, t, X2, Y2, 1 * k, .6); paste(C, np.dstack([np.broadcast_to(hexc('#ece7dc'), t.shape + (3,)), t]), X2, Y2)
    vg = np.clip(1 - .34 * (((u - .52) / .70) ** 2 + ((v - .46) / .74) ** 2) ** 1.6, .3, 1); C = C * vg[..., None] + (G(np.random.default_rng(1).normal(size=(h, w)).astype(np.float32), .6 * k) * .010)[..., None]; Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)).save(sys.argv[2]); print('好了', round(time.time() - t0, 1))

if __name__ == '__main__': main()

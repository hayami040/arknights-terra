"""近景的结构草图：色块加体块。看的是取景、城的大小、江怎么走、人站哪、画哪些线、字放哪，不是成品的画法。
用法：art/r.sh art/near/sketch.py 渲染.npz 名单.json 输出.png [--nopaint 不描笔触，快]"""
import json, pathlib, sys, time, numpy as np, cv2
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE), str(ROOT / 'art/c'), str(ROOT / 'art')]
import lettering, brush
from thick import ramp, srgb, lum, G
from thick_comp import hexc, mix, fbm
from terra_comp import view, hexes, borders, lines, paste, shade, token
from terra_comp_c import plane, bow
RIVER = [(950, 188), (975, 191), (993, 202), (995, 214), (980, 226), (962, 233), (951, 250), (953, 270), (967, 279), (985, 275), (1000, 284), (1014, 297), (1028, 309), (1039, 321), (1047, 336)]; RIVER2 = [(1052, 279), (1056, 290), (1057, 302), (1061, 318), (1062, 334), (1066, 350)]
GLOW = {'baizao': '#e8a24a', 'yumen': '#d5ad84', 'dahuang': '#8fb09a', 'shangshu': '#6f93bd', 'longmen': '#7a74d0'}

def seg_dist(x, y, P):
    P = np.array(P, float); o = np.full(x.shape, 1e9, np.float32)
    for a, b in zip(P[:-1], P[1:]): v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / (v @ v), 0, 1); o = np.minimum(o, np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]))
    return o
def grad(l, stops):
    xs = [s[0] for s in stops]; cs = np.array([hexc(s[1]) for s in stops]); return np.dstack([np.interp(l, xs, cs[:, i]) for i in range(3)]).astype(np.float32)

def away(a, b, r=62):
    """牵到国外的线：朝那个人在远景里的方向走，出画为止"""
    a, b = np.array(a, float), np.array(b, float); v = b - a; return a + v / np.hypot(*v) * min(r, np.hypot(*v))

def load(vf):
    L = json.load(open(HERE / 'yan.json')); V = json.load(open(vf))
    for k in ('people',): L[k].update(V.get(k, {}))
    L['cities'] = {k: {**q, **V.get('cities', {}).get(k, {})} for k, q in L['cities'].items()}; L.update({k: v for k, v in V.items() if k not in ('people', 'cities')}); return L

def overlay(C, L, D, W, idx, k):
    """标题字、关系线、城名、头像。草图和成品共用。返回画面和每样东西占的位置"""
    pz = plane(D); H = W['H']; res, X0, Y0 = (float(W[q]) for q in ('res', 'X0', 'Y0')); h, w = idx.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); REC = dict(k=k, w=w, h=h, box=[], line=[]); gz = lambda q: max(0., float(H[int((q[1] - Y0) / res), int((q[0] - X0) / res)])); size = lambda x, y: float(np.hypot(*(pz([[x + 6, y]], 5)[0] - pz([[x - 6, y]], 5)[0])) / 12)
    # 标题字
    tx, ty, ts = L['title']; a = lettering.raster(ROOT / 'art/title/yan_a.svg', round(ts * h)); X, Y_ = round(tx * w), round(ty * h); shade(C, a, X, Y_, 9 * k, .45); paste(C, np.dstack([np.broadcast_to(hexc('#d03c18'), a.shape + (3,)), a]), X, Y_); ys, xs = np.nonzero(a > .3); REC['box'].append(['标题', '炎', X + int(xs.min()), Y_ + int(ys.min()), X + int(xs.max()), Y_ + int(ys.max())])
    # 人和线
    P = L['people']; UP = L.get('up', 7); base = float(np.median([size(*q) for q in P.values()])); S_ = {n: L.get('head', 62) * (size(*q) / base) ** L.get('persp', .6) * k for n, q in P.items()}; A = {n: pz([q], gz(q) + UP)[0] for n, q in P.items()}
    for n, q in P.items(): x, y = A[n]; r = S_[n]; e = np.exp(-(((xx - x) / (r * .86)) ** 2 + ((yy - y - r * .12) / (r * .98)) ** 2) ** 1.6); C = C + (hexc('#171c1b') - C) * (e * .72)[..., None]
    for t in L['ties'] + [[a, None, 1, xy] for a, _, xy in L['out']]:
        a = np.array(P[t[0]], float); b = np.array(P[t[1]], float) if t[1] else away(a, t[3]); s = np.linspace(0, 1, 160); g, hb = bow(a, b, s, *L.get('curve', {}).get(f'{t[0]}–{t[1] or L["out"][0][1]}', [0, .20])); zz = gz(a) * (1 - s) + (gz(b) if t[1] else 3) * s; p = pz(g, zz + UP + hb); f = pz(g, zz + .3); al = np.ones(160) if t[1] else 1 - ramp(s.astype(np.float32), .35, .95); one = t[2] == 1; wd = (1.5 if one else .85) * k; m = np.zeros((h, w), np.float32); sh = lines(h, w, list(zip(p[:-1] + [0, 1.5 * k], p[1:] + [0, 1.5 * k])), wd * 2.6); C = C * (1 - G(sh, 3 * k)[..., None] * (.75 if one else .5))
        for i in range(0, 159, 6): j = min(159, i + 6); m = np.maximum(m, lines(h, w, list(zip(p[i:j], p[i + 1:j + 1])), wd) * float(al[i]))
        C = 1 - (1 - C) * (1 - (G(m, 3 * k) * (1.0 if one else .4))[..., None] * hexc('#e0a868') * .7); C = mix(C, hexc('#ead9c3') if one else hexc('#cbbca9'), np.clip(m * (1.05 if one else .85), 0, 1)); REC['line'].append([t[0], t[1] or L['out'][0][1], t[2], p[(al > .05)][::2].tolist()])
    C = np.ascontiguousarray(C.astype(np.float32))
    for n, q in L['cities'].items():
        ys, xs = np.nonzero(idx == 10 + list(L['cities']).index(n)); o = L.get('labels', {}).get(n, [0, 0]); x = np.median(xs) + o[0] * np.ptp(np.percentile(xs, [2, 98])); y = np.percentile(ys, 98) + 10 * k + o[1] * 60 * k; t, pad = lettering.text(q['name'], round(17 * k), 900, .12); X, Y_ = round(x - t.shape[1] / 2), round(y - t.shape[0] / 2); shade(C, t, X, Y_, 5 * k, .8); shade(C, t, X, Y_, 1.4 * k, .6); paste(C, np.dstack([np.broadcast_to(hexc('#f3e3c6'), t.shape + (3,)), t * .97]), X, Y_); REC['box'].append(['城名', q['name'], X + pad, Y_ + pad, X + t.shape[1] - pad, Y_ + t.shape[0] - pad])
    for n, q in sorted(P.items(), key=lambda z: z[1][1]):
        x, y = A[n]; g = pz([q], gz(q) + .2)[0]; s = S_[n]; tk = token(n, s, L['color'], s / 50); th, tw = tk.shape[:2]; cv2.line(C, tuple(np.round(g).astype(int)), (round(x), round(y)), tuple(float(z) for z in hexc(L['color']) * .6 + .3), max(1, round(.9 * k)), cv2.LINE_AA); X, Y_ = round(x - tw / 2), round(y - th / 2); shade(C, tk[..., 3], X, Y_ + round(3 * k), 5 * k, .75); paste(C, tk, X, Y_); REC['box'].append(['头像', n, X, Y_, X + tw, Y_ + th]); t, pad = lettering.text(n, round(12.5 * k * (s / k / 62) ** .5), 900, .05); X2, Y2 = round(x - t.shape[1] / 2), round(y + th / 2 + 2.5 * k) - pad; shade(C, t, X2, Y2, 3 * k, .85); shade(C, t, X2, Y2, k, .6); paste(C, np.dstack([np.broadcast_to(hexc('#ece7dc'), t.shape + (3,)), t]), X2, Y2); REC['box'].append(['人名', n, X2 + pad, Y2 + pad, X2 + t.shape[1] - pad, Y2 + t.shape[0] - pad])
    for i, (n, q) in enumerate(L['cities'].items()): ys, xs = np.nonzero(idx == 10 + i); REC['box'].append(['城', q['name'], int(np.percentile(xs, 1)), int(np.percentile(ys, 1)), int(np.percentile(xs, 99)), int(np.percentile(ys, 99))])
    return C, REC

def main():
    t0 = time.time(); L = load(sys.argv[2]); D = dict(np.load(sys.argv[1])); W = np.load(ROOT / 'out/near/world.npz'); h, w = D['Depth'].shape; k = w / 1600; px, at, mx, my = view(D, W); pz = plane(D); H = W['H']; res, X0, Y0 = (float(W[q]) for q in ('res', 'X0', 'Y0')); gz = lambda q: max(0., float(H[int((q[1] - Y0) / res), int((q[0] - X0) / res)])); size = lambda x, y: float(np.hypot(*(pz([[x + 6, y]], 5)[0] - pz([[x - 6, y]], 5)[0])) / 12)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); idx = np.round(D['Object Index']).astype(int); sea = idx == 2; town = idx >= 10; fade = np.where(sea, 1, at('fade')); d = at('d'); yan = at('yan'); riv = at('riv'); mt = at('mt'); mt_ = G(mt, 3 * k); c = np.maximum(D['Combined'][..., :3], 0); far_ = 1 - ramp(my, 60, 260)
    T = srgb(c * 2.3 / (1 + c * 1.05)).astype(np.float32); l = np.clip(lum(T), 0, 1)
    # 邻国：远景那种灰，再沉一点
    E = mix(np.repeat(l[..., None], 3, -1), T, np.full((h, w), .45, np.float32)) * hexc('#b3bec8') * .80; haze = np.clip(far_ ** 1.5 * .62, 0, .7); E = mix(E, hexc('#4a5a68'), haze)
    # 炎：城和城之间是墨，朝光的坡和高处是金
    cloud = ramp(fbm(mx, my, .016, 5, 4, 1, 1.3), -.9, 1.0); beam = np.exp(-(np.hypot((mx - 1036) / 78, (my - 262) / 46)) ** 2); l2 = np.clip(l * (.76 + .28 * cloud + .30 * beam), 0, 1); gold = [(0, '#101617'), (.24, '#202522'), (.42, '#54402a'), (.57, '#9a6f38'), (.72, '#d09c54'), (1, '#ffdfae')]; Y = grad(l2, gold)
    sand = (1 - ramp(mx + (my - 250) * .2, 940, 972)) * ramp(my, 214, 246) * (1 - ramp(my, 296, 318)); Y = mix(Y, grad(l2, [(0, '#2b2018'), (.35, '#7a5636'), (.68, '#d5ad84'), (1, '#f6dcb8')]), sand * .85); south = ramp(my, 296, 318); Y = mix(Y, grad(l2, [(0, '#10191a'), (.36, '#2b3c31'), (.62, '#6b7a50'), (1, '#e6cf98')]), south * .75)
    nearland = np.clip(G(yan, 5 * k) * 1.0, 0, 1); own = np.maximum(yan, sand * .9 * ramp(mx, 880, 915)); C = mix(E, Y, own)
    for n, q in L['cities'].items(): dd = np.hypot(mx - q['at'][0], (my - q['at'][1])); C = 1 - (1 - C) * (1 - hexc(GLOW[n]) * (np.exp(-(dd / (q['r'] * 1.05)) ** 2) * .42 * (.35 + l2))[..., None])                # 每座城自己的光铺两格
    q = L['cities']['baizao']; dd = np.hypot(mx - q['at'][0], (my - q['at'][1]) * 1.05) / q['r']; C = C + (hexc('#1c211f') - C) * (np.exp(-(dd / 1.28) ** 6) * .80)[..., None]                # 都城脚下沉成墨色，城墙才跳得出来
    # 水：外海沉下去，江和海湾反着夕阳
    r1, r2 = seg_dist(mx, my, RIVER), seg_dist(mx, my, RIVER2); s1 = fbm(xx / k, yy / k, .03, 9, 4, .16, 3.0); bay = np.exp(-(np.hypot((mx - 1050) / 26, (my - 350) / 40)) ** 2); S = mix(np.broadcast_to(hexc('#0e1b22'), C.shape), hexc('#25404a'), np.clip(np.exp(np.clip(d, -60, 0) / 10) * .6, 0, 1)); S = S + (np.clip(ramp(s1, .1, 1.5) * (bay * 1.0 + .06), 0, 1))[..., None] * hexc('#f0c283') * .62 + (bay * .12)[..., None] * hexc('#f0c283'); C = mix(C, S, G(sea * 1., .7 * k))
    inside = np.clip(ramp(my + (mx - 960) * .3, 212, 236), 0, 1); thin = np.where(r2 < 6, ramp(1.35 - r2, 0, .5) * .75, 1); wat = np.clip(np.maximum(riv * thin * (1 - G(sea * 1., 2.5 * k) * (r2 < 6)), G((sea & (r1 < 11) & (my < 350)) * 1., 1.1 * k) * np.exp(-(np.maximum(my - 322, 0) / 16) ** 2)), 0, 1); glit = mix(np.broadcast_to(hexc('#b57c3e'), C.shape), hexc('#f3cf96'), np.clip(.30 + .62 * ramp(s1, -.8, 1.2), 0, 1)); C = mix(C, mix(np.broadcast_to(hexc('#5d7078'), C.shape), glit, inside), wat * .95); C = 1 - (1 - C) * (1 - (G(wat * inside, 7 * k) * .55)[..., None] * hexc('#e0a050'))
    # 金边：朝着太阳的版图边亮，背光的边沉进墨里
    own_, corners, _ = hexes(); seg = borders({q: v for q, v in own_.items() if v == 'yan'}, corners)['yan']; az = np.deg2rad(20); sun = np.array([np.sin(az), -np.cos(az)]); cen = np.array([1020, 275.]); M = np.zeros((h, w), np.float32)
    for a, b in seg:
        e = b - a; nrm = np.array([e[1], -e[0]]) / np.hypot(*e); mid = (a + b) / 2; cell = min((np.array(corners(*q)).mean(0) for q, v in own_.items() if v == 'yan'), key=lambda z: np.hypot(*(z - mid))); nrm = nrm if nrm @ (mid - cell) > 0 else -nrm; f = max(0, nrm @ sun); M = np.maximum(M, lines(h, w, [(px([a], .3)[0], px([b], .3)[0])], 1.7 * k) * (.12 + .88 * f))
    C = 1 - (1 - C) * (1 - (G(M, 3 * k) * .8)[..., None] * hexc('#c98f4c')); C = mix(C, hexc('#f0cb94'), M * .85)
    # 太阳在北边天上偏右，低低压过来，把炎国上空的薄雾照亮
    ray = np.exp(-((xx / w - .60 + (yy / h) * .10) / .34) ** 2) * (1 - ramp(yy / h, .0, .62)); C = 1 - (1 - C) * (1 - (np.clip(ray * L.get('ray', .58) * (.35 + .65 * G(own, 40 * k)), 0, .6))[..., None] * hexc('#e8b070')); print('地', round(time.time() - t0, 1))
    if '--nopaint' not in sys.argv: ang = np.where(sea, 0, np.arctan2(G(np.gradient(l, axis=0), 6 * k), G(np.gradient(l, axis=1), 6 * k)) + np.pi / 2).astype(np.float32); Z = cv2.GaussianBlur(C, (0, 0), .8 * k); C, g = brush.paint(np.clip(C, 0, 1), ang, sea.astype(np.int32) + (own > .5) * 2, np.full((h, w), .9, np.float32), sizes=[s * k for s in (26, 13, 7, 4.5)]); C = mix(C, Z, np.clip(wat + G(M, .8 * k) * 1.6, 0, 1) * .92); C = C.astype(np.float32)
    # 城：体块本色，背光面沉、受光面亮
    B = c * np.where(idx == 10, L.get('hero', 3.4), 2.0)[..., None]; B = srgb(B / (1 + B * .55)).astype(np.float32); B = mix(B, B * np.array([1.05, .98, .88], np.float32), np.full((h, w), .5, np.float32)); C = mix(C, np.clip(B, 0, 1), G(town * 1., .45 * k)); em = np.clip(D['Emission'][..., :3], 0, 1.5) * town[..., None]; C = 1 - (1 - C) * (1 - np.clip(np.dstack([G(em[..., i], 5 * k) for i in range(3)]) * .55, 0, .8))
    # 雾：贴着江谷和石峰脚
    fg = np.exp(-(np.minimum(r1, r2) / 15) ** 2) * ramp(fbm(mx, my, .022, 31, 5, .7, 1.8), -.1, 1.3) * .62 + np.exp(-(np.hypot((mx - 991) / 34, (my - 290) / 12)) ** 2) * .45 + np.exp(-(np.hypot((mx - 1060) / 40, (my - 306) / 9)) ** 2) * .35; fg = G(np.where(town, .25, 1) * fg * ramp(my, 215, 240), 3 * k); C = mix(C, hexc('#b19fa7'), np.clip(fg, 0, .55) * (1 - wat * .75)); C = mix(np.broadcast_to(hexc('#0a0f13'), C.shape), C, np.clip(fade, 0, 1) ** 1.5); print('城和雾', round(time.time() - t0, 1))
    # 岁陵：地上一道透暗红的裂缝
    sx, sy = L['suiling']; r = np.random.default_rng(3); u_ = np.linspace(-1, 1, 23); mid = np.stack([sx + u_ * 8.5, sy - u_ * 1.6 + r.uniform(-.75, .75, 23)], -1); wd = (1 - np.abs(u_) ** 1.6) * .62 * r.uniform(.35, 1.3, 23); up_, dn = mid - np.stack([0 * wd, wd], -1), mid + np.stack([0 * wd, wd], -1); poly = np.round(px(np.concatenate([up_, dn[::-1]]), .3) * 16).astype(np.int32); m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [poly], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255                # 裂开的口子：外沿焦黑，里头暗红
    C = C * (1 - np.clip(G(m, 3.2 * k) * 1.5, 0, .85)[..., None]); C = 1 - (1 - C) * (1 - (G(m, 8 * k) * 1.3)[..., None] * hexc('#b15d47')); C = mix(C, hexc('#b15d47') * .95, m * .9)
    vg = np.clip(1 - .42 * (((xx / w - .5) / .66) ** 2 + ((yy / h - .48) / .66) ** 2) ** 1.7, .25, 1); C = np.ascontiguousarray((C * vg[..., None]).astype(np.float32)); C, REC = overlay(C, L, D, W, idx, k)
    json.dump(REC, open(pathlib.Path(sys.argv[1]).with_suffix('.boxes.json'), 'w'), ensure_ascii=False, default=float); Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)).save(sys.argv[3]); print('好了', round(time.time() - t0, 1))

if __name__ == '__main__': main()

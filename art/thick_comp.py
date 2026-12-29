"""厚涂整张：打光和雾 → 一笔一笔画 → 关系线 → 人 → 收尾。
用法：R thick_comp.py 渲染.npz 输出.png [--nopaint 不上笔触，看光] [--nopeople]"""
import sys, time, pathlib, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import brush, place, lettering
from thick import load, flow, segments, srgb, lum, ramp, G


def hexc(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def mix(a, b, m): return a + (b - a) * (m[..., None] if m.ndim == 2 else m)


def fbm(X, Y, f, seed, o=5, ax=1.0, ay=1.0):
    out = 0; amp = 1; t = 0
    for i in range(o):
        n = 128; g = np.random.default_rng(seed * 71 + i).normal(size=(n, n)).astype(np.float32)
        u = (X * f * ax * 2 ** i) % n; v = (Y * f * ay * 2 ** i) % n
        out = out + amp * cv2.remap(np.pad(g, ((0, 2), (0, 2)), 'wrap'), u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR)
        t += amp * amp; amp *= .55
    return out / np.sqrt(t)


def lightup(D, L):
    """返回画之前的目标色（0～1，看到的颜色）、雾的浓度、受光"""
    c = np.maximum(D['Combined'][..., :3], 0); X, Y, Z = D['mx'], D['my'], D['Position'][..., 2]
    h, w = Z.shape; k = w / 1600; cy = L['camera']['target'][1]; A = D['at']
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w, yy / h
    sea = D['Object Index'] == 2; em = np.maximum(D['Emission'], 0)
    # 云影：主角和几座城留在亮处，其余压暗
    cl = fbm(X, Y, .020, 5, 4, 1, 1.5); foc = np.zeros((h, w), np.float32)
    for n, p in L['people'].items():
        foc = np.maximum(foc, np.exp(-(((X - p['at'][0]) / 26) ** 2 + ((Y - p['at'][1]) / 20) ** 2)) * (1.1 if n in ('望', '重岳', '夕') else .7))
    for p in L['places'].values():
        foc = np.maximum(foc, np.exp(-(((X - p['at'][0]) / p['r'] / 1.2) ** 2 + ((Y - p['at'][1]) / p['r'] / 1.1) ** 2)) * .9)
    lit = G(np.clip(ramp(cl + foc * 2.0 + A('snow') * 1.1, .0, 1.5), 0, 1), 7 * k); sh = .30 + .70 * lit
    c = c * (sh[..., None] ** np.array([1.12, 1.0, .82], np.float32))

    # 每个地方自己的光
    def spot(n, q=1.35):
        p = L['places'][n]
        return np.exp(-(((X - p['at'][0]) / p['r'] / q) ** 2 + ((Y - p['at'][1]) / p['r'] / q) ** 2) * .9).astype(np.float32)

    def tint(m, rgb): return 1 + m[..., None] * (np.array(rgb, np.float32) - 1)
    c = c * tint(spot('longmen') * .95, [.50, .74, 1.10]) * tint(A('desert') * .7, [1.22, .98, .74])
    c = c * tint(spot('dahuang', 1.6), [1.06, 1.12, 1.04]) * tint(spot('shangshu'), [.84, .98, 1.16])
    hd = np.round(D['Object Index']) == 10 + list(L['places']).index('suishou'); nn = D['Normal']; rim = np.clip(nn[..., 2] * .55 + nn[..., 0] * -.25 + .25, 0, 1.2); c = np.where(hd[..., None], c * 1.25 + np.maximum(D['Diffuse Color'], 0) * (rim ** 1.5)[..., None] * np.array([1.25, 1.02, .86], np.float32) * .95, c)      # 给岁首补一道天光
    c = c + em * 1.6; T = srgb(c * (1 + c / 9) / (1 + c * .62)).astype(np.float32)
    dh = np.round(D['Object Index']) == 10 + list(L['places']).index('dahuang'); g0 = lum(T)[..., None]; T = np.where(dh[..., None], g0 + (T - g0) * np.array([.72, .72, .52], np.float32) + np.array([.0, .012, .0], np.float32), T).astype(np.float32)      # 水田别太蓝
    # 影子偏蓝紫，再拉一把对比
    Lm = lum(T)[..., None]; T = T + (1 - ramp(Lm, .08, .46)) * np.array([-.004, .004, .030], np.float32)
    T = np.clip(Lm + (T - Lm) * 1.08, 0, 1); T = T + (ramp(T, -.04, .98) - T) * .55
    # 海：近处深、远处亮，横着拖
    s1 = fbm(xx / k, yy / k, .010, 9, 4, .35, 3.0); dep = np.clip(-A('d') / 26, 0, 1)
    S = mix(np.broadcast_to(hexc('#5e8f92'), T.shape), hexc('#173a47'), ramp(dep + s1 * .10, .02, .62))
    S = mix(S, hexc('#0d2431'), ramp(v, .72, 1.05) * .6)
    S = mix(S, hexc('#d9c9a6'), ramp(s1 + (1 - np.abs(u - .60) * 2.6) * .8, 1.15, 1.9) * .55)
    S = mix(S, hexc('#dfe6df'), ramp(-A('d'), 2.4, .2) * ramp(s1, -.8, .8) * .75)
    T = np.where(sea[..., None], S * (.62 + .38 * sh[..., None]) * .88 + T * .12, T)
    # 雾：山谷里、远处；颜色随地方走；横向拖丝
    n1 = fbm(X, Y, .030, 15, 5, .7, 1.5); n2 = fbm(xx / k, yy / k, .006, 16, 5, .5, 2.8)
    core = np.maximum.reduce([A(n + '_core') for n in L['places'] if n != 'suishou']); town = np.maximum.reduce([A(n) * (.4 if n == 'suishou' else 1) for n in L['places']])
    low = ramp(5.4 + n1 * 1.5 + n2 * 1.1 - np.maximum(Z, 0), 0, 4.6); far = ramp(-(Y - cy), 40, 190)
    roll = .5 + .5 * fbm(X, Y, .045, 18, 5, .8, 1.7)                                       # 云的起伏：有亮的顶，有凹下去的影
    fog = low * (.62 + .34 * np.clip(roll, 0, 1)) * (1 - .92 * core) * (1 - .50 * town); fog = np.where(sea, ramp(n1 * .6 + n2, .75, 1.9) * .8 * ramp(-A('d'), 30, 4), fog); fog = np.maximum(fog, far * (.34 + .24 * n2)); fog = fog * (1 - .35 * ramp(v, .80, 1.0)); fog = np.clip(fog, 0, .95)
    col = mix(np.broadcast_to(hexc('#e3e4dc'), T.shape), hexc('#e9c593'), np.clip(A('desert') * 1.15, 0, 1)); col = mix(col, hexc('#dfe8f0'), ramp(-(Y - cy), 45, 95)); col = mix(col, hexc('#6f93ae'), spot('longmen', 1.5) * .9); col = mix(col, hexc('#cfdcc6'), spot('dahuang', 1.7) * .7); col = mix(col, hexc('#c9d8e2'), spot('shangshu', 1.3) * .8); col = mix(col, hexc('#e8c9b0'), spot('baizao', 1.8) * .6)
    dark = col * np.array([.74, .79, .86], np.float32); col = mix(dark, col, ramp(roll + (lit - .5) * .6, -.15, .60)); col = mix(col, hexc('#fff6e2'), ramp(roll, .70, 1.3) * (.35 + .65 * lit) * .9)
    T = mix(T, col, fog)
    # 低低的太阳从左下来：一大片暖光横扫过去，背光的一侧偏冷，颜色就拉开了
    beam = np.exp(-((v - .60 - (u - .3) * .22) / .30) ** 2) * ramp(u, 1.05, .05) * (.55 + .45 * fbm(xx / k, yy / k, .0035, 44, 3, .4, 2.2)); beam = np.clip(beam, 0, 1); T = 1 - (1 - T) * (1 - beam[..., None] * hexc('#f2a860') * .30)
    cool = ramp(u - v * .5, .30, .95) * (1 - lit * .5); T = T * (1 - cool[..., None] * np.array([.12, .05, -.02], np.float32)); Lm = lum(T)[..., None]; T = Lm + (T - Lm) * 1.16; T = T + (ramp(T, .02, .94) - T) * .35
    return np.clip(T, 0, 1).astype(np.float32), fog, lit


def curve(M, pa, pb, bend, n=160):
    """从一个人的胸口下面，一笔扫到另一个人的胸口下面。在画面上取弧，bend 是弯的方向和多少"""
    def foot(p): x, y, d = M.px(*p['at']); u = M.unit(*p['at']); return np.array([x, y - p['h'] * p.get('tie', .38) * u, d])
    a, b = foot(pa), foot(pb); d = b - a; m = (a + b) / 2 + np.array([d[1], -d[0], 0]) * bend; t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * m + t * t * b


def stroke(h, w, pts, width, seed, dry=.5):
    """一笔带锋的线：起笔重、中间快、收笔出毛。先把路径画细，再按每个像素离路径多远、走到第几成去取笔毛"""
    k = w / 1600; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts[:, :2], axis=0).T))]); n = max(40, int(s[-1] * 2.5)); q = np.linspace(0, s[-1], n); x = np.interp(q, s, pts[:, 0]); y = np.interp(q, s, pts[:, 1])
    pad = int(width * 3 + 6); l, t0, r, b = max(0, int(x.min()) - pad), max(0, int(y.min()) - pad), min(w, int(x.max()) + pad), min(h, int(y.max()) + pad); bh, bw = b - t0, r - l; out = np.zeros((h, w), np.float32)
    im = np.full((bh, bw), 255, np.uint8); ix = np.clip(np.round(x - l).astype(int), 0, bw - 1); iy = np.clip(np.round(y - t0).astype(int), 0, bh - 1); im[iy, ix] = 0; tag = np.zeros((bh, bw), np.int32); tag[iy, ix] = np.arange(n)
    from scipy import ndimage as N
    idx = N.distance_transform_edt(im > 0, return_distances=False, return_indices=True); u = tag[idx[0], idx[1]]; gy, gx = np.mgrid[0:bh, 0:bw]; tx, ty = np.gradient(x), np.gradient(y); ll = np.hypot(tx, ty) + 1e-6; sd = ((gx + l - x[u]) * -ty[u] + (gy + t0 - y[u]) * tx[u]) / ll[u]; al = ((gx + l - x[u]) * tx[u] + (gy + t0 - y[u]) * ty[u]) / ll[u]
    rg = np.random.default_rng(seed); tt = np.linspace(0, 1, n); W = width * np.interp(tt, [0, .04, .16, .5, .84, 1], [.5, 1.35, .95, .72, .9, .18]) * np.interp(tt, np.linspace(0, 1, 7), rg.uniform(.85, 1.15, 7)); v = sd / W[u]
    m = 48; tex = cv2.GaussianBlur(rg.normal(size=(m, n)).astype(np.float32), (0, 0), sigmaX=60 * k, sigmaY=max(1.1, m / (2 * width) * .75)); tex /= tex.std(); hair = np.interp(tt, [0, .3, .7, 1], [-1.6, -.5, .1, 1.1]) * dry; a = np.clip(.95 - (tex * .55 + hair) * dry * 1.5, 0, 1)
    A = cv2.remap(a.astype(np.float32), u.astype(np.float32), ((v * .5 + .5) * (m - 1)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); A *= np.clip((1 - np.abs(v)) * W[u] / 1.1 + .5, 0, 1) * (np.abs(al) < 2.5); out[t0:b, l:r] = A; return cv2.GaussianBlur(out, (0, 0), .45 * k)


def draw_ties(C, L, M, k):
    """炎国以内是淡金，牵到外面的是朱红"""
    h, w = C.shape[:2]; out = {'塔露拉', '风笛'}; ties = [(t[0], t[1], t[2] if len(t) > 2 else .12, t[3] if len(t) > 3 else 1) for t in L['ties']]

    def one(i):
        a, b, bend, wt = ties[i]; x = bool({a, b} & out)
        return stroke(h, w, curve(M, L['people'][a], L['people'][b], bend), (3.6 if x else 2.7) * k * wt, i + 3), x
    with ThreadPoolExecutor(8) as ex: ts = list(ex.map(one, range(len(ties))))
    for m, x in ts:
        C = C * (1 - (np.clip(G(m, 3.2 * k) * 1.5, 0, 1) * (.42 if x else .62))[..., None])                # 线底下压暗一点，亮的云上也看得见
        C = mix(C, hexc('#d92f1e' if x else '#fff2cf'), np.clip(m * 1.1, 0, 1))
    return C


def busts(D, L, M, k):
    """每个人裁好、缩好、和当地的光对上。返回：贴图、透明度、清晰的那部分、位置"""
    h, w = D['Depth'].shape; z = D['Depth']; pit = np.sin(np.radians(L['camera']['pitch'])); out = []
    for i, (n, p) in enumerate(sorted(L['people'].items(), key=lambda q: q[1]['at'][1])):
        im, x0, y0, fy, d = place.stand(M, p); a = np.asarray(im, np.float32) / 255; ih, iw = a.shape[:2]
        l, t, r, b = max(0, x0), max(0, y0), min(w, x0 + iw), min(h, y0 + ih); yr = (np.arange(t, b)[:, None] - y0) / ih * np.ones((1, r - l), np.float32); xr = (np.arange(l, r)[None] - x0) / iw * np.ones((b - t, 1), np.float32)
        a = a[t - y0:b - y0, l - x0:r - x0]; al, rgb = a[..., 3], a[..., :3]; gy, gx = np.mgrid[t:b, l:r].astype(np.float32) / k
        ns = fbm(gx, gy, .020, 40 + i, 4, .5, 2.2) * .5 + fbm(gx, gy, .05, 60 + i, 3, 2.0, .5) * .35                       # 横的雾加竖的笔
        soft = np.clip((1.02 - yr) / .34 + ns * .30 * ramp(yr, .45, .8), 0, 1).astype(np.float32); crisp = np.clip((.80 - yr) / .22 + ns * .55, 0, 1).astype(np.float32)
        far = float(ramp(np.float32(L['camera']['target'][1] - p['at'][1]), 20, 110)); rgb = rgb + (hexc('#c9d3de') - rgb) * (.03 + .12 * far)
        out.append(dict(n=n, box=(l, t, r, b), rgb=rgb, al=al * ramp(soft, 0, .9), crisp=al * ramp(crisp, .05, .9), yr=yr + ns * .13 + .02, base=(x0 + iw * p['foot'][0], fy)))
    return out


def main():
    t0 = time.time(); L = place.layout(); D = load(sys.argv[1]); M = place.Map(D); h, w = D['Depth'].shape; k = w / 1600
    T, fog, lit = lightup(D, L); print('光', round(time.time() - t0, 1))
    bs = [] if '--nopeople' in sys.argv else busts(D, L, M, k); seg = segments(D); boost = np.zeros((h, w), np.float32)
    for i, q in enumerate(bs):                                                             # 先把人放进底色里，下半截就跟山一起被画出来
        l, t, r, b = q['box']; reg = T[t:b, l:r]; reg *= (1 - G(q['al'], 9 * k) * .42)[..., None]; reg[:] = mix(reg, q['rgb'], q['al']); sg = seg[t:b, l:r]; sg[(q['al'] > .5) & (q['yr'] < .72)] = 900000 + i; boost[t:b, l:r] = np.maximum(boost[t:b, l:r], q['al'] * ramp(1 - q['yr'], .05, .5))
    if '--nopaint' in sys.argv: C = T
    else:
        ang = flow(D); ang = np.where(fog > .45, ang * .15, ang); g = lum(T)
        e = G(np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)), 6 * k)
        det = np.clip(e / np.percentile(e, 90), .10, 1.5) * (1 - .6 * fog)
        city = G((D['Object Index'] >= 10).astype(np.float32), 5 * k); det = np.maximum(np.maximum(det, city * 1.5), boost * 1.5); det = np.maximum(det, np.clip(D['at']('red'), 0, 1) * .62)
        C, hg = brush.paint(T, ang, seg, det, sizes=[60 * k, 32 * k, 17 * k, 9 * k, 5 * k] + ([3.1 * k, 2.0 * k] if k > 1.5 else [3.2 * k])); C = mix(brush.relief(C, hg, .05, k), T, city * .45); sm = cv2.blur(cv2.GaussianBlur(C, (0, 0), 1.2 * k), (int(34 * k), max(1, int(2 * k)))); C = mix(C, sm, np.clip(fog * 1.1 - .25, 0, .55) * (1 - boost))
    print('画', round(time.time() - t0, 1)); C = draw_ties(C.astype(np.float32), L, M, k)
    for q in bs:
        l, t, r, b = q['box']; reg = C[t:b, l:r]; reg[:] = mix(reg, np.clip(q['rgb'], 0, 1), q['crisp'])
    tm = lettering.title(L, 'thick', w, h)
    if tm is not None:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k; dry = np.clip(1.15 - ramp(fbm(xx, yy, .02, 77, 5, .25, 2.4), .55, 1.5) * .8, 0, 1); C = C * (1 - (G(tm, 7 * k) * .38)[..., None]); C = mix(C, hexc('#c92a1c') * (.86 + .14 * dry[..., None]), tm * dry)
    C = lettering.names(C, L, M, 'thick')
    print('人', round(time.time() - t0, 1)); yy, xx = np.mgrid[0:h, 0:w]
    vg = np.clip(1 - .20 * (((xx / w - .52) / .72) ** 2 + ((yy / h - .46) / .78) ** 2) ** 1.6, .4, 1).astype(np.float32)
    C = C * vg[..., None] + (G(np.random.default_rng(1).normal(size=(h, w)).astype(np.float32), .7 * k) * .012)[..., None]
    Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)).save(sys.argv[2]); print('好了', round(time.time() - t0, 1))


if __name__ == '__main__': main()

"""整片泰拉的远景：调光 → 版图边线和主色 → 城市的灯 → 关系线 → 徽记、国名 → 干员头像。
用法：R terra_comp.py 渲染.npz 输出.png [--bare 只看地形]
人物一律用官方干员头像，不出现任何裁剪立绘（用户 2026-12-27 定）。位置、颜色、名单都在 terra.json。"""
import collections, json, pathlib, sys, time, numpy as np, cv2
from scipy import ndimage as N
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE))
import lettering
from thick import ramp, srgb, lum, G
from thick_comp import hexc, mix, fbm


def view(D, W):
    """地图坐标 → 画面坐标；画面每个点 → 地图坐标"""
    H = W['H']; res, X0, Y0 = float(W['res']), float(W['X0']), float(W['Y0']); P = D['proj']; o = D['origin']; h, w = D['Depth'].shape

    def z(x, y): return cv2.remap(H, np.float32((np.asarray(x) - X0) / res - .5).reshape(-1, 1), np.float32((np.asarray(y) - Y0) / res - .5).reshape(-1, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).ravel()

    def px(xy, lift=0.):
        xy = np.asarray(xy, float).reshape(-1, 2); zz = np.maximum(z(xy[:, 0], xy[:, 1]), 0) + lift; v = np.stack([xy[:, 0] - o[0], o[1] - xy[:, 1], zz, np.ones(len(xy))], -1) @ P.T
        return np.stack([(v[:, 0] / v[:, 3] * .5 + .5) * w, (.5 - v[:, 1] / v[:, 3] * .5) * h], -1)
    Q = D['Position']; mx = Q[..., 0] + o[0]; my = o[1] - Q[..., 1]; u = ((mx - X0) / res - .5).astype(np.float32); vv = ((my - Y0) / res - .5).astype(np.float32); inside = (u > 0) & (vv > 0) & (u < H.shape[1] - 1) & (vv < H.shape[0] - 1)

    def at(k, m=cv2.INTER_LINEAR): return cv2.remap(W[k].astype(np.float32), u, vv, m, borderMode=cv2.BORDER_CONSTANT, borderValue=0) * inside
    return px, at, mx, my


def hexes():
    j = json.load(open(ROOT / 'out/terra_hex.json')); p = j['p']; own = {(a, b): n for a, b, n in j['cells']}; ang = np.deg2rad(np.arange(6) * 60 + 30)

    def pos(uv): q = uv @ np.array([[p[0], p[2]], [p[1], p[3]]]).T; return q / (1 + p[6] * q[:, :1] / 1000 + p[7] * q[:, 1:] / 1000) + np.array([p[4], p[5]])

    def corners(a, b, s=1.0): return pos(np.array([[a + (b % 2) * .5, b * np.sqrt(3) / 2]]) + np.stack([np.cos(ang), np.sin(ang)], -1) / np.sqrt(3) * s)

    def centre(a, b): return pos(np.array([[a + (b % 2) * .5, b * np.sqrt(3) / 2]]))[0]
    return own, corners, centre


def borders(own, corners):
    """每国的外轮廓：只留两边不同国的那条边。返回 {国: [两端点…]}"""
    E = collections.defaultdict(list)
    for (a, b), n in own.items():
        c = corners(a, b); o = b % 2; nb = [(a + o, b + 1), (a - 1 + o, b + 1), (a - 1, b), (a - 1 + o, b - 1), (a + o, b - 1), (a + 1, b)]          # 从 30 度开始逆着数的六条边
        for i in range(6):
            if own.get(nb[i]) != n: E[n].append((c[i], c[(i + 1) % 6]))
    return E


def lines(h, w, segs, width):
    """抗锯齿的线段，画在三倍大的图上再缩回来"""
    ss = 2; m = np.zeros((h * ss, w * ss), np.uint8)
    for a, b in segs: cv2.line(m, tuple(np.round(a * ss * 16).astype(int)), tuple(np.round(b * ss * 16).astype(int)), 255, max(1, round(width * ss)), cv2.LINE_AA, 4)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def grade(D, W, k):
    """石墨灰的大陆：低低的侧光勾山脊，海沉下去，没探明的地方进黑雾，云影压出深浅"""
    px, at, mx, my = view(D, W); c = np.maximum(D['Combined'][..., :3], 0); h, w = c.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); sea = D['Object Index'] == 2; fade = at('fade'); d = at('d')
    T = srgb(c * .92 / (1 + c * .62)).astype(np.float32); l = lum(T)[..., None]; T = l + (T - l) * 1.05; T = np.clip(T, 0, 1); T = mix(T, ramp(T, .02, .98), np.full((h, w), .55, np.float32))
    cl = fbm(mx, my, .0062, 5, 5, 1, 1.35); T = T * (.52 + .60 * ramp(cl, -1.1, .9))[..., None]
    s1 = fbm(xx / k, yy / k, .012, 9, 4, .30, 2.6); S = mix(np.broadcast_to(hexc('#0c141c'), T.shape), hexc('#1d2f3d'), ramp(-d, 26, 0) * .85 + ramp(s1, .2, 1.8) * .16); S = S + (ramp(-d, 3.2, .2) * .10)[..., None] * hexc('#9fc0d6'); T = np.where(sea[..., None], S + T * .25, T)
    fog = np.clip(ramp(fbm(mx, my, .012, 15, 5, .8, 1.7) + (1 - ramp(fade, .45, 1)) * 1.2, .55, 2.2), 0, 1); T = mix(T, hexc('#26323d'), fog * .42 * (1 - at('pl') * .5)); T = mix(np.broadcast_to(hexc('#070a0e'), T.shape), T, np.clip(fade, 0, 1) ** 1.9)
    return np.clip(T, 0, 1).astype(np.float32), px, at


def lights(C, L, px, k):
    """官方地图上标了位置的城市，各透出一小片灯火"""
    h, w = C.shape[:2]; r = np.random.default_rng(6); A = np.zeros((h, w), np.float32)
    for x, y, s in L['cities']:
        n = int(15 * s); q = np.stack([x + r.normal(0, 2.1 * s ** .5, n), y + r.normal(0, 1.7 * s ** .5, n)], -1); p = px(q, .5); b = r.uniform(.35, 1, n) ** 1.5
        for (u, v), a in zip(p, b):
            if 1 < u < w - 2 and 1 < v < h - 2: cv2.circle(A, (int(u * 8), int(v * 8)), int(k * r.uniform(.32, .60) * 8), float(a), -1, cv2.LINE_AA, 3)
    g = np.clip(A, 0, 1)[..., None] * hexc('#ffdca4') * .62 + (G(A, 2.6 * k) * 2.6)[..., None] * hexc('#f0a552') + (G(A, 11 * k) * 9.0)[..., None] * hexc('#c4702c'); return 1 - (1 - C) * (1 - np.clip(g, 0, .96))


def arc(a, b, lift, n=140):
    a, b = np.asarray(a, float), np.asarray(b, float); d = np.hypot(*(b - a)); m = (a + b) / 2 - np.array([0, d * lift]); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * m + t * t * b


def ties(C, L, at_, k):
    """跨势力的关系：一道细光，从一个人飞到另一个人。地上留一条淡影，看得出它悬着"""
    h, w = C.shape[:2]
    for t in L['ties']:
        p = arc(at_[t[0]], at_[t[1]], t[2] if len(t) > 2 else .16); seg = list(zip(p[:-1], p[1:])); g = arc(at_[t[0]], at_[t[1]], 0); sh = lines(h, w, list(zip(g[:-1], g[1:])), 2.4 * k); C = C * (1 - G(sh, 3.4 * k)[..., None] * .30); wt = t[3] if len(t) > 3 else 1; m = lines(h, w, seg, 1.2 * k * wt) * (.55 + .45 * wt); C = 1 - (1 - C) * (1 - (G(m, 3.4 * k) * 1.5)[..., None] * hexc('#d9b27a') * .8); C = mix(C, hexc('#fff0d2'), np.clip(m * 1.05, 0, 1) * .95)
    return C


def paste(C, rgba, x, y):
    h, w = C.shape[:2]; ih, iw = rgba.shape[:2]; l, t, r, b = max(0, x), max(0, y), min(w, x + iw), min(h, y + ih)
    if r <= l or b <= t: return
    a = rgba[t - y:b - y, l - x:r - x]; R = C[t:b, l:r]; R[:] = R + (a[..., :3] - R) * a[..., 3:]


def shade(C, m, x, y, s, a):
    """给浮在上面的东西垫一层软影，不用框也看得清"""
    h, w = C.shape[:2]; pad = int(s * 4); q = np.pad(m, pad); q = np.clip(G(q, s) * 1.35, 0, 1); x -= pad; y -= pad; l, t, r, b = max(0, x), max(0, y), min(w, x + q.shape[1]), min(h, y + q.shape[0])
    if r > l and b > t: C[t:b, l:r] *= (1 - q[t - y:b - y, l - x:r - x] * a)[..., None]


def emblem(n, px_h):
    f = ROOT / 'references/official/logo' / f'Logo_{n}.png'
    if f.exists(): im = Image.open(f).convert('RGBA'); a = np.asarray(im.getchannel('A'), np.float32) / 255
    else: a = kazdel()
    ys, xs = np.where(a > .2); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; k = px_h / max(a.shape[0], a.shape[1] * .72); return cv2.resize(a, (max(1, round(a.shape[1] * k)), max(1, round(a.shape[0] * k))), interpolation=cv2.INTER_AREA)


def kazdel():
    """卡兹戴尔没有现成的透明徽记，用泰拉观测站照官方地图描的那份矢量图"""
    import re
    s = (ROOT / 'references/terra-atlas-cn/kazdel.svg').read_text(); vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', s).group(1).split()]; k = 900 / vb[3]; im = np.zeros((900, round(vb[2] * k)), np.uint8); P = []
    for d in re.findall(r'\sd="([^"]+)"', s): P += [np.round((np.array(q) - vb[:2]) * k * 16).astype(np.int32) for q in lettering.path(d) if len(q) > 2]
    cv2.fillPoly(im, P, 255, cv2.LINE_AA, 4); return im.astype(np.float32) / 255


def marks(C, L, px, k):
    """徽记加国名，直接印在地上方，不要黑框"""
    for n, q in L['nations'].items():
        x, y = px([q['at']])[0]; e = emblem(q.get('logo', n), q.get('h', 46) * k); eh, ew = e.shape; t, pad = lettering.text(n, round(q.get('t', 19) * k), 900, .04); th, tw = t.shape; side = q.get('side', 'r'); X, Y = round(x - ew / 2), round(y - eh / 2)
        tx, ty = (X + ew + round(5 * k) - pad, Y + eh // 2 - th // 2) if side == 'r' else (X - tw - round(5 * k) + pad, Y + eh // 2 - th // 2) if side == 'l' else (round(x - tw / 2), Y + eh + round(4 * k) - pad)
        for m, xx, yy in ((e, X, Y), (t, tx, ty)):
            shade(C, m, xx, yy, 5 * k, .62); shade(C, m, xx, yy, 1.4 * k, .5); paste(C, np.dstack([np.broadcast_to(hexc('#f4f1ea'), m.shape + (3,)), m * .96]), xx, yy)


def token(name, s, col, k):
    """一枚六边形头像：官方干员头像放进地图自己的六边形格子里，边上一圈本国的颜色"""
    f = ROOT / 'references/people/avatar' / f'头像_{name}.png'; im = Image.open(f).convert('RGBA'); ss = 3; S = round(s * ss); H = round(s * 2 / np.sqrt(3) * ss); yy, xx = np.mgrid[0:H, 0:S].astype(np.float32); u = (xx + .5 - S / 2) / (S / 2); v = (yy + .5 - H / 2) / (H / 2)
    r = np.maximum(np.abs(u), np.abs(u) * .5 + np.abs(v)); e = 2 / S; body = np.clip((1 - r) / e, 0, 1); rim = np.clip((r - (1 - 3.0 * k * ss / S * 2 / 1.0 * .5)) / e, 0, 1); q = H * .98; av = np.asarray(im.resize((round(q), round(q)), Image.LANCZOS), np.float32) / 255; A = np.zeros((H, S, 4), np.float32); ox, oy = (av.shape[1] - S) // 2, 0; a = av[:, ox:ox + S]; A[H - a.shape[0]:] = a[:H]
    bg = mix(np.broadcast_to(hexc('#1b232b'), (H, S, 3)), hexc(col), np.full((H, S), .30, np.float32) * ramp(v, -1.1, 1.0)); rgb = bg * (1 - A[..., 3:]) + A[..., :3] * A[..., 3:]; rgb = mix(rgb, hexc(col) * .55 + .45 * hexc('#ffffff'), rim); out = np.dstack([rgb, body]); return cv2.resize(out, (round(s), round(H / ss)), interpolation=cv2.INTER_AREA)


def people(C, L, px, at_, k):
    for n, q in sorted(L['people'].items(), key=lambda t: t[1]['at'][1]):
        g = px([q['at']])[0]; x, y = at_[n]; s = q.get('s', 50) * k; T = token(q.get('img', n), s, L['nations'][q['nation']]['color'], k); th, tw = T.shape[:2]; X, Y = round(x - tw / 2), round(y - th / 2)
        cv2.line(C, tuple(np.round(g).astype(int)), (round(x), round(y)), tuple(float(v) for v in hexc(L['nations'][q['nation']]['color']) * .6 + .3), max(1, round(.8 * k)), cv2.LINE_AA)
        shade(C, T[..., 3], X, Y + round(3 * k), 5 * k, .75); paste(C, T, X, Y)
        t, pad = lettering.text(n, round(12.5 * k), 900, .05); X2, Y2 = round(x - t.shape[1] / 2), round(y + th / 2 + 3 * k) - pad; shade(C, t, X2, Y2, 3 * k, .85); shade(C, t, X2, Y2, 1 * k, .6); paste(C, np.dstack([np.broadcast_to(hexc('#ece7dc'), t.shape + (3,)), t]), X2, Y2)


def main():
    t0 = time.time(); L = json.load(open(HERE / 'terra.json')); D = dict(np.load(sys.argv[1])); W = np.load(ROOT / 'out/terra_world.npz'); h, w = D['Depth'].shape; k = w / 1600; C, px, at = grade(D, W, k); print('光', round(time.time() - t0, 1))
    if '--bare' not in sys.argv:
        own, corners, centre = hexes(); E = borders(own, corners); nat = at('nat', cv2.INTER_NEAREST).round().astype(int); ids = json.load(open(ROOT / 'out/terra_ids.json')); by = {q['id']: q['color'] for q in L['nations'].values() if q.get('id')}
        for n, segs in E.items():
            c = hexc(by[n]); area = (nat == ids.index(n) + 1).astype(np.float32); inner = area * np.clip(1 - G(area, 9 * k), 0, 1) * 1.5; C = C + (c * (.25 + .75 * lum(C)[..., None]) - C) * (area * .10 + np.clip(inner, 0, .62))[..., None]                       # 边上浓、里面淡
            p = [(px([a], .15)[0], px([b], .15)[0]) for a, b in segs]; m = lines(h, w, p, 1.25 * k); C = C * (1 - G(m, 2.4 * k)[..., None] * .35); C = 1 - (1 - C) * (1 - (G(m, 3.0 * k) * .85)[..., None] * c * .7); C = mix(C, c * .72 + .28, np.clip(m, 0, 1) * .92)
        print('版图', round(time.time() - t0, 1)); C = lights(C.astype(np.float32), L, px, k); at_ = {n: px([q['at']])[0] - np.array([0, q.get('up', 34) * k]) for n, q in L['people'].items()}
        C = np.ascontiguousarray(ties(C, L, at_, k).astype(np.float32)); marks(C, L, px, k); people(C, L, px, at_, k)
    yy, xx = np.mgrid[0:h, 0:w]; vg = np.clip(1 - .30 * (((xx / w - .5) / .70) ** 2 + ((yy / h - .5) / .72) ** 2) ** 1.7, .35, 1).astype(np.float32); C = C * vg[..., None] + (G(np.random.default_rng(1).normal(size=(h, w)).astype(np.float32), .6 * k) * .010)[..., None]
    Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)).save(sys.argv[2]); print('好了', round(time.time() - t0, 1))


if __name__ == '__main__': main()

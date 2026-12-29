"""把渲好的街拆成网页用的几层，存进 site/orgs/volcano/img/。颜色的算式和静帧的 comp.py 是同一套，只是一层层分开调，网页里再叠。
用法：art/r.sh art/orgs/volcano/street/layers.py [wide] [tall] [parts]        先跑 web.sh、board.sh、sky.mjs；默认全出，几层同时算
每种窗口：
  <窗>-day、-dusk0、-dusk1   街：白天、傍晚牌子全灭、傍晚牌子全亮。day 带透明（天那一块是空的），另两张共用它的透明
  <窗>-sky-day、-sky-dusk     天和云；-plume-day、-plume-dusk 火山烟，单独一层，网页里慢慢往上翻
  <窗>-map                    说明图：红 哪里许喷泉盖上去，绿 水面，蓝 会被风吹动的树叶
  <窗>-glow                   三张晕光从上往下拼：白天、傍晚灭、傍晚亮
  <窗>-still-day、-still-dusk 没有显卡画布时用的整张图；-still-far 看档案时虚掉的那张
公用：fountain 喷泉一秒半的循环，一格格拼成一张；sheep 三只小羊；head-、headtall-、board-、pole 档案路牌的几件"""
import sys, json, math, pathlib, cv2, numpy as np
from multiprocessing import get_context
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from views import VIEWS
P = pathlib.Path(__file__).resolve().parents[4]; O = P / 'out/orgs/volcano/street'; IMG = P / 'site/orgs/volcano/img'; HERE = pathlib.Path(__file__).parent
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; lum = lambda q: q @ np.array([.2126, .7152, .0722], np.float32)
ss = lambda a, b, q: (lambda t: t * t * (3 - 2 * t))(np.clip((q - a) / (b - a), 0, 1)); over = lambda b, c, a: b * (1 - a[..., None]) + c * a[..., None]
def load(p): a = cv2.imread(str(p), cv2.IMREAD_UNCHANGED); assert a is not None, p; a = a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255); return a[..., [2, 1, 0, 3]] if a.ndim == 3 and a.shape[2] == 4 else a[..., ::-1]
def far(view, big):
    """看档案时虚掉的街，没有显卡画布时用：在线性光里虚，亮处开花，和 street.js 的 SOFT 是同一个意思。虚过的图不用大"""
    h, w = big.shape[:2]; k = 480 / w; c = cv2.resize(np.clip(big, 0, 1).astype(np.float32), (480, round(h * k)), interpolation=cv2.INTER_AREA) ** 2.4; c = c + np.maximum(c - .55, 0) * 2.2
    return save(f'{view}-still-far', np.clip(cv2.GaussianBlur(c, (0, 0), 7 * 480 / VIEWS[view]['over'][2]), 0, None) ** (1 / 2.4) * .80, 80)


def save(name, a, q=86, half=False, exact=False, lossless=False):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); s = im.size if not half else (im.size[0] // 2, im.size[1] // 2); im = im.resize(s, Image.LANCZOS) if half else im; f = IMG / f'{name}.webp'; im.save(f, 'WEBP', quality=q, method=6, exact=exact, lossless=lossless); return f'{name} {s[0]}×{s[1]} {f.stat().st_size // 1024} KB'
def ramp(t, *st): p = [a for a, _ in st]; C = np.array([hx(c) for _, c in st]); return np.stack([np.interp(t, p, C[:, i]) for i in range(3)], -1).astype(np.float32)
def grid(view, k, size=None):
    """每个像素在设计稿哪里；再折算成横窗镜头里的同一个方向，两种窗口的天才是同一片"""
    V = VIEWS[view]; X0, Y0, W, H = V['over']; w, h = size or (round(W * k), round(H * k)); y, x = np.mgrid[:h, :w].astype(np.float32); u, v = X0 + (x + .5) * W / w, Y0 + (y + .5) * H / h; f = VIEWS['wide']['f'] / V['f']; return u, v, (u - V['cx']) * f + 720, (v - V['horizon']) * f + 360
def fbm(U, V_, seed, sx, sy, oct=6, rough=.55, warp=0):
    rng = np.random.default_rng(seed); a = np.zeros(U.shape, np.float32); t = 0; dy = 0
    if warp: q = np.random.default_rng(seed + 99).normal(0, 1, (8, 12)).astype(np.float32); big = cv2.resize(q, (1440, 900), interpolation=cv2.INTER_CUBIC); dy = cv2.remap(big, U.astype(np.float32), V_.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * warp
    for o in range(oct): f = 2 ** o; n = rng.normal(0, 1, (int(900 / sy * f) + 4, int(1440 / sx * f) + 4)).astype(np.float32); a += cv2.remap(n, (U / sx * f + 1).astype(np.float32), ((V_ + dy) / sy * f + 1).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT) * rough ** o; t += rough ** (2 * o)
    return a / t ** .5
def grade(img, day):
    img = np.clip(img, 0, 1.2); g = lum(img)[..., None]
    if day: lo = np.clip(1 - g / .42, 0, 1); img = img * (1 - .06 * lo) + hx('#2b2a6a') * (.075 * lo); hi = np.clip((g - .6) / .4, 0, 1); img = img * (1 + hi * (hx('#fff3df') - .95) * .5); m = lum(img)[..., None]; return m + (img - m) * 1.10
    lo = np.clip(1 - g / .36, 0, 1); img = img * (1 - .05 * lo) + hx('#3a1a66') * (.085 * lo); m = lum(img)[..., None]; return m + (img - m) * 1.08
def sky(view, day, k):
    u, v, U, V_ = grid(view, k); H = VIEWS[view]['horizon']; when = 'day' if day else 'dusk'; deep = np.clip(-V_ / 360, 0, 1)[..., None]
    if day: s = ramp(V_ / 360, (0, '#2f74d8'), (.35, '#4e93e8'), (.70, '#8cc0f3'), (1, '#d5ebf9')) * (1 - .22 * deep); c = fbm(U, V_, 5, 420, 70, 7, .62, 7); s = over(s, np.broadcast_to(hx('#f4f9ff'), s.shape), ss(.35, 2.4, c) * .42 * ss(330, 180, V_))
    else:
        s = ramp(V_ / 360, (0, '#3b2a78'), (.30, '#7a4aa3'), (.58, '#c667ab'), (.82, '#f58fb0'), (1, '#ffc3ae')) * (1 - .30 * deep); d = np.hypot((U - 940) / 620, (V_ - 330) / 330)[..., None]; s = s + np.exp(-d * d * 2.2) * np.array([.26, .12, .06], np.float32); r = max(1, round(9 * k * VIEWS[view]['f'] / VIEWS['wide']['f']))
        for seed, sx, sy, lo, hi, dark, lite, amt in ((11, 300, 62, -.1, 1.5, '#6a3d95', '#ff9dbb', .62), (12, 170, 30, .2, 1.7, '#7d459b', '#ffb3b8', .70), (17, 90, 17, .5, 1.9, '#8f4f9f', '#ffc2bd', .50)): c = fbm(U, V_, seed, sx, sy, 7, .60, 6); a = ss(lo, hi, c) * amt * ss(350, 270, V_); under = ss(-.5, 1.1, c - np.roll(c, r, 0) + .25)[..., None]; near = np.clip(1.35 - d * .62, .12, 1); s = over(s, hx(dark) * (1 - under * near) + hx(lite) * under * near, a)
    c = load(O / f'W_{view}_cum_{when}.png'); c = fit(c, s.shape, k, view); s = over(s, np.clip(c[..., :3], 0, 1), np.clip(c[..., 3], 0, 1))
    if not day: s = s + np.exp(-(((U - 943) / 60) ** 2 + ((V_ - 238) / 62) ** 2))[..., None] * np.array([.50, .20, .16], np.float32)
    return s
def fit(c, shape, k, view):
    """天上的图只渲到地平线下一点，补成整框"""
    W, H = VIEWS[view]['over'][2:]; w = round(W * k); c = cv2.resize(c, (w, round(c.shape[0] * w / c.shape[1])), interpolation=cv2.INTER_AREA if c.shape[1] > w else cv2.INTER_CUBIC); out = np.zeros((*shape[:2], 4), np.float32); n = min(len(c), shape[0]); out[:n] = c[:n, :shape[1]]; return out
def bleed(rgb, a):
    """透明的地方填上旁边的颜色，缩小、压缩以后边上不发黑"""
    out, m = rgb * a[..., None], a.copy(); S = [(out, m)]
    while min(S[-1][1].shape) > 4: c, n = S[-1]; S.append((cv2.resize(c, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.resize(n, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)))
    c, n = S[-1]; fill = c / np.maximum(n, 1e-4)[..., None]
    for c, n in S[-2::-1]: up = cv2.resize(fill, n.shape[::-1], interpolation=cv2.INTER_LINEAR); fill = np.where(n[..., None] > 1e-3, c / np.maximum(n, 1e-4)[..., None] * np.clip(n * 1.0, 0, 1)[..., None] + up * (1 - np.clip(n, 0, 1))[..., None], up)
    return np.where(a[..., None] > .996, rgb, np.where(a[..., None] > .02, rgb, fill))
def bloom(full, day, k, size):
    lo, a, b = (.80, .16, .10) if day else (.62, .42, .30); q = cv2.resize(np.clip(np.clip(full, 0, 1) - lo, 0, 1), size, interpolation=cv2.INTER_AREA); s = size[0] / full.shape[1] * k; return cv2.GaussianBlur(q, (0, 0), 4 * s) * a + cv2.GaussianBlur(q, (0, 0), 20 * s) * b
def view_day(view): return one(view, 'day')
def one(view, what):
    """街的一张：调色、存两种大小；交回晕光和整张合成"""
    day = what == 'day'; k = {'wide': 2, 'tall': 2}[view]; S = load(O / f'W_{view}_{dict(day="day", dusk0="off", dusk1="on")[what]}.png'); a = S[..., 3]; c = grade(S[..., :3], day); s = grade(sky(view, day, k), day); plume = fit(load(O / f'W_{view}_plume_{"day" if day else "dusk"}.png'), s.shape, k, view); p3 = grade(plume[..., :3], day); full = over(over(s, p3, np.clip(plume[..., 3], 0, 1)), c, a)
    say = []; rgb = bleed(np.clip(c, 0, 1), a); say.append(save(f'{view}-{what}-2x', np.dstack([rgb, a]) if day else rgb, 84, exact=True)); say.append(save(f'{view}-{what}-1x', np.dstack([rgb, a]) if day else rgb, 84, half=True, exact=True))
    if what != 'dusk0': w = 'day' if day else 'dusk'; say.append(save(f'{view}-sky-{w}', s, 88, half=True)); say.append(save(f'{view}-plume-{w}', np.dstack([bleed(np.clip(p3, 0, 1), np.clip(plume[..., 3], 0, 1)), np.clip(plume[..., 3], 0, 1)])[:round(plume_rows(view) * k)], 88, half=True, exact=True))
    W, H = VIEWS[view]['over'][2:]; g = bloom(full, day, k, (W // 4, H // 4)); np.save(O / f'glow_{view}_{what}.npy', g)
    if what != 'dusk0': big = 1 - (1 - np.clip(full, 0, 1)) * (1 - np.clip(cv2.resize(g, full.shape[1::-1], interpolation=cv2.INTER_CUBIC), 0, 1)); u, v, *_ = grid(view, k); sw, sh = VIEWS[view]['size']; big *= (1 - .40 * np.clip(np.hypot((u - sw / 2) / (sw * .70), (v - sh * .49) / (sh * .733)) - .55, 0, 1) ** 1.5)[..., None]; big = fountain_on(big, view, u, v, day); say.append(save(f'{view}-still-{"day" if day else "dusk"}', cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA), 84)); say += [] if day else [far(view, cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA))]
    print('\n'.join(say), flush=True)
plume_rows = lambda view: VIEWS[view]['horizon'] - VIEWS[view]['over'][1] + 40
def guard(view, u, v):
    """喷泉前面的牌子，水雾不能盖上去"""
    m = np.ones(u.shape, np.float32)
    for q in json.load(open(HERE / ('seats_tall.json' if view == 'tall' else 'seats.json'))).values():
        if q['y'] < FY: (px, py), r, hw = q['at'], q['r'], q['w'] / 2; m *= 1 - ((np.abs(u - px) < hw + 3) & (v > py + r + 1) & (v < py + r + 10 + q['h']) | (np.abs(u - px) < .866 * (r + 6)) & (np.abs(v - py) < r + 6 - np.abs(u - px) * .577))
    return m
# ── 喷泉：一颗颗水珠按抛物线走，每颗的来回正好是整圈，所以首尾接得上 ──
FX, FY, SPAN, FRAMES, COLS = -14.6, 75.5, 1.5, 40, 8; FW, FH, PPM = 7.2, 18.0, 25.0        # 一格宽几米、高几米，一米几个像素
def drops():
    rng = np.random.default_rng(1); n = 230000; vz = np.where(rng.random(n) < .62, 16.9 - np.abs(rng.normal(0, 1.5, n)), rng.uniform(6, 15, n)); vx = rng.normal(0, .27, n) * (1. + (16.9 - np.clip(vz, 0, 16.9)) * .16); T = 2 * vz / 9.8; loops = np.ceil(T / SPAN); return dict(vz=vz, vx=vx, T=T, cycle=loops * SPAN, phase=rng.random(n) * loops * SPAN, w=(.55 + .8 * rng.random(n)), big=rng.random(n) < .035)
def spray(d, time, ppm=PPM):
    t = (d['phase'] + time) % d['cycle']; ok = t < d['T']; t = np.where(ok, t, 0); X = d['vx'] * t / (1 + .06 * t) + .077 * t ** 1.5; Z = 1.9 + d['vz'] * t - 4.9 * t * t; ok &= Z > .4; w, h = round(FW * ppm), round(FH * ppm); A, B = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32); ix, iy = ((X + FW / 2) * ppm).astype(int), ((FH - Z) * ppm).astype(int); ok &= (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h); np.add.at(A, (iy[ok], ix[ok]), (d['w'] * (1 + .5 * (t > d['T'] / 2)))[ok]); b = ok & d['big']; np.add.at(B, (iy[b], ix[b]), 1.); s = ppm / 16.5; G = lambda q, r: cv2.GaussianBlur(q, (0, 0), r * s); D = s * s
    A = (G(A, .55) + G(A, 1.6) * 1.1 + G(A, 5) * 1.2) * D * .10 + G(B, .7) * D * .9; return np.clip(1 - np.exp(-A * .62), 0, .96) * .94
def fountain():
    d = drops(); w, h = round(FW * PPM), round(FH * PPM); sheet = np.zeros((h * -(-FRAMES // COLS), w * COLS), np.float32)
    for i in range(FRAMES): y, x = divmod(i, COLS); sheet[y * h:(y + 1) * h, x * w:(x + 1) * w] = spray(d, SPAN * i / FRAMES)
    print(save('fountain', sheet, 82), f'一格 {w}×{h}', flush=True)
def fountain_on(img, view, u, v, day):
    V = VIEWS[view]; m = V['f'] / FY; a = spray(drops(), 0., 40.); x = ((u - V['cx']) / m - FX + FW / 2) * 40; y = (FH - (V['height'] - (v - V['horizon']) / m)) * 40; a = cv2.remap(a, x.astype(np.float32), y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * guard(view, u, v); return over(img, (hx('#eef7fc') if day else hx('#eab6d2')) * np.ones_like(img), a)
def maps(view):
    k = 1; M = load(O / f'W_{view}_mask.png'); W, H = VIEWS[view]['over'][2:]; q = cv2.resize(M[..., :3] * M[..., 3:], (W, H), interpolation=cv2.INTER_AREA); u, v, *_ = grid(view, 1); water = q[..., 0]; leaf = np.clip(cv2.GaussianBlur(q[..., 1], (0, 0), 5) * 1.35, 0, 1); print(save(f'{view}-map', np.dstack([guard(view, u, v), water, leaf]), lossless=True), flush=True)
def glows(view): g = np.concatenate([np.load(O / f'glow_{view}_{w}.npy') for w in ('day', 'dusk0', 'dusk1')]); print(save(f'{view}-glow', g, 92), flush=True)
def parts():
    A = load(O / 'sheep.png'); print(save('sheep', cv2.resize(A, (288, 96), interpolation=cv2.INTER_AREA), 90, exact=True)); info = {}
    for f in sorted(O.glob('B_*.png')):
        part, group = f.stem.split('_')[1:]; q = load(f); a = q[..., 3]; c = q[..., :3]; k = 2
        if part in ('head', 'headtall'):                                        # 灯泡和霓虹带晕光；晕到牌子外面的那一圈也算进透明里
            warm = np.array([1.25, 1., .72], np.float32) if group in ('volcano', 'street') else 1.; hot = np.clip(c - .72, 0, 1) * (a > .5)[..., None] * warm * ({'city': .45}.get(group, 1.)); G = lambda s: cv2.GaussianBlur(hot, (0, 0), s * k); g = np.clip(G(5) * 1.5 + G(18) * 2.2 + G(46) * 1.8, 0, 1); lit = c * a[..., None]; lit = 1 - (1 - np.clip(lit, 0, 1)) * (1 - g); a2 = np.maximum(a, np.clip(g.max(-1) * 1.05, 0, 1)); c = lit / np.maximum(a2, 1e-3)[..., None]; a = a2
        name = 'pole' if part == 'pole' else f'{part}-{group}'; print(save(name, np.dstack([bleed(np.clip(c, 0, 1), a), a]), 88, exact=True), flush=True); info[name] = json.load(open(f.with_suffix('.json')))
    json.dump(info, open(O / 'parts.json', 'w'))
if __name__ == '__main__':
    want = [a for a in sys.argv[1:]] or ['wide', 'tall', 'parts']; ctx = get_context('fork'); IMG.mkdir(exist_ok=True)
    jobs = [(one, (v, w)) for v in want if v in VIEWS for w in ('day', 'dusk0', 'dusk1')] + [(maps, (v,)) for v in want if v in VIEWS] + ([(fountain, ()), (parts, ())] if 'parts' in want else [])
    R = [ctx.Process(target=f, args=a) for f, a in jobs]; [p.start() for p in R]; [p.join() for p in R]; bad = [f'{f.__name__}{a}' for (f, a), p in zip(jobs, R) if p.exitcode]; [glows(v) for v in want if v in VIEWS and not bad]; print('没成：' + '、'.join(bad) if bad else '全好了')

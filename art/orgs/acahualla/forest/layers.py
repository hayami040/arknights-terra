"""把渲好的俯瞰拆成网页用的几层，存进 site/orgs/acahualla/img/。先跑 web.sh。用法：layers.sh [wide] [tall] [flags]
每种窗口：
  <窗>-sun、-sky     只有太阳、只有天光的两张，线性光压成 (v/2.2)^(1/2.2)；sky 带透明（天那一块是空的）。各有 1x、2x
  <窗>-air           天、云、远山，同样压法
  <窗>-a             红 远处的雾有多浓，绿 峡谷里有多深，蓝 哪里是瀑布
  <窗>-b             红 湖水，绿 会动的树叶，蓝 旗
  <窗>-c             红绿 瀑布每往下一米在画面上挪几个像素（(v-.5)*12），蓝 近处两角压暗
  <窗>-d、-e         红 一直照得到太阳的地方；其余五个是五拨人各自的地方：嘉维尔意志、燧石；森蚺、依娜姆、际崖城
公用：flag-<代号> 档案的旗；jungle-wide、-tall 虚掉的林子；leaves 开场拨开的近叶"""
import sys, pathlib, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter, maximum_filter
from multiprocessing import get_context
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); P0 = HERE.parents[3]; O = P0 / 'out/orgs/acahualla/forest'; IMG = P0 / 'site/orgs/acahualla/img'; SC = 2.2
def save(name, a, q=86, size=None, lossless=False):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im = im.resize(size, Image.LANCZOS) if size else im; f = IMG / f'{name}.webp'; im.save(f, 'WEBP', quality=q, method=6, exact=True, lossless=lossless); return f'{name} {im.size[0]}×{im.size[1]} {f.stat().st_size // 1024} KB'
def enc(v): return np.clip(v / SC, 0, 1) ** (1 / 2.2)
def bleed(c, a):
    """透明的地方填旁边的颜色，缩小、压缩以后边上不发黑"""
    n = np.maximum(a, 0); S = [(c * n, n)]
    while min(S[-1][1].shape[:2]) > 6: x, m = S[-1]; h, w = m.shape[0] // 2 * 2, m.shape[1] // 2 * 2; S.append(tuple(q[:h, :w].reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3)) for q in (x, m)))
    fill = S[-1][0] / np.maximum(S[-1][1], 1e-4)
    for x, m in S[-2::-1]: up = np.repeat(np.repeat(fill, 2, 0), 2, 1); up = np.pad(up, ((0, m.shape[0] - up.shape[0]), (0, m.shape[1] - up.shape[1]), (0, 0)), 'edge'); fill = np.where(m > .02, x / np.maximum(m, 1e-3), up)
    return fill
def world(view):
    sys.argv = ['x', '--view', view]; [sys.modules.pop(k, None) for k in ('world', 'comp')]; import world as w, comp as c; return w, c
def grid(w, shape):
    X0, Y0, W, H = w.OVER; h, n = shape[:2]; return np.meshgrid(X0 + (np.arange(n) + .5) * W / n, Y0 + (np.arange(h) + .5) * H / h)
def light(view, big):
    w, c = world(view); P = c.load(str(O / f'W_{view}.exr')); C = P['Combined']; al = C['A'][..., None]; a_ = np.maximum(al, 1e-3); sun, sky = c.rgb(P['Combined_sun']), c.rgb(P['Combined_sky']); own = np.maximum(c.rgb(C) - sun - sky, 0); H, W = al.shape[:2]; half = (W // 2, H // 2); say = []
    for name, v in (('sun', sun / a_), ('sky', (sky + own * .8) / a_)):
        e = enc(bleed(v, (al > .02) * al)); e = np.dstack([e, al]) if name == 'sky' else e; say += [save(f'{view}-{name}-2x', e, 84), save(f'{view}-{name}-1x', e, 84, half)]
    print('\n'.join(say), flush=True)
def maps(view, _):
    w, c = world(view); st, fb = w.st, w.fb; P = c.load(str(O / f'W_{view}.exr')); al = P['Combined']['A'][::2, ::2]; pos = c.rgb(P['Position'])[::2, ::2]; hit = al > .02; X, Y = grid(w, al.shape); px_, py_, pz_ = (np.where(hit, pos[..., i], 0) for i in range(3)); dist = np.where(hit, np.linalg.norm(pos - (0, 0, w.CAM), axis=-1), 1e5)
    fall, kind = (c.rgb(c.load(str(O / f'W_{view}_{k}.exr'))['Combined']) for k in ('fall', 'kind')); G = lambda a, s: gaussian_filter(a.astype(np.float32), s); H, W = al.shape; half = (W // 2, H // 2); say = []
    f = np.minimum((1 - np.exp(-np.maximum(dist - 300, 0) / 4300)) * hit, .88); f = np.where(hit, f, .88); f = np.where(al > .985, f, maximum_filter(f, 3)); deep = np.where(hit & (py_ < 450) & (pz_ < 8), np.clip((8 - pz_) / 136, 0, 1), 0); cov = np.clip(fall[..., 2], 0, 1); say.append(save(f'{view}-a', np.dstack([f, G(deep, 4), G(cov, .8)]), lossless=True))
    near = st(520, 150, py_); say.append(save(f'{view}-b', np.dstack([np.clip(kind[..., 0], 0, 1) * (py_ < 1400), np.clip(G(np.clip(kind[..., 1], 0, 1), 3) * 1.1, 0, 1) * near, np.clip(kind[..., 2], 0, 1)]), lossless=True))
    s = np.maximum(G(cov, 5), 1e-4); fx, fy = (np.where(s > .01, G(fall[..., i] * (cov > .5), 5) / np.maximum(G((cov > .5).astype(np.float32), 5), 1e-3), .5) for i in (0, 1)); mid = st(330, 215, py_) * st(18, 60, np.abs(px_ - 12)) * hit; say.append(save(f'{view}-c', np.dstack([fx, fy, G(mid, 2)]), size=half, lossless=True))
    k_ = w.F / w.WIDE_['F']; keep = np.zeros_like(al); R = {}; soft = 1 + .5 * (fb(px_ / 40, py_ / 40, 260, 4) - .5)
    for k, (cx, cy, a, b) in w.SEAT.items():
        fx_, fd, fz, fw, fh = w.flag_at(k); u, v = w.px(fx_, fd, fz - fh / 2); m = w.F / fd; ground = np.hypot((px_ - cx) / a, (py_ - cy) / b); near_ = np.hypot(X - u, Y - v) / (m * fh); own = np.abs(py_ - fd) < 60 * fd / 400
        keep = np.maximum(np.maximum(keep, st(1.9, .9, ground)), st(1.30, .52, near_) * own); lit = st(1.75, .95, ground * soft) * (np.abs(py_ - cy) < b * 3); lit = np.maximum(lit, st(.92, .36, np.hypot((X - u) * 1.1, (Y - v) * .8) / (m * fh) * soft) * (py_ > fd * .9) * (py_ < fd * 1.25))
        if k == 'durin': lit = np.maximum(lit, .85 * st(150, 60, np.hypot(px_ - 20, (py_ - 372) * 1.6) * soft) * (py_ < 470) * (pz_ < 4))
        R[k] = G(lit * hit, 4 * k_)
    keep = np.maximum(keep, (py_ > 300) * (py_ < 440) * (np.abs(px_ - 12) < 90)); say += [save(f'{view}-d', np.dstack([G(keep, 3 * k_), R['gwill'], R['flint']]), size=half, lossless=True), save(f'{view}-e', np.dstack([R['senran'], R['inam'], R['durin']]), size=half, lossless=True)]; print('\n'.join(say), flush=True)
def air(view, _):
    w, c = world(view); st, fb, lin = w.st, w.fb, c.lin; k = w.F / w.WIDE_['F']; I = Image.open(O / f'W_{view}_cloud.png').convert('RGBA'); X0, Y0, W, H = w.OVER; rows = w.HOR - Y0 + 40; h, n_ = I.height, I.width; X, Y = np.meshgrid(X0 + (np.arange(n_) + .5) * W / n_, Y0 + (np.arange(h) + .5) * W / n_); X, Y = (X - w.CX) / k + 720, (Y - w.HOR) / k + 250; HOR = 250.
    t = np.clip((HOR - Y) / HOR, 0, 1)[..., None]; sk = lin('#dff3f4') + (lin('#7fc4ea') - lin('#dff3f4')) * st(0, .34, t) + (lin('#1f6cc4') - lin('#7fc4ea')) * st(.26, 1.05, t); ci = fb((X + Y * 2.2) / 520 + 8, (Y * 3.2 - X * .5) / 130 + 8, 240, 5) if view == 'tall' else fb((X + Y * 2.2) / 520, (Y * 3.2 - X * .5) / 130, 240, 5); sk = sk + (lin('#ffffff') - sk) * (st(.52, .80, ci) * st(0, 120, HOR - Y) * .55)[..., None]
    q = np.asarray(I, np.float32) / 255; a, q = q[..., 3:], q[..., :3] ** 2.2; L = q.mean(-1, keepdims=True); q = lin('#6f9ac2') * (1 - st(.34, 1.02, L)) + np.array([1.42, 1.38, 1.28]) * st(.34, 1.02, L); low = st(HOR - 96, HOR - 6, Y)[..., None]; q = q * (1 - .72 * low) + lin('#d6edf3') * 1.05 * .72 * low; a = a * (1 - st(HOR - 34, HOR - 6, Y)[..., None]); sk = sk * (1 - a) + q * a
    for i, (y0, amp, col, s_) in enumerate(((HOR - 9, 40, '#a9d3e6', 190), (HOR - 1, 26, '#8fc3da', 120))): r = y0 - amp * np.maximum(fb(X / s_ + i * 9 + 4, 0 * X, 250 + i, 5) - .36, 0) * 1.7; m = st(-1, 1, Y - r)[..., None]; sk = sk * (1 - m) + (lin(col) + (lin('#cfeaf0') - lin(col)) * st(HOR - 30, HOR + 14, Y)[..., None]) * m
    print(save(f'{view}-air', enc(sk), 90), flush=True)
def flag(k, _):
    w, c = world('wide'); P = c.load(str(O / f'L_{k}.exr')); C = P['Combined']; a = C['A'][..., None]; im = bleed(c.rgb(C) / np.maximum(a, 1e-3), (a > .02) * a); im = c.tone(im * .94); L = im.mean(-1, keepdims=True); im = (L + (im - L) * .90) * np.array([1.03, .985, 1.02], np.float32); print(save(f'flag-{k}', np.dstack([im, a]), 88), flush=True)
def jungle(view, _):
    w, c = world('wide'); st, fb, lin = w.st, w.fb, c.lin; P = c.load(str(O / f'L_bg_{view}.exr')); C = P['Combined']; al = C['A'][..., None]; im = c.rgb(C); h, n = im.shape[:2]; X0, Y0, W, H = (120, -140, 960, 1300) if view == 'tall' else (-160, -130, 1760, 1160); X, Y = np.meshgrid(X0 + (np.arange(n) + .5) * W / n, Y0 + (np.arange(h) + .5) * H / h); m = list(P[next(k for k in P if 'Mist' in k)].values())[0][..., None]
    glow = np.exp(-(((X - 520) / 430) ** 2 + ((Y - 250) / 330) ** 2))[..., None]; far = lin('#d9efcf') * (.10 + 1.25 * glow) + lin('#2f5a4a') * .30; im = im * al + far * 1.15 * (1 - al); f = 1 - np.exp(-3. * np.clip(m, 0, 1) ** 1.1); im = im * (1 - f) + far * f
    dark = 1 - .80 * st(500, 800, X + .22 * (Y - 450))[..., None]
    if view == 'tall': dark = np.minimum(1 - .72 * st(520, 690, X)[..., None], 1 - .84 * st(330, 520, Y)[..., None])
    im = im * dark * (1 - .35 * st(620, 900, Y)[..., None]); ac = (X - 120) * .8 - Y * .6; ray = fb(ac / 62 + 9, 0 * ac + 3, 400, 3); shaft = st(.44, .70, ray) * np.exp(-(((ac - 210) / 420) ** 2)) * st(820, 0, Y) * .13; im = im + lin('#fff0c0') * shaft[..., None] * (dark if view == 'tall' else 1); b = gaussian_filter(np.maximum(im - .75, 0), (14, 14, 0)); im = im + b * .55; print(save(f'jungle-{view}', c.tone(im * .94), 86), flush=True)
def leaves(*_):
    w, c = world('wide'); C = c.load(str(O / 'L_leaves.exr'))['Combined']; a = C['A'][..., None]; im = bleed(c.rgb(C) / np.maximum(a, 1e-3), (a > .02) * a) * .42; print(save('leaves', np.dstack([c.tone(im), a]), 80, (960, 600)), flush=True)
if __name__ == '__main__':
    want = sys.argv[1:] or ['wide', 'tall', 'flags']; jobs = [(f, v) for v in want if v in ('wide', 'tall') for f in (light, maps, air)] + ([(flag, k) for k in ('senran', 'flint', 'inam', 'gwill', 'durin')] + [(jungle, 'wide'), (jungle, 'tall'), (leaves, '')] if 'flags' in want else []) + [q for a in want for q in ([(leaves, '')] if a == 'leaves' else [(air, a[4:])] if a.startswith('air-') else [(maps, a[5:])] if a.startswith('maps-') else [(flag, a[5:])] if a.startswith('flag-') else [(jungle, a[7:])] if a.startswith('jungle-') else [])]; ctx = get_context('fork')
    R = [ctx.Process(target=f, args=(v, 0)) for f, v in jobs]; [p.start() for p in R]; [p.join() for p in R]; bad = [f'{f.__name__} {v}' for (f, v), p in zip(jobs, R) if p.exitcode]; print('没成：' + '、'.join(bad) if bad else '全好了'); sys.exit(bool(bad))

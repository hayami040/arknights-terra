"""合成：渲好的多层 exr 加上天、云、远处的雾、峡谷里的水雾和彩虹，调成官方那张俯瞰的蓝绿调子。
用法：comp.sh 渲.exr 输出.png [--sky 云.png] [--shade 0到1：太阳被云遮掉多少]"""
import sys, pathlib, numpy as np, OpenEXR
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from world import *
A = sys.argv[1:]; opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
def load(f):
    ch = {k: c for p in OpenEXR.File(f, separate_channels=True).parts for k, c in p.channels.items()}; P = {}
    for k, c in ch.items():
        q = k.split('.'); P.setdefault(q[-2] if len(q) > 1 else 'Combined', {})[q[-1]] = c.pixels.astype(np.float32)
    return P
def rgb(p): return np.stack([p[k] for k in ('RGB' if 'R' in p else 'XYZ')], -1)
lin = lambda h: np.array([((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)], np.float32)
def tone(im):
    """官方俯瞰的调子：暗部沉进青绿，亮部偏暖，中间拉开"""
    im = np.maximum(im, 0); L = (im @ np.array([.21, .72, .07], np.float32))[..., None]; im = L + (im - L) * 1.10; x = np.maximum(im, 0) * 1.18; im = x * (1 + x / 5.5) / (1 + x * .82); im = np.clip(im, 0, 1) ** (1 / 2.2); im = im + (np.clip(im, 0, 1) ** 2 * (3 - 2 * np.clip(im, 0, 1)) - im) * .34
    k = (1 - st(0, .55, im @ np.array([.3, .6, .1], np.float32)))[..., None]; return im + np.array([-.020, .012, .030], np.float32) * k
def shadow(x, y, off=(0., 0.)):
    """云影：照得到太阳的地方 1，云底下 0；按地上的位置算，网页里挪 off 就是云在走"""
    n = fb((x + off[0]) / 330 + 3.1, (y + off[1]) / 300 + 1.7, 230, 3); return 1 - st(.50, .60, n)
def gz0(x, y): return float(land(np.array([float(x)]), np.array([float(y)]))[0])
if __name__ == '__main__':
    P = load(A[0])
    if '--list' in A: print({k: list(v) for k, v in P.items()}); sys.exit()
    C = P['Combined']; al = C['A'][..., None]; h, w = al.shape[:2]; K = w / W; pos = rgb(P['Position']); sun, sky = rgb(P['Combined_sun']), rgb(P['Combined_sky']); own = np.maximum(rgb(C) - sun - sky, 0); X, Y = np.meshgrid((np.arange(w) + .5) / K, (np.arange(h) + .5) / K); hit = al[..., 0] > .02
    a_ = np.maximum(al, 1e-3); px_, py_, pz_ = (np.where(hit, pos[..., i], 0) for i in range(3)); dist = np.where(hit, np.linalg.norm(pos - (0, 0, CAM), axis=-1), 1e5); lit = np.where(hit, shadow(px_, py_), 1)
    # 近处两角、画框边压暗，太阳留给瀑布、湖和岛；五拨人的地方都照得到
    mid = st(330, 215, py_) * st(18, 60, np.abs(px_ - 12)) * hit; lit = lit * (1 - .85 * mid); keep = np.zeros_like(lit)
    for k, (cx, cy, a, b) in SEAT.items(): keep = np.maximum(keep, st(1.9, .9, np.hypot((px_ - cx) / a, (py_ - cy) / b)))
    for k, (cx, top, fw, fh, d) in FLAG.items(): keep = np.maximum(keep, st(150, 60, np.hypot(X - cx, Y - top - fh / 2)) * (np.abs(py_ - d) < 60 * d / 400))
    lit = np.maximum(lit, keep); lit = np.maximum(lit, (py_ > 300) * (py_ < 440) * (np.abs(px_ - 12) < 90)); lit = gaussian_filter(lit.astype(np.float32), 3 * K)[..., None]
    who, beam, dim = opt('--who'), 0, 1.
    if who:                                                                                  # 点了一个人：云影盖下来，只有和他有关的几处还照着太阳
        import json; R_ = pathlib.Path(__file__).resolve().parents[4]; J = json.loads((R_ / 'site/data/orgs/acahualla.json').read_text()); sec = {p['name']: p['section'] for p in J['people']}; on = {who} | {n for t in J['ties'] if who in (t['a'], t['b']) for n in (t['a'], t['b'])}; ks = {sec[n] for n in on}; dim = .46; lit = np.zeros((h, w), np.float32); beam = np.zeros((h, w), np.float32)
        soft = 1 + .5 * (fb(px_ / 40, py_ / 40, 260, 4) - .5)
        for k in ks:
            cx, cy, a, b = SEAT[k]; lit = np.maximum(lit, st(1.75, .95, np.hypot((px_ - cx) / a, (py_ - cy) / b) * soft) * (np.abs(py_ - cy) < b * 3)); cx, top, fw, fh, d = FLAG[k]; lit = np.maximum(lit, st(105, 40, np.hypot((X - cx) * 1.1, (Y - top - fh / 2) * .8) * soft) * (py_ > d * .9) * (py_ < d * 1.25))
        if 'durin' in ks: lit = np.maximum(lit, .85 * st(150, 60, np.hypot(px_ - 20, (py_ - 372) * 1.6) * soft) * (py_ < 470) * (pz_ < 4))
        lit = gaussian_filter(lit * hit, 4 * K)
        for k in ks:                                                                            # 光柱：从地上那一处顺着太阳的方向往回量
            cx, cy, a, b = SEAT[k]; s_ = np.array([-.613, .326, .719]); p0 = np.array([cx, cy, gz0(cx, cy)]); u0, v0 = px(*p0); q = p0 + s_ * cy * .55; u1, v1 = px(*q); ax = np.array([u1 - u0, v1 - v0]); L_ = np.hypot(*ax); ax /= L_; al_ = (X - u0) * ax[0] + (Y - v0) * ax[1]; ac = (X - u0) * -ax[1] + (Y - v0) * ax[0]; wd = F * a / cy * .92 * (1 - .28 * np.clip(al_ / L_, 0, 1.6)); ray = fb(ac / 13 + cx, al_ / 900, 270, 3); beam += np.exp(-np.abs(ac / wd) ** 3) * st(-26, 60, al_) * st(300, 40, al_) * (.35 + .95 * st(.35, .70, ray)) * (.20 if k != sec[who] else .42) * (1.25 if len(ks) < 3 else 1)
        lit = lit[..., None]
    im = (sun * ((.03 if who else .10) + (.97 if who else .90) * lit) + sky * (.80 + .20 * lit) * (dim + (1 - dim) * lit) + own * .8) / a_
    # 天：蓝天、云、地平线一抹亮；远山
    t = np.clip((HOR - Y) / HOR, 0, 1)[..., None]; sk = lin('#dff3f4') + (lin('#7fc4ea') - lin('#dff3f4')) * st(0, .34, t) + (lin('#1f6cc4') - lin('#7fc4ea')) * st(.26, 1.05, t)
    ci = fb((X + Y * 2.2) / 520, (Y * 3.2 - X * .5) / 130, 240, 5); sk = sk + (lin('#ffffff') - sk) * (st(.52, .80, ci) * st(0, 120, HOR - Y) * .55)[..., None]
    if opt('--sky'):
        I = Image.open(opt('--sky')).convert('RGBA'); c = np.asarray(I.resize((w, round(w * I.height / I.width)), Image.LANCZOS), np.float32)[:h] / 255; a = np.zeros((h, w, 1), np.float32); q = np.zeros((h, w, 3), np.float32); a[:len(c)] = c[..., 3:]; q[:len(c)] = c[..., :3]; L = q.mean(-1, keepdims=True); q = lin('#6f9ac2') * (1 - st(.34, 1.02, L)) + np.array([1.42, 1.38, 1.28]) * st(.34, 1.02, L); low = st(HOR - 96, HOR - 6, Y)[..., None]; q = q * (1 - .72 * low) + lin('#d6edf3') * 1.05 * .72 * low; a = a * (1 - st(HOR - 34, HOR - 6, Y)[..., None]); sk = sk * (1 - a) + q * a
    for i, (y0, amp, c, s_) in enumerate(((HOR - 9, 40, '#a9d3e6', 190), (HOR - 1, 26, '#8fc3da', 120))): r = y0 - amp * np.maximum(fb(X / s_ + i * 9, 0 * X, 250 + i, 5) - .36, 0) * 1.7; m = st(-1 / K, 1 / K, Y - r)[..., None]; sk = sk * (1 - m) + (lin(c) + (lin('#cfeaf0') - lin(c)) * st(HOR - 30, HOR + 14, Y)[..., None]) * m
    # 远处的雾；水面上一层薄的贴地气
    f = (1 - np.exp(-np.maximum(dist - 300, 0) / 4300)) * hit; f = np.minimum(f, .88)[..., None]; im = im * (1 - f) + lin('#a3d6ea') * (np.array([.24, .32, .38], np.float32) if who else 1) * f
    # 峡谷里的水雾：底下蓝灰，迎着光的地方发白，一团团往上翻；瀑布两边溅起来的薄雾漫到树上
    n = fb(X / 150, Y / 105, 200, 5) * .55 + fb(X / 52, Y / 44, 206, 4) * .45; z = np.where(hit & (py_ < 450), pz_, 60); m = st(6, -104, z + (n - .5) * 120) * (z < 40); puff = np.exp(-((X - 770) / 250) ** 2 - ((Y - 900) / 150) ** 2) * st(.30, .62, n + .1); m = gaussian_filter(np.maximum(m, puff * .9).astype(np.float32), 6 * K)[..., None]; up = st(.36, .66, n)[..., None]; mist = lin('#7fb4cc') * (1 - up) + lin('#eef8fa') * 1.15 * up; im = im * (1 - .90 * m) + mist * (np.array([.30, .38, .44], np.float32) if who else .9) * .90 * m
    veil = np.exp(-((X - 790) / 260) ** 2 - ((Y - 585) / 60) ** 2) * st(.42, .70, fb(X / 90, Y / 60, 215, 4)) * .42 * hit; veil = gaussian_filter(veil.astype(np.float32), 8 * K)[..., None]; im = im * (1 - veil) + lin('#f4fbfb') * (.55 if who else 1.1) * veil
    im = im * al + (sk * (np.array([.105, .155, .205], np.float32) + .15 * st(.75, 1.45, sk.mean(-1, keepdims=True))) if who else sk) * (1 - al)
    # 彩虹：挂在右边那道瀑布的雾里
    R = np.hypot(X - 860, (Y - 860) * 1.0); b = np.clip((R - 172) / 26, 0, 1); hue = np.stack([st(.35, 1., b) + .35 * st(.18, 0., b), np.exp(-((b - .5) / .26) ** 2), st(.62, .05, b)], -1); ring = np.exp(-((R - 185) / 9.5) ** 2) * st(860, 780, Y) * st(640, 720, Y) * st(1010, 960, X); im = im + hue * (ring * (.05 if who else .20) * lit[..., 0])[..., None]
    # 太阳在左上，光往画面里漫
    g = np.exp(-(((X + 60) / 900) ** 2 + ((Y + 40) / 560) ** 2))[..., None] * .16 * dim ** 2; im = im + lin('#fff2cf') * g
    if who: im = im + lin('#ffeec2') * np.minimum(beam, .62)[..., None] * .52
    v = 1 - .20 * st(.55, 1.15, np.hypot((X / W - .5) * 1.25, (Y / H - .46) * 1.1) * 1.5)[..., None]; im = tone(im * v); im = im + (np.random.default_rng(1).random(im.shape[:2])[..., None] - .5) / 255
    Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(A[1], quality=93); print('好了', A[1])

"""大殿：渲染结果加上空气（天窗落下的光、后墙前的暖雾、暗角），再一笔一笔画过，去掉渲染味。
用法：art/r.sh art/orgs/council/hall_paint.py 横|竖 [--raw 不上笔触] [--out 文件]      产物 out/orgs/council/hall_<横|竖>.png"""
import pathlib, sys, importlib.util
import cv2, numpy as np
from PIL import Image
from scipy import ndimage as N
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT / 'art')); import brush
spec = importlib.util.spec_from_file_location('plan', ROOT / 'docs/次级势力/三族议会/线框/src/大殿.py'); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
which = sys.argv[1]; C = P.CAMS[which]; D = np.load(ROOT / f'out/orgs/council/hall_{which}.npz'); names = {v.split(':')[1]: int(v.split(':')[0]) for v in D['names']}
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s); mix = lambda a, b, t: a + (b - a) * (t[..., None] if np.ndim(t) == a.ndim - 1 else t)
ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055); lum = lambda a: a @ np.array([.2126, .7152, .0722], np.float32)
c = np.maximum(D['colour'], 0); z = np.minimum(D['depth'], 14.); pos = D['position']; idx = np.round(D['index']).astype(int); h, w = z.shape; l, t, r, b = C['pad']; k = w / (C['stage'][0] + l + r)      # k：一个舞台像素是几个图像素
X, Y = np.meshgrid((np.arange(w) + .5) / k - l, (np.arange(h) + .5) / k - t); cx = C['stage'][0] / 2; px = lambda x, d: cx + C['F'] * x / d; py = lambda zz, d: C['Y0'] + C['F'] * (C['eye'] - zz) / d
is_ = lambda *n: np.isin(idx, [names[i] for i in n]); jali = is_('jali_x', 'jali_y', 'jali_z', 'g_back', 'g_side', 'g_top')
T = c * 1.55; T = T * (1 + T / 14) / (1 + T * .72); T = srgb(T).astype(np.float32)
# 天窗的光落到长毯两边的石地上：两块冷白的亮，被水迹和刷痕打碎（现场图最显眼的地面）
wx, wy = pos[..., 0], pos[..., 1]; onfloor = is_('floor') & (np.abs(pos[..., 2]) < .02); nz = np.random.default_rng(5).normal(size=(96, 160)); nz2 = np.random.default_rng(6).normal(size=(300, 420)); samp = lambda a, u, v, q: N.map_coordinates(N.gaussian_filter(a, q), [np.mod(v, a.shape[0] - 1), np.mod(u, a.shape[1] - 1)], order=1); st = lambda a: a / .28
cloud = samp(nz, (wx + 9 + wy * .25) * 7, wy * 9 + 20, 1.1) / .26 * .8 + samp(nz2, (wx + 9 + wy * .4) * 34, wy * 26 + 40, .9) / .31 * 1.0; patch = ramp(np.abs(wx), .66, .74) * (1 - ramp(np.abs(wx), 1.45, 1.95)) * ramp(wy, 1.9, 2.9) * (1 - ramp(wy, 4.15, 4.35)); patch2 = ramp(np.abs(wx), 1.5, 1.7) * (1 - ramp(np.abs(wx), 2.3, 2.8)) * ramp(wy, 4.6, 5.6) * (1 - ramp(wy, 7.4, 8.4)) * .7
lit = np.where(onfloor, (patch + patch2) * (.16 + .84 * ramp(cloud, -.35, .85)) * np.clip(.62 + .16 * cloud, .3, 1.), 0); T = 1 - (1 - np.clip(T, 0, 1)) * (1 - np.clip(G(lit, .6 * k) * .33, 0, .8)[..., None] * hexc('#c9d2d0'))
dap = np.where(is_('rug', 'tile'), samp(nz2, (wx + 9) * 16, wy * 9, 1.2) / .24, 0); T = T * np.clip(.86 + .075 * G(dap, 2 * k), .6, 1.5)[..., None]
# 人和名字都站在高座前这一片地上：把它压暗，字才读得清
T = T * (1 - .50 * (onfloor * ramp(wy, 6.5, 7.4) * (1 - ramp(wy, 10.3, 11.2)))[..., None])
# 空气：越远越暖越亮，贴着后墙最浓；正中比两边浓
far = ramp(z, 5.5, 12.2); mid = np.exp(-((X - cx) / (430 * C['F'] / 1068)) ** 2); warm = np.exp(-((Y - py(1.6, 11.8)) / 190) ** 2); air = far * (.12 + .46 * mid * (.35 + .65 * warm)) * np.where(is_('throne', 'cloth'), .55, 1); T = mix(T, hexc('#c0a084') * (.52 + .45 * warm[..., None] * mid[..., None]), np.clip(air, 0, .8))
T += (G((jali & (z > 10)) * lum(T), 22 * k) * .34 * (.4 + .6 * mid))[..., None] * hexc('#ffd9ad')                                    # 亮窗晕开
# 天窗落下的光：一道道竖的光带，从天窗的边往下、略往外散
top, floor = py(P.CEIL, 9.2), py(0, RUG := C['rug']); v = np.clip((Y - top) / (floor + 40 - top), 0, 1.25); half = (215 + 120 * v) * C['F'] / 1068; u = (X - cx) / half; rng = np.random.default_rng(11); n = 220; line = N.gaussian_filter1d(rng.normal(size=n), 1.6); line2 = N.gaussian_filter1d(rng.normal(size=n), 7); line = line / line.std() * .5 + line2 / line2.std() * .5
ray = np.interp((u * .5 + .5) * (n - 1), np.arange(n), line); ray = np.clip(.55 + .33 * ray, 0, 1.4); beam = ramp(1.02 - np.abs(u), 0, .22) * ray * (1 - ramp(v, .55, 1.12)) * ramp(Y, top - 260, top + 30) * (z > 5.0); beam = G(beam, 1.6 * k)
T = 1 - (1 - np.clip(T, 0, 1)) * (1 - np.clip(beam * .24, 0, 1)[..., None] * hexc('#f4d6ac'))
# 暗角：四周沉下去，偏冷
edge = np.clip(np.hypot((X - cx) / (900 if which == '横' else 560), (Y - py(0, RUG) + 20) / (760 if which == '横' else 1000)), 0, 1.6); dark = ramp(edge, .34, 1.02); T = T * (1 - .80 * dark[..., None]); T = mix(T, lum(T)[..., None] * np.array([.80, 1.03, 1.09], np.float32), dark * .62); T = np.clip(T, 0, 1).astype(np.float32)
T = np.clip(T, 0, 1); hot = np.exp(-((X - cx) / (430 * C['F'] / 1068)) ** 2 - ((Y - py(.9, 11)) / 170) ** 2); T = 1 - (1 - T) * (1 - .13 * hot[..., None] * hexc('#ffc98c')); g0 = lum(T)[..., None]; T = np.clip(T * (.80 + .36 * ramp(g0, .05, .60)), 0, 1).astype(np.float32)      # 正中再暖一点，明暗拉开
raw = T.copy()
if '--raw' not in sys.argv:
    nn = D['normal']; up = np.abs(nn[..., 2]) > .7; side = np.abs(nn[..., 0]) > .7; vx, vy = X - cx, Y - C['Y0']; ang = np.where(up, np.arctan2(vy * .15, np.sign(vx) * np.abs(vx) + 1e-3) * .4, np.where(side, np.arctan(vy / np.where(np.abs(vx) < 1, 1, vx)), 0)).astype(np.float32); ang = np.where(is_('red', 'throne') & ~up, np.pi / 2, ang).astype(np.float32)          # 地面横着走，侧墙顺着透视，柱子竖着
    g = lum(T); j = np.zeros((h, w), bool)
    for ax in (0, 1): j |= np.abs(np.gradient(z, axis=ax)) / np.maximum(z, 1) > .012; j |= np.abs(np.gradient(idx.astype(float), axis=ax)) > 0
    j &= ~jali; lab, _ = N.label(~j); size = np.bincount(lab.ravel()); lab[size[lab] < 30] = 0; ii = N.distance_transform_edt(lab == 0, return_distances=False, return_indices=True); seg = lab[tuple(ii)]
    e = G(np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)), 5 * k); det = np.clip(e / np.percentile(e, 82), .5, 1.6); Q, hg = brush.paint(T, ang, seg, det.astype(np.float32), sizes=[s * k for s in (34, 19, 11, 6.5, 4, 2.6)], need=(0, .020, .015, .012, .011, .010), jitter=.8); Q = brush.relief(Q, hg, .035, k)
    keep = np.clip(.46 + G(jali * 1., 1.2 * k) * .55 + G(is_('throne') * 1., 1.5 * k) * .25 + G(is_('tile', 'rug') * 1., 2 * k) * .2 + G((side & (np.abs(vx) > 250)) * 1., 2 * k) * .30, 0, .9); T = mix(Q, raw, keep)
T = T + (G(np.random.default_rng(1).normal(size=(h, w)).astype(np.float32), .6 * max(k, .6)) * .010)[..., None]
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else str(ROOT / f'out/orgs/council/hall_{which}.png'); Image.fromarray((np.clip(T, 0, 1) * 255 + .5).astype(np.uint8)).save(out); print(out, w, h)

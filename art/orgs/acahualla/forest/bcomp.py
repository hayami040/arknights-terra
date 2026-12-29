"""档案画面的合成：林子里的湿气、左上漏下来的光、右边压暗给名单留底。用法：comp.sh 换成 bcomp.sh：bcomp.sh 渲.exr 输出.png"""
import sys, pathlib, numpy as np; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from comp import load, rgb, lin, tone, fb, st; from PIL import Image; from scipy.ndimage import gaussian_filter
P = load(sys.argv[1]); C = P['Combined']; al = C['A'][..., None]; im = rgb(C); h, w = im.shape[:2]; K = w / 1440; X, Y = np.meshgrid((np.arange(w) + .5) / K, (np.arange(h) + .5) / K); mk = next(k for k in P if 'Mist' in k); m = list(P[mk].values())[0][..., None]; ik = next(k for k in P if 'Index' in k); idx = gaussian_filter((list(P[ik].values())[0] > .5).astype(np.float32), .6)[..., None]
glow = np.exp(-(((X - 520) / 430) ** 2 + ((Y - 250) / 330) ** 2))[..., None]; far = lin('#d9efcf') * (.10 + 1.25 * glow) + lin('#2f5a4a') * .30
sky = far * 1.15; im = im * al + sky * (1 - al); d = np.clip(m, 0, 1); f = 1 - np.exp(-3.0 * d ** 1.1); im = im * (1 - f) + far * f
dark = 1 - .80 * st(500, 800, X + .22 * (Y - 450))[..., None] * (1 - idx); im = im * dark; im = im * (1 - .35 * st(620, 900, Y)[..., None] * (1 - idx))
s = np.array([.60, .80]); ac = (X - 120) * s[1] - Y * s[0]; ray = fb(ac / 62, 0 * ac + 3, 400, 3); shaft = st(.44, .70, ray) * np.exp(-(((ac - 210) / 420) ** 2)) * st(820, 0, Y) * .13; im = im + lin('#fff0c0') * (shaft * (1 - .72 * idx[..., 0]))[..., None]
b = gaussian_filter(np.maximum(im - .75, 0), (14 * K, 14 * K, 0)); im = im + b * .55; im = tone(im * .94); L = im.mean(-1, keepdims=True); im = im + idx * ((L + (im - L) * .90) * np.array([1.03, .985, 1.02], np.float32) - im); im = im + (np.random.default_rng(2).random(im.shape[:2])[..., None] - .5) / 200
Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(sys.argv[2]); print('好了', sys.argv[2])

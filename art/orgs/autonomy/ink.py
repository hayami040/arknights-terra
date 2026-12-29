"""楼影上墨：照 2:44.5 底下那条城，深墨、干刷痕、脚下沉成一片黑。用法：art/r.sh art/orgs/autonomy/ink.py    产物 site/orgs/autonomy/img/skyline.webp（透明底）"""
import pathlib, cv2, numpy as np
from PIL import Image
from scipy import ndimage as N
ROOT = pathlib.Path(__file__).resolve().parents[3]; I = np.asarray(Image.open(ROOT / 'out/orgs/autonomy/skyline.png').convert('RGBA')).astype(np.float32) / 255; h, w = I.shape[:2]; k = w / 2200; rng = np.random.default_rng(9)
g = lambda s: (lambda q: q / q.std())(N.gaussian_filter(rng.normal(size=(h, w)), s)); yy, xx = np.mgrid[0:h, 0:w] / k; v = yy / 200
a = I[..., 3]; l = I[..., :3].mean(-1) / np.maximum(a, .02); l = np.clip(l, 0, 1); ink = np.clip((l - .16) * 1.05, 0, 1)
dry = N.gaussian_filter(rng.normal(size=(h, w)), (14 * k, .8 * k)); dry /= dry.std(); side = N.gaussian_filter(rng.normal(size=(h, w)), (.8 * k, 12 * k)); side /= side.std(); wash = g(40 * k)
t = ink * .62 + dry * .035 + side * .025 + wash * .05; t = t * (1 - np.clip((v - .55) / .45, 0, 1) ** 1.4 * .85); C = np.array([.150, .165, .168]) + np.clip(t, 0, 1)[..., None] * np.array([.42, .43, .42])
teal = np.clip(wash * .5 - .15, 0, .5) * (1 - v); C = C * (1 - teal[..., None] * .5) + np.array([.20, .34, .35]) * teal[..., None] * .5                                             # 官方有几栋罩着青
hole = np.clip((g(1.1 * k) * .6 + dry * .55 - 1.95) * 1.6, 0, .55) * (1 - np.clip((v - .5) / .4, 0, 1)); a = a * (1 - hole) * (.94 + .06 * np.clip(v * 2, 0, 1)); a = np.maximum(a, np.clip((v - .90) / .06, 0, 1))
o = Image.fromarray((np.clip(np.dstack([C, a]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); f = ROOT / 'site/orgs/autonomy/img/skyline.webp'; o.save(f, quality=84, method=6); p = Image.new('RGBA', o.size, '#d2cabe'); p.alpha_composite(o); p.convert('RGB').save(ROOT / 'out/orgs/autonomy/skyline_看.png'); print(f.stat().st_size // 1024, 'KB', o.size)

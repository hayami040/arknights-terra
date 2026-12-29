"""把 street.py 渲的几遍合成一张图：调色、灯晕、远处的潮气。不做仿笔触。
用法：art/r.sh art/orgs/lungmen/night/look.py wide [--crop]      产物 out/orgs/lungmen/night/look_<…>.png；加 --web 另出网页那几张（写进 night/web/，不进 site/）"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; IN = ROOT / 'out/orgs/lungmen/night'; which = sys.argv[1]; tail = '_crop' if '--crop' in sys.argv else ''
L = json.loads((HERE.parent / 'layout.json').read_text())[which]; hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
B = np.load(IN / f'{which}_base{tail}.npz'); a = np.maximum(B['rgb'].astype(np.float32), 0); z = np.minimum(B['depth'], 700.); h, w = z.shape; k = (w / L['size'][0]) if not tail else float(sys.argv[sys.argv.index('--k') + 1]) if '--k' in sys.argv else 1.
G = lambda q, s: cv2.GaussianBlur(q.astype(np.float32), (0, 0), max(s * k, .3)); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055).astype(np.float32); lum = lambda q: q @ np.array([.2126, .7152, .0722], np.float32)
sky = z > 600; far = np.where(sky, 1, 1 - np.exp(-np.clip(z - 30, 0, 500) / 120)); V, U = np.mgrid[:h, :w].astype(np.float32); U, V = (U + .5) / w, (V + .5) / h; vy = L['vp'][1] / L['size'][1]
EXP = 1.5
def film(x):                                                    # 暗部压住，亮部慢慢收，饱和的灯色不发白
    x = x * EXP; m = x.max(-1, keepdims=True); y = m * (1 + m / 9) / (1 + m); q = x / np.maximum(m, 1e-5); keep = np.clip((m - 1.2) / 10, 0, .55); return y * (q * (1 - keep) + keep)
def bloom(x): hi = np.clip(x - .55, 0, 6); return x + G(hi, 2.2) * .16 + G(hi, 9) * .10 + G(hi, 34) * .055
def grade(x, fog):
    x = bloom(x); x = x * (1 - far * .42)[..., None] + fog; y = srgb(film(x)); g = lum(y)[..., None]; y = g + (y - g) * 1.10; return np.clip(y, 0, 1)
mist = (hx('#1a2140') ** 2.2)[None, None] * (far * .30 * np.exp(-((V - vy) / .34) ** 2) + far * .10)[..., None]; b = grade(a, mist)
s_ = (hx('#070a16') * (1 - np.clip(1.25 - V / vy, 0, 1))[..., None] + hx('#1b1f3a') * np.clip(V / vy, 0, 1)[..., None] ** 2 * .8); b = np.where(sky[..., None], np.maximum(s_, G(b, 6) * .8), b)
if not tail: e = np.clip(np.hypot((U - .5) / .70, (V - .5) / .78) - .52, 0, 1); b *= (1 - .34 * e)[..., None]
b = np.clip(b + np.random.default_rng(3).normal(0, .006, (h, w, 1)).astype(np.float32), 0, 1); look = b.copy(); web = '--web' in sys.argv; WEB = IN / 'web'; WEB.mkdir(exist_ok=True); BOX = {}
im8 = lambda q: Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8))
if web: im8(b).save(WEB / f'street-{which}.webp', quality=90, method=6)
for n, p in dict(gov=1., lgd=1., pl=1., lee=1.).items():
    f = IN / f'{which}_{n}{tail}.npz'
    if not f.exists(): continue
    q = np.maximum(np.load(f)['rgb'].astype(np.float32), 0) * p
    if q.shape != a.shape: print('大小不同，跳过', n); continue
    lit = np.clip(srgb(film(bloom(a * .85 + q) * (1 - far * .30)[..., None])) - srgb(film(bloom(a * .85) * (1 - far * .30)[..., None])), 0, 1); al = np.clip(lit.max(-1) * 1.15 - .006, 0, 1); c = np.clip(lit / np.maximum(al, .02)[..., None], 0, 1); look = look * (1 - al[..., None]) + np.clip(c, 0, 1) * al[..., None] + 0
    if web:
        ys, xs = np.where(cv2.blur(al, (15, 15)) > .012); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; Image.fromarray((np.dstack([c, al])[y0:y1, x0:x1] * 255 + .5).astype(np.uint8)).save(WEB / f'glow-{which}-{n}.webp', quality=80, alpha_quality=86, method=6); BOX[n] = [round(float(v) / k, 2) for v in (x0, y0, x1 - x0, y1 - y0)]
if web: J = WEB / 'glows.json'; A = json.loads(J.read_text()) if J.exists() else {}; A[which] = BOX; J.write_text(json.dumps(A))
im8(look).save(IN / f'look_{which}{tail}.png'); t = lum(np.where(b <= .04045, b / 12.92, ((b + .055) / 1.055) ** 2.4)); print('底图平均明度', round(float((116 * np.cbrt(np.maximum(t, .0089)) - 16).mean()), 1), b.shape)

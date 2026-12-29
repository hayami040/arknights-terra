"""把广场底图和石座转成网页图：art/r.sh art/orgs/twintowers/web.py wide tall plinth        放进 site/orgs/twintowers/img/"""
import json, os, pathlib, sys
import numpy as np
from PIL import Image
from scipy import ndimage as N
ROOT = pathlib.Path(__file__).resolve().parents[3]; OUT = ROOT / 'out/orgs/twintowers'; IMG = pathlib.Path(os.environ.get('TO') or ROOT / 'site/orgs/twintowers/img'); IMG.mkdir(parents=True, exist_ok=True)
CAM = json.loads((ROOT / 'site/orgs/twintowers/camera.json').read_text())
for name in sys.argv[1:]:
    if name != 'plinth':
        for light in ('day', 'dusk'): Image.open(OUT / f'{name}_{light}.png').save(IMG / f'{name}-{light}.webp', quality=82, method=6)
        continue
    # 石座两种图：plinth-* 是没有槽的整座，两头各留 52 个设计稿像素（石座边加影子），中间拉长；plinth-slot-* 是顶面中间开了槽的那一小块，盖在它上面，不拉长。两种上下对齐，同一个高度
    D = np.load(OUT / 'plaza_plinth.npz'); k = float(D['zoom']); ids = {v.split(':')[1]: int(v.split(':')[0]) for v in D['names']}; C = CAM['plinth']; cx, w, base = C['base'][0] / 2, C['wide'], 60
    lum = lambda a: (a @ np.array([.2126, .7152, .0722]))[..., None]; srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055); tone = lambda x, e: srgb(np.clip(x * e * (1 + x * e / 6) / (1 + x * e), 0, 1)); G = lambda a, s: N.gaussian_filter(a, (s, s, 0) if a.ndim == 3 else s)
    def grade(c, sat, gain): g = lum(c); return (g + (c - g) * sat) * gain
    soft = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    def stone(tag, light):
        """这一遍里石座的颜色和它自己的透明度。顶面提亮一点，和正面分得开；刻字的正面颗粒收一点；槽里晒进来的那一小块太阳压掉，不然像缺了一角；槽的前沿磨亮一道"""
        sun, rim, sky = (np.maximum(D[f'{tag}g_{n}'], 0) for n in ('sun', 'rim', 'sky')); al = np.clip(D[tag + 'alpha'], 0, 1); solid = (np.round(D[tag + 'index']) != ids['pave']) & (al > .01)
        if tag: X, Y = np.meshgrid((np.arange(al.shape[1]) + .5) / k - cx, (np.arange(al.shape[0]) + .5) / k); sun, rim = (a * (1 - .96 * ((np.abs(X) < 21.2) & (Y < 60 - 24 - 6.1) & (Y > 60 - 24 - 11.4)))[..., None] for a in (sun, rim))
        c = grade(tone(sun * .80 + rim * .28 + sky * 1.05, 1.5), *DAY) if light == 'day' else grade(tone(sky * np.array([.74, .66, .90]) + rim * .035 * np.array([1., .7, .95]), 1.75), *DUSK)
        X, Y = ((np.arange(c.shape[1]) + .5) / k - cx)[None], ((np.arange(c.shape[0]) + .5) / k)[:, None]; up = D[tag + 'normal'][..., 2]; c = c * (1 + (.13 if light == 'day' else -.02) * soft(up, .5, .9))[..., None]
        m = G(np.where(solid[..., None], c, 0), 1.6 * k) / np.maximum(G(solid.astype(float), 1.6 * k), .02)[..., None]; c = c + (m - c) * (.45 * soft(Y, 60 - 20, 60 - 18.5) * soft(-Y, -58, -56.5) * np.ones_like(X))[..., None]
        if tag: lip = 60 - 24 - 6.1; c = c * (1 + .34 * np.exp(-((Y - lip - .55) / .55) ** 2) * soft(21.5 - np.abs(X), 0, 1.5))[..., None]
        return c, al, solid
    DAY, DUSK = (.68, 1.05), (.58, 1.74); top, low, half = base - 24 - 26, base + 22, w / 2 + 40; box = np.s_[round(top * k):round(low * k), round((cx - half) * k):round((cx + half) * k)]
    def write(name, c, a, box, fade=None):
        im = Image.fromarray((np.clip(np.concatenate([c, a[..., None]], -1), 0, 1)[box] * 255 + .5).astype(np.uint8)); im = im.resize((round(im.width * FINE / k), round(im.height * FINE / k)), Image.LANCZOS); q = np.asarray(im).copy(); xx, yy = (np.arange(q.shape[1]) + .5) / FINE, (np.arange(q.shape[0]) + .5) / FINE
        if fade: q[..., 3] = q[..., 3] * np.clip(np.minimum(xx, xx[-1] - xx) / fade[0], 0, 1)[None] * np.clip((yy[-1] - yy) / fade[1], 0, 1)[:, None]
        im = Image.fromarray(q); im.save(IMG / f'{name}.webp', quality=92, method=6); print(name, im.size)
    FINE = 4; shade = np.array([.10, .066, .094])
    for light in ('day', 'dusk'):
        c, al, solid = stone('', light); edge = G(solid.astype(float), .5 * k / 4); fill = G(np.where(solid[..., None], c, 0), 3) / np.maximum(G(solid.astype(float), 3), .02)[..., None]; c = np.where(solid[..., None], c, fill)
        ground = lambda n: G(np.where(solid, 1., np.clip(D['c_a_' + n], 0, 1)), .9 * k); cast = 1 - (1 - ground('sun') * (.74 if light == 'day' else .62)) * (1 - ground('rim') * .40); a = edge + cast * (1 - edge); write(f'plinth-{light}', (c * edge[..., None] + shade * (cast * (1 - edge))[..., None]) / np.maximum(a, 1e-3)[..., None], a, box, (14, 9))
        # 槽那一块：两边和前沿往外淡，接到整座的石头上
        c, al, solid = stone('s_', light); X, Y = (np.arange(c.shape[1]) + .5) / k - cx, (np.arange(c.shape[0]) + .5) / k; m = soft(29 - np.abs(X), 0, 6)[None] * soft(base - 24 + 1.2 - Y, 0, 3.)[:, None]; write(f'plinth-slot-{light}', np.where(solid[..., None], c, 0), solid * m, np.s_[box[0], round((cx - 30) * k):round((cx + 30) * k)])
print({p.name: f'{p.stat().st_size / 1e3:.0f}k' for p in sorted(IMG.glob('*.webp')) if not p.name.startswith('push')})

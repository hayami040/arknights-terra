"""莱茵界面的材质：黑牌五张（揉皱的黑膜加布纹）、米牌（细布纹）、纸底的颗粒。都是自己渲、自己算的，没有用官方图的像素。
黑膜先用 Blender 出：art/orgs/rhine/film.py，种子 4、19、7、23、2，放在 out/orgs/rhine/film_<种子>.png。
用法：art/r.sh tools/site/orgs/rhine_textures.py        产物在 site/orgs/rhine/img/"""
import pathlib

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, map_coordinates

PROJECT = pathlib.Path(__file__).resolve().parents[3]
OUT = PROJECT / 'site/orgs/rhine/img'
rng = np.random.default_rng(23)


def clouds(h, w, size, octaves=4):
    out, amp = np.zeros((h, w)), 1.
    for i in range(octaves):
        s = size / 2 ** i
        n = rng.normal(size=(int(h / s) + 3, int(w / s) + 3))
        yy, xx = np.mgrid[0:h, 0:w]
        out += amp * map_coordinates(n, [yy / s + .5, xx / s + .5], order=3, mode='nearest')
        amp *= .5
    return out / out.std()


def weave(h, w, pitch, soft=.5):
    """布纹：横竖两道线交错，粗细不匀"""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    xx += clouds(h, w, 90, 2) * .5
    yy += clouds(h, w, 90, 2) * .5
    a = np.sin(xx * 2 * np.pi / pitch) * np.sin(yy * 2 * np.pi / pitch)
    grain = blur(rng.normal(size=(h, w)), soft)
    return a * .55 + grain / grain.std() * .8


def black(source, size=720):
    """片子里的黑牌：揉皱的黑膜（art/orgs/rhine/film.py 渲的），提一点反差，压一层布纹"""
    f = np.asarray(Image.open(source).convert('L').resize((size, size), Image.LANCZOS), float)
    f = np.clip((f - 11) / 78, 0, 1) ** .82
    cloth = weave(size, size, 2.6)[..., None]
    return np.array([4., 7., 7.]) + f[..., None] * np.array([98., 97., 92.]) * (1 + .17 * cloth) + cloth * np.array([2.2, 2.5, 2.5])


def linen(h=1000, w=1000, tone=(212, 210, 192), depth=5.2):
    """书里的米牌：灰绿的细布纹"""
    cloth = weave(h, w, 4.4, .7)
    drift = clouds(h, w, 240, 2)
    return np.array(tone, float) + (cloth * depth + drift * 1.4)[..., None] * np.array([1., 1., .96])


def paper(h=320, w=320):
    """纸底的颗粒：只存深浅，叠在纯色上用。四边能接上"""
    g = lambda s: (lambda n: n / n.std())(blur(rng.normal(size=(h, w)), s, mode='wrap'))  # noqa: E731
    fibre = blur(rng.normal(size=(h, w)), (0.6, 3.5), mode='wrap') + blur(rng.normal(size=(h, w)), (3.5, .6), mode='wrap')
    v = g(.7) * .55 + fibre / fibre.std() * .45 + g(18) * .35
    return v


OUT.mkdir(parents=True, exist_ok=True)
save = lambda name, C, q: Image.fromarray(np.clip(C + .5, 0, 255).astype(np.uint8)).save(OUT / name, quality=q, method=6)  # noqa: E731
for number, seed in enumerate((4, 19, 7, 23, 2), 1):
    save(f'black-{number}.webp', black(PROJECT / f'out/orgs/rhine/film_{seed}.png'), 80)
save('linen.webp', linen(), 80)
v = paper()
a = np.clip(np.abs(v) * 6, 0, 20)
Image.fromarray(np.dstack([np.where(v > 0, 255, 96)] * 3 + [a]).astype(np.uint8), 'RGBA').save(OUT / 'grain.webp', quality=70, method=6)
for f in sorted(OUT.glob('*.webp')):
    print(f.name, f.stat().st_size // 1024, 'KB')

"""把 out/ 里渲好的图转成网页用的，写进 site/orgs/salvage/img/（海的底料由 water.py 直接写）：云、桥、吊臂、糊的那张、牌、烧亮的一层、金的料子。缺的跳过并报出来。
用法：art/r.sh art/orgs/salvage/pack.py"""
import json, math, pathlib, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / 'out'; IMG = HERE.parents[2] / 'site/orgs/salvage/img'; IMG.mkdir(parents=True, exist_ok=True); lost = []
def get(name):
    f = OUT / name
    if f.exists(): return Image.open(f)
    lost.append(name)
def put(im, name, q=86): im.save(IMG / f'{name}.webp', quality=q, method=6, alpha_quality=90); print(f'{name}.webp', im.size, round((IMG / f'{name}.webp').stat().st_size / 1024), 'KB')
def blur(im, r):
    """带透明的糊：先乘上透明度再糊，边上不发黑"""
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255; p = a[..., :3] * a[..., 3:]; al = gaussian_filter(a[..., 3], r); p = np.dstack([gaussian_filter(p[..., i], r) for i in range(3)]); return Image.fromarray((np.dstack([np.clip(p / np.maximum(al, 1e-4)[..., None], 0, 1), al]) * 255 + .5).astype(np.uint8))
def steel(im):
    """桥和臂往青里拨一点，暗处压、亮处提，在青海上才像金属"""
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255; c = a[..., :3] * np.array([.93, 1.0, 1.065]); l = c.max(-1, keepdims=True); c = c * (np.clip(l, 1e-3, 1) ** .24 * 1.10); return Image.fromarray((np.dstack([np.clip(c, 0, 1), a[..., 3]]) * 255 + .5).astype(np.uint8))
def away(a, m):
    """高的那层云让开桥和段名：桥身附近慢慢淡掉，外面照旧"""
    h, w = a.shape[:2]; W, H = (21.6, 14.4) if m == 'wide' else (13.2, 17.6); rx, ry = (5.87, 4.05) if m == 'wide' else (3.75, 5.03); x, y = np.meshgrid((np.arange(w) + .5) / w * W - W / 2, (np.arange(h) + .5) / h * H - H / 2); out = np.hypot(x / rx, y / ry) - 1; out = out * np.hypot(x, y) / np.maximum(np.hypot(x / rx, y / ry), 1e-3)          # 离桥大约多远，单位是版面上的 100 像素
    k = np.clip((out - .30) / .75, 0, 1); a[..., 3] *= k * k * (3 - 2 * k); return a
for m in ('wide', 'tall'):                                        # 桥底下那层云压暗、偏蓝，桥才站得出来；上面那层亮
    for c, n, dim in (('a', 'low', (.74, .83, .90)), ('b', 'high', (.95, .97, 1.0))):
        i = get(f'{m}_cloud_{c}.png')
        if i: a = np.asarray(i.convert('RGBA')).astype(np.float32); a[..., :3] *= np.array(dim); a = away(a, m) if n == 'high' else a; put(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), f'cloud-{n}-{m}', 84)
P = json.load(open(OUT / 'places.json')); black = get('medal_small-mark-black.png')
for m in ('wide', 'long', 'tall'):
    b, a = get(f'{m}_base.png'), get(f'{m}_arms.png')
    if not (b and a): continue
    b, a = steel(b), steel(a); put(b, f'bridge-{m}', 90); put(a, f'booms-{m}', 90)
    d = np.asarray(b.resize((b.width // 2, b.height // 2), 3)).astype(np.float32) / 255; g = d[..., :3].mean(-1, keepdims=True); d[..., :3] = (d[..., :3] * .45 + g * .55) * np.array([.27, .40, .47]) + np.array([.012, .055, .078]); put(Image.fromarray((np.clip(d, 0, 1) * 255 + .5).astype(np.uint8)), f'dusk-{m}', 84)          # 选中一个人以后的桥：沉到暗处，仍是实的，不透出水里的东西
    if black:                                                     # 打开档案以后后面那张：桥和一圈黑牌，糊好了
        w, h = b.size; k = w / (P[m]['size'][0] * 1.24); F = b.convert('RGBA').copy()
        for q in P[m]['people'].values(): s = round(q['w'] * 1.12 * k); t = black.convert('RGBA').resize((s, round(s * 1.28 / 1.12)), 3); F.alpha_composite(t, (round(w / 2 + (q['x'] - P[m]['size'][0] / 2) * k - t.width / 2), round(h / 2 + (q['y'] - P[m]['size'][1] / 2) * k - t.height / 2)))
        F = F.resize((900, round(900 * h / w)), 3); put(blur(F, 5.0), f'far-{m}', 74)
for k in ('small', 'head'):
    for i in ('mark', 'frame'):
        for t in ('black', 'gold'):
            x = get(f'medal_{k}-{i}-{t}.png')
            if x and t == 'black': a = np.asarray(x.convert('RGBA')).astype(np.float32); l = a[..., :3].max(-1) / 255; q = np.clip((l - .13) / .28, 0, 1); a[..., :3] *= (.62 + .38 * q * q * (3 - 2 * q))[..., None]; x = Image.fromarray(a.astype(np.uint8))          # 珐琅底压到官方小牌那么黑（#19191a），亮的铜边和徽记不动
            if x: put(x.convert('RGBA'), f'{k}-{i}-{t}', 90)
        x = get(f'medal_{k}-{i}-gold.png')
        if x:                                                     # 烧亮：纹路最亮，往外溢一圈光。带透明，直接盖在牌上
            a = np.asarray(x.convert('RGBA')).astype(np.float32) / 255; l = a[..., :3].mean(-1) * a[..., 3]; pad = round(x.width * .2 / 1.12 * 1.0); W, H = round(x.width * 1.4), round(x.height * 1.4); L = np.zeros((H, W), np.float32); oy, ox = (H - x.height) // 2, (W - x.width) // 2; L[oy:oy + x.height, ox:ox + x.width] = l
            d = np.abs(L - gaussian_filter(L, 5)); core = np.clip(L ** 1.5 * 1.0 + d * 5, 0, 1.4); g = core * .62 + gaussian_filter(core, 9) * .55 + gaussian_filter(core, 28) * .5; edge = np.minimum.reduce([np.linspace(0, 1, W)[None].repeat(H, 0), np.linspace(1, 0, W)[None].repeat(H, 0), np.linspace(0, 1, H)[:, None].repeat(W, 1), np.linspace(1, 0, H)[:, None].repeat(W, 1)]); g *= np.clip(edge / .12, 0, 1)
            al = np.clip(g * .78, 0, .86); put(Image.fromarray((np.dstack([np.ones_like(al), .80 + .17 * al, .42 + .42 * al, al]) * 255).astype(np.uint8)), f'{k}-{i}-hot', 84)
x = get('medal_city.png')
if x: put(x.convert('RGBA'), 'city', 92)
# 金的料子：四边接得上的一张，淡淡的深浅和横着的细磨痕
n = 1024; r = np.random.default_rng(4); fq = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)); cloud = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) / np.maximum(fq, 3) ** 1.7 * (fq < 160)).real; cloud /= cloud.std(); brush = gaussian_filter(r.normal(size=(n, n)), (.7, 34), mode='wrap'); brush /= brush.std(); grain = r.normal(size=(n, n))
v = 1 + cloud * .009 + brush * .006 + grain * .007; g = np.clip(np.array([194, 182, 150]) * v[..., None], 0, 255); put(Image.fromarray(g.astype(np.uint8)), 'gold', 88)
if lost: print('还缺：', '、'.join(sorted(set(lost))))

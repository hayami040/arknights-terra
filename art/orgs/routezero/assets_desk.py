"""把 stationery.py 打好光的木桌、信纸、相纸、信封，和 paper.py 的几种纸，收拾成网页用的图，写到 site/orgs/routezero/img/。
用法：art/r.sh art/orgs/routezero/assets_desk.py
信纸和照片大小会变，所以各拆成三层：纸（可平铺的纤维，原大小）、light（光影，跟着拉伸，盖在字和照片上面）、shadow（影子，比纸大一圈）。"""
import json, pathlib
import numpy as np
from PIL import Image, ImageFilter
HERE = pathlib.Path(__file__).resolve().parent; RAW, TEX = HERE / 'out/desk', HERE / 'out/tex2'; SITE = pathlib.Path(__import__('sys').argv[1]) if len(__import__('sys').argv) > 1 else HERE.parents[2] / 'site/orgs/routezero/img'
load = lambda n: np.load(RAW / f'{n}.npy').astype(np.float32)
srgb = lambda x: np.where(x <= .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
linear = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lum = lambda a: a @ np.array([.2126, .7152, .0722], np.float32)
numbers = {}


def web(a, name, quality=84, width=None, **more):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)) if isinstance(a, np.ndarray) else a
    if width and im.width > width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    p = SITE / f'{name}.webp'; im.save(p, quality=quality, method=4, **more); print(p.name, im.size, im.mode, p.stat().st_size // 1024, 'KB')


def shade_of(name, soft=1.):
    """影子有多深，0～1"""
    r = np.clip(load(f'{name}_with')[..., :3] / np.maximum(load(f'{name}_bare')[..., :3], 1e-5), 0, 1); a = 1 - lum(r); return np.clip((a - .012) / .988, 0, 1) * soft


def desk():
    """曝光照着原来那张桌面的平均色定：推进图的最后一屏就是化到这个颜色上的"""
    a = load('desk')[..., :3]; want = linear(hexc('#c49e70')); mean = a.mean((0, 1)); gain = want / mean; even = lum(want[None])[0] / lum(mean[None])[0]; gain = even * (gain / even) ** .75; b = srgb(a * gain); print('桌面平均', np.round(b.mean((0, 1)) * 255), '曝光', np.round(gain, 3)); im = Image.fromarray((np.clip(b, 0, 1) * 255 + .5).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.1, 85, 0)); im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(14)), .17); web(im, 'desk', 91)          # 压得太狠，细纤维先没；锐化补回来一点；整体对比再收一收，不抢照片


def crease(k, colour, folds, seed=5):
    """折线：纤维断开，发白的一道细线，断断续续；下面紧挨着一丝暗"""
    h, w = k.shape; y = np.arange(h, dtype=np.float32)[:, None]; r = np.random.default_rng(seed); wave = lambda cell, amp: np.interp(np.arange(w), np.arange(0, w + cell, cell), r.normal(size=w // cell + 2)[:len(np.arange(0, w + cell, cell))]) * amp; u = w / 2240
    for f in folds:
        at = f * h + wave(round(260 * u), 1.0 * u) + wave(round(30 * u), .35 * u); much = np.clip(.55 + wave(round(70 * u), .22) + wave(max(2, round(5 * u)), .22), .05, 1); white = np.exp(-((y - at) / (1.15 * u)) ** 2) * much * .72 + np.exp(-((y - at) / (4.5 * u)) ** 2) * .10; dark = np.exp(-((y - at - 2.6 * u) / (1.5 * u)) ** 2) * much * .17
        for a, c in ((dark, hexc('#4a3a2a')), (white, hexc('#fffdf8'))): out = a + k * (1 - a); colour = (colour * (k * (1 - a))[..., None] + c * a[..., None]) / np.maximum(out, 1e-3)[..., None]; k = out
    return k, colour


def flat(name, wide, tall, dx, dy, paper, top=90, width=2240, veil=None, folds=()):
    """平放的一张纸：light 是一层盖在上面的颜色，效果等于正片叠底，但不用混合模式"""
    a = load(name); h, w, _ = a.shape; x0, x1 = (.5 + (-.5 - dx) / wide) * w, (.5 + (.5 - dx) / wide) * w; y0, y1 = (.5 + (-.5 + dy) / tall) * h, (.5 + (.5 + dy) / tall) * h; box = tuple(round(v) for v in (x0, y0, x1, y1)); cover = a[..., 3]; body = a[box[1]:box[3], box[0]:box[2]]; c = body[..., 3]; rgb = body[..., :3] / np.maximum(c[..., None], 1e-4); level = np.percentile(lum(rgb[c > .99]), top); tint = np.median(rgb[c > .99], 0); tint = tint / lum(tint[None])[0]; f = np.clip(srgb(np.clip(rgb / level / (tint ** .55), 0, 1)), 0, 1)      # 光的暖色只留一小半，纸才是白的
    k = 1 - f.min(-1); p = hexc(paper); colour = p * (f - (1 - k)[..., None]) / np.maximum(k, 1e-3)[..., None]; k = k * c; print(name, '纸面最暗', round(float(np.percentile(f.min(-1)[c > .99], 2)), 3), '中间', round(float(np.median(f.min(-1)[c > .99])), 3))
    if folds: k, colour = crease(k, colour, folds)
    if veil is not None: g = veil(body.shape[1], body.shape[0], lum(rgb) / level) * c; out = k + g * (1 - k); colour = (colour * (k * (1 - g))[..., None] + g[..., None]) / np.maximum(out, 1e-3)[..., None]; k = out
    web(np.dstack([np.clip(colour, 0, 1), k]), f'{name}-light', 84, width)
    if folds: web(np.dstack([np.ones_like(body[..., :3]), c]), f'{name}-shape', 60, width)          # 信纸的边不是直的，照片的边是裁出来的，不用
    s = shade_of(name); inner = np.clip(cover, 0, 1); s = s * (1 - step(.4, 1., inner)); web(np.dstack([np.broadcast_to(hexc('#1c1209'), (h, w, 3)), s]), f'{name}-shadow', 80, 1200)
    numbers[name] = {'上': round(100 * box[1] / (box[3] - box[1]), 2), '右': round(100 * (w - box[2]) / (box[2] - box[0]), 2), '下': round(100 * (h - box[3]) / (box[3] - box[1]), 2), '左': round(100 * box[0] / (box[2] - box[0]), 2)}


def gloss(w, h, light):
    """相纸面上那层半亮的膜：窗那边泛一点白，右下没有"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = x / w * .62 + y / h * .78; return .15 * (1 - step(.0, .62, d)) + .035 * np.exp(-((d - .86) / .09) ** 2)


def thing(name, old, gain):
    """信封：去底，影子一起。裁的框照旧图，身子在图里的位置和大小不变，再往外放一圈装影子"""
    a = load(name); c = np.clip(a[..., 3], 0, 1); body = srgb(np.clip(a[..., :3] / np.maximum(c[..., None], 1e-4) * gain * np.array([1, 1, 1.02]), 0, 1)); s = shade_of(name) * (1 - c); k = c + s; rgb = (body * c[..., None] + hexc('#1c1209') * s[..., None]) / np.maximum(k, 1e-3)[..., None]
    o = np.asarray(Image.open(old).convert('RGBA')).astype(np.float32) / 255; ys, xs = np.where((o[..., 3] > .985) & (o[..., :3].max(-1) > .16)); u0, u1, v0, v1 = np.percentile(xs, .3), np.percentile(xs, 99.7), np.percentile(ys, .3), np.percentile(ys, 99.7); Y, X = np.where(c > .9); U0, U1, V0, V1 = np.percentile(X, .3), np.percentile(X, 99.7), np.percentile(Y, .3), np.percentile(Y, 99.7); q = ((U1 - U0) / (u1 - u0) + (V1 - V0) / (v1 - v0)) / 2; ox, oy = (U0 + U1) / 2 - (u0 + u1) / 2 * q, (V0 + V1) / 2 - (v0 + v1) / 2 * q; ow, oh = o.shape[1] * q, o.shape[0] * q
    box = [max(0, ox - ow * .03), max(0, oy - oh * .03), min(a.shape[1], ox + ow * 1.09), min(a.shape[0], oy + oh * 1.09)]; r = [round(v) for v in box]; numbers[name] = {'原来的框在新图里': [round((ox - r[0]) / (r[2] - r[0]), 4), round((oy - r[1]) / (r[3] - r[1]), 4), round(ow / (r[2] - r[0]), 4), round(oh / (r[3] - r[1]), 4)]}
    web(np.dstack([rgb, k])[r[1]:r[3], r[0]:r[2]], f'envelope-{name}', 86, 1000 if name == 'bundle' else 1600); numbers[name]['大小'] = Image.open(SITE / f'envelope-{name}.webp').size


desk()
flat('sheet', 1.16, 1.20, .02, -.025, '#fcf9f2', folds=(.337, .668))
flat('print', 1.20, 1.26, .025, -.035, '#faf8f3', width=1280, veil=gloss)
OLD = HERE.parents[2] / 'site/versions/v11-零号公路质感之前/orgs/routezero/img'
thing('bundle', OLD / 'envelope-bundle.webp', .80); thing('open', OLD / 'envelope-open.webp', .80)
for n, q in (('letter', 88), ('ink', 84)): web(Image.open(TEX / f'{n}.png').convert('RGB'), n, q)
for n in ('rules', 'tape'): web(Image.open(TEX / f'{n}.png').convert('RGBA'), n, 88)
print(json.dumps(numbers, ensure_ascii=False, indent=1))

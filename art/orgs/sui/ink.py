"""十二幅布上的墨：名字、碑文、余那幅的刮痕、颉的淡墨。写成贴图，Blender 里贴到布上，字就跟着布的褶子走。
用法：art/r.sh art/orgs/sui/ink.py        读 plan.json（先跑 plan.mjs），写 out/orgs/sui/ink_<横竖>_<第几幅>.png；1 是没墨，越小墨越浓
字用这台电脑自带的“报隶-简”（名字）和“魏碑-简”（碑文），只在本机看；要公开得换成可商用的字"""
import json, pathlib, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G, map_coordinates
R = pathlib.Path(__file__).resolve().parents[3]; OUT = R / 'out/orgs/sui'; OUT.mkdir(parents=True, exist_ok=True)
FONT = lambda n: glob.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/{n}')[0]
BAO, WEI = FONT('Baoli.ttc'), FONT('WeibeiSC-Bold.otf'); S = 4                                # 底稿 1 个单位画 4 个像素
TOP = {'wide': -520, 'tall': -420}; rng = np.random.default_rng(12)
def field(h, w, s): a = G(rng.normal(size=(h, w)), s); return a / a.std()
def rough(m, k):
    """毛笔的边：沿着边轻轻推一下，再让墨吃进布里"""
    h, w = m.shape; y, x = np.mgrid[:h, :w].astype(np.float32); d = .9 * k; m = map_coordinates(m, [y + field(h, w, 9) * d + field(h, w, 3) * d * .4, x + field(h, w, 9) * d + field(h, w, 3) * d * .4], order=1)
    return np.clip((G(m, .8 * k) - .5 + field(h, w, 1.6) * .045) * 3.2 + .5, 0, 1)
def glyph(c, px, font):
    f = ImageFont.truetype(font, 400); b = f.getbbox(c); im = Image.new('L', (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(im).text((-b[0], -b[1]), c, 255, font=f); s = px / 400; return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS), (b[2] - b[0]) * s, (b[3] - b[1]) * s
for shape, P in json.load(open(pathlib.Path(__file__).with_name('plan.json'))).items():
    for i, c in enumerate(P['cloths']):
        w, z = c['w'], c['z']; top = TOP[shape]; h = c['y'] - top; m = np.zeros((round(h * S), round(w * S)), np.float32); small = m.copy(); vis = w - sum(c['hidden']); put = lambda a, im, x, y: a.__setitem__((slice(max(0, round(y)), max(0, round(y)) + im.height), slice(max(0, round(x)), max(0, round(x)) + im.width)), np.maximum(a[max(0, round(y)):max(0, round(y)) + im.height, max(0, round(x)):max(0, round(x)) + im.width], np.asarray(im, np.float32)[:a.shape[0], :a.shape[1] - max(0, round(x))] / 255))
        name = c['name']; big = vis * (P['big'] + .02 if c['stele'] else .80); col = max(P['column'] * 1.055, P['column'] * 1.17 / z ** .4) if c['stele'] else 0; gap = vis * .06 if c['stele'] else 0; x0 = c['hidden'][0] + (vis - big - col - gap) / 2; y0 = P['hy'] - P['name'] / z - top
        y = y0
        for ch in name: im, gw, gh = glyph(ch, big * S, BAO); put(m, im, (x0 + col + gap + big / 2) * S - im.width / 2, (y + big * .5) * S - im.height / 2); y += big * (.96 if len(name) > 1 else 1)
        if c['stele']:
            y = y0 + big * .10
            for t in c['stele']:
                for ch in t: im, gw, gh = glyph(ch, col * S, WEI); put(small, im, (x0 + col / 2) * S - im.width / 2, (y + col * .5) * S - im.height / 2); y += col * 1.13
                y += col * .38
            if name == '余':                                                                       # 刻了又刮掉：一道道斜着刮过去，字还认得出一半
                d = Image.new('L', small.shape[::-1]); q = ImageDraw.Draw(d); a, b = (x0 - 3) * S, (x0 + col + 3) * S; t = (y0 + big * .1) * S; e = y * S; n = 15
                for k in range(n): v = t + (e - t) * (k + rng.uniform(-.3, .3)) / n; q.line([(a, v + rng.uniform(4, 34)), (b, v - rng.uniform(4, 34))], 255, int(rng.uniform(4, 9)))
                small *= 1 - np.asarray(d.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(1)), np.float32) / 255 * .92
        big_m, small_m = rough(m, 1.5), np.clip(rough(small, .5) * 1.5, 0, 1); H, W = m.shape; pool = 1 - np.clip(.5 + field(H, W, 26) * .12 + field(H, W, 5) * .05, 0, 1) * .30           # 浓淡不匀，像 0:52 那几个字
        a = np.maximum(big_m * pool * (.64 if c['late'] else 1), small_m); Image.fromarray((255 * (1 - np.clip(a, 0, 1) * .965)).astype(np.uint8)).save(OUT / f'ink_{shape}_{i}.png')
    print(shape, '幅', len(P['cloths']), '名字最小', round(min((c['w'] - sum(c['hidden'])) * (P['big'] if c['stele'] else .8) for c in P['cloths'])), '小字最小', round(min(max(P['column'] * 1.055, P['column'] * 1.17 / c['z'] ** .4) for c in P['cloths'] if c['stele']), 1))
for c in '有獸其數': im, *_ = glyph(c, 1400, FONT('Libian.ttc')); g = Image.new('L', (1700, 1700)); g.paste(im, ((1700 - im.width) // 2, (1700 - im.height) // 2)); Image.fromarray((255 * (1 - G(np.asarray(g, np.float32) / 255, 5) * .85)).astype(np.uint8)).resize((850, 850)).save(OUT / f'ghost_{c}.png')

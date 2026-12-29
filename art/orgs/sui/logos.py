"""把徽记和字描成矢量，写 site/orgs/sui/logos.js、badge.svg，并和原图叠着比，出 docs/次级势力/岁家和司岁台/检查/标志_对照.jpg。
用法：art/r.sh art/orgs/sui/logos.py
徽记照官方图的边描；字是这台电脑自带的报隶、魏碑，过一遍和大厅里同样的毛边再描，所以墙上和档案里是同一手字"""
import json, pathlib, sys, glob, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G, map_coordinates
R = pathlib.Path(__file__).resolve().parents[3]; SITE = R / 'site/orgs/sui'; FONT = lambda n: glob.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/{n}')[0]; rng = np.random.default_rng(3)
def march(a, up=4, at=.5):
    """在半透明的边上找 0.5 那条线：放大再取轮廓，位置能准到一像素以内"""
    b = cv2.resize(a.astype(np.float32), None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC); c, _ = cv2.findContours((b > at).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); return [(q[:, 0].astype(np.float64) + .5) / up for q in c if cv2.contourArea(q) > up * up * 1.5]
def smooth(q, s=1.2):
    n = len(q); k = np.exp(-.5 * (np.arange(-6, 7) / s) ** 2); k /= k.sum(); p = np.pad(q, ((6, 6), (0, 0)), 'wrap'); return np.stack([np.convolve(p[:, i], k, 'valid') for i in (0, 1)], -1)[:n]
def path(a, tol, s=1.2, scale=1., off=(0, 0), digits=1, at=.5):
    out = []
    for q in march(a, at=at):
        q = smooth(q, s); p = cv2.approxPolyDP(q.astype(np.float32)[:, None], tol, True)[:, 0]
        if len(p) > 2: p = (p + off) * scale; f = lambda v: f'{v:.{digits}f}'.rstrip('0').rstrip('.') if digits else str(round(v)); out.append('M' + ' '.join(f'{f(x)} {f(y)}' for x, y in p) + 'Z')
    return ''.join(out)
logos, sheets = {}, []
for key, file, cut in (('sui', 'references/orgs/sui/Logo_炎-岁.png', None), ('yan', 'references/official/logo/Logo_炎.png', .928)):
    a = np.asarray(Image.open(R / file).convert('RGBA'), np.float32)[..., 3] / 255; src = a.copy(); h, w = a.shape
    if cut: rows = np.where(a.max(1) > .5)[0]; a[int(rows[0] + (rows[-1] - rows[0]) * cut):] = 0                                                       # 底下那排星不要：六十像素宽时是一条糊线
    a = np.pad(a, 8); d = path(a, .22, .8, 1, (-8, -8), 1, .40); y, x = np.where(a > .5); box = [int(x.min() - 9), int(y.min() - 9), int(x.max() - x.min() + 3), int(y.max() - y.min() + 3)]; logos[key] = dict(viewBox=box, d=d)
    m = np.zeros((h * 4, w * 4), np.uint8); polys = [np.array(re.findall(r'-?[\d.]+', s), float).reshape(-1, 2) for s in d.split('M')[1:]]; cv2.fillPoly(m, [np.round(p * 4 * 16).astype(np.int32) for p in polys], 255, shift=4); drawn = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA) / 255.; b = a[8:-8, 8:-8]
    e = lambda v: cv2.Canny((v * 255).astype(np.uint8), 60, 160) > 0; dist = cv2.distanceTransform((~e(b)).astype(np.uint8), cv2.DIST_L2, 5); off = dist[e(drawn)]; print(key, '点', d.count(' ') // 2, '边离原图：中位', round(float(np.median(off)), 2), '99%', round(float(np.percentile(off, 99)), 2), '最大', round(float(off.max()), 2), '原图像素；面积差', f'{abs(drawn - b).sum() / b.sum():.2%}')
    three = [np.repeat((255 * (.12 + .88 * v))[..., None], 3, 2) for v in (src, drawn)]; mix = np.stack([b, drawn, drawn], -1) * 255; sheets.append(np.concatenate([np.asarray(Image.fromarray(q.astype(np.uint8)).resize((480, 480), 3)) for q in (*three, mix)], 1))
Image.fromarray(np.concatenate(sheets)).save(R / 'docs/次级势力/岁家和司岁台/检查/标志_对照.jpg', quality=92)
def field(n, s): v = G(rng.normal(size=(n, n)), s); return v / v.std()
def glyph(c, font, n, k):
    f = ImageFont.truetype(font, round(n * .78)); b = f.getbbox(c); im = Image.new('L', (n, n)); ImageDraw.Draw(im).text(((n - b[2] - b[0]) / 2, (n - b[3] - b[1]) / 2), c, 255, font=f); m = np.asarray(im, np.float32) / 255; y, x = np.mgrid[:n, :n].astype(np.float32); m = map_coordinates(m, [y + field(n, n * .03) * k + field(n, n * .01) * k * .4, x + field(n, n * .03) * k + field(n, n * .01) * k * .4], order=1); return np.clip((G(m, k * .8) - .5 + field(n, n * .006) * .04) * 3 + .5, 0, 1)
plan = json.load(open(R / 'tools/site/orgs/sui.json')); names = sorted(set(''.join(plan['guestOrder']) + ''.join(plan['fullNames'].values()) + '岁家司台')); words = sorted(set(''.join(''.join(e.get('stele', [])) for e in plan['extra'].values())))
big = {c: path(glyph(c, FONT('Baoli.ttc'), 320, 2.2), .5, 1.6, 100 / 320) for c in names}; small = {c: path(glyph(c, FONT('WeibeiSC-Bold.otf'), 160, .7), .35, 1.2, 100 / 160) for c in words}
(SITE / 'logos.js').write_text('// 由 art/orgs/sui/logos.py 描出来的，不要手改。\n// sui 岁的兽首；yan 炎国的徽记。NAMES 名字用的字，STELE 碑文用的字：每个字都在 100×100 的格子里\nexport const LOGOS = ' + json.dumps(logos) + '\nexport const NAMES = ' + json.dumps(big, ensure_ascii=False) + '\nexport const STELE = ' + json.dumps(small, ensure_ascii=False) + '\n')
v = logos['sui']; pad = 14; vb = v['viewBox']; (SITE / 'badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0] - pad} {vb[1] - pad} {vb[2] + 2 * pad} {vb[3] + 2 * pad}"><path d="{v["d"]}" fill="#f6e7c9" fill-rule="evenodd"/></svg>'); print('字', len(big), len(small), 'logos.js', (SITE / 'logos.js').stat().st_size // 1024, 'KB')

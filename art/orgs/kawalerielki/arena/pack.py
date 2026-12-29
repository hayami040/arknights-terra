"""渲好的几遍（out/orgs/kawalerielki/arena/pass/）→ 网页贴图（site/orgs/kawalerielki/img/）。用法：art/r.sh art/orgs/kawalerielki/arena/pack.py wide|tall [只要哪几样]
光图存的是“亮度除以上限、再开立方”，暗处才不断层；上限写在 TOP 里，和 site/orgs/kawalerielki/arena.js 里的一样。"""
import os, sys, json, pathlib
import cv2, numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[4]; IN = pathlib.Path(os.environ.get('PASS', R / 'out/orgs/kawalerielki/arena/pass')); OUT = R / 'site/orgs/kawalerielki/img'; V = sys.argv[1]; ONLY = sys.argv[2:]
TOP = dict(on=2., off=.5, white=1.); FRAME = dict(wide=(-130, -195, 1570, 1095), tall=(-251, -190, 1071, 1370))[V]; G = lambda q, s: cv2.GaussianBlur(q, (0, 0), s)
want = lambda k: not ONLY or k in ONLY
def load(p): a = cv2.imread(str(IN / f'{V}-{p}.hdr'), -1); assert a is not None, p; return np.nan_to_num(a[..., ::-1].astype(np.float32))
def save(name, a, q=84, **k):
    im = Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype(np.uint8)); f = OUT / f'{V}-{name}.webp'; im.save(f, quality=q, method=6, **k); print(f.name, im.size, f.stat().st_size // 1024, 'KB')
rnd = np.random.default_rng(5); lum = lambda a: a @ np.array([.2126, .7152, .0722], np.float32)
def light(p, q): a = np.clip(load(p) / TOP[p], 0, 1) ** (1 / 3); a += rnd.uniform(-.5, .5, a.shape).astype(np.float32) / 255 * (a < .35); save(p, a, q)
if want('on'): light('on', 88)
if want('off'): light('off', 84)
if want('white'): light('white', 80)
if want('mask'): m = np.clip(load('mask'), 0, 1); save('mask', np.round(m * 15) / 15, lossless=True)
if want('swap'):                                                        # 换了姿势以后亮多少倍（取对数）；每个观众的随机数
    b = load('on2'); a = cv2.resize(load('on'), b.shape[1::-1], interpolation=cv2.INTER_AREA); m = cv2.resize(np.clip(load('mask')[..., 2], 0, 1), b.shape[1::-1]); r = np.clip(np.log2((lum(b) + .006) / (lum(a) + .006)) / 4, -.5, .5) * G(np.clip(cv2.dilate(m, np.ones((5, 5))), 0, 1), .8) + .5; save('swap', r, 66)
    s = load('seed')[..., 0]; Image.fromarray(np.clip(np.round(s * 31) * 8, 0, 255).astype(np.uint8)).save(OUT / f'{V}-seed.webp', lossless=True, method=6); print('seed', (OUT / f'{V}-seed.webp').stat().st_size // 1024, 'KB')
if want('map'):                                                         # 红：旗从上到下；绿：开场第几个亮；蓝：离镜头远近（给雾用）
    p = load('place'); x, y, z = (p[..., 0] - .5) / .004, (p[..., 1] - .5) / .004, (p[..., 2] - .1) / .01; none = p.sum(-1) < 1e-3; a = np.abs(np.degrees(np.arctan2(y / 31, x / 44)) - 90); a = np.where(a > 180, 360 - a, a); bank = np.clip(np.round(a / 11) * 11 / 125, 0, 1); inside = (np.abs(x) < 47) & (np.abs(y) < 34)
    o = .24 + .46 * bank + .03 * (z > 13); o = np.where(z > 33, .10 + .34 * np.clip(a / 125, 0, 1), o); o = np.where(z > 45, .06 + .30 * np.clip(a / 125, 0, 1), o); o = np.where(inside & (z < 2.2), .74, o); o = np.where((np.abs(x) < 24) & (y > 24) & (y < 41) & (z < 24) & (z > .3), .20, o); o = np.where((np.abs(x) < 12) & (np.abs(y - 4) < 12) & (z > 21), .03, o); o = np.where(y < -52, .80, o); o = np.where(none, .16, o)
    f = np.clip(load('flag')[..., 0], 0, 1); dist = np.clip(np.hypot(np.hypot(x, y + 61), z - 25) / 170, 0, 1); dist = np.where(none, 1, dist); s = lambda q: cv2.resize(q.astype(np.float32), (round((FRAME[2] - FRAME[0]) * .5), round((FRAME[3] - FRAME[1]) * .5)), interpolation=cv2.INTER_AREA); save('map', np.round(np.stack([s(f), s(o), s(dist)], -1) * 63) / 63, lossless=True)
if want('spots'):
    d = json.load(open(IN / f'{V}-on.hdr.json')); m = load('mask')[..., 2]; k = m.shape[1] / (FRAME[2] - FRAME[0]); ph = []
    for x, y, z in d['phones']:
        i, j = int((y - FRAME[1]) * k), int((x - FRAME[0]) * k)
        if 2 < i < m.shape[0] - 2 and 2 < j < m.shape[1] - 2 and m[i - 2:i + 3, j - 2:j + 3].min() > .5: ph.append([x, y])
    json.dump(dict(lamps=[l for l in d['lamps'] if FRAME[0] < l[0] < FRAME[2] and FRAME[1] < l[1]], phones=ph[:420]), open(IN / f'{V}-spots.json', 'w')); print('手机', len(ph[:420]))
if want('jumbo'):
    a = cv2.imread(str(IN / f'{V}-jumbo.png'), -1).astype(np.float32) / 65535; rgb, al = a[..., 2::-1], a[..., 3:]; e = np.clip(rgb / 1., 0, 1) ** (1 / 3); im = Image.fromarray((np.concatenate([e, al], -1) * 255 + .5).clip(0, 255).astype(np.uint8), 'RGBA'); im.save(OUT / f'{V}-jumbo.webp', quality=86, alpha_quality=90, method=6); print('jumbo', im.size, (OUT / f'{V}-jumbo.webp').stat().st_size // 1024, 'KB')

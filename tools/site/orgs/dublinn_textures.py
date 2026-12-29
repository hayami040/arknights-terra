"""手抄歌谣集的三张旧纸（带毛边，透明底，九宫格拉伸用）、脚下一小团火光、字幕条。用法：art/r.sh tools/site/orgs/dublinn_textures.py"""
import cv2, numpy as np
from PIL import Image
OUT = 'site/orgs/dublinn/img/'; G = lambda a, r: cv2.GaussianBlur(a, (0, 0), r)
def noise(h, w, r, k): a = G(np.random.default_rng(k).normal(size=(h, w)).astype(np.float32), r); return a / a.std()
def save(a, f, q=88): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT + f, quality=q, method=6)
hexc = lambda s: np.float32([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255
W, H = 1112, 1624
for i, (c, dark, seed) in enumerate((('#cbc2b5', '#a3947d', 3), ('#aa9c86', '#85765f', 21), ('#93866f', '#6d604c', 41))):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); n = lambda r, k: noise(H, W, r, seed + k); edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)); wob = n(60, 1) * 1.7 + n(9, 2) * .7 + n(2, 3) * .5; d = edge - 9 - wob; alpha = np.clip(d / 1.6, 0, 1)
    stain = np.clip(.42 + .22 * n(120, 4) + .12 * n(40, 5) + .05 * n(8, 15), 0, 1); height = n(170, 6) * .9 + n(60, 7) * .10 + n(12, 8) * .006 + n(1.6, 9) * .0016
    for q, (p, a) in enumerate((((.505, .012), .02),)): height += a * 9 * np.exp(-np.abs(yy / H - p[0] - p[1] * (xx / W - .5)) * 150)          # 对折过一道
    light = np.clip(1 + (cv2.Sobel(height, cv2.CV_32F, 1, 0) * -2.6 + cv2.Sobel(height, cv2.CV_32F, 0, 1) * -2.0) * .55, .80, 1.14); rim = np.exp(-np.maximum(d, 0) / 46) * (.55 + .3 * n(50, 10)); mix = np.clip(stain * .55 + rim * .8 - .10, 0, 1)[..., None]
    C = hexc(c) * (1 - mix) + hexc(dark) * mix; C = C * light[..., None] * (1 + .016 * n(.7, 11))[..., None]; fl = (n(1.0, 12) > 2.75); C = np.where(G(fl.astype(np.float32), .7)[..., None] > .22, C * .80, C); C *= (1 - .30 * np.exp(-np.maximum(d, 0) / 3.2))[..., None]
    save(np.dstack([C, alpha]), f'paper-{i + 1}.webp')
for name, c0, c1 in (('pool', '#8c74e0', '#cec5f2'), ('tara', '#f0ba56', '#fbf3dc')):          # 平时每个人脚下的一小团火光：画出来的，边不圆
    w, h = 540, 240; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = (xx - w / 2) / (w / 2), (yy - h * .5) / (h / 2); r = np.hypot(u, v) * (1 + .04 * noise(h, w, 22, 5)); near = np.exp(-(r / .30) ** 2); wide = np.exp(-(r / .52) ** 2); a = (near * .80 + wide * .34) * np.clip((1 - np.hypot(u, v)) * 5, 0, 1); core = np.clip(np.exp(-(r / .17) ** 2) * .95, 0, 1)[..., None]; C = hexc(c0) * (1 - core) + hexc(c1) * core; save(np.dstack([C, np.clip(a, 0, .94)]), f'glow-{name}.webp', 88)

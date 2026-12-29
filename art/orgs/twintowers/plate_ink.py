"""把双塔正面图刻成一张双色版画，印在人物页的纸上：轮廓和石缝是刻线，明暗是顺着形体弯的排线，底下一层薄薄的淡彩。
白塔用赭石墨，黑塔用紫灰墨，红布一点朱。用法：art/r.sh art/orgs/twintowers/plate_ink.py        产物 site/orgs/twintowers/img/print.webp"""
import pathlib
import cv2, numpy as np
from PIL import Image
from scipy import ndimage as N
ROOT = pathlib.Path(__file__).resolve().parents[3]; D = np.load(ROOT / 'out/orgs/twintowers/plate.npz'); names = {v.split(':')[1]: int(v.split(':')[0]) for v in D['names']}; idx = np.round(D['index']).astype(int); h, w = idx.shape; X0, X1, Z0, Z1, half = D['frame']; px = float(D['px']); s = px / 90 / 5                                   # s：相对“页面上 1 像素 = 这里 5 像素”放大几倍
hexc = lambda q: np.array([int(q[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; G = lambda a, r: cv2.GaussianBlur(a.astype(np.float32), (0, 0), max(r * s, .3)); smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32); lum = lambda a: a @ np.array([.2126, .7152, .0722], np.float32); is_ = lambda *n: np.isin(idx, [names[i] for i in n if i in names])
al = np.clip(D['alpha'], 0, 1); n = D['normal']; z = np.where(al > .5, D['depth'], D['depth'][al > .5].max() + 1).astype(np.float32); alb = np.maximum(lum(D['albedo']), .02); Y, X = np.mgrid[:h, :w].astype(np.float32)
white = is_('ivory', 'ivoryp', 'ivoryd', 'carved', 'annex', 'slit') | (is_('slatec') & (X / px + X0 < -.30)); red = is_('cloth'); dark = ~white & ~red & (al > .5); irr = lum(D['sun'] * .62 + D['sky'] * .50) / alb; irr = irr / np.percentile(irr[white], 88); light = np.clip(G(irr, .8), 0, 1.1)
# 刻线：前后断开的地方粗，转折的地方细，砖缝最细
step = lambda a, r: np.maximum(np.abs(a - np.roll(a, r, 1)), np.abs(a - np.roll(a, r, 0))); r1 = max(1, round(1.2 * s)); jump = np.maximum(step(z, r1), step(z, -r1)); fold = np.maximum(np.sqrt((sum((n[..., i] - np.roll(n[..., i], r1, 1)) ** 2 for i in range(3)))), np.sqrt((sum((n[..., i] - np.roll(n[..., i], r1, 0)) ** 2 for i in range(3)))))
outer = G(smooth(jump, .05, .16), 1.0) * 1.15; inner = G(smooth(jump, .008, .04), .7) * .8; crease = G(smooth(fold, .35, .95), .7) * .72; fine = np.log(alb); seam = smooth(G(fine, 7) - G(fine, .7), .10, .42) * .55
line = np.clip(np.maximum.reduce([outer, inner, crease, seam * np.where(dark, .7, 1)]), 0, 1)
# 排线：竖着走的给塔身，斜着走的给雕花和布；高低把线推弯，线就包着形体走
def hatch(angle, gap, bend, tone):
    c, d = np.cos(angle), np.sin(angle); ph = (X * c + Y * d) / (gap * 5 * s) + (z - G(z, 60)) * bend; wave = np.abs((ph % 1) - .5) * 2; soft = .5 / (gap * 2.5); return smooth(tone - wave, -soft, soft)
deep = G(is_('slatec', 'slit'), .8); shade = np.clip(1 - light, 0, 1); shade = np.maximum(shade, deep * np.where(dark, .80, .92)); carved = is_('carved', 'cloth'); a1 = np.where(carved, hatch(.9, 2.0, 9., shade * .95 - .02), hatch(0., 2.2, 4., shade * .80 - .06)); a2 = hatch(-.75, 2.3, 5., shade * 1.05 - .52); a1 = np.where(dark, hatch(.62, 2.1, 5., shade * .86 - .10), a1); a2 = np.where(dark, hatch(-.62, 2.3, 5., shade * 1.05 - .42), a2); lines = np.clip(np.maximum(a1, a2 * .9), 0, 1)
wash = np.where(dark, .13 + .42 * shade, np.where(red, .26 + .30 * shade, .035 + .24 * shade)); wash = G(wash, 1.5); blot = G(np.random.default_rng(4).normal(size=(h, w)), 34); blot /= blot.std(); wash *= 1 + .10 * blot
ink = np.clip(np.maximum(line * .96, lines * np.where(dark, .58, .50)) , 0, 1); a = 1 - (1 - ink * .92) * (1 - wash); a *= al * (1 + .04 * blot)
col = np.where(white[..., None], hexc('#80603d'), np.where(red[..., None], hexc('#9a3429'), hexc('#474060'))); col = G(np.where((al > .5)[..., None], col, hexc('#6b5a55')), .8) if False else np.where((al > .5)[..., None], col, hexc('#5b4f55'))
# 地面：塔脚下几道渐稀的横线，往两边散掉；最底下化进纸里
v = Y / h; ground = (1 - Z0 / (Z0 - Z1)) if False else (Z1 / (Z1 - Z0)); gy = (v - ground) * h / px; foot = smooth(gy, -.05, .02); a = a * (1 - foot * .4)
f = 5 * s; out = cv2.resize(np.concatenate([col, np.clip(a, 0, 1)[..., None]], -1).astype(np.float32), (round(w * 2.5 / f), round(h * 2.5 / f)), interpolation=cv2.INTER_AREA); H, W = out.shape[:2]; yy = np.linspace(0, 1, H)[:, None]
# 上半截空着，印得深；下半截压在字底下，印得浅；塔脚化掉
prof = np.interp(yy, [0, .24, .33, .42, .88, .97, 1], [.74, .74, .60, .42, .38, .12, 0]); out[..., 3] *= prof; Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save(ROOT / 'site/orgs/twintowers/img/print.webp', quality=88, alpha_quality=92, method=6)
# 横幅那一段：塔从深色横幅上穿过去，换成浅金的线。横幅在页面上是 y 226 到 282，这张画从 y 12 开始，1 像素合 2.5
t, b = round(214 * 2.5), round(270 * 2.5); fine_ = cv2.resize((np.clip(np.maximum(line, lines * .55), 0, 1) * al).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)[t:b]; tint = np.clip(cv2.resize(((1 - shade) * al).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)[t:b], 0, 1) * .10; band = np.concatenate([np.broadcast_to(hexc('#e6d6b6'), (b - t, W, 3)), np.clip(fine_ * .62 + tint, 0, 1)[..., None]], -1); Image.fromarray((band * 255 + .5).astype(np.uint8)).save(ROOT / 'site/orgs/twintowers/img/print-band.webp', quality=88, method=6)
paper = hexc('#faf7f6'); full = out.copy(); full[..., 3] = out[..., 3] / np.maximum(prof, .02); [Image.fromarray((np.clip(paper * (1 - q[..., 3:]) + q[..., :3] * q[..., 3:], 0, 1) * 255).astype(np.uint8)).save(ROOT / f'out/orgs/twintowers/look_print_{t}.png') for t, q in (('page', out), ('full', full))]; print('好 print', W, H, (ROOT / 'site/orgs/twintowers/img/print.webp').stat().st_size // 1024, 'KB')

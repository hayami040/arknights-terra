"""工牌那一层的料子：硬塑卡、红条、软塑料套（压过边、有划痕和灯的倒影）、黄黑织带、灰织带、防伪的反光贴。全是算出来的，徽记和字从 logo.py 的矢量画。写 site/orgs/blacksteel/img/。
用法：art/r.sh art/orgs/blacksteel/badge2.py [card bar pouch sheen strap webbing foil clip 里挑几样]。clip 要先有 out/orgs/blacksteel/small/clip.png（small2.py 渲）"""
import pathlib, sys
import cv2, numpy as np
from PIL import Image
P = pathlib.Path(__file__).resolve().parents[3]; I = P / 'site/orgs/blacksteel/img'; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from logo import mark, word  # noqa: E402
DO = sys.argv[1:] or 'card bar pouch sheen strap webbing foil clip'.split(); R = np.random.default_rng(12); G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), float(s)); H = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32)
def save(n, a, q=88): a = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); a.save(I / f'{n}.webp', quality=q, method=6); print(n, a.size, (I / f'{n}.webp').stat().st_size // 1024, 'KB')
def noise(h, w, cell, wrap=False, o=1, gain=.55):
    out = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for k in range(o):
        c = max(1., cell / 2 ** k); g = R.normal(size=(max(2, round(h / c)), max(2, round(w / c)))).astype(np.float32); b = cv2.resize(np.tile(g, (3, 3)), (w * 3, h * 3), interpolation=cv2.INTER_CUBIC)[h:2 * h, w:2 * w] if wrap else cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); out += a * b; t += a * a; a *= gain
    return out / np.sqrt(t)
def shape(h, w, polys, k=4):
    m = np.zeros((h * k, w * k), np.uint8); cv2.fillPoly(m, [np.round(np.asarray(p) * k * 16).astype(np.int32) for p in polys], 255, cv2.LINE_AA, 4); return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
grid = lambda h, w: np.mgrid[0:h, 0:w].astype(np.float32)
MARK = [np.array(c) - [40, 96.6] for c in mark().poly()]; WORD = [np.array(c) for c in word().poly()]; w0 = np.concatenate(WORD).min(0); WORD = [c - w0 for c in WORD]          # 428×249.4；约 419×28.6

if 'card' in DO:
    h = w = 512; g = 1 + noise(h, w, 190, True) * .006 + noise(h, w, 1.4, True) * .010 + noise(h, w, 5, True) * .005; save('paper', H('#dfe4e4') * g[..., None], 84)          # 磨砂的硬塑料
    # 印在卡面上的底纹：细得像钞票那样的波纹，和一枚淡淡的大徽记；贴着右下角
    w, h = 1320, 900; yy, xx = grid(h, w); A = np.zeros((h * 2, w * 2), np.uint8); t = np.linspace(-.1, 1.1, 900)
    for i in range(46):
        q = i / 45; y = h * (.16 + .92 * q) + 58 * np.sin(t * 7.2 + q * 5.1) * np.cos(t * 2.1 + q * 1.4) + 34 * np.sin(t * 15 - q * 9); cv2.polylines(A, [np.round(np.c_[t * w, y] * 2 * 16).astype(np.int32)], False, 255, 1, cv2.LINE_AA, 4)
        y = h * (.10 + .95 * q) + 52 * np.sin(t * 6.1 - q * 6.4 + 1.2) + 26 * np.cos(t * 13 + q * 7); cv2.polylines(A, [np.round(np.c_[t * w, y] * 2 * 16).astype(np.int32)], False, 200, 1, cv2.LINE_AA, 4)
    web = cv2.resize(A, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; near = step(1.02, .12, np.hypot((xx - w) / w, (yy - h) / h * .8)); k = 640 / 428; m = shape(h, w, [c * k + [w - 640 - 74, h - 249.4 * k - 66] for c in MARK], 2); hatch = .5 + .5 * np.sin((xx + yy) * 2 * np.pi / 5.2); a = web * .24 * near * (1 - m * .5) + m * (.012 + .042 * hatch); save('print', np.dstack([np.broadcast_to(H('#5d7484'), (h, w, 3)), a]), 80)
if 'bar' in DO:
    w, h = 1320, 96; yy, xx = grid(h, w); g = 1 + noise(h, w, 260) * .020 + noise(h, w, 2.2) * .022; dots = np.sin((xx * .8 + yy) * 2 * np.pi / 4.4) * np.sin((yy * .8 - xx) * 2 * np.pi / 4.4); g += dots * .012; c = H('#bb2a2e') * g[..., None]; ed = np.minimum(yy, h - 1 - yy); rough = noise(h, w, 16, o=4, gain=.7); gone = step(1.5, .3, ed + rough * .42) * .7          # 印边不齐
    s = np.zeros((h, w), np.float32)
    for _ in range(26): x, y, a, l = R.uniform(0, w), R.uniform(0, h), R.normal(.25, .5), R.gamma(2., 34); cv2.line(s, (int(x), int(y)), (int(x + l * np.cos(a)), int(y + l * np.sin(a))), float(R.uniform(.10, .5)), 1, cv2.LINE_AA)
    gone = np.maximum(gone, G(s, .5) * step(-.4, .8, rough)); save('bar', c * (1 - gone[..., None]) + H('#d5d9d9') * gone[..., None], 88)
if 'pouch' in DO:
    # 九宫拉伸：边 96（2 倍图）。外沿一圈厚边，里面一道压出来的焊线（一格格的小棱），再往里是袋口的台阶
    n, r = 768, 34; yy, xx = grid(n, n); q = lambda e: np.hypot(np.maximum(np.abs(xx - (n - 1) / 2) - (n / 2 - e - r), 0), np.maximum(np.abs(yy - (n - 1) / 2) - (n / 2 - e - r), 0)) + np.minimum(np.maximum(np.abs(xx - (n - 1) / 2) - (n / 2 - e - r), np.abs(yy - (n - 1) / 2) - (n / 2 - e - r)), 0) - r; d = -q(3)
    along = np.where(np.minimum(yy, n - 1 - yy) < np.minimum(xx, n - 1 - xx), xx, yy); rib = np.abs(((along / 8) % 1) - .5) * 2; weld = step(12, 14, d) * step(25, 23, d); Z = 5.5 * step(0, 5, d) - 2.2 * weld + weld * (rib - .5) * 2.0 - 2.4 * step(34, 40, d); Z = G(Z, .9); gy, gx = np.gradient(Z); nrm = np.dstack([-gx, -gy, np.ones_like(Z)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True); L = np.array([-.45, -.70, .55]); L /= np.linalg.norm(L); hv = L + [0, 0, 1]; hv /= np.linalg.norm(hv); spec = np.clip(nrm @ hv, 0, 1) ** 34; base = np.array([0, 0, 1.]) @ hv; spec = np.clip(spec - base ** 34 * .9, 0, 1); lit = np.clip(nrm @ L - L[2], -1, 1); inside = step(0, 1.5, d)
    white = np.clip(spec * .95 + np.clip(lit, 0, 1) * .55 + .050 + .060 * step(46, 0, d), 0, .92); black = np.clip(-lit * .75, 0, .7) + .16 * weld + .10 * step(44, 38, d) * step(32, 36, d); a = np.clip(white + black, 0, 1); c = (H('#e6efef') * white[..., None] + H('#0a0c0c') * black[..., None]) / np.maximum(white + black, 1e-4)[..., None]; save('pouch', np.dstack([c, a * inside]), 92)
if 'sheen' in DO:
    # 套子表面映着的顶灯（两块带格栅的长方，斜的）、一道长反光、细划痕、几个指印和灰。盖在最上面，淡到不碍读
    w, h = 1400, 1600; yy, xx = grid(h, w); warp = noise(h, w, 420, o=2) * 16; u, v = xx + yy * .36 + warp, yy - xx * .10 + noise(h, w, 300) * 9; a = np.zeros((h, w), np.float32)
    for cx, cy, sx, sy, p in ((1260, 118, 250, 62, .30), (560, 40, 200, 40, .16)): box = step(sx + 16, sx - 16, np.abs(u - cx)) * step(sy + 12, sy - 12, np.abs(v - cy)); bars = 1 - .55 * step(9, 4, np.abs(((u - cx + sx) / (sx * 2 / 5) % 1) - .5) * 0 + np.abs((((u - cx + sx) % (sx * 2 / 5)) - sx / 5)) * 0 + np.minimum((u - cx + sx) % (sx * 2 / 5), sx * 2 / 5 - (u - cx + sx) % (sx * 2 / 5))); a += box * bars * p
    a += np.exp(-((u - 1480) / 90) ** 2) * .085 * step(1500, 300, yy) + np.exp(-((u - 1310) / 16) ** 2) * .050 + np.exp(-((u - 340) / 130) ** 2) * .030 * step(200, 1500, yy); a *= .82 + .18 * noise(h, w, 60, o=3).clip(-1.5, 1.5); s = np.zeros((h, w), np.float32)
    for _ in range(150): x, y, t, l = R.uniform(0, w), R.uniform(0, h), R.normal(.9, .9), R.gamma(1.8, 42); b = R.normal(0, .3); pts = [(x + l * k * np.cos(t + b * k), y + l * k * np.sin(t + b * k)) for k in np.linspace(0, 1, 7)]; cv2.polylines(s, [np.round(np.array(pts) * 16).astype(np.int32)], False, float(R.uniform(.04, .30)), 1, cv2.LINE_AA, 4)
    a += G(s, .55) * (.30 + 1.5 * np.clip(G(a, 30) * 5, 0, 1)); f = np.zeros((h, w), np.float32)
    for x, y, r_, t in ((180, 1390, 58, .5), (250, 1440, 50, .8), (1190, 1330, 55, -.6)): dx, dy = (xx - x) * np.cos(t) + (yy - y) * np.sin(t), (-(xx - x) * np.sin(t) + (yy - y) * np.cos(t)) * .74; q = np.hypot(dx, dy) + noise(h, w, 40) * 3; f += step(r_, r_ * .7, q) * (.5 + .5 * np.sin(q * 1.05 + dx * .05)) * .055
    for _ in range(90): cv2.circle(f, (int(R.uniform(0, w)), int(R.uniform(0, h))), 1, float(R.uniform(.06, .28)), -1, cv2.LINE_AA)
    save('sheen', np.dstack([np.ones((h, w, 3)), np.clip(a + f, 0, .42)]), 82)
def weave(h, w, p, yarn=.16):
    """人字纹织带：斜着的纱一上一下。返回 明暗、高低"""
    yy, xx = grid(h, w); col = np.floor(xx / (w / 6)); s = np.where(col % 2 == 0, 1., -1.); t = (yy * .9 + s * xx * 1.0) / p + noise(h, w, 46) * .10; yarn_ = np.abs((t % 1) - .5) * 2; th = np.abs(((xx * .9 - s * yy * .35) / (p * .36) % 1) - .5) * 2; z = 1 - yarn_ ** 2.2; e = np.minimum(xx % (w / 6), w / 6 - xx % (w / 6)); return 1 + (z - .55) * yarn * 2 - (th - .5) * .055 - np.exp(-(e / 1.6) ** 2) * .07 + noise(h, w, 2.) * .020, z
if 'strap' in DO:
    # 黄带整条：顶上缝住的一折、人字、X、竖着的 BLACKSTEEL（字从下往上读），再接一组。墨印在纱上，磨掉的地方露黄
    w, h = 264, 2700; yy, xx = grid(h, w); g, z = weave(h, w, 8.); d = np.minimum(xx, w - 1 - xx); ink = np.zeros((h, w), np.float32); k = w / 100
    X = [[(8, 0), (50, 51.61), (92, 0), (92, 38.71), (50, 92.26), (8, 38.71)], [(8, 80.65), (50, 151.61), (92, 80.65), (92, 119.35), (62, 190.32), (92, 261.29), (92, 303.23), (50, 230.32), (8, 303.23), (8, 261.29), (38, 190.32), (8, 119.35)]]
    for y0 in (6, 1560): ink = np.maximum(ink, shape(h, w, [np.array(c) * k + [0, y0] for c in X], 2)); q = w * 2.35 / 419.25; ink = np.maximum(ink, shape(h, w, [np.c_[(np.array(c)[:, 1] - 14.3) * q * 1.18 + w / 2, y0 + 830 + 419.25 * q - np.array(c)[:, 0] * q] for c in WORD], 2))
    worn = noise(h, w, 90, o=3, gain=.6) * .45 + noise(h, w, 7, o=3, gain=.8) * .8; gone = step(1.25, 1.75, worn + (1 - z) * .55) * .62 + (1 - z) * .20; ink = np.clip(ink * (1 - gone), 0, 1); c = H('#d9cb35') * (1 + noise(h, w, 240) * .035)[..., None]; c = c * (1 - ink[..., None]) + H('#17181a') * ink[..., None] * (1 + z * .35)[..., None]; c = c * g[..., None]
    st = np.abs(d - 13) < 1.7; dash = (yy % 15) < 10; c = np.where((st & dash)[..., None], H('#f0e573') * (.92 + .10 * np.sin((yy % 15) / 10 * np.pi))[..., None], c); c *= np.where((np.abs(d - 13) < 3.4) & ~(st & dash), .86, 1.)[..., None]; c *= (1 - .42 * np.exp(-d / 4.5))[..., None]          # 缝线、织边
    fold = 1 + .10 * np.sin(yy / 330 + .5) + .05 * np.sin(yy / 120 + xx / 90) - .10 * step(.55, 1, xx / w) + .06 * np.exp(-((xx / w - .30) / .16) ** 2); dirt = 1 - .16 * step(.2, 1.8, noise(h, w, 120, o=4)); c = c * (fold * dirt)[..., None] * np.array([1., .985, .95]); fuzz = step(0, 2.2, d + noise(h, w, 3.) * .8); save('strap', np.dstack([c, fuzz]), 86)
if 'webbing' in DO:
    w, h = 96, 1100; yy, xx = grid(h, w); g, z = weave(h, w, 6.5, .22); d = np.minimum(xx, w - 1 - xx); c = H('#8f8a80') * g[..., None] * (1 + noise(h, w, 160) * .05)[..., None]; st = np.abs(d - 9) < 1.4; dash = (yy % 12) < 8; c = np.where((st & dash)[..., None], H('#b4aea2'), c); c *= np.where((np.abs(d - 9) < 2.8) & ~(st & dash), .82, 1.)[..., None]; c *= (1 - .45 * np.exp(-d / 3.2))[..., None] * (1 + .08 * np.sin(yy / 150) - .12 * step(.6, 1, xx / w))[..., None]
    b = h - 26 - yy; box = (np.abs(b - 60) < 62) & (d > 12); cross = np.minimum(np.abs((xx - w / 2) / (w / 2 - 14) * 58 - (b - 60)), np.abs((xx - w / 2) / (w / 2 - 14) * 58 + (b - 60))); hem = (np.minimum(np.abs(np.abs(b - 60) - 58), np.where(np.abs(b - 60) < 58, cross, 99)) < 2.0) & (d > 13); c = np.where((hem & ((yy + xx) % 11 < 7))[..., None], H('#c9c3b6'), c); c *= np.where(b < 126, 1.05, 1.)[..., None]; save('webbing', np.dstack([np.clip(c, 0, 1), step(0, 1.8, d)]), 88)
if 'foil' in DO:
    # 防伪贴：压着细纹的反光膜，六边形，中间 BS。颜色由网页给，跟着晃动变；这里给形状和压纹
    w, h = 208, 240; yy, xx = grid(h, w); hexa = lambda k: [[(w / 2 + k * w / 2 * x, h / 2 + k * w / np.sqrt(3) * y) for x, y in ((0, -1), (1, -.5), (1, .5), (0, 1), (-1, .5), (-1, -.5))]]; m = shape(h, w, hexa(.96)); k = 128 / 428; bs = shape(h, w, [c * k + [w / 2 - 64, h / 2 - 124.7 * k] for c in MARK]); r1 = shape(h, w, hexa(.88)) - shape(h, w, hexa(.84)); ang = np.arctan2(yy - h / 2, xx - w / 2); fine = .5 + .5 * np.sin(np.hypot(xx - w / 2, yy - h / 2) * 1.25 + np.sin(ang * 6) * 3.); Z = G(bs * 3 + r1 * 2, 1.1); gy, gx = np.gradient(Z); e = -(gx * .5 + gy * .8); white = np.clip(.16 * fine + e * .9 + bs * .30, 0, .9); black = np.clip(-e * .8 + (1 - bs) * .10 * (1 - fine) + r1 * .22, 0, .7); a = np.clip(white + black, 0, 1); save('foil', np.dstack([(white / np.maximum(white + black, 1e-4))[..., None].repeat(3, 2), a * m]), 90); save('foil-shape', np.dstack([np.ones((h, w, 3)), m]), 90)
if 'clip' in DO and (P / 'out/orgs/blacksteel/small/clip.png').exists():
    i = Image.open(P / 'out/orgs/blacksteel/small/clip.png'); i.resize((round(i.width * .72), round(i.height * .72)), 3).save(I / 'clip.webp', quality=92, method=6); print('clip', i.size)

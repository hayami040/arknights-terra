"""小件：白布名条三种（各有亮、选中后翻黑两色）、粗细两种针脚、名册的纸、封面、摊开的册子。先跑过 weave.py 的 tile 和 wide（要用布纹和布的颜色）。
用法：art/r.sh art/orgs/reunion/bits.py [strip] [stitch] [paper]      不写就全出，出 site/orgs/reunion/img/{strip-1..3,strip-dark-1..3,stitch-1,stitch-2,paper,photo,cover,book}.webp"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
from scipy import ndimage as N
R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'site/orgs/reunion/img'; O.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(R / 'art/orgs/reunion'))
from folds import creases, hexc, noise, ramp, slopes, soft, tide


def lit(T, k, sx=-.62, sy=-.62):
    T = np.float32(T); gx, gy = cv2.Sobel(T, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(T, cv2.CV_32F, 0, 1, ksize=3) / 8; return 1 + k * (gx * -sx + gy * -sy)


def save(name, C, A=None, q=92):
    a = np.uint8(np.clip(C, 0, 1) * 255 + .5); im = Image.fromarray(a) if A is None else Image.fromarray(np.dstack([a, np.uint8(np.clip(A, 0, 1) * 255 + .5)])); im.save(O / f'{name}.webp', quality=q, method=6); print(name, im.size, (O / f'{name}.webp').stat().st_size // 1024, 'KB')


want = lambda n: len(sys.argv) < 2 or n in sys.argv          # 只重出一部分：strip stitch paper
# 名条：220×64 的白布，左头压在头像底下，右头撕开；上下边是剪的，隔一段锁几针，和标志同一种缝法
yarn = cv2.resize(np.asarray(Image.open(O / 'weave.webp').convert('L')).astype(np.float32) / 255, (512, 512), interpolation=cv2.INTER_AREA)
K = 4; W, H, P = 220, 64, 8; w, h = (W + 2 * P) * K, (H + 2 * P) * K; yy, xx = np.mgrid[:h, :w].astype(np.float32)
for n in (1, 2, 3) if want('strip') else ():
    r = np.random.default_rng(60 + n); wob = lambda s, a: N.gaussian_filter1d(r.normal(size=max(w, h) + 60), s)[30:30 + max(w, h)] * a * s ** .5
    top, bot = P * K + wob(60, 1.6)[:w] + wob(4, .5)[:w], h - P * K + wob(60, 1.6)[:w] + wob(4, .5)[:w]; right = w - P * K - 8 * K + np.interp(np.arange(h), np.linspace(0, h, 9), r.uniform(-4, 5, 9) * K) + wob(5, 1.4)[:h]
    A = ramp(-1, 1, yy - top[None]) * ramp(-1, 1, bot[None] - yy) * ramp(-1, 1, right[:, None] - xx) * ramp(-1, 1, xx - P * K)
    line = N.gaussian_filter1d(r.normal(size=h), .9); line /= line.std(); far = N.gaussian_filter1d(r.uniform(size=h), 1.2) * 15 * K; th = (line[:, None] > .75) * (xx > right[:, None] - 4) * (xx < (right + far)[:, None]) * (yy > top[None] + 3) * (yy < bot[None] - 3); th = N.map_coordinates(th.astype(np.float32), [yy + 1.6 * np.sin(xx / 12 + yy * .1) * ramp(0, 30, xx - right[:, None]), xx], order=1); A = np.maximum(A, np.clip(th, 0, 1) * .9)
    cloth = N.map_coordinates(yarn, [(yy * .62 + 90 * n) % 511, (xx * .62 + 40 * n) % 511], order=1)          # 和旗同一种布，密一点
    T = cloth * 2.3 + noise(h, w, 170, 2, n + 20) * 11; edge = np.minimum(np.minimum(yy - top[None], bot[None] - yy), right[:, None] - xx); T += ramp(0, 7, edge) * 2.4
    tack = np.zeros((h, w), np.float32); pit = np.zeros((h, w), np.float32); free = A.copy()
    for side, brim in ((-1, top), (1, bot)):
        for back in (19, 28, 37, 92, 101, 156, 165):
            cx = w - (P + back + r.normal() * .8) * K; cy = brim[int(cx)]; q = [((cx - side * 1.3 * K * e) * 16, (cy + side * (4.4 if e > 0 else 5.2) * K * e + r.normal() * K * .3) * 16) for e in (1, -1)]; cv2.line(tack, *[tuple(np.int32(v)) for v in q], 1., 6, cv2.LINE_AA, 4); [cv2.circle(pit, tuple(np.int32(v)), int(1.1 * K * 16), 1., -1, cv2.LINE_AA, 4) for v in q]
            T -= 5 * np.exp(-np.hypot(xx - cx, yy - cy) / (4.5 * K))          # 线一勒，布往里陷
    tack = cv2.GaussianBlur(tack, (0, 0), .9); pit = cv2.GaussianBlur(pit, (0, 0), 2.2); T += tack * 2.2; A = np.maximum(A, np.maximum(tack, pit * .55 * (1 - A))); s = np.clip(lit(T, .16), .70, 1.18); stain = ramp(.7, 2.6, noise(h, w, 210, 4, n + 40))
    for name, c, d, g, t_ in ((f'strip-{n}', '#f3eee6', '#c9b49c', 1., '#e2d9c8'), (f'strip-dark-{n}', '#242226', '#3a2f2a', 1.5, '#d8cebd')):
        C = hexc(c)[None, None] * (1 - stain[..., None] * .30) + hexc(d) * stain[..., None] * .30; C = C * (1 - free[..., None]) + C * (1 - .45 * pit * (1 - tack))[..., None] * free[..., None]; out_ = (1 - free) * (1 - tack); C = C * (1 - out_[..., None]) + hexc('#3b1406') * out_[..., None]; C = C * (1 - tack[..., None]) + hexc(t_) * tack[..., None]; save(name, C * np.clip(1 + (s - 1) * g, .5, 1.7)[..., None] * (1 + noise(h, w, 9, 2, n + 50) * .008)[..., None], A)
# 针脚：一针一张，横着的。三股线拧成的一根，两头收细、扎进布里，勒出小坑，底下有影子
for n, (L, D) in enumerate(((17, 4.5), (10, 2.7)) if want('stitch') else (), 1):
    K2 = 8; w, h = round((L + 8) * K2), round((D + 8) * K2); yy, xx = np.mgrid[:h, :w].astype(np.float32); x, y = (xx - w / 2) / K2, (yy - h / 2) / K2; t = x / (L / 2); half = D / 2 * np.clip(1 - np.abs(t) ** 4.2, 0, 1) ** .6; body = ramp(-.14, .14, half - np.abs(y)) * (np.abs(t) < .995); v = y / np.maximum(half, .01); round_ = np.sqrt(np.clip(1 - v ** 2, 0, 1)); turn = (x / (D * .92) + np.arcsin(np.clip(v, -1, 1)) * .32) % 1; ply = np.sqrt(np.clip(1 - (2 * turn - 1) ** 2, 0, 1)); fuzz = noise(h, w, 5, 2, 70 + n, 5, .7)
    light = .50 + .36 * np.clip(round_ * .75 - v * .45, 0, 1) + .26 * (ply - .6) * (.35 + round_) + .03 * fuzz; light *= 1 - .55 * ramp(.62, 1.0, np.abs(t)); C = hexc('#fff8ec')[None, None] * np.clip(light * 1.12, 0, 1.03)[..., None]
    hole = np.exp(-(((np.abs(x) - L / 2 + .2) / 1.5) ** 2 + (y / (D * .46)) ** 2)) * .66; dent = np.exp(-(((np.abs(x) - L / 2) / 3.2) ** 2 + (y / (D * .95)) ** 2)) * .22; ys = y - 1.0; hs = D / 2 * np.clip(1 - np.abs((x - .6) / (L / 2 + .6)) ** 3, 0, 1) ** .6; shadow = ramp(-1.2, 1.0, hs - np.abs(ys)) * .50 * ramp(1.12, .85, np.abs((x - .5) / (L / 2))); under = np.maximum(np.maximum(hole, dent), shadow); A = body + under * (1 - body); save(f'stitch-{n}', C * (body / np.maximum(A, 1e-3))[..., None] + hexc('#3b1406') * (under * (1 - body) / np.maximum(A, 1e-3))[..., None], A, 95)
# 名册的纸：冷白的旧账本纸。远看是平的，靠近才有东西：纸浆的云絮、一根根纤维、揉过又压平的折面、翻页摸脏的角、一处水渍。两页一张，2 倍图。光从左上来
w, h = 2100, 1600; yy, xx = np.mgrid[:h, :w].astype(np.float32); r = np.random.default_rng(83); mid = w / 2; C = np.ones((h, w, 3), np.float32) * hexc('#e7edec')
C *= (1 + .0075 * noise(h, w, 34, 4, 82) + .006 * noise(h, w, 520, 2, 85))[..., None]                    # 云絮：迎着光看，纸浆有厚有薄
hair = {k: np.zeros((h, w), np.float32) for k in ('light', 'dark', 'blue')}
for n in range(15000):          # 纤维：又短又弯的细丝，多数只比纸亮一点或暗一点，少数是混进去的蓝丝、褐丝
    x, y, a, L = r.uniform(0, w), r.uniform(0, h), r.uniform(0, 6.28), r.uniform(7, 34); bend = r.normal() * .05; t = np.linspace(0, L, 6); q = np.stack([x + np.cumsum(np.cos(a + bend * t)) * L / 6, y + np.cumsum(np.sin(a + bend * t)) * L / 6], -1); k = 'light' if n % 2 else 'dark' if n % 90 else 'blue'; cv2.polylines(hair[k], [np.int32(q * 16)], False, float(r.uniform(.3, 1)), 1, cv2.LINE_AA, 4)
C *= (1 + .034 * hair['light'] - .042 * hair['dark'])[..., None]; C = C * (1 - .34 * hair['blue'][..., None]) + hexc('#6f8794') * .34 * hair['blue'][..., None]
# 折面：每页各揉过一点。凸的那道磨白，凹的那道存灰
items = []
for page in (0, 1):
    for n in range(13): items.append((page * mid + r.uniform(60, mid - 60), r.uniform(40, h - 40), r.uniform(0, 3.14), r.uniform(420, 1300), r.uniform(120, 300), r.choice((-1, 1)) * r.uniform(.012, .042)))          # 大的折面，长而缓
    for n in range(9): items.append((page * mid + r.uniform(60, mid - 60), r.uniform(40, h - 40), r.uniform(0, 3.14), r.uniform(120, 420), r.uniform(8, 22), r.choice((-1, 1)) * r.uniform(.05, .11)))          # 几道短而脆的
    out = 0 if page == 0 else w
    for n in range(8): cy = r.choice((r.uniform(0, 190), r.uniform(h - 260, h))); items.append((abs(out - r.uniform(10, 150)), cy, (.78 if (cy < h / 2) == (page == 0) else 2.36) + 1.57 * 0 + r.normal() * .35, r.uniform(110, 300), r.uniform(10, 46), r.choice((-1, 1)) * r.uniform(.05, .13)))          # 外侧的角捏得最多
T, crack = creases(h, w, items, 83, 9.); T += noise(h, w, 620, 2, 86) * 5.; sx, sy = slopes(T); gx, gy = slopes(noise(h, w, 2.0, 2, 81) * .22 + noise(h, w, 5.5, 2, 87) * .20)          # 后一样是纸面的细毛，很浅
# 书页拱着：左页往中缝落下去，背光；右页从中缝升起来，迎光
near = np.abs(xx - mid); page = np.where(xx < mid, 1, -1); roll = np.exp(-near / 58) * .30 + np.exp(-near / 210) * .085; sx += -page * roll * .9
light = 1 + .62 * sx + .60 * sy + .050 * (gx + gy); light *= 1 - .30 * np.exp(-near / 9) - .10 * np.exp(-near / 34)
C *= np.clip(np.where(light > 1, 1 + (light - 1) * .62, light), .55, 1.045)[..., None]; C *= (1 - .055 * crack * ramp(-.4, 1.2, noise(h, w, 24, 3, 88)))[..., None]
# 旧：边上一圈细细发黄，外侧下角是手指摸的灰，零星几点锈斑，左页下边一处水渍
rim = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); age = np.exp(-rim / 7) * .55 + np.exp(-rim / 46) * .30 * ramp(-1.4, 1.6, noise(h, w, 80, 4, 84)); C *= 1 - np.clip(age, 0, 1)[..., None] * np.array([.10, .145, .21], np.float32)
thumb = np.zeros((h, w), np.float32)
for cx, cy in ((36, h - 150), (70, h - 60), (w - 34, h - 190), (w - 80, h - 70), (w - 30, 210)): thumb += np.exp(-(((xx - cx) / 74) ** 2 + ((yy - cy) / 98) ** 2)) * ramp(-2.2, 2., noise(h, w, 34, 4, int(cx + cy)))
C *= 1 - np.clip(thumb, 0, 1)[..., None] * np.array([.075, .085, .10], np.float32)
for cx, cy, a, b, seed in ((250, h - 40, 300, 150, 61), (w - 260, h + 30, 230, 170, 71)): inside, line = tide(h, w, cx, cy, a, b, seed); C *= 1 - (inside * .018 + line * .075)[..., None] * np.array([.7, 1., 1.45], np.float32)
spots = np.zeros((h, w), np.float32)
for n in range(150): cx, cy = (r.uniform(0, w), r.uniform(0, h)) if n % 3 else (r.normal(w * .47, 90), r.normal(h * .86, 90)); cv2.circle(spots, (int(cx * 16), int(cy * 16)), int(r.uniform(.5, 2.2) * 16), float(r.uniform(.25, .9)), -1, cv2.LINE_AA, 4)
spots = cv2.GaussianBlur(spots, (0, 0), .9); C = C * (1 - .30 * spots[..., None]) + hexc('#a98a62') * .30 * spots[..., None]
# 纸的外形：边不是尺子画的，角磨圆了，右下角折过一只
wob = lambda n, seed, a: np.interp(np.arange(n), np.linspace(0, n, n // 36), np.random.default_rng(seed).normal(size=n // 36)) * a + np.interp(np.arange(n), np.linspace(0, n, n // 5), np.random.default_rng(seed + 1).normal(size=n // 5)) * a * .45
A = ramp(-.6, .6, xx - 1.6 - wob(h, 1, .75)[:, None]) * ramp(-.6, .6, w - 2.6 - wob(h, 3, .75)[:, None] - xx) * ramp(-.6, .6, yy - 1.6 - wob(w, 5, .6)[None]) * ramp(-.6, .6, h - 2.6 - wob(w, 7, .75)[None] - yy)
for cx, cy, R_ in ((0, 0, 13), (w, 0, 10), (0, h, 17)): dx, dy = R_ - np.abs(xx - cx), R_ - np.abs(yy - cy); A *= np.where((dx > 0) & (dy > 0), ramp(.7, -.7, np.hypot(dx, dy) - R_), 1)
ear = 58; d = ((xx - (w - ear)) + (yy - (h - ear * .86)) * 1.12) / np.hypot(1, 1.12) - ear * .33          # 折线：线外的那一角翻过来盖在纸上
A *= ramp(.7, -.7, d); mx, my = xx - 2 * d / np.hypot(1, 1.12), yy - 2 * d * 1.12 / np.hypot(1, 1.12); flap = ramp(-.6, .6, w - 4 + 2 * 0 - (xx - 2 * d / np.hypot(1, 1.12))) * ramp(-.6, .6, h - 4 - (yy - 2 * d * 1.12 / np.hypot(1, 1.12))) * ramp(.7, -.7, d) * (d > -ear)
cast = cv2.GaussianBlur(np.roll(flap, (-3, -5), (0, 1)), (0, 0), 5) * (1 - flap); C *= (1 - .26 * cast * ramp(1, -1, d))[..., None]; back_ = hexc('#dde3e1') * (1.0 - .10 * np.exp(d / 5) + .02 * noise(h, w, 9, 2, 97) - .03 * ramp(-ear * .5, -ear * .2, d))[..., None]; C = C * (1 - flap[..., None]) + back_ * flap[..., None]
paper, sheet = np.clip(C, 0, 1), A; save('paper', C, A, 90)
# 相纸和小卡：比账本纸白、滑，边上切口发暗，一个角翘着，几道细划痕。3 倍图
h, w = 480, 444; yy, xx = np.mgrid[:h, :w].astype(np.float32); C = np.ones((h, w, 3), np.float32) * hexc('#f6f4f0'); T, crack = creases(h, w, [(w - 26, h - 40, -.75, 150, 34, .15), (30, 24, 2.3, 90, 22, -.10), (w * .3, h * .93, .2, 170, 30, .08)], 5, 2.); sx, sy = slopes(T + noise(h, w, 240, 2, 6) * 2.2); C *= np.clip(1 + .75 * (sx * .62 + sy * .6), .8, 1.05)[..., None]; C *= (1 + .006 * noise(h, w, 2, 2, 7) + .010 * noise(h, w, 120, 3, 8) - .05 * crack)[..., None]; r = np.random.default_rng(9); scratch = np.zeros((h, w), np.float32)
for n in range(16): x, y, a, L = r.uniform(0, w), r.uniform(0, h), r.normal(.4, .5), r.uniform(20, 110); cv2.line(scratch, (int(x * 16), int(y * 16)), (int((x + np.cos(a) * L) * 16), int((y + np.sin(a) * L) * 16)), float(r.uniform(.3, 1)), 1, cv2.LINE_AA, 4)
rim = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); C *= (1 - .035 * scratch)[..., None]; C *= 1 - (np.exp(-rim / 1.6) * .16 + np.exp(-rim / 22) * .05 * ramp(-1, 1.5, noise(h, w, 40, 3, 10)))[..., None] * np.array([.8, 1., 1.3], np.float32); save('photo', C, None, 90)
# 封面：和旗同一块橘红布，绷在硬板上，正中缝一枚标志
flat = np.load(R / 'out/orgs/reunion/wide_bare.npy').astype(np.float32) / 255
def board(h, w, x, y, z=1.):          # 从旗上裁一块布，打上布纹的光
    c = cv2.resize(flat[y:y + int(h * z), x:x + int(w * z)], (w, h), interpolation=cv2.INTER_AREA if z > 1 else cv2.INTER_CUBIC); yy, xx = np.mgrid[:h, :w].astype(np.float32); return c * np.clip(lit(N.map_coordinates(yarn, [(yy * 1.05) % 511, (xx * 1.05) % 511], order=1), 1.2), .6, 1.3)[..., None]
h, w = 1600, 1050; yy, xx = np.mgrid[:h, :w].astype(np.float32); C = board(h, w, 1100, 60) * .93; m = json.load(open(R / 'art/orgs/reunion/mark.json')); s = 720 / m['height']; at = [(w - m['width'] * s) / 2, 440]; mask = np.zeros((h, w), np.uint8); cv2.fillPoly(mask, [np.int32((np.array([list(map(float, p.split())) for p in q.rstrip('Z').split('L')]) * s + at) * 16) for q in m['d'].split('M')[1:]], 255, cv2.LINE_AA, 4); mask = mask / 255.; mask = ramp(.35, .65, cv2.GaussianBlur(mask, (0, 0), 1.6) + .05 * noise(h, w, 6, 2, 91)); shade = lit(cv2.GaussianBlur(mask, (0, 0), 1.6) * 5 + N.map_coordinates(yarn, [(yy * .95) % 511, (xx * .95) % 511], order=1) * 1.6, .35); under = np.clip(cv2.GaussianBlur(np.roll(mask, (5, 4), (0, 1)), (0, 0), 4) * (1 - mask), 0, 1)
edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)); C = C * (1 - .45 * under)[..., None] * (1 - mask[..., None]) + hexc('#ece5d9') * (mask * np.clip(shade, .7, 1.12))[..., None]; C *= (1 - .30 * np.exp(-edge / 9) - .10 * np.exp(-edge / 60))[..., None] * (1 - .28 * np.exp(-((xx - 46) / 9.) ** 2) + .08 * np.exp(-((xx - 58) / 7.) ** 2))[..., None]; worn = ramp(.4, 1.8, noise(h, w, 60, 4, 92) + 2.2 * np.exp(-edge / 10)); C = C * (1 - .30 * (worn * np.exp(-edge / 14))[..., None]) + hexc('#f3b98f') * .30 * (worn * np.exp(-edge / 14))[..., None]; save('cover', C, None, 88)
# 摊开的册子：封面的硬板比纸大一圈，两边露出一叠纸的边，中缝穿着线。四周留 14 像素（2 倍图 28）
M = 28; H2, W2 = 1600 + 2 * M, 2100 + 2 * M; yy, xx = np.mgrid[:H2, :W2].astype(np.float32); C = np.zeros((H2, W2, 3), np.float32); A = np.zeros((H2, W2), np.float32); rim = 15; inner = np.minimum(np.minimum(xx - M + rim, W2 - 1 - M + rim - xx), np.minimum(yy - M + rim, H2 - 1 - M + rim - yy)); A = ramp(-.6, .6, inner - 1); b = board(H2 // 2 + 1, W2 // 2 + 1, 300, 60, 1.); b = cv2.resize(b, (W2, H2), interpolation=cv2.INTER_CUBIC); C = b * .80 * (1 - .45 * np.exp(-np.maximum(inner, 0) / 2.5) - .30 * ramp(rim - 7, rim, inner))[..., None]
r = np.random.default_rng(95)
for i in range(6, 0, -1):          # 底下的纸，一张比一张往外错一点，长短不齐
    ox = i * 1.7 + r.normal() * .4; oy = i * 1.2 + r.normal() * .5; g = .90 + .08 * (6 - i) / 6 + r.normal() * .02; y0, y1, x0, x1 = M + 2, M + 1600 + oy, M - ox, M + 2100 + ox; inside = ramp(-.5, .5, np.minimum(np.minimum(yy - y0, y1 - yy), np.minimum(xx - x0, x1 - xx))); line = np.exp(-np.maximum(np.minimum(y1 - yy, np.minimum(xx - x0, x1 - xx)), 0) / .8); C = C * (1 - inside[..., None]) + (hexc('#dfe4e1') * g * (1 - .42 * line)[..., None]) * inside[..., None]
top = np.zeros((H2, W2), np.float32); top[M:M + 1600, M:M + 2100] = sheet; under = np.zeros((H2, W2, 3), np.float32); under[M:M + 1600, M:M + 2100] = paper[::-1] * .93; drop = cv2.GaussianBlur(np.roll(top, (3, 3), (0, 1)), (0, 0), 3.); hole = np.zeros((H2, W2), np.float32); hole[M:M + 1600, M:M + 2100] = 1; C = C * (1 - hole[..., None]) + under * (1 - .42 * drop[..., None]) * hole[..., None]; up = np.zeros_like(under); up[M:M + 1600, M:M + 2100] = paper; C = C * (1 - top[..., None]) + up * top[..., None]; mid = W2 / 2
for i in range(5):          # 中缝的装订线：五段，两头扎进纸里
    y0, y1 = M + 120 + i * 288, M + 120 + i * 288 + 208; t = (yy - (y0 + y1) / 2) / ((y1 - y0) / 2); body = ramp(-.8, .8, 3.3 * np.clip(1 - np.abs(t) ** 14, 0, 1) - np.abs(xx - mid - 1.1 * np.sin(yy / 47 + i))) * (np.abs(t) < 1); v = (xx - mid) / 3.3; twist = np.sin((yy / 7.5 + v * .8) * np.pi); hole = np.exp(-(((np.abs(t) - 1) * (y1 - y0) / 2) / 4) ** 2 - ((xx - mid) / 4.) ** 2) * .8; sh = ramp(-3, 2, 4 - np.abs(xx - mid - 4)) * (np.abs(t) < 1) * .28; C *= (1 - np.maximum(hole, sh) * (1 - body))[..., None]; C = C * (1 - body[..., None]) + hexc('#f6f1e6') * (np.clip(.80 - .18 * v + .12 * twist, .4, 1.05) * body)[..., None]
save('book', C, A, 88)


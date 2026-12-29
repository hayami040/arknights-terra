"""布的贴图，不带光影（光影由网页按布的朝向实时算）：颜色和破边、高低、布纹。
用法：art/r.sh art/orgs/reunion/weave.py wide|tall|tile      出 site/orgs/reunion/img/{wide,tall}-{cloth,relief,wrinkle}.webp；tile 出 weave.webp（能无缝平铺的布纹）
单位是设计稿的像素（窗口高 900；竖窗是宽 820 的稿）"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
from scipy import ndimage as N
R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'out/orgs/reunion'; I = R / 'site/orgs/reunion/img'; kind = sys.argv[1]
sys.path.insert(0, str(R / 'art/orgs/reunion'))
from folds import creases, hexc, ramp, slopes, soft, tide
from folds import noise as noise_
def save(name, a, q=90, **k): Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + .5)).save(I / f'{name}.webp', quality=q, method=6, **k); print(name, a.shape[1], a.shape[0], (I / f'{name}.webp').stat().st_size // 1024, 'KB')

if kind == 'tile':          # 平纹：经线纬线一上一下。1024 像素里 80 根，网页上一根约 2.4 设计像素；每根粗细、松紧不同，两股拧着，线和线之间有缝。每根线颜色深浅由网页按线号算，所以整面旗没有两块一样
    S, T = 1024, 80; r = np.random.default_rng(7); yy, xx = np.mgrid[:S, :S].astype(np.float32); per = lambda n, s: N.gaussian_filter1d(r.normal(size=n), s, mode='wrap') / np.sqrt(1 / (2 * s * np.pi ** .5)); g2 = lambda a, *s: N.gaussian_filter(a, s, mode='wrap')
    def threads(u, v, axis):          # u 横过线的方向，v 顺着线
        vi = v.astype(int) % S; wob = np.stack([per(S, 52) for _ in range(T)]); k = np.floor(u / S * T).astype(int) % T; c = (u / S * T) % 1 - .5 - .09 * wob[k, vi]; fat = np.stack([1 + .13 * r.normal() + .12 * per(S, 60) + .17 * np.clip(per(S, 20) - 1.5, 0, 3) for _ in range(T)])[k, vi]; q = np.clip(c / (.545 * fat), -1, 1); body = np.sqrt(1 - q ** 2); turn = (v / S * T * .62 + q * .42 + r.uniform(size=T)[k]) % 1; ply = np.sqrt(np.clip(1 - (2 * turn - 1) ** 2, 0, 1)); fib = r.normal(size=(S, S)); fib = g2(fib, *((5, .6) if axis else (.6, 5))); return k, body * fat, ply, fib / fib.std()
    ki, a, pa, fa = threads(xx, yy, 1); kj, b, pb, fb = threads(yy, xx, 0); up = np.cos(np.pi * (yy / S * T - .5)) * np.where(ki % 2, 1, -1); up2 = -np.cos(np.pi * (xx / S * T - .5)) * np.where(kj % 2, 1, -1)
    A, B = a * (.60 + .40 * up) + (.10 * (pa - .7) + .045 * fa) * (a > 0), b * (.60 + .40 * up2) + (.10 * (pb - .7) + .045 * fb) * (b > 0); h = np.maximum(A, B); h = np.where(np.maximum(a, b) < .30, h * .5, h); big = g2(h, 18, 18); h = g2(h, .75, .75) - big * .85; h = (h - np.percentile(h, .5)) / (np.percentile(h, 99.5) - np.percentile(h, .5)); save('weave', h, 88); sys.exit()

FORM = {'wide': dict(size=(1476, 860), mark=(62, 78, 236), word=(62, 654, 236)), 'tall': dict(size=(772, 1140), mark=(26, 30, 104), word=(154, 186, 214))}[kind]
K = 2; W, H = FORM['size']; w, h = W * K, H * K; rng = np.random.default_rng(31 if kind == 'wide' else 32); yy, xx = np.mgrid[:h, :w].astype(np.float32); X, Y = xx / K, yy / K
def noise(size, o=4, seed=0, sx=1., sy=1.):          # size 是设计像素
    r = np.random.default_rng(seed); t = np.zeros((h, w), np.float32); a = 1.; size *= K
    for i in range(o): n = r.normal(size=(max(4, int(h / size / sy) + 3), max(4, int(w / size / sx) + 3))).astype(np.float32); t += a * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC); size /= 2; a *= .55
    return t / t.std()
line = lambda n, s, seed: (lambda q: q / q.std())(N.gaussian_filter1d(np.random.default_rng(seed).normal(size=n), s * K))

# ---------- 标志和四个字：剪出来的白布，边上松了线 ----------
m = json.load(open(R / 'art/orgs/reunion/mark.json')); mx, my, mw = FORM['mark']; k = mw / m['width']; rings = [np.array([list(map(float, p.split())) for p in q.rstrip('Z').split('L')]) * k + [mx, my] for q in m['d'].split('M')[1:]]; SS = 3
canvas = np.zeros((h * SS, w * SS), np.uint8); cv2.fillPoly(canvas, [np.int32(r * K * SS * 16) for r in rings], 255, cv2.LINE_8, 4); mark = cv2.resize(canvas, (w, h), interpolation=cv2.INTER_AREA) / 255.
word = cv2.imread(str(O / 'word.png'), 0); wx, wy, ww = FORM['word']; q = ww * K / word.shape[1]; word = cv2.resize(word, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) / 255.; letters = np.zeros((h, w), np.float32); letters[int(wy * K):int(wy * K) + word.shape[0], int(wx * K):int(wx * K) + word.shape[1]] = word
raw = np.maximum(mark, letters).astype(np.float32); near = cv2.GaussianBlur(raw, (0, 0), .8 * K); solid = cv2.distanceTransform(np.uint8(mark > .5), cv2.DIST_L2, 5) / K; weft = N.gaussian_filter1d(np.random.default_rng(3).normal(size=h), .55 * K); weft /= weft.std(); warp = N.gaussian_filter1d(np.random.default_rng(4).normal(size=w), .55 * K); warp /= warp.std()
loose = np.where(letters > 0, .35, 1) * ramp(.02, .3, near); patch = soft(.38, .62, near + loose * (.13 * np.maximum(weft[:, None], 0) - .07 * np.maximum(warp[None], 0) + .05 * noise(3, 2, 5)))
# 一针一针锁在布上：标志大块的边上，每隔一小段一针，横跨在边上。线和白布一个颜色，靠高低和两头的小坑看出来
sew = np.zeros((h, w), np.float32); pits = np.zeros((h, w), np.float32)
for r in rings:
    seg = np.linalg.norm(np.roll(r, -1, 0) - r, axis=1); total = seg.sum(); area = abs(np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1])) / 2
    if area < 900 * (mw / 236) ** 2: continue
    big = cv2.contourArea(np.float32(r)); at = np.cumsum(np.r_[0, seg]); pitch = 8.4 if kind == 'wide' else 6.4
    for d in np.arange(pitch / 2, total, pitch):
        i = min(len(r) - 1, np.searchsorted(at, d) - 1); p, q2 = r[i], r[(i + 1) % len(r)]; t = (d - at[i]) / max(seg[i], 1e-6); c = p + (q2 - p) * t; dirn = (q2 - p) / max(seg[i], 1e-6); nrm = np.array([-dirn[1], dirn[0]]); reach = [solid[int(np.clip((c + e * nrm * 4.5)[1] * K, 0, h - 1)), int(np.clip((c + e * nrm * 4.5)[0] * K, 0, w - 1))] for e in (1, -1)]
        if max(reach) < 3.2 * mw / 236: continue          # 太细的地方不锁边
        tilt = nrm * 1. + dirn * .42 + rng.normal(size=2) * .12; tilt /= np.linalg.norm(tilt); L = 3.5 * rng.uniform(.85, 1.2); a, b = c - tilt * L, c + tilt * L
        cv2.line(sew, *[tuple(np.int32(v * K * 16)) for v in (a, b)], 1., 2 if kind == 'wide' else 1, cv2.LINE_AA, 4)
        for v in (a, b): cv2.circle(pits, tuple(np.int32(v * K * 16)), int(.7 * K * 16), 1., -1, cv2.LINE_AA, 4)
sew = cv2.GaussianBlur(sew, (0, 0), .28 * K); pits = cv2.GaussianBlur(pits, (0, 0), .5 * K)

# ---------- 旗梢：撕破、起毛 ----------
keepout = [(490, 750)] if kind == 'wide' else [(640, 720)]          # 这几行的名条靠近旗梢，不撕进去
edge = 12 + 7 * np.abs(line(h, 34, 41)) + 5 * np.maximum(line(h, 9, 42), 0) + 1.6 * line(h, 1.2, 43); right = W - 1 - edge
cut = ramp(-.6, .6, right[:, None] - X); hair = np.zeros((h, w), np.float32); tears = []
for n in range(13 if kind == 'wide' else 11):          # 顺着纬线撕开的口子：里头一道细缝，到边上张开，两边有断掉的短线头
    y0 = rng.uniform(.03, .97) * H; deep = rng.choice((rng.uniform(26, 60), rng.uniform(80, 150)), p=(.6, .4)) * (1 if kind == 'wide' else .7)
    if any(a < y0 < b for a, b in keepout): deep = min(deep, 30)
    if any(abs(y0 - q) < 26 for q, _ in tears): continue
    tears.append((y0, deep)); base = right[int(y0 * K)]; t = ramp(0, 1, (X - (base - deep)) / deep); c = y0 + 3.2 * line(w, 22, 60 + n)[None] * t + .9 * line(w, 3, 80 + n)[None]; gap = (.55 + .5 * ramp(0, .15, t) + rng.uniform(2.4, 6) * t ** 1.8) * (t > 0) * (1 + .16 * line(w, 5, 110 + n)[None]); fr = np.maximum(line(w, .8, 100 + n)[None] - .9, 0) * 1.5 * t; cut *= 1 - ramp(-.5, .5, gap - fr - np.abs(Y - c)) * (t > 0)
top = 1.2 + .5 * line(w, 60, 44); bottom = 1.2 + .5 * line(w, 60, 45); cut *= ramp(-.5, .5, Y - top[None]) * ramp(-.5, .5, H - 1 - bottom[None] - Y) * ramp(0, .8, X)
fray = line(h, .45, 46); length = np.abs(line(h, 1.1, 47)) * 9 + 14 * (line(h, .8, 48) > 2.0); th = (fray[:, None] > 1.15) * (X > right[:, None] - 1.5) * (X < np.minimum(right + length, W - 2)[:, None]); hair = N.map_coordinates(th.astype(np.float32), [yy + K * 1.5 * np.sin(X / 7 + Y * .06) * ramp(0, 16, X - right[:, None]), xx], order=1); hair = np.clip(cv2.GaussianBlur(hair, (0, 0), .35 * K) * 1.5, 0, 1); cut = np.maximum(cut, hair * .9)

# ---------- 颜色：三幅布拼的，晒过、脏过、叠过 ----------
seams = [286, 574] if kind == 'wide' else [380, 760]; C = np.ones((h, w, 3), np.float32) * hexc('#e0591b'); tone = [1.0, .955, 1.025]
bands = np.zeros((h, w), np.float32)
for i, v in enumerate(tone): lo, hi = ([0] + seams)[i], (seams + [H])[i]; bands += v * ((Y >= lo) & (Y < hi))
C *= bands[..., None]; C *= (1 + .018 * noise(420, 2, 21) + .013 * noise(26, 3, 22) + .012 * noise(2.2, 2, 29))[..., None]; slub = noise(3.0, 2, 23, 14, .4) * .5 + noise(3.0, 2, 24, .4, 14) * .4
sun = soft(.1, 1.5, noise(520, 3, 25) * .6 + (X / W - .45) * 1.2 + (.45 - Y / H) * .7); C = C * (1 - .16 * sun[..., None]) + hexc('#f0813a') * .16 * sun[..., None]          # 晒褪的地方偏黄
soot = ramp(.6, 2.4, noise(300, 5, 26) + 1.1 * np.exp(-X / 90) + .9 * np.exp(-(H - Y) / 80)); C *= 1 - soot[..., None] * .26 * np.array([.62, .92, 1.])          # 灰：杆边、下沿重
for n, (cx, cy, rx, ry) in enumerate(((.60, .97, 150, 74), (.93, .30, 74, 120), (.36, -.02, 190, 60)) if kind == 'wide' else ((.62, .985, 130, 80), (.9, .22, 70, 120))): inside, edge_ = tide(h, w, cx * w, cy * h, rx * K, ry * K, 130 + n); C *= 1 - (inside * .045 + edge_ * .15)[..., None] * np.array([.75, 1., 1.05], np.float32)          # 水渍：雪化在上面，干了留一圈
for n in range(170 if kind == 'wide' else 130): x0, y0, rad = rng.uniform(0, w), rng.beta(1.6, 1) * h, rng.uniform(.4, 1.5) ** 1.6 * K; cv2.circle(C, (int(x0 * 16), int(y0 * 16)), int(rad * 16), tuple(float(v) for v in hexc('#8a3410') * rng.uniform(.8, 1.15)), -1, cv2.LINE_AA, 4) if rng.random() < .5 else None          # 溅上的泥点
crease = np.zeros((h, w), np.float32); lines = [(0, W * f) for f in ((.27, .52, .77) if kind == 'wide' else (.5,))] + [(1, H * f) for f in ((.5,) if kind == 'wide' else (.34, .67))]
for n, (axis, c) in enumerate(lines): dist = (X - c - 1.6 * line(h, 40, 50 + n)[:, None]) if axis == 0 else (Y - c - 1.6 * line(w, 40, 50 + n)[None]); crease += np.exp(-(dist / 1.7) ** 2) * ramp(-1.5, .8, noise(70, 3, 55 + n))
C = C * (1 - .16 * crease[..., None]) + hexc('#f2904e') * .16 * crease[..., None]          # 叠起来揣着，折痕上磨白
hem = np.minimum(np.minimum(Y, H - 1 - Y), X * .72); fold = ramp(12.6, 11.4, hem); ridge = np.exp(-((hem - 12.6) / 1.0) ** 2); seam = sum(ramp(5.6, 4.6, np.abs(Y - s)) for s in seams); seamline = sum(np.exp(-((np.abs(Y - s) - 5.4) / .8) ** 2) for s in seams)
C *= (1 - .08 * fold - .16 * ridge - .07 * seam - .26 * seamline)[..., None]
# 锁边、接缝上的线：和布同色，只是一排小坑
run_ = lambda along, across: np.exp(-(across / .8) ** 2) * ramp(.1, .55, np.sin(along * 2 * np.pi / 6.2)); hemrun = run_(X, np.minimum(np.abs(Y - 9.6), np.abs(H - 1 - Y - 9.6))) + run_(Y, X * .72 - 9.6) + sum(run_(X, np.abs(Y - s) - 3.2) for s in seams); C *= (1 - .24 * hemrun)[..., None]
# 绑绳穿过的扣眼：一圈旧铁
ring = np.zeros((h, w), np.float32); eye = np.zeros((h, w), np.float32)
for t in (.016, .5, .984): d = np.hypot(X - 11.5, Y - np.clip(t * H, 10, H - 11)); ring = np.maximum(ring, ramp(1., -.2, np.abs(d - 5.6) - 1.7)); eye = np.maximum(eye, ramp(.4, -.4, d - 3.6))
bare = C.copy(); white = hexc('#eee8dd') * (1 + .016 * noise(90, 4, 31) + .018 * slub)[..., None]; dirt = ramp(.5, 2.4, noise(64, 5, 33) + .5 * ramp(my + 300, my + 560, Y)); white = white * (1 - (.17 * dirt)[..., None] * np.array([.72, .92, 1.12])); damp = np.exp(-((patch - .5) / .3) ** 2); white *= (1 - .10 * damp)[..., None]
under = np.clip(cv2.GaussianBlur(np.roll(patch, (int(1.6 * K), int(1.3 * K)), (0, 1)), (0, 0), 1.5 * K), 0, 1) * (1 - patch); C = C * (1 - .42 * under[..., None]); C = C * (1 - patch[..., None]) + white * patch[..., None]
thread = hexc('#e4dccb'); C = C * (1 - .55 * (pits * (1 - sew))[..., None]); C = C * (1 - sew[..., None]) + thread * sew[..., None]
for A in (C, bare): A[:] = A * (1 - ring[..., None]) + hexc('#6b6258') * ring[..., None]; A[:] = A * (1 - eye[..., None]) + hexc('#140d0a') * eye[..., None]
save(f'{kind}-cloth', np.dstack([C, cut]), 90, alpha_quality=92, exact=True)
# ---------- 高低 ----------
T = .34 + .030 * slub + .012 * noise(9, 3, 40) + .085 * fold + .15 * seam - .13 * hemrun + .02 * crease + .16 * cv2.GaussianBlur(patch, (0, 0), .45 * K) + .15 * sew - .14 * pits * (1 - sew) + .22 * ring - .2 * eye + .035 * noise(46, 3, 47, 1.6, .8)
save(f'{kind}-relief', cv2.GaussianBlur(T, (0, 0), .3 * K), 90)
# ---------- 小皱：大褶之间的，跟着布一起动。存成朝向（横、竖）和沟里的暗，1 倍图就够 ----------
gy_, gx_ = np.mgrid[:H, :W].astype(np.float32); r2 = np.random.default_rng(77); items = []
for n in range(150 if kind == 'wide' else 120):          # 揉出来的：旗梢和杆边多，中间少
    x0 = r2.choice((r2.uniform(0, W), W - np.abs(r2.normal(0, W * .16)), np.abs(r2.normal(0, W * .07))), p=(.52, .34, .14)); items.append((x0, r2.uniform(0, H), r2.normal(.42, .55) if r2.random() < .7 else r2.uniform(0, 3.14), r2.uniform(50, 330), r2.uniform(7, 34), r2.choice((-1, 1)) * r2.uniform(.05, .20)))
for axis, c in lines: items += [((c, H * f, np.pi / 2) if axis == 0 else (W * f, c, 0.)) + (((H if axis == 0 else W) * .42), 13, .17 * r2.uniform(.7, 1.2)) for f in (.18, .5, .82)]          # 叠过的折痕：凸出来一道棱
V, _ = creases(H, W, items, 78, 7., .55); V += noise_(H, W, 44, 3, 79) * .42 + noise_(H, W, 15, 2, 80, 1.6, .8) * .13
def gather(along, away, n, reach, push):          # 线一勒，布挤出一排小褶，离开缝线就散
    wave = np.sin(along / 7.4 * np.pi + 2.2 * np.interp(along.ravel(), np.linspace(0, along.max() + 1, 60), r2.normal(size=60)).reshape(along.shape)); return push * wave * np.exp(-np.maximum(away, 0) / reach) * ramp(-1.3, .8, noise_(H, W, 90, 2, 300 + n))
V += gather(gx_, np.abs(gy_ - 13), 1, 15, .62) + gather(gx_, np.abs(H - 14 - gy_), 2, 15, .62) + gather(gy_, np.abs(gx_ - 17), 3, 17, .7)
for n, s_ in enumerate(seams): V += gather(gx_, np.abs(gy_ - s_) - 4, 4 + n, 13, .55)
near_ = cv2.resize(cv2.GaussianBlur(patch, (0, 0), 1.2 * K), (W, H), interpolation=cv2.INTER_AREA); away = cv2.distanceTransform(np.uint8(near_ < .5), cv2.DIST_L2, 5); V += np.exp(-away / 9) * (near_ < .5) * .85 * noise_(H, W, 13, 2, 310) - .5 * np.exp(-(away / 3.2) ** 2)          # 白布缝得紧，四周的布被拽皱
for t in (.016, .5, .984):          # 绑绳那三处：褶从扣眼往外散
    cy = np.clip(t * H, 10, H - 11); ang = np.arctan2(gy_ - cy, gx_ - 6); far = np.hypot(gx_ - 6, gy_ - cy); V += np.sin(ang * 13 + 1.3 * np.sin(ang * 3.1 + t * 9)) * 2.1 * soft(8, 34, far) * np.exp(-far / 95)
sx_, sy_ = slopes(V); pit_ = np.clip(1 - np.clip(cv2.GaussianBlur(V, (0, 0), 9) - V, 0, 3) * .20, 0, 1); im = np.dstack([np.clip(sx_ / .9 + .5, 0, 1), np.clip(sy_ / .9 + .5, 0, 1), pit_]); save(f'{kind}-wrinkle', im, 96)
print('小皱的坡度', np.abs(sx_).std().round(3), np.percentile(np.abs(sy_), 99).round(3)); np.save(O / f'{kind}_bare.npy', np.uint8(np.clip(bare, 0, 1) * 255))

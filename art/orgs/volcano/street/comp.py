"""把天、云、火山烟、街、喷泉合成一张，调色。用法：art/r.sh art/orgs/volcano/street/comp.py day|dusk 街.png 输出.png [--bare 不画喷泉] [--on 全亮的街.png 名字,名字]
--on：牌子全灭的那张当底，把点到的几块从全亮的那张里取出来，边上化开
天是算的渐变加几缕高云；喷泉是一颗颗水珠按抛物线落下来攒的。"""
import sys, json, pathlib, cv2, numpy as np
which, src, out = sys.argv[1:4]; O = pathlib.Path(__file__).resolve().parents[4] / 'out/orgs/volcano/street'; day = which == 'day'
def load(p):
    a = cv2.imread(str(p), cv2.IMREAD_UNCHANGED); a = a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255); return a[..., [2, 1, 0, 3]]
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; S = load(src); ON = sys.argv[sys.argv.index('--on') + 1:][:2] if '--on' in sys.argv else None; h, w = S.shape[:2]; k = w / 1440; lum = lambda q: q @ np.array([.2126, .7152, .0722], np.float32); G = lambda q, s: cv2.GaussianBlur(q, (0, 0), s * k)
y, x = np.mgrid[:h, :w].astype(np.float32); u, v = x / k, y / k
def ramp(t, *st):
    P = [p for p, _ in st]; C = np.array([hx(c) for _, c in st]); return np.stack([np.interp(t, P, C[:, i]) for i in range(3)], -1).astype(np.float32)
def fbm(seed, sx, sy, oct=6, rough=.55, warp=0):
    """横着拉长的云丝用的噪声；sx、sy 是一团多宽多高（1440 宽里的像素）"""
    rng = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); t = 0; dx = dy = 0
    if warp: q = np.random.default_rng(seed + 99).normal(0, 1, (8, 12)).astype(np.float32); dy = cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC) * warp
    for o in range(oct): f = 2 ** o; n = rng.normal(0, 1, (int(900 / sy * f) + 4, int(1440 / sx * f) + 4)).astype(np.float32); m = cv2.remap(n, (u / sx * f + 1).astype(np.float32), ((v + dy) / sy * f + 1).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); a += m * rough ** o; t += rough ** (2 * o)
    return a / t ** .5
ss = lambda a, b, q: (lambda t: t * t * (3 - 2 * t))(np.clip((q - a) / (b - a), 0, 1)); over = lambda b, c, a: b * (1 - a[..., None]) + c * a[..., None]
sky = ramp(v / 360, (0, '#2f74d8'), (.35, '#4e93e8'), (.70, '#8cc0f3'), (1, '#d5ebf9')) if day else ramp(v / 360, (0, '#3b2a78'), (.30, '#7a4aa3'), (.58, '#c667ab'), (.82, '#f58fb0'), (1, '#ffc3ae'))
if day: c = fbm(5, 420, 70, 7, .62, 7); a = ss(.35, 2.4, c) * .42 * ss(330, 180, v); sky = over(sky, np.broadcast_to(hx('#f4f9ff'), sky.shape), a)
else:
    d = np.hypot((u - 940) / 620, (v - 330) / 330)[..., None]; sky = sky + np.exp(-d * d * 2.2) * np.array([.26, .12, .06], np.float32)
    for seed, sx, sy, lo, hi, dark, lite, amt in ((11, 300, 62, -.1, 1.5, '#6a3d95', '#ff9dbb', .62), (12, 170, 30, .2, 1.7, '#7d459b', '#ffb3b8', .70), (17, 90, 17, .5, 1.9, '#8f4f9f', '#ffc2bd', .50)):
        c = fbm(seed, sx, sy, 7, .60, 6); a = ss(lo, hi, c) * amt * ss(350, 270, v); under = ss(-.5, 1.1, c - np.roll(c, int(9 * k), 0) + .25)[..., None]; near = np.clip(1.35 - d * .62, .12, 1); sky = over(sky, hx(dark) * (1 - under * near) + hx(lite) * under * near, a)
def put(sky, name, dim=1., lift=0.):
    f = O / name
    if not f.exists(): print('没有', name); return sky
    c = load(f); c = cv2.resize(c, (w, round(c.shape[0] * w / c.shape[1])), interpolation=cv2.INTER_AREA if c.shape[1] > w else cv2.INTER_CUBIC); H = min(h, c.shape[0]); q = sky.copy(); q[:H] = over(q[:H], np.clip(c[:H, :, :3], 0, 1) * dim + lift, np.clip(c[:H, :, 3], 0, 1)); return q
if ON:
    L = load(ON[0]); seats = json.load(open(pathlib.Path(__file__).parent / 'seats.json')); M = np.zeros((h, w), np.float32)
    for n in ON[1].split(','): (px, py), r, hw = seats[n]['at'], seats[n]['r'], seats[n]['w'] / 2; a = np.hypot(np.maximum(np.abs(u - px) - max(r, hw), 0), np.maximum(np.maximum(py - r - v, v - py - r - 48), 0)); M = np.maximum(M, ss(40, 8, a))
    S = S + (L - S) * M[..., None]
sky = put(sky, f'sky_cum_{which}.png'); 
img = put(sky, f'sky_plume_{which}.png')
if not day and (O / 'sheep.png').exists():
    A = load(O / 'sheep.png'); m = A.shape[0]
    for i, (sx, sy, size) in enumerate(((742, 92, 30), (838, 168, 19), (996, 52, 23), (1068, 246, 15), (318, 116, 22), (468, 78, 15), (886, 36, 14), (1190, 66, 17), (690, 44, 13), (1322, 122, 19))):
        q = A[:, (i % 3) * m:(i % 3 + 1) * m]; q = q[:, ::-1] if i % 2 else q; n = max(4, round(size * k)); q = cv2.resize(q, (n, n), interpolation=cv2.INTER_AREA); x0, y0 = round(sx * k - n / 2), round(sy * k - n / 2); part = img[y0:y0 + n, x0:x0 + n]; img[y0:y0 + n, x0:x0 + n] = over(part, q[..., :3] * .86 + np.array([.13, .05, .10], np.float32), np.clip(q[..., 3], 0, 1))
if not day: e = np.exp(-(((u - 943) / 60) ** 2 + ((v - 238) / 62) ** 2)) * (v < 300); img = img + e[..., None] * np.array([.50, .20, .16], np.float32)
img = over(img, S[..., :3], S[..., 3])
def fountain(img):
    """水柱：从 (478, 500) 往上喷，一颗颗水珠；越高越散，落回池里溅一圈"""
    rng = np.random.default_rng(1); n = 260000; f = 1247; Y0 = 75.5; X0 = -14.6; vz = np.where(rng.random(n) < .62, 16.9 - np.abs(rng.normal(0, 1.5, n)), rng.uniform(6, 15, n)); vx = rng.normal(0, .27, n) * (1. + (16.9 - np.clip(vz, 0, 16.9)) * .16); T = 2 * vz / 9.8; t = rng.random(n) ** .9 * T; drag = 1 / (1 + .06 * t); X = X0 + vx * t * drag + .22 * t ** 1.5 * .35; Z = 1.9 + vz * t - 4.9 * t * t; sx, sy = (720 + f * X / Y0) * k, (360 + f * (10 - Z) / Y0) * k; q = Z > .4; A = np.zeros((h, w), np.float32); W = (.55 + .8 * rng.random(n)) * (1 + .5 * (t > T / 2)); ix, iy = np.clip(sx[q].astype(int), 0, w - 1), np.clip(sy[q].astype(int), 0, h - 1); np.add.at(A, (iy, ix), W[q])
    big = np.zeros((h, w), np.float32); m = rng.random(n) < .035; m &= q; np.add.at(big, (np.clip(sy[m].astype(int), 0, h - 1), np.clip(sx[m].astype(int), 0, w - 1)), 1.); A = A / k ** 2 * 0 + (G(A, .55) * 1.0 + G(A, 1.6) * 1.1 + G(A, 5) * 1.2) * k * k * .10 + G(big, .7) * k * k * .9; a = 1 - np.exp(-A * .62)
    base = np.exp(-((u - 478) / 46) ** 2 - ((v - 521) / 9) ** 2) * (.55 + .30 * fbm(31, 14, 7, 3)); a = np.clip(a + np.clip(base, 0, .85), 0, .96) * (v < 534); lit = ss(-1.2, 1.4, fbm(32, 16, 60, 4)); c = (hx('#d9eef8') if day else hx('#d58fc0')) * (1 - .55 * lit[..., None]) + (hx('#ffffff') if day else hx('#ffe0e6')) * (.55 * lit[..., None])
    for q in json.load(open(pathlib.Path(__file__).parent / 'seats.json')).values():                            # 牌子在喷泉前面的，水雾不能盖上去
        if q['y'] < Y0: (px, py), r, hw = q['at'], q['r'], q['w'] / 2; a = a * (1 - ((np.abs(u - px) < hw + 2) & (v > py + r + 2) & (v < py + r + 48) | (np.abs(u - px) < .866 * (r + 5)) & (np.abs(v - py) < r + 5 - np.abs(u - px) * .577)))
    return over(img, c, a * .94)
if '--bare' not in sys.argv: img = fountain(img)
# ── 调色：暗处偏冷紫，亮处偏暖，一层很薄的笔触，晕光 ──
img = np.clip(img, 0, 1.2); g = lum(img)[..., None]
if day: lo = np.clip(1 - g / .42, 0, 1); img = img * (1 - .06 * lo) + hx('#2b2a6a') * (.075 * lo); hi = np.clip((g - .6) / .4, 0, 1); img = img * (1 + hi * (hx('#fff3df') - .95) * .5); m = lum(img)[..., None]; img = m + (img - m) * 1.10; glowk = (.80, .16, .10)
else: lo = np.clip(1 - g / .36, 0, 1); img = img * (1 - .05 * lo) + hx('#3a1a66') * (.085 * lo); m = lum(img)[..., None]; img = m + (img - m) * 1.08; glowk = (.62, .42, .30)
b = np.clip(img - glowk[0], 0, 1); img = 1 - (1 - np.clip(img, 0, 1)) * (1 - np.clip(G(b, 4) * glowk[1] + G(b, 20) * glowk[2], 0, 1)); d = np.hypot((u - 720) / 1010, (v - 440) / 660)[..., None]; img *= 1 - .20 * np.clip(d - .55, 0, 1) ** 1.5 * 2; rng = np.random.default_rng(3); img += (cv2.resize(rng.normal(0, 1, (h // 2, w // 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .0055)[..., None]
cv2.imwrite(out, (np.clip(img, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94]); print('好了', out, w, h)

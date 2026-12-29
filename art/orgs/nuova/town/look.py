"""把渲出来的城上一层笔触、调色，出成小样用的底图。用法：art/r.sh art/orgs/nuova/town/look.py day|night 输入.png 输出.png
笔触只抹掉渲染的细碎：石头、路面这种大块抹得多，柱子边、窗棂、字这些边缘几乎不动。"""
import sys
import cv2, numpy as np
which, src, out = sys.argv[1:4]; a = cv2.imread(src, cv2.IMREAD_UNCHANGED); a = a[..., :3][..., ::-1].astype(np.float32) / (65535 if a.dtype == np.uint16 else 255); h, w = a.shape[:2]; k = w / 1440
lum = lambda q: q @ np.array([.2126, .7152, .0722], np.float32); G = lambda q, s: cv2.GaussianBlur(q, (0, 0), s * k)
def kuwahara(q, r, turn):
    """八个方向的扇形里挑最平的那一块：比方块的笔触更像真的运笔"""
    r = max(2, round(r * k)); g = lum(q); best, val = None, None; Y, X = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); d = np.hypot(X, Y); t = np.arctan2(Y, X)
    for i in range(8):
        c = i * np.pi / 4 + turn; m = ((d <= r + .3) & (np.abs(np.angle(np.exp(1j * (t - c)))) <= np.pi / 5.2)).astype(np.float32); m[r, r] = 1; m /= m.sum(); e = cv2.filter2D(q, -1, m, borderType=cv2.BORDER_REFLECT); v = cv2.filter2D(g * g, -1, m, borderType=cv2.BORDER_REFLECT) - cv2.filter2D(g, -1, m, borderType=cv2.BORDER_REFLECT) ** 2
        if best is None: best, val = e, v
        else: p = v < val; best = np.where(p[..., None], e, best); val = np.minimum(v, val)
    return best
g = lum(a); edge = np.clip(np.hypot(cv2.Sobel(G(g, .5), -1, 1, 0), cv2.Sobel(G(g, .5), -1, 0, 1)) * 2.6 - .10, 0, 1); edge = np.clip(G(edge, .7) * 1.5, 0, 1)
b = kuwahara(a, 1.5, .3); f = (.80 * (1 - edge) + .16)[..., None]; b = a * (1 - f) + b * f; b += (b - G(b, 1.0)) * .30                    # 抹完再把笔触的边提一点
rng = np.random.default_rng(3); grain = cv2.resize(rng.normal(0, 1, (h // 3, w // 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); b *= (1 + .010 * grain)[..., None]
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; g = lum(np.clip(b, 0, 1))[..., None]
if which == 'day':
    lo = np.clip(1 - g / .34, 0, 1); hi = np.clip((g - .45) / .4, 0, 1); b = b * (1 - .10 * lo) + hx('#1b2a3c') * (.085 * lo); b = b * (1 + hi * (hx('#fff1da') - .93) * .55); m = lum(b)[..., None]; b = m + (b - m) * 1.10
    y, x = np.mgrid[:h, :w].astype(np.float32); v = np.clip(np.hypot((x / w - .46) / .72, (y / h - .42) / .74) - .52, 0, 1)[..., None]; b *= 1 - .24 * v
else:
    glow = np.clip(b - .55, 0, 1); b = 1 - (1 - np.clip(b, 0, 1)) * (1 - np.clip(G(glow, 5) * .45 + G(glow, 22) * .34, 0, 1)); g = lum(b)[..., None]; lo = np.clip(1 - g / .22, 0, 1); b = b + hx('#0d1a33') * (.16 * lo); m = lum(b)[..., None]; b = m + (b - m) * 1.06
cv2.imwrite(out, (np.clip(b, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)); print('好了', out, w, h)

"""一笔一笔地画：给一张目标图、一张方向图、一张分块图，用干笔、平头笔从大到小铺上去。
paint(T, ang, seg, detail, sizes) 返回 0～1 的画面和颜料厚度。笔不越过分块的边，所以物体边缘是硬的。"""
import numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage as N
cv2.setNumThreads(10)

def tips(n=14, L=256, B=72, seed=4):
    """做一组笔头：沿着笔走的方向有一丝一丝的毛，两头毛糙，边上时有时无"""
    out = []
    for i in range(n):
        r = np.random.default_rng(seed * 31 + i); dry = r.uniform(.10, .85) if i % 3 else r.uniform(.75, 1.0)
        hair = N.gaussian_filter1d(r.normal(size=B), r.uniform(.8, 2.4)); hair = (hair - hair.min()) / np.ptp(hair); lengthwise = N.gaussian_filter(r.normal(size=(B, L)), (.8, 26)); lengthwise /= lengthwise.std()
        x = np.linspace(0, 1, L)[None]; y = np.linspace(-1, 1, B)[:, None]; start = .03 + .07 * N.gaussian_filter1d(r.random(B), 1.5)[:, None]; end = .97 - (.10 + .34 * dry) * N.gaussian_filter1d(r.random(B), 1.2)[:, None]
        a = 1 / (1 + np.exp(-(x - start) * 90)) * 1 / (1 + np.exp((x - end) * 60)); side = .90 + .08 * lengthwise.mean(0, keepdims=True); a = a * (1 / (1 + np.exp((np.abs(y) - side) * 40)))
        load = 1.15 - dry * 1.05 * x ** 1.3; a = a * np.clip((load - (hair[:, None] * .9 + .16 * lengthwise) * dry) * 5 + .45, 0, 1); out.append((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return out, None
TIPS, _ = tips()

def paint(T, ang, seg, detail, sizes=(84, 44, 24, 13, 7), seed=1, canvas=None, jitter=1.0, ratio=(3.2, 5.6), need=(0, .030, .026, .022, .020, .018, .018), opaque=(.96, .94, .92, .90, .9, .9, .9)):
    h, w = T.shape[:2]; rng = np.random.default_rng(seed); T = T.astype(np.float32); C = np.full_like(T, .32) if canvas is None else canvas.astype(np.float32).copy(); hgt = np.zeros((h, w), np.float32); seg = seg.astype(np.int32)
    for k, s in enumerate(sizes):
        B = cv2.GaussianBlur(T, (0, 0), s * .30); step = max(3, s * .62); gy, gx = np.mgrid[step / 2:h:step, step / 2:w:step]; py = (gy + rng.uniform(-.5, .5, gy.shape) * step).ravel(); px = (gx + rng.uniform(-.5, .5, gx.shape) * step).ravel(); iy = np.clip(py, 0, h - 1).astype(int); ix = np.clip(px, 0, w - 1).astype(int)
        if k: err = np.abs(cv2.GaussianBlur(np.abs(C - T).mean(-1), (0, 0), s * .35)); ok = err[iy, ix] > need[k] / np.clip(detail[iy, ix], .12, 2.5); ok &= (detail[iy, ix] > (0, .0, .10, .28, .5, .95, 1.2)[min(k, 6)]); iy, ix, py, px = iy[ok], ix[ok], py[ok], px[ok]
        o = rng.permutation(len(iy)); 
        for j in o:
            y0, x0 = iy[j], ix[j]; a = ang[y0, x0] + rng.normal() * .16 * jitter; ln = s * rng.uniform(*ratio) * (.8 if k > 2 else 1); wd = s * rng.uniform(.75, 1.25); tip = TIPS[rng.integers(len(TIPS))]; th, tw = tip.shape; ca, sa = np.cos(a), np.sin(a); hx = (abs(ca) * ln + abs(sa) * wd) / 2 + 2; hy = (abs(sa) * ln + abs(ca) * wd) / 2 + 2
            l, r_, t, b = max(0, int(px[j] - hx)), min(w, int(px[j] + hx) + 1), max(0, int(py[j] - hy)), min(h, int(py[j] + hy) + 1)
            if r_ - l < 2 or b - t < 2: continue
            fx, fy = ln / tw, wd / th; M = np.array([[ca * fx, -sa * fy, px[j] - l - ca * ln / 2 + sa * wd / 2], [sa * fx, ca * fy, py[j] - t - sa * ln / 2 - ca * wd / 2]], np.float32); m = cv2.warpAffine(tip, M, (r_ - l, b - t), flags=cv2.INTER_AREA if fx < .5 else cv2.INTER_LINEAR).astype(np.float32) * (opaque[k] / 255)
            m *= seg[t:b, l:r_] == seg[y0, x0]; col = B[y0, x0]; g = col.mean(); v = rng.normal(0, .020, 3) * .5 + rng.normal(0, .022); col = np.clip(g + (col - g) * rng.uniform(.92, 1.2) + v * jitter * (.35 + g), 0, 1); R = C[t:b, l:r_]; R += (col - R) * m[..., None]; q = hgt[t:b, l:r_]; q += (m * (.5 + .5 * rng.random()) - q) * m * .8
    return np.clip(C, 0, 1), hgt

def relief(C, hgt, k=.05, s=1.0):
    """颜料的厚度：左上来光，笔毛的棱有一点亮有一点暗"""
    g = cv2.GaussianBlur(hgt, (0, 0), .7 * s); d = (np.roll(g, 1, 0) - np.roll(g, -1, 0)) * -.7 + (np.roll(g, 1, 1) - np.roll(g, -1, 1)) * -.7; return np.clip(C * (1 + np.clip(d, -1, 1)[..., None] * k * 4), 0, 1)

"""白水的高低图：一团团往外鼓的水花，像菜花，头在下、尾巴往上拖。左右上下都接得上。横 64 米，竖 5 秒（水落到半腰时 5 秒约合 64 米，所以那时候的团是圆的）。
网页拿它算凹凸和明暗，见 site/orgs/acahualla/fall.js。用法：art/r.sh …/foam.py 输出.webp [预览.png]"""
import sys, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
N = 1024; R = np.random.default_rng(7); H = np.zeros((N, N), np.float32); M = N / 64.        # M：一米几个像素
def ball(x, y, z, r, long=1.0):
    """一个球冠：中心在画面上 x、y，球心高 z，半径 r（像素），往上拖长 long 倍"""
    k = int(r) + 1; kt = int(r * long) + 1; X = np.arange(int(x) - k, int(x) + k + 1); Y = np.arange(int(y) - kt, int(y) + k + 1); dx, dy = np.meshgrid(X - x, Y - y); dy = np.where(dy < 0, dy / long, dy); q = r * r - dx * dx - dy * dy; h = np.where(q > 0, z + np.sqrt(np.maximum(q, 0)), 0); i, j = np.meshgrid(Y % N, X % N, indexing='ij'); H[i, j] = np.maximum(H[i, j], h)
def comet(x, y, r, z):
    """一团水：头上几个大鼓包，包上长小包，尾巴一路变小变碎往上拖"""
    n = R.integers(10, 17); long = R.uniform(5., 12.)
    for i in range(n):
        s = (i / n) ** 1.25; rr = r * (1 - .72 * s) * R.uniform(.55, 1.0); cx = x + R.normal(0, .42) * r * (1 - .35 * s); cy = y - s * long * r + R.normal(0, .25) * r; cz = z * (1 - .55 * s) + R.uniform(-.2, .3) * r; ball(cx, cy, cz, rr, 1.25)
        for _ in range(int(5 + rr * .45)):
            a, b = R.uniform(0, 2 * np.pi), np.sqrt(R.uniform(0, .95)); q = rr * R.uniform(.16, .44); px, py = cx + np.cos(a) * b * rr, cy + np.sin(a) * b * rr; ball(px, py, cz + rr * np.sqrt(1 - b * b) * .93 - q * .35, q, 1.15)
            if q > 3:
                for _ in range(4): a2, b2 = R.uniform(0, 2 * np.pi), np.sqrt(R.uniform(0, .9)); q2 = q * R.uniform(.25, .5); ball(px + np.cos(a2) * b2 * q, py + np.sin(a2) * b2 * q, cz + rr * np.sqrt(1 - b * b) * .93 - q * .35 + q * np.sqrt(1 - b2 * b2) * .9 - q2 * .3, q2)
order = []
for r_m, count, z in ((.8, 460, .5), (1.4, 200, 1.3), (2.2, 70, 2.3)):
    for _ in range(count): order.append((R.uniform(0, N), R.uniform(0, N), r_m * M * R.uniform(.7, 1.25), z * M * R.uniform(.7, 1.3)))
for q in order: comet(*q)
from scipy.ndimage import map_coordinates, gaussian_filter1d
def soft(sy, sx): g = gaussian_filter(R.standard_normal((N, N)).astype(np.float32), (sy, sx), mode='wrap'); return g / g.std()
# 揉碎：圆包被气流扯开，边上起毛
I, J = np.meshgrid(np.arange(N), np.arange(N), indexing='ij'); dx = sum(a * soft(s_ * 1.8, s_) for s_, a in ((2.2, 1.5), (4.5, 2.4), (10, 3.6), (24, 5.))); dy = sum(a * soft(s_ * 1.6, s_) for s_, a in ((2.2, 2.2), (5, 4.5), (12, 8.)))
H = map_coordinates(H, [I + dy, J + dx], order=1, mode='grid-wrap')
# 往上拖的丝：同一缕水先掉的在下面，后面的跟着
k = np.exp(-np.arange(0, 60) / 13.); k /= k.sum(); tail = sum(w * np.roll(H, -i, 0) for i, w in enumerate(k)); H = np.maximum(H * .92, tail * .80) * .72 + tail * .28
fib = soft(16, 1.1) * .50 + soft(30, 2.2) * .6 + soft(6, 1.0) * .35 + soft(2.0, 1.4) * .30; low = gaussian_filter(H, (18, 9), mode='wrap'); H = np.maximum(H, low * .5 + 3) + fib * 2.0 * (.6 + .4 * H / H.max()); H = gaussian_filter(H, .6, mode='wrap'); lo, hi = np.percentile(H, (.3, 99.8)); h = np.clip((H - lo) / (hi - lo), 0, 1); print('高低', lo.round(1), hi.round(1), '像素；中位', np.median(h).round(2))
im = Image.fromarray((h * 255 + .5).astype(np.uint8)); im.convert('RGB').save(sys.argv[1], 'WEBP', quality=90, method=6)
import os; print(os.path.getsize(sys.argv[1]) // 1024, 'KB')
if len(sys.argv) > 2:
    z = h * (hi - lo); gy, gx = np.gradient(z); n = np.stack([-gx, -gy, np.ones_like(z) * 1.2], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array([-.45, -.6, .66]); ao = np.clip(.55 + (h - gaussian_filter(h, 14, mode='wrap')) * 1.6, .1, 1.1); c = np.clip((n @ L) * .55 + .45, 0, 1) * ao; Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(sys.argv[2])

"""冰面裂开的先后图：每一点写着它第几刻破开（0 最早，1 是洞完全打开，再大就是洞外面，一直是冰）。网页拿进度去比，倒着走就是合上。
先后照「银凇止境」玩法介绍 16:52.09–16:52.72：中心先破，七八道裂缝射出去，裂缝往两边化开，碎冰最晚。
用法：art/r.sh tools/site/orgs/wetland_crack.py          写 site/orgs/wetland/img/crack-wide.webp、crack-tall.webp。存的是时刻 ÷ 1.4"""
import pathlib, numpy as np, cv2
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parents[3] / 'site/orgs/wetland/img'; REACH = 1.3          # 图的边是洞的半径的几倍
def fbm(h, w, cell, seed, o=5, sx=1.):
    r = np.random.default_rng(seed); t = np.zeros((h, w), np.float32); a = 1.; n = 0
    for _ in range(o): q = r.normal(size=(int(h / cell) + 4, int(w / cell / sx) + 4)).astype(np.float32); t += a * cv2.resize(q, None, fx=cell * sx, fy=cell, interpolation=cv2.INTER_CUBIC)[:h, :w]; n += a * a; a *= .55; cell = max(2, cell / 2)
    return t / n ** .5
def crack(name, rx, ry, w, seed):
    h = round(w * ry / rx); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = (xx + .5) / w * 2 * REACH - REACH; v = (yy + .5) / h * 2 * REACH - REACH; X, Y = u * rx, v * ry; R = min(rx, ry); px = w / (2 * REACH * rx); r = np.random.default_rng(seed); cx, cy = -.10 * rx, -.04 * ry          # 单位是屏幕像素；px 是一个单位几个图像素
    m = np.zeros((h, w), np.float32) + 9; along = np.zeros((h, w), np.float32); base = r.uniform(0, 6.28); n = 9
    def line(P, t0, t1, wide):
        nonlocal m, along
        for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
            d = b - a; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d), 0, 1); q = np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1]) / (wide * R); f = t0 + (t1 - t0) * (i + t) / (len(P) - 1); hit = q + f * .35 < m + along * .35; m = np.where(hit, q, m); along = np.where(hit, f, along)
    for k in range(n):
        a = base + k * 6.2832 / n + r.uniform(-.22, .22); p = np.array([cx, cy]); P = [p]; far = r.uniform(.80, 1.08); steps = 7
        for i in range(steps):
            a += r.uniform(-.24, .24); e = np.array([np.cos(a) * rx, np.sin(a) * ry]); p = p + e * far / steps; P.append(p)
            if i in (2, 4) and r.random() < .8: b = a + r.choice((-1, 1)) * r.uniform(.5, .9); q = p + np.array([np.cos(b), np.sin(b)]) * R * r.uniform(.16, .34); line([p, (p + q) / 2 + r.normal(size=2) * R * .02, q], (i + 1) / steps, (i + 1) / steps + .22, .8)
        line(P, 0, 1, 1.)
    n1, n2, n3 = fbm(h, w, 90, seed + 1), fbm(h, w, 22, seed + 2, 4), fbm(h, w, 7, seed + 3, 3)
    T = .03 + .24 * np.clip(along, 0, 1.15) + .60 * np.clip(m * 2.4 + .05 * n1 * np.clip(m * 9, 0, 1), 0, 1) ** .46 + .08 * n1 * np.clip(m * 8, 0, 1) + .060 * n2 * np.clip(m * 12, .10, 1) + .03 * n3 - .05 * np.exp(-(np.hypot(X - cx, Y - cy) / (.13 * R)) ** 2)
    s = (np.abs(u) ** 3.2 + np.abs(v) ** 3.2) ** (1 / 3.2) + .026 * n1 + .020 * n2 + .007 * n3; T = np.clip(T, .03, .97); T = np.where(s < 1, np.minimum(T + np.clip((s - .86) / .14, 0, 1) ** 2 * .22, .99), 1 + np.clip((s - 1) * 5, 0, .4)); T = cv2.GaussianBlur(T.astype(np.float32), (0, 0), .8)
    Image.fromarray(np.clip(T / 1.4 * 255 + .5, 0, 255).astype(np.uint8)).save(OUT / f'crack-{name}.webp', lossless=True, method=6); return T
if __name__ == '__main__':
    A = [crack('wide', 528, 366, 1100, 11), crack('tall', 374, 500, 800, 5)]
    import sys
    if '--look' in sys.argv: Image.fromarray(np.vstack([np.hstack([cv2.resize(np.where(t < q, 25, np.where(t < q + .04, 250, 165)).astype(np.uint8), (440, 305) if i == 0 else (229, 305)) for q in (.12, .25, .4, .55, .7, .85, 1.)]) if i == 0 else np.pad(np.hstack([cv2.resize(np.where(t < q, 25, np.where(t < q + .04, 250, 165)).astype(np.uint8), (229, 305)) for q in (.12, .25, .4, .55, .7, .85, 1.)]), ((0, 0), (0, 440 * 7 - 229 * 7))) for i, t in enumerate(A)])).save(sys.argv[sys.argv.index('--look') + 1])

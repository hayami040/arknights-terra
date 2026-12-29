"""大殿要用的图样，全是算出来的：雕花的高低图（木头上的卷草、齿纹、护墙板）、圆毯、长毯。hall.py 读。
对照：Avg_24_i03.png、Avg_bg_24_g3_mainhall.png 里梁上的叶纹、毯子的褪色花；山和雪花取自片子 0:21 六边形里的织纹。只对照，不取像素。
用法：art/r.sh art/orgs/council/carve.py      产物 out/orgs/council/tex/*.npy（高低 0～1）、*.png（颜色）"""
import math, pathlib
import cv2, numpy as np
from scipy import ndimage as N
ROOT = pathlib.Path(__file__).resolve().parents[3]; OUT = ROOT / 'out/orgs/council/tex'; OUT.mkdir(parents=True, exist_ok=True)
G = lambda a, s, m='wrap': N.gaussian_filter(a.astype(np.float32), s, mode=m)
ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


class Relief:
    """一块可以左右接起来的木雕：每一刀都是把一个圆鼓鼓的形状往上叠，取最高的"""
    def __init__(s, w, h): s.w, s.h = w, h; s.a = np.zeros((h, w), np.float32)
    def put(s, x0, y0, patch):
        ph, pw = patch.shape; ya, yb = max(0, y0), min(s.h, y0 + ph)
        if ya >= yb: return
        xs = np.arange(x0, x0 + pw) % s.w; s.a[np.ix_(range(ya, yb), xs)] = np.maximum(s.a[np.ix_(range(ya, yb), xs)], patch[ya - y0:yb - y0])
    def dot(s, x, y, r, top=1.):
        k = int(r) + 2; yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; q = (xx - (x - int(x))) ** 2 + (yy - (y - int(y))) ** 2; s.put(int(x) - k, int(y) - k, (top * np.sqrt(np.clip(1 - q / r / r, 0, 1))).astype(np.float32))
    def stroke(s, pts, r0, r1, top=1.):
        pts = np.asarray(pts, float); seg = np.hypot(*np.diff(pts, axis=0).T); L = np.r_[0, seg.cumsum()]; n = max(2, int(L[-1] / 1.5))
        for t in np.linspace(0, 1, n): x, y = (np.interp(t * L[-1], L, pts[:, i]) for i in (0, 1)); s.dot(x, y, max(1.2, r0 + (r1 - r0) * t), top)
    def leaf(s, x, y, ang, long, wide, top=.9, lobes=4):
        """一片叶子：边上几个缺口，中间一道凹下去的脉，两侧各几道斜的小脉"""
        k = int(long * 1.05) + 3; yy, xx = np.mgrid[-k:k + 1, -k:k + 1].astype(np.float32); c, q = math.cos(ang), math.sin(ang); t = (xx * c + yy * q) / long; v = (-xx * q + yy * c)
        w = wide * np.sin(np.pi * np.clip(t, 0, 1) ** .72) * (1 - .26 * np.abs(np.sin(np.clip(t, 0, 1) * np.pi * lobes)) ** 3); e = np.abs(v) / np.maximum(w, 1e-3); inside = (t > 0) & (t < 1) & (e < 1)
        h = np.sqrt(np.clip(1 - e ** 2.2, 0, 1)) * (.62 + .38 * ramp(e, .02, .28)) * (1 - .20 * (np.sin(t * lobes * 2 * np.pi - e * 3.2) > .72)) * (.72 + .28 * t); s.put(int(x) - k, int(y) - k, np.where(inside, h * top, 0).astype(np.float32))
    def done(s, name, worn=.05, soft=1.1):
        a = G(s.a, soft); rng = np.random.default_rng(3); a = np.clip(a - worn * G(rng.normal(size=a.shape), 5) * 9 * (a > .1), 0, 1); np.save(OUT / f'{name}.npy', a.astype(np.float16)); cv2.imwrite(str(OUT / f'_{name}.jpg'), a * 255); return a


def vine():
    """卷草：一根主茎左右摆，每一摆里卷进去一个涡，涡心一朵八瓣花，叶子往外翻"""
    w, h = 1536, 512; r = Relief(w, h); mid = h / 2
    stem = lambda x: (x, mid + 128 * math.sin(x / w * 4 * math.pi)); r.stroke([stem(x) for x in np.arange(-4, w + 5, 8)], 17, 17, .80)
    for i in range(4):
        cx = w * (i + .5) / 4; up = 1 if i % 2 == 0 else -1; cy = mid - up * 34; T = np.linspace(0, 1, 90); th0 = math.pi * (.10 if up > 0 else -.10) + (0 if up > 0 else 0)
        spiral = [(cx + (168 - 112 * t) * math.cos(th0 + up * -t * 2 * math.pi * 1.28 + math.pi), cy + (152 - 100 * t) * math.sin(th0 + up * -t * 2 * math.pi * 1.28 + math.pi)) for t in T]; r.stroke(spiral, 15, 9, .86)
        for j in (6, 17, 28, 39, 50, 61, 73):
            (x, y), (x2, y2) = spiral[j], spiral[j + 3]; a = math.atan2(y2 - y, x2 - x); r.leaf(x, y, a + up * .80, 128 - j * .7, 40 - j * .2, .94, 4); r.leaf(x, y, a - up * .75, 70 - j * .3, 23, .76, 3)
        for k in range(8): r.leaf(cx, cy, k * math.pi / 4 + .2, 46, 13, 1., 2)
        r.dot(cx, cy, 13, 1.)
        for s_ in (-1, 1): r.leaf(cx + s_ * 40, cy - up * -188 if False else mid + up * 176, (-math.pi / 2 if up > 0 else math.pi / 2) + s_ * 1.0, 150, 44, .84, 5)
    rng = np.random.default_rng(9)                                                              # 空的地方塞小叶子和圆点，官方梁上是满的
    for _ in range(900):
        x, y = rng.uniform(0, w), rng.uniform(14, h - 14)
        if r.a[max(0, int(y) - 13):int(y) + 14, max(0, int(x) - 13):int(x) + 14].max(initial=0) < .12: r.leaf(x, y, rng.uniform(0, 6.3), rng.uniform(40, 66), 17, .60, 3) if rng.random() < .75 else r.dot(x, y, rng.uniform(8, 13), .55)
    return r.done('vine')
def dart():
    """齿纹：一颗卵、一支箭，窄的线脚上用"""
    w, h = 256, 256; r = Relief(w, h)
    for x in (64, 192): r.stroke([(x, 50), (x, 160)], 38, 46, .95); r.leaf(x, 236, -math.pi / 2, 60, 12, .5, 1)
    for x in (0, 128): r.leaf(x + 1, 22, math.pi / 2, 215, 15, .8, 1)
    r.a[:16] = np.maximum(r.a[:16], .7); r.a[-14:] = np.maximum(r.a[-14:], .6); return r.done('dart')
def zig():
    """山形带：一座座山叠着菱形，谢拉格织物上的那种"""
    w, h = 384, 256; r = Relief(w, h)
    for x in (0, 192): r.stroke([(x, 226), (x + 96, 40), (x + 192, 226)], 11, 11, .9); r.stroke([(x + 42, 226), (x + 96, 124), (x + 150, 226)], 8, 8, .7); [r.stroke([(x, 24 + q), (x + 26, 60 + q), (x, 96 + q), (x - 26, 60 + q), (x, 24 + q)], 6, 6, .75) for q in (0,)]; r.dot(x + 96, 196, 13, .9)
    r.a[:12] = r.a[-12:] = .8; return r.done('zig')
def flake(r, x, y, R, w=7, top=.9):
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6; e = (x + R * math.cos(a), y + R * math.sin(a)); r.stroke([(x, y), e], w, w * .7, top)
        for q in (.42, .68):
            b = (x + R * q * math.cos(a), y + R * q * math.sin(a))
            for s in (-1, 1): r.stroke([b, (b[0] + R * .27 * math.cos(a + s * .9), b[1] + R * .27 * math.sin(a + s * .9))], w * .7, w * .5, top * .9)
    r.dot(x, y, w * 1.8, top)
def panel():
    """护墙板：上面一枚雪花，中间斜格带，下面三座山叠一个圆（高座靠背、圣石上的那个纹样）"""
    w, h = 640, 1600; r = Relief(w, h); r.a[:] = 0
    for q, k, t in ((26, 12, .9), (58, 6, .6)): r.stroke([(q, q), (w - q, q), (w - q, h - q), (q, h - q), (q, q)], k, k, t)
    cx = w / 2; T = np.linspace(0, 2 * math.pi, 80)
    for R, k in ((205, 11), (178, 6)): r.stroke([(cx + R * math.cos(t), 330 + R * math.sin(t)) for t in T], k, k, .9)
    flake(r, cx, 330, 158, 11)
    for s in (-1, 1):
        for y0 in (92, 568): r.leaf(cx + s * 245, y0, math.pi / 2 if y0 < 300 else -math.pi / 2, 110, 26, .8, 4); r.leaf(cx + s * 245, y0, math.pi / 2 + s * .9 if y0 < 300 else -math.pi / 2 - s * .9, 96, 22, .7, 4)
    for y0 in (640, 1010): r.stroke([(70, y0), (w - 70, y0)], 8, 8, .8)
    for i in range(-1, 6):
        for s in (0, 1): a = [(70 + i * 100, 650), (70 + i * 100 + 200, 1000)]; a = a if s else [(w - x, y) for x, y in a]; a = [(min(max(x, 74), w - 74), y) for x, y in a]; r.stroke(a, 8, 8, .7 if s else .78)
    y = 1430; r.stroke([(cx - 135, y), (cx, y - 235), (cx + 135, y), (cx - 135, y)], 13, 13, .95)
    for s in (-1, 1): r.stroke([(cx + s * 232, y - 8), (cx + s * 138, y - 160), (cx, y + 78 if False else y + 60)], 13, 13, .86)
    r.stroke([(cx + 62 * math.cos(t), y - 78 + 62 * math.sin(t)) for t in T], 10, 10, 1.); r.stroke([(cx + 26 * math.cos(t), y + 20 + 26 * math.sin(t)) for t in T], 6, 6, .8); return r.done('panel')

# ---------- 毯子：颜色 ----------
def woven(name, c, h): cv2.imwrite(str(OUT / f'{name}.png'), (np.clip(c, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)); np.save(OUT / f'{name}.npy', h.astype(np.float16))
def aged(c, seed, bare, scale=1.):
    c = c.mean(-1, keepdims=True) + (c - c.mean(-1, keepdims=True)) * .50                          # 先褪一遍色
    """旧：大块地褪色，踩得多的地方露出底下的经线，零星有深的渍"""
    h, w = c.shape[:2]; rng = np.random.default_rng(seed); z = lambda s: (lambda q: q / q.std())(G(rng.normal(size=(h, w)), s * scale, 'nearest')); big, mid, fine = z(70), z(18), z(3.2)
    wear = ramp(big * .55 + mid * .45 + fine * .30, .0, 1.7)[..., None]; c = c + (hexc(bare) - c) * wear * .62; c = c * (1 + .085 * mid[..., None] + .075 * fine[..., None]); return c * (1 - .24 * ramp(-big * .5 - mid * .6, .7, 2.)[..., None])
def rug():
    n = 2400; y, x = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1; R = np.hypot(x, y); th = np.arctan2(y, x); c = np.empty((n, n, 3), np.float32); c[:] = hexc('#6d6a58')
    lay = lambda m, h, a=1.: c.__setitem__(slice(None), c + (hexc(h) - c) * (np.clip(m, 0, 1) * a)[..., None]); band = lambda a, b, e=.0018: ramp(R, a - e, a + e) * (1 - ramp(R, b - e, b + e))
    fold = lambda k: np.abs(((th / (2 * np.pi) * k) % 1) - .5) * 2                                # 0～1～0，绕一圈 k 次
    lay(band(.955, 1.1), '#33302a'); lay(band(.935, .955), '#a4603a'); lay(band(.915, .927), '#8d8567'); lay(band(.775, .915), '#5e6153')
    z = (R - .785) / .12; t = fold(44); lay(band(.785, .905) * (np.abs(z - t * .9) < .115), '#a89a72', .9); lay(band(.785, .905) * (z < t * .9 - .22), '#7b4a35', .75); t2 = fold(44); lay(band(.785, .905) * (z > .80) * (t2 < .28), '#a89a72', .7)
    lay(band(.755, .775), '#a4603a'); lay(band(.738, .747), '#a89a72', .8); lay(band(.49, .738), '#6f6c5b')
    for k in range(12):                                                                          # 中间一圈雪花，隔一朵换一种织法
        a = k * math.pi / 6; X, Y = x - .615 * math.cos(a), y - .615 * math.sin(a); X, Y = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a); q = np.hypot(X, Y); f = np.abs(((np.arctan2(Y, X) / (math.pi / 3)) % 1) - .5) * 2 * math.pi / 6
        arm = (np.abs(q * np.sin(f - math.pi / 6)) < .0062) & (q < .082); u = q * np.cos(f - math.pi / 6); v = np.abs(q * np.sin(f - math.pi / 6)); twig = np.zeros_like(arm)
        for b in (.034, .056): twig |= (np.abs((u - b) - v * .75) < .0062) & (v < .026) & (u > 0)
        lay((arm | twig) * 1., '#b0a27c' if k % 2 else '#b3724c', .85); lay((np.abs(q - .097) < .0045) * 1., '#4a4a40', .7)
    lay(band(.47, .49), '#a4603a'); lay(band(.452, .460), '#a89a72', .7); lay(R < .452, '#4a3c38')
    t = fold(16); lay((R < .43) * (np.abs(R - (.30 + .12 * t)) < .012), '#8f5a3e', .8); lay((R < .40) * (np.abs(R - (.245 + .12 * t)) < .008), '#90866a', .6); lay(band(.175, .187), '#a4603a', .8)
    f = np.abs(((th / (math.pi / 4)) % 1) - .5) * 2; lay((R < .165) * (R < .055 + .10 * f ** 1.4), '#8f8365', .75); lay(R < .035, '#a4603a')
    h = .5 + .5 * (np.sin(R * 1050) * .5 + .5) * .5; rng = np.random.default_rng(4); h = h + G(rng.normal(size=(n, n)), 1.4) * .9; c = c * (1 + .035 * np.sin(R * 1050))[..., None]; woven('rug', aged(c, 11, '#8b7f66', 1.5), h)
def runner():
    """长毯：两边金绿的花边，里头暗紫红，一枝枝左右对称的花"""
    h, w = 4096, 1024; y, x = np.mgrid[0:h, 0:w].astype(np.float32); c = np.empty((h, w, 3), np.float32); c[:] = hexc('#4a3437'); u = np.abs(x / w * 2 - 1); lay = lambda m, k, a=1.: c.__setitem__(slice(None), c + (hexc(k) - c) * (np.clip(m, 0, 1) * a)[..., None])
    edge = .835 - .030 * np.abs(np.sin(y / 128 * np.pi)); lay(ramp(u, edge - .004, edge + .004), '#7d7350'); lay((np.abs(u - edge + .012) < .006) * 1., '#a3965f', .8); lay((np.abs(u - .955) < .008) * 1., '#4b3a30'); lay(ramp(u, .975, .982), '#2f2a24')
    m = np.zeros((h, w), np.float32); r = Relief(h, w)                                            # 横着画再转过来，长的方向接得上
    for k in range(4):
        Y0 = 1024 * k + 512
        for s in (-1, 1):
            r.stroke([(Y0 - 300 + t * 600, 512 + s * (30 + 170 * math.sin(t * math.pi) ** .8)) for t in np.linspace(0, 1, 50)], 6, 6, 1.)
            for t in np.linspace(.08, .92, 9): a = .6 if s > 0 else -.6; p = (Y0 - 300 + t * 600, 512 + s * (30 + 170 * math.sin(t * math.pi) ** .8)); r.leaf(*p, a, 66, 15, 1., 2); r.leaf(*p, a - s * 1.7, 58, 13, 1., 2)
            r.leaf(Y0, 512 + s * 60, s * math.pi / 2, 130, 26, 1., 3)
        for j in range(8): r.leaf(Y0, 512, j * math.pi / 4, 84, 21, 1., 2)
        for j in range(6): r.leaf(Y0 + 512, 512, j * math.pi / 3, 62, 16, 1., 2)
        for s in (-1, 1): [r.leaf(Y0 + 512 + d, 512 + s * 250, a, 60, 14, 1., 2) for d, a in ((0, s * 1.57), (14, s * .7), (-14, s * 2.4))]
    m = np.rot90(r.a); m = m[:h, :w]; lay(ramp(m, .25, .6) * (u < .80), '#87774f', .72); lay((m > .82) * (u < .80), '#8c5440', .5)
    rng = np.random.default_rng(5); hh = .5 + .28 * np.sin(y * .9) + .2 * np.sin(x * 1.1) + G(rng.normal(size=(h, w)), 1.3) * .8 + m * .25; woven('run', aged(c, 21, '#6b5c4c', 1.2), hh)

import os, sys
JOBS = {f.__name__: f for f in (vine, dart, zig, panel, rug, runner)}; kids = []                   # 六样互不相干，一样开一个进程；后面写名字就只重做那几样
for k in sys.argv[1:] or JOBS:
    pid = os.fork()
    if not pid: JOBS[k](); os._exit(0)
    kids.append((k, pid))
bad = [k for k, pid in kids if os.waitpid(pid, 0)[1]]; print('没做成：' + ' '.join(bad) if bad else '图样做好'); bad and sys.exit(1)
A = [cv2.resize(cv2.imread(str(OUT / n)), (900, int(900 / q))) for n, q in (('_vine.jpg', 3),)]; B = [cv2.resize(cv2.imread(str(OUT / n)), s) for n, s in (('_dart.jpg', (225, 225)), ('_zig.jpg', (338, 225)))]; B = np.hstack(B + [np.zeros((225, 900 - 563, 3), np.uint8)])
C = np.hstack([cv2.resize(cv2.imread(str(OUT / n)), s) for n, s in (('_panel.jpg', (240, 600)), ('rug.png', (510, 600)), ('run.png', (150, 600)))]); cv2.imwrite(str(OUT / '_看.jpg'), np.vstack(A + [B, C]))

"""人物页的两张料子。都是算出来的，对照 PV 1:15.42、1:17.5（references/orgs/afterglow/pv/大图_尘_人物页_大厅.jpg、大图_弦线_烧开.jpg）：那一页是一张染红的旧纸，边上烧着。
  page.webp   旧红纸：折痕、皱、纤维、水渍、几道撕口，印着大菱格；光从上面斜着擦过来，已经画死在图里
  burn.webp   烧开用的花纹，上下左右都接得上，给 site/orgs/afterglow/burn.js 当数据读：红 = 火咬进纸里的缺口，绿 = 炭的高低，蓝 = 细碎的纤维
没有显卡画布时用的 edge.webp、corner.webp 是第一版的，脚本在 art/orgs/afterglow/versions/afterglow_textures_v1.py，不用重出。
用法：art/r.sh tools/site/orgs/afterglow_textures.py [只出哪张：page burn]"""
import pathlib, sys
import cv2, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[3]; IMG = ROOT / 'site/orgs/afterglow/img'; sys.path.insert(0, str(ROOT / 'art/orgs/reunion'))
from folds import creases, hexc, noise, ramp, slopes, soft, tide  # noqa: E402
todo = sys.argv[1:] or ['page', 'burn']; G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s); mix = lambda a, b, t: a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t)

def page():
    w, h, u = 2880, 1800, 2.                                         # u：设计稿一个像素画几个像素
    r = np.random.default_rng(12); y, x = np.mgrid[0:h, 0:w].astype(np.float32); D = np.pi / 2
    # 高低：对折过两次的三道长折痕，揉过一遍的皱，纸自己的起伏
    long = [(w * .345, h * .5, D + .012, h * 2.4, 34 * u, .30), (w * .668, h * .5, D - .010, h * 2.4, 34 * u, -.26), (w * .5, h * .535, .006, w * 2.4, 30 * u, .24)]
    mid = [(r.uniform(0, w), r.uniform(0, h), r.uniform(0, np.pi), r.uniform(180, 620) * u, r.uniform(12, 34) * u, r.choice((-1, 1)) * r.uniform(.08, .22)) for _ in range(46)]
    tiny = [(r.uniform(0, w), r.uniform(0, h), r.uniform(0, np.pi), r.uniform(40, 150) * u, r.uniform(4, 11) * u, r.choice((-1, 1)) * r.uniform(.06, .18)) for _ in range(230)]
    A, la = creases(h, w, long, 3, 9., .15); B, lb = creases(h, w, mid, 5, 16., .35); C, lc = creases(h, w, tiny, 7, 20., .45)
    def crumple(count, seed, warp):
        """揉过的纸：一块块平的小面，各朝各的方向，交界是硬棱。返回 这一面迎不迎光、棱"""
        from scipy.spatial import cKDTree
        k = 3; H_, W_ = h // k, w // k; yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); q = np.random.default_rng(seed); c = np.c_[q.uniform(-.05, 1.05, count) * W_, q.uniform(-.05, 1.05, count) * H_ * 1.]; d, i = cKDTree(c).query(np.c_[(xx + noise(H_, W_, 210, 3, seed + 1) * warp).ravel(), (yy + noise(H_, W_, 210, 3, seed + 2) * warp).ravel()], k=2)
        tilt = q.normal(size=(count, 2)); a, i0 = (d[:, 1] - d[:, 0]).reshape(H_, W_), i[:, 0]; lit_ = (tilt[i0, 1] + ((yy.ravel() - c[i0, 1]) * tilt[i0, 0] + (xx.ravel() - c[i0, 0]) * tilt[i0, 1]) / (h / k / count ** .5) * .7).reshape(H_, W_); big = lambda v: cv2.resize(v.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); return big(np.tanh(lit_ * .8)), np.exp(-(big(a) / 1.1) ** 2)
    f1, r1 = crumple(70, 81, 16); f2, r2 = crumple(420, 84, 7)
    fibre = noise(h, w, 4.2, 3, 31, 2.2, .8) * .5 + noise(h, w, 4, 3, 32, .8, 2.2) * .5; grit = noise(h, w, 2.4, 1, 33); wave = noise(h, w, 520, 3, 34)
    H = A + B * .85 + C * .7 + wave * 7.5 + fibre * .16 + grit * .07; gx, gy = slopes(H); light = -(gx * .30 + gy * .95)          # 光从正上方擦下来
    # 染色：一块块印的大菱格，深浅不一，折过的地方磨掉一层
    bend = noise(h, w, 620, 2, 41) * 9; p, q = (x + bend) / (232 * u) + (y - bend) / (330 * u), (x + bend) / (232 * u) - (y - bend) / (330 * u); near = lambda v: np.minimum(v % 1, 1 - v % 1); rnd = np.random.default_rng(2).normal(size=(40, 40)); cell = ((np.floor(p) + np.floor(q)) % 2) * 2 - 1; own = rnd[np.floor(p).astype(int) % 40, np.floor(q).astype(int) % 40]; seam = np.exp(-(np.minimum(near(p), near(q)) / .0055) ** 1.2)
    cloud, blot = noise(h, w, 460, 6, 42), noise(h, w, 150, 5, 43); worn = soft(.4, 1.9, noise(h, w, 210, 5, 44) + la * 1.2 + lb * .9)
    L = .455 + (.034 * cell + .020 * own) * (1 - .55 * worn) + .024 * cloud + .020 * blot + .017 * fibre + .012 * grit + (.034 * f1 + .021 * f2) * (.55 + .45 * soft(-1.2, 1., noise(h, w, 380, 3, 46))) + r1 * .030 * soft(-.5, 1.2, noise(h, w, 90, 3, 47)) + r2 * .014 - .022 * seam * (1 - worn)
    L += .19 * np.tanh(light * 1.9) + (la * .9 + lb * .5 + lc * .3) * .075 * soft(-.6, 1., noise(h, w, 60, 3, 45))
    for (cx, cy, rx, ry), s in zip(((.17, .80, .15, .20), (.80, .70, .17, .24), (.55, .12, .20, .13), (.93, .22, .10, .16), (.42, .62, .08, .10)), range(5)): a, b = tide(h, w, cx * w, cy * h, rx * w, ry * h, 60 + s * 3); L -= a * .034 + b * .085
    # 撕口：一道细长的黑，底下那边翘起来，边上亮一线
    for cx, cy, long_, wide_, ang in ((.398, .306, 118, 1.9, .05), (.413, .320, 46, 1.2, -.10), (.585, .842, 84, 1.7, -.20), (.748, .112, 62, 1.5, .30), (.880, .60, 74, 1.5, 1.75)):
        dx, dy = (x - cx * w) / u, (y - cy * h) / u; a = dx * np.cos(ang) + dy * np.sin(ang); b = -dx * np.sin(ang) + dy * np.cos(ang) + noise(h, w, 70, 4, int(cx * 1e4)) * 1.5 + noise(h, w, 9, 2, int(cx * 1e4) + 1) * .45 + (a / long_) ** 2 * 7; t = np.clip(1 - np.abs(a) / (long_ / 2), 0, 1); half = wide_ * t ** .6
        L -= soft(.7, -.5, np.abs(b) - half) * (t > 0) * .20; L += np.exp(-((b - half - 1.5) / 1.1) ** 2) * t * .10; L -= np.exp(-np.maximum(-b - half, 0) / 6) * (b < -half) * t * .05
    strand = np.zeros((h, w), np.float32)                            # 压在纸里的长纤维
    for _ in range(900):
        a, e, th = r.uniform(0, w), r.uniform(0, h), r.uniform(0, 6.3); pts = []
        for _ in range(int(r.uniform(8, 26))): th += r.normal(0, .22); a += np.cos(th) * 3.4 * u; e += np.sin(th) * 3.4 * u; pts.append((a, e))
        cv2.polylines(strand, [np.int32(np.array(pts) * 16)], False, float(r.choice((-1, 1)) * r.uniform(.3, 1)), 1, cv2.LINE_AA, 4)
    L += G(strand, .55) * .050; far = np.hypot((x / w - .53) / .80, (y / h - .42) / .84); L -= .315 * soft(.16, 1.0, far)
    st = [(0, '#0a0202'), (.12, '#1a0505'), (.26, '#330b0b'), (.40, '#541310'), (.52, '#741c16'), (.66, '#97301f'), (.82, '#c0583a'), (1, '#e09a70')]; col = np.stack([np.interp(L, [s for s, _ in st], [hexc(c)[i] for _, c in st]) for i in range(3)], -1); col = mix(col, col * np.array([.86, .92, 1.06]), np.clip(-light * .5, 0, .6)); Image.fromarray((np.clip(col, 0, 1) * 255 + .5).astype(np.uint8)).save(IMG / 'page.webp', quality=88, method=6, use_sharp_yuv=True); print('纸', (IMG / 'page.webp').stat().st_size // 1024, 'KB')

def burn():
    n = 1024; r = np.random.default_rng(21); fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.rfftfreq(n), indexing='ij'); f = np.hypot(fx, fy) * n
    def wrap(lo, hi, power, seed):
        """首尾相接的花纹：只留 lo 到 hi 之间的起伏"""
        g = np.random.default_rng(seed).normal(size=(n, n)); a = np.fft.irfft2(np.fft.rfft2(g) * np.where((f >= lo) & (f <= hi), np.maximum(f, 1) ** -power, 0), (n, n)); return (a / a.std()).astype(np.float32)
    def cells(count, seed, warp):
        """首尾相接的一块块；返回 离最近一块中心多远、离块缝多远（都按平均块宽算）"""
        q = np.random.default_rng(seed).uniform(0, n, (count, 2)); tile = np.concatenate([q + (a * n, b * n) for a in (-1, 0, 1) for b in (-1, 0, 1)]); from scipy.spatial import cKDTree; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); wx, wy = wrap(3, 40, 1.6, seed + 1) * warp, wrap(3, 40, 1.6, seed + 2) * warp; d, _ = cKDTree(tile).query(np.c_[(xx + wx).ravel(), (yy + wy).ravel()], k=2); d = d.reshape(n, n, 2) / (n / count ** .5); return d[..., 0].astype(np.float32), (d[..., 1] - d[..., 0]).astype(np.float32)
    # 缺口：火往纸里咬，一口口是圆的，两口之间留一个尖
    big, _ = cells(26, 5, 9.); small, _ = cells(210, 7, 4.); bite = -(big * .62 + small * .20) + wrap(1, 90, 1.7, 9) * .085 + wrap(40, 400, 1.2, 10) * .022
    # 炭：龟裂成一块块，块面鼓一点，缝是凹的
    _, e1 = cells(120, 11, 7.); _, e2 = cells(900, 13, 3.); char = np.minimum(e1 / .20, 1) ** .6 * .52 + np.minimum(e2 / .26, 1) ** .7 * .24 + wrap(6, 200, 1.3, 14) * .060 + wrap(80, 500, .8, 15) * .030
    fine = wrap(20, 500, .9, 16) * .5 + wrap(60, 500, .3, 17) * .5; unit = lambda a: np.clip((a - np.percentile(a, .4)) / (np.percentile(a, 99.6) - np.percentile(a, .4)), 0, 1); Image.fromarray((np.stack([unit(bite), unit(char), unit(fine)], -1) * 255 + .5).astype(np.uint8)).save(IMG / 'burn.webp', quality=92, method=6); print('花纹', (IMG / 'burn.webp').stat().st_size // 1024, 'KB')
for name in todo: globals()[name]()

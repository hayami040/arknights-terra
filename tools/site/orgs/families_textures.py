"""沃尔西尼：文件夹的皮、车线边、磨痕，内页纸，名牌的黑卡，插袋。全是算出来的，照 references/orgs/families/道具_带框_伺夜的文件夹.png 比。
用法（项目文件夹里）：art/r.sh tools/site/orgs/families_textures.py → site/orgs/families/img/{skin-out,skin-in,seam,wear,page,torn,plate,skyline}.webp"""
import pathlib
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np
from scipy.spatial import cKDTree

OUT = pathlib.Path(__file__).resolve().parents[3] / 'site/orgs/families/img'
hexa = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255  # noqa: E731


def save(name, rgb, alpha=None, q=88):
    a = np.clip(rgb, 0, 1)[..., ::-1]
    if alpha is not None:
        a = np.dstack([a, np.clip(alpha, 0, 1)])
    cv2.imwrite(str(OUT / name), (a * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 101 if q is None else q])


def wrap(a, s):
    """四边接得上的模糊"""
    sx, sy = s if isinstance(s, tuple) else (s, s)
    e = int(max(sx, sy) * 4) + 1
    e = min(e, min(a.shape) - 1)
    return cv2.GaussianBlur(np.pad(a, e, mode='wrap').astype(np.float32), (0, 0), sx, sigmaY=sy)[e:-e, e:-e]


def unit(a):
    return (a - a.mean()) / a.std()


def pebbles(n, count, rng, stretch=1.):
    """一粒粒的牛皮纹：离最近两颗种子差多少。四边接得上"""
    side = round(count ** .5)                                                        # 每格一颗、格里乱放：粒子大小才匀，像皮不像碎石
    grid = np.stack(np.meshgrid(np.arange(side), np.arange(side)), -1).reshape(-1, 2)
    p = (grid + rng.uniform(.08, .92, grid.shape)) * n / side
    tiled = np.concatenate([p + [i * n, j * n] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    tiled = tiled[((tiled > -90) & (tiled < n + 90)).all(1)]
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    warp = [unit(wrap(rng.standard_normal((n, n)), 9)) * 3.2 for _ in range(2)]
    q = np.stack([(x + warp[0]) * stretch, y + warp[1]], -1).reshape(-1, 2)
    d, who = cKDTree(tiled * [stretch, 1]).query(q, k=2, workers=4)
    return (d[:, 1] - d[:, 0]).reshape(n, n), who[:, 0].reshape(n, n)


def leather():
    """一张全粒面的老皮：大小不一的粒，粒缝深，几道拉伸的褶，粒顶磨亮、缝里积着油"""
    rng = np.random.default_rng(11)
    n = 1280
    a, who = pebbles(n, 14400, rng)
    b, _ = pebbles(n, 2100, rng, .8)
    crest = 1 - np.exp(-(a / 2.6) ** 1.5)
    big = 1 - np.exp(-(b / 3.4) ** 1.4)
    lift = np.random.default_rng(3).uniform(.72, 1, who.max() + 1)[who]              # 每粒高矮不一
    pores = np.clip(unit(wrap(rng.standard_normal((n, n)), .8)) - 2.3, 0, 1)
    drag = unit(wrap(rng.standard_normal((n, n)), (3.2, 40)))                       # 竖着的细褶
    folds = unit(wrap(rng.standard_normal((n, n)), 70))
    high = wrap(crest * lift, 1.5) * 1.55 + wrap(big, 2.2) * 1.5 + drag * .16 - pores * .35
    gx, gy = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) / 2, (np.roll(high, -1, 0) - np.roll(high, 1, 0)) / 2
    nrm = np.dstack([-gx * 1.25, -gy * 1.25, np.ones_like(gx)])
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    light = np.array([-.52, -.60, .66]); light /= np.linalg.norm(light)
    hit = np.clip(nrm @ light, 0, 1) / light[2]
    half = light + [0, 0, 1]; half /= np.linalg.norm(half)
    gloss = np.clip(nrm @ half, 0, 1) ** 46
    patch = np.clip(folds * .5 + .5, 0, 1)
    for name, tone in (('skin-out.webp', '#3c2a1e'), ('skin-in.webp', '#5a4230')):
        t = hexa(tone)
        c = t * (.34 + .66 * hit)[..., None] * (.66 + .34 * wrap(crest * big, 1.1))[..., None]
        c = c * (1 + (patch - .5)[..., None] * np.array([.12, .16, .20])) + (gloss * (.35 + .65 * patch))[..., None] * np.array([.115, .088, .062])
        save(name, c * t / c.mean((0, 1)), q=84)


def seam():
    """车线边：九宫格，每格 44；边上一段 80 长里有 5 针。只有明暗和线，颜色由底下的皮出"""
    S, L, F = 44, 80, 3
    W = S * 2 + L
    yy, xx = np.mgrid[0:W * F, 0:W * F] / F + .5 / F
    near_x = np.minimum(xx, W - xx) < np.minimum(yy, W - yy)
    corner = 8.
    cx, cy = np.minimum(xx, W - xx), np.minimum(yy, W - yy)
    inside = np.where((cx < corner) & (cy < corner), corner - np.hypot(corner - cx, corner - cy), np.minimum(cx, cy))
    lit = (near_x & (xx < W / 2)) | (~near_x & (yy < W / 2))                         # 光从左上来
    box = [np.zeros((W * F, W * F, 3)), np.zeros((W * F, W * F))]

    def over(colour, a):
        rgb, alpha = box
        a = np.clip(a, 0, 1)
        out = a + alpha * (1 - a)
        box[0] = np.where(out[..., None] > 0, (np.asarray(colour) * a[..., None] + rgb * (alpha * (1 - a))[..., None]) / np.maximum(out, 1e-6)[..., None], 0)
        box[1] = out

    over([.05, .025, .012], np.exp(-np.clip(inside, 0, 99) / 7.5) * .62)                # 切口打过蜡，边上深一圈
    over([1, .80, .56], np.exp(-((inside - 1.6) / .9) ** 2) * np.where(lit, .50, .12))   # 棱上磨亮的一线
    over([.01, .005, 0], np.clip(1 - inside / 1.0, 0, 1) * .7)
    over([.03, .015, .008], np.exp(-((inside - 15) / 2.0) ** 2) * .62)                  # 压线槽
    over([1, .84, .62], np.exp(-((inside - np.where(lit, 18.1, 12.0)) / 1.0) ** 2) * .15)
    over([.03, .015, .008], np.exp(-((inside - 21.5) / .8) ** 2) * .28)                 # 里面再压一道细线
    for x0, y0, dx, dy in ((S, 15, 1, 0), (S, W - 15, 1, 0), (15, S, 0, 1), (W - 15, S, 0, 1)):
        for i in range(-2, 7):
            c = (i + .5) * 16
            if (i < 0 and c < -24) or c > L + 24:
                continue
            u, v = (xx - x0) * dx + (yy - y0) * dy - c, (yy - y0) * dx + (xx - x0) * dy
            if dy and (i == -2 or c > L + 20):                                       # 角上只留横着那一针，两针不打架
                continue
            for end in (-6.1, 6.1):                                                  # 针眼
                over([.02, .01, .005], np.clip(1.7 - np.hypot(u - end, v - end * .16), 0, 1) * .85)
            v = v - u * .16
            r = np.hypot(np.maximum(np.abs(u) - 4.6, 0), v)
            over([.02, .01, .005], np.clip(2.6 - np.hypot(np.maximum(np.abs(u) - 4.8, 0), v - 1.3), 0, 1) * .42)
            ply = .5 + .5 * np.sin((u + v * 1.5) * 2.5)                                # 两股拧在一起
            round_ = np.clip(1 - (v / 1.75) ** 2, 0, 1) ** .5
            shade = (.44 + .40 * round_ + .20 * ply) * (1.08 - .16 * (v > .3))
            over(hexa('#c9ab80') * shade[..., None], np.clip((1.75 - r) * 2.4, 0, 1))
    small = lambda a: cv2.resize(a, (W * 2, W * 2), interpolation=cv2.INTER_AREA)  # noqa: E731
    pre = small(box[0] * box[1][..., None]); alpha = small(box[1] * (inside > 0))
    save('seam.webp', pre / np.maximum(small(box[1]), 1e-6)[..., None], alpha, None)


def wear():
    """整张皮上不重复的旧：手摸多的地方发亮，几道划痕，随文件夹拉伸，所以只放软的"""
    rng = np.random.default_rng(23)
    w, h = 1000, 640
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    dark, pale = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    cloud = unit(cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 60))
    fine = unit(cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 9))
    pale += np.clip(cloud * .5 + fine * .22 - .35, 0, 1) * .16
    dark += np.clip(-cloud * .5 - fine * .16 - .25, 0, 1) * .34
    for _ in range(70):                                                            # 划痕：有浅有深，长短不一
        a, r, t = rng.uniform((0, 0), (w, h)), rng.exponential(46) + 12, rng.normal(-.5, .5)
        bow = rng.normal(0, .12)
        q = np.array([[a[0] + np.cos(t + bow * k) * r * k, a[1] + np.sin(t + bow * k) * r * k] for k in np.linspace(0, 1, 12)])
        cv2.polylines(pale if rng.random() < .72 else dark, [np.round(q * 16).astype(np.int32)], False, float(rng.uniform(.10, .34)), 1, cv2.LINE_8, 4)
    pale, dark = cv2.GaussianBlur(pale, (0, 0), .7), cv2.GaussianBlur(dark, (0, 0), .7)
    a = np.clip(pale + dark, 0, .6)
    tone = (hexa('#d8ab78') * pale[..., None] + hexa('#120a05') * dark[..., None]) / np.maximum(pale + dark, 1e-5)[..., None]
    save('wear.webp', tone, a, 82)


def page():
    """内页纸：细纤维、一点云、几粒杂质。四边接得上"""
    rng = np.random.default_rng(12)
    m = 640
    fibre = unit(wrap(rng.standard_normal((m, m)), (2.6, .6)) + wrap(rng.standard_normal((m, m)), (.6, 2.4)))
    cloud = unit(wrap(rng.standard_normal((m, m)), 46))
    spots = np.clip(unit(wrap(rng.standard_normal((m, m)), 1.3)) - 3.3, 0, 1)
    hair = np.zeros((m, m), np.float32)
    for _ in range(46):
        a, t = rng.uniform(20, m - 20, 2), rng.uniform(0, 3.14)
        q = np.array([[a[0] + np.cos(t + k * .5) * 9 * k, a[1] + np.sin(t + k * .5) * 9 * k] for k in np.linspace(0, 1, 6)])
        cv2.polylines(hair, [np.round(q * 16).astype(np.int32)], False, 1., 1, cv2.LINE_8, 4)
    c = hexa('#dcd5c8') * (1 + fibre[..., None] * .013 + cloud[..., None] * np.array([.006, .009, .015]) - cv2.GaussianBlur(hair, (0, 0), .7)[..., None] * .10 - spots[..., None] * np.array([.10, .16, .24]))
    save('page.webp', c, q=88)


def torn():
    """撕过的纸边：一条横着的遮罩，下沿毛；底下露一线白茬"""
    rng = np.random.default_rng(31)
    w, h = 1200, 28
    walk = np.cumsum(rng.standard_normal(w)); walk -= np.linspace(walk[0], walk[-1], w)
    line = 13 + unit(cv2.GaussianBlur(walk[None].astype(np.float32), (0, 0), 6))[0] * 3.6 + rng.standard_normal(w) * .55
    y = np.arange(h)[:, None] + .5
    save('torn.webp', np.ones((h, w, 3)), np.clip(line[None] - y + .5, 0, 1), None)


def plate():
    """名牌的黑卡：哑光，左上到右下几道斜的刮痕，边角磨出底色（官方名牌就是这样）"""
    rng = np.random.default_rng(5)
    h, w = 200, 640
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    t = x + y * 1.35
    strokes = np.clip(np.sin(t * .61) + np.sin(t * .273 + 1.3) + np.sin(t * .097 + .4) - 1.05, 0, 1)
    broken = np.clip(unit(cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 1.1, sigmaY=5)) + .1, 0, 1)
    fade = np.clip(1.15 - np.hypot((x / w - .28) / .42, (y / h - .35) / .95), 0, 1)
    dust = np.clip(unit(cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), .9)) - 2.5, 0, 1)
    rag = unit(cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 3))
    edge = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    chips = np.clip(1.4 - edge / 1.5 + rag * .9 - .9, 0, 1)
    a = np.clip(strokes * broken * fade * .42 + dust * .30 + chips * .40, 0, .7)
    save('plate.webp', np.ones((h, w, 3)) * hexa('#cfc7bb'), a, None)


def skyline():
    """三家的名牌右下角那抹朱红：从角上刷出来的几笔，里面立着一座塔楼的剪影（官方家族地点的名牌都有）"""
    rng = np.random.default_rng(8)
    F, w, h = 6, 120, 56
    y, x = np.mgrid[0:h * F, 0:w * F] / F
    angle, away = np.arctan2(h + 10 - y, w + 26 - x), np.hypot(h + 10 - y, w + 26 - x)
    bristle = cv2.GaussianBlur(rng.standard_normal((1, 900)).astype(np.float32), (0, 0), 3.2)[0]; bristle /= bristle.std()
    hair = cv2.GaussianBlur(rng.standard_normal((1, 900)).astype(np.float32), (0, 0), .9)[0]; hair /= hair.std()
    at = np.clip((angle / (np.pi / 2) * 899).astype(int), 0, 899)
    reach = 104 - angle * 46 + bristle[at] * 7 + hair[at] * 3                        # 每根刷毛收笔的地方不一样远
    wash = np.clip((reach - away) / 5, 0, 1) * np.clip(1.05 - np.clip(hair[at] - .9, 0, 1) * np.clip((away - 46) / 40, 0, 1), 0, 1)
    m = np.zeros((h * F, w * F), np.uint8)
    q = lambda *p: cv2.fillPoly(m, [np.round(np.array(p, float) * F * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)  # noqa: E731
    q((98, 56), (99, 33), (97, 33), (97, 27), (99.5, 27), (99.5, 29.5), (102, 29.5), (102, 27), (105, 27), (105, 29.5), (107.5, 29.5), (107.5, 27), (110, 27), (110, 33), (108, 33), (109, 56))
    q((88, 56), (88, 44), (91, 41), (94, 44), (94, 56)); q((110, 56), (110, 40), (120, 37), (120, 56)); q((78, 56), (78, 49), (89, 48), (89, 56))
    black = m.astype(np.float32) / 255
    c = hexa('#bf3a28') * (1.04 - .16 * np.clip(hair[at], -1, 1) * .5)[..., None] * (1 - black[..., None]) + hexa('#1d1012') * black[..., None]
    small = lambda a: cv2.resize(a.astype(np.float32), (w * 2, h * 2), interpolation=cv2.INTER_AREA)  # noqa: E731
    save('skyline.webp', small(c), small(wash) * .92, None)


with ThreadPoolExecutor() as pool:
    for job in [pool.submit(f) for f in (leather, seam, wear, page, torn, plate, skyline)]:
        job.result()
print({f.name: f'{f.stat().st_size // 1024} KB' for f in sorted(OUT.glob('*.webp')) if not f.name.startswith(('push', 'city'))})

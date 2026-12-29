"""把拍好的图和“地形图”变成网页用的文件，放进 art/orgs/athenus/clay/web/（装进网页时整个文件夹拷到 site/orgs/athenus/img/clay/）。
用法：art/r.sh art/orgs/athenus/clay/export.py <地形文件夹> <照片文件夹> [front|back]
face-<i>.webp 512 正面；cast-<i>.webp 512 影子；well.webp 512 头像坑的内影：三种图同一个坐标，叠在一起就对齐，陶片半径占图的 1/2.2
back.webp 3072 背面
翻的时候用：skin-<i>.webp 1024 正面大图；relief-<i>.avif、relief-back.avif 朝向和光泽（红=左右朝向，绿=上下朝向，蓝=釉有多亮）；grain.avif 能无缝平铺的细砂；shapes.bin 十一片的轮廓和厚度"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage
import fields as f

WEB = f.HERE / 'web'
E = f.E
INSET = [0, 8, 20, 40, 70, 110, 160, 240]          # 从外沿往里几个千分之几取一次高低
MOUTH = [0, 8, 20, 40, 70]                          # 从孔边往外


def bleed(rgba, inside=.96):
    """透明的地方也填上旁边的颜色：显卡缩放、网页缩小时边上才不会发黑"""
    a = rgba[..., 3]
    far, at = ndimage.distance_transform_edt(a < inside, return_indices=True)
    rgb = rgba[..., :3][at[0], at[1]]
    return np.dstack([np.where((a >= inside)[..., None], rgba[..., :3], rgb), a])


def load(p, px):
    a = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    a = a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255)
    a = np.dstack([a[..., 2::-1], a[..., 3]])
    a = bleed(a)
    return np.clip(a if a.shape[0] == px else cv2.resize(a, (px, px), interpolation=cv2.INTER_AREA), 0, 1)


def crisp(a, amount, r):
    """缩小以后稍微收一收，边缘利落；只动亮度不动透明度"""
    rgb = a[..., :3]
    return np.dstack([np.clip(rgb + (rgb - cv2.GaussianBlur(rgb, (0, 0), r)) * amount, 0, 1), a[..., 3]])


def webp(a, name, q):
    p = WEB / name
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p, quality=q, alpha_quality=96, method=6, exact=True)
    print(name, a.shape[0], p.stat().st_size // 1024, 'KB', flush=True)


def avif(a, name, q):
    p = WEB / name
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p, quality=q, subsampling='4:4:4', speed=2)
    print(name, a.shape[0], p.stat().st_size // 1024, 'KB', flush=True)


def relief(d, px):
    """高低变成朝向：红绿两格存法线的左右、上下，蓝格存光泽"""
    n = d['z'].shape[0]
    z = np.maximum(d['z'].astype(np.float32), -f.THICK - .02)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8 / (2 * E / n), cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8 / (2 * E / n)
    k = 1 / np.sqrt(1 + gx * gx + gy * gy)
    m = np.dstack([-gx * k, -gy * k, d['gloss'].astype(np.float32)])
    _, at = ndimage.distance_transform_edt(d['cover'] < .003, return_indices=True)          # 先算朝向再往外填：先填高低的话，边上会冒一圈梳子齿
    m = m[at[0], at[1]]
    m = cv2.resize(m, (px, px), interpolation=cv2.INTER_AREA)
    return np.dstack([m[..., :2] * .5 + .5, m[..., 2]])


def outline(d, K):
    """每个方向上：外沿在哪、往里几步各多高；中孔同样"""
    n = d['z'].shape[0]
    z = cv2.medianBlur(np.maximum(d['z'].astype(np.float32), -f.THICK), 5)
    cover = cv2.GaussianBlur(np.clip(d['cover'].astype(np.float32), -.02, .02), (0, 0), .8)
    t = np.arange(K) / K * 2 * math.pi
    at = lambda a, r: ndimage.map_coordinates(a, [(r * np.sin(t)[:, None] + E) / (2 * E) * n - .5, (r * np.cos(t)[:, None] + E) / (2 * E) * n - .5], order=1, mode='nearest')
    r = np.arange(1.06, .45, -.0004)[None] * np.ones((K, 1))
    rim = r[np.arange(K), np.argmax(at(cover, r) > 0, 1)]
    edge = at(z, rim[:, None] - .001 - np.array(INSET)[None] / 1000)
    full = np.median(rim)
    snapped = np.clip((full - .012 - rim) / .006, 0, 1)                 # 这一段的侧面是断口，不是原来的边
    if cover[n // 2, n // 2] < 0:
        r = np.arange(.12, .40, .0004)[None] * np.ones((K, 1))
        hole = r[np.arange(K), np.argmax(at(cover, r) > 0, 1)]
        mouth = at(z, hole[:, None] + .001 + np.array(MOUTH)[None] / 1000)
    else: hole, mouth = np.zeros(K), np.zeros((K, len(MOUTH)))
    wet = at(d['gloss'].astype(np.float32), rim[:, None] - .006)[:, 0]
    wet_in = at(d['gloss'].astype(np.float32), hole[:, None] + .006)[:, 0] if hole.any() else np.zeros(K)
    level = lambda v: np.clip(np.round((v + .115) / .15 * 255), 0, 255).astype(np.uint8)
    return b''.join([np.round(rim * 50000).astype('<u2').tobytes(), np.round(hole * 50000).astype('<u2').tobytes(), level(edge).tobytes(), level(mouth).tobytes(),
                     (snapped * 255).astype(np.uint8).tobytes(), (np.clip(wet, 0, 1) * 255).astype(np.uint8).tobytes(), (np.clip(wet_in, 0, 1) * 255).astype(np.uint8).tobytes()])


def well(px=512, big=2048):
    """头像坑的内影：左上两道边挡住光，影子落在坑底；四周再有一圈很窄的暗。只有透明度，盖在头像上面"""
    s = f.Sheet(big, 1)
    ap = f.PIT * f.COS30
    q = f.six(s) - ap
    floor = q < 0
    deep, el = .062, 40
    long = deep / math.tan(math.radians(el))
    shade = np.zeros_like(s.R)
    m = big / (2 * E)
    rim = (q > .004).astype(np.float32)
    steps = 14
    for i in range(steps):                                                # 坑沿一层层往右下挪，越远越虚
        k = (i + .5) / steps
        a = math.radians(50)
        moved = ndimage.shift(rim, (math.sin(a) * long * k * m, math.cos(a) * long * k * m), order=1, mode='nearest')
        shade = np.maximum(shade, cv2.GaussianBlur(moved, (0, 0), (.0015 + .012 * k) * m))
    near = np.exp(-np.clip(-q, 0, 9) / .022) * .34 + np.exp(-np.clip(-q, 0, 9) / .007) * .30
    a = np.clip(1 - (1 - shade * .66) * (1 - near), 0, 1) * ramp_in(q, m)
    a = cv2.resize(a.astype(np.float32), (px, px), interpolation=cv2.INTER_AREA)
    return np.dstack([np.ones_like(a)[..., None] * np.array([26, 13, 7], np.float32) / 255, a])


ramp_in = lambda q, m: np.clip(-q * m + .5, 0, 1)


def grain(px=384):
    """无缝平铺的细砂：红绿是朝向，蓝是深浅。放到很大时补上照片里没有的细处"""
    q = np.random.default_rng(3)
    wrap = lambda a, s: ndimage.gaussian_filter(a, s, mode='wrap')
    unit = lambda a: (a - a.mean()) / a.std()
    h = unit(wrap(q.normal(size=(px, px)), .7)) * .60 + unit(wrap(q.normal(size=(px, px)), 1.6)) * .55 + unit(wrap(q.normal(size=(px, px)), 5)) * .45
    yy, xx = np.mgrid[:px, :px]
    def dots(count, lo, hi):                                              # 一粒粒的砂和砂眼，边是清楚的
        m = np.zeros((px, px))
        for _ in range(count):
            x, y, r = q.uniform(0, px), q.uniform(0, px), lo + (hi - lo) * q.random() ** 2.5
            dx, dy = (xx - x + px / 2) % px - px / 2, (yy - y + px / 2) % px - px / 2
            m = np.maximum(m, np.clip(r + .5 - np.hypot(dx, dy * q.uniform(.8, 1.4)), 0, 1) * q.uniform(.4, 1))
        return m
    pit, pale = dots(520, .5, 2.6), dots(420, .5, 2.0)
    h = h - pit * 2.6 + pale * 1.2
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    tone = unit(wrap(q.normal(size=(px, px)), .7)) * .45 + unit(wrap(q.normal(size=(px, px)), 3)) * .25 - pit * 2.0 + pale * 1.8
    return np.dstack([.5 - gx * .15, .5 - gy * .15, .5 + tone * .12]).astype(np.float32)


if __name__ == '__main__':
    maps, shots = map(pathlib.Path, sys.argv[1:3])
    only = sys.argv[3] if len(sys.argv) > 3 else 'front back'          # 只重出一面时写 front 或 back
    WEB.mkdir(exist_ok=True)
    shapes = []
    for i in range(10):
        with np.load(maps / f'front-{i}.npz') as d: d = {k: d[k] for k in d.files}
        shapes.append(outline(d, 720))
        if 'front' not in only: continue
        avif(relief(d, 768), f'relief-{i}.avif', 72)
        a = load(shots / f'face-{i}.png', 1024)
        webp(a, f'skin-{i}.webp', 86)
        webp(crisp(cv2.resize(a, (512, 512), interpolation=cv2.INTER_AREA), .35, .9), f'face-{i}.webp', 90)
        c = cv2.imread(str(shots / f'cast-{i}.png'), cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 65535
        x = np.abs((np.arange(512) + .5) / 256 - 1)
        fade = np.clip((1 - np.maximum(*np.meshgrid(x, x))) / .02, 0, 1)
        webp(np.dstack([np.ones((512, 512, 1), np.float32) * np.array([54, 27, 12], np.float32) / 255, c * .80 * fade]), f'cast-{i}.webp', 88)
    webp(well(), 'well.webp', 92)
    avif(grain(), 'grain.avif', 80)
    with np.load(maps / 'back.npz') as d: d = {k: d[k] for k in d.files}
    shapes.append(outline(d, 1440))
    (WEB / 'shapes.bin').write_bytes(b''.join(shapes))
    print('shapes.bin', (WEB / 'shapes.bin').stat().st_size // 1024, 'KB')
    if 'back' in only:
        avif(relief(d, 2048), 'relief-back.avif', 66)
        webp(load(shots / 'back.png', 3072), 'back.webp', 84)

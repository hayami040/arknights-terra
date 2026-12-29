"""档案里那幅布上的大字：每个名字写成一张带透明的墨图。照正片 0:52 的长幅：厚墨，边是干净的，起收笔圆，收笔的地方带一点飞白。
用法：art/r.sh art/orgs/sui/brush.py [名字 …]        不写名字就全部重出，约 20 秒
写 site/orgs/sui/img/name-<第几个>.webp 和 site/orgs/sui/names.js（网页按名字找图、四边留了多少）
字用这台电脑自带的“报隶-简”，只在本机看；要公开得换成可商用的字"""
import glob, json, multiprocessing, pathlib, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as DT, map_coordinates, convolve
R = pathlib.Path(__file__).resolve().parents[3]; SITE = R / 'site/orgs/sui'; IMG = SITE / 'img'
FONT = glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/Baoli.ttc')[0]
INK, EDGE = (18, 15, 12), 8                                                                   # 墨色；四边多留几格（字格是 100），洇出去的墨才不会被切掉
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def field(g, shape, s): v = G(g.normal(size=shape), s); return v / v.std()


def written(name, unit):
    """一个个字竖着排，字格、字距和 logos.js 里的一样；转角磨圆一点，像毛笔不像刀刻"""
    gap = .98 if len(name) > 1 else 1; e = EDGE * unit / 100; im = Image.new('L', (round(unit + 2 * e), round(len(name) * gap * unit + 2 * e))); f = ImageFont.truetype(FONT, round(unit * .78)); d = ImageDraw.Draw(im)
    for k, c in enumerate(name): b = f.getbbox(c); d.text((e + (unit - b[2] - b[0]) / 2, e + k * gap * unit + (unit - b[3] - b[1]) / 2), c, 255, font=f)
    m = np.asarray(im, np.float32) / 255; return np.clip((G(m, .012 * unit) - .47) * 7 + .5, 0, 1)


def ends(m, unit):
    """每一笔收在哪、往哪个方向收：把字削成骨架，找只连着一个点的头；朝右、朝下的才是收笔"""
    k = 160 / unit; a = (cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) > .5).astype(np.uint8); a = np.pad(a, 1)
    ring = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
    while True:                                                                               # Zhang–Suen 细化
        before = a.sum()
        for odd in (0, 1):
            p = [np.roll(a, (-dy, -dx), (0, 1)) for dy, dx in ring]; n = sum(p); turns = sum(((p[i] == 0) & (p[(i + 1) % 8] == 1)).astype(np.uint8) for i in range(8))
            c = (p[0] * p[2] * p[4] == 0) & (p[2] * p[4] * p[6] == 0) if not odd else (p[0] * p[2] * p[6] == 0) & (p[0] * p[4] * p[6] == 0); a = a * (1 - ((a == 1) & (n >= 2) & (n <= 6) & (turns == 1) & c)).astype(np.uint8)
        if a.sum() == before: break
    _, (iy, ix) = DT(a == 0, return_indices=True); nearest = iy * a.shape[1] + ix                                           # 每一点归离它最近的那截骨架：飞白只画在自己那一笔上，不串到隔壁
    near = convolve(a.astype(int), np.ones((3, 3), int), mode='constant') - a; out = []
    for y, x in zip(*np.where((a == 1) & (near == 1))):
        seen = [(y, x)]; here = (y, x)
        for _ in range(26):                                                                   # 顺着骨架往回走一截，定方向
            nxt = [(here[0] + dy, here[1] + dx) for dy, dx in ring if a[here[0] + dy, here[1] + dx] and (here[0] + dy, here[1] + dx) not in seen]
            if len(nxt) != 1 and len(seen) > 3: break
            if not nxt: break
            here = nxt[0]; seen.append(here)
        if len(seen) < 21: continue
        v = np.array([seen[0][0] - seen[-1][0], seen[0][1] - seen[-1][1]], float); v /= np.hypot(*v)
        if v[1] > .35 or v[0] > .75 or (v[0] > .3 and v[1] < -.3): mine = np.isin(nearest, [q[0] * a.shape[1] + q[1] for q in seen])[1:-1, 1:-1].astype(np.float32); out.append((len(seen) / k, (y - 1) / k, (x - 1) / k, v[0], v[1], G(cv2.resize(mine, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR), .012 * unit)))
    return sorted(out, key=lambda e: -e[0])


def inked(name, seed, unit):
    m = written(name, unit); g = np.random.default_rng(seed); h, w = m.shape; y, x = np.mgrid[:h, :w].astype(np.float32); k = unit / 100
    weave = .5 + .25 * np.sin(x * 2 * np.pi / (1.15 * k) + field(g, m.shape, 6) * .8) + .25 * np.sin(y * 2 * np.pi / (1.25 * k) + field(g, m.shape, 6) * .8)
    # 边：大体是干净的，只有墨顺着经纬线洇出去的一点点毛
    q = map_coordinates(m, [y + (field(g, m.shape, (1.5 * k, .28 * k)) * .07 + field(g, m.shape, 6 * k) * .22) * k, x + (field(g, m.shape, (.28 * k, 1.5 * k)) * .07 + field(g, m.shape, 6 * k) * .22) * k], order=1); q = np.clip((G(q, .30 * k) - .48 + (weave - .5) * .04) * 3.4 + .5, 0, 1); inside = DT(m > .5) / k
    # 飞白：收笔前一截，笔毛分开，拉出几道顺着笔画的白
    white = np.zeros_like(m)
    for long, ey, ex, dy, dx, mine in ends(m, unit)[:2 * len(name)]:                           # 每个字最多两笔带飞白
        t = ((y - ey) * dy + (x - ex) * dx) / k; s = ((x - ex) * dy - (y - ey) * dx) / k; reach = min(long / k * .9, g.uniform(17, 26)); wide = 9.5
        hair = np.interp(s + field(g, m.shape, 9 * k) * .35, np.linspace(-14, 14, 140), (lambda v: v / v.std())(G(g.normal(size=140), 1.15) + .5 * G(g.normal(size=140), .6))) + .55 * field(g, m.shape, 2.2 * k) + (weave - .5) * .8
        zone = sm(-reach, -reach * .18, t) * sm(wide, wide * .72, np.abs(s)) * sm(.35, .65, mine); white = np.maximum(white, sm(2.5 - 2.05 * zone, 2.95 - 2.05 * zone, hair) * (zone > .02))
    pool = sm(1.7, .2, inside) * .03; pale = sm(-.4, 1.6, field(g, m.shape, 22 * k)) * sm(.4, 3, inside) * .08                              # 墨边略深；肚里有几处略浅，布纹露出来一点
    a = q * np.clip(.95 + pool - pale - .06 * (1 - weave) * (1 + 3 * pale), 0, .985) * (1 - white * .86); outside = DT(m <= .5) / k
    return np.clip(np.maximum(a, .10 * np.exp(-outside / 1.3) * (1 - q)), 0, 1)


def one(job):
    i, name = job; unit = 800 if len(name) == 1 else 600; a = inked(name, 60 + i, unit); out = np.empty((*a.shape, 4), np.uint8); out[..., :3] = INK; out[..., 3] = (a * 255 + .5).astype(np.uint8)
    f = IMG / f'name-{i}.webp'; Image.fromarray(out).resize((round(a.shape[1] / 2), round(a.shape[0] / 2)), Image.LANCZOS).save(f, quality=50, alpha_quality=86, method=6); return f.stat().st_size


if __name__ == '__main__':
    names = json.load(open(R / 'tools/site/orgs/sui.json'))['guestOrder']; jobs = [(i, n) for i, n in enumerate(names) if not sys.argv[1:] or n in sys.argv[1:]]
    with multiprocessing.get_context('fork').Pool(6) as pool: sizes = pool.map(one, jobs, 1)
    size = lambda n: [100 + 2 * EDGE, round(len(n) * (98 if len(n) > 1 else 100) + 2 * EDGE, 1)]
    (SITE / 'names.js').write_text(f'// 由 art/orgs/sui/brush.py 写的，不要手改。档案里的大字：第几张图、宽、高；字格是 100，四边各多留 {EDGE}\nexport const EDGE = {EDGE}\nexport const WRITTEN = ' + json.dumps({n: [i, *size(n)] for i, n in enumerate(names)}, ensure_ascii=False) + '\n')
    print('写了', len(jobs), '个名字，共', sum(sizes) // 1024, 'KB')

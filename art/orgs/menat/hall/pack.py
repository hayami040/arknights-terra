"""把渲好的图调色、裁好，装进 site/orgs/menat/img/。art/r.sh pack.py wide|tall|both [big] [small] [booth]，后面不写就全做"""
import pathlib, runpy, sys, math, numpy as np, cv2
from PIL import Image, ImageDraw
H = pathlib.Path(__file__).resolve().parent; ROOT = H.parents[3]; O = ROOT / 'out/orgs/menat/hall'; I = ROOT / 'site/orgs/menat/img'; sys.path.insert(0, str(H)); from tone import tone
P = runpy.run_path(str(H / 'plan.py')); A = sys.argv[1:]; views = ('wide', 'tall') if A[0] == 'both' else (A[0],); DO = A[1:] or ['big', 'small', 'booth']; load = lambda n: np.load(O / f'{n}.npy').astype(np.float32)
def save(a, name, q=84, **k): a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(a).save(I / name, quality=q, method=6, **k); print(name, a.shape[1], a.shape[0], round((I / name).stat().st_size / 1024), 'KB')
def feather(h, w, r): y, x = np.mgrid[0:h, 0:w]; d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); t = np.clip(d / r, 0, 1); return t * t * (3 - 2 * t)
for v in views:
    V = P['VIEWS'][v]; l, t, r, b = V.pad; names = P['PEOPLE_ORDER']; ax, ay = V.W + l + r, V.H + t + b
    if 'big' in DO:
        for n, file, ev, air, much in (('bare', 'empty', 1.12, 'd', .9), ('day', 'day', 1.12, 'd', .9), ('off', 'off', 1.1, 'n', .65), ('lit', 'all', 1.1, 'n', .65)):
            a = load(f'big_{v}_{file}'); a = tone(a, ev, load(f'air_{v}_{air}'), much, a.shape[1] / ax); save(a, f'{v}-{n}.webp', 85)
            if n == 'lit':                                        # 没有头像的人，水晶里刻的东西裁成小图，单子里用
                z = a.shape[1] / ax; im = Image.fromarray((a * 255).astype(np.uint8))
                if v == 'wide':
                    for m, q in {**V.people, **V.past}.items():
                        if (ROOT / f'references/people/avatar/头像_{m}.png').exists(): continue
                        x, y, rr = (q[0] + l) * z, (q[1] + t) * z, q[2] * z * (.76 if m in V.people else .83); im.crop([round(c) for c in (x - rr, y - rr, x + rr, y + rr)]).resize((112, 112), Image.LANCZOS).save(I / f'gem-{names.index(m)}.webp', quality=88)
    if 'small' in DO:
        base = load(f'w_{v}_none'); C = []; h, w = base.shape[:2]; s = w / ax; yy, xx = np.mgrid[0:h, 0:w]
        for n in names:                                           # 每处的光各有几成来自谁；谁都照不到的地方归最近的人
            q = {**V.people, **V.past}[n]; x, y, rr = (q[0] + l) * s, (q[1] + t) * s, q[2] * s; c = np.maximum(load(f'w_{v}_{n}') - base, 0).mean(-1); c = cv2.GaussianBlur(np.where(c > .0015, c, 0), (0, 0), 1.1); near = np.exp(-np.sqrt(((xx - x) / rr) ** 2 + ((yy - y) / rr / 1.4) ** 2) * 1.6); C.append(c + near * .012 + 1e-7 / (1 + ((xx - x) ** 2 + (yy - y) ** 2)))
            inside = (np.abs(xx - x) < rr * 1.08) & (np.abs(yy - y) < rr * 1.22); C[-1] = np.where(inside, C[-1] + 40., C[-1])          # 自己的水晶整块归自己
        C = np.stack(C); C /= C.sum(0); C = np.stack([cv2.GaussianBlur(c, (0, 0), .8) for c in C]); C /= C.sum(0); atlas = np.zeros((h * 4, w * 4)); [atlas.__setitem__((slice(i // 4 * h, i // 4 * h + h), slice(i % 4 * w, i % 4 * w + w)), c) for i, c in enumerate(C)]; save(np.repeat(atlas[..., None], 3, -1), f'{v}-atlas.webp', 92)
        z = np.clip(load(f'zones_{v}'), 0, 1); k = z.shape[1] / ax; flame = cv2.GaussianBlur(z[..., 1], (0, 0), 9 * k) * 14 + cv2.GaussianBlur(z[..., 1], (0, 0), 3 * k) * 4; z = np.stack([cv2.GaussianBlur(z[..., 0], (0, 0), 1.2), np.clip(flame + z[..., 1], 0, 1), cv2.GaussianBlur(z[..., 2], (0, 0), 1.5)], -1); save(z, f'{v}-zones.webp', 88)
        m = np.clip(load(f'mask_{v}')[..., 0], 0, 1); m = cv2.resize(m, (ax // 3, ay // 3), interpolation=cv2.INTER_AREA); save(np.concatenate([np.ones((*m.shape, 3)), m[..., None]], -1), f'{v}-floor.webp', 90)
    if 'booth' in DO:
        a = tone(load(f'b_{v}_空'), 1.05, None, 1., load(f'b_{v}_空').shape[1] / ax); save(a, f'{v}-booth.webp', 85)
        for i, n in enumerate(names): a = tone(load(f'b_{v}_{n}'), 1.05, None, 1., 2.); save(np.concatenate([a, feather(*a.shape[:2], 26)[..., None]], -1), f'{v}-stand-{i}.webp', 86)
        for n in ('paper', 'rod'):
            a = tone(load(f'p_{v}_{n}'), 1.05, None, 1., 2.); m = np.clip(load(f'p_{v}_{n}only{n}')[..., 3], 0, 1)
            if n == 'rod': y = np.where(m.max(1) > .5)[0]; a, m = a[y[0] - 6:y[-1] + 7], m[y[0] - 6:y[-1] + 7]
            save(np.concatenate([a, m[..., None]], -1), f'{v}-{n}.webp', 88)

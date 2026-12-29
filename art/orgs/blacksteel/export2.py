"""靶场和钢牌：渲好的图调色、转成网页图，写 site/orgs/blacksteel/img/。没有头像的人用的钢徽、头像上那层凹进去的影子也在这里算。
用法：art/r.sh art/orgs/blacksteel/export2.py 渲染文件夹 [room layers face glass dust 里挑几样，不写就全做]
渲染文件夹里要有 wide-lit.png wide-dim.png tall-…、wide-girder.png wide-bench.png、plates/wide-0.png …、small/end.png（final2.sh 出）"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
P = pathlib.Path(__file__).resolve().parents[3]; I = P / 'site/orgs/blacksteel/img'; HERE = P / 'art/orgs/blacksteel'; SRC = pathlib.Path(sys.argv[1]); DO = sys.argv[2:] or ['room', 'layers', 'face', 'glass', 'dust']; PLAN = json.loads((HERE / 'plan.json').read_text()); G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), float(s))
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32)
def save(n, a, q=86):
    a = a if isinstance(a, Image.Image) else Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); a.save(I / f'{n}.webp', quality=q, method=6); print(n, a.size, (I / f'{n}.webp').stat().st_size // 1024, 'KB')
def tone(v):
    """照书图的颜色：暗处橄榄褐，亮处冷白，中间收一点饱和"""
    g = (v @ np.array([.299, .587, .114], np.float32))[..., None]; sat = (v.max(-1, keepdims=True) - v.min(-1, keepdims=True)); v = g + (v - g) * (.90 + .22 * np.clip(sat * 1.6, 0, 1)); v = v * (1 - .10 * (1 - v)); v = v + (v - .5) * .10 * (1 - np.abs(v * 2 - 1)); return v * (np.array([1.015, 1.0, .955], np.float32) * (1 - g) + np.array([.985, 1.0, .995], np.float32) * g) + np.array([.020, .019, .013], np.float32) * (1 - g) ** 4
if 'room' in DO:
    for kind in ('wide', 'tall'):
        for what in ('lit', 'dim'):
            f = SRC / f'{kind}-{what}.png'
            if not f.exists(): continue
            v = np.asarray(Image.open(f).convert('RGB')).astype(np.float32) / 255; h, w = v.shape[:2]; u = w / PLAN[kind]['canvas'][0]; lin = v ** 2.2; hi = np.clip(lin - .50, 0, None); lin = lin + sum(G(hi, 1440 * u * s) * k for s, k in ((.003, .35), (.011, .45), (.034, .55))) * np.array([.94, 1.02, 1.03], np.float32); v = tone(np.clip(lin, 0, 1) ** (1 / 2.2))
            cw, ch = PLAN[kind]['canvas']; sw, sh = PLAN[kind]['sheet']; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x = (xx / u - (cw - sw) / 2) / sw; y = (yy / u - (ch - sh) / 2) / sh          # 0～1 是底稿那一块
            v = v * (1 - .30 * step(.40, .86, np.hypot((x - .5) * 1.02, (y - .47) * .92)))[..., None]
            if kind == 'wide': v = v * (1 - .34 * np.exp(-(((x - .075) / .12) ** 2 + ((y - .085) / .07) ** 2)))[..., None]          # “黑钢国际”四个字底下压暗一点
            r = np.random.default_rng(3); n = G(r.normal(size=(h, w)).astype(np.float32), max(.6, .42 * u)); v = v + (n / n.std() * .0085 * (.5 + 1.0 * (1 - np.abs(v.mean(-1) * 2 - .7))).clip(.3, 1.2))[..., None]; im = Image.fromarray((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8))
            for q in ((4200, 3000, 2100) if kind == 'wide' else (2000, 1300)): save(f"room-{kind}{'-dim' if what == 'dim' else ''}-{q}", im.resize((q, round(q * ch / cw)), 3), 84)
def layer(f): a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32) / 255; return np.dstack([np.clip(tone(a[..., :3]), 0, 1), a[..., 3]])
def shrink(a, w, h):
    """缩小：先乘上透明度，边上才不发黑"""
    b = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]); b = cv2.resize(b, (w, h), interpolation=cv2.INTER_AREA); return np.dstack([b[..., :3] / np.maximum(b[..., 3:], 1e-3), b[..., 3]])
if 'layers' in DO:
    for kind in ('wide', 'tall'):
        cw = PLAN[kind]['canvas'][0]
        for n, hh in (('girder', 96), ('bench', 170)):
            if (SRC / f'{kind}-{n}.png').exists(): a = layer(SRC / f'{kind}-{n}.png'); save(f'{n}-{kind}', shrink(a, cw * 2, hh * 2) if a.shape[1] > cw * 2 else a, 86)
        for i, (px, py, s) in enumerate(PLAN[kind]['at'].values()):
            f = SRC / f'plates/{kind}-{i}.png'
            if not f.exists(): continue
            a = layer(f); w = round(s * 1.70 * 2.2); save(f'plate-{kind}-{i}', shrink(a, w, round(w * 2.2 / 1.7)), 88)
            # 吊杆：拿这块牌子顶上的一小段，竖着接得起来；每个人那里的光不一样，各存一根
            h_, w_ = a.shape[:2]; k = round(w_ * .5); half = round(.034 / (12.0 if kind == 'wide' else 8.4) * PLAN[kind]['focal'] * w_ / (s * 1.7)); t = a[round(h_ * .01):round(h_ * .05), k - half:k + half].mean(0); r = np.random.default_rng(2 + i); m = G(r.normal(size=(240, 1)).astype(np.float32), 9); m = 1 + m / m.std() * .05; o = np.repeat(t[None], 240, 0); o[..., :3] *= m[:, :, None]; save(f'rod-{kind}-{i}', cv2.resize(o, (16, 240), interpolation=cv2.INTER_AREA), 92)
    if (SRC / 'small/end.png').exists(): a = layer(SRC / 'small/end.png'); a[..., :3] = np.clip(a[..., :3] * 1.45, 0, 1); save('end', a, 92)

HX = lambda w, h, k=1., dx=0., dy=0.: np.array([[w / 2 + dx + k * w / 2 * x, h / 2 + dy + k * h / 2 * y] for x, y in ((0, -1), (1, -.5), (1, .5), (0, 1), (-1, .5), (-1, -.5))])
def fill(w, h, pts, soft=0.): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(np.asarray(q) * 16).astype(np.int32) for q in pts], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; return G(m, soft) if soft else m
if 'face' in DO:
    # 钢徽：照《不义之财》PV 0:47 那枚。拉丝的钢，外缘一圈台阶、一道黑槽，里面斜纹、菱形黑底、上下人字、黄的 BS。字不写
    sys.path.insert(0, str(HERE)); from logo import mark  # noqa: E402
    w, h = 720, 831; r = np.random.default_rng(6); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); hexd = cv2.distanceTransform(np.pad((fill(w, h, [HX(w, h)]) > .5).astype(np.uint8), 2), cv2.DIST_L2, 5)[2:-2, 2:-2] / w          # 离外边多远
    H = np.zeros((h, w), np.float32); black = np.zeros_like(H); gold = np.zeros_like(H); cx, cy = w / 2, h / 2; H += .020 * step(.0, .018, hexd) - .012 * step(.050, .058, hexd); groove = step(.060, .066, hexd) * step(.092, .086, hexd); H -= .014 * groove; black += groove; inner = step(.104, .110, hexd); H -= .008 * inner
    hz = step(.50, .54, np.abs(((xx * .72 + yy) / 64) % 1 - .5) * 2) * step(.128, .134, hexd) * step(.30, .36, np.abs(xx - cx) / w) * .85; H += .006 * step(.128, .134, hexd); panel = [(cx + 1.10 * a, cy + 1.10 * b) for a, b in ((-252, 0), (-206, -118), (-96, -118), (0, -196), (96, -118), (206, -118), (252, 0), (206, 118), (96, 118), (0, 196), (-96, 118), (-206, 118))]; pm = fill(w, h, [panel]); big = fill(w, h, [(np.array(panel) - [cx, cy]) * 1.085 + [cx, cy]]); black = np.maximum(black, hz * (1 - big)); H += .010 * big; black = np.maximum(black, pm); H -= .010 * pm; line = fill(w, h, [(np.array(panel) - [cx, cy]) * .955 + [cx, cy]]) - fill(w, h, [(np.array(panel) - [cx, cy]) * .925 + [cx, cy]]); gold = np.maximum(gold, line)
    k = 372 / 428; bs = fill(w, h, [c * k + [cx - (40 + 214) * k, cy - (96.6 + 124.7) * k] for c in mark().poly()]); gold = np.maximum(gold, bs)
    for s in (-1, 1): gold = np.maximum(gold, fill(w, h, [[(cx, cy + s * 187), (cx + 66, cy + s * 137), (cx + 66, cy + s * 128), (cx - 66, cy + s * 128), (cx - 66, cy + s * 137)]]))
    H += .012 * gold; brush = G(r.normal(size=(h, w * 2)).astype(np.float32), .6); brush = cv2.warpAffine(cv2.blur(brush, (91, 1)), cv2.getRotationMatrix2D((w, cy), 32, 1.25) + np.array([[0, 0, -w / 2], [0, 0, 0]]), (w, h), borderMode=cv2.BORDER_REFLECT); brush /= brush.std(); cloud = cv2.resize(r.normal(size=(9, 8)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); fine = cv2.resize(r.normal(size=(80, 70)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    Z = G(H, 1.3) * w; gy, gx = np.gradient(Z); n = np.dstack([-gx, -gy, np.full_like(Z, 1.)]) + np.dstack([brush * .035, brush * .055, 0 * brush]); n /= np.linalg.norm(n, axis=2, keepdims=True); L = np.array([-.42, -.72, .55]); L = L / np.linalg.norm(L); d = np.clip(n @ L, 0, 1); hv = L + [0, 0, 1]; hv = hv / np.linalg.norm(hv); sp = np.clip(n @ hv, 0, 1) ** 26; sweep = .72 + .50 * np.exp(-(((xx * .80 + yy * .62) / w - .42) / .20) ** 2) + .16 * cloud * .5
    steel = np.array([.58, .60, .61]) * ((.34 + .66 * d) * sweep)[..., None] + (sp * .50 * sweep)[..., None] * np.array([.95, 1, 1]); dark = np.array([.030, .032, .034]) * (1 + 1.2 * d)[..., None] + (sp * .10)[..., None]; yel = np.array([1.05, .98, .44]) * ((.46 + .62 * d) * (.86 + .26 * (sweep - .72)))[..., None] + (sp * .22)[..., None] * np.array([1, .95, .7])
    chips = cv2.resize(r.normal(size=(230, 200)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); worn = step(1.75, 2.1, chips + cloud * .35 + fine * .30 + brush * .25); gm = np.clip(gold * (1 - worn * .75), 0, 1)[..., None]; bm = np.clip(black, 0, 1)[..., None]; c = steel * (1 - bm) + dark * bm; c = c * (1 - gm) + yel * gm; ao = np.clip(1 - 9. * np.clip(G(H, 9) - H, 0, None), .4, 1); grime = 1 - .26 * step(-.2, 1.4, cloud + fine * .4); c = c * (ao * grime)[..., None]; save('face', np.dstack([np.clip(c, 0, 1) ** .92, np.ones((h, w))]), 90)
if 'glass' in DO:
    # 头像嵌在牌子的凹槽里：左上边压下来一道影子，表面有一层薄玻璃的反光
    w, h = 400, 462; m = fill(w, h, [HX(w, h, .985)]); sh = 1 - G(fill(w, h, [HX(w, h, .985, 9, 13)]), 7); rim = 1 - G(fill(w, h, [HX(w, h, .985)]), 4); a = np.clip(sh * .62 + rim * .35, 0, .8) * m; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); t = (xx + yy * .55) / w; gl = (step(.46, .50, t) * step(.86, .70, t) * .055 + step(.93, .95, t) * step(1.03, 1.0, t) * .045) * step(.95, .2, yy / h) * m; A_ = a + gl * (1 - a); save('glass', np.dstack([np.repeat((gl * (1 - a) / np.maximum(A_, 1e-4))[..., None], 3, 2), A_]), 90)
if 'dust' in DO:
    # 光里的浮尘，两层，四边接得上；网页里慢慢飘
    for name, n, seed, big in (('dust-near', 26, 4, 1.5), ('dust-far', 90, 9, .8)):
        q = 1000; r = np.random.default_rng(seed); a = np.zeros((q * 3, q * 3), np.float32)
        for _ in range(n):
            x, y, s, p = r.uniform(0, q), r.uniform(0, q), big * r.gamma(3., .34), r.uniform(.10, .62)
            for i in range(3):
                for j in range(3): cv2.circle(a, (round((x + i * q) * 16), round((y + j * q) * 16)), round(max(.6, s) * 16), float(p), -1, cv2.LINE_AA, 4)
        a = G(a, .9 * big)[q:2 * q, q:2 * q]; save(name, np.dstack([np.broadcast_to(np.array([.95, 1, .97]), (q, q, 3)), a]), 70)

"""把拍好的几层变成一张铅笔手稿：轮廓、折线、排线、一处群青、淡蓝的辅助线，底是透明的。
用法：uv … python pencil.py 拍好的前缀 出到哪 [长边]
出三张：名字.webp（画）、名字-shape.webp（实心剪影）"""
import sys, json, math, pathlib, numpy as np, cv2, OpenEXR
from PIL import Image
SRC, OUT = sys.argv[1], pathlib.Path(sys.argv[2]); LONG = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
INK, BLUE, THIN = np.array([43, 45, 54]) / 255, np.array([51, 88, 212]) / 255, np.array([120, 142, 206]) / 255
name = pathlib.Path(SRC).name; meta = json.loads(pathlib.Path(SRC + '.json').read_text()); rng = np.random.default_rng(sum(map(ord, name)))
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def load(kind):
    f = pathlib.Path(f'{SRC}.{kind}.exr')
    if not f.exists(): return None
    flat = lambda q: np.stack([v.pixels for _, v in sorted(q.items())], -1) if len(q) > 1 else next(iter(q.values())).pixels          # 一层一部分：三张拆开的叠回去，合着的直接用
    c = {q.header['name'].split('.', 1)[1]: flat(q.channels) for q in OpenEXR.File(str(f)).parts}
    return dict(rgb=c['Combined'][..., :3], n=c['Normal'], z=c['Depth'], ob=np.rint(c['Object Index']).astype(int), ink=c['ink'], blue=c['blue'])


def noise(h, w, size, lo=0., hi=1., aniso=1.):
    a = rng.random((max(2, int(h / size) + 3), max(2, int(w / size / aniso) + 3))).astype(np.float32); return lo + (hi - lo) * cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)


s = load('solid'); H, W = s['ob'].shape; k = max(H, W) / 2600                                       # 下面的像素都按长边 2600 说
disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(r * k)) + 1,) * 2)
grain = np.clip(cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), .9 * k) * 2.6 - .8, 0, 1)      # 纸的颗粒


def edges(d):
    """外轮廓、件和件的交界、同一件上的折线，各一张 0…1"""
    ob, z, n = d['ob'], d['z'], d['n']; solid = ob > 1; outer, inner, fold = (np.zeros((H, W), bool) for _ in range(3)); step = max(1, round(k))
    for ax in (0, 1):
        a = lambda q: q[:-step] if ax == 0 else q[:, :-step]; b = lambda q: q[step:] if ax == 0 else q[:, step:]
        both = a(solid) & b(solid); cut = a(solid) != b(solid); other = both & (a(ob) != b(ob)); near = np.minimum(a(z), b(z)); jump = both & (np.abs(a(z) - b(z)) > near * .0045 + 4 * step * near * 2.2e-4); bend = both & ((a(n) * b(n)).sum(-1) < math.cos(math.radians(24)))
        a(outer)[...] |= cut; a(inner)[...] |= other | jump; a(fold)[...] |= bend & ~other
    return outer, inner, fold, solid


def stroke(mask, thick, wobble=2.2, second=.36, press=(.62, 1.)):
    """一笔铅笔线：加粗、手抖、轻重不匀，再淡淡地描第二遍"""
    m = cv2.GaussianBlur(cv2.dilate(mask.astype(np.float32), disc(thick / 2)), (0, 0), .8 * k); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); out = np.zeros((H, W), np.float32)
    for amp, size, weight, off in ((wobble, 150, 1., 0.), (wobble * 1.7, 260, second, 2.4)):
        dx, dy = (cv2.GaussianBlur(noise(H, W, size * k, -1, 1), (0, 0), size * k / 5) * amp * k + off * k * q for q in (1, -.7)); out = np.maximum(out, cv2.remap(m, xx + dx, yy + dy, cv2.INTER_LINEAR) * weight)
    return np.clip(out, 0, 1) * noise(H, W, 170 * k, *press) * (1 - .34 * grain)


outer, inner, fold, solid = edges(s)
line = np.maximum.reduce([stroke(outer, 6.4), .92 * stroke(inner, 4.2), .7 * stroke(fold, 3., second=.2)])
lum = s['rgb'].mean(-1); floor = s['ob'] == 1; top = np.percentile(lum[solid], 97) if solid.any() else 1; base = np.percentile(lum[floor], 85) if floor.any() else 1
dark = np.where(solid, 1 - np.clip(lum / top, 0, 1), np.where(floor, np.clip(1 - lum / base, 0, 1) * .9, 0)).astype(np.float32); dark = cv2.GaussianBlur(dark, (0, 0), 2.2 * k)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); bend = cv2.GaussianBlur(noise(H, W, 300 * k, -1, 1), (0, 0), 60 * k) * 9 * k


def hatch(angle, gap, start, full, weight, thick=1.5):
    """一层排线：越暗越密实，每根自己断断续续"""
    a = math.radians(angle); across = (xx * math.sin(a) + yy * math.cos(a) + bend) / (gap * k); along = xx * math.cos(a) - yy * math.sin(a); row = np.floor(across); jitter = (np.sin(row * 12.9898) * 43758.5453) % 1
    shape = 1 - ss(thick / gap * .5, thick / gap * 1.15, np.abs(across - row - .5 - (jitter - .5) * .3)); lift = .5 + .5 * np.sin(along / (120 * k) * (1 + .5 * jitter) + jitter * 40)
    return weight * shape * ss(start, full, dark + (jitter - .5) * .10 + (lift - .5) * .10) * (1 - .4 * grain)


tone = np.maximum.reduce([hatch(52, 13, .16, .5, .50), hatch(20, 12, .44, .8, .55), hatch(-38, 13, .68, .95, .60)]); wash = .30 * ss(.08, .95, dark) * (.75 + .5 * (1 - grain))
frame = ss(0, .09 * W, np.minimum(xx, W - xx)) * ss(0, .09 * H, np.minimum(yy, H - yy)); floor_fade = np.where(solid, 1, meta.get('shadow', .62) * frame)          # 影子到画边之前淡没
tone, wash = tone * floor_fade, wash * floor_fade * np.where(solid, 1, .7)
blue = np.clip(cv2.GaussianBlur(s['blue'], (0, 0), .7 * k), 0, 1) * solid; words = np.clip(s['ink'], 0, 1) * solid
words = cv2.remap(words, xx + cv2.GaussianBlur(noise(H, W, 40 * k, -1, 1), (0, 0), 8 * k) * 1.4 * k, yy, cv2.INTER_LINEAR) * (1 - .3 * grain)
graphite = 1 - (1 - np.clip(line, 0, 1)) * (1 - .92 * tone * (1 - .45 * blue)) * (1 - wash * (1 - .8 * blue)) * (1 - .86 * words)
g = load('glass')
if g:                                                                       # 玻璃：只有边和两道反光，不挡后面
    o, i, f, gs = edges(g); graphite = 1 - (1 - graphite) * (1 - .85 * stroke(o, 5.4)) * (1 - .55 * stroke(i | f, 2.6)); solid = solid | gs

# ---------- 辅助线 ----------
up = 2; canvas = np.zeros((H * up, W * up), np.uint8); circles = np.zeros((H * up, W * up), np.uint8); P = lambda p: (int(p[0] * W * up * 8), int((1 - p[1]) * H * up * 8)); w = lambda t: max(1, round(t * k * up))
for q in meta['guides']:
    pts = [P(p) for p in q['points']]
    if q['kind'] == 'joint': cv2.circle(circles, pts[0], int(q['r'] * k * up * 8 * 2), 255, w(1.8), cv2.LINE_AA, 3); cv2.circle(circles, pts[0], int(2.4 * k * up * 8 * 2), 255, -1, cv2.LINE_AA, 3)
    elif q['kind'] == 'dots':
        d = np.array(pts, float); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(d, axis=0).T))]; gap = 26 * k * up * 8
        for t in np.arange(0, seg[-1], gap): cv2.circle(circles, (int(np.interp(t, seg, d[:, 0])), int(np.interp(t, seg, d[:, 1]))), int(2.6 * k * up * 8), 255, -1, cv2.LINE_AA, 3)
    else: cv2.polylines(canvas, [np.array(pts, np.int32)], False, 255, w(2.2 if q['kind'] == 'axis' else 1.6), cv2.LINE_AA, 3)
shrink = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
under = np.where(solid, .30, 1.); aux = shrink(canvas) * under * noise(H, W, 260 * k, .6, 1.); dots = shrink(circles) * np.where(solid, .55, .8)

# ---------- 合 ----------
a_blue = blue * (.965 - .10 * grain); shade = (1 - .20 * dark)[..., None]
rgb, a = np.zeros((H, W, 3)), np.zeros((H, W))
for colour, layer in ((THIN, aux), (np.array([92, 96, 110]) / 255, dots), (BLUE * shade, a_blue), (INK, graphite)):
    n = layer + a * (1 - layer); rgb = (np.broadcast_to(colour, rgb.shape) * layer[..., None] + rgb * (a * (1 - layer))[..., None]) / np.maximum(n, 1e-6)[..., None]; a = n
f = LONG / max(H, W); size = (round(W * f), round(H * f)); pre = cv2.resize(np.dstack([rgb * a[..., None], a]).astype(np.float32), size, interpolation=cv2.INTER_AREA); im = np.dstack([pre[..., :3] / np.maximum(pre[..., 3:], 1e-5), pre[..., 3]])
shape = cv2.resize(cv2.GaussianBlur(solid.astype(np.float32), (0, 0), k), (size[0] // 3, size[1] // 3), interpolation=cv2.INTER_AREA); ys, xs = np.where(shape > .3); core = [round(float(v), 4) for v in (xs.min() / shape.shape[1], ys.min() / shape.shape[0], (xs.max() + 1) / shape.shape[1], (ys.max() + 1) / shape.shape[0])]
OUT.mkdir(parents=True, exist_ok=True); im8 = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(im8, 'RGBA').save(OUT / f'{name}.webp', quality=68, alpha_quality=78, method=5)
black = np.zeros((*shape.shape, 4), np.uint8); black[..., :3] = (7, 8, 10); black[..., 3] = np.clip(shape * 255, 0, 255); Image.fromarray(black, 'RGBA').save(OUT / f'{name}-shape.webp', quality=60, method=5)
paper = Image.new('RGBA', size, (250, 250, 252, 255)); paper.alpha_composite(Image.fromarray(im8, 'RGBA')); paper.convert('RGB').save(OUT / f'{name}.看.jpg', quality=92)
pathlib.Path(OUT / f'{name}.json').write_text(json.dumps({'size': size, 'core': core})); print(name, size, (OUT / f'{name}.webp').stat().st_size // 1024, 'K', '蓝占', round(float((blue > .5).sum() / max(1, solid.sum())), 3))

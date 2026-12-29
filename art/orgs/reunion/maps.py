"""旗的贴图：颜色、破边、厚度，都按布自己的坐标画（布平铺开的样子）。给 flag.py 用。
用法：art/r.sh art/orgs/reunion/maps.py wide|tall      出 out/orgs/reunion/<样式>_{colour,cut,thick}.png"""
import json, pathlib, sys
import cv2, numpy as np
from scipy import ndimage as N
R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'out/orgs/reunion'; O.mkdir(parents=True, exist_ok=True); kind = sys.argv[1]
# 布多大、标志和四个字放在布的哪里，单位是设计稿的像素（窗口高 900；竖窗是宽 820 的稿）
FORM = {'wide': dict(size=(1476, 860), mark=(62, 78, 236), word=(62, 654, 236)), 'tall': dict(size=(772, 1140), mark=(26, 30, 104), word=(154, 186, 214))}[kind]
K = 3; W, H = FORM['size']; w, h = W * K, H * K; rng = np.random.default_rng(11 if kind == 'wide' else 12)


def noise(size, o=4, seed=0, sx=1., sy=1.):
    r = np.random.default_rng(seed); t = np.zeros((h, w), np.float32); a = 1.
    for i in range(o):
        n = r.normal(size=(max(4, int(h / size / sy) + 3), max(4, int(w / size / sx) + 3))).astype(np.float32); t += a * cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC); size /= 2; a *= .55
    return t / t.std()


ramp = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1)
yy, xx = np.mgrid[:h, :w].astype(np.float32)
# 标志和四个字：剪出来的白布，边上不齐
SS = 2; patch = np.zeros((h, w), np.float32)
m = json.load(open(R / 'art/orgs/reunion/mark.json')); mx, my, mw = FORM['mark']; k = mw * K / m['width']; canvas = np.zeros((h * SS, w * SS), np.uint8)
rings = [np.array([list(map(float, p.split())) for p in q.rstrip('Z').split('L')]) for q in m['d'].split('M')[1:]]
cv2.fillPoly(canvas, [np.int32((r * k + [mx * K, my * K]) * SS * 16) for r in rings], 255, cv2.LINE_AA, 4); patch = np.maximum(patch, cv2.resize(canvas, (w, h), interpolation=cv2.INTER_AREA) / 255.)
word = cv2.imread(str(O / 'word.png'), 0); wx, wy, ww = FORM['word']; q = ww * K / word.shape[1]; word = cv2.resize(word, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) / 255.; a, b = int(wy * K), int(wx * K); patch[a:a + word.shape[0], b:b + word.shape[1]] = np.maximum(patch[a:a + word.shape[0], b:b + word.shape[1]], word)
soft = cv2.GaussianBlur(patch, (0, 0), 1.4 * K / 3) + noise(5, 2, 3) * .05 + noise(2.2, 1, 4) * .05; patch = ramp(.40, .60, soft)
# 旗梢：右边撕破，几道顺着纬线的口子，边上一排松掉的线头；上下边是锁过的，直
right = w - 1 - (10 + 9 * np.interp(np.arange(h), np.linspace(0, h, 23), rng.uniform(0, 2.2, 23)) + 3 * N.gaussian_filter1d(rng.normal(size=h), 5) * 3) * K
cut = ramp(-1.2, 1.2, right[:, None] - xx)
for _ in range(15 if kind == 'wide' else 17):
    y0 = rng.uniform(.04, .96) * h; L = rng.choice((rng.uniform(8, 24), rng.uniform(30, 74))) * K; wd = rng.uniform(1.5, 7) * K; t = ramp(0, 1, (xx - (right[:, None] - L)) / L); c = y0 + noise(60, 2, int(rng.integers(99)))[int(y0) % h][None] * 2 * K; cut *= 1 - ramp(-.8, .8, wd * t ** .8 - np.abs(yy - c)) * (t > 0)
lines = N.gaussian_filter1d(rng.normal(size=h), .8); lines = lines / lines.std(); long = N.gaussian_filter1d(rng.uniform(size=h), 2) * 26 * K; thread = (lines[:, None] > 1.0) * (xx > right[:, None] - 2 * K) * (xx < (right + long * .55)[:, None]); wob = N.map_coordinates(thread.astype(np.float32), [yy + 2.2 * np.sin(xx / 17 + yy * .05) * ramp(0, 40, xx - right[:, None]), xx], order=1); cut = np.maximum(cut, np.clip(wob, 0, 1) * .85)
for e in (yy, h - 1 - yy, xx): cut *= ramp(0, 1.5, e)
# 颜色（线性前的 0～1）：橘红布，旧、晒过，褶里灰一点；边上一道锁边；白布有一点脏
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
C = np.ones((h, w, 3), np.float32) * hexc('#de581b'); C *= (1 + .020 * noise(1400, 2, 21)[..., None] + .016 * noise(14, 3, 22)[..., None]); C = C * (1 - (.07 * ramp(1.0, 2.6, noise(900, 5, 23)))[..., None] * np.array([.5, .8, 1.]))
stain = ramp(.0, 1., 1 - np.minimum(np.minimum(yy, h - yy), w - xx) / (70 * K)) * ramp(-1.6, 2.4, noise(300, 5, 25)); C = C * (1 - .13 * stain[..., None])
hem = np.minimum(yy, h - 1 - yy) / K; fold = np.minimum(hem, xx / K); C *= (1 - .10 * ramp(12.5, 11, fold))[..., None]
bare = C.copy(); white = hexc('#efe9df') * (1 + .022 * noise(200, 4, 31) + .02 * noise(12, 2, 32))[..., None]; white = white * (1 - (.13 * ramp(.8, 2.4, noise(130, 5, 33)))[..., None] * np.array([.7, .9, 1.1])); shade = ramp(0, 1, cv2.GaussianBlur(np.roll(patch, (4, 3), (0, 1)), (0, 0), 3.2)) * (1 - patch); C = C * (1 - .38 * shade[..., None]); C = C * (1 - patch[..., None]) + white * patch[..., None]
# 厚度：布本身的经纬（粗布），缝上去的白布垫高一层，锁边厚一点
weave = np.sin(xx * 2 * np.pi / (2.05 * K)) * .5 + np.sin(yy * 2 * np.pi / (2.05 * K)) * .5; slub = noise(3.0, 2, 41, 9, .7) * .35 + noise(3.0, 2, 42, .7, 9) * .35; Tb = .5 + .040 * weave + .035 * slub + .10 * ramp(12.5, 11, fold); T = Tb + .28 * cv2.GaussianBlur(patch, (0, 0), 1.3)
save = lambda n, a: cv2.imwrite(str(O / f'{kind}_{n}.png'), a)
save('colour', np.uint8(np.clip(C, 0, 1)[..., ::-1] * 255)); save('colour_bare', np.uint8(np.clip(bare, 0, 1)[..., ::-1] * 255)); save('thick_bare', np.uint16(np.clip(Tb, 0, 1) * 65535)); save('cut', np.uint8(np.clip(cut, 0, 1) * 255)); save('thick', np.uint16(np.clip(T, 0, 1) * 65535)); json.dump(FORM, open(O / f'{kind}.json', 'w')); print(kind, w, h)

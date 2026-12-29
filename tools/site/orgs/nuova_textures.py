"""新沃尔西尼的小料子：档案的纸、照片的颗粒、法庭、外面那些人的家徽和国徽。art/r.sh tools/site/orgs/nuova_textures.py [网页文件夹，默认 site]
城的底图、灯、牌子由 art/orgs/nuova/town/layers.py 出，照片由 shots.py 出，法庭原图由 art/orgs/nuova/hall/hall.sh 出，这里只调色、转格式。旧版（石板、信封）在 site/versions/v16-新沃尔西尼真城之前/"""
import json, pathlib, re, shutil, sys
import cv2, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[3]; SITE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'site'; OUT = SITE / 'orgs/nuova/img'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(5); F = np.float32
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], F) / 255
def noise(n, scale, octaves=4, seed=1):
    """首尾相接的云纹"""
    r = np.random.default_rng(seed); t = np.zeros((n, n), F)
    for o in range(octaves): k = max(2, round(n / scale * 2 ** o)); g = np.pad(r.normal(size=(k, k)).astype(F), 2, mode='wrap'); a = cv2.resize(g, (round(n * (k + 4) / k),) * 2, interpolation=cv2.INTER_CUBIC); q = (a.shape[0] - n) // 2; t += a[q:q + n, q:q + n] / 1.9 ** o
    return t / t.std() / 2.2
def save(a, name, q=86, alpha=None):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); im = Image.fromarray(a if alpha is None else np.dstack([a, (np.clip(alpha, 0, 1) * 255 + .5).astype(np.uint8)])); (OUT / name).parent.mkdir(exist_ok=True); im.save(OUT / f'{name}.webp', quality=q, method=6, alpha_quality=95); print(name, im.size, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB')
# 纸：米黄的厚文件纸，有纤维和很轻的云
n = 512; fib = np.zeros((n, n), F)
for _ in range(1100):
    x, y, a, l = *rng.uniform(0, n, 2), rng.uniform(0, 6.28), rng.uniform(5, 20)
    for ox in (-n, 0, n):
        for oy in (-n, 0, n): cv2.line(fib, (int((x + ox) * 8), int((y + oy) * 8)), (int((x + ox + l * np.cos(a)) * 8), int((y + oy + l * np.sin(a)) * 8)), float(rng.uniform(.3, 1)), 1, cv2.LINE_AA, 3)
fib = cv2.GaussianBlur(fib, (0, 0), .7); g = noise(n, 3, 2, 3); save(hexc('#f1e7d2')[None, None] * (1 + noise(n, 180, 3, 2) * .012 + g * .011 - fib * .030)[..., None], 'paper', 88)
# 黑白照片的颗粒：灰的，浓淡写在不透明度里
g = noise(256, 1.6, 2, 21); save(np.where(g[..., None] > 0, 1., 0.) * np.ones(3), 'grain', 60, np.abs(g) * .085)
# 法庭：黑的压黑一点，光柱提亮
a = cv2.imread(str(ROOT / 'out/orgs/nuova/hall/hall.png'), cv2.IMREAD_UNCHANGED)[..., 2::-1].astype(F) / 65535; L = (a @ np.array([.21, .72, .07], F))[..., None]; k = np.clip(L * 2.2, 0, 1); a = a * (.40 + .88 * k); glow = cv2.GaussianBlur(np.clip(a - .36, 0, 1), (0, 0), 20); a = 1 - (1 - np.clip(a, 0, 1)) * (1 - glow * .35); m = (a @ np.array([.21, .72, .07], F))[..., None]; a = m + (a - m) * .86; a += rng.normal(0, .0045, a.shape[:2]).astype(F)[..., None]; save(np.clip(a, 0, 1), 'hall', 88)          # 撒一层细噪点，暗处才不出色带
# 红钉子：原来 Blender 渲的那一颗
shutil.copy(ROOT / 'site/versions/v16-新沃尔西尼真城之前/nuova/img/pin.webp', OUT / 'pin.webp')
# 外面那些没有头像的人：有家族、有衙门的用官方徽记（隔壁“沃尔西尼的家族”描好的），别的用他那一国的国徽；一律烘成米色小图
def stamp(mask, name): h, w = mask.shape; s = 88 / max(h, w); q = cv2.resize(mask, (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA); c = np.zeros((96, 96), F); y, x = (96 - q.shape[0]) // 2, (96 - q.shape[1]) // 2; c[y:y + q.shape[0], x:x + q.shape[1]] = q; save(np.ones((96, 96, 3), F) * hexc('#ecdcbc'), f'who/{name}', 80, c ** .8)
LOGOS = json.loads(re.search(r'LOGOS = (\{.*\})', (ROOT / 'site/orgs/families/logos.js').read_text(), re.S)[1])
for key in ('bellone', 'saluzzo', 'rossetti', 'court', 'city'):
    x0, y0, w, h = LOGOS[key]['viewBox']; k = 4; m = np.zeros((round(h * k), round(w * k)), np.uint8); loops = []; pts = []
    for c, nums in re.findall(r'([MCLHVZ])([^MCLHVZ]*)', LOGOS[key]['d']):
        v = [float(q) for q in re.findall(r'-?\d*\.?\d+', nums)]
        if c == 'M': pts = [v[:2]]; v = v[2:]; c = 'L'
        if c == 'L': pts += [v[i:i + 2] for i in range(0, len(v), 2)]
        elif c == 'H': pts += [[q, pts[-1][1]] for q in v]
        elif c == 'V': pts += [[pts[-1][0], q] for q in v]
        elif c == 'C':
            for i in range(0, len(v), 6): p = np.array([pts[-1], v[i:i + 2], v[i + 2:i + 4], v[i + 4:i + 6]]); pts += [((1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3]).tolist() for t in (.25, .5, .75, 1)]
        elif c == 'Z': loops.append(np.round((np.array(pts) - (x0, y0)) * k * 16).astype(np.int32)); pts = [pts[0]]
    cv2.fillPoly(m, loops, 255, cv2.LINE_AA, 4); stamp(m.astype(F) / 255, key)
for file, key in (('叙拉古', 'siracusa'), ('炎', 'yan'), ('东', 'higashi'), ('莱塔尼亚', 'leithanien'), ('卡西米尔', 'kazimierz')):
    q = np.asarray(Image.open(ROOT / f'references/official/logo/Logo_{file}.png').convert('RGBA')).astype(F) / 255; al = q[..., 3] * (q[..., :3].max(-1) if q[..., 3].min() > .9 else 1); ys, xs = np.where(al > .1); stamp(al[ys.min():ys.max() + 1, xs.min():xs.max() + 1], key)

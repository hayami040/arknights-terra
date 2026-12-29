"""把渲出来的几张光合成网页要叠的层。网页里：底 + 骨架的火照出来的光 × 四个区各自的强弱，再叠上火。
  base.webp   没有火时的广场，四边化成 #111515
  fire.webp   火照出来的光，四个区合在一起；zones.webp 每一处的光来自哪个区（红左、绿右、蓝肩后，剩下的是头边）
  p/<名字>.webp、pt/<名字>.webp   每个人的火照出来的光（宽窗、竖窗）
  still.webp  没有显卡画布时叠在底上的静止图，要先跑 flames.py
用法：art/orgs/dublinn/py.sh art/orgs/dublinn/square/layers.py <渲染文件夹> base,fire,zones,people,still [--to 输出文件夹]"""
import sys, os, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tone import *; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
SRC, WHAT = sys.argv[1], sys.argv[2].split(','); IMG = sys.argv[sys.argv.index('--to') + 1] if '--to' in sys.argv else 'site/orgs/dublinn/img'; TMP = SRC + '/_layers'; os.makedirs(TMP, exist_ok=True); os.makedirs(IMG, exist_ok=True)
pic = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); save = lambda a, f, q=90: pic(a).save(f'{IMG}/{f}', quality=q, method=6)
def place(shape): H, W = shape[:2]; y, x = np.mgrid[0:H, 0:W].astype(np.float32); return x / W * 1760 - 160, y / H * 1540 - 250
def soft(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return (t * t * (3 - 2 * t))[..., None]
if {'base', 'fire'} & set(WHAT):
    A = read(SRC + '/amb.exr'); X, Y = place(A.shape); M = cv2.resize(read(SRC + '/mask.exr')[..., :1], (A.shape[1], A.shape[0]))[..., None]; far = 1 - soft(.42, 1.02, np.hypot((X - 720) / 830, (Y - 380) / 600)); b = screen(A); B = INK + (b - INK * .8) * np.maximum(far, M * .9) * (.92 + .08 * M); B = np.maximum(B, INK * .82 * (1 - M) + M * .02); np.save(TMP + '/base.npy', B.astype(np.float32))
    if 'base' in WHAT: save(B, 'base.webp')
if 'fire' in WHAT:
    F = read(SRC + '/fire.exr'); k = A.shape[1] / 1760; L = cv2.resize(read(SRC + '/lamps.exr'), (A.shape[1], A.shape[0])); L = L * .62 + blur(L, 2.2 * k) * .42 + blur(L, 7 * k) * .75 + blur(L, 20 * k) * .55          # 小灯各有一小圈光晕
    near = 1 - .86 * soft(.34, .92, np.hypot((X - 735) / 720, (Y - 340) / 540)); s = np.maximum(screen(A + F * np.maximum(near, M) * (.80 + .58 * M) + L) - b, 0) * np.maximum(1 - soft(.62, 1.05, np.hypot((X - 745) / 700, (Y - 360) / 520)), M)          # 离火越远地越暗
    g = s @ np.float32([.30, .55, .15]); s = s + ((g * 1.12)[..., None] * np.float32([1.02, 1., 1.10]) - s) * (.66 * M * np.clip(g / .22, 0, 1)[..., None])          # 钢棱上的亮光是银白的，不跟着火发紫：宣传片 0:24 就是这样，火和钢才分得开
    r = np.random.default_rng(4); n = blur(r.normal(size=A.shape[:2]).astype(np.float32), 46) * 110; n2 = blur(r.normal(size=A.shape[:2]).astype(np.float32), 17) * 36; haze = np.exp(-(((X - 742) / 400) ** 2 + ((Y - 330) / 300) ** 2) * 1.15) * np.clip(1 + .30 * n + .14 * n2, .3, 2); lum = s.mean(-1); s = s + (haze * (1 - .95 * M[..., 0]) * (1 - np.clip(lum / .42, 0, 1)))[..., None] * np.float32([.070, .062, .175])          # 台座四周那一圈蓝紫的雾
    np.save(TMP + '/fire.npy', s.astype(np.float32)); save(s, 'fire.webp')
if 'zones' in WHAT:
    Z = [blur(read(f'{SRC}/{k}.exr').mean(-1), 1.2) + 2e-4 for k in ('zL', 'zR', 'zT', 'zH')]; t = sum(Z); pic(np.stack([z / t for z in Z[:3]], -1)).save(IMG + '/zones.webp', quality=88, method=6)
if 'people' in WHAT:
    def one(q): f, out = q; s = screen(read(f)); s = s * (1 - soft(.75, 1.0, np.maximum(np.abs(np.linspace(-1, 1, s.shape[1]))[None], np.abs(np.linspace(-1, 1, s.shape[0]))[:, None]))); save(s, f'{out}/{os.path.basename(f)[2:-4]}.webp', 84)
    J = [(f, out) for sub, out in (('people', 'p'), ('people_tall', 'pt')) for f in sorted(glob.glob(f'{SRC}/{sub}/p_*.exr'))]; [os.makedirs(f'{IMG}/{o}', exist_ok=True) for o in ('p', 'pt')]
    with ThreadPoolExecutor(8) as T: list(T.map(one, J))
    print(len(J), '张人的火光')
if 'still' in WHAT:
    B, s = np.load(TMP + '/base.npy'), np.load(TMP + '/fire.npy'); H, W = B.shape[:2]; k = W / 1760; f = np.zeros_like(B); q = np.asarray(Image.open(IMG + '/flame.webp').convert('RGB')).astype(np.float32) / 255; x0, y0, x1, y1 = [round(v * k) for v in (320, 42, 1440, 890)]; f[y0:y1, x0:x1] = cv2.resize(q, (x1 - x0, y1 - y0)); full = 1 - (1 - np.clip(B + s, 0, 1)) * (1 - f); save(cv2.resize(full - B, (1760, 1540), interpolation=cv2.INTER_AREA), 'still.webp', 84); v = lambda c: tuple(round(i * k) for i in c); pic(full).crop(v((160, 250, 1600, 1150))).resize((1440, 900), 3).save(TMP + '/proof.png')

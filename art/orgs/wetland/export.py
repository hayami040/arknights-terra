"""把冲洗好的七张转成网页用的图：底光 2880 宽，六处灯光各一半大；另出一张“哪里是水、哪里是密文”，和没有显卡画布时用的静止图。
存的是各张自己过了色调的样子，网页里先还原成线性再加，见 water.js 的 light_of。
用法：art/r.sh art/orgs/wetland/export.py 文件夹 [--tall] [--to 放哪]          不写 --to 就直接换掉网页上的"""
import sys, pathlib, numpy as np, cv2, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import develop as E
OUT = pathlib.Path(E.opt('--to', 'site/orgs/wetland/img')); OUT.mkdir(parents=True, exist_ok=True); name = 'tall' if E.TALL else 'wide'; W = 1880 if E.TALL else 2880
L, idx, d, (X, Y, k), runes = E.layers(); h, w = idx.shape
def put(img, file, width, q):
    a = (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8); a = cv2.resize(a, (width, round(width * h / w)), interpolation=cv2.INTER_AREA) if width < w else a
    with tempfile.NamedTemporaryFile(suffix='.png', dir='art/orgs/wetland/_tmp') as t: cv2.imwrite(t.name, a[..., ::-1] if a.ndim == 3 else a); subprocess.run(['cwebp', '-quiet', '-q', str(q), '-m', '6', '-sharp_yuv', t.name, '-o', str(OUT / f'night-{name}-{file}.webp')], check=True)
r = np.random.default_rng(1); jobs = []
for g in E.G: x = E.tone(L[g]); x = x + (r.normal(0, .6 / 255, x.shape[:2])[..., None] if g == 'base' else 0); jobs.append((x, g, W if g == 'base' else W // 2, 90 if g == 'base' else 86))          # 底图加一点点噪，暗部不断层
water = cv2.GaussianBlur((idx == 1).astype(np.float32), (0, 0), 2.2 * k); water = np.clip((water - .5) * 2, 0, 1); jobs.append((np.stack([water, cv2.GaussianBlur(runes, (0, 0), .8 * k) * .6 + runes * .6, water * 0], -1), 'mask', W // 2, 90)); jobs.append((E.tone(E.compose(L)), 'still', 1880 if E.TALL else 2400, 86))
with ThreadPoolExecutor(6) as T: list(T.map(lambda j: put(*j), jobs))
print(subprocess.run(f'du -ch {OUT}/night-{name}-*', shell=True, capture_output=True, text=True).stdout)

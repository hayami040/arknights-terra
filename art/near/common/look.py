"""给眼睛看的图：缩到 400 宽的小图放大四倍（先看到的是不是主城），和 3×3 分块的原大小图（城墙、线、字有没有毛病）。
用法：go.sh <国> look [--w 1600|3200] [--base 看底图]     输出 out/near/<国>/<宽>/look/"""
import pathlib, sys, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import nation
L, opt, ARGS = nation.args(__doc__); im = cv2.imread(str(L['wdir'] / ('base.png' if '--base' in ARGS else 'final.png'))); h, w = im.shape[:2]; o = L['wdir'] / 'look'; o.mkdir(exist_ok=True); s = cv2.resize(im, (400, 250), interpolation=cv2.INTER_AREA); cv2.imwrite(str(o / '小图.png'), cv2.resize(s, (1600, 1000), interpolation=cv2.INTER_CUBIC)); q = lambda i, n: (max(0, round(n * i / 3 - n * .02)), min(n, round(n * (i + 1) / 3 + n * .02)))
for j in range(3):
    for i in range(3): (y0, y1), (x0, x1) = q(j, h), q(i, w); cv2.imwrite(str(o / f'{"上中下"[j]}{"左中右"[i]}.jpg'), im[y0:y1, x0:x1], [cv2.IMWRITE_JPEG_QUALITY, 93])
print('看', o.relative_to(nation.ROOT), sorted(p.name for p in o.iterdir()))

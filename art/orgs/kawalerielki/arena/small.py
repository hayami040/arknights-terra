"""小贴图：灯带、方块、吊屏箍、转播的底、烟、灯牌的钢壳 → site/orgs/kawalerielki/img/；把灯架和手机光的位置写成 site/orgs/kawalerielki/spots.js。用法：art/r.sh art/orgs/kawalerielki/arena/small.py"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; R = HERE.parents[3]; OUT = R / 'site/orgs/kawalerielki/img'; TEX = R / 'out/orgs/kawalerielki/arena/tex'; PASS = R / 'out/orgs/kawalerielki/arena/pass'
sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True; import tex  # noqa: E402
put = lambda im, name, **k: (im.save(OUT / f'{name}.webp', method=6, **k), print(name, im.size, (OUT / f'{name}.webp').stat().st_size // 1024, 'KB'))
rgb = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
put(Image.open(TEX / 'ribbon.png').convert('RGB'), 'ribbon', quality=90); put(Image.open(TEX / 'blocks.png').convert('RGB').resize((3072, 128), Image.LANCZOS), 'blocks', quality=86); put(Image.open(TEX / 'collar.png').convert('RGB'), 'collar', quality=92); put(Image.open(TEX / 'small.png').convert('RGB'), 'small', quality=90)
put(rgb(tex.show(1600, 1000)), 'show', quality=90)
r = np.random.default_rng(4); n = 256; o = np.zeros((n, n, 3), np.float32)          # 四边接得上的烟
for c in range(3):
    f = np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]; k = np.hypot(*f); k[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * k ** -1.75 * (k < .22)).real; a = (a - a.mean()) / a.std(); o[..., c] = np.clip(.5 + a * .19, 0, 1)
put(rgb(o), 'noise', quality=92)
im = Image.open(R / 'docs/次级势力/大骑士领/静帧/灯牌.png').convert('RGBA'); put(im, 'sign', quality=90, alpha_quality=95)
spots = {}
for v, shell in (('wide', [560, 20, 880, 330]), ('tall', [240, 70, 580, 370])):
    d = json.load(open(PASS / f'{v}-spots.json')); d['lamps'] = sorted([[x, y, round(z, 1), round(w, 1)] for x, y, z, w in d['lamps']]); spots[v] = dict(lamps=d['lamps'], shell=shell, phones=[[round(x), round(y)] for x, y in d['phones']])
(R / 'site/orgs/kawalerielki/spots.js').write_text('// 灯架和看台上的手机在哪（设计稿坐标），吊屏近景那张图盖住哪一块。由 art/orgs/kawalerielki/arena/small.py 从模型里量出来，不手改\nexport const SPOTS = ' + json.dumps(spots, separators=(',', ':')) + '\n')

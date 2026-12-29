"""纸片、图钉：按屋子同一条明暗曲线压好，转成网页图。用法：art/r.sh art/orgs/autonomy/props_web.py"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
sys.argv = [sys.argv[0], 'wide']; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from finish import D, ROOT, film, lum, srgb, step
IMG = ROOT / 'site/orgs/autonomy/img'; S = json.loads((HERE / 'seats.json').read_text())
def web(name, out, dim=1., size=None, quality=88):
    a = np.load(D / f'{name}.npy').astype(np.float32); al = np.clip(a[..., 3:], 0, 1); c = np.maximum(a[..., :3], 0) / np.maximum(al, 1e-3) * dim * 1.14; c = srgb(film(c * .80)); g = lum(c)[..., None]; c = np.clip(.42 * c + .58 * g * np.array([1.055, 1.0, .905], np.float32), 0, 1)          # 纸是米白的：明暗照旧，颜色少染一点，脸和字才干净，离火远的也不发紫
    c = np.where(al > .02, c, 0) * 255 + .5; im = Image.fromarray(np.dstack([np.clip(c, 0, 255), al * 255 + .5]).astype(np.uint8), 'RGBA'); im = im.resize(size, Image.LANCZOS) if size else im; im.save(IMG / out, quality=quality, method=6); return (IMG / out).stat().st_size // 1024
for shape, (fx, fy), much in (('wide', (514, 598), .24), ('tall', (372, 832), .10)):
    print(shape, [web(f'纸片_{shape}_{i + 1}', f'scrap-{shape}-{i + 1}.webp', 1 - much * float(step(260, 620, np.array(np.hypot((x - fx) * .55, y - fy))))) for i, (_, x, y) in enumerate(S[shape])], 'KB')
web('图钉', 'tack.webp', 1., (192, 192))          # 墙上拴红线的图钉，受炉火照；团名和档案纸上的那种不在屋里，仍用原来的 pin.webp

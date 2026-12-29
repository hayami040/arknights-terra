"""带颗粒的渐变遮罩：头像从细粒里聚出来、那一页从左往右显清，都是拿它滑过去。
用法：art/r.sh tools/site/orgs/milliarium_textures.py      出 site/orgs/milliarium/img/grain.webp"""
import numpy as np, pathlib
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parents[3] / 'site/orgs/milliarium/img'; r = np.random.default_rng(9)
W, H = 480, 200                                    # 左三分之一全露，中间颗粒越来越稀，右三分之一全无
x = np.linspace(0, 1, W)[None]; t = np.clip((x - 1 / 3) * 3, 0, 1); n = r.uniform(0, 1, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1); a = np.clip((1 - t * 1.25 - n * (1 - .2 * t) + .25) * 6, 0, 1); a = np.where(x < 1 / 3, 1, np.where(x > 2 / 3, 0, a))
Image.fromarray(np.dstack([np.full((H, W, 3), 255, np.uint8), (a * 255).astype(np.uint8)]), 'RGBA').save(OUT / 'grain.webp', lossless=True); print('grain.webp', (OUT / 'grain.webp').stat().st_size // 1024, 'KB')

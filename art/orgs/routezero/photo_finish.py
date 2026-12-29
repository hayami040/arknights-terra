"""把 photos.py 渲的数据收成一张旅途照片：远处的空气、贴地的尘、胶片的明暗、薄薄一层笔触、相纸。
用法：art/r.sh art/orgs/routezero/photo_finish.py 公路 [--plain 不上笔触] [--in 数据.npz] [--out 图.jpg]"""
import pathlib, sys, time
import cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import brush
from thick import G, lum
from photo_paint import noise, ramp
hexc = lambda s: np.array([(int(s[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)], np.float32)
mix = lambda a, b, m: a + (b - a) * (m[..., None] if np.ndim(m) == 2 else m)
# air：多远开始看不清、最多糊几成；dust：贴地的尘 [颜色, 多高, 多浓, 从多远起]；grade：红绿蓝；warm/cool：亮处、暗处偏什么
BASE = dict(gain=1., air=(260, .92), air_colour='#d3dde2', dust=None, contrast=1.13, satur=1.16, warm=(1.03, 1., .96), cool=(.97, 1., 1.05), paint=.30, fade=.035)
LOOK = {'公路': dict(gain=.90, contrast=1.18, air=(620, .90), air_colour='#cfdbe2', dust=('#d9c2a0', 1.1, .26, 18)),
        '大铁屯': dict(gain=.86, contrast=1.24, air=(330, .80), air_colour='#a9c4d4', dust=('#cfb08a', 1.7, .95, 14), satur=.86, warm=(1.05, 1., .92)),
        '大涌泉镇': dict(gain=.88, satur=1.06, air=(420, .85), air_colour='#d9d3e0', dust=('#f0dcc8', .9, .30, 16)),
        '太阳谷': dict(gain=.90, contrast=1.2, satur=1.22, air=(250, .72), air_colour='#cdb59a', dust=('#d6b085', 2.2, .14, 16)),
        '红砂镇': dict(gain=.92, air=(330, .90), air_colour='#e2c6a4', dust=('#d9ab7c', 1.0, .42, 14), satur=1.02),
        '南境': dict(gain=.74, air=(900, .85), air_colour='#c9b8a8', dust=None, warm=(1.04, 1., .94), cool=(.86, .97, 1.16), contrast=1.08, satur=1.25)}


def film(x, contrast):
    """胶片一样的明暗：暗处有东西，亮处慢慢收，不发灰"""
    x = np.maximum(x, 0); y = x * (2.35 * x + .06) / (x * (2.15 * x + .62) + .11); y = np.clip(y, 0, 1) ** (1 / 2.2); return np.clip(.5 + (y - .5) * contrast, 0, 1)


def main():
    name = sys.argv[1]; option = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d; q = {**BASE, **LOOK[name]}; t0 = time.time(); D = np.load(option('--in', HERE / f'out/{name}.npz')); C = np.maximum(D['Combined'][..., :3], 0) * q['gain']; h, w = C.shape[:2]; k = w / 2400; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u, v = xx / w, yy / h; far = np.nan_to_num(D['Depth'], posinf=1e9); solid = far < 1e8; Z = np.nan_to_num(D['Position'][..., 2]); index = np.round(D['Object Index']).astype(int)
    # 空气：越远越像地平线那里的天
    at, most = q['air']; haze = most * (1 - np.exp(-(np.where(solid, far, 0) / at) ** 1.15)); C = mix(C, hexc(q['air_colour']) * .92, haze * solid)
    if q['dust']:
        colour, tall, thick, near = q['dust']; puff = np.clip(.62 + .75 * noise(u * 2.6, v * 11, 51, 6) + .3 * noise(u * 9, v * 26, 52, 5), 0, 1.5); low = np.exp(-(np.clip(Z + .1, 0, None) / tall) ** 1.3) * ramp(far, near, near * 4) * puff * thick; C = mix(C, hexc(colour) * .95, np.clip(low, 0, .9) * solid)
    glow = G(np.maximum(C - 1.1, 0).astype(np.float32), 26 * k) if C.max() > 1.2 else 0; C = C + glow * .5; T = film(C, q['contrast']).astype(np.float32); g = lum(T)[..., None]; T = np.clip(g + (T - g) * q['satur'], 0, 1); T = T * mix(np.array(q['cool'], np.float32), np.array(q['warm'], np.float32), ramp(g[..., 0], .15, .75)); T = np.clip(T, 0, 1).astype(np.float32)
    if '--plain' not in sys.argv and q['paint']:
        # 笔触只留一层意思：大面上看得见一点点刷痕，轮廓和细节还是渲出来的
        gray = lum(T); gx, gy = (cv2.Sobel(G(gray, 2.2 * k), cv2.CV_32F, *a) for a in ((1, 0), (0, 1))); angle = np.where(np.hypot(gx, gy) > .02, np.arctan2(gx, -gy), .05).astype(np.float32); seg = (index * 16 + np.round(gray * 9)).astype(int); busy = np.clip(G(np.hypot(gx, gy), 3 * k) / .10, .6, 1.7).astype(np.float32); B, thick = brush.paint(T, angle, seg, busy, sizes=[s * k for s in (17, 10, 6.4, 4.2)], jitter=.55); B = brush.relief(B, thick, .02, k); keep = np.clip(G(np.hypot(cv2.Sobel(gray, cv2.CV_32F, 1, 0), cv2.Sobel(gray, cv2.CV_32F, 0, 1)), 1.2 * k) * 1.7, 0, 1); T = mix(T, B, q['paint'] * (1 - keep * .85) * np.where(solid, 1, .55))
    f = q['fade']; T = f + T * (1 - f * 1.15); T = T * (1 - .13 * (((u - .5) / .62) ** 2 + ((v - .5) / .62) ** 2) ** 1.5)[..., None]; T = T + (G(np.random.default_rng(3).normal(size=(h, w)).astype(np.float32), .8 * k) * .016)[..., None]; out = option('--out', HERE / f'out/{name}.jpg'); Image.fromarray((np.clip(T, 0, 1) * 255 + .5).astype(np.uint8)).save(out, quality=95); print('好了', out, round(time.time() - t0, 1), '秒')


if __name__ == '__main__': main()

"""把 hall.py 拍的十三张（npy）合成网页用的图。剑的钢面按“剑”那张提亮。灯光存成灰度（颜色在网页里上），三盏一张，放在红绿蓝里；底一张；火苗一张；料子的颜色缩小存一张。
art/r.sh art/orgs/inquisition/export.py <hall_宽 文件夹> [wide|tall]        写 site/orgs/inquisition/img/hall-<套>-{base,a,b,c,fire,hue,still}.webp
存法：除以最亮值，开平方后存 8 位（暗处才够细）；网页里先平方再乘回来。加一点点噪点防止暗处一道道的。算式在 tone.py。"""
import os, sys, json, pathlib
import cv2, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from tone import W_, PEAK, BASE, light, tone  # noqa: E402
SRC = pathlib.Path(sys.argv[1]); PICK = sys.argv[2:] or ['wide', 'tall']; SEATS = json.load(open('art/orgs/inquisition/_seats.json')); OUT = pathlib.Path('site/orgs/inquisition/img'); rng = np.random.default_rng(3); DEAD = ('达里奥', '安纳斯塔西奥', '西尔弗')
enc = lambda v, top: np.clip(np.sqrt(np.clip(v / top, 0, 1)) * 255 + rng.uniform(-.5, .5, v.shape), 0, 255).round().astype(np.uint8)
def save(im, path, q=90): p = str(SRC / f'_{path}.png'); cv2.imwrite(p, cv2.cvtColor(im, cv2.COLOR_RGB2BGR)); os.system(f'cwebp -quiet -q {q} -m 6 -sharp_yuv "{p}" -o "{OUT}/{path}.webp"'); return os.path.getsize(OUT / f'{path}.webp') // 1024
def noise(n=512):          # 四边接得上的云纹，雾和水波用；三个通道各一种
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)); f[0, 0] = 1; out = []
    for k, power in enumerate((1.7, 1.35, 1.9)):
        a = np.fft.ifft2(np.fft.fft2(np.random.default_rng(40 + k).normal(size=(n, n))) * f ** -power * (f > 1.5)).real; r = a.ravel().argsort().argsort().reshape(n, n) / n ** 2; out.append(.5 + (a / a.std()) * .17 if k < 2 else r)
    return (np.clip(np.dstack(out), 0, 1) * 255).astype(np.uint8)
print('noise', save(noise(), 'noise', 92), 'KB')
for name in PICK:
    H = SEATS[name]; who = list(H['seat']); read = lambda s: np.load(SRC / f'{name}_{s}.npy').astype(np.float32); base = read('底'); fire = read('火') @ W_; lamps = {n: read(n) @ W_ for n in who}; sword = np.clip(read('剑') @ W_, 0, 1); lamps = {n: v * (1 + 2.6 * sword) for n, v in lamps.items()}; base = base * (1 + 2.2 * sword[..., None])
    hue = read('色'); hue = cv2.GaussianBlur(hue, (0, 0), 1.2); hue = hue / np.maximum((hue @ W_)[..., None], 1e-4); hue = (hue / np.median(hue.reshape(-1, 3), 0)) ** 1.7; size = {}
    size['base'] = save(enc(base, BASE), f'hall-{name}-base')
    for i, key in enumerate('abc'): size[key] = save(np.dstack([enc(lamps[n], PEAK) for n in who[i * 3:i * 3 + 3]]), f'hall-{name}-{key}')
    size['fire'] = save(np.dstack([enc(fire, 3.)] * 3), f'hall-{name}-fire', 80); size['hue'] = save((np.clip(cv2.resize(hue, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) / 2, 0, 1) * 255 + .5).astype(np.uint8), f'hall-{name}-hue', 82)
    h, w = base.shape[:2]; L, T, SW, SH = H['shot']; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); px, py = xx / w * SW + L, yy / h * SH + T; c = base + fire[..., None] * np.array([1., .62, .74]) + sum(light(lamps[n], .16 if n in DEAD else 1.) for n in who) * hue
    under = py > H['ground'] + 11; row = np.clip(((2 * (H['ground'] + 11) - py[:, 0]) - T) / SH * h, 0, h - 1).astype(int); wet = cv2.GaussianBlur(c[row], (0, 0), 5) * (.36 - .16 * np.clip((py - H['ground'] - 11) / 90, 0, 1))[..., None]; c = np.where(under[..., None], wet, c)
    size['still'] = save((tone(c) * 255).astype(np.uint8), f'hall-{name}-still', 86); print(name, base.shape, size, 'KB', who)

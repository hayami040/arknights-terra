"""things.sh 拍好的几张转成网页图。art/r.sh art/orgs/inquisition/things_web.py
写 site/orgs/inquisition/img/：lamp-body（灯身，带透明）、lamp-fire（火光；玻璃露出来的地方放在透明通道里）、lamp（没有显卡画布时用的整张）、chain、book、page、leaf（翻着的那张纸）。"""
import os, pathlib, cv2, numpy as np
A, OUT = pathlib.Path('out/orgs/inquisition'), pathlib.Path('site/orgs/inquisition/img'); T = A / 'things'
read = lambda n: (lambda a: a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255))(cv2.imread(str(T / f'{n}.png'), cv2.IMREAD_UNCHANGED))
def save(im, name, q, more=''): p = str(T / f'_{name}.png'); cv2.imwrite(p, (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)); os.system(f'cwebp -quiet -q {q} -m 6 -sharp_yuv {more} "{p}" -o "{OUT}/{name}.webp"'); print(name, im.shape[1], im.shape[0], os.path.getsize(OUT / f'{name}.webp') // 1024, 'KB')
body, fire, bare = read('灯身'), read('火光')[..., :3], read('罩')[..., :3].mean(-1); bare = np.clip((bare - .6) / .35, 0, 1); save(body, 'lamp-body', 90); save(np.dstack([fire, bare]), 'lamp-fire', 90, '-exact')
h, w = bare.shape; y, x = np.mgrid[0:h, 0:w]; X, Z = (x / w - .5) * .62, 1.1017 - y / h * 1.1625 - .215; t = np.clip(Z / .15, 0, 1); half = .036 * np.sqrt(np.clip(t, 0, 1) + .02) * np.clip(1 - t, 0, 1) ** .7 * 1.9 + 1e-4; f = np.clip(1 - np.abs(X) / half, 0, 1) * (Z > 0) * (Z < .15); lin = lambda v: v ** 2.2
col = lin(body[..., :3]) * body[..., 3:] + lin(fire) + (f ** .6 * bare)[..., None] * np.array([.86, .90, 1.]) * 1.6; col = 1 - np.exp(-col * 1.35); al = np.clip(np.maximum(body[..., 3], col.max(-1) * 1.4), 0, 1); save(np.dstack([np.clip(col / np.maximum(al, 1e-3)[..., None], 0, 1) ** (1 / 2.2), al]), 'lamp', 88)
save(read('链'), 'chain', 88); save(read('book'), 'book', 88); save(read('page'), 'page', 88); save(cv2.imread(str(A / 'tex/leaf.png')).astype(np.float32) / 255, 'leaf', 86)

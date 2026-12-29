"""从《大地巡旅》第 5 章第 104 页的扫描图里裁出三家家徽，去掉印刷网点，给描的人对着看。只用来对照。
用法：uv run --no-project --python 3.12 --with pymupdf --with pillow --with numpy --with opencv-python-headless python -I art/orgs/council/scan.py"""
import io, pathlib, cv2, numpy as np, pymupdf
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'out/orgs/council/scan'; O.mkdir(parents=True, exist_ok=True)
d = pymupdf.open(R / 'references/near/dadi-xunlv/CHAPTER_5.pdf'); im = np.asarray(Image.open(io.BytesIO(d.extract_image(d[103].get_images()[0][0])['image'])).convert('RGB')).astype(np.float32); X0, Y0 = int(.70 * 5060), int(.475 * 7020); x1, y1 = int(.68 * 5060), int(.617 * 7020)
BOX = {'browntail_ring': (X0 + 285, Y0 + 20, 200, 160), 'silverash_ring': (X0 + 285, Y0 + 815, 190, 150), 'pailrloche_ring': (X0 + 835, Y0 + 365, 130, 230), 'browntail': (x1 + 885, y1 + 34, 104, 100), 'silverash': (x1 + 448, y1 + 22, 112, 108), 'pailrloche': (x1 + 8, y1 + 16, 96, 126)}
for n, (x, y, w, h) in BOX.items():
    a = im[y:y + h, x:x + w]; sat = a.max(-1) - a.min(-1); ink = np.clip(sat / np.percentile(sat, 97), 0, 1); s = 2.2 if 'ring' in n else 1.5; q = cv2.GaussianBlur(ink, (0, 0), s); q = q / np.percentile(q, 96); np.save(O / f'{n}.npy', q); k = 8
    b = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); c = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); Image.fromarray(np.hstack([b.clip(0, 255), np.repeat((255 - c.clip(0, 1) * 255)[..., None], 3, 2)]).astype(np.uint8)).save(O / f'{n}.png'); print(n, a.shape)

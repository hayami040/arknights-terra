"""两张草图并排：art/r.sh art/near/side.py 左.png 左名 右.png 右名 输出.jpg"""
import pathlib, sys, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import lettering
from terra_comp import paste; from thick_comp import hexc
a, an, b, bn, out = sys.argv[1:]; g = 36; ims = [cv2.resize(cv2.imread(f)[..., ::-1], (1600, 1000), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 for f in (a, b)]; C = np.ones((1000 + 2 * g + 64, 3200 + 3 * g, 3), np.float32) * hexc('#101416')
for i, (im, n) in enumerate(zip(ims, (an, bn))): x = g + i * (1600 + g); C[g:g + 1000, x:x + 1600] = im; t, pad = lettering.text(n, 34, 900, .1); paste(C, np.dstack([np.broadcast_to(hexc('#ead9c3'), t.shape + (3,)), t]), x - pad, g + 1000 + 20 - pad)
cv2.imwrite(out, (np.clip(C, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])

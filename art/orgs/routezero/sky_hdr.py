"""把 sky.mjs 算的天去掉一点颗粒，存成 photos.py 用的 HDR。用法：art/r.sh art/orgs/routezero/sky_hdr.py 公路 [看一眼.jpg]"""
import pathlib, sys
import json, cv2, numpy as np
F = pathlib.Path(__file__).resolve().parent / 'out/sky'; n = sys.argv[1]; q = json.loads((F / f'{n}.json').read_text()); a = np.fromfile(F / f'{n}.f32', np.float32).reshape(q['h'], q['w'], 3)
a = np.nan_to_num(a, nan=0, posinf=8); a = cv2.bilateralFilter(np.minimum(a, 12), 5, .10, 1.6); open(F / f'{n}.hdr', 'wb').write(cv2.imencode('.hdr', a[..., ::-1].astype(np.float32))[1].tobytes())
if len(sys.argv) > 2: b = np.maximum(a * .9, 0); b = b / (1 + b * .45); w = 1500; b = cv2.resize(b, (w, round(w * q['h'] / q['w'])), interpolation=cv2.INTER_AREA); cv2.imwrite(sys.argv[2], (np.clip(b, 0, 1) ** (1 / 2.2) * 255).astype('uint8')[..., ::-1])
print(n, a.shape, np.percentile(a, [1, 50, 99.5]).round(3))

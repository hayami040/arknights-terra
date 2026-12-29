"""把 hall.py 拍的几张合起来看一眼，缺的灯用没有算。art/r.sh art/orgs/inquisition/look.py <文件夹> <wide|tall> 输出.jpg"""
import sys, json, pathlib, cv2, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from tone import *  # noqa: E402,F403
D, name, out = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]; H = json.load(open('art/orgs/inquisition/_seats.json'))[name]; read = lambda s: np.load(D / f'{name}_{s}.npy').astype(np.float32)
hue = read('色'); hue = hue / np.maximum((hue @ W_)[..., None], 1e-4); hue = hue / np.median(hue.reshape(-1, 3), 0); c = read('底'); dead = ('达里奥', '安纳斯塔西奥', '西尔弗'); L, T, SW, SH = H['shot']; h, w = c.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s = SW / w
for n, q in H['seat'].items():
    if (D / f'{name}_{n}.npy').exists(): g = read(n) @ W_; print(n, np.percentile(g, [50, 90, 99]).round(4), g.max().round(1)); c = c + light(g, .16 if n in dead else 1.) * hue
c = c + (read('火') @ W_)[..., None] * np.array([1., .62, .74])
cv2.imwrite(out, (tone(c)[..., ::-1] * 255).astype(np.uint8), [1, 93])

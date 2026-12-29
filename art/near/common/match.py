"""近景和远景定稿对不对得上：把 定稿/泰拉_远景.png 按每个点的地图坐标投到近景的镜头里，和近景上下放；再量水陆、版图、江差几格。
用法：go.sh <国> match [--w 1600|3200]     输出 out/near/<国>/<宽>/match.jpg（上面是远景投过来的，下面是近景）"""
import pathlib, sys, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import nation, agree
L, opt, ARGS = nation.args(__doc__); F = L['far']; D = np.load(L['wdir'] / 'render.npz'); im = cv2.imread(str(L['wdir'] / 'final.png')); far = cv2.imread(str(nation.ROOT / '定稿/泰拉_远景.png')); h, w = im.shape[:2]
P = D['Position'].astype(np.float64); o = D['origin']; P = cv2.resize(P, (w, h), interpolation=cv2.INTER_NEAREST); mx, my, z = P[..., 0] + o[0], o[1] - P[..., 1], np.clip(P[..., 2] / L['V'], 0, 9)
c = F['camera']; p = np.deg2rad(c['pitch']); t = np.tan(np.deg2rad(c['fov']) / 2); tx, ty = c['target']; X, Y, Z = mx - tx, my - ty - c['dist'] * np.cos(p), z - c['dist'] * np.sin(p); dep = -Y * np.cos(p) - Z * np.sin(p); fx = (X / dep / t * .5 + .5) * far.shape[1]; fy = (.5 - (-Y * np.sin(p) + Z * np.cos(p)) / dep / t / (far.shape[0] / far.shape[1]) * .5) * far.shape[0]
q = cv2.remap(far, fx.astype(np.float32), fy.astype(np.float32), cv2.INTER_CUBIC); q = np.clip(q * 1.25, 0, 255).astype(np.uint8); agree.report(L); s = (1500, 1500 * h // w); f = L['wdir'] / 'match.jpg'; cv2.imwrite(str(f), np.vstack([cv2.resize(q, s, interpolation=cv2.INTER_AREA), cv2.resize(im, s, interpolation=cv2.INTER_AREA)]), [cv2.IMWRITE_JPEG_QUALITY, 92]); print('对照图', f.relative_to(nation.ROOT))

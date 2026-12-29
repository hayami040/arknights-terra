"""把模拟的布粗粗画出来看形状和节奏，不是成品的样子。用法：（经 blow.sh --look）look.py wide|tall      出 out/orgs/reunion/blow/<样式>_look.jpg"""
import pathlib, sys
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'out/orgs/reunion/blow'; kind = sys.argv[1]; name = sys.argv[sys.argv.index('--name') + 1] if '--name' in sys.argv else kind; d = np.load(O / f'{name}.npz'); P = d['P']; W, H = d['size'] / 900; k = 300; L = np.array([-.52, -.46, .72]); L /= np.linalg.norm(L)
def draw(p):
    im = np.full((int((H + .16) * k), int((W + .1) * k), 3), 24, np.uint8); a = np.gradient(p, axis=1); b = np.gradient(p, axis=0); n = np.cross(a, b); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; back = n[..., 2:] < 0; n = np.where(back, -n, n); s = np.clip(n @ L, 0, 1) * .85 + .18; s = np.where(back[..., 0], s * .7, s)
    q = p[..., :2] * k + [.03 * k, .06 * k]; z = p[..., 2]; c = [q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]]; order = np.argsort(z[:-1, :-1].ravel()); w = z.shape[1] - 1
    for m in order: i, j = divmod(m, w); g = s[i, j]; cv2.fillConvexPoly(im, np.int32([x[i, j] for x in c]), (int(28 * g * 1.0), int(98 * g ** 1.15), int(min(255, 240 * g ** .9))))
    return im
times = [2, 2.4, 2.8, 3.2, 3.6, 4, 4.4, 4.8] if '--idle-only' in sys.argv else [0, .05, .1, .15, .2, .25, .3, .4, .5, .6, .8, 1.0, 1.2, 1.5, 1.8, 2.1, 2.4, 2.7, 3.0, 3.5, 4, 4.5, 5, 5.5]; tiles = []
for t in times: im = draw(P[min(len(P) - 1, int(t * 60))]); cv2.putText(im, f'{t}', (8, 18), 0, .5, (255, 255, 255), 1); tiles.append(im)
c = 4 if kind == 'wide' else 6; cv2.imwrite(str(O / f'{name}_look.jpg'), np.vstack([np.hstack(tiles[i:i + c]) for i in range(0, len(tiles), c)])); print(O / f'{name}_look.jpg')

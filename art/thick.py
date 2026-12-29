"""厚涂：渲染结果 → 目标色 → 一笔一笔画。用法：R thick.py 输入.npz 输出.png [--fast]"""
import sys, json, pathlib, numpy as np, cv2, time
from scipy import ndimage as N
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import brush
def srgb(x): x = np.clip(x, 0, None); return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055)
def lum(a): return a @ np.array([.2126, .7152, .0722], np.float32)
def ramp(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def G(a, s): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def load(f):
    D = dict(np.load(f)); P = D['Position']; W = np.load(HERE.parent / 'out/world.npz'); X = P[..., 0] + D['origin'][0]; Y = D['origin'][1] - P[..., 1]; res = float(W['res']); u = np.clip((X - W['X0']) / res - .5, 0, W['H'].shape[1] - 1); v = np.clip((Y - W['Y0']) / res - .5, 0, W['H'].shape[0] - 1); D['mx'], D['my'] = X, Y
    D['at'] = lambda k: N.map_coordinates(W[k].astype(np.float32), [v, u], order=1); return D
def flow(D):
    """笔走的方向：陡坡顺坡往下，平地横着走"""
    n = D['Normal']; sl = np.hypot(n[..., 0], n[..., 1]); pr = D['proj']; P = D['Position']; h, w = sl.shape
    def scr(p): q = np.concatenate([p, np.ones(p.shape[:-1] + (1,), np.float32)], -1) @ pr.T; return np.stack([q[..., 0] / q[..., 3] * w / 2, -q[..., 1] / q[..., 3] * h / 2], -1)
    down = np.stack([n[..., 0], n[..., 1], -sl ** 2 / np.maximum(n[..., 2], .15)], -1); down /= np.maximum(np.linalg.norm(down, axis=-1, keepdims=True), 1e-4); a = scr(P); b = scr(P + down * .6); d = b - a; d /= np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-4); m = ramp(sl, .18, .5)[..., None]; d = d * np.where(d[..., 1:] < 0, -1, 1); base = np.stack([np.ones((h, w)), .10 * np.sin(P[..., 0] * .11 + P[..., 1] * .07)], -1); f = d * m + base * (1 - m); c2, s2 = f[..., 0] ** 2 - f[..., 1] ** 2, 2 * f[..., 0] * f[..., 1]; k = w / 1600; return np.arctan2(G(s2, 5 * k), G(c2, 5 * k)) / 2
def segments(D):
    """哪几块不能互相涂过界：不同的东西、前后隔开的面、转得急的面"""
    z = D['Depth']; n = D['Normal']; i = np.round(D['Object Index']).astype(int); j = np.zeros(z.shape, bool)
    for ax in (0, 1): j |= np.abs(np.gradient(z, axis=ax)) / np.maximum(z, 1) > .006; j |= np.abs(np.gradient(i.astype(float), axis=ax)) > 0
    city = i >= 10; q = np.where(n[..., 2] > .72, 0, 1 + ((np.arctan2(n[..., 1], n[..., 0]) / (np.pi / 2) + 4.5).astype(int) % 4)); e = np.zeros(z.shape, bool); e[:, 1:] |= q[:, 1:] != q[:, :-1]; e[1:] |= q[1:] != q[:-1]; al = srgb(np.maximum(D['Diffuse Color'], 0)); dc = np.zeros(z.shape, bool); dc[:, 1:] |= np.abs(np.diff(al, axis=1)).max(-1) > .075; dc[1:] |= np.abs(np.diff(al, axis=0)).max(-1) > .075; j |= (e | dc) & city
    lab, k = N.label(~j); size = np.bincount(lab.ravel()); lab[size[lab] < 24] = 0; idx = N.distance_transform_edt(lab == 0, return_distances=False, return_indices=True); return lab[tuple(idx)]
if __name__ == '__main__':
    t0 = time.time(); D = load(sys.argv[1]); c = np.maximum(D['Combined'][..., :3], 0); h, w = c.shape[:2]; k = w / 1600; T = srgb(c * (1 + c / 9) / (1 + c * .6)).astype(np.float32); ang = flow(D); seg = segments(D); sl = 1 - np.clip(D['Normal'][..., 2], 0, 1); e = G(np.hypot(N.sobel(lum(T), 0), N.sobel(lum(T), 1)), 6 * k); det = np.clip(e / np.percentile(e, 92), .08, 1.4); print('准备', round(time.time() - t0, 1)); t0 = time.time()
    C, g = brush.paint(T, ang, seg, det, sizes=[s * k for s in (56, 30, 16, 9, 5)]); C = brush.relief(C, g, .05, k); print('画', round(time.time() - t0, 1)); Image.fromarray((C * 255 + .5).astype(np.uint8)).save(sys.argv[2])

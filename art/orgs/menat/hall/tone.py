"""把渲出来的 npy 调成图：曝光、压高光、晕光、一点点颗粒。
用法：art/r.sh tone.py 输入.npy 输出 [曝光] [光柱.npy 光柱多强]。以后网页要用的几张图都从这里过，曝光写在 pack.py。"""
import sys, numpy as np, cv2
def tone(a, ev=1., air=None, much=1., scale=1., grain=.004):
    a = np.nan_to_num(np.maximum(a[..., :3].astype(np.float32), 0)) * ev; s = scale
    if air is not None: b = np.maximum(np.nan_to_num(air.astype(np.float32)), 0); a = a + cv2.GaussianBlur(cv2.resize(b, a.shape[1::-1], interpolation=cv2.INTER_CUBIC), (0, 0), 1.5 * s) * much * ev
    hot = np.minimum(np.maximum(a - 1., 0), 8); small = cv2.resize(hot, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); up = lambda q: cv2.resize(q, a.shape[1::-1], interpolation=cv2.INTER_CUBIC)
    a = a + cv2.GaussianBlur(hot, (0, 0), 4 * s) * .10 + up(cv2.GaussianBlur(small, (0, 0), 4 * s)) * .07 + up(cv2.GaussianBlur(small, (0, 0), 15 * s)) * .05
    y = a @ np.array([.2126, .7152, .0722], np.float32); k = np.where(y > .6, .6 + .4 * (1 - np.exp(-(y - .6) / .55)), y); a = a * (k / np.maximum(y, 1e-5))[..., None]; over = np.maximum(a.max(-1, keepdims=True) - 1, 0); a = a + (k[..., None] - a) * np.clip(over * 1.2, 0, 1)
    a = np.clip(a, 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); return np.clip(a + np.random.default_rng(1).normal(0, grain, a.shape[:2])[..., None], 0, 1)
if __name__ == '__main__':
    A = sys.argv; a = np.load(A[1]); air = np.load(A[4]) if len(A) > 4 else None; o = tone(a, float(A[3]) if len(A) > 3 else 1., air, float(A[5]) if len(A) > 5 else 1., 1.); cv2.imwrite(A[2], (o[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])

"""不渲染，几秒看一眼光影：art/r.sh art/orgs/council/snow_look.py wide|tall [家徽] 输出.png [每 u 几个像素]"""
import sys, pathlib, numpy as np; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import snow_ground as S
from PIL import Image
mode, key, out = sys.argv[1], sys.argv[2], sys.argv[3]; key = None if key == '-' else key; q = float(sys.argv[4]) if len(sys.argv) > 4 else .5
x0, y0, w, h = S.rect(mode) if key else (0, 0, *S.PAGE[mode]['size']); X, Y = np.meshgrid(x0 + (np.arange(int(w * q)) + .5) / q, y0 + (np.arange(int(h * q)) + .5) / q); z = S.full(X, Y, mode, key)
el = np.radians(29); L = np.array([-.62 * np.cos(el), -.785 * np.cos(el), np.sin(el)]); gy, gx = np.gradient(z * q); n = np.stack([-gx, -gy, np.ones_like(z)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); lit = np.clip(n @ L, 0, 1) / L[2]
hid = np.zeros_like(z)                                                       # 顺着光往回走，看有没有被挡
for s in np.arange(1.5, 130, 1.6 / q): i = np.round(s * L[0] / np.cos(el) * q).astype(int); j = np.round(s * L[1] / np.cos(el) * q).astype(int); b = np.roll(z, (-j, -i), (0, 1)); hid = np.maximum(hid, np.clip((b - z - s * np.tan(el)) / 1.5, 0, 1))
lit = lit * (1 - hid); c = lit[..., None] * np.array([.60, .58, .555]) + np.array([.31, .36, .42]) * (.6 + .4 * n[..., 2:]); Image.fromarray((np.clip(np.where(c <= .0031, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055), 0, 1) * 255).astype(np.uint8)).save(out); print(out, z.min(), z.max())

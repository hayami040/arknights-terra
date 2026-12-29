"""把各国版图对到一张规整的六边形网上。输出 out/terra_hex.json：网的参数、每格归哪国。"""
import json, pathlib, numpy as np, cv2
from scipy import optimize as O
R = pathlib.Path(__file__).resolve().parents[1]; Z = np.load(R / 'out/terra_read.npz'); own = Z['own']; ids = list(Z['ids']); m = (own > 0).astype(np.float32); h, w = m.shape; C0 = np.array([600., 380.])
# 每格里取 37 个点看是不是一整格都在里面或都在外面
pts = [(r * np.cos(t), r * np.sin(t)) for r, n in ((0, 1), (.33, 6), (.60, 12), (.80, 18)) for t in np.arange(n) * 2 * np.pi / max(n, 1) + .2]; P = np.array(pts)
q, r = np.meshgrid(np.arange(-46, 47), np.arange(-34, 35)); q = q.ravel(); r = r.ravel(); u = np.stack([q + (r % 2) * .5, r * np.sqrt(3) / 2], -1)          # 边到边宽度为 1
def pos(p, uv): a, b, c, d, tx, ty, k1, k2 = p; v = uv @ np.array([[a, c], [b, d]]).T; s = 1 + k1 * v[:, :1] / 1000 + k2 * v[:, 1:] / 1000; return v / s + np.array([tx, ty])
def cells(p):
    c = pos(p, u); ok = (c[:, 0] > 60) & (c[:, 0] < 1200) & (c[:, 1] > 50) & (c[:, 1] < 730); s = np.stack([pos(p, u[ok] + d / np.sqrt(3) * .98) for d in P], 1); v = cv2.remap(m, s[..., 0].astype(np.float32), s[..., 1].astype(np.float32), cv2.INTER_LINEAR); return ok, v
def cost(p): ok, v = cells(p); f = v.mean(1); return -np.mean((2 * f - 1) ** 2) if ok.any() else 0
best = min(((cost([a, 0, 0, a, tx, ty, 0, 0]), a, tx, ty) for a in np.arange(16, 21.6, .15) for tx in C0[0] + np.linspace(0, 1, 7)[:-1] * a for ty in C0[1] + np.linspace(0, 1, 9)[:-1] * a * 1.733), key=lambda t: t[0]); print('粗找', best)
x = np.array([best[1], 0, 0, best[1], best[2], best[3], 0, 0]); step = np.array([.12, .05, .05, .12, 2, 2, .02, .02])
for k in range(6): S = np.vstack([x] + [x + np.eye(8)[i] * step[i] * (.7 ** k) for i in range(8)]); x = O.minimize(cost, x, method='Nelder-Mead', options=dict(initial_simplex=S, maxiter=500, xatol=1e-4, fatol=1e-6)).x
print('细找', cost(x), x.round(3)); ok, v = cells(x); c = pos(x, u); idx = np.where(ok)[0]; out = []
s = np.stack([pos(x, u[ok] + d / np.sqrt(3) * .8) for d in P], 1); lab = own[np.clip(s[..., 1].round().astype(int), 0, h - 1), np.clip(s[..., 0].round().astype(int), 0, w - 1)]
for j, i in enumerate(idx):
    b = np.bincount(lab[j], minlength=len(ids) + 1); k = int(b.argmax()); share = b[1:].sum() / len(P)
    if share > .5: k = 1 + int(b[1:].argmax()); out.append([int(q[i]), int(r[i]), ids[k - 1]])
f = v.mean(1); print('格子', len(out), '拿不准的', int(((f > .25) & (f < .75)).sum())); import collections; print(collections.Counter(o[2] for o in out))
json.dump(dict(p=list(map(float, x)), cells=out), open(R / 'out/terra_hex.json', 'w'))
vis = cv2.cvtColor(np.clip(Z['L'], 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR); vis = cv2.resize(vis, None, fx=2, fy=2); rng = np.random.default_rng(3); col = {i: tuple(int(a) for a in rng.integers(60, 255, 3)) for i in ids}; ang = np.deg2rad(np.arange(6) * 60 + 30)
for a, b, n in out: uv = np.array([[a + (b % 2) * .5, b * np.sqrt(3) / 2]]) + np.stack([np.cos(ang), np.sin(ang)], -1) / np.sqrt(3); cv2.polylines(vis, [np.round(pos(x, uv) * 2).astype(np.int32)], True, col[n], 1, cv2.LINE_AA)
cv2.imwrite(str(R / 'out/_look/hex.jpg'), vis[100:1480, 160:2360])

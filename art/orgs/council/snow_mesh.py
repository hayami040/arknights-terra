"""把 snow_ground.py 的雪面算成网格，给 Blender 用。用法：art/r.sh art/orgs/council/snow_mesh.py wide|tall <家徽|-> [粗细，1 = 正式]   产物 out/orgs/council/snow/mesh_<mode>_<家徽>.npz"""
import sys, pathlib, numpy as np; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import snow_ground as S
mode, key = sys.argv[1:3]; q = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; key = None if key == '-' else key; MARGIN = 240
def line(a, b, inner, outer): return np.concatenate([np.arange(a - MARGIN, a - 8, outer), np.arange(a - 8, b + 8, inner), np.arange(b + 8, b + MARGIN + outer, outer)])
if key: x0, y0, w, h = S.rect(mode); k = S.PAGE[mode]['d'] / 380; fine, rough = .42 * k * q, 2.5
else: x0, y0, (w, h) = 0, 0, S.PAGE[mode]['size']; fine, rough = .95 * q, 3.
xs, ys = line(x0, x0 + w, fine, rough), line(y0, y0 + h, fine, rough); X, Y = np.meshgrid(xs, ys); z = np.concatenate([S.full(a, b, mode, key) for a, b in zip(np.array_split(X, 12), np.array_split(Y, 12))]); out = dict(xs=xs, ys=ys, z=z, rect=np.array([x0, y0, w, h]))
if key:
    out['pit'] = np.concatenate([S.pit(a, b, mode, key) for a, b in zip(np.array_split(X, 12), np.array_split(Y, 12))])
    c = S.clods(key); at = S.PAGE[mode]['at']; c[:, :3] *= k; c[:, 0] += at[0]; c[:, 1] += at[1]; out['clods'] = np.c_[c, S.full(c[:, 0], c[:, 1], mode, key)]
    t = (1 + 5 ** .5) / 2; V = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float); F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(5):                                                                                       # 正二十面体一层层切细成球
        e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, i = np.unique(e, axis=0, return_inverse=True); i = i.ravel() + len(V); m = len(F); a, b, d = i[:m], i[m:2 * m], i[2 * m:]; V = np.concatenate([V, V[u].mean(1)]); F = np.concatenate([np.c_[F[:, 0], a, d], np.c_[F[:, 1], b, a], np.c_[F[:, 2], d, b], np.c_[a, b, d]])
    V /= np.linalg.norm(V, axis=1, keepdims=True); shapes = []
    for s in range(16):                                                                                      # 雪块：几处削平、几处鼓包，表面毛
        g = np.random.default_rng(90 + s); r = np.ones(len(V))
        for _ in range(11): d = g.normal(size=3); d /= np.linalg.norm(d); lim = g.uniform(.50, .84); r = np.minimum(r, np.where(V @ d > .05, lim / np.maximum(V @ d, .05), 9))
        n3 = lambda f, sd: (S.perlin(V[:, 0] * f, V[:, 1] * f + V[:, 2] * f * .6, sd) + S.perlin(V[:, 1] * f, V[:, 2] * f - V[:, 0] * f * .5, sd + 1) + S.perlin(V[:, 2] * f + 5, V[:, 0] * f + V[:, 1] * f * .4, sd + 2)) / 1.8
        r = r + .22 * n3(1.5, s * 9) + .13 * n3(3.4, s * 9 + 3) + .07 * n3(8, s * 9 + 5) + .035 * n3(19, s * 9 + 6); shapes.append(V * r[:, None] * np.array([1, g.uniform(.72, 1), g.uniform(.62, .9)]))
    out |= dict(shapes=np.array(shapes, np.float32), faces=F)
np.savez(S.OUT / f'mesh_{mode}_{key or "-"}.npz', **out); print(mode, key, z.shape, z.min(), z.max(), len(out.get('clods', [])))

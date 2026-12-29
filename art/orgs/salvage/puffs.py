"""云要用的一块立体的“一团一团”：四面八方都拼得上。用法：art/r.sh puffs.py    写 out/puffs.bin（96×96×96，一格一个数）"""
import pathlib, numpy as np
from scipy.spatial import cKDTree
N = 96; g = (np.stack(np.meshgrid(*[np.arange(N)] * 3, indexing='ij'), -1).reshape(-1, 3) + .5) / N; r = np.random.default_rng(3); total = 0
for cells, k in ((4, .56), (9, .29), (19, .15)):
    d = cKDTree(r.random((cells ** 3, 3)), boxsize=1).query(g, workers=-1)[0] * cells; total = total + k * np.clip(1 - d / .95, 0, 1) ** .8          # 每团正中是 1，团和团之间是 0
total = (total - total.min()) / (total.max() - total.min()); (pathlib.Path(__file__).resolve().parent / 'out/puffs.bin').write_bytes((total * 255).astype(np.uint8).reshape(N, N, N).tobytes()); print('中位', np.median(total).round(3))

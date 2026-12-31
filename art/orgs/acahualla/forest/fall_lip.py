"""瀑布的沿口：峡谷边上有水的地方，一段一段取出来，给网页当场算水往哪落。形状和 land.py 里那一段同一个算法，所以和石头对得上。
用法：uv run --no-project --python 3.12 --with numpy --with scipy --with scikit-image python …/fall_lip.py [fall_lip.js 写到哪]；另写 out/orgs/acahualla/fall/lip.npz 给 scene.py 用"""
import sys, json, pathlib, numpy as np
H0 = pathlib.Path(__file__).resolve(); sys.path.insert(0, str(H0.parent)); from world import *
from skimage.measure import find_contours; from scipy.ndimage import uniform_filter1d, gaussian_filter1d
OUT = H0.parents[4] / 'out/orgs/acahualla/fall'; OUT.mkdir(parents=True, exist_ok=True)
a, b = np.meshgrid(np.arange(-120, 140, .5), np.arange(96, 430, .5), indexing='ij'); ga = gorge(a, b)
L = max(find_contours(ga, .5), key=len) * .5 + (-120, 96); wl = water(L[:, 0], L[:, 1]); wet = wl < -.6
S = uniform_filter1d(L, 25, axis=0, mode='nearest'); nx, ny = -(gorge(S[:, 0] + 1, S[:, 1]) - gorge(S[:, 0] - 1, S[:, 1])), -(gorge(S[:, 0], S[:, 1] + 1) - gorge(S[:, 0], S[:, 1] - 1)); nn = uniform_filter1d(np.stack([nx, ny], 1), 41, axis=0, mode='nearest'); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S, axis=0).T))]); edge = np.flatnonzero(np.diff(np.concatenate([[0], wet.astype(int), [0]]))).reshape(-1, 2); runs = []
for lo, hi in edge:
    if arc[hi - 1] - arc[lo] < 3: continue
    p, k, s = S[lo:hi], nn[lo:hi], arc[lo:hi]; deep = -wl[lo:hi]; q = np.arange(s[0], s[-1], .8); r = np.stack([np.interp(q, s, v) for v in (p[:, 0], p[:, 1], k[:, 0], k[:, 1], deep)], 1); r[:, 2:4] = gaussian_filter1d(r[:, 2:4], 7, axis=0, mode='nearest'); r[:, 2:4] = r[:, 2:4] * .55 + r[:, 2:4].mean(0) * .45; r[:, 2:4] /= np.linalg.norm(r[:, 2:4], axis=1)[:, None]
    runs.append((q, r)); u, v = px(r[:, 0], r[:, 1]); print(f'{len(q):4d} 点，{s[-1] - s[0]:5.0f} 米，u {s[0]:.0f}–{s[-1]:.0f}，画面 x {u.min():.0f}–{u.max():.0f}，y {v.min():.0f}–{v.max():.0f}，水深 {deep.max():.1f}')
np.savez(OUT / 'lip.npz', **{f'u{i}': q for i, (q, _) in enumerate(runs)}, **{f'r{i}': r for i, (_, r) in enumerate(runs)}, n=len(runs))
# 网页用：每个点 x、y、朝峡谷里的方向 x、y、水深；一段一个数组，隔 .8 米一个点
name = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else OUT / 'fall_lip.js'
rows = [dict(from_=round(float(q[0]), 1), points=[[round(float(v), 3) for v in p] for p in r]) for q, r in runs]
pathlib.Path(name).write_text('// 瀑布的沿口，art/orgs/acahualla/forest/fall_lip.py 写的，不手改。每段从峡谷边上第几米开始，隔 .8 米一个点：x、y、水往哪边落（x、y）、水深，都是米\nexport const LIP = ' + json.dumps(rows, separators=(',', ':')).replace('from_', 'from') + '\n')

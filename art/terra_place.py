"""给远景的头像找位置：站在本国的格子上，线短、少交叉、不压徽记和字。写回 terra.json。用法：R terra_place.py 渲染.npz [--n 60000] [--dry]"""
import json, pathlib, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from terra_comp import view, hexes, emblem
A = sys.argv; B_ = '--b' in A; LF = HERE / ('terra_b.json' if B_ else 'terra.json'); L = json.load(open(LF)); D = dict(np.load(A[1])); W = np.load(HERE.parent / ('out/terra_world_b.npz' if B_ else 'out/terra_world.npz')); px = view(D, W)[0]; k = D['Depth'].shape[1] / 1600; own, corners, centre = hexes(); N = L['nations']; P = L['people']; names = list(P); UP = 34; P_UP = 26
FREE = {'罗德岛', '阿戈尔'}; cells = {}
for n, q in N.items():
    mine = [c for c, v in own.items() if v == q.get('id')]; allc = [(a, b) for a in range(-34, 36) for b in range(-22, 24)]
    if len(mine) < 14: c0 = np.array(q['at'], float); near = [c for c in allc if np.hypot(*(centre(*c) - c0)) < (58 if n in FREE else 46) and own.get(c) in (None, q.get('id'))]; mine = list({*mine, *near})
    cells[n] = np.array([centre(*c) for c in mine])
S = {n: (px(c, P_UP) if B_ else px(c)) / k - [0, 0 if B_ else UP] for n, c in cells.items()}; HOME = {}; box = []
for n, c in cells.items():
    mine = np.array([centre(*q) for q, v in own.items() if v == N[n].get('id')] or [N[n]['at']]); e0 = np.array(N[n]['at'], float); out = np.min(np.hypot(*(c[:, None] - mine[None]).transpose(2, 0, 1)), 1); HOME[n] = np.clip(out - 20, 0, None) * 2.2 + np.clip(np.hypot(*(c - e0).T) - 46, 0, None) * (1.6 if len(mine) < 14 else .10)
for n, q in N.items():
    if B_:
        gx, gy = q.get('gat', q['at']); H = q.get('gh', q['h'] * 1.5) * 1.3; x, y = px([[gx, gy + H / 2 + 5]])[0] / k; tw = len(n) * q['t'] * 1.05; x0, y0 = px([[gx, gy]])[0] / k; box += [(x - tw / 2 - 6, y - 2, x + tw / 2 + 6, y + q['t'] + 2), (x0 - 34, y0 - 22, x0 + 34, y0 + 22)]; continue
    x, y = px([q['at']])[0] / k; e = emblem(q.get('logo', n), q['h']); eh, ew = e.shape; t = q['t']; tw = len(n) * t * 1.04; box.append((x - ew / 2, y - eh / 2, x + ew / 2, y + eh / 2)); s = q['side']; bx = (x + ew / 2 + 5, y - t / 2) if s == 'r' else (x - ew / 2 - 5 - tw, y - t / 2) if s == 'l' else (x - tw / 2, y + eh / 2 + 4); box.append((*bx, bx[0] + tw, bx[1] + t))
box = np.array(box); idx = {n: i for i, n in enumerate(names)}; T = np.array([[idx[a], idx[b]] for a, b, *_ in L['ties']]); wt = np.array([t[3] if len(t) > 3 else 1 for t in L['ties']])
def segd(p, a, b): d = b - a; t = np.clip(((p - a) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-6), 0, 1); return np.hypot(*np.moveaxis(p - (a + d * t[..., None]), -1, 0))
def cross(a, b, c, d): o = lambda p, q, r: (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0]); return (o(a, b, c) * o(a, b, d) < 0) & (o(c, d, a) * o(c, d, b) < 0)
I, J = np.triu_indices(len(T), 1); I2, J2 = np.triu_indices(len(names), 1)
def cost(X, pick=None, parts=False):
    home = 0 if pick is None else sum(HOME[P[n]['nation']][pick[i]] + (ZONE[n][pick[i]] if n in ZONE else 0) for i, n in enumerate(names))
    d = np.hypot(*(X[I2] - X[J2]).T); hit = np.clip(76 - d, 0, None).sum() * 6; dx = np.maximum(np.maximum(box[:, 0] - X[:, None, 0], X[:, None, 0] - box[:, 2]), 0); dy = np.maximum(np.maximum(box[:, 1] - (X[:, None, 1] + 46), X[:, None, 1] - 30 - box[:, 3]), 0); lab = (np.clip(27 - dx, 0, None) * (dy <= 0)).sum() * 16
    a, b = X[T[:, 0]], X[T[:, 1]]; ln = np.hypot(*(a - b).T); m = (T[I, 0] != T[J, 0]) & (T[I, 0] != T[J, 1]) & (T[I, 1] != T[J, 0]) & (T[I, 1] != T[J, 1]); cr = (cross(a[I], b[I], a[J], b[J]) & m).sum(); q = segd(X[:, None], a[None], b[None]); q[T[:, 0], np.arange(len(T))] = 99; q[T[:, 1], np.arange(len(T))] = 99; near = np.clip(44 - q, 0, None).sum() * 7; cc = (box[:, :2] + box[:, 2:]) / 2; hw = (box[:, 2] - box[:, 0]) / 2; qb = segd(cc[:, None], a[None], b[None]); lb = np.clip(1 - qb / np.maximum(hw[:, None] * .9, 14), 0, None).sum() * 60
    return (int(cr), round(ln.sum()), round(hit + lab), round(near), round(lb), round(home)) if parts else hit + lab + cr * 34 + ln.sum() * .16 + np.clip(90 - ln, 0, None).sum() * 1.2 + near + lb + home
ZONE = {n: np.where((lambda c, z: (c[:, 0] < z[0]) | (c[:, 0] > z[2]) | (c[:, 1] < z[1]) | (c[:, 1] > z[3]))(cells[q['nation']], q['zone']), 900., 0.) for n, q in P.items() if q.get('zone')}
rng = np.random.default_rng(int(A[A.index('--seed') + 1]) if '--seed' in A else 4); X0 = np.array([(px([P[n]['at']], P_UP)[0] / k if B_ else px([P[n]['at']])[0] / k - [0, UP]) for n in names]); print('原来：交叉、总长、重叠、贴近、压字、离国', cost(X0, None, True)); best = (1e9, None)
for run in range(3):
    pick = np.array([int(np.hypot(*(S[P[n]['nation']] - X0[i]).T).argmin()) for i, n in enumerate(names)]); X = np.array([S[P[n]['nation']][pick[i]] for i, n in enumerate(names)]); c = cost(X, pick); n_it = int(A[A.index('--n') + 1]) if '--n' in A else 26000
    for it in range(n_it):
        t = 60 * (1 - it / n_it) ** 2 + .3; i = rng.integers(len(names)); O = S[P[names[i]]['nation']]; j = rng.integers(len(O)) if rng.random() < .4 else int(rng.choice(np.argsort(np.hypot(*(O - X[i]).T))[1:8])) if len(O) > 8 else rng.integers(len(O)); old, oj = X[i].copy(), pick[i]; X[i] = O[j]; pick[i] = j; c2 = cost(X, pick)
        if c2 < c or rng.random() < np.exp((c - c2) / t): c = c2
        else: X[i] = old; pick[i] = oj
        if c < best[0]: best = (c, X.copy(), pick.copy())
print('现在：', cost(best[1], best[2], True))
if '--dry' not in A:
    for i, n in enumerate(names): P[n]['at'] = [round(float(v), 1) for v in cells[P[n]['nation']][best[2][i]]]
    json.dump(L, open(LF, 'w'), ensure_ascii=False, indent=1)

"""渲好的 npy 有没有坏的（整片黑、有空洞、比同类暗太多）。内存紧张时显卡会交出半张图，不报错。art/r.sh sane.py    预期“坏的 0”"""
import pathlib, numpy as np
O = pathlib.Path(__file__).resolve().parents[4] / 'out/orgs/menat/hall'; bad = 0; G = {}
for f in sorted(O.glob('*.npy')):
    k = f.stem
    if not k.startswith(('big_', 'b_', 'p_', 'w_', 'air_')) or 'only' in k or '空' in k: continue
    a = np.load(f, mmap_mode='r')[::4, ::4, :3].astype(np.float32); m = float(np.nan_to_num(a).mean()); h, w = a.shape[:2]; tiles = [a[i * h // 8:(i + 1) * h // 8, j * w // 8:(j + 1) * w // 8].max() for i in range(8) for j in range(8)]; G.setdefault('_'.join(k.split('_')[:2]) + ('_' + k.split('_')[2] if k.startswith(('big', 'air', 'p_')) else ''), []).append((k, m, sum(t < 1e-4 for t in tiles), bool(np.isnan(a).any())))
for g, q in G.items():
    mid = np.median([m for _, m, _, _ in q])
    for k, m, dark, nan in q:
        if nan or m < mid * .55 or m > mid * 2.2 or (dark > 8 and not k.startswith('air')): bad += 1; print('坏', k, f'平均 {m:.4f}，同类 {mid:.4f}，全黑的块 {dark}/64', '有空洞' if nan else '')
print('查了', sum(len(q) for q in G.values()), '张，坏的', bad)

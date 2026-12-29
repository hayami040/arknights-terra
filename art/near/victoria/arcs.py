"""手调线弧时用：报每条线离主塔塔尖、离各城最近的地方，还有弧顶在哪。用法 art/r.sh 本文件 [线名 side arch] …，不写回"""
import sys, json, numpy as np
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'common')); A = sys.argv[1:]; sys.argv = ['seat', 'victoria', '--w', '3200']; import seat
C = dict(seat.C); E = {'–'.join(e).replace('@', ''): e for e in C}
for i in range(0, len(A), 3): C[E[A[i]]] = [float(A[i + 1]), float(A[i + 2])]
t = seat.idx == 10; ys, xs = np.nonzero(t); j = ys.argmin(); print('主塔塔尖', xs[j], ys[j])
for n, e in E.items():
    p = seat.arc(e, seat.P, C[e]); s = np.linspace(0, 1, 400); q = np.stack([np.interp(s, seat.s1, p[:, 0]), np.interp(s, seat.s1, p[:, 1])], -1); h, w = seat.idx.shape; ok = (q[:, 0] > 0) & (q[:, 0] < w) & (q[:, 1] > 0) & (q[:, 1] < h); z = q[ok].astype(int); on = seat.idx[z[:, 1], z[:, 0]]; dt = np.hypot(q[:, 0] - xs[j], q[:, 1] - ys[j]); print(n, [round(float(v), 3) for v in C[e]], '弧顶', q[q[:, 1].argmin()].round().tolist(), '离塔尖', round(float(dt.min())), '压在城上的比例', {list(seat.CT)[k - 10]: round(float((on == k).mean()), 2) for k in set(on.tolist()) if 10 <= k < 20})
e = E['推进之王–白铁']; p = seat.arc(e, seat.P, C[e])
for n in seat.N:
    a, t, (x, y, sz) = seat.body(n, seat.P[n]); 
    if n not in e and np.hypot(x - 1500, y - 200) < 700: s = np.linspace(0, 1, 500); q = np.stack([np.interp(s, seat.s1, p[:, 0]), np.interp(s, seat.s1, p[:, 1])], -1); print('  白铁的线离', n, '头像中心', round(float(np.hypot(q[:, 0] - x, q[:, 1] - y).min())), '（头像半宽', round(sz / 2), '）；离名字框', round(float(np.hypot(np.maximum(np.maximum(t[0] - q[:, 0], q[:, 0] - t[2]), 0), np.maximum(np.maximum(t[1] - q[:, 1], q[:, 1] - t[3]), 0)).min())), '头像在', round(x), round(y))

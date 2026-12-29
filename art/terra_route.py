"""给每条关系线挑一道弧：绕开别人的头像、徽记和国名。结果写回 terra.json。用法：R terra_route.py 渲染.npz [--check 只检查]"""
import json, pathlib, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from terra_comp import view, arc, emblem
L = json.load(open(HERE / 'terra.json')); D = dict(np.load(sys.argv[1])); W = np.load(HERE.parent / 'out/terra_world.npz'); px = view(D, W)[0]; k = D['Depth'].shape[1] / 1600
at = {n: px([q['at']])[0] - np.array([0, q.get('up', 34) * k]) for n, q in L['people'].items()}; box = []
for n, q in L['nations'].items():
    x, y = px([q['at']])[0]; e = emblem(q.get('logo', n), q['h'] * k); eh, ew = e.shape; t = q['t'] * k; tw = len(n) * t * 1.04; box.append((x - ew / 2, y - eh / 2, x + ew / 2, y + eh / 2)); s = q['side']; bx = (x + ew / 2 + 5 * k, y - t / 2) if s == 'r' else (x - ew / 2 - 5 * k - tw, y - t / 2) if s == 'l' else (x - tw / 2, y + eh / 2 + 4 * k); box.append((*bx, bx[0] + tw, bx[1] + t))
def cost(t, lift, full=False):
    p = arc(at[t[0]], at[t[1]], lift, 90); hit = []; c = 0
    for n, q in at.items():
        if n in t[:2]: continue
        d = np.hypot(*(p - q).T).min() / k; nm = np.abs(p - (q + np.array([0, 40 * k]))) / k; g = ((nm[:, 0] < 6 + 6.5 * len(n)) & (nm[:, 1] < 8)).any()
        if d < 34: c += 60 + (34 - d) * 4; hit.append(n)
        elif d < 42: c += (42 - d) * 1.5
        if g: c += 14; hit.append(n + '的名字') if full else None
    m = p[6:-6]
    for x0, y0, x1, y1 in box: i = (m[:, 0] > x0) & (m[:, 0] < x1) & (m[:, 1] > y0) & (m[:, 1] < y1); c += i.sum() * 4.5
    ln = np.hypot(*(at[t[0]] - at[t[1]])) / k; c += 46 * abs(lift) ** 1.2 * max(1, ln / 330) ** 1.5 + (6 if lift < 0 else 0); return (c, hit) if full else c
bad = 0
for t in L['ties']:
    if '--check' not in sys.argv: t[2] = round(float(min(np.arange(-.46, .461, .01), key=lambda v: cost(t, v))), 2)
    c, h = cost(t, t[2], True); bad += bool([x for x in h if '名字' not in x]); print(t[0], t[1], t[2], round(c), h or '')
print('穿过别人头像的线', bad)
if '--check' not in sys.argv: json.dump(L, open(HERE / 'terra.json', 'w'), ensure_ascii=False, indent=1)

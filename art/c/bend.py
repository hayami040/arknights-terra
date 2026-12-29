"""让关系线绕开别人的头像、不贴着别的线走。只动线的弯度和拱高，不动人。用法：r.sh art/c/bend.py 渲染.npz [名单.json] [--write]
结果写进名单的 curve：{"甲–乙": [往旁边弯多少, 拱多高]}，没写的线照旧（不弯，拱高用 arch）。"""
import json, os, pathlib, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; VER = os.environ.get('TERRA', 'c'); sys.path[:0] = [str(HERE), str(ROOT / 'art')]
from terra_comp_c import plane, bow
z = np.load(sys.argv[1]); D = {k: z[k] for k in ('proj', 'origin', 'Depth')}; F = pathlib.Path(next((a for a in sys.argv[2:] if a.endswith('.json')), ROOT / f'art/{VER}/terra_{VER}.json')); L = json.load(open(F)); W = np.load(ROOT / f'out/terra_world_{VER}.npz'); H = W['H']; X0, Y0, res = (float(W[q]) for q in ('X0', 'Y0', 'res')); k = D['Depth'].shape[1] / 1600; pz = plane(D); P = L['people']; gz = lambda q: float(max(0, H[int((q[1] - Y0) / res), int((q[0] - X0) / res)])); A0 = L.get('arch', .17)
T = {n: (pz([q['at']], gz(q['at']) + 26)[0] / k, 17 * (np.hypot(*(pz([[q['at'][0] + 6, q['at'][1]]], 5)[0] - pz([[q['at'][0] - 6, q['at'][1]]], 5)[0])) / 12 / k) ** .78) for n, q in P.items()}
def arc(a, b, c, n=90): g, h = bow(np.array(P[a]['at'], float), np.array(P[b]['at'], float), np.linspace(0, 1, n), *c); s = np.linspace(0, 1, n); return pz(g, gz(P[a]['at']) * (1 - s) + gz(P[b]['at']) * s + 26 + h) / k
E_ = [tuple(t[:2]) for t in L['ties']]; C = {e: L.get('curve', {}).get('–'.join(e), [0, A0]) for e in E_}
def through(e, p): return [(n, round(float(np.hypot(*(p - c).T).min()), 1), round(float(r), 1)) for n, (c, r) in T.items() if n not in e and np.hypot(*(p - c).T).min() < r + 4]
def alike(e, p, S):
    """和别的线贴着走的长度（像素）：离得不到 9 像素，方向差不到 20 度"""
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); st = np.hypot(*np.diff(p, axis=0).T).mean(); out = {}
    for f, q in S.items():
        if f == e: continue
        u = np.gradient(q, axis=0); u /= np.linalg.norm(u, axis=1, keepdims=True); d = np.hypot(p[:, None, 0] - q[None, :, 0], p[:, None, 1] - q[None, :, 1]); j = d.argmin(1); m = (d.min(1) < 9) & (np.abs((t * u[j]).sum(1)) > .94)
        for n in set(e) & set(f): m &= np.hypot(*(p - T[n][0]).T) > 48
        if m.sum() * st > 14: out['–'.join(f)] = round(float(m.sum() * st))
    return out
def report(tag): S = {e: arc(*e, C[e]) for e in E_}; print(tag); [print('  ', '–'.join(e), '穿过', through(e, p), '贴着', alike(e, p, S)) for e, p in S.items() if through(e, p) or alike(e, p, S)]
report('现在：')
if '--write' in sys.argv:
    Bs = np.linspace(-.40, .40, 41); As = np.linspace(.06, .34, 29)
    moved = set()
    for round_ in range(3):
        for e in E_:
            S = {f: arc(*f, C[f]) for f in E_}
            if round_ and not through(e, S[e]) and not alike(e, S[e], S) and e not in moved: continue
            if not round_ and not through(e, S[e]) and not alike(e, S[e], S): continue
            moved.add(e); best = (1e9, C[e]); p0 = arc(*e, [0, A0])          # 和原来那道弧越像越好，保住“飞起来”的样子
            for b in Bs:
                for a in As:
                    p = arc(*e, [b, a]); c = sum((lambda q: max(0, r + 4 - q) * 14 + max(0, r + 9 - q) * 2)(np.hypot(*(p - o).T).min()) + max(0, 11 - np.hypot(*(p - o - [0, r * 1.155 + 9]).T).min()) * 2 for n, (o, r) in T.items() if n not in e) + sum(alike(e, p, S).values()) * 1.5 + np.hypot(*(p - p0).T).mean() * .7 + max(0, 118 - p[:, 1].min()) * 3
                    if c < best[0]: best = (c, [round(float(b), 3), round(float(a), 3)])
            C[e] = best[1]; print('  改', '–'.join(e), best)
    report('改完：'); L['curve'] = {'–'.join(e): c for e, c in C.items() if c != [0, A0]}; F.write_text(json.dumps(L, ensure_ascii=False, indent=1))

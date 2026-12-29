"""给新加的人在本国格子里找位置：不压头像、名字、国名，线不从别人头像底下过。用法：r.sh art/c/seat.py 渲染.npz 新人 连谁 [可以一起挪的人]"""
import json, os, pathlib, sys, numpy as np, cv2
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; VER = os.environ.get('TERRA', 'c'); sys.path[:0] = [str(HERE), str(ROOT / 'art')]
from terra_comp import view, hexes, emblem
if VER != 'c': sys.path.insert(0, str(ROOT / f'art/{VER}')); hexes = __import__(f'terra_comp_{VER}').hexes
from terra_comp_c import plane, bow
L = json.load(open(ROOT / f'art/{VER}/terra_{VER}.json')); D = {k: v for k, v in np.load(sys.argv[1]).items() if k in ('proj', 'origin', 'Depth', 'Position', 'Object Index')}; W = np.load(ROOT / f'out/terra_world_{VER}.npz'); H = W['H']; k = D['Depth'].shape[1] / 1600; px = view(D, W)[0]; pz = plane(D); X0, Y0, res = (float(W[q]) for q in ('X0', 'Y0', 'res')); gz = lambda q: float(max(0, H[int((q[1] - Y0) / res), int((q[0] - X0) / res)]))
P, N = L['people'], L['nations']; new, to = sys.argv[2:4]; also = sys.argv[4] if len(sys.argv) > 4 else None; own, _, centre = hexes(); nat = sys.argv[5]; cells = [centre(*c) for c, v in own.items() if v == N[nat]['id']]
if len(cells) < 14:                                                                  # 国土小的，周围没主的空地也能站，但不站水里
    at0 = np.array(N[nat]['at'], float); dW = W['d']; cells += [c for c in (centre(a_, b_) for a_ in range(-34, 36) for b_ in range(-22, 24) if (a_, b_) not in own) if np.hypot(*(c - at0)) < 62 and dW[int((c[1] - Y0) / res), int((c[0] - X0) / res)] > 3]
def body(n, at):
    sc = np.hypot(*(pz([[at[0] + 6, at[1]]], 5)[0] - pz([[at[0] - 6, at[1]]], 5)[0])) / 12 / k; s = 34 * sc ** .78; x, y = px([at], 26)[0] / k; h = s * 2 / 3 ** .5; tw = len(n) * 11 * sc ** .7; return np.array([[x - s / 2, y - h / 2, x + s / 2, y + h / 2], [x - tw / 2, y + h / 2 + 2, x + tw / 2, y + h / 2 + 2 + 11 * sc ** .7]])
def arc(a, b, c): a, b = np.array(a, float), np.array(b, float); s = np.linspace(0, 1, 60); g, h = bow(a, b, s, *c); return pz(g, gz(a) * (1 - s) + gz(b) * s + 26 + h) / k
R = json.load(open(ROOT / f'out/terra_{VER}_boxes.json')); lab = [np.array(b[2:]) / R['k'] for b in R['box'] if b[0] in ('国名', '船')]
def ov(a, b, m=0): w = min(a[2], b[2]) - max(a[0], b[0]) + m; h = min(a[3], b[3]) - max(a[1], b[1]) + m; return max(0, min(w, h)) if w > 0 and h > 0 else 0
ex, ey = N[nat].get('gat', N[nat]['at']); em = px([[ex, ey]])[0] / k
LAKE = [px([q], 0)[0] / k for q in (json.loads(os.environ['LAKEPTS']) if 'LAKEPTS' in os.environ else ((834, 318), (830, 332), (838, 344)))]          # 要露出来的水，默认是卡兹戴尔西边的弯月湖
def score(seat):
    Q = {n: q['at'] for n, q in P.items() if n != new}; Q.update(seat); B = {n: body(n, a) for n, a in Q.items()}; c = 0; mine = [n for n in seat]
    for n in mine:
        for m, b in B.items():
            if m != n: c += sum(ov(x, y, 4) for x in B[n] for y in b) * 6
        c += sum(ov(x, l, 5) for x in B[n] for l in lab) * 8; t = B[n][0]; c += max(0, 46 - np.hypot((t[0] + t[2]) / 2 - em[0], (t[1] + t[3]) / 2 - em[1])) * .8
    for a, b in [t[:2] for t in L['ties'] if set(t[:2]) != {new, to}] + [[new, to]]:
        p = arc(Q[a], Q[b], L.get('curve', {}).get(a + '–' + b, [0, L.get('arch', .17)])); hit = B if a in mine or b in mine else {m: B[m] for m in mine}
        for m, x in hit.items():
            if m not in (a, b): d = np.hypot(p[:, 0] - (x[0][0] + x[0][2]) / 2, p[:, 1] - (x[0][1] + x[0][3]) / 2).min(); c += max(0, 21 - d) * 3
    for n in mine:
        for q in LAKE: c += max(0, 30 - np.hypot(*((B[n][0][:2] + B[n][0][2:]) / 2 - q + [0, 6]))) * float(os.environ.get('LAKE', 0))
    if also: c += np.hypot(*(np.array(seat[also]) - P[also]['at'])) * .25
    return c + np.hypot(*(np.array(seat[new]) - P[to]['at'])) * .02
S = []
for c in cells:
    for a in ([q for q in [P[also]['at'], *cells] if np.hypot(*(np.array(q) - P[also]['at'])) < 45] if also else [None]):
        s = {new: list(map(float, c))}; s.update({also: list(map(float, a))} if also else {}); S.append((score(s), s))
for c, s in sorted(S, key=lambda t: t[0])[:9]: print(round(c, 1), {n: ([round(v, 1) for v in a], (px([a], 26)[0] / k).round().tolist()) for n, a in s.items()})

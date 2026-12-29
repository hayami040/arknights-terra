"""给头像、城名找位置，给线找弧：不互相压、不挡城的要紧处、线不从别人头像底下过、不出画，离自己的城近。
用法：go.sh <国> seat [--w 1600] [--n 4500] [--seed 1] [--tag 代号] [--dry 只算分不写]
结果写回 nation.json（用了 --tag 就写回 view_<代号>.json）的 people、curve、labels；写之前把旧的另存到 out/near/<国>/seat_前.json。fixed 里写的人不动。
people 里还没有坐标的人，从 home 旁边开始找。"""
import json, math, pathlib, sys, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import nation
L, opt, ARGS = nation.args(__doc__)
from overlay import view, plane, bow, away, heights
f = L['file']; rf = L['wdir'] / 'render.npz'
if not rf.exists(): nation.die(f'还没有渲染，先跑 go.sh {L["dir"]} render --w {L["w"]}')
Z = np.load(rf); D = {q: Z[q] for q in ('proj', 'origin', 'Depth', 'Position', 'Object Index')}; dc = Z['Diffuse Color']; red = (dc[..., 0] > .35) & (dc[..., 1] < .12); W = dict(np.load(opt('ground', str(L['ground'])))); W.setdefault('own', W.get('yan')); H = W['H']; res, X0, Y0 = (float(W[q]) for q in ('res', 'X0', 'Y0')); h, w = D['Depth'].shape; k = w / 1600; S, V = L['S'], L['V']; pz = plane(D); UP = L.get('up', 7) * S
g_ = lambda a, q: a[min(max(int((q[1] - Y0) / res), 0), H.shape[0] - 1), min(max(int((q[0] - X0) / res), 0), H.shape[1] - 1)]; gz = heights(W, L); CT = L['cities']; LN = [n for n, q in CT.items() if q.get('label') is not False]
idx = np.round(D['Object Index']).astype(int); town = np.zeros((h, w), np.float32); cen = {}; yy, xx = np.mgrid[0:h, 0:w]
for i, (n, q) in enumerate(CT.items()):
    m = idx == 10 + i; ys, xs = np.nonzero(m)
    if len(xs) < 60 * k * k: LN = [z for z in LN if z != n]; print('画面里看不见这座城，不排它的名字：', q['name']); continue
    cen[n] = (np.median(xs), np.median(ys), np.ptp(np.percentile(xs, [2, 98])), np.percentile(ys, 98)); cx, cy = pz([q['at']], gz(q['at']) + q['r'] * .25)[0]; core = np.exp(-(((xx - cx) / (.55 * cen[n][2])) ** 2 + ((yy - cy) / (.42 * cen[n][2])) ** 2)); town = np.maximum(town, m * (.35 + 1.3 * core))
town = np.maximum(town, cv2.dilate((red & (idx >= 10)).astype(np.float32), np.ones((9, 9))) * 4); s_ = 8; T = cv2.resize(town, (w // s_, h // s_), interpolation=cv2.INTER_AREA); I = np.pad(T, ((1, 0), (1, 0))).cumsum(0).cumsum(1); Tl = cv2.GaussianBlur(town, (0, 0), 4 * k)
def cover(b): a = [int(np.clip(v / s_, 0, m)) for v, m in zip(b, (w // s_, h // s_, w // s_, h // s_))]; return float(I[a[3], a[2]] - I[a[1], a[2]] - I[a[3], a[0]] + I[a[1], a[0]]) * s_ * s_ / (62 * 72 * k * k)
home = {}
for n, q in L['home'].items():
    if isinstance(q, str) and q in CT: home[n] = (np.array(CT[q]['at'], float), CT[q]['r'])
    elif isinstance(q, str) and q in L['hamlets']: home[n] = (np.array(L['hamlets'][q]['at'], float), L['hamlets'][q]['r'])
    elif isinstance(q, str) and q in L['marks']: home[n] = (np.array(L['marks'][q], float), 5 * S)
    elif isinstance(q, str): nation.die(f'home 里 {n} 写的 {q} 不是城、小地方，也不是 marks 里的点')
    else: home[n] = (np.array(q, float), 5 * S)
P = {}
for i, n in enumerate(L['home']):          # 没有坐标的人先在家旁边绕一圈站好
    o, r = home[n]; a = 2.4 * i + .6; q = L['people'].get(n); P[n] = np.array(q if q else (o + (r + 6 * S) * np.array([math.cos(a), math.sin(a)])).tolist(), float)
miss = [n for n in L['people'] if n not in home]
if miss: nation.die(f'这些人没写 home：{miss}')
need = {x for t in L['ties'] + L['out'] for x in t[:2]} - set(P) - {t[1] for t in L['out']}
if need: nation.die(f'线上有人不在 home 名单里：{need}')
N = list(P); size = lambda q: float(np.hypot(*(pz([[q[0] + 6 * S, q[1]]], 5 * V)[0] - pz([[q[0] - 6 * S, q[1]]], 5 * V)[0])) / 12); base = float(np.median([size(q) for q in P.values()])); pw = L.get('persp', .6)
E_ = [tuple(t[:2]) for t in L['ties']] + [(a, '@' + b) for a, b, *_ in L['out']]; OUT = {'@' + b: np.array(xy, float) for _, b, _, xy in L['out']}; WT = {**{tuple(t[:2]): t[2] for t in L['ties']}, **{(a, '@' + b): s for a, b, s, _ in L['out']}}; C = {e: list(L.get('curve', {}).get('–'.join(e).replace('@', ''), [0, .2])) for e in E_}; LB = {n: list(L.get('labels', {}).get(n, [0, 0])) for n in LN}; TT = [-9e5, -9e5, -8e5, -8e5]
if L['title']:
    (tx, ty), ts = L['title']['at'], L['title']['size']; sv = L['home_dir'] / L['title']['svg']; asp = 1.
    if sv.exists(): import re; vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', sv.read_text()).group(1).replace(',', ' ').split()]; asp = vb[2] / vb[3]
    TT = [tx * w, ty * h, tx * w + ts * h * asp, ty * h + ts * h]
KEEP = [L['marks'][q] if isinstance(q, str) else q for q in L.get('keep', [])]; fp = L['foot']; BOX = L.get('seat_box') or [fp[0], fp[1], fp[2], fp[3]]; OKAY = L.get('outside_ok', []); OUTC = L.get('outside_cost', 1.6)
def body(n, q): x, y = pz([q], gz(q) + UP)[0]; s = L.get('head', 62) * (size(q) / base) ** pw * k; th = s * 1.155; tw = (len(n) * 13 + 2) * k; return [x - s / 2, y - th / 2, x + s / 2, y + th / 2], [x - tw / 2, y + th / 2 + 1, x + tw / 2, y + th / 2 + 18 * k], (x, y, s)
def label(n, o): x, y, wd, bot = cen[n]; t = (len(CT[n]['name']) * 19 + 2) * k; X, Y = x + o[0] * wd, bot + 10 * k + o[1] * 60 * k; return [X - t / 2, Y - 9 * k, X + t / 2, Y + 9 * k]
ov = lambda a, b, m=0: max(0, min(a[2], b[2]) - max(a[0], b[0]) + m) * max(0, min(a[3], b[3]) - max(a[1], b[1]) + m) / (900 * k * k)
s1 = np.linspace(0, 1, 44)
def arc(e, Q, c): a = Q[e[0]]; b = Q[e[1]] if e[1] in Q else away(a, OUT[e[1]], L.get('out_len', 62) * S); g, hb = bow(a, b, s1, *c); return pz(g, gz(a) * (1 - s1) + ((3 * V if L['has_sea'] else gz(a)) if e[1] in OUT else gz(b)) * s1 + UP + hb)
def cost(Q, C, LB, detail=False):
    B = {n: body(n, q) for n, q in Q.items()}; G = {n: label(n, o) for n, o in LB.items()}; c = {k_: 0. for k_ in ('叠', '出画', '挡城', '离家', '不在本国', '城名', '线过人', '线过字', '线过城', '线交叉', '线弯', '线长')}
    for i, n in enumerate(N):
        a, t, (x, y, s) = B[n]
        for m in N[i + 1:]: b, u, _ = B[m]; c['叠'] += 3 * (ov(a, b, 10 * k) + ov(a, u, 4 * k) + ov(t, b, 4 * k) + ov(t, u, 4 * k))
        for r in (a, t): c['出画'] += 4 * sum(max(0, v) for v in (24 * k - r[0], 24 * k - r[1], r[2] - w + 24 * k, r[3] - h + 20 * k)) / (20 * k); c['叠'] += 4 * ov(r, TT, 14 * k); c['城名'] += 5 * sum(ov(r, z, 5 * k) for z in G.values())
        c['挡城'] += 5.0 * cover(a) + 2 * cover(t); o, r = home[n]; dd = np.hypot(*(Q[n] - o)) / S; r = r / S; c['离家'] += .10 * max(0, dd - r - 2) + .012 * max(0, dd - r - 12) ** 2; own = float(g_(W['own'], Q[n])); x_, y_ = Q[n]; c['不在本国'] += OUTC * (own < .5) * (.25 if any(b[0] < x_ < b[2] and b[1] < y_ < b[3] for b in OKAY) else 1) + (3 * (float(g_(W['d'], Q[n])) < 1 * S) if L['has_sea'] else 0)
    for n, z in G.items(): c['城名'] += 2.2 * cover(z) + 3 * ov(z, TT, 10 * k) + 1.2 * np.hypot(*LB[n]) + 4 * (z[0] < 10 or z[2] > w - 10) + 3 * sum(ov(z, y, 6 * k) for m, y in G.items() if m != n)
    c['线太短'] = sum(5 * max(0, 1 - np.hypot(B[e[0]][2][0] - B[e[1]][2][0], B[e[0]][2][1] - B[e[1]][2][1]) / (128 * k)) for e in E_ if e[1] in B); c['挡要点'] = 0.
    for q in KEEP: zx, zy = pz([q], gz(q))[0]; c['挡要点'] += sum(4 * max(0, 1 - np.hypot((x - zx) / (60 * k), (y + 6 * k - zy) / (62 * k))) for x, y, _ in (b[2] for b in B.values())) + sum(3 * ov(z, [zx - 40 * k, zy - 14 * k, zx + 40 * k, zy + 14 * k]) for z in G.values())
    SS = {e: arc(e, Q, C[e]) for e in E_}
    for e, p in SS.items():
        inn = (p[:, 0] > 0) & (p[:, 0] < w) & (p[:, 1] > 0) & (p[:, 1] < h); wt = 1 if WT.get(e, 1) == 1 else .8
        for n in N:
            if n not in e: x, y, s = B[n][2]; dm = np.hypot(p[:, 0] - x, p[:, 1] - y - 6 * k).min(); c['线过人'] += 6 * max(0, 1 - (dm - s * .62) / (16 * k)) ** 2 if dm > s * .62 else 9; t = B[n][1]; c['线过字'] += .8 * ((p[:, 0] > t[0] - 3) & (p[:, 0] < t[2] + 3) & (p[:, 1] > t[1] - 2) & (p[:, 1] < t[3] + 2)).sum()
            else: t = B[n][1]; c['线过字'] += .5 * ((p[:, 0] > t[0]) & (p[:, 0] < t[2]) & (p[:, 1] > t[1] + 3) & (p[:, 1] < t[3])).sum()
        for z in G.values(): c['线过字'] += .9 * ((p[:, 0] > z[0] - 5) & (p[:, 0] < z[2] + 5) & (p[:, 1] > z[1] - 4) & (p[:, 1] < z[3] + 4)).sum()
        c['线过字'] += .6 * ((p[:, 0] > TT[0]) & (p[:, 0] < TT[2]) & (p[:, 1] > TT[1]) & (p[:, 1] < TT[3])).sum(); q = p[inn].astype(int); c['线过城'] += wt * .045 * float(Tl[q[:, 1], q[:, 0]].sum()); c['线长'] += .9 * np.hypot(*np.diff(p[inn], axis=0).T).sum() / w if inn.sum() > 1 else 0; c['线弯'] += 26 * C[e][0] ** 2 + 34 * (C[e][1] - .2) ** 2; c['出画'] += .4 * (p[inn, 1] < 26 * k).sum() + (0 if e[1] in OUT else .4 * (~inn).sum())
    ks = list(SS)
    for i, e in enumerate(ks):
        for g in ks[i + 1:]:
            p, q = SS[e], SS[g]; d1, d2 = np.diff(p, axis=0), np.diff(q, axis=0); r = q[None, :-1] - p[:-1, None]; cr = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]; den = cr(d1[:, None], d2[None]); den = np.where(np.abs(den) < 1e-6, 1e-6, den); t = cr(r, d2[None]) / den; u = cr(r, d1[:, None]) / den; x = int(((t > 0) & (t < 1) & (u > 0) & (u < 1)).sum()); share = bool(set(e) & set(g)); c['线交叉'] += (1.3 if not share else 1.0) * x
            if share: v = lambda p, n, e_: (p[7] - p[0] if e_[0] == n else p[-8] - p[-1]); n = (set(e) & set(g)).pop(); a, b = v(p, n, e), v(q, n, g); c['线交叉'] += 2.0 * max(0, (a @ b) / (np.hypot(*a) * np.hypot(*b) + 1e-6) - .93) / .07
    return c if detail else sum(c.values())
if __name__ == '__main__':
    rng = np.random.default_rng(int(opt('seed', '1'))); n = int(opt('n', '4500')); fix = set(L.get('fixed', [])); now = cost(P, C, LB); best = (now, P, C, LB); print('开始', round(now, 2)); los = [m for m in N if m not in fix]
    for i in range(n):
        te = 1.2 * (1 - i / n) ** 2 + .01; Q, C2, L2 = dict(P), {e: list(v) for e, v in C.items()}, {a: list(v) for a, v in LB.items()}; r = rng.random()
        if r < .5: m = N[rng.integers(len(N))]; m not in fix and Q.update({m: Q[m] + rng.normal(size=2) * (rng.choice([2, 6, 16])) * S})
        elif r < .58 and len(N) > 1: a, b = rng.choice(len(N), 2, False); a, b = N[a], N[b]; (a in fix or b in fix) or Q.update({a: P[b], b: P[a]})
        elif r < .85 and E_: e = E_[rng.integers(len(E_))]; C2[e] = [float(np.clip(C2[e][0] + rng.normal() * .06, -.35, .35)), float(np.clip(C2[e][1] + rng.normal() * .05, .06, .42))]
        elif LB: a = list(LB)[rng.integers(len(LB))]; L2[a] = [float(np.clip(L2[a][0] + rng.normal() * .2, -.95, .95)), float(np.clip(L2[a][1] + rng.normal() * .3, -4, .8))]
        if any(not (BOX[0] < q[0] < BOX[2] and BOX[1] < q[1] < BOX[3]) for m, q in Q.items() if m not in fix): continue
        v = cost(Q, C2, L2)
        if v < now or rng.random() < np.exp((now - v) / te):
            P, C, LB, now = Q, C2, L2, v
            if v < best[0]: best = (v, P, C, LB)
    now, P, C, LB = best; print('最好', round(now, 2), {a: round(float(b), 2) for a, b in cost(P, C, LB, True).items()})
    if '--dry' not in ARGS:
        J = json.load(open(f)); (L['out_dir'] / 'seat_前.json').write_text(json.dumps({a: J.get(a) for a in ('people', 'curve', 'labels')}, ensure_ascii=False, indent=1)); J['people'] = {a: [round(float(z), 1 if S > .8 else 2) for z in q] for a, q in P.items()}; J['curve'] = {'–'.join(e).replace('@', ''): [round(z, 3) for z in v] for e, v in C.items()}; J['labels'] = {**J.get('labels', {}), **{a: [round(z, 3) for z in v] for a, v in LB.items()}}; f.write_text(json.dumps(J, ensure_ascii=False, indent=1)); print('写回', f.relative_to(nation.ROOT))

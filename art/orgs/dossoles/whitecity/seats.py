"""13 个人站哪、牌往哪边伸、路线怎么走。路线是城里真的一条弧：两头各在自己的落点，往旁边弯一点、抬高一点，再投到画面上。
查四样：线不从别人的牌底下过，不和别的线叠成一条，被楼挡住的不多，牌不出画、不互相压。
用法：art/r.sh art/orgs/dossoles/whitecity/seats.py <wide|tall> <npz> [秒数] [种子]     结果写进 seats.json"""
import sys, json, time, pathlib, numpy as np
HERE = pathlib.Path(__file__).parent; ROOT = HERE.parents[3]; T = .26
DATA = json.load(open(ROOT / 'site/data/orgs/dossoles.json')); PEOPLE = [p['name'] for p in DATA['people']]; TIES = [(t['a'], t['b'], t['strength']) for t in DATA['ties']]
# 落点：城里的坐标。z 写 None 就量那一处最高的面，写数就是离地多高
FEET = {'迪亚兹': (-.905, .478, None), '特克诺': (-.808, .548, None), '雷内尔': (-.548, .558, .050), '马特奥': (-.440, .520, .006), '坎黛拉': (.775, .365, None), '龙舌兰': (.690, -.165, 0),
        '潘乔': (.128, -.356, None), '羽毛笔': (.212, -.430, None), '塔吉克': (-.262, -.401, None), '何塞': 'jose', 'U-Official': (-.800, -.506, None), '跃跃': (-.640, -.400, 0), '红毛': (-.775, -.392, 0)}
TALL_FEET = {'雷内尔': (-.500, .561, .050), '马特奥': (-.392, .512, .006), '潘乔': (.080, -.314, None)}          # 竖窗从西边看：前两处原来被社区的楼挡着；潘乔往船头挪，和羽毛笔分开
R = {'坎黛拉': 44, '龙舌兰': 40}; TAG = 34
WIDE = lambda n: 100 if n == 'U-Official' else 24 + 16 * len(n)
DIRS = [(0, -24), (-26, -26), (26, -26), (-52, -26), (52, -26), (-78, -14), (78, -14), (0, -52), (-40, -52), (40, -52), (-74, -48), (74, -48), (-96, 14), (96, 14), (0, -84), (-52, -84), (52, -84)]
def project(P, M, W, H):
    q = np.concatenate([P, np.ones(P.shape[:-1] + (1,))], -1) @ M.T; return np.stack([(q[..., 0] / q[..., 3] + 1) / 2 * W, (1 - q[..., 1] / q[..., 3]) / 2 * H], -1)
def load(f):
    D = np.load(f); d = {k: D[k] for k in ('pos', 'idx', 'proj', 'eye', 'jose', 'size')}; d['far'] = np.linalg.norm(d['pos'] - d['eye'], axis=-1); return d
def feet(D):
    out = {}
    for n, v in {**FEET, **(TALL_FEET if D['size'][0] < D['size'][1] else {})}.items():
        x, y, z = (*D['jose'], None) if v == 'jose' else v
        if z is None: near = np.hypot(D['pos'][..., 0] - x, D['pos'][..., 1] - y) < .013; z = float(np.percentile(D['pos'][..., 2][near], 97)) - T if near.sum() > 3 else .05
        out[n] = [float(x), float(y), T + z + .004]
    return out
def unit(n, f, d, grow=0):
    """一枚牌占的地方：名牌一块、头像一块，[左上右下]。选中的多出“档案 ›”，grow 是往右（1）还是往左（-1）加宽"""
    r = R.get(n, 36); w = WIDE(n); cx, b = f[0] + d[0], f[1] + d[1]; l, rr = cx - w / 2, cx + w / 2
    if grow: l, rr = (l - 62, rr) if grow < 0 else (l, rr + 62)
    return np.array([[l, b - TAG, rr, b], [cx - r * .87, b - TAG - r * 1.76, cx + r * .87, b - TAG]])
def curve(a, b, bend, lift, n=56):
    a, b = np.array(a), np.array(b); d = b - a; side = np.array([-d[1], d[0], 0]); q = (a + b) / 2 + side * bend + np.array([0, 0, lift * 2]); q[2] = max(q[2], T + .02 + lift); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * q + t * t * b
def roofs(f):
    """俯视高度图：x、y 处最高有多高"""
    D = np.load(f); P = D['pos']; h, w = P.shape[:2]; x0, y0, x1, y1 = P[0, 0, 0], P[0, 0, 1], P[-1, -1, 0], P[-1, -1, 1]; Z = P[..., 2]
    return lambda x, y: Z[np.clip(((y - y0) / (y1 - y0) * (h - 1)).round().astype(int), 0, h - 1), np.clip(((x - x0) / (x1 - x0) * (w - 1)).round().astype(int), 0, w - 1)] * ((np.abs(x) < .98) & (np.abs(y) < .75)) + T * ((np.abs(x) >= .98) | (np.abs(y) >= .75))
def spread(q, M, W, H):
    """地上一行字的四个角（城里的坐标）：顺着 dir 写，往下的方向挑画面上正好竖直的那个"""
    a = np.array([*q['at'], T + q.get('z', 0)], float); e = np.array([*q.get('dir', [1, 0]), 0], float); n = np.array([-e[1], e[0], 0]); long = q['long']; tall = long * q['h'] / q['w']; mid = a + e * long / 2; turn = np.linspace(-.6, .6, 241)[:, None]; d = (np.sin(turn) * e - np.cos(turn) * n) * tall; p = project(mid + d, M, W, H) - project(mid, M, W, H); down = d[np.abs(p[:, 0]).argmin()]
    return np.array([a, a + e * long, a + e * long + down, a + down])
WORDS = [((60, 262), (262, 322)), ((1280, 565), (1390, 620)), ((680, 745), (905, 812)), ((120, 710), (285, 760))]          # 地上几处字，路线尽量不从上面过
# 每种窗口里不能压的：标题、退回按钮、船头的金像；牌离画边至少多远（左、上、右、下）
KEEP = {'wide': [[36, 24, 286, 96], [36, 820, 190, 880], [698, 572, 750, 640]], 'tall': [[16, 12, 236, 82], [16, 1126, 300, 1172]]}
EDGE = {'wide': (20, 28, 20, 86), 'tall': (12, 14, 12, 60)}
BENDS = [0, .06, -.06, .12, -.12, .19, -.19, .27, -.27, .36, -.36, .47, -.47, .6, -.6]; LIFTS = [.02, .06, .10, .15, .22, .32]
def main():
    shot, f = sys.argv[1:3]; secs = float(sys.argv[3]) if len(sys.argv) > 3 else 20; rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    D = load(f); high = roofs(sys.argv[6] if len(sys.argv) > 6 else f.rsplit('/', 1)[0] + '/top.npz'); W, H = (int(v) for v in D['size']); F3 = feet(D); F2 = {n: project(np.array(p), D['proj'], W, H) for n, p in F3.items()}; k = D['idx'].shape[1] / W; N = len(PEOPLE); at = {n: i for i, n in enumerate(PEOPLE)}
    if shot == 'tall': DIRS.extend([(0, -120), (-40, -120), (40, -120), (-72, -128), (72, -128), (0, -160), (64, -168), (-64, -168), (104, -92), (-104, -92), (110, -30), (-110, -30)]); BENDS.extend([.09, -.09, .15, -.15, .23, -.23, .32, -.32, .42, -.42]); LIFTS.extend([.27])          # 竖窗里街头艺术社区四个人挤在一处，牌要能伸得更远
    words = WORDS if shot == 'wide' else [(p.min(0), p.max(0)) for p in (project(spread(q, D['proj'], W, H), D['proj'], W, H) for q in json.load(open(HERE / 'labels.json'))[shot])]; el, et, er, eb = EDGE[shot]
    cands = [(b, l) for b in BENDS for l in LIFTS]; K = len(cands); lines = np.zeros((len(TIES), K, 56, 2)); own = np.zeros((len(TIES), K)); hid = np.zeros((len(TIES), K))
    for i, (a, b, s) in enumerate(TIES):
        for j, (bend, lift) in enumerate(cands):
            P = curve(F3[a], F3[b], bend, lift); q = project(P, D['proj'], W, H); lines[i, j] = q; x = np.clip((q * k).astype(int), 0, [D['idx'].shape[1] - 1, D['idx'].shape[0] - 1]); vis = np.linalg.norm(P - D['eye'], axis=-1) < D['far'][x[:, 1], x[:, 0]] + .035
            hid[i, j] = 1 - vis.mean(); L = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); off = ((q < 8) | (q > [W - 8, H - 8])).any(1).mean(); steep = lift * 2 / np.linalg.norm(P[0, :2] - P[-1, :2]); over_words = sum(((q > np.array(b[0]) - 4) & (q < np.array(b[1]) + 4)).all(1).mean() for b in words); own[i, j] = abs(bend) * .8 + lift * .6 + max(0, steep - .32) * 2.4 + over_words * 9 + max(0, hid[i, j] - .06) * 5 + off * 5 + (P[1:-1, 2] < T + .006).mean() * 2; g = P[(np.linalg.norm(P - P[0], axis=1) > .035) & (np.linalg.norm(P - P[-1], axis=1) > .035)]; own[i, j] += 14 * (high(g[:, 0], g[:, 1]) + .010 > g[:, 2]).mean()          # 不从楼里穿过去
    boxes = np.array([[np.concatenate([unit(n, F2[n], d, g) for g in (0, 1, -1)]) for d in DIRS] for n in PEOPLE])          # 人、方向、（平时、往右、往左）各两块、4
    # 线压到牌：对别人的牌整条都算；对自己两头的牌，只算离落点 30 以外的那段
    hit = np.zeros((len(TIES), K, N, len(DIRS), 3), np.float32)
    for i, (a, b, s) in enumerate(TIES):
        for n in range(N):
            q = lines[i][:, :, None, None]; bx = boxes[n][None, None]; pad = 7 if PEOPLE[n] not in (a, b) else 2
            ins = (q[..., 0] > bx[..., 0] - pad) & (q[..., 0] < bx[..., 2] + pad) & (q[..., 1] > bx[..., 1] - pad) & (q[..., 1] < bx[..., 3] + pad)
            if PEOPLE[n] in (a, b): ins &= (np.linalg.norm(lines[i] - F2[PEOPLE[n]], axis=-1) > 16)[:, :, None, None]
            c = ins.sum(1); hit[i, :, n] = c.reshape(K, len(DIRS), 3, 2).sum(-1)
            if PEOPLE[n] not in (a, b): e = np.linalg.norm(lines[i] - F2[PEOPLE[n]], axis=-1) < 24; hit[i, :, n] += e.sum(1)[:, None, None]          # 也不从别人的落点上过
    # 牌和牌、牌和画边、牌和标题、退回按钮、船头的金像、地上的字
    keep = np.array(KEEP[shot] + [[*a, *b] for a, b in words]); lone = np.zeros((N, len(DIRS)))
    big = np.zeros((N, len(DIRS), 2))
    for n in range(N):
        for d in range(len(DIRS)):
            def bad(b): al = [b[:, 0].min(), b[:, 1].min(), b[:, 2].max(), b[:, 3].max()]; return 20 * ((al[0] < el) + (al[1] < et) + (al[2] > W - er) + (al[3] > H - eb)) + 20 * sum(((b[:, 0] < q[2]) & (b[:, 2] > q[0]) & (b[:, 1] < q[3]) & (b[:, 3] > q[1])).any() for q in keep)
            b = boxes[n, d, :2]; lone[n, d] = bad(b) + np.hypot(*np.subtract(DIRS[d], (0, -24))) * .006 + 14 * sum(((b[:, 0] - 13 < F2[m][0]) & (b[:, 2] + 13 > F2[m][0]) & (b[:, 1] - 9 < F2[m][1]) & (b[:, 3] + 9 > F2[m][1])).any() for m in PEOPLE if m != PEOPLE[n])          # 牌不出画、不压标题和地上的字、不盖住别人的落点
            big[n, d] = [bad(boxes[n, d, 2:4]), bad(boxes[n, d, 4:6])]
    over = np.zeros((N, len(DIRS), N, len(DIRS)))
    A, B = boxes[:, :, :2], boxes[:, :, :2]
    for i in range(2):
        for j in range(2):
            a, b = A[:, :, i][:, :, None, None], B[:, :, j][None, None]; ox = np.minimum(a[..., 2], b[..., 2]) - np.maximum(a[..., 0], b[..., 0]) + 8; oy = np.minimum(a[..., 3], b[..., 3]) - np.maximum(a[..., 1], b[..., 1]) + 6; over += np.clip(ox, 0, None) * np.clip(oy, 0, None) / 300 + ((ox > 0) & (oy > 0)) * 6
    # 尖角（牌到落点那一根）不从别人的牌、别人的尖角上过，过了就分不清是谁的
    if shot == 'tall':
        G = np.array([[F2[n] + np.array(d) * np.linspace(.12, .96, 14)[:, None] for d in DIRS] for n in PEOPLE])
        for n in range(N):
            for a, b in words: lone[n] += 12 * ((G[n] > np.array(a) - 3) & (G[n] < np.array(b) + 3)).all(-1).any(-1)
            for m in range(N):
                if m == n: continue
                q = G[n][:, None, :, None]; b = boxes[m][None, :, None, :2]; inn = ((q[..., 0] > b[..., 0] - 5) & (q[..., 0] < b[..., 2] + 5) & (q[..., 1] > b[..., 1] - 4) & (q[..., 1] < b[..., 3] + 4)).any(-1).mean(-1); pen = inn * 40 + (inn > 0) * 16
                near = np.linalg.norm(G[n][:, None, :, None] - G[m][None, :, None, :], axis=-1).min((-1, -2)) < 7; over[n, :, m, :] += pen + near * 14; over[m, :, n, :] += pen.T
    wide = np.zeros((2,) + over.shape)                                                 # 选中的那枚加宽以后，也不压别人的牌
    for i in range(4):
        for j in range(2):
            a, b = boxes[:, :, 2 + i][:, :, None, None], boxes[:, :, j][None, None]; ox = np.minimum(a[..., 2], b[..., 2]) - np.maximum(a[..., 0], b[..., 0]) + 5; oy = np.minimum(a[..., 3], b[..., 3]) - np.maximum(a[..., 1], b[..., 1]) + 3; wide[i // 2] += np.clip(ox, 0, None) * np.clip(oy, 0, None) / 200 + ((ox > 0) & (oy > 0)) * 6
    mine = {n: [i for i, t in enumerate(TIES) if n in t[:2]] for n in PEOPLE}
    twist = {}                                                                # 同一个人的两条线叠不叠：先全算好，查表
    for n in PEOPLE:
        hub = F2[n]
        for i in mine[n]:
            a = lines[i][:, ::3].astype(np.float32); fa = np.linalg.norm(a - hub, axis=-1) > 80
            for q in mine[n]:
                if q == i: continue
                b = lines[q][:, ::2].astype(np.float32); out = np.zeros((K, K), np.float32)
                for c in range(K): g = ((a[c][None, :, None] - b[:, None]) ** 2).sum(-1).min(-1); e = ((g < 361) & fa[c]).mean(1); out[c] = e * 26 + (e > .10) * 7
                twist[n, i, q] = out
    nn = np.arange(N); eye = 1 - np.eye(N)
    def solve(dirs, full=False):
        """牌定了以后，每个人点开时线怎么走"""
        ds = np.array(dirs); cost = lone[nn, ds].sum() + (over[nn[:, None], ds[:, None], nn[None], ds[None]] * eye).sum() / 2; pick = {}; notes = []; two = big[nn, ds].T + (wide[:, nn[:, None], ds[:, None], nn[None], ds[None]] * eye).sum(-1); right = np.array([DIRS[d][0] >= 0 for d in dirs]); two = two + np.where([right, ~right], 0, .4); side = two.argmin(0) + 1; cost += two.min(0).sum()
        press = hit[:, :, nn, ds, 0]; mineP = hit[:, :, nn, ds]                # 线、弧、人（、三种宽窄）
        total = press.sum(-1)
        for n in range(N):
            name = PEOPLE[n]; ids = mine[name]; base = {i: own[i] + 9 * (total[i] - press[i, :, n] + mineP[i, :, n, side[n]]) for i in ids}; got = {}
            for i in sorted(ids, key=lambda i: -base[i].min() - (TIES[i][2] == 1)):
                c = base[i] + sum(twist[name, i, q][:, j] for q, j in got.items()); j = int(c.argmin()); got[i] = j; cost += c[j]
            if full:                                                             # 定完再轮流回头调：先定的那条不该一直占着好位置
                pair = {(i, q): twist[name, i, q] + twist[name, q, i].T for i in ids for q in ids if i != q}
                for _ in range(6):
                    for i in ids: got[i] = int((base[i] + sum(pair[i, q][:, j] for q, j in got.items() if q != i)).argmin())
            for i in ids if full else []:
                j = got[i]; h = [PEOPLE[m] for m in range(N) if hit[i, j, m, dirs[m], side[n] if m == n else 0] > 0]; hub = F2[name]; tw = max([((np.linalg.norm(lines[i, j][:, None] - lines[q, z][None], axis=-1).min(-1) < 16) & (np.linalg.norm(lines[i, j] - hub, axis=-1) > 80)).mean() for q, z in got.items() if q != i] or [0]); notes.append((name, TIES[i][1] if TIES[i][0] == name else TIES[i][0], cands[j], h, round(float(tw), 2), round(float(hid[i, j]), 2)))
            pick[name] = got
        return (cost, pick, notes, [int(v) for v in side]) if full else cost
    count = 0; seen = json.load(open(sys.argv[7]))[shot]['lean'] if len(sys.argv) > 7 else None          # 从一份排过的站位接着改
    best = None; end = time.time() + secs
    while time.time() < end:
        dirs = [DIRS.index(tuple(seen[n])) for n in PEOPLE] if seen and count == 0 else [int(np.argmin(lone[n] + rng.random(len(DIRS)) * 6)) for n in range(N)]; now = solve(dirs); heat = 3.; tries = 0
        while tries < 260 and time.time() < end:
            q = list(dirs); q[rng.integers(N)] = int(rng.integers(len(DIRS))); c = solve(q); tries += 1; count += 1
            if c < now or rng.random() < np.exp((now - c) / heat): dirs, now = q, c; tries = 0 if c < now else tries
            heat = max(.05, heat * .985)
            if best is None or now < best[0]: best = (now, list(dirs))
    cost, pick, notes, side = solve(best[1], True); print(shot, '总分', round(float(cost), 2)); print('  试了', count, '种'); d = best[1]
    for n in range(N):
        for m in range(N):
            if m != n and wide[side[n] - 1, n, d[n], m, d[m]] > 0: print('  还不行 牌', PEOPLE[n], '加宽后压到', PEOPLE[m])
        if lone[n, d[n]] > 10 or big[n, d[n], side[n] - 1] > 10: print('  还不行 牌', PEOPLE[n], '出画或压字')
    for q in notes:
        if q[3] or q[4] > .12 or q[5] > .12: print('  还不行', q)
    out = json.load(open(HERE / 'seats.json')) if (HERE / 'seats.json').exists() else {}
    out[shot] = dict(cost=float(cost), feet=F3, lean={n: DIRS[best[1][i]] for i, n in enumerate(PEOPLE)}, grow={n: 1 if side[i] == 1 else -1 for i, n in enumerate(PEOPLE)}, roads={n: {(TIES[i][1] if TIES[i][0] == n else TIES[i][0]): dict(bend=cands[j][0] * (1 if TIES[i][0] == n else -1), lift=cands[j][1], strength=TIES[i][2]) for i, j in g.items()} for n, g in pick.items()})
    name = sys.argv[5] if len(sys.argv) > 5 else str(HERE / 'seats.json'); json.dump(out, open(name, 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__': main()

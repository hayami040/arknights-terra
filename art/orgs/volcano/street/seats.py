"""18 块路牌立在哪、灯串怎么挂。画面按 views.py 里的设计稿像素算；每块牌给一个大概的地方和脚下踩着什么，这里在附近挪，挑灯串不从别人牌子底下过的。
灯串两头挂在六边形边上，中间往下坠（只坠不往上拱）。用法：art/r.sh art/orgs/volcano/street/seats.py [wide|tall] [秒数]      写 seats.json、ropes.json（竖窗是 seats_tall.json、ropes_tall.json）"""
import json, math, sys, time, pathlib, numpy as np
from multiprocessing import get_context
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; D = json.load(open(ROOT / 'site/data/orgs/volcano.json')); MODE = next((a for a in sys.argv[1:] if a in ('wide', 'tall')), 'wide'); TALL = MODE == 'tall'; NAME = '_tall' if TALL else ''
P = {q['name']: q for q in D['people']}; TIES = [(t['a'], t['b'], t['strength']) for t in D['ties']]; H = 40
# 名字: (x, y, 六边形半宽, 离镜头多远, 脚下多高, 左右能挪多少, 上下能挪多少)
AT = {'查克': (299, 340, 34, 50, 5.85, .5, 6), '哈莉': (397, 354, 36, 62, 5.85, .5, 6), '路特': (98, 574, 36, 30, 0, 10, 10), '丽芙': (214, 644, 36, 30.4, 0, 10, 8), '苍苔': (336, 572, 38, 33, 0, 10, 10),
      '克洛宁': (408, 224, 32, 148, 16, 8, 10), '赫尔曼': (550, 208, 34, 148, 16, 8, 10), '黑': (660, 222, 33, 144, 13.84, 4, 10), '查理': (772, 264, 31, 128, 10.22, 5, 8), '凯勒': (1010, 250, 31, 134, 10.84, 2, 1), '锡兰': (575, 442, 38, 54, .42, 6, 8), '沙漏': (1246, 610, 33, 35, 0, 5, 8),
      '佩利佩': (742, 406, 33, 88, 0, 6, 6), '芭芭拉': (859, 414, 35, 46.5, .5, 1, 8), '科斯达': (1050, 470, 36, 57, 0, .5, 8), '青枳': (1118, 164, 33, 87.9, 12.04, 4, 8), '知更鸟爷爷': (1190, 284, 34, 60, 8.25, 5, 6), '汤姆': (1238, 404, 36, 41.5, 5.54, 3, 4)}
if TALL: AT = {'查克': (158, 522, 34, 47.5, 5.85, 3, 6), '哈莉': (78, 604, 35, 42, 0, 1, 3), '路特': (150, 968, 36, 22.5, 0, 14, 12), '丽芙': (60, 800, 36, 30, 0, 1, 14), '苍苔': (150, 752, 38, 31, 0, 1, 14),
      '克洛宁': (172, 272, 32, 146, 10.7, 2, 10), '赫尔曼': (255, 262, 34, 148, 16, 6, 12), '黑': (351, 282, 33, 146, 10.7, 4, 12), '查理': (447, 340, 31, 128, 10.2, 2, 5), '凯勒': (533, 390, 31, 103, 6.2, 5, 4), '锡兰': (317, 544, 38, 54, .42, 3, 5), '沙漏': (748, 712, 34, 35, 0, 5, 12),
      '佩利佩': (424, 466, 32, 88, 0, 5, 4), '芭芭拉': (500, 600, 35, 46.5, .5, 2, 10), '科斯达': (600, 544, 35, 58.6, 0, 1, 10), '青枳': (677, 314, 33, 87.9, 12.04, 1, 6), '知更鸟爷爷': (751, 432, 33, 60, 8.25, 2, 5), '汤姆': (724, 562, 34, 41.5, 5.54, 3, 5)}
ONE = {'芭芭拉', '黑', '汤姆', '查克', '查理', '凯勒', '沙漏', '科斯达', '克洛宁', '锡兰'} if TALL else {'芭芭拉'}                          # 只有一根杆子的：踩在圆石头上，两根站不稳
N = list(AT); wide = lambda n: max(16.5 * len(n), 12.2 * sum(.5 if c in '“”' else 1 for c in P[n]['role'])) + 20; WD = np.array([wide(n) for n in N]); RR = np.array([AT[n][2] for n in N], float); T0 = np.array([AT[n][:2] for n in N], float); J = np.array([AT[n][5:] for n in N], float); I = {n: i for i, n in enumerate(N)}
SAG = (.018, .035, .06, .09, .13, .17, .20, .24, .28, .32); tt = np.linspace(0, 1, 40)[:, None]
KEEP = np.array([[24, 20, 200, 80], [16, 1120, 170, 1172]] if TALL else [[40, 30, 250, 100], [36, 842, 190, 884]], float); WIDE_, LOW = (812, 1090) if TALL else (1432, 800)
def rects(p, i): r, w = RR[i], WD[i] / 2; return ((p[0] - r * .87 - 6, p[1] - r - 6, p[0] + r * .87 + 6, p[1] + r + 6), (p[0] - w - 3, p[1] + r + 2, p[0] + w + 3, p[1] + r + 6 + H))
def edge(p, d, r):
    """从六边形中心往 d 走，到边上多远"""
    a = np.arctan2(d[0], -d[1]); q = (a % (np.pi / 3)) - np.pi / 6; return r * .866 / np.cos(q) + 4
def rope(a, b, ra, rb, sag):
    L = np.linalg.norm(b - a); da = b - a + np.array([0, 4 * sag * L]); db = a - b + np.array([0, 4 * sag * L]); da, db = da / np.linalg.norm(da), db / np.linalg.norm(db); A, B = a + da * edge(a, da, ra), b + db * edge(b, db, rb); q = A * (1 - tt) + B * tt; q[:, 1] += (sag * L * 4 * tt * (1 - tt))[:, 0]; return q
def inside(q, r, m=0): return ((q[:, 0] > r[0] - m) & (q[:, 0] < r[2] + m) & (q[:, 1] > r[1] - m) & (q[:, 1] < r[3] + m)).sum()
def inhex(q, p, r): dx, dy = np.abs(q[:, 0] - p[0]), np.abs(q[:, 1] - p[1]); return ((dx < .866 * r) & (dy < r - dx * .577)).sum()            # 真的六边形，不用外框
def cost(X, full=False):
    R = [rects(X[i], i) for i in range(len(N))]; c = 0.
    for i in range(len(N)):
        for a in R[i]:
            for k in KEEP: c += max(0, min(a[2], k[2]) - max(a[0], k[0])) * max(0, min(a[3], k[3]) - max(a[1], k[1])) * .4
            c += 40 * (max(0, 8 - a[0]) + max(0, a[2] - WIDE_) + max(0, 10 - a[1]))
        for j in range(i):
            for a in R[i]:
                for b in R[j]: ox, oy = min(a[2], b[2]) - max(a[0], b[0]) + 6, min(a[3], b[3]) - max(a[1], b[1]) + 6; c += max(0, ox) * max(0, oy) * .5 if ox > 0 and oy > 0 else 0
    c += (((X - T0) / J) ** 2).sum() * 6; out = {}
    for a, b, s in TIES:
        i, j = I[a], I[b]; best = None
        for g in SAG:
            q = rope(X[i], X[j], RR[i], RR[j], g); h = sum(inside(q, R[k][1], 3) + inhex(q, X[k], RR[k] + 8) for k in range(len(N)) if k not in (i, j)); own = inside(q[6:], R[i][1]) + inside(q[:-6], R[j][1]) + inside(q[3:], R[i][0]) * .5 + inside(q[:-3], R[j][0]) * .5; v = h * 60 + own * 25 + abs(g - .11) * 60
            if best is None or v < best[0]: best = (v, g, h, own, q)
        c += best[0]; out[(a, b)] = best
    return (c, out) if full else c
def run(a):
    seed, secs = a; rng = np.random.default_rng(seed); X = T0 + rng.uniform(-.5, .5, T0.shape) * J; c = cost(X); best = (c, X.copy()); t0 = time.time()
    while (u := (time.time() - t0) / secs) < 1:
        T = 120 * (1 - u) ** 2 + .5; i = rng.integers(len(N)); Y = X.copy(); Y[i] += rng.normal(0, .35 * (1 - u) + .06, 2) * J[i]; Y[i] = np.clip(Y[i], T0[i] - J[i], T0[i] + J[i]); d = cost(Y)
        if d < c or rng.random() < math.exp((c - d) / T): X, c = Y, d; best = (c, X.copy()) if c < best[0] else best
    return best
def hooks(p, i):
    """一块牌上能挂灯串的地方：六边形的上面和四个角，字板的左右两边和底下三处"""
    r, w = RR[i] + 5, WD[i] / 2 + 3; t, b = r + 1, RR[i] + 6 + H + 3; return np.array([p + v for v in ((0, -r), (.866 * r, -.5 * r), (.866 * r, .42 * r), (-.866 * r, .42 * r), (-.866 * r, -.5 * r), (w, (t + b) / 2), (-w, (t + b) / 2), (w * .7, b), (-w * .7, b), (0, b))])
def hang(X):
    """位置定了以后，每一串挑两头挂哪、坠多少：先不压别人，再不压自己两头的名字，最后才图短"""
    out = []
    for a, b, s in TIES:
        i, j = I[a], I[b]; best = None
        for ia, A in enumerate(hooks(X[i], i)):
            for ib, B in enumerate(hooks(X[j], j)):
                L = np.linalg.norm(B - A)
                for g in SAG:
                    q = A * (1 - tt) + B * tt; q[:, 1] += (g * L * 4 * tt * (1 - tt))[:, 0]; m = q[1:-1]; h = sum(inside(q, R_[1], 3) + inhex(q, X[k], RR[k] + 8) for k in range(len(N)) if k not in (i, j) for R_ in [rects(X[k], k)]); own = sum(inside(m, rects(X[k], k)[1], -2) + inhex(m, X[k], RR[k] + 3) for k in (i, j)); low = max(0, q[:, 1].max() - LOW); v = h * 400 + own * 260 + L * (1 + g) * .5 + abs(g - .12) * 120 + low + (12 if max(ia, ib) > 4 else 0)
                    if best is None or v < best[0]: best = (v, A, B, g, h, own)
        out.append(dict(a=a, b=b, s=s, p=[round(float(v), 1) for v in best[1]], q=[round(float(v), 1) for v in best[2]], sag=best[3], hit=int(best[4]), own=int(best[5])))
    return out
if __name__ == '__main__':
    secs = float(next((a for a in sys.argv[1:] if a not in ('wide', 'tall')), 20))
    with get_context('fork').Pool(8) as p: B = min(p.map(run, [(s, secs) for s in range(8)]), key=lambda q: q[0])
    X = B[1]; S = {n: dict(at=[round(float(v), 1) for v in X[i]], r=AT[n][2], w=round(WD[i]), h=H, y=AT[n][3], base=AT[n][4], group=P[n]['section'], legs=1 if n in ONE else 2) for i, n in enumerate(N)}; ropes = hang(X)
    json.dump(S, open(HERE / f'seats{NAME}.json', 'w'), ensure_ascii=False, indent=1); json.dump(ropes, open(HERE / f'ropes{NAME}.json', 'w'), ensure_ascii=False, indent=1); print('分', round(B[0], 1), len(ropes), '串；压到别人的', [(q['a'], q['b'], q['hit']) for q in ropes if q['hit']] or 0, '压到自己两头的', [(q['a'], q['b'], q['own']) for q in ropes if q['own']] or 0)

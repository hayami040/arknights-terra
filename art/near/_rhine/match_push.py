"""推进各档接不接得上：相邻两张图用“一张平面的透视变换”（site/js/camera.js 的算法）投到两档中间的镜头，量总部上每一点差多少屏幕像素（按 1440 宽的窗口算）。
用法：art/r.sh art/near/_rhine/match_push.py [--w 1600|3200] [--sheet]    先从 8 到 11.2 逐个平面高度报误差；--sheet 再按 --planes（各档中间用的高度）出并排、叠图和整段推进的定格"""
import json, math, pathlib, sys, numpy as np, cv2
ROOT = pathlib.Path(__file__).resolve().parents[3]; A = sys.argv; opt = lambda n, d: A[A.index(n) + 1] if n in A else d
W = int(opt('--w', '3200')); P0 = math.radians(43.5); COT = 1 / math.tan(P0); SIN, COS = math.sin(P0), math.cos(P0); VIEW = (1440, 900); TAGS = [None, '1', '2', '3', '4', '5']
def cam(t): c = json.load(open(ROOT / ('art/near/columbia/nation.json' if t is None else f'art/near/_rhine/view_{t}.json')))['camera']; return (*c['target'], c['dist'], c['fov'])
def folder(t): return ROOT / ('out/near/columbia/3200' if t is None else f'out/near/_rhine/view_{t}/{W}')
def on(c, p, w=3200): """镜头放到高 p 的平面上：对着哪一点、离平面多高、焦距"""; return dict(x=c[0], y=c[1] + p * COT, h=c[2] * SIN - p, f=w / 2 / math.tan(math.radians(c[3]) / 2))
def g2v(q, cx, cy, k=1): D = np.array([0, -COS, COS * q['y'] + q['h'] / SIN]); f = q['f'] * k; return np.stack([np.array([f, 0, -f * q['x']]) + cx * D, np.array([0, f * SIN, -f * SIN * q['y']]) + cy * D, D])
def mid(a, b, s=.5): h = math.exp((1 - s) * math.log(a['h']) + s * math.log(b['h'])); t = (a['h'] - h) / (a['h'] - b['h']); return dict(x=a['x'] + (b['x'] - a['x']) * t, y=a['y'] + (b['y'] - a['y']) * t, h=h, f=a['f'])
def to_view(q, m): """图上像素（3200 宽）→ 窗口像素"""; return g2v(m, 720, 450, 1440 / 3200) @ np.linalg.inv(g2v(q, 1600, 1000))
def shot(c, X): """真实镜头里这些三维点落在图的哪个像素（3200 宽）"""; f = 1600 / math.tan(math.radians(c[3]) / 2); dx, dy, dz = X[:, 0] - c[0], X[:, 1] - (c[1] + c[2] * COS), X[:, 2] - c[2] * SIN; d = -dy * COS - dz * SIN; return np.stack([1600 + f * dx / d, 1000 - f * (-dy * SIN + dz * COS) / d], -1)
def app(M, p): q = np.c_[p, np.ones(len(p))] @ M.T; return q[:, :2] / q[:, 2:]
def points(t):
    Z = np.load(folder(t) / 'render.npz'); i = np.round(Z['Object Index']).astype(int) == 11; Q = Z['Position'][i][::37]; o = Z['origin']; return np.stack([Q[:, 0] + o[0], o[1] - Q[:, 1], Q[:, 2]], -1)
def errors(a, b, p, X, s=.5):
    A_, B_ = on(cam(a), p), on(cam(b), p); m = mid(A_, B_, s); ua, ub = app(to_view(A_, m), shot(cam(a), X)), app(to_view(B_, m), shot(cam(b), X)); see = ((ub > 0) & (ub < VIEW)).all(1); return np.hypot(*(ua - ub).T)[see], X[see, 2]
if __name__ == '__main__':
    pairs = list(zip(TAGS[:-1], TAGS[1:])); PT = {t: points(t) for t in TAGS[1:]}
    for p in ([float(opt('--plane', 0))] if '--plane' in A else np.arange(8, 11.6, .4)):
        row = []
        for a, b in pairs: e, z = errors(a, b, p, PT[b]); top = z > 9.2; row.append(f'{a or "近景"}→{b} 全部 中位{np.median(e):5.1f} 95%{np.percentile(e, 95):5.1f} | 顶壳 中位{np.median(e[top]):5.1f} 95%{np.percentile(e[top], 95):5.1f}')
        print(f'平面 {p:4.1f}  ' + '   '.join(row))
    if '--sheet' in A:
        rows = []; PL = [float(q) for q in opt('--planes', '8,8,8.2,8.8,10.2').split(',')]
        for (a, b), p in zip(pairs, PL):
            m = mid(on(cam(a), p), on(cam(b), p)); e, _ = errors(a, b, p, PT[b]); print(f'{a or "近景"}→{b} 平面 {p}：主楼和园区 中位 {np.median(e):.1f}，95% {np.percentile(e, 95):.1f} 像素（1440 宽的窗口）'); I = [cv2.warpPerspective(cv2.imread(str(folder(t) / 'base.png')), to_view(on(cam(t), p), m) @ np.diag([3200 / w_, 3200 / w_, 1]), VIEW, flags=cv2.INTER_AREA) for t in (a, b) for w_ in [3200 if t is None else W]]; mask = (I[1].sum(-1) > 0)[..., None]; mix = np.where(mask, (I[0] * .5 + I[1] * .5), I[0]).astype(np.uint8); rows.append(np.hstack([cv2.resize(q, (960, 600), interpolation=cv2.INTER_AREA) for q in (*I, mix)]))
        out = pathlib.Path(opt('--out', str(ROOT / 'docs/次级势力/莱茵生命/检查/推进_对位.jpg'))); out.parent.mkdir(parents=True, exist_ok=True); cv2.imencode('.jpg', np.vstack(rows), [1, 90])[1].tofile(str(out)); print(out)
        # 整段推进：照 rhine_push.json 的数，从近景到终点定格十二格
        J = json.load(open(ROOT / 'site/data/orgs/rhine_push.json')); T_ = [np.log(q[0]) for q in J['planeAt']][::-1]; V_ = [q[1] for q in J['planeAt']][::-1]; C = [(*q['target'], q['dist'], q['fov']) for q in (J['near'], *J['levels'], J['end'])]; IM = [cv2.imread(str(folder(t) / 'base.png')) for t in TAGS]; ref = 9.6; A0, Z0 = on(C[0], ref), on(C[-1], ref); hs = [on(c, ref)['h'] for c in C]; F = []
        for s in np.linspace(0, 1, 12):
            m = mid(A0, Z0, s); al = m['h'] + ref; p = float(np.interp(np.log(al), T_, V_)); real = (m['x'], m['y'] - ref * COT, al / SIN, 46.5); out = None
            for i, im in enumerate(IM):
                if i and m['h'] > hs[i - 1]: break
                w_ = im.shape[1]; fr = cv2.warpPerspective(im, to_view(on(C[i], p), on(real, p)) @ np.diag([3200 / w_, 3200 / w_, 1]), VIEW, flags=cv2.INTER_AREA if i == 0 else cv2.INTER_LINEAR).astype(np.float32); cover = cv2.warpPerspective(np.ones(im.shape[:2], np.float32), to_view(on(C[i], p), on(real, p)) @ np.diag([3200 / w_, 3200 / w_, 1]), VIEW)
                if i == 0: out = fr; continue
                t = np.clip((math.log(hs[i - 1]) - math.log(m['h'])) / (math.log(hs[i - 1]) - math.log(hs[i])), 0, 1); a = np.clip((t - .30) / .45, 0, 1); a = a * a * (3 - 2 * a); soft = np.clip(cv2.GaussianBlur((cover > .99).astype(np.float32), (0, 0), 26) * 2 - 1, 0, 1) if t < .97 else (cover > .5) * 1.; out = out + (fr - out) * (a * soft)[..., None]
            F.append(cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (720, 450), interpolation=cv2.INTER_AREA))
        f = pathlib.Path(str(pathlib.Path(opt('--out', str(ROOT / 'docs/次级势力/莱茵生命/检查/推进_对位.jpg'))).parent / '推进_定格.jpg')); cv2.imencode('.jpg', np.vstack([np.hstack(F[i:i + 3]) for i in range(0, 12, 3)]), [1, 90])[1].tofile(str(f)); print(f)

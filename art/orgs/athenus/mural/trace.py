"""把宣传片 0:51 壁画里的黑像描成矢量：弹琴的克瑞斯拉、两个吹笛奏琴的小人、猫。只取轮廓，不留原图像素。
art/r.sh art/orgs/athenus/mural/trace.py   → art/orgs/athenus/mural/trace.json 和对照图"""
import cv2, json, numpy as np, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[4]; REF = ROOT / 'references/orgs/athenus/pv'; TMP = ROOT / 'docs/次级势力/雅赛努斯/_tmp/mural'; TMP.mkdir(parents=True, exist_ok=True); HERE = pathlib.Path(__file__).resolve().parent
S = 6                                                     # 描的时候一个原片像素放大几倍
read = lambda n: cv2.imdecode(np.fromfile(REF / f'描图_{n}.jpg', np.uint8), 1)
def align(im, near=((-2, 0), (2, 0))):
    """片子边上红绿蓝错开了几个像素，对齐回绿色那一层。near：先前搜出来的错位（蓝、红），省得每次重搜"""
    out = im.copy()
    for c, (dy, dx) in zip((0, 2), near): out[..., c] = np.roll(im[..., c], (dy, dx), (0, 1))
    return out
SHIFT = {'人像上半_0分50.95': ((-2, 0), (2, 0)), '人像中段_0分50.95': ((-1, 0), (0, 0)), '人像腿脚_0分50.95': ((2, 0), (-1, 0)), '左吹笛人_0分51.4': ((0, -14), (0, 13)), '右吹笛人_0分51.4': ((-2, 14), (2, -13)), '猫和鸟_0分50.95': ((1, 3), (0, -2))}
def crop(name, x, y, w, h, k):
    """k：截图里一个原片像素几个点。返回放大 S 倍的一块和它左上角在原片的位置"""
    im = read(name)[:round(h * k), :round(w * k)]; im = align(im, SHIFT[name]); return cv2.resize(im, (round(im.shape[1] / k * S), round(im.shape[0] / k * S)), interpolation=cv2.INTER_CUBIC), x, y
def mosaic(parts, box):
    x0, y0, x1, y1 = box; M = np.full(((y1 - y0) * S, (x1 - x0) * S, 3), 255, np.uint8); W = np.zeros(M.shape[:2], bool)
    for im, x, y in parts:
        m = 4 * S; im = im[m:-m, m:-m]; X, Y = (x - x0) * S + m, (y - y0) * S + m; ax, ay = max(0, X), max(0, Y); bx, by = min(M.shape[1], X + im.shape[1]), min(M.shape[0], Y + im.shape[0])
        if bx <= ax or by <= ay: continue
        t = im[ay - Y:by - Y, ax - X:bx - X]; free = ~W[ay:by, ax:bx]; M[ay:by, ax:bx][free] = t[free]; W[ay:by, ax:bx] = True
    return M
def shapes(im, limit, eps, least, soft=.8, hole=2.):
    """暗的地方描成多边形（外圈和洞一起，按 evenodd 填）。soft：遮罩磨多平；hole：比这小的洞填上（高光的碎点）"""
    lab = cv2.GaussianBlur(im, (0, 0), S * .25).astype(np.float32); hi = lab.max(-1); sat = hi - lab.min(-1); dark = ((hi < limit) & (sat < 95)).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(1 - dark, connectivity=4)
    for i in range(1, n):
        if st[i, 4] < hole * S * S: dark[lb == i] = 1
    dark = (cv2.GaussianBlur(dark.astype(np.float32), (0, 0), S * soft) > .5).astype(np.uint8)
    cs, hh = cv2.findContours(dark, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    for c in cs or []:
        if cv2.contourArea(c) < least * S * S: continue
        a = cv2.approxPolyDP(c, eps * S, True)[:, 0]
        if len(a) > 2: out.append((a / S).round(2).tolist())
    return out, dark
def mask(shape, polys): m = np.zeros(shape[:2], np.uint8); [cv2.fillPoly(m, [np.int32(np.array(p) * S)], 1) for p in polys]; return m
K = 1211 / 280; Q = 855 / 160; res = {}
hero = mosaic([crop('人像上半_0分50.95', 800, 250, 280, 210, K), crop('人像中段_0分50.95', 790, 420, 280, 210, K), crop('人像腿脚_0分50.95', 850, 580, 280, 210, K)], (794, 254, 1072, 754))
jobs = {'hero': (hero, (794, 254), 122, .38, 3.5), 'left': (crop('左吹笛人_0分51.4', 380, 490, 160, 170, Q)[0], (380, 490), 128, .42, 3), 'right': (crop('右吹笛人_0分51.4', 1360, 380, 210, 170, 1122 / 210)[0], (1360, 380), 128, .42, 3), 'cat': (crop('猫和鸟_0分50.95', 1060, 460, 180, 170, 961 / 180)[0], (1060, 460), 100, .5, 3)}
for n, (im, at, lim, eps, least) in jobs.items():
    p, d = shapes(im, lim, eps, least); res[n] = dict(at=at, size=[im.shape[1] / S, im.shape[0] / S], polys=p)
    a = im.copy(); b = np.full_like(im, (170, 205, 235)); m = mask(im.shape, []);
    for q in p: t = np.zeros_like(m); cv2.fillPoly(t, [np.int32(np.array(q) * S)], 1); m ^= t
    b[m > 0] = (30, 26, 24); h = 1000 / im.shape[0]; cv2.imencode('.png', cv2.resize(np.hstack([a, b]), None, fx=h, fy=h, interpolation=cv2.INTER_AREA))[1].tofile(TMP / f'trace_{n}.png'); print(n, len(p), sum(map(len, p)))
json.dump(res, open(HERE / 'trace.json', 'w'))

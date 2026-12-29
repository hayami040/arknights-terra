"""六枚标志描成矢量：四家队徽、小尺寸用的无胄盟、城的马头盔。几何都写在这里，和官方图叠着比。
用法：art/r.sh art/orgs/kawalerielki/标志.py          写 标志.json、site/orgs/kawalerielki/logos.js、badge.svg、docs/次级势力/大骑士领/检查/标志_对照.jpg
联合会、无胄盟的原图只有一百多像素，直边多，照着量出来的点重画；临光家见 描临光.py；红松、马头盔原图 510 像素，边缘干净，直接描。"""
import json, math, pathlib
import cv2, numpy as np
H = pathlib.Path(__file__).parent; R = H.parents[2]; O = R / 'references/orgs/kawalerielki'; K = 4
rd = lambda f: cv2.imdecode(np.fromfile(str(f), np.uint8), -1)
class Page:
    def __init__(s, w, h): s.m = np.zeros((round(h * K), round(w * K)), np.uint8)
    def fill(s, P, v=255): cv2.fillPoly(s.m, [np.round(np.array(P, float) * K * 16).astype(np.int32)], v, cv2.LINE_8, 4)
def both(P, x): return [(x + a, b) for a, b in P] + [(x - a, b) for a, b in P[::-1]]
def union():
    p = Page(594, 1010); L = [(0, 28), (6, 38), (6, 62), (9.5, 73), (5, 85), (5, 148), (47, 149), (43, 156), (25, 170), (33, 183), (22, 200), (20, 222), (0.6, 690)]
    for x in (196, 292.5, 391): p.fill(both(L, x))
    for x in (247, 344): p.fill([(a, 1025 - b) for a, b in both(L, x)])
    p.fill([(134, 254), (14, 532), (142, 787), (152, 787), (80, 533)]); p.fill([(454, 254), (574, 531), (446, 786), (436, 786), (508, 531)]); return p.m
def armorless(small=False):
    p = Page(1064, 1050); cx, cy = 452, 613; turn = lambda P, a, k=1: [(cx + k * (x * math.cos(a) - y * math.sin(a)), cy + k * (x * math.sin(a) + y * math.cos(a))) for x, y in P]
    S = [(0, -586), (9, -574), (9, -516), (17, -505), (9, -494), (9, -381), (27, -356), (32, -341), (78, -341), (37, -301), (21, -90), (21, 0)]; p.fill(turn(both(S, 0), 0)); p.fill(turn(both(S, 0), math.pi / 2, .985))
    for a, d, w in ((-90, 430, 20), (180, 418, 15), (-45, 417, 17), (45, 415, 17), (135, 424, 17), (-135, 424, 17)): w *= 1.5 if small else 1; p.fill(turn([(-w, -70), (-1.2, -d), (1.2, -d), (w, -70), (w, 0), (-w, 0)], math.radians(a)))
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        P = lambda L: [(cx + sx * x, cy + sy * y) for x, y in L]
        p.fill(P([(107, 185), (107, 122), (40, 38), (8, 40), (8, 80)] if sy < 0 else [(108, 182), (108, 120), (40, 38), (8, 40), (8, 85)])); p.fill(P([(112, 128), (112, 114), (50, 40), (42, 46)]), 0)
    p.fill([(cx, cy - 92), (cx + 92, cy), (cx, cy + 92), (cx - 92, cy)]); p.fill([(cx, cy - 67), (cx + 67, cy), (cx, cy + 67), (cx - 67, cy)], 0)
    for a in (45, -45): p.fill(turn([(-7, -40), (7, -40), (7, 40), (-7, 40)], math.radians(a)))
    return p.m
def scan(g, k, blur): g = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); return cv2.threshold(cv2.GaussianBlur(g, (0, 0), blur), 128, 255, 0)[1]
def vector(m, unit, eps, small=40):
    """二值图 → 路径。unit 是几个像素算 1；接近横竖的长边摆正"""
    C, tree = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); d = ''; rings = []
    for q in C:
        if cv2.contourArea(q) < small * unit * unit: continue
        p = cv2.approxPolyDP(q, eps * unit, True)[:, 0].astype(float); n = len(p)
        for ax in (0, 1):
            for i in range(n):
                a, b = p[i], p[(i + 1) % n]
                if abs(a[ax] - b[ax]) < 3.2 * unit and abs(a[1 - ax] - b[1 - ax]) > 22 * unit: v = (a[ax] + b[ax]) / 2; p[i][ax] = p[(i + 1) % n][ax] = v
        rings.append((p + .5) / unit); d += 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in rings[-1]) + 'Z'
    A = np.vstack(rings); x, y = A.min(0); X, Y = A.max(0); return dict(box=[round(float(v), 1) for v in (x, y, X - x, Y - y)], d=d, rings=[r.round(2).tolist() for r in rings])
if __name__ == '__main__':
    pine, city = rd(O / 'Logo_红松骑士团.png')[..., 3], rd(O / 'Logo_卡西米尔.png')[..., 3]
    out = dict(nearl=vector(rd(H / '_临光.png'), 1, 1.3), union=vector(union(), K, .5), pinus=vector(scan(pine, 4, 2.2), 4, .55, 12), armorless=vector(armorless(), K, .5), star=vector(armorless(True), K, .5), city=vector(scan(city, 4, 2.2), 4, .55, 12))
    json.dump(out, open(H / '标志.json', 'w')); S = R / 'site/orgs/kawalerielki'; S.mkdir(parents=True, exist_ok=True)
    x, y, w, h = out['star']['box']; s = .60 * min(w, h); star = [452 - s / 2, 613 - s / 2, s, s]
    js = {k: dict(viewBox=star if k == 'star' else v['box'], d=v['d']) for k, v in out.items()}
    (S / 'logos.js').write_text('// 标志，描成的矢量。由 art/orgs/kawalerielki/标志.py 写，不手改。star 是无胄盟那枚裁出中间的星，给小六边形用\nexport const LOGOS = ' + json.dumps(js, separators=(',', ':')) + '\n')
    x, y, w, h = out['city']['box']; q = max(w, h) * 1.42; (S / 'badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x + w / 2 - q / 2:.1f} {y + h / 2 - q / 2:.1f} {q:.1f} {q:.1f}"><path d="{out["city"]["d"]}" fill="#efe6d2" fill-rule="evenodd"/></svg>')
    # 叠着比：原图灰底，描的红线；右下角写边缘差多少个原图像素
    def draw(rings, size, k, off=(0, 0)): m = np.zeros(size, np.uint8); cv2.fillPoly(m, [np.round((np.array(r) * k + off) * 16).astype(np.int32) for r in rings], 255, cv2.LINE_AA, 4); return m
    pages = []
    def halo(a, rings):
        """白徽压在白纸上，只有一圈影子：沿着描的边往外看，白变灰的那一处离描的边多远"""
        o = []; f = a.astype(np.float32)
        for q in rings:
            for i in range(len(q)):
                u, v = q[i], q[(i + 1) % len(q)]; L = math.hypot(*(v - u))
                if L < 2: continue
                nx, ny = (v[1] - u[1]) / L, -(v[0] - u[0]) / L; T = np.linspace(-2.5, 2.5, 51)
                for t in np.arange(.15, .86, .1):
                    c = u + (v - u) * t; w = [cv2.remap(f, np.float32(c[0] + s * nx * T)[None], np.float32(c[1] + s * ny * T)[None], cv2.INTER_LINEAR)[0] for s in (1, -1)]; w = min(w, key=lambda k: k[35:].min() - k[:15].max()); hi, lo = w[:26].max(), w[25:].min()
                    if hi - lo > 25: j = np.nonzero(w < (hi + lo) / 2)[0]; o.append(abs(T[j[j > 8][0]]) if (j > 8).any() else 2.5)
        return np.array(o)
    def compare(name, gray, rings, to, scale, skip=None, glow=None):
        """to：描的坐标 → 原图像素；scale：原图一像素放大几倍看"""
        g = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC); r = [np.array([to(p) for p in q]) for q in rings]; m = draw(r, g.shape, scale); a = cv2.Canny(cv2.threshold(g, 128, 255, 0)[1], 50, 150) > 0; b = cv2.Canny(cv2.threshold(m, 128, 255, 0)[1], 50, 150) > 0
        if skip: b &= skip(np.indices(b.shape) / scale)
        D = cv2.distanceTransform((~a).astype(np.uint8), cv2.DIST_L2, 5)[b] / scale
        if glow is not None: D = halo(glow, r)
        pic = cv2.cvtColor((g * .55 + 40).clip(0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR); cv2.polylines(pic, [np.round(q * scale * 16).astype(np.int32) for q in r], True, (60, 60, 255), 2, cv2.LINE_AA, 4)
        print(name, '边缘差 中位', round(float(np.median(D)), 2), '九成五', round(float(np.percentile(D, 95)), 2), '个原图像素'); k = 720 / pic.shape[0]; pic = cv2.resize(pic, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); cv2.putText(pic, f'p50 {np.median(D):.2f}  p95 {np.percentile(D, 95):.2f} px', (12, 708), 0, .7, (255, 255, 255), 2, cv2.LINE_AA); pages.append(pic)
    A = rd(O / 'pv/日暮寻路_临光家徽_0分30_提亮9倍.jpg')[:840]; compare('临光家（日暮寻路 PV）', (np.clip((44 - cv2.GaussianBlur(A.max(2), (0, 0), 1).astype(float)) / 24, 0, 1) * 255).astype(np.uint8), out['nearl']['rings'], lambda p: (p[0] - 100, p[1] - 180), 1, lambda q: (q[0] > 20) & (q[0] < 818) & ((q[0] < 340) | (q[0] > 450)))
    u = rd(O / '组织图_商业联合会.png')[8:120, 50:116, 3]; compare('商业联合会', u, out['union']['rings'], lambda p: (p[0] / 9 - .5, p[1] / 9 - .5), 9)
    compare('红松骑士团', pine, out['pinus']['rings'], lambda p: (p[0] - .4, p[1] - .4), 2)
    a = rd(O / '组织图_无胄盟.png')[10:160, 36:188, :3].min(2); compare('无胄盟', a, out['armorless']['rings'], lambda p: (p[0] / 7 - .5, p[1] / 7 - .5), 8, glow=a)
    compare('城的马头盔', city, out['city']['rings'], lambda p: (p[0] - .4, p[1] - .4), 2)
    W = max(p.shape[1] for p in pages); sheet = np.full((1450, 3 * (W + 10), 3), 30, np.uint8)
    for i, p in enumerate(pages): sheet[i // 3 * 725:i // 3 * 725 + 720, i % 3 * (W + 10):i % 3 * (W + 10) + p.shape[1]] = p
    cv2.imencode('.jpg', sheet, [1, 92])[1].tofile(str(R / 'docs/次级势力/大骑士领/检查/标志_对照.jpg'))

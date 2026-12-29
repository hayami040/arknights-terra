"""拉特兰国徽描成矢量，写 site/orgs/curia/emblem.js、badge.svg，并和原图、书 5_060 叠着比。用法：art/r.sh art/orgs/curia/emblem.py"""
import pathlib, re, numpy as np, cv2
R = pathlib.Path(__file__).resolve().parents[3]; src = cv2.imdecode(np.fromfile(R / 'references/orgs/curia/Logo_拉特兰.png', np.uint8), -1); a = src[..., 3].astype(np.float32); K = 8; W = a.shape[1]
big = cv2.GaussianBlur(cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC), (0, 0), K * .45); C, H = cv2.findContours((big > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); D = []; total = 0
for c in C:
    if cv2.contourArea(c) < K * K * 6: continue
    p = (cv2.approxPolyDP(c, .42 * K, True)[:, 0] + .5) / K; n = len(p); v = np.roll(p, -1, 0) - p; l = np.hypot(*v.T); u = v / l[:, None]; turn = np.degrees(np.arccos(np.clip((np.roll(u, 1, 0) * u).sum(1), -1, 1))); corner = turn > 38; total += n; f = lambda q: f'{q[0]:.1f} {q[1]:.1f}'
    s = next((i for i in range(n) if corner[i]), 0); d = 'M' + f(p[s] if corner[s] else (p[s] + p[(s + 1) % n]) / 2)                    # 折角照原样，其余的点当控制点，圆滑地过去
    for k in range(1, n + 1):
        i = (s + k) % n; j = (i + 1) % n
        if corner[i]: d += 'L' + f(p[i])
        else: d += 'Q' + f(p[i]) + ' ' + f(p[j] if corner[j] else (p[i] + p[j]) / 2)
    D.append(d + 'Z')
d = ''.join(D); ys, xs = np.where(a > 127); box = [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)]; print('点', total, '框', box)
(R / 'site/orgs/curia/emblem.js').write_text(f'// 拉特兰国徽，art/orgs/curia/emblem.py 照官方图描的，不手改\nexport const EMBLEM = {{ box: {box}, d: \'{d}\' }}\n')
s = 58 / box[2]; (R / 'site/orgs/curia/badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 86 86"><path fill="#fff" fill-rule="evenodd" transform="translate({43 - (box[0] + box[2] / 2) * s:.2f} {43 - (box[1] + box[3] / 2) * s:.2f}) scale({s:.4f})" d="{d}"/></svg>\n')
def raster(k):
    m = np.zeros((round(W * k), round(W * k)), np.uint8); P = []
    for part in d.split('Z')[:-1]:
        q = []; 
        for t, z in re.findall(r'([MLQ])([^MLQ]*)', part):
            z = np.array(z.split(), float).reshape(-1, 2)
            if t == 'Q': b = np.array(q[-1]); q += [tuple((1 - w) ** 2 * b + 2 * w * (1 - w) * z[0] + w * w * z[1]) for w in np.linspace(.1, 1, 10)]
            else: q.append(tuple(z[0]))
        P.append(np.round(np.array(q) * k * 16 - 8).astype(np.int32))
    cv2.fillPoly(m, P, 255, cv2.LINE_AA, 4); return m
mine = raster(K) > 127; ref = big > 127; edge = lambda m: m ^ cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
far = lambda A, B: cv2.distanceTransform((~edge(B)).astype(np.uint8), cv2.DIST_L2, 5)[edge(A)] / K; e = np.concatenate([far(mine, ref), far(ref, mine)]); print('边缘差（原图像素）：中位', round(float(np.median(e)), 2), '99%', round(float(np.percentile(e, 99)), 2), '最大', round(float(e.max()), 2))
# 书上的那枚：抠出来缩放到同样大，叠着看
pg = cv2.imdecode(np.fromfile(R / 'references/near/dadi-xunlv/pages/5_060.jpg', np.uint8), 0)[1040:1400, 1290:1680]; b = (pg < 90).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b); keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 60]); y, x = np.where(keep); bx = [x.min(), y.min(), x.max() - x.min() + 1, y.max() - y.min() + 1]; print('书上宽高比', round(bx[2] / bx[3], 3), '原图', round(box[2] / box[3], 3))
bk = cv2.resize(keep[bx[1]:bx[1] + bx[3], bx[0]:bx[0] + bx[2]].astype(np.float32), (box[2] * 2, box[3] * 2)) > .5; m2 = raster(2)[box[1] * 2:(box[1] + box[3]) * 2, box[0] * 2:(box[0] + box[2]) * 2] > 127
def over(A, B): o = np.full((*A.shape, 3), 255, np.uint8); o[A & B] = (60, 60, 60); o[A & ~B] = (40, 40, 230); o[B & ~A] = (230, 120, 30); return cv2.copyMakeBorder(o, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=(255, 255, 255))
ref2 = cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)[box[1] * 2:(box[1] + box[3]) * 2, box[0] * 2:(box[0] + box[2]) * 2] > 127
S = np.hstack([over(m2, m2), over(m2, ref2), over(m2, bk)]); (R / 'docs/次级势力/教皇厅和公证所/检查').mkdir(exist_ok=True); cv2.imencode('.jpg', S)[1].tofile(R / 'docs/次级势力/教皇厅和公证所/检查/标志_对照.jpg')

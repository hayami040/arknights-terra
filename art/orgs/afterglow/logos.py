"""描标志：蚀刻章“光影”、反复记号、“夕照区”三字。出 site/orgs/afterglow/logos.js、badge.svg，和原图叠着比的图 检查/标志_对照.jpg。
用法：art/r.sh art/orgs/afterglow/logos.py"""
import json, math, pathlib
import cv2, numpy as np
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parents[3]; R = ROOT / 'references/orgs/afterglow'; f = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
poly = lambda P: 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in P) + 'Z'
# 光影：坐标就是原图的像素（103×114）
hexagon = lambda l, t, r, b, s: [((l + r) / 2, t), (r, t + s), (r, b - s), ((l + r) / 2, b), (l, b - s), (l, t + s)]
frame = [(hexagon(2, 0, 101, 114, 28.4), hexagon(3.7, 2.1, 99.3, 111.9, 27.4)), (hexagon(6.4, 5, 96.6, 108.6, 25.8), hexagon(12.6, 12, 90.4, 101.6, 22.4))]; plate = hexagon(16, 15.3, 87, 97.6, 20.4)
bars = [[(a, 41), (b, 41), (b, 65), (a, 65)] for a, b in ((31, 35), (40, 45), (50, 54), (59, 63), (68, 72))]; shades = [[(a, 43), (b, 45), (b, 64.6), (a, 65)] for a, b in ((35, 38), (45, 47.3), (54, 57), (63, 66))]
fan = [[(34, 65), (40, 65), (28.2, 75), (22.6, 75)], [(42.5, 65), (47.8, 65), (37.4, 75), (31.8, 75)], [(50.5, 67), (54, 67), (46.6, 75), (41, 75)], [(44, 66), (48, 66), (56, 75), (48.5, 75)], [(52.5, 67), (57, 67), (63, 75), (58, 75)], [(60.5, 65), (65.5, 65), (72.4, 75), (67, 75)], [(65.5, 65), (70, 65), (81.4, 75), (76, 75)], [(34, 65), (70, 65), (71, 67), (32.8, 67)], [(43, 72.7), (61, 72.7), (62, 74), (42, 74)]]
# 反复记号：左上角是 (1228, 118)，高 74
notch = [(18.8, 3), (31, 2.6), (31.6, 9), (30.4, 14), (31.4, 21), (30.2, 27), (31.6, 36), (30, 43), (31.2, 50), (30.2, 58), (31.6, 66), (31.4, 74), (19, 73.6), (19.6, 60), (18.7, 47), (19.3, 30), (18.6, 14)]
rep = [[(12.6, 9), (15.2, 9), (15.2, 73.4), (12.6, 73.4)], notch]; dots = [(5.7, 29.5, 3.7), (5.7, 47, 3.8)]; circle = lambda x, y, r: f'M{f(x - r)} {f(y)}a{f(r)} {f(r)} 0 1 0 {f(2 * r)} 0a{f(r)} {f(r)} 0 1 0 {f(-2 * r)} 0Z'
# 夕照区：从公告图里抠出笔画的边，补上做旧磨掉的地方
im = np.asarray(Image.open(R / '活动预告_尘影余音_06.jpg').convert('RGB'))[232:332, 60:330].astype(np.float32); K = 8; big = cv2.resize(im, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC); lo, hi = big.min(-1), big.max(-1); m = ((lo > 112) & (hi - lo < 46)).astype(np.uint8)
el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, el(15));
for x0, y0, w0, x1, y1, w1 in ((347, 1430, 15, 304, 1494, 5), (352, 1428, 13, 335, 1462, 13), (588, 1452, 21, 545, 1512, 17), (545, 1512, 17, 500, 1572, 5), (484, 1462, 8, 545, 1514, 19), (545, 1514, 19, 575, 1556, 24), (308, 1494, 5, 316, 1494, 5)):          # 做旧磨花的几笔，照笔画走向补上；坐标是对照图里量的
    for t in np.linspace(0, 1, 60): cv2.circle(m, (int((x0 + (x1 - x0) * t) / 2.37 * K), int((y0 + (y1 - y0) * t - 1390) / 2.37 * K)), int((w0 + (w1 - w0) * t) / 2 / 2.37 * K), 1, -1)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, el(25)); n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 900]).astype(np.float32); soft = (cv2.GaussianBlur(m, (0, 0), 5) > .5).astype(np.uint8)
cs, hier = cv2.findContours(soft, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); word = [[(p[0][0] / K, p[0][1] / K) for p in cv2.approxPolyDP(c, 2.4, True)] for c in cs if cv2.contourArea(c) > 500]
J = {'medal': dict(viewBox=[0, 0, 103, 114], frame=''.join(poly(a) + poly(b[::-1]) for a, b in frame), plate=poly(plate), light=''.join(map(poly, bars + fan)), shade=''.join(map(poly, shades))), 'repeat': dict(viewBox=[0, 0, 34, 76], d=''.join(map(poly, rep)) + ''.join(circle(*d) for d in dots)), 'wordmark': dict(viewBox=[0, 0, 270, 100], d=''.join(map(poly, word)))}
(ROOT / 'site/orgs/afterglow/logos.js').write_text('// 描成的矢量，art/orgs/afterglow/logos.py 出的，不手改。MEDAL 是官方蚀刻章“光影”，REPEAT 是活动字标右端的反复记号，WORDMARK 是“夕照区”三字\n' + ''.join(f'export const {k.upper()} = {json.dumps(v)}\n' for k, v in J.items()))
M = J['medal']; (ROOT / 'site/orgs/afterglow/badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 103 114"><path d="{poly(hexagon(2, 0, 101, 114, 28.4))}" fill="#1c0a0c"/><path d="{M["frame"]}{M["plate"]}" fill="#a02c2a" fill-rule="evenodd"/><g transform="translate(51.5 58) scale(1.22) translate(-51.5 -58)"><path d="{M["shade"]}" fill="#6a3f22"/><path d="{M["light"]}" fill="#f0cd8a"/></g></svg>')
# 对照：左原图，中描的，右叠着（描边画在原图上）
def lay(src, Z, groups):
    a = src.resize((src.width * Z, src.height * Z), 0).convert('RGB'); b = Image.new('RGB', a.size, '#444'); c = a.copy(); d1, d2 = ImageDraw.Draw(b), ImageDraw.Draw(c)
    for col, Ps in groups:
        for P in Ps: q = [(x * Z, y * Z) for x, y in P]; d1.polygon(q, fill=col); d2.line(q + q[:1], fill='#00ff66', width=2)
    return [a, b, c]
g = Image.open(R / '蚀刻章_“光影”.png').convert('RGBA'); bg = Image.new('RGBA', g.size, '#444'); bg.alpha_composite(g); A = lay(bg, 6, [('#8d2628', [frame[0][0]]), ('#444', [frame[0][1]]), ('#8d2628', [frame[1][0]]), ('#444', [frame[1][1]]), ('#7a1f20', [plate]), ('#5a3618', shades), ('#e9c784', bars + fan)])
o = Image.open(R / '尘影余音_大厅差分_1.png').convert('RGB').crop((1228, 118, 1262, 194)); ring = lambda x, y, r: [(x + r * math.cos(t / 12 * math.pi), y + r * math.sin(t / 12 * math.pi)) for t in range(24)]; B = lay(o, 9, [('#e4e0da', rep + [ring(*d) for d in dots])])
holes = [w for w, h_ in zip(word, [h for c, h in zip(cs, hier[0]) if cv2.contourArea(c) > 500]) if h_[3] >= 0]; C = lay(Image.fromarray(im.astype(np.uint8)), 3, [('#e4e0da', [w for w in word if w not in holes]), ('#444', holes)])
S = Image.new('RGB', (1950, 684 + 700 + 320), '#222'); [S.paste(p, (i * 650, 0)) for i, p in enumerate(A)]; [S.paste(p, (i * 650, 694)) for i, p in enumerate(B)]; [S.paste(p, (i * 330 * 2 if False else i * 650, 1390)) for i, p in enumerate([q.resize((640, 237)) for q in C])]; S.save(ROOT / 'docs/次级势力/夕照区/检查/标志_对照.jpg', quality=90)
# 边缘差多少：描的形状和原图的遮罩比
al = np.asarray(g)[..., 3] > 128; can = Image.new('L', (103 * 8, 114 * 8)); d = ImageDraw.Draw(can)
for v, Ps in ((255, [frame[0][0]]), (0, [frame[0][1]]), (255, [frame[1][0]]), (0, [frame[1][1]]), (255, [plate]), (0, [hexagon(0, 0, 0, 0, 0)])):
    for P in Ps: d.polygon([(x * 8, y * 8) for x, y in P], fill=v)
mine = np.asarray(can.resize((103, 114), Image.BOX)) > 128; edge = lambda q: q ^ cv2.erode(q.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool); hole = np.zeros((114, 103), bool); hole[37:79, 19:85] = True
dt = cv2.distanceTransform((~edge(al)).astype(np.uint8), cv2.DIST_L2, 5); q = dt[edge(mine) & ~hole]; print('光影外框，边缘差（原图像素）：中位', round(float(np.median(q)), 2), '最大', round(float(q.max()), 2))
can = Image.new('L', (103 * 8, 114 * 8)); d = ImageDraw.Draw(can); [d.polygon([(x * 8, y * 8) for x, y in P], fill=255) for P in bars + shades + fan]; mine = np.asarray(can.resize((103, 114), Image.BOX)) > 128; a = np.asarray(g).astype(int); gold = al & (a[..., 1] > a[..., 2] * 1.05) & hole; gold[:41] = 0; gold[75:] = 0; gold[:, :22] = 0; gold[:, 82:] = 0; gold = cv2.morphologyEx(gold.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8)) > 0; sel = al.copy(); sel[:41] = 0; sel[75:] = 0
box = np.zeros_like(al); box[41:65, 30:73] = True
for y in range(65, 75): t = (y - 65) / 10; box[y, int(33 - 11 * t):int(71 + 11 * t)] = True
real = al & box; dt = cv2.distanceTransform((~edge(real)).astype(np.uint8), cv2.DIST_L2, 5); q = dt[edge(mine)]; print('光影里的图：中位', round(float(np.median(q)), 2), '九成五以内', round(float(np.percentile(q, 95)), 2), '最大', round(float(q.max()), 2))
print('夕照区', len(word), '条边')

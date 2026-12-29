"""三枚图案描成矢量：猫头、莲花、天平。坐标是对着放大的官方图读的，先按原图的位置画，叠回去量差多少，再摆正写成 SVG。
用法：art/r.sh art/orgs/menat/marks.py       产物 site/orgs/menat/img/{cat,lotus,scales}.svg，对照 docs/…/检查/标志_对照.jpg"""
import pathlib

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_erosion, distance_transform_edt

ROOT = pathlib.Path(__file__).resolve().parents[3]
R = ROOT / 'references/orgs/menat'
A = lambda *p: np.array(p, float)  # noqa: E731


def curve(points, closed=False, n=14):
    """穿过每个点的圆滑线。点写成 (x, y, 1) 的是尖角"""
    p = [q[:2] for q in points]; sharp = [len(q) > 2 for q in points]; m = len(p); out = []
    for i in range(m if closed else m - 1):
        a, b = A(*p[i]), A(*p[(i + 1) % m])
        before = A(*p[i - 1]) if (closed or i) and not sharp[i] else a
        after = A(*p[(i + 2) % m]) if (closed or i + 2 < m) and not sharp[(i + 1) % m] else b
        ta, tb = (b - before) / 2, (after - a) / 2
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(a * (2 * t**3 - 3 * t**2 + 1) + ta * (t**3 - 2 * t**2 + t) + b * (3 * t**2 - 2 * t**3) + tb * (t**3 - t**2))
    if not closed: out.append(A(*p[-1]))
    return np.array(out)


def turn(q, deg, about):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); return (q - about) @ np.array([[c, s], [-s, c]]) + about


# ---------- 猫头：课程页字标的第一个，斜着的 ----------
k = .15547; at = lambda *q: [((x - 840) * k, (y - 797) * k, *r) for x, y, *r in q]  # noqa: E731
head = curve(at((881, 1040, 1), (892, 1022, 1), (1145, 1040, 1), (1284, 834, 1), (1312, 834, 1), (1400, 930), (1480, 1088), (1548, 1210), (1556, 1290), (1500, 1395), (1400, 1470), (1290, 1512), (1180, 1525), (1110, 1505), (1058, 1462), (992, 1350), (922, 1200), (890, 1105)), True)
eye1 = curve(at((1045, 1342, 1), (1085, 1262), (1158, 1221), (1230, 1250, 1), (1206, 1318), (1140, 1360)), True)
eye2 = curve(at((1268, 1226, 1), (1306, 1148), (1378, 1113), (1443, 1137, 1), (1412, 1215), (1352, 1250)), True)
slit = lambda a, b, w: (lambda d: np.array([a + d, b + d, b - d, a - d]))((lambda v: A(-v[1], v[0]) / np.hypot(*v) * w / 2)(b - a))  # noqa: E731
s1 = slit(*[A(*q) for q in at((1112, 1222), (1166, 1356))], 2.7); s2 = slit(*[A(*q) for q in at((1326, 1112), (1386, 1244))], 2.7)
# ---------- 天平：米城大巴扎的六角标 ----------
k2 = .0972; mid = 1204; at2 = lambda *q: [((x - 840) * k2, y * k2, *r) for x, y, *r in q]  # noqa: E731
def scales():
    parts = [curve(at2(*[(mid + 14 * np.cos(t), 138 + 14 * np.sin(t)) for t in np.linspace(0, 6.283, 12, False)]), True, 4),
             A(*[q[:2] for q in at2((1155, 184), (1252, 184), (1252, 212), (1230, 203), (1178, 203), (1155, 212))]),
             A(*[q[:2] for q in at2((1042, 226), (1375, 226), (1375, 240), (1042, 240))]), A(*[q[:2] for q in at2((1191, 257), (1218, 257), (1218, 450), (1191, 450))]),
             curve(at2((1117, 445, 1), (1290, 445, 1), (1280, 480), (1248, 512), (1226, 528, 1), (1231, 555), (1228, 580, 1), (1243, 584, 1), (1246, 598, 1), (1275, 598, 1), (1275, 625, 1), (1133, 625, 1), (1133, 598, 1), (1162, 598, 1), (1165, 584, 1), (1180, 580, 1), (1177, 555), (1182, 528, 1), (1158, 512), (1128, 480)), True)]
    for c in (1076, 1340):
        parts += [curve(at2((c - 93, 383, 1), (c + 93, 383, 1), (c + 72, 408), (c + 38, 427), (c, 433), (c - 38, 427), (c - 72, 408)), True)]
        for e in (-73, 73): parts.append(slit(*[A(*q[:2]) for q in at2((c, 236), (c + e, 388))], 1.45))
    return parts
# ---------- 莲花：佩佩外套背后，布是皱的 ----------
k3 = .07775; at3 = lambda *q: [(x * k3, y * k3, *r) for x, y, *r in q]  # noqa: E731
lotus = [curve(at3((368, 108, 1), (430, 205), (460, 335), (437, 500), (353, 690, 1), (285, 540), (262, 410), (292, 255)), True),
         curve(at3((353, 440, 1), (275, 362), (352, 285), (430, 212), (550, 145, 1), (592, 250), (592, 360), (560, 490), (500, 585), (425, 622))),
         curve(at3((353, 440, 1), (442, 335), (355, 285), (290, 248), (205, 212, 1), (172, 330), (175, 480), (222, 605), (310, 640))),
         curve(at3((353, 440, 1), (440, 340), (520, 290), (590, 252), (735, 235, 1), (712, 370), (650, 490), (560, 592), (465, 642))),
         curve(at3((353, 440, 1), (275, 370), (180, 337), (90, 335, 1), (90, 430), (125, 560), (185, 645), (250, 672), (315, 640)))]
# 摆正的莲花：左右两边取平均，去掉布的歪
half = [[(0, 440, 1), (83, 348), (0, 285), (-85, 232), (-172, 180, 1), (-211, 315), (-203, 465), (-150, 590), (-58, 634)], [(0, 440, 1), (-83, 350), (-125, 326), (-205, 297), (-322, 285, 1), (-314, 395), (-265, 525), (-185, 618), (-108, 657), (-48, 642)]]
even = [curve([(0, 108, 1), (72, 235), (98, 370), (76, 520), (0, 690, 1), (-76, 520), (-98, 370), (-72, 235)], True)] + [curve([(x * s, *r) for x, *r in h]) for h in half for s in (1, -1)]


def raster(size, fills=(), holes=(), strokes=(), width=0, K=16):
    im = Image.new('L', (size[0] * K, size[1] * K)); d = ImageDraw.Draw(im)
    for q in fills: d.polygon([tuple(v * K) for v in q], fill=255)
    for q in holes: d.polygon([tuple(v * K) for v in q], fill=0)
    for q, c in strokes: d.line([tuple(v * K) for v in (list(q) + ([q[0]] if c else []))], fill=255, width=int(width * K), joint='curve')
    return im


def gap(mine, theirs):
    """两边的轮廓互相最远差多少（原图像素）：中位和九成五"""
    e = lambda m: m & ~binary_erosion(m); a, b = e(mine), e(theirs)  # noqa: E731
    d = np.concatenate([distance_transform_edt(~b)[a], distance_transform_edt(~a)[b]]) / 8
    return np.median(d), np.percentile(d, 95)


prev = Image.open(R / '活动预告_夏活2024_03.png').convert('RGB').crop((108, 140, 224, 262)); trade = Image.open(R / '活动预告_夏活2024_04.png').convert('RGB').crop((1300, 66, 1364, 142))
coat = Image.open(ROOT / 'references/near/sargon/Avg_53_i01.png').convert('RGB').crop((498, 598, 562, 658))
cat = raster(prev.size, [head], [eye1, eye2]); d = ImageDraw.Draw(cat)
for q in (s1, s2): d.polygon([tuple(v * 16) for v in q], fill=255)
sc = raster(trade.size, scales()); lo = raster(coat.size, strokes=[(q, i == 0) for i, q in enumerate(lotus)], width=1.7)
def big(im): return im.resize((im.width * 8, im.height * 8), Image.BICUBIC)
pr = np.asarray(big(prev), float); m = np.asarray(cat.resize((prev.width * 8, prev.height * 8))) > 127
near = distance_transform_edt(~m) < 40; print('猫头 中位 %.2f 九成五 %.2f 个原图像素' % gap(m, (pr[..., 2] > 170) & near & (np.mgrid[0:m.shape[0], 0:m.shape[1]][0] > 14 * 8)))
tr = np.asarray(big(trade), float); m = np.asarray(sc.resize((trade.width * 8, trade.height * 8))) > 127
print('天平 中位 %.2f 九成五 %.2f' % gap(m, (tr[..., 2] < 190) & (distance_transform_edt(~m) < 20)))
co = np.asarray(big(coat), float); m = np.asarray(lo.resize((coat.width * 8, coat.height * 8))) > 127
t = (co[..., 0] - co[..., 2] > 62) & (co[..., 0] > 145); d = distance_transform_edt(~m)[t & (distance_transform_edt(~m) < 40)] / 8
print('莲花 原图的亮线离我的线（线宽以外） 中位 %.2f 九成五 %.2f' % (np.median(d), np.percentile(d, 95)))

out = ROOT / 'site/orgs/menat/img'; out.mkdir(parents=True, exist_ok=True)
def norm(parts, size=56):
    q = np.concatenate(parts); lo_, hi = q.min(0), q.max(0); s = size / (hi - lo_).max(); return [(p - (lo_ + hi) / 2) * s for p in parts], s
P = lambda q, c=True: 'M' + 'L'.join('%.1f %.1f' % tuple(v) for v in q) + ('Z' if c else '')  # noqa: E731
up = [turn(q, 27.9, A(58, 60)) for q in (head, eye1, eye2, s1, s2)]; up, _ = norm(up)
box = 'xmlns="http://www.w3.org/2000/svg" viewBox="-32 -32 64 64"'
svgs = dict(cat=f'<svg {box}><path fill="#f4eee2" fill-rule="evenodd" d="{P(up[0])}{P(up[1])}{P(up[2])}"/><path fill="#f4eee2" d="{P(up[3])}{P(up[4])}"/></svg>',
            scales=f'<svg {box}><path fill="#f4eee2" d="{"".join(P(q) for q in norm(scales())[0])}"/></svg>',
            lotus=f'<svg {box}><path fill="none" stroke="#e9b04a" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" d="{"".join(P(q, i == 0) for i, q in enumerate(norm(even)[0]))}"/></svg>')
for n, t in svgs.items(): (out / f'{n}.svg').write_text(t); print(n, len(t))
sheet = Image.new('RGB', (1840, 1840), 'white')
def over(im, mask, y):
    a = im.resize((600, 600 * im.height // im.width), 3); b = a.copy(); edge = np.asarray(mask.resize(a.size)) > 127; edge &= ~binary_erosion(edge, iterations=2)
    q = np.asarray(b).copy(); q[edge] = (20, 60, 255); h = min(600, a.height); sheet.paste(a.crop((0, 0, 600, h)), (0, y)); sheet.paste(Image.fromarray(q).crop((0, 0, 600, h)), (620, y))
over(prev, cat, 0); over(coat, lo, 620); over(trade, sc, 1240)
for i, (n, parts, holes, st) in enumerate((('猫', [up[0]], up[1:3], ()), ('莲', (), (), [(q, j == 0) for j, q in enumerate(norm(even)[0])]), ('天', norm(scales())[0], (), ()))):
    s = lambda q: q * 1.0 + 32  # noqa: E731
    im = raster((64, 64), [s(q) for q in parts], [s(q) for q in holes], [(s(q), c) for q, c in st], 2)
    if i == 0:
        d = ImageDraw.Draw(im)
        for q in up[3:]: d.polygon([tuple((v + 32) * 16) for v in q], fill=255)
    t = Image.new('RGB', (600, 600), '#352b45'); t.paste('#e9b04a' if i == 1 else '#f4eee2', (0, 0), im.resize((600, 600), 3)); sheet.paste(t, (1240, i * 620))
sheet.save(ROOT / 'docs/次级势力/博物馆和史官家族/检查/标志_对照.jpg', quality=90)

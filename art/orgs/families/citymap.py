"""沃尔西尼的城图：照官方《叙拉古人》地图手描城界、河、路和九座地标，街区里的房子按同样的疏密自己盖，做成一座浅浮雕的城市模型。
坐标是官方那张图缩到 2483×1484 时的读数。不取官方图的像素。明暗的次序照官方图：地面最亮，屋顶深一档，楼脚压一道深线，朝光的边一道浅边，水最深。
用法（项目文件夹里）：uv run --no-project --python 3.12 --with shapely --with numpy --with pillow --with opencv-python-headless python -I art/orgs/families/citymap.py [图宽，默认 4096；试的时候写 2048]
产物：site/orgs/families/img/ 的 city-colour.webp（本色）、city-form.avif（红绿是朝向，蓝是高低；色度不减半，边才不毛）、
city-stuff.webp（红是有多反光，绿是接触阴影，蓝是夜里亮着的灯）、city-dark.webp、city-lit.webp（没有显卡时用）、city-print.webp（印在纸上的一份，插在档案里），site/orgs/families/city.js（区界、画幅）"""
import json
import math
import pathlib
import random
import sys
import cv2
import numpy as np
from PIL import Image
from shapely.affinity import rotate, scale as grow, translate  # noqa: F401
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / 'site/orgs/families'
VIEW = (-60, -110, 2700, 1615)            # 画幅：城外多留的地方给宽窗口用
SIZE = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
FINE = 2                                  # 先画两倍大再缩
TALL = 48                                 # 蓝色满格是多高，和 lamp.js 里一样
random.seed(7)
rng = np.random.default_rng(7)

ZONES = {
    'city': [(528, 228), (640, 242), (668, 215), (835, 234), (820, 292), (808, 420), (820, 510), (590, 485), (516, 355)],
    'court': [(820, 292), (1290, 312), (1340, 155), (1528, 182), (1520, 350), (1582, 358), (1545, 675), (875, 678), (850, 590), (820, 510), (808, 420)],
    'theatre': [(875, 678), (1465, 680), (1303, 937), (960, 925), (800, 948), (840, 700)],
    'tv': [(800, 948), (960, 925), (1303, 937), (1345, 1090), (1318, 1322), (810, 1248), (835, 1020), (775, 920)],
    'tower': [(775, 920), (835, 1020), (810, 1248), (725, 1290), (450, 1252), (372, 1120), (392, 975), (500, 885)],
    'centro': [(335, 340), (516, 322), (516, 355), (590, 485), (820, 510), (850, 590), (875, 678), (840, 700), (800, 948), (775, 920), (500, 885), (392, 975), (372, 1120), (330, 1095), (213, 690), (330, 480)],
    'rossetti': [(1600, 672), (1625, 480), (1640, 345), (1675, 290), (1735, 290), (1755, 180), (1900, 60), (2070, -20), (2760, -20), (2760, 708), (2100, 665), (1750, 625), (1728, 680)],
    'saluzzo': [(1590, 680), (1728, 682), (1752, 630), (2100, 670), (2760, 713), (2760, 1152), (1865, 1080), (1845, 1095), (1640, 1078), (1400, 1055), (1410, 930)],
    'bellone': [(1400, 1060), (1640, 1083), (1845, 1100), (1865, 1086), (2760, 1156), (2760, 1470), (1395, 1390)]}
OLD = ('rossetti', 'saluzzo', 'bellone')
CANAL = [(1545, 390), (1625, 400), (1600, 672), (1590, 680), (1410, 930), (1395, 1390), (1318, 1330), (1345, 1090), (1303, 937), (1465, 680), (1545, 675)]
# 大路（宽 9）和小路（宽 5），点之间走圆滑的弯
MAIN = [[(230, 655), (400, 672), (520, 690), (880, 672), (1200, 676), (1545, 682), (1760, 684), (2100, 742), (2760, 740)],
        [(2040, -20), (1930, 180), (1900, 330), (1905, 520), (1905, 640), (1985, 760), (2010, 900), (2010, 1010), (2060, 1130), (2180, 1260), (2330, 1450)],
        [(2760, 235), (2250, 290), (2100, 330), (1930, 400), (1760, 440), (1605, 500)],
        [(1410, 970), (1560, 985), (1700, 960), (1850, 880), (2010, 842), (2760, 782)],
        [(2230, -20), (2215, 180), (2240, 420), (2245, 700), (2225, 1000), (2210, 1160), (2120, 1430)],
        [(1665, 700), (1640, 900), (1628, 1080), (1612, 1260), (1600, 1410)], [(1400, 1200), (1600, 1212), (1800, 1238), (2100, 1262), (2760, 1300)],
        [(828, 420), (1000, 436), (1240, 452), (1545, 470)], [(1010, 306), (1000, 560), (990, 790), (985, 928)], [(700, 500), (706, 640), (694, 780), (672, 902)], [(330, 505), (440, 520), (560, 560), (690, 600), (855, 600)]]
MINOR = [[(1700, 300), (1690, 470), (1700, 680)], [(1840, 690), (1812, 900), (1790, 1090), (1770, 1410)], [(1410, 1012), (1600, 1022), (1800, 1016), (2010, 1018), (2760, 1016)], [(1200, 318), (1190, 480), (1180, 676)], [(860, 560), (1100, 566), (1300, 575), (1550, 580)],
         [(430, 700), (520, 780), (640, 900)], [(905, 936), (880, 1090), (862, 1255)], [(1180, 935), (1170, 1120), (1150, 1296)], [(830, 1160), (1000, 1176), (1335, 1200)], [(1235, 690), (1210, 800), (1170, 930)], [(560, 500), (590, 690), (620, 870)], [(260, 780), (400, 800), (560, 800), (690, 806)],
         [(1300, 470), (1296, 580), (1310, 676)], [(2400, 0), (2390, 400), (2400, 730), (2385, 1140), (2370, 1460)], [(1990, 340), (2090, 480), (2100, 660)], [(1905, 180), (2060, 150), (2230, 130), (2760, 90)], [(1640, 540), (1780, 620)], [(2010, 900), (2230, 930), (2760, 925)], [(1905, 1100), (1900, 1260), (1880, 1430)], [(1410, 1300), (1620, 1320), (1880, 1350), (2140, 1400)]]
circle = lambda x, y, r, r2=None: grow(Point(x, y).buffer(1, 48), r, r2 or r)  # noqa: E731


def star(points, cx, cy, sag):
    out = []
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        m = ((p[0] + q[0]) / 2 + (cx - (p[0] + q[0]) / 2) * sag, (p[1] + q[1]) / 2 + (cy - (p[1] + q[1]) / 2) * sag)
        out += [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * m[0] + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * m[1] + t * t * q[1]) for t in np.linspace(0, 1, 10)[:-1]]
    return Polygon(out)


# 九座地标：一层层的 [外形, 高]，和脚下的绿地
LAND = {
    'rossetti': ([(Polygon([(1822, 508), (1838, 500), (1848, 488), (1890, 484), (1907, 493), (1925, 503), (1918, 518), (1940, 535), (1922, 566), (1880, 540), (1868, 535), (1852, 568), (1828, 553), (1832, 547), (1815, 533)]), 15), (Polygon([(1893, 540), (1912, 517), (1938, 534), (1921, 560)]), 22), (Polygon([(1836, 508), (1852, 496), (1862, 512), (1852, 530), (1838, 526)]), 19), (circle(1813, 531, 9), 21), (circle(1890, 496, 10), 25)], Polygon([(1775, 580), (1830, 470), (1965, 480), (1985, 590)])),
    'saluzzo': ([(Polygon([(1592, 905), (1618, 918), (1642, 918), (1655, 930), (1674, 945), (1670, 960), (1650, 966), (1640, 970), (1633, 978), (1632, 988), (1613, 990), (1588, 975), (1578, 940)]), 15), (Polygon([(1600, 925), (1628, 930), (1622, 958), (1598, 955)]), 20), (circle(1652, 943, 14), 22), (circle(1652, 941, 9), 29)], Polygon([(1560, 900), (1610, 895), (1735, 945), (1640, 1000), (1560, 985)])),
    'bellone': ([(Polygon([(1702, 1155), (1725, 1147), (1800, 1145), (1809, 1165), (1809, 1185), (1800, 1200), (1802, 1230), (1786, 1240), (1775, 1246), (1750, 1242), (1745, 1226), (1730, 1220), (1728, 1205), (1700, 1196), (1702, 1180), (1722, 1176)]), 15), (Polygon([(1740, 1180), (1775, 1179), (1777, 1206), (1740, 1204)]), 24), (circle(1788, 1155, 11), 23), (circle(1790, 1223, 12), 25)], Polygon([(1680, 1135), (1838, 1138), (1842, 1258), (1680, 1246)])),
    'court': ([(box(1322, 468, 1466, 500).difference(box(1341, 478, 1452, 489)), 15), (circle(1445, 493, 16), 19), (circle(1445, 493, 8), 26), (Polygon([(1302, 522), (1480, 532), (1478, 548), (1302, 538)]), 17), (box(1300, 480, 1314, 524), 12), (box(1346, 498, 1354, 524), 12)], Polygon([(1288, 458), (1500, 462), (1500, 560), (1288, 556)])),
    'prison': ([(Polygon([(1348, 174), (1482, 186), (1486, 306), (1362, 290), (1342, 250)]), 17), (Polygon([(1366, 206), (1452, 210), (1452, 280), (1376, 280), (1364, 252)]), 11), (circle(1340, 280, 16), 24), (circle(1458, 260, 9), 25)], None),
    'city': ([(Polygon([(634, 372), (660, 360), (700, 350), (736, 358), (752, 380), (741, 394), (739, 411), (719, 412), (719, 433), (692, 434), (690, 421), (665, 426), (664, 412), (645, 396)]), 14), (Polygon([(658, 374), (700, 362), (728, 378), (722, 402), (672, 404)]), 22), (Polygon([(676, 376), (706, 372), (710, 394), (680, 396)]), 32)], circle(692, 398, 88, 46)),
    'theatre': ([(circle(1122, 755, 70, 46), 13), (circle(1118, 752, 58, 37), 17), (circle(1112, 750, 40, 26), 12), (circle(1052, 778, 14), 17)], circle(1125, 762, 96, 64)),
    'tv': ([(star([(1050, 1046), (1118, 1057), (1107, 1121), (1046, 1111)], 1080, 1084, .55), 12), (circle(1080, 1083, 20), 24), (circle(1080, 1083, 11), 42)], circle(1080, 1084, 62)),
    'tower': ([(Polygon([(532, 1036), (556, 1018), (640, 1019), (674, 1057), (660, 1070), (612, 1079), (554, 1073), (530, 1052)]), 17), (Polygon([(552, 1032), (630, 1032), (646, 1052), (606, 1064), (552, 1060)]), 26)], circle(606, 1056, 118, 56))}
RINGS = [(692, 398, 100, 57, 0), (1080, 1084, 71, 71, 0), (606, 1056, 128, 65, 0)]
PARKS = [[(1255, 700), (1300, 690), (1330, 760), (1270, 790)], [(700, 800), (775, 790), (780, 868), (706, 878)], [(1050, 330), (1100, 334), (1096, 420), (1046, 414)], [(1300, 860), (1350, 800), (1330, 900)], [(405, 990), (470, 930), (480, 1010), (415, 1060)]]


def smooth_line(points, n=14):
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return LineString([*out, p[-2]])


def pieces(shape, least=0):
    return [g for g in getattr(shape, 'geoms', [shape]) if g.geom_type == 'Polygon' and g.area > least]


def split(shape, small, gap):
    """沿长边对半切，切到够小为止；两半之间留一道缝"""
    if shape.area < small * random.uniform(.6, 1.9):
        return [shape]
    c = list(shape.minimum_rotated_rectangle.exterior.coords)
    a, b = (c[0], c[1]), (c[1], c[2])
    if math.dist(*a) < math.dist(*b):
        a, b = b, a
    t, j = random.uniform(.34, .66), random.uniform(-.07, .07)
    m = [a[0][i] + (a[1][i] - a[0][i]) * t for i in (0, 1)]
    d = [b[1][i] - b[0][i] for i in (0, 1)]
    d = (d[0] - d[1] * j, d[1] + d[0] * j)
    cut = LineString([(m[0] - d[0] * 2, m[1] - d[1] * 2), (m[0] + d[0] * 2, m[1] + d[1] * 2)]).buffer(gap)
    return [q for g in pieces(shape.difference(cut), 45) for q in split(g, small, gap)]


# ---------- 画布和下笔 ----------
W = SIZE * FINE
K = W / (VIEW[2] - VIEW[0])
H = round((VIEW[3] - VIEW[1]) * K)
hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)  # noqa: E731
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(s, .3))  # noqa: E731
height, colour = np.zeros((H, W), np.float32), np.zeros((H, W, 3), np.float32)
gloss, glow, roof, turn, pitched = (np.zeros((H, W), np.float32) for _ in range(5))


def noise(cell, seed):
    """一块块深浅，cell 是一块多大（地图单位）"""
    r = np.random.default_rng(seed)
    n = cv2.resize(r.standard_normal((max(4, round(H / K / cell)), max(4, round(W / K / cell)))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    return n / n.std()


def crop(shape):
    """一个形状在画布上占的那一小块，和它的遮罩（0～1，边是柔的）"""
    x0, y0, x1, y1 = shape.bounds
    a, b = max(0, int((x0 - VIEW[0]) * K) - 2), max(0, int((y0 - VIEW[1]) * K) - 2)
    c, d = min(W, int((x1 - VIEW[0]) * K) + 3), min(H, int((y1 - VIEW[1]) * K) + 3)
    if c <= a or d <= b:
        return None
    m = np.zeros((d - b, c - a), np.uint8)
    for g in pieces(shape):
        cv2.fillPoly(m, [np.round(((np.array(r.coords) - VIEW[:2]) * K - (a, b)) * 16).astype(np.int32) for r in (g.exterior, *g.interiors)], 255, cv2.LINE_AA, 4)
    return (slice(b, d), slice(a, c)), m.astype(np.float32) / 255


def put(shape, tone=None, tall=None, shine=None, light=None):
    """平的一块：颜色、高、反光、灯，给哪样改哪样"""
    if shape.is_empty or (got := crop(shape)) is None:
        return
    at, m = got
    if tone is not None:
        colour[at] += (np.asarray(tone, np.float32) - colour[at]) * m[..., None]
    on = m > .5
    for layer, value in ((height, tall), (gloss, shine), (glow, light)):
        if value is not None:
            layer[at][on] = value


def axis(shape):
    c = np.array(shape.minimum_rotated_rectangle.exterior.coords)
    a, b = c[1] - c[0], c[2] - c[1]
    if np.hypot(*a) < np.hypot(*b):
        a, b = b, a
    p, q = np.hypot(*a), np.hypot(*b)
    return c[:4].mean(0), a / max(p, 1e-6), b / max(q, 1e-6), p / 2, q / 2


def raise_up(shape, tall, tone, slope=0., cap=6.):
    """盖一栋：slope 大于 0 是坡屋顶，从屋檐往中间一路升上去，两坡接出屋脊"""
    if shape.is_empty or (got := crop(shape)) is None:
        return
    at, m = got
    on = m > .5
    if not on.any():
        return
    colour[at] += (np.asarray(tone, np.float32) - colour[at]) * m[..., None]
    top = np.full(m.shape, tall, np.float32)
    if slope:
        d = cv2.distanceTransform(np.pad(on.astype(np.uint8), 1), cv2.DIST_L2, 5)[1:-1, 1:-1] / K
        top += np.minimum(d * slope, cap)
    _, u, _, _, _ = axis(shape)
    height[at][on] = top[on]
    roof[at][on] = 1
    pitched[at][on] = 1 if slope else 0
    turn[at][on] = math.atan2(u[1], u[0]) % math.pi
    gloss[at][on] = .10 if slope else .16
    glow[at][on] = 0


def rect(frame, x0, y0, x1, y1):
    """街区自己的方向上的一个矩形"""
    c, u, v, _, _ = frame
    return Polygon([c + u * x + v * y for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])


def tree(x, y, r, base, tone):
    px, py, pr = (x - VIEW[0]) * K, (y - VIEW[1]) * K, r * K
    a, b, c, d = int(px - pr), int(py - pr), int(px + pr) + 2, int(py + pr) + 2
    if a < 0 or b < 0 or c > W or d > H:
        return
    yy, xx = np.mgrid[b:d, a:c]
    q = ((xx - px) ** 2 + (yy - py) ** 2) / pr ** 2
    dome = np.sqrt(np.clip(1 - q, 0, 1)) * r * 1.15 + base
    at = (slice(b, d), slice(a, c))
    on = (q < 1) & (dome > height[at])
    height[at][on] = dome[on]
    colour[at][on] = tone
    gloss[at][on] = .05
    glow[at][on] = 0


# ---------- 地面、路、水 ----------
zones = {k: Polygon(v).buffer(0) for k, v in ZONES.items()}
main, minor = [smooth_line(p) for p in MAIN], [smooth_line(p) for p in MINOR]
rings = [LineString(circle(*r[:4]).exterior.coords) for r in RINGS]
roads = unary_union([*(r.buffer(9) for r in main), *(r.buffer(5.5) for r in minor), *(r.buffer(8) for r in rings)])
green = unary_union([g for _, g in LAND.values() if g] + [Polygon(p) for p in PARKS])
solid = unary_union([s for levels, _ in LAND.values() for s, _ in levels])
keep = unary_union([green.buffer(5), LAND['prison'][0][0][0].buffer(9)])
ground = unary_union(list(zones.values()))
canal = Polygon(CANAL)
new_side = unary_union([zones[k] for k in ZONES if k not in OLD])
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
mx, my = xx / K + VIEW[0], yy / K + VIEW[1]

# 城外：一层层叠起来的等高板，官方图城外也是等高线
hills = noise(330, 21) * 1.0 + noise(140, 22) * .36
step = hills * 2.6
level = np.floor(step)
into = step - level
height[:] = np.clip(level - level.min(), 0, 9) * .55 + .2
colour[:] = hexa('#59626c')
colour *= (1 + (level - level.mean()) * .030)[..., None]
colour *= (1 - .30 * np.exp(-(into / (.030 * np.hypot(*np.gradient(cv2.resize(step, (W // 8, H // 8)))).mean() * 8 + .035)) ** 2))[..., None]
near_city = crop(box(*VIEW))[1] * 0
at, m = crop(ground.buffer(5).union(canal))
near_city[at] = np.maximum(near_city[at], m)
moat = blur(near_city, 26 * K / 2.5)
height *= np.clip(1 - moat * 2.2, 0, 1)

# 城的边沿：移动城市的甲板，比街面低一层，一根根横肋
hull = ground.union(canal).buffer(17, join_style=2).difference(ground.union(canal).buffer(4))
put(hull, hexa('#454e59'), 1.0, .3)
edge = ground.union(canal).buffer(17, join_style=2).exterior if hasattr(ground.union(canal), 'exterior') else None
if edge is not None:
    for s in np.arange(0, edge.length, 6.4):
        p, q = edge.interpolate(s), edge.interpolate(min(edge.length, s + .5))
        d = np.array([q.x - p.x, q.y - p.y]); d /= max(np.hypot(*d), 1e-6)
        put(LineString([(p.x + d[1] * 1, p.y - d[0] * 1), (p.x - d[1] * 15, p.y + d[0] * 15)]).buffer(.8).intersection(hull), hexa('#5c6670'), 1.9, .3)
    put(edge.buffer(1.0), hexa('#7a6a55'), 2.0, .3)

put(ground.buffer(5), hexa('#969b9e'), 2.4, .10)
put(ground.buffer(5).difference(ground.buffer(2.6)), hexa('#b1aba2'), 3.2, .12)
quay = canal.buffer(2)
put(quay, hexa('#7f858a'), 1.5, .2)
put(canal.buffer(-3.2), hexa('#2c3f4d'), 0., 1.)
# 横跨河面的栈桥和泊着的船
span = canal.buffer(-3)
y = 432
while y < 1372:
    lean = 26 * (y - 420) / 950
    walk = LineString([(1200, y), (1720, y + lean)])
    put(walk.buffer(5.4).intersection(span), hexa('#5b4a39'), 1.0, .3)
    put(walk.buffer(4.2).intersection(span), hexa('#7d7468'), 1.5, .15)
    line = walk.intersection(span)
    if line.length > 40:
        for _ in range(random.choice((1, 2, 2, 3))):
            p = line.interpolate(random.uniform(.12, .88), normalized=True)
            long, side = random.uniform(12, 22), random.choice((-1, 1))
            hull_shape = Polygon([(-2.6, -long / 2), (2.6, -long / 2), (2.9, long * .1), (0, long / 2 + 2), (-2.9, long * .1)])
            boat = translate(rotate(hull_shape, random.uniform(-5, 5) + (180 if side < 0 else 0), origin=(0, 0)), p.x, p.y + side * (long / 2 + 7.5))
            if span.buffer(-3).contains(boat):
                put(boat, hexa(random.choice(('#8b8378', '#6d5140', '#9a9a96', '#59402f'))), 2.0, .35)
                put(boat.buffer(-1.2), hexa(random.choice(('#c3bcae', '#a08468', '#6f7880'))), 1.6, .2)
                put(translate(grow(box(-1.5, -2.6, 1.5, 2.6), 1, 1), p.x, p.y + side * (long / 2 + 9)), hexa('#d0c8ba'), 3.4, .2)
    y += random.uniform(38, 74)

put(green.intersection(ground), hexa('#5a7058'), 2.6, .03)
on_land = ground.difference(canal)
main_road = unary_union([*(r.buffer(9) for r in main), *(r.buffer(8) for r in rings)]).intersection(ground.buffer(1))
lanes = unary_union([r.buffer(5) for r in minor]).intersection(on_land).difference(green)
for band, tone, wide in ((lanes, '#5c646c', 1.1), (main_road, '#4e5760', 1.5)):
    put(band, hexa('#7d6549'), 3.0, .1)                                   # 路牙，官方图上是一道棕线
    put(band.buffer(-wide), hexa(tone), 2.0, .55)                         # 下过雨的柏油
bridges = unary_union([r.buffer(9) for r in main]).intersection(canal.buffer(4))
put(bridges, hexa('#b1aba2'), 4.6, .1)
put(bridges.buffer(-1.7).union(unary_union([r.buffer(7.3) for r in main]).intersection(canal.buffer(4))), hexa('#59626b'), 3.8, .5)
for r in main:                                                           # 路中间的虚线
    for s in np.arange(4, r.length - 6, 11):
        dash = LineString([r.interpolate(s), r.interpolate(s + 5)])
        if ground.contains(dash):
            put(dash.buffer(.42), hexa('#c9c4b8'))

# ---------- 房子 ----------
slate, clay = hexa('#66727e'), hexa('#835d4d')
trees, lamps = [], []


def furnish(shape, tall, tone):
    """平屋顶上的东西：一圈女儿墙，几台设备，一条天窗"""
    inner = shape.buffer(-1.25)
    put(shape.difference(inner), tone * 1.34 + .03, tall + 1.3, .1)
    room = shape.buffer(-3.4)
    if room.is_empty or room.area < 60:
        return
    f = axis(shape)
    _, _, _, a, b = f
    inside = prep(room)
    if room.area > 260 and random.random() < .34:                        # 天窗
        w, y = random.uniform(.3, .6) * a, random.uniform(-.3, .3) * b
        strip = rect(f, -w, y - 1.7, w, y + 1.7)
        if inside.contains(strip):
            put(strip, hexa('#33414e'), tall + .7, .9, .85 if random.random() < .5 else 0)
    for _ in range(min(9, int(room.area / 130) + 1)):
        w, h, x, y = random.uniform(1.4, 5.2), random.uniform(1.2, 3.2), random.uniform(-.8, .8) * a, random.uniform(-.8, .8) * b
        unit = rect(f, x - w, y - h, x + w, y + h)
        if inside.contains(unit):
            put(unit, tone * random.choice((.80, .92, 1.16, 1.3)), tall + random.uniform(1.4, 4.2), .2)


def flat(shape, tall, tone=None):
    tone = slate * random.uniform(.86, 1.12) + np.array([.014, 0, -.014], np.float32) * random.uniform(-1, 1) if tone is None else tone
    raise_up(shape, tall, tone)
    if shape.area > 90:
        furnish(shape, tall, tone)


def yard(shape):
    """院子：一半铺草种树，一半铺地"""
    if shape.is_empty or shape.area < 60:
        return
    if random.random() < .6:
        put(shape.buffer(-1), hexa('#5a7058'), 2.7, .03)
        for g in pieces(shape.buffer(-3)):
            x0, y0, x1, y1 = g.bounds
            for _ in range(int(g.area / 55)):
                p = Point(random.uniform(x0, x1), random.uniform(y0, y1))
                if g.contains(p):
                    trees.append((p.x, p.y, random.uniform(1.9, 3.4)))


def new_block(block):
    """新城的一个街区：围合、板楼、塔楼、缺一角的大楼，或者切成几栋"""
    f = axis(block)
    _, _, _, a, b = f
    put(block, hexa('#a5a7a7'), 2.9, .10)
    lot = block.buffer(-1.8)
    if lot.is_empty:
        return
    way = random.random()
    if lot.area < 520 or b < 13:
        for h in split(lot, 620, 1.3):
            flat(h, random.uniform(8, 15))
    elif way < .36 and b > 22:                                           # 围着院子
        inner = lot.buffer(-random.uniform(11, 15), join_style=2)
        ring = lot.difference(inner)
        cuts = [rect(f, x - 1.1, -b * 2, x + 1.1, b * 2) for x in np.linspace(-a, a, random.choice((3, 4, 5)))[1:-1]]
        for h in pieces(ring.difference(unary_union(cuts)) if cuts else ring, 40):
            flat(h, random.uniform(8, 16))
        yard(inner)
    elif way < .56 and b > 17:                                           # 一排排板楼
        n = max(2, round(2 * b / 25))
        wide = 2 * b / n
        for i in range(n):
            y = -b + wide * (i + .5)
            bar = rect(f, -a * random.uniform(.8, 1), y - wide * .31, a * random.uniform(.8, 1), y + wide * .31).intersection(lot)
            tall = random.uniform(10, 17)
            for h in pieces(bar, 60):
                flat(h, tall)
        yard(rect(f, -a * .7, -1.5, a * .7, 1.5).intersection(lot))
    elif way < .74 and b > 15:                                           # 裙楼上起塔楼，收两次
        flat(lot.buffer(-1), random.uniform(6, 9))
        x, y, w, h = random.uniform(-.35, .35) * a, random.uniform(-.2, .2) * b, min(a * .42, 20), min(b * .56, 16)
        tall = random.uniform(24, 36)
        for i, k in enumerate((1, .74, .42)):
            flat(rect(f, x - w * k, y - h * k, x + w * k, y + h * k).intersection(lot.buffer(-2)), tall + i * 3.4, slate * (1.05 + .07 * i))
    elif way < .90:                                                      # 缺一角
        sx, sy = random.choice((-1, 1)), random.choice((-1, 1))
        hole = rect(f, *sorted((sx * a * random.uniform(-.1, .3), sx * a * 1.2))[:1], *sorted((sy * b * random.uniform(-.2, .2), sy * b * 1.2))[:1], *sorted((sx * a * .1, sx * a * 1.2))[1:], *sorted((sy * b * .1, sy * b * 1.2))[1:])
        body = lot.difference(hole)
        tall = random.uniform(9, 15)
        for h in pieces(body, 60):
            for part in split(h, 2600, 1.):
                flat(part, tall + random.choice((0, 0, 3)))
        yard(lot.intersection(hole).buffer(-2))
    else:
        for h in split(lot, 760, 1.4):
            flat(h, random.uniform(7, 14))


def old_block(block, small):
    """老城的一个街区：挤在一起的坡屋顶，中间留小院"""
    inner = block.buffer(-21)
    shell = block.difference(inner) if not inner.is_empty and random.random() < .6 else block
    if shell is not block:
        yard(inner)
    for part in pieces(shell, 60):
        for h in split(part, small, .75):
            if h.area < 50 or random.random() < .03:
                continue
            tone = clay * random.uniform(.80, 1.16) + np.array([.02, 0, -.02], np.float32) * random.uniform(-1, 1)
            if random.random() < .16:                                    # 老城里也夹着青灰的平顶
                flat(h, random.uniform(7, 11))
                continue
            raise_up(h, random.uniform(5.5, 9.5), tone, random.uniform(.62, .85), 7)
            if h.area > 110 and random.random() < .5:                    # 烟囱
                p = h.representative_point()
                f = axis(h)
                x, y = random.uniform(-.4, .4) * f[3], random.uniform(-.4, .4) * f[4]
                put(rect(f, x - 1.1, y - 1.1, x + 1.1, y + 1.1).intersection(h), hexa('#b9ada0'), 15, .05)
                del p


for key, zone in zones.items():
    old = key in OLD
    small = {'rossetti': 640, 'saluzzo': 470, 'bellone': 400}.get(key, 1900)
    for part in pieces(zone.buffer(-7).difference(roads.buffer(2.6)).difference(keep), 140):
        for block in split(part, small * 9 if old else 7800, 4. if old else 5.5):
            block = block.buffer(-1.2)
            for g in pieces(block, 60):
                old_block(g, small) if old else new_block(g)

# 九座地标：料子浅一级，每层都镶一道浅边（官方图就是这样把地标挑出来的）
stone = hexa('#7f8a94')
for key, (levels, _) in LAND.items():
    manor = key in OLD
    for i, (shape, tall) in enumerate(levels):
        tone = hexa('#9a6e5b') * (1 + .06 * i) if manor and i == 0 else hexa('#93685c') if key == 'prison' and i == 0 else stone * (1 + .05 * i)
        if i == 0:
            put(shape.buffer(3.2), hexa('#aeb0ae'), 3.2, .1)
        if manor and i == 0:
            raise_up(shape, tall + 1, tone, .55, 6)
        else:
            raise_up(shape, tall + 2.4, tone)
            if shape.area > 700 and key not in ('theatre', 'tv'):
                furnish(shape, tall + 2.4, tone)
        put(shape.difference(shape.buffer(-1.5)), hexa('#d6cdbf'), tall + 3.8, .12)
# 剧场：一圈圈看台，一道道肋
got = crop(circle(1122, 755, 69, 45))
at, m = got
q = np.hypot((mx[at] - 1120) / 69, (my[at] - 753) / 45)
ang = np.arctan2((my[at] - 753) / 45, (mx[at] - 1120) / 69)
bowl = (m > .5) & (q > .34) & (q < .95)
height[at][bowl] = (9 + 9 * q + .9 * (np.sin(q * 46) > 0) - 1.6 * (np.abs(np.sin(ang * 14)) < .10))[bowl]
colour[at][bowl] = (stone * 1.02)[None] * (1 - .18 * (np.sin(q * 46) > 0) - .2 * (np.abs(np.sin(ang * 14)) < .10))[bowl][:, None]
pit = (m > .5) & (q <= .34)
height[at][pit], colour[at][pit], gloss[at][pit] = 8.5, hexa('#8d5a45'), .2
# 法院前的柱廊、电视塔的拉索
for x in np.arange(1312, 1474, 8.6):
    put(Point(x, 518).buffer(1.5), hexa('#d6cdbf'), 13, .1)
for i in range(8):
    t = i * math.pi / 4 + .3
    put(LineString([(1080 + 18 * math.cos(t), 1083 + 18 * math.sin(t)), (1080 + 50 * math.cos(t), 1083 + 50 * math.sin(t))]).buffer(.7), hexa('#c9c1b4'), 15, .3)

# 树：公园里一丛丛，新城大路两边一棵棵
busy = prep(solid.buffer(4))
for g in pieces(green.intersection(ground).buffer(-3)):
    x0, y0, x1, y1 = g.bounds
    for _ in range(int(g.area / 34)):
        p = Point(random.uniform(x0, x1), random.uniform(y0, y1))
        if g.contains(p) and not busy.contains(p) and noise is not None and math.sin(p.x * .061) + math.sin(p.y * .083 + 1) > -.5:
            trees.append((p.x, p.y, random.uniform(2.2, 4.6)))
walk = prep(new_side.buffer(-4))
for r in main + rings:
    for side in (-1, 1):
        off = r.parallel_offset(11.6, 'left' if side > 0 else 'right')
        for line in getattr(off, 'geoms', [off]):
            for s in np.arange(5, line.length, 11.5):
                p = line.interpolate(s + random.uniform(-1, 1))
                if walk.contains(p) and not busy.contains(p):
                    trees.append((p.x, p.y, random.uniform(1.8, 2.7)))
for x, y, r in trees:
    tree(x, y, r, 3.0, hexa('#4d6a4a') * random.uniform(.72, 1.3) + np.array([.03, .01, 0], np.float32) * random.uniform(-1, 1))
# 车和路灯
for r in main:
    s = random.uniform(5, 40)
    while s < r.length - 8:
        p, q = r.interpolate(s), r.interpolate(s + 1)
        d = np.array([q.x - p.x, q.y - p.y]); d /= max(np.hypot(*d), 1e-6)
        c = np.array([p.x, p.y]) + np.array([-d[1], d[0]]) * random.choice((-3.7, 3.7))
        car = Polygon([c + d * i * 2.5 + np.array([-d[1], d[0]]) * j * 1.15 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        if ground.contains(car):
            put(car, hexa(random.choice(('#d5d0c6', '#2b3036', '#8c3a30', '#9aa3ab', '#3b4a5c', '#c8bda4'))), 3.7 if not canal.contains(car) else 5.2, .7)
        s += random.expovariate(1 / 46) + 7
    for s in np.arange(12, r.length, 34):
        p = r.interpolate(s)
        if ground.contains(p):
            lamps.append((p.x, p.y))
spots = np.zeros((H // 4, W // 4), np.float32)
for x, y in lamps:
    cv2.circle(spots, (int((x - VIEW[0]) * K / 4), int((y - VIEW[1]) * K / 4)), max(1, round(1.7 * K / 4)), 1., -1)
spots = cv2.resize(blur(spots, 4.2 * K / 4) * 3.4, (W, H), interpolation=cv2.INTER_LINEAR)
print('树', len(trees), '路灯', len(lamps))

# ---------- 屋面、地面的纹 ----------
wave, mid, tiny = noise(60, 31), noise(11, 32), rng.standard_normal((H, W)).astype(np.float32)
speck = blur(tiny, 1.0); speck /= speck.std()
across = -np.sin(turn) * xx + np.cos(turn) * yy
flat_lines = np.sin(across * (2 * math.pi / (3.3 * K)) + mid * .8)                        # 平屋顶的卷材缝
along_ = np.cos(turn) * xx + np.sin(turn) * yy
tiles = np.sin(along_ * (2 * math.pi / (2.7 * K)))                                        # 瓦垄顺着坡往下
hatch = np.where(pitched > 0, tiles, flat_lines) * roof
paved = (height > 2.2) & (height < 3.4) & (roof == 0) & (gloss < .2)
dots = (np.sin(xx / K * 2 * math.pi / 4.4) * np.sin(yy / K * 2 * math.pi / 4.4) > .62).astype(np.float32) * paved
height = np.maximum(blur(height, .85), 0)
fine = height + hatch * np.where(pitched > 0, .16, .05).astype(np.float32) + speck * .045 + wave * .16 * (gloss < .9)

# 老城往东、往南渐渐没进纸里（官方图也是这样收的）
away = np.maximum((mx - 2395) / 190, (my - 1385) / 95 * (mx > 1385)) + wave * .10
away = np.clip(away, 0, 1)
away = away * away * (3 - 2 * away)
paper = hexa('#59626c')
height *= 1 - away
fine = fine * (1 - away) + (speck * .045 + wave * .16) * away
gloss *= 1 - away
glow *= 1 - away

low = lambda s: cv2.resize(blur(cv2.resize(height, (W // 4, H // 4), interpolation=cv2.INTER_AREA), s * K / 4), (W, H), interpolation=cv2.INTER_LINEAR)  # noqa: E731
sink4, sink12, sink34 = (np.clip(low(s) - height, 0, 14) for s in (2.4, 9, 30))
shade = np.clip(1 - sink4 * .085 - sink12 * .040 - sink34 * .022, .22, 1)
foot = np.clip(blur(cv2.dilate(height, np.ones((round(1.5 * K) | 1,) * 2, np.uint8)) - height, .8) / 3.2, 0, 1)      # 楼脚那道深线
flecks = np.clip(blur(rng.standard_normal((H, W)).astype(np.float32), .9) * 3.4 - 2.9, 0, 1)
colour = colour * (1 - away[..., None]) + paper * away[..., None]
colour *= (1 + hatch * (1 - away) * np.where(pitched > 0, .11, .055) + speck * .018 + mid * .020 + wave * .030)[..., None]
colour *= (1 - foot * .50 * (1 - away))[..., None] * (1 - flecks * .16)[..., None] * (1 - dots * .10)[..., None]
glow = blur(glow, .9 * K) + spots * (height < 5.5) * (1 - away) * .75
fine = fine.astype(np.float32)
gx, gy = cv2.Sobel(fine, cv2.CV_32F, 1, 0, ksize=3) / 8 * K, cv2.Sobel(fine, cv2.CV_32F, 0, 1, ksize=3) / 8 * K
down = lambda a: cv2.resize(a, (SIZE, H // FINE), interpolation=cv2.INTER_AREA)  # noqa: E731
gx, gy, height, colour, gloss, shade, glow = down(gx), down(gy), down(height), np.clip(down(colour), 0, 1), down(gloss), down(shade), down(glow)
length = np.sqrt(gx * gx + gy * gy + 1)
form = np.dstack([-gx / length * .5 + .5, -gy / length * .5 + .5, np.clip(height / TALL, 0, 1)])
stuff = np.dstack([gloss, shade, np.clip(glow, 0, 1)])

# ---------- 存 ----------
(OUT / 'img').mkdir(parents=True, exist_ok=True)
byte = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)  # noqa: E731
save = lambda name, a, **how: Image.fromarray(byte(a)).save(OUT / 'img' / name, **how)  # noqa: E731
save('city-colour.webp', colour, quality=86, method=4)
save('city-form.avif', form, quality=82, subsampling='4:4:4', speed=7)
half = lambda a, w: cv2.resize(a, (w, round(w * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)  # noqa: E731
save('city-stuff.webp', half(stuff, SIZE // 2), quality=86, method=4)

# 没有显卡时用：同一张城图，一份没点灯、一份全照着；页面用圆形的遮罩把亮的那份露出来
c2, f2, s2 = half(colour, 2000), half(form, 2000), half(stuff, 2000)
nx, ny = f2[..., 0] * 2 - 1, f2[..., 1] * 2 - 1
nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .04, 1))
own, ao = c2 ** 2, s2[..., 1:2]
hit = np.clip(nx * -.44 + ny * -.50 + nz * .74, 0, 1)[..., None]
cool = np.clip(nx * -.5 + ny * -.55 + nz * .55, 0, 1)[..., None]
tone_map = lambda c: np.sqrt(np.clip(c / (1 + c * .62), 0, 1))  # noqa: E731
night = own * np.array([.060, .092, .140]) * (.45 + .9 * cool) * ao
save('city-dark.webp', tone_map(night + np.array([1., .52, .2]) * s2[..., 2:3] ** 2 * .10), quality=80)
save('city-lit.webp', tone_map(night + own * np.array([1.18, .70, .33]) * hit * ao * .9), quality=80)

# 印在纸上的一份：只有墨线和淡淡的色块，折起来插在档案里
c3, f3, s3 = half(colour, 2400), half(form, 2400), half(stuff, 2400)
ink = np.clip(1 - f3[..., :2].mean(-1) * 0 - np.clip(np.hypot(f3[..., 0] - .5, f3[..., 1] - .5) * 2.1 - .16, 0, 1) * .82, 0, 1)
grey = c3 @ np.array([.3, .59, .11])
water = np.clip((s3[..., 0] - .75) * 4, 0, 1)
sheet = np.array([.862, .826, .752]) * (.80 + .28 * np.clip(grey / .62, 0, 1))[..., None]
sheet = sheet * (1 - water[..., None] * np.array([.36, .26, .16])) * (ink[..., None] * np.array([.86, .88, .92]) + np.array([.14, .12, .08]))
save('city-print.webp', sheet, quality=74, method=5)

# 区界：相邻两块共用的边只画一遍
BORDER = [[(820, 292), (835, 234), (668, 215), (640, 242), (528, 228), (516, 355), (590, 485), (820, 510)], [(820, 292), (808, 420), (820, 510), (850, 590), (875, 678)],
          [(820, 292), (1290, 312), (1340, 155), (1528, 182), (1520, 350), (1582, 358), (1545, 678), (1465, 680), (875, 678)], [(875, 678), (840, 700), (800, 948), (960, 925), (1303, 937)],
          [(1465, 680), (1303, 937), (1345, 1090), (1318, 1322), (810, 1248)], [(800, 948), (775, 920), (835, 1020), (810, 1248)], [(775, 920), (500, 885), (392, 975), (372, 1120), (450, 1252), (725, 1290), (810, 1248)],
          [(1600, 672), (1625, 480), (1640, 345), (1675, 290), (1735, 290), (1755, 180), (1900, 60), (2070, -20)], [(1590, 676), (1728, 681), (1752, 628), (2100, 668), (2470, 710)], [(1405, 1057), (1640, 1080), (1845, 1097), (1865, 1083), (2470, 1153)]]
(OUT / 'city.js').write_text('// 城图的画幅和区界，由 art/orgs/families/citymap.py 写，不手改。坐标是官方地图 2483×1484 的读数\n'
                             f'export const FRAME = {json.dumps(VIEW)}\nexport const BORDERS = {json.dumps(BORDER)}\n')
print('图', colour.shape, {f.name: f.stat().st_size // 1024 for f in (OUT / 'img').glob('city-*')})

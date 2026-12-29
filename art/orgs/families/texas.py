"""德克萨斯家族的标牌：照官方信物（references/orgs/families/道具_带框_德克萨斯的信物.png）复原。原图斜拍，左下约四分之一被人像挡住。
看得见的：平顶六边形细框；六根辐条；上、左上、右下、下四块实心尖角，右上一块只有框（左下对称，补成同样的框）；中间实心六边形上刻着五道尖头的划痕，交成一颗歪五角星。
用法：uv run --no-project --python 3.12 --with shapely --with numpy python -I art/orgs/families/texas.py → logo/texas.json"""
import json, math, pathlib
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
seen = {0: (43, 18), 1: (127, 7), 2: (178, 73), 3: (145, 150), 5: (10, 95)}          # 原图 183 像素上量的五个角
R, C = 92, 100
ideal = [(C + R * math.cos(math.radians(a)), C + R * math.sin(math.radians(a))) for a in (-120, -60, 0, 60, 120, 180)]
A = np.array([[*seen[i], 1] for i in seen], float); M = np.linalg.lstsq(A, np.array([ideal[i] for i in seen]), rcond=None)[0]
print('拉正后五个角差', np.abs(A @ M - [ideal[i] for i in seen]).max().round(1))
to = lambda p: tuple(np.array([*p, 1.]) @ M)
mid = lambda i: tuple((np.array(ideal[i]) + ideal[(i + 1) % 6]) / 2)
inner = [tuple(C + (np.array(p) - C) * .54) for p in ideal]
line = lambda *p: LineString(p).buffer(2.1, cap_style='flat', join_style='mitre')
parts = [Polygon(ideal).difference(Polygon(ideal).buffer(-4.4, join_style='mitre')), Polygon(inner)]
for i in range(6):
    parts.append(line(ideal[i], inner[i]))
    a, b, m = np.array(inner[i]), np.array(inner[(i + 1) % 6]), mid(i)
    if i in (1, 4): parts += [line(tuple(a), m), line(tuple(b), m)]                       # 右上、左下：只有框
    else: parts.append(Polygon([tuple(a + (b - a) * .10), m, tuple(b - (b - a) * .10)]).buffer(.6, join_style='mitre'))
def cut(a, b, w):
    a, b = np.array(to(a)), np.array(to(b)); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]); m = a + (b - a) * .45
    return Polygon([a, m + n * w, b, m - n * w])
star = unary_union([cut((87, 41), (111, 94), 4.6), cut((63, 76), (112, 66), 4.2), cut((127, 60), (87, 98), 4.4), cut((119, 105), (70, 76), 4.4), cut((89, 57), (84, 93), 3.8)])
gap = unary_union([LineString([inner[i], inner[(i + 1) % 6]]) for i in range(6)]).buffer(.9)
shape = unary_union(parts).difference(star).difference(gap)
d = ''
for g in getattr(shape, 'geoms', [shape]):
    if g.area < 3: continue
    for r in (g.exterior, *g.interiors): d += 'M' + 'L'.join('%.1f %.1f' % c for c in list(r.coords)[:-1]) + 'Z'
pathlib.Path(__file__).with_name('logo').joinpath('texas.json').write_text(json.dumps({'viewBox': [0, 0, 200, 200], 'd': d, 'remade': True}))

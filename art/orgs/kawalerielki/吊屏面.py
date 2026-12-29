"""档案那座吊屏的外壳，平面形状和倒角。尺寸就是网页里那套（1440×900、820×1180），写 _吊屏.json 给 吊屏.py 渲。
用法：uv run --no-project --python 3.12 --with numpy --with shapely --with mapbox_earcut python -I art/orgs/kawalerielki/吊屏面.py"""
import importlib.util, json, math, pathlib
from shapely import Polygon
H = pathlib.Path(__file__).parent; s = importlib.util.spec_from_file_location('bev', H / '倒角.py'); bev = importlib.util.module_from_spec(s); s.loader.exec_module(bev); solid = bev.solid
U = lambda P, W, HH: [((x - W / 2) / 100, (HH / 2 - y) / 100) for x, y in P]
def left(x, y, k=366, edge=358, deg=14, far=1500, mid=450):
    """左面那块斜着的板：网页里 rotateY(-14deg)、透视 1500、以右边沿为轴，这里算同一个投影"""
    d = edge - x; q = far / (far + math.sin(math.radians(deg)) * d); return k + ((edge - k) - math.cos(math.radians(deg)) * d) * q, mid + (y - mid) * q
def quad(x0, y0, x1, y1, f=lambda x, y: (x, y)): return [f(x0, y0), f(x1, y0), f(x1, y1), f(x0, y1)]
W, T = (1440, 900), (820, 1180); out = {}
def shell(outer, holes, size, b=.05): return solid(Polygon(U(outer, *size), [U(h, *size) for h in holes]), b, .8)
# 右面：正对着人
rib, scr = quad(374, 84, 1374, 146), quad(374, 156, 1366, 788)
out['wide'] = dict(right=shell([(362, 68), (1386, 80), (1370, 798), (362, 810)], [rib, scr], W), left=shell([(62, 96), (362, 68), (362, 810), (80, 776)], [quad(76, 86, 356, 140, left), quad(76, 158, 356, 790, left)], W),
  ribbons=[U(rib, *W), U(quad(76, 86, 356, 140, left), *W)], screens=[U(scr, *W), U(quad(76, 158, 356, 790, left), *W)], hang=[[(246, 78), (246, -40)], [(470, 70), (470, -40)], [(1264, 78), (1264, -40)]])
R = lambda x: (x)
rib, a, b = quad(52, 92, 768, 146), quad(58, 158, 762, 326), quad(58, 338, 762, 1070)
out['tall'] = dict(right=shell([(38, 78), (782, 78), (768, 1086), (52, 1086)], [rib, a, b], T), left=None, ribbons=[U(rib, *T)], screens=[U(a, *T), U(b, *T)], hang=[[(160, 80), (160, -40)], [(660, 80), (660, -40)]])
for k, size in (('wide', W), ('tall', T)): out[k]['hang'] = [U(h, *size) for h in out[k]['hang']]; out[k]['size'] = size
json.dump(out, open(H / '_吊屏.json', 'w')); print('写好 _吊屏.json')

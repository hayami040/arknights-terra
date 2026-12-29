"""把标志的平面图变成有倒角的厚片，写 _网格.json。倒角按一圈圈往里收着做，尖的地方自然收成一道脊，不会断。
用法：uv run --no-project --python 3.12 --with numpy --with shapely --with mapbox_earcut python -I art/orgs/kawalerielki/倒角.py"""
import json, pathlib
import numpy as np, mapbox_earcut as ear
from shapely import Polygon
from shapely.ops import unary_union
H = pathlib.Path(__file__).parent; N = 6
#           倒角宽、坡度（倒角每进去一份抬高几份）
BEV = dict(nearl=(.030, .9), union=(.030, 1.0), pinus=(.034, .8), armorless=(.034, 1.05), star=(.03, 1.))
def parts(rings, S, cx, cy):
    P = [Polygon([((x - cx) * S, -(y - cy) * S) for x, y in r]).buffer(0) for r in rings]; P = [q if q.geom_type == 'Polygon' else max(q.geoms, key=lambda g: g.area) for q in P]
    deep = [sum(q.contains(p.representative_point()) for j, q in enumerate(P) if j != i and q.area > p.area) for i, p in enumerate(P)]; o = []
    for i, p in enumerate(P):
        if deep[i] % 2: continue
        k = [q for j, q in enumerate(P) if deep[j] == deep[i] + 1 and p.contains(q.representative_point())]; g = p.difference(unary_union(k)) if k else p; o += [q for q in (g.geoms if g.geom_type != 'Polygon' else [g]) if q.area > 1e-5]
    return o, [q for i, q in enumerate(P) if deep[i] % 2]
def polys(g): return [] if g.is_empty else [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > 1e-7]
def fill(poly, zof, V, F):
    rings = [np.array(r.coords)[:-1] for r in (poly.exterior, *poly.interiors)]; v = np.vstack(rings); ends = np.cumsum([len(r) for r in rings]).astype(np.uint32); t = ear.triangulate_float64(v, ends).reshape(-1, 3); b = len(V)
    V += [(x, y, zof(x, y)) for x, y in v]
    for a, c, d in t: s = (v[c] - v[a])[0] * (v[d] - v[a])[1] - (v[c] - v[a])[1] * (v[d] - v[a])[0]; F.append([b + int(q) for q in ((a, c, d) if s > 0 else (a, d, c))])
def solid(p, bev, slope):
    V, F = [], []; levels = [p]
    for k in range(1, N + 1): levels.append(p.buffer(-bev * k / N, join_style='mitre', mitre_limit=8))
    for k in range(N):
        a, b = levels[k], levels[k + 1]; z0, z1 = bev * slope * k / N, bev * slope * (k + 1) / N; inner = {(round(x, 7), round(y, 7)) for q in polys(b) for r in (q.exterior, *q.interiors) for x, y in r.coords}
        for q in polys(a.difference(b)): fill(q, lambda x, y: z1 if (round(x, 7), round(y, 7)) in inner else z0, V, F)
    for q in polys(levels[N]): fill(q, lambda x, y: bev * slope, V, F)
    front = len(F)
    for r in (p.exterior, *p.interiors):                                     # 侧壁，往后一个单位厚，用的时候再缩
        c = list(r.coords)
        for (x1, y1), (x2, y2) in zip(c, c[1:]): b = len(V); V += [(x1, y1, 0), (x2, y2, 0), (x2, y2, -1), (x1, y1, -1)]; F.append([b, b + 3, b + 2, b + 1])
    c = p.centroid; return dict(v=[[round(float(q), 5) for q in u] for u in V], f=F, front=front, area=p.area, at=[c.x, c.y])
if __name__ == '__main__':
    D = json.load(open(H / '标志.json'))
    out = {}
    for key, (bev, slope) in BEV.items():
        x, y, w, h = D[key]['box']; S = 2.1 / max(w, h); solids, holes = parts(D[key]['rings'], S, x + w / 2, y + h / 2)
        out[key] = dict(solids=[solid(p, bev, slope) for p in solids], holes=[solid(p.buffer(.006), .006, .5) for p in holes] if key == 'pinus' else []); print(key, len(solids), '片', sum(len(s['f']) for s in out[key]['solids']), '面')
    json.dump(out, open(H / '_网格.json', 'w'))

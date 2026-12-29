"""搭城的公用工具。一座城 = 一个文件 city_<代号>.py，里面写：
  MAT = {'材质名': ('#颜色', 粗糙 0~1, 自发光 0 或 1~4)}     没列的材质会报错
  def build(m): …往 m 里堆东西…
坐标：整座城的半径是 1，+X 东，+Y 北，Z 朝上，观众在南边斜上方往下看；地面 z=0，底座往下埋到 -0.3。"""
import math, random

class M:
    """按材质攒面，最后一种材质出一个网格"""
    def __init__(s): s.d = {}
    def add(s, k, v, f): V, F = s.d.setdefault(k, ([], [])); n = len(V); V += v; F += [tuple(i + n for i in q) for q in f]
    def prism(s, k, pts, z0, z1, taper=1.0, c=None):
        """任意多边形（逆时针）拉高；taper 是顶面缩放"""
        n = len(pts); c = c or (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n); s.add(k, [(x, y, z0) for x, y in pts] + [(c[0] + (x - c[0]) * taper, c[1] + (y - c[1]) * taper, z1) for x, y in pts], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    def box(s, k, x, y, z0, w, d, h, a=0, taper=1.0):
        """中心 (x,y)、底 z0、宽 w 深 d 高 h、转 a 弧度"""
        ca, sa = math.cos(a), math.sin(a); s.prism(k, [(x + ca * i * w / 2 - sa * j * d / 2, y + sa * i * w / 2 + ca * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z0, z0 + h, taper)
    def beam(s, k, p, q, w, h):
        """从 p 到 q 的一根方梁，(x,y,z) 是底面中线，两头可以不一样高：水渠、桥、斜撑都用它"""
        dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * w / 2, dx / L * w / 2
        if L < 1e-6 or math.hypot(dx, dy) < 1e-4: nx, ny = w / 2, 0
        v = [(p[0] - nx, p[1] - ny, p[2]), (q[0] - nx, q[1] - ny, q[2]), (q[0] + nx, q[1] + ny, q[2]), (p[0] + nx, p[1] + ny, p[2])]; s.add(k, v + [(x, y, z + h) for x, y, z in v], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)])
    def wall(s, k, pts, z0, h, t):
        """沿多边形的一圈墙，t 是墙厚占半径的比例"""
        n = len(pts); cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n; inn = [(cx + (x - cx) * (1 - t), cy + (y - cy) * (1 - t)) for x, y in pts]
        for i in range(n): j = (i + 1) % n; s.prism(k, [pts[i], pts[j], inn[j], inn[i]], z0, z0 + h)
    def roof(s, k, x, y, z, w, d, h, a=0, ridge=.55, lift=.12):
        """中式屋顶：四角翘起来的歇山/庑殿。w、d 含出檐，ridge 是屋脊长度占宽度的比例，lift 是四角翘起占高度的比例"""
        ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); e = lift * h; W, D = w / 2, d / 2; r = W * ridge; mw, md = W * .56 + r * .30, D * .46
        v = [T(-W, -D, z + e), T(0, -D, z), T(W, -D, z + e), T(W, 0, z), T(W, D, z + e), T(0, D, z), T(-W, D, z + e), T(-W, 0, z)] + [T(-mw, -md, z + h * .42), T(mw, -md, z + h * .42), T(mw, md, z + h * .42), T(-mw, md, z + h * .42)] + [T(-r, 0, z + h), T(r, 0, z + h)]
        s.add(k, v, [(0, 1, 8), (1, 9, 8), (1, 2, 9), (2, 3, 9), (3, 10, 9), (3, 4, 10), (4, 5, 10), (5, 11, 10), (5, 6, 11), (6, 7, 11), (7, 8, 11), (7, 0, 8), (8, 9, 13, 12), (10, 11, 12, 13), (9, 10, 13), (11, 8, 12), (7, 6, 5, 4, 3, 2, 1, 0)])

poly = lambda n, r, a=0, x=0, y=0: [(x + r * math.cos(a + i * 2 * math.pi / n), y + r * math.sin(a + i * 2 * math.pi / n)) for i in range(n)]
def inside(p, pts):
    c = False; n = len(pts)
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1: c = not c
    return c

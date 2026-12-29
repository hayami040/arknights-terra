"""黑像陶小画的画图工具：先放后面的块，再放前面的块；前面的块自动在后面的块上让出一道缝。
画布 440×250，y 向下，地平线 y=238。所有曲线都摊成很密的折线，交出去的只有 M / L / Z。"""
import math, re
from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString, Point, box, GeometryCollection
from shapely.ops import unary_union
from shapely import affinity as af

GROUND = 238
MITRE = dict(join_style=2, mitre_limit=2.2)


# ---------- 写法：SVG 的 M L H V Q C A Z（全用绝对坐标）摊成点 ----------
def _arc(x1, y1, rx, ry, phi, large, sweep, x2, y2):
    if (x1, y1) == (x2, y2): return []
    p = math.radians(phi); c, s = math.cos(p), math.sin(p)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    xp, yp = c * dx + s * dy, -s * dx + c * dy
    lam = (xp / rx) ** 2 + (yp / ry) ** 2
    if lam > 1: rx *= math.sqrt(lam); ry *= math.sqrt(lam)
    n = max(0, (rx * ry) ** 2 - (rx * yp) ** 2 - (ry * xp) ** 2); d = (rx * yp) ** 2 + (ry * xp) ** 2
    k = (-1 if large == sweep else 1) * math.sqrt(n / d)
    cxp, cyp = k * rx * yp / ry, -k * ry * xp / rx
    cx, cy = c * cxp - s * cyp + (x1 + x2) / 2, s * cxp + c * cyp + (y1 + y2) / 2
    a1 = math.atan2((yp - cyp) / ry, (xp - cxp) / rx); a2 = math.atan2((-yp - cyp) / ry, (-xp - cxp) / rx)
    da = a2 - a1
    if sweep and da < 0: da += 2 * math.pi
    if not sweep and da > 0: da -= 2 * math.pi
    steps = max(12, int(abs(da) * max(rx, ry) / 1.6))
    return [(cx + c * rx * math.cos(a1 + da * i / steps) - s * ry * math.sin(a1 + da * i / steps),
             cy + s * rx * math.cos(a1 + da * i / steps) + c * ry * math.sin(a1 + da * i / steps)) for i in range(1, steps + 1)]


def flat(d):
    """路径字符串 → [(点列, 是否闭合)]"""
    toks = re.findall(r'[MLHVQCAZ]|-?\d*\.?\d+(?:e-?\d+)?', d)
    out, cur, i, cmd = [], [], 0, None
    def num(n):
        nonlocal i
        v = [float(t) for t in toks[i:i + n]]; i += n; return v
    while i < len(toks):
        if toks[i].isalpha(): cmd = toks[i]; i += 1
        if cmd == 'Z':
            out.append((cur, True)); cur = []; continue
        if cmd == 'M':
            if cur: out.append((cur, False))
            cur = [tuple(num(2))]; cmd = 'L'; continue
        x, y = cur[-1]
        if cmd == 'L': cur.append(tuple(num(2)))
        elif cmd == 'H': cur.append((num(1)[0], y))
        elif cmd == 'V': cur.append((x, num(1)[0]))
        elif cmd == 'Q':
            a, b, u, v = num(4); n = max(14, int((math.dist((x, y), (a, b)) + math.dist((a, b), (u, v))) / 2))
            cur += [((1 - t) ** 2 * x + 2 * t * (1 - t) * a + t * t * u, (1 - t) ** 2 * y + 2 * t * (1 - t) * b + t * t * v) for t in (k / n for k in range(1, n + 1))]
        elif cmd == 'C':
            a, b, e, f, u, v = num(6); n = max(16, int((math.dist((x, y), (a, b)) + math.dist((a, b), (e, f)) + math.dist((e, f), (u, v))) / 2))
            cur += [((1 - t) ** 3 * x + 3 * t * (1 - t) ** 2 * a + 3 * t * t * (1 - t) * e + t ** 3 * u,
                     (1 - t) ** 3 * y + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * f + t ** 3 * v) for t in (k / n for k in range(1, n + 1))]
        elif cmd == 'A':
            rx, ry, phi, large, sweep, u, v = num(7); cur += _arc(x, y, rx, ry, phi, int(large), int(sweep), u, v)
    if cur: out.append((cur, False))
    return out


# ---------- 形 ----------
def P(d):
    """闭合的面。字符串按路径写，也可以直接给一串点"""
    if isinstance(d, str): g = unary_union([Polygon(p).buffer(0) for p, _ in flat(d)])
    else: g = Polygon(d).buffer(0)
    return g


def L(d):
    """线。字符串按路径写，也可以直接给一串点"""
    if isinstance(d, str): return MultiLineString([p + ([p[0]] if z else []) for p, z in flat(d)])
    return LineString(d)


def pts(d): return flat(d)[0][0]
def C(x, y, r): return Point(x, y).buffer(r, quad_segs=max(8, int(r * 1.1)))
def ring(x, y, r): return C(x, y, r).exterior
def E(x, y, rx, ry, a=0): return af.translate(af.rotate(af.scale(Point(0, 0).buffer(1, quad_segs=24), rx, ry, origin=(0, 0)), a, origin=(0, 0)), x, y)
def R(x, y, w, h): return box(x, y, x + w, y + h)
def strip(line, w, cap=2):
    """沿一条线的等宽带子；cap 2 = 齐头"""
    g = L(line) if isinstance(line, (str, list)) else line
    return g.buffer(w / 2, cap_style=cap, **MITRE)
def rot(g, a, o=(0, 0)): return af.rotate(g, a, origin=o)      # 屏幕上顺时针为正
def move(g, x, y): return af.translate(g, x, y)
def zoom(g, sx, sy=None, o=(0, 0)): return af.scale(g, sx, sx if sy is None else sy, origin=o)
def flip(g, x=220): return af.scale(g, -1, 1, origin=(x, 0))
def U(*g): return unary_union([x for y in g for x in (y if isinstance(y, (list, tuple)) else [y])])


def along(line, n=None, step=None):
    """沿线等距取点，返回 (x, y, 方向角度)"""
    g = line if isinstance(line, LineString) else LineString(pts(line) if isinstance(line, str) else line)
    n = n or max(2, int(g.length / step)); out = []
    for i in range(n):
        s = g.length * i / (n - 1); p = g.interpolate(s); a = g.interpolate(max(0, s - .5)); b = g.interpolate(min(g.length, s + .5))
        out.append((p.x, p.y, math.degrees(math.atan2(b.y - a.y, b.x - a.x))))
    return out


def taper(line, w0, w1, mid=None, n=60):
    """两头粗细不同的带子"""
    a = along(line, n); left, right = [], []
    for i, (x, y, d) in enumerate(a):
        t = i / (n - 1)
        w = w0 + (w1 - w0) * t if mid is None else (w0 * (1 - 2 * t) + mid * 2 * t if t < .5 else mid * (2 - 2 * t) + w1 * (2 * t - 1))
        nx, ny = -math.sin(math.radians(d)) * w / 2, math.cos(math.radians(d)) * w / 2
        left.append((x + nx, y + ny)); right.append((x - nx, y - ny))
    return P(left + right[::-1])


def between(a, b, ts, n=60, t0=0, t1=1):
    """两条线之间按比例插出的线（船板、衣褶都顺着形体走）"""
    A, B = along(a, n), along(b, n); i0, i1 = int(t0 * (n - 1)), int(t1 * (n - 1)) + 1
    return [LineString([(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in list(zip(A, B))[i0:i1]]) for t in ts]


def rays(x, y, r0, r1, a0, a1, n):
    return [LineString([(x + r0 * math.cos(math.radians(a)), y + r0 * math.sin(math.radians(a))), (x + r1 * math.cos(math.radians(a)), y + r1 * math.sin(math.radians(a)))])
            for a in (a0 + (a1 - a0) * i / max(1, n - 1) for i in range(n))]


def zig(x0, x1, y0, y1, n):
    """锯齿线，n 个尖"""
    s = (x1 - x0) / n
    return LineString([q for i in range(n) for q in ((x0 + i * s, y1), (x0 + (i + .5) * s, y0))] + [(x1, y1)])


def key(x0, x1, y0, y1, n, w=None):
    """一格一格的回纹钩：每格一条独立的刻线，钩朝右"""
    s = (x1 - x0) / n; h = y1 - y0
    return [LineString([(x0 + i * s, y1), (x0 + i * s, y0), (x0 + (i + .72) * s, y0), (x0 + (i + .72) * s, y0 + h * .66), (x0 + (i + .36) * s, y0 + h * .66)]) for i in range(n)]


def leaf(x, y, a, l, w):
    """月桂叶：两头尖，朝 a 度方向长出去"""
    return move(rot(P(f'M0 0 C{l*.22} {-w*.62} {l*.62} {-w*.62} {l} 0 C{l*.62} {w*.62} {l*.22} {w*.62} 0 0 Z'), a), x, y)


# ---------- 一幅 ----------
def _polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    return [q for p in getattr(g, 'geoms', []) for q in _polys(p)]


def _lines(g):
    if g.is_empty: return []
    if isinstance(g, LineString): return [g] if g.length > 4 else []
    if g.geom_type == 'LinearRing': return [LineString(g.coords)]
    return [q for p in getattr(g, 'geoms', []) for q in _lines(p)]


class Fig:
    def __init__(self, gap=2.8, w=2.4): self.gap, self.w, self.black, self.cuts, self.reds = gap, w, [], [], []

    def put(self, g, *cuts, gap=None, w=None):
        """放一块在最前面：先在已有的块和刻线上让出一道缝"""
        k = g.buffer(self.gap if gap is None else gap, **MITRE)
        self.black = [b.difference(k) for b in self.black]
        self.cuts = [(cw, c.difference(k)) for cw, c in self.cuts]
        self.reds = [r.difference(k) for r in self.reds]
        self.black.append(g); self.cut(*cuts, inside=g, w=w)
        return g

    def under(self, g, *cuts, gap=None, w=None):
        """塞在所有东西后面"""
        g = g.difference(U(self.black).buffer(self.gap if gap is None else gap, **MITRE))
        self.black.insert(0, g); self.cut(*cuts, inside=g, w=w)
        return g

    def cut(self, *lines, inside=None, w=None):
        inside = U(self.black) if inside is None else inside
        for c in lines:
            for q in (c if isinstance(c, (list, tuple)) and c and not isinstance(c[0], tuple) else [c]):
                q = L(q) if isinstance(q, (str, list)) else q
                self.cuts.append((w or self.w, q.intersection(inside)))

    def hole(self, g, gap=0):
        g = g.buffer(gap, **MITRE) if gap else g
        self.black = [b.difference(g) for b in self.black]; self.cuts = [(w, c.difference(g)) for w, c in self.cuts]

    def clear(self, g):
        """擦掉这一块里已有的刻线，好在上面刻别的"""
        self.cuts = [(w, c.difference(g)) for w, c in self.cuts]

    def red(self, g): self.reds.append(g)

    def out(self):
        def ring_d(r):
            c = [(round(x, 1), round(y, 1)) for x, y in r.coords[:-1]]
            c = [p for i, p in enumerate(c) if p != c[i - 1]]
            return 'M' + 'L'.join(f'{x:g} {y:g}' for x, y in c) + 'Z'
        def area(gs, keep=12):
            g = U(gs).buffer(-.45, **MITRE).buffer(.45, **MITRE).simplify(.06)
            return ''.join(ring_d(r) for p in _polys(g) if p.area > keep for r in [p.exterior, *[h for h in p.interiors if Polygon(h).area > 1]])
        page = box(6, 6, 434, GROUND)
        self.black = [b.intersection(page) for b in self.black]
        black = U(self.black)
        cuts = []
        for w, c in self.cuts:
            c = c.intersection(page).simplify(.06); ls = _lines(c)
            if ls: cuts.append([w, ''.join('M' + 'L'.join(f'{round(x, 1):g} {round(y, 1):g}' for x, y in l.coords) for l in ls)])
        red = area([r.intersection(black) for r in self.reds]) if self.reds else ''
        return dict(black=area(self.black), cut=cuts, red=red), black.bounds

"""海图的数据：近景海底的真实高度切成等高线，近景那座城的每栋楼、每条路、信标塔，写成网页显卡直接用的几份二进制。
用法：tools/site/orgs/milliarium_chart.sh [预览图路径]
出 site/orgs/milliarium/img/ 里的
  chart.bin   线段，每段 16 字节，先后按 plan.parts 分段（细等高线、粗等高线、城、塔、尘、尘罩）
  city.bin    楼的体块，每块 24 字节：四个角、底、顶、多亮、点亮的先后
  sea.bin     海底的高度网，n×n 个 int16，用来挡住山背后的线、给山上色
  chart.json  各有多少、怎么换算
坐标：城的圆盘中心是原点，盘的半径是 1，往右、往下为正。高度也按盘的半径算，盘面是 0。"""
import json, math, os, pathlib, sys
import contourpy, cv2, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(os.environ.get('SITE_COPY', ROOT / 'site')) / 'orgs/milliarium/img'          # 在工作副本里试的时候把 SITE_COPY 指过去
sys.path[:0] = [str(ROOT / 'art/near/common'), str(ROOT / 'art/near/aegir')]
import citykit
import city_milliarium as city

UNIT = 10000                       # 坐标存成整数，除以它才是真的
CX, CY, DISC, FAR = 742., 696.5, 20., 1.47
FINE, EVERY = .35, 4               # 细等高线隔多高一条（近景的单位）；每几条一条粗的
# 海底做成台阶（照《生路》片子 0:46 起那一段）：粗线是每一级的边，底下一面竖直的青壁；细线贴在踏面上。踏面是平的，山前山后才挡得准
SOFTEN = 2.6                       # 海底先抹平多少格：小了线会碎，大了沟就没了
B = (city.B[0], -city.B[1])        # 圆广场：推进停在那里，城从那里亮起
T = (city.T[0], -city.T[1])
LAND, RIDGE, CITY, TOWER, DUST, DOME = range(6)
groups = {kind: [] for kind in range(6)}
smooth = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def line(points, height, bright, wide, kind, keep=None, late=None):
    """一条折线。bright 亮度、wide 线宽都是 0～1，可以一点一个；keep 是哪几段要"""
    p = np.asarray(points, float)
    n = len(p)
    height, bright, wide = (np.broadcast_to(np.asarray(v, float), n) for v in (height, bright, wide))
    if late is None:
        r = np.hypot(p[:, 0], p[:, 1])
        late = (r - 1) / (FAR - 1) if kind in (LAND, RIDGE) else np.hypot(p[:, 0] - B[0], p[:, 1] - B[1]) / 1.75
    late = np.broadcast_to(np.asarray(late, float), n)
    a, b = np.s_[:-1], np.s_[1:]
    seg = np.c_[p[a], height[a], p[b], height[b], (bright[a] + bright[b]) / 2, (wide[a] + wide[b]) / 2, np.full(n - 1, kind), np.clip(late[a], 0, 1)]
    on = seg[:, 6] > .02
    if keep is not None: on &= np.asarray(keep)[a] & np.asarray(keep)[b]
    groups[kind].append(seg[on])


# ---------- 海底 ----------
z = np.load(ROOT / 'out/near/aegir/ground.npz')
H, X0, Y0, res = z['H'].astype(np.float32), float(z['X0']), float(z['Y0']), float(z['res'])
i0, j0, reach = int((CY - Y0) / res), int((CX - X0) / res), int(DISC * FAR / res) + 24
floor = float(np.median(H[i0 - 60:i0 + 60, j0 - 60:j0 + 60]))
h = cv2.GaussianBlur(H, (0, 0), SOFTEN)[i0 - reach:i0 + reach, j0 - reach:j0 + reach]
u = ((np.arange(j0 - reach, j0 + reach) * res + X0) - CX) / DISC
v = ((np.arange(i0 - reach, i0 + reach) * res + Y0) - CY) / DISC
gy, gx = np.gradient(h, res)
slope = np.hypot(gx, gy)
light = (-.45 * gx - .75 * gy) / np.sqrt(1 + slope ** 2)                     # 光从城里照出去：朝着城的坡亮
U, V = np.meshgrid(u, v)
R_ = np.hypot(U, V)
toward = -(gx * U + gy * V) / np.maximum(R_, .01) / np.sqrt(1 + slope ** 2)
lit = np.clip(.5 - .5 * toward, 0, 1)                                       # 朝城的那一面是 1，背着的是 0
wander = cv2.GaussianBlur(np.random.default_rng(3).normal(size=h.shape).astype(np.float32), (0, 0), 22)
wander = wander / wander.std()                                              # 线有粗有细，像官方图里那样


def sample(field, p):
    """一批点上各是多少，格子之间按直线插"""
    x, y = np.clip((p[:, 0] - u[0]) / (u[1] - u[0]), 0, len(u) - 1.001), np.clip((p[:, 1] - v[0]) / (v[1] - v[0]), 0, len(v) - 1.001)
    i, j = y.astype(int), x.astype(int)
    a, b = y - i, x - j
    return (field[i, j] * (1 - b) + field[i, j + 1] * b) * (1 - a) + (field[i + 1, j] * (1 - b) + field[i + 1, j + 1] * b) * a


def even(p, step):
    """按差不多等距重新取点，首尾不动"""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = max(2, int(s[-1] / step) + 1)
    q = np.linspace(0, s[-1], n)
    return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]


tracer = contourpy.contour_generator(u, v, h, line_type=contourpy.LineType.Separate)
low = floor + .12
STAIR = FINE * EVERY
tread = lambda e: np.where(e < low + STAIR, 0, (low - floor + STAIR * np.floor((e - low) / STAIR + 1e-4)) / DISC)          # 这个高度落在哪一级上
levels = [(low + k * FINE, k % EVERY == 0 and k > 0) for k in range(int((h.max() - low) / FINE) + 1)] + [(floor + e, False) for e in (.015, .05, .2, .28, .38)]
for level, thick in levels:
    for p in tracer.lines(level):
        length = np.hypot(*np.diff(p, axis=0).T).sum()
        if length < (.16 if thick else .11): continue
        p = even(p, .0085)
        d = np.hypot(p[:, 0], p[:, 1])
        s, l, w = sample(slope, p), sample(lit, p), sample(wander, p)
        edge = (1 - smooth(d, FAR - .20, FAR - .012)) * smooth(d, 1.045, 1.10)
        calm = (.34 + .66 * smooth(s, .06, .9)) * (1 - .38 * smooth(s, 1.3, 3.2))          # 平的地方淡，陡的地方亮；太陡的地方线挤成一把，再收一点
        near = smooth(p[:, 1], .55, 1.15)                                     # 近处那几座山朝着人，也要看得见线
        gain = edge * calm * (.42 + .58 * np.maximum(l, .75 * near)) * np.clip(1 + .22 * w, .5, 1.5)
        up = float(tread(level))
        if thick: line(p, up, np.clip(gain * 1.15 + .10 * edge, 0, 1), np.clip(.34 + .26 * l + .14 * w, .12, 1), RIDGE)
        else: line(p, up, np.clip(gain * .62, 0, 1), np.clip(.10 + .10 * w + .10 * l, 0, .4), LAND)

# 高度网：挡线和上色用。盘的里头压到盘面底下，免得挡住城
N = 320
g = np.linspace(-FAR, FAR, N)
P = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)
sea = tread(sample(h, P))
np.clip(np.round(sea * UNIT), -32767, 32767).astype('<i2').tofile(OUT / 'sea.bin')

# ---------- 城：楼 ----------
blocks = []


def quad(q, z0, z1, warm):
    (x, y) = np.mean(q, 0)
    blocks.append([*(c for px, py in q for c in (px, -py)), z0, z1, warm, math.hypot(x - B[0], -y - B[1]) / 1.75])


def outline(ring, z0, z1, warm, tall):
    """一栋楼的棱：屋顶一圈亮，朝人的竖棱淡"""
    top = [(x, -y) for x, y in ring]
    line(top + top[:1], z1, .20 + .55 * warm + .15 * tall, .06 + .16 * warm + .12 * tall, CITY)
    if z1 - z0 < .012: return
    for (x, y) in top:
        line([(x, y), (x, y)], [z0, z1], .10 + .30 * warm + .22 * tall, .04 + .1 * tall, CITY)


heat = lambda x, y: .05 + .95 * min(1, 1.45 * city.heart(x, y)) ** 1.15
real_block, real_terrace = city.block, city.terrace


def block(m, r, q, z, h, *rest, **more):
    x, y = np.mean([p[:2] for p in q], 0)
    warm, tall = heat(x, y), float(np.clip((z + h - .05) / .07, 0, 1))
    quad(q, z, z + h, max(warm, tall * .7))
    outline(q, z, z + h, warm, tall)
    return real_block(m, r, q, z, h, *rest, **more)


def terrace(m, r, A, O, z, h, *rest):
    n = len(A)
    x, y = np.mean([*A, *O], 0)
    warm = heat(x, y)
    for i in range(n - 1): quad([A[i], A[i + 1], O[i + 1], O[i]], z, z + h, warm)
    outline([*A, *O[::-1]], z, z + h, warm, 0)
    return real_terrace(m, r, A, O, z, h, *rest)


city.block, city.terrace = block, terrace
city.build(citykit.M())

# ---------- 城：路、直路、盘边、斗智场、港口 ----------
turn = np.linspace(0, 2 * math.pi, 361)
ring = lambda q, c=(0, 0), step=1, squash=1.: np.stack([c[0] + q * np.cos(turn[::step]), c[1] + q * squash * np.sin(turn[::step])], 1)
road = city.G + .010
for points, wide, grade, closed in city.roads():
    p = np.array(list(points) + (list(points[:1]) if closed else []))
    p = np.c_[p[:, 0], -p[:, 1]]
    p = np.r_[p[:-1:2], p[-1:]]
    warm = np.array([heat(x, -y) for x, y in p])
    line(p, road, np.clip((.50, .68, .86, 1.)[grade] * (.52 + .52 * warm), 0, 1), np.clip((.20, .36, .62, .92)[grade] * (.75 + .35 * warm), 0, 1), CITY)
axis = [((.03, -.07), B), ((B[0] + .055, B[1] + .055), (.69, .67))]
for (a, b) in axis:
    a, b = np.array(a), np.array(b)
    side = np.array([-(b - a)[1], (b - a)[0]]) / np.hypot(*(b - a)) * .0085
    for k in (-1, 1): line(even(np.array([a + side * k, b + side * k]), .02), road, .9, .5, CITY)
line(ring(1), .046, 1, 1, CITY)
line(ring(.975), .046, .55, .25, CITY)
line(ring(1.012), 0, .45, .3, CITY)
for i in range(120):                                                      # 外墙的竖肋
    a = i * math.pi / 60
    line([(math.cos(a), math.sin(a))] * 2, [.046, -.02], .34, .12, CITY)
for q, a in ((.120, .8), (.107, .5), (.091, .5), (.075, .45), (.058, .8)):  # 斗智场一层层的看台
    line(ring(q, (city.AR[0], -city.AR[1]), 6, .095 / .120), .03 + .055 * (q - .05) / .07, a, .3, CITY)
for i in range(8):                                                        # 港口的八个城闸
    a = math.radians(45 - (i - 3.5) * 3.55)
    for d in (-.8, .8): line([(q * math.cos(a + math.radians(d)), q * math.sin(a + math.radians(d))) for q in (.86, .97)], .034, .7, .3, CITY)
for q, a in ((.070, .95), (.052, .35)): line(ring(q, B, 9), road, a, .5, CITY)

# ---------- 信标塔：高度乘过，斜着看才立得住 ----------
K = np.array([(.0, .100), (.02, .066), (.05, .0465), (.105, .044), (.16, .043), (.18, .041), (.20, .0375), (.216, .029), (.245, .0200), (.275, .0165), (.300, .0140), (.322, .0100), (.345, .0040), (.37, 0)])
wide_at = lambda zz: np.interp(zz, K[:, 0], K[:, 1])
for a in np.arange(6) * math.pi / 3 + .26:                                # 六片翅：外沿一道亮的，里沿一道细的，中间一格格横的
    z_ = np.linspace(0, .37, 60)
    for k, bright, w in ((1, 1, .62), (.60, .45, .2)):
        r = wide_at(z_) * k
        line(np.stack([T[0] + r * math.cos(a), T[1] + r * math.sin(a)], 1), z_, bright, w, TOWER, late=.34 + .5 * z_ / .37)
    for zz in np.arange(.03, .18, .012):
        r = wide_at(zz)
        line([(T[0] + r * k * math.cos(a), T[1] + r * k * math.sin(a)) for k in (.6, 1)], zz, .5, .15, TOWER, late=.34 + .5 * zz / .37)
    for off, w in ((.5, .3), (.36, .15), (.64, .15)):
        b = a + math.pi / 3 * off
        z_ = np.linspace(.03, .182, 16)
        r = wide_at(z_) * .62
        line(np.stack([T[0] + r * math.cos(b), T[1] + r * math.sin(b)], 1), z_, .42, w, TOWER, late=.34 + .5 * z_ / .37)
for zz, r, a in ((.035, .054, .7), (.07, .0455, .3), (.105, .044, .55), (.14, .0435, .3), (.183, .0455, 1), (.187, .0475, .6), (.191, .0475, 1), (.212, .031, .7), (.228, .0255, .4), (.244, .021, .7), (.260, .0185, .4), (.276, .017, .6), (.3, .0145, .4)):
    line(ring(r, T, 6), zz, a, .45, TOWER, late=.34 + .5 * zz / .37)
for r, zz, a, w in ((.105, .03, .9, .55), (.112, .055, .7, .3), (.135, .03, .6, .3), (.145, .045, .75, .4), (.168, .03, .95, .55), (.176, .03, .4, .2)): line(ring(r, T, 4), zz, a, w, CITY)
for i in range(48):                                                       # 塔脚广场的放射缝
    a = i * math.pi / 24
    line([(T[0] + q * math.cos(a), T[1] + q * math.sin(a)) for q in (.112, .135)], .03, .5, .1, CITY)

# ---------- 尘：海图上空一层细粒 ----------
r = np.random.default_rng(5)
n = 2600
a, q = r.uniform(0, 2 * math.pi, n), r.uniform(0, 1, n) ** .5 * FAR
up = r.uniform(0, 1, n) ** 1.6 * .42 * np.sqrt(np.maximum(0, 1 - (q / FAR) ** 2))
x, y = q * np.cos(a), q * np.sin(a)
groups[DUST].append(np.c_[x, y, up, x + .0010, y, up, r.uniform(.12, .85, n) ** 1.8, .1 + .55 * r.uniform(size=n) ** 5, np.full(n, DUST), r.uniform(size=n)])

# ---------- 尘罩：照官方图，海图外面罩着一个球，球壳上全是细粒。只在平视那一层露出来 ----------
n, big, mid = 9000, 2.16, .855                                             # 官方图上量的：半径 293、圆心高出盘面 116 个像素，盘的半径合 135.6
a, k = r.uniform(0, 2 * math.pi, n * 2), np.where(r.uniform(size=n * 2) < .30, r.uniform(0, 1, n * 2) ** .5, 1 - np.minimum(.6, .035 * r.exponential(1, n * 2)))          # 越靠球边越密
q = np.stack([k * np.cos(a), np.sqrt(1 - k * k) * r.choice((-1, 1), n * 2), k * np.sin(a)], 1) * big
q = q[q[:, 2] + mid > .02][:n]
size = r.uniform(size=len(q))
groups[DOME].append(np.c_[q[:, 0] + .05, q[:, 1] * .5, q[:, 2] + mid, q[:, 0] + .05 + .0014, q[:, 1] * .5, q[:, 2] + mid, r.uniform(.10, .75, len(q)) ** 1.7, .15 + .5 * size ** 4, np.full(len(q), DOME), np.zeros(len(q))])

# ---------- 写出去 ----------
parts, rows, start = {}, [], 0
for kind, name in enumerate(('land', 'ridge', 'city', 'tower', 'dust', 'dome')):
    s = np.concatenate(groups[kind])
    parts[name] = [start, len(s)]
    start += len(s)
    rows.append(s)
S = np.concatenate(rows)
q = np.zeros(len(S), dtype=[('p', '<i2', 6), ('b', 'u1', 4)])
q['p'] = np.clip(np.round(S[:, :6] * UNIT), -32767, 32767)
q['b'] = np.c_[np.round(np.clip(S[:, 6:8], 0, 1) * 255), S[:, 8], np.round(S[:, 9] * 255)]
q.tofile(OUT / 'chart.bin')
C = np.array(blocks)
c = np.zeros(len(C), dtype=('<i2', 12))
c[:, :10] = np.clip(np.round(C[:, :10] * UNIT), -32767, 32767)
c[:, 10:] = np.round(np.clip(C[:, 10:], 0, 1) * 32767)
c.tofile(OUT / 'city.bin')
(OUT / 'chart.json').write_text(json.dumps(dict(unit=UNIT, far=FAR, parts=parts, blocks=len(C), sea=N, step=round(STAIR / DISC, 5), tower=[round(T[0], 4), round(T[1], 4), .37], plaza=[round(B[0], 4), round(B[1], 4)])))
print({k: v[1] for k, v in parts.items()}, '共', len(S), '段；楼', len(C), '块；', *(f'{f} {(OUT / f).stat().st_size // 1024} KB' for f in ('chart.bin', 'city.bin', 'sea.bin')))

# ---------- 预览：不经显卡，直接从正上方看线对不对 ----------
if len(sys.argv) > 1:
    m, k = 1800, 1800 / (2 * FAR)
    im = np.zeros((m, m, 3), np.uint8)
    for s in S:
        c_ = {LAND: (120, 150, 90), RIDGE: (150, 230, 240), CITY: (90, 190, 235), TOWER: (255, 255, 255), DUST: (90, 90, 90), DOME: (0, 0, 0)}[int(s[8])]
        cv2.line(im, (round((s[0] + FAR) * k), round((s[1] + FAR) * k)), (round((s[3] + FAR) * k), round((s[4] + FAR) * k)), tuple(int(v * (.25 + .75 * s[6])) for v in c_), 1, cv2.LINE_AA)
    cv2.imwrite(sys.argv[1], im)

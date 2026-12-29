"""本子上的料子，全是算出来的，没有用官方图的像素：一对书页（带蜡笔画的梁、云、羽兽、杯子）、七张剪下来的头像、胶带、徽记纸、豹纹布和别的零碎。
头像是官方干员头像；没有头像的贝尔德、卡铎尔是自己描的帮派徽记喷在旧纸上。照 references/orgs/glasgow/Avg_55_i13_3.png、Avg_55_i17_2.png。
每个人那一页是另一张纸：水渍、折痕都不一样，空着的地方用蜡笔画一件她的东西，只画原文里有的，出处写在 THINGS 上面。
用法（项目文件夹里）：art/r.sh art/orgs/glasgow/sheets.py wide|tall [home 或人名 …]    书页，不写名字就八页都出
                   art/r.sh art/orgs/glasgow/sheets.py photos|bits                 头像和零碎
                   art/r.sh art/orgs/glasgow/sheets.py sky wide|tall               云和羽兽三遍，手画的线每遍抖得不一样，停着时轮着换
产物 out/orgs/glasgow/tex/，给 book.py 贴。书页的单位和网页一样，见 seats.json。"""
import json, math, pathlib, sys
import cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / 'tools/site/orgs'), str(ROOT / 'art/orgs/reunion')]
import glasgow_book as old  # noqa: E402  旧版的噪声、蜡笔、豹纹、徽记，接着用
import folds  # noqa: E402
OUT = ROOT / 'out/orgs/glasgow/tex'; OUT.mkdir(parents=True, exist_ok=True)
PLAN = json.loads((HERE / 'seats.json').read_text()); K = 3.                      # 一个单位几个像素
NAMES = list(PLAN['wide']['seats'])
old.K, old.SCALE = K, 1.
hexc, lerp, sm, G = old.hexc, old.lerp, old.sm, lambda a, s: cv2.GaussianBlur(np.float32(a), (0, 0), s)
noise = folds.noise
beam = lambda x: lerp(P['beam'][0], P['beam'][1], x / W)


def use(mode):
    global P, W, H
    P = PLAN[mode]; W, H = P['w'], P['h']


use('wide')


def save(name, colour, height=None, alpha=None):
    a = np.clip(colour[..., ::-1], 0, 1) * 255 + np.random.default_rng(1).uniform(0, 1, colour.shape)
    if alpha is not None: a = np.dstack([a, np.clip(alpha, 0, 1) * 255])
    cv2.imwrite(str(OUT / f'{name}_色.png'), np.clip(a, 0, 255).astype(np.uint8))
    if height is not None: cv2.imwrite(str(OUT / f'{name}_高.png'), (np.clip(height / 4 + .5, 0, 1) * 65535).astype(np.uint16))
    print(name, colour.shape[1], colour.shape[0])


def pulp(h, w, seed, n):
    """纸里的纤维：深浅两层，返回 (深浅, 高低)"""
    r = np.random.default_rng(seed); light, dark = np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8)
    for a, many, long in ((light, n, 26), (dark, n // 9, 20)):
        for _ in range(many):
            x, y, t, m, c = r.uniform(0, w), r.uniform(0, h), r.uniform(0, 6.28), r.uniform(.3, 1) * long, r.normal(0, .9)
            q = [(x + m * k * math.cos(t + c * k), y + m * k * math.sin(t + c * k)) for k in (0, .25, .5, .75, 1)]
            cv2.polylines(a, [np.int32(np.array(q) * 8)], False, int(r.uniform(70, 255)), 1, cv2.LINE_AA, 3)
    a, b = G(light / 255, .6), G(dark / 255, .6); tooth = G(r.normal(size=(h, w)), .8)
    return .030 * a - .11 * b + .012 * noise(h, w, 9, 4, seed + 1) + .012 * tooth / tooth.std(), .16 * a + .16 * noise(h, w, 7, 3, seed + 2) + .10 * noise(h, w, 34, 3, seed + 3)


def blank(seed, tides, marks):
    """一对空白的旧书页：颜色和高低。tides 水渍，marks 折痕，都用书页的单位。换 seed 和这两样就是另一页"""
    h, w = int(H * K), int(W * K); y, x = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = x / K, y / K
    deep, Z = pulp(h, w, seed, 26000)
    col = np.tile(hexc('#efe0b8'), (h, w, 1)) * (1 + deep)[..., None]
    inner = np.abs(Y - H / 2) if P['tall'] else np.abs(X - W / 2); rim = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)); cloud = noise(h, w, 420, 4, seed + 11)
    brown = .75 * np.exp(-np.maximum(rim + 5 * cloud, 0) / 9) + .34 * np.exp(-np.maximum(rim + 14 * cloud, 0) / 52) + .24 * np.exp(-inner / 26) + .12 * sm(-.3, 1.8, cloud) + .10 * sm(.2, 1.8, noise(h, w, 170, 4, seed + 12))
    for tx, ty, rx, ry, strong in tides:
        inside, edge = folds.tide(h, w, tx * K, ty * K, rx * K, ry * K, seed + int(tx)); brown += strong * (.16 * inside + .40 * edge); Z += .2 * edge * strong
    col = col * (1 - np.clip(brown, 0, 1.3)[..., None] * np.array([.17, .27, .46], np.float32))
    # 霉点：成簇的小点，多在边上和书脊旁；写字的地方干净
    dirty = np.clip(sm(150, 10, rim) + sm(70, 5, inner), 0, 1); spot = noise(h, w, 9, 3, seed + 14); patch = noise(h, w, 150, 2, seed + 15)
    fox = sm(2.0, 3.0, spot + .5 * patch + 1.0 * dirty - .5); col = col * (1 - .55 * fox[..., None] * np.array([.22, .38, .55], np.float32))
    skin = sm(2.75, 3.1, noise(h, w, 34, 4, seed + 16) + .9 * dirty - .35); col = lerp(col, hexc('#f8efd6') * (1 + deep)[..., None], (skin * .6)[..., None]); Z -= .25 * skin          # 擦掉一层皮
    T, line = folds.creases(h, w, [(a * K, b * K, t, L * K, R * K, up) for a, b, t, L, R, up in marks], seed + 20)
    Z += T; col = col * (1 - .07 * line)[..., None]
    return col, Z


# ---------- 蜡笔 ----------
class Crayon(old.Crayon):
    """旧版的蜡笔颗粒太粗，像麻绳；这里纸的凹凸细一半，一笔中间更实"""
    def __init__(self, h, w, seed=7):
        super().__init__(h, w, seed); self.tooth = noise(h, w, 3.4, 2, seed) * .62 + noise(h, w, 9, 2, seed + 1) * .28; self.press = np.zeros((h, w), np.float32)

    def stroke(self, points, width, colour, press=1.3, wobble=.5, taper=(0, 0), strong=.92):
        got = self.ink(self.curve([(a * K, b * K) for a, b in points], wobble=wobble), width * K, press, taper)
        if got is None: return
        self.put(got[0], hexc(colour), got[1] * strong); self.press[got[0]] = np.maximum(self.press[got[0]], got[1])


def rust_beam(p, seed=5):
    """锈红的梁：一道道顺着梁涂过去的蜡笔，叠两遍，再压上深色的锈斑；两头和柱子底下越涂越轻"""
    r = np.random.default_rng(seed); th = P['thick']; tones = ['#a4552b', '#9a4c25', '#ad5d31', '#93471f']
    for x0, down in P['posts']:
        top = beam(x0) + th * .6
        for k in range(9):
            off = (-11 + 22 * ((k * 5) % 9) / 8) * th / 57; end = top + down * r.uniform(.80, 1.04)
            p.stroke([(x0 + off + r.normal(0, .8), top), (x0 + off * .97 + r.normal(0, 1), (top + end) / 2), (x0 + off * .94 + r.normal(0, 1.4), end)], r.uniform(4.6, 6.4), tones[k % 4], 1.05, .6, (0, .7), .86)
    for lap in range(2):
        rows = round(th / 4.4)
        for row in range(rows):
            q = (row + .5) / rows; x = 26 + r.uniform(-14, 16)
            while x < W - 34:
                far = min(W - 24 + r.uniform(-22, 10), x + r.uniform(170, 380)); pts = [(x + (far - x) * t, beam(x + (far - x) * t) + 2 + (th - 5) * q + r.normal(0, .9)) for t in (0, .3, .65, 1)]
                p.stroke(pts, r.uniform(5.2, 7.2), tones[r.integers(4)], 1.12 if lap else .95, .7, (.5, .6), .84); x = far - r.uniform(20, 60) if far < W - 60 else W
    for _ in range(round(150 * W / 1221)):                                                                                # 锈斑：短而重的几笔挤成一团
        cx = r.uniform(60, W - 70); cy = beam(cx) + r.uniform(th * .2, th * .79); n = r.integers(2, 6)
        for _ in range(n): a, b, L = cx + r.normal(0, 9), cy + np.clip(r.normal(0, 4), -6, 6), r.uniform(5, 17); p.stroke([(a - L / 2, b + r.normal(0, 1)), (a, b), (a + L / 2, b - L * .04 + r.normal(0, 1))], r.uniform(3, 6), ['#6d3214', '#7a3a18', '#63300f'][r.integers(3)], .92, .5, (.5, .5), .52)


def sky_ink(p):
    ink = '#15120f'
    rings = [[(-46, 12, 17), (-50, -12, 13), (-28, -22, 17), (4, -22, 12), (22, -20, 17), (46, 0, 15), (28, 20, 12), (2, 19, 12), (-22, 21, 11)],
             [(-50, 6, 15), (-38, -14, 20), (-4, -20, 13), (16, -24, 18), (44, -14, 16), (50, 8, 13), (26, 18, 14), (-8, 17, 13), (-34, 18, 10)],
             [(-54, -2, 15), (-38, -20, 14), (-20, -20, 20), (18, -22, 15), (38, -14, 17), (56, 4, 12), (34, 16, 13), (4, 18, 15), (-28, 16, 13)]]
    mouths = {'smile': [(-6, 5), (0, 10), (6, 4)], 'grin': [(-8, 3), (-1, 11), (7, 2), (-1, 4), (-8, 3)], 'o': [(-5, 6), (0, 2), (4, 6), (0, 11), (-5, 6)], 'cat': [(-9, 4), (-5, 8), (-1, 4), (3, 8), (7, 3)]}
    for cx, cy, size, kind, face in P['clouds']:
        ring = rings[kind % 3]; flip = -1 if kind == 3 else 1; pts = []; put = lambda q: [(cx + u * size * flip, cy + v * size) for u, v in q]
        for (ax, ay, up), (bx, by, _) in zip(ring, ring[1:] + ring[:1]):
            dx, dy = bx - ax, by - ay; far = math.hypot(dx, dy); nx, ny = dy / far, -dx / far
            if nx * (ax + bx) + ny * (ay + by) < 0: nx, ny = -nx, -ny
            pts += [(ax, ay)] + [(ax + dx * t + nx * up * .62 * math.sin(math.pi * t) ** .8, ay + dy * t + ny * up * .62 * math.sin(math.pi * t) ** .8) for t in (.12, .3, .5, .7, .88)]
        for k in range(22):                                                                              # 云里斜着涂的淡黄
            t = -47 + 94 * k / 21; hh = 24 * math.sqrt(max(0, 1 - (t / 56) ** 2)); p.stroke(put([(t + 5, -hh), (t, 0), (t - 5, hh * .8)]), 6, '#e2b64e', .5, .7, (.4, .4), .42)
        p.stroke(put(pts + [ring[0][:2], pts[1]]), 3.1, ink, 1.35, .45)
        for ex in (-15, 13): p.stroke(put([(ex - 6, -2), (ex, -8), (ex + 6, -2)]), 2.7, ink, 1.4, .3)
        p.stroke(put(mouths[face]), 2.7, ink, 1.4, .3)
    for i, (cx, cy) in enumerate(P['birds']):
        a = [-.12, .1, -.2, .05, -.1][i % 5]; put = lambda q: [(cx + (u * math.cos(a) - v * math.sin(a)) * .95, cy + (u * math.sin(a) + v * math.cos(a)) * .95) for u, v in q]
        for q in ([(-15, -9), (-8, -4), (-2, 6)], [(-2, 6), (4, -6), (18, -14)], [(-15, 9), (0, 7), (17, 3)]): p.stroke(put(q), 2.8, ink, 1.4, .3)


def draw(p):
    rust_beam(p)
    for cx, wide, tone, dark in P['cups']:                                                               # 梁上的杯子：官方那页也画了，红的是留给贝尔德的那一杯
        b = beam(cx) + 6; t = b - wide * 1.12; w2 = wide / 2
        for k in range(9): x = cx - w2 + 2.5 + (wide - 5) * k / 8; p.stroke([(x, t + 3), (x + .4, (t + b) / 2), (x, b - 1)], 5, tone, 1.2, .3, (.1, .1), .88)
        p.stroke([(cx + w2, t), (cx + w2 - 1, b), (cx - w2 + 1, b + 1), (cx - w2, t + 1)], 2.4, dark, 1.35, .3); p.stroke([(cx - w2, t + 1), (cx, t - 4), (cx + w2, t), (cx, t + 4.5), (cx - w2, t + 1)], 2.4, dark, 1.35, .3)


# ---------- 每个人那一页画的东西 ----------
INK = '#1a1511'


class Pen:
    """在 (x, y) 处按 s 倍画一样东西：out 描边，fill 斜着来回涂"""
    def __init__(self, p, x, y, s, turn=0.): self.p, self.x, self.y, self.s, self.a, self.r = p, x, y, s, math.radians(turn), np.random.default_rng(int(x + y))

    def at(self, q): c, d = math.cos(self.a), math.sin(self.a); return [(self.x + (u * c - v * d) * self.s, self.y + (u * d + v * c) * self.s) for u, v in q]

    def out(self, q, wide=3.4, tone=INK, close=False, press=1.3, wobble=.5):
        q = list(q) + ([q[0], q[1]] if close else []); full = [q[0]]          # 长的直边中间补点，不然拐角之间会鼓成弧
        for a, b in zip(q, q[1:]): n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 14)); full += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
        self.p.stroke(self.at(full), max(2.2, wide * self.s ** .6), tone, press, wobble, (.1, .3))

    def fill(self, q, tone, turn=60, gap=4.2, wide=5.4, strong=.72, press=.95):
        a = math.radians(turn); c, d = math.cos(a), math.sin(a); R = [(u * c + v * d, -u * d + v * c) for u, v in q]; lo, hi = min(v for _, v in R), max(v for _, v in R); g = gap / self.s ** .4; v = lo + g / 2
        while v < hi:
            cut = sorted(R[i][0] + (v - R[i][1]) * (R[i - 1][0] - R[i][0]) / (R[i - 1][1] - R[i][1]) for i in range(len(R)) if (R[i][1] > v) != (R[i - 1][1] > v))
            for x0, x1 in zip(cut[::2], cut[1::2]):
                if x1 - x0 > 3: e = self.r.uniform(-1, 1.6, 2); pts = [(x0 + 1.5 + e[0], v), ((x0 + x1) / 2, v + self.r.normal(0, .7)), (x1 - 1.5 + e[1], v)]; self.p.stroke(self.at([(u * c - w * d, u * d + w * c) for u, w in pts]), max(2.6, wide * self.s ** .6), tone, press, .4, (.3, .4), strong)
            v += g


ring = lambda x, y, a, b=None, n=18, t0=0., t1=6.283: [(x + a * math.cos(t0 + (t1 - t0) * i / n), y + (b or a) * math.sin(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]
box = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]


def hammer(g):
    head = [(-58, -118), (54, -124), (60, -64), (-52, -58)]; g.fill([(-10, -60), (12, -61), (16, 150), (-4, 151)], '#8a5a34', 88); g.fill(head, '#6f6a66', 20); g.fill([(-58, -118), (-36, -119), (-30, -59), (-52, -58)], '#c9983a', 80); g.fill([(32, -123), (54, -124), (60, -64), (38, -63)], '#c9983a', 80)
    g.out(head, close=True); g.out([(-36, -119), (-30, -59)]); g.out([(32, -123), (38, -63)]); g.out([(-10, -58), (-4, 151), (16, 150), (12, -61)]); [g.out([(-6 + i * .3, 60 + i * 13), (14 + i * .2, 54 + i * 13)], 2.6) for i in range(6)]; g.out([(-20, -98), (4, -100)], 2.4, '#e9e2d2')


def pen(g):
    g.a = math.radians(-34); body = [(-20, -13), (128, -13), (136, -9), (138, 0), (136, 9), (128, 13), (-20, 13)]; nib = [(-20, -11), (-48, -7), (-84, 0), (-48, 7), (-20, 11)]; g.fill(body, '#7b2a24', 8); g.fill(nib, '#d1a03c', 10); g.fill(box(12, -13, 22, 13), '#d1a03c', 88); g.out(body, close=True); g.out(nib, close=True); g.out([(-84, 0), (-46, 0)], 2.4); g.out(ring(-44, 0, 3), 2.4); g.out([(12, -13), (12, 13)], 2.6); g.out([(22, -13), (22, 13)], 2.6); g.out([(128, -13), (126, -20), (52, -19), (48, -14)], 2.8)
    g.a = 0; r = np.random.default_rng(3); tip = -84 * math.cos(math.radians(34)), 84 * math.sin(math.radians(34))
    for k, (x0, x1) in enumerate(((-190, tip[0]), (-196, 118), (-184, 60))):          # 写出来的几行字，圈圈连着圈圈
        y = tip[1] + 2 + k * 34; n = int((x1 - x0) / 1.1); u = np.arange(n) * .52; big = 4.2 + 2.6 * np.sin(u * .23 + k) + 2.2 * np.sin(u * .57 + 2 * k); xs = x0 + np.arange(n) * 1.1 + 2.6 * np.cos(u); ys = y - big * (1 + np.sin(u)) * .8; g.p.stroke(g.at(list(zip(xs, ys))[::1] + ([(x1, y)] if not k else [])), 2.7, INK, 1.35, .15)


def knuckles(g):
    X = (-81, -27, 27, 81); Y = (-26, -36, -36, -26); top = [q for i in range(4) for q in ring(X[i], Y[i], 31, 32, 10, math.pi * (.93 if not i else 1.13), math.pi * (1.87 if i < 3 else 2.07))]
    outer = top + [(108, 0), (92, 16), (74, 26), (66, 52), (50, 72), (24, 82), (-24, 82), (-50, 72), (-66, 52), (-74, 26), (-92, 16), (-108, 0)]; slot = [(-52, 22), (-20, 14), (20, 14), (52, 22), (44, 44), (20, 52), (-20, 52), (-44, 44)]
    g.fill(outer, '#c8953a', 35, strong=.8); g.fill([(-66, 52), (66, 52), (50, 72), (24, 82), (-24, 82), (-50, 72)], '#94621f', 150, 6, strong=.5); g.fill([(-108, 0), (108, 0), (92, 16), (-92, 16)], '#94621f', 150, 6, strong=.35)
    for q in [ring(x, y, 19) for x, y in zip(X, Y)] + [slot]: g.fill(q, '#ecdcb2', 20, 3.2, 5, strong=.96, press=1.5); g.out(q, 3.2, close=q is slot)
    g.out(outer, 3.8, close=True); [g.out(ring(x, y, 26, None, 5, math.pi * 1.25, math.pi * 1.5), 2.4, '#f3dfa2') for x, y in zip(X, Y)]


def book(g):
    cover = [(-86, -112), (70, -124), (92, 96), (-64, 112)]; side = [(-86, -112), (-64, 112), (-88, 104), (-110, -108)]; under = [(-64, 112), (92, 96), (72, 86), (-88, 104)]; g.fill(under, '#e6d3a4', 0, 5); g.fill(cover, '#4b4a5c', 62); g.fill(side, '#2f2e3c', 85)
    g.out(cover, 3.8, close=True); g.out([(-86, -112), (-110, -108), (-88, 104), (-64, 112)], 3.6); g.out([(-88, 104), (72, 86), (92, 96)], 3); [g.out([(-84 + i * 3, 104 - i * 1.1 - 1), (76 + i * 4, 88 + i * 2)], 1.8) for i in (1, 2)]
    tower = [(-26, 62), (-20, -34), (-28, -38), (-28, -58), (-16, -60), (-15, -50), (-4, -51), (-4, -61), (8, -62), (9, -52), (19, -53), (19, -63), (30, -64), (31, -44), (24, -39), (36, 57)]; g.fill(tower, '#d2a545', 70, 4.6); g.out(tower, 3, close=True); g.out([(-2, 60), (-1, 34), (6, 28), (13, 33), (14, 59)], 2.8); g.out([(1, -14), (2, 2), (9, 2), (8, -14), (1, -14)], 2.6)
    for q in ([(-72, -98), (-46, -100), (-70, -72)], [(58, -108), (32, -106), (60, -80)], [(-50, 98), (-24, 95), (-52, 70)], [(78, 84), (52, 87), (75, 58)]): g.fill(q, '#d2a545', 45, 4); g.out(q, 2.6, close=True)


def juice(g):
    glass = [(-54, -84), (54, -84), (40, 104), (-40, 104)]; drink = [(-49, -46), (49, -46), (40, 100), (-40, 100)]; g.fill(drink, '#e39a2c', 72, strong=.82); g.fill([(-49, -46), (49, -46), (46, -30), (-47, -30)], '#f2c25a', 10, 4); g.out([(24, -72), (52, -150), (88, -160)], 7.5, '#b2342a', press=1.5); g.out([(-6, 40), (18, -48)], 6, '#c8702a', press=.8)
    g.out(ring(0, -84, 54, 9), 3); g.out([(-54, -84), (-40, 104), (40, 104), (54, -84)], 3.8); g.out(ring(0, -46, 49, 7, 12, 0, math.pi), 2.6); slice_ = ring(-58, -96, 30); g.fill(slice_, '#f0b640', 30); g.out(slice_, 3.2); g.out(ring(-58, -96, 22), 2); [g.out([(-58, -96), (-58 + 21 * math.cos(a), -96 + 21 * math.sin(a))], 2) for a in np.arange(6) * 1.047]; g.out([(-34, 0), (-28, 74)], 2.6, '#fbe9b8')


def bottle(g):
    b = [(-118, 112), (-120, -20), (-112, -46), (-94, -64), (-92, -128), (-64, -128), (-62, -64), (-44, -46), (-36, -20), (-38, 112)]; g.fill(b, '#3f4a30', 80); g.fill(box(-116, 4, -40, 66), '#e2cd97', 12, 4, strong=.9, press=1.2); g.out(b, 3.8, close=True); g.out(box(-116, 4, -40, 66), 3, close=True); g.fill([(-95, -140), (-61, -140), (-62, -122), (-94, -122)], '#a87642', 5); g.out(box(-95, -141, -61, -122), 3, close=True)
    [g.out([(-106, y), (-92, y - 3), (-78, y + 2), (-64, y - 2), (-50 - k * 12, y)], 2.6) for k, y in enumerate((22, 36, 50))]
    cup = [(20, 4), (112, 4), (100, 112), (32, 112)]; g.fill(cup, '#b52f25', 84, 4, strong=.86); g.fill([(20, 4), (112, 4), (108, 24), (23, 24)], '#8d2018', 8, 5, strong=.5); g.out(ring(66, 4, 46, 10), 3); g.out([(20, 4), (32, 112), (100, 112), (112, 4)], 3.8)


def knife(g):
    g.a = math.radians(-18); blade = [(8, -9), (150, -12), (178, -4), (190, 6), (150, 12), (8, 11)]; g.fill(blade, '#8f959a', 12, 4); g.out(blade, 3.4, close=True); g.out([(16, 2), (160, 1)], 2.2); g.out(ring(0, 0, 11), 3)
    for sgn in (-1, 1):
        g.a = math.radians(-18 + sgn * 17); y = sgn * 7; h = [(-6, y - 14), (-150, y - 13), (-166, y - 8), (-168, y + 6), (-152, y + 13), (-6, y + 14)]; g.fill(h, '#b98a3a' if sgn < 0 else '#a87a30', 80, 4); g.out(h, 3.6, close=True); [g.out(ring(-30 - 27 * i, y, 6.5), 2.8) for i in range(2 if sgn < 0 else 5)]
        if sgn < 0: g.out([(-82, y + 7), (-86, y - 7), (-104, y + 1), (-116, y - 9), (-120, y + 1), (-140, y - 6), (-138, y + 7), (-82, y + 7)], 2.6)          # 柄上刻的帮派标记，只画得出一顶王冠
    g.a = math.radians(-18); g.out([(-8, 0), (8, 0)], 3)


# 出处（research/raw/）：锤子 story2/GO-1 仇怨残余__END 243 行“用我的锤子作为最核心的材料”；笔和写的字 GO-ST-2 664 行“我花了一整夜的时间仔细写下了……”；塔楼之书 达格达__干员密录__1 665、732 行；
# 指虎 ops2/因陀罗__语音记录 196 行“这副指虎送给你”；果汁 GO-ST-2 603 行“你确定只喝果汁？”；酒和红杯 GO-ST-2 599 行“我给贝尔德也留了一杯”；蝴蝶刀 GO-ST-2 147、148 行“清晰看到格拉斯哥帮的标记”
THINGS = {'摩根': pen, '推进之王': hammer, '达格达': book, '因陀罗': knuckles, '戴菲恩': juice, '贝尔德': bottle, '卡铎尔': knife}
HOME = {'wide': ([(1120, 760, 330, 150, .9), (60, 742, 300, 120, .8), (636, 470, 60, 150, .5)],
                 [(930, 505, -.02, 640, 26, .16), (905, 92, -.36, 380, 34, .13), (215, 330, -.44, 210, 22, .11), (1130, 250, 1.16, 240, 30, -.10), (150, 660, .52, 240, 26, .12), (450, 700, -.7, 160, 22, -.10), (1010, 690, -.52, 230, 30, .12), (420, 60, .12, 300, 30, -.08)]),
        'tall': ([(690, 1010, 260, 170, .9), (30, 480, 150, 130, .7), (400, 540, 190, 50, .5)],
                 [(360, 860, -.05, 560, 26, .14), (560, 120, -.4, 320, 34, .12), (180, 400, .5, 240, 24, -.10), (620, 640, 1.2, 240, 30, .10), (120, 960, -.6, 220, 26, .12)])}


def page(mode, who):
    """who 是 home 或人名。每个人的水渍、折痕由名字定，重跑不变"""
    use(mode); h, w = int(H * K), int(W * K); p = Crayon(h, w)
    if who == 'home': col, Z = blank(61, *HOME[mode]); draw(p); name = 'home'
    else:
        i = NAMES.index(who); r = np.random.default_rng(700 + i * 13 + P['tall']); edge = [(r.uniform(.05, .95) * W, r.choice([-10, H + 10]), r.uniform(120, 330), r.uniform(70, 150), r.uniform(.5, .95)) if r.random() < .6 else (r.choice([-10, W + 10]), r.uniform(.1, .9) * H, r.uniform(70, 150), r.uniform(120, 260), r.uniform(.5, .9)) for _ in range(3)]
        marks = [(r.uniform(.08, .92) * W, r.uniform(.08, .92) * H, r.uniform(-1.2, 1.2) if k else r.uniform(-.08, .08), r.uniform(160, 420), r.uniform(20, 34), r.choice([-1, 1]) * r.uniform(.08, .15)) for k in range(8)]; col, Z = blank(200 + i * 40, edge, marks); THINGS[who](Pen(p, *P['things'][who])); name = f'p{i}'
    s = p.sheet; a = (s.a * .96)[..., None]; col = lerp(col, s.c * (.92 + 1.2 * (col.mean(-1, keepdims=True) - .8)), a); Z += .10 * p.press; save(f'{mode}-{name}', col, Z)


def sky(mode):
    """云和羽兽画三遍，存成透明的线，颜色还没打光"""
    use(mode); h, w = int(H * K), int(W * K)
    for n in range(3): p = Crayon(h, w, 7); p.rng = np.random.default_rng(50 + n); sky_ink(p); s = p.sheet; save(f'{mode}-sky{n}', s.c, None, s.a * .96)


# ---------- 剪下来的头像 ----------
def photos():
    for size in ('small', 'big'): cut(size)


def cut(size):
    """small 是梁上那种，118 宽；big 是自己那一页上的，250 宽，橙边和纸边相对细一点"""
    HEX, RING, MARGIN = (118, 4, 6) if size == 'small' else (118, 2.9, 4.4); n = 720 if size == 'small' else 1500; c = n / 2; y, x = np.mgrid[0:n, 0:n].astype(np.float32); u = n / 150              # 一个单位几个像素；贴图总是六边形宽的 150/118
    dist = lambda half: half - np.maximum(np.abs(x - c), np.abs(x - c) / 2 + np.abs(y - c) * .8660254)   # 尖朝上的六边形，到边多远
    r = np.random.default_rng(4)
    for i, name in enumerate(NAMES):
        half = HEX / 2 * u; face = ROOT / f'site/orgs/glasgow/people/{name}.webp'; grain = noise(n, n, 5, 3, 40 + i)
        if face.exists():
            im = np.asarray(Image.open(face).convert('RGBA').resize((int(half * 2.36),) * 2, Image.LANCZOS)).astype(np.float32) / 255; k = im.shape[0]; art = np.tile(hexc('#4b4238'), (n, n, 1)); q = int(c - k / 2); t = q
            art[max(0, t):t + k, max(0, q):q + k] = lerp(art[max(0, t):t + k, max(0, q):q + k], im[..., :3], im[..., 3:]); white = hexc('#efe6d0')
        else:
            tone = ['#c99f5e', '#b79468'][name == '卡铎尔']; art = np.tile(hexc(tone), (n, n, 1)) * (1 + .05 * noise(n, n, 60, 4, 50 + i) + .02 * grain)[..., None]; m = old.emblem(int(half * 1.52)); a, b = m.shape; full = np.zeros((n, n), np.float32); full[int(c - a / 2):int(c - a / 2) + a, int(c - b / 2):int(c - b / 2) + b] = m
            spread = G(full, 7) * .30 * sm(-.6, 1.6, noise(n, n, 3, 2, 60 + i)); worn = sm(2.2, 1.0, noise(n, n, 16, 3, 70 + i) + .35 * grain + .2 * (name == '卡铎尔')); full = np.clip(full * (.74 + .25 * worn) + spread, 0, 1); art = lerp(art, hexc('#241a14'), full[..., None]); white = hexc(tone) * 1.06
        d = dist(half); paper = np.tile(white, (n, n, 1)) * (1 + .014 * grain + .03 * noise(n, n, 90, 3, 80 + i))[..., None]
        ring = hexc('#e8903f') * (1 + .03 * grain + .05 * noise(n, n, 50, 2, 90 + i))[..., None]; col = lerp(paper, ring, sm(-.7, .7, d)[..., None]); col = lerp(col, art, sm(-.7, .7, d - RING * u)[..., None])
        rim = dist(half + MARGIN * u); wear = sm(9, 0, rim + 5 * noise(n, n, 26, 3, 95 + i)); col = lerp(col, hexc('#c9ab74'), (wear * .45)[..., None])          # 剪口磨旧
        T, line = folds.creases(n, n, [(r.uniform(.2, .8) * n, r.choice([.14, .86]) * n, r.uniform(-.9, .9), 200, 16, .08)], 100 + i); col = col * (1 - .10 * line)[..., None]
        save(f"{'photo' if size == 'small' else 'big'}{i}", np.clip(col, 0, 1), .05 * grain + T)


# ---------- 零碎 ----------
def cloth(h, w, seed, tone, warp=5.):
    """织带、胶布：横竖两路纱"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x += noise(h, w, 60, 2, seed) * 1.2; y += noise(h, w, 60, 2, seed + 1) * 1.2; over = (np.floor(x / warp) + np.floor(y / warp)) % 2; a, b = np.abs(np.sin(math.pi * x / warp)), np.abs(np.sin(math.pi * y / warp)); z = np.where(over > 0, a * (.6 + .4 * b), b * (.6 + .4 * a))
    return np.tile(hexc(tone), (h, w, 1)) * (.70 + .34 * z + .10 * noise(h, w, 80, 4, seed + 2) + .05 * noise(h, w, 4, 2, seed + 3))[..., None], z * .5


def bits():
    u = 4
    for name, tone, seed in (('tape', '#5a4534', 11), ('tape2', '#c8ab74', 12)):                           # 旧布胶带两种：深棕、米黄
        col, z = cloth(30 * u, 210 * u, seed, tone, 4.5); y = np.abs(np.mgrid[0:30 * u, 0:210 * u][0] / (30 * u) - .5) * 2; col = col * (1 - .35 * sm(.80, 1, y))[..., None]; bare = sm(1.2, 2.2, noise(30 * u, 210 * u, 40, 4, seed + 5)); col = lerp(col, hexc('#a78d68' if name == 'tape' else '#e6d3a6'), (bare * .5)[..., None]); save(name, col, z * .6)
    # 徽记纸：揉过的旧黄纸，印着褪了色的帮派徽记，两边有装订孔
    h = w = 190 * u; T = np.zeros((h, w), np.float32); r = np.random.default_rng(8); items = [(r.uniform(0, w), r.uniform(0, h), r.uniform(0, 3.14), r.uniform(160, 520), 26, r.choice([-.2, .2])) for _ in range(16)]; T, line = folds.creases(h, w, items, 9); tone = noise(h, w, 200, 4, 21); f = .016 * noise(h, w, 5, 3, 22)
    col = np.tile(hexc('#d9ba78'), (h, w, 1)) * (1 + f + .05 * tone)[..., None]; m = old.emblem(int(w * .84)); a, b = m.shape; full = np.zeros((h, w), np.float32); full[(h - a) // 2:(h - a) // 2 + a, (w - b) // 2:(w - b) // 2 + b] = m; col = lerp(col, hexc('#46301c'), (full * (.42 + .36 * sm(1.4, -.6, noise(h, w, 30, 4, 24))))[..., None]); y, x = np.mgrid[0:h, 0:w] / h
    rim = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) + .012 * noise(h, w, 40, 3, 25); col = col * (1 - .26 * sm(.045, 0, rim))[..., None] * (1 - .10 * line)[..., None]
    for k in range(4): d = np.hypot(x - .955, y - (.2 + k * .2)); col = lerp(col, hexc('#1c130c'), (sm(.013, .010, d))[..., None])
    save('badge', col, T * 2.2)
    # 豹纹布、黑卡纸、编织标、硬纸板、皮、旧纸
    old.SCALE = 1.; col = old.leopard(300 * u, 60 * u, 21); _, z = cloth(300 * u, 60 * u, 31, '#ffffff', 4); save('leopard', col * (.80 + .3 * z)[..., None], z)
    h, w = 190 * u, 145 * u; g = noise(h, w, 6, 2, 41); y, x = np.mgrid[0:h, 0:w].astype(np.float32); near = np.hypot(x / w - .52, (y / h - .38) * 1.2); col = np.tile(hexc('#221f20'), (h, w, 1)) * (1 + .18 * noise(h, w, 90, 4, 42) + .04 * g)[..., None]; col = lerp(col, hexc('#b3a583'), (sm(1.35, 1.8, noise(h, w, 13, 2, 43) + 1.4 * sm(.42, 0, near) - .4) * .8)[..., None]); save('black', col, .2 * g)
    h, w = 78 * u, 162 * u; col, z = cloth(h, w, 51, '#8a6845', 5); y, x = np.mgrid[0:h, 0:w].astype(np.float32); row = y / h * 8; ink = sm(-.1, .5, noise(h, w, 16, 2, 53, 1.3, .6)) * sm(.5, .3, np.abs(row % 1 - .5)) * (np.abs(y / h - .5) < .44) * (np.abs(x / w - .5) < .46); save('label', lerp(col, hexc('#2c1a12'), (ink * .86)[..., None]), z)
    h, w = 600 * 2, 900 * 2; f = noise(h, w, 4, 3, 61); T, line = folds.creases(h, w, [(r.uniform(0, w), r.uniform(0, h), r.uniform(0, 3.14), r.uniform(200, 900), 20, r.choice([-.2, .2])) for _ in range(24)], 62); col = np.tile(hexc('#2b201a'), (h, w, 1)) * (1 + .16 * noise(h, w, 300, 5, 63) + .05 * f)[..., None]; col = lerp(col, hexc('#6f543b'), (np.clip(line * .5 + sm(1.4, 2.4, noise(h, w, 60, 5, 64)), 0, 1) * .55)[..., None]); save('leather', col, .30 * f + T * 2)
    for name, tone, seed in (('card', '#8a6a48', 71), ('under', '#d8b980', 81)):
        col = np.tile(hexc(tone), (h, w, 1)) * (1 + .045 * noise(h, w, 260, 5, seed) + .02 * noise(h, w, 4, 3, seed + 1))[..., None]; save(name, lerp(col, hexc('#5b4027'), (sm(1.2, 3.2, noise(h, w, 240, 5, seed + 2)) * .34 + sm(2.3, 3.4, noise(h, w, 16, 3, seed + 4)) * .3)[..., None]), .2 * noise(h, w, 6, 3, seed + 3))
    scene()


def scene():
    """右边那张小照片：就是进门时那座高架和远处的碎片大厦，从 dusk.sh 的成品里裁一块（要先跑它）"""
    h, w = 1240, 960; k = 3200 / 1600; full = cv2.imread(str(ROOT / 'out/orgs/glasgow/dusk/dusk.png')).astype(np.float32)[..., ::-1] / 255; x0, y0, x1, y1 = 790, 58, 1450, 864; pic = cv2.resize(full[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)], (w - 88, int((w - 88) * (y1 - y0) / (x1 - x0))), interpolation=cv2.INTER_AREA); pic = pic * .93 + .035
    col = np.tile(hexc('#ece0c4'), (h, w, 1)) * (1 + .02 * noise(h, w, 9, 3, 93) + .03 * noise(h, w, 170, 3, 94))[..., None]; col[44:44 + min(pic.shape[0], h - 44 - 104), 44:44 + pic.shape[1]] = pic[:h - 44 - 104]; save('scene', col, .05 * noise(h, w, 12, 3, 95))


if __name__ == '__main__':
    what, rest = sys.argv[1], sys.argv[2:]
    if what in PLAN: [page(what, who) for who in rest or ['home', *NAMES]]
    else: globals()[what](*rest)

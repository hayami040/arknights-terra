"""一片陶片的“地形图”：每个点有多高、什么颜色、多粗糙、多反光。正面十片、背面一片都从这里出，Blender 拍照和网页的显卡代码用的是同一份。

坐标：陶片半径 1，图盖住 -1.1 到 1.1；x 朝右，y 朝下（和屏幕一致）；角度 0 朝右、顺时针为正。高度 0 是陶边的顶面，-0.11 是底。
缺口不是画上去的：每个缺口是几个斜面一起切掉一块，切出来的面就是断口，所以断口有折、有斜、看得见厚度。"""
import math
import re
import pathlib
import numpy as np
import cv2

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
E, THICK, HOLE = 1.1, .11, .245
PIT, WALL, RIM = .63, .012, .058            # 头像坑：开口的外接圆半径、坑壁斜面多宽、彩釉边多宽（都按垂直于边量）
COS30 = math.cos(math.pi / 6)
NAMES = ['佩里安德洛斯', '调香师', '里底娅', '行铃', '卡珊卓拉', '吕刻伊昂', '赫卡德墨', '帕拉斯', '缇缇', '摆渡人']

hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4).astype(np.float32)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (b - a) * t


def rounded(d, e):
    """一条圆了的棱：离边 d、圆角 e，往下掉多少（几个 e）。快到边时顺着斜下去，不会突然变平"""
    t = np.clip((e - d) / e, 0, 4)
    return np.where(t < .92, 1 - np.sqrt(np.clip(1 - t * t, .1, 1)), .608 + (t - .92) * 2.34)


class Sheet:
    """一张方图上的坐标和杂色"""
    def __init__(self, n, seed):
        self.n, self.seed = n, seed
        a = ((np.arange(n) + .5) / n * 2 * E - E).astype(np.float32)
        self.X, self.Y = np.meshgrid(a, a)
        self.R = np.hypot(self.X, self.Y)
        self.T = np.arctan2(self.Y, self.X)

    def noise(self, f, k, octaves=4, sx=1., sy=1., fall=.52):
        """起伏不定的灰度，f 是整张图里几个包；越往后越细"""
        q = np.random.default_rng(self.seed * 1000 + k)
        out, amp, total = 0, 1., 0.
        for j in range(octaves):
            m = f * 2 ** j
            if m * max(sx, sy) > self.n * .7: break
            g = q.normal(size=(max(3, int(m * sy)) + 3, max(3, int(m * sx)) + 3)).astype(np.float32)
            out = out + amp * cv2.resize(g, (self.n, self.n), interpolation=cv2.INTER_CUBIC)
            total += amp ** 2
            amp *= fall
        return out / math.sqrt(total) / .72

    def facets(self, f, k, octaves=2):
        """一块块平面拼起来的起伏，折痕是直的：断口和崩边用它，不用圆滚滚的杂色"""
        q = np.random.default_rng(self.seed * 1000 + k)
        out, amp = 0, 1.
        for j in range(octaves):
            m = int(f * 2.2 ** j) + 3
            g = q.normal(size=(m, m)).astype(np.float32)
            a = q.uniform(0, math.pi)
            u, v = (self.X * math.cos(a) + self.Y * math.sin(a)) / 3.2 + .5, (-self.X * math.sin(a) + self.Y * math.cos(a)) / 3.2 + .5
            i, l = u * (m - 1), v * (m - 1)
            i0, l0 = np.clip(i.astype(int), 0, m - 2), np.clip(l.astype(int), 0, m - 2)
            a_, b_ = i - i0, l - l0                                              # 每格分成两个三角
            low = a_ + b_ < 1
            p00, p10, p01, p11 = g[l0, i0], g[l0, i0 + 1], g[l0 + 1, i0], g[l0 + 1, i0 + 1]
            out = out + amp * np.where(low, p00 + (p10 - p00) * a_ + (p01 - p00) * b_, p11 + (p01 - p11) * (1 - a_) + (p10 - p11) * (1 - b_))
            amp *= .42
        return out.astype(np.float32)

    def around(self, f, k, octaves=3):
        """沿着圆周变化的杂色，头尾接得上"""
        q = np.random.default_rng(self.seed * 1000 + k)
        t = np.linspace(-math.pi, math.pi, 4097)
        v = sum(.6 ** j * sum(q.normal() * np.cos(m * t + q.uniform(0, 7)) for m in range(max(1, int(f * 2 ** j * .6)), int(f * 2 ** j * 1.4) + 2)) / math.sqrt(f * 2 ** j) for j in range(octaves))
        return np.interp(self.T, t, v).astype(np.float32)

    def rings(self, k, bands=((26, 1.), (60, .55), (140, .32), (300, .18)), wander=.004):
        """拉坯的同心纹：只跟半径走，圈和圈之间深浅不一，还会断断续续"""
        q = np.random.default_rng(self.seed * 1000 + k)
        r = self.R + wander * self.noise(3, k + 1, 2)
        out = 0
        for i, (f, a) in enumerate(bands):
            v = q.normal(size=int(f * 1.3) + 4).astype(np.float32)
            v = cv2.resize(v[None], (4096, 1), interpolation=cv2.INTER_CUBIC)[0]
            out = out + a * np.interp(r, np.linspace(0, 1.3, 4096), v) * np.clip(.75 + .45 * self.noise(4 + 2 * i, k + 20 + i, 2), 0, 1.6)
        return out.astype(np.float32)

    def specks(self, k, count, lo, hi, stretch=1.3):
        """小点：砂粒、砂眼、石灰点。大小按陶片半径算"""
        m = np.zeros((self.n, self.n), np.float32)
        q = np.random.default_rng(self.seed * 1000 + k)
        s = self.n / (2 * E)
        for _ in range(count):
            x, y = q.uniform(0, self.n, 2)
            r = (lo + (hi - lo) * q.random() ** 3) * s
            pts = [(x + math.cos(t) * r * stretch * q.uniform(.7, 1.25), y + math.sin(t) * r * q.uniform(.7, 1.25)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
            c, t = np.array([x, y]), q.uniform(0, math.pi)
            turn = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
            pts = (np.array(pts) - c) @ turn + c
            cv2.fillPoly(m, [np.round(pts * 16).astype(np.int32)], float(q.uniform(.45, 1)), cv2.LINE_AA, 4)
        return m

    def segments(self, lines, reach=.05):
        """每个点到一组折线有多远（超过 reach 的不算），再给出沿线走了多长"""
        far, along = np.full((self.n, self.n), 9, np.float32), np.zeros((self.n, self.n), np.float32)
        s = self.n / (2 * E)
        base = 0.
        for g in lines:
            for (ax, ay), (bx, by) in zip(g, g[1:]):
                x0, x1 = (int(np.clip((v + E) * s, 0, self.n)) for v in (min(ax, bx) - reach, max(ax, bx) + reach))
                y0, y1 = (int(np.clip((v + E) * s, 0, self.n)) for v in (min(ay, by) - reach, max(ay, by) + reach))
                if x1 <= x0 or y1 <= y0: continue
                X, Y = self.X[y0:y1, x0:x1] - ax, self.Y[y0:y1, x0:x1] - ay
                dx, dy = bx - ax, by - ay
                long = math.hypot(dx, dy) or 1e-6
                t = np.clip((X * dx + Y * dy) / long ** 2, 0, 1)
                d = np.hypot(X - t * dx, Y - t * dy)
                near = d < far[y0:y1, x0:x1]
                far[y0:y1, x0:x1][near] = d[near]
                along[y0:y1, x0:x1][near] = (base + t * long)[near]
                base += long
            base += 1.7
        return far, along


# ---------- 缺口 ----------

def bite(at, deep, wide, tilt=0, flare=(35, 35), slope=(.07, .04, .04), second=None, stop=THICK, bow=0):
    """at 朝哪边，deep 咬进去多深，wide 边上多宽；tilt 底边歪多少度，flare 两侧敞开多少度，slope 三个断面各斜出多宽；second 底边再折一下（歪多少度，从哪折）；stop 最多切到多深（小于厚度的是没断透的崩口）"""
    return dict(at=at, deep=deep, wide=wide, tilt=tilt, flare=flare, slope=slope, second=second, stop=stop, bow=bow)


def carve(s, bites, warp):
    """所有缺口一起：返回 切掉以后的高度（没切到的地方是 1）、断口有多“里面”（>0 就是断面）、离切穿还有多远"""
    z, inside, left = np.ones_like(s.R), np.full_like(s.R, -1), np.full_like(s.R, 1)
    X, Y = s.X + warp[0], s.Y + warp[1]
    for b in bites:
        a = math.radians(b['at'])
        u, v = X * math.cos(a) + Y * math.sin(a) - 1, -X * math.sin(a) + Y * math.cos(a)
        t = math.radians(b['tilt'])
        planes = [((u + b['deep']) * math.cos(t) + v * math.sin(t) + b['bow'] * v * v, b['slope'][0])]
        if b['second']:
            t2, at2 = math.radians(b['second'][0]), b['second'][1]
            planes.append(((u + b['deep'] + at2 * math.tan(t)) * math.cos(t2) + (v - at2) * math.sin(t2), b['slope'][0] * .8))
        for side, f, w in ((1, b['flare'][0], b['slope'][1]), (-1, b['flare'][1], b['slope'][2])):
            f = math.radians(f)
            planes.append(((side * v + b['wide'] / 2) * math.cos(f) + u * math.sin(f), w))
        fall = planes[0][0] / planes[0][1]
        near = planes[0][0]
        for h, w in planes[1:]:
            fall = np.minimum(fall, h / w)
            near = np.minimum(near, h)
        cut = near > 0
        depth = -THICK * np.clip(fall, 0, None) ** .9
        depth = np.maximum(depth, -b['stop']) if b['stop'] < THICK else depth
        z = np.where(cut, np.minimum(z, depth), z)
        inside = np.maximum(inside, near)
        if b['stop'] >= THICK: left = np.minimum(left, (1 - fall) * .05)
    return z, inside, left


def nicks(rng, count, deep=(.008, .034), wide=(.03, .11), avoid=()):
    """边上一圈小磕碰，多数没断透"""
    out = []
    while len(out) < count:
        at = rng.uniform(0, 360)
        if any(abs((at - a + 180) % 360 - 180) < w for a, w in avoid): continue
        d = deep[0] + (deep[1] - deep[0]) * rng.random() ** 1.8
        w = max(d * 1.6, rng.uniform(*wide))
        out.append(bite(at, d, w, rng.uniform(-25, 25), tuple(rng.uniform(20, 60, 2)), tuple(rng.uniform(.012, .03, 3)), stop=THICK if rng.random() < .35 else rng.uniform(.018, .05)))
    return out


# ---------- 陶土 ----------

def clay(s, k, base='#c98a55', low='#ab6b3c', high='#dba066', blotch=1.):
    """陶胎的颜色：大块的深浅很轻，细处才有砂和点"""
    cloud, mid, fine, grit = s.noise(3, k, 3), s.noise(16, k + 1, 3), s.noise(120, k + 2, 3), s.noise(420, k + 3, 2)
    t = (cloud * .20 + mid * .16) * blotch + fine * .10
    c = hexc(base) + (hexc(high) - hexc(base)) * np.clip(t, 0, 1)[..., None] + (hexc(low) - hexc(base)) * np.clip(-t, 0, 1)[..., None]
    return c * (1 + grit * .022 + fine * .016)[..., None], fine, grit


def fracture_colour(s, k):
    """断口：更浅更粗，夹着深色和白色的砂粒"""
    c, fine, grit = clay(s, k, '#e2b684', '#c8945f', '#f3d7ad')
    dark, pale = (cv2.GaussianBlur(a, (0, 0), max(.5, s.n / 2600)) for a in (s.specks(k + 5, 6500, .0008, .0034), s.specks(k + 6, 5200, .0008, .0040)))
    return c * (1 - .30 * dark)[..., None] + (hexc('#f6e6c8') - c) * (.6 * pale)[..., None], fine, grit


# ---------- 正面 ----------

def letters():
    """正面一圈字：site/orgs/athenus/shapes.js 里照道具图描好的笔画，一笔不改。返回每个字的几条折线"""
    text = (ROOT / 'site/orgs/athenus/shapes.js').read_text()
    body = re.search(r'export const LETTERS = \[(.*?)\]\.map', text, re.S).group(1)
    k = .80 / 290
    lines = [[((g[i] - 385) * k, (g[i + 1] - 370) * k) for i in range(0, len(g), 2)] for g in ([float(v) for v in m.split(',')] for m in re.findall(r'\[([^\]]+)\]', body))]
    return [lines[0:1], lines[1:3], lines[3:4], lines[4:5], lines[5:6], lines[6:7], lines[7:8], lines[8:11]]


def turn(p, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return p[0] * c - p[1] * s, p[0] * s + p[1] * c


def ring_of_letters(deg, small=None):
    """small=(圈的半径, 字高)：缩小了排到头像坑外面去，每个字还朝着原来的方向"""
    out = []
    for i, glyph in enumerate(letters()):
        pts = np.array([p for g in glyph for p in g])
        mid = (pts.min(0) + pts.max(0)) / 2
        for g in glyph:
            if small:
                a = math.atan2(mid[1], mid[0])
                size = max(np.linalg.norm(pts - mid, axis=1)) * 2
                k = small[1] / size * (1.28 if i == 7 else 1)
                g = [((x - mid[0]) * k + math.cos(a) * small[0], (y - mid[1]) * k + math.sin(a) * small[0]) for x, y in g]
            out.append([turn(p, deg) for p in g])
    return out


def six(s, r=0.):
    """尖朝上的六边形：离正中多远（垂直于边量），角略略磨圆"""
    a, b, c = np.abs(s.X), np.abs(s.X * .5 + s.Y * COS30), np.abs(s.X * .5 - s.Y * COS30)
    m = np.maximum(a, np.maximum(b, c))
    if not r: return m
    k = r
    return k * np.log(np.exp((a - m) / k) + np.exp((b - m) / k) + np.exp((c - m) / k)) + m


FRONT = [
    # 转几度, 大缺口…, 彩釉（有头像的）, 磨损, 裂纹 [(从哪到哪)…]
    dict(turn=12, bites=[bite(222, .235, .50, 16, (22, 48), (0.115, 0.068, 0.081), (-24, .07)), bite(64, .085, .20, -14, (40, 20), (0.068, 0.041, 0.041))], wear=.55, crack=None),
    dict(turn=61, bites=[bite(-121, .215, .56, -9, (52, 24), (0.101, 0.068, 0.068), (15, -.06)), bite(38, .060, .17, 20, (30, 40), (0.047, 0.041, 0.041))], glaze='#86bd97', wear=.35, crack=None),
    dict(turn=118, bites=[bite(-38, .185, .86, 5, (56, 40), (0.108, 0.068, 0.068), (-13, .12), bow=.10), bite(150, .070, .15, 22, (20, 45), (0.054, 0.041, 0.041))], wear=.75, crack=None),
    dict(turn=-10, bites=[bite(168, .200, .42, 18, (18, 52), (0.108, 0.068, 0.068)), bite(-34, .115, .27, -22, (45, 20), (0.081, 0.047, 0.047))], glaze='#86bd97', wear=.55, crack=None),
    dict(turn=160, bites=[bite(-104, .270, .30, 12, (12, 34), (0.121, 0.061, 0.068), (-30, .03)), bite(-52, .120, .26, -18, (44, 28), (0.074, 0.047, 0.047)), bite(118, .055, .20, 9, (40, 30), (0.047, 0.041, 0.041))], wear=.45, crack=(-108, .74, .36)),
    dict(turn=40, bites=[bite(137, .340, .36, -17, (26, 12), (0.135, 0.074, 0.068), (22, -.04)), bite(-8, .065, .18, 12, (35, 35), (0.054, 0.041, 0.041))], wear=.65, crack=None),
    dict(turn=-120, bites=[bite(12, .215, .46, -20, (46, 16), (0.101, 0.068, 0.061), (12, .05)), bite(-142, .140, .36, 13, (30, 50), (0.088, 0.054, 0.054))], wear=.9, crack=(18, .80, .50)),
    dict(turn=120, bites=[bite(-62, .220, .44, 14, (20, 50), (0.108, 0.068, 0.068), (-22, .06)), bite(104, .070, .20, -16, (45, 25), (0.054, 0.041, 0.041))], glaze='#86bd97', wear=.6, crack=None),
    dict(turn=10, bites=[bite(-172, .165, .72, -6, (54, 48), (0.095, 0.061, 0.061), (11, .08), bow=.08), bite(60, .095, .22, 18, (24, 42), (0.068, 0.041, 0.041))], glaze='#a9608c', wear=.4, crack=None),
    dict(turn=-59, bites=[bite(119, .205, .50, -13, (42, 26), (0.108, 0.068, 0.068), (17, -.05)), bite(-150, .095, .20, 20, (22, 44), (0.068, 0.041, 0.041)), bite(8, .045, .14, 0, (40, 40), (0.041, 0.034, 0.034))], glaze='#86bd97', wear=.8, crack=None),
]


def front(i, n):
    """第 i 个人那片的正面"""
    spec = FRONT[i]
    s = Sheet(n, 40 + i)
    rng = np.random.default_rng(900 + i)
    face = 'glaze' in spec
    PAD, HUB = (.862, 0) if face else (.805, .362)
    warp = tuple(.007 * s.noise(5, k, 2) + .0125 * s.facets(26, k + 1, 3) + .0010 * s.noise(110, k + 2, 2) for k in (1, 5000))
    busy = [(b['at'], 6 + 40 * b['wide']) for b in spec['bites']]
    chip, broken, left = carve(s, spec['bites'] + nicks(rng, 9, avoid=busy), warp)
    out = 1 - .004 + .0045 * s.around(3, 5, 2) + .0010 * s.around(40, 6, 2)
    d = out - s.R                                                                  # 离外沿多远
    # 陶胎的样子：外圈和孔口一圈陶边高出来，中间上釉的一圈低一点、微微鼓
    wob = .0040 * s.around(9, 7, 3) + .0014 * s.noise(60, 8, 2) + .016 * ramp(s.around(4, 14, 2), 1.15, 1.9)                 # 偶尔刷过界
    into = ramp(PAD - s.R + wob, -.005, .007) * (1 if face else ramp(s.R - HUB + wob * .6, -.005, .007))      # 釉面那一圈
    mid, half = ((PAD + HUB) / 2, (PAD - HUB) / 2) if not face else (.35, .55)
    z = -.0175 * into + .0145 * into * (1 - np.clip((s.R - mid) / half, -1, 1) ** 2)
    e = .021
    z = z - e * .85 * (1 - np.sqrt(np.clip(1 - np.clip((e - d) / e, 0, 1) ** 2, 0, 1)))                # 外沿是圆的
    if not face:                                                                   # 中孔：口上圆，往下收
        h = s.R - HOLE - .012 * (1 + .25 * s.around(2, 9, 1)) - .003 * s.around(12, 10, 2)
        lip = .024
        z = z + .004 * np.exp(-((s.R - (HOLE + HUB) / 2) / .035) ** 2)
        z = z - lip * .9 * (1 - np.sqrt(np.clip(1 - np.clip((lip - h) / lip, 0, 1) ** 2, 0, 1)))
        z = np.where(h < 0, np.minimum(z, -lip * .9 + h * 3.4), z)
        hole = h + .024
    turned, smooth = s.rings(11), s.rings(12, ((14, 1.), (34, .5)), .010)
    base, fine, grit = clay(s, 60, '#c18454', '#a0653b', '#d69c68', .8)          # 比定的陶色暗一点点：十片里七片压在橙色的环上，一样亮就糊成一团
    base = base * (1 - .24 * ramp(s.noise(4, 61, 4), .55, 1.9) * ramp(s.R, .5, .95))[..., None] * np.array([.97, 1, 1.03], np.float32) ** ramp(s.noise(4, 61, 4), .55, 1.9)[..., None]
    pits, dark, lime = s.specks(70, 300, .0015, .008), s.specks(71, 1500, .001, .0042), s.specks(72, 600, .001, .005)
    z = z + turned * .00085 * (1 - into) + (smooth * .00075 + .0013 * s.noise(7, 13, 2) + turned * .00007) * into + fine * .00022 * (1 - into) + grit * .00016 * (1 - into) - pits * .0065 * (1 - .97 * into)
    # 崩釉：几处贝壳形的薄片掉了，边口利落
    flake = np.full_like(s.R, -1)
    spots = [(b['at'] + rng.uniform(-9, 9), 1 - b['deep'] - rng.uniform(.0, .05), rng.uniform(.05, .10)) for b in spec['bites'][:2]]
    lo = .72 if face else .40
    spots += [(rng.uniform(0, 360), PAD - rng.uniform(-.01, .05), rng.uniform(.018, .05)) for _ in range(5)] + [(rng.uniform(0, 360), rng.uniform(lo, PAD), rng.uniform(.008, .022)) for _ in range(int(6 + 10 * spec['wear']))]
    for q, (a, r, size) in enumerate(spots):
        cx, cy = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        g = rng.uniform(0, math.pi)
        dx, dy = s.X - cx + warp[0] * 1.3, s.Y - cy + warp[1] * 1.3
        u, v = dx * math.cos(g) + dy * math.sin(g), (-dx * math.sin(g) + dy * math.cos(g)) * rng.uniform(1.2, 2.0)
        flake = np.maximum(flake, (1 - np.hypot(u, v) / size) * size)
    flake = flake + .004 * s.noise(34, 73, 3) * (flake > -.02)
    gone = ramp(flake, -.0006, .0012)
    z = z - gone * into * (.0035 + .004 * ramp(flake, 0, .03))
    # 刻字：刀划开黑釉，露出陶胎；有深有浅，边上带崩口
    lines = ring_of_letters(spec['turn'], (.783, .150) if face else None)
    lines = [[(x + rng.normal() * .002, y + rng.normal() * .002) for x, y in g] for g in lines]
    dist, along = s.segments(lines)
    press = np.clip(.88 + .20 * np.interp(along, np.linspace(0, 40, 700), np.random.default_rng(i + 5).normal(size=700)), .5, 1.35)      # 下刀的轻重
    w = (.0112 if face else .0185) * press
    ragged = .0011 * s.noise(90, 74, 3) + .0008 * s.noise(300, 75, 2)
    cut = ramp(w + ragged - dist, -.0008, .0012) * into
    burr = ramp(w + .0042 + 3.2 * ragged - dist, -.001, .001) * ramp(s.noise(40, 76, 3), .55, .95) * into      # 刀口边上崩掉的釉
    z = z - cut * (.004 + (.007 if face else .0095) * np.clip(1 - dist / np.maximum(w, 1e-4), 0, 1) ** .8 * press) + .0008 * np.exp(-((dist - w - .003) / .0025) ** 2) * into * (1 - cut)
    # 擦痕：几道细的弧线
    hair = []
    for _ in range(int(9 + 14 * spec['wear'])):
        a, r, l, g = rng.uniform(0, 2 * math.pi), rng.uniform(.3, .84), rng.uniform(.05, .32), rng.uniform(0, math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        b = rng.uniform(-.5, .5)
        hair.append([(x + math.cos(g + b * t) * l * t, y + math.sin(g + b * t) * l * t) for t in np.linspace(-.5, .5, 7)])
    sd, sa = s.segments(hair, .012)
    scratch = ramp(.0022 - sd, -.0006, .0010) * ramp(np.interp(sa, np.linspace(0, 60, 1500), np.random.default_rng(i + 50).normal(size=1500)), -.5, .7) * into
    if spec['crack']:                                                               # 一道没断开的细裂纹
        a, r0, r1 = spec['crack']
        g, ang = [], a
        for r in np.linspace(r0, r1, 13):
            g.append((r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))))
            ang += rng.uniform(-1.3, 1.3) / max(r, .3)
        cd, _ = s.segments([g], .02)
        split = ramp(.0013 + .0005 * s.noise(60, 62, 2) - cd, -.0007, .0009)
        z = z - split * .012
    else: split = np.zeros_like(s.R)
    # 釉：厚的地方黑，薄的地方透红褐；顺着轮子刷，所以深浅也是一圈圈的
    rub = np.clip(ramp(s.noise(6, 77, 5) + .5 * turned, 1.25 - .55 * spec['wear'], 2.5) + ramp(s.noise(90, 78, 3), 1.95, 2.5) * .7, 0, 1) * spec['wear']
    glaze = into * (1 - gone) * (1 - cut) * (1 - .85 * burr)
    bare = np.clip(rub * .75 + scratch * .8, 0, 1)
    rim_near = np.minimum(PAD - s.R + wob, 1 if face else s.R - HUB + wob)
    thin = np.clip(.75 * np.exp(-np.clip(rim_near, 0, 9) / .011) + .42 * ramp(turned + .8 * s.noise(5, 79, 3), .75, 2.2) + .5 * np.exp(-np.clip(-flake, 0, 9) / .006), 0, 1)
    black = mix(mix(hexc('#1c1411'), hexc('#4a2818'), np.clip(thin * 1.25, 0, 1)[..., None]), hexc('#7d4526'), (np.clip(thin - .62, 0, 1) * 1.5)[..., None])
    black = black * (1 + .10 * s.noise(12, 80, 3))[..., None]
    # 断口
    raw, rf, rg = fracture_colour(s, 90)
    face_break = ramp(broken, -.0012, .0010)
    z = np.where(broken > 0, np.minimum(z, chip + (rf * .0014 + rg * .0005 + .0100 * s.facets(24, 95, 3)) * ramp(broken, 0, .012)), z)
    # 颜色合起来
    c = base * (1 - .55 * dark)[..., None]
    c = c * (1 - .35 * pits)[..., None] + (hexc('#f4e6cc') - c) * (.6 * lime)[..., None]
    worn = np.clip(np.exp(-np.clip(d, 0, 9) / .016) * .55 + ramp(fine + turned * .6, .8, 2.2) * .25, 0, 1)
    c = mix(c, hexc('#e6b684'), worn[..., None])
    c = c * (1 - .34 * np.exp(-(np.clip(np.where(s.R > (PAD + HUB) / 2, s.R - PAD - wob, HUB - s.R - wob), 0, 9) / .007)) * (1 - into))[..., None]                 # 釉边外面一道脏
    fresh = mix(hexc('#dca56e'), hexc('#f0cfa2'), np.clip(.5 + .35 * s.noise(60, 81, 3), 0, 1)[..., None])
    c = mix(c, fresh, (np.maximum(cut, burr * .9) * into)[..., None])
    c = mix(c, hexc('#cf935e') * (1 + .06 * fine)[..., None], (gone * into * (1 - cut))[..., None])
    g = (glaze * (1 - .72 * bare))
    c = mix(c, black, g[..., None])
    c = mix(c, raw, face_break[..., None])
    c = mix(c, hexc('#2a1a12'), (.8 * split)[..., None])
    gloss = g * (1 - face_break) * (1 - .45 * rub)
    rough = mix(.88, .23 + .08 * np.clip(s.noise(9, 82, 3), -1, 1) * .5 + .12 * rub, np.clip(gloss, 0, 1))
    cover = np.minimum(np.minimum(d, left), 1)
    if face:                                                                        # 头像坑和一圈彩釉
        ap = PIT * COS30
        q = six(s, .004) - ap
        inner, outer = WALL, WALL + RIM
        qo = six(s, .012) - ap
        edge = ramp(q, inner - .002, inner + .002) * (1 - ramp(qo + .0012 * s.noise(24, 83, 2), outer - .002, outer + .002))
        t = np.clip((q - inner) / RIM * 2 - 1, -1, 1)
        ground = cv2.GaussianBlur(z, (0, 0), n * .006)
        bead = ground - .003 + .030 * (1 - np.abs(t) ** 3.4) ** .60
        z = np.where(q < outer + .001, np.where(q > inner, mix(z, bead, edge), z), z)
        z = np.where(q <= inner, mix(-.062, ground, ramp(q, 0, inner) * .9), z)
        floor = 1 - ramp(q, inner - .003, inner + .001)
        body = lin(hexc(spec['glaze']))
        pool = np.clip(np.abs(t) ** 5 * .50 + .10 * s.noise(14, 84, 3), 0, 1)[..., None]
        enamel = srgb(body * (1.16 - .60 * pool)) * (1 + .04 * s.noise(40, 85, 3))[..., None]
        nib = ramp(s.noise(34, 86, 3) + np.abs(t) * .6, 2.5, 2.75)[..., None] * edge[..., None]                       # 彩釉也磕掉几点
        c = mix(c, mix(enamel, fresh, nib), edge[..., None])
        c = mix(c, hexc('#3a2519') * np.ones_like(c), floor[..., None])
        around_edge = np.exp(-np.clip(qo - outer, 0, 9) / .006) * (qo > outer - .002)
        c = c * (1 - .55 * around_edge)[..., None]
        rough = mix(mix(rough, .20 + .5 * nib[..., 0], edge), .9, floor)
        gloss = mix(mix(gloss, 1 - .8 * nib[..., 0], edge), 0, floor)
    else: cover = np.minimum(cover, hole)
    return dict(z=z.astype(np.float32), colour=lin(np.clip(c, 0, 1)), rough=np.clip(rough, .12, 1).astype(np.float32), gloss=np.clip(gloss, 0, 1).astype(np.float32), cover=cover.astype(np.float32), broken=face_break.astype(np.float32))


# ---------- 背面 ----------

BACK = [bite(-20, .108, .215, 9, (34, 24), (.052, .034, .034), (-16, .03)), bite(31, .092, .185, -11, (22, 40), (.045, .032, .032)),
        bite(150, .270, .50, -14, (40, 20), (.10, .06, .06), (18, -.06)), bite(238, .130, .30, 12, (24, 44), (.065, .04, .04)), bite(97, .055, .16, 0, (35, 35), (.035, .03, .03))]


def back(n):
    """十个人共用的背面：素陶，正面的黑釉从外沿和孔边流过来一点。右边写字、左下画画的地方压得平而干净"""
    s = Sheet(n, 77)
    rng = np.random.default_rng(4242)
    warp = tuple(.006 * s.noise(5, k, 2) + .0090 * s.facets(28, k + 1, 3) + .0008 * s.noise(130, k + 2, 2) for k in (1, 5000))
    busy = [(b['at'], 7 + 40 * b['wide']) for b in BACK]
    chip, broken, left = carve(s, BACK + nicks(rng, 16, (.006, .026), (.02, .08), busy), warp)
    out = 1 - .003 + .0040 * s.around(3, 5, 2) + .0009 * s.around(44, 6, 2)
    d = out - s.R
    # 写字的一列、画画的一块：起伏压低
    # 边上慢慢过渡，不然整片看时会露出一个方块
    wx, wy = s.X + .035 * s.noise(5, 97, 2), s.Y + .035 * s.noise(5, 98, 2)
    box = lambda x0, x1, y0, y1, soft: ramp(wx, x0 - soft, x0) * (1 - ramp(wx, x1, x1 + soft)) * ramp(wy, y0 - soft, y0) * (1 - ramp(wy, y1, y1 + soft))
    listed, drawn = box(.28, .94, -.20, .45, .19), box(-.14, .24, .29, .50, .14)
    calm = np.maximum(listed, drawn)
    quiet = 1 - .62 * calm
    still = 1 - .45 * listed                                                      # 列表那一块再压低四成多，字压在上面才清楚
    z = -.012 * s.R ** 2
    turned = s.rings(11, ((34, .55), (90, .55), (210, .5), (430, .4)), .0025)
    e = .034
    z = z - e * .85 * rounded(d, e)
    h = s.R - .252 - .0016 * s.around(2, 9, 1) - .0011 * s.around(11, 10, 2)
    lip = .020
    z = z - lip * .9 * rounded(h + lip * .5, lip)
    hole = h + .016
    base, fine, grit = clay(s, 60, '#cf935c', '#bb7b4b', '#dea870', .42)
    pits, dark, lime = s.specks(70, 520, .0010, .0056), s.specks(71, 5200, .0006, .0030), s.specks(72, 1500, .0008, .0052)
    z = z + (turned * .00066 * (1 - .30 * calm) + (fine * .00062 + .0009 * s.noise(38, 91, 3) * (1 - .55 * calm)) * quiet + grit * .00028) * still - pits * .0040 * (1 - calm)
    # 指痕：手指贴着转盘上的泥抹过去，留下几道浅浅的弧沟；还有两处按过的
    trace = np.zeros_like(s.R)
    for r, a, span, w, deep in ((.62, 214, 74, .026, .0050), (.675, 205, 58, .022, .0036), (.80, 262, 66, .030, .0046), (.70, 118, 46, .026, .0044), (.86, 70, 30, .022, .0032), (.47, 292, 52, .020, .0030)):
        away = np.abs((np.degrees(s.T) - a + 180) % 360 - 180) / (span / 2)
        rr = s.R - r - .010 * ((np.degrees(s.T) - a + 180) % 360 - 180) / (span / 2) - .003 * s.noise(9, 90, 2)
        trace = trace + deep * np.exp(-(rr / w) ** 2 * 1.6) * (1 - ramp(away, .55, 1)) - deep * .35 * np.exp(-((np.abs(rr) - w * 1.25) / (w * .35)) ** 2) * (1 - ramp(away, .5, .95))
    z = z - trace * (1 - calm)
    # 流过来的黑釉：正面浸釉时从外沿翻过来的一圈，宽窄不一，几处淌得长；捏着的三个指头底下没沾到。孔边一圈细的。
    deg = np.degrees(s.T)
    ang = lambda at: (deg - at + 180) % 360 - 180
    lobes = ramp(s.around(5, 100, 3), .15, 1.9)
    a_out = .026 + .062 * lobes ** 1.3 + .0065 * s.around(13, 101, 2) + .0018 * s.around(46, 102, 2)
    for at, long, w in ((-68, .105, 3.4), (-63, .055, 2.6), (74, .115, 3.6), (187, .15, 3.8), (193, .085, 3.0), (262, .075, 3.0)):      # 真淌下来的几道：细长，头是圆的
        a_out = a_out + long * np.exp(-np.abs(ang(at + 6 * (d - .05)) / w) ** 3.2)
    for at, w, deep in ((212, 4.6, .075), (223, 5.0, .085), (235, 4.4, .070)): a_out = a_out - (deep + .06) * np.exp(-(np.abs(ang(at)) / w) ** 4)
    reach = a_out - np.clip(d, 0, 9)
    # 孔边的釉只在左上淌下来两道：右边 0.275 起是字，下面是画，别处只留窄窄一圈
    roomy = ramp(np.abs(ang(222)), 118, 62)
    a_in = .0085 + .0012 * s.around(12, 111, 2) + roomy * (.004 + .0018 * s.around(4, 110, 2))
    for at, long, w in ((229, .033, 12), (203, .017, 7)): a_in = a_in + long * np.clip(1 - (np.abs(ang(at)) / w) ** 2.4, 0, 1) ** .75
    ring = np.clip(a_in, .003, 1) - h
    ring = np.minimum(ring, mix(.2618, .300, roomy) - s.R)                          # 收在 0.262 以内，左上最远到 0.30
    spot = np.full_like(s.R, -1)                                                   # 溅上去的几滴
    for a, r, size in ((-88, .80, .017), (-84, .755, .007), (196, .74, .021), (199, .69, .009), (191, .665, .005), (76, .79, .013), (81, .745, .006), (268, .47, .010), (147, .60, .008), (-60, .60, .006)):
        x, y = s.X - r * math.cos(math.radians(a)), s.Y - r * math.sin(math.radians(a))
        spot = np.maximum(spot, size * (1 + .16 * np.sin(3 * np.arctan2(y, x) + a) + .08 * np.sin(5 * np.arctan2(y, x) + r * 90)) - np.hypot(x, y))
    reach = np.maximum(reach, spot)
    flow = np.maximum(reach, ring) + .0005 * s.noise(60, 112, 2)
    flow = np.where(s.R < .2, -1, flow)
    glaze = ramp(flow, -.0004, .0012)
    lost = ramp(s.noise(26, 113, 4), 1.35, 1.6) * ramp(np.maximum(.03 - d, .004 - h), 0, .02)                       # 沿口磕掉的釉
    glaze = glaze * (1 - lost)
    flat = -.012 * s.R ** 2 - e * .85 * rounded(d, e) - lip * .9 * rounded(h + lip * .5, lip)
    z = mix(z, flat + (z - flat) * .05 + .0010 * s.noise(14, 115, 2), glaze)                       # 釉是流平的，把底下的砂和纹填掉
    z = z + (1 - lost) * ramp(flow, -.0012, .0058) * (.0017 + .0012 * np.exp(-((flow - .0085) / .0065) ** 2))          # 边是缓缓鼓起来的，太陡会闪出一圈毛刺
    thin = np.clip(np.exp(-np.clip(flow, 0, 9) / .0042) + .45 * ramp(s.noise(7, 114, 3), .5, 1.8), 0, 1)
    black = mix(mix(hexc('#1c1411'), hexc('#4a2818'), np.clip(thin * 1.2, 0, 1)[..., None]), hexc('#84492a'), (np.clip(thin - .60, 0, 1) * 1.6)[..., None])
    halo = np.exp(-np.clip(-flow, 0, 9) / .010) * (flow < .001) * .26
    # 断口
    raw, rf, rg = fracture_colour(s, 90)
    face_break = ramp(broken, -.0008, .0007)
    z = np.where(broken > 0, np.minimum(z, chip + (rf * .0017 + rg * .0009 + .0011 * s.noise(240, 96, 2) + .0075 * s.facets(30, 95, 3)) * ramp(broken, 0, .010)), z)
    c = base * (1 - .30 * dark * (1 - calm))[..., None]
    c = c * (1 - .28 * pits * (1 - calm))[..., None] + (hexc('#f7ead2') - c) * (.72 * lime * (1 - calm))[..., None]
    c = c * (1 + .035 * calm)[..., None]
    c = mix(c, hexc('#8a4c29'), halo[..., None])
    c = mix(c, hexc('#e6b684'), (.40 * np.exp(-np.clip(d, 0, 9) / .012))[..., None])
    c = mix(c, black, glaze[..., None])
    c = mix(c, raw, face_break[..., None])
    gloss = glaze * (1 - face_break)
    rough = mix(.90, .22 + .05 * np.clip(s.noise(9, 82, 3), -1, 1), gloss)
    cover = np.minimum(np.minimum(np.minimum(d, left), hole), 1)
    return dict(z=z.astype(np.float32), colour=lin(np.clip(c, 0, 1)), rough=np.clip(rough, .12, 1).astype(np.float32), gloss=gloss.astype(np.float32), cover=cover.astype(np.float32), broken=face_break.astype(np.float32))

"""格拉斯哥帮界面的画：桌子、摊开的回忆录、贴在书上的东西、蜡笔画的梁和云、每个人的腿、红蜡笔的颗粒。全部算出来，不用官方图的像素。
照 references/orgs/glasgow/Avg_55_i17_2.png（书）和 Avg_55_i13_3.png（画）的画法。
2026-12-29 起本子改用 art/orgs/glasgow/（真的搭出来渲），这里只当工具箱给 sheets.py 用，自己不再出图；红蜡笔的颗粒 red-full、red-loose 还是当初它出的。
书页的单位：横窗两页合起来 1221×765，竖窗 730×1039。"""
import json
import math
import os
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / 'site/orgs/glasgow/img'
OUT.mkdir(parents=True, exist_ok=True)
K = float(os.environ.get('K', 2.4))                 # 一个单位几个像素；试的时候 K=1.2 快四倍
SCALE = K / 2.4                                     # noise() 的大小都是按 2.4 写的
SEATS = ['摩根', '推进之王', '达格达', '因陀罗', '戴菲恩', '贝尔德', '卡铎尔']
MODES = {
    'wide': dict(w=1221, h=765, room=[96, 48, 126, 96], beam=[.668, .612], thick=57, x=[.105, .24, .385, .585, .705, .82, .935], hex=116, stand=54, leg=58, name=21, tall=False,
                 posts=[(.172, 118), (.462, 120), (.763, 116), (.878, 112)],
                 clouds=[(.265, .185, 1.05, 0), (.415, .125, 1.12, 1), (.61, .15, 1.15, 2), (.77, .115, 1.08, 3)], birds=[(.335, .085), (.527, .10), (.87, .16), (.905, .115), (.94, .07)]),
    'tall': dict(w=730, h=1039, room=[60, 40, 100, 80], beam=[.715, .697], thick=38, x=[.085, .223, .361, .499, .637, .775, .913], hex=88, stand=42, leg=40, name=18, tall=True,
                 posts=[(.154, 120), (.43, 122), (.706, 118)],
                 clouds=[(.2, .2, 1.1, 0), (.46, .135, 1.2, 1), (.74, .185, 1.15, 2)], birds=[(.62, .09), (.875, .1), (.93, .13)]),
}
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
lerp = lambda a, b, t: a + (b - a) * t
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def noise(h, w, size, seed, octaves=3, aspect=1.0):
    """一片软的随机起伏，均值 0、起伏约 1。size 是一团多大（像素），aspect 横向拉长几倍"""
    rng = np.random.default_rng(seed)
    size = size * SCALE
    total, weight = np.zeros((h, w), np.float32), 0
    for o in range(octaves):
        s = max(1.0, size / 2 ** o)
        gw, gh = max(2, int(w / (s * aspect)) + 3), max(2, int(h / s) + 3)
        g = rng.normal(size=(gh, gw)).astype(np.float32)
        total += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * .55 ** o
        weight += (.55 ** o) ** 2
    return total / math.sqrt(weight)


def polygon(h, w, points):
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(points) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255


def ragged(x0, y0, x1, y1, rough, seed, step=26, bend=0):
    """撕过、磨过的纸边：四条边各走一圈，歪一点"""
    rng = np.random.default_rng(seed)
    out = []
    for (ax, ay), (bx, by), (nx, ny) in [((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))]:
        n = max(3, int(math.hypot(bx - ax, by - ay) / step))
        walk = np.cumsum(rng.normal(size=n)) * rough * .22
        walk -= np.linspace(walk[0], walk[-1], n)
        for i in range(n):
            t = i / n
            d = walk[i] + rng.normal() * rough * .3 + bend * math.sin(math.pi * t)
            out.append((lerp(ax, bx, t) + nx * d, lerp(ay, by, t) + ny * d))
    return out


class Sheet:
    """一张带透明的画。往上叠东西：over(颜色, 盖住多少)"""

    def __init__(self, h, w):
        self.h, self.w = h, w
        self.c = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)

    def over(self, colour, mask):
        m = np.clip(mask, 0, 1)
        a = m + self.a * (1 - m)
        self.c = (np.asarray(colour, np.float32) * m[..., None] + self.c * (self.a * (1 - m))[..., None]) / np.maximum(a, 1e-5)[..., None]
        self.a = a

    def shade(self, mask, dark=.0):
        """已经画上的地方变暗；mask 是变多少"""
        self.c *= (1 - np.clip(mask, 0, 1) * (1 - dark))[..., None]

    def shadow(self, mask, blur, dx, dy, strong):
        """别的东西在它上面投的影子，画布上空的地方也有"""
        m = cv2.GaussianBlur(cv2.warpAffine(mask, np.float32([[1, 0, dx], [0, 1, dy]]), (self.w, self.h)), (0, 0), blur) * strong
        self.over(np.array([.05, .03, .02]), m * (1 - 0 * self.a))

    def save(self, name, quality=84):
        im = np.dstack([np.clip(self.c, 0, 1), np.clip(self.a, 0, 1)])
        rng = np.random.default_rng(1)
        im = im * 255 + rng.uniform(-.5, .5, im.shape)
        path = OUT / f'{name}.webp'
        Image.fromarray(np.clip(im + .5, 0, 255).astype(np.uint8), 'RGBA').save(path, quality=quality, method=6, alpha_quality=90)
        print(path.relative_to(ROOT), self.w, self.h, round(path.stat().st_size / 1024), 'KB')


def light(h, w, mode, room, pad=True):
    """灯在左上：每一点有多亮，1 是最亮处"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    px, py = (x / K - room[0]) / mode['w'], (y / K - room[1]) / mode['h']
    d = np.hypot((px - .2) * (1.0 if not mode['tall'] else .75), (py - .08) * (.8 if not mode['tall'] else .95))
    return np.clip(1.03 - .10 * sm(.05, .4, d) - .27 * sm(.26, 1.0, d), 0, 1.05)


# ---------- 桌子 ----------
def wood(h, w, seed):
    """旧木头：横着的一团团深浅，像刷子扫出来的"""
    a, b, c = noise(h, w, 26, seed, 3, 3.4), noise(h, w, 90, seed + 1, 2, 3), noise(h, w, 4, seed + 2, 2, 14)
    v = a * .75 + b * .45 + .12 * c
    col = lerp(hexc('#8a5c3a'), hexc('#6d4529'), sm(-.6, .1, v)[..., None])
    col = lerp(col, hexc('#472a1b'), sm(.42, .62, v)[..., None] * .85)
    col = lerp(col, hexc('#2b1912'), sm(1.05, 1.25, v)[..., None] * .7)
    col = lerp(col, hexc('#a8744a'), sm(.75, 1.2, -v)[..., None] * .6)
    return col * (1 + .035 * c)[..., None]


def desk():
    global SCALE
    SCALE = 1
    h, w = 1500, 2400
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    col = wood(h, w, 3)
    lit = np.clip(1.42 - .82 * np.hypot((x / w - .10) * .85, (y / h - .02) * 1.0), .3, 1.42) * sm(1.12, .72, y / h) ** .5
    col = col * lerp(np.array([.88, .86, .84]), np.array([1.2, 1.0, .8]), sm(.4, 1.4, lit)[..., None]) * lit[..., None]
    s = Sheet(h, w)
    s.over(col, np.ones((h, w)))
    s.save('desk', 80)
    SCALE = K / 2.4


def leopard(h, w, seed):
    """豹纹布：一格一团，深色的圈，圈里透一点棕"""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x += noise(h, w, 14.4, seed + 1, 2) * 2 * K
    y += noise(h, w, 14.4, seed + 2, 2) * 2 * K
    cell = 19.0 * K
    first, second = np.full((h, w), 1e9, np.float32), np.full((h, w), 1e9, np.float32)
    for j in range(-1, int(h / cell) + 2):
        for i in range(-1, int(w / cell) + 2):
            cx, cy = (i + rng.uniform(.15, .85) + (j % 2) * .5) * cell, (j + rng.uniform(.15, .85)) * cell
            d = np.hypot(x - cx, (y - cy) * rng.uniform(.85, 1.2))
            second = np.minimum(second, np.maximum(first, d))
            first = np.minimum(first, d)
    net = second - first
    col = np.tile(hexc('#a88f66'), (h, w, 1))
    col = lerp(col, hexc('#1b181c'), sm(3.4 * K, 4.6 * K, net)[..., None])
    col = lerp(col, hexc('#5c432c'), (sm(10 * K, 13 * K, net) * sm(-.2, .5, noise(h, w, 20, seed + 3)))[..., None] * .8)
    return col * (1 + .08 * noise(h, w, 3, seed + 4))[..., None]


def paper(h, w, seed):
    """旧纸：不打光的本色，和高低起伏（给侧光用）"""
    base = np.tile(hexc('#fae5bd'), (h, w, 1))
    n1, n2, n3 = noise(h, w, 420, seed), noise(h, w, 150, seed + 1), noise(h, w, 26, seed + 2)
    base = lerp(base, hexc('#e6c98c'), sm(.1, 1.5, n1)[..., None] * .38)
    base = lerp(base, hexc('#eccb8d'), sm(.4, 1.7, n2)[..., None] * .22)
    base *= (1 + .014 * n3 + .010 * noise(h, w, 3.4, seed + 3, 2))[..., None]
    return base, n3 * .06 + noise(h, w, 9, seed + 4) * .035


def stain(col, field, level, tint, strong):
    """一摊水渍：里面染一点色，边上一圈深"""
    inside = sm(level - .02, level + .03, field)
    rim = np.exp(-((field - level) / .035) ** 2)
    return lerp(col, tint, (inside * .22 * strong + rim * .42 * strong)[..., None])


def spine_of(mode, X, Y):
    """离书脊多远（单位），带正负；顺着书脊走到几成"""
    return (Y - mode['h'] / 2, X / mode['w']) if mode['tall'] else (X - mode['w'] / 2, Y / mode['h'])


def book(name):
    mode = MODES[name]
    L, T, R, B = mode['room']
    W, H = mode['w'], mode['h']
    w, h = int((L + W + R) * K), int((T + H + B) * K)
    s = Sheet(h, w)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = x / K - L, y / K - T
    at = lambda pts: [((px + L) * K, (py + T) * K) for px, py in pts]
    lit = light(h, w, mode, mode['room'])
    # 书在桌上的影子
    board = polygon(h, w, at(ragged(-46, -26, W + 46, H + 30, 5, 5)))
    s.shadow(board, 26 * K / 2, 8 * K, 26 * K, .9)
    s.shadow(board, 7 * K / 2, 3 * K, 8 * K, .7)
    # 封皮：黑，磨旧了
    leather = np.tile(hexc('#2a201a'), (h, w, 1)) * (1 + .22 * noise(h, w, 34, 11) + .10 * noise(h, w, 4, 12))[..., None]
    leather = lerp(leather, hexc('#6a5239'), sm(1.1, 1.8, noise(h, w, 60, 13, 3))[..., None] * .7)
    s.over(leather * lit[..., None], board)
    edge = board - np.clip(cv2.GaussianBlur(np.roll(board, 3, (0, 1)), (0, 0), 2.2), 0, 1)
    s.over(hexc('#8a6c48'), np.clip(edge, 0, 1) * .8 * lit)
    for bx, by, bw, bh, sd in ([(-44, H * .73, 40, H * .27, 21), (W + 6, H * .04, 38, H * .22, 22)] if not mode['tall'] else [(-40, H * .77, 34, H * .17, 21), (W + 6, H * .06, 32, H * .15, 22)]):
        m = polygon(h, w, at(ragged(bx, by, bx + bw, by + bh, 2.5, sd, 18)))
        s.shadow(m, 4 * K / 2, 2, 5, .6)
        ys, xs = np.nonzero(m > 0)
        a, b, c, e = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        cloth = np.zeros((h, w, 3), np.float32)
        cloth[a:b, c:e] = leopard(b - a, e - c, sd)
        s.over(cloth * lit[..., None], m)
    # 几层旧纸，越往下越暗、越参差
    for i, (grow, down, tone, rough) in enumerate([(24, 14, '#7c6240', 9), (17, 10, '#a08558', 7), (11, 7, '#8b7149', 7), (6, 4, '#c0a672', 5)]):
        m = polygon(h, w, at(ragged(-grow, -grow * .55, W + grow, H + grow * .5 + down, rough, 31 + i, 22)))
        s.shadow(m, 3 * K / 2, 2, 4, .75)
        body = np.tile(hexc(tone), (h, w, 1)) * (1 + .10 * noise(h, w, 40, 41 + i, 3, 3) + .05 * noise(h, w, 3, 51 + i, 1, 9))[..., None]
        s.over(body * lit[..., None], m)
        rim = np.clip(m - cv2.GaussianBlur(np.roll(m, 2, (0, 1)), (0, 0), 1.6), 0, 1)
        s.over(hexc('#e8d3a2'), rim * .5 * lit)
    # 正翻开的两页
    col, bump = paper(h, w, 61)
    d, along = spine_of(mode, X, Y)
    out = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y))
    rough = np.clip(sm(120, 6, out) + sm(60, 4, np.abs(d)) * .8, 0, 1)                        # 边上、书脊旁才脏，写字的地方干净
    # 大片泛黄：书脊右边、右下角最重
    col = lerp(col, hexc('#cfae62'), (sm(.2, 1.6, noise(h, w, 300, 70, 2) * .55 + rough * 1.25) * .52)[..., None])
    # 水渍：只有几摊，都从边上渗进来，边上一圈深
    for i, (size, level, tint, strong) in enumerate([(300, .55, '#a9854c', .8), (210, .75, '#94703f', .7)]):
        col = stain(col, noise(h, w, size, 71 + i, 2) * .5 + .06 * noise(h, w, 16, 75 + i, 2) + rough * 1.0 - .35, level, hexc(tint), strong)
    # 靠边的一簇簇霉点、擦掉的皮
    fleck = noise(h, w, 13, 81, 2, 1.4)
    col = lerp(col, hexc('#8b6a41'), (sm(1.55, 2.2, fleck + rough * .7 - .35) * rough)[..., None] * .42)
    col = lerp(col, hexc('#fdf0d2'), (sm(1.5, 2.2, noise(h, w, 20, 83, 3)) * rough)[..., None] * .5)
    col = lerp(col, hexc('#7a5530'), (sm(2.3, 3.0, noise(h, w, 8, 84, 2)) * (.15 + .55 * rough))[..., None])
    # 折痕
    rng = np.random.default_rng(9)
    folds = [((.56, .72), (1.02, .60)), ((.60, .05), (.79, .10)), ((-.02, .86), (.22, .62)), ((.70, 1.0), (.98, .80))] if not mode['tall'] else [((0, .42), (.55, .47)), ((.5, .93), (1.0, .86)), ((.62, .06), (1.0, .12))]
    for (ax, ay), (bx, by) in folds:
        a, b = np.array([ax * W, ay * H]), np.array([bx * W, by * H])
        u = (b - a) / np.linalg.norm(b - a)
        t = (X - a[0]) * u[0] + (Y - a[1]) * u[1]
        q = (X - a[0]) * -u[1] + (Y - a[1]) * u[0] + noise(h, w, 90, int(rng.integers(999))) * 2.2
        far = np.linalg.norm(b - a)
        fade = sm(-10, 40, t) * sm(far + 10, far - 60, t)
        bump += (np.exp(-np.abs(q) / 2.4) * np.sign(q) * .62 + np.exp(-np.abs(q) / 14) * .25 * np.sign(q)) * fade
    gx = cv2.Sobel(cv2.GaussianBlur(bump, (0, 0), 1.3), cv2.CV_32F, 1, 0) + cv2.Sobel(cv2.GaussianBlur(bump, (0, 0), 1.3), cv2.CV_32F, 0, 1)
    col = col * (1 + np.clip(gx * .05, -.16, .12))[..., None]
    # 书脊：两页往中间凹下去，一道深缝
    wander = noise(h, w, 60, 91) * .8
    dd = np.abs(d + wander)
    col *= (1 - .30 * np.exp(-dd / 11) - .12 * np.exp(-dd / 46))[..., None]
    col = lerp(col, hexc('#3a2817'), (np.exp(-(dd / 1.5) ** 2) * (.55 + .3 * noise(h, w, 40, 92)))[..., None].clip(0, .85))
    warm = lerp(np.array([.98, .95, .80]), np.array([1.03, 1.01, .95]), sm(.6, 1.0, lit)[..., None])
    top = polygon(h, w, at(ragged(0, 0, W, H, 2.0, 95, 20)))
    s.shadow(top, 4 * K / 2, 2, 4, .7)
    s.over(np.clip(col * lit[..., None] * warm, 0, 1), top)
    rim = np.clip(top - cv2.GaussianBlur(np.roll(top, -2, (0, 1)), (0, 0), 1.5), 0, 1)
    s.over(hexc('#8b6f42'), rim * .45)
    s.save(f'book-{name}', 86)


# ---------- 贴在书上的 ----------
def emblem(size):
    """帮派徽记画成一张灰度图：用自己描的矢量，不用官方图"""
    svg = (OUT.parent / 'badge.svg').read_text()
    import re
    d, box = re.search(r' d="([^"]+)"', svg).group(1), [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    k = size / max(box[2:]) * 8
    loops = []
    for part in re.findall(r'M[^M]+', d):
        v = [float(q) for q in re.findall(r'-?\d+\.?\d*', part)]
        loops.append(np.round((np.array(v).reshape(-1, 2) - box[:2]) * k).astype(np.int32))
    m = np.zeros((int(box[3] * k) + 1, int(box[2] * k) + 1), np.uint8)
    cv2.fillPoly(m, loops, 255)
    return cv2.resize(m, None, fx=1 / 8, fy=1 / 8, interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def turned(h, w, cx, cy, bw, bh, deg):
    """以 (cx, cy) 为心、转过 deg 度的一张纸上的坐标，-1 到 1"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(deg)
    dx, dy = x - cx, y - cy
    return (dx * math.cos(a) + dy * math.sin(a)) / bw * 2, (-dx * math.sin(a) + dy * math.cos(a)) / bh * 2


def bits(name):
    mode = MODES[name]
    L, T, R, B = mode['room']
    W, H = mode['w'], mode['h']
    w, h = int((L + W + R) * K), int((T + H + B) * K)
    s = Sheet(h, w)
    lit = light(h, w, mode, mode['room'])
    px = lambda v: v * K
    at = lambda X, Y: (px(X + L), px(Y + T))

    def scrap(X, Y, bw, bh, deg, tone, seed, rough=2.2, tough=.12):
        cx, cy = at(X, Y)
        a = math.radians(deg)
        pts = [(cx + (p - bw / 2) * K * math.cos(a) - (q - bh / 2) * K * math.sin(a), cy + (p - bw / 2) * K * math.sin(a) + (q - bh / 2) * K * math.cos(a)) for p, q in ragged(0, 0, bw, bh, rough, seed, 11)]
        m = polygon(h, w, pts)
        s.shadow(m, 5 * K / 2, 3 * K, 5 * K, .55)
        s.shadow(m, 1.6 * K / 2, 1.2 * K, 1.8 * K, .5)
        body = np.tile(hexc(tone), (h, w, 1)) * (1 + tough * noise(h, w, 46, seed + 1, 4) + .03 * noise(h, w, 3, seed + 2))[..., None]
        s.over(np.clip(body * lit[..., None], 0, 1), m)
        rim = np.clip(m - cv2.GaussianBlur(np.roll(m, 2, (0, 1)), (0, 0), 1.4), 0, 1)
        s.over(hexc('#f7e6bd') if tone[1] > '7' else hexc('#77654f'), rim * .55)
        return m, turned(h, w, cx, cy, bw * K, bh * K, deg)

    big = 1 if not mode['tall'] else .82
    # 左上：印着帮派徽记的旧纸，一条胶带斜压着
    size = 132 * big
    ex, ey = (12, 84) if not mode['tall'] else (14, 66)
    m, (u, v) = scrap(ex, ey, size, size, 9, '#ecc873', 101, 3.0)
    crumple = noise(h, w, 40, 103, 3)
    s.shade(m * sm(.4, 1.5, crumple) * .16)
    ink = emblem(int(size * K * .86))
    gu, gv = (u / .86 + 1) / 2 * ink.shape[1], (v / .86 * size / size + 1) / 2 * ink.shape[1] - (ink.shape[1] - ink.shape[0]) / 2
    stamp = cv2.remap(ink, gu.astype(np.float32), gv.astype(np.float32), cv2.INTER_AREA if False else cv2.INTER_LINEAR, borderValue=0)
    worn = sm(1.9, .9, noise(h, w, 12, 105, 3) + .5 * noise(h, w, 3, 106))
    s.over(hexc('#33251a') * lit[..., None], stamp * m * (.55 + .4 * worn))
    m, (u, v) = scrap(ex - 8 * big, ey - 34 * big, 176 * big, 25 * big, -47, '#6b5038', 111, 1.4, .10)
    s.shade(m * sm(.72, .95, np.abs(v)) * .35)
    # 左下：黑纸片和一块编织布，只压住书页的角
    m, (u, v) = scrap(-22, H * (.60 if not mode['tall'] else .665), 54 * big, 100 * big, 3, '#231f1e', 121, 2.4, .2)
    dots = sm(1.9, 2.3, noise(h, w, 7, 123, 1)) * sm(1.2, .2, np.hypot(u, v))
    s.over(hexc('#a99b82'), dots * m * .7)
    m, (u, v) = scrap(34 * big, H - 32 * big, 118 * big, 50 * big, -2, '#8c6b48', 131, 1.6, .1)
    row = v * 7.5
    weave = np.sin((u * 17 + (np.floor(row) % 2) * .9 + .3 * noise(h, w, 16, 133)) * math.pi) * .5 + .5
    s.over(hexc('#33211a') * lit[..., None], m * sm(.30, .62, weave * (.55 + .45 * np.cos((row % 1 - .5) * math.pi * 2)) + .10 * noise(h, w, 9, 134)) * .92)
    # 右边：一张空白的牌子，穿着线
    tx, ty = (W + 48, H * .24) if not mode['tall'] else (W + 40, H * .8)
    m, (u, v) = scrap(tx, ty, 88 * big, 88 * big, 31, '#c0a97a', 141, 1.8, .14)
    s.over(hexc('#7a7048'), m * sm(.3, 1.6, noise(h, w, 60, 143, 3)) * .35)
    for sx, sy in ((-.05, -.86), (.86, .1)):
        s.over(hexc('#17120e'), m * sm(.075, .055, np.hypot(u - sx, v - sy)))
    cx, cy = at(tx, ty)
    line = np.zeros((h, w), np.uint8)
    a = math.radians(31)
    hole = (cx + (-.05 * math.cos(a) + .86 * math.sin(a)) * 44 * big * K, cy + (-.05 * math.sin(a) - .86 * math.cos(a)) * 44 * big * K)
    pts = np.array([(hole[0], hole[1]), (hole[0] - 5 * K, hole[1] - 14 * K), (hole[0] + 3 * K, hole[1] - 30 * K), (hole[0] - 6 * K, hole[1] - 44 * K)], np.int32)
    cv2.polylines(line, [pts], False, 255, int(2.4 * K), cv2.LINE_AA)
    s.over(hexc('#15100d'), line.astype(np.float32) / 255)
    s.save(f'bits-{name}', 86)


# ---------- 蜡笔 ----------
class Crayon:
    """一张画纸：同一片纸的凹凸，凸的地方才沾得上蜡"""

    def __init__(self, h, w, seed=7):
        self.h, self.w = h, w
        self.tooth = noise(h, w, 3.1, seed, 2) * .8 + noise(h, w, 7, seed + 1, 2) * .45
        self.rng = np.random.default_rng(seed)
        self.sheet = Sheet(h, w)

    def curve(self, points, n=None, wobble=.8):
        """手画的线：过这几个点的软弧，抖一点。单位都是像素"""
        p = np.array(points, np.float32)
        t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        n = n or max(12, int(t[-1] / 5))
        q = np.linspace(0, t[-1], n)
        if len(p) > 2:
            from scipy.interpolate import PchipInterpolator
            xy = np.stack([PchipInterpolator(t, p[:, i])(q) for i in (0, 1)], 1)
        else:
            xy = np.stack([np.interp(q, t, p[:, i]) for i in (0, 1)], 1)
        slow = np.stack([np.interp(np.arange(n), np.linspace(0, n - 1, max(3, n // 9)), self.rng.normal(size=max(3, n // 9))) for _ in (0, 1)], 1)
        return xy + slow * wobble * K

    def ink(self, xy, width, press=1.0, taper=(.0, .0)):
        """一笔盖出来的深浅，0 到 1。width 像素"""
        n = len(xy)
        size = np.interp(np.arange(n), np.linspace(0, n - 1, max(3, n // 12)), 1 + self.rng.normal(size=max(3, n // 12)) * .13)
        u = np.linspace(0, 1, n)
        for end, amount in ((u, taper[0]), (1 - u, taper[1])):
            if amount:
                size = size * lerp(1 - amount, 1, np.clip(end / .12, 0, 1))
        big = 4
        x0, y0 = np.maximum(np.floor(xy.min(0) - width * 2 - 6), 0).astype(int)
        x1, y1 = np.minimum(np.ceil(xy.max(0) + width * 2 + 6), [self.w, self.h]).astype(int)
        if x1 <= x0 or y1 <= y0:
            return None
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        q = np.round((xy - [x0, y0]) * 16).astype(np.int32)
        for i in range(n - 1):
            cv2.line(m, tuple(int(v) for v in q[i]), tuple(int(v) for v in q[i + 1]), 255, max(1, int(round(width * size[i]))), cv2.LINE_AA, 4)
        dist = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5)
        core = sm(-.3, width * .34, dist) * 1.0
        tooth = self.tooth[y0:y1, x0:x1]
        cover = sm(-.34, .30, press * (core * 1.75 - .62) - tooth * .74)
        return (slice(y0, y1), slice(x0, x1)), cover * (dist > 0)

    def put(self, where, colour, cover):
        """只在这一小片上叠"""
        s = self.sheet
        m = np.clip(cover, 0, 1)
        old = s.a[where]
        a = m + old * (1 - m)
        s.c[where] = (np.asarray(colour, np.float32) * m[..., None] + s.c[where] * (old * (1 - m))[..., None]) / np.maximum(a, 1e-5)[..., None]
        s.a[where] = a

    def stroke(self, points, width, colour, press=1.0, wobble=.8, taper=(0, 0), strong=.93):
        got = self.ink(self.curve([(a, b) for a, b in points], wobble=wobble), width, press, taper)
        if got is None:
            return
        self.put(got[0], hexc(colour), got[1] * strong)


def rust(paper_, mask, lit, seed):
    """锈色平涂：锈斑、擦痕、纸的凹凸。mask 是涂到哪、多用力（0 到 1）"""
    h, w = paper_.h, paper_.w
    s = paper_.sheet
    base = lerp(hexc('#a65324'), hexc('#8d431c'), sm(-1, 1.2, noise(h, w, 60, seed, 3, 2.2))[..., None])
    blot = noise(h, w, 24, seed + 1, 3, 1.5) + .35 * noise(h, w, 8, seed + 2, 2)
    base = lerp(base, hexc('#673114'), sm(.62, .78, blot)[..., None] * .92)
    base = lerp(base, hexc('#7d3c18'), (sm(.25, .4, blot) * (1 - sm(.62, .78, blot)))[..., None] * .5)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    streak = noise(h, w, 5, seed + 3, 2, 1)
    slant = cv2.warpAffine(noise(h, w, 3.2, seed + 4, 1, 22), cv2.getRotationMatrix2D((w / 2, h / 2), 24, 1.0), (w, h), borderMode=cv2.BORDER_REFLECT)
    bare = sm(1.55, 2.1, slant + .25 * streak) * .55                      # 没涂到的一道道白茬
    cover = sm(-.5, .35, mask * 2.5 - 1.0 - paper_.tooth * .62) * sm(.02, .2, mask)
    s.over(np.clip(base * (.80 + .22 * lit[..., None]), 0, 1), cover * (1 - bare) * .95)


def geometry(name):
    mode = MODES[name]
    W, H = mode['w'], mode['h']
    beam = lambda X: lerp(mode['beam'][0], mode['beam'][1], X / W) * H
    seats = {}
    tall = mode['hex'] * 1.1547
    for n, fx in zip(SEATS, mode['x']):
        X = fx * W
        top = beam(X)
        stand = n == '达格达'
        seats[n] = dict(x=round(X, 1), y=round(top + (-mode['stand'] if stand else 5) - tall / 2, 1), beam=round(top, 1), stand=stand, name=round(top + mode['thick'] + mode['leg'] + 8, 1))
    return mode, beam, seats


INK = '#2b2019'


def drawing(name):
    """梁、柱子、云、羽兽一张；七个人的腿一张"""
    mode, beam, seats = geometry(name)
    W, H, th = mode['w'], mode['h'], mode['thick']
    w, h = int(W * K), int(H * K)
    lit = light(h, w, mode, [0, 0])
    p = Crayon(h, w)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    X, Y = x / K, y / K
    line = lambda pts: [(a * K, b * K) for a, b in pts]
    # 柱子：两三笔竖着拖下来，中间留着缝，底下越来越轻
    for i, (fx, down) in enumerate(mode['posts']):
        cx, top = fx * W, beam(fx * W) + th * .7
        force = np.zeros((h, w), np.float32)
        for j, off in enumerate((-8.5, -.5, 8)):
            bend = off + noise(h, 2, 160, 200 + i * 7 + j)[:, :1] * 1.0 + (Y - top) * [-.03, .02, .045][(i + j) % 3]
            end = top + down * [1.0, .93, 1.04][(i * 2 + j) % 3]
            one = sm(6.4, 4.2, np.abs(X - cx - bend)) * sm(top - 6, top + 2, Y) * sm(end + 6, end - 16, Y)
            force = np.maximum(force, one)
        rust(p, force * .9, lit, 210 + i)
    # 梁：上沿齐，下沿一道道斜茬，两头虚
    top = (beam(0) + (beam(W) - beam(0)) * X / W) + noise(4, w, 90, 231)[:1] * 1.6
    saw = (X / 34 + noise(4, w, 60, 232)[:1] * .5) % 1
    teeth = saw ** 1.6 * 8 * (.2 + .8 * sm(-.6, .8, noise(4, w, 200, 233)[:1]))
    low = top + th + teeth - 4 + noise(4, w, 40, 234)[:1] * 1.5
    ends = sm(6, 62, X + noise(h, w, 30, 235) * 9) * sm(W - 4, W - 52, X + noise(h, w, 30, 236) * 9)
    force = sm(-1.5, 3.5, Y - top) * sm(1.5, -2.5, Y - low) * (.42 + .58 * ends) * (ends > .02)
    rust(p, force, lit, 240)
    # 云
    # 云：绕一圈鼓包，每个鼓包是一段弧。[从哪, 鼓多高]，最后接回开头
    rings = [[(-46, 12, 17), (-50, -12, 13), (-28, -22, 17), (4, -22, 12), (22, -20, 17), (46, 0, 15), (28, 20, 12), (2, 19, 12), (-22, 21, 11)],
             [(-50, 6, 15), (-38, -14, 20), (-4, -20, 13), (16, -24, 18), (44, -14, 16), (50, 8, 13), (26, 18, 14), (-8, 17, 13), (-34, 18, 10)],
             [(-54, -2, 15), (-38, -20, 14), (-20, -20, 20), (18, -22, 15), (38, -14, 17), (56, 4, 12), (34, 16, 13), (4, 18, 15), (-28, 16, 13)]]
    puff = []
    for ring in rings:
        pts = []
        for (ax, ay, up), (bx, by, _) in zip(ring, ring[1:] + ring[:1]):
            mx, my, dx, dy = (ax + bx) / 2, (ay + by) / 2, bx - ax, by - ay
            far = math.hypot(dx, dy) or 1
            nx, ny = dy / far, -dx / far
            if nx * mx + ny * my < 0: nx, ny = -nx, -ny
            pts += [(ax, ay)] + [(ax + dx * t + nx * up * .62 * math.sin(math.pi * t) ** .8, ay + dy * t + ny * up * .62 * math.sin(math.pi * t) ** .8) for t in (.12, .3, .5, .7, .88)]
        puff.append(pts + [ring[0][:2], pts[1]])
    faces = [('arc', 'grin'), ('arc', 'smile'), ('arc', 'o'), ('arc', 'cat')]
    for fx, fy, size, kind in mode['clouds']:
        cx, cy = fx * W, fy * H
        shape = puff[kind % 3]
        flip = -1 if kind == 3 else 1
        put = lambda q, a=cx, b=cy, k=size, f=flip: [(a + u * k * f, b + v * k) for u, v in q]
        inside = cv2.GaussianBlur(polygon(h, w, line(put(shape))), (0, 0), 3 * K)
        s2 = sm(-.2, 1.0, noise(h, w, 50, 260 + kind, 3)) * .5 + .25
        p.sheet.over(hexc('#ecc765') * lit[..., None], inside * s2 * sm(1.4, -.6, p.tooth) * .75)
        p.stroke(line(put(shape)), 3.7 * K, INK, 1.05, .7)
        for ex in (-15, 13):
            p.stroke(line(put([(ex - 6, -2), (ex, -8), (ex + 6, -2)])), 3.2 * K, INK, 1.1, .4)
        mouth = {'smile': [(-6, 5), (0, 10), (6, 4)], 'grin': [(-8, 3), (-1, 11), (7, 2), (-1, 4), (-8, 3)], 'o': [(-5, 6), (0, 2), (4, 6), (0, 11), (-5, 6)], 'cat': [(-9, 4), (-5, 8), (-1, 4), (3, 8), (7, 3)]}[faces[kind][1]]
        p.stroke(line(put(mouth)), 3.2 * K, INK, 1.1, .4)
    # 羽兽：一个钩，底下一横
    for i, (fx, fy) in enumerate(mode['birds']):
        cx, cy = fx * W, fy * H
        a = [-.12, .1, -.2, .05, -.1][i % 5]
        put = lambda q: [(cx + (u * math.cos(a) - v * math.sin(a)) * 1.05, cy + (u * math.sin(a) + v * math.cos(a)) * 1.05) for u, v in q]
        p.stroke(line(put([(-15, -9), (-8, -4), (-2, 6)])), 3.3 * K, INK, 1.1, .4)
        p.stroke(line(put([(-2, 6), (4, -6), (18, -14)])), 3.3 * K, INK, 1.1, .4)
        p.stroke(line(put([(-15, 9), (0, 7), (17, 3)])), 3.3 * K, INK, 1.1, .4)
    p.sheet.c *= (.86 + .16 * lit)[..., None]
    p.sheet.save(f'draw-{name}', 86)

    q = Crayon(h, w, 17)
    r = mode['hex'] / 116
    for i, (n, s) in enumerate(seats.items()):
        cx, top = s['x'], s['beam']
        foot = top + th + mode['leg']
        g = 17 * r
        if s['stand']:
            for sx, lean in ((-1, -2), (1, 3)):
                q.stroke(line([(cx + sx * g * .9, top - mode['stand'] - 24 * r), (cx + sx * g + lean * .5, top - mode['stand'] * .4), (cx + sx * g + lean, top + 3)]), 7.4 * r * K, INK, 1.1, .9, (0, .15))
        else:
            for sx in (-1, 1):
                k = [0, 5, -4, 3, -3, 6, 2][i] * sx
                q.stroke(line([(cx + sx * g * .95, top - 14 * r), (cx + sx * g * 1.12, top + 10 * r), (cx + sx * g * (1.12 if sx < 0 else 1.35), top + th * .6), (cx + sx * g * (1.2 if sx < 0 else 1.62), top + th + 14), (cx + sx * g * (1.32 if sx < 0 else 1.85), foot + k)]), 7.4 * r * K, INK, 1.1, .9, (0, .2))
    q.sheet.c *= (.86 + .16 * lit)[..., None]
    q.sheet.save(f'legs-{name}', 86)


def grain():
    """红蜡笔的颗粒，能拼接。画线时一层实、一层更宽更稀"""
    n = 512
    rng = np.random.default_rng(3)
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2
    band = lambda size: (lambda v: (v - v.mean()) / v.std())(np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * np.exp(-f * size ** 2 * 12)).real)
    tooth = band(1.5) * .8 + band(3.4) * .5
    for name, level, strong in (('full', 1.05, .96), ('loose', .1, .8)):
        a = sm(-.5, .3, level - tooth) * strong
        col = lerp(hexc('#b3261a'), hexc('#8f1c12'), sm(-1, 1.5, band(5))[..., None])
        s = Sheet(n, n)
        s.over(col, a)
        s.save(f'red-{name}', 90)


def plan():
    out = {}
    for name in MODES:
        mode, beam, seats = geometry(name)
        out[name] = dict(w=mode['w'], h=mode['h'], room=mode['room'], hex=mode['hex'], name=mode['name'], thick=mode['thick'], leg=mode['leg'], beam=[round(beam(0), 1), round(beam(mode['w']), 1)], seats=seats)
    path = OUT.parent / 'plan.js'
    path.write_text('// tools/site/orgs/glasgow_book.py 写的，不手改：书多大、谁坐哪。单位是书页的单位，见那个脚本开头\nexport const PLAN = ' + json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    print(path.relative_to(ROOT))


if __name__ == '__main__':
    sys.exit('这是 2026-12-29 打磨以前的画法，直接跑会盖掉现在的图，所以关掉了。现在的本子用 art/orgs/glasgow/all.sh 出；旧图在 site/versions/v26-伦蒂尼姆打磨之前/。这个文件还留着，因为 art/orgs/glasgow/sheets.py 要用里面的噪声、蜡笔、豹纹和徽记。')

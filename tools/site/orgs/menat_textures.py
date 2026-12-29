"""米纳特哈玛仪界面的材质：壁画（宽窗、竖窗各一张）、灰泥的起伏、纸。都是自己画、自己算、自己渲的，没有用官方图的像素。
起伏先用 Blender 出：art/orgs/menat/wall.py，三样 plaster、lip、tile，放在 out/orgs/menat/。
壁画只存颜料本身的颜色，不带光：白天、夜里、哪里先显出来都由网页的着色器算（site/orgs/menat/wall.js），光怎么分布的数两边要一样。
用法：art/r.sh tools/site/orgs/menat_textures.py [wide|tall|paper|all]        产物在 site/orgs/menat/img/；每张壁画约一分钟"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur, map_coordinates

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT, IMG = ROOT / 'out/orgs/menat', ROOT / 'site/orgs/menat/img'
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255  # noqa: E731
lin = lambda c: c ** 2.2  # noqa: E731
# 每种窗口：画布左上角在设计稿的哪里、画布多大、一个设计稿像素几个图像素；倒三角、分层线、壁画底边、黑的到哪、棋盘从哪到哪
PLANS = {
    'wide': dict(at=(-280, -180), size=(2000, 1260), S=1.5, tri=(420, 1020, 720, 756), reg=540, foot=813, dark=356, check=(548, 634), sheet=(1440, 900)),
    'tall': dict(at=(-270, -310), size=(1360, 1800), S=1.5, tri=(110, 710, 410, 742), reg=740, foot=1048, dark=356, check=(572, 642), sheet=(820, 1180)),
}


def mural(mode):
    plan = PLANS[mode]
    (X0, Y0), (W, H), S = plan['at'], plan['size'], plan['S']
    TL, TR, MID, TIP = plan['tri']; REG, FOOT, DARK, (C0, C1) = plan['reg'], plan['foot'], plan['dark'], plan['check']
    wide = mode == 'wide'; SW, SH = plan['sheet']; HI, WI = int(H * S), int(W * S)
    rng = np.random.default_rng(5)
    def clouds(size, octaves=4, gain=.5):
        h, w, out = HI, WI, 0
        for i in range(octaves):
            s = max(size * S / 2 ** i, 1.2)
            n = rng.normal(size=(int(h / s) + 4, int(w / s) + 4))
            yy, xx = np.mgrid[0:h, 0:w]
            out = out + gain ** i * map_coordinates(n, [yy / s + .7, xx / s + .7], order=3, mode='nearest')
        return out / out.std()


    def left(y): return TL + (MID - TL) * (y + 60) / (TIP + 60)
    def right(y): return 2 * MID - left(y)


    # ---------- 颜料：一层层往上盖。每一层是颜色加形状，边缘用噪声咬毛 ----------
    wx, wy = clouds(7, 3) * .6, clouds(7, 3) * .6                      # 笔边的歪
    grid = np.mgrid[0:HI, 0:WI].astype(float)
    paint = np.zeros((HI, WI, 3)) + lin(rgb('#a79d92'))
    cover = np.zeros((HI, WI))                                      # 哪里有颜料（底下是灰泥）


    def lay(colour, shapes, alpha=1., rough=.32, soft=.4):
        """shapes：('poly', 点…)、('box', x0,y0,x1,y1,圆角)、('oval', x0,y0,x1,y1)、('pie', x0,y0,x1,y1,起,止)，设计稿坐标"""
        nonlocal paint, cover
        K = 2
        im = Image.new('L', (WI * K, HI * K)); d = ImageDraw.Draw(im); k = S * K
        for kind, *v in shapes:
            if kind == 'poly': d.polygon([((x - X0) * k, (y - Y0) * k) for x, y in v], fill=255)
            elif kind == 'box': d.rounded_rectangle([(v[0] - X0) * k, (v[1] - Y0) * k, (v[2] - X0) * k, (v[3] - Y0) * k], (v[4] if len(v) > 4 else 0) * k, fill=255)
            elif kind == 'oval': d.ellipse([(v[0] - X0) * k, (v[1] - Y0) * k, (v[2] - X0) * k, (v[3] - Y0) * k], fill=255)
            elif kind == 'pie': d.pieslice([(v[0] - X0) * k, (v[1] - Y0) * k, (v[2] - X0) * k, (v[3] - Y0) * k], v[4], v[5], fill=255)
            elif kind == 'cut': d.rounded_rectangle([(v[0] - X0) * k, (v[1] - Y0) * k, (v[2] - X0) * k, (v[3] - Y0) * k], (v[4] if len(v) > 4 else 0) * k, fill=0)
        m = np.asarray(im.resize((WI, HI), Image.BOX), float) / 255
        m = map_coordinates(m, [grid[0] + wy * rough * S, grid[1] + wx * rough * S], order=1, mode='nearest')
        m = blur(m, soft * S * .6) * alpha
        c = lin(rgb(colour)) if isinstance(colour, str) else colour
        paint = paint * (1 - m[..., None]) + c * m[..., None]
        cover = np.maximum(cover, m)


    def trapezoid(y0, y1, inset=0):
        return ('poly', (left(y0) + inset, y0), (right(y0) - inset, y0), (right(y1) - inset, y1), (left(y1) + inset, y1))


    # 上层：左右两片墙，颜色都灰，形状靠很淡的深浅
    lay('#9a9091', [('box', X0 - 20, Y0 - 20, MID + 20, REG)])
    lay('#aea699', [('box', MID - 20, Y0 - 20, X0 + W + 20, REG)])
    UP = REG - 154                                                                 # 矮拱从这里开始，上面的格子、圆角框都量着它摆
    for flip in (0, 1):
        X = (lambda x: SW - x) if flip else (lambda x: x)
        B = lambda x0, y0, x1, y1, r=0: ('box', min(X(x0), X(x1)), y0, max(X(x0), X(x1)), y1, r)  # noqa: E731
        O = lambda x0, y0, x1, y1: ('oval', min(X(x0), X(x1)), y0, max(X(x0), X(x1)), y1)  # noqa: E731
        dark, pale, warm = ('#75696d', '#aea4a4', '#837a72') if not flip else ('#8f8574', '#cdc7ba', '#a2947a')
        lay(warm, [B(X0 - 20, Y0 - 20, 96, UP - 6)], .5)                                                             # 最边上一条，一格格的
        lay(dark, [B(6, 86, 40, 150), B(50, 86, 84, 150), B(6, 160, 84, 172)], .6)
        lay(dark, [('pie', *([X(84), X(6)] if flip else [6, 84])[:1], 160 + k * 52, *([X(84), X(6)] if flip else [6, 84])[1:], 238 + k * 52, 0, 180) for k in (0, 1)], .7)
        lay(pale, [('pie', *([X(66), X(24)] if flip else [24, 66])[:1], 178 + k * 52, *([X(66), X(24)] if flip else [24, 66])[1:], 220 + k * 52, 0, 180) for k in (0, 1)], .6)
        lay(dark, [B(6, 332, 84, 346), B(6, 354, 84, 368), B(X0 - 20, 100, -8, 300), B(-120, 320, -8, 340)], .55)
        lay(warm, [B(112, 64, 900, 300, 34)], .48); lay(pale, [B(126, 78, 900, 286, 26)], .42)                       # 一层套一层的圆角框
        lay(warm, [B(150, 102, 900, 262, 20)], .42); lay(pale, [B(162, 114, 900, 250, 14)], .30)
        lay(dark, [B(112, 318, 330, 336, 9), B(112, 344, 262, 360, 8)], .55)
        lay(dark, [B(350, 318, 900, 324), B(282, 344, 900, 348)], .4)
        lay(pale, [B(X0 - 20, UP - 12, MID, UP - 2)], .6)
        n = range(-6, 12)                                                                                             # 一排矮拱和小柱
        lay(warm, [B(X0 - 20, UP - 2, MID, REG - 28)], .35)
        arch = lambda i, a, y0, y1: ('pie', min(X(i * 62 - a), X(i * 62 + a)), y0, max(X(i * 62 - a), X(i * 62 + a)), y1, 180, 360)  # noqa: E731
        lay(dark, [arch(i, 27, UP + 6, UP + 60) for i in n], .66); lay(pale, [arch(i, 15, UP + 18, UP + 48) for i in n], .35)
        lay(dark, [B(-27 + i * 62, UP + 33, 27 + i * 62, UP + 40) for i in n], .5)
        lay(warm, [B(-20 + i * 62, UP + 48, 20 + i * 62, REG - 32) for i in n], .55); lay(dark, [B(-7 + i * 62, UP + 48, 7 + i * 62, REG - 32) for i in n], .55)
        lay(pale, [B(-27 + i * 62, UP + 48, -23 + i * 62, REG - 32) for i in n], .4)
        lay(pale, [B(X0 - 20, REG - 32, MID, REG - 22)], .7); lay(dark, [B(X0 - 20, REG - 14, MID, REG)], .5)

    # 下层
    PANELS = ((-420, -270), (-260, -150), (-140, -20), (-10, 128), (138, 286), (1212, 1318), (1328, 1476), (1486, 1600), (1610, 1730)) if wide else ((-420, -170), (-160, -20), (-10, 150), (838, 980), (990, 1100))
    PL, PR = (138, 286) if wide else (-10, 150), (1212, 1318) if wide else (838, 980)
    lay('#414e4c', [('box', X0 - 20, REG, X0 + W + 20, FOOT + 30)])
    lay('#2d383c', [('box', PL[1] + 4, (REG + FOOT) / 2 + 14, PR[0] - 22, FOOT + 30)], .7)
    for x0, x1 in PANELS:
        h3 = (FOOT - REG - 25) / 3
        for y0, y1 in ((REG + 12 + j * h3, REG + j * h3 + h3) for j in range(3)):
            lay('#273034', [('box', x0, y0, x1, y1, 14)], .85); lay('#54563f' if (x0 // 10 + int(y0 // h3)) % 2 else '#40504e', [('box', x0 + 8, y0 + 8, x1 - 8, y1 - 8, 9)], .8)
    def ribbon(y, x0, x1, t, amp=9, long=150):
        xs = np.arange(x0, x1 + 1, 5.); c = y + amp * np.sin((xs - x0) / long * 2 * np.pi)
        return ('poly', *zip(xs, c - t / 2), *zip(xs[::-1], c[::-1] + t / 2))
    lay('#69756b', [ribbon(REG + 32 + j * 34, MID + 86, PR[0] - 8 if wide else MID + 330, 15) for j in range(4)], .62, soft=.8)

    # 旧颜料一块深一块浅，绿里透蓝、透赭
    patch, patch2 = clouds(60, 4, .6), clouds(34, 4, .65)
    low = np.clip((grid[0] / S + Y0 - REG) * 2, 0, 1)
    for field, c, k in ((patch, '#2d3f49', .42), (patch2, '#5d5442', .20), (-patch2, '#53625a', .24)):
        m = np.clip((field - .55) * 1.4, 0, 1) * low * k
        paint = paint * (1 - m[..., None]) + lin(rgb(c)) * m[..., None]

    # 倒三角
    lay('#5c5640', [trapezoid(Y0 - 20, TIP - .1, -4.5)], .85)
    lay('#1d1f22', [trapezoid(Y0 - 20, TIP - .1, -2.4)])
    lay('#9b9388', [trapezoid(Y0 - 20, TIP - .1, 1)])
    lay('#6e665f', [trapezoid(Y0 - 20, DARK + 10, 12)])
    lay('#0c1318', [trapezoid(Y0 - 20, 66, 18)]); lay('#3a3524', [trapezoid(72, 152, 18)]); lay('#4a4344', [trapezoid(158, DARK, 18)])
    lay('#101c23', [('poly', (MID + 150, Y0 - 20), (right(66) - 18, Y0 - 20), (right(66) - 18, 66), (MID + 150, 66))], .9)
    lay('#3f3a3a', [trapezoid(262, DARK, 18)], .6)
    lay('#6b645c', [('box', MID - 126, Y0 - 20, MID + 126, DARK)])
    lay('#18272a', [('box', MID - 120, Y0 - 20, MID + 120, DARK - 6)])
    lay('#0b1114', [('poly', (MID - 80, Y0 - 20), (MID + 80, Y0 - 20), (MID + 44, 268), (MID - 44, 268))], .92); lay('#2a4144', [('pie', MID - 44, 224, MID + 44, 312, 180, 360)], .8)
    lay('#1b3030', [('box', MID - 120, 300, MID + 120, DARK - 6)], .7)
    lay('#cbc2b2', [('box', MID - 109 + i * 22, DARK - 6, MID - 98 + i * 22, DARK + 4) for i in range(10)], .9)
    lay('#857c6c', [('poly', (x, y), (x + 17, y + 32), (x - 17, y + 32)) for y, n in ((DARK + 28, 5), (DARK + 68, 4), (DARK + 108, 4), (DARK + 148, 3)) for x in [MID + (i - (n - 1) / 2) * 46 for i in range(n)]], .5)
    lay('#a59c8d', [trapezoid(C0, C1, 1)])
    b = 19.
    ch = (C1 - C0) / 3; P0 = lambda x, y: (min(max(x, left(y) + 2), right(y) - 2), y)  # noqa: E731
    cells = [('poly', P0(MID + i * b, C0 + j * ch), P0(MID + (i + 1) * b, C0 + j * ch), P0(MID + (i + 1) * b, C0 + (j + 1) * ch), P0(MID + i * b, C0 + (j + 1) * ch)) for i in range(-6, 6) for j in range(3) if (i + j) % 2 == 0 and right(C0 + j * ch) - 4 > MID + i * b and left(C0 + j * ch) + 4 < MID + (i + 1) * b]
    lay('#f4efe4', cells)
    lay('#f8f4ea', [trapezoid(C1, TIP - .1, 1)])
    t = (TIP - C1) / 122
    lay('#92876e', [('poly', *[(MID + x, C1 + y * t) for x, y in ((-14, 0), (14, 0), (16, 18), (9, 34), (16, 50), (7, 66), (0, 103), (-7, 66), (-16, 50), (-9, 34), (-16, 18))])], .9)
    for s in (-1, 1): lay('#e6dbb0', [('poly', (MID + s * (right(REG - 8) - MID + 12), REG - 8), (MID + s * (right(REG - 8) - MID + 78), REG - 8), (MID + s * (right(REG - 8) - MID + 78), REG + 10), (MID + s * (right(REG + 10) - MID + 12), REG + 10))], .85)


    def bird(x, y, k, s=1):
        P = lambda *q: ('poly', *[(x + s * a * k, y + b * k) for a, b in q])  # noqa: E731
        lay('#fbf7ee', [P((-6, 6), (-20, -34), (12, -10), (18, 2)), P((-50, -8), (-6, -4), (14, 6), (-10, 12)), P((-34, 34), (-48, 40), (-40, 26))])
        lay('#584a35', [P((-34, 30), (4, 2), (32, -6), (52, -10), (34, 2), (10, 22), (-20, 34))])
    for q in (((1346, 420, .95, 1), (1406, 362, .6, 1), (1290, 446, .5, 1), (62, 474, .8, -1), (22, 430, .45, -1)) if wide else ((742, 690, .7, 1), (784, 652, .45, 1), (70, 690, .7, -1), (34, 652, .42, -1))): bird(*q)

    # 猫：白头、黄绿身子，尖耳
    cx, cy = (1390 if wide else 784), FOOT
    P = lambda q: ('poly', *[(cx + a, cy + b) for a, b in q])  # noqa: E731
    lay('#c6cb78', [P(((-19, -34), (-12, -62), (12, -62), (19, -34), (15, 0), (9, 0), (6, -16), (-6, -16), (-9, 0), (-15, 0)))])
    lay('#e4e69d', [P(((-21, -30), (-15, -34), (-9, 0), (-15, 0))), P(((21, -30), (15, -34), (9, 0), (15, 0)))])
    lay('#a9b257', [('oval', cx - 10, cy - 50, cx + 10, cy - 18)], .8)
    lay('#f6f3ea', [P(((-12, -90), (0, -80), (12, -90), (12, -70), (6, -64), (13, -52), (0, -46), (-13, -52), (-6, -64), (-12, -70)))])
    lay('#8d8877', [P(((-7, -68), (7, -68), (4, -62), (-4, -62)))], .8)

    # ---------- 料子 ----------
    grain = rng.normal(size=(HI, WI)); grain = blur(grain, .7) + .7 * blur(rng.normal(size=grain.shape), 1.5) / .19 * .28; grain /= grain.std()
    mott, big, fine = clouds(26, 4, .62), clouds(170, 3), clouds(5, 2)
    plain = lin(rgb('#ded7ca')) * (1 + .03 * mott + .04 * big)[..., None]
    lip = np.asarray(Image.open(OUT / 'lip.png'), float)
    x0 = round((1000 - (W / 2 if wide else MID - X0 + 20)) * S)                     # 从那一条 2000 宽的里取哪一段
    lip = np.asarray(Image.fromarray((lip / np.median(lip)).astype('f')).resize((int(2000 * S), int(170 * S)), Image.BICUBIC))[:, max(0, x0):max(0, x0) + WI]
    relief = np.ones((HI, WI)); top = int((FOOT - 60 - Y0) * S); n = min(HI - top, lip.shape[0]); fade = np.clip(np.minimum(np.arange(n) / 20., (n - np.arange(n)) / 40.), 0, 1)[:, None]
    relief[top:top + n] = 1 * (1 - fade) + lip[:n] * fade
    s0 = np.clip(((grid[1] / S + X0) / SW - .6) * 4, 0, 1)
    # 颜料没了的地方：壁画下沿以下，和磨掉的小片
    edge = np.load(OUT / 'lip_edge.npy')[((np.arange(WI) + max(0, x0)) / S * 2).astype(int)]
    below = np.clip((grid[0] / S + Y0 - (FOOT - 60 + edge[None])) / .8 + .5, 0, 1)
    wear = np.clip((mott * .6 + fine * .6 + big * .45 - 3.05) * 2.6, 0, 1) * .7
    near = np.clip(1 - (FOOT - grid[0] / S - Y0) / 46, 0, 1); wear = np.maximum(wear, np.clip((mott * .8 + fine * .5 + near * 1.9 - 2.5) * 1.8, 0, 1) * .75)
    bare = np.maximum(below, wear)
    paint = paint * np.clip(1 + .19 * grain + .05 * mott + .07 * big, .4, 2.)[..., None]
    spots = np.clip((clouds(3.2, 2) + .5 * mott - 3.0) * 2, 0, 1) * s0 * .8        # 亮墙上溅的深点
    paint = paint * (1 - spots[..., None] * .7)
    albedo = paint * (1 - bare[..., None]) + plain * bare[..., None]
    albedo = albedo * (np.clip(relief, .2, 2.) ** (1.15 + .35 * below))[..., None]
    Image.fromarray((np.clip(albedo * .8, 0, 1) ** (1 / 2.2) * 255 + rng.uniform(0, 1, (HI, WI, 1))).clip(0, 255).astype('uint8')).save(IMG / f'wall-{mode}.webp', quality=86, method=6)      # 存之前乘 .8，免得亮的地方顶到头



def paper():
    """灰泥起伏的小砖（四边接得上），和导览页的纸：只存深浅"""
    tile = np.asarray(Image.open(OUT / 'tile.png'), float); tile = tile / np.median(tile)
    Image.fromarray((np.clip(tile, .4, 1.6) - .4).__mul__(255 / 1.2).astype('uint8')).save(IMG / 'plaster.webp', quality=84, method=6)
    rng, n = np.random.default_rng(9), 768
    g = lambda *s: (lambda v: v / v.std())(blur(rng.normal(size=(n, n)), s, mode='wrap'))  # noqa: E731
    fibre = np.maximum(g(.7, 7), 1.2) + np.maximum(g(7, .7), 1.2) + np.maximum(g(3.5, 3.5), 1.6)            # 横的竖的短纤维，和一点浆块
    v = g(.8, .8) * .40 + (fibre - fibre.mean()) / fibre.std() * .35 + g(26, 26) * .45
    Image.fromarray(np.clip(128 + v * 26, 0, 255).astype('uint8')).save(IMG / 'paper.webp', quality=84, method=6)


if __name__ == '__main__':
    IMG.mkdir(parents=True, exist_ok=True)
    want = sys.argv[1] if len(sys.argv) > 1 else 'all'
    for name in ('wide', 'tall'):
        if want in (name, 'all'): mural(name)
    if want in ('paper', 'all'): paper()
    for f in sorted(IMG.glob('*.webp')): print(f.name, f.stat().st_size // 1024, 'KB')

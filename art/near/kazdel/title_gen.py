"""画“卡兹戴尔”四个标题字，写成 title.svg。不用字体：每一笔都是自己定的多边形。
宋体骨架，横细竖重；笔画两头带刺；“卡”的竖挑成国徽那样一对往外弯的长角，“戴”的斜钩往下拖成刺；边缘像被火舔掉；上半冷灰白，下半映着炉火。
用法：art/r.sh art/near/kazdel/title_gen.py"""
import pathlib, numpy as np, cv2
W, H, K = 3860, 1320, 1; M = np.zeros((H * K, W * K), np.uint8)
rng = np.random.default_rng(5)
def poly(P): cv2.fillPoly(M, [np.round(np.array(P, float) * K * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
def heng(x0, x1, y, t=50, peak=54, dy=-10):
    """横：左头削尖，右头一个宋体的三角，尖角挑出去"""
    y1 = y + dy; poly([(x0 - 46, y + t * .30), (x0 + 26, y - t / 2), (x1 - 118, y1 - t / 2), (x1 - 62, y1 - t / 2 - peak), (x1 - 20, y1 - t / 2 - peak * .42), (x1 + 46, y1 + t * .12), (x1 - 10, y1 + t / 2), (x0 + 6, y + t / 2)])
def shu(x, y0, y1, w=92, tip=70, head=26):
    """竖：上头左边一根小刺，下头收成匕首尖"""
    poly([(x - w / 2 - head, y0 - 14), (x - w * .1, y0 + 4), (x + w / 2 + head * .5, y0 - 30), (x + w / 2, y0 + 36), (x + w * .46, y1 - tip), (x + w * .06, y1 + 34), (x - w * .42, y1 - tip * .8), (x - w / 2, y0 + 44)])
def curve(P, ws, n=60):
    """一笔弯的：P 是贝塞尔的三或四个点，ws 是沿线的粗细"""
    P = np.array(P, float); t = np.linspace(0, 1, n)[:, None]
    q = (1 - t) ** 2 * P[0] + 2 * t * (1 - t) * P[1] + t ** 2 * P[2] if len(P) == 3 else (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t ** 2 * (1 - t) * P[2] + t ** 3 * P[3]
    d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; nr = np.stack([-d[:, 1], d[:, 0]], -1); w = np.interp(t[:, 0], np.linspace(0, 1, len(ws)), ws)[:, None] / 2; poly(np.concatenate([q + nr * w, (q - nr * w)[::-1]]))
def dot(x0, y0, x1, y1, w=86, b=.12):
    """点：头尖身宽，像一片菱形的刺"""
    m = np.array([(x0 + x1) / 2 + (y1 - y0) * b, (y0 + y1) / 2 - (x1 - x0) * b]); curve([(x0, y0), m, (x1, y1)], [6, w * .55, w, w * .86, 8])
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)

def ka(o):
    x = o + 420; shu(x, 330, 600, 96, 10, 0); heng(x + 20, o + 730, 440, 52); heng(o + 40, o + 850, 640, 58, 62); shu(x, 640, 1190, 96, 130, 0); dot(x + 66, 770, x + 300, 965, 92)
    for g in (-1, 1): curve([(x + g * 22, 392), (x + g * 150, 300), (x + g * 28, 190), (x + g * 96, 40)], [54, 58, 44, 26, 3])          # 一对长角
def zi(o):
    dot(o + 250, 215, o + 362, 372, 74); curve([(o + 640, 180), (o + 612, 290), (o + 520, 385)], [6, 60, 62, 8]); heng(o + 40, o + 860, 440, 54, 60)
    for a in (o + 60, o + 480):
        curve([(a + 205, 480), (a + 150, 610), (a + 30, 692)], [70, 74, 62, 40]); curve([(a + 14, 690), (a + 130, 700), (a + 262, 652)], [40, 54, 46, 8])
        curve([(a + 330, 590), (a + 220, 830), (a + 22, 1006)], [76, 78, 66, 44]); curve([(a + 6, 1004), (a + 150, 1016), (a + 312, 940)], [44, 58, 50, 10]); dot(a + 246, 830, a + 388, 1105, 92)
def dai(o):
    heng(o + 120, o + 500, 285, 44, 46); shu(o + 300, 180, 420, 84, 6, 20); heng(o + 30, o + 930, 432, 50, 58)
    x0, x1, y0, y1 = o + 130, o + 486, 500, 712; shu(x0, y0, y1 + 20, 60, 20, 14); shu(x1, y0, y1 + 20, 66, 20, 0); xm = (x0 + x1) / 2
    for y, t in ((y0 + 10, 36), ((y0 + y1) / 2 + 8, 32), (y1 + 2, 36)): poly([(x0, y - t / 2), (x1, y - t / 2), (x1, y + t / 2), (x0, y + t / 2)])
    poly([(xm - 26, y0), (xm + 26, y0), (xm + 26, y1), (xm - 26, y1)])
    heng(o + 110, o + 520, 800, 40, 36); shu(o + 224, 752, 915, 58, 6, 10); shu(o + 398, 752, 915, 58, 6, 10); heng(o + 40, o + 566, 918, 46, 42); curve([(o + 236, 950), (o + 196, 1040), (o + 66, 1128)], [66, 62, 6]); dot(o + 384, 950, o + 546, 1112, 78)
    curve([(o + 610, 172), (o + 640, 640), (o + 742, 900), (o + 972, 1280)], [40, 96, 104, 106, 92, 56, 6]); curve([(o + 862, 1066), (o + 926, 1010), (o + 938, 846)], [78, 46, 4])          # 斜钩，尾巴拖成刺
    curve([(o + 868, 520), (o + 800, 800), (o + 590, 1010)], [74, 76, 54, 5]); dot(o + 742, 196, o + 884, 352, 80)
def er(o):
    curve([(o + 330, 160), (o + 240, 340), (o + 70, 480)], [84, 84, 62, 5]); heng(o + 196, o + 836, 372, 54, 58); curve([(o + 812, 352), (o + 800, 440), (o + 700, 530)], [60, 70, 5])
    x = o + 452; shu(x, 420, 1100, 98, 30, 14); curve([(x + 46, 1010), (x + 20, 1200), (x - 180, 1016)], [60, 92, 60, 4]); curve([(o + 270, 640), (o + 210, 860), (o + 40, 1040)], [92, 88, 64, 5]); dot(o + 600, 630, o + 846, 1010, 108, .06)
for f, o in ((ka, 40), (zi, 980), (dai, 1958), (er, 2936)): f(o)

# 边缘烧缺：细碎的毛边，越往下缺得越多，另外咬掉几口
yy, xx = np.mgrid[0:H * K, 0:W * K].astype(np.float32); n = lambda s, q: (lambda a: a / a.std())(G(np.random.default_rng(q).normal(size=M.shape), s)); low = np.clip((yy / K - 350) / 750, 0, 1)
sd = cv2.distanceTransform((M > 127).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((M <= 127).astype(np.uint8), cv2.DIST_L2, 5); sd = G(sd, 1.6) + 6 + n(6, 1) * (.9 + 1.5 * low) + n(20, 2) * (.9 + 2.0 * low); bite = np.clip(n(22, 3) - 2.05 + low * .50, 0, 1) * 34; F = (sd - bite > 0).astype(np.uint8)
num, lab, st, _ = cv2.connectedComponentsWithStats(F); [F.__setitem__(lab == i, 0) for i in range(1, num) if st[i, 4] < 3000]

# 颜色分成一条条起伏的带子：上冷灰白，下炉火橙
STOPS = [(0, '#d6d2d8'), (.34, '#c4bcc0'), (.52, '#c2a294'), (.66, '#d08659'), (.80, '#e46e38'), (.92, '#c9532a'), (1, '#8e3820')]; hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float); v = np.clip((yy / K - 60) / 1180 + n(60, 4) * .022, 0, 1); NB = 22; out = []
for b in range(NB):
    a0, a1 = b / NB, (b + 1) / NB; m = ((v >= a0 - .0001) & (v <= a1)).astype(np.uint8); m = cv2.dilate(m, np.ones((7, 7), np.uint8)) & F; cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); d = ''
    for c in cs:
        if len(c) < 8: continue
        q = cv2.approxPolyDP(c, .9, True)[:, 0] / K; d += 'M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in q) + 'Z' if len(q) > 2 else ''
    t = (a0 + a1) / 2; col = np.array([np.interp(t, [s[0] for s in STOPS], [hx(s[1])[i] for s in STOPS]) for i in range(3)]).round().astype(int)
    if d: out.append(f'<path data-color="#{col[0]:02x}{col[1]:02x}{col[2]:02x}" fill="#{col[0]:02x}{col[1]:02x}{col[2]:02x}" fill-rule="evenodd" d="{d}"/>')
f = pathlib.Path(__file__).with_name('title.svg'); f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">' + '\n'.join(out) + '</svg>'); print(f, len(out), '条', f.stat().st_size // 1024, 'KB')

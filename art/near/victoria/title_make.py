"""画“维多利亚”四个字，写成 title.svg。报纸头版那种大宋体：竖笔很粗，横笔细成一条线、末尾一个尖三角，撇捺像刀；笔画上有铜版蹭了煤灰的小缺口；“亚”的右半边散成金粉。
笔画全是自己定的点，没有用字体。跑法：art/r.sh art/near/victoria/title_make.py"""
import numpy as np, cv2, pathlib
K = 2; H = 1000; ADV = 1010; W = ADV * 4 + 40; M = np.zeros((H * K, W * K), np.uint8); OX = 0


def fill(P, v=255): cv2.fillPoly(M, [np.round((np.array(P, float) + [OX, 0]) * K * 16).astype(np.int32)], v, cv2.LINE_AA, 4)
def bez(P, n=160):
    P = np.array(P, float); t = np.linspace(0, 1, n)[:, None]
    if len(P) == 2: return P[0] * (1 - t) + P[1] * t
    if len(P) == 3: return P[0] * (1 - t) ** 2 + 2 * P[1] * t * (1 - t) + P[2] * t ** 2
    return P[0] * (1 - t) ** 3 + 3 * P[1] * t * (1 - t) ** 2 + 3 * P[2] * t ** 2 * (1 - t) + P[3] * t ** 3
def blade(P, w):
    """一把刀：沿中线走，w 是 [(位置, 宽), …]"""
    c = bez(P); d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], -1); u = np.linspace(0, 1, len(c)); s = np.interp(u, *zip(*w)); q = np.pad(s, 24, mode='reflect', reflect_type='odd'); s = np.maximum(np.convolve(q, np.hanning(27) / np.hanning(27).sum(), 'same')[24:-24], 1)[:, None] / 2; fill(np.r_[c + n * s, (c - n * s)[::-1]])
def heng(x0, x1, y, t=21, e=74, up=0):
    """细横，末尾尖三角；up 是右头抬高多少"""
    fill([(x0, y - t / 2), (x0 + 16, y - t / 2 - 7), (x1 - e * .5, y - t / 2 - up), (x1, y - t / 2 - up), (x1, y + t / 2 - up), (x0, y + t / 2)]); fill([(x1 - e * 1.55, y - t / 2 - up + 1), (x1 - e * .62, y - e * .86 - up), (x1 - e * .38, y - e * .80 - up), (x1 + 6, y + t / 2 - up), (x1 - e * .5, y + t / 2 - up)])
def shu(x, y0, y1, w=116, foot=1):
    """粗竖：左上角一个斜尖，下端微微斜切"""
    a, b = x - w / 2, x + w / 2; fill([(a - 30, y0 - 24), (a + 20, y0 - 14), (b - 26, y0 + 4), (b + 10, y0 + 28), (b, y0 + 52), (b, y1 - 12 * foot), (b - 14, y1), (a + 10, y1), (a, y1 - 10), (a, y0 + 40), (a - 6, y0 + 16)])
def dian(x0, y0, x1, y1, w=104):
    """点：尖起，落到底是圆钝的一刀"""
    blade([(x0, y0), ((x0 + x1) / 2 + 14, (y0 + y1) / 2 - 18), (x1, y1)], [(0, 6), (.55, w * .82), (.80, w), (.94, w * .74), (1, w * .18)])
def pie(P, w=112): blade(P, [(0, w * .72), (.05, w), (.30, w * .86), (.62, w * .50), (.88, w * .18), (1, 2)])


def wei():
    # 纟：两个撇折、一提
    blade([(262, 44), (236, 150), (120, 268), (52, 330)], [(0, 30), (.08, 98), (.4, 74), (.8, 40), (1, 34)]); blade([(44, 326), (150, 330), (262, 292), (330, 264)], [(0, 40), (.2, 30), (.8, 22), (1, 8)]); dian(268, 214, 356, 322, 74)
    blade([(330, 196), (286, 330), (150, 500), (50, 604)], [(0, 24), (.12, 78), (.5, 58), (.85, 40), (1, 36)]); blade([(42, 598), (150, 602), (270, 566), (358, 526)], [(0, 44), (.2, 32), (.8, 22), (1, 8)]); dian(286, 478, 376, 590, 78)
    blade([(28, 858), (150, 838), (276, 770), (388, 700)], [(0, 20), (.10, 78), (.35, 58), (.75, 26), (1, 3)])
    # 隹
    pie([(566, 30), (548, 190), (468, 360), (372, 474)], 104); shu(512, 300, 972, 108); dian(706, 28, 806, 196, 100); heng(520, 968, 282, 21, 78); shu(752, 292, 902, 100, 0); heng(560, 930, 480, 19, 58); heng(560, 930, 678, 19, 58); heng(540, 992, 896, 21, 78)


def duo():
    pie([(520, 22), (486, 150), (330, 290), (150, 384)], 104); heng(470, 800, 138, 21, 40); blade([(800, 128), (742, 330), (480, 520), (96, 604)], [(0, 60), (.05, 116), (.32, 102), (.62, 58), (.88, 20), (1, 2)]); dian(376, 226, 500, 352, 100)
    pie([(640, 372), (604, 500), (440, 660), (244, 764)], 108); heng(590, 936, 496, 21, 40); blade([(936, 486), (880, 716), (560, 930), (72, 988)], [(0, 60), (.05, 124), (.32, 110), (.62, 62), (.88, 21), (1, 2)]); dian(486, 594, 616, 726, 106)


def li():
    blade([(520, 34), (430, 96), (250, 150), (90, 168)], [(0, 40), (.08, 92), (.45, 54), (.85, 18), (1, 3)]); heng(34, 600, 330, 21, 76); shu(318, 130, 974, 114); pie([(300, 344), (262, 500), (150, 680), (22, 806)], 100); dian(372, 408, 566, 622, 104)
    shu(706, 172, 740, 100); shu(894, 36, 900, 118, 0); fill([(953, 840), (953, 893), (936, 940), (902, 984), (884, 982), (868, 944), (836, 914), (752, 878), (744, 858), (836, 868)])


def ya():
    heng(96, 928, 128, 22, 82); shu(376, 134, 930, 112, 0); shu(644, 134, 930, 112, 0); dian(120, 300, 262, 640, 112); blade([(906, 262), (884, 420), (806, 580), (726, 676)], [(0, 34), (.10, 118), (.45, 88), (.8, 36), (1, 4)]); heng(28, 990, 922, 24, 92)


for i, f in enumerate((wei, duo, li, ya)): OX = 20 + i * ADV; f()
m = M.astype(np.float32) / 255; h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); xx /= K; yy /= K; r = np.random.default_rng(1098)
def noise(s, seed): q = np.random.default_rng(seed).normal(size=(int(h / s) + 4, int(w / s) + 4)).astype(np.float32); q = cv2.resize(q, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)[:h, :w]; return q / q.std()
soot = noise(7, 1) + noise(17, 2) * .7; zone = noise(150, 3) * .55; hole = (soot > 2.75 - zone * .55) | (noise(5, 4) + zone * .5 > 3.35); m = m * (1 - hole)                                                   # 煤灰：成片的地方多几粒，别处零星
ex = 20 + 3 * ADV; t = np.clip((xx - (ex + 610) + (yy - 520) * -.12) / 400, 0, 1); keep = noise(6, 5) * .5 + noise(14, 6) * .6 + noise(34, 7) * .45 > -2.7 + 3.5 * t ** 1.1; solid = m * (1 - np.clip(t * 60, 0, 1)); dust = m * np.clip(t * 60, 0, 1) * keep          # “亚”右半边往右越来越碎
D = np.zeros_like(M)
for _ in range(620):
    q = r.random(); x = ex + 640 + 400 * q + r.normal() * 30; y = r.choice([128, 922, 420, 600, 760, 260]) + r.normal() * (24 + 90 * q) - 60 * q; s = r.uniform(1.6, 6.6) * (1.15 - .6 * q); p = np.array([[-s, r.uniform(-.3, .3) * s], [0, -s * r.uniform(.5, 1.)], [s * r.uniform(.8, 1.5), 0], [0, s * r.uniform(.4, .9)]])
    if 0 < x < W - 8 and 8 < y < H - 8: cv2.fillPoly(D, [np.round((p + [x, y]) * K * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)


def paths(a, eps=.75):
    a = cv2.GaussianBlur((np.clip(a, 0, 1) * 255).astype(np.uint8), (0, 0), 1.0); C, _ = cv2.findContours((a > 118).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    for c in C:
        if cv2.contourArea(c) < 9 * K: continue
        q = cv2.approxPolyDP(c, eps, True)[:, 0] / K; out.append('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q) + 'Z')
    return ''.join(out)


gold = np.maximum(dust, D.astype(np.float32) / 255); A0, A1 = np.array([.875, .843, .761]), np.array([.910, .706, .384]); B = 7; tb = np.clip(t + noise(9, 8) * .02, 0, .999) ** .9; G_ = []
for j in range(B): a = gold * (np.floor(tb * B) == j); q = A0 + (A1 - A0) * ((j + .3) / (B - .7)) ** .8; G_.append((a, q))
hx = lambda q: '#' + ''.join(f'{int(v * 255):02x}' for v in q); svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">\n<path d="{paths(solid)}"/>\n' + ''.join(f'<path data-color="{hx(q)}" d="{paths(a)}"/>\n' for a, q in G_) + '</svg>\n'
f = pathlib.Path(__file__).with_name('title.svg'); f.write_text(svg); pv = np.zeros((h, w, 3), np.float32) + np.array([.11, .13, .13])
for a, q in ((solid, A0), *G_): pv = np.where((a > .5)[..., None], q, pv)
cv2.imwrite(str(f.parent / '_tmp/title.png'), cv2.resize((pv[..., ::-1] * 255).astype(np.uint8), None, fx=.24, fy=.24, interpolation=cv2.INTER_AREA)); print('写好', f.name, len(svg) // 1000, 'KB')

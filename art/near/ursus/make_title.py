"""标题字“乌萨斯”：自己画的高窄重宋体，竖笔像柱子、横笔细、收脚是平切的小方块，边上有磨损缺口，一道斜切露暗红。
用法：art/r.sh art/near/ursus/make_title.py     写出 art/near/ursus/title.svg
学的是 活动预告_感谢庆典2026_02.JPG 的俄文大字和 活动预告_乌萨斯的孩子们_01.jpg 的挤紧和磨损。一个字的格子宽 600、高 1000。"""
import numpy as np, cv2, pathlib
K = 2; V = 118; H = 34; F = 32          # 画布放大几倍；竖笔、横笔、收脚的粗细
W0, GAP = 600, 26; W = 3 * W0 + 2 * GAP; PAD = 30
im = np.zeros(((1000 + 2 * PAD) * K, (W + 2 * PAD) * K), np.uint8); ox = 0
def poly(*p, v=255): cv2.fillPoly(im, [np.round((np.array(p, float) + [ox + PAD, PAD]) * K * 16).astype(np.int32)], v, cv2.LINE_AA, 4)
def curve(p0, p1, p2, n=18): t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * np.array(p0, float) + 2 * t * (1 - t) * np.array(p1, float) + t ** 2 * np.array(p2, float)
def vert(x, y0, y1, w=V, foot=True, head=True):
    """竖：柱子，头上左边挑一个斜角，脚是一块平切的横条"""
    poly((x, y0), (x + w, y0), (x + w, y1), (x, y1)); head and poly((x - 34, y0), (x + 6, y0), (x + 6, y0 + 34)); foot and poly((x - 30, y1 - F), (x + w + 30, y1 - F), (x + w + 30, y1), (x - 30, y1))
def hori(x0, x1, y, h=H, cap=True):
    """横：细，右端一个三角的角"""
    poly((x0, y), (x1, y), (x1, y + h), (x0, y + h)); cap and poly((x1 - 104, y + 2), (x1 - 46, y - 46), (x1, y + h * .5), (x1, y + h), (x1 - 60, y + h))
def left(x, y0, x1, y1, w=V, bend=.30):
    """撇：上粗下尖"""
    a = curve((x, y0), (x + (x1 - x) * bend * .3, y0 + (y1 - y0) * .62), (x1, y1)); b = curve((x + w, y0), (x + w + (x1 - x) * bend * .3, y0 + (y1 - y0) * .70), (x1 + 20, y1 + 16)); poly(*a, *b[::-1])
def dot(x, y, dx, dy, w=88):
    """点"""
    n = np.array([-dy, dx], float); n = n / np.hypot(*n) * w / 2; p = np.array([x, y], float); q = p + [dx, dy]; poly(p, p + (q - p) * .55 + n * 1.0, q + n * .55, q - n * .55, p + (q - p) * .55 - n * .8)
def hook(x, y, w=V):
    """竖笔底下往左的钩"""
    poly((x, y - 96), (x + w, y - 96), (x + w, y - 10), (x + w - 34, y + 14), (x - 96, y - 52), (x - 96, y - 74), (x, y - 58))

# 乌
ox = 0; left(262, 0, 176, 158, 96, .4); hori(96, 520, 150); vert(96, 150, 520, foot=False, head=False); vert(402, 150, 392, foot=False, head=False); hook(402, 404); hori(96, 588, 486, cap=False); vert(470, 486, 980, foot=False, head=False); hook(470, 986); hori(22, 452, 726, h=40, cap=False); poly((22, 726), (22, 684), (58, 726))
# 萨
ox = W0 + GAP; hori(8, 594, 112); vert(136, 0, 216, 92, foot=False); vert(372, 0, 216, 92, foot=False)
vert(26, 262, 1000, 104); hori(26, 238, 262, cap=False)
poly(*curve((238, 262), (252, 420), (166, 512)), *curve((128, 512), (150, 420), (142, 296))); poly((130, 500), (196, 498), (150, 540), (128, 540))
poly(*curve((160, 512), (292, 640), (236, 800)), *curve((214, 826), (150, 820), (128, 772)), *curve((160, 760), (178, 650), (128, 540)))
dot(392, 246, 44, 84, 92); hori(284, 588, 356); dot(340, 414, 42, 104, 84); poly((520, 408), (586, 424), (520, 536), (478, 536)); hori(284, 596, 548); left(300, 548, 232, 1000, 100, .1)
# 斯
ox = 2 * (W0 + GAP); hori(6, 356, 150, cap=False); vert(58, 24, 716, 84, foot=False); vert(218, 24, 716, 84, foot=False); hori(100, 260, 340, cap=False); hori(100, 260, 520, cap=False); hori(0, 364, 706, h=38, cap=False)
left(76, 770, 4, 984, 88, .3); dot(212, 772, 110, 206, 96)
poly((560, 10), (596, 84), (470, 142), (388, 160), (388, 120), (480, 80)); left(388, 120, 326, 1000, 92, .1); hori(430, 600, 400, cap=False); vert(500, 400, 1000, 92, head=False)

m = im.astype(np.float32) / 255; h, w = m.shape; rng = np.random.default_rng(4)
nz = sum(cv2.resize(rng.normal(size=(h // s + 2, w // s + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * a for s, a in ((46, 1.), (20, .7), (9, .5))) / 1.3
din = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) / K; m = m * (1 - np.clip((nz - 1.3) * 3, 0, 1) * (din < 12)) * (1 - ((nz > 2.05) & (din < 26)))          # 磨损：边上啃掉一点，里面偶尔一个小坑
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = xx / K - PAD, yy / K - PAD; A = (-20., 965.); B = (W + 20., 95.); d = np.array([B[0] - A[0], B[1] - A[1]]); d /= np.hypot(*d); s = (X - A[0]) * -d[1] + (Y - A[1]) * d[0]; t = (X - A[0]) * d[0] + (Y - A[1]) * d[1]          # 斜切：s 是离刀口多远，刀口下面的一半顺着刀滑开一点
SL = 16; low = cv2.warpAffine(m, np.float32([[1, 0, -d[0] * SL * K], [0, 1, -d[1] * SL * K]]), (w, h)); wid = 9 + 9 * np.clip(t / W, 0, 1); body = np.where(s < -wid, m, np.where(s > wid * .6, low, 0)); redm = low * ((s > wid * .6) & (s < wid * .6 + 13 + 5 * np.sin(t / 60)))
def path(a, eps=.55):
    c, _ = cv2.findContours((a > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); return ''.join('M' + 'L'.join(f'{x / K:.1f} {y / K:.1f}' for x, y in cv2.approxPolyDP(q, eps * K, True)[:, 0]) + 'Z' for q in c if cv2.contourArea(q) > 60)
TW, TH = W + 2 * PAD, 1000 + 2 * PAD; k = 1000 / TH; out = pathlib.Path(__file__).with_name('title.svg')
def sc(p): import re; return re.sub(r'[\d.]+', lambda q: f'{float(q[0]) * k:.1f}', p)
out.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {round(TW * k)} 1000" fill="currentColor"><path fill-rule="evenodd" d="{sc(path(body))}"/><path fill-rule="evenodd" data-color="#8f2a26" d="{sc(path(redm, .4))}"/></svg>')
v = np.full((h, w, 3), (34, 26, 20), np.uint8); v[body > .5] = (246, 236, 226); v[redm > .5] = (38, 42, 143); cv2.imwrite('art/near/ursus/_tmp/title.png', cv2.resize(v, (w // 3, h // 3), interpolation=cv2.INTER_AREA)); print(out, out.stat().st_size, '宽高比', round(TW / TH, 2))

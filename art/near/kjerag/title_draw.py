"""画“谢拉格”三个字：宋体骨架，竖笔拉成冰锥，撇捺像刀片，一道冰裂从左上斜穿到右下，“拉”“格”上沿压一层雪。写出 title.svg。
用法（项目根）：art/r.sh art/near/kjerag/title_draw.py [预览.png]"""
import sys, numpy as np, cv2
W, H, K = 3080, 1000, 2
Z = np.zeros((H * K, W * K), np.uint8)
def fill(P): cv2.fillPoly(Z, [np.round(np.array(P, float) * K * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
def q(a, b, c, n=26): t = np.linspace(0, 1, n)[:, None]; a, b, c = (np.array(v, float) for v in (a, b, c)); return ((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c).tolist()


def heng(x0, x1, y, t=27, rise=.012, ser=1.):
    """横：细，右头一个三角"""
    d = (x1 - x0) * rise; s = 50 * ser; fill([(x0, y - 3), (x0 + 16, y - t * .15)] + [(x1 - s * 1.7, y - d)] + q((x1 - s * 1.7, y - d), (x1 - s * 1.0, y - d - 4), (x1 - s * .62, y - d - s * .92)) + q((x1 - s * .62, y - d - s * .92), (x1 - s * .2, y - d - s * .25), (x1 + 4, y - d + t * .72)) + [(x1 - 6, y - d + t), (x0 + 10, y + t), (x0 - 4, y + t * .55)])
def shu(x, y0, y1, w=72, ice=0., head=1.):
    """竖：粗，上头斜切；ice 是下面收成冰锥的那一截有多长"""
    a, b = x - w / 2, x + w / 2; top = [(a - 20 * head, y0 + 8), (a - 8 * head, y0 - 6), (b - 6, y0 + 26 * head), (b, y0 + 34 * head)]
    if ice: m = y1 - ice; fill(top + [(b, m)] + q((b, m), (x + w * .30, m + ice * .35), (x + 4, y1)) + q((x + 4, y1), (x - w * .16, m + ice * .52), (a, m)) + [(a, y0 + 30 * head)])
    else: fill(top + [(b - 1, y1 - 10), (b - 10, y1), (a + 2, y1), (a, y1 - 8), (a, y0 + 30 * head)])
def pie(a, b, w=70, bend=.18, head=True):
    """撇：刀片，上粗下尖"""
    a, b = np.array(a, float), np.array(b, float); v = b - a; L = np.hypot(*v); n = np.array([v[1], -v[0]]) / L; m = (a + b) / 2 - n * L * bend; o = q(a + n * w * .5, m + n * w * .42, b); i = q(b, m - n * w * .42, a - n * w * .5); fill(([tuple(a + n * w * .5 - v / L * 24)] if head else []) + o + i)
def na(a, b, w=92, bend=.10):
    """捺：起笔细，越走越宽，末端一刀平削出去"""
    a, b = np.array(a, float), np.array(b, float); v = b - a; L = np.hypot(*v); u = v / L; n = np.array([v[1], -v[0]]) / L; m = (a + b) / 2 - n * L * bend; f = b - u * L * .20; fill(q(a + n * 7, m + n * w * .30, f + n * w * .46) + q(f + n * w * .46, f + n * w * .34 + u * L * .12, b + np.array([26, 0])) + q(b + np.array([26, 0]), f - n * w * .66 + u * L * .08, f - n * w * .52) + q(f - n * w * .52, m - n * w * .34, a - n * 7))
def dian(a, b, w=78):
    """点：上尖下圆的一滴"""
    a, b = np.array(a, float), np.array(b, float); v = b - a; L = np.hypot(*v); u = v / L; n = np.array([v[1], -v[0]]) / L; c = b - u * w * .36; fill(q(a, a + v * .45 + n * w * .30, c + n * w * .50) + q(c + n * w * .5, b + n * w * .34 + u * 8, b + u * 6) + q(b + u * 6, b - n * w * .44, c - n * w * .46) + q(c - n * w * .46, a + v * .4 - n * w * .06, a))
def gou(x, y, w, out=112, up=52):
    """竖下端往左挑的钩"""
    fill([(x + w / 2, y - 90)] + q((x + w / 2, y - 90), (x + w * .46, y + 26), (x - w * .10, y + 34)) + q((x - w * .10, y + 34), (x - w * .5, y - 2), (x - out, y - up)) + q((x - out, y - up), (x - w * .7, y - 26), (x - w / 2, y - 62)))
def ti(a, b, w=66):
    """提：左下粗，右上尖"""
    a, b = np.array(a, float), np.array(b, float); v = b - a; L = np.hypot(*v); n = np.array([v[1], -v[0]]) / L; fill([tuple(a + n * w * .62), tuple(a + n * w * .2 - v / L * 22)] + q(a - n * w * .45, a + v * .4 - n * w * .28, b) + q(b, a + v * .45 + n * w * .16, a + n * w * .62))


def xie(o):
    X = lambda x: x + o
    dian((X(62), 84), (X(152), 206), 84); heng(X(6), X(214), 344, 27, ser=.0); shu(X(168), 342, 738, 58, head=.5); fill([(X(112), 330), (X(150), 300), (X(204), 352), (X(196), 372), (X(140), 372)]); ti((X(158), 744), (X(300), 610), 74)
    pie((X(474), 52), (X(398), 172), 62, .10); shu(X(352), 156, 640, 48); heng(X(352), X(584), 170, 26, .0, 0.); fill([(X(520), 172), (X(558), 132), (X(622), 178), (X(604), 206)]); shu(X(574), 168, 762, 62, head=.2); gou(X(574), 800, 62, 104, 46)
    for y in (306, 440): heng(X(366), X(560), y, 24, .0, 0.)
    heng(X(268), X(560), 584, 26, .02, 0.); pie((X(556), 596), (X(250), 846), 52, .10, False)
    heng(X(640), X(1000), 306, 28); shu(X(872), 60, 992, 74, 250); gou(X(872), 772, 74, 124, 60); dian((X(690), 412), (X(776), 566), 84)
def la(o):
    X = lambda x: x + o
    heng(X(8), X(350), 292, 28); shu(X(190), 46, 966, 72, 240); gou(X(190), 756, 72, 118, 56); ti((X(4), 622), (X(360), 462), 78)
    dian((X(610), 46), (X(708), 186), 88); heng(X(410), X(974), 256, 28); dian((X(512), 356), (X(604), 640), 84); pie((X(868), 330), (X(742), 756), 76, -.05); heng(X(384), X(1002), 752, 30)
def ge(o):
    X = lambda x: x + o
    heng(X(2), X(372), 290, 28); shu(X(204), 40, 996, 72, 300); pie((X(196), 306), (X(4), 668), 54, .12, False); dian((X(236), 366), (X(356), 520), 80)
    pie((X(628), 40), (X(424), 356), 66, .10); heng(X(560), X(846), 180, 26, .0, 0.); fill([(X(770), 182), (X(812), 138), (X(884), 184), (X(862), 226), (X(800), 206)]); pie((X(842), 196), (X(398), 616), 62, .13, False); na((X(536), 292), (X(990), 566), 98)
    shu(X(520), 626, 912, 54); heng(X(520), X(862), 644, 26, .0, 0.); fill([(X(780), 646), (X(818), 604), (X(884), 650), (X(866), 684)]); shu(X(846), 640, 912, 62, head=.2); heng(X(536), X(840), 838, 26, .0, 0.)


xie(10); la(1040); ge(2070)
r = np.random.default_rng(5); n = 34; cx = np.linspace(20, W - 30, n); cy = 120 + (cx / W) ** 1.05 * 620 + np.cumsum(r.normal(size=n)) * 13; cy -= np.linspace(0, cy[-1] - 730, n)          # 冰裂：左上到右下一道，细，时宽时窄
C = np.zeros_like(Z); P = np.stack([cx, cy], -1)
for i in range(n - 1): cv2.line(C, tuple(int(v * K) for v in P[i]), tuple(int(v * K) for v in P[i + 1]), 255, int(round(K * r.uniform(5, 11))), cv2.LINE_AA)
for i in (6, 13, 20, 27): a = P[i]; b = a + np.array([r.uniform(50, 120), r.choice((-1, 1)) * r.uniform(60, 130)]); cv2.line(C, tuple(int(v * K) for v in a), tuple(int(v * K) for v in b), 255, int(K * 5), cv2.LINE_AA)
body = ((Z > 127) & (C < 127)).astype(np.uint8); sh = 15 * K; full = (Z > 127).astype(np.uint8); snow = body & (1 - np.roll(full, sh, 0)); snow[:, :1036 * K] = 0; snow = cv2.morphologyEx(snow, cv2.MORPH_OPEN, np.ones((5 * K, 9 * K), np.uint8)); body2 = body & (1 - snow)


def trace(m, col=None):
    cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); d = ''
    for c in cs:
        if cv2.contourArea(c) < 60 * K * K: continue
        p = cv2.approxPolyDP(c, 1.1, True)[:, 0] / K; d += 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p) + 'Z'
    return f'<path fill-rule="evenodd"{" data-color=" + chr(34) + col + chr(34) if col else ""} d="{d}"/>'
s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" fill="currentColor">{trace(body)}{trace(snow, "#ffffff")}</svg>'; open('art/near/kjerag/title.svg', 'w').write(s); print(len(s))
if len(sys.argv) > 1: im = np.full((H * K, W * K, 3), (38, 30, 26), np.uint8); im[body > 0] = (220, 231, 236); im[snow > 0] = 255; cv2.imwrite(sys.argv[1], cv2.resize(im, None, fx=.3, fy=.3, interpolation=cv2.INTER_AREA))

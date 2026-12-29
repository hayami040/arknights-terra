"""画标题字“玻利瓦尔”，写成 title.svg。自己一笔一笔定的，没有用字体：横细得像线、平头；竖厚；撇和点的末端斜着切掉；
“尔”的竖钩往外多长一截，弯成一根藤。字的上沿桃金，往下沉进褐色（按高度切成一层层上色）。
用法：art/r.sh art/near/bolivar/title_draw.py      写 title.svg，另出一张预览 out/near/bolivar/title.png"""
import pathlib, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; V, H = 112., 31.          # 竖的厚度、横的厚度
TOP, BOT = np.array([0xf4, 0xcb, 0x98]), np.array([0x96, 0x58, 0x38])


def bez(*p, n=40):
    p = np.array(p, float); t = np.linspace(0, 1, n)[:, None]
    if len(p) == 2: return p[0] + (p[1] - p[0]) * t
    if len(p) == 3: return (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t * t * p[2]
    return (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]


def half(P, q, a):
    """用一条过 q、方向是 a 度的直线把多边形切掉一头；留下直线左手边"""
    P = np.asarray(P, float); q = np.array(q, float); d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]); n = np.array([d[1], -d[0]]); o = []
    for i in range(len(P)):
        u, v = P[i], P[(i + 1) % len(P)]; fu, fv = (u - q) @ n, (v - q) @ n
        if fu >= 0: o.append(u)
        if (fu >= 0) != (fv >= 0): o.append(u + (v - u) * fu / (fu - fv))
    return np.array(o)


def stroke(line, w, *cuts):
    """一笔：line 是中线，w 是一路上的宽窄（几个数，匀着插值），cuts 是 [(点, 角度), …] 斜着切掉的头"""
    line = np.asarray(line, float); d = np.gradient(line, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; nr = np.stack([-d[:, 1], d[:, 0]], -1); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))]); s /= s[-1]; u = s * (len(w) - 1); i = np.minimum(u.astype(int), len(w) - 2); f = u - i; f = f * f * (3 - 2 * f); w = np.array(w, float); ww = (w[i] * (1 - f) + w[i + 1] * f)[:, None] / 2; P = np.concatenate([line + nr * ww, (line - nr * ww)[::-1]])
    for q, a in cuts: P = half(P, q, a)
    return P
def heng(x0, x1, y, h=H): return np.array([(x0, y - h / 2), (x1, y - h / 2), (x1, y + h / 2), (x0, y + h / 2)], float)
def shu(x, y0, y1, w=V, lean=0): return np.array([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2 + lean, y1), (x - w / 2 + lean, y1)], float)


def bo():          # 玻
    return [heng(24, 398, 172), heng(52, 370, 468), stroke(bez((20, 806), (220, 786), (404, 716)), [30, 34, 44]), shu(211, 172, 790, 98),
            stroke(bez((520, 214), (530, 560), (496, 790), (380, 985)), [92, 92, 74, 26], ((520, 217), 180), ((404, 948), 28)), heng(476, 948, 232), np.array([(948, 216), (948, 262), (884, 388), (852, 376), (886, 247)], float),
            shu(708, 40, 508, 108), heng(520, 866, 508), stroke(bez((818, 494), (806, 690), (680, 850), (424, 984)), [96, 108, 84, 24], ((800, 493), 180), ((452, 962), 60)), stroke(bez((566, 604), (650, 780), (800, 910), (1010, 968)), [14, 66, 112, 116], ((956, 1000), -62))]
def li():          # 利
    return [stroke(bez((556, 60), (400, 142), (100, 190)), [84, 74, 22], ((548, 40), 242), ((128, 180), 105)), heng(28, 582, 338), shu(304, 140, 968, 106), stroke(bez((286, 344), (240, 540), (160, 660), (8, 786)), [54, 78, 60, 20], ((36, 760), 60)), stroke(bez((336, 408), (430, 490), (588, 676)), [12, 84, 112], ((566, 690), -74)),
            shu(700, 190, 694, 94), shu(908, 44, 890, 114), np.array([(965, 885), (965, 912), (930, 966), (752, 974), (748, 950), (832, 928), (851, 885)], float)]
def wa():          # 瓦
    return [heng(40, 960, 148), stroke(bez((306, 150), (300, 430), (276, 640), (236, 884)), [V, 110, 106, 102], ((306, 150), 180)), ('整块', np.array([(186, 880), (240, 800), (300, 826), (540, 716), (552, 738), (300, 884), (206, 912)], float)), heng(286, 706, 398), stroke(bez((648, 384), (672, 640), (662, 890), (872, 894)), [108, 110, 104, 72], ((648, 384), 180)), stroke(bez((852, 894), (944, 892), (966, 830), (968, 676)), [72, 78, 56, 12]),
            stroke(bez((398, 500), (470, 566), (556, 716)), [12, 88, 106], ((536, 728), -76))]
def er():          # 尔
    return [stroke(bez((368, 14), (300, 220), (224, 326), (56, 452)), [98, 94, 68, 20], ((368, 40), 200), ((86, 428), 62)), heng(262, 934, 216), np.array([(934, 200), (934, 250), (868, 392), (836, 380), (872, 231)], float),
            stroke(bez((336, 440), (300, 640), (70, 826)), [100, 100, 22], ((336, 474), 192), ((100, 796), 62)), stroke(bez((704, 440), (840, 566), (978, 838)), [12, 92, 120], ((950, 846), -76))]


def vine():
    """“尔”的竖和藤是一笔下来的：竖脚收细，往左弯到“瓦”底下，末梢打一个卷；旁边抽两根短须、几片斜切的尖叶"""
    P = []; a = bez((536, 216), (536, 800), n=50); b_ = bez((536, 800), (536, 1010), (360, 1050), (130, 1012), n=60); c_ = bez((130, 1012), (-110, 972), (-300, 1066), (-520, 1040), n=60)
    t = np.linspace(0, 1, 90)[:, None]; r = 78 * (1 - t) ** .75 + 7; q = t * np.pi * 2.7; o = np.array([-520, 1040 - 78]); curl = o + np.concatenate([-np.sin(q) * r * 1.12, np.cos(q) * r], 1); m = np.concatenate([a, b_[1:], c_[1:], curl[1:]]); P.append(stroke(m, [V, V, V, 84, 44, 34, 30, 27, 23, 17, 9], ((536, 216), 180)))
    def shoot(p, w): P.append(stroke(bez(*p), w))
    shoot([(120, 1012), (60, 1060), (-10, 1078), (-70, 1066)], [18, 14, 10, 4]); shoot([(-250, 1026), (-300, 960), (-370, 946), (-420, 972)], [18, 14, 10, 4])
    def leaf(x, y, dx, dy, w): v = np.array([dx, dy], float); o = np.array([x, y], float); P.append(stroke(bez(o, o + v * .5 + np.array([-dy, dx]) * .20, o + v), [6, w, w * .86, 6]))
    leaf(300, 1030, -96, 70, 34); leaf(60, 1000, -92, -72, 32); leaf(-160, 1016, -100, 54, 32); leaf(-390, 1050, -86, 52, 28); return P


def clip(P, y0, y1):
    for k, s in ((y0, 1), (y1, -1)):
        o = []; n = len(P)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; ia, ib = (a[1] - k) * s >= 0, (b[1] - k) * s >= 0
            if ia: o.append(a)
            if ia != ib: f = (k - a[1]) / (b[1] - a[1]); o.append(a + (b - a) * f)
        P = np.array(o)
        if len(P) < 3: return P
    return P


def main():
    GX, GY, C = 1130, 1150, 1000; W, HH = GX + C + 10, GY + C + 120; out = []; N = 40
    for (i, j), f in (((0, 0), bo), ((1, 0), li), ((0, 1), wa), ((1, 1), er)):
        o = np.array([i * GX, j * GY], float)
        for p in f():
            if isinstance(p, tuple): out.append((p[1] + o, TOP + (BOT - TOP) * .80)); continue
            for n in range(N):
                y0, y1 = n * C / N, (n + 1) * C / N; q = clip(p, y0 - (1e4 if n == 0 else 0), y1 + (1e4 if n == N - 1 else 3)); t = (n / (N - 1)) ** 1.15
                if len(q) > 2: out.append((q + o, TOP + (BOT - TOP) * t))
    o = np.array([GX, GY], float)
    for i, p in enumerate(vine()):
        if i: out.append((p + o, BOT + 10)); continue
        for n in range(33):          # 竖的那段一层层变色，拐弯以后整段一个颜色
            t = (n / (N - 1)) ** 1.15; q = clip(p, n * C / N - (1e4 if n == 0 else 0), (n + 1) * C / N + 3 if n < 32 else 1e4)
            if len(q) > 2: out.append((q + o, TOP + (BOT - TOP) * t))
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {HH}" fill="currentColor">' + ''.join('<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in q) + '" data-color="#%02x%02x%02x"/>' % tuple(int(round(min(255, v))) for v in c) for q, c in out) + '</svg>'; (HERE / 'title.svg').write_text(s); print('title.svg', len(out), '块', len(s) // 1024, 'KB')
    sys.path[:0] = [str(HERE.parent / 'common'), str(HERE.parents[1])]; import overlay, cv2
    a, col = overlay.title(HERE / 'title.svg', 760); bg = np.full(a.shape + (3,), .13, np.float32); im = bg * (1 - a[..., None]) + col[..., :3] * a[..., None]; cv2.imwrite(str(HERE.parents[2] / 'out/near/bolivar/title.png'), (im[..., ::-1] * 255).astype(np.uint8))


if __name__ == '__main__': main()

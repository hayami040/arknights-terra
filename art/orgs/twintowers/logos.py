"""描标志，出 site/orgs/twintowers/logos.js、badge.svg，和原图叠着比的图 检查/标志_对照.jpg，并量边缘差多少原图像素。
双塔：官方蚀刻章“莱塔尼亚之秋”，手描顶点（坐标是原图像素的 7 倍，左上角在原图 (40, 20)）。图形：书 5_022，从扫描里描边。字标：活动预告 2023_02 里的“崔林特尔梅”五字。
用法：art/r.sh art/orgs/twintowers/logos.py"""
import pathlib
import cv2, numpy as np
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parents[3]; R = ROOT / 'references/orgs/twintowers'; SITE = ROOT / 'site/orgs/twintowers'; CHECK = ROOT / 'docs/次级势力/双子女皇的塔/检查'
f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'); path = lambda P: 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in P) + 'Z'; paths = lambda L: ''.join(map(path, L))
# ---------- 双塔。原图里飘带和边框盖住的下半截照两边的走向接下去 ----------
WHITE = [(302, 254), (468, 254), (486, 274), (486, 312), (470, 320), (470, 416), (479, 420), (464, 548), (460, 575), (458, 880), (484, 906), (560, 906), (560, 933), (484, 933), (458, 958), (458, 1640), (303, 1640), (303, 575), (301, 548), (292, 420), (303, 416), (303, 320), (287, 312), (287, 274)]
DARK = [[(385, 288), (449, 352), (385, 415), (321, 352)], [(320, 421), (351, 421), (351, 470), (334, 545)], [(417, 421), (447, 421), (437, 545), (417, 470)]]
CORE = [[(385, 328), (408, 351), (385, 374), (361, 351)]]
FLUTE = [[(x - 6, a), (x + 6, a), (x + 4, b), (x - 4, b)] for a, b in ((606, 768), (800, 958), (993, 1150), (1186, 1345)) for x in (352, 383, 414)]
BLACK = [(730, 92), (746, 92), (781, 316), (800, 321), (800, 362), (808, 480), (826, 484), (806, 522), (812, 571), (801, 580), (806, 690), (820, 900), (828, 1166), (839, 1186), (890, 1430), (930, 1640), (560, 1640), (600, 1420), (640, 1186), (648, 1166), (660, 1050), (668, 840), (674, 690), (678, 580), (664, 571), (672, 522), (653, 484), (672, 480), (682, 362), (680, 321), (690, 316)]
TICKS = [[(a, y), (b, y), (b, y + 7), (a, y + 7)] for y in (568, 584, 600, 616, 632, 648, 664) for a, b in ((676, 715), (763, 804))]
TIP = [[(736, 158), (749, 317), (722, 317)]]; GABLE = [[(740, 432), (775, 500), (775, 740), (762, 1180), (720, 1180), (704, 740), (704, 500)]]
SPIKES = [[(568, 1200), (606, 1470), (600, 1640), (524, 1640), (545, 1430)], [(910, 1200), (932, 1400), (960, 1640), (880, 1640), (890, 1400)]]
# ---------- 书里那枚图形、字标：抠出来描边 ----------
def trace(gray, up, blur, cut, least, eps):
    big = cv2.GaussianBlur(cv2.resize(gray.astype(np.float32), None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC), (0, 0), blur); m = (big > cut).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); return [[(p[0][0] / up, p[0][1] / up) for p in cv2.approxPolyDP(c, eps, True)] for c in cs if cv2.contourArea(c) > least * up * up]
bx = (1336, 1734, 1566, 2024); book = np.asarray(Image.open(ROOT / 'references/near/dadi-xunlv/pages/5_022.jpg').convert('L').crop(bx)); FIGURE = trace(255 - book, 6, 5, 104, 12, 1.5)
wx = (629, 322, 838, 372); im = np.asarray(Image.open(ROOT / 'references/near/leithanien/活动预告_感谢庆典2023_02.jpg').convert('RGB').crop(wx)).astype(np.float32); WORD = trace(im.min(-1), 10, 3.2, 104, 1.2, 2.6)
def bounds(L): P = np.array([p for q in L for p in q]); return *P.min(0), *P.max(0)
w0, w1, w2, w3 = bounds(WORD); g0, g1, g2, g3 = bounds(FIGURE); shift = lambda L, x, y: [[(a - x, b - y) for a, b in q] for q in L]
J = f'''// 描成的矢量，art/orgs/twintowers/logos.py 出的，不手改。TOWERS 官方蚀刻章“莱塔尼亚之秋”里的双塔；FIGURE 书 5_022 那枚图形；WORD 活动字标里的“崔林特尔梅”。
export const TOWERS = {{ white: '{path(WHITE)}', dark: '{paths(DARK + FLUTE)}', core: '{paths(CORE)}', black: '{path(BLACK)}{paths(SPIKES)}', gold: '{paths(TICKS + TIP)}', gable: '{paths(GABLE)}' }}
export const FIGURE = {{ box: [{f(g2 - g0)}, {f(g3 - g1)}], d: '{paths(shift(FIGURE, g0, g1))}' }}
export const WORD = {{ box: [{f(w2 - w0)}, {f(w3 - w1)}], d: '{paths(shift(WORD, w0, w1))}' }}
'''
SITE.mkdir(parents=True, exist_ok=True); (SITE / 'logos.js').write_text(J)
ink = lambda fill, edge: f'<path d="{path(BLACK)}{paths(SPIKES)}" fill="{fill}" stroke="{edge}" stroke-width="14" stroke-linejoin="round"/><path d="{paths(TICKS + TIP)}" fill="{edge}"/>'
(SITE / 'badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 115.47"><defs><clipPath id="c"><path d="M50 0 100 28.87V86.6L50 115.47 0 86.6V28.87Z"/></clipPath></defs><g clip-path="url(#c)"><path d="M0 0h100v116H0z" fill="#1d1a20"/><g transform="translate(-1 4) scale(.0835)">{ink("#3b3745", "#c3a878")}<path d="{path(WHITE)}" fill="#f4efe4"/><path d="{paths(DARK + FLUTE)}" fill="#5c5148"/></g><path d="M50 3.5 97 30.6V84.9L50 112 3 84.9V30.6Z" fill="none" stroke="#c3a878" stroke-width="5"/></g></svg>')
# ---------- 对照：左原图，中描的，右描边画在原图上 ----------
def lay(src, z, groups, ox=0, oy=0, k=1.):
    a = src.convert('RGB').resize((round(src.width * z), round(src.height * z)), Image.LANCZOS); b = Image.new('RGB', a.size, '#5a5f66'); c = a.copy(); d1, d2 = ImageDraw.Draw(b), ImageDraw.Draw(c)
    for col, Ps in groups:
        mask = np.zeros(a.size[::-1], bool)
        for P in Ps: q = [((x / k + ox) * z, (y / k + oy) * z) for x, y in P]; one = Image.new('1', a.size); ImageDraw.Draw(one).polygon(q, fill=1); mask ^= np.asarray(one); d2.line(q + q[:1], fill='#00ff66', width=2)
        b.paste(col, (0, 0), Image.fromarray(mask))
    return [a, b, c]
medal = Image.open(R / '蚀刻章_“莱塔尼亚之秋”.png').convert('RGBA'); bg = Image.new('RGBA', medal.size, '#5a5f66'); bg.alpha_composite(medal)
rows = [lay(bg.crop((66, 26, 180, 226)), 5, [('#23262d', [BLACK] + SPIKES), ('#c3a878', TICKS + TIP), ('#f4efe4', [WHITE]), ('#5c5148', DARK + FLUTE), ('#a8937b', CORE)], -26, -6, 7), lay(Image.fromarray(book), 3.4, [('#111', [q for q in FIGURE])]), lay(Image.fromarray(im.astype(np.uint8)), 5, [('#f1e6d2', WORD)])]
S = Image.new('RGB', (max(sum(p.width + 12 for p in r) for r in rows), sum(r[0].height + 12 for r in rows)), '#222'); y = 0
for r in rows:
    x = 0
    for p in r: S.paste(p, (x, y)); x += p.width + 12
    y += r[0].height + 12
S.save(CHECK / '标志_对照.jpg', quality=92)
# 边缘差多少：两头的遮罩互相量最近距离
from scipy import ndimage as N
def fill(P, size, k=8, ox=0, oy=0, s=1.):
    c = Image.new('1', (size[0] * k, size[1] * k)); a = np.zeros((size[1] * k, size[0] * k), bool)
    for q in P: c = Image.new('1', c.size); ImageDraw.Draw(c).polygon([((x / s + ox) * k, (y / s + oy) * k) for x, y in q], fill=1); a ^= np.asarray(c)
    return a
def gap(mine, theirs, zone, k=8):
    e = lambda m: m ^ N.binary_erosion(m); a, b = e(mine) & zone, e(theirs) & zone; d = np.r_[N.distance_transform_edt(~b)[a], N.distance_transform_edt(~a)[b]] / k; return f'中位 {np.median(d):.2f}，九成五以内 {np.percentile(d, 95):.2f} 个原图像素'
up = lambda a: cv2.resize(a.astype(np.float32), None, fx=8, fy=8, interpolation=cv2.INTER_CUBIC)
m = np.asarray(medal.convert('RGB')).astype(np.float32); wh = up(m.min(-1)) > 200; zone = np.zeros(wh.shape, bool); zone[100 * 8:168 * 8, 80 * 8:109 * 8] = True; print('白塔', gap(fill([WHITE], medal.size, 8, 40, 20, 7) | fill(DARK + FLUTE, medal.size, 8, 40, 20, 7), N.binary_closing(wh, iterations=26), zone))
print('图形', gap(fill(FIGURE, (book.shape[1], book.shape[0])), up(255 - book) > 104, np.ones((book.shape[0] * 8, book.shape[1] * 8), bool))); print('字标', gap(fill(WORD, (im.shape[1], im.shape[0])), up(im.min(-1)) > 104, np.ones((im.shape[0] * 8, im.shape[1] * 8), bool)))
print('字标', len(WORD), '个轮廓；图形', len(FIGURE), '；logos.js', len(J), '字节')

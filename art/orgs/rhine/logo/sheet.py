"""从导出的 logos.js 里读路径，渲成和原图一样大，逐个叠图、量误差，拼对照表。两份来源：PV 截图、书"""
import sys, re; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from fit import *
from export import parse, OUT
import book
from PIL import Image, ImageDraw, ImageFont
t = OUT.read_text(); LO = {n: parse(d) for n, d in re.findall(r"(\w+): \{\s+viewBox: [^\n]+\n\s+d: '([^']+)'", t)}; WM = parse(re.search(r"WORDMARK = \{\s+viewBox: [^\n]+\n\s+d: '([^']+)'", t).group(1)); ME = json.load(open(D / 'meta.json')); FT = json.load(open(D / 'fit2.json'))
def ras(cs, s, tx, ty, W, H, rot=0, ss=6):
    q = tf([('add', cs)], s, tx, ty, rot); return raster([q], W, H, ss)
def cmp_(T, r): u, v = book.dist(T, r); return (u.max(), np.percentile(u, 99), u.mean(), v.max(), np.percentile(v, 99), v.mean())
def sheet_row(src, T, cs, s, tx, ty, rot, z, dark):
    """原图、矢量、叠图"""
    H, W = T.shape; big = cv2.resize(src, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); r = ras(cs, s * z, tx * z, ty * z, W * z, H * z, rot, 3); bg, fg = (np.array([22, 22, 20.]), np.array([250, 250, 250.])) if dark else (np.array([236, 238, 238.]), np.array([20, 18, 18.])); vec = bg + (fg - bg) * r[..., None]
    a = cv2.resize(T, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC) > .5; b = r > .5; ov = np.where(b[..., None], np.array([200, 200, 200.]), np.array([245, 245, 245.])) if True else 0; d = (a ^ b); ov = ov.copy(); ov[d] = (40, 30, 235); return [np.clip(q, 0, 255).astype(np.uint8) for q in (big, vec, ov)]
rows = []; E = {}
sB = book.im3
def add(name, note, imgs): rows.append((name, note, imgs))
e = json.load(open(D / 'emblem.json')); k = ME['emblem']; s = e['a'] / k[2]; x0, y0, x1, y1 = book.EB; src = cv2.imdecode(np.fromfile(book.BK + '6_003.jpg', np.uint8), 1).astype(np.float32)[y0:y1, x0:x1]; tx, ty = e['cx'] - k[0] * e['a'], e['cy'] - k[1] * e['a']; r = cv2.GaussianBlur(ras(LO['emblem'], s, tx, ty, x1 - x0, y1 - y0), (0, 0), .85); E['徽记（书 6_003）'] = c = cmp_(book.TE, r); add('徽记，书 6_003', c, sheet_row(src, book.TE, LO['emblem'], s, tx, ty, 0, 2, False))
import word
k = ME['WORDMARK']; s = 1 / 2.5 / k[2]; tx, ty = -k[0] / 2.5, -k[1] / 2.5; x0, y0, x1, y1 = word.WB; src = cv2.imdecode(np.fromfile(book.BK + '6_003.jpg', np.uint8), 1).astype(np.float32)[y0:y1, x0:x1]; r = cv2.GaussianBlur(ras(WM, s, tx, ty, x1 - x0, y1 - y0), (0, 0), .85); c = cmp_(word.TW_, r); add('字标，书 6_003', c, sheet_row(src, word.TW_, WM, s, tx, ty, 0, 2, False))
# PV
NM = dict(cmpt='CMPT CTRL', stru='STRU', eco='ECO', nrg='NRG', orig='ORIG', scien='SCIEN', de='DEF', bsn='BSN', eng='ENG', hri='HRI')
BB = dict(stru=(375,1370,584,1442),orig=(711,1258,922,1331),eco=(390,1660,570,1733),nrg=(385,1952,570,2024.5),scien=(709,2090,920,2154),cmpt=(765,1586,1060,1752),de=(1245,1235,1405,1308),bsn=(1245,1528,1415,1603),eng=(1240,1820,1430,1892),hri=(1250,2102,1395,2167))
im7 = cv2.imdecode(np.fromfile(book.BK + '6_007.jpg', np.uint8), 1).astype(np.float32); BP = {}
for n in LG:
    p = FT['P'][n]; key = {'de': 'def'}.get(n, n); k = ME[key]; x0, y0, x1, y1 = LG[n][1]; T = ink(n) ** p.get('gam', 1.); src = IM[LG[n][0]][y0:y1, x0:x1]; c, m = math.cos(p['rot']), math.sin(p['rot']); tx, ty = p['tx'] - k[0] * p['s'] * c, p['ty'] - k[0] * p['s'] * m; r = cv2.GaussianBlur(ras(LO[key], p['s'], tx, ty, x1 - x0, y1 - y0, p['rot']), (0, 0), max(.3, p['blur'])); add(NM[n] + '，PV', cmp_(T, r), sheet_row(src, T, LO[key], p['s'], tx, ty, p['rot'], 1.5 if False else 2, LG[n][2]))
    # 书：只放开位置、大小、角度、模糊、浓淡
    a, b, c_, d = map(int, BB[n]); g = im7[b:d, a:c_].mean(-1); lit = n in ('stru', 'orig', 'eco', 'nrg', 'scien', 'cmpt'); lo, hi = np.percentile(g, 4), np.percentile(g, 96); T = np.clip((g - lo) / (hi - lo) if lit else (hi - g) / (hi - lo), 0, 1); T = T[...]; lo_, hi_ = [np.concatenate([flat(q) for q in LO[key]]).min(0), np.concatenate([flat(q) for q in LO[key]]).max(0)]
    m = T > .5; xs, ys = np.where(m.any(0))[0], np.where(m.mean(1) > .08)[0]; s0 = (xs[-1] - xs[0] + 1) / (hi_[0] - lo_[0]); v0 = [s0, xs[0] - lo_[0] * s0, ys[0] - lo_[1] * s0, 0, .8, 1.]
    dr = lambda v: cv2.GaussianBlur(ras(LO[key], v[0], v[1], v[2], T.shape[1], T.shape[0], v[3]), (0, 0), max(.3, v[4])) ** max(.3, v[5]); v = book.lsq(dr, T, v0, [.005, .3, .3, .003, .1, .1], reg=1e-4, it=40); BP[n] = [float(q) for q in v]; c = cmp_(T, dr(v)); add(NM[n] + '，书 6_007', c, sheet_row(im7[b:d, a:c_], T, LO[key], v[0], v[1], v[2], v[3], 4, lit))
    BP[n + '_box'] = [a + v[1], b + v[2], a + v[1] + hi_[0] * v[0], b + v[2] + 100 * v[0], float(v[0])]
json.dump(BP, open(D / 'bookpos.json', 'w'))
PL = dict(stru=(371.7,1314.6),orig=(709,1201.4),eco=(370.8,1604.8),nrg=(369,1895.8),scien=(706.8,2028.8),cmpt=(740.4,1549.6),de=(1225,1184),bsn=(1225,1473),eng=(1224,1762.2),hri=(1223.6,2051.8)); print('标志在牌里的位置（离牌左上角，书上像素；牌宽 213.6、总辖 334）：', {n: [round(BP[n + '_box'][i] - PL[n][i % 2], 1) for i in range(4)] + ['字高', round(100 * BP[n + '_box'][4], 1)] for n in PL})
CW, F1 = 620, ImageFont.truetype('/System/Library/Fonts/PingFang.ttc', 22) if pathlib.Path('/System/Library/Fonts/PingFang.ttc').exists() else ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 22)
def strip(row):
    nm, c, I = row; out = []
    for q in I: f = min(CW / q.shape[1], 300 / q.shape[0]); out.append(cv2.resize(q, (round(q.shape[1] * f), round(q.shape[0] * f)), interpolation=cv2.INTER_AREA))
    h = max(q.shape[0] for q in out); P = Image.new('RGB', (CW * 3 + 40, h + 40), 'white'); d = ImageDraw.Draw(P); d.text((8, 6), f'{nm}　　边缘差（原图像素）：平均 {(c[2] + c[5]) / 2:.2f}，99% 在 {max(c[1], c[4]):.2f} 以内，最大 {max(c[0], c[3]):.2f}', fill='black', font=F1)
    for i, q in enumerate(out): P.paste(Image.fromarray(q[..., ::-1]), (i * (CW + 20), 36))
    return P
S = [strip(r) for r in rows]
for r in rows: c = r[1]; print(r[0], '平均', round((c[2] + c[5]) / 2, 2), '99%', round(max(c[1], c[4]), 2), '最大', round(max(c[0], c[3]), 2))
half = (len(S) + 1) // 2; A = [S[:12], S[12:]]; HH = max(sum(p.height for p in a) for a in A); I = Image.new('RGB', (S[0].width * 2 + 60, HH + 50), 'white'); ImageDraw.Draw(I).text((8, 8), '每格从左到右：原图、矢量、叠图（灰是矢量，红是和原图不一样的地方）', fill='black', font=F1)
for i, a in enumerate(A):
    y = 50
    for p in a: I.paste(p, (i * (p.width + 60), y)); y += p.height
O = pathlib.Path(__file__).resolve().parents[4] / 'docs/次级势力/莱茵生命/检查'; O.mkdir(parents=True, exist_ok=True); I.save(O / '标志_对照.jpg', quality=90); print(I.size)

"""夜街第三版用的贴图：远处招牌、大广告屏、店里的价目条、亮着的窗户、组织牌在水里的倒影。
招牌上只写开店的通用字（面、押、冰室……），官方有的两样是“鳞丸”（书 6_046）和近处那家“龙门饺子坊”（家具主题 龙门食坊的门匾）。没有英文、编号。
灯管：字取骨架再加粗成一样粗的管；灯箱：面板后面几根灯管透出来的明暗。
用法：uv run --no-project --python 3.12 --with pillow --with numpy --with scipy --with opencv-python-headless --with scikit-image python -I art/orgs/lungmen/night/art.py
产物 out/orgs/lungmen/night/tex/*.png，和一张总表 _sheet.png"""
import glob, math, pathlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from skimage.morphology import skeletonize
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; OUT = ROOT / 'out/orgs/lungmen/night/tex'; OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(12); K = 150                       # 一米多少像素
def font(n):
    p = {'黑': str(HERE.parent / 'fonts/_下载/SourceHanSansSC-Bold.otf')}.get(n) or next(iter(sorted(glob.glob(f'/System/Library/AssetsV2/**/{n}.*', recursive=True))))
    return lambda s: ImageFont.truetype(p, round(s))
F = {'黑': font('黑'), '隶': font('Libian'), '行': font('Xingkai'), '魏': font('WeibeiSC-Bold'), '圆': font('Yuanti'), '楷': font('Kaiti')}
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def noise(h, w, s, sx=None):
    q = G(rng.normal(size=(h, w)).astype(np.float32), s) if sx is None else cv2.GaussianBlur(rng.normal(size=(h, w)).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=s)
    return (q - q.mean()) / (q.std() + 1e-6)
def glyphs(t, w, h, f, fill=.80, box=None):
    """把几个字排进 w×h（像素）的框里，横的横排、竖的竖排，每个字撑满自己那一格"""
    m = np.zeros((h, w), np.float32); x0, y0, x1, y1 = box or (0, 0, w, h); v = (y1 - y0) > (x1 - x0); n = len(t); cw, ch = ((x1 - x0), (y1 - y0) / n) if v else ((x1 - x0) / n, (y1 - y0))
    for i, c in enumerate(t):
        im = Image.new('L', (600, 600)); ImageDraw.Draw(im).text((300, 300), c, 255, F[f](400), anchor='mm'); a = np.asarray(im); ys, xs = np.where(a > 40); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        s = min(cw * fill / a.shape[1], ch * fill / a.shape[0]); a = cv2.resize(a, (max(2, round(a.shape[1] * s)), max(2, round(a.shape[0] * s))), interpolation=cv2.INTER_AREA) / 255.
        cx, cy = (x0 + cw / 2, y0 + (i + .5) * ch) if v else (x0 + (i + .5) * cw, y0 + ch / 2); X, Y = round(cx - a.shape[1] / 2), round(cy - a.shape[0] / 2); m[Y:Y + a.shape[0], X:X + a.shape[1]] = np.maximum(m[Y:Y + a.shape[0], X:X + a.shape[1]], a)
    return m
def tubes(m, r): return G(cv2.dilate(skeletonize(m > .45).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(r) + 1,) * 2)), .8)
def frame(w, h, inset, r, gap=0):
    m = np.zeros((h, w), np.uint8); i = round(inset); q = round(r * 7); P = [(i + q, i), (w - i - q, i), (w - i, i + q), (w - i, h - i - q), (w - i - q, h - i), (i + q, h - i), (i, h - i - q), (i, i + q)]
    cv2.polylines(m, [np.array(P, np.int32)], True, 255, round(r * 2), cv2.LINE_AA)
    return m / 255.
def lay(a, m, c, core='#fff4dc', dead=None):
    """一层灯管：板上先有一圈照出来的光，再是管子，管心发白；dead 是坏掉不亮的那一段"""
    c, core = hx(c) ** 2.2, hx(core) ** 2.2; on = m if dead is None else m * (1 - dead)
    a += (G(on, 7)[..., None] * .30 + G(on, 20)[..., None] * .34) * c; d = cv2.GaussianBlur(on, (0, 0), 1.6)[..., None] ** 3
    q = c * 1.0 * (1 - d * .45) + core * d * .45; a[:] = a * (1 - on[..., None]) + q * on[..., None]
    if dead is not None: a[:] = a * (1 - (m * dead)[..., None]) + c * .05 * (m * dead)[..., None]
SAVED = []
def save(n, a): im = Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)); im.save(OUT / f'{n}.png'); SAVED.append((n, im))
def neon(n, w, h, t, f, ink, rim, board='#0b0a10', rim2=None, extra=None, dead=None, box=None):
    W, H = round(w * K), round(h * K); a = np.zeros((H, W, 3), np.float32) + hx(board) ** 2.2 * .35; r = .030 * K; b = min(W, H)
    lay(a, frame(W, H, .10 * K, r), rim); i2 = .23 * K
    if rim2: lay(a, frame(W, H, i2, r * .8), rim2)
    pad = .33 * K if rim2 else .22 * K; g = glyphs(t, W, H, f, .90, box and [round(v * K) for v in box] or (pad, pad, W - pad, H - pad)); d = None
    if dead is not None: d = np.zeros((H, W), np.float32); q = H / len(t) if H > W else W / len(t); (d.__setitem__((slice(round(dead * q), round((dead + 1) * q)), slice(None)), 1) if H > W else d.__setitem__((slice(None), slice(round(dead * q), round((dead + 1) * q))), 1))
    lay(a, np.maximum(tubes(g, r * 1.05), extra(W, H, r) if extra else 0), ink, dead=d); save(n, a)
def light(n, w, h, t, f, bg, ink, fill=.74, band=None, box=None, pic=None, power=1.):
    """灯箱：后面一排灯管透出来，靠边暗，面上有灰和雨水道子"""
    W, H = round(w * K), round(h * K); Y, X = np.mgrid[:H, :W].astype(np.float32); u = X if W < H else Y; p = .42 * K; tb = (.95 + .05 * np.cos((u - min(W, H) / 2) / p * 2 * math.pi)) if n.startswith('bill') else (.88 + .12 * np.cos((u - min(W, H) / 2) / p * 2 * math.pi))
    e = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)) / (.16 * K); tb = tb * np.clip(.30 + .70 * e, 0, 1) * (1 + .035 * noise(H, W, 40, 9)) * (1 - .10 * (noise(H, W, 2) > 1.7)); c = np.zeros((H, W, 3), np.float32) + hx(bg) ** 2.2
    if band: y0, y1, k = band; s = (slice(round(y0 * H), round(y1 * H)), slice(None)) if W < H or True else 0; c[s] = hx(k) ** 2.2
    if pic: pic(c, W, H)
    if t: m = glyphs(t, W, H, f, fill, box and [round(v * K) for v in box])[..., None]; c = c * (1 - m) + hx(ink) ** 2.2 * m
    a = c * tb[..., None] * power; q = round(.035 * K); a[:q] = a[-q:] = 0; a[:, :q] = a[:, -q:] = 0; save(n, a)
P = lambda pts, W, H: np.round(np.array(pts) * (W, H)).astype(np.int32)
def fill(c, pts, col, W, H): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [P(pts, W, H)], 255, cv2.LINE_AA); m = m[..., None] / 255.; c[:] = c * (1 - m) + hx(col) ** 2.2 * m
def disc(c, x, y, r, col, W, H, ry=None): m = np.zeros((H, W), np.uint8); cv2.ellipse(m, (round(x * W), round(y * H)), (round(r * W), round((ry or r) * W)), 0, 0, 360, 255, -1, cv2.LINE_AA); m = m[..., None] / 255.; c[:] = c * (1 - m) + hx(col) ** 2.2 * m

# 灯管招牌
def bat(W, H, r):                                              # 押店：上面蝠形、下面一个圆
    m = np.zeros((H, W), np.uint8); q = round(r * 2); cv2.ellipse(m, (W // 2, round(H * .66)), (round(W * .36), round(W * .36)), 0, 0, 360, 255, q, cv2.LINE_AA)
    pts = [(.5, .30), (.42, .20), (.30, .13), (.12, .12), (.10, .20), (.19, .24), (.16, .32), (.28, .33), (.34, .41), (.5, .38)]; pts += [(1 - x, y) for x, y in pts[::-1]]; cv2.polylines(m, [P(pts, W, H)], True, 255, q, cv2.LINE_AA); return m / 255.
def fishline(W, H, r):
    m = np.zeros((H, W), np.uint8); q = round(r * 2); t = np.linspace(0, math.pi, 30); up = [(.07 + .20 * (1 - math.cos(a)) / 2, .5 - .20 * math.sin(a)) for a in t]; dn = [(x, 1 - y) for x, y in up]
    cv2.polylines(m, [P(up, W, H)], False, 255, q, cv2.LINE_AA); cv2.polylines(m, [P(dn, W, H)], False, 255, q, cv2.LINE_AA); cv2.polylines(m, [P([(.27, .5), (.33, .34), (.33, .66), (.27, .5)], W, H)], False, 255, q, cv2.LINE_AA); cv2.circle(m, (round(.12 * W), round(.46 * H)), q, 255, -1, cv2.LINE_AA); return m / 255.
neon('linwan', 1.7, 4.6, '鳞丸', '魏', '#ff3a2c', '#ffc53a')
neon('xiaoye', 3.0, 1.35, '宵夜', '黑', '#ffab2e', '#3b86ff')
neon('jiulou', 1.75, 6.0, '大酒楼', '魏', '#ff4030', '#ffcf4a', rim2='#ff4030')
neon('bingshi', 3.0, 1.4, '冰室', '圆', '#74e6f2', '#2f79ff')
neon('mian', 1.5, 3.9, '云吞面', '隶', '#ffd24a', '#ff4030', dead=1)
neon('majiang', 1.35, 3.1, '麻将', '圆', '#ffd24a', '#37c97a')
neon('haixian', 4.3, 1.45, '海鲜', '魏', '#ff4a34', '#58d8ea', extra=fishline, box=(1.55, .22, 4.05, 1.23))
neon('ya', 1.9, 3.0, '押', '魏', '#ff4030', '#37c97a', extra=bat, box=(.55, 1.45, 1.35, 2.5))
neon('luguan', 1.2, 3.3, '旅馆', '黑', '#8edcff', '#8edcff')
# 灯箱
def cup(c, W, H): fill(c, [(.10, .30), (.30, .30), (.27, .74), (.13, .74)], '#b3271d', W, H); fill(c, [(.07, .80), (.33, .80), (.31, .85), (.09, .85)], '#b3271d', W, H)
def cross(c, W, H): fill(c, [(.40, .045), (.60, .045), (.60, .235), (.40, .235)], '#0f7d50', W, H); fill(c, [(.16, .11), (.84, .11), (.84, .17), (.16, .17)], '#0f7d50', W, H)
def pole(c, W, H):
    for i in range(-2, 9): fill(c, [(.03, i * .17), (.17, i * .17 - .16), (.17, i * .17 - .08), (.03, i * .17 + .08)], ('#c22f2a', '#2a4fae')[i % 2], W, H)
light('cha', 2.7, 1.15, '茶餐厅', '黑', '#efe2bd', '#b3271d', box=(.92, .08, 2.62, 1.07), pic=cup, fill=.80)
light('zhongbiao', 1.15, 3.6, '钟表行', '黑', '#1f55c4', '#eef3ff')
light('yao', 1.25, 4.2, '药房', '黑', '#e4eee4', '#0f7d50', box=(.08, 1.15, 1.17, 4.05), pic=cross)
light('shaola', 1.3, 3.4, '烧腊', '魏', '#b5231b', '#ffd66a')
light('lifa', 2.5, 1.05, '理发', '圆', '#e9ebee', '#26304c', box=(.55, .06, 2.42, .99), pic=pole)
light('chongyin', 2.8, 1.1, '冲印', '黑', '#e2a51f', '#20304f')
light('wujin', 2.6, 1.0, '五金', '黑', '#5b5a4c', '#23211c', power=.22)
light('zhusu', 1.0, 2.6, '住宿', '圆', '#c9552a', '#fff0d2')
# 大广告屏：照 lmstreet_1 尽头那几块，一块蓝、一块红、一条红的高幅、一块冷白
def moon(c, W, H):
    Y = np.linspace(1.05, .72, H, dtype=np.float32)[:, None, None]; c *= Y; disc(c, .42, .46, .17, '#eef4ff', W, H); disc(c, .47, .40, .15, '#2a72cf', W, H); fill(c, [(.70, .30), (.76, .30), (.76, .40), (.80, .47), (.80, .80), (.66, .80), (.66, .47), (.70, .40)], '#dfeaff', W, H); fill(c, [(.66, .55), (.80, .55), (.80, .70), (.66, .70)], '#1c4f9e', W, H)
def bowl(c, W, H):
    Y = np.linspace(1.05, .70, H, dtype=np.float32)[:, None, None]; c *= Y; t = np.linspace(0, math.pi, 24); fill(c, [(.5 - .24 * math.cos(a), .54 + .24 * math.sin(a) * W / H * .72) for a in t], '#ffe3c4', W, H)
    for x, y in ((.36, .49), (.5, .455), (.64, .49), (.43, .42), (.57, .42)): disc(c, x, y, .066, '#ffd089', W, H); disc(c, x - .012, y - .02, .024, '#fff3da', W, H)
def lines(c, W, H): c *= np.linspace(1.1, .55, H, dtype=np.float32)[:, None, None]
light('bill_blue', 7.6, 4.8, '', '黑', '#2f7fe0', '#fff', pic=moon); light('bill_red', 6.4, 4.2, '', '黑', '#c43342', '#fff', pic=bowl); light('bill_fin', 1.5, 15, '', '黑', '#c02a3a', '#fff', pic=lines); light('bill_white', 3.6, 5.6, '', '黑', '#a9c3cf', '#fff', pic=lines)

# 近处店面的门匾：木底描金、铁皮底白字，不自己发光（由上面的射灯照）
def plaque(n, w, h, t, f, bg, ink, rim=None):
    W, H = round(w * K), round(h * K); g = noise(H, W, 1.2, 60) * .10 + noise(H, W, 14) * .08; c = hx(bg) ** 2.2 * (1 + g)[..., None]; m = glyphs(t, W, H, f, .74, (round(.3 * K), round(.06 * K), W - round(.3 * K), H - round(.06 * K))); wear = np.clip(1 - .5 * (noise(H, W, 2.2) > 1.5), 0, 1); m = (m * wear)[..., None]
    if rim: q = frame(W, H, .05 * K, .012 * K)[..., None] * .8; c = c * (1 - q) + hx(rim) ** 2.2 * q
    save(n, c * (1 - m) + hx(ink) ** 2.2 * m)
plaque('p_jiaozi', 4.4, .72, '龙门饺子坊', '行', '#3b1a12', '#e9c787', '#a32c1c'); plaque('p_yao', 4.4, .72, '百草堂药材', '魏', '#1d140f', '#d9a94c', '#8a6426'); plaque('p_zahuo', 4.4, .72, '烟酒杂货', '黑', '#1d4a48', '#e8e6d6'); plaque('p_xiu', 4.4, .72, '电器修理', '黑', '#27304a', '#d8dce6'); plaque('p_mian', 4.4, .72, '云吞面家', '隶', '#5b1f17', '#f0dcae'); plaque('p_dan', 4.4, .72, '日夜便利', '圆', '#dfe6e2', '#1a7a55')
# 价目条：黄纸黑字竖着挂一排；红纸金字的一套
def strips(n, words, paper, ink, w=3.6, h=1.25):
    W, H = round(w * K), round(h * K); a = np.zeros((H, W, 4), np.float32); k = W / len(words)
    for i, t in enumerate(words):
        x0, x1 = round(i * k + k * .10), round((i + 1) * k - k * .10); y1 = round(H * rng.uniform(.88, .99)); m = glyphs(t, W, H, '楷', .82, (x0 + 4, round(H * .05), x1 - 4, y1 - 8))[..., None]; p = np.zeros((H, W, 1), np.float32); p[4:y1, x0:x1] = 1; c = hx(paper) ** 2.2 * rng.uniform(.8, 1.05) * (1 - m) + hx(ink) ** 2.2 * m; a[..., :3] = a[..., :3] * (1 - p) + c * p; a[..., 3:] = np.maximum(a[..., 3:], p)
    im = Image.fromarray((np.dstack([np.clip(a[..., :3], 0, 1) ** (1 / 2.2), a[..., 3]]) * 255 + .5).astype(np.uint8)); im.save(OUT / f'{n}.png'); SAVED.append((n, im.convert('RGB')))
strips('menu_a', ['韭菜饺', '三鲜饺', '鲜虾饺', '玉米饺', '香菇饺', '白菜饺', '酸汤饺'], '#d9b566', '#1f120a'); strips('menu_b', ['鱼片粥', '云吞面', '牛腩面', '炒河粉', '叉烧饭', '冻奶茶'], '#b03524', '#ffe0a0'); strips('notice', ['旺铺招租', '收购旧物', '雨天路滑'], '#c9c4b4', '#2a2622', 1.5, .62)

# 亮着的窗：4×4 格，每格一间屋。帘子、百叶、天花上的灯、窗台上的东西
S = 256; at = np.zeros((S * 4, S * 4, 3), np.float32)
for i in range(16):
    Y, X = np.mgrid[:S, :S].astype(np.float32) / S; tone = ('#ffbf73', '#ffd59a', '#ffc987', '#f6e0b8', '#ffb35e', '#bcd3f0', '#ffcf90', '#a9d8d4')[i % 8]; lx, ly = rng.uniform(.25, .75), rng.uniform(.08, .2)
    c = (hx(tone) ** 2.2) * (.16 + .80 * np.exp(-((X - lx) ** 2 * 3.2 + (Y - ly) ** 2 * 2.6)))[..., None]; c = np.where((Y < .10)[..., None], c * 1.25, c); lamp = np.exp(-(((X - lx) / .06) ** 2 + ((Y - ly) / .035) ** 2) ** 2)[..., None]; c = c + lamp * (hx('#fff0d2') ** 2.2) * 1.2
    def sil(pts, k=.16): m = np.zeros((S, S), np.uint8); cv2.fillPoly(m, [P(pts, S, S)], 255, cv2.LINE_AA); m = G(m, 1.5)[..., None] / 255.; c[:] = c * (1 - m * (1 - k))
    if i % 3 == 0: x = rng.uniform(.1, .5); sil([(x, .45), (x + .3, .45), (x + .3, 1), (x, 1)]); sil([(x + .02, .62), (x + .28, .62), (x + .28, .64), (x + .02, .64)], .5)
    if i % 4 == 1:
        for q in range(9): x = .5 + rng.uniform(-.2, .2); sil([(.5, .9), (x, rng.uniform(.55, .8)), (x + .06, rng.uniform(.6, .85))], .12)
        sil([(.42, .86), (.58, .86), (.56, 1), (.44, 1)], .1)
    if i % 4 == 2:
        for q in range(4): x = .12 + q * .2; sil([(x, .22), (x + .14, .22), (x + .13, .22 + rng.uniform(.25, .42)), (x + .01, .22 + rng.uniform(.25, .42))], .22)
    st = i % 5
    if st in (0, 1, 3):                                        # 布帘，拉开多少不一样
        for side in (0, 1):
            wd = rng.uniform(.14, .46); m = (X < wd) if side == 0 else (X > 1 - wd); fold = .55 + .30 * np.sin(X * rng.uniform(60, 85) + np.sin(Y * 3) * .6); col = hx(('#d98a4a', '#c9a27a', '#b9584a', '#8fa6b8')[(i + side) % 4]) ** 2.2; q = col * fold[..., None] * (.50 + .25 * (1 - Y))[..., None]; c = np.where(m[..., None], q, c)
    if st == 2: b = (.5 + .5 * np.cos(Y * 2 * math.pi * 22)) ** .6; dn = rng.uniform(.5, .98); c = np.where((Y < dn)[..., None], c * (.18 + .55 * b)[..., None], c)
    e = np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)); c = c * np.clip(.45 + e * 9, 0, 1)[..., None]; at[(i // 4) * S:(i // 4 + 1) * S, (i % 4) * S:(i % 4 + 1) * S] = c
save('windows', at)
# 组织牌：水里映的就是牌子本身
for k, w, h in (('gov', 300, 200), ('lgd', 100, 236), ('pl', 292, 70), ('lee', 318, 146)):
    im = np.asarray(Image.open(ROOT / f'site/orgs/lungmen/img/sign-{k}-on.webp').convert('RGBA')).astype(np.float32) / 255; q = 2.5; im = im[round(56 * q):round((56 + h) * q), round(92 * q):round((92 + w) * q)]; save('org_' + k, (im[..., :3] * im[..., 3:]) ** 2.2)
sh = Image.new('RGB', (2400, 1900), (40, 40, 46)); x = y = 10; row = 0
for n, im in SAVED:
    k = min(300 / im.height, 420 / im.width); im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    if x + im.width > 2390: x, y, row = 10, y + row + 10, 0
    sh.paste(im, (x, y)); x += im.width + 10; row = max(row, im.height)
sh.crop((0, 0, 2400, y + row + 10)).save(OUT / '_sheet.png'); print(len(SAVED), '张')

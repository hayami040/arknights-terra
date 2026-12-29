"""五块牌子，各出两张透明底的图：通电（_on）、没通电（_off）。形状来自 marks.json 和思源黑体，料子和光在这里算：
灯管按圆柱打光，灯箱按面板后面两根灯管打光，路牌是反光膜。光晕算好了烤进图里，网页里只换透明度。
用法：uv run --no-project --python 3.12 --with pillow --with numpy --with scipy --with opencv-python-headless --with svgpathtools python -I art/orgs/lungmen/signs.py
产物 site/orgs/lungmen/img/sign-<块>-on.webp、-off.webp。四周留的边 PAD 和 lungmen.js 的 SIGN_PAD 要一致。看图用的 png 在 _tmp"""
import json, pathlib, re
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as N
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; OUT = ROOT / 'site/orgs/lungmen/img'; OUT.mkdir(parents=True, exist_ok=True); MARK = json.loads((HERE / 'marks.json').read_text())
K, PAD = 2.5, dict(l=92, t=56, r=92, b=56); FONT = str(HERE / 'fonts/_下载/SourceHanSansSC-Bold.otf'); rng = np.random.default_rng(5)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s) if s > .2 else a
def polys(d, sx, sy, ox, oy):
    P, cur = [], []
    for c, a in re.findall(r'([MLCZ])([^MLCZ]*)', d):
        v = np.array([float(q) for q in a.split()]).reshape(-1, 2) if a.strip() else None
        if c == 'M': cur = [v[0]]
        elif c == 'L': cur += list(v)
        elif c == 'C':
            a0 = cur[-1]; cur += [(1 - t) ** 3 * a0 + 3 * (1 - t) ** 2 * t * v[0] + 3 * (1 - t) * t * t * v[1] + t ** 3 * v[2] for t in np.linspace(.125, 1, 8)]
        else: P.append(np.round((np.array(cur) * (sx, sy) + (ox, oy)) * 16).astype(np.int32))
    return P
class Sheet:
    """一块牌子的画布，坐标用设计稿像素，原点是牌子的左上角"""
    def __init__(s, key, w, h): s.key, s.w, s.h = key, w, h; s.W, s.H = round((w + PAD['l'] + PAD['r']) * K), round((h + PAD['t'] + PAD['b']) * K); s.rgb = {q: np.zeros((s.H, s.W, 3), np.float32) for q in ('on', 'off')}; s.a = {q: np.zeros((s.H, s.W), np.float32) for q in ('on', 'off')}; s.glow = np.zeros((s.H, s.W, 3), np.float32)
    def xy(s, x, y): return (x + PAD['l']) * K, (y + PAD['t']) * K
    def path(s, name, x, y, w, h, part='d'):
        bw, bh = MARK[name]['box']; k = min(w / bw, h / bh); m = np.zeros((s.H, s.W), np.uint8); cv2.fillPoly(m, polys(MARK[name][part], k * K, k * K, *s.xy(x + (w - bw * k) / 2, y + (h - bh * k) / 2)), 255, cv2.LINE_AA, 4); return m / 255.
    def text(s, t, x, y, size, vertical=False, step=1.):
        im = Image.new('L', (s.W, s.H)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, round(size * K))
        for i, c in enumerate(t): px, py = s.xy(x + (0 if vertical else i * size * step), y + (i * size * step if vertical else 0)); d.text((px, py), c, 255, f, anchor='mm')
        return np.asarray(im) / 255.
    def rect(s, x0, y0, x1, y1, r=0): Y, X = np.mgrid[:s.H, :s.W]; (a, b), (c, d) = s.xy(x0, y0), s.xy(x1, y1); r *= K; q = np.hypot(np.maximum(np.abs(X + .5 - (a + c) / 2) - (c - a) / 2 + r, 0), np.maximum(np.abs(Y + .5 - (b + d) / 2) - (d - b) / 2 + r, 0)) - r; return np.clip(.5 - q, 0, 1)
    def put(s, m, on, off=None):
        for q, c in (('on', on), ('off', on if off is None else off)): c = hx(c) if isinstance(c, str) else c; s.rgb[q] = s.rgb[q] * (1 - m[..., None]) + c * m[..., None]; s.a[q] = s.a[q] * (1 - m) + m
    def bar(s, x0, y0, x1, y1):                                                              # 钢架：上沿亮、下沿暗
        m = s.rect(x0, y0, x1, y1, .6); (_, a), (_, b) = s.xy(0, y0), s.xy(0, y1); v = np.clip((np.arange(s.H) - a) / (b - a), 0, 1)[:, None, None]; s.put(m, hx('#454a6b') * (1 - v) + hx('#0f101d') * v, hx('#30344f') * (1 - v) + hx('#0b0c16') * v)
    def shine(s, m, c, spread, power): s.glow += G(m, spread * K)[..., None] * hx(c) * power
    def tube(s, m, on, off='#33150c', core='#fffbe6', glow=1., thick=None):
        """灯管：圆柱面。通电是亮芯加一圈光晕，没通电是暗玻璃，左上有一道反光"""
        dt = N.distance_transform_edt(m > .5); R = thick * K if thick else max(1.2, np.percentile(dt[dt > 0], 92)); z = np.sqrt(np.clip(1 - (1 - np.clip(dt / R, 0, 1)) ** 2, 0, 1)); hgt = G(z * R, .8); gy, gx = np.gradient(hgt); spec = np.clip((-gx * .5 - gy * .75), 0, 1) * (z > .1)
        sh = G(np.roll(m, (round(2.2 * K), round(1.2 * K)), (0, 1)), 1.2 * K) * (1 - m) * .5; s.put(sh, '#05060d')
        q = np.clip((z - .35) / .65, 0, 1)[..., None] ** 1.3; s.put(m, hx(on) * (.86 + .14 * z[..., None]) * (1 - q * .72) + hx(core) * q * .72, hx(off) * (.55 + .8 * z[..., None]) + spec[..., None] * hx('#8d8fae') * .55)
        for sp, p in ((1.4, .55), (4, .42), (11, .34), (26, .2)): s.shine(m, on, sp, p * glow)
    def save(s):
        g = np.clip(s.glow, 0, None); g = 1 - np.exp(-g); on = s.rgb['on'] + g * (1 - s.rgb['on'] * .75); ga = g.max(-1); a_on = 1 - (1 - s.a['on']) * (1 - ga)
        for q, c, a in (('on', on, a_on), ('off', s.rgb['off'], s.a['off'])):
            if q == 'on': c = np.where(s.a['on'][..., None] > .999, on, on)
            u = np.clip(c / np.maximum(a, 1e-3)[..., None], 0, 1); im = Image.fromarray((np.dstack([u, np.clip(a, 0, 1)]) * 255 + .5).astype(np.uint8)); im.save(OUT / f'sign-{s.key}-{q}.webp', quality=90, method=6, alpha_quality=90); im.save(HERE / f'_tmp/{s.key}-{q}.png')
(HERE / '_tmp').mkdir(exist_ok=True)
nz = lambda shp, s, ax=1: (lambda q: (q - q.mean()) / q.std())(N.gaussian_filter(rng.normal(size=shp).astype(np.float32), (s * K, s * K * ax)))

# 龙门：主楼上的立体字。面是高透乳白灯片，边是一圈深金属壳，保留冷白高光峰值与柔和外晕
s = Sheet('gov', 300, 188); m = np.maximum(s.path('dragon', 72, 0, 156, 139), np.maximum(s.text('龙', 122, 171, 38), s.text('门', 178, 171, 38)))
for x in (96, 204): s.bar(x - 1.5, 30, x + 1.5, 196)
for y in (52, 118): s.bar(40, y - 1.5, 260, y + 1.5)
rim = np.clip(sum(np.roll(m, (round(i * K * .55), round(i * K * .35)), (0, 1)) for i in range(1, 10)), 0, 1); s.put(rim, '#394162', '#101322'); e = G(m, 1.1 * K); s.put(m, hx('#ffffff') * .48 + hx('#dce6ff') * (.28 + .28 * e[..., None]), hx('#2a304d') * (.75 + .35 * e[..., None]))
[s.shine(m, '#9ebaff', sp, p) for sp, p in ((2.2, .36), (8, .34), (24, .26), (36, .14))]; s.save()

# 近卫局：竖灯箱（暗青磨砂亚克力面 + 深枪灰 10px 侧箱厚度 + 亮青内管高光）
s = Sheet('lgd', 100, 236)
for y in (40, 190): s.bar(-92, y - 3, 4, y + 3); s.bar(-92, y + 9, 4, y + 11)
s.put(s.rect(8, 6, 111, 245, 3), '#070e16', '#05080f'); s.put(s.rect(3, 2, 106, 240, 2), '#1e3440', '#121924'); s.put(s.rect(0, 0, 100, 236, 2), '#486c7c', '#1c2432'); f = s.rect(4, 4, 96, 232, 1); Y, X = np.mgrid[:s.H, :s.W]; u = (X / K - PAD['l']) / 100; v = (Y / K - PAD['t']) / 236; tubes = np.exp(-((u - .3) / .16) ** 2) + np.exp(-((u - .7) / .16) ** 2); fall = np.clip(1 - (np.abs(v - .5) / .5) ** 6 * .5, 0, 1); face = hx('#0e323a') * (.68 + .48 * tubes * fall)[..., None] * (1 + .03 * nz((s.H, s.W), 7))[..., None]
s.put(f, face, hx('#0e1622') * (1 + .05 * nz((s.H, s.W), 7))[..., None]); m = np.maximum(s.path('shield', 13, 10, 74, 92), s.text('龙门近卫局', 50, 122, 20.5, True, 1.16)); s.put(m, hx('#dcfeff') * (.88 + .14 * tubes)[..., None], '#2c4052')
s.shine(m, '#66eef4', 2.0, .42); s.shine(f, '#32aeb8', 11, .34); s.shine(f, '#268896', 32, .24); s.save()

# 路牌：带真实金属包边与 8px 侧箱投影的反光牌
def plate(key, w, h, base, line, ink, build, glow, wall):
    s = Sheet(key, w, h); [s.bar(x - 3, -34, x + 3, h * .5) for x in (w * .2, w * .8)]; s.bar(-92 if wall < 0 else w * .2 - 14, -37, w * .8 + 14 if wall < 0 else w + 92, -31)
    s.put(np.roll(s.rect(0, 0, w, h, 8), (round(7 * K), round(5 * K)), (0, 1)), '#05060e')
    s.put(np.roll(s.rect(0, 0, w, h, 8), (round(3.5 * K), round(2.5 * K)), (0, 1)), '#1c2238', '#101322')
    v = np.clip((np.arange(s.H) / K - PAD['t']) / h, 0, 1)[:, None]; sheen = (1.22 - .46 * v) * (1 + .035 * nz((s.H, s.W), 14) + .03 * nz((s.H, s.W), .5)); r = s.rect(0, 0, w, h, 8)
    s.put(r, hx(base) * sheen[..., None], hx(base) * .34 * sheen[..., None]); edge = r - s.rect(1.4, 1.4, w - 1.4, h - 1.4, 7); s.put(np.clip(edge, 0, 1) * .85, '#9ea6d4', '#2c3050')
    m = np.maximum(s.rect(5, 5, w - 5, h - 5, 5) - s.rect(8, 8, w - 8, h - 8, 3), build(s, 0)); wear = np.clip(.94 - .5 * (nz((s.H, s.W), .9) > 2.15) - .22 * (nz((s.H, s.W), 3) > 1.6), 0, 1); s.put(m * wear, hx(line) * (.98 + .1 * (1 - v))[..., None], hx(line) * .36)
    k = build(s, 1)
    if k is not None: s.put(k * .94, ink, hx(ink) * .4)
    scr = np.zeros((s.H, s.W), np.uint8)
    for _ in range(26): x, y = s.xy(rng.uniform(0, w), rng.uniform(0, h)); a = rng.normal(.4, .5); l = rng.uniform(4, 26) * K; cv2.line(scr, (int(x), int(y)), (int(x + l * np.cos(a)), int(y + l * np.sin(a))), int(rng.uniform(30, 110)), 1, cv2.LINE_AA)
    s.put(G(scr / 255., .5) * r * .5, '#aab0d0', '#3a3f5c')
    for x in (15, w - 15):
        for y in (h / 2,): q = s.rect(x - 1.8, y - 1.8, x + 1.8, y + 1.8, 1.8); s.put(q * .0, '#9aa0c4', '#33374f')
    if glow: s.shine(r, glow, 9, .24); s.shine(r, glow, 28, .18)
    s.save()
plate('pl', 292, 70, '#182478', '#dce2ff', '#000000', lambda s, i: None if i else np.maximum(s.path('penguin', 16, 9, 52, 52), s.text('企鹅物流站点', 96, 35, 26.5)), '#385cff', -1)
plate('slum', 300, 78, '#0a4c35', '#d3ddd5', '#041109', lambda s, i: s.path('rat', 226, 10, 58, 58) if i else np.maximum(s.path('ward', 16, 13, 52, 52), s.text('下城区', 106, 39, 34)), None, 1)

# 鲤氏：折成两面的霓虹
s = Sheet('lee', 318, 146); w, h = 318, 146; A = [(0, .2 * h), (.56 * w, 0), (.56 * w, .8 * h), (0, h)]; B = [(.56 * w + 5, 0), (w, .16 * h), (w, .90 * h), (.56 * w + 5, .74 * h)]
def onto(masks, quad, bw, bh): T = cv2.getPerspectiveTransform(np.float32([(0, 0), (bw, 0), (bw, bh), (0, bh)]), np.float32([s.xy(*p) for p in quad])); return [cv2.warpPerspective(G(q.astype(np.float32), .9), T, (s.W, s.H), flags=cv2.INTER_AREA) for q in masks]
def flat(name, part, bw, bh): q = np.zeros((bh, bw), np.uint8); cv2.fillPoly(q, polys(MARK[name][part], 1, 1, 0, 0), 255, cv2.LINE_AA, 4); return q / 255.
bw, bh = MARK['lee1']['box']; green, gold = onto([flat('lee1', 'green', bw, bh), flat('lee1', 'gold', bw, bh)], A, bw, bh); bw, bh = MARK['lee2']['box']; ch = flat('lee2', 'gold', bw, bh); keep = np.zeros_like(ch); amber = np.zeros_like(ch)
V = 700 / 640; J = lambda y: round(y * V)          # 拉正时竖着多留了一截
for cx, cy in MARK['cells']:
    cy = J(cy); keep[cy + J(21):cy + J(306), cx + 17:cx + 253] = 1; q = np.zeros(ch.shape, np.uint8)
    for i in range(2): cv2.line(q, (cx + 36, cy + J(327)), (cx + 268, cy + J(330)), 255, 11, cv2.LINE_AA); cv2.line(q, (cx + 268, cy + J(330)), (cx + 271, cy + J(50)), 255, 9, cv2.LINE_AA)
    r = 12; x0, y0, x1, y1 = cx + 5, cy + 5, cx + 263, cy + J(319); cv2.polylines(q, [np.array([(x0, y0 + r), (x0 + 4, y0 + 4), (x0 + r, y0), (x1 - r, y0 + 2), (x1 - 4, y0 + 6), (x1, y0 + r), (x1, y1 - r), (x1 - 4, y1 - 4), (x1 - r, y1), (x0 + r, y1 - 2), (x0 + 4, y1 - 6), (x0, y1 - r)])], True, 255, 9, cv2.LINE_AA); amber = np.maximum(amber, q / 255.)
small, amb = onto([ch * keep, amber * (1 - keep)], B, bw, bh)
back = np.zeros((s.H, s.W), np.uint8); [cv2.fillPoly(back, [np.round(np.array([s.xy(*p) for p in q]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4) for q in (A, B)]; s.bar(300, 40, 410, 44); s.bar(300, 100, 410, 104)
s.put(back / 255. * .72, '#0b0a12', '#0a0a14')
s.tube(green, '#43e86c', off='#0c2616', core='#d8ffe0', glow=.78); s.tube(gold, '#ffdc3e', off='#33170b', core='#fffcd0', glow=.88); s.tube(np.clip(amb * 1.25, 0, 1), '#ff9c30', off='#2f1409', core='#ffe098', glow=.62); s.tube(np.clip(small * 1.3, 0, 1), '#ffdc3e', off='#33170b', core='#fffcd0', glow=.62); s.save()

"""五块布的轮廓、颜色、花纹、徽记。用法：art/r.sh art/orgs/acahualla/cloth_paint.py outline|paint <代号>
底色、花纹照官方部族卡 Avg_ac12_5/6/7/9 和门票 夏活2022_09；布的边和磨损照部族地图右上角那块布。没有用官方图的像素。
产物：site/orgs/acahualla/img/cloth-<代号>.webp（带透明边和影子）"""
import json, pathlib, re, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur, map_coordinates
P = pathlib.Path(__file__).resolve().parents[3]; O = P / 'out/orgs/acahualla'; IMG = P / 'site/orgs/acahualla/img'; EMB = json.loads((pathlib.Path(__file__).parent / 'emblems.json').read_text())
K, PAD = 3, 40                                      # 图是设计稿的几倍；四周留多少给影子（设计稿像素）
hexa = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
# size 布在 1440×900 设计稿里的宽高；mark 徽记中心和宽，从布的左上角量；calm 人站的地方，花纹让开
CLOTH = {
    'senran': dict(size=(290, 372), seed=5, bg='#f0c800', deep='#2b2500', glow='#ffdc14', mark=(75, 54, 132), ink={'body': '#0c0a02', 'head': '#807f7a'}, calm=[(217, 80), (75, 270), (217, 270)]),
    'gwill': dict(size=(264, 222), seed=8, bg='#5f7312', deep='#131a05', glow='#73891a', mark=None, ink={}, calm=[(66, 98), (192, 98), (100, 24), (164, 24)]),
    'flint': dict(size=(280, 176), seed=14, bg='#247f6d', deep='#16120d', glow='#2f9a85', mark=(74, 74, 116), ink={'body': '#231a13', 'lines': '#f6f7f2', 'gem': '#f6f7f2'}, calm=[(206, 72), (74, 150)]),
    'inam': dict(size=(290, 200), seed=21, bg='#55575b', deep='#121214', glow='#6b6e73', mark=(76, 76, 118), ink={'squares': '#f6f6f4', 'gold': '#f0a526', 'holes': '#5f6166'}, calm=[(216, 76), (76, 150)]),
    'durin': dict(size=(486, 548), seed=27, bg='#3448ae', deep='#0d1440', glow='#4058c6', mark=None, ink={}, calm=[(72, 80), (186, 178), (72, 272), (186, 434), (306, 106), (414, 248), (322, 404), (390, 40)]),
}


def clouds(h, w, size, rng, octaves=4):
    t, amp = np.zeros((h, w)), 1.; yy, xx = np.mgrid[0:h, 0:w]
    for i in range(octaves):
        s = max(2., size / 2 ** i); n = rng.normal(size=(int(h / s) + 4, int(w / s) + 4)); t += amp * map_coordinates(n, [yy / s + 1, xx / s + 1], order=3, mode='nearest'); amp *= .5
    return t / t.std()


def outline(code):
    """边：大致直，有缓的弯；隔一段缺一小块、裂一道尖口、甩出一根尖刺"""
    c = CLOTH[code]; rng = np.random.default_rng(c['seed']); w, h = c['size']; pts = []
    corners = [(0, 0), (w, 0), (w, h), (0, h)]; corners = [(x + rng.uniform(-8, 8), y + rng.uniform(-6, 6)) for x, y in corners]
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        L = np.hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -dy, dx; bow = rng.uniform(3, 8) * rng.choice((-1, 1)); s = 0; prof = {}
        while s < L: prof[s] = bow * np.sin(np.pi * s / L) + rng.normal() * .22; s += rng.uniform(9, 26)
        for _ in range(rng.integers(1, 3)):
            s = rng.uniform(14, L - 24); kind = rng.choice(['chip', 'slit', 'spike'], p=[.45, .3, .25]); base = bow * np.sin(np.pi * s / L); size = rng.uniform(5, 15)
            for k in [k for k in prof if s - 1 < k < s + size + 1]: prof.pop(k)
            if kind == 'chip': d = rng.uniform(1.5, 4.5); prof.update({s: base, s + .8: base + d, s + size * .5: base + d * rng.uniform(.6, 1.2), s + size - .6: base + d * .7, s + size: base})
            elif kind == 'slit': prof.update({s: base, s + 1.6: base + rng.uniform(8, 17), s + 3: base + .4})
            else: prof.update({s: base, s + size * .75: base - rng.uniform(2, 5), s + size: base + 1.2})
        for s in sorted(prof): pts.append(((x0 + dx * s + nx * prof[s] + PAD) * K * 2, (y0 + dy * s + ny * prof[s] + PAD) * K * 2))
    im = Image.new('L', ((w + PAD * 2) * K * 2, (h + PAD * 2) * K * 2)); ImageDraw.Draw(im).polygon(pts, fill=255); im.resize((im.width // 2, im.height // 2), Image.LANCZOS).convert('RGB').save(O / f'{code}_mask.png')


def shape(d, k, x, y, size):
    out = np.zeros(size[::-1], 'uint8'); p = [np.round((np.array([[float(v) for v in q.split()] for q in s.split('L')]) * k + (x, y)) * 16).astype(int).reshape(-1, 1, 2) for s in re.findall(r'M([^Z]+)Z', d)]
    cv2.fillPoly(out, p, 255, cv2.LINE_AA, 4); return out / 255.


def triangles(h, w, a, up=True):
    """一排排三角，一上一下只印朝上的"""
    b = a * .88; yy, xx = np.mgrid[0:h, 0:w].astype(float); r = np.floor(yy / b); fy = yy / b - r; x = (xx / a + (r % 2) * .5) % 1; f = np.abs(x - .5) * 2; return (f < (fy if up else 1 - fy) * .92).astype(float)


# 竖窗里森蚺的徽记换到右边：同一块布，另印一张
TALL = {'senran': dict(mark=(212, 70, 132), calm=[(80, 78), (80, 266), (212, 266)])}


def paint(code, tail=''):
    c = dict(CLOTH[code], **(TALL[code] if tail else {})); rng = np.random.default_rng(c['seed'] + 50); L = np.asarray(Image.open(O / f'{code}_light.png').convert('RGBA'), float) / 255; S = np.asarray(Image.open(O / f'{code}_shadow.png').convert('RGBA'), float) / 255
    m = np.asarray(Image.open(O / f'{code}_mask.png').convert('L'), float) / 255; h, w = m.shape; W, H = c['size']; yy, xx = np.mgrid[0:h, 0:w].astype(float); u, v = xx / K - PAD, yy / K - PAD
    n1, n2, n3 = clouds(h, w, 260, rng), clouds(h, w, 60, rng), clouds(h, w, 14, rng, 3); n4 = clouds(h, w, 420, rng, 2)
    q = cv2.warpAffine(rng.normal(size=(h * 2, w * 2)), cv2.getRotationMatrix2D((w, h), 0, 1), (w * 2, h * 2)); q = blur(q, (2.2, 30)); q = cv2.warpAffine(q, cv2.getRotationMatrix2D((w, h), 28, 1), (w * 2, h * 2))[h // 2:h // 2 + h, w // 2:w // 2 + w]; streak = q / q.std()
    # 底色：中间亮，往四边沉下去，官方那几张卡都是这样；一层顺着一个方向的刷痕
    d = -14 * np.log(sum(np.exp(-q / 14) for q in (u, W - u, v, H - v))) + n1 * 5 + n4 * 7; r = np.hypot((u - W * .5) / W, (v - H * .42) / H); bg, deep, glow = (hexa(c[k]) for k in ('bg', 'deep', 'glow'))
    col = bg + (glow - bg) * np.clip(1 - r / .45 + n1 * .06, 0, 1)[..., None]; dark = np.clip(np.clip(1 - d / 40, 0, 1) ** 1.5 * .86 + np.clip(r - .54, 0, 1) * 1.6, 0, .92); col = col + (deep - col) * dark[..., None]
    col *= (1 + .003 * streak + .010 * n2)[..., None]
    # 花纹：只印在一圈，中间和人站的地方磨没了
    calm = np.zeros((h, w))
    for x, y in c['calm']: calm = np.maximum(calm, np.exp(-(((u - x) / 62) ** 2 + ((v - y - 12) / 66) ** 2) ** 2))
    x, y, mw = c['mark'] or (-999, -999, 1); calm = np.maximum(calm, np.exp(-(((u - x) / 76) ** 2 + ((v - y) / 58) ** 2) ** 2)); worn = np.clip(n1 * 1.1 + n2 * .55 + n3 * .10 + .75, 0, 1)
    PRINT[code](col, u, v, W, H, 1, calm, worn, n1, n2, n3, rng)
    # 徽记，带一点干刷的缺口
    e = EMB[code] if c['mark'] else dict(size=[1, 1], parts=[]); k = mw * K / e['size'][0]; dry = np.clip((n3 * .8 + 2.6), 0, 1)
    for q in e['parts']:
        a = shape(q['d'], k, (PAD + x - mw / 2) * K, (PAD + y) * K - e['size'][1] * k / 2, (w, h)) * dry; col += (hexa(c['ink'][q['role']]) - col) * a[..., None]
    # 布纹、边上露出来的线和一点发白的磨边
    weave = np.sin(xx * 2 * np.pi / 3.1 + n2 * .5) * np.sin(yy * 2 * np.pi / 3.1 + n2 * .5); col *= (1 + .010 * weave + .008 * n3)[..., None]
    inner = blur(m, 2.2 * K); rim = np.clip((1 - inner) * 2.6 - .35 + n3 * .12, 0, 1) * (m > .5); col *= (1 - rim * .5)[..., None]
    light = np.where(L[..., 3:] > .01, L[..., :3] / np.maximum(L[..., 3:], .01), .7).mean(2); base = np.median(light[m > .9]); g = np.clip(light / base, 0, 2); g = 1 + (g - 1) * np.where(g < 1, 2.0, 1.5); print('明暗', np.percentile(g[m > .9], (2, 50, 98)).round(2)); col = np.clip(col * g[..., None], 0, 255)
    alpha = np.clip(m * 1.02, 0, 1); sh = np.clip(S[..., 3] * .95, 0, .8) * (1 - alpha); a = alpha + sh; rgb = np.where(a[..., None] > 0, (col * alpha[..., None] + np.array([16, 20, 8.]) * sh[..., None]) / np.maximum(a, 1e-4)[..., None], 0)
    im = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype('uint8'), 'RGBA'); im.save(O / f'{code}{tail}.png'); im.save(IMG / f'cloth-{code}{tail}.webp', quality=86, method=6); print(code + tail, im.size, (IMG / f'cloth-{code}{tail}.webp').stat().st_size // 1000, 'KB')
    if code in TALL and not tail: paint(code, '-tall')


def lay(col, colour, a): col += (hexa(colour) - col) * np.clip(a, 0, 1)[..., None]


def print_senran(col, u, v, W, H, Z, calm, worn, n1, n2, n3, rng):
    h, w = u.shape; tri = triangles(h, w, 14 * K * Z); edge, k = rim(u, v, W, H, n1); tri = tri * (1 - k) + blur(tri, 1.5 * K) * k
    lay(col, '#2e2500', tri * edge * worn * (1 - calm) * .60)
    for off, wd in ((0, 15), (34, 5), (232, 19)):                          # 斜的橙色宽带，照卡的左下角；只在边上露
        d = (u * .72 + v * .69 - 190 - off); lay(col, '#e09a00', (np.abs(d + n3 * .5) < wd).astype(float) * np.clip(edge * 1.3 + .15, 0, 1) * (1 - calm) * np.clip(worn * 1.4 - .2, 0, 1) * .75)
    spots = np.zeros((h, w), 'uint8')
    for _ in range(90): x, y = rng.normal(20, 26), rng.normal(H * .52, 34); cv2.circle(spots, (int((x + PAD) * K * 8), int((y + PAD) * K * 8)), int(abs(rng.normal(0, 1.1)) * K * 8 + 6), 255, -1, cv2.LINE_AA, 3)
    lay(col, '#f4efd8', spots / 255. * (1 - calm) * .7)


def rim(u, v, W, H, n1, at=.52):
    far = np.maximum(np.abs(u / W - .5), np.abs(v / H - .5)) * 2; return np.clip((far - at) * 3.4 + n1 * .7, 0, 1), np.clip((far - .80) * 6, 0, 1)


def fade(p, k): return p * (1 - k) + blur(p, 1.5 * K) * k


def print_gwill(col, u, v, W, H, Z, calm, worn, n1, n2, n3, rng):
    edge, k = rim(u, v, W, H, n1, .40); s = ((u * .47 + v * .88) / 13 / Z) % 1; bars = fade((np.abs(s - .5) < .23).astype(float), k)
    lay(col, '#1c2a08', fade(((((u * .47 - v * .88) / 21 / Z) % 1) < .5).astype(float), k) * edge * np.clip(-n1 * 1.5 + .2, 0, 1) * (1 - calm) * .55); lay(col, '#c9c51c', bars * edge * worn * (1 - calm) * np.clip(1.15 - k, .25, 1) * .80)


def print_flint(col, u, v, W, H, Z, calm, worn, n1, n2, n3, rng):
    edge, k = rim(u, v, W, H, n1, .30); lean = u + (v - H / 2) * .06
    for a, b in ((-20, 12), (120, 152), (262, 330)): lay(col, '#1f1812', ((lean + n2 * .4 > a) & (lean + n2 * .4 < b)).astype(float) * .92)          # 官方那张卡是一道青一道深褐的竖条
    chev = ((v + np.abs((lean - 132) % (60 * Z) - 30 * Z) * .55) / 9.5 / Z) % 1 < .46; lay(col, '#14100c', fade(chev.astype(float), k) * np.clip(edge + (lean > 236) * .8, 0, 1) * worn * (1 - calm) * .72 * (lean > 150)); tri = fade(triangles(*u.shape, 13 * K * Z), k); lay(col, '#14100c', tri * edge * worn * (1 - calm) * (lean < 120) * .70)


def print_inam(col, u, v, W, H, Z, calm, worn, n1, n2, n3, rng):
    edge, k = rim(u, v, W, H, n1, .36); a, b = ((u + v) / 15 / Z) % 1, ((u - v) / 15 / Z) % 1; ring = ((np.maximum(np.abs(a - .5), np.abs(b - .5)) > .22) & (np.minimum(np.abs(a - .5), np.abs(b - .5)) < .40)).astype(float); lay(col, '#1c1c1f', fade(ring, k) * edge * worn * (1 - calm) * .70)
    d = u - v; lay(col, '#8b8e93', ((np.abs(d - 128) < 34) | (np.abs(d + 60) < 9)).astype(float) * (1 - calm * .7) * np.clip(worn, .3, 1) * .28)
    if Z == 1: lay(col, '#d99a2a', fade(ring, k) * np.exp(-(((u - 150) / 26) ** 2 + ((v - 62) / 44) ** 2)) * worn * .75)


def print_durin(col, u, v, W, H, Z, calm, worn, n1, n2, n3, rng):
    edge, k = rim(u, v, W, H, n1 * .7, .80); h, w = u.shape
    d = u * .62 + v * .78; lay(col, '#4d63cf', ((np.abs(d - 250) < 46) | (np.abs(d - 520) < 20)).astype(float) * (1 - calm * .6) * .30)          # 门票上斜着的浅条
    small, big = triangles(h, w, 11 * K * Z, False), triangles(h, w, 26 * K * Z, False); lay(col, '#ffd21f', fade(small, k) * edge * np.clip(-n1 * 1.4 + .1, 0, 1) * (1 - calm) * .55); lay(col, '#ffd21f', fade(big, k) * edge * worn * (1 - calm) * np.clip(1.1 - k * .75, 0, 1) * .80)


PRINT = {'senran': print_senran, 'gwill': print_gwill, 'flint': print_flint, 'inam': print_inam, 'durin': print_durin}
# 档案左边那一大块：同一块布放大了看。wide 是竖的一条（右边沿着斜切的边），tall 是上面一横条。calm 是名字、徽记、介绍待的地方
PANE = {'wide': (680, 900), 'tall': (820, 470)}; K_PANE = 2


def pane(code):
    global K
    K = K_PANE; c = CLOTH[code]
    for way, (W, H) in PANE.items():
        rng = np.random.default_rng(c['seed'] + (90 if way == 'wide' else 91)); h, w = H * K, W * K; yy, xx = np.mgrid[0:h, 0:w].astype(float); u, v = xx / K, yy / K; n1, n2, n3 = clouds(h, w, 300, rng), clouds(h, w, 80, rng), clouds(h, w, 16, rng, 3)
        bg, deep, glow = (hexa(c[k]) for k in ('bg', 'deep', 'glow')); cx, cy = (.42, .36) if way == 'wide' else (.60, .40); r = np.hypot((u - W * cx) / W, (v - H * cy) / H * (.8 if way == 'wide' else 1)); col = bg + (glow - bg) * np.clip(1.15 - r / .42 + n1 * .06, 0, 1)[..., None]
        dark = np.clip(np.clip(r - .46 + n1 * .03, 0, 1) * 1.25, 0, .80); col = col + (deep - col) * dark[..., None]
        if way == 'wide': edge_x = W - (W - 555) * v / H; near = np.clip(1 - (edge_x - u) / 175 + n1 * .16, 0, 1); calm = np.clip(1 - near * 1.7, 0, 1)
        else: near = np.clip((u - 330) / 160 + n1 * .2, 0, 1); calm = np.clip(1 - near * 1.4, 0, 1) + .55 * np.exp(-(((u - 590) / 150) ** 2 + ((v - 200) / 110) ** 2) ** 2); calm = np.clip(calm, 0, 1)
        worn = np.clip(n1 * .8 + n2 * .5 + n3 * .10 + 1.0, 0, 1)
        globals()['rim'] = lambda *a, **q: (np.ones((h, w)), np.zeros((h, w)))          # 整条都印，不分里外
        PRINT[code](col, u, v, W, H, 2.0, calm, worn, n1, n2, n3, rng); globals()['rim'] = RIM
        weave = np.sin(xx * 2 * np.pi / 4.2 + n2) * np.sin(yy * 2 * np.pi / 4.2 + n2); fold = clouds(h, w, 520, rng, 2); col *= (1 + .016 * weave + .012 * n3 + .022 * fold)[..., None]
        Image.fromarray(col.clip(0, 255).astype('uint8')).save(IMG / f'pane-{code}-{way}.webp', quality=80, method=6); print(code, way, (IMG / f'pane-{code}-{way}.webp').stat().st_size // 1000, 'KB')


RIM = rim
if __name__ == '__main__': O.mkdir(parents=True, exist_ok=True); IMG.mkdir(parents=True, exist_ok=True); {'outline': outline, 'paint': paint, 'pane': pane}[sys.argv[1]](sys.argv[2])

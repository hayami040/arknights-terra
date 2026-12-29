"""五枚徽记描成矢量，写 site/orgs/council/crests.js、badge.svg，并和原图叠着比。
三家家徽的尺寸是对着扫描图拟合出来的（scan.py 先裁好）；松鼠是照扫描图的轮廓描的，环形图的反白版细节多，被环切掉的上下用图例补。
用法：art/r.sh art/orgs/council/crests.py        对照图 docs/次级势力/三族议会/检查/标志_对照.jpg"""
import json, pathlib, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as N
R = pathlib.Path(__file__).resolve().parents[3]; SC = R / 'out/orgs/council/scan'; load = lambda n: np.load(SC / f'{n}.npy').clip(0, 1)
f1 = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
line = lambda q: 'M' + 'L'.join(f'{f1(x)} {f1(y)}' for x, y in q) + 'Z'
circle = lambda x, y, r: f'M{f1(x-r)} {f1(y)}a{f1(r)} {f1(r)} 0 1 0 {f1(2*r)} 0a{f1(r)} {f1(r)} 0 1 0 {f1(-2*r)} 0Z'
def curve(q):
    """一圈点变成平滑的三次曲线"""
    q = np.asarray(q); a, b, c = np.roll(q, 1, 0), np.roll(q, -1, 0), np.roll(q, -2, 0); s = f'M{f1(q[0,0])} {f1(q[0,1])}'
    for i in range(len(q)): u, v, e = q[i] + (b[i] - a[i]) / 6, b[i] - (c[i] - q[i]) / 6, b[i]; s += f'C{f1(u[0])} {f1(u[1])} {f1(v[0])} {f1(v[1])} {f1(e[0])} {f1(e[1])}'
    return s + 'Z'
def bar(a, b, w):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]) * w / 2; return line([a - d * w / 2 + n, b + d * w / 2 + n, b + d * w / 2 - n, a - d * w / 2 - n])
def silverash(cx=56.33, cy=69.27, top=64.1, half=54.37, base=29., r0=11.13, w0=1.46, w1=1.76):
    V = [np.array(v) for v in ((0, -top), (half, base), (-half, base))]; out = []
    for i in range(30):                                                       # 三十根芒，每根隔 12 度，外缘收成三角形
        a = np.deg2rad(i * 12); d = np.array([np.sin(a), -np.cos(a)]); far = 1e9
        for u, v in zip(V, V[1:] + V[:1]):
            m = np.array([d, u - v]).T
            if abs(np.linalg.det(m)) > 1e-9: t, s = np.linalg.solve(m, u); far = min(far, t) if t > 0 and -.001 <= s <= 1.001 else far
        n = np.array([-d[1], d[0]]); c = np.array([cx, cy]); out.append(line([c + d * r0 + n * w0 / 2, c + d * far + n * w1 / 2, c + d * far - n * w1 / 2, c + d * r0 - n * w0 / 2]))
    return ''.join(out)
def pailrloche(cx=49.36, cy=63.17, W=35.91, A=52.68, B=16.97, h=15.65, A2=53.96, B2=18.19, h2=13.83, w=4.04, r=12.35, fx=12.69, fy=8.16, ft=13.97):
    out = []
    for s in (-1, 1):                                                         # 上面两层折角、下面两层折角，外面那几道拐回来互相穿过
        for v, ap, hook in ((-1, A, h), (-1, A - B, h2), (1, A2, h), (1, A2 - B2, 0)):
            wide = W if hook else W * .45; c = (cx + s * wide, cy + v * (ap - wide)); out.append(bar((cx, cy + v * ap), c, w)); hook and out.append(bar(c, (c[0] - s * hook, c[1] - v * hook), w))
    y = cy + fy + 9.6; q = 2.5; return ''.join(out) + circle(cx, cy - ft, r) + circle(cx - fx, cy + fy, r) + circle(cx + fx, cy + fy, r) + line([(cx, y - q), (cx + q, y), (cx, y + q), (cx - q, y)])
def browntail(cx=52.3, cy=50.2, Ro=42.3, rim=2.1, teeth=42, depth=3.4):
    a, b = load('browntail'), 1 - load('browntail_ring'); k = 10; h, w = a.shape; yy, xx = np.mgrid[0:h * k, 0:w * k] / k; s, t, dx, dy = 1.916, -.052, 96.851, 71.395; c, n = np.cos(t), np.sin(t); u, v = xx - 52, yy - 50; X, Y = dx + s * (c * u - n * v), dy + s * (n * u + c * v)
    far = np.hypot(X + 285 - 485, Y + 20 - 497); inside = np.clip((far - 374) / 6, 0, 1) * np.clip((454 - far) / 6, 0, 1); F = N.map_coordinates(b, [Y, X], order=3, mode='nearest') * inside + N.map_coordinates(a, [yy, xx], order=3) * (1 - inside); r = np.hypot(xx - cx, yy - cy)
    m = (N.gaussian_filter(F, 1.4) > .47) & (r < Ro - rim * .5); lab, cnt = N.label(m & (r < Ro - rim - depth - .4)); big = lab == 1 + np.argmax(np.bincount(lab.ravel())[1:]); body = big | (m & N.binary_dilation(big, iterations=round((depth + rim) * k * 1.3)) & (np.arctan2(yy - cy, xx - cx) > -1.10) & (np.arctan2(yy - cy, xx - cx) < 1.60) & ~((np.arctan2(yy - cy, xx - cx) > -.42) & (np.arctan2(yy - cy, xx - cx) < .62) & (r > Ro - rim - depth - .6)))
    body = N.binary_opening(body, iterations=1); cs, hi = cv2.findContours(body.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    for q, z in zip(cs, hi[0]):
        q = q[:, 0].astype(float) / k; L = np.hypot(*np.diff(q, axis=0, append=q[:1]).T).sum()
        if L < (14 if z[3] < 0 else 1.8): continue
        e = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0, append=q[:1]).T))]); g = np.vstack([q, q[:1]]); n_ = max(8, int(L / .85)); p = np.stack([np.interp(np.linspace(0, L, n_ * 4, endpoint=False), e, g[:, i]) for i in (0, 1)], -1); p = N.gaussian_filter1d(p, 1.5, axis=0, mode='wrap')[::4]; out.append(curve(p))
    tooth = ''
    for i in range(teeth): t0 = 2 * np.pi * i / teeth; d = np.pi / teeth * .80; at = lambda q, r_: (cx + r_ * np.cos(q), cy + r_ * np.sin(q)); tooth += line([at(t0 - d, Ro - rim + .3), at(t0, Ro - rim - depth), at(t0 + d, Ro - rim + .3)])
    ring = circle(cx, cy, Ro) + f'M{f1(cx-Ro+rim)} {f1(cy)}a{f1(Ro-rim)} {f1(Ro-rim)} 0 1 1 {f1(2*(Ro-rim))} 0a{f1(Ro-rim)} {f1(Ro-rim)} 0 1 1 {f1(-2*(Ro-rim))} 0Z'
    eye = f'M36.9 53.4a.8 .8 0 1 1 1.6 0a.8 .8 0 1 1 -1.6 0Z'; paw = line([(32.4, 71.7), (41.6, 67.2), (43.2, 71.4)])                # 眼睛和伸出去的前爪太细，描轮廓时被磨掉了，照环形图补
    return ring + tooth + '|' + ''.join(out) + eye + '|' + paw
def temple():
    """高座靠背：中间一座山叠一个圆环，两边各露出半座山。尺寸照 大殿.py 里的那一枚，和画里的是同一个"""
    k = 58; q = lambda x, z: (50 + x * k, 108 - (z - .0) * k * 1.0 + 0); w = 3.1; P = [((-.42, 1.02), (0, 1.65)), ((0, 1.65), (.42, 1.02)), ((-.42, 1.02), (.42, 1.02)), ((-.80, 1.0), (-.46, 1.45)), ((-.46, 1.45), (0, .62)), ((.80, 1.0), (.46, 1.45)), ((.46, 1.45), (0, .62))]; c = q(0, 1.23); r = .17 * k
    ring = circle(*c, r + w / 2) + f'M{f1(c[0]-r+w/2)} {f1(c[1])}a{f1(r-w/2)} {f1(r-w/2)} 0 1 1 {f1(2*r-w)} 0a{f1(r-w/2)} {f1(r-w/2)} 0 1 1 {f1(w-2*r)} 0Z'; return ''.join(bar(q(*a), q(*b), w) for a, b in P) + ring
def karlan():
    """公司徽记：外面两圈、三道弧，照 Logo_喀兰贸易.png 的轮廓描；底下的字、细经线和弧里的细缝不描"""
    a = np.asarray(Image.open(R / 'references/orgs/council/Logo_喀兰贸易.png').convert('RGBA'))[..., 3].astype(np.float32) / 255; k = 4; A = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC) > .5; yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]] / k; r = np.hypot(xx - 253.3, yy - 241); m = A & (r < 166); m[(yy > 310) & (xx > 130)] = False
    m = N.binary_opening(N.binary_closing(m, iterations=7), structure=np.hypot(*np.mgrid[-4:5, -4:5]) < 4.2); cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); ring = ''
    for R1, R2 in ((193.4, 191.2), (184, 171.2)): ring += circle(253.3, 241, R1) + f'M{f1(253.3-R2)} 241a{f1(R2)} {f1(R2)} 0 1 1 {f1(2*R2)} 0a{f1(R2)} {f1(R2)} 0 1 1 {f1(-2*R2)} 0Z'
    return ring + '|' + ''.join(line(cv2.approxPolyDP(c, 1.1, True)[:, 0] / k) for c in cs if cv2.contourArea(c) > 3000)
def raster(d, size, scale=1, at=(0, 0)):
    """把路径画成灰度图，比对用"""
    import re
    ss = 6; im = np.zeros((round(size[1] * ss), round(size[0] * ss)), np.uint8); total = np.zeros_like(im, np.int32); 
    for part in d.split('|'):
        acc = np.zeros_like(im, np.int32)
        for sub in re.findall(r'M[^M]+', part):
            tok = re.findall(r'[MLCaZ]|-?[\d.]+', sub); i = 0; p = []; cur = None
            while i < len(tok):
                c = tok[i]; i += 1; num = lambda n: [float(x) for x in tok[i:i + n]]
                if c in 'ML': cur = np.array(num(2)); i += 2; p.append(cur)
                elif c == 'C': v = num(6); i += 6; t = np.linspace(0, 1, 9)[1:, None]; A, B, D = np.array(v[:2]), np.array(v[2:4]), np.array(v[4:]); p += list((1 - t) ** 3 * cur + 3 * t * (1 - t) ** 2 * A + 3 * t * t * (1 - t) * B + t ** 3 * D); cur = D
                elif c == 'a': v = num(7); i += 7; r = v[0]; e = cur + np.array(v[5:]); m = (cur + e) / 2; a0 = np.arctan2(*(cur - m)[::-1]); sg = 1 if v[4] else -1; p += [m + r * np.array([np.cos(a0 + sg * q), np.sin(a0 + sg * q)]) for q in np.linspace(0, np.pi, 40)[1:]]; cur = e
                while i < len(tok) and tok[i] not in 'MLCaZ' and c == 'C': v = num(6); i += 6
            q = np.zeros_like(im); P_ = (np.array(p) * scale + at) * ss; cv2.fillPoly(q, [np.round(P_ * 16).astype(np.int32)], 1, cv2.LINE_8, 4); area = np.sum(P_[:, 0] * np.roll(P_[:, 1], -1) - P_[:, 1] * np.roll(P_[:, 0], -1)); acc += q.astype(np.int32) * (1 if area > 0 else -1)
        total |= (acc != 0)
    return cv2.resize((total * 255).astype(np.uint8), (round(size[0]), round(size[1])), interpolation=cv2.INTER_AREA) / 255.

def edge(a, b):
    """两张图的边差多远（原图像素）：中位数和 95%"""
    e = lambda m: m ^ N.binary_erosion(m); A, B = e(cv2.resize(a.astype(np.float32), None, fx=4, fy=4, interpolation=1) > .5), e(cv2.resize(b.astype(np.float32), None, fx=4, fy=4, interpolation=1) > .5); d = np.concatenate([N.distance_transform_edt(~B)[A], N.distance_transform_edt(~A)[B]]) / 4; return np.median(d), np.percentile(d, 95)
if __name__ == '__main__':
    D = dict(silverash=silverash(), pailrloche=pailrloche(), browntail=browntail(), temple=temple(), karlan=karlan()); full = {'silverash': (112, 108), 'pailrloche': (96, 126), 'browntail': (104, 100), 'temple': (100, 100), 'karlan': (510, 482)}; out = {}
    for n, d in D.items():                                                    # 都缩放、居中到 100×100 的格子里，四边留一点
        g = raster(d, full[n]) > .3; ys, xs = np.where(g); w, h = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1; k = 94 / max(w, h); out[n] = dict(paths=d.split('|'), at=[round(50 - (xs.min() + w / 2) * k, 3), round(50 - (ys.min() + h / 2) * k, 3)], scale=round(k, 5))
    (R / 'site/orgs/council').mkdir(parents=True, exist_ok=True); (R / 'site/orgs/council/crests.js').write_text('// 五枚徽记的矢量，由 art/orgs/council/crests.py 生成，不要手改。画布 100×100：先平移 at 再放大 scale\nexport const CRESTS = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '\n')
    t = out['temple']; (R / 'site/orgs/council/badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><g transform="translate({t["at"][0]} {t["at"][1]}) scale({t["scale"]})" fill="#f6eedd">' + ''.join(f'<path d="{p}"/>' for p in t['paths']) + '</g></svg>')
    F = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 26); S = Image.new('RGB', (1900, 2300), 'white'); dr = ImageDraw.Draw(S); y = 20
    for n, name in (('silverash', '希瓦艾什'), ('pailrloche', '佩尔罗契'), ('browntail', '布朗陶'), ('karlan', '喀兰贸易'), ('temple', '蔓珠院（高座靠背）')):
        z = full[n]; mine = raster(D[n], z); note = ''
        if n in ('silverash', 'pailrloche', 'browntail'): q = load(n); m = cv2.GaussianBlur(mine.astype(np.float32), (0, 0), 1.5); m = m / np.percentile(m, 96) if n != 'silverash' else m / .51; md, p95 = edge(q, m); note = f'边缘差：中位 {md:.2f}，95% 在 {p95:.2f} 原图像素以内'; src = Image.open(SC / f'{n}.png'); src = src.crop((0, 0, src.width // 2, src.height))
        elif n == 'karlan': q = np.asarray(Image.open(R / 'references/orgs/council/Logo_喀兰贸易.png').convert('RGBA'))[:482, :, 3] / 255.; m = mine; src = Image.fromarray((255 - q * 255).astype(np.uint8)).convert('RGB'); e = q.copy(); e[310:, 130:400] = 0; md, _ = edge(e, m); note = f'边缘差：中位 {md:.2f} 原图像素（不算没描的字和细线）'
        else: q = m = mine; src = Image.open(R / 'references/orgs/council/Avg_24_i03.png').convert('RGB').crop((770, 375, 868, 455)); note = '尺寸和画里的高座是同一份数'
        fit = lambda im: (lambda c: (c.thumbnail((400, 400), 3), c)[1])(im.resize((im.width * 4, im.height * 4), 3) if im.width < 400 else im.copy()); up = lambda a: cv2.resize(a.astype(np.float32), None, fx=8 if z[0] < 200 else 1, fy=8 if z[0] < 200 else 1, interpolation=1).clip(0, 1); a, b = up(q), up(m); ov = Image.fromarray((np.dstack([1 - b * .9, 1 - (a + b) * .45, 1 - a * .9]).clip(0, 1) * 255).astype(np.uint8)); big = raster(D[n], (z[0] * (400 / max(z)), z[1] * (400 / max(z))), 400 / max(z))
        for x, im in ((20, src), (460, ov), (900, Image.fromarray((255 - big * 255).astype(np.uint8)).convert('RGB'))): S.paste(fit(im), (x, y + 20))
        for x, px in ((1360, 88), (1470, 44), (1540, 26)): S.paste(Image.fromarray((255 - raster(D[n], (z[0] * px / max(z), z[1] * px / max(z)), px / max(z)) * 255).astype(np.uint8)).convert('RGB'), (x, y + 60))
        dr.text((1360, y + 200), name, 'black', F); dr.text((1360, y + 240), note[:18], 'black', F); dr.text((1360, y + 275), note[18:], 'black', F); print(name, note); y += 455
    (R / 'docs/次级势力/三族议会/检查').mkdir(exist_ok=True); S.save(R / 'docs/次级势力/三族议会/检查/标志_对照.jpg', quality=92)

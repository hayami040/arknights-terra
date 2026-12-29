"""把三样官方字标描成矢量，写 site/orgs/nuova/logos.js、badge.svg，并和原图叠着比：art/r.sh tools/site/orgs/nuova_logos.py
sign  路牌 NUOVA VOLSINII 加图钉：references/orgs/nuova/情报处理室_揭幕者们.png（字高约 13 像素）
city  标题横线上的 NUOVA VOLSINII：references/near/siracusa/活动预告_十字路口_01.jpg（字高约 11 像素）
star  标题正中的星、横杠、水滴、菱形头的白线：同一张图，几何形状，照量出来的点画"""
import cv2, numpy as np, json, pathlib
R = pathlib.Path('.'); OUT = R / 'site/orgs/nuova'; OUT.mkdir(parents=True, exist_ok=True); CHECK = R / 'docs/次级势力/新沃尔西尼/检查'
K = 16

def curve(p):
    """折线变成平滑的弧：拐角大的点留成角，其余用三次曲线穿过去"""
    p = np.asarray(p, float); n = len(p); a, b = np.roll(p, 1, 0), np.roll(p, -1, 0); u, v = p - a, b - p; c = (u * v).sum(1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1) + 1e-9); sharp = c < .72; t = (b - a) / 6; t[sharp] = 0
    d = f'M{p[0][0]:.2f} {p[0][1]:.2f}'
    for i in range(n): j = (i + 1) % n; q, r = p[i] + t[i], p[j] - t[j]; d += f'C{q[0]:.2f} {q[1]:.2f} {r[0]:.2f} {r[1]:.2f} {p[j][0]:.2f} {p[j][1]:.2f}'
    return d + 'Z'

def cut(p):
    """手刻的字：直边、硬角"""
    return 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in p) + 'Z'

def trace(field, level, least, eps, shape=curve):
    # K 是先放大几倍再取轮廓，下面会改
    """field 是单通道的“像不像字”，放大后在 level 处取轮廓；坐标回到原图像素"""
    big = cv2.GaussianBlur(cv2.resize(field.astype(np.float32), None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC), (0, 0), K * .30); m = (big > level).astype(np.uint8); cs, h = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); d = ''
    for c, (_, _, _, up) in zip(cs, h[0]):
        if cv2.contourArea(c) < least * K * K * (.25 if up >= 0 else 1): continue
        d += shape(cv2.approxPolyDP(c, eps * K, True)[:, 0] / K + .5 / K - .5)
    return d, m

sign_img = cv2.imread('references/orgs/nuova/情报处理室_揭幕者们.png')[:, :, :3]; x0, y0, x1, y1 = 48, 101, 126, 147; s = sign_img[y0:y1, x0:x1].astype(float); near = 1 - np.linalg.norm(s - np.array([166, 199, 230.]), axis=2) / 190
sign, _ = trace(near, .50, 3, .34, cut)
pin = next(q for q in sign.split('M')[1:] if float(q.split()[0]) > 58 and float(q.split()[1].split('L')[0]) < 22); sign = sign.replace('M' + pin, '')
cx, cy, r = 69.05, 9.55, 5.5; PIN = f'M{cx - 1.05} {cy + 5.2}L{cx - 1.0} {cy + 11.7}L{cx + .85} {cy + 11.6}L{cx + 1.15} {cy + 5.2}' + f'A{r} {r} 0 1 0 {cx - 1.05} {cy + 5.2}Z'
key = cv2.imread('references/near/siracusa/活动预告_十字路口_01.jpg'); X0, Y0, X1, Y1 = 320, 260, 516, 282; t = key[Y0:Y1, X0:X1].astype(float); near2 = np.clip(1 - np.linalg.norm(t - np.array([168, 200, 224.]), axis=2) / 210, 0, 1)
city, _ = trace(near2, .52, 2.2, .15); city = 'M' + 'M'.join(q for q in city.split('M')[1:] if 3 < float(q.split()[0]) < 191.5)
# 萨卢佐家徽：和“沃尔西尼的家族”用的是同一张官方图标（references/orgs/families/叙拉古人_地图_萨卢佐家.png）里的那枚
crest = cv2.imread('references/orgs/families/叙拉古人_地图_萨卢佐家.png', cv2.IMREAD_UNCHANGED).astype(float); c = crest[..., :3].mean(2) * crest[..., 3] / 255; c = c[:194]; K = 6
SALUZZO, _ = trace(c / 255, .56, 1.6, .30); K = 16
# 标题正中的星：在 1560 宽的原图上量的点，(415, 266) 是星的正中。横杠、水滴、四头带菱形的白线都是直边和圆弧，照点画
STAR = dict(
    body='M0-33C1.7-17 6-6.5 16.2 0C6.6 4.6 2 11.5 0 20.5C-2 11.5-6.6 4.6-16.2 0C-6-6.5-1.7-17 0-33Z', bar='M-27-23.3H27.4V-20.1H-27Z',
    drop='M0 35C1.2 40.5 6.4 42.8 6.4 47.2A6.4 6.4 0 0 1-6.4 47.2C-6.4 42.8-1.2 40 0 34Z',
    up='M-.7-30V-70H.7V-36Z M0-93L4-86L0-70L-4-86Z', down='M-.7 21V75H.7V21Z M0 97L4 91L0 74L-4 91Z', left='M-94 1.6H-150V2.8H-94Z', right='M94 1.6H150V2.8H94Z')
print('sign', len(sign), 'city', len(city))
js = '// 官方字标，tools/site/orgs/nuova_logos.py 描的，别手改。坐标是原图像素\n'
js += '// 路牌：情报处理室_揭幕者们.png；pin 是牌上那颗图钉\n' + f"export const SIGN = {{ viewBox: [4, 2.6, 71.5, 40], d: '{sign}', pin: '{PIN}', pinBox: [62.4, 2.6, 13.4, 19.6] }}\n"
js += '// 街名：活动预告_十字路口_01.jpg 横线上的字，原点挪到星的正中\n' + f"export const CITY = {{ d: '{city}', shift: [{X0 - 415.0}, {Y0 - 266.0}] }}\n"
js += '// 标题正中的星，原点是星的正中；up、down 是带菱形头的白线，left、right 是字两边露出来的那截横线（中间一截原图也压在字底下）\nexport const STAR = ' + json.dumps(STAR, ensure_ascii=False) + '\n'
js += '// 萨卢佐家徽：叙拉古人_地图_萨卢佐家.png，去掉底下的字\nexport const SALUZZO = { viewBox: [12, 0, 191, 192], d: ' + json.dumps(SALUZZO) + ' }\n'
(OUT / 'logos.js').write_text(js)
(OUT / 'badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -2.4 81.5 50"><path d="M0 0L79.5-1.4L78.6 47.4L-.6 45.6Z" fill="#a22521"/><g transform="translate(0 .4)"><path d="{sign}{PIN}" fill="#ead9ba" fill-rule="evenodd"/></g></svg>')

def svg_raster(d, w, h, k):
    """把路径画回图上：曲线拆成小段"""
    import re
    m = np.zeros((h * k, w * k), np.uint8); polys = []
    for part in d.split('M')[1:]:
        if 'A' in part: polys.append(np.round((np.array([[cx + r * np.sin(q), cy + r * np.cos(q)] for q in np.linspace(.2, 6.08, 60)] + [[cx - 1, cy + 11.7], [cx + .85, cy + 11.6]]) + .5) * k).astype(np.int32)); continue
        if 'L' in part: polys.append(np.round((np.array([[float(z) for z in q.split()] for q in part.strip('Z').split('L')]) + .5) * k).astype(np.int32)); continue
        v = [float(q) for q in re.findall(r'-?\d+\.?\d*', part)]; p = [np.array(v[:2])]
        for i in range(2, len(v), 6):
            a, b, c, e = p[-1], np.array(v[i:i + 2]), np.array(v[i + 2:i + 4]), np.array(v[i + 4:i + 6])
            for q in np.linspace(.125, 1, 8): p.append((1 - q) ** 3 * a + 3 * q * (1 - q) ** 2 * b + 3 * q * q * (1 - q) * c + q ** 3 * e)
        polys.append(np.round((np.array(p) + .5) * k).astype(np.int32))
    cv2.fillPoly(m, polys, 255); return m
rows = []
for img, (a, b, c, e), d in ((sign_img, (x0, y0, x1, y1), sign + PIN), (key, (X0, Y0, X1, Y1), city)):
    k = 1480 // (c - a); o = cv2.resize(img[b:e, a:c], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); m = svg_raster(d, c - a, e - b, k); flat = np.full_like(o, 40); flat[m > 0] = (186, 217, 234); over = o.copy(); edge = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]; cv2.drawContours(over, edge, -1, (60, 255, 60), 2); rows += [o, over, flat]
w = max(r.shape[1] for r in rows); cv2.imwrite('docs/次级势力/新沃尔西尼/_tmp/描.png', np.vstack([np.pad(r, ((0, 8), (0, w - r.shape[1]), (0, 0))) for r in rows]))
# 边缘差多少：把描的画回原图大小（带灰阶），和原图的“像不像字”比，差的灰阶就是差了几成像素
for name, f, d, (w0, h0) in (('路牌', near, sign + PIN, (x1 - x0, y1 - y0)), ('街名', near2, city, (X1 - X0, Y1 - Y0))):
    m = cv2.resize(svg_raster(d, w0, h0, 16).astype(np.float32) / 255, (w0, h0), interpolation=cv2.INTER_AREA); f = np.clip((f - .15) / .70, 0, 1); near_edge = cv2.dilate((m > .02).astype(np.uint8), np.ones((3, 3))) > 0; print(name, '边缘平均差', round(float(np.abs(m - f)[near_edge].mean()), 2), '个原图像素')

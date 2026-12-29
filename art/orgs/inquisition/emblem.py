"""提灯记号：照 references/orgs/inquisition/愚人号_随身背包_6.png（“熄灭的提灯”，和书 5_087 是同一盏）描成矢量。
外形从原图不透明的那一块取轮廓，罩子、铁丝、小孔照着原图一笔一笔描。写 site/orgs/inquisition/emblem.js、badge.svg，出 检查/标志_对照.jpg
art/r.sh art/orgs/inquisition/emblem.py"""
import numpy as np, cv2, json
from PIL import Image
K, TURN = 3, 23.5                                       # 放大三倍描；原图歪着，转正
src = Image.open('references/orgs/inquisition/愚人号_随身背包_6.png').convert('RGBA')
r = src.resize((src.width * K, src.height * K), Image.LANCZOS).rotate(TURN, expand=True, resample=Image.BICUBIC); a = np.asarray(r)[..., 3]; ys, xs = np.where(a > 200); r = r.crop((xs.min() - 20, ys.min() - 20, xs.max() + 20, ys.max() + 20)); A = np.asarray(r)[..., 3]; H, W = A.shape
solid = (A > 246).astype(np.uint8); solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(solid); solid = (lab == 1 + st[1:, 4].argmax()).astype(np.uint8)
holes = cv2.connectedComponentsWithStats(1 - solid)
for i in range(1, holes[0]):
    if holes[2][i, 4] < 420: solid[holes[1] == i] = 1   # 锈斑留下的小洞填上
cs, tree = cv2.findContours(solid, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
def smooth(c, s=2.2):
    p = c[:, 0].astype(float); k = np.exp(-.5 * (np.arange(-9, 10) / s) ** 2); k /= k.sum(); q = np.pad(p, ((9, 9), (0, 0)), mode='wrap'); return np.stack([np.convolve(q[:, i], k, 'valid') for i in (0, 1)], 1)
d = lambda p: 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p) + 'Z'
thin = lambda p, e=.7: cv2.approxPolyDP(p.astype(np.float32)[:, None], e, True)[:, 0]
outline = [thin(smooth(c)) for c in cs if len(c) > 60]
def curve(points, closed=False, n=14):                  # 过每一点的圆滑线
    P = np.array(points, float); P = np.vstack([P[-1], P, P[:2]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        for t in np.arange(n) / n: o.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return np.array(o if closed else o + [P[-2]])
def fat(line, w):                                       # 把线描成一条带子
    L = curve(line); t = np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; m = np.stack([-t[:, 1], t[:, 0]], 1) * w / 2; return np.vstack([L + m, (L - m)[::-1]])
GLASS = [(140, 575), (200, 552), (320, 546), (430, 558), (488, 584), (504, 660), (502, 745), (478, 850), (452, 900), (400, 893), (320, 891), (240, 898), (200, 906), (168, 850), (144, 745), (134, 655)]
WIRES = [[(122, 655), (150, 708), (212, 756), (330, 812), (418, 852), (442, 882), (436, 905)], [(206, 950), (170, 882), (164, 808), (204, 740), (300, 661), (380, 622), (450, 608), (500, 620), (520, 652), (510, 704)]]
DOTS = [(219, 413, 12, 15), (327, 405, 15, 15), (421, 419, 8, 15)]
CUTS = [[(196, 92), (206, 84), (262, 80), (268, 104), (232, 112), (200, 116)], [(345, 74), (384, 82), (388, 112), (346, 102)]]
GROOVE = [[(128, 392), (200, 370), (320, 362), (430, 372), (482, 392)], [(140, 262), (250, 238), (350, 230), (412, 232)], [(100, 1160), (240, 1172), (400, 1174), (590, 1160)]]
glass = curve(GLASS, True); wires = [fat(w, 15) for w in WIRES]; dots = [np.array([(x + rx * np.cos(t), y + ry * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)]) for x, y, rx, ry in DOTS]; cuts = [np.array(c, float) for c in CUTS]; grooves = [fat(g, 7) for g in GROOVE]
# 合成：外形减去罩子、小孔、凹线，再加回铁丝；用高清位图做一次并合，再取轮廓，得到一条干净的路径
def merge(wire, fine):
    Z = 4; m = np.zeros((H * Z, W * Z), np.uint8); I = lambda p: np.round(np.asarray(p) * Z).astype(np.int32)
    cv2.fillPoly(m, [I(p) for p in outline], 1)
    if not fine: m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (81, 81)))          # 小的去掉提梁和细碎
    cv2.fillPoly(m, [I(glass)], 0)
    for p in dots + cuts + (grooves if fine else []): cv2.fillPoly(m, [I(p)], 0)
    if wire: [cv2.fillPoly(m, [I(p)], 1) for p in (wires if fine else [fat(w, 26) for w in WIRES])]
    c, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); return [thin(smooth(q, 4.) / Z, .45) for q in c if len(q) > 160]
full, small = merge(True, True), merge(True, False)
xs_ = np.concatenate([p[:, 0] for p in small]); x0, x1 = xs_.min(), xs_.max(); B2 = [round(float(x0) - 4), 0, round(float(x1 - x0) + 8), H]; B = [0, 0, W, H]; js = lambda ps: ''.join(d(p) for p in ps)
open('site/orgs/inquisition/emblem.js', 'w').write('// 提灯记号，描自愚人号“熄灭的提灯”实物图，由 art/orgs/inquisition/emblem.py 写，不手改。small 是小到 40 像素以下用的，铁丝加粗，去掉凹线\n' + f'export const LANTERN = {{ viewBox: {json.dumps(B)}, d: {json.dumps(js(full))} }}\nexport const LANTERN_SMALL = {{ viewBox: {json.dumps(B2)}, d: {json.dumps(js(small))} }}\n')
open('site/orgs/inquisition/badge.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{B2[0]} 0 {B2[2]} {H}"><path fill="#f3e7f0" fill-rule="evenodd" d="{js(small)}"/></svg>\n')
# 对照：原图、描的、叠着
def paint(ps, colour):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(p * 16).astype(np.int32) for p in ps], 255, cv2.LINE_AA, 4); return Image.composite(Image.new('RGB', (W, H), colour), Image.new('RGB', (W, H), (247, 245, 246)), Image.fromarray(m))
base = Image.new('RGBA', (W, H), (247, 245, 246, 255)); base.alpha_composite(r); base = base.convert('RGB'); over = np.asarray(base).copy(); cv2.polylines(over, [np.round(p).astype(np.int32) for p in full], True, (255, 30, 140), 2, cv2.LINE_AA)
page = Image.new('RGB', (W * 4 + 90, H), (247, 245, 246)); [page.paste(q, (i * (W + 30), 0)) for i, q in enumerate((base, Image.fromarray(over), paint(full, (28, 24, 34)), paint(small, (28, 24, 34))))]
for i, z in enumerate((64, 40, 24)): page.paste(paint(small, (28, 24, 34)).resize((round(z * W / H), z), Image.LANCZOS), (W * 4 + 90 - 200 + i * 60, H - 90))
import os; os.makedirs('docs/次级势力/审判庭/检查', exist_ok=True); page.save('docs/次级势力/审判庭/检查/标志_对照.jpg', quality=92)
m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.round(p * 16).astype(np.int32) for p in outline], 1, cv2.LINE_8, 4); e1 = cv2.Canny(m * 255, 50, 150) > 0; dist = cv2.distanceTransform((~(cv2.Canny(solid * 255, 50, 150) > 0)).astype(np.uint8), cv2.DIST_L2, 5)[e1] / K; print('外形和原图边缘差：中位 %.2f 最大 %.2f 个原图像素' % (np.median(dist), dist.max()), '点数', sum(map(len, full)), sum(map(len, small)))

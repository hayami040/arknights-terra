"""起重机徽记：照 references/near/iberia/活动预告_昨日海_01.jpg 右上那一座描，坐标是原图从 (1175,115) 起放大 8 倍。写 mark.json，叠着比存 检查/标志_对照.jpg
用法：art/r.sh art/orgs/salvage/logo/mark.py"""
import json, math, pathlib, numpy as np
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parents[4]; C, Y, RO, RI = 745, 630, 220, 106
ARM = [(125, 103), (72, 163), (543, 531), (597, 465)]; KEY = [(717, 358), (773, 358), (796, 533), (694, 533)]; LEG = 876
mirror = lambda P: [(2 * C - x - 3, y) for x, y in P]
def arch(leg, gap=0): return f'M{C-RO} {leg}V{Y}A{RO} {RO} 0 0 1 {C+RO} {Y}V{leg}H{C+RI}V{Y}A{RI} {RI} 0 0 0 {C-RI} {Y}V{leg}Z'
turn = lambda P: P if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) > 0 else P[::-1]          # 和拱同一个方向
poly = lambda P: 'M' + 'L'.join(f'{x} {y}' for x, y in turn(P)) + 'Z'
WATER = (790, 846, 902)                                           # 腿没进水里的地方、水线上下沿：标志里起重机站在水上，这里收成一道线
box = [40, 80, 1410, 850]
json.dump(dict(viewBox=box, polys=dict(arms=[ARM, mirror(ARM)], key=KEY, arch=[C, Y, RO, RI, WATER[0]], water=[150, WATER[1], 1340, WATER[2]]), arch=arch(WATER[0]), arms=poly(ARM) + poly(mirror(ARM)), key=poly(KEY), water=f'M150 {WATER[1]}H1340V{WATER[2]}H150Z'), open(pathlib.Path(__file__).with_name('mark.json'), 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    s = 8; im = Image.open(ROOT / 'references/near/iberia/活动预告_昨日海_01.jpg').convert('RGB').crop((1175, 115, 1360, 235)); big = im.resize((1480, 960), 3)
    m = Image.new('L', (1480, 960)); d = ImageDraw.Draw(m); a = [(C + RO * math.cos(t), Y - RO * math.sin(t)) for t in np.linspace(0, math.pi, 90)]; b = [(C + RI * math.cos(t), Y - RI * math.sin(t)) for t in np.linspace(math.pi, 0, 90)]
    d.polygon([(C + RO, LEG)] + a + [(C - RO, LEG), (C - RI, LEG)] + b + [(C + RI, LEG)], fill=255); [d.polygon(P, fill=255) for P in (ARM, mirror(ARM), KEY)]
    M = np.asarray(m) > 128; edge = M ^ np.asarray(Image.fromarray((M * 255).astype('uint8')).resize((1480, 960)).transform((1480, 960), Image.AFFINE, (1, 0, 4, 0, 1, 4))).astype(bool); line = np.asarray(big).copy(); line[edge] = (255, 40, 80)
    fill = np.asarray(big).copy(); fill[M] = (230, 220, 190); K = Image.new('RGB', (2976, 1928), '#fff'); K.paste(big, (0, 0)); K.paste(Image.fromarray(line), (1488, 0)); K.paste(Image.fromarray(fill), (0, 968))
    # 边差多少：沿每条边的法线，在原图上找明暗跳得最陡的地方
    g = np.asarray(im.convert('L')).astype(float); from scipy.ndimage import map_coordinates; out = []
    def side(p, q, n=14):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); nx, ny = (q[1] - p[1]) / L, -(q[0] - p[0]) / L; best = []
        for t in np.linspace(.2, .8, n):
            x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; k = np.linspace(-3, 3, 61); v = map_coordinates(g, [(y / s - .5 + ny * k), (x / s - .5 + nx * k)], order=1); e = np.abs(np.gradient(v)); best.append(k[int(np.argmax(e * np.exp(-(k / 2.2) ** 2)))])
        out.append(round(float(np.median(best)), 2))
    [side(P[i], P[(i + 1) % 4]) for P in (ARM, mirror(ARM)) for i in (0, 1, 3)]; [side(KEY[i], KEY[(i + 1) % 4]) for i in (0,)]; side((C - RO, 840), (C - RO, 700)); side((C + RI, 830), (C + RI, 660)); side((C - RI, 840), (C - RI, 720))
    for t in (20, 45, 135, 160): p = lambda r, q: (C + r * math.cos(math.radians(q)), Y - r * math.sin(math.radians(q))); side(p(RO, t - 6), p(RO, t + 6)); side(p(RI, t - 9), p(RI, t + 9))
    print('各条边差几个原图像素', out, '最大', max(map(abs, out)))
    small = m.resize((round(1480 * .045), round(960 * .045)), 1); K.paste(Image.merge('RGB', [small] * 3).resize((small.width * 8, small.height * 8), 0), (1500, 980)); K.save(ROOT / 'docs/次级势力/港都打捞/检查/标志_对照.jpg', quality=90)
